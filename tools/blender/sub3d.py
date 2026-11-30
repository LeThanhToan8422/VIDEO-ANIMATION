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
GLOSS = ((-.50, -.62, .60), .62, .97, .36)                                          # bóng mềm trên đầu và thân (gốc nhìn như nhựa bóng)
SHINE = ((-.55, -.62, .70), .965, .40)                                      # vệt bóng trên mũ/nón
SPLIT = ((-1, -.20, .10), -.02, (.55, .50, .52))                                # mũ len: chia dọc trái sáng / phải tối
HALF = ((-.85, -.45, .30), .22, (.46, .49, .64))   # sáng từ trái, nửa phải tối lạnh (như mũ thợ lặn gốc)
def _rich(c, s=1.0, v=.92):
    import colorsys; h, sa, va = colorsys.rgb_to_hsv(*[max(0, min(1, x)) for x in c]); return colorsys.hsv_to_rgb(h, min(1, sa * s), min(1, va * v))
def _sat(c, f):
    import colorsys; h, sa, va = colorsys.rgb_to_hsv(*c); return colorsys.hsv_to_rgb(h, min(1, sa * f), va)
def mat_toon(name, color, **k):
    if not name.endswith("_skin"): color = _rich(color)                                   # màu đậm và sâu hơn (gốc bão hoà hơn); da có ảnh mặt giữ nguyên
    k.setdefault("rim", RIM); k.setdefault("half", HALF); return _sbl.mat_toon(name, color, **k)
from sbl import mat_pbr, sphere, pill, box, cyl, curve_line
OLK = 2.2
FLAT = .55                                                                       # hệ số nén đáy bụng (1 = bán cầu tròn)
BELLY = (1.08, .96)                                                              # hệ số bề rộng ở đáy bụng → ở vai
PR = dict(tw=.88, tl=1.3, leg=1.7, arm=1.3)   # tỉ lệ theo D (đo từ cảnh thuyền trưởng gốc: chân ~1.5-1.7 D, thân rộng ~ đầu)
def outline(o, t): return sbl.outline(o, t * OLK)

ROOT_OUT = Path("D:/Projects/VIDEOS-2D-ANIMATION/output/rig2/sub3d")
CREAM = (.99, .95, .86)
# kiểu từng nhân vật (màu theo ảnh gốc, tuyến tính hoá nhẹ bằng toon)
SPEC = {
    "capt": dict(body=(.93, .84, .56), skin=CREAM, hair=(.20, .11, .07), hat="peaked", hat_col=(.05, .07, .16), band=(.95, .78, .2), details=("collar", "tie", "belt", "pockets", "buttons")),
    "cg":   dict(body=(.10, .17, .45), skin=CREAM, hair=(.07, .05, .05), hat="peaked", hat_col=(.93, .92, .88), band=(.05, .05, .08), details=("collar_w", "belt_g", "gold_buttons", "lapel")),
    "mar1": dict(body=(.50, .72, .93), skin=CREAM, hair=None, hat="band", hat_col=(.78, .08, .08), details=("collar", "tie_r", "belt")),
    "mar2": dict(sat=.80, body=(.12, .24, .62), skin=CREAM, hair=None, hat="beanie", hat_col=(.05, .05, .07), details=("collar_w", "tie", "buttons_s", "belt")),
    "mar3": dict(body=(.93, .93, .95), skin=CREAM, hair=(.95, .32, .08), hat="tuft", hat_col=(.95, .32, .08), details=("stripes", "scarf_r")),
    "rb":   dict(body=(.58, .60, .66), skin=CREAM, hair=(.28, .16, .10), hat="beanie_pom", hat_col=(.78, .06, .06), details=("scarf_y", "buttons_s", "belt_t", "lapel", "pockets")),
    "off":  dict(wf=.80, sat=.74, body=(.08, .42, .18), skin=CREAM, hair=None, hat="bald", hat_col=None, details=("collar_w", "tie_g", "buttons_s", "lapel")),
    "div1": dict(sat=1.06, body=(.60, .70, .52), skin=CREAM, hair=None, hat="helmet", hat_col=(.82, .60, .12), details=("belt_br", "collar", "buttons")),
    "div2": dict(sat=.68, body=(.58, .33, .20), skin=CREAM, hair=None, hat="helmet", hat_col=(.50, .26, .10), details=("belt_k", "tie_r", "buttons")),
}


def _m(name, col, **k): return mat_toon(name, col, **k)


class Actor:
    def __init__(self, key, D=.30, uid=None, face_tex=None):
        self.key, self.D = key, D; sp = SPEC[key]; self.sp = sp; n = uid or key; self.n = n; R = D / 2; self.R = R
        self.tw, self.tl, self.leg, self.arm = D * PR["tw"] * sp.get("wf", 1.0), D * PR["tl"], D * PR["leg"], D * PR["arm"]
        self.root = bpy.data.objects.new(n + "_root", None); bpy.context.collection.objects.link(self.root)
        self.body = bpy.data.objects.new(n + "_body", None); bpy.context.collection.objects.link(self.body); self.body.parent = self.root
        self.headp = bpy.data.objects.new(n + "_headp", None); bpy.context.collection.objects.link(self.headp); self.headp.parent = self.body
        self.tb = self.leg; self.tc = self.tb + self.tl / 2; self.tt = self.tb + self.tl            # đáy/giữa/đỉnh thân (z so với sàn)
        self.hz = self.tt + D * .30                                                                 # tâm đầu
        self.headp.location = (0, 0, self.hz)
        self.face_img = None; self.parts = []
        self._skin = mat_toon(n + "_skin", sp["skin"], tex=face_tex or "", uvscale=.390625 / R, shadow=(sp["skin"][0] * .84, sp["skin"][1] * .72, sp["skin"][2] * .62), mid=(sp["skin"][0] * .96, sp["skin"][1] * .90, sp["skin"][2] * .80), half=None, smooth=True, gloss=GLOSS, ramp_pos=(.14, .46))   # da ấm, vùng sáng rộng if face_tex else mat_toon(n + "_skin", sp["skin"], half=None, smooth=True, gloss=GLOSS)
        self.head = sphere(n + "_head", R, (0, 0, 0)); self.head.data.materials.append(self._skin); outline(self.head, D * .03); self.head.parent = self.headp
        self._build_torso(); self._build_head_gear(); self._build_limbs()
        self.apply_shadows()

    # ------------------------------------------------------------------ cấu tạo
    def _p(self, o, parent): o.parent = parent; self.parts.append(o); return o

    def _build_torso(self):
        sp, D, n = self.sp, self.D, self.n
        btex = ROOT_OUT / "bodies" / f"{self.key}.png"; k = 1 / (self.tl * 1.2)                              # hoạ tiết áo vẽ phẳng (bodies.py), khớp uvscale
        if "stripes" in sp["details"]: self.mat_body = mat_toon(n + "_bm", (1, 1, 1), stripes=((.95, .95, .97), (.12, .38, .85), 20.0 * .30 / D), tex=str(btex) if btex.exists() else None, uvscale=k, tex_shade=True, half=None, smooth=True, gloss=GLOSS)
        elif btex.exists(): self.mat_body = mat_toon(n + "_bm", _sat(sp["body"], sp.get("sat", 1.0)), steps=(.18, .50), tex=str(btex), uvscale=k, tex_shade=True, half=None, smooth=True, gloss=GLOSS, rim=False)
        else: self.mat_body = mat_toon(n + "_bm", sp["body"], steps=(.18, .50))
        t = pill(n + "_torso", self.tw / 2, self.tl, (0, 0, self.tc))
        for v in t.data.vertices:                                                                       # BỤNG PHÌNH: vai hẹp hơn, bụng to hơn (dáng quả lê/trứng như gốc), dựa theo độ cao trong thân
            zn = max(0.0, min(1.0, (v.co.z + self.tl / 2) / self.tl)); f = BELLY[0] + (BELLY[1] - BELLY[0]) * (zn ** 1.3); v.co.x *= f; v.co.y *= f
            rb_ = self.tw / 2; zb = -self.tl / 2                                                         # ĐÁY BỤNG DẸT: nén nửa cầu dưới theo chiều dọc (gốc đáy phẳng, góc bo tròn, không tròn như bán cầu)
            if v.co.z < zb + rb_: v.co.z = zb + (v.co.z - zb) * FLAT
        t.data.materials.append(self.mat_body); outline(t, D * .03); self._p(t, self.body); self.torso = t
        dts = sp["details"]; f = -self.tw / 2 * .93; tc = self.tc; tw = self.tw
        def add(o, par=None): self._p(o, self.body); return o

    def _build_head_gear(self):
        sp, D, R, n = self.sp, self.D, self.R, self.n; hat = sp["hat"]; hc = sp["hat_col"]
        def hp(o, ol=.03): self._p(o, self.headp); outline(o, D * ol) if ol else None; return o
        if sp.get("hair"):                                                                            # tóc ló ra hai bên/sau đầu
            hr = sphere(n + "_hair", R * 1.04, (R * .12, R * .28, R * .0), (1.0, 1.0, 1.02)); hr.data.materials.append(_m(n + "_hm", sp["hair"], rim=False)); hp(hr, .02)
        if hat == "peaked":
            M_ = _m(n + "_hatm", hc, steps=(.22, .55), shine=SHINE, rim=False); crown = sphere(n + "_crown", R * 1.12, (0, R * .02, R * .60), (1, 1, .50)); crown.data.materials.append(M_); hp(crown, .035)
            top = cyl(n + "_top", R * 1.25, R * .09, (0, -R * .04, R * .76), mat=M_, v=48); top.scale = (1.0, 1.05, 1); hp(top, .03)
            brim = cyl(n + "_brim", R * 1.42, R * .07, (0, -R * .30, R * .50), (math.radians(-14), 0, 0), mat=M_, v=48); brim.scale = (1, 1.0, 1); hp(brim, .03)
            band = cyl(n + "_band", R * 1.12, R * .11, (0, 0, R * .54), mat=_m(n + "_bd", sp["band"])); hp(band, .015)
            GOLD = (.95, .78, .2); bg = cyl(n + "_badge", R * .19, R * .05, (0, -R * 1.15, R * .56), (math.pi / 2, 0, 0), mat=_m(n + "_bgm", GOLD, rim=False), v=24); hp(bg, .012)           # huy hiệu: đĩa vàng + vòng + hai cánh
            bgr = _torus(n + "_badger", R * .13, R * .025, (0, -R * 1.185, R * .56), (math.pi / 2, 0, 0)); bgr.data.materials.append(_m(n + "_bgrm", tuple(c * .6 for c in GOLD), rim=False)); hp(bgr, 0)
            for k in (-1, 1):
                wg = box(f"{n}_wing{k}", (R * .18, R * .03, R * .05), (k * R * .27, -R * 1.12, R * .60), (0, 0, k * .0), mat=_m(f"{n}_wgm{k}", GOLD, rim=False)); wg.rotation_euler = (0, k * .35, 0); hp(wg, .01)
        elif hat in ("beanie", "beanie_pom"):
            M_ = _m(n + "_hatm", hc, steps=(.22, .55), shine=SHINE, half=SPLIT); dome = sphere(n + "_dome", R * 1.10, (0, R * .05, R * .50), (1, 1, .86)); dome.data.materials.append(M_); hp(dome, .035)
            cuff = cyl(n + "_cuff", R * 1.11, R * .26, (0, -R * .02, R * .54), (math.radians(-5), 0, 0), mat=_m(n + "_cf", tuple(c * .8 for c in hc), half=SPLIT)); hp(cuff, .03)
            if hat == "beanie_pom": pom = sphere(n + "_pom", R * .21, (0, R * .05, R * 1.52), seg=16); pom.data.materials.append(_m(n + "_pmm", (.75, .62, .42), half=SPLIT, shine=SHINE)); hp(pom, .03)
        elif hat == "band":
            bnd = cyl(n + "_hb", R * 1.02, R * .34, (0, -R * .01, R * .42), mat=_m(n + "_hbm", hc)); hp(bnd, .025)
        elif hat == "tuft":                                                                              # tóc cam: khối sau đầu + vài lọn nhọn trên đỉnh (phần che trán vẽ trong ảnh mặt, đường chân tóc răng cưa)
            back = sphere(n + "_hback", R * 1.10, (R * .17, R * .24, R * .08), (1.0, 1.0, 1.04)); back.data.materials.append(_m(n + "_hbm", hc, rim=False)); hp(back, .02)
            for i, (x, z, tilt, ln) in enumerate(((.15, .98, .25, .50), (.45, .90, .75, .46), (.72, .70, 1.15, .40), (-.20, 1.00, -.15, .36))):
                bpy.ops.mesh.primitive_cone_add(radius1=R * .17, radius2=0, depth=R * ln, vertices=10, location=(x * R, R * .15, z * R + R * ln * .35), rotation=(0, tilt, 0)); sp_ = bpy.context.active_object; sp_.name = f"{n}_spk{i}"; sbl.smooth(sp_)
                sp_.data.materials.append(_m(f"{n}_spkm{i}", hc, rim=False)); hp(sp_, .02)
        elif hat == "bald": pass                                                                         # đầu hói: chỉ vẽ lọn xoăn nhỏ trong ảnh mặt
        elif hat == "helmet":
            HM = _m(n + "_hel", hc, steps=(.20, .52), shine=SHINE, half=((-1, -.25, .1), -.02, (.52, .40, .30))); hs = sphere(n + "_helm", R * 1.55, (0, R * .22, R * .34), (1, 1, 1.16), seg=64); hs.data.materials.append(HM)
            cutter = cyl(n + "_cut", R * 1.12, R * 2.4, (0, -R * 1.2, R * .05), (math.pi / 2, 0, 0), v=48); md = hs.modifiers.new("bool", "BOOLEAN"); md.object = cutter; md.operation = "DIFFERENCE"
            bpy.context.view_layer.objects.active = hs; bpy.ops.object.modifier_apply(modifier="bool"); bpy.data.objects.remove(cutter, do_unlink=True); smooth_all(hs); hp(hs, .028)
            rim = _torus(n + "_rim", R * 1.14, R * .10, (0, -R * 1.30, R * .05), (math.pi / 2, 0, 0)); rim.data.materials.append(_m(n + "_rimm", tuple(c * .8 for c in hc))); hp(rim, .02)
            HC = tuple(c * .75 for c in hc)                                                              # bên trái: tấm kim loại vuông có khía; bên phải: vòng nối đồng + đĩa
            pl = box(n + "_plate", (R * .46, R * .22, R * .34), (-R * 1.58, R * .02, R * .30), (0, 0, .12), mat=_m(n + "_plm", (.42, .42, .45), rim=False)); hp(pl, .02)
            nt_ = box(n + "_platenotch", (R * .16, R * .24, R * .12), (-R * 1.64, R * .02, R * .38), (0, 0, .12), mat=_m(n + "_pnm", (.10, .10, .12), rim=False)); hp(nt_, 0)
            dk = cyl(n + "_ear", R * .30, R * .16, (R * 1.58, R * .15, R * .10), (0, math.pi / 2, 0), mat=_m(n + "_er", HC)); hp(dk, .02)
            rg = _torus(n + "_earring", R * .27, R * .06, (R * 1.68, R * .15, R * .10), (0, math.pi / 2, 0)); rg.data.materials.append(_m(n + "_erg", tuple(c * .55 for c in hc))); hp(rg, .015)
            kn = cyl(n + "_knob", R * .17, R * .34, (0, R * .20, R * 2.22), mat=_m(n + "_kn", tuple(c * .70 for c in hc), half=((-1, -.25, .1), -.02, (.52, .40, .30))), v=6); hp(kn, .02)
            cb = cyl(n + "_cable", R * .035, R * 3.2, (0, R * .20, R * 3.9), mat=mat_pbr(n + "_cbm", (.02, .03, .03), .8, .1), v=8); hp(cb, 0)
            ring = _torus(n + "_nring", R * 1.34, R * .30, (0, R * .1, -R * 1.00), (0, 0, 0)); ring.data.materials.append(_m(n + "_nrm", tuple(c * .50 for c in hc))); hp(ring, .02)
            self.sp = dict(self.sp)
        for k, (sx, sc, col, zc) in enumerate(sp.get("locks", ())):                                     # tóc mai/tóc hai bên mặt
            lk = sphere(f"{n}_lock{k}", R * .5, (sx * R * .90, R * .10, R * zc), sc, seg=24); lk.data.materials.append(_m(f"{n}_lkm{k}", col, rim=False)); hp(lk, .02)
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
        return {"arm_l": Vector((-tw / 2 * .97, 0, sy)), "arm_r": Vector((tw / 2 * .97, 0, sy)), "leg_l": Vector((-tw * .30, 0, self.tb + tw * .05)), "leg_r": Vector((tw * .30, 0, self.tb + tw * .05))}[k]

    def pose(self, pos=(0, 0, 0), yaw=0.0, lean=0.0, bob=0.0, head_yaw=0.0, head_pitch=0.0, head_roll=0.0, arm_l=None, arm_r=None, foot_l=None, foot_r=None, squash=1.0):
        """pos = vị trí bàn chân giữa (x,y,z sàn). arm_*: vị trí bàn tay TƯƠNG ĐỐI vai, đơn vị D (x phải, y xa máy, z lên); None = buông. foot_*: bàn chân tương đối chân rest, đơn vị D (x,y,z)."""
        D = self.D; self.root.location = pos; self.root.rotation_euler = (0, 0, yaw); self.body.location = (0, 0, bob * D); self.body.rotation_euler = (lean, 0, 0)
        self.headp.rotation_euler = (head_pitch, head_roll, head_yaw)
        for k, tgt in (("arm_l", arm_l), ("arm_r", arm_r)):
            a = self._anchor(k); sg = -1 if k == "arm_l" else 1
            if tgt is None: tgt = (sg * .36, .0, -1.12)                                  # tay buông: khuỷu cong ra ngoài, bàn tay gần hông (như gốc)
            h = a + Vector((tgt[0] * D, tgt[1] * D, tgt[2] * D)); ln = (h - a).length; mx = self.arm
            if ln > mx * 1.0: h = a + (h - a) * (mx / ln)
            ln = (h - a).length; ch = (h - a).normalized(); out = Vector((sg, 0, 0)); out = out - ch * out.dot(ch); out = out.normalized() if out.length > 1e-4 else Vector((sg, 0, 0))
            bow = max(.07 * D, (mx - ln) / mx * 1.6 * D)                                                     # càng co càng cong: khuỷu nhô ra ngoài
            self._curve(self.limbs[k], [a, a + ch * ln * .33 + out * bow * .85 + Vector((0, -D * .02, 0)), a + ch * ln * .72 + out * bow * .85 + Vector((0, -D * .02, 0)), h]); self.hand_dots[k].location = h
        for k, tgt in (("leg_l", foot_l), ("leg_r", foot_r)):
            a = self._anchor(k); sg = -1 if k == "leg_l" else 1; f = tgt or (0, 0, 0); h = Vector((sg * self.tw * .31 + f[0] * D, f[1] * D, f[2] * D + D * .03))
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
