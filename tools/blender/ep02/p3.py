"""TÀI CHÍNH EP02 — PHẦN 3: theo dõi một tỷ đồng được tạo ra như thế nào (L301–L317). TC_SHOT=a|b|c|d"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
from tc_core import *
import kit as K
SHOTS = {"a": ["L301", "L302", "L303", "L304", "L305", "L306"], "b": ["L307", "L308"], "c": ["L309", "L310", "L311", "L312"], "d": ["L313", "L314", "L315", "L316", "L317"]}
setup(SHOTS); from tc_core import *; tag = K.tag

if SHOT == "a":      # vay 1 tỷ mua nhà: tiền gửi mới xuất hiện, kèm khoản nợ; rồi trả cho người bán
    K.panel(); m = A.Actor("minh", (-1.9, -.5), emos=("smile", "wonder", "joy", "think")); t_ = A.Actor("tam", (1.9, -.5), emos=("smile", "joy"))
    t1, t2, t3, t4, t5, t6 = [L(k) for k in SHOTS["a"]]
    tag("VAY 1 TỶ ĐỒNG MUA NHÀ", (0, 2.2, 8.2), 3.8, t1 + .1, K.BLUE, .22, until=t3); xl, xr = K.tacct(t2 + .2, 0, 5.8, 4.4, 3.6, "TIỀN GỬI CỦA BẠN", "NỢ CỦA BẠN", K.GREEN, K.RED)
    K.row(xl, 5.7, "+ 1 TỶ ĐỒNG", t2 + 1.2, K.GREEN, 1.95, .2); K.row(xr, 5.7, "+ 1 TỶ ĐỒNG", t4 + .6, K.RED, 1.95, .2)
    tag("TRƯỚC KHOẢN VAY: KHÔNG CÓ SỐ TIỀN NÀY", (0, 2.2, 3.4), 4.4, t3 + .1, K.ORANGE, .15, h=.7, until=t4)
    tag("TIỀN GỬI MỚI XUẤT HIỆN", (0, 2.2, 3.4), 4.0, t5 + .1, K.GREEN, .2, h=.6, until=t6); tag("KHÔNG CẦN NGƯỜI TIẾT KIỆM KHÁC CHUYỂN SANG", (0, 2.2, 2.6), 4.4, t5 + 1.0, K.TEAL, .14, h=.7, until=t6)
    cash = E.money("cash", (0, 0, 0), 6, 1.1); E.drift(cash, t6 + .4, t6 + 3.0, (-1.3, 2.0, 4.0), (1.3, 2.0, 4.0), FPS); E.show(cash, t6 + .4, t6 + 3.1)
    tag("THANH TOÁN CHO NGƯỜI BÁN NHÀ", (0, 2.2, 3.4), 4.0, t6 + .2, K.BLUE, .2)
    m.arm_do("r", t2, t2 + 3, "present"); m.emo(t4, "think"); m.head(t4, t4 + 1, "tilt"); m.emo(t5, "wonder"); m.arm_do("l", t6, t6 + 3.5, "reach"); t_.arm_do("r", t6 + 2.5, LEN - .1, "wave"); t_.emo(t6 + 2.5, "joy")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
elif SHOT == "b":    # cùng ngân hàng: chỉ đổi chủ sở hữu số dư
    K.panel(); m = A.Actor("minh", (-1.9, -.5), emos=("smile", "joy", "think")); t_ = A.Actor("tam", (1.9, -.5), emos=("smile", "joy"))
    t7, t8 = L("L307"), L("L308")
    K.bank_icon(0, 6.5, t7 + .1, "CÙNG MỘT NGÂN HÀNG", 2.3, 1.5)
    tag("TÀI KHOẢN CỦA BẠN", (-1.5, 2.2, 4.3), 2.0, t7 + .8, K.GREEN, .15); tag("TÀI KHOẢN NGƯỜI BÁN", (1.5, 2.2, 4.3), 2.1, t7 + .8, K.GREEN, .14)
    a1 = txt("1 TỶ", (-1.5, 2.0, 3.6), .4, K.GREEN, t=t7 + 1.2, until=t7 + 4.0); a2 = txt("0", (-1.5, 2.0, 3.6), .4, K.RED, t=t7 + 4.0)
    b1 = txt("0", (1.5, 2.0, 3.6), .4, K.RED, t=t7 + 1.2, until=t7 + 4.0); b2 = txt("1 TỶ", (1.5, 2.0, 3.6), .4, K.GREEN, t=t7 + 4.0)
    K.coins_flow((-1.5, 2.9), (1.5, 2.9), t7 + 2.2, 5, .3, 1.2)
    tag("TỔNG TIỀN GỬI KHÔNG ĐỔI", (0, 2.2, 8.0), 4.0, t8 + .2, K.BLUE, .22); tag("CHỈ QUYỀN SỞ HỮU CHUYỂN TỪ NGƯỜI MUA SANG NGƯỜI BÁN", (0, 2.2, 7.1), 4.5, t8 + 1.4, K.TEAL, .14, h=.8)
    m.arm_do("r", t7 + 1.5, t7 + 4, "point_side"); t_.arm_do("l", t7 + 4, t7 + 6.5, "cheer"); t_.emo(t7 + 4.2, "joy"); m.emo(t8, "think")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
elif SHOT == "c":    # người bán dùng ngân hàng khác: thanh toán liên ngân hàng bằng tiền dự trữ
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "worry", "wonder")); m = A.Actor("minh", (1.9, -.5), emos=("think", "wonder"))
    t9, t10, t11, t12 = [L(k) for k in SHOTS["c"]]
    tag("NGƯỜI BÁN DÙNG NGÂN HÀNG KHÁC", (0, 2.2, 8.4), 4.2, t9 + .1, K.RED, .19, until=t10)
    K.bank_icon(-1.5, 6.3, t9 + .6, "NGÂN HÀNG CỦA BẠN", 1.7, 1.3); K.bank_icon(1.5, 6.3, t9 + 1.4, "NGÂN HÀNG NGƯỜI BÁN", 1.7, 1.3)
    tag("CÂU CHUYỆN PHỨC TẠP HƠN", (0, 2.2, 3.8), 3.6, t9 + 2.0, K.ORANGE, .2)
    tag("THANH TOÁN LIÊN NGÂN HÀNG", (0, 2.2, 8.4), 4.2, t10 + .2, K.BLUE, .2, until=t11); K.coins_flow((-1.0, 6.3), (1.0, 6.3), t10 + 1.0, 5, .5, 1.3)
    tag("BẰNG TIỀN DỰ TRỮ TẠI NGÂN HÀNG TRUNG ƯƠNG", (0, 2.2, 4.4), 4.5, t10 + 3.0, K.ORANGE, .15, h=.7)
    tag("PHẢI CÓ KHẢ NĂNG THANH TOÁN", (0, 2.2, 8.4), 4.0, t11 + .2, K.RED, .2); tag("KHI TIỀN CHUYỂN SANG NGÂN HÀNG KHÁC", (0, 2.2, 7.6), 4.4, t11 + 1.2, K.TEAL, .15, h=.7)
    st = K.stamp_txt("ĐIỂM RẤT QUAN TRỌNG", (0, 2.0, 3.2), .45, K.RED, t12 + .1, rot=-.1)
    n.arm_do("r", t9 + .5, t9 + 3, "present"); m.emo(t10, "wonder"); n.arm_do("l", t10 + 1, t10 + 4, "point_up"); n.emo(t11, "worry"); m.head(t11, t11 + 1, "tilt"); n.emo(t12, "joy"); n.head(t12, t12 + 1, "nod")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
else:                # d: tạo được tiền gửi, không tạo được tiền dự trữ → giới hạn thực tế
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "joy", "worry")); m = A.Actor("minh", (1.9, -.5), emos=("smile", "wonder", "think"))
    t13, t14, t15, t16, t17 = [L(k) for k in SHOTS["d"]]
    tag("TẠO RA TIỀN GỬI", (-1.2, 2.2, 7.8), 2.2, t13 + .2, K.GREEN, .18, h=.7); tag("BẰNG HOẠT ĐỘNG CHO VAY", (-1.2, 2.2, 7.1), 2.2, t13 + .8, K.GREEN, .14, h=.5)
    tag("KHÔNG TỰ TẠO", (1.2, 2.2, 7.8), 2.2, t13 + 3.0, K.RED, .18, h=.7); tag("TIỀN DỰ TRỮ TẠI NHTW", (1.2, 2.2, 7.1), 2.2, t13 + 3.6, K.RED, .14, h=.5)
    tag("HAI THỨ KHÁC NHAU", (0, 2.2, 5.9), 3.4, t14 + .2, K.BLUE, .22); tag("PHỤC VỤ VAI TRÒ KHÁC NHAU TRONG HỆ THỐNG", (0, 2.2, 5.1), 4.5, t14 + 1.4, K.TEAL, .15, h=.7)
    tag("NÓI MỘT CÁCH DỄ HIỂU", (0, 2.2, 4.3), 3.4, t15 + .1, K.ORANGE, .2)
    tag("TẠO TIỀN CHO KHÁCH DÙNG", (0, 2.2, 3.5), 4.0, t16 + .2, K.GREEN, .2, h=.6); tag("VẪN PHẢI CÓ KHẢ NĂNG THANH TOÁN KHI TIỀN ĐI NƠI KHÁC", (0, 2.2, 2.7), 4.5, t16 + 2.0, K.RED, .13, h=.7)
    st = K.stamp_txt("GIỚI HẠN THỰC TẾ", (0, 2.0, 2.0), .5, K.BLUE, t17 + .2, rot=-.1)
    n.arm_do("r", t13 + .2, t13 + 3, "present"); n.arm_do("l", t13 + 3, t13 + 6, "present"); m.emo(t14, "think"); n.emo(t15, "joy"); n.arm_do("b", t16, LEN - .1, "present"); m.arm_do("l", t16 + 1, LEN - .1, "think"); m.emo(t17, "wonder")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)

K.finish()
