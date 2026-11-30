"""Ghép bảng so sánh: hàng trên = khung gốc, hàng dưới = bản 3D. python tools/blender/so_canh.py <thư mục khung> <ra.jpg> t1 t2 ..."""
import subprocess, sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent; FF = ROOT / ".venv-tts/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"
PFX = "p" if "testp" in sys.argv[1] or "post" in sys.argv[1] else "f"
d = Path(sys.argv[1]); out = sys.argv[2]; ts = [float(x) for x in sys.argv[3:]]; T = 270; TH = 480; cells = []
tmp = ROOT / "output/rig2/sub3d/refx"; tmp.mkdir(parents=True, exist_ok=True)
for t in ts:
    r = tmp / f"r{t:.2f}.png"
    if not r.exists(): subprocess.run([str(FF), "-y", "-v", "error", "-ss", str(t), "-i", str(ROOT / "tham-khao/film-submarine/video.mp4"), "-frames:v", "1", "-vf", "scale=540:960", str(r)])
    a = Image.open(r).convert("RGB").resize((T, TH)); p = d / f"{PFX}{int(round(t * 24)):05d}.png"; b = Image.open(p).convert("RGB").resize((T, TH)) if p.exists() else Image.new("RGB", (T, TH), "red"); cells.append((a, b))
per = 6
for g in range(0, len(cells), per):
    row = cells[g:g + per]; sh = Image.new("RGB", (T * len(row), TH * 2), "white")
    for i, (a, b) in enumerate(row): sh.paste(a, (i * T, 0)); sh.paste(b, (i * T, TH))
    sh.save(out.replace(".jpg", f"-{g // per}.jpg"), quality=88)
