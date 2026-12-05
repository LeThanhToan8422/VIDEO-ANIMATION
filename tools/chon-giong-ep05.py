"""Chọn bản đọc tốt nhất cho mỗi câu tập 5 bằng Whisper (khớp lời - 0.03*từ thừa; hoà thì lấy bản ngắn hơn).
Chạy bằng .venv-tts: PYTHONUTF8=1 .venv-tts/Scripts/python.exe tools/chon-giong-ep05.py
Ra: episodes/ep05/voice/<id>.wav + episodes/ep05/bao-cao-giong.json. Chỉ là kiểm gián tiếp bằng chép chữ, không nghe được âm thanh."""
import difflib, json, re, shutil, sys, unicodedata, wave
from pathlib import Path
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
D = Path(__file__).resolve().parent.parent / "episodes" / "ep05"
NUM = {"0": "không", "1": "một", "2": "hai", "3": "ba", "4": "bốn", "5": "năm", "6": "sáu", "7": "bảy", "8": "tám", "9": "chín"}
def norm(t):
    t = unicodedata.normalize("NFC", re.sub(r"\[[^\]]*\]", " ", t.lower()))
    t = re.sub(r"\b(\d)\b", lambda m: NUM[m.group(1)], t)
    return re.sub(r"[^\w\s]", " ", t).split()
def load(f):
    a, sr = sf.read(str(f), dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    n = int(len(a) * 16000 / sr); return np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype("float32")
def dur(f):
    with wave.open(str(f)) as w: return w.getnframes() / w.getframerate()
lines = []
for l in (D / "thoai.txt").read_text(encoding="utf-8").splitlines():
    if l.strip() and not l.startswith("#"): i, r, t = l.split("|", 2); lines.append((i, r, t))
m = WhisperModel("small", device="cpu", compute_type="int8")
(D / "voice").mkdir(exist_ok=True); rep = {}
for n, (i, r, t) in enumerate(lines, 1):
    ref = norm(t); best = None; takes = []
    for k in (1, 2, 3):
        f = D / "voice_raw" / f"{i}_k{k}.wav"
        if not f.exists(): continue
        seg, _ = m.transcribe(load(f), language="vi", beam_size=3); txt = " ".join(x.text.strip() for x in seg); hyp = norm(txt)
        r_ = difflib.SequenceMatcher(None, ref, hyp).ratio(); score = r_ - 0.03 * max(0, len(hyp) - len(ref)); d = dur(f)
        takes.append({"k": k, "khop": round(r_, 3), "dai": round(d, 2), "chu": txt}); key = (score, -d)
        if best is None or key > best[0]: best = (key, k, f)
    shutil.copy(best[2], D / "voice" / f"{i}.wav")
    b = [x for x in takes if x["k"] == best[1]][0]; rep[i] = {"vai": r, "loi": t, "chon": best[1], "khop": b["khop"], "dai": b["dai"], "chu": b["chu"], "cac_ban": takes}
    print(f"{n}/{len(lines)} {i} {r} k{best[1]} khop={b['khop']:.2f} {b['dai']:.1f}s", flush=True)
(D / "bao-cao-giong.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
tot = sum(v["dai"] for v in rep.values()); print("XONG. tong thoai", round(tot / 60, 1), "phut; khop<0.85:", [k for k, v in rep.items() if v["khop"] < 0.85])
