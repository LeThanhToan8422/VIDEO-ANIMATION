"""Luffy / Zoro / Sanji tung chiêu (bản thử): Gomu Gomu no Pistol, Santoryu Oni Giri, Diable Jambe.
Thân FLUX (chính diện + nghiêng) + tay chân dây cao su + hiệu ứng code (fx.py).
python tools/rig2/chieu-thuc.py luffy|zoro|sanji|all [giây-chụp ...]   -> output/rig2/chieu-thuc/<tên>.gif (+ khung-<tên>-<giây>.png)"""
import importlib.util, json, math, os, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from cat_don import key
HERE = Path(__file__).parent
def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, HERE / f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
M = _load("dcs", "day-cao-su.py"); FX = _load("fx", "fx.py")
M.INK = (22, 20, 22, 255) if os.environ.get("OP_SET", "op2") == "op2" else M.INK
W, H, H0 = 960, 540, 250
GROUND, Z, TX = 472, 0.80, 630
import os
SET = os.environ.get("OP_SET", "op2")                         # op = thân đậu cũ, op2 = chibi theo bảng mẫu người dùng
OP = ROOT / "episodes/op"; OP2 = ROOT / "episodes/op2"; DIR = OP2 if SET == "op2" else OP
if SET == "op2": M_INK = (22, 20, 22, 255)
args = sys.argv[1:]
who = args[0] if args else "all"
snaps = [float(a) for a in args[1:]]
OUT = ROOT / "output/rig2/chieu-thuc"; OUT.mkdir(parents=True, exist_ok=True)
sin, cos, pi = math.sin, math.cos, math.pi
def sm(a, b, t): u = min(max((t - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u

# ------------------------------------------------------------ tài nguyên
def pick(cfg, k, default): return cfg.get(k, default)
CFG = json.loads((OP / "chon.json").read_text(encoding="utf-8")) if (OP / "chon.json").exists() else {}
CFG2 = json.loads((OP2 / "chon.json").read_text(encoding="utf-8")) if (OP2 / "chon.json").exists() else {}
def cut(path, height=None):
    im = key(path); return im if height is None else im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
def body_img(char, view):
    lo, hi = (150, 50) if char == "zoro" else (30, 90)
    if SET == "op2":
        front = OP2 / "than" / f"op2-{char}-front-s{CFG2[char]}.png"
        p = front if view == "front" else OP2 / "mat" / f"{char}-side-s{CFG2.get(char + '_side', 1)}.png"
        im = key(p if p.exists() else front, lo=lo, hi=hi)
        cb = {("luffy", "side"): .80}.get((char, view))
        if cb: im = im.crop((0, 0, im.width, int(im.height * cb)))              # bỏ phần chân/giày còn sót ở thân nghiêng
    else:
        p = OP / "than" / f"op-{char}-{view}-s{CFG.get(char + '_' + view, 1)}.png"
        im = key(p, lo=lo, hi=hi) if p.exists() else key(ROOT / ("episodes/rig-coffin/coffin-than-s1.png" if view == "front" else "episodes/rig-coffin-goc/coffin-nghieng-s1.png"))
    return im.resize((round(im.width * H0 / im.height), H0), Image.LANCZOS)
def face_img(char, name):
    p = DIR / "mat" / "final" / char / f"{name}.png"
    if p.exists():
        im = Image.open(p).convert("RGBA"); return im.resize((round(im.width * H0 / im.height), H0), Image.LANCZOS)
    return None
def bg_img():
    p = OP / "nen" / f"op-nen-s{CFG.get('nen', 1)}.png"
    if not p.exists(): return Image.new("RGBA", (W, H), (230, 150, 90, 255))
    im = Image.open(p).convert("RGBA"); k = max(W / im.width, H / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return im.crop((0, im.height - H, W, im.height)) if im.width == W else im.crop(((im.width - W) // 2, im.height - H, (im.width - W) // 2 + W, im.height))
def prop_img(n, h):
    p = OP / "nen" / f"op-{n}-s{CFG.get(n, 1)}.png"
    if p.exists(): return cut(p, h)
    im = Image.new("RGBA", (int(h * .7), h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle([0, 0, im.width - 1, h - 1], 12, fill=(160, 110, 70, 255), outline=(40, 20, 10, 255), width=4); return im
BG = bg_img(); ROCK = prop_img("da", 190); LOG = prop_img("go", 230); CRATE = prop_img("thung", 180)

SY = {("luffy", "front"): .68, ("zoro", "front"): .68, ("sanji", "front"): .70, ("luffy", "side"): .78, ("zoro", "side"): .74, ("sanji", "side"): .80}
def mk(img, kind, char="luffy"):
    ch = M.Char(img, line_w=9 if SET == "op2" else 11); ch.leg_k, ch.leg_c, ch.leg_stiff, ch.arm_stiff = 700.0, 42.0, 0.35, 0.4
    if SET == "op2": ch.hand_dot, ch.shoe = 1.55, 1.0                     # chấm tay đen to + giày đen bầu như bảng mẫu
    if kind == "side": ch.shoe_dir = {"leg_l": 1, "leg_r": 1}
    ch.fit_anchors(SY.get((char, kind), .68), side=(kind == "side"))            # neo vai/hông theo bề rộng thân thật
    if kind == "side": ch.behind = {"arm_l"}
    return ch

# ------------------------------------------------------------ vật vẽ bằng code: nắm đấm, kiếm
def fist_sprite(r=30, skin=(236, 176, 128, 255), ink=(58, 34, 36, 255)):
    K = 4; S = (r * 2 + 12) * K; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S // 2
    d.ellipse([c - r * K, c - r * K * .85, c + r * K, c + r * K * .85], fill=ink)
    d.ellipse([c - r * K + 5 * K, c - r * K * .85 + 5 * K, c + r * K - 5 * K, c + r * K * .85 - 5 * K], fill=skin)
    for i in (-1, 0, 1): d.arc([c + i * r * K * .45 - r * K * .3, c - r * K * .5, c + i * r * K * .45 + r * K * .3, c + r * K * .1], 200, 340, fill=ink, width=4 * K)
    return im.resize((S // K, S // K), Image.LANCZOS)
def black_fist(r=32):
    K = 4; S = (r * 2 + 8) * K; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S // 2
    d.ellipse([c - r * K, c - r * K, c + r * K, c + r * K], fill=(22, 20, 22, 255)); d.ellipse([c - r * K * .55, c - r * K * .62, c - r * K * .2, c - r * K * .3], fill=(90, 88, 95, 255))
    return im.resize((S // K, S // K), Image.LANCZOS)
FIST = black_fist() if SET == "op2" else fist_sprite()

def draw_sword(layer, pos, ang, length=170, hilt=(250, 250, 245), blade=(215, 222, 230)):
    """Katana: pos = tay cầm, ang độ (0 = chỉ sang phải, + = xuôi chiều kim đồng hồ)."""
    K = 3; L = int(length * K); S = L * 2 + 60; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S // 2
    ink = (30, 22, 24, 255)
    d.rounded_rectangle([c - 34 * K, c - 6 * K, c + 4 * K, c + 6 * K], 5 * K, fill=ink); d.rounded_rectangle([c - 31 * K, c - 4 * K, c + 2 * K, c + 4 * K], 4 * K, fill=hilt)
    d.ellipse([c + 2 * K, c - 11 * K, c + 10 * K, c + 11 * K], fill=ink); d.ellipse([c + 4 * K, c - 8 * K, c + 8 * K, c + 8 * K], fill=(235, 190, 70, 255))
    d.polygon([(c + 9 * K, c - 6 * K), (c + L, c - 1 * K), (c + L + 6 * K, c + 2 * K), (c + 9 * K, c + 6 * K)], fill=ink)
    d.polygon([(c + 11 * K, c - 4 * K), (c + L - 2 * K, c - 0.5 * K), (c + L + 2 * K, c + 1 * K), (c + 11 * K, c + 3 * K)], fill=blade)
    d.line([(c + 14 * K, c - 1.5 * K), (c + L - 10 * K, c - 0.2 * K)], fill=(255, 255, 255, 255), width=K)
    im = im.rotate(-ang, resample=Image.BICUBIC, center=(c, c)).resize((S // K, S // K), Image.LANCZOS)
    layer.alpha_composite(im, (int(pos[0] - im.width / 2), int(pos[1] - im.height / 2)))

def tint(im, rgb=(255, 232, 205)):
    a = np.asarray(im).astype(np.float32); a[..., :3] *= np.array(rgb, np.float32) / 255 * .98
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
def shadow(x, y, w):
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([x - w / 2, y - 9, x + w / 2, y + 9], fill=(0, 0, 0, 110)); return sh.filter(ImageFilter.GaussianBlur(5))
def paste_rot(layer, sprite, c, rot=0.0, scale=1.0, alpha=1.0):
    s = sprite.resize((max(1, int(sprite.width * scale)), max(1, int(sprite.height * scale))), Image.LANCZOS) if scale != 1 else sprite
    s = s.rotate(-rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1: s = s.copy(); s.putalpha(s.split()[3].point(lambda v: int(v * alpha)))
    layer.alpha_composite(s, (int(c[0] - s.width / 2), int(c[1] - s.height / 2)))
def slices(sprite, theta, gap, n=3):
    """Cắt sprite thành 3 dải theo đường chéo; trả [(ảnh, hướng đẩy)]."""
    w, h = sprite.size; yy, xx = np.mgrid[0:h, 0:w]; nx, ny = -math.sin(math.radians(theta)), math.cos(math.radians(theta))
    s = (xx - w / 2) * nx + (yy - h / 2) * ny; out = []
    for lo, hi, push in ((-1e9, -gap, -1), (-gap, gap, 0), (gap, 1e9, 1)):
        m = ((s >= lo) & (s < hi)).astype(np.uint8) * 255; im = sprite.copy(); a = np.minimum(np.asarray(im.split()[3]), m); im.putalpha(Image.fromarray(a)); out.append((im, push, (nx, ny)))
    return out

# ------------------------------------------------------------ khung chung
class Actor:
    def __init__(self, char):
        self.char = char; self.base_w = {"leg_l": 1.5, "leg_r": 1.5} if (SET == "op2" and char == "sanji") else {}; self.front = mk(body_img(char, "front"), "front", char); self.side = mk(body_img(char, "side"), "side", char)
        self.cur = None; self.trail = []
    def use(self, kind):
        if self.cur != kind: (self.side if kind == "side" else self.front).sp = {}; self.cur = kind
        return self.side if kind == "side" else self.front
    def set_face(self, name):
        f = face_img(self.char, name)
        if f is not None: self.front.body = f

def anchor_world(ch, k, root, tilt, sq, z): return ch.anchor(k, root, tilt, sq, z)

def standing(L, A, dx=0.0):
    return {"leg_l": (-L * .08, L * .95), "leg_r": (L * .08, L * .95), "arm_l": (-A * .1, A * .9), "arm_r": (A * .1, A * .9)}

def render_shot(actor, state_fn, dur, snap_name):
    FPS = 24; frames = []; snapset = {round(s * FPS) for s in snaps}
    for i in range(int(dur * FPS)):
        t = i / FPS; S = state_fn(t, actor)
        im = BG.copy()
        im.alpha_composite(shadow(S["root"][0], GROUND + 4, 150 * Z * (1.0 if S.get("kind") != "side" else 1.2)))
        for lay, mode in S.get("under", []): (FX.add(im, lay) if mode == "add" else im.alpha_composite(lay))
        for (spr, c, rot, sc, al) in S.get("targets", []): lay = FX.new(W, H); paste_rot(lay, spr, c, rot, sc, al); im.alpha_composite(lay)
        ch = actor.use(S["kind"]); ch.limb_color = S.get("limb_color", {}); lw_ = dict(actor.base_w)
        for k_, v_ in S.get("limb_w", {}).items(): lw_[k_] = lw_.get(k_, 1.0) * v_
        ch.limb_w = lw_
        if S.get("snap"):
            for k, p in S["snap"].items(): ch.sp[k] = M.Spring(p, k=200 if k.startswith("arm") else 700, c=15 if k.startswith("arm") else 42)
        a_ = (S["root"], S["tilt"], S.get("sq", (1, 1)), S["tg"], S.get("bend", {}), t)
        bl = ch.render((W, H), *a_, zoom=Z, wob=.25, part="body"); al = ch.render((W, H), *a_, zoom=Z, wob=.25, part="arms", advance=False)
        actor_layer = FX.new(W, H); actor_layer.alpha_composite(bl); actor_layer.alpha_composite(al)
        if S.get("afterimage"):
            for j, old in enumerate(actor.trail[-6:][::-1]):
                g = old.copy(); g.putalpha(g.split()[3].point(lambda v, j=j: int(v * .30 * (1 - j / 6)))); im.alpha_composite(tint(g, (170, 220, 255)))
        actor.trail.append(actor_layer.copy()); actor.trail = actor.trail[-8:]
        im.alpha_composite(tint(bl)); im.alpha_composite(tint(al))
        S["_ch"] = ch
        for fn in S.get("over", []):                                  # hiệu ứng/đồ vật phụ thuộc vị trí tay chân sau khi render
            r = fn(ch, t)
            for lay, mode in (r or []): (FX.add(im, lay) if mode == "add" else im.alpha_composite(lay))
        im = im.convert("RGB")
        cam = S.get("cam")
        if cam: im = FX.camera(im, cam[0], cam[1], cam[2], t)
        if S.get("flash"): im = FX.flash(im, S["flash"])
        for lay in S.get("text", []): im = Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")
        yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (W * .8)) ** 2 + ((yy - H / 2) / (H * .8)) ** 2)
        v = (np.clip((d - .6) * .8, 0, .5))[..., None]; im = Image.fromarray((np.asarray(im) * (1 - v)).astype(np.uint8))
        frames.append(im)
        if i in snapset: im.save(OUT / f"khung-{snap_name}-{t:05.2f}.png")
    g = [f.resize((480, 270), Image.LANCZOS) for f in frames[::1]]
    g[0].save(OUT / f"{snap_name}.gif", save_all=True, append_images=g[1:], duration=42, loop=0); print(snap_name, "xong", flush=True)
    return frames

def hit_phys(t, th, p0, v=(620, -260), g=900, spin=420, life=1.2):
    """Vật bị đánh bay: trả (toạ độ, góc quay, alpha) hoặc None khi chưa bị đánh."""
    if t < th: return (p0, 0.0, 1.0)
    d = t - th; return ((p0[0] + v[0] * d, p0[1] + v[1] * d + .5 * g * d * d), spin * d, max(0.0, 1 - max(0, d - life * .6) / (life * .4)))

# ------------------------------------------------------------ LUFFY: Gomu Gomu no Pistol
def luffy(t, a):
    ch_f, ch_s = a.front, a.side; L, A, bh = ch_s.leg_len, ch_s.arm_len, ch_s.bh
    T = {"turn": .95, "wind": 1.15, "shoot": 1.95, "hit": 2.03, "end": 3.1}
    hip_y = GROUND - L * .93 * Z; X0 = 250
    S = dict(kind="front", root=(X0, hip_y), tilt=0.0, sq=(1, 1), tg=standing(L, A), over=[], text=[], under=[])
    tgt_c = (TX, GROUND - 95); fist_pos = None
    if t < T["turn"]:
        a.set_face("dac-y-dong" if t < .5 else ("vui-mo" if int(t * 8) % 2 else "vui-dong"))
        S.update(kind="front", root=(X0, hip_y - 4 * abs(sin(t * 7))), tilt=2 * sin(t * 7), tg={"arm_l": (-A * .6, A * .6), "arm_r": (A * .6, A * .6), "leg_l": (-L * .1, L * .95), "leg_r": (L * .1, L * .95)})
    else:
        S["kind"] = "side"; ch = ch_s
        anc = lambda k, root, tilt, sq: ch.anchor(k, root, tilt, sq, Z)
        if t < T["wind"]:                                          # xoay sang ngang, vào thế
            u = sm(T["turn"], T["wind"], t); S.update(root=(X0, hip_y), tilt=-6 * u, sq=(1 + .05 * sin(u * pi), 1 - .06 * sin(u * pi)),
                tg={"leg_l": (-L * .3 * u, L * .95), "leg_r": (L * .28 * u, L * .95), "arm_l": (A * .3, A * .6), "arm_r": (-A * .3 * u, A * .9)})
        elif t < T["shoot"]:                                       # lấy đà: tay phải kéo ra sau, người ngả
            u = sm(T["wind"], T["shoot"], t); root = (X0 - 10 * u, hip_y); tilt = -6 - 10 * u; sq = (1, 1 - .05 * u)
            a0 = anc("arm_r", root, tilt, sq); back = (a0[0] - A * Z * (.95 + .3 * u), a0[1] + A * Z * .45)
            S.update(root=root, tilt=tilt, sq=sq, tg={"leg_l": (-L * .34, L * .95), "leg_r": (L * .3, L * .95), "arm_l": (A * .55, -A * .1), "arm_r": ((back[0] - a0[0]) / Z, (back[1] - a0[1]) / Z)})
            S["text"].append(FX.text_pop(W, H, "GOMU GOMU NO...", t - T["wind"], (W // 2, 110), 78, (255, 235, 60)))
            fist_pos = back
        else:                                                      # bắn!
            d = t - T["shoot"]; lunge = sm(T["shoot"], T["hit"] + .1, t) * 40
            root = (X0 + lunge, hip_y); tilt = 10 if t < T["hit"] + .9 else lerp(10, 0, sm(T["hit"] + .9, T["end"], t)); sq = (1, 1)
            a0 = anc("arm_r", root, tilt, sq); hit_pt = (TX - 52, tgt_c[1] - 4)
            fl = sm(T["shoot"], T["hit"], t)
            if t < T["hit"] + .38: hp = (lerp(a0[0] + 10, hit_pt[0], fl), lerp(a0[1], hit_pt[1], fl))
            else: u = sm(T["hit"] + .38, T["end"] - .2, t); hp = (lerp(hit_pt[0], a0[0] + A * Z * .2, u), lerp(hit_pt[1], a0[1] + A * Z * .85, u))
            S.update(root=root, tilt=tilt, sq=sq, tg={"leg_l": (-L * .36, L * .95), "leg_r": (L * .34, L * .95), "arm_l": (-A * .4, A * .4), "arm_r": ((hp[0] - a0[0]) / Z, (hp[1] - a0[1]) / Z)}, snap={"arm_r": hp} if t < T["hit"] + .02 else None)
            fist_pos = hp
            S["text"].append(FX.text_pop(W, H, "GOMU GOMU NO...", t - T["wind"], (W // 2, 110), 78, (255, 235, 60), hold=.9))
            S["text"].append(FX.text_pop(W, H, "PISTOL!!", t - T["hit"], (W // 2, 205), 118, (255, 90, 40), hold=1.3, rot=-5))
    # mục tiêu
    th = T["hit"] + .02; p, rot, al = hit_phys(t, th + .22, tgt_c, v=(700, -300), spin=360)
    S["targets"] = [(ROCK, p, rot, 1.0, al)]
    if T["shoot"] <= t:
        hu = (t - T["hit"])
        if 0 <= hu < .7:
            S["under"].append((FX.speed_lines(W, H, (TX, tgt_c[1]), 1 - hu / .7, seed=2), "add"))
    # hiệu ứng phụ: nắm đấm ở đầu dây, nổ, vòng sóng
    def ov(ch, tt):
        out = []
        if fist_pos is not None:
            e = ch.last_ends["arm_r"]; lay = FX.new(W, H); lay.alpha_composite(FIST, (int(e[0] - FIST.width / 2), int(e[1] - FIST.height / 2))); out.append((lay, "n"))
        hu = tt - T["hit"]
        if 0 <= hu < .55:
            u = hu / .55; out.append((FX.burst(W, H, (TX - 30, tgt_c[1]), 150, u), "add")); out.append((FX.ring(W, H, (TX - 30, tgt_c[1] + 40), 230, u), "add"))
        return out
    S["over"].append(ov)
    hu = t - T["hit"]
    S["cam"] = (1.0 + .28 * sin(pi * min(1, max(0, hu / .6))) if 0 <= hu < .6 else 1.0, (lerp(W / 2, TX, .55), GROUND - 120), 7 * max(0, 1 - hu / .45) if 0 <= hu < .45 else 0)
    S["flash"] = .55 * max(0, 1 - hu / .09) if 0 <= hu < .09 else 0
    if t >= 2.7 and t >= T["end"] - .4: pass
    return S

# ------------------------------------------------------------ ZORO: Santoryu Oni Giri
def zoro(t, a):
    ch_s = a.side; L, A, bh, bw = ch_s.leg_len, ch_s.arm_len, ch_s.bh, ch_s.bw
    T = {"turn": .95, "crouch": 1.05, "dash": 1.72, "end": 3.5, "split": 2.4}
    hip_y = GROUND - L * .93 * Z; X0 = 190; XF = 745
    S = dict(kind="front", root=(X0, hip_y), tilt=0.0, sq=(1, 1), tg=standing(L, A), over=[], text=[], under=[])
    sw = []   # kiếm: (callback tính vị trí từ ch.last_ends)
    state = {"swords": "front"}
    if t < T["turn"]:
        a.set_face("gian-dong" if t < .55 else "gian-mo")
        S.update(kind="front", root=(X0, hip_y), tilt=0, tg={"arm_l": (-A * .62, A * .5), "arm_r": (A * .62, A * .5), "leg_l": (-L * .15, L * .95), "leg_r": (L * .15, L * .95)})
        state["swords"] = "front"
    elif t < T["dash"]:                                           # vào thế: cúi, ba kiếm ra sau
        u = sm(T["turn"], T["crouch"] + .5, t)
        root = (X0, hip_y + 16 * u); tilt = 14 * u; sq = (1.02, 1 - .08 * u); ch = ch_s
        a0r = ch.anchor("arm_r", root, tilt, sq, Z); a0l = ch.anchor("arm_l", root, tilt, sq, Z)
        S.update(kind="side", root=root, tilt=tilt, sq=sq, tg={"leg_l": (-L * .4 * u, L * (.95 - .18 * u)), "leg_r": (L * .38 * u, L * (.95 - .18 * u)),
            "arm_r": (-A * .85 * u, -A * .2 * u + A * .5 * (1 - u)), "arm_l": (-A * .7 * u, A * .1 * u + A * .6 * (1 - u))})
        S["text"].append(FX.text_pop(W, H, "SANTORYU...", t - T["crouch"], (W // 2, 110), 84, (255, 245, 245), hold=.7))
        state["swords"] = "ready"
    else:
        du = sm(T["dash"], T["dash"] + .17, t); x = lerp(X0, XF, du); root = (x, hip_y + lerp(16, 0, sm(T["dash"] + .17, T["dash"] + .5, t)))
        tilt = 16 if t < T["dash"] + .17 else lerp(16, -2, sm(T["dash"] + .17, T["dash"] + .6, t)); ch = ch_s
        fin = sm(T["dash"] + .17, T["dash"] + .45, t)
        S.update(kind="side", root=root, tilt=tilt, sq=(1, 1), afterimage=t < T["dash"] + .24,
                 tg={"leg_l": (-L * .5 * (1 - fin) - L * .2 * fin, L * .85), "leg_r": (L * .5 * (1 - fin) + L * .3 * fin, L * .85),
                     "arm_r": (A * (1.0 - .2 * fin), -A * (.1 + .25 * fin)), "arm_l": (A * (.85 - 1.5 * fin), -A * .05 + A * .2 * fin)})
        state["swords"] = "slash"
        S["text"].append(FX.text_pop(W, H, "ONI GIRI!!", t - (T["dash"] + .12), (W // 2 - 150, 150), 118, (255, 70, 60), hold=1.5, rot=-5))
        if t < T["dash"] + .25: S["under"].append((FX.speed_lines(W, H, (W / 2, H / 2), 1.0, direction=0, n=40, seed=4), "add"))
    tcen = (TX, GROUND - 115)
    if t < T["split"]: S["targets"] = [(LOG, tcen, 0.0, 1.0, 1.0)]
    else:
        d = t - T["split"]; tg_ = []
        for im_, push, (nx, ny) in slices(LOG, -38, 22):
            off = push * (30 + 160 * d) ; c = (tcen[0] + nx * off, tcen[1] + ny * off + 280 * d * d * (1 if push else 0.2))
            tg_.append((im_, c, push * 30 * d, 1.0, max(0, 1 - max(0, d - .9) / .5)))
        S["targets"] = tg_
    def ov(ch, tt):
        out = []; lay = FX.new(W, H); mouth = None
        e_r, e_l = ch.last_ends["arm_r"], ch.last_ends["arm_l"]
        if a.cur == "front":
            for e, ang, s in ((e_r, -62, 1), (e_l, -118, 1)): draw_sword(lay, (e[0], e[1]), ang, 150)
            mp = (S["root"][0], S["root"][1] - .50 * bh * Z); draw_sword(lay, (mp[0] - 70, mp[1] + 6), 0, 120)
        else:
            mode = state["swords"]; fwd = 1
            if mode == "ready": angs = (200, 205, 190)
            else: angs = (-14, 6, 0)
            draw_sword(lay, (e_r[0], e_r[1]), angs[0], 165); draw_sword(lay, (e_l[0], e_l[1]), angs[1], 165)
            mp = (S["root"][0] + .30 * bw * Z, S["root"][1] - .50 * bh * Z + (10 if S["tilt"] > 8 else 0)); draw_sword(lay, mp, angs[2] if mode != "slash" else 0, 150)
        out.append((lay, "n"))
        if T["dash"] + .08 < tt < T["dash"] + .5:
            u = (tt - (T["dash"] + .08)) / .42
            out.append((FX.slash_line(W, H, (TX - 140, tcen[1] - 120), (TX + 140, tcen[1] + 110), u, thick=18), "add"))
            out.append((FX.slash_line(W, H, (TX - 140, tcen[1] + 90), (TX + 140, tcen[1] - 100), u, thick=18), "add"))
            out.append((FX.slash_arc(W, H, (TX, tcen[1]), 150, 200, 340, u, thick=30), "add"))
        if tt > T["split"] - .02 and tt < T["split"] + .5:
            u = (tt - T["split"]) / .5; out.append((FX.burst(W, H, tcen, 120, max(0, u), color=(255, 255, 255), spikes=9), "add"))
        return out
    S["over"].append(ov)
    hu = t - T["dash"]
    S["cam"] = (1.0 + .18 * sin(pi * min(1, max(0, (t - T["dash"] + .1) / .8))) if T["dash"] - .1 < t < T["dash"] + .7 else 1.0, (W / 2 + 60, GROUND - 120), 0)
    sp = t - T["split"]
    if 0 <= sp < .4: S["cam"] = (1.12, (TX, GROUND - 110), 8 * (1 - sp / .4))
    S["flash"] = .5 * max(0, 1 - (t - (T["dash"] + .1)) / .08) if 0 <= t - (T["dash"] + .1) < .08 else (.6 * max(0, 1 - sp / .1) if 0 <= sp < .1 else 0)
    return S

# ------------------------------------------------------------ SANJI: Diable Jambe
def sanji(t, a):
    ch_s = a.side; L, A, bh, bw = ch_s.leg_len, ch_s.arm_len, ch_s.bh, ch_s.bw
    T = {"turn": .95, "text": 1.1, "ignite": 1.3, "kick": 2.0, "hit": 2.08, "end": 3.4}
    hip_y = GROUND - L * .93 * Z; X0 = 320
    S = dict(kind="front", root=(X0, hip_y), tilt=0.0, sq=(1, 1), tg=standing(L, A), over=[], text=[], under=[])
    fire = 0.0; kick_leg = None; tcen = (TX, GROUND - 90)
    if t < T["turn"]:
        a.set_face("dac-y-dong" if int(t * 3) % 2 == 0 else "dac-y-mo")
        S.update(kind="front", tilt=3, root=(X0, hip_y), tg={"arm_l": (-A * .2, A * .5), "arm_r": (A * .2, A * .5), "leg_l": (-L * .12, L * .95), "leg_r": (L * .12, L * .95)})
    else:
        ch = ch_s; S["kind"] = "side"
        if t < T["kick"]:
            u = sm(T["turn"], T["kick"] - .15, t); fire = sm(T["ignite"], T["ignite"] + .4, t)
            root = (X0, hip_y); tilt = -3 - 7 * u; sq = (1, 1 - .02 * u)
            S.update(root=root, tilt=tilt, sq=sq, tg={"leg_l": (-L * .06, L * .97), "leg_r": (-L * (.15 + .3 * u), L * (.95 - .5 * u)), "arm_l": (-A * .15, A * .45), "arm_r": (A * .1, A * .45)})
            S["text"].append(FX.text_pop(W, H, "DIABLE JAMBE!", t - T["text"], (W // 2, 120), 88, (255, 120, 40), hold=1.4))
            S["limb_color"] = {"leg_r": (255, int(150 - 90 * fire), int(60 - 40 * fire), 255)}
        else:
            fire = 1.0 - sm(T["end"] - .8, T["end"] - .3, t)
            ku = sm(T["kick"], T["hit"], t); relax = sm(T["hit"] + .35, T["end"] - .5, t)
            root = (X0 + 24 * ku, hip_y); tilt = lerp(-10, -20, ku) if t < T["hit"] + .35 else lerp(-20, 0, relax); sq = (1, 1)
            a0 = ch.anchor("leg_r", root, tilt, sq, Z); hitp = (TX - 44, tcen[1] - 6)
            rest = (a0[0] + L * Z * .05, a0[1] + L * Z * .95)
            if t < T["hit"] + .35: lp = (lerp(a0[0] - L * Z * .45, hitp[0], ku), lerp(a0[1] + L * Z * .45, hitp[1], ku))
            else: lp = (lerp(hitp[0], rest[0], relax), lerp(hitp[1], rest[1], relax))
            S.update(root=root, tilt=tilt, sq=sq, tg={"leg_l": (-L * .1, L * .97), "leg_r": ((lp[0] - a0[0]) / Z, (lp[1] - a0[1]) / Z), "arm_l": (-A * .3, A * .35), "arm_r": (-A * .45, A * .1)},
                     snap={"leg_r": lp} if t < T["hit"] + .02 else None)
            S["limb_color"] = {"leg_r": (255, int(150 - 90 * fire), int(60 - 40 * fire), 255)}
            S["text"].append(FX.text_pop(W, H, "DIABLE JAMBE!", t - T["text"], (W // 2, 120), 88, (255, 120, 40), hold=.9))
            S["text"].append(FX.text_pop(W, H, "BOOM!!", t - T["hit"], (W // 2, 215), 120, (255, 220, 60), hold=1.1, rot=5))
        S["limb_w"] = {"leg_r": 1.0 + .5 * fire}
    p, rot, al = hit_phys(t, T["hit"] + .15, tcen, v=(760, -340), spin=500)
    S["targets"] = [(CRATE, p, rot, 1.0, al)]
    hu = t - T["hit"]
    def ov(ch, tt):
        out = []
        f = fire
        if f > 0 and a.cur == "side":
            pts = ch.last_curves.get("leg_r")
            if pts is not None: out.append((FX.flames(W, H, [pts[i] for i in range(0, len(pts), 2)], tt, size=34, n_per=3, power=f), "add"))
        mp = (S["root"][0] + .30 * bw * Z, S["root"][1] - .62 * bh * Z) if a.cur == "side" else (S["root"][0] + 14, S["root"][1] - .62 * bh * Z)
        out.append((FX.smoke(W, H, (mp[0] + 24, mp[1] + 6), tt), "n"))
        if 0 <= hu < .6:
            u = hu / .6; out.append((FX.burst(W, H, (TX - 20, tcen[1]), 170, u, color=(255, 150, 40)), "add")); out.append((FX.ring(W, H, (TX - 20, tcen[1] + 40), 280, u, color=(255, 170, 70)), "add"))
            out.append((FX.flames(W, H, [(TX - 20 + 40 * math.cos(k), tcen[1] + 30 * math.sin(k)) for k in np.linspace(0, 6.28, 14)], tt, size=60, n_per=2, power=1 - u), "add"))
        return out
    S["over"].append(ov)
    S["cam"] = (1.0 + .25 * sin(pi * min(1, max(0, hu / .6))) if 0 <= hu < .6 else 1.0, (lerp(W / 2, TX, .5), GROUND - 120), 8 * max(0, 1 - hu / .45) if 0 <= hu < .45 else 0)
    S["flash"] = .5 * max(0, 1 - hu / .09) if 0 <= hu < .09 else 0
    return S


def with_outro(fn, tmain, xend, face_fn, arms_fn):
    """Sau chiêu: quay chính diện, zoom vào mặt, biểu cảm chiến thắng."""
    def f(t, a):
        if t < tmain: return fn(t, a)
        ch = a.front; L, A = ch.leg_len, ch.arm_len; u = t - tmain; hip_y = GROUND - L * .93 * Z
        a.set_face(face_fn(u))
        S = dict(kind="front", root=(xend, hip_y - 5 * abs(sin(u * 6))), tilt=2 * sin(u * 5), sq=(1 + .03 * sin(u * 9), 1 - .03 * sin(u * 9)),
                 tg=arms_fn(u, A, L), over=[], text=[], under=[], targets=[])
        S["cam"] = (1.0 + .4 * sm(0, .4, u), (xend, hip_y - 90), 0)
        return S
    return f


def _luffy_arms(u, A, L): return {"arm_l": (-A * .75, -A * .5 + 8 * sin(u * 12)), "arm_r": (A * .75, -A * .5 - 8 * sin(u * 12)), "leg_l": (-L * .12, L * .95), "leg_r": (L * .12, L * .95)}
def _cross_arms(u, A, L): return {"arm_l": (A * .35, A * .45), "arm_r": (-A * .35, A * .5), "leg_l": (-L * .12, L * .95), "leg_r": (L * .12, L * .95)}
def _pocket_arms(u, A, L): return {"arm_l": (-A * .22, A * .5), "arm_r": (A * .22, A * .5), "leg_l": (-L * .12, L * .95), "leg_r": (L * .12, L * .95)}
SHOTS = {"luffy": (with_outro(luffy, 3.1, 290, lambda u: "vui-mo" if int(u * 9) % 2 == 0 else "vui-dong", _luffy_arms), 4.3),
         "zoro": (with_outro(zoro, 3.5, 745, lambda u: "dac-y-dong", _cross_arms), 4.6),
         "sanji": (with_outro(sanji, 3.4, 344, lambda u: "dac-y-mo" if u < .45 else "dac-y-dong", _pocket_arms), 4.5)}
if __name__ == "__main__":
    for n in (SHOTS if who == "all" else [who]):
        fn, dur = SHOTS[n]; render_shot(Actor(n), fn, dur, n)
