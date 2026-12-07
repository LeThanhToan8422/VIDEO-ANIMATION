"""THỬ render Blender (EEVEE) trên GPU Kaggle: đóng gói mã cảnh + lời + dur.json vào kernel, tải Blender Linux, chạy 1 shot ngắn, đo giây/khung.
  python tools/tc/kaggle-blender.py push <tập> <pN> <shot> [số khung] [WxH]     (rồi bash tools/kaggle-xep-hang.sh tc-blender-test output/tai-chinh/kaggle-blender/kernel, CLAUDE.md mục 1)
  python tools/tc/kaggle-blender.py pull | status
Cần: source tools/kaggle-key.sh moi; export KAGGLE_OWNER=minhaydoi. Kernel tự dừng sau 30 phút (timeout trong mã). Ra: output/tai-chinh/kaggle-blender/out/ (log + mp4)."""
import base64, io, json, os, re, subprocess, sys, zipfile
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent.parent; ST = ROOT / "output/tai-chinh/kaggle-blender"; SLUG = "tc-blender-test"
NB = r'''
import base64, io, os, subprocess, sys, time, zipfile, glob
T0 = time.time()
def sh(c, **k):
    print("$", c, flush=True); r = subprocess.run(c, shell=True, **k); print("-> exit", r.returncode, round(time.time() - T0), "s", flush=True); return r.returncode
zipfile.ZipFile(io.BytesIO(base64.b64decode(PAYLOAD))).extractall("/kaggle/working/proj")
sh("nvidia-smi | head -15; ls /usr/lib/x86_64-linux-gnu | grep -i -E 'nvidia|libEGL|libGL' | head -20; ls /usr/share/fonts/truetype | head")
sh("apt-get update -qq && apt-get install -y -qq xvfb libxi6 libxrender1 libxxf86vm1 libxfixes3 libxkbcommon0 libgl1 libegl1 libsm6 libgomp1 libxext6 fonts-dejavu-core mesa-utils ffmpeg 2>&1 | tail -3")
sh("cd /kaggle/working && wget -q https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz && tar xf blender-4.2.3-linux-x64.tar.xz && ls blender-4.2.3-linux-x64 | head -3")
P = "/kaggle/working/proj"
sh(f"sed -i 's#C:/Windows/Fonts/arialbd.ttf#/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf#' {P}/tools/blender/tc_core.py")
os.makedirs(f"{P}/out/{PART}", exist_ok=True); sh(f"cp {P}/dur/{PART}/dur.json {P}/out/{PART}/dur.json")
env = f"WT_ROOT={P} TC_EP={EP} TC_SHOT={SHOT} TC_RES={RES} TC_SAMPLES=12 TC_NF={NF}"
B = "/kaggle/working/blender-4.2.3-linux-x64/blender"
t = time.time(); sh(f"cd {P} && {env} timeout 1500 xvfb-run -a -s '-screen 0 1280x1024x24' {B} -b -P tools/blender/{EP}/{PART}.py -- {P}/out/{PART} > /kaggle/working/render-xvfb.log 2>&1; tail -25 /kaggle/working/render-xvfb.log")
print("XVFB giây:", round(time.time() - t), flush=True)
sh(f"grep -i -E 'GPU|OpenGL|Vulkan|EGL|renderer|Fra:' /kaggle/working/render-xvfb.log | head -12; find {P}/out -name '*.mp4' -exec ls -la {{}} +")
sh(f"mkdir -p /kaggle/working/out && cp -r {P}/out/{PART}/frames-* /kaggle/working/out/ 2>/dev/null; rm -rf /kaggle/working/blender-4.2.3-linux-x64* /kaggle/working/proj")
print("ALL DONE", round(time.time() - T0), "s", flush=True)
'''
def kg(*a):
    r = subprocess.run(["kaggle", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}); return (r.stdout or "") + (r.stderr or "")
def owner(): return re.search(r"username:\s*(\S+)", kg("config", "view")).group(1)
if __name__ == "__main__":
    cmd = sys.argv[1]; o = owner()
    if cmd == "push":
        ep, part, shot = sys.argv[2:5]; nf = sys.argv[5] if len(sys.argv) > 5 else "48"; res = sys.argv[6] if len(sys.argv) > 6 else "1080x1920"
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for f in (ROOT / "tools/blender").glob("*.py"): z.write(f, f"tools/blender/{f.name}")
            for f in (ROOT / "tools/blender" / ep).glob("*.py"): z.write(f, f"tools/blender/{ep}/{f.name}")
            z.write(ROOT / "episodes/tai-chinh" / ep / "loi.json", f"episodes/tai-chinh/{ep}/loi.json")
            z.write(ROOT / "output/tai-chinh" / ep / f"doc/{part}/dur.json", f"dur/{part}/dur.json")
        k = ST / "kernel"; k.mkdir(parents=True, exist_ok=True)
        hdr = f'PAYLOAD = "{base64.b64encode(buf.getvalue()).decode()}"\nEP = "{ep}"; PART = "{part}"; SHOT = "{shot}"; NF = {int(nf)}; RES = "{res}"\n'
        (k / "bl.py").write_text(hdr + NB, encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{o}/{SLUG}", "title": SLUG, "code_file": "bl.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=2))
        print(kg("kernels", "push", "-p", str(k)).strip()[-300:])
    elif cmd == "status": print(kg("kernels", "status", f"{o}/{SLUG}").strip())
    elif cmd == "pull": out = ST / "out"; out.mkdir(parents=True, exist_ok=True); print(kg("kernels", "output", f"{o}/{SLUG}", "-p", str(out), "-o")[-300:])
