"""Phông 3D cho film-submarine (chạy TRONG Blender). Mỗi hàm build_<tên>() dựng phông bằng khối cơ bản + đèn + sương, trả về dict thông tin (màu sương, lưới đèn...).
Quy ước: máy nhìn +Y, sàn z=0, đơn vị mét; người đứng cách máy 1.8–4 m (y ≈ -4..-1.5 so với tâm), phông kéo dài y âm (sau máy) tới dương xa."""
import math, random, sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sbl
from sbl import mat_pbr, box, cyl, sphere

PI = math.pi
def _em(name, col, k): return mat_pbr(name, col, 1.0, 0.0, emit=col, emit_k=k)


def sky(zen, hor, k=1.0, r=170, hz=-.02, span=.45):
    """Vòm trời gradient (chân trời sáng → đỉnh tối) bằng phát sáng, để có ĐƯỜNG CHÂN TRỜI thật. Tâm tại gốc, máy ở trong."""
    o = sphere("skydome", r, (0, 60, 0), seg=48); m = bpy.data.materials.new("skym"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes
    out = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); co = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = r
    rp = N.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].position = hz; e[0].color = (*hor, 1); e[1].position = hz + span; e[1].color = (*zen, 1)
    nt.links.new(co.outputs["Object"], sp.inputs["Vector"]); nt.links.new(sp.outputs["Z"], dv.inputs[0]); nt.links.new(dv.outputs[0], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = k
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"]); o.data.materials.append(m); o.visible_shadow = False; return o


def _arch_panel(name, ang, R, zc, w, ln, y, th, mat):
    return box(name, (w, ln, th), (R * math.cos(ang), y, zc + R * math.sin(ang)), (0, PI / 2 - ang, 0), mat=mat)


def build_hanhlang(fg=None):
    """Hành lang tàu ngầm: TRẦN VÒM, ống đồng lớn dọc hai bên trần, sườn vòm, đèn treo dây, đèn đỏ xa, đồng hồ trên vách."""
    sbl.world((.004, .003, .003), fog=.016, fog_color=(1.0, .60, .30), aniso=.35)
    steel = mat_pbr("steel", (.07, .06, .05), .75, .25); dark = mat_pbr("dark", (.03, .025, .02), .8, .1); copper = mat_pbr("copper", (.42, .20, .09), .55, .45); rust = mat_pbr("rust", (.32, .14, .07), .7, .5); brass = mat_pbr("brass", (.75, .55, .2), .3, 1.0)
    glass = _em("dialglass", (.95, .85, .6), .6); arch = mat_pbr("arch", (.075, .065, .05), .8, .2)
    L0, L1 = -14.0, 34.0; L = L1 - L0; cy = (L0 + L1) / 2; X = 1.75; zc = 1.45; Hh = zc + X
    box("floor", (2 * X, L, .1), (0, cy, -.05), mat=dark)
    box("wl", (.1, L, zc), (-X - .05, cy, zc / 2), mat=steel); box("wr", (.1, L, zc), (X + .05, cy, zc / 2), mat=steel)
    angs = [math.radians(a) for a in range(10, 180, 20)]; w = 2 * X * math.sin(math.radians(10)) * 1.03
    for i, an in enumerate(angs): _arch_panel(f"arc{i}", an, X + .05, zc, w, L, cy, .1, arch)
    for i in range(int(L / .5)): box(f"gr{i}", (2 * X, .04, .02), (0, L0 + i * .5, .01), mat=mat_pbr("grm", (.012, .010, .009), .8, .1))
    for i in range(int(L / 2.4) + 1):
        y = L0 + i * 2.4
        for j, an in enumerate(angs): _arch_panel(f"rb{i}_{j}", an, X - .02, zc, w, .14, y, .10, dark)
        box(f"ribl{i}", (.1, .14, zc), (-X + .05, y, zc / 2), mat=dark); box(f"ribr{i}", (.1, .14, zc), (X - .05, y, zc / 2), mat=dark)
        if -9 < y < 26:                                                                                # đèn treo dây từ đỉnh vòm
            lx = .35 * (1 if i % 2 else -1); cyl(f"cord{i}", .008, .55, (lx, y + 1.2, Hh - .30), mat=dark, v=6)
            cage = sphere(f"lamp{i}", .085, (lx, y + 1.2, Hh - .62), seg=14); cage.data.materials.append(_em(f"lm{i}", (1, .72, .34), 28))
            sbl.light("POINT", (lx, y + 1.2, Hh - .70), 60 if y < 8 else 28, (1, .60, .26), .14)
    for side in (-1, 1):
        for rad, an, mat_, nm in ((.17, 138, copper, "A"), (.09, 118, rust, "B"), (.07, 160, copper, "C")):   # ống lớn dọc trần, sát mép vòm
            a_ = math.radians(an if side < 0 else 180 - an); rr = X - rad - .06
            cyl(f"pipe{nm}{side}", rad, L, (rr * math.cos(a_), cy, zc + rr * math.sin(a_)), (PI / 2, 0, 0), mat_, 24)
        for j in range(int(L / 3.0)):
            yv = L0 + .2 + j * 3.0; z = 1.0 + .13 * (j % 2)
            sbl.cyl(f"dial{side}{j}", .11, .04, (side * (X - .03), yv, z), (0, PI / 2, 0), brass, 32); sbl.cyl(f"dialf{side}{j}", .08, .045, (side * (X - .04), yv, z), (0, PI / 2, 0), glass, 32)
            sbl.cyl(f"valve{side}{j}", .06, .32, (side * (X - .2), yv + 1.4, .85), (0, PI / 2, 0), rust)
            sbl.cyl(f"wheel{side}{j}", .15, .03, (side * (X - .3), yv + 1.4, .85), (0, PI / 2, 0), brass, 24)
    for i, (x, y, r) in enumerate(((.95, 6, .30), (-.9, 9, .34), (.9, 12, .32), (-.85, 16, .3))):    # bình cầu đồng phía xa
        sphere(f"tank{i}", r, (x, y, .3 + r)).data.materials.append(brass)
    tkm = mat_pbr("tankb", (.50, .36, .12), .45, .25)
    for i, (x, y, r) in enumerate(((1.25, -.6, .55), (-1.3, .8, .6), (1.25, 2.4, .55), (-1.2, 4.0, .5), (1.2, 5.6, .5))):   # bình cầu đồng gần phía sau nhân vật
        t_ = sphere(f"tankn{i}", r, (x, y, .12 + r)); t_.data.materials.append(tkm); sbl.light("POINT", (x * .5, y - .8, .9), 12, (1, .65, .3), .15)
    for i in range(10):                                                                                # đèn rọi ống đồng/vòm cho thấy chi tiết
        sbl.light("POINT", ((-1 if i % 2 else 1) * 1.0, -4 + i * 2.6, 2.4), 16, (1, .62, .3), .2)
    red = sphere("redlamp", .09, (.85, 25, 1.9), seg=12); red.data.materials.append(_em("redm", (1, .08, .05), 40)); sbl.light("POINT", (.8, 24.5, 1.9), 50, (1, .1, .06), .2)
    if fg is not None:                                                                                 # cột tiền cảnh (nhòe)
        cyl("fgpole", .13, Hh, (fg[0], fg[1], Hh / 2), mat=mat_pbr("pole", (.03, .028, .025), .5, .6), v=24)
    return dict(fog=(1.0, .62, .34), bg=(.004, .003, .003))


def build_bongdem(hull=False, moon=(5.0, 40.0, 14.0)):
    """Boong tàu đêm: trời xanh đen, trăng, biển, lan can, cọc buộc dây, đèn xa trong sương."""
    sbl.world((.004, .007, .018), fog=.006, fog_color=(.30, .42, .7), aniso=.2)
    deck = mat_pbr("deck", (.05, .055, .065), .85, .0); rail = mat_pbr("rail", (.16, .18, .22), .6, .3); sea = mat_pbr("sea", (.008, .02, .05), .15, .0)
    box("deck", (30, 6, .1), (0, 1.5, -.05), mat=deck); box("sea", (200, 200, .1), (0, 104, -.9), mat=sea)
    for i in range(30): box(f"plk{i}", (30, .03, .02), (0, -1.5 + i * .2, .01), mat=mat_pbr("pk", (.035, .04, .05), .9, .0))
    for i in range(-14, 15):
        x = i * .9; cyl(f"post{i}", .025, 1.0, (x, 4.2, .5), mat=rail, v=10)
    for z in (1.0, .62, .25): cyl(f"rail{z}", .025, 30, (0, 4.2, z), (0, PI / 2, 0), rail, 10)
    cyl("bollard", .22, .7, (-1.5, 2.2, .35), mat=mat_pbr("boll", (.12, .13, .15), .5, .6)); cyl("bollt", .32, .12, (-1.5, 2.2, .72), mat=mat_pbr("boll2", (.15, .16, .19), .5, .6))
    sky((.003, .006, .016), (.07, .10, .17), 1.0, hz=-.01, span=.32)                                  # đường chân trời: viền sáng xanh sát mặt biển
    m = sphere("moon", .8, moon, seg=24); m.data.materials.append(_em("moonm", (.9, .92, 1), 3))
    hl = sphere("moonhalo", 2.6, (moon[0], moon[1] + 2, moon[2]), seg=24); hl.data.materials.append(_em("halom", (.25, .33, .6), .5)); hl.visible_shadow = False
    sbl.light("SUN", (0, 0, 0), 0.10, (.5, .6, 1), rot=(math.radians(60), 0, math.radians(30)))
    rnd = random.Random(3)
    for i in range(10):                                                                               # đèn xa trên biển
        x = rnd.uniform(-14, 14); y = rnd.uniform(25, 55); s = sphere(f"far{i}", .22, (x, y, .4), seg=8); s.data.materials.append(_em(f"farm{i}", (1, .8, .5), 12))
    if hull:                                                                                          # thân tàu tối sừng sững bên trái (cảnh 3.7s)
        box("hull", (14, 40, 8), (-9, 12, 3), mat=mat_pbr("hullm", (.02, .025, .035), .5, .6))
        for i in range(12): box(f"hr{i}", (.04, 40, .04), (-2.0, 12, 1.0 + i * .12), mat=rail)
    return dict(fog=(.35, .5, .8), bg=(.012, .02, .045))


def build_bienvacham():
    """Boong tàu trong SƯƠNG XÁM đặc: lan can nhiều lớp phía trước, cabin thấp bên trái có hai ô cửa cam, đèn trắng tròn có quầng, đèn cam nhỏ bên phải, sàn ướt có ô gạch; tàu đâm (nhóm 'ram') chạy vào từ phải."""
    sbl.world((.09, .10, .12), fog=.055, fog_color=(.52, .54, .57), aniso=.1)
    ship = mat_pbr("ship", (.10, .11, .13), .5, .4); deckm = mat_pbr("deck2", (.05, .055, .065), .3, .0); sea = mat_pbr("sea2", (.08, .10, .12), .2, .0); line = mat_pbr("tl2", (.02, .022, .027), .8, .0)
    box("sea", (400, 400, .1), (0, 150, -1.2), mat=sea); box("deck", (30, 12, .3), (0, 6, -.15), mat=deckm)
    for i in range(40): box(f"tlh{i}", (30, .03, .01), (0, -1 + i * .6, .008), mat=line)
    for i in range(50): box(f"tlv{i}", (.03, 14, .01), (-15 + i * .6, 6, .008), mat=line)
    box("cabin", (10, 1.0, 2.6), (-3.2, 9.6, 1.3), mat=ship); box("cabroof", (10.6, 1.4, .18), (-3.2, 9.5, 2.65), mat=ship); box("cab2", (4.0, 1.0, 1.6), (4.8, 10.5, .8), mat=ship)
    for i, x in enumerate((-4.6, -2.6)): box(f"win{i}", (.9, .06, .7), (x, 9.05, 1.5), mat=_em(f"wm{i}", (1, .52, .18), 7))
    for i in range(16): cyl(f"sp{i}", .035, 1.0, (-9 + i * 1.2, 3.4, .5), mat=ship, v=8)
    cyl("srail", .035, 30, (0, 3.4, 1.0), (0, PI / 2, 0), ship, 8); cyl("srail2", .03, 30, (0, 3.4, .62), (0, PI / 2, 0), ship, 8); cyl("srail3", .03, 30, (0, 3.4, .28), (0, PI / 2, 0), ship, 8)
    for i in range(6): cyl(f"brace{i}", .02, 1.3, (-7 + i * 3.0, 3.4, .55), (0, .75, 0), ship, 6)
    lamp = sphere("moonlamp", .32, (-3.2, 11.5, 3.9), seg=20); lamp.data.materials.append(_em("moonm", (1, 1, 1), 4)); hl = sphere("lamphalo", 2.2, (-3.2, 11.8, 3.9), seg=20); hl.data.materials.append(_em("lamph", (.9, .9, .85), .10)); hl.visible_shadow = False
    sbl.light("POINT", (-3.2, 8, 3.4), 160, (1, .95, .85), .4)
    o2 = sphere("lamp2", .1, (4.2, 11, 1.9), seg=12); o2.data.materials.append(_em("lamp2m", (1, .6, .25), 12))
    sky((.24, .26, .29), (.52, .55, .58), 1.0, hz=-.01, span=.3)
    ram = bpy.data.objects.new("ram", None); bpy.context.collection.objects.link(ram)
    for o in [box("ramhull", (30, 8, 5), (16, 17, 1.2), mat=ship)] + [box(f"rwin{i}", (.6, .06, .45), (4 + i * 2.2, 12.9, 2.2), mat=_em(f"rwm{i}", (1, .6, .22), 2.2)) for i in range(7)]: o.parent = ram
    ram.location = (80, 0, 0)
    sbl.light("SUN", (0, 0, 0), .35, (.8, .85, 1), rot=(math.radians(70), 0, math.radians(20)))
    return dict(fog=(.70, .73, .79), bg=(.30, .32, .36), ram=ram)


def _cables(xs, y, ztop, zl, col=(.6, 1, .9), k=6):
    """Dây cáp thả từ mặt nước xuống, mỗi dây có đèn nhỏ ở đầu dưới."""
    for i, x in enumerate(xs):
        z = zl[i % len(zl)]; cyl(f"cab{i}", .02, ztop - z, (x, y, (ztop + z) / 2), mat=mat_pbr("cabm", (.02, .03, .03), .6, .4), v=8)
        b = box(f"cabl{i}", (.11, .11, .11), (x, y, z - .06), mat=_em(f"cabe{i}", col, k)); sbl.light("POINT", (x, y - .3, z - .06), 12, col, .1)


def _ring(name, R, minor, loc, mat):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=minor, major_segments=96, minor_segments=8, location=loc, rotation=(0, PI / 2, 0)); o = bpy.context.active_object; o.name = name; smooth_ = sbl.smooth; smooth_(o); o.data.materials.append(mat); return o


def _noise_mat(name, c1, c2, scale=2.5, rough=.9, detail=6.0, bump=0.0, plates=0.0):
    """Vật liệu loang (rêu/gỉ/cát) bằng nhiễu theo toạ độ vật thể."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes
    out = N.new("ShaderNodeOutputMaterial"); bs = N.new("ShaderNodeBsdfPrincipled"); co = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); rp = N.new("ShaderNodeValToRGB")
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail; rp.color_ramp.elements[0].color = (*c1, 1); rp.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(co.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"]); col = rp.outputs["Color"]; bs.inputs["Roughness"].default_value = rough
    if plates:                                                                                         # tấm thép ghép: mạch tối giữa các tấm
        br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = plates; br.inputs["Mortar Size"].default_value = .02; br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (.8, .8, .8, 1); br.inputs["Mortar"].default_value = (.15, .15, .15, 1)
        nt.links.new(co.outputs["Object"], br.inputs["Vector"]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0; nt.links.new(col, mx.inputs["A"]); nt.links.new(br.outputs["Color"], mx.inputs["B"]); col = mx.outputs["Result"]
    nt.links.new(col, bs.inputs["Base Color"])
    if bump:
        bm = N.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump; nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"]); return m


def _beam_mat(name, col, k):
    """Vệt sáng xuyên nước: phát sáng mờ, nhạt dần từ trên xuống (theo Z vật thể), nửa trong suốt."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes
    out = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); co = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); rp = N.new("ShaderNodeValToRGB")
    em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = k; rp.color_ramp.elements[0].position = -.5; rp.color_ramp.elements[0].color = (.0, .0, .0, 1); rp.color_ramp.elements[1].position = .5; rp.color_ramp.elements[1].color = (.5, .5, .5, 1)
    nt.links.new(co.outputs["Object"], sp.inputs["Vector"]); nt.links.new(sp.outputs["Z"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], mx.inputs["Fac"]); nt.links.new(tr.outputs["BSDF"], mx.inputs[1]); nt.links.new(em.outputs["Emission"], mx.inputs[2]); nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    try: m.surface_render_method = "BLENDED"
    except Exception: m.blend_method = "BLEND"
    return m


def _beams(specs):
    """specs: (x, y, góc nghiêng quanh Y, rộng). Vệt hình nón từ mặt nước (z=14) xuống đáy."""
    for i, (x, y, tilt, w) in enumerate(specs):
        bpy.ops.mesh.primitive_cone_add(radius1=w, radius2=w * .12, depth=16, vertices=24, location=(x, y, 6.0), rotation=(0, tilt, 0)); o = bpy.context.active_object; o.name = f"beam{i}"; o.rotation_euler = (0, tilt, 0)
        o.data.materials.append(_beam_mat(f"beamm{i}", (.6, 1.0, .9), 14.0)); o.visible_shadow = False


def _ropes_diag(specs):
    """Dây cáp/xích chéo dài, tối: (x, y, góc nghiêng, dài, dày)."""
    m = mat_pbr("ropeD", (.012, .02, .02), .8, .1)
    for i, (x, y, tilt, ln, r) in enumerate(specs): cyl(f"dg{i}", r, ln, (x, y, 4.0), (0, tilt, 0), m, 8)


def _sunken_scene():
    """Đáy biển có xác tàu chìm khổng lồ bên trái (thân cong + cột buồm + ống khói), tàu xa bên phải, cát, đá, dây cáp có đèn."""
    sbl.world((.003, .02, .025), fog=.03, fog_color=(.05, .24, .25), aniso=.0)
    moss = _noise_mat("moss", (.004, .012, .015), (.040, .070, .062), 2.6, .95, 8.0, bump=.9, plates=.9); moss2 = _noise_mat("moss2", (.006, .014, .017), (.030, .052, .048), 4.0, .9, 6.0, bump=.5, plates=1.6)
    sand = _noise_mat("sand", (.05, .085, .08), (.10, .15, .13), 5.0, detail=3.0)
    box("floor", (90, 90, .4), (0, 25, -1.2), mat=sand)
    box("sunk_slab", (9, .9, 11), (-3.2, 6.0, 5.0), (0, .45, -.10), mat=moss); box("sunk_slab2", (7, .9, 9), (5.0, 9.0, 3.8), (0, -.5, .1), mat=moss2)   # mảng thân tàu nghiêng ở hậu cảnh
    hull = sphere("sunk_hull", 1.0, (-3.9, 8.0, 0.6), (4.6, 7.5, 4.6), seg=48); hull.data.materials.append(moss)
    box("sunk_deck", (3.2, 12, .5), (-2.0, 8.0, 4.0), (0, .18, 0), mat=moss2)
    box("sunk_mast", (.35, .35, 7.0), (-1.9, 6.6, 7.4), (0, .10, 0), mat=moss2); box("sunk_boom", (.2, .2, 3.5), (-1.7, 6.6, 5.2), (0, 1.2, 0), mat=moss2)
    cyl("sunk_funnel", .85, 3.6, (-2.4, 8.0, 6.4), (0, .16, 0), moss, 24)
    for i in range(5):                                                                                 # dây thừng quấn/lủng lẳng trên thân tàu
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=.07, location=(-3.9 + .4 * i, 3.4 + .6 * i, .9 + .9 * i), rotation=(PI / 2.6, .3 * i, .5)); rp_ = bpy.context.active_object; rp_.name = f"rope{i}"; rp_.scale = (1.2, 1.0, 1.2); rp_.data.materials.append(_noise_mat(f"ropem{i}", (.02, .03, .025), (.06, .07, .05), 6.0, .9))
    far = sphere("sunk_far", 1.0, (6.5, 26.0, 1.0), (6.0, 8.0, 4.0), seg=32); far.data.materials.append(moss)
    rnd = random.Random(5)
    for i in range(7):                                                                                 # đá/mảnh vỡ trên cát
        r = rnd.uniform(.3, .9); x = rnd.uniform(-5, 5); y = rnd.uniform(3, 12); o = sphere(f"rock{i}", 1.0, (x, y, -1.0 + r * .3), (r, r * 1.2, r * .5), seg=12); o.data.materials.append(moss2)
    _cables((-1.3, .8, 2.3), 5.0, 12.0, (3.0, 1.6, 2.4))
    _beams(((-1.2, 6.5, -.22, 1.2), (1.8, 8.0, -.15, .9), (3.5, 10.0, -.28, 1.4), (-3.5, 9.0, -.1, 1.1)))
    _ropes_diag(((-.6, 4.5, -.30, 18, .13), (1.6, 5.5, -.22, 18, .10), (-2.4, 4.2, -.38, 18, .17), (.4, 4.0, -.15, 18, .07)))
    sbl.light("AREA", (-1, -3, 5), 140, (.35, .9, .85), 6.0, (math.radians(75), 0, math.radians(-10)))
    sbl.light("SUN", (0, 0, 0), .12, (.4, .85, .8), rot=(math.radians(30), 0, math.radians(20)))
    return dict(fog=(.07, .34, .36), bg=(.008, .05, .055))


def build_duoinuoc(wreck=True): return _sunken_scene()


def build_votau(): return _sunken_scene()


def build_bao():
    """Nhà kho/ụ tàu trong bão: sàn bê tông ướt có vũng nước, tường sau có cửa mở và ô cửa sáng cam, đèn tròn mờ trong sương, bàn gỗ có hộp thiết bị, lốp xe, cột; sương xám nâu (mưa do hậu kỳ)."""
    sbl.world((.05, .05, .05), fog=.075, fog_color=(.34, .32, .29), aniso=.3)
    conc = _noise_mat("conc", (.025, .024, .022), (.075, .07, .062), 3.0, .22, 5.0, bump=.2); wall = _noise_mat("wallc", (.07, .065, .058), (.14, .13, .115), 2.0, .8, 5.0); dark = mat_pbr("dk", (.02, .02, .022), .6, .3)
    wood = _noise_mat("woodb", (.10, .055, .025), (.22, .12, .055), 8.0, .6, 3.0); wet = mat_pbr("wet", (.015, .017, .02), .08, .0)
    box("floor", (40, 50, .1), (0, 14, -.05), mat=conc)
    rnd = random.Random(11)
    for i in range(9):                                                                                 # vũng nước phản chiếu
        o = cyl(f"pud{i}", rnd.uniform(.6, 1.6), .01, (rnd.uniform(-5, 5), rnd.uniform(3, 13), .006), mat=wet, v=32); o.scale = (1, rnd.uniform(.5, .9), 1)
    box("back", (36, .3, 9), (0, 18, 4.5), mat=wall)
    box("door", (7.0, .4, 5.2), (-5.5, 17.8, 2.6), mat=_em("doorl", (.28, .26, .22), .32))                  # cửa kho mở: nền sáng đục phía sau
    box("pil1", (.8, .8, 9), (-9.5, 15.5, 4.5), mat=wall); box("pil2", (.8, .8, 9), (-1.8, 15.5, 4.5), mat=wall); box("beam", (14, .8, .7), (-5.6, 15.5, 5.6), mat=dark)
    box("win1", (1.4, .1, 1.0), (1.8, 17.6, 2.4), mat=_em("winm", (1, .55, .24), 7)); box("win2", (1.0, .1, 1.4), (5.5, 17.6, 2.6), mat=_em("winm2", (1, .70, .36), 3))
    for i, (x, z, r) in enumerate(((-6.0, 4.2, .35), (-4.0, 4.4, .3), (7.5, 4.0, .4))):               # đèn tròn trong sương
        b_ = sphere(f"lampb{i}", r, (x, 17.3, z), seg=16); b_.data.materials.append(_em(f"lampbm{i}", (1, .82, .5), 10)); sbl.light("POINT", (x, 16.0, z), 220, (1, .75, .42), .3)
    for i in range(3):                                                                                 # bàn gỗ + hộp thiết bị
        x = -3.6 + i * 3.4; z0 = .62 + .06 * i; box(f"tab{i}", (1.6, .9, .06), (x, 8.2 + (i % 2) * 1.0, z0), mat=wood)
        for dx, dy in ((-.7, -.4), (.7, -.4), (-.7, .4), (.7, .4)): box(f"tl{i}{dx}{dy}", (.06, .06, z0), (x + dx, 8.2 + (i % 2) * 1.0 + dy, z0 / 2), mat=wood)
    box("equip", (.5, .4, .4), (-3.4, 8.2, 1.0), mat=dark); box("equip2", (.7, .1, .45), (-3.4, 7.9, 1.3), (-.25, 0, 0), mat=dark)
    bpy.ops.mesh.primitive_torus_add(major_radius=.55, minor_radius=.2, location=(3.2, 6.5, .2)); tire = bpy.context.active_object; tire.name = "tire"; sbl.smooth(tire); tire.data.materials.append(dark)
    cyl("barrel", .4, .9, (-6.8, 9.0, .45), mat=mat_pbr("barrel", (.03, .04, .05), .4, .6), v=24)
    sbl.light("AREA", (1.8, 12, 2.4), 170, (1, .65, .35), 2.5, (math.radians(90), 0, 0)); sbl.light("AREA", (-5, 12, 4.2), 190, (1, .85, .6), 4.0, (math.radians(90), 0, 0)); sbl.light("SUN", (0, 0, 0), .25, (.75, .8, .9), rot=(math.radians(50), 0, math.radians(-20)))
    return dict(fog=(.52, .50, .46), bg=(.20, .19, .17))


def build_vanphong():
    """Sân thượng/văn phòng sau cơn bão: sương nâu ấm đục, khối bê tông xám bên phải có ô cửa cam sáng và nắp đen, bàn gỗ có thỏi vàng và hộp đen, dây thừng chéo, lan can, bóng toà nhà mờ trong sương."""
    sbl.world((.12, .09, .07), fog=.05, fog_color=(.58, .46, .36), aniso=.1)
    sky((.34, .27, .21), (.60, .48, .38), 1.0, hz=-.01, span=.35)
    conc = _noise_mat("concv", (.10, .095, .09), (.20, .19, .17), 3.0, .85, 5.0, bump=.3); wood = _noise_mat("woodv", (.10, .055, .025), (.24, .13, .06), 9.0, .6, 3.0, plates=0); dark = mat_pbr("dkv", (.025, .022, .02), .6, .2); floor = _noise_mat("floorv", (.07, .06, .05), (.13, .11, .09), 3.0, .5, 4.0)
    box("floor", (40, 40, .1), (0, 12, -.05), mat=floor)
    box("blockv", (4.6, 3.2, 7.0), (3.6, 11.5, 3.5), mat=conc); box("blockcap", (5.2, 3.6, .5), (3.6, 11.5, 7.2), mat=dark)
    box("winv", (1.7, .08, 1.7), (2.7, 9.85, 3.2), mat=_em("winvm", (1, .62, .22), 7)); box("winvf", (2.0, .06, 2.0), (2.7, 9.88, 3.2), mat=dark)
    for i, (x, y, w, h) in enumerate(((-3.5, 17, 3.0, 5.5), (-.5, 20, 3.5, 7.0), (-7.0, 19, 3.0, 6.0), (7.5, 21, 3.0, 8.0))):         # toà nhà mờ trong sương
        box(f"bldv{i}", (w, 2.0, h), (x, y, h / 2), mat=mat_pbr(f"bv{i}", (.20, .15, .12), .9, .0)); box(f"bldw{i}", (.35, .05, .35), (x + .6, y - 1.0, h * .45), mat=_em(f"bwm{i}", (1, .7, .35), 1.5))
    box("tabv", (.46, .30, .03), (.22, 1.32, .43), mat=wood)                                           # bàn nhỏ ở góc dưới phải, đỉnh bàn thấp hơn đầu .56 m (đo từ khung gốc 31.8 s)
    for dx, dy in ((-.20, -.12), (.20, -.12), (-.20, .12), (.20, .12)): box(f"tlg{dx}{dy}", (.03, .03, .43), (.22 + dx, 1.32 + dy, .215), mat=wood)
    box("goldv", (.11, .04, .025), (.10, 1.30, .47), mat=mat_pbr("goldb", (.85, .65, .22), .35, .8)); box("boxv", (.13, .11, .13), (.31, 1.36, .54), mat=dark)
    cyl("ropev", .05, 6.0, (-.5, 3.2, 1.0), (0, -1.1, 0), dark, 8)
    for i in range(10): cyl(f"pv{i}", .03, 1.0, (-7 + i * 1.1, 4.8, .5), mat=dark, v=8)
    cyl("rv1", .03, 12, (-2, 4.8, 1.0), (0, PI / 2, 0), dark, 8)
    sbl.light("AREA", (2.7, 9.0, 3.2), 260, (1, .62, .25), 2.5, (math.radians(90), 0, 0)); sbl.light("SUN", (0, 0, 0), .3, (1, .85, .7), rot=(math.radians(60), 0, math.radians(25)))
    return dict(fog=(.66, .52, .40), bg=(.30, .24, .19))


def _dim_scene(k):
    """Làm tối toàn bộ phông vừa dựng: nhân năng lượng đèn và độ phát sáng bóng đèn."""
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type != "SUN": o.data.energy *= k
    for m in bpy.data.materials:
        if m.use_nodes:
            for nd in m.node_tree.nodes:
                if nd.type == "BSDF_PRINCIPLED" and nd.inputs["Emission Strength"].default_value > 0: nd.inputs["Emission Strength"].default_value *= k


def build_toi():
    """Cuối phim: lại hành lang cũ nhưng gần như tắt đèn, chỉ thấy cột, đồng hồ, bình đồng trong bóng tối."""
    info = build_hanhlang(fg=(-.9, -5.3)); _dim_scene(.12); sbl.light("POINT", (-.6, -5.2, 1.9), 25, (.8, .85, 1.0), .3); return info


BUILD = dict(hanhlang=build_hanhlang, bongdem=build_bongdem, bienvacham=build_bienvacham, duoinuoc=build_duoinuoc, votau=build_votau, bao=build_bao, vanphong=build_vanphong, toi=build_toi)
