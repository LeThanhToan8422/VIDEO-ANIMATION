"""Ghép chu kỳ chạy: python tools/blender/wt_run_sheet.py -> output/wt/_run-<nv>.jpg (2 hàng: 3/4 và ngang, 8 khung), output/wt/run-<nv>-<góc>.gif (lặp), _run-all.jpg"""
from pathlib import Path
import sys
from PIL import Image
KIND = sys.argv[1] if len(sys.argv) > 1 else "run"   # run | walk
ROOT = Path(__file__).resolve().parent.parent.parent; O = ROOT / "output/wt"
rows_all = []
for n in ("bob", "shadow", "grumpy", "beep"):
    rows = []
    for tag in (("front", "q34") if KIND == "idle" else ("side", "q34")):
        NFR = 16 if KIND == "idle" else 8
        fs = [O / KIND / f"{n}-{tag}-{f:02d}.png" for f in range(1, NFR + 1)]
        if not all(f.exists() for f in fs): continue
        ims = [Image.open(f).convert("RGB").crop((20, 30, 500, 740)).resize((240, 355)) for f in fs]
        for j in range(0, NFR, 8):
            r = Image.new("RGB", (240 * 8, 355), "white")
            for i, im in enumerate(ims[j:j + 8]): r.paste(im, (i * 240, 0))
            rows.append(r)
        ims[0].save(O / f"{KIND}-{n}-{tag}.gif", save_all=True, append_images=ims[1:], duration=(83 if KIND != "walk" else 100), loop=0)
    if rows:
        sh = Image.new("RGB", (rows[0].width, 355 * len(rows)), "white")
        for i, r in enumerate(rows): sh.paste(r, (0, i * 355))
        sh.save(O / f"_{KIND}-{n}.jpg", quality=88); rows_all.append(sh)
if rows_all:
    al = Image.new("RGB", (rows_all[0].width, sum(r.height for r in rows_all)), "white"); y = 0
    for r in rows_all: al.paste(r, (0, y)); y += r.height
    al.save(O / f"_{KIND}-all.jpg", quality=86)
