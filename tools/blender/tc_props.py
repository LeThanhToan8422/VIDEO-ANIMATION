"""TÀI CHÍNH: đạo cụ minh hoạ dùng lại (cân, két, đám đông, biểu đồ...)."""
import math
import bpy
from mathutils import Vector
import sbl, tc_chars as T, tc_env as E
import tc_core as _c
from tc_core import FPS, fr

def balance(x, y, z, arm=1.4, angles=((0, 0.0),), col=(.55, .38, .26)):
    """Cân hai đĩa: trả {'L': empty đĩa trái, 'R': empty đĩa phải}. angles: [(giây, góc rad dương = phải xuống)]; con lắc nghiêng quanh trục Y."""
    E.cylx("bal_base", .7, .16, (x, y, .08), col, ol=.02); E.blk("bal_post", (.18, .18, z), (x, y, z / 2), col, ol=.02)
    beam = E.blk("bal_beam", (arm * 2, .16, .16), (x, y, z), (.9, .75, .3), ol=.02); beam.rotation_mode = "XYZ"
    E.ball("bal_pivot", .17, (x, y - .02, z), (.9, .75, .3), ol=.015)
    pans = {}
    for k, s in (("L", -1), ("R", 1)):
        e = bpy.data.objects.new("pan" + k, None); bpy.context.collection.objects.link(e)
        d = E.cylx("pan", .95, .08, (0, 0, 0), (.85, .88, .92), ol=.02); st = E.blk("str", (.04, .04, 1.25), (0, 0, .62), (.3, .3, .3))
        for o in (d, st): o.parent = e
        pans[k] = e
    for t, a in angles:
        beam.rotation_euler = (0, a, 0); beam.keyframe_insert("rotation_euler", frame=fr(t))
        for k, sd in (("L", -1), ("R", 1)):
            pans[k].location = (x + sd * arm * math.cos(a), y - .05, z - sd * arm * math.sin(a) - 1.25); pans[k].keyframe_insert("location", frame=fr(t))
    return pans

def crowd(names, xs, y=0.0, z=0.0, t0=0.0):
    out = []
    for n, x in zip(names, xs): out.append(A.Actor(n, (x, y), emos=("smile", "worry", "wonder", "joy")))
    return out
import tc_actor as A
