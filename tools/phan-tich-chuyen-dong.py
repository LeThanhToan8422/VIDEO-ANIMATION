"""Đo CHUYỂN ĐỘNG của video mẫu bằng số (vì mình chỉ xem được ảnh tĩnh): python tools/phan-tich-chuyen-dong.py <video> <từ-giây> <đến-giây> [fps=12]
Ra từng giây/khung: CẮT (đổi cảnh đột ngột), TRƯỢT/LIA (dịch ngang/dọc đều), ZOOM (phóng/thu), RUNG (chuyển động mạnh, ngắn), ĐỘNG (chuyển động cục bộ như lửa, nhân vật cử động).
Cách đo: khung xám 160x90; mức khác biệt trung bình, dịch chuyển bằng tương quan pha (FFT), zoom bằng thử vài hệ số co giãn."""
import sys, subprocess, numpy as np, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
FF = str(ROOT / '.venv-tts/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe')
W, H = 160, 90
def frames(video, t0, t1, fps):
    cmd = [FF, '-ss', str(t0), '-t', str(t1 - t0), '-i', video, '-vf', f'fps={fps},scale={W}:{H},format=gray', '-f', 'rawvideo', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (W * H); return np.frombuffer(raw, np.uint8)[:n * W * H].reshape(n, H, W).astype(np.float32)
def shift(a, b):
    A = np.fft.fft2(a - a.mean()); B = np.fft.fft2(b - b.mean()); R = A * np.conj(B); R /= (np.abs(R) + 1e-6)
    r = np.fft.ifft2(R).real; iy, ix = np.unravel_index(np.argmax(r), r.shape)
    if iy > H // 2: iy -= H
    if ix > W // 2: ix -= W
    return ix, iy, r.max()
def zoom(a, b):
    best = (np.abs(a - b).mean(), 1.0); cy, cx = H / 2, W / 2
    ys, xs = np.mgrid[0:H, 0:W]
    for s in (0.94, 0.97, 1.03, 1.06):
        u = np.clip((xs - cx) / s + cx, 0, W - 1).astype(int); v = np.clip((ys - cy) / s + cy, 0, H - 1).astype(int)
        d = np.abs(a[v, u] - b).mean()
        if d < best[0] - 0.5: best = (d, s)
    return best[1]
def main():
    video, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); fps = float(sys.argv[4]) if len(sys.argv) > 4 else 12
    F = frames(video, t0, t1, fps); print(f'{len(F)} khung @ {fps}fps từ {t0}s đến {t1}s')
    ev = []
    for i in range(1, len(F)):
        a, b = F[i - 1], F[i]; d = np.abs(a - b).mean(); dx, dy, pk = shift(a, b); z = zoom(a, b); t = t0 + i / fps
        tag = ''
        if d > 28: tag = 'CẮT'
        elif pk > 0.35 and (abs(dx) >= 3 or abs(dy) >= 3) and d > 6: tag = f'TRƯỢT dx={dx:+d} dy={dy:+d}'
        elif z != 1.0: tag = f'ZOOM x{z:.2f}'
        elif d > 9: tag = 'RUNG/ĐỘNG MẠNH'
        elif d > 1.6: tag = 'ĐỘNG nhẹ'
        ev.append((t, d, tag))
    # gộp thành đoạn cùng loại
    cur = None
    for t, d, tag in ev:
        k = tag.split(' ')[0] if tag else '-'
        if cur and cur[0] == k and t - cur[2] < 0.3: cur[2] = t; cur[3].append(d)
        else:
            if cur: print(f'{cur[1]:7.2f}–{cur[2]:6.2f}s  {cur[0]:14s} (mức {np.mean(cur[3]):.1f})  {cur[4]}')
            cur = [k, t, t, [d], tag]
    if cur: print(f'{cur[1]:7.2f}–{cur[2]:6.2f}s  {cur[0]:14s} (mức {np.mean(cur[3]):.1f})  {cur[4]}')
if __name__ == '__main__': main()
