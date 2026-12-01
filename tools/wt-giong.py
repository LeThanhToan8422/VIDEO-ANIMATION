"""WEIRD TOWN: tạo giọng thoại bằng GIỌNG KÊNH (bản 3: Gemini Fenrir hyper-dynamic, ×1.12, +2 nửa cung) rồi chỉnh cao độ riêng từng vai.
  python tools/wt-giong.py [bob|shadow|grumpy|beep ...]    -> .cache/wt-giong/<vai>.wav (thô) và output/wt/giong/<vai>.wav (đã xử lý)
Quy tắc dự án: một giọng cho mọi vai, phân biệt bằng cao độ; mỗi câu một lượt gọi; nếu Gemini 3.8 hết lượt thì dùng model dự phòng CÙNG Gemini."""
import importlib.util, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent


def load(name, file):
    sp = importlib.util.spec_from_file_location(name, ROOT / "tools" / file); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


G = load("taogiong", "tao-giong.py"); T = load("tangtoc", "tang-toc.py")
STYLE = "You are a hyper-dynamic Vietnamese YouTuber comedy storyteller with a deep male voice: big pitch swoops, hitting key words, sudden shouts, flat deadpan punchlines, natural northern Vietnamese accent"
LINES = {   # vai: (câu thoại, cách đọc, nửa cung thêm so với bản 3)
    "bob": ("Đứng yên! À khoan, tôi cũng đứng yên luôn.", "bold and proud, then suddenly sheepish and confused", 0),
    "shadow": ("Hoàn hảo. Không ai nhìn thấy tôi. À, có người nhìn thấy tôi rồi.", "sly and whispering, then caught off guard", -2),
    "grumpy": ("Hừ. Không bán. Đóng cửa!", "grumpy, flat deadpan, then a sudden angry shout", -4),
    "beep": ("Đang xử lý. Không hiểu. Nhưng vui!", "cheerful and naive, like a little robot", 6),
}
MODELS = G.MODELS


def synth(text, note):
    prompts = [f"{STYLE}, read exactly these words and add nothing, {note}: {text}", f"Say in a lively Vietnamese comedy voice, {note}: {text}", f"Đọc to bằng giọng hài hước, {note}: {text}"]   # Gemini đôi khi không trả audio với một cách nói → thử cách khác
    last = None
    for model in MODELS:
        for k, prompt in enumerate(prompts):
            try:
                print(f"    model {model} (cách {k + 1}) …", flush=True); return model, G.gemini_synth(prompt, "Fenrir", model)
            except G.DailyQuota as e: last = e; print(f"    hết lượt {model}", flush=True); break
            except RuntimeError as e: last = e; print("    lỗi:", str(e)[:100], flush=True)
    raise SystemExit(f"Gemini hết lượt/lỗi: {last}")


def pitch_speed(x, sr, rate, semi):
    p = 2 ** (semi / 12); n = int(len(x) / p); x = np.interp(np.arange(n) * p, np.arange(len(x)), x)
    return T.wsola(x, rate / p, sr) if abs(rate / p - 1) > .01 else x


if __name__ == "__main__":
    roles = [a for a in sys.argv[1:] if a in LINES] or list(LINES)
    raw_dir = ROOT / ".cache/wt-giong"; out_dir = ROOT / "output/wt/giong"; raw_dir.mkdir(parents=True, exist_ok=True); out_dir.mkdir(parents=True, exist_ok=True)
    for r in roles:
        text, note, extra = LINES[r]; raw = raw_dir / f"{r}.wav"
        if not raw.exists():
            print(f"{r}: {text}", flush=True); model, pcm = synth(text, note)
            G.wav_write(raw, G.normalize(pcm)); (raw_dir / f"{r}.model.txt").write_text(model); time.sleep(2)
        x, sr = sf.read(raw); x = (x if x.ndim == 1 else x.mean(1)).astype(np.float64)
        y = pitch_speed(x, sr, 1.12, 2 + extra)                      # bản 3 (×1.12, +2 nửa cung) + cao độ riêng vai
        y = y / max(1e-9, np.abs(y).max()) * .9
        sf.write(out_dir / f"{r}.wav", y.astype(np.float32), sr, subtype="PCM_16")
        print(f"  -> {r}.wav  {len(x) / sr:.2f}s → {len(y) / sr:.2f}s  (+{2 + extra} nửa cung)")
