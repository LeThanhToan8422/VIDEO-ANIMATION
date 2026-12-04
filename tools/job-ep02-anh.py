"""Tạo 2 job vẽ cảnh tập 2 (16:9) -> episodes/ep02/job-anh-a.json, job-anh-b.json. python tools/job-ep02-anh.py"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "episodes" / "ep02"
CHAR = {
 "main": "the cartoon boy with a smooth glossy black round ball head, big white eyes and red blush, wearing a bright green hoodie and black baggy cargo pants",
 "crush": "the adult woman with very long wavy dark burgundy-brown hair, full bangs and a pink hair bow, wearing a pink-and-white colour-block hoodie, a black knee-length pleated skirt and black tights",
 "bestie": "the adult woman with reddish-brown hair in two messy double buns, a blue scrunchie and a yellow X hair clip, wearing an oversized yellow puffer jacket over a white t-shirt with a black bunny print and a black knee-length skirt",
 "rival": "the adult woman with long wavy dark purple hair, purple eyes and a small purple X hair clip, wearing an oversized black hoodie with the arms crossed, a black knee-length pleated skirt, black socks and sneakers",
 "side": "the adult woman with long wavy orange hair, round glasses, white bunny hair clips, wearing a white shirt with a red bow, a cream cardigan and a navy knee-length pleated skirt",
 "gamer": "the adult woman with short silvery-lavender hair, pink eyes, black cat-ear headphones, a black choker, wearing an open black-and-purple jacket over a black cat-print t-shirt, black shorts and purple striped socks",
}
STY = "Same characters and exactly the same art style as the reference pictures: anime-meets-webtoon, bold clean outline, soft cel shading, vivid colours, detailed cosy apartment background, wide 16:9 cinematic composition. No text, no letters, no writing anywhere. Modest everyday clothes, wholesome comedy mood."
LV = "a clean cosy apartment living room with a sofa, coffee table, big window, wooden floor"
KT = "a cosy apartment kitchen with a counter, stove and dining table"
TB = "a round thought bubble with small bubble dots floating above the head, containing"
# (id, nhân vật theo thứ tự ảnh tham chiếu, mô tả cảnh)
SHOTS = [
 # Cảnh 1 – sáng, bếp, trứng
 ("s1a", ["main", "crush"], f"{KT}, morning. [A] sits dreamily on a sofa-side chair at the dining table with floating hearts around him, watching [B] who stands cooking at the stove with a frying pan, her back half turned."),
 ("s1b", ["crush"], f"{KT}, morning. [A] turns from the stove holding a spatula and a frying pan with a friendly curious smile, asking a question, soft morning sunlight."),
 ("s1c", ["main"], f"{KT}, morning. [A] sits at the dining table flustered, waving both hands and grinning nervously with a big blush."),
 ("s1d", ["crush", "main"], f"{KT}, morning. [A] stands with the frying pan, flat deadpan look at [B] who sits at the table grinning awkwardly. A thought bubble with a small heart floats above [A]."),
 ("s1e", ["main", "crush"], f"{KT}, morning. [A] looks up startled with wide white eyes and a small open mouth, a lightning-bolt effect over his head. [B] stands behind him tilting her head, innocent and puzzled."),
 ("s1f", ["main"], "A dark dramatic background with speed lines and flashing lightning in purple and black. Close view of [A] gripping his own head with both hands, eyes wide in disbelief, sweat drops."),
 # Cảnh 2 – Bestie
 ("s2a", ["bestie", "main"], f"{LV}, morning. [A] bursts in the front door carrying a big paper bag of snacks, arms wide, cheerful grin. [B] is sitting on the sofa looking toward her."),
 ("s2b", ["main", "bestie"], f"{LV}. [A] sits on the sofa blushing bright red, waving his hands in denial. [B] leans in with a sly teasing smirk."),
 ("s2c", ["bestie"], f"{LV}. Close view of [A] with a smug sly smile, one eyebrow raised, {TB} a tiny blank thought-cloud."),
 ("s2d", ["main", "bestie"], f"{LV}. [A] jumps up shouting with fists clenched and a furious red face, [B] looks innocent with a hand on her chest."),
 ("s2e", ["bestie"], f"{LV}. [A] stands thoughtfully with a finger on her chin, {TB} a locked door with a padlock and two tiny silhouettes of people (no text)."),
 ("s2f", ["main", "bestie"], f"{LV}. [A] jumps in front of the door with both arms spread, panicking. [B] looks at him confused with a raised eyebrow."),
 ("s2g", ["bestie"], f"{LV}. [A] stands holding her chin dreamily, {TB} a pizza, a bucket of fried chicken and a juicy burger (no text), sparkles."),
 ("s2h", ["main", "bestie"], f"{LV}. [A] points an accusing finger at [B], sweating. [B] squints suspiciously with her arms crossed."),
 ("s2i", ["bestie", "main"], f"{LV}. [A] challenges with a smirk and a pointing finger, hand on hip. [B] stands rigid, sweat dripping, looking at her."),
 ("s2j", ["bestie", "main"], f"{LV}. [A] laughs shaking her head, one hand lifted. [B] sits down relieved with a nervous smile."),
 # Cảnh 3 – Rival
 ("s3a", ["rival"], f"{LV}, rainy morning with rain on the big window. [A] stands in the doorway with her arms crossed, a cool unimpressed look, her head slightly tilted."),
 ("s3b", ["main", "rival"], f"{LV}, rainy. [A] sits on the sofa waving politely with a friendly smile. [B] stands with her arms crossed looking away coolly."),
 ("s3c", ["rival"], f"{LV}, rainy. Close shot of [A] glaring sideways with a suspicious frown, eyebrows low."),
 ("s3d", ["rival"], f"{LV}. [A] stands with her arms crossed trying to look angry but blushing, {TB} a mirror reflecting her hair with sparkles (no text)."),
 ("s3e", ["main", "rival"], f"{LV}, rainy. [A] sits on the sofa holding in a laugh, a hand over his mouth, shoulders shaking. [B] stands with her arms crossed looking away."),
 ("s3f", ["rival", "main"], f"{LV}, rainy. [A] blushing furiously, one hand raised in a flustered shout. [B] sits calmly with a faint smile."),
 ("s3g", ["rival"], f"{LV}, rainy. [A] clasps her hands to her pink cheeks, flustered, {TB} a tiny cute heart and a crossed-out heart (no text)."),
 ("s3h", ["rival", "main"], f"{LV}. [A] points at the big window where heavy rain is pouring, furious. [B] sits stiffly with a nervous grin."),
 ("s3i", ["main", "rival"], f"{LV}. [A] raises one finger with a deadpan solemn face while a small sparkly aura surrounds him. [B] stares at him with a flat unimpressed look."),
 # Cảnh 4 – Side và Gamer
 ("s4a", ["side", "gamer", "main"], f"{LV}. [A] enters with a cake box and a gentle smile, [B] beside her holding a game controller and a laptop, confident smirk. [C] stands up on the sofa side and waves, cheerful."),
 ("s4b", ["side"], f"{LV}. [A] holds a cake box, {TB} three burnt black cakes on a tray and a tiny crying face (no text), worried smile."),
 ("s4c", ["main", "side"], f"{LV}. [A] gives a big thumbs up and a nervous smile. [B] holds the cake box tilting her head in puzzlement."),
 ("s4d", ["gamer"], f"{LV}. [A] sits slouched with a laptop on her knees and tired dark eye circles, {TB} a game screen with a long losing streak of red marks (no readable text)."),
 ("s4e", ["main", "gamer"], f"{LV}. [A] leans in with a sly look. [B] sits startled, eyes wide, one finger pointed at him, her cat-ear headphones askew."),
 ("s4f", ["gamer"], f"{LV}. [A] panics tapping on her phone frantically, sweat drops, {TB} a trash bin and a screen with a red X (no text)."),
 ("s4g", ["gamer", "main"], f"{LV}. [A] shouts angrily and points at [B], both fists shaking. [B] freezes with a hand over his mouth, comedic regret."),
 ("s4h", ["main"], f"{LV}. [A] bolts away mid-run with a stiff comedic pose, a glass of water in his hand, speed lines."),
 # Cảnh 5 – Hệ quả
 ("s5a", ["main", "bestie"], f"{LV}. [A] walks briskly past [B] while holding his ears, [B] is sitting and tapping her chin, {TB} a light bulb with lightning (no text)."),
 ("s5b", ["main"], f"{LV}. [A] shouts 'no' with both hands out and a panicked face, rushing through the room."),
 ("s5c", ["main", "rival"], f"{LV}. [A] passes by [B] who is brushing her long purple hair with a thoughtful frown; {TB} a shampoo bottle (no text) is above her. [A] gives a relieved thumbs up."),
 ("s5d", ["main", "gamer"], f"{LV}. [A] shouts with a raised fist. [B] sits on the floor with a controller, irritated, {TB} a bowl of instant noodles on one side and fried chicken on the other (no text)."),
 ("s5e", ["main"], f"{LV}. [A] stands clutching his head with both hands, eyes squeezed shut, trembling."),
 ("s5f", ["main", "bestie", "rival"], f"{LV}. [A] stands center looking upward dramatically. [B] and [C] look at him with a skeptical expression."),
 ("s5g", ["bestie", "rival", "gamer"], f"{LV}. Three girls laughing together, one wiping a tear, one with a hand on her stomach, one pointing at the viewer."),
 ("s5h", ["main"], f"{LV}. Wide view of [A] standing alone with a tired comedic expression, a small dark cloud above his head."),
 # Cảnh 6 – Crush trong bếp
 ("s6a", ["crush", "main"], f"{KT}, afternoon. [A] looks at [B] with a gentle worried expression, tilting her head. [B] stands with a stiff forced smile."),
 ("s6b", ["crush"], f"{KT}, afternoon. [A] looks down with a soft worried gaze, {TB} a small sad face and a tiny question mark (no text)."),
 ("s6c", ["main", "crush"], f"{KT}, afternoon. [A] stands frozen in surprise with a hand half raised. [B] looks at him puzzled."),
 ("s6d", ["crush"], f"{KT}, afternoon. [A] looks shy, thinking, {TB} a small heart and a little sketch of the boy in a green hoodie (no text)."),
 ("s6e", ["main"], f"{KT}, afternoon. [A] stands frozen like a statue with wide eyes, a floating small heart beside his head and a glowing shock mark."),
 ("s6f", ["crush", "main"], f"{KT}, afternoon. [A] steps close to [B] and holds his gaze with a gentle serious expression, soft light. [B] looks back, flustered."),
 ("s6g", ["crush"], f"{KT}, afternoon. [A] looks softly down with a shy blush, {TB} a tiny drawing of two people hugging in a warm glow (no text)."),
 ("s6h", ["main", "crush"], f"{KT}, afternoon. [A] bright red face with steam rising from his head, fanning himself. [B] points at the air conditioner on the wall, puzzled."),
 ("s6i", ["main"], f"{KT}, afternoon. [A] runs out of the room in a comedic dash, arms flailing, dust cloud behind him."),
]
SHOTS2 = [
 # Cảnh 7 – Thử thách
 ("s7a", ["bestie", "main"], f"{LV}, evening. [A] points at [B] with a determined face, leaning in. [B] sits tense, sweating."),
 ("s7b", ["main", "bestie"], f"{LV}. [A] points confidently with a cheeky grin. [B] gasps in shock with both hands over her mouth."),
 ("s7c", ["gamer", "rival", "side"], f"{LV}. [A], [B] and [C] stand together in a group, [A] with a smirk and a hand on hip, [B] arms crossed and skeptical, [C] holding a hand to her chin."),
 ("s7d", ["bestie", "main"], f"{LV}. [A] jabs a finger at herself with a big grin. [B] sits on a stool in the middle of the room, nodding confidently."),
 ("s7e", ["gamer", "main"], f"{LV}. [A] stands with her arms crossed and a challenging look, one eyebrow raised. [B] sits on a stool, calm and confident."),
 ("s7f", ["side", "main"], f"{LV}. [A] shyly raises one hand. [B] sits on the stool with a gentle smile."),
 ("s7g", ["side", "gamer"], f"{LV}. [A] gasps with both hands on her cheeks, wide-eyed. [B] stands beside her with her jaw open."),
 ("s7h", ["rival", "main"], f"{LV}. [A] stands with her arms crossed, looking sideways in a cold manner. [B] sits on the stool with a knowing smirk."),
 ("s7i", ["rival"], f"{LV}. Close shot of [A] with a slight blush, looking away with a pout, an annoyed but defeated expression."),
 ("s7j", ["crush", "main"], f"{LV}, evening. [A] walks forward from the back with a gentle questioning look. [B] sits on the stool and freezes."),
 ("s7k", ["main", "crush"], f"{LV}, evening. [A] looks away with a pale face and a bead of cold sweat. [B] stands in front of him with a serious, patient look."),
 # Cảnh 8 – Twist
 ("s8a", ["crush", "main"], f"{LV}. Quiet tense atmosphere. [A] looks into [B]'s eyes with a calm gentle expression; [B] looks away, sweating."),
 ("s8b", ["main"], f"{LV}. [A] lets out a huge relieved sigh with his shoulders dropping and a small cloud of breath."),
 ("s8c", ["crush"], f"{LV}. [A] has a hand on her chest with a relieved smile, {TB} a tiny drawing of a calendar page and a blushing face (no text)."),
 ("s8d", ["main"], f"{LV}. [A] goes rigid with wide eyes, hair-less glossy head, a lightning-bolt shock mark, a question mark floating above."),
 ("s8e", ["crush", "main"], f"{LV}. [A] smiles shyly with her hands behind her back, blushing. [B] looks at her nervously."),
 ("s8f", ["crush", "main"], f"{LV}, warm romantic lighting. Close two-shot: [A] looks at [B] earnestly, deep red blush. [B] has wide eyes, a floating heart."),
 ("s8g", ["bestie", "rival", "side", "gamer"], f"{LV}. Four girls in a row all gasping with open mouths and wide eyes, one with hands over her cheeks, one dropping a game controller."),
 ("s8h", ["crush"], f"{LV}. [A] blushing, {TB} a panicked face with the hands over the cheeks and little lightning bolts (no text)."),
 ("s8i", ["main", "crush"], f"{LV}, warm light. [A] looks at [B] with a big, happy, shy smile and rosy cheeks, hearts floating. [B] smiles with her hands clasped."),
 ("s8j", ["bestie", "rival", "side", "gamer"], f"{LV}. Four girls cheering together: arms thrown up, one jumping, one smiling with a hand on her cheek, one with arms crossed rolling her eyes."),
 ("s8k", ["crush", "main"], f"{LV}, romantic glow with sparkles. [A] asks shyly with her hands clasped, looking up. [B] looks at her with a big happy surprised expression."),
 ("s8l", ["main", "crush"], f"{LV}, romantic glow. [A] raises one fist in joy with a huge smile. [B] looks away blushing happily, small hearts."),
 ("s8m", ["crush"], f"{LV}. [A] smiling softly with a hint of mischief, {TB} a tiny cute house and a heart with a key (no text)."),
 ("s8n", ["main", "crush"], f"{LV}. [A] is wide-eyed, jaw dropped, a shockwave behind him. [B] is blushing and looking at him with a startled expression."),
 ("s8o", ["crush", "main"], f"{LV}. [A] covers her mouth with both hands in embarrassment, red face. [B] looks stunned."),
 ("s8p", ["main"], f"{LV}. [A] looks straight at the viewer with a deadpan exhausted stare, small sweat drop, centered composition, breaking the fourth wall."),
 ("s8q", ["crush"], "A dark room with a faint purple spotlight. [A] standing alone with a mysterious sly smile and her face half in shadow, a small glowing heart beside her."),
 ("s8r", ["main", "crush"], f"{LV}, night with a dark sky outside the window. [A] stands stiff looking up and around in alarm. [B] stands beside him smiling mysteriously."),
]
def build(items, slug):
    out = {}
    for sid, chars, desc in items:
        letters = "ABCD"
        ref_note = ("References in order: " + ", ".join(f"reference {i + 1} is {CHAR[c]}" for i, c in enumerate(chars)) + ". ") if chars else ""
        d = desc
        for i, c in enumerate(chars): d = d.replace(f"[{letters[i]}]", f"the character from reference {i + 1}")
        out[sid] = {"p": f"{STY} {ref_note}Scene: {d}", "refs": chars, "w": 1280, "h": 720, "seeds": [1, 2]}
    return {"slug": slug, "refs_dir": "nhan-vat-moi/chuan", "items": out, "steps": 4, "guidance": 1.0}
if __name__ == "__main__":
    ALL = SHOTS + SHOTS2; h = len(ALL) // 2
    for name, part in (("a", ALL[:h]), ("b", ALL[h:])):
        (D / f"job-anh-{name}.json").write_text(json.dumps(build(part, f"toon-ep02-{name}"), ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(ALL), "canh:", h, "+", len(ALL) - h)
