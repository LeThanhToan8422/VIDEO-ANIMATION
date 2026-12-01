"""WEIRD TOWN: thử rig bằng các tư thế chuyển động (chạy, ngồi, nhảy). Chạy:
  blender -b -P tools/blender/wt_pose.py -- D:/.../output/wt [bob|shadow|grumpy|beep ...]
-> output/wt/pose-<nv>-<tư thế>-<góc>.png  (góc: q34 = 3/4 trước, side = nhìn ngang). Ghép bảng: python tools/blender/wt_pose_sheet.py"""
import math, sys
from pathlib import Path
ROOT = Path(__import__("os").environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
from mathutils import Vector
import wt_chars as W, wt_rig as RG, sbl

D = W.D


def reset_pose(arm):
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="POSE")
    for pb in arm.pose.bones: pb.rotation_mode = "XYZ"; pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
    bpy.ops.object.mode_set(mode="OBJECT")


def set_pose(arm, rot=None, loc=None):
    reset_pose(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="POSE")
    for b, r in (rot or {}).items(): arm.pose.bones[b].rotation_euler = tuple(math.radians(a) for a in r)
    for b, l in (loc or {}).items(): arm.pose.bones[b].location = l
    bpy.ops.object.mode_set(mode="OBJECT"); bpy.context.view_layer.update()


def leg_geometry(arm):
    B = arm.data.bones; hip = B["leg_up_L"].head_local.z; shin = B["leg_low_L"].length; ankle = B["foot_L"].head_local.z
    return hip, shin, ankle


def poses(arm):
    hip, shin, ankle = leg_geometry(arm); drop = hip - (shin + ankle)     # ngồi: hông hạ xuống đúng độ cao đùi nằm ngang
    return {
        "run": dict(rot={"spine": (14, 0, 0), "head": (-8, 0, 0),
                         "leg_up_L": (-55, 0, 0), "leg_low_L": (60, 0, 0), "foot_L": (-10, 0, 0),
                         "leg_up_R": (35, 0, 0), "leg_low_R": (85, 0, 0), "foot_R": (30, 0, 0),
                         "arm_up_L": (40, 0, 0), "arm_low_L": (-70, 0, 0), "arm_up_R": (-50, 0, 0), "arm_low_R": (-70, 0, 0)},
                    loc={"root": (0, .03, 0)}),
        "sit": dict(rot={"spine": (4, 0, 0), "head": (-4, 0, 0),
                         "leg_up_L": (-90, 0, 0), "leg_low_L": (90, 0, 0), "leg_up_R": (-90, 0, 0), "leg_low_R": (90, 0, 0),
                         "arm_up_L": (-20, 0, 0), "arm_low_L": (-55, 0, 0), "arm_up_R": (-20, 0, 0), "arm_low_R": (-55, 0, 0)},
                    loc={"hips": (0, -drop, 0)}),
        "jump": dict(rot={"spine": (-6, 0, 0), "head": (-6, 0, 0),
                          "leg_up_L": (-40, 0, 0), "leg_low_L": (75, 0, 0), "leg_up_R": (-30, 0, 0), "leg_low_R": (65, 0, 0),
                          "arm_up_L": (0, 0, 150), "arm_low_L": (0, 0, 15), "arm_up_R": (0, 0, -150), "arm_low_R": (0, 0, -15)},
                     loc={"root": (0, .20, 0)}),
    }


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out = Path(a[0]); out.mkdir(parents=True, exist_ok=True)
    names = [x for x in a[1:] if x in ("bob", "shadow", "grumpy", "beep")] or ["bob", "shadow", "grumpy", "beep"]
    W.POSE = "turn"; W.ATLAS = True
    for n in names:
        sbl.reset(); W.studio(520, 760); c = W.build(n, (0, 0, 0), 0, "normal"); arm = RG.rig(n, c); W.blob_shadow("blob", (0, 0), D * 1.3, D * .32)
        face = bpy.data.objects[f"{n}_face"]; hip, shin, ankle = leg_geometry(arm)
        P = poses(arm)
        # ghế cho tư thế ngồi
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); st = bpy.context.active_object; st.name = "stool"
        st.scale = (.9 * D, .8 * D, shin + ankle - .02 * D); st.location = (0, .05 * D, (shin + ankle - .02 * D) / 2); st.data.materials.append(sbl.mat_pbr("wood", (.45, .28, .16), rough=.7)); st.hide_render = True
        sbl.camera((0, -3.0, .55), (0, 0, .55), lens=70)
        tiles = []
        for pn, spec in P.items():
            set_pose(arm, spec["rot"], spec["loc"]); st.hide_render = (pn != "sit")
            face["face"] = float({"run": W.EMO_LIST.index("happy"), "sit": W.EMO_LIST.index("sleepy") if n == "beep" else W.EMO_LIST.index("tired"), "jump": W.EMO_LIST.index("surprised")}[pn])
            for tag, yaw in (("q34", -38), ("side", -90)):
                c.root.rotation_euler = (0, 0, math.radians(yaw)); bpy.context.view_layer.update(); fp = out / f"pose-{n}-{pn}-{tag}.png"; sbl.render(fp); tiles.append(fp)
        print("POSED", n)
