"""Tạo prompts.json cho job FLUX 'đổi mặt': mỗi cảm xúc 2 ảnh (miệng ngậm + miệng mở nói) sửa từ ĐÚNG ảnh Tex gốc (hero-s1.png).
Chạy:  python tools/mat-prompts.py  →  episodes/cao-boi/mat/prompts.json ;  rồi  TRANH_SLUG=toon-tranh-mat python tools/tranh-kaggle.py push episodes/cao-boi/mat"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
im = Image.open(ROOT / "episodes/cao-boi/hero-s1.png").convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95)
ref = base64.b64encode(b.getvalue()).decode()
KEEP = ("Edit this image. Keep the same cowboy character, the hat, hair, mustache, red scarf, clothes, body pose, raised hand on the hat brim, "
        "bold outline cartoon art style, colors and plain cream background exactly unchanged, same head position and size. Change ONLY the face expression: ")
EMO = {
    "binh-thuong": ("relaxed friendly eyebrows, calm open eyes", "mouth closed in a small gentle smile under the mustache", "mouth open speaking calmly"),
    "gian": ("eyebrows sharply furrowed and slanted down, glaring angry eyes", "mouth closed tight, teeth clenched, a vein on the forehead", "mouth wide open shouting angrily showing teeth"),
    "soc": ("eyebrows raised very high, huge wide round eyes with tiny pupils", "mouth small and tight, frozen in shock", "jaw dropped, mouth gaping wide open in shock"),
    "buon": ("eyebrows drooping sadly, big teary shiny eyes", "mouth in a trembling frown, a tear on the cheek", "mouth open wailing and crying, tears streaming"),
    "cuoi": ("eyes squeezed shut in joy as happy curved arcs, raised cheeks", "closed-mouth big grin", "mouth wide open laughing out loud"),
    "dac-y": ("one eyebrow raised high, smug half-lidded eyes", "mouth closed in a sly smirk", "mouth open mid-sentence in a smug grin"),
    "so": ("eyebrows angled up in worry, wide trembling eyes, a sweat drop on the forehead", "mouth wavy and shaking, lips pressed", "mouth open screaming in fear"),
    "chan": ("eyebrows flat, half-closed bored deadpan eyes", "mouth a flat straight line", "mouth slightly open, speaking in a flat bored way"),
}
items = {}
for k, (eyes, closed, openm) in EMO.items():
    items[f"mat-{k}-dong"] = {"w": 832, "h": 1024, "seeds": [1], "ref": ref, "p": KEEP + eyes + ", " + closed + "."}
    items[f"mat-{k}-mo"] = {"w": 832, "h": 1024, "seeds": [1], "ref": ref, "p": KEEP + eyes + ", " + openm + "."}
items["mat-chop"] = {"w": 832, "h": 1024, "seeds": [1], "ref": ref, "p": KEEP + "both eyes closed in a blink, relaxed eyebrows, mouth closed in a small smile."}
out = ROOT / "episodes/cao-boi/mat"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items), "ảnh")
