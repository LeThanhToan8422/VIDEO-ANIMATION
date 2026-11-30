"""Đi bộ đúng hướng nhìn: ngang (thân NGHIÊNG, mặt theo hướng đi), đi vào xa (thân TỪ SAU, nhỏ dần), tiến lại gần (CHÍNH DIỆN, to dần).
python tools/rig2/di-bo.py [ra]   (đọc thân từ episodes/rig-coffin/than.png, episodes/rig-coffin-goc/nghieng.png, sau.png)"""
import importlib.util, math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
ROOT = Path(__file__).resolve().parent.parent.parent
sp = importlib.util.spec_from_file_location("dcs", Path(__file__).parent / "day-cao-su.py"); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
W, H = 960, 540; H0 = 250
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/rig2/di-bo"); out.mkdir(parents=True, exist_ok=True)

def load(p, mirror=False):
    im = Image.open(ROOT / p).convert("RGBA"); im = im.resize((round(im.width * H0 / im.height), H0), Image.LANCZOS)
    return ImageOps.mirror(im) if mirror else im

def gait(ph):
    """ph 0..1 của MỘT chân -> (tiến -0.5..0.5 so với thân, nâng 0..1). Chống đất: trượt lùi đều; vung: bước tới, nhấc chân."""
    ph %= 1.0
    if ph < 0.5: return 0.5 - ph / 0.5, 0.0
    u = (ph - 0.5) / 0.5; e = u * u * (3 - 2 * u)
    return -0.5 + e, math.sin(math.pi * u)

def bg(horizon=300):
    im = Image.new("RGBA", (W, H), (60, 66, 80, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, horizon, W, H], fill=(46, 52, 62, 255))
    for i in range(1, 9): d.line([0, horizon + (i ** 2) * 3.2, W, horizon + (i ** 2) * 3.2], fill=(54, 60, 72, 255), width=2)
    return im

def char(body, kind):
    ch = M.Char(body); ch.leg_k, ch.leg_c, ch.leg_stiff = 700.0, 42.0, 0.35
    bw, bh = ch.bw, ch.bh
    if kind == "nghieng":      # một vai, hai chân gần nhau; tay xa vẽ sau thân
        ch.anch = {"arm_l": (bw * 0.5, bh * 0.60), "arm_r": (bw * 0.5, bh * 0.60), "leg_l": (bw * 0.45, bh * 0.97), "leg_r": (bw * 0.55, bh * 0.97)}
        ch.behind = {"arm_l"}; ch.arm_stiff = 0.4
    ch.kind = kind; return ch

def run(name, n, ch, motion, warm=24):
    L, A = ch.leg_len, ch.arm_len; frames = []
    for i in range(warm + n):
        f = i - warm; t = max(f, 0) / n
        p = motion(t, ch, L, A)
        im = bg(); im.alpha_composite(ch.render((W, H), p["root"], p["tilt"], (1, 1), p["tg"], p.get("bend", {}), t, zoom=p.get("zoom", 1.0), wob=0.3))
        if f >= 0: frames.append(im)
    idx = [int(len(frames) * k / 8) for k in range(8)]
    sheet = Image.new("RGB", (W // 2 * 4, H // 2 * 2))
    for j, i in enumerate(idx): sheet.paste(frames[i].convert("RGB").resize((W // 2, H // 2), Image.LANCZOS), ((j % 4) * W // 2, (j // 4) * H // 2))
    sheet.save(out / f"bang-{name}.png")
    g = [f.convert("RGB").resize((480, 270), Image.LANCZOS) for f in frames]
    g[0].save(out / f"{name}.gif", save_all=True, append_images=g[1:], duration=42, loop=0); print(name, flush=True)

STEPS = 3.0
def ngang(d):
    def mo(t, ch, L, A):
        cyc = STEPS * t; ls = L * 0.60
        fl, ll = gait(cyc); fr, lr = gait(cyc + 0.5)          # l = chân xa, r = chân gần
        x = (150 + 660 * t) if d > 0 else (810 - 660 * t)
        bob = abs(math.sin(cyc * 2 * math.pi)) * 6
        return dict(root=(x, 345 - bob), tilt=3 * d + 1.5 * math.sin(cyc * 6.28), bend={"leg_l": -d, "leg_r": -d, "arm_l": d, "arm_r": d}, tg={
            "leg_l": (fl * ls * d, L * 0.93 - ll * L * 0.22), "leg_r": (fr * ls * d, L * 0.93 - lr * L * 0.22),
            "arm_l": (fr * A * 0.55 * d, A * 0.85), "arm_r": (fl * A * 0.55 * d, A * 0.85)})
    return mo

def vao_xa(t, ch, L, A):                  # thân từ sau, đi lên phía xa: nhỏ dần, chân đang tiến thì nằm CAO hơn trên màn hình
    cyc = 3.5 * t; zoom = 1.0 - 0.7 * t ** 1.1
    fl, ll = gait(cyc); fr, lr = gait(cyc + 0.5); ls = L * 0.28
    gy = 300 + (500 - 300) * (zoom - 0.3) / 0.7
    bob = abs(math.sin(cyc * 6.28)) * 6 * zoom; s = math.sin(cyc * 3.14)
    return dict(root=(W / 2 + s * 10 * zoom - (t - .5) * 40, gy - L * 0.93 * zoom - bob), tilt=-4 * s, zoom=zoom, tg={
        "leg_l": (-L * 0.12, L * 0.93 - fl * ls - ll * L * 0.26), "leg_r": (L * 0.12, L * 0.93 - fr * ls - lr * L * 0.26),
        "arm_l": (-A * 0.45, A * 0.8 - fr * A * 0.2), "arm_r": (A * 0.45, A * 0.8 - fl * A * 0.2)})

def lai_gan(t, ch, L, A):                 # chính diện, tiến lại gần: to dần, chân đang tiến nằm THẤP hơn
    cyc = 3.5 * t; zoom = 0.3 + 0.7 * t ** 1.1
    fl, ll = gait(cyc); fr, lr = gait(cyc + 0.5); ls = L * 0.28
    gy = 300 + (500 - 300) * (zoom - 0.3) / 0.7
    bob = abs(math.sin(cyc * 6.28)) * 6 * zoom; s = math.sin(cyc * 3.14)
    return dict(root=(W / 2 + s * 10 * zoom + (t - .5) * 40, gy - L * 0.93 * zoom - bob), tilt=4 * s, zoom=zoom, tg={
        "leg_l": (-L * 0.12, L * 0.93 + fl * ls - ll * L * 0.26), "leg_r": (L * 0.12, L * 0.93 + fr * ls - lr * L * 0.26),
        "arm_l": (-A * 0.45, A * 0.8 + fr * A * 0.2), "arm_r": (A * 0.45, A * 0.8 + fl * A * 0.2)})

if __name__ == "__main__":
    run("di-ngang-phai", 72, char(load("episodes/rig-coffin-goc/nghieng.png"), "nghieng"), ngang(1))
    run("di-ngang-trai", 72, char(load("episodes/rig-coffin-goc/nghieng.png", mirror=True), "nghieng"), ngang(-1))
    run("di-vao-xa-tu-sau", 96, char(load("episodes/rig-coffin-goc/sau.png"), "sau"), vao_xa)
    run("di-lai-gan-chinh-dien", 96, char(load("episodes/rig-coffin/than.png"), "chinh"), lai_gan)
