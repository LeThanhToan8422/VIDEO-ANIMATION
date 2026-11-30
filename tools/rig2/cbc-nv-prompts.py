"""Nhân vật phụ cho 'Cao bồi Tex': Bà Tám (chủ quán), Lão Quan (thợ đóng quan tài), Bà Cố (90 tuổi) + súng hai nòng, chó già, gà.
python tools/rig2/cbc-nv-prompts.py ; push + kaggle-xep-hang.sh (CLAUDE.md)"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
STYLE = ("Chibi cartoon character design sheet style: a huge round head with big round white eyes with black dot pupils, thick even black outline everywhere, flat colors with soft cel shading and a bright highlight on the head, "
         "a small clothed torso with lots of fine costume details, head and torso only: NO arms, NO hands, NO legs, NO feet, centered, front view, upper body ending at the waist, plain solid bright green #00FF00 background, no shadow, no text. ")
CH = {
 "batam": "A loud fat saloon barmaid: bright orange hair full of pink curlers, thick angry eyebrows, a gold front tooth, red lipstick smeared past the lips, a beer-foam mustache, a stained apron over a floral dress with a rolling pin stuck in the apron pocket, a dish towel over the shoulder, rosy sweaty cheeks.",
 "lao": "A creepy cheerful undertaker: a very pale long face with dark eye circles, tiny round glasses, a tall black top hat with a small tape measure coiled around its band, a yellow cloth measuring tape draped around his neck, a black frock coat with a white lily in the lapel, a small smug closed-mouth smile, a notebook sticking out of the pocket.",
 "bacco": "A tiny fierce 90-year-old great-grandmother: a white bun on top with a pencil stuck in it, enormous thick round glasses that magnify her eyes, deep wrinkles, a big toothy grin of oversized dentures, a crocheted lilac shawl pinned with big brooches over a purple flowered dress, a hearing aid, tough and scary look.",
}
items = {f"cbc-nv-{k}": {"w": 832, "h": 1024, "seeds": [1, 2, 3, 4], "p": STYLE + v} for k, v in CH.items()}
GR = " Isolated on a pure solid flat bright green #00FF00 background, nothing else, no shadow."
items["cbc-sung-bacco"] = {"w": 1024, "h": 512, "seeds": [1, 2], "p": "A comically long old double-barrel shotgun pointing to the right, side view, wooden stock with a crocheted doily wrapped on it, flat cartoon illustration with thick black outline and soft shading." + GR}
items["cbc-cho"] = {"w": 1024, "h": 768, "seeds": [1, 2], "p": "A scruffy old tired dog lifting its back leg to pee, side view facing right, flat cartoon illustration with thick black outline and soft shading." + GR}
items["cbc-ga"] = {"w": 768, "h": 768, "seeds": [1, 2], "p": "A small funny chicken wearing tiny swimming goggles, side view facing right, flat cartoon illustration with thick black outline and soft shading." + GR}
out = ROOT / "episodes/cao-boi-chien/nv"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
