"""Thử các giọng có sẵn của VieNeu v3 Turbo cho 4 vai tập 2 (Rival, Side, Gamer) trên Kaggle.
  source tools/kaggle-key.sh lthkimchung; python tools/thu-giong-ep01.py push
  bash tools/kaggle-xep-hang.sh toon-thu-giong output/kaggle-toon-thu-giong/kernel
  python tools/thu-giong-ep01.py pull nhan-vat-moi/../output/thu-giong     # file <vai>__<giong>.wav"""
import json, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SLUG = "toon-thu-giong2"
F = ["Mai Anh", "Ngọc Huyền", "Ngọc Trân", "Ngọc Linh", "Đoan Trang", "Thục Đoan", "Mỹ Duyên", "Quỳnh Anh", "Kim Thanh"]
CAND = {"rival": F, "side": F, "gamer": F}
LINES = {
 "rival": "Ồ, đông vui nhỉ. Đừng có nhìn tôi như thế. Cậu đang cười tôi đấy à?! Ngoài trời đang mưa! Đồ điên.",
 "side": "Chào mọi người! Mình có mang bánh đến đây. Cậu còn chưa ăn mà? Sao cậu biết?!",
 "gamer": "Ai muốn chơi game không? Tôi vừa tải một trò mới. Sao cậu biết?! Tôi chưa nói gì về lịch sử chơi game!",
}
KERNEL = r'''
import os, subprocess, sys, time, json, re
T0 = time.time(); CAND = json.loads(%CAND%); LINES = json.loads(%LINES%)
def sh(c):
    print("$", c[:140], flush=True); r = subprocess.run(c, shell=True); print("exit", r.returncode, round(time.time() - T0), "s", flush=True)
os.environ["HF_HOME"] = "/kaggle/tmp/hf"
sh("git clone --depth 1 https://github.com/pnnbao97/VieNeu-TTS.git /kaggle/tmp/v")
sh("cd /kaggle/tmp/v && pip install -q -e . 2>&1 | tail -3")
sh("pip uninstall -y torchao 2>&1 | tail -1")
code = """
import json, os, time
from vieneu import Vieneu
C = json.load(open('/kaggle/tmp/c.json', encoding='utf-8')); L = json.load(open('/kaggle/tmp/l.json', encoding='utf-8'))
tts = Vieneu(mode='v3turbo')
have = [v for _, v in tts.list_preset_voices()] ; labels = [l for l, _ in tts.list_preset_voices()]
print('GIONG CO SAN:', list(zip(labels, have)), flush=True)
os.makedirs('/kaggle/working/voice', exist_ok=True)
for role, names in C.items():
    for n in names:
        try:
            a = tts.infer(L[role], voice=n); tts.save(a, '/kaggle/working/voice/%s__%s.wav' % (role, n.replace(' ', '_'))); print('ok', role, n, flush=True)
        except Exception as e: print('loi', role, n, repr(e)[:200], flush=True)
"""
open("/kaggle/tmp/c.json", "w", encoding="utf-8").write(json.dumps(CAND, ensure_ascii=False)); open("/kaggle/tmp/l.json", "w", encoding="utf-8").write(json.dumps(LINES, ensure_ascii=False))
open("/kaggle/tmp/g.py", "w", encoding="utf-8").write(code)
sh("cd /kaggle/tmp/v && python /kaggle/tmp/g.py")
print("ALL DONE", round(time.time() - T0), "s", flush=True)
'''
if __name__ == "__main__":
    cmd = sys.argv[1]; me = "lthkimchung"
    if cmd == "push":
        k = ROOT / "output" / f"kaggle-{SLUG}" / "kernel"; shutil.rmtree(k.parent, ignore_errors=True); k.mkdir(parents=True)
        src = KERNEL.replace("%CAND%", repr(json.dumps(CAND, ensure_ascii=False))).replace("%LINES%", repr(json.dumps(LINES, ensure_ascii=False)))
        compile(src, "ve.py", "exec"); (k / "ve.py").write_text(src, encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{me}/{SLUG}", "title": SLUG, "code_file": "ve.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=1), encoding="utf-8")
        print(subprocess.run(["kaggle", "kernels", "push", "-p", str(k)], capture_output=True, text=True).stdout[-300:])
    elif cmd == "pull":
        o = Path(sys.argv[2]); o.mkdir(parents=True, exist_ok=True)
        print(subprocess.run(["kaggle", "kernels", "output", f"{me}/{SLUG}", "-p", str(o), "-o"], capture_output=True, text=True).stdout[-300:]); print(len(list(o.rglob("*.wav"))), "wav")
