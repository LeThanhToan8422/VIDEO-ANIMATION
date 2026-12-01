"""Phân tích giọng nói -> chuỗi khẩu hình (viseme) theo khung, cho nhân vật WEIRD TOWN.
  python tools/wt-lipsync.py <file.wav> [fps=24] [ra.json]
Phương pháp (không cần văn bản, hợp mọi ngôn ngữ): chia khung theo fps; mỗi khung tính năng lượng, tỉ lệ cắt-không (ZCR) và hai formant F1/F2 bằng LPC.
  - im lặng / năng lượng thấp  -> talk=0 (biểu cảm nền hiện ra)
  - năng lượng tụt sâu giữa lời -> MBP (ngậm: m, b, p)
  - ma sát (ZCR cao, vô thanh)  -> FV (răng-môi)
  - nguyên âm theo F1/F2: F1 cao -> AI (há to) hoặc O (nếu F2 thấp); F1 trung -> E hoặc O; F1 thấp -> E (i) hoặc U (u/ư)
Viseme: 0 MBP | 1 AI | 2 E | 3 O | 4 U | 5 FV | 6 L | 7 REST.   Ra: JSON {fps, duration, frames:[[talk, mouth], ...]}."""
import json, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly, medfilt

SR = 16000


def load(path):
    sr, x = wavfile.read(path); x = x.astype(np.float64)
    if x.ndim > 1: x = x.mean(axis=1)
    x /= max(1e-9, np.abs(x).max())
    if sr != SR:
        from math import gcd
        g = gcd(sr, SR); x = resample_poly(x, SR // g, sr // g)
    return x


def lpc(frame, order=14):
    w = frame * np.hamming(len(frame)); r = np.correlate(w, w, "full")[len(w) - 1:len(w) + order]
    if r[0] < 1e-9: return None
    a = np.zeros(order + 1); a[0] = 1.0; e = r[0]
    for i in range(1, order + 1):
        k = -(r[i] + np.dot(a[1:i], r[i - 1:0:-1])) / e; a[1:i + 1] = a[1:i + 1] + k * a[i - 1::-1][:i] if False else a[1:i + 1]
        prev = a.copy(); a[i] = k
        for j in range(1, i): a[j] = prev[j] + k * prev[i - j]
        e *= (1 - k * k)
        if e < 1e-12: break
    return a


def formants(frame):
    pre = np.append(frame[0], frame[1:] - 0.97 * frame[:-1]); a = lpc(pre)
    if a is None: return None
    rts = [z for z in np.roots(a) if z.imag > 0.01]; fr = []
    for z in rts:
        f = np.arctan2(z.imag, z.real) * SR / (2 * np.pi); bw = -np.log(abs(z)) * SR / np.pi
        if 200 < f < 3800 and bw < 420: fr.append(f)
    fr.sort()
    return fr[:3] if len(fr) >= 2 else None


def analyse(x, fps=24):
    hop = SR / fps; n = int(len(x) / hop); win = int(.032 * SR)
    en = np.zeros(n); zcr = np.zeros(n); F = [None] * n; cen = np.zeros(n)
    for i in range(n):
        c = int((i + .5) * hop); fr = x[max(0, c - win // 2):c + win // 2]
        if len(fr) < win // 2: continue
        en[i] = 20 * np.log10(np.sqrt(np.mean(fr ** 2)) + 1e-6); zcr[i] = np.mean(np.abs(np.diff(np.sign(fr)))) / 2
        sp = np.abs(np.fft.rfft(fr * np.hanning(len(fr)))); fq = np.fft.rfftfreq(len(fr), 1 / SR); cen[i] = (sp * fq).sum() / max(sp.sum(), 1e-9)
        F[i] = formants(fr)
    floor = np.percentile(en, 10); peak = np.percentile(en, 95); thr = max(floor + 10, peak - 28)
    talk = (en > thr).astype(int); talk = medfilt(talk, 3).astype(int)
    mouth = np.full(n, 7)
    for i in range(n):
        if not talk[i]: continue
        voiced = zcr[i] < .22 and F[i] is not None
        if not voiced and (zcr[i] >= .22 or cen[i] > 2800): mouth[i] = 5; continue          # ma sát -> răng môi
        if F[i] is None: mouth[i] = 2; continue
        f1, f2 = F[i][0], F[i][1]
        if f1 > 620: mouth[i] = 3 if f2 < 1150 else 1
        elif f1 > 440: mouth[i] = 3 if f2 < 1050 else 2
        else: mouth[i] = 2 if f2 > 1700 else 4
    # đóng môi (m,b,p): năng lượng tụt sâu giữa hai khung nói
    for i in range(1, n - 1):
        if talk[i] and en[i] < max(en[i - 1], en[i + 1]) - 9 and talk[i - 1] and talk[i + 1]: mouth[i] = 0
    # làm mượt: viseme giữ tối thiểu 2 khung (không nhấp nháy)
    sm = mouth.copy()
    for i in range(1, n - 1):
        if talk[i] and sm[i] != sm[i - 1] and sm[i] != sm[i + 1] and sm[i - 1] == sm[i + 1]: sm[i] = sm[i - 1]
    # lề: mở/khép miệng một khung trước-sau đoạn nói
    t2 = talk.copy()
    for i in range(n):
        if talk[i]: t2[max(0, i - 1)] = 1; t2[min(n - 1, i + 1)] = 1
    for i in range(n):
        if t2[i] and not talk[i]: sm[i] = 0 if i > 0 and talk[i - 1] else 4
    return t2, sm, en


if __name__ == "__main__":
    wav = sys.argv[1]; fps = int(sys.argv[2]) if len(sys.argv) > 2 else 24; out = sys.argv[3] if len(sys.argv) > 3 else wav.rsplit(".", 1)[0] + ".lipsync.json"
    x = load(wav); t, m, en = analyse(x, fps)
    json.dump(dict(fps=fps, duration=len(x) / SR, frames=[[int(a), int(b)] for a, b in zip(t, m)]), open(out, "w"))
    names = "MBP AI E O U FV L REST".split()
    print(f"{len(t)} khung, {t.sum()} khung nói; viseme:", {names[k]: int((m[t == 1] == k).sum()) for k in range(8)})
    print(" ".join(names[b][0] + ("" if a else "_") if a else "." for a, b in zip(t, m)))
    print("->", out)
