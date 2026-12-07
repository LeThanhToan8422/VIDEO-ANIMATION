"""Đối chiếu KỊCH BẢN GỐC (episodes/tai-chinh/<tập>/kich-ban.md, nguyên văn người dùng đưa) với file lời đọc giọng (loi*.json).
Báo câu nào của kịch bản KHÔNG có trong lời đọc (thiếu hoặc lệch nhiều) và phần (##) nào thiếu. Chạy TRƯỚC khi sinh giọng và render.
  python tools/tc/kiem-kich-ban.py [tập]      (mặc định ep01; độ phủ câu trong lời đọc ≥ 0,85)
Bài học 7/12/2026: ep01 thiếu PHẦN 8 (CTA) vì kịch bản chỉ được tách một phần rồi mới sinh giọng; không ai đối chiếu lại."""
import difflib, json, re, sys, unicodedata
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent.parent; EP = sys.argv[1] if len(sys.argv) > 1 else "ep01"; D = ROOT / "episodes/tai-chinh" / EP
def norm(s):
    s = unicodedata.normalize("NFC", s).lower().replace("–", " ").replace("-", " ")
    s = re.sub(r"[^\w\s%]", " ", s); s = s.replace("%", " phần trăm "); return re.sub(r"\s+", " ", s).strip()
lines = []
SPK = {"một trăm": "100", "một": "1"}
for f in sorted(D.glob("loi*.json")):
    if "shorts" in f.name: continue
    for l in json.loads(f.read_text(encoding="utf-8")): lines += [norm(l["text"]), norm(l.get("say", l["text"]))]
JOINED = " | ".join(lines)
def cover(n):
    """tỉ lệ ký tự của câu n khớp (theo khối khớp dài nhất liên tiếp) trong toàn bộ lời đọc"""
    m = difflib.SequenceMatcher(None, JOINED, n, autojunk=False)
    return sum(b.size for b in m.get_matching_blocks() if b.size >= 8) / max(1, len(n))
text = (D / "kich-ban.md").read_text(encoding="utf-8"); sec = "(đầu)"; miss = {}; total = {}
for raw in text.splitlines():
    t = raw.strip()
    if t.startswith("## "): sec = t[3:].strip(); continue
    if not t or t.startswith(("#", ">", "---", "**Kênh", "**Series", "**Tập", "**Thời")): continue
    for sen in re.split(r"(?<=[.?!:])\s+", re.sub(r"\*\*", "", t)):
        n = norm(sen)
        if len(n.split()) < 3: continue
        total[sec] = total.get(sec, 0) + 1
        best = cover(n)
        if best < .85: miss.setdefault(sec, []).append((best, sen))
bad = 0
for sec in total:
    m = miss.get(sec, []); bad += len(m); print(f"{'THIẾU ' if len(m) == total[sec] else ('LỆCH  ' if m else 'ĐỦ    ')}{sec[:70]}: {total[sec] - len(m)}/{total[sec]} câu có trong lời đọc")
    for b, s in m[:6]: print(f"      - ({b:.2f}) {s[:110]}")
print(f"\n{'OK: mọi câu đều có' if not bad else f'CÓ {bad} câu chưa có trong lời đọc'}")
sys.exit(1 if bad else 0)
