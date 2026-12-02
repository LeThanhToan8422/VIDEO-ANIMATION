"""Ghép lớp nhân vật (RGBA, có bóng) lên ảnh nền tĩnh: từng khung f####.png.
  python tools/wt-ep01-compose.py <nen.png> <thư mục lớp nhân vật> <thư mục ra>"""
import sys
from pathlib import Path
from PIL import Image
plate = Image.open(sys.argv[1]).convert("RGBA"); src = Path(sys.argv[2]); out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
for f in sorted(src.glob("f*.png")):
    Image.alpha_composite(plate, Image.open(f).convert("RGBA")).convert("RGB").save(out / f.name)
    print(f.name, flush=True)
