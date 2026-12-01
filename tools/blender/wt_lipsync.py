"""WEIRD TOWN: video nói chuyện có KHẨU HÌNH theo giọng (kèm âm thanh). Cần: python tools/wt-lipsync.py <wav> 24 <json>
  blender -b -P tools/blender/wt_lipsync.py -- D:/.../output/wt <wav> <json> [bob|shadow|grumpy|beep ...]
-> output/wt/lipsync-<nv>.mp4 (24 fps, có tiếng). Nhân vật vẫn cử động idle (thở, gật đầu, tay) cùng lúc.
Cơ chế: <nv>_face["mouth"] = viseme 0..7, ["talk"] = 0/1 được keyframe (CONSTANT) theo từng khung; chất liệu đầu/màn hình đọc qua driver."""
import json, math, sys
from pathlib import Path
ROOT = Path(__import__("os").environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
from mathutils import Vector
import wt_chars as W, wt_rig as RG, wt_run as R, wt_idle as ID, sbl

D = W.D
BASE_FACE = {"bob": "normal", "shadow": "normal", "grumpy": "annoyed", "beep": "happy"}

if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out = Path(a[0]); wav = a[1]; js = json.load(open(a[2]))
    names = [x for x in a[3:] if x in ("bob", "shadow", "grumpy", "beep")] or ["bob", "shadow", "grumpy", "beep"]
    fr = js["frames"]; NF = len(fr); W.POSE = "turn"; W.ATLAS = True; R.run_pose = ID.idle_pose; R.N_FRAMES = ID.NF
    for n in names:
        sbl.reset(); W.studio(400, 580); sc = bpy.context.scene; c = W.build(n, (0, 0, 0), 0, "normal"); arm = RG.rig(n, c); W.blob_shadow("blob", (0, 0), D * 1.3, D * .32)
        h_ = bpy.data.objects[f"{n}_head"]; bb = [h_.matrix_world @ Vector(v) for v in h_.bound_box]; hz = sum(v.z for v in bb) / 8
        sbl.camera((0, -1.9, hz - .06), (0, 0, hz - .08), lens=70)
        R.key_cycle(arm, step=2, end=NF); sc.render.fps = js["fps"]
        ctrl = bpy.data.objects[f"{n}_face"]; ctrl["face"] = float(W.EMO_LIST.index(BASE_FACE[n])); ctrl.keyframe_insert('["face"]', frame=1)
        for i, (talk, mouth) in enumerate(fr):
            ctrl["talk"] = float(talk); ctrl["mouth"] = float(mouth); ctrl.keyframe_insert('["talk"]', frame=i + 1); ctrl.keyframe_insert('["mouth"]', frame=i + 1)
        for fc in ctrl.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
        sc.frame_start = 1; sc.frame_end = NF
        sc.sequence_editor_create(); sc.sequence_editor.sequences.new_sound("voice", wav, 1, 1)
        r = sc.render; r.image_settings.file_format = "FFMPEG"; r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "MEDIUM"; r.ffmpeg.audio_codec = "AAC"; r.ffmpeg.audio_bitrate = 160
        r.film_transparent = False; r.filepath = str(out / f"lipsync-{n}.mp4"); bpy.ops.render.render(animation=True)
        print("LIPSYNC", n, NF, "khung")
