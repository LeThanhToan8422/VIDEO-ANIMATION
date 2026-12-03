"""Dùng LoRA giọng (huấn luyện lại trên kho hiện có) đọc TOÀN BỘ lời thoại một tập; tham chiếu cảm xúc chọn theo `tone` của từng câu.
  source tools/kaggle-key.sh lthkimchung; python tools/lora-ep-kaggle.py push ep01 | status | pull ep01
Ra: episodes/chuyen-toi-ke/<tập>/voice_lora_raw/<id>.wav (một giọng kênh, CHƯA đổi tông theo vai). Xếp hàng: bash tools/kaggle-xep-hang.sh toon-lora-ep output/kaggle-lora-ep/kernel"""
import importlib.util, json, re, shutil, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
s = importlib.util.spec_from_file_location("lk", ROOT / "tools" / "lora-kaggle.py"); lk = importlib.util.module_from_spec(s); s.loader.exec_module(lk)
SLUG = "toon-lora-ep"; STAGE = ROOT / "output" / "kaggle-lora-ep"
GEN = r'''
import soundfile as sf, os, json, re, glob, time
from vieneu import Vieneu
G0 = time.time(); LINES = json.loads(%r); ds = "%s"
RULES = [("gian", r"angry|furious|shout|yell|menac|grumbl|annoyed|offended|stern"), ("soc", r"shock|startled|surpris|gasp"), ("so", r"scared|panic|afraid|nervous|trembl|flustered|stammer"),
         ("khoc", r"sad|cry|sob|tearful|distant"), ("ngu", r"sleep|tired|bored|slow|drag|weary"), ("tham", r"whisper|greedy|sly|scheming|secret|mysterious"),
         ("khinh", r"smug|sarcas|mock|contempt|overconfident|proud|pompous|skeptical|fake polite|unnaturally sweet"), ("ngai", r"awkward|embarrass|shy|forced"), ("ngo", r"confus|puzzl|doubt|curious|suspicious|squint"),
         ("cuoi", r"excited|cheerful|joy|laugh|bright|warm")]
def ref_for(tone):
    for g, rx in RULES:
        if re.search(rx, tone.lower()):
            c = sorted(glob.glob(ds + f"/raw_audio/c31_{g}*.wav")) + sorted(glob.glob(ds + f"/raw_audio/cm_{g}*.wav"))
            if c: return g, c[0]
    return "base", ds + "/raw_audio/ck_ep01_034.wav"
tts = Vieneu(mode="v3turbo", backbone_repo="%s/merged"); os.makedirs("/kaggle/working/voice", exist_ok=True); used = {}
for l in LINES:
    if time.time() - G0 > 40 * 60: print("QUÁ GIỜ", flush=True); break
    g, r = ref_for(l["tone"]); t = re.sub(r"\s+", " ", l["text"].replace("*", "")).strip()
    try: a = tts.infer(t, ref_audio=r); tts.save(a, f"/kaggle/working/voice/{l['id']}.wav"); used[l["id"]] = g; print("ok", l["id"], g, flush=True)
    except Exception as e: print("lỗi", l["id"], repr(e)[:150], flush=True)
json.dump(used, open("/kaggle/working/voice/refs.json", "w")); print("ALL DONE", flush=True)
'''
if __name__ == "__main__":
    cmd = sys.argv[1]; ep = sys.argv[2] if len(sys.argv) > 2 else "ep01"; owner = lk.user(); D = ROOT / "episodes" / "chuyen-toi-ke" / ep
    if cmd == "push":
        spec = json.loads((D / "spec.json").read_text(encoding="utf-8")); lines = [{"id": l["id"], "text": l["text"], "tone": l.get("tone", "")} for l in spec["lines"]]
        dd = lk.STAGE / "data"; shutil.rmtree(dd, ignore_errors=True)
        shutil.copytree(ROOT / "output" / "lora-data", dd, ignore=shutil.ignore_patterns("*.bak*"))
        (dd / "dataset-metadata.json").write_text(json.dumps({"title": lk.DSLUG, "id": f"{owner}/{lk.DSLUG}", "licenses": [{"name": "other"}]}))
        print(lk.kg("datasets", "version", "-p", str(dd), "-m", "ep-lora", "-r", "zip").strip()[-160:])
        import time
        for _ in range(60):
            st = lk.kg("datasets", "status", f"{owner}/{lk.DSLUG}").strip().lower()
            if "ready" in st or "complete" in st: break
            time.sleep(6)
        head = lk.NB.split("test = [")[0].replace("%(epochs)s", "12")
        tail = "code = r'''" + (GEN % (json.dumps(lines, ensure_ascii=False), "%DS%", "/kaggle/tmp/v/finetune/output/poc")) + "'''\ncode = code.replace('%DS%', ds)\nopen('/kaggle/tmp/gen3.py', 'w', encoding='utf-8').write(code)\nsh('cd /kaggle/tmp/v && python /kaggle/tmp/gen3.py')\nprint('ALL DONE', round(time.time()-T0), 's', flush=True)\n"
        k = STAGE / "kernel"; shutil.rmtree(k, ignore_errors=True); k.mkdir(parents=True)
        (k / "ep.py").write_text(head + tail, encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{owner}/{SLUG}", "title": SLUG, "code_file": "ep.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [f"{owner}/{lk.DSLUG}"], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=2))
        print(lk.kg("kernels", "push", "-p", str(k)).strip()[-200:])
    elif cmd == "status": print(lk.kg("kernels", "status", f"{owner}/{SLUG}").strip())
    elif cmd == "pull": o = D / "voice_lora_raw"; o.mkdir(parents=True, exist_ok=True); print(lk.kg("kernels", "output", f"{owner}/{SLUG}", "-p", str(o), "-o")[-300:])
