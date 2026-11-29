"""Dựng clip ngắn "Tex - Cao bồi xui xẻo" từ ảnh FLUX (episodes/cao-boi/thu-vien) bằng code ghép (không vẽ hình).
Chạy: python tools/dung-cao-boi.py [--preview]   -> output/cao-boi-clip.mp4
Ghép: cắt nền ảnh (loang từ mép), chuyển động/rung/loé sáng, phụ đề vàng viền đen, trộn SFX (thư viện + tiếng súng tổng hợp)."""
import math, os, subprocess, sys, wave, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
LIB = os.path.join(ROOT, 'episodes', 'cao-boi', 'thu-vien')
SFX_OWN = os.path.join(ROOT, 'episodes', 'cao-boi', 'sfx')
SFX_LIB = os.path.join(ROOT, 'assets', 'sfx')
OUT = os.path.join(ROOT, 'output', 'cao-boi-clip.mp4')
FF = os.path.join(ROOT, '.venv-tts', 'Lib', 'site-packages', 'imageio_ffmpeg', 'binaries', 'ffmpeg-win-x86_64-v9.0.2.exe')
W, H, FPS, SR = 1920, 1080, 30, 44100
PREVIEW = '--preview' in sys.argv
if PREVIEW: W, H = 960, 540
K = W / 1920

# ------------------------------------------------------------------ ảnh
def cutout(name, tol=70):
    im = Image.open(os.path.join(LIB, name + '-s1.png')).convert('RGB')
    a = np.asarray(im).astype(np.int16)
    bg = np.median(np.concatenate([a[:8, :8].reshape(-1, 3), a[:8, -8:].reshape(-1, 3)]), axis=0)
    dist = np.abs(a - bg).max(axis=2)
    cand = dist < tol
    lab, n = ndimage.label(cand)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bgm = np.isin(lab, list(border))
    alpha = (~bgm).astype(np.float32)
    alpha = ndimage.binary_erosion(alpha > 0.5, iterations=1).astype(np.float32)
    alpha = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)))
    rgba = np.dstack([np.asarray(im), alpha]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')

_cache = {}
def get(name, tol=70):
    if (name, tol) not in _cache: _cache[(name, tol)] = cutout(name, tol)
    return _cache[(name, tol)]

def load_bg(name):
    im = Image.open(os.path.join(LIB, name + '-s1.png')).convert('RGB')
    s = max(W * 1.16 / im.width, H * 1.16 / im.height)
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)

BGS = {}
def bg(name, dark=False):
    key = (name, dark)
    if key not in BGS:
        im = load_bg(name)
        if dark:
            im = im.filter(ImageFilter.GaussianBlur(14 * K)).point(lambda v: int(v * 0.42))
        BGS[key] = im
    return BGS[key]

FONT = 'C:/Windows/Fonts/arialbd.ttf'
def font(sz): return ImageFont.truetype(FONT, max(8, int(sz)))

_txt = {}
def text_img(t, sz=92):
    key = (t, sz, W)
    if key in _txt: return _txt[key]
    f = font(sz * K)
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    box = d.textbbox((0, 0), t, font=f, stroke_width=int(9 * K))
    im = Image.new('RGBA', (box[2] - box[0] + 24, box[3] - box[1] + 24), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12 - box[0], 12 - box[1]), t, font=f, fill=(255, 224, 40, 255), stroke_width=int(9 * K), stroke_fill=(20, 14, 12, 255))
    _txt[key] = im; return im

def ease_back(u):
    u = max(0.0, min(1.0, u)); c1 = 1.9; c3 = c1 + 1
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2

def lerp(a, b, u): return a + (b - a) * u

# ------------------------------------------------------------------ kịch bản dựng
# layer: img, x0,x1 (tâm ngang, tỉ lệ khung), gy (mặt đất, tỉ lệ), h (cao ảnh gốc ÷ cao khung), tol, pop, bob, flip, rot0, rot1, y0,y1 (lệch dọc, tỉ lệ), mode
SHOTS = []
def shot(t0, t1, bgname, layers, cap=None, dark=False, pan=(0.0, 0.0), zoom=(1.0, 1.0)):
    SHOTS.append(dict(t0=t0, t1=t1, bg=bgname, layers=layers, cap=cap, dark=dark, pan=pan, zoom=zoom))
L = lambda img, **k: dict(img=img, **k)

shot(0.0, 3.2, 'x06-co-lan', [], 'Trưa nắng. Miền Tây vắng tanh.', pan=(-0.03, 0.03), zoom=(1.0, 1.1))
shot(3.2, 7.4, 'x07-pho-cho', [L('a09-dibolay', x0=-0.12, x1=0.52, gy=0.90, h=0.84, bob=0.018, pop=False)], 'Cảnh sát trưởng Tex đi tuần.')
shot(7.4, 10.0, 'x07-pho-cho', [L('x05-sao-sang', x0=0.5, x1=0.5, gy=0.90, h=0.86, tol=26)], 'Đẹp trai nhất thị trấn.')
shot(10.0, 13.0, 'x07-pho-cho', [L('a19-doidau', x0=0.5, x1=0.5, gy=0.90, h=0.86)], 'Hôm nay phải bắn thật ngầu.')
shot(13.0, 14.7, 'x07-pho-cho', [L('a01-rutsung', x0=0.48, x1=0.5, gy=0.90, h=0.9, pop=True)], None)
shot(14.7, 16.3, 'x07-pho-cho', [L('x03-no-lua', x0=0.5, x1=0.5, gy=0.90, h=0.92, tol=50, pop=True)], None)
shot(16.3, 19.0, 'x07-pho-cho', [L('x02-dan-bay', x0=0.45, x1=0.45, gy=0.90, h=0.86, tol=26)], 'Viên đạn bay đi... rồi bay lại.')
shot(19.0, 21.4, 'x07-pho-cho', [L('x01-vet-dan-non', x0=0.5, x1=0.5, gy=0.95, h=0.96, tol=26, pop=True)], 'Thủng mũ.')
shot(21.4, 23.6, 'x07-pho-cho', [L('e04-hethon', x0=0.5, x1=0.5, mode='bottom', h=1.02, pop=True)], 'Ơ... mũ của tôi!', dark=True)
shot(23.6, 26.6, 'x07-pho-cho', [L('a16-dauhang', x0=0.5, x1=0.5, gy=0.90, h=0.9, pop=True)], 'Đừng bắn! Tôi là cảnh sát trưởng!')
shot(26.6, 30.4, 'x07-pho-cho', [L('a10-chay', x0=-0.1, x1=1.08, gy=0.90, h=0.88, bob=0.02, pop=False, tol=40)], 'Chạy trước, đạn sau!')
shot(30.4, 33.4, 'x07-pho-cho', [L('a14-bidam', x0=0.15, x1=0.82, gy=0.90, h=0.86, y0=-0.18, y1=0.02, rot0=-14, rot1=8, pop=False)], 'Vấp phải cục đá.')
shot(33.4, 36.0, 'x07-pho-cho', [L('a15-nga', x0=0.5, x1=0.5, gy=0.92, h=0.9, pop=True)], 'Ngủm.')
shot(36.0, 39.0, 'x06-co-lan', [L('e05-ngugat', x0=0.5, x1=0.5, mode='bottom', h=1.0, pop=True)], 'Zzz...', dark=True)
shot(39.0, 42.4, 'x06-co-lan', [L('e16-kieuhanh', x0=0.5, x1=0.5, mode='bottom', h=1.0, pop=True)], 'Mai bắn lại. Vẫn ngầu.', dark=True)
shot(42.4, 46.0, 'x06-co-lan', [L('a28-khoet', x0=0.5, x1=0.5, gy=0.92, h=0.9, pop=True)], 'TEX  ·  Cao bồi xui xẻo')
DUR = SHOTS[-1]['t1']

FLASH = [(14.7, 0.35, (255, 246, 200)), (19.0, 0.18, (255, 255, 255)), (33.4, 0.12, (255, 255, 255))]
SHAKE = [(14.7, 0.5, 26), (19.0, 0.4, 18), (33.4, 0.35, 22), (21.4, 0.25, 10)]
PUNCH = [(13.0, 0.25), (14.7, 0.3), (21.4, 0.3), (23.6, 0.2), (36.0, 0.25), (39.0, 0.25)]  # zoom đập lúc đổi cảnh

def shake_at(t):
    dx = dy = 0.0
    for t0, dur, amp in SHAKE:
        if t0 <= t < t0 + dur:
            u = 1 - (t - t0) / dur
            dx += math.sin(t * 90) * amp * u; dy += math.cos(t * 77) * amp * u
    return dx * K, dy * K

def flash_at(t):
    a = 0; col = (255, 255, 255)
    for t0, dur, c in FLASH:
        if t0 <= t < t0 + dur and (1 - (t - t0) / dur) > a: a = 1 - (t - t0) / dur; col = c
    return a, col

# ------------------------------------------------------------------ dựng khung
def render(t):
    sh = next((s for s in SHOTS if s['t0'] <= t < s['t1']), SHOTS[-1])
    u = (t - sh['t0']) / (sh['t1'] - sh['t0'])
    b = bg(sh['bg'], sh['dark'])
    zoom = lerp(*sh['zoom'], u)
    for t0, dur in PUNCH:
        if t0 <= t < t0 + dur: zoom *= 1 + 0.06 * (1 - (t - t0) / dur)
    cw, ch = W / zoom, H / zoom
    ox = (b.width - cw) / 2 + sh['pan'][0] * (u - 0.5) * W; oy = (b.height - ch) / 2 + sh['pan'][1] * (u - 0.5) * H
    sx, sy = shake_at(t)
    box = (ox + sx, oy + sy, ox + sx + cw, oy + sy + ch)
    frame = b.resize((W, H), Image.BILINEAR, box=box).convert('RGBA')
    for ly in sh['layers']:
        im = get(ly['img'], ly.get('tol', 70))
        pop = ly.get('pop', True)
        sc = ly['h'] * H / im.height * (1.0 if ly.get('mode') == 'bottom' else 1.2)
        if pop: sc *= lerp(0.55, 1.0, ease_back((t - sh['t0']) / 0.3))
        sc *= 1 + 0.012 * math.sin(t * 5)  # thở nhẹ
        iw, ih = max(2, int(im.width * sc)), max(2, int(im.height * sc))
        sp = im.resize((iw, ih), Image.BILINEAR)
        if ly.get('flip'): sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
        rot = lerp(ly.get('rot0', 0), ly.get('rot1', 0), u)
        if abs(rot) > 0.01: sp = sp.rotate(rot, resample=Image.BILINEAR, expand=True)
        cx = lerp(ly['x0'], ly['x1'], u) * W + sx * 0.5
        bob = abs(math.sin(t * 9)) * ly.get('bob', 0) * H
        if ly.get('mode') == 'bottom':
            y_img_bottom = H * 1.04 - bob
        else:
            gy = (ly.get('gy', 0.9) + 0.035) * H
            y_img_bottom = gy + (im.height * 0.07) * sc - bob  # đáy ảnh gốc cách mặt đất ~7% chiều cao
        y_img_bottom += lerp(ly.get('y0', 0), ly.get('y1', 0), u) * H + sy * 0.5
        # bóng đất mềm dưới chân
        if ly.get('mode') != 'bottom':
            shw = Image.new('RGBA', frame.size, (0, 0, 0, 0)); d = ImageDraw.Draw(shw)
            gyp = y_img_bottom - im.height * 0.07 * sc
            rw = iw * 0.26; d.ellipse((cx - rw, gyp - 14 * K, cx + rw, gyp + 16 * K), fill=(30, 20, 10, 80))
            frame.alpha_composite(shw)
        frame.alpha_composite(sp, (int(cx - sp.width / 2), int(y_img_bottom - sp.height)))
    # chữ (phụ đề)
    if sh['cap']:
        ti = text_img(sh['cap'])
        k = ease_back((t - sh['t0'] - 0.12) / 0.22)
        if k > 0.02:
            tw, th = max(2, int(ti.width * (0.4 + 0.6 * k))), max(2, int(ti.height * (0.4 + 0.6 * k)))
            frame.alpha_composite(ti.resize((tw, th), Image.BILINEAR), (int((W - tw) / 2), int(H * 0.95 - th)))
    a, col = flash_at(t)
    if a > 0:
        frame = Image.alpha_composite(frame, Image.new('RGBA', frame.size, (*col, int(255 * a * 0.9))))
    # tối viền nhẹ
    return frame.convert('RGB')

# ------------------------------------------------------------------ âm thanh
def decode(path):
    tmp = tempfile.mktemp(suffix='.wav')
    subprocess.run([FF, '-y', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', str(SR), tmp], check=True)
    with wave.open(tmp) as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    os.remove(tmp); return x

def snd(name):
    for d in (SFX_OWN, SFX_LIB):
        for ext in ('.wav', '.ogg'):
            p = os.path.join(d, name + ext)
            if os.path.exists(p): return decode(p)
    raise FileNotFoundError(name)

AUDIO = []  # (t, tên, gain)
def A_(t, name, g=0.8): AUDIO.append((t, name, g))
def steps(t0, t1, every, name='buoc_go_1', g=0.5):
    t = t0
    while t < t1: A_(t, name, g); t += every

A_(0.0, 'gio', 0.55); A_(4.0, 'gio', 0.5)
steps(3.4, 7.2, 0.33, 'buoc_go_2', 0.45); steps(3.5, 7.0, 0.66, 'cua-leng-keng', 0.35)
A_(7.5, 'clink_2', 0.7); A_(7.6, 'nhac_vui_3', 0.5)
A_(10.0, 'gio', 0.5); A_(12.2, 'cua-leng-keng', 0.5)
A_(13.0, 'vut', 0.8); A_(13.4, 'kim_loai_nhe_1', 0.6)
A_(14.7, 'sung-no', 1.0)
A_(16.5, 'dan-rit', 0.9); A_(17.3, 'vut', 0.6)
A_(19.0, 'sung-no', 0.7); A_(19.05, 'dam_2', 0.6); A_(19.4, 'dan-rit', 0.5)
A_(21.4, 'nhac_sax_4', 0.8); A_(21.5, 'tuyt-roi', 0.5)
A_(23.7, 'hoi_2', 0.5)
steps(26.7, 30.2, 0.17, 'buoc_go_3', 0.5); A_(26.7, 'tuyt-roi', 0.6); A_(28.0, 'vut', 0.6)
A_(30.4, 'vut', 0.8); A_(31.8, 'vut', 0.5)
A_(33.4, 'thud_2', 1.0); A_(33.45, 'dam_3', 0.6); A_(33.9, 'nhac_sax_9', 0.6)
A_(36.0, 'gio', 0.4); A_(36.2, 'hoi_1', 0.35); A_(37.6, 'hoi_3', 0.35)
A_(39.0, 'clink_4', 0.7); A_(39.1, 'nhac_vui_8', 0.55)
A_(42.5, 'nhac_vui_6', 0.7); A_(42.6, 'cua-leng-keng', 0.5)

def mix():
    out = np.zeros(int(DUR * SR) + SR, np.float32)
    for t, name, g in AUDIO:
        x = snd(name) * g; i = int(t * SR)
        out[i:i + len(x)] += x[:len(out) - i]
    peak = np.abs(out).max()
    out = out / max(1.0, peak / 0.92)
    wav = os.path.join(ROOT, 'output', 'cao-boi-clip.wav')
    with wave.open(wav, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
    return wav

def main():
    os.makedirs(os.path.join(ROOT, 'output'), exist_ok=True)
    wav = mix()
    out = OUT if not PREVIEW else OUT.replace('.mp4', '-preview.mp4')
    p = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                          '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        p.stdin.write(render(i / FPS).tobytes())
        if i % 150 == 0: print(f'khung {i}/{n}', flush=True)
    p.stdin.close(); p.wait()
    print('xong', out)

if __name__ == '__main__':
    if '--frames' in sys.argv:  # xuất vài khung để soát
        ts = [float(x) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        d = os.path.join(ROOT, 'output', 'cao-boi-khung'); os.makedirs(d, exist_ok=True)
        for t in ts: render(t).save(os.path.join(d, f'{t:05.1f}.png'))
    else:
        main()
