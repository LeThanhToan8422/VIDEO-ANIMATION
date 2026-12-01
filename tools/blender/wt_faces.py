"""Texture mặt cho 4 nhân vật WEIRD TOWN, vẽ bằng PIL theo bảng mẫu episodes/weird-town/ref/*-sheet.png.
Mặt đầu: 1024² RGBA, tâm đầu (512,512), bán kính 400 (khớp sbl.mat_toon tex). Màn hình Beep: 1024x640.
python tools/blender/wt_faces.py  -> episodes/weird-town/tex/<nv>-<cảm xúc>.png cho mọi cảm xúc."""
import math
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "episodes/weird-town/tex"
K = (14, 12, 16, 255); S = 2   # nét đen, hệ số siêu lấy mẫu
NEUTRAL = False   # True: mặt cân giữa (tư thế đứng chuẩn / bảng các góc nhìn)
EMOS = ["normal", "serious", "happy", "angry", "surprised", "sad", "smirk", "suspicious", "laughing", "annoyed", "thinking", "tired", "excited", "confused", "sleepy"]   # hợp của các bảng biểu cảm trong mẫu (mỗi nhân vật dùng 6 cái; cái lạ rơi về normal)


def _new(w=1024, h=1024):
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)


def _fin(im, w=1024, h=1024): return im.resize((w, h), Image.LANCZOS)


def _line(d, pts, w, col=K):
    pts = [(x * S, y * S) for x, y in pts]; d.line(pts, fill=col, width=int(w * S), joint="curve")
    for x, y in (pts[0], pts[-1]): r = w * S / 2; d.ellipse((x - r, y - r, x + r, y + r), fill=col)


def _ell(d, c, rx, ry, fill=K, outline=None, w=0):
    d.ellipse(((c[0] - rx) * S, (c[1] - ry) * S, (c[0] + rx) * S, (c[1] + ry) * S), fill=fill, outline=outline, width=int(w * S))


def _arc_pts(cx, cy, rx, ry, a0, a1, n=24): return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _mouth(d, emo, cx, cy, big=1.0, red=(200, 40, 50, 255)):
    if emo in ("happy",):
        pts = _arc_pts(cx, cy - 30 * big, 110 * big, 120 * big, 5, 175); d.polygon([(x * S, y * S) for x, y in pts], fill=K)
        _ell(d, (cx, cy + 75 * big), 62 * big, 36 * big, fill=red)
        _line(d, pts + [pts[0]], 8)
    elif emo == "angry":
        pts = _arc_pts(cx, cy + 50 * big, 85 * big, 70 * big, 200, 340); d.polygon([(x * S, y * S) for x, y in pts + [(cx + 70 * big, cy + 40 * big), (cx - 70 * big, cy + 40 * big)]], fill=K)
        _ell(d, (cx, cy + 22 * big), 60 * big, 28 * big, fill=red)
    elif emo == "surprised":
        _ell(d, (cx, cy + 20), 40 * big, 58 * big, fill=K); _ell(d, (cx, cy + 40), 26 * big, 30 * big, fill=red)
    elif emo == "sad":
        _line(d, _arc_pts(cx, cy + 60, 60 * big, 45 * big, 200, 340), 12)
    elif emo == "smirk":
        _line(d, [(cx - 90, cy), (cx - 20, cy + 22), (cx + 60, cy + 6), (cx + 105, cy - 40)], 11)
    else:
        _line(d, [(cx - 45 * big, cy), (cx + 45 * big, cy)], 12)


def _lid_eye(d, cx, cy, lid=0.5, size=1.0, look=(0, 0), tilt=0.0, w=1.0):
    """Mắt kiểu Bob/Grumpy: đồng tử đen + mí phẳng ở trên (lid=0 mở hết, 1 nhắm)."""
    rx, ry = 62 * size * w, 60 * size
    top = cy - ry + 2 * ry * lid * .55
    _ell(d, (cx + look[0], cy + look[1]), rx, ry, fill=K)
    d.rectangle(((cx - rx - 6) * S, (cy - ry - 80) * S, (cx + rx + 6) * S, top * S), fill=(0, 0, 0, 0))   # xoá phần trên mí
    # mí: vạch dày
    a = math.radians(tilt); dx, dy = math.cos(a) * 88 * size, math.sin(a) * 88 * size
    _line(d, [(cx - dx, top - dy), (cx + dx, top + dy)], 16 * size)


def _ring_eye(d, cx, cy, r=62, look=(0, 0), pupil=20, w=11):
    _ell(d, (cx, cy), r, r * 1.05, fill=(255, 255, 255, 255), outline=K, w=w); _ell(d, (cx + look[0], cy + look[1]), pupil, pupil, fill=K)


def _brows(d, emo, cx, ey, spread=178, thick=15, down=0.0):
    t = {"angry": 26, "sad": -18, "surprised": 0, "happy": 0, "normal": 4, "smirk": 8}.get(emo, 0)
    for s in (-1, 1):
        y0 = ey - 98 + (-28 if emo == "surprised" else 0) + down; x0 = cx + s * spread
        inner = (x0 - s * 62, y0 + t * 1.6); outer = (x0 + s * 62, y0 - t * 1.6)
        if emo == "happy": continue
        _line(d, [inner, outer], thick)


# ---------------------------------------------------------------- Bob (bố cục đo từ mẫu: mặt lệch phải; mày/mí/đồng tử/miệng theo toạ độ texture 1024, 800 px = 1 D)
def _pupil(d, cx, top, w, h):
    d.rectangle(((cx - w / 2) * S, top * S, (cx + w / 2) * S, (top + h * .5) * S), fill=K); _ell(d, (cx, top + h * .5), w / 2, h / 2, fill=K)


def _teeth(d, cx, cy, w, h, n=6, fill=(255, 255, 255, 255)):
    """Miệng nhe răng: khối trắng bo, viền đen, vạch răng."""
    d.rounded_rectangle(((cx - w / 2) * S, (cy - h / 2) * S, (cx + w / 2) * S, (cy + h / 2) * S), radius=h / 2.2 * S, fill=fill, outline=K, width=int(10 * S))
    for i in range(1, n): x = cx - w / 2 + w * i / n; _line(d, [(x, cy - h / 2 + 8), (x, cy + h / 2 - 8)], 6)
    _line(d, [(cx - w / 2 + 10, cy), (cx + w / 2 - 10, cy)], 6)


def _open_mouth(d, cx, cy, w, h, tongue=True):
    d.pieslice(((cx - w / 2) * S, (cy - h) * S, (cx + w / 2) * S, (cy + h) * S), 0, 180, fill=K)
    if tongue: _ell(d, (cx, cy + h * .55), w * .28, h * .30, fill=(200, 40, 50, 255))


def bob(emo):
    im, d = _new()
    L = dict(lid=(505, 494, 165, 0), pup=(521, 81, 81), brow=(498, 376, 143, 0)); Rr = dict(lid=(735, 498, 136, 8), pup=(734, 69, 80), brow=(722, 382, 113, 10))
    if NEUTRAL: L = dict(lid=(392, 494, 175, 0), pup=(392, 81, 81), brow=(392, 376, 150, 0)); Rr = dict(lid=(632, 494, 175, 0), pup=(632, 81, 81), brow=(632, 376, 150, 0))
    k_ = {"normal": 0, "smirk": 0, "angry": 1, "sad": 2, "surprised": 4, "happy": 5, "serious": 6, "laughing": 5, "excited": 5}.get(emo, 0)
    for E in (L, Rr):
        cx, ly, lw, drop = E["lid"]; px_, pw, ph = E["pup"]; bx, by, bw, bdrop = E["brow"]; side = -1 if E is L else 1
        if k_ == 4:   # ngạc nhiên: mắt tròn có viền
            _ring_eye(d, px_, ly + 20, 78, (0, -6), 24, 20); _line(d, [(bx - bw / 2, by - 36), (bx + bw / 2, by - 36 + bdrop * .3)], 25); continue
        tilt = {0: 0, 1: -side * 16, 2: side * 12, 5: 0, 6: 0}.get(k_, 0)
        ph2 = ph - (16 if k_ == 1 else 0) - (16 if k_ == 6 else 0) - (10 if k_ == 5 else 0)
        _pupil(d, px_, ly + 8 + (6 if k_ == 2 else 0) + (6 if k_ == 6 else 0), pw, ph2)
        ldrop = drop + tilt
        _line(d, [(cx - lw / 2, ly - ldrop / 2 * (1 if side > 0 else -1) * (-1 if side < 0 else 1) + (6 if k_ == 6 else 0)), (cx + lw / 2, ly + ldrop / 2 * (1 if side > 0 else -1) * (-1 if side < 0 else 1) + (6 if k_ == 6 else 0))], 20)
        bt = {0: 0, 1: 30, 2: -22, 5: -14, 6: 8}.get(k_, 0); byy = by - (26 if k_ == 5 else 0) + (10 if k_ == 6 else 0)
        y_in, y_out = byy + bt * .5, byy - bt * .5
        inner = (bx - side * bw / 2, y_in); outer = (bx + side * bw / 2, y_out + (bdrop if k_ == 0 else 0))
        _line(d, [inner, (bx, byy - (4 if k_ == 0 else 0)), outer], 25)
    cxm, cym = (512, 690) if NEUTRAL else (616, 685)
    if emo in ("happy", "laughing", "excited"): _open_mouth(d, cxm + 20, cym - 8, 190, 95)
    elif emo == "angry": _open_mouth(d, cxm, cym - 5, 140, 62)
    elif emo == "surprised": _mouth(d, "surprised", cxm, cym, 1.1)
    elif emo == "sad": _line(d, _arc_pts(cxm, cym + 50, 62, 40, 200, 340), 12)
    elif emo == "smirk": _mouth(d, "smirk", cxm, cym, 1.0)
    else: _line(d, [(cxm - 62, cym + 2), (cxm, cym - 2), (cxm + 62, cym + 4)], 11)
    return _fin(im)


def shadow(emo):
    im, d = _new(); mk = (24, 20, 30, 255); wh = (255, 255, 255, 255)
    EL = dict(c=(540, 515), rx=133, ry=128); ER = dict(c=(785, 512), rx=88, ry=153)
    if NEUTRAL: EL = dict(c=(372, 515), rx=118, ry=122); ER = dict(c=(652, 515), rx=118, ry=122)
    def eye_shape(E, cut_l, cut_r):
        cx, cy = E["c"]; pts = [(cx + E["rx"] * math.cos(math.radians(a)), max(cy + E["ry"] * math.sin(math.radians(a)), cy)) for a in range(0, 181, 6)]
        return [(cx + E["rx"], cut_r)] + pts + [(cx - E["rx"], cut_l)]
    cl = EL["c"][0]; cr = ER["c"][0]; mx0 = 512 if NEUTRAL else 660
    if emo in ("happy", "laughing"):
        if emo == "laughing":   # ><: hai nét chữ V xoay ngang
            for cx, sg in ((cl, 1), (cr, -1)): _line(d, [(cx - sg * 80, 520), (cx + sg * 70, 570), (cx - sg * 80, 620)], 26)
        else:
            for cx in (cl, cr): _line(d, _arc_pts(cx, 600, 70, 55, 200, 340), 30, wh)
    elif emo == "surprised":
        _ell(d, (cl, 585), EL["rx"] * .98, 130, fill=wh); _ell(d, (cr, 585), ER["rx"] * .98, 126, fill=wh); _ell(d, (cl + 8, 590), 28, 30, fill=K); _ell(d, (cr + 6, 590), 26, 28, fill=K)
    else:
        tt = {"normal": 0, "serious": 6, "smirk": 8, "angry": 45, "sad": -35, "suspicious": 14, "annoyed": 10, "tired": 18, "thinking": 6}.get(emo, 0)
        ex = 18 if emo in ("smirk", "suspicious", "tired") else 0
        d.polygon([(x * S, y * S) for x, y in eye_shape(EL, 515 - tt + ex, 515 + tt + ex)], fill=wh)
        d.polygon([(x * S, y * S) for x, y in eye_shape(ER, 512 + tt + ex, 512 - tt + ex)], fill=wh)
        dy_ = 14 if emo == "angry" else 0
        if emo == "suspicious": px_ = (cl - 40, cr - 40)       # liếc sang trái
        elif emo == "normal": px_ = (cl + 26, cr + 26)           # nhìn lên phải
        else: px_ = (cl + 26 if NEUTRAL else cl + 52, cr + 26 if NEUTRAL else cr - 4)
        py_ = 540 if emo == "normal" else 553 + dy_
        _ell(d, (px_[0], py_), 30, 30, fill=K); _ell(d, (px_[1], py_), 30 if NEUTRAL else 22, 30 if NEUTRAL else 28, fill=K)
    # miệng
    if emo == "happy": _mouth(d, "happy", mx0, 735, 1.0)
    elif emo == "laughing": _open_mouth(d, mx0, 700, 250, 120)
    elif emo == "smirk": _teeth(d, mx0, 735, 320, 100, 8)
    elif emo == "angry": _teeth(d, mx0, 735, 190, 80, 6)
    elif emo == "surprised": _mouth(d, "surprised", mx0, 735, .8)
    elif emo == "sad": _line(d, _arc_pts(mx0, 770, 60, 38, 200, 340), 20)
    elif emo == "suspicious": _line(d, [(mx0 - 70, 735), (mx0 - 30, 722), (mx0 + 10, 745), (mx0 + 50, 725), (mx0 + 80, 742)], 16)
    else:
        if NEUTRAL: _line(d, [(432, 715), (480, 745), (540, 755), (596, 722)], 20)
        else: _line(d, [(552, 700), (590, 735), (640, 752), (683, 742)], 20)
    return _fin(im)


def grumpy(emo):
    im, d = _new(); G = (24, 18, 28, 255)
    lc = (517, 541); rc = (795, 535)
    if NEUTRAL:
        lc = (365, 535); rc = (659, 535)
        _line(d, _arc_pts(lc[0], lc[1], 142, 142, 0, 360, 72), 30, G); _line(d, _arc_pts(rc[0], rc[1], 142, 142, 0, 360, 72), 30, G); _line(d, [(507, 520), (517, 520)], 20, G)
    else:
        _line(d, _arc_pts(lc[0], lc[1], 136, 136, -10, 190, 40), 30, G)
        _line(d, _arc_pts(rc[0], rc[1], 143, 143, 0, 360, 72), 30, G); _line(d, [(652, 528), (668, 528)], 20, G)
    lids = {"normal": 0, "angry": -10, "sad": 8, "smirk": 4, "annoyed": 6, "tired": 26, "thinking": 2, "serious": 4}.get(emo, 0)
    eyes = ((395, 120, 541, (26, 24)), (629, 120, 541, (26, 24))) if NEUTRAL else ((560, 107, 541, (25, 23)), (757, 90, 541, (26, 21)))
    for (cxm, w, py, pr) in eyes:
        if emo in ("happy", "laughing", "excited"): _line(d, _arc_pts(cxm, 548, 40, 30, 200, 340), 18, G); continue
        if emo == "surprised": _ring_eye(d, cxm, 545, 34, (0, -3), 12); continue
        _ell(d, (cxm - 2, py + (6 if emo in ("sad", "tired") else 0)), pr[0], pr[1], fill=G); d.rectangle(((cxm - 40) * S, (506 + lids - 60) * S, (cxm + 40) * S, (506 + lids) * S), fill=(0, 0, 0, 0))
        _line(d, [(cxm - w / 2, 506 + lids), (cxm + w / 2, 508 + lids)], 17, G)
    br = {"normal": 0, "angry": 1, "sad": -1, "smirk": .4, "happy": -.2, "surprised": -.6, "annoyed": .3, "thinking": .2, "tired": .1, "serious": .5}.get(emo, 0)
    Ll = [(422, 382 - 20 * (1 - br)), (604, 446 - 40 * (1 - br))]; Rr = [(691, 420 - 40 * (1 - br)), (827, 368 - 10 * (1 - br))]
    if br < 0: Ll = [(422, 395 - 20 * br), (604, 360 + 10 * br)]; Rr = [(691, 360 + 10 * br), (827, 395 - 20 * br)]
    if emo == "thinking": Rr = [(Rr[0][0], Rr[0][1] - 26), (Rr[1][0], Rr[1][1] - 26)]
    if emo == "tired": Ll = [(Ll[0][0], Ll[0][1] + 22), (Ll[1][0], Ll[1][1] + 6)]; Rr = [(Rr[0][0], Rr[0][1] + 6), (Rr[1][0], Rr[1][1] + 22)]
    if NEUTRAL: Ll = [(Ll[0][0] - 130, Ll[0][1]), (Ll[1][0] - 130, Ll[1][1])]; Rr = [(1024 - Ll[1][0], Ll[1][1]), (1024 - Ll[0][0], Ll[0][1])]
    _line(d, Ll, 46, G); _line(d, Rr, 46, G)
    mc = 512 if NEUTRAL else 653
    if emo in ("happy", "laughing", "excited"): _mouth(d, "happy", mc, 725, .8)
    elif emo == "angry": _open_mouth(d, mc, 725, 130, 70)
    elif emo == "surprised": _open_mouth(d, mc, 715, 90, 80)
    elif emo == "smirk": _line(d, [(mc - 46, 722), (mc, 712), (mc + 46, 696)], 20, G)
    elif emo == "tired": _line(d, [(mc - 40, 726), (mc, 716), (mc + 40, 726)], 18, G)
    else: _line(d, [(mc - 46, 722), (mc, 707), (mc + 46, 722)], 20, G)
    return _fin(im)


def beep(emo):
    W, H = 1024, 752; im, d = _new(W, H); glow = (225, 242, 252, 255); cx0, cy0 = 512, 376
    pw, ph, sp = 196, 429, 218
    def pill(cx, cy, w, h, col=glow):
        e = 16; d.rounded_rectangle(((cx - w / 2 - e) * S, (cy - h / 2 - e) * S, (cx + w / 2 + e) * S, (cy + h / 2 + e) * S), radius=(w / 2 + e) * S, fill=(110, 190, 255, 140))
        d.rounded_rectangle(((cx - w / 2) * S, (cy - h / 2) * S, (cx + w / 2) * S, (cy + h / 2) * S), radius=w / 2 * S, fill=col)
    for s in (-1, 1):
        cx = cx0 + s * sp
        if emo == "happy": _line(d, _arc_pts(cx, cy0 + 50, 110, 90, 200, 340), 44, glow)
        elif emo == "excited": _line(d, [(cx + s * 100, cy0 - 90), (cx - s * 90, cy0 - 10), (cx + s * 100, cy0 + 70)], 40, glow)
        elif emo == "angry":
            pill(cx, cy0 + 10, pw, ph * .72); d.polygon([((cx - s * 130) * S, (cy0 - 200) * S), ((cx + s * 130) * S, (cy0 - 200) * S), ((cx - s * 130) * S, (cy0 - 40) * S)], fill=(0, 0, 0, 0))
        elif emo == "surprised": pill(cx, cy0, pw * .8, ph * 1.05)
        elif emo == "sad": pill(cx, cy0 + 20, pw * .95, ph * .62); d.polygon([((cx - s * 130) * S, (cy0 - 120) * S), ((cx + s * 130) * S, (cy0 - 120) * S), ((cx + s * 130) * S, (cy0 - 30) * S)], fill=(0, 0, 0, 0))
        elif emo == "sleepy": _line(d, _arc_pts(cx, cy0 - 20, 100, 70, 20, 160), 40, glow)
        elif emo == "confused": pill(cx, cy0 - (10 if s < 0 else -30), pw * (.8 if s < 0 else .6), ph * (.75 if s < 0 else .55))
        else: pill(cx, cy0, pw, ph)
    if emo == "excited": d.pieslice(((cx0 - 70) * S, (cy0 + 120) * S, (cx0 + 70) * S, (cy0 + 250) * S), 0, 180, fill=(250, 140, 50, 255))
    if emo in ("sad", "confused"): _line(d, _arc_pts(cx0, cy0 + 250, 60, 32, 200, 340), 24, glow)
    return _fin(im, W, H)


FACES = dict(bob=bob, shadow=shadow, grumpy=grumpy, beep=beep)


def dollar(path):
    from PIL import ImageFont
    big = Image.new("RGBA", (1024 * S, 1024 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 300 * S); d.text((512 * S, 512 * S), "$", font=f, fill=(34, 26, 40, 255), anchor="mm")
    big = big.rotate(8, resample=Image.BICUBIC, center=(512 * S, 512 * S)); _fin(big).save(path)


def make_atlas():
    """Atlas 4x4 (15 ô theo EMOS) cho mỗi nhân vật: ảnh mặt trung tính, để chọn biểu cảm bằng thuộc tính `face` của armature."""
    for n in FACES:
        ims = [Image.open(OUT / f"{n}-{e}-n.png") for e in EMOS]; w, h = ims[0].size; cw, ch = 768, int(768 * h / w)
        at = Image.new("RGBA", (cw * 4, ch * 4), (0, 0, 0, 0))
        for i, im in enumerate(ims): at.paste(im.resize((cw, ch), Image.LANCZOS), ((i % 4) * cw, (i // 4) * ch))
        at.save(OUT / f"{n}-atlas.png")


# ======================================================================== KHẨU HÌNH (viseme) — atlas 4x2 ô, mỗi ô = ảnh phủ vùng miệng (miếng da che miệng của biểu cảm + hình miệng)
VISEMES = ["MBP", "AI", "E", "O", "U", "FV", "L", "REST"]      # 0 ngậm (m,b,p) | 1 há to (a) | 2 bè (e,i) | 3 tròn (o) | 4 chúm (u) | 5 răng-môi (f,v) | 6 lưỡi (l,th) | 7 nghỉ
SKIN = dict(bob=(244, 240, 244), shadow=(244, 240, 244), grumpy=(236, 231, 238))       # = sRGB của màu da đầu trong chất liệu
MOUTH_POS = dict(bob=(512, 690, 1.0, "flat"), shadow=(512, 740, 1.15, "smile"), grumpy=(512, 715, .9, "frown"))    # tâm miệng trên texture, hệ số kích cỡ, dáng nghỉ
PATCH = dict(bob=(512 - 215, 655, 512 + 215, 810), shadow=(512 - 200, 672, 512 + 200, 840), grumpy=(512 - 160, 672, 512 + 160, 815))


def mouth_cell(n, v):
    if n == "beep": return beep_mouth(v)
    im, d = _new(); sk = SKIN[n]; cx, cy, sc, rest = MOUTH_POS[n]; p = PATCH[n]
    d.rectangle((p[0] * S, p[1] * S, p[2] * S, p[3] * S), fill=sk + (255,))
    w = lambda a: a * sc
    if v == 0: _line(d, [(cx - w(52), cy), (cx + w(52), cy)], 13)
    elif v == 1: _open_mouth(d, cx, cy - w(18), w(170), w(105))
    elif v == 2: d.rounded_rectangle(((cx - w(105)) * S, (cy - w(30)) * S, (cx + w(105)) * S, (cy + w(30)) * S), radius=w(24) * S, fill=K); d.rectangle(((cx - w(88)) * S, (cy - w(28)) * S, (cx + w(88)) * S, (cy - w(8)) * S), fill=(255, 255, 255, 255))
    elif v == 3: _ell(d, (cx, cy + w(8)), w(42), w(52), fill=K); _ell(d, (cx, cy + w(26)), w(22), w(20), fill=(200, 40, 50, 255))
    elif v == 4: _ell(d, (cx, cy + w(4)), w(30), w(30), fill=K)
    elif v == 5: d.rounded_rectangle(((cx - w(75)) * S, (cy - w(26)) * S, (cx + w(75)) * S, (cy + w(8)) * S), radius=w(10) * S, fill=(255, 255, 255, 255), outline=K, width=int(9 * S)); _line(d, [(cx - w(70), cy + w(10)), (cx + w(70), cy + w(10))], 11)
    elif v == 6: _open_mouth(d, cx, cy - w(14), w(130), w(70), tongue=False); _ell(d, (cx, cy + w(2)), w(36), w(20), fill=(200, 40, 50, 255))
    else:
        if rest == "smile": _line(d, _arc_pts(cx, cy - w(18), w(60), w(34), 20, 160), 15)
        elif rest == "frown": _line(d, _arc_pts(cx, cy + w(30), w(46), w(26), 200, 340), 17)
        else: _line(d, [(cx - w(62), cy + 2), (cx, cy - 2), (cx + w(62), cy + 4)], 11)
    return _fin(im)


def beep_mouth(v):
    W, H = 1024, 752; im, d = _new(W, H); glow = (225, 242, 252, 255); cx, cy = 512, 665
    d.rectangle((150 * S, 612 * S, 874 * S, 740 * S), fill=(46, 52, 60, 255))
    if v == 0: d.rounded_rectangle(((cx - 85) * S, (cy - 7) * S, (cx + 85) * S, (cy + 7) * S), radius=7 * S, fill=glow)
    elif v == 1: d.rounded_rectangle(((cx - 115) * S, (cy - 42) * S, (cx + 115) * S, (cy + 42) * S), radius=32 * S, fill=glow)
    elif v == 2: d.rounded_rectangle(((cx - 150) * S, (cy - 24) * S, (cx + 150) * S, (cy + 24) * S), radius=22 * S, fill=glow)
    elif v == 3: _ell(d, (cx, cy), 48, 52, fill=glow); _ell(d, (cx, cy), 26, 30, fill=(46, 52, 60, 255))
    elif v == 4: _ell(d, (cx, cy), 30, 30, fill=glow)
    elif v == 5: d.rounded_rectangle(((cx - 105) * S, (cy - 24) * S, (cx + 105) * S, (cy - 4) * S), radius=10 * S, fill=glow); d.rounded_rectangle(((cx - 70) * S, (cy + 8) * S, (cx + 70) * S, (cy + 20) * S), radius=6 * S, fill=glow)
    elif v == 6: d.rounded_rectangle(((cx - 100) * S, (cy - 20) * S, (cx + 100) * S, (cy + 20) * S), radius=18 * S, fill=glow); _ell(d, (cx, cy + 4), 30, 12, fill=(46, 52, 60, 255))
    else: _line(d, _arc_pts(cx, cy - 22, 70, 36, 25, 155), 14, glow)
    return _fin(im, W, H)


def make_mouth_atlas():
    OUT.mkdir(parents=True, exist_ok=True)
    for n in ("bob", "shadow", "grumpy", "beep"):
        cells = [mouth_cell(n, v) for v in range(8)]; w, h = cells[0].size; cw, ch = 768, int(768 * h / w)
        at = Image.new("RGBA", (cw * 4, ch * 2), (0, 0, 0, 0))
        for i, c in enumerate(cells): at.paste(c.resize((cw, ch), Image.LANCZOS), ((i % 4) * cw, (i // 4) * ch))
        at.save(OUT / f"{n}-mouth-atlas.png")
        sh = Image.new("RGB", (cw * 4 // 3, ch * 2 // 3), (250, 250, 250)); bg = Image.new("RGB", at.size, (250, 250, 250)); bg.paste(at, (0, 0), at); bg.resize((cw * 4 // 3, ch * 2 // 3)).save(OUT / f"_{n}-mouths.jpg", quality=88)



def make_all():
    OUT.mkdir(parents=True, exist_ok=True)
    global NEUTRAL
    for n, fn in FACES.items():
        for e in EMOS:
            NEUTRAL = False; fn(e).save(OUT / f"{n}-{e}.png")
            NEUTRAL = True; fn(e).save(OUT / f"{n}-{e}-n.png")
    NEUTRAL = False
    dollar(OUT / "dollar.png")
    # bảng xem nhanh (5 cột x 3 hàng)
    for n in FACES:
        ims = [Image.open(OUT / f"{n}-{e}-n.png") for e in EMOS]; w, h = ims[0].size; sh = Image.new("RGB", (w // 3 * 5, h // 3 * 3), (240, 240, 240))
        for i, im in enumerate(ims): bg = Image.new("RGB", im.size, (250, 250, 250)); bg.paste(im, (0, 0), im); sh.paste(bg.resize((w // 3, h // 3)), ((i % 5) * (w // 3), (i // 5) * (h // 3)))
        sh.save(OUT / f"_{n}-faces.jpg", quality=88)


if __name__ == "__main__": make_all(); make_atlas(); make_mouth_atlas(); print("ok", OUT)
