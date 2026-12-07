"""Cắt video NGẮN khung dọc 9:16 (TikTok / Reels / Shorts) từ các phần của một tập, mỗi đoạn tự đứng được:
   [thẻ mở có câu hỏi + "PHẦN n/7"] + [đoạn cắt] + [thẻ kết có câu chốt + "Xem tiếp: …"]. KHÔNG phụ đề.
  python tools/tc/shorts.py   (TC_EP mặc định ep01)
Cần: output/tai-chinh/<tập>/final/p<N>.mp4 (python tools/tc/encode.py 1 2 3 4 5 6 7) ; thẻ: python tools/tc/brand.py cards
Nguồn nội dung: episodes/tai-chinh/<tập>/shorts.json (tiêu đề, câu mở, câu chốt, điểm cắt); giọng thẻ: giong-kaggle.py từ loi-shorts.json.
Ra: publish/<tập>/shorts/short-NN-<tên>.mp4 + dang-bai.md. Mốc cắt tính từ dur.json: câu bắt đầu ở tổng (thời lượng + 0,4 s nghỉ) các câu trước."""
import json, os, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent.parent; EP = os.environ.get("TC_EP", "ep01"); E = ROOT / "output/tai-chinh" / EP
FF = str(ROOT / ".tools/ffmpeg.exe"); OUT = ROOT / "publish" / EP / "shorts"; CARDS = E / "shorts-cards"; GAP = .4
META = json.loads((ROOT / "episodes/tai-chinh" / EP / "shorts.json").read_text(encoding="utf-8")); TOTAL = len(META["clips"]); EPN = int(EP.replace("ep", "") or 1)
def run(*a, **k):
    r = subprocess.run([FF, "-y", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", **k)
    if r.returncode: print(r.stderr[-500:]); sys.exit(1)
def secs(p):
    h, m, x = subprocess.run([FF, "-i", str(p)], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("Duration: ")[1][:11].split(":"); return int(h) * 3600 + int(m) * 60 + float(x)
OUT.mkdir(parents=True, exist_ok=True)
for f in OUT.glob("short-*.mp4"): f.unlink()
ENC = ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "1"]
post = [f"# Nội dung đăng bài (TikTok / Reels / Shorts) — {META['series']}\n", "Quy ước: cùng tiêu đề kiểu [Tập n – Phần k/7]; ghim comment link bản đầy đủ + short kế tiếp.\n"]
for c in META["clips"]:
    n, p = c["n"], c["part"]; dur = json.loads((E / f"doc/p{p}" / "dur.json").read_text()); t = 0.0; s = e = None
    for i, d in dur.items():
        if i == c["from"]: s = t
        if i == c["to"]: e = t + d
        t += d + GAP
    src = E / f"final/p{p}.mp4"; assert src.exists(), f"thiếu {src}: chạy tools/tc/encode.py {p}"
    name = f"short-{n:02d}-{c['slug']}"; run("-ss", f"{s:.3f}", "-i", str(src), "-t", f"{e - s:.3f}", "-vf", "fps=24,format=yuv420p", *ENC, f"_{name}.mp4", cwd=OUT)
    parts = ([CARDS / f"open-{n:02d}.mp4"] if c["hook"] else []) + [OUT / f"_{name}.mp4", CARDS / f"end-{n:02d}.mp4"]
    for x in parts: assert x.exists(), f"thiếu {x}: chạy python tools/tc/brand.py cards"
    (OUT / "list.txt").write_text("".join(f"file '{x.as_posix()}'\n" for x in parts)); run("-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", f"{name}.mp4", cwd=OUT); (OUT / f"_{name}.mp4").unlink()
    tot = (e - s) + sum(secs(x) for x in parts if x.parent == CARDS)
    print(f"{name}: cắt {e - s:.1f}s, tổng ~{tot:.0f}s")
    post.append(f"## {n}. [Tập {EPN} – Phần {c['part']}/{TOTAL}] {c['title']}\n- Câu mở: {c['hook'] or '(đoạn cắt tự mở bằng câu hỏi)'}\n- Câu chốt: {c['closer']}\n- Mô tả: {c['title']}. Xem bản đầy đủ trên kênh SAU ĐỒNG TIỀN.\n- Hashtag: #SauĐồngTiền #NgânHàng #TàiChính #LãiSuất #TiếtKiệm\n")
(OUT / "dang-bai.md").write_text("\n".join(post), encoding="utf-8")
for f in OUT.glob("list.txt"): f.unlink()
print("OK", OUT)
