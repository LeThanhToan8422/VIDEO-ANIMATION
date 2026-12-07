"""Tạo dur.json cho từng phần của một tập từ file giọng đã tải về, và expected.json (xem expected-ep.py).
  python tools/tc/dur.py <tập>          (mặc định ep01 không dùng; cho tập có giọng ở output/tai-chinh/<tập>/giong/voice/<ID>.wav)
Ra: output/tai-chinh/<tập>/doc/p<N>/dur.json = {id: giây}. In tổng thời lượng giọng từng phần và cả tập (cộng 0,4 s nghỉ giữa các câu)."""
import json, sys
from pathlib import Path
import soundfile as sf
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent.parent; EP = sys.argv[1]; V = ROOT / "output/tai-chinh" / EP / "giong/voice"
lines = json.loads((ROOT / "episodes/tai-chinh" / EP / "loi.json").read_text(encoding="utf-8")); GAP = .4; tot = 0; bad = []
for p in sorted({l["part"] for l in lines}):
    d = {}
    for l in lines:
        if l["part"] != p: continue
        a, s = sf.read(V / f"{l['id']}.wav"); du = len(a) / s; d[l["id"]] = round(du, 3)
        cps = len(l["say"]) / du
        if cps < 8 or cps > 22: bad.append((l["id"], round(du, 1), round(cps, 1)))
    o = ROOT / "output/tai-chinh" / EP / f"doc/p{p}"; o.mkdir(parents=True, exist_ok=True); (o / "dur.json").write_text(json.dumps(d, indent=1), encoding="utf-8")
    t = sum(d.values()) + GAP * len(d); tot += t; print(f"phần {p}: {len(d)} câu, {t:.1f} s ({t / 60:.1f} phút)")
print(f"TỔNG {tot:.1f} s = {tot / 60:.1f} phút (chưa gồm intro/outro)"); print("tốc độ đọc bất thường (ký tự/giây ngoài 8–22):", bad or "không")
