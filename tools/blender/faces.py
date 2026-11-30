"""Tạo texture mặt cho từng nhân vật/khung (chạy bằng Python thường có PIL). Tái dùng tools/rig2/face.py."""
import hashlib, importlib.util
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
_sp = importlib.util.spec_from_file_location("face", ROOT / "tools/rig2/face.py"); F = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(F)
BASE = dict(lw=.075, eye_r=.25, eye_gap=.40, eye_y=-.02, mouth_y=.52, mouth_w=.19, pupil=.32, glasses_r=.30)
AUTO_MOUTH = {"happy": ("grin", .5), "laugh": ("grin", 1.0), "shock": ("oo", .7), "scared": ("ah", .45)}   # miệng mặc định theo cảm xúc khi kịch bản không chỉ định
DOT_NEUTRAL = ("neutral", "serious", "tired", "sad")                                                                   # rb: mắt chấm khi bình thường, mắt vòng khi kích động
STY = {"capt": dict(hair=("band", (74, 42, 28)), glasses=True, eye_r=.12, pupil=.45, glasses_r=.29, eye_gap=.34), "off": dict(curl=True, arch=.35, glasses=True, glasses_sq=True, eye_r=.11, pupil=.62, glasses_r=.25, eye_gap=.36), "div1": dict(mustache=True, mouth_y=.56, eye_r=.17, mouth_w=.18, arch=.55, brow_k=1.3), "div2": dict(mouth_y=.56, eye_r=.17, mouth_w=.2, stubble=True, brow_k=1.2), "mar2": dict(stubble=True, brow_k=1.35), "mar1": dict(brow_k=1.1), "cg": dict(eye_r=.23, mouth_w=.17, beard=True, mouth_y=.46), "rb": dict(hair=("side", (92, 56, 38)), dot=True, eye_r=.17, eye_gap=.36), "mar3": dict(hair=("jag", (190, 88, 38)), eye_r=.21, eye_gap=.40)}
CACHE = ROOT / "output/rig2/sub3d/faces"; CACHE.mkdir(parents=True, exist_ok=True)
def face(key, emo="neutral", mouth=("closed", 0.0), look=(0.0, 0.0), blink=0.0, lids=0.0, glasses=None, size=512):
    st = dict(BASE); st.update(STY.get(key, {}))
    if glasses is not None: st["glasses"] = bool(glasses)
    if mouth[0] == "closed" and float(mouth[1]) == 0.0 and emo in AUTO_MOUTH: mouth = AUTO_MOUTH[emo]
    if key == "rb": st["dot"] = emo in DOT_NEUTRAL
    mouth = (mouth[0], round(float(mouth[1]), 1)); look = (round(look[0], 1), round(look[1], 1)); lids = round(lids, 2); blink = 1.0 if blink > .5 else 0.0
    h = hashlib.md5(repr((key, emo, mouth, look, blink, lids, sorted(st.items()), size)).encode()).hexdigest()[:12]; p = CACHE / f"{key}-{h}.png"
    if p.exists(): return p
    K = size / 1024; base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    im = F.draw(base, (size / 2, size / 2, 400 * K), emo, mouth, look, blink, st, 0.0, 0.0, lids); im.save(p); return p
