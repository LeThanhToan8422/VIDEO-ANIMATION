"""Tạo output/tai-chinh/<tập>/expected.json (số khung kỳ vọng từng shot, khoá "pN|shot") từ SHOTS trong tools/blender/<tập>/pN.py + dur.json từng phần.
  python tools/tc/expected-ep.py <tập>        (chạy sau tools/tc/dur.py). Số khung = round((Σ(độ dài câu + 0,4 s)) × 24), đúng công thức setup() của tc_core."""
import ast, json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent.parent; EP = sys.argv[1]; out = {}
for f in sorted((ROOT / "tools/blender" / EP).glob("p[0-9].py")):
    n = f.stem; m = re.search(r"^SHOTS = (\{.*?\})\s*$", f.read_text(encoding="utf-8"), re.S | re.M)
    shots = ast.literal_eval(m[1]); dur = json.loads((ROOT / "output/tai-chinh" / EP / f"doc/{n}/dur.json").read_text())
    for k, ids in shots.items(): out[f"{n}|{k}"] = int(round(sum(dur[i] + .4 for i in ids) * 24))
(ROOT / "output/tai-chinh" / EP / "expected.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(len(out), "shot,", sum(out.values()), "khung,", f"{sum(out.values()) / 24 / 60:.1f} phút")
