"""Tạo 2 job vẽ cảnh tập 3 (16:9) -> episodes/ep03/job-anh-a.json, job-anh-b.json. python tools/job-ep03-anh.py"""
import importlib.util, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "episodes" / "ep03"
sp = importlib.util.spec_from_file_location("j2", ROOT / "tools" / "job-ep02-anh.py"); j2 = importlib.util.module_from_spec(sp); sp.loader.exec_module(j2)
LV, TB = j2.LV, j2.TB
DIN = "a bright apartment dining area with a wooden table and chairs"
HALL = "an apartment entrance hall with a shoe rack, a coat hook and a front door (no mirror, no reflection anywhere)"
REST = "a cosy restaurant interior with warm hanging lights, wooden tables and plates of food"
BALC = "an apartment balcony at dusk with a railing, potted plants and a pink-orange sunset sky over the city"
SHOTS = [
 # Cảnh 1 – lời đề nghị
 ("s1a", ["main"], f"{LV}. [A] sits on the sofa hugging a pillow and staring at his phone with a goofy dreamy smile, hearts floating."),
 ("s1b", ["crush", "main"], f"{LV}. [A] stands in front of [B], shy and earnest, hands clasped. [B] sits on the sofa looking up at her."),
 ("s1c", ["main"], f"{LV}. [A] sits frozen on the sofa clutching a pillow, wide white eyes and a tiny open mouth, a total silence feel."),
 ("s1d", ["crush"], f"{LV}. Close view of [A] looking slightly shy and sincere, a small blush, soft light."),
 ("s1e", ["main"], f"{LV}. [A] leaps up shouting with both arms raised, his pillow flying through the air, huge excited face."),
 ("s1f", ["main"], f"{LV}. [A] ecstatic with eyes shining and a huge grin, a burst of colourful fireworks exploding behind his head."),
 ("s1g", ["crush", "main"], f"{LV}. [A] tilts her head puzzled with a small smile. [B] stands rigid with a nervous grin and a sweat drop."),
 ("s1h", ["main"], f"{LV}. [A] covers his mouth with both hands, wide eyes, embarrassed blush."),
 ("s1i", ["main"], f"{LV}. [A] slumps with a gloomy dark cloud above his head, deadpan blank face."),
 # Cảnh 2 – hợp đồng
 ("s2a", ["crush", "main"], f"{DIN}. [A] sits down and places a sheet of paper on the table. [B] sits opposite her, eager and upright."),
 ("s2b", ["main"], f"{DIN}. [A] sits with a confident proud grin and a thumbs up, chest puffed out."),
 ("s2c", ["crush", "main"], f"{DIN}. [A] holds up one finger as she explains a rule with a gentle smile. [B] nods obediently with a pen in hand."),
 ("s2d", ["crush", "main"], f"{DIN}. [A] holds up five fingers calmly. [B] freezes with his pen mid-air and jaw dropped."),
 ("s2e", ["main"], f"{DIN}. Close view of [A] gripping a pen, frozen stiff, sweat drops, wide stunned eyes."),
 ("s2f", ["main", "crush"], f"{DIN}. [A] gives a forced awkward grin and a nervous thumbs up. [B] watches him puzzled."),
 ("s2g", ["main"], "A cosy bedroom at night. [A] lies on a bed hugging a framed picture of a smiling girl with very long wavy dark burgundy-brown hair and a pink hair bow, pink hearts floating all around, dreamy blissful face."),
 ("s2h", ["crush", "main"], f"{DIN}. [A] looks at [B] seriously with raised eyebrows. [B] salutes with a stiff smile."),
 ("s2i", ["main", "crush"], f"{DIN}. [A] signs the paper at lightning speed, blur lines around the arm. [B] looks surprised."),
 ("s2j", ["main", "crush"], f"{DIN}. [A] grins proudly holding the pen up. [B] looks at him with a sceptical amused look, the paper between them."),
 ("s2k", ["crush"], f"{DIN}. [A] looks away with a worried thoughtful expression, one hand holding her arm."),
 ("s2l", ["main"], f"{DIN}. [A] leans forward curiously with a questioning look, one hand raised."),
 ("s2m", ["main", "crush"], f"{DIN}. [A] smiles and waves a hand as if saying never mind. [B] sits with a flat sweating look and a sweat drop."),
 # Cảnh 3 – buổi hẹn đầu
 ("s3a", ["main"], f"{HALL}, morning. [A] stands facing the viewer, smoothing the top of his head with both hands and practising a confident smile, as if the camera were the mirror."),
 ("s3b", ["main"], f"{HALL}. [A] poses suavely with a finger gun toward the viewer, then pulls a disgusted grimace at himself."),
 ("s3c", ["main"], f"{HALL}. [A] shudders with his arms wrapped around himself, goosebumps and shivering lines."),
 ("s3d", ["main"], f"{HALL}. [A] collapses against the wall with a hand on his forehead, dramatic despair, little cross-eyed spirals."),
 ("s3e", ["crush"], f"{HALL}. [A] steps in through a doorway with a small bag, smiling brightly."),
 ("s3f", ["main", "crush"], f"{HALL}. [A] stands to attention with a stiff salute and a big grin. [B] looks at him with a gentle amused expression."),
 ("s3g", ["crush", "main"], f"{HALL}. [A] holds out her hand with a gentle smile. [B] stares at her hand as if it were an alien object, wide eyes."),
 ("s3h", ["main", "crush"], f"{HALL}. Close-up of [A] and [B] holding hands, both blushing, a giant pounding heart effect with impact lines behind [A]."),
 ("s3i", ["main", "crush"], "A sunny street near an apartment building. [A] walks stiffly holding [B]'s hand, nervous. [B] glances at him curiously."),
 ("s3j", ["crush", "main"], "A sunny street. [A] laughs with a hand over her mouth. [B] looks embarrassed with a red face."),
 ("s3k", ["bestie", "side", "main", "crush"], "A sunny street. [A] and [B] stand side by side on the left, both pointing at the other two with surprised open mouths. [C] and [D] stand on the right facing each other-ish, holding only each other's hand (the boy [C] holds the pink-hoodie girl [D]'s hand). Nobody else touches [C]. Exactly four people."),
 ("s3l", ["main", "crush"], "A sunny street. [A] flails his free arm in panic and embarrassment. [B] stands calmly smiling and holding his other hand."),
 ("s3m", ["side", "bestie"], "A sunny street. [A] gasps with her hands on her cheeks. [B] stands beside her with a suspicious squint."),
 ("s3n", ["bestie", "main"], "A sunny street. [A] points an accusing finger at [B] with a shocked angry face. [B] sweats nervously."),
 ("s3o", ["main", "bestie"], "A sunny street. [A] waves his hands defensively. [B] smirks with her arms crossed."),
 ("s3p", ["bestie", "main", "crush"], "A sunny street. [A] stands on the left with her hands at her sides, giving a deadpan stare at the joined hands of the other two. [B] and [C] stand side by side holding only each other's hand stiffly. [A] does not touch anyone. Exactly three people."),
 ("s3q", ["main", "bestie"], "A sunny street. [A] grins smugly. [B] stares at him unimpressed with half-lidded eyes."),
 ("s3r", ["main", "bestie"], "A sunny street. [A] throws his arms up in exasperation shouting. [B] shrugs calmly."),
 # Cảnh 4 – Bestie đạo diễn
 ("s4a", ["bestie", "main", "crush"], f"{LV}. [A] strides in front, holding [B]'s wrist with one hand and [C]'s wrist with the other, looking back with a determined face. [B] and [C] follow reluctantly behind her. Exactly three people."),
 ("s4b", ["bestie", "main", "crush"], f"{LV}. [A] stands with her hands on her hips lecturing. [B] and [C] stand awkwardly side by side."),
 ("s4c", ["main", "crush", "bestie"], f"{LV}. [A] and [B] stand facing each other holding hands stiffly like holding a bomb, the boy sweating. [C] stands to the side with her arms crossed watching with a deadpan face and touches nobody. Exactly three people."),
 ("s4d", ["crush"], f"{LV}. [A] smiles sweetly with her head slightly tilted, a hand near her cheek."),
 ("s4e", ["bestie"], f"{LV}. [A] throws both arms up in exasperation shouting, an exaggerated comedic pose."),
 ("s4f", ["main", "crush", "bestie"], f"{LV}. [A] and [B] stand face to face looking into each other's eyes. [C] stands to the side holding a stopwatch. Exactly three people in total: one boy, one girl in a pink hoodie, one girl in a yellow jacket; never two girls in a yellow jacket."),
 ("s4g", ["main", "crush"], f"{LV}. Close two-shot: [A] blushes deeply as his eyes drift down. [B] looks at him innocently."),
 ("s4h", ["bestie", "main"], f"{LV}. [A] points and shouts triumphantly. [B] jerks back startled with sweat drops."),
 ("s4i", ["main", "crush"], f"{LV}. [A] panics waving his arms and explaining. [B] stands puzzled with a hand on her chin."),
 ("s4j", ["bestie", "main"], f"{LV}. [A] smirks with her arms crossed. [B] refuses with his arms crossed and head turned away."),
 ("s4k", ["main"], f"{LV}. [A] stands with a hand on his chin thinking very seriously, {TB} a steamed white bun (baozi) with a tiny face (no text)."),
 ("s4l", ["crush", "main"], f"{LV}. [A] is surprised with wide eyes and a question mark. [B] smiles hopefully."),
 ("s4m", ["main", "bestie"], f"{LV}. [A] smiles sheepishly with a sweat drop. [B] facepalms in despair."),
 ("s4n", ["crush", "main"], f"{LV}. [A] smiles warmly happy. [B] is stunned with sparkling happy eyes."),
 ("s4o", ["main", "bestie"], f"{LV}. [A] beams with joy, a big smile and sparkles. [B] walks away with a hand on her forehead."),
 # Cảnh 5 – Rival
 ("s5a", ["main", "crush", "rival"], f"{LV}. [A] and [B] sit side by side on the sofa. [C] walks in with her arms crossed, a cool look."),
 ("s5b", ["rival", "main"], f"{LV}. [A] stares at [B] with a heavy silent look. [B] sits stiffly."),
 ("s5c", ["main", "rival"], f"{LV}. [A] gives a small nod pointing at himself. [B] stands with her arms crossed, unimpressed."),
 ("s5d", ["rival", "main"], f"{LV}. [A] looks down on [B] flatly. [B] smiles awkwardly with a sweat drop."),
 ("s5e", ["rival", "main"], f"{LV}. [A] stands with her arms crossed and a cold look. [B] sits with a humble pose and a nervous grin."),
 ("s5f", ["crush", "main"], f"{LV}. [A] laughs with a hand over her mouth. [B] smirks proudly beside her."),
 ("s5g", ["rival"], f"{LV}. [A] turns away but glances sideways over her shoulder with a hidden jealous look."),
 ("s5h", ["main"], f"{LV}. [A] looks stunned, {TB} a thermometer and a worried face (no text)."),
 ("s5i", ["rival"], "An apartment hallway. [A] stands alone with her arms crossed, frowning and muttering, a small gloomy cloud above her."),
 ("s5j", ["gamer", "rival"], "An apartment hallway. [A] pops up from behind [B] wearing headphones, grinning slyly. [B] jumps in surprise."),
 ("s5k", ["gamer", "rival"], "An apartment hallway. [A] smirks teasingly with a hand cupped to her ear. [B] blushes flustered, arms crossed."),
 ("s5l", ["rival", "gamer"], "An apartment hallway. [A] glares and threatens with a clenched fist. [B] raises both hands, laughing, backing away."),
 # Cảnh 6 – nhà hàng
 ("s6a", ["main"], f"{LV}. [A] stares at his phone with sparkling shining eyes and a huge joyful smile."),
 ("s6b", ["main"], f"{LV}. [A] sprints toward the bedroom door in a comedic dash with a trail of dust, clothes flying."),
 ("s6c", ["main", "crush"], f"{REST}. [A] and [B] sit at a table across from each other. [A] grins widely, [B] looks at him amused."),
 ("s6d", ["main", "crush"], f"{REST}. [A] grins so wide it looks unnatural. [B] points at his smile with a small laugh."),
 ("s6e", ["main", "crush"], f"{REST}. [A] pulls out a chair for [B] like a gentleman. [B] smiles gratefully."),
 ("s6f", ["main", "crush"], f"{REST}. [A] sits down stiff and frozen after dropping a spoon on the floor. [B] looks at him with concern."),
 ("s6g", ["crush", "main"], f"{REST}. [A] laughs out loud with her head back. [B] sits with a dead-eyed blank look."),
 ("s6h", ["crush", "main"], f"{REST}. [A] looks at [B] with a soft sincere smile, elbows on the table. [B] listens attentively."),
 ("s6i", ["main"], f"{REST}. [A] looks happily surprised, eyes sparkling, hands on the table."),
 ("s6j", ["crush", "main"], f"{REST}. [A] leans over and wipes a bit of sauce from [B]'s cheek with a napkin. [B] freezes completely."),
 ("s6k", ["main"], f"{REST}. Close view of [A] frozen with a bright red blush, wide eyes, sparkles."),
 ("s6l", ["crush", "main"], f"{REST}. [A] smiles gently. [B] looks about to faint with spiral eyes."),
 ("s6m", ["rival"], f"{REST}. [A] sits alone at a nearby table with her chin in her hand, watching someone with a sidelong look, a cup in front of her. She is the only person in the picture: no other people, no man, nobody in the foreground."),
 ("s6n", ["rival"], f"{REST}. [A] looks down at her phone, annoyed, a chat bubble pops out of the phone (no text)."),
 ("s6o", ["rival"], f"{REST}. [A] shouts angrily holding her phone up in front of her face, red-faced, steam rising."),
 # Cảnh 7 – sự thật lộ ra
 ("s7a", ["main", "bestie"], f"{LV}, morning. [A] sits alone on the sofa. [B] leans over the back of the sofa behind him."),
 ("s7b", ["bestie", "main"], f"{LV}. [A] sits down next to [B] with a serious look. [B] looks startled."),
 ("s7c", ["bestie", "main"], f"{LV}. [A] points at [B] with a knowing look. [B] gasps wide-eyed."),
 ("s7d", ["bestie", "main"], f"{LV}. [A] smirks mischievously. [B] looks upset and puzzled with a pout."),
 ("s7e", ["main"], f"{LV}. [A] lets out a big sigh, shoulders slumped, small cloud of breath."),
 ("s7f", ["bestie"], f"{LV}. [A] thinks with a hand on her chin, {TB} a mysterious dark silhouette of a person with a question mark (no text)."),
 ("s7g", ["bestie"], f"{LV}. [A] thinks with a finger raised, {TB} a handsome tall man with glasses and sparkles around him (no text)."),
 ("s7h", ["main", "bestie"], f"{LV}. [A] shouts with his arms thrown up. [B] laughs covering her mouth."),
 ("s7i", ["bestie", "main"], f"{LV}. [A] looks at [B] with a calm serious expression. [B] looks down, quiet."),
 # Cảnh 8 – ban công
 ("s8a", ["crush"], f"{BALC}. [A] leans on the railing looking at the sunset, hair swaying in the breeze, peaceful."),
 ("s8b", ["main", "crush"], f"{BALC}. [A] approaches nervously from behind. [B] turns her head toward him."),
 ("s8c", ["crush", "main"], f"{BALC}. [A] looks at [B] with thoughtful eyes. [B] stands in front of her waiting."),
 ("s8d", ["crush", "main"], f"{BALC}. [A] smiles gently with a warm sincere look. [B] blushes lightly."),
 ("s8e", ["main"], f"{BALC}. [A] has a hand pressed to his chest, a faint blush, sunset light on his face."),
 ("s8f", ["crush", "main"], f"{BALC}. [A] counts on her fingers with a teasing smile. [B] sweats with a hurt expression."),
 ("s8g", ["main"], f"{BALC}. [A] looks deadpan with a flat expression, a blank stare, a tiny sweat drop."),
 ("s8h", ["crush"], f"{BALC}. [A] smiles warmly with soft eyes, the sunset glowing behind her."),
 ("s8i", ["crush", "main"], f"{BALC}. [A] looks at [B] a little surprised. [B] sweats awkwardly waving a hand."),
 ("s8j", ["crush", "main"], f"{BALC}. [A] turns her face away, laughing quietly with sparkles. [B] stands watching her, stunned."),
 ("s8k", ["main"], f"{BALC}. [A] stands still, a giant glowing heart pounding with a shockwave behind him, wide eyes."),
 # Cảnh 9 – twist
 ("s9a", ["crush", "main"], f"{LV}, daytime. [A] and [B] stand next to each other. [A] asks with a gentle smile."),
 ("s9b", ["main", "crush"], f"{LV}. [A] looks puzzled with a tilted head. [B] smiles sweetly."),
 ("s9c", ["main", "crush"], f"{LV}. [A] smiles happily. [B] wags a finger at him with a cheeky grin."),
 ("s9d", ["main", "crush"], f"{LV}. [A] deflates with his smile fading, a sad cloud. [B] smiles in satisfaction."),
 ("s9e", ["rival", "main", "crush"], f"{LV}. [A] walks in boldly with her head high. [B] and [C] turn to look at her."),
 ("s9f", ["rival"], f"{LV}. Close view of [A] staring straight ahead with an intense serious look."),
 ("s9g", ["main", "rival", "crush"], f"{LV}. [A] looks from [B] to [C] in stunned disbelief, his eyes darting."),
 ("s9h", ["crush", "rival", "main"], f"{LV}. [A] glares at [B] with her arms crossed. [B] stares back seriously. [C] the boy stands small between them with both eyes clearly visible, sweating. Exactly three people."),
 ("s9i", ["main", "crush", "rival"], f"{LV}. [A] sweats bullets in panic with a drawn-out comedic expression. [B] and [C] both stare at him."),
 ("s9j", ["gamer"], f"{LV}. [A] stands in the doorway on the left side, half hidden behind the door frame, holding up her phone recording, a sly smirk, cat-ear headphones. The whole picture is one continuous detailed room, no blank wall panel. Exactly one girl."),
 ("s9k", ["main", "gamer"], f"{LV}. [A] shouts frantically with his arms flailing. [B] holds up her phone with a mischievous grin."),
 ("s9l", ["main", "crush", "rival"], f"{LV}. Close view of [A]'s terrified panicked face in the foreground, [B] and [C] arguing in the blurred background."),
 ("s9m", ["main", "crush", "rival"], f"{LV}. [A] looks straight at the viewer with a deadpan exhausted stare; [B] and [C] bicker in the background."),
 ("s9n", ["main", "crush", "rival"], f"{LV}. [A] drags a big suitcase toward the door with a determined face. [B] and [C] are arguing and don't notice."),
]
if __name__ == "__main__":
    EYE = " Every character's eyes must show a clear solid black pupil inside the white of each eye, both eyes always visible, never blank white eyes and never a missing eye; deadpan eyes are half-lidded but the black pupils stay visible. Draw every person exactly once."
    h = len(SHOTS) // 2
    for name, part in (("a", SHOTS[:h]), ("b", SHOTS[h:])):
        job = j2.build(part, f"toon-ep03-{name}")
        for v in job["items"].values(): v["p"] += EYE; v["seeds"] = [21, 22]
        (D / f"job-anh-{name}.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(SHOTS), "canh:", h, "+", len(SHOTS) - h)
