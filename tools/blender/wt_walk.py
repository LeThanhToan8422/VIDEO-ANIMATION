"""WEIRD TOWN: chu kỳ ĐI BỘ 8 khung (lặp) cho 4 nhân vật, tại chỗ. Dùng lại khung của wt_run.py, chỉ đổi hàm tư thế.
  blender -b -P tools/blender/wt_walk.py -- D:/.../output/wt [bob|shadow|grumpy|beep ...]
-> output/wt/walk/<nv>-<q34|side>-<01..08>.png, output/wt/<nv>_walk.blend. Ghép bảng + GIF: python tools/blender/wt_run_sheet.py walk"""
import math, sys
from pathlib import Path
ROOT = Path(__import__("os").environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
import wt_chars as W, wt_rig as RG, wt_run as R, sbl

D = W.D


def walk_pose(k, hip_drop=0.0):
    """Pha φ=2πk/8: khung 0/4 = tiếp đất (hai chân dạng), khung 2/6 = chân qua nhau (thân cao nhất). Không có pha bay."""
    ph = 2 * math.pi * k / R.N_FRAMES; c, s = math.cos(ph), math.sin(ph)
    def leg(sg):
        cc, ss = sg * c, sg * s
        thigh = -26 * cc + 2; knee = 8 + 34 * max(-ss, 0)         # chân trụ gần thẳng, chân đưa gập gối giữa pha
        foot = 0.45 * thigh + 0.12 * knee
        return thigh, knee, foot
    tL, kL, fL = leg(1); tR, kR, fR = leg(-1)
    rot = {"spine": (3 + 1.0 * math.cos(2 * ph), 0, 2 * c), "head": (-3, 0, -2 * c),
           "leg_up_L": (tL, 0, 0), "leg_low_L": (kL, 0, 0), "foot_L": (fL, 0, 0),
           "leg_up_R": (tR, 0, 0), "leg_low_R": (kR, 0, 0), "foot_R": (fR, 0, 0),
           "arm_up_L": (24 * c, 0, 4), "arm_low_L": (-18 + 8 * c, 0, 0),
           "arm_up_R": (-24 * c, 0, -4), "arm_low_R": (-18 - 8 * c, 0, 0)}
    loc = {"root": (0, .012 - .014 * math.cos(2 * ph), 0)}
    return rot, loc


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out = Path(a[0]); (out / "walk").mkdir(parents=True, exist_ok=True)
    names = [x for x in a[1:] if x in ("bob", "shadow", "grumpy", "beep")] or ["bob", "shadow", "grumpy", "beep"]
    W.POSE = "turn"; W.ATLAS = True; R.run_pose = walk_pose
    for n in names:
        sbl.reset(); W.studio(520, 760); c = W.build(n, (0, 0, 0), 0, "normal"); arm = RG.rig(n, c); W.blob_shadow("blob", (0, 0), D * 1.3, D * .32)
        bpy.data.objects[f"{n}_face"]["face"] = float(W.EMO_LIST.index({"bob": "normal", "shadow": "smirk", "grumpy": "annoyed", "beep": "happy"}[n])); sbl.camera((0, -3.0, .55), (0, 0, .55), lens=70)
        R.key_cycle(arm); bpy.context.scene.render.fps = 10
        for tag, yaw in (("q34", -38), ("side", -90)):
            c.root.rotation_euler = (0, 0, math.radians(yaw))
            for f in range(1, R.N_FRAMES + 1):
                bpy.context.scene.frame_set(f); sbl.render(out / "walk" / f"{n}-{tag}-{f:02d}.png")
        c.root.rotation_euler = (0, 0, 0); bpy.context.scene.frame_set(1)
        bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{n}_walk.blend")); print("WALK", n)
