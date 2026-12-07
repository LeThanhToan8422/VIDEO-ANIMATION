"""TÀI CHÍNH EP02 — PHẦN 4: tiền mới được tạo ra nhưng giàu có có tăng lên không? (L401–L415). TC_SHOT=a|b|c|d"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
from tc_core import *
import kit as K, tc_props as P
SHOTS = {"a": ["L401", "L402", "L403"], "b": ["L404", "L405", "L406", "L407", "L408"], "c": ["L409", "L410", "L411"], "d": ["L412", "L413", "L414", "L415"]}
setup(SHOTS); from tc_core import *; tag = K.tag

if SHOT == "a":      # nền kinh tế giàu thêm 1 tỷ?
    K.panel(); m = A.Actor("minh", (-1.9, -.5), emos=("wonder", "think", "smile")); n = A.Actor("ngan", (1.9, -.5), emos=("smile", "joy", "worry"))
    t1, t2, t3 = L("L401"), L("L402"), L("L403")
    tag("MỘT CÂU HỎI KHÁC", (0, 2.2, 8.0), 3.4, t1 + .2, K.TEAL, .22, until=t2)
    tag("NGÂN HÀNG TẠO RA 1 TỶ TIỀN GỬI MỚI", (0, 2.2, 7.4), 4.4, t2 + .2, K.BLUE, .17, h=.7); tag("NỀN KINH TẾ VỪA GIÀU THÊM 1 TỶ?", (0, 2.2, 6.4), 4.4, t2 + 2.6, K.ORANGE, .19, h=.7)
    for i in range(6): c = E.coin("cn", (-1.2 + i * .48, 2.0, 5.0), .17); E.pop(c, t2 + 3.0 + i * .15, FPS, .4)
    q = txt("?", (0, 2.0, 3.8), 1.4, (1, .8, .2), t=t3 + .2); tag("KHÔNG ĐƠN GIẢN NHƯ VẬY", (0, 2.2, 7.4), 3.8, t3 + .3, K.RED, .22)
    m.emo(t1, "wonder"); m.head(t1, t1 + 1, "tilt"); n.arm_do("r", t2, t2 + 3, "present"); m.arm_do("b", t2 + 3, t2 + 6, "shrug"); n.emo(t3, "worry"); n.head(t3, t3 + 1.2, "shake")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
elif SHOT == "b":    # nhìn lại người vay: có tiền nhưng cũng có nợ → tài sản ròng không đổi
    K.panel(); m = A.Actor("minh", (-1.9, -.5), emos=("smile", "think", "wonder", "worry")); n = A.Actor("ngan", (1.9, -.5), emos=("smile", "joy"))
    t4, t5, t6, t7, t8 = [L(k) for k in SHOTS["b"]]
    tag("HÃY NHÌN LẠI NGƯỜI VAY", (0, 2.2, 8.2), 3.8, t4 + .2, K.TEAL, .22, until=t5)
    pans = P.balance(0, 1.9, 5.9, 1.4, angles=[(0, .0), (t5 + 1.0, .0), (t6 + 1.0, .0), (t7 + 2.0, .0), (LEN, .0)])
    cash = E.money("cash", (0, 0, 0), 4, 1.0); cash.parent = pans["L"]; E.pop(cash, t5 + .6, FPS, .45); debt = E.blk("debt", (.8, .06, .9), (0, 0, 0), (.95, .75, .72), ol=.02); debt.parent = pans["R"]; E.pop(debt, t5 + 2.6, FPS, .45)
    tag("+ 1 TỶ TRONG TÀI KHOẢN", (-1.3, 2.2, 8.2), 2.4, t5 + .3, K.GREEN, .15, h=.6); tag("+ 1 TỶ NỢ", (1.3, 2.2, 8.2), 2.2, t5 + 2.4, K.RED, .17, h=.6)
    tag("TÀI SẢN TÀI CHÍNH TĂNG, NỢ CŨNG TĂNG", (0, 2.2, 3.6), 4.4, t6 + .2, K.TEAL, .16, h=.7, until=t7)
    tag("KHÔNG TỰ CÓ THÊM 1 TỶ TÀI SẢN RÒNG", (0, 2.2, 3.6), 4.4, t7 + .2, K.RED, .17, h=.7, until=t8)
    hs = E.blk("hs", (1.1, .5, .8), (-1.4, 2.0, 3.9), (.95, .88, .6), ol=.02); hr = E.blk("hr", (1.3, .6, .22), (-1.4, 2.0, 4.4), (.78, .3, .26), ol=.02); E.pop(hs, t8 + .2, FPS, .45); E.pop(hr, t8 + .3, FPS, .4)
    tag("MUA NHÀ: TÀI SẢN CÓ GIÁ TRỊ", (-1.0, 2.2, 3.0), 2.6, t8 + .5, K.GREEN, .13, h=.6); tag("NHƯNG GÁNH KHOẢN NỢ TƯƠNG ỨNG", (1.2, 2.2, 3.9), 2.5, t8 + 2.2, K.RED, .12, h=.6); tag("GIÁ NHÀ CÓ THỂ TĂNG HOẶC GIẢM", (0, 2.2, 2.6), 4.2, t8 + 4.0, K.ORANGE, .15, h=.6)
    m.emo(t5, "smile"); m.arm_do("r", t5, t5 + 2.5, "present"); m.emo(t6, "think"); m.head(t6, t6 + 1, "tilt"); m.emo(t7, "wonder"); m.arm_do("b", t7 + .5, t7 + 3, "shrug"); n.arm_do("r", t8, t8 + 3, "point_side"); n.emo(t8, "joy")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
elif SHOT == "c":    # tạo ra tiền ≠ tạo ra của cải
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "joy", "wonder")); m = A.Actor("minh", (1.9, -.5), emos=("smile", "wonder", "joy"))
    t9, t10, t11 = L("L409"), L("L410"), L("L411")
    tag("MỘT KHÁC BIỆT RẤT QUAN TRỌNG", (0, 2.2, 8.2), 4.2, t9 + .2, K.TEAL, .19, until=t10 + 3)
    tag("TẠO RA TIỀN", (-1.2, 2.2, 6.6), 2.2, t10 + .2, K.GOLD, .2, h=.7); tag("≠", (0, 2.2, 6.6), .8, t10 + .8, K.RED, .5, h=.9); tag("TẠO RA CỦA CẢI", (1.2, 2.2, 6.6), 2.2, t10 + 1.2, K.GREEN, .18, h=.7)
    for i in range(4): c = E.coin("cn", (-1.5 + i * .35, 2.0, 5.4), .15); E.pop(c, t10 + .6 + i * .15, FPS, .4)
    tag("TIỀN = PHƯƠNG TIỆN THANH TOÁN", (-1.2, 2.2, 4.4), 2.4, t11 + .3, K.TEAL, .12, h=.8); tag("VÀ LƯU TRỮ GIÁ TRỊ", (-1.2, 2.2, 3.6), 2.4, t11 + 1.4, K.TEAL, .13, h=.6)
    for s, z, dt in (("TÀI SẢN", 4.6, 3.0), ("HÀNG HÓA · DỊCH VỤ", 4.0, 4.0), ("NĂNG LỰC SẢN XUẤT", 3.4, 5.0), ("GIÁ TRỊ KINH TẾ XÃ HỘI TẠO RA", 2.8, 6.0)):
        tag(s, (1.3, 2.2, z), 2.4, t11 + dt, K.GREEN, .12, h=.5)
    tag("CỦA CẢI THỰC SỰ NẰM Ở ĐÂY", (1.3, 2.2, 5.3), 2.4, t11 + 2.4, K.GREEN, .12, h=.5)
    n.arm_do("r", t10, t10 + 3, "present"); m.emo(t10, "wonder"); n.emo(t10 + .5, "joy"); n.head(t10, t10 + 1, "nod"); m.arm_do("l", t11 + 3, t11 + 6, "present"); m.emo(t11 + 3, "joy")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
else:                # d: tín dụng vào sản xuất vs vào đầu cơ
    E.street(); n = A.Actor("ngan", (-1.9, .6), emos=("smile", "joy", "worry")); t_ = A.Actor("tam", (1.9, .6), emos=("joy", "smile", "worry"))
    t12, t13, t14, t15 = [L(k) for k in SHOTS["d"]]
    fx = E.blk("fac", (1.5, 1.0, 1.0), (-1.7, 3.0, 4.6), (.8, .5, .4), ol=.02); E.blk("chim", (.28, .28, .9), (-2.05, 3.0, 5.4), (.55, .35, .3), ol=.02); E.blk("rf", (1.7, 1.1, .15), (-1.7, 3.0, 5.2), (.6, .3, .28)); E.pop(fx, t12 + .2, FPS, .45)
    tag("MUA MÁY MÓC · MỞ NHÀ XƯỞNG", (-1.5, 2.4, 6.8), 2.8, t12 + .4, K.GREEN, .13, h=.6); tag("TUYỂN LAO ĐỘNG · TẠO SẢN PHẨM", (-1.5, 2.4, 6.0), 2.8, t12 + 2.4, K.GREEN, .13, h=.6)
    tag("TÍN DỤNG HỖ TRỢ TĂNG TRƯỞNG", (0, 2.4, 8.0), 4.2, t12 + 5.0, K.GREEN, .19, h=.7, until=t13)
    # đầu cơ: giá nhà vọt lên
    bs = [E.blk("b", (.7, .5, 1.0), (.6 + i * .8, 3.0, .5), (.95, .88, .6), ol=.02) for i in range(3)]
    for i, (b, h) in enumerate(zip(bs, (2.0, 3.2, 4.6))):
        b.scale = (.7, .5, .001); b.location.z = 0; b.keyframe_insert("scale", frame=fr(t13)); b.keyframe_insert("location", frame=fr(t13))
        b.scale = (.7, .5, h); b.location.z = h / 2; b.keyframe_insert("scale", frame=fr(t13 + 2.0 + i)); b.keyframe_insert("location", frame=fr(t13 + 2.0 + i))
    tag("ĐẦU CƠ NHÀ ĐẤT · CHỨNG KHOÁN", (1.3, 2.4, 7.0), 2.9, t13 + .4, K.RED, .13, h=.6); tag("GIÁ TĂNG, SẢN XUẤT KHÔNG TĂNG", (1.3, 2.4, 6.2), 2.9, t13 + 2.8, K.RED, .13, h=.6)
    tag("RỦI RO LỚN CHO NỀN KINH TẾ", (0, 2.4, 8.4), 4.0, t13 + 5.0, K.RED, .19, h=.7, until=t14)
    tag("CÙNG LÀ TIỀN TỪ CHO VAY", (0, 2.4, 8.4), 3.8, t14 + .2, K.BLUE, .21); tag("DÙNG VÀO ĐÂU → KẾT QUẢ KHÁC NHAU", (0, 2.4, 7.5), 4.4, t14 + 1.6, K.TEAL, .16, h=.7)
    tag("KHÔNG CHỈ NHÌN LƯỢNG TIỀN ĐƯỢC TẠO RA", (0, 2.4, 8.4), 4.4, t15 + .2, K.RED, .16, h=.7); tag("ĐỂ ĐÁNH GIÁ NỀN KINH TẾ", (0, 2.4, 7.5), 3.6, t15 + 1.4, K.RED, .18)
    n.arm_do("r", t12, t12 + 4, "point_side"); t_.arm_do("l", t13 + .5, t13 + 4, "point_up"); t_.emo(t13 + 2, "worry"); n.emo(t14, "smile"); n.arm_do("b", t14 + 1, t14 + 4, "present"); n.emo(t15, "worry"); t_.emo(t15, "worry")
    A.install(FPS); cam([(0, (0, -11, 3.4), (0, 0, 3.6), 5.0), (LEN, (0, -10, 4.4), (0, 0, 4.4), 4.9)])

K.finish()
