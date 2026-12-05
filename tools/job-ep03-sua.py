"""Job sửa tập 3 (seed 42) -> episodes/ep03/job-anh-sua.json; xoá ảnh lỗi cũ (s41).
Lỗi: s3b chia 2 khung (Main 2 lần); s3k thiếu Main + double Crush; s9h Main bị thay bằng cậu bé người thật; s4o hai chân Bestie khác nhau;
s6m bóng người thừa ở góc; s3o/s7f đùi Bestie lộ màu da giữa quần short và tất."""
import importlib.util, json, glob, os
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "episodes" / "ep03"
s = importlib.util.spec_from_file_location("v2", ROOT / "tools" / "job-ep03-anh-v2.py"); v2 = importlib.util.module_from_spec(s); s.loader.exec_module(v2)
S = {x[0]: x for x in v2.m3.SHOTS}
LEGS = " Both legs must look exactly identical: bare thighs between the black shorts and the white thigh-high socks, same white socks on both legs."
EXTRA = {
 "s3b": " One single continuous picture showing the boy exactly once: no split screen, no two panels, no second copy of the boy, no dividing line.",
 "s3k": " Four different people side by side: on the left the woman with double buns, then the woman with orange hair and glasses, and on the right the cartoon boy with a round black ball head and green hoodie, then the woman with long burgundy hair. Only ONE woman has long burgundy hair; the boy is never a woman.",
 "s9h": " The boy is the cartoon with a smooth round black ball head, never a human boy and never a character with purple short hair. The woman with long burgundy hair and pink bow has no purple hair clip. Only the woman with long wavy dark purple hair has purple hair. Exactly three people.",
 "s4o": LEGS,
 "s6m": " She sits completely alone: no other person, no dark silhouette, no coat, no hair or shadow shape at any edge of the picture, only empty chairs and tables.",
 "s3o": LEGS, "s7f": LEGS,
}
IDS = list(EXTRA)
job = v2.build([S[i] for i in IDS], "toon-ep03-sua")
for i in IDS:
    it = job["items"][i]; it["p"] += EXTRA[i]; it["seeds"] = [42]
(D / "job-anh-sua.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
k = 0
for i in IDS:
    for f in glob.glob(str(D / "anh-*" / f"{i}-s41.png")): os.remove(f); k += 1
print(len(IDS), "anh; xoa", k)
