"""Dựng job ảnh cho tập từ episodes/<ep>/shots_def.py: python tools/job-anh-tap.py ep06 -> job-anh-a.json, job-anh-b.json, shots.json (seed 41)"""
import importlib.util, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; ep = sys.argv[1]; D = ROOT / "episodes" / ep
def load(name, p):
    s = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
v2 = load("v2", ROOT / "tools" / "job-ep03-anh-v2.py"); sd = load("sd", D / "shots_def.py")
S = sd.SHOTS; q = (len(S) + 1) // 2
for k, name in enumerate("ab"):
    part = S[k * q:(k + 1) * q]
    (D / f"job-anh-{name}.json").write_text(json.dumps(v2.build(part, f"toon-{ep}-{name}"), ensure_ascii=False, indent=1), encoding="utf-8"); print(name, len(part))
(D / "shots.json").write_text(json.dumps([s[0] for s in S]), encoding="utf-8"); print(len(S), "canh")
