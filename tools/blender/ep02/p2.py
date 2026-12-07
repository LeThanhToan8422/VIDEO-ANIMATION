"""TÀI CHÍNH EP02 — PHẦN 2: ngân hàng không đơn giản lấy tiền gửi rồi đem cho vay (L201–L220). TC_SHOT=a|b|c|d"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
from tc_core import *
import kit as K, tc_props as P
SHOTS = {"a": ["L201", "L202", "L203", "L204", "L205", "L206"], "b": ["L207", "L208", "L209", "L210"], "c": ["L211", "L212", "L213", "L214", "L215", "L216"], "d": ["L217", "L218", "L219", "L220"]}
setup(SHOTS); from tc_core import *; tag = K.tag

if SHOT == "a":      # cách hình dung quen thuộc: gửi → giữ một phần → cho vay → gửi lại
    K.panel(); m = A.Actor("minh", (-1.9, -.5), emos=("smile", "think")); t_ = A.Actor("tam", (1.9, -.5), emos=("smile", "joy"))
    ts = [L(k) for k in SHOTS["a"]]
    K.bank_icon(0, 5.6, ts[0] + .2); tag("CÁCH HÌNH DUNG QUEN THUỘC", (0, 2.2, 8.1), 4.2, ts[0] + .1, K.TEAL, .2, until=ts[2])
    K.coins_flow((-1.8, 4.2), (-.5, 5.4), ts[1] + .2, 4, .4, 1.2); tag("GỬI 100 TRIỆU", (-1.7, 2.2, 3.6), 2.0, ts[1] + .2, K.GREEN, .2)
    tag("GIỮ LẠI MỘT PHẦN", (0, 2.2, 7.2), 3.0, ts[2] + .3, K.ORANGE, .2, until=ts[3]); K.coins_flow((.5, 5.4), (1.8, 4.2), ts[2] + 1.5, 4, .4, 1.2)
    tag("CHO NGƯỜI KHÁC VAY", (1.7, 2.2, 3.6), 2.2, ts[2] + 1.8, K.BLUE, .19)
    tag("MUA NHÀ · KINH DOANH · TIÊU DÙNG", (0, 2.2, 7.2), 4.4, ts[3] + .3, K.TEAL, .16, until=ts[4]); K.coins_flow((1.8, 4.0), (.5, 5.2), ts[3] + 2.0, 3, .4, 1.2)
    tag("MÔ HÌNH DỰ TRỮ MỘT PHẦN", (0, 2.2, 7.6), 3.8, ts[4] + .2, K.BLUE, .22); tag("GIẢI THÍCH PHỔ BIẾN", (0, 2.2, 8.55), 3.0, ts[4] + 1.4, K.TEAL, .2)
    tag("BỎ QUA MỘT ĐIỂM RẤT QUAN TRỌNG", (0, 2.2, 7.6), 4.4, ts[5] + .3, K.RED, .17, h=.8)
    m.arm_do("r", ts[1], ts[1] + 3, "present"); t_.arm_do("l", ts[3], ts[3] + 3, "present"); m.emo(ts[5], "think"); m.head(ts[5], ts[5] + 1, "tilt"); t_.emo(ts[5], "wonder")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
elif SHOT == "b":    # tiền gửi là nợ của ngân hàng; vay 1 tỷ thì sao?
    K.panel(); m = A.Actor("minh", (-1.9, -.5), emos=("smile", "wonder", "think")); n = A.Actor("ngan", (1.9, -.5), emos=("smile", "joy"))
    t7, t8, t9, t10 = [L(k) for k in SHOTS["b"]]
    tag("NHỚ LẠI TẬP TRƯỚC", (0, 2.2, 8.0), 3.0, t7 + .2, K.TEAL, .2, until=t8)
    tag("TIỀN GỬI = KHOẢN NỢ CỦA NGÂN HÀNG", (0, 2.2, 7.5), 4.4, t8 + .3, K.RED, .2, h=.7, until=t9); stamp_ = K.stamp_txt("NỢ", (0, 2.1, 5.9), 1.4, (.85, .15, .15), t8 + 1.4, until=t9)
    cash = E.money("cash", (-1.3, 2.0, 4.1), 5, 1.1); E.pop(cash, t8 + 2.0, FPS, .45); E.show(cash, t8 + 2.0, t9)
    tag("TÀI SẢN CỦA BẠN", (-1.3, 2.2, 3.2), 2.0, t8 + 3.0, K.GREEN, .17, until=t9); tag("NGHĨA VỤ CỦA NGÂN HÀNG", (1.3, 2.2, 3.2), 2.2, t8 + 5.0, K.RED, .15, until=t9)
    tag("VAY 1 TỶ ĐỒNG: CHUYỆN GÌ XẢY RA?", (0, 2.2, 7.6), 4.4, t9 + .2, K.BLUE, .2, h=.7)
    tag("KHÔNG NHẤT THIẾT LẤY", (0, 2.2, 6.4), 3.6, t10 + .2, K.ORANGE, .22); tag("TIỀN GỬI CỦA NGƯỜI KHÁC", (0, 2.2, 5.6), 3.8, t10 + 1.0, K.ORANGE, .22); tag("CHUYỂN NGUYÊN SANG BẠN", (0, 2.2, 4.8), 3.6, t10 + 2.2, K.ORANGE, .2)
    m.arm_do("r", t8, t8 + 2.5, "present"); n.arm_do("l", t8 + 3, t8 + 6, "present"); n.emo(t9, "wonder"); m.emo(t10, "think"); n.arm_do("r", t10, LEN - .2, "shrug"); m.head(t10, t10 + 1, "tilt")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
elif SHOT == "c":    # ghi nhận đồng thời hai khoản: cho vay (tài sản) + tiền gửi (nghĩa vụ)
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "joy", "wonder")); m = A.Actor("minh", (1.9, -.5), emos=("smile", "joy", "wonder"))
    t11, t12, t13, t14, t15, t16 = [L(k) for k in SHOTS["c"]]
    tag("BẢNG CÂN ĐỐI CỦA NGÂN HÀNG", (0, 2.2, 8.2), 4.2, t11 + .1, K.BLUE, .2); xl, xr = K.tacct(t11 + .2, 0, 5.7, 4.4, 4.0, "TÀI SẢN", "NGHĨA VỤ")
    tag("GHI NHẬN ĐỒNG THỜI HAI KHOẢN", (0, 2.2, 3.1), 4.2, t11 + .8, K.TEAL, .19, until=t12)
    K.row(xl, 5.6, "CHO VAY + 1 TỶ", t12 + .6, K.GREEN, 1.95, .17); K.row(xl, 5.0, "người vay có nghĩa vụ trả", t12 + 2.2, (.4, .55, .4), 1.95, .12, h=.4)
    K.row(xr, 5.6, "TIỀN GỬI + 1 TỶ", t13 + .6, K.RED, 1.95, .17); K.row(xr, 5.0, "số dư ghi có cho bạn", t13 + 2.2, (.65, .4, .4), 1.95, .12, h=.4)
    K.coins_flow((xl, 4.3), (xr, 4.3), t14 + .4, 4, .3, 1.0); tag("TÀI SẢN  +1 TỶ", (xl, 2.1, 3.5), 1.95, t14 + .3, K.GREEN, .17); tag("NGHĨA VỤ  +1 TỶ", (xr, 2.1, 3.5), 1.95, t14 + 1.3, K.RED, .17)
    stamp = K.stamp_txt("CÂN BẰNG", (0, 2.0, 2.7), .6, K.BLUE, t14 + 2.2, rot=-.08)
    tag("KHÔNG CẦN AI GỬI ĐÚNG 1 TỶ TRƯỚC", (0, 2.2, 8.2), 4.4, t15 + .2, K.ORANGE, .17, h=.7, until=t16)
    tag("TIỀN GỬI MỚI XUẤT HIỆN", (0, 2.2, 8.0), 3.8, t16 + .2, K.GREEN, .24); tag("TRONG NỀN KINH TẾ", (0, 2.2, 7.2), 3.4, t16 + 1.2, K.GREEN, .22)
    n.arm_do("r", t12, t12 + 3, "present"); m.arm_do("l", t13, t13 + 3, "present"); n.emo(t14, "joy"); m.emo(t14, "wonder"); n.head(t14, t14 + .8, "nod"); m.emo(t16, "joy"); m.arm_do("b", t16 + .3, LEN - .1, "cheer")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
else:                # d: nghiên cứu của Ngân hàng Anh; hai loại tiền khác nhau
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "joy")); m = A.Actor("minh", (1.9, -.5), emos=("smile", "wonder", "think"))
    t17, t18, t19, t20 = [L(k) for k in SHOTS["d"]]
    tag("KHÔNG PHẢI GIẢ THUYẾT", (0, 2.2, 8.2), 3.6, t17 + .1, K.RED, .21, until=t18)
    bk = E.blk("book", (2.4, .1, 1.5), (0, 2.1, 6.2), (.95, .90, .75), ol=.025); E.pop(bk, t17 + .8, FPS, .45); E.show(bk, 0, t19 - .1, FPS)   # sách biến mất trước khi các bảng t19/t20 hiện (trước đây che chữ)
    tag("NGÂN HÀNG TRUNG ƯƠNG ANH · 2014", (0, 2.0, 6.7), 2.3, t17 + 1.0, K.BLUE, .12, h=.4); tag("MONEY CREATION IN THE MODERN ECONOMY", (0, 2.0, 6.15), 2.3, t17 + 2.4, K.TEAL, .11, h=.5)
    tag("PHẦN LỚN TIỀN ĐƯỢC TẠO RA", (0, 2.2, 4.8), 4.2, t18 + .2, K.GREEN, .21); tag("QUA HOẠT ĐỘNG CHO VAY CỦA NGÂN HÀNG THƯƠNG MẠI", (0, 2.2, 4.0), 4.5, t18 + 1.8, K.GREEN, .15, h=.7)
    tag("TẠO TIỀN GỬI NGÂN HÀNG", (-1.2, 2.2, 6.9), 2.2, t19 + .3, K.GREEN, .15, h=.8, until=t20); tag("KHÔNG IN THÊM TIỀN GIẤY", (1.2, 2.2, 6.9), 2.2, t19 + 2.2, K.RED, .15, h=.8, until=t20)
    tag("KHÔNG TỰ TẠO TIỀN DỰ TRỮ CỦA NHTW", (0, 2.2, 5.6), 4.3, t19 + 4.0, K.RED, .15, h=.7, until=t20)
    tag("TIỀN GỬI NGÂN HÀNG", (-1.2, 2.2, 6.6), 2.2, t20 + .3, K.GREEN, .17); tag("≠", (0, 2.2, 6.6), .7, t20 + .9, K.BLUE, .4, h=.8); tag("TIỀN DỰ TRỮ NHTW", (1.2, 2.2, 6.6), 2.2, t20 + 1.3, K.ORANGE, .17)
    tag("HAI LOẠI TIỀN KHÁC NHAU", (0, 2.2, 5.4), 3.8, t20 + 2.0, K.BLUE, .22)
    n.arm_do("r", t17 + .5, t17 + 4, "present"); m.emo(t18, "wonder"); n.head(t18, t18 + .8, "nod"); m.arm_do("l", t19 + 1, t19 + 4, "think"); m.emo(t20, "think"); n.emo(t20, "joy")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)

K.finish()
