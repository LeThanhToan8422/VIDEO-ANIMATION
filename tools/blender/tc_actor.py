"""TÀI CHÍNH: diễn viên có tay/chân/đầu chuyển động (không xương: tay chân là đường cong có dây, tính khuỷu/gối bằng IK 2 đoạn mỗi khung qua frame_change_post).
Dùng: a = Actor("minh", (x, y)); a.arm("r", t0, t1, "wave"); a.emo(t, "joy"); a.head(t0, t1, "nod"); a.walk(t0, t1, dx, dy) (đi: root chạy từ vị trí → vị trí + nhịp chân/tay/nhấp nhô);
a.attach(prop, "r", t0, t1, (dx,dy,dz)) (vật nằm trong tay). Thời gian tính bằng giây từ đầu shot; gọi Actor.install(fps) một lần sau khi dựng xong cảnh."""
import math
import bpy
from mathutils import Vector, Matrix
import sbl, tc_chars as T

FPS = 24
ACTORS = []
# (ra ngoài, ra trước (về phía máy), lên) theo đơn vị D, tính từ vai. s = +1 nếu vai ở phía +X
POSES = {
    "rest": (.30, 0, -.95), "hip": (.64, -.05, -.52), "wave": (.55, .25, .32), "present": (.55, .60, -.20), "shrug": (.68, .15, -.34),
    "point_up": (.14, .30, .90), "hold": (.12, .58, -.38), "cheer": (.40, .10, .98), "count": (.26, .55, -.08), "reach": (.10, .95, -.28),
    "cross": (-.40, .45, -.46), "clap": (.02, .55, -.10), "point_fwd": (.12, .95, -.05), "point_side": (.95, .25, -.10), "hands_up": (.55, .30, .55),
    "down_hold": (.20, .45, -.62), "wring": (.05, .50, -.35), "tilt_hold": (.10, .55, -.05),
}


def sstep(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp3(a, b, w): return Vector(a) * (1 - w) + Vector(b) * w


def ik2(S, H, l1, l2, hint):
    v = H - S; d = v.length; d = max(min(d, l1 + l2 - 1e-4), abs(l1 - l2) + 1e-4)
    dirv = v.normalized(); a = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = math.sqrt(max(l1 * l1 - a * a, 0))
    hp = Vector(hint) - dirv * Vector(hint).dot(dirv)
    perp = hp.normalized() if hp.length > 1e-5 else Vector((0, 0, 1))
    return S + dirv * a + perp * h, S + dirv * d


def set_limb(cu_obj, pts):
    sp = cu_obj.data.splines[0]; bp = sp.bezier_points
    for i, p in enumerate(pts):
        bp[i].co = p; bp[i].handle_left_type = bp[i].handle_right_type = "FREE"
        prev = pts[i - 1] if i > 0 else p; nxt = pts[i + 1] if i < len(pts) - 1 else p
        tan = (nxt - prev) / 6.0 if (i > 0 and i < len(pts) - 1) else Vector((0, 0, 0))
        if i == 0: bp[i].handle_left = p; bp[i].handle_right = p + (pts[1] - p) / 3
        elif i == len(pts) - 1: bp[i].handle_left = p + (pts[i - 1] - p) / 3; bp[i].handle_right = p
        else: bp[i].handle_left = p - tan; bp[i].handle_right = p + tan


class Actor:
    ALL = ("smile", "joy", "wonder", "think", "worry", "sad", "angry", "shock", "laugh")

    def __init__(self, who, pos=(0, 0), emos=("smile",), D=.62):
        s = T.CAST[who]; self.who = who
        c = self.c = sbl.Character(who, (0, 0, 0), D=D, body_color=s["body"], skin=s["skin"], torso_w=.66, torso_len=1.15, leg_heads=1.2, arm_heads=1.05)
        self.D = D; R = c.R; tw = c.tw
        c.anch = {}; self.groups = {}
        for e in self.ALL:   # luôn dựng đủ mọi biểu cảm (từng có lỗi mất mặt khi gọi biểu cảm không khai báo)
            n0 = len(c.parts); T.face(c, e); self.groups[e] = c.parts[n0:]
        n0 = len(c.parts); T.hair_and_hat(c, s["kind"], s["hair"]); extra = c.parts[n0:]
        self.root = bpy.data.objects.new(who + "_root", None); bpy.context.collection.objects.link(self.root); self.root.location = (pos[0], pos[1], 0)
        self.body = bpy.data.objects.new(who + "_body", None); bpy.context.collection.objects.link(self.body); self.body.parent = self.root
        hc = c.head_c; self.hc = Vector(hc)
        self.pivot = bpy.data.objects.new(who + "_pivot", None); bpy.context.collection.objects.link(self.pivot); self.pivot.parent = self.body; self.pivot.location = hc
        body_keys = ("_torso", "_hood", "_tag")
        headp = [p for p in c.parts if not any(k in p.name for k in body_keys)] + []
        for o in c.parts:
            if o in headp: o.parent = self.pivot; o.matrix_parent_inverse = Matrix.Translation(-hc)
            else: o.parent = self.body
        self.sy = c.torso_center.z + c.tl * .28
        self.sh = {1: Vector((tw / 2 * .98, 0, self.sy)), -1: Vector((-tw / 2 * .98, 0, self.sy))}
        self.hip0 = {1: Vector((tw * .22, 0, c.torso_bottom + tw * .22)), -1: Vector((-tw * .22, 0, c.torso_bottom + tw * .22))}
        self.l1 = self.l2 = D * .53; self.ll1 = self.ll2 = (c.torso_bottom + tw * .22 - D * .10) / 2
        lw = D * .05; skin = s["skin"]
        self.arm = {}; self.fist = {}; self.leg = {}; self.shoe = {}
        for sd in (1, -1):
            o = sbl.curve_line(f"{who}_arm{sd}", [Vector((0, 0, 0))] * 3, lw, (.03, .025, .03)); o.parent = self.root; self.arm[sd] = o
            f = sbl.sphere(f"{who}_fist{sd}", D * .11, (0, 0, 0)); f.data.materials.append(sbl.mat_toon(who + "_fistm", skin)); sbl.outline(f, D * .02); f.parent = self.root; self.fist[sd] = f
            o2 = sbl.curve_line(f"{who}_leg{sd}", [Vector((0, 0, 0))] * 3, lw, (.03, .025, .03)); o2.parent = self.root; self.leg[sd] = o2
            sh = sbl.sphere(f"{who}_shoe{sd}", D * .21, (0, 0, 0), (1.0, 1.55, .72)); sh.data.materials.append(sbl.mat_toon(who + "_shoem", (.12, .10, .12))); sbl.outline(sh, D * .02); sh.parent = self.root; self.shoe[sd] = sh
        # bóng tiếp xúc mềm dưới chân (đi theo nhân vật)
        sm = bpy.data.materials.new(who + "_shadm"); sm.use_nodes = True; nt = sm.node_tree; nt.nodes.clear(); N = nt.nodes
        o_ = N.new("ShaderNodeOutputMaterial"); em_ = N.new("ShaderNodeEmission"); tr_ = N.new("ShaderNodeBsdfTransparent"); mx_ = N.new("ShaderNodeMixShader"); gr_ = N.new("ShaderNodeTexGradient"); tc_ = N.new("ShaderNodeTexCoord")
        em_.inputs["Color"].default_value = (.02, .015, .03, 1); gr_.gradient_type = "SPHERICAL"; cr_ = N.new("ShaderNodeValToRGB"); cr_.color_ramp.elements[0].position = .0; cr_.color_ramp.elements[0].color = (.0, .0, .0, 1); cr_.color_ramp.elements[1].position = .95; cr_.color_ramp.elements[1].color = (.62, .62, .62, 1)
        nt.links.new(tc_.outputs["Object"], gr_.inputs["Vector"]); nt.links.new(gr_.outputs["Fac"], cr_.inputs["Fac"]); nt.links.new(cr_.outputs["Color"], mx_.inputs["Fac"]); nt.links.new(em_.outputs["Emission"], mx_.inputs[2]); nt.links.new(tr_.outputs["BSDF"], mx_.inputs[1]); nt.links.new(mx_.outputs["Shader"], o_.inputs["Surface"])
        try: sm.surface_render_method = "BLENDED"
        except Exception: pass
        sdw = bpy.data.objects.new(who + "_shadow", bpy.data.meshes.new(who + "_shadmesh")); bpy.context.collection.objects.link(sdw)
        import bmesh; bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, cap_tris=False, segments=40, radius=1.0); bm.to_mesh(sdw.data); bm.free()
        sdw.data.materials.append(sm); sdw.parent = self.root; sdw.location = (0, D * .02, .052); sdw.scale = (D * 1.15, D * .70, 1); sdw.visible_shadow = False
        sdw.data.polygons.foreach_set("use_smooth", [True] * len(sdw.data.polygons))
        # lịch diễn
        self.arms = {1: [], -1: []}; self.emos = [(0.0, emos[0] if emos[0] in self.ALL else "smile")]; self.auto_emos = []; self.leans = []; self.yaws = []; self.explicit_emo = []; self.name = who; self.heads = []; self.walks = []; self.attaches = []; self.blinks = []; self.looks = []; self.talks = []
        self.last_root = Vector(self.root.location); self.phase = 0.0
        ACTORS.append(self)

    # ---- API lịch
    def arm_do(self, side, t0, t1, pose, amp=1.0):   # side: "l","r","b" ; "r" = vai phía +X (bên phải màn hình)
        for sd in ((1,) if side == "r" else (-1,) if side == "l" else (1, -1)): self.arms[sd].append((t0, t1, pose))
    def emo(self, t, e): assert e in self.ALL, e; self.emos.append((t, e)); self.emos.sort(); self.explicit_emo.append(t)
    def head(self, t0, t1, kind, amp=1.0): self.heads.append((t0, t1, kind, amp))
    def look(self, t, dx, dz): self.looks.append((t, dx, dz)); self.looks.sort()
    def turn(self, t, angle, dur=.45): self.yaws.append((t, angle, dur)); self.yaws.sort()
    def lean(self, t, angle): self.leans.append((t, angle)); self.leans.sort()
    def walk(self, t0, t1, a, b, face=True, back=True):
        """face: quay người theo hướng đi (đi ngang = nhìn nghiêng ~ 3/4); back: xong thì quay lại nhìn máy."""
        self.walks.append((t0, t1)); r = self.root
        if face:
            dx, dy = b[0] - a[0], b[1] - a[1]
            if math.hypot(dx, dy) > .05:
                self.turn(t0 - .35, math.atan2(dx, -dy) * .88, .35)
                if back: self.turn(t1 + .05, 0.0, .5)
        r.location = (a[0], a[1], 0); r.keyframe_insert("location", frame=int(round(t0 * FPS)) + 1); r.location = (b[0], b[1], 0); r.keyframe_insert("location", frame=int(round(t1 * FPS)) + 1)
    def move(self, t0, t1, a, b): self.walk(t0, t1, a, b, face=False); self.walks.pop()
    def blink_at(self, ts): self.blinks += ts
    def attach(self, prop, side, t0, t1, off=(0, 0, 0)): self.attaches.append((prop, 1 if side == "r" else -1, t0, t1, Vector(off)))

    # ---- mỗi khung
    def update(self, t):
        D, R = self.D, self.c.R; rl = Vector(self.root.location); v = rl - self.last_root; self.last_root = rl
        yaw = 0.0
        for ty, ang, du in self.yaws:
            if ty <= t:
                yaw_from = yaw; yaw = yaw_from + (ang - yaw_from) * sstep((t - ty) / max(du, 1e-3))
        lean = 0.0
        for ty, ang in self.leans:
            if ty <= t: lean = lean + (ang - lean) * sstep((t - ty) / .5)
        Rz = Matrix.Rotation(yaw + lean, 3, "Z"); self.Rz = Rz
        self.root.rotation_euler = (0, 0, yaw + lean + math.sin(t * .8 + sum(map(ord, self.who)) % 7) * .025)
        v = Rz.inverted() @ v
        walking = any(a <= t <= b for a, b in self.walks); self.cur_walking = walking
        if walking:
            self.phase += math.hypot(v.x, v.y) / (D * .55) * math.pi
        else:
            self.phase = round(self.phase / math.pi) * math.pi * .0 + self.phase * .0
        ph = self.phase; bob = abs(math.sin(ph)) * D * .07 if walking else math.sin(t * 2.1) * D * .008
        self.body.location = (0, 0, bob)
        # biểu cảm
        cur = [e for tt, e in self.emos if tt <= t][-1]
        for e, g in self.groups.items():
            for o in g: o.hide_render = (e != cur); o.hide_viewport = (e != cur)
        # chớp mắt
        bl = 1.0
        for tb in self.blinks + [3.1 + 4.3 * k for k in range(60)]:
            if tb <= t <= tb + .14: bl = .12 if abs(t - tb - .07) < .035 else .45
        for g in self.groups.values():
            for o in g:
                if "_eye" in o.name:
                    if "_sz" not in o: o["_sz"] = o.scale.z
                    o.scale = (o.scale.x, o.scale.y, o["_sz"] * bl)
        # hướng nhìn
        lk = [(dx, dz) for tt, dx, dz in self.looks if tt <= t]
        if lk:
            dx, dz = lk[-1]
            for g in self.groups.values():
                for o in g:
                    if "_pup" in o.name:
                        base = o.get("_b0")
                        if base is None: o["_b0"] = tuple(o.location); base = o["_b0"]
                        o.location = (base[0] + dx * R * .06, base[1], base[2] + dz * R * .05)
        # đầu
        pitch = roll = yaw = 0.0
        pitch += math.sin(t * 1.3) * .015; roll += math.sin(t * .9) * .02
        for t0, t1, k, amp in self.heads:
            if t0 <= t <= t1:
                u = (t - t0) / max(t1 - t0, 1e-3); env = math.sin(u * math.pi)
                if k == "nod": pitch += math.sin(u * math.pi * 2 * 2) * .22 * amp * env
                elif k == "shake": yaw += math.sin(u * math.pi * 2 * 2.5) * .35 * amp * env
                elif k == "tilt": roll += .28 * amp * env
                elif k == "up": pitch += -.2 * amp * env
                elif k == "down": pitch += .25 * amp * env
                elif k == "turn_l": yaw += .45 * amp * env
                elif k == "turn_r": yaw += -.45 * amp * env
        self.pivot.rotation_euler = (pitch, roll, yaw)
        # tay
        chin = Vector((0, 0, 0))
        for sd in (1, -1):
            S = self.sh[sd] + Vector((0, 0, bob)); gl = None
            sway = Vector((math.sin(t * 1.7 + sd) * .015 * D, 0, math.sin(t * 2.1 + sd * 2) * .02 * D))
            if walking: sway += Vector((0, math.sin(ph + (0 if sd > 0 else math.pi)) * .30 * D, 0))
            rest = S + Vector((sd * POSES["rest"][0] * D, -POSES["rest"][1] * D, POSES["rest"][2] * D)) + sway
            tgt, w, hint_up = rest, 0.0, 0
            for t0, t1, pose in self.arms[sd]:
                ww = min(sstep((t - t0) / .28), 1 - sstep((t - (t1 - .28)) / .28)) if t1 - t0 > .5 else sstep(1 - abs((t - (t0 + t1) / 2) / ((t1 - t0) / 2 + 1e-3)))
                if ww > 0 and ww >= w:
                    w = ww; tgt = self.pose_pos(pose, sd, S, t, t0, D, R)
            H = lerp3(rest, tgt, w) if w > 0 else rest
            hint = Vector((sd * .6, .5, -.55))
            E, Hh = ik2(S, H, self.l1, self.l2, hint); pts = [S, E, Hh]
            set_limb(self.arm[sd], pts); self.fist[sd].location = Hh; self.last_hand = getattr(self, "last_hand", {}); self.last_hand[sd] = Hh
        # chân
        for sd in (1, -1):
            hip = self.hip0[sd] + Vector((0, 0, bob)); fl = .0; fw = .0
            fx = sd * self.c.tw * .30; foot = Vector((fx, -D * .06, self.c.floor_z + D * .10))
            if walking:
                pp = ph + (0 if sd > 0 else math.pi); sv = Vector((v.x, v.y, 0)); dirv = sv.normalized() if sv.length > 1e-5 else Vector((0, -1, 0))
                foot = foot + dirv * math.cos(pp) * D * .32 * 0.0 + Vector((dirv.x, dirv.y, 0)) * math.cos(pp) * D * .30; foot.z += max(0, math.sin(pp)) * D * .26
            K, A = ik2(hip, foot, self.ll1, self.ll2, Vector((0, -1, 0)))
            set_limb(self.leg[sd], [hip, K, A]); self.shoe[sd].location = A + Vector((0, -D * .10, 0))
        # vật cầm
        for prop, sd, t0, t1, off in self.attaches:
            if t0 <= t <= t1: prop.location = Vector(self.root.location) + self.Rz @ (self.last_hand[sd] + off); prop.rotation_euler = (0, 0, yaw + lean)

    def pose_pos(self, pose, sd, S, t, t0, D, R):
        if pose == "think": return Vector((sd * -.02 * D, -R * .88, self.hc.z - R * .98 + (S.z - self.sy) ))
        if pose == "face_palm": return Vector((sd * .0, -R * .95, self.hc.z - R * .1 + (S.z - self.sy)))
        o, f, u = POSES[pose]; p = S + Vector((sd * o * D, -f * D, u * D))
        if pose == "wave": p.x += math.sin((t - t0) * 9) * .18 * D
        if pose in ("count", "wring"): p.x += math.sin((t - t0) * 6) * .08 * D; p.z += math.sin((t - t0) * 12) * .05 * D
        if pose == "clap": p.x += sd * (math.sin((t - t0) * 14) * .5 + .5) * -.0 + sd * (.18 * D * (1 if math.sin((t - t0) * 14) > 0 else 0))
        return p


NEG = ("nợ xấu", "rủi ro", "thua lỗ", "phá sản", "tổn thất", "không đủ", "chậm", "giảm", "sụt", "bào mòn", "biến động", "khó", "mất", "nợ", "nhược", "đáng lo", "nguy")
POS = ("lợi nhuận", "kiếm", "tăng", "yên tâm", "an toàn", "thu nhập", "lãi", "sinh lời", "thành công", "tạo ra", "ổn định", "tốt", "hiểu")
STRONG = ("phá sản", "thua lỗ", "nợ xấu", "mất")
LINES = []   # [(t0, t1, text)] của shot hiện tại (giây trong shot); tc_core / tc_p1 điền trước khi gọi install
BEAT = {"neu": ["present", "point_side", "hold", "hip", "count"], "neg": ["shrug", "hands_up", "wring", "cross"], "pos": ["present", "cheer", "point_up", "clap"],
        "q": ["shrug", "point_up", "tilt_hold", "present"], "num": ["count", "point_up", "present", "point_side"]}
TWO = ("cheer", "shrug", "hands_up", "clap", "cross")


def mood(text):
    tl = text.lower()
    if "?" in tl: return "q"
    neg = sum(k in tl for k in NEG); pos = sum(k in tl for k in POS)
    if any(k in tl for k in STRONG) and neg >= pos: return "neg"
    if neg > pos: return "neg"
    if pos > neg: return "pos"
    if any(ch.isdigit() for ch in tl): return "num"
    return "neu"


def _free(lst, t0, t1): return not any(a < t1 and t0 < b for a, b, *_ in lst)


def auto_act(lines=None):
    """Diễn xuất tự động theo lời: mỗi câu có tâm trạng (hỏi / lo / vui / số liệu / thường) → nét mặt, cử chỉ nhấn, gật/lắc đầu, liếc nhìn và nghiêng người.
    Chỉ lấp CHỖ TRỐNG: không đè lên cử chỉ / nét mặt / vật cầm đã đặt tường minh trong shot."""
    lines = lines if lines is not None else LINES
    acts = [a for a in ACTORS if a.root.location.z > -5 and abs(a.root.location.y) < 30]
    if not acts or not lines: return
    names = [a.who for a in acts]; talker = next((a for a in acts if a.who == "ngan"), None) or next((a for a in acts if a.who == "tam"), None) or acts[0]
    for li, (t0, t1, text) in enumerate(lines):
        md = mood(text); du = t1 - t0; seed = sum(map(ord, text)); strong = any(k in text.lower() for k in STRONG)
        for ai, a in enumerate(acts):
            is_t = a is talker; other = talker if not is_t else (acts[(ai + 1) % len(acts)] if len(acts) > 1 else a)
            dxs = 1 if other.root.location.x > a.root.location.x else -1
            # nét mặt (chỉ khi không có nét mặt tường minh trong câu này)
            if not any(t0 - .05 <= te < t1 for te in a.explicit_emo):
                if md == "q": e = "wonder" if (is_t or seed % 2) else "think"
                elif md == "neg": e = ("worry" if is_t else ("shock" if strong else ("sad" if (seed + ai) % 3 == 0 else "worry")))
                elif md == "pos": e = ("joy" if is_t else ("laugh" if (seed + ai) % 4 == 0 else "joy"))
                elif md == "num": e = "smile" if is_t else ("think" if (seed + ai) % 2 else "wonder")
                else: e = "smile" if (is_t or (seed + ai) % 3) else "think"
                a.emos.append((t0 + .15 + .1 * ai, e))
            if other is not a: a.look(t0 + .1, dxs * (.9 if not is_t else .5), 0 if md != "q" else .5)
            if len(acts) > 1 and not a.walks: a.lean(t0 + .2, dxs * (.16 if is_t else .22) * (1 if md != "neg" else .5))
            # đầu
            if not any(t0 - .1 <= h[0] < t1 for h in a.heads):
                k = {"q": "tilt", "neg": "shake" if is_t else "down", "pos": "nod", "num": "nod", "neu": "nod" if (is_t or seed % 2) else "tilt"}[md]
                a.head(t0 + .25, min(t0 + 1.4, t1 - .1), k, 1.1 if is_t else .9)
                if is_t and du > 4: a.head(t0 + du * .55, min(t0 + du * .55 + 1.1, t1 - .1), "nod", .8)
            # tay
            if is_t:
                k = max(1, int(du / 2.3)); step = (du - .4) / k
                for j in range(k):
                    b0 = t0 + .25 + j * step; b1 = b0 + min(2.0, step - .12)
                    pool = BEAT[md]; pose = pool[(seed + j + li) % len(pool)]
                    sides = ("b",) if pose in TWO else ((("r",) if (j + ai) % 2 == 0 else ("l",)))
                    ok = all(_free(a.arms[1 if sd == "r" else -1] if sd != "b" else a.arms[1] + a.arms[-1], b0, b1) for sd in sides)
                    if ok and b1 - b0 > .5: a.arm_do(sides[0], b0, b1, pose)
            else:
                if (seed + ai + li) % 2 == 0 and du > 2.2:
                    pool = {"neg": ["cross", "hip", "wring"], "pos": ["cheer", "clap", "hip"], "q": ["think", "hip", "cross"], "num": ["hip", "hold", "think"], "neu": ["hip", "hold", "cross"]}[md]
                    pose = pool[(seed + ai) % len(pool)]; sd = "b" if pose in TWO else ("r" if (seed + ai) % 2 else "l"); b0 = t0 + .6; b1 = min(t1 - .2, b0 + 2.0)
                    ok = _free(a.arms[1] + a.arms[-1], b0, b1) if sd == "b" else _free(a.arms[1 if sd == "r" else -1], b0, b1)
                    if ok: a.arm_do(sd, b0, b1, pose)
    for a in acts: a.emos.sort()


def _handler(scene, depsgraph=None):
    t = (scene.frame_current - 1) / FPS
    for a in ACTORS: a.update(t)
def install(fps=24):
    global FPS; FPS = fps
    auto_act()
    bpy.app.handlers.frame_change_post.clear(); bpy.app.handlers.frame_change_post.append(_handler)
    bpy.app.handlers.render_pre.clear(); bpy.app.handlers.render_pre.append(_handler)
