"""Hoạt hình theo khung cho nhân vật FLUX (không vẽ bằng code): căn khung, luân phiên, mặt nói mấp máy + chớp mắt.
Dùng như thư viện trong tools/dung-cao-boi-hoat-hinh.py. Khung lấy từ episodes/cao-boi/hoat-hinh/<tên>-s<seed>.png."""
import os, math, random
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DIR = os.path.join(ROOT, 'episodes', 'cao-boi', 'hoat-hinh')

def cutout(path, tol=70):
    im = Image.open(path).convert('RGB')
    a = np.asarray(im).astype(np.int16)
    bg = np.median(np.concatenate([a[:8, :8].reshape(-1, 3), a[:8, -8:].reshape(-1, 3)]), axis=0)
    cand = np.abs(a - bg).max(axis=2) < tol
    lab, _ = ndimage.label(cand)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    alpha = ~np.isin(lab, list(border))
    alpha = ndimage.binary_erosion(alpha, iterations=1).astype(np.uint8) * 255
    alpha = np.asarray(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(1.1)))
    return Image.fromarray(np.dstack([np.asarray(im), alpha]).astype(np.uint8), 'RGBA')

class Frame:
    """một khung đã cắt nền (bỏ cả bóng đất dính trong ảnh) + điểm neo để các khung khớp nhau.
    mode 'body': neo ngang = trọng tâm phần thân (30-65% chiều cao), neo dọc = đường đất chung của bộ khung.
    mode 'head': neo ngang = trọng tâm phần mũ (40% trên), neo dọc = đỉnh mũ."""
    def __init__(self, name, seed=2, mode='body', ground=None):
        self.name = name; self.mode = mode
        path = os.path.join(DIR, f'{name}-s{seed}.png')
        self.im = cutout(path, 110)
        al = np.asarray(self.im.getchannel('A')) > 128
        ys, xs = np.where(al)
        y0, y1 = ys.min(), ys.max(); self.top = float(y0)
        if mode == 'head':
            m = (ys < y0 + 0.4 * (y1 - y0)); self.cx = float(xs[m].mean()); self.ground = self.top
        else:
            m = (ys > y0 + 0.30 * (y1 - y0)) & (ys < y0 + 0.65 * (y1 - y0)); self.cx = float(xs[m].mean())
            self.ground = ground if ground is not None else float(y1)
        self.shadow_bottom = float(np.where(np.asarray(cutout(path, 70).getchannel('A')) > 128)[0].max())

def load_set(names, seed=2, mode='body'):
    fs = [Frame(n, seed, mode) for n in names]
    if mode == 'body':
        g = float(np.median([f.shadow_bottom for f in fs])) - 14   # tâm bóng đất ~ đáy bóng - 14px
        for f in fs: f.ground = g
    return fs

def blit(frame_img, fr, x, ground_y, scale, flip=False):
    """dán khung fr: neo ngang ở x, neo dọc (đất hoặc đỉnh mũ) ở ground_y"""
    im = fr.im
    sp = im.resize((max(2, int(im.width * scale)), max(2, int(im.height * scale))), Image.BILINEAR)
    cx = fr.cx * scale; gy = fr.ground * scale
    if flip: sp = sp.transpose(Image.FLIP_LEFT_RIGHT); cx = sp.width - cx
    frame_img.alpha_composite(sp, (int(x - cx), int(ground_y - gy)))

def cycle(names, fps_anim, t):
    """chu kỳ lặp: trả chỉ số khung tại thời điểm t"""
    return int(t * fps_anim) % len(names)

# ---- mặt nói: miệng theo âm lượng, chớp mắt ngẫu nhiên có hạt giống
def envelope(wav_samples, sr, fps=30):
    n = int(len(wav_samples) / sr * fps) + 1
    env = np.zeros(n)
    hop = sr / fps
    for i in range(n):
        seg = wav_samples[int(i * hop): int((i + 1) * hop)]
        env[i] = np.sqrt(np.mean(seg ** 2)) if len(seg) else 0
    env = env / (env.max() + 1e-9)
    return env

def mouth_for(env_val, t, prev_open):
    """chọn miệng: 0 đóng, 1 hé, 2 to, 3 tròn — luân phiên để nhìn tự nhiên"""
    if env_val < 0.08: return 0
    if env_val < 0.25: return 1
    if env_val < 0.55: return 3 if int(t * 12) % 3 == 0 else 1
    return 2 if int(t * 10) % 2 == 0 else 3

def blink_times(duration, seed=3, mean_gap=3.2):
    rnd = random.Random(seed); t = rnd.uniform(0.8, 2.0); out = []
    while t < duration:
        out.append(t); t += rnd.uniform(mean_gap * 0.6, mean_gap * 1.4)
    return out

def is_blinking(t, times, dur=0.14):
    return any(b <= t < b + dur for b in times)
