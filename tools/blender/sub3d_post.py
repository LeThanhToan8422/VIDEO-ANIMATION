"""Hậu kỳ film-submarine 3D: chỉnh màu/tương phản, bloom nhẹ, vignette, hạt, hiệu ứng (mưa, bụi, bọt, vòng gõ), phụ đề từng từ, fade, rồi ghép với âm thanh gốc.
  .venv-tts/Scripts/python tools/blender/sub3d_post.py frames <plan.json> <thư mục khung> <thư mục ra>     (xử lý từng khung -> png)
  .venv-tts/Scripts/python tools/blender/sub3d_post.py mp4 <thư mục ra> <file.mp4>                         (ghép video + âm thanh gốc)"""
import json, math, random, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = Path(__file__).resolve().parent.parent.parent; REF = ROOT / "tham-khao/film-submarine"
W, H, FPS, DUR = 540, 960, 24, 37.83; sin, cos, pi = math.sin, math.cos, math.pi
GRADE = dict(warm=(255, 238, 220), cold=(215, 230, 250), teal=(200, 240, 238), dim=(225, 215, 205), night=(150, 175, 215))
def sm(a, b, t): u = min(max((t - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)

EXPO = .80                                                                                           # gốc tối hơn bản 3D ~35%: giảm sáng toàn khung
SAT = dict(warm=1.22, dim=1.16, cold=1.10, teal=1.06, night=1.08)
def tonemap(im, grade, expo=1.0):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0; g = np.array(GRADE.get(grade, (255, 255, 255)), np.float32) / 255.0
    a = a * g * EXPO * expo; a = np.clip((a - .5) * 1.16 + .5 + .0, 0, 1)                                         # tăng tương phản nhẹ quanh xám giữa
    lum = a.mean(2, keepdims=True); a = np.clip(lum + (a - lum) * SAT.get(grade, 1.15), 0, 1)                         # bão hoà nhẹ
    return a
def bloom(a, k=.30, thr=.80, rad=9):
    m = np.clip((a.max(2, keepdims=True) - thr) / (1 - thr), 0, 1) * a; im = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(rad)); return np.clip(a + np.asarray(im).astype(np.float32) / 255.0 * k, 0, 1)
def vignette(a, s=.55):
    yy, xx = np.mgrid[0:H, 0:W]; v = np.clip((np.sqrt(((xx - W / 2) / (W * .6)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2) - .45) * s, 0, .65)[..., None]; return a * (1 - v)
RS = np.random.RandomState(5)
def grain(a, k=.012): return np.clip(a + RS.randn(H, W, 1).astype(np.float32) * k, 0, 1)

def fx_layer(fxs, t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    for kind, val in fxs:
        if kind == "ring" and val:
            u = val[2]
            for k in range(3):
                uu = u - k * .18
                if 0 < uu < 1: R = 14 + 60 * uu; d.ellipse([val[0] - R, val[1] - R, val[0] + R, val[1] + R], outline=(255, 255, 255, int(200 * (1 - uu))), width=2)
        elif kind == "hose" and val:
            x0 = val[0] * W; y0 = val[1] * H - 200; pts = [(x0 + 36 * sin(t * 1.2 + k * .5) * (k / 20) + 8 * k, y0 - k * 36) for k in range(0, 30)]
            d.line(pts, fill=(40, 38, 36, 235), width=7); d.line(pts, fill=(95, 90, 82, 120), width=2)
        elif kind in ("mote", "bubble", "rain", "rainl"):
            r = random.Random(val); n = {"mote": 30, "bubble": 40, "rain": 300, "rainl": 110}[kind]
            for i in range(n):
                x0, y0, sp, sz = r.uniform(0, W), r.uniform(0, H), r.uniform(8, 40), r.uniform(1, 3)
                if kind == "bubble": y = (y0 - sp * t * 1.2) % H; x = x0 + 8 * sin(t * 1.3 + i); d.ellipse([x - sz, y - sz, x + sz, y + sz], outline=(200, 235, 235, 120), width=1)
                elif kind == "mote": y = (y0 + sp * t * .2) % H; x = (x0 + sp * t * .5) % W; d.ellipse([x - sz * .6, y - sz * .6, x + sz * .6, y + sz * .6], fill=(255, 220, 160, 90))
                else:
                    ln = 14 + sz * 14; sp2 = 700 + sp * 25; y = (y0 + sp2 * t) % (H + ln); x = x0 - y * .14; d.line([x, y - ln, x - ln * .14, y], fill=(215, 228, 245, int(40 + sz * 20)), width=1 if sz < 2.3 else 2)
    return lay

WORDS = json.loads((REF / "tu.json").read_text(encoding="utf-8")); FONT = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 47)
def groups():
    g, cur = [], []
    for s, e, w in WORDS:
        cur.append((s, e, w))
        if w[-1] in ".,?!" or len(cur) >= 3 or (len(cur) == 2 and sum(len(x[2]) for x in cur) > 11): g.append(cur); cur = []
    if cur: g.append(cur)
    return [(x[0][0], (g[i + 1][0][0] if i + 1 < len(g) else DUR), " ".join(y[2] for y in x).upper()) for i, x in enumerate(g)]
CAPS = groups()
def caption(t):
    for a, b, txt in CAPS:
        if a <= t < b:
            u = min(1, (t - a) / .08); sc = .86 + .14 * u + (.06 * sin(pi * u) if u < 1 else 0); d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
            bb = d0.textbbox((0, 0), txt, font=FONT, stroke_width=9); tmp = Image.new("RGBA", (bb[2] - bb[0] + 28, bb[3] - bb[1] + 28), (0, 0, 0, 0))
            ImageDraw.Draw(tmp).text((14 - bb[0], 14 - bb[1]), txt, font=FONT, fill=(255, 255, 255, 255), stroke_width=9, stroke_fill=(10, 8, 8, 255))
            k = min(1.0, (W - 24) / tmp.width) * sc; tmp = tmp.resize((max(1, int(tmp.width * k)), max(1, int(tmp.height * k))), Image.LANCZOS)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.alpha_composite(tmp, ((W - tmp.width) // 2, int(H * .685 - tmp.height / 2))); return lay
    return None

def process(img, f):
    t = f["t"]; a = np.asarray(img.convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0
    a = tonemap(Image.fromarray((a * 255).astype(np.uint8)), f["grade"], f.get("expo", 1.0)); a = bloom(a); a = vignette(a); a = grain(a)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA"); im.alpha_composite(fx_layer(f["fx"], t))
    for kind, val in f["fx"]:
        if kind == "hose": pass
    cap = caption(t)
    if cap is not None: im.alpha_composite(cap)
    fade = f["fade"]
    if fade < 1: im = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, fade)
    return im.convert("RGB")

if __name__ == "__main__":
    if sys.argv[1] == "frames":
        plan = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")); src = Path(sys.argv[3]); out = Path(sys.argv[4]); out.mkdir(parents=True, exist_ok=True)
        for f in plan:
            p = src / f"f{f['idx']:05d}.png"
            if p.exists(): process(Image.open(p), f).save(out / f"p{f['idx']:05d}.png")
        print("hậu kỳ xong")
    else:
        FF = ROOT / ".venv-tts/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"; d = Path(sys.argv[2])
        subprocess.run([str(FF), "-y", "-v", "error", "-framerate", str(FPS), "-i", str(d / "p%05d.png"), "-i", str(REF / "video.mp4"), "-map", "0:v", "-map", "1:a", "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-shortest", sys.argv[3]]); print("xong", sys.argv[3])
