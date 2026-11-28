"""Đọc thoại bằng VieNeu GỐC (không huấn luyện) — mỗi câu nhái theo 1 clip Gemini mẫu đúng cảm xúc của nhân vật.
Ổn định hơn LoRA tự huấn luyện (LoRA dữ liệu ít → vấp, lơ lớ, sai thanh); diễn cảm nhờ chọn đúng clip mẫu.

Dùng:  .venv-tts/Scripts/python tools/doc-vieneu.py <lines.json> <tập-ra> [--nguon <tập có script.txt>]
       lines.json: từ `node tools/xuat-cau-thoai.mjs <tập> <lines.json>`  (char/expr/loud/text/idx)
Kho mẫu: .tts-train/data/<giọng>/raw_audio (clip Gemini có nhãn cảm xúc trong .tts-train/corpus.txt).
"""
import json, shutil, sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from vieneu import Vieneu

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / ".tts-train" / "data"
EP = ROOT / "episodes"
VAI = {"dan": "dan", "na": "nu", "hx": "nam"}  # mã nhân vật trong kịch bản → kho giọng Gemini (Charon / Aoede / Puck)
DAN_EXPR = "bored"  # người dẫn đọc tỉnh bơ
# cảm xúc kịch bản → nhãn gần nhất có trong kho
ALIAS = {"terrified": "HET", "shocked": "surprised", "scared": "nervous", "furious": "angry",
         "gloomy": "sad", "cry": "sad", "love": "starry", "proud": "smug", "wink": "smug", "dizzy": "confused",
         "thinking": "confused", "disgusted": "embarrassed", "smile": "happy", "determined": "neutral"}

def corpus():
    if not (ROOT / ".tts-train" / "corpus.txt").exists(): return {}  # kho huấn luyện cũ đã dọn (27/11): chỉ dùng kho-giong
    rows = [l for l in (ROOT / ".tts-train" / "corpus.txt").read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    out = {}
    for i, ln in enumerate(rows):
        g, emo, _ = ln.split("|", 2); e = emo.split(",")
        out[f"{g}{i:03d}"] = "HET" if "shout" in e else "THITHAM" if "whisper" in e else e[0]
    return out


def score(f):
    """Clip mẫu tốt: có tiếng thật, 2.5–8s, không bị cắt giữa tiếng nói ở 2 đầu."""
    a, sr = sf.read(str(f)); a = a if a.ndim == 1 else a.mean(1)
    dur, rms = len(a) / sr, float(np.sqrt((a ** 2).mean()))
    w = int(sr * 0.03)
    edge = max(np.sqrt((a[w:2 * w] ** 2).mean()), np.sqrt((a[-2 * w:-w] ** 2).mean()))
    if rms < 0.02 or edge > 0.03 or not 2.5 <= dur <= 8: return -1
    return rms - abs(dur - 4.5) * 0.01  # ưu tiên rõ tiếng, dài khoảng 4–5s


KHO2 = EP / "kho-mau-cam-xuc-2"  # từ tools/tao-kho-mau.py: diễn quá đà, giữ khoảng ngừng, 2 phiên bản / cảm xúc


def kho():
    """giọng → cảm xúc → [clip mẫu]. Ưu tiên kho riêng (KHO2); thiếu thì lấy clip tốt nhất từ dữ liệu huấn luyện."""
    C, bank = corpus(), defaultdict(dict)
    for v in set(VAI.values()):
        nhom = defaultdict(list)
        for f in (DATA / v / "raw_audio").glob("*.wav"):
            if f.stem in C and score(f) > 0: nhom[C[f.stem]].append(f)
        for e, fs in nhom.items(): bank[v][e] = [max(fs, key=score)]
        for f in sorted((KHO2 / v).glob("*-[0-9].wav")):
            e = f.stem.rsplit("-", 1)[0]
            if e not in bank[v] or bank[v][e][0].parent != f.parent: bank[v][e] = []
            bank[v][e].append(f)
    # kho giọng theo NHÂN VẬT (tools/luu-kho-giong.py lưu từ các tập đã làm bằng Gemini): ưu tiên hơn kho chung
    for d in sorted(KHOG.glob("*/")) if KHOG.exists() else []:
        for f in sorted(d.glob("*.wav")):
            e = f.stem.split("-", 1)[0]
            bank["@" + d.name].setdefault(e, []).append(f)
    return bank


KHOG = EP / "kho-giong"
_dem = defaultdict(int)


def pick(bank, l, voice=None):
    """Chọn clip mẫu: giọng riêng của nhân vật nếu có trong kho-giong, không thì `voice` (vd "nu", "nam", "dan", "@vua"
    — khai báo "vieneu" của vai trong giong.json), cuối cùng giọng chung theo VAI; đúng cảm xúc, luân phiên giữa các clip."""
    own = bank.get("@" + l["char"])
    k = own or (bank.get(voice) if voice else None) or bank[VAI.get(l["char"], "nam")]
    e = "HET" if l["loud"] > 0 else "THITHAM" if l["loud"] < 0 else (l["expr"] or (DAN_EXPR if l["char"] == "dan" else "neutral"))
    for cand in (e, ALIAS.get(e, ""), "neutral"):
        if cand in k: e = cand; break
    else: e = max(k, key=lambda x: len(k[x]))  # cảm xúc chưa có mẫu: lấy nhóm nhiều mẫu nhất của nhân vật (giữ đúng giọng)
    fs = k[e]; i = _dem[(l["char"], e)]; _dem[(l["char"], e)] += 1
    return fs[i % len(fs)], e


def main():
    lines = json.load(open(sys.argv[1], encoding="utf-8"))
    out = EP / sys.argv[2]; (out / "voice").mkdir(parents=True, exist_ok=True)
    src = sys.argv[sys.argv.index("--nguon") + 1] if "--nguon" in sys.argv else None
    if src: shutil.copy(EP / src / "script.txt", out / "script.txt")
    bank = kho()
    for v, k in bank.items(): print(v, "mẫu:", ", ".join(f"{e}×{len(fs)}" for e, fs in sorted(k.items())), flush=True)
    tts = Vieneu()
    for l in lines:
        ref, e = pick(bank, l)
        a = tts.infer(l["text"].replace("*", ""), ref_audio=str(ref))
        tts.save(a, str(out / "voice" / f"{l['idx']:03d}.wav"))
        print(l["idx"], l["char"], e, "←", ref.parent.parent.name[:12] + "/" + ref.stem, repr(l["text"][:50]), flush=True)
    print("xong")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
