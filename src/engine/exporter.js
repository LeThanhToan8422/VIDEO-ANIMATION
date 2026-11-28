// Xuất MP4: dựng từng khung hình (không phụ thuộc thời gian thực) -> WebCodecs -> ghi thẳng vào output/ qua dev server
import { Output, Mp4OutputFormat, StreamTarget, CanvasSource, AudioBufferSource, QUALITY_HIGH, QUALITY_VERY_HIGH,
  getFirstEncodableVideoCodec, getFirstEncodableAudioCodec } from 'mediabunny';

export async function exportMp4(show, audio, { name, width, height, fps, from = 0, to = null, quality = 'high', onProgress, isCancelled }) {
  const end = to ?? show.ep.duration;
  const total = Math.ceil((end - from) * fps);
  const q = quality === 'veryhigh' ? QUALITY_VERY_HIGH : QUALITY_HIGH;

  const vcodec = await getFirstEncodableVideoCodec(['avc', 'hevc', 'vp9', 'av1'], { width, height });
  if (!vcodec) throw new Error('Trình duyệt không mã hoá được video ở độ phân giải này');
  console.info('[export] codec', vcodec, width, height, fps);

  const open = await fetch(`/api/export/open?name=${encodeURIComponent(name)}`, { method: 'POST' });
  if (!open.ok) throw new Error('Không mở được file ghi (dev server)');
  const { file } = await open.json();

  const writable = new WritableStream({
    async write(chunk) {
      const r = await fetch(`/api/export/write?name=${encodeURIComponent(name)}&pos=${chunk.position}`, { method: 'POST', body: chunk.data });
      if (!r.ok) throw new Error('Ghi file thất bại');
    }
  });
  const output = new Output({ format: new Mp4OutputFormat({ fastStart: false }), target: new StreamTarget(writable, { chunked: true, chunkSize: 8 * 1024 * 1024 }) });

  show.setSize(width, height);
  const video = new CanvasSource(show.out, { codec: vcodec, quality: q, keyFrameInterval: 2 });
  output.addVideoTrack(video, { frameRate: fps });

  let asrc = null;
  if (audio?.hasAudio) {
    const acodec = await getFirstEncodableAudioCodec(['aac', 'opus'], { numberOfChannels: 2, sampleRate: 48000 });
    if (acodec) { asrc = new AudioBufferSource({ codec: acodec, quality: q }); output.addAudioTrack(asrc); }
  }
  await output.start();

  const t0 = performance.now();
  try {
    // âm thanh: dựng từng đoạn 30 giây
    if (asrc) {
      for (let a = from; a < end; a += 30) {
        if (isCancelled?.()) throw new Error('Đã huỷ');
        await asrc.add(await audio.renderChunk(a, Math.min(end, a + 30)));
        onProgress?.({ phase: 'audio', done: a - from, total: end - from });
      }
      asrc.close();
    }
    // hình
    for (let i = 0; i < total; i++) {
      if (isCancelled?.()) throw new Error('Đã huỷ');
      const t = from + i / fps;
      show.renderAt(t, 1 / fps);
      await video.add(i / fps, 1 / fps);
      if (i % 15 === 0) {
        const el = (performance.now() - t0) / 1000, speed = (i + 1) / fps / el;
        onProgress?.({ phase: 'video', done: i, total, speed, eta: (total - i) / fps / Math.max(speed, 1e-3) });
        await new Promise(r => setTimeout(r, 0));
      }
    }
    video.close();
    await output.finalize();
  } catch (e) {
    try { await output.cancel(); } catch { }
    await fetch(`/api/export/close?name=${encodeURIComponent(name)}`, { method: 'POST' });
    throw e;
  }
  await fetch(`/api/export/close?name=${encodeURIComponent(name)}`, { method: 'POST' });
  return { file, seconds: (performance.now() - t0) / 1000, codec: vcodec };
}
