"""Chuyện Tôi Kể: tạo giọng đọc tiếng Việt cho một tập bằng Gemini TTS, mỗi nhân vật một giọng riêng.
Dùng: python tools/ctk-voice.py <epNN> [--force]      (đọc episodes/chuyen-toi-ke/<epNN>/spec.json)
Ra:   episodes/chuyen-toi-ke/<epNN>/voice/<id>.wav (24 kHz mono, đã cắt lặng đầu/cuối) + voice/voices.json (nhân vật → giọng)
Chạy lại được: dòng nào đã có file thì bỏ qua. Xoay vòng khoá/mô hình khi gặp 429; hết hạn mức thì chờ rồi thử lại."""
import base64, json, re, sys, time, wave, urllib.request, urllib.error
import numpy as np, soundfile as sf
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
MODELS = ["gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
SR = 24000
PREF = {  # voice_kind -> danh sách giọng ưu tiên (giọng Gemini có sẵn)
    "narrator": ["Charon", "Orus", "Iapetus", "Alnilam"],
    "man": ["Alnilam", "Schedar", "Orus", "Achird", "Sadaltager"],
    "deep_man": ["Algenib", "Rasalgethi", "Umbriel", "Gacrux"],
    "young_man": ["Puck", "Fenrir", "Sadachbia", "Achird"],
    "boy": ["Puck", "Sadachbia", "Fenrir"],
    "girl": ["Leda", "Aoede", "Callirrhoe", "Despina"],
    "young_woman": ["Kore", "Zephyr", "Autonoe", "Erinome"],
    "woman": ["Sulafat", "Achernar", "Laomedeia", "Pulcherrima"],
    "old_woman": ["Gacrux", "Vindemiatrix", "Sulafat"],
    "old_man": ["Rasalgethi", "Umbriel", "Iapetus", "Schedar"],
    "creature_squeaky": ["Puck", "Leda", "Zephyr", "Aoede"],
    "creature_gruff": ["Algenib", "Rasalgethi", "Fenrir"],
}
ALL = sorted({v for l in PREF.values() for v in l})

def keys():
    out = []
    f = ROOT / ".gemini" / "keys"
    if f.exists():
        for l in f.read_text().splitlines():
            l = l.strip()
            if l and not l.startswith("#") and l not in out: out.append(l)
    return out

def assign(chars):
    used, res = set(), {}
    for c in chars:
        if c.get("voice"): res[c["id"]] = c["voice"]; used.add(c["voice"])
    for c in chars:
        if c["id"] in res: continue
        for v in PREF[c["voice_kind"]] + ALL:
            if v not in used: res[c["id"]] = v; used.add(v); break
    return res

def trim(pcm):
    a = np.frombuffer(pcm, dtype="<i2").astype(np.float32)
    if a.size == 0: return pcm
    m = np.abs(a) > 400
    if not m.any(): return pcm
    i = max(0, np.argmax(m) - int(0.04 * SR)); j = min(a.size, a.size - np.argmax(m[::-1]) + int(0.10 * SR))
    return a[i:j].astype("<i2").tobytes()

class Pool:
    def __init__(self): self.ks = keys(); self.cool = {}; self.i = 0
    def call(self, model, key, text, voice):
        body = json.dumps({"contents": [{"parts": [{"text": text}]}], "generationConfig": {"responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}).encode()
        r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", data=body,
                                   headers={"x-goog-api-key": key, "Content-Type": "application/json"})
        d = json.load(urllib.request.urlopen(r, timeout=120))
        for c in d.get("candidates", []):
            for p in c.get("content", {}).get("parts", []):
                inl = p.get("inlineData") or p.get("inline_data")
                if inl: return base64.b64decode(inl["data"])
        raise RuntimeError("không có audio: " + str(d)[:200])
    def synth(self, text, voice):
        t_end = time.time() + 3 * 3600
        while time.time() < t_end:
            combos = [(m, k) for m in MODELS for k in self.ks if self.cool.get((m, k), 0) < time.time()]
            if not combos:
                time.sleep(15); continue
            m, k = combos[self.i % len(combos)]; self.i += 1
            try: return self.call(m, k, text, voice), m
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf-8", "replace")
                if e.code in (429, 403): self.cool[(m, k)] = time.time() + (3600 if "PerDay" in body or "per day" in body.lower() else 45)
                elif e.code >= 500: time.sleep(3)
                else: print(f"  HTTP {e.code} {body[:120]}", flush=True); self.cool[(m, k)] = time.time() + 600
            except Exception as e:
                print(f"  lỗi {e}", flush=True); time.sleep(3)
        raise RuntimeError("hết thời gian chờ hạn mức")

VDESC = {}
REFS = ROOT / "episodes" / "chuyen-toi-ke" / "_voices"
REF_TEXT = "Ngày xửa ngày xưa, có một chú bé được mẹ giao nhiệm vụ mang bánh đến nhà bà ngoại, và mọi chuyện bắt đầu từ đó."

def make_refs():
    """Tạo clip mẫu 1 câu cho từng giọng Gemini (để VieNeu nhân bản khi Gemini hết hạn mức ngày)."""
    REFS.mkdir(parents=True, exist_ok=True); pool = Pool()
    for v in ALL:
        f = REFS / f"{v}.wav"
        if f.exists(): continue
        pcm, m = pool.synth(f"Read this Vietnamese line aloud in a natural storytelling tone: {REF_TEXT}", v); pcm = trim(pcm)
        with wave.open(str(f), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm)
        print(f"ref {v} {len(pcm)/2/SR:.1f}s ({m})", flush=True)

MALE = {"Puck", "Charon", "Fenrir", "Orus", "Enceladus", "Iapetus", "Umbriel", "Algieba", "Algenib", "Rasalgethi", "Alnilam", "Schedar", "Achird", "Zubenelgenubi", "Sadachbia", "Sadaltager"}

def ref_for(voice):
    """Clip mẫu của giọng; thiếu thì tạo từ giọng cùng giới tính có sẵn, đổi cao độ (ổn định theo tên giọng)."""
    import zlib
    f = REFS / f"{voice}.wav"
    if f.exists(): return f
    base = sorted(x.stem for x in REFS.glob("*.wav") if (x.stem in MALE) == (voice in MALE) and x.stem != voice)
    if not base: base = sorted(x.stem for x in REFS.glob("*.wav"))
    h = zlib.crc32(voice.encode()); b = base[h % len(base)]; st = ((h >> 8) % 7) - 3
    a, sr = sf.read(str(REFS / f"{b}.wav"), dtype="float32"); a = a if a.ndim == 1 else a[:, 0]
    k = 2 ** (st / 12); a2 = np.interp(np.arange(0, len(a), k), np.arange(len(a)), a)
    sf.write(str(f), a2, sr, subtype="PCM_16"); print(f"ref {voice} <- {b} {st:+d} nửa cung", flush=True); return f

def vieneu_run(d, spec, out, vm):
    from vieneu import Vieneu
    tts = Vieneu(); n = len(spec["lines"])
    for i, l in enumerate(spec["lines"]):
        f = out / f"{l['id']}.wav"
        if f.exists(): continue
        ref = ref_for(vm[l["who"]])
        a = tts.infer(l["text"], ref_audio=str(ref)); tts.save(a, str(f))
        x, sr = sf.read(str(f), dtype="int16"); x = x if x.ndim == 1 else x[:, 0]
        m = np.abs(x) > 300
        if m.any():
            j0 = max(0, int(np.argmax(m)) - int(0.04 * sr)); j1 = min(len(x), len(x) - int(np.argmax(m[::-1])) + int(0.10 * sr)); x = x[j0:j1]
        sf.write(str(f), x, sr, subtype="PCM_16")
        print(f"[{i+1}/{n}] {l['id']} {l['who']} {len(x)/sr:.1f}s (vieneu)", flush=True)

def main():
    a = sys.argv[1:]; force = "--force" in a
    if "--make-refs" in a: make_refs(); return
    engine = a[a.index("--engine") + 1] if "--engine" in a else "gemini"
    ep = [x for x in a if not x.startswith("--") and x not in ("gemini", "vieneu")][0]
    d = ROOT / "episodes" / "chuyen-toi-ke" / ep; spec = json.loads((d / "spec.json").read_text(encoding="utf-8"))
    out = d / "voice"; out.mkdir(exist_ok=True)
    mk = out / "engine.txt"; cur = mk.read_text().strip() if mk.exists() else ("gemini" if any(out.glob("*.wav")) else None)
    if cur and cur != engine:
        for w in out.glob("*.wav"): w.unlink()
        print(f"đổi engine {cur} -> {engine}: xoá giọng cũ", flush=True)
    mk.write_text(engine)
    VDESC.update({c["id"]: c["voice_desc"] for c in spec["characters"] if c.get("voice_desc")})
    vm = assign(spec["characters"]); (out / "voices.json").write_text(json.dumps(vm, ensure_ascii=False, indent=1), encoding="utf-8")
    print("giọng:", vm, flush=True)
    if engine == "vieneu": vieneu_run(d, spec, out, vm); return
    pool = Pool(); n = len(spec["lines"])
    for i, l in enumerate(spec["lines"]):
        f = out / f"{l['id']}.wav"
        if f.exists() and not force: continue
        tone = re.sub(r"[^A-Za-z ,'-]", "", l.get("tone", "") or "natural").strip() or "natural"
        for attempt in range(3):
            if l.get("dir"):  # chỉ dẫn diễn giàu cảm xúc + chất giọng cố định của nhân vật (Gemini 3.1 nghe được)
                prompt = f"Say in {VDESC.get(l['who'], 'a natural Vietnamese voice')}, {l['dir']}: {l['text']}"
            else:
                prompt = f"Read this Vietnamese line aloud in a {tone} tone, with natural comedic timing: {l['text']}"
            pcm, m = pool.synth(prompt, vm[l["who"]]); pcm = trim(pcm); dur = len(pcm) / 2 / SR
            syl = len(l["text"].split())
            if 0.12 * syl <= dur <= 0.75 * syl + 1.5: break
            print(f"  {l['id']} thời lượng lạ {dur:.1f}s cho {syl} âm tiết (thử lại)", flush=True)
        with wave.open(str(f), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm)
        print(f"[{i+1}/{n}] {l['id']} {l['who']} {dur:.1f}s ({m})", flush=True)

if __name__ == "__main__": main()
