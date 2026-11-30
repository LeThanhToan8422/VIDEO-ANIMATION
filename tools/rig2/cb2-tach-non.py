"""Tách nón: (1) thân KHÔNG nón, KHÔNG mỏm tay; (2) nón riêng. Từ cbd-v1-s3.png. python tools/rig2/cb2-tach-non.py ; push + kaggle-xep-hang.sh (CLAUDE.md)"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
im = Image.open(ROOT / "episodes/cb2/chi-tiet/cbd-v1-s3.png").convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95); ref = base64.b64encode(b.getvalue()).decode()
BODY = ("Edit this image. Keep the character EXACTLY identical (same face, eyes, eyebrows, gray mustache, ears, vest, patches, stars, holster with tied strap, red bandana, belt, outline and colors, same position and size) but: "
        "REMOVE THE HAT COMPLETELY and show his short messy gray hair on top of the head instead; REMOVE the flesh-colored arm stumps at both sides so the body is only the vest, shoulders and belt with a clean trapezoid shape and no arms and no hands. "
        "Plain solid bright green #00FF00 background, nothing else.")
HAT = ("Edit this image. Keep ONLY the cowboy hat exactly as drawn (sun-bleached tan, bullet hole, flowers in the hatband, frayed brim, same outline and colors, same size) seen from the front, and REMOVE the head, face, hair, body and everything else. "
       "Plain solid bright green #00FF00 background, nothing else.")
items = {"cbh-body": {"w": 832, "h": 1024, "seeds": [1, 2, 3], "ref": ref, "p": BODY}, "cbh-non": {"w": 832, "h": 768, "seeds": [1, 2, 3], "ref": ref, "p": HAT}}
out = ROOT / "episodes/cb2/tach"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
