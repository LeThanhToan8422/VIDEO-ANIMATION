"""Đọc cả một tập bằng ElevenLabs (mỗi câu một lần gọi, lưu đệm để không tốn lượt khi chạy lại).
Dùng:  python tools/tao-giong-eleven.py <tập> [--thu N]   (--thu N: chỉ đọc N câu đầu để thử)
Cần:   .elevenlabs/key (khóa API, nằm ngoài Git) và episodes/<tập>/giong-eleven.json:
       {"model": "eleven_v4", "settings": {...}, "voices": {"nk": "<voice_id>", ...}}
Ra:    episodes/<tập>/voice/NNN.wav (mono 44.1k) + bộ nhớ đệm .cache/giong-eleven/<tập>/ (mp3 gốc)
Chỉ dùng giọng thư viện/giọng được phép; KHÔNG nhân bản giọng người thật. Mỗi video chỉ một engine. Đã trừ hạn mức: kiểm tra trước khi chạy."""
import hashlib, json, re, subprocess, sys, urllib.error, urllib.request
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
FF = ROOT / ".venv-tts/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"
KEY = (ROOT / ".elevenlabs" / "key").read_text().strip()


def api(method, path, body=None):
    req = urllib.request.Request("https://api.elevenlabs.io" + path, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"xi-api-key": KEY, "Content-Type": "application/json"}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def main():
    ep = sys.argv[1]; lim = int(sys.argv[sys.argv.index("--thu") + 1]) if "--thu" in sys.argv else None
    d = ROOT / "episodes" / ep; cfg = json.loads((d / "giong-eleven.json").read_text(encoding="utf-8"))
    out = d / "voice"; out.mkdir(parents=True, exist_ok=True); cache = ROOT / ".cache" / "giong-eleven" / ep; cache.mkdir(parents=True, exist_ok=True)
    rows = []
    for l in (d / "script.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^([a-z0-9]+) *(\((.*?)\))? *:(.*)$", l)
        if m: rows.append((m.group(1), re.sub(r"\s+", " ", m.group(4).replace("*", "")).strip(), m.group(3) or ""))
    if lim: rows = rows[:lim]
    s, b = api("GET", "/v1/user/subscription"); sub = json.loads(b); left = sub["character_limit"] - sub["character_count"]
    def kh(c, t): return hashlib.sha1(f"{cfg['voices'][c]}|{t}|{json.dumps(cfg['settings'], sort_keys=True)}|{cfg['model']}".encode()).hexdigest()[:16]
    need = sum(len(t) for c, t, _ in rows if not (cache / (kh(c, t) + ".mp3")).exists())
    print(f"hạn mức còn {left}, cần {need} ký tự")
    if need > left: sys.exit("⛔ không đủ hạn mức, dừng (không đọc dở để khỏi trộn engine)")
    for i, (c, t, par) in enumerate(rows, 1):
        mp3 = cache / f"{kh(c, t)}.mp3"
        if not mp3.exists():
            st, data = api("POST", f"/v1/text-to-speech/{cfg['voices'][c]}?output_format=mp3_44100_128",
                           {"text": t, "model_id": cfg["model"], "language_code": "vi", "voice_settings": cfg["settings"]})
            if st != 200: sys.exit(f"⛔ câu {i}: HTTP {st} {data[:200]!r}")
            mp3.write_bytes(data)
        subprocess.run([str(FF), "-y", "-loglevel", "error", "-i", str(mp3), "-ar", "44100", "-ac", "1", str(out / f"{i:03d}.wav")], check=True)
        print(f"✔ {i:03d} {c:5s} {t[:60]}", flush=True)
    print("Xong:", len(rows), "câu ElevenLabs")


if __name__ == "__main__":
    main()
