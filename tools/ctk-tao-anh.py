"""Chuyện Tôi Kể: tạo ảnh bằng Gemini theo phong cách hồ sơ tập 01 (khác STYLE mặc định của tao-tranh.py).
Dùng: python tools/ctk-tao-anh.py <thư-mục-ra> <tên>=<prompt> ... [--ref anh.png ...] [--model m]"""
import sys, time, importlib.util
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
spec = importlib.util.spec_from_file_location("tt", Path(__file__).with_name("tao-tranh.py")); tt = importlib.util.module_from_spec(spec); spec.loader.exec_module(tt)
STYLE = ("original 2D cartoon storybook illustration, clean bold dark-brown outlines (#30231F), simple rounded shapes, expressive exaggerated facial expressions, "
         "flat warm colors with subtle cel shading, clear readable staging, polished hand-drawn animation pre-production art, consistent character design, "
         "16:9 widescreen composition, no text, no speech bubbles, no watermark, not 3D, not photorealistic.")
a = sys.argv[1:]; out = Path(a.pop(0)); out.mkdir(parents=True, exist_ok=True); models = tt.MODELS; refs = []
if "--model" in a: i = a.index("--model"); models = [a[i+1]]; del a[i:i+2]
while "--ref" in a: i = a.index("--ref"); refs.append(a[i+1]); del a[i:i+2]
for it in a:
    name, prompt = it.split("=", 1); t0 = time.time()
    try:
        img, m = tt.gen(prompt + " " + STYLE, refs, models); (out / f"{name}.png").write_bytes(img); print(f"OK {name} ({m}, {time.time()-t0:.0f}s, {len(img)//1024} KB)")
    except Exception as e: print(f"LOI {name}: {e}")
