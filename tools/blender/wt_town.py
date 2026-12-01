"""WEIRD TOWN: không gian thị trấn 3D (dựng theo ảnh mẫu `assets/weird-town/*.png`): quảng trường + đài phun nước + tháp đồng hồ, đồn cảnh sát (trái), Crazy Shop (phải),
tháp nước "WEIRD TOWN", nhà ở, cây, đèn đường, ghế, xe… Vật liệu đất sét mềm giống nhân vật (`wt_chars.clay`).
  blender -b -P tools/blender/wt_town.py -- D:/.../output/wt/town [wide|aerial|plaza|police|shop|all]   (đặt WT_CYC=1 để render Cycles)
Đơn vị: mét. Quảng trường tâm (0,0). Máy ở phía -Y nhìn +Y. Đồn cảnh sát bên -X, Crazy Shop bên +X, tháp đồng hồ ở +Y."""
import math, os, random, sys
from pathlib import Path
ROOT = Path(__import__("os").environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy, bmesh
from mathutils import Vector
import wt_chars as W
import sbl

random.seed(7)
MATS = {}
PLACED = []
CARS = {}
DOORS = {}      # cửa mở được: tên → (trục bản lề trái, trục bản lề phải); xem key_door()
TOPI = (60, 140, 46)
PAL = dict(redc=(214, 46, 40), steel=(126, 130, 142), mount=(112, 140, 196), grass=(92, 184, 48), grass2=(86, 150, 54), asphalt=(86, 86, 102), curb=(206, 196, 178), plaza=(222, 192, 158), plaza2=(196, 166, 134), wall=(238, 234, 238), blue=(44, 78, 196),
           roofred=(204, 52, 52), roofblue=(64, 74, 194), roofpurple=(110, 80, 190), beige=(240, 202, 144), yellow=(240, 200, 112), wood=(156, 94, 52), lamp=(34, 32, 40), glass=(150, 206, 244),
           water=(80, 176, 244), tree=(72, 164, 52), tree2=(96, 182, 62), trunk=(158, 96, 54), stone=(194, 188, 178), red=(212, 42, 42), white=(246, 246, 246), car=(30, 30, 38),
           yellowc=(240, 196, 40), door=(60, 70, 190), brown=(120, 72, 44), hydrant=(208, 42, 42), gold=(250, 200, 60), clock=(250, 244, 230), gray=(130, 130, 144), cloud=(255, 255, 255), blue2=(30, 56, 150), frame=(126, 128, 204), frame2=(116, 124, 176), brownf=(124, 66, 40), orange=(244, 120, 30), flowerp=(240, 110, 170), flowery=(255, 220, 70), flowerr=(240, 70, 70), cork=(198, 152, 98), choc=(84, 42, 42), crate=(216, 170, 102), cream=(248, 234, 204))


def mat(name, **kw):
    if name not in MATS:
        base = kw.pop("pal", name); c = W.lin(*PAL[base]) if isinstance(base, str) else W.lin(*base)
        MATS[name] = W.clay("t_" + name, c, rough=kw.pop("rough", .62), bump=kw.pop("bump", .006), sss=0, coat=kw.pop("coat", .05), spec=kw.pop("spec", .3), nscale=kw.pop("nscale", 60))
    return MATS[name]


def glow(name, color, k=6.0):
    if name not in MATS: MATS[name] = sbl.mat_pbr("t_" + name, W.lin(*color), rough=.4, emit=W.lin(*color), emit_k=k)
    return MATS[name]


def glass():
    if "glass" not in MATS: MATS["glass"] = sbl.mat_pbr("t_glass", W.lin(*PAL["glass"]), rough=.15, emit=W.lin(*PAL["glass"]), emit_k=.35)
    return MATS["glass"]


class G:
    """Nhóm vật thể có gốc riêng (vị trí + hướng quay quanh Z): toạ độ con dựng ở hệ cục bộ, mặt trước = -Y."""
    def __init__(s, name, loc=(0, 0, 0), yaw=0):
        s.e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(s.e); s.e.location = loc; s.e.rotation_euler = (0, 0, math.radians(yaw)); s.parent = None
    def put(s, o): o.parent = s.e; return o
    def sub(s, name, loc=(0, 0, 0), yaw=0):
        g = G(name, loc, yaw); g.e.parent = s.e; return g


def _obj(name, bm, loc, rot, m, g, smooth):
    """Tạo đối tượng từ bmesh không qua bpy.ops (nhanh hơn hàng chục lần khi cảnh có hàng nghìn vật)."""
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p_ in me.polygons: p_.use_smooth = True
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = tuple(math.radians(a_) for a_ in rot)
    if g: g.put(o)
    return o


def box(g, size, loc, m, rot=(0, 0, 0), bev=.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, min(size) * .45), segments=2, affect="EDGES")
    return _obj("box", bm, loc, rot, m, g, bool(bev))


def cyl(g, r, h, loc, m, rot=(0, 0, 0), v=32, r2=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=v, radius1=r, radius2=(r if r2 is None else r2), depth=h)
    return _obj("cyl", bm, loc, rot, m, g, True)


def ball(g, r, loc, m, sc=(1, 1, 1), seg=24):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(4, seg // 2), radius=r)
    for v in bm.verts: v.co.x *= sc[0]; v.co.y *= sc[1]; v.co.z *= sc[2]
    return _obj("ball", bm, loc, (0, 0, 0), m, g, True)


def prism(g, w, d, h, loc, m, ridge_x=True, over=.0):
    """Mái hai dốc: rộng w (dọc cạnh nhà), sâu d, cao h; ridge dọc theo trục X nếu ridge_x."""
    me = bpy.data.meshes.new("roof"); bm = bmesh.new(); a, b = w / 2 + over, d / 2 + over
    pts = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, 0, h), (a, 0, h)]
    v = [bm.verts.new(p) for p in pts]
    for f in ((0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)): bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("roof", me); bpy.context.collection.objects.link(o); o.location = loc
    if not ridge_x: o.rotation_euler[2] = math.pi / 2
    o.data.materials.append(m); sbl.smooth(o)
    if g: g.put(o)
    return o


def text(g, body, size, loc, m, rot=(90, 0, 0), ext=.08):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.size = size; cu.extrude = ext; cu.align_x = "CENTER"; cu.align_y = "CENTER"; o = bpy.data.objects.new("txt", cu); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = tuple(math.radians(a) for a in rot); o.data.materials.append(m)
    if g: g.put(o)
    return o


def ring(g, r_in, r_out, h, loc, m, v=96):
    me = bpy.data.meshes.new("ring"); bm = bmesh.new(); top_i, top_o, bot_i, bot_o = [], [], [], []
    for i in range(v):
        a = 2 * math.pi * i / v; c, s = math.cos(a), math.sin(a)
        top_i.append(bm.verts.new((r_in * c, r_in * s, h))); top_o.append(bm.verts.new((r_out * c, r_out * s, h))); bot_i.append(bm.verts.new((r_in * c, r_in * s, 0))); bot_o.append(bm.verts.new((r_out * c, r_out * s, 0)))
    for i in range(v):
        j = (i + 1) % v
        bm.faces.new((top_i[i], top_o[i], top_o[j], top_i[j])); bm.faces.new((bot_i[i], bot_i[j], bot_o[j], bot_o[i])); bm.faces.new((top_o[i], bot_o[i], bot_o[j], top_o[j])); bm.faces.new((top_i[i], top_i[j], bot_i[j], bot_i[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("ring", me); bpy.context.collection.objects.link(o); o.location = loc; o.data.materials.append(m)
    if g: g.put(o)
    return o


def window(g, cx, cz, w, h, y=0.0, frame="blue", rot=0):
    """Cửa sổ trên mặt trước (-Y) của nhóm: khung + kính + bậu."""
    box(g, (w + .35, .22, h + .35), (cx, y - .05, cz), mat(frame), bev=.04); box(g, (w, .12, h), (cx, y - .16, cz), glass()); box(g, (w + .5, .35, .14), (cx, y - .2, cz - h / 2 - .1), mat("white"), bev=.03)
    box(g, (.07, .13, h), (cx, y - .2, cz), mat(frame)); box(g, (w, .13, .07), (cx, y - .2, cz), mat(frame))



# ------------------------------------------------------------------ vật liệu có hoạ tiết
def wall(name, rgb, scale=7.0, mortar=.82, bump=.5, stain=.55):
    """Tường gạch/đá: Principled + Brick Texture làm nhấp nhô và đổi sắc nhẹ giữa các viên."""
    if name in MATS: return MATS[name]
    base = W.lin(*rgb); m = bpy.data.materials.new("t_" + name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = .7
    for k, v in (("Specular IOR Level", .25), ("Coat Weight", .03)):
        if k in b.inputs: b.inputs[k].default_value = v
    co = N.new("ShaderNodeTexCoord"); br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = scale; br.inputs["Mortar Size"].default_value = .02; br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = .45
    br.inputs["Color1"].default_value = (*[c * 1.0 for c in base], 1); br.inputs["Color2"].default_value = (*[c * .86 for c in base], 1); br.inputs["Mortar"].default_value = (*[c * mortar for c in base], 1)
    sp_ = N.new("ShaderNodeSeparateXYZ"); nt.links.new(co.outputs["Object"], sp_.inputs["Vector"]); ad_ = N.new("ShaderNodeMath"); ad_.operation = "ADD"; nt.links.new(sp_.outputs["X"], ad_.inputs[0]); nt.links.new(sp_.outputs["Y"], ad_.inputs[1])
    cb_ = N.new("ShaderNodeCombineXYZ"); nt.links.new(ad_.outputs[0], cb_.inputs["X"]); nt.links.new(sp_.outputs["Z"], cb_.inputs["Y"]); nt.links.new(cb_.outputs["Vector"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bm = N.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump; bm.inputs["Distance"].default_value = .03; nt.links.new(br.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6; mxr = N.new("ShaderNodeMix"); mxr.data_type = "RGBA"; mxr.blend_type = "MULTIPLY"; mxr.inputs[0].default_value = stain
    rr_ = N.new("ShaderNodeValToRGB"); rr_.color_ramp.elements[0].color = (.72, .7, .68, 1); rr_.color_ramp.elements[1].color = (1, 1, 1, 1); nt.links.new(co.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], rr_.inputs["Fac"])
    nt.links.new(br.outputs["Color"], mxr.inputs[6]); nt.links.new(rr_.outputs["Color"], mxr.inputs[7]); nt.links.new(mxr.outputs[2], b.inputs["Base Color"])
    MATS[name] = m; return m


def paver(name, rgb, scale=2.2):
    if name in MATS: return MATS[name]
    base = W.lin(*rgb); m = bpy.data.materials.new("t_" + name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .75
    co = N.new("ShaderNodeTexCoord"); br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = scale; br.inputs["Mortar Size"].default_value = .03; br.inputs["Row Height"].default_value = .7; br.inputs["Brick Width"].default_value = 1.2
    br.inputs["Color1"].default_value = (*base, 1); br.inputs["Color2"].default_value = (*[c * .88 for c in base], 1); br.inputs["Mortar"].default_value = (*[c * .62 for c in base], 1)
    nt.links.new(co.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    MATS[name] = m; return m


def foliage(name):
    """Lá cây: mỗi cụm tối ở đáy, sáng ở đỉnh (toạ độ Generated Z) → tán cây có khối giống mẫu."""
    k = "fol_" + name
    if k in MATS: return MATS[k]
    r, g_, b_ = PAL[name]; lo = W.lin(r * .42, g_ * .55, b_ * .5); hi = W.lin(min(255, r * 1.25), min(255, g_ * 1.18), min(255, b_ * 1.05))
    m = bpy.data.materials.new("t_" + k); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .55
    for kk, v in (("Coat Weight", .1), ("Specular IOR Level", .35)):
        if kk in b.inputs: b.inputs[kk].default_value = v
    co = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); rp = N.new("ShaderNodeValToRGB"); nz = N.new("ShaderNodeTexNoise"); bm = N.new("ShaderNodeBump")
    nt.links.new(co.outputs["Generated"], sp.inputs["Vector"]); nt.links.new(sp.outputs["Z"], rp.inputs["Fac"])
    rp.color_ramp.elements[0].position = .15; rp.color_ramp.elements[0].color = (*lo, 1); rp.color_ramp.elements[1].position = .9; rp.color_ramp.elements[1].color = (*hi, 1)
    nt.links.new(rp.outputs["Color"], b.inputs["Base Color"]); nt.links.new(co.outputs["Object"], nz.inputs["Vector"]); nz.inputs["Scale"].default_value = 9; bm.inputs["Strength"].default_value = .35; bm.inputs["Distance"].default_value = .05
    nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    MATS[k] = m; return m


def ground():
    if "ground" in MATS: return MATS["ground"]
    m = bpy.data.materials.new("t_ground"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .85
    co = N.new("ShaderNodeTexCoord"); n1 = N.new("ShaderNodeTexNoise"); n2 = N.new("ShaderNodeTexNoise"); rp = N.new("ShaderNodeValToRGB"); mx = N.new("ShaderNodeMath"); bm = N.new("ShaderNodeBump")
    nt.links.new(co.outputs["Object"], n1.inputs["Vector"]); nt.links.new(co.outputs["Object"], n2.inputs["Vector"]); n1.inputs["Scale"].default_value = .06; n2.inputs["Scale"].default_value = 1.4
    mx.operation = "ADD"; nt.links.new(n1.outputs["Fac"], mx.inputs[0]); nt.links.new(n2.outputs["Fac"], mx.inputs[1]); mx.use_clamp = False
    nt.links.new(mx.outputs[0], rp.inputs["Fac"]); rp.color_ramp.elements[0].position = .7; rp.color_ramp.elements[0].color = (*W.lin(70, 150, 38), 1); rp.color_ramp.elements[1].position = 1.15; rp.color_ramp.elements[1].color = (*W.lin(130, 196, 56), 1)
    nt.links.new(rp.outputs["Color"], b.inputs["Base Color"]); bm.inputs["Strength"].default_value = .3; bm.inputs["Distance"].default_value = .05; nt.links.new(n2.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    MATS["ground"] = m; return m


TEXD = ROOT / "episodes/weird-town/tex-town"


def decal(g, name, w, h, loc, alpha=False, emit=.35, rot=(0, 0, 0)):
    """Tấm phẳng (mặt hướng -Y) dán ảnh cắt từ mẫu của người dùng (tools/wt-town-tex.py). alpha=True: dùng kênh trong suốt."""
    if not os.environ.get("WT_DECALS"): return None
    k = "dec_" + name
    if k not in MATS:
        m = bpy.data.materials.new("t_" + k); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; N.clear(); out = N.new("ShaderNodeOutputMaterial"); tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(str(TEXD / (name + ".png"))); tx.interpolation = "Cubic"
        pb = N.new("ShaderNodeBsdfPrincipled"); pb.inputs["Roughness"].default_value = .6; em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = emit
        nt.links.new(tx.outputs["Color"], pb.inputs["Base Color"]); nt.links.new(tx.outputs["Color"], em.inputs["Color"])
        add = N.new("ShaderNodeAddShader"); nt.links.new(pb.outputs["BSDF"], add.inputs[0]); nt.links.new(em.outputs["Emission"], add.inputs[1]); last = add.outputs["Shader"]
        if alpha:
            tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); nt.links.new(tx.outputs["Alpha"], mx.inputs["Fac"]); nt.links.new(tr.outputs["BSDF"], mx.inputs[1]); nt.links.new(last, mx.inputs[2]); last = mx.outputs["Shader"]
        nt.links.new(last, out.inputs["Surface"]); MATS[k] = m
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in ((-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2))]; f = bm.faces.new(vs); uv = bm.loops.layers.uv.new("UVMap")
    for l, uvv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = uvv
    return _obj("decal", bm, loc, rot, MATS[k], g, False)


def tile(name):
    """Mái ngói: hàng ngói theo toạ độ (x, y) cục bộ của mái, đổi sắc nhẹ giữa các viên."""
    k = "tile_" + name
    if k in MATS: return MATS[k]
    base = W.lin(*PAL[name]); m = bpy.data.materials.new("t_" + k); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .5
    for kk, v in (("Coat Weight", .25), ("Specular IOR Level", .4)):
        if kk in b.inputs: b.inputs[kk].default_value = v
    co = N.new("ShaderNodeTexCoord"); br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 3.2; br.inputs["Mortar Size"].default_value = .05; br.inputs["Brick Width"].default_value = .7; br.inputs["Row Height"].default_value = .35
    br.inputs["Color1"].default_value = (*base, 1); br.inputs["Color2"].default_value = (*[c * .8 for c in base], 1); br.inputs["Mortar"].default_value = (*[c * .45 for c in base], 1)
    nt.links.new(co.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bm = N.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = .8; bm.inputs["Distance"].default_value = .06; nt.links.new(br.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    MATS[k] = m; return m


# ------------------------------------------------------------------ cửa sổ / cửa đi
def arch_window(g, cx, cz, w, h, y=0.0, frame="frame", arch=True, shutter=None):
    f = mat(frame); box(g, (w + .45, .22, h + .45), (cx, y - .05, cz), f, bev=.05); box(g, (w, .12, h), (cx, y - .17, cz), glass())
    if arch:
        cyl(g, (w + .45) / 2, .22, (cx, y - .05, cz + h / 2 + .02), f, rot=(90, 0, 0), v=24); cyl(g, w / 2, .12, (cx, y - .17, cz + h / 2), glass(), rot=(90, 0, 0), v=24)
    box(g, (.07, .13, h + (w / 2 if arch else 0)), (cx, y - .24, cz + (w / 4 if arch else 0)), f); box(g, (w, .13, .07), (cx, y - .24, cz), f); box(g, (w, .13, .07), (cx, y - .24, cz + h * .28), f) if h > 1.5 else None
    box(g, (w + .65, .38, .14), (cx, y - .24, cz - h / 2 - .14), mat("white"), bev=.04)
    if shutter:
        for sx in (-1, 1): box(g, (.34, .1, h), (cx + sx * (w / 2 + .38), y - .12, cz), mat(shutter), bev=.03)


def lantern(g, x, y, z):
    box(g, (.34, .34, .06), (x, y, z + .3), mat("lamp")); box(g, (.3, .3, .5), (x, y, z), glow("lant", (255, 226, 150), 5), bev=.03); box(g, (.4, .4, .08), (x, y, z - .3), mat("lamp"))
    box(g, (.1, .24, .1), (x, y + .12, z + .3), mat("lamp"))


def door_double(g, cx, y, w, h, col="door", handle=True, hinged=False, base=0.0):
    """Cửa đôi. hinged=True: khung 3 mảnh (không có tấm chắn) + hai cánh gắn vào TRỤC BẢN LỀ (Empty) ở hai mép; trả (trục_trái, trục_phải); xoay trục quanh Z để mở (mở ra phía -Y: trái -θ, phải +θ)."""
    if not hinged:
        box(g, (w + .5, .3, h + .35), (cx, y - .02, h / 2 + .1), mat("lamp" if col == "door" else "brown"), bev=.05)
        for dx in (-1, 1): box(g, (w / 2 - .06, .12, h - .15), (cx + dx * (w / 4 + .02), y - .18, h / 2 + .05), mat(col), bev=.03); box(g, (w / 2 - .5, .12, h * .55), (cx + dx * (w / 4 + .02), y - .26, h * .56), glass())
        if handle:
            for dx in (-1, 1): cyl(g, .05, .55, (cx + dx * .18, y - .34, h * .46), mat("gold"), v=8)
        return None
    fm = mat("lamp" if col == "door" else "brown")
    for sx in (-1, 1): box(g, (.28, .3, h + .35), (cx + sx * (w / 2 + .14), y - .02, h / 2 + .1), fm, bev=.04)
    box(g, (w + .56, .3, .28), (cx, y - .02, h + .135), fm, bev=.04)
    piv = []
    for sg in (-1, 1):
        P = G("doorpiv", (cx + sg * w / 2, y - .18, base), 0); P.e.parent = g.e; lx = -sg * (w / 4 - .02)
        box(P, (w / 2 - .06, .12, h - .15), (lx, 0, h / 2 + .05), mat(col), bev=.03); box(P, (w / 2 - .5, .12, h * .55), (lx, -.08, h * .56), glass())
        if handle: cyl(P, .05, .55, (-sg * (w / 2 - .18), -.16, h * .46), mat("gold"), v=8)
        piv.append(P)
    return tuple(piv)


def key_door(name, frame, deg):
    """Khoá góc mở (độ) của cửa `name` tại khung `frame` (0 = đóng)."""
    for P, sg in zip(DOORS[name], (-1, 1)): P.e.rotation_euler[2] = math.radians(deg) * sg; P.e.keyframe_insert("rotation_euler", frame=frame)


# ------------------------------------------------------------------ đạo cụ
def lamp(x, y, yaw=0):
    g = G("lamp", (x, y, 0), yaw); bk = mat("lamp", coat=.3)
    cyl(g, .34, .3, (0, 0, .15), bk, v=16, r2=.3); cyl(g, .27, .55, (0, 0, .55), bk, v=16, r2=.2); cyl(g, .3, .1, (0, 0, .85), bk, v=16); cyl(g, .12, 3.2, (0, 0, 2.5), bk, v=12, r2=.09)
    for z in (1.6, 3.9): cyl(g, .17, .1, (0, 0, z), bk, v=12)
    cyl(g, .22, .14, (0, 0, 4.2), bk, v=12, r2=.3)
    for sx in (-1, 1): box(g, (.8, .08, .08), (sx * .4, 0, 3.55), bk, rot=(0, sx * -18, 0)); ball(g, .11, (sx * .8, 0, 3.4), bk, seg=8)
    cyl(g, .42, .14, (0, 0, 4.3), bk, v=20, r2=.46); ball(g, .44, (0, 0, 4.78), glow("lampglow", (255, 214, 120), 1.5), sc=(1, 1, 1.15), seg=20)
    for k in range(6): a_ = math.pi * k / 3; box(g, (.05, .05, .95), (math.cos(a_) * .4, math.sin(a_) * .4, 4.78), bk)
    cyl(g, .55, .16, (0, 0, 5.38), bk, v=20, r2=.3); cyl(g, .22, .24, (0, 0, 5.56), bk, v=12, r2=.1); ball(g, .1, (0, 0, 5.74), bk, seg=8)
    return g


def bench(x, y, yaw=0):
    g = G("bench", (x, y, 0), yaw)
    for i in range(4): box(g, (2.3, .16, .12), (0, .28 - i * .15, .62), mat("wood"), bev=.03)
    for i in range(3): box(g, (2.3, .08, .15), (0, .36, 1.0 + i * .2), mat("wood"), rot=(-12, 0, 0), bev=.03)
    for sx in (-1.0, 1.0):
        box(g, (.09, .9, .08), (sx, 0, .55), mat("lamp")); box(g, (.09, .08, .56), (sx, -.34, .28), mat("lamp")); box(g, (.09, .08, .56), (sx, .34, .28), mat("lamp")); box(g, (.09, .08, 1.0), (sx, .44, .88), mat("lamp"), rot=(-12, 0, 0)); box(g, (.12, .6, .08), (sx, -.0, .86), mat("lamp"))
    return g


def hydrant(x, y):
    g = G("hydrant", (x, y, 0)); cyl(g, .27, .72, (0, 0, .36), mat("hydrant"), v=16); cyl(g, .34, .12, (0, 0, .05), mat("hydrant"), v=16); ball(g, .28, (0, 0, .76), mat("hydrant"), seg=16); cyl(g, .1, .64, (0, 0, .5), mat("hydrant"), rot=(0, 90, 0), v=12); ball(g, .1, (0, 0, 1.05), mat("hydrant"), seg=8)
    return g


def cone_t(x, y):
    g = G("cone", (x, y, 0)); box(g, (.7, .7, .06), (0, 0, .03), mat("lamp"), bev=.02); cyl(g, .36, .9, (0, 0, .5), mat("orange"), v=20, r2=.1); cyl(g, .26, .12, (0, 0, .5), mat("white"), v=20, r2=.22); cyl(g, .2, .12, (0, 0, .72), mat("white"), v=20, r2=.17)
    return g


def planter(x, y, s=1.0):
    g = G("planter", (x, y, 0)); cyl(g, .45 * s, .7 * s, (0, 0, .35 * s), mat("brown"), v=16, r2=.38 * s); ball(g, .5 * s, (0, 0, .85 * s), mat("tree2", bump=.02), seg=12)
    for i in range(5): a = 2 * math.pi * i / 5; ball(g, .1 * s, (math.cos(a) * .3 * s, math.sin(a) * .3 * s, 1.1 * s), mat(("flowerp", "flowery", "flowerr")[i % 3]), seg=6)
    return g


def trash(x, y):
    g = G("trash", (x, y, 0)); cyl(g, .38, .95, (0, 0, .48), mat("gray"), v=16); cyl(g, .42, .1, (0, 0, .98), mat("lamp"), v=16)
    return g


def bollard(x, y):
    g = G("bol", (x, y, 0)); cyl(g, .16, .7, (0, 0, .35), mat("lamp"), v=12); ball(g, .16, (0, 0, .7), mat("lamp"), seg=10)
    return g


def tree(x, y, s=1.0, tone="tree"):
    g = G("tree", (x, y, 0)); cyl(g, .5 * s, 3.2 * s, (0, 0, 1.6 * s), mat("trunk"), v=12, r2=.26 * s)
    cyl(g, .16 * s, 2.2 * s, (-.8 * s, 0, 3.4 * s), mat("trunk"), rot=(0, 35, 0), v=8); cyl(g, .14 * s, 2.0 * s, (.8 * s, 0, 3.5 * s), mat("trunk"), rot=(0, -35, 0), v=8)
    rnd = random.Random(int(x * 13 + y * 7))
    for dx, dy, dz, r in ((0, 0, 4.8, 2.1), (-1.9, .2, 4.2, 1.6), (1.9, -.1, 4.4, 1.7), (.3, 1.6, 4.1, 1.5), (-.2, -1.6, 4.3, 1.6), (.1, .1, 6.2, 1.5), (-1.2, 1.0, 5.6, 1.4), (1.3, .9, 5.7, 1.3), (-1.0, -1.0, 5.7, 1.3), (1.1, -1.1, 5.8, 1.4)):
        ball(g, r * s * rnd.uniform(.92, 1.08), (dx * s, dy * s, dz * s), foliage(tone), seg=14)
        for _k in range(9):
            th = rnd.uniform(0, 2 * math.pi); ph = rnd.uniform(.1, 1.45); rr = r * s * .78
            ball(g, r * s * rnd.uniform(.38, .52), (dx * s + rr * math.cos(th) * math.cos(ph), dy * s + rr * math.sin(th) * math.cos(ph), dz * s + rr * math.sin(ph)), foliage(tone), seg=8)
    return g


def bush(x, y, s=1.0, tone="tree2", n=4):
    g = G("bush", (x, y, 0)); rnd = random.Random(int(x * 5 + y * 3))
    for i in range(n): a = 2 * math.pi * i / n; ball(g, rnd.uniform(.6, .8) * s, (math.cos(a) * .55 * s, math.sin(a) * .35 * s, (.55 + rnd.uniform(0, .25)) * s), foliage(tone), seg=12)
    ball(g, .75 * s, (0, 0, .85 * s), foliage(tone), seg=12)
    return g


def topi_ball(g, x, y, r=.8, z=.0):
    rr = random.Random(int(x * 11 + y * 7)); m = foliage("tree"); cyl(g, .55 * r, .45 * r, (x, y, .22 * r + z), mat("brown"), v=12, r2=.45 * r)
    ball(g, r, (x, y, 1.0 * r + z), m, seg=16)
    for k in range(14): th = rr.uniform(0, 6.283); ph = rr.uniform(-.3, 1.3); ball(g, r * rr.uniform(.3, .42), (x + r * .85 * math.cos(th) * math.cos(ph), y + r * .85 * math.sin(th) * math.cos(ph), r + r * .85 * math.sin(ph) + z), m, seg=8)


def topiary(x, y, s=1.0):
    g = G("topiary", (x, y, 0)); cyl(g, .5 * s, .6 * s, (0, 0, .3 * s), mat("brown"), v=12); ball(g, .85 * s, (0, 0, 1.4 * s), mat("tree2", bump=.03), sc=(1, 1, 1.3), seg=14)
    return g


def extrude_poly(g, pts, width, m, loc=(0, 0, 0), bev=.0, rot=(0, 0, 0)):
    """Ép đa giác trong mặt phẳng (x, z) thành khối dày `width` theo trục y (giữa ở y=0); bevel mép."""
    bm = bmesh.new(); vs = [bm.verts.new((x_, -width / 2, z_)) for x_, z_ in pts]; f = bm.faces.new(vs); res = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in res["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.y += width
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=2, affect="EDGES")
    return _obj("poly", bm, loc, rot, m, g, True)


def car(x, y, yaw, body="car", police=False):
    """Xe sedan 3D thật (xem được mọi góc): thân + buồng lái ép từ hình bên, kính, đèn, lưới, bánh có mâm; bản cảnh sát: cửa trắng, sao, thanh đèn."""
    g = G("car", (x, y, 0), yaw); bm = mat(body, coat=.5, bump=0, rough=.3); gl = mat("cartint", pal=(32, 52, 110), coat=.7, bump=0, rough=.1); wh = mat("white", coat=.5, bump=0)
    extrude_poly(g, [(-2.4, .38), (2.35, .38), (2.5, .8), (2.25, 1.02), (1.15, 1.14), (-1.7, 1.18), (-2.42, 1.05)], 1.9, bm, bev=.12)
    extrude_poly(g, [(-1.55, 1.1), (1.15, 1.1), (.55, 1.88), (-1.0, 1.9)], 1.7, gl, bev=.05)
    extrude_poly(g, [(-1.05, 1.84), (.5, 1.84), (.55, 1.95), (-1.0, 1.97)], 1.76, bm, bev=.04)
    for px_, pz_ in ((-1.0, 1.5), (.55, 1.48)): extrude_poly(g, [(px_ - .06, 1.1), (px_ + .06, 1.1), (px_ + .02, 1.9), (px_ - .08, 1.9)], 1.74, bm)
    for sy in (-.87, .87): extrude_poly(g, [(-1.12, 1.2), (.62, 1.2), (.36, 1.78), (-.88, 1.8)], .04, gl, loc=(0, sy, 0))
    extrude_poly(g, [(.6, 1.12), (1.12, 1.12), (.55, 1.84), (.38, 1.8)], 1.55, gl, loc=(.0, 0, 0)); extrude_poly(g, [(-1.5, 1.12), (-1.0, 1.12), (-.95, 1.84), (-1.05, 1.86)], 1.55, gl)
    if police:
        for sy in (-1, 1): extrude_poly(g, [(-1.2, .45), (1.0, .45), (1.0, 1.08), (-1.2, 1.1)], .05, wh, loc=(0, sy * .955, 0))
        for sy in (-1, 1): sg = G("dec", (-.1, sy * .98, .78), 0 if sy < 0 else 180); sg.e.parent = g.e; W_star(sg, .27, (0, 0, 0))
        box(g, (.55, .4, .22), (-.35, -.5, 1.98), glow("polb", (60, 120, 255), 6), bev=.05); box(g, (.55, .4, .22), (-.35, .5, 1.98), glow("polr", (255, 50, 50), 6), bev=.05); box(g, (.5, .6, .2), (-.35, 0, 1.98), glow("polw", (255, 255, 255), 4), bev=.04); box(g, (.9, 1.5, .1), (-.35, 0, 1.92), mat("lamp"), bev=.02)
        box(g, (1.2, 1.0, .08), (2.0, 0, 1.12), mat("car", bump=0), bev=.03)
    for sy in (-1, 1): box(g, (.3, .12, .2), (.7, sy * 1.0, 1.35), bm, bev=.04); box(g, (.35, .05, .06), (-.3, sy * .98, .98), mat("steel"))
    box(g, (.08, 1.1, .32), (2.46, 0, .66), mat("lamp", bump=0), bev=.03)
    for k in range(4): box(g, (.04, .95, .03), (2.5, 0, .55 + k * .07), mat("steel"))
    box(g, (.1, .38, .12), (2.52, 0, .5), mat("white"), bev=.02)
    for sy in (-.7, .7): box(g, (.16, .46, .26), (2.45, sy, .92), glow("head", (255, 226, 160), 5), bev=.06); box(g, (.14, .36, .22), (-2.42, sy, .92), glow("tail", (255, 60, 50), 3), bev=.05)
    for sx in (-1.5, 1.5):
        for sy in (-.98, .98): cyl(g, .48, .36, (sx, sy, .48), mat("lamp"), rot=(90, 0, 0), v=24); cyl(g, .3, .38, (sx, sy, .48), mat("steel"), rot=(90, 0, 0), v=16); cyl(g, .1, .4, (sx, sy, .48), mat("lamp"), rot=(90, 0, 0), v=8)
    return g


def crosswalk(x, y, yaw, n=7):
    g = G("cw", (x, y, .09), yaw)
    for i in range(n): box(g, (.8, 6.5, .04), ((i - (n - 1) / 2) * 1.5, 0, 0), mat("white", bump=0))
    return g


def phone_booth(x, y, yaw=0):
    g = G("phone", (x, y, 0), yaw); box(g, (1.3, 1.3, .2), (0, 0, .1), mat("red")); box(g, (1.4, 1.4, .25), (0, 0, 2.55), mat("red"), bev=.06)
    for sx, sy in ((-.6, -.6), (.6, -.6), (-.6, .6), (.6, .6)): box(g, (.1, .1, 2.4), (sx, sy, 1.3), mat("red"))
    box(g, (1.0, .06, 1.9), (0, -.62, 1.3), glass()); box(g, (1.0, .08, .3), (0, -.66, 2.35), mat("white")); text(g, "PHONE", .22, (0, -.72, 2.35), mat("lamp"), ext=.01)
    return g


def noticeboard(x, y, yaw=0):
    g = G("board", (x, y, 0), yaw); box(g, (2.4, .2, 1.5), (0, 0, 1.4), mat("brown"), bev=.05); box(g, (2.1, .06, 1.2), (0, -.12, 1.4), mat("cork")); box(g, (.12, .12, .8), (-1.0, 0, .4), mat("brown")); box(g, (.12, .12, .8), (1.0, 0, .4), mat("brown"))
    for i, (dx, dz, c) in enumerate(((-.6, 1.6, "white"), (0, 1.3, "yellow"), (.6, 1.6, "white"), (-.3, 1.15, "white"))): box(g, (.45, .02, .35), (dx, -.17, dz - .0), mat(c, bump=0))
    return g


def signpost(x, y, yaw=0):
    g = G("sign", (x, y, 0), yaw); cyl(g, .1, 3.8, (0, 0, 1.9), mat("brown"), v=10); ball(g, .16, (0, 0, 3.85), mat("lamp"), seg=8)
    for z, t in ((3.35, "Police Station"), (2.75, "Crazy Shop"), (2.15, "Residential Area")): box(g, (2.3, .12, .5), (0, -.1, z), mat("wood"), bev=.05); text(g, t, .24, (0, -.18, z), mat("white"), ext=.02)
    return g


def fountain():
    g = G("fountain", (0, 0, 0)); ring(g, 0, 4.9, .5, (0, 0, 0), mat("stone")); ring(g, 4.2, 4.9, 1.0, (0, 0, 0), mat("stone")); ring(g, 4.5, 4.9, 1.08, (0, 0, 0), mat("stone")); cyl(g, 4.2, .05, (0, 0, .62), glow("water", PAL["water"], .7), v=64)
    for i in range(18): a = 2 * math.pi * i / 18; ball(g, .32, (math.cos(a) * 4.8, math.sin(a) * 4.8, .6), mat("tree2", bump=.03), seg=8) if False else None
    cyl(g, .6, 1.5, (0, 0, 1.3), mat("stone"), v=20); cyl(g, 2.1, .45, (0, 0, 2.0), mat("stone"), v=40); ring(g, 1.7, 2.1, .42, (0, 0, 2.0), mat("stone")); cyl(g, 1.75, .05, (0, 0, 2.36), glow("water", PAL["water"], .7), v=40)
    cyl(g, .32, 1.2, (0, 0, 2.8), mat("stone"), v=16); cyl(g, 1.1, .35, (0, 0, 3.45), mat("stone"), v=32); cyl(g, .92, .05, (0, 0, 3.66), glow("water", PAL["water"], .7), v=32); cyl(g, .22, .8, (0, 0, 3.9), mat("stone"), v=12)
    for i in range(10):    # tia nước cong ra ngoài từ tầng giữa và tầng trên
        for rr, zz, tilt in ((1.0, 3.2, 52), (.55, 4.2, 40)):
            jg = G("jet", (0, 0, 0), i * 36); jg.e.parent = g.e; cyl(jg, .07, 1.7, (rr + .45, 0, zz), glow("spray", (190, 228, 255), 1.4), rot=(0, tilt, 0), v=8, r2=.03)
    cyl(g, .13, 2.4, (0, 0, 5.1), glow("spray", (190, 228, 255), 1.4), v=10, r2=.04); ball(g, .22, (0, 0, 6.4), glow("spray", (190, 228, 255), 1.4), seg=8)
    return g


def W_star(g, s, loc=(0, -.2, .1)):
    me = bpy.data.meshes.new("star"); bm = bmesh.new(); pts = [(s * (1 if i % 2 == 0 else .45) * math.sin(math.radians(i * 36)), 0, s * (1 if i % 2 == 0 else .45) * math.cos(math.radians(i * 36))) for i in range(10)]
    vs = [bm.verts.new(p) for p in pts]; f = bm.faces.new(vs); res = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [x for x in res["geom"] if isinstance(x, bmesh.types.BMVert)]: v.co.y -= .22 * s
    bm.normal_update(); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("star", me); bpy.context.collection.objects.link(o); o.location = loc; o.data.materials.append(mat("gold", coat=.3)); sbl.smooth(o); g.put(o)


def shield_shape(g, w, h, depth, loc, m):
    """Khiên: đỉnh phẳng có khía nhẹ, hai bên thẳng rồi cong về mũi nhọn."""
    right = [(1.0, .86), (1.0, -.05), (.93, -.46), (.72, -.82), (.38, -1.02), (0, -1.12)]
    pts = [(0, .98)] + right + [(-x_, y_) for x_, y_ in reversed(right[:-1])] + [(-1.0, .86)]
    me = bpy.data.meshes.new("shield"); bm = bmesh.new(); vs = [bm.verts.new((x_ * w / 2, 0, y_ * h / 2)) for x_, y_ in pts]; f = bm.faces.new(vs); res = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [x for x in res["geom"] if isinstance(x, bmesh.types.BMVert)]: v.co.y -= depth
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(.06, depth * .3), segments=2, affect="EDGES"); bm.normal_update(); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    o = bpy.data.objects.new("shield", me); bpy.context.collection.objects.link(o); o.location = loc; me.materials.append(m)
    if g: g.put(o)
    return o


# ------------------------------------------------------------------ công trình chính
def police():
    g = G("police", (0, 0, 0)); wl = wall("pwall", (238, 234, 238), 5.0, mortar=.9, bump=.25, stain=.12); bl = mat("blue", coat=.2); lav = "frame"
    # khối chính 2 tầng: cánh trái và phải; cánh giữa nhô ra
    box(g, (17, 10, 6.8), (0, 0, 3.4), wl, bev=.12); box(g, (17.6, 10.6, .55), (0, 0, 3.55), bl, bev=.06)          # dải xanh giữa hai tầng
    box(g, (17.6, 10.6, 1.0), (0, 0, 7.15), bl, bev=.08); box(g, (16.4, 9.4, .3), (0, 0, 7.8), mat("blue2"), bev=.05)   # gờ mái xanh
    box(g, (5.5, 4, 1.4), (-5.2, 1.5, 8.5), bl, bev=.1); box(g, (4.2, 3, 1.1), (4.8, -1, 8.4), bl, bev=.1)          # khối kỹ thuật trên mái
    for sx in (-1, 1): box(g, (2.15, 3.2, 6.8), (sx * 2.825, -6.5, 3.4), wl, bev=.1)              # hai trụ hai bên ô cửa rộng 3,5 m
    box(g, (3.5, 3.2, 3.45), (0, -6.5, 5.075), wl, bev=.08)                                          # dầm trên ô cửa (cao 3,35 m)
    box(g, (3.5, 3.1, .08), (0, -6.55, .26), mat("plaza2")); box(g, (3.4, .04, 3.2), (0, -5.03, 1.75), glow("lobby_back", (255, 214, 150), .55)); box(g, (3.4, 2.8, .06), (0, -6.5, 3.3), glow("lobby_ceil", (255, 226, 180), .8))
    box(g, (8.2, 3.6, .55), (0, -6.5, 3.55), bl, bev=.06); box(g, (8.4, 3.8, 1.0), (0, -6.5, 7.15), bl, bev=.08)   # sảnh nhô ra
    for z in (1.8, 5.1):
        for cx in (-7.0, -3.9, 3.9, 7.0): arch_window(g, cx, z, 1.5, 1.9, y=-5.0, frame=lav, arch=False)
    arch_window(g, 0, 5.2, 1.3, 1.5, y=-8.1, frame=lav, arch=False) if False else None
    # cửa chính + mái đón + bậc thềm rộng có tường má + lan can + đèn tường
    DOORS["police"] = door_double(g, 0, -8.15, 3.0, 3.0, hinged=True, base=.3); box(g, (7.2, 1.6, .5), (0, -8.6, 3.6), mat("stone", coat=.2), bev=.08); box(g, (7.0, 1.5, .12), (0, -8.6, 3.38), bl, bev=.03)
    box(g, (7.4, 1.2, .22), (0, -9.0, .19), mat("stone"), bev=.05); box(g, (7.3, 1.2, .1), (0, -10.2, .1), mat("stone"), bev=.04)     # hai bậc xuống: đỉnh 0,30 rồi 0,15 (mặt sân 0,10)
    for sx in (-1, 1):
        box(g, (.8, 3.4, .9), (sx * 4.1, -10.2, .45), mat("stone"), bev=.06); box(g, (1.0, 3.6, .14), (sx * 4.1, -10.2, .95), mat("cream"), bev=.04)
        for k in (-1, 0, 1): cyl(g, .05, 1.0, (sx * 3.6, -10.2 + k * 1.1, 1.45), mat("lamp"), v=6)
        box(g, (.07, 3.4, .07), (sx * 3.6, -10.2, 1.95), mat("lamp"))
    lantern(g, -2.3, -8.05, 2.2); lantern(g, 2.3, -8.05, 2.2)
    # biển POLICE + khiên có sao
    box(g, (7.2, .5, 2.7), (0, -8.18, 5.2), mat("white", coat=.3), bev=.2); box(g, (6.8, .6, 2.3), (0, -8.24, 5.2), bl, bev=.15)
    for dx in (-.03, 0, .03): text(g, "POLICE", 1.55, (dx, -8.62, 5.2 + dx), mat("white", coat=.3), ext=.14)
    sh = G("shield", (0, -8.1, 7.7), 0); sh.e.parent = g.e; shield_shape(sh, 3.6, 4.0, .45, (0, 0, 0), mat("white", coat=.3)); shield_shape(sh, 3.1, 3.5, .45, (0, -.07, -.02), bl); W_star(sh, 1.2, (0, -.5, .15))
    # ăng-ten chữ thập + chảo vệ tinh
    cyl(g, .12, 3.4, (1.2, 1.5, 10.0), mat("lamp"), v=8); box(g, (1.6, .14, .14), (1.2, 1.5, 11.0), mat("lamp")); box(g, (1.0, .12, .12), (1.2, 1.5, 10.4), mat("lamp"))
    dg = G("dish", (-6.2, 0, 10.6), 0); dg.e.parent = g.e; cyl(dg, .12, 1.4, (0, 1.5, -.2), mat("gray"), v=8)
    cyl(dg, 1.5, .45, (0, 1.5, 1.0), mat("white", coat=.3), rot=(-50, 0, 40), v=40, r2=.25); cyl(dg, 1.25, .1, (.12, 1.35, 1.12), mat("gray"), rot=(-50, 0, 40), v=40, r2=.2)
    cyl(dg, .05, 1.5, (.6, 1.0, 1.9), mat("lamp"), rot=(-50, 0, 40), v=6); ball(dg, .14, (.95, .7, 2.5), mat("lamp"), seg=8)
    # tầng kỹ thuật có lưới thông gió trên mái
    for vx, vy in ((-5.2, 1.5), (4.8, -1.0)):
        for k in range(4): box(g, (1.6, .05, .1), (vx - .0, vy - (2.0 if vx < 0 else 1.5) - .03, 8.6 + k * .22), mat("lamp"))
    # cây tỉa tròn, chậu, cọc, băng ghế, trụ nước, đèn, xe, rào
    for bx in (-9.4, -7.2, 7.2, 9.4): topi_ball(g, bx, -7.0, .85)
    for bx in (-5.4, 5.4): topi_ball(g, bx, -7.4, .6)
    for cx in (-3.0, 3.0): cyl(g, .55, .8, (cx, -9.0, .4), mat("topi_pot", pal=(70, 120, 60)), v=14, r2=.5); ball(g, .5, (cx, -9.0, 1.0), foliage("tree"), seg=12)
    for o_ in (bench(5.6, -12.6, 0), hydrant(8.8, -13.0), cone_t(-5.8, -12.9), cone_t(-4.4, -13.2), cone_t(10.4, -13.4), lamp(-11.5, -9.5), lamp(11.8, -11.5), CARS.setdefault("police", car(-8.5, -14.0, -16, "car", police=True)), fence(-20, -9.5, -13.5, -9.5), fence(13.5, -9.5, 20, -9.5)): o_.e.parent = g.e; o_.e.scale = (1.2, 1.2, 1.2) if o_.e.name.startswith("car") else (1, 1, 1)
    return g


def shop():
    g = G("shop", (0, 0, 0)); wl = wall("swall", (244, 214, 160), 4.0, mortar=.9, bump=.25)
    box(g, (14, 9, 4.8), (0, 0, 2.4), wl, bev=.15); box(g, (7.6, 6.4, 2.8), (2.0, 1.1, 6.2), wl, bev=.13)
    box(g, (14.6, 9.6, .8), (0, 0, 4.9), mat("red", coat=.3), bev=.1); box(g, (8.2, 7.0, .7), (2.0, 1.1, 7.75), mat("red", coat=.3), bev=.1)
    # mái hiên sọc (vòm cuốn), có diềm tam giác
    for i in range(9):
        m_ = mat("red", coat=.3) if i % 2 == 0 else mat("white", coat=.3); x_ = (i - 4) * 1.62
        box(g, (1.62, 1.6, .26), (x_, -5.55, 4.78), m_, rot=(-12, 0, 0), bev=.05); box(g, (1.62, 1.4, .26), (x_, -6.7, 4.35), m_, rot=(-30, 0, 0), bev=.05); box(g, (1.62, .26, .55), (x_, -7.35, 4.1), m_, bev=.05)
        cyl(g, .81, .26, (x_, -7.35, 4.0), m_, rot=(90, 0, 0), v=24)
    box(g, (14.2, .3, .25), (0, -7.55, 3.62), mat("red"), bev=.06)
    for sx in (-6.8, 6.8): box(g, (.2, .2, 3.0), (sx, -7.1, 1.5), mat("brown"))
    for cx in (-4.6, 4.8): arch_window(g, cx, 2.1, 2.8, 2.3, y=-4.5, frame="brownf", arch=False)
    door_double(g, -.1, -4.62, 3.0, 3.0, col="brown")
    lantern(g, -2.3, -4.55, 2.4)
    # biển CRAZY SHOP (quả táo đỏ), giỏ xe đẩy, máy lạnh, thùng
    ball(g, 2.8, (-1.8, -5.0, 7.0), mat("redc", coat=.5), sc=(1, .25, .62), seg=36); [text(g, "CRAZY", 1.25, (-1.8 + d_, -5.9, 7.5 + d_), mat("choc"), ext=.22) for d_ in (-.05, .05)]; [text(g, "SHOP", 1.25, (-1.8 + d_, -5.9, 6.3 + d_), mat("choc"), ext=.22) for d_ in (-.05, .05)]; text(g, "CRAZY", 1.25, (-1.8, -6.05, 7.5), mat("gold", coat=.3), ext=.2); text(g, "SHOP", 1.25, (-1.8, -6.05, 6.3), mat("gold", coat=.3), ext=.2)
    cm = mat("red", coat=.4); cx0, cy0, cz0 = -1.8, -5.0, 8.5
    cg = G("cart", (cx0, cy0, cz0), 0); cg.e.parent = g.e
    for k in range(-3, 4): box(cg, (.05, 1.7, .05), (k * .42, 0, .2), cm)
    for zz in (.2, 1.55): box(cg, (3.6, .07, .07), (0, -.95, zz), cm); box(cg, (3.6, .07, .07), (0, .95, zz), cm); box(cg, (.07, 1.9, .07), (-1.75, 0, zz), cm); box(cg, (.07, 1.9, .07), (1.75, 0, zz), cm)
    for k in range(-4, 5):
        for sy in (-.95, .95): box(cg, (.04, .04, 1.35), (k * .42, sy, .88), cm)
    for sx in (-1.75, 1.75):
        for k in range(-2, 3): box(cg, (.04, .04, 1.35), (sx, k * .4, .88), cm)
    for zz in (.6, 1.0): box(cg, (3.6, .04, .04), (0, -.95, zz), cm); box(cg, (3.6, .04, .04), (0, .95, zz), cm)
    box(cg, (.1, .1, 1.0), (-1.9, 0, 1.6), cm, rot=(0, 35, 0)); box(cg, (1.0, .1, .1), (-2.3, 0, 2.05), cm)
    for sx in (-1.2, 1.2): ball(cg, .16, (sx, 0, -.1), mat("lamp"), seg=8); cyl(cg, .12, .12, (sx, 0, .02), mat("lamp"), v=8)
    box(g, (3.4, 2.2, 1.9), (4.4, 2.4, 9.2), mat("stone"), bev=.08); cyl(g, .7, .1, (4.4, 1.25, 9.2), mat("lamp"), rot=(90, 0, 0), v=24)
    for k in range(-2, 3): box(g, (1.5, .06, .06), (4.4, 1.2, 9.2 + k * .22), mat("gray"))
    box(g, (2.6, 1.7, 1.5), (4.4, 2.4, 9.0), mat("stone"), bev=.06); box(g, (1.4, .06, 1.1), (4.4, 1.5, 9.0), mat("gray"))
    # bảng SALE 50%, hộp báo đỏ, thùng gỗ, chậu cây
    box(g, (1.7, .16, 2.2), (4.9, -6.9, 1.3), mat("brown"), rot=(-8, 0, 0), bev=.05); box(g, (1.5, .02, 2.0), (4.9, -7.05, 1.3), mat("choc"), rot=(-8, 0, 0)); text(g, "SALE\n50%", .5, (4.9, -7.12, 1.45), mat("white"), rot=(82, 0, 0), ext=.03)
    box(g, (.9, .8, 1.9), (-3.5, -5.2, .95), mat("red"), bev=.05); box(g, (.6, .04, .5), (-3.5, -5.62, 1.3), mat("white")); box(g, (2.0, 1.0, 1.0), (-5.4, -5.2, .5), mat("crate"), bev=.04)
    box(g, (1.6, 1.0, 1.1), (6.2, -5.3, .55), mat("crate"), bev=.04); planter(-6.3, -6.4, 1.1); planter(6.8, -6.4, 1.0)
    for o_ in (lamp(8.8, -8.2), lamp(-9.8, -6.6), hydrant(10.6, -7.0), bench(-8.8, -9.0, 0)): o_.e.parent = g.e
    for bx in (-8.0, 8.0): topi_ball(g, bx, -4.8, .9)
    for o_ in (fence(-14, -11.0, -6, -11.0), fence(8, -11.0, 15, -11.0)): o_.e.parent = g.e
    box(g, (2.6, 1.0, 1.1), (-5.6, -6.6, .55), mat("crate"), bev=.05); box(g, (2.4, .8, .15), (-5.6, -6.6, 1.15), mat("brown"), bev=.03); bush(-8.6, -5.0, .9); bush(9.0, -5.2, .8)
    return g


def hall():
    """Toà thị chính + tháp đồng hồ (mẫu: mái ngói đỏ, cửa vòm, tháp hai tầng, mái chóp có núm)."""
    g = G("hall", (0, 0, 0)); wl = wall("hwall", (236, 190, 128), 4.5, mortar=.9, bump=.3); rf = mat("roofred", coat=.2)
    box(g, (22, 11, 8.4), (0, 0, 4.2), wl, bev=.15); box(g, (22.6, 11.6, .5), (0, 0, 8.6), mat("cream"), bev=.05)
    prism(g, 22, 11.5, 3.2, (0, 0, 8.6), rf, over=.7)   # mái hông + đầu hồi sảnh
    box(g, (8.4, 3.2, 8.2), (0, -6.6, 4.1), wl, bev=.12); box(g, (9.0, 3.5, .5), (0, -6.6, 8.4), mat("cream"), bev=.05)
    for cx in (-8.4, -5.6, 5.6, 8.4):
        for z in (2.3, 5.8): arch_window(g, cx, z, 1.3, 1.9, y=-5.5, frame="frame2", shutter="blue")
    for cx in (-2.4, 2.4): arch_window(g, cx, 5.8, 1.3, 1.9, y=-8.15, frame="frame2")
    cyl(g, 1.3, .3, (0, -8.3, 3.1), mat("cream"), rot=(90, 0, 0), v=28)
    door_double(g, 0, -8.2, 3.0, 3.4, col="brown", handle=True); cyl(g, 1.7, .3, (0, -8.25, 3.45), mat("lamp"), rot=(90, 0, 0), v=28) if False else None
    for i in range(3): box(g, (6.4 - i * .1, 1.2, .22), (0, -9.5 - i * .55, .11 + i * .22), mat("stone"), bev=.05)
    # tháp đồng hồ phía sau
    box(g, (6.2, 6.2, 5.0), (0, 1.5, 11.0), wl, bev=.12); box(g, (6.8, 6.8, .7), (0, 1.5, 13.8), mat("roofred"), bev=.06)
    box(g, (5.4, 5.4, 6.0), (0, 1.5, 17.0), wl, bev=.12); box(g, (6.0, 6.0, .8), (0, 1.5, 20.3), mat("roofred"), bev=.06)
    bpy.ops.mesh.primitive_cone_add(radius1=4.6, radius2=0.02, depth=6.4, vertices=4, location=(0, 1.5, 23.9), rotation=(0, 0, math.radians(45))); r = bpy.context.active_object; r.data.materials.append(rf); sbl.smooth(r); g.put(r)
    ball(g, .5, (0, 1.5, 27.4), mat("gold", coat=.4), sc=(1, 1, 1.4), seg=12)
    for sx, sy, rz in ((0, -1.25, 0), (0, 4.25, 180), (-2.75, 1.5, 90), (2.75, 1.5, -90)):
        cl = G("face", (sx, sy, 17.2), rz); cl.e.parent = g.e; cyl(cl, 2.0, .3, (0, 0, 0), mat("clock"), rot=(90, 0, 0), v=48); cyl(cl, 2.25, .22, (0, .02, 0), mat("brown", coat=.3), rot=(90, 0, 0), v=48)
        for k in range(12): a = 2 * math.pi * k / 12; box(cl, (.07, .05, .26 if k % 3 == 0 else .16), (math.sin(a) * 1.65, -.2, math.cos(a) * 1.65), mat("lamp"), rot=(0, -math.degrees(a), 0))
        box(cl, (.14, .06, 1.2), (0, -.22, .55), mat("lamp")); box(cl, (.12, .06, .9), (.4, -.22, .15), mat("lamp"), rot=(0, 50, 0))
    for sx, sy, rz in ((0, -1.3, 0),): arch_window(g, 0, 11.3, 1.2, 1.9, y=-1.4, frame="frame2")
    return g


def townhouse(x, y, yaw, w=9, d=8, floors=3, wall_rgb=(238, 200, 148), roof="roofred", awning=False, seed=1):
    PLACED.append((x, y, 7.5)); rnd = random.Random(seed); g = G("th", (x, y, 0), yaw); fh = 3.3; h = floors * fh; wl = wall(f"tw{wall_rgb}", wall_rgb, 6.0, mortar=.92, bump=.2)
    box(g, (w, d, h), (0, 0, h / 2), wl, bev=.12)
    for k in range(1, floors): box(g, (w + .3, d + .3, .22), (0, 0, k * fh), mat("cream"), bev=.04)
    box(g, (w + .6, d + .6, .4), (0, 0, h + .1), mat("cream"), bev=.05)
    prism(g, w, d, 3.0 + rnd.uniform(0, 1), (0, 0, h + .3), tile(roof), ridge_x=rnd.random() < .5, over=.5)
    n = max(2, int(w // 3)); xs = [(-w / 2 + (i + .5) * w / n) for i in range(n)]
    for fl in range(floors):
        for cx in xs:
            if fl == 0 and abs(cx - xs[len(xs) // 2]) < .1:
                door_double(g, cx, -d / 2, 1.8, 2.4, col="brown", handle=True); continue
            arch_window(g, cx, fl * fh + 1.9, 1.15, 1.6, y=-d / 2, frame=rnd.choice(("frame", "frame2", "brownf")), shutter=rnd.choice((None, "blue", "red")))
    if awning:
        for i in range(8): box(g, (w / 8, 1.8, .14), (-w / 2 + (i + .5) * w / 8, -d / 2 - 1.0, 2.9), mat("red") if i % 2 == 0 else mat("white"), rot=(-18, 0, 0))
    box(g, (.9, .9, 2.2), (w * .3, d * .2, h + 2.4), mat("brown"), bev=.04)
    return g


def house(x, y, yaw, w=7.5, d=6.5, roof="roofblue", wall_rgb=(240, 204, 150), seed=1):
    """Nhà ở: chân đá, tường gạch, mái ngói dốc có cửa mái (dormer), ống khói, hiên cột, hộp hoa, cánh phụ chữ L (một nửa số nhà)."""
    PLACED.append((x, y, 6.5)); rnd = random.Random(seed); g = G("house", (x, y, 0), yaw); h = 4.2; wl = wall(f"hw{wall_rgb}", wall_rgb, 6.0, mortar=.92, bump=.18); rm = tile(roof)
    box(g, (w + .3, d + .3, .7), (0, 0, .35), mat("stone"), bev=.05); box(g, (w, d, h), (0, 0, h / 2 + .3), wl, bev=.12); box(g, (w + .4, d + .4, .22), (0, 0, h + .4), mat("cream"), bev=.04)
    prism(g, w, d, 3.4, (0, 0, h + .5), rm, over=.6)
    # cửa mái nhô lên ở mặt trước
    box(g, (1.9, 1.4, 1.6), (-w * .18, -d * .27, h + 1.5), wl, bev=.06); prism(g, 1.9, 1.5, 1.1, (-w * .18, -d * .27, h + 2.2), rm, ridge_x=False, over=.25); arch_window(g, -w * .18, h + 1.5, .9, 1.0, y=-d * .27 - .72, frame="frame", arch=False)
    if seed % 2 == 0:   # cánh phụ chữ L
        box(g, (w * .5, d * .75, h * .78), (w * .62, -d * .1, h * .39 + .3), wl, bev=.1); prism(g, w * .5, d * .75, 2.4, (w * .62, -d * .1, h * .78 + .45), rm, ridge_x=False, over=.45)
        arch_window(g, w * .62, 2.5, 1.1, 1.4, y=-d * .47, frame="frame", arch=False, shutter="white")
    door_double(g, -w * .27, -d / 2 + .1, 1.5, 2.3, col="door", handle=False)
    for cx in (w * .12, w * .38): arch_window(g, cx, 2.5, 1.2, 1.5, y=-d / 2 + .1, frame="frame", arch=False, shutter="white"); box(g, (1.4, .35, .3), (cx, -d / 2 - .3, 1.4), mat("brown")); [ball(g, .15, (cx + k * .35, -d / 2 - .34, 1.65), mat(rnd.choice(("flowerp", "flowery", "flowerr")), bump=0), seg=6) for k in (-1, 0, 1)]
    for sx in (-1, 1): box(g, (.18, .18, 2.4), (-w * .27 + sx * 1.1, -d / 2 - 1.1, 1.5), mat("white"))
    box(g, (2.8, 1.6, .2), (-w * .27, -d / 2 - .8, 2.7), rm, rot=(-12, 0, 0), bev=.04); box(g, (2.6, 1.6, .15), (-w * .27, -d / 2 - 1.0, .1), mat("stone"), bev=.04)
    box(g, (.9, .9, 2.6), (w * .3, d * .2, h + 2.7), mat("stone"), bev=.04); box(g, (1.1, 1.1, .2), (w * .3, d * .2, h + 4.0), mat("brown"), bev=.03)
    return g


def fence(x0, y0, x1, y1, white=False):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) / .9); g = G("fence", (0, 0, 0)); m_ = mat("white") if white else mat("wood")
    for i in range(n + 1):
        t = i / max(n, 1); px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; box(g, (.18, .18, 1.1), (px, py, .55), m_, bev=.04)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0)); L = math.hypot(x1 - x0, y1 - y0)
    for z in (.45, .85): box(g, (L, .09, .13), ((x0 + x1) / 2, (y0 + y1) / 2, z), m_, rot=(0, 0, ang))
    return g


def water_tower(x, y):
    g = G("wtower", (x, y, 0))
    for sx in (-2.4, 2.4):
        for sy in (-2.4, 2.4): box(g, (.32, .32, 13.0), (sx, sy, 6.6), mat("gray"))
    for z in (3.5, 7.5, 11.0):
        for a_, b_ in (((0, -2.4), (5.1, .16)), ((0, 2.4), (5.1, .16))): box(g, (b_[0], .16, .16), (0, a_[1], z), mat("gray"))
        box(g, (.16, 5.1, .16), (-2.4, 0, z), mat("gray")); box(g, (.16, 5.1, .16), (2.4, 0, z), mat("gray"))
    cyl(g, 3.7, 5.2, (0, 0, 15.6), mat("stone", coat=.25), v=40); cyl(g, 3.2, 1.8, (0, 0, 19.1), mat("stone"), v=40, r2=.3); cyl(g, 1.0, .9, (0, 0, 20.6), mat("gray"), v=16)
    for z in (13.6, 17.4): ring(g, 3.7, 3.85, .22, (0, 0, z), mat("gray"), v=40)
    text(g, "WEIRD\nTOWN", 1.45, (0, -3.78, 15.6), mat("brown"), ext=.1)
    return g


def cloud(x, y, z, s=1.0):
    g = G("cloud", (x, y, z))
    for dx, dz, r in ((-3, 0, 3), (0, 1.2, 4.2), (3.6, 0, 3.4), (6.4, -.3, 2.5), (-5.8, -.3, 2.4), (1.4, 2.6, 2.6)): ball(g, r * s, (dx * s, 0, dz * s), glow("cloud", (255, 255, 255), .85), sc=(1.1, .8, .85), seg=16)
    return g


def skyline(cx_list):
    cols = ((196, 170, 150), (186, 160, 170), (170, 176, 200), (200, 176, 140)); roofs = ((150, 90, 110), (110, 100, 170), (170, 100, 100))
    for i, (x, y, w, h) in enumerate(cx_list):
        g = G("far", (x, y, 0)); fog = .5
        c = mat(f"far{i % 4}", pal=tuple(int(v * (1 - fog) + sk * fog) for v, sk in zip(cols[i % 4], (160, 195, 235))), bump=0); r = mat(f"farr{i % 3}", pal=tuple(int(v * (1 - fog) + sk * fog) for v, sk in zip(roofs[i % 3], (160, 195, 235))), bump=0)
        box(g, (w, w * .8, h), (0, 0, h / 2), c, bev=.3); prism(g, w, w * .8, w * .55, (0, 0, h), r, over=.4)
        for k in range(int(h // 5)): [box(g, (.9, .2, 1.3), (cx_, -w * .4 - .05, 3 + k * 4.6), mat("far_win", pal=(150, 190, 235), bump=0)) for cx_ in (-w * .25, w * .25)]
        if i % 3 == 0: cyl(g, w * .18, h * .5, (w * .35, 0, h + w * .5), c, v=10)


# ------------------------------------------------------------------ cả thị trấn
def build_town():
    box(None, (500, 500, .4), (0, 0, -.2), ground())
    ring(None, 15.0, 23.4, .06, (0, 0, 0), mat("asphalt", bump=.003, nscale=40)); ring(None, 14.0, 15.0, .24, (0, 0, 0), mat("curb")); ring(None, 23.4, 24.2, .24, (0, 0, 0), mat("curb")); ring(None, 0, 14.0, .16, paver("plaza", PAL["plaza"], 2.2) and (0, 0, 0), paver("plaza", PAL["plaza"], 2.2))
    for r_, w_ in ((6.2, .25), (9.6, .25), (12.4, .5)): ring(None, r_, r_ + w_, .2, (0, 0, 0), mat("plaza2"))
    ring(None, 6.5, 8.6, .2, (0, 0, 0), mat("tree2", bump=.03)); rf_ = random.Random(5)
    for _i in range(110): a_ = rf_.uniform(0, 2 * math.pi); r_ = rf_.uniform(6.7, 8.4); ball(None, rf_.uniform(.1, .17), (math.cos(a_) * r_, math.sin(a_) * r_, .34), mat(rf_.choice(("flowerp", "flowery", "flowerr", "white")), bump=0), seg=6)
    for _i in range(26): a_ = 2 * math.pi * _i / 26; bush(math.cos(a_) * 7.6, math.sin(a_) * 7.6, .55, "tree2", n=3)
    ring(None, 21.7, 29, .08, (0, 0, 0), paver("sidew", (206, 190, 166), 1.6)) if False else None
    for ang, ln in ((90, 44), (-90, 64), (0, 70), (180, 70)):
        a = math.radians(ang); c, s_ = math.cos(a), math.sin(a); cx, cy = c * (23.5 + ln / 2), s_ * (23.5 + ln / 2); horiz = abs(c) > .5
        box(None, (ln if horiz else 8.6, 8.6 if horiz else ln, .06), (cx, cy, .03), mat("asphalt", bump=.003, nscale=40))
        for sgn in (-1, 1):
            off = 4.5 * sgn; bx = cx + (-s_ * off); by = cy + (c * off); box(None, (ln if horiz else .7, .7 if horiz else ln, .22), (bx, by, .11), mat("curb"))
            ox = -s_ * (off + sgn * 3.2); oy = c * (off + sgn * 3.2); box(None, (ln if horiz else 5.4, 5.4 if horiz else ln, .12), (cx + ox, cy + oy, .06), paver("sidew", (206, 190, 166), 1.6))
    for i in range(52):
        if i % 2: continue
        a = 2 * math.pi * i / 52; g = G("dash", (math.cos(a) * 19.2, math.sin(a) * 19.2, .08), math.degrees(a) + 90); box(g, (1.6, .18, .02), (0, 0, 0), mat("yellowc", bump=0))
    for ang in (90, -90, 0, 180): a = math.radians(ang); crosswalk(math.cos(a) * 28, math.sin(a) * 28, ang)
    box(None, (28, 24, .1), (-33.5, 22.2, .05), paver('terr', (214, 198, 172), 2.0), rot=(0, 0, 58), bev=.03); box(None, (26, 24, .1), (33.5, 22.2, .05), paver('terr', (214, 198, 172), 2.0), rot=(0, 0, -58), bev=.03)
    fountain()
    for ang in (45, 135, 225, 315): a = math.radians(ang); bench(math.cos(a) * 11.2, math.sin(a) * 11.2, ang + 90); planter(math.cos(a) * 11.2 + 2.0, math.sin(a) * 11.2, .8); planter(math.cos(a) * 11.2 - 2.0, math.sin(a) * 11.2, .8)
    for ang in (0, 45, 90, 135, 180, 225, 270, 315): a = math.radians(ang + 22); lamp(math.cos(a) * 13.0, math.sin(a) * 13.0)
    # toà nhà chính
    h_ = hall(); h_.e.location = (0, 40, 0)
    p = police(); p.e.location = (-38, 25, 0); p.e.rotation_euler[2] = math.radians(58)
    if os.environ.get("WT_DOOR_OPEN"): key_door("police", 1, float(os.environ["WT_DOOR_OPEN"]))
    s = shop(); s.e.location = (38, 25, 0); s.e.rotation_euler[2] = math.radians(-58)
    car(-16, -24, 0, "red"); car(28, -22, 180, "yellowc")
    for hx in (-22, 22, -40, 40): hydrant(hx, -6.5)
    for hx in (-30, -38, 26): cone_t(hx, -7.3) if hx < 0 else None
    phone_booth(15.5, 11.5, 200); noticeboard(18.5, 14.5, 190); signpost(-17, -19.5, 20); trash(12.5, -11.5); bollard(-12.4, -14.5); bollard(12.4, -14.5)
    water_tower(52, 46)
    # khu nhà ở: hàng sau tháp, hai bên đường, và rìa
    pal = ((238, 200, 148), (240, 190, 150), (246, 210, 140), (232, 172, 140), (230, 196, 170)); roofs = ("roofred", "roofpurple", "roofblue"); k = 0
    for hx, hy, w_, fl in ((-26, 44, 9, 4), (-40, 44, 10, 3), (26, 44, 9, 3), (40, 44, 10, 4), (-54, 44, 9, 3), (54, 44, 9, 3), (-14, 56, 11, 4), (14, 56, 11, 3), (0, 62, 12, 4), (-32, 58, 10, 3), (32, 58, 10, 3), (-48, 58, 9, 3), (48, 58, 10, 3)):
        if math.hypot(abs(hx) - 38, hy - 25) < 24: continue
        townhouse(hx, hy, 180, w=w_, d=8, floors=fl, wall_rgb=pal[k % 5], roof=roofs[k % 3], awning=(k % 4 == 0), seed=k); k += 1
    for hx, hy, yw in ((-62, 12, 90), (-62, 28, 90), (-62, -8, 90), (-62, -24, 90), (64, 24, 270), (64, 40, 270), (64, -6, 270), (64, -22, 270)):
        house(hx, hy, yw, roof=roofs[(k + 2) % 3], wall_rgb=pal[k % 5], seed=k); k += 1
    # cây, bụi, đèn, hàng rào
    rnd = random.Random(3)
    for _ in range(90):
        x, y = rnd.uniform(-100, 100), rnd.uniform(-52, 96); r = math.hypot(x, y)
        if r < 32 or abs(x) < 7 or (abs(y) < 7 and abs(x) < 80): continue
        if (-52 < x < -16 or 16 < x < 50) and -4 < y < 24: continue
        if 12 < abs(x) < 80 and -75 < y < 24: continue
        if 34 < y < 72 and abs(x) < 64: continue
        if math.hypot(abs(x) - 34, y - 21) < 22 or (abs(x) < 34 and 10 < y < 30): continue
        tree(x, y, rnd.uniform(.9, 1.5), rnd.choice(("tree", "tree2")))
    for tx, ty in ((-9, 33), (9, 33)): tree(tx, ty, 1.0)
    for sgn in (-1, 1):
        for i in range(5):
            if sgn < 0 and i == 1: continue
            lamp(sgn * (27 + i * 9), -5.0 if i % 2 else 5.0)
    for x in (-40, -34, 38, 44): bush(x, -4.4, 1.0); bush(x + 3, 4.2, 1.0)
    # khu nhà ở phía Nam (theo mẫu square-3d): phố ngang y=-44, hai hàng nhà quay mặt ra phố, hàng rào trắng, cây, bụi, đèn
    box(None, (170, 8.6, .06), (0, -44, .035), mat("asphalt", bump=.003, nscale=40))
    for sgn in (-1, 1):
        [box(None, (76, .7, .22), (cx_, -44 + sgn * 4.5, .11), mat("curb")) for cx_ in (-48, 48)]; box(None, (170, 3.4, .12), (0, -44 + sgn * 6.2, .06), paver("sidew", (206, 190, 166), 1.6)) if False else box(None, (76, 3.4, .12), (-48, -44 + sgn * 6.2, .06), paver("sidew", (206, 190, 166), 1.6)); box(None, (76, 3.4, .12), (48, -44 + sgn * 6.2, .06), paver("sidew", (206, 190, 166), 1.6))
    for xx in range(-80, 81, 6):
        if abs(xx) > 9: box(None, (2.6, .16, .02), (xx, -44, .08), mat("white", bump=0))
    crosswalk(-6.5, -44, 90, 5); crosswalk(6.5, -44, 90, 5)
    for sgn in (-1, 1):
        for xx in (-20, -8, 8, 20): lamp(sgn * 0 + xx * 1.0 + (3 if xx > 0 else -3), -44 + 5.6 * (1 if xx % 16 == 8 else -1))
    rowA = (-70, -56, -42, -28, -16, 16, 28, 42, 56, 70); rowB = (-72, -58, -44, -30, -16, 16, 30, 44, 58, 72)
    for i, hx in enumerate(rowA):
        house(hx, -31, 0, roof=roofs[(i + 1) % 3], wall_rgb=pal[(i + 2) % 5], seed=100 + i)
        fence(hx - 4.5, -35.4, hx + 4.5, -35.4, white=True); bush(hx - 3.2, -34.2, .55, n=3); bush(hx + 3.4, -34.0, .6, n=3)
    for i, hx in enumerate(rowB):
        house(hx, -57, 180, roof=roofs[(i + 2) % 3], wall_rgb=pal[(i + 4) % 5], seed=200 + i)
        fence(hx - 4.5, -52.6, hx + 4.5, -52.6, white=True); bush(hx - 3.4, -53.8, .55, n=3); bush(hx + 3.2, -54.0, .6, n=3)
    for tx in (-77, -63, -49, -35, -22, 22, 35, 49, 63, 77): tree(tx, -30.5, .8); tree(tx + 1, -58.5, .8); bush(tx + 3.5, -26.5, .9); bush(tx + 3.5, -62.5, .9)
    for tx in (-76, -62, -48, -34, 34, 48, 62, 76): tree(tx, -47.5, .55)
    for yy in (-31, -57, -70, -84): tree(-90, yy, 1.0); tree(90, yy, 1.0)
    for tx in range(-80, 81, 20): tree(tx, -78, 1.05) if abs(tx) > 6 else None
    fills = [(0, 40, 22), (-38, 25, 20), (38, 25, 20), (-31, 17, 12), (31, 17, 12), (52, 46, 8)]
    def free(x, y):
        if math.hypot(x, y) < 30 or abs(x) < 10.5 and y < 24 or abs(y) < 9.5 and abs(x) < 95 or abs(y + 44) < 10: return False
        return not any(math.hypot(x - a, y - b) < r for a, b, r in fills + [(px, py, pr) for px, py, pr in PLACED])
    rf = random.Random(11); n_ = 0
    for _ in range(2600):
        x, y = rf.uniform(-95, 95), rf.uniform(-70, 85)
        if not free(x, y): continue
        k_ = rf.random()
        if k_ < .5: bush(x, y, rf.uniform(.6, 1.1), rf.choice(("tree", "tree2")), n=3)
        elif k_ < .75: tree(x, y, rf.uniform(.6, .9), rf.choice(("tree", "tree2")))
        else: topiary(x, y, rf.uniform(.5, .8))
        n_ += 1
        if n_ > 170: break
    for lx, ly in ((-15, -3), (16, -6)): c_ = L2W((38, 25), -58, lx, ly); tree(c_[0], c_[1], 1.35, "tree")
    for lx, ly in ((16, -4), (-16, -7)): c_ = L2W((-38, 25), 58, lx, ly); tree(c_[0], c_[1], 1.3, "tree2")
    # trời, mây, nhà cao xa, đồi
    for cx, cy, cz, sc in ((-40, 110, 58, 1.7), (40, 130, 70, 2.0), (95, 90, 52, 1.3), (-95, 100, 64, 1.5), (0, 150, 82, 1.9), (-130, 140, 60, 1.6), (125, 135, 62, 1.5)): cloud(cx, cy, cz, sc)
    skyline([(-230 + i * 22 + (i * 7 % 5), 250 + (i * 3 % 4) * 10, 14 + (i * 5 % 4), 18 + (i * 11 % 15)) for i in range(22)])
    for i, (mx, my, mh, mr) in enumerate(((-150, 300, 70, 90), (-40, 330, 95, 110), (90, 310, 78, 95), (190, 290, 62, 80), (-230, 280, 55, 70))):
        g = G("mount", (mx, my, 0)); cyl(g, mr, mh, (0, 0, mh / 2 - 6), mat("mount", pal=(112, 140, 196), bump=0), v=18, r2=mr * .08)
    for i in range(-6, 7): h = random.Random(i).uniform(14, 28); g = G("hill", (i * 40, 190, 0)); ball(g, 36, (0, 0, h - 36 + 8), mat("grass2", bump=0), sc=(1.5, 1, .55), seg=24)


def lighting():
    sc = bpy.context.scene
    w = bpy.data.worlds.new("sky"); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes
    out = N.new("ShaderNodeOutputWorld"); bg = N.new("ShaderNodeBackground"); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); rp = N.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sp.inputs["Vector"]); nt.links.new(sp.outputs["Z"], rp.inputs["Fac"]); rp.color_ramp.elements[0].position = .5; rp.color_ramp.elements[0].color = (*W.lin(130, 188, 250), 1); rp.color_ramp.elements[1].position = .62; rp.color_ramp.elements[1].color = (*W.lin(62, 134, 252), 1)
    nt.links.new(rp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.1; nt.links.new(bg.outputs["Background"], out.inputs["Surface"]); sc.world = w
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 5.5; sun.angle = math.radians(4); sun.color = (1, .94, .84); so = bpy.data.objects.new("sun", sun); bpy.context.collection.objects.link(so); so.rotation_euler = (math.radians(50), math.radians(10), math.radians(-38))
    try: sc.view_settings.look = "Medium High Contrast"
    except Exception: pass
    try: sc.eevee.use_shadows = True; sc.eevee.use_raytracing = True
    except Exception: pass


# vật rời cắt từ mẫu, đặt theo TOẠ ĐỘ MÀN HÌNH của ảnh mẫu: (tên, hộp trong ảnh mẫu (x0,y0,x1,y1), cỡ ảnh mẫu, độ sâu so với máy quay)
PLATES = dict(police=[("police-tree-l", (87, 232, 187, 345), 27.0), ("police-tree-r", (692, 100, 835, 350), 27.0), ("police-lamp-l", (145, 225, 195, 350), 22.0), ("police-bushes-l", (225, 352, 435, 415), 15.8), ("police-bushes-r", (617, 322, 720, 390), 15.8), ("police-bench", (652, 385, 710, 430), 13.6), ("police-cones-l", (325, 385, 400, 443), 12.0), ("police-hydrant-r", (715, 382, 812, 448), 12.4), ("police-car", (15, 340, 320, 475), 10.5), ("police-lamp-r", (735, 205, 790, 430), 13.0)])
REFSZ = dict(police=(835, 505))


PINS = dict(police=[("police", (15, 340, 320, 475), 12.8, 0.85)])      # xe 3D thật đặt theo màn hình ảnh mẫu: (khoá xe, hộp trong ảnh mẫu, độ sâu, hệ số hướng sang phải)


def pin_cars(view, cam, lens):
    """Đặt xe 3D (xoay được mọi góc) tại đúng chỗ trên màn hình như ảnh mẫu: lấy điểm đáy-giữa của hộp rồi tính vị trí thế giới ở độ sâu d; đầu xe hướng sang phải-và-về phía máy."""
    if view not in PINS: return
    bpy.context.view_layer.update(); M = cam.matrix_world; C = M.translation.copy(); rw, rh = REFSZ[view]; sw = 36.0; sh = sw * 9 / 16
    for key, (x0, y0, x1, y1), d, kr in PINS[view]:
        c = CARS.get(key)
        if not c: continue
        u, v = (x0 + x1) / 2 / rw, 1 - y1 / rh; P = M @ Vector(((u - .5) * sw / lens * d, (v - .5) * sh / lens * d, -d)); right = (M.to_3x3() @ Vector((1, 0, 0))); right.z = 0; right.normalize(); toc = C - P; toc.z = 0; toc.normalize()
        D = right * kr + toc * .35; D.normalize(); wm = c.e.matrix_world.copy(); c.e.parent = None; c.e.matrix_world = wm
        c.e.location = (P.x, P.y, 0.0); c.e.rotation_euler = (0, 0, math.atan2(D.y, D.x)); c.e.scale = (1.2, 1.2, 1.2)


def put_plates(view, cam, lens):
    """Đặt các tấm vật rời sao cho trên màn hình chúng nằm đúng chỗ/đúng cỡ như trong ảnh mẫu."""
    if view not in PLATES or not os.environ.get("WT_PLATES"): return []
    out_ = []; bpy.context.view_layer.update(); M = cam.matrix_world; C = M.translation.copy(); rw, rh = REFSZ[view]; sw = 36.0; sh = sw * 9 / 16
    for name, (x0, y0, x1, y1), d in PLATES[view]:
        u, v = (x0 + x1) / 2 / rw, 1 - y1 / rh                                  # đáy-giữa theo màn hình (v: 0 = dưới)
        loc_cam = Vector(((u - .5) * sw / lens * d, (v - .5) * sh / lens * d, -d)); P = M @ loc_cam
        wd = (x1 - x0) / rw * (sw / lens * d); ht = (y1 - y0) / rh * (sh / lens * d)
        hv = C - P; th = math.atan2(hv.x, -hv.y)
        out_.append(decal(None, name, wd, ht, (P.x, P.y, P.z + ht / 2), alpha=True, rot=(0, 0, math.degrees(th))))
    return out_


def L2W(P, yaw, x, y, z=0.0):
    """Toạ độ cục bộ của công trình (đặt ở P, quay yaw độ quanh Z; mặt trước = -Y) → toạ độ thế giới."""
    t = math.radians(yaw); return (P[0] + x * math.cos(t) - y * math.sin(t), P[1] + x * math.sin(t) + y * math.cos(t), z)


VIEWS = dict(
    wide=((0, -86, 15), (0, 18, 9), 26, "toàn cảnh nhìn từ phía Nam"),
    aerial=((0, -72, 38), (0, 12, 2), 27, "nhìn từ trên cao"),
    plaza=((0, -33, 4.4), (0, 12, 7.5), 28, "quảng trường: đài phun nước + toà thị chính"),
    police=(L2W((-38, 25), 58, -2.5, -27.5, 2.1), L2W((-38, 25), 58, 1.5, -8, 4.1), 28, "đồn cảnh sát"),
    shop=(L2W((38, 25), -58, 6, -27.5, 2.1), L2W((38, 25), -58, 0, -7, 3.9), 28, "Crazy Shop"),
)

if __name__ == "__main__":
    import os
    a = sys.argv[sys.argv.index("--") + 1:]; out = Path(a[0]); out.mkdir(parents=True, exist_ok=True); want = [x for x in a[1:] if x in VIEWS or x == "all"] or ["wide"]
    if "all" in want: want = list(VIEWS)
    sbl.reset(); sc = sbl.setup_render(1280, 720, samples=48); lighting(); build_town()
    if W.CYC:
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(os.environ.get("WT_SAMPLES", "48")); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
    for v in want:
        loc, tgt, lens, _ = VIEWS[v]; cam_ = sbl.camera(loc, tgt, lens=lens, focus=tgt if v in ("police", "shop") else None, fstop=float(os.environ.get("WT_FSTOP", "0.4"))); pin_cars(v, cam_, lens); pl_ = put_plates(v, cam_, lens) or []; sbl.render(out / f"town-{v}.png"); print("TOWN", v)
        for o_ in pl_: bpy.data.objects.remove(o_, do_unlink=True)
