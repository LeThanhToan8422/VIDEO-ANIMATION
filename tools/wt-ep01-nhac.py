"""WEIRD TOWN EP01: tổng hợp NHẠC NỀN lặp bằng mã (kho assets/sfx chỉ có jingle 0,3–1,8 s, không có nhạc nền dài). Nhạc gốc tự tạo → không vướng bản quyền.
  python tools/wt-ep01-nhac.py [m1|m2|m3 ...]  -> assets/music/ep01-<tên>.wav (stereo 44,1 kHz, ~16 s, lặp được)
  m1: vui tươi, sáng (intro)  |  m2: "anh hùng hài hước" (Bob tự tin)  |  m3: tinh nghịch (pizzicato)
LƯU Ý: không nghe được âm thanh → chỉ tạo theo lý thuyết (giọng C trưởng, hợp âm C–Am–F–G, nhịp 4/4); người dùng cần nghe và duyệt."""
import sys
from pathlib import Path
import numpy as np, soundfile as sf
SR = 44100; ROOT = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(7)


def midi(n): return 440.0 * 2 ** ((n - 69) / 12)


def pluck(f, dur, decay=.996):
    n = int(SR * dur); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n): out[i] = buf[i % p]; buf[i % p] = decay * .5 * (buf[i % p] + buf[(i + 1) % p])
    return out


def tone(f, dur, wave="saw", env=(.01, .1)):
    t = np.arange(int(SR * dur)) / SR; ph = 2 * np.pi * f * t
    x = {"sine": np.sin(ph), "saw": 2 * ((f * t) % 1) - 1, "square": np.sign(np.sin(ph)), "tri": 2 * np.abs(2 * ((f * t) % 1) - 1) - 1}[wave]
    a = np.minimum(1, t / env[0]); r = np.minimum(1, (dur - t) / env[1]); return x * a * r


def place(buf, x, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(x)); buf[i:j] += x[: j - i] * g


def make(name):
    bpm = {"m1": 132, "m2": 112, "m3": 128}[name]; beat = 60 / bpm; bars = 8; total = bars * 4 * beat; buf = np.zeros((int(SR * (total + 1.0)), 2))
    L = np.zeros(len(buf)); Rr = np.zeros(len(buf))
    chords = [(48, (60, 64, 67)), (45, (57, 60, 64)), (53, (60, 65, 69)), (43, (59, 62, 67))]      # C Am F G (bass, tam âm)
    scale = [60, 62, 64, 67, 69, 72, 74, 76]                                                         # C trưởng ngũ cung
    for bar in range(bars):
        bass, tri = chords[bar % 4]; t0 = bar * 4 * beat
        for k in range(4):
            tb = t0 + k * beat
            if name in ("m1", "m3"):
                place(L, tone(midi(bass), beat * .45, "tri") * .5, tb); place(Rr, tone(midi(bass), beat * .45, "tri") * .5, tb)
            else:
                place(L, tone(midi(bass), beat * .9, "saw", (.02, .2)) * .22, tb); place(Rr, tone(midi(bass), beat * .9, "saw", (.02, .2)) * .22, tb)
            if k % 2 == 0:   # trống đá (sine rơi tần số)
                t = np.arange(int(.12 * SR)) / SR; kick = np.sin(2 * np.pi * (110 * np.exp(-t * 28) + 40) * t) * np.exp(-t * 18); place(L, kick, tb, .5); place(Rr, kick, tb, .5)
            for h in (0, .5):   # hi-hat
                hh = rng.uniform(-1, 1, int(.03 * SR)) * np.exp(-np.arange(int(.03 * SR)) / (.008 * SR)); place(L, hh, tb + h * beat, .07); place(Rr, hh, tb + h * beat, .07)
        # hợp âm (mỗi 1/2 nhịp, kiểu "chạy")
        for k in range(8):
            for n_ in tri: place(L, tone(midi(n_), beat * .4, "square", (.005, .1)) * .05, t0 + k * beat / 2); place(Rr, tone(midi(n_), beat * .4, "square", (.005, .1)) * .05, t0 + k * beat / 2)
        # giai điệu: 8 nốt/ô nhịp, chọn trong ngũ cung, nốt đầu của mỗi ô nhịp là âm hợp âm
        prev = tri[0] + 12
        for k in range(8):
            if k == 0: note = tri[bar % 3] + 12
            else:
                cand = [s for s in scale if abs(s - prev) <= 4 and s != prev] or scale; note = int(rng.choice(cand))
            prev = note; dur = beat * (.9 if name != "m3" else .35); x = pluck(midi(note), dur) * .5 if name != "m2" else tone(midi(note), dur, "saw", (.01, .12)) * .16
            pan = .35 if k % 2 else .65; place(L, x, t0 + k * beat / 2, 1 - pan); place(Rr, x, t0 + k * beat / 2, pan)
    buf[:, 0] = L; buf[:, 1] = Rr; buf = buf[: int(SR * total)]; fade = int(.03 * SR); buf[:fade] *= np.linspace(0, 1, fade)[:, None]; buf[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return buf / max(1e-9, np.abs(buf).max()) * .85


if __name__ == "__main__":
    out = ROOT / "assets/music"; out.mkdir(parents=True, exist_ok=True)
    for n in [a for a in sys.argv[1:] if a in ("m1", "m2", "m3")] or ["m1", "m2", "m3"]:
        sf.write(out / f"ep01-{n}.wav", make(n).astype(np.float32), SR, subtype="PCM_16"); print("->", f"assets/music/ep01-{n}.wav")
