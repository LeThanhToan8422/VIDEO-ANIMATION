"""Job sửa ảnh: python tools/job-sua-tap.py ep04 <N> id1,id2,... [seed1,seed2,seed3] [--them "câu thêm cho cả mẻ"] [--mo id=câu thay mô tả,...]
Ra episodes/<ep>/job-anh-sua<N>.json (slug toon-<ep>-sua<N>). Ảnh về thư mục anh-sua<N>/<id>-s<seed>.png; gop-anh-tap.py ưu tiên thư mục sua lớn nhất."""
import importlib.util, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; ep, N, ids = sys.argv[1], sys.argv[2], sys.argv[3].split(","); D = ROOT / "episodes" / ep
seeds = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 and not sys.argv[4].startswith("--") else [42]
def load(name, p):
    s = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
v2 = load("v2", ROOT / "tools" / "job-ep03-anh-v2.py"); sd = load("sd", D / "shots_def.py")
them = sys.argv[sys.argv.index("--them") + 1] if "--them" in sys.argv else ""
mo = dict(x.split("=", 1) for x in sys.argv[sys.argv.index("--mo") + 1].split("||")) if "--mo" in sys.argv else {}
S = {s[0]: s for s in sd.SHOTS}; items = [(i, S[i][1], mo.get(i, S[i][2])) for i in ids]
job = v2.build(items, f"toon-{ep}-sua{N}")
for i in ids: job["items"][i]["p"] += " " + them; job["items"][i]["seeds"] = seeds
(D / f"job-anh-sua{N}.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8"); print(len(ids), "anh x", len(seeds), "seed")
