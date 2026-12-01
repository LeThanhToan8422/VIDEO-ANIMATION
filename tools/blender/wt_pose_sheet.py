"""Ghép ảnh tư thế thành bảng: python tools/blender/wt_pose_sheet.py -> output/wt/_poses-<nv>.jpg và _poses-all.jpg"""
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent; O = ROOT / "output/wt"
rows = []
for n in ("bob", "shadow", "grumpy", "beep"):
    fs = [O / f"pose-{n}-{p}-{t}.png" for p in ("run", "sit", "jump") for t in ("q34", "side")]
    if not all(f.exists() for f in fs): continue
    ims = [Image.open(f).convert("RGB").crop((20, 30, 500, 740)).resize((312, 461)) for f in fs]
    sh = Image.new("RGB", (312 * len(ims), 461), "white")
    for i, im in enumerate(ims): sh.paste(im, (i * 312, 0))
    sh.save(O / f"_poses-{n}.jpg", quality=88); rows.append(sh)
if rows:
    al = Image.new("RGB", (rows[0].width, rows[0].height * len(rows)), "white")
    for i, r in enumerate(rows): al.paste(r, (0, i * r.height))
    al.save(O / "_poses-all.jpg", quality=88)
