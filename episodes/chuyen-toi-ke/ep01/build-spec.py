"""Tập 01: dựng lại images + shots trong spec.json theo bảng dưới (mỗi câu/cụm câu một ảnh diễn đúng lời, mặt cường điệu).
Giữ nguyên characters + lines (giọng đã có). Chạy: python episodes/chuyen-toi-ke/ep01/build-spec.py"""
import json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P = Path(__file__).with_name("spec.json")
s = json.loads(P.read_text(encoding="utf-8"))
D = {c["id"]: c["desc_en"] for c in s["characters"]}
TI, SOI, BA, ME = D["ti"], D["soi"], D["ba"], D["me"]
SOI_AP = SOI + ", wearing a white kitchen apron"
FOREST = "sunny forest dirt path"
# (lines, prompt, motion, focus, sfx)
T = [
 (["001"], f"Epic movie-poster parody, extreme low angle: {SOI}, standing on a rock in heroic pose, cape of storm clouds, lightning behind, glowing yellow eyes, huge ridiculous toothy snarl, claws spread, dramatic red sky", "zoom_in", [.5,.4], []),
 (["002"], f"Medium shot at dusk in front of a log cabin: {SOI_AP} with a frilly ruffled pink apron, solo portrait of a lone character, only one wolf, holding exactly one single broom, dead hollow eyes with huge dark bags under them, drooping ears, a heap of leaves around him, hopeless face", "still", [.5,.45], [{"name":"trombone","at":"end"}]),
 (["003"], f"Extreme close-up of the sad face of {SOI}, one giant tear rolling down the snout, eyes glittering looking at the sunset, trembling lower lip, melodramatic soap-opera face", "zoom_in", [.5,.45], []),
 (["004"], "A wicker basket full of cookies and cakes on a wooden kitchen table, glowing like a holy relic with golden god-rays and sparkles, dawn light through the window, epic parody of a treasure, no people", "zoom_in", [.5,.5], [{"name":"magic","at":"start"}]),
 (["005"], f"Cozy kitchen, wide shot: {ME} holding out a wicker basket solemnly, while {TI} stands stiffly saluting like a soldier receiving a mission, chest puffed, tiny serious face", "zoom_in", [.5,.5], []),
 (["006"], f"Giant close-up of {ME} wagging a huge pointing finger right at the camera, furrowed eyebrows, stern mouth, shouting; tiny {TI} cowering at the bottom corner with big scared eyes", "zoom_in", [.5,.4], []),
 (["007"], f"{TI}, heroic pose with hands on hips and chin raised, upright head with normal anatomy, face clearly visible in front view, giant sparkly proud eyes, ridiculous huge grin, stars twinkling around him, holding a wicker basket high like a trophy, kitchen background, medium full shot", "still", [.5,.45], []),
 (["008"], f"Close-up of {ME}, one eyebrow raised impossibly high, flat doubtful mouth, tiny dot pupils looking sideways, a huge sweat drop on her forehead, deadpan", "still", [.5,.45], []),
 (["009"], f"{TI} giving an enormous thumbs-up straight to the camera, shiny teeth sparkle ting, eyes closed in a smug grin, sparkles everywhere, mother's blurry worried face in the background", "punch", [.5,.45], [{"name":"ting","at":"start"}]),
 (["010"], f"Kitchen, comedic face-off: {ME} on the left and {TI} on the right staring at each other, both with tiny dot eyes and flat mouths, big sweat drops, a dark shadow with little devil horns looming behind the boy", "zoom_in", [.5,.5], []),
 (["011"], f"{TI} speed-walking like a stiff Olympic race walker, arms swinging high, chin up, very serious determined face, dust cloud behind, holding wicker basket, {FOREST}", "pan_right", [.5,.5], [{"name":"steps","at":"start"}]),
 (["012"], f"{TI} counting rules on his fingers with eyes closed and lips moving, very serious self-checking face, forest background, a bird watching him", "still", [.5,.4], []),
 (["013"], f"{TI} snapping his head sideways, eyes turned into giant glittering stars, jaw dropped, spotlight on one huge glowing flower beside the path, sparkles", "punch", [.4,.4], [{"name":"ting","at":"start"}]),
 (["014"], f"{TI} flying through the air arms wide open diving into a field of colorful flowers, ecstatic wide-open mouth, petals exploding everywhere, basket dropped on the path", "shake", [.5,.45], [{"name":"whoosh","at":"start"}]),
 (["015"], f"{TI} buried under an absurdly huge armful of flowers, leaves and lumpy rocks piled on his head, only eyes visible, wobbling, wicker basket abandoned far behind him, a long trail of dropped flowers behind him, no signs, no text", "zoom_out", [.5,.5], []),
 (["016"], f"Extreme close-up of {TI} holding up an ugly lumpy rock right at his face, eyes enormous and sparkling in awe, rock shining with cartoon glints", "zoom_in", [.5,.45], []),
 (["017"], f"Dark spooky bush, only two glowing yellow eyes and a toothy grin of {SOI} peeking out between leaves, dramatic evil spotlight and mist, parody horror movie, in the far background a tiny boy skipping", "zoom_in", [.5,.5], [{"name":"scratch","at":"start"}]),
 (["018"], f"{SOI}, rubbing paws together with a huge evil grin showing every tooth, eyebrows in a deep V, red glowing eyes, lightning flash behind the bush, over-the-top villain laugh", "punch", [.5,.4], []),
 (["019"], f"{SOI}, hiding behind a ridiculously thin sapling that is far too skinny, body sticking out on both sides, a leaf stuck on his head, a bird nest and spider web between his ears, face poker-straight, only ONE wolf in the picture trying to look hidden", "still", [.5,.5], []),
 (["020"], f"{SOI} ONE single wolf standing on one leg shaking the other numb leg, a snail crawling over his foot and ants on his tail, cheeks puffed, grumpy squinting eyes, in a bush", "shake", [.5,.5], []),
 (["021"], f"{SOI} in his messy den practicing a scary face in front of a mirror, ridiculous cheesy pose with claws up, mirror reflection shows an even sillier face, crumpled paper balls on the floor", "zoom_in", [.5,.5], []),
 (["022"], f"{SOI} leaning toward the camera with a huge unnaturally sweet fake smile, sparkly pupils, head tilted, a flower hidden behind his back, extremely creepy yet cute, forest path", "zoom_in", [.5,.4], [{"name":"ting","at":"start"}]),
 (["023"], f"Close-up of {TI} with completely flat dot eyes and a flat line mouth, utterly unimpressed deadpan face, holding a wicker basket, forest background", "still", [.5,.45], []),
 (["024"], f"{SOI} leaning way down toward a small boy, one eye squinting slyly, a fake casual smile with one fang showing, sweat drop, forest path", "zoom_in", [.5,.4], []),
 (["025","026"], f"Two shot: {SOI} twitching with eyes darting sideways and huge sweat drops flying off, forced casual grin, while small {TI} in the foreground stares at him with flat dot eyes, forest", "shake", [.5,.45], []),
 (["027"], f"{TI} squinting hard with one eye bigger than the other, pointing an accusing finger up at the camera like a tiny detective, lips pursed, suspicious", "punch", [.5,.4], []),
 (["028"], f"{SOI} laughing nervously with sweat spraying from his head in all directions, spiral eyes, forced grin, waving both hands and pointing at a distant oak, motion lines, forest", "shake", [.5,.45], []),
 (["029"], f"{SOI} slumped in despair with glassy eyes, a pile of crumpled script papers flying away in the wind around him, face of total failure, forest", "zoom_out", [.5,.5], [{"name":"trombone","at":"end"}]),
 (["030","031"], f"{TI} looking up with huge innocent sparkly eyes and tilted head, while {SOI} behind him holds a little fake golden halo on a stick above his own head and smiles an obviously fake angelic smile", "still", [.5,.45], []),
 (["032"], f"A small boy {TI} squinting suspiciously in the foreground; in a cartoon thought bubble at upper right, a wolf dressed as a tough mafia loan shark in a sharp suit, dark sunglasses and cracking knuckles", "zoom_in", [.5,.5], []),
 (["033"], f"{SOI}, gasping with a paw dramatically over his chest, mouth in a giant O, one tear, eyebrows up, drama-queen offended face, forest", "punch", [.5,.4], []),
 (["034"], f"{TI} sitting behind a tiny wooden desk like a strict government clerk, holding a giant rubber stamp, bored face, stacks of blank papers on the desk, humorous, no signs, no text", "still", [.5,.5], [{"name":"stamp","at":"start"}]),
 (["035"], f"{SOI} with spiral swirling eyes and head tilted, mouth open, total confusion, three question-mark shapes floating around his head", "zoom_in", [.5,.4], []),
 (["036"], f"Extreme close-up of {TI} with laser-serious narrowed eyes and deadly calm face, dramatic spotlight from below, ominous, parody of a thriller", "punch", [.5,.45], [{"name":"stamp","at":"start"}]),
 (["037"], f"{SOI} frozen stiff like a stone statue, face pale gray and cracked, mouth open, eyes empty dots, a bird sitting on his head, tumbleweed rolling past, forest path", "still", [.5,.45], [{"name":"scratch","at":"start"}]),
 (["038"], f"{SOI}, rigid forced smile with a twitching eyebrow and a popping vein, one finger stiffly pointing down a path, exaggerated calm, forest", "zoom_in", [.5,.45], []),
 (["039"], f"{TI} with narrowed suspicious eyes, head tilted, one eyebrow raised, hand on hip, looking up at the camera, forest", "still", [.5,.45], []),
 (["040"], f"{SOI} stammering and sweating, holding a crumpled torn map UPSIDE DOWN, eyes darting, sweat drops, tongue tied in a knot, forest", "shake", [.5,.45], []),
 (["041"], f"{TI} with one eyebrow raised sky high and a flat unimpressed mouth, arms crossed, small boy looking up, deadpan sarcasm", "still", [.5,.45], []),
 (["042"], f"{SOI} hugging a huge globe with a sweaty fake grin, nodding, eyes darting, library shelves behind, ridiculous", "zoom_in", [.5,.45], []),
 (["043"], f"{SOI} looking guiltily at the camera, snout growing comically long like Pinocchio's nose, giant sweat drop, awkward embarrassed smile, forest", "zoom_in", [.45,.45], [{"name":"boing","at":"start"}]),
 (["044"], f"{SOI} squeezing a way-too-small red hooded cape over his head, ears poking out, snout stuck out, evil determined grin, rubbing paws, alone in a plain dim cave den with a plain empty brown wall behind him, evil scheming eyes, no writing, no text, no paper", "punch", [.5,.45], []),
 (["045"], f"Close-up of {SOI} looking up with worried eyes, a thought bubble above him showing a blurry grandmother silhouette with a huge question mark, comedic realization", "zoom_in", [.5,.5], []),
 (["046"], f"{SOI}, collapsed panting on the doorstep of a small cottage, tongue hanging out, sweat flying, hurriedly smoothing his fur with a comb, one paw raised to knock, flowers by the door", "pan_right", [.5,.5], [{"name":"steps","at":"start"}]),
 (["047"], f"{SOI} at a cottage door wearing a too-small red hood, hands clasped under his chin, fluttering long eyelashes in a cute baby pose, holding a bunch of flowers, ridiculously fake sweet", "punch", [.5,.45], [{"name":"knock","at":"start"}]),
 (["048"], f"{BA} peeking out of a half-opened wooden door, completely calm sleepy eyes behind round glasses, flat mouth, holding her cane, utterly unimpressed", "still", [.5,.45], []),
 (["049"], f"{SOI} in panic with eyes bulging out and jaw dropped, red hood sliding off one ear, sweat spraying, improvising wildly with waving paws, at a cottage door", "shake", [.5,.45], []),
 (["050"], f"{BA} calmly tapping her cane on the floor and pointing at the wolf with a sleepy flat expression, eyes half closed, door behind her, tiny {SOI} cowering before her", "zoom_in", [.5,.45], []),
 (["051"], f"{BA} holding two shopping bags with a leek sticking out, completely calm and relaxed, while {SOI} stands stiff in front of her with a wide sweaty frozen smile, in a doorway", "zoom_out", [.5,.5], []),
 (["052","053"], f"Close-up: {BA} pointing at the wolf's ear with huge magnified eyes behind round glasses, while {SOI} strikes a fashion-model pose with one paw on hip, big fake smile, sweat drop", "still", [.5,.45], []),
 (["054","055"], f"{BA} pointing sharply at the wolf's long snout; {SOI} cross-eyed sniffing a daisy with his huge snout, sweat drop, weak desperate smile", "still", [.5,.5], []),
 (["056","057"], f"Extreme close-up of the toothy open mouth of {SOI} with every pointy fang shown in a fading forced laugh, tiny sweat drops, {BA} peering into his mouth with a magnifying glass", "zoom_in", [.5,.5], []),
 (["058"], f"Extreme close-up of {BA} with a sweet gentle smile but dark glowing menacing eyes behind her glasses, dark aura around her, parody horror, tiny {SOI} trembling in the background doorway", "punch", [.5,.45], [{"name":"door","at":"start"}]),
 (["059"], f"Job interview parody: {SOI} sitting on a small stool nervously gripping a resume paper that is trembling, while {BA} sits behind a desk wearing glasses and holding a clipboard, looking strict, cozy cottage room", "zoom_out", [.5,.5], []),
 (["060","061"], f"{TI} at a wooden cottage door mid-knock with both hands cupped around his mouth shouting cheerfully, mouth wide open, basket on arm, sunny", "still", [.5,.45], [{"name":"knock","at":"start"}]),
 (["062","063"], f"Cottage interior: {BA} welcoming on the left, {TI} in the middle pointing a finger in surprise, and {SOI} at right sitting stiffly on a stool with a nervous frozen grin and a sweat drop", "zoom_in", [.5,.5], []),
 (["064"], f"Close-up of {SOI} startled, eyes huge, pupils tiny, fur standing on end, mouth stretched, sweat drop", "punch", [.5,.45], []),
 (["065"], f"{TI} tattling with an innocent angelic face, pointing a finger sideways, big sparkly innocent eyes, matter-of-fact, cottage interior, only one character in the picture", "still", [.5,.45], []),
 (["066"], f"{SOI} panicking, both paws waving in the air, sweat exploding from his head, eyes bulging, shouting, motion lines, cottage interior", "shake", [.5,.45], []),
 (["067"], f"Extreme close-up of {BA} with a soft sweet smile and clasped hands, eyes glowing creepy, dark swirling background, ominous", "zoom_in", [.5,.45], [{"name":"scratch","at":"start"}]),
 (["068"], f"{SOI} jumping up from a stool and tearing off the tiny red hood, roaring with mouth wide open full of fangs, claws spread, lightning flash, tea cups and plates flying around him, over-the-top villain moment", "shake", [.5,.4], [{"name":"thud","at":"start"}]),
 (["069"], f"{TI} calmly chewing a cookie with cheeks full, totally unbothered, in the foreground, while a blurred GRAY wolf roars in the background, cottage kitchen", "still", [.5,.45], []),
 (["070"], f"{BA} raising one wise finger, calm practical face, huge mountain of dirty dishes piled up behind her on a table", "zoom_in", [.5,.5], []),
 (["071"], f"{SOI} with his jaw dropped to the floor and eyes popped out on springs, completely frozen with shock, cottage kitchen", "punch", [.5,.45], [{"name":"boing","at":"start"}]),
 (["072"], f"{BA} pointing sternly at a broom in the corner and a huge tower of dirty dishes, while {SOI} stands holding the broom in confusion, cottage kitchen", "pan_right", [.5,.5], []),
 (["073"], f"{SOI} protesting weakly with puppy eyes, droopy ears, limp broom in his paw, pleading face, plain wall background, no text, no watermark, no logo, no signature", "still", [.5,.45], []),
 (["074"], f"{TI} deadpan innocent holding up a blank paper form and a pen toward the camera like an official, flat dot eyes", "still", [.5,.45], []),
 (["075"], f"{SOI} furious, face red, steam shooting from both ears, vein popping, stomping, fists clenched, roaring", "shake", [.5,.45], []),
 (["076"], f"{BA} shaking a soapy finger at the camera with gentle but firm face, one hand on her hip, plain cottage interior, no smoke, no steam", "zoom_in", [.5,.45], []),
 (["077"], f"{TI} nodding sagely like a wise old man with arms crossed and eyes closed, tiny proud smile, cottage", "still", [.5,.45], []),
 (["078"], f"{SOI_AP} in pink rubber gloves washing a mountain of dishes, soap bubbles all over his head and ears, broken-spirit eyes, ridiculous frilly apron, cottage kitchen", "zoom_out", [.5,.5], [{"name":"pop","at":"start"}]),
 (["079"], f"{TI} sitting at the table happily chewing a huge cake with cheeks stuffed, crumbs everywhere, smug grin, with a tiny wolf washing dishes in the background", "still", [.5,.5], []),
 (["080"], f"{SOI} spinning around furiously with a plate flying out of his paw, soap bubbles spraying everywhere, indignant face, motion lines", "shake", [.5,.45], []),
 (["081"], f"{BA} smiling sweetly with a bright sunshine halo and flowers around her, pointing a long broom handle toward a dusty yard, cottage porch", "zoom_in", [.5,.45], []),
 (["082"], f"{SOI} slumped, face pale and drained of color, eyes empty dots, holding a tiny white surrender flag, soap bubble popping on his nose, hollow defeated", "zoom_in", [.5,.45], [{"name":"trombone","at":"end"}]),
 (["083"], f"{BA} holding a small notepad and writing with a pencil, sweet eyes closed in a smile, {SOI} shrinking in the foreground looking back at her in horror", "zoom_in", [.5,.45], []),
 (["084"], f"{SOI} front view, one single snout, humble, wringing his paws, big teary puppy eyes, standing in a cottage doorway, small voice", "punch", [.5,.5], [{"name":"pop","at":"start"}]),
 (["085"], f"{SOI_AP} sweeping an already spotless yard with great effort at sunrise, sparkling clean ground, {BA} watching from the porch with a notepad and a faint evil sweet smile", "zoom_in", [.5,.5], []),
 (["086"], f"{BA} sitting in a rocking chair holding a glowing tablet, staring straight at the camera with a sweet but creepy smile, and a tiny wolf sweeping far away in the background", "punch", [.5,.45], [{"name":"ting","at":"end"}]),
 (["087","088"], f"Kitchen: {ME} bending forward with narrowed suspicious eyes to look closely at {TI}, who answers with a deadpan casual face holding a lollipop", "zoom_in", [.5,.5], []),
 (["089"], f"Medium shot of {ME} standing in a kitchen with one eye twitching, flat mouth, huge sweat drop, deadpan, normal human proportions", "punch", [.5,.45], []),
 (["090"], f"{TI} with a fake golden halo over his head and an innocent angelic smile, big shiny eyes, kitchen", "still", [.5,.45], [{"name":"ting","at":"start"}]),
 (["091"], f"Kitchen: {ME} and {TI} standing side by side both with tired half-closed eyes and flat mouths, drooping shoulders, tiny puffs of breath, same exhausted expression, warm light", "zoom_out", [.5,.5], [{"name":"trombone","at":"end"}]),
]
images, shots = [], []
for k, (ln, pr, mo, fo, sfx) in enumerate(T, 1):
    iid = f"G{k:02d}"
    images.append({"id": iid, "prompt": pr, "w": 1344, "h": 768})
    sh = {"lines": ln, "image": iid, "motion": mo, "focus": fo}
    if sfx: sh["sfx"] = sfx
    shots.append(sh)
assert [x for sh in shots for x in sh["lines"]] == [l["id"] for l in s["lines"]], "thiếu/thừa dòng"
s["images"], s["shots"] = images, shots
P.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(images), "ảnh,", len(shots), "shot")
