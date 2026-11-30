"""Dựng lại film-kite.mp4 (38,6 s, 540x960, 30fps) bằng: phông FLUX theo lớp + nhân vật thân FLUX mặt trống (mặt vẽ bằng code) + tay chân dây cao su
+ chữ theo thời điểm từng từ (tham-khao/film-kite/tu.json) + âm thanh gốc.   python tools/rig2/kite-dung.py [giây-chụp ...] [--mp4]"""
import importlib.util, json, math, os, random, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from cat_don import key
HERE = Path(__file__).parent
def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, HERE / f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
M = _load("dcs", "day-cao-su.py"); M.INK = (34, 24, 24, 255)
W, H, FPS, DUR = 540, 960, 30, 38.63
A = ROOT / "episodes/kite/tai-nguyen"; T = ROOT / "episodes/kite/than"; REF = ROOT / "tham-khao/film-kite"
OUT = ROOT / "output/rig2/kite"; OUT.mkdir(parents=True, exist_ok=True)
sin, cos, pi = math.sin, math.cos, math.pi
args = [a for a in sys.argv[1:] if not a.startswith("--")]; snaps = [float(a) for a in args]; MP4 = "--mp4" in sys.argv
def sm(a, b, t): u = min(max((t - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u
CFG = json.loads((ROOT / "episodes/kite/chon.json").read_text(encoding="utf-8")) if (ROOT / "episodes/kite/chon.json").exists() else {}
def pick(name, d=1): return CFG.get(name, d)

# ----------------------------------------------------------------- tài nguyên
def plate(name, n):
    im = Image.open(A / f"kite-bg-{name}-s{n}.png").convert("RGB"); k = max(W * 1.6 / im.width, H * 1.6 / im.height)
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
PLATES = {k: plate(k, pick("bg-" + k)) for k in ("cong-vien", "tan-soi", "goc-cay", "duong-den", "troi", "xa")}
def sprite(f, h=None, w=None, lo=30, hi=90):
    im = key(A / f, lo=lo, hi=hi)
    if h: im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    if w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    return im
DIEU = sprite(f"kite-dieu-s{pick('dieu')}.png", 300); XE = sprite(f"kite-xe-s{pick('xe')}.png", 560, None, 110, 60); DEN = sprite(f"kite-den-s{pick('den')}.png", 700, None, 110, 60)
SAO = sprite(f"kite-sao-s{pick('sao')}.png", 1500); CHO = sprite(f"kite-cho-s{pick('cho')}.png", 260); CHO_CHAY = sprite(f"kite-cho-chay-s{pick('cho-chay')}.png", 170)
GHE = sprite(f"kite-ghe-s{pick('ghe')}.png", None, 420)

def cam_plate(img, zoom, cx, cy):
    """Cắt plate (đã phóng 1.6x so với khung) quanh (cx,cy) trong toạ độ 0..1 của plate, zoom>=1."""
    pw, ph = img.size; cw, ch = W * 1.6 / zoom, H * 1.6 / zoom
    x0 = min(max(cx * pw - cw / 2, 0), pw - cw); y0 = min(max(cy * ph - ch / 2, 0), ph - ch)
    return img.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC).convert("RGBA")

# ----------------------------------------------------------------- mặt vẽ bằng code
BLACK = (26, 20, 22, 255)
def draw_face(body, head, f, mouth_col=None):
    """Vẽ mặt lên bản sao của body. head=(cx,cy,r) theo tỉ lệ ảnh; f = dict biểu cảm."""
    im = body.copy(); K = 3; w, h = im.size; big = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    cx, cy, r = head[0] * w * K, head[1] * h * K, head[2] * w * K; lw = max(3, int(r * .06))
    ex = r * .36; ey = cy + r * f.get("eye_y", -.05); look = f.get("look", (0, 0)); pupil = r * .075
    for side in (-1, 1):
        x = cx + side * ex + f.get("shift", 0) * r
        kind = f.get("eye", "dot"); lk = (look[0] * r * .1, look[1] * r * .1)
        if kind == "ring":
            R = r * .19; d.ellipse([x - R, ey - R, x + R, ey + R], fill=(255, 255, 255, 255), outline=BLACK, width=lw); d.ellipse([x + lk[0] - pupil * .8, ey + lk[1] - pupil * .8, x + lk[0] + pupil * .8, ey + lk[1] + pupil * .8], fill=BLACK)
        elif kind == "dot":
            R = r * f.get("eye_r", .075); d.ellipse([x + lk[0] - R, ey + lk[1] - R, x + lk[0] + R, ey + lk[1] + R], fill=BLACK)
        elif kind == "arc":                                   # mắt nhắm cười ^
            d.arc([x - r * .16, ey - r * .1, x + r * .16, ey + r * .16], 200, 340, fill=BLACK, width=lw + 1)
        elif kind == "closed":                                # mắt nhắm ‿
            d.arc([x - r * .16, ey - r * .14, x + r * .16, ey + r * .1], 20, 160, fill=BLACK, width=lw + 1)
        elif kind == "half":                                  # mi mắt rũ + chấm
            R = r * .07; d.ellipse([x + lk[0] - R, ey + lk[1] - R * .4, x + lk[0] + R, ey + lk[1] + R * 1.3], fill=BLACK); d.line([x - r * .15, ey - R * .3, x + r * .15, ey - R * .3], fill=BLACK, width=lw + 1)
        elif kind == "wide":
            R = r * .095; d.ellipse([x + lk[0] - R, ey + lk[1] - R, x + lk[0] + R, ey + lk[1] + R], fill=BLACK)
        # lông mày
        bh, ba = f.get("brow", (-.2, 0)); a = math.radians(ba * (-side) if f.get("brow_mirror", True) else ba); by = ey + r * bh
        bx0, bx1 = x - r * .16, x + r * .16
        d.line([(x - math.cos(a) * r * .16, by + math.sin(a) * r * .16), (x + math.cos(a) * r * .16, by - math.sin(a) * r * .16)], fill=BLACK, width=lw + 1)
    MC = mouth_col or BLACK
    m = f.get("mouth", "flat"); my = cy + r * f.get("mouth_y", .42); mw = r * f.get("mouth_w", .22) ; mx = cx + f.get("mouth_x", 0) * r
    if m == "flat": d.line([mx - mw, my, mx + mw, my], fill=MC, width=lw + 1)
    elif m == "smile": d.arc([mx - mw, my - mw * .7, mx + mw, my + mw * .6], 20, 160, fill=MC, width=lw + 1)
    elif m == "frown": d.arc([mx - mw, my - mw * .1, mx + mw, my + mw * 1.3], 200, 340, fill=MC, width=lw + 1)
    elif m == "smirk": d.arc([mx - mw * .4, my - mw * .5, mx + mw * 1.2, my + mw * .6], 10, 130, fill=MC, width=lw + 1)
    elif m == "open": d.ellipse([mx - mw * .6, my - mw * .5, mx + mw * .6, my + mw * f.get("mouth_h", .9)], fill=MC)
    elif m == "laugh": d.pieslice([mx - mw * 1.1, my - mw * .7, mx + mw * 1.1, my + mw * 1.4], 0, 180, fill=MC)
    elif m == "wave": d.line([(mx - mw + i * mw * .4, my + (mw * .12 if i % 2 else -mw * .12)) for i in range(6)], fill=MC, width=lw + 1)
    elif m == "o": d.ellipse([mx - mw * .35, my - mw * .35, mx + mw * .35, my + mw * .5], outline=MC, width=lw + 1)
    im.alpha_composite(big.resize((w, h), Image.LANCZOS)); return im

FACES = {
 "bored": dict(eye="half", brow=(-.22, 0), mouth="frown", mouth_w=.12, mouth_y=.46, look=(0, 0)),
 "bored_up": dict(eye="half", brow=(-.22, 6), mouth="frown", mouth_w=.12, mouth_y=.46, look=(1, -1.2)),
 "stern": dict(eye="half", brow=(-.18, 14), mouth="flat", mouth_w=.14, mouth_y=.46),
 "unamused": dict(eye="half", brow=(-.2, -6), mouth="smirk", mouth_w=.12, mouth_y=.46),
 "round": dict(eye="ring", brow=(-.34, 0), mouth="flat", mouth_w=.1, mouth_y=.46),
 "worry": dict(eye="ring", brow=(-.36, -14), mouth="frown", mouth_w=.12, mouth_y=.46),
 "scared": dict(eye="ring", brow=(-.36, -18), mouth="open", mouth_w=.18, mouth_y=.42, mouth_h=1.1),
 "shock": dict(eye="ring", brow=(-.38, 0), mouth="open", mouth_w=.2, mouth_y=.42, mouth_h=1.3),
 "determined": dict(eye="dot", brow=(-.2, 16), mouth="flat", mouth_w=.14, mouth_y=.46),
 "smile": dict(eye="dot", brow=(-.22, 0), mouth="smile", mouth_w=.18, mouth_y=.4),
 "smug": dict(eye="half", brow=(-.22, 8), mouth="smirk", mouth_w=.16, mouth_y=.42),
 "hold_laugh": dict(eye="closed", brow=(-.22, -6), mouth="wave", mouth_w=.16, mouth_y=.46),
 "laugh": dict(eye="arc", brow=(-.22, -8), mouth="laugh", mouth_w=.2, mouth_y=.4),
 "happy": dict(eye="arc", brow=(-.2, 0), mouth="smile", mouth_w=.2, mouth_y=.4),
 "strain": dict(eye="arc", brow=(-.2, 16), mouth="flat", mouth_w=.14, mouth_y=.46),
}
def face(f, look=None):
    d = dict(FACES[f]);
    if look is not None: d["look"] = look
    return d

# ----------------------------------------------------------------- nhân vật
HEAD = {"maya": (.5, .29, .36), "bo": (.5, .29, .36), "kiemlam": (.5, .34, .34)}   # chỉnh sau khi xem ảnh thân
class Actor:
    def __init__(self, name, H0=250, line_w=8):
        p = T / f"kite-tt-{name}-s{pick('tt-' + name)}.png"
        lo, hi = (110, 60) if name == 'kiemlam' else (30, 90)
        im = key(p if p.exists() else A / f"kite-nv-{name}-s{pick('nv-' + name)}.png", lo=lo, hi=hi); self.raw = im.resize((round(im.width * H0 / im.height), H0), Image.LANCZOS)
        self.name = name; self.ch = M.Char(self.raw, shoulder_y=.62, shoulder_x=.2, hip_x=.16, line_w=line_w); self.ch.hand_dot, self.ch.shoe = .9, 0; self.ch.fit_anchors(.66)
        self.ch.leg_k, self.ch.leg_c, self.ch.leg_stiff, self.ch.arm_stiff = 600.0, 38.0, .4, .5; self.L, self.A = self.ch.leg_len, self.ch.arm_len; self.BH = self.ch.bh; self.BW = self.ch.bw
        self.cache = {}
    def set_face(self, fk, look=None):
        key_ = (fk, look)
        if key_ not in self.cache: self.cache[key_] = draw_face(self.raw, HEAD[self.name], face(fk, look), (250, 232, 214, 255) if self.name == 'bo' else None)
        self.ch.body = self.cache[key_]
    def draw(self, canvas, root, z, tilt=0.0, sq=(1, 1), tg=None, t=0.0, part="all"):
        tg = tg or {}; a_ = ((root[0], root[1]), tilt, sq, tg, {}, t)
        if part in ("all", "body"): canvas.alpha_composite(self.ch.render((W, H), *a_, zoom=z, wob=.2, part="body"))
        if part in ("all", "arms"): canvas.alpha_composite(self.ch.render((W, H), *a_, zoom=z, wob=.2, part="arms", advance=(part == "arms")))
    def anchor(self, k, root, z, tilt=0.0, sq=(1, 1)): return self.ch.anchor(k, root, tilt, sq, z)
    def rest(self, z=1.0, spread=.5): return {"arm_l": (-self.A * spread, self.A * .85), "arm_r": (self.A * spread, self.A * .85), "leg_l": (-self.L * .08, self.L * .95), "leg_r": (self.L * .08, self.L * .95)}
ACT = {}
def actor(n):
    if n not in ACT: ACT[n] = Actor(n)
    return ACT[n]

# ----------------------------------------------------------------- chữ (theo thời điểm từng từ của lời kể)
WORDS = json.loads((REF / "tu.json").read_text(encoding="utf-8")) if (REF / "tu.json").exists() else []
def caption_groups():
    groups, cur = [], []
    for s, e, w in WORDS:
        cur.append((s, e, w))
        end_p = w[-1] in ".,!?"
        if end_p or len(cur) >= 3 or (len(cur) == 2 and sum(len(x[2]) for x in cur) > 9): groups.append(cur); cur = []
    if cur: groups.append(cur)
    out = []
    for i, g in enumerate(groups):
        t0 = g[0][0]; t1 = groups[i + 1][0][0] if i + 1 < len(groups) else DUR
        out.append((t0, min(t1, g[-1][1] + .5), " ".join(x[2] for x in g).upper()))
    return out
CAPS = caption_groups()
FONT = ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf", 50)
def caption_layer(t):
    for a, b, txt in CAPS:
        if a <= t < b:
            u = min(1, (t - a) / .09); sc = .8 + .2 * u + (.08 * sin(pi * u) if u < 1 else 0)
            tmp = Image.new("RGBA", (W + 200, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp); bb = d.textbbox((0, 0), txt, font=FONT, stroke_width=7)
            d.text(((W + 200 - (bb[2] - bb[0])) / 2 - bb[0], 40 - bb[1]), txt, font=FONT, fill=(255, 255, 255, 255), stroke_width=7, stroke_fill=(20, 14, 12, 255))
            tmp = tmp.crop((0, 0, W + 200, 140))
            tw = tmp.getbbox(); tmp = tmp.crop(tw) if tw else tmp
            k = min(1.0, (W - 30) / tmp.width) * sc; tmp = tmp.resize((max(1, int(tmp.width * k)), max(1, int(tmp.height * k))), Image.LANCZOS)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.alpha_composite(tmp, ((W - tmp.width) // 2, int(H * .69 - tmp.height / 2))); return lay
    return None

# ----------------------------------------------------------------- hiệu ứng nền chung
rnd = random.Random(11); DUST = [[rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(.6, 1.7), rnd.uniform(5, 18)] for _ in range(40)]
def post(im, t):
    d = ImageDraw.Draw(im, "RGBA")
    for x, y, r, v in DUST:
        yy = (y - v * t) % H; xx = x + 8 * sin(t * .7 + x); d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 235, 120))
    yy, xx = np.mgrid[0:H, 0:W]; v = np.clip((np.sqrt(((xx - W / 2) / (W * .7)) ** 2 + ((yy - H * .5) / (H * .62)) ** 2) - .7) * .55, 0, .38)[..., None]
    arr = np.asarray(im.convert("RGB")).astype(np.float32) * (1 - v) ; return Image.fromarray(arr.astype(np.uint8))
def shadow(lay, x, y, w, a=90):
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([x - w / 2, y - w * .09, x + w / 2, y + w * .09], fill=(0, 0, 0, a)); lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
def paste_c(lay, spr, c, scale=1.0, rot=0.0, flip=False):
    s = spr if scale == 1 else spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.LANCZOS)
    if flip: s = ImageOps.mirror(s)
    if rot: s = s.rotate(-rot, expand=True, resample=Image.BICUBIC)
    lay.alpha_composite(s, (int(c[0] - s.width / 2), int(c[1] - s.height / 2)))
def line(lay, p0, p1, w=2, col=(30, 26, 26, 235), sag=0.0):
    d = ImageDraw.Draw(lay, "RGBA"); pts = []
    for i in range(21):
        u = i / 20; pts.append((lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u) + sag * 4 * u * (1 - u)))
    d.line(pts, fill=col, width=w)
