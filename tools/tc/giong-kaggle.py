"""TÀI CHÍNH: đọc lời thuyết minh bằng giọng preset "Hải Đăng" của VieNeu v3 Turbo trên GPU Kaggle (không huấn luyện, không LoRA).
  python tools/tc/giong-kaggle.py push <loi.json>      # đẩy kernel (rồi chạy tools/kaggle-xep-hang.sh theo CLAUDE.md mục 1)
  python tools/tc/giong-kaggle.py status | pull <thư-mục-ra>
Cần: source tools/kaggle-key.sh moi (hoặc KAGGLE_API_TOKEN). Ra: <thư-mục-ra>/voice/<ID>.wav (48 kHz)."""
import json, os, re, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent.parent; STAGE = ROOT / "output" / "tai-chinh" / "kaggle-giong"; SLUG = "tc-giong-haidang"; VOICE = "Hải Đăng"
NB = r'''
import os, subprocess, sys, time, json, glob
T0 = time.time()
def sh(c): print("$", c, flush=True); r = subprocess.run(c, shell=True); print("exit", r.returncode, round(time.time()-T0), "s", flush=True); return r.returncode
os.environ["HF_HOME"] = "/kaggle/tmp/hf"
sh("pip install -q vieneu 2>&1 | tail -2")
import soundfile as sf
from vieneu import Vieneu
lines = json.load(open(glob.glob("/kaggle/working/loi.json")[0], encoding="utf-8"))
tts = Vieneu(mode="v3turbo")
print([v for v in tts.list_preset_voices()], flush=True)
os.makedirs("/kaggle/working/voice", exist_ok=True)
for l in lines:
    for tr in range(3):
        try:
            a = tts.infer(l.get("say", l["text"]), voice="Hải Đăng"); tts.save(a, "/kaggle/working/voice/%s.wav" % l["id"]); print("ok", l["id"], round(len(a)/48000, 2), "s", flush=True); break
        except Exception as e: print("lỗi", l["id"], repr(e)[:200], flush=True)
print("ALL DONE", round(time.time()-T0), "s", flush=True)
'''
def kg(*a):
    r = subprocess.run(["kaggle", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}); return (r.stdout or "") + (r.stderr or "")
def user(): return re.search(r"username:\s*(\S+)", kg("config", "view")).group(1)
if __name__ == "__main__":
    cmd = sys.argv[1]; owner = user()
    if cmd == "push":
        k = STAGE / "kernel"; k.mkdir(parents=True, exist_ok=True); lines = Path(sys.argv[2]).read_text(encoding="utf-8")
        # lời nhúng thẳng vào mã (kernel script không có dataset): ghi ra /kaggle/working/loi.json
        (k / "giong.py").write_text('open("/kaggle/working/loi.json","w",encoding="utf-8").write(%r)\n' % lines + NB, encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{owner}/{SLUG}", "title": SLUG, "code_file": "giong.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=2))
        print(kg("kernels", "push", "-p", str(k)).strip()[-300:])
    elif cmd == "status": print(kg("kernels", "status", f"{owner}/{SLUG}").strip())
    elif cmd == "pull": out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); print(kg("kernels", "output", f"{owner}/{SLUG}", "-p", str(out), "-o")[-300:])
