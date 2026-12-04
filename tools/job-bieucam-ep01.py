"""Tạo job biểu cảm tập 1 (Main, Crush, Bestie): python tools/job-bieucam-ep01.py -> nhan-vat-moi/job-bieucam.json"""
import json
from pathlib import Path
from PIL import Image
D = Path(__file__).resolve().parent.parent / "nhan-vat-moi"
for b in ("main", "crush", "bestie"):  # cắt đầu + vai từ ảnh đã chọn làm tham chiếu
    im = Image.open(D / "chuan" / f"{b}.png").convert("RGB"); w, h = im.size
    im.crop((int(w * .1), 0, int(w * .9), int(h * .42))).save(D / f"e-{b}-dau.png")
STY = "Same character and exactly the same art style as the reference pictures: anime-meets-webtoon, bold clean outline with a thin white sticker-style border, soft cel shading, plain soft {col} pastel background, no text, no letters. Extreme close-up: head and shoulders only, the face fills most of the frame, cropped at the chest. Modest everyday clothes."
CH = {
 "main": ("green", "A stylised cartoon boy whose whole head is a smooth solid glossy black round ball with big white eyes and red blush marks, bright green hoodie with white drawstrings.", {
   "normal": "half-lidded sleepy bored eyes, flat mouth",
   "shocked": "huge wide round white eyes with tiny pupils, mouth wide open, sweat drops, jaw dropped",
   "embarrassed": "eyes looking away sideways, heavy red blush, both hands covering the lower face, flustered",
   "panic": "screaming in panic, wide eyes, big open mouth, hands on both sides of the head, tears of fright",
   "happy": "big happy smile with closed curved eyes, open mouth, joyful",
   "despair": "defeated hopeless face, droopy eyes, thin wavy mouth, a dark gloomy shade above the head, tear drops",
   "soaked": "face dripping wet with water drops running down, eyes squeezed shut, mouth open yelling",
   "love": "pink heart-shaped eyes, dreamy smile, deep blush",
   "angry": "furious shouting, angry eyebrows, mouth wide open, red anger vein mark",
   "deadpan": "blank empty stare, small round eyes, flat mouth, completely speechless"}),
 "crush": ("pink", "An adult woman about 22 with very long wavy dark burgundy-brown hair with full bangs and a pink hair bow, red-pink eyes, pink-and-white colour-block hoodie.", {
   "happy": "laughing happily with closed eyes and open mouth, hands on her cheeks",
   "shy": "shy gentle smile, soft blush, looking slightly down",
   "surprised": "wide eyes, small open mouth, surprised",
   "curious": "head tilted, curious look, one finger on her chin",
   "confess": "calm warm confident smile, looking straight at the viewer, soft blush",
   "teasing": "playful teasing smile, one eye winking",
   "disgust": "wrinkled nose, uneasy grimace after tasting something awful, eyes half closed",
   "laugh": "bursting out laughing, eyes shut, tears of laughter, mouth wide open"}),
 "bestie": ("warm yellow", "An adult woman about 22 with reddish-brown hair in two messy double buns with a blue scrunchie and a yellow X hair clip, orange-brown eyes, oversized yellow puffer jacket over a white t-shirt with a black bunny print.", {
   "cheerful": "huge cheerful open-mouth grin, making a V sign beside her face",
   "smug": "smug sly grin, one eyebrow raised, knowing look",
   "shocked": "hands on cheeks, wide eyes, mouth open, shocked",
   "laughing": "laughing out loud, eyes closed, mouth wide open, holding her stomach",
   "excited": "sparkling stars in her eyes, very excited, both fists clenched near her chin",
   "innocent": "innocent wide smile, tilted head, pretending to know nothing",
   "worried": "tiny sheepish smile with a sweat drop, awkward"}),
}
items = {}
for b, (col, desc, ex) in CH.items():
    for k, e in ex.items():
        items[f"{b}-{k}"] = {"p": f"{STY.format(col=col)} {desc} Expression: {e}.", "refs": [f"r6-{b}-mat", f"e-{b}-dau"], "w": 768, "h": 896, "seeds": [1, 2]}
(D / "job-bieucam.json").write_text(json.dumps({"slug": "toon-ve-bc", "refs_dir": "nhan-vat-moi", "items": items, "steps": 4, "guidance": 1.0}, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(items), "bieu cam x2 seed =", len(items) * 2, "anh")
