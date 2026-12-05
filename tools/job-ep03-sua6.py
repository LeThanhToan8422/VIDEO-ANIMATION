"""Job sửa lần 6: s3k, s4a vẫn lỗi ở sua5 (s3k: mắt phải Main trống + Bestie 3 tay; s4a: Crush nhân đôi). Dựa prompt sua4 (bố cục đúng), 3 seed mỗi ảnh (47,48,49) để chọn bản sạch.
Ảnh: episodes/ep03/anh-sua6/<id>-s47|48|49.png (chọn tay rồi copy vào anh/)."""
import json
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "episodes" / "ep03"
j = json.loads((D / "job-anh-sua4.json").read_text(encoding="utf-8"))
j["slug"] = "toon-ep03-sua6"; j["items"] = {k: j["items"][k] for k in ("s3k", "s4a")}
add = {"s3k": (" The cartoon boy's right eye (on the right side of his face) has a clear black pupil dot exactly like his left eye. The woman with double buns points with ONE arm only and her other arm hangs relaxed at her side; her hands never rest on her hip. "
               "The woman with long burgundy hair wears a normal pink ribbon bow, never cat ears."),
       "s4a": (" Exactly three people in the whole picture: the woman with double buns, the cartoon boy, and ONE single woman with long burgundy hair; there is no second burgundy-haired woman and no one in the background. "
               "Both of the boy's eyes have a clear black pupil dot.")}
for k, it in j["items"].items(): it["p"] += add[k]; it["seeds"] = [47, 48, 49]
(D / "job-anh-sua6.json").write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding="utf-8"); print(list(j["items"]))
