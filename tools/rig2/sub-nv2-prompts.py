"""Nhân vật film-submarine THIẾT KẾ LẠI từ khung hình của video gốc (episodes/sub/ref/*.png): thân viên thuốc cao hẹp liền đầu, mặt trống, không tay chân.
python tools/rig2/sub-nv2-prompts.py ; push + kaggle-xep-hang.sh (CLAUDE.md)"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
def b64(p):
    im = Image.open(p).convert("RGB"); im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS); b = io.BytesIO(); im.save(b, "JPEG", quality=95); return base64.b64encode(b.getvalue()).decode()
KEEP = ("Edit this image. Redraw ONLY the main foreground character as a clean, crisp, high-resolution cartoon, keeping the EXACT proportions and silhouette of the original: a perfectly round smooth head sphere with soft cel shading sitting directly on a TALL NARROW capsule-shaped torso "
        "that is almost as wide as the head and about 1.5 to 2 times as tall as the head, with NO shoulders, NO sleeves, NO hands. Keep the outfit exactly as drawn (headwear, collar, tie, buttons, belt and buckle) printed flat on the capsule torso, thin dark outline. "
        "REMOVE the face completely: no eyes, no eyebrows, no nose, no mouth (a blank smooth head), {extra}REMOVE all arms, all legs, all text, captions and any other characters; the capsule torso simply ends with a rounded bottom. Plain solid bright green #00FF00 background, nothing else, no shadow.")
EXTRA = {"off": "but keep the thick round black glasses frames with EMPTY blank lenses (no eyes inside), ", "div1": "the round glass window of the helmet shows only a blank pale cream surface (no face), ", "div2": "the round glass window of the helmet shows only a blank pale cream surface (no face), "}
NAMES = ["capt", "rb", "cg", "mar2", "div1", "div2", "off", "mar1", "mar3"]
items = {f"sb2-{n}": {"w": 768, "h": 1024, "seeds": [1, 2, 3, 4], "ref": b64(ROOT / f"episodes/sub/ref/{n}.png"), "p": KEEP.format(extra=EXTRA.get(n, ""))} for n in NAMES}
out = ROOT / "episodes/sub/nv2"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
