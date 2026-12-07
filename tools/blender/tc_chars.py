"""TÀI CHÍNH: nhân vật đất sét giản lược (đồ họa thấp, EEVEE) cùng phong cách WEIRD TOWN: đầu cầu to + viền đen dày, thân nhỏ, tay chân dây đen, nắm tay/giày to,
phong phú ở tóc/nón, mặt, trang phục, vật mang theo. Dựng trên sbl.Character; mặt bằng hình khối 3D (mắt, mày, miệng) nên đổi biểu cảm không cần texture.
Dàn nhân vật: MINH (người gửi tiền, hoodie xanh lá), CÔ NGÂN (nhân viên ngân hàng, vest đỏ), ÔNG TÂM (chủ doanh nghiệp, nón bảo hộ vàng), BEEP-VND (hộp vàng, két sắt biết đi — dùng sau)."""
import math, os, sys
from pathlib import Path
ROOT = Path(os.environ.get("WT_ROOT", Path(__file__).resolve().parents[2])); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
from mathutils import Vector
import sbl

# màu trong mã viết theo sRGB; Blender (Standard) coi là tuyến tính → đổi sang tuyến tính để không bị nhạt
_lin = lambda c: tuple(v ** 2.2 for v in c)
_o_toon, _o_pbr, _o_line = sbl.mat_toon, sbl.mat_pbr, sbl.curve_line
sbl.mat_toon = lambda n, c, **k: _o_toon(n, _lin(c), **k)
sbl.mat_pbr = lambda n, c, **k: _o_pbr(n, _lin(c), **k)
sbl.curve_line = lambda n, pts, radius=.011, color=(0.03, 0.025, 0.03), **k: _o_line(n, pts, radius, _lin(color), **k)

CAST = {
    "minh":  dict(skin=(.98, .84, .70), body=(.30, .62, .36), hair=(.10, .07, .06), kind="hoodie"),
    "ngan":  dict(skin=(.98, .86, .74), body=(.78, .16, .20), hair=(.16, .08, .05), kind="clerk"),
    "tam":   dict(skin=(.90, .70, .55), body=(.95, .55, .15), hair=(.20, .20, .22), kind="boss"),
    # người qua đường / khách (nền, đám đông)
    "an":    dict(skin=(.98, .84, .70), body=(.55, .38, .78), hair=(.30, .18, .10), kind="plain"),
    "binh":  dict(skin=(.86, .66, .50), body=(.20, .62, .66), hair=(.08, .08, .10), kind="plain"),
    "hoa":   dict(skin=(.98, .86, .74), body=(.92, .45, .62), hair=(.10, .06, .05), kind="bun"),
    "bao":   dict(skin=(.92, .74, .58), body=(.90, .78, .25), hair=(.45, .30, .15), kind="plain"),
}


def surf(hc, R, x, z, k=1.0):
    """Điểm trên mặt trước (-Y) của đầu cầu tại độ lệch (x, z) theo R."""
    y = -math.sqrt(max(R * R - (x * R) ** 2 - (z * R) ** 2, 1e-6))
    return Vector((hc.x + x * R, hc.y + y * k, hc.z + z * R))


def mt(name, col, **k): return sbl.mat_toon(name, col, **k)


# (nâng mày, nghiêng mày độ: dương = đầu mày trong nhướng lên (lo/buồn), âm = đầu mày trong cau xuống (giận)) cho mày phải (s=+1); mày trái lấy đối xứng trừ khi có bản riêng
BROW = {"smile": ((.0, 0), (.0, 0)), "joy": ((.07, -4), (.07, -4)), "wonder": ((.17, 0), (.17, 0)), "think": ((.12, -10), (-.03, 12)), "worry": ((.06, 24), (.06, 24)),
        "sad": ((.02, 34), (.02, 34)), "angry": ((-.05, -30), (-.05, -30)), "shock": ((.27, 0), (.27, 0)), "laugh": ((.10, -6), (.10, -6))}
EYE = {"smile": (1, .45, 1.15), "joy": (1, .45, .9), "wonder": (1.1, .45, 1.35), "think": (1, .45, 1.1), "worry": (1, .45, 1.2), "sad": (1, .45, .95), "angry": (1.05, .45, .78), "shock": (1.3, .45, 1.7), "laugh": (1, .45, .55)}


def face(c, emo="smile", look=(0, 0)):
    """Mắt/mày/miệng. emo: smile | joy | wonder | think | worry | sad | angry | shock | laugh. look = (dx, dz) hướng nhìn của đồng tử."""
    R, hc, n = c.R, c.head_c, c.name
    wh, bl = mt(n + "_wh", (1, 1, 1), steps=(.1, .2)), mt(n + "_bl", (.02, .02, .03), steps=(.1, .2))
    eyes = []
    for s in (-1, 1):
        p = surf(hc, R, s * .34, .12); es = EYE[emo]; e = sbl.sphere(f"{n}_eye{s}", R * .17, tuple(p), es); e.data.materials.append(wh); sbl.outline(e, c.D * .012)
        q = surf(hc, R, s * .34 + look[0] * .06, .12 + look[1] * .06, 1.0); q.y -= R * .05
        pr = .055 if emo == "shock" else .075
        pu = sbl.sphere(f"{n}_pup{s}", R * pr, tuple(q), (1, .5, 1)); pu.data.materials.append(bl)
        hl = sbl.sphere(f"{n}_pup_hl{s}", R * .026, (q.x - R * .022, q.y - R * .035, q.z + R * .028)); hl.data.materials.append(wh)   # điểm sáng trong mắt: mắt có hồn
        c.parts += [e, pu, hl]; eyes += [e, pu, hl]
        lift, tilt = BROW[emo][0 if s > 0 else 1]
        bp = surf(hc, R, s * .36, .40 + lift); b = sbl.box(f"{n}_brow{s}", (R * .30, R * .06, R * .075), tuple(bp), (0, math.radians(tilt * s), 0)); b.data.materials.append(bl); c.parts.append(b)
    mp = surf(hc, R, 0, -.38)

    def arc(amount, half=.32, zc=-.30, name="_mouth", w=.045):
        pts = []
        for x in (-half, -half / 2, 0, half / 2, half):
            zz = zc - amount * (1 - (x / half) ** 2); pts.append((hc.x + x * R, surf(hc, R, x, zz).y - R * .03, hc.z + R * zz))
        m = sbl.curve_line(n + name, pts, R * w, color=(.02, .02, .03)); c.parts.append(m); return m

    def blob(sc_, r=.16, dz=0.0, name="_mouth", col=None):
        o = sbl.sphere(n + name, R * r, (mp.x, mp.y - R * .01, mp.z + R * dz), sc_); o.data.materials.append(col or bl); c.parts.append(o); return o
    if emo == "smile": arc(.10)
    elif emo == "joy":
        arc(.14); t = sbl.sphere(n + "_teeth", R * .17, (mp.x, mp.y - R * .02, hc.z - R * .40), (1.3, .3, .5)); t.data.materials.append(wh); c.parts.append(t)
    elif emo == "laugh":
        blob((1.55, .35, 1.0), .20, .03); t = sbl.sphere(n + "_teeth", R * .17, (mp.x, mp.y - R * .05, mp.z + R * .09), (1.2, .25, .38)); t.data.materials.append(wh); c.parts.append(t)
        tg = sbl.sphere(n + "_tongue", R * .10, (mp.x, mp.y - R * .05, mp.z - R * .04), (1.3, .3, .6)); tg.data.materials.append(mt(n + "_tgm", (.9, .35, .4))); c.parts.append(tg)
    elif emo == "wonder": blob((.65, .35, .85), .15)
    elif emo == "shock": blob((.8, .35, 1.25), .17, -.01)
    elif emo == "worry": arc(-.07, .24, -.36)
    elif emo == "sad":
        arc(-.12, .26, -.38)
        for s in (1,):
            tp = surf(hc, R, .46, -.12); tr = sbl.sphere(n + "_tear", R * .075, (tp.x, tp.y - R * .03, tp.z), (.8, .5, 1.3)); tr.data.materials.append(mt(n + "_tearm", (.45, .75, 1.0))); c.parts.append(tr)
    elif emo == "angry":
        arc(-.05, .26, -.38, w=.055); t = sbl.box(n + "_grit", (R * .34, R * .03, R * .07), (mp.x, mp.y - R * .04, mp.z + R * .02)); t.data.materials.append(wh); c.parts.append(t)
    else:   # think: miệng chéo
        m = sbl.curve_line(n + "_mouth", [(hc.x - R * .2, mp.y, mp.z), (hc.x, mp.y, mp.z + R * .02), (hc.x + R * .2, mp.y, mp.z + R * .08)], R * .045, color=(.02, .02, .03)); c.parts.append(m)
    if emo in ("joy", "laugh", "smile"):
        for s in (-1, 1):
            ck = surf(hc, R, s * .58, -.12); bk = sbl.sphere(f"{n}_blush{s}", R * .12, (ck.x, ck.y - R * .02, ck.z), (1.2, .3, .7)); bk.data.materials.append(mt(n + "_bm", (1, .55, .55))); c.parts.append(bk)
    nz = sbl.sphere(n + "_nose", R * .10, tuple(surf(hc, R, 0, -.05, 1.0) + Vector((0, -R * .02, 0))), (1, .8, 1)); nz.data.materials.append(mt(n + "_nz", (.95, .72, .6)))
    c.parts.append(nz); c.eyes = eyes; return c


def hair_and_hat(c, kind, hair):
    R, hc, n = c.R, c.head_c, c.name; hm = mt(n + "_hair", hair, steps=(.2, .5))
    if kind == "hoodie":      # tóc rối xù + mũ hoodie sau gáy
        for i, (x, y, z, s) in enumerate([(-.55, .05, .62, .5), (-.2, .15, .88, .55), (.2, .1, .90, .55), (.55, .05, .6, .5), (0, .4, .75, .6), (-.8, .2, .35, .38), (.8, .2, .35, .38)]):
            h = sbl.sphere(f"{n}_h{i}", R * s, (hc.x + x * R, hc.y + y * R, hc.z + z * R)); h.data.materials.append(hm); sbl.outline(h, c.D * .03); c.parts.append(h)
        hd = sbl.sphere(n + "_hood", R * .9, (hc.x, hc.y + R * .85, c.torso_center.z + c.tl * .42), (1.1, .55, .55)); hd.data.materials.append(c.mat_body); sbl.outline(hd, c.D * .03); c.parts.append(hd)
    elif kind == "clerk":     # tóc ngắn + búi + tai nghe + thẻ tên
        cap = sbl.sphere(n + "_hairc", R * 1.04, (hc.x, hc.y + R * .10, hc.z + R * .22), (1, 1, .86)); cap.data.materials.append(hm); sbl.outline(cap, c.D * .03); c.parts.append(cap)
        bun = sbl.sphere(n + "_bun", R * .38, (hc.x, hc.y + R * .15, hc.z + R * 1.12)); bun.data.materials.append(hm); sbl.outline(bun, c.D * .03); c.parts.append(bun)
        hs = sbl.curve_line(n + "_headset", [(hc.x - R * 1.0, hc.y, hc.z + R * .1), (hc.x - R * .9, hc.y - R * .25, hc.z - R * .35), (hc.x - R * .45, hc.y - R * .85, hc.z - R * .55)], R * .05, color=(.1, .1, .12)); c.parts.append(hs)
        tg = sbl.box(n + "_tag", (c.D * .16, c.D * .02, c.D * .08), (c.root.x + c.D * .2, c.root.y - c.tw / 2 * .95, c.torso_center.z + c.tl * .2)); tg.data.materials.append(mt(n + "_tgm", (1, 1, 1))); c.parts.append(tg)
    elif kind in ("plain", "bun"):   # khách: tóc ngắn (+ búi)
        cap = sbl.sphere(n + "_hairc", R * 1.04, (hc.x, hc.y + R * .10, hc.z + R * .22), (1, 1, .86)); cap.data.materials.append(hm); sbl.outline(cap, c.D * .03); c.parts.append(cap)
        if kind == "bun": bun = sbl.sphere(n + "_bun", R * .36, (hc.x + R * .5, hc.y + R * .15, hc.z + R * 1.0)); bun.data.materials.append(hm); sbl.outline(bun, c.D * .03); c.parts.append(bun)
    elif kind == "boss":      # nón bảo hộ vàng + ria
        dm = sbl.sphere(n + "_hat", R * 1.07, (hc.x, hc.y, hc.z + R * .42), (1, 1, .62)); dm.data.materials.append(mt(n + "_hatm", (.98, .82, .12), steps=(.25, .6))); sbl.outline(dm, c.D * .035); c.parts.append(dm)
        br = sbl.cyl(n + "_brim", R * 1.22, R * .09, (hc.x, hc.y - R * .10, hc.z + R * .30), mat=mt(n + "_brimm", (.98, .82, .12))); sbl.outline(br, c.D * .03); c.parts.append(br)
        mu = sbl.sphere(n + "_stache", R * .30, tuple(surf(hc, R, 0, -.22) + Vector((0, -R * .03, 0))), (1.9, .45, .6)); mu.data.materials.append(hm); c.parts.append(mu)


def prop_in_hand(c, kind, side=1):
    """Vật cầm trên tay (vị trí tay đã biết sau limbs): 'cash' = xấp tiền xanh có dải, 'phone', 'plan'."""
    hp = Vector(c.anch["arm_r" if side > 0 else "arm_l"]) + Vector(c.hand_rel)
    if kind == "cash":
        for i in range(3):
            b = sbl.box(f"{c.name}_cash{i}", (c.D * .42, c.D * .20, c.D * .05), (hp.x, hp.y - c.D * .1, hp.z + c.D * .02 + i * c.D * .05)); b.data.materials.append(mt(c.name + "_cashm", (.45, .78, .45))); sbl.outline(b, c.D * .012); c.parts.append(b)
        bd = sbl.box(c.name + "_band", (c.D * .08, c.D * .21, c.D * .16), (hp.x, hp.y - c.D * .1, hp.z + c.D * .06)); bd.data.materials.append(mt(c.name + "_bandm", (.95, .8, .3))); c.parts.append(bd)


def build(who, loc=(0, 0, 0), emo="smile", pose=None, hold=None, look=(0, 0), D=.62, limbs=True, emos=None):
    s = CAST[who]
    c = sbl.Character(who, loc, D=D, body_color=s["body"], skin=s["skin"], torso_w=.66, torso_len=1.15, leg_heads=1.2, arm_heads=1.05)
    c.mat_skin.node_tree.nodes  # (da dùng mat_toon: không texture mặt)
    c.limbs_on = limbs
    if limbs: c.limbs(pose, lw_k=.05, hand_k=.10)
    else: c.anch = {}
    c.hand_rel = (((pose or {}).get("arm_r") or [(.3 * D, 0, -1.35 * D)])[-1]) if pose and "arm_r" in pose else (.3 * D, 0, -1.35 * D)
    # nắm tay/giày to
    for k in ("leg_l", "leg_r"):
        a = Vector(c.anch[k]); foot = Vector((a.x + (-.02 if k == "leg_l" else .02) * D, a.y - D * .12, c.floor_z + D * .10))
        sh = sbl.sphere(f"{who}_shoe{k}", D * .20, tuple(foot), (1.0, 1.6, .75)); sh.data.materials.append(mt(who + "_shoem", (.12, .10, .12))); sbl.outline(sh, D * .02); c.parts.append(sh)
    face(c, emo, look); hair_and_hat(c, s["kind"], s["hair"])
    if hold: prop_in_hand(c, hold, 1)
    root = bpy.data.objects.new(who + "_root", None); bpy.context.collection.objects.link(root); root.location = (0, 0, 0)   # các bộ phận đã ở toạ độ thế giới; root giữ gốc để di chuyển/nhấp nhô
    for o in c.parts:
        mw = o.matrix_world.copy(); o.parent = root
    c.root_obj = root; return c
