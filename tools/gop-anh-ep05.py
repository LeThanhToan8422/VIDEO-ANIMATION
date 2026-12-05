"""Gộp ảnh tập 5 vào episodes/ep05/anh/<id>.png: ưu tiên bản sửa mới nhất (sua3 > sua2 > sua > a/b)."""
import shutil
from pathlib import Path
E = Path(__file__).resolve().parent.parent / "episodes" / "ep05"; (E / "anh").mkdir(exist_ok=True)
import json
ids = [s["id"] for s in json.loads((E / "shots.json").read_text(encoding="utf-8"))]
n = 0; miss = []
for i in ids:
    for d, sd in (("anh-sua4", 35), ("anh-sua3", 34), ("anh-sua2", 33), ("anh-sua", 32), ("anh-a", 31), ("anh-b", 31)):
        f = E / d / f"{i}-s{sd}.png"
        if f.exists(): shutil.copy(f, E / "anh" / f"{i}.png"); n += 1; break
    else: miss.append(i)
if "s101" in miss and (E/"anh"/"s102.png").exists(): shutil.copy(E/"anh"/"s102.png", E/"anh"/"s101.png"); miss.remove("s101"); print("s101 dung lai anh s102 (ban ve rieng bi sai nhan vat)")
print(n, "anh; thieu:", miss)
