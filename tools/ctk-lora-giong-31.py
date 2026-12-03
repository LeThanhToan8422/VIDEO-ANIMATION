"""BẢN 3.1 (người dùng chốt 3/12: thích 3.1 hơn 3.8, cùng công thức Fenrir ×1.12 +2 nửa cung). Có CHỈ DẪN cảm xúc bằng tiếng Anh (3.1 nghe chỉ dẫn), tên file c31_*.wav, cho phép cùng lời với clip 3.8.
Thu gom dữ liệu LoRA giọng từ lời thoại các tập (episodes/chuyen-toi-ke/ep*/spec.json) và thư viện biểu cảm, đọc bằng gemini-3.1-flash-tts-preview.
Giọng kênh bản 3 (Fenrir) + nâng tông ×1.12 +2 nửa cung (cùng công thức kho cũ). Mỗi clip 2,5–10 giây.
Tiết kiệm lượt: mỗi câu đọc ĐÚNG MỘT lần (hỏng thì bỏ, lấy câu khác), CHỈ GỬI LỜI TRƠN (3.8 đọc to mọi chỉ dẫn/tiền tố "Say…", và không nhận systemInstruction: đã thử 3/12), kiểm độ dài rồi nghe lại bằng whisper cục bộ đối chiếu lời;
cầu chì: 2 câu hỏng liên tiếp → dừng (đỡ đốt hạn mức); hết lượt mọi key 3.8 → dừng êm.
  .venv-tts/Scripts/python tools/ctk-lora-giong.py [--toi-da N] [--thu]      (--thu: chỉ in danh sách câu sẽ đọc, không gọi API)
Ra: output/lora-data/raw_audio/ck_<ep>_<id>.wav + dòng trong metadata.csv. Rồi huấn luyện: python tools/lora-kaggle.py push output/lora-data --epochs N"""
import difflib, importlib.util, json, re, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
def load(name, f):
    s = importlib.util.spec_from_file_location(name, ROOT / "tools" / f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
MODEL, VOICE = "gemini-3.1-flash-tts-preview", "Fenrir"
EMO = {"soc": "shocked, gasping", "ngo": "confused, dumbfounded", "gian": "furious, shouting", "so": "terrified, panicked", "khoc": "sobbing, tearful", "khinh": "contemptuous, sarcastic", "ghe": "disgusted, revolted", "cuoi": "wildly laughing, overjoyed", "ngu": "sleepy, dragging the words", "tham": "greedy, whispering with excitement", "ngai": "awkward, embarrassed, stammering", "phi": "pompous, absurdly confident"}
MUC = {1: "clearly", 2: "very expressively", 3: "extremely exaggerated, over the top"}
OUT, RAW = ROOT / "output" / "lora-data", ROOT / ".cache" / "lora-ck" / "raw"
norm = lambda s: re.sub(r"\W+", " ", s.lower()).strip()

_W = None
def nghe(tg, raw):
    """Nghe lại bằng faster-whisper 'small' chạy ở máy (miễn phí, không phụ thuộc Gemini); model đã nằm trong cache HF."""
    global _W
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    if _W is None: _W = WhisperModel("small", device="cpu", compute_type="int8", local_files_only=True)
    x = np.frombuffer(raw, dtype="<i2").astype("float32") / 32768; x = resample_poly(x, 16000, tg.SR).astype("float32")
    seg, _ = _W.transcribe(x, language="vi", beam_size=5); return " ".join(s.text.strip() for s in seg)

def chep(tg, raw):
    """Chép chữ từ giọng đã đọc bằng model VĂN BẢN (không tốn lượt TTS 3.8). Timeout 40s, thử 3 lượt xoay key/model; None nếu không chép được."""
    import base64, io, urllib.request, wave
    b = io.BytesIO()
    with wave.open(b, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(tg.SR); w.writeframes(raw)
    body = {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(b.getvalue()).decode()}},
            {"text": "Chép lại CHÍNH XÁC từng chữ được nói trong đoạn âm thanh này (kể cả tiếng Anh nếu có). Chỉ trả về văn bản, không giải thích."}]}], "generationConfig": {"temperature": 0}}
    ks, models = tg.keys(), ["gemini-2.5-flash", "gemini-flash-latest", "gemini-2.5-flash-lite"]
    for i in range(3):
        try:
            r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{models[i]}:generateContent", data=json.dumps(body).encode(),
                                       headers={"Content-Type": "application/json", "x-goog-api-key": ks[(i * 3 + 1) % len(ks)]})
            return json.load(urllib.request.urlopen(r, timeout=40))["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception: time.sleep(3)
    return None

def candidates():
    """Câu của các tập, xen kẽ theo cách đọc (tone) để bộ dữ liệu đa dạng; 28–105 ký tự (≈3–9 giây)."""
    by_tone = {}
    for f in sorted((ROOT / "episodes" / "chuyen-toi-ke").glob("ep*/spec.json")):
        s = json.loads(f.read_text(encoding="utf-8")); ep = f.parent.name
        for l in s["lines"]:
            t = re.sub(r"\s+", " ", l["text"].replace("*", "")).strip()
            if not 45 <= len(t) <= 110 or re.search(r"\d|[-–—]\w|\.\.\.|…{2}", t) or t.count("…") > 1: continue
            by_tone.setdefault(l.get("tone", "natural").lower(), []).append((ep, l["id"], t, l.get("tone", "natural")))
    out, i = [], 0
    while any(by_tone.values()):
        for k in sorted(by_tone):
            if by_tone[k]: out.append(by_tone[k].pop(0))
    return out

def main():
    argv = sys.argv[1:]; mx = int(argv[argv.index("--toi-da") + 1]) if "--toi-da" in argv else 10**9
    if "--ngan-hang" in argv:  # câu theo THƯ VIỆN BIỂU CẢM (emotions/EMOTIONS.md, 12 nhóm × mức cường điệu): emotions/giong-cam-xuc.json
        bank = json.loads((ROOT / "emotions" / "giong-cam-xuc.json").read_text(encoding="utf-8")); by = {}
        for i, b in enumerate(bank, 1): by.setdefault(b["nhom"], []).append(("c31", f"{b['nhom']}{i:02d}", b["text"], f"{EMO[b['nhom']]}, {MUC[b['muc']]}"))
        cand = []
        while any(by.values()): cand += [by[k].pop(0) for k in list(by) if by[k]]
    else: cand = candidates()
    meta = OUT / "metadata.csv"
    rows = [l.rstrip("\n").split("|", 1) for l in meta.read_text(encoding="utf-8").splitlines() if "|" in l]
    have = {r[0] for r in rows}; seen = {norm(r[1]) for r in rows}
    fname = lambda c: f"c31_{c[1]}.wav" if c[0] == "c31" else f"c31_{c[0]}_{c[1]}.wav"
    cand = [c for c in cand if fname(c) not in have]
    print(f"{len(cand)} câu ứng viên (tone đa dạng: {len({c[3] for c in cand})} kiểu)", flush=True)
    if "--thu" in argv:
        for c in cand[:25]: print(" ", c[0], c[1], f"[{c[3]}]", c[2])
        return
    tg, ts = load("tg", "tao-giong.py"), load("ts", "tang-toc.py"); RAW.mkdir(parents=True, exist_ok=True); REJ = RAW.parent / "rejected"; REJ.mkdir(exist_ok=True)
    made = bad = streak = 0
    for ep, lid, text, tone in cand:
        if made >= mx or streak >= 2: break
        name = fname((ep, lid, text, tone))
        prompt = f"Say in a lively deep male Vietnamese comedy storyteller voice, {tone}: {text}"
        try: raw = tg.gemini_synth(prompt, VOICE, MODEL)
        except tg.DailyQuota: print("⛔ hết lượt mọi key gemini-3.1 — dừng, mai chạy tiếp", flush=True); break
        except Exception as e: print(f"  ⛔ {name}: {str(e)[:100]}", flush=True); bad += 1; streak += 1; continue
        raw = tg.squeeze_silence(raw); secs = len(raw) / 2 / tg.SR; expect = len(text) / 15
        if not (2.0 <= secs <= 12 and expect * 0.5 < secs < expect * 2.6):
            tg.wav_write(REJ / name, raw); got = nghe(tg, raw)
            print(f"  ✗ {name} độ dài {secs:.1f}s (dự kiến {expect:.1f}s) bỏ; nghe lại: {(got or '(không chép được)')[:110]!r}", flush=True); bad += 1; streak += 1; continue
        raw = tg.normalize(raw); got = nghe(tg, raw)
        a, b = norm(text).split(), norm(got).split()
        if not (len(b) <= len(a) * 1.25 + 1 and difflib.SequenceMatcher(None, a, b).ratio() > 0.6):
            print(f"  ✗ {name} nghe lại lệch lời: {got[:70]!r} bỏ", flush=True); bad += 1; streak += 1; continue
        tg.wav_write(RAW / name, raw)
        x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768; p = 2 ** (2 / 12); n = int(len(x) / p); x = np.interp(np.arange(n) * p, np.arange(len(x)), x)
        y = ts.wsola(x, 1.12 / p, tg.SR)
        if float(np.sqrt((y ** 2).mean())) < 0.02: continue
        sf.write(OUT / "raw_audio" / name, y.astype("float32"), tg.SR, subtype="PCM_16"); rows.append([name, text]); made += 1; streak = 0
        meta.write_text("\n".join("|".join(r) for r in rows) + "\n", encoding="utf-8")
        print(f"  ✔ {name} {len(y) / tg.SR:.1f}s [{tone}] {text[:50]}", flush=True); time.sleep(1)
    tot = sum(sf.info(OUT / "raw_audio" / r[0]).duration for r in rows)
    print(f"thêm {made} clip · hỏng {bad} · tổng {len(rows)} clip · {tot / 60:.1f} phút → {OUT}", flush=True)
    if streak >= 2: print("⚠ 2 câu hỏng liên tiếp → dừng để khỏi đốt hạn mức; cần xem lại prompt", flush=True)

if __name__ == "__main__": main()
