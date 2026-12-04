"""Đọc lại các câu tập 1 đọc chưa tốt: mỗi câu vài biến thể DẤU CÂU/CÁCH VIẾT ÂM (không đổi lời), mỗi biến thể 6 bản.
  python tools/doc-ep01-sua.py push | pull | chon     (chon chạy bằng .venv-tts: giữ bản mới chỉ khi khớp hơn bản cũ)"""
import importlib.util, json, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "episodes" / "ep01"; SLUG = "toon-doc-ep01-sua"
s = importlib.util.spec_from_file_location("dk", ROOT / "tools" / "doc-ep01-kaggle.py"); dk = importlib.util.module_from_spec(s); s.loader.exec_module(dk)
V = {
 "s1_08": ("bestie", ["Crush của mày!", "Crút của mày!", "Cờ rút của mày!"]),
 "s3_04": ("main", ["Đương nhiên!", "Đương nhiên.", "Đương nhiên!!"]),
 "s3_09": ("crush", ["Cậu không cần hét lên đâu…", "Cậu không cần hét lên đâu.", "Cậu không cần hét lên đâu!"]),
 "s5_08": ("main", ["Á á á á á!", "Á! Á! Á! Á! Á!", "Á á á á á á á!"]),
 "s6_01": ("bestie", ["Hellooo! Tao đến kiểm tra tình hình đây!", "Hê lô! Tao đến kiểm tra tình hình đây!", "Hello! Tao đến kiểm tra tình hình đây!"]),
 "s6_08": ("bestie", ["Ồ! Cậu ấy còn giúp sửa vòi nước cơ à?", "Ồ! Cậu ấy còn giúp sửa vòi nước cơ à!", "Ồ, cậu ấy còn giúp sửa vòi nước cơ à?"]),
 "s6_09": ("bestie", ["Mày tiến triển nhanh thế!", "Mày tiến triển nhanh thế.", "Mày tiến triển nhanh thế!!"]),
 "s7_12": ("main", ["Cậu…?", "Cậu?", "Cậu… ?"]),
 "s7_14": ("main", ["Gì cơ?", "Gì cơ?!", "Gì cơ ?"]),
 "s8_02": ("main", ["Gì nữa?", "Gì nữa?!", "Gì nữa."]),
 "s8_24": ("crush", ["Đám cưới?!", "Đám cưới?", "Đám cưới!"]),
}
if __name__ == "__main__":
    cmd = sys.argv[1]; me = "lthkimchung"
    if cmd == "push":
        L = [{"id": f"{i}_v{n}", "role": r, "text": t} for i, (r, ts) in V.items() for n, t in enumerate(ts, 1)]; print(len(L), "biến thể x 6 bản")
        k = ROOT / "output" / f"kaggle-{SLUG}" / "kernel"; shutil.rmtree(k.parent, ignore_errors=True); k.mkdir(parents=True)
        src = dk.KERNEL.replace("%LINES%", repr(json.dumps(L, ensure_ascii=False))).replace("%VOICE%", repr(json.dumps(dk.VOICE, ensure_ascii=False))).replace("%TAKES%", "6")
        compile(src, "ve.py", "exec"); (k / "ve.py").write_text(src, encoding="utf-8")
        (k / "kernel-metadata.json").write_text(json.dumps({"id": f"{me}/{SLUG}", "title": SLUG, "code_file": "ve.py", "language": "python", "kernel_type": "script", "is_private": True,
            "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [], "competition_sources": [], "kernel_sources": [], "model_sources": []}, indent=1), encoding="utf-8")
        print(subprocess.run(["kaggle", "kernels", "push", "-p", str(k)], capture_output=True, text=True).stdout[-300:])
    elif cmd == "pull":
        o = D / "voice_sua_tmp"; o.mkdir(parents=True, exist_ok=True)
        subprocess.run(["kaggle", "kernels", "output", f"{me}/{SLUG}", "-p", str(o), "-o"], capture_output=True)
        dst = D / "voice_sua"; dst.mkdir(exist_ok=True)
        for f in (o / "voice").glob("*.wav"): shutil.move(str(f), dst / f.name)
        shutil.rmtree(o, ignore_errors=True); print(len(list(dst.glob("*.wav"))), "wav ->", dst)
    elif cmd == "chon":
        import difflib, re, unicodedata, wave, numpy as np, soundfile as sf
        from faster_whisper import WhisperModel
        def norm(t): return re.sub(r"[^\w\s]", " ", unicodedata.normalize("NFC", re.sub(r"\[[^\]]*\]", " ", t.lower()))).split()
        def load(f):
            a, sr = sf.read(str(f), dtype="float32"); a = a.mean(1) if a.ndim > 1 else a
            n = int(len(a) * 16000 / sr); return np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype("float32")
        m = WhisperModel("small", device="cpu", compute_type="int8"); rep = json.loads((D / "bao-cao-giong.json").read_text(encoding="utf-8"))
        for i, (r, ts) in V.items():
            ref = norm(rep[i]["loi"]); best = (rep[i]["khop"], None)
            for n in range(1, len(ts) + 1):
                for k in range(1, 7):
                    f = D / "voice_sua" / f"{i}_v{n}_k{k}.wav"
                    if not f.exists(): continue
                    seg, _ = m.transcribe(load(f), language="vi", beam_size=3); hyp = norm(" ".join(x.text for x in seg)); sc = difflib.SequenceMatcher(None, ref, hyp).ratio() - 0.03 * max(0, len(hyp) - len(ref))
                    if sc > best[0] + 1e-6: best = (sc, f)
            if best[1]: shutil.copy(best[1], D / "voice" / f"{i}.wav"); rep[i]["khop"] = round(best[0], 3); rep[i]["sua"] = best[1].name
            print(i, "cũ->mới", rep[i]["khop"], best[1].name if best[1] else "giữ bản cũ", flush=True)
        (D / "bao-cao-giong.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
