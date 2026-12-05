"""Job sửa 2 tập 3 (seed 43): s9h vẫn sai (2 Main, Crush lai Rival) -> episodes/ep03/job-anh-sua2.json."""
import importlib.util, json, glob, os
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "episodes" / "ep03"
s = importlib.util.spec_from_file_location("v2", ROOT / "tools" / "job-ep03-anh-v2.py"); v2 = importlib.util.module_from_spec(s); s.loader.exec_module(v2)
desc = ("the apartment living room in daytime. [A] stands on the left with her arms crossed and a cold glare, [B] stands on the right with her arms crossed glaring back, "
        "and [C] the cartoon boy stands in the exact middle between them at the same size as a normal adult, sweating, looking from one to the other. Three different people: [A] is the woman with long burgundy-brown hair and a pink bow (no purple anywhere on her), "
        "[B] is the woman with long wavy dark purple hair and a black choker, [C] is the round black ball-headed boy. Exactly one boy, never two.")
job = v2.build([("s9h", ["crush", "rival", "main"], desc)], "toon-ep03-sua2")
job["items"]["s9h"]["seeds"] = [43]
(D / "job-anh-sua2.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
for f in glob.glob(str(D / "anh-sua" / "s9h-s42.png")): os.remove(f)
print("ok")
