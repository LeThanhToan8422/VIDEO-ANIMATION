"""Tạo texture mặt cho từng nhân vật/khung (chạy bằng Python thường có PIL). Tái dùng tools/rig2/face.py."""
import hashlib, importlib.util
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
_sp = importlib.util.spec_from_file_location("face", ROOT / "tools/rig2/face.py"); F = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(F)
BASE = dict(lw=.075, eye_r=.25, eye_gap=.40, eye_y=-.02, mouth_y=.52, mouth_w=.19, pupil=.32, glasses_r=.30)
STY = {"capt": dict(glasses=True, eye_r=.12, pupil=.45, glasses_r=.29, eye_gap=.34), "off": dict(glasses=True, glasses_sq=True, eye_r=.11, pupil=.62, glasses_r=.25, eye_gap=.36), "div1": dict(mustache=True, mouth_y=.56, eye_r=.17, mouth_w=.18), "div2": dict(mouth_y=.56, eye_r=.17, mouth_w=.2), "cg": dict(eye_r=.19, mouth_w=.17, beard=True, mouth_y=.46), "rb": dict(dot=True, eye_r=.17, eye_gap=.36), "mar3": dict(eye_r=.21, eye_gap=.40)}
CACHE = ROOT / "output/rig2/sub3d/faces"; CACHE.mkdir(parents=True, exist_ok=True)
def face(key, emo="neutral", mouth=("closed", 0.0), look=(0.0, 0.0), blink=0.0, lids=0.0, glasses=None, size=512):
    st = dict(BASE); st.update(STY.get(key, {}))
    if glasses is not None: st["glasses"] = bool(glasses)
    mouth = (mouth[0], round(float(mouth[1]), 1)); look = (round(look[0], 1), round(look[1], 1)); lids = round(lids, 2); blink = 1.0 if blink > .5 else 0.0
    h = hashlib.md5(repr((key, emo, mouth, look, blink, lids, sorted(st.items()), size)).encode()).hexdigest()[:12]; p = CACHE / f"{key}-{h}.png"
    if p.exists(): return p
    K = size / 1024; base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    im = F.draw(base, (size / 2, size / 2, 400 * K), emo, mouth, look, blink, st, 0.0, 0.0, lids); im.save(p); return p
