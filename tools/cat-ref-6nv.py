"""Cắt ô tham chiếu từ 6 bảng nhân vật + tạo job vẽ 6 nhân vật: python tools/cat-ref-6nv.py"""
import json
from pathlib import Path
from PIL import Image
D = Path(__file__).resolve().parent.parent / "nhan-vat-moi"
# (bảng, tên ô, hộp x0,y0,x1,y1) trên ảnh 1536x1024
C = [
 ("main", "mat", (1030, 70, 1175, 250)), ("main", "than", (15, 0, 420, 540)),
 ("crush", "mat", (900, 60, 1120, 270)), ("crush", "than", (15, 30, 345, 430)),
 ("bestie", "mat", (995, 60, 1180, 250)), ("bestie", "than", (15, 10, 330, 330)),
 ("rival", "mat", (1000, 60, 1185, 265)), ("rival", "than", (10, 30, 380, 470)),
 ("side", "mat", (990, 60, 1175, 245)), ("side", "than", (10, 10, 400, 480)),
 ("gamer", "mat", (1005, 50, 1180, 260)), ("gamer", "than", (10, 10, 415, 420)),
]
for b, n, box in C:
    Image.open(D / f"ref-bang-{b}.png").convert("RGB").crop(box).save(D / f"r6-{b}-{n}.png")
STY = ("Same character and exactly the same art style as the reference pictures: anime-meets-webtoon, bold clean outline with a thin white sticker-style border, soft cel shading, plain light pastel background matching the character colour. Full body standing pose, head to shoes, whole figure visible. Modest everyday outfit: knee-length or longer skirt/trousers, no bare midriff, no bare thighs, relaxed normal pose. No text, no letters.")
CH = {
 "main": ("A stylised cartoon boy whose whole head is a smooth solid glossy black round ball with big white sleepy eyes and red blush marks, bright green hoodie with white drawstrings, black baggy cargo pants with white side stripe, black-and-white sneakers, hands in pockets.", "bright green"),
 "crush": ("An adult woman about 22 with very long wavy dark burgundy-brown hair with full bangs and a pink hair bow, red-pink eyes, shy cute expression, pink-and-white colour-block hoodie with drawstrings, black pleated skirt reaching below the knees, black opaque tights, white-and-pink chunky sneakers.", "pink"),
 "bestie": ("An adult woman about 22 with reddish-brown hair in two messy double buns with a blue scrunchie and a yellow X hair clip, a few loose strands, cheerful open-mouth smile, orange-brown eyes, oversized yellow puffer jacket over a long white t-shirt with a black bunny print covering the waist, black skirt reaching below the knees, white socks, yellow-white sneakers.", "warm yellow"),
 "rival": ("An adult woman about 22 with very long wavy dark purple hair with full bangs and a purple X hair clip, violet eyes, cold aloof expression, arms crossed, oversized black hoodie with purple drawstrings, black pleated skirt reaching below the knees, black socks, black-white-purple sneakers.", "lavender"),
 "side": ("An adult woman about 22 with very long wavy orange-copper hair, a white bunny hair clip, big round black-framed glasses, brown eyes, curious surprised expression, beige cream cardigan over a white shirt with a red bow tie, navy pleated skirt reaching below the knees, white socks, beige sneakers.", "cream orange"),
 "gamer": ("An adult woman about 22 with short wavy silver-lavender hair, magenta eyes, black cat-ear gaming headset with pink paw print, black choker, playful grin with a small fang, oversized black-and-purple hooded jacket worn open over a long black t-shirt with a white cat face covering the waist, black knee-length shorts, striped black-purple socks, black-purple sneakers.", "lavender purple"),
}
items = {}
for b, (desc, col) in CH.items():
    items[f"{b}-toanthan"] = {"p": f"{STY} {desc} Background: soft {col} pastel.", "refs": [f"r6-{b}-mat", f"r6-{b}-than"], "w": 864, "h": 1152, "seeds": [1, 2, 3]}
    items[f"{b}-matcan"] = {"p": f"Close-up portrait, head and shoulders, same character and exactly the same art style as the reference pictures, bold outline with thin white sticker border, soft cel shading, plain soft {col} pastel background, no text. {desc}", "refs": [f"r6-{b}-mat", f"r6-{b}-than"], "w": 768, "h": 1024, "seeds": [1, 2]}
(D / "job-6nv.json").write_text(json.dumps({"slug": "toon-ve-6nv", "refs_dir": "nhan-vat-moi", "items": items, "steps": 4, "guidance": 1.0}, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(items), "mục")
