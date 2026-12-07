"""TÀI CHÍNH: khởi tạo chung cho mọi phần (dọc 9:16). `from tc_core import *` TRƯỚC khi dựng cảnh.
Môi trường: TC_PART (thư mục ra theo phần), TC_SHOT (mã shot), TC_STILL (giây, ảnh thử), TC_RES (mặc định 1080x1920), TC_SAMPLES (mặc định 20).
Mỗi phần định nghĩa SHOTS = {"mã": [id câu...]}; dur.json (ra/<phần>/dur.json) = độ dài giọng từng câu."""
import json, math, os, sys
from pathlib import Path
ROOT = Path(os.environ.get("WT_ROOT", Path(__file__).resolve().parents[2])); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
from mathutils import Vector
import sbl, tc_chars as T, tc_env as E, tc_actor as A
FPS = 24; GAP = .4
OUT = Path(sys.argv[sys.argv.index("--") + 1]); DUR = json.loads((OUT / "dur.json").read_text())
SHOT = os.environ.get("TC_SHOT", "1"); IDS = None; LEN = 0; NF = 0
TXT = {}
for _f in ("loi.json", "loi-p2-7.json"):
    _p = ROOT / "episodes/tai-chinh" / os.environ.get("TC_EP", "ep01") / _f
    if _p.exists():
        for _l in json.loads(_p.read_text(encoding="utf-8")): TXT[_l["id"]] = _l["text"]
def setup(shots):
    global IDS, LEN, NF, sc, FONT
    IDS = shots[SHOT]; LEN = sum(DUR[i] + GAP for i in IDS); NF = int(round(LEN * FPS))
    A.LINES[:] = [(L(i), L(i) + DUR[i], TXT.get(i, "")) for i in IDS]; A.ACTORS.clear()
    sbl.reset(); FONT = bpy.data.fonts.load("C:/Windows/Fonts/arialbd.ttf")
    W, H = [int(x) for x in os.environ.get("TC_RES", "1080x1920").split("x")]
    sc = sbl.setup_render(W, H, samples=int(os.environ.get("TC_SAMPLES", "20"))); sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, (min(NF, int(os.environ['TC_NF'])) if os.environ.get('TC_NF') else NF)   # TC_NF: chỉ render N khung đầu (đo thời gian)
    try: sc.eevee.use_gtao = True
    except Exception: pass
    sbl.CLAY = True; upgrade(sc, int(os.environ.get("TC_SAMPLES", "20")))
    sbl.world((.7, .8, .9)); return sc
def upgrade(sc, samples):
    """Nâng đồ họa (EEVEE Next): bóng mềm + tia bóng, GI/AO ánh sáng gián tiếp, phản xạ màn hình, quầng sáng nhẹ cho đèn/cửa sổ (compositor Glare)."""
    e = sc.eevee
    for k, v in dict(use_shadows=True, use_raytracing=False, fast_gi_method="AMBIENT_OCCLUSION_ONLY", shadow_ray_count=int(os.environ.get('TC_SHR','1')), shadow_step_count=int(os.environ.get('TC_SHS','6')), taa_render_samples=samples, use_gtao=True, gtao_distance=.6, gtao_factor=1.2).items():
        try: setattr(e, k, v)
        except Exception as ex: print("[upgrade] bỏ qua", k, ex)
    try: sc.render.use_motion_blur = False
    except Exception: pass
    if os.environ.get("TC_NOGLARE"): return
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); rl = nt.nodes.new("CompositorNodeRLayers"); gl = nt.nodes.new("CompositorNodeGlare"); co = nt.nodes.new("CompositorNodeComposite")
    gl.glare_type = "FOG_GLOW"; gl.quality = "MEDIUM"; gl.threshold = 1.6; gl.size = 6; gl.mix = -.75
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"]); nt.links.new(gl.outputs["Image"], co.inputs["Image"])
def L(i): return sum(DUR[x] + GAP for x in IDS[:IDS.index(i)])
def Dd(i): return DUR[i]
def fr(t): return int(round(t * FPS)) + 1
def txt(s, loc, size=.4, col=(1, 1, 1), t=None, until=None, **k):
    o = E.text(s, loc, size, col, font=FONT, **k)
    if t is not None: E.pop(o, t, FPS, .4)
    if until is not None: E.show(o, 0, until)
    return o
def card(lines, loc, w, h, t, col=(.14, .26, .52), size=.26, step=.0, tcols=None, ol=.03, until=None):
    """Bảng chữ: lines = [(chữ, độ cao tương đối từ giữa, thời điểm tương đối so với t)]"""
    b = E.blk("card", (w, .12, h), loc, col, ol=ol); b.visible_shadow = False; E.pop(b, t, FPS, .45); objs = [b]
    for i, (s, dz, dt) in enumerate(lines):
        o = txt(s, (loc[0], loc[1] - .1, loc[2] + dz), size, (tcols[i] if tcols else (1, 1, 1)), t=t + dt); objs.append(o)
    if until is not None:
        for o in objs: E.show(o, 0, until)
    return objs
def cam(keys):
    cd = bpy.data.cameras.new("cam"); cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36
    o = bpy.data.objects.new("cam", cd); bpy.context.collection.objects.link(o); sc.camera = o
    ys = [a.root.location.y for a in A.ACTORS if abs(a.root.location.y) < 30]; ymin = min(ys) if ys else 0.0
    for t, pos, tgt, W in keys:
        W *= float(os.environ.get('TC_WSCALE', '2' if sc.render.resolution_x > sc.render.resolution_y else '1'))   # W = bề ngang nhìn thấy, thiết kế cho khung DỌC; khung NGANG tự nhân 2 (mặc định) để không bị zoom gần (sai 7/12). TC_WSCALE ghi đè.
        pos = Vector(pos); tgt = Vector(tgt); dist = (tgt - pos).length
        half = .5 * W * sc.render.resolution_y / sc.render.resolution_x * (dist + ymin) / dist    # nửa chiều cao khung tại mặt phẳng nhân vật gần máy nhất
        if pos.z - half > -.10: dz = (half - .10) - pos.z; pos.z += dz; tgt.z += dz                 # luôn thấy trọn bàn chân
        d = (Vector(tgt) - Vector(pos)); o.location = pos; o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); cd.lens = 36 * d.length / W
        o.keyframe_insert("location", frame=fr(t)); o.keyframe_insert("rotation_euler", frame=fr(t)); cd.keyframe_insert("lens", frame=fr(t))
        cd.dof.use_dof = not os.environ.get('TC_NODOF'); cd.dof.aperture_fstop = .8; cd.dof.focus_distance = dist + (sum(ys) / len(ys) if ys else 0) + .6; cd.dof.keyframe_insert("focus_distance", frame=fr(t))
    return o
def std_cam(z0=2.9, z1=3.0, W0=4.6, W1=4.1, d=10, x0=0, x1=0):
    return cam([(0, (x0, -d, z0), (x0, 0, z0), W0), (LEN, (x1, -d + 1, z1), (x1, 0, z1), W1)])
def stamp(s, loc, size, col, t, rot=-.2):
    o = txt(s, loc, size, col, t=t); o.rotation_euler = (math.radians(90), rot, 0); return o
def arrow(a, b, col=(.9, .3, .3), t=0, r=.05, hl=.3):
    a, b = Vector(a), Vector(b); d = b - a; L_ = d.length; mid = (a + b) / 2
    sh = sbl.cyl("ar", r, max(L_ - hl, .01), tuple(a + d.normalized() * (L_ - hl) / 2), v=12); sh.data.materials.append(E.M("arm", col))
    hd = sbl.cyl("ah", r * 3, hl, tuple(a + d.normalized() * (L_ - hl / 2)), v=3); hd.data.materials.append(E.M("ahm", col))
    q = d.to_track_quat("Z", "Y").to_euler()
    for o in (sh, hd): o.rotation_euler = q
    g = E.group([sh, hd], "arrow")
    if t is not None: E.pop(g, t, FPS, .4)
    return g
def video_render():
    """Ghi thẳng H.264 gần không mất chất lượng (PNG 1080x1920 ~1,9 MB/khung: cả tập >30 GB, làm đầy ổ). Ra frames-<shot>/f_0001-<N>.mp4"""
    d = OUT / f"frames-{SHOT}"; d.mkdir(exist_ok=True); r = sc.render; r.filepath = str(d / "f_")
    r.image_settings.file_format = "FFMPEG"; r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"; r.ffmpeg.ffmpeg_preset = "REALTIME"; r.ffmpeg.gopsize = 12
    r.image_settings.color_mode = "RGB"; bpy.ops.render.render(animation=True)
def finish():
    OUT.mkdir(parents=True, exist_ok=True); still = os.environ.get("TC_STILL")
    if still: stills(still)
    else: video_render()
def stills(spec):
    """TC_STILL='3,8,45%' : nhiều ảnh thử trong một lần chạy (số = giây; có % = phần trăm độ dài shot). Ra still-<shot>-<giây>.png (TC_STILLDIR nếu có)."""
    d = Path(os.environ.get("TC_STILLDIR", str(OUT))); d.mkdir(parents=True, exist_ok=True)
    for tok in spec.split(","):
        t = LEN * float(tok[:-1]) / 100 if tok.endswith("%") else float(tok); f = fr(t)
        for k in (3, 2, 1, 0): sc.frame_set(max(1, f - k))
        sbl.render(d / f"still-{SHOT}-{t:05.1f}.png")

def tag(s, loc, w, t, col=(.14, .26, .52), size=.24, tcol=(1, 1, 1), until=None, h=.55):
    return card([(s, -h * .18, .08)], loc, w, h, t, col, size, tcols=[tcol], ol=.02, until=until)
def bar(x, y, w, h_final, t0, t1, col, z0=0.0, d=.5):
    o = E.blk("bar", (w, d, 1.0), (x, y, z0), col, ol=.025)
    o.scale = (w, d, .001); o.location.z = z0; o.keyframe_insert("scale", frame=fr(t0)); o.keyframe_insert("location", frame=fr(t0))
    o.scale = (w, d, h_final); o.location.z = z0 + h_final / 2; o.keyframe_insert("scale", frame=fr(t1)); o.keyframe_insert("location", frame=fr(t1)); return o
def bar_to(o, t0, t1, h_from, h_to, z0=0.0):
    w, d = o.scale.x, o.scale.y
    o.scale = (w, d, h_from); o.location.z = z0 + h_from / 2; o.keyframe_insert("scale", frame=fr(t0)); o.keyframe_insert("location", frame=fr(t0))
    o.scale = (w, d, h_to); o.location.z = z0 + h_to / 2; o.keyframe_insert("scale", frame=fr(t1)); o.keyframe_insert("location", frame=fr(t1))
