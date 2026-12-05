"""Job sửa 2 tập 5: các ảnh người dùng chỉ lỗi (mắt/tay/chân/double/người thừa) -> episodes/ep05/job-anh-sua2.json, xoá ảnh lỗi cũ."""
import importlib.util, json, glob, os
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "episodes" / "ep05"
s = importlib.util.spec_from_file_location("j", ROOT / "tools" / "job-ep05-anh.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
IDS = ("s106 s114 s207 s211 s301 s318 s407 s419 s425 s509 s510 o04 s515 s516 s519 s528 s608 s610 s614 s618 s703 s707 s715 s717 s803 s806 s810 s816 s822 s824 s826").split()
S = {x[0]: x for x in m.SHOTS}
job = m.build([S[i] for i in IDS], "toon-ep05-sua2")
ANA = (" Anatomy must be perfect: every person has exactly two eyes each with a clear black pupil, exactly two arms and two hands with five fingers each, exactly two legs and two feet, "
       "no extra or missing limbs, no extra eyes, hands and feet drawn correctly and in the right place.")
for i in IDS:
    it = job["items"][i]; n = len(S[i][1])
    cnt = f" Exactly {n} {'person' if n == 1 else 'people'} in the picture and nobody else; no duplicate of any character, no background people." if n else (" Only the one silhouette and nobody else." if i == "s826" else " Exactly two women facing the viewer and nobody else, no duplicates, no men.")
    it["p"] += ANA + cnt; it["seeds"] = [33]
(D / "job-anh-sua2.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
k = 0
for i in ([] if os.environ.get('KEEP') else IDS):
    for f in glob.glob(str(D / "anh-*" / f"{i}-s31.png")): os.remove(f); k += 1
print(len(IDS), "anh; xoa", k)
