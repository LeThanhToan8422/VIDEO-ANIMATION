"""Mỗi nhân vật một ảnh cận (đầu→hông + chân) để so với crop gốc. blender -b -P tools/blender/test_chars.py -- <thư mục ra>"""
import math, sys
from pathlib import Path
ROOT = Path("D:/Projects/VIDEOS-2D-ANIMATION"); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy, sbl, sub3d
out = Path(sys.argv[sys.argv.index("--") + 1]); out.mkdir(parents=True, exist_ok=True)
only = sys.argv[sys.argv.index("--") + 2:] 
DARK = 'dark' in only; only = [x for x in only if x != 'dark']
keys = only or ["capt", "cg", "mar1", "mar2", "mar3", "rb", "off", "div1", "div2"]
for k in keys:
    sbl.reset(); sbl.setup_render(480, 720, samples=48); sbl.world((.10, .09, .09)) if DARK else sbl.world((.34, .33, .32))
    a = sub3d.Actor(k, D=.30, face_tex=str(ROOT / f"episodes/sub3d/tex/lineup-{k}.png")); a.pose(pos=(0, 0, 0), yaw=0)
    sbl.light("AREA", (-1.4, -2.0, 1.9), 900 if DARK else 420, (1, .93, .82), 1.2, (math.radians(70), 0, math.radians(-35))); sbl.light("AREA", (1.5, 1.2, 1.7), 260, (.5, .65, 1), 1.0, (math.radians(110), 0, math.radians(150)))
    hz = a.hz; sbl.camera((0, -1.45, hz - .12), (0, 0, hz - .30), lens=50)
    sbl.render(str(out / f"{k}.png"))
