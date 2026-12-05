"""Job vẽ ảnh tham chiếu 5 nhân vật nữ bản gợi cảm (thời trang, người lớn) -> episodes/ep05/job-anh-ref.json"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
BASE = ("Redraw reference 1: keep exactly the same face, eyes, hair style, hair colour and accessories, the same anime-meets-webtoon art style with bold clean outline, soft cel shading and a white sticker outline, "
        "but she is clearly a grown adult woman in her mid-twenties with a mature figure, and she wears a NEW sexier fashion outfit: %s "
        "Full body standing pose, confident flirty smile, plain light pastel background, no text, no letters. Tasteful glamorous fashion illustration, fully clothed, no nudity, no underwear, no school uniform.")
OUT = {
 "crush": "a tight pink off-the-shoulder cropped knit top with a deep plunging neckline showing cleavage and a bare midriff, a very short black micro mini pleated skirt, black thigh-high stockings with lace tops, pink-white sneakers, the pink hair bow, a curvy hourglass figure.",
 "bestie": "a tiny tight white crop tank top with a deep scoop neckline and the black bunny print showing cleavage and a bare midriff, a short cropped yellow puffer jacket slipping off her shoulders, tight black denim micro short shorts, white thigh-high socks, yellow sneakers, a curvy hourglass figure.",
 "rival": "a skin-tight black mini dress with a deep plunging neckline and cut-outs at the waist, a very short hem and a high slit, a black choker, black sheer thigh-high stockings with garter straps, black stiletto heeled boots, a small purple X hair clip, a curvy hourglass figure.",
 "side": "a tight white button-up blouse with most buttons undone showing deep cleavage and tied up above a bare midriff, a loosened red ribbon bow, a cream cardigan fallen off both shoulders, a very short tight navy mini skirt, sheer black thigh-high stockings, black high heels, round glasses and white bunny hair clips, a curvy hourglass figure.",
 "gamer": "a tiny black cat-print crop top with a deep plunging neckline and a bare midriff, an oversized black-and-purple jacket fallen off both shoulders, ultra-short black hot pants with a thigh strap and belt chain, purple striped thigh-high socks, the black cat-ear headphones and choker, a curvy hourglass figure.",
}
items = {k: {"p": BASE % v, "refs": [k], "w": 864, "h": 1152, "seeds": [11, 12, 13, 14]} for k, v in OUT.items()}
(ROOT / "episodes" / "ep05" / "job-anh-ref.json").write_text(json.dumps({"slug": "toon-ep05-ref", "refs_dir": "nhan-vat-moi/chuan", "items": items, "steps": 4, "guidance": 1.0}, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(items))
