"""Hậu kỳ NHẤN NHÁ cho giọng đã có (không gọi API, không tốn lượt): tự dò từ bằng whisper cục bộ rồi
  - thêm quãng nghỉ ở dấu câu (… , . ! ?) nếu chỗ đó đang nghỉ quá ngắn,
  - nhấn từ cuối câu kết thúc bằng ! hoặc ? và từ sau dấu … (to hơn ~2,5 dB, cao hơn ~1 nửa cung, mượt hai đầu),
  - chỉnh tốc độ theo `tone` (buồn ngủ/chậm → chậm 8%, hét/hoảng/hào hứng → nhanh 5%).
Giữ nguyên file gốc: ra episodes/chuyen-toi-ke/<tập>/voice_hk/<id>.wav, in số đo trước/sau.
  .venv-tts/Scripts/python tools/ctk-nhan-nha.py ep01 [--ids 001,014] [--manh 1.0]   (--manh: hệ số 0..2 cho mức nhấn/nghỉ)
Lưu ý: chỉ dựa vào dấu câu và tone nên là luật thô, chưa nghe bằng tai; so A/B với voice/ rồi mới dùng."""
import difflib, json, re, sys, importlib.util
from pathlib import Path
import numpy as np, soundfile as sf, librosa
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
ts = importlib.util.module_from_spec(importlib.util.spec_from_file_location("ts", ROOT / "tools" / "tang-toc.py")); ts.__spec__.loader.exec_module(ts)
norm = lambda s: re.sub(r"\W+", "", s.lower())
PAUSE = {"…": 0.30, "...": 0.30, ",": 0.06, ".": 0.12, "!": 0.10, "?": 0.10}
_W = None
def words(x, sr):
    global _W
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    if _W is None: _W = WhisperModel("small", device="cpu", compute_type="int8", local_files_only=True)
    y = resample_poly(x, 16000, sr).astype("float32"); seg, _ = _W.transcribe(y, language="vi", beam_size=5, word_timestamps=True)
    return [(w.word.strip(), w.start, w.end) for s in seg for w in s.words]
def rate_for(tone):
    t = tone.lower()
    if re.search(r"sleep|tired|slow|drag|bored|sigh|weary|unhurried", t): return 0.92
    if re.search(r"shout|furious|panic|excited|scream|rush|yell|frantic|loud", t): return 1.05
    return 1.0
def fade(a, n):
    n = min(n, len(a) // 2); a = a.copy()
    if n: a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
    return a
def metrics(x, sr):
    f0, _, _ = librosa.pyin(x, fmin=80, fmax=450, sr=sr, frame_length=2048); f = f0[~np.isnan(f0)]
    hop = int(sr * .02); env = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x) - hop, hop)]); on = env > max(.02, env.max() * .08)
    return (len(x) / sr, float(np.percentile(12 * np.log2(f / np.median(f)), 95) - np.percentile(12 * np.log2(f / np.median(f)), 5)) if len(f) > 10 else 0.0, float(np.std(20 * np.log10(env[on] + 1e-6))))
def xu_ly(x, sr, text, tone, manh):
    toks = [(re.sub(r"[^\w]", "", t), re.search(r"(…|\.\.\.|[,.!?])\W*$", t)) for t in text.split()]
    toks = [(w, m.group(1) if m else "") for w, m in toks if w]
    W = words(x, sr); a = [norm(w) for w, _ in toks]; b = [norm(w[0]) for w in W]
    m = difflib.SequenceMatcher(None, a, b, autojunk=False); pair = {}
    for blk in m.get_matching_blocks():
        for k in range(blk.size): pair[blk.a + k] = blk.b + k
    if len(pair) < max(2, len(a) * 0.5): return None, "ít từ khớp, bỏ qua"
    out, pos, nbump, npause = [], 0, 0, 0; prev_ell = False
    for i in range(len(toks)):
        if i not in pair: continue
        _, st, en = W[pair[i]]; punct = toks[i][1]; s0, e0 = int(st * sr), int(en * sr)
        out.append(x[pos:s0]); seg = x[s0:e0]
        if (punct in ("!", "?") or prev_ell) and manh > 0 and len(seg) > sr * 0.08:
            ps = librosa.effects.pitch_shift(seg, sr=sr, n_steps=1.0 * manh); seg = ps[:len(seg)] * 10 ** (2.5 * manh / 20); nbump += 1
        out.append(seg); pos = e0; prev_ell = punct in ("…", "...")
        nxt = pair.get(i + 1); gap = (W[nxt][1] - en) if nxt is not None else 0.4; want = PAUSE.get(punct, 0) * manh
        if want > gap + 0.02: out.append(np.zeros(int((want - max(gap, 0)) * sr), dtype=x.dtype)); npause += 1
    out.append(x[pos:]); y = np.concatenate(out); y = np.clip(y, -1, 1)
    r = rate_for(tone)
    if r != 1.0: y = ts.wsola(y.astype(np.float64), r, sr).astype("float32")
    return y, f"nhấn {nbump} từ, thêm {npause} quãng nghỉ, tốc độ ×{r}"
if __name__ == "__main__":
    ep = sys.argv[1]; D = ROOT / "episodes" / "chuyen-toi-ke" / ep; ids = None; manh = 1.0
    if "--ids" in sys.argv: ids = set(sys.argv[sys.argv.index("--ids") + 1].split(","))
    if "--manh" in sys.argv: manh = float(sys.argv[sys.argv.index("--manh") + 1])
    spec = json.loads((D / "spec.json").read_text(encoding="utf-8")); (D / "voice_hk").mkdir(exist_ok=True)
    for l in spec["lines"]:
        if ids and l["id"] not in ids: continue
        x, sr = sf.read(D / "voice" / f"{l['id']}.wav", dtype="float32"); x = x if x.ndim == 1 else x.mean(1)
        y, note = xu_ly(x, sr, l["text"], l.get("tone", ""), manh)
        if y is None: sf.write(D / "voice_hk" / f"{l['id']}.wav", x, sr, subtype="PCM_16"); print(l["id"], l["who"], note); continue
        sf.write(D / "voice_hk" / f"{l['id']}.wav", y, sr, subtype="PCM_16"); a, b = metrics(x, sr), metrics(y, sr)
        print(l["id"], l["who"], note, f"| dài {a[0]:.1f}→{b[0]:.1f}s, cao-độ {a[1]:.1f}→{b[1]:.1f}st, to-nhỏ {a[2]:.1f}→{b[2]:.1f}dB | {l['text'][:40]}", flush=True)
