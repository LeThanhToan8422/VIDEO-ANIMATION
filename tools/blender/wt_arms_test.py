"""Kiểm IK tay KHÔNG cần render: (1) động học thuận khớp với Blender, (2) bàn tay tới đích bao nhiêu (đơn vị D) cho từng cử chỉ × nhân vật.
  blender -b -P tools/blender/wt_arms_test.py"""
import math, os, sys
from pathlib import Path
ROOT = Path(os.environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
from mathutils import Vector
import wt_chars as W, wt_rig as RG, wt_pose as PO, wt_arms as AR, sbl

if __name__ == "__main__":
    W.POSE = "turn"; W.ATLAS = True
    for n in ("bob", "shadow", "grumpy", "beep"):
        sbl.reset(); W.studio(100, 100); c = W.build(n, (0, 0, 0), 0, "normal"); arm = RG.rig(n, c); rig = AR.ArmRig(arm); D = W.D
        # (1) FK so với Blender
        a1, a2 = (-47.0, 0.0, -63.0), (-85.0, 0.0, -9.0); PO.set_pose(arm, {"arm_up_R": a1, "arm_low_R": a2}); bpy.context.view_layer.update()
        pb = arm.pose.bones["arm_low_R"]; real = arm.matrix_world @ pb.tail; mine = arm.matrix_world @ rig.fk("R", a1[0], a1[2], a2[0], a2[2])[1]
        print(f"FK {n}: sai lệch {(real - mine).length / D:.4f} D", flush=True)
        # (2) đích
        T = AR.targets(rig.lm()); worst = []
        for name, sides in T.items():
            for k, (A, B, fr, face) in sides.items():
                for tag, P in (("A", A), ("B", B)):
                    if P is None: continue
                    up, low, short, p, lean = rig.solve(k, P, face=face)
                    Ts, Th = rig.lean_mats(*lean); sg = 1 if k == "L" else -1; h = rig.fk(k, p[0], sg * p[1], p[2], sg * p[3], Ts)[1]
                    tgt = (Th @ Vector(P)) if face else Vector(P); sh = Ts @ rig.sh[k]; d = tgt - sh; lim = rig.reach[k] * .985
                    if d.length > lim: tgt = sh + d.normalized() * lim
                    worst.append(((h - tgt).length / D, short if face else 0.0, f"{name}.{k}{tag}", lean))
        err = max(w[0] for w in worst); far = [w for w in worst if w[1] > .04]; leans = sorted({(w[2].split('.')[0], w[3]) for w in worst if w[3] != (0.0, 0.0)})
        print(f"IK {n}: tay trên {rig.L1['R']/D:.2f} D, cẳng {rig.L2['R']/D:.2f} D | {len(worst)} đích, sai số tối đa {err:.3f} D | thiếu với (cúi bù): " + ", ".join(f"{w[2]}({w[1]:.2f})" for w in far) + " | cúi bù: " + ", ".join(f"{a} thân {b[0]:.0f}° đầu {b[1]:.0f}°" for a, b in leans), flush=True)
