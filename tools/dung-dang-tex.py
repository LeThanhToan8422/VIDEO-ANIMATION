"""HOẠT HÌNH GIỚI HẠN từ thư viện tư thế FLUX của Tex: đổi nhanh giữa các dáng + co giãn/lấy đà/rung/loé súng/bụi/sao quay, SFX khớp nhịp.
  python tools/dung-dang-tex.py   → output/dang-tex.mp4  (đoạn thử "chào → rút súng → bắn → giật mình nhảy → ngã", ~7,4 s)
Tư thế: episodes/cao-boi/dang/dang-<tên>-s1.png (job Kaggle toon-tranh-dang); code chỉ cắt nền, co giãn, xoay, vẽ hiệu ứng nhỏ, ghép âm."""
import importlib.util, math, os, random, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
spec = importlib.util.spec_from_file_location('hk', os.path.join(ROOT, 'tools', 'hoat-hinh-khung.py'))
hk = importlib.util.module_from_spec(spec); spec.loader.exec_module(hk)
DANG = os.path.join(ROOT, 'episodes', 'cao-boi', 'dang'); SFX = os.path.join(ROOT, 'episodes', 'cao-boi', 'sfx'); SFXL = os.path.join(ROOT, 'assets', 'sfx')
FF = os.path.join(ROOT, '.venv-tts', 'Lib', 'site-packages', 'imageio_ffmpeg', 'binaries', 'ffmpeg-win-x86_64-v9.0.2.exe')
OW, OH, FPS = 1280, 720, 30
GROUND, X0, SC = 665, 380, 0.62


class Sprite:
    def __init__(self, name, seed=1):
        im = hk.cutout(os.path.join(DANG, f'dang-{name}-s{seed}.png'), 110)
        bb = im.getchannel('A').point(lambda v: 255 if v > 128 else 0).getbbox(); self.im = im.crop(bb)
        a = np.asarray(self.im.getchannel('A')) > 128; h = a.shape[0]; ys, xs = np.where(a[int(h * .35):int(h * .7)])
        self.cx = float(xs.mean()); self.w, self.h = self.im.size


POSES = {}
def pose(n):
    if n not in POSES: POSES[n] = Sprite(n)
    return POSES[n]


def put(canvas, sp, x, y, sx=1.0, sy=1.0, rot=0.0, alpha=1.0):
    """dán sprite: neo = giữa đáy tại (x,y); co giãn sx,sy và xoay `rot` độ quanh neo."""
    w, h = max(2, int(sp.w * SC * sx)), max(2, int(sp.h * SC * sy))
    im = sp.im.resize((w, h), Image.BILINEAR)
    if alpha < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    ax = sp.cx * SC * sx
    if abs(rot) > 0.01:
        r = math.radians(rot); cxr, cyr = w / 2 - ax, -h / 2   # tâm sprite so với neo (đáy)
        im = im.rotate(-rot, expand=True, resample=Image.BICUBIC)
        nx = cxr * math.cos(r) - cyr * math.sin(r); ny = cxr * math.sin(r) + cyr * math.cos(r)
        canvas.alpha_composite(im, (int(x + nx - im.width / 2), int(y + ny - im.height / 2)))
    else:
        canvas.alpha_composite(im, (int(x - ax), int(y - h)))


def star(d, cx, cy, r, fill, n=5, inner=0.45, rot=0.0):
    pts = []
    for i in range(n * 2):
        rr = r if i % 2 == 0 else r * inner; a = rot + math.pi * i / n - math.pi / 2
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


def font(sz):
    try: return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', sz)
    except Exception: return ImageFont.load_default()


def caption(canvas, txt, lt, size=64, color=(255, 224, 40)):
    d = ImageDraw.Draw(canvas); f = font(size); pop = min(1.0, lt / 0.16); tx = 700; maxw = OW - tx - 30
    lines, cur = [], ''
    for w_ in txt.split():
        t2 = (cur + ' ' + w_).strip()
        if d.textbbox((0, 0), t2, font=f, stroke_width=7)[2] <= maxw: cur = t2
        else: lines.append(cur); cur = w_
    lines.append(cur); ty = OH // 2 - 40 * len(lines)
    for k, ln in enumerate(lines): d.text((tx + 24 * (1 - pop), ty + k * 78), ln, font=f, fill=color, stroke_width=7, stroke_fill=(20, 14, 12))


def ease_out_back(u):
    u = max(0.0, min(1.0, u)); return 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2


# ---- kịch bản: (bắt đầu, kết thúc, dáng, chữ, màu chữ, cỡ chữ)
SEGS = [
    (0.0, 1.5, 'dung', 'Nghe cho rõ đây!', (255, 224, 40), 64),
    (1.5, 2.9, 'chong-hong', 'Tao là cảnh sát trưởng Tex!', (255, 224, 40), 60),
    (2.9, 3.5, 'rut-sung', '', (255, 224, 40), 64),
    (3.5, 4.6, 'ban', 'ĐOÀNG!', (255, 90, 60), 96),
    (4.6, 5.6, 'nhay', 'Á Á Á!!!', (255, 224, 40), 88),
    (5.6, 7.4, 'nga', 'Ui da... sao lại hết đạn...', (255, 224, 40), 56),
]
TOTAL = SEGS[-1][1]
SFX_EVENTS = [(2.95, os.path.join(SFX, 'vut.wav'), 1.0), (3.52, os.path.join(SFX, 'sung-no.wav'), 1.0),
              (4.62, os.path.join(SFX, 'tuyt-roi.wav'), 0.9), (5.55, os.path.join(SFXL, 'bop_1.ogg'), 1.0)]


def frame(t):
    seg = next(s for s in SEGS if s[0] <= t < s[1]); t0, t1, nm, txt, col, csz = seg; lt = t - t0; dur = t1 - t0
    sp = pose(nm); x = X0; y = GROUND; sx = sy = 1.0; rot = 0.0; shake = 0.0; shadow_k = 1.0
    bg = Image.new('RGBA', (OW, OH), (253, 250, 240, 255)); fx = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); d = ImageDraw.Draw(fx)
    smear = lt < 0.07 and t > 0.1                                   # 2 khung đầu mỗi dáng mới: kéo giãn ngang cho "vút"
    if smear: sx, sy = 1.16, 0.93
    if nm == 'dung':
        b = 0.5 - 0.5 * math.cos(2 * math.pi * t / 1.8); sy += 0.012 * b; sx -= 0.006 * b
    elif nm == 'chong-hong':
        k = ease_out_back(lt / 0.35); sy *= 0.82 + 0.18 * k; sx *= 1.12 - 0.12 * k
        b = 0.5 - 0.5 * math.cos(2 * math.pi * lt / 1.1); sy += 0.012 * b
    elif nm == 'rut-sung':
        if lt < 0.14: u = lt / 0.14; rot = -4 * u; x -= 10 * u; sy *= 1 - 0.03 * u   # lấy đà ngả ra sau
        else: u = min(1.0, (lt - 0.14) / 0.12); rot = -4 + 7 * u; x += 12 * u; sx *= 1.05
    elif nm == 'ban':
        u = lt / 0.12
        if u < 1: x += 26 * (1 - (1 - u) ** 2); rot = 4 * u                                  # giật lùi
        else: x += 26 * math.exp(-(lt - 0.12) * 5); rot = 4 * math.exp(-(lt - 0.12) * 6)
        shake = 14 * math.exp(-lt * 6)
        if lt < 0.16:   # loé đầu súng (toạ độ đầu nòng trong ảnh tư thế 'ban')
            gx, gy = 120, 305; fxx = x + (gx - sp.cx) * SC; fyy = y - (sp.h - gy) * SC
            star(d, fxx - 30, fyy, 70 * (1 - lt / 0.2), (255, 245, 170, 255), 8, 0.4); star(d, fxx - 30, fyy, 38, (255, 255, 255, 255), 8, 0.4)
    elif nm == 'nhay':
        u = lt / dur; dy = -85 * 4 * min(1, u / 0.85) * (1 - min(1, u / 0.85)) if u < 0.85 else 0
        y += dy; shadow_k = 1 + dy / 200; sy *= 1 + (0.1 if 0.0 < u < 0.5 else -0.04 if u > 0.85 else 0)
        rot = 6 * math.sin(lt * 18) * (1 - u)
        for i in range(10):   # vệt tốc độ
            r = random.Random(i * 7 + int(t * 30)); ang = r.uniform(0, 2 * math.pi); r0 = r.uniform(260, 300); L = r.uniform(60, 120)
            cx, cy = x + 40, y - 280
            d.line([(cx + r0 * math.cos(ang), cy + r0 * 0.9 * math.sin(ang)), (cx + (r0 + L) * math.cos(ang), cy + (r0 + L) * 0.9 * math.sin(ang))], fill=(60, 40, 30, 200), width=5)
    elif nm == 'nga':
        u = ease_out_back(lt / 0.22); y += (1 - u) * -90 if lt < 0.22 else 0
        if lt < 0.22: rot = -10 * (1 - u)
        k = max(0.0, 1 - lt / 0.25); sy *= 1 - 0.1 * k; sx *= 1 + 0.08 * k
        shake = 18 * math.exp(-lt * 7)
        if lt > 0.1:   # bụi
            for i in range(7):
                a = math.pi * (i / 6) + math.pi; rr = 30 + 190 * min(1, (lt - 0.1) / 0.5); al = int(220 * max(0, 1 - (lt - 0.1) / 0.6))
                cx, cy = x + 60 + rr * math.cos(a) * 1.4, GROUND - 10 + rr * math.sin(a) * 0.25; r_ = 16 + 26 * min(1, (lt - 0.1) / 0.5)
                d.ellipse((cx - r_, cy - r_, cx + r_, cy + r_), fill=(236, 220, 195, al))
        for i in range(4):   # sao quay quanh đầu
            a = lt * 5 + i * math.pi / 2; star(d, x + 60 + 130 * math.cos(a), GROUND - 395 + 26 * math.sin(a), 22, (255, 224, 40, 255), 5, 0.45, a)
    sh = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((x - 150 * shadow_k, GROUND - 14, x + 150 * shadow_k, GROUND + 18), fill=(190, 140, 120, int(130 * min(1, shadow_k))))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    put(bg, sp, x, y, sx, sy, rot)
    bg.alpha_composite(fx)
    if txt: caption(bg, txt, lt, csz, col)
    if shake > 0.3:
        r = random.Random(int(t * 100)); bg = bg.transform((OW, OH), Image.AFFINE, (1, 0, r.uniform(-shake, shake), 0, 1, r.uniform(-shake, shake)), Image.BILINEAR, fillcolor=(253, 250, 240, 255))
    return bg.convert('RGB')


def main():
    out = os.path.join(ROOT, 'output', 'dang-tex.mp4'); os.makedirs(os.path.dirname(out), exist_ok=True)
    silent = os.path.join(tempfile.gettempdir(), 'dang-tex-silent.mp4')
    pr = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', silent], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): pr.stdin.write(frame(i / FPS).tobytes())
    pr.stdin.close(); pr.wait()
    ev = [(t, f, v) for t, f, v in SFX_EVENTS if os.path.exists(f)]
    cmd = [FF, '-y', '-loglevel', 'error', '-i', silent]
    for _, f, _ in ev: cmd += ['-i', f]
    fc = ''.join(f'[{k + 1}:a]adelay={int(t * 1000)}|{int(t * 1000)},volume={v}[a{k}];' for k, (t, f, v) in enumerate(ev))
    fc += ''.join(f'[a{k}]' for k in range(len(ev))) + f'amix=inputs={len(ev)}:normalize=0,apad[aout]'
    cmd += ['-filter_complex', fc, '-map', '0:v', '-map', '[aout]', '-t', str(TOTAL), '-c:v', 'copy', '-c:a', 'aac', out]
    subprocess.run(cmd, check=True); print(out)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if '--khung' in sys.argv:   # tấm xem trước vài khung
        ts = [0.5, 2.0, 3.2, 3.6, 4.0, 5.0, 5.7, 6.3]; im = Image.new('RGB', (OW // 2 * 4, OH // 2 * 2))
        for i, t in enumerate(ts): im.paste(frame(t).resize((OW // 2, OH // 2)), ((i % 4) * OW // 2, (i // 4) * OH // 2))
        p = os.path.join(tempfile.gettempdir(), 'dang-khung.png'); im.save(p); print(p)
    else: main()
