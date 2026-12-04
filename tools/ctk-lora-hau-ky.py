"""Sau khi pull giọng LoRA của một tập (voice_lora_raw/voice/*.wav): đổi tông theo vai -> voice_lora/<id>.wav, rồi đo (whisper cục bộ + số đo) so với voice/ (Gemini).
  .venv-tts/Scripts/python tools/ctk-lora-hau-ky.py ep01   -> in bảng và ghi voice_lora/bao-cao.json"""
import difflib, json, re, sys, importlib.util
from pathlib import Path
import numpy as np, soundfile as sf, librosa
from scipy.signal import resample_poly
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
ts = importlib.util.module_from_spec(importlib.util.spec_from_file_location("ts", ROOT / "tools" / "tang-toc.py")); ts.__spec__.loader.exec_module(ts)
SHIFT = {"ke": 0.0, "ti": 4.0, "soi": -1.5, "ba": 3.0, "me": 5.0}   # nửa cung, giữ nguyên thời lượng
if sys.argv[1] == "ep03": SHIFT = {"ke": 0.0, "mehe": 6.0, "heoca": 3.5, "heohai": 5.0, "heout": 2.0, "soi": -3.0, "banrom": -5.0, "banxo": -0.5, "nhathau": 1.0, "kiemlam": -1.5}
D = ROOT / "episodes" / "chuyen-toi-ke" / sys.argv[1]; RAWD = sys.argv[2] if len(sys.argv) > 2 else "voice_lora_raw"; OUTD = sys.argv[3] if len(sys.argv) > 3 else "voice_lora"; (D / OUTD).mkdir(exist_ok=True)   # tham số tuỳ chọn: thư mục thô, thư mục ra
spec = json.loads((D / "spec.json").read_text(encoding="utf-8"))
from faster_whisper import WhisperModel
W = WhisperModel("small", device="cpu", compute_type="int8", local_files_only=True); n = lambda t: re.sub(r"\W+", " ", t.lower()).split()
def shift(x, st):
    if abs(st) < 1e-6: return x
    p = 2 ** (st / 12); x = np.interp(np.arange(int(len(x) * p)) * (1 / p) if False else np.arange(int(len(x) / p)) * p, np.arange(len(x)), x.astype(np.float64)); return ts.wsola(x, p, 24000)
def asr(x, sr):
    y = resample_poly(x, 16000, sr).astype("float32"); return " ".join(s.text.strip() for s in W.transcribe(y, language="vi", beam_size=5)[0])
rows = []
for l in spec["lines"]:
    x, sr = sf.read(D / RAWD / "voice" / f"{l['id']}.wav", dtype="float32"); x = x if x.ndim == 1 else x.mean(1)
    if sr != 24000: x = resample_poly(x, 24000, sr).astype("float32"); sr = 24000
    y = shift(x, SHIFT[l["who"]]).astype("float32"); pk = float(np.abs(y).max()); y = y / pk * 0.9 if pk > 0 else y
    sf.write(D / OUTD / f"{l['id']}.wav", y, sr, subtype="PCM_16")
    gp = D / "voice" / f"{l['id']}.wav"
    g, gsr = sf.read(gp, dtype="float32") if gp.exists() else (np.zeros(24000, dtype="float32"), 24000)   # chưa có giọng Gemini cho câu này (hạn mức) -> bỏ so sánh
    t = l["text"].replace("*", ""); hy = asr(y, sr); hg = asr(g, gsr)
    r = difflib.SequenceMatcher(None, n(t), n(hy)).ratio(); rg = difflib.SequenceMatcher(None, n(t), n(hg)).ratio()
    extra = max(0, len(n(hy)) - len(n(t)))
    rows.append({"id": l["id"], "who": l["who"], "text": t, "lora": hy, "khop_lora": round(r, 2), "khop_gemini": round(rg, 2), "dai_lora": round(len(y) / sr, 1), "dai_gemini": round(len(g) / gsr, 1), "thua_chu": extra})
    print(l["id"], l["who"], f"lora {r:.2f} gemini {rg:.2f} dài {len(y)/sr:.1f}/{len(g)/gsr:.1f}s thừa {extra}", flush=True)
(D / OUTD / "bao-cao.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
