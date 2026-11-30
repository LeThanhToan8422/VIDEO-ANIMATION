"""Giai đoạn 2: biểu cảm (ngậm/mở) cho thân chính diện đã chọn của Luffy/Zoro/Sanji. Đẩy: TRANH_SLUG=toon-tranh-op python tools/tranh-kaggle.py push episodes/op/mat ; pull ; python tools/rig2/op-doi-mat.py"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
CFG = json.loads((ROOT / "episodes/op/chon.json").read_text(encoding="utf-8"))
def b64(p):
    im = Image.open(p).convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95); return base64.b64encode(b.getvalue()).decode()
KEEP = ("Edit this image. Keep the character EXACTLY identical: same position, same size, same hair or hat, same clothes, scars and accessories, same body shape, same outline, same green background. "
        "Change ONLY the facial expression (eyes, eyebrows, mouth shape): ")
EMO = {
 "vui": "very happy: eyes wide open and bright, eyebrows raised, a huge joyful smile",
 "gian": "furious and fierce: eyebrows sharply slanted down, eyes glaring, teeth clenched",
 "dac-y": "smug and cool: eyes half closed, one eyebrow raised, a sly smirk pulled up on one side",
 "soc": "shocked: eyes round and bulging, eyebrows high up, jaw dropped",
}
MOUTH = {"dong": " The mouth is CLOSED.", "mo": " The mouth is OPEN wide as if shouting loudly, showing teeth."}
items = {}
for c in ("luffy", "zoro", "sanji"):
    ref = b64(ROOT / f"episodes/op/than/op-{c}-front-s{CFG[c + '_front']}.png")
    for e, d in EMO.items():
        for m, mo in MOUTH.items(): items[f"{c}-{e}-{m}"] = {"w": 832, "h": 1024, "seeds": [1, 2], "ref": ref, "p": KEEP + d + "." + mo}
out = ROOT / "episodes/op/mat"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
