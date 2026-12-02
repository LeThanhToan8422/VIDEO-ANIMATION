"""Render cảnh Blender (WEIRD TOWN) trên GPU Kaggle (tài khoản Kaggle CLI đã đăng nhập).
  python tools/wt-kaggle-blender.py push [khung_đầu khung_cuối]   đóng gói mã + texture thành dataset, đẩy kernel GPU (T4) chạy wt_town_scene.py
  python tools/wt-kaggle-blender.py retry [số lần] [giây]        (QUEUED → huỷ & đẩy lại tới RUNNING; hoặc dùng tools/kaggle-xep-hang.sh wt-blender-render output/kaggle-wt-blender/kernel)
  python tools/wt-kaggle-blender.py status | logs | pull <thư mục>
Env: WT_SAMPLES (mặc định 48), WT_RES (1280x720), WT_FPS (24), WT_SCENE (mặc định wt_town_scene.py), WT_SLUG (mặc định wt-blender-render).
Notebook tải Blender 4.2.3 (Linux) từ blender.org (cần Internet bật), dựng cảnh, render từng khung bằng Cycles GPU (OPTIX/CUDA), ghép mp4 bằng ffmpeg → /kaggle/working/*.mp4 + vài khung mẫu."""
import json, os, shutil, subprocess, sys, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
SLUG = os.environ.get("WT_SLUG", "wt-blender-render"); DSLUG = "wt-blender-src"; STAGE = ROOT / "output" / ("kaggle-wt-blender" if SLUG == "wt-blender-render" else "kaggle-" + SLUG)

KERNEL = r'''
import glob, json, os, shutil, subprocess, sys, time
JOB = json.loads(%r)
def sh(c, **k):
    print("$", c, flush=True); return subprocess.run(c, shell=True, **k)
src = None
for p in glob.glob("/kaggle/input/**/tools/blender/wt_chars.py", recursive=True):
    src = os.path.dirname(os.path.dirname(os.path.dirname(p))); break
print("SRC", src, flush=True)
assert src, "không thấy dataset mã"
import socket
_gpu = subprocess.run("nvidia-smi -L", shell=True, capture_output=True, text=True).stdout.strip(); print("GPU:", _gpu or "KHONG CO", flush=True)
try: socket.gethostbyname("download.blender.org"); _net = True
except Exception as e: _net = False; print("INTERNET: KHONG CO", e, flush=True)
if not _gpu or not _net: print("KIEM TRA THAT BAI: " + ("khong co GPU " if not _gpu else "") + ("khong co Internet" if not _net else "") + " (tai khoan chua xac minh dien thoai / chua bat Internet-GPU?)", flush=True); sys.exit(1)
sh("apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libxkbcommon0 libsm6 libegl1 xz-utils ffmpeg > /dev/null 2>&1")
t0 = time.time()
sh("cd /kaggle/working && wget -q https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz && tar -xf blender-4.2.3-linux-x64.tar.xz && rm blender-4.2.3-linux-x64.tar.xz")
BL = "/kaggle/working/blender-4.2.3-linux-x64/blender"; print("blender ready", round(time.time() - t0), "s", flush=True)
sh("nvidia-smi -L")
FR = "/kaggle/working/frames"; os.makedirs(FR, exist_ok=True)
env = dict(os.environ, WT_ROOT=src, WT_CYC="1", WT_GPU="1", WT_SAMPLES=str(JOB["samples"]), WT_RES=JOB["res"], WT_FPS=str(JOB["fps"]), WT_ANIM="1", WT_VIEW=JOB.get("view", "close"), WT_SHOT=JOB.get("shot", ""), WT_STEP=str(JOB.get("step", 1)), PYTHONDONTWRITEBYTECODE="1", PYTHONUNBUFFERED="1")
args = [BL, "-b", "-P", src + "/tools/blender/" + JOB["scene"], "--", FR] + ([str(JOB["f0"]), str(JOB["f1"])] if JOB.get("f0") else [])
t1 = time.time()
try: r = subprocess.run(args, env=env, timeout=JOB.get("timeout", 5400)); rc = r.returncode      # chống treo (job s01-03 từng kẹt 12 giờ): quá giờ thì dừng Blender
except subprocess.TimeoutExpired: rc = "TIMEOUT"
print("blender exit", rc, "after", round(time.time() - t1), "s", flush=True)
n = len(glob.glob(FR + "/f*.png")); print("frames", n, flush=True)
if n:
    sh(f"ffmpeg -y -loglevel error -framerate {JOB['fps'] / JOB.get('step', 1)} -pattern_type glob -i '{FR}/f*.png' -r {JOB['fps']} -c:v libx264 -pix_fmt yuv420p -crf 20 /kaggle/working/{JOB['out']}.mp4")
    os.makedirs("/kaggle/working/stills", exist_ok=True)
    fs = sorted(glob.glob(FR + "/f*.png"))
    for p in fs[:: max(1, len(fs) // 6)]: shutil.copy(p, "/kaggle/working/stills/")
shutil.rmtree(FR, ignore_errors=True); shutil.rmtree("/kaggle/working/blender-4.2.3-linux-x64", ignore_errors=True)
print("ALL DONE", flush=True)
'''


def kg(*a):
    r = subprocess.run(["kaggle", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"})
    return (r.stdout or "") + (r.stderr or "")


def user():
    import re
    if os.environ.get("KAGGLE_USERNAME"): return os.environ["KAGGLE_USERNAME"]
    m = re.search(r"username:\s*(\S+)", kg("config", "view"))
    if not m: sys.exit("Chưa đăng nhập Kaggle: chạy  kaggle auth login")
    return m.group(1)


def make_dataset(owner):
    dd = STAGE / "src"; shutil.rmtree(dd, ignore_errors=True)
    (dd / "tools/blender").mkdir(parents=True); (dd / "episodes/weird-town").mkdir(parents=True)
    for p in (ROOT / "tools/blender").glob("*.py"): shutil.copy(p, dd / "tools/blender" / p.name)
    shutil.copytree(ROOT / "episodes/weird-town/tex", dd / "episodes/weird-town/tex")
    if (ROOT / "episodes/weird-town/ep01/lip").exists(): shutil.copytree(ROOT / "episodes/weird-town/ep01/lip", dd / "episodes/weird-town/ep01/lip")
    (dd / "dataset-metadata.json").write_text(json.dumps({"title": DSLUG, "id": f"{owner}/{DSLUG}", "licenses": [{"name": "CC0-1.0"}]}))
    out = kg("datasets", "create", "-p", str(dd), "-r", "zip"); print(out.strip()[-240:])
    if "already" in out.lower() or "exists" in out.lower() or "error" in out.lower():
        print(kg("datasets", "version", "-p", str(dd), "-m", "mã + texture", "-r", "zip").strip()[-240:])
    for _ in range(60):
        st = kg("datasets", "status", f"{owner}/{DSLUG}").strip().lower()
        if "ready" in st or "complete" in st: break
        time.sleep(6)


def write_kernel(owner, f0=None, f1=None):
    job = dict(samples=int(os.environ.get("WT_SAMPLES", "48")), res=os.environ.get("WT_RES", "1920x1080"), fps=int(os.environ.get("WT_FPS", "24")), scene=os.environ.get("WT_SCENE", "wt_town_scene.py"), out=os.environ.get("WT_OUT", "town-dien-xuat"), view=os.environ.get("WT_VIEW", "close"), shot=os.environ.get("WT_SHOT", ""), step=int(os.environ.get("WT_STEP", "1")), f0=f0, f1=f1)
    k = STAGE / "kernel"; shutil.rmtree(k, ignore_errors=True); k.mkdir(parents=True); (k / "render.py").write_text(KERNEL % json.dumps(job), encoding="utf-8")
    (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{owner}/{SLUG}", "title": SLUG, "code_file": "render.py", "language": "python", "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
        "machine_shape": "NvidiaTeslaT4", "dataset_sources": [f"{owner}/{DSLUG}"], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=2))
    return k


if __name__ == "__main__":
    cmd = sys.argv[1]; owner = user()
    if cmd == "push":
        f0 = int(sys.argv[2]) if len(sys.argv) > 2 else None; f1 = int(sys.argv[3]) if len(sys.argv) > 3 else None
        if not os.environ.get("WT_REUSE_SRC"): make_dataset(owner)
        k = write_kernel(owner, f0, f1); print(kg("kernels", "push", "-p", str(k))); print(f"🚀 https://www.kaggle.com/code/{owner}/{SLUG}")
    elif cmd == "retry":
        tries = int(sys.argv[2]) if len(sys.argv) > 2 else 12; wait = int(sys.argv[3]) if len(sys.argv) > 3 else 90; k = STAGE / "kernel"
        for n in range(1, tries + 1):
            print(kg("kernels", "push", "-p", str(k)).strip()[-120:]); t0 = time.time(); st = ""
            while time.time() - t0 < wait:
                time.sleep(3); st = kg("kernels", "status", f"{owner}/{SLUG}").strip().split()[-1]
                if "RUNNING" in st or "COMPLETE" in st or "ERROR" in st: break
            print(f"lần {n}: {st}", flush=True)
            if "RUNNING" in st or "COMPLETE" in st: print("✅ ĐANG CHẠY", flush=True); break
            if "ERROR" in st: print("❌ lỗi", flush=True); break
            kg("kernels", "delete", f"{owner}/{SLUG}", "-y")
    elif cmd == "status": print(kg("kernels", "status", f"{owner}/{SLUG}"))
    elif cmd == "logs": print(kg("kernels", "logs", f"{owner}/{SLUG}")[-4000:])
    elif cmd == "pull":
        out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); print(kg("kernels", "output", f"{owner}/{SLUG}", "-p", str(out), "-o"))
