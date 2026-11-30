"""Thân Luffy/Zoro/Sanji theo BẢNG MẪU CỦA NGƯỜI DÙNG (episodes/op2/ref-sheet.png): chibi đầu to + trang phục đầy đủ; bỏ tay, bàn tay, chân, giày
(tay chân là dây đen + chấm tròn/giày đen vẽ bằng code). python tools/rig2/op2-prompts.py ; TRANH_SLUG=toon-tranh-op2 python tools/tranh-kaggle.py push episodes/op2/than"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
sheet = Image.open(ROOT / "episodes/op2/ref-sheet.png").convert("RGB")
CROPS = {"luffy": (20, 0, 580, 1024), "zoro": (570, 0, 1010, 1024), "sanji": (1030, 0, 1494, 1024)}
SIZE = {"luffy": (560, 1024), "zoro": (448, 1024), "sanji": (464, 1024)}
KEEP = ("Edit this image. Keep the character's head, face, hair or hat, ears, earrings, scars, cigarette, and ALL clothing from the neck down to the bottom of the shorts, robe or jacket EXACTLY as drawn: same flat colors, same even black outline. "
        "REMOVE both arms, both black round hands, both legs and both shoes, and also remove any swords or props and the floor shadow. Leave only the head and the clothed body ending at the bottom of the clothes. "
        "Plain solid bright green #00FF00 background, nothing else. ")
items = {}
(ROOT / "episodes/op2/ref").mkdir(parents=True, exist_ok=True)
for c, box in CROPS.items():
    im = sheet.crop(box); im.save(ROOT / f"episodes/op2/ref/{c}.png"); b = io.BytesIO(); im.save(b, "JPEG", quality=95)
    items[f"op2-{c}-front"] = {"w": SIZE[c][0], "h": SIZE[c][1], "seeds": [1, 2, 3], "ref": base64.b64encode(b.getvalue()).decode(), "p": KEEP}
out = ROOT / "episodes/op2/than"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
