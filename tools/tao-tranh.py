"""Tạo tranh minh hoạ bằng Gemini (mô hình ảnh). Dùng:
  python tools/tao-tranh.py <thư-mục-ra> <ten>=<prompt> [<ten>=<prompt> ...] [--model gemini-3.1-flash-image] [--ref anh.png]
Xoay vòng các khoá trong .gemini (như tao-giong.py), gặp 429 thì thử khoá/mô hình kế. Ảnh tham chiếu (--ref) dùng để giữ nhân vật nhất quán."""
import base64, json, sys, time, urllib.request, urllib.error
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
MODELS = ["gemini-3.1-flash-image", "gemini-3-pro-image", "gemini-2.5-flash-image"]
STYLE = ("Hand-drawn 2D web-cartoon illustration, 16:9. Clean bold dark-brown outlines, soft cel shading with gentle gradients and light "
         "highlights, rich painterly background with depth (layered trees, clouds with soft shading, light rays), vibrant but harmonious colors, "
         "expressive funny faces, cute simple rounded character design. NO text, NO letters, NO watermark, NO subtitles.")

def keys():
    out = []
    for f in (Path("D:/Projects/VIDEOS-GENERATE/video-studio/.gemini/key"), ROOT / ".gemini" / "keys"):
        if f.exists():
            for l in f.read_text().splitlines():
                l = l.strip()
                if l and not l.startswith("#") and l not in out: out.append(l)
    return out

def gen(prompt, refs, models):
    parts = [{"inline_data": {"mime_type": "image/png", "data": base64.b64encode(Path(r).read_bytes()).decode()}} for r in refs]
    parts.append({"text": prompt})
    body = json.dumps({"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "16:9"}}}).encode()
    last = ""
    for m in models:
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
                last = f"{m}: HTTP {e.code} {e.read().decode('utf-8','replace')[:140]}"
                if e.code not in (429, 403, 503): break
            except Exception as e: last = f"{m}: {e}"
    raise RuntimeError(last)

if __name__ == "__main__":
    a = sys.argv[1:]; out = Path(a.pop(0)); out.mkdir(parents=True, exist_ok=True)
    models = MODELS; refs = []
    if "--model" in a: i = a.index("--model"); models = [a[i + 1]]; del a[i:i + 2]
    while "--ref" in a: i = a.index("--ref"); refs.append(a[i + 1]); del a[i:i + 2]
    for it in a:
        name, prompt = it.split("=", 1)
        t0 = time.time()
        try:
            img, m = gen(STYLE + " " + prompt, refs, models)
            (out / f"{name}.png").write_bytes(img); print(f"✔ {name} ({m}, {time.time()-t0:.0f}s, {len(img)//1024} KB)")
        except Exception as e: print(f"✘ {name}: {e}")
