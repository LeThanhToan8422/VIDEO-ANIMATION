"""Chọn bản LoRA tốt nhất cho các câu làm lại: mỗi câu có nhiều bản <id>_<k>.wav (voice_lora_v1e6_retry_raw/voice). Whisper chép lại, so với lời gốc (độ khớp chữ, chữ thừa),
chọn bản tốt nhất; nếu tốt hơn bản hiện có trong báo cáo thì đổi tông theo vai (như ctk-lora-hau-ky.py) và ghi đè voice_lora_v1e6/<id>.wav, cập nhật bao-cao.json.
  .venv-tts/Scripts/python tools/ctk-chon-ban-lora.py ep03 voice_lora_v1e6_retry_raw voice_lora_v1e6"""
import difflib, glob, json, re, sys, importlib.util
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
ts = importlib.util.module_from_spec(importlib.util.spec_from_file_location("ts", ROOT / "tools" / "tang-toc.py")); ts.__spec__.loader.exec_module(ts)
SHIFT = {"ke": 0.0, "mehe": 6.0, "heoca": 3.5, "heohai": 5.0, "heout": 2.0, "soi": -3.0, "banrom": -5.0, "banxo": -0.5, "nhathau": 1.0, "kiemlam": -1.5}
D = ROOT / "episodes" / "chuyen-toi-ke" / sys.argv[1]; RETRY = sys.argv[2]; OUTD = sys.argv[3]
spec = {l["id"]: l for l in json.loads((D / "spec.json").read_text(encoding="utf-8"))["lines"]}
rep = json.loads((D / OUTD / "bao-cao.json").read_text(encoding="utf-8")); byid = {r["id"]: r for r in rep}
from faster_whisper import WhisperModel
W = WhisperModel("small", device="cpu", compute_type="int8", local_files_only=True); n = lambda t: re.sub(r"\W+", " ", t.lower()).split()
def asr(x, sr):
    y = resample_poly(x, 16000, sr).astype("float32"); return " ".join(s.text.strip() for s in W.transcribe(y, language="vi", beam_size=5)[0])
def shift(x, st):
    if abs(st) < 1e-6: return x
    p = 2 ** (st / 12); x = np.interp(np.arange(int(len(x) / p)) * p, np.arange(len(x)), x.astype(np.float64)); return ts.wsola(x, p, 24000)
ids = sorted({Path(f).stem.rsplit("_", 1)[0] for f in glob.glob(str(D / RETRY / "voice" / "*_*.wav"))}); better = same = 0
for lid in ids:
    ref = n(spec[lid]["text"].replace("*", "")); best = None
    for f in sorted(glob.glob(str(D / RETRY / "voice" / f"{lid}_*.wav"))):
        x, sr = sf.read(f, dtype="float32"); x = x if x.ndim == 1 else x.mean(1)
        if sr != 24000: x = resample_poly(x, 24000, sr).astype("float32"); sr = 24000
        hy = n(asr(x, sr)); r = difflib.SequenceMatcher(None, ref, hy).ratio(); extra = max(0, len(hy) - len(ref)); score = r - 0.05 * extra
        if best is None or score > best[0]: best = (score, r, extra, x, sr, f)
    old = byid[lid]; old_score = old["khop_lora"] - 0.05 * old.get("thua_chu", 0)
    if best[0] > old_score + 0.02:
        y = shift(best[3], SHIFT[spec[lid]["who"]]).astype("float32"); pk = float(np.abs(y).max()); y = y / pk * 0.9 if pk > 0 else y
        sf.write(D / OUTD / f"{lid}.wav", y, best[4], subtype="PCM_16"); old.update({"khop_lora": round(best[1], 2), "thua_chu": best[2], "chon": Path(best[5]).name}); better += 1
        print(lid, f"khớp {old_score:.2f} -> {best[0]:.2f}  ({Path(best[5]).name}, thừa {best[2]})", flush=True)
    else: same += 1; print(lid, f"giữ bản cũ ({old_score:.2f}); tốt nhất làm lại {best[0]:.2f}", flush=True)
(D / OUTD / "bao-cao.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
print("đổi", better, "câu; giữ cũ", same)
