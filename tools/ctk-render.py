"""Chuyện Tôi Kể: dựng video 1920x1080, 24 fps, CRF 18 từ spec.json + img/ + voice/.
Dùng: python tools/ctk-render.py <epNN> [--preview]
  --preview: chỉ xuất khung mẫu (giữa mỗi shot) vào preview/ + bảng ghép, không dựng video.
Ra: episodes/chuyen-toi-ke/<epNN>/<epNN>.mp4 (+ timeline.json). Chuyển động: zoom/pan Bézier (smoothstep), rung, phụ đề lớn, nhạc nền hạ tiếng khi có lời."""
import json, math, subprocess, sys, time, wave
import numpy as np, cv2, soundfile as sf
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent)); import ctk_sfx as S
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
W, H, FPS = 1920, 1080, 24
FONT = "C:/Windows/Fonts/arialbd.ttf"; LEAD, TAIL, CARD = 0.9, 0.8, 3.0
ease = lambda p: p * p * (3 - 2 * p)

def load(ep):
    d = ROOT / "episodes" / "chuyen-toi-ke" / ep; spec = json.loads((d / "spec.json").read_text(encoding="utf-8")); return d, spec

VOICE = "voice"  # --voice <thư mục>: giọng thay thế (vd voice_lora_tn); câu LoRA đọc sai (bao-cao.json) tự lùi về voice/
LORA_VAI = None  # --lora-vai ke,..: chỉ các vai này dùng giọng thay thế, vai khác giữ Gemini
def voice_path(d, lid, who=None):
    if VOICE != "voice" and (LORA_VAI is None or who in LORA_VAI):
        br = d / VOICE / "bao-cao.json"
        bad = set()
        if br.exists():
            bad = {x["id"] for x in json.loads(br.read_text(encoding="utf-8")) if x.get("khop_lora", 1) <= 0.6 or x.get("thua_chu", 0) > 0}
        if lid not in bad and (d / VOICE / f"{lid}.wav").exists(): return d / VOICE / f"{lid}.wav"
        print(f"  câu {lid}: dùng Gemini dự phòng", flush=True)
    return d / "voice" / f"{lid}.wav"

def timeline(d, spec):
    t = LEAD; L = {}
    for l in spec["lines"]:
        a, sr = sf.read(str(voice_path(d, l["id"], l["who"])), dtype="float32"); dur = len(a) / sr
        L[l["id"]] = {"start": t, "end": t + dur, "audio": a, "sr": sr, "text": l["text"], "who": l["who"]}
        t += dur + max(0.15, float(l.get("pause_after", 0.3)))
    shots = []
    for k, sh in enumerate(spec["shots"]):
        s = 0.0 if k == 0 else L[sh["lines"][0]]["start"] - 0.05
        shots.append({**sh, "start": s})
    for k, sh in enumerate(shots): sh["end"] = shots[k + 1]["start"] if k + 1 < len(shots) else L[spec["lines"][-1]["id"]]["end"] + TAIL
    return L, shots, shots[-1]["end"] + CARD

_cache = {}
def image(d, iid):
    if iid not in _cache:
        if len(_cache) > 4: _cache.pop(next(iter(_cache)))
        im = cv2.cvtColor(cv2.imread(str(d / "img" / f"{iid}.png")), cv2.COLOR_BGR2RGB)
        k = 2880 / im.shape[1]; _cache[iid] = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    return _cache[iid]

def view(img, sh, tt):
    Hi, Wi = img.shape[:2]; p = min(1, max(0, (tt - sh["start"]) / max(0.1, sh["end"] - sh["start"]))); e = ease(p)
    fx, fy = sh.get("focus", [0.5, 0.5]); m = sh["motion"]; dx = dy = 0.0; shift = 0.0
    if m == "zoom_in": s = 1.0 + 0.14 * e
    elif m == "zoom_out": s = 1.14 - 0.14 * e
    elif m in ("pan_left", "pan_right"): s = 1.12; shift = (0.5 - e) * 0.08 * (1 if m == "pan_left" else -1)
    elif m == "punch":
        u = tt - sh["start"]; s = 1.0 + 0.22 * (1 - math.exp(-14 * u)); amp = 14 * math.exp(-9 * u); dx = amp * math.sin(u * 70); dy = amp * math.cos(u * 53)
    elif m == "shake":
        s = 1.06 + 0.02 * e; u = tt - sh["start"]; amp = 28 * math.exp(-5 * u); dx = amp * math.sin(u * 60); dy = amp * math.cos(u * 47)
    else: s = 1.0 + 0.035 * e
    w = Wi / s; h = w * 9 / 16
    if h > Hi: h = Hi; w = h * 16 / 9
    b = min(1.0, (s - 1) / 0.14 + 0.15 if m != "still" else 0.3) if m != "punch" else 1.0
    cx = Wi / 2 + (min(max(fx * Wi, w / 2), Wi - w / 2) - Wi / 2) * b + shift * Wi + dx
    cy = Hi / 2 + (min(max(fy * Hi, h / 2), Hi - h / 2) - Hi / 2) * b + dy
    cx = min(max(cx, w / 2), Wi - w / 2); cy = min(max(cy, h / 2), Hi - h / 2); k = W / w
    M = np.array([[k, 0, -(cx - w / 2) * k], [0, k, -(cy - h / 2) * k]], np.float32)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        c = (cur + " " + w).strip()
        if font.getlength(c) <= maxw or not cur: cur = c
        else: lines.append(cur); cur = w
    return lines + [cur]

_sub = {}
def subtitle(lid, text):
    if lid in _sub: return _sub[lid]
    for size in (54, 46, 40):
        font = ImageFont.truetype(FONT, size); ls = wrap(text, font, 1560)
        if len(ls) <= 2: break
    lh = int(size * 1.25); w = int(max(font.getlength(x) for x in ls)) + 40; h = lh * len(ls) + 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([0, 0, w, h], 18, fill=(0, 0, 0, 120))
    for i, x in enumerate(ls):
        dr.text((w / 2, 12 + i * lh + lh / 2), x, font=font, fill=(255, 255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0, 255))
    a = np.asarray(im).astype(np.float32); _sub[lid] = (a[..., :3], a[..., 3:] / 255.0, w, h); return _sub[lid]

def card(spec):
    im = Image.new("RGB", (W, H), (48, 35, 31)); dr = ImageDraw.Draw(im)
    dr.text((W / 2, H / 2 - 70), "CHUYỆN TÔI KỂ", font=ImageFont.truetype(FONT, 130), fill=(255, 214, 181), anchor="mm")
    t = spec["title"]; f = ImageFont.truetype(FONT, 52)
    for i, x in enumerate(wrap(t, f, 1500)[:2]): dr.text((W / 2, H / 2 + 60 + i * 70), x, font=f, fill=(255, 255, 255), anchor="mm")
    dr.text((W / 2, H / 2 + 230), f"Tập {int(spec['ep']):02d}", font=ImageFont.truetype(FONT, 44), fill=(217, 67, 50), anchor="mm")
    return np.asarray(im)

def audio(spec, L, shots, total):
    n = int(total * S.SR); voice = np.zeros(n, np.float32)
    for l in L.values():
        a = l["audio"]
        if l["sr"] != S.SR: a = np.interp(np.linspace(0, len(a), int(len(a) * S.SR / l["sr"]), endpoint=False), np.arange(len(a)), a)
        r = np.sqrt(np.mean(a ** 2)) + 1e-6; a = a * min(0.12 / r, 0.9 / (np.abs(a).max() + 1e-6)); i = int(l["start"] * S.SR); voice[i:i + len(a)] += a[:n - i]
    mus = S.music(spec["music"], total)
    sp = np.zeros(int(total * 100) + 1)
    for l in L.values(): sp[int(l["start"] * 100):int(l["end"] * 100) + 1] = 1
    sp = np.convolve(sp, np.hanning(41) / np.hanning(41).sum(), "same"); duck = np.interp(np.arange(n) / S.SR * 100, np.arange(len(sp)), sp)
    mus = mus * (0.20 - 0.11 * duck)
    mus[int((total - CARD - 0.3) * S.SR):] *= np.linspace(1, 0.3, n - int((total - CARD - 0.3) * S.SR))
    fx = np.zeros(n, np.float32); cnt = 0
    for sh in shots:
        for x in sh.get("sfx", []):
            a = S.sfx(x["name"]); at = sh["start"] + (0.05 if x["at"] == "start" else max(0.0, sh["end"] - len(a) / S.SR - 0.1)); i = int(max(0, at) * S.SR)
            fx[i:i + len(a)] += a[:max(0, n - i)] * 0.55; cnt += 1
    m = voice + mus + fx; m = np.tanh(m * 1.1) * 0.93; return m.astype(np.float32)

def main():
    global VOICE, LORA_VAI
    a = sys.argv[1:]; preview = "--preview" in a
    if "--voice" in a: VOICE = a[a.index("--voice") + 1]
    if "--lora-vai" in a: LORA_VAI = set(a[a.index("--lora-vai") + 1].split(","))
    ep = [x for x in a if not x.startswith("--") and x != VOICE and x != (a[a.index("--lora-vai") + 1] if "--lora-vai" in a else None)][0]
    d, spec = load(ep); L, shots, total = timeline(d, spec); nfr = int(math.ceil(total * FPS)); cd = card(spec)
    (d / "timeline.json").write_text(json.dumps({"total": total, "shots": [{k: v for k, v in s.items() if k != "sfx"} for s in shots]}, ensure_ascii=False, indent=1), encoding="utf-8")
    lines_at = sorted(L.items(), key=lambda kv: kv[1]["start"])
    def frame(fi):
        tt = fi / FPS
        if tt >= total - CARD:
            f = cd.copy(); u = tt - (total - CARD)
            if u < 0.4: f = (f * ease(u / 0.4) + _last * (1 - ease(u / 0.4))).astype(np.uint8)
            if u > CARD - 0.5: f = (f * (1 - ease((u - (CARD - 0.5)) / 0.5))).astype(np.uint8)
            return f
        sh = next(s for s in shots if s["start"] <= tt < s["end"] + 1e-9) if tt < shots[-1]["end"] else shots[-1]
        f = view(image(d, sh["image"]), sh, tt)
        for lid, l in lines_at:
            if l["start"] - 0.05 <= tt <= l["end"] + 0.18:
                rgb, al, w, h = subtitle(lid, l["text"]); x0 = (W - w) // 2; y0 = H - 70 - h
                reg = f[y0:y0 + h, x0:x0 + w].astype(np.float32); f[y0:y0 + h, x0:x0 + w] = (reg * (1 - al) + rgb * al).astype(np.uint8); break
        if tt < 0.5: f = (f * ease(tt / 0.5)).astype(np.uint8)
        return f
    global _last; _last = np.zeros((H, W, 3), np.uint8)
    if preview:
        out = d / "preview"; out.mkdir(exist_ok=True); sheet = []
        for k, sh in enumerate(shots):
            fr = frame(int((sh["start"] + sh["end"]) / 2 * FPS)); cv2.imwrite(str(out / f"shot{k:02d}.jpg"), cv2.cvtColor(fr, cv2.COLOR_RGB2BGR)); sheet.append(cv2.resize(fr, (480, 270)))
        cols = 4; rows = (len(sheet) + cols - 1) // cols; sh_img = np.zeros((rows * 270, cols * 480, 3), np.uint8)
        for i, s in enumerate(sheet): sh_img[(i // cols) * 270:(i // cols + 1) * 270, (i % cols) * 480:(i % cols + 1) * 480] = s
        cv2.imwrite(str(out / "sheet.jpg"), cv2.cvtColor(sh_img, cv2.COLOR_RGB2BGR)); print(f"preview: {len(shots)} shot, tổng {total:.1f}s ({total/60:.1f} phút)"); return
    wav = d / "mix.wav"; sf.write(str(wav), audio(spec, L, shots, total), S.SR)
    import imageio_ffmpeg; mp4 = d / f"{ep}.mp4"
    p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", str(mp4)], stdin=subprocess.PIPE)
    t0 = time.time(); last_shot = None
    for fi in range(nfr):
        fr = frame(fi); _last = fr if fi < nfr - int(CARD * FPS) else _last
        p.stdin.write(fr.tobytes())
        if fi % 480 == 0: print(f"  khung {fi}/{nfr} ({time.time()-t0:.0f}s)", flush=True)
    p.stdin.close(); p.wait(); print(f"XONG {mp4} {total/60:.1f} phút, {time.time()-t0:.0f}s dựng", flush=True)

if __name__ == "__main__": main()
