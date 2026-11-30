"""Giai đoạn 1: thân chính diện + nghiêng của Luffy/Zoro/Sanji (sửa từ thân coffin để GIỮ nét thân đậu) + nền boong tàu + vật làm bia.
python tools/rig2/op-prompts.py ; TRANH_SLUG=toon-tranh-op python tools/tranh-kaggle.py push episodes/op/than ; TRANH_SLUG=toon-tranh-canh python tools/tranh-kaggle.py push episodes/op/nen"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
def b64(p):
    im = Image.open(ROOT / p).convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95); return base64.b64encode(b.getvalue()).decode()
front, side = b64("episodes/rig-coffin/coffin-than-s1.png"), b64("episodes/rig-coffin-goc/coffin-nghieng-s1.png")
CH = {
 "luffy": "Monkey D. Luffy of One Piece: short messy black hair, a straw hat with a red band, a small scar under the left eye, a huge cheerful grin, an open red sleeveless vest showing a tan chest",
 "zoro": "Roronoa Zoro of One Piece: short green hair, three gold earrings on the left ear, a long vertical scar over the closed left eye, a stern serious face, a white open-collar shirt with a green sash around the waist",
 "sanji": "Sanji of One Piece: blond hair swept over the right eye, a curly eyebrow, a lit cigarette in the mouth, a thin goatee, a black suit jacket over a white shirt with a thin black tie",
}
KEEP = ("Edit this image. Redraw the character as {d}. Keep EXACTLY the same art style: thick dark-brown outline, flat clean colors, a bean-shaped body where head and torso are one rounded pill shape with a flat rounded bottom, NO arms and NO legs and no hands, the same plain solid bright green #00FF00 background, no shadow. ")
items = {}
for k, d in CH.items():
    items[f"op-{k}-front"] = {"w": 832, "h": 1024, "seeds": [1, 2, 3], "ref": front, "p": KEEP.format(d=d) + "View: straight from the front."}
    items[f"op-{k}-side"] = {"w": 832, "h": 1024, "seeds": [1, 2, 3], "ref": side, "p": KEEP.format(d=d) + "View: exact side profile facing RIGHT of the image, face in profile."}
out = ROOT / "episodes/op/than"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8")
ST = "painterly 2D illustration, warm cinematic sunset light, rich detail, no text, no people. "
GR = " Isolated on a pure solid flat bright green #00FF00 background, nothing else, no shadow on the ground. "
it2 = {
 "op-nen": dict(w=1344, h=768, seeds=[1, 2, 3, 4], p=ST + "Wide view of a wooden pirate ship deck at sunset seen from the side: wooden plank deck across the bottom third, ship railing and rope, a calm orange sea and big clouds in the background, a mast far at the left. The middle of the deck is EMPTY: no barrels, no crates, no people."),
 "op-da": dict(w=768, h=768, seeds=[1, 2, 3], p="A big round grey boulder, painterly 2D illustration with soft shading and a thin dark outline." + GR),
 "op-go": dict(w=768, h=768, seeds=[1, 2, 3], p="A thick cut tree log standing upright, about waist high, seen from the front, painterly 2D illustration with soft shading and a thin dark outline." + GR),
 "op-thung": dict(w=768, h=768, seeds=[1, 2, 3], p="A wooden crate with metal corners seen from the front, painterly 2D illustration with soft shading and a thin dark outline." + GR),
}
out = ROOT / "episodes/op/nen"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": it2}}, ensure_ascii=False), encoding="utf-8"); print(len(items), len(it2))
