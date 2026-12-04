"""Intro + outro kênh "Stories I Tell" (dùng chung mọi tập). Ảnh gốc: brand/avatar.png, brand/banner.jpg.
  python tools/kenh-intro-outro.py build            -> brand/intro.mp4, brand/outro.mp4 (1920x1080, 24 fps)
  python tools/kenh-intro-outro.py khung            -> brand/khung-*.png (ảnh kiểm)
  python tools/kenh-intro-outro.py ghep <vào> <ra>  -> intro + video + outro"""
import sys, math, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
BR = ROOT / "brand"
sp = importlib.util.spec_from_file_location("ctk", ROOT / "tools" / "ctk-intro-outro.py")
M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
W, H, FPS = M.W, M.H, M.FPS
INTRO, OUTRO = 5.0, 9.0
PURPLE, PURPLE2, GOLD, PINK = (96, 36, 190), (150, 80, 240), (255, 206, 60), (255, 90, 160)
ease, c01, font, FONT, FONT2 = M.ease_out_back, M.clamp01, M.font, M.FONT, M.FONT2

# logo tròn từ avatar (avatar nền đen ngoài vòng -> cắt theo hình tròn)
def load_logo():
    im = Image.open(BR / "avatar.png").convert("RGB").resize((1000, 1000), Image.LANCZOS)
    m = Image.new("L", (1000, 1000), 0); ImageDraw.Draw(m).ellipse((6, 6, 994, 994), fill=255)
    out = im.convert("RGBA"); out.putalpha(m); return out
M.LOGO = load_logo()
BANNER = Image.open(BR / "banner.jpg").convert("RGB").resize((W, H), Image.LANCZOS)

def heart(d, cx, cy, s, col):
    pts = []
    for i in range(40):
        t = i / 40 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 16, cy + y * s / 16))
    d.polygon(pts, fill=col)

def hearts(img, t, n=12, seed=5):
    rng = np.random.RandomState(seed); d = ImageDraw.Draw(img)
    for i in range(n):
        x0, sp_, ph, sz = rng.uniform(60, W - 60), rng.uniform(60, 120), rng.uniform(0, 9), rng.uniform(22, 48)
        y = (H + 60 - (t * sp_ + ph * 100) % (H + 160))
        heart(d, x0 + math.sin(t * 2 + ph) * 25, y, sz, PINK if i % 2 else (255, 150, 200))

def intro_frame(t):
    bg = M.burst_bg(t, PURPLE, PURPLE2); M.sparkles(bg, t, 16, 4); hearts(bg, t, 8)
    p = c01((t - 0.35) / 0.9); size = 860 * ease(p)
    if size > 5:
        M.paste_logo(bg, W / 2, 470 + (1 - p) * 60, size, angle=-(1 - p) * 180 + math.sin(t * 5) * 1.5 * c01(t - 1.2))
    a = c01((t - 1.5) / 0.5)
    if a > 0:  # dải "What If Comedy" trượt vào
        d = ImageDraw.Draw(bg); ox = (1 - ease(a)) * 900
        d.rounded_rectangle((W / 2 - 430 + ox, 935, W / 2 + 430 + ox, 1030), 20, fill=GOLD, outline=(255, 255, 255), width=6)
        M.text_c(d, (W / 2 + ox, 983), "WHAT IF COMEDY", font(66), (40, 10, 70), 0)
    return bg

def outro_frame(t):
    z = 1 + 0.03 * c01(t / OUTRO)  # zoom chậm
    cw, ch = int(W / z), int(H / z)
    fr = BANNER.crop(((W - cw) // 2, (H - ch) // 2, (W + cw) // 2, (H + ch) // 2)).resize((W, H), Image.BILINEAR)
    d = ImageDraw.Draw(fr, "RGBA")
    d = ImageDraw.Draw(fr, "RGBA")
    a = c01((t - 0.4) / 0.6)
    if a > 0:
        d.rectangle((0, 0, W, 150), fill=(40, 10, 80, int(190 * a)))
        M.text_c(d, (W / 2, 76 - (1 - ease(a)) * 90), "Cảm ơn bạn đã xem!", font(100), (255, 255, 255), 8, (96, 36, 190))
    b = c01((t - 1.4) / 0.6)
    if b > 0:
        d.rectangle((0, H - 155, W, H), fill=(40, 10, 80, int(200 * b)))
        M.text_c(d, (W / 2, H - 100), "Bấm Đăng ký & chuông để không bỏ lỡ tập mới", font(52, FONT2), (255, 255, 255), 5, (96, 36, 190))
        c = c01((t - 2.4) / 0.5)
        if c > 0: M.text_c(d, (W / 2, H - 42), "Để lại bình luận: bạn muốn \"What if\" nào tiếp theo?", font(36, FONT2), GOLD, 4, (60, 20, 110))
    return fr

def jingle_ver(dur, outro):
    return M.jingle(dur, outro)

def build():
    wk = BR / "work"; wk.mkdir(parents=True, exist_ok=True)
    M.write_wav(wk / "intro.wav", jingle_ver(INTRO, False)); M.write_wav(wk / "outro.wav", jingle_ver(OUTRO, True))
    M.render(intro_frame, INTRO, wk / "intro.wav", BR / "intro.mp4")
    M.render(outro_frame, OUTRO, wk / "outro.wav", BR / "outro.mp4")
    print("xong", BR / "intro.mp4", BR / "outro.mp4")

def khung():
    for n, fn, ts in (("intro", intro_frame, (0.3, 0.9, 1.4, 2.4, 4.5)), ("outro", outro_frame, (0.2, 1.0, 2.0, 3.5, 8.5))):
        for t in ts: fn(t).save(BR / f"khung-{n}-{t}.png")

def ghep(src, dst):
    M.BRAND = BR; M.ghep(src, dst)

if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "build": build()
    elif len(sys.argv) >= 2 and sys.argv[1] == "khung": khung()
    elif len(sys.argv) == 4 and sys.argv[1] == "ghep": ghep(sys.argv[2], sys.argv[3])
    else: sys.exit(__doc__)
