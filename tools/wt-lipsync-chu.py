"""Khẩu hình KHỚP THEO CHỮ (tiếng Việt): căn từng âm tiết của lời thoại vào đường năng lượng của file giọng rồi đổi chữ -> viseme.
  python tools/wt-lipsync-chu.py <file.wav> "<lời thoại>" [fps=24] [ra.json]
Căn âm tiết: tách đoạn nói theo dấu câu ở các khoảng lặng thật; trong mỗi cụm chia theo độ dài chữ rồi nắn từng ranh giới về điểm năng lượng thấp gần nhất.
Chữ -> viseme (tiếng Việt, mỗi từ là một âm tiết): phụ âm đầu b/m/p -> MBP, ph/v -> FV, l/th -> L, qu -> U; nguyên âm a -> AI, ă/â/e/ê/i/y -> E, o/ô/ơ -> O, u/ư -> U (nguyên âm đôi: ươ/uô -> U rồi O, iê/yê -> E);
âm cuối m/p -> MBP, u/o cuối -> O/U. Ra JSON {fps, duration, frames:[[talk, mouth]...], syllables:[...]} cùng định dạng wt-lipsync.py.
Viseme: 0 MBP | 1 AI | 2 E | 3 O | 4 U | 5 FV | 6 L | 7 REST."""
import importlib.util, json, re, sys, unicodedata
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
sp = importlib.util.spec_from_file_location("lip", ROOT / "tools" / "wt-lipsync.py"); LIP = importlib.util.module_from_spec(sp); sp.loader.exec_module(LIP)
MBP, AI, E, O, U, FV, L, REST = range(8)


def strip_tone(s):
    """Bỏ dấu thanh nhưng GIỮ mũ/móc/trăng (â ê ô ơ ư ă) và đ."""
    out = []
    for ch in unicodedata.normalize("NFD", s.lower()):
        if unicodedata.category(ch) == "Mn" and ch not in "̛̂̆": continue    # giữ â/ê/ô (0302), ă (0306), ơ/ư (031b)
        out.append(ch)
    return unicodedata.normalize("NFC", "".join(out)).replace("đ", "d")


def parse_syllable(w):
    """-> danh sách (viseme, trọng số thời gian) cho một âm tiết."""
    s = strip_tone(w); onset = None
    for pre, v in (("ngh", None), ("ng", None), ("nh", None), ("ch", None), ("kh", None), ("gh", None), ("gi", None), ("tr", None), ("ph", FV), ("th", L), ("qu", U)):
        if s.startswith(pre): onset = (v, len(pre)); break
    if onset is None:
        c = s[0]
        onset = ({"b": MBP, "m": MBP, "p": MBP, "v": FV, "l": L}.get(c), 1 if c not in "aăâeêioôơuưy" else 0)
    ov, on = onset; rest = s[on:]
    nuc = []; coda = None
    m = re.match(r"(ươ|uô|iê|yê|ia|ya|ua|ưa|oa|oă|oe|uy|uê|ai|ay|ao|au|âu|ây|eo|êu|ia|iu|oi|ôi|ơi|ui|ưi|ưu|a|ă|â|e|ê|i|y|o|ô|ơ|u|ư)", rest)
    v = m.group(1) if m else (rest[:1] or "a"); tail = rest[len(v):]
    first = {"a": AI, "ă": AI, "â": AI, "e": E, "ê": E, "i": E, "y": E, "o": O, "ô": O, "ơ": O, "u": U, "ư": U}
    if v in ("ươ", "uô"): nuc = [U, O]
    elif v in ("iê", "yê", "ia", "ya"): nuc = [E, AI]
    elif v in ("ua", "ưa"): nuc = [U, AI]
    elif v in ("oa", "oă", "oe"): nuc = [O, AI if v != "oe" else E]
    elif v in ("uy", "uê"): nuc = [U, E]
    elif len(v) == 2:   # nguyên âm + bán nguyên âm cuối (ai, ao, ôi, ui ...)
        a, b = v[0], v[1]; nuc = [first.get(a, AI), {"i": E, "y": E, "o": O, "u": U}.get(b, E)]
    else: nuc = [first.get(v, AI)]
    if tail[:1] in ("m", "p"): coda = MBP
    elif tail[:1] in ("o", "u"): coda = O if tail[:1] == "o" else U
    segs = []
    if ov is not None: segs.append((ov, .25))
    for k, nv in enumerate(nuc): segs.append((nv, (.55 if coda is None else .45) / len(nuc)))
    if coda is not None: segs.append((coda, .22))
    return segs


def envelope(x, hop=0.005, win=0.02):
    n = int(len(x) / (hop * LIP.SR)); h = int(hop * LIP.SR); w = int(win * LIP.SR); e = np.zeros(n)
    for i in range(n):
        c = i * h; fr = x[max(0, c - w // 2):c + w // 2]; e[i] = 20 * np.log10(np.sqrt(np.mean(fr ** 2)) + 1e-6) if len(fr) else -120
    k = np.ones(5) / 5; return np.convolve(e, k, "same")


def split_phrases(text):
    toks = re.findall(r"[^\W\d_]+|[.,!?;:…]+", text, re.U); phrases = [[]]; marks = []
    for t in toks:
        if re.match(r"[.,!?;:…]", t):
            if phrases[-1]: marks.append(t); phrases.append([])
        else: phrases[-1].append(t)
    if not phrases[-1]: phrases.pop()
    return phrases, marks


def align(text, x, fps=24):
    hop = .005; env = envelope(x, hop); floor = np.percentile(env, 10); peak = np.percentile(env, 95); thr = max(floor + 8, peak - 38)
    sp_ = env > thr; idx = np.where(sp_)[0]; t0, t1 = idx[0] * hop, idx[-1] * hop
    # khoảng lặng thật trong đoạn nói (>= 90 ms)
    gaps = []; i = idx[0]
    while i < idx[-1]:
        if not sp_[i]:
            j = i
            while j < idx[-1] and not sp_[j]: j += 1
            if (j - i) * hop >= .09: gaps.append((i * hop, j * hop))
            i = j
        else: i += 1
    phrases, marks = split_phrases(text); K = len(phrases) - 1
    strength = {".": 3, "!": 3, "?": 3, "…": 3, ";": 2, ":": 2, ",": 1}
    while K > len(gaps) and len(phrases) > 1:     # ít khoảng lặng hơn dấu câu: gộp cụm ở dấu yếu nhất
        w = min(range(len(marks)), key=lambda k: (strength.get(marks[k][0], 1), -len(phrases[k]))); phrases[w:w + 2] = [phrases[w] + phrases[w + 1]]; marks.pop(w); K -= 1
    if K < len(gaps):     # chọn K khoảng lặng: dài, và làm độ dài từng cụm khớp số âm tiết (≈ đều nhau mỗi âm tiết)
        import itertools
        nsyl = np.array([len(ph) for ph in phrases], float); tsp = (t1 - t0) - sum(b - a for a, b in gaps); per = tsp / nsyl.sum(); best = None
        for comb in itertools.combinations(range(len(gaps)), K):
            gs = [gaps[i] for i in comb]; st = t0; sc = sum(np.log((b - a) / .09) for a, b in gs); durs = []
            for a, b in gs: durs.append(a - st); st = b
            durs.append(t1 - st)
            for d, ns in zip(durs, nsyl): sc -= 2.0 * np.log(max(d, .05) / max(ns * per, .05)) ** 2
            if best is None or sc > best[0]: best = (sc, gs)
        gaps = sorted(best[1])
    spans = []; start = t0
    for g in gaps: spans.append((start, g[0])); start = g[1]
    spans.append((start, t1))
    syl = []     # (từ, bắt đầu, kết thúc)
    for ph, (a, b) in zip(phrases, spans):
        wts = np.array([1 + .15 * (len(strip_tone(w)) - 3) for w in ph]).clip(.6, 1.8); cum = np.concatenate([[0], np.cumsum(wts)]) / wts.sum(); bnd = a + cum * (b - a)
        avg = (b - a) / max(1, len(ph))
        for k in range(1, len(ph)):     # nắn ranh giới về chỗ năng lượng thấp nhất trong ±35% âm tiết
            lo = max(bnd[k - 1] + .05, bnd[k] - .35 * avg); hi = min(bnd[k + 1] - .05 if k + 1 < len(bnd) else bnd[k] + .2, bnd[k] + .35 * avg)
            if hi > lo: seg = env[int(lo / hop):int(hi / hop) + 1]; bnd[k] = lo + (np.argmin(seg) if len(seg) else 0) * hop
        for w, s0, e0 in zip(ph, bnd[:-1], bnd[1:]): syl.append((w, float(s0), float(e0)))
    return syl, spans


def frames_from(syl, spans, n, fps):
    talk = np.zeros(n, int); mouth = np.full(n, REST, int)
    for a, b in spans:
        for i in range(max(0, int(round(a * fps)) - 1), min(n, int(round(b * fps)) + 2)): talk[i] = 1
    for w, s0, e0 in syl:
        segs = parse_syllable(w); tot = sum(f for _, f in segs); t = s0; plan = []
        for v, f in segs: d = (e0 - s0) * f / tot; plan.append((v, t, t + d)); t += d
        for i in range(n):
            tc = (i + .5) / fps
            if s0 <= tc < e0:
                for v, a, b in plan:
                    if a <= tc < b: mouth[i] = v; break
    # khung nói nhưng chưa gán (kẽ giữa các âm tiết): giữ viseme trước
    for i in range(1, n):
        if talk[i] and mouth[i] == REST: mouth[i] = mouth[i - 1] if talk[i - 1] else MBP
    return talk, mouth


if __name__ == "__main__":
    wav, text = sys.argv[1], sys.argv[2]; fps = int(sys.argv[3]) if len(sys.argv) > 3 else 24; out = sys.argv[4] if len(sys.argv) > 4 else wav.rsplit(".", 1)[0] + ".chu.json"
    x = LIP.load(wav); n = int(len(x) / LIP.SR * fps); syl, spans = align(text, x, fps); talk, mouth = frames_from(syl, spans, n, fps)
    names = "MBP AI E O U FV L REST".split()
    json.dump(dict(fps=fps, duration=len(x) / LIP.SR, frames=[[int(a), int(b)] for a, b in zip(talk, mouth)], syllables=[[w, round(a, 3), round(b, 3)] for w, a, b in syl]), open(out, "w", encoding="utf-8"), ensure_ascii=False)
    for w, a, b in syl: print(f"  {w:8s} {a:5.2f}-{b:5.2f}s  " + " ".join(names[v] for v, _ in parse_syllable(w)))
    print(f"{n} khung, {int(talk.sum())} khung nói ->", out)
