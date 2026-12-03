"""Chuyện Tôi Kể: huấn luyện LoRA nhân vật (SDXL) trên Kaggle T4 rồi tạo ảnh các cảnh bằng LoRA đó.
  python tools/ctk-lora-kaggle.py push     dựng dataset (output/ctk-lora/data + scenes.json) + notebook, đẩy lên Kaggle
  python tools/ctk-lora-kaggle.py status | pull      pull -> output/ctk-lora/out/ (lora/, test/, scenes/)
Xếp hàng: bash tools/kaggle-xep-hang.sh toon-ctk-lora output/ctk-lora/kernel   (QUEUED thì huỷ + đẩy lại, xem CLAUDE.md mục 1)
Từ khoá nhân vật: ctkti, ctksoi, ctkba, ctkme. Notebook tự dừng sinh ảnh khi quá 80 phút."""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "output" / "ctk-lora"; SLUG = "toon-ctk-lora"; DSLUG = "toon-ctk-lora-data"
STYLE = "2d cartoon illustration, bold dark outlines, flat warm colors, wacky exaggerated comedic expressions, "
NEG = "text, letters, words, watermark, signature, logo, photo, 3d render, blurry, deformed, extra limbs, extra heads, duplicate, low quality"
TEST = {
 "t1": "ctkti standing in a forest holding a wicker basket, happy, full body",
 "t2": "ctksoi standing in front of a log cabin holding a broom, tired sad face, wearing a white apron",
 "t3": "ctkba and ctkti in a cozy kitchen, ctkba pointing a finger, ctkti scared with wide eyes",
 "t4": "ctkme scolding ctkti in a kitchen, ctkme pointing a huge finger, angry",
 "t5": "ctksoi extreme close-up, eyes bulging out of his head, jaw dropped, sweat drops, shocked",
 "t6": "ctkti and ctksoi on a forest path, ctksoi leaning down with a fake sweet smile, ctkti with flat deadpan eyes",
}
NB = r'''
import json, os, subprocess, sys, time, glob, shutil
T0 = time.time()
def sh(c):
    print("$", c, flush=True); r = subprocess.run(c, shell=True); print("exit", r.returncode, round(time.time() - T0), "s", flush=True); return r.returncode
os.makedirs("/kaggle/tmp/hf", exist_ok=True)
os.environ["HF_HOME"] = "/kaggle/tmp/hf"
sh("pip install -q -U git+https://github.com/huggingface/diffusers transformers accelerate peft bitsandbytes datasets safetensors sentencepiece protobuf compel 2>&1 | tail -2")
root = os.path.dirname(glob.glob("/kaggle/input/**/metadata.jsonl", recursive=True)[0])
droot = os.path.dirname(root); print("data", root, "root", droot, flush=True)
sh("wget -q -O /kaggle/tmp/train.py https://raw.githubusercontent.com/huggingface/diffusers/main/examples/dreambooth/train_dreambooth_lora_sdxl.py")
STEPS = %(steps)d
rc = sh("cd /kaggle/tmp && accelerate launch --num_processes=1 --mixed_precision=fp16 train.py --pretrained_model_name_or_path=stabilityai/stable-diffusion-xl-base-1.0 "
        "--pretrained_vae_model_name_or_path=madebyollin/sdxl-vae-fp16-fix --dataset_name=" + root + " --caption_column=text --instance_prompt=ctk --resolution=768 "
        "--train_batch_size=1 --gradient_accumulation_steps=4 --gradient_checkpointing --use_8bit_adam --learning_rate=1e-4 --lr_scheduler=constant --lr_warmup_steps=0 "
        "--max_train_steps=%%d --rank=32 --mixed_precision=fp16 --seed=0 --checkpointing_steps=500 --output_dir=/kaggle/working/lora 2>&1 | tail -40" %% STEPS)
if not os.path.exists("/kaggle/working/lora/pytorch_lora_weights.safetensors"): print("HUẤN LUYỆN LỖI", flush=True); sys.exit(2)
print("TRAIN DONE", round(time.time() - T0), "s", flush=True)
import torch
from diffusers import StableDiffusionXLPipeline, AutoencoderKL, EulerAncestralDiscreteScheduler
vae = AutoencoderKL.from_pretrained("madebyollin/sdxl-vae-fp16-fix", torch_dtype=torch.float16)
pipe = StableDiffusionXLPipeline.from_pretrained("stabilityai/stable-diffusion-xl-base-1.0", vae=vae, torch_dtype=torch.float16, variant="fp16").to("cuda")
pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
pipe.load_lora_weights("/kaggle/working/lora")
JOB = json.load(open(droot + "/job.json")); STYLE = JOB["style"]; NEG = JOB["neg"]
from compel import Compel, ReturnedEmbeddingsType
cp = Compel(tokenizer=[pipe.tokenizer, pipe.tokenizer_2], text_encoder=[pipe.text_encoder, pipe.text_encoder_2],
            returned_embeddings_type=ReturnedEmbeddingsType.PENULTIMATE_HIDDEN_STATES_NON_NORMALIZED, requires_pooled=[False, True])
def gen(p, seed, w=1344, h=768):
    g = torch.Generator("cuda").manual_seed(seed)
    try:
        c, cpool = cp(STYLE + p); n, npool = cp(NEG); c, n = cp.pad_conditioning_tensors_to_same_length([c, n])
        return pipe(prompt_embeds=c, pooled_prompt_embeds=cpool, negative_prompt_embeds=n, negative_pooled_prompt_embeds=npool, width=w, height=h, num_inference_steps=28, guidance_scale=6.0, generator=g).images[0]
    except Exception as e:
        print("compel lỗi, dùng prompt thường:", repr(e)[:150], flush=True)
        return pipe(prompt=STYLE + p, negative_prompt=NEG, width=w, height=h, num_inference_steps=28, guidance_scale=6.0, generator=g).images[0]
os.makedirs("/kaggle/working/test", exist_ok=True); os.makedirs("/kaggle/working/scenes", exist_ok=True)
for k, p in JOB["test"].items():
    gen(p, 1).save(f"/kaggle/working/test/{k}.png"); print("test", k, round(time.time() - T0), "s", flush=True)
for k, p in JOB["scenes"].items():
    if time.time() - T0 > 80 * 60: print("QUÁ GIỜ, dừng", flush=True); break
    gen(p, 11).save(f"/kaggle/working/scenes/{k}.png"); print("scene", k, round(time.time() - T0), "s", flush=True)
print("ALL DONE", round(time.time() - T0), "s", flush=True)
'''

def kg(*a):
    r = subprocess.run(["kaggle", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}); return (r.stdout or "") + (r.stderr or "")
def user():
    m = re.search(r"username:\s*(\S+)", kg("config", "view"))
    if not m: sys.exit("Chưa đăng nhập Kaggle: kaggle auth login")
    return m.group(1)

def scenes():
    s = json.loads((ROOT / "episodes/chuyen-toi-ke/ep01/spec.json").read_text(encoding="utf-8")); D = {c["id"]: c["desc_en"] for c in s["characters"]}
    out = {}
    for im in s["images"]:
        p = im["prompt"]
        p = p.replace(D["soi"] + ", wearing a white kitchen apron", "ctksoi wearing a white kitchen apron")
        for k, t in (("soi", "ctksoi"), ("ti", "ctkti"), ("ba", "ctkba"), ("me", "ctkme")): p = p.replace(D[k], t)
        out[im["id"]] = p
    return out

if __name__ == "__main__":
    cmd = sys.argv[1]; owner = user()
    if cmd == "push":
        steps = int(sys.argv[2]) if len(sys.argv) > 2 else 1500
        ds = BASE / "dataset"; shutil.rmtree(ds, ignore_errors=True); (ds / "data").mkdir(parents=True)
        for f in (BASE / "data").glob("*"): shutil.copy(f, ds / "data" / f.name)
        (ds / "job.json").write_text(json.dumps({"style": STYLE, "neg": NEG, "test": TEST, "scenes": scenes()}, ensure_ascii=False), encoding="utf-8")
        (ds / "dataset-metadata.json").write_text(json.dumps({"title": DSLUG, "id": f"{owner}/{DSLUG}", "licenses": [{"name": "CC0-1.0"}]}))
        out = kg("datasets", "create", "-p", str(ds), "-r", "zip"); print(out.strip()[-300:])
        if re.search(r"already|exists|error", out, re.I): print(kg("datasets", "version", "-p", str(ds), "-m", "v", "-r", "zip").strip()[-300:])
        for _ in range(60):
            st = kg("datasets", "status", f"{owner}/{DSLUG}").strip().lower()
            if "ready" in st or "complete" in st: break
            time.sleep(6)
        k = BASE / "kernel"; shutil.rmtree(k, ignore_errors=True); k.mkdir(parents=True)
        (k / "lora.py").write_text(NB % {"steps": steps}, encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{owner}/{SLUG}", "title": SLUG, "code_file": "lora.py", "language": "python", "kernel_type": "script",
            "is_private": True, "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [f"{owner}/{DSLUG}"],
            "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=2))
        print(kg("kernels", "push", "-p", str(k))); print(f"🚀 https://www.kaggle.com/code/{owner}/{SLUG}")
    elif cmd == "status": print(kg("kernels", "status", f"{owner}/{SLUG}"))
    elif cmd == "pull":
        o = BASE / "out"; o.mkdir(parents=True, exist_ok=True); print(kg("kernels", "output", f"{owner}/{SLUG}", "-p", str(o), "-o"))
