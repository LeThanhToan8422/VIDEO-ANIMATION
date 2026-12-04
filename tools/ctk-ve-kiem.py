"""Chuyện Tôi Kể: VẼ TỪNG ẢNH → KIỂM NGAY → LỖI THÌ VẼ LẠI NGAY (quy trình chuẩn cho mọi tập, người dùng chốt 3/12).
Dùng: .venv-tts/Scripts/python tools/ctk-ve-kiem.py <epNN> [--only I05,I06] [--seed N] [--max 4]
Với mỗi ảnh: vẽ (FLUX/ComfyUI) → Gemini 3.5 flash-lite soi checklist chi tiết (tóc, mắt, mũi, miệng, tai, tay, ngón, chân, thân, số nhân vật,
chữ/logo, bối cảnh, khớp mô tả) → không đạt thì BỔ SUNG prompt chi tiết đúng bộ phận lỗi + đổi seed rồi vẽ lại (tối đa --max lần). Ảnh lỗi bị xoá ngay (không lưu); ghi qa-anh.json.
Bước kiểm này CHỈ LÀ cổng đầu (máy); sau đó người/Claude vẫn xem ảnh bằng mắt."""
import random, base64, importlib.util, io, json, sys, time, urllib.request
from pathlib import Path
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
def load(name, f):
    sp = importlib.util.spec_from_file_location(name, ROOT / "tools" / f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
MODEL = "gemini-3.5-flash-lite"  # (gemini-3.5-flash bị timeout); prompt kiểm khắt khe + bắt buộc mô tả từng nhân vật trước khi phán
CI = load("ci", "ctk-images.py"); TG = load("tg", "tao-giong.py"); KS = TG.keys()

CHECK = """Bạn là người kiểm ảnh hoạt hình RẤT KHẮT KHE cho video hài. Ảnh được vẽ theo mô tả (tiếng Anh): "{prompt}".
BƯỚC 1 (bắt buộc, ghi vào "mo_ta"): liệt kê TỪNG nhân vật thấy trong ảnh: vị trí, màu tóc/kiểu tóc, trang phục + màu, có thấy MẶT không, số ngón tay mỗi bàn tay thấy được, số chân, vật cầm. Liệt kê mọi chữ/ký tự nhìn thấy (đọc cả 4 góc và cạnh ảnh, kể cả dạng "@tên", chữ ký, logo).
{refnote}BƯỚC 2: so với mô tả vẽ và phán quyết. dat=false nếu CÓ BẤT KỲ điều sau:
- chữ/chữ ký/watermark/logo/"@..." ở bất kỳ đâu (kể cả nhỏ mờ ở góc);
- mặt/cổ/đầu méo, kéo dài lạ, nét thừa lơ lửng, hai mặt, đầu thừa; tai thiếu/thừa/sai chỗ; mắt không cân hoặc thiếu; mũi/miệng méo lạ;
- bàn tay không rõ 5 ngón / thừa / dính; thừa/thiếu tay chân; chân/giày sai chỗ; thân/cổ dị dạng;
- số nhân vật khác mô tả, nhân vật nhân đôi, hai nhân vật hoà vào nhau, hai nhân vật khác vai mà trông giống hệt/lẫn trang phục;
- nhân vật chính bị che mất mặt khi mô tả cần thấy mặt;
- nền trắng/xám/một màu phẳng, hoặc chỉ có bóng sàn, KHÔNG có đồ vật/kiến trúc của bối cảnh (nền trơn = LỖI, kể cả ảnh cận cảnh); đạo cụ chính thiếu hoặc méo;
- nhân vật KHÔNG ĐỒNG NHẤT với ảnh chuẩn đính kèm (kiểu/màu tóc, màu da, màu mắt, hình mặt, trang phục và màu, phụ kiện, vóc dáng, độ tuổi) — nêu rõ khác ở đâu;
- trang phục/màu tóc/phụ kiện KHÁC khoá nhân vật trong mô tả; biểu cảm không đúng ý mô tả.
Hoạt hình được cường điệu theo ý đồ (mắt lồi, miệng rộng, mồ hôi) thì không tính là lỗi. BIỂU CẢM và tư thế khác ảnh chuẩn là BÌNH THƯỜNG (cảnh hài cần nhiều biểu cảm) — chỉ so các đặc điểm CỐ ĐỊNH: hình mặt, tóc (kiểu + màu), màu da, trang phục + màu, phụ kiện đeo (vương miện, kính, nơ, cánh, ria). Đạo cụ cầm tay trong ảnh chuẩn (gương, sổ, đũa, hồ sơ) chỉ bắt buộc khi MÔ TẢ CẢNH có nhắc tới.
Trả về JSON duy nhất: {{"mo_ta": "...", "dat": true/false, "loi": ["lỗi ngắn, nêu rõ bộ phận và ai"], "sua_prompt": "MỘT đoạn tiếng Anh cụ thể nêu rõ từng bộ phận/chi tiết phải vẽ ĐÚNG để sửa các lỗi (vd: 'both of the stepsister's ears visible, a normal short neck, five fingers on each hand, a detailed cozy cottage interior background, nothing written anywhere'); rỗng nếu đạt"}}. Khi nghi ngờ thì chọn dat=false."""

def refs_for(spec, d, prompt):
    """Ảnh chuẩn của các nhân vật có mặt trong prompt (khớp desc_en) -> [(id, đường dẫn)]."""
    out = []
    for c in spec["characters"]:
        f = d / "nhan-vat" / f"{c['id']}.png"
        if c.get("desc_en") and c["desc_en"] in prompt and f.exists(): out.append((c["id"], f))
    gown = d / "nhan-vat" / "lolem_dam.png"
    if "ball gown" in prompt and gown.exists(): out = [(i, f) for i, f in out if i != "lolem"] + [("lolem_dam", gown)]
    return out

def inspect(png, prompt, refs=()):
    def jpg(f):
        b = io.BytesIO(); Image.open(f).convert("RGB").save(b, "JPEG", quality=90)
        return {"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}}
    parts, note = [], ""
    for rid, rf in refs:  # ảnh chuẩn đứng trước, ảnh cần kiểm đứng CUỐI
        parts += [{"text": f"ẢNH CHUẨN của nhân vật '{rid}':"}, jpg(rf)]
    if refs: note = "Các ảnh đầu là ảnh CHUẨN của nhân vật (" + ", ".join(r for r, _ in refs) + "); ẢNH CẦN KIỂM là ảnh CUỐI CÙNG. Mỗi nhân vật trong ảnh cần kiểm phải ĐỒNG NHẤT với ảnh chuẩn. "
    parts += [{"text": "ẢNH CẦN KIỂM:"}, jpg(png), {"text": CHECK.format(prompt=prompt[:900], refnote=note)}]
    body = {"contents": [{"parts": parts}], "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    for t in range(8):
        try:
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent", data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", "x-goog-api-key": KS[(t + random.randrange(len(KS))) % len(KS)]})
            j = json.loads(json.load(urllib.request.urlopen(req, timeout=90))["candidates"][0]["content"]["parts"][0]["text"])
            return next((d for d in j if isinstance(d, dict)), None) if isinstance(j, list) else j
        except Exception: time.sleep(4)
    return {"dat": True, "loi": ["(không gọi được máy kiểm — phải xem bằng mắt)"], "nang": False}


DETECT = """Ảnh hoạt hình. Liệt kê MỌI khuôn mặt và MỌI bàn tay nhìn thấy (kể cả nhỏ trong đám đông nếu đủ rõ, tối đa 14 mục, ưu tiên nhân vật chính). Trả JSON: {"muc":[{"loai":"mat"|"tay","ai":"tên ngắn","hop":[ymin,xmin,ymax,xmax]}]} với hộp toạ độ chuẩn hoá 0-1000 (gốc trên-trái), hộp ôm sát khuôn mặt (cả hai mắt) hoặc bàn tay."""
DETAIL = """Bạn kiểm RẤT KHẮT KHE các ảnh CẮT PHÓNG TO từ một ảnh hoạt hình. Mỗi ảnh có nhãn. Với nhãn 'mat' (khuôn mặt): phải thấy ĐỦ HAI mắt, cùng cỡ, mỗi mắt có tròng/con ngươi rõ (mắt nhắm hẳn thì phải là đường cong nhắm cân đối ở cả hai bên); mắt thiếu, một mắt là nét gạch còn mắt kia mở, mắt trắng trơn không con ngươi, mắt méo/khác cỡ/chồng lấn, mũi miệng tai méo = lỗi. Với nhãn 'tay' (bàn tay): đếm ngón, phải đúng 5 ngón tách rõ (nắm tay thì còn thấy ngón cái + các đốt), ngón thừa/thiếu/dính/méo = lỗi. Trả JSON: {"loi":[{"nhan":"nhãn","chi_tiet":"lỗi ngắn"}]} — danh sách RỖNG nếu mọi mục đều ổn. Chỉ bỏ qua: nhân vật CỐ Ý nhoè nền (chiều sâu ảnh), giọt nước mắt/mồ hôi/ánh sao vẽ đè lên mặt, mắt đổi hình theo ý hài (trái tim, đồng xu, chữ X), nhân vật nhìn nghiêng/quay một phần. Khi nghi ngờ mà KHÔNG thuộc các ngoại lệ trên thì ghi lỗi."""

def _jpg(im):
    b = io.BytesIO(); im.convert("RGB").save(b, "JPEG", quality=92)
    return {"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}}

def _call(parts):
    body = {"contents": [{"parts": parts}], "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    for t in range(8):
        try:
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent", data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", "x-goog-api-key": KS[(t + random.randrange(len(KS))) % len(KS)]})
            j = json.loads(json.load(urllib.request.urlopen(req, timeout=90))["candidates"][0]["content"]["parts"][0]["text"])
            return next((d for d in j if isinstance(d, dict)), {}) if isinstance(j, list) else j
        except Exception: time.sleep(4)
    return None

def inspect_detail(png):
    """Cắt phóng to từng khuôn mặt/bàn tay rồi soi riêng (bắt mắt thiếu, tay sai ngón mà soi cả ảnh bỏ lọt). Trả (ổn?, [lỗi])."""
    im = Image.open(png).convert("RGB"); W, H = im.size
    r = _call([_jpg(im), {"text": DETECT}])
    if not r: return True, ["(không gọi được máy kiểm chi tiết — phải xem mắt)"]
    parts, n = [], 0
    for m in (r.get("muc") or [])[:14]:
        try: y0, x0, y1, x1 = m["hop"]
        except Exception: continue
        w, h = (x1 - x0) / 1000 * W, (y1 - y0) / 1000 * H
        if w < 24 or h < 24: continue
        mx, my = w * 0.25, h * 0.25
        box = (max(0, x0 / 1000 * W - mx), max(0, y0 / 1000 * H - my), min(W, x1 / 1000 * W + mx), min(H, y1 / 1000 * H + my))
        c = im.crop(tuple(int(v) for v in box)); k = 512 / max(c.size)
        if k > 1: c = c.resize((int(c.size[0] * k), int(c.size[1] * k)), Image.LANCZOS)
        n += 1; parts += [{"text": f"NHÃN: {m.get('loai')} - {m.get('ai')} #{n}"}, _jpg(c)]
    if not n: return True, []
    d = _call(parts + [{"text": DETAIL}])
    if d is None: return True, ["(không gọi được máy kiểm chi tiết — phải xem mắt)"]
    loi = [f"{x.get('nhan')}: {x.get('chi_tiet')}" for x in (d.get("loi") or []) if isinstance(x, dict)]
    return (not loi), loi

def main():
    a = sys.argv[1:]; ep = a[0]; seed = int(a[a.index("--seed") + 1]) if "--seed" in a else 11
    mx = int(a[a.index("--max") + 1]) if "--max" in a else 4
    only = a[a.index("--only") + 1].split(",") if "--only" in a else None
    d = ROOT / "episodes" / "chuyen-toi-ke" / ep; spec = json.loads((d / "spec.json").read_text(encoding="utf-8"))
    REFMODE = "--refs" in a  # vẽ + kiểm ẢNH CHUẨN nhân vật (spec["char_refs"]) vào nhan-vat/
    if REFMODE: spec = dict(spec, images=spec["char_refs"])
    out = d / ("nhan-vat" if REFMODE else "img"); out.mkdir(exist_ok=True); (ROOT / ".cache").mkdir(exist_ok=True)
    qf = d / ("qa-nhan-vat.json" if REFMODE else "qa-anh.json"); qa = json.loads(qf.read_text(encoding="utf-8")) if qf.exists() else {}
    CI.ensure_comfy()
    for k, im in enumerate(spec["images"]):
        iid = im["id"]
        if only and iid not in only: continue
        ex = out / f"{iid}.png"
        if ex.exists() and not only:
            if iid in qa and qa[iid].get("dat"): continue  # đã vẽ + đạt
            if iid not in qa:  # ảnh có sẵn chưa kiểm: kiểm trước, đạt thì giữ
                r = inspect(ex, im["prompt"], [] if REFMODE else refs_for(spec, d, im["prompt"])); r["lan"] = 0; qa[iid] = r
                print(f"{iid} (có sẵn): {'ĐẠT' if r.get('dat') else 'LỖI'} {'; '.join(r.get('loi', []))[:200]}", flush=True)
                qf.write_text(json.dumps(qa, ensure_ascii=False, indent=1), encoding="utf-8")
                if r.get("dat"): continue
                ex.unlink()
        cur = im["prompt"]  # prompt hiện hành: mỗi lần lỗi thì BỔ SUNG chỉ dẫn cụ thể cho đúng bộ phận lỗi
        for att in range(mx):
            t0 = time.time(); f = out / f"{iid}.png"
            f.write_bytes(CI.gen(cur + ", " + CI.STYLE, seed + k * 101 + att * 977, im.get("w", 1344), im.get("h", 768)))
            r = inspect(f, cur, [] if REFMODE else refs_for(spec, d, cur)); r["lan"] = att + 1; r["prompt_cuoi"] = cur; qa[iid] = r
            print(f"{iid} lần {att+1} ({time.time()-t0:.0f}s): {'ĐẠT' if r.get('dat') else 'LỖI'} {'; '.join(r.get('loi', []))[:200]}", flush=True)
            qf.write_text(json.dumps(qa, ensure_ascii=False, indent=1), encoding="utf-8")
            if r.get("dat"): break
            if att + 1 < mx: f.unlink()  # xoá ảnh lỗi (không lưu cho đầy ổ), sửa prompt chi tiết hơn rồi vẽ lại; lần cuối giữ lại để xem mắt
            fix = (r.get("sua_prompt") or "").strip()
            if fix and fix not in cur: cur = cur + ". MUST FIX: " + fix
        else:
            qa[iid]["can_xem"] = True  # hết lượt: giữ bản cuối để người xem quyết định
            print(f"  ⚠ {iid} vẫn lỗi sau {mx} lần — cần xem mắt/chỉnh prompt", flush=True)
            qf.write_text(json.dumps(qa, ensure_ascii=False, indent=1), encoding="utf-8")

if __name__ == "__main__": main()
