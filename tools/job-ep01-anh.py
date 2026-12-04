"""Tạo 2 job vẽ cảnh tập 1 (16:9) -> episodes/ep01/job-anh-a.json, job-anh-b.json. Danh sách cảnh ở SHOTS. python tools/job-ep01-anh.py"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "episodes" / "ep01"
CHAR = {
 "main": "the cartoon boy with a smooth glossy black round ball head, big white eyes and red blush, wearing a bright green hoodie and black baggy cargo pants",
 "crush": "the adult woman with very long wavy dark burgundy-brown hair, full bangs and a pink hair bow, wearing a pink-and-white colour-block hoodie, a black knee-length pleated skirt and black tights",
 "bestie": "the adult woman with reddish-brown hair in two messy double buns, a blue scrunchie and a yellow X hair clip, wearing an oversized yellow puffer jacket over a white t-shirt with a black bunny print and a black knee-length skirt",
}
STY = "Same characters and exactly the same art style as the reference pictures: anime-meets-webtoon, bold clean outline, soft cel shading, vivid colours, detailed cosy apartment background, wide 16:9 cinematic composition. No text, no letters, no writing anywhere. Modest everyday clothes, wholesome comedy mood."
LV = "a cosy messy small apartment living room with a sofa, coffee table, window, wooden floor"
CLEAN = "a clean tidy small apartment living room with a sofa, coffee table, window, wooden floor"
# (id, nhân vật theo thứ tự ảnh tham chiếu, mô tả cảnh)
SHOTS = [
 ("s0a", [], "Establishing shot: a small modern apartment building exterior on a sunny morning, a window on the second floor, warm light, cute anime city street, no people."),
 ("s1a", ["main"], f"{LV} in the morning, mess everywhere: clothes thrown on the floor and snack wrappers. [A] lies sprawled lazily on the sofa holding a phone, bored half-lidded eyes."),
 ("s1b", ["main"], f"{LV}. Over-the-shoulder close view of [A] on the sofa holding a phone that glows with chat bubbles (no readable text), the phone is vibrating with small shake lines."),
 ("s1c", ["main"], f"{LV}. [A] leaps up off the sofa in shock, arms flung up, his phone flying through the air straight toward his face, motion lines, wide eyes, comedic."),
 ("s1d", ["main"], f"{LV}. [A] clutching his chest with both hands, huge pounding red heart drawn beside him with impact lines, a bar like a fast download progress bar glowing above, comedic panic."),
 ("s2a", ["main"], "An apartment entrance hall with a front door and a wall mirror. [A] stands looking at himself in the mirror in alarm, the messy living room visible behind him."),
 ("s2b", ["main"], f"{LV}. [A] sprints around cleaning at super speed, blurred speed lines, objects and clothes flying into a basket, dust cloud, comedic."),
 ("s2c", ["main"], f"{CLEAN}. [A] sits on the sofa upright in a very gentlemanly pose, legs crossed, hands folded, chin raised proudly, sparkles around, spotless room."),
 ("s2d", ["main", "crush"], "Apartment front door seen from inside. [A] opened the door and stands frozen, mouth open. [B] stands in the doorway with two big suitcases, smiling brightly and waving."),
 ("s2e", ["crush"], "A bright apartment hallway. [A] stands at the door holding the handles of two large suitcases, radiant cheerful smile, one hand waving, hearts and sparkles."),
 ("s2f", ["main", "crush"], "Apartment doorway. [A] stands stiff as a statue with a deep blush, [B] stands in front of him tilting her head with a smile and her suitcases beside her."),
 ("s2g", ["main"], f"{CLEAN}. [A] with a big thought bubble above his head showing a tiny wedding scene of a bride and groom with flowers (no text), dreamy blushing expression."),
 ("s2h", ["main", "crush"], f"{CLEAN}. [B] rolls two suitcases into the living room looking around happily, [A] follows behind awkwardly with stiff arms and a nervous smile."),
 ("s3a", ["main", "crush"], "A dining table in an apartment. [B] sits holding up a sheet of paper with a bulleted list (no readable text), [A] sits opposite her leaning forward eagerly."),
 ("s3b", ["main", "crush"], "Dining table, two-shot. [B] reads from her paper with a gentle smile; [A] nods very enthusiastically with a thumbs up."),
 ("s3c", ["main", "crush"], "Dining table. [A] has jumped to his feet shouting with fists clenched, [B] seated and startled with wide eyes and her paper in her hands."),
 ("s3d", ["main", "crush"], "Apartment kitchen and living area. [A] is busy doing chores: washing a mountain of dishes, a mop, a full laundry basket, sparkles on clean surfaces, exhausted but smiling. [B] in the background relaxing happily with a cup."),
 ("s4a", ["main"], "A cosy apartment kitchen in the evening. [A] wears a white apron and a tall chef hat, stirring a pot with steam rising, proud confident pose."),
 ("s4b", ["crush"], "A cosy apartment kitchen in the evening. [A] walks in sniffing the air with a curious pleased smile, a hand near her nose, soft evening light."),
 ("s4c", ["main", "crush"], "Dining table in the evening. [A] in apron and chef hat proudly presents a plate of strange dark green-grey mush with a flourish. [B] sits holding a fork, looking at the plate."),
 ("s4d", ["main", "crush"], "Dining table in the evening. [B] has just tasted a bite and grimaces with a wrinkled nose and teary eyes. [A] watches nervously with sweat drops."),
 ("s4e", ["main"], "A cosy kitchen at night. [A] slumps staring at the plate of dark mush in despair, a gloomy cloud above his head, faint green smoke rising from the plate."),
 ("s5a", ["main"], "An apartment hallway in the morning with a closed bathroom door. [A] is brushing his teeth with foam around his mouth and a toothbrush, turning his head towards the door with a worried look."),
 ("s5b", ["main"], "An apartment hallway. A closed bathroom door with steam leaking out under it. [A] stands right outside the door, hands raised helpfully, listening."),
 ("s5c", ["main"], "An apartment hallway beside the bathroom wall. [A] crouches next to exposed water pipes with a valve, gripping the valve wheel to turn it, concentrating."),
 ("s5d", ["main"], "An apartment hallway. A powerful jet of water bursts from the pipe valve straight into [A]'s face, splash and droplets everywhere, his eyes wide, comedic."),
 ("s5e", ["main"], "An apartment hallway. [A] sits dripping wet on the floor in a puddle, hair-less head shining wet, giving a shaky thumbs up with a dazed smile."),
 ("s6a", ["main", "bestie"], f"{LV} in the afternoon. [B] bursts in through the front door with both arms wide, shouting cheerfully. [A] on the sofa is raising a finger to his lips, panicking."),
 ("s6b", ["main", "crush", "bestie"], f"{CLEAN}. [C] stands loudly in the middle, [A] stands stiffly beside her, and [B] walks out of the kitchen holding a mug, looking curious."),
 ("s6c", ["main", "crush", "bestie"], f"{CLEAN}. [C] smirks slyly at [A]; [B] smiles innocently with a mug; [A] is sweating with a nervous face."),
 ("s6d", ["main", "bestie"], f"{CLEAN}. [A] grabs [B] by the collar of her jacket and shouts with a furious red face, [B] laughs out loud with her eyes closed."),
 ("s6e", ["main", "bestie"], f"{CLEAN}. [B] grins mischievously with tiny devil horns and a tail, [A] has a game-style health bar draining above his head, defeated slump."),
 ("s7a", ["main"], "A dark living room at night lit by a small lamp. [A] lies on the sofa wide awake staring at a closed bedroom door that has a warm light under it."),
 ("s7b", ["main"], "A dark living room at night. Close shot of [A] lying on the sofa holding up a phone showing a photo of a group of friends (tiny and unreadable), a soft glow on his face, a dreamy sigh."),
 ("s7c", ["crush"], "A living room at night, lamp light. [A] steps out of her bedroom in an oversized loose hoodie holding two glasses of water, sleepy gentle smile."),
 ("s7d", ["main", "crush"], "A living room at night, warm lamp light. [A] and [B] sit side by side on the sofa, [B] holding a glass of water, [A] sitting stiff and blushing."),
 ("s7e", ["main", "crush"], "A living room at night, dramatic warm light and a soft spotlight. [B] leans toward [A] with a serious look, [A] blushes intensely with wide eyes, dramatic romantic atmosphere."),
 ("s7f", ["main", "crush"], "A living room at night. [B] cheerfully holds up a phone charger cable with a bright smile. [A] stands frozen in shock with his jaw dropped, cracks of disbelief."),
 ("s7g", ["main", "crush"], "A living room at night. [A] lies face-down draped over the arm of the sofa in utter gloom, [B] beside him laughs warmly covering her mouth."),
 ("s8a", ["main"], "A bright apartment kitchen in the morning. [A] pours coffee from a coffee maker with one hand while holding a phone to his ear with the other, sleepy."),
 ("s8b", ["main"], "A bright apartment kitchen in the morning. [A] stands frozen with the phone against his ear and a cup in his hand, shocked face, coffee overflowing the cup."),
 ("s8c", ["main", "crush"], "A bright apartment kitchen in the morning. [A] slowly turns his head, [B] stands right behind him holding a cup with a gentle smile, tension."),
 ("s8d", ["main", "crush"], "An apartment dining table in the morning. [B] sits across from [A] with a gentle serious look, hands around her cup. [A] sits stiffly with sweat drops."),
 ("s8e", ["main", "crush"], "An apartment dining table in the morning. [B] smiles warmly and confidently. [A] is stunned with a giant glowing heartbeat shockwave behind him."),
 ("s8f", ["main", "crush", "bestie"], "An apartment dining area in the morning. [C] appears in the doorway laughing and pointing at them, [A] and [B] are sitting at the table, both startled."),
 ("s8g", ["main", "bestie"], f"{CLEAN}. [A] chases [B] around the sofa shouting angrily with fists raised, [B] runs away laughing, comedic chase lines."),
 ("s9a", ["main"], "A living room in the evening. [A] sits on the sofa smiling happily to himself, holding a phone, rosy sunset light, hearts floating."),
 ("s9b", ["main"], "A living room in the evening. Close shot of [A] looking at his phone with a puzzled face, the phone screen showing chat bubbles (no readable text)."),
 ("s9c", ["main", "crush"], "A living room in the evening, lightning flashing in the window behind. A door opens and [B] stands there smiling mysteriously, [A] on the sofa turned back in alarm."),
 ("s9d", ["main"], "A living room in the evening. [A] slowly turns his head to look straight at the viewer with a deadpan blank stare, tiny sweat drop, centered freeze-frame composition."),
]
def build(items, slug):
    out = {}
    for sid, chars, desc in items:
        letters = "ABC"; refs = chars
        ref_note = ("References in order: " + ", ".join(f"reference {i + 1} is {CHAR[c]}" for i, c in enumerate(chars)) + ". ") if chars else ""
        d = desc
        for i, c in enumerate(chars): d = d.replace(f"[{letters[i]}]", f"the character from reference {i + 1}")
        out[sid] = {"p": f"{STY} {ref_note}Scene: {d}", "refs": refs, "w": 1280, "h": 720, "seeds": [1, 2]}
    return {"slug": slug, "refs_dir": "nhan-vat-moi/chuan", "items": out, "steps": 4, "guidance": 1.0}
half = len(SHOTS) // 2
for name, part in (("a", SHOTS[:half]), ("b", SHOTS[half:])):
    (D / f"job-anh-{name}.json").write_text(json.dumps(build(part, f"toon-ep01-{name}"), ensure_ascii=False, indent=1), encoding="utf-8")
print(len(SHOTS), "canh;", half, "+", len(SHOTS) - half)
