"""So sánh Gemini 3.1 TTS (có chỉ dẫn cảm xúc) với clip 3.8 đã có trong kho cho CÙNG câu. Không dùng lượt 3.8.
Ra: output/so-sanh-31-38/<tên>_38.wav (kho, đã nâng tông) và <tên>_31.wav (xử lý cùng công thức: Fenrir, x1.12, +2 nửa cung)."""
import importlib.util, shutil, sys
from pathlib import Path
import numpy as np, soundfile as sf
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
def load(n, f):
    s = importlib.util.spec_from_file_location(n, ROOT / "tools" / f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
tg, ts = load("tg", "tao-giong.py"), load("ts", "tang-toc.py")
OUT = ROOT / "output" / "so-sanh-31-38"; MODEL = "gemini-3.1-flash-tts-preview"
rows = {l.split("|", 1)[0]: l.split("|", 1)[1] for l in (ROOT / "output/lora-data/metadata.csv").read_text(encoding="utf-8").splitlines() if "|" in l}
EMO = {"gian07": "furious, shouting", "soc01": "shocked, panicked", "khinh16": "contemptuous, sarcastic", "so10": "terrified, trembling",
       "ngu25": "sleepy, dragging the words", "tham28": "greedy, whispering with excitement"}
for k, emo in EMO.items():
    name = f"cm_{k}.wav"; text = rows[name]
    shutil.copy(ROOT / "output/lora-data/raw_audio" / name, OUT / f"{k}_38.wav")
    try: raw = tg.gemini_synth(f"Say in a lively deep male Vietnamese comedy storyteller voice, {emo}: {text}", "Fenrir", MODEL)
    except Exception as e: print("✗", k, str(e)[:120]); continue
    raw = tg.normalize(tg.squeeze_silence(raw)); x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768
    p = 2 ** (2 / 12); x = np.interp(np.arange(int(len(x) / p)) * p, np.arange(len(x)), x); y = ts.wsola(x, 1.12 / p, tg.SR)
    sf.write(OUT / f"{k}_31.wav", y.astype("float32"), tg.SR, subtype="PCM_16")
    print("✔", k, f"3.8={sf.info(OUT / f'{k}_38.wav').duration:.1f}s 3.1={len(y) / tg.SR:.1f}s", text[:50], flush=True)
