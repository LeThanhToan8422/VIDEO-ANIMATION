"""Chỉnh TÔNG và TỐC ĐỘ từng câu từ MỘT giọng duy nhất (gây hài bằng lên/xuống tông).
Dùng: tong-cau.py <tập>  — đọc script.txt: tong+N / tong-N (nửa cung) và toc1.15 trong ngoặc từng câu, cộng với mức nền theo vai (BASE).
Bản gốc (sau cat-lang) lưu ở .cache/giong/<tập>/tong/. Chạy lại bao nhiêu lần cũng được (luôn xuất phát từ bản gốc)."""
import sys, re, shutil, pathlib, importlib.util, numpy as np, soundfile as sf
ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('tt', ROOT / 'tools' / 'tang-toc.py'); tt = importlib.util.module_from_spec(spec); spec.loader.exec_module(tt)
BASE = {'giongke': (0.0, 1.0), 'soi': (-2.0, 0.97), 'heoca': (2.0, 1.05), 'heohai': (1.0, 1.02), 'heout': (4.0, 1.05), 'mam': (2.0, 1.03), 'tex': (0.0, 1.0), 'ngua': (-1.0, 1.0), 'batam': (3.0, 1.03), 'lao': (-2.0, 0.97), 'bacco': (4.0, 1.0)}  # (nửa cung, tốc độ) nền theo vai

def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ep = sys.argv[1]; d = ROOT / 'episodes' / ep; bak = ROOT / '.cache' / 'giong' / ep / 'tong'; bak.mkdir(parents=True, exist_ok=True)
    lines = [l for l in open(d / 'script.txt', encoding='utf-8') if re.match(r'^[a-z0-9]+ *(\(.*?\))? *:', l)]
    for i, l in enumerate(lines, 1):
        m = re.match(r'^([a-z0-9]+) *(?:\((.*?)\))? *:', l); role = m.group(1); par = m.group(2) or ''
        semi, rate = BASE.get(role, (0.0, 1.0))
        a = re.search(r'tong([+-]?[\d.]+)', par); b = re.search(r'toc([\d.]+)', par)
        if a: semi += float(a.group(1))
        if b: rate *= float(b.group(1))
        f = d / 'voice' / f'{i:03d}.wav'; o = bak / f.name
        if not f.exists(): print(f'{i:02d} {role}: CHƯA CÓ GIỌNG, bỏ qua'); continue
        if not o.exists(): shutil.copy2(f, o)
        x, sr = sf.read(o); x = (x if x.ndim == 1 else x.mean(1)).astype(np.float64)
        p = 2 ** (semi / 12); n = int(len(x) / p); y = np.interp(np.arange(n) * p, np.arange(len(x)), x)   # đổi cao độ (đọc nhanh/chậm p lần)
        r = rate / p
        if abs(r - 1) > 0.01: y = tt.wsola(y, r, sr)                                                         # bù lại về tốc độ mong muốn
        sf.write(f, y.astype(np.float32), sr, subtype='PCM_16'); print(f'{i:02d} {role:8s} {semi:+.1f}st ×{rate:.2f}  {len(x)/sr:.1f}s → {len(y)/sr:.1f}s')

if __name__ == '__main__': main()
