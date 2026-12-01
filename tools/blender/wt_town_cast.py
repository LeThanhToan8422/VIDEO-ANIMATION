"""WEIRD TOWN: bốn nhân vật trong thị trấn, đúng tỉ lệ so với công trình.
Nhân vật dựng ở cỡ gốc (D = 0,4 m, cao ≈ 0,94 m tư thế đứng chuẩn) còn thị trấn dựng cỡ đồ chơi (cửa cao 3 m): nhân vật nhân SCALE (mặc định 2.2) → cao ≈ 2,07 m ≈ 0,69 chiều cao cửa.
  WT_CYC=1 blender -b -P tools/blender/wt_town_cast.py -- D:/.../output/wt/town [police|shop|plaza|all]   (WT_CHAR_SCALE đổi tỉ lệ)"""
import math, os, sys
from pathlib import Path
ROOT = Path(__import__("os").environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
import wt_chars as W
import sbl
import wt_town as T

SCALE = float(os.environ.get("WT_CHAR_SCALE", "2.2"))
PO, SH = ((-38, 25), 58), ((38, 25), -58)      # đồn, tiệm: (vị trí, hướng)


def at(b, lx, ly, face):      # toạ độ cục bộ của công trình → thế giới; face: độ lệch hướng nhìn so với mặt trước công trình
    x, y, _ = T.L2W(b[0], b[1], lx, ly); return (x, y, .1), b[1] + face


CAST = [("bob",) + at(PO, -1.2, -13.0, 12) + ("happy",), ("shadow",) + at(PO, 3.2, -14.0, -22) + ("suspicious",),
        ("grumpy",) + at(SH, 0.8, -11.5, 6) + ("annoyed",), ("beep",) + at(SH, -4.2, -12.5, -20) + ("excited",)]
PLAZA = [("bob", (-3.0, -11.0, .1), 14, "happy"), ("shadow", (3.2, -11.5, .1), -18, "smirk"), ("grumpy", (-.6, -13.4, .1), 4, "annoyed"), ("beep", (.9, -10.3, .1), 10, "excited")]
VIEWS = dict(police=T.VIEWS["police"][:3] + ("cả đồn: Bob + Shadow",), shop=T.VIEWS["shop"][:3] + ("tiệm: Grumpy + Beep",), plaza=((0, -33, 3.0), (0, -6, 3.4), 30, "quảng trường: cả bốn"))


def place(spec):
    for nm, loc, yaw, emo in spec:
        c = W.build(nm, loc, math.radians(yaw), emo); c.root.scale = (SCALE, SCALE, SCALE)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out = Path(a[0]); out.mkdir(parents=True, exist_ok=True); want = [x for x in a[1:] if x in VIEWS or x == "all"] or ["plaza"]
    if "all" in want: want = list(VIEWS)
    W.POSE = "turn"
    sbl.reset(); sc = sbl.setup_render(1280, 720, samples=48); T.lighting(); T.build_town()
    place(CAST); place(PLAZA)
    if W.CYC:
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(os.environ.get("WT_SAMPLES", "48")); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
    for v in want:
        loc, tgt, lens, _ = VIEWS[v]; cam = sbl.camera(loc, tgt, lens=lens, focus=tgt, fstop=float(os.environ.get("WT_FSTOP", "3.0"))); T.pin_cars(v, cam, lens)
        sbl.render(out / f"cast-{v}.png"); print("CAST", v)
