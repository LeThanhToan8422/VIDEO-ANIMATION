"""Ghép ảnh thử thành bảng xem nhanh: python tools/tc/sheet.py p3  → output/tai-chinh/<tập>/stills/sheet-p3.png (mỗi hàng 1 shot, 4 mốc)."""
import os, sys, re
from pathlib import Path
from PIL import Image, ImageDraw
R = Path(__file__).resolve().parent.parent.parent / "output/tai-chinh" / os.environ.get("TC_EP", "ep01") / f"stills{os.environ.get('TC_TAG', '')}"; part = sys.argv[1]; tag = sys.argv[2] if len(sys.argv) > 2 else None
d = R / f"tc_{part}.py"; shots = {}
for p in sorted(d.glob("still-*.png")):
    sh = p.name.split("-")[1]; shots.setdefault(sh, []).append(p)
if tag: shots = {k: v for k, v in shots.items() if k == tag}
W, H = 270, 480; rows = []
for sh, ps in sorted(shots.items()):
    row = Image.new("RGB", (W * len(ps), H + 18), (30, 30, 30)); dr = ImageDraw.Draw(row)
    for i, p in enumerate(ps): row.paste(Image.open(p).resize((W, H)), (W * i, 18)); dr.text((W * i + 4, 3), f"{part}-{sh} {p.stem.split('-')[-1]}s", fill=(255, 255, 0))
    rows.append(row)
# xếp 2 shot cạnh nhau cho vừa màn hình xem
out = []
for i in range(0, len(rows), 2):
    pair = rows[i:i + 2]; img = Image.new("RGB", (max(r.width for r in pair) * len(pair) + 10 * (len(pair) - 1), pair[0].height), (0, 0, 0)); x = 0
    for r in pair: img.paste(r, (x, 0)); x += r.width + 10
    out.append(img)
for k, im in enumerate(out): im.save(R / f"sheet-{part}-{k + 1}.png")
print(len(rows), "shots", len(out), "sheets")
