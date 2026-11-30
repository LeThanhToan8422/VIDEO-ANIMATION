"""Vòng thêm chi tiết cho cao bồi hướng A (sửa từ cb-a-s3.png theo 6 điểm phê bình). python tools/rig2/cb2-chi-tiet.py ; push + kaggle-xep-hang.sh (xem CLAUDE.md)"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
im = Image.open(ROOT / "episodes/cb2/y-tuong/cb-a-s3.png").convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95); ref = base64.b64encode(b.getvalue()).decode()
BASE = ("Edit this image. Keep the same weary old cowboy character and the same art style (huge round head, even thick black outline, flat colors with soft cel shading and a bright highlight on the head) but refine and enrich him: "
        "1) make the hat about 35 percent bigger: a much wider brim, clearly wider than his shoulders, and a taller crown, sun-bleached tan with a visible bullet hole through the crown{hat}; "
        "2) make the gray-yellow handlebar mustache shorter and neater so the mouth area below it is clear and visible with a small mouth line, and remove the straw from the mouth; "
        "3) make the eyes bigger and rounder with large black pupils looking sideways nervously, and thick expressive gray eyebrows; "
        "4) replace the bandolier with a revolver holster on the belt whose leather strap is tied tight with a knot of string and a strip of tape, as if he is afraid of his own gun; "
        "5) vest details: one pink heart-shaped patch sewn on crookedly with visible stitching, two dented tin sheriff star badges, one plaid patch, a mismatched crooked button, a frayed red bandana, frayed edges and fine stitching lines, but NO tiny noise specks; "
        "6) cut the torso into a clean trapezoid ending at the belt with a big belt buckle; NO arms, NO hands, NO legs, NO feet. Plain solid bright green #00FF00 background, nothing else.")
V = {"v1": " and a small wildflower tucked into the hatband instead of the feather", "v2": " and both the bent feather and a small daisy tucked into the hatband"}
items = {f"cbd-{k}": {"w": 832, "h": 1024, "seeds": [1, 2, 3, 4], "ref": ref, "p": BASE.format(hat=v)} for k, v in V.items()}
out = ROOT / "episodes/cb2/chi-tiet"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
