"""Chuyện Tôi Kể: sinh ảnh + kiểm ngay + làm lại ảnh lỗi (vòng lặp từng ảnh).
  .venv-tts/Scripts/python tools/ctk-anh-lap.py ep01 [--seed N] [--thu 3] [--lai G01,G07]   (--lai: ép làm lại các ảnh đó)
Mỗi ảnh: FLUX -> Gemini 3.5 flash-lite soi (chữ/watermark, giải phẫu, nhân vật nhân đôi, ĐÚNG BIỂU CẢM & đủ cường điệu) -> lỗi thì đổi seed + nhấn mạnh rồi vẽ lại.
Ảnh bị loại lưu ở img_loi/, kết quả ở qa-lap.json. Đây là ý kiến của model, không phải mắt người."""
import base64, importlib.util, io, json, sys, time, urllib.request
from pathlib import Path
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent; T = ROOT / "tools"
def mod(name, f):
    sp = importlib.util.spec_from_file_location(name, T / f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
CI = mod("ci", "ctk-images.py"); TG = mod("tg", "tao-giong.py"); KS = TG.keys()
a = sys.argv[1:]; ep = a[0]
seed = int(a[a.index("--seed") + 1]) if "--seed" in a else 11
maxtry = int(a[a.index("--thu") + 1]) if "--thu" in a else 3
force = set(a[a.index("--lai") + 1].split(",")) if "--lai" in a else set()
D = ROOT / "episodes" / "chuyen-toi-ke" / ep; S = json.loads((D / "spec.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(D)); from emo import EMO
first = {sh["image"]: sh["lines"][0] for sh in S["shots"]}
IMG = D / "img"; BAD = D / "img_loi"; IMG.mkdir(exist_ok=True); BAD.mkdir(exist_ok=True)
QAF = D / "qa-lap.json"; QA = json.loads(QAF.read_text(encoding="utf-8")) if QAF.exists() else {}
EXTRA = ["", " Make the facial expression MUCH MORE exaggerated and rubbery, clearly readable from far away.",
         " Simplify the composition, ONLY the characters named, clean background, no text or logos anywhere, anatomically correct hands and bodies, SUPER exaggerated comedic face."]

def qa(path, prompt, emo):
    b = io.BytesIO(); Image.open(path).convert("RGB").save(b, "JPEG", quality=88)
    q = ('Đây là ảnh hoạt hình cho video hài. Cảnh cần vẽ: "' + prompt[:700] + '". Biểu cảm mong muốn: "' + emo + '". Soi RẤT KHẮT KHE như một giám đốc nghệ thuật. Bước 1: với TỪNG nhân vật, ĐẾM số tay, bàn tay, chân, tai, mắt, đuôi; so với cơ thể bình thường (2 tay, 2 chân...). Một bàn tay thừa (vd tay chống hông mà còn hai bàn tay bám vật khác) là LỖI NẶNG. Bước 2: soi 4 góc tìm chữ. Trả JSON duy nhất: '
         '{"dem_chi_the":"mỗi nhân vật: số tay/bàn tay/chân/tai/mắt đếm được","chu_la":"chữ/chữ ký/watermark/logo nhìn thấy, rỗng nếu không có","loi_giai_phau":"tay/chân/đầu thừa-thiếu, mặt méo, vật dính nhau, rỗng nếu ổn",'
         '"nhan_vat_lap":true/false (nhân vật bị nhân đôi ngoài ý muốn),"dung_canh":true/false (đúng nhân vật, hành động, đạo cụ trong mô tả),'
         '"dung_cam_xuc":true/false (CHỈ true nếu nét mặt khớp biểu cảm mong muốn VÀ cường điệu CỰC ĐẠI kiểu hoạt hình hài: mắt/miệng biến dạng rõ, đọc được từ xa; mặt chỉ hơi nhếch/ngầu/nghiêm = false),"do_nghiem_trong":0-3 (0 hoàn hảo, 2 có lỗi giải phẫu/thừa chi tiết, 3 phải làm lại; ĐẾM sai chi thể => tối thiểu 2),"ly_do":"một câu ngắn"}')
    body = {"contents": [{"parts": [{"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}}, {"text": q}]}], "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    for t in range(6):
        try:
            req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent", data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", "x-goog-api-key": KS[(t * 3 + 1) % len(KS)]})
            j = json.loads(json.load(urllib.request.urlopen(req, timeout=60))["candidates"][0]["content"]["parts"][0]["text"])
            return next((d for d in j if isinstance(d, dict)), None) if isinstance(j, list) else j
        except Exception: time.sleep(4)
    return None

def diem(r):  # điểm lỗi, càng thấp càng tốt; None = không kiểm được
    if not r: return 5
    return (r.get("do_nghiem_trong", 0) or 0) + (2 if r.get("chu_la") else 0) + (2 if r.get("nhan_vat_lap") else 0) + (1 if not r.get("dung_canh", True) else 0) + (2 if not r.get("dung_cam_xuc", True) else 0)

CI.ensure_comfy()
for k, im in enumerate(S["images"]):
    iid = im["id"]; f = IMG / f"{iid}.png"
    if f.exists() and iid not in force and iid in QA: continue
    emo = EMO.get(first[iid], "")
    if first[iid] == "004": emo = "(cảnh không có nhân vật: bỏ qua tiêu chí biểu cảm, dung_cam_xuc=true)"
    best = None; t0 = time.time()
    if f.exists() and iid not in force:  # ảnh đã có nhưng chưa kiểm (vd ảnh sinh trước khi có vòng lặp)
        r = qa(f, im["prompt"], emo); best = (diem(r), f.read_bytes(), r, 0)
        if best[0] <= 1: QA[iid] = {"lan": 0, "diem": best[0], **(r or {})}; print(f"[{k+1}] {iid} ok sẵn (điểm {best[0]})", flush=True); QAF.write_text(json.dumps(QA, ensure_ascii=False, indent=1), encoding="utf-8"); continue
    for at in range(maxtry):
        try: png = CI.gen(im["prompt"] + EXTRA[min(at, 2)] + ", " + CI.STYLE, seed + k * 101 + at * 1009, im.get("w", 1344), im.get("h", 768))
        except Exception as e: print(f"  lỗi vẽ {iid}: {e}", flush=True); time.sleep(10); CI.ensure_comfy(); continue
        tmp = BAD / f"_tmp.png"; tmp.write_bytes(png); r = qa(tmp, im["prompt"], emo); d = diem(r)
        print(f"  {iid} lần {at+1}: điểm {d} | {(r or {}).get('ly_do','?')} | chữ:{(r or {}).get('chu_la','')[:30]}", flush=True)
        if best is None or d < best[0]:
            if best is not None: (BAD / f"{iid}_t{best[3]+1}.png").write_bytes(best[1])
            best = (d, png, r, at)
        else: (BAD / f"{iid}_t{at+1}.png").write_bytes(png)
        if d <= 1: break
    f.write_bytes(best[1]); QA[iid] = {"lan": best[3] + 1, "diem": best[0], **(best[2] or {})}
    print(f"[{k+1}/{len(S['images'])}] {iid} xong, điểm {best[0]} (lần {best[3]+1}, {time.time()-t0:.0f}s)", flush=True)
    QAF.write_text(json.dumps(QA, ensure_ascii=False, indent=1), encoding="utf-8")
(BAD / "_tmp.png").unlink(missing_ok=True)
print("HẾT", flush=True)
