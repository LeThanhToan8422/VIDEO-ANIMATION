"""Cắt video NGẮN khung dọc 9:16 (TikTok / Reels / Shorts) từ các phần của EP01, mỗi đoạn tự đứng được, + thẻ kết 3 s.
  python tools/tc/shorts.py        (cần: python tools/tc/encode.py 1 2 3 4 5 6 7  để có output/tai-chinh/<tập>/final/p<N>.mp4; python tools/tc/brand.py short để có thẻ kết)
Ra: publish/<tập>/shorts/short-NN-<tên>.mp4 (KHÔNG phụ đề, theo quy tắc dự án) + dang-bai.md.
Mốc cắt tính từ dur.json: mỗi câu bắt đầu ở tổng (thời lượng câu + 0,4 s nghỉ) của các câu trước — cùng cách tc-encode ghép."""
import json, os, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent.parent; EP = os.environ.get("TC_EP", "ep01"); E = ROOT / "output/tai-chinh" / EP; BRAND = ROOT / "output/tai-chinh/brand"; FF = str(ROOT / ".tools/ffmpeg.exe"); OUT = ROOT / "publish" / EP / "shorts"; GAP = .4
# (phần, câu đầu, câu cuối, tên, câu mở trên TikTok)
CLIPS = [(1, "P01", "P12", "100-trieu-gui-ngan-hang", "Bạn gửi 100 triệu vào ngân hàng. Vậy ngân hàng làm gì với số tiền đó?"),
         (2, "Q201", "Q208", "tien-gui-la-khoan-no", "Tiền bạn gửi lại là KHOẢN NỢ của ngân hàng?"),
         (3, "Q303", "Q311", "chenh-lech-lai-suat", "Lãi huy động 4%, cho vay 9%: ngân hàng lời bao nhiêu?"),
         (4, "Q401", "Q410", "nguon-thu-ngoai-lai", "Ngân hàng không chỉ kiếm tiền từ lãi cho vay"),
         (5, "Q502", "Q510", "ngan-hang-tao-ra-tien", "Ngân hàng cho vay bằng tiền của ai?"),
         (6, "Q603", "Q615", "vi-sao-ngan-hang-pha-san", "Vì sao ngân hàng kiếm nhiều tiền vẫn có thể phá sản?"),
         (7, "Q701", "Q709", "tong-ket", "Ngân hàng thực sự kiếm tiền từ tiền gửi của bạn thế nào?")]
def run(*a, **k):
    r = subprocess.run([FF, "-y", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", **k)
    if r.returncode: print(r.stderr[-500:]); sys.exit(1)
OUT.mkdir(parents=True, exist_ok=True); end = BRAND / "end-short.mp4"; assert end.exists(), "chạy: python tools/tc/brand.py short"; post = ["# Nội dung đăng bài (TikTok / Reels / Shorts)\n"]
ENC = ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "1"]
for n, (p, a, b, slug, hook) in enumerate(CLIPS, 1):
    dur = json.loads((E / f"doc/p{p}" / "dur.json").read_text()); t = 0.0; s = e = None
    for i, d in dur.items():
        if i == a: s = t
        if i == b: e = t + d
        t += d + GAP
    src = E / f"final/p{p}.mp4"; assert src.exists(), f"thiếu {src}: chạy tools/tc/encode.py {p}"
    name = f"short-{n:02d}-{slug}"
    run("-ss", f"{s:.3f}", "-i", str(src), "-t", f"{e - s:.3f}", "-vf", "fps=24,format=yuv420p", *ENC, f"_{name}.mp4", cwd=OUT)
    (OUT / "list.txt").write_text(f"file '_{name}.mp4'\nfile '{end.as_posix()}'\n"); run("-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", f"{name}.mp4", cwd=OUT); (OUT / f"_{name}.mp4").unlink()
    print(f"{name}: {e - s:.1f}s + 3s thẻ kết")
    post.append(f"## {n}. {slug}  ({e - s + 3:.0f} s)\n- Câu mở/tiêu đề: {hook}\n- Mô tả: {hook} Xem bản đầy đủ trên kênh SAU ĐỒNG TIỀN.\n- Hashtag: #SauĐồngTiền #NgânHàng #TàiChính #LãiSuất #TiếtKiệm\n")
(OUT / "dang-bai.md").write_text("\n".join(post), encoding="utf-8")
for f in OUT.glob("list.txt"): f.unlink()
print("OK", OUT)
