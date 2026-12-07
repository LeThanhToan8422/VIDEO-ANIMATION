"""TÀI CHÍNH EP01 — PHẦN 2: tiền gửi của bạn thực sự là gì? (khoản nợ của ngân hàng; bảng cân đối = chiếc cân). TC_SHOT=a|b|c|d"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tc_core import *
import tc_props as P
SHOTS = {"a": ["Q201", "Q202", "Q203"], "b": ["Q204", "Q205", "Q206", "Q207", "Q208"], "c": ["Q209", "Q210", "Q211"], "d": ["Q212", "Q213", "Q214", "Q215", "Q216", "Q217"]}
setup(SHOTS); from tc_core import *   # lấy lại LEN/NF/sc/FONT (import * chỉ chép giá trị lúc import: LEN=0 làm hỏng mọi cử chỉ/đi/camera tới LEN)

if SHOT == "a":      # nghĩ là tài sản của mình… nhưng với ngân hàng là NỢ
    E.bank_inside(); E.blk("cnt", (3.4, .9, 1.15), (.9, 1.9, .58), (.50, .32, .20), ol=.025); E.blk("ctop", (3.7, 1.1, .1), (.9, 1.9, 1.2), (.95, .93, .9), ol=.02)
    n = A.Actor("ngan", (1.1, 2.55), emos=("smile", "wonder", "joy")); m = A.Actor("minh", (-1.0, .9), emos=("wonder", "smile", "think"))
    m.emo(0, "wonder"); m.head(.4, 1.0, "tilt"); n.arm_do("r", L("Q202"), L("Q202") + 2.5, "present"); n.head(L("Q202"), L("Q202") + .8, "nod")
    c1 = E.money("cash", (0, 0, 0), 5, 1.0); m.attach(c1, "r", 0, LEN, (-.05, -.3, 0)); m.arm_do("r", 0, LEN, "hold")
    t2 = L("Q202"); q = txt("KHOẢN TIỀN GỬI = ?", (-.3, 3.6, 4.2), .34, (.14, .26, .52), t=t2 + .2, until=L("Q203") + .2)
    t3 = L("Q203"); n.emo(t3, "joy"); n.arm_do("b", t3 + .2, t3 + 2.0, "point_up"); st = stamp("NỢ", (.3, 3.5, 3.5), 1.6, (.85, .15, .15), t3 + .5)
    A.install(FPS); std_cam(2.8, 3.2, 4.8, 4.0, 10.5, 0, .3)
elif SHOT == "b":    # hai phía: tài sản của bạn / nghĩa vụ của ngân hàng
    E.bank_inside(); n = A.Actor("ngan", (1.2, 1.4), emos=("smile", "joy", "worry")); m = A.Actor("minh", (-1.2, 1.4), emos=("smile", "joy", "wonder"))
    E.blk("div", (.08, .1, 4.4), (0, 3.8, 3.6), (.9, .75, .3))
    t4, t5, t6, t7, t8 = [L(k) for k in ("Q204", "Q205", "Q206", "Q207", "Q208")]
    cash = E.money("cash", (-1.2, 3.7, 3.6), 5, 1.2); E.pop(cash, t5 + .3, FPS, .5)
    card([("TÀI SẢN", .6, .1), ("CỦA BẠN", .1, .25), ("100 triệu", -.5, .4)], (-1.25, 3.7, 4.7), 2.1, 1.7, t5 + .2, (.14, .45, .25), .28)
    card([("NGHĨA VỤ", .6, .1), ("CỦA NGÂN HÀNG", .1, .25), ("phải trả bạn", -.5, .4)], (1.25, 3.7, 4.7), 2.1, 1.7, t6 + .5, (.55, .2, .2), .24)
    m.arm_do("r", t5 + .3, t5 + 3.5, "present"); n.arm_do("l", t6 + .5, t6 + 4.0, "present"); m.head(t5, t5 + .8, "nod"); n.head(t6 + .5, t6 + 1.2, "nod")
    iou = E.blk("iou", (.7, .04, .9), (0, 0, 0), (1, .95, .8), ol=.015); E.show(iou, t7 + .3, None); n.attach(iou, "l", t7 + .3, LEN, (0, -.35, .1)); m.arm_do("r", t7 + 1.0, LEN - .2, "reach")
    st = txt("ĐANG NỢ BẠN", (0, 3.6, 3.0), .36, (.85, .2, .2), t=t7 + .6); st2 = txt("100 TRIỆU", (0, 3.6, 2.55), .46, (.85, .2, .2), t=t7 + 1.0)
    n.emo(t8, "joy"); m.emo(t8, "think")
    A.install(FPS); std_cam(2.9, 3.0, 4.9, 4.3, 10.8)
elif SHOT == "c":    # bảng cân đối kế toán = chiếc cân hai bên
    E.home(); E.blk("pan", (4.6, .12, 8.5), (0, 2.3, 4.5), (.97, .97, 1.0), ol=.03)
    t9, t10, t11 = L("Q209"), L("Q210"), L("Q211")
    pans = P.balance(0, 1.4, 4.0, 1.5, angles=[(0, .0), (t9 + .3, .06), (t9 + 1.0, -.05), (t9 + 1.8, .03), (t10, .0), (t11 + 2, .02), (LEN, .0)])
    txt("BẢNG CÂN ĐỐI KẾ TOÁN", (0, 1.9, 7.6), .36, (.14, .26, .52), t=.2)
    L1 = txt("TÀI SẢN", (-1.5, 1.2, 6.3), .34, (.14, .45, .25), t=t10 - .2); R1 = txt("NGUỒN VỐN & NGHĨA VỤ", (1.5, 1.2, 6.5), .2, (.55, .2, .2), t=t11 - .2)
    items_l = [("Tiền mặt", t10 + .8), ("Tiền gửi NHTW", t10 + 2.2), ("Cho vay", t10 + 3.6), ("Trái phiếu", t10 + 5.0)]
    items_r = [("Tiền gửi khách hàng", t11 + .8), ("Vay tổ chức khác", t11 + 2.4), ("Vốn chủ sở hữu", t11 + 4.0)]
    for i, (s, tt) in enumerate(items_l):
        b = E.blk("it", (1.45, .1, .42), (-1.5, 1.2, 5.6 - i * .55), (.86, .94, .86), ol=.015); E.pop(b, tt, FPS, .35); o = txt(s, (-1.5, 1.1, 5.52 - i * .55), .17, (.1, .3, .1), t=tt + .05)
    for i, (s, tt) in enumerate(items_r):
        b = E.blk("it", (1.5, .1, .42), (1.5, 1.2, 5.6 - i * .55), (.95, .86, .86), ol=.015); E.pop(b, tt, FPS, .35); o = txt(s, (1.5, 1.1, 5.52 - i * .55), .15, (.5, .15, .15), t=tt + .05)
    for k, c in (("L", (.45, .78, .45)), ("R", (.85, .45, .45))):
        mm = E.money("m" + k, (0, 0, 0), 4, 1.0); mm.parent = pans[k]; E.pop(mm, t10 if k == "L" else t11, FPS, .5)
    n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "joy")); n.arm_do("r", t10 + .3, LEN - .3, "point_side"); n.head(t10, t10 + .8, "nod")
    A.install(FPS); std_cam(3.9, 4.2, 5.2, 5.0, 11.5)
else:                # d: gửi thêm 100 triệu → hai bên cùng tăng; vì sao nhận nợ: nguồn vốn → tài sản sinh lời
    E.home(); E.blk("pan", (4.6, .12, 8.5), (0, 2.3, 4.5), (.97, .97, 1.0), ol=.03)
    t12, t13, t14, t15, t16, t17 = [L(k) for k in ("Q212", "Q213", "Q214", "Q215", "Q216", "Q217")]
    pans = P.balance(0, 1.4, 3.7, 1.5, angles=[(0, .0), (t12 + 1.5, .0), (t13 + 1.0, .0)])
    m = A.Actor("minh", (-1.9, -.5), emos=("smile", "joy", "think")); n = A.Actor("ngan", (1.9, -.5), emos=("smile", "joy"))
    cash = E.money("cash", (0, 0, 0), 4, 1.0); cash.parent = pans["R"]; E.pop(cash, t12 + .8, FPS, .5)
    cash2 = E.money("cash2", (0, 0, 0), 4, 1.0); cash2.parent = pans["L"]; E.pop(cash2, t13 + .6, FPS, .5)
    txt("+100 triệu", (1.5, 1.2, 6.2), .34, (.5, .15, .15), t=t12 + 1.0); txt("+100 triệu", (-1.5, 1.2, 6.2), .34, (.14, .45, .25), t=t13 + .8)
    txt("VỪA CÓ NGUỒN VỐN", (0, 1.5, 7.6), .3, (.14, .26, .52), t=t13 + 1.2); txt("VỪA CÓ NGHĨA VỤ TRẢ NỢ", (0, 1.5, 7.15), .3, (.55, .2, .2), t=t13 + 2.0)
    m.arm_do("r", t12 + .3, t12 + 2.0, "present"); m.arm_do("b", t14, t14 + 2.5, "shrug"); n.arm_do("r", t15, LEN - .3, "point_up"); n.emo(t14, "smile"); n.head(t15, t15 + .8, "nod")
    q = txt("TẠI SAO LẠI MUỐN NHẬN NỢ?", (0, 1.4, 5.2), .3, (.85, .3, .3), t=t14 + .3, until=t15 - .1)
    g1 = txt("NGUỒN VỐN", (-1.5, 1.0, 4.6), .3, (.14, .26, .52), t=t16 + .2); g2 = txt("TÀI SẢN SINH LỜI", (1.5, 1.0, 4.6), .26, (.14, .45, .25), t=t16 + 1.2); ar = arrow((-.7, 1.0, 4.1), (.7, 1.0, 4.1), (.9, .75, .3), t16 + .8)
    for i in range(4): c = E.coin("c", (-.6 + i * .4, 1.0, 3.5), .14); E.pop(c, t17 + .3 + i * .25, FPS, .4)
    txt("MÔ HÌNH KINH DOANH BẮT ĐẦU TẠO LỢI NHUẬN", (0, 1.0, 3.0), .19, (.14, .26, .52), t=t17 + 1.0)
    A.install(FPS); std_cam(3.9, 4.0, 5.2, 4.8, 11.5)
finish()
