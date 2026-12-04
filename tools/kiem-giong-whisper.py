"""Chép chữ (faster-whisper small) các file giọng thử và so với câu gốc: python tools/kiem-giong-whisper.py <thư mục voice>
Chạy bằng .venv-tts. Chỉ là kiểm gián tiếp: không thay được tai người nghe."""
import difflib, re, sys, unicodedata, wave
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib.util
s = importlib.util.spec_from_file_location("tg", Path(__file__).resolve().parent / "thu-giong-ep01.py"); tg = importlib.util.module_from_spec(s); s.loader.exec_module(tg)
from faster_whisper import WhisperModel
def norm(t):
    t = unicodedata.normalize("NFC", re.sub(r"\[[^\]]*\]", " ", t.lower())); return re.sub(r"[^\w\s]", " ", t).split()
import numpy as np, soundfile as sf
def load(f):
    a, sr = sf.read(str(f), dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    n = int(len(a) * 16000 / sr); return np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype("float32")
m = WhisperModel("small", device="cpu", compute_type="int8")
for f in sorted(Path(sys.argv[1]).glob("*.wav")):
    role = f.stem.split("__")[0]
    with wave.open(str(f)) as w: dur = w.getnframes() / w.getframerate()
    seg, _ = m.transcribe(load(f), language="vi", beam_size=3)
    txt = " ".join(x.text.strip() for x in seg)
    r = difflib.SequenceMatcher(None, norm(tg.LINES[role]), norm(txt)).ratio()
    print(f"{f.stem:28s} {dur:5.1f}s khop={r:.2f} | {txt[:110]}")
