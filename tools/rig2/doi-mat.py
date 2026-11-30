"""Ghép CHỈ vùng mặt từ ảnh biểu cảm FLUX lên thân gốc (thân đứng yên tuyệt đối, chỉ mặt đổi) -> episodes/rig-coffin-mat/final/<cảm xúc>-<dong|mo>.png
cùng kích thước với episodes/rig-coffin/than.png.   python tools/rig2/doi-mat.py [hạt=1] [tên=hạt ...]   vd: doi-mat.py 1 gian=2 so=2"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
ROOT = Path(__file__).resolve().parent.parent.parent
D = ROOT / "episodes/rig-coffin-mat"; BASE = ROOT / "episodes/rig-coffin/coffin-than-s1.png"

def key_full(path, lo=30, hi=90):
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.int16); r, g, b = im[..., 0], im[..., 1], im[..., 2]
    alpha = 1 - np.clip((g - np.maximum(r, b) - lo) / float(hi), 0, 1)
    fg = ndi.binary_opening(alpha > 0.5, iterations=2); lab, n = ndi.label(ndi.binary_dilation(fg, iterations=6))
    sizes = ndi.sum(fg, lab, range(1, n + 1)); keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 0.1 * max(sizes)])
    spill = np.clip(g - np.maximum(r, b), 0, None).astype(np.float32); rgb = im.astype(np.float32)
    rgb[..., 1] = np.where(alpha < 0.999, np.maximum(rgb[..., 1] - spill * 0.9, 0), rgb[..., 1])
    A = np.where(ndi.binary_dilation(keep, iterations=3), (alpha * 255), 0).astype(np.uint8)
    return np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), A])

def face_mask(base_rgb, emo_rgb, head_frac=0.52):
    h = base_rgb.shape[0]
    diff = np.abs(base_rgb.astype(np.int16) - emo_rgb.astype(np.int16)).sum(2)
    m = diff > 60; m[int(h * head_frac):] = False
    m = ndi.binary_closing(m, iterations=6); m = ndi.binary_fill_holes(m)
    m = ndi.binary_opening(m, iterations=2)
    lab, n = ndi.label(m)
    if n == 0: return np.zeros(m.shape, np.float32)
    sizes = ndi.sum(m, lab, range(1, n + 1)); m = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 0.15 * max(sizes)])
    m = ndi.binary_dilation(m, iterations=7)
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255

if __name__ == "__main__":
    args = sys.argv[1:]; default = int(args[0]) if args and args[0].isdigit() else 1
    pick = {a.split("=")[0]: int(a.split("=")[1]) for a in args if "=" in a}
    base_raw = np.asarray(Image.open(BASE).convert("RGB")); base_key = key_full(BASE)
    ys, xs = np.where(base_key[..., 3] > 8); box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    out = D / "final"; out.mkdir(exist_ok=True)
    for f in sorted(D.glob("mat-*-s1.png")):
        name = f.name[4:-7]; emo = name.rsplit("-", 1)[0]; seed = pick.get(emo, default)
        src = D / f"mat-{name}-s{seed}.png"
        if not src.exists(): continue
        e = np.asarray(Image.open(src).convert("RGB")); m = face_mask(base_raw, e)[..., None]
        comp = (base_raw * (1 - m) + e * m).astype(np.uint8)
        Image.fromarray(comp).save(D / "_tmp.png"); k = key_full(D / "_tmp.png")
        k[..., 3] = np.minimum(k[..., 3], base_key[..., 3]) if False else k[..., 3]
        Image.fromarray(k).crop(box).save(out / f"{name}.png"); print(name, "hạt", seed, "mặt", int((m > .5).sum()), "px")
    (D / "_tmp.png").unlink(missing_ok=True)
    names = sorted(p.stem for p in out.glob("*.png"))
    if names:
        sh = Image.new("RGB", (200 * 8, 330 * 2), (60, 66, 80))
        for i, n in enumerate(names):
            im = Image.open(out / f"{n}.png"); im = im.resize((200, int(im.height * 200 / im.width)), Image.LANCZOS)
            bgc = Image.new("RGBA", im.size, (60, 66, 80, 255)); bgc.alpha_composite(im); sh.paste(bgc.convert("RGB").crop((0, 0, 200, 330)), ((i % 8) * 200, (i // 8) * 330))
        sh.save(ROOT / "output/rig2/mat-sheet.png"); print("bảng:", "output/rig2/mat-sheet.png")
