"""Cắt khoảng lặng thừa trong giọng đọc của một tập: hai đầu câu chỉ giữ ~0.12s, khoảng ngừng giữa câu dài quá thì rút ngắn.
Gemini đọc cả cụm rồi cắt theo khoảng ngừng 1s giữa các câu → mỗi câu thường dính 1–2s im lặng, làm phim dài và nhịp hài bị chậm.
Bản gốc sao lưu ở .cache/giong/<tập>/goc/ (chạy lại sẽ cắt từ bản gốc, không cắt chồng).

Dùng:  .venv-tts/Scripts/python tools/cat-lang.py <tên-tập> [--dau 0.12] [--giua 0.8] [--con 0.6]
"""
import shutil, sys
from pathlib import Path
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent


def arg(name, d):
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else d


def main():
    ep = sys.argv[1]
    keep, maxgap, newgap = arg("--dau", 0.12), arg("--giua", 0.8), arg("--con", 0.6)
    vdir = ROOT / "episodes" / ep / "voice"; bak = ROOT / ".cache" / "giong" / ep / "goc"; bak.mkdir(parents=True, exist_ok=True)
    before = after = 0.0
    for f in sorted(vdir.glob("*.wav")):
        src = bak / f.name
        if not src.exists(): shutil.copy2(f, src)
        a, sr = sf.read(src); mono = a if a.ndim == 1 else a.mean(1)
        w = int(sr * 0.02); n = len(mono) // w
        e = np.array([np.sqrt((mono[i * w:(i + 1) * w] ** 2).mean()) for i in range(n)])
        thr = max(0.008, 0.06 * e.max())
        on = np.where(e > thr)[0]
        if not len(on): continue
        s0, s1 = max(0, on[0] * w - int(keep * sr)), min(len(a), (on[-1] + 1) * w + int(keep * sr))
        # rút ngắn các khoảng lặng dài giữa câu
        segs = []; cur = s0
        quiet = e <= thr; k = on[0]
        while k <= on[-1]:
            if quiet[k]:
                j = k
                while j <= on[-1] and quiet[j]: j += 1
                if (j - k) * w > maxgap * sr:
                    cut0 = k * w + int(newgap * sr / 2); cut1 = j * w - int(newgap * sr / 2)
                    segs.append((cur, cut0)); cur = cut1
                k = j
            else: k += 1
        segs.append((cur, s1))
        b = np.concatenate([a[x:y] for x, y in segs if y > x])
        fade = min(len(b) // 4, int(0.01 * sr))
        if fade:
            r = np.linspace(0, 1, fade); b[:fade] = (b[:fade].T * r).T; b[-fade:] = (b[-fade:].T * r[::-1]).T
        sf.write(f, b, sr)
        before += len(a) / sr; after += len(b) / sr
    print(f"{ep}: {before:.0f}s → {after:.0f}s (bớt {before - after:.0f}s)")


if __name__ == "__main__":
    main()
