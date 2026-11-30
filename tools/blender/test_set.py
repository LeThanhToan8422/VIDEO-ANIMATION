"""Chụp thử phông: blender -b -P test_set.py -- <tên phông> <ra.png> [cam_y cam_z tgt_y tgt_z lens]"""
import sys, math
from pathlib import Path
ROOT = Path("D:/Projects/VIDEOS-2D-ANIMATION"); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy, sbl, sub3d_sets
a = sys.argv[sys.argv.index("--") + 1:]; name, out = a[0], a[1]; v = [float(x) for x in a[2:]] if len(a) > 2 else [-6, 1.35, 8, 1.3, 35]
sbl.reset(); sbl.setup_render(540, 960, samples=24, exposure=-0.7); sub3d_sets.BUILD[name]()
sbl.light("AREA", (-1.0, v[0] + 2.5, 2.2), 600, (1, .9, .78), 1.5, (math.radians(80), 0, math.radians(-20)))
sbl.camera((0, v[0], v[1]), (0, v[2], v[3]), lens=v[4], focus=(0, v[0] + 3, v[1]), fstop=4.0); sbl.render(out)
