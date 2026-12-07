"""TÀI CHÍNH: bối cảnh + đạo cụ phong cách đất sét/toon (hình khối nhẹ). Mọi màu viết theo sRGB (tc_chars đã bọc đổi tuyến tính)."""
import math, os
import bpy
from mathutils import Vector
import sbl, tc_chars as T   # T import trước để bọc màu

def M(n, c, **k): return sbl.mat_toon(n, c, **k)
def blk(n, size, loc, col, ol=0, rot=(0, 0, 0), **k):
    b = sbl.box(n, size, loc, rot); b.data.materials.append(M(n + "m", col, **k))
    if ol: sbl.outline(b, ol)
    return b
def cylx(n, r, d, loc, col, rot=(0, 0, 0), ol=0, v=32):
    c = sbl.cyl(n, r, d, loc, rot, v=v); c.data.materials.append(M(n + "m", col))
    if ol: sbl.outline(c, ol)
    return c
def ball(n, r, loc, col, sc=(1, 1, 1), ol=0):
    s = sbl.sphere(n, r, loc, sc); s.data.materials.append(M(n + "m", col))
    if ol: sbl.outline(s, ol)
    return s
def glow(n, size, loc, col, k=4.0, shape="box"):
    o = sbl.box(n, size, loc) if shape == "box" else sbl.sphere(n, size[0], loc)
    o.data.materials.append(sbl.mat_pbr(n + "g", col, emit=tuple(v for v in col), emit_k=k)); return o
def sky(top=(.45, .72, .95), bot=(.98, .90, .75)):
    w = bpy.context.scene.world; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground"); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sp.inputs["Vector"]); nt.links.new(sp.outputs["Z"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], bg.inputs["Color"]); nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    rp.color_ramp.elements[0].position = .42; rp.color_ramp.elements[0].color = (*[v ** 2.2 for v in bot], 1); rp.color_ramp.elements[1].position = .62; rp.color_ramp.elements[1].color = (*[v ** 2.2 for v in top], 1)
    bg.inputs["Strength"].default_value = .55
def checker(n, c1, c2, scale=1.2):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; ck = nt.nodes.new("ShaderNodeTexChecker"); co = nt.nodes.new("ShaderNodeTexCoord")
    ck.inputs["Color1"].default_value = (*[v ** 2.2 for v in c1], 1); ck.inputs["Color2"].default_value = (*[v ** 2.2 for v in c2], 1); ck.inputs["Scale"].default_value = scale
    nt.links.new(co.outputs["Object"], ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .35; return m
def _aim(o, tgt): o.rotation_euler = (Vector(tgt) - o.location).to_track_quat("-Z", "Y").to_euler(); return o
def lights(k=1.0, warm=(1, .93, .82), sun=(math.radians(50), math.radians(8), math.radians(-18))):
    """Bộ đèn 3 điểm: nắng mềm (bóng đổ mềm + bóng tiếp xúc), đèn phụ lớn phía máy, đèn VIỀN sau-trên (ánh viền quanh đầu/vai)."""
    s = sbl.light("SUN", (0, -4, 8), 2.8 * k, warm, rot=sun); s.data.angle = math.radians(7); s.data.use_contact_shadow = True; s.data.contact_shadow_distance = .6
    sbl.light("AREA", (-2.5, -7, 5), 110 * k, (1, 1, 1), size=8, rot=(math.radians(72), 0, math.radians(-20)))
    r = sbl.light("AREA", (3.2, 5.5, 6.2), 420 * k, (.80, .90, 1.0), size=3.5); _aim(r, (0, 0, 1.6))
    r2 = sbl.light("AREA", (-3.4, 5.0, 5.0), 200 * k, (1.0, .88, .70), size=3.0); _aim(r2, (0, 0, 1.6))
def plant(x, y, s=1.0, pot=(.78, .42, .28)):
    cylx("pot", .22 * s, .34 * s, (x, y, .17 * s), pot, ol=.012)
    for i, (dx, dz, r) in enumerate([(0, .62, .26), (-.18, .46, .20), (.18, .50, .20), (.02, .85, .17), (-.12, .74, .15), (.14, .72, .15)]):
        ball("lf", r * s, (x + dx * s, y, .34 * s + dz * s), (.22, .55, .28), (1, 1, 1.3), ol=.01)
def window(x, z, w=1.6, h=2.2, y=2.44, curtain=(.78, .30, .30), day=(.62, .85, 1.0)):
    blk("wfr", (w + .22, .08, h + .22), (x, y - .02, z), (.96, .94, .90), ol=.015)
    glow("wgl", (w, .06, h), (x, y - .06, z), day, 1.8)
    blk("wm1", (.07, .09, h), (x, y - .09, z), (.96, .94, .90)); blk("wm2", (w, .09, .07), (x, y - .09, z), (.96, .94, .90))
    for sd in (-1, 1): blk("cur", (.38, .10, h + .35), (x + sd * (w / 2 + .05), y - .14, z + .05), curtain, ol=.012)
def frame_pic(x, z, w=.8, h=.6, y=2.40, col=(.95, .75, .35), pic=None):
    blk("fr", (w + .1, .06, h + .1), (x, y, z), (.45, .30, .20), ol=.01); glow("pic", (w, .05, h), (x, y - .035, z), pic or (.7, .85, .75), 1.2)
    ball("sun", h * .17, (x - w * .15, y - .06, z + h * .15), col, (1, .3, 1))
def tree(x, y, s=1.0, col=(.30, .62, .30)):
    cylx("trk", .12 * s, 1.1 * s, (x, y, .55 * s), (.45, .30, .20)); ball("crn", .65 * s, (x, y, 1.5 * s), col, (1, 1, 1.15), ol=.02)
def building(x, y, w, h, col, win=(.7, .88, 1.0), rows=6, cols=3, depth=2.0, roof=None):
    blk("bld", (w, depth, h), (x, y, h / 2), col, ol=.02)
    for r in range(rows):
        for c in range(cols):
            wx = x - w / 2 + w * (c + .5) / cols; wz = h * (r + .6) / (rows + .2)
            glow("wi", (w / cols * .45, .05, h / (rows + .2) * .45), (wx, y - depth / 2 - .03, wz), win if (r + c) % 3 else (1, .88, .55), 1.5)
    if roof: blk("rf", (w + .15, depth + .15, .22), (x, y, h + .11), roof, ol=.02)
def text(s, loc, size=.4, col=(1, 1, 1), ext=.04, align="CENTER", font=None):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.font = font; cu.size = size; cu.extrude = ext; cu.align_x = align; cu.bevel_depth = .004
    o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(sbl.mat_pbr("tm", col, rough=.5)); o.visible_shadow = False; return o   # chữ không đổ bóng (bóng chữ lên bảng thành "bóng ma" làm rối)
def money(name, loc, n=4, scale=1.0, col=(.45, .78, .45)):
    parts = []
    for i in range(n):
        b = blk(f"{name}{i}", (.5 * scale, .24 * scale, .06 * scale), (loc[0], loc[1], loc[2] + i * .065 * scale), col, ol=.012); parts.append(b)
    parts.append(blk(name + "bd", (.10 * scale, .25 * scale, .07 * scale * (n + 1)), (loc[0], loc[1], loc[2] + (n - 1) * .032 * scale), (.95, .8, .3)))
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = (0, 0, 0)
    for o in parts: o.parent = e
    e["base"] = tuple(loc); return e
def coin(name, loc, r=.16):
    c = cylx(name, r, .04, loc, (.98, .78, .18), rot=(math.radians(90), 0, 0), ol=.01); return c
def pop(o, t, fps, d=.35, s=1.0):
    f = int(round(t * fps)) + 1; b = Vector(o.scale)   # giữ kích thước gốc (hộp dùng scale làm kích thước)
    o.scale = b * .001; o.keyframe_insert("scale", frame=f - 1); o.scale = b * (s * 1.18); o.keyframe_insert("scale", frame=f + int(d * fps * .6)); o.scale = b * s; o.keyframe_insert("scale", frame=f + int(d * fps))
def show(o, t0, t1, fps=24, total=0):
    """hiện từ t0 đến t1 (render); áp cho cả các con của Empty"""
    for ob in [o] + list(o.children_recursive):
        ob.hide_render = True; ob.keyframe_insert("hide_render", frame=1)
        ob.hide_render = False; ob.keyframe_insert("hide_render", frame=int(round(t0 * fps)) + 1)
        if t1 is not None: ob.hide_render = True; ob.keyframe_insert("hide_render", frame=int(round(t1 * fps)) + 1)
def drift(o, t0, t1, a, b, fps=24):
    o.location = a; o.keyframe_insert("location", frame=int(round(t0 * fps)) + 1); o.location = b; o.keyframe_insert("location", frame=int(round(t1 * fps)) + 1)
def group(parts, name="g"):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e)
    for o in parts: o.parent = e
    return e

# ----------------------------------------------------------------- các bối cảnh
def home():
    sky((.6, .8, .95), (.95, .85, .7)); lights(1.0)
    blk("floor", (14, 14, .1), (0, 3, -.05), (.74, .52, .34), steps=(.2, .5))
    for i in range(14): blk("pl", (14, .035, .105), (0, -3.5 + i, -.045), (.66, .45, .30) if i % 2 else (.78, .56, .38))
    blk("wall", (14, .1, 14), (0, 2.5, 7), (.97, .86, .66), steps=(.2, .5))
    for i in range(-6, 7): blk("strp", (.34, .02, 14), (i * 1.0 + .5, 2.44, 7), (.93, .80, .58))
    blk("wain", (14, .12, 1.05), (0, 2.44, .52), (.60, .38, .26), ol=.01); blk("rail", (14, .16, .08), (0, 2.42, 1.07), (.95, .9, .8))
    window(-1.9, 2.6, 1.5, 2.2); frame_pic(1.7, 3.2, .8, .6); frame_pic(.5, 3.5, .5, .7, col=(.9, .5, .4))
    cylx("rug", 1.9, .03, (0, -.3, .02), (.80, .32, .30), ol=.01, v=48); cylx("rug2", 1.35, .035, (0, -.3, .03), (.95, .80, .50), v=48)
    plant(2.3, 1.9, 1.5); blk("tbl", (1.1, .6, .6), (-2.3, 1.7, .3), (.55, .38, .26), ol=.02); cylx("lampb", .18, .1, (-2.3, 1.7, .66), (.9, .75, .3)); cylx("lampp", .05, .5, (-2.3, 1.7, .9), (.3, .3, .3))
    cylx("shade", .3, .32, (-2.3, 1.7, 1.25), (1.0, .88, .5)); sbl.light("POINT", (-2.3, 1.4, 1.3), 120, (1, .85, .6), size=.3)
def street(shopfront=True):
    sky((.42, .72, .96), (.99, .92, .78)); lights(1.1, sun=(math.radians(45), math.radians(-12), math.radians(-25)))
    blk("road", (40, 3.0, .08), (0, -.2, -.04), (.30, .32, .38)); blk("walk", (40, 2.0, .16), (0, 2.1, .0), (.82, .80, .76), ol=.01); blk("curb", (40, .12, .2), (0, 1.1, .02), (.9, .88, .84))
    for i in range(-8, 9): blk("lane", (.9, .12, .01), (i * 2.4, -.2, .006), (.96, .92, .6))
    ball("sun", 1.0, (-5, 28, 14), (1, .96, .7)); 
    for (x, z, s) in [(-4, 12, 1.4), (3, 15, 1.9), (-8, 17, 1.2)]:
        for dx, r in [(0, .9), (.8, .7), (-.8, .65)]: ball("cl", r * s, (x + dx * s, 25, z), (1, 1, 1), (1.4, .5, .8))
    cols = [(.95, .78, .62), (.68, .80, .90), (.90, .66, .66), (.78, .88, .72), (.96, .90, .70), (.75, .70, .88)]
    for i, x in enumerate(range(-12, 13, 3)): building(x, 9 + (i % 2) * 2, 2.8, 5 + (i * 7 % 4) * 1.6, cols[i % 6], rows=5, cols=2, roof=(.5, .35, .3) if i % 2 else None)
    for x in (-3.5, 3.5): tree(x, 2.6, 1.3)
def bank_front(x=3.0, y=4.2):
    blk("bk", (4.6, 2.6, 3.4), (x, y, 1.7), (.96, .93, .86), ol=.03)
    for i in range(5): cylx("col", .17, 3.0, (x - 1.9 + i * .95, y - 1.5, 1.5), (1, .98, .92), ol=.015)
    blk("ped", (5.2, 3.0, .45), (x, y - .1, 3.62), (.96, .93, .86), ol=.03); blk("tri", (5.0, 2.8, .35), (x, y - .1, 3.98), (.62, .44, .30), ol=.03)
    blk("step", (5.0, 1.3, .22), (x, y - 2.0, .11), (.88, .85, .80), ol=.015); blk("step2", (4.6, 1.0, .22), (x, y - 1.8, .33), (.9, .87, .82), ol=.015)
    blk("door", (1.0, .08, 1.9), (x, y - 1.55, 1.15), (.3, .42, .62), ol=.02); glow("dg", (.8, .05, 1.6), (x, y - 1.6, 1.15), (.65, .85, 1.0), 1.4)
    blk("sgn", (3.2, .12, .55), (x, y - 1.58, 3.2), (.14, .26, .52), ol=.02)
def bank_inside():
    sky((.9, .92, .96), (.9, .92, .96)); lights(.9, (1, .95, .88))
    blk("fl", (16, 18, .1), (0, 4, -.05), (.9, .9, .9)); fl = bpy.context.active_object; fl.data.materials.clear(); fl.data.materials.append(checker("chk", (.95, .92, .84), (.42, .52, .60), 13))
    blk("wall", (16, .1, 16), (0, 4.0, 8), (.90, .82, .66), steps=(.2, .5)); blk("wain", (16, .12, 1.3), (0, 3.94, .65), (.30, .45, .36), ol=.01)
    for x in (-2.7, 2.7): blk("arc", (1.2, .1, 3.4), (x, 3.92, 2.9), (.7, .86, 1.0)); glow("arcg", (1.0, .06, 3.2), (x, 3.88, 2.9), (.72, .88, 1.0), 2.0)
    for x in (-3.7, 3.7): cylx("col", .24, 5.5, (x, 3.4, 2.75), (1, .97, .9), ol=.02); cylx("colb", .34, .22, (x, 3.4, .11), (.9, .88, .84)); cylx("colt", .34, .22, (x, 3.4, 5.4), (.9, .88, .84))
    
    for x in (-1.8, 0, 1.8): cylx("lamp", .02, 1.4, (x, 1.8, 6.4), (.3, .3, .3)); glow("lampb", (.26,), (x, 1.8, 5.6), (1, .92, .7), 6, "sphere")
    plant(-3.1, 2.4, 1.6); plant(3.2, 2.4, 1.4)
    blk("clk", (.6, .06, .6), (3.3, 3.88, 3.8), (1, 1, 1), ol=.02)
def vault():
    sky((.05, .07, .13), (.05, .07, .13)); lights(.45, (.7, .78, 1.0))
    blk("fl", (16, 16, .1), (0, 3, -.05), (.20, .24, .30)); blk("wall", (16, .1, 16), (0, 3.5, 8), (.16, .20, .28), steps=(.2, .5))
    for i in range(-3, 4): blk("rib", (.25, .16, 16), (i * 2.2, 3.4, 8), (.12, .15, .22))
    sbl.light("SPOT", (0, -2, 6), 1400, (1, .88, .6), size=.4, rot=(math.radians(15), 0, 0))
def safe(x, y=1.8):
    blk("safe", (2.4, 1.6, 2.7), (x, y, 1.35), (.46, .52, .62), ol=.03); blk("sd", (2.0, .12, 2.3), (x, y - .85, 1.35), (.60, .66, .74), ol=.02)
    d = cylx("dial", .30, .1, (x, y - .95, 1.55), (.95, .78, .22), rot=(math.radians(90), 0, 0), ol=.015)
    blk("hdl", (.6, .09, .12), (x, y - 1.0, 1.55), (.12, .12, .14)); blk("lock", (.14, .09, .5), (x - .85, y - .95, 1.35), (.9, .8, .3))

def board_room():
    home(); blk("pan", (4.8, .12, 9.0), (0, 2.3, 4.7), (.97, .97, 1.0), ol=.03)
def jar(x, y, z, r=1.0, h=1.8):
    c = cylx("jar", r, h, (x, y, z + h / 2), (.80, .92, .98), ol=.03); cylx("jlid", r * 1.05, .12, (x, y, z + h + .06), (.6, .5, .4), ol=.02); return c
def counter(x=.9, y=1.9, w=3.4):
    blk("cnt", (w, .9, 1.15), (x, y, .58), (.50, .32, .20), ol=.025); blk("ctop", (w + .3, 1.1, .1), (x, y, 1.2), (.95, .93, .9), ol=.02)
def globe(x, y, z, r=1.0):
    b = ball("globe", r, (x, y, z), (.30, .60, .85), ol=.03)
    for i, (dz, s) in enumerate([(0, 1.0), (.4, .9), (-.4, .9)]): cylx("lat", r * s * 1.01, .03, (x, y, z + dz * r), (.2, .45, .30), v=40)
    return b
