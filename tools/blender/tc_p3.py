"""TÀI CHÍNH EP01 — PHẦN 3: chênh lệch lãi suất, ví dụ 100 tỷ, NIM. TC_SHOT=a..e"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tc_core import *
import tc_props as P
SHOTS = {"a": ["Q301", "Q302", "Q303", "Q304"], "b": ["Q305", "Q306", "Q307", "Q308", "Q309", "Q310"], "c": ["Q311", "Q312", "Q313", "Q314"], "d": ["Q315", "Q316", "Q317"], "e": ["Q318", "Q319", "Q320", "Q321", "Q322"]}
setup(SHOTS); from tc_core import *   # lấy lại LEN/NF/sc/FONT (import * chỉ chép giá trị lúc import: LEN=0 làm hỏng mọi cử chỉ/đi/camera tới LEN)
def board_room(): E.home(); E.blk("pan", (4.8, .12, 9.0), (0, 2.3, 4.7), (.97, .97, 1.0), ol=.03)
if SHOT == "a":
    E.street(); E.bank_front(0, 5.0); m = A.Actor("minh", (-1.8, 1.3), emos=("smile", "joy", "wonder")); t_ = A.Actor("tam", (1.8, 1.3), emos=("joy", "smile", "wonder")); n = A.Actor("ngan", (0, 1.0), emos=("smile", "joy"))
    t1, t2, t3, t4 = [L(k) for k in SHOTS["a"]]
    m.arm_do("r", t1 + .3, t1 + 3, "present"); n.arm_do("b", t2, t2 + 3, "present"); n.head(t2, t2 + .8, "nod"); t_.arm_do("l", t2 + 3, t3, "wave"); n.arm_do("r", t3, t3 + 3, "point_side"); n.head(t3 + 1, t3 + 1.8, "nod")
    m.emo(t4, "wonder"); t_.emo(t4, "wonder"); n.arm_do("b", t4, LEN - .3, "shrug")
    cash = E.money("c1", (0, 0, 0), 3, .8); E.drift(cash, t1 + 1.0, t1 + 3.0, (-1.4, 2.4, 2.1), (-.3, 2.4, 2.1)); E.show(cash, t1 + 1.0, t1 + 3.1)
    cash2 = E.money("c2", (0, 0, 0), 3, .8); E.drift(cash2, t2 + 1.0, t2 + 4.0, (-.3, 2.4, 2.1), (-1.4, 2.4, 2.1)); E.show(cash2, t2 + 1.0, t2 + 4.1)
    cash3 = E.money("c3", (0, 0, 0), 3, .8); E.drift(cash3, t3 + .5, t3 + 3.5, (.3, 2.4, 2.1), (1.4, 2.4, 2.1)); E.show(cash3, t3 + .5, t3 + 3.6)
    tag("NGƯỜI GỬI TIỀN", (-1.3, 1.0, 4.7), 2.2, t1 + .3, (.14, .45, .25), .2); tag("NGƯỜI VAY", (1.3, 1.0, 4.7), 2.0, t1 + .5, (.85, .45, .2), .22)
    tag("TRẢ LÃI THẤP", (-1.1, 1.0, 5.6), 2.0, t2 + .5, (.14, .45, .25), .22); tag("THU LÃI CAO", (1.1, 1.0, 6.3), 2.0, t3 + .3, (.8, .25, .25), .22)
    br = txt("CHÊNH LỆCH LÃI SUẤT", (0, 0.9, 7.2), .27, (.14, .26, .52), t=t4 + .3); br2 = txt("= THU NHẬP LÃI THUẦN", (0, .9, 6.85), .24, (.14, .26, .52), t=t4 + 1.0)
    A.install(FPS); std_cam(3.3, 3.5, 5.0, 4.5, 11.5)
elif SHOT == "b":
    board_room(); n = A.Actor("ngan", (0, -.9), emos=("smile", "joy")); m = A.Actor("minh", (-1.9, -.5), emos=("smile", "wonder")); t_ = A.Actor("tam", (1.9, -.5), emos=("smile", "wonder"))
    ts = [L(k) for k in SHOTS["b"]]; E.blk("bd", (4.6, .12, 5.4), (0, 2.0, 5.6), (.14, .30, .22), ol=.04); txt("VÍ DỤ MINH HỌA", (0, 1.8, 8.0), .3, (1, .9, .4), t=ts[0] + .1)
    rows = [("NGUỒN TIỀN GỬI: 100 TỶ", 7.2, ts[1] + 1.0, (1, 1, 1)), ("LÃI SUẤT HUY ĐỘNG: 4%/năm", 6.6, ts[1] + 3.5, (1, .85, .5)), ("CHI PHÍ LÃI = 100 × 4% = 4 TỶ", 5.8, ts[2] + 1.0, (1, .55, .5)),
            ("LỢI SUẤT CHO VAY: 9%/năm", 5.1, ts[3] + 1.5, (.6, 1, .6)), ("THU NHẬP LÃI = 100 × 9% = 9 TỶ", 4.3, ts[4] + 1.0, (.6, 1, .6))]
    for s, z, t, c in rows: txt(s, (0, 1.8, z), .24, c, t=t)
    txt("9 − 4 = 5 TỶ", (0, 1.8, 3.2), .55, (1, .9, .3), t=ts[5] + .8); txt("CHÊNH LỆCH / NĂM", (0, 1.8, 2.55), .26, (1, 1, 1), t=ts[5] + 1.6)
    n.arm_do("r", ts[1] + .5, ts[2], "point_side"); n.arm_do("r", ts[3], ts[4] + 2, "point_side"); n.arm_do("b", ts[5] + .5, LEN - .3, "point_up"); n.head(ts[1], ts[1] + .8, "nod"); n.emo(ts[5], "joy")
    m.head(ts[2], ts[2] + .8, "nod"); t_.head(ts[4], ts[4] + .8, "nod"); m.emo(ts[5], "joy"); t_.emo(ts[5], "joy"); m.arm_do("b", ts[5] + 1.2, LEN - .3, "cheer")
    A.install(FPS); std_cam(4.3, 4.5, 5.2, 4.9, 12)
elif SHOT == "c":
    board_room(); ts = [L(k) for k in SHOTS["c"]]; n = A.Actor("ngan", (-1.7, -.6), emos=("smile", "joy", "worry")); m = A.Actor("minh", (1.7, -.6), emos=("smile", "wonder"))
    sec = [stamp("CHỈ LÀ VÍ DỤ MINH HỌA", (0, 1.8, 8.0), .32, (.85, .2, .2), ts[0] + .3, 0)]
    tank = E.cylx("tank", 1.1, 1.5, (0, 2.0, 4.6), (.72, .8, .9), ol=.03); E.pop(tank, ts[1] + .3, FPS, .5); sec.append(tank)
    sec += [txt("BẢNG CÂN ĐỐI", (0, .7, 4.7), .28, (.14, .26, .52), t=ts[1] + .6), txt("TỔNG THỂ", (0, .7, 4.35), .28, (.14, .26, .52), t=ts[1] + .8)]
    for i, (s_, x) in enumerate([("TIỀN GỬI", -2.0), ("VỐN CHỦ SỞ HỮU", 0), ("VAY TỔ CHỨC KHÁC", 2.0)]):
        sec += tag(s_, (x, 1.3, 7.3), 1.65, ts[1] + 1.0 + i * 1.0, (.14, .26, .52), .15); sec.append(arrow((x * .5, 1.3, 6.9), (x * .2, 1.6, 5.8), (.9, .75, .3), ts[1] + 1.4 + i * 1.0))
    sec.append(arrow((0, 1.6, 3.7), (0, 1.6, 3.0), (.9, .75, .3), ts[1] + 4.5)); sec += tag("DANH MỤC TÀI SẢN SINH LỜI", (0, 1.3, 2.7), 3.4, ts[1] + 4.8, (.14, .45, .25), .2)
    for o in sec: E.show(o, 0, ts[2] + .2)
    for i, s_ in enumerate(["QUẢN LÝ THANH KHOẢN", "AN TOÀN VỐN", "KHẢ NĂNG THANH TOÁN"]): tag(s_, (0, 1.3, 7.0 - i * 1.2), 3.6, ts[2] + .8 + i * 1.6, (.55, .3, .25), .22)
    n.arm_do("r", ts[1] + .5, ts[1] + 5, "point_side"); n.head(ts[1], ts[1] + .8, "nod"); m.emo(ts[2], "wonder"); m.head(ts[2] + 2, ts[2] + 2.8, "nod"); n.emo(ts[2], "smile"); n.arm_do("b", ts[3], LEN - .3, "shrug")
    A.install(FPS); std_cam(4.3, 4.5, 5.2, 4.9, 12)
elif SHOT == "d":
    board_room(); ts = [L(k) for k in SHOTS["d"]]; n = A.Actor("ngan", (-1.8, -.6), emos=("smile", "worry", "joy")); m = A.Actor("minh", (1.8, -.6), emos=("wonder", "smile"))
    b = bar(0, 1.6, 1.3, 3.6, ts[0] + .2, ts[0] + 1.2, (.35, .72, .40), 2.9); txt("5 TỶ", (0, 1.1, 7.0), .5, (.1, .45, .15), t=ts[0] + .8)
    chips = [("NHÂN SỰ", 3.0), ("VẬN HÀNH HỆ THỐNG", 2.4), ("CÔNG NGHỆ", 2.0), ("CHI NHÁNH", 1.6), ("QUẢN LÝ RỦI RO", 1.2), ("DỰ PHÒNG TÍN DỤNG", .9)]
    tt = ts[1]; h = 3.6; step = (Dd("Q316") - 1.0) / len(chips)
    for i, (s, drop) in enumerate(chips):
        tc_ = tt + .3 + i * step; hh = 3.6 - (i + 1) * .45 - (.2 if i == 5 else 0)
        o = tag(s, (-1.45 if i % 2 == 0 else 1.45, 1.3, 6.5 - (i % 3) * .85), 2.1, tc_, (.8, .3, .3), .17, until=tc_ + 1.6)
        bar_to(b, tc_ + .6, tc_ + 1.2, h, max(hh, .6), 2.9); h = max(hh, .6)
    txt("CHƯA PHẢI LỢI NHUẬN CUỐI CÙNG", (0, 1.0, 8.0), .24, (.85, .2, .2), t=ts[0] + 1.2)
    n.emo(ts[1], "smile"); n.arm_do("r", ts[1] + .5, ts[2] - .3, "point_side"); n.head(ts[1], ts[1] + .8, "nod"); m.emo(ts[2], "wonder"); n.emo(ts[2], "joy"); n.arm_do("b", ts[2] + .5, LEN - .3, "present")
    txt("CHÊNH LỆCH LÃI ≠ TOÀN BỘ LỢI NHUẬN", (0, 1.0, 2.6), .2, (.14, .26, .52), t=ts[2] + .4)
    A.install(FPS); std_cam(4.0, 4.3, 5.2, 4.9, 12)
else:
    board_room(); ts = [L(k) for k in SHOTS["e"]]; n = A.Actor("ngan", (-1.8, -.6), emos=("smile", "joy", "worry")); t_ = A.Actor("tam", (1.8, -.6), emos=("smile", "worry", "wonder"))
    card([("NIM", .65, .1), ("BIÊN LÃI RÒNG", .15, .3), ("Net Interest Margin", -.35, .5)], (0, 1.8, 7.9), 3.8, 1.8, ts[0] + .2, (.14, .26, .52), .36)
    txt("THU NHẬP LÃI THUẦN", (0, 1.4, 6.45), .28, (.14, .45, .25), t=ts[1] + .5); ln = E.blk("fl", (3.3, .05, .05), (0, 1.4, 6.2), (.2, .2, .2)); E.pop(ln, ts[1] + .7, FPS, .3)
    txt("TÀI SẢN SINH LỜI BÌNH QUÂN", (0, 1.4, 5.8), .24, (.14, .26, .52), t=ts[1] + 1.2)
    g = E.cylx("gauge", 1.15, .15, (0, 1.8, 4.1), (.95, .95, .98), rot=(math.radians(90), 0, 0), ol=.03); E.pop(g, ts[2] + .2, FPS, .4)
    pv = bpy.data.objects.new("pivot", None); bpy.context.collection.objects.link(pv); pv.location = (0, 1.6, 4.1); nd = E.blk("needle", (.1, .1, .55), (0, 0, 0), (.85, .2, .2), ol=.015); nd.parent = pv; nd.location = (0, 0, .5)
    pv.rotation_euler = (0, math.radians(70), 0); pv.keyframe_insert("rotation_euler", frame=fr(ts[2] + .2))
    pv.rotation_euler = (0, math.radians(-50), 0); pv.keyframe_insert("rotation_euler", frame=fr(ts[3] + .5))
    t1_ = [txt("NIM CAO ≠ NGÂN HÀNG TỐT NHẤT", (0, 1.0, 2.85), .24, (.85, .2, .2), t=ts[3] + .8), txt("RỦI RO TÍN DỤNG CAO HƠN!", (0, 1.0, 2.5), .24, (.85, .35, .1), t=ts[3] + 3.0)]
    for o in t1_: E.show(o, 0, ts[4] + .3)
    txt("THU LÃI CAO + THU HỒI ĐƯỢC NỢ", (0, 1.0, 2.7), .24, (.14, .45, .25), t=ts[4] + 1.0)
    n.arm_do("r", ts[1], ts[1] + 5, "point_side"); n.head(ts[1], ts[1] + .8, "nod"); t_.emo(ts[3], "worry"); t_.arm_do("b", ts[3] + 3, ts[4], "shrug"); n.emo(ts[4], "joy"); n.head(ts[4] + 2, ts[4] + 3, "nod")
    A.install(FPS); std_cam(4.3, 4.3, 5.2, 4.9, 12)
finish()
