"""Hiệu ứng nhỏ vẽ bằng code (KHÔNG phải nhân vật): bụi, khói, tia lửa, sao, vệt tốc độ, loé súng, mồ hôi, dấu !, dấu ?, vạch sốc, xoáy, tim, nổ va chạm.
Mỗi hiệu ứng: draw(d, u, ctx, **opts) với u = tiến độ 0→1 của hiệu ứng, ctx = {'x','y' (điểm neo màn hình), 'k' (tỉ lệ độ phân giải), 'rng'}.
Kích hoạt từ cảnh JSON:  {"type":"dust","t":2.0,"dur":0.8,"at":"feet","dx":0,"dy":0,"size":1.0}"""
import math, random
from PIL import ImageFont

def _star(d, cx, cy, r, fill, n=5, inner=.45, rot=0.0):
    pts = []
    for i in range(n * 2):
        rr = r if i % 2 == 0 else r * inner; a = rot + math.pi * i / n - math.pi / 2
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)

def _font(sz):
    try: return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', max(8, int(sz)))
    except Exception: return ImageFont.load_default()

def _al(u, fade_in=.1, fade_out=.35):
    return max(0.0, min(1.0, u / fade_in if u < fade_in else (1 - u) / fade_out if u > 1 - fade_out else 1.0))

def dust(d, u, c, size=1.0, **_):
    k = c['k'] * size
    for i in range(8):
        a = math.pi + math.pi * i / 7; rr = (30 + 200 * u) * k; al = int(210 * (1 - u) ** 1.2); r = (14 + 30 * u) * k
        cx, cy = c['x'] + rr * math.cos(a) * 1.4, c['y'] - 8 * k + rr * math.sin(a) * .28
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(236, 220, 195, al))

def smoke(d, u, c, size=1.0, **_):
    k = c['k'] * size
    for i in range(6):
        t = max(0.0, u - i * .06); r = (14 + 40 * t) * k; al = int(170 * (1 - u))
        cx, cy = c['x'] + (14 * i - 30) * k * t * 2, c['y'] - 150 * k * t - i * 4 * k
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(200, 200, 205, al))

def sparks(d, u, c, size=1.0, **_):
    k = c['k'] * size; rng = random.Random(5)
    for i in range(12):
        a = rng.uniform(0, 2 * math.pi); r0 = (20 + 150 * u) * k * rng.uniform(.6, 1.2); L = 22 * k * (1 - u)
        d.line([(c['x'] + r0 * math.cos(a), c['y'] + r0 * math.sin(a)), (c['x'] + (r0 + L) * math.cos(a), c['y'] + (r0 + L) * math.sin(a))], fill=(255, 220, 80, int(255 * (1 - u))), width=max(2, int(4 * k)))

def stars(d, u, c, size=1.0, n=4, spin=5.0, radius=1.0, **_):
    k = c['k'] * size; t = u * spin * 2
    for i in range(n):
        a = t + i * 2 * math.pi / n
        _star(d, c['x'] + 120 * k * radius * math.cos(a), c['y'] + 26 * k * math.sin(a), 22 * k, (255, 224, 40, int(255 * _al(u))), 5, .45, a)

def speed_lines(d, u, c, size=1.0, **_):
    k = c['k'] * size
    for i in range(12):
        r = random.Random(i * 7 + int(u * 14)); ang = r.uniform(0, 2 * math.pi); r0 = r.uniform(250, 300) * k; L = r.uniform(60, 130) * k
        cx, cy = c['x'], c['y']
        d.line([(cx + r0 * math.cos(ang), cy + r0 * .9 * math.sin(ang)), (cx + (r0 + L) * math.cos(ang), cy + (r0 + L) * .9 * math.sin(ang))], fill=(60, 40, 30, int(210 * _al(u))), width=max(3, int(5 * k)))

def muzzle_flash(d, u, c, size=1.0, **_):
    k = c['k'] * size; r = 70 * k * (1 - u * .9)
    _star(d, c['x'], c['y'], r, (255, 245, 170, 255), 8, .4); _star(d, c['x'], c['y'], r * .55, (255, 255, 255, 255), 8, .4)

def sweat(d, u, c, size=1.0, **_):
    k = c['k'] * size
    for dx, ph in ((-70, 0), (70, .3)):
        t = (u + ph) % 1; x = c['x'] + dx * k; y = c['y'] - 30 * k + 90 * k * t; w = 15 * k
        d.polygon([(x, y - 2 * w), (x - w, y + w * .2), (x, y + w * 1.2), (x + w, y + w * .2)], fill=(120, 200, 255, int(230 * (1 - t))))

def exclaim(d, u, c, size=1.0, text='!', **_):
    k = c['k'] * size; s = 1 + .35 * math.sin(min(1, u * 2) * math.pi) ; f = _font(130 * k * s)
    d.text((c['x'], c['y'] - 20 * k * (1 - u)), text, font=f, fill=(255, 60, 50, int(255 * _al(u))), stroke_width=int(8 * k), stroke_fill=(30, 15, 10, int(255 * _al(u))), anchor='mm')

def question(d, u, c, size=1.0, **_): exclaim(d, u, c, size=size, text='?')

def shock_lines(d, u, c, size=1.0, **_):
    k = c['k'] * size
    for i in range(9):
        a = -math.pi / 2 + (i - 4) * .22; r0 = (150 + 40 * u) * k; L = (55 + 40 * math.sin(u * math.pi)) * k
        d.line([(c['x'] + r0 * math.cos(a), c['y'] + r0 * math.sin(a)), (c['x'] + (r0 + L) * math.cos(a), c['y'] + (r0 + L) * math.sin(a))], fill=(30, 20, 15, int(230 * _al(u))), width=max(3, int(6 * k)))

def spiral(d, u, c, size=1.0, **_):
    k = c['k'] * size; pts = []
    for i in range(60):
        t = i / 59; a = t * 4 * math.pi + u * 8; r = (6 + 46 * t) * k; pts.append((c['x'] + r * math.cos(a), c['y'] + r * math.sin(a)))
    d.line(pts, fill=(80, 50, 120, int(240 * _al(u))), width=max(3, int(5 * k)))

def hearts(d, u, c, size=1.0, **_):
    k = c['k'] * size
    for i in range(3):
        t = (u + i * .3) % 1; x = c['x'] + (i - 1) * 55 * k + 12 * k * math.sin(t * 8 + i); y = c['y'] - 150 * k * t; r = 18 * k
        d.ellipse((x - r, y - r, x, y), fill=(255, 90, 130, int(240 * (1 - t)))); d.ellipse((x, y - r, x + r, y), fill=(255, 90, 130, int(240 * (1 - t))))
        d.polygon([(x - r, y - r * .35), (x + r, y - r * .35), (x, y + r * 1.05)], fill=(255, 90, 130, int(240 * (1 - t))))

def impact(d, u, c, size=1.0, **_):
    k = c['k'] * size; r = (40 + 150 * math.sqrt(u)) * k
    _star(d, c['x'], c['y'], r, (255, 235, 120, int(255 * (1 - u))), 12, .55, u * 2); _star(d, c['x'], c['y'], r * .55, (255, 255, 255, int(255 * (1 - u))), 12, .55, -u * 2)

EFFECTS = {'dust': dust, 'smoke': smoke, 'sparks': sparks, 'stars': stars, 'speed_lines': speed_lines, 'muzzle_flash': muzzle_flash, 'sweat': sweat,
           'exclaim': exclaim, 'question': question, 'shock_lines': shock_lines, 'spiral': spiral, 'hearts': hearts, 'impact': impact}
