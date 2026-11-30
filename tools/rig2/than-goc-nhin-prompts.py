"""Thân nhân vật ở góc nghiêng và từ phía sau (sửa từ thân chính diện coffin-than-s1.png). Đẩy: TRANH_SLUG=toon-tranh-rig python tools/tranh-kaggle.py push episodes/rig-coffin-goc"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
im = Image.open(ROOT / "episodes/rig-coffin/coffin-than-s1.png").convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95)
ref = base64.b64encode(b.getvalue()).decode()
KEEP = ("Edit this image. Draw the SAME character from a different camera angle, keeping the identical art style, thick dark-brown outline, flat colors, "
        "green knit beanie with pom-pom and tan cuff, big dark mustache, yellow raincoat with horizontal reflective stripe, bean-shaped body with one flat rounded bottom, plain solid bright green #00FF00 background, no shadow, no arms, no legs. ")
P = {
 "nghieng": "View: exact side profile, the character faces to the RIGHT of the image. Show the face in profile with the mustache and a small nose sticking out to the right, one closed tired eye, one gritted-teeth mouth line, the beanie pom-pom on top, and the raincoat from the side with its stripe.",
 "sau": "View: seen from directly BEHIND. Show the back of the head and the back of the beanie with pom-pom and cuff, small ears at both sides, NO face visible at all, and the plain back of the yellow raincoat with the horizontal stripe.",
}
items = {f"coffin-{k}": {"w": 832, "h": 1024, "seeds": [1, 2, 3], "ref": ref, "p": KEEP + v} for k, v in P.items()}
out = ROOT / "episodes/rig-coffin-goc"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
