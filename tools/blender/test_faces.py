"""Cận mặt 9 nhân vật. Bước 1 (python thường): python test_faces.py plan  -> faces.json. Bước 2: blender -b -P test_faces.py -- <thư mục ra>"""
import json, sys, math
from pathlib import Path
ROOT = Path("D:/Projects/VIDEOS-2D-ANIMATION"); sys.path.insert(0, str(ROOT / "tools/blender"))
CFG = {"capt": ("serious", ("closed", 0), True), "cg": ("angry", ("closed", 0), False), "mar1": ("angry", ("grit", .6), False), "mar2": ("sad", ("closed", 0), False), "mar3": ("shock", ("oo", .6), False),
       "rb": ("happy", ("closed", 0), False), "off": ("worry", ("closed", 0), None), "div1": ("laugh", ("closed", 0), False), "div2": ("scared", ("closed", 0), False)}
if len(sys.argv) > 1 and sys.argv[1] == "plan":
    import faces
    out = {k: str(faces.face(k, e, m, (0, 0), 0, 0, g, size=1024)) for k, (e, m, g) in CFG.items()}
    Path(ROOT / "output/rig2/sub3d/faces.json").write_text(json.dumps(out)); print(out)
else:
    import bpy, sbl, sub3d
    out = Path(sys.argv[sys.argv.index("--") + 1]); out.mkdir(parents=True, exist_ok=True); fp = json.loads((ROOT / "output/rig2/sub3d/faces.json").read_text())
    for k in CFG:
        sbl.reset(); sbl.setup_render(420, 420, samples=40); sbl.world((.30, .29, .29))
        a = sub3d.Actor(k, D=.30, face_tex=fp[k]); a.pose(pos=(0, 0, 0), yaw=float(__import__("os").environ.get("YAW", "0")))
        sbl.light("AREA", (-1.2, -2.0, 2.6), 520, (1, .93, .82), 1.2, (math.radians(60), 0, math.radians(-35))); sbl.light("AREA", (1.5, 1.2, 2.3), 200, (.5, .65, 1), 1.0, (math.radians(110), 0, math.radians(150)))
        hz = a.hz; sbl.camera((0, -1.05, hz + .02), (0, 0, hz + .03), lens=85)
        sbl.render(str(out / f"{k}.png"))
