"""QA giọng một tập Chuyện Tôi Kể: (1) đo đặc trưng âm thanh bằng code, (2) nhờ Gemini 3.5 flash-lite (model VĂN BẢN hiểu âm thanh, KHÔNG phải 3.8) nhận xét cảm xúc/nhấn nhá.
  .venv-tts/Scripts/python tools/ctk-qa-giong.py ep01 [--khong-gemini]
Ra: episodes/chuyen-toi-ke/<ep>/qa-giong.json + qa-giong.md (xếp theo mức đáng ngờ). Nhận xét của Gemini là ý kiến model khác, không phải tai người."""
import base64, importlib.util, io, json, sys, time, urllib.request, wave
from pathlib import Path
import numpy as np, soundfile as sf, librosa
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
ep = sys.argv[1]; D = ROOT / "episodes" / "chuyen-toi-ke" / ep
spec = importlib.util.spec_from_file_location("tg", ROOT / "tools" / "tao-giong.py"); tg = importlib.util.module_from_spec(spec); spec.loader.exec_module(tg)
S = json.loads((D / "spec.json").read_text(encoding="utf-8")); KS = tg.keys(); MODELS = ["gemini-3.5-flash-lite", "gemini-3.5-flash-lite", "gemini-3.5-flash"]  # 2.5-flash đã 404 với tài khoản này (3/12)

def dac_trung(x, sr):
    f0, vo, _ = librosa.pyin(x, fmin=70, fmax=400, sr=sr, frame_length=1024)
    f = f0[~np.isnan(f0)]; st = 12 * np.log2(f / np.median(f)) if len(f) > 10 else np.zeros(1)
    hop = int(sr * .02); env = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x) - hop, hop)])
    on = env > max(0.02, env.max() * .08); idx = np.where(on)[0]
    span = (idx[-1] - idx[0] + 1) * .02 if len(idx) else 0
    sil = on[idx[0]:idx[-1] + 1] if len(idx) else on; gaps = 0; run = 0; longest = 0
    for v in sil:
        if not v: run += 1
        else:
            if run * .02 > .25: gaps += 1
            longest = max(longest, run * .02); run = 0
    return {"pitch_range_st": round(float(np.percentile(st, 95) - np.percentile(st, 5)), 1), "pitch_sd_st": round(float(st.std()), 1),
            "loud_var_db": round(float(np.std(20 * np.log10(env[on] + 1e-6))), 1) if on.any() else 0, "noi_s": round(span, 1), "ngat_dai": gaps, "ngat_max_s": round(longest, 2),
            "lead_sil_s": round(float(idx[0] * .02), 2) if len(idx) else 0}

def hoi(x, sr, who, tone, text):
    b = io.BytesIO(); y = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(b, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())
    q = (f"Đây là một câu thoại hoạt hình hài tiếng Việt, lời gốc: «{text}». Vai: {who}. Cách đọc mong muốn: {tone}. Nghe kỹ rồi trả về JSON duy nhất, không giải thích ngoài JSON: "
         '{"chu_nghe_duoc":"chép lại đúng những gì nghe thấy","dung_loi":true/false,"cam_xuc_nghe_thay":"1-4 từ","hop_cach_doc":1-5,"nhan_nha":1-5,"tu_nhien":1-5,"loi_am_thanh":"tạp âm/méo/cắt cụt/đọc vấp nếu có, không thì rỗng","ghi_chu":"một câu ngắn"}')
    body = {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(b.getvalue()).decode()}}, {"text": q}]}], "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    for i in range(6):
        try:
            r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODELS[i % 3]}:generateContent", data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": KS[(i * 3 + 1) % len(KS)]})
            j = json.loads(json.load(urllib.request.urlopen(r, timeout=60))["candidates"][0]["content"]["parts"][0]["text"])
            if isinstance(j, list): j = next((d for d in j if isinstance(d, dict)), None)  # đôi khi model trả mảng
            if isinstance(j, dict): return j
        except Exception: time.sleep(4)
    return None

out = []; use_g = "--khong-gemini" not in sys.argv
for l in S["lines"]:
    x, sr = sf.read(D / "voice" / f"{l['id']}.wav", dtype="float32")
    if x.ndim > 1: x = x.mean(1)
    r = {"id": l["id"], "who": l["who"], "text": l["text"], "tone": l.get("tone", ""), "dur": round(len(x) / sr, 1), **dac_trung(x, sr)}
    if use_g: r["gemini"] = hoi(x, sr, l["who"], l.get("tone", ""), l["text"])
    out.append(r); g = r.get("gemini") or {}
    print(l["id"], l["who"], f"{r['dur']}s pitch{r['pitch_range_st']}st", "G:", g.get("hop_cach_doc"), g.get("nhan_nha"), g.get("tu_nhien"), g.get("loi_am_thanh", ""), flush=True)
    (D / "qa-giong.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

def muc(r):  # điểm đáng ngờ: cao = nên nghe
    g = r.get("gemini") or {}; s = 0
    if g and g.get("dung_loi") is False: s += 5
    if g.get("loi_am_thanh"): s += 4
    for k in ("hop_cach_doc", "nhan_nha", "tu_nhien"):
        if isinstance(g.get(k), (int, float)): s += max(0, 4 - g[k])
    if r["pitch_range_st"] < 4 and r["dur"] > 2: s += 1
    if r["ngat_max_s"] > 1.2 or r["lead_sil_s"] > 0.8: s += 1
    if not g: s += 2
    return s
out.sort(key=muc, reverse=True)
md = [f"# QA giọng {ep} (đo bằng code + Gemini 2.5 nghe; KHÔNG phải tai người)", "", "| # | câu | vai | điểm nghi | Gemini (hợp/nhấn/tự nhiên) | lỗi âm / ghi chú | pitch st | ngắt max |", "|---|---|---|---|---|---|---|---|"]
for r in out:
    g = r.get("gemini") or {}
    md.append(f"| {r['id']} | {r['text'][:40]} | {r['who']} | {muc(r)} | {g.get('hop_cach_doc','?')}/{g.get('nhan_nha','?')}/{g.get('tu_nhien','?')} {g.get('cam_xuc_nghe_thay','')} | {(g.get('loi_am_thanh') or '')} {g.get('ghi_chu','')} | {r['pitch_range_st']} | {r['ngat_max_s']} |")
(D / "qa-giong.md").write_text("\n".join(md), encoding="utf-8"); print("xong ->", D / "qa-giong.md")
