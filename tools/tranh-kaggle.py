"""Tạo tranh minh hoạ bằng SDXL trên GPU miễn phí của Kaggle (dùng tài khoản Kaggle CLI đã đăng nhập).
  python tools/tranh-kaggle.py push <thư-mục-prompt>   đọc <thư-mục>/prompts.json = {"ten": "prompt", ...}, đẩy notebook GPU chạy
  python tools/tranh-kaggle.py status                  xem trạng thái
  python tools/tranh-kaggle.py pull <thư-mục>          tải ảnh về <thư-mục>/
Ghi chú: notebook riêng tư, tự tải SDXL từ Hugging Face (cần Internet đã bật trên Kaggle)."""
import json, subprocess, sys, shutil, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
import os
SLUG = os.environ.get("TRANH_SLUG", "toon-tranh-sdxl")   # đặt TRANH_SLUG=toon-tranh-b để chạy một job thứ hai song song
STAGE = ROOT / "output" / ("kaggle-tranh" if SLUG == "toon-tranh-sdxl" else "kaggle-" + SLUG)
NEG = "text, letters, words, watermark, signature, photo, photorealistic, 3d render, blurry, deformed, extra limbs, ugly, low quality"
STYLE = ("2D cartoon illustration in the style of a polished web animation, bold dark outlines, soft cel shading with gentle gradients, "
         "vibrant harmonious colors, expressive funny faces, simple rounded cute character design, detailed layered background with depth, ")

NB = r'''
import json, os, subprocess, sys, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers", "transformers", "accelerate", "safetensors"], check=False)
import torch
from diffusers import StableDiffusionXLPipeline, EulerAncestralDiscreteScheduler
PROMPTS = json.loads(%r); NEG = %r; STYLE = %r
t0 = time.time()
pipe = StableDiffusionXLPipeline.from_pretrained("stabilityai/stable-diffusion-xl-base-1.0", torch_dtype=torch.float16, variant="fp16", use_safetensors=True).to("cuda")
pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
print("model loaded", round(time.time() - t0), "s", flush=True)
os.makedirs("/kaggle/working", exist_ok=True)
for name, p in PROMPTS.items():
    for seed in (1, 2):
        g = torch.Generator("cuda").manual_seed(seed)
        im = pipe(prompt=STYLE + p, negative_prompt=NEG, width=1344, height=768, num_inference_steps=32, guidance_scale=6.5, generator=g).images[0]
        im.save(f"/kaggle/working/{name}-s{seed}.png"); print("done", name, seed, round(time.time() - t0), "s", flush=True)
print("ALL DONE", flush=True)
'''


NBF = r"""
import json, os, subprocess, sys, time
os.environ["HF_HOME"] = "/kaggle/tmp/hf"
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "git+https://github.com/huggingface/diffusers", "transformers", "accelerate", "safetensors", "sentencepiece", "protobuf"], check=False)
import torch, numpy as np
from diffusers import DiffusionPipeline
JOB = json.loads(%r); STYLE = JOB["style"]; ITEMS = JOB["items"]; ID = JOB.get("model", "black-forest-labs/FLUX.2-klein-4B")
STEPS = JOB.get("steps", 4); GUIDE = JOB.get("guidance", 1.0)
T0 = time.time()
def build(dt):
    pipe = DiffusionPipeline.from_pretrained(ID, torch_dtype=dt)
    pipe.enable_model_cpu_offload(); return pipe
import base64, io
from PIL import Image
def gen(pipe, p, w, h, seed, ref=None):
    kw = dict(height=h, width=w, num_inference_steps=STEPS, guidance_scale=GUIDE, generator=torch.Generator("cpu").manual_seed(seed))
    if ref:
        import glob
        f = glob.glob(f"/kaggle/input/**/{ref}.jpg", recursive=True)[0]
        return pipe(prompt=p, image=Image.open(f).convert("RGB"), **kw).images[0]
    return pipe(prompt=STYLE + " " + p, **kw).images[0]
dt = torch.float16
pipe = build(dt); print("model loaded", ID, type(pipe).__name__, round(time.time() - T0), "s", flush=True)
first = True
os.makedirs("/kaggle/working", exist_ok=True)
for name, it in ITEMS.items():
    for seed in it.get("seeds", [1]):
        try: im = gen(pipe, it["p"], it["w"], it["h"], seed, it.get("ref"))
        except Exception as e: print("LỖI", name, repr(e)[:300], flush=True); continue
        if first:
            first = False
            if np.asarray(im).std() < 4:  # ảnh đen/NaN: fp16 tràn số -> đổi sang bf16
                print("fp16 cho ảnh hỏng -> thử bf16", flush=True); del pipe; torch.cuda.empty_cache(); dt = torch.bfloat16; pipe = build(dt); im = gen(pipe, it["p"], it["w"], it["h"], seed, it.get("ref"))
        im.save(f"/kaggle/working/{name}-s{seed}.png"); print("done", name, seed, round(time.time() - T0), "s", flush=True)
print("ALL DONE", flush=True)
"""

def kg(*a, cap=True):
    r = subprocess.run(["kaggle", *a], capture_output=cap, text=True, encoding="utf-8", errors="replace", env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"})
    return (r.stdout or "") + (r.stderr or "")

def user():
    import os
    if os.environ.get("KAGGLE_USERNAME"): return os.environ["KAGGLE_USERNAME"]
    import re; m = re.search(r"username:\s*(\S+)", kg("config", "view"))
    if not m: sys.exit("Chưa đăng nhập Kaggle: chạy  kaggle auth login")
    return m.group(1)

if __name__ == "__main__":
    cmd = sys.argv[1]; owner = user()
    if cmd == "push":
        prompts = json.loads((Path(sys.argv[2]) / "prompts.json").read_text(encoding="utf-8"))
        k = STAGE / "kernel"; shutil.rmtree(k, ignore_errors=True); k.mkdir(parents=True)
        ds_sources = []
        if "_flux" in prompts:
            its = prompts["_flux"]["items"]; refs = {n: it.pop("ref") for n, it in its.items() if it.get("ref")}
            for n, it in its.items():
                if n in refs: it["ref"] = n
            if refs and os.environ.get("TRANH_REUSE_REFS"):  # đẩy lại nhanh: dùng lại dataset ảnh tham chiếu đã tải ở lần trước
                ds_sources = [f"{owner}/toon-tranh-refs" + ("" if SLUG == "toon-tranh-sdxl" else "-" + SLUG.split("-")[-1])]
            elif refs:
                import base64
                dd = STAGE / "refs"; shutil.rmtree(dd, ignore_errors=True); dd.mkdir(parents=True)
                for n, b in refs.items(): (dd / f"{n}.jpg").write_bytes(base64.b64decode(b))
                slug = "toon-tranh-refs" + ("" if SLUG == "toon-tranh-sdxl" else "-" + SLUG.split("-")[-1]); (dd / "dataset-metadata.json").write_text(json.dumps({"title": slug, "id": f"{owner}/{slug}", "licenses": [{"name": "CC0-1.0"}]}))
                out = kg("datasets", "create", "-p", str(dd), "-r", "zip"); print(out.strip()[-200:])
                if "already" in out.lower() or "exists" in out.lower() or "error" in out.lower(): print(kg("datasets", "version", "-p", str(dd), "-m", "refs", "-r", "zip").strip()[-200:])
                for _ in range(40):
                    st = kg("datasets", "status", f"{owner}/{slug}").strip().lower()
                    if "ready" in st or "complete" in st: break
                    time.sleep(6)
                ds_sources = [f"{owner}/{slug}"]
        if "_flux" in prompts: (k / "tranh.py").write_text(NBF % json.dumps(prompts["_flux"], ensure_ascii=False), encoding="utf-8")
        else: (k / "tranh.py").write_text(NB % (json.dumps(prompts, ensure_ascii=False), NEG, STYLE), encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{owner}/{SLUG}", "title": SLUG, "code_file": "tranh.py", "language": "python", "kernel_type": "script",
            "is_private": True, "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": ds_sources, "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=2))
        print(kg("kernels", "push", "-p", str(k)))
        print(f"🚀 Đã đẩy: https://www.kaggle.com/code/{owner}/{SLUG}")
    elif cmd == "retry":  # retry <thư-mục> [số lần] [giây chờ mỗi lần]: xoá + đẩy lại cho tới khi chuyển sang RUNNING
        d = sys.argv[2]; tries = int(sys.argv[3]) if len(sys.argv) > 3 else 12; wait = int(sys.argv[4]) if len(sys.argv) > 4 else 90
        me = Path(__file__).resolve()
        for n in range(1, tries + 1):
            subprocess.run([sys.executable, str(me), "push", d], capture_output=True)
            t0 = time.time(); st = ""
            while time.time() - t0 < wait:
                time.sleep(3); st = kg("kernels", "status", f"{owner}/{SLUG}").strip().split()[-1]
                if "RUNNING" in st or "COMPLETE" in st or "ERROR" in st: break
            print(f"lần {n}: {st}", flush=True)
            if "RUNNING" in st or "COMPLETE" in st: print("✅ ĐANG CHẠY", flush=True); break
            if "ERROR" in st: print("❌ lỗi", flush=True); break
            kg("kernels", "delete", f"{owner}/{SLUG}", "-y")
    elif cmd == "status": print(kg("kernels", "status", f"{owner}/{SLUG}"))
    elif cmd == "pull":
        out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); print(kg("kernels", "output", f"{owner}/{SLUG}", "-p", str(out), "-o"))
