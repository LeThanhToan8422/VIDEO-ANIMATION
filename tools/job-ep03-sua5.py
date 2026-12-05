"""Job sửa lần 5 (seed 46): s3k (nơ Crush bị vẽ thành tai mèo), s4a (mắt phải Main không đồng tử). Dựa trên prompt sua4."""
import json
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "episodes" / "ep03"
j = json.loads((D / "job-anh-sua4.json").read_text(encoding="utf-8"))
j["slug"] = "toon-ep03-sua5"; j["items"] = {k: j["items"][k] for k in ("s3k", "s4a")}
add = {"s3k": " The woman with long burgundy hair wears a normal soft pink RIBBON BOW with two rounded loops on her hair, never cat ears, never pointed ears; her shoes are the pink-and-white sneakers from her reference.",
       "s4a": " The boy's two eyes are both white ovals and the RIGHT eye (on the right side of his face) has a clearly visible black pupil exactly like the left eye; no blank eye."}
for k, it in j["items"].items(): it["p"] += add[k]; it["seeds"] = [46]
(D / "job-anh-sua5.json").write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding="utf-8"); print(list(j["items"]))
