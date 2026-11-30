"""Nhân vật 3D film-submarine (chạy TRONG Blender). Mỗi nhân vật = Actor: đầu cầu (mặt = texture) + mũ/tóc/râu + thân viên thuốc NGẮN rộng ≈ 0.85 đầu + tay/chân dây mảnh.
Thông số đo từ crop gốc `episodes/sub/ref/*.png`: thân dài ≈ 1.2 D, rộng ≈ 0.85 D; chân ≈ 3 D; tay ≈ 1.5 D; nét ≈ 0.03 D.
Quy ước: máy nhìn +Y, nhân vật quay mặt -Y; yaw xoay quanh Z (0 = quay mặt về máy). Đơn vị mét, D = đường kính đầu."""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sbl
import sbl as _sbl
RIM = (1.0, .78, .55)
HALF = ((-.85, -.45, .30), .22, (.46, .49, .64))   # sáng từ trái, nửa phải tối lạnh (như mũ thợ lặn gốc)
def mat_toon(name, color, **k):
    k.setdefault("rim", RIM); k.setdefault("half", HALF); return _sbl.mat_toon(name, color, **k)
from sbl import mat_pbr, sphere, pill, box, cyl, curve_line
OLK = 2.2
PR = dict(tw=1.0, tl=1.05, leg=1.7, arm=1.3)   # tỉ lệ theo D (đo từ cảnh thuyền trưởng gốc: chân ~1.5-1.7 D, thân rộng ~ đầu)
def outline(o, t): return sbl.outline(o, t * OLK)

CREAM = (.99, .95, .86)
# kiểu từng nhân vật (màu theo ảnh gốc, tuyến tính hoá nhẹ bằng toon)
SPEC = {
    "capt": dict(body=(.93, .84, .56), skin=CREAM, hair=(.20, .11, .07), hat="peaked", hat_col=(.05, .07, .16), band=(.95, .78, .2), details=("collar", "tie", "belt", "pockets", "buttons")),
    "cg":   dict(body=(.10, .17, .45), skin=CREAM, hair=(.07, .05, .05), hat="peaked", hat_col=(.93, .92, .88), band=(.05, .05, .08), details=("collar_w", "belt_g", "gold_buttons")),
    "mar1": dict(body=(.50, .72, .93), skin=CREAM, hair=None, hat="band", hat_col=(.78, .08, .08), details=("collar", "tie_r", "belt")),
    "mar2": dict(body=(.12, .24, .62), skin=CREAM, hair=None, hat="beanie", hat_col=(.05, .05, .07), details=("collar_w", "tie", "buttons_s", "belt")),
    "mar3": dict(body=(.93, .93, .95), skin=CREAM, hair=(.95, .32, .08), hat="tuft", hat_col=(.95, .32, .08), details=("stripes", "scarf_r")),
    "rb":   dict(body=(.58, .60, .66), skin=CREAM, hair=(.28, .16, .10), hat="beanie_pom", hat_col=(.78, .06, .06), details=("scarf_y", "buttons_s", "belt_t")),
    "off":  dict(body=(.08, .42, .18), skin=CREAM, hair=None, hat="bald", hat_col=None, details=("collar_w", "tie_g", "buttons_s")),
    "div1": dict(body=(.60, .70, .52), skin=CREAM, hair=None, hat="helmet", hat_col=(.82, .60, .12), details=("belt_br", "collar", "buttons")),
    "div2": dict(body=(.58, .33, .20), skin=CREAM, hair=None, hat="helmet", hat_col=(.50, .26, .10), details=("belt_k", "tie_r", "buttons")),
}


def _m(name, col, **k): return mat_toon(name, col, **k)


class Actor:
    def __init__(self, key, D=.30, uid=None, face_tex=None):
        self.key, self.D = key, D; sp = SPEC[key]; self.sp = sp; n = uid or key; self.n = n; R = D / 2; self.R = R
        self.tw, self.tl, self.leg, self.arm = D * PR["tw"], D * PR["tl"], D * PR["leg"], D * PR["arm"]
        self.root = bpy.data.objects.new(n + "_root", None); bpy.context.collection.objects.link(self.root)
        self.body = bpy.data.objects.new(n + "_body", None); bpy.context.collection.objects.link(self.body); self.body.parent = self.root
        self.headp = bpy.data.objects.new(n + "_headp", None); bpy.context.collection.objects.link(self.headp); self.headp.parent = self.body
        self.tb = self.leg; self.tc = self.tb + self.tl / 2; self.tt = self.tb + self.tl            # đáy/giữa/đỉnh thân (z so với sàn)
        self.hz = self.tt + D * .40                                                                 # tâm đầu
        self.headp.location = (0, 0, self.hz)
        self.face_img = None; self.parts = []
        self._skin = mat_toon(n + "_skin", sp["skin"], tex=face_tex or "", uvscale=.390625 / R, shadow=tuple(c * .66 for c in sp["skin"]), mid=tuple(c * .88 for c in sp["skin"])) if face_tex else mat_toon(n + "_skin", sp["skin"])
        self.head = sphere(n + "_head", R, (0, 0, 0)); self.head.data.materials.append(self._skin); outline(self.head, D * .03); self.head.parent = self.headp
        self._build_torso(); self._build_head_gear(); self._build_limbs()
        self.apply_shadows()

    # ------------------------------------------------------------------ cấu tạo
    def _p(self, o, parent): o.parent = parent; self.parts.append(o); return o

    def _build_torso(self):
        sp, D, n = self.sp, self.D, self.n
        self.mat_body = mat_toon(n + "_bm", sp["body"], steps=(.18, .50))
        t = pill(n + "_torso", self.tw / 2, self.tl, (0, 0, self.tc)); t.data.materials.append(self.mat_body); outline(t, D * .03); self._p(t, self.body); self.torso = t
        dts = sp["details"]; f = -self.tw / 2 * .93; tc = self.tc; tw = self.tw
        def add(o, par=None): self._p(o, self.body); return o
        if "stripes" in dts: t.data.materials[0] = mat_toon(n + "_bm", (1, 1, 1), stripes=((.95, .95, .97), (.12, .38, .85), 20.0 * .30 / D))
        if "collar" in dts or "collar_w" in dts:
            cc = (.97, .93, .82) if "collar" in dts else (.97, .97, .98)
            for k in (-1, 1): add(box(f"{n}_col{k}", (D * .11, D * .02, D * .16), (k * D * .09, f * 1.03, self.tt - D * .09), (math.radians(8), math.radians(k * 18), math.radians(-k * 24)), mat=_m(n + "_colm", cc)))
        for nm, col in (("tie", (.03, .03, .05)), ("tie_r", (.78, .08, .08)), ("tie_g", (.05, .05, .06))):
            if nm in dts: add(box(f"{n}_{nm}", (D * .075, D * .02, self.tl * .42), (0, f * 1.01, self.tt - self.tl * .28), mat=_m(n + "_tm", col)))
        for nm, col in (("belt", (.03, .03, .04)), ("belt_g", (.03, .03, .05)), ("belt_br", (.30, .16, .07)), ("belt_k", (.04, .03, .03)), ("belt_t", (.35, .26, .15))):
            if nm in dts:
                bz = self.tb + self.tl * .26; add(cyl(f"{n}_belt", self.tw / 2 * 1.015, D * .085, (0, 0, bz), mat=_m(n + "_belm", col)))
                add(box(f"{n}_buckle", (D * .12, D * .025, D * .085), (0, -self.tw / 2 * 1.02, bz), mat=_m(n + "_bkm", (.85, .78, .55)))); break
        if "pockets" in dts:
            for k in (-1, 1): add(box(f"{n}_pk{k}", (D * .15, D * .03, D * .12), (k * D * .21, f * 1.07, tc + self.tl * .02), mat=_m(n + "_pkm", (.78, .70, .46))))
        bt = ("buttons" in dts, "gold_buttons" in dts, "buttons_s" in dts)
        if any(bt):
            col = (.95, .78, .2) if bt[1] else ((.12, .1, .08) if not bt[2] else (.08, .07, .1))
            for j in range(3): add(sphere(f"{n}_bt{j}", D * .025, (0, f * 1.03, self.tt - self.tl * (.30 + .17 * j)), seg=10)).data.materials.append(_m(n + "_btm", col))
        if "scarf_r" in dts or "scarf_y" in dts:
            col = (.86, .12, .10) if "scarf_r" in dts else (.95, .80, .15); sc = cyl(n + "_scarf", self.tw / 2 * .9, D * .18, (0, 0, self.tt - D * .02), mat=_m(n + "_scm", col)); outline(sc, D * .02); add(sc)
            tail = box(n + "_scarft", (D * .10, D * .02, D * .45), (D * .05, f * 1.03, self.tt - D * .28), (0, 0, math.radians(8)), mat=_m(n + "_sct", col)); add(tail)
        if self.key == "div2":
            add(box(n + "_vest", (self.tw * .86, D * .02, self.tl * .5), (0, f * .995, tc + self.tl * .15), mat=_m(n + "_vm", (.78, .1, .1))))

    def _build_head_gear(self):
        sp, D, R, n = self.sp, self.D, self.R, self.n; hat = sp["hat"]; hc = sp["hat_col"]
        def hp(o, ol=.03): self._p(o, self.headp); outline(o, D * ol) if ol else None; return o
        if sp.get("hair"):                                                                            # tóc ló ra hai bên/sau đầu
            hr = sphere(n + "_hair", R * 1.07, (0, R * .22, R * .0), (1.02, 1.0, 1.04)); hr.data.materials.append(_m(n + "_hm", sp["hair"])); hp(hr, .02)
        if hat == "peaked":
            M_ = _m(n + "_hatm", hc, steps=(.22, .55)); crown = sphere(n + "_crown", R * 1.12, (0, R * .02, R * .60), (1, 1, .50)); crown.data.materials.append(M_); hp(crown, .035)
            top = cyl(n + "_top", R * 1.25, R * .09, (0, -R * .04, R * .76), mat=M_, v=48); top.scale = (1.0, 1.05, 1); hp(top, .03)
            brim = cyl(n + "_brim", R * 1.42, R * .07, (0, -R * .30, R * .50), (math.radians(-14), 0, 0), mat=M_, v=48); brim.scale = (1, 1.0, 1); hp(brim, .03)
            band = cyl(n + "_band", R * 1.12, R * .11, (0, 0, R * .54), mat=_m(n + "_bd", sp["band"])); hp(band, .015)
            badge = sphere(n + "_badge", R * .13, (0, -R * 1.12, R * .58), (1, .35, 1)); badge.data.materials.append(_m(n + "_bgm", (.95, .78, .2))); hp(badge, 0)
        elif hat in ("beanie", "beanie_pom"):
            M_ = _m(n + "_hatm", hc, steps=(.22, .55)); dome = sphere(n + "_dome", R * 1.10, (0, R * .05, R * .50), (1, 1, .86)); dome.data.materials.append(M_); hp(dome, .035)
            cuff = cyl(n + "_cuff", R * 1.11, R * .26, (0, -R * .02, R * .54), (math.radians(-5), 0, 0), mat=_m(n + "_cf", tuple(c * .8 for c in hc))); hp(cuff, .03)
            if hat == "beanie_pom": pom = sphere(n + "_pom", R * .14, (0, 0, R * 1.28), seg=16); pom.data.materials.append(_m(n + "_pmm", (.5, .35, .2))); hp(pom, .03)
        elif hat == "band":
            bnd = cyl(n + "_hb", R * 1.02, R * .34, (0, -R * .01, R * .42), mat=_m(n + "_hbm", hc)); hp(bnd, .025)
        elif hat == "tuft":
            for i, (x, z, s) in enumerate(((-.30, .98, .22), (-.10, 1.08, .26), (.14, 1.06, .24), (.34, .96, .2), (0, .95, .3))):
                c = sphere(f"{n}_tf{i}", R * s, (x * R, R * .10, (z - .06) * R), (1, 1, 1.4)); c.data.materials.append(_m(n + "_tfm", hc)); hp(c, .02)
            cap = sphere(n + "_hcap", R * 1.04, (0, R * .42, R * .28), (1.0, .9, .95)); cap.data.materials.append(_m(n + "_hcm", hc)); hp(cap, 0)
            side = sphere(n + "_hside", R * 1.02, (R * .20, R * .40, R * .02)); side.data.materials.append(_m(n + "_hsm", hc)); hp(side, 0)
        elif hat == "bald":
            for i, x in enumerate((-.25, .0, .25)):
                t = sphere(f"{n}_bh{i}", R * .10, (x * R, -R * .30, R * .96), (1.3, .4, .5)); t.data.materials.append(_m(n + "_bhm", (.55, .55, .55))); hp(t, 0)
        elif hat == "helmet":
            HM = _m(n + "_hel", hc, steps=(.20, .52), half=((-1, -.25, .1), -.02, (.52, .40, .30))); hs = sphere(n + "_helm", R * 1.55, (0, R * .22, R * .34), (1, 1, 1.16), seg=64); hs.data.materials.append(HM)
            cutter = cyl(n + "_cut", R * 1.12, R * 2.4, (0, -R * 1.2, R * .05), (math.pi / 2, 0, 0), v=48); md = hs.modifiers.new("bool", "BOOLEAN"); md.object = cutter; md.operation = "DIFFERENCE"
            bpy.context.view_layer.objects.active = hs; bpy.ops.object.modifier_apply(modifier="bool"); bpy.data.objects.remove(cutter, do_unlink=True); smooth_all(hs); hp(hs, .028)
            rim = _torus(n + "_rim", R * 1.14, R * .10, (0, -R * 1.30, R * .05), (math.pi / 2, 0, 0)); rim.data.materials.append(_m(n + "_rimm", tuple(c * .8 for c in hc))); hp(rim, .02)
            for k in (-1, 1):
                ear = cyl(f"{n}_ear{k}", R * .28, R * .18, (k * R * 1.58, R * .15, R * .10), (0, math.pi / 2, 0), mat=_m(n + "_er", tuple(c * .75 for c in hc))); hp(ear, .02)
            kn = sphere(n + "_knob", R * .17, (0, R * .20, R * 2.12), seg=16); kn.data.materials.append(_m(n + "_kn", tuple(c * .75 for c in hc), half=((-1, -.25, .1), -.02, (.52, .40, .30)))); hp(kn, .02)
            ring = _torus(n + "_nring", R * 1.25, R * .18, (0, R * .1, -R * 1.02), (0, 0, 0)); ring.data.materials.append(_m(n + "_nrm", tuple(c * .65 for c in hc))); hp(ring, .02)
            self.sp = dict(self.sp)
        if sp.get("beard"):
            bd = sphere(n + "_beard", R * 1.02, (0, -R * .12, -R * .40), (.96, .88, .72)); bd.data.materials.append(_m(n + "_bdm", sp["beard"], steps=(.2, .5))); hp(bd, .02)

    def _build_limbs(self):
        D, n = self.D, self.n; lw = D * .05; col = (.025, .02, .022); self.limbs = {}
        for k in ("arm_l", "arm_r", "leg_l", "leg_r"):
            cu = bpy.data.curves.new(f"{n}_{k}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = lw; cu.bevel_resolution = 4; cu.use_fill_caps = True
            sp_ = cu.splines.new("BEZIER"); sp_.bezier_points.add(3)
            for b in sp_.bezier_points: b.handle_left_type = "AUTO"; b.handle_right_type = "AUTO"
            o = bpy.data.objects.new(f"{n}_{k}", cu); bpy.context.collection.objects.link(o); o.parent = self.root
            m = sbl.mat_black(f"{n}_{k}m"); m.use_backface_culling = False; o.data.materials.append(m)
            self.limbs[k] = o
        self.hand_dots = {}; self.shoes = {}
        for k in ("arm_l", "arm_r"):
            h = sphere(f"{n}_{k}_hand", D * .035, (0, 0, 0), seg=12); h.data.materials.append(self.limbs[k].data.materials[0]); h.parent = self.root; self.hand_dots[k] = h
        for k in ("leg_l", "leg_r"):
            s = sphere(f"{n}_{k}_shoe", D * .05, (0, 0, 0), (1, 1.9, .6), seg=12); s.data.materials.append(self.limbs[k].data.materials[0]); s.parent = self.root; self.shoes[k] = s

    def apply_shadows(self): pass

    # ------------------------------------------------------------------ điều khiển mỗi khung
    def set_face(self, path):
        """Đổi ảnh mặt cho khung hiện tại (ảnh RGBA 1024²). Dùng chung một datablock ảnh → chỉ đổi filepath + reload."""
        if self._skin.node_tree is None: return
        for nd in self._skin.node_tree.nodes:
            if nd.type == "TEX_IMAGE":
                if nd.image is None: nd.image = bpy.data.images.load(str(path))
                else: nd.image.filepath = str(path); nd.image.reload()
                return

    def _anchor(self, k):
        tw = self.tw; sy = self.tt - self.tl * .30
        return {"arm_l": Vector((-tw / 2 * .97, 0, sy)), "arm_r": Vector((tw / 2 * .97, 0, sy)), "leg_l": Vector((-tw * .22, 0, self.tb + tw * .18)), "leg_r": Vector((tw * .22, 0, self.tb + tw * .18))}[k]

    def pose(self, pos=(0, 0, 0), yaw=0.0, lean=0.0, bob=0.0, head_yaw=0.0, head_pitch=0.0, head_roll=0.0, arm_l=None, arm_r=None, foot_l=None, foot_r=None, squash=1.0):
        """pos = vị trí bàn chân giữa (x,y,z sàn). arm_*: vị trí bàn tay TƯƠNG ĐỐI vai, đơn vị D (x phải, y xa máy, z lên); None = buông. foot_*: bàn chân tương đối chân rest, đơn vị D (x,y,z)."""
        D = self.D; self.root.location = pos; self.root.rotation_euler = (0, 0, yaw); self.body.location = (0, 0, bob * D); self.body.rotation_euler = (lean, 0, 0)
        self.headp.rotation_euler = (head_pitch, head_roll, head_yaw)
        for k, tgt in (("arm_l", arm_l), ("arm_r", arm_r)):
            a = self._anchor(k); sg = -1 if k == "arm_l" else 1
            if tgt is None: tgt = (sg * .10, .02, -1.30)
            h = a + Vector((tgt[0] * D, tgt[1] * D, tgt[2] * D)); ln = (h - a).length; mx = self.arm
            if ln > mx * 1.0: h = a + (h - a) * (mx / ln)
            self._curve(self.limbs[k], [a, a.lerp(h, .33) + Vector((sg * D * .05, -D * .03, 0)), a.lerp(h, .70) + Vector((sg * D * .04, -D * .02, 0)), h]); self.hand_dots[k].location = h
        for k, tgt in (("leg_l", foot_l), ("leg_r", foot_r)):
            a = self._anchor(k); sg = -1 if k == "leg_l" else 1; f = tgt or (0, 0, 0); h = Vector((sg * self.tw * .25 + f[0] * D, f[1] * D, f[2] * D + D * .03))
            knee = a.lerp(h, .5) + Vector((0, -D * .05 - max(0, f[2]) * D * .25, 0)); self._curve(self.limbs[k], [a, a.lerp(knee, .6), knee.lerp(h, .6), h]); self.shoes[k].location = h + Vector((0, -D * .05, 0))
        self.hand_local = {k: Vector(self.hand_dots[k].location) for k in self.hand_dots}

    @staticmethod
    def _curve(o, pts):
        sp = o.data.splines[0]
        for b, p in zip(sp.bezier_points, pts): b.co = p

    def hide(self, v=True):
        for o in self.all_objects(): o.hide_render = v; o.hide_viewport = v

    def all_objects(self):
        out = [self.root, self.body, self.headp] + [o for o in bpy.data.objects if o.parent in (self.root, self.body, self.headp)]
        return out


def _torus(name, major, minor, loc, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=40, minor_segments=14, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name; sbl.smooth(o); return o


def smooth_all(o):
    for p in o.data.polygons: p.use_smooth = True
