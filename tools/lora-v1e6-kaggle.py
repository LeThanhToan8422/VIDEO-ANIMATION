"""Đọc lời thoại một tập bằng LoRA VieNeu v3 Turbo đã huấn luyện ở D:/Projects/Lora-Vieneu (adapter train_v1_e6_out/adapter, giọng GiongKe3 tạo từ cx_binh-thuong_01.wav).
KHÔNG huấn luyện lại: chỉ nạp adapter -> merge -> make_voice -> infer từng câu (đúng cách kernel train_v1_e6 đã làm cho 8 câu mẫu).
  source tools/kaggle-key.sh lthkimchung; python tools/lora-v1e6-kaggle.py push ep03 | status | pull ep03
Xếp hàng: bash tools/kaggle-xep-hang.sh toon-lora-v1e6-ep output/kaggle-lora-v1e6/kernel
Ra: episodes/chuyen-toi-ke/<tập>/voice_lora_v1e6_raw/voice/<id>.wav (MỘT giọng kênh, chưa đổi tông theo vai; đổi tông bằng ctk-lora-hau-ky.py)"""
import importlib.util, json, re, shutil, sys, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
s = importlib.util.spec_from_file_location("lk", ROOT / "tools" / "lora-kaggle.py"); lk = importlib.util.module_from_spec(s); s.loader.exec_module(lk)
SLUG = "toon-lora-v1e6-ep"; DSLUG = "toon-lora-v1e6"; STAGE = ROOT / "output" / "kaggle-lora-v1e6"
LPROJ = Path("D:/Projects/Lora-Vieneu"); ADAPTER = LPROJ / "train_v1_e6_out" / "adapter"; REF = LPROJ / "dataset" / "train_v1" / "raw_audio" / "cx_binh-thuong_01.wav"
CODE = r'''
import os, subprocess, sys, time, glob, shutil, json
T0 = time.time(); LINES = json.loads(%LINES%)
def sh(cmd, **kw):
    print("$", cmd[:150], flush=True); r = subprocess.run(cmd, shell=True, **kw); print("exit", r.returncode, round(time.time() - T0), "s", flush=True); return r.returncode
os.environ["HF_HOME"] = "/kaggle/tmp/hf"
sh("git clone --depth 1 https://github.com/pnnbao97/VieNeu-TTS.git /kaggle/tmp/v")
sh("cd /kaggle/tmp/v && pip install -q -e . 2>&1 | tail -3")
sh("pip install -q peft pyarrow accelerate safetensors sentencepiece tiktoken protobuf 2>&1 | tail -2")
sh("pip uninstall -y torchao 2>&1 | tail -1")
ad = os.path.dirname(glob.glob("/kaggle/input/**/adapter_config.json", recursive=True)[0]); ref = glob.glob("/kaggle/input/**/cx_binh-thuong_01.wav", recursive=True)[0]
W = "/kaggle/tmp/v/finetune/work"; os.makedirs(W, exist_ok=True); shutil.copytree(ad, W + "/adapter", dirs_exist_ok=True); shutil.copy(ref, W + "/ref.wav")   # safe_path: phải nằm trong /kaggle/tmp/v
ad = W + "/adapter"; ref = W + "/ref.wav"; out = W + "/merged"
print("adapter", ad, "ref", ref, flush=True)
rc = sh(f"cd /kaggle/tmp/v && python finetune/merge_lora.py --adapter {ad} --out {out} 2>&1 | tail -5")
rc = sh(f"cd /kaggle/tmp/v && python finetune/make_voice.py --audio {ref} --name GiongKe3 --description 'giong kenh' --gender male --default --out {out} 2>&1 | tail -3")
code = """
import soundfile as sf, sys, json, os, re, time
from vieneu import Vieneu
tts = Vieneu(mode="v3turbo", backbone_repo="%s")
os.makedirs("/kaggle/working/voice", exist_ok=True); G0 = time.time()
for l in json.loads(open("/kaggle/tmp/lines.json", encoding="utf-8").read()):
    if time.time() - G0 > 55 * 60: print("QUA GIO", flush=True); break
    t = re.sub(r"\\s+", " ", l["text"].replace("*", "")).strip()
    try: a = tts.infer(t, voice="GiongKe3"); tts.save(a, "/kaggle/working/voice/%%s.wav" %% l["id"]); print("ok", l["id"], flush=True)
    except Exception as e: print("loi", l["id"], repr(e)[:150], flush=True)
""" % out
open("/kaggle/tmp/lines.json", "w", encoding="utf-8").write(json.dumps(LINES, ensure_ascii=False)); open("/kaggle/tmp/gen.py", "w", encoding="utf-8").write(code)
sh("cd /kaggle/tmp/v && python /kaggle/tmp/gen.py")
print("ALL DONE", round(time.time() - T0), "s", flush=True)
'''
if __name__ == "__main__":
    cmd = sys.argv[1]; ep = sys.argv[2] if len(sys.argv) > 2 else "ep03"; owner = lk.user(); D = ROOT / "episodes" / "chuyen-toi-ke" / ep
    if cmd == "push":
        spec = json.loads((D / "spec.json").read_text(encoding="utf-8")); lines = [{"id": l["id"], "text": l["text"]} for l in spec["lines"]]
        if "--retry" in sys.argv:   # chỉ các câu trong lam_lai_v1e6.json, mỗi câu N bản (id_k) để chọn bản khớp nhất bằng Whisper
            ids = set(json.loads((D / "lam_lai_v1e6.json").read_text(encoding="utf-8"))); N = int(sys.argv[sys.argv.index("--retry") + 1]) if sys.argv[-1].isdigit() else 4
            lines = [{"id": f"{l['id']}_{k}", "text": l["text"]} for l in lines if l["id"] in ids for k in range(1, N + 1)]; print(len(lines), "bản")
        dd = STAGE / "data"; shutil.rmtree(dd, ignore_errors=True); (dd / "adapter").mkdir(parents=True)
        for f in ADAPTER.iterdir(): shutil.copy(f, dd / "adapter" / f.name)
        shutil.copy(REF, dd / "cx_binh-thuong_01.wav")
        (dd / "dataset-metadata.json").write_text(json.dumps({"title": DSLUG, "id": f"{owner}/{DSLUG}", "licenses": [{"name": "other"}]}))
        o = lk.kg("datasets", "create", "-p", str(dd), "-r", "zip"); print(o.strip()[-160:])
        if re.search(r"already|exists|error", o, re.I): print(lk.kg("datasets", "version", "-p", str(dd), "-m", "v1e6", "-r", "zip").strip()[-160:])
        for _ in range(60):
            st = lk.kg("datasets", "status", f"{owner}/{DSLUG}").strip().lower()
            if "ready" in st or "complete" in st: break
            time.sleep(6)
        k = STAGE / "kernel"; shutil.rmtree(k, ignore_errors=True); k.mkdir(parents=True)
        (k / "gen.py").write_text(CODE.replace("%LINES%", repr(json.dumps(lines, ensure_ascii=False))), encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{owner}/{SLUG}", "title": SLUG, "code_file": "gen.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [f"{owner}/{DSLUG}"], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=2))
        print(lk.kg("kernels", "push", "-p", str(k)).strip()[-200:])
    elif cmd == "pull-retry": o = D / "voice_lora_v1e6_retry_raw"; o.mkdir(parents=True, exist_ok=True); print(lk.kg("kernels", "output", f"{owner}/{SLUG}", "-p", str(o), "-o")[-300:])
    elif cmd == "status": print(lk.kg("kernels", "status", f"{owner}/{SLUG}").strip())
    elif cmd == "pull": o = D / "voice_lora_v1e6_raw"; o.mkdir(parents=True, exist_ok=True); print(lk.kg("kernels", "output", f"{owner}/{SLUG}", "-p", str(o), "-o")[-300:])
