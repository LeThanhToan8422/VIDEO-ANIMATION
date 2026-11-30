"""Ghép CHỈ mặt cho Luffy/Zoro/Sanji (như doi-mat.py): episodes/op/mat/final/<nhân vật>/<cảm xúc>-<dong|mo>.png (cùng khung cắt với thân chính diện đã chọn).
python tools/rig2/op-doi-mat.py [hạt=1]"""
import importlib.util, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
sp = importlib.util.spec_from_file_location("dm", Path(__file__).parent / "doi-mat.py"); DM = importlib.util.module_from_spec(sp); sp.loader.exec_module(DM)
CFG = json.loads((ROOT / "episodes/op2/chon.json").read_text(encoding="utf-8")); D = ROOT / "episodes/op2/mat"
seed = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 1
sheet = []
for c in ("luffy", "zoro", "sanji"):
    base = ROOT / f"episodes/op2/than/op2-{c}-front-s{CFG[c]}.png"
    base_raw = np.asarray(Image.open(base).convert("RGB")); LO = 150 if c == 'zoro' else 30; HI = 50 if c == 'zoro' else 90; bk = DM.key_full(base, LO, HI)
    ys, xs = np.where(bk[..., 3] > 8); box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    out = D / "final" / c; out.mkdir(parents=True, exist_ok=True)
    for f in sorted(D.glob(f"{c}-*-s1.png")):
        name = f.name[len(c) + 1:-7]
        if name == "side": continue
        pick = int(CFG.get(f"{c}_{name.rsplit('-', 1)[0]}_mat", seed))
        src = D / f"{c}-{name}-s{pick}.png"
        if not src.exists(): src = f
        e = np.asarray(Image.open(src).convert("RGB")); m = DM.face_mask(base_raw, e)[..., None]
        comp = (base_raw * (1 - m) + e * m).astype(np.uint8); Image.fromarray(comp).save(D / "_tmp.png"); k = DM.key_full(D / "_tmp.png", LO, HI)
        im = Image.fromarray(k).crop(box); im.save(out / f"{name}.png"); sheet.append(im)
(D / "_tmp.png").unlink(missing_ok=True)
S = Image.new("RGB", (160 * 8, 210 * 3), (60, 66, 80))
for i, im in enumerate(sheet):
    t = im.resize((160, int(im.height * 160 / im.width))); bgc = Image.new("RGBA", t.size, (60, 66, 80, 255)); bgc.alpha_composite(t); S.paste(bgc.convert("RGB").crop((0, 0, 160, 210)), ((i % 8) * 160, (i // 8) * 210))
S.save(ROOT / "output/rig2/op2-mat-sheet.png"); print(len(sheet), "mặt")
