"""Lớp âm nền cho bản dựng: âm trường theo cảnh (tiếng phòng / phố / gió-chim) + nhạc nền tự hạ khi có giọng (ducking).
Dùng trong tools/dung-epNN.py:  bed(tl, total, SR, vo)  -> mảng float32 cùng độ dài với `au`, cộng thẳng vào âm thanh.
  tl: dòng thời gian (mỗi sự kiện có t0, sc); vo: mảng chỉ có giọng (để hạ nhạc khi nói).
Nguồn: assets/am-truong/, assets/nhac-nen/ (CC0, xem assets/sfx/NGUON.md). Tiếng phòng trong nhà dựng bằng nhiễu lọc."""
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve  # tích chập nhanh (np.convolve với cửa sổ 0.5s mất ~40 phút/tập)
ROOT = Path(__file__).resolve().parent.parent; AM = ROOT / "assets" / "am-truong"; NH = ROOT / "assets" / "nhac-nen"
# Mức (RMS) mong muốn: tiếng nền rất nhỏ, chỉ để lấp khoảng lặng
ROOM, STREET, BIRDS, WIND = 0.006, 0.020, 0.010, 0.018
MUSIC_GAP, MUSIC_DUCK = 0.040, 0.014          # nhạc khi không có giọng / khi có giọng
SCENE = {"s1": ("room", "daisy"), "s2": ("room", "chill_lofi"), "s3": ("street", "flowerbed_fields"), "s4": ("room", "bleu"), "s5": ("room", "chill_lofi"),
         "s6": ("room", "daisy"), "s7": ("room", "bleu"), "s8": ("wind", "daisy"), "s9": ("room", "flowerbed_fields"), "o": ("room", "flowerbed_fields")}
EP_SCENE = {"ep04": {"s6": ("wind", "daisy"), "s7": ("room", "bleu"), "s8": ("room", "chill_lofi"), "s9": ("room", "flowerbed_fields")},
            "ep06": {"s1": ("room", "chill_lofi"), "s4": ("room", "bleu"), "s5": ("room", "bleu"), "s7": ("room", "daisy")},
            "ep07": {"s%d" % i: ("room", t) for i, t in zip(range(1, 11), ["daisy", "bleu", "bleu", "chill_lofi", "bleu", "bleu", "chill_lofi", "bleu", "daisy", "flowerbed_fields"])}}
SCENE.update(EP_SCENE.get(__import__("os").environ.get("TAP", ""), {}))
_cache = {}

def _load(path, sr):
    if (path, sr) in _cache: return _cache[(path, sr)]
    a, r = sf.read(str(path), dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    if r != sr:
        n = int(len(a) * sr / r); a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype("float32")
    a = a / (np.sqrt((a ** 2).mean()) + 1e-9)       # chuẩn hoá RMS = 1
    _cache[(path, sr)] = a; return a

def _loop(a, n, off, sr, xf=1.0):
    """Lặp mảng a đủ n mẫu, bắt đầu từ off; nối các vòng bằng chuyển mờ xf giây."""
    x = min(int(xf * sr), len(a) // 4); out = a[off % len(a):].copy(); fo = np.linspace(1, 0, x, dtype="float32")
    while len(out) < n:
        out[-x:] = out[-x:] * fo + a[:x] * (1 - fo); out = np.concatenate([out, a[x:]])
    return out[:n]

def _room(n, sr, rng):
    """Tiếng phòng yên: nhiễu nâu lọc thấp + hơi 'thở' rất chậm."""
    w = rng.standard_normal(n).astype("float32"); b = np.cumsum(w); b -= fftconvolve(b, np.ones(sr // 2) / (sr // 2), mode="same")
    k = np.hanning(int(sr * 0.004) * 2 + 1); k /= k.sum(); b = fftconvolve(b, k, mode="same")
    b = b / (np.sqrt((b ** 2).mean()) + 1e-9); t = np.arange(n) / sr
    return (b * (1 + 0.15 * np.sin(2 * np.pi * 0.07 * t))).astype("float32")

def _fade(n, sr, fi, fo):
    g = np.ones(n, dtype="float32"); a, b = int(fi * sr), int(fo * sr)
    if a: g[:min(a, n)] = np.linspace(0, 1, min(a, n))
    if b: g[-min(b, n):] = np.minimum(g[-min(b, n):], np.linspace(1, 0, min(b, n)))
    return g

def bed(tl, total, SR, vo):
    n = int(total * SR) + SR; rng = np.random.default_rng(7); out = np.zeros(n, dtype="float32")
    groups = []                                    # (cảnh, bắt đầu giây)
    for ev in tl:
        if not groups or groups[-1][0] != ev["sc"]: groups.append((ev["sc"], ev["t0"]))
    segs = [(sc, t0, groups[i + 1][1] if i + 1 < len(groups) else total) for i, (sc, t0) in enumerate(groups)]
    amb = np.zeros(n, dtype="float32"); mus = np.zeros(n, dtype="float32")
    for k, (sc, t0, t1) in enumerate(segs):
        kind, track = SCENE.get(sc, ("room", "daisy")); xf = 1.5
        s0 = max(0, int((t0 - 0.3) * SR)); s1 = min(n, int((t1 + 0.3) * SR)); m = s1 - s0
        if m <= 2 * SR // 10: continue
        if kind == "room": a = _room(m, SR, rng) * ROOM
        elif kind == "street": a = _loop(_load(AM / "pho_xe_co.ogg", SR), m, int(rng.integers(0, 20 * SR)), SR) * STREET + _loop(_load(AM / "cong_vien_chim.wav", SR), m, int(rng.integers(0, 100 * SR)), SR) * BIRDS * 0.6
        else: a = _loop(_load(AM / "cong_vien_gio.wav", SR), m, int(rng.integers(0, 100 * SR)), SR) * WIND + _loop(_load(AM / "cong_vien_chim.wav", SR), m, int(rng.integers(0, 100 * SR)), SR) * BIRDS
        a += _room(m, SR, rng) * ROOM * 0.5
        amb[s0:s1] += a * _fade(m, SR, xf, xf)
        f = next(NH.glob(track + ".*")); mu = _loop(_load(f, SR), m, (k * 17 * SR) % len(_load(f, SR)), SR) * _fade(m, SR, xf, xf)
        mus[s0:s1] += mu
    # ducking: bao giọng -> hạ nhạc khi có người nói (tấn công nhanh, nhả chậm)
    fr = SR // 100; nf = n // fr; env = np.abs(vo[:nf * fr]).reshape(nf, fr).mean(1); env = np.convolve(env, np.ones(10) / 10, mode="same")
    flag = (env > 0.012).astype("float32"); sm = np.empty(nf, dtype="float32"); v = 0.0; up, dn = 1 - np.exp(-1 / 8), 1 - np.exp(-1 / 60)
    for i in range(nf):
        v += (flag[i] - v) * (up if flag[i] > v else dn); sm[i] = v
    sm = np.interp(np.arange(n) / fr, np.arange(nf), sm).astype("float32")
    level = MUSIC_GAP + (MUSIC_DUCK - MUSIC_GAP) * np.clip(sm, 0, 1)
    out = amb + mus * level
    return out.astype("float32")
