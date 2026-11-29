"""Tổng hợp SFX miền Tây (thư viện assets/sfx không có tiếng súng): súng nổ, đạn rít, gió, cựa leng keng.
Chạy: python tools/tao-sfx-cao-boi.py -> episodes/cao-boi/sfx/*.wav (44.1 kHz mono)"""
import numpy as np, wave, os
SR = 44100
OUT = os.path.join(os.path.dirname(__file__), '..', 'episodes', 'cao-boi', 'sfx')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

def save(name, x, gain=0.9):
    x = x / (np.abs(x).max() + 1e-9) * gain
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())

def lp(x, k):  # lọc thông thấp đơn giản
    c = np.cumsum(np.insert(x, 0, 0)); return (c[k:] - c[:-k]) / k

def env(n, a, d):  # attack/decay mũ
    t = np.arange(n) / SR; return np.minimum(t / a, 1) * np.exp(-t / d)

def gunshot(dur=1.6):
    n = int(SR * dur)
    crack = rng.standard_normal(n) * env(n, 0.001, 0.025)            # tiếng "đoàng" sắc
    boom = np.sin(2 * np.pi * (70 * np.exp(-np.arange(n) / SR * 18) + 28) * np.arange(n) / SR) * env(n, 0.002, 0.14)
    body = lp(rng.standard_normal(n + 40), 24)[:n] * env(n, 0.002, 0.12)
    dry = crack * 0.8 + boom * 1.1 + body * 1.4
    # vang vọng (3 tiếng dội)
    out = dry.copy()
    for dly, g in ((0.09, 0.45), (0.19, 0.28), (0.33, 0.16)):
        k = int(dly * SR); out[k:] += lp(dry, 60)[:n - k] * g if k < n else 0
    tail = lp(rng.standard_normal(n + 400), 200)[:n] * env(n, 0.05, 0.5) * 0.35
    return out + tail

def ricochet(dur=0.9):
    n = int(SR * dur); t = np.arange(n) / SR
    f = 3200 * np.exp(-t * 3.2) + 500
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.4 * np.sin(2.01 * ph)) * env(n, 0.003, 0.25) + rng.standard_normal(n) * env(n, 0.001, 0.02) * 0.4

def whoosh(dur=0.5):
    n = int(SR * dur); t = np.arange(n) / SR
    x = lp(rng.standard_normal(n + 200), 40)[:n]
    return x * np.sin(np.pi * t / dur) ** 2

def wind(dur=4.0):
    n = int(SR * dur); t = np.arange(n) / SR
    x = lp(rng.standard_normal(n + 800), 300)[:n]
    return x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t))

def spur(dur=0.5):
    n = int(SR * dur); out = np.zeros(n)
    for off, f in ((0.0, 4100), (0.07, 5200), (0.15, 4600), (0.24, 5600)):
        s = int(off * SR); m = n - s; tt = np.arange(m) / SR
        out[s:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 22) * 0.6
    return out

def swirl_whistle(dur=1.0):  # tiếng huýt "tuýt" hạ dần khi hoảng
    n = int(SR * dur); t = np.arange(n) / SR
    f = 1800 - 900 * t / dur
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.01, 0.6)

save('sung-no', gunshot())
save('dan-rit', ricochet())
save('vut', whoosh())
save('gio', wind(), 0.5)
save('cua-leng-keng', spur(), 0.7)
save('tuyt-roi', swirl_whistle(), 0.6)
print('xong ->', os.path.abspath(OUT))
