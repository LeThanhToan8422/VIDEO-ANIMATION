"""Vẽ ảnh nhân vật bằng Gemini (mô hình ảnh) với ảnh tham chiếu, KHÔNG thêm phong cách cũ. Dùng:
  python tools/tao-nhan-vat.py <thư-mục-ra> --ratio 3:4 --ref a.png [--ref b.png] ten=<prompt> [ten=<prompt> ...]
Xoay vòng khoá trong .gemini/key (và khoá video-studio), gặp 429 thì thử khoá/mô hình kế."""
import base64, json, sys, time, urllib.request, urllib.error
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
MODELS = ["gemini-3.1-flash-image", "gemini-3-pro-image", "gemini-2.5-flash-image"]

def keys():
    out = []
    for f in (Path("D:/Projects/VIDEOS-GENERATE/video-studio/.gemini/key"), ROOT / ".gemini" / "keys"):
        if f.exists():
            for l in f.read_text().splitlines():
                l = l.strip()
                if l and not l.startswith("#") and l not in out: out.append(l)
    return out

def gen(prompt, refs, ratio):
    parts = [{"inline_data": {"mime_type": "image/png", "data": base64.b64encode(Path(r).read_bytes()).decode()}} for r in refs]
    parts.append({"text": prompt})
    body = json.dumps({"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": ratio}}}).encode()
    last = ""
    for m in MODELS:
        for k in keys():
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", data=body, headers={"x-goog-api-key": k, "Content-Type": "application/json"})
            try:
                d = json.load(urllib.request.urlopen(req, timeout=180))
                for c in d.get("candidates", []):
                    for p in c.get("content", {}).get("parts", []):
                        inl = p.get("inlineData") or p.get("inline_data")
                        if inl: return base64.b64decode(inl["data"]), m
                last = f"{m}: không có ảnh ({str(d)[:160]})"
            except urllib.error.HTTPError as e:
                last = f"{m}: HTTP {e.code} {e.read().decode('utf-8', 'replace')[:140]}"
                if e.code not in (429, 403, 503): break
            except Exception as e: last = f"{m}: {e}"
    raise RuntimeError(last)

if __name__ == "__main__":
    a = sys.argv[1:]; out = Path(a.pop(0)); out.mkdir(parents=True, exist_ok=True); refs = []; ratio = "3:4"
    if "--ratio" in a: i = a.index("--ratio"); ratio = a[i + 1]; del a[i:i + 2]
    while "--ref" in a: i = a.index("--ref"); refs.append(a[i + 1]); del a[i:i + 2]
    for it in a:
        name, prompt = it.split("=", 1); t0 = time.time()
        try:
            img, m = gen(prompt, refs, ratio); (out / f"{name}.png").write_bytes(img); print(f"✔ {name} ({m}, {time.time() - t0:.0f}s, {len(img) // 1024} KB)")
        except Exception as e: print(f"✘ {name}: {e}")
