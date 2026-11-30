"""Thân nhân vật theo ảnh mẫu của người dùng (đầu+thân liền khối đậu, không tay chân; tay chân vẽ bằng code dây cao su).
python tools/rig2/than-coffin-prompts.py ; TRANH_SLUG=toon-tranh-rig python tools/tranh-kaggle.py push episodes/rig-coffin"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
im = Image.open(ROOT / "episodes/rig-coffin/ref-coffin.png").convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95)
ref = base64.b64encode(b.getvalue()).decode()
KEEP = ("Edit this image. Redraw ONLY the character's body exactly as it is: the green knit beanie with pom-pom, the face with closed tired eyes, big dark mustache and gritted teeth, "
        "the yellow raincoat with the horizontal reflective stripe, the white shirt, the exact same bold dark-brown outline art style, colors and proportions. ")
END = (" Remove: the background (replace with a pure solid flat bright green #00FF00), the text, the lantern, the glow, ALL arms and ALL legs and hands (the bean-shaped body must have NO limbs at all, just head and torso as one rounded pill shape with a flat rounded bottom). "
       "Flat clean illustration, no lighting effects, no shadow. Whole body fully visible inside the frame.")
P = {"than": "", "than-mat-mo": " Make the mouth open wide as if shouting, showing teeth.", "than-mat-vui": " Make the eyes wide open and round and the mouth a big happy open smile."}
items = {f"coffin-{k}": {"w": 832, "h": 1024, "seeds": [1, 2, 3], "ref": ref, "p": KEEP + v + END} for k, v in P.items()}
items["coffin-den"] = {"w": 768, "h": 768, "seeds": [1, 2], "ref": ref, "p": "Edit this image. Keep ONLY the small oil lantern (black frame, glowing orange glass) exactly as drawn, nothing else; replace everything else with a pure solid flat bright green #00FF00 background. Flat illustration, no glow halo."}
out = ROOT / "episodes/rig-coffin"
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
