"""Job sửa 4 tập 5 (4 ảnh còn lỗi sau sua3): s101 (tóc), s822/s824 (chỉ điện thoại, không người), s826 (chỉ một bóng đen). Seed 35."""
import importlib.util, json, glob, os
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "episodes" / "ep05"
s = importlib.util.spec_from_file_location("j", ROOT / "tools" / "job-ep05-anh.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
STY2 = ("Anime-meets-webtoon style, bold clean outline, soft cel shading, vivid colours, detailed background, wide 16:9 cinematic composition. No text, no letters, no writing anywhere. ")
job = m.build([x for x in m.SHOTS if x[0] in ("s101",)], "toon-ep05-sua4")
job["items"]["s101"]["p"] += " The boy's head is a bare, perfectly smooth glossy black sphere with nothing on top: no hair, no tuft, no fringe, nothing growing from the head, even while lying on the pillow. Exactly one person." 
job["items"]["s101"]["seeds"] = [35]
job["items"]["s822"] = {"p": STY2 + "Close-up of a single smartphone lying alone on a dark wooden table in a dark room, its screen glowing with a pink heart. Only the phone: no people, no hands, no faces, no arms anywhere.", "refs": [], "w": 1280, "h": 720, "seeds": [35]}
job["items"]["s824"] = {"p": STY2 + "Extreme close-up of a smartphone screen showing a glowing pink heart with a red ring-shaped alert icon, the phone held by one hand at the bottom edge only. No faces, no eyes, no people on the screen or around it.", "refs": [], "w": 1280, "h": 720, "seeds": [35]}
job["items"]["s826"] = {"p": STY2 + "A bright cosy apartment living room with a sofa, coffee table and big window; the front door is open with strong backlight and in the doorway stands ONE single flat pure-black silhouette of a woman with long wavy hair waving one hand. The silhouette is solid black with no face and no colours. There is no other person anywhere in the room, no second woman.", "refs": [], "w": 1280, "h": 720, "seeds": [35]}
(D / "job-anh-sua4.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
k = 0
for i in ("s101", "s822", "s824", "s826"):
    for f in glob.glob(str(D / "anh-*" / f"{i}-s3[1234].png")): os.remove(f); k += 1
print("xoa", k)
