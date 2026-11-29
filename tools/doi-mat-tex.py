"""NHÂN VẬT LẮP GHÉP: giữ nguyên thân/mũ/tay từ tranh gốc (hero-s1.png), chỉ thay MẢNG MẶT bằng mặt do FLUX sửa từ chính tranh đó.
  python tools/doi-mat-tex.py xep           # căn từng ảnh mặt vào tranh gốc rồi ghép -> episodes/cao-boi/mat/ghep/<tên>.png  + tấm xem output/doi-mat-xem.png
  python tools/doi-mat-tex.py clip          # clip thử ~15 s: thân nhún theo nhịp, đổi mặt theo lời, chớp mắt, zoom/lắc, luật nhịp 2,5–4 s -> output/doi-mat-tex.mp4
Ảnh mặt: episodes/cao-boi/mat/mat-<cảm xúc>-<dong|mo>-s1.png (+ mat-chop-s1.png) từ job Kaggle toon-tranh-mat."""
import importlib.util, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
spec = importlib.util.spec_from_file_location('hk', os.path.join(ROOT, 'tools', 'hoat-hinh-khung.py'))
hk = importlib.util.module_from_spec(spec); spec.loader.exec_module(hk)
SRC = os.path.join(ROOT, 'episodes', 'cao-boi', 'hero-s1.png')
MAT = os.path.join(ROOT, 'episodes', 'cao-boi', 'mat'); GHEP = os.path.join(MAT, 'ghep')
FF = os.path.join(ROOT, '.venv-tts', 'Lib', 'site-packages', 'imageio_ffmpeg', 'binaries', 'ffmpeg-win-x86_64-v9.0.2.exe')
W, H = 832, 1024
FACE = [(305, 238), (360, 228), (440, 226), (520, 232), (556, 252), (566, 300), (552, 350), (500, 384), (440, 394), (380, 389), (332, 364), (312, 320)]
REG = (180, 30, 700, 215)   # vùng mũ (không đổi giữa các ảnh) dùng để căn
EMO = ['binh-thuong', 'gian', 'soc', 'buon', 'cuoi', 'dac-y', 'so', 'chan']


def gray(im): return np.asarray(im.convert('L')).astype(np.float64)


def shift_of(base, other, reg=REG):
    """độ lệch (dx,dy) nguyên điểm ảnh của ảnh `other` so với `base` ở vùng reg (tương quan pha)."""
    x0, y0, x1, y1 = reg
    a = gray(base)[y0:y1, x0:x1]; b = gray(other)[y0:y1, x0:x1]
    a = (a - a.mean()) * np.hanning(a.shape[0])[:, None] * np.hanning(a.shape[1])[None]
    b = (b - b.mean()) * np.hanning(b.shape[0])[:, None] * np.hanning(b.shape[1])[None]
    f = np.fft.fft2(a) * np.conj(np.fft.fft2(b)); r = np.fft.ifft2(f / (np.abs(f) + 1e-9)).real
    iy, ix = np.unravel_index(np.argmax(r), r.shape)
    dy = iy if iy < r.shape[0] // 2 else iy - r.shape[0]; dx = ix if ix < r.shape[1] // 2 else ix - r.shape[1]
    return int(dx), int(dy)


def face_mask(feather=5):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(FACE, fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather))


def xep():
    os.makedirs(GHEP, exist_ok=True)
    base_rgb = Image.open(SRC).convert('RGB'); body = hk.cutout(SRC, 110); alpha = body.getchannel('A')
    mask = face_mask(); out = {}; names = sorted(f[:-7] for f in os.listdir(MAT) if f.startswith('mat-') and f.endswith('-s1.png'))
    out['goc'] = body
    for n in names:
        v = Image.open(os.path.join(MAT, n + '-s1.png')).convert('RGB')
        if v.size != (W, H): v = v.resize((W, H), Image.LANCZOS)
        dx, dy = shift_of(base_rgb, v)
        v = v.transform((W, H), Image.AFFINE, (1, 0, dx, 0, 1, dy), Image.BICUBIC)  # dời ảnh mặt cho khớp tranh gốc
        comp = Image.composite(v, base_rgb, mask); rgba = comp.convert('RGBA'); rgba.putalpha(alpha)
        rgba.save(os.path.join(GHEP, n + '.png')); out[n] = rgba; print(f'{n:22s} lệch ({dx},{dy})')
    # tấm xem: cắt vùng đầu
    keys = list(out); cols = 6; cw, ch = 240, 260; rows = math.ceil(len(keys) / cols)
    sheet = Image.new('RGB', (cols * cw, rows * (ch + 16)), (253, 250, 240)); d = ImageDraw.Draw(sheet)
    for i, k in enumerate(keys):
        bg = Image.new('RGBA', (W, H), (253, 250, 240, 255)); bg.alpha_composite(out[k])
        crop = bg.convert('RGB').crop((190, 30, 700, 420)).resize((cw, int(cw * 390 / 510)), Image.LANCZOS)
        sheet.paste(crop, ((i % cols) * cw, (i // cols) * (ch + 16) + 16)); d.text(((i % cols) * cw + 4, (i // cols) * (ch + 16) + 2), k.replace('mat-', ''), fill=(120, 0, 0))
    p = os.path.join(ROOT, 'output', 'doi-mat-xem.png'); os.makedirs(os.path.dirname(p), exist_ok=True); sheet.save(p); print(p)


# ---------------------------------------------------------------- clip thử
# kịch bản mẫu: (giây bắt đầu, giây kết thúc, cảm xúc, chữ nhấn, hiệu ứng tại đầu câu)
LINES = [
    (0.0, 2.6, 'binh-thuong', 'Nghe cho rõ đây!', 'zoom'),
    (2.6, 5.4, 'dac-y', 'Tao là cảnh sát trưởng Tex!', 'nhun'),
    (5.4, 8.0, 'soc', 'CÁI GÌ CƠ?!', 'lac'),
    (8.0, 10.8, 'gian', 'Ai bắn lỗ trên mũ tao?!', 'lac'),
    (10.8, 13.2, 'so', 'Khoan... từ từ nói chuyện...', 'zoom'),
    (13.2, 15.6, 'cuoi', 'Ha ha, tao đùa thôi!', 'nhun'),
]
TOTAL = LINES[-1][1] + 0.4


def envelope_demo(t, seed):  # mô phỏng nhịp nói (chưa gắn giọng thật): nhiều âm tiết ~ 5 nhịp/giây, có ngắt
    return 0.5 + 0.5 * math.sin(2 * math.pi * 5.3 * t + seed) * (0.6 + 0.4 * math.sin(2 * math.pi * 1.1 * t + seed * 2))


def clip():
    xep_ok = all(os.path.exists(os.path.join(GHEP, f'mat-{e}-{m}.png')) for e in EMO for m in ('dong', 'mo'))
    if not xep_ok: sys.exit('chưa có ảnh ghép: chạy "xep" sau khi tải ảnh mặt từ Kaggle')
    F = {}
    for e in EMO:
        for m in ('dong', 'mo'): F[(e, m)] = Image.open(os.path.join(GHEP, f'mat-{e}-{m}.png'))
    chop = Image.open(os.path.join(GHEP, 'mat-chop.png')) if os.path.exists(os.path.join(GHEP, 'mat-chop.png')) else None
    fps = 30; OW, OH = 1280, 720
    out = os.path.join(ROOT, 'output', 'doi-mat-tex.mp4')
    pr = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(fps), '-i', '-',
                           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', out], stdin=subprocess.PIPE)
    try: font = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 64)
    except Exception: font = ImageFont.load_default()
    ground = 975; rng = np.random.RandomState(3); blink_at = sorted(rng.uniform(0.5, TOTAL - 0.5, 6))
    for i in range(int(TOTAL * fps)):
        t = i / fps
        L = next((l for l in LINES if l[0] <= t < l[1]), LINES[-1]); s0, s1, emo, txt, fx = L; lt = t - s0
        talking = lt < (s1 - s0) - 0.3
        mouth = 'mo' if talking and envelope_demo(t, hash(emo) % 7) > 0.55 else 'dong'
        img = F[(emo, mouth)]
        if chop is not None and any(abs(t - b) < 0.07 for b in blink_at) and mouth == 'dong': img = chop
        # thân nhún theo nhịp nói (scale Y quanh chân) + hiệu ứng đầu câu
        beat = (0.5 - 0.5 * math.cos(2 * math.pi * 3.2 * t)) if talking else 0.0
        sy = 1 + 0.03 * beat; sx = 1 - 0.012 * beat
        zoom = 1.0; ox = oy = 0.0; rot = 0.0
        if fx == 'zoom': zoom = 1 + 0.16 * min(1, lt / 0.35) * (1 if lt < 0.6 else 1)
        if fx == 'nhun' and lt < 0.5: sy += 0.06 * math.sin(math.pi * lt / 0.5); sx -= 0.03 * math.sin(math.pi * lt / 0.5)
        if fx == 'lac' and lt < 0.5: ox = 22 * math.sin(lt * 70) * (1 - lt / 0.5); oy = 10 * math.cos(lt * 83) * (1 - lt / 0.5); rot = 2.2 * math.sin(lt * 60) * (1 - lt / 0.5)
        if emo in ('gian', 'so') and talking: ox += 4 * math.sin(t * 90)   # run nhẹ khi giận / sợ
        fr = img.transform((W, H), Image.AFFINE, (1 / sx, 0, ground * 0 + W / 2 * (1 - 1 / sx), 0, 1 / sy, ground * (1 - 1 / sy)), Image.BICUBIC)
        if abs(rot) > 0.01: fr = fr.rotate(rot, center=(W / 2, ground), resample=Image.BICUBIC)
        bg = Image.new('RGBA', (W, H), (253, 250, 240, 255))
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((230, 940, 650, 1000), fill=(214, 160, 140, 140)); bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
        bg.alpha_composite(fr, (int(ox), int(oy)))
        # khung hình đích 16:9: nhân vật ở giữa, chữ nhấn bên phải
        canvas = Image.new('RGB', (OW, OH), (253, 250, 240)); sc = OH / H * zoom
        small = bg.convert('RGB').resize((int(W * sc), int(H * sc)), Image.LANCZOS)
        cx = (OW - small.width) // 2 - 260; cy = int(-(zoom - 1) * OH * 0.25)
        canvas.paste(small, (cx, cy))
        d = ImageDraw.Draw(canvas); pop = min(1.0, lt / 0.18); tx = 640; maxw = OW - tx - 30
        words, lines_, cur = txt.split(), [], ''
        for w_ in words:   # xuống dòng cho vừa khung chữ
            t2 = (cur + ' ' + w_).strip()
            if d.textbbox((0, 0), t2, font=font, stroke_width=7)[2] <= maxw: cur = t2
            else: lines_.append(cur); cur = w_
        lines_.append(cur); ty = OH // 2 - 40 * len(lines_)
        for k_, ln in enumerate(lines_):
            d.text((tx + 20 * (1 - pop), ty + k_ * 80), ln, font=font, fill=(255, 224, 40), stroke_width=7, stroke_fill=(20, 14, 12))
        pr.stdin.write(canvas.tobytes())
    pr.stdin.close(); pr.wait(); print(out)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    a = sys.argv[1:] or ['xep']
    if a[0] == 'xep': xep()
    elif a[0] == 'clip': clip()
