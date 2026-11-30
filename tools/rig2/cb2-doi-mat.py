"""Ghép CHỈ mặt cho cao bồi (thân không nón) -> episodes/cb2/mat/final/<cảm xúc>-<dong|mo>.png, cùng khung cắt/xoá mỏm tay như than-khong-non.png.
python tools/rig2/cb2-doi-mat.py [hạt=1] [cảm-xúc=hạt ...]"""
import importlib.util, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, ROOT / "tools/rig2" / f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
DM = _load("dm", "doi-mat.py"); GH = _load("gh", "cb2-ghep.py")
D = ROOT / "episodes/cb2/mat"; BASE = ROOT / "episodes/cb2/tach/cbh-body-s2.png"
args = sys.argv[1:]; default = int(args[0]) if args and args[0].isdigit() else 1
pick = {a.split("=")[0]: int(a.split("=")[1]) for a in args if "=" in a}
base_raw = np.asarray(Image.open(BASE).convert("RGB")); _, BOX = GH.clean_body(BASE, return_box=True)
out = D / "final"; out.mkdir(parents=True, exist_ok=True); tiles = []
for f in sorted(D.glob("cbm-*-s1.png")):
    name = f.name[4:-7]; emo = name.rsplit("-", 1)[0]; src = D / f"cbm-{name}-s{pick.get(emo, default)}.png"
    if not src.exists(): src = f
    e = np.asarray(Image.open(src).convert("RGB")); m = DM.face_mask(base_raw, e, head_frac=.60)[..., None]
    comp = (base_raw * (1 - m) + e * m).astype(np.uint8); tmp = D / "_tmp.png"; Image.fromarray(comp).save(tmp)
    body = GH.clean_body(tmp, BOX); body.save(out / f"{name}.png"); tiles.append(body)
(D / "_tmp.png").unlink(missing_ok=True)
if tiles:
    w, h = 170, 300; cols = 7; rows = (len(tiles) + cols - 1) // cols; sh = Image.new("RGB", (cols * w, rows * h), (70, 76, 90))
    for i, t in enumerate(tiles):
        t2 = t.resize((w, int(t.height * w / t.width))); bg = Image.new("RGBA", t2.size, (70, 76, 90, 255)); bg.alpha_composite(t2); sh.paste(bg.convert("RGB").crop((0, 0, w, h)), ((i % cols) * w, (i // cols) * h))
    sh.save(ROOT / "output/rig2/cb-mat-sheet.png"); print(len(tiles), "mặt")
