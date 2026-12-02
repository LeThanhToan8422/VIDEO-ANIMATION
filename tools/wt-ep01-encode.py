"""Ghép chuỗi khung f####.png (có thể thưa: 12 fps nhân đôi) thành mp4 24 fps bằng ffmpeg concat (ffmpeg Windows không hỗ trợ glob).
  python tools/wt-ep01-encode.py <thư mục khung> <ra.mp4> [fps_render=12]"""
import subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; FF = next((ROOT / ".venv-tts/Lib/site-packages/imageio_ffmpeg/binaries").glob("ffmpeg*.exe"))
d = Path(sys.argv[1]); out = Path(sys.argv[2]); fps = float(sys.argv[3]) if len(sys.argv) > 3 else 12.0
fs = sorted(d.glob("f*.png")); lst = d / "_list.txt"
lst.write_text("".join(f"file '{f.resolve().as_posix()}'\nduration {1 / fps:.6f}\n" for f in fs) + f"file '{fs[-1].resolve().as_posix()}'\n", encoding="utf-8")
subprocess.run([str(FF), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-r", "24", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(out)], check=True)
print("->", out, len(fs), "khung")
