"""WEIRD TOWN: CẢNH THỬ DIỄN XUẤT trong thị trấn — bốn nhân vật có xương đi từ giữa quảng trường ra phía máy rồi đứng nói chuyện (idle), máy đẩy nhẹ.
  blender -b -P tools/blender/wt_town_scene.py -- <thư mục ra> [khung_đầu khung_cuối]      (env: WT_CYC=1, WT_SAMPLES, WT_RES=1280x720, WT_GPU=1 (Kaggle), WT_FPS=24)
Ra <thư mục>/f0001.png …  (khung đã có thì bỏ qua → chạy lại tiếp được). Ghép mp4: ffmpeg -framerate 24 -i f%04d.png -c:v libx264 -pix_fmt yuv420p -crf 20 out.mp4
Dòng thời gian (24 fps, 144 khung = 6 s): 1–72 đi bộ về phía máy; 66–80 chuyển sang đứng nói; 73–144 idle (thở, gật, tay ra hiệu, đổi mặt). Chưa có thoại/khẩu hình."""
import math, os, sys
from pathlib import Path
ROOT = Path(os.environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
import wt_chars as W, wt_rig as RG, wt_lib as L, sbl
import wt_town as T

SCALE = float(os.environ.get("WT_CHAR_SCALE", "2.2")); FPS = int(os.environ.get("WT_FPS", "24")); NFR = 144
WALK_T, IDLE_T = 24, 32                              # chu kỳ đi 24 khung (1 s), idle 32 khung
CAST = {"bob": (-3.6, "normal"), "grumpy": (-1.2, "annoyed"), "beep": (1.2, "happy"), "shadow": (3.6, "smirk")}
Y0, Y1 = -8.6, -11.2                                  # đi từ gần đài phun ra phía máy
END_YAW = {"bob": 16, "grumpy": 6, "beep": -6, "shadow": -16}


# Kịch bản cue (giây) cho thư viện wt_lib: đi bộ về phía máy 3 s → đứng nói chuyện, mỗi người một cử chỉ/biểu cảm riêng
CUES = [
    {"t": 0, "who": "bob", "base": "walk"}, {"t": 0, "who": "grumpy", "base": "stomp"}, {"t": 0, "who": "beep", "base": "walk"}, {"t": 0, "who": "shadow", "base": "sneak"},
    {"t": 2.9, "who": "all", "base": "talk"},
    {"t": 3.0, "who": "bob", "emotion": "happy"}, {"t": 3.1, "who": "bob", "gesture": "wave", "dur": 1.4},
    {"t": 3.2, "who": "grumpy", "emotion": "annoyed"}, {"t": 3.9, "who": "grumpy", "gesture": "cross_arms", "dur": 1.8},
    {"t": 3.3, "who": "beep", "emotion": "excited"}, {"t": 3.4, "who": "beep", "gesture": "beep_scan", "dur": 1.4},
    {"t": 3.4, "who": "shadow", "emotion": "suspicious"}, {"t": 3.6, "who": "shadow", "gesture": "look_left", "dur": 1.2},
    {"t": 4.6, "who": "bob", "gesture": "point_side", "dur": 1.0}, {"t": 4.6, "who": "bob", "emotion": "surprised"},
    {"t": 4.7, "who": "beep", "gesture": "hop", "dur": .6}, {"t": 4.8, "who": "shadow", "gesture": "shrug", "dur": 1.0}, {"t": 5.0, "who": "grumpy", "emotion": "angry"},
]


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
    PERF = {}
    for n, (x, face0) in CAST.items():
        c = W.build(n, (x, Y0, .1), 0, face0); c.root.scale = (SCALE, SCALE, SCALE); arm = RG.rig(n, c)
        ctrl = bpy.data.objects[f"{n}_face"]; PERF[n] = L.Perf(n, arm, ctrl)
        c.root.location = (x, Y0, .1); c.root.keyframe_insert("location", frame=1); c.root.location = (x, Y1, .1); c.root.keyframe_insert("location", frame=72); c.root.keyframe_insert("location", frame=NFR)
        c.root.rotation_euler = (0, 0, 0); c.root.keyframe_insert("rotation_euler", frame=58); c.root.rotation_euler = (0, 0, math.radians(END_YAW[n])); c.root.keyframe_insert("rotation_euler", frame=84)
    L.perform(PERF, CUES, NFR)
    if os.environ.get("WT_VIEW", "close") == "wide": c0, c1, tgt, lens = (0, -37.0, 3.0), (0, -31.5, 2.7), (0, -6.0, 3.3), 32          # toàn quảng trường (nhân vật nhỏ)
    else: c0, c1, tgt, lens = (0, -26.0, 2.4), (0, -22.0, 2.2), (0, -9.5, 2.3), 36                                                        # cận hơn: thấy cử chỉ và biểu cảm
    cam = sbl.camera(c0, tgt, lens=lens, focus=(0, -10.5, 2.0), fstop=4.0)
    cam.location = c0; cam.keyframe_insert("location", frame=1); cam.location = c1; cam.keyframe_insert("location", frame=NFR)
    if W.CYC:
        sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("WT_SAMPLES", "48")); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
        if os.environ.get("WT_GPU"): enable_gpu(sc)
        else: sc.cycles.device = "CPU"
    only = [int(x) for x in os.environ.get("WT_ONLY", "").split(",") if x]
    if os.environ.get("WT_ANIM") and not only:     # render cả dải khung trong MỘT lần: dữ liệu cảnh giữ lại giữa các khung (persistent data) → nhanh hơn nhiều; khung đã có thì bỏ qua
        sc.render.use_persistent_data = True; sc.frame_start = f0; sc.frame_end = f1; sc.render.filepath = str(out / "f"); sc.render.use_overwrite = False; sc.render.image_settings.file_format = "PNG"
        bpy.ops.render.render(animation=True); print("ANIM DONE", f0, f1, flush=True); sys.exit(0)
    for f in (only or range(f0, f1 + 1)):
        p = out / f"f{f:04d}.png"
        if p.exists(): continue
        sc.frame_set(f); sbl.render(p); print("FRAME", f, flush=True)
