"""QA ảnh một tập: nhờ Gemini 3.5 flash-lite (model văn bản hiểu ảnh, miễn phí) soi từng ảnh: chữ/watermark/logo lạ, nhân vật nhân đôi/thiếu, giải phẫu lỗi, nền trơn.
  .venv-tts/Scripts/python tools/ctk-qa-anh.py ep01   -> episodes/chuyen-toi-ke/<tập>/qa-anh.json   (ý kiến của model khác, không phải mắt người)"""
import base64, importlib.util, io, json, sys, time, urllib.request
from pathlib import Path
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "episodes" / "chuyen-toi-ke" / sys.argv[1]
sp = importlib.util.spec_from_file_location("tg", ROOT / "tools" / "tao-giong.py"); tg = importlib.util.module_from_spec(sp); sp.loader.exec_module(tg); KS = tg.keys()
S = json.loads((D / "spec.json").read_text(encoding="utf-8")); P = {i["id"]: i["prompt"] for i in S["images"]}
Q = ('Đây là một ảnh minh hoạ hoạt hình dùng trong video hài. Soi kỹ cả 4 góc ảnh. Trả về JSON duy nhất: {"chu_la":"mọi chữ/chữ ký/watermark/logo/thương hiệu nhìn thấy (kể cả rất nhỏ ở góc), rỗng nếu không có",'
     '"loi_giai_phau":"tay/chân/đầu thừa-thiếu, mặt méo, vật dính vào nhau, nếu có","nhan_vat_lap":true/false (có nhân vật bị nhân đôi ngoài ý muốn?),"nen":"trơn/đơn giản/chi tiết","do_nghiem_trong":0-3 (0 sạch, 3 phải làm lại)}')
out = {}
for iid in sorted(P):
    f = D / "img" / f"{iid}.png"; b = io.BytesIO(); Image.open(f).convert("RGB").save(b, "JPEG", quality=90)
    body = {"contents": [{"parts": [{"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}}, {"text": Q}]}], "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    r = None
    for t in range(6):
        try:
            req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent", data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": KS[(t * 3 + 1) % len(KS)]})
            j = json.loads(json.load(urllib.request.urlopen(req, timeout=60))["candidates"][0]["content"]["parts"][0]["text"])
            r = next((d for d in j if isinstance(d, dict)), None) if isinstance(j, list) else j; break
        except Exception: time.sleep(4)
    out[iid] = r; print(iid, (r or {}).get("do_nghiem_trong"), (r or {}).get("chu_la", "?")[:50], flush=True)
    (D / "qa-anh.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
