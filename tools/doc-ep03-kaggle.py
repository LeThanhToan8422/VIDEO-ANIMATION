"""Đọc lời thoại tập 3 bằng VieNeu v3 Turbo (giọng dựng sẵn theo vai) trên Kaggle, mỗi câu 1 bản (Main = Hải Đăng) (k1..k3) để chọn bản khớp nhất.
  source tools/kaggle-key.sh lthkimchung; python tools/doc-ep03-kaggle.py push
  bash tools/kaggle-xep-hang.sh toon-doc-ep03 output/kaggle-toon-doc-ep03/kernel
  PYTHONUTF8=1 python tools/doc-ep03-kaggle.py pull       # -> episodes/ep03/voice_raw/<id>_k<n>.wav"""
import json, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SLUG = "toon-doc-ep03"; D = ROOT / "episodes" / "ep03"
VOICE = {"dan": "Hải Đăng", "main": "Hải Đăng", "crush": "Trúc Ly", "bestie": "Thùy Dung", "rival": "Đoan Trang", "side": "Thục Đoan", "gamer": "Mỹ Duyên", "tn-main": "Hải Đăng", "tn-crush": "Trúc Ly", "tn-bestie": "Thùy Dung", "tn-rival": "Đoan Trang", "tn-side": "Thục Đoan", "tn-gamer": "Mỹ Duyên"}
TAKES = 1
KERNEL = r'''
import os, subprocess, sys, time, json, re
T0 = time.time(); LINES = json.loads(%LINES%); VOICE = json.loads(%VOICE%); TAKES = %TAKES%
def sh(c):
    print("$", c[:140], flush=True); r = subprocess.run(c, shell=True); print("exit", r.returncode, round(time.time() - T0), "s", flush=True)
os.environ["HF_HOME"] = "/kaggle/tmp/hf"
sh("git clone --depth 1 https://github.com/pnnbao97/VieNeu-TTS.git /kaggle/tmp/v")
sh("cd /kaggle/tmp/v && pip install -q -e . 2>&1 | tail -3")
sh("pip uninstall -y torchao 2>&1 | tail -1")
open("/kaggle/tmp/l.json", "w", encoding="utf-8").write(json.dumps({"lines": LINES, "voice": VOICE, "takes": TAKES}, ensure_ascii=False))
code = """
import json, os, time
from vieneu import Vieneu
J = json.load(open('/kaggle/tmp/l.json', encoding='utf-8')); G0 = time.time()
tts = Vieneu(mode='v3turbo'); os.makedirs('/kaggle/working/voice', exist_ok=True)
for k in range(1, J['takes'] + 1):
    for l in J['lines']:
        if time.time() - G0 > 65 * 60: print('QUA GIO', flush=True); raise SystemExit
        try:
            a = tts.infer(l['text'], voice=J['voice'][l['role']]); tts.save(a, '/kaggle/working/voice/%s_k%d.wav' % (l['id'], k)); print('ok', l['id'], k, flush=True)
        except Exception as e: print('loi', l['id'], k, repr(e)[:200], flush=True)
"""
open("/kaggle/tmp/g.py", "w", encoding="utf-8").write(code)
sh("cd /kaggle/tmp/v && python /kaggle/tmp/g.py")
print("ALL DONE", round(time.time() - T0), "s", flush=True)
'''
def lines():
    out = []
    for l in (D / "thoai.txt").read_text(encoding="utf-8").splitlines():
        if l.strip() and not l.startswith("#"):
            i, r, t = l.split("|", 2); out.append({"id": i, "role": r, "text": t.strip()})
    return out
if __name__ == "__main__":
    cmd = sys.argv[1]; me = "lthkimchung"
    if cmd == "push":
        L = lines(); print(len(L), "câu x", TAKES, "bản")
        k = ROOT / "output" / f"kaggle-{SLUG}" / "kernel"; shutil.rmtree(k.parent, ignore_errors=True); k.mkdir(parents=True)
        src = KERNEL.replace("%LINES%", repr(json.dumps(L, ensure_ascii=False))).replace("%VOICE%", repr(json.dumps(VOICE, ensure_ascii=False))).replace("%TAKES%", str(TAKES))
        compile(src, "ve.py", "exec"); (k / "ve.py").write_text(src, encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{me}/{SLUG}", "title": SLUG, "code_file": "ve.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=1), encoding="utf-8")
        print(subprocess.run(["kaggle", "kernels", "push", "-p", str(k)], capture_output=True, text=True).stdout[-300:])
    elif cmd == "pull":
        o = D / "voice_raw_tmp"; o.mkdir(parents=True, exist_ok=True)
        subprocess.run(["kaggle", "kernels", "output", f"{me}/{SLUG}", "-p", str(o), "-o"], capture_output=True)
        dst = D / "voice_raw"; dst.mkdir(exist_ok=True)
        for f in (o / "voice").glob("*.wav"): shutil.move(str(f), dst / f.name)
        print(len(list(dst.glob("*.wav"))), "wav ->", dst)
