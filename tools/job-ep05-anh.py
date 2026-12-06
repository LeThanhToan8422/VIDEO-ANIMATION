"""Tạo 2 job vẽ cảnh tập 5 (16:9, nhân vật nữ bản gợi cảm ở nhan-vat-moi/chuan2) -> episodes/ep05/job-anh-{a,b}.json và danh sách shot -> episodes/ep05/shots.json
  python tools/job-ep05-anh.py"""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "episodes" / "ep05"
CHAR = {
 "main": "the cartoon boy with a smooth glossy black round ball head, big white eyes with black pupils and red blush, wearing a bright green hoodie and black baggy cargo pants",
 "crush": "the adult woman with very long wavy dark burgundy-brown hair, full bangs and a pink hair bow, wearing a tight pink off-the-shoulder cropped knit top with a plunging neckline and bare midriff, a black micro mini pleated skirt and black lace-top thigh-high stockings",
 "bestie": "the adult woman with reddish-brown hair in two messy double buns, a blue scrunchie and a yellow X hair clip, wearing a tight white crop tank top with a black bunny print and a deep neckline, a yellow cropped puffer jacket slipping off her shoulders, black denim micro short shorts and white thigh-high socks",
 "rival": "the adult woman with long wavy dark purple hair, purple eyes, a small purple X hair clip and a black choker, wearing a skin-tight black plunging mini dress with waist cut-outs and a high slit, black thigh-high stockings with garter straps and black heeled boots",
 "side": "the adult woman with long wavy orange hair, round glasses and white bunny hair clips, wearing a tight white blouse tied above a bare midriff with a plunging neckline and a loose red ribbon bow, a cream cardigan fallen off her shoulders, a tight navy mini skirt and sheer black thigh-high stockings",
 "gamer": "the adult woman with short silvery-lavender hair, pink eyes, black cat-ear headphones and a black choker, wearing a black cat-print crop top with a plunging neckline, an oversized black-and-purple jacket fallen off her shoulders, black short shorts with a belt chain and thigh strap, purple striped thigh-high socks",
 "me": "the middle-aged mother with shoulder-length wavy black hair, small gold earrings, a soft beige top under a long cream open cardigan, dark navy trousers and dark flat shoes, a gentle motherly face",
 "bo": "the middle-aged father with short black hair greying at the temples, rectangular black glasses, a light-blue buttoned shirt with a chest pocket tucked into grey trousers with a brown belt and brown leather shoes, a serious kind face",
 "mecrush": "the elegant middle-aged mother with dark burgundy hair in a low neat bun with a small pink flower clip, a rose-pink silk blouse and a long dark purple skirt with dark low heels, a graceful polite face",
 "leo": "the cheerful young man with messy short brown hair and a big grin, a white t-shirt under an open navy denim jacket, light-blue jeans and white sneakers",
}
STY = ("Same characters and exactly the same art style as the reference pictures: anime-meets-webtoon, bold clean outline, soft cel shading, vivid colours, detailed background, wide 16:9 cinematic composition. "
       "No text, no letters, no writing anywhere. Grown adult women with mature figures in glamorous flirty fashion, fully clothed, wholesome romantic-comedy mood, no nudity.")
EYE = (" Every character's eyes must show a clear solid black pupil inside the white of each eye, both eyes always visible, never blank white eyes and never a missing eye; "
       "deadpan eyes are half-lidded but the black pupils stay visible. Draw every person exactly once.")
BED = "a messy cosy bedroom in the morning with an unmade bed, bedside table and soft window light"
LV = "a clean cosy apartment living room with a sofa, coffee table, big window, wooden floor"
LVN = "the apartment living room at night with a glowing TV, a dim warm lamp, a sofa with blankets"
GAME = "a cosy gaming room with a desk, big monitors, RGB lights, a gaming chair and posters"
MALL = "a bright shopping mall with shop windows, shopping bags and escalators"
PINK = "a cosy pink bedroom"
# (id, nhân vật theo thứ tự ảnh tham chiếu, mô tả, các câu thoại ảnh này phủ)
SHOTS = [
 ("s101", ["main"], f"{BED}. [A] lies sprawled on the bed with messy hair, one hand holding his phone above his face, a lazy content smile.", "s1_01"),
 ("s102", ["main"], f"{BED}. [A] lies relaxed with his arms behind his head, a smug peaceful smile, tiny sparkles and a soft glow, a perfect-life mood.", "s1_02-03"),
 ("s103", ["main"], f"{BED}. [A] lifts his phone as a ding notification effect pops out of it, glancing at it curiously.", ""),
 ("s104", ["crush"], f"{PINK}. [A] lies on her stomach on a bed with her chin on her hands, blowing a kiss to the viewer with floating hearts, a flirty wink, leaning so her cleavage shows.", "s1_04"),
 ("s105", ["main"], f"{BED}. [A] stares at his phone with one eyebrow raised, confused.", "s1_05"),
 ("s106", ["main"], f"{BED}. [A] rubs his eyes with both fists and looks at the phone again, sleepy and doubtful.", "s1_06"),
 ("s107", ["crush"], f"{PINK} at night. [A] hugs a big pillow and looks at the viewer with sleepy seductive eyes, one shoulder bare, a soft blush and floating hearts.", "s1_07"),
 ("s108", ["main"], f"{BED}. [A] frozen with wide eyes and a tiny open mouth, a sweat drop, staring at the phone.", "s1_08"),
 ("s109", ["bestie"], "a cosy cafe corner. [A] holds a bubble tea cup and winks at the viewer, blowing a kiss with her free hand, playful and flirty.", "s1_09"),
 ("s110", ["side"], "a cosy apartment kitchen. [A] holds a breakfast tray with eggs and toast toward the viewer, a shy happy smile with a blush, leaning forward slightly.", "s1_10"),
 ("s111", ["gamer"], f"{GAME}. [A] sits sideways on a gaming chair holding a controller, sticking out her tongue in a teasing smirk and winking.", "s1_11"),
 ("s112", ["rival"], "a stylish apartment hallway. [A] stands with her arms crossed, looking at her wristwatch with a cold impatient smirk, one hip popped.", "s1_12"),
 ("s113", ["main"], f"{BED}. [A] sits bolt upright on the bed screaming, five heart-shaped message bubbles flying around his head, panicked.", "s1_13"),
 ("s114", ["main"], f"{BED}. Close view of [A]'s horrified face looking at the viewer, wide eyes, sweating, gloomy lines.", "s1_14"),
 ("s201", ["main", "crush"], f"{LV}, morning. [A] stands stiffly at the room entrance. [B] sits on the sofa with her legs crossed, smiling sweetly at him. Exactly two people.", "s2_01-02"),
 ("s202", ["crush"], f"{LV}. Close view of [A] leaning toward the viewer with a playful pout, her cleavage visible, asking for a morning kiss.", "s2_03"),
 ("s203", ["main"], f"{LV}. [A] frozen stiff, a red blush, wide eyes, sweat drops.", "s2_04"),
 ("s204", ["crush", "main"], f"{LV}. [A] closes her eyes, tilts her face up and puckers her lips slightly, waiting for a kiss. [B] stands stiff with a bright red face. Exactly two people.", "s2_05"),
 ("s205", ["main"], f"{LV}. [A] raises both palms nervously with a forced smile, sweating.", "s2_06"),
 ("s206", ["main", "crush"], f"{LV}. [A] gently places his hand on the forehead of [B] to check her temperature. [B] opens her eyes puzzled and blushing. Exactly two people.", "s2_07-08"),
 ("s207", ["main"], f"{LV}. [A] looks deadpan and concerned with half-lidded eyes and a flat expression.", "s2_09"),
 ("s208", ["bestie"], f"{LV}, the front door open. [A] steps in carrying a paper bag of food, a big cheerful grin, one hand waving.", "s2_10"),
 ("s209", ["bestie", "crush"], f"{LV}. [A] stands near the door looking surprised. [B] sits on the sofa looking smug and relaxed. Exactly two people.", "s2_11-12"),
 ("s210", ["bestie"], f"{LV}. Close view of [A] with a confused raised eyebrow, tilting her head.", "s2_13"),
 ("s211", ["bestie", "main"], f"{LV}. [A] looks suspiciously at [B], who points at himself with a clueless expression. Exactly two people.", "s2_14-15"),
 ("s212", ["bestie"], f"{LV}. [A] stands proud with one hand on her hip and the other pointing at the viewer, a confident cheeky grin.", "s2_16"),
 ("s213", ["crush", "main", "bestie"], f"{LV}. A sudden awkward silence: [A], [B] and [C] stand in a triangle, all staring at one another with frozen faces. Exactly three people.", ""),
 ("s214", ["bestie"], f"{LV}. Close view of [A] with an innocent clueless face and wide eyes.", "s2_17"),
 ("s215", ["crush"], f"{LV}. [A] stands with her arms crossed under her chest and a deadpan flat stare.", "s2_18"),
 ("s216", ["bestie", "crush"], f"{LV}. [A] and [B] glare at each other face to face with lightning crackling between their eyes. Exactly two people.", "s2_19"),
 ("s217", ["main"], f"{LV}. [A] holds up both hands in a stop gesture with a stunned face and an open mouth.", "s2_20"),
 ("s218", ["crush", "bestie"], f"{LV}. [A] and [B] both nod confidently with proud smug smiles, side by side. Exactly two people.", "s2_21-22"),
 ("s219", ["main"], f"{LV}. [A] slumps over with his soul leaving his body as a white ghost, dead eyes.", "s2_23"),
 ("s301", ["main", "bestie", "crush"], f"{LV}. [A] sits in the middle of the sofa. [B] hugs his left arm and [C] hugs his right arm, both leaning close and smiling. [A] sweats nervously. Exactly three people.", "s3_01-03"),
 ("s302", ["main"], f"{LV}. [A] shouts with a finger raised and an angry flustered face.", "s3_04"),
 ("s303", ["bestie", "crush"], f"{LV}. [A] and [B] look at each other with raised eyebrows, one smirking and one pouting. Exactly two people.", "s3_05-06"),
 ("s304", ["main"], f"{LV}. [A] panics with both hands up, sweating, a desperate expression.", "s3_07"),
 ("s305", ["bestie"], f"{LV}. [A] stands with her arms crossed and a cocky smirk, explaining.", "s3_08"),
 ("s306", ["crush"], f"{LV}. [A] shakes her head with her hands on her hips and an offended pout.", "s3_09"),
 ("s307", ["bestie"], f"{LV}. [A] points at the viewer triumphantly with a wide grin.", "s3_10"),
 ("s308", ["main"], f"{LV}. [A] screams with his arms flailing and wide eyes.", "s3_11"),
 ("s309", ["bestie"], f"{LV}. [A] holds up her phone toward the viewer with a smug smile (blurred chat bubbles, no text).", "s3_12"),
 ("s310", ["main"], f"{LV}. [A] frowns and thinks with a hand on his chin, a puzzled look.", "s3_13"),
 ("s311", ["crush"], f"{LV}. Close view of [A] biting her lower lip shyly with a deep blush and a seductive look, one hand on her cheek.", "s3_14"),
 ("s312", ["main"], f"{LV}. [A] with a bright red face and steam coming from his head, flustered.", "s3_15"),
 ("s313", ["bestie", "main"], f"{LV}. [A] leans her body against [B]'s shoulder, winking teasingly, her cleavage pressed to his arm. [B] is stiff and blushing. Exactly two people.", "s3_16"),
 ("s314", ["main"], f"{LV}. [A] waves his hands in denial, sweating and desperate.", "s3_17"),
 ("s315", ["bestie", "main"], f"{LV}. [A] holds out her phone to [B], who leans in to look at it with a worried face. Exactly two people.", "s3_18-19"),
 ("s316", ["crush"], f"{LV}. [A] tilts her head with suspicious narrowed eyes and a small pout.", "s3_20"),
 ("s317", ["main"], f"{LV}. [A] shouts with his mouth wide open and veins on his head.", "s3_21"),
 ("s318", [], "A close-up of a smartphone screen with blurred chat bubbles and a moon-and-stars night icon (no readable text, no numbers).", "s3_22"),
 ("s319", ["main"], f"{LV}. [A] stands in a dramatic dark brooding pose with half his face in shadow, a serious detective look.", "s3_23"),
 ("s401", ["side"], f"{LV}. [A] walks in holding a box of cake, bouncing happily with a bright smile and a slight blush.", "s4_01"),
 ("s402", ["main"], f"{LV}. [A] slowly turns his head toward the viewer with a deadpan creeping expression.", "s4_02"),
 ("s403", ["side", "main"], f"{LV}. [A] tilts her head, confused, holding the cake box. [B] stares at her with wide eyes. Exactly two people.", "s4_03-04"),
 ("s404", ["side"], f"{LV}. [A] nods cheerfully with sparkling eyes, hugging the cake box to her chest.", "s4_05"),
 ("s405", ["main"], f"{LV}. [A] shouts with his arms thrown up in disbelief.", "s4_06"),
 ("s406", ["side"], f"{LV}. [A] looks down shyly twisting her fingers with a deep blush, leaning forward so her cleavage shows.", "s4_07"),
 ("s407", ["main"], f"{LV}. [A] explains frantically waving a finger, panicked.", "s4_08"),
 ("s408", ["side"], f"{LV}. Close view of [A] with teary sad eyes and a trembling lower lip, looking down.", "s4_09"),
 ("s409", ["main", "side"], f"{LV}. [A] panics with both hands up, apologizing in front of [B], who looks sad. Exactly two people.", "s4_10"),
 ("s410", ["gamer"], f"{LV}. [A] strolls in waving one hand with a teasing smirk, a phone in the other hand.", "s4_11"),
 ("s411", ["main"], f"{LV}. [A] covers his ears with both hands and shuts his eyes, groaning.", "s4_12"),
 ("s412", ["gamer"], f"{LV}. [A] leans forward with her hands behind her back, her head tilted and a playful look, cleavage visible.", "s4_13"),
 ("s413", ["main", "gamer"], f"{LV}. [A] points suspiciously at [B], who shrugs with a smirk. Exactly two people.", "s4_14-15"),
 ("s414", ["main"], f"{LV}. [A] shouts with a vein on his forehead and clenched fists.", "s4_16"),
 ("s415", ["rival"], f"{LV}. [A] walks in with her arms crossed, a cool unimpressed look, hips swaying.", "s4_17"),
 ("s416", ["main"], f"{LV}. [A] explains with both hands wide, a frazzled tired look.", "s4_18"),
 ("s417", ["rival"], f"{LV}. Close view of [A] with a sly knowing smirk and one raised eyebrow.", "s4_19"),
 ("s418", ["main"], f"{LV}. [A] screams with his hands on his head.", "s4_20"),
 ("s419", ["rival"], f"{LV}. [A] flips her long hair with one hand, a smug confident smile, looking at the viewer.", "s4_21"),
 ("s420", ["main"], f"{LV}. [A] horrified with a dropped jaw and shaking eyes.", "s4_22"),
 ("s421", ["rival"], f"{LV}. [A] raises one eyebrow with a hand on her hip, calm and cool.", "s4_23"),
 ("s422", ["bestie"], f"{LV}. [A] points at the viewer with a wide gleeful gasp, delighted.", "s4_24,s4_26"),
 ("s423", ["rival"], f"{LV}. [A] blushes furiously with clenched fists, yelling, steam coming from her head.", "s4_25,s4_27"),
 ("s424", ["main"], f"{LV}. [A] stands in the middle of the room looking around with spiral dizzy eyes, five thought-bubble hearts floating around him.", "s4_28-30"),
 ("s425", ["main"], f"{LV}. [A] holds his phone to his ear with a tired deadpan expression, a tie hastily around his neck, calling a lawyer.", "s4_31"),
 ("s501", ["crush", "main"], f"{LVN}. [A] pulls [B] down onto the sofa and snuggles against his arm with her chest pressed to his arm, the TV glowing. [B] is stiff and nervous. Exactly two people.", "s5_01"),
 ("s502", ["main"], f"{LVN}. [A] sits stiffly on the sofa with a nervous forced smile and a sweat drop.", "s5_02"),
 ("s503", ["crush"], f"{LVN}. Close view of [A] giving a seductive wink with a finger on her lips, cleavage visible, soft TV glow on her face.", "s5_03"),
 ("s504", ["main"], f"{LVN}. [A] shouts with a red face and waving hands.", "s5_04"),
 ("s505", ["crush"], f"{LVN}. [A] giggles cutely covering her mouth with her hand, sparkling happy eyes.", "s5_05"),
 ("s506", ["bestie", "main"], f"{LV}. [A] hands [B] an enormously long paper list that unrolls across the floor. [B] looks shocked. Exactly two people.", "s5_06-07"),
 ("s507", ["bestie"], f"{LV}. [A] counts on her fingers bossily, smirking.", "s5_08"),
 ("s508", ["main"], f"{LV}. [A] looks at the viewer with a tired curious questioning face.", "s5_09"),
 ("s509", ["bestie"], f"{LV}. [A] leans in and pokes the viewer's chest with one finger, stern but flirty, with a wink.", "s5_10"),
 ("s510", ["main"], f"{LV}. [A] holds the long list with a sweating despairing face.", "s5_11"),
 ("s511", ["bestie"], f"{LV}. [A] crosses her arms with a smug smirk, shaking her head.", "s5_12"),
 ("s512", ["gamer"], f"{GAME}. [A] leans over the back of her gaming chair looking at the viewer with a sultry smile.", "s5_13"),
 ("s513", ["main", "gamer"], f"{GAME}. [A] looks curious at [B], who leans toward him with a mischievous wink. Exactly two people.", "s5_14-15"),
 ("s514", ["main"], f"{GAME}. [A] swallows hard with a nervous gulp and determined eyes, wearing a headset.", "s5_16"),
 ("s515", ["main"], f"{GAME}. [A] holds a controller as a giant KO explosion appears on the monitor behind him, a stunned defeated face.", ""),
 ("s516", ["gamer"], f"{GAME}. [A] laughs out loud with her head back, pointing at a pile of dirty dishes.", "s5_17"),
 ("s517", ["main"], f"{GAME}. [A] shouts in despair with his hands in his hair.", "s5_18"),
 ("s518", ["side", "main"], f"{LV}. [A] leans in holding a fork with a bite of cake toward [B], a shy blushing smile. [B] hesitates. Exactly two people.", "s5_19-20"),
 ("s519", ["main"], f"{LV}. [A] chews with bulging eyes and a pale face.", "s5_21"),
 ("s520", ["side"], f"{LV}. [A] looks up with hopeful sparkling eyes, hands clasped.", "s5_22"),
 ("s521", ["main"], f"{LV}. [A] looks green and nauseous with a forced smile.", "s5_23"),
 ("s522", ["side"], f"{LV}. [A] tilts her head, confused, a question mark above her.", "s5_24"),
 ("s523", ["main"], f"{LV}. [A] laughs nervously waving a hand, sweating.", "s5_25"),
 ("s524", ["rival"], f"{MALL}. [A] stands with her arms crossed and several shopping bags at her feet, a haughty look.", "s5_26"),
 ("s525", ["main", "rival"], f"{MALL}. [A] looks confused at [B], who stands cool and imposing. Exactly two people.", "s5_27-28"),
 ("s526", ["main"], f"{MALL}. [A] complains with open hands, annoyed.", "s5_29"),
 ("s527", ["rival"], f"{MALL}. Close view of [A] with a sly dominant smirk, leaning toward the viewer with her cleavage visible.", "s5_30"),
 ("s528", ["main"], f"{MALL}. [A] protests loudly with his arms up.", "s5_31"),
 ("s529", ["rival"], f"{MALL}. [A] dismisses with a flip of her hand and a cold smile.", "s5_32"),
 ("s530", ["main"], f"{MALL}. [A] stands exhausted carrying a mountain of shopping bags, dead eyes.", "s5_33"),
 ("s601", ["gamer"], f"{GAME}. [A] sits at the computer frowning and focused, typing quickly, a suspicious look.", "s6_01"),
 ("s602", ["bestie", "gamer"], f"{GAME}. [A] leans over [B]'s shoulder looking at the screen curiously. Exactly two people.", "s6_02-03"),
 ("s603", ["gamer"], f"{GAME}. [A] points at a monitor showing a glowing heart-shaped app icon (no text), a serious look.", "s6_04"),
 ("s604", ["main"], f"{GAME}. [A] looks confused with a question mark above his head.", "s6_05"),
 ("s605", ["gamer"], f"{GAME}. [A] raises one finger dramatically as she reveals a secret, a dark mysterious look.", "s6_06"),
 ("s606", ["crush"], f"{GAME}. [A] looks puzzled with a finger on her lips.", "s6_07"),
 ("s607", ["gamer"], f"{GAME}. [A] explains seriously, turning toward the viewer.", "s6_08"),
 ("s608", ["main"], f"{GAME}. [A] jumps with joy, both arms raised and tears of happiness.", "s6_09-11"),
 ("s609", ["rival"], f"{GAME}. [A] stands with her arms crossed, a suspicious narrowed look.", "s6_12"),
 ("s610", ["gamer"], f"{GAME}. [A] explains, pointing at a screen diagram of little silhouettes connected by pink hearts (no text).", "s6_13"),
 ("s611", ["bestie"], f"{GAME}. [A] thinks with a finger at her chin, a puzzled look.", "s6_14"),
 ("s612", ["gamer"], f"{GAME}. [A] nods confidently.", "s6_15"),
 ("s613", ["side"], f"{GAME}. [A] looks sad with her hands pressed against her chest and teary eyes.", "s6_16-17"),
 ("s614", ["main"], f"{GAME}. [A] clasps his hands in prayer with his eyes closed, a relieved glow, crying happy tears.", "s6_18"),
 ("s615", ["crush"], f"{GAME}. Close view of [A] looking up with big teary sparkling eyes and a shy pout, leaning in so her cleavage shows.", "s6_19"),
 ("s616", ["main"], f"{GAME}. [A] freezes with a stiff smile and a sweat drop.", ""),
 ("s617", ["bestie"], f"{GAME}. [A] excitedly covers her mouth with a gossipy grin.", "s6_20"),
 ("s618", ["rival"], f"{GAME}. [A] looks away with a slight blush and an embarrassed pout, arms crossed.", "s6_21"),
 ("s619", ["main"], f"{GAME}. [A] pulls his own hair and screams with tears, comedic despair.", "s6_22"),
 ("s701", ["gamer"], f"{GAME}. [A] holds up a phone and speaks seriously with a finger raised.", "s7_01"),
 ("s702", ["main"], f"{GAME}. [A] looks nervous and fearful with clenched hands.", "s7_02"),
 ("s703", ["gamer"], f"{GAME}. [A] looks calm with half-closed eyes, a serious cool expression.", "s7_03-04"),
 ("s704", ["main"], f"{GAME}. [A] looks slowly from side to side with an uneasy expression and a sweat drop.", "s7_05"),
 ("s705", ["bestie"], f"{GAME}. [A] looks away whistling with an awkward smile.", "s7_06"),
 ("s706", ["side"], f"{GAME}. [A] looks down shyly, nodding, with a pink blush.", "s7_07"),
 ("s707", ["rival"], f"{GAME}. [A] turns away with her arms crossed and a pink blush, grumpy.", "s7_08"),
 ("s708", ["main"], f"{GAME}. [A] realises something with wide eyes and a light bulb effect above his head.", "s7_09"),
 ("s709", ["bestie"], f"{GAME}. [A] points a finger at the viewer with a teasing grin.", "s7_10"),
 ("s710", ["main"], f"{GAME}. [A] looks offended and puzzled.", "s7_11"),
 ("s711", ["bestie"], f"{GAME}. [A] laughs out loud holding her belly.", "s7_12"),
 ("s712", ["gamer"], f"{GAME}. [A] chuckles and hovers a finger over a laptop key, a sly smile.", "s7_13"),
 ("s713", ["main"], f"{GAME}. [A] looks hopeful with clasped hands.", "s7_14"),
 ("s714", ["gamer"], f"{GAME}. [A] presses a key triumphantly with a glowing screen behind her.", "s7_15"),
 ("s715", ["main"], f"{LV}. [A] stretches his arms up in joy, relieved and smiling widely.", "s7_16"),
 ("s716", ["crush"], f"{LV}. [A] pouts with her arms crossed, hurt, looking sideways, cleavage visible.", "s7_17"),
 ("s717", ["main"], f"{LV}. [A] looks flustered waving a hand, trying to explain.", "s7_18"),
 ("s718", ["bestie"], f"{LV}. [A] leans in with a wicked grin and a wink, teasing.", "s7_19"),
 ("s719", ["main"], f"{LV}. [A] shouts with a red face and a vein.", "s7_20"),
 ("s801", ["main"], f"{LV}, evening. [A] sits alone on the sofa, sighing happily with a peaceful smile.", "s8_01"),
 ("s802", ["main"], f"{LV}. [A] lies on the sofa with his eyes closed, small flowers and sparkles around him, serene.", "s8_02-04"),
 ("s803", ["main"], f"{LV}. [A] raises a hand in a thumbs-up on the sofa with a satisfied smile.", "s8_05"),
 ("s804", ["crush", "main"], f"{LV}. [A] approaches [B] on the sofa with her hands behind her back, shy and sweet. Exactly two people.", "s8_06-07"),
 ("s805", ["crush"], f"{LV}. Close view of [A] looking at the viewer with soft shy eyes and a deep blush, biting her lip.", "s8_08"),
 ("s806", ["main"], f"{LV}. [A] looks up curiously at someone standing in front of him, attentive.", "s8_09"),
 ("s807", ["crush"], f"{LV}. Close view of [A] with a sincere trembling smile and sparkling eyes, a deep blush, her cleavage visible.", "s8_10"),
 ("s808", ["main"], f"{LV}. [A] sweats with his mouth open, hesitating, eyes darting.", "s8_11"),
 ("s809", ["bestie"], f"{LV}. [A] pops up from behind the sofa with a grin and her chin on the backrest.", "s8_12"),
 ("s810", ["main"], f"{LV}. [A] screams in surprise, jumping with his arms flung up.", "s8_13"),
 ("s811", ["rival"], f"{LV}. [A] stands behind the sofa with her arms crossed and a cool smirk.", "s8_14"),
 ("s812", ["side"], f"{LV}. [A] peeks shyly from behind the sofa with a blush.", "s8_15"),
 ("s813", ["gamer"], f"{LV}. [A] holds up her phone with a smug smirk, a wink.", "s8_16"),
 ("s814", ["main"], f"{LV}. [A] shouts in disbelief, arms spread wide, eyes bulging.", "s8_17"),
 ("s815", ["crush"], f"{LV}. [A] blushes shyly, looking down with her fingers pressed together.", "s8_18"),
 ("s816", ["main"], f"{LV}. [A] looks softly with a sincere gentle smile and a blush.", "s8_19"),
 ("s817", ["main"], f"{LV}. [A] looks anxious, scratching his head and sweating.", "s8_20"),
 ("s818", ["bestie"], f"{LV}. [A] shakes her head with a cheeky smirk.", "s8_21"),
 ("s819", ["rival"], f"{LV}. [A] looks away with a cold smirk, her arms crossed.", "s8_22"),
 ("s820", ["gamer"], f"{LV}. [A] gives a thumbs-up with a wicked grin.", "s8_23"),
 ("s821", ["main"], f"{LV}. [A] screams with his hands on his cheeks, wide eyes.", "s8_24"),
 ("s822", [], "A smartphone glowing on a table in a dark room, a pink glowing heart on the screen (no readable text).", ""),
 ("s823", ["main"], f"{LV}. [A] turns pale with wide scared eyes, looking at his phone, trembling.", "s8_25"),
 ("s824", [], "A close-up of a smartphone screen with a glowing pink heart and a red ring-shaped alert (no readable text).", ""),
 ("s825", ["main"], f"{LV}. [A] looks up toward the front door with wide shaking eyes.", "s8_26"),
 ("s826", [], f"{LV}. The front door is open and a backlit silhouette of a woman with long wavy blonde hair stands in it waving one hand, only a black silhouette, mysterious.", "s8_27"),
 ("s827", ["main"], f"{LV}. [A] screams with his hands on his head and his mouth wide open, shaking, full-panic.", "s8_28"),
 ("o01", ["main"], f"{LV}. [A] stands looking straight at the viewer with a questioning tilt of his head, one hand raised.", "o_01"),
 ("o02", ["main"], f"{LV}. [A] raises one finger toward the viewer with a friendly smile.", "o_02"),
 ("o03", ["main"], f"{LV}. [A] raises two fingers with an explaining expression.", "o_03"),
 ("o04", ["main"], f"{LV}. [A] runs away comedically with a suitcase, trailing dust.", "o_04"),
 ("o05", ["main"], "A beautiful mountain top with pine trees and sunrise. [A] stands happily with a backpack and his arms stretched wide, a relaxed smile.", "o_05"),
 ("o06", ["bestie"], "A beautiful mountain top with pine trees. [A] pops out from behind a rock with a big backpack and a wide grin.", "o_06"),
 ("o07", ["main"], "A beautiful mountain top with pine trees. [A] screams in despair with his arms up.", "o_07"),
]

def build(items, slug):
    out = {}
    for sid, chars, desc, _ in items:
        L = "ABCD"
        note = ("References in order: " + ", ".join(f"reference {i + 1} is {CHAR[c]}" for i, c in enumerate(chars)) + ". ") if chars else ""
        d = desc
        for i, c in enumerate(chars): d = d.replace(f"[{L[i]}]", f"the character from reference {i + 1}")
        out[sid] = {"p": f"{STY} {note}Scene: {d}{EYE}", "refs": chars, "w": 1280, "h": 720, "seeds": [31]}
    return {"slug": slug, "refs_dir": "nhan-vat-moi/chuan2", "items": out, "steps": 4, "guidance": 1.0}

def expand(spec):
    out = []
    for part in spec.split(","):
        part = part.strip()
        if not part: continue
        if "-" in part:
            pre = part.rsplit("_", 1)[0]; a, b = part.rsplit("_", 1)[1].split("-")
            out += [f"{pre}_{i:02d}" for i in range(int(a), int(b) + 1)]
        else: out.append(part if "_" in part else part)
    return out

if __name__ == "__main__":
    n = len(SHOTS); q = (n + 1) // 2
    for k, name in enumerate("ab"):
        part = SHOTS[k * q:(k + 1) * q]
        (D / f"job-anh-{name}.json").write_text(json.dumps(build(part, f"toon-ep05-{name}"), ensure_ascii=False, indent=1), encoding="utf-8")
        print(name, len(part))
    (D / "shots.json").write_text(json.dumps([{"id": s[0], "lines": expand(s[3])} for s in SHOTS], ensure_ascii=False, indent=1), encoding="utf-8")
    print(n, "canh")
