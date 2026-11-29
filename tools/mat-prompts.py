"""Tạo prompts.json cho job FLUX 'mặt': với MỖI DÁNG gốc × MỖI CẢM XÚC × 3 độ mở miệng (dong/mo/mo-to) + 1 ảnh chớp mắt, sửa từ đúng ảnh dáng đó.
Chạy:  python tools/mat-prompts.py [dáng ...]   (mặc định: hero dung chong-hong)  →  episodes/cao-boi/mat2/prompts.json
Rồi:   TRANH_SLUG=toon-tranh-mat2 python tools/tranh-kaggle.py push episodes/cao-boi/mat2
       bash tools/kaggle-xep-hang.sh toon-tranh-mat2 output/kaggle-toon-tranh-mat2/kernel
       TRANH_SLUG=toon-tranh-mat2 python tools/tranh-kaggle.py pull episodes/cao-boi/mat2
Tên ảnh ra: m-<dáng>-<cảm xúc>-<dong|mo|mo-to>-s1.png, m-<dáng>-chop-s1.png"""
import base64, io, json, sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
BASES = {"hero": "episodes/cao-boi/hero-s1.png", "dung": "episodes/cao-boi/dang/dang-dung-s1.png", "chong-hong": "episodes/cao-boi/dang/dang-chong-hong-s1.png"}
KEEP = ("Edit this image. Keep the same cowboy character, the hat, hair, mustache, red scarf, clothes, body pose, hands, "
        "bold outline cartoon art style, colors and plain cream background exactly unchanged, same head position and size. Change ONLY the face expression: ")
# cảm xúc → (mắt/mày, ngậm, mở vừa, mở to)
EMO = {
    "binh-thuong": ("relaxed friendly eyebrows, calm open eyes", "mouth closed in a small gentle smile under the mustache", "mouth open speaking calmly", "mouth open wide in a big talking 'ah' shape"),
    "gian": ("eyebrows sharply furrowed and slanted down, glaring angry eyes", "mouth closed tight, teeth clenched, a vein on the forehead", "mouth open shouting angrily showing teeth", "mouth stretched extremely wide open roaring with rage"),
    "soc": ("eyebrows raised very high, huge wide round eyes with tiny pupils", "mouth small and tight, frozen in shock", "jaw dropped, mouth gaping open in shock", "jaw hanging fully open in a huge gasp"),
    "buon": ("eyebrows drooping sadly, big teary shiny eyes", "mouth in a trembling frown, a tear on the cheek", "mouth open wailing and crying, tears streaming", "mouth wide open bawling loudly, tears pouring"),
    "cuoi": ("eyes squeezed shut in joy as happy curved arcs, raised cheeks", "closed-mouth big grin", "mouth open laughing out loud", "mouth wide open roaring with laughter"),
    "dac-y": ("one eyebrow raised high, smug half-lidded eyes", "mouth closed in a sly smirk", "mouth open mid-sentence in a smug grin", "mouth wide open in a loud boastful laugh"),
    "so": ("eyebrows angled up in worry, wide trembling eyes, a sweat drop on the forehead", "mouth wavy and shaking, lips pressed", "mouth open screaming in fear", "mouth stretched wide open in a terrified scream"),
    "chan": ("eyebrows flat, half-closed bored deadpan eyes", "mouth a flat straight line", "mouth slightly open, speaking in a flat bored way", "mouth open in a long bored yawn"),
    "vui": ("eyebrows raised cheerfully, bright sparkling happy eyes", "mouth closed in a warm smile", "mouth open in a cheerful talk with a smile", "mouth wide open in an excited cheer"),
    "boi-roi": ("eyebrows tilted up awkwardly, eyes looking sideways, a blush on the cheeks", "mouth closed in a nervous wobbly smile", "mouth open stammering nervously, sheepish", "mouth open wide in an embarrassed 'eh?' with a sweat drop"),
    "nghi-ngo": ("one eyebrow raised and the other lowered, narrowed suspicious eyes looking sideways", "mouth closed and slightly twisted to one side", "mouth open mid-sentence, skeptical", "mouth open wide asking 'huh?!' suspiciously"),
    "quyet-tam": ("eyebrows low and firm, intense determined eyes", "mouth closed firm with a tight jaw", "mouth open speaking firmly and confidently", "mouth wide open shouting a battle cry"),
}
poses = [a for a in sys.argv[1:] if a in BASES] or list(BASES)
items = {}
for p in poses:
    im = Image.open(ROOT / BASES[p]).convert("RGB"); b = io.BytesIO(); im.save(b, "JPEG", quality=95); ref = base64.b64encode(b.getvalue()).decode()
    for k, (eyes, closed, m1, m2) in EMO.items():
        for suf, mouth in (("dong", closed), ("mo", m1), ("mo-to", m2)):
            items[f"m-{p}-{k}-{suf}"] = {"w": im.width, "h": im.height, "seeds": [1], "ref": ref, "p": KEEP + eyes + ", " + mouth + "."}
    items[f"m-{p}-chop"] = {"w": im.width, "h": im.height, "seeds": [1], "ref": ref, "p": KEEP + "both eyes closed in a blink, relaxed eyebrows, mouth closed in a small smile."}
out = ROOT / "episodes/cao-boi/mat2"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items), "ảnh")
