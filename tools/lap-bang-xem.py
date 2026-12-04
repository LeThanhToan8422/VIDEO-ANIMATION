"""Ghép ảnh ứng viên thành bảng xem: python tools/lap-bang-xem.py <thư mục ảnh> <thư mục ra> [số cảnh/bảng=8]"""
import sys, re
from pathlib import Path
from PIL import Image, ImageDraw
src, out = Path(sys.argv[1]), Path(sys.argv[2]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
out.mkdir(parents=True, exist_ok=True)
sc = {}
for f in sorted(src.glob("*.png")):
    m = re.match(r"(.+)-s(\d+)\.png", f.name)
    if m: sc.setdefault(m.group(1), {})[int(m.group(2))] = f
ids = sorted(sc); cw, ch = 400, 225
for b in range(0, len(ids), n):
    part = ids[b:b + n]; rows = (len(part) + 1) // 2
    sh = Image.new("RGB", (2 * (2 * cw + 10) + 10, rows * (ch + 30)), (30, 30, 30)); d = ImageDraw.Draw(sh)
    for i, k in enumerate(part):
        x = 10 + (i % 2) * (2 * cw + 10); y = (i // 2) * (ch + 30)
        d.text((x, y + 6), k, fill=(255, 255, 0))
        for j, s in enumerate(sorted(sc[k])):
            sh.paste(Image.open(sc[k][s]).convert("RGB").resize((cw, ch)), (x + j * cw, y + 22))
    sh.save(out / f"bang{b // n + 1}.png")
print(len(ids), "canh ->", len(list(out.glob("bang*.png"))), "bang")
