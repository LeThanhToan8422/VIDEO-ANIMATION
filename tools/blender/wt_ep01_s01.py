"""WEIRD TOWN EP01 — SCENE 01 (INTRODUCTION: WEIRD TOWN), dựng từng shot theo `episodes/weird-town/ep01/`.
  WT_SHOT=s01-01|s01-02|s01-03  WT_CYC=1 WT_ANIM=1 [WT_GPU=1] [WT_SAMPLES] [WT_RES] blender -b -P tools/blender/wt_ep01_s01.py -- <thư mục ra> [khung_đầu khung_cuối]
Fps gốc 24 (render 12 fps rồi nhân đôi khung: dùng WT_STEP=2 → chỉ render khung lẻ, ghép lại khi encode).
  s01-01 (10 s, 240 khung): toàn cảnh trên cao, máy trượt chậm trái→phải, người dân đi lại.
  s01-02 (15 s, 360 khung): trước đồn; cửa mở, Bob bước ra, chỉnh mũ, vuốt ngực, ưỡn ngực, ngón cái, thoại B01 (chưa có audio/khẩu hình).
  s01-03 (10 s, 240 khung): Bob nhìn quảng trường, thoại B02, chào, bước xuống bậc và vấp, đứng thẳng giả vờ như không có gì."""
import math, os, sys
from pathlib import Path
ROOT = Path(os.environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
import wt_chars as W, wt_rig as RG, wt_lib as L, wt_extras as X, sbl
import wt_town as T
from wt_town_scene import enable_gpu

FPS = 24; SHOT = os.environ.get("WT_SHOT", "s01-02"); SCALE = float(os.environ.get("WT_CHAR_SCALE", "2.2"))
LIP = ROOT / "episodes/weird-town/ep01/lip"
PO = ((-38, 25), 58)                                   # đồn: vị trí và hướng (độ)
NF = dict(zip(("s01-01", "s01-02", "s01-03"), (240, 360, 240)))


def wp(lx, ly, z=.1): x, y, _ = T.L2W(PO[0], PO[1], lx, ly); return (x, y, z)           # toạ độ cục bộ của đồn → thế giới


def key_loc(obj, f, p, yaw_local=0.0):
    obj.location = p; obj.rotation_euler = (0, 0, math.radians(PO[1] + yaw_local)); obj.keyframe_insert("location", frame=f); obj.keyframe_insert("rotation_euler", frame=f)


def lin(obj):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"


def crowd():
    """Người dân phông xa: 14 người đi dọc vỉa hè phố ngang, quanh vòng xuyến và phố Nam."""
    cols = ((214, 80, 70), (70, 120, 200), (230, 190, 70), (110, 170, 90), (180, 100, 190), (240, 140, 60), (90, 170, 180))
    paths = [[(-80, 6.6), (80, 6.6)], [(80, -6.6), (-80, -6.6)], [(-80, 7.4), (80, 7.4)], [(80, -7.4), (-80, -7.4)], [(5.6, -30), (5.6, -80)], [(-5.6, -80), (-5.6, -30)]]
    for i in range(14):
        pa = paths[i % len(paths)]; X.walker(f"ex{i}", pa, speed=1.1 + .12 * (i % 4), f0=1, f1=NF["s01-01"], fps=FPS, color=cols[i % len(cols)], loop=True, phase=(i * 17.3) % 120)


def bob_setup():
    W.POSE = "turn"; W.ATLAS = True
    c = W.build("bob", wp(-1.2, -6.2, .3), math.radians(PO[1]), "happy"); c.root.scale = (SCALE,) * 3; arm = RG.rig("bob", c); ctrl = bpy.data.objects["bob_face"]; return c, L.Perf("bob", arm, ctrl)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out = Path(a[0]); out.mkdir(parents=True, exist_ok=True); n = NF[SHOT]
    f0 = int(a[1]) if len(a) > 1 else 1; f1 = int(a[2]) if len(a) > 2 else n
    res = os.environ.get("WT_RES", "1280x720").split("x"); sbl.reset(); sc = sbl.setup_render(int(res[0]), int(res[1]), samples=int(os.environ.get("WT_SAMPLES", "48"))); T.lighting(); T.build_town()
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = n
    if SHOT == "s01-01":
        crowd(); cam = sbl.camera((-34, -82, 58), (-16, -2, 0), lens=25, focus=(0, 0, 0), fstop=8.0)
        cam.location = (-34, -82, 58); cam.keyframe_insert("location", frame=1); cam.location = (34, -82, 58); cam.keyframe_insert("location", frame=n)
        tr = bpy.data.objects.new("tgt", None); bpy.context.collection.objects.link(tr); tr.location = (-16, -2, 0); tr.keyframe_insert("location", frame=1); tr.location = (16, -2, 0); tr.keyframe_insert("location", frame=n)
        tc = cam.constraints.new("TRACK_TO"); tc.target = tr; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"; lin(cam); lin(tr)
    else:
        c, P = bob_setup()
        if SHOT == "s01-02":
            T.key_door("police", 1, 0); T.key_door("police", 10, 0); T.key_door("police", 38, 100)               # cửa mở ra phía trước
            key_loc(c.root, 1, wp(-1.0, -6.2, .3)); key_loc(c.root, 30, wp(-.6, -6.2, .3)); key_loc(c.root, 66, wp(-.2, -8.3, .3)); key_loc(c.root, 84, wp(0.0, -9.2, .3)); key_loc(c.root, n, wp(0.0, -9.2, .3)); lin(c.root)
            P.base("idle", 1, n); P.base("walk_proud", 26, 84); P.base("idle", 84, n)
            P.emotion("happy", 1); P.gesture("adjust_cap", 100, 40); P.gesture("pat_chest", 148, 40); P.gesture("chest_out", 196, 36); P.emotion("smirk", 200); P.emotion("happy", 238); P.gesture("thumbs_up_self", 250, 56)
            P.gesture("nod", 330, 20); P.speak(LIP / "B01.json", 250)             # B01 ~4,7 s
            cam = sbl.camera(T.L2W(PO[0], PO[1], 3.0, -26.0, 2.0), T.L2W(PO[0], PO[1], 0.0, -8.5, 2.2), lens=36, focus=T.L2W(PO[0], PO[1], 0.0, -9.2, 2.0), fstop=4.0)
            cam.location = T.L2W(PO[0], PO[1], 3.0, -26.0, 2.0); cam.keyframe_insert("location", frame=1); cam.location = T.L2W(PO[0], PO[1], 1.0, -20.0, 1.9); cam.keyframe_insert("location", frame=n); lin(cam)     # zoom nhẹ vào đồn
        else:   # s01-03
            T.key_door("police", 1, 100)
            key_loc(c.root, 1, wp(0.0, -9.2, .3)); key_loc(c.root, 172, wp(0.0, -9.2, .3)); key_loc(c.root, 192, wp(0.0, -10.0, .2)); key_loc(c.root, 214, wp(0.0, -10.6, .1)); key_loc(c.root, n, wp(0.0, -10.6, .1)); lin(c.root)
            P.base("talk", 1, n); P.emotion("happy", 1); P.gesture("look_right", 4, 40); P.gesture("salute", 124, 50); P.gesture("trip_recover", 172, 48); P.emotion("surprised", 180); P.emotion("smirk", 218); P.speak(LIP / "B02.json", 10)      # B02 ~4,5 s
            cam = sbl.camera(T.L2W(PO[0], PO[1], 1.0, -22.0, 1.9), T.L2W(PO[0], PO[1], 0.0, -9.8, 2.2), lens=36, focus=T.L2W(PO[0], PO[1], 0.0, -9.8, 2.0), fstop=4.0)
        P.bake(n)
    if W.CYC:
        sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("WT_SAMPLES", "48")); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
        if os.environ.get("WT_GPU"): enable_gpu(sc)
        else: sc.cycles.device = "CPU"
    only = [int(x) for x in os.environ.get("WT_ONLY", "").split(",") if x]
    if os.environ.get("WT_ANIM") and not only:
        sc.render.use_persistent_data = True; sc.frame_start = f0; sc.frame_end = f1; sc.frame_step = int(os.environ.get("WT_STEP", "1")); sc.render.filepath = str(out / "f"); sc.render.use_overwrite = False; sc.render.image_settings.file_format = "PNG"
        bpy.ops.render.render(animation=True); print("ANIM DONE", f0, f1, flush=True); sys.exit(0)
    for f in (only or range(f0, f1 + 1)):
        p = out / f"f{f:04d}.png"
        if p.exists(): continue
        sc.frame_set(f); sbl.render(p); print("FRAME", f, flush=True)
