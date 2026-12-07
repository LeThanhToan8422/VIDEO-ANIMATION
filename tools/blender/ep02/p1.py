"""TÀI CHÍNH EP02 — PHẦN 1: mở đầu, một khoản vay có thể tạo ra tiền mới? (L101–L115). TC_SHOT=a|b|c|d|e|f
  TC_EP=ep02 TC_SHOT=a blender -b -P tools/blender/ep02/p1.py -- D:/.../output/tai-chinh/ep02/doc/p1"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
from tc_core import *
import kit as K
SHOTS = {"a": ["L101", "L102"], "b": ["L103", "L104", "L105"], "c": ["L106", "L107", "L108"], "d": ["L109", "L110"], "e": ["L111", "L112", "L113"], "f": ["L114", "L115"]}
setup(SHOTS); from tc_core import *; tag = K.tag

if SHOT == "a":      # bước vào ngân hàng xin vay 1 tỷ
    E.street(); E.bank_front(3.0, 4.2); m = A.Actor("minh", (-2.6, 1.0), emos=("smile", "think"))
    fold = E.blk("fold", (.5, .05, .65), (0, 0, 0), (.95, .85, .45), ol=.015); m.attach(fold, "r", 0, LEN, (-.05, -.25, .0)); m.arm_do("r", 0, LEN, "hold"); m.arm_do("l", 0, LEN, "hip")
    m.walk(.0, LEN - 1.0, (-2.4, 1.2), (1.7, 1.2)); m.head(1.0, 1.8, "nod"); m.head(4.0, 4.8, "turn_r")
    tag("VAY 1 TỶ ĐỒNG MUA NHÀ", (-.2, 2.4, 7.4), 4.4, .4, K.BLUE, .24, until=L("L102") + .2)
    t2 = L("L102"); tag("KIỂM TRA HỒ SƠ · THU NHẬP · TÀI SẢN BẢO ĐẢM", (-.2, 2.4, 6.5), 4.6, t2 + .3, K.TEAL, .16, h=.8); tag("NGÂN HÀNG ĐỒNG Ý", (-.2, 2.4, 5.6), 3.4, t2 + 2.2, K.GREEN, .26)
    A.install(FPS); cam([(0, (-1.5, -9, 2.6), (-1.0, 0, 2.5), 4.4), (LEN, (1.0, -9, 2.8), (1.3, 0, 2.7), 4.4)])
elif SHOT == "b":    # ghi có vào tài khoản
    E.bank_inside(); E.blk("cnt", (3.4, .9, 1.15), (.9, 1.9, .58), (.50, .32, .20), ol=.025); E.blk("ctop", (3.7, 1.1, .1), (.9, 1.9, 1.2), (.95, .93, .9), ol=.02)
    n = A.Actor("ngan", (1.1, 2.55), emos=("smile", "joy")); m = A.Actor("minh", (-1.0, .9), emos=("wonder", "smile", "joy"))
    t3, t4, t5 = L("L103"), L("L104"), L("L105")
    E.blk("mon", (.9, .06, .62), (1.6, 1.85, 1.62), (.12, .14, .2), ol=.015); scr = E.glow("scr", (.78, .04, .5), (1.6, 1.8, 1.62), (.35, .7, 1.0), 1.6)
    n.arm_do("r", t3 + .2, t3 + 2.5, "count"); n.head(t3, t3 + .8, "nod"); m.head(.3, 1.0, "nod")
    a1 = txt("TÀI KHOẢN CỦA BẠN", (0, -.4, 5.4), .3, (1, 1, 1), t=t3 + .4, until=t4); v1 = txt("+ 1.000.000.000 đ", (0, -.4, 4.7), .46, (.10, .55, .20), t=t3 + 1.6)
    for i in range(6): c = E.coin("c", (-1.2 + i * .45, -.3, 3.2), .16); E.pop(c, t3 + 1.8 + i * .12, FPS, .35)
    m.emo(t4, "joy"); m.arm_do("b", t4 + .2, t4 + 2.5, "cheer"); m.emo(t5, "smile"); m.arm_do("r", t5, LEN - .1, "hip")
    tag("THANH TOÁN · CHUYỂN KHOẢN · GIAO DỊCH", (0, 2.4, 3.95), 4.6, t4 + 1.0, K.TEAL, .17, h=.7, until=t5)
    tag("MỌI CHUYỆN CÓ VẺ RẤT BÌNH THƯỜNG", (0, 2.4, 3.95), 4.6, t5 + .2, K.BLUE, .17, h=.7)
    A.install(FPS); cam([(0, (.3, -10, 2.8), (.2, 0, 2.8), 4.6), (LEN, (.2, -8.8, 2.9), (.1, 0, 2.9), 4.0)])
elif SHOT == "c":    # có ai gửi 1 tỷ tiền mặt trước chưa?
    E.vault(); E.safe(1.0, 2.4); m = A.Actor("minh", (-1.1, .2), emos=("think", "wonder", "worry"))
    t6, t7, t8 = L("L106"), L("L107"), L("L108")
    m.emo(0, "think"); m.arm_do("r", .2, LEN - .2, "think"); m.head(.2, 1.4, "tilt"); m.look(.3, 1, 0); m.emo(t7, "wonder"); m.head(t8, t8 + 1.5, "shake"); m.emo(t8 + .5, "worry")
    for i in range(3): o = txt("?", (-1.9 + i * .55, -.5, 3.7 + (i % 2) * .25), .7, (1, .85, .2)); E.pop(o, .2 + i * .22, FPS, .4)
    a = txt("AI ĐÃ MANG ĐÚNG", (0, -.4, 5.5), .36, (1, 1, 1), t=t7 + .1); b = txt("1 TỶ TIỀN MẶT", (0, -.4, 4.95), .42, (1, .85, .2), t=t7 + .5); c = txt("ĐẾN GỬI TRƯỚC?", (0, -.4, 4.4), .36, (1, 1, 1), t=t7 + 1.0)
    cash = E.money("cash", (0, 0, 0), 6, 1.5); E.drift(cash, t7 + 1.5, t7 + 2.3, (1.0, 1.0, 6.2), (1.0, .95, 3.3)); E.show(cash, t7 + 1.5, t8)
    d = txt("PHẢI CÓ NGƯỜI KHÁC GỬI 1 TỶ", (0, -.5, 5.3), .27, (1, .6, .5), t=t8 + .2); e = txt("KHOẢN VAY MỚI ĐƯỢC TẠO RA?", (0, -.5, 4.75), .27, (1, .6, .5), t=t8 + 1.2)
    A.install(FPS); cam([(0, (-.2, -9.5, 2.8), (-.2, 0, 2.8), 4.4), (t7, (0, -9, 3.0), (-.1, 0, 3.0), 4.2), (LEN, (.3, -8.0, 2.4), (.3, 0, 2.4), 3.9)])
elif SHOT == "d":    # ghi thêm con số = tạo tiền từ không có gì?
    K.panel(); m = A.Actor("minh", (-1.7, -.4), emos=("wonder", "think")); n = A.Actor("ngan", (1.7, -.4), emos=("smile", "joy"))
    t9, t10 = L("L109"), L("L110")
    tag("PHÊ DUYỆT KHOẢN VAY", (0, 2.2, 7.6), 3.8, t9 + .1, K.BLUE, .24); tag("GHI THÊM CON SỐ VÀO TÀI KHOẢN", (0, 2.2, 6.7), 4.2, t9 + 1.8, K.TEAL, .19); tag("TIỀN TỪ GẦN NHƯ KHÔNG CÓ GÌ?", (0, 2.2, 5.6), 4.2, t9 + 4.2, K.RED, .2, h=.7)
    for i in range(5): c = E.coin("cn", (-1.0 + i * .5, 2.0, 4.2), .17); E.pop(c, t9 + 4.6 + i * .2, FPS, .4)
    tag("CÂU TRẢ LỜI CÓ THỂ THAY ĐỔI", (0, 2.2, 7.6), 4.2, t10 + .2, K.GREEN, .21, until=None); tag("CÁCH NHÌN VỀ NGÂN HÀNG", (0, 2.2, 6.8), 4.2, t10 + 1.0, K.GREEN, .21)
    n.arm_do("r", t9 + .3, t9 + 3, "point_side"); m.arm_do("b", t9 + 4.5, t9 + 7, "shrug"); n.emo(t10, "joy"); m.emo(t10 + .5, "wonder"); m.head(t10, t10 + .9, "nod")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
elif SHOT == "e":    # ngân hàng không chỉ luân chuyển tiền có sẵn → tạo tiền gửi mới → nhưng không vô hạn
    K.panel(); n = A.Actor("ngan", (-1.8, -.3), emos=("smile", "joy", "worry")); m = A.Actor("minh", (1.8, -.3), emos=("wonder", "smile", "think"))
    t11, t12, t13 = L("L111"), L("L112"), L("L113")
    tag("NGÂN HÀNG THƯƠNG MẠI", (0, 2.2, 7.8), 3.8, t11 + .1, K.BLUE, .22); tag("KHÔNG CHỈ LUÂN CHUYỂN TIỀN CÓ SẴN", (0, 2.2, 6.9), 4.4, t11 + 1.6, K.TEAL, .17, h=.7)
    K.coins_flow((-1.6, 4.9), (1.6, 4.9), t11 + 2.0, 4, .5, 1.5)
    tag("CHO VAY  →  TIỀN GỬI MỚI", (0, 2.2, 5.5), 4.2, t12 + .2, K.GREEN, .24, h=.7); tag("TẠO RA TIỀN MỚI DƯỚI DẠNG TIỀN GỬI", (0, 2.2, 4.5), 4.4, t12 + 1.8, K.GREEN, .16, h=.7)
    st = K.stamp_txt("NHƯNG", (0, 2.1, 3.3), 1.0, K.RED, t13 + .2, rot=-.12); tag("KHÔNG THỂ TẠO RA BAO NHIÊU CŨNG ĐƯỢC", (0, 2.2, 2.4), 4.4, t13 + 1.4, K.RED, .17, h=.7)
    n.arm_do("r", t11 + .2, t11 + 3, "present"); n.emo(t12, "joy"); m.emo(t12, "wonder"); m.head(t12, t12 + .8, "nod"); m.arm_do("l", t13 + .3, t13 + 3, "shrug"); n.emo(t13, "worry")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
else:                # f: câu hỏi + tên tập
    E.street(); E.bank_front(0, 6.0); m = A.Actor("minh", (-1.3, .8), emos=("think", "wonder", "joy")); n = A.Actor("ngan", (0, .4), emos=("smile", "joy")); t_ = A.Actor("tam", (1.3, .8), emos=("wonder", "joy"))
    t14, t15 = L("L114"), L("L115")
    for a in (m, n, t_): a.emo(0, "wonder"); a.head(.4, 1.2, "tilt")
    qs = [("TIỀN MỚI ĐƯỢC TẠO RA Ở ĐÂU?", 6.2), ("ĐIỀU GÌ NGĂN NGÂN HÀNG TẠO TIỀN VÔ HẠN?", 5.4)]
    tag("CƠ CHẾ HOẠT ĐỘNG NHƯ THẾ NÀO?", (0, -.3, 7.0), 4.4, t14 + .2, K.TEAL, .19, until=t15)
    tag("TIỀN MỚI ĐƯỢC TẠO RA Ở ĐÂU?", (0, -.3, 6.1), 4.2, t14 + 2.4, K.BLUE, .2, until=t15); tag("ĐIỀU GÌ NGĂN TẠO TIỀN VÔ HẠN?", (0, -.3, 5.3), 4.4, t14 + 5.6, K.RED, .19, until=t15)
    h3 = txt("TẬP 02", (0, -.3, 7.2), .28, (.45, .45, .45), t=t15 + .3); h1 = txt("NGÂN HÀNG CÓ THỂ CHO VAY", (0, -.3, 6.5), .3, K.BLUE, t=t15 + .8); h2 = txt("NHIỀU TIỀN HƠN SỐ TIỀN ĐANG CÓ?", (0, -.3, 5.9), .26, K.RED, t=t15 + 1.4)
    for a in (m, n, t_): a.emo(t15, "joy")
    m.arm_do("r", t15 + .5, LEN - .2, "wave"); t_.arm_do("l", t15 + .8, LEN - .2, "wave"); n.arm_do("b", t15 + 1.0, LEN - .2, "present")
    for i in range(8): c = E.coin("cf", (-1.6 + i * .45, -.4, 6.0), .12); st = t15 + .6 + (i % 4) * .5; E.drift(c, st, st + 3.0, (-1.6 + i * .45, -.4, 8.0), (-1.6 + i * .45 + (i % 3 - 1) * .3, -.4, .2), FPS); E.show(c, st, st + 3.0, FPS, NF)
    A.install(FPS); cam([(0, (0, -10.5, 2.8), (0, 0, 3.4), 4.2), (LEN, (0, -9, 2.9), (0, 0, 3.6), 3.8)])

K.finish()
