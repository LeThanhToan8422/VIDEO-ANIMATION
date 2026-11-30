"""Đọc cả một tập bằng giọng LoRA (đã huấn luyện) trên GPU Kaggle — không bị giới hạn hạn mức Gemini.
  python tools/lora-tts-kaggle.py push <tập> [<tập2> <tập3> ...] [--adapter output/lora-poc/ket-qua/adapter] [--ref clip.wav]   # NHIỀU TẬP TRONG MỘT JOB
  python tools/lora-tts-kaggle.py status | pull <tập> [<tập2> ...]   # pull → tự chia về episodes/<tập>/voice/001.wav ... (rồi chạy cat-lang.py + tong-cau.py từng tập)
Lời đọc lấy từ script.txt (bỏ dấu * nhấn giọng). Mỗi câu đọc riêng. Giọng = LoRA làm từ giọng kênh (Gemini); khác nhân vật bằng tong-cau.py."""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
STAGE = ROOT / "output" / "kaggle-lora-tts"; SLUG = "toon-lora-tts"; DSLUG = "toon-lora-adapter"

NB = r'''
import os, subprocess, sys, time, glob, shutil, json
T0 = time.time()
def sh(cmd):
    print("$", cmd, flush=True); r = subprocess.run(cmd, shell=True); print("exit", r.returncode, round(time.time()-T0), "s", flush=True); return r.returncode
os.environ["HF_HOME"] = "/kaggle/tmp/hf"
sh("git clone --depth 1 https://github.com/pnnbao97/VieNeu-TTS.git /kaggle/tmp/v")
sh("cd /kaggle/tmp/v && pip install -q -e . 2>&1 | tail -2")
sh("pip install -q peft pyarrow accelerate safetensors sentencepiece tiktoken protobuf 2>&1 | tail -2")
sh("pip uninstall -y torchao 2>&1 | tail -1")
d = glob.glob("/kaggle/input/**/lines.json", recursive=True)[0].rsplit("/", 1)[0]
ad = "/kaggle/tmp/v/finetune/output/poc/adapter"; os.makedirs(ad, exist_ok=True); shutil.copytree(d + "/adapter", ad, dirs_exist_ok=True)
ref = glob.glob(d + "/ref.wav")[0]; shutil.copy(ref, "/kaggle/tmp/v/finetune/ref.wav")
out = "/kaggle/tmp/v/finetune/output/poc/merged"
if sh(f"cd /kaggle/tmp/v && python finetune/merge_lora.py --adapter {ad} --out {out} 2>&1 | tail -5"): sys.exit(1)
sh(f"cd /kaggle/tmp/v && python finetune/make_voice.py --audio finetune/ref.wav --name GiongKe3 --description 'giong kenh' --gender male --default --out {out}")
code = """
import json, soundfile as sf, os, sys, time
from vieneu import Vieneu
tts = Vieneu(mode="v3turbo", backbone_repo="%s")
lines = json.load(open("%s/lines.json", encoding="utf-8"))
for l in lines:
    os.makedirs("/kaggle/working/voice/" + l["ep"], exist_ok=True)
    for tr in range(3):
        try:
            a = tts.infer(l["text"], voice="GiongKe3"); tts.save(a, "/kaggle/working/voice/{}/{:03d}.wav".format(l["ep"], l["idx"])); print("ok", l["ep"], l["idx"], flush=True); break
        except Exception as e: print("lỗi", l["ep"], l["idx"], repr(e)[:150], flush=True)
""" % (out, d)
open("/kaggle/tmp/gen.py", "w").write(code)
sh("cd /kaggle/tmp/v && python /kaggle/tmp/gen.py")
print("ALL DONE", round(time.time()-T0), "s", flush=True)
'''

def kg(*a):
    r = subprocess.run(["kaggle", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}); return (r.stdout or "") + (r.stderr or "")
def user(): return re.search(r"username:\s*(\S+)", kg("config", "view")).group(1)

if __name__ == "__main__":
    cmd = sys.argv[1]; owner = user()
    if cmd == "push":
        args = [x for x in sys.argv[2:]]; eps = []
        while args and not args[0].startswith("--"): eps.append(args.pop(0))
        opt = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
        adapter = Path(opt("--adapter", str(ROOT / "output/lora-poc/ket-qua/adapter"))); ref = Path(opt("--ref", str(ROOT / "output/lora-poc/dataset/raw_audio/thu4-004.wav")))
        dd = STAGE / "data"; shutil.rmtree(dd, ignore_errors=True); dd.mkdir(parents=True); shutil.copytree(adapter, dd / "adapter"); shutil.copy(ref, dd / "ref.wav")
        lines = []
        for ep in eps:
            tmp = dd / "_l.json"; subprocess.run(["node", str(ROOT / "tools" / "xuat-cau-thoai.mjs"), ep, str(tmp)], check=True, cwd=ROOT, capture_output=True)
            lines += [{"ep": ep, "idx": l["idx"], "text": re.sub(r"\*", "", l["text"]).strip()} for l in json.loads(tmp.read_text(encoding="utf-8"))]; tmp.unlink()
            if not any(l["ep"] == ep for l in lines):   # kịch bản KHÔNG theo cú pháp engine cũ (vd. 'Cao bồi Tex'): tách thẳng các dòng `vai (thông số): lời` — cùng quy ước với tong-cau.py
                for i, ln in enumerate([x for x in (ROOT / "episodes" / ep / "script.txt").read_text(encoding="utf-8").splitlines() if re.match(r"^[a-z0-9_]+ *(\(.*?\))? *:", x)], 1):
                    lines.append({"ep": ep, "idx": i, "text": re.sub(r"\*", "", ln.split(":", 1)[1]).strip()})
        (dd / "lines.json").write_text(json.dumps(lines, ensure_ascii=False), encoding="utf-8"); print(len(lines), "câu của", eps)
        (dd / "dataset-metadata.json").write_text(json.dumps({"title": DSLUG, "id": f"{owner}/{DSLUG}", "licenses": [{"name": "other"}]}))
        o = kg("datasets", "create", "-p", str(dd), "-r", "zip"); print(o.strip()[-100:])
        if re.search(r"already|exists|error", o, re.I): print(kg("datasets", "version", "-p", str(dd), "-m", "v", "-r", "zip").strip()[-100:])
        for _ in range(40):
            st = kg("datasets", "status", f"{owner}/{DSLUG}").strip().lower()
            if "ready" in st or "complete" in st: break
            time.sleep(6)
        k = STAGE / "kernel"; shutil.rmtree(k, ignore_errors=True); k.mkdir(parents=True); (k / "tts.py").write_text(NB, encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{owner}/{SLUG}", "title": SLUG, "code_file": "tts.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [f"{owner}/{DSLUG}"], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=2))
        print(kg("kernels", "push", "-p", str(k)).strip()[-200:])
    elif cmd == "status": print(kg("kernels", "status", f"{owner}/{SLUG}").strip())
    elif cmd == "pull":
        eps = [x for x in sys.argv[2:] if not x.startswith("--")]; tmp = STAGE / "out"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
        print(kg("kernels", "output", f"{owner}/{SLUG}", "-p", str(tmp), "-o")[-200:])
        for ep in eps or [d.name for d in (tmp / "voice").iterdir() if d.is_dir()]:
            dst = ROOT / "episodes" / ep / "voice"; dst.mkdir(parents=True, exist_ok=True); n = 0
            for f in sorted((tmp / "voice" / ep).glob("*.wav")): shutil.copy2(f, dst / f.name); n += 1
            print(ep, n, "file giọng ->", dst)
