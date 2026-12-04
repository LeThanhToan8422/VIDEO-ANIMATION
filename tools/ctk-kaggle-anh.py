"""Chuyện Tôi Kể: vẽ ảnh cảnh bằng FLUX.2 klein 4B trên Kaggle GPU, MỖI ẢNH ĐÍNH KÈM ẢNH CHUẨN các nhân vật có mặt (giữ nhân vật đồng nhất).
Quy trình (CLAUDE.md mục 1 + 2b):
  source tools/kaggle-key.sh lthkimchung
  python tools/ctk-kaggle-anh.py push ep02 [--ids I01,I05] [--seeds 2] [--slug toon-tranh-ctk]   # đẩy job (spec images[].kprompt + refs)
  bash tools/kaggle-xep-hang.sh toon-tranh-ctk output/kaggle-toon-tranh-ctk/kernel                # chạy nền: QUEUED thì huỷ + đẩy lại tới RUNNING
  python tools/ctk-kaggle-anh.py pull ep02                                                        # tải ảnh về epNN/kaggle_out/
  .venv-tts/Scripts/python tools/ctk-kaggle-anh.py check ep02                                     # máy kiểm từng ảnh (đối chiếu ảnh chuẩn) -> img/<id>.png + qa-anh.json
Ảnh không đạt: xoá ngay; lần push sau (--ids ... hoặc tự lấy các ảnh chưa đạt) bổ sung 'sua_prompt' của máy kiểm vào prompt. Kernel tự dừng sau 80 phút."""
import base64, importlib.util, io, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
SLUG = "toon-tranh-ctk"

NB = r'''
import glob, json, os, subprocess, sys, time
os.environ["HF_HOME"] = "/kaggle/tmp/hf"
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "git+https://github.com/huggingface/diffusers", "transformers", "accelerate", "safetensors", "sentencepiece", "protobuf"], check=False)
import numpy as np, torch
from PIL import Image
from diffusers import DiffusionPipeline
JOB = json.loads(%r); T0 = time.time(); LIMIT = 80 * 60; MODEL = JOB.get("model", "black-forest-labs/FLUX.2-klein-4B")
def build(dt):
    p = DiffusionPipeline.from_pretrained(MODEL, torch_dtype=dt); p.enable_model_cpu_offload(); return p
def refimg(k):
    f = glob.glob(f"/kaggle/input/**/{k}.jpg", recursive=True)[0]
    return Image.open(f).convert("RGB")
def gen(pipe, it, seed):
    kw = dict(prompt=it["p"], height=it["h"], width=it["w"], num_inference_steps=JOB.get("steps", 4), guidance_scale=JOB.get("guidance", 1.0), generator=torch.Generator("cpu").manual_seed(seed))
    if it["refs"]: kw["image"] = [refimg(k) for k in it["refs"]]
    return pipe(**kw).images[0]
dt = torch.float16; pipe = build(dt); print("model loaded", MODEL, type(pipe).__name__, round(time.time() - T0), "s", flush=True)
os.makedirs("/kaggle/working", exist_ok=True); first = True; n = 0
for name, it in JOB["items"].items():
    for seed in it["seeds"]:
        if time.time() - T0 > LIMIT: print("HẾT GIỜ (80 phút) — dừng", flush=True); sys.exit(0)
        t1 = time.time()
        try: im = gen(pipe, it, seed)
        except Exception as e: print("LỖI", name, repr(e)[:400], flush=True); continue
        if first:
            first = False
            if np.asarray(im).std() < 4:  # ảnh đen/NaN: fp16 tràn số -> bf16
                print("fp16 hỏng -> bf16", flush=True); del pipe; torch.cuda.empty_cache(); pipe = build(torch.bfloat16); im = gen(pipe, it, seed)
        im.save(f"/kaggle/working/{name}-s{seed}.png"); n += 1
        print("done", name, seed, f"{time.time() - t1:.0f}s/ảnh, tổng", round(time.time() - T0), "s", flush=True)
print("ALL DONE", n, flush=True)
'''

def kg(*a):
    r = subprocess.run(["kaggle", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"})
    return (r.stdout or "") + (r.stderr or "")

def owner():
    if os.environ.get("KAGGLE_USERNAME"): return os.environ["KAGGLE_USERNAME"]
    m = re.search(r"username:\s*(\S+)", kg("config", "view")); return m.group(1) if m else sys.exit("chưa đăng nhập Kaggle (source tools/kaggle-key.sh lthkimchung)")

def arg(name, default=None):
    a = sys.argv; return a[a.index(name) + 1] if name in a else default

def push(ep):
    global SLUG
    SLUG = arg("--slug", SLUG); me = owner()
    d = ROOT / "episodes" / "chuyen-toi-ke" / ep; spec = json.loads((d / "spec.json").read_text(encoding="utf-8"))
    ids = arg("--ids"); ids = ids.split(",") if ids else None; seeds = int(arg("--seeds", 1))
    qf = d / "qa-anh.json"; qa = json.loads(qf.read_text(encoding="utf-8")) if qf.exists() else {}
    items, need = {}, set()
    for im in spec["images"]:
        if ids and im["id"] not in ids: continue
        if not ids and (d / "img" / f"{im['id']}.png").exists() and qa.get(im["id"], {}).get("dat"): continue  # đã đạt: bỏ qua
        p = im["kprompt"] + (" Correct anatomy: every person has exactly two arms, two legs, two eyes, two hands with five fingers each; limbs clearly attached and separate; simple clear pose." if "--anat" in sys.argv else ""); fx = " ".join(qa.get(im["id"], {}).get("fix", []))
        if fx: p += " MUST FIX: " + fx
        base = int(arg("--seed", 1)) + qa.get(im["id"], {}).get("vong", 0) * 10  # mỗi vòng vẽ lại dùng seed khác
        items[im["id"]] = {"p": p, "refs": im["refs"], "w": im.get("w", 1344), "h": im.get("h", 768), "seeds": [base + i for i in range(seeds)]}
        need |= set(im["refs"])
    if not items: sys.exit("không có ảnh nào cần vẽ")
    need = {f.stem for f in (d / "nhan-vat").glob("*.png")}  # luôn đưa ĐỦ ảnh chuẩn (nhiều job chạy song song dùng chung một dataset)
    stage = ROOT / "output" / f"kaggle-{SLUG}"; k = stage / "kernel"; shutil.rmtree(k, ignore_errors=True); k.mkdir(parents=True)
    dd = stage / "refs"; shutil.rmtree(dd, ignore_errors=True); dd.mkdir(parents=True)
    for r in sorted(need):  # ảnh chuẩn -> JPG <=768 cạnh dài (nhẹ, đủ cho model)
        im = Image.open(d / "nhan-vat" / f"{r}.png").convert("RGB"); im.thumbnail((768, 768)); im.save(dd / f"{r}.jpg", quality=92)
    dsl = f"ctk-refs-{ep}"
    (dd / "dataset-metadata.json").write_text(json.dumps({"title": dsl, "id": f"{me}/{dsl}", "licenses": [{"name": "CC0-1.0"}]}), encoding="utf-8")
    out = kg("datasets", "create", "-p", str(dd), "-r", "zip"); print(out.strip()[-160:])
    if "already" in out.lower() or "exist" in out.lower() or "error" in out.lower(): print(kg("datasets", "version", "-p", str(dd), "-m", "refs", "-r", "zip").strip()[-160:])
    for _ in range(40):
        st = kg("datasets", "status", f"{me}/{dsl}").strip().lower()
        if "ready" in st or "complete" in st: break
        time.sleep(6)
    (k / "tranh.py").write_text(NB % json.dumps({"items": items, "steps": int(arg("--steps", 4)), "guidance": float(arg("--guidance", 1.0)), "model": arg("--model", "black-forest-labs/FLUX.2-klein-4B")}, ensure_ascii=False), encoding="utf-8")
    (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{me}/{SLUG}", "title": SLUG, "code_file": "tranh.py", "language": "python", "kernel_type": "script",
        "is_private": True, "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [f"{me}/{dsl}"], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=1), encoding="utf-8")
    print(f"{len(items)} ảnh × {seeds} seed; ảnh chuẩn: {sorted(need)}")
    print(kg("kernels", "push", "-p", str(k)).strip()[-200:])
    print(f"đẩy xong. Chạy nền: bash tools/kaggle-xep-hang.sh {SLUG} output/kaggle-{SLUG}/kernel")

def pull(ep):
    me = owner(); o = ROOT / "episodes" / "chuyen-toi-ke" / ep / "kaggle_out"; o.mkdir(exist_ok=True)
    print(kg("kernels", "output", f"{me}/{arg('--slug', SLUG)}", "-p", str(o), "-o").strip()[-300:])
    print(len(list(o.glob("*.png"))), "ảnh trong", o)

def check(ep):
    sp = importlib.util.spec_from_file_location("vk", ROOT / "tools" / "ctk-ve-kiem.py"); vk = importlib.util.module_from_spec(sp); sp.loader.exec_module(vk)
    d = ROOT / "episodes" / "chuyen-toi-ke" / ep; spec = json.loads((d / "spec.json").read_text(encoding="utf-8")); P = {i["id"]: i for i in spec["images"]}
    qf = d / "qa-anh.json"; qa = json.loads(qf.read_text(encoding="utf-8")) if qf.exists() else {}
    (d / "img").mkdir(exist_ok=True); o = d / "kaggle_out"; by = {}
    for f in sorted(o.glob("*-s*.png")): by.setdefault(f.name.split("-s")[0], []).append(f)
    only = arg("--ids"); only = only.split(",") if only else None
    import random, threading
    from concurrent.futures import ThreadPoolExecutor
    lock = threading.Lock()
    nghi = {}
    def work(iid, fs):  # kiểm các seed của một ảnh theo thứ tự, dừng ở seed đạt đầu tiên
        im = P[iid]; res = []; best = None
        for f in fs:
            r = vk.inspect(f, im["prompt"], [(rid, d / "nhan-vat" / f"{rid}.png") for rid in im["refs"]])
            print(f"{iid} {f.name}: {'ĐẠT' if r.get('dat') else 'LỖI'} {'; '.join(r.get('loi', []))[:200]}", flush=True)
            if r.get("dat"):  # qua cổng đầu -> soi thêm từng mặt/tay phóng to (máy lite hay báo nhầm => CHỈ ghi nghi vấn, không loại; Claude xem bằng mắt)
                ok, loi = vk.inspect_detail(f)
                print(f"{iid} {f.name}: chi tiết mắt/tay: {'ỔN' if ok else 'NGHI ' + '; '.join(loi)[:200]}", flush=True)
                if not ok: nghi[iid] = loi
            res.append(r)
            if r.get("dat"): best = f; break
        with lock:
            if best:
                qa[iid] = {"dat": True, "loi": [], "file": best.name, "nghi": nghi.get(iid, [])}; shutil.copy(best, d / "img" / f"{iid}.png")
            else:
                q = qa.setdefault(iid, {"fix": []}); q["dat"] = False; q["loi"] = res[-1].get("loi", []); q["vong"] = q.get("vong", 0) + 1
                for r in res:
                    if r.get("sua_prompt") and r["sua_prompt"] not in q.setdefault("fix", []): q["fix"].append(r["sua_prompt"])
            for f in fs: f.unlink()  # đã xử lý -> xoá (bản đạt đã nằm ở img/)
            qf.write_text(json.dumps(qa, ensure_ascii=False, indent=1), encoding="utf-8")
    jobs = [(iid, fs) for iid, fs in sorted(by.items()) if not only or iid in only]
    with ThreadPoolExecutor(max_workers=int(arg("--threads", 6))) as ex: list(ex.map(lambda x: work(*x), jobs))
    ok = [i for i in P if qa.get(i, {}).get("dat")]; print(f"đạt {len(ok)}/{len(P)}; chưa đạt: {[i for i in P if i not in ok][:40]}")

if __name__ == "__main__":
    c = sys.argv[1]; {"push": push, "pull": pull, "check": check}[c](sys.argv[2])
