"""TÀI CHÍNH EP02 — PHẦN 7: kết luận, ngân hàng không chỉ cho vay tiền mà còn tham gia tạo ra tiền (L701–L713). TC_SHOT=a|b|c"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
from tc_core import *
import kit as K
SHOTS = {"a": ["L701", "L702", "L703", "L704", "L705"], "b": ["L706", "L707", "L708"], "c": ["L709", "L710", "L711", "L712", "L713"]}
setup(SHOTS); from tc_core import *; tag = K.tag

if SHOT == "a":      # có — nhưng không phải quyền năng vô hạn
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "joy", "worry")); m = A.Actor("minh", (1.9, -.5), emos=("wonder", "smile", "think", "joy"))
    t1, t2, t3, t4, t5 = [L(k) for k in SHOTS["a"]]
    tag("NGÂN HÀNG CÓ THỂ CHO VAY", (0, 2.2, 8.4), 4.0, t1 + .2, K.BLUE, .19, until=t2); tag("NHIỀU TIỀN HƠN SỐ TIỀN ĐANG CÓ?", (0, 2.2, 7.5), 4.4, t1 + 1.4, K.BLUE, .19, until=t2)
    st = K.stamp_txt("CÓ", (0, 2.0, 5.6), 2.0, K.GREEN, t2 + .3, rot=-.1, until=t3)
    tag("KHÔNG CẦN CÓ SẴN TOÀN BỘ TIỀN GỬI TRƯỚC", (0, 2.2, 3.4), 4.4, t2 + 2.0, K.TEAL, .15, h=.7, until=t3)
    tag("CẤP TÍN DỤNG  →  ĐỒNG THỜI TẠO TIỀN GỬI TƯƠNG ỨNG", (0, 2.2, 8.2), 4.5, t3 + .2, K.GREEN, .14, h=.8, until=t4)
    tag("NHƯNG KHÔNG PHẢI QUYỀN NĂNG VÔ HẠN", (0, 2.2, 8.2), 4.4, t4 + .2, K.RED, .17, h=.7)
    for i, s in enumerate(("RỦI RO TÍN DỤNG", "YÊU CẦU VỐN", "ÁP LỰC THANH KHOẢN", "CHI PHÍ HOẠT ĐỘNG", "QUY ĐỊNH AN TOÀN", "CHÍNH SÁCH TIỀN TỆ")): tag(s, (0, 2.2, 7.4 - i * .72), 3.2, t5 + .3 + i * 1.3, K.RED if i % 2 == 0 else K.ORANGE, .15, h=.55)
    n.arm_do("r", t1, t1 + 3, "present"); m.emo(t1, "wonder"); n.emo(t2, "joy"); n.head(t2, t2 + 1, "nod"); m.emo(t2, "joy"); m.arm_do("b", t2 + .5, t2 + 3, "cheer"); n.emo(t4, "worry"); m.emo(t4, "think"); n.arm_do("b", t5, LEN - .1, "present")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
elif SHOT == "b":    # vay tạo tiền + nợ; trả nợ triệt tiêu; khuếch đại rủi ro
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "joy", "worry")); m = A.Actor("minh", (1.9, -.5), emos=("smile", "think", "wonder", "worry"))
    t6, t7, t8 = L("L706"), L("L707"), L("L708")
    tag("KHOẢN VAY", (0, 2.2, 8.4), 2.6, t6 + .2, K.BLUE, .24, until=t7)
    tag("TIỀN MỚI", (-1.2, 2.2, 7.4), 2.2, t6 + 1.0, K.GREEN, .21, h=.6, until=t7); tag("+", (0, 2.2, 7.4), .6, t6 + 1.5, K.BLUE, .4, h=.7, until=t7); tag("NGHĨA VỤ NỢ MỚI", (1.2, 2.2, 7.4), 2.2, t6 + 2.0, K.RED, .15, h=.6, until=t7)
    tag("NỢ GỐC ĐƯỢC HOÀN TRẢ", (0, 2.2, 8.4), 3.8, t7 + .2, K.BLUE, .19); tag("TIỀN GỬI TƯƠNG ỨNG BỊ TRIỆT TIÊU", (0, 2.2, 7.5), 4.4, t7 + 1.6, K.RED, .15, h=.7)
    for i in range(5): c = E.coin("gone", (-1.0 + i * .5, 2.0, 5.2), .17); K.vanish(c, t7 + 2.0 + i * .25, t7 + 3.2 + i * .25, 1.5)
    tag("THÚC ĐẨY NỀN KINH TẾ PHÁT TRIỂN", (-1.0, 2.2, 8.4), 2.6, t8 + .2, K.GREEN, .14, h=.8); tag("KHUẾCH ĐẠI RỦI RO TÀI CHÍNH", (1.0, 2.2, 8.4), 2.6, t8 + 2.2, K.RED, .14, h=.8)
    tag("NẾU TÍN DỤNG MỞ RỘNG QUÁ MỨC", (0, 2.2, 7.2), 4.0, t8 + 4.0, K.ORANGE, .18, h=.6); tag("HOẶC PHÂN BỔ SAI HƯỚNG", (0, 2.2, 6.4), 3.6, t8 + 5.2, K.ORANGE, .19, h=.6)
    n.arm_do("r", t6, t6 + 3, "present"); m.emo(t6 + 2, "think"); n.emo(t7, "smile"); m.emo(t7 + 2, "wonder"); n.emo(t8, "joy"); n.arm_do("l", t8, t8 + 3, "present"); n.emo(t8 + 4, "worry"); m.emo(t8 + 4, "worry"); m.head(t8 + 4, t8 + 5.5, "shake")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
else:                # c: điều đáng suy ngẫm nhất: tiền đi đâu, ai gánh rủi ro; phía sau mỗi khoản tín dụng
    E.street(); E.bank_front(0, 6.5); m = A.Actor("minh", (-1.2, .8), emos=("think", "smile", "joy", "wonder")); n = A.Actor("ngan", (0, .4), emos=("smile", "joy", "worry")); t_ = A.Actor("tam", (1.2, .8), emos=("smile", "joy", "worry"))
    t9, t10, t11, t12, t13 = [L(k) for k in SHOTS["c"]]
    tag("ĐIỀU ĐÁNG SUY NGẪM NHẤT", (0, 2.4, 8.5), 4.0, t9 + .2, K.BLUE, .2, until=t10); tag("KHÔNG PHẢI BAO NHIÊU TIỀN ĐƯỢC TẠO RA", (0, 2.4, 7.6), 4.4, t9 + 1.4, K.BLUE, .15, h=.7, until=t10)
    for i, s in enumerate(("TIỀN ĐANG ĐI ĐÂU?", "PHỤC VỤ HOẠT ĐỘNG GÌ?", "AI GÁNH RỦI RO NẾU KHÔNG TRẢ ĐƯỢC?")): tag(s, (0, 2.4, 8.5 - i * .9), 4.4, t10 + .3 + i * 2.6, K.RED if i == 2 else K.TEAL, .17, h=.7, until=t11)
    tag("PHÍA SAU MỖI KHOẢN TÍN DỤNG", (0, 2.4, 8.5), 4.0, t11 + .2, K.TEAL, .19, until=t12); tag("KHÔNG CHỈ LÀ MỘT CON SỐ TRÊN MÀN HÌNH", (0, 2.4, 7.6), 4.4, t11 + 1.4, K.TEAL, .15, h=.7, until=t12)
    for i, s in enumerate(("MỘT GIA ĐÌNH MUA CĂN NHÀ ĐẦU TIÊN", "MỘT DOANH NGHIỆP MỞ RỘNG SẢN XUẤT", "MỘT NGƯỜI TRẺ BẮT ĐẦU KINH DOANH")): tag(s, (0, 2.4, 8.5 - i * .9), 4.4, t12 + .3 + i * 2.2, K.GREEN, .15, h=.7, until=t13)
    for i, s in enumerate(("KHOẢN NỢ KÉO DÀI NHIỀU NĂM", "MỘT DỰ ÁN THẤT BẠI", "RỦI RO LAN RỘNG TỚI HỆ THỐNG")): tag(s, (0, 2.4, 6.1 - i * .8), 4.0, t12 + 7.0 + i * 1.8, K.RED, .15, h=.6, until=t13)
    tag("HIỂU CÁCH TIỀN ĐƯỢC TẠO RA", (0, 2.4, 8.5), 4.0, t13 + .2, K.BLUE, .19); tag("= HIỂU SÂU HƠN QUYẾT ĐỊNH ĐANG TÁC ĐỘNG", (0, 2.4, 7.6), 4.5, t13 + 1.4, K.BLUE, .14, h=.7); tag("ĐẾN CUỘC SỐNG MỖI NGÀY", (0, 2.4, 6.8), 3.8, t13 + 2.8, K.GREEN, .19)
    m.emo(t9, "think"); m.arm_do("r", t9, t9 + 3, "think"); n.emo(t10 + 5, "worry"); t_.emo(t10 + 5, "worry"); m.emo(t12, "smile"); [a.emo(t12 + 2, "joy") for a in (m, n, t_)]; t_.emo(t12 + 7, "worry"); n.emo(t12 + 7, "worry")
    n.arm_do("b", t13, LEN - .1, "present"); m.emo(t13, "joy"); t_.arm_do("l", t13 + 1, LEN - .1, "wave")
    A.install(FPS); cam([(0, (0, -12, 3.6), (0, 0, 4.3), 5.0), (LEN, (0, -11, 4.0), (0, 0, 4.6), 4.8)])

K.finish()
