"""Biểu cảm khuôn mặt (ngậm/mở miệng) cho thân chính diện: FLUX sửa ảnh thân gốc, chỉ đổi mặt. python tools/rig2/mat-coffin-prompts.py
rồi TRANH_SLUG=toon-tranh-rig python tools/tranh-kaggle.py push episodes/rig-coffin-mat ; pull; python tools/rig2/doi-mat.py"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
im = Image.open(ROOT / "episodes/rig-coffin/coffin-than-s1.png").convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95)
ref = base64.b64encode(b.getvalue()).decode()
KEEP = ("Edit this image. Keep the character EXACTLY identical: same position, same size, same green beanie with pom-pom, same body shape, same yellow raincoat and stripe, same outline, same green background. "
        "Change ONLY the facial expression (eyes, eyebrows, mouth shape, mustache pose): ")
EMO = {
 "vui": "very happy: eyes wide open and round with a small sparkle, eyebrows raised, a big joyful smile",
 "buon": "very sad: eyes watery and looking down, eyebrows slanted up in the middle, mouth turned down in a deep frown, mustache drooping, one tear",
 "gian": "furious: eyebrows sharply slanted down, eyes glaring wide open, teeth clenched, nostrils flaring",
 "so": "terrified: eyes huge and wide with tiny pupils, eyebrows very high, a sweat drop on the forehead, mouth trembling",
 "soc": "shocked: eyes round and bulging, eyebrows high up, jaw dropped",
 "nghi-ngo": "suspicious: one eyebrow raised high, eyes narrowed and looking sideways, mouth flat and pressed",
 "dac-y": "smug and proud: eyes half closed, one eyebrow raised, a sly smirk pulled up on one side",
 "chan": "bored and tired: heavy half-lidded eyes, eyebrows flat, mouth flat and slightly down",
}
MOUTH = {"dong": " The mouth is CLOSED.", "mo": " The mouth is OPEN wide as if speaking loudly, showing teeth and tongue."}
items = {f"mat-{e}-{m}": {"w": 832, "h": 1024, "seeds": [1, 2], "ref": ref, "p": KEEP + d + "." + mo} for e, d in EMO.items() for m, mo in MOUTH.items()}
out = ROOT / "episodes/rig-coffin-mat"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
