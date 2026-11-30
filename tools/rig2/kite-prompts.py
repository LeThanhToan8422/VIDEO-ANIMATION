"""Tài nguyên FLUX để dựng lại film-kite.mp4: 6 phông dọc, vật (diều, xe, đèn, ghế, sào), chó, 3 nhân vật (sửa từ thân Coffin).
python tools/rig2/kite-prompts.py ; TRANH_SLUG=toon-tranh-canh python tools/tranh-kaggle.py push episodes/kite/tai-nguyen"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
im = Image.open(ROOT / "episodes/rig-coffin/coffin-than-s1.png").convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95); ref = base64.b64encode(b.getvalue()).decode()
ST = "soft-focus stylized 3D-render look, bright sunny summer park, shallow depth of field, no text, no people, no animals. "
GR = " Isolated on a pure solid flat bright green #00FF00 background, nothing else, no shadow on the ground. "
V = dict(w=832, h=1472, seeds=[1, 2, 3])
items = {
 "kite-bg-cong-vien": dict(V, p=ST + "Vertical view of a sunny park, blurred background with a white gazebo with a green roof, round bushy green trees, a sandy path and grass in the foreground, completely empty center."),
 "kite-bg-tan-soi": dict(V, p=ST + "Close view of the dense green leaves of a huge oak tree with a thick brown forking branch crossing the frame, bright sky patches, NO kite."),
 "kite-bg-goc-cay": dict(V, p=ST + "Vertical view of a huge dark brown oak trunk on the right side with a thick low branch, a blurred green park and blue sky on the left, grass and a sandy path at the bottom, empty."),
 "kite-bg-duong-den": dict(V, p=ST + "A park path seen at eye level, going away into blurred green trees, tall dark green Victorian lamp posts along the path, blue sky above, empty path."),
 "kite-bg-troi": dict(V, p=ST + "Bright blue summer sky with soft white clouds, the green top of a leafy hill and tree tops at the very bottom."),
 "kite-bg-xa": dict(V, p=ST + "Wide pulled-back view of a big old oak tree standing alone on a green lawn in a park, tiny distant trees and lamp posts, big blue sky with clouds above, empty lawn."),
 "kite-dieu": dict(w=768, h=768, seeds=[1, 2], p="A red and yellow diamond kite with a cross frame and a long string tail with blue and red triangle bunting flags, flat cartoon illustration, thick dark outline, front view." + GR),
 "kite-xe": dict(w=768, h=768, seeds=[1, 2], p="A small green park ranger electric cart seen straight from the front, open top with a steering wheel, two round cream headlights, an orange beacon light on the roof, flat cartoon illustration with thick dark outline." + GR),
 "kite-den": dict(w=512, h=1024, seeds=[1, 2], p="A tall dark green Victorian cast iron lamp post with a black lantern on top, flat cartoon illustration with thick dark outline." + GR),
 "kite-ghe": dict(w=1024, h=768, seeds=[1, 2], p="A wooden park bench with black iron sides seen from the front, flat cartoon illustration with thick dark outline." + GR),
 "kite-sao": dict(w=384, h=1024, seeds=[1, 2], p="A very long thin white pole with a small metal hook at the top and a red stripe, vertical, flat cartoon illustration with thick dark outline." + GR),
 "kite-cho": dict(w=832, h=1024, seeds=[1, 2, 3], p="A cute small tan and white dog with floppy brown ears and a red collar sitting and looking up, front view, flat cartoon illustration with thick dark outline, round cream belly." + GR),
 "kite-cho-chay": dict(w=1024, h=768, seeds=[1, 2], p="The same kind of small tan and white dog with floppy ears and red collar running to the right in full gallop, side view, flat cartoon illustration with thick dark outline." + GR),
}
KEEP = ("Edit this image. Redraw the character as {d}. Keep EXACTLY the same art style: thick dark-brown outline, flat colors with a soft light and shadow on the cream face, a bean-shaped body where head and torso are one rounded pill shape with a flat rounded bottom, NO arms and NO legs and no hands, the same plain solid bright green #00FF00 background, no shadow. ")
CH = {
 "maya": "a young girl: round cream-white head, long red hair gathered in a ponytail falling on one side, half-lidded bored eyes with flat eyebrows, a yellow dress with a red belt and two small red buttons",
 "bo": "Maya's dad: round cream-white head, short brown hair and a full brown beard, a blue plaid flannel shirt with a brown belt and a small gold buckle",
 "kiemlam": "a park ranger: round cream-white head, dark brown hair under a straw hat with a green band, a green uniform jacket with a yellow collar badge",
}
for k, d in CH.items(): items[f"kite-nv-{k}"] = {"w": 832, "h": 1024, "seeds": [1, 2], "ref": ref, "p": KEEP.format(d=d) + "View: straight from the front."}
out = ROOT / "episodes/kite/tai-nguyen"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
