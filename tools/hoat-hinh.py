"""Chuyển động nhân vật cho ảnh tĩnh: tách nhân vật khỏi nền (rembg isnet-anime), vá nền, rồi nhún/nhảy/rung/rũ nhân vật theo kiểu (act).
  python tools/hoat-hinh.py mask <thư mục ảnh> <thư mục mask> [id ...]      # tạo mask (chạy 1 lần, bằng python hệ thống có rembg)
Dùng trong dựng: from hoat-hinh import render   (xem dung-ep03.py, tuỳ chọn act=talk|jump|shake|droop|sway|pop)
Kiểu: talk = nhún nhẹ theo độ to của giọng; jump = nhảy 2 nhịp (vui/hét); shake = rung (sốc/giận); droop = rũ xuống (chán nản); sway = lắc nhẹ; pop = giật nảy lên 1 nhịp."""
import subprocess, sys
import numpy as np
from pathlib import Path

def make_masks(src, dst, ids=None):
    from PIL import Image
    from rembg import remove, new_session
    ss = new_session("isnet-anime"); Path(dst).mkdir(parents=True, exist_ok=True)
    for f in sorted(Path(src).glob("*.png")):
        if f.stem == "black" or (ids and f.stem not in ids) or (Path(dst) / f.name).exists(): continue
        m = remove(Image.open(f).convert("RGB"), session=ss, only_mask=True); m.save(Path(dst) / f.name); print("mask", f.stem, flush=True)

def clean_mask(m):
    """Ngưỡng cứng + giữ các mảng lớn (bỏ đồ đạc mờ bị lẫn)."""
    import cv2
    b = (m > 150).astype("uint8")
    n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    keep = np.zeros_like(b)
    if n > 1:
        big = st[1:, cv2.CC_STAT_AREA].max()
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] >= 0.12 * big: keep[lab == i] = 1
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    return keep

def pose(style, t, dur, env):
    """-> (dx, dy, sx, sy, rot) theo giây t; đơn vị dy/dx theo tỉ lệ cao khung hình, rot độ."""
    if style == "talk":
        return 0, -0.004 * env, 1 - 0.006 * env, 1 + 0.018 * env, 0.3 * np.sin(t * 6) * env
    if style == "jump":
        ph = (t * 2.2) % 1.0; h = 4 * ph * (1 - ph) if t < 1.9 else 0
        return 0, -0.07 * h, 1 - 0.03 * h, 1 + 0.05 * h, 0
    if style == "pop":
        h = max(0.0, 1 - t / 0.35); return 0, -0.045 * h, 1 - 0.03 * h, 1 + 0.06 * h, 0
    if style == "shake":
        return 0.006 * np.sin(t * 38), 0.003 * np.cos(t * 31), 1, 1, 0.6 * np.sin(t * 29)
    if style == "droop":
        k = min(1.0, t / 0.9); return 0, 0.02 * k, 1 + 0.015 * k, 1 - 0.05 * k, 3.0 * k
    if style == "sway":
        return 0.004 * np.sin(t * 2.2), 0, 1, 1, 1.4 * np.sin(t * 2.2)
    return 0, 0, 1, 1, 0

def render(img_path, mask_path, n, env, style, cam, out, ff, VW=1920, VH=1080, FPS=24):
    """n khung; env = mảng độ to giọng 0..1 (độ dài n); cam = (zoom đầu, zoom cuối) của máy quay."""
    import cv2
    im = cv2.imread(str(img_path)); im = cv2.resize(im, (VW, VH), interpolation=cv2.INTER_LANCZOS4)
    m = cv2.imread(str(mask_path), 0); m = cv2.resize(m, (VW, VH), interpolation=cv2.INTER_LINEAR)
    k = clean_mask(m); k = cv2.dilate(k, np.ones((5, 5), np.uint8))
    bg = cv2.inpaint(im, cv2.dilate(k, np.ones((25, 25), np.uint8)) * 255, 7, cv2.INPAINT_TELEA)
    alpha = cv2.GaussianBlur(k.astype("float32"), (5, 5), 0)[..., None]
    ys, xs = np.nonzero(k); ax, ay = (xs.min() + xs.max()) / 2, ys.max()  # mốc ở chân
    p = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-",
                          "-frames:v", str(n), "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    fg = (im.astype("float32") * alpha)
    for f in range(n):
        t = f / FPS; e = float(env[min(f, len(env) - 1)]) if len(env) else 0
        dx, dy, sx, sy, rot = pose(style, t, n / FPS, e)
        th = np.deg2rad(rot); R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]) @ np.diag([sx, sy])
        tt = np.array([ax + dx * VW, ay + dy * VH]) - R @ np.array([ax, ay]); M = np.hstack([R, tt[:, None]]).astype("float32")
        w = cv2.warpAffine(fg, M, (VW, VH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        wa = cv2.warpAffine(alpha[..., 0], M, (VW, VH), flags=cv2.INTER_LINEAR)[..., None]
        frame = bg.astype("float32") * (1 - wa) + w
        z = cam[0] + (cam[1] - cam[0]) * f / max(1, n - 1)
        if abs(z - 1) > 1e-4:
            cw, ch = VW / z, VH / z; x0, y0 = (VW - cw) / 2, (VH - ch) / 2
            frame = cv2.warpAffine(frame, np.array([[z, 0, -x0 * z], [0, z, -y0 * z]], dtype="float32"), (VW, VH), flags=cv2.INTER_LINEAR)
        p.stdin.write(np.clip(frame, 0, 255).astype("uint8").tobytes())
    p.stdin.close(); return p.wait()

if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "mask": make_masks(sys.argv[2], sys.argv[3], set(sys.argv[4:]) or None)
    else: sys.exit(__doc__)
