// Giao diện Studio: chọn tập, xem trước, tua, xuất MP4.
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { compile } from './engine/screenplay.js';
import { Show } from './engine/runtime.js';
import { Show2D } from './engine2d/show2d.js';
import { ShowTranh } from './engine2d/showtranh.js';
import { AudioEngine } from './engine/audio.js';
import { exportMp4 } from './engine/exporter.js';
import { EXPRESSIONS } from './engine/expressions.js';
import { GESTURES, STANCES } from './engine/actions.js';
import { SETS } from './engine/sets.js';
import { EMOTE_TYPES } from './engine/effects.js';
import { PRESETS } from './characters/presets.js';
import { galleryScript } from './gallery.js';

const scripts = import.meta.glob('/episodes/*/script.txt', { query: '?raw', import: 'default' });
const audioFiles = import.meta.glob(['/episodes/**/*.{mp3,wav,ogg,m4a}', '/assets/**/*.{mp3,wav,ogg,m4a}'], { query: '?url', import: 'default', eager: true });

const tranhFiles = import.meta.glob('/episodes/*/tranh/*.{png,jpg,jpeg,webp}', { query: '?url', import: 'default', eager: true });
const tranhCfgs = import.meta.glob('/episodes/*/tranh/tranh.json', { query: '?raw', import: 'default' });

const $ = id => document.getElementById(id);
const fmt = s => { s = Math.max(0, s); const m = Math.floor(s / 60); return `${m}:${(s % 60).toFixed(1).padStart(4, '0')}`; };
const EPISODES = Object.keys(scripts).map(p => p.split('/')[2]).sort();
const BUILTIN = { '★ Thư viện nhân vật & động tác': galleryScript };

let show = null, audio = null, ep = null, epName = null, t = 0, playing = false, speed = 1, controls = null, exporting = false, cancelFlag = false;

// ---------- chọn tập ----------
for (const n of [...EPISODES, ...Object.keys(BUILTIN)]) { const o = document.createElement('option'); o.value = o.textContent = n; $('epSel').appendChild(o); }
$('epSel').onchange = () => load($('epSel').value, 0);
$('reload').onclick = () => load(epName, t);

async function load(name, startT = 0) {
  pause(); epName = name; sessionStorage.setItem('toon-ep', name);
  $('screen').innerHTML = '<div id="loading">Đang dựng cảnh…</div>';
  const src = BUILTIN[name] ? BUILTIN[name]() : await scripts[`/episodes/${name}/script.txt`]();
  audio?.stop(); audio?.ctx.close();
  audio = new AudioEngine();
  // giọng đọc: episodes/<tập>/voice/001.mp3 ...
  const voices = {};
  await Promise.all(Object.entries(audioFiles).filter(([p]) => p.startsWith(`/episodes/${name}/voice/`)).map(async ([p, url]) => {
    const idx = parseInt(p.split('/').pop(), 10); if (!idx) return;
    const b = await audio.load(url); if (b) voices[idx] = { url, duration: b.duration };
  }));
  ep = compile(src, { voices });
  console.info('[compile]', name, ep.duration.toFixed(1) + 's', ep.lines.length + ' câu', JSON.stringify(ep.errors.slice(0, 15)), ep.chapters.map(c => c.t.toFixed(1)).join(','));
  // nhạc nền & hiệu ứng âm thanh
  const resolve = p => audioFiles[`/episodes/${name}/${p}`] || audioFiles[`/assets/${p}`] || audioFiles[p] || null;
  for (const a of [...ep.audio.sfx, ...ep.audio.music.filter(m => !m.stop), ...ep.audio.ambience.filter(m => !m.stop)]) {
    // âm tổng hợp có thể được thay bằng file thật cùng tên: episodes/<tập>/sfx/<tên>.mp3 hoặc assets/sfx/<tên>.mp3 (wav/ogg/m4a cũng được)
    // thư viện âm thật (tools/xay-thu-vien-am.py): assets/sfx/<tên>_1.ogg, _2.ogg… → chọn 1 biến thể theo thời điểm (ổn định khi xuất lại)
    const nm = a.url.startsWith('synth:') ? a.url.slice(6) : (/^[\w-]+$/.test(a.url) ? a.url.toLowerCase() : null);
    const vars = nm ? Object.keys(audioFiles).filter(p => p.startsWith(`/assets/sfx/${nm}_`) && /^\d+\.(ogg|mp3|wav|m4a)$/.test(p.slice(`/assets/sfx/${nm}_`.length))).sort() : [];
    const pick = vars.length ? audioFiles[vars[Math.floor(Math.abs(Math.sin((a.t + 1) * 12.9898) * 43758.5453)) % vars.length]] : null;
    const real = a.url.startsWith('synth:') ? ['mp3', 'wav', 'ogg', 'm4a'].map(x => resolve(`sfx/${a.url.slice(6)}.${x}`)).find(Boolean) : null;
    a.resolved = real || pick || (a.url.startsWith('synth:') ? a.url : resolve(a.url));
    if (!a.resolved) ep.errors.push({ line: '-', msg: `Không thấy âm thanh: ${a.url} (âm có sẵn hoặc file trong episodes/${name}/, assets/)` });
    else await audio.load(a.resolved);
  }
  for (const v of Object.values(voices)) audio.envelope(v.url);
  audio.setup(ep);

  if (show) { show.renderer.dispose(); show.renderer.forceContextLoss(); }
  if (ep.meta.style === 'tranh') {
    const cfg = JSON.parse(await tranhCfgs[`/episodes/${name}/tranh/tranh.json`]()), urls = {};
    for (const [p, u] of Object.entries(tranhFiles)) if (p.startsWith(`/episodes/${name}/tranh/`)) urls[p.split('/').pop()] = u;
    show = new ShowTranh(ep, audio, { cfg, urls }); await show.ready;
  } else show = ep.meta.style === '2d' ? new Show2D(ep, audio) : new Show(ep, audio);
  previewSize();
  $('screen').innerHTML = ''; $('screen').appendChild(show.out);
  setupFreeCam();
  renderUI();
  seek(Math.min(startT, ep.duration));
}

function previewSize() {
  const v = ep.meta.format === '9:16';
  show.setSize(v ? 540 : 960, v ? 960 : 540);
}

// ---------- phát / tua ----------
function play() { if (!show || exporting) return; if (t >= ep.duration - 0.05) t = 0; playing = true; $('playBtn').textContent = '❚❚'; if (speed === 1) audio.play(t); last = performance.now(); }
function pause() { playing = false; $('playBtn').textContent = '▶'; audio?.stop(); }
function seek(nt) { t = Math.max(0, Math.min(ep.duration, nt)); if (playing && speed === 1) audio.play(t); draw(1 / 30); }
$('playBtn').onclick = () => playing ? pause() : play();
$('speed').onchange = e => { speed = +e.target.value; if (playing) { audio.stop(); if (speed === 1) audio.play(t); } };
$('scrub').oninput = e => seek(e.target.value / 1000 * ep.duration);
addEventListener('keydown', e => {
  if (e.target.tagName === 'INPUT' && e.target.type !== 'range' || e.target.tagName === 'SELECT') return;
  if (e.code === 'Space') { e.preventDefault(); playing ? pause() : play(); }
  if (e.code === 'ArrowRight') seek(t + (e.shiftKey ? 10 : 2));
  if (e.code === 'ArrowLeft') seek(t - (e.shiftKey ? 10 : 2));
  if (e.code === 'Home') seek(0);
});
addEventListener('beforeunload', () => sessionStorage.setItem('toon-t', t));

let last = performance.now(), curLineEl = null;
function draw(dt) {
  if (!show || exporting) return;
  if (controls) controls.update();
  show.renderAt(t, dt);
  $('tc').textContent = `${fmt(t)} / ${fmt(ep.duration)}`;
  $('scrub').value = Math.round(t / ep.duration * 1000);
  const L = show.curLine, el = L ? document.querySelector(`#lines li[data-i="${L.idx}"]`) : null;
  if (el !== curLineEl) { curLineEl?.classList.remove('cur'); el?.classList.add('cur'); el?.scrollIntoView({ block: 'nearest' }); curLineEl = el; }
}
function loop(now) {
  const dt = Math.min(0.1, (now - last) / 1000); last = now;
  if (playing && !exporting) {
    t = speed === 1 && audio.playing ? audio.clock() : t + dt * speed;
    if (t >= ep.duration) { t = ep.duration; pause(); }
    draw(dt * speed);
  } else if (controls?.enabled && show) draw(dt);
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);

// ---------- camera tự do ----------
function setupFreeCam() {
  controls?.dispose(); controls = new OrbitControls(show.camera, show.out); controls.enabled = false; controls.enableDamping = true;
  $('freeCam').classList.remove('on'); show.freeCam = false;
}
$('freeCam').onclick = () => {
  if (!show) return;
  show.freeCam = !show.freeCam; controls.enabled = show.freeCam; $('freeCam').classList.toggle('on', show.freeCam);
  if (show.freeCam) { const d = show.camera.getWorldDirection(show.camera.position.clone()); controls.target.copy(show.camera.position).addScaledVector(d, 9); controls.update(); }
  draw(0);
};

// ---------- giao diện danh sách ----------
function renderUI() {
  const chars = Object.values(ep.chars).map(c => c.spec.name).join(', ');
  const nv = ep.lines.filter(l => l.hasVoice).length;
  $('epInfo').textContent = `${ep.meta.title} · ${ep.meta.format} · ${fmt(ep.duration)} · ${ep.lines.length} câu thoại (${nv} có giọng) · ${chars}`;
  $('lines').innerHTML = ep.lines.map(l => `<li data-i="${l.idx}" data-t="${l.start}"><span class="who" style="color:${shade(ep.chars[l.char]?.spec.captionColor)}">${l.name}</span>: ${esc(l.text)}<div class="meta">#${l.idx} · ${fmt(l.start)} · ${l.dur.toFixed(1)}s ${l.hasVoice ? '🎤' : '<span class="nov">(ước lượng)</span>'}</div></li>`).join('');
  $('lines').onclick = e => { const li = e.target.closest('li'); if (li) seek(+li.dataset.t + 0.01); };
  $('chapters').innerHTML = ep.chapters.map(c => `<button data-t="${c.t}">${esc(c.title)}</button>`).join('');
  $('chapters').onclick = e => { const b = e.target.closest('button'); if (b) seek(+b.dataset.t); };
  $('errCount').textContent = ep.errors.length;
  $('errors').innerHTML = ep.errors.length ? ep.errors.map(e => `<li>Dòng ${e.line}: ${esc(e.msg)}</li>`).join('') : '<li style="color:#3a7a3a">Không có lỗi 👍</li>';
  $('exFps').value = String(ep.meta.fps);
  drawMarks();
}
const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const shade = c => c ? `color-mix(in srgb, ${c} 55%, #3a2a22)` : '#3a2a22';
function drawMarks() {
  const cv = $('marks'), r = cv.getBoundingClientRect(); cv.width = r.width; cv.height = r.height;
  const g = cv.getContext('2d'), W = cv.width, H = cv.height;
  for (const l of ep.lines) { g.fillStyle = ep.chars[l.char]?.spec.captionColor || '#ccc'; g.globalAlpha = 0.55; g.fillRect(l.start / ep.duration * W, H * 0.62, Math.max(1, l.dur / ep.duration * W), H * 0.3); }
  g.globalAlpha = 1; g.fillStyle = '#fff';
  for (const c of ep.chapters) g.fillRect(c.t / ep.duration * W, 0, 2, H);
}
addEventListener('resize', () => ep && drawMarks());

document.querySelectorAll('.tabs button').forEach(b => b.onclick = () => {
  document.querySelectorAll('.tabs button').forEach(x => x.classList.toggle('on', x === b));
  document.querySelectorAll('.tab').forEach(x => x.hidden = x.id !== 'tab-' + b.dataset.tab);
});

// ---------- tra cứu (tự sinh từ engine nên luôn khớp) ----------
const chips = (title, arr) => `<h4>${title}</h4><div class="chips">${arr.map(x => `<span>${x}</span>`).join('')}</div>`;
$('ref').innerHTML =
  chips('Nhân vật dựng sẵn (preset)', Object.keys(PRESETS)) +
  chips('Biểu cảm', Object.keys(EXPRESSIONS)) +
  chips('Động tác', Object.keys(GESTURES)) +
  chips('Tư thế giữ', Object.keys(STANCES)) +
  chips('Góc máy (cam)', ['auto', 'wide', 'two', 'medium', 'close', 'xclose', 'full', 'ots', 'low', 'high', 'orbit', 'left', 'right', 'back']) +
  chips('Bối cảnh (set)', Object.keys(SETS)) +
  chips('Biểu tượng (emote)', EMOTE_TYPES) +
  chips('Hiệu ứng (fx)', ['shake', 'flash', 'speedlines', 'zoom']) +
  chips('Chuyển cảnh', ['fade', 'iris', 'wipe']) +
  '<p class="small">Bấm vào một mục để sao chép. Xem cú pháp đầy đủ trong README.md.</p>';
$('ref').onclick = e => { if (e.target.tagName === 'SPAN') navigator.clipboard?.writeText(e.target.textContent); };

// ---------- xuất ----------
$('exBtn').onclick = async () => {
  if (!show || exporting) return;
  pause(); exporting = true; cancelFlag = false;
  $('exBtn').disabled = true; $('exCancel').hidden = false;
  const p = +$('exRes').value, v = ep.meta.format === '9:16';
  const width = v ? Math.round(p * 9 / 16 / 2) * 2 : Math.round(p * 16 / 9 / 2) * 2, height = v ? Math.round(p * 16 / 9 / 2) * 2 : p;
  const fps = +$('exFps').value, test = $('exRange').value === 'test';
  const stamp = new Date().toISOString().slice(0, 16).replace(/[:T]/g, '-');
  const name = `${(BUILTIN[epName] ? 'gallery' : epName)}-${v ? 'doc' : 'ngang'}-${p}p-${stamp}${test ? '-thu' : ''}.mp4`;
  const bar = $('exBar').firstElementChild, st = $('exStatus');
  try {
    const r = await exportMp4(show, audio, {
      name, width, height, fps, quality: $('exQ').value, from: test ? t : 0, to: test ? Math.min(ep.duration, t + 15) : null,
      isCancelled: () => cancelFlag,
      onProgress: pr => {
        if (pr.phase === 'audio') { st.textContent = `Đang trộn âm thanh… ${fmt(pr.done)}`; return; }
        bar.style.width = (pr.done / pr.total * 100).toFixed(1) + '%';
        st.textContent = `Khung ${pr.done}/${pr.total} · tốc độ ${pr.speed.toFixed(2)}× thời gian thực · còn ~${fmt(pr.eta)}`;
      }
    });
    bar.style.width = '100%';
    st.innerHTML = `✅ Xong trong ${fmt(r.seconds)} (${r.codec}). File: <code>${esc(r.file)}</code>`;
  } catch (e) { st.textContent = '❌ ' + e.message; console.error(e); }
  exporting = false; $('exBtn').disabled = false; $('exCancel').hidden = true;
  previewSize(); draw(1 / 30);
};
$('exCancel').onclick = () => { cancelFlag = true; };

$('csvBtn').onclick = () => {
  if (!ep) return;
  const q = s => `"${String(s).replace(/"/g, '""')}"`;
  const rows = [['so', 'file', 'nhan_vat', 'loi_thoai', 'thoi_luong_uoc_tinh'].join(','),
    ...ep.lines.map(l => [l.idx, `voice/${String(l.idx).padStart(3, '0')}.mp3`, q(l.name), q(l.text), l.dur.toFixed(1)].join(','))];
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob(['﻿' + rows.join('\r\n')], { type: 'text/csv' }));
  a.download = `${epName}-loi-thoai.csv`; a.click();
};

// ---------- khởi động ----------
const qs = new URLSearchParams(location.search);
const saved = qs.get('ep') || sessionStorage.getItem('toon-ep');
const first = saved && (EPISODES.includes(saved) || BUILTIN[saved]) ? saved : saved === 'gallery' ? Object.keys(BUILTIN)[0] : EPISODES[0] || Object.keys(BUILTIN)[0];
$('epSel').value = first;
load(first, qs.has('t') ? +qs.get('t') : saved === first ? +(sessionStorage.getItem('toon-t') || 0) : 0).then(async () => {
  if (qs.has('snap')) { // kiểm thử: ?snap=1,3.5,7 → chụp khung hình 1280x720 tại các giây đó, ghi output/snap-<tập>-<giây>.png
    show.setSize(1280, 720);
    for (const ts of qs.get('snap').split(',')) {
      const t = +ts; for (let k = 8; k >= 0; k--) show.renderAt(Math.max(0, t - k / 30), 1 / 30); // chạy vài khung để chuyển động/ánh sáng ổn định
      const blob = await new Promise(r => show.out.toBlob ? show.out.toBlob(r, 'image/png') : show.out.convertToBlob({ type: 'image/png' }).then(r));
      const name = `snap-${ep.meta?.id || first}-${ts}.png`;
      await fetch(`/api/export/open?name=${name}`); await fetch(`/api/export/write?name=${name}&pos=0`, { method: 'POST', body: blob }); await fetch(`/api/export/close?name=${name}`);
    }
    console.log('SNAP DONE'); return;
  }
  if (!qs.has('autotest')) return; // kiểm thử tự động: xuất 3 giây 720p
  const v = ep.meta.format === '9:16';
  console.log('AUTOTEST start', typeof VideoEncoder);
  const from = +(qs.get('from') || 0), to = qs.get('to') === 'end' ? null : +(qs.get('to') || from + 3); // ?to=end = xuất đến hết tập
  const P = +(qs.get('h') || 720), W = Math.round(P * 16 / 9 / 2) * 2; // ?h=1080 để xuất Full HD
  try { const r = await exportMp4(show, audio, { name: qs.get('out') || 'autotest.mp4', width: v ? P : W, height: v ? W : P, fps: 30, from, to, quality: qs.get('q') || 'high',
    onProgress: p => console.log('AUTOTEST progress', p.phase, p.done, p.total) });
    console.log('AUTOTEST OK', JSON.stringify(r)); } catch (e) { console.log('AUTOTEST FAIL', e.message); }
});
