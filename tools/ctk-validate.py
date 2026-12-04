"""Kiểm tra spec.json của một tập Chuyện Tôi Kể. Dùng: python tools/ctk-validate.py <spec.json>
Thoát 0 nếu hợp lệ (in tóm tắt), 1 nếu có lỗi (in từng lỗi)."""
import json, sys, re
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
KINDS = {"narrator", "man", "deep_man", "young_man", "boy", "girl", "young_woman", "woman", "old_woman", "old_man", "creature_squeaky", "creature_gruff"}
MOTIONS = {"punch", "zoom_in", "zoom_out", "pan_left", "pan_right", "shake", "still"}
SFX = {"ting", "boing", "pop", "stamp", "trombone", "whoosh", "magic", "scratch", "knock", "steps", "door", "thud", "bell"}
MUSIC = {"vui", "pizzi", "sax", "8bit"}
p = Path(sys.argv[1]); err = []
try: s = json.loads(p.read_text(encoding="utf-8"))
except Exception as e: print("JSON lỗi:", e); sys.exit(1)
chars = {c.get("id"): c for c in s.get("characters", [])}
if sum(1 for c in chars.values() if c.get("voice_kind") == "narrator") != 1: err.append("cần đúng 1 nhân vật narrator")
for c in chars.values():
    if c.get("voice_kind") not in KINDS: err.append(f"voice_kind sai: {c.get('id')} {c.get('voice_kind')}")
    if c.get("voice_kind") != "narrator" and len(c.get("desc_en", "")) < 40: err.append(f"desc_en quá ngắn: {c.get('id')}")
if s.get("music") not in MUSIC: err.append("music sai")
ids = []; syl = 0
for l in s.get("lines", []):
    ids.append(l.get("id"))
    if l.get("who") not in chars: err.append(f"dòng {l.get('id')}: who sai {l.get('who')}")
    t = l.get("text", "")
    if not t.strip() or len(t) > 220: err.append(f"dòng {l.get('id')}: text rỗng/dài >220")
    if re.search(r"[\[\]\(\)\*#_{}<>]", t): err.append(f"dòng {l.get('id')}: ký hiệu lạ trong text")
    if re.search(r"[A-Za-z]{4,} [A-Za-z]{4,} [A-Za-z]{4,}", t) and not re.search(r"[àáảãạăâđêôơưèéìíòóùú]", t): err.append(f"dòng {l.get('id')}: có vẻ tiếng Anh")
    if not isinstance(l.get("pause_after", 0.3), (int, float)): err.append(f"dòng {l.get('id')}: pause_after")
    syl += len(t.split())
if len(set(ids)) != len(ids): err.append("id dòng trùng")
imgs = {i.get("id"): i for i in s.get("images", [])}
if not 3 <= len(imgs) <= 130: err.append(f"số ảnh {len(imgs)} ngoài 3..130")
for i in imgs.values():
    if len(i.get("prompt", "")) < 60: err.append(f"prompt ảnh {i.get('id')} quá ngắn")
    if re.search(r"[àáảãạăâđêôơưèéìíòóùú]", i.get("prompt", "")): err.append(f"prompt ảnh {i.get('id')} có chữ Việt")
seq = []
for k, sh in enumerate(s.get("shots", [])):
    if sh.get("image") not in imgs: err.append(f"shot {k}: image sai")
    if sh.get("motion") not in MOTIONS: err.append(f"shot {k}: motion sai")
    f = sh.get("focus", [0.5, 0.5])
    if not (isinstance(f, list) and len(f) == 2 and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in f)): err.append(f"shot {k}: focus sai")
    if not sh.get("lines"): err.append(f"shot {k}: không có dòng")
    seq += sh.get("lines", [])
    for x in sh.get("sfx", []):
        if x.get("name") not in SFX or x.get("at") not in ("start", "end"): err.append(f"shot {k}: sfx sai {x}")
if seq != ids: err.append("shots không phủ đúng toàn bộ dòng theo thứ tự (thiếu/thừa/sai thứ tự)")
used = {sh.get("image") for sh in s.get("shots", [])}
if set(imgs) - used: err.append(f"ảnh không dùng: {sorted(set(imgs) - used)}")
if err: print("LỖI:\n- " + "\n- ".join(err)); sys.exit(1)
print(f"OK tập {s.get('ep')}: {len(ids)} dòng, {syl} âm tiết (~{syl/4.3/60:.1f} phút thoại), {len(imgs)} ảnh, {len(s['shots'])} shot")
