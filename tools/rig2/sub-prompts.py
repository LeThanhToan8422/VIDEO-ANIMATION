"""Tài nguyên FLUX để dựng lại film-submarine.mp4 (9:16): 8 phông + 9 nhân vật MẶT TRỐNG (mặt vẽ bằng code, miệng theo âm).
python tools/rig2/sub-prompts.py ; push 2 job + kaggle-xep-hang.sh (CLAUDE.md)"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
ST = "cinematic stylized 3D-render look, moody low-key lighting with volumetric haze and glowing light bulbs, shallow depth of field, no text, no people, no animals. "
V = dict(w=832, h=1472, seeds=[1, 2, 3])
bg = {
 "sub-hanhlang": "The long narrow interior corridor of a 1920s submarine torpedo room seen straight down its length: riveted steel walls, many rusty pipes and valves along the walls and ceiling, a row of warm yellow caged light bulbs receding into the dark, a steel grate floor, dim orange haze. The center of the corridor floor is empty.",
 "sub-bong-dem": "A foggy night harbor seen from a ship deck: a metal deck railing in the foreground, a dark sea, thick fog, a pale moon, distant glowing lights of another ship, the deck floor in the foreground empty.",
 "sub-bao": "A stormy rainy gray deck of a rescue ship in daylight dusk: wet metal deck floor, heavy rain streaks, dark ship superstructure with one glowing orange window in the background, mooring ropes and bollards, the deck center empty.",
 "sub-duoinuoc": "Deep dark teal underwater scene: faint light rays from above, floating particles, the huge dark steel hull of a sunken submarine on the left side, sandy seabed at the bottom, mysterious and cold, the center empty.",
 "sub-vo-tau": "Close view of the riveted dark steel hull of a sunken submarine underwater, dark teal water, a cable and a hose hanging, floating particles, cold light from above.",
 "sub-vanphong": "A small wartime navy office at night in the rain: a wooden desk with a green banker lamp and a telegraph device, a large rainy window glowing with city lights and orange light, bookshelves in shadow, the middle floor empty, moody warm and cold light.",
 "sub-bien-va-cham": "A foggy dark sea at night seen from far away: a ship with lit yellow windows in the fog, a pale moon, black water with small waves, cold blue and gray.",
 "sub-toi": "A very dark submarine compartment: nearly black, barely visible pipes and dials, one faint cold blue light, thick shadow, empty floor.",
}
items = {f"sb-{k}": dict(V, p=ST + v) for k, v in bg.items()}
out = ROOT / "episodes/sub/nen"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
STYLE = ("Cartoon character in a minimalist web-animation style: a perfectly round smooth cream-white head sphere with soft cel shading and a thin dark outline, a COMPLETELY BLANK FACE (no eyes, no eyebrows, no nose, no mouth drawn at all), "
         "a small plump pill-shaped torso with detailed clothing, front view, NO arms, NO hands, NO legs, NO feet, centered, plain solid bright green #00FF00 background, no shadow, no text. ")
CH = {
 "capt": "Head wearing a black peaked navy officer cap with a gold badge, dark brown hair at the sides; a cream khaki double-breasted uniform jacket with dark buttons, a black necktie and a black belt.",
 "mar1": "Head wearing a red headband tied around the forehead with brown hair; a pale blue sailor shirt with rolled sleeves and a white neckerchief.",
 "mar2": "Head wearing a black knit beanie pulled low; a navy blue pea coat with rows of buttons and a black belt.",
 "mar3": "Head with messy orange-red hair; a navy and white horizontal-striped sailor shirt with a red scarf tied around the neck.",
 "cg": "Head wearing a white coast guard peaked cap with gold trim and a bushy black full beard covering the lower face; a navy double-breasted coat with gold buttons.",
 "rb": "Head wearing a red knit cap with a small knob on top, brown hair at the sides; a pale gray shirt with a yellow scarf around the neck.",
 "off": "Head with a balding top and thin gray hair on the sides, large thick round black glasses frames (draw the glasses frames only as black rims, no eyes inside); a green wool jacket over a white shirt and tie.",
 "div1": "A round brass-gold diving helmet with a large round glass window in the front (the window shows a blank pale cream face area), rivets and a small pipe, on a pale green-gray canvas diving suit with a thick brown belt and a rope.",
 "div2": "A round copper-brown diving helmet with a large round glass window in the front (the window shows a blank pale cream face area), rivets, on a red canvas diving suit with a black belt.",
}
items = {f"sb-nv-{k}": {"w": 832, "h": 1024, "seeds": [1, 2, 3], "p": STYLE + v} for k, v in CH.items()}
out = ROOT / "episodes/sub/nv"; out.mkdir(parents=True, exist_ok=True)
(out / "prompts.json").write_text(json.dumps({"_flux": {"style": "", "items": items}}, ensure_ascii=False), encoding="utf-8"); print(len(items))
