"""Làm lại ảnh tập 3 theo chuẩn tập 5 (nhân vật nữ bản gợi cảm ở nhan-vat-moi/chuan2, 1 seed/ảnh, đã gài sẵn câu chống lỗi) ->
episodes/ep03/job-anh-a.json, job-anh-b.json (seed 41); danh sách shot -> episodes/ep03/shots.json
  python tools/job-ep03-anh-v2.py"""
import importlib.util, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "episodes" / "ep03"
def load(name, f):
    s = importlib.util.spec_from_file_location(name, ROOT / "tools" / f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
m5 = load("j5", "job-ep05-anh.py"); m3 = load("j3", "job-ep03-anh.py")
ANA = (" Anatomy must be perfect: every person has exactly two eyes each with a clear black pupil, exactly two arms and two hands with five fingers each, exactly two legs and two feet, no extra or missing limbs.")
BALD = " The boy's head is a perfectly round, smooth, glossy black ball: completely bald, no hair, no bangs, no fringe, no tuft, no pointed top, symmetrical. Every hand of the black-ball-headed boy is covered by a thick solid pure-black glove, never skin-coloured."
NOTXT = " Absolutely no letters, words, logos or captions anywhere: posters show only abstract colourful artwork, screens show only abstract light, signs are blank."
OUTFIT = " Every woman wears exactly the new glamorous outfit from her reference picture (cropped top with plunging neckline and bare midriff, mini skirt or micro shorts, thigh-high stockings or socks, bare shoulders); never a hoodie, never a long or knee-length skirt, never the old modest clothes."
YOUNG = {"crush", "bestie", "rival", "side", "gamer"}; ELDER = {"me", "bo", "mecrush", "leo"}
PAR = " The parents (mother, father, crush's mother) and the young man are ordinary conservative everyday-dressed people exactly as in their reference pictures; they are not glamorous, only the young women wear glamorous outfits."
FLIRT = {"s1d": "leaning slightly toward the viewer so her cleavage shows, a shy sweet blush", "s3g": "one hip popped, a charming teasing smile", "s4d": "a flirty wink and her head tilted", "s4g": "wearing a low neckline that draws his eyes", "s6j": "leaning over the table so her cleavage shows",
         "s8d": "a warm romantic smile with one shoulder bare", "s8j": "a playful sparkling smile with bare shoulders", "s8a": "the sunset rim-lighting her figure", "s6h": "elbows on the table, leaning forward with a soft flirty smile", "s2k": "standing with a fashionable hip pose",
         "s3e": "a bright flirty smile with one hand on her hip"}
FIX = [("the pink-hoodie girl", "the woman in the pink crop top"), ("girl in a pink hoodie", "woman in a pink crop top"), ("girl in a yellow jacket", "woman in a yellow cropped jacket"),
       ("two girls in a yellow jacket", "two women in yellow cropped jackets")]
def build(items, slug):
    its = []
    for sid, chars, desc in items:
        for a, b in FIX: desc = desc.replace(a, b)
        its.append((sid, chars, desc, ""))
    job = m5.build(its, slug)
    for sid, chars, desc in items:
        n = len(chars); it = job["items"][sid]
        add = ANA + f" Exactly {n} {'person' if n == 1 else 'people'} in the picture and nobody else; no duplicate, no background people." + NOTXT
        if "main" in chars: add += BALD
        if any(c in YOUNG for c in chars): add += OUTFIT
        if any(c in ELDER for c in chars): add += PAR
        if sid in FLIRT: add += f" Mood detail: {FLIRT[sid]}."
        it["p"] += add; it["seeds"] = [41]
    return job
if __name__ == "__main__":
    S = m3.SHOTS; q = (len(S) + 1) // 2
    for k, name in enumerate("ab"):
        part = S[k * q:(k + 1) * q]
        (D / f"job-anh-{name}.json").write_text(json.dumps(build(part, f"toon-ep03-{name}"), ensure_ascii=False, indent=1), encoding="utf-8"); print(name, len(part))
    (D / "shots.json").write_text(json.dumps([s[0] for s in S]), encoding="utf-8"); print(len(S), "canh")
