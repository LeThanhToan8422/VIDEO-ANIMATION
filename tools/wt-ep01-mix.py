"""WEIRD TOWN EP01: trộn âm thanh một shot (thoại + SFX + nhạc nền) từ file cue JSON rồi ghép vào video.
  python tools/wt-ep01-mix.py <cue.json> <video.mp4> [ra.mp4]
Cue JSON (episodes/weird-town/ep01/cues/<shot>.json):
  {"music": {"file": "assets/music/ep01-m1.wav", "gain_db": -20, "from": 0, "to": 10, "dips": [[7.3, 8.3, -18]]},
   "dialogue": [{"id": "B01", "t": 10.4}], "sfx": [{"file": "assets/sfx/cua_mo_1.ogg", "t": 0.4, "gain_db": -8}]}
- Thoại lấy từ output/wt/ep01/giong/<ID>.wav. Nhạc tự hạ thêm 8 dB khi có thoại (ducking mềm), "dips" = hạ thêm trong khoảng (nhạc dừng khi vấp).
- Không nghe được âm thanh: mức dB theo quy ước (thoại ≈ −12, SFX ≈ −18, nhạc ≈ −22 dBFS), cần người dùng nghe duyệt."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parent.parent; SR = 44100
FFMPEG = next((ROOT / ".venv-tts/Lib/site-packages/imageio_ffmpeg/binaries").glob("ffmpeg*.exe"))


def load(p):
    x, sr = sf.read(p); x = x if x.ndim == 1 else x.mean(1)
    if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) / SR * sr, np.arange(len(x)), x)
    return x.astype(np.float64)


def put(buf, x, t, g_db=0.0):
    i = int(t * SR); j = min(len(buf), i + len(x))
    if i < len(buf) and j > i: buf[i:j] += x[: j - i] * 10 ** (g_db / 20)


def video_dur(v):
    r = subprocess.run([str(FFMPEG), "-i", str(v)], capture_output=True, text=True); import re
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr); return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])


if __name__ == "__main__":
    cue = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")); vid = Path(sys.argv[2]); out = Path(sys.argv[3]) if len(sys.argv) > 3 else vid.with_name(vid.stem + "-am.mp4")
    dur = video_dur(vid); n = int(dur * SR); dia = np.zeros(n); sfx = np.zeros(n); mus = np.zeros(n)
    voice_mask = np.zeros(n)
    for d in cue.get("dialogue", []):
        x = load(ROOT / f"output/wt/ep01/giong/{d['id']}.wav"); put(dia, x, d["t"], d.get("gain_db", -12 - 20 * np.log10(max(1e-9, np.abs(x).max())) * 0)); i = int(d["t"] * SR); voice_mask[i:i + len(x)] = 1
    for s in cue.get("sfx", []): put(sfx, load(ROOT / s["file"]), s["t"], s.get("gain_db", -14))
    m = cue.get("music")
    if m:
        x = load(ROOT / m["file"]); t0 = m.get("from", 0); t1 = m.get("to", dur); length = int((t1 - t0) * SR); loop = np.tile(x, int(np.ceil(length / len(x))) + 1)[:length]
        fade = int(min(.8, (t1 - t0) / 4) * SR); loop[:fade] *= np.linspace(0, 1, fade); loop[-fade:] *= np.linspace(1, 0, fade); put(mus, loop, t0, m.get("gain_db", -20))
        k = int(.15 * SR); env = np.convolve(voice_mask, np.ones(k) / k, mode="same"); duck = 10 ** (-8 * env / 20); mus *= duck       # ducking mềm khi có thoại
        for a, b, db in m.get("dips", []):
            i, j = int(a * SR), int(b * SR); g = np.ones(n); g[i:j] = 10 ** (db / 20); g = np.convolve(g, np.ones(int(.08 * SR)) / int(.08 * SR), mode="same"); mus *= g
    mix = dia + sfx + mus; pk = np.abs(mix).max(); mix = mix / pk * .9 if pk > .9 else mix
    wav = out.with_suffix(".mix.wav"); sf.write(wav, mix.astype(np.float32), SR, subtype="PCM_16")
    subprocess.run([str(FFMPEG), "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", str(out)], check=True)
    print("->", out, f"({dur:.1f}s)")
