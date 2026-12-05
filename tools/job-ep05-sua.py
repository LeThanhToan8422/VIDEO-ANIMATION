"""Job sửa tập 5: vẽ lại các ảnh bị thừa/nhân đôi người -> episodes/ep05/job-anh-sua.json, xoá ảnh lỗi cũ.
  python tools/job-ep05-sua.py"""
import importlib.util, json, glob, os
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "episodes" / "ep05"
s = importlib.util.spec_from_file_location("j", ROOT / "tools" / "job-ep05-anh.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
IDS = ("s101 s102 s103 s203 s302 s310 s312 s314 s317 s402 s411 s414 s420 s508 s521 s523 s604 s616 s702 s704 s710 s713 s719 s808 o02 "
       "s205 s217 s304 s308 s405 s416 s418 s504 s514 s517 s619 s708 s814 s821 o03 s603 s606 s609 s611 s705 s706 s818 s819 s718 s817 s825 s823").split()
S = {x[0]: x for x in m.SHOTS}
job = m.build([S[i] for i in IDS], "toon-ep05-sua")
for i in IDS:
    it = job["items"][i]; c = S[i][1][0]
    who = "exactly one boy with a smooth black round head and nobody else" if c == "main" else "exactly one woman and nobody else"
    it["p"] += (f" IMPORTANT: ONE single character alone in the picture: {who}; no second copy of the character, no other people, no background people, no reflections of people. "
                "He has no hair at all." if c == "main" else f" IMPORTANT: ONE single character alone in the picture: {who}; no second copy, no other people, no background people.")
    if i == "s103": it["p"] += " He wears his green hoodie and is alone on the bed."
    it["seeds"] = [32]
(D / "job-anh-sua.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
n = 0
for i in IDS:
    for f in glob.glob(str(D / "anh-*" / f"{i}-s31.png")): os.remove(f); n += 1
print(len(IDS), "anh sua; da xoa", n, "anh loi")
