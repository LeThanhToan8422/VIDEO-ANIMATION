"""Chuyện Tôi Kể: chạy cả dây chuyền cho các tập qua đêm. Ba luồng song song:
  ảnh (ComfyUI, GPU) | giọng (Gemini TTS) | dựng (khi một tập đủ ảnh + giọng)
Dùng: python tools/ctk-all.py [01 02 ...]   (mặc định 01..10). Chạy lại được: bước nào xong thì bỏ qua. Nhật ký: .cache/ctk-all.log"""
import json, subprocess, sys, threading, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
EPS = sys.argv[1:] or [f"{i:02d}" for i in range(1, 11)]
LOG = ROOT / ".cache" / "ctk-all.log"; lock = threading.Lock()
def log(m):
    with lock:
        s = time.strftime("%H:%M:%S ") + m; print(s, flush=True); open(LOG, "a", encoding="utf-8").write(s + "\n")
def spec(ep):
    f = ROOT / "episodes" / "chuyen-toi-ke" / f"ep{ep}" / "spec.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
def have_img(ep, s): return all((ROOT / "episodes/chuyen-toi-ke" / f"ep{ep}" / "img" / f"{i['id']}.png").exists() for i in s["images"])
def have_voice(ep, s): return all((ROOT / "episodes/chuyen-toi-ke" / f"ep{ep}" / "voice" / f"{l['id']}.wav").exists() for l in s["lines"])
def run(tool, ep, tries=4):
    for k in range(tries):
        log(f"{tool} ep{ep} (lần {k+1})")
        with open(ROOT / ".cache" / f"{tool}-ep{ep}.log", "ab") as lf:
            r = subprocess.run([sys.executable, "-u", str(ROOT / "tools" / f"ctk-{tool}.py"), f"ep{ep}"] + (["--engine", "vieneu"] if tool == "voice" and ep != "01" else []), cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT)
        s = spec(ep)
        if r.returncode == 0 and s and ((tool == "images" and have_img(ep, s)) or (tool == "voice" and have_voice(ep, s)) or tool == "render"): return True
        time.sleep(20)
    log(f"✘ {tool} ep{ep} thất bại sau {tries} lần"); return False
def wait_spec(ep):
    while spec(ep) is None: time.sleep(30)
def worker(tool, check):
    for ep in EPS:
        wait_spec(ep); s = spec(ep)
        if not check(ep, s): run(tool, ep)
        log(f"{tool} ep{ep} xong")
def renderer():
    for ep in EPS:
        wait_spec(ep); mp4 = ROOT / "episodes/chuyen-toi-ke" / f"ep{ep}" / f"ep{ep}.mp4"
        while True:
            s = spec(ep)
            if have_img(ep, s) and have_voice(ep, s): break
            time.sleep(45)
        if mp4.exists() and mp4.stat().st_size > 1_000_000: continue
        if run("render", ep, tries=2): log(f"★ VIDEO ep{ep} xong: {mp4}")
(ROOT / ".cache").mkdir(exist_ok=True)
ts = [threading.Thread(target=worker, args=("images", have_img)), threading.Thread(target=worker, args=("voice", have_voice)), threading.Thread(target=renderer)]
[t.start() for t in ts]; [t.join() for t in ts]; log("TẤT CẢ XONG")
