"""Các lớp bối cảnh quán cà phê (dọc 9:16): nền, bàn, ghế, ly. Đẩy: TRANH_SLUG=toon-tranh-canh python tools/tranh-kaggle.py push episodes/canh-quan ; pull cùng thư mục."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
ST = "painterly 2D illustration, warm cinematic lamplight, soft shading, rich detailed textures, cozy vintage 1930s mood, no text, no people. "
GR = " Isolated on a pure solid flat bright green #00FF00 background, nothing else in the image, no shadow on the ground. "
items = {
 "canh-nen": dict(w=832, h=1472, seeds=[1, 2, 3, 4], p=ST + "Vertical interior of a cozy old coffee house seen straight on from the front at eye level: back wall with a large window glowing with pale daylight on the left, a wooden door with a small glass pane on the right, shelves of cups and jars on the wall, a warm hanging lamp, wooden plank floor with a patterned rug. The whole middle of the floor in front of the wall is EMPTY: no table, no chairs, no people, no furniture in the center."),
 "canh-ban": dict(w=1024, h=768, seeds=[1, 2, 3], p="A simple vintage wooden cafe table seen straight on from the front, round wooden top with four wooden legs fully visible, nothing on the table, painterly 2D illustration with soft warm shading." + GR),
 "canh-ghe": dict(w=768, h=1024, seeds=[1, 2, 3], p="A single vintage wooden cafe chair seen straight on from the front, high slatted back, four legs fully visible, painterly 2D illustration with soft warm shading." + GR),
 "canh-ly": dict(w=768, h=768, seeds=[1, 2], p="A white ceramic coffee cup on a saucer filled with dark coffee, seen from the front slightly above, handle on the right, painterly 2D illustration, no steam." + GR),
}
out = ROOT / "episodes/canh-quan"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
