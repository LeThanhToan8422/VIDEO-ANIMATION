"""TÀI CHÍNH EP01: ghép khung hình + giọng + phụ đề từng phần, rồi nối cả tập.
  python tools/tc-encode.py 1 2 3 4 5 6 7      (phần: ghép phần đó → output/tc/final/p<N>.mp4)   |   python tools/tc-encode.py full   (nối p1..p7 → output/tc/final/ep01-full.mp4)
Phần 1: khung ở output/tc/ep01v2/frames-<1..8>, giọng ep01v2/raw/voice/P*.wav, lời episodes/tai-chinh/ep01-v2/loi.json. Phần 2-7: output/tc/p<N>/frames-<a..>, giọng ep01v2/raw27/voice/Q<N>*.wav, lời loi-p2-7.json."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent; T = ROOT / "output/tc"; FIN = T / "final"; FIN.mkdir(exist_ok=True); FF = str(ROOT / ".tools/ffmpeg.exe"); FPS = 24; GAP = .4; SR = 48000
SUBS = "--subs" in sys.argv   # người dùng chốt 6/12: KHÔNG phụ đề (chỉ bật khi cần bằng --subs)
STYLE = "FontName=Arial,FontSize=11,Bold=1,PrimaryColour=&H00FFFFFF&,OutlineColour=&H00201010&,BorderStyle=3,Outline=3,Shadow=0,MarginV=14,BackColour=&H80000000&"
def ts(x): return f"{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(x%1*1000):03d}"
def chunks(txt, mx=44):
    out = []
    for sen in re.split(r"(?<=[.?!:])\s+", txt):
        cur = ""
        for w in re.split(r"(?<=,)\s+", sen):
            if cur and len(cur) + len(w) > mx: out.append(cur.strip()); cur = ""
            cur += w + " "
        if cur.strip(): out.append(cur.strip())
    return out
def part(n):
    if n == 1:
        d = T / "ep01v2"; lines = {l["id"]: l["text"] for l in json.loads((ROOT / "episodes/tai-chinh/ep01-v2/loi.json").read_text(encoding="utf-8"))}; voice = d / "raw/voice"; shots = [f"frames-{i}" for i in range(1, 9)]
    else:
        d = T / f"p{n}"; lines = {l["id"]: l["text"] for l in json.loads((ROOT / "episodes/tai-chinh/ep01-v2/loi-p2-7.json").read_text(encoding="utf-8")) if l["part"] == n}
        voice = T / "ep01v2/raw27/voice"; shots = sorted(p.name for p in d.glob("frames-*"))
    dur = json.loads((d / "dur.json").read_text()); track = []; srt = []; t = 0.0; k = 0
    for i in dur:
        a, s = sf.read(voice / f"{i}.wav"); a = a if a.ndim == 1 else a.mean(1); assert s == SR
        track += [a, np.zeros(int(GAP * SR))]; parts = chunks(lines[i]); tot = sum(len(p) for p in parts); u = t
        for p in parts: w = dur[i] * len(p) / tot; k += 1; srt.append(f"{k}\n{ts(u)} --> {ts(u + w)}\n{p}\n"); u += w
        t += dur[i] + GAP
    (d / "sub.srt").write_text("\n".join(srt), encoding="utf-8"); sf.write(d / "narration.wav", np.concatenate(track), SR)
    with open(d / "frames.txt", "w") as f:
        for sh in shots:
            mp = sorted((d / sh).glob("*.mp4")); assert mp, f"thiếu video shot {d/sh}"
            for p in mp: f.write(f"file '{p.as_posix()}'\n")
    print(f"phần {n}: {len(shots)} shot, giọng {t:.1f}s")
    out = FIN / f"p{n}.mp4"
    r = subprocess.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", "frames.txt", "-i", "narration.wav", "-vf", (f"subtitles=sub.srt:force_style='{STYLE}',fps={FPS},format=yuv420p" if SUBS else f"fps={FPS},eq=saturation=1.05:contrast=1.03,vignette=PI/6,format=yuv420p"),
        "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-shortest", str(out)], cwd=d, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stderr[-300:] if r.returncode else f"OK {out.name}")
if sys.argv[1] == "full":
    lst = FIN / "list.txt"; lst.write_text("".join(f"file 'p{i}.mp4'\n" for i in range(1, 8))); r = subprocess.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "ep01-full.mp4"], cwd=FIN, capture_output=True, text=True); print(r.stderr[-200:] if r.returncode else "OK ep01-full.mp4")
else:
    for a in sys.argv[1:]:
        if a.isdigit(): part(int(a))
