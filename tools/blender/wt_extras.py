"""WEIRD TOWN: NGƯỜI DÂN phông xa (extras) — thân đơn giản, đi dọc đường; KHÔNG phải nhân vật có thoại (EP01 chỉ coi là phông xa nhỏ).
  import wt_extras as X; X.walker("x1", [(x0, y0), (x1, y1), ...], speed=1.4, f0=1, f1=240, fps=24, color=(r,g,b))
Mỗi người = đầu cầu trắng + thân hình nón màu + hai chân/tay (đen, xoay khi đi). Cỡ ≈ 2 m như nhân vật chính sau khi nhân x2,2 (chỉnh bằng SCALE)."""
import math, os, random, sys
from pathlib import Path
ROOT = Path(os.environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
import wt_town as T

SCALE = 1.0


def extra(name, color=(200, 80, 60), skin=(244, 240, 236), s=1.0):
    """Dựng một người dân; trả (gốc G, [chân_trái, chân_phải, tay_trái, tay_phải]) — các trục (G) xoay quanh X."""
    root = T.G(name, (0, 0, 0)); root.e.scale = (SCALE * s,) * 3; blk = T.mat("ex_blk", pal=(30, 30, 38)); cm = T.mat("ex_" + str(color), pal=color); sk = T.mat("ex_skin", pal=skin)
    T.ball(root, .30, (0, 0, 1.78), sk, seg=14); T.cyl(root, .30, .5, (0, 0, 1.18), cm, v=14, r2=.2)
    limbs = []
    for nm, x, z, ln in (("legL", -.12, .85, .85), ("legR", .12, .85, .85), ("armL", -.36, 1.45, .6), ("armR", .36, 1.45, .6)):
        piv = root.sub(f"{name}_{nm}", (x, 0, z)); T.cyl(piv, .055, ln, (0, 0, -ln / 2), blk, v=8); limbs.append(piv)
    return root, limbs


def walker(name, path, speed=1.4, f0=1, f1=240, fps=24, color=(200, 80, 60), loop=True, s=1.0, phase=0.0):
    """Người đi dọc đường gấp khúc `path` (list (x, y)) với tốc độ m/s, khoá vị trí/hướng/chân tay từng 6 khung, lặp lại đường nếu loop."""
    root, (lL, lR, aL, aR) = extra(name, color, s=s)
    pts = [(float(x), float(y)) for x, y in path]; seg = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]; total = sum(seg)
    def at(d):
        if loop: d %= total * 2
        if d > total: d = 2 * total - d                      # đi tới rồi quay lại
        for i, ln in enumerate(seg):
            if d <= ln: t = d / max(ln, 1e-6); x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t; y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t; return x, y, math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0])
            d -= ln
        return pts[-1][0], pts[-1][1], 0.0
    for f in range(f0, f1 + 1, 6):
        d = (f - f0) / fps * speed + phase; x, y, hd = at(d)
        if loop and (d % (total * 2)) > total: hd += math.pi
        root.e.location = (x, y, .1); root.e.rotation_euler = (0, 0, hd - math.pi / 2); root.e.keyframe_insert("location", frame=f); root.e.keyframe_insert("rotation_euler", frame=f)
        sw = math.sin(d * 5.0) * .55
        for piv, k in ((lL, sw), (lR, -sw), (aL, -sw * .8), (aR, sw * .8)): piv.e.rotation_euler = (k, 0, 0); piv.e.keyframe_insert("rotation_euler", frame=f)
    return root
