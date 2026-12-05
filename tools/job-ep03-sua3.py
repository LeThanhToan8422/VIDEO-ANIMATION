"""Job sửa chung tập 3 lần 3 (seed 44) -> episodes/ep03/job-anh-sua3.json; xoá ảnh cũ của các id này (để gộp lại không lẫn).
Lỗi (soi 5/12 sau khi người dùng xem video):
- Mắt Main thiếu đồng tử (ảnh mẫu Main trung tính đã sửa 5/12, vẽ lại): s3l, s3p, s5a, s6f, s7c, s7i, s9d, s9e, s9i; người dùng đánh dấu thêm s3q, s6j, s3m.
- Nắm tay sai người: s3k, s3p (Bestie nắm tay Main), s4a (Main-Side-Crush nắm chuỗi), s5j (Gamer nắm tay Rival).
- Tay thừa/lạ: s2g (tay thứ 3 của Main), s2c (bàn tay ma trong túi), s9i (tay giơ lên chỉ có cục tay áo), s9n (Crush 3 tay).
- Phụ kiện lẫn: s5l (Rival đeo băng đô tai mèo của Gamer)."""
import importlib.util, json, glob, os
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "episodes" / "ep03"
s = importlib.util.spec_from_file_location("v2", ROOT / "tools" / "job-ep03-anh-v2.py"); v2 = importlib.util.module_from_spec(s); s.loader.exec_module(v2)
S = {x[0]: x for x in v2.m3.SHOTS}
EYES = (" The boy has two big white oval eyes and EACH eye has its own clearly visible black round pupil dot, both pupils looking in the same direction; "
        "no eye is ever a blank white shape without a pupil.")
HANDS = " Every person has exactly two arms: no extra arm, no extra hand, no floating hand; each hand is attached to a sleeve and shows five fingers."
NOHOLD = " Nobody holds anybody's hand; all hands are separate."
DESC = {  # thay mô tả cảnh khi cần
 "s4a": ("a clean cosy apartment living room with a sofa, coffee table, big window, wooden floor. [A] strides in front with one arm waving them on, looking back with a determined face. "
         "[B] and [C] follow behind her, [B] and [C] holding only each other's hand. [A] touches nobody. Exactly three people."),
 "s5j": ("An apartment hallway. [A] pops up from behind [B] wearing headphones, grinning slyly with both hands raised in a playful 'boo' pose. "
         "[B] jumps in surprise with both hands up beside her head. The two women stand apart and do not touch each other."),
}
EXTRA = {
 "s2c": EYES + HANDS + " The boy holds a pen in one hand and keeps his other hand clearly visible resting on the table; no hand hidden inside the hoodie.",
 "s2g": HANDS + " The boy hugs the frame with exactly two hands, one on each side of the frame, both connected to his sleeves; no third hand anywhere." + EYES,
 "s3k": EYES + HANDS + " The two women on the left keep their hands to themselves (one points, the other covers her mouth); neither touches the boy. Only the woman with long burgundy hair holds the boy's hand.",
 "s3l": EYES + HANDS,
 "s3m": HANDS + NOHOLD + " Both women have two clear eyes with pupils.",
 "s3p": EYES + HANDS + " The woman on the left keeps both hands at her sides and touches nobody; only the boy and the woman with long burgundy hair hold each other's hands.",
 "s3q": EYES + HANDS + NOHOLD,
 "s4a": EYES + HANDS,
 "s5a": EYES + HANDS + NOHOLD,
 "s5j": HANDS,
 "s5l": HANDS + " The woman with long wavy dark purple hair wears only a small purple X hair clip: no headphones, no headband, no cat ears on her. Only the white-haired woman wears cat-ear headphones.",
 "s6f": EYES + HANDS,
 "s6j": EYES + HANDS + " Both of the boy's eyes are fully visible with pupils; the napkin hand touches only his cheek.",
 "s7c": EYES + HANDS,
 "s7i": EYES + HANDS,
 "s9d": EYES + HANDS + " The boy is sad but his eyes are wide open white ovals with pupils (no closed or all-black eyes).",
 "s9e": EYES + HANDS,
 "s9i": EYES + HANDS + " The boy's raised hand is a real hand with five visible fingers, not a bundled sleeve.",
 "s9n": HANDS + " The woman with long burgundy hair has exactly two arms: one gesturing, the other hanging at her side. The boy pulls the suitcase with one hand and keeps the other in his pocket." + NOHOLD,
}
IDS = list(EXTRA)
items = [(i, S[i][1], DESC.get(i, S[i][2]), "") if len(S[i]) > 3 else (i, S[i][1], DESC.get(i, S[i][2])) for i in IDS]
job = v2.build([(i, c, d) for i, c, d, *_ in items], "toon-ep03-sua3")
for i in IDS:
    it = job["items"][i]; it["p"] += EXTRA[i]; it["seeds"] = [44]
(D / "job-anh-sua3.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(IDS), "anh:", " ".join(IDS), "| refs_dir:", job.get("refs_dir"))
