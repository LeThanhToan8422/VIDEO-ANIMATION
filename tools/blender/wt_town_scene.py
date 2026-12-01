"""WEIRD TOWN: CẢNH THỬ DIỄN XUẤT trong thị trấn — bốn nhân vật có xương đi từ giữa quảng trường ra phía máy rồi đứng nói chuyện (idle), máy đẩy nhẹ.
  blender -b -P tools/blender/wt_town_scene.py -- <thư mục ra> [khung_đầu khung_cuối]      (env: WT_CYC=1, WT_SAMPLES, WT_RES=1280x720, WT_GPU=1 (Kaggle), WT_FPS=24)
Ra <thư mục>/f0001.png …  (khung đã có thì bỏ qua → chạy lại tiếp được). Ghép mp4: ffmpeg -framerate 24 -i f%04d.png -c:v libx264 -pix_fmt yuv420p -crf 20 out.mp4
Dòng thời gian (24 fps, 144 khung = 6 s): 1–72 đi bộ về phía máy; 66–80 chuyển sang đứng nói; 73–144 idle (thở, gật, tay ra hiệu, đổi mặt). Chưa có thoại/khẩu hình."""
import math, os, sys
from pathlib import Path
ROOT = Path(os.environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
import wt_chars as W, wt_rig as RG, wt_run as R, wt_walk as WK, wt_idle as ID, wt_pose as PO, sbl
import wt_town as T

SCALE = float(os.environ.get("WT_CHAR_SCALE", "2.2")); FPS = int(os.environ.get("WT_FPS", "24")); NFR = 144
WALK_T, IDLE_T = 24, 32                              # chu kỳ đi 24 khung (1 s), idle 32 khung
CAST = {"bob": (-4.2, "normal"), "grumpy": (-1.4, "annoyed"), "beep": (1.4, "happy"), "shadow": (4.2, "smirk")}
Y0, Y1 = -3.6, -8.4                                  # đi từ gần đài phun ra phía máy
END_YAW = {"bob": 16, "grumpy": 6, "beep": -6, "shadow": -16}
FACES = {"bob": ("normal", "happy", "serious"), "shadow": ("smirk", "suspicious", "smirk"), "grumpy": ("annoyed", "angry", "annoyed"), "beep": ("happy", "excited", "happy")}


def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def blend(a, b, w):
    out = {}
    for k in set(a) | set(b):
        va, vb = a.get(k, (0, 0, 0)), b.get(k, (0, 0, 0)); out[k] = tuple(x * (1 - w) + y * w for x, y in zip(va, vb))
    return out


def key_timeline(arm, n):
    """Khoá từng khung cho mọi xương: đi bộ (khung 1–72) hoà dần sang idle (66–80 → 144)."""
    PO.reset_pose(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="POSE")
    for pb in arm.pose.bones: pb.rotation_mode = "XYZ"
    R.N_FRAMES = WALK_T; ID.NF = IDLE_T
    for f in range(1, NFR + 1):
        w = smooth((f - 66) / 14.0); rw, lw = WK.walk_pose((f - 1) % WALK_T); ri, li = ID.idle_pose((f - 73) % IDLE_T) if f >= 60 else ID.idle_pose(0)
        rot = blend(rw, ri, w); loc = blend(lw, li, w)
        for pb in arm.pose.bones:
            pb.rotation_euler = tuple(math.radians(a) for a in rot.get(pb.name, (0, 0, 0))); pb.location = loc.get(pb.name, (0, 0, 0))
            pb.keyframe_insert("rotation_euler", frame=f)
            if pb.name in loc: pb.keyframe_insert("location", frame=f)
    bpy.ops.object.mode_set(mode="OBJECT")
    for fc in arm.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"


def enable_gpu(sc):
    pr = bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX", "CUDA"):
        try:
            pr.compute_device_type = t; pr.get_devices()
            devs = [d for d in pr.devices if d.type == t]
            if devs:
                for d in pr.devices: d.use = (d.type == t)
                sc.cycles.device = "GPU"; print("GPU", t, [d.name for d in devs], flush=True); return True
        except Exception as e: print("gpu fail", t, e, flush=True)
    sc.cycles.device = "CPU"; return False


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out = Path(a[0]); out.mkdir(parents=True, exist_ok=True)
    f0 = int(a[1]) if len(a) > 1 else 1; f1 = int(a[2]) if len(a) > 2 else NFR
    res = os.environ.get("WT_RES", "1280x720").split("x"); W.POSE = "turn"; W.ATLAS = True
    sbl.reset(); sc = sbl.setup_render(int(res[0]), int(res[1]), samples=int(os.environ.get("WT_SAMPLES", "48"))); T.lighting(); T.build_town()
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NFR
    for n, (x, face0) in CAST.items():
        c = W.build(n, (x, Y0, .1), 0, face0); c.root.scale = (SCALE, SCALE, SCALE); arm = RG.rig(n, c)
        key_timeline(arm, n)
        c.root.location = (x, Y0, .1); c.root.keyframe_insert("location", frame=1); c.root.location = (x, Y1, .1); c.root.keyframe_insert("location", frame=72); c.root.keyframe_insert("location", frame=NFR)
        c.root.rotation_euler = (0, 0, 0); c.root.keyframe_insert("rotation_euler", frame=58); c.root.rotation_euler = (0, 0, math.radians(END_YAW[n])); c.root.keyframe_insert("rotation_euler", frame=84)
        ctrl = bpy.data.objects[f"{n}_face"]; e0, e1, e2 = FACES[n]
        for fr, e in ((1, e0), (74, e1), (100, e0), (122, e2)): ctrl["face"] = float(W.EMO_LIST.index(e)); ctrl.keyframe_insert('["face"]', frame=fr)
        for fc in ctrl.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
    cam = sbl.camera((0, -37.0, 3.0), (0, -6.0, 3.3), lens=32, focus=(0, -8.0, 2.0), fstop=4.0)
    cam.location = (0, -37.0, 3.0); cam.keyframe_insert("location", frame=1); cam.location = (0, -31.5, 2.7); cam.keyframe_insert("location", frame=NFR)
    if W.CYC:
        sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("WT_SAMPLES", "48")); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
        if os.environ.get("WT_GPU"): enable_gpu(sc)
        else: sc.cycles.device = "CPU"
    only = [int(x) for x in os.environ.get("WT_ONLY", "").split(",") if x]
    for f in (only or range(f0, f1 + 1)):
        p = out / f"f{f:04d}.png"
        if p.exists(): continue
        sc.frame_set(f); sbl.render(p); print("FRAME", f, flush=True)
