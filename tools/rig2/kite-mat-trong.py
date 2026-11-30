"""Thân Maya / Bố / Kiểm lâm với MẶT TRỐNG (không mắt/mày/miệng) để vẽ biểu cảm bằng code. python tools/rig2/kite-mat-trong.py ; TRANH_SLUG=toon-tranh-canh python tools/tranh-kaggle.py push episodes/kite/than"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
CH = {"maya": 2, "bo": 2, "kiemlam": 1}
def b64(p):
    im = Image.open(p).convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95); return base64.b64encode(b.getvalue()).decode()
P = ("Edit this image. Keep the character EXACTLY identical: same position and size, same hair and beard and hat, same clothes and colors, same flat style with a soft light and shadow on the face, same body shape and outline, same plain green background. "
     "ONLY change the face: REMOVE the eyes, eyebrows, nose and mouth so the face is a completely blank smooth cream-white surface with nothing drawn on it (the beard stays). No arms, no legs.")
items = {f"kite-tt-{c}": {"w": 832, "h": 1024, "seeds": [1, 2, 3], "ref": b64(ROOT / f"episodes/kite/tai-nguyen/kite-nv-{c}-s{n}.png"), "p": P} for c, n in CH.items()}
out = ROOT / "episodes/kite/than"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
