"""Chuyện Tôi Kể: hiệu ứng âm thanh và nhạc nền tổng hợp bằng numpy (mono, 48 kHz, float32 -1..1).
sfx(name) -> mảng; music(kind, giây) -> mảng lặp."""
import numpy as np, soundfile as sf
from pathlib import Path
SR = 48000
ASSETS = Path(__file__).resolve().parent.parent / "assets" / "sfx"
rng = np.random.default_rng(3)

def t(d): return np.arange(int(d * SR)) / SR
def env(n, a=0.005, r=0.1):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, min(n, int(r * SR)))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def decay(x, k): return x * np.exp(-k * np.arange(len(x)) / SR)
def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y
def fast_lp(x, fc):  # lọc thông thấp nhanh bằng FFT
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[f > fc] = 0; return np.fft.irfft(X, len(x))
def asset(prefix, i=1):
    for f in (ASSETS / f"{prefix}_{i}.ogg", *sorted(ASSETS.glob(f"{prefix}_*.ogg"))):
        if f.exists():
            a, sr = sf.read(str(f), dtype="float32"); a = a.mean(axis=1) if a.ndim > 1 else a
            if sr != SR: a = np.interp(np.linspace(0, len(a), int(len(a) * SR / sr), endpoint=False), np.arange(len(a)), a)
            return a.astype(np.float32)
    return np.zeros(int(0.2 * SR), np.float32)

def sfx(name):
    if name == "ting": x = t(0.9); return decay(np.sin(2 * np.pi * 1760 * x) + 0.4 * np.sin(2 * np.pi * 3520 * x), 6) * 0.5
    if name == "bell": x = t(1.6); return decay(sum(a * np.sin(2 * np.pi * f * x) for f, a in [(660, 1), (1650, .6), (2640, .4), (3300, .25)]), 3) * 0.35
    if name == "boing":
        x = t(0.55); f = 300 + 250 * np.sin(2 * np.pi * 9 * x) * np.exp(-3 * x) + 180 * np.exp(-6 * x)
        return decay(np.sin(2 * np.pi * np.cumsum(f) / SR), 3.5) * 0.6
    if name == "pop": x = t(0.12); f = 900 * np.exp(-30 * x) + 200; return decay(np.sin(2 * np.pi * np.cumsum(f) / SR), 28) * 0.8
    if name == "stamp":
        x = t(0.35); th = decay(np.sin(2 * np.pi * np.cumsum(120 * np.exp(-8 * x) + 55) / SR), 12); n = decay(rng.normal(size=len(x)), 40) * 0.5
        return (th + n) * 0.9
    if name == "whoosh":
        x = t(0.7); n = rng.normal(size=len(x)); y = fast_lp(n, 4000) * np.sin(np.pi * x / 0.7) ** 2
        return y / (np.abs(y).max() + 1e-6) * 0.5
    if name == "magic":
        out = np.zeros(int(1.2 * SR))
        for k, f in enumerate([1046, 1318, 1568, 2093, 2637, 3136]):
            s = int(k * 0.09 * SR); x = decay(np.sin(2 * np.pi * f * t(0.5)), 7) * 0.3; out[s:s + len(x)] += x[:len(out) - s]
        return out
    if name == "scratch":
        x = t(0.35); n = rng.normal(size=len(x)); f = np.sin(np.pi * x / 0.35) * 2500 + 600
        return fast_lp(n, 3000) * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(x), .01, .05) * 0.6
    if name == "trombone":
        out = np.zeros(int(2.4 * SR)); notes = [(0, 0.5, 233), (0.55, 0.5, 220), (1.1, 0.5, 208), (1.65, 0.75, 196)]
        for s0, d, f in notes:
            x = t(d); fr = f * (1 + 0.012 * np.sin(2 * np.pi * 6 * x)) * (np.linspace(1, 0.93, len(x)) if f == 196 else 1)
            ph = np.cumsum(fr) / SR; y = sum(np.sin(2 * np.pi * h * ph) / h for h in range(1, 7)); y = fast_lp(y, 1400) * env(len(x), .03, .08)
            s = int(s0 * SR); out[s:s + len(y)] += y[:len(out) - s] * 0.35
        return out
    if name == "knock": a = asset("go_nhe", 1); return np.concatenate([a, np.zeros(int(.18 * SR)), a, np.zeros(int(.18 * SR)), a])
    if name == "steps": a = asset("buoc_chan", 2); return np.concatenate([np.concatenate([a[:int(.25 * SR)], np.zeros(int(.12 * SR))]) for _ in range(5)])
    if name == "door": return asset("cua_mo", 1)
    if name == "thud": return asset("bop", 1) if False else (decay(np.sin(2 * np.pi * np.cumsum(90 * np.exp(-9 * t(.4)) + 45) / SR), 9) * 0.9)
    return np.zeros(int(0.1 * SR))

NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(f, d, bright=1.0):
    x = t(d); y = sum(a * np.sin(2 * np.pi * f * h * x) for h, a in [(1, 1), (2, .4 * bright), (3, .2 * bright)]); return decay(y, 9) * env(len(x), .003, .03)
def music(kind, seconds):
    bpm = {"vui": 118, "pizzi": 104, "sax": 92, "8bit": 126}[kind]; beat = 60 / bpm
    prog = {"vui": [60, 65, 67, 65], "pizzi": [57, 62, 64, 62], "sax": [60, 57, 53, 55], "8bit": [60, 67, 69, 65]}[kind]
    scale = [0, 2, 4, 7, 9, 12, 14]; minor = kind == "sax"
    if minor: scale = [0, 3, 5, 7, 10, 12, 15]
    bars = 8; n = int(bars * 4 * beat * SR) + SR; out = np.zeros(n)
    g = np.random.default_rng(5)
    for b in range(bars):
        root = prog[b % 4]
        for q in range(4):
            t0 = int((b * 4 + q) * beat * SR)
            if kind == "8bit":
                x = np.sign(np.sin(2 * np.pi * NOTE(root - 12) * t(beat))) * 0.18 * env(int(beat * SR), .005, .08); out[t0:t0 + len(x)] += x
            else:
                x = pluck(NOTE(root - 12), beat * 1.5, 0.5) * 0.5 if q % 2 == 0 else 0;
                if q % 2 == 0: out[t0:t0 + len(x)] += x[:n - t0]
            for e in range(2):  # hai nốt giai điệu mỗi phách
                deg = scale[g.integers(0, len(scale))]; f = NOTE(root + 12 + deg); d = beat / 2; s = t0 + int(e * d * SR)
                if kind == "8bit": y = np.sign(np.sin(2 * np.pi * f * t(d))) * 0.10 * env(int(d * SR), .004, .05)
                elif kind == "sax": y = fast_lp(np.sin(2 * np.pi * f * t(d)) + .5 * np.sin(4 * np.pi * f * t(d)), 2500) * 0.18 * env(int(d * SR), .03, .08)
                else: y = pluck(f, d * 1.6) * 0.22
                if g.random() < (0.85 if kind != "sax" else 0.55): out[s:s + len(y)] += y[:max(0, n - s)]
    out = out[:int(bars * 4 * beat * SR)]; out /= (np.abs(out).max() + 1e-6)
    reps = int(seconds * SR // len(out)) + 1; return np.tile(out, reps)[:int(seconds * SR)].astype(np.float32) * 0.8
