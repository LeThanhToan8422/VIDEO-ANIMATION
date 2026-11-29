"""Nạp nhân vật: dáng (ảnh FLUX đã cắt nền) + bộ mặt (ảnh FLUX sửa từ chính dáng đó) → ghép sẵn mọi (dáng, cảm xúc, độ mở miệng).
Mặt nạ vùng mặt TỰ TÍNH từ độ khác biệt giữa các ảnh mặt và dáng gốc (không cần vẽ đa giác tay), làm mờ viền."""
import json, os, re
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CFG_PATH = os.path.join(ROOT, 'assets', 'characters', 'tex', 'character.json')


def load_config(path=CFG_PATH):
    with open(path, encoding='utf-8') as f: return json.load(f)


def cutout(path, tol=110):
    """cắt nền kem nối với viền ảnh (cùng thuật toán tools/hoat-hinh-khung.py)"""
    im = Image.open(path).convert('RGB'); a = np.asarray(im).astype(np.int16)
    bg = np.median(np.concatenate([a[:8, :8].reshape(-1, 3), a[:8, -8:].reshape(-1, 3)]), axis=0)
    cand = np.abs(a - bg).max(axis=2) < tol
    lab, _ = ndimage.label(cand)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    alpha = ~np.isin(lab, list(border))
    alpha = ndimage.binary_erosion(alpha, iterations=1).astype(np.uint8) * 255
    alpha = np.asarray(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(1.1)))
    return Image.fromarray(np.dstack([np.asarray(im), alpha]).astype(np.uint8), 'RGBA')


def auto_face_mask(base_rgb, variants, thr=45):
    """hợp các vùng khác biệt lớn giữa ảnh mặt và ảnh gốc → thành phần liên thông lớn nhất = vùng mặt"""
    b = np.asarray(base_rgb).astype(np.int16); diff = np.zeros(b.shape[:2], bool)
    for v in variants: diff |= np.abs(np.asarray(v).astype(np.int16) - b).max(axis=2) > thr
    diff = ndimage.binary_closing(diff, structure=np.ones((5, 5)), iterations=5)
    lab, n = ndimage.label(diff)
    if n == 0: return None
    sizes = ndimage.sum(diff, lab, range(1, n + 1)); mask = lab == (1 + int(np.argmax(sizes)))
    mask = ndimage.binary_fill_holes(mask); mask = ndimage.binary_dilation(mask, iterations=7)
    return Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))


class Pose:
    def __init__(self, name, spec, cfg):
        self.name = name; self.spec = spec; self.cfg = cfg
        self.path = os.path.join(ROOT, spec['image'])
        self.rgb = Image.open(self.path).convert('RGB'); self.cut = cutout(self.path)
        a = np.asarray(self.cut.getchannel('A')) > 128; ys, xs = np.where(a)
        self.bbox = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
        h = self.bbox[3] - self.bbox[1]; band = a[self.bbox[1] + int(h * .35): self.bbox[1] + int(h * .7)]
        self.cx = float(np.where(band)[1].mean())                      # trọng tâm thân (toạ độ ảnh gốc)
        self.gap = self.rgb.height - self.bbox[3]                      # khoảng cách đáy ảnh → đáy nhân vật
        topband = a[self.bbox[1]: self.bbox[1] + int(h * .3)]
        self.anchors = {'feet': (self.cx, self.bbox[3]), 'head': (float(np.where(topband)[1].mean()), self.bbox[1] + h * 0.18),
                        'chest': (self.cx, self.bbox[1] + h * .45)}
        self.anchors.update({k: tuple(v) for k, v in (spec.get('anchors') or {}).items()})
        self.faces = {}; self.mask = None; self._load_faces()

    def _load_faces(self):
        key = self.spec.get('face')
        if not key: return
        pat = re.compile(rf'^m-{re.escape(key)}-(?P<e>[a-z\-]+?)(?:-(?P<m>dong|mo-to|mo))?-s1\.png$')
        leg = re.compile(r'^mat-(?P<e>[a-z\-]+?)(?:-(?P<m>dong|mo))?-s1\.png$')   # tên cũ (chỉ dáng hero)
        raw = {}
        for d in self.cfg['face_dirs']:
            dd = os.path.join(ROOT, d)
            if not os.path.isdir(dd): continue
            for f in sorted(os.listdir(dd)):
                m = pat.match(f) or (leg.match(f) if key == 'hero' and d.endswith('mat') else None)
                if not m: continue
                e, mo = m.group('e'), m.group('m')
                if e == 'chop': mo = 'chop'
                elif mo is None: continue
                raw.setdefault((e, mo), os.path.join(dd, f))
        if not raw: return
        vars_ = {k: Image.open(p).convert('RGB') for k, p in raw.items()}
        vars_ = {k: (v if v.size == self.rgb.size else v.resize(self.rgb.size)) for k, v in vars_.items()}
        self.mask = auto_face_mask(self.rgb, list(vars_.values()))
        if self.mask is None: return
        alpha = self.cut.getchannel('A'); x0, y0, x1, y1 = self.bbox
        for k, v in vars_.items():
            comp = Image.composite(v, self.rgb, self.mask).convert('RGBA'); comp.putalpha(alpha)
            self.faces[k] = comp.crop(self.bbox)
        self.base = self.cut.crop(self.bbox)

    def image(self, emotion=None, mouth='dong', blink=False):
        """ảnh nhân vật (đã cắt theo bbox) cho cảm xúc/độ mở miệng; thiếu thì lùi dần về cảm xúc gần nhất → gốc"""
        if not self.faces: return self.cut.crop(self.bbox)
        if blink and (emotion, 'chop') in self.faces: return self.faces[(emotion, 'chop')]
        if blink and ('binh-thuong', 'chop') in self.faces: return self.faces[('binh-thuong', 'chop')]
        if blink and (None, 'chop') in self.faces: return self.faces[(None, 'chop')]
        order = {'dong': ['dong', 'mo', 'mo-to'], 'mo': ['mo', 'mo-to', 'dong'], 'mo-to': ['mo-to', 'mo', 'dong']}[mouth if mouth in ('dong', 'mo', 'mo-to') else 'dong']
        for e in (emotion, self.cfg['defaults']['emotion']):
            for m in order:
                if (e, m) in self.faces: return self.faces[(e, m)]
        return self.cut.crop(self.bbox)

    def has_emotion(self, e): return any(k[0] == e for k in self.faces)


class Character:
    def __init__(self, cfg=None):
        self.cfg = cfg or load_config(); self.poses = {}
        self.ref = self.pose(self.cfg['reference_pose'])

    def pose(self, name):
        if name not in self.poses:
            if name not in self.cfg['poses']: raise KeyError(f'dáng không có trong character.json: {name}')
            self.poses[name] = Pose(name, self.cfg['poses'][name], self.cfg)
        return self.poses[name]
