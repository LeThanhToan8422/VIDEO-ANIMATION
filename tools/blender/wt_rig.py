"""WEIRD TOWN: gắn bộ xương (armature) cho 4 nhân vật dựng bởi wt_chars.py (tư thế đứng chuẩn "turn").
Dùng: blender -b -P tools/blender/wt_rig.py -- <thư mục ra> [bob|shadow|grumpy|beep ...] [faces]
Thư viện: import wt_rig; arm = wt_rig.rig("bob", char)   # char = đối tượng trả về của wt_chars.build

Xương (L = phía x âm, R = x dương):  root > hips > spine > head ; spine > arm_up_S > arm_low_S > hand_S ; hips > leg_up_S > leg_low_S > foot_S
Điều khiển IK: ik_hand_S, ik_foot_S (con của root). Thuộc tính tuỳ chỉnh trên đối tượng armature: ik_legs, ik_arms (0..1) điều khiển ảnh hưởng IK. Đổi mặt: Empty `<nv>_face`, thuộc tính `face` 0..14 (W.EMO_LIST).
Tay chân là mesh được gán trọng số mượt theo đường đi của ống; mọi phần còn lại (đầu, nón, quần áo, tay nắm, giày) gắn cứng vào xương gần nhất."""
import math, re, sys
from pathlib import Path
ROOT = Path(__import__("os").environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
from mathutils import Vector, Matrix
import wt_chars as W
import sbl

D = W.D
HEAD_PREFIX = ("head", "cap", "visor", "star", "beanie", "swirl", "curl", "bump", "temple", "ant", "ball", "screen", "ear")


def side_of(name, obj):
    m = re.search(r"(_l|_r|-1|1)$", name)
    if m: return "L" if m.group(1) in ("_l", "-1") else "R"
    x = obj.location.x
    return "L" if x < 0 else "R"


def classify(n, name, obj):
    """-> (loại, cạnh|None). loại: limb/head/hand/foot/uparm/lowarm/torso"""
    base = name[len(n) + 1:]
    if base in ("arm_l", "arm_r", "leg_l", "leg_r"): return "limb", None
    if base == "cuff" and n == "shadow": return "head", None
    if base.startswith(HEAD_PREFIX): return "head", None
    if base.startswith(("hand", "thumb")): return "hand", side_of(base, obj)
    if base.startswith(("shoe", "ankle")): return "foot", side_of(base, obj)
    if base.startswith("sleeve") or (n == "grumpy" and base.startswith("cuff")): return "uparm", side_of(base, obj)
    if base.startswith("wrist"): return "lowarm", side_of(base, obj)
    return "torso", None


def poly_of(obj):
    sp = obj.data.splines[0]; return [Vector(p.co) for p in sp.bezier_points]


def mid_index(pts):
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + (b - a).length)
    half = L[-1] / 2; best = min(range(1, len(pts) - 1), key=lambda i: abs(L[i] - half)) if len(pts) > 2 else 0
    return best, L


def skin_limb(obj, arm, bones, pts, joint_idx, L):
    """Chuyển ống đường cong -> mesh, gán trọng số mượt giữa 2 xương quanh khớp."""
    bpy.ops.object.select_all(action="DESELECT"); obj.select_set(True); bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH"); obj = bpy.context.active_object
    g0 = obj.vertex_groups.new(name=bones[0]); g1 = obj.vertex_groups.new(name=bones[1]); jl = L[joint_idx]; win = .05 * D
    segs = list(zip(pts, pts[1:]))
    for v in obj.data.vertices:
        p = v.co; best = (1e9, 0.0)
        for i, (a, b) in enumerate(segs):
            ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9))); d = (a + ab * t - p).length
            if d < best[0]: best = (d, L[i] + (L[i + 1] - L[i]) * t)
        u = (best[1] - (jl - win)) / (2 * win); u = max(0.0, min(1.0, u)); u = u * u * (3 - 2 * u)
        g0.add([v.index], 1 - u, "REPLACE"); g1.add([v.index], u, "REPLACE")
    md = obj.modifiers.new("rig", "ARMATURE"); md.object = arm
    obj.parent = arm; obj.parent_type = "OBJECT"; obj.matrix_parent_inverse = Matrix.Identity(4)
    return obj


def rig(n, c, ik=True):
    root = c.root; R = D / 2
    kids = [o for o in bpy.data.objects if o.parent == root]
    byname = {o.name: o for o in kids}
    # ---- khớp từ các ống tay chân
    J = {}
    for key in ("arm_l", "arm_r", "leg_l", "leg_r"):
        o = byname[f"{n}_{key}"]; pts = poly_of(o); mi, L = mid_index(pts); J[key] = dict(obj=o, pts=pts, mid=mi, L=L)
    hip_z = sum(J[k]["pts"][0].z for k in ("leg_l", "leg_r")) / 2
    head = byname[f"{n}_head"]
    bb = [head.matrix_basis @ Vector(v) for v in head.bound_box]; hz = sum(v.z for v in bb) / 8; hh = (max(v.z for v in bb) - min(v.z for v in bb)) / 2   # tâm + nửa cao thật của đầu (vị trí đối tượng có thể = 0 với hộp)
    neck_z = hz - hh * .95; top_z = hz + hh
    ymid = 0.0
    # ---- tạo armature
    ad = bpy.data.armatures.new(n + "_rig"); arm = bpy.data.objects.new(n + "_rig", ad); bpy.context.collection.objects.link(arm); arm.parent = root; arm.show_in_front = True
    ad.display_type = "STICK"
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); E = ad.edit_bones
    def bone(name, h, t, parent=None):
        b = E.new(name); b.head = Vector(h); b.tail = Vector(t); b.parent = E[parent] if parent else None; return b
    bone("root", (0, 0, 0), (0, 0, .06 * D))
    bone("hips", (0, ymid, hip_z), (0, ymid, hip_z + .10 * D), "root")
    bone("spine", (0, ymid, hip_z + .10 * D), (0, ymid, neck_z), "hips")
    bone("head", (0, ymid, neck_z), (0, ymid, top_z), "spine")
    names = {}
    for key in ("arm_l", "arm_r", "leg_l", "leg_r"):
        S = "L" if key.endswith("_l") else "R"; pts = J[key]["pts"]; mi = J[key]["mid"]; P0, Pm, P1 = pts[0], pts[mi], pts[-1]
        if key.startswith("arm"):
            bone(f"arm_up_{S}", P0, Pm, "spine"); bone(f"arm_low_{S}", Pm, P1, f"arm_up_{S}")
            d_ = (P1 - Pm).normalized(); bone(f"hand_{S}", P1, P1 + d_ * .12 * D, f"arm_low_{S}")
            names[key] = (f"arm_up_{S}", f"arm_low_{S}")
            bone(f"ik_hand_{S}", P1, P1 + Vector((0, -.10 * D, 0)), "root")
        else:
            bone(f"leg_up_{S}", P0, Pm, "hips"); bone(f"leg_low_{S}", Pm, P1, f"leg_up_{S}")
            bone(f"foot_{S}", P1, P1 + Vector((0, -.14 * D, 0)), f"leg_low_{S}")
            names[key] = (f"leg_up_{S}", f"leg_low_{S}")
            bone(f"ik_foot_{S}", P1, P1 + Vector((0, -.12 * D, 0)), "root")
    bpy.ops.object.mode_set(mode="OBJECT")
    # ---- gắn các phần
    def attach_bone(o, bname):
        bn = ad.bones[bname]; M = bn.matrix_local @ Matrix.Translation((0, bn.length, 0))
        mw = o.matrix_basis.copy(); o.parent = arm; o.parent_type = "BONE"; o.parent_bone = bname; o.matrix_parent_inverse = M.inverted(); o.matrix_basis = mw
    for o in kids:
        if o is arm: continue
        kind, S = classify(n, o.name, o)
        if kind == "limb":
            key = o.name[len(n) + 1:]; skin_limb(o, arm, names[key], J[key]["pts"], J[key]["mid"], J[key]["L"])
        elif kind == "head": attach_bone(o, "head")
        elif kind == "hand": attach_bone(o, f"hand_{S}")
        elif kind == "foot": attach_bone(o, f"foot_{S}")
        elif kind == "uparm": attach_bone(o, f"arm_up_{S}")
        elif kind == "lowarm": attach_bone(o, f"arm_low_{S}")
        else: attach_bone(o, "spine")
    # ---- IK (mặc định tắt; bật bằng thuộc tính ik_legs / ik_arms trên đối tượng armature)
    arm["ik_legs"] = 0.0; arm["ik_arms"] = 0.0
    # ---- núm đổi mặt: Empty điều khiển "<nv>_face" (con của root) có thuộc tính "face" = 0..14 theo W.EMO_LIST.
    #      Đặt keyframe cho ctrl["face"] để đổi biểu cảm. (Driver đọc trực tiếp từ armature KHÔNG chạy khi đầu là con của xương → dùng Empty riêng.)
    ctrl = bpy.data.objects.new(n + "_face", None); ctrl.empty_display_type = "SPHERE"; ctrl.empty_display_size = .05 * D; bpy.context.collection.objects.link(ctrl); ctrl.parent = root; ctrl.location = (0, 0, top_z + .35 * D)
    ctrl["mouth"] = 7.0; ctrl["talk"] = 0.0; ctrl["mouth_names"] = "0=MBP 1=AI 2=E 3=O 4=U 5=FV 6=L 7=REST"
    ctrl["face"] = 0.0; ctrl["face_names"] = ", ".join(f"{i}={e}" for i, e in enumerate(W.EMO_LIST))
    ctrl.id_properties_ui("face").update(min=0.0, max=float(len(W.EMO_LIST) - 1), description="Biểu cảm: " + ctrl["face_names"])
    arm["face_control"] = ctrl.name
    for o in kids:   # đối tượng có chất liệu atlas (đầu, màn hình Beep): thuộc tính "face" của nó được driver từ ctrl
        if o.type == "MESH" and any(m and m.node_tree and "face_idx" in m.node_tree.nodes for m in o.data.materials):
            for prop in ("face", "mouth", "talk"):     # đổi mặt + khẩu hình (viseme 0..7) + cờ đang nói (0/1)
                o[prop] = 0.0; dr = o.driver_add(f'["{prop}"]').driver; dr.type = "SCRIPTED"; v = dr.variables.new(); v.name = "f"; v.targets[0].id = ctrl; v.targets[0].data_path = f'["{prop}"]'; dr.expression = "f"
    if ik:
        bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="POSE")
        for S in ("L", "R"):
            for low, tgt, prop in ((f"leg_low_{S}", f"ik_foot_{S}", "ik_legs"), (f"arm_low_{S}", f"ik_hand_{S}", "ik_arms")):
                con = arm.pose.bones[low].constraints.new("IK"); con.target = arm; con.subtarget = tgt; con.chain_count = 2
                fc = con.driver_add("influence").driver; fc.type = "SCRIPTED"; v = fc.variables.new(); v.name = "p"; v.targets[0].id = arm; v.targets[0].data_path = f'["{prop}"]'; fc.expression = "p"
        bpy.ops.object.mode_set(mode="OBJECT")
    return arm


def pose_demo(arm, spec):
    """spec: {tên_xương: (rx, ry, rz) độ} -> đặt tư thế (XYZ euler cục bộ)."""
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="POSE")
    for b, r in spec.items():
        pb = arm.pose.bones[b]; pb.rotation_mode = "XYZ"; pb.rotation_euler = tuple(math.radians(a) for a in r)
    bpy.ops.object.mode_set(mode="OBJECT")


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out = Path(a[0]); out.mkdir(parents=True, exist_ok=True)
    names = [x for x in a[1:] if x in ("bob", "shadow", "grumpy", "beep")] or ["bob", "shadow", "grumpy", "beep"]
    W.POSE = "turn"; W.ATLAS = True
    for n in names:
        sbl.reset(); W.studio(640, 900); c = W.build(n, (0, 0, 0), 0, "normal"); arm = rig(n, c)
        W.blob_shadow("blob", (0, 0), D * 1.3, D * .32)
        sbl.camera((0, -2.7, .55), (0, 0, .55), lens=70)
        # tư thế thử: vẫy tay phải lên, nhấc chân trái, nghiêng đầu
        for tag, spec in (("rest", {}), ("pose", {"arm_up_R": (0, 0, -140), "arm_low_R": (0, 0, -30), "leg_up_L": (-35, 0, 0), "leg_low_L": (50, 0, 0), "head": (0, 0, 20), "spine": (0, 0, 5)})):
            bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="POSE")
            for pb in arm.pose.bones: pb.rotation_mode = "XYZ"; pb.rotation_euler = (0, 0, 0)
            bpy.ops.object.mode_set(mode="OBJECT")
            if spec: pose_demo(arm, spec)
            bpy.context.view_layer.update(); sbl.render(out / f"rig-{n}-{tag}.png")
        if "faces" in a:
            EX = dict(bob=["normal", "serious", "happy", "surprised", "angry", "sad"], shadow=["normal", "smirk", "suspicious", "surprised", "angry", "laughing"], grumpy=["normal", "angry", "annoyed", "surprised", "thinking", "tired"], beep=["happy", "excited", "sad", "surprised", "angry", "confused"])
            bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="POSE")
            for pb in arm.pose.bones: pb.rotation_mode = "XYZ"; pb.rotation_euler = (0, 0, 0)
            bpy.ops.object.mode_set(mode="OBJECT"); bpy.context.view_layer.update()
            h_ = bpy.data.objects[f"{n}_head"]; bb = [h_.matrix_world @ Vector(v) for v in h_.bound_box]; hz = sum(v.z for v in bb) / 8
            sbl.camera((0, -1.7, hz), (0, 0, hz - .01), lens=85)
            for e_ in EX[n]:
                bpy.data.objects[f"{n}_face"]["face"] = float(W.EMO_LIST.index(e_)); bpy.context.view_layer.update(); sbl.render(out / f"rigface-{n}-{e_}.png")
            bpy.data.objects[f"{n}_face"]["face"] = 0.0
        bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{n}_rig.blend"))
        print("RIGGED", n, len(arm.data.bones), "bones")
