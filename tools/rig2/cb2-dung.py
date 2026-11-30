"""Đoạn thử cao bồi: 7 cảm xúc, mỗi cảm xúc = MẶT (FLUX, ngậm/mở theo lời) + NÓN RỜI phóng to lắc theo chuyển động + DÁNG BỘ riêng (tay chân dây).
python tools/rig2/cb2-dung.py [giây-chụp ...]  -> output/rig2/cb2/cao-boi.gif + bang.png"""
import importlib.util, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent.parent
def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, ROOT / "tools/rig2" / f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
M = _load("dcs", "day-cao-su.py"); GH = _load("gh", "cb2-ghep.py"); M.INK = (22, 20, 22, 255)
W, H = 960, 540; GROUND = 490; Z = 1.25; HAT_SCALE = 1.4; TOT = 300
snaps = [float(a) for a in sys.argv[1:]]
OUT = ROOT / "output/rig2/cb2"; OUT.mkdir(parents=True, exist_ok=True)
FIN = ROOT / "episodes/cb2/mat/final"; HAT = Image.open(ROOT / "episodes/cb2/non.png").convert("RGBA")
EMOS = ["dac-y", "gian", "so", "soc", "vui", "buon", "nghi-ngo"]
sin, cos, pi = math.sin, math.cos, math.pi
def sm(a, b, t): u = min(max((t - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)

def compose_fixed(body, rot=0.0, canvas=None):
    """Ghép nón lên thân trên khung CỐ ĐỊNH (để neo vai/hông không nhảy khi nón lắc)."""
    bx0, bx1, hy = GH.head_box(body); hw = bx1 - bx0; k = hw * HAT_SCALE / HAT.width; hat = HAT.resize((int(HAT.width * k), int(HAT.height * k)), Image.LANCZOS)
    pad_top = int(hat.height * .75); CW = max(body.width, hat.width) + 60; CH = body.height + pad_top
    can = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); ox = (CW - body.width) // 2; can.alpha_composite(body, (ox, pad_top))
    h2 = hat.rotate(-rot, expand=True, resample=Image.BICUBIC, center=(hat.width / 2, hat.height * .8)) if rot else hat
    cx = ox + (bx0 + bx1) / 2; by = pad_top + body.height * .26
    can.alpha_composite(h2, (int(cx - h2.width / 2 - (h2.width - hat.width) * 0 ), int(by - h2.height * .68)))
    return can
def load_body(name):
    p = FIN / f"{name}.png"; return Image.open(p).convert("RGBA") if p.exists() else None
BODIES = {(e, m): load_body(f"{e}-{m}") for e in EMOS for m in ("dong", "mo")}
BASE = BODIES[("dac-y", "dong")] or Image.open(ROOT / "episodes/cb2/than-khong-non.png").convert("RGBA")
sc = None
def scaled(img):
    global sc
    if sc is None: sc = TOT / compose_fixed(BASE).height
    return img.resize((max(1, round(img.width * sc)), max(1, round(img.height * sc))), Image.LANCZOS)
_cache = {}
def body_img(e, mouth, rot):
    key = (e, mouth, round(rot))
    if key not in _cache: _cache[key] = scaled(compose_fixed(BODIES.get((e, mouth)) or BASE, round(rot)))
    return _cache[key]

ch = M.Char(body_img("dac-y", "dong", 0), line_w=9); ch.hand_dot, ch.shoe = 1.5, 1.3
ch.fit_anchors(.80); ch.leg_k, ch.leg_c, ch.leg_stiff, ch.arm_stiff = 520.0, 34.0, .4, .5
ch.leg_len, ch.arm_len = ch.bh * .36, ch.bh * .30                     # tỉ lệ theo mẫu: chân/tay ngắn hơn, thân + đầu + nón là nhân vật chính
A, L = ch.arm_len, ch.leg_len

def act(e, t):
    r = dict(x=0.0, y=0.0, tilt=0.0, sq=(1.0, 1.0), tg={}, hat=0.0)
    if e == "dac-y":
        r.update(y=-2 * abs(sin(t * 2.2)), tilt=-3 + sin(t * 2.2), sq=(1, 1.03), hat=-3 + 2 * sin(t * 2.2)); r["tg"] = {"arm_l": (-A * .78, A * .3), "arm_r": (A * .78, A * .3), "leg_l": (-L * .14, L * .94), "leg_r": (L * .14, L * .94)}
    elif e == "gian":
        r.update(x=4 * sin(t * 56), tilt=2 * sin(t * 44), sq=(1 + .03 * sin(t * 38), 1 - .02 * sin(t * 38)), hat=5 * sin(t * 50)); s = 7 * sin(t * 50)
        r["tg"] = {"arm_l": (-A * .6, -A * .4 + s), "arm_r": (A * .6, -A * .4 - s), "leg_l": (-L * .15, L * .93 - max(0, sin(t * 10)) * 14), "leg_r": (L * .15, L * .93 - max(0, -sin(t * 10)) * 14)}
    elif e == "so":
        r.update(x=2.5 * sin(t * 88), sq=(1.03, .93), hat=4 * sin(t * 80)); r["tg"] = {"arm_l": (-A * .25, -A * .15 + 3 * sin(t * 40)), "arm_r": (A * .25, -A * .15 - 3 * sin(t * 40)), "leg_l": (L * .08 * sin(t * 30), L * .88), "leg_r": (-L * .08 * sin(t * 30), L * .88)}
    elif e == "soc":
        j = max(0.0, sin(pi * min(t, .25) / .25)) if t < .25 else 0.0
        r.update(y=-55 * j, sq=(.97, 1.05) if t < .6 else (1.0, 1.0), hat=-14 * j + (6 * sin((t - .25) * 14) * math.exp(-(t - .25) * 4) if t > .25 else 0)); r["tg"] = {"arm_l": (-A * .95, -A * .35), "arm_r": (A * .95, -A * .35), "leg_l": (-L * .32, L * .9), "leg_r": (L * .32, L * .9)}
    elif e == "vui":
        hop = abs(sin(t * 8.2)) * 30; r.update(y=-hop, tilt=5 * sin(t * 8.2), hat=7 * sin(t * 8.2 + 1)); r["tg"] = {"arm_l": (-A * .75, -A * .45 + 10 * sin(t * 12)), "arm_r": (A * .75, -A * .45 - 10 * sin(t * 12)), "leg_l": (-L * .1, L * .93 - hop * .3), "leg_r": (L * .1, L * .93 - hop * .3)}
    elif e == "buon":
        r.update(y=5, tilt=6 + 1.5 * sin(t * 3), sq=(1.02, .95), hat=10 + 2 * sin(t * 3)); r["tg"] = {"arm_l": (-A * .15, A * .98), "arm_r": (A * .15, A * .98), "leg_l": (-L * .05, L * .95), "leg_r": (L * .05, L * .95)}
    else:  # nghi-ngo
        r.update(tilt=8 + 2 * sin(t * 2), hat=8 + sin(t * 2)); r["tg"] = {"arm_l": (A * .3, A * .5), "arm_r": (A * .12, -A * .62 + 3 * sin(t * 3)), "leg_l": (-L * .1, L * .95), "leg_r": (L * .1, L * .95)}
    return r

def bg():
    im = Image.new("RGBA", (W, H), (214, 150, 96, 255)); d = ImageDraw.Draw(im); d.rectangle([0, 420, W, H], fill=(176, 118, 70, 255)); d.line([0, 420, W, 420], fill=(120, 76, 44, 255), width=3)
    d.ellipse([740, 80, 860, 200], fill=(255, 226, 150, 255)); return im
if __name__ == "__main__":
    FPS, SEG = 24, 3.0; frames = []; marks = {}
    for ei, e in enumerate(EMOS):
        for i in range(int(SEG * FPS) + 8):
            t = (i - 8) / FPS; tt = max(t, 0.0); talk = .5 < tt < 2.6
            mouth = "mo" if talk and sin(tt * 2 * pi * 4.5 + 1.7 * sin(tt * 5)) > -.1 else "dong"; a = act(e, tt)
            ch.body = body_img(e, mouth, a["hat"]); im = bg()
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([W / 2 - 90, GROUND - 8, W / 2 + 90, GROUND + 8], fill=(0, 0, 0, 80)); im.alpha_composite(sh)
            im.alpha_composite(ch.render((W, H), (W / 2 + a["x"], GROUND - L * .93 + a["y"]), a["tilt"], a["sq"], a["tg"], {}, tt, wob=.3, zoom=Z))
            ImageDraw.Draw(im).text((20, 16), e.upper(), fill=(255, 255, 255, 255))
            if t >= 0:
                frames.append(im)
                if abs(tt - 1.3) < .5 / FPS and mouth: marks[e] = len(frames) - 1
        marks.setdefault(e, len(frames) - 30); print(e, flush=True)
    sheet = Image.new("RGB", (480 * 4, 270 * 2))
    for j, e in enumerate(EMOS): sheet.paste(frames[marks[e]].convert("RGB").resize((480, 270), Image.LANCZOS), ((j % 4) * 480, (j // 4) * 270))
    sheet.save(OUT / "bang.png"); g = [f.convert("RGB").resize((480, 270), Image.LANCZOS) for f in frames]
    g[0].save(OUT / "cao-boi.gif", save_all=True, append_images=g[1:], duration=42, loop=0); print("xong", OUT)
