"""Bài thử 3D: hành lang tàu ngầm + thuyền trưởng (đối chiếu khung gốc film-submarine t=0.2).
blender -b -P tools/blender/sub_pilot.py -- <ra.png> [w] [h]"""
import math, sys
from pathlib import Path
ROOT = Path("D:/Projects/VIDEOS-2D-ANIMATION"); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy, sbl
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else str(ROOT / "output/rig2/sub3d/pilot.png"); W = int(argv[1]) if len(argv) > 1 else 540; H = int(argv[2]) if len(argv) > 2 else 960
sbl.reset(); sbl.setup_render(W, H, samples=48, exposure=-0.7); sbl.world((0.004, 0.003, 0.003), fog=0.02, fog_color=(1.0, .62, .32))
steel = sbl.mat_pbr("steel", (.10, .085, .075), .75, .5); dark = sbl.mat_pbr("dark", (.05, .042, .036), .6, .6); copper = sbl.mat_pbr("copper", (.55, .28, .13), .35, .9); rust = sbl.mat_pbr("rust", (.30, .13, .07), .7, .5)
brass = sbl.mat_pbr("brass", (.75, .55, .2), .3, 1.0); glass = sbl.mat_pbr("glassw", (.9, .85, .7), .4, 0.0, emit=(.9, .8, .5), emit_k=.4)
L = 26.0; X = 1.35; Hh = 2.85
sbl.box("floor", (2 * X, L, .1), (0, L / 2 - 2, -.05), mat=dark); sbl.box("ceil", (2 * X, L, .1), (0, L / 2 - 2, Hh + .05), mat=steel)
sbl.box("wl", (.1, L, Hh), (-X - .05, L / 2 - 2, Hh / 2), mat=steel); sbl.box("wr", (.1, L, Hh), (X + .05, L / 2 - 2, Hh / 2), mat=steel)
for i in range(11):                                                 # sườn khung + bóng đèn
    y = -1 + i * 2.4; sbl.box(f"rib{i}", (2 * X, .14, .12), (0, y, Hh - .06), mat=dark); sbl.box(f"ribl{i}", (.12, .14, Hh), (-X + .06, y, Hh / 2), mat=dark); sbl.box(f"ribr{i}", (.12, .14, Hh), (X - .06, y, Hh / 2), mat=dark)
    b = sbl.sphere(f"bulb{i}", .07, (0, y + 1.2, Hh - .28), seg=16); b.data.materials.append(sbl.mat_pbr(f"bm{i}", (1, .75, .4), 1, 0, emit=(1, .7, .3), emit_k=60))
    sbl.light("POINT", (0, y + 1.2, Hh - .35), 260 if i < 4 else 110, (1, .62, .28), .12)
for side in (-1, 1):                                                # đường ống dọc, van, đồng hồ
    sbl.cyl(f"pipeA{side}", .075, L, (side * (X - .22), L / 2 - 2, 2.25), (math.pi / 2, 0, 0), copper); sbl.cyl(f"pipeB{side}", .045, L, (side * (X - .17), L / 2 - 2, 1.7), (math.pi / 2, 0, 0), rust)
    sbl.cyl(f"pipeC{side}", .06, L, (side * .55, L / 2 - 2, Hh - .22), (math.pi / 2, 0, 0), steel)
    for j in range(5):
        yv = .2 + j * 3.0; sbl.cyl(f"dial{side}{j}", .1, .04, (side * (X - .03), yv, 1.4 + .15 * (j % 2)), (0, math.pi / 2, 0), brass, 32); sbl.cyl(f"dialf{side}{j}", .075, .045, (side * (X - .04), yv, 1.4 + .15 * (j % 2)), (0, math.pi / 2, 0), glass, 32)
        sbl.cyl(f"valve{side}{j}", .05, .3, (side * (X - .2), yv + 1.4, 1.1), (0, math.pi / 2, 0), rust)
# nhân vật: thuyền trưởng (D = 0.30 m ≈ người thật 5.9 đầu)
ch = sbl.Character("capt", (0.18, 0.5, 0), D=.30, body_color=(.95, .86, .60), face_tex=str(ROOT / "episodes/sub3d/tex/mat-capt-serious.png"))
ch.add_cap().add_detail_front()
pose = dict(arm_l=[(-.08, 0, -.10), (-.19, -.04, .02), (-.20, -.08, .22)])
ch.limbs(pose); hand = ch.anch["arm_l"] + Vector((-.20, -.08, .22))
wr = sbl.cyl("wrench", .016, .20, tuple(hand + Vector((0, 0, .10))), mat=sbl.mat_toon("wm", (.75, .1, .08))); sbl.outline(wr, .008)
wh = sbl.box("wrenchh", (.07, .03, .05), tuple(hand + Vector((0, 0, .22))), mat=sbl.mat_pbr("wh", (.35, .35, .38), .4, .9))
# đèn chính/rim
sbl.light("AREA", (-1.0, -.9, 1.9), 130, (1, .82, .6), .5, (math.radians(70), 0, math.radians(-25))); sbl.light("AREA", (1.0, 2.0, 2.2), 160, (.45, .6, 1.0), 1.0, (math.radians(120), 0, math.radians(160)))
head = ch.head_c; sbl.camera((.05, -1.25, 1.15), (head.x - .02, head.y, 1.08), lens=32, focus=tuple(head), fstop=2.2)
sbl.render(out); print("render xong", out)
