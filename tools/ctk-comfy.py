"""Chuyện Tôi Kể: tạo ảnh LOCAL qua ComfyUI (C:\AI\ComfyUI_windows_portable, FLUX schnell fp8). Cần ComfyUI đang chạy ở 127.0.0.1:8188.
  python tools/ctk-comfy.py <thư-mục-ra> <tên>=<prompt> ... [--w 1344 --h 768 --seed 1 --n 1 --steps 4]"""
import sys, json, time, urllib.request, uuid
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
STYLE = ("original 2D cartoon storybook illustration, clean bold dark-brown outlines, simple rounded shapes, expressive exaggerated facial expressions, "
         "flat warm colors with subtle cel shading, clear readable staging, hand-drawn animation pre-production art, no text, no watermark, not 3D, not photorealistic")
URL = "http://127.0.0.1:8188"
a = sys.argv[1:]; out = Path(a.pop(0)); out.mkdir(parents=True, exist_ok=True)
def opt(k, d):
    if k in a: i = a.index(k); v = a[i+1]; del a[i:i+2]; return type(d)(v)
    return d
W, H, seed, n, steps = opt("--w", 1344), opt("--h", 768), opt("--seed", 1), opt("--n", 1), opt("--steps", 4)
def wf(prompt, s):
    return {"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "flux1-schnell-fp8.safetensors"}},
            "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
            "3": {"class_type": "EmptySD3LatentImage", "inputs": {"width": W, "height": H, "batch_size": 1}},
            "4": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["2", 0], "negative": ["2", 0], "latent_image": ["3", 0], "seed": s, "steps": steps, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
            "5": {"class_type": "VAEDecode", "inputs": {"samples": ["4", 0], "vae": ["1", 2]}},
            "6": {"class_type": "SaveImage", "inputs": {"images": ["5", 0], "filename_prefix": "ctk"}}}
def call(path, data=None):
    r = urllib.request.Request(URL + path, data=json.dumps(data).encode() if data is not None else None, headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(r, timeout=60).read()
for it in a:
    name, prompt = it.split("=", 1)
    for j in range(n):
        s = seed + j; t0 = time.time()
        pid = json.loads(call("/prompt", {"prompt": wf(prompt + ", " + STYLE, s), "client_id": str(uuid.uuid4())}))["prompt_id"]
        while True:
            h = json.loads(call(f"/history/{pid}"))
            if pid in h: break
            time.sleep(3)
        o = h[pid]["outputs"]["6"]["images"][0]
        img = urllib.request.urlopen(f"{URL}/view?filename={o['filename']}&subfolder={o['subfolder']}&type={o['type']}", timeout=60).read()
        (out / f"{name}_{s}.png").write_bytes(img); print(f"OK {name}_{s} ({time.time()-t0:.0f}s)", flush=True)
