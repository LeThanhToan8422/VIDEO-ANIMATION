"""Ghép khung hình + giọng từng phần của một tập có giọng chung `giong/voice/<ID>.wav` và lời `loi.json` (cấu trúc tập 02 trở đi), rồi nối cả tập. KHÔNG phụ đề.
  python tools/tc/encode-ep.py <tập> 1 2 3 4 5 6 7 8       (ghép từng phần → output/tai-chinh/<tập>/final/p<N>[-ngang].mp4)
  python tools/tc/encode-ep.py <tập> full                  (nối p1..pN → <tập>-full-raw.mp4, hoặc <tập>-ngang-raw.mp4 nếu có --ngang)
  thêm --ngang: lấy khung từ <tập>/ngang (1920x1080), giọng và thời lượng vẫn từ <tập>/doc + <tập>/giong.
Sau đó: python tools/tc/brand.py attach <raw> publish/<tập>/<facebook-doc|youtube-ngang>/<tên>.mp4 [--land]"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent.parent; EP = sys.argv[1]; E = ROOT / "output/tai-chinh" / EP; FIN = E / "final"; FIN.mkdir(exist_ok=True)
FF = str(ROOT / ".tools/ffmpeg.exe"); FPS = 24; GAP = .4; SR = 48000; NG = "--ngang" in sys.argv; SD = E / ("ngang" if NG else "doc"); SFX = "-ngang" if NG else ""
LINES = json.loads((ROOT / "episodes/tai-chinh" / EP / "loi.json").read_text(encoding="utf-8")); NP = max(l["part"] for l in LINES)
def part(n):
    d = E / f"doc/p{n}"; dur = json.loads((d / "dur.json").read_text()); track = []; t = 0.0
    for i in dur:
        a, s = sf.read(E / f"giong/voice/{i}.wav"); a = a if a.ndim == 1 else a.mean(1); assert s == SR
        track += [a, np.zeros(int(GAP * SR))]; t += dur[i] + GAP
    sf.write(d / "narration.wav", np.concatenate(track), SR); shots = sorted(p.name for p in (SD / f"p{n}").glob("frames-*"))
    with open(d / f"frames{SFX}.txt", "w") as f:
        for sh in shots:
            mp = sorted((SD / f"p{n}" / sh).glob("*.mp4")); assert mp, f"thiếu video shot {sh}"
            for p in mp: f.write(f"file '{p.as_posix()}'\n")
    print(f"phần {n}: {len(shots)} shot, giọng {t:.1f}s"); out = FIN / f"p{n}{SFX}.mp4"
    r = subprocess.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", f"frames{SFX}.txt", "-i", "narration.wav", "-vf", f"fps={FPS},eq=saturation=1.05:contrast=1.03,vignette=PI/6,format=yuv420p",
        "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-shortest", str(out)], cwd=d, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stderr[-300:] if r.returncode else f"OK {out.name}")
if sys.argv[2] == "full":
    (FIN / "list.txt").write_text("".join(f"file 'p{i}{SFX}.mp4'\n" for i in range(1, NP + 1))); name = f"{EP}-ngang-raw.mp4" if NG else f"{EP}-full-raw.mp4"
    r = subprocess.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", name], cwd=FIN, capture_output=True, text=True); print(r.stderr[-200:] if r.returncode else f"OK {name}")
else:
    for a in sys.argv[2:]:
        if a.isdigit(): part(int(a))
