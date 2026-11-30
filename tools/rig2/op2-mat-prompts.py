"""Giai đoạn 2 của bản chibi (op2): thân NGHIÊNG + biểu cảm ngậm/mở cho thân chính diện đã chọn.
python tools/rig2/op2-mat-prompts.py ; TRANH_SLUG=toon-tranh-op2 python tools/tranh-kaggle.py push episodes/op2/mat"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
CFG = json.loads((ROOT / "episodes/op2/chon.json").read_text(encoding="utf-8"))
def b64(p):
    im = Image.open(p).convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95); return base64.b64encode(b.getvalue()).decode()
SIZE = {"luffy": (560, 1024), "zoro": (448, 1024), "sanji": (464, 1024)}
KEEP = ("Edit this image. Keep the character EXACTLY identical: same size and position, same hair or hat, same clothes, scars and accessories, same flat colors, same even black outline, same big round white eyes with black dot pupils drawing style, same plain green background. "
        "Change ONLY the facial expression (eyes, eyebrows, mouth shape): ")
EMO = {"vui": "very happy: eyes wide and bright, eyebrows raised, a huge joyful open smile",
       "gian": "furious and fierce: eyebrows sharply slanted down, eyes glaring with small pupils, teeth clenched",
       "dac-y": "smug and cool: eyes half closed, one eyebrow raised, a sly smirk pulled up on one side",
       "soc": "shocked: eyes huge and round with tiny pupils, eyebrows high up, jaw dropped"}
MOUTH = {"dong": " The mouth is CLOSED.", "mo": " The mouth is OPEN wide as if shouting loudly."}
items = {}
for c in ("luffy", "zoro", "sanji"):
    ref = b64(ROOT / f"episodes/op2/than/op2-{c}-front-s{CFG[c]}.png"); w, h = SIZE[c]
    items[f"{c}-side"] = {"w": w, "h": h, "seeds": [1, 2, 3], "ref": ref, "p": "Edit this image. Draw the SAME headless-limb character (head and clothed body only, NO arms, NO legs, NO hands, NO shoes) in exact side profile facing RIGHT of the image: face in profile with a small nose, same hair or hat, same clothes and colors, same even black outline, plain solid bright green #00FF00 background."}
    for e, d in EMO.items():
        for m, mo in MOUTH.items(): items[f"{c}-{e}-{m}"] = {"w": w, "h": h, "seeds": [1, 2], "ref": ref, "p": KEEP + d + "." + mo}
out = ROOT / "episodes/op2/mat"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
