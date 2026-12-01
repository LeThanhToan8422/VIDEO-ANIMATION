"""WEIRD TOWN: nội thất đồn cảnh sát (dựng theo bảng mẫu `assets/weird-town/police.png`): sảnh/quầy tiếp tân, phòng Bob, phòng giam, kho vật chứng.
  blender -b -P tools/blender/wt_interior.py -- D:/.../output/wt/interior [lobby|office|cell|evidence|all]     (WT_CYC=1 = Cycles; WT_SAMPLES)
Mỗi phòng là một hộp hở mặt trước (-Y), máy quay đứng ở mặt hở nhìn vào +Y. Đơn vị mét, cỡ đồ vật theo cỡ đồ chơi như phần ngoài (cửa cao 3 m)."""
import math, os, sys
from pathlib import Path
ROOT = Path(__import__("os").environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy, bmesh
import wt_town as T
import wt_chars as W
import sbl
from wt_town import mat, glow, glass, box, cyl, ball, text, G, W_star, shield_shape, PAL

PAL.update(tile1=(238, 218, 186), tile2=(216, 190, 154), navy=(30, 44, 130), lilac=(230, 228, 240), concrete=(158, 158, 168), metal=(88, 94, 110), cardboard=(208, 160, 94), paper=(250, 248, 240),
           bluechair=(42, 74, 196), steel=(126, 130, 142), mapc=(228, 238, 214), uniform=(38, 64, 176), blanket=(62, 96, 204), woodo=(198, 112, 48), wallg=(176, 178, 190), skin=(236, 190, 150), black=(24, 24, 30))


def checker(name, c1, c2, size=1.4):
    if name in T.MATS: return T.MATS[name]
    m = bpy.data.materials.new("t_" + name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .35
    for k, v in (("Coat Weight", .15),):
        if k in b.inputs: b.inputs[k].default_value = v
    co = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); cb = N.new("ShaderNodeCombineXYZ"); ck = N.new("ShaderNodeTexChecker")
    nt.links.new(co.outputs["Object"], sp.inputs["Vector"]); nt.links.new(sp.outputs["X"], cb.inputs["X"]); nt.links.new(sp.outputs["Y"], cb.inputs["Y"]); nt.links.new(cb.outputs["Vector"], ck.inputs["Vector"])
    ck.inputs["Scale"].default_value = 1.0 / size; ck.inputs["Color1"].default_value = (*W.lin(*c1), 1); ck.inputs["Color2"].default_value = (*W.lin(*c2), 1); nt.links.new(ck.outputs["Color"], b.inputs["Base Color"])
    T.MATS[name] = m; return m


def emit_sky():
    return glow("sky_win", (176, 220, 255), 1.3)


# ------------------------------------------------------------------ vỏ phòng
def shell(g, w, d, h, wall="lilac", floor=None, trim="navy", ceiling=True, wainscot=True, ext=6.0):
    """Phòng hở mặt trước; sàn, trần, tường bên kéo dài thêm `ext` mét về phía máy quay."""
    D = d + ext; cy = -ext / 2
    box(g, (w, D, .3), (0, cy, -.15), floor or checker("tiles", PAL["tile1"], PAL["tile2"]))
    wm = mat(wall)
    box(g, (w, .3, h), (0, d / 2 + .15, h / 2), wm); box(g, (.3, D, h), (-w / 2 - .15, cy, h / 2), wm); box(g, (.3, D, h), (w / 2 + .15, cy, h / 2), wm)
    if ceiling: box(g, (w + .6, D + .3, .3), (0, cy, h + .15), mat("white"))
    if wainscot:
        tm = mat(trim)
        box(g, (w, .1, .45), (0, d / 2 - .04, .22), tm, bev=.03); box(g, (.1, D, .45), (-w / 2 + .04, cy, .22), tm, bev=.03); box(g, (.1, D, .45), (w / 2 - .04, cy, .22), tm, bev=.03)


def ceiling_lights(g, w, d, h, xs, ys, panel=True):
    for x in xs:
        for y in ys:
            if panel: box(g, (2.4, 1.2, .08), (x, y, h - .03), glow("panel", (255, 250, 235), 6)); box(g, (2.6, 1.4, .05), (x, y, h - .01), mat("steel"))
    return


def window_side(g, side, y, z, w, hh):
    """Cửa sổ xanh lớn trên tường trái/phải (side = -1/+1) nhìn ra trời."""
    x = side * (g.w / 2 - .02)
    box(g, (.08, w, hh), (x + side * .02, y, z), emit_sky()); f = mat("blue2")
    for dy in (-w / 2, w / 2): box(g, (.22, .2, hh + .2), (x, y + dy, z), f, bev=.03)
    for dz in (-hh / 2, hh / 2): box(g, (.22, w + .2, .2), (x, y, z + dz), f, bev=.03)
    box(g, (.2, .12, hh), (x, y, z), f); box(g, (.2, w, .12), (x, y, z + hh * .15), f)
    outside(g, side, y, z, w, hh)


def outside(g, side, y, z, w, hh):
    x = side * (g.w / 2 + .9)
    box(g, (.1, w + 6, 2.6), (x, y, z - hh / 2 - .4), glow("ext_grass", (110, 180, 70), 1.0))
    for i, dy in enumerate((-2.4, -.6, 1.4, 2.8)): ball(g, 1.1 + (i % 2) * .4, (x + side * 1.2, y + dy, z - .2 + (i % 2) * .5), glow("ext_tree", (84, 168, 62), .9), seg=10)
    box(g, (.1, 3.2, 1.2), (x, y + 1.2, z + hh / 2 + .1), glow("ext_cloud", (255, 255, 255), 1.6))


def sec_cam(g, x, y, z, yaw=0):
    c = g.sub("seccam", (x, y, z), yaw); box(c, (.35, .7, .3), (0, 0, 0), mat("white", coat=.3), bev=.06); cyl(c, .13, .25, (0, -.45, 0), mat("lamp"), rot=(90, 0, 0), v=14); box(c, (.1, .1, .4), (0, .2, .25), mat("steel"))


def window_back(g, x, z, w, hh, y):
    box(g, (w, .08, hh), (x, y - .02, z), emit_sky()); f = mat("blue2")
    for dx in (-w / 2, w / 2): box(g, (.2, .22, hh + .2), (x + dx, y, z), f, bev=.03)
    for dz in (-hh / 2, hh / 2): box(g, (w + .2, .22, .2), (x, y, z + dz), f, bev=.03)
    box(g, (.12, .2, hh), (x, y, z), f); box(g, (w, .2, .12), (x, y, z + hh * .15), f)


# ------------------------------------------------------------------ đồ đạc
def chair_wait(g, x, y, yaw=0):
    c = g.sub("chair", (x, y, 0), yaw); bm = mat("bluechair", coat=.3)
    box(c, (1.0, .95, .22), (0, 0, .62), bm, bev=.07); box(c, (1.0, .18, .95), (0, .45, 1.1), bm, rot=(-8, 0, 0), bev=.07)
    for sx in (-.4, .4):
        for sy in (-.35, .35): box(c, (.07, .07, .55), (sx, sy, .28), mat("steel"))
    return c


def plant(g, x, y, s=1.0, pot="brown"):
    c = g.sub("plant", (x, y, 0)); cyl(c, .5 * s, .8 * s, (0, 0, .4 * s), mat(pot), v=16, r2=.4 * s)
    for i in range(9):
        a = 2 * math.pi * i / 9; ball(c, .34 * s, (math.cos(a) * .35 * s, math.sin(a) * .35 * s, (1.0 + (i % 3) * .3) * s), mat("tree2", bump=.03), sc=(.6, .6, 1.6), seg=8)
    ball(c, .45 * s, (0, 0, 1.2 * s), mat("tree", bump=.03), sc=(1, 1, 1.4), seg=10)
    return c


def monitor(g, x, y, z, yaw=0, s=1.0):
    c = g.sub("monitor", (x, y, z), yaw); box(c, (.8 * s, .45 * s, .06), (0, 0, .03), mat("lamp"), bev=.02); box(c, (.1, .1, .35 * s), (0, 0, .22 * s), mat("lamp"))
    box(c, (1.3 * s, .09, .8 * s), (0, 0, .75 * s), mat("lamp"), bev=.03); box(c, (1.2 * s, .02, .7 * s), (0, -.05, .75 * s), glow("scr", (150, 200, 255), 1.4)); box(c, (.9 * s, .3, .04), (0, -.45 * s, .03), mat("lamp"), bev=.01)
    return c


def desk(g, x, y, w, d, hgt, wood="woodo", front=None):
    c = g.sub("desk", (x, y, 0)); box(c, (w, d, .16), (0, 0, hgt), mat(wood, coat=.3), bev=.05)
    for sx in (-1, 1): box(c, (.14, d - .1, hgt - .1), (sx * (w / 2 - .12), 0, (hgt - .1) / 2), mat(wood), bev=.03)
    box(c, (w - .2, .1, hgt - .5), (0, d / 2 - .1, (hgt - .5) / 2 + .1), mat(wood))
    for dx in (-w / 2 + .9, w / 2 - .9): box(c, (1.2, d - .3, .9), (dx, 0, hgt - .6), mat(wood, coat=.3), bev=.03); box(c, (.4, .04, .08), (dx, -d / 2 + .12, hgt - .45), mat("gold"))
    return c


def bookshelf(g, x, y, w, h, yaw=0):
    c = g.sub("shelf", (x, y, 0), yaw); wd = mat("woodo")
    box(c, (w, .8, .12), (0, 0, .06), wd); box(c, (.12, .8, h), (-w / 2, 0, h / 2), wd); box(c, (.12, .8, h), (w / 2, 0, h / 2), wd); box(c, (w, .1, h), (0, .35, h / 2), wd)
    cols = ("bluechair", "navy", "white", "bluechair", "orange", "bluechair")
    for k, z in enumerate((.6, 1.55, 2.5)):
        box(c, (w, .8, .1), (0, 0, z), wd)
        for i in range(8):
            ww = .22; box(c, (ww, .5, .62 + (i % 3) * .05), (-w / 2 + .3 + i * (w - .5) / 8, 0, z + .36), mat(cols[(i + k) % 6]), bev=.02)
    box(c, (w, .8, .12), (0, 0, h), wd)
    return c


def cabinet(g, x, y, h=2.6, col="cream", yaw=0, drawers=4):
    c = g.sub("cab", (x, y, 0), yaw); box(c, (1.4, 1.1, h), (0, 0, h / 2), mat(col, coat=.2), bev=.05)
    for i in range(drawers):
        z = h / drawers * (i + .5); box(c, (1.2, .05, h / drawers - .12), (0, -.55, z), mat(col), bev=.02); box(c, (.4, .06, .08), (0, -.6, z + .1), mat("steel")); box(c, (.3, .02, .18), (0, -.59, z - .15), mat("paper"))
    return c


def crate_box(g, x, y, z, w, d, h, col="cardboard", yaw=0, tape=True):
    c = g.sub("cbox", (x, y, z), yaw); box(c, (w, d, h), (0, 0, h / 2), mat(col, coat=.1), bev=.05)
    if tape: box(c, (w * .2, d + .02, h + .02), (0, 0, h / 2), mat("cream"))
    return c


def clock(g, x, y, z, r=.6):
    cyl(g, r, .1, (x, y, z), mat("white"), rot=(90, 0, 0), v=32); cyl(g, r * 1.12, .08, (x, y + .02, z), mat("lamp"), rot=(90, 0, 0), v=32)
    for k in range(12): a = 2 * math.pi * k / 12; box(g, (.04, .02, .08), (x + math.sin(a) * r * .8, y - .08, z + math.cos(a) * r * .8), mat("lamp"), rot=(0, -math.degrees(a), 0))
    box(g, (.04, .02, r * .6), (x, y - .09, z + r * .3), mat("lamp")); box(g, (.04, .02, r * .45), (x + r * .18, y - .09, z), mat("lamp"), rot=(0, 90, 0))


def wall_lamp(g, x, y, z, yaw=0):
    box(g, (.9, .35, .5), (x, y, z), mat("lamp"), bev=.05); box(g, (.7, .06, .32), (x, y - .2, z), glow("wlamp", (255, 236, 190), 4))


def bars(g, x0, x1, y, h, gap=.5, col="steel"):
    m = mat(col, coat=.3); n = int((x1 - x0) / gap) + 1
    for i in range(n): cyl(g, .06, h, (x0 + i * gap, y, h / 2), m, v=10)
    for z in (.2, h * .5, h - .15): box(g, (x1 - x0 + .2, .16, .16), ((x0 + x1) / 2, y, z), m, bev=.03)


# ------------------------------------------------------------------ các phòng
def lobby(ox):
    g = G("lobby", (ox, 0, 0)); g.w = 14; w, d, h = 14, 9, 4.6; shell(g, w, d, h)
    ceiling_lights(g, w, d, h, (-3.5, 3.5), (-1.5, 2.0))
    # sàn: vòng tròn xanh + sao vàng giữa phòng
    cyl(g, 2.0, .05, (0, -1.8, .03), mat("blue2", coat=.3), v=48); sg = G("fstar", (0, -1.8, .08), 0); sg.e.parent = g.e; sg.e.rotation_euler = (math.radians(-90), 0, 0); sg.e.scale = (1, .25, 1); W_star(sg, 1.45, (0, 0, 0))
    # tường sau: khiên POLICE, đồng hồ, bảng ghim, cửa sổ
    bsh = G("shield", (0, d / 2 - .15, 2.9), 0); bsh.e.parent = g.e; bsh.e.rotation_euler = (0, 0, 0)
    sh = bsh.sub("s", (0, 0, 0)); shield_shape(sh, 1.6, 1.8, .2, (0, 0, 0), mat("white", coat=.3)); shield_shape(sh, 1.35, 1.55, .2, (0, -.05, -.02), mat("blue", coat=.3)); W_star(sh, .5, (0, -.3, .12))
    box(g, (2.4, .22, .62), (0, d / 2 - .22, 1.75), mat("blue", coat=.2), bev=.1); text(g, "POLICE", .5, (0, d / 2 - .4, 1.75), mat("white"), ext=.06)
    clock(g, -4.2, d / 2 - .1, 3.4, .62)
    box(g, (3.4, .16, 2.4), (3.9, d / 2 - .15, 2.7), mat("brownf", coat=.2), bev=.06); box(g, (3.1, .06, 2.1), (3.9, d / 2 - .24, 2.7), mat("cork"))
    for (dx, dz, c) in ((-.9, .5, "paper"), (-.1, .6, "yellow"), (.8, .4, "paper"), (-.5, -.4, "paper"), (.5, -.35, "flowerp"), (1.1, -.5, "paper")): box(g, (.55, .02, .7), (3.9 + dx, d / 2 - .29, 2.7 + dz), mat(c, bump=0), rot=(0, dz * 12, 0))
    window_back(g, -6.1, 2.8, 1.5, 2.6, d / 2 - .1) if False else None
    window_side(g, -1, 1.2, 2.3, 3.4, 4.0); window_side(g, 1, 1.0, 2.5, 3.4, 2.8); sec_cam(g, 6.4, d / 2 - .4, 4.1, 0); window_side(g, 1, -2.8, 2.5, 2.2, 2.8) if False else None
    # quầy tiếp tân xanh có sao
    dk = g.sub("recep", (-2.4, 1.4, 0)); box(dk, (7.0, 1.7, 1.35), (0, 0, .68), mat("blue", coat=.3), bev=.1); box(dk, (7.3, 2.0, .18), (0, 0, 1.4), mat("white", coat=.3), bev=.05)
    sg2 = dk.sub("star", (0, -.9, .8)); W_star(sg2, .45, (0, 0, 0)); box(dk, (6.4, .06, .08), (0, -.88, 1.15), mat("white"))
    monitor(dk, .6, .1, 1.48, 0, 1.0); box(dk, (.28, .18, .7), (-3.0, -.3, 1.8), mat("lamp"), bev=.04); cyl(dk, .02, .35, (-3.0, -.3, 2.3), mat("lamp"), v=6); box(dk, (.9, .5, .05), (-1.4, .1, 1.5), mat("paper")); box(dk, (.55, .4, .3), (-2.4, .2, 1.65), mat("white"), bev=.04)
    # ghế chờ + cây + kệ nhỏ
    for i in range(3): chair_wait(g, 2.4 + i * 1.1, -.2, 0)
    for i in range(2): chair_wait(g, 5.9, -1.6 + i * 1.1, 90)
    plant(g, -6.0, 2.8, 1.1, "blue2"); plant(g, 6.1, 2.9, 1.2, "brown"); plant(g, -6.0, -1.2, .8)
    box(g, (.9, 1.0, 1.3), (-6.3, .6, .65), mat("steel", coat=.2), bev=.04)
    return g


def office(ox):
    g = G("office", (ox, 0, 0)); g.w = 12; w, d, h = 12, 8.4, 4.4; shell(g, w, d, h, wall="lilac", floor=checker("tiles2", (232, 206, 170), (214, 186, 150), 1.4))
    ceiling_lights(g, w, d, h, (0,), (-.5, 2.2)); window_side(g, -1, 0.0, 2.4, 3.0, 2.8)
    # bản đồ lớn trên tường sau
    mb = g.sub("map", (.3, d / 2 - .14, 2.8)); box(mb, (5.4, .16, 3.0), (0, 0, 0), mat("brownf", coat=.2), bev=.06); box(mb, (5.0, .06, 2.6), (0, -.1, 0), mat("mapc"))
    import random as _r; rr = _r.Random(2)
    for i in range(7): box(mb, (rr.uniform(.6, 1.4), .02, .12), (rr.uniform(-1.8, 1.8), -.17, rr.uniform(-1, 1)), mat("red", bump=0), rot=(0, rr.uniform(-60, 60), 0))
    for i in range(8): ball(mb, .08, (rr.uniform(-2, 2), -.2, rr.uniform(-1.1, 1.1)), mat(("red", "yellow", "blue")[i % 3]), seg=8)
    for (dx, dz, c) in ((-1.9, 1.0, "paper"), (1.8, .9, "paper"), (-1.2, -1.0, "yellow"), (1.9, -1.0, "paper")): box(mb, (.45, .02, .55), (dx, -.17, dz), mat(c, bump=0))
    bookshelf(g, -3.9, d / 2 - .6, 3.0, 3.4); cabinet(g, 4.5, d / 2 - .7, 3.0, "cream", 0, 5); cabinet(g, 3.1, d / 2 - .7, 1.7, "blue", 0, 3)
    # móc áo + áo cảnh sát + nón
    cs = g.sub("coat", (5.1, 2.1, 0)); cyl(cs, .45, .1, (0, 0, .05), mat("lamp"), v=16); cyl(cs, .05, 3.0, (0, 0, 1.5), mat("lamp"), v=8)
    box(cs, (.9, .45, 1.7), (0, 0, 2.0), mat("uniform", coat=.2), bev=.12); box(cs, (.7, .06, .5), (0, -.25, 2.5), mat("steel"), rot=(0, 0, 0)); W_star(cs, .12, (.25, -.26, 2.65))
    for sx in (-1, 1): box(cs, (.28, .3, 1.3), (sx * .6, 0, 1.9), mat("uniform", coat=.2), rot=(0, sx * 10, 0), bev=.08)
    cyl(cs, .5, .15, (0, 0, 3.1), mat("uniform", coat=.2), v=24); box(cs, (.7, .4, .06), (0, -.35, 3.0), mat("lamp"), bev=.02); W_star(cs, .1, (0, -.42, 3.12))
    # bàn làm việc gỗ + máy tính + ghế xanh
    dk = desk(g, 0, 1.2, 5.4, 2.2, 1.45); monitor(dk, -1.5, .2, 1.55, 0, 1.0)
    box(dk, (.9, .6, .06), (-1.5, -.55, 1.56), mat("lamp"), bev=.02); cyl(dk, .22, .4, (.2, -.4, 1.75), mat("white"), v=16); cyl(dk, .24, .05, (.2, -.4, 1.56), mat("blue2"), v=16); box(dk, (.55, .4, .22), (2.0, .2, 1.6), mat("paper")); box(dk, (.6, .45, .2), (2.0, .2, 1.8), mat("paper"))
    ch = g.sub("chair", (0, 3.3, 0)); box(ch, (1.6, 1.5, .3), (0, 0, 1.0), mat("bluechair", coat=.3), bev=.12); box(ch, (1.5, .35, 2.2), (0, .65, 1.9), mat("bluechair", coat=.3), rot=(-6, 0, 0), bev=.16); cyl(ch, .1, .9, (0, 0, .5), mat("lamp"), v=8)
    for k in range(5): a = 2 * math.pi * k / 5; box(ch, (.8, .1, .08), (math.cos(a) * .4, math.sin(a) * .4, .1), mat("lamp"), rot=(0, 0, math.degrees(a)))
    chair_wait(g, 0, -1.6, 180) if False else None
    plant(g, -5.2, 2.9, 1.1); plant(g, 5.2, -2.0, .9)
    return g


def cell(ox):
    g = G("cell", (ox, 0, 0)); g.w = 12; w, d, h = 12, 8.0, 4.4; shell(g, w, d, h, wall="wallg", floor=checker("tilesg", (186, 178, 170), (170, 162, 156), 1.4), trim="metal")
    ceiling_lights(g, w, d, h, (0,), (1.5,)); wall_lamp(g, 5.2, d / 2 - .2, 3.6)
    # cửa sổ song nhỏ trên tường sau
    box(g, (2.2, .1, 1.1), (0, d / 2 - .02, 3.1), emit_sky()); fm = mat("blue2")
    for dx in (-1.2, 1.2): box(g, (.2, .22, 1.3), (dx, d / 2 - .06, 3.1), fm, bev=.03)
    for dz in (-.6, .6): box(g, (2.6, .22, .2), (0, d / 2 - .06, 3.1 + dz), fm, bev=.03)
    for dx in (-.55, 0, .55): cyl(g, .05, 1.1, (dx, d / 2 - .12, 3.1), mat("steel"), v=8)
    # giường + gối + chăn, toilet, vạch đếm ngày
    bd = g.sub("bed", (0, 2.6, 0)); box(bd, (4.4, 2.2, .5), (0, 0, .5), mat("metal"), bev=.06); box(bd, (4.2, 2.0, .35), (0, 0, .92), mat("white"), bev=.12); box(bd, (3.0, 2.04, .22), (.6, 0, 1.15), mat("blanket", coat=.2), bev=.1); box(bd, (1.0, 1.4, .3), (-1.6, 0, 1.2), mat("white"), bev=.12)
    for sx in (-2.1, 2.1):
        for sy in (-1, 1): box(bd, (.12, .12, .5), (sx, sy, .25), mat("metal"))
    tl = g.sub("toilet", (5.0, 2.4, 0)); box(tl, (.9, .5, 1.2), (0, .5, .9), mat("white", coat=.4), bev=.12); cyl(tl, .45, .6, (0, -.1, .3), mat("white", coat=.4), v=20); cyl(tl, .4, .12, (0, -.1, .66), mat("white", coat=.4), v=20)
    for k in range(4): box(g, (.08, .03, .6), (5.4 + k * .22, d / 2 - .05, 3.0) if False else (-w / 2 + .02 + 0, 0, 0), mat("lamp"), rot=(0, 0, 0)) if False else None
    for k in range(4): box(g, (.04, .03, .55), (4.6 + k * .2, d / 2 - .04, 3.0), mat("lamp"), rot=(0, -8, 0))
    box(g, (.8, .03, .06), (4.8, d / 2 - .04, 3.0), mat("lamp"), rot=(0, 20, 0))
    # song sắt + cửa ô vuông (mặt trước, cao hết phòng)
    bars(g, -w / 2 + .3, w / 2 - .3, -1.4, h - .1, .95); box(g, (.3, .3, h), (-w / 2 + .25, -1.4, h / 2), mat("steel")); box(g, (.3, .3, h), (w / 2 - .25, -1.4, h / 2), mat("steel"))
    box(g, (.2, .26, h - .3), (-1.3, -1.4, h / 2 - .1), mat("metal"), bev=.04); box(g, (.2, .26, h - .3), (1.3, -1.4, h / 2 - .1), mat("metal"), bev=.04); box(g, (2.8, .26, .2), (0, -1.4, h - .45), mat("metal"), bev=.04)
    box(g, (.2, .36, .7), (1.0, -1.55, 1.9), mat("lamp"), bev=.04); cyl(g, .15, .1, (1.0, -1.75, 1.9), mat("gold"), rot=(90, 0, 0), v=12); sec_cam(g, -5.3, d / 2 - .4, 3.9, 0)
    bench = g.sub("bench", (4.4, -3.2, 0)); box(bench, (3.0, .9, .18), (0, 0, 1.0), mat("wood", coat=.3), bev=.05)
    for sx in (-1.3, 1.3): box(bench, (.14, .8, 1.0), (sx, 0, .5), mat("lamp"))
    return g


def evidence(ox):
    g = G("evid", (ox, 0, 0)); g.w = 13; w, d, h = 13, 8.4, 4.4; shell(g, w, d, h, wall="wallg", floor=mat("concrete", bump=.01), trim="metal", wainscot=False)
    ceiling_lights(g, w, d, h, (), ()); LX = -3.0; cyl(g, .12, .8, (LX, 0, h - .4), mat("lamp"), v=8); ball(g, .35, (LX, 0, h - 1.1), glow("hang", (255, 236, 180), 8), seg=12); cyl(g, .9, .35, (LX, 0, h - .95), mat("lamp"), v=28, r2=.25)
    # kệ kim loại xanh đầy hộp (trái + phải)
    def rack(x, y, wd, yaw=0):
        r = g.sub("rack", (x, y, 0), yaw); rm = mat("blue2", coat=.2)
        for sx in (-wd / 2, wd / 2):
            for sy in (-.55, .55): box(r, (.14, .14, 3.6), (sx, sy, 1.8), rm)
        rr = __import__("random").Random(int(abs(x) * 7 + 1))
        for z in (.4, 1.5, 2.6, 3.6):
            box(r, (wd, 1.3, .12), (0, 0, z), mat("steel"))
            if z < 3.6:
                xx = -wd / 2 + .6
                while xx < wd / 2 - .4:
                    bw = rr.uniform(.8, 1.1); bh = rr.uniform(.7, .95); col = rr.choice(("cardboard", "cardboard", "cardboard", "blue2", "bluechair"))
                    crate_box(r, xx, rr.uniform(-.1, .1), z + .06, bw, 1.0, bh, col); xx += bw + .12
        return r
    rack(-4.2, 3.0, 4.6); rack(-4.2, -.2, 4.6, 0) if False else None; rack(4.5, 3.0, 4.2)
    for i in range(2): rack(-5.4 + i * 0, -2.0 + i * 0, 2.2, 90) if False else None
    rack(-5.8, 0.2, 3.6, 90)
    # tủ khoá + biển EVIDENCE + bàn trưng bày
    for i in range(3):
        lk = g.sub("locker", (-1.3 + i * 1.2 + 1.6, d / 2 - .65, 0)); box(lk, (1.1, .9, 2.9), (0, 0, 1.45), mat("steel", coat=.2), bev=.05); box(lk, (.9, .04, .9), (0, -.46, 2.1), mat("metal")); box(lk, (.12, .06, .35), (.35, -.48, 1.7), mat("lamp"))
    box(g, (3.2, .12, 1.0), (.4, d / 2 - .12, 3.55), mat("steel", coat=.2), bev=.06); text(g, "EVIDENCE", .5, (.4, d / 2 - .22, 3.55), mat("lamp"), ext=.04)
    tb = g.sub("table", (.6, -.4, 0)); box(tb, (4.2, 1.8, .16), (0, 0, 1.15), mat("metal", coat=.3), bev=.05)
    for sx in (-1.9, 1.9):
        for sy in (-.7, .7): box(tb, (.14, .14, 1.1), (sx, sy, .55), mat("steel"))
    cam = tb.sub("cam", (-.9, -.1, 1.23)); box(cam, (.9, .5, .5), (0, 0, .3), mat("lamp"), bev=.1); cyl(cam, .24, .35, (0, -.35, .3), mat("lamp"), rot=(90, 0, 0), v=20); cyl(cam, .15, .38, (0, -.4, .3), mat("blue2"), rot=(90, 0, 0), v=20)
    box(tb, (.55, .45, .4), (.9, -.1, 1.45), mat("yellow", coat=.3), rot=(0, 0, 20), bev=.04); text(tb, "1", .3, (.9, -.34, 1.5), mat("lamp"), rot=(90, 0, 20), ext=.02)
    box(tb, (.9, .6, .4), (1.7, .1, 1.45), mat("bluechair"), bev=.05)
    ch = g.sub("chair", (2.0, 2.0, 0)); box(ch, (1.2, 1.1, .25), (0, 0, .9), mat("bluechair", coat=.3), bev=.1); box(ch, (1.2, .3, 1.5), (0, .5, 1.6), mat("bluechair", coat=.3), bev=.1)
    bz = g.sub("barrier", (-1.0, -3.4, 0), 8)
    for sx in (-1, 1): box(bz, (.1, .1, 1.3), (sx * .9, 0, .65), mat("lamp"), rot=(0, sx * 10, 0))
    for z in (.55, 1.05): box(bz, (2.2, .1, .3), (0, 0, z), mat("yellowc"), bev=.03)
    sec_cam(g, 5.8, d / 2 - .4, 4.0, 0)
    # tủ hồ sơ phải
    for i in range(2): cabinet(g, 5.6, -1.0 + i * 1.4, 3.2, "steel", 90, 4)
    return g



PAL.update(shopwall=(244, 214, 168), shoptile=(238, 200, 150), shoptile2=(222, 180, 130), redc=(214, 46, 40), fridge=(216, 44, 40), prod1=(70, 160, 220), prod2=(240, 190, 50), prod3=(90, 190, 90), prod4=(230, 90, 150), prod5=(240, 130, 40), darkdoor=(110, 114, 126), ladder=(236, 190, 50))


def pendant(g, x, y, h, z=3.6):
    cyl(g, .04, h - z, (x, y, (h + z) / 2), mat("lamp"), v=6); cyl(g, .65, .45, (x, y, z), mat("redc", coat=.4), v=24, r2=.2); ball(g, .22, (x, y, z - .15), glow("pend", (255, 220, 150), 8), seg=8)


def shelf_unit(g, x, y, w, hgt, yaw=0, tiers=4, depth=.9, seed=1):
    import random as _r; rr = _r.Random(seed); c = g.sub("shop_shelf", (x, y, 0), yaw); wd = mat("crate", coat=.2)
    box(c, (w, depth, .14), (0, 0, .07), wd); box(c, (.12, depth, hgt), (-w / 2, 0, hgt / 2), wd); box(c, (.12, depth, hgt), (w / 2, 0, hgt / 2), wd); box(c, (w, .08, hgt), (0, depth / 2 - .04, hgt / 2), mat("brown")); box(c, (w + .1, depth + .1, .12), (0, 0, hgt), wd)
    cols = ("prod1", "prod2", "prod3", "prod4", "prod5", "redc", "white")
    for t in range(tiers):
        z = .3 + t * (hgt - .4) / tiers; box(c, (w, depth, .1), (0, 0, z), wd)
        xx = -w / 2 + .3
        while xx < w / 2 - .25:
            bw = rr.uniform(.22, .38); bh = rr.uniform(.4, .62); col = rr.choice(cols)
            k = rr.random(); z0 = z + .05
            if k < .35:
                cyl(c, bw * .5, bh * .62, (xx, -.1, z0 + bh * .31), mat(col, coat=.4), v=12); cyl(c, bw * .5, .16, (xx, -.1, z0 + bh * .6), mat(col, coat=.4), v=12, r2=.2 * bw)
                cyl(c, bw * .2, bh * .3, (xx, -.1, z0 + bh * .78), mat(col, coat=.4), v=8); cyl(c, bw * .24, .07, (xx, -.1, z0 + bh * .96), mat("white"), v=8)
                cyl(c, bw * .52, bh * .22, (xx, -.1, z0 + bh * .3), mat("white"), v=12)
            elif k < .6:
                cyl(c, bw * .42, bh * .8, (xx, -.1, z0 + bh * .4), mat(col, coat=.4), v=12); cyl(c, bw * .43, bh * .2, (xx, -.1, z0 + bh * .42), mat("white"), v=12); cyl(c, bw * .38, .05, (xx, -.1, z0 + bh * .81), mat("steel"), v=12)
            else:
                box(c, (bw, .4, bh), (xx, -.1, z0 + bh / 2), mat(col, coat=.2), bev=.03); box(c, (bw * .7, .02, bh * .32), (xx, -.31, z0 + bh * .55), mat("white", bump=0))
            xx += bw + .08
    return c


def fridge(g, x, y, yaw=0):
    c = g.sub("fridge", (x, y, 0), yaw); box(c, (1.6, 1.3, 3.8), (0, 0, 1.9), mat("fridge", coat=.4), bev=.1); box(c, (1.3, .06, 3.0), (0, -.67, 1.9), glow("frig", (190, 225, 255), 1.4))
    for z in (1.0, 1.9, 2.8): box(c, (1.3, .08, .05), (0, -.7, z), mat("steel"))
    for k in range(3):
        for i in range(4): cyl(c, .12, .5, (-.5 + i * .33, -.65, 1.2 + k * .9), mat(("prod1", "prod2", "prod4", "prod3")[(i + k) % 4], coat=.3), v=10)
    box(c, (.08, .12, 1.4), (.72, -.72, 1.9), mat("steel"))


def sale_board(g, x, y, yaw=0, s=1.0):
    c = g.sub("sale", (x, y, 0), yaw); box(c, (1.7 * s, .16, 2.2 * s), (0, 0, 1.3 * s), mat("brown"), rot=(-8, 0, 0), bev=.05); box(c, (1.5 * s, .02, 2.0 * s), (0, -.1, 1.3 * s), mat("choc"), rot=(-8, 0, 0)); text(c, "SALE\n50%", .5 * s, (0, -.18, 1.45 * s), mat("white"), rot=(82, 0, 0), ext=.03)


def cart_wire(g, x, y, yaw=0, s=1.0):
    c = g.sub("cart", (x, y, 0), yaw); cm = mat("redc", coat=.4)
    for zz in (.9 * s, 1.9 * s):
        box(c, (1.6 * s, .06, .06), (0, -.5 * s, zz), cm); box(c, (1.6 * s, .06, .06), (0, .5 * s, zz), cm); box(c, (.06, 1.0 * s, .06), (-.8 * s, 0, zz), cm); box(c, (.06, 1.0 * s, .06), (.8 * s, 0, zz), cm)
    for k in range(-3, 4):
        for sy in (-.5, .5): box(c, (.04, .04, 1.0 * s), (k * .26 * s, sy * s, 1.4 * s), cm)
        box(c, (.04, 1.0 * s, .04), (k * .26 * s, 0, .9 * s), cm)
    box(c, (.1, .1, .9 * s), (-.85 * s, 0, 2.2 * s), cm, rot=(0, 20, 0)); box(c, (.06, 1.0 * s, .06), (-1.05 * s, 0, 2.6 * s), cm)
    for sx in (-.6, .6):
        for sy in (-.35, .35): cyl(c, .12, .08, (sx * s, sy * s, .15), mat("lamp"), rot=(90, 0, 0), v=12); cyl(c, .04, .75 * s, (sx * s, sy * s, .55 * s), mat("steel"), v=6)


def basket(g, x, y, z, yaw=0):
    c = g.sub("basket", (x, y, z), yaw); cm = mat("redc", coat=.4); box(c, (.9, .6, .05), (0, 0, .03), cm)
    for k in range(-3, 4): box(c, (.03, .6, .03), (k * .13, 0, .03), cm); [box(c, (.03, .03, .4), (k * .13, sy, .22), cm) for sy in (-.3, .3)]
    for sy in (-.3, .3): box(c, (.9, .04, .04), (0, sy, .42), cm)
    box(c, (.04, .6, .04), (-.45, 0, .42), cm); box(c, (.04, .6, .04), (.45, 0, .42), cm)


def shop_inside(ox):
    g = G("shopin", (ox, 0, 0)); g.w = 14; w, d, h = 14, 9.5, 4.6
    shell(g, w, d, h, wall="shopwall", floor=checker("shoptiles", PAL["shoptile"], PAL["shoptile2"], 1.6), trim="brownf", wainscot=True)
    for x in (-3.4, 3.4): pendant(g, x, 0.6, h, 3.4)
    window_side(g, -1, -2.0, 2.6, 3.0, 3.2)
    # biển CRAZY SHOP (quả táo đỏ) giữa tường sau + quầy đỏ + màn hình + người bán
    ball(g, 1.35, (0, d / 2 - .25, 3.3), mat("redc", coat=.5), sc=(1.12, .2, .88), seg=36); ball(g, .38, (-.05, d / 2 - .45, 4.45), mat("redc", coat=.5), sc=(1, .3, .6), seg=10) if False else None
    ball(g, .5, (.3, d / 2 - .4, 4.55), mat("tree", coat=.3), sc=(1.4, .25, .6), seg=10); cyl(g, .05, .4, (0, d / 2 - .4, 4.45), mat("brown"), v=6)
    text(g, "CRAZY", .72, (0, d / 2 - .62, 3.7), mat("gold", coat=.3), ext=.1); text(g, "SHOP", .72, (0, d / 2 - .62, 2.85), mat("gold", coat=.3), ext=.1)
    ct = g.sub("counter", (0, 2.4, 0)); box(ct, (6.0, 1.5, 1.4), (0, 0, .7), mat("redc", coat=.3), bev=.08); box(ct, (6.3, 1.8, .16), (0, 0, 1.45), mat("woodo", coat=.3), bev=.05)
    box(ct, (5.4, .05, .7), (0, -.78, .75), mat("shoptile")); monitor(ct, 2.0, .1, 1.53, 0, 1.0); box(ct, (.8, .6, .3), (.3, -.1, 1.7), mat("white"), bev=.05); box(ct, (.6, .4, .5), (-.9, .2, 1.8), mat("crate"), bev=.04)
    for sx in (-3.0, 3.0): cyl(ct, .75, 1.4, (sx, 0, .7), mat("redc", coat=.3), v=24); cyl(ct, .85, .16, (sx, 0, 1.45), mat("woodo", coat=.3), v=24)
    box(ct, (5.8, .08, .1), (0, -.78, 1.25), mat("gold", coat=.3)); box(ct, (.9, .06, .35), (-1.6, -.78, .8), mat("white"))
    sx0 = -2.1; ball(ct, .42, (sx0, .35, 2.25), mat("skin"), seg=16); cyl(ct, .48, .3, (sx0, .35, 2.6), mat("gold", coat=.3), v=16, r2=.3); box(ct, (.55, .45, .55), (sx0, .35, 1.75), mat("blue2"), bev=.1)
    for ex in (-.14, .14): ball(ct, .06, (sx0 + ex, .0, 2.3), mat("lamp"), seg=8); box(ct, (.2, .03, .05), (sx0 + ex, -.02, 2.42), mat("lamp"), rot=(0, ex * 160, 0))
    box(ct, (.3, .04, .06), (sx0, -.02, 2.12), mat("lamp"), bev=.02); box(ct, (.5, .2, .06), (sx0, .35, 2.82), mat("gold"), bev=.02) if False else None
    # kệ hàng hai bên và quầy giữa
    shelf_unit(g, -6.3, 2.6, 3.0, 3.2, 90, 4, .9, 1) ; shelf_unit(g, -6.3, -.6, 3.0, 3.2, 90, 4, .9, 2); shelf_unit(g, 6.3, 2.6, 3.0, 3.2, -90, 4, .9, 3); shelf_unit(g, 6.3, -.6, 3.0, 3.2, -90, 4, .9, 4)
    shelf_unit(g, -4.3, 4.35, 2.4, 3.2, 0, 4, .8, 5); shelf_unit(g, 4.3, 4.35, 2.4, 3.2, 0, 4, .8, 6)
    shelf_unit(g, -3.3, -1.0, 2.4, 1.8, 0, 2, .9, 7); shelf_unit(g, 3.3, -1.0, 2.4, 1.8, 0, 2, .9, 8)
    fridge(g, 5.2, 4.1, 0)
    # thảm đỏ, bảng SALE, cây cảnh, giỏ
    box(g, (3.4, 1.4, .05), (0, -2.6, .03), mat("redc", coat=.1), bev=.02); sale_board(g, -5.4, -2.6, 8, 1.1); plant(g, -6.0, -2.4, 1.0, "crate"); plant(g, 6.0, -2.2, 1.1, "brown"); plant(g, -3.0, 4.0, .6); cart_wire(g, 5.0, 0.2, 90, .85); cart_wire(g, 5.0, -1.2, 80, .85); basket(g, -1.8, -3.9, 0, 10); basket(g, -1.0, -4.0, 0, -10); basket(g, -1.4, -3.95, .45, 0)
    return g


def backroom(ox):
    g = G("backroom", (ox, 0, 0)); g.w = 12; w, d, h = 12, 8.4, 4.4
    shell(g, w, d, h, wall="wallg", floor=checker("shoptiles2", (230, 196, 146), (214, 176, 128), 1.6), trim="metal", wainscot=False)
    cyl(g, .04, .6, (2.0, 1.0, h - .3), mat("lamp"), v=6); cyl(g, .7, .4, (2.0, 1.0, h - .7), mat("lamp"), v=24, r2=.2); ball(g, .3, (2.0, 1.0, h - 1.0), glow("pend2", (255, 236, 180), 8), seg=10)
    for yy in (2.0, -1.0): cyl(g, .14, w - .6, (0, yy, h - .35), mat("steel"), rot=(0, 90, 0), v=10)
    cyl(g, .14, d - 1.0, (-w / 2 + .6, 0, h - .35), mat("steel"), rot=(90, 0, 0), v=10); cyl(g, .14, 1.4, (-w / 2 + .6, 2.0, h - 1.0), mat("steel"), v=10)
    for yy in (-1.0, 2.0): box(g, (.3, .3, .3), (-4.0, yy, h - .35), mat("lamp"), bev=.04)
    box(g, (.8, .2, 1.1), (-.8, d / 2 - .1, 2.7), mat("steel", coat=.2), bev=.05); box(g, (.6, .04, .8), (-.8, d / 2 - .22, 2.7), mat("metal"))
    # cửa xám giữa tường sau
    box(g, (2.4, .28, 3.6), (1.8, d / 2 - .15, 1.8), mat("darkdoor", coat=.2), bev=.05); box(g, (.18, .1, .4), (2.6, d / 2 - .32, 1.7), mat("steel")); box(g, (.5, .04, .5), (1.8, d / 2 - .31, 2.8), mat("paper"))
    # kệ thép đầy thùng (trái + phải), thang vàng, xe đẩy
    def rack(x, y, wd, yaw=0, seed=1):
        import random as _r; rr = _r.Random(seed); r = g.sub("rk", (x, y, 0), yaw); rm = mat("metal", coat=.2)
        for sx in (-wd / 2, wd / 2):
            for sy in (-.55, .55): box(r, (.14, .14, 3.8), (sx, sy, 1.9), rm)
        for z in (.4, 1.6, 2.8, 3.8):
            box(r, (wd, 1.3, .12), (0, 0, z), mat("steel"))
            if z < 3.8:
                xx = -wd / 2 + .6
                while xx < wd / 2 - .4:
                    bw = rr.uniform(.8, 1.1); bh = rr.uniform(.7, .95); crate_box(r, xx, rr.uniform(-.1, .1), z + .06, bw, 1.0, bh, rr.choice(("cardboard", "cardboard", "crate", "bluechair"))); xx += bw + .12
    rack(-3.2, 3.0, 5.2, 0, 1); rack(-5.7, -.8, 4.2, 90, 2); rack(5.4, 0.8, 4.6, 90, 3)
    ld = g.sub("ladder", (3.6, 3.2, 0), 0)
    for sx in (-.5, .5): box(ld, (.1, .1, 3.0), (sx, 0, 1.5), mat("ladder"), rot=(8, 0, 0))
    for k in range(6): box(ld, (1.0, .08, .1), (0, -.1 + k * .02, .4 + k * .45), mat("ladder"))
    tr = g.sub("trolley", (4.6, -1.8, 0), -20); box(tr, (.9, .08, 1.6), (0, .5, 1.1), mat("redc", coat=.3), rot=(-12, 0, 0), bev=.03); box(tr, (.9, 1.0, .08), (0, 0, .3), mat("redc", coat=.3), bev=.03)
    for sx in (-.4, .4): cyl(tr, .22, .12, (sx, .1, .2), mat("lamp"), rot=(0, 90, 0), v=16)
    crate_box(g, -1.0, 1.2, 0, 1.2, 1.2, 1.0, "cardboard"); crate_box(g, -1.0, 1.2, 1.0, .9, .9, .7, "crate", 20)
    return g

ROOMS = dict(lobby=(lobby, 0, "sảnh / quầy tiếp tân"), office=(office, 40, "phòng Bob"), cell=(cell, 80, "phòng giam"), evidence=(evidence, 120, "kho vật chứng"), shop=(shop_inside, 160, "Crazy Shop trong"), back=(backroom, 200, "phòng sau Crazy Shop"))
CAM = dict(lobby=((0, -9.2, 2.6), (0, 3, 2.3), 22), office=((0, -9.0, 2.7), (0, 3, 2.4), 22), cell=((0, -9.0, 2.6), (0, 2, 2.2), 20), evidence=((0, -9.2, 2.5), (0, 3, 2.2), 21), shop=((0, -9.6, 2.7), (0, 3, 2.3), 21), back=((-1.0, -9.0, 2.6), (0.5, 3, 2.2), 21))


def lights_for(ox, w, d, h, energy):
    for y in (-.5, d * .25):
        ld = bpy.data.lights.new("L", "AREA"); ld.energy = energy; ld.size = 3.0; ld.shape = "RECTANGLE"; ld.size_y = 3.0; ld.color = (1, .96, .9)
        o = bpy.data.objects.new("L", ld); bpy.context.collection.objects.link(o); o.location = (ox, y, h - .2); o.rotation_euler = (0, 0, 0)
    pl = bpy.data.lights.new("F", "POINT"); pl.energy = energy * .25; pl.shadow_soft_size = 1.2; o = bpy.data.objects.new("F", pl); bpy.context.collection.objects.link(o); o.location = (ox, -d / 2 + .5, h * .6)


def world():
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (.55, .72, 1, 1); bg.inputs["Strength"].default_value = .45; sc.world = w


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out = Path(a[0]); out.mkdir(parents=True, exist_ok=True); want = [x for x in a[1:] if x in ROOMS or x == "all"] or ["lobby"]
    if "all" in want: want = list(ROOMS)
    sbl.reset(); sc = sbl.setup_render(1280, 720, samples=48); world()
    dims = dict(lobby=(14, 9, 4.6), office=(12, 8.4, 4.4), cell=(12, 8.0, 4.4), evidence=(13, 8.4, 4.4), shop=(14, 9.5, 4.6), back=(12, 8.4, 4.4))
    for v in want:
        fn, ox, _ = ROOMS[v]; fn(ox); lights_for(ox, dims[v][0], dims[v][1], dims[v][2], 260)
    if W.CYC:
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(os.environ.get("WT_SAMPLES", "48")); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
    for v in want:
        fn, ox, _ = ROOMS[v]; loc, tgt, lens = CAM[v]
        sbl.camera((loc[0] + ox, loc[1], loc[2]), (tgt[0] + ox, tgt[1], tgt[2]), lens=lens); sbl.render(out / f"in-{v}.png"); print("INTERIOR", v)
