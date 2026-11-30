"""Tạo texture mặt (RGBA trong suốt, 1024²) bằng face.py cho nhân vật 3D. python tools/blender/make_face_tex.py <tên> <cảm xúc> [kính=0|1] [miệng=closed] [mở=0]
-> episodes/sub3d/tex/mat-<tên>-<cảm xúc>.png (đầu = hình tròn tâm (512,512) r=400)"""
import importlib.util, sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
sp = importlib.util.spec_from_file_location("face", ROOT / "tools/rig2/face.py"); F = importlib.util.module_from_spec(sp); sp.loader.exec_module(F)
def make(name, emo, glasses=False, shape="closed", op=0.0, out=None, style=None, **kw):
    base = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0)); st = dict(glasses=glasses, **(style or {}))
    im = F.draw(base, (512, 512, 400), emo, (shape, op), kw.get("look", (0, 0)), 0.0, st, 0.0, kw.get("turn", 0.0), kw.get("lids", 0.0))
    out = out or ROOT / f"episodes/sub3d/tex/mat-{name}-{emo}.png"; Path(out).parent.mkdir(parents=True, exist_ok=True); im.save(out); return out
if __name__ == "__main__":
    a = sys.argv[1:]; print(make(a[0], a[1], bool(int(a[2])) if len(a) > 2 else False, a[3] if len(a) > 3 else "closed", float(a[4]) if len(a) > 4 else 0.0))
