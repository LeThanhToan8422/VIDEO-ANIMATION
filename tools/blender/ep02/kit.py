"""TÀI CHÍNH EP02: đạo cụ dùng chung của các phần p1..p8 (bảng chữ T = bảng cân đối, hàng chữ, đồng tiền biến mất...).
Gọi SAU tc_core.setup(): hàm lấy LEN/FPS qua module tc_core lúc chạy."""
import math
import tc_core as C, tc_env as E, tc_actor as A
from tc_core import txt, card, fr, FPS
_tag0 = C.tag; _TAGS = []   # mọi bảng chữ đã tạo trong shot: để tự ẩn bảng cũ khi bảng mới (xuất hiện sau) chồng lên cùng vị trí

def tag(s, loc, w, t, col=(.14, .26, .52), size=.24, tcol=(1, 1, 1), until=None, h=.55, pin=False):
    """như tc_core.tag nhưng (1) cỡ chữ tự co/giãn vừa bảng (tối thiểu .19 nếu vừa), (2) bảng cũ tự biến mất khi bảng mới chồng lên vị trí đó."""
    fit = (w - .22) / (max(len(s), 1) * .64); size = max(.10, min(max(size, .19), fit, .34))
    objs = _tag0(s, loc, w, t, col, size, tcol, None, h)
    e = dict(o=objs, t=t, x=loc[0], z=loc[2], w=w, h=h, end=until, pin=pin)
    _TAGS.append(e); return objs

MAXLIVE = 4   # tối đa 4 bảng chữ cùng lúc trên màn hình (bảng cũ nhất ẩn trước) để không rối

def finish():
    """mô phỏng theo thời gian: bảng mới chồng lên bảng cũ thì ẩn bảng cũ; quá MAXLIVE bảng thì ẩn bảng cũ nhất; rồi áp thời điểm ẩn và render"""
    live = []
    for e in sorted(_TAGS, key=lambda x: x["t"]):
        live = [a for a in live if a["end"] is None or a["end"] > e["t"]]
        for a in live:
            if abs(a["x"] - e["x"]) < (a["w"] + e["w"]) / 2 - .05 and abs(a["z"] - e["z"]) < (a["h"] + e["h"]) / 2 * .95: a["end"] = e["t"]
        live = [a for a in live if a["end"] is None or a["end"] > e["t"]]
        while len([a for a in live if not a["pin"]]) >= MAXLIVE:
            v = next(a for a in live if not a["pin"]); live.remove(v); v["end"] = e["t"]
        live.append(e)
    for e in _TAGS:
        if e["end"] is not None:
            for o in e["o"]: E.show(o, 0, e["end"])
    C.finish()

BLUE = (.14, .26, .52); GREEN = (.14, .45, .25); RED = (.62, .20, .20); GOLD = (.90, .72, .20); ORANGE = (.85, .45, .15); TEAL = (.20, .45, .62)

def panel(w=4.6, h=8.5, z=4.5):
    """phòng khách + bảng trắng lớn sau lưng nhân vật (mọi chữ/hình minh hoạ đặt ở y≈2.2, trước bảng)"""
    E.home(); return E.blk("pan", (w, .12, h), (0, 2.3, z), (.97, .97, 1.0), ol=.03)

def tacct(t, cx=0.0, z=5.6, w=4.4, h=3.8, tl="TÀI SẢN", tr="NGHĨA VỤ", cl=GREEN, cr=RED, y=2.2):
    """bảng chữ T: nền + vạch giữa + hai tiêu đề; trả (x trái, x phải) để đặt hàng"""
    b = E.blk("tpan", (w, .1, h), (cx, y + .02, z), (.93, .95, .98), ol=.025); E.pop(b, t, FPS, .45)
    d = E.blk("tdiv", (.05, .06, h - .35), (cx, y - .04, z - .15), (.35, .35, .4)); E.pop(d, t + .2, FPS, .35)
    tag(tl, (cx - w / 4, y - .06, z + h / 2 - .42), w / 2 - .22, t + .3, cl, .2, h=.5, pin=True); tag(tr, (cx + w / 4, y - .06, z + h / 2 - .42), w / 2 - .22, t + .3, cr, .2, h=.5, pin=True)
    return cx - w / 4, cx + w / 4

def row(x, z, s, t, col=GREEN, w=1.9, size=.17, until=None, h=.5):
    return tag(s, (x, 2.1, z), w, t, col, size, until=until, h=h, pin=True)

def stamp_txt(s, loc, size, col, t, rot=-.2, until=None):
    o = C.stamp(s, loc, size, col, t, rot)
    if until is not None: E.show(o, 0, until)
    return o

def vanish(o, t0, t1, up=1.2):
    """vật bay lên rồi biến mất (đồng tiền bị triệt tiêu)"""
    a = o.location.copy(); E.drift(o, t0, t1, tuple(a), (a.x, a.y, a.z + up), FPS); E.show(o, 0, t1)

def coins_flow(a, b, t0, n=5, gap=.35, dur=1.2, r=.14, y=2.0):
    """n đồng xu chạy từ a tới b (cả hai là (x,z)), lần lượt cách nhau gap giây"""
    for i in range(n):
        c = E.coin("cf", (a[0], y, a[1]), r); s = t0 + i * gap; E.drift(c, s, s + dur, (a[0], y, a[1]), (b[0], y, b[1]), FPS); E.show(c, s, s + dur + .05, FPS, C.NF)

def building(x, z, w, h, col, label, t, size=.2, y=2.0):
    """toà nhà đơn giản có nhãn (ngân hàng / nhà máy / nhà...)"""
    b = E.blk("bld", (w, .5, h), (x, y, z), col, ol=.025); E.pop(b, t, FPS, .45)
    r = E.blk("roof", (w + .25, .6, .2), (x, y, z + h / 2 + .1), (.55, .30, .25), ol=.02); E.pop(r, t + .1, FPS, .4)
    tag(label, (x, y - .35, z + h / 2 + .65), max(w, 1.6), t + .2, BLUE, size, h=.5); return b

def bank_icon(x, z, t, label="NGÂN HÀNG", w=1.7, h=1.4, y=2.0):
    b = E.blk("bk", (w, .4, h), (x, y, z), (.96, .93, .86), ol=.025); E.pop(b, t, FPS, .45)
    for i in range(4): E.cylx("col", .09, h - .2, (x - w / 2 + .25 + i * (w - .5) / 3, y - .28, z), (1, .98, .92), ol=.01)
    p = E.blk("ped", (w + .3, .45, .25), (x, y, z + h / 2 + .12), (.62, .44, .30), ol=.02); E.pop(p, t + .1, FPS, .4)
    tag(label, (x, y - .35, z - h / 2 - .45), w + .3, t + .2, BLUE, .17, h=.45); return b
