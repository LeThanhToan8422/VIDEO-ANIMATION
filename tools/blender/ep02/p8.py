"""TÀI CHÍNH EP02 — PHẦN 8: CTA, teaser tập sau (đồng loạt rút tiền), kêu gọi đăng ký, slogan (L801–L810). TC_SHOT=a|b|c"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
from tc_core import *
import kit as K
SHOTS = {"a": ["L801", "L802", "L803", "L804"], "b": ["L805", "L806"], "c": ["L807", "L808", "L809", "L810"]}
setup(SHOTS); from tc_core import *; tag = K.tag

if SHOT == "a":      # câu hỏi đáng sợ hơn: ai cũng muốn rút tiền
    E.street(); E.bank_front(0, 6.0); crowd = [A.Actor(k, (x, y), emos=("worry", "shock", "wonder", "sad")) for k, x, y in (("minh", -1.7, .8), ("tam", 1.7, .8), ("an", -.6, .1), ("hoa", .7, .1), ("binh", 2.8, 1.6), ("bao", -2.8, 1.6))]
    t1, t2, t3, t4 = [L(k) for k in SHOTS["a"]]
    for a in crowd: a.emo(0, "worry")
    tag("MỘT CÂU HỎI CÒN ĐÁNG SỢ HƠN", (0, 2.4, 8.5), 4.2, t1 + .2, K.RED, .19, until=t2)
    tag("TIỀN TẠO RA BẰNG CHO VAY", (0, 2.4, 8.5), 4.0, t2 + .2, K.BLUE, .19, until=t3); tag("KHÔNG THỂ ĐỔI NGAY THÀNH TIỀN MẶT", (0, 2.4, 7.6), 4.4, t2 + 2.0, K.ORANGE, .15, h=.7, until=t3)
    tag("HÀNG TRIỆU NGƯỜI CÙNG LÚC RÚT TIỀN?", (0, 2.4, 8.5), 4.4, t2 + 5.0, K.RED, .17, h=.7, until=t3)
    tag("NGÂN HÀNG CÓ ĐỦ TIỀN ĐÁP ỨNG TẤT CẢ?", (0, 2.4, 8.5), 4.4, t3 + .2, K.RED, .17, h=.7)
    tag("NGÂN HÀNG VẪN HOẠT ĐỘNG BÌNH THƯỜNG", (0, 2.4, 8.5), 4.4, t4 + .2, K.TEAL, .16, h=.7, until=t4 + 4); tag("NHƯNG NIỀM TIN BIẾN MẤT ĐỘT NGỘT", (0, 2.4, 7.6), 4.4, t4 + 4.2, K.RED, .17, h=.7)
    for i in range(3): o = txt("?", (-1.0 + i * 1.0, -.6, 5.0 + (i % 2) * .35), .8, (1, .85, .2)); E.pop(o, t3 + .5 + i * .3, FPS, .4)
    for i, a in enumerate(crowd): a.head(t3 + i * .2, t3 + 1.6 + i * .2, "shake"); a.emo(t3 + .3, "shock"); a.emo(t4 + 4, "sad")
    A.install(FPS); cam([(0, (0, -11.5, 3.0), (0, 0, 3.6), 5.0), (LEN, (0, -9.5, 3.0), (0, 0, 3.8), 4.4)])
elif SHOT == "b":    # video tiếp theo
    K.panel(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "joy", "wonder")); m = A.Actor("minh", (1.9, -.5), emos=("smile", "wonder", "joy"))
    t5, t6 = L("L805"), L("L806")
    tag("VIDEO TIẾP THEO", (0, 2.2, 8.2), 3.4, t5 + .2, K.BLUE, .24); tag("SAU ĐỒNG TIỀN", (0, 2.2, 7.3), 3.2, t5 + 1.0, K.GOLD, .26)
    tag("ĐIỀU GÌ XẢY RA NẾU", (0, 2.2, 6.0), 3.6, t6 + .2, K.TEAL, .24); tag("HÀNG TRIỆU NGƯỜI", (0, 2.2, 5.2), 3.4, t6 + 1.4, K.RED, .27); tag("ĐỒNG LOẠT RÚT TIỀN", (0, 2.2, 4.4), 3.6, t6 + 2.4, K.RED, .27); tag("KHỎI NGÂN HÀNG?", (0, 2.2, 3.6), 3.4, t6 + 3.6, K.RED, .27)
    for i in range(6): c = E.coin("cn", (-1.5 + i * .6, 2.0, 8.8), .16); st = t6 + 1.0 + i * .3; E.drift(c, st, st + 2.5, (-1.5 + i * .6, 2.0, 9.0), (-1.5 + i * .6, 2.0, 2.2), FPS); E.show(c, st, st + 2.5, FPS, NF)
    n.arm_do("r", t5, t5 + 3, "present"); m.emo(t6, "wonder"); n.emo(t6, "wonder"); m.head(t6, t6 + 1.2, "tilt"); n.arm_do("l", t6 + 1, LEN - .1, "point_up")
    A.install(FPS); std_cam(3.9, 4.1, 5.2, 4.9, 11.5)
else:                # c: kêu gọi like/đăng ký + câu chốt + slogan
    E.street(); E.bank_front(0, 6.0); m = A.Actor("minh", (-1.3, .8), emos=("joy", "smile")); n = A.Actor("ngan", (0, .4), emos=("joy", "smile")); t_ = A.Actor("tam", (1.3, .8), emos=("joy", "smile"))
    t7, t8, t9, t10 = [L(k) for k in SHOTS["c"]]
    for a in (m, n, t_): a.emo(0, "smile"); a.head(.5, 1.3, "nod")
    tag("NẾU VIDEO GIÚP BẠN HIỂU THÊM", (0, 2.4, 8.6), 4.2, t7 + .2, K.BLUE, .17, h=.7, until=t8); tag("LIKE  ·  ĐĂNG KÝ KÊNH  ·  BẬT THÔNG BÁO", (0, 2.4, 7.6), 4.6, t7 + 1.8, K.RED, .17, h=.7, until=t8)
    for i, c in enumerate([E.coin("cf", (-1.8 + i * .4, -.4, 6.0), .13) for i in range(8)]): st = t7 + 2.0 + (i % 4) * .5; E.drift(c, st, st + 3.0, (c.location.x, -.4, 5.6), (c.location.x + (i % 3 - 1) * .3, -.4, .2), FPS); E.show(c, st, st + 3.0, FPS, NF)
    tag("TIỀN BẠC KHÔNG CHỈ LÀ", (0, 2.4, 8.6), 3.8, t8 + .2, K.TEAL, .2, until=t9); tag("NHỮNG CON SỐ TRONG TÀI KHOẢN", (0, 2.4, 7.7), 4.2, t8 + 1.2, K.TEAL, .17, until=t9)
    tag("ĐẰNG SAU MỖI ĐỒNG TIỀN", (0, 2.4, 8.6), 3.8, t9 + .2, K.BLUE, .2, until=t10)
    for i, s in enumerate(("LỰA CHỌN", "ÁP LỰC", "SAI LẦM", "HY VỌNG", "CÂU CHUYỆN MỖI CON NGƯỜI")): tag(s, (0, 2.4, 7.7 - i * .75), 3.2 if i < 4 else 4.2, t9 + 1.2 + i * 1.4, K.GREEN if i % 2 else K.ORANGE, .16, h=.55, until=t10)
    tag("SAU ĐỒNG TIỀN", (0, 2.4, 8.6), 3.6, t10 + .3, K.GOLD, .32, h=.9); tag("HIỂU VỀ TIỀN. HIỂU VỀ CUỘC SỐNG.", (0, 2.4, 7.5), 4.5, t10 + 1.4, K.BLUE, .17, h=.7)
    for a in (m, n, t_): a.emo(t7 + 1.8, "joy"); a.emo(t10, "joy")
    m.arm_do("r", t7 + 1.8, t7 + 5, "wave"); t_.arm_do("l", t7 + 2, t7 + 5, "wave"); n.arm_do("b", t7 + 2, t7 + 5, "cheer"); n.arm_do("b", t10 + .3, LEN - .1, "wave"); m.arm_do("b", t10 + .5, LEN - .1, "cheer"); t_.arm_do("b", t10 + .7, LEN - .1, "cheer")
    A.install(FPS); cam([(0, (0, -10.5, 2.8), (0, 0, 3.8), 4.4), (LEN, (0, -9.5, 3.0), (0, 0, 4.0), 4.0)])

K.finish()
