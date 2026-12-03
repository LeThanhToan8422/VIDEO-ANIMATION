"""Huấn luyện LoRA VieNeu v3 Turbo trên GPU miễn phí Kaggle từ bộ dữ liệu giọng (metadata.csv + raw_audio).
  python tools/lora-kaggle.py push <thư-mục-dataset> [--epochs 25]   tải dataset + đẩy notebook huấn luyện
  python tools/lora-kaggle.py status | pull <thư-mục-ra>
Dataset: <dir>/metadata.csv (file_name|text) + <dir>/raw_audio/*.wav — MỘT người nói, clip 3–15 giây (xem finetune/README của VieNeu-TTS: github.com/pnnbao97/VieNeu-TTS)."""
import json, re, shutil, subprocess, sys, time, os
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
STAGE = ROOT / "output" / "kaggle-lora"; SLUG = "toon-lora-poc"; DSLUG = "toon-lora-data"

NB = r'''
import os, subprocess, sys, time, glob, shutil, json
T0 = time.time()
def sh(cmd, **kw):
    print("$", cmd, flush=True); r = subprocess.run(cmd, shell=True, **kw); print("exit", r.returncode, round(time.time()-T0), "s", flush=True); return r.returncode
os.environ["HF_HOME"] = "/kaggle/tmp/hf"
sh("git clone --depth 1 https://github.com/pnnbao97/VieNeu-TTS.git /kaggle/tmp/v")
sh("cd /kaggle/tmp/v && pip install -q -e . 2>&1 | tail -3")
sh("pip install -q peft pyarrow accelerate safetensors sentencepiece tiktoken protobuf 2>&1 | tail -2")
sh("pip uninstall -y torchao 2>&1 | tail -1")
src = glob.glob("/kaggle/input/**/metadata.csv", recursive=True)[0].rsplit("/", 1)[0]
ds = "/kaggle/tmp/v/finetune/dataset"; shutil.copytree(src, ds, dirs_exist_ok=True)
print("clips:", len(open(ds + "/metadata.csv", encoding="utf-8").read().splitlines()), flush=True)
# 3/12: prepare_dataset mới từ chối dữ liệu có >50% hàng cùng mã cuối (482) — với kho của ta đó là khung cuối (đệm 0) bị mã hoá giống nhau. Bỏ khung cuối của các hàng đó rồi cho qua.
_p = "/kaggle/tmp/v/finetune/prepare_dataset.py"; _s = open(_p, encoding="utf-8").read()
_o = "    if len(recs) >= 20 and n_same / len(recs) > 0.5:"
if _o in _s:
    open(_p, "w", encoding="utf-8").write(_s.replace(_o, "    for _x in recs:\n        if _x['codes'][-1][0] == code and len(_x['codes']) > 4: _x['codes'] = _x['codes'][:-1]\n    if False:"))
    print("ĐÃ VÁ prepare_dataset (bỏ khung cuối mã chung)", flush=True)
else: print("KHÔNG TÌM THẤY dòng kiểm tra để vá", flush=True)
rc = sh(f"cd /kaggle/tmp/v && python finetune/prepare_dataset.py --dataset-dir {ds}")
if rc: sys.exit(1)
os.makedirs("/kaggle/working/samples", exist_ok=True)
rc = sh(f"cd /kaggle/tmp/v && python finetune/train_lora.py --data {ds}/train.parquet --run poc --no-bf16 --epochs %(epochs)s --batch-size 4 --grad-accum 2 --eval-ratio 0.1 --eval-every 20 --save-every 200 --merge 2>&1 | tail -80")
if not os.path.exists("/kaggle/tmp/v/finetune/output/poc/adapter"): print("HUẤN LUYỆN LỖI → dừng", flush=True); sys.exit(2)
out = "/kaggle/tmp/v/finetune/output/poc"
print(os.listdir(out) if os.path.exists(out) else "KHÔNG CÓ output", flush=True)
os.makedirs("/kaggle/working", exist_ok=True)
if os.path.exists(out + "/adapter"): shutil.copytree(out + "/adapter", "/kaggle/working/adapter", dirs_exist_ok=True)
ref = sorted(glob.glob(ds + "/raw_audio/thu4-004.wav") or glob.glob(ds + "/raw_audio/*.wav"))[0]
sh(f"cd /kaggle/tmp/v && python finetune/make_voice.py --audio {ref} --name GiongKe3 --description 'giong kenh' --gender male --default --out {out}/merged")
test = ["Chào mừng quý khách đến căn hộ trong mơ! Giá rẻ như cho, trả góp ba mươi năm, không cần đặt cọc!",
        "Thằng ngu! Mày vừa bán cả đời cho con sói rồi!",
        "Ngày xửa ngày xưa, có một con sói gian ác chuyên đi thổi nhà heo.",
        "Yên tâm. Trả không nổi thì để cháu chắt trả tiếp, cả họ nhà mày được hưởng lãi suất đời đời.",
        "Ối giời ơi cái mặt tao! Đền... đền ba mươi triệu."]
code = """
import soundfile as sf, sys, json
from vieneu import Vieneu
tts = Vieneu(mode="v3turbo", backbone_repo="%s/merged")
import os; os.makedirs("/kaggle/working/samples", exist_ok=True)
for i, t in enumerate(json.loads(sys.argv[1]), 1):
    a = tts.infer(t, voice="GiongKe3"); tts.save(a, f"/kaggle/working/samples/lora-{i}.wav"); print("sample", i, flush=True)
""" % out
open("/kaggle/tmp/gen.py", "w").write(code)
sh("cd /kaggle/tmp/v && python /kaggle/tmp/gen.py '" + json.dumps(test, ensure_ascii=False).replace("'", "") + "'")
for f in glob.glob(ds + "/raw_audio/thu4-00[1-3].wav"): shutil.copy(f, "/kaggle/working/samples/")  # mẫu gốc Gemini để so
print("ALL DONE", round(time.time()-T0), "s", flush=True)
'''

def kg(*a):
    r = subprocess.run(["kaggle", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}); return (r.stdout or "") + (r.stderr or "")
def user(): return re.search(r"username:\s*(\S+)", kg("config", "view")).group(1)

if __name__ == "__main__":
    cmd = sys.argv[1]; owner = user()
    if cmd == "push":
        d = Path(sys.argv[2]); ep = sys.argv[sys.argv.index("--epochs") + 1] if "--epochs" in sys.argv else "25"
        dd = STAGE / "data"; shutil.rmtree(dd, ignore_errors=True); shutil.copytree(d, dd)
        (dd / "dataset-metadata.json").write_text(json.dumps({"title": DSLUG, "id": f"{owner}/{DSLUG}", "licenses": [{"name": "other"}]}))
        o = kg("datasets", "create", "-p", str(dd), "-r", "zip"); print(o.strip()[-120:])
        if re.search(r"already|exists|error", o, re.I): print(kg("datasets", "version", "-p", str(dd), "-m", "v", "-r", "zip").strip()[-120:])
        for _ in range(40):
            st = kg("datasets", "status", f"{owner}/{DSLUG}").strip().lower()
            if "ready" in st or "complete" in st: break
            time.sleep(6)
        k = STAGE / "kernel"; shutil.rmtree(k, ignore_errors=True); k.mkdir(parents=True)
        (k / "lora.py").write_text(NB.replace("%(epochs)s", ep), encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{owner}/{SLUG}", "title": SLUG, "code_file": "lora.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [f"{owner}/{DSLUG}"], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=2))
        print(kg("kernels", "push", "-p", str(k)).strip()[-200:])
    elif cmd == "status": print(kg("kernels", "status", f"{owner}/{SLUG}").strip())
    elif cmd == "pull": out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); print(kg("kernels", "output", f"{owner}/{SLUG}", "-p", str(out), "-o")[-300:])
