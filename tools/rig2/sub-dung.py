"""Dựng lại film-submarine.mp4 (37,8 s, 9:16) — bản 2: dàn cảnh trung/rộng + tiêu cự nông (nhòe theo độ sâu) + nhân vật ăn ánh sáng (tô khối, ánh viền) + mặt tinh + diễn xuất nền.
Âm thanh dùng nguyên bản gốc của người dùng để so nhịp.
  python tools/rig2/sub-dung.py ... (thư viện)   |   chạy cảnh: python tools/rig2/sub-canh.py [giây-chụp ...] | --mp4"""
import importlib.util, json, math, random, subprocess, sys
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/rig2"))
from cat_don import key
def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, ROOT / "tools/rig2" / f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
M = _load("dcs", "day-cao-su.py"); M.INK = (24, 20, 22, 255); ST = _load("stage", "stage.py"); FACE = _load("face", "face.py")
W, H, FPS, DUR = 540, 960, 24, 37.83
EP = ROOT / "episodes/sub"; REF = ROOT / "tham-khao/film-submarine"; OUT = ROOT / "output/rig2/sub"; (OUT / "khung").mkdir(parents=True, exist_ok=True)
sin, cos, pi = math.sin, math.cos, math.pi
args = [a for a in sys.argv[1:] if not a.startswith("--")]; snaps = [float(a) for a in args]; MP4 = "--mp4" in sys.argv
def sm(a, b, t): u = min(max((t - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u
CFGP = EP / "chon.json"; CFG = json.loads(CFGP.read_text(encoding="utf-8")) if CFGP.exists() else {}
def pick(n, d=3): return CFG.get(n, d)

PLATE = {}
def plate(n):
    if n not in PLATE: PLATE[n] = ST.Plate(EP / f"nen/sb-sub-{n}-s{pick('bg-' + n, 2)}.png", W, H, over=1.45, parallax=.085)
    return PLATE[n]

# ------------------------------------------------------------------ nhân vật
class Cast:
    """Nhân vật theo tỉ lệ BẢN GỐC: đầu cầu + thân viên thuốc cao hẹp; chân ≈ 2.9 D, tay ≈ 1.6 D, nét ≈ 0.05 D (D = đường kính đầu)."""
    def __init__(self, name, tot=420, style=None, leg_heads=2.9, arm_heads=1.6):
        p = EP / f"nv2/sb2-{name}-s{pick('nv2-' + name, 1)}.png"; p = p if p.exists() else EP / f"nv/sb-nv-{name}-s{pick('nv-' + name)}.png"
        im = key(p); k = tot / im.height; self.raw = im.resize((max(1, round(im.width * k)), tot), Image.LANCZOS)
        self.head = FACE.find_head(self.raw); self.style = style or {}; self.name = name; D = 2 * self.head[2]
        self.ch = M.Char(self.raw, line_w=max(3, int(D * .05))); self.ch.hand_dot = .9; self.ch.shoe = 0; self.ch.leg_len, self.ch.arm_len = D * leg_heads, D * arm_heads
        bh = self.ch.bh; sy = min(.9, (self.head[1] + self.head[2] + .16 * (bh - self.head[1] - self.head[2])) / bh); self.ch.fit_anchors(sy, hip_y=.97)
        self.ch.leg_k, self.ch.leg_c, self.ch.leg_stiff, self.ch.arm_stiff = 600.0, 38.0, .4, .5
        self.L, self.A = self.ch.leg_len, self.ch.arm_len; self.cache = {}; self.ph = random.Random(name).random() * 6
    def face(self, emo, mouth=("closed", 0.0), look=(0, 0), blink=0.0, glasses=None, tilt=0.0, turn=0.0, lids=0.0):
        st = dict(self.style)
        if glasses is not None: st["glasses"] = glasses
        k = (emo, mouth[0], round(mouth[1], 1), round(look[0] * 4), round(look[1] * 4), round(blink), st.get("glasses"), round(tilt), round(turn * 8), round(lids * 6))
        if k not in self.cache:
            if len(self.cache) > 600: self.cache.clear()
            self.cache[k] = FACE.draw(self.raw, self.head, emo, mouth, (round(look[0] * 4) / 4, round(look[1] * 4) / 4), blink, st, tilt, round(turn * 8) / 8, round(lids * 6) / 6)
        return self.cache[k]
    def blinkv(self, t): return 1.0 if ((t * 1.0 + self.ph) % 3.1) < .13 else 0.0
    def idle(self, t):
        """Chuyển động nền khi đứng: thở, đung đưa, quay đầu nhẹ, liếc mắt dịch chuyển."""
        p = self.ph; sac = np.floor(t * .6 + p)                                           # liếc mắt đổi hướng sau mỗi ~1.7 s
        rs = random.Random(int(sac) * 7 + int(p * 10)); lx, ly = rs.uniform(-.5, .5), rs.uniform(-.25, .25)
        return dict(tilt=1.1 * sin(t * .9 + p), sq=(1 - .006 * sin(t * 1.7 + p), 1 + .012 * sin(t * 1.7 + p)), ftilt=2.0 * sin(t * .7 + p), turn=.22 * sin(t * .5 + p), look=(lx, ly))
    def draw(self, lay, root, z, tilt=0.0, sq=(1, 1), tg=None, t=0.0, emo="neutral", mouth=("closed", 0.0), look=(0, 0), glasses=None, ftilt=0.0, turn=0.0, lids=0.0, part="all"):
        self.ch.body = self.face(emo, mouth, look, self.blinkv(t), glasses, ftilt, turn, lids); a_ = (root, tilt, sq, tg or {}, {}, t)
        if part in ("all", "body"): lay.alpha_composite(self.ch.render((W, H), *a_, zoom=z, wob=.2, part="body"))
        if part in ("all", "arms"): lay.alpha_composite(self.ch.render((W, H), *a_, zoom=z, wob=.2, part="arms", advance=(part == "arms")))
    def rest(self, s=.45): return {"arm_l": (-self.A * s, self.A * .85), "arm_r": (self.A * s, self.A * .85), "leg_l": (-self.L * .1, self.L * .95), "leg_r": (self.L * .1, self.L * .95)}
    def root_for(self, feet, z): return feet - .93 * self.L * z
    def z_for(self, hd): return hd / (2 * self.head[2])
    def feet_for(self, hy, z): return hy + z * ((self.ch.bh - self.head[1]) + .93 * self.L)
CS = {}
STY = {"capt": dict(), "off": dict(glasses_r=.215, eye_gap=.33), "div1": dict(mustache=True, mouth_y=.5, eye_r=.13), "div2": dict(mustache=False, mouth_y=.5, eye_r=.13), "mar2": dict(), "cg": dict(mouth_y=.5)}
def C(n):
    if n not in CS: CS[n] = Cast(n, 330, STY.get(n, {}))
    return CS[n]

# ------------------------------------------------------------------ tô khối + ánh sáng cho lớp nhân vật
def shade(layer, light=(-.55, -.7), amb=.62, light_col=(255, 238, 215), rim_dir=(.8, -.2), rim_col=(120, 170, 235), rim_k=.42):
    a = np.asarray(layer).astype(np.float32); al = a[..., 3] > 128; dist = cv2.distanceTransform(al.astype(np.uint8), cv2.DIST_L2, 5); mx = float(dist.max())
    if mx < 6: return layer
    h = np.sqrt(np.clip(dist / (mx * .85), 0, 1)); h = cv2.GaussianBlur(h, (0, 0), 2.0); gy, gx = np.gradient(h); sc = mx * .9
    nx, ny, nz = -gx * sc, -gy * sc, np.ones_like(h); nn = np.sqrt(nx * nx + ny * ny + nz * nz); nx, ny, nz = nx / nn, ny / nn, nz / nn
    L = np.array([light[0], light[1], .75], np.float32); L /= np.linalg.norm(L); diff = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    shd = amb + (1 - amb) * diff; wgt = np.clip((dist - 2.0) / 7.0, 0, 1)[..., None]; lc = np.array(light_col, np.float32) / 255
    rgb = a[..., :3] * ((1 - wgt) + wgt * shd[..., None] * lc)
    rim = np.clip(nx * rim_dir[0] + ny * rim_dir[1], 0, 1) * np.clip(1 - nz, 0, 1) ** 1.2 * rim_k * 2.2
    rgb = rgb + np.array(rim_col, np.float32) * rim[..., None] * wgt; a[..., :3] = np.clip(rgb, 0, 255); return Image.fromarray(a.astype(np.uint8))

# ------------------------------------------------------------------ chữ (nhóm 2–3 từ theo từng từ gốc) — lớn hơn
WORDS = json.loads((REF / "tu.json").read_text(encoding="utf-8"))
def groups():
    g, cur = [], []
    for s, e, w in WORDS:
        cur.append((s, e, w))
        if w[-1] in ".,?!" or len(cur) >= 3 or (len(cur) == 2 and sum(len(x[2]) for x in cur) > 11): g.append(cur); cur = []
    if cur: g.append(cur)
    return [(x[0][0], (g[i + 1][0][0] if i + 1 < len(g) else DUR), " ".join(y[2] for y in x).upper()) for i, x in enumerate(g)]
CAPS = groups(); FONT = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 47)
def caption(t):
    for a, b, txt in CAPS:
        if a <= t < b:
            u = min(1, (t - a) / .08); sc = .86 + .14 * u + (.06 * sin(pi * u) if u < 1 else 0); d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
            bb = d0.textbbox((0, 0), txt, font=FONT, stroke_width=9); tmp = Image.new("RGBA", (bb[2] - bb[0] + 28, bb[3] - bb[1] + 28), (0, 0, 0, 0))
            ImageDraw.Draw(tmp).text((14 - bb[0], 14 - bb[1]), txt, font=FONT, fill=(255, 255, 255, 255), stroke_width=9, stroke_fill=(10, 8, 8, 255))
            k = min(1.0, (W - 24) / tmp.width) * sc; tmp = tmp.resize((max(1, int(tmp.width * k)), max(1, int(tmp.height * k))), Image.LANCZOS)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.alpha_composite(tmp, ((W - tmp.width) // 2, int(H * .685 - tmp.height / 2))); return lay
    return None

# ------------------------------------------------------------------ hiệu ứng
def tint(im, rgb):
    a = np.asarray(im.convert("RGB")).astype(np.float32); a *= np.array(rgb, np.float32) / 255.0; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
def bloom(im, k=.40, thr=212, rad=12):
    a = np.asarray(im.convert("RGB")).astype(np.float32); m = np.clip((a.max(2, keepdims=True) - thr) / (255 - thr), 0, 1) * a
    g = np.asarray(Image.fromarray(m.astype(np.uint8)).filter(ImageFilter.GaussianBlur(rad))).astype(np.float32); return Image.fromarray(np.clip(a + g * k, 0, 255).astype(np.uint8)).convert("RGBA")
def vignette(im, s=.45):
    yy, xx = np.mgrid[0:H, 0:W]; v = np.clip((np.sqrt(((xx - W / 2) / (W * .6)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2) - .5) * s, 0, .6)[..., None]
    return Image.fromarray((np.asarray(im.convert("RGB")).astype(np.float32) * (1 - v)).astype(np.uint8)).convert("RGBA")
GR = np.random.RandomState(2)
def grain(im, a=1.8):
    n = GR.randn(H, W, 1).astype(np.float32) * a; return Image.fromarray(np.clip(np.asarray(im.convert("RGB")).astype(np.float32) + n, 0, 255).astype(np.uint8)).convert("RGBA")
def particles(lay, t, kind, n=40, seed=1):
    r = random.Random(seed); d = ImageDraw.Draw(lay, "RGBA")
    for i in range(n):
        x0, y0, sp, sz = r.uniform(0, W), r.uniform(0, H), r.uniform(8, 40), r.uniform(1, 3)
        if kind == "bubble": y = (y0 - sp * t * 1.2) % H; x = x0 + 8 * sin(t * 1.3 + i); d.ellipse([x - sz, y - sz, x + sz, y + sz], outline=(200, 235, 235, 130), width=1)
        elif kind == "mote": y = (y0 + sp * t * .2) % H; x = (x0 + sp * t * .5) % W; d.ellipse([x - sz * .6, y - sz * .6, x + sz * .6, y + sz * .6], fill=(255, 220, 160, 90))
        elif kind == "rain": y = (y0 + sp * 30 * t) % H; x = x0 - y * .12; d.line([x, y, x - 3, y + 16], fill=(210, 225, 245, 90), width=1)
def rings(lay, c, u, col=(255, 255, 255)):
    d = ImageDraw.Draw(lay, "RGBA")
    for k in range(3):
        uu = u - k * .18
        if 0 < uu < 1: R = 14 + 60 * uu; d.ellipse([c[0] - R, c[1] - R, c[0] + R, c[1] + R], outline=col + (int(200 * (1 - uu)),), width=2)
def shake(im, amp, t):
    if amp <= 0: return im
    return im.transform(im.size, Image.AFFINE, (1, 0, amp * sin(t * 83), 0, 1, amp * .7 * cos(t * 71)), Image.BICUBIC)

# ------------------------------------------------------------------ khung chung của một cảnh
def stage_shot(pn, cam, actors, t, grade=(255, 255, 255), fx=(), light=(-.55, -.7), light_col=(255, 238, 215), rim_col=(120, 170, 235), dof_k=1.0, focus=None, fg=None):
    """actors: dict(name, x, feet, z, emo, mouth, look, tg, glasses, extra). Tiêu cự nét ở nhân vật cuối danh sách (chính) nếu focus=None.
    fg(lay, t): vật tiền cảnh (vẽ SAU nhân vật, bị nhòe)."""
    for a in actors:                                                              # vị trí theo ĐẦU: hx, hy (px màn hình) + hd (đường kính đầu px)
        if "hd" in a: c_ = C(a["name"]); a["z"] = c_.z_for(a["hd"]); a["x"] = a["hx"]; a["feet"] = c_.feet_for(a["hy"], a["z"])
    bg, disp = plate(pn).render(cam); bg = bloom(bg)
    fds = [ST.Plate.disp_at(disp, a["x"], min(a["feet"], H - 4)) for a in actors]; fcs = focus if focus is not None else (fds[-1] if fds else .45)
    if dof_k > 0: bg = ST.dof(bg, disp, fcs, dof_k)
    im = bg
    for a, fd in zip(actors, fds):
        c = C(a["name"]); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); root = (a["x"], c.root_for(a["feet"], a["z"])); idl = c.idle(t)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([a["x"] - 80 * a["z"], a["feet"] - 8, a["x"] + 80 * a["z"], a["feet"] + 8], fill=(0, 0, 0, 110)); lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
        c.draw(lay, root, a["z"], a.get("tilt", idl["tilt"]), a.get("sq", idl["sq"]), a.get("tg") or c.rest(), t, a.get("emo", "neutral"), a.get("mouth", ("closed", 0.0)), a.get("look", idl["look"]), a.get("glasses"), a.get("ftilt", idl["ftilt"]), a.get("turn", idl["turn"]), a.get("lids", 0.0))
        if a.get("extra"): a["extra"](lay, c)
        lay = shade(lay, light, rim_col=rim_col, light_col=light_col)
        if abs(fd - fcs) > .14 and dof_k > 0: arr = cv2.GaussianBlur(np.asarray(lay), (0, 0), min(6, 8 * (abs(fd - fcs) - .1))); lay = Image.fromarray(arr)
        occ = a.get("occlude", True)
        im.alpha_composite(ST.Plate.occlude(lay, disp, fd, margin=a.get("occm", .10)) if occ else lay)
    if fg is not None:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fg(lay, t); im.alpha_composite(Image.fromarray(cv2.GaussianBlur(np.asarray(lay), (0, 0), 7)))
    im = tint(im, grade)
    for f in fx:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); f(lay, t); im.alpha_composite(lay)
    return im
