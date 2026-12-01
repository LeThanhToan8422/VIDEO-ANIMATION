"""Xem trước THƯ VIỆN: render EEVEE từng cử chỉ (3 khung) + từng biểu cảm (mặt + dáng) cho mỗi nhân vật → output/wt/lib/<nv>/...; ghép bảng: python tools/wt-lib-sheet.py
  blender -b -P tools/blender/wt_lib_sheet.py -- D:/.../output/wt [bob|shadow|grumpy|beep ...]"""
import math, os, sys
from pathlib import Path
ROOT = Path(os.environ.get("WT_ROOT", "D:/Projects/VIDEOS-2D-ANIMATION")); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
import wt_chars as W, wt_rig as RG, wt_pose as PO, wt_lib as L, sbl

if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out = Path(a[0]) / "lib"; names = [x for x in a[1:] if x in ("bob", "shadow", "grumpy", "beep")] or ["bob", "shadow", "grumpy", "beep"]
    only = os.environ.get("WT_ONLY", "").split(",") if os.environ.get("WT_ONLY") else None
    W.POSE = "turn"; W.ATLAS = True
    for n in names:
        (out / n).mkdir(parents=True, exist_ok=True); sbl.reset(); W.studio(380, 560); c = W.build(n, (0, 0, 0), 0, "normal"); arm = RG.rig(n, c); W.blob_shadow("blob", (0, 0), W.D * 1.3, W.D * .32)
        ctrl = bpy.data.objects[f"{n}_face"]; c.root.rotation_euler = (0, 0, math.radians(-32)); sbl.camera((0, -3.3, .55), (0, 0, .55), lens=58)
        def shot(p, f, tag):
            rot, loc = p.pose_at(f); PO.set_pose(arm, rot, loc); cur = [e for e, f0 in p.emos if f0 <= f]; cur = cur[-1] if cur else "normal"
            ctrl["face"] = float(W.EMO_LIST.index(L.EMOTIONS[cur]["face"]))
            for o in [o for o in bpy.data.objects if o.name.startswith(("tear", "Text", "txt"))]: o.hide_render = True
            for nm, objs in p.props.items():
                for o in objs: o.hide_render = nm not in L.EMOTIONS[cur].get("props", ())
            bpy.context.view_layer.update(); sbl.render(out / n / f"{tag}.png")
        for g, (fn, dur, note) in L.GESTURES.items():
            if only and g not in only: continue
            p = L.Perf(n, arm, ctrl); p.base("idle", 1, 300); p.gesture(g, 100, dur)
            for i, fr in enumerate((.25, .5, .78)): shot(p, 100 + int(dur * fr), f"g-{g}-{i}")
        for e in L.EMOTIONS:
            if only and e not in only: continue
            p = L.Perf(n, arm, ctrl); p.base("idle", 1, 300); p.emotion(e, 50); shot(p, 70, f"e-{e}")
        for b in ("idle", "walk", "run", "sneak", "stomp", "sit"):
            if only and b not in only: continue
            p = L.Perf(n, arm, ctrl, props=False); p.base(b, 1, 300, xfade=1); shot(p, 4 if b != "walk" else 6, f"b-{b}-0"); shot(p, 12, f"b-{b}-1")
        print("LIBSHEET", n, flush=True)
