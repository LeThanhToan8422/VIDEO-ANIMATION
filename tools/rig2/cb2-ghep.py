"""Ghép cao bồi: thân không nón (xoá mỏm tay bằng code) + nón riêng phóng to, nón nghiêng/lắc được.  python tools/rig2/cb2-ghep.py"""
import sys, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools")); from cat_don import key
T = ROOT / "episodes/cb2/tach"; OUT = ROOT / "episodes/cb2"
def clean_body(path, box=None, return_box=False):
    im = key(path); a = np.asarray(im).copy(); h, w = a.shape[:2]
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    skin = (r > 205) & (g > 150) & (b > 105) & (r - b > 40) & (r - g > 15)
    yy, xx = np.mgrid[0:h, 0:w]; side = (yy > h * .64) & ((xx < w * .22) | (xx > w * .78))
    kill = ndi.binary_dilation(skin & side, iterations=9) & ((xx < w * .22) | (xx > w * .78)) & (yy > h * .62)
    kill = ndi.binary_opening(kill, iterations=1) | ((yy > h * .64) & ((xx < w * .185) | (xx > w * .815)))   # xoá hẳn mọi nét còn sót ngoài thân vest
    a[..., 3] = np.where(kill, 0, a[..., 3]); out = Image.fromarray(a)
    m = np.asarray(out.split()[3]); lab, n = ndi.label(m > 10)
    if n > 1: sizes = ndi.sum(m > 10, lab, range(1, n + 1)); keep = lab == (1 + int(np.argmax(sizes))); a[..., 3] = np.where(keep, a[..., 3], 0); out = Image.fromarray(a)
    bx = box or out.getbbox(); out = out.crop(bx)
    return (out, bx) if return_box else out
def head_box(body):
    a = np.asarray(body.split()[3]) > 10; h, w = a.shape; rows = a[: int(h * .6)].sum(1); y = int(np.argmax(rows)); xs = np.where(a[y])[0]; return xs.min(), xs.max(), y
def compose(body, hat, scale=1.45, rot=0.0, dx=0.0, dy=0.0, brim_y=0.26):
    bx0, bx1, hy = head_box(body); hw = bx1 - bx0; k = hw * scale / hat.width; h2 = hat.resize((int(hat.width * k), int(hat.height * k)), Image.LANCZOS)
    if rot: h2 = h2.rotate(-rot, expand=True, resample=Image.BICUBIC, center=(h2.width / 2, h2.height * .8))
    W = max(body.width, h2.width) + 40; pad = h2.height; H = body.height + pad
    can = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ox = (W - body.width) // 2; can.alpha_composite(body, (ox, pad))
    cx = ox + (bx0 + bx1) / 2 + dx; by = pad + body.height * brim_y + dy      # đáy vành nón nằm ở trán
    can.alpha_composite(h2, (int(cx - h2.width / 2), int(by - h2.height * .68)))
    return can.crop(can.getbbox())
if __name__ == "__main__":
    body = clean_body(T / "cbh-body-s2.png"); hat = key(T / "cbh-non-s2.png"); body.save(OUT / "than-khong-non.png"); hat.save(OUT / "non.png")
    tiles = [compose(body, hat, s) for s in (1.0, 1.3, 1.5)]
    H = 520; ims = [t.resize((round(t.width * H / t.height), H)) for t in tiles]; sh = Image.new("RGB", (sum(i.width for i in ims), H), (70, 76, 90)); x = 0
    for i in ims: bg = Image.new("RGBA", i.size, (70, 76, 90, 255)); bg.alpha_composite(i); sh.paste(bg.convert("RGB"), (x, 0)); x += i.width
    sh.save(ROOT / "output/rig2/cb-ghep.png"); print("ok", body.size, hat.size)
