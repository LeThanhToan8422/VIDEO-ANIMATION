"""Chuyện Tôi Kể: tạo ảnh cho một tập bằng FLUX schnell qua ComfyUI local (C:\\AI\\ComfyUI_windows_portable).
Dùng: python tools/ctk-images.py <epNN> [--force] [--seed N]
Đọc episodes/chuyen-toi-ke/<epNN>/spec.json -> ghi img/<id>.png. Bỏ qua ảnh đã có. Tự bật ComfyUI nếu chưa chạy."""
import json, subprocess, sys, time, urllib.request, uuid
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
URL = "http://127.0.0.1:8188"
STYLE = ("original 2D wacky cartoon comedy illustration, clean bold dark-brown outlines, simple rounded shapes, EXTREMELY exaggerated rubbery comedic faces, bulging eyes, huge mouths, sweat drops, motion lines, slapstick over-the-top acting, "
         "flat warm colors with subtle cel shading, clear readable staging, hand-drawn animation pre-production art, no text, no letters, no watermark, no speech bubbles, not 3D, not photorealistic")

def call(path, data=None, timeout=60):
    r = urllib.request.Request(URL + path, data=json.dumps(data).encode() if data is not None else None, headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(r, timeout=timeout).read()

def up():
    try: call("/system_stats", timeout=3); return True
    except Exception: return False

def ensure_comfy():
    if up(): return
    print("bật ComfyUI…", flush=True)
    base = Path("C:/AI/ComfyUI_windows_portable")
    subprocess.Popen([str(base / "python_embeded/python.exe"), "-s", "ComfyUI/main.py", "--windows-standalone-build", "--lowvram", "--port", "8188"],
                     cwd=base, stdout=open(ROOT / ".cache" / "comfy.log", "ab"), stderr=subprocess.STDOUT, creationflags=0x00000008)
    for _ in range(120):
        if up(): return
        time.sleep(3)
    raise RuntimeError("ComfyUI không lên")

def wf(prompt, s, w, h):
    return {"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "flux1-schnell-fp8.safetensors"}},
            "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
            "3": {"class_type": "EmptySD3LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
            "4": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["2", 0], "negative": ["2", 0], "latent_image": ["3", 0], "seed": s, "steps": 4, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
            "5": {"class_type": "VAEDecode", "inputs": {"samples": ["4", 0], "vae": ["1", 2]}},
            "6": {"class_type": "SaveImage", "inputs": {"images": ["5", 0], "filename_prefix": "ctk"}}}

def gen(prompt, seed, w, h):
    pid = json.loads(call("/prompt", {"prompt": wf(prompt, seed, w, h), "client_id": str(uuid.uuid4())}))["prompt_id"]
    t0 = time.time()
    while time.time() - t0 < 900:
        hh = json.loads(call(f"/history/{pid}"))
        if pid in hh:
            o = hh[pid]["outputs"]["6"]["images"][0]
            return urllib.request.urlopen(f"{URL}/view?filename={o['filename']}&subfolder={o['subfolder']}&type={o['type']}", timeout=60).read()
        time.sleep(3)
    raise RuntimeError("quá thời gian")

def main():
    a = sys.argv[1:]; force = "--force" in a; seed = 7
    if "--seed" in a: seed = int(a[a.index("--seed") + 1])
    ep = [x for x in a if not x.startswith("--") and not x.isdigit()][0]
    d = ROOT / "episodes" / "chuyen-toi-ke" / ep; spec = json.loads((d / "spec.json").read_text(encoding="utf-8"))
    out = d / "img"; out.mkdir(exist_ok=True); (ROOT / ".cache").mkdir(exist_ok=True)
    ensure_comfy()
    for k, im in enumerate(spec["images"]):
        f = out / f"{im['id']}.png"
        if f.exists() and not force: continue
        t0 = time.time()
        for attempt in range(3):
            try:
                f.write_bytes(gen(im["prompt"] + ", " + STYLE, seed + k * 101 + attempt * 7, im.get("w", 1344), im.get("h", 768))); break
            except Exception as e:
                print(f"  lỗi {im['id']}: {e}", flush=True); time.sleep(10); ensure_comfy()
        else: print(f"✘ {im['id']} thất bại", flush=True); continue
        print(f"[{k+1}/{len(spec['images'])}] {im['id']} ({time.time()-t0:.0f}s)", flush=True)

if __name__ == "__main__": main()
