"""Bảng 9 nhân vật 3D. blender -b -P tools/blender/test_lineup.py -- <ra.png>"""
import math, sys
from pathlib import Path
ROOT = Path("D:/Projects/VIDEOS-2D-ANIMATION"); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy, sbl, sub3d
argv = sys.argv[sys.argv.index("--") + 1:]; out = argv[0]
sbl.reset(); sbl.setup_render(1800, 700, samples=32, exposure=0.0); sbl.world((.03, .03, .04))
floor = sbl.box("floor", (30, 10, .1), (0, 2, -.05), mat=sbl.mat_pbr("fl", (.08, .08, .09), .8))
keys = ["capt", "cg", "mar1", "mar2", "mar3", "rb", "off", "div1", "div2"]
for i, k in enumerate(keys):
    a = sub3d.Actor(k, D=.30, face_tex=str(ROOT / f"episodes/sub3d/tex/lineup-{k}.png")); a.pose(pos=((i - 4) * .55, 0, 0), yaw=math.radians(-12 if i % 2 else 12))
sbl.light("AREA", (-2, -3, 3), 900, (1, .95, .85), 2.0, (math.radians(60), 0, math.radians(-30))); sbl.light("AREA", (3, 2, 2.5), 250, (.5, .65, 1), 2.0, (math.radians(120), 0, math.radians(150)))
sbl.camera((0, -6.0, 1.05), (0, 0, 1.0), lens=50); sbl.render(out)
