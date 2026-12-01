"""WEIRD TOWN: dựng 4 nhân vật 3D (đất sét: đầu cầu trắng, thân nhỏ, tay chân dây đen) theo bảng mẫu episodes/weird-town/ref.
Mỗi bộ phận là một đối tượng riêng, đặt tên <nv>_head/_torso/_arm_l/..., gom dưới Empty gốc để rig được.
Chạy: .tools/blender-4.2.3-windows-x64/blender.exe -b -P tools/blender/wt_chars.py -- <thư mục ra> [nv ...]   (ảnh so sánh mặt trước/3-4)
Dùng như thư viện: import wt_chars; c = wt_chars.build("bob", loc, yaw, emo)."""
import math, sys
from pathlib import Path
ROOT = Path(__import__("os").environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy, bmesh
from mathutils import Vector
import sbl

TEX = ROOT / "episodes/weird-town/tex"
BLACK = (.035, .03, .04)
def blk(): return clay('blk', (.012, .010, .016), rough=.5, bump=.02, coat=.0, sss=0, spec=.12)
D = .40   # đường kính đầu (m)


import os
CYC = bool(os.environ.get("WT_CYC"))   # đặt WT_CYC=1 để render bằng Cycles (bóng/ánh sáng gián tiếp thật, mềm như đất sét)
ATLAS = False   # True (rig): ảnh mặt là một atlas 4x4, chọn ô bằng thuộc tính "face" trên armature (driver)
EMO_LIST = ["normal", "serious", "happy", "angry", "surprised", "sad", "smirk", "suspicious", "laughing", "annoyed", "thinking", "tired", "excited", "confused", "sleepy"]

POSE = "hero"   # "hero" = tư thế trên ảnh lớn của mẫu; "turn" = đứng chuẩn (tay buông, mặt cân giữa) như bảng các góc nhìn


def T(name, emo): return str(TEX / (f"{name}-{emo}-n.png" if POSE == "turn" and (TEX / f"{name}-{emo}-n.png").exists() else f"{name}-{emo}.png"))



def atlas_uv(nt, u_out, v_out, idx_out, cols=4, rows=4):
    """Từ u,v trong ô (0..1) và chỉ số ô -> toạ độ trong atlas cols x rows (ô 0 ở góc trên-trái)."""
    N = nt.nodes
    col = N.new("ShaderNodeMath"); col.operation = "FLOORED_MODULO"; col.inputs[1].default_value = cols; nt.links.new(idx_out, col.inputs[0])
    dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = cols; nt.links.new(idx_out, dv.inputs[0])
    row = N.new("ShaderNodeMath"); row.operation = "FLOOR"; nt.links.new(dv.outputs[0], row.inputs[0])
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = rows - 1; nt.links.new(row.outputs[0], inv.inputs[1])
    ua = N.new("ShaderNodeMath"); ua.operation = "ADD"; nt.links.new(u_out, ua.inputs[0]); nt.links.new(col.outputs[0], ua.inputs[1])
    ub = N.new("ShaderNodeMath"); ub.operation = "DIVIDE"; ub.inputs[1].default_value = cols; nt.links.new(ua.outputs[0], ub.inputs[0])
    va = N.new("ShaderNodeMath"); va.operation = "ADD"; nt.links.new(v_out, va.inputs[0]); nt.links.new(inv.outputs[0], va.inputs[1])
    vb = N.new("ShaderNodeMath"); vb.operation = "DIVIDE"; vb.inputs[1].default_value = rows; nt.links.new(va.outputs[0], vb.inputs[0])
    return ub.outputs[0], vb.outputs[0]



def clay(name, col, rough=.52, tex=None, uvscale=1.0, bump=.035, coat=.14, sss=.10, spec=.42, ribs=0, spiral=None, ring=None, nscale=160, atlas=False, ring_off=None, mouth_tex=None):
    """Đất sét: Principled mềm (tán xạ dưới bề mặt nhẹ, bóng sơn mỏng) + gồ vân tay rất nhẹ. tex = ảnh RGBA dán mặt trước (-Y)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    for k, v in (("Subsurface Weight", sss), ("Specular IOR Level", spec), ("Coat Weight", coat), ("Coat Roughness", .30)):
        if k in b.inputs: b.inputs[k].default_value = v
    if "Subsurface Radius" in b.inputs: b.inputs["Subsurface Radius"].default_value = (.025, .012, .008)
    coord = N.new("ShaderNodeTexCoord"); ring_out = None; idx_out = None
    if atlas:
        iv = N.new("ShaderNodeAttribute"); iv.attribute_type = "OBJECT"; iv.attribute_name = '["face"]'; iv.name = "face_idx"; idx_out = iv.outputs["Fac"]   # đọc thuộc tính tuỳ chỉnh "face" của chính đối tượng (được driver từ armature)
    if ring:    # ring = (z_dưới, z_trên, màu) theo toạ độ vật thể: nhuộm một dải quanh đầu (mặt nạ Shadow)
        rsp = N.new("ShaderNodeSeparateXYZ"); nt.links.new(coord.outputs["Object"], rsp.inputs["Vector"])
        g1 = N.new("ShaderNodeMath"); g1.operation = "GREATER_THAN"; g1.inputs[1].default_value = ring[0]; nt.links.new(rsp.outputs["Z"], g1.inputs[0])
        l1 = N.new("ShaderNodeMath"); l1.operation = "LESS_THAN"; l1.inputs[1].default_value = ring[1]; nt.links.new(rsp.outputs["Z"], l1.inputs[0])
        mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; nt.links.new(g1.outputs[0], mm.inputs[0]); nt.links.new(l1.outputs[0], mm.inputs[1])
        rx_ = N.new("ShaderNodeMix"); rx_.data_type = "RGBA"; rx_.inputs["A"].default_value = (*col, 1); rx_.inputs["B"].default_value = (*ring[2], 1); mfac = mm.outputs[0]
        if atlas and ring_off is not None:   # tắt mặt nạ ở biểu cảm có chỉ số ring_off (Shadow "laughing")
            cp = N.new("ShaderNodeMath"); cp.operation = "COMPARE"; cp.inputs[1].default_value = ring_off; cp.inputs[2].default_value = .1; nt.links.new(idx_out, cp.inputs[0])
            iv2 = N.new("ShaderNodeMath"); iv2.operation = "SUBTRACT"; iv2.inputs[0].default_value = 1.0; nt.links.new(cp.outputs[0], iv2.inputs[1])
            m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; nt.links.new(mm.outputs[0], m2.inputs[0]); nt.links.new(iv2.outputs[0], m2.inputs[1]); mfac = m2.outputs[0]
        nt.links.new(mfac, rx_.inputs["Factor"])
        ring_out = rx_.outputs["Result"]
        if not tex: nt.links.new(ring_out, b.inputs["Base Color"])
    if bump:
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = nscale; nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = .6
        nt.links.new(coord.outputs["Object"], nz.inputs["Vector"]); bm = N.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump; bm.inputs["Distance"].default_value = .004
        nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    if spiral:   # spiral = (số nhánh, độ xoắn, độ sâu)
        spx = N.new("ShaderNodeSeparateXYZ"); nt.links.new(coord.outputs["Object"], spx.inputs["Vector"])
        a2 = N.new("ShaderNodeMath"); a2.operation = "ARCTAN2"; nt.links.new(spx.outputs["Y"], a2.inputs[0]); nt.links.new(spx.outputs["X"], a2.inputs[1])
        hy = N.new("ShaderNodeVectorMath"); hy.operation = "LENGTH"; xy = N.new("ShaderNodeCombineXYZ"); nt.links.new(spx.outputs["X"], xy.inputs["X"]); nt.links.new(spx.outputs["Y"], xy.inputs["Y"]); nt.links.new(xy.outputs["Vector"], hy.inputs[0])
        m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; m1.inputs[1].default_value = spiral[0]; nt.links.new(a2.outputs[0], m1.inputs[0])
        m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = spiral[1]; nt.links.new(hy.outputs["Value"], m2.inputs[0])
        m3 = N.new("ShaderNodeMath"); m3.operation = "ADD"; nt.links.new(m1.outputs[0], m3.inputs[0]); nt.links.new(m2.outputs[0], m3.inputs[1])
        sn2 = N.new("ShaderNodeMath"); sn2.operation = "SINE"; nt.links.new(m3.outputs[0], sn2.inputs[0])
        bs = N.new("ShaderNodeBump"); bs.inputs["Strength"].default_value = spiral[2]; bs.inputs["Distance"].default_value = .02; nt.links.new(sn2.outputs[0], bs.inputs["Height"]); nt.links.new(bs.outputs["Normal"], b.inputs["Normal"])
    if ribs:
        sp_ = N.new("ShaderNodeSeparateXYZ"); nt.links.new(coord.outputs["Object"], sp_.inputs["Vector"])
        at = N.new("ShaderNodeMath"); at.operation = "ARCTAN2"; nt.links.new(sp_.outputs["Y"], at.inputs[0]); nt.links.new(sp_.outputs["X"], at.inputs[1])
        ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = ribs; nt.links.new(at.outputs[0], ml.inputs[0])
        sn = N.new("ShaderNodeMath"); sn.operation = "SINE"; nt.links.new(ml.outputs[0], sn.inputs[0])
        br_ = N.new("ShaderNodeBump"); br_.inputs["Strength"].default_value = .6; br_.inputs["Distance"].default_value = .02; nt.links.new(sn.outputs[0], br_.inputs["Height"]); nt.links.new(br_.outputs["Normal"], b.inputs["Normal"])
    if tex:
        sep = N.new("ShaderNodeSeparateXYZ"); nt.links.new(coord.outputs["Object"], sep.inputs["Vector"])
        mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; nt.links.new(sep.outputs["X"], mx.inputs[0]); mx.inputs[1].default_value = uvscale; mx.inputs[2].default_value = .5
        mz = N.new("ShaderNodeMath"); mz.operation = "MULTIPLY_ADD"; nt.links.new(sep.outputs["Z"], mz.inputs[0]); mz.inputs[1].default_value = uvscale; mz.inputs[2].default_value = .5
        cb = N.new("ShaderNodeCombineXYZ"); uo, vo = (mx.outputs[0], mz.outputs[0])
        if atlas: uo, vo = atlas_uv(nt, uo, vo, idx_out)
        nt.links.new(uo, cb.inputs["X"]); nt.links.new(vo, cb.inputs["Y"])
        img = N.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(tex); img.extension = "CLIP"; nt.links.new(cb.outputs["Vector"], img.inputs["Vector"])
        fr = N.new("ShaderNodeMath"); fr.operation = "LESS_THAN"; nt.links.new(sep.outputs["Y"], fr.inputs[0]); fr.inputs[1].default_value = 0.0
        fa = N.new("ShaderNodeMath"); fa.operation = "MULTIPLY"; nt.links.new(img.outputs["Alpha"], fa.inputs[0]); nt.links.new(fr.outputs[0], fa.inputs[1])
        mf = N.new("ShaderNodeMix"); mf.data_type = "RGBA"; mf.inputs["A"].default_value = (*col, 1); (nt.links.new(ring_out, mf.inputs["A"]) if ring_out else None); nt.links.new(fa.outputs[0], mf.inputs["Factor"]); nt.links.new(img.outputs["Color"], mf.inputs["B"])
        last = mf.outputs["Result"]
        if mouth_tex:   # lớp khẩu hình: ô theo thuộc tính ["mouth"] (0..7), chỉ hiện khi ["talk"] = 1
            mi = N.new("ShaderNodeAttribute"); mi.attribute_type = "OBJECT"; mi.attribute_name = '["mouth"]'; mi.name = "mouth_idx"
            tk = N.new("ShaderNodeAttribute"); tk.attribute_type = "OBJECT"; tk.attribute_name = '["talk"]'; tk.name = "talk_flag"
            uo2, vo2 = atlas_uv(nt, mx.outputs[0], mz.outputs[0], mi.outputs["Fac"], 4, 2); cb2 = N.new("ShaderNodeCombineXYZ"); nt.links.new(uo2, cb2.inputs["X"]); nt.links.new(vo2, cb2.inputs["Y"])
            im2 = N.new("ShaderNodeTexImage"); im2.image = bpy.data.images.load(mouth_tex); im2.extension = "CLIP"; nt.links.new(cb2.outputs["Vector"], im2.inputs["Vector"])
            f1 = N.new("ShaderNodeMath"); f1.operation = "MULTIPLY"; nt.links.new(im2.outputs["Alpha"], f1.inputs[0]); nt.links.new(fr.outputs[0], f1.inputs[1])
            f2 = N.new("ShaderNodeMath"); f2.operation = "MULTIPLY"; nt.links.new(f1.outputs[0], f2.inputs[0]); nt.links.new(tk.outputs["Fac"], f2.inputs[1])
            mm2 = N.new("ShaderNodeMix"); mm2.data_type = "RGBA"; nt.links.new(last, mm2.inputs["A"]); nt.links.new(im2.outputs["Color"], mm2.inputs["B"]); nt.links.new(f2.outputs[0], mm2.inputs["Factor"]); last = mm2.outputs["Result"]
        nt.links.new(last, b.inputs["Base Color"])
    return m


def torus(name, major, minor, loc, rot=(0, 0, 0), mat=None, scale=(1, 1, 1), ol=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=56, minor_segments=16, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = scale; sbl.smooth(o)
    if mat: o.data.materials.append(mat)
    if ol: sbl.outline(o, ol)
    return o


def shoe_dome(name, wid, ln, h, loc, yaw_deg, mat, taper=.42):
    """Giày: nửa quả trứng, đáy phẳng, mũi thon (mũi hướng -Y trước khi xoay)."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=40, ring_count=20, location=(0, 0, 0)); o = bpy.context.active_object; o.name = name
    bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts:
        if v.co.y < 0: v.co.x *= 1 - taper * (-v.co.y)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-5], context="VERTS")
    bd = [e for e in bm.edges if e.is_boundary]
    if bd: bmesh.ops.triangle_fill(bm, use_beauty=True, edges=bd)
    bm.to_mesh(o.data); bm.free(); o.scale = (wid, ln, h); o.location = loc; o.rotation_euler[2] = math.radians(yaw_deg); sbl.smooth(o); o.data.materials.append(mat); return o

def blob_shadow(name, loc, w, h):
    if CYC: return None   # Cycles: bóng thật từ sàn bắt bóng
    """Bóng đổ mềm dưới chân (đĩa elip gradient) — mẫu có bóng xám nhạt dưới chân."""
    pth = ROOT / "episodes/weird-town/tex/_blob.png"   # tạo sẵn bằng PIL ngoài Blender (Blender không có PIL)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(loc[0], loc[1], .002)); o = bpy.context.active_object; o.name = name; o.scale = (w, h, 1)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes
    out = N.new("ShaderNodeOutputMaterial"); img = N.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(str(pth)); img.extension = "CLIP"
    em = N.new("ShaderNodeEmission"); tr = N.new("ShaderNodeBsdfTransparent"); mix = N.new("ShaderNodeMixShader")
    nt.links.new(img.outputs["Color"], em.inputs["Color"]); nt.links.new(img.outputs["Alpha"], mix.inputs["Fac"]); nt.links.new(tr.outputs["BSDF"], mix.inputs[1]); nt.links.new(em.outputs["Emission"], mix.inputs[2]); nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    o.data.materials.append(m); o.visible_shadow = False; return o

def toon(name, col, **kw): return clay(name, tuple(c ** 1.6 for c in col))   # màu cũ chỉnh cho toon → hạ để ra đúng độ đậm khi có ánh sáng thật


def add(parts, o, mat=None, ol=None):
    if mat is not None:
        o.data.materials.clear(); o.data.materials.append(mat)
    if ol: sbl.outline(o, ol)
    parts.append(o); return o


def star(name, r, loc, mat, thick=.01):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    pts = [(r * (1 if i % 2 == 0 else .45) * math.sin(math.radians(i * 36)), 0, r * (1 if i % 2 == 0 else .45) * math.cos(math.radians(i * 36))) for i in range(10)]
    vs = [bm.verts.new(p) for p in pts]; f = bm.faces.new(vs); res = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [x for x in res["geom"] if isinstance(x, bmesh.types.BMVert)]: v.co.y -= thick
    bm.normal_update(); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc; o.data.materials.append(mat); return o


def squash(o, s): o.scale = s; return o


class Rig:
    """Khung chung: gốc (Empty) ở sàn dưới chân; head_c/torso... theo tỉ lệ mẫu (tổng ≈ 2.9 D)."""
    def __init__(s, name, loc, yaw, leg=1.5, torso_w=.62, torso_h=.66, head_dz=.44):
        s.name = name; s.parts = []; s.loc = Vector(loc); s.yaw = yaw
        s.floor = 0.0; s.leg = leg * D; s.tw = torso_w * D; s.th = torso_h * D
        s.torso_c = Vector((0, 0, s.leg + s.th / 2 - .02 * D)); s.head_c = Vector((0, 0, s.leg + s.th + head_dz * D - .08 * D))
        s.root = bpy.data.objects.new(name + "_root", None); bpy.context.collection.objects.link(s.root)
    def limbs(s, sh_z=.28, sx_k=None, arm_len=1.05, arm_pose="rest", lw=.034, hand_r=.095, shoe=(.17, .30, .09), arm_pts=None, leg_spread=.20, hands=True):
        sy = s.torso_c.z + s.th * sh_z; sx = (sx_k * D) if sx_k else s.tw / 2 * .94; L = arm_len * D; lb = s.leg
        col = (*BLACK,)
        rest = dict(l=[(-.06 * D, 0, -.30 * L), (-.10 * D, 0, -.70 * L), (-.12 * D, -.02 * D, -L)], r=[(.06 * D, 0, -.30 * L), (.10 * D, 0, -.70 * L), (.12 * D, -.02 * D, -L)])
        arm = arm_pts or rest
        for k, sg in (("l", -1), ("r", 1)):
            a0 = Vector((sg * sx, 0, sy)); pts = [tuple(a0)] + [tuple(a0 + Vector(p)) for p in arm[k]]
            o = sbl.curve_line(f"{s.name}_arm_{k}", pts, D * lw, color=col); o.data.materials.clear(); o.data.materials.append(blk()); s.parts.append(o)
            if hands:
                h = sbl.sphere(f"{s.name}_hand_{k}", hand_r * D, pts[-1]); h.data.materials.append(blk()); s.parts.append(h)
        for k, sg in (("l", -1), ("r", 1)):
            x = sg * leg_spread * D * 1.0; a0 = Vector((x, 0, s.leg + .03 * D)); b = Vector((x * 1.05, 0, .06 * D))
            o = sbl.curve_line(f"{s.name}_leg_{k}", [tuple(a0), tuple((a0 + b) / 2), tuple(b)], D * lw * 1.1, color=col); o.data.materials.clear(); o.data.materials.append(blk()); s.parts.append(o)
            sh = sbl.sphere(f"{s.name}_shoe_{k}", shoe[0] * D, (x * 1.05, -shoe[1] * D * .45, shoe[2] * D), (1.0, shoe[1] / shoe[0], shoe[2] / shoe[0])); sh.data.materials.append(blk()); sh.rotation_euler[2] = math.radians(sg * 14); s.parts.append(sh)
    def limbs_ref(s, torso_x=0.0, sh_x=(.17, .16), sh_z=.43, arms=None, legs=None, shoes=None, lw=.030, aw=.042, hand=(.10, .95, 1.15), shoe_dim=(.17, .10, .13), yaw=80, hand_k=None):
        """Tay/chân theo số đo từ mẫu (đơn vị D). arms: {'l':[điểm tương đối so với vai...], 'r':[...]}; legs: {'l':(x_trên,x_dưới),'r':(...)}; shoes: {'l':x_tâm,'r':x_tâm}."""
        sy = s.torso_c.z + s.th * sh_z; col = (*BLACK,)
        for k, sg, sxk in (("l", -1, sh_x[0]), ("r", 1, sh_x[1])):
            a0 = Vector((torso_x * D + sg * sxk * D, 0, sy)); pts = [tuple(a0)] + [tuple(a0 + Vector((p[0] * D, p[1] * D, p[2] * D))) for p in arms[k]]
            o = sbl.curve_line(f"{s.name}_arm_{k}", pts, D * aw, color=col); o.data.materials.clear(); o.data.materials.append(blk()); s.parts.append(o)
            h = sbl.sphere(f"{s.name}_hand_{k}", hand[0] * D, pts[-1], (1, hand[1], hand[2])); h.data.materials.append(blk()); s.parts.append(h)
        for k, sg in (("l", -1), ("r", 1)):
            xt, xb = legs[k]; a0 = Vector(((torso_x + xt) * D, 0, s.leg + .03 * D)); b = Vector(((torso_x + xb) * D, 0, .05 * D)); mid = (a0 + b) / 2
            o = sbl.curve_line(f"{s.name}_leg_{k}", [tuple(a0), tuple(mid), tuple(b)], D * lw, color=col); o.data.materials.clear(); o.data.materials.append(blk()); s.parts.append(o)
            sx_ = (torso_x + shoes[k]) * D
            sh = shoe_dome(f"{s.name}_shoe_{k}", shoe_dim[1] * D, shoe_dim[0] * D, shoe_dim[2] * D, (sx_, -.02 * D, 0.0), sg * yaw, blk()); s.parts.append(sh)
    def finish(s):
        for o in s.parts: o.parent = s.root
        s.root.location = s.loc; s.root.rotation_euler = (0, 0, s.yaw); return s


def head_sphere(r, name, tex, parts, loc, ring=None, ring_off=None):
    h = sbl.sphere(name + "_head", r, tuple(loc)); h.data.materials.append(clay(name + "_skin", (.91, .87, .91), rough=.55, tex=(str(TEX / f"{name}-atlas.png") if ATLAS else tex), uvscale=.390625 / r, bump=.004, sss=.18, ring=ring, atlas=ATLAS, ring_off=ring_off, mouth_tex=(str(TEX / f"{name}-mouth-atlas.png") if ATLAS else None))); sbl.outline(h, D * .012); parts.append(h); return h


# ------------------------------------------------------------------ BOB (số đo từ bảng mẫu, đơn vị D = đường kính đầu: thân hình thang đáy .44 đỉnh .30 cao .59; chân .98; tay dày .07; chân dày .05; tổng ≈ 2.58 D)
def bob(loc=(0, 0, 0), yaw=0, emo="normal"):
    s = Rig("bob", loc, yaw, leg=(.98 if POSE == "hero" else .67), torso_w=(.44 if POSE == "hero" else .47), torso_h=(.59 if POSE == "hero" else .67), head_dz=.56); R = D / 2; P = s.parts
    s.head_c.x = (-.03 * D if POSE == "hero" else 0.0); hc = s.head_c; tc = s.torso_c
    head_sphere(R, "bob", T("bob", emo), P, hc)
    blue = toon("bob_blue", (.045, .24, .86)); deep = toon("bob_deep", (.0, .05, .42)); dark = toon("bob_dark", (.03, .03, .05)); gold = toon("bob_gold", (1, .78, .08)); lite = toon("bob_lite", (.20, .40, .95))
    # thân hình thang (đỉnh hẹp, đáy rộng, đáy bo tròn)
    bpy.ops.mesh.primitive_cone_add(radius1=.22 * D if POSE == "hero" else .235 * D, radius2=.15 * D if POSE == "hero" else .215 * D, depth=s.th, vertices=64, location=tuple(tc)); t = bpy.context.active_object; t.name = "bob_torso"; t.scale = (1, .62, 1)
    bv = t.modifiers.new("bv", "BEVEL"); bv.width = .05 * D; bv.segments = 6; bv.limit_method = "ANGLE"; bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier="bv"); sbl.smooth(t); add(P, t, blue, D * .014)
    ty = -(.22 if POSE == "hero" else .235) * D * .62; top_z = tc.z + s.th / 2
    # nón: vòm cao + dải đen + lưỡi trai (đo từ mẫu: vòm rộng .96 D, dịch trái .065 D)
    cx = hc.x - (.13 * R if POSE == "hero" else 0.0)
    if POSE == "hero": dome = sbl.sphere("bob_cap", R * .98, (cx, hc.y + R * .02, hc.z + R * .86), (1, 1.04, .56)); add(P, dome, toon("bob_capm", (.045, .24, .86)), D * .014)
    else: dome = cap_shell("bob_cap", 1.0, 0.0, (R * 1.04, R * 1.08, R * .62), (cx, hc.y + R * .02, hc.z + R * .77), toon("bob_capm", (.045, .24, .86)), D * .014); P.append(dome)
    band = sbl.cyl("bob_capband", R * (.97 if POSE == "hero" else .90), R * (.34 if POSE == "hero" else .30), (cx, hc.y + R * .02, hc.z + R * (.70 if POSE == "hero" else .56)), mat=dark, v=64); band.scale = (1, 1.04, 1); sbl.outline(band, D * .008); P.append(band)
    visor = sbl.cyl("bob_visor", R * .96, R * .07, (cx + R * .04, hc.y - R * .42, hc.z + R * (.50 if POSE == "hero" else .40)), (math.radians(-9), 0, 0), mat=dark, v=64); visor.scale = (.92, .62, 1); P.append(visor)
    st = star("bob_star", R * .20, (hc.x + (.25 * R if POSE == "hero" else 0.0), hc.y - R * .90, hc.z + R * (1.04 if POSE == "hero" else 1.02)), gold, .03); st.rotation_euler[0] = math.radians(-32); P.append(st)
    for nm, (bx, by) in ((("l", (-.54, -.84)), ("r", (.70, -.55))) if POSE == "hero" else (("l", (-.88, -.30)), ("r", (.88, -.30)))): add(P, sbl.sphere(f"bob_capbtn{nm}", R * .07, (hc.x + bx * R, hc.y + by * R, hc.z + R * (.68 if POSE == "hero" else .55))), gold)
    # đai + khoá vàng (đo: đai dày .085, cách đỉnh thân .48 D; khoá .115×.09 lệch phải .05 D)
    bz = top_z - .48 * D
    belt = sbl.cyl("bob_belt", (.205 if POSE == "hero" else .243) * D, .085 * D, (0, 0, bz), mat=dark, v=64); belt.scale = (1, .66, 1); sbl.outline(belt, D * .006); P.append(belt)
    P.append(sbl.box("bob_buckle", (D * .115, D * .02, D * .09), (.05 * D, -(.205 if POSE == "hero" else .243) * D * .66 - D * .008, bz), mat=gold))
    # cổ áo (hai cánh xanh đậm), túi ngực trái, huy hiệu phải, đường giữa + cúc
    for k in (-1, 1): P.append(sbl.box(f"bob_collar{k}", (D * .11, D * .014, D * .075), (k * D * .075 + .01 * D, ty * .62 - D * .002, top_z - .03 * D), (0, math.radians(-k * 28), 0), mat=deep))
    P.append(sbl.box("bob_pocket", (D * .10, D * .008, D * .09), (-.067 * D, ty * .85 - D * .004, top_z - .19 * D), mat=deep))
    P.append(sbl.box("bob_flap", (D * .105, D * .010, D * .018), (-.067 * D, ty * .85 - D * .006, top_z - .155 * D), mat=deep))
    P.append(star("bob_badge", D * .05, (.115 * D, ty * .86 - D * .004, top_z - .16 * D), gold, .01))
    P.append(sbl.box("bob_seam", (D * .008, D * .006, s.th * .93), (.04 * D, ty * .93, tc.z - s.th * .02), mat=deep))
    for j in range(3): b_ = sbl.sphere(f"bob_btn{j}", D * .010, (.04 * D, ty * .93 - D * .004, top_z - D * (.18 + .10 * j)), seg=10); b_.data.materials.append(lite); P.append(b_)
    if POSE == "hero":
        s.limbs_ref(sh_x=(.17, .16), sh_z=.43, lw=.030, aw=.042, hand=(.10, .95, 1.15), shoe_dim=(.17, .10, .13), yaw=80,
                    arms=dict(l=[(-.17, 0, -.10), (-.34, -.01, -.22), (-.28, -.02, -.33), (-.18, -.04, -.43)], r=[(.04, 0, -.18), (.12, 0, -.40), (.19, -.01, -.58), (.22, -.02, -.66)]),
                    legs=dict(l=(-.11, -.27), r=(.074, .12)), shoes=dict(l=-.37, r=.24))
    else:
        s.limbs_ref(sh_x=(.26, .26), sh_z=.43, lw=.050, aw=.062, hand=(.115, .95, 1.0), shoe_dim=(.15, .105, .16), yaw=14,
                    arms=dict(l=[(-.10, 0, -.14), (-.20, -.01, -.32), (-.17, -.02, -.50), (-.11, -.03, -.62)], r=[(.10, 0, -.14), (.20, -.01, -.32), (.17, -.02, -.50), (.11, -.03, -.62)]),
                    legs=dict(l=(-.12, -.14), r=(.12, .14)), shoes=dict(l=-.20, r=.20))
    if POSE == "turn":
        for sg in (-1, 1):
            sl = sbl.cyl(f"bob_sleeve{sg}", .085 * D, .20 * D, (sg * .31 * D, 0, tc.z + s.th * .5 - .12 * D), (0, math.radians(sg * 28), 0), mat=blue, v=40); sbl.outline(sl, D * .010); P.append(sl)
    for o in P:
        if o.name == "bob_head":
            for m in list(o.modifiers):
                if m.type == "SOLIDIFY": m.thickness = D * .03
    return s.finish()


# ------------------------------------------------------------------ SHADOW
def shadow(loc=(0, 0, 0), yaw=0, emo="normal"):
    s = Rig("shadow", loc, yaw, leg=1.10, torso_w=.62, torso_h=.74, head_dz=.50); R = D / 2; P = s.parts; hc = s.head_c
    head_sphere(R, "shadow", T("shadow", emo), P, hc)
    hood = toon("sh_hood", (.12, .11, .15), shadow=(.04, .04, .06), mid=(.08, .075, .10)); bean = toon("sh_bean", (.08, .07, .10), shadow=(.03, .03, .045), mid=(.055, .05, .07))
    t = sbl.pill("shadow_torso", s.tw / 2, s.th, tuple(s.torso_c)); t.scale = (1, .78, 1); add(P, t, hood, D * .012)
    dome = sbl.sphere("shadow_beanie", R * 1.10, (hc.x, hc.y + R * .02, hc.z + R * .74), (1, 1.02, .56)); add(P, dome, bean, D * .014)
    cuff = sbl.cyl("shadow_cuff", R * 1.075, R * .40, (hc.x, hc.y + R * .02, hc.z + R * .50), mat=bean, v=64); sbl.outline(cuff, D * .012); P.append(cuff)
    for i in range(-9, 10):
        a = math.radians(i * 9.5); g = sbl.box(f"shadow_rib{i}", (D * .010, D * .016, R * .40), (hc.x + R * 1.09 * math.sin(a), hc.y + R * .02 - R * 1.09 * math.cos(a), hc.z + R * .50), (0, 0, -a), mat=toon("sh_rib", (.03, .028, .04))); P.append(g)
    P.append(sbl.box("shadow_pocket", (s.tw * .62, D * .012, s.th * .26), (0, -s.tw / 2 * .78 - D * .004, s.torso_c.z - s.th * .22), mat=toon("sh_pk", (.07, .065, .09))))
    for k in (-1, 1): P.append(sbl.box(f"shadow_cord{k}", (D * .012, D * .012, s.th * .22), (k * D * .06, -s.tw / 2 * .78 - D * .004, s.torso_c.z + s.th * .32), mat=toon("sh_cord", (.2, .19, .24))))
    hh = s.torso_c.z + s.th * .40
    s.limbs(sh_z=.40, sx_k=.28, lw=.031, hand_r=.10, shoe=(.17, .24, .08), leg_spread=.17,
            arm_pts=dict(l=[(-.10 * D, 0, -.06 * D), (-.14 * D, -.10 * D, .12 * D), (-.02 * D, -.20 * D, .10 * D)], r=[(.02 * D, 0, -.22 * D), (.07 * D, 0, -.46 * D), (.11 * D, -.02 * D, -.64 * D)]))
    hand = Vector((-.30 * D, -.20 * D, hh + .10 * D))
    bag = sbl.sphere("shadow_bag", D * .30, (hand.x - .20 * D, hand.y + .10 * D, hand.z - .28 * D), (1, .9, 1.1)); bag.data.materials.append(clay("bag", (.80, .62, .36), rough=.7, tex=str(TEX / "dollar.png"), uvscale=.390625 / (D * .30), bump=.06, coat=.02)); sbl.outline(bag, D * .012); P.append(bag)
    P.append(sbl.cyl("shadow_bagneck", D * .07, D * .12, (hand.x - .06 * D, hand.y + .04 * D, hand.z - .02 * D), mat=toon("bagn", (.70, .57, .35))))
    # ---- chi tiết nhỏ (Shadow): mũ trùm quanh cổ, dây rút, đường viền túi, gấu áo gân, nút thắt miệng bao
    ty = -s.tw / 2 * .78; tc = s.torso_c
    P.append(torus("shadow_hoodring", R * .62, R * .17, (0, 0, tc.z + s.th * .44), mat=hood, scale=(1, .85, .85), ol=D * .008))
    for k in (-1, 1):
        P.append(sbl.cyl(f"shadow_string{k}", D * .008, s.th * .30, (k * D * .075, ty - D * .006, tc.z + s.th * .27), mat=toon("sh_str", (.45, .43, .50))))
        e = sbl.sphere(f"shadow_stringtip{k}", D * .022, (k * D * .075, ty - D * .006, tc.z + s.th * .11)); e.data.materials.append(toon("sh_str2", (.55, .53, .60))); P.append(e)
    for k in (-1, 1): P.append(sbl.box(f"shadow_seam{k}", (D * .010, D * .010, s.th * .24), (k * s.tw * .27, ty - D * .006, tc.z - s.th * .20), (0, 0, math.radians(k * 18)), mat=toon("sh_seam", (.02, .02, .03))))
    hm = sbl.cyl("shadow_hem", s.tw / 2 * 1.02, D * .09, (0, 0, tc.z - s.th * .46), mat=bean); hm.scale = (1, .78, 1); P.append(hm)
    for k in (-1, 1): P.append(torus(f"shadow_cuff{k}", D * .045, D * .016, (k * (s.tw / 2 * .94 + .02 * D), 0, tc.z + s.th * .40 - .30 * D), (0, math.radians(90), 0), mat=bean))
    nk = Vector((hand.x - .06 * D, hand.y + .04 * D, hand.z - .02 * D))
    P.append(torus("shadow_bagrope", D * .075, D * .02, (nk.x, nk.y, nk.z - .03 * D), mat=toon("rope", (.30, .22, .12))))
    for k in (-1, 1): e = sbl.sphere(f"shadow_bagknot{k}", D * .04, (nk.x + k * D * .05, nk.y - D * .05, nk.z - .03 * D), (1, 1, 1.4)); e.data.materials.append(toon("rope2", (.30, .22, .12))); P.append(e)
    return s.finish()


# ------------------------------------------------------------------ MR. GRUMPY
def grumpy(loc=(0, 0, 0), yaw=0, emo="normal"):
    s = Rig("grumpy", loc, yaw, leg=1.05, torso_w=.60, torso_h=.78, head_dz=.52); R = D / 2; P = s.parts; hc = s.head_c
    head_sphere(R, "grumpy", T("grumpy", emo), P, hc)
    tan = toon("g_tan", (.86, .66, .42), shadow=(.45, .32, .20), mid=(.68, .50, .32)); red = toon("g_red", (.50, .06, .09), shadow=(.28, .04, .07), mid=(.46, .07, .10)); brown = toon("g_brown", (.42, .22, .13), shadow=(.18, .09, .06), mid=(.30, .15, .09))
    t = sbl.pill("grumpy_torso", s.tw / 2, s.th, tuple(s.torso_c)); t.scale = (1, .75, 1); add(P, t, tan, D * .012)
    bpy.ops.mesh.primitive_cone_add(radius1=s.tw * .72, radius2=s.tw * .34, depth=s.th * .92, vertices=40, location=(0, -s.tw * .10, s.torso_c.z - s.th * .08)); ap = bpy.context.active_object; ap.name = "grumpy_apron"; ap.scale = (1, .42, 1); sbl.smooth(ap); add(P, ap, red, D * .012)
    P.append(sbl.box("grumpy_pocket", (s.tw * .62, D * .012, s.th * .26), (0, -s.tw * .10 - s.tw * .40, s.torso_c.z - s.th * .28), mat=toon("g_pk", (.52, .08, .11))))
    for k in (-1, 1): P.append(sbl.box(f"grumpy_strap{k}", (D * .045, D * .014, s.th * .40), (k * s.tw * .20, -s.tw * .30, s.torso_c.z + s.th * .28), (0, 0, math.radians(-k * 6)), mat=red))
    for i, (dx, dz, rr, sc) in enumerate([(0, .92, .62, (1.35, 1.1, .55)), (-.30, .96, .42, (1.2, 1, .7)), (.34, .90, .44, (1.2, 1, .7)), (-.08, 1.12, .34, (1.2, 1, .7)), (.14, 1.16, .26, (1.2, 1, .7)), (-.62, .78, .32, (1, 1, 1)), (.66, .74, .30, (1, 1, 1))]):
        h = sbl.sphere(f"grumpy_hair{i}", R * rr, (hc.x + R * dx, hc.y - R * .06, hc.z + R * dz), sc); add(P, h, brown, D * .010)
    for k in (-1, 1):
        P.append(sbl.cyl(f"grumpy_sleeve{k}", D * .085, D * .12, (k * D * .27, 0, s.torso_c.z + s.th * .32), (0, math.radians(90), math.radians(k * 15)), mat=tan))
    s.limbs(sh_z=.40, sx_k=.27, lw=.031, hand_r=.10, shoe=(.17, .24, .08), leg_spread=.16,
            arm_pts=dict(l=[(.00 * D, -.10 * D, -.14 * D), (.12 * D, -.24 * D, -.22 * D), (.30 * D, -.28 * D, -.20 * D)], r=[(.00 * D, -.10 * D, -.18 * D), (-.14 * D, -.26 * D, -.26 * D), (-.34 * D, -.30 * D, -.24 * D)]))
    # ---- chi tiết nhỏ (Grumpy): tóc xoáy kem nhiều tầng, cổ áo, viền gấu tạp dề, khung túi, cúc cổ
    tc = s.torso_c; ty = -s.tw / 2 * .75
    for nm, (mj, mn, dz) in {"a": (.70, .19, .80), "b": (.50, .16, .97), "c": (.30, .12, 1.10)}.items():
        P.append(torus(f"grumpy_swirl{nm}", R * mj, R * mn, (hc.x, hc.y - R * .04, hc.z + R * dz), (math.radians(-6), math.radians(4), 0), mat=brown, scale=(1.1, 1, 1), ol=D * .006))
    tip = sbl.sphere("grumpy_curl", R * .17, (hc.x + R * .06, hc.y - R * .08, hc.z + R * 1.22), (1.2, 1, .9)); add(P, tip, brown, D * .006)
    for k in (-1, 1):
        P.append(sbl.box(f"grumpy_collar{k}", (D * .12, D * .016, D * .09), (k * D * .10, ty - D * .004, tc.z + s.th * .46), (0, math.radians(k * 20), math.radians(-k * 32)), mat=toon("g_col", (.92, .72, .46))))
    hem = torus("grumpy_aphem", s.tw * .72, D * .012, (0, -s.tw * .10, tc.z - s.th * .53), mat=toon("g_hem", (.38, .04, .06)), scale=(1, .42, 1)); P.append(hem)
    P.append(sbl.box("grumpy_pkframe", (s.tw * .66, D * .008, s.th * .29), (0, -s.tw * .10 - s.tw * .395, tc.z - s.th * .28), mat=toon("g_pkf", (.36, .04, .06))))
    for k in (-1, 1):
        b = sbl.sphere(f"grumpy_apbtn{k}", D * .02, (k * s.tw * .20, -s.tw * .31, tc.z + s.th * .46), seg=12); b.data.materials.append(toon("g_gold", (.9, .7, .2))); P.append(b)
    return s.finish()


# ------------------------------------------------------------------ BEEP
def beep(loc=(0, 0, 0), yaw=0, emo="normal"):
    s = Rig("beep", loc, yaw, leg=1.12, torso_w=.58, torso_h=.60, head_dz=.52); P = s.parts; hc = s.head_c
    yel = toon("b_y", (.99, .60, .03), shadow=(.60, .30, .03), mid=(.85, .52, .04)); org = toon("b_o", (.96, .45, .08), shadow=(.55, .20, .03), mid=(.80, .34, .05))
    hw, hh, hd = D * 1.34, D * .92, D * 1.0
    head = sbl.box("beep_head", (hw, hd, hh), tuple(hc)); bv = head.modifiers.new("bv", "BEVEL"); bv.width = D * .32; bv.segments = 10; bpy.context.view_layer.objects.active = head; bpy.ops.object.modifier_apply(modifier="bv"); sbl.smooth(head); add(P, head, yel, D * .012)
    scr = sbl.box("beep_screen", (hw * .88, D * .02, hh * .72), (hc.x, hc.y - hd / 2 - D * .002, hc.z + hh * .02)); mm = scr.modifiers.new("bv", "BEVEL"); mm.width = D * .14; mm.segments = 8; bpy.context.view_layer.objects.active = scr; bpy.ops.object.modifier_apply(modifier="bv")
    scr.data.materials.append(screen_mat(str(TEX / "beep-atlas.png") if ATLAS else T("beep", emo), atlas=ATLAS)); uv_front(scr); P.append(scr)
    for k in (-1, 1): e = sbl.cyl(f"beep_ear{k}", D * .27, D * .14, (hc.x + k * (hw / 2 + D * .02), hc.y, hc.z - D * .02), (0, math.radians(90), 0), mat=org, v=48); sbl.outline(e, D * .010); P.append(e)
    P.append(sbl.cyl("beep_ant", D * .03, D * .32, (hc.x, hc.y, hc.z + hh / 2 + D * .14), mat=blk()))
    ball = sbl.sphere("beep_ball", D * .11, (hc.x, hc.y, hc.z + hh / 2 + D * .33)); add(P, ball, yel, D * .008)
    t = sbl.box("beep_torso", (s.tw * 1.0, s.tw * .85, s.th), tuple(s.torso_c)); bv = t.modifiers.new("bv", "BEVEL"); bv.width = D * .16; bv.segments = 8; bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier="bv"); sbl.smooth(t); add(P, t, yel, D * .012)
    P.append(sbl.box("beep_light", (D * .20, D * .02, D * .09), (0, -s.tw * .425 - D * .004, s.torso_c.z + s.th * .10), mat=sbl.mat_pbr("cy", (.35, .88, 1), rough=.3, emit=(.35, .88, 1), emit_k=3)))
    s.limbs(sh_z=.30, sx_k=.34, arm_len=.95, lw=.034, hand_r=.11, shoe=(.20, .26, .10), leg_spread=.17,
            arm_pts=dict(l=[(-.08 * D, 0, -.14 * D), (-.14 * D, 0, -.32 * D), (-.06 * D, -.03 * D, -.50 * D)], r=[(.10 * D, 0, -.16 * D), (.20 * D, 0, -.30 * D), (.22 * D, -.03 * D, -.10 * D)]))
    # ---- chi tiết nhỏ (Beep): cổ, vòng tai, đế ăng-ten, ổ đèn ngực, nút, dải eo, khớp vai
    tc = s.torso_c; dk = blk()
    P.append(sbl.cyl("beep_neck", D * .11, D * .16, (0, 0, (hc.z - hh / 2 + tc.z + s.th / 2) / 2), mat=dk))
    for k in (-1, 1):
        r_ = sbl.cyl(f"beep_earring{k}", D * .30, D * .06, (hc.x + k * (hw / 2 + D * .10), hc.y, hc.z - D * .02), (0, math.radians(90), 0), mat=toon("b_ring", (.12, .10, .12)), v=48); P.append(r_)
        c_ = sbl.cyl(f"beep_earcap{k}", D * .15, D * .02, (hc.x + k * (hw / 2 + D * .135), hc.y, hc.z - D * .02), (0, math.radians(90), 0), mat=toon("b_cap", (.98, .62, .22)), v=40); P.append(c_)
    P.append(sbl.cyl("beep_antbase", D * .07, D * .04, (hc.x, hc.y, hc.z + hh / 2 + D * .005), mat=toon("b_ab", (.12, .10, .12))))
    P.append(sbl.box("beep_lighthouse", (D * .26, D * .014, D * .13), (0, -s.tw * .425 - D * .001, tc.z + s.th * .10), mat=toon("b_lh", (.10, .09, .11))))
    for j, col in enumerate(((.98, .45, .10), (.9, .9, .9))):
        b = sbl.sphere(f"beep_btn{j}", D * .024, ((-1 if j == 0 else 1) * D * .07, -s.tw * .425 - D * .004, tc.z - s.th * .18), seg=14); b.data.materials.append(toon(f"b_btn{j}", col)); P.append(b)
    P.append(sbl.box("beep_waist", (s.tw * 1.03, s.tw * .87, D * .02), (0, 0, tc.z - s.th * .36), mat=toon("b_waist", (.12, .10, .12))))
    for k in (-1, 1): P.append(sbl.cyl(f"beep_shoulder{k}", D * .075, D * .07, (k * (s.tw / 2 + D * .015), 0, tc.z + s.th * .20), (0, math.radians(90), 0), mat=dk))
    return s.finish()


def uv_front(o):
    """Ánh xạ UV toàn bộ mặt trước (-Y) của hộp màn hình theo toạ độ x,z -> 0..1."""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.verify(); xs = [v.co.x for v in bm.verts]; zs = [v.co.z for v in bm.verts]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    for f in bm.faces:
        for l in f.loops: l[uv].uv = ((l.vert.co.x - x0) / (x1 - x0), (l.vert.co.z - z0) / (z1 - z0))
    bm.to_mesh(me); bm.free()


def screen_mat(path, atlas=False):
    m = bpy.data.materials.new("beep_screen"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes
    out = N.new("ShaderNodeOutputMaterial"); img = N.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(path); img.extension = "CLIP"
    if atlas:
        iv = N.new("ShaderNodeAttribute"); iv.attribute_type = "OBJECT"; iv.attribute_name = '["face"]'; iv.name = "face_idx"; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); cb = N.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["UV"], sp.inputs["Vector"]); uo, vo = atlas_uv(nt, sp.outputs["X"], sp.outputs["Y"], iv.outputs["Fac"]); nt.links.new(uo, cb.inputs["X"]); nt.links.new(vo, cb.inputs["Y"]); nt.links.new(cb.outputs["Vector"], img.inputs["Vector"])
    base = N.new("ShaderNodeEmission"); base.inputs["Color"].default_value = (.025, .03, .04, 1); gl = N.new("ShaderNodeEmission"); mix = N.new("ShaderNodeMixShader")
    nt.links.new(img.outputs["Color"], gl.inputs["Color"]); gl.inputs["Strength"].default_value = 2.2; nt.links.new(img.outputs["Alpha"], mix.inputs["Fac"]); nt.links.new(base.outputs["Emission"], mix.inputs[1]); nt.links.new(gl.outputs["Emission"], mix.inputs[2])
    last = mix.outputs["Shader"]
    mp = TEX / "beep-mouth-atlas.png"
    if atlas and mp.exists():    # lớp khẩu hình trên màn hình: dải sáng; ô theo ["mouth"], hiện khi ["talk"] = 1
        mi = N.new("ShaderNodeAttribute"); mi.attribute_type = "OBJECT"; mi.attribute_name = '["mouth"]'; mi.name = "mouth_idx"; tk = N.new("ShaderNodeAttribute"); tk.attribute_type = "OBJECT"; tk.attribute_name = '["talk"]'; tk.name = "talk_flag"
        uo2, vo2 = atlas_uv(nt, sp.outputs["X"], sp.outputs["Y"], mi.outputs["Fac"], 4, 2); cb2 = N.new("ShaderNodeCombineXYZ"); nt.links.new(uo2, cb2.inputs["X"]); nt.links.new(vo2, cb2.inputs["Y"])
        im2 = N.new("ShaderNodeTexImage"); im2.image = bpy.data.images.load(str(mp)); im2.extension = "CLIP"; nt.links.new(cb2.outputs["Vector"], im2.inputs["Vector"])
        bw = N.new("ShaderNodeRGBToBW"); nt.links.new(im2.outputs["Color"], bw.inputs["Color"]); st = N.new("ShaderNodeMath"); st.operation = "MULTIPLY_ADD"; st.inputs[1].default_value = 1.8; st.inputs[2].default_value = 1.0; nt.links.new(bw.outputs["Val"], st.inputs[0])
        em2 = N.new("ShaderNodeEmission"); nt.links.new(im2.outputs["Color"], em2.inputs["Color"]); nt.links.new(st.outputs[0], em2.inputs["Strength"])
        f2 = N.new("ShaderNodeMath"); f2.operation = "MULTIPLY"; nt.links.new(im2.outputs["Alpha"], f2.inputs[0]); nt.links.new(tk.outputs["Fac"], f2.inputs[1])
        mix2 = N.new("ShaderNodeMixShader"); nt.links.new(f2.outputs[0], mix2.inputs["Fac"]); nt.links.new(last, mix2.inputs[1]); nt.links.new(em2.outputs["Emission"], mix2.inputs[2]); last = mix2.outputs["Shader"]
    nt.links.new(last, out.inputs["Surface"]); return m


BUILD = dict(bob=bob, shadow=shadow, grumpy=grumpy, beep=beep)


def build(name, loc=(0, 0, 0), yaw=0, emo="normal"): return BUILD[name](loc, yaw, emo)


def studio(w=640, h=900):
    sc = sbl.setup_render(w, h, samples=96); wd = sbl.world((.24, .24, .32)); nt = wd.node_tree; N = nt.nodes     # nền trắng cho máy quay, ánh sáng môi trường dịu
    lp = N.new("ShaderNodeLightPath"); bw = N.new("ShaderNodeBackground"); bw.inputs["Color"].default_value = (1, 1, 1, 1); mx = N.new("ShaderNodeMixShader"); outw = [n for n in N if n.type == "OUTPUT_WORLD"][0]; dim = [n for n in N if n.type == "BACKGROUND" and n != bw][0]
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs["Fac"]); nt.links.new(dim.outputs["Background"], mx.inputs[1]); nt.links.new(bw.outputs["Background"], mx.inputs[2]); nt.links.new(mx.outputs["Shader"], outw.inputs["Surface"])
    try: sc.eevee.use_shadows = True; sc.eevee.use_raytracing = True
    except Exception: pass
    sbl.light("AREA", (-1.8, -2.6, 2.8), 680, (1, .94, .86), 2.8, (math.radians(55), 0, math.radians(-35)))       # đèn chính lớn, ấm, bóng mềm
    sbl.light("AREA", (2.2, -1.6, 1.4), 70, (.75, .85, 1), 2.0, (math.radians(80), 0, math.radians(55)))        # đèn bù lạnh
    sbl.light("AREA", (1.2, 2.2, 2.2), 170, (1, 1, 1), 1.5, (math.radians(125), 0, math.radians(20)))            # đèn viền sau
    if CYC:
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(os.environ.get("WT_SAMPLES", "64")); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
        sc.render.film_transparent = True
        key_ = [o for o in bpy.data.objects if o.type == "LIGHT"][0]; key_.location = (-.9, -1.9, 3.6); key_.data.size = 3.6; key_.rotation_euler = (math.radians(30), 0, math.radians(-20))
        for L_ in [o for o in bpy.data.objects if o.type == "LIGHT"]: L_.data.energy *= float(os.environ.get("WT_LGAIN", "0.5"))
        wd.node_tree.nodes["Background"].inputs["Strength"].default_value = float(os.environ.get("WT_WGAIN", "0.35"))
        bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0)); fl = bpy.context.active_object; fl.name = "floor_catcher"; fl.is_shadow_catcher = True
        sc.use_nodes = True; ct = sc.node_tree; ct.nodes.clear(); rl = ct.nodes.new("CompositorNodeRLayers"); ao = ct.nodes.new("CompositorNodeAlphaOver"); co = ct.nodes.new("CompositorNodeComposite")
        ao.inputs[1].default_value = (1, 1, 1, 1); ct.links.new(rl.outputs["Image"], ao.inputs[2]); ct.links.new(ao.outputs["Image"], co.inputs["Image"])



# ======================================================================== dựng theo TOẠ ĐỘ BẢNG MẪU (sheet px -> mét): X=(x-ox)*sc, Z=(floor-y)*sc, sc = D / đường kính đầu trên sheet
def lin(r, g, b): return tuple((v / 255.0) ** 2.2 for v in (r, g, b))


REMAP = {"shadow": (720, 525, .93, .93), "grumpy": (800, 530, .82, .82), "beep": (722, 585, .47, 1.18)}   # đo từ bảng các góc nhìn (Front)


class Ch:
    def __init__(s, name, loc, yaw, sc, ox, fl):
        s.name = name; s.parts = []; s.lm = None; s.sc = sc; s.ox = ox; s.fl = fl; s.loc = Vector(loc); s.yaw = yaw
        s.root = bpy.data.objects.new(name + "_root", None); bpy.context.collection.objects.link(s.root)
    def X(s, x): return (x - s.ox) * s.sc
    def Z(s, y):
        rm = REMAP.get(s.name) if POSE == "turn" else None
        if not rm: return (s.fl - y) * s.sc
        yl, yt, kl, kt = rm      # yl: y đỉnh chân; yt: y đỉnh thân; kl, kt: hệ số co/giãn chân, thân (đo từ bảng các góc nhìn)
        if y >= yl: return (s.fl - y) * s.sc * kl
        base = (s.fl - yl) * s.sc * kl
        if y >= yt: return base + (yl - y) * s.sc * kt
        return base + (yl - yt) * s.sc * kt + (yt - y) * s.sc
    def H(s, ya, yb): return abs(s.Z(ya) - s.Z(yb))
    def V(s, x, y, dep=0.0): return Vector((s.X(x), dep * D, s.Z(y)))
    def u(s, v): return v * s.sc
    def tube(s, nm, pts, r):
        o = sbl.curve_line(f"{s.name}_{nm}", [tuple(p) for p in pts], r * D, color=(*BLACK,)); o.data.materials.clear(); o.data.materials.append(s.lm or blk()); s.parts.append(o); return o
    def fist(s, nm, loc, rx, ry, rz, rot=0):
        h = sbl.sphere(f"{s.name}_{nm}", 1.0, tuple(loc), (rx * D, ry * D, rz * D)); h.data.materials.append(s.lm or blk()); h.rotation_euler[1] = math.radians(rot); s.parts.append(h); return h
    def shoe(s, nm, x, w_half, l_half, h, yaw_deg):
        o = shoe_dome(f"{s.name}_{nm}", w_half * D, l_half * D, h * D, (s.X(x), -.02 * D, 0.0), yaw_deg, s.lm or blk()); s.parts.append(o); return o
    def finish(s):
        for o in s.parts: o.parent = s.root
        s.root.location = s.loc; s.root.rotation_euler = (0, 0, s.yaw); return s


def cap_shell(name, r, zc, scale, loc, mat, ol=None):
    """Nửa trên quả cầu (từ z=zc trở lên, đơn vị cầu đơn vị) — mũ len/vòm."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32, location=(0, 0, 0)); o = bpy.context.active_object; o.name = name
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, zc), plane_no=(0, 0, 1))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < zc - 1e-5], context="VERTS"); bm.to_mesh(o.data); bm.free()
    o.scale = scale; o.location = loc; sbl.smooth(o); o.data.materials.append(mat)
    if ol: sbl.outline(o, ol)
    return o


def band_shell(name, r, z0, z1, scale, loc, mat, back_only=True):
    """Dải quanh quả cầu (z0..z1 theo toạ độ cầu đơn vị); back_only: chỉ phần sau/bên (y > -.05) để nối liền với mặt dán phía trước."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32, location=(0, 0, 0)); o = bpy.context.active_object; o.name = name
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not (z0 <= v.co.z <= z1 and (v.co.y > -.03 or not back_only))], context="VERTS"); bm.to_mesh(o.data); bm.free()
    o.scale = scale; o.location = loc; sbl.smooth(o); o.data.materials.append(mat); return o


def meta_blob(name, elems, res=.012, mat=None):
    """Khối đất sét liền mạch từ nhiều elip (metaball -> mesh): elems = [(x,y,z, sx,sy,sz)] mét, bán kính nửa-trục."""
    mb = bpy.data.metaballs.new(name); mb.resolution = res * D; mb.render_resolution = res * D; mb.threshold = .5
    for (x, y, z, sx, sy, sz) in elems:
        el = mb.elements.new(type="ELLIPSOID"); el.co = (x, y, z); el.radius = 1.0; el.size_x, el.size_y, el.size_z = sx, sy, sz; el.stiffness = 2.0
    o = bpy.data.objects.new(name, mb); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target="MESH"); o = bpy.context.active_object; sbl.smooth(o)
    if mat: o.data.materials.append(mat)
    return o


def rbox(name, size, loc, mat, bev=.03, rot=(0, 0, 0), ol=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = bev * D; bv.segments = 6; bv.limit_method = "NONE"; bv.use_clamp_overlap = False; bpy.ops.object.modifier_apply(modifier="bv"); sbl.smooth(o); o.data.materials.append(mat)
    if ol: sbl.outline(o, ol)
    return o


# ------------------------------------------------------------------ SHADOW (đo từ mẫu; D_sheet=288, đầu tâm (215,381), sàn y=955)
def shadow(loc=(0, 0, 0), yaw=0, emo="normal"):
    s = Ch("shadow", loc, yaw, D / 288.0, 215, 955); R = D / 2; P = s.parts; hc = s.V(215, 381)
    head_sphere(R, "shadow", T("shadow", emo), P, hc, ring=(None if (emo == "laughing" and not ATLAS) else ((-.205 if POSE == "hero" else -.175) * D, .20 * D, lin(24, 20, 30))), ring_off=EMO_LIST.index("laughing"))
    s.lm = clay("sh_limb", lin(30, 25, 40), rough=.6, bump=.012)
    hood = clay("sh_hood", lin(38, 32, 50), rough=.7, bump=.22, nscale=9); dk = clay("sh_dk", lin(44, 38, 56), rough=.6, bump=.05)
    bean = clay("sh_bean", lin(46, 40, 60), rough=.65, bump=0, ribs=46, coat=.04)
    # mũ len: vòm + cuộn gập dày (đo: cuộn z +.04..+.28 D so với tâm đầu, rộng .51 D)
    dome = cap_shell("shadow_beanie", R * 1.03, .22, (R * 1.10, R * 1.13, R * 1.16), (hc.x, hc.y + R * .02, hc.z), bean, D * .012); P.append(dome)
    cuff = rbox("shadow_cuff", (1.02 * D, 1.0 * D, .25 * D), (hc.x, hc.y + R * .02, hc.z + .165 * D), bean, bev=.10, ol=D * .012)
    # cuộn bo tròn: dùng trụ để tròn theo đầu
    bpy.data.objects.remove(cuff, do_unlink=True)
    cuff = sbl.cyl("shadow_cuff", R * 1.11, .25 * D, (hc.x, hc.y + R * .02, hc.z + .165 * D), mat=bean, v=96); bv = cuff.modifiers.new("bv", "BEVEL"); bv.width = .07 * D; bv.segments = 6; bpy.context.view_layer.objects.active = cuff; bpy.ops.object.modifier_apply(modifier="bv"); sbl.smooth(cuff); sbl.outline(cuff, D * .012); P.append(cuff)
    # thân hoodie: hộp bo (rộng .42, sâu .30, cao .61) + gấu áo gân đậm
    tcx, tcy = s.X(211), 0.0; top_z, bot_z = s.Z(545), s.Z(720)
    bpy.ops.mesh.primitive_cone_add(radius1=(.255 if POSE == "turn" else .22) * D, radius2=(.205 if POSE == "turn" else .20) * D, depth=(top_z - bot_z), vertices=64, location=(tcx, tcy, (top_z + bot_z) / 2)); body = bpy.context.active_object; body.name = "shadow_torso"; body.scale = (1, .66, 1)
    bvb = body.modifiers.new("bv", "BEVEL"); bvb.width = .06 * D; bvb.segments = 6; bvb.limit_method = "ANGLE"; bpy.context.view_layer.objects.active = body; bpy.ops.object.modifier_apply(modifier="bv"); sbl.smooth(body); add(P, body, hood, D * .012)
    hem = sbl.cyl("shadow_hem", (.262 if POSE == "turn" else .225) * D, .085 * D, (tcx, tcy, bot_z + .043 * D), mat=clay("sh_hem", lin(46, 39, 58), ribs=60, bump=0), v=64); hem.scale = (1, .66, 1); sbl.outline(hem, D * .008); P.append(hem)
    hr = torus("shadow_hoodring", .16 * D, .075 * D, (s.X(220), 0, s.Z(552)), mat=hood, scale=(1, .90, .85), ol=D * .008); P.append(hr)
    for xx in (208, 247):
        P.append(sbl.cyl(f"shadow_string{xx}", .008 * D, .14 * D, (s.X(xx), -.155 * D, s.Z(586)), mat=clay("sh_str", lin(100, 94, 115)), v=10))
        e = sbl.sphere(f"shadow_tip{xx}", .018 * D, (s.X(xx), -.155 * D, s.Z(603))); e.data.materials.append(clay("sh_str2", lin(112, 106, 128))); P.append(e)
    pk = rbox("shadow_pocket", (.25 * D, .012 * D, .15 * D), (s.X(226), -.150 * D - .002 * D, s.Z(668)), clay("sh_pk", lin(64, 57, 80), bump=.05), bev=.04, ol=D * .005); P.append(pk)
    hb = sbl.sphere("shadow_hoodback", 1.0, tuple(s.V(215, 560, .15)), (.24 * D, .13 * D, .12 * D)); hb.data.materials.append(hood); sbl.outline(hb, D * .008); P.append(hb)
    if POSE == "hero":
        # tay: phải buông (nắm tay lớn), trái co lên giữ bao
        s.tube("arm_r", [s.V(268, 556, 0), s.V(288, 598, 0), s.V(303, 660, 0), s.V(310, 712, -.01)], .030)
        s.fist("hand_r", s.V(310, 738, -.01), .085, .085, .115, 0)
        s.tube("arm_l", [s.V(163, 572, -.02), s.V(130, 592, -.05), s.V(112, 612, -.07), s.V(125, 578, -.10), s.V(150, 548, -.13)], .030)
        s.fist("hand_l", s.V(152, 543, -.14), .075, .075, .08, 0)
        # chân: trái xoè ra (ngả trái), phải thẳng
        s.tube("leg_l", [s.V(183, 715, 0), s.V(150, 820, 0), s.V(126, 938, 0)], .026); s.tube("leg_r", [s.V(237, 715, 0), s.V(238, 820, 0), s.V(238, 938, 0)], .026)
        s.shoe("shoe_l", 100, .085, .135, .14, 88); s.shoe("shoe_r", 265, .090, .165, .13, 88)
        # bao tải: elip .54 x .71 D, tâm (88,625); miệng thắt ở (125,528) có dây, nút
        bagm = clay("bag", lin(206, 160, 108), rough=.75, tex=str(TEX / "dollar.png"), uvscale=.390625 / (D * .30), bump=.06, coat=.02)
        bag = sbl.sphere("shadow_bag", D * .30, tuple(s.V(88, 628, -.06)), (.90, .80, 1.18)); bag.data.materials.append(bagm); sbl.outline(bag, D * .012); P.append(bag)
        P.append(torus("shadow_bagrope", .06 * D, .018 * D, tuple(s.V(128, 534, -.10)), mat=clay("rope", lin(150, 110, 70))))
        for dx in (-1, 1):
            e = sbl.sphere(f"shadow_bagruff{dx}", .06 * D, tuple(s.V(128 + dx * 14, 520, -.10)), (1, 1, 1.4)); e.data.materials.append(clay("bagruff", lin(210, 170, 120))); P.append(e)
    else:
        for sg_, pts_ in ((1, [s.V(268, 556, 0), s.V(292, 598, 0), s.V(306, 660, 0)]), (-1, [s.V(154, 556, 0), s.V(130, 598, 0), s.V(116, 660, 0)])):
            s.tube(f"sleeve{sg_}", pts_, .078); s.parts[-1].data.materials.clear(); s.parts[-1].data.materials.append(hood)
            s.parts.append(torus(f"shadow_wrist{sg_}", .062 * D, .020 * D, tuple(pts_[-1]), (0, math.radians(sg_ * 12), 0), mat=clay("sh_wr", lin(46, 39, 58), ribs=0, bump=0)))
        s.tube("arm_r", [s.V(268, 556, 0), s.V(292, 598, 0), s.V(306, 660, 0), s.V(310, 712, -.01)], .058); s.fist("hand_r", s.V(312, 738, -.01), .115, .10, .115, 0)
        s.tube("arm_l", [s.V(154, 556, 0), s.V(130, 598, 0), s.V(116, 660, 0), s.V(112, 712, -.01)], .058); s.fist("hand_l", s.V(110, 738, -.01), .115, .10, .115, 0)
        s.tube("leg_l", [s.V(187, 715, 0), s.V(180, 820, 0), s.V(175, 938, 0)], .050); s.tube("leg_r", [s.V(235, 715, 0), s.V(242, 820, 0), s.V(247, 938, 0)], .050)
        s.shoe("shoe_l", 158, .11, .16, .16, -16); s.shoe("shoe_r", 264, .11, .16, .16, 16)
    return s.finish()


# ------------------------------------------------------------------ MR. GRUMPY (D_sheet=277, đầu tâm (208,395), sàn y=972) — viết lại lần 2 sau khi phóng to mẫu
def grumpy(loc=(0, 0, 0), yaw=0, emo="normal"):
    s = Ch("grumpy", loc, yaw, D / 277.0, 208, 972); R = D / 2; P = s.parts; hc = s.V(208, 395)
    head_sphere(R, "grumpy", T("grumpy", emo), P, hc)
    for o in P:
        if o.name == "grumpy_head":
            for m in list(o.modifiers):
                if m.type == "SOLIDIFY": m.thickness = D * .022
            o.data.materials[0] = (clay("grumpy_skin", (.84, .80, .86), rough=.6, tex=(str(TEX / "grumpy-atlas.png") if ATLAS else T("grumpy", emo)), uvscale=.390625 / R, bump=0, sss=.05, atlas=ATLAS, mouth_tex=(str(TEX / "grumpy-mouth-atlas.png") if ATLAS else None)))
    for o in P:
        if o.name == "grumpy_head":
            for m in list(o.modifiers):
                if m.type == "SOLIDIFY": m.thickness = D * .03
    brown = clay("g_brown", lin(104, 56, 42), rough=.5, bump=0, spiral=(3, 9, .9)); brown2 = clay("g_brown2", lin(104, 56, 42), rough=.5, bump=0); tan = clay("g_tan", lin(222, 158, 116), rough=.7, bump=.008); tand = clay("g_tand", lin(196, 134, 96), rough=.7, bump=.008)
    red = clay("g_red", lin(160, 36, 46), rough=.7, bump=.01); redd = clay("g_redd", lin(128, 32, 40), rough=.7, bump=.01); st = clay("g_st", lin(232, 140, 100), rough=.7, bump=0)
    dark = clay("g_neck", lin(60, 40, 58), rough=.6, bump=0); bt = clay("g_bt", lin(120, 74, 54), rough=.5, bump=0, coat=.2)
    if POSE == "hero":
        # ---- tóc xoáy: nền dẹt nghiêng + 2 lớp gờ + chóp cong + 2 cục nhỏ
        base = sbl.sphere("grumpy_hair", 1.0, tuple(s.V(180, 300, 0.0)), (.52 * D, .47 * D, .27 * D)); base.rotation_euler[1] = math.radians(14); add(P, base, brown, D * .012)
        for nm, (x, y, rx, rz) in {"b": (205, 272, .40, .13), "c": (222, 256, .30, .11)}.items():
            o = sbl.sphere(f"grumpy_hair{nm}", 1.0, tuple(s.V(x, y, -.02)), (rx * D, .30 * D, rz * D)); o.rotation_euler[1] = math.radians(14); add(P, o, brown, D * .010)
        lobe = sbl.sphere("grumpy_lobe", 1.0, tuple(s.V(96, 345, -.01)), (.13 * D, .30 * D, .20 * D)); lobe.rotation_euler[1] = math.radians(-8); add(P, lobe, brown2, D * .010)
        lobe2 = sbl.sphere("grumpy_lobe2", 1.0, tuple(s.V(128, 318, -.02)), (.20 * D, .34 * D, .15 * D)); lobe2.rotation_euler[1] = math.radians(10); add(P, lobe2, brown2, D * .010)
        tip = sbl.sphere("grumpy_tip", 1.0, tuple(s.V(256, 244, -.05)), (.075 * D, .08 * D, .11 * D)); tip.rotation_euler[1] = math.radians(-18); add(P, tip, brown, D * .010)
        for nm, (x, y, r) in {"l": (118, 287, .05), "m": (205, 246, .04)}.items(): add(P, sbl.sphere(f"grumpy_bump{nm}", r * D, tuple(s.V(x, y, -.04))), brown)
    else:   # tóc xoáy: các lớp dẹt chồng, mỗi lớp xoay + lệch dần (gờ xoắn), chóp cong, vài cục nhỏ ở mép
        for k_, (yy, rx, rz, ang, off) in enumerate(((332, .59, .17, 0, 0), (310, .54, .15, 12, .02), (290, .46, .14, 24, .04), (272, .36, .12, 40, .06), (256, .24, .10, 60, .07), (244, .12, .08, 80, .08))):
            o = sbl.sphere(f"grumpy_swirl{k_}", 1.0, tuple(s.V(208, yy, 0.0) + Vector((off * D, 0, 0))), (rx * D, rx * .93 * D, rz * D)); o.rotation_euler[2] = math.radians(ang); add(P, o, brown, D * .004)
        tp = sbl.sphere("grumpy_curl", 1.0, tuple(s.V(228, 226, -.02)), (.06 * D, .05 * D, .075 * D)); tp.rotation_euler[1] = math.radians(-25); add(P, tp, brown2, D * .008)
        for k_, (x, y, r_) in enumerate(((150, 296, .055), (288, 300, .05), (172, 270, .04), (270, 268, .04))): add(P, sbl.sphere(f"grumpy_bump{k_}", r_ * D, tuple(s.V(x, y, -.04))), brown2)
    # ---- cổ tối + áo polo be: vai tròn rộng .56 D (gộp tay áo ngắn), thân dưới hẹp
    P.append(sbl.cyl("grumpy_neck", .065 * D, .09 * D, tuple(s.V(222, 536, -.01)), mat=dark, v=32))
    P.append(rbox("grumpy_shoulders", (.44 * D, .30 * D, s.H(600, 545)), (s.X(222), 0, s.Z(572)), tan, bev=.10, ol=D * .012))
    for xx, sg in ((151, -1), (294, 1)):
        sl = sbl.cyl(f"grumpy_sleeve{sg}", .068 * D, s.H(614, 548), tuple(s.V(xx, 581)), (0, math.radians(sg * -10), 0), mat=tan, v=40); bvs = sl.modifiers.new("bv", "BEVEL"); bvs.width = .03 * D; bvs.segments = 5; bpy.context.view_layer.objects.active = sl; bpy.ops.object.modifier_apply(modifier="bv"); sbl.smooth(sl); sbl.outline(sl, D * .010); P.append(sl)
    P.append(rbox("grumpy_chest", (.24 * D, .18 * D, s.H(690, 610)), (s.X(222), 0, s.Z(650)), tan, bev=.06))
    for xx, sg in ((151, -1), (294, 1)):
        P.append(torus(f"grumpy_cuff{sg}", .066 * D, .013 * D, tuple(s.V(xx, 613)), mat=tand, scale=(1, 1, 1)))
    for xx, sg in ((191, -1), (254, 1)):     # cổ áo: hai cánh nhọn
        P.append(rbox(f"grumpy_collar{sg}", (.115 * D, .018 * D, .085 * D), tuple(s.V(xx, 557, -.147)), tand, bev=.012, rot=(math.radians(-8), math.radians(-sg * 34), 0)))
    P.append(sbl.box("grumpy_placket", (D * .05, D * .008, 30 * s.sc), tuple(s.V(226, 568, -.150)), mat=tand))
    for yy in (562, 571, 580): b_ = sbl.sphere(f"grumpy_pbtn{yy}", D * .010, tuple(s.V(226, yy, -.156))); b_.data.materials.append(clay("g_pb", lin(235, 170, 120), rough=.5)); P.append(b_)
    # ---- tạp dề: bib hẹp .29 D -> gấu .54 D (cao y 577..790), mặt sau tối rộng hơn, bo gấu
    r0, r1 = .145 * D, .27 * D; ay0, ay1 = 577, 790
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r0, depth=s.H(ay1, ay0), vertices=72, location=tuple(s.V(228, (ay0 + ay1) / 2, -.04))); ap = bpy.context.active_object; ap.name = "grumpy_apron"; ap.scale = (1, .50, 1)
    bv = ap.modifiers.new("bv", "BEVEL"); bv.width = .02 * D; bv.segments = 5; bv.limit_method = "ANGLE"; bpy.context.view_layer.objects.active = ap; bpy.ops.object.modifier_apply(modifier="bv"); sbl.smooth(ap); add(P, ap, red, D * .012)
    def rr(y): return r0 + (r1 - r0) * (y - ay0) / (ay1 - ay0)
    def surf(x, y):   # độ sâu mặt trước tạp dề tại (x,y) sheet
        dx = s.X(x) - s.X(228); r = rr(y); return -.04 * D - .5 * math.sqrt(max(r * r - dx * dx, 0.0)) * 1.0
    bpy.ops.mesh.primitive_cone_add(radius1=.31 * D, radius2=.17 * D, depth=s.H(806, 640), vertices=72, location=tuple(s.V(214, 723, .03))); bk = bpy.context.active_object; bk.name = "grumpy_backpanel"; bk.scale = (1, .50, 1)
    bvb = bk.modifiers.new("bv", "BEVEL"); bvb.width = .02 * D; bvb.segments = 4; bvb.limit_method = "ANGLE"; bpy.context.view_layer.objects.active = bk; bpy.ops.object.modifier_apply(modifier="bvb" if False else "bv"); sbl.smooth(bk); add(P, bk, redd, D * .010)
    # đường chỉ nổi (nét đứt) quanh tạp dề + túi
    def dashed(pa, pb, n, w=.020, mat=st, lift=.004):
        for i in range(n):
            t0 = (i + .15) / n; t1 = (i + .65) / n; ax, ay = pa[0] + (pb[0] - pa[0]) * t0, pa[1] + (pb[1] - pa[1]) * t0; bx, by = pa[0] + (pb[0] - pa[0]) * t1, pa[1] + (pb[1] - pa[1]) * t1
            mx, my = (ax + bx) / 2, (ay + by) / 2; dx, dz = (bx - ax) * s.sc, s.Z(by) - s.Z(ay); ln = math.hypot(dx, dz)
            b_ = sbl.box("grumpy_dash", (.006 * D, .004 * D, ln), (s.X(mx), surf(mx, my) - lift * D, s.Z(my)), (0, math.atan2(dx, dz), 0), mat=mat); P.append(b_)
    dashed((166, 780), (296, 780), 14); dashed((187, 590), (166, 780), 14); dashed((266, 590), (296, 780), 14)
    pkx0, pkx1, pky0, pky1 = 204, 281, 676, 741
    pk = rbox("grumpy_pocket", ((pkx1 - pkx0) * s.sc, .012 * D, s.H(pky1, pky0)), (s.X((pkx0 + pkx1) / 2), surf((pkx0 + pkx1) / 2, 708) - .008 * D, s.Z(708)), clay("g_pk", lin(158, 36, 44), rough=.9, bump=.01, coat=0, spec=0), bev=.045, ol=D * .004); P.append(pk)
    dashed((pkx0 + 6, pky0 + 6), (pkx1 - 6, pky0 + 6), 8, .016, lift=.016); dashed((pkx0 + 6, pky1 - 6), (pkx1 - 6, pky1 - 6), 8, .016, lift=.016)
    dashed((pkx0 + 6, pky0 + 6), (pkx0 + 6, pky1 - 6), 7, .016, lift=.016); dashed((pkx1 - 6, pky0 + 6), (pkx1 - 6, pky1 - 6), 7, .016, lift=.016)
    # quai: từ góc bib lên vai (cả hai nghiêng trái, đo từ mẫu) + nút nâu
    for (bx, by, tx, ty) in ((190, 577, 170, 546), (257, 577, 245, 545)):
        mx, my = (bx + tx) / 2, (by + ty) / 2; ang = math.atan2((tx - bx), -(ty - by)); ln = math.hypot(tx - bx, ty - by) * s.sc
        P.append(rbox("grumpy_strap", (.05 * D, .016 * D, ln), (s.X(mx), -.162 * D, s.Z(my)), redd, bev=.006, rot=(0, ang, 0)))
    for bx in (195, 258): sb = sbl.sphere("grumpy_apbtn", D * .021, tuple(s.V(bx, 585, -.118))); sb.data.materials.append(bt); P.append(sb)
    # dây buộc tạp dề bên trái: dải ngang + hai đuôi
    P.append(rbox("grumpy_tie", (.08 * D, .05 * D, .065 * D), (s.X(160), .02 * D, s.Z(667)), clay("g_tie", lin(150, 58, 78), rough=.7), bev=.012, ol=D * .004))
    for k, (x, y, ang) in enumerate(((146, 700, -8), (136, 705, 10))):
        P.append(rbox(f"grumpy_tail{k}", (.045 * D, .02 * D, .20 * D), (s.X(x), .03 * D, s.Z(y)), redd, bev=.006, rot=(0, math.radians(ang), 0)))
    # ---- hai tay khoanh (nắm tay mitten) — mỗi tay từ vai xuống khuỷu rồi chéo lên nắm bên kia
    if POSE == "hero":
        A = [s.V(154, 596, 0.0), s.V(150, 622, -.09), s.V(170, 646, -.15), s.V(230, 632, -.18), s.V(287, 614, -.20)]
        B = [s.V(290, 596, 0.0), s.V(306, 622, -.09), s.V(308, 648, -.14), s.V(246, 636, -.22), s.V(185, 622, -.24)]
        s.tube("arm_a", A, .042); s.tube("arm_b", B, .042)
        s.fist("hand_a", A[-1], .105, .08, .075, 0); s.fist("hand_b", B[-1], .125, .085, .085, 0)
        s.fist("thumb_a", s.V(268, 603, -.21), .035, .035, .04, 0); s.fist("thumb_b", s.V(168, 609, -.26), .040, .04, .045, 0)
        # ---- chân + giày
        s.tube("leg_l", [s.V(172, 795, 0), s.V(154, 865, 0), s.V(137, 940, 0)], .036); s.tube("leg_r", [s.V(250, 795, 0), s.V(249, 865, 0), s.V(248, 940, 0)], .036)
        s.shoe("shoe_l", 108, .10, .145, .14, 88); s.shoe("shoe_r", 276, .105, .180, .14, 88)
    else:
        s.tube("arm_l", [s.V(151, 606, 0), s.V(138, 650, 0), s.V(133, 690, 0)], .060); s.fist("hand_l", s.V(133, 722, 0), .115, .10, .115, 0)
        s.tube("arm_r", [s.V(293, 606, 0), s.V(306, 650, 0), s.V(311, 690, 0)], .060); s.fist("hand_r", s.V(311, 722, 0), .115, .10, .115, 0)
        s.tube("leg_l", [s.V(188, 795, 0), s.V(180, 865, 0), s.V(174, 940, 0)], .050); s.tube("leg_r", [s.V(256, 795, 0), s.V(264, 865, 0), s.V(270, 940, 0)], .050)
        s.shoe("shoe_l", 160, .11, .16, .15, -16); s.shoe("shoe_r", 284, .11, .16, .15, 16)
    # gọng kính: càng kính vòng qua đầu; nơ buộc tạp dề phía sau
    for sg in (-1, 1):
        pts = [Vector((sg * R * 1.025 * math.sin(math.radians(a_)), -R * 1.025 * math.cos(math.radians(a_)), hc.z + R * .02)) for a_ in (80, 88, 98, 108, 118)]
        pts = [Vector((p_.x, p_.y, p_.z)) for p_ in pts]
        s.tube(f"temple{sg}", [Vector((p_.x, p_.y, p_.z)) for p_ in pts], .015)
    for sg in (-1, 1):
        lp = sbl.sphere(f"grumpy_bowloop{sg}", 1.0, tuple(s.V(222 + sg * 20, 668, .17)), (.075 * D, .035 * D, .05 * D)); lp.rotation_euler[1] = math.radians(-sg * 20); add(P, lp, redd, D * .006)
        add(P, rbox(f"grumpy_bowtail{sg}", (.05 * D, .018 * D, .16 * D), tuple(s.V(222 + sg * 12, 710, .165)), redd, bev=.006, rot=(0, math.radians(sg * 8), 0)))
    add(P, sbl.sphere("grumpy_bowknot", .04 * D, tuple(s.V(222, 668, .17))), redd)
    return s.finish()



def screen_mesh(name, w, h, rad, depth, loc):
    """Màn hình hình chữ nhật bo góc (mặt phẳng x-z), dày theo y."""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); pts = []
    for cx, cy, a0 in ((w / 2 - rad, h / 2 - rad, 0), (-w / 2 + rad, h / 2 - rad, 90), (-w / 2 + rad, -h / 2 + rad, 180), (w / 2 - rad, -h / 2 + rad, 270)):
        for i in range(0, 11): a = math.radians(a0 + 9 * i); pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    vs = [bm.verts.new((x, 0, z)) for x, z in pts]; f = bm.faces.new(vs); r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]: v.co.y -= depth
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc; sbl.smooth(o); return o


# ------------------------------------------------------------------ BEEP (D = bề rộng đầu 295, đầu tâm (220,469), sàn y=940)
def beep(loc=(0, 0, 0), yaw=0, emo="normal"):
    s = Ch("beep", loc, yaw, D / 295.0, 220, 940); P = s.parts; hc = s.V(220, 469)
    yel = clay("b_y", lin(255, 196, 60), rough=.4, bump=.015, coat=.25); org = clay("b_o", lin(238, 138, 50), rough=.4, bump=.015, coat=.2); dk = clay("b_dk", lin(50, 42, 58), rough=.45, bump=.01, coat=.1)
    hw, hh, hd = D, .72 * D, .80 * D
    head = rbox("beep_head", (hw, hd, hh), tuple(hc), yel, bev=.30, ol=D * .010); P.append(head)
    scw, sch = .68 * D, .50 * D
    scr = screen_mesh("beep_screen", scw, sch, .10 * D, .03 * D, (hc.x, hc.y - hd / 2 + .026 * D, hc.z - .006 * D)); scr.data.materials.append(screen_mat(str(TEX / "beep-atlas.png") if ATLAS else T("beep", emo), atlas=ATLAS)); uv_front(scr); P.append(scr)
    for sg in (-1, 1):
        e = sbl.cyl(f"beep_ear{sg}", .160 * D, .20 * D, (hc.x + sg * (hw / 2 + .0), hc.y, s.Z(483)), (0, math.radians(90), 0), mat=org, v=64); sbl.outline(e, D * .010); P.append(e)
        P.append(sbl.cyl(f"beep_earring{sg}", .110 * D, .035 * D, (hc.x + sg * (hw / 2 + .108 * D), hc.y, s.Z(483)), (0, math.radians(90), 0), mat=dk, v=48))
        P.append(sbl.cyl(f"beep_earcap{sg}", .092 * D, .03 * D, (hc.x + sg * (hw / 2 + .124 * D), hc.y, s.Z(483)), (0, math.radians(90), 0), mat=clay("b_cap", lin(205, 120, 90), rough=.5), v=48))
    P.append(sbl.cyl("beep_antbase", .115 * D, .035 * D, (s.X(205), hc.y, hc.z + hh / 2 + .01 * D), mat=dk, v=48))
    P.append(sbl.cyl("beep_ant", .022 * D, s.H(355, 310) + .06 * D, (s.X(200), hc.y, s.Z(330)), mat=dk, v=16))
    ball = sbl.sphere("beep_ball", .095 * D, tuple(s.V(197, 283))); add(P, ball, yel, D * .010)
    # thân
    tcx = s.X(235); top, bot = s.Z(585), s.Z(712)
    P.append(sbl.cyl("beep_neck", .085 * D, s.H(585, 570) + .02 * D, (s.X(222), 0, s.Z(578)), mat=dk, v=32))
    P.append(rbox("beep_torso", (.39 * D, .30 * D, top - bot), (tcx, 0, (top + bot) / 2), yel, bev=.11, ol=D * .010))
    P.append(rbox("beep_waist", (.28 * D, .22 * D, .04 * D), (s.X(233), 0, s.Z(717)), dk, bev=.01))
    lh = rbox("beep_lhouse", (.165 * D, .012 * D, .095 * D), (s.X(250), -.150 * D - .002 * D, s.Z(622)), dk, bev=.025)
    P.append(lh); P.append(sbl.box("beep_light", (.138 * D, .010 * D, .070 * D), (s.X(250), -.150 * D - .009 * D, s.Z(622)), mat=sbl.mat_pbr("cy", lin(60, 205, 245), rough=.3, emit=lin(60, 205, 245), emit_k=2.2)))
    for (x0, y0, w, h) in ((217, 640, 73, .004 / s.sc), (217, 695, 73, .004 / s.sc)): pass
    P.append(rbox("beep_panel", (.245 * D, .006 * D, .185 * D), (s.X(253), -.150 * D - .001 * D, s.Z(667)), clay("b_pn", lin(240, 182, 52), rough=.4, bump=0), bev=.03))
    P.append(sbl.cyl("beep_shoulder", .04 * D, .04 * D, tuple(s.V(190, 605, -.15)), (math.radians(90), 0, 0), mat=dk, v=24))
    if POSE == "hero":
        # tay: trái buông cong (nắm tay lớn), phải vẫy (bàn tay mở + ngón cái)
        s.tube("arm_l", [s.V(190, 604, -.03), s.V(165, 632, -.03), s.V(140, 668, -.03), s.V(132, 705, -.03)], .032); s.fist("hand_l", s.V(138, 731, -.03), .105, .095, .115, 0)
        s.tube("arm_r", [s.V(290, 606, -.03), s.V(318, 640, -.03), s.V(328, 672, -.03), s.V(345, 650, -.03), s.V(352, 618, -.03)], .032)
        s.fist("hand_r", s.V(350, 600, -.03), .105, .07, .105, 0); s.fist("thumb_r", s.V(318, 584, -.03), .04, .04, .06, 20)
        # chân + giày
        s.tube("leg_l", [s.V(213, 722, 0), s.V(185, 810, 0), s.V(156, 890, 0)], .034); s.tube("leg_r", [s.V(258, 722, 0), s.V(262, 810, 0), s.V(265, 890, 0)], .034)
        for xx in (156, 265): P.append(torus(f"beep_ankle{xx}", .062 * D, .016 * D, tuple(s.V(xx, 890)), mat=dk))
        s.shoe("shoe_l", 141, .12, .15, .17, 78); s.shoe("shoe_r", 286, .115, .18, .14, 88)
    else:
        s.tube("arm_l", [s.V(190, 604, -.03), s.V(168, 640, -.03), s.V(152, 700, -.03), s.V(146, 745, -.03)], .060); s.fist("hand_l", s.V(145, 760, -.03), .115, .105, .115, 0)
        s.tube("arm_r", [s.V(280, 604, -.03), s.V(302, 640, -.03), s.V(318, 700, -.03), s.V(324, 745, -.03)], .060); s.fist("hand_r", s.V(325, 760, -.03), .115, .105, .115, 0)
        s.tube("leg_l", [s.V(215, 722, 0), s.V(205, 810, 0), s.V(198, 892, 0)], .050); s.tube("leg_r", [s.V(255, 722, 0), s.V(265, 810, 0), s.V(272, 892, 0)], .050)
        for xx in (198, 272): P.append(torus(f"beep_ankle{xx}", .062 * D, .016 * D, tuple(s.V(xx, 892)), mat=dk))
        s.shoe("shoe_l", 180, .11, .15, .15, -14); s.shoe("shoe_r", 290, .11, .15, .15, 14)
    return s.finish()


BUILD.update(dict(shadow=shadow, grumpy=grumpy, beep=beep))


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out = Path(a[0]); out.mkdir(parents=True, exist_ok=True); big = "big" in a; POSE = "turn" if ("turn" in a or "expr" in a) else "hero"; names = [x for x in a[1:] if x not in ("big", "turn", "expr", "front")] or list(BUILD)
    for n in names:
        views = (("front", 0, "normal"), ("q34", math.radians(-38), "angry"))
        if "turn" in a: views = tuple((t, math.radians(y), "normal") for t, y in (("v1front", 0), ("v2q34f", -38), ("v3left", -90), ("v4back", 180), ("v5q34b", 142), ("v6right", 90), ("v7q34r", 38)))
        if "turn" in a and "front" in a: views = (views[0],)
        if "expr" in a:
            EX = dict(bob=["normal", "serious", "happy", "surprised", "angry", "sad"], shadow=["normal", "smirk", "suspicious", "surprised", "angry", "laughing"], grumpy=["normal", "angry", "annoyed", "surprised", "thinking", "tired"], beep=["happy", "excited", "sad", "surprised", "angry", "confused"])
            for e_ in EX[n]:
                sbl.reset(); studio(480, 480); c = build(n, (0, 0, 0), 0, e_); blob_shadow("blob", (0, 0), D * 1.3, D * .32)
                hd = bpy.data.objects.get("beep_screen" if n == "beep" else f"{n}_head"); hz = hd.location.z if hd else .8; print("HEADZ", n, hz)
                sbl.camera((0, -1.7, hz), (0, 0, hz - .01), lens=85); sbl.render(out / f"{n}-ex-{e_}.png")
            continue
        for tag, yaw, emo in views:
            sbl.reset(); studio(*( (1280, 1800) if big else (640, 900) )); c = build(n, (0, 0, 0), yaw, emo); blob_shadow('blob', (0, 0), D * 1.3, D * .32)
            fl = bpy.data.objects.new("floor", bpy.data.meshes.new("fl"));
            sbl.camera((0, -2.7, .55), (0, 0, .55), lens=70); sbl.render(out / f"{n}-{tag}.png")
