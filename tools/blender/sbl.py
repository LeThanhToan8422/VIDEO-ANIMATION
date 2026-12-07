"""Thư viện dựng 3D bằng Blender (chạy bên trong Blender: blender -b -P script.py). Nhân vật = đầu cầu + thân VIÊN THUỐC cao hẹp + tay/chân là dây (đường cong có độ dày),
tô bóng toon (Shader-to-RGB + ColorRamp), viền bằng vỏ lộn (Solidify lật pháp tuyến), mặt = texture RGBA từ face.py chiếu phẳng lên mặt trước quả cầu đầu.
Quy ước toạ độ: máy quay nhìn về +Y; nhân vật quay mặt về -Y (về phía máy). X sang phải, Z lên. Đơn vị mét; đường kính đầu D ≈ 0.44.
"""
import math, os, sys
import bpy
from mathutils import Vector, Euler


# ------------------------------------------------------------------ cảnh / render
def reset():
    global OUTLINE
    OUTLINE = None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)


def setup_render(w=540, h=960, samples=48, engine="BLENDER_EEVEE_NEXT", exposure=0.0):
    sc = bpy.context.scene; sc.render.engine = engine; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    try: sc.eevee.taa_render_samples = samples
    except Exception: pass
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = "PNG"; sc.render.film_transparent = False
    return sc


def world(color=(0.01, 0.012, 0.02), fog=0.0, fog_color=(1, .7, .4), aniso=0.35):
    w = bpy.data.worlds.new("W"); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Color"].default_value = (*color, 1); bg.inputs["Strength"].default_value = 1.0
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    if fog > 0:
        v = nt.nodes.new("ShaderNodeVolumeScatter"); v.inputs["Color"].default_value = (*fog_color, 1); v.inputs["Density"].default_value = fog; v.inputs["Anisotropy"].default_value = aniso
        nt.links.new(v.outputs["Volume"], out.inputs["Volume"])
    bpy.context.scene.world = w; return w


# ------------------------------------------------------------------ vật liệu
def mat_pbr(name, color, rough=.7, metal=0.0, emit=None, emit_k=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit is not None: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = emit_k
    return m


CLAY = False   # True: bề mặt đất sét — gợn li ti làm lệch ranh sáng/tối + loang màu nhẹ (dự án TÀI CHÍNH bật; WEIRD TOWN giữ nguyên)


def mat_toon(name, color, shadow=None, mid=None, steps=(0.30, 0.62), tex=None, uvscale=.5, stripes=None, rim=None, half=None, tex_shade=False, shine=None, smooth=False, gloss=None, ramp_pos=(.34, .78)):
    """Bóng toon 3 bậc theo hướng đèn: tối / vừa / sáng. tex = đường dẫn ảnh RGBA (mặt) dán phẳng lên mặt trước (-Y) của vật có tâm tại gốc cục bộ."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes
    out = N.new("ShaderNodeOutputMaterial"); dif = N.new("ShaderNodeBsdfDiffuse"); s2r = N.new("ShaderNodeShaderToRGB"); ramp = N.new("ShaderNodeValToRGB"); mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    dif.inputs["Color"].default_value = (1, 1, 1, 1); nt.links.new(dif.outputs["BSDF"], s2r.inputs["Shader"]); nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
    ramp.color_ramp.interpolation = "CONSTANT"; e = ramp.color_ramp.elements
    sh = shadow or (color[0] * .40, color[1] * .42, color[2] * .52); md = mid or tuple(c * .74 for c in color)   # bóng sâu, hơi lạnh: nửa tối rõ
    e[0].position = 0.0; e[0].color = (*sh, 1); e[1].position = steps[0]; e[1].color = (*md, 1); e3 = e.new(steps[1]); e3.color = (*color, 1)
    if smooth: ramp.color_ramp.interpolation = "LINEAR"; e[1].position = ramp_pos[0]; e3.position = ramp_pos[1]            # chuyển sáng-tối mềm như gốc (nhựa bóng), thay cho 3 bậc cứng
    base = ramp.outputs["Color"]
    if stripes:                                                                                  # sọc ngang: stripes=(màuA, màuB, số sọc/mét)
        e[0].color = (.55, .55, .55, 1); e[1].color = (.80, .80, .80, 1); e3.color = (1, 1, 1, 1)
        coord0 = N.new("ShaderNodeTexCoord"); sep0 = N.new("ShaderNodeSeparateXYZ"); nt.links.new(coord0.outputs["Object"], sep0.inputs["Vector"])
        pp = N.new("ShaderNodeMath"); pp.operation = "PINGPONG"; pp.inputs[1].default_value = 1.0
        ms = N.new("ShaderNodeMath"); ms.operation = "MULTIPLY"; ms.inputs[1].default_value = stripes[2]; nt.links.new(sep0.outputs["Z"], ms.inputs[0]); nt.links.new(ms.outputs[0], pp.inputs[0])
        rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "CONSTANT"; rp.color_ramp.elements[0].color = (*stripes[0], 1); rp.color_ramp.elements[1].position = .5; rp.color_ramp.elements[1].color = (*stripes[1], 1); nt.links.new(pp.outputs[0], rp.inputs["Fac"])
        mm = N.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"; mm.inputs["Factor"].default_value = 1.0; nt.links.new(ramp.outputs["Color"], mm.inputs["A"]); nt.links.new(rp.outputs["Color"], mm.inputs["B"]); base = mm.outputs["Result"]
    shade_src = base                                                                             # màu đã tô bóng nhưng CHƯA pha bóng/viền (dùng làm hệ số tối cho hoạ tiết; nếu lấy sau pha trắng thì kênh thấp bị nhân lên → ngả hồng)
    if gloss:                                                                                    # BÓNG: quầng sáng mềm ở phía đèn (smoothstep theo pháp tuyến), pha ấm trắng
        Lg = Vector(gloss[0]).normalized(); gg = N.new("ShaderNodeNewGeometry"); dg = N.new("ShaderNodeVectorMath"); dg.operation = "DOT_PRODUCT"; dg.inputs[1].default_value = tuple(Lg); nt.links.new(gg.outputs["Normal"], dg.inputs[0])
        mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = gloss[1]; mr.inputs["From Max"].default_value = gloss[2]; mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = gloss[3]; mr.clamp = True; mr.interpolation_type = "SMOOTHSTEP"; nt.links.new(dg.outputs["Value"], mr.inputs["Value"])
        gm = N.new("ShaderNodeMix"); gm.data_type = "RGBA"; gm.blend_type = "MIX"; gm.inputs["B"].default_value = (1.0, .97, .90, 1); nt.links.new(mr.outputs["Result"], gm.inputs["Factor"]); nt.links.new(base, gm.inputs["A"]); base = gm.outputs["Result"]
    if half:                                                                                     # nửa sáng/nửa tối CỨNG theo hướng sáng cố định (không phụ thuộc đèn cảnh): half=(hướng, ngưỡng, màu tối)
        L = Vector(half[0]).normalized(); geo = N.new("ShaderNodeNewGeometry"); dt = N.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; dt.inputs[1].default_value = tuple(L); nt.links.new(geo.outputs["Normal"], dt.inputs[0])
        gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = half[1]; nt.links.new(dt.outputs["Value"], gt.inputs[0])
        dk = N.new("ShaderNodeMix"); dk.data_type = "RGBA"; dk.blend_type = "MULTIPLY"; dk.inputs["Factor"].default_value = 1.0; nt.links.new(base, dk.inputs["A"]); dk.inputs["B"].default_value = (*half[2], 1)
        hm = N.new("ShaderNodeMix"); hm.data_type = "RGBA"; hm.blend_type = "MIX"; nt.links.new(gt.outputs[0], hm.inputs["Factor"]); nt.links.new(dk.outputs["Result"], hm.inputs["A"]); nt.links.new(base, hm.inputs["B"]); base = hm.outputs["Result"]
    if shine:                                                                                    # vệt sáng bóng loáng (mũ, nón): nơi pháp tuyến gần hướng ánh sáng → pha trắng cứng
        Ls = Vector(shine[0]).normalized(); g2 = N.new("ShaderNodeNewGeometry"); d2 = N.new("ShaderNodeVectorMath"); d2.operation = "DOT_PRODUCT"; d2.inputs[1].default_value = tuple(Ls); nt.links.new(g2.outputs["Normal"], d2.inputs[0])
        t2 = N.new("ShaderNodeMath"); t2.operation = "GREATER_THAN"; t2.inputs[1].default_value = shine[1]; nt.links.new(d2.outputs["Value"], t2.inputs[0])
        sm_ = N.new("ShaderNodeMix"); sm_.data_type = "RGBA"; sm_.blend_type = "MIX"; sm_.inputs["B"].default_value = (1, 1, 1, 1); nt.links.new(t2.outputs[0], sm_.inputs["Factor"]); nt.links.new(base, sm_.inputs["A"])
        k2 = N.new("ShaderNodeMath"); k2.operation = "MULTIPLY"; k2.inputs[1].default_value = shine[2]; nt.links.new(t2.outputs[0], k2.inputs[0]); nt.links.new(k2.outputs[0], sm_.inputs["Factor"]); base = sm_.outputs["Result"]
    if tex:
        coord = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); nt.links.new(coord.outputs["Object"], sep.inputs["Vector"])
        mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; nt.links.new(sep.outputs["X"], mx.inputs[0]); mx.inputs[1].default_value = uvscale; mx.inputs[2].default_value = .5   # u = x/(2R)+.5 (R=1: vật được co theo scale)
        mz = N.new("ShaderNodeMath"); mz.operation = "MULTIPLY_ADD"; nt.links.new(sep.outputs["Z"], mz.inputs[0]); mz.inputs[1].default_value = uvscale; mz.inputs[2].default_value = .5
        comb = N.new("ShaderNodeCombineXYZ"); nt.links.new(mx.outputs[0], comb.inputs["X"]); nt.links.new(mz.outputs[0], comb.inputs["Y"])
        img = N.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(tex); img.extension = "CLIP"; img.interpolation = "Linear"; nt.links.new(comb.outputs["Vector"], img.inputs["Vector"])
        front = N.new("ShaderNodeMath"); front.operation = "LESS_THAN"; nt.links.new(sep.outputs["Y"], front.inputs[0]); front.inputs[1].default_value = 0.0      # chỉ nửa trước (y<0)
        fa = N.new("ShaderNodeMath"); fa.operation = "MULTIPLY"; nt.links.new(img.outputs["Alpha"], fa.inputs[0]); nt.links.new(front.outputs[0], fa.inputs[1])
        mf = N.new("ShaderNodeMix"); mf.data_type = "RGBA"; mf.blend_type = "MIX"; nt.links.new(fa.outputs[0], mf.inputs["Factor"]); nt.links.new(base, mf.inputs["A"]); tcol = img.outputs["Color"]
        if tex_shade:                                                                            # hoạ tiết ăn bóng của thân: nhân màu hoạ tiết với (màu đã tô bóng / màu gốc)
            dvm = N.new("ShaderNodeMix"); dvm.data_type = "RGBA"; dvm.blend_type = "DIVIDE"; dvm.inputs["Factor"].default_value = 1.0; nt.links.new(shade_src, dvm.inputs["A"]); dvm.inputs["B"].default_value = (*[max(c, .02) for c in color], 1)
            mtm = N.new("ShaderNodeMix"); mtm.data_type = "RGBA"; mtm.blend_type = "MULTIPLY"; mtm.inputs["Factor"].default_value = 1.0; nt.links.new(img.outputs["Color"], mtm.inputs["A"]); nt.links.new(dvm.outputs["Result"], mtm.inputs["B"]); tcol = mtm.outputs["Result"]
        nt.links.new(tcol, mf.inputs["B"]); base = mf.outputs["Result"]
    if rim:                                                                                      # ánh viền: Fresnel cắt cứng, chỉ ở phía đèn chiếu tới
        lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .62
        rr = N.new("ShaderNodeValToRGB"); rr.color_ramp.interpolation = "CONSTANT"; rr.color_ramp.elements[0].color = (0, 0, 0, 1); rr.color_ramp.elements[1].position = .52; rr.color_ramp.elements[1].color = (1, 1, 1, 1)
        nt.links.new(lw.outputs["Fresnel"], rr.inputs["Fac"])
        bw = N.new("ShaderNodeRGBToBW"); nt.links.new(s2r.outputs["Color"], bw.inputs["Color"])
        lit = N.new("ShaderNodeMath"); lit.operation = "GREATER_THAN"; lit.inputs[1].default_value = .06; nt.links.new(bw.outputs["Val"], lit.inputs[0])
        rsep = N.new("ShaderNodeRGBToBW"); nt.links.new(rr.outputs["Color"], rsep.inputs["Color"])
        fac = N.new("ShaderNodeMath"); fac.operation = "MULTIPLY"; nt.links.new(rsep.outputs["Val"], fac.inputs[0]); nt.links.new(lit.outputs[0], fac.inputs[1])
        mr = N.new("ShaderNodeMix"); mr.data_type = "RGBA"; mr.blend_type = "MIX"; nt.links.new(fac.outputs[0], mr.inputs["Factor"]); nt.links.new(base, mr.inputs["A"]); mr.inputs["B"].default_value = (*rim, 1); base = mr.outputs["Result"]
    if CLAY:
        tc_ = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 16.0; nz.inputs["Detail"].default_value = 5.0; nz.inputs["Roughness"].default_value = .55
        nt.links.new(tc_.outputs["Object"], nz.inputs["Vector"]); bm = N.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = .55; bm.inputs["Distance"].default_value = .03
        nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], dif.inputs["Normal"])
        n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3.2; n2.inputs["Detail"].default_value = 6.0; nt.links.new(tc_.outputs["Object"], n2.inputs["Vector"])
        mr2 = N.new("ShaderNodeMapRange"); mr2.inputs["To Min"].default_value = .82; mr2.inputs["To Max"].default_value = 1.04; nt.links.new(n2.outputs["Fac"], mr2.inputs["Value"])
        cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.blend_type = "MULTIPLY"; cm.inputs["Factor"].default_value = 1.0; nt.links.new(base, cm.inputs["A"]); nt.links.new(mr2.outputs["Result"], cm.inputs["B"]); base = cm.outputs["Result"]
    nt.links.new(base, out.inputs["Surface"]); return m


def mat_black(name="outline"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.008, 0.006, 0.007, 1); em.inputs["Strength"].default_value = 1.0
    # Cycles không có "backface culling": mặt quay lưng (theo pháp tuyến đã lật) phải trong suốt, chỉ giữ vành viền ở rìa
    gm = nt.nodes.new("ShaderNodeNewGeometry"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mxs = nt.nodes.new("ShaderNodeMixShader")
    cyc = bool(os.environ.get("WT_CYC"))
    nt.links.new(gm.outputs["Backfacing"], mxs.inputs["Fac"]); nt.links.new(tr.outputs["BSDF"], mxs.inputs[2]); nt.links.new(em.outputs["Emission"], mxs.inputs[1]); 
    if cyc:   # viền chỉ thấy bởi máy quay; tia sáng/bóng xuyên qua (không thì vỏ viền che tối cả vật)
        lp_ = nt.nodes.new("ShaderNodeLightPath"); tr2 = nt.nodes.new("ShaderNodeBsdfTransparent"); mx2 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp_.outputs["Is Camera Ray"], mx2.inputs["Fac"]); nt.links.new(tr2.outputs["BSDF"], mx2.inputs[1]); nt.links.new(mxs.outputs["Shader"], mx2.inputs[2]); nt.links.new(mx2.outputs["Shader"], out.inputs["Surface"]); m.use_backface_culling = False
    else: nt.links.new(mxs.outputs["Shader"], out.inputs["Surface"])
    try: m.use_backface_culling = True
    except Exception: pass
    return m


OUTLINE = None
def outline(obj, t=0.014):
    global OUTLINE
    if OUTLINE is None or OUTLINE.name not in bpy.data.materials: OUTLINE = mat_black()
    if len(obj.data.materials) == 0: obj.data.materials.append(OUTLINE)
    obj.data.materials.append(OUTLINE); idx = len(obj.data.materials) - 1
    md = obj.modifiers.new("ol", "SOLIDIFY"); md.thickness = t; md.offset = 1; md.use_flip_normals = True; md.material_offset = 0; md.use_rim = False
    # vỏ lộn dùng chỉ số vật liệu cuối: gán qua material_offset so với vật liệu gốc
    md.material_offset = idx
    return obj


def smooth(obj):
    for p in obj.data.polygons: p.use_smooth = True


# ------------------------------------------------------------------ hình học cơ bản
def sphere(name, r, loc=(0, 0, 0), scale=(1, 1, 1), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=loc); o = bpy.context.active_object; o.name = name; o.scale = scale; smooth(o); return o


def pill(name, radius, length, loc=(0, 0, 0)):
    """Viên thuốc đứng (hai đầu bán cầu): length = tổng chiều dài, gốc ở GIỮA."""
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=length, vertices=48, location=loc); o = bpy.context.active_object; o.name = name
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = radius * .999; bv.segments = 14; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(50); bpy.ops.object.modifier_apply(modifier="bv"); smooth(o); return o


def box(name, size, loc, rot=(0, 0, 0), mat=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name; o.scale = size
    if mat: o.data.materials.append(mat)
    return o


def cyl(name, r, depth, loc, rot=(0, 0, 0), mat=None, v=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=v, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name; smooth(o)
    if mat: o.data.materials.append(mat)
    return o


def curve_line(name, pts, radius=.011, color=(0.03, 0.025, 0.03), bevel_res=6):
    """Dây (tay/chân/ống) đi qua các điểm; mượt như dây cao su."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = radius; cu.bevel_resolution = bevel_res; cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.bezier_points[i].co = p; sp.bezier_points[i].handle_left_type = "AUTO"; sp.bezier_points[i].handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); m = bpy.data.materials.new(name + "m"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = .6; o.data.materials.append(m); return o


# ------------------------------------------------------------------ nhân vật
class Character:
    """Đầu cầu D=2*R + thân viên thuốc (rộng ≈ D*0.95, dài ≈ 1.7 D) + tay/chân dây. root = điểm giữa đáy thân chạm... (chân dài ≈ 2.9 D xuống sàn)."""
    def __init__(self, name, loc=(0, 0, 0), D=0.44, body_color=(.9, .86, .7), skin=(.99, .95, .86), face_tex=None, torso_w=.95, torso_len=1.7, leg_heads=2.9, arm_heads=1.6):
        self.name, self.D = name, D; R = D / 2; tw = D * torso_w; tl = D * torso_len; leg = D * leg_heads
        self.root = Vector(loc); self.floor_z = loc[2]
        self.torso_bottom = self.floor_z + leg; self.torso_center = Vector((loc[0], loc[1], self.torso_bottom + tl / 2)); self.head_c = Vector((loc[0], loc[1], self.torso_bottom + tl + R * .78))
        self.mat_skin = mat_toon(name + "_skin", skin, tex=face_tex, uvscale=.390625 / R); self.mat_body = mat_toon(name + "_body", body_color)
        self.head = sphere(name + "_head", R, tuple(self.head_c)); self.head.data.materials.append(self.mat_skin); outline(self.head, D * .03)
        self.torso = pill(name + "_torso", tw / 2, tl, tuple(self.torso_center)); self.torso.data.materials.append(self.mat_body); outline(self.torso, D * .03)
        self.parts = [self.head, self.torso]; self.tw, self.tl, self.leg, self.R = tw, tl, leg, R; self.arm_len = D * arm_heads
        for o in (self.head, self.torso): o.parent = None
    def limbs(self, pose=None, lw_k=.026, hand_k=.045):
        """pose: dict(arm_l=[pts rel], arm_r=[...], leg_l=[...], leg_r=[...]) điểm tương đối so với neo; mặc định đứng nghỉ."""
        D, tw = self.D, self.tw; sy = self.torso_center.z + self.tl * .28; cx, cy = self.root.x, self.root.y
        anch = dict(arm_l=Vector((cx - tw / 2 * .98, cy, sy)), arm_r=Vector((cx + tw / 2 * .98, cy, sy)), leg_l=Vector((cx - tw * .22, cy, self.torso_bottom + tw * .22)), leg_r=Vector((cx + tw * .22, cy, self.torso_bottom + tw * .22)))
        L = self.arm_len; rest = dict(arm_l=[(-.05 * D, 0, -.3 * L), (-.22 * D, 0, -.75 * L), (-.3 * D, 0, -L)], arm_r=[(.05 * D, 0, -.3 * L), (.22 * D, 0, -.75 * L), (.3 * D, 0, -L)],
                                      leg_l=[(0, 0, -self.leg * .35), (-.02 * D, 0, -self.leg * .7), (-.05 * D, 0, -self.leg + tw * .22)], leg_r=[(0, 0, -self.leg * .35), (.02 * D, 0, -self.leg * .7), (.05 * D, 0, -self.leg + tw * .22)])
        pose = {**rest, **(pose or {})}; lw = D * lw_k
        for k, rel in pose.items():
            pts = [tuple(anch[k])] + [tuple(anch[k] + Vector(p)) for p in rel]; o = curve_line(f"{self.name}_{k}", pts, lw); self.parts.append(o)
            if k.startswith("arm"): h = sphere(f"{self.name}_{k}_hand", D * hand_k, pts[-1]); h.data.materials.append(o.data.materials[0]); self.parts.append(h)
        self.anch = anch; return self
    def add_cap(self, color=(.07, .10, .20), badge=(.95, .78, .2)):
        R = self.R; hc = self.head_c; M_ = mat_toon(self.name + "_capm", color, steps=(.22, .55))
        dome = sphere(self.name + "_cap", R * 1.03, (hc.x, hc.y + R * .02, hc.z + R * .52), (1, 1, .42)); dome.data.materials.append(M_); outline(dome, self.D * .035)
        brim = cyl(self.name + "_brim", R * 1.28, R * .07, (hc.x, hc.y - R * .10, hc.z + R * .40), (math.radians(-6), 0, 0), mat=M_, v=48); brim.scale = (1, 1.12, 1); outline(brim, self.D * .03)
        band = cyl(self.name + "_band", R * 1.06, R * .10, (hc.x, hc.y + R * .01, hc.z + R * .46), mat=mat_toon(self.name + "_bandm", (.95, .78, .2))); outline(band, self.D * .015)
        bd = sphere(self.name + "_badge", R * .12, (hc.x, hc.y - R * 1.06, hc.z + R * .52), (1, .35, 1)); bd.data.materials.append(mat_toon(self.name + "_badgem", badge))
        self.parts += [dome, brim, band, bd]; return self
    def add_detail_front(self, belt=True, buttons=True, tie=True, collar=True):
        """Chi tiết in nổi nhẹ lên mặt trước thân: thắt lưng + khoá, hàng nút, cà vạt, cổ áo."""
        y = self.root.y - self.tw / 2 * .93; tc = self.torso_center
        if belt:
            bz = tc.z - self.tl * .12; b = cyl(self.name + "_belt", self.tw / 2 + self.D * .04, self.D * .075, (tc.x, tc.y, bz), mat=mat_toon(self.name + "_beltm", (.03, .03, .04))); self.parts.append(b)
            bk = box(self.name + "_buckle", (self.D * .1, self.D * .02, self.D * .075), (tc.x, tc.y - self.tw / 2 - self.D * .05, bz), mat=mat_toon(self.name + "_bkm", (.9, .75, .25))); self.parts.append(bk)
        if tie:
            t = box(self.name + "_tie", (self.D * .07, self.D * .02, self.tl * .34), (tc.x, tc.y - self.tw / 2 * .955, tc.z + self.tl * .18), mat=mat_toon(self.name + "_tiem", (.02, .02, .03))); self.parts.append(t)
        if collar:
            for k in (-1, 1):
                c_ = box(f"{self.name}_collar{k}", (self.D * .16, self.D * .03, self.D * .24), (tc.x + k * self.D * .10, tc.y - self.tw / 2 * .93, tc.z + self.tl * .36), (0, math.radians(k * 25), math.radians(-k * 28)), mat=mat_toon(self.name + "_collm", (.95, .90, .78))); outline(c_, self.D * .01); self.parts.append(c_)
            for k in (-1, 1):
                pk = box(f"{self.name}_pocket{k}", (self.D * .14, self.D * .015, self.D * .12), (tc.x + k * self.D * .2, tc.y - self.tw / 2 * .955, tc.z + self.tl * .02), mat=mat_toon(self.name + "_pkm", (.78, .72, .55))); self.parts.append(pk)
        if buttons:
            for k in (-1, 1):
                for j in (0, 1):
                    s = sphere(f"{self.name}_btn{k}{j}", self.D * .022, (tc.x + k * self.D * .12, tc.y - self.tw / 2 * .955, tc.z + self.tl * (.02 - .16 * j)), seg=12); s.data.materials.append(mat_toon(self.name + "_btnm", (.12, .1, .08))); self.parts.append(s)
        return self


# ------------------------------------------------------------------ máy quay / đèn
def camera(loc, target, lens=35, focus=None, fstop=2.0):
    cd = bpy.data.cameras.new("cam"); cd.lens = lens; cd.sensor_width = 36
    rs = bpy.context.scene.render
    if rs.resolution_y > rs.resolution_x: cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36 * 9 / 16     # khung dọc 9:16: giữ góc nhìn DỌC như khung 16:9 (nhân vật cùng cỡ, chỉ cắt hai bên)
    o =bpy.data.objects.new("cam", cd); bpy.context.collection.objects.link(o); o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.camera = o
    cd.dof.use_dof = focus is not None
    if focus is not None: cd.dof.focus_distance = (Vector(focus) - Vector(loc)).length; cd.dof.aperture_fstop = fstop
    return o


def light(kind, loc, energy, color=(1, 1, 1), size=.2, rot=(0, 0, 0)):
    ld = bpy.data.lights.new("L", kind); ld.energy = energy; ld.color = color
    if kind in ("POINT", "SPOT"): ld.shadow_soft_size = size
    if kind == "AREA": ld.size = size
    o = bpy.data.objects.new("L", ld); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o


def render(path):
    bpy.context.scene.render.filepath = str(path); bpy.ops.render.render(write_still=True)
