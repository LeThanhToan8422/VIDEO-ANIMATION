"""Job sửa ảnh tập 1 (gom lỗi): s6a, s8f (sai vai), s1d, s2d, s2f (biểu cảm Main). python tools/job-ep01-sua.py -> episodes/ep01/job-anh-sua.json"""
import importlib.util, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "episodes" / "ep01"
s = importlib.util.spec_from_file_location("ja", ROOT / "tools" / "job-ep01-anh.py"); ja = importlib.util.module_from_spec(s); s.loader.exec_module(ja)
CH = ja.CHAR; CH.update({
 "main-panic": "the same boy's terrified panicked face from this reference (wide round eyes, open mouth, hands raised)",
 "main-shocked": "the same boy's frozen shocked face from this reference (wide round white eyes, small open mouth, sweat drops)",
 "main-embarrassed": "the same boy's deeply embarrassed face from this reference (heavy red blush, flustered)"})
LV = ja.LV
FIX = [
 ("s6a", ["bestie", "main"], f"{LV} in the afternoon. [A] is the one who bursts in through the open front door with both arms wide, shouting cheerfully, big grin. [B] is seated on the sofa, raising a finger to his lips in panic, shushing her."),
 ("s8f", ["bestie", "main", "crush"], "An apartment dining area in the morning. [A] stands in the open doorway laughing and pointing at the two seated people. [B] and [C] are sitting at the dining table facing each other, both startled; [C] keeps her own pink-and-white hoodie and long wavy burgundy hair."),
 ("s1d", ["main", "main-panic"], f"{LV}. [A] stands clutching his chest with both hands, the same terrified panicked face as reference 2, a huge pounding red heart drawn beside him with impact lines, a fast download progress bar glowing above."),
 ("s2d", ["main", "crush", "main-shocked"], "Apartment front door seen from inside. [A] has opened the door and stands frozen with the same wide shocked face as reference 3. [B] stands in the doorway with two big suitcases, smiling brightly and waving."),
 ("s2f", ["main", "crush", "main-embarrassed"], "Apartment doorway. [A] stands stiff as a statue with the same deeply blushing embarrassed face as reference 3. [B] stands in front of him tilting her head with a smile, her suitcases beside her."),
]
job = ja.build(FIX, "toon-ep01-sua")
for sid, chars, desc in FIX:  # build() dùng ja.CHAR cho mô tả: dựng lại ghi chú tham chiếu với CH mở rộng
    note = "References in order: " + ", ".join(f"reference {i + 1} is {CH[c]}" for i, c in enumerate(chars)) + ". "
    d = desc
    for i in range(len(chars)): d = d.replace(f"[{'ABC'[i]}]", f"the character from reference {i + 1}")
    job["items"][sid]["p"] = f"{ja.STY} {note}Scene: {d}"; job["items"][sid]["seeds"] = [1, 2, 3, 4]
(D / "job-anh-sua.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8"); print(len(FIX), "canh x 4 seed")
