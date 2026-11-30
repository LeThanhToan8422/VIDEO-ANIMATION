"""Sân khấu có CHIỀU SÂU từ một ảnh phông: ước lượng độ sâu (Depth-Anything-V2-Small trên GPU, lưu cache .npy) rồi
  - máy quay chuyển động thật (nhích ngang/dọc, tiến/lùi, xoay nhẹ) với thị sai theo độ sâu: vật gần lệch nhiều hơn vật xa;
  - nhân vật đặt ở một điểm trên sàn: tự lấy độ sâu tại chân để tỉ lệ đúng phối cảnh, và được vật ở GẦN hơn (lan can, ống, mép bàn, cột) che phía trước theo từng điểm ảnh.
Dùng:
    st = Plate('phong.png', W=540, H=960)               # nạp + (tính/cache) độ sâu
    bg, disp = st.render(cam)                           # cam = dict(cx, cy, zoom, dx, dy, dz) -> (ảnh RGBA khung W*H, bản đồ độ sâu cùng khung 0..1, 1 = gần)
    feet_disp = st.disp_at(disp, x, y)                  # độ sâu tại chân nhân vật trên khung
    layer = st.occlude(actor_rgba, disp, feet_disp)     # cắt phần bị vật gần che
"""
import os
from pathlib import Path
import numpy as np
import cv2
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
CACHE = ROOT / ".cache" / "depth"; CACHE.mkdir(parents=True, exist_ok=True)
_PIPE = [None]


def depth_of(path):
    """Độ sâu (nghịch đảo: 1 = gần nhất) của ảnh, chuẩn hoá 0..1, cache theo tên+thời gian sửa."""
    p = Path(path); cf = CACHE / (p.parent.name + "__" + p.stem + f"__{int(p.stat().st_mtime)}.npy")
    if cf.exists(): return np.load(cf)
    if _PIPE[0] is None:
        from transformers import pipeline
        _PIPE[0] = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=0)
    d = np.asarray(_PIPE[0](Image.open(p).convert("RGB"))["depth"]).astype(np.float32)
    lo, hi = np.percentile(d, 1), np.percentile(d, 99.5); d = np.clip((d - lo) / max(hi - lo, 1e-6), 0, 1)
    np.save(cf, d); return d


class Plate:
    def __init__(self, path, W=540, H=960, over=1.45, parallax=.09):
        im = Image.open(path).convert("RGB"); d = depth_of(path); self.W, self.H, self.over, self.par = W, H, over, parallax
        k = max(W * over / im.width, H * over / im.height); sz = (round(im.width * k), round(im.height * k))
        self.img = np.asarray(im.resize(sz, Image.LANCZOS)); self.depth = cv2.resize(d, sz, interpolation=cv2.INTER_CUBIC); self.depth = cv2.GaussianBlur(self.depth, (0, 0), 1.5)
        self.ph, self.pw = self.img.shape[:2]

    def render(self, cam):
        """cam: cx, cy (0..1 trên ảnh phông), zoom (>=1), dx, dy (nhích máy, đơn vị = nửa khung), dz (tiến máy: + là tiến vào), roll (độ)."""
        W, H = self.W, self.H; zoom = cam.get("zoom", 1.0); cx = cam.get("cx", .5) * self.pw; cy = cam.get("cy", .5) * self.ph
        s = zoom / self.over                                               # px khung = px phông * s
        ys, xs = np.mgrid[0:H, 0:W].astype(np.float32); fx, fy = xs - W / 2, ys - H / 2
        r = np.radians(cam.get("roll", 0.0))
        if r: fx, fy = fx * np.cos(r) - fy * np.sin(r), fx * np.sin(r) + fy * np.cos(r)
        bx = cx + fx / s; by = cy + fy / s                                  # ánh xạ nền (chưa thị sai)
        d0 = cv2.remap(self.depth, bx, by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        dd = d0 - .35                                                       # độ sâu so với mặt phẳng "tiêu điểm"
        ox = -cam.get("dx", 0.0) * dd * self.par * W / s; oy = -cam.get("dy", 0.0) * dd * self.par * H / s
        k = 1.0 + cam.get("dz", 0.0) * dd                                   # tiến máy: vật gần phóng nhanh hơn
        mx = cx + (fx / s) / k + ox; my = cy + (fy / s) / k + oy
        out = cv2.remap(self.img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        disp = cv2.remap(self.depth, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return Image.fromarray(out).convert("RGBA"), disp

    @staticmethod
    def disp_at(disp, x, y, r=6):
        H, W = disp.shape; x = int(min(max(x, 0), W - 1)); y = int(min(max(y, 0), H - 1)); return float(np.median(disp[max(0, y - r): y + r + 1, max(0, x - r): x + r + 1]))

    @staticmethod
    def occlude(layer, disp, feet_disp, margin=.07, soft=.04):
        """Cắt phần của lớp nhân vật nằm SAU vật gần hơn (độ sâu khung lớn hơn độ sâu chân + margin)."""
        a = np.asarray(layer).copy(); m = np.clip((disp - (feet_disp + margin)) / soft, 0, 1)
        a[..., 3] = (a[..., 3].astype(np.float32) * (1 - m)).astype(np.uint8); return Image.fromarray(a)


def dof(img, disp, focus, strength=1.0, near=.07, span=.40):
    """Nhòe nét theo độ sâu: điểm càng xa mặt phẳng nét (focus, đơn vị độ sâu 0..1) càng nhòe (4 mức Gauss, nội suy)."""
    a = np.asarray(img.convert("RGB")).astype(np.float32); lv = [a] + [cv2.GaussianBlur(a, (0, 0), sg) for sg in (2.4, 5.5, 10.0)]
    t = np.clip((np.abs(disp - focus) - near) / span, 0, 1) * 3.0 * strength; out = np.zeros_like(a)
    for i in range(4): out += lv[i] * np.clip(1 - np.abs(t - i), 0, 1)[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")
