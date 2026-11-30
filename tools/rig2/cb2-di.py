"""Cao bồi: đi ngang (thân nghiêng), đi vào xa (thân từ sau) và gag RÚT SÚNG (sợ súng của chính mình, nón bay).
python tools/rig2/cb2-di.py [giây-chụp-gag ...]  -> output/rig2/cb2/di-ngang.gif, di-xa.gif, rut-sung.gif + bảng"""
import importlib.util, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from scipy import ndimage as ndi
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools")); from cat_don import key
def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, ROOT / "tools/rig2" / f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
M = _load("dcs", "day-cao-su.py"); GH = _load("gh", "cb2-ghep.py"); FX = _load("fx", "fx.py"); M.INK = (22, 20, 22, 255)
W, H = 960, 540; GROUND = 470; Z = 1.2; HAT_SCALE = 1.4; TOT = 300
G = ROOT / "episodes/cb2/goc"; OUT = ROOT / "output/rig2/cb2"; OUT.mkdir(parents=True, exist_ok=True)
sin, cos, pi = math.sin, math.cos, math.pi
def sm(a, b, t): u = min(max((t - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u
snaps = [float(a) for a in sys.argv[1:]]

def clean_goc(path, side):
    im = key(path); a = np.asarray(im).copy(); h, w = a.shape[:2]
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    skin = (r > 205) & (g > 150) & (b > 105) & (r - b > 40) & (r - g > 15); yy, xx = np.mgrid[0:h, 0:w]
    if side: kill = ndi.binary_dilation(skin & (yy > h * .66), iterations=8) & (yy > h * .64)
    else: kill = (ndi.binary_dilation(skin & (yy > h * .64) & ((xx < w * .22) | (xx > w * .78)), iterations=9) & ((xx < w * .22) | (xx > w * .78)) & (yy > h * .62)) | ((yy > h * .64) & ((xx < w * .185) | (xx > w * .815)))
    a[..., 3] = np.where(kill, 0, a[..., 3]); out = Image.fromarray(a); m = np.asarray(out.split()[3]); lab, n = ndi.label(m > 10)
    if n > 1: sizes = ndi.sum(m > 10, lab, range(1, n + 1)); keep = lab == (1 + int(np.argmax(sizes))); a[..., 3] = np.where(keep, a[..., 3], 0); out = Image.fromarray(a)
    return out.crop(out.getbbox())
BODY = {"side": clean_goc(G / "cbg-nghieng-s1.png", True), "back": clean_goc(G / "cbg-sau-s2.png", False)}
HAT = {"side": key(G / "cbg-non-nghieng-s1.png"), "back": key(G / "cbg-non-sau-s1.png")}
GUN = key(G / "cbg-sung-s1.png")

def comp(view, rot=0.0, hat=True, flip=False):
    body, hat_im = BODY[view], HAT[view]; bx0, bx1, hy = GH.head_box(body); hw = bx1 - bx0
    k = hw * HAT_SCALE / hat_im.width * (1.0 if view == "back" else 1.25); hs = hat_im.resize((int(hat_im.width * k), int(hat_im.height * k)), Image.LANCZOS)
    pad = int(hs.height * .75); CW = max(body.width, hs.width) + 60; CH = body.height + pad
    can = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); ox = (CW - body.width) // 2; can.alpha_composite(body, (ox, pad))
    if hat:
        h2 = hs.rotate(-rot, expand=True, resample=Image.BICUBIC, center=(hs.width / 2, hs.height * .8)) if rot else hs
        cx = ox + (bx0 + bx1) / 2 + (hw * .08 if view == "side" else 0); by = pad + body.height * .27
        can.alpha_composite(h2, (int(cx - h2.width / 2), int(by - h2.height * .66)))
    return ImageOps.mirror(can) if flip else can
_sc = {}
def img(view, rot=0.0, hat=True, flip=False):
    k = (view, round(rot), hat, flip)
    if k not in _sc:
        if view not in _sc: _sc[view] = TOT / comp(view).height
        c = comp(view, round(rot), hat, flip); _sc[k] = c.resize((max(1, round(c.width * _sc[view])), max(1, round(c.height * _sc[view]))), Image.LANCZOS)
    return _sc[k]
def make_char(view, flip=False):
    ch = M.Char(img(view, 0, True, flip), line_w=9); ch.hand_dot, ch.boot = 1.5, 1.25; ch.leg_len, ch.arm_len = ch.bh * .36, ch.bh * .30
    ch.leg_k, ch.leg_c, ch.leg_stiff, ch.arm_stiff = 650.0, 40.0, .35, .45
    ch.fit_anchors(.82 if view == "side" else .80, side=(view == "side"))
    if view == "side": ch.behind = {"arm_l"}; ch.shoe_dir = {"leg_l": -1 if flip else 1, "leg_r": -1 if flip else 1}
    return ch
CHS = {("side", False): make_char("side"), ("side", True): make_char("side", True), ("back", False): make_char("back")}
def gait(ph):
    ph %= 1.0
    if ph < .5: return .5 - ph / .5, 0.0
    u = (ph - .5) / .5; e = u * u * (3 - 2 * u); return -.5 + e, sin(pi * u)
def bg(horizon=330, ground=GROUND):
    im = Image.new("RGBA", (W, H), (222, 160, 104, 255)); d = ImageDraw.Draw(im); d.ellipse([720, 70, 850, 200], fill=(255, 230, 160, 255))
    d.polygon([(0, horizon), (140, horizon - 60), (260, horizon), (420, horizon - 40), (640, horizon), (800, horizon - 70), (960, horizon)], fill=(176, 112, 74, 255))
    d.rectangle([0, horizon, W, H], fill=(190, 130, 84, 255)); d.line([0, horizon, W, horizon], fill=(140, 90, 58, 255), width=3); return im
def run(name, n, fn, warm=24):
    frames = []; snapset = {round(s * 24) for s in snaps if name == "rut-sung"}
    for i in range(warm + n):
        f = i - warm; t = max(f, 0) / 24; im = fn(t)
        if f >= 0:
            frames.append(im)
            if f in snapset: im.save(OUT / f"khung-{name}-{t:05.2f}.png")
    g = [f.convert("RGB").resize((480, 270), Image.LANCZOS) for f in frames]; g[0].save(OUT / f"{name}.gif", save_all=True, append_images=g[1:], duration=42, loop=0); print(name, flush=True)
    return frames

def hat_scaled(view):
    bx0, bx1, _ = GH.head_box(BODY[view]); k = (bx1 - bx0) * HAT_SCALE / HAT[view].width * (1.0 if view == "back" else 1.25) * _sc[view] * Z
    return HAT[view].resize((max(1, int(HAT[view].width * k)), max(1, int(HAT[view].height * k))), Image.LANCZOS)
# ---- đi ngang
def di_ngang(t, d=1):
    ch = CHS[("side", d < 0)]; L, A = ch.leg_len, ch.arm_len; ls = L * .55; cyc = t * 1.0; fl, ll = gait(cyc); fr, lr = gait(cyc + .5)
    x = lerp(150, 810, t / 3.2) if d > 0 else lerp(810, 150, t / 3.2); bob = abs(sin(cyc * 2 * pi)) * 6
    ch.body = img("side", 2 * sin(cyc * 2 * pi), True, d < 0)
    tg = {"leg_l": (fl * ls * d, L * .93 - ll * L * .22), "leg_r": (fr * ls * d, L * .93 - lr * L * .22), "arm_l": (fr * A * .55 * d, A * .85), "arm_r": (fl * A * .55 * d, A * .85)}
    im = bg(); sh = Image.new("RGBA", (W, H), (0, 0, 0, 70)); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([x - 70, GROUND - 8, x + 70, GROUND + 8], fill=(0, 0, 0, 80)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    im.alpha_composite(ch.render((W, H), (x, GROUND - L * .93 * Z - bob), 3 * d, (1, 1), tg, {"leg_l": -d, "leg_r": -d, "arm_l": d, "arm_r": d}, t, wob=.25, zoom=Z)); return im
# ---- đi vào xa (thân từ sau)
def di_xa(t):
    ch = CHS[("back", False)]; L, A = ch.leg_len, ch.arm_len; u = t / 3.6; z = lerp(1.25, .42, u ** 1.1); cyc = t * 1.1; fl, ll = gait(cyc); fr, lr = gait(cyc + .5)
    gy = lerp(500, 345, u ** 1.1); ls = L * .28; bob = abs(sin(cyc * 2 * pi)) * 6 * z
    ch.body = img("back", 2 * sin(cyc * pi), True)
    tg = {"leg_l": (-L * .12, L * .93 - fl * ls - ll * L * .26), "leg_r": (L * .12, L * .93 - fr * ls - lr * L * .26), "arm_l": (-A * .45, A * .8 - fr * A * .2), "arm_r": (A * .45, A * .8 - fl * A * .2)}
    im = bg(); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([W / 2 - 70 * z, gy - 8, W / 2 + 70 * z, gy + 8], fill=(0, 0, 0, 80)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    im.alpha_composite(ch.render((W, H), (W / 2 + 14 * sin(cyc * pi) * z, gy - L * .93 * z - bob), -2 * sin(cyc * pi), (1, 1), tg, {}, t, wob=.25, zoom=z)); return im

# ---- gag rút súng
EV = dict(ready=.6, reach=1.0, draw=1.7, aim=2.0, fire=3.0, end=5.2)
def rut_sung(t):
    ch = CHS[("side", False)]; L, A = ch.leg_len, ch.arm_len; x0 = 330; hipy = GROUND - L * .93 * Z; im = bg(); S = {"hat_rot": 0.0, "hat": True}
    shake = (2.2 * sin(t * 70) * (EV["draw"] < t < EV["fire"])) ; tilt = 0.0; root = [x0 + shake, hipy]
    holster = ch.anchor("arm_r", (x0, hipy), 0, (1, 1), Z); gun_pos = None; gun_rot = 0.0
    hp = None
    if t < EV["reach"]: tg = {"arm_r": (A * .15, A * .9), "arm_l": (-A * .1, A * .9)}
    elif t < EV["draw"]:
        u = sm(EV["reach"], EV["draw"], t); hp = (lerp(holster[0] + A * Z * .15, holster[0] + A * Z * .75, u), lerp(holster[1] + A * Z * .55, holster[1] + A * Z * .05, u)); gun_rot = lerp(70, 0, u)
    else:
        hp = (holster[0] + A * Z * .78 + (3 * sin(t * 60) if t < EV["fire"] else 0), holster[1] + A * Z * (.02 + .03 * sin(t * 50)) * (t < EV["fire"])); gun_rot = -2 + 4 * sin(t * 45) * (t < EV["fire"])
    fired = t >= EV["fire"]; fu = t - EV["fire"]
    if fired:
        rec = max(0.0, 1 - fu / .5); root[0] -= 55 * rec ** 2; tilt = -14 * rec; hp = (hp[0] - 40 * rec, hp[1] - 24 * rec); gun_rot = -2 - 38 * rec
    tg = {"arm_l": (-A * .35, -A * .3 if t > EV["draw"] else A * .8), "arm_r": ((hp[0] - holster[0]) / Z, (hp[1] - holster[1]) / Z) if hp else {"arm_r": (A * .15, A * .9)}["arm_r"], "leg_l": (-L * .2, L * .93), "leg_r": (L * .22, L * .93)}
    if t > EV["draw"] - .3: tg["leg_l"] = (-L * .34 + (L * .1 if fired else 0), L * .92); tg["leg_r"] = (L * .3, L * .92)
    hat_on = not (fired and fu > .08); hrot = 3 * sin(t * 8) + (6 * sin(t * 66) if EV["draw"] < t < EV["fire"] else 0)
    ch.body = img("side", hrot, hat_on)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([root[0] - 80, GROUND - 8, root[0] + 80, GROUND + 8], fill=(0, 0, 0, 80)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    im.alpha_composite(ch.render((W, H), tuple(root), tilt, (1, 1), tg, {"leg_l": -1, "leg_r": -1, "arm_l": 1, "arm_r": 1}, t, wob=.25, zoom=Z))
    he = ch.last_ends["arm_r"]
    if t >= EV["reach"] + .3 and hp is not None:                     # khẩu súng trong tay (cuối dây tay)
        g = GUN.resize((int(GUN.width * .26), int(GUN.height * .26)), Image.LANCZOS).rotate(gun_rot, expand=True, resample=Image.BICUBIC, center=(30, GUN.height * .26 * .65))
        lay = FX.new(W, H); lay.alpha_composite(g, (int(he[0] - 28), int(he[1] - g.height * .55))); im.alpha_composite(lay)
        muzzle = (he[0] - 28 + GUN.width * .26 * .95, he[1] - g.height * .55 + g.height * .30)
    if t < EV["draw"] and t > EV["reach"]: pass
    if fired:
        if fu < .22: im = FX.add(im, FX.burst(W, H, muzzle, 90, fu / .22, color=(255, 210, 90), spikes=9)) or im
        if fu < .45: im = FX.add(im, FX.ring(W, H, (muzzle[0] + 20, muzzle[1]), 140, fu / .45)) or im
        d = fu - .08                                                   # nón bay vòng cung rồi rơi
        if d > 0:
            hp0 = (root[0] + 5, root[1] - TOT * Z * .72); hpos = (hp0[0] - 150 * d, hp0[1] - 300 * d + 760 * d * d); hs = img("side", 0, True).copy()
            hh = hat_scaled("side")
            hh = hh.rotate(-540 * d, expand=True, resample=Image.BICUBIC); lay = FX.new(W, H)
            if hpos[1] < GROUND + 10: lay.alpha_composite(hh, (int(hpos[0] - hh.width / 2), int(hpos[1] - hh.height / 2))); im.alpha_composite(lay)
        for lay in (FX.text_pop(W, H, "ĐOÀNG!!", fu, (W // 2 + 60, 140), 130, (255, 90, 50), hold=1.4, rot=-5),): im = Image.alpha_composite(im, lay)
    if EV["ready"] < t < EV["fire"]: im = Image.alpha_composite(im, FX.text_pop(W, H, "RÚT SÚNG...", t - EV["ready"], (W // 2 - 120, 120), 84, (255, 245, 245), hold=1.9, rot=-3))
    if fired:
        im = FX.camera(im.convert("RGB"), 1.0 + .12 * max(0, 1 - fu / .5), (root[0], 300), 8 * max(0, 1 - fu / .4), t).convert("RGBA")
    return im

if __name__ == "__main__":
    import os
    only = os.environ.get("ONLY")
    if not only or only == "di-ngang": run("di-ngang", int(3.2 * 24), lambda t: di_ngang(t, 1))
    if not only or only == "di-xa": run("di-xa", int(3.6 * 24), di_xa)
    if not only or only == "rut-sung": run("rut-sung", int(EV["end"] * 24), rut_sung)
