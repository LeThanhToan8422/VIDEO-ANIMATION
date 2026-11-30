"""Bảng biểu cảm 2D nhanh (không cần Blender): hàng = nhân vật, cột = cảm xúc. python test_faces2d.py -> output/rig2/sub3d/bang-bieu-cam.jpg"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent)); import faces
ROOT = faces.ROOT; EM = ["neutral", "serious", "angry", "worry", "sad", "scared", "shock", "happy", "laugh", "squint"]
KEYS = sys.argv[1:] or ["capt", "cg", "mar1", "mar2", "mar3", "rb", "off", "div1", "div2"]; S = 200
sheet = Image.new("RGB", (S * len(EM), S * len(KEYS)), (120, 120, 124))
for r, k in enumerate(KEYS):
    for c, e in enumerate(EM):
        p = faces.face(k, e, size=512); f = Image.open(p).convert("RGBA"); bg = Image.new("RGBA", f.size, (0, 0, 0, 0)); d = ImageDraw.Draw(bg)
        cx, cy, R = f.width / 2, f.height / 2, f.width * 400 / 1024; d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(253, 246, 232, 255), outline=(24, 20, 22, 255), width=6); bg.alpha_composite(f)
        sheet.paste(bg.crop((int(cx - R * 1.05), int(cy - R * 1.05), int(cx + R * 1.05), int(cy + R * 1.05))).resize((S, S)).convert("RGB"), (c * S, r * S))
out = ROOT / "output/rig2/sub3d/bang-bieu-cam.jpg"; sheet.save(out, quality=88); print(out)
