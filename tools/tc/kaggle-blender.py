"""THỬ render Blender (EEVEE) trên GPU Kaggle: đóng gói mã cảnh + lời + dur.json vào kernel, tải Blender Linux, chạy 1 shot ngắn, đo giây/khung.
  python tools/tc/kaggle-blender.py push <tập> <pN> <shot> [số khung] [WxH] [ảnh thử: giây hoặc %, vd 40%] [gl = thử bật GPU OpenGL]     (rồi bash tools/kaggle-xep-hang.sh tc-blender-test output/tai-chinh/kaggle-blender/kernel, CLAUDE.md mục 1)
  python tools/tc/kaggle-blender.py pull | status
Cần: source tools/kaggle-key.sh moi; export KAGGLE_OWNER=minhaydoi. Kernel tự dừng sau 30 phút (timeout trong mã). Ra: output/tai-chinh/kaggle-blender/out/ (log + mp4)."""
import base64, io, json, os, re, subprocess, sys, zipfile
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent.parent; ST = ROOT / "output/tai-chinh/kaggle-blender"; SLUG = os.environ.get("KB_SLUG", "tc-blender-test"); KDIR = "kernel" if SLUG == "tc-blender-test" else "kernel-" + SLUG   # KB_SLUG khác để chạy song song (tối đa 2 phiên GPU)
NB = (ROOT / ("tools/tc/kaggle-blender-cycles.py" if os.environ.get("KB_MODE") == "cycles" else "tools/tc/kaggle-blender-kernel.py")).read_text(encoding="utf-8")   # KB_MODE=cycles: thử Cycles GPU
def kg(*a):
    r = subprocess.run(["kaggle", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}); return (r.stdout or "") + (r.stderr or "")
def owner(): return re.search(r"username:\s*(\S+)", kg("config", "view")).group(1)
if __name__ == "__main__":
    cmd = sys.argv[1]; o = owner()
    if cmd == "push":
        ep, part, shot = sys.argv[2:5]; nf = sys.argv[5] if len(sys.argv) > 5 else "48"; res = sys.argv[6] if len(sys.argv) > 6 else "1080x1920"; still = sys.argv[7] if len(sys.argv) > 7 else ""; gl = len(sys.argv) > 8 and sys.argv[8] == "gl"
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for f in (ROOT / "tools/blender").glob("*.py"): z.write(f, f"tools/blender/{f.name}")
            for f in (ROOT / "tools/blender" / ep).glob("*.py"): z.write(f, f"tools/blender/{ep}/{f.name}")
            z.write(ROOT / "episodes/tai-chinh" / ep / "loi.json", f"episodes/tai-chinh/{ep}/loi.json")
            z.write(ROOT / "output/tai-chinh" / ep / f"doc/{part}/dur.json", f"dur/{part}/dur.json")
        k = ST / KDIR; k.mkdir(parents=True, exist_ok=True)
        hdr = f'PAYLOAD = "{base64.b64encode(buf.getvalue()).decode()}"\nEP = "{ep}"; PART = "{part}"; SHOT = "{shot}"; NF = {int(nf)}; RES = "{res}"; STILL = "{still}"; GL = {gl}\n'
        (k / "bl.py").write_text(hdr + NB, encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{o}/{SLUG}", "title": SLUG, "code_file": "bl.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=2))
        print(kg("kernels", "push", "-p", str(k)).strip()[-300:])
    elif cmd == "status": print(kg("kernels", "status", f"{o}/{SLUG}").strip())
    elif cmd == "pull": out = ST / ("out" if SLUG == "tc-blender-test" else "out-" + SLUG); out.mkdir(parents=True, exist_ok=True); print(kg("kernels", "output", f"{o}/{SLUG}", "-p", str(out), "-o")[-300:])
