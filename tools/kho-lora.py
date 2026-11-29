"""Thu gom câu GIỌNG GEMINI THẬT (kèm lời) của các tập đã làm vào kho dữ liệu huấn luyện LoRA: output/lora-data/{raw_audio,metadata.csv}.
Chạy sau mỗi lần tạo giọng Gemini (hoặc mỗi ngày). Chỉ lấy tập có voice/model.txt bắt đầu bằng "gemini" (KHÔNG lấy giọng LoRA / VieNeu). Trùng lời thì bỏ qua.
  python tools/kho-lora.py            # quét mọi tập, thêm clip mới, in tổng số phút
  python tools/kho-lora.py --seed output/lora-poc/dataset   # lần đầu: nạp bộ dữ liệu có sẵn
Rồi huấn luyện lại:  python tools/lora-kaggle.py push output/lora-data --epochs N   (N ≈ 25 khi ~4 phút, 10–15 khi ≥15 phút)."""
import re, shutil, sys
from pathlib import Path
import numpy as np, soundfile as sf
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "output" / "lora-data"; (OUT / "raw_audio").mkdir(parents=True, exist_ok=True)
norm = lambda s: re.sub(r"\W+", " ", s.lower()).strip()
meta = OUT / "metadata.csv"; rows = [l.rstrip("\n").split("|", 1) for l in meta.read_text(encoding="utf-8").splitlines() if "|" in l] if meta.exists() else []
seen = {norm(t) for _, t in rows}

def add(src, text, name):
    text = re.sub(r"\s+", " ", re.sub(r"\*", "", text)).strip(); k = norm(text)
    if len(text) < 8 or k in seen: return False
    x, sr = sf.read(src); x = x if x.ndim == 1 else x.mean(1); d = len(x) / sr
    if not 2.5 <= d <= 15 or float(np.sqrt((x ** 2).mean())) < 0.02: return False
    sf.write(OUT / "raw_audio" / f"{name}.wav", x.astype("float32"), sr, subtype="PCM_16"); rows.append([f"{name}.wav", text]); seen.add(k); return True

if "--seed" in sys.argv:
    s = Path(sys.argv[sys.argv.index("--seed") + 1]); n = 0
    for l in (s / "metadata.csv").read_text(encoding="utf-8").splitlines():
        f, t = l.split("|", 1)
        if norm(t) not in seen: shutil.copy2(s / "raw_audio" / f, OUT / "raw_audio" / f); rows.append([f, t]); seen.add(norm(t)); n += 1
    print("nạp", n, "clip từ", s)

new = 0
for epd in sorted((ROOT / "episodes").glob("*")):
    mt = epd / "voice" / "model.txt"
    if not mt.exists() or not mt.read_text().strip().startswith("gemini-3.8") or not (epd / "script.txt").exists(): continue
    if not (epd / "voice" / "da-kiem.txt").exists(): print("bỏ qua", epd.name, "(chưa có voice/da-kiem.txt: phải nghe lại đối chiếu lời trước khi cho LoRA học)"); continue
    lines = [l for l in epd.joinpath("script.txt").read_text(encoding="utf-8").splitlines() if re.match(r"^[a-z0-9]+ *(\(.*?\))? *:", l)]
    tong = ROOT / ".cache" / "giong" / epd.name / "tong"
    for i, l in enumerate(lines, 1):
        src = tong / f"{i:03d}.wav" if tong.exists() else epd / "voice" / f"{i:03d}.wav"
        loai = {int(x) for x in (epd / "voice" / "loai.txt").read_text().split()} if (epd / "voice" / "loai.txt").exists() else set()  # câu nghe lại không khớp lời → bỏ
        if i in loai: continue
        if src.exists() and add(src, l.split(":", 1)[1], f"{epd.name}-{i:03d}"): new += 1
meta.write_text("\n".join("|".join(r) for r in rows) + "\n", encoding="utf-8")
tot = sum(sf.info(OUT / "raw_audio" / r[0]).duration for r in rows)
print(f"thêm {new} clip mới · tổng {len(rows)} clip · {tot/60:.1f} phút  → {OUT}")
