"""So sánh mẫu vs bản dựng: python tools/blender/wt_compare.py <nv> -> output/wt/_cmp-<nv>.jpg (trái: crop mẫu nhân vật lớn; phải: render mặt trước + 3/4)."""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
BOX = dict(bob=(0, 160, 380, 960), shadow=(0, 200, 380, 980), grumpy=(0, 200, 380, 980), beep=(0, 230, 400, 980))
n = sys.argv[1]; H = 800
r = Image.open(ROOT / f"episodes/weird-town/ref/{n}-sheet.png").convert("RGB").crop(BOX[n]); r = r.resize((int(r.width * H / r.height), H))
a = Image.open(ROOT / f"output/wt/{n}-front.png").convert("RGB"); b = Image.open(ROOT / f"output/wt/{n}-q34.png").convert("RGB")
a = a.resize((int(a.width * H / a.height), H)); b = b.resize((int(b.width * H / b.height), H))
s = Image.new("RGB", (r.width + a.width + b.width, H), "white"); s.paste(r, (0, 0)); s.paste(a, (r.width, 0)); s.paste(b, (r.width + a.width, 0)); s.save(ROOT / f"output/wt/_cmp-{n}.jpg", quality=90)
