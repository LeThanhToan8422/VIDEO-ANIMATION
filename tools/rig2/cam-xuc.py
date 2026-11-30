"""Biểu cảm + diễn xuất cơ thể: mỗi cảm xúc có MẶT (ảnh FLUX ghép bằng doi-mat.py, ngậm/mở theo lời nói) và DÁNG BỘ (thân nhún/nghiêng, tay chân dây).
python tools/rig2/cam-xuc.py [ra]  -> output/rig2/cam-xuc/cam-xuc.gif + bang.png"""
import importlib.util, math, sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent.parent
sp = importlib.util.spec_from_file_location("dcs", Path(__file__).parent / "day-cao-su.py"); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
W, H, H0 = 960, 540, 250; GROUND = 470
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/rig2/cam-xuc"); out.mkdir(parents=True, exist_ok=True)
EMOS = ["vui", "buon", "gian", "so", "soc", "nghi-ngo", "dac-y", "chan"]
FIN = ROOT / "episodes/rig-coffin-mat/final"

def load(p):
    im = Image.open(p).convert("RGBA"); return im.resize((round(im.width * H0 / im.height), H0), Image.LANCZOS)
bodies = {(e, m): load(FIN / f"{e}-{m}.png") for e in EMOS for m in ("dong", "mo") if (FIN / f"{e}-{m}.png").exists()}
base = load(ROOT / "episodes/rig-coffin/than.png")
sin, pi = math.sin, math.pi

def act(e, t, A, L):
    """Trả dict dáng bộ cho cảm xúc e tại giây cục bộ t (0..3)."""
    r = dict(x=0.0, y=0.0, tilt=0.0, sq=(1.0, 1.0), tg={}, bend={})
    if e == "vui":
        hop = abs(sin(t * 2 * pi * 1.3)) * 30; r.update(y=-hop, tilt=5 * sin(t * 2 * pi * 1.3), sq=(1 + .03 * (hop < 4), 1 - .04 * (hop < 4)))
        r["tg"] = {"arm_l": (-A * .75, -A * .45 + 10 * sin(t * 12)), "arm_r": (A * .75, -A * .45 - 10 * sin(t * 12)), "leg_l": (-L * .1, L * .93 - hop * .3), "leg_r": (L * .1, L * .93 - hop * .3)}
    elif e == "buon":
        r.update(y=5, tilt=6 + 1.5 * sin(t * 3), sq=(1.02, .95)); r["tg"] = {"arm_l": (-A * .15, A * .98), "arm_r": (A * .15, A * .98), "leg_l": (-L * .05, L * .95), "leg_r": (L * .05, L * .95)}
    elif e == "gian":
        r.update(x=4 * sin(t * 2 * pi * 9), tilt=2 * sin(t * 2 * pi * 7), sq=(1 + .03 * sin(t * 2 * pi * 6), 1 - .02 * sin(t * 2 * pi * 6)))
        s = 7 * sin(t * 2 * pi * 8); r["tg"] = {"arm_l": (-A * .6, -A * .4 + s), "arm_r": (A * .6, -A * .4 - s), "leg_l": (-L * .15, L * .93 - max(0, sin(t * 10)) * 14), "leg_r": (L * .15, L * .93 - max(0, -sin(t * 10)) * 14)}
    elif e == "so":
        r.update(x=2.5 * sin(t * 2 * pi * 14), sq=(1.03, .93)); r["tg"] = {"arm_l": (-A * .25, -A * .15 + 3 * sin(t * 40)), "arm_r": (A * .25, -A * .15 - 3 * sin(t * 40)), "leg_l": (L * .08 * sin(t * 30), L * .88), "leg_r": (-L * .08 * sin(t * 30), L * .88)}
    elif e == "soc":
        j = max(0.0, sin(pi * min(t, .25) / .25)) if t < .25 else 0.0
        r.update(y=-55 * j, sq=(.97, 1.05) if t < .6 else (1.0, 1.0)); r["tg"] = {"arm_l": (-A * .95, -A * .35), "arm_r": (A * .95, -A * .35), "leg_l": (-L * .32, L * .9), "leg_r": (L * .32, L * .9)}
    elif e == "nghi-ngo":
        r.update(tilt=8 + 2 * sin(t * 2), sq=(1, 1)); r["tg"] = {"arm_l": (A * .3, A * .5), "arm_r": (A * .12, -A * .62 + 3 * sin(t * 3)), "leg_l": (-L * .1, L * .95), "leg_r": (L * .1, L * .95)}
    elif e == "dac-y":
        r.update(y=-2 * abs(sin(t * 2.2)), tilt=-3 + sin(t * 2.2), sq=(1, 1.03)); r["tg"] = {"arm_l": (-A * .78, A * .3), "arm_r": (A * .78, A * .3), "leg_l": (-L * .14, L * .94), "leg_r": (L * .14, L * .94)}
    else:  # chan
        sg = max(0.0, sin(t * 2 * pi / 2.0 - 1.2)); r.update(y=3, tilt=4 * sin(t * 2.2), sq=(1.02 + .01 * sg, .97 - .02 * sg)); r["tg"] = {"arm_l": (-A * .2, A * .97), "arm_r": (A * .2, A * .97), "leg_l": (-L * .05, L * .95), "leg_r": (L * .05, L * .95)}
    return r

def bg():
    im = Image.new("RGBA", (W, H), (60, 66, 80, 255)); d = ImageDraw.Draw(im); d.rectangle([0, 380, W, H], fill=(46, 52, 62, 255)); return im

ch = M.Char(base); ch.leg_k, ch.leg_c, ch.leg_stiff, ch.arm_stiff = 520.0, 34.0, 0.4, 0.5
A, L = ch.arm_len, ch.leg_len
frames, marks = [], {}
SEG, FPS = 3.0, 24
for ei, e in enumerate(EMOS):
    if not any((e, m) in bodies for m in ("dong", "mo")): continue
    for i in range(int(SEG * FPS) + 8):
        t = (i - 8) / FPS; tt = max(t, 0.0)
        talk = 0.5 < tt < 2.6
        mouth = "mo" if talk and sin(tt * 2 * pi * 4.5 + 1.7 * sin(tt * 5)) > -0.1 else "dong"
        ch.body = bodies.get((e, mouth), bodies.get((e, "dong"), base))
        a = act(e, tt, A, L)
        im = bg(); im.alpha_composite(ch.render((W, H), (W / 2 + a["x"], GROUND - L * .93 + a["y"]), a["tilt"], a["sq"], a["tg"], a["bend"], tt, wob=.3))
        d = ImageDraw.Draw(im); d.text((20, 16), e.upper(), fill=(255, 255, 255, 255))
        if t >= 0:
            frames.append(im)
            if abs(tt - 1.3) < .5 / FPS and mouth: marks[e] = len(frames) - 1
    marks.setdefault(e, len(frames) - 30)
    print(e, flush=True)
sheet = Image.new("RGB", (480 * 4, 270 * 2))
for j, e in enumerate([x for x in EMOS if x in marks][:8]): sheet.paste(frames[marks[e]].convert("RGB").resize((480, 270), Image.LANCZOS), ((j % 4) * 480, (j // 4) * 270))
sheet.save(out / "bang.png")
g = [f.convert("RGB").resize((480, 270), Image.LANCZOS) for f in frames]; g[0].save(out / "cam-xuc.gif", save_all=True, append_images=g[1:], duration=42, loop=0)
print("xong", out)
