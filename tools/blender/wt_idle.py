"""WEIRD TOWN: chu kỳ ĐỨNG NÓI CHUYỆN (idle) 16 khung lặp, cho 4 nhân vật, nhìn trước + 3/4. Dùng lại khung wt_run.py.
Gồm: thở (thân), gật đầu theo nhịp nói, đầu quay nhẹ, tay phải ra hiệu, tay trái thả lỏng, dồn trọng tâm sang hai bên, đổi biểu cảm bằng núm face.
  blender -b -P tools/blender/wt_idle.py -- D:/.../output/wt [bob|shadow|grumpy|beep ...]
-> output/wt/idle/<nv>-<front|q34>-<01..16>.png, output/wt/<nv>_idle.blend. Ghép bảng + GIF: python tools/blender/wt_run_sheet.py idle"""
import math, sys
from pathlib import Path
ROOT = Path(__import__("os").environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
import wt_chars as W, wt_rig as RG, wt_run as R, sbl

D = W.D
NF = 16
FACES = {"bob": ("serious", "happy"), "shadow": ("smirk", "suspicious"), "grumpy": ("annoyed", "angry"), "beep": ("happy", "excited")}


def idle_pose(k, hip_drop=0.0):
    ph = 2 * math.pi * k / NF; s1, c1 = math.sin(ph), math.cos(ph); s2 = math.sin(2 * ph); s4 = math.sin(4 * ph + .5)
    rot = {"spine": (2 + 1.2 * s1, 0, -2 * s1), "head": (-2 + 2.5 * s4, 5 * s1, 2 * c1),
           "arm_up_R": (-38 - 18 * math.sin(2 * ph + .3), 0, -12 - 6 * s2), "arm_low_R": (-72 - 22 * math.sin(2 * ph + 1.0), 0, 0),
           "arm_up_L": (6 + 3 * math.sin(ph + .7), 0, 6), "arm_low_L": (-12 - 5 * s1, 0, 0),
           "leg_up_L": (2 * s1, 0, 0), "leg_up_R": (-2 * s1, 0, 0), "leg_low_L": (2 + 1.5 * s1, 0, 0), "leg_low_R": (2 - 1.5 * s1, 0, 0)}
    loc = {"root": (.010 * s1, .002 * s2, 0)}
    return rot, loc


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out = Path(a[0]); (out / "idle").mkdir(parents=True, exist_ok=True)
    names = [x for x in a[1:] if x in ("bob", "shadow", "grumpy", "beep")] or ["bob", "shadow", "grumpy", "beep"]
    W.POSE = "turn"; W.ATLAS = True; R.run_pose = idle_pose; R.N_FRAMES = NF
    for n in names:
        sbl.reset(); W.studio(520, 760); c = W.build(n, (0, 0, 0), 0, "normal"); arm = RG.rig(n, c); W.blob_shadow("blob", (0, 0), D * 1.3, D * .32)
        sbl.camera((0, -3.0, .55), (0, 0, .55), lens=70)
        R.key_cycle(arm); bpy.context.scene.render.fps = 12
        # biểu cảm đổi theo nhịp nói: giữ cố định giữa các khung khoá
        ctrl = bpy.data.objects[f"{n}_face"]; e1, e2 = FACES[n]; i1, i2 = W.EMO_LIST.index(e1), W.EMO_LIST.index(e2)
        for fr, val in ((1, i1), (6, i2), (10, i1), (14, i2), (17, i1)):
            ctrl["face"] = float(val); ctrl.keyframe_insert('["face"]', frame=fr)
        for fc in ctrl.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
        for tag, yaw in (("front", 0), ("q34", -38)):
            c.root.rotation_euler = (0, 0, math.radians(yaw))
            for f in range(1, NF + 1):
                bpy.context.scene.frame_set(f); sbl.render(out / "idle" / f"{n}-{tag}-{f:02d}.png")
        c.root.rotation_euler = (0, 0, 0); bpy.context.scene.frame_set(1)
        bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{n}_idle.blend")); print("IDLE", n)
