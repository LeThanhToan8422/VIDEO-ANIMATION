"""Kiểm dữ liệu một tập trước khi chạy giọng/ảnh: python tools/kiem-du-lieu-tap.py ep06
Cần trong episodes/<ep>/: thoai.txt, shots_def.py (SHOTS = [(id, [chars], desc)]), dung.txt. Báo lỗi và thoát mã 1 nếu có."""
import importlib.util, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
ep = sys.argv[1]; D = ROOT / "episodes" / ep; err = []
CH = {"main", "crush", "bestie", "rival", "side", "gamer", "me", "bo", "mecrush", "leo"}
ROLES = CH | {"dan", "mys", "sys"}
KBC = {p.name.rsplit("-s", 1)[0] for p in (ROOT / "nhan-vat-moi" / "kbc").glob("*.png")} | {p.stem for p in (ROOT / "nhan-vat-moi" / "kbc").glob("*.png")}
SFX = {p.name.rsplit("_", 1)[0] for p in (ROOT / "assets" / "sfx").glob("*.ogg")}
MV = {"zoomin", "zoomout", "panl", "panr", "shake"}
# thoại
th = {}; order = []
for n, l in enumerate((D / "thoai.txt").read_text(encoding="utf-8").splitlines(), 1):
    if not l.strip() or l.startswith("#"): continue
    p = l.split("|", 2)
    if len(p) != 3 or not p[2].strip(): err.append(f"thoai.txt:{n} sai dạng id|vai|lời"); continue
    i, r, t = p[0], p[1], p[2].strip()
    if not re.fullmatch(r"(s\d{1,2}|o)_\d{2}", i): err.append(f"thoai.txt:{n} id lạ {i}")
    base = r.split("-", 1)[1] if r.startswith(("tn-", "ms-")) else r
    if r.split("-")[0] in ("tn", "ms") and base not in ROLES: err.append(f"thoai.txt:{n} vai lạ {r}")
    if not r.startswith(("tn-", "ms-")) and r not in ROLES: err.append(f"thoai.txt:{n} vai lạ {r}")
    if i in th: err.append(f"thoai.txt:{n} trùng id {i}")
    th[i] = (r, t); order.append(i)
# shots
sp = importlib.util.spec_from_file_location("sd", D / "shots_def.py"); sd = importlib.util.module_from_spec(sp); sp.loader.exec_module(sd)
shots = {}
for s in sd.SHOTS:
    if len(s) < 3: err.append(f"shots_def: mục thiếu {s[:1]}"); continue
    sid, ch, desc = s[0], s[1], s[2]
    if sid in shots: err.append(f"shots_def: trùng {sid}")
    if len(ch) > 4: err.append(f"shots_def {sid}: tối đa 4 nhân vật")
    for c in ch:
        if c not in CH: err.append(f"shots_def {sid}: nhân vật lạ {c}")
    for k, c in enumerate(ch):
        if f"[{'ABCD'[k]}]" not in desc: err.append(f"shots_def {sid}: thiếu [{'ABCD'[k]}] trong mô tả")
    for k in range(len(ch), 4):
        if f"[{'ABCD'[k]}]" in desc: err.append(f"shots_def {sid}: dùng [{'ABCD'[k]}] nhưng chỉ có {len(ch)} nhân vật")
    if re.search(r"(?i)\b(reads?|written|says?|caption|sign saying|text)\b", desc) and "no text" not in desc.lower(): pass
    shots[sid] = (ch, desc)
# dung
seen = []; tit = 0
for n, l in enumerate((D / "dung.txt").read_text(encoding="utf-8").splitlines(), 1):
    if not l.strip() or l.startswith("#"): continue
    p = l.split("|")
    if p[0] == "L":
        if len(p) < 3: err.append(f"dung.txt:{n} L thiếu"); continue
        if p[1] not in th: err.append(f"dung.txt:{n} thoại không có {p[1]}")
        seen.append(p[1]); s = p[2]; opt = p[3] if len(p) > 3 else ""
    elif p[0] == "B":
        if len(p) < 3: err.append(f"dung.txt:{n} B thiếu"); continue
        s = p[1]; opt = p[3] if len(p) > 3 else ""
        try: float(p[2])
        except Exception: err.append(f"dung.txt:{n} giây không phải số")
    elif p[0] == "T":
        if len(p) < 4: err.append(f"dung.txt:{n} T thiếu"); continue
        s = p[1]; opt = ""; tit += 1
    else: err.append(f"dung.txt:{n} loại lạ {p[0]}"); continue
    if s != "black" and s not in shots: err.append(f"dung.txt:{n} cảnh không có trong shots_def: {s}")
    for kv in [x for x in opt.split(";") if x]:
        if "=" not in kv: err.append(f"dung.txt:{n} tuỳ chọn lạ {kv}"); continue
        k, v = kv.split("=", 1)
        if k == "act": err.append(f"dung.txt:{n} không dùng act= (cần mặt nạ)")
        elif k == "cut" and v not in KBC: err.append(f"dung.txt:{n} cut không có: {v}")
        elif k == "mv" and v not in MV: err.append(f"dung.txt:{n} mv lạ: {v}")
        elif k == "sfx":
            for it in v.split("+"):
                nm = it.split("@")[0]
                if nm not in SFX: err.append(f"dung.txt:{n} sfx không có: {nm}")
        elif k not in ("pad", "gap", "cut", "mv", "sfx"): err.append(f"dung.txt:{n} tuỳ chọn lạ: {k}")
if seen != order: err.append(f"dung.txt: thứ tự/đủ thoại không khớp thoai.txt (thiếu {[i for i in order if i not in seen][:6]}, thừa {[i for i in seen if i not in th][:6]}, lặp {len(seen) - len(set(seen))})")
unused = [s for s in shots if s not in " ".join(open(D / 'dung.txt', encoding='utf-8').read().split('|'))]
if unused: err.append(f"shots_def: ảnh không dùng trong dung.txt: {unused[:10]}")
print(f"{ep}: {len(th)} thoại, {len(shots)} ảnh, {tit} thẻ chữ")
if err:
    print("LỖI:"); [print(" -", e) for e in err[:60]]; sys.exit(1)
print("OK")
