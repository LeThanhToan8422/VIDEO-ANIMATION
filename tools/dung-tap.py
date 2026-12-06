"""Dựng tập 3: ảnh + giọng + SFX + phụ đề -> mp4 1920x1080 24fps CRF 18.
  python tools/dung-ep03.py                       # cả tập -> episodes/ep03/dung/ep03.mp4
  python tools/dung-ep03.py --chi s1,s5 --ra mau  # chỉ các cảnh s1,s5 -> dung/mau.mp4 (render thử)
Đọc: episodes/ep03/{thoai.txt,dung.txt,voice/,anh/}, nhan-vat-moi/kbc/ (cận mặt biểu cảm), assets/sfx/.
Chuyển động nhân vật: tuỳ chọn act=talk|jump|pop|shake|droop|sway trên dòng L (cần mask: python tools/hoat-hinh.py mask episodes/ep03/anh episodes/ep03/mask <id>...).
Chuyển động máy quay: zoom/lia chậm theo từng đoạn cùng ảnh; rung khi mv=shake. Lặng giữa/trong lời được nén (tránh ngắt quá dài)."""
import argparse, concurrent.futures as cf, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageFilter
import imageio_ffmpeg, importlib.util
_ns = importlib.util.spec_from_file_location("nen_am_thanh", Path(__file__).resolve().parent / "nen-am-thanh.py"); NEN = importlib.util.module_from_spec(_ns); _ns.loader.exec_module(NEN)
_hs = importlib.util.spec_from_file_location("hoat_hinh", Path(__file__).resolve().parent / "hoat-hinh.py"); HH = importlib.util.module_from_spec(_hs); _hs.loader.exec_module(HH)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent; EP = __import__("os").environ.get("TAP", "ep03"); E = ROOT / "episodes" / EP; W = E / "dung"
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; FPS = 24; VW, VH = 1920, 1080
GAP, GAP_DAN, GAP_SCENE = 0.35, 0.5, 0.7

def lines():
    d = {}
    for l in (E / "thoai.txt").read_text(encoding="utf-8").splitlines():
        if l.strip() and not l.startswith("#"): i, r, t = l.split("|", 2); d[i] = (r, t.strip())
    return d
def events(chi):
    out = []
    for l in (E / "dung.txt").read_text(encoding="utf-8").splitlines():
        if not l.strip() or l.startswith("#"): continue
        p = l.split("|"); opt = dict(kv.split("=", 1) for kv in (p[3].split(";") if len(p) > 3 and p[3] and p[0] != "T" else []))
        opt.pop("act", None)  # người dùng bỏ chuyển động nhân vật (ảnh bị vỡ)
        if p[0] == "L": ev = {"k": "L", "id": p[1], "img": p[2], "o": opt, "sc": p[1].split("_")[0]}
        elif p[0] == "T": ev = {"k": "B", "img": p[1], "dur": float(p[2]), "o": {}, "sc": None, "title": p[3]}
        else: ev = {"k": "B", "img": p[1], "dur": float(p[2]), "o": opt, "sc": None}
        out.append(ev)
    sc = None  # cảnh của đoạn B = cảnh của lời gần nhất phía sau (để lọc --chi)
    for ev in reversed(out):
        if ev["sc"]: sc = ev["sc"]
        else: ev["sc"] = sc
    return [e for e in out if not chi or e["sc"] in chi]

def prep(path):
    a, sr = sf.read(str(path), dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    if sr != SR: a = np.interp(np.linspace(0, len(a) - 1, int(len(a) * SR / sr)), np.arange(len(a)), a).astype("float32")
    idx = np.where(np.abs(a) > 0.008)[0]
    if len(idx): a = a[max(0, idx[0] - 600): idx[-1] + 900]
    fr = 480; n = len(a) // fr; rms = np.sqrt((a[:n * fr].reshape(n, fr) ** 2).mean(1)); sil = rms < 0.005; keep = []; i = 0
    while i < n:  # nén khoảng lặng trong câu dài hơn 0.4s về 0.25s
        if sil[i]:
            j = i
            while j < n and sil[j]: j += 1
            run = j - i; keep += list(range(i, i + (min(run, 25) if run > 40 else run))); i = j
        else: keep.append(i); i += 1
    a = np.concatenate([a[k * fr:(k + 1) * fr] for k in keep] + [a[n * fr:]]) if keep else a
    act = a[np.abs(a) > 0.01]; g = 0.09 / max(1e-4, float(np.sqrt((act ** 2).mean()) if len(act) else 0.09)); a = a * g
    pk = np.abs(a).max(); return (a * (0.95 / pk) if pk > 0.95 else a).astype("float32")
def thought(a):  # vọng nhẹ + trầm nhẹ cho suy nghĩ trong đầu
    k = np.ones(5, dtype="float32") / 5; b = np.convolve(a, k, mode="same")
    o = np.zeros(len(b) + int(0.4 * SR), dtype="float32"); o[:len(b)] += b * 0.85
    for d, g in ((0.11, 0.38), (0.23, 0.22), (0.38, 0.1)): s0 = int(d * SR); o[s0:s0 + len(b)] += b * g * 0.85
    return o
def sfx(name):
    f = sorted((ROOT / "assets" / "sfx").glob(f"{name}_*.ogg"))[0]; a, sr = sf.read(str(f), dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    if sr != SR: a = np.interp(np.linspace(0, len(a) - 1, int(len(a) * SR / sr)), np.arange(len(a)), a).astype("float32")
    return a * (0.45 / max(1e-4, np.abs(a).max()))

def cutimg(name):  # cận mặt biểu cảm: nền mờ + ảnh giữa
    ch, ex = name.split("-", 1); out = W / f"cut-{name}.png"
    if out.exists(): return out
    im = Image.open(ROOT / "nhan-vat-moi" / "kbc" / f"{ch}-{ex}-s1.png").convert("RGB")
    bg = im.resize((VW, int(VW * im.height / im.width)), Image.LANCZOS); t = (bg.height - VH) // 2
    bg = bg.crop((0, t, VW, t + VH)).filter(ImageFilter.GaussianBlur(38)); bg = Image.eval(bg, lambda v: int(v * 0.72))
    fg = im.resize((int(im.width * 1010 / im.height), 1010), Image.LANCZOS); bg.paste(fg, ((VW - fg.width) // 2, 35)); bg.save(out); return out

def ass_time(t): h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f"{h}:{m:02d}:{s:05.2f}"
def make_ass(subs):
    col = {"dan": "&H00FFFFFF", "main": "&H0096FF96", "crush": "&H00D2AAFF", "bestie": "&H006EE1FF", "rival": "&H00FFA0C8", "side": "&H0078B4FF", "gamer": "&H00FFE696", "me": "&H00B4DCFF", "bo": "&H00FFDCB4", "mecrush": "&H00E6B4FF", "leo": "&H00B4FFDC"}
    st = "\n".join(f"Style: {r},Arial,58,{c},&H000000FF,&H00000000,&H64000000,-1,{1 if r == 'dan' else 0},0,0,100,100,0,0,1,5,1,2,170,170,62,1" for r, c in col.items())
    st += "\n" + "\n".join(f"Style: tn-{r},Arial,56,{c},&H000000FF,&H00000000,&H64000000,-1,-1,0,0,100,100,0,0,1,5,1,2,170,170,62,1" for r, c in col.items() if r != "dan")
    st += "\nStyle: title,Arial,104,&H0000E6FF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,8,2,5,150,150,60,1"
    ev = "\n".join(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{r},,0,0,0,,{t}" for a, b, r, t in subs)
    return f"[Script Info]\nScriptType: v4.00+\nPlayResX: {VW}\nPlayResY: {VH}\nWrapStyle: 0\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n{st}\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n{ev}\n"

def zp(mv, n):
    z0 = {"zoomin": f"(1+0.08*on/{n})", "zoomout": f"(1.08-0.08*on/{n})", "panl": "1.1", "panr": "1.1", "shake": "1.07"}[mv]
    cx = f"iw/2-iw/(2*{z0})"; cy = f"ih/2-ih/(2*{z0})"
    if mv == "panr": cx = f"(iw-iw/1.1)*on/{n}"
    if mv == "panl": cx = f"(iw-iw/1.1)*(1-on/{n})"
    if mv == "shake": cx += "+iw*0.006*sin(on*2.3)"; cy += "+ih*0.006*cos(on*3.1)"
    return f"scale=3840:2160:flags=lanczos,zoompan=z='{z0}':x='{cx}':y='{cy}':d={n}:s={VW}x{VH}:fps={FPS},format=yuv420p"

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--chi", default=""); ap.add_argument("--ra", default=EP); ap.add_argument("--khong-nen", action="store_true", help="tắt âm trường + nhạc nền"); a = ap.parse_args()
    chi = set(a.chi.split(",")) if a.chi else None; W.mkdir(exist_ok=True); TH = lines(); EV = events(chi)
    (W / "fonts").mkdir(exist_ok=True)
    for f in ("arial.ttf", "arialbd.ttf", "ariali.ttf", "arialbi.ttf"):
        if not (W / "fonts" / f).exists(): (W / "fonts" / f).write_bytes((Path("C:/Windows/Fonts") / f).read_bytes())
    # 1) dòng thời gian
    t = 0.0; tl = []; prev_sc = None; subs = []; clips = {}
    for ev in EV:
        if prev_sc and ev["sc"] != prev_sc and tl: tl[-1]["gap"] += GAP_SCENE
        prev_sc = ev["sc"]; o = ev["o"]; ev["t0"] = t
        if ev["k"] == "L":
            c = clips.setdefault(ev["id"], thought(prep(E / "voice" / f"{ev['id']}.wav")) if TH[ev["id"]][0].startswith("tn-") else prep(E / "voice" / f"{ev['id']}.wav")); pad = float(o.get("pad", 0)); role = TH[ev["id"]][0]
            ev["voice_t"] = t + pad; ev["len"] = len(c) / SR; ev["gap"] = float(o.get("gap", GAP_DAN if role == "dan" else GAP)); ev["role"] = role
            subs.append((t + pad, t + pad + ev["len"], role, TH[ev["id"]][1])); t += pad + ev["len"] + ev["gap"]
        else:
            ev["gap"] = 0.0
            if ev.get("title"): subs.append((t + 0.2, t + ev["dur"] - 0.1, "title", ev["title"]))
            t += ev["dur"]
        tl.append(ev)
    total = t + 0.8; tl[-1]["gap"] += 0.8
    # 2) âm thanh
    au = np.zeros(int(total * SR) + SR, dtype="float32"); vo = np.zeros_like(au)
    for ev in tl:
        if ev["k"] == "L": s = int(ev["voice_t"] * SR); c = clips[ev["id"]]; au[s:s + len(c)] += c; vo[s:s + len(c)] += c
        for it in [x for x in ev["o"].get("sfx", "").split("+") if x]:
            n, off = it.split("@"); s = int((ev["t0"] + float(off)) * SR); c = sfx(n); au[s:s + len(c)] += c[:len(au) - s] if s + len(c) > len(au) else c
    if not a.khong_nen: au += NEN.bed(tl, total, SR, vo)[:len(au)]
    au = au[:int(total * SR)]; pk = np.abs(au).max(); au = au * (0.97 / pk) if pk > 0.97 else au
    sf.write(str(W / f"{a.ra}.wav"), au, SR); (W / f"{a.ra}.ass").write_text(make_ass(subs), encoding="utf-8")
    # 3) đoạn hình: gộp các sự kiện liên tiếp cùng ảnh
    runs = []
    for ev in tl:
        end = ev["t0"] + (ev["dur"] if ev["k"] == "B" else (ev["voice_t"] - ev["t0"]) + ev["len"] + ev["gap"])
        if "act" in ev["o"]: runs.append({"key": f"act:{ev['img']}", "start": ev["t0"], "end": end, "mv": None, "act": ev["o"]["act"]}); continue
        key = f"cut:{ev['o']['cut']}" if "cut" in ev["o"] else ev["img"]
        if runs and runs[-1]["key"] == key and "cut" not in ev["o"]: runs[-1]["end"] = end
        else: runs.append({"key": key, "start": ev["t0"], "end": end, "mv": ev["o"].get("mv")})
    cyc = ["zoomin", "panr", "zoomout", "panl"]; fb = [round(r["start"] * FPS) for r in runs] + [round(total * FPS)]
    jobs = []
    for i, r in enumerate(runs):
        n = max(2, fb[i + 1] - fb[i]); mv = r["mv"] or cyc[i % 4]
        seg = W / f"seg_{i:04d}.mp4"
        if r["key"].startswith("act:"):
            iid = r["key"][4:]; mk = E / "mask" / f"{iid}.png"
            if not mk.exists(): print("thiếu mask", iid, "-> chuyển động thường"); r.pop("act")
        if r.get("act"):
            f0 = round(r["start"] * FPS); fr = 800; seg_au = au[int(r["start"] * SR): int(r["start"] * SR) + n * SR // FPS + SR]
            env = np.array([np.sqrt((seg_au[k * SR // FPS:(k + 1) * SR // FPS] ** 2).mean()) if len(seg_au[k * SR // FPS:(k + 1) * SR // FPS]) else 0 for k in range(n)])
            env = np.clip(env / max(1e-4, np.percentile(env, 95)), 0, 1); env = np.convolve(env, np.ones(3) / 3, mode="same")
            jobs.append((seg, ("act", E / "anh" / f"{iid}.png", E / "mask" / f"{iid}.png", n, env, r["act"], (1.0, 1.05 if i % 2 == 0 else 1.0), seg)))
            continue
        img = cutimg(r["key"][4:]) if r["key"].startswith("cut:") else E / "anh" / f"{r['key']}.png" if not r["key"].startswith("act:") else E / "anh" / f"{r['key'][4:]}.png"
        jobs.append((seg, [FF, "-y", "-loglevel", "error", "-i", str(img), "-vf", zp(mv, n), "-frames:v", str(n), "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(seg)]))
    print(f"{len(tl)} sự kiện, {len(runs)} đoạn hình, tổng {total:.1f}s ({total / 60:.1f} phút)", flush=True)
    with cf.ThreadPoolExecutor(4) as ex:
        for k, rc in enumerate(ex.map(lambda j: (HH.render(j[1][1], j[1][2], j[1][3], j[1][4], j[1][5], j[1][6], j[1][7], FF) if isinstance(j[1], tuple) else subprocess.run(j[1]).returncode), jobs)):
            if rc: print("LỖI đoạn", jobs[k][0].name); sys.exit(1)
    (W / "list.txt").write_text("".join(f"file '{s.name}'\n" for s, _ in jobs), encoding="utf-8")
    subprocess.run([FF, "-y", "-loglevel", "error", "-f", "concat", "-i", "list.txt", "-c", "copy", f"{a.ra}_hinh.mp4"], cwd=W, check=True)
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", f"{a.ra}_hinh.mp4", "-i", f"{a.ra}.wav", "-vf", f"ass={a.ra}.ass:fontsdir=fonts", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", f"{a.ra}.mp4"], cwd=W, check=True)
    for s, _ in jobs: s.unlink()
    print("XONG", W / f"{a.ra}.mp4")
main()
