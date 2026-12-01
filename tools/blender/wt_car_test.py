"""Kiểm xe 3D từ 4 góc: blender -b -P tools/blender/wt_car_test.py -- D:/.../output/wt/town"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import bpy, sbl, wt_town as T
out = Path(sys.argv[sys.argv.index("--") + 1]); sbl.reset(); sc = sbl.setup_render(640, 360, samples=32); T.lighting()
T.box(None, (60, 60, .2), (0, 0, -.1), T.mat("asphalt")); c = T.car(0, 0, 0, "car", police=True)
sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True
for i, ang in enumerate((20, 110, 200, 290)):
    a = math.radians(ang); sbl.camera((math.cos(a) * 9, math.sin(a) * 9, 3.0), (0, 0, 1.0), lens=35); sbl.render(out / f"car-{i}.png")
