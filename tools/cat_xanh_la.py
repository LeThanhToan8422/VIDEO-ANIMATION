"""Tách nền xanh lá cho nhân vật CŨNG MÀU XANH (Rùa): nền = vùng nối với viền ảnh có màu gần nền. Module: key_sheet(path)->[Image], key_one(path)->Image."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

def _mask(path):
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    edge = np.concatenate([im[0], im[-1], im[:, 0], im[:, -1]]); bg = np.median(edge, axis=0)
    d = np.linalg.norm(im - bg, axis=2)
    near = (d < 45) | ((im[..., 1] - np.maximum(im[..., 0], im[..., 2]) > 130) & (im[..., 0] < 55))
    lab, n = ndi.label(near)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bgm = np.isin(lab, list(border))
    # cả những khoảng hở xanh nằm giữa các hình cũng là nền (nối với viền hoặc đủ lớn)
    fg = ~bgm
    fg = ndi.binary_opening(fg, iterations=2)
    return im, bg, fg

def _cut(im, bg, fg, sl, comp):
    m = ndi.binary_dilation(comp, iterations=1)
    d = np.linalg.norm(im - bg, axis=2)
    a = np.clip((d - 25) / 40, 0, 1) ; a = np.where(m, np.maximum(a, comp.astype(np.float32)), 0)
    a = np.where(ndi.binary_erosion(comp, iterations=2), 1.0, a)
    rgb = im.copy()
    edge = (a < 0.999) & (a > 0)
    spill = np.clip(rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2]), 0, None)
    rgb[..., 1] = np.where(edge, np.maximum(rgb[..., 1] - spill * 0.9, 0), rgb[..., 1])
    out = np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8)[sl]
    ys, xs = np.where(out[..., 3] > 8)
    return Image.fromarray(out[ys.min():ys.max() + 1, xs.min():xs.max() + 1])

def key_sheet(path, min_area=20000):
    im, bg, fg = _mask(path)
    lab, n = ndi.label(ndi.binary_dilation(fg, iterations=6)); items = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        comp = fg & (lab == i)
        if comp.sum() < min_area: continue
        items.append((sl, comp))
    items.sort(key=lambda s: (round((s[0][0].start + s[0][0].stop) / 2 / 300), s[0][1].start))
    return [_cut(im, bg, fg, sl, comp) for sl, comp in items]

def key_one(path):
    im, bg, fg = _mask(path)
    lab, n = ndi.label(ndi.binary_dilation(fg, iterations=6))
    sizes = ndi.sum(fg, lab, range(1, n + 1)); i = int(np.argmax(sizes)) + 1
    comp = fg & (lab == i); sl = ndi.find_objects(lab)[i - 1]
    return _cut(im, bg, fg, sl, comp)
