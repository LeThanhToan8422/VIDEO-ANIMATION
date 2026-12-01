"""WEIRD TOWN: chu kỳ chạy 8 khung (lặp vô hạn) cho 4 nhân vật, tại chỗ. Chạy:
  blender -b -P tools/blender/wt_run.py -- D:/.../output/wt [bob|shadow|grumpy|beep ...]
-> keyframe thật trong bộ xương (khung 1..8, lặp), ảnh output/wt/run/<nv>-<q34|side>-<01..08>.png, file output/wt/<nv>_run.blend.
Ghép bảng + GIF: python tools/blender/wt_run_sheet.py
Quy ước góc xương: xương đi xuống (tay/chân) xoay quanh X: ÂM = ra trước (-Y), DƯƠNG = ra sau; xương đi lên (thân/đầu): DƯƠNG = ngả ra trước."""
import math, sys
from pathlib import Path
ROOT = Path(__import__("os").environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
import wt_chars as W, wt_rig as RG, wt_pose as PO, sbl

D = W.D
N_FRAMES = 8


def run_pose(k, hip_drop=0.0):
    """Tư thế khung k (0..7) của chu kỳ: pha φ = 2πk/8. Trả về (xoay, vị trí)."""
    ph = 2 * math.pi * k / N_FRAMES; c, s = math.cos(ph), math.sin(ph)
    def leg(sg):   # sg=+1: chân L, -1: chân R (lệch pha nửa chu kỳ)
        cc, ss = sg * c, sg * s
        thigh = -42 * cc + 4; knee = 32 + 42 * max(-ss, -.25) ; knee = max(knee, 12)     # đùi: trước(-)/sau(+); gối gập nhiều lúc đưa chân về trước
        foot = 0.5 * thigh + 0.1 * knee
        return thigh, knee, foot
    tL, kL, fL = leg(1); tR, kR, fR = leg(-1)
    rot = {"spine": (13 + 2 * math.cos(2 * ph), 0, 3 * c), "head": (-9, 0, -3 * c),
           "leg_up_L": (tL, 0, 0), "leg_low_L": (kL, 0, 0), "foot_L": (fL, 0, 0),
           "leg_up_R": (tR, 0, 0), "leg_low_R": (kR, 0, 0), "foot_R": (fR, 0, 0),
           "arm_up_L": (38 * c, 0, 8), "arm_low_L": (-78 + 14 * c, 0, 0),
           "arm_up_R": (-38 * c, 0, -8), "arm_low_R": (-78 - 14 * c, 0, 0)}
    loc = {"root": (0, .04 - .025 * math.cos(2 * ph), 0)}
    return rot, loc


def key_cycle(arm, step=1, end=None):
    PO.reset_pose(arm); bpy.context.scene.frame_start = 1; bpy.context.scene.frame_end = end or N_FRAMES; bpy.context.scene.render.fps = 12
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="POSE")
    for pb in arm.pose.bones: pb.rotation_mode = "XYZ"
    for k in range(N_FRAMES + 1):         # khung 9 = khung 1 để vòng lặp khép kín
        rot, loc = run_pose(k % N_FRAMES)
        for pb in arm.pose.bones:
            pb.rotation_euler = tuple(math.radians(a) for a in rot.get(pb.name, (0, 0, 0))); pb.location = loc.get(pb.name, (0, 0, 0))
            pb.keyframe_insert("rotation_euler", frame=k * step + 1)
            if pb.name in loc: pb.keyframe_insert("location", frame=k * step + 1)
    bpy.ops.object.mode_set(mode="OBJECT")
    # nội suy trơn + lặp (Cycles modifier)
    act = arm.animation_data.action
    for fc in act.fcurves:
        fc.modifiers.new("CYCLES")
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out = Path(a[0]); (out / "run").mkdir(parents=True, exist_ok=True)
    names = [x for x in a[1:] if x in ("bob", "shadow", "grumpy", "beep")] or ["bob", "shadow", "grumpy", "beep"]
    W.POSE = "turn"; W.ATLAS = True
    for n in names:
        sbl.reset(); W.studio(520, 760); c = W.build(n, (0, 0, 0), 0, "normal"); arm = RG.rig(n, c); W.blob_shadow("blob", (0, 0), D * 1.3, D * .32)
        bpy.data.objects[f"{n}_face"]["face"] = float(W.EMO_LIST.index("happy")); sbl.camera((0, -3.0, .55), (0, 0, .55), lens=70)
        key_cycle(arm)
        for tag, yaw in (("q34", -38), ("side", -90)):
            c.root.rotation_euler = (0, 0, math.radians(yaw))
            for f in range(1, N_FRAMES + 1):
                bpy.context.scene.frame_set(f); sbl.render(out / "run" / f"{n}-{tag}-{f:02d}.png")
        c.root.rotation_euler = (0, 0, 0); bpy.context.scene.frame_set(1)
        bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{n}_run.blend")); print("RUN", n)
