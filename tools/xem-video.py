"""Xem video tham khảo: tải video → cắt ảnh theo cảnh (bảng ảnh có mốc giờ) → lời thoại có mốc giờ → Gemini xem cả video và phân tích.
Chỉ để HỌC KỸ THUẬT (thiết kế nhân vật, dựng gag, nhịp, âm thanh). Không chép nội dung, không lưu/nhái giọng người khác.

Dùng:
  .venv-tts/Scripts/python tools/xem-video.py <link YouTube | file.mp4> [--ten ten-ngan] [--hoi "câu hỏi thêm"] [--khong-ai] [--tu 0 --den 300]
Kết quả: tham-khao/<tên>/
  video.mp4 · loi-thoai.txt (mm:ss lời) · canh/*.jpg (1 ảnh mỗi cảnh) · bang-anh-N.jpg (12 ảnh/bảng, có mốc giờ) · phan-tich.md (Gemini)
"""
import base64, importlib.util, json, re, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = ROOT / ".venv-tts" / "Scripts"
spec = importlib.util.spec_from_file_location("tg", ROOT / "tools" / "tao-giong.py"); tg = importlib.util.module_from_spec(spec); spec.loader.exec_module(tg)
MODELS = ["gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.5-flash", "gemini-3-flash-preview", "gemini-flash-latest"]
API = "https://generativelanguage.googleapis.com"


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def arg(name, d=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else d


def mmss(s):
    return f"{int(s // 60):02d}:{s % 60:04.1f}"


# ---------- 1. tải video + phụ đề ----------
def download(src, out):
    if Path(src).exists():
        subprocess.run([ffmpeg(), "-loglevel", "error", "-y", "-i", src, "-c", "copy", str(out / "video.mp4")], check=True); return
    # --js-runtimes node + gói yt-dlp-ejs: cần để giải thử thách JS của YouTube. -i: lỗi tải phụ đề không làm hỏng việc tải video
    subprocess.run([str(PY / "yt-dlp.exe"), "--js-runtimes", "node", "-i", "-f", "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720]/b", "--merge-output-format", "mp4",
                    "--ffmpeg-location", ffmpeg(), "--write-subs", "--write-auto-subs", "--sub-langs", "vi.*,vi,en.*",
                    "--sub-format", "vtt", "-o", str(out / "video.%(ext)s"), "--no-playlist", src])
    if not (out / "video.mp4").exists(): sys.exit("Không tải được video (xem lỗi yt-dlp ở trên)")


def subs(out):
    vtt = sorted(out.glob("video*.vtt"), key=lambda f: (".vi" not in f.name, len(f.name)))
    if not vtt: return None
    rows, last = [], ""
    for blk in vtt[0].read_text(encoding="utf-8", errors="replace").split("\n\n"):
        m = re.search(r"(\d+):(\d+):([\d.]+) -->", blk)
        if not m: continue
        t = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
        txt = " ".join(re.sub(r"<[^>]+>", "", l).strip() for l in blk.split("\n") if "-->" not in l and not l.startswith(("WEBVTT", "Kind", "Language"))).strip()
        if txt and txt != last and not last.endswith(txt): rows.append(f"{mmss(t)}  {txt}"); last = txt
    return "\n".join(rows)


# ---------- 2. cắt ảnh theo cảnh ----------
def scenes(out, t0, t1, thr=0.32, every=6.0):
    d = out / "canh"; d.mkdir(exist_ok=True)
    for f in d.glob("*.jpg"): f.unlink()
    rng = ["-ss", str(t0)] + (["-to", str(t1)] if t1 else [])
    r = subprocess.run([ffmpeg(), "-hide_banner", *rng, "-i", str(out / "video.mp4"), "-vf", f"select='gt(scene,{thr})',showinfo", "-vsync", "vfr", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    ts = [t0 + float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    # thêm mốc đều đặn để cảnh dài vẫn có ảnh; bỏ mốc quá sát nhau
    probe = subprocess.run([ffmpeg(), "-i", str(out / "video.mp4")], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", probe).groups(); total = int(h) * 3600 + int(m) * 60 + float(s)
    end = min(total, t1 or total)
    cand = sorted(set([round(t0 + 0.3, 1)] + [round(t + 0.25, 1) for t in ts] + [round(x, 1) for x in frange(t0 + every, end, every)]))
    keep = []
    for t in cand:
        if t < end and (not keep or t - keep[-1] >= 1.2): keep.append(t)
    for t in keep:
        subprocess.run([ffmpeg(), "-loglevel", "error", "-y", "-ss", str(t), "-i", str(out / "video.mp4"), "-frames:v", "1", "-vf", "scale=640:-2", "-q:v", "4", str(d / f"{t:07.1f}.jpg")])
    return keep, total


def frange(a, b, s):
    while a < b: yield a; a += s


def sheets(out):
    from PIL import Image, ImageDraw
    fs = sorted((out / "canh").glob("*.jpg"))
    for f in out.glob("bang-anh-*.jpg"): f.unlink()
    for s in range(0, len(fs), 12):
        im0 = Image.open(fs[0]); w, h = im0.size
        sheet = Image.new("RGB", (3 * w, 4 * h), "white"); d = ImageDraw.Draw(sheet)
        for k, f in enumerate(fs[s:s + 12]):
            x, y = (k % 3) * w, (k // 3) * h; sheet.paste(Image.open(f).convert("RGB").resize((w, h)), (x, y))
            d.rectangle([x, y, x + 80, y + 22], fill="black"); d.text((x + 5, y + 5), mmss(float(f.stem)), fill="yellow")
        sheet.save(out / f"bang-anh-{s // 12}.jpg", quality=80)
    return (len(fs) + 11) // 12


# ---------- 3. Gemini xem video ----------
def upload(path, key):
    size = path.stat().st_size
    req = urllib.request.Request(f"{API}/upload/v1beta/files", data=json.dumps({"file": {"display_name": path.parent.name}}).encode(), method="POST",
                                 headers={"x-goog-api-key": key, "X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
                                          "X-Goog-Upload-Header-Content-Length": str(size), "X-Goog-Upload-Header-Content-Type": "video/mp4", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r: url = r.headers["X-Goog-Upload-URL"]
    req = urllib.request.Request(url, data=path.read_bytes(), method="POST", headers={"X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"})
    with urllib.request.urlopen(req, timeout=600) as r: f = json.loads(r.read())["file"]
    for _ in range(60):
        if f.get("state") == "ACTIVE": return f
        time.sleep(5)
        with urllib.request.urlopen(urllib.request.Request(f"{API}/v1beta/{f['name']}", headers={"x-goog-api-key": key}), timeout=60) as r: f = json.loads(r.read())
    raise RuntimeError("Gemini xử lý video quá lâu")


PROMPT = """Bạn là đạo diễn hoạt hình hài. Xem KỸ video này (cả hình lẫn âm thanh) để giúp một kênh hoạt hình hài tiếng Việt HỌC KỸ THUẬT (không chép nội dung).
Trả lời bằng tiếng Việt, dạng Markdown, có mốc thời gian mm:ss:
1. Tóm tắt 3 câu: thể loại, cấu trúc, nhịp.
2. THIẾT KẾ NHÂN VẬT: hình khối và tỉ lệ đầu/thân, mắt, miệng, mũi, tóc, tay chân, màu sắc, độ dày nét viền, mức độ đơn giản; vì sao kiểu thiết kế này hợp với hài. Mô tả đủ chi tiết để vẽ lại một nhân vật CÙNG PHONG CÁCH (không phải cùng nhân vật).
3. BIỂU CẢM & CHUYỂN ĐỘNG: các kiểu mặt khi hoảng/khóc/cười/đơ…, mức độ biến dạng, kiểu chuyển động (giật cục theo khung hay mượt, có squash/stretch không), số khung hình/giây ước lượng.
4. BẢNG GAG: | mm:ss | lời/âm thanh | hình trên màn hình | kỹ thuật gây cười |  — liệt kê ít nhất 12 khoảnh khắc buồn cười nhất.
5. DỰNG & CAMERA: độ dài trung bình mỗi cảnh, kiểu cắt, zoom, chữ trên màn hình, meme/ảnh chèn, phông nền.
6. ÂM THANH: giọng đọc (nhịp, cách nhấn), hiệu ứng âm thanh dùng ở đâu, nhạc nền, khoảng lặng.
7. 10 BÀI HỌC cụ thể mà kênh hoạt hình 3D toon (three.js) có thể áp dụng ngay.
{extra}"""


def err(e):
    try: return f"{e} · " + e.read().decode()[:160].replace(chr(10), " ")
    except Exception: return str(e)[:160]


def analyze(out, extra):
    path = out / "video-ai.mp4"
    if not path.exists():  # bản nhẹ cho Gemini: 480p, 1 kênh âm
        subprocess.run([ffmpeg(), "-loglevel", "error", "-y", "-i", str(out / "video.mp4"), "-vf", "scale=-2:480", "-r", "15", "-c:v", "libx264", "-crf", "30",
                        "-preset", "veryfast", "-c:a", "aac", "-b:a", "64k", "-ac", "1", str(path)], check=True)
    last = None
    for key in tg.keys():
        try:
            f = upload(path, key)
        except Exception as e:
            last = e; print(f"   ⚠ tải lên: {err(e)}", flush=True); continue
        for m in MODELS:
            try:
                body = {"contents": [{"parts": [{"fileData": {"mimeType": "video/mp4", "fileUri": f["uri"]}},
                                                {"text": PROMPT.format(extra=("8. CÂU HỎI THÊM: " + extra) if extra else "")}]}],
                        "generationConfig": {"temperature": 0.4}}
                req = urllib.request.Request(f"{API}/v1beta/models/{m}:generateContent", data=json.dumps(body).encode(),
                                             headers={"Content-Type": "application/json", "x-goog-api-key": key})
                with urllib.request.urlopen(req, timeout=900) as r:
                    txt = "".join(p.get("text", "") for p in json.loads(r.read())["candidates"][0]["content"]["parts"])
                return f"<!-- model: {m} -->\n" + txt
            except Exception as e:
                last = e; print(f"   ⚠ {m}: {err(e)}", flush=True)
    return f"(lỗi phân tích: {last})"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    src = next(a for a in sys.argv[1:] if not a.startswith("--") and sys.argv[sys.argv.index(a) - 1] not in ("--ten", "--hoi", "--tu", "--den"))
    name = arg("--ten") or (re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{6,})", src) or re.search(r"([\w-]+)\.\w+$", src))[1]
    out = ROOT / "tham-khao" / name; out.mkdir(parents=True, exist_ok=True)
    if not (out / "video.mp4").exists():
        print("⬇ tải video…", flush=True); download(src, out)
    s = subs(out)
    if s: (out / "loi-thoai.txt").write_text(s, encoding="utf-8")
    t0, t1 = float(arg("--tu", 0)), (float(arg("--den")) if arg("--den") else None)
    if "--chi-ai" in sys.argv: keep, total, n = [], 0, 0
    else: keep, total = scenes(out, t0, t1); n = sheets(out)
    print(f"🎞  {mmss(total)} · {len(keep)} cảnh → {n} bảng ảnh · lời thoại: {'có' if s else 'không có phụ đề'}", flush=True)
    if "--khong-ai" not in sys.argv:
        print("🤖 Gemini đang xem video…", flush=True)
        (out / "phan-tich.md").write_text(analyze(out, arg("--hoi")), encoding="utf-8")
    print(f"✔ {out}")


if __name__ == "__main__":
    main()
