"""Cảnh thử quán cà phê (dọc 540x960): đi vào -> ngồi sau bàn -> cầm ly uống -> đứng dậy -> đi ra cửa.
Bối cảnh FLUX theo LỚP: nền -> ghế -> thân+chân nhân vật -> BÀN -> tay + ly (tay đặt lên bàn nên nằm trước bàn).
python tools/rig2/canh-quan.py [thư-mục-ra] [giây-chụp ...]"""
import importlib.util, math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from cat_don import key
sp = importlib.util.spec_from_file_location("dcs", Path(__file__).parent / "day-cao-su.py"); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
W, H, H0 = 540, 960, 250
args = sys.argv[1:]
isnum = lambda a: a.replace(".", "").isdigit()
out = Path(args[0] if args and not isnum(args[0]) else "output/rig2/canh-quan"); out.mkdir(parents=True, exist_ok=True)
snaps = [float(a) for a in args if isnum(a)]
C = ROOT / "episodes/canh-quan"


def cover(im, w, h):
    k = max(w / im.width, h / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h))


BG = cover(Image.open(C / "canh-nen-s1.png").convert("RGBA"), W, H)


def sprite(f, height, wscale=1.0):
    im = key(C / f); k = height / im.height
    return im.resize((max(1, round(im.width * k * wscale)), height), Image.LANCZOS)


TABLE = sprite("canh-ban-s2.png", 200, 1.55); CHAIR = sprite("canh-ghe-s1.png", 300); CUP = sprite("canh-ly-s2.png", 62)


def body(p, mirror=False):
    im = Image.open(ROOT / p).convert("RGBA"); im = im.resize((round(im.width * H0 / im.height), H0), Image.LANCZOS)
    return ImageOps.mirror(im) if mirror else im


def mk(img, kind):
    ch = M.Char(img); ch.leg_k, ch.leg_c, ch.leg_stiff, ch.arm_stiff = 700.0, 42.0, 0.35, 0.4
    if kind == "side":
        bw, bh = ch.bw, ch.bh
        ch.anch = {"arm_l": (bw * .5, bh * .60), "arm_r": (bw * .5, bh * .60), "leg_l": (bw * .45, bh * .97), "leg_r": (bw * .55, bh * .97)}
        ch.behind = {"arm_l"}
    return ch


CH = {"side": mk(body("episodes/rig-coffin-goc/nghieng.png"), "side"), "front": mk(body("episodes/rig-coffin/than.png"), "front"),
      "back": mk(body("episodes/rig-coffin-goc/sau.png"), "back")}
FACE = {n: body(f"episodes/rig-coffin-mat/final/{n}.png") for n in ("chan-dong", "chan-mo", "vui-dong", "vui-mo", "dac-y-dong", "dac-y-mo", "so-dong", "soc-mo")}
BASE_FRONT = CH["front"].body


def face_at(t):
    if t < 5.6: return "chan-dong"
    if t < 6.6: return "nghi" if False else "chan-dong"
    if t < 8.0: return "chan-dong"
    if t < 8.9: return "vui-dong"
    if t < 9.7: return "vui-mo" if int(t * 7) % 2 == 0 else "vui-dong"
    return "dac-y-dong"


L, A, BH = CH["front"].leg_len, CH["front"].arm_len, CH["front"].bh


def zf(y): return 0.62 + (y - 680) / 220 * 0.38      # độ lớn theo phối cảnh (chân đứng ở y)


def gait(ph):
    ph %= 1.0
    if ph < .5: return .5 - ph / .5, 0.0
    u = (ph - .5) / .5; e = u * u * (3 - 2 * u); return -.5 + e, math.sin(math.pi * u)


def sm(a, b, t):
    u = min(max((t - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)


def lerp(a, b, u): return a + (b - a) * u


TABLE_X, TABLE_FLOOR = 280, 868
CHAIR_X, CHAIR_FLOOR = 280, 842
SEAT_HIP = (CHAIR_X, 716)
CUP_REST = (TABLE_X + 38, TABLE_FLOOR - 200 + 14)           # mặt bàn
DOOR = (462, 680)
EV = dict(walk_in=(0, 4.2), turn=(4.2, 4.6), sit=(4.6, 5.6), reach=(5.6, 6.6), drink=(6.6, 8.8), rest=(8.8, 9.6),
          stand=(9.6, 10.4), out=(10.4, 14.0), end=14.6)
state = {"cur": None}


def use(kind):
    if state["cur"] != kind: CH[kind].sp = {}; state["cur"] = kind
    return CH[kind]


def walk_tg(cyc, d=1, front=False, back=False):
    fl, ll = gait(cyc); fr, lr = gait(cyc + .5)
    if front or back:
        ls = L * .28; sgn = 1 if front else -1
        return {"leg_l": (-L * .12, L * .93 + sgn * fl * ls - ll * L * .26), "leg_r": (L * .12, L * .93 + sgn * fr * ls - lr * L * .26),
                "arm_l": (-A * .45, A * .8 + sgn * fr * A * .2), "arm_r": (A * .45, A * .8 + sgn * fl * A * .2)}, {}
    ls = L * .6
    return {"leg_l": (fl * ls * d, L * .93 - ll * L * .22), "leg_r": (fr * ls * d, L * .93 - lr * L * .22),
            "arm_l": (fr * A * .55 * d, A * .85), "arm_r": (fl * A * .55 * d, A * .85)}, {"leg_l": -d, "leg_r": -d, "arm_l": d, "arm_r": d}


def pose(t):
    P = dict(kind="front", root=(0, 0), tilt=0.0, sq=(1, 1), tg={}, bend={}, zoom=1.0, cup=None, hand=None, sitting=False)
    if t < EV["turn"][0]:                                           # đi vào (thân nghiêng)
        u = t / EV["walk_in"][1]; x = lerp(-90, 250, u); fy = 830; z = zf(fy)
        cyc = (x + 90) / (2 * L * .6 * z)
        tg, bend = walk_tg(cyc, 1); bob = abs(math.sin(cyc * 2 * math.pi)) * 6 * z
        P.update(kind="side", root=(x, fy - L * .93 * z - bob), tilt=3, tg=tg, bend=bend, zoom=z)
    elif t < EV["sit"][0]:                                          # quay mặt ra trước, dừng chân
        u = sm(*EV["turn"], t); z = zf(830)
        P.update(kind="front", root=(CHAIR_X - 30 + 30 * u, 830 - L * .93 * z), zoom=z,
                 sq=(1 + .05 * math.sin(u * math.pi), 1 - .06 * math.sin(u * math.pi)),
                 tg={"leg_l": (-L * .12, L * .95), "leg_r": (L * .12, L * .95), "arm_l": (-A * .5, A * .85), "arm_r": (A * .5, A * .85)})
    elif t < EV["stand"][0]:                                        # ngồi, cầm ly, uống
        z = zf(830); hip_stand = 830 - L * .93 * z; u = sm(*EV["sit"], t)
        hipy = lerp(hip_stand, SEAT_HIP[1], u)
        legs = {"leg_l": (-L * .12 * (1 - u) - L * .1 * u, lerp(L * .95, L * .62, u)), "leg_r": (L * .12 * (1 - u) + L * .1 * u, lerp(L * .95, L * .62, u))}
        root = (CHAIR_X, hipy); sq = (1, 1 - .03 * u); tilt = 0.0
        anc0 = CH["front"].anchor("arm_r", root, 0.0, sq, z)
        mouth = (CHAIR_X + 10, hipy - .70 * BH * z)
        cup_rest = (CUP_REST[0], CUP_REST[1] - 4)
        free = (anc0[0] + A * z * .5, anc0[1] + A * z * .8)
        if t < EV["reach"][0]: hp = free
        elif t < EV["drink"][0]:
            u2 = sm(*EV["reach"], t); hp = tuple(lerp(a, b, u2) for a, b in zip(free, cup_rest))
        elif t < EV["rest"][0]:
            up = sm(6.8, 7.7, t) - sm(8.0, 8.8, t); hp = tuple(lerp(a, b, up) for a, b in zip(cup_rest, mouth)); tilt = -3 * up
        else:
            hp = cup_rest
        anc = CH["front"].anchor("arm_r", root, tilt, sq, z)
        P.update(kind="front", root=root, tilt=tilt, sq=sq, zoom=z, sitting=True, hand=hp)
        P["tg"] = dict(legs, arm_l=(-A * .25, A * .62), arm_r=((hp[0] - anc[0]) / z, (hp[1] - anc[1]) / z))
        P["cup"] = hp if EV["reach"][1] - .3 <= t < EV["rest"][0] - .05 else cup_rest
    elif t < EV["out"][0]:                                          # đứng dậy
        u = sm(*EV["stand"], t); z = zf(830); hip_stand = 830 - L * .93 * z
        P.update(kind="front", root=(CHAIR_X, lerp(SEAT_HIP[1], hip_stand, u)), zoom=z, sitting=u < .6, cup=CUP_REST,
                 sq=(1, 1 - .03 * (1 - u)),
                 tg={"leg_l": (-L * .1 - L * .02 * u, lerp(L * .62, L * .95, u)), "leg_r": (L * .1 + L * .02 * u, lerp(L * .62, L * .95, u)),
                     "arm_l": (-A * .3, A * (.62 + .2 * u)), "arm_r": (A * .4, A * .85)})
    else:                                                           # đi ra cửa (thân từ sau, nhỏ dần)
        a, b = EV["out"]; e = min((t - a) / (b - a), 1.0)
        x = lerp(CHAIR_X, DOOR[0], e); fy = lerp(830, DOOR[1] + 4, e); z = zf(fy)
        cyc = (t - a) * .9
        tg, bend = walk_tg(cyc, back=True); bob = abs(math.sin(cyc * 2 * math.pi)) * 5 * z
        P.update(kind="back", root=(x, fy - L * .93 * z - bob), tilt=-3 * math.sin(cyc * math.pi), tg=tg, bend=bend, zoom=z, cup=CUP_REST)
    return P


def shadow(x, y, w, h=22):
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.ellipse([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=(0, 0, 0, 120)); return sh.filter(ImageFilter.GaussianBlur(6))


rnd = random.Random(7); DUST = [[rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(.5, 1.6), rnd.uniform(6, 20)] for _ in range(50)]
_VIG = []


def vignette():
    if not _VIG:
        yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H * .5) / (H * .62)) ** 2)
        _VIG.append(Image.fromarray((np.clip((d - .55) * .9, 0, .62) * 255).astype(np.uint8), "L"))
    return _VIG[0]


def tint(im, rgb=(255, 238, 214)):
    arr = np.asarray(im).astype(np.float32); arr[..., :3] *= np.array(rgb, np.float32) / 255 * .97
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def frame(t):
    P = pose(t); ch = use(P["kind"]); z = P["zoom"]
    if P["kind"] == "front": ch.body = FACE[face_at(t)]
    im = BG.copy()
    if P["sitting"]: im.alpha_composite(shadow(TABLE_X, TABLE_FLOOR - 4, 260))
    else: im.alpha_composite(shadow(P["root"][0], P["root"][1] + L * .93 * z, 150 * z))
    im.alpha_composite(CHAIR, (CHAIR_X - CHAIR.width // 2, CHAIR_FLOOR - CHAIR.height))             # ghế: sau nhân vật
    a_ = (P["root"], P["tilt"], P["sq"], P["tg"], P["bend"], t)
    im.alpha_composite(tint(ch.render((W, H), *a_, zoom=z, wob=.3, part="body")))
    door_glow = t > 12.6
    if not door_glow:
        im.alpha_composite(tint(TABLE), (TABLE_X - TABLE.width // 2, TABLE_FLOOR - TABLE.height))      # bàn: trước thân
    im.alpha_composite(shadow(TABLE_X, TABLE_FLOOR - 2, 260)) if False else None
    im.alpha_composite(tint(ch.render((W, H), *a_, zoom=z, wob=.3, part="arms", advance=False)))      # tay: trước bàn
    cp = P["cup"]
    if cp is not None and EV["walk_in"][1] < t < EV["out"][0] + 1.5 and not door_glow:
        pos = (int(cp[0] - CUP.width // 2), int(cp[1] - CUP.height + 14))
        im.alpha_composite(tint(CUP), pos)
        if cp == CUP_REST or cp[1] > CUP_REST[1] - 8:
            d = ImageDraw.Draw(im, "RGBA")
            for i in range(3):                                                                      # hơi nóng
                x0 = cp[0] - 10 + i * 10
                d.line([(x0 + 5 * math.sin(t * 3 + i + k * .6), pos[1] - k * 9) for k in range(7)], fill=(255, 255, 255, 90), width=3)
    if door_glow:
        a = min(1, (t - 12.6) / 1.2); gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).rectangle([DOOR[0] - 38, DOOR[1] - 205, DOOR[0] + 42, DOOR[1] + 2], fill=(255, 245, 210, int(190 * a)))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(11)))
        im.alpha_composite(tint(ch.render((W, H), *a_, zoom=z, wob=.3, part="body", advance=False)))
        im.alpha_composite(tint(ch.render((W, H), *a_, zoom=z, wob=.3, part="arms", advance=False)))
    d = ImageDraw.Draw(im, "RGBA")
    for x, y, r, v in DUST:                                                                          # bụi bay
        yy = (y - v * t * .5) % H; xx = x + 6 * math.sin(t + x)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 236, 190, 120))
    im = Image.composite(Image.new("RGBA", (W, H), (10, 6, 4, 255)), im, vignette())                 # viền tối
    if t > EV["out"][1] - .2:
        f = min(1, (t - (EV["out"][1] - .2)) / 1.0); im = Image.blend(im, Image.new("RGBA", (W, H), (255, 244, 220, 255)), f * f)
    return im.convert("RGB")


if __name__ == "__main__":
    FPS = 24; frames = []; snap_set = {round(s * FPS) for s in snaps}; saved = []
    for i in range(int(EV["end"] * FPS)):
        t = i / FPS; im = frame(t)
        if i % 2 == 0: frames.append(im.resize((270, 480), Image.LANCZOS))
        if i in snap_set: im.save(out / f"khung-{t:05.2f}.png"); saved.append(t)
    frames[0].save(out / "canh-quan.gif", save_all=True, append_images=frames[1:], duration=84, loop=0); print("xong", saved)
