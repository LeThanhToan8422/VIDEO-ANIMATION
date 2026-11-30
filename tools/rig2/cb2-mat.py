"""Biểu cảm cao bồi trên thân KHÔNG nón (cbh-body-s2): 7 cảm xúc x ngậm/mở. python tools/rig2/cb2-mat.py ; push + kaggle-xep-hang.sh (CLAUDE.md) ; pull ; python tools/rig2/cb2-doi-mat.py"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
im = Image.open(ROOT / "episodes/cb2/tach/cbh-body-s2.png").convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95); ref = base64.b64encode(b.getvalue()).decode()
KEEP = ("Edit this image. Keep the character EXACTLY identical: same position and size, same gray messy hair, same ears, same gray handlebar mustache shape and position, same vest, patches, stars, bandana, same even thick black outline and flat colors, same green background. "
        "Change ONLY the facial expression (eyes, eyebrows, mouth shape, cheeks, and the mustache pose slightly): ")
EMO = {
 "gian": "furious: eyebrows slammed sharply down, eyes glaring with tiny pupils, teeth gritted under the mustache",
 "so": "terrified (afraid of his own gun): eyes huge and round with tiny shaking pupils, eyebrows high and worried, a sweat drop on the forehead, mouth trembling",
 "soc": "shocked: eyes bulging round, eyebrows flying up, jaw dropped wide",
 "vui": "overjoyed: eyes wide and sparkling, eyebrows raised, a huge toothy smile under the mustache, rosy cheeks",
 "dac-y": "proud and smug: eyes half closed, one eyebrow high, chin up, a sly smirk lifting one side of the mustache",
 "buon": "sad and broke: watery droopy eyes looking down, eyebrows slanted up in the middle, mouth in a deep frown, mustache drooping, one tear",
 "nghi-ngo": "suspicious: one eyebrow raised high, the other low, eyes narrowed looking sideways, mouth flat and pressed",
}
MOUTH = {"dong": " The mouth is CLOSED.", "mo": " The mouth is OPEN wide as if shouting, showing teeth."}
items = {f"cbm-{e}-{m}": {"w": 832, "h": 1024, "seeds": [1, 2], "ref": ref, "p": KEEP + d + "." + mo} for e, d in EMO.items() for m, mo in MOUTH.items()}
out = ROOT / "episodes/cb2/mat"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
