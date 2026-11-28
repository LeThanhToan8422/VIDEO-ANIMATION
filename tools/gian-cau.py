"""Chèn khoảng lặng vào giữa một câu thoại đã lồng giọng, để hình kịp diễn từng việc được kể.
Ví dụ "tôi lau nhà, tưới cây, đấm lưng" đọc quá nhanh thì mỗi việc chỉ hiện 0,5 giây.

Dùng:
  gian-cau.py <tập> <số câu>                     → in ra các chỗ ngừng tự nhiên (giây)
  gian-cau.py <tập> <số câu> 1.40:0.6,1.85:0.6   → chèn 0.6 giây lặng tại 1.40 và 1.85 giây

Bản trước khi chèn được giữ ở .cache/giong/<tập>/gian/ (khác goc/ của cat-lang và cham/ của tang-toc). Mỗi lần chạy đều làm lại từ bản gốc, nên chạy lại không bị chèn chồng.
Sau đó hẹn giờ hình bằng `> @+giây lệnh`, tính theo mốc của file MỚI (script in ra các mốc).
"""
import shutil, sys, wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def pauses(x, sr):
    hop = int(sr * 0.01)
    e = np.array([np.sqrt((x[k:k + hop].astype(float) ** 2).mean()) for k in range(0, len(x) - hop, hop)])
    q, runs, s = e < e.max() * 0.06, [], None
    for k, v in enumerate(q):
        if v and s is None: s = k
        if not v and s is not None:
            if k - s >= 6 and s > 0: runs.append((s / 100, k / 100))
            s = None
    return runs


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ep, idx = sys.argv[1], int(sys.argv[2])
    f = ROOT / "episodes" / ep / "voice" / f"{idx:03d}.wav"
    bak = ROOT / ".cache" / "giong" / ep / "gian" / f.name
    src = bak if bak.exists() else f
    with wave.open(str(src)) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    if len(sys.argv) < 4:
        print(f"{f.name}: {len(x) / sr:.2f}s · chỗ ngừng:", ", ".join(f"{a:.2f}–{b:.2f}" for a, b in pauses(x, sr)))
        return
    bak.parent.mkdir(parents=True, exist_ok=True)
    if not bak.exists(): shutil.copy2(f, bak)
    ins = sorted((float(a), float(b)) for a, b in (p.split(":") for p in sys.argv[3].split(",")))
    out, last, shift = [], 0, 0.0
    for at, pad in ins:
        k = int(at * sr); out += [x[last:k], np.zeros(int(pad * sr), np.int16)]; last = k
        print(f"  chèn {pad:.2f}s tại {at:.2f}s (mốc mới {at + shift:.2f}–{at + shift + pad:.2f})"); shift += pad
    out.append(x[last:])
    y = np.concatenate(out)
    with wave.open(str(f), "wb") as w:
        w.setnchannels(ch); w.setsampwidth(sw); w.setframerate(sr); w.writeframes(y.tobytes())
    print(f"{f.name}: {len(x) / sr:.2f}s → {len(y) / sr:.2f}s")


if __name__ == "__main__":
    main()
