"""Hiệu ứng chiêu thức vẽ bằng code (RGBA, cộng sáng): nổ va chạm, vòng sóng xung kích, vệt tốc độ, vệt chém, lửa, khói, chữ hiện nảy, camera lắc/zoom."""
import math, random
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FONT = "C:/Windows/Fonts/impact.ttf"


def new(W, H): return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def add(base, layer):
    """Cộng sáng (screen-ish) layer RGBA lên base RGBA."""
    b = base.convert("RGB"); l = Image.new("RGB", base.size, (0, 0, 0)); l.paste(layer.convert("RGB"), mask=layer.split()[3])
    base.paste(ImageChops.add(b, l), (0, 0)); return base


def burst(W, H, c, r, u, color=(255, 230, 120), spikes=11, seed=3):
    """Nổ hình sao: u 0..1 (0 vừa va chạm). Lớn nhanh rồi mờ."""
    im = new(W, H); d = ImageDraw.Draw(im); rnd = random.Random(seed)
    rr = r * (0.35 + 0.65 * min(1, u * 3)); a = int(255 * (1 - u) ** 1.2)
    pts = []
    for i in range(spikes * 2):
        ang = math.pi * i / spikes + rnd.uniform(-.08, .08); rad = rr * (1.0 if i % 2 == 0 else .48) * rnd.uniform(.85, 1.15)
        pts.append((c[0] + rad * math.cos(ang), c[1] + rad * math.sin(ang)))
    d.polygon(pts, fill=color + (a,), outline=(255, 255, 255, a))
    d.ellipse([c[0] - rr * .35, c[1] - rr * .35, c[0] + rr * .35, c[1] + rr * .35], fill=(255, 255, 255, a))
    return im.filter(ImageFilter.GaussianBlur(1.5))


def ring(W, H, c, r, u, color=(255, 255, 255), w=10):
    im = new(W, H); d = ImageDraw.Draw(im); rr = r * (0.2 + u); a = int(220 * (1 - u))
    d.ellipse([c[0] - rr, c[1] - rr * .55, c[0] + rr, c[1] + rr * .55], outline=color + (a,), width=max(1, int(w * (1 - u) + 1))); return im


def speed_lines(W, H, c, u, n=34, direction=None, color=(255, 255, 255), seed=1, length=520):
    """Vệt tốc độ toả từ tâm c (hoặc song song theo direction độ)."""
    im = new(W, H); d = ImageDraw.Draw(im); rnd = random.Random(seed); a = int(210 * u)
    for i in range(n):
        if direction is None:
            ang = rnd.uniform(0, 6.283); r0 = rnd.uniform(120, 260); r1 = r0 + rnd.uniform(.4, 1.0) * length
            p0 = (c[0] + r0 * math.cos(ang), c[1] + r0 * math.sin(ang)); p1 = (c[0] + r1 * math.cos(ang), c[1] + r1 * math.sin(ang))
        else:
            dx, dy = math.cos(math.radians(direction)), math.sin(math.radians(direction)); off = rnd.uniform(-H / 2, H / 2)
            px, py = -dy * off, dx * off; l0 = rnd.uniform(0, W * .8); l1 = l0 + rnd.uniform(.15, .45) * W
            p0 = (c[0] + px + dx * l0 - dx * W * .4, c[1] + py + dy * l0 - dy * W * .4); p1 = (p0[0] + dx * (l1 - l0), p0[1] + dy * (l1 - l0))
        d.line([p0, p1], fill=color + (a,), width=rnd.choice((1, 2, 2, 3)))
    return im


def slash_arc(W, H, c, r, a0, a1, u, color=(255, 255, 255), thick=22):
    """Vệt chém hình trăng khuyết quét từ góc a0 -> a1 (độ), mờ dần theo u (0 mới chém -> 1 tan)."""
    im = new(W, H); d = ImageDraw.Draw(im); a = int(255 * (1 - u) ** 1.3); n = 28
    sweep = min(1.0, u * 0 + 1.0)
    outer, inner = [], []
    for i in range(n + 1):
        f = i / n; ang = math.radians(a0 + (a1 - a0) * f); th = thick * math.sin(math.pi * f) * (1 - u * .5)
        outer.append((c[0] + (r + th / 2) * math.cos(ang), c[1] + (r + th / 2) * math.sin(ang) * .85))
        inner.append((c[0] + (r - th / 2) * math.cos(ang), c[1] + (r - th / 2) * math.sin(ang) * .85))
    d.polygon(outer + inner[::-1], fill=color + (a,)); return im.filter(ImageFilter.GaussianBlur(1.2))


def slash_line(W, H, p0, p1, u, color=(255, 255, 255), thick=14):
    im = new(W, H); d = ImageDraw.Draw(im); a = int(255 * (1 - u) ** 1.2); th = max(1, int(thick * (1 - u)))
    d.line([p0, p1], fill=color + (a,), width=th); d.line([p0, p1], fill=(255, 255, 255, a), width=max(1, th // 3)); return im.filter(ImageFilter.GaussianBlur(1))


def flames(W, H, pts, t, size=26, seed=5, cols=((255, 60, 10), (255, 150, 20), (255, 230, 90)), n_per=3, power=1.0):
    """Lửa bám dọc đường cong pts (danh sách điểm); các lưỡi lửa bay lên và co dần."""
    im = new(W, H); d = ImageDraw.Draw(im)
    for i, p in enumerate(pts):
        for k in range(n_per):
            rnd = random.Random(seed + i * 17 + k * 101 + int(t * 14))
            life = rnd.random(); h = size * power * (1 - life) * (0.6 + rnd.random() * .8)
            x = p[0] + rnd.uniform(-5, 5) + 4 * math.sin(t * 20 + i); y = p[1] - life * size * .9 * power
            col = cols[min(2, int(life * 3))]
            d.polygon([(x - h * .35, y + h * .5), (x, y - h), (x + h * .35, y + h * .5)], fill=col + (int(210 * (1 - life * .6)),))
    return im.filter(ImageFilter.GaussianBlur(2.2))


def smoke(W, H, c, t, n=5, color=(235, 235, 235)):
    im = new(W, H); d = ImageDraw.Draw(im)
    for i in range(n):
        ph = (t * .55 + i / n) % 1.0; x = c[0] + 10 * math.sin(ph * 7 + i * 2) + ph * 14; y = c[1] - ph * 70; r = 4 + ph * 14
        d.ellipse([x - r, y - r, x + r, y + r], fill=color + (int(120 * (1 - ph)),))
    return im.filter(ImageFilter.GaussianBlur(3))


def text_pop(W, H, text, t, pos, size=84, fill=(255, 235, 60), stroke=(20, 10, 6), hold=1.6, rot=-4):
    """Chữ hiện nảy (overshoot) rồi giữ rồi mờ. t = giây kể từ lúc hiện."""
    if t < 0 or t > hold + .4: return new(W, H)
    f = ImageFont.truetype(FONT, size)
    tmp = Image.new("RGBA", (W, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp)
    bb = d.textbbox((0, 0), text, font=f, stroke_width=8); w, h = bb[2] - bb[0] + 20, bb[3] - bb[1] + 20
    tx = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(tx).text((10 - bb[0], 10 - bb[1]), text, font=f, fill=fill, stroke_width=8, stroke_fill=stroke)
    u = min(1, t / .22); sc = 0.2 + 1.0 * u + .22 * math.sin(math.pi * min(1, u)) * (1 - u) * 4 * (1 - u) + (.12 * math.sin(u * math.pi) if u < 1 else 0)
    sc = max(.1, sc if t < .22 else 1.0 + .03 * math.sin(t * 9))
    tx = tx.resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
    if t > hold: tx.putalpha(tx.split()[3].point(lambda v: int(v * max(0, 1 - (t - hold) / .4))))
    im = new(W, H); im.alpha_composite(tx, (int(pos[0] - tx.width / 2), int(pos[1] - tx.height / 2))); return im


def camera(im, zoom=1.0, center=None, shake=0.0, t=0.0):
    """Zoom quanh center và lắc (px). Trả ảnh cùng kích thước."""
    W, H = im.size; c = center or (W / 2, H / 2)
    sx = shake * math.sin(t * 95) ; sy = shake * math.cos(t * 83) * .7
    if zoom == 1.0 and not shake: return im
    cw, ch = W / zoom, H / zoom; x0 = min(max(c[0] - cw / 2 + sx, 0), W - cw); y0 = min(max(c[1] - ch / 2 + sy, 0), H - ch)
    return im.transform(im.size, Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)


def flash(im, u, color=(255, 255, 255)):
    """Loé toàn màn: u 0..1 (1 = trắng hẳn)."""
    return Image.blend(im, Image.new(im.mode, im.size, color + ((255,) if im.mode == "RGBA" else ())), max(0, min(1, u)))
