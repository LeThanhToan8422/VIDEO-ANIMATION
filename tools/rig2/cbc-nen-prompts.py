"""Bối cảnh thị trấn miền Tây + vật cho video 'Cao bồi Tex' (FLUX). python tools/rig2/cbc-nen-prompts.py ; push + kaggle-xep-hang.sh (CLAUDE.md)"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
ST = "painterly 2D illustration, warm cinematic harsh noon light, rich detail, dusty wild west, no text, no people, no animals. "
GR = " Isolated on a pure solid flat bright green #00FF00 background, nothing else, no shadow on the ground. "
V = dict(w=1344, h=768, seeds=[1, 2, 3])
items = {
 "cbc-pho": dict(V, p=ST + "Wide view of the dusty main street of a small wild west town at noon seen from the side-front: wooden buildings on both sides with a saloon with swing doors at the left, a wooden water tower at the right, hitching posts, crooked signs, a wide empty dirt road in the middle that is completely empty, big blue sky."),
 "cbc-quan": dict(V, p=ST + "Close view of the front of a wild west saloon: wooden porch, swing doors, a hanging crooked sign with no readable text, barrels and a bench, dusty ground in front, empty center of the frame."),
 "cbc-dau": dict(V, p=ST + "A long straight empty dirt main street of a wild west town seen at eye level for a showdown, wooden buildings on both sides receding to the distance, a small clock tower far away at the end, heat haze, the middle of the road completely empty."),
 "cbc-samac": dict(V, p=ST + "Wide empty desert road at golden sunset with cacti, red rocks and a huge orange sun low on the horizon, a long straight dirt road leading far away, the middle empty."),
 "cbc-co-lan": dict(w=768, h=768, seeds=[1, 2], p="A round dry tumbleweed, painterly 2D illustration with thin dark outline." + GR),
 "cbc-quan-tai": dict(w=768, h=1024, seeds=[1, 2], p="A simple upright wooden coffin standing on its end, painterly 2D illustration with thin dark outline." + GR),
 "cbc-bang": dict(w=768, h=768, seeds=[1, 2], p="A crooked wooden wanted poster board with a blank paper nailed on it, painterly 2D illustration with thin dark outline." + GR),
 "cbc-ngua": dict(w=1024, h=768, seeds=[1, 2, 3], p="A tall brown horse standing in full side view facing right, with a very bored half-closed-eyes expression, big nostrils, messy mane, thick even black outline, flat colors with soft shading, cartoon style." + GR),
}
out = ROOT / "episodes/cao-boi-chien/nen"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
