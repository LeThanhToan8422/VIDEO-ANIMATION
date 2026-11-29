"""Tạo giọng đọc thật cho một tập: Gemini TTS (diễn cảm, mỗi vai một giọng) + Edge TTS (dự phòng khi Gemini hết lượt/lỗi).

Vai có "engine": "edge" trong giong.json → luôn đọc bằng Edge (vd lời dẫn: nhiều câu, Edge không giới hạn lượt);
vai khác đọc bằng Gemini để mỗi nhân vật một giọng riêng.

QUY TẮC (người dùng chốt 28/11): MỖI VIDEO CHỈ DÙNG MỘT ENGINE — hoặc TOÀN Gemini, hoặc TOÀN VieNeu, KHÔNG trộn.
  mặc định = Gemini cho cả tập; nếu Gemini hết lượt/lỗi giữa chừng → DỪNG (exit 3), KHÔNG tự đọc từng câu bằng VieNeu.
  chạy lại cả tập bằng VieNeu:  tao-giong.py <tập> --vieneu   (đọc lại MỌI câu, ghi đè các câu Gemini đã có)
Dùng:   python tools/tao-giong.py <tên-tập> [--force] [--vieneu] [--edge] [--vai dan,ha] [--chi-gemini]
          --force  đọc lại hết (bỏ qua bộ nhớ đệm)    --edge  chỉ dùng Edge    --vai  chỉ tạo lại các vai này
Cần:    episodes/<tập>/giong.json (phân vai), Node (để đọc kịch bản), pip install edge-tts
Ra:     episodes/<tập>/voice/<số câu>.wav|mp3  → Studio tự nhận, tự khớp miệng và căn lại thời gian.

Cách đọc Gemini (tham khảo VIDEOS-GENERATE/video-studio/scripts/gemini_voice.py): gom các câu cùng vai thành cụm, đọc 1 lượt
kèm chỉ dẫn diễn cho từng câu (giữ mạch cảm xúc), rồi cắt thành từng câu tại các khoảng lặng bằng quy hoạch động.
Key + hạn mức Gemini dùng chung thư mục .gemini với VIDEOS-GENERATE (cùng key = cùng hạn mức). Đổi bằng biến GEMINI_DIR.
Model được GHIM cho cả tập (voice/model.txt) để giọng đồng nhất; xoá file đó để đổi model.
"""
import array
import asyncio
import base64
import hashlib
import io
import json
import math
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
GEMINI_DIR = Path(os.environ.get("GEMINI_DIR") or (ROOT / ".gemini" if (ROOT / ".gemini" / "key").exists() else Path("D:/Projects/VIDEOS-GENERATE/video-studio/.gemini")))
QUOTA = GEMINI_DIR / "quota.json"
MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
SR = 24000
CHUNK_CHARS = int(os.environ.get("CHUNK_CHARS", 2600))  # cụm dài quá thì Gemini 3.1 hay trả về rỗng → đặt nhỏ hơn qua biến môi trường
TARGET_DB = -18.0

# ghi chú diễn cho từng câu theo biểu cảm / thì thầm (Gemini đọc theo, không đọc to)
NOTE = {
    "smile": "warm and polite", "happy": "bright and happy", "neutral": "natural", "nervous": "nervous, hesitant, a little shaky",
    "scared": "frightened, breath unsteady", "terrified": "terrified, voice trembling", "shocked": "shocked, breathless",
    "confused": "puzzled", "gloomy": "heavy, low and dark", "sad": "sad and quiet", "cry": "crying, voice breaking",
    "determined": "firm and urgent", "angry": "angry", "surprised": "surprised", "thinking": "thoughtful",
    # hài
    "laugh": "laughing while talking", "smug": "smug, pleased with yourself", "bored": "flat, deadpan, totally unimpressed",
    "embarrassed": "embarrassed, awkward, trailing off", "disgusted": "disgusted, grossed out", "furious": "exasperated, losing patience",
    "sleepy": "sleepy, mumbling, half awake", "dizzy": "dazed", "starry": "excited, gushing", "love": "sweet and dreamy",
    "proud": "proud, puffed up", "wink": "playful, teasing", "sleeping": "talking in his sleep, mumbling, slurred and drowsy", "covermouth": "gasping",
}
# Edge không diễn được → chỉnh tốc độ / cao độ / âm lượng theo cảm xúc
EDGE_ADJ = {"nervous": (6, 0), "scared": (8, 0), "terrified": (10, 2), "cry": (-10, -3), "sad": (-8, -3), "gloomy": (-8, -4)}


# ---------------- tiện ích ----------------
def keys():
    """Key chính (GEMINI_DIR/key) + key phụ trong .gemini/keys của dự án (mỗi dòng 1 key)."""
    out = []
    for f in (GEMINI_DIR / "key", ROOT / ".gemini" / "keys"):
        if f.exists():
            out += [k.strip() for k in f.read_text(encoding="utf-8").splitlines() if k.strip() and k.strip() not in out]
    return out


def key():
    return keys()[0]


def _kq(model, k):  # tên mục hạn mức theo từng key
    return f"{model}@{k[-6:]}"


def live_keys(model):
    st, ks, now = quota_state(), keys(), time.time()
    # mục cũ theo tên model (không kèm key) là của key chính — dùng chung với VIDEOS-GENERATE
    return [k for i, k in enumerate(ks) if st.get(_kq(model, k), 0) < now and not (i == 0 and st.get(model, 0) > now)]


def quota_state():
    try:
        return json.loads(QUOTA.read_text(encoding="utf-8"))
    except Exception:
        return {}


def mark_exhausted(model, wait):
    st = quota_state()
    st[model] = time.time() + wait
    QUOTA.write_text(json.dumps(st, indent=1), encoding="utf-8")


def wav_write(file, pcm):
    with wave.open(str(file), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR), w.writeframes(pcm)


def wav_read(file):
    with wave.open(str(file)) as w:
        return w.readframes(w.getnframes())


def normalize(pcm):
    a = array.array("h", pcm)
    n = 480
    frames = [sum(x * x for x in a[i:i + n]) / n for i in range(0, len(a) - n, n)]
    speech = [f for f in frames if f > (32768 * 10 ** (-40 / 20)) ** 2]
    if not speech:
        return pcm
    cur = 10 * math.log10(sum(speech) / len(speech) / 32768 ** 2)
    gain = 10 ** ((TARGET_DB - cur) / 20)
    peak = max(abs(x) for x in a) or 1
    gain = min(gain, 32768 * 10 ** (-1 / 20) / peak)
    return array.array("h", (max(-32768, min(32767, int(x * gain))) for x in a)).tobytes()


def fade(pcm, ms=12):
    """Vuốt nhỏ 2 đầu đoạn cắt để không nghe tiếng 'tách'."""
    a = array.array("h", pcm)
    n = min(len(a) // 2, int(SR * ms / 1000))
    for i in range(n):
        k = i / n
        a[i] = int(a[i] * k)
        a[-1 - i] = int(a[-1 - i] * k)
    return a.tobytes()


# ---------------- Gemini ----------------
class DailyQuota(Exception):
    def __init__(self, model, wait):
        super().__init__(model)
        self.model, self.wait = model, wait


def gemini_synth(prompt, voice, model):
    """Thử lần lượt các key còn lượt; chỉ báo DailyQuota khi mọi key đều hết lượt model này."""
    wait = 6 * 3600
    for k in live_keys(model):
        try:
            return _gemini_synth(prompt, voice, model, k)
        except DailyQuota as q:
            mark_exhausted(model if k == keys()[0] else _kq(model, k), q.wait); wait = q.wait
            print(f"    key …{k[-4:]} hết lượt {model} → thử key khác", flush=True)
    raise DailyQuota(model, wait)


def _gemini_synth(prompt, voice, model, api_key):
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.5, "responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": api_key})
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                d = json.loads(r.read())
            raw = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            if raw[:4] == b"RIFF":
                with wave.open(io.BytesIO(raw)) as w:
                    raw = w.readframes(w.getnframes())
            return raw
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")
            q = re.findall(r'"quotaId":\s*"([^"]+)"', msg)
            if e.code == 429 and any("PerDay" in x for x in q):
                m = re.search(r'"retryDelay":\s*"(\d+)s"', msg)
                raise DailyQuota(model, int(m.group(1)) + 2 if m else 6 * 3600)
            if e.code in (429, 500, 503) and attempt < 5:
                m = re.search(r'"retryDelay":\s*"(\d+)s"', msg)
                wait = int(m.group(1)) + 2 if m else 20 * attempt
                print(f"    thử lại ({attempt}) HTTP {e.code}, chờ {wait}s", flush=True)
                time.sleep(wait)
                continue
            raise RuntimeError(f"Gemini HTTP {e.code}: {msg[:300]}")
        except (KeyError, IndexError):
            if attempt < 2:
                print("    thử lại: phản hồi không có audio", flush=True)
                time.sleep(8)
                continue
            raise RuntimeError("Gemini không trả audio")


def silences(pcm, win=0.02, thr_db=-38.0, min_dur=0.06):
    a = array.array("h", pcm)
    n = int(SR * win)
    quiet = []
    for i in range(0, len(a) - n, n):
        s = sum(x * x for x in a[i:i + n]) / n
        quiet.append(10 * math.log10(s / 32768.0 ** 2 + 1e-12) < thr_db)
    out, start = [], None
    for k, q in enumerate(quiet + [False]):
        if q and start is None:
            start = k
        elif not q and start is not None:
            if (k - start) * win >= min_dur:
                out.append((start * win, k * win))
            start = None
    return out, len(a) / SR


def squeeze_silence(pcm, max_gap=1.4, keep=1.0):
    """Rút các khoảng lặng dài hơn max_gap giây xuống còn keep giây (Gemini hay chèn lặng rất dài khi chỉ dẫn 'chậm, ngắt quãng')."""
    sil, _ = silences(pcm)
    out, pos = bytearray(), 0
    for a, b in sil:
        if b - a > max_gap:
            cut0, cut1 = int((a + keep / 2) * SR) * 2, int((b - keep / 2) * SR) * 2
            out += pcm[pos:cut0]
            pos = cut1
    out += pcm[pos:]
    return bytes(out)


PUNCT = ",;:.?!…—"


def split_points(pcm, texts):
    """len(texts)-1 điểm cắt (giây): ghép mốc dấu câu với khoảng lặng thật bằng quy hoạch động (theo gemini_voice.py)."""
    sil, total = silences(pcm)
    head = sil[0][1] if sil and sil[0][0] <= 0.05 else 0.0
    tail = sil[-1][0] if sil and sil[-1][1] >= total - 0.05 else total
    sil = [x for x in sil if x[0] > head + 0.05 and x[1] < tail - 0.05]
    n = len(texts)
    if n == 1:
        return [], []
    pts, pos = [], 0.0
    for k, t in enumerate(texts):
        t = t.strip()
        for i, c in enumerate(t[:-1]):
            if c in PUNCT and t[i + 1] == " ":
                pts.append((pos + i + 1, False, k))
                pos += 4
        pos += len(t)
        if k < n - 1:
            pts.append((pos, True, k))
            pos += 12
    rate = (tail - head) / pos
    M, S = len(pts), len(sil)
    mids = [(x[0] + x[1]) / 2 for x in sil]
    durs = [x[1] - x[0] for x in sil]
    INF = float("inf")
    skip_pt = lambda i: 60.0 if pts[i][1] else 0.6
    skip_sil = lambda j: 4.0 * min(durs[j], 0.8) ** 1.5 * (1.0 if durs[j] > 0.15 else 0.3)

    def match(i, j, i0, j0):
        de = (pts[i][0] - (pts[i0][0] if i0 >= 0 else 0.0)) * rate
        dt = mids[j] - (mids[j0] if j0 >= 0 else head)
        return ((dt - de) / (0.35 + 0.18 * de)) ** 2 - (1.5 if pts[i][1] else 0.6) * min(durs[j], 0.8)

    dp, bk = {(-1, -1): 0.0}, {}
    for i in range(M):
        for j in range(S):
            best, arg = INF, None
            for i0 in range(max(-1, i - 6), i):
                for j0 in range(max(-1, j - 10), j):
                    prev = dp.get((i0, j0))
                    if prev is None or (i0 == -1) != (j0 == -1):
                        continue
                    c = prev + sum(skip_pt(x) for x in range(i0 + 1, i)) + sum(skip_sil(y) for y in range(j0 + 1, j)) + match(i, j, i0, j0)
                    if c < best:
                        best, arg = c, (i0, j0)
            if arg is not None:
                dp[(i, j)], bk[(i, j)] = best, arg
    end_best, end = INF, None
    for (i, j), c in dp.items():
        if i < 0:
            continue
        de, dt = (pos - pts[i][0]) * rate, tail - mids[j]
        c2 = c + sum(skip_pt(x) for x in range(i + 1, M)) + sum(skip_sil(y) for y in range(j + 1, S)) + ((dt - de) / (0.35 + 0.18 * de)) ** 2
        if c2 < end_best:
            end_best, end = c2, (i, j)
    pairs, cur = {}, end
    while cur and cur != (-1, -1):
        pairs[cur[0]] = cur[1]
        cur = bk.get(cur)
    cuts, warn = [], []
    for i, (cpos, is_end, k) in enumerate(pts):
        if not is_end:
            continue
        if i in pairs:
            j = pairs[i]
            cuts.append(max(sil[j][0] + 0.04, sil[j][1] - 0.08))
        else:
            cuts.append(head + cpos * rate)
            warn.append(f"cuối câu {k + 1} không có khoảng lặng – cắt theo ước lượng")
    return cuts, warn


def verify_ok(raw, text):
    """Nghe lại bằng Gemini: chép chữ rồi so với kịch bản (bắt lỗi đọc lặp / tự thêm lời). Bật bằng "verify": true trong giong.json."""
    import difflib, importlib.util, re, tempfile
    spec = importlib.util.spec_from_file_location("nl", ROOT / "tools" / "nghe-lai.py"); nl = importlib.util.module_from_spec(spec); spec.loader.exec_module(nl)
    f = Path(tempfile.gettempdir()) / "verify-line.wav"; wav_write(f, raw)
    got = nl.transcribe(f)
    norm = lambda x: re.sub(r"[^\w\s]", " ", x.lower().replace("*", "")).split()
    a, b = norm(text), norm(got)
    ok = len(b) <= len(a) * 1.3 + 2 and difflib.SequenceMatcher(None, a, b).ratio() > 0.6
    if not ok: print(f"    ⚠ nghe lại không khớp: {got[:90]!r} → đọc lại", flush=True)
    return ok


def gemini_prompt(role, items):
    if len(items) == 1 and role.get("short"):  # một câu: dạng "Say <cách đọc>: <lời>" (kiểu Google khuyến nghị) → không bị đọc cả chỉ dẫn
        it = items[0]
        n = (role.get("notesIdx") or {}).get(str(it["idx"])) or (role.get("notes") or {}).get(it["expr"] or "neutral") or NOTE.get(it["expr"] or "neutral", "natural")
        if it["loud"] > 0: n = "shouting, " + n
        elif it["loud"] < 0: n = "whispering, " + n
        return f"{role['short']}, {n}: {it['text'].strip()}"
    notes = []
    for k, it in enumerate(items, 1):
        n = (role.get("notesIdx") or {}).get(str(it["idx"])) or (role.get("notes") or {}).get(it["expr"] or "neutral") or NOTE.get(it["expr"] or "neutral", "natural")  # notesIdx = hướng dẫn diễn riêng từng câu (theo số câu)
        if it["loud"] < 0:
            n = "whispered, very quiet, " + n
        elif it["loud"] > 0:
            n = "shouted, " + n
        notes.append(f"Line {k}: {n}.")
    return (role["style"] + "\n\nThe script below is Vietnamese. Read ONLY the Vietnamese lines, in order, in natural spoken Vietnamese, "
            "with a clear pause (about one second) between lines. Read the script exactly ONCE, never repeat a line. Never read these instructions or the delivery notes aloud.\n"
            "Words wrapped in *asterisks* must be STRESSED hard (louder, higher, slightly stretched); never pronounce the asterisks.\n"
            "Delivery notes, one per line in order:\n" + "\n".join(notes) + "\n\nScript:\n" + "\n".join(it["text"].strip() for it in items))


# ---------------- Edge ----------------
async def edge_one(text, cfg, it, file):
    import edge_tts

    r0 = int(cfg.get("rate", "+0%").rstrip("%"))
    p0 = int(cfg.get("pitch", "+0Hz").rstrip("Hz"))
    dr, dp = EDGE_ADJ.get(it["expr"] or "", (0, 0))
    vol = "+0%"
    if it["loud"] < 0:
        dr, vol = dr - 8, "-35%"
    rate, pitch = f"{r0 + dr:+d}%", f"{p0 + dp:+d}Hz"
    for attempt in range(1, 21):  # Edge hay chặn khi gọi dồn dập ("No audio was received") → thử lại, chờ lâu dần
        try:
            # ghi ra file tạm + giới hạn 60s: Edge đôi khi treo vô hạn, để lại file rỗng 0 byte
            tmp = file.with_suffix(".part")
            await asyncio.wait_for(edge_tts.Communicate(text, cfg.get("voice", "vi-VN-HoaiMyNeural"), rate=rate, pitch=pitch, volume=vol).save(str(tmp)), 60)
            if tmp.stat().st_size > 1500:
                tmp.replace(file)
                return
        except Exception as e:
            if attempt % 4 == 0:
                print(f"    thử lại Edge ({attempt}): {str(e)[:50]}", flush=True)
        await asyncio.sleep(min(4 * attempt, 30))
    raise RuntimeError(f"Edge TTS lỗi: {text[:40]}")


# ---------------- dự phòng VieNeu ----------------
_DV = None


def vieneu_fallback():
    """Nạp tools/doc-vieneu.py một lần (kho mẫu + mô hình VieNeu) để đọc thay khi Gemini lỗi / hết lượt."""
    global _DV
    if _DV is None:
        import importlib.util
        sp = importlib.util.spec_from_file_location("doc_vieneu", ROOT / "tools" / "doc-vieneu.py")
        _DV = importlib.util.module_from_spec(sp); sp.loader.exec_module(_DV)
        _DV.BANK = _DV.kho(); _DV.TTS = _DV.Vieneu()
        print("    (đã nạp VieNeu + kho mẫu)", flush=True)
    return _DV


# ---------------- chính ----------------
def main():
    args = sys.argv[1:]
    ep = next((a for a in args if not a.startswith("--")), None)
    if not ep:
        sys.exit(__doc__)
    force, only_edge = "--force" in args, "--edge" in args
    only_vieneu = "--vieneu" in args  # CẢ TẬP bằng VieNeu
    only_gemini = "--chi-gemini" in args  # dữ liệu huấn luyện: KHÔNG dự phòng VieNeu; hết lượt thì dừng, lần sau chạy tiếp
    only_roles = set(args[args.index("--vai") + 1].split(",")) if "--vai" in args else None
    ep_dir = ROOT / "episodes" / ep
    cfg = json.loads((ep_dir / "giong.json").read_text(encoding="utf-8"))
    out = ep_dir / "voice"
    out.mkdir(parents=True, exist_ok=True)
    cache = ROOT / ".cache" / "giong" / ep  # để NGOÀI episodes/: Studio coi mọi .wav trong voice/ là giọng câu thoại
    cache.mkdir(parents=True, exist_ok=True)
    tmp = cache / "lines.json"
    subprocess.run(["node", str(ROOT / "tools" / "xuat-cau-thoai.mjs"), ep, str(tmp)], check=True)
    lines = json.loads(tmp.read_text(encoding="utf-8"))

    def role_of(l):
        m = cfg.get("vaiTheoCau", {}).get(l["char"], {})
        return m.get(str(l["idx"])) or m.get("*") or l["char"]

    groups = {}
    for l in lines:
        r = role_of(l)
        if r not in cfg["vai"]:
            sys.exit(f"Câu {l['idx']} ({l['char']}): chưa có vai '{r}' trong giong.json")
        groups.setdefault(r, []).append(l)

    man_f = out / "manifest.json"
    manifest = json.loads(man_f.read_text(encoding="utf-8")) if man_f.exists() else {}
    pin = out / "model.txt"
    has = lambda i: [f for f in out.glob(f"{i:03d}.*") if f.suffix in (".wav", ".mp3") and f.stat().st_size > 0]

    def save_line(i, data_or_path, kind):
        for f in has(i):
            f.unlink()
        if kind == "wav":
            wav_write(out / f"{i:03d}.wav", data_or_path)

    for rname, items in groups.items():
        if only_roles and rname not in only_roles:
            continue
        role = cfg["vai"][rname]
        # chia cụm
        chunks, cur, size = [], [], 0
        for it in items:
            cur.append(it)
            size += len(it["text"])
            if size >= CHUNK_CHARS:
                chunks.append(cur)
                cur, size = [], 0
        if cur:
            if chunks and len(cur) < 3:
                chunks[-1].extend(cur)
            else:
                chunks.append(cur)
        for ch in chunks:
            ids = [it["idx"] for it in ch]
            use_edge = only_edge or role.get("engine") == "edge"
            prompt = gemini_prompt(role, ch) if not use_edge else json.dumps([role.get("edge"), [(x["text"], x["expr"], x["loud"]) for x in ch]], ensure_ascii=False)
            h = hashlib.sha1(f"{role.get('gemini')}|{prompt}".encode()).hexdigest()[:16]
            if not force and all(manifest.get(str(i)) in ((h, "edge:" + h) if use_edge else (h,)) and has(i) for i in ids):  # câu Edge/VieNeu dự phòng: lần sau thử Gemini lại
                print(f"· {rname} câu {ids[0]}–{ids[-1]} (không đổi)")
                continue
            def read_vieneu():
                print(f"🔁 VieNeu · {rname} câu {ids[0]}–{ids[-1]}", flush=True)
                dv = vieneu_fallback()
                for it in ch:
                    ref, e = dv.pick(dv.BANK, it, role.get("vieneu"))
                    save_line(it["idx"], None, "mp3")
                    dv.TTS.save(dv.TTS.infer(it["text"].replace("*", ""), ref_audio=str(ref)), str(out / f"{it['idx']:03d}.wav"))
                    manifest[str(it["idx"])] = "vieneu:" + h
                    print(f"    ✔ {it['idx']:03d} (VieNeu {e} ← {ref.parent.name}/{ref.stem[:28]})  {it['text'][:50]}", flush=True)
            if only_vieneu:
                if not force and all(manifest.get(str(i)) == "vieneu:" + h and has(i) for i in ids):
                    print(f"· {rname} câu {ids[0]}–{ids[-1]} (VieNeu, không đổi)")
                else:
                    read_vieneu()
                man_f.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
                continue
            pcm, used = None, None
            wavc = cache / f"{h}.wav"
            if use_edge:
                pass
            elif wavc.exists() and not force:
                pcm = wav_read(wavc)
            else:
                models = [pin.read_text().strip()] if pin.exists() else [m for m in MODELS if live_keys(m)]
                for model in models:
                    print(f"🎙️  Gemini {model} · {rname} ({role['gemini']}) câu {ids[0]}–{ids[-1]}: {len(ch)} câu, {sum(len(x['text']) for x in ch)} ký tự", flush=True)
                    try:
                        hi = 1.35 if len(ch) == 1 else 2.3  # gọi từng câu: dài quá 1.35× dự kiến ≈ đọc lặp lại / tự thêm lời → đọc lại
                        for attempt in range(1, 6 if len(ch) == 1 else 3):
                            raw = squeeze_silence(gemini_synth(prompt, role["gemini"], model))
                            secs, expect = len(raw) / 2 / SR, sum(len(x["text"].replace("*", "")) for x in ch) / 12.0 + len(ch) * 0.6
                            if expect * 0.4 < secs < expect * hi and (not role.get("verify") or len(ch) > 1 or verify_ok(raw, ch[0]["text"])):
                                pcm = normalize(raw)
                                break
                            print(f"    ⚠ audio {secs:.0f}s, dự kiến ~{expect:.0f}s → đọc lại", flush=True)
                            wav_write(cache / f"{h}-loai{attempt}.wav", raw)  # giữ lại để nghe kiểm tra
                        if pcm:
                            pin.write_text(model)
                            wav_write(wavc, pcm)
                            break
                    except DailyQuota as q:
                        mark_exhausted(q.model, q.wait)
                        print(f"    ⛔ {q.model} hết lượt hôm nay", flush=True)
                        if pin.exists():
                            break  # model đã ghim cho tập này hết lượt → dùng Edge cho cụm này
                    except Exception as e:
                        print(f"    ⛔ {e}", flush=True)
                        break
            if pcm:
                cuts, warn = split_points(pcm, [x["text"] for x in ch])
                for m in warn:
                    print(f"    ⚠ {m}")
                b = [0.0] + cuts + [len(pcm) / 2 / SR]
                for k, it in enumerate(ch):
                    seg = fade(pcm[int(b[k] * SR) * 2:int(b[k + 1] * SR) * 2])
                    save_line(it["idx"], seg, "wav")
                    manifest[str(it["idx"])] = h
                    print(f"    ✔ {it['idx']:03d} {b[k + 1] - b[k]:4.1f}s  {it['text'][:60]}")
            elif only_gemini:
                print(f"    ⏸ bỏ qua câu {ids[0]}–{ids[-1]} (chỉ Gemini)", flush=True)
                if not [m for m in ([pin.read_text().strip()] if pin.exists() else MODELS) if live_keys(m)]:
                    print("⛔ Hết lượt Gemini → dừng, mai chạy tiếp (câu đã xong được giữ lại)"); break
            elif not use_edge:  # Gemini hết lượt / lỗi: KHÔNG trộn engine → dừng cả tập
                man_f.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
                print("\n⛔ GEMINI HẾT LƯỢT/LỖI giữa chừng. Quy tắc: mỗi video chỉ MỘT engine, không trộn.\n"
                      f"   Dừng tại {rname} câu {ids[0]}–{ids[-1]}. Chạy lại CẢ TẬP bằng VieNeu:  tao-giong.py {ep} --vieneu", flush=True)
                sys.exit(3)
            else:  # Edge: chỉ khi vai được đặt rõ "engine": "edge" hoặc chạy với --edge
                print(f"🗣️  Edge · {rname} câu {ids[0]}–{ids[-1]}", flush=True)
                for it in ch:
                    save_line(it["idx"], None, "mp3")
                    asyncio.run(edge_one(it["text"], role["edge"], it, out / f"{it['idx']:03d}.mp3"))
                    manifest[str(it["idx"])] = "edge:" + h
                    print(f"    ✔ {it['idx']:03d} (Edge)  {it['text'][:60]}")
                    time.sleep(1.5)  # giãn nhịp gọi để Edge không chặn
            man_f.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    # dọn file của câu không còn trong kịch bản
    valid = {l["idx"] for l in lines}
    for f in out.iterdir():
        if f.suffix in (".wav", ".mp3") and f.stem.isdigit() and int(f.stem) not in valid:
            f.unlink()
    kind = lambda i: str(manifest.get(str(i), "")).split(":")[0] if ":" in str(manifest.get(str(i), "")) else "gemini"
    kinds = [kind(l["idx"]) for l in lines if has(l["idx"])]
    print(f"\nXong: {kinds.count('gemini')} câu Gemini, {kinds.count('vieneu')} câu VieNeu, {kinds.count('edge')} câu Edge → {out}")
    if len({k for k in kinds if k}) > 1 and not only_roles:
        print("⛔ TRỘN ENGINE trong một tập (vi phạm quy tắc: chỉ Gemini hoặc chỉ VieNeu). Chạy lại: tao-giong.py " + ep + " --vieneu", flush=True)
        sys.exit(2)


if __name__ == "__main__":
    main()
