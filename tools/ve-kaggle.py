"""Vẽ ảnh bằng FLUX.2 klein 4B trên Kaggle với ảnh tham chiếu, từ một file job JSON (không cần cấu trúc tập):
  source tools/kaggle-key.sh lthkimchung
  python tools/ve-kaggle.py push <job.json>   # job.json: {"slug":"toon-ve-nv","refs_dir":"nhan-vat-moi","items":{"ten":{"p":"prompt","refs":["ref1","ref2"],"w":864,"h":1152,"seeds":[1,2]}}}
  bash tools/kaggle-xep-hang.sh <slug> output/kaggle-<slug>/kernel     # chạy nền tới RUNNING (CLAUDE.md mục 1)
  python tools/ve-kaggle.py pull <job.json> <thư mục ra>              # ảnh <ten>-s<seed>.png
Ảnh tham chiếu: <refs_dir>/<ref>.png -> JPG <=768 cạnh dài. Kernel dừng sau 80 phút."""
import importlib.util, json, shutil, sys, time
from pathlib import Path
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
s = importlib.util.spec_from_file_location("ck", ROOT / "tools" / "ctk-kaggle-anh.py"); ck = importlib.util.module_from_spec(s); s.loader.exec_module(ck)
if __name__ == "__main__":
    cmd = sys.argv[1]; job = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")); slug = job["slug"]; me = ck.owner()
    if cmd == "push":
        rd = ROOT / job["refs_dir"]; need = sorted({r for it in job["items"].values() for r in it["refs"]})
        stage = ROOT / "output" / f"kaggle-{slug}"; k = stage / "kernel"; shutil.rmtree(stage, ignore_errors=True); k.mkdir(parents=True); dd = stage / "refs"; dd.mkdir(parents=True)
        for r in need:
            im = Image.open(rd / f"{r}.png").convert("RGB"); im.thumbnail((768, 768)); im.save(dd / f"{r}.jpg", quality=92)
        dsl = f"{slug}-refs"
        (dd / "dataset-metadata.json").write_text(json.dumps({"title": dsl, "id": f"{me}/{dsl}", "licenses": [{"name": "other"}]}), encoding="utf-8")
        o = ck.kg("datasets", "create", "-p", str(dd), "-r", "zip"); print(o.strip()[-160:])
        if any(w in o.lower() for w in ("already", "exist", "error")): print(ck.kg("datasets", "version", "-p", str(dd), "-m", "refs", "-r", "zip").strip()[-160:])
        for _ in range(40):
            st = ck.kg("datasets", "status", f"{me}/{dsl}").strip().lower()
            if "ready" in st or "complete" in st: break
            time.sleep(6)
        (k / "ve.py").write_text(ck.NB % json.dumps({"items": job["items"], "steps": job.get("steps", 4), "guidance": job.get("guidance", 1.0), "model": job.get("model", "black-forest-labs/FLUX.2-klein-4B")}, ensure_ascii=False), encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{me}/{slug}", "title": slug, "code_file": "ve.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [f"{me}/{dsl}"], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=1), encoding="utf-8")
        print(len(job["items"]), "ảnh; ảnh tham chiếu:", need); print(ck.kg("kernels", "push", "-p", str(k)).strip()[-200:])
    elif cmd == "pull":
        o = Path(sys.argv[3]); o.mkdir(parents=True, exist_ok=True); print(ck.kg("kernels", "output", f"{me}/{slug}", "-p", str(o), "-o").strip()[-300:]); print(len(list(o.glob("*.png"))), "ảnh trong", o)
    elif cmd == "status": print(ck.kg("kernels", "status", f"{me}/{slug}").strip())
