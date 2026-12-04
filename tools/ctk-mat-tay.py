"""Chuyện Tôi Kể: xuất bảng ảnh CẮT PHÓNG TO mặt/tay của từng ảnh để Claude/người xem mắt (máy lite bỏ lọt/báo nhầm nhiều).
Dùng: .venv-tts/Scripts/python tools/ctk-mat-tay.py <epNN> <thư-mục-ra> I12,I53,...   -> <ra>/<id>.png (ảnh gốc thu nhỏ + các crop mặt/tay)"""
import importlib.util, sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent
sp = importlib.util.spec_from_file_location("vk", ROOT / "tools" / "ctk-ve-kiem.py"); vk = importlib.util.module_from_spec(sp); sp.loader.exec_module(vk)
ep, out, ids = sys.argv[1], Path(sys.argv[2]), sys.argv[3].split(","); out.mkdir(parents=True, exist_ok=True)
for i in ids:
    f = ROOT / "episodes" / "chuyen-toi-ke" / ep / "img" / f"{i}.png"
    im = Image.open(f).convert("RGB"); W, H = im.size
    r = vk._call([vk._jpg(im), {"text": vk.DETECT}]) or {}
    cr = []
    for m in (r.get("muc") or [])[:8]:
        try: y0, x0, y1, x1 = m["hop"]
        except Exception: continue
        w, h = (x1 - x0) / 1000 * W, (y1 - y0) / 1000 * H
        if w < 24 or h < 24: continue
        b = (max(0, x0 / 1000 * W - w * .2), max(0, y0 / 1000 * H - h * .2), min(W, x1 / 1000 * W + w * .2), min(H, y1 / 1000 * H + h * .2))
        c = im.crop(tuple(int(v) for v in b)); k = 360 / max(c.size); c = c.resize((max(1, int(c.size[0] * k)), max(1, int(c.size[1] * k))), Image.LANCZOS)
        ImageDraw.Draw(c).text((4, 4), f"{m.get('loai')} {m.get('ai')}"[:30], fill=(255, 0, 0)); cr.append(c)
    sheet = Image.new("RGB", (1500, 400 + (400 if cr else 0)), "white"); sheet.paste(im.resize((711, 400)), (0, 0))
    x = 720
    for c in cr[:2]: sheet.paste(c, (x, 0)); x += c.size[0] + 8
    x = 0
    for c in cr[2:6]: sheet.paste(c, (x, 405)); x += c.size[0] + 8
    sheet.save(out / f"{i}.png"); print(i, len(cr), "crop")
