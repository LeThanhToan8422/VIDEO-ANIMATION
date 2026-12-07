"""TÀI CHÍNH EP02 — PHẦN 6: khi bạn trả nợ, tiền cũng có thể biến mất (L601–L616). TC_SHOT=a|b|c|d"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
from tc_core import *
import kit as K
SHOTS = {"a": ["L601", "L602", "L603", "L604"], "b": ["L605", "L606", "L607", "L608", "L609"], "c": ["L610", "L611", "L612"], "d": ["L613", "L614", "L615", "L616"]}
setup(SHOTS); from tc_core import *; tag = K.tag

if SHOT == "a":      # chiều ngược lại: trả gốc làm giảm tiền gửi và tài sản cho vay
    K.panel(); m = A.Actor("minh", (-1.9, -.5), emos=("smile", "wonder", "think")); n = A.Actor("ngan", (1.9, -.5), emos=("smile", "joy"))
    t1, t2, t3, t4 = [L(k) for k in SHOTS["a"]]
    tag("CHO VAY MỚI → TIỀN GỬI MỚI ĐƯỢC TẠO RA", (0, 2.2, 8.2), 4.5, t1 + .2, K.GREEN, .15, h=.7, until=t2)
    tag("NHƯNG QUÁ TRÌNH NÀY CÓ CHIỀU NGƯỢC LẠI", (0, 2.2, 8.2), 4.4, t2 + .2, K.RED, .17, h=.7)
    xl, xr = K.tacct(t3 + .1, 0, 5.4, 4.4, 3.4, "TÀI SẢN NGÂN HÀNG", "TIỀN GỬI CỦA KHÁCH", K.GREEN, K.RED)
    K.row(xl, 5.4, "KHOẢN CHO VAY  ↓", t3 + 1.0, K.GREEN, 1.95, .15); K.row(xr, 5.4, "TIỀN GỬI  ↓", t3 + 1.0, K.RED, 1.95, .17)
    tag("NGƯỜI VAY HOÀN TRẢ NỢ GỐC", (0, 2.2, 3.2), 3.8, t3 + .3, K.BLUE, .19, h=.6); tag("BẰNG TIỀN GỬI TRONG HỆ THỐNG NGÂN HÀNG", (0, 2.2, 2.5), 4.4, t3 + 1.8, K.TEAL, .14, h=.6, until=t4)
    tag("LƯỢNG TIỀN GỬI TẠO RA TỪ CHO VAY GIẢM ĐI", (0, 2.2, 3.4), 4.5, t4 + .2, K.RED, .15, h=.7)
    m.arm_do("r", t3, t3 + 3, "hold"); m.emo(t2, "wonder"); n.arm_do("l", t3 + 1, t3 + 4, "present"); m.emo(t4, "think"); m.head(t4, t4 + 1, "tilt")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
elif SHOT == "b":    # 1 tỷ → trả 100 triệu → còn 900 triệu
    K.panel(); m = A.Actor("minh", (-1.9, -.5), emos=("smile", "joy", "wonder", "think")); n = A.Actor("ngan", (1.9, -.5), emos=("smile", "joy"))
    t5, t6, t7, t8, t9 = [L(k) for k in SHOTS["b"]]
    tag("KHOẢN VAY 1 TỶ ĐỒNG", (0, 2.2, 8.2), 3.8, t5 + .2, K.BLUE, .22, until=t6)
    tag("GIẢI NGÂN: TIỀN GỬI 1 TỶ XUẤT HIỆN", (0, 2.2, 8.2), 4.4, t6 + .2, K.GREEN, .17, h=.7)
    bar_ = E.blk("dep", (1.3, .5, 1.0), (0, 2.0, 0.5), (.35, .72, .40), ol=.025); H1 = 3.6
    bar_.scale = (1.3, .5, .001); bar_.location.z = 0; bar_.keyframe_insert("scale", frame=fr(t6 + .5)); bar_.keyframe_insert("location", frame=fr(t6 + .5))
    bar_.scale = (1.3, .5, H1); bar_.location.z = H1 / 2; bar_.keyframe_insert("scale", frame=fr(t6 + 2.0)); bar_.keyframe_insert("location", frame=fr(t6 + 2.0))
    txt("1 TỶ", (0, 1.7, H1 + .35), .38, K.GREEN, t=t6 + 2.0, until=t8)
    tag("SAU MỘT THỜI GIAN: TRẢ LẠI 100 TRIỆU TIỀN GỐC", (0, 2.2, 8.2), 4.5, t7 + .2, K.BLUE, .15, h=.7)
    H2 = H1 * .9; bar_.scale = (1.3, .5, H1); bar_.location.z = H1 / 2; bar_.keyframe_insert("scale", frame=fr(t8 + .8)); bar_.keyframe_insert("location", frame=fr(t8 + .8))
    bar_.scale = (1.3, .5, H2); bar_.location.z = H2 / 2; bar_.keyframe_insert("scale", frame=fr(t8 + 2.2)); bar_.keyframe_insert("location", frame=fr(t8 + 2.2))
    txt("900 TRIỆU", (0, 1.7, H2 + .35), .38, K.ORANGE, t=t8 + 2.2)
    for i in range(3): c = E.coin("gone", (0, 2.0, H1 - .2), .17); K.vanish(c, t8 + .6 + i * .3, t8 + 1.8 + i * .3, 1.6)
    tag("SỐ DƯ GIẢM 100 TRIỆU · NỢ GỐC GIẢM 100 TRIỆU", (0, 2.2, 8.2), 4.5, t8 + .2, K.RED, .14, h=.8, until=t9)
    tag("MỘT PHẦN TIỀN GỬI ĐÃ TẠO RA", (0, 2.2, 8.2), 4.2, t9 + .2, K.RED, .17, h=.6); tag("BỊ TRIỆT TIÊU KHỎI HỆ THỐNG", (0, 2.2, 7.4), 4.0, t9 + 1.2, K.RED, .2, h=.6)
    m.arm_do("r", t7, t7 + 3, "hold"); m.emo(t7, "joy"); n.arm_do("l", t8, t8 + 3, "point_up"); m.emo(t8 + 1.5, "wonder"); n.emo(t9, "joy"); n.head(t9, t9 + 1, "nod")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
elif SHOT == "c":    # tiền vừa được tạo, vừa có thể bị hủy; còn nhiều yếu tố khác
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "joy", "wonder")); m = A.Actor("minh", (1.9, -.5), emos=("smile", "wonder", "think"))
    t10, t11, t12 = L("L610"), L("L611"), L("L612")
    tag("TIỀN KHÔNG CHỈ ĐƯỢC TẠO RA", (0, 2.2, 8.2), 4.0, t10 + .2, K.GREEN, .19, until=t11); tag("NÓ CÒN CÓ THỂ BỊ HỦY ĐI", (0, 2.2, 7.4), 3.6, t10 + 1.6, K.RED, .22, until=t11)
    tag("CHO VAY", (-1.2, 2.2, 6.0), 2.0, t10 + 2.6, K.GREEN, .2, h=.6); tag("↑", (-1.2, 2.1, 5.2), .8, t10 + 3.0, K.GREEN, .5, h=.8); tag("TRẢ NỢ GỐC", (1.2, 2.2, 6.0), 2.2, t10 + 3.6, K.RED, .17, h=.6); tag("↓", (1.2, 2.1, 5.2), .8, t10 + 4.0, K.RED, .5, h=.8)
    tag("TẠO TIỀN", (-1.2, 2.2, 4.4), 2.0, t10 + 3.0, K.GREEN, .17, h=.5); tag("HỦY TIỀN", (1.2, 2.2, 4.4), 2.0, t10 + 4.0, K.RED, .17, h=.5)
    tag("CÒN PHỤ THUỘC NHIỀU HOẠT ĐỘNG KHÁC", (0, 2.2, 8.2), 4.4, t11 + .2, K.TEAL, .15, h=.7, until=t12)
    for i, s in enumerate(("CHI TIÊU CỦA CHÍNH PHỦ", "GIAO DỊCH VỚI NƯỚC NGOÀI", "NHTW MUA BÁN TÀI SẢN")): tag(s, (0, 2.2, 7.3 - i * .75), 3.6, t11 + 1.0 + i * 1.8, K.BLUE, .15, h=.55, until=t12)
    tag("MẮT XÍCH QUAN TRỌNG ĐỂ HIỂU", (0, 2.2, 8.2), 4.0, t12 + .2, K.BLUE, .19); tag("SỰ VẬN ĐỘNG CỦA TIỀN TỆ HIỆN ĐẠI", (0, 2.2, 7.4), 4.2, t12 + 1.2, K.BLUE, .18)
    n.arm_do("r", t10, t10 + 4, "present"); m.emo(t10 + 2.5, "wonder"); n.emo(t11, "smile"); n.arm_do("l", t11 + 1, t11 + 5, "count"); m.emo(t12, "think"); n.emo(t12, "joy")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
else:                # d: mọi người đồng loạt trả nợ, hạn chế vay mới → tiền co lại, sức mua chịu áp lực
    K.panel(); m = A.Actor("minh", (-1.9, -.5), emos=("smile", "worry", "think", "sad")); t_ = A.Actor("tam", (1.9, -.5), emos=("smile", "worry", "sad"))
    t13, t14, t15, t16 = [L(k) for k in SHOTS["d"]]
    tag("ĐỒNG LOẠT HẠN CHẾ VAY MỚI", (0, 2.2, 8.4), 4.0, t13 + .2, K.ORANGE, .18, until=t14); tag("TẬP TRUNG TRẢ NỢ CŨ", (0, 2.2, 7.6), 3.6, t13 + 1.8, K.ORANGE, .2, until=t14)
    tag("TẠO TIỀN TỪ TÍN DỤNG CHẬM LẠI", (0, 2.2, 8.4), 4.2, t14 + .2, K.TEAL, .17, h=.7, until=t15)
    tag("TIỀN GỬI BỊ GIẢM BỞI TRẢ NỢ", (0, 2.2, 7.6), 3.8, t14 + 1.6, K.RED, .18, until=t15)
    # đường tiền co lại: cột giảm dần
    bs = [E.blk("b", (.6, .5, 1.0), (-1.4 + i * .7, 2.0, .5), (.35, .72, .40) if i == 0 else (.8, .55, .35), ol=.02) for i in range(5)]
    for i, (b, h) in enumerate(zip(bs, (3.2, 2.7, 2.2, 1.7, 1.2))):
        b.scale = (.6, .5, .001); b.location.z = 0; b.keyframe_insert("scale", frame=fr(t14 + .8 + i * .8)); b.keyframe_insert("location", frame=fr(t14 + .8 + i * .8))
        b.scale = (.6, .5, h); b.location.z = h / 2; b.keyframe_insert("scale", frame=fr(t14 + 1.6 + i * .8)); b.keyframe_insert("location", frame=fr(t14 + 1.6 + i * .8))
    tag("SỨC MUA VÀ HOẠT ĐỘNG KINH TẾ", (0, 2.2, 8.4), 4.2, t15 + .2, K.RED, .17, h=.7); tag("CHỊU ÁP LỰC", (0, 2.2, 7.5), 3.0, t15 + 1.2, K.RED, .26)
    tag("TÍN DỤNG CÓ VAI TRÒ RẤT QUAN TRỌNG", (0, 2.2, 8.4), 4.4, t16 + .2, K.BLUE, .17, h=.7); tag("ĐỐI VỚI CHU KỲ KINH TẾ", (0, 2.2, 7.5), 3.8, t16 + 1.2, K.BLUE, .21)
    m.emo(t13, "worry"); m.arm_do("r", t13, t13 + 3, "hold"); t_.emo(t13 + 1, "worry"); m.emo(t14 + 2, "sad"); t_.emo(t14 + 2, "sad"); m.head(t14 + 2, t14 + 3.5, "shake"); m.emo(t16, "think"); t_.emo(t16, "worry")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)

K.finish()
