"""Ghép bảng xem thư viện: python tools/wt-lib-sheet.py  → output/wt/lib/_<nv>-cu-chi.jpg, _<nv>-bieu-cam.jpg, _<nv>-nen.jpg"""
from pathlib import Path
from PIL import Image, ImageDraw
import sys
R = Path(sys.argv[1] if len(sys.argv) > 1 else "D:/Projects/VIDEOS-2D-ANIMATION/output/wt/lib")
for d in sorted(R.glob("*")):
    if not d.is_dir(): continue
    def sheet(prefix, out, cols_per_row, per=3):
        names = sorted({f.name.rsplit("-", 1)[0] if prefix in ("g", "b") else f.stem for f in d.glob(prefix + "-*.png")})
        if not names: return
        items = []
        for n in names:
            ims = sorted(d.glob(n + "-*.png")) if prefix in ("g", "b") else [d / (n + ".png")]
            items.append((n.split("-", 1)[1], ims))
        tw, th = 190, 280; w = cols_per_row * tw; rows = -(-len(items) // (cols_per_row // (per if prefix != "e" else 1)))
        per_row = cols_per_row // (per if prefix == "g" else (2 if prefix == "b" else 1)); rows = -(-len(items) // per_row)
        sh = Image.new("RGB", (w, rows * (th + 18)), "white"); dr = ImageDraw.Draw(sh)
        for i, (nm, ims) in enumerate(items):
            r, c = divmod(i, per_row); x0 = c * (cols_per_row // per_row) * tw
            for j, p in enumerate(ims): sh.paste(Image.open(p).convert("RGB").resize((tw, th)), (x0 + j * tw, r * (th + 18) + 18))
            dr.text((x0 + 4, r * (th + 18) + 3), nm, fill=(200, 0, 0))
        sh.save(R / f"_{d.name}-{out}.jpg", quality=86); print(d.name, out, len(items))
    sheet("g", "cu-chi", 9, 3); sheet("e", "bieu-cam", 8, 1); sheet("b", "nen", 8, 2)
