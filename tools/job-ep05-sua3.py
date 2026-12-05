"""Job sửa 3 tập 5 -> episodes/ep05/job-anh-sua3.json (seed 34), xoá ảnh lỗi cũ.
Lỗi: Main mọc tóc/đầu méo, người thừa ở cảnh chỉ có điện thoại/bóng đen, chữ giả trên poster/biển, chân bị cắt."""
import importlib.util, json, glob, os
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "episodes" / "ep05"
s = importlib.util.spec_from_file_location("j", ROOT / "tools" / "job-ep05-anh.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
MAIN_FIX = "s101 s823 s604 s825 s312 s317 s416 s508 s514".split()
PHONE = "s318 s822 s824".split()
GAMEPOSTER = "s517 s611 s616 s619 s702 s704 s705 s706 s708 s710 s713 s515 s516 s608 s610 s614 s618 s703 s707".split()
IDS = MAIN_FIX + ["s826", "s528"] + PHONE + GAMEPOSTER
S = {x[0]: x for x in m.SHOTS}
job = m.build([S[i] for i in IDS], "toon-ep05-sua3")
ANA = (" Anatomy must be perfect: every person has exactly two eyes each with a clear black pupil, exactly two arms and two hands with five fingers each, exactly two legs and two feet fully visible, no extra or missing limbs.")
BALD = " The boy's head is a perfectly round, smooth, glossy black ball: completely bald, no hair, no bangs, no fringe, no tuft, no pointed top, symmetrical."
NOTXT = " Absolutely no letters, words, logos or captions anywhere: posters on the wall show only abstract colourful silhouettes and artwork, monitors show only abstract light effects, signs are blank."
for i in IDS:
    it = job["items"][i]; ch = S[i][1]; add = ""
    if i in PHONE: add = " Only the smartphone fills the picture: no people, no hands, no faces." + NOTXT
    elif i == "s826": add = " Exactly one person only: a single pure black backlit silhouette of a woman with long wavy hair standing in the open doorway; no other person, no coloured woman anywhere."
    else:
        n = len(ch); add = ANA + f" Exactly {n} {'person' if n == 1 else 'people'} in the picture and nobody else; no duplicate, no background people."
        if "main" in ch: add += BALD
        if i in GAMEPOSTER or i == "s528": add += NOTXT
        if i == "s514": add += " Show the whole body with both full shoes inside the frame."
    it["p"] += add; it["seeds"] = [34]
(D / "job-anh-sua3.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
k = 0
for i in IDS:
    for f in glob.glob(str(D / "anh-*" / f"{i}-s3[123].png")): os.remove(f); k += 1
print(len(IDS), "anh; xoa", k)
