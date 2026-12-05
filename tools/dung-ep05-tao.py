"""Sinh episodes/ep05/dung.txt từ shots.json + thoai.txt (L theo thứ tự thoại; cảnh không lời = B; thẻ chữ = T)."""
import json
from pathlib import Path
from PIL import Image
E = Path(__file__).resolve().parent.parent / "episodes" / "ep05"
sh = json.loads((E / "shots.json").read_text(encoding="utf-8"))
ids = [l.split("|")[0] for l in (E / "thoai.txt").read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
OPT = {  # tuỳ chọn theo câu thoại
 "s1_04": "sfx=clink@0", "s1_08": "cut=main-shocked", "s1_13": "cut=main-panic;mv=shake", "s2_10": "sfx=chuong_lon@0", "s2_23": "cut=main-despair",
 "s3_04": "cut=main-angry;mv=shake", "s3_11": "mv=shake", "s4_20": "cut=main-shocked", "s8_17": "mv=shake", "s8_24": "cut=main-shocked;mv=shake", "s8_27": "sfx=cua_mo@0",
 "s8_28": "cut=main-panic;mv=shake", "o_07": "mv=shake",
}
BEAT = {  # cảnh không lời: id -> (giây, tuỳ chọn)
 "s103": (1.0, "sfx=clink@0"), "s213": (1.8, ""), "s515": (1.3, "sfx=dam@0"), "s616": (1.2, ""),
}
TCARD = {"s822": (3.6, "LOVE LINK HAS BEEN DELETED."+chr(92)+"NBUT ONE CONNECTION REMAINS...", "sfx=zap@0"), "s824": (2.8, "NEW MATCH FOUND.", "sfx=laser@0")}
FINAL = ("o07", 4.5, "WHO WOULD YOU CHOOSE?"+chr(92)+"NSUBSCRIBE FOR MORE CRAZY WHAT IF STORIES!")
line_shot = {}
for s in sh:
    for l in s["lines"]: line_shot[l] = s["id"]
no_line = [s["id"] for s in sh if not s["lines"]]
order = {s["id"]: i for i, s in enumerate(sh)}
out = ["# Bảng dựng tập 5 (sinh bởi tools/dung-ep05-tao.py). L|id thoại|ảnh[|tuỳ chọn] ; B|ảnh|giây[|tuỳ chọn] ; T|ảnh|giây|chữ"]
pending = sorted(no_line, key=lambda x: order[x])
for lid in ids:
    s = line_shot[lid]
    while pending and order[pending[0]] < order[s]:
        b = pending.pop(0)
        if b in TCARD: d, tx, op = TCARD[b]; out.append(f"T|{b}|{d}|{tx}")
        else: d, op = BEAT[b]; out.append(f"B|{b}|{d}" + (f"|{op}" if op else ""))
    out.append(f"L|{lid}|{s}" + (f"|{OPT[lid]}" if lid in OPT else ""))
for b in pending:
    if b in TCARD: d, tx, op = TCARD[b]; out.append(f"T|{b}|{d}|{tx}")
    else: d, op = BEAT[b]; out.append(f"B|{b}|{d}")
out.append("B|black|1.4")
out.append(f"T|{FINAL[0]}|{FINAL[1]}|{FINAL[2]}")
# ghi chú: T-card sfx bỏ qua (T không nhận tuỳ chọn); dung-ep05.py thêm sfx cho s822/s824 qua dòng B riêng nếu cần
(E / "dung.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
(E / "anh").mkdir(exist_ok=True); Image.new("RGB", (1280, 720), (0, 0, 0)).save(E / "anh" / "black.png")
print(len(out) - 1, "dòng")
