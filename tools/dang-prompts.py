"""Tạo prompts.json cho job FLUX 'thư viện tư thế': sửa ĐÚNG ảnh Tex gốc (hero-s1.png) sang các dáng khác, giữ nguyên nhân vật + nét vẽ.
Chạy: python tools/dang-prompts.py  →  episodes/cao-boi/dang/prompts.json ; rồi
  TRANH_SLUG=toon-tranh-dang python tools/tranh-kaggle.py push episodes/cao-boi/dang  (+ tools/kaggle-xep-hang.sh toon-tranh-dang output/kaggle-toon-tranh-dang/kernel)
  TRANH_SLUG=toon-tranh-dang python tools/tranh-kaggle.py pull episodes/cao-boi/dang"""
import base64, io, json
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
im = Image.open(ROOT / "episodes/cao-boi/hero-s1.png").convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95)
ref = base64.b64encode(b.getvalue()).decode()
KEEP = ("Edit this image. Keep the same cowboy character: face, hat, hair, mustache, red scarf, vest with star badge, shirt, belt, pants, boots, "
        "bold outline cartoon art style, colors and the plain cream background exactly unchanged. Change ONLY the body pose and the facial expression to match: ")
END = " The whole body must be fully visible inside the frame including both boots, drawn at the same size as the original."
POSES = {
    "dung": "standing straight and relaxed facing the viewer, both arms hanging down at his sides, calm friendly face.",
    "chong-hong": "standing confidently with both hands on his hips, chest out, proud smug face.",
    "chi-tay": "pointing his right index finger straight at the viewer with an angry scolding face, other hand on hip, leaning forward slightly.",
    "nam-dam": "raising a clenched fist high in the air above his head, shouting angrily with mouth wide open, other fist clenched at his side.",
    "rut-sung": "quickly drawing a revolver from the holster on his hip with his right hand, knees slightly bent, focused intense face.",
    "ban": "aiming a revolver straight forward with both arms extended toward the viewer's side, one eye squinting, serious face, feet planted wide apart.",
    "nhay": "jumping high in the air in fright, both arms flung up, both legs bent and kicking, mouth wide open screaming, eyes huge.",
    "nga": "sitting flat on the ground after falling, legs stretched out in front, hat tilted crooked, dizzy swirling eyes, hands on the ground behind him.",
}
items = {f"dang-{k}": {"w": 832, "h": 1024, "seeds": [1, 2], "ref": ref, "p": KEEP + v + END} for k, v in POSES.items()}
out = ROOT / "episodes/cao-boi/dang"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items), "dáng")
