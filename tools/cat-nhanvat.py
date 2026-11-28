"""Tách nhân vật khỏi bảng biểu cảm nền xanh lá: python tools/cat-nhanvat.py <anh-bang> <thu-muc-ra> <ten-nhan-vat>
Ra: <thu-muc-ra>/<ten>-1.png ... (RGBA, đã cắt sát, khử viền xanh), sắp xếp trái→phải, trên→dưới."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from pathlib import Path
src, out, name = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
out.mkdir(parents=True, exist_ok=True)
im = np.asarray(Image.open(src).convert("RGB")).astype(np.int16)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
green = np.clip((g - np.maximum(r, b) - 30) / 90.0, 0, 1)        # 0 = nhân vật, 1 = nền xanh thuần
alpha = 1 - green
fg = alpha > 0.5
fg = ndi.binary_opening(fg, iterations=2)
lab, n = ndi.label(ndi.binary_dilation(fg, iterations=6))
objs = ndi.find_objects(lab)
items = []
for i, sl in enumerate(objs, 1):
    if (lab[sl] == i).sum() < 20000: continue            # bỏ vật nhỏ / nhiễu
    items.append(sl)
# sắp xếp theo hàng (trên→dưới) rồi trái→phải
items.sort(key=lambda s: (round((s[0].start + s[0].stop) / 2 / 300), s[1].start))
rgb = im.copy().astype(np.float32)
# khử viền xanh: kéo kênh g xuống bằng max(r,b) ở pixel nửa trong suốt
spill = np.clip(g - np.maximum(r, b), 0, None).astype(np.float32)
rgb[..., 1] = np.where(alpha < 0.999, np.maximum(rgb[..., 1] - spill * 0.9, 0), rgb[..., 1])
A = (alpha * 255).astype(np.uint8)
res = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), A])
for k, sl in enumerate(items, 1):
    m = ndi.binary_dilation(lab[sl] > 0, iterations=3)          # chỉ lấy vùng của thành phần này
    crop = res[sl].copy(); crop[..., 3] = np.where(m, crop[..., 3], 0)
    ys, xs = np.where(crop[..., 3] > 8)
    crop = crop[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    Image.fromarray(crop).save(out / f"{name}-{k}.png"); print(f"{name}-{k}.png", crop.shape[1], "x", crop.shape[0])
print(len(items), "nhân vật")
