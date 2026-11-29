"""Clip thử HOẠT HÌNH THEO KHUNG: chạy (6 khung lặp), rút súng bắn (6 khung), nói chuyện (miệng theo giọng LoRA + chớp mắt).
Chạy: python tools/dung-cao-boi-hoat-hinh.py [--preview] [--frames t1,t2,..]  -> output/cao-boi-hoat-hinh.mp4
Khung ảnh do FLUX vẽ (episodes/cao-boi/hoat-hinh); code chỉ cắt nền, luân phiên khung, ghép, âm thanh."""
import importlib.util, math, os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
spec = importlib.util.spec_from_file_location('hk', os.path.join(ROOT, 'tools', 'hoat-hinh-khung.py'))
hk = importlib.util.module_from_spec(spec); spec.loader.exec_module(hk)

LIB = os.path.join(ROOT, 'episodes', 'cao-boi', 'thu-vien')
VOICE = os.path.join(ROOT, 'episodes', 'cao-boi', 'voice')
SFX_OWN = os.path.join(ROOT, 'episodes', 'cao-boi', 'sfx'); SFX_LIB = os.path.join(ROOT, 'assets', 'sfx')
OUT = os.path.join(ROOT, 'output', 'cao-boi-hoat-hinh.mp4')
FF = os.path.join(ROOT, '.venv-tts', 'Lib', 'site-packages', 'imageio_ffmpeg', 'binaries', 'ffmpeg-win-x86_64-v9.0.2.exe')
W, H, FPS, SR = 1920, 1080, 30, 44100
PREVIEW = '--preview' in sys.argv
if PREVIEW: W, H = 960, 540
K = W / 1920

# ------------------------------------------------------------------ tài nguyên
RUN = hk.load_set([f'run{i}' for i in range(1, 7)])
DRAW = hk.load_set([f'draw{i}' for i in range(1, 7)])
TALK = hk.load_set(['talk-m0', 'talk-m1', 'talk-m2', 'talk-m3', 'talk-blink'], mode='head')

def load_bg(name, dark=False):
    im = Image.open(os.path.join(LIB, name + '-s1.png')).convert('RGB')
    s = max(W * 1.12 / im.width, H * 1.12 / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    if dark: im = im.filter(ImageFilter.GaussianBlur(12 * K)).point(lambda v: int(v * 0.5))
    return im
BG = load_bg('x07-pho-cho'); BG_DARK = load_bg('x07-pho-cho', True)

def bgcrop(b, dx=0.0, dy=0.0, zoom=1.0, sx=0.0, sy=0.0):
    cw, ch = W / zoom, H / zoom
    ox = (b.width - cw) / 2 + dx + sx; oy = (b.height - ch) / 2 + dy + sy
    return b.resize((W, H), Image.BILINEAR, box=(ox, oy, ox + cw, oy + ch)).convert('RGBA')

def font(sz): return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', max(8, int(sz * K)))
_t = {}
def text_img(t, sz=88, fill=(255, 224, 40, 255)):
    key = (t, sz, fill, W)
    if key not in _t:
        f = font(sz); d = ImageDraw.Draw(Image.new('RGBA', (1, 1))); sw = int(9 * K)
        box = d.textbbox((0, 0), t, font=f, stroke_width=sw)
        im = Image.new('RGBA', (box[2] - box[0] + 24, box[3] - box[1] + 24), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((12 - box[0], 12 - box[1]), t, font=f, fill=fill, stroke_width=sw, stroke_fill=(20, 14, 12, 255))
        _t[key] = im
    return _t[key]

def chip(frame, label):
    f = font(40); d = ImageDraw.Draw(frame)
    box = d.textbbox((0, 0), label, font=f); w, h = box[2] - box[0] + 56 * K, box[3] - box[1] + 30 * K
    d.rounded_rectangle((40 * K, 36 * K, 40 * K + w, 36 * K + h), radius=h / 2, fill=(24, 17, 15, 235))
    d.text((40 * K + 28 * K - box[0], 36 * K + 15 * K - box[1]), label, font=f, fill=(255, 255, 255, 255))

def ease_back(u):
    u = max(0.0, min(1.0, u)); return 1 + 2.9 * (u - 1) ** 3 + 1.9 * (u - 1) ** 2
def wavread(path):
    with wave.open(path) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2: x = x.reshape(-1, 2).mean(1)
        return x, w.getframerate()

# ------------------------------------------------------------------ dòng thời gian
A0, A1 = 0.0, 5.0              # cảnh 1: chạy
B0 = 5.0                       # cảnh 2: rút súng
DRAW_T = [(0.00, 0), (0.95, 1), (1.07, 2), (1.75, 3), (1.93, 4), (2.45, 5)]   # (giây trong cảnh, khung) — khung 1 (draw2) chỉ 0.12 s = "rút nhanh"
B1 = B0 + 4.1
C0 = B1                        # cảnh 3: nói chuyện
V1, V1R = wavread(os.path.join(VOICE, '001.wav')); V2, V2R = wavread(os.path.join(VOICE, '002.wav'))
V1_T = C0 + 0.5; V2_T = V1_T + len(V1) / V1R + 0.55
C1 = V2_T + len(V2) / V2R + 0.9
DUR = C1
ENV1 = hk.envelope(V1, V1R, FPS); ENV2 = hk.envelope(V2, V2R, FPS)
BLINKS = hk.blink_times(C1 - C0, seed=5, mean_gap=2.6)

def env_at(t):
    for t0, env in ((V1_T, ENV1), (V2_T, ENV2)):
        i = int((t - t0) * FPS)
        if 0 <= i < len(env): return float(env[i])
    return 0.0

LINES = [(V1_T, V1_T + len(V1) / V1R, 'Nghe cho rõ đây, tao là cảnh sát trưởng Tex,', 'tay súng nhanh nhất miền Tây!'),
         (V2_T, V2_T + len(V2) / V2R, 'Còn cái lỗ trên mũ hả?', 'Tao bắn thử thôi, không có gì đâu.')]

def mouth_idx(t):
    """miệng cập nhật 15 khung/giây, có làm trơn để không nhấp nháy"""
    tt = math.floor(t * 15) / 15
    e = max(env_at(tt), env_at(tt - 1 / 30) * 0.8)
    return hk.mouth_for(e, tt, 0)

def render(t):
    if t < B0:                                   # ---- cảnh 1: chạy
        u = t / (B0 - A0)
        frame = bgcrop(BG, dx=-60 * K * u * 0).copy()
        ix = hk.cycle(RUN, 12, t)
        x = (-0.08 + 1.18 * u) * W
        bounce = abs(math.sin(t * math.pi * 4)) * 0 * H
        hk.blit(frame, RUN[ix], x, H * 0.90 - bounce, H * 0.98 / RUN[ix].im.height)
        chip(frame, '1 · CHẠY — 6 khung lặp')
        return frame.convert('RGB')
    if t < B1:                                   # ---- cảnh 2: rút súng
        s = t - B0
        idx = max(i for ts, i in DRAW_T if s >= ts)
        sx = sy = 0.0
        if 1.75 <= s < 2.25:                     # nổ súng: rung + giật
            a = 1 - (s - 1.75) / 0.5; sx = math.sin(s * 95) * 26 * a * K; sy = math.cos(s * 83) * 16 * a * K
        frame = bgcrop(BG, sx=sx, sy=sy, zoom=1.0 + 0.04 * min(1, s / 3))
        kick = 0.0
        if 1.93 <= s < 2.45: kick = (1 - (s - 1.93) / 0.52) * 0.02 * H   # giật lùi nhẹ
        hk.blit(frame, DRAW[idx], W * 0.42 + sx * 0.5 - (kick * 1.2), H * 0.92 + sy * 0.5, H * 1.05 / DRAW[idx].im.height)
        if 1.75 <= s < 1.93:                     # loé trắng đúng khung lửa
            frame = Image.alpha_composite(frame, Image.new('RGBA', frame.size, (255, 246, 210, int(255 * 0.85 * (1 - (s - 1.75) / 0.18)))))
        names = ['Sẵn sàng...', 'RÚT!', 'Ngắm', 'ĐOÀNG!', 'Giật lùi', 'Thổi khói']
        cap = [(0.0, 'Sẵn sàng...'), (0.95, 'RÚT!'), (1.3, 'Ngắm'), (1.75, 'ĐOÀNG!'), (2.45, 'Ngầu chưa?')]
        c = [x for x in cap if s >= x[0]][-1][1]
        ti = text_img(c, 96)
        k = ease_back((s - [x for x in cap if s >= x[0]][-1][0]) / 0.22)
        tw, th = max(2, int(ti.width * (0.4 + 0.6 * k))), max(2, int(ti.height * (0.4 + 0.6 * k)))
        frame.alpha_composite(ti.resize((tw, th), Image.BILINEAR), (int((W - tw) / 2), int(H * 0.95 - th)))
        chip(frame, '2 · RÚT SÚNG — 6 khung')
        return frame.convert('RGB')
    # ---- cảnh 3: nói chuyện
    s = t - C0
    frame = bgcrop(BG_DARK, zoom=1.0 + 0.03 * s / (C1 - C0))
    blink = hk.is_blinking(s, BLINKS)
    talking = any(a <= t < b for a, b, *_ in LINES)
    idx = 4 if blink else (mouth_idx(t) if talking else 0)
    sway = math.sin(t * 1.7) * 6 * K; breathe = 1 + 0.006 * math.sin(t * 2.3)
    pop = ease_back(s / 0.35)
    sc = H * 1.0 / TALK[0].im.height * (0.6 + 0.4 * pop) * breathe
    hk.blit(frame, TALK[idx], W * 0.5 + sway, H * 0.12, sc)
    for a, b, l1, l2 in LINES:
        if a - 0.05 <= t < b + 0.35:
            for j, line in enumerate((l1, l2)):
                ti = text_img(line, 66)
                frame.alpha_composite(ti, (int((W - ti.width) / 2), int(H * (0.865 + 0.085 * j) - ti.height / 2)))
    chip(frame, '3 · NÓI CHUYỆN — miệng theo giọng LoRA')
    return frame.convert('RGB')

# ------------------------------------------------------------------ âm thanh
def decode(path):
    tmp = tempfile.mktemp(suffix='.wav')
    subprocess.run([FF, '-y', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', str(SR), tmp], check=True)
    x, _ = wavread(tmp); os.remove(tmp); return x
def snd(name):
    for d in (SFX_OWN, SFX_LIB):
        for ext in ('.wav', '.ogg'):
            p = os.path.join(d, name + ext)
            if os.path.exists(p): return decode(p)
    raise FileNotFoundError(name)

AUDIO = []
def A_(t, name, g=0.8): AUDIO.append((t, name, g))
A_(0.0, 'gio', 0.5)
tt = 0.0
while tt < 4.8:                                   # bước chân: mỗi chu kỳ 0.5 s có 2 lần chạm đất (khung 1 và 4)
    A_(tt, 'buoc_go_2', 0.5); A_(tt + 0.25, 'buoc_go_3', 0.5); tt += 0.5
A_(2.0, 'tuyt-roi', 0.35)
A_(B0 + 0.0, 'gio', 0.4); A_(B0 + 0.95, 'vut', 0.8); A_(B0 + 1.0, 'kim_loai_nhe_1', 0.7)
A_(B0 + 1.75, 'sung-no', 1.0); A_(B0 + 2.5, 'hoi_2', 0.4); A_(B0 + 3.0, 'nhac_vui_6', 0.5)
A_(C0, 'gio', 0.3)

def mix():
    out = np.zeros(int(DUR * SR) + SR, np.float32)
    def put(t, x, g):
        i = int(t * SR); out[i:i + len(x)] += x[:len(out) - i] * g
    for t, name, g in AUDIO: put(t, snd(name), g)
    for t0, v, r in ((V1_T, V1, V1R), (V2_T, V2, V2R)):
        if r != SR:
            v = np.interp(np.arange(int(len(v) * SR / r)) / SR * r, np.arange(len(v)), v).astype(np.float32)
        put(t0, v, 0.9)
    out /= max(1.0, np.abs(out).max() / 0.92)
    wav = os.path.join(ROOT, 'output', 'cao-boi-hoat-hinh.wav')
    with wave.open(wav, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
    return wav

def main():
    wav = mix(); out = OUT if not PREVIEW else OUT.replace('.mp4', '-preview.mp4')
    p = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        p.stdin.write(render(i / FPS).tobytes())
        if i % 100 == 0: print(f'khung {i}/{n}', flush=True)
    p.stdin.close(); p.wait(); print('xong', out, round(DUR, 1), 's')

if __name__ == '__main__':
    if '--frames' in sys.argv:
        d = os.path.join(ROOT, 'output', 'cao-boi-khung2'); os.makedirs(d, exist_ok=True)
        for t in [float(x) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]: render(t).save(os.path.join(d, f'{t:05.2f}.png'))
    else: main()
