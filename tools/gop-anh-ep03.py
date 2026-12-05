"""Gộp ảnh tập 3 vào episodes/ep03/anh/<id>.png: ưu tiên sua5(46) > sua4(45) > sua3(44) > sua2(43) > sua(42) > a/b(41)."""
import json, shutil
from pathlib import Path
E = Path(__file__).resolve().parent.parent / "episodes" / "ep03"; (E / "anh").mkdir(exist_ok=True)
ids = json.loads((E / "shots.json").read_text(encoding="utf-8")); n = 0; miss = []
for i in ids:
    for d, sd in (("anh-sua5", 46), ("anh-sua4", 45), ("anh-sua3", 44), ("anh-sua2", 43), ("anh-sua", 42), ("anh-a", 41), ("anh-b", 41)):
        f = E / d / f"{i}-s{sd}.png"
        if f.exists(): shutil.copy(f, E / "anh" / f"{i}.png"); n += 1; break
    else: miss.append(i)
from PIL import Image
Image.new("RGB", (1280, 720), (0, 0, 0)).save(E / "anh" / "black.png")
print(n, "anh; thieu:", miss)
