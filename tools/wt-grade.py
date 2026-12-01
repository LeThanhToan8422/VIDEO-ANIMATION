"""Hậu kỳ ảnh thị trấn: tông ấm + bão hoà + tương phản mềm + tối góc + hạt nhiễu phim.
  python tools/wt-grade.py output/wt/town/town-aerial.png [...]   → <tên>-grade.png"""
import sys
import numpy as np
from PIL import Image, ImageFilter
for fn in sys.argv[1:]:
    im = Image.open(fn).convert("RGB"); a = np.asarray(im).astype(np.float32) / 255; h, w, _ = a.shape
    g = a.mean(axis=2, keepdims=True); a = g + (a - g) * 1.22                                   # bão hoà
    a = a * np.array([1.05, 1.0, .93], dtype=np.float32)                                          # ấm
    a = np.clip(a, 0, 1); a = a + .28 * (a * a * (3 - 2 * a) - a)                                 # đường cong S nhẹ
    yy, xx = np.mgrid[0:h, 0:w]; r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2); a = a * (1 - .22 * np.clip(r - .55, 0, 1) ** 1.5)[..., None]   # tối góc
    rng = np.random.default_rng(3); a = a + rng.normal(0, .012, (h, w))[..., None]
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")); out.save(fn.replace(".png", "-grade.png")); print(fn)
