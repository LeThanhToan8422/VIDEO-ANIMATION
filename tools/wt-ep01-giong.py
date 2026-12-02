"""WEIRD TOWN EP01: tạo GIỌNG THOẠI TIẾNG VIỆT (cột phụ đề VI của dialogue sheet) từng câu theo `episodes/weird-town/ep01/03-dialogue-sheet.md` (mỗi câu một lượt gọi Gemini Fenrir), chỉnh cao độ theo vai.
  python tools/wt-ep01-giong.py B01 B02 ...      (không đối số: tất cả 42 câu; câu đã có file thô thì dùng lại)
Ra: .cache/wt-ep01-giong/<ID>.wav (thô), output/wt/ep01/giong/<ID>.wav (đã chỉnh cao độ/tốc độ) và output/wt/ep01/giong/giong.json {ID: {vai, text, giây}}.
Cao độ vai (nửa cung): BOB 0, SHADOW −2 (đã duyệt), GRUMPY −4, BEEP +6 + hiệu ứng robot nhẹ (CHƯA duyệt: chỉ thử, xem dialogue sheet câu hỏi mở 2). Tốc độ chung ×1.12 như giọng kênh.
Kiểm: chỉ có bản chép chữ (tools/nghe-lai.py), không nghe bằng tai được."""
import importlib.util, json, re, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent


def load(name, file):
    sp = importlib.util.spec_from_file_location(name, ROOT / "tools" / file); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


G = load("taogiong", "tao-giong.py"); T = load("tangtoc", "tang-toc.py")
STYLE = "You are a lively cartoon comedy voice actor, expressive and a little exaggerated, natural northern Vietnamese accent, speak ONLY Vietnamese"
PITCH = {"BOB": 0, "SHADOW": -2, "GRUMPY": -4, "BEEP": 6}
VOICE = {"BOB": "medium male voice, confident, gets higher when panicked", "SHADOW": "deep husky male voice, calm and quiet", "GRUMPY": "deep gruff male voice, grumpy, speaks faster when angry", "BEEP": "clear synthetic robot voice, innocent and curious"}
NOTE = {   # hướng đọc ngắn bằng tiếng Anh (từ cột "Cảm xúc / Hướng giọng" của dialogue sheet)
    "B01": "cheerful, confident, a little boastful", "B02": "confident and warm, proud of himself", "B03": "overly serious and solemn",
    "S01": "quiet whisper, mildly surprised", "S02": "quietly, a bit bored", "S03": "calling out loudly but calm, well-meaning", "S04": "hurried, calling while running",
    "B04": "shouting an order, confident", "S05": "confused, cut off mid-sentence", "B05": "bossy, interrupting him", "S06": "annoyed, interrupted again", "S07": "disbelieving, low",
    "B06": "into a radio, overly serious and dramatic", "S08": "urgent, pleading", "B07": "heroic and boastful", "S09": "angry shout, frustrated",
    "S10": "out of breath, baffled", "S11": "helpless sigh, low", "B08": "trying to sound confident but with a slight shake", "B09": "angry shout",
    "G01": "deep, a satisfied sigh, grumpy", "S12": "out of breath, interrupted", "B10": "loud shout", "G02": "angry shout, fast", "S13": "angry shout, out of patience", "B11": "bossy, still misunderstanding",
    "G03": "angry shout, fast", "G04": "gruff and final", "BP01": "robotic, clear", "BP02": "robotic, flat and even", "BP03": "robotic, eager", "BP04": "robotic, innocently proud",
    "S14": "very tired, low", "B12": "cheerful, confident", "S15": "tired, begging quietly", "B13": "bossy", "S16": "calm and blunt", "B14": "proud, mistaking it for praise",
    "B15": "high-pitched panic, stress 'MY'", "S17": "calm, slightly sarcastic", "G05": "angry shout", "BP05": "robotic, flat and carefree"}


def lines():
    out = {}
    for ln in (ROOT / "episodes/weird-town/ep01/03-dialogue-sheet.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*([A-Z]+\d+)\s*\|\s*(S\d\d-\d\d)\s*\|\s*([A-Z. ]+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|", ln)
        if m: out[m.group(1)] = dict(shot=m.group(2), who=m.group(3).replace("MR. ", "").strip(), text=m.group(5))
    return out


def synth(text, who, note):
    prompts = [f"{STYLE}, {VOICE[who]}. Read exactly these Vietnamese words and add nothing, {note}: {text}", f"Say in Vietnamese in a lively cartoon voice, {note}: {text}", f"Đọc to bằng giọng hài hước, {note}: {text}"]
    last = None
    for model in G.MODELS:
        for k, prompt in enumerate(prompts):
            try:
                print(f"    model {model} (cách {k + 1}) …", flush=True); return model, G.gemini_synth(prompt, "Fenrir", model)
            except G.DailyQuota as e: last = e; print(f"    hết lượt {model}", flush=True); break
            except RuntimeError as e: last = e; print("    lỗi:", str(e)[:100], flush=True)
    raise SystemExit(f"Gemini hết lượt/lỗi: {last}")


def pitch_speed(x, sr, rate, semi):
    p = 2 ** (semi / 12); n = int(len(x) / p); x = np.interp(np.arange(n) * p, np.arange(len(x)), x)
    return T.wsola(x, rate / p, sr) if abs(rate / p - 1) > .01 else x


def first_take(x, sr, gap=.4):
    """Gemini hay đọc LẶP câu (nhiều lần nối nhau, cách nhau > 0,4 s im lặng). Chia theo im lặng; nếu có ≥ 2 đoạn dài gần bằng nhau → chỉ lấy đoạn đầu (kèm 0,15 s đệm)."""
    fr = int(sr * .02); e = np.array([np.sqrt(np.mean(x[k:k + fr] ** 2)) for k in range(0, len(x) - fr, fr)]); quiet = e <= e.max() * .05
    segs = []; s0 = None; k = 0
    while k < len(quiet):
        if not quiet[k] and s0 is None: s0 = k
        if s0 is not None and quiet[k:k + int(gap / .02)].all() and k + int(gap / .02) <= len(quiet): segs.append((s0, k)); s0 = None; k += int(gap / .02); continue
        k += 1
    if s0 is not None: segs.append((s0, len(quiet)))
    ln = [b - a for a, b in segs]
    if len(segs) >= 2 and sum(1 for l in ln if abs(l - ln[0]) <= .3 * ln[0]) >= 2:
        a, b = segs[0]; return x[max(0, a * fr - int(.05 * sr)): min(len(x), b * fr + int(.15 * sr))]
    return x


def robot(x, sr):
    """Hiệu ứng robot nhẹ: nhân với sóng 70 Hz (ring-mod, trộn 35 %) + giảm bit nhẹ."""
    t = np.arange(len(x)) / sr; y = x * (.65 + .35 * np.sin(2 * np.pi * 70 * t)); q = 2 ** 10; return np.round(y * q) / q


if __name__ == "__main__":
    L = lines(); ids = [a for a in sys.argv[1:] if a in L] or list(L)
    raw_dir = ROOT / ".cache/wt-ep01-giong"; out_dir = ROOT / "output/wt/ep01/giong"; raw_dir.mkdir(parents=True, exist_ok=True); out_dir.mkdir(parents=True, exist_ok=True)
    meta_p = out_dir / "giong.json"; meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
    for i in ids:
        d = L[i]; who = d["who"]; raw = raw_dir / f"{i}.wav"
        if not raw.exists():
            print(f"{i} [{who}]: {d['text']}", flush=True); model, pcm = synth(d["text"], who, NOTE.get(i, "natural")); G.wav_write(raw, G.normalize(pcm)); (raw_dir / f"{i}.model.txt").write_text(model); time.sleep(2)
        x, sr = sf.read(raw); x = (x if x.ndim == 1 else x.mean(1)).astype(np.float64); n0 = len(x); x = first_take(x, sr)
        if len(x) < n0 * .9: print(f"    (cắt phần lặp: {n0 / sr:.1f}s → {len(x) / sr:.1f}s)")
        y = pitch_speed(x, sr, 1.12, PITCH[who]); y = robot(y, sr) if who == "BEEP" else y; y = y / max(1e-9, np.abs(y).max()) * .9
        sf.write(out_dir / f"{i}.wav", y.astype(np.float32), sr, subtype="PCM_16"); meta[i] = dict(vai=who, shot=d["shot"], text=d["text"], giay=round(len(y) / sr, 2)); print(f"  -> {i}.wav {len(x) / sr:.2f}s → {len(y) / sr:.2f}s ({PITCH[who]:+d} nửa cung)")
        meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
