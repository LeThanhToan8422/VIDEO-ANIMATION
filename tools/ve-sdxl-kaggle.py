"""Vẽ The Crush bằng NoobAI-XL (SDXL anime) + IP-Adapter plus (mặt/tóc từ ô tham chiếu) trên Kaggle.
  source tools/kaggle-key.sh lthkimchung
  python tools/ve-sdxl-kaggle.py push     # dùng dataset lthkimchung/toon-ve-6nv-refs (có r6-crush-mat.jpg)
  bash tools/kaggle-xep-hang.sh toon-sdxl-crush output/kaggle-toon-sdxl-crush/kernel
  python tools/ve-sdxl-kaggle.py pull nhan-vat-moi/ks1"""
import json, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SLUG = "toon-sdxl-crush"
KERNEL = r'''
import glob, os, subprocess, sys, time, torch
T0 = time.time()
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers", "transformers", "accelerate", "peft"], check=False)
from PIL import Image
from diffusers import StableDiffusionXLPipeline, EulerAncestralDiscreteScheduler
from transformers import CLIPVisionModelWithProjection
ref = Image.open(glob.glob("/kaggle/input/**/r6-crush-mat.jpg", recursive=True)[0]).convert("RGB")
enc = CLIPVisionModelWithProjection.from_pretrained("h94/IP-Adapter", subfolder="models/image_encoder", torch_dtype=torch.float16)
pipe = StableDiffusionXLPipeline.from_pretrained("Laxhar/noobai-XL-1.1", torch_dtype=torch.float16, image_encoder=enc)
pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
pipe.load_ip_adapter("h94/IP-Adapter", subfolder="sdxl_models", weight_name="ip-adapter-plus_sdxl_vit-h.safetensors")
pipe.enable_model_cpu_offload()
NEG = "lowres, worst quality, bad quality, bad anatomy, bad hands, extra fingers, extra limbs, text, watermark, signature, nsfw, bare legs, short skirt, miniskirt, cleavage, midriff, thighs, school uniform, monochrome, blurry"
BASE = "1girl, solo, adult woman, very long wavy hair, dark burgundy hair, blunt bangs, hair ornament, pink hair bow, red eyes, blush, pink and white two-tone hoodie, drawstring, long sleeves, black pleated skirt, knee-length skirt, black tights, white and pink sneakers, sticker style, white outline, pastel pink background, soft cel shading, masterpiece, best quality, newest, absurdres"
JOBS = [("toanthan", BASE + ", full body, standing, shy smile, hand near chin, looking at viewer", 832, 1216, [1, 2, 3, 4]),
        ("matcan", BASE + ", upper body, portrait, close-up, happy, closed eyes, open mouth smile, hands on cheeks", 896, 1152, [1, 2])]
os.makedirs("/kaggle/working", exist_ok=True)
print("prediction_type:", pipe.scheduler.config.prediction_type, flush=True)
for name, prompt, w, h, seeds in JOBS:
    for sc in (0.0, 0.35):
        pipe.set_ip_adapter_scale(sc)
        for s in seeds[:1]:
            g = torch.Generator("cpu").manual_seed(s)
            im = pipe(prompt=prompt, negative_prompt=NEG, ip_adapter_image=ref, width=w, height=h, num_inference_steps=28, guidance_scale=4.5, generator=g).images[0]
            im.save(f"/kaggle/working/crush-{name}-ip{int(sc*100)}-s{s}.png"); print("xong", name, sc, round(time.time() - T0), flush=True)
print("HOAN TAT")
'''
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "tools"))
    cmd = sys.argv[1]
    me = "lthkimchung"
    if cmd == "push":
        k = ROOT / "output" / f"kaggle-{SLUG}" / "kernel"; shutil.rmtree(k.parent, ignore_errors=True); k.mkdir(parents=True)
        (k / "ve.py").write_text(KERNEL, encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{me}/{SLUG}", "title": SLUG, "code_file": "ve.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [f"{me}/toon-ve-6nv-refs"], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=1), encoding="utf-8")
        print(subprocess.run(["kaggle", "kernels", "push", "-p", str(k)], capture_output=True, text=True).stdout[-300:])
    elif cmd == "pull":
        o = Path(sys.argv[2]); o.mkdir(parents=True, exist_ok=True)
        print(subprocess.run(["kaggle", "kernels", "output", f"{me}/{SLUG}", "-p", str(o), "-o"], capture_output=True, text=True).stdout[-300:]); print(len(list(o.glob("*.png"))), "anh")
