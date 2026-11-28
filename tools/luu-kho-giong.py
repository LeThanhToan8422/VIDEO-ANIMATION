"""Lưu giọng Gemini của một tập đã làm xong vào KHO GIỌNG để VieNeu nhái lại ở các tập sau (đọc câu MỚI bằng đúng giọng nhân vật).
Mỗi nhân vật một thư mục, clip đặt tên theo cảm xúc: episodes/kho-giong/<nhân vật>/<cảm xúc>-<tập>-<số câu>.wav
Chỉ giữ clip làm mẫu tốt: dài 1.8–9s, rõ tiếng, hai đầu không bị cắt giữa tiếng nói. Chạy lại nhiều tập → kho càng nhiều "màu giọng".

Dùng:  .venv-tts/Scripts/python tools/luu-kho-giong.py <tên-tập>
Cảm xúc: HET (câu shout), THITHAM (câu whisper), còn lại theo biểu cảm trong kịch bản (smug, angry, sleeping...), không ghi = neutral.
"""
import json, shutil, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
KHO = ROOT / "episodes" / "kho-giong"


def good(f):
    a, sr = sf.read(str(f)); a = a if a.ndim == 1 else a.mean(1)
    d, rms = len(a) / sr, float(np.sqrt((a ** 2).mean()))
    w = int(sr * 0.03)
    edge = max(np.sqrt((a[:w] ** 2).mean()), np.sqrt((a[-w:] ** 2).mean()))
    return 1.8 <= d <= 9 and rms > 0.03 and edge < 0.05, d


def main():
    ep = sys.argv[1]
    epd = ROOT / "episodes" / ep
    tmp = ROOT / ".cache" / "giong" / ep / "lines.json"; tmp.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["node", str(ROOT / "tools" / "xuat-cau-thoai.mjs"), ep, str(tmp)], check=True, capture_output=True)
    lines = json.loads(tmp.read_text(encoding="utf-8"))
    cfg = json.loads((epd / "giong.json").read_text(encoding="utf-8"))["vai"] if (epd / "giong.json").exists() else {}
    man_f = KHO / "manifest.json"; KHO.mkdir(parents=True, exist_ok=True)
    man = json.loads(man_f.read_text(encoding="utf-8")) if man_f.exists() else []
    man = [m for m in man if m["ep"] != ep]  # chạy lại cùng tập: thay mục cũ
    for old in KHO.glob(f"*/*-{ep}-*.wav"): old.unlink()
    kept = skipped = 0; per = {}
    for l in lines:
        src = next((p for p in (epd / "voice" / f"{l['idx']:03d}.wav",) if p.exists()), None)
        if not src: continue
        ok, d = good(src)
        if not ok: skipped += 1; continue
        emo = "HET" if l["loud"] > 0 else "THITHAM" if l["loud"] < 0 else (l["expr"] or "neutral")
        out = KHO / l["char"] / f"{emo}-{ep}-{l['idx']:03d}.wav"; out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, out)
        man.append({"file": str(out.relative_to(KHO)).replace("\\", "/"), "char": l["char"], "emo": emo, "text": l["text"], "ep": ep,
                    "idx": l["idx"], "sec": round(d, 2), "gemini": cfg.get(l["char"], {}).get("gemini")})
        kept += 1; per.setdefault(l["char"], set()).add(emo)
    man_f.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{ep}: lưu {kept} clip, bỏ {skipped} clip không đạt")
    for c, es in sorted(per.items()): print(f"  {c}: {len(es)} cảm xúc — {', '.join(sorted(es))}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
