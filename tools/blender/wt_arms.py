"""WEIRD TOWN — TAY THEO MỤC TIÊU (IK giải tích số) cho thư viện cử chỉ wt_lib.
Mỗi nhân vật có tỉ lệ tay khác nhau (Bob tay dài .69 D; Shadow cẳng tay ngắn .17 D; Grumpy tay rất ngắn .26 D; Beep tay trên ngắn .16 D cẳng tay dài .37 D) nên cử chỉ KHÔNG viết bằng góc cố định,
mà bằng VỊ TRÍ BÀN TAY ("tay phải chạm mũ", "hai tay ôm bụng"…). Mỗi nhân vật tự tìm góc (tay trên X/Z, khuỷu X/Z) để bàn tay tới đúng chỗ theo độ dài xương của chính mình.
Mục tiêu xa quá tầm với → kẹp về cánh tay duỗi thẳng, phần thiếu (`short`, đơn vị D) cho wt_lib cúi đầu/thân bù.
Chạy TRONG Blender sau wt_rig.rig. Kiểm không cần render: blender -b -P tools/blender/wt_arms_test.py"""
import math, os, sys
from pathlib import Path
ROOT = Path(os.environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
from mathutils import Vector, Euler
import wt_chars as W

S = math.sin


def _rot(x, y, z): return Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_matrix().to_4x4()


class ArmRig:
    """Động học thuận + tìm góc cho hai tay của một bộ xương (toạ độ armature)."""
    def __init__(s, arm):
        B = arm.data.bones; s.D = W.D; s.cache = {}
        s.up = {k: B[f"arm_up_{k}"].matrix_local.copy() for k in "RL"}; s.low = {k: B[f"arm_low_{k}"].matrix_local.copy() for k in "RL"}
        s.rel = {k: s.up[k].inverted() @ s.low[k] for k in "RL"}; s.L1 = {k: B[f"arm_up_{k}"].length for k in "RL"}; s.L2 = {k: B[f"arm_low_{k}"].length for k in "RL"}
        s.sh = {k: s.up[k].translation.copy() for k in "RL"}
        hb = B["head"]; s.hc = (hb.head_local + hb.tail_local) / 2
        s.cx = (s.sh["R"].x + s.sh["L"].x) / 2; s.y0 = (s.sh["R"].y + s.sh["L"].y) / 2 - .22 * s.D      # mặt trước thân
        s.reach = {k: s.L1[k] + s.L2[k] for k in "RL"}

    # ---- động học thuận: góc độ (x, z) cho tay trên và khuỷu → vị trí khuỷu, bàn tay
    def fk(s, k, x1, z1, x2, z2):
        Mu = s.up[k] @ _rot(x1, 0, z1); Ml = Mu @ s.rel[k] @ _rot(x2, 0, z2)
        return Ml.translation, Ml @ Vector((0, s.L2[k], 0))

    def solve(s, k, target, seed=None):
        """Trả (góc tay trên (x,0,z), góc khuỷu (x,0,z), thiếu_với D). Z dương = tay trái ra ngoài, âm = tay phải ra ngoài."""
        key = (k, round(target[0], 4), round(target[1], 4), round(target[2], 4))
        if key in s.cache: return s.cache[key]
        tgt = Vector(target); sh = s.sh[k]; d = tgt - sh; lim = s.reach[k] * .985; short = max(0.0, d.length - lim)
        if short > 0: tgt = sh + d.normalized() * lim
        sg = 1.0 if k == "L" else -1.0; D = s.D

        def cost(p):
            x1, u1, x2, u2 = p; _, h = s.fk(k, x1, sg * u1, x2, sg * u2)
            return (h - tgt).length / D + 2e-6 * (x1 * x1 + u1 * u1 + 1.5 * x2 * x2 + 6 * u2 * u2)
        lo = (-175.0, -35.0, -175.0, -35.0); hi = (65.0, 175.0, 0.0, 35.0)
        cands = []
        for x1 in range(-170, 66, 15):
            for u1 in range(-30, 176, 15):
                for x2 in range(-170, 1, 15): p = (float(x1), float(u1), float(x2), 0.0); cands.append((cost(p), p))
        if seed: cands.append((cost(seed), seed))
        cands.sort(key=lambda c: c[0]); best = (1e9, None)
        for c0, p in cands[:8]:
            p = list(p); c = c0; step = 8.0
            while step > .2:
                moved = False
                for i in range(4):
                    for dlt in (step, -step):
                        q = p[:]; q[i] = min(max(q[i] + dlt, lo[i]), hi[i]); cq = cost(q)
                        if cq < c - 1e-9: p, c, moved = q, cq, True
                if not moved: step *= .5
            if c < best[0]: best = (c, p)
        x1, u1, x2, u2 = best[1]; res = ((x1, 0.0, sg * u1), (x2, 0.0, sg * u2), short / D, tuple(best[1])); s.cache[key] = res; return res

    # ---- đích bàn tay theo điểm mốc của nhân vật
    def lm(s):
        D = s.D; hc = s.hc; cx = s.cx; y0 = s.y0; shz = (s.sh["R"].z + s.sh["L"].z) / 2
        return dict(D=D, cx=cx, y0=y0, shz=shz, hcx=hc.x, hcy=hc.y, hcz=hc.z, shR=s.sh["R"], shL=s.sh["L"], reach=s.reach)


BOB_REACH = .69      # độ với của Bob (đơn vị D): cử chỉ "tương đối" viết theo Bob rồi co/giãn theo độ với của từng nhân vật


def targets(M):
    """name → {"R": (A, B, tần_số, bù), ...}. A, B: điểm (armature) hoặc None; B ≠ None → bàn tay dao động A↔B (số chu kỳ trong cả cử chỉ = tần số).
    bù=True: cử chỉ chạm MẶT/ĐẦU (điểm tuyệt đối) → nếu tay không với tới thì cúi đầu/thân bù. Cử chỉ thân (ôm bụng, khoanh tay, vỗ tay…) viết TƯƠNG ĐỐI theo vai và co theo độ với:
    rel(k, vào_trong, ra_trước, lên) tính theo Bob (D); hướng vào trong = về phía giữa thân."""
    D, cx, y0, shz, hx, hy, hz = M["D"], M["cx"], M["y0"], M["shz"], M["hcx"], M["hcy"], M["hcz"]; shR, shL = M["shR"], M["shL"]; reach = M["reach"]
    V = lambda x, y, z: Vector((x, y, z)); sgn = {"R": 1.0, "L": -1.0}; sh = {"R": shR, "L": shL}
    def rel(k, inx, fwd, up): sc = reach[k] / (BOB_REACH * D); return sh[k] + V(-sgn[k] * inx * D * sc, -fwd * D * sc, up * D * sc)
    both = lambda f: {k: f(k) for k in "RL"}
    T = {}
    T["wave"] = {"R": (V(shR.x + .30 * D, shR.y - .10 * D, hz + .22 * D), V(shR.x + .68 * D, shR.y - .06 * D, hz + .30 * D), 5, False)}
    T["point_side"] = {"R": (V(shR.x + 4 * D, shR.y - .05 * D, shR.z + .02 * D), None, 0, False)}
    T["point_fwd"] = {"R": (V(shR.x, shR.y - 4 * D, shR.z + .02 * D), None, 0, False)}
    T["salute"] = {"R": (V(hx + .30 * D, hy - .30 * D, hz + .40 * D), None, 0, True)}
    T["facepalm"] = {"R": (V(hx + .06 * D, hy - .50 * D, hz + .06 * D), None, 0, True)}
    T["think"] = {"R": (V(hx + .12 * D, hy - .44 * D, hz - .44 * D), None, 0, True), "L": (rel("L", .24, .46, -.62), None, 0, False)}
    T["scratch_head"] = {"R": (V(hx + .34 * D, hy - .02 * D, hz + .38 * D), V(hx + .24 * D, hy - .10 * D, hz + .41 * D), 7, True)}
    T["cry"] = both(lambda k: (V(hx + sgn[k] * .17 * D, hy - .48 * D, hz - .02 * D), None, 0, True))
    T["cross_arms"] = both(lambda k: (rel(k, .50, .42, -.34), None, 0, False))
    T["clap"] = both(lambda k: (rel(k, .24, .52, -.30), rel(k, -.08, .46, -.30), 4, False))
    T["laugh"] = both(lambda k: (rel(k, .06, .48, -.62), None, 0, False))
    T["angry"] = both(lambda k: (rel(k, -.08, .30, -.66), None, 0, False))
    T["shrug"] = both(lambda k: (rel(k, -.55, .48, -.16), None, 0, False))
    T["startle"] = both(lambda k: (rel(k, -.70, .64, .12), None, 0, False))
    T["bow"] = both(lambda k: (rel(k, .0, .56, -.74), None, 0, False))
    T["hop"] = both(lambda k: (rel(k, -.65, .34, .42), None, 0, False))
    return T


def arm_pose(rig, name, t):
    """({bone: xoay}, thiếu_tối_đa) cho cử chỉ `name` tại t∈0..1 (cả hai tay nếu có mục tiêu). Rỗng nếu cử chỉ không dùng IK."""
    if not hasattr(rig, "_T"): rig._T = targets(rig.lm())
    T = rig._T.get(name)
    if not T: return {}, 0.0
    out = {}; short = 0.0
    for k, (A, B, fr, lean) in T.items():
        a = rig.solve(k, A); short = max(short, a[2] if lean else 0.0); up, low = a[0], a[1]
        if B is not None:
            b = rig.solve(k, B, seed=a[3]); w = .5 + .5 * S(2 * math.pi * fr * t); short = max(short, b[2] if lean else 0.0)
            up = tuple(x * (1 - w) + y * w for x, y in zip(a[0], b[0])); low = tuple(x * (1 - w) + y * w for x, y in zip(a[1], b[1]))
        out[f"arm_up_{k}"] = up; out[f"arm_low_{k}"] = low
    return out, short
