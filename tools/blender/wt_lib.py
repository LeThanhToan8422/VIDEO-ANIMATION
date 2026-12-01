"""WEIRD TOWN — THƯ VIỆN CHUYỂN ĐỘNG + BIỂU CẢM cho 4 nhân vật có xương (chạy TRONG Blender, sau wt_rig.rig).

  import wt_lib as L
  p = L.Perf("bob", arm, ctrl)                 # arm = bộ xương, ctrl = Empty "<nv>_face"
  p.base("walk", 1, 72); p.base("talk", 66, 144)             # lớp nền: đi, đứng nói... (hoà chéo tự động)
  p.gesture("point_side", 80, 24); p.emotion("happy", 74)    # cử chỉ (lớp phủ) + biểu cảm (mặt + dáng + đạo cụ)
  p.bake(144)                                                 # khoá từng khung; fps cơ sở 24

Danh mục: L.MOTIONS (tên → kiểu base/gesture + độ dài), L.EMOTIONS (tên → mặt, dáng, đạo cụ), L.STYLE (phong cách riêng từng nhân vật), L.catalog().
Quy ước góc xương: xương đi xuống (tay/chân) xoay quanh X: ÂM = ra trước (-Y); quanh Z: tay trái(+)/tay phải(-) = giơ sang ngang; xương đi lên (thân/đầu): X DƯƠNG = ngả/gật ra trước, Y = xoay trái-phải, Z = nghiêng. Vị trí `root` trục Y cục bộ = độ cao nhảy.
Cue theo giây (JSON): L.perform(chars, cues, nf) — xem docstring perform."""
import math, os, sys
from pathlib import Path
ROOT = Path(os.environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
from mathutils import Vector
import wt_chars as W, wt_run as R, wt_walk as WK, wt_idle as ID, wt_pose as PO, wt_arms as AR

FPS = 24
UPPER = ("spine", "head", "arm_up_L", "arm_low_L", "arm_up_R", "arm_low_R")
smooth = lambda t: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, t)))
S = math.sin


# ============================================================================ phong cách riêng từng nhân vật
# amp: biên độ cử chỉ; tempo: tốc độ chu kỳ; lean: ngả thân thường trực (độ); crouch: hạ hông (m cục bộ); wobble: lắc hậu đậu; stiff: >0 = máy móc (giữ khung, làm tròn góc)
STYLE = {"bob": dict(amp=1.15, tempo=1.0, lean=2, crouch=0.0, wobble=1.0, stiff=0),        # cảnh sát hậu đậu, to tay, hay lắc
         "shadow": dict(amp=.85, tempo=.9, lean=7, crouch=.025, wobble=.0, stiff=0),         # tên trộm: khom, lén
         "grumpy": dict(amp=.8, tempo=.8, lean=3, crouch=.0, wobble=.0, stiff=0),            # chủ tiệm cau có: nặng nề, chậm
         "beep": dict(amp=1.0, tempo=1.1, lean=0, crouch=0.0, wobble=.0, stiff=3)}           # robot: cứng, giật từng nấc


# ============================================================================ chuyển động NỀN (cycle) — trả về (xoay, vị trí) theo khung k
def base_idle(k, st):
    ID.NF = 32; rot, loc = ID.idle_pose(int(k) % 32); ph = 2 * math.pi * (k % 64) / 64   # thở êm, tay buông lỏng (khác `talk`)
    rot["arm_up_R"] = (4 + 2 * S(ph), 0, -7); rot["arm_low_R"] = (-14, 0, 0); rot["head"] = (rot["head"][0] * .4, rot["head"][1] * .6, rot["head"][2] * .5); return rot, loc


def base_talk(k, st):
    ID.NF = 32; rot, loc = ID.idle_pose(int(k) % 32); return rot, loc


def base_walk(k, st):
    R.N_FRAMES = 24; return WK.walk_pose(int(k) % 24)


def base_walk_proud(k, st):
    """Đi tự tin của Bob: đầu ngẩng, ưỡn ngực, tay vung mạnh hơn, hai chân bước không đều một chút."""
    R.N_FRAMES = 24; rot, loc = WK.walk_pose(int(k) % 24); rot = dict(rot)
    for b in ("arm_up_L", "arm_up_R"): rot[b] = (rot[b][0] * 1.7, rot[b][1], rot[b][2] * 1.2)
    for b in ("arm_low_L", "arm_low_R"): rot[b] = (rot[b][0] * 1.3 - 8, rot[b][1], rot[b][2])
    rot["spine"] = (rot["spine"][0] - 9, rot["spine"][1], rot["spine"][2] * 1.2); rot["head"] = (rot["head"][0] - 6, rot["head"][1], rot["head"][2])
    rot["leg_up_L"] = (rot["leg_up_L"][0] * 1.12, 0, 0); rot["leg_up_R"] = (rot["leg_up_R"][0] * .9, 0, 0)          # bước không đều
    return rot, {"root": (0, loc["root"][1] * 1.4, 0)}


def base_run(k, st):
    R.N_FRAMES = 16; return R.run_pose(int(k) % 16)


def base_sneak(k, st):
    R.N_FRAMES = 32; rot, loc = WK.walk_pose(int(k) % 32); rot = {b: tuple(v * .75 for v in a) for b, a in rot.items()}
    rot["spine"] = tuple(a + b for a, b in zip(rot["spine"], (14, 0, 0))); rot["head"] = tuple(a + b for a, b in zip(rot["head"], (-8, 0, 0)))
    for b in ("leg_low_L", "leg_low_R"): rot[b] = (rot[b][0] + 22, 0, 0)
    for b in ("leg_up_L", "leg_up_R"): rot[b] = (rot[b][0] - 10, 0, 0)
    rot["arm_up_L"] = (-10, 0, 14); rot["arm_up_R"] = (-10, 0, -14); rot["arm_low_L"] = (-55, 0, 0); rot["arm_low_R"] = (-55, 0, 0)
    return rot, {"root": (0, -.05 + loc["root"][1] * .6, 0)}


def base_stomp(k, st):
    R.N_FRAMES = 28; rot, loc = WK.walk_pose(int(k) % 28); ph = 2 * math.pi * (k % 28) / 28
    rot = {b: tuple(v * 1.25 for v in a) for b, a in rot.items()}
    rot["arm_up_L"] = (rot["arm_up_L"][0] * .5, 0, 16); rot["arm_up_R"] = (rot["arm_up_R"][0] * .5, 0, -16); rot["arm_low_L"] = (-95, 0, 0); rot["arm_low_R"] = (-95, 0, 0)   # nắm tay cong
    rot["head"] = (8, 0, 2 * S(ph)); rot["spine"] = (rot["spine"][0] + 6, rot["spine"][1], rot["spine"][2])
    return rot, {"root": (0, .03 - .045 * math.cos(2 * ph), 0)}


def base_sit(k, st):
    return PO_POSES["sit"]["rot"], {"hips": PO_POSES["sit"]["loc"]["hips"], "root": (0, 0, 0)} if PO_POSES else ({}, {})


PO_POSES = {}          # nạp lúc khởi tạo từ wt_pose.poses(arm) (cần chiều cao hông thật)


# ============================================================================ CỬ CHỈ (lớp phủ): f(t∈0..1) → xoay; envelope tự động (vào–giữ–ra)
def _arms(R_out=0, L_out=0, R_fwd=0, L_fwd=0, R_el=0, L_el=0):
    return {"arm_up_R": (R_fwd, 0, -R_out), "arm_up_L": (L_fwd, 0, L_out), "arm_low_R": (R_el, 0, 0), "arm_low_L": (L_el, 0, 0)}


def g_nod(t): return {"head": (26 * S(4 * math.pi * t), 0, 0), "spine": (5 * S(4 * math.pi * t), 0, 0)}
def g_shake_head(t): return {"head": (0, 34 * S(5 * math.pi * t), 4 * S(5 * math.pi * t)), "spine": (0, 6 * S(5 * math.pi * t), 0)}
def g_look_left(t): return {"head": (0, -38, 0), "spine": (0, -12, 0)}
def g_look_right(t): return {"head": (0, 38, 0), "spine": (0, 12, 0)}
def g_lean_in(t): return {"spine": (16, 0, 0), "head": (-9, 0, 0)}
def g_bow(t): return {"spine": (42, 0, 0), "head": (10, 0, 0), **_arms(R_fwd=12, L_fwd=12, R_el=-10, L_el=-10)}
def g_shrug(t): return {"spine": (-3, 0, 0), "head": (-2, 0, 6), **_arms(R_out=24, L_out=24, R_el=-70, L_el=-70, R_fwd=-8, L_fwd=-8)}
def g_point_fwd(t): return {"spine": (4, 0, 0), **_arms(R_fwd=-82, R_out=6, R_el=-6, L_fwd=6, L_el=-12)}
def g_point_side(t): return {"head": (0, 22, 0), "spine": (0, 8, 0), **_arms(R_out=84, R_fwd=-8, R_el=-4, L_fwd=6, L_el=-12)}
def g_wave(t): return {"spine": (0, 0, -3), "head": (0, 0, 4), **{"arm_up_R": (-6, 0, -120), "arm_low_R": (0, 0, 12 + 26 * S(10 * math.pi * t)), "arm_up_L": (6, 0, 6), "arm_low_L": (-12, 0, 0)}}
def g_think(t): return {"head": (5, 0, 9), "spine": (3, 0, 0), **_arms(R_fwd=-52, R_out=10, R_el=-128, L_fwd=-40, L_el=-110, L_out=0)}
def g_facepalm(t): return {"head": (16, 0, 0), "spine": (6, 0, 0), **_arms(R_fwd=-72, R_out=4, R_el=-134, L_fwd=4, L_el=-10)}
def g_cross_arms(t): return {"spine": (-2, 0, 0), **_arms(R_fwd=-38, R_out=-14, R_el=-112, L_fwd=-38, L_out=-14, L_el=-112)}
def g_scratch_head(t): return {"head": (0, 0, 5), **{"arm_up_R": (-12, 0, -78), "arm_low_R": (-130 + 8 * S(14 * math.pi * t), 0, 0), "arm_up_L": (6, 0, 6), "arm_low_L": (-12, 0, 0)}}
def g_salute(t): return {"head": (-2, 0, 0), "spine": (-2, 0, 0), **{"arm_up_R": (-40, 0, -102), "arm_low_R": (-162, 0, -26), "arm_up_L": (4, 0, 4), "arm_low_L": (-6, 0, 0)}}
def g_clap(t): return {"head": (3, 0, 0), **{"arm_up_R": (-66, 0, -10 + 14 * S(8 * math.pi * t)), "arm_up_L": (-66, 0, 10 - 14 * S(8 * math.pi * t)), "arm_low_R": (-48, 0, 0), "arm_low_L": (-48, 0, 0)}}
def g_startle(t): return {"spine": (-16, 0, 0), "head": (-12, 0, 0), **_arms(R_out=62, L_out=62, R_fwd=-20, L_fwd=-20, R_el=-30, L_el=-30)}
def g_laugh(t): return {"spine": (-9 + 4 * S(12 * math.pi * t), 0, 0), "head": (-16 + 5 * S(12 * math.pi * t), 0, 0), **_arms(R_fwd=-34, L_fwd=-34, R_el=-70, L_el=-70, R_out=-10, L_out=-10)}
def g_cry(t): return {"spine": (11 + 3 * S(9 * math.pi * t), 0, 0), "head": (18, 0, 3 * S(9 * math.pi * t)), **_arms(R_fwd=-60, L_fwd=-60, R_el=-138, L_el=-138, R_out=-6, L_out=-6)}
def g_angry(t): return {"spine": (7, 0, 2 * S(14 * math.pi * t)), "head": (8, 0, 0), **_arms(R_out=16, L_out=16, R_fwd=-12, L_fwd=-12, R_el=-98, L_el=-98)}
def g_hop(t): return {"spine": (-4, 0, 0), **_arms(R_out=40 * S(math.pi * t), L_out=40 * S(math.pi * t), R_fwd=-10, L_fwd=-10)}
def g_beep_scan(t): return {"head": (0, 38 * S(4 * math.pi * t), 0)}


def g_adjust_cap(t): return {"head": (-4, 0, 3), "spine": (-3, 0, 0)}
def g_pat_chest(t): return {"head": (-6, 0, 0), "spine": (-5 - 2 * S(4 * math.pi * t), 0, 0)}
def g_chest_out(t): return {"spine": (-13, 0, 0), "head": (-9, 0, 0)}
def g_thumbs_up_self(t): return {"head": (-5, 0, 0), "spine": (-6, 0, 0)}


def g_trip_recover(t):
    """Vấp bậc cửa: lấy đà (mũi chân vướng) → chúi người về trước, tay quơ → bật thẳng quá đà → lắc nhẹ → đứng thẳng giả vờ như không có gì."""
    def seg(a, b): return smooth((t - a) / (b - a))
    fwd = seg(.12, .38) - seg(.38, .62)                    # chúi tới rồi trở lại
    back = seg(.52, .66) - seg(.66, .82)                   # bật quá đà về sau
    wob = S(10 * math.pi * max(0, t - .7)) * (1 - seg(.7, 1.0)) * 3
    spine = 38 * fwd - 12 * back + wob; head = 18 * fwd - 8 * back
    flail = fwd * 1.0
    return {"spine": (spine, 0, 0), "head": (head, 0, 0),
            "arm_up_R": (-30 * flail + 20 * back, 0, -75 * flail), "arm_up_L": (-30 * flail + 20 * back, 0, 75 * flail),
            "arm_low_R": (-30 * flail, 0, 0), "arm_low_L": (-30 * flail, 0, 0),
            "leg_up_R": (-34 * seg(.05, .2) * (1 - seg(.3, .45)), 0, 0), "leg_low_R": (30 * seg(.05, .2) * (1 - seg(.3, .45)), 0, 0)}


def loc_trip(t):
    return {"root": (0, -.05 * (S(math.pi * max(0.0, min(1.0, (t - .12) / .5)))) + .03 * S(math.pi * max(0.0, min(1.0, (t - .55) / .2))), 0)}


# nhịp bật cho cử chỉ cần chuyển động theo envelope riêng (hop: nhảy)
def loc_hop(t): return {"root": (0, .17 * 4 * t * (1 - t), 0)}


# tên → (hàm, độ dài mặc định (khung), ghi chú, hàm vị trí tuỳ chọn)
GESTURES = {"nod": (g_nod, 20, "gật đầu"), "shake_head": (g_shake_head, 22, "lắc đầu"), "look_left": (g_look_left, 30, "nhìn sang trái"), "look_right": (g_look_right, 30, "nhìn sang phải"),
            "lean_in": (g_lean_in, 30, "nghiêng người lại gần"), "bow": (g_bow, 36, "cúi chào"), "shrug": (g_shrug, 26, "nhún vai"), "point_fwd": (g_point_fwd, 30, "chỉ ra trước"),
            "point_side": (g_point_side, 30, "chỉ sang bên"), "wave": (g_wave, 36, "vẫy tay"), "think": (g_think, 48, "chống cằm suy nghĩ"), "facepalm": (g_facepalm, 36, "ôm mặt chán"),
            "cross_arms": (g_cross_arms, 60, "khoanh tay"), "scratch_head": (g_scratch_head, 42, "gãi đầu"), "salute": (g_salute, 36, "chào kiểu cảnh sát"), "clap": (g_clap, 36, "vỗ tay"),
            "startle": (g_startle, 14, "giật mình"), "laugh": (g_laugh, 48, "cười lăn"), "cry": (g_cry, 60, "khóc"), "angry": (g_angry, 42, "giận run"),
            "hop": (g_hop, 14, "nhảy lên"), "adjust_cap": (g_adjust_cap, 40, "chỉnh mũ (Bob)"), "pat_chest": (g_pat_chest, 40, "vuốt ngực áo (Bob)"), "chest_out": (g_chest_out, 36, "ưỡn ngực ngẩng đầu"), "thumbs_up_self": (g_thumbs_up_self, 48, "giơ ngón cái với chính mình"), "trip_recover": (g_trip_recover, 48, "vấp, chúi người, đứng thẳng giả vờ như không có gì"), "beep_scan": (g_beep_scan, 48, "quét đầu (Beep)")}
GESTURE_LOC = {"hop": loc_hop, "trip_recover": loc_trip}
BASES = {"walk_proud": (base_walk_proud, "đi tự tin: ngẩng đầu, ưỡn ngực, tay vung mạnh (Bob)"), "idle": (base_idle, "đứng thở, dồn trọng tâm"), "talk": (base_talk, "đứng nói chuyện, tay ra hiệu"), "walk": (base_walk, "đi bộ"), "run": (base_run, "chạy"),
         "sneak": (base_sneak, "đi rón rén (Shadow)"), "stomp": (base_stomp, "đi giậm giận dữ (Grumpy)"), "sit": (base_sit, "ngồi")}
MOTIONS = {**{k: dict(kind="base", note=v[1]) for k, v in BASES.items()}, **{k: dict(kind="gesture", frames=v[1], note=v[2]) for k, v in GESTURES.items()}}

# ============================================================================ BIỂU CẢM: mặt + dáng thân + đạo cụ (tear = nước mắt, question = ?, exclaim = !)
# posture: độ lệch xoay cộng thêm vào lớp nền (độ); props: đạo cụ gắn đầu hiện cùng biểu cảm
EMOTIONS = {
    "normal": dict(face="normal"), "serious": dict(face="serious", posture={"spine": (-2, 0, 0), "head": (2, 0, 0)}),
    "happy": dict(face="happy", posture={"spine": (-3, 0, 0), "head": (-4, 0, 3), "arm_up_L": (0, 0, 8), "arm_up_R": (0, 0, -8)}),
    "excited": dict(face="excited", posture={"spine": (-3, 0, 0), "head": (-5, 0, 0), "arm_up_L": (-10, 0, 30), "arm_up_R": (-10, 0, -30)}),
    "laughing": dict(face="laughing", posture={"spine": (-6, 0, 0), "head": (-14, 0, 0)}),
    "smirk": dict(face="smirk", posture={"head": (-2, 0, -6), "spine": (0, 0, -2)}),
    "angry": dict(face="angry", posture={"spine": (7, 0, 0), "head": (7, 0, 0), "arm_up_L": (-10, 0, 14), "arm_up_R": (-10, 0, -14), "arm_low_L": (-60, 0, 0), "arm_low_R": (-60, 0, 0)}),
    "annoyed": dict(face="annoyed", posture={"spine": (4, 0, 0), "head": (4, 0, -3)}),
    "suspicious": dict(face="suspicious", posture={"head": (3, 0, 9), "spine": (4, 0, 0)}),
    "surprised": dict(face="surprised", posture={"spine": (-9, 0, 0), "head": (-9, 0, 0), "arm_up_L": (-14, 0, 24), "arm_up_R": (-14, 0, -24)}, props=("exclaim",)),
    "sad": dict(face="sad", posture={"spine": (9, 0, 0), "head": (14, 0, 0), "arm_up_L": (8, 0, 4), "arm_up_R": (8, 0, -4)}, props=("tear",)),
    "tired": dict(face="tired", posture={"spine": (11, 0, 0), "head": (13, 0, 0)}, blink=False),
    "sleepy": dict(face="sleepy", posture={"spine": (12, 0, 0), "head": (16, 0, 4)}, blink=False),
    "thinking": dict(face="thinking", posture={"head": (4, 0, 9), "spine": (2, 0, 0)}),
    "confused": dict(face="confused", posture={"head": (3, 0, -10), "spine": (0, 0, -3)}, props=("question",)),
}
# chỉ mục cảm xúc phụ → biểu cảm + cử chỉ gợi ý (dùng khi viết kịch bản)
MOOD_INDEX = {"vui": ("happy", "hop"), "buồn": ("sad", "cry"), "giận": ("angry", "angry"), "ngạc nhiên": ("surprised", "startle"), "cười": ("laughing", "laugh"), "ngờ vực": ("suspicious", "look_left"),
              "suy nghĩ": ("thinking", "think"), "bối rối": ("confused", "scratch_head"), "chán": ("annoyed", "facepalm"), "tự hào": ("smirk", "cross_arms"), "chào": ("happy", "wave")}


def catalog():
    return {"nền": {k: v["note"] for k, v in MOTIONS.items() if v["kind"] == "base"}, "cử chỉ": {k: v["note"] for k, v in MOTIONS.items() if v["kind"] == "gesture"}, "biểu cảm": sorted(EMOTIONS), "tâm trạng": MOOD_INDEX}


# ============================================================================ ĐẠO CỤ gắn đầu (nước mắt, ?, !)
def make_props(nv, arm, ctrl):
    """Tạo đạo cụ ẩn (nước mắt, ?, !) gắn vào gốc nhân vật theo toạ độ CỤC BỘ của gốc (khớp cỡ D, đi theo khi gốc di chuyển/phóng to)."""
    import wt_town as T
    D = W.D; bone = arm.data.bones["head"]; hc = (bone.head_local + bone.tail_local) / 2
    def mk(nm, rgb, coat):
        m = bpy.data.materials.get(nm)
        return m if m else W.clay(nm, W.lin(*rgb), rough=.5, bump=.0, sss=0, coat=coat)
    out = {}; mats = {"tear": mk("p_tear", (90, 190, 255), .6), "mark": mk("p_mark", (255, 214, 40), .4), "qm": mk("p_qm", (80, 140, 255), .4)}
    from mathutils import Matrix
    hb = arm.data.bones["head"]; Mh = hb.matrix_local @ Matrix.Translation((0, hb.length, 0))
    def keep(name, o):
        mw = o.matrix_basis.copy(); o.parent = arm; o.parent_type = "BONE"; o.parent_bone = "head"; o.matrix_parent_inverse = Mh.inverted(); o.matrix_basis = mw      # đi theo xương đầu (nghiêng/cúi theo đầu)
        o.hide_render = True; o.hide_viewport = True; out.setdefault(name, []).append(o); return o
    bm = T.bmesh.new(); T.bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=.06 * D)
    for v in bm.verts: v.co.z *= 1.5
    keep("tear", T._obj("tear", bm, tuple(hc + Vector((.13 * D, -.205 * D, -.10 * D))), (0, 0, 0), mats["tear"], None, True))
    top = hc + Vector((0, -.02 * D, 1.0 * D))
    for body, name, m in (("?", "question", mats["qm"]), ("!", "exclaim", mats["mark"])): keep(name, T.text(None, body, .9 * D, tuple(top), m, rot=(90, 0, 0), ext=.08))
    # ngón cái (gắn xương bàn tay phải; ngón hướng về TRƯỚC lúc nghỉ → khi cẳng tay gập ra trước 90° thì ngón chĩa LÊN)
    bn = arm.data.bones["hand_R"]; Mt = bn.matrix_local @ Matrix.Translation((0, bn.length, 0)); p1 = bn.head_local
    bm2 = T.bmesh.new(); T.bmesh.ops.create_cone(bm2, cap_ends=True, cap_tris=False, segments=12, radius1=.04 * D, radius2=.034 * D, depth=.16 * D)
    for v in bm2.verts: v.co = Vector((v.co.x, v.co.z, v.co.y))                           # trục cone dọc Y
    th = T._obj("thumb", bm2, tuple(p1 + Vector((0, -.10 * D, .03 * D))), (0, 0, 0), mk("p_thumb", (28, 28, 34), .1), None, True)
    mw = th.matrix_basis.copy(); th.parent = arm; th.parent_type = "BONE"; th.parent_bone = "hand_R"; th.matrix_parent_inverse = Mt.inverted(); th.matrix_basis = mw; th.hide_render = True; th.hide_viewport = True; out["thumb"] = [th]
    return out


GESTURE_PROPS = {"thumb": ("thumbs_up_self",)}          # đạo cụ chỉ hiện trong cử chỉ này


# ============================================================================ BỘ DIỄN: xếp lớp, hoà chéo, khoá từng khung
class Perf:
    def __init__(s, nv, arm, ctrl, props=True):
        s.nv, s.arm, s.ctrl = nv, arm, ctrl; s.st = STYLE[nv]; s.bases = []; s.gests = []; s.emos = [("normal", 1)]; s.xfade = 8
        if not PO_POSES: PO_POSES.update(PO.poses(arm))
        s.props = make_props(nv, arm, ctrl) if props else {}
        s.rig = AR.ArmRig(arm)         # IK tay: cử chỉ theo vị trí bàn tay, tự thích ứng độ dài xương từng nhân vật

    def base(s, name, f0, f1, xfade=None): s.bases.append(dict(name=name, f0=f0, f1=f1, xf=xfade if xfade is not None else s.xfade)); return s
    def gesture(s, name, f0, dur=None, intensity=1.0): s.gests.append(dict(name=name, f0=f0, dur=dur or GESTURES[name][1], k=intensity)); return s
    def emotion(s, name, f0): s.emos.append((name, f0)); s.emos.sort(key=lambda e: e[1]); return s

    # ---- trọng số lớp nền tại khung f
    def _base_weights(s, f):
        ws = []
        for b in s.bases:
            w = smooth((f - b["f0"] + b["xf"]) / max(b["xf"], 1)) if f < b["f0"] + b["xf"] else 1.0
            if f > b["f1"] - b["xf"]: w = min(w, smooth((b["f1"] - f) / max(b["xf"], 1)))
            if b["f0"] - b["xf"] <= f <= b["f1"]: ws.append((b, max(0.0, w)))
        return ws

    def _env(s, g, f):
        t = (f - g["f0"]) / g["dur"]
        if t < 0 or t > 1: return None, 0.0
        a, r = .18, .22; w = smooth(t / a) if t < a else (smooth((1 - t) / r) if t > 1 - r else 1.0); return t, w * g["k"]

    def pose_at(s, f):
        """(xoay, vị trí) tại khung f: nền (hoà chéo) + dáng biểu cảm + cử chỉ phủ + phong cách."""
        rot, loc, tot = {}, {}, 0.0
        for b, w in s._base_weights(f):
            fn = BASES[b["name"]][0]; k = (f - b["f0"]) * s.st["tempo"] if b["name"] in ("walk", "walk_proud", "run", "sneak", "stomp", "idle", "talk") else 0
            r, l = fn(k, s.st); tot += w
            for bn, v in r.items(): rot[bn] = tuple(a + w * x for a, x in zip(rot.get(bn, (0, 0, 0)), v))
            for bn, v in l.items(): loc[bn] = tuple(a + w * x for a, x in zip(loc.get(bn, (0, 0, 0)), v))
        if tot > 0:
            if tot < 1: pass
            for d in (rot, loc):
                for bn in d: d[bn] = tuple(x / max(tot, 1e-6) for x in d[bn]) if tot > 1 else d[bn]
        # dáng theo biểu cảm (chuyển 8 khung)
        cur = s._emo_at(f)
        for name, w in cur:
            for bn, v in EMOTIONS[name].get("posture", {}).items(): rot[bn] = tuple(a + w * x for a, x in zip(rot.get(bn, (0, 0, 0)), v))
        # cử chỉ phủ: thay một phần (lerp) các xương nó nhắc tới
        for g in s.gests:
            t, w = s._env(g, f)
            if not t and t != 0: continue
            if w <= 0: continue
            pose_g = dict(GESTURES[g["name"]][0](t)); arms, short, lean = AR.arm_pose(s.rig, g["name"], t)
            if arms:                                                          # tay theo IK: bỏ góc tay cố định; cử chỉ chạm mặt → ngả thân/cúi đầu đúng mức đã giải
                pose_g = {k: v for k, v in pose_g.items() if not k.startswith("arm_")}
                if lean[0] or lean[1]:
                    h = pose_g.get("head", (0, 0, 0)); sp = pose_g.get("spine", (0, 0, 0)); pose_g["head"] = (lean[1], h[1], h[2]); pose_g["spine"] = (lean[0], sp[1], sp[2])      # thay (không cộng) góc cúi cũ của cử chỉ: đã có trong lean
            for bn, v in pose_g.items():
                v = tuple(x * (s.st["amp"] if not bn.startswith("arm_") else 1.0) for x in v)
                base = rot.get(bn, (0, 0, 0)); rot[bn] = tuple(a * (1 - min(w, 1)) + x * min(w, 1) for a, x in zip(base, v))
            for bn, v in arms.items():
                base = rot.get(bn, (0, 0, 0)); rot[bn] = tuple(a * (1 - min(w, 1)) + x * min(w, 1) for a, x in zip(base, v))
            if g["name"] in GESTURE_LOC:
                for bn, v in GESTURE_LOC[g["name"]](t).items(): loc[bn] = tuple(a + w * x for a, x in zip(loc.get(bn, (0, 0, 0)), v))
        # phong cách
        rot["spine"] = tuple(a + b for a, b in zip(rot.get("spine", (0, 0, 0)), (s.st["lean"], 0, 0)))
        if s.st["crouch"]: loc["root"] = tuple(a + b for a, b in zip(loc.get("root", (0, 0, 0)), (0, -s.st["crouch"], 0)))
        if s.st["wobble"]:
            ph = f / FPS; rot["spine"] = tuple(a + b for a, b in zip(rot["spine"], (0, 0, 1.6 * S(2 * math.pi * .8 * ph)))); rot["head"] = tuple(a + b for a, b in zip(rot.get("head", (0, 0, 0)), (0, 0, 2.2 * S(2 * math.pi * 1.1 * ph + 1))))
        if s.st["stiff"]:
            q = 6.0; rot = {bn: tuple(round(x / q) * q for x in v) for bn, v in rot.items()}        # robot: góc làm tròn
        return rot, loc

    def _emo_at(s, f):
        prev, cur = s.emos[0], s.emos[0]
        for e in s.emos:
            if e[1] <= f: prev = cur; cur = e
        if cur is s.emos[0] or cur[1] > f: return [(cur[0], 1.0)]
        w = smooth((f - cur[1]) / 8.0); return [(prev[0], 1 - w), (cur[0], w)] if w < 1 else [(cur[0], 1.0)]

    def speak(s, js_path, f0):
        """Khẩu hình từ JSON {fps, frames:[[talk, mouth]…]} (tools/wt-lipsync.py), bắt đầu tại khung f0; hết câu thì khép miệng."""
        import json
        fr = json.load(open(js_path, encoding="utf-8"))["frames"]
        for i, (talk, mouth) in enumerate(fr): s.ctrl["talk"] = float(talk); s.ctrl["mouth"] = float(mouth); s.ctrl.keyframe_insert('["talk"]', frame=f0 + i); s.ctrl.keyframe_insert('["mouth"]', frame=f0 + i)
        s.ctrl["talk"] = 0.0; s.ctrl["mouth"] = 7.0; s.ctrl.keyframe_insert('["talk"]', frame=f0 + len(fr)); s.ctrl.keyframe_insert('["mouth"]', frame=f0 + len(fr))
        for fc in s.ctrl.animation_data.action.fcurves:
            if fc.data_path in ('["talk"]', '["mouth"]'):
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
        return s

    def props_visible(s, f):
        """Tên đạo cụ hiện tại khung f: theo biểu cảm đang có + theo cử chỉ đang chạy."""
        cur = [n for n, f0 in s.emos if f0 <= f]; cur = cur[-1] if cur else "normal"; vis = set(EMOTIONS[cur].get("props", ()))
        for g in s.gests:
            if g["f0"] <= f <= g["f0"] + g["dur"]:
                for nm, names in GESTURE_PROPS.items():
                    if g["name"] in names: vis.add(nm)
        return vis

    def bake(s, nf, start=1):
        PO.reset_pose(s.arm); bpy.context.view_layer.objects.active = s.arm; bpy.ops.object.mode_set(mode="POSE")
        for pb in s.arm.pose.bones: pb.rotation_mode = "XYZ"
        hold = s.st["stiff"]; last = None
        for f in range(start, nf + 1):
            if hold and (f % hold) and last is not None: rot, loc = last            # robot: giữ 3 khung mới đổi
            else: rot, loc = s.pose_at(f); last = (rot, loc)
            for pb in s.arm.pose.bones:
                pb.rotation_euler = tuple(math.radians(a) for a in rot.get(pb.name, (0, 0, 0))); pb.location = loc.get(pb.name, (0, 0, 0))
                pb.keyframe_insert("rotation_euler", frame=f)
                if pb.name in loc: pb.keyframe_insert("location", frame=f)
        bpy.ops.object.mode_set(mode="OBJECT")
        for fc in s.arm.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
        s._bake_face(nf, start)

    def _bake_face(s, nf, start):
        idx = W.EMO_LIST.index; seq = []                                            # (khung, chỉ số mặt)
        for name, f0 in s.emos:
            face = EMOTIONS[name]["face"]
            if seq and seq[-1][1] != idx(face) and f0 > start + 2: seq += [(f0 - 2, idx("sleepy")), (f0, idx(face))]      # nháy mắt 2 khung giữa hai biểu cảm
            else: seq.append((max(f0, start), idx(face)))
        # nháy mắt tự nhiên
        for name, f0 in s.emos: pass
        for f in range(start + 50, nf - 3, 84 + (sum(map(ord, s.nv)) % 23)):
            cur = [n for n, f0 in s.emos if f0 <= f][-1]
            if EMOTIONS[cur].get("blink", True) and not any(abs(f - q[0]) < 6 for q in seq): seq += [(f, idx("sleepy")), (f + 2, idx(EMOTIONS[cur]["face"]))]
        seq.sort(key=lambda q: q[0])
        for f, v in seq: s.ctrl["face"] = float(v); s.ctrl.keyframe_insert('["face"]', frame=f)
        for fc in s.ctrl.animation_data.action.fcurves:
            if fc.data_path == '["face"]':
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
        # đạo cụ theo biểu cảm
        for nm, objs in s.props.items():
            for f in range(start, nf + 1):
                show = nm in s.props_visible(f)
                for o in objs:
                    if f == start or o.get("_v") != show: o.hide_render = not show; o.hide_viewport = not show; o["_v"] = show; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
            for o in objs:
                if o.animation_data and o.animation_data.action:
                    for fc in o.animation_data.action.fcurves:
                        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"


# ============================================================================ KỊCH BẢN CUE (giây) → Perf
def perform(chars, cues, nf, fps=FPS):
    """chars = {nv: Perf}; cues = [{"t": giây, "who": nv hoặc "all", "base": tên, "to": giây kết thúc (cho base)} | {"gesture": tên, "dur": giây} | {"emotion": tên} | {"mood": "vui"}]
    base kéo dài tới cue base kế tiếp (hoặc hết cảnh). Ví dụ: {"t":0,"who":"bob","base":"walk"}, {"t":3,"who":"bob","base":"talk"}, {"t":3.5,"who":"bob","gesture":"point_side"}, {"t":4,"who":"bob","emotion":"surprised"}."""
    bases = {}
    for c in sorted(cues, key=lambda c: c["t"]):
        whos = list(chars) if c.get("who", "all") == "all" else [c["who"]]
        for w in whos:
            f = int(round(c["t"] * fps)) + 1; p = chars[w]
            if "base" in c: bases.setdefault(w, []).append((f, c["base"]))
            if "gesture" in c: p.gesture(c["gesture"], f, int(round(c["dur"] * fps)) if c.get("dur") else None, c.get("k", 1.0))
            if "emotion" in c: p.emotion(c["emotion"], f)
            if "mood" in c: em, ge = MOOD_INDEX[c["mood"]]; p.emotion(em, f); (p.gesture(ge, f + 2) if c.get("act", True) else None)
    for w, lst in bases.items():
        for i, (f, nm) in enumerate(lst): chars[w].base(nm, f, (lst[i + 1][0] + chars[w].xfade) if i + 1 < len(lst) else nf)
    for p in chars.values(): p.bake(nf)
