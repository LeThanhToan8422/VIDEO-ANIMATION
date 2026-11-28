"""Tăng tốc giọng một vai (giữ nguyên cao độ) bằng WSOLA. Bản gốc lưu ở .cache/giong/<tập>/cham/.
Dùng: tang-toc.py <tập> <vai> [hệ số=1.12] [nâng tông, nửa cung=0]"""
import sys, re, shutil, pathlib, numpy as np, soundfile as sf
ROOT = pathlib.Path(__file__).resolve().parent.parent

def wsola(x, rate, sr, win_ms=30, tol_ms=8):
    N = int(sr * win_ms / 1000) // 2 * 2; H = N // 2; tol = int(sr * tol_ms / 1000)
    w = np.hanning(N); n_out = int(len(x) / rate) + N
    y = np.zeros(n_out + N); norm = np.zeros(n_out + N)
    xp = np.concatenate([np.zeros(tol), x, np.zeros(N + tol)])
    prev = None; out_pos = 0
    while True:
        ideal = int(out_pos * rate) + tol
        if ideal + N + tol >= len(xp): break
        if prev is None: best = ideal
        else:  # tìm đoạn khớp sóng nhất với phần nối tiếp tự nhiên của đoạn trước
            target = xp[prev + H: prev + H + N]
            seg = xp[ideal - tol: ideal + tol + N]
            c = np.correlate(seg, target, mode='valid')
            best = ideal - tol + int(np.argmax(c))
        y[out_pos: out_pos + N] += xp[best: best + N] * w; norm[out_pos: out_pos + N] += w
        prev = best; out_pos += H
    norm[norm < 1e-6] = 1; y = y / norm
    return y[: int(len(x) / rate)]

def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ep, role = sys.argv[1], sys.argv[2]; rate = float(sys.argv[3]) if len(sys.argv) > 3 else 1.12; semi = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
    d = ROOT / 'episodes' / ep; bak = ROOT / '.cache' / 'giong' / ep / 'cham'; bak.mkdir(parents=True, exist_ok=True)
    lines = [l for l in open(d / 'script.txt', encoding='utf-8') if re.match(r'^[a-z0-9]+ *(\(.*?\))? *:', l)]
    tot0 = tot1 = 0
    for i, l in enumerate(lines, 1):
        if l.split()[0].split('(')[0] != role: continue
        f = d / 'voice' / f'{i:03d}.wav'; b = bak / f.name
        if not b.exists(): shutil.copy2(f, b)
        x, sr = sf.read(b); mono = x if x.ndim == 1 else x.mean(1)
        x = mono.astype(np.float64)
        if semi:  # nâng tông: đọc mẫu nhanh hơn p lần (cao độ ×p, ngắn đi p lần) rồi WSOLA bù về đúng tốc độ mong muốn
            p = 2 ** (semi / 12); n = int(len(x) / p); x = np.interp(np.arange(n) * p, np.arange(len(x)), x)
            y = wsola(x, rate / p, sr) if abs(rate / p - 1) > 0.01 else x
        else: y = wsola(x, rate, sr)
        sf.write(f, y.astype(np.float32), sr, subtype='PCM_16'); tot0 += len(mono) / sr; tot1 += len(y) / sr
    print(f'{ep}/{role}: {tot0:.0f}s → {tot1:.0f}s (×{rate})')

if __name__ == '__main__': main()
