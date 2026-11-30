"""Dựng video 'CAO BỒI TEX — SÚNG NHANH NHẤT MIỀN TÂY' (bản thử ~75 s).
Thành phần: phông FLUX (episodes/cao-boi-chien/nen) + nhân vật FLUX (cao bồi cb2, nhân vật phụ cao-boi-chien/nv) + tay chân dây cao su (day-cao-su.py)
+ giọng LoRA (episodes/cao-boi-chien/voice, miệng khớp theo độ to bằng lipsync.py) + SFX thư viện + tiếng súng/gió tổng hợp.
  python tools/rig2/cbc-dung.py [giây-chụp ...]      -> khung PNG vào output/rig2/cbc/khung/
  python tools/rig2/cbc-dung.py --mp4                -> output/rig2/cbc/cao-boi-chien.mp4"""
import importlib.util, json, math, os, random, re, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools")); from cat_don import key
def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, ROOT / "tools/rig2" / f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
M = _load("dcs", "day-cao-su.py"); FX = _load("fx", "fx.py"); LS = _load("ls", "lipsync.py"); GH = _load("gh", "cb2-ghep.py"); M.INK = (22, 20, 22, 255)
W, H, FPS = 960, 540, 24
EP = ROOT / "episodes/cao-boi-chien"; NEN = EP / "nen"; NV = EP / "nv"; VOICE = EP / "voice"; CB = ROOT / "episodes/cb2"
OUT = ROOT / "output/rig2/cbc"; (OUT / "khung").mkdir(parents=True, exist_ok=True)
sin, cos, pi = math.sin, math.cos, math.pi
args = [a for a in sys.argv[1:] if not a.startswith("--")]; snaps = [float(a) for a in args]; MP4 = "--mp4" in sys.argv
def sm(a, b, t): u = min(max((t - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u
CFG = json.loads((EP / "chon.json").read_text(encoding="utf-8")) if (EP / "chon.json").exists() else {}
def pick(n, d=1): return CFG.get(n, d)

# ---------------------------------------------------------------- kịch bản + thời điểm từng câu
LINES = []
for i, ln in enumerate([x for x in (EP / "script.txt").read_text(encoding="utf-8").splitlines() if re.match(r"^[a-z0-9_]+ *(\(.*?\))? *:", x)], 1):
    m = re.match(r"^([a-z0-9_]+) *(?:\((.*?)\))? *:\s*(.*)$", ln); LINES.append(dict(i=i, role=m.group(1), par=m.group(2) or "", text=re.sub(r"\*", "", m.group(3)).strip()))
def wav_len(p):
    import soundfile as sf
    x, sr = sf.read(p); return len(x) / sr
GAP = {1: .5, 4: .25, 5: .45, 9: .3, 11: .55, 12: .3, 14: .55, 15: .3, 17: .35, 18: .2, 19: .55, 20: .6, 21: .25, 22: .3, 23: .35}
t_cur = 0.6
for L in LINES:
    p = VOICE / f"{L['i']:03d}.wav"; L["path"] = p; L["dur"] = wav_len(p) if p.exists() else 2.0; L["t0"] = t_cur; t_cur += L["dur"] + GAP.get(L["i"], .35)
    L["lv"] = LS.levels(str(p), None, FPS) if p.exists() else np.zeros(int(L["dur"] * FPS) + 2, int)
DURATION = LINES[-1]["t0"] + LINES[-1]["dur"] + 1.6
def T(i): return LINES[i - 1]["t0"]
def active(t):
    for L in LINES:
        if L["t0"] <= t < L["t0"] + L["dur"] + .12: return L
    return None
def talk(role, t):
    """Mức mở miệng 0/1/2 của vai `role` tại giây t."""
    L = active(t)
    if not L or L["role"] != role: return 0
    k = int((t - L["t0"]) * FPS); return int(L["lv"][k]) if 0 <= k < len(L["lv"]) else 0

# ---------------------------------------------------------------- phông + vật
def plate(name, n, scale=1.35):
    im = Image.open(NEN / f"cbc-{name}-s{n}.png").convert("RGB"); k = max(W * scale / im.width, H * scale / im.height)
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
PL = {"pho": plate("pho", pick("pho", 3)), "quan": plate("quan", pick("quan", 1)), "dau": plate("dau", pick("dau", 2)), "samac": plate("samac", pick("samac", 2))}
def cam(img, zoom=1.0, cx=.5, cy=.5, scale=1.35):
    pw, ph = img.size; cw, ch = W * scale / zoom, H * scale / zoom; x0 = min(max(cx * pw - cw / 2, 0), pw - cw); y0 = min(max(cy * ph - ch / 2, 0), ph - ch)
    return img.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC).convert("RGBA")
def sprite(path, h=None, lo=30, hi=90, flip=False):
    im = key(path, lo=lo, hi=hi)
    if h: im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    return ImageOps.mirror(im) if flip else im
def have(p): return Path(p).exists()
S_NGUA = sprite(NEN / f"cbc-ngua-s{pick('ngua', 3)}.png", 250); S_CO = sprite(NEN / f"cbc-co-lan-s{pick('colan')}.png", 70); S_QUANTAI = sprite(NEN / f"cbc-quan-tai-s{pick('quantai')}.png", 230)
S_SUNG_B = sprite(NV / f"cbc-sung-bacco-s{pick('sungbacco')}.png", 150) if have(NV / f"cbc-sung-bacco-s{pick('sungbacco')}.png") else None
S_CHO = sprite(NV / f"cbc-cho-s{pick('cho')}.png", 110) if have(NV / f"cbc-cho-s{pick('cho')}.png") else None
S_GA = sprite(NV / f"cbc-ga-s{pick('ga')}.png", 70) if have(NV / f"cbc-ga-s{pick('ga')}.png") else None
S_GUN = key(CB / "goc/cbg-sung-s1.png")

# ---------------------------------------------------------------- nhân vật (thân FLUX + dây cao su)
class Cast:
    def __init__(self, img, tot=300, sy=.66, line_w=9, boot=False, leg=.34, arm=.30, hand=1.5, scale_leg=1.0):
        k = tot / img.height; self.raw = img.resize((max(1, round(img.width * k)), tot), Image.LANCZOS); self.body = self.raw; self.sx = 1.0
        self.ch = M.Char(self.raw, line_w=line_w); self.ch.hand_dot = hand
        if boot: self.ch.boot = 1.25
        else: self.ch.shoe = 1.1
        self.ch.leg_len, self.ch.arm_len = self.ch.bh * leg, self.ch.bh * arm; self.ch.fit_anchors(sy); self.ch.leg_k, self.ch.leg_c, self.ch.leg_stiff, self.ch.arm_stiff = 650.0, 40.0, .35, .45
        self.L, self.A = self.ch.leg_len, self.ch.arm_len; self.last = None
    def reset(self): self.ch.sp = {}
    def draw(self, lay, root, z, tilt=0.0, sq=(1, 1), tg=None, t=0.0, part="all", body=None):
        if body is not None: self.ch.body = body
        else: self.ch.body = self.raw
        a_ = (root, tilt, sq, tg or {}, {}, t)
        if part in ("all", "body"): lay.alpha_composite(self.ch.render((W, H), *a_, zoom=z, wob=.25, part="body"))
        if part in ("all", "arms"): lay.alpha_composite(self.ch.render((W, H), *a_, zoom=z, wob=.25, part="arms", advance=(part == "arms")))
    def rest(self, spread=.5): return {"arm_l": (-self.A * spread, self.A * .85), "arm_r": (self.A * spread, self.A * .85), "leg_l": (-self.L * .1, self.L * .95), "leg_r": (self.L * .1, self.L * .95)}
    def hip_y(self, feet, z): return feet - .93 * self.L * z
def nv_body(name):
    p = NV / f"cbc-nv-{name}-s{pick('nv-' + name)}.png"
    return key(p) if have(p) else None
class SpriteActor:
    """Nhân vật phụ giữ nguyên dáng chibi của ảnh FLUX (tay chân ngắn sẵn có): chỉ nhún/nghiêng/co giãn theo lời, không gắn dây tay chân."""
    def __init__(self, img, height):
        k = height / img.height; self.raw = img.resize((max(1, round(img.width * k)), height), Image.LANCZOS); self.A = height * .3; self.L = height * .3
    def hip_y(self, feet, z): return feet
    def rest(self, *a, **k): return {}
    def reset(self): pass
    def draw(self, lay, root, z=1.0, tilt=0.0, sq=(1, 1), tg=None, t=0.0, part="all", body=None):
        im = self.raw; w, h = int(im.width * z * sq[0]), int(im.height * z * sq[1]); s = im.resize((max(1, w), max(1, h)), Image.LANCZOS)
        if tilt:
            pad = Image.new("RGBA", (s.width * 2, s.height * 2), (0, 0, 0, 0)); pad.alpha_composite(s, (s.width // 2, s.height)); pad = pad.rotate(-tilt, resample=Image.BICUBIC, center=(s.width, s.height * 2)); lay.alpha_composite(pad, (int(root[0] - s.width), int(root[1] - s.height * 2))); return
        lay.alpha_composite(s, (int(root[0] - s.width / 2), int(root[1] - s.height)))
CAST = {}
def cast(name):
    if name in CAST: return CAST[name]
    H_ = {"bacco": 250, "batam": 300, "lao": 330}
    im = nv_body(name); CAST[name] = SpriteActor(im, H_[name]) if im is not None else None
    return CAST[name]

# ---- Cao bồi Tex: thân chính diện + 7 cảm xúc (mặt FLUX) + nón rời lắc; thân nghiêng
HAT = Image.open(CB / "non.png").convert("RGBA"); HAT_SCALE = 1.4
def _hat_fixed(body, rot, hat_on=True):
    bx0, bx1, hy = GH.head_box(body); hw = bx1 - bx0; k = hw * HAT_SCALE / HAT.width; hs = HAT.resize((int(HAT.width * k), int(HAT.height * k)), Image.LANCZOS)
    pad = int(hs.height * .75); CW = max(body.width, hs.width) + 60; can = Image.new("RGBA", (CW, body.height + pad), (0, 0, 0, 0)); ox = (CW - body.width) // 2; can.alpha_composite(body, (ox, pad))
    if hat_on:
        h2 = hs.rotate(-rot, expand=True, resample=Image.BICUBIC, center=(hs.width / 2, hs.height * .8)) if rot else hs
        can.alpha_composite(h2, (int(ox + (bx0 + bx1) / 2 - h2.width / 2), int(pad + body.height * .26 - h2.height * .68)))
    return can
FACE = {}
for e in ("dac-y", "gian", "so", "soc", "vui", "buon", "nghi-ngo"):
    for m in ("dong", "mo"):
        p = CB / f"mat/final/{e}-{m}.png"
        if have(p): FACE[(e, m)] = Image.open(p).convert("RGBA")
BASE_FACE = FACE[("dac-y", "dong")]
_TS = {}
def tex_img(e, mouth, rot, hat_on=True):
    k = (e, mouth, round(rot), hat_on)
    if k not in _TS:
        if "s" not in _TS: _TS["s"] = 300 / _hat_fixed(BASE_FACE, 0).height
        c = _hat_fixed(FACE.get((e, mouth), BASE_FACE), round(rot), hat_on); _TS[k] = c.resize((max(1, round(c.width * _TS["s"])), max(1, round(c.height * _TS["s"]))), Image.LANCZOS)
    return _TS[k]
def clean_goc(path, side):
    return GH.clean_body(path) if False else None
TEX = Cast(tex_img("dac-y", "dong", 0), 300, .80, 9, True, .36, .30)
TEX_SIDE_IMG = None
def tex_side(rot=0.0, hat_on=True, flip=False):
    global TEX_SIDE_IMG
    if TEX_SIDE_IMG is None:
        _old = sys.argv; sys.argv = ["x"]                       # cb2-di.py đọc sys.argv khi import
        sp = importlib.util.spec_from_file_location("cb2di", ROOT / "tools/rig2/cb2-di.py"); m_ = importlib.util.module_from_spec(sp); sp.loader.exec_module(m_); TEX_SIDE_IMG = m_; sys.argv = _old
    return TEX_SIDE_IMG.img("side", rot, hat_on, flip)
TEXS = None
def tex_side_cast():
    global TEXS
    if TEXS is None:
        TEXS = Cast(tex_side(0, True), 300, .82, 9, True, .36, .30); TEXS.ch.fit_anchors(.82, side=True); TEXS.ch.behind = {"arm_l"}; TEXS.ch.shoe_dir = {"leg_l": 1, "leg_r": 1}
    return TEXS

# ---------------------------------------------------------------- tiện ích vẽ
def newlay(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def shadow(lay, x, y, w, a=85):
    s = newlay(); ImageDraw.Draw(s).ellipse([x - w / 2, y - 8, x + w / 2, y + 8], fill=(0, 0, 0, a)); lay.alpha_composite(s.filter(ImageFilter.GaussianBlur(4)))
def paste_c(lay, spr, c, scale=1.0, rot=0.0, flip=False, alpha=1.0):
    s = spr if scale == 1 else spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.LANCZOS)
    if flip: s = ImageOps.mirror(s)
    if rot: s = s.rotate(-rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1: s = s.copy(); s.putalpha(s.split()[3].point(lambda v: int(v * alpha)))
    lay.alpha_composite(s, (int(c[0] - s.width / 2), int(c[1] - s.height / 2)))
def line(lay, p0, p1, w=2, col=(30, 26, 26, 235), sag=0.0):
    d = ImageDraw.Draw(lay, "RGBA"); d.line([(lerp(p0[0], p1[0], i / 20), lerp(p0[1], p1[1], i / 20) + sag * 4 * (i / 20) * (1 - i / 20)) for i in range(21)], fill=col, width=w)
def gait(ph):
    ph %= 1.0
    if ph < .5: return .5 - ph / .5, 0.0
    u = (ph - .5) / .5; e = u * u * (3 - 2 * u); return -.5 + e, sin(pi * u)
def walk_tg(a, cyc, amp=.3):
    fl, ll = gait(cyc); fr, lr = gait(cyc + .5); L, A = a.L, a.A
    return {"leg_l": (-L * .1 + fl * L * amp, L * .93 - ll * L * .25), "leg_r": (L * .1 + fr * L * amp, L * .93 - lr * L * .25), "arm_l": (-A * .5 - fr * A * .3, A * .8), "arm_r": (A * .5 - fl * A * .3, A * .8)}
def tint(im, rgb=(255, 244, 228)):
    a = np.asarray(im).astype(np.float32); a[..., :3] *= np.array(rgb, np.float32) / 255; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
rnd = random.Random(5); DUST = [[rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(.7, 1.8), rnd.uniform(8, 30)] for _ in range(36)]
def post(im, t):
    d = ImageDraw.Draw(im, "RGBA")
    for x, y, r, v in DUST: xx = (x + v * t * 2) % W; yy = y + 6 * sin(t + x); d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 240, 200, 70))
    yy, xx = np.mgrid[0:H, 0:W]; v = np.clip((np.sqrt(((xx - W / 2) / (W * .7)) ** 2 + ((yy - H * .5) / (H * .65)) ** 2) - .72) * .5, 0, .34)[..., None]
    return Image.fromarray((np.asarray(im.convert("RGB")).astype(np.float32) * (1 - v)).astype(np.uint8))

# ---------------------------------------------------------------- phụ đề (vàng viền đen, cụm ≤ 7 chữ, chia theo độ dài câu)
FONT = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 34)
def caption(t):
    L = active(t)
    if not L: return None
    words = L["text"].split(); chunks = [words[i:i + 6] for i in range(0, len(words), 6)];
    k = min(len(chunks) - 1, int((t - L["t0"]) / max(L["dur"], .1) * len(chunks))); txt = " ".join(chunks[k]).upper()
    NAME = {"gk": "", "tex": "TEX", "ngua": "NGỰA MÙI TÂY", "batam": "BÀ TÁM", "lao": "LÃO QUAN", "bacco": "BÀ CỐ"}[L["role"]]
    COL = {"tex": (255, 214, 64), "ngua": (190, 230, 255), "batam": (255, 170, 200), "lao": (210, 190, 255), "bacco": (190, 255, 190), "gk": (255, 255, 255)}[L["role"]]
    lay = newlay(); d = ImageDraw.Draw(lay)
    bb = d.textbbox((0, 0), txt, font=FONT, stroke_width=6); w = bb[2] - bb[0]; sc = min(1.0, (W - 40) / w)
    tmp = Image.new("RGBA", (w + 20, bb[3] - bb[1] + 20), (0, 0, 0, 0)); ImageDraw.Draw(tmp).text((10 - bb[0], 10 - bb[1]), txt, font=FONT, fill=COL + (255,), stroke_width=6, stroke_fill=(15, 10, 8, 255))
    if sc < 1: tmp = tmp.resize((int(tmp.width * sc), int(tmp.height * sc)), Image.LANCZOS)
    lay.alpha_composite(tmp, ((W - tmp.width) // 2, H - 64 - tmp.height // 2)); return lay
