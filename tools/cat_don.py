"""Tách nền xanh lá một ảnh đơn (giữ khối lớn nhất, cắt sát, khử viền xanh). Module + CLI: cat-don.py <anh> <ra.png> [chieu-cao-muon]"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

def key(path, min_frac=0.1, lo=30, hi=90):
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.int16); r, g, b = im[..., 0], im[..., 1], im[..., 2]
    alpha = 1 - np.clip((g - np.maximum(r, b) - lo) / float(hi), 0, 1)
    fg = ndi.binary_opening(alpha > 0.5, iterations=2); lab, n = ndi.label(ndi.binary_dilation(fg, iterations=6))
    sizes = ndi.sum(fg, lab, range(1, n + 1)); keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > min_frac * max(sizes)])
    spill = np.clip(g - np.maximum(r, b), 0, None).astype(np.float32); rgb = im.astype(np.float32)
    rgb[..., 1] = np.where(alpha < 0.999, np.maximum(rgb[..., 1] - spill * 0.9, 0), rgb[..., 1])
    A = np.where(ndi.binary_dilation(keep, iterations=3), (alpha * 255), 0).astype(np.uint8)
    out = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), A]); ys, xs = np.where(A > 8)
    return Image.fromarray(out[ys.min():ys.max() + 1, xs.min():xs.max() + 1])

def fit_height(im, h):
    k = h / im.height; return im.resize((max(1, round(im.width * k)), h), Image.LANCZOS)

if __name__ == "__main__":
    im = key(sys.argv[1])
    if len(sys.argv) > 3: im = fit_height(im, int(sys.argv[3]))
    im.save(sys.argv[2]); print(im.size)
