"""TÀI CHÍNH EP01 (v2, dọc 9:16, 720x1280, EEVEE, 24 fps) — Phần 1. Dựng một shot:
  TC_SHOT=1..8 [TC_STILL=<giây>] blender -b -P tools/blender/tc_p1.py -- D:/.../output/tai-chinh/ep01/doc/p1
Thời lượng lấy từ <ra>/dur.json (độ dài giọng từng câu P01..P12) + GAP; mọi thời gian trong shot là giây TƯƠNG ĐỐI đầu shot."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tc_core import *
SHOTS = {"1": ["P01"], "2": ["P02"], "3": ["P03", "P04"], "4": ["P05", "P06", "P07"], "5": ["P08"], "6": ["P09", "P10"], "7": ["P11"], "8": ["P12"]}
setup(SHOTS); from tc_core import *   # lấy lại LEN/NF/sc/FONT (import * chỉ chép giá trị lúc import: LEN=0 làm hỏng mọi cử chỉ/đi/camera tới LEN)

# ================================================================= các shot
if SHOT == "1":      # P01 — nhận 100 triệu
    E.home(); m = A.Actor("minh", (1.8, 0), emos=("smile", "joy", "wonder")); T1 = L("P01")
    m.walk(.0, 1.1, (1.9, .0), (0, 0)); m.emo(1.2, "wonder"); m.emo(2.0, "joy")
    cash = E.money("cash", (0, 0, 0), 5, 1.15); E.drift(cash, 0.9, 1.35, (0, -.1, 4.2), (0, -.1, 1.2)); m.attach(cash, "r", 1.45, LEN, (-.05, -.2, .0))
    m.arm_do("l", 1.4, 2.0, "hold"); m.arm_do("r", 1.4, 2.0, "hold"); m.arm_do("b", 2.1, LEN - .1, "cheer"); m.head(1.3, 2.0, "up"); m.head(2.4, 3.0, "nod")
    t1 = txt("100.000.000 đ", (0, -.4, 4.35), .42, (.10, .55, .20)); E.pop(t1, 1.5, FPS, .5)
    for i, (x, z) in enumerate([(-.9, 3.2), (.9, 3.4), (-.6, 4.0), (.7, 2.9)]):
        c = E.coin("coin", (x, -.3, z), .14); E.pop(c, 1.6 + .12 * i, FPS, .4)
    A.install(FPS); cam([(0, (0, -9, 2.5), (0, 0, 2.5), 3.6), (LEN, (0, -7.4, 2.35), (0, 0, 2.5), 3.4)])
elif SHOT == "2":    # P02 — đi tới ngân hàng
    E.street(); E.bank_front(3.0, 4.2); m = A.Actor("minh", (-2.6, 1.0), emos=("smile", "joy"))
    cash = E.money("cash", (0, 0, 0), 5, 1.0); m.walk(.0, LEN - 1.0, (-2.4, 1.2), (1.7, 1.2)); m.attach(cash, "r", 0, LEN, (-.05, -.2, .0)); m.arm_do("r", 0, LEN, "hold"); m.arm_do("l", 0, LEN, "hip")
    m.head(1.0, 1.8, "nod"); m.head(3.2, 4.0, "turn_r"); m.emo(2.5, "joy")
    A.install(FPS); cam([(0, (-1.5, -9, 2.4), (-1.0, 0, 2.2), 4.0), (LEN, (1.2, -9, 2.4), (1.4, 0, 2.2), 4.0)])
elif SHOT == "3":    # P03+P04 — tư vấn + yên tâm
    E.bank_inside(); E.blk("cnt", (3.4, .9, 1.15), (.9, 1.9, .58), (.50, .32, .20), ol=.025); E.blk("ctop", (3.7, 1.1, .1), (.9, 1.9, 1.2), (.95, .93, .9), ol=.02)
    n = A.Actor("ngan", (1.1, 2.55), emos=("smile", "joy", "wonder")); m = A.Actor("minh", (-1.0, .9), emos=("smile", "joy", "wonder", "think"))
    cash = E.money("cash", (0, 0, 0), 5, 1.0); m.attach(cash, "r", 0, 1.4, (-.05, -.25, 0)); m.arm_do("r", .0, 1.2, "hold"); m.arm_do("l", .0, 1.2, "hold")
    E.drift(cash, 1.4, 2.0, (-.55, .55, 1.0), (.9, 1.9, 1.35)); cash.location = (0, 0, 0)
    m.arm_do("r", 1.2, 1.8, "reach"); m.head(.2, .8, "nod"); n.arm_do("r", 2.0, 4.0, "point_side"); n.head(2.0, 2.6, "nod"); n.arm_do("l", 4.5, 6.2, "present"); n.emo(2.0, "smile")
    m.head(3.0, 3.6, "nod"); m.head(5.2, 5.8, "nod"); m.arm_do("l", 3.0, 6.5, "think"); m.emo(2.2, "smile")
    bd = E.blk("bd", (2.3, .12, 2.6), (.5, 3.85, 3.5), (.14, .26, .52), ol=.03); lines = [("KỲ HẠN GỬI", 4.0, 1.0), ("LÃI SUẤT", 3.35, 2.6), ("ĐÁO HẠN:", 2.7, 4.3), ("GỐC + LÃI", 2.15, 5.0)]
    ts = [bd]
    for s, z, t in lines:
        o = txt(s, (.5, 3.7, z + .2), .27, (1, .9, .3) if "LÃI" in s else (1, 1, 1)); E.pop(o, L("P03") + t - 1.0, FPS, .4); ts.append(o)
    E.pop(bd, L("P03") + .0, FPS, .5)
    # P04
    t4 = L("P04"); m.emo(t4 + .2, "joy"); m.arm_do("b", t4 + .4, t4 + 2.0, "hip"); m.arm_do("r", t4 + 2.4, t4 + 4.6, "wave"); n.emo(t4 + .3, "joy"); n.arm_do("r", t4 + .8, t4 + 3.0, "cheer")
    pb = E.blk("pass", (1.7, .1, 1.05), (-1.2, 2.2, 3.4), (.95, .95, .98), ol=.02); pt = txt("SỔ TIẾT KIỆM", (-1.2, 2.1, 3.75), .2, (.14, .26, .52))
    nums = ["100.000.000", "100.012.000", "100.024.000", "100.036.000", "100.048.000"]; E.pop(pb, t4 + .2, FPS, .4); E.pop(pt, t4 + .3, FPS, .4)
    for i, s in enumerate(nums):
        o = txt(s + " đ", (-1.2, 2.1, 3.25), .21, (.10, .55, .20)); E.show(o, t4 + 1.0 + i * 1.1, t4 + 1.0 + (i + 1) * 1.1 if i < 4 else None, FPS, NF)
    for i in range(4):
        c = E.coin("cn", (-1.9 + i * .3, 2.0, 2.4), .12); E.drift(c, t4 + 1.1 + i * 1.1, t4 + 1.8 + i * 1.1, (-1.9 + i * .3, 2.0, 2.4), (-1.9 + i * .3, 2.0, 3.0), FPS); E.show(c, t4 + 1.1 + i * 1.1, t4 + 1.85 + i * 1.1, FPS, NF)
    A.install(FPS); cam([(0, (.3, -10, 2.7), (.2, 0, 2.7), 4.6), (L("P04"), (.2, -9, 2.8), (-.2, 0, 2.8), 4.2), (LEN, (-.3, -8.6, 2.7), (-.4, 0, 2.7), 3.9)])
elif SHOT == "4":    # P05-P07 — câu hỏi: két sắt?
    E.vault(); E.safe(1.0, 2.4); m = A.Actor("minh", (-1.1, .2), emos=("think", "wonder", "worry", "smile"))
    m.emo(0, "think"); m.arm_do("r", .2, L("P06") + 1.0, "think"); m.head(.3, 1.5, "tilt"); m.look(.3, 1, 0); m.emo(L("P06"), "wonder"); m.look(L("P06"), 1, 1)
    m.arm_do("b", L("P06") + 1.2, L("P07"), "shrug"); m.emo(L("P07") + .2, "worry"); m.head(L("P07"), L("P07") + 1.6, "shake"); m.arm_do("l", L("P07") + .2, LEN - .1, "think")
    qs = [txt("?", (-1.9 + i * .55, -.5, 3.7 + (i % 2) * .25), .7, (1, .85, .2)) for i in range(3)]
    for i, o in enumerate(qs): E.pop(o, .2 + i * .22, FPS, .4)
    t6 = L("P06"); a = txt("NGÂN HÀNG LÀM GÌ", (0, -.4, 5.25), .36, (1, 1, 1)); b = txt("VỚI 100 TRIỆU?", (0, -.4, 4.75), .42, (1, .85, .2)); E.pop(a, t6 + .1, FPS, .4); E.pop(b, t6 + .5, FPS, .4)
    cash = E.money("cash", (0, 0, 0), 6, 1.5); E.drift(cash, t6 + 1.2, t6 + 2.0, (1.0, 1.0, 6.2), (1.0, .95, 3.3)); 
    t7 = L("P07"); c2 = txt("NẰM YÊN TRONG KÉT?", (0, -.6, 5.0), .34, (1, .6, .5)); E.pop(c2, t7 + .1, FPS, .4); E.show(a, 0, t7, FPS, NF); E.show(b, 0, t7, FPS, NF)
    for o in qs: E.show(o, 0, t7, FPS, NF); o.hide_render = False
    A.install(FPS); cam([(0, (-.2, -9.5, 2.8), (-.2, 0, 2.8), 4.4), (t6, (0, -9, 3.0), (-.1, 0, 3.0), 4.2), (LEN, (.3, -8.0, 2.4), (.3, 0, 2.4), 3.9)])
elif SHOT == "5":    # P08 — tiền đi đâu: cho vay
    E.street(); E.bank_front(0.0, 5.0); n = A.Actor("ngan", (-1.6, 1.4), emos=("smile", "joy")); t_ = A.Actor("tam", (1.8, 1.4), emos=("joy", "smile", "wonder"))
    n.arm_do("r", .5, LEN - .3, "point_side"); n.head(.5, 1.2, "nod"); t_.emo(0, "joy"); t_.arm_do("r", 1.0, 3.5, "wave"); t_.arm_do("l", 4.0, LEN - .3, "cheer")
    cash = E.money("cash", (0, 0, 0), 4, 1.0)
    path = [(0, 2.9, 1.6), (1.8, 2.0, 1.3), (3.6, 2.0, 1.3)]
    # biển + đạo cụ: nhà máy, nhà, cửa hàng
    fx = E.blk("fac", (1.5, 1.2, 1.1), (-1.5, 3.0, 5.2), (.8, .5, .4), ol=.02); E.blk("chim", (.28, .28, .9), (-1.85, 3.0, 6.0), (.55, .35, .3), ol=.02); E.blk("rf", (1.7, 1.3, .15), (-1.5, 3.0, 5.85), (.6, .3, .28))
    hs = E.blk("hs", (1.3, 1.1, .9), (1.5, 3.0, 5.2), (.95, .88, .6), ol=.02); E.blk("hr", (1.6, 1.3, .22), (1.5, 3.0, 5.78), (.78, .3, .26), ol=.02)
    sp = E.blk("shp", (1.3, 1.0, .9), (0, 3.0, 7.0), (.55, .78, .9), ol=.02); E.blk("awn", (1.5, .6, .12), (0, 2.6, 7.5), (.9, .3, .3), ol=.02)
    for o_, ts_ in ((fx, 1.2), (hs, 3.4), (sp, 5.6)): E.pop(o_, ts_ - .3, FPS, .4)
    labs = [("DOANH NGHIỆP", (-1.5, 2.6, 4.45), "fac"), ("MUA NHÀ", (1.5, 2.6, 4.45), "hs"), ("KINH DOANH", (0, 2.6, 6.2), "shp")]
    for i, (s_, p_, _) in enumerate(labs): o = txt(s_, p_, .26, (.14, .26, .52)); E.pop(o, 1.2 + i * 2.2, FPS, .4)
    arrows = []
    for i, (a_, b_) in enumerate([((-.2, 2.6, 2.0), (-1.5, 2.6, 5.0)), ((.2, 2.6, 2.0), (1.5, 2.6, 5.0)), ((0, 2.6, 2.0), (0, 2.6, 6.8))]):
        c = E.money(f"fl{i}", (0, 0, 0), 2, .8); st = 1.0 + i * 2.2; E.drift(c, st, st + 1.4, a_, b_, FPS); E.show(c, st, st + 1.5, FPS, NF); arrows.append(c)
    cash.location = (0, 0, 0); E.show(cash, 100, None, FPS, NF)
    A.install(FPS); cam([(0, (0, -11, 3.2), (0, 0, 3.2), 5.0), (LEN, (0, -10, 4.3), (0, 0, 4.3), 4.8)])
elif SHOT == "6":    # P09-P10 — 4% vs 9%
    E.home(); E.blk("pan", (4.4, .12, 5.2), (0, 2.3, 3.3), (.97, .97, 1.0), ol=.03)
    m = A.Actor("minh", (-1.5, .4), emos=("smile", "wonder", "worry")); t_ = A.Actor("tam", (1.5, .4), emos=("joy", "wonder", "smile"))
    tt = L("P09"); m.arm_do("r", .3, 4.0, "point_up"); t_.arm_do("l", 2.6, 6.5, "point_up"); m.emo(2.0, "wonder"); t_.emo(2.6, "joy"); m.head(.5, 1.0, "nod")
    b1 = E.blk("b1", (.9, .5, 1.0), (-1.2, 2.0, .5), (.85, .35, .35), ol=.025); b2 = E.blk("b2", (.9, .5, 1.0), (1.2, 2.0, .5), (.35, .72, .40), ol=.025)
    for o, h, t0, t1 in ((b1, 1.5, .6, 3.0), (b2, 3.3, 3.2, 6.0)):
        o.scale = (.9, .5, .001); o.location.z = 0; o.keyframe_insert("scale", frame=fr(t0)); o.keyframe_insert("location", frame=fr(t0)); o.scale = (.9, .5, h); o.location.z = h / 2; o.keyframe_insert("scale", frame=fr(t1)); o.keyframe_insert("location", frame=fr(t1))
    l1 = txt("TRẢ CHO BẠN", (-1.2, 1.5, 4.9), .24, (.85, .3, .3)); v1 = txt("4%/năm", (-1.2, 1.5, 4.45), .42, (.85, .3, .3)); l2 = txt("CHO VAY", (1.2, 1.5, 4.9), .24, (.2, .6, .3)); v2 = txt("9%/năm", (1.2, 1.5, 4.45), .42, (.2, .6, .3))
    E.pop(l1, .5, FPS, .4); E.pop(v1, .9, FPS, .4); E.pop(l2, 3.0, FPS, .4); E.pop(v2, 3.4, FPS, .4)
    g = txt("CHÊNH LỆCH", (0, 1.2, 3.2), .28, (.14, .26, .52)); q = txt("= LỢI NHUẬN?", (0, 1.2, 2.75), .3, (.14, .26, .52)); E.pop(g, tt + 6.0, FPS, .4); E.pop(q, tt + 6.6, FPS, .4)
    x = txt("✕", (0, 1.0, 1.7), 1.5, (.9, .15, .15)); E.pop(x, L("P10") + .15, FPS, .35)
    n = A.Actor("ngan", (0, -1.2), emos=("smile", "worry", "joy")); n.emo(0, "smile"); n.arm_do("b", L("P10") + .1, LEN, "cross"); n.head(L("P10") + .1, LEN, "shake"); n.emo(L("P10"), "worry")
    n.root.location = (0, -1.2 - 40, 0); n.root.keyframe_insert("location", frame=1); n.root.location = (0, -1.2, 0); n.root.keyframe_insert("location", frame=fr(L("P10") - .05) - 1); n.root.keyframe_insert("location", frame=fr(L("P10") - .02))
    n.root.location = (0, -41, 0); n.root.keyframe_insert("location", frame=fr(L("P10") - .02) - 1)
    A.install(FPS); cam([(0, (0, -10, 2.6), (0, 0, 2.7), 4.5), (LEN, (0, -9, 2.8), (0, 0, 2.8), 4.2)])
elif SHOT == "7":    # P11 — mô hình khổng lồ
    E.street(); E.bank_front(0, 4.0); n = A.Actor("ngan", (-1.7, 1.2), emos=("joy", "smile")); n.emo(0, "joy"); n.arm_do("r", .6, LEN - .3, "present"); n.head(1, 1.8, "nod")
    labs = [("HUY ĐỘNG VỐN", 3.9), ("QUẢN LÝ RỦI RO", 4.8), ("CẤP TÍN DỤNG", 5.7), ("THANH TOÁN", 6.6), ("KIẾM TIỀN", 7.5)]
    t0 = L("P11"); times = [2.3, 4.4, 6.0, 7.2, 8.4]
    for (s, z), tm in zip(labs, times):
        bg = E.blk("tg", (3.3, .1, .62), (0, -.2, z), (.14, .26, .52), ol=.025); o = txt(s, (0, -.28, z - .13), .27, (1, 1, 1)); E.pop(bg, tm, FPS, .35); E.pop(o, tm + .05, FPS, .35)
    for i, (s, tm) in enumerate(zip(["🏦", "🛡", "🔑", "💳", "📈"], times)): pass
    cs = [E.coin("c", (-.9 + .45 * i, -.3, 1.2), .15) for i in range(5)]
    for i, c in enumerate(cs): E.drift(c, 1.0, LEN, (c.location.x, c.location.y, c.location.z + 6), (c.location.x, c.location.y, c.location.z - 1), FPS)
    for c in cs: c.hide_render = True
    A.install(FPS); cam([(0, (0, -12, 3.4), (0, 0, 3.4), 5.0), (LEN, (0, -11, 5.4), (0, 0, 5.4), 4.8)])
else:                # 8: P12 — mở đầu nội dung, ba nhân vật
    E.street(); E.bank_front(0, 6.0)
    m = A.Actor("minh", (-1.3, .8), emos=("joy", "smile")); n = A.Actor("ngan", (0, .4), emos=("joy", "smile")); t_ = A.Actor("tam", (1.3, .8), emos=("joy", "smile"))
    for a in (m, n, t_): a.emo(0, "joy")
    m.arm_do("r", .5, 3.5, "wave"); t_.arm_do("l", 1.2, 4.0, "wave"); n.arm_do("b", 2.0, 5.0, "present"); m.arm_do("b", 5.5, 8.5, "cheer"); t_.arm_do("b", 5.8, 8.5, "cheer"); n.arm_do("b", 6.0, 8.5, "hands_up")
    for a in (m, n, t_): a.head(1.0, 1.8, "nod"); a.head(5.0, 5.8, "nod")
    h1 = txt("NGÂN HÀNG", (0, -.3, 5.3), .6, (.14, .26, .52)); h2 = txt("KIẾM TIỀN TỪ ĐÂU?", (0, -.3, 4.6), .42, (.85, .30, .30)); E.pop(h1, .6, FPS, .5); E.pop(h2, 1.2, FPS, .5)
    h3 = txt("TẬP 01", (0, -.3, 6.15), .26, (.5, .5, .5)); E.pop(h3, .4, FPS, .4)
    for i in range(10):
        c = E.coin("cf", (-1.8 + i * .4, -.4, 6.5), .12); st = 4.0 + (i % 5) * .5; E.drift(c, st, st + 3.0, (-1.8 + i * .4, -.4, 7.5), (-1.8 + i * .4 + (i % 3 - 1) * .3, -.4, .2), FPS); E.show(c, st, st + 3.0, FPS, NF)
    A.install(FPS); cam([(0, (0, -10.5, 2.6), (0, 0, 2.9), 4.2), (LEN, (0, -9, 2.8), (0, 0, 3.0), 3.7)])

finish()
