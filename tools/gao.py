"""Biến câu hét/cãi nhau thành tiếng GÀO có kịch tính (chạy SAU tong-cau.py): python tools/gao.py <tập> [--mach 0.12] [--meo 3.0] [--toc 1.08]
Áp cho các câu có `shout` (hoặc `het`) trong ngoặc; có CẢ `het, shout` = mạnh gấp đôi:
  1. ngữ điệu: cao độ dâng theo độ to (chỗ nhấn giọng lên cao như người cãi thật), kèm run nhẹ khi gào
  2. nén + méo mềm (tanh) cho tiếng "rách cổ", rồi tăng nhẹ dải 2–4 kHz cho gắt
  3. tăng tốc (chỉ phần tốc độ), giữ độ dài hợp lý
Bản gốc (sau tong-cau) lưu ở .cache/giong/<tập>/gao/, chạy lại bao nhiêu lần cũng được."""
import sys, re, shutil, pathlib, importlib.util, numpy as np, soundfile as sf
from scipy import signal
ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('tt', ROOT / 'tools' / 'tang-toc.py'); tt = importlib.util.module_from_spec(spec); spec.loader.exec_module(tt)

def arg(name, d):
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else d

def envelope(x, sr, ms=40):
    w = max(1, int(sr * ms / 1000)); e = np.sqrt(np.convolve(x * x, np.ones(w) / w, mode='same'))
    e = e / (np.percentile(e, 98) + 1e-9); return np.clip(e, 0, 1.3)

def gao(x, sr, k, mach, meo, toc):
    # 1) ngữ điệu: hệ số cao độ theo độ to (+ run khi gào), tích phân thành bản đồ thời gian rồi nội suy
    e = envelope(x, sr); t = np.arange(len(x)) / sr
    p = 1 + mach * k * e + 0.012 * k * np.sin(2 * np.pi * 7.5 * t) * e
    pos = np.cumsum(1.0 / p); y = np.interp(np.arange(int(pos[-1])), pos, x)   # mẫu i nằm ở thời điểm pos[i] của bản ra
    # 2) nén + méo mềm + gắt
    y = y / (np.max(np.abs(y)) + 1e-9); d = meo * k; y = np.tanh(d * y) / np.tanh(d)
    b, a = signal.butter(2, [2000 / (sr / 2), 4200 / (sr / 2)], btype='band'); y = y + 0.35 * k * signal.lfilter(b, a, y)
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.92
    # 3) tốc độ: bù lại độ dài do đổi cao độ rồi tăng tốc theo toc
    r = toc * len(y) / len(x)                    # giống tong-cau: độ dài đích = độ dài gốc / toc
    if abs(r - 1) > 0.01: y = tt.wsola(y, r, sr)
    return y

def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ep = sys.argv[1]; d = ROOT / 'episodes' / ep; bak = ROOT / '.cache' / 'giong' / ep / 'gao'; bak.mkdir(parents=True, exist_ok=True)
    mach, meo, toc = arg('--mach', 0.12), arg('--meo', 3.0), arg('--toc', 1.08)
    lines = [l for l in open(d / 'script.txt', encoding='utf-8') if re.match(r'^[a-z0-9]+ *(\(.*?\))? *:', l)]
    for i, l in enumerate(lines, 1):
        m = re.match(r'^([a-z0-9]+) *(?:\((.*?)\))? *:', l); par = m.group(2) or ''
        f = d / 'voice' / f'{i:03d}.wav'; o = bak / f.name
        if not f.exists(): continue
        if not o.exists(): shutil.copy2(f, o)
        shutil.copy2(o, f)                                        # luôn xuất phát từ bản sau tong-cau
        tg = [x.strip() for x in par.split(',')]; k = 2.0 if ('het' in tg and 'shout' in tg) else 1.0 if ('shout' in tg or 'het' in tg) else 0.0
        if k == 0: continue
        x, sr = sf.read(f); x = (x if x.ndim == 1 else x.mean(1)).astype(np.float64)
        y = gao(x, sr, k, mach, meo, toc * (1.06 if k > 1 else 1.0))
        sf.write(f, y.astype(np.float32), sr, subtype='PCM_16'); print(f'{i:02d} {m.group(1):8s} gào×{k:g}  {len(x)/sr:.1f}s → {len(y)/sr:.1f}s')

if __name__ == '__main__': main()
