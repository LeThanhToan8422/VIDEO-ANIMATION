"""Suy ra HÌNH MIỆNG từ file giọng (không chỉ độ to): với mỗi khung hình trả về độ mở (0..1) + hình miệng:
  'closed' (ngậm/âm môi/im lặng), 'ah' (há dọc), 'eh' (há ngang vừa), 'ee' (kéo ngang, hở răng), 'oh' (tròn vừa), 'oo' (tròn nhỏ chu), 'ss' (khe hẹp hở răng: âm xát).
Phương pháp: năng lượng + tỉ lệ cắt không + 2 formant đầu (F1/F2) bằng LPC bậc 12 trên khung 25 ms. Không phải nhận dạng âm vị, nhưng miệng đổi đúng kiểu theo nguyên âm/phụ âm xát/âm môi/khoảng lặng.
  from viseme import track ; t = track('giong.wav', fps=24) -> dict(open=ndarray, shape=list[str], voiced=ndarray)"""
import numpy as np
from scipy.linalg import solve_toeplitz
from scipy.signal import resample_poly, medfilt
try: import soundfile as sf
except Exception: sf = None


def _formants(frame, sr, order=12):
    x = frame * np.hanning(len(frame)); x = np.append(x[0], x[1:] - .97 * x[:-1])
    r = np.correlate(x, x, "full")[len(x) - 1: len(x) + order]
    if r[0] < 1e-9: return None
    try: a = solve_toeplitz(r[:order], r[1: order + 1])
    except Exception: return None
    roots = np.roots(np.concatenate(([1.0], -a))); roots = roots[np.imag(roots) > .01]
    ang = np.angle(roots); fr = ang * sr / (2 * np.pi); bw = -.5 * sr / (2 * np.pi) * 2 * np.log(np.abs(roots) + 1e-9)
    c = sorted([f for f, b in zip(fr, bw) if 90 < f < 4500 and b < 450])
    return c[:3] if len(c) >= 2 else None


def track(path, fps=24, lo_db=-38.0):
    if sf is None: raise RuntimeError("cần soundfile")
    x, sr = sf.read(path); x = (x if x.ndim == 1 else x.mean(1)).astype(np.float64)
    if sr != 16000: g = np.gcd(int(sr), 16000); x = resample_poly(x, 16000 // g, int(sr) // g); sr = 16000
    n = int(len(x) / sr * fps) + 1; win = int(.025 * sr); hop = sr / fps
    rms = np.zeros(n); zcr = np.zeros(n); F = [None] * n
    for i in range(n):
        c = int(i * hop); a, b = max(0, c - win // 2), min(len(x), c + win // 2); fr = x[a:b]
        if len(fr) < win // 2: continue
        rms[i] = np.sqrt((fr ** 2).mean()); zcr[i] = (np.abs(np.diff(np.sign(fr))) > 0).mean()
        if rms[i] > 1e-4: F[i] = _formants(fr if len(fr) == win else np.pad(fr, (0, win - len(fr))), sr)
    ref = np.percentile(rms[rms > 0], 97) if (rms > 0).any() else 1.0
    db = 20 * np.log10(np.maximum(rms / ref, 1e-5)); voiced = (db > lo_db) & (zcr < .30); speech = db > lo_db - 6
    open_ = np.zeros(n); shape = ["closed"] * n
    for i in range(n):
        if not speech[i]: continue
        lev = np.clip((db[i] - lo_db) / (-lo_db), 0, 1)                         # độ to 0..1
        f = F[i]
        if not voiced[i]:                                                        # phụ âm xát (s, sh, f): khe hẹp hở răng
            shape[i] = "ss"; open_[i] = .22 * lev + .08; continue
        f1, f2 = (f[0], f[1]) if f else (500, 1500)
        ob = np.clip(.12 + (f1 - 250) / 800, .1, 1.0)                           # F1 cao => há rộng
        if f2 < 1150 and f1 < 520: shape[i] = "oo"; ob = min(ob, .38)
        elif f1 > 650: shape[i] = "ah"
        elif f2 > 1950 and f1 < 480: shape[i] = "ee"; ob = min(ob, .45)
        elif f2 < 1350: shape[i] = "oh"; ob = min(ob, .6)
        else: shape[i] = "eh"
        open_[i] = float(np.clip(ob * (.45 + .75 * lev), 0, 1))
    # làm mượt: bỏ khung lẻ, giữ hình giữa các khung gần nhau, đóng miệng khi tụt năng lượng (âm môi b/m/p)
    open_ = medfilt(open_, 3); sh = np.array(shape, dtype=object)
    for i in range(1, n - 1):
        if sh[i] != sh[i - 1] and sh[i - 1] == sh[i + 1]: sh[i] = sh[i - 1]
    for i in range(n):
        if open_[i] < .06: sh[i] = "closed"
    return dict(open=open_, shape=list(sh), voiced=voiced.astype(int), fps=fps, db=db)
