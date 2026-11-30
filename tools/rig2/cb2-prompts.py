"""Bảng ý tưởng nhân vật cao bồi: 3 hướng thiết kế × 3 hạt (FLUX, không tham chiếu để giữ sáng tạo). python tools/rig2/cb2-prompts.py"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
STYLE = ("Chibi cartoon character design sheet style: a huge round head with big round white eyes with black dot pupils, thick even black outline everywhere, flat colors with soft cel shading and a bright highlight on the head, "
         "a small clothed torso with lots of fine costume details, the head and torso only: NO arms, NO hands, NO legs, NO feet, centered, front view, upper body ending at the belt, plain solid bright green #00FF00 background, no shadow, no text. ")
DIR = {
 "a": "An old weary cowboy: a very wide sun-bleached cowboy hat with a drooping brim, a bullet hole through the crown with a bent feather stuck in it, a thick drooping gray-yellow handlebar mustache full of dust, squinting tired eyes, freckles and stubble, a tattered patchwork leather vest with three differently colored patches, a dented tin sheriff star pinned crooked, a frayed red bandana, a bullet bandolier across the chest, a straw stalk chewed in the mouth.",
 "b": "A vain handsome dandy cowboy: a gigantic white Stetson hat with a silver concho hatband, a neatly trimmed small goatee, a shiny gold-tooth grin, big sparkling eyes, an embroidered flowery vest over a satin shirt, a turquoise bolo tie, a belt buckle as big as a dinner plate, but cheap details like one crooked button and a price tag still dangling.",
 "c": "A mysterious stranger cowboy: a black hat pulled low shadowing half of the face, one eye squinting and one eye wide, a diagonal scar across the cheek, a colorful striped serape poncho with frayed edges, an unlit cigar in the mouth, dust and wear stains, a low-slung holster strap, golden spurs hanging from the belt.",
}
items = {f"cb-{k}": {"w": 832, "h": 1024, "seeds": [1, 2, 3], "p": STYLE + v} for k, v in DIR.items()}
out = ROOT / "episodes/cb2/y-tuong"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
