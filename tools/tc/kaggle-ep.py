"""Render cả tập trên GPU Kaggle theo LÔ (EEVEE + NVIDIA OpenGL, ~1,0 s/khung ở 1080x1920, +~55 s nạp mỗi shot). Mỗi lô ≤ ~75 phút (CLAUDE.md 7a-5).
  python tools/tc/kaggle-ep.py plan <tập> <doc|ngang>        in các lô
  python tools/tc/kaggle-ep.py push <tập> <doc|ngang> <lô>    tạo kernel (slug tc-<tập>-<doc|ngang>) → rồi: bash tools/kaggle-xep-hang.sh <slug> output/tai-chinh/<tập>/kaggle/<ori>/kernel
  python tools/tc/kaggle-ep.py pull <tập> <doc|ngang>         tải KET-QUA.txt + mp4 về output/tai-chinh/<tập>/<ori>/pN/frames-<shot>/ (+ dur.json)
Phiên thứ 2 song song (tối đa 2 GPU): đặt KE_SFX=b (slug tc-<tập>-<ori>b, thư mục kaggle/<ori>b) cho push/pull.
KE_SKIP="p5/d,p5/c" bỏ các shot đang chạy ở phiên khác khỏi kế hoạch.
Cần: source tools/kaggle-key.sh moi; export KAGGLE_OWNER=minhaydoi."""
import base64, io, json, os, re, shutil, subprocess, sys, zipfile
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent.parent; CAP = 4300; WARM = 60; PER = 1.8   # đo thật 7/12: 1,2–1,8 s/khung (shot nhiều bảng chữ chậm hơn), không phải 1,0
def kg(*a):
    r = subprocess.run(["kaggle", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}); return (r.stdout or "") + (r.stderr or "")
def batches(ep, ori=None):
    e = json.load(open(ROOT / f"output/tai-chinh/{ep}/expected.json")); jobs = sorted(((k.split("|")[0], k.split("|")[1], n) for k, n in e.items()), key=lambda j: -j[2]); bins = []
    for j in jobs:
        if f"{j[0]}/{j[1]}" in os.environ.get("KE_SKIP", "").split(","): continue   # shot đang chạy ở phiên khác
        if ori and list((ROOT / f"output/tai-chinh/{ep}/{ori}/{j[0]}/frames-{j[1]}").glob(f"f_0001-{j[2]:04d}.mp4")): continue   # đã có (chỉ pull mới chép shot OK)
        c = WARM + j[2] * PER
        for b in bins:
            if b["t"] + c <= CAP: b["jobs"].append(list(j)); b["t"] += c; break
        else: bins.append({"jobs": [list(j)], "t": c})
    return bins
if __name__ == "__main__":
    cmd, ep, ori = sys.argv[1:4]; SFX = os.environ.get("KE_SFX", ""); slug = f"tc-{ep}-{ori}{SFX}"; res = "1920x1080" if ori == "ngang" else "1080x1920"; K = ROOT / f"output/tai-chinh/{ep}/kaggle/{ori}{SFX}"; bs = batches(ep, ori)
    if cmd == "plan":
        for i, b in enumerate(bs, 1): print(f"lô {i}: {len(b['jobs'])} shot, ~{round(b['t'] / 60)} phút: " + " ".join(f"{p}/{s}({n})" for p, s, n in b["jobs"]))
        print("tổng ~%d giờ GPU (chưa tính nạp kernel ~3 phút/lô)" % round(sum(b["t"] for b in bs) / 3600, 1))
    elif cmd == "push":
        b = bs[int(sys.argv[4]) - 1]; parts = sorted({j[0] for j in b["jobs"]}); buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for f in (ROOT / "tools/blender").glob("*.py"): z.write(f, f"tools/blender/{f.name}")
            for f in (ROOT / "tools/blender" / ep).glob("*.py"): z.write(f, f"tools/blender/{ep}/{f.name}")
            z.write(ROOT / "episodes/tai-chinh" / ep / "loi.json", f"episodes/tai-chinh/{ep}/loi.json")
            for p in parts: z.write(ROOT / "output/tai-chinh" / ep / f"doc/{p}/dur.json", f"dur/{p}/dur.json")
        k = K / "kernel"; k.mkdir(parents=True, exist_ok=True); own = re.search(r"username:\s*(\S+)", kg("config", "view")).group(1)
        hdr = f'PAYLOAD = "{base64.b64encode(buf.getvalue()).decode()}"\nEP = "{ep}"; ORI = "{ori}"; RES = "{res}"; JOBS = {json.dumps(b["jobs"])}; BUDGET = 5100\n'
        (k / "bl.py").write_text(hdr + (ROOT / "tools/tc/kaggle-ep-kernel.py").read_text(encoding="utf-8"), encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{own}/{slug}", "title": slug, "code_file": "bl.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=2))
        print(kg("kernels", "push", "-p", str(k)).strip()[-200:], "| slug", slug)
    elif cmd == "pull":
        own = re.search(r"username:\s*(\S+)", kg("config", "view")).group(1); tmp = K / "out"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
        print(kg("kernels", "output", f"{own}/{slug}", "-p", str(tmp), "-o")[-200:])
        kq = tmp / "out/KET-QUA.txt"; txt = kq.read_text(encoding="utf-8") if kq.exists() else ""; print(txt or "KHÔNG có KET-QUA.txt")
        okset = {l.split()[1].rstrip(":") for l in txt.splitlines() if l.startswith("OK")}   # chỉ chép shot đủ khung
        dst = ROOT / f"output/tai-chinh/{ep}/{ori}"
        for d in (tmp / "out" / ori).glob("p*/frames-*"):
            if f"{d.parent.name}/{d.name[7:]}" not in okset: print("BỎ QUA (không OK):", d); continue
            t = dst / d.parent.name / d.name; shutil.rmtree(t, ignore_errors=True); t.parent.mkdir(parents=True, exist_ok=True); shutil.copytree(d, t); dj = dst / d.parent.name / "dur.json"
            if not dj.exists(): shutil.copy(ROOT / f"output/tai-chinh/{ep}/doc/{d.parent.name}/dur.json", dj)
            print("đã chép", t.relative_to(ROOT))
