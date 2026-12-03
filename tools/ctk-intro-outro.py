"""Intro + outro DÙNG CHUNG cho kênh "Chuyện tôi kể" (không phụ thuộc tập nào).
  Tạo/làm mới clip chung (chỉ cần làm một lần):  python tools/ctk-intro-outro.py build
  Ghép vào một tập:                              python tools/ctk-intro-outro.py ghep <vào.mp4> <ra.mp4>
Clip chung nằm ở episodes/chuyen-toi-ke/brand/intro.mp4 và outro.mp4 (1920x1080, 24 fps, AAC 48k mono).
Ảnh kênh: brand/avatar.png."""
import sys, math, subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent
BRAND = ROOT / "episodes/chuyen-toi-ke/brand"
FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS, SR = 1920, 1080, 24, 48000
INTRO, OUTRO = 5.0, 9.0
FONT = "C:/Windows/Fonts/seguibl.ttf"
FONT2 = "C:/Windows/Fonts/segoeuib.ttf"

def font(sz, f=FONT): return ImageFont.truetype(f, sz)
def ease_out_back(t):
    c1 = 1.70158; c3 = c1 + 1; t = min(max(t, 0), 1)
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def clamp01(t): return min(max(t, 0), 1)

def load_logo():
    im = Image.open(BRAND / "avatar.png").convert("RGB")
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse((1, 1, im.width - 2, im.height - 2), fill=255)
    im = im.resize((900, 900), Image.LANCZOS); m = m.resize((900, 900), Image.LANCZOS)
    out = im.convert("RGBA"); out.putalpha(m)
    return out

LOGO = load_logo()

def burst_bg(t, c1=(255, 214, 51), c2=(255, 150, 20)):
    """Nền tia nắng xoay chậm, kiểu truyện tranh."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a = np.arctan2(yy - H / 2, xx - W / 2) + t * 0.25
    r = np.hypot(xx - W / 2, yy - H / 2) / (W * 0.6)
    k = (np.sin(a * 12) > 0).astype(np.float32)
    k = k * 0.5 + 0.5 * (1 - np.clip(r, 0, 1))
    img = np.zeros((H, W, 3), np.float32)
    for i in range(3):
        img[..., i] = c1[i] * (1 - k) + c2[i] * k
    vig = 1 - 0.35 * np.clip(r - 0.35, 0, 1)
    return Image.fromarray(np.clip(img * vig[..., None], 0, 255).astype(np.uint8))

def paste_logo(base, cx, cy, size, angle=0, alpha=1.0):
    lg = LOGO.resize((int(size), int(size)), Image.LANCZOS).rotate(angle, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", lg.size, (0, 0, 0, 0))
    sh.putalpha(lg.getchannel("A").point(lambda v: int(v * 0.45 * alpha)))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    base.paste(sh, (int(cx - lg.width / 2 + 10), int(cy - lg.height / 2 + 22)), sh)
    if alpha < 1: lg.putalpha(lg.getchannel("A").point(lambda v: int(v * alpha)))
    base.paste(lg, (int(cx - lg.width / 2), int(cy - lg.height / 2)), lg)

def star(d, cx, cy, r, col):
    pts = []
    for i in range(8):
        rr = r if i % 2 == 0 else r * 0.38
        a = math.pi / 4 * i - math.pi / 2
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col)

def sparkles(base, t, n=14, seed=3):
    rng = np.random.RandomState(seed); d = ImageDraw.Draw(base)
    for i in range(n):
        x, y = rng.uniform(60, W - 60), rng.uniform(60, H - 60)
        ph = rng.uniform(0, 6.28); sp = rng.uniform(2, 4)
        s = (math.sin(t * sp + ph) + 1) / 2
        star(d, x, y, 10 + 26 * s, (255, 255, 255))

def text_c(d, xy, s, f, fill, stroke=0, sc=(120, 60, 0)):
    d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sc)

def intro_frame(t):
    bg = burst_bg(t)
    sparkles(bg, t)
    p = clamp01((t - 0.35) / 0.9)
    size = 820 * ease_out_back(p)
    wob = math.sin(t * 5) * 2.0 * clamp01((t - 1.2))
    if size > 5:
        paste_logo(bg, W / 2, H / 2 - 30 + (1 - clamp01(p)) * 60, size, angle=(1 - p) * -360 * 0.5 + wob)
    d = ImageDraw.Draw(bg)
    if t > INTRO - 0.4:  # nháy trắng nhẹ cuối để cắt sang video
        f = (t - (INTRO - 0.4)) / 0.4
        bg = Image.blend(bg, Image.new("RGB", (W, H), (255, 255, 255)), f * 0.0)
    return bg

def outro_frame(t):
    bg = burst_bg(t + 4, (255, 224, 90), (255, 160, 30))
    sparkles(bg, t, 10, 7)
    d = ImageDraw.Draw(bg)
    p = clamp01(t / 0.8)
    paste_logo(bg, 520, 470, 620 * ease_out_back(p) + 1, angle=math.sin(t * 2) * 2)
    a = clamp01((t - 0.5) / 0.5)
    ox = (1 - a) * 200
    text_c(d, (1330 + ox, 230), "Cảm ơn bạn", font(112), (255, 255, 255), 10, (120, 55, 0))
    text_c(d, (1330 + ox, 350), "đã xem!", font(112), (255, 255, 255), 10, (120, 55, 0))
    b = clamp01((t - 1.2) / 0.5)
    if b > 0:
        s = 1 + 0.05 * math.sin(t * 6)
        w, h = int(560 * ease_out_back(b) * s), int(110 * ease_out_back(b) * s)
        cx, cy = 1330, 520
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 28, fill=(230, 30, 30), outline=(255, 255, 255), width=8)
        if w > 300: text_c(d, (cx, cy - 2), "ĐĂNG KÝ KÊNH", font(60, FONT2), (255, 255, 255))
    c = clamp01((t - 2.0) / 0.5)
    if c > 0:
        text_c(d, (1330, 635), "Bấm chuông để không bỏ lỡ tập mới", font(40, FONT2), (255, 255, 255), 5, (130, 60, 0))
    e = clamp01((t - 3.0) / 0.4)
    if e > 0:
        text_c(d, (1330, 720), "Để lại bình luận cho mình biết nhé!", font(40, FONT2), (255, 240, 120), 5, (130, 60, 0))
    f = clamp01((t - 3.6) / 0.5)
    if f > 0:
        text_c(d, (W / 2, H - 110), "Chuyện tôi kể · Kể chuyện vui · Cười thả ga", font(46, FONT2), (255, 255, 255), 6, (130, 60, 0))
    return bg

# ---------- âm thanh ----------
def env_tone(freq, dur, vol=0.3, kind="bell"):
    t = np.arange(int(dur * SR)) / SR
    if kind == "bell":
        w = np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(2 * np.pi * freq * 2.01 * t) + 0.15 * np.sin(2 * np.pi * freq * 3.5 * t)
        e = np.exp(-t * 5)
    else:  # pizzicato/pluck
        w = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 2 * t)
        e = np.exp(-t * 9)
    e *= np.minimum(1, t / 0.005)
    return w * e * vol

def mix_at(buf, snd, at):
    i = int(at * SR); n = min(len(snd), len(buf) - i)
    if n > 0: buf[i:i + n] += snd[:n]

def whoosh(dur, vol=0.25):
    n = int(dur * SR); x = np.random.RandomState(1).randn(n)
    t = np.linspace(0, 1, n); k = np.hanning(n)
    # lọc thông thấp đơn giản, trượt tần
    y = np.cumsum(x) * 0; a = 0.02 + 0.5 * t
    s = 0.0; out = np.zeros(n)
    for i in range(n):
        s += a[i] * (x[i] - s); out[i] = s
    return out / (np.abs(out).max() + 1e-9) * k * vol

def jingle(dur, outro=False):
    buf = np.zeros(int(dur * SR))
    # C trưởng vui nhộn: nốt pizzicato + chuông
    C, D, E, G, A_, C5 = 523.25, 587.33, 659.25, 783.99, 880.0, 1046.5
    if not outro:
        mix_at(buf, whoosh(0.7), 0.1)
        seq = [(0.35, C), (0.6, E), (0.85, G), (1.1, C5)]
        for at, f in seq: mix_at(buf, env_tone(f, 0.6, 0.28, "pluck"), at)
        for f in (C, E, G, C5): mix_at(buf, env_tone(f, 2.5, 0.16, "bell"), 1.4)
        mix_at(buf, env_tone(C5 * 2, 1.5, 0.1, "bell"), 1.4)
        # nhịp đệm
        for i, f in enumerate([G, E, G, C5, A_, G, E, C]):
            mix_at(buf, env_tone(f / 2, 0.3, 0.14, "pluck"), 1.9 + i * 0.3)
    else:
        mel = [(0, E), (0.3, G), (0.6, C5), (0.9, A_), (1.2, G), (1.5, E), (1.8, G), (2.1, D), (2.4, C),
               (3.0, E), (3.3, G), (3.6, C5), (3.9, A_), (4.2, G), (4.5, C5), (4.8, G), (5.1, E), (5.4, C)]
        for at, f in mel: mix_at(buf, env_tone(f, 0.5, 0.2, "pluck"), 0.3 + at)
        for at, f in [(0.3, C / 2), (1.5, G / 2), (3.3, C / 2), (4.5, G / 2), (5.7, C / 2)]:
            mix_at(buf, env_tone(f, 1.2, 0.16, "pluck"), at)
        mix_at(buf, env_tone(C5, 3.0, 0.14, "bell"), 6.0)
        mix_at(buf, env_tone(G, 3.0, 0.12, "bell"), 6.0)
        mix_at(buf, env_tone(E, 3.0, 0.12, "bell"), 6.0)
        mix_at(buf, env_tone(2093.0, 1.0, 0.08, "bell"), 1.25)  # ting khi hiện nút
    fade = np.minimum(1, np.arange(len(buf)) / SR / 0.02) * np.minimum(1, (len(buf) - np.arange(len(buf))) / SR / 0.6)
    return buf * fade

def write_wav(p, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())

def render(frame_fn, dur, wav, mp4):
    n = int(dur * FPS)
    p = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", str(wav), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-preset", "medium",
                          "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "1", "-shortest", str(mp4)], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame_fn(i / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()

def build():
    wk = BRAND / "work"; wk.mkdir(parents=True, exist_ok=True)
    write_wav(wk / "intro.wav", jingle(INTRO)); write_wav(wk / "outro.wav", jingle(OUTRO, True))
    render(intro_frame, INTRO, wk / "intro.wav", BRAND / "intro.mp4")
    render(outro_frame, OUTRO, wk / "outro.wav", BRAND / "outro.mp4")
    print("xong:", BRAND / "intro.mp4", BRAND / "outro.mp4")

def ghep(src, dst):
    for n in ("intro.mp4", "outro.mp4"):
        if not (BRAND / n).exists(): sys.exit(f"Chưa có {n}: chạy 'build' trước")
    wk = BRAND / "work"; wk.mkdir(parents=True, exist_ok=True)
    main_mp4 = wk / "main.mp4"  # chuẩn hoá cùng thông số để nối không lỗi
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", src, "-vf", f"scale={W}:{H},fps={FPS}", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "1", str(main_mp4)], check=True)
    lst = wk / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in (BRAND / "intro.mp4", main_mp4, BRAND / "outro.mp4")))
    subprocess.run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", dst], check=True)
    print("xong:", dst)

def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "build": build()
    elif len(sys.argv) == 4 and sys.argv[1] == "ghep": ghep(sys.argv[2], sys.argv[3])
    else: sys.exit(__doc__)

if __name__ == "__main__":
    main()
