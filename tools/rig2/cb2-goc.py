"""Cao bồi: thân NGHIÊNG + TỪ SAU (không nón), nón nghiêng + từ sau, khẩu súng. python tools/rig2/cb2-goc.py ; push + kaggle-xep-hang.sh (CLAUDE.md)"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
def b64(p):
    im = Image.open(p).convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95); return base64.b64encode(b.getvalue()).decode()
body, hat = b64(ROOT / "episodes/cb2/tach/cbh-body-s2.png"), b64(ROOT / "episodes/cb2/tach/cbh-non-s2.png")
KEEP = ("Edit this image. Draw the SAME character (same gray messy hair, ears, gray handlebar mustache, red bandana, brown vest with the same patches and tin stars, belt, same thick black outline and flat colors) from a different camera angle. NO hat, NO arms, NO hands, NO legs. Plain solid bright green #00FF00 background, nothing else. ")
items = {
 "cbg-nghieng": {"w": 832, "h": 1024, "seeds": [1, 2, 3], "ref": body, "p": KEEP + "View: exact side profile facing RIGHT of the image: the face in profile with a big nose, one big round nervous eye, the mustache in profile, the ear, the red bandana, and the vest seen from the side."},
 "cbg-sau": {"w": 832, "h": 1024, "seeds": [1, 2, 3], "ref": body, "p": KEEP + "View: seen from directly BEHIND: the back of the gray messy hair, both ears, no face visible, the back of the red bandana with its knot, and the back of the brown vest with one big crooked star patch and stitching."},
 "cbg-non-nghieng": {"w": 832, "h": 768, "seeds": [1, 2, 3], "ref": hat, "p": "Edit this image. Draw the SAME cowboy hat (sun-bleached tan, frayed brim, bullet hole, daisies in the hatband, same outline and colors) in exact side profile facing right, the brim curving up at the ends. Only the hat, plain solid bright green #00FF00 background."},
 "cbg-non-sau": {"w": 832, "h": 768, "seeds": [1, 2, 3], "ref": hat, "p": "Edit this image. Draw the SAME cowboy hat (sun-bleached tan, frayed brim, daisies in the hatband, same outline and colors) seen from directly behind. Only the hat, plain solid bright green #00FF00 background."},
}
GR = " Isolated on a pure solid flat bright green #00FF00 background, nothing else, no shadow."
items["cbg-sung"] = {"w": 768, "h": 512, "seeds": [1, 2, 3], "p": "A big old six-shooter revolver pointing to the right, side view, wooden grip, a piece of rope tied in a knot around the barrel and a strip of white tape on it, flat cartoon illustration with thick black outline and soft shading." + GR}
out = ROOT / "episodes/cb2/goc"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
