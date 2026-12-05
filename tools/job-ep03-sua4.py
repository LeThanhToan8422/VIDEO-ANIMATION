"""Job sửa chung tập 3 lần 4 (seed 45) -> episodes/ep03/job-anh-sua4.json.
Còn lỗi sau sua3: s2g (Main 3 bàn tay), s3k/s3p/s4a (người thứ ba vẫn nắm tay Main -> đổi bố cục: tách xa + hai tay bận việc khác),
s5a (Rival nhân đôi: một ngồi sofa, một đứng), s5j (Rival đeo tai mèo của Gamer)."""
import importlib.util, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "episodes" / "ep03"
s = importlib.util.spec_from_file_location("v2", ROOT / "tools" / "job-ep03-anh-v2.py"); v2 = importlib.util.module_from_spec(s); s.loader.exec_module(v2)
EYES = (" The boy has two big white oval eyes and EACH eye has its own clearly visible black round pupil dot; no eye is ever a blank white shape.")
HANDS = " Every person has exactly two arms and two hands: no extra arm, no extra hand, no floating hand."
DESC = {
 "s2g": ("A cosy bedroom at night. [A] lies on his back on a bed with the framed picture of a smiling girl with very long wavy dark burgundy-brown hair and a pink hair bow pressed flat against his chest, "
         "both of his arms wrapped over the frame so only two hands are visible, one hand on the left edge and one on the right edge of the frame; pink hearts float around, dreamy blissful face. Nothing else on his body is a hand."),
 "s3k": ("A sunny street. On the far left stands [A], the woman with double buns, pointing at the pair with her right arm and her left hand on her own hip; right beside her stands [B], the woman with orange hair and round glasses, "
         "gasping with BOTH of her hands pressed against her own cheeks. A clear gap of empty pavement separates these two women from the pair on the right. On the right, [C] the cartoon boy and [D] the woman with long burgundy hair "
         "stand close and hold only each other's hand. Neither [A] nor [B] touches the boy. Exactly four people."),
 "s3p": ("A sunny street. On the left stands [A], the woman with double buns, with her arms folded across her chest and a deadpan stare, standing a full arm's length away from the others. "
         "On the right, [B] the cartoon boy and [C] the woman with long burgundy hair stand side by side holding only each other's hand stiffly. [A] touches nobody. Exactly three people."),
 "s4a": ("a clean cosy apartment living room with a sofa, coffee table, big window, wooden floor. In the foreground on the left, [A] the woman with double buns walks ahead alone, swinging both arms and glancing back with a determined face. "
         "Behind her, farther away on the right, [B] the cartoon boy and [C] the woman with long burgundy hair walk side by side holding only each other's hand. [A] is several steps ahead and touches nobody. Exactly three people."),
 "s5a": ("a clean cosy apartment living room with a sofa, coffee table, big window, wooden floor. [A] the cartoon boy and [B] the woman with long burgundy hair and pink bow sit side by side on the sofa; the sofa holds only these two people. "
         "[C] the woman with long dark purple hair is the only purple-haired person: she stands alone near the window with her arms crossed and a cool look. Exactly three people, [C] appears only once."),
 "s5j": ("An apartment hallway. [A] the white-haired woman wearing cat-ear headphones pops up from behind [B], grinning slyly with both hands raised in a playful 'boo' pose. "
         "[B] the woman with long dark purple hair jumps in surprise with both hands raised beside her face. [B] has a bare head with only a small purple X hair clip: no headphones, no headband and no cat ears. The two women do not touch."),
}
EXTRA = {"s2g": HANDS + EYES, "s3k": HANDS + EYES, "s3p": HANDS + EYES, "s4a": HANDS + EYES, "s5a": HANDS + EYES, "s5j": HANDS}
S = {x[0]: x for x in v2.m3.SHOTS}
job = v2.build([(i, S[i][1], DESC[i]) for i in DESC], "toon-ep03-sua4")
for i in DESC:
    it = job["items"][i]; it["p"] += EXTRA[i]; it["seeds"] = [45]
(D / "job-anh-sua4.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8"); print(len(DESC), "anh")
