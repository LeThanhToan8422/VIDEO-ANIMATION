"""Tách KỊCH BẢN GỐC (episodes/tai-chinh/<tập>/kich-ban.md) thành lời đọc giọng: episodes/tai-chinh/<tập>/loi.json
  python tools/tc/tach-cau.py <tập>
Mỗi đoạn văn = một dòng lời (đoạn > 240 ký tự tách theo câu). id = L<phần><số thứ tự 2 chữ số>. `say` = bản đọc (số → chữ, từ tiếng Anh → phiên âm).
Sau đó: python tools/tc/kiem-kich-ban.py <tập> (phải OK) rồi sinh giọng (tools/tc/giong-kaggle.py)."""
import json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent.parent; EP = sys.argv[1]; D = ROOT / "episodes/tai-chinh" / EP
U = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]
def vn(n):
    if n < 10: return U[n]
    if n < 20: return "mười" + ("" if n == 10 else " " + ("lăm" if n == 15 else U[n - 10]))
    if n < 100:
        t, u = divmod(n, 10); return U[t] + " mươi" + ("" if u == 0 else " " + ("lăm" if u == 5 else "mốt" if u == 1 else U[u]))
    if n < 1000:
        h, r = divmod(n, 100); return U[h] + " trăm" + ("" if r == 0 else (" lẻ " + U[r] if r < 10 else " " + vn(r)))
    k, r = divmod(n, 1000); return vn(k) + " nghìn" + ("" if r == 0 else (" không trăm " + (("lẻ " + U[r]) if r < 10 else vn(r)) if r < 100 else " " + vn(r)))
REP = [("Money Creation in the Modern Economy", "Mô-ni Cri-ây-sần in đờ Mô-đần I-cô-nô-mi"), ("Like", "lai"), (" – ", ", "), ("“", ""), ("”", ""), ('"', "")]
def say(t):
    for a, b in REP: t = t.replace(a, b)
    t = re.sub(r"(\d+)%", lambda m: vn(int(m[1])) + " phần trăm", t)
    return re.sub(r"\d+", lambda m: vn(int(m[0])), t)
out = []; part = 0; n = 0
for raw in (D / "kich-ban.md").read_text(encoding="utf-8").splitlines():
    t = raw.strip()
    if t.startswith("## PHẦN"): part = int(re.match(r"## PHẦN (\d+)", t)[1]); n = 0; continue
    if not part or not t or t.startswith(("#", ">", "---", "**")): continue
    t = re.sub(r"^-\s+", "", t); chunks = [t]
    if len(t) > 240:
        chunks = []; cur = ""
        for s in re.split(r"(?<=[.?!:])\s+", t):
            if cur and len(cur) + len(s) > 240: chunks.append(cur); cur = s
            else: cur = (cur + " " + s).strip()
        chunks.append(cur)
    for c in chunks:
        n += 1; out.append({"id": f"L{part}{n:02d}", "part": part, "text": c, "say": say(c)})
(D / "loi.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
from collections import Counter
print(len(out), "dòng;", dict(Counter(o["part"] for o in out)), "; tổng ký tự", sum(len(o["say"]) for o in out))
