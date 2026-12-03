"""Thử: LoRA giọng + NHIỀU audio tham chiếu cảm xúc (VieNeu v3 Turbo lấy phong cách nói từ tham chiếu, không từ nhãn text) + tín hiệu [thở dài]/[cười].
Dùng lại dataset toon-lora-data (136 clip). Huấn luyện lại như tools/lora-kaggle.py rồi sinh cùng vài câu với mỗi tham chiếu.
  source tools/kaggle-key.sh lthkimchung; python tools/lora-ref-thu.py push | status | pull <thư mục ra>
Xếp hàng: bash tools/kaggle-xep-hang.sh toon-lora-ref output/kaggle-lora-ref/kernel   Ra: samples/<tham chiếu>-<câu>.wav"""
import importlib.util, json, shutil, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
s = importlib.util.spec_from_file_location("lk", ROOT / "tools" / "lora-kaggle.py"); lk = importlib.util.module_from_spec(s); s.loader.exec_module(lk)
SLUG = "toon-lora-ref"; STAGE = ROOT / "output" / "kaggle-lora-ref"
REFS = {"base": "thu4-004", "soc": "cm_soc01", "gian": "cm_gian07", "khinh": "cm_khinh16", "so": "cm_so10", "ngu": "cm_ngu25", "tham": "cm_tham28", "cuoi": "cm_cuoi22", "khoc": "cm_khoc13"}
TEST = ["Ai chạm vào bánh mì của tôi? Nói nhanh!", "Anh chắc là mình đã khoá cửa rồi chứ? Vì tôi thấy nó đang mở toang kìa.", "Ngày xửa ngày xưa, có một con sói gian ác chuyên đi thổi nhà heo."]
TAGS = ["[thở dài] Tôi mệt. Tôi chán. Tôi chỉ muốn về nhà thôi.", "Hôm nay vận may [cười] cuối cùng cũng mỉm cười với ta!", "[hắng giọng] Thưa quý vị, tôi xin phép nói vài lời."]
GEN = '''
import soundfile as sf, os, json, time
from vieneu import Vieneu
G0 = time.time(); REFS = %s; TEST = %s; TAGS = %s; ds = "%s"
tts = Vieneu(mode="v3turbo", backbone_repo="%s/merged"); os.makedirs("/kaggle/working/samples", exist_ok=True)
for k, f in REFS.items():
    for i, t in enumerate(TEST, 1):
        if time.time() - G0 > 25 * 60: print("QUÁ GIỜ", flush=True); break
        try: a = tts.infer(t, ref_audio=ds + "/raw_audio/" + f + ".wav"); tts.save(a, f"/kaggle/working/samples/{k}-{i}.wav"); print("ok", k, i, flush=True)
        except Exception as e: print("lỗi", k, i, repr(e)[:150], flush=True)
for i, t in enumerate(TAGS, 1):
    try: a = tts.infer(t, ref_audio=ds + "/raw_audio/thu4-004.wav"); tts.save(a, f"/kaggle/working/samples/tag-{i}.wav"); print("ok tag", i, flush=True)
    except Exception as e: print("lỗi tag", i, repr(e)[:150], flush=True)
json.dump({"refs": REFS, "test": TEST, "tags": TAGS}, open("/kaggle/working/samples/info.json", "w"), ensure_ascii=False)
print("ALL DONE", flush=True)
'''
if __name__ == "__main__":
    cmd = sys.argv[1]; owner = lk.user()
    if cmd == "push":
        head = lk.NB.split("test = [")[0].replace("%(epochs)s", "12")
        out_dir = "/kaggle/tmp/v/finetune/output/poc"
        tail = "ds_dir = ds\ncode = r'''" + (GEN % (json.dumps(REFS), json.dumps(TEST, ensure_ascii=False), json.dumps(TAGS, ensure_ascii=False), "%DS%", out_dir)) + "'''\ncode = code.replace('%DS%', ds_dir)\nopen('/kaggle/tmp/gen2.py', 'w').write(code)\nsh('cd /kaggle/tmp/v && python /kaggle/tmp/gen2.py')\nprint('ALL DONE', round(time.time()-T0), 's', flush=True)\n"
        k = STAGE / "kernel"; shutil.rmtree(k, ignore_errors=True); k.mkdir(parents=True)
        (k / "ref.py").write_text(head + tail, encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{owner}/{SLUG}", "title": SLUG, "code_file": "ref.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [f"{owner}/{lk.DSLUG}"], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=2))
        print(lk.kg("kernels", "push", "-p", str(k)).strip()[-200:])
    elif cmd == "status": print(lk.kg("kernels", "status", f"{owner}/{SLUG}").strip())
    elif cmd == "pull": o = Path(sys.argv[2]); o.mkdir(parents=True, exist_ok=True); print(lk.kg("kernels", "output", f"{owner}/{SLUG}", "-p", str(o), "-o")[-300:])
