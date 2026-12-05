"""Gộp ảnh: python tools/gop-anh-tap.py ep06 -> episodes/ep06/anh/<id>.png. Ưu tiên thư mục anh-sua<N> lớn nhất > anh-a/anh-b; mỗi thư mục lấy file <id>-s*.png (nếu nhiều seed lấy seed lớn nhất)."""
import json, shutil, sys, re
from pathlib import Path
E = Path(__file__).resolve().parent.parent / "episodes" / sys.argv[1]; (E / "anh").mkdir(exist_ok=True)
ids = json.loads((E / "shots.json").read_text(encoding="utf-8")); n = 0; miss = []
dirs = sorted([d for d in E.glob("anh-sua*") if d.is_dir()], key=lambda d: int(re.sub(r"\D", "", d.name) or 1), reverse=True) + [E / "anh-a", E / "anh-b"]
for i in ids:
    for d in dirs:
        fs = sorted(d.glob(f"{i}-s*.png"))
        if fs: shutil.copy(fs[-1], E / "anh" / f"{i}.png"); n += 1; break
    else: miss.append(i)
from PIL import Image
Image.new("RGB", (1280, 720), (0, 0, 0)).save(E / "anh" / "black.png")
print(n, "anh; thieu:", miss)
