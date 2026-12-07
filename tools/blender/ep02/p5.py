"""TÀI CHÍNH EP02 — PHẦN 5: điều gì ngăn ngân hàng tạo tiền vô hạn? năm giới hạn (L501–L534). TC_SHOT=a..f"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
from tc_core import *
import kit as K
SHOTS = {"a": ["L501", "L502", "L503", "L504"], "b": ["L505", "L506", "L507", "L508", "L509"], "c": ["L510", "L511", "L512", "L513", "L514", "L515"],
         "d": ["L516", "L517", "L518", "L519", "L520", "L521", "L522"], "e": ["L523", "L524", "L525", "L526", "L527"], "f": ["L528", "L529", "L530", "L531", "L532", "L533", "L534"]}
setup(SHOTS); from tc_core import *; tag = K.tag

def lim(n, s, t, col):   # tiêu đề giới hạn số n
    tag(f"GIỚI HẠN {n}", (0, 2.2, 8.4), 3.0, t, col, .2, h=.55); tag(s, (0, 2.2, 7.6), 4.4, t + .3, col, .2, h=.7)

if SHOT == "a":      # vì sao không cấp tín dụng cho tất cả?
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "wonder", "worry")); m = A.Actor("minh", (1.9, -.5), emos=("wonder", "think"))
    t1, t2, t3, t4 = [L(k) for k in SHOTS["a"]]
    tag("TẠI SAO KHÔNG CẤP TÍN DỤNG CHO TẤT CẢ?", (0, 2.2, 8.1), 4.4, t1 + .2, K.BLUE, .17, h=.7, until=t2)
    tag("HÀNG NGHÌN TỶ TIỀN GỬI MỚI", (0, 2.2, 7.1), 4.0, t2 + .2, K.GREEN, .19); tag("HÀNG TRĂM TỶ TIỀN LÃI?", (0, 2.2, 6.3), 3.6, t2 + 1.8, K.GREEN, .21)
    for i in range(8): c = E.coin("cn", (-1.5 + i * .43, 2.0, 5.2), .15); E.pop(c, t2 + 2.2 + i * .12, FPS, .35)
    tag("KHÔNG CHỈ TẠO TIỀN TRÊN SỔ SÁCH", (0, 2.2, 8.1), 4.2, t3 + .2, K.RED, .17, h=.7); tag("PHẢI TỒN TẠI · THANH TOÁN ĐƯỢC · CHỊU TRÁCH NHIỆM", (0, 2.2, 7.2), 4.5, t3 + 1.8, K.TEAL, .13, h=.7)
    tag("CÓ ÍT NHẤT", (0, 2.2, 5.8), 2.6, t4 + .2, K.TEAL, .22); st = txt("5", (0, 2.1, 4.2), 2.4, K.RED, t=t4 + .6); tag("GIỚI HẠN QUAN TRỌNG", (0, 2.2, 3.4), 3.6, t4 + 1.0, K.RED, .22)
    n.arm_do("r", t1, t1 + 3, "present"); m.emo(t2, "wonder"); n.emo(t3, "worry"); n.head(t3, t3 + 1, "shake"); m.emo(t4, "think"); n.arm_do("b", t4, LEN - .1, "point_up")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
elif SHOT == "b":    # 1. khả năng trả nợ
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "worry", "wonder")); t_ = A.Actor("tam", (1.9, -.5), emos=("joy", "smile", "worry", "sad"))
    t5, t6, t7, t8, t9 = [L(k) for k in SHOTS["b"]]
    lim(1, "KHẢ NĂNG TRẢ NỢ CỦA NGƯỜI VAY", t5 + .1, K.BLUE)
    tag("NGƯỜI VAY CÓ HOÀN TRẢ ĐƯỢC KHÔNG?", (0, 2.2, 5.9), 4.2, t6 + .2, K.TEAL, .17, h=.7, until=t7)
    tag("PHƯƠNG ÁN KINH DOANH TỐT", (-1.2, 2.2, 7.0), 2.2, t7 + .2, K.GREEN, .13, h=.6); tag("DÒNG TIỀN ỔN ĐỊNH", (-1.2, 2.2, 6.3), 2.2, t7 + 1.4, K.GREEN, .14, h=.5); tag("HẤP DẪN HƠN", (-1.2, 2.2, 5.6), 2.2, t7 + 2.6, K.GREEN, .18, h=.5)
    tag("ĐANG THUA LỖ", (1.2, 2.2, 7.0), 2.2, t7 + 3.6, K.RED, .15, h=.6); tag("KHÔNG CÓ NGUỒN THU", (1.2, 2.2, 6.3), 2.2, t7 + 4.8, K.RED, .14, h=.5); tag("VAY ĐỂ ĐẢO NỢ", (1.2, 2.2, 5.6), 2.2, t7 + 6.0, K.RED, .15, h=.5)
    tag("NỢ XẤU", (0, 2.2, 3.4), 2.6, t8 + .3, K.RED, .3, h=.8); tag("CHO VAY BỪA → KHOẢN VAY MỚI THÀNH NỢ XẤU", (0, 2.2, 2.6), 4.5, t8 + 1.2, K.RED, .13, h=.6)
    st = K.stamp_txt("TỔN THẤT", (0, 2.0, 4.55), .8, (.85, .15, .15), t9 + .3, rot=-.18); tag("DÙNG VỐN CỦA MÌNH ĐỂ BÙ", (0, 2.2, 2.6), 3.6, t9 + 1.2, K.ORANGE, .17, h=.6)
    n.arm_do("r", t5, t5 + 3, "present"); n.emo(t6, "worry"); t_.emo(t7, "joy"); t_.arm_do("l", t7, t7 + 3, "cheer"); t_.emo(t7 + 3.6, "sad"); n.emo(t8, "worry"); n.head(t8, t8 + 1.2, "shake"); t_.emo(t8, "sad"); n.arm_do("b", t9, t9 + 3, "cross")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
elif SHOT == "c":    # 2. vốn tự có = lớp đệm
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "wonder", "worry", "joy")); m = A.Actor("minh", (1.9, -.5), emos=("think", "wonder"))
    t10, t11, t12, t13, t14, t15 = [L(k) for k in SHOTS["c"]]
    lim(2, "VỐN TỰ CÓ CỦA NGÂN HÀNG", t10 + .1, K.BLUE); tag("RẤT QUAN TRỌNG NHƯNG HAY BỊ HIỂU NHẦM", (0, 2.2, 6.4), 4.4, t11 + .2, K.ORANGE, .15, h=.7, until=t12)
    tag("TIỀN GỬI CỦA KHÁCH", (-1.2, 2.2, 6.3), 2.2, t12 + .2, K.TEAL, .15, h=.6); tag("≠", (0, 2.2, 6.3), .7, t12 + .8, K.RED, .5, h=.8); tag("VỐN TỰ CÓ", (1.2, 2.2, 6.3), 2.2, t12 + 1.2, K.GREEN, .17, h=.6)
    # lớp đệm: toà ngân hàng + tấm đệm hấp thụ cú sốc
    K.bank_icon(0, 4.6, t13 + .1, "NGÂN HÀNG", 2.0, 1.5); cu = E.blk("cush", (2.4, .5, .35), (0, 2.0, 3.65), (.45, .72, .45), ol=.025); E.pop(cu, t13 + .6, FPS, .45)
    tag("VỐN TỰ CÓ = LỚP ĐỆM TÀI CHÍNH", (0, 2.2, 7.3), 4.2, t13 + .5, K.GREEN, .17, h=.7, until=t14)
    for i in range(3): c = E.coin("ls", (-.6 + i * .6, 2.0, 7.6), .16); E.drift(c, t13 + 2.0 + i * .5, t13 + 3.0 + i * .5, (-.6 + i * .6, 2.0, 7.6), (-.6 + i * .6, 2.0, 3.9), FPS); E.show(c, t13 + 2.0 + i * .5, t13 + 3.0 + i * .5 + .05, FPS, NF)
    tag("HẤP THỤ TỔN THẤT KHI TÀI SẢN GIẢM GIÁ", (0, 2.2, 2.7), 4.4, t13 + 3.2, K.GREEN, .14, h=.6)
    tag("CHO VAY QUÁ NHIỀU VÀO LĨNH VỰC RỦI RO CAO", (0, 2.2, 7.4), 4.5, t14 + .2, K.RED, .14, h=.7, until=t15); tag("→ KHẢ NĂNG TỔN THẤT TĂNG", (0, 2.2, 6.5), 3.8, t14 + 2.0, K.RED, .17, h=.6, until=t15)
    tag("TỶ LỆ AN TOÀN VỐN", (0, 2.2, 8.0), 3.4, t15 + .2, K.BLUE, .22); tag("PHÙ HỢP QUY MÔ VÀ MỨC RỦI RO", (0, 2.2, 7.25), 4.0, t15 + 1.2, K.TEAL, .16, h=.6); tag("KHÔNG MỞ RỘNG TÍN DỤNG KHÔNG GIỚI HẠN", (0, 2.2, 6.5), 4.5, t15 + 3.0, K.RED, .14, h=.7)
    n.arm_do("r", t10, t10 + 3, "present"); n.emo(t11, "smile"); m.emo(t11, "wonder"); n.arm_do("l", t13, t13 + 3, "point_up"); n.emo(t14, "worry"); m.emo(t14, "wonder"); n.emo(t15, "joy"); n.head(t15, t15 + 1, "nod")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
elif SHOT == "d":    # 3. thanh khoản
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "worry", "wonder")); m = A.Actor("minh", (1.9, -.5), emos=("think", "wonder", "worry"))
    t16, t17, t18, t19, t20, t21, t22 = [L(k) for k in SHOTS["d"]]
    lim(3, "THANH KHOẢN VÀ KHẢ NĂNG THANH TOÁN", t16 + .1, K.BLUE)
    K.bank_icon(-1.5, 5.4, t17 + .2, "NGÂN HÀNG TẠO TÍN DỤNG", 1.8, 1.3); tag("TẠO RẤT NHIỀU TIỀN GỬI MỚI", (0, 2.2, 3.4), 4.0, t17 + .4, K.GREEN, .17, h=.6)
    K.bank_icon(1.5, 5.4, t18 + .3, "NGÂN HÀNG KHÁC", 1.8, 1.3); K.coins_flow((-.6, 5.4), (.6, 5.4), t18 + .6, 7, .4, 1.1)
    tag("MUA HÀNG · TRẢ LƯƠNG · THANH TOÁN", (0, 2.2, 3.4), 4.4, t18 + .8, K.TEAL, .15, h=.6, until=t19)
    tag("PHẢI THANH TOÁN CHO NGÂN HÀNG NHẬN TIỀN", (0, 2.2, 3.4), 4.4, t19 + .2, K.ORANGE, .15, h=.7, until=t20)
    tag("TIỀN CHUYỂN ĐI QUÁ LỚN", (0, 2.2, 3.4), 3.6, t20 + .2, K.RED, .2, h=.6); st = K.stamp_txt("ÁP LỰC THANH KHOẢN", (0, 2.0, 2.5), .45, K.RED, t20 + 2.0, rot=-.1)
    for i, s in enumerate(("HUY ĐỘNG THÊM TIỀN GỬI", "VAY LIÊN NGÂN HÀNG", "BÁN TÀI SẢN DỄ BÁN", "TÌM NGUỒN TÀI TRỢ")): tag(s, (0, 2.2, 8.5 - i * .6), 3.6, t21 + .3 + i * 1.5, K.TEAL, .15, h=.55, until=t22)
    tag("KHÔNG PHẢI LÚC NÀO CŨNG SẴN CÓ", (0, 2.2, 8.2), 4.0, t22 + .2, K.RED, .18, h=.6); tag("VỚI CHI PHÍ THẤP", (0, 2.2, 7.4), 3.2, t22 + 1.4, K.RED, .22)
    n.arm_do("r", t16, t16 + 3, "present"); n.emo(t17, "joy"); m.emo(t18, "wonder"); n.emo(t19, "wonder"); n.emo(t20, "worry"); m.emo(t20, "worry"); m.head(t20, t20 + 1.2, "shake"); n.arm_do("b", t21, t21 + 3, "present"); n.emo(t22, "worry")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
elif SHOT == "e":    # 4. chi phí vốn và khả năng sinh lời
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "worry", "wonder", "joy")); m = A.Actor("minh", (1.9, -.5), emos=("think", "wonder"))
    t23, t24, t25, t26, t27 = [L(k) for k in SHOTS["e"]]
    lim(4, "CHI PHÍ VỐN VÀ KHẢ NĂNG SINH LỜI", t23 + .1, K.BLUE)
    tag("TẠO TIỀN GỬI ≠ CHO VAY MIỄN PHÍ", (0, 2.2, 6.0), 4.2, t24 + .2, K.ORANGE, .19, h=.7, until=t25)
    for i, s in enumerate(("CHI PHÍ HUY ĐỘNG VỐN", "CHI PHÍ THANH TOÁN", "CHI PHÍ VẬN HÀNH", "RỦI RO LÃI SUẤT")): tag(s, (0, 2.2, 6.2 - i * .75), 3.6, t25 + .3 + i * 1.3, K.RED, .15, h=.55, until=t26)
    bc = E.blk("bcost", (.9, .5, 1.0), (-1.2, 2.0, .5), (.85, .35, .35), ol=.025); bl = E.blk("blend", (.9, .5, 1.0), (1.2, 2.0, .5), (.35, .72, .40), ol=.025)
    bar_ = (bc, 3.0, t26 + .6, t26 + 2.2, 0), (bl, 1.8, t26 + 2.4, t26 + 3.6, 0)
    for o, h, a, b, _ in bar_:
        o.location.x += 0; o.scale = (.9, .5, .001); o.location.z = 0; o.keyframe_insert("scale", frame=fr(a)); o.keyframe_insert("location", frame=fr(a)); o.scale = (.9, .5, h); o.location.z = h / 2; o.keyframe_insert("scale", frame=fr(b)); o.keyframe_insert("location", frame=fr(b))
    tag("CHI PHÍ + RỦI RO", (-1.2, 2.2, 4.5), 2.2, t26 + .6, K.RED, .14, h=.5); tag("LÃI SUẤT CHO VAY", (1.2, 2.2, 3.7), 2.2, t26 + 2.4, K.GREEN, .14, h=.5)
    tag("KHÔNG ĐỦ BÙ ĐẮP → KHÔNG CÓ ĐỘNG LỰC MỞ RỘNG TÍN DỤNG", (0, 2.2, 8.4), 4.5, t26 + 3.0, K.RED, .13, h=.8)
    tag("SỐ LƯỢNG KHOẢN VAY", (-1.2, 2.2, 7.6), 2.2, t27 + .3, K.TEAL, .15, h=.6); tag("<", (0, 2.2, 7.6), .6, t27 + 1.0, K.RED, .5, h=.8); tag("CHẤT LƯỢNG", (1.2, 2.2, 7.6), 2.2, t27 + 1.3, K.GREEN, .18, h=.6)
    tag("MỘT KHOẢN VAY MỚI = TIỀN GỬI MỚI + CÓ THỂ NỢ XẤU MỚI", (0, 2.2, 6.5), 4.5, t27 + 2.5, K.ORANGE, .13, h=.8)
    n.arm_do("r", t23, t23 + 3, "present"); n.emo(t24, "worry"); n.arm_do("l", t25, t25 + 4, "count"); m.emo(t25, "wonder"); n.emo(t26, "worry"); n.head(t26, t26 + 1, "shake"); n.emo(t27, "joy"); n.arm_do("b", t27, LEN - .1, "present")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
else:                # f: 5. chính sách tiền tệ và quy định; tổng kết: không phải két sắt
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "worry", "wonder", "joy")); m = A.Actor("minh", (1.9, -.5), emos=("think", "wonder", "smile"))
    t28, t29, t30, t31, t32, t33, t34 = [L(k) for k in SHOTS["f"]]
    lim(5, "CHÍNH SÁCH TIỀN TỆ VÀ QUY ĐỊNH QUẢN LÝ", t28 + .1, K.BLUE)
    K.bank_icon(0, 5.0, t29 + .2, "NGÂN HÀNG TRUNG ƯƠNG", 2.2, 1.5)
    for i, s in enumerate(("LÃI SUẤT ĐIỀU HÀNH", "CÔNG CỤ CHÍNH SÁCH TIỀN TỆ", "QUẢN LÝ THANH KHOẢN")): tag(s, (0, 2.2, 3.4 - i * .6 + .5), 3.8, t29 + 1.2 + i * 1.5, K.TEAL, .14, h=.5, until=t30)
    tag("THẮT CHẶT", (-1.2, 2.2, 7.5), 2.2, t30 + .2, K.RED, .2, h=.6); tag("CHI PHÍ VỐN TĂNG · ÍT NGƯỜI VAY · NGÂN HÀNG THẬN TRỌNG", (0, 2.2, 6.6), 4.5, t30 + 1.0, K.RED, .12, h=.8, until=t31)
    tag("THUẬN LỢI", (1.2, 2.2, 7.5), 2.2, t31 + .2, K.GREEN, .2, h=.6); tag("VAY VÀ CHO VAY ĐƯỢC THÚC ĐẨY", (0, 2.2, 6.6), 4.2, t31 + 1.0, K.GREEN, .15, h=.7)
    tag("TẠI VIỆT NAM", (0, 2.2, 8.3), 3.0, t32 + .2, K.BLUE, .21, until=t33); tag("NGÂN HÀNG NHÀ NƯỚC QUY ĐỊNH:", (0, 2.2, 7.5), 4.0, t32 + .8, K.TEAL, .16, h=.6, until=t33)
    for i, s in enumerate(("TỶ LỆ AN TOÀN VỐN", "KHẢ NĂNG THANH TOÁN", "GIỚI HẠN CẤP TÍN DỤNG", "QUẢN LÝ RỦI RO")): tag(s, (0, 2.2, 6.7 - i * .75), 3.4, t32 + 1.4 + i * 1.5, K.BLUE, .15, h=.55, until=t33)
    sf = E.blk("safe", (1.3, .5, 1.5), (-1.0, 2.0, 5.0), (.46, .52, .62), ol=.025); E.pop(sf, t33 + .2, FPS, .45); xs = txt("×", (-1.0, 1.7, 5.0), 2.2, (.85, .15, .15), t=t33 + 1.0)
    tag("KHÔNG BỊ GIỚI HẠN BỞI MỘT CHIẾC KÉT SẮT", (0, 2.2, 7.4), 4.4, t33 + .3, K.RED, .15, h=.7)
    tag("MÀ BỞI KHẢ NĂNG QUẢN LÝ", (0, 2.2, 7.4), 3.8, t34 + .2, K.GREEN, .18, h=.6); tag("TOÀN BỘ BẢNG CÂN ĐỐI KẾ TOÁN", (0, 2.2, 6.6), 4.0, t34 + 1.0, K.GREEN, .17, h=.6)
    for i, s in enumerate(("THANH TOÁN", "VỐN", "CHÍNH SÁCH TIỀN TỆ")): tag(s, (0, 2.2, 5.6 - i * .65), 3.0, t34 + 2.4 + i * 1.2, K.TEAL, .14, h=.5)
    n.arm_do("r", t28, t28 + 3, "present"); n.arm_do("l", t29 + 1, t29 + 5, "point_up"); n.emo(t30, "worry"); n.emo(t31, "joy"); m.emo(t32, "wonder"); n.emo(t33, "smile"); m.arm_do("b", t33, t33 + 3, "shrug"); n.emo(t34, "joy"); n.arm_do("b", t34 + 1, LEN - .1, "present"); m.emo(t34, "smile")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)

K.finish()
