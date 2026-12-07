"""TÀI CHÍNH EP01 — PHẦN 6: rủi ro (tín dụng, thanh khoản, lãi suất). TC_SHOT=a..d"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tc_core import *
SHOTS = {"a": ["Q601", "Q602", "Q603", "Q604"], "b": ["Q605", "Q606", "Q607", "Q608", "Q609", "Q610", "Q611"], "c": ["Q612", "Q613", "Q614", "Q615"], "d": ["Q616", "Q617", "Q618", "Q619", "Q620"]}
setup(SHOTS); from tc_core import *   # lấy lại LEN/NF/sc/FONT (import * chỉ chép giá trị lúc import)
ts = [L(k) for k in SHOTS[SHOT]]
def clouds(t0, n=5, z=9.0):
    out = []
    for i in range(n):
        g = [E.ball("dc", .8, (-2.5 + i * 1.3 + k * .5, 6.0 + i % 2, z + (k % 2) * .3), (.30, .32, .40), (1.5, .6, .8)) for k in range(3)]
        e = E.group(g, "dcl"); E.drift(e, t0, t0 + 3.0, (0, 0, 4.0), (0, 0, 0)); E.show(e, t0, None); out.append(e)
    return out
if SHOT == "a":
    E.street(); E.bank_front(0, 5.0); n = A.Actor("ngan", (-1.7, 1.2), emos=("joy", "smile", "worry")); m = A.Actor("minh", (1.7, 1.2), emos=("smile", "wonder", "worry"))
    for i in range(10): c = E.coin("c", (-1.5 + (i % 5) * .75, 2.0, 8.0), .15); E.drift(c, ts[1] + .2 + i * .25, ts[1] + 2.4 + i * .25, (-1.5 + (i % 5) * .75, 2.0, 8.0), (-1.5 + (i % 5) * .75, 2.0, 1.0)); E.show(c, ts[1] + .2 + i * .25, ts[1] + 2.5 + i * .25)
    n.arm_do("b", ts[0], ts[1] + 2, "cheer"); n.emo(ts[0], "joy"); m.emo(ts[2], "wonder"); m.arm_do("r", ts[2], ts[2] + 3, "point_up"); m.head(ts[2], ts[2] + .8, "tilt"); n.emo(ts[2], "worry")
    tag("TẠI SAO VẪN CÓ THỂ THUA LỖ, THẬM CHÍ PHÁ SẢN?", (0, 2.4, 8.4), 4.6, ts[2] + .6, (.85, .25, .25), .2, h=.9); stamp("RỦI RO", (0, 2.0, 6.0), .9, (.85, .2, .2), ts[3] + .3, .1)
    clouds(ts[3] + .3); A.install(FPS); std_cam(3.9, 4.1, 5.0, 4.7, 12)
elif SHOT == "b":
    E.street(); E.bank_front(2.2, 6.0); t_ = A.Actor("tam", (-1.6, 1.2), emos=("joy", "worry", "wonder")); n = A.Actor("ngan", (1.4, 1.2), emos=("smile", "worry", "joy"))
    fac = E.blk("fac", (1.8, 1.4, 1.5), (-1.6, 4.0, 3.3), (.8, .5, .4), ol=.02); E.blk("chim", (.3, .3, 1.2), (-2.0, 4.0, 4.5), (.55, .35, .3), ol=.02); E.blk("rf", (2.0, 1.5, .18), (-1.6, 4.0, 4.1), (.6, .3, .28))
    tag("DOANH NGHIỆP VAY 100 TỶ", (0, 2.4, 8.4), 4.4, ts[0] + .2, (.14, .26, .52), .22); n.arm_do("r", ts[0], ts[1], "point_side")
    bk = bar(1.75, 1.6, .8, 2.0, ts[1] + .3, ts[1] + 1.3, (.35, .72, .40), 2.9); tag("LÃI THU ĐÚNG HẠN", (0, 2.0, 7.0), 3.4, ts[1] + 1.0, (.14, .45, .25), .2, until=ts[2])
    t_.emo(ts[1], "joy"); n.emo(ts[1], "joy"); t_.arm_do("b", ts[1] + .5, ts[2], "cheer")
    clouds(ts[2] + .3); t_.emo(ts[2], "worry"); n.emo(ts[2], "worry")
    for i, s in enumerate(["ĐƠN HÀNG GIẢM", "DOANH THU SỤT GIẢM", "DÒNG TIỀN KHÔNG ĐỦ TRẢ NỢ"]): tag(s, (0, 2.0, 7.6 - i * .9), 4.4, ts[2] + 1.0 + i * 1.6, (.8, .35, .2), .2, until=ts[4])
    bar_to(bk, ts[3], ts[3] + 2.0, 2.0, 1.05, 2.9); tag("CHẬM TRẢ LÃI", (0, 2.0, 5.0), 3.0, ts[3] + .3, (.8, .25, .25), .22, until=ts[4] + .1); t_.arm_do("b", ts[3], ts[4], "shrug"); t_.head(ts[3] + 1, ts[3] + 2, "shake")
    stamp("NỢ XẤU", (-.5, 1.0, 4.0), .95, (.85, .1, .1), ts[4] + .3, .15); n.arm_do("l", ts[4] + 1, ts[5], "face_palm")
    tag("TRÍCH LẬP DỰ PHÒNG", (0, 2.0, 8.4), 3.6, ts[5] + .4, (.55, .2, .2), .22); bar_to(bk, ts[5] + .5, ts[5] + 2.0, 1.05, .6, 2.9)
    tag("LỢI NHUẬN BỊ BÀO MÒN", (0, 2.0, 7.4), 3.8, ts[6] + .4, (.8, .25, .25), .22); bar_to(bk, ts[6] + .5, ts[6] + 3.0, .6, .2, 2.9); n.emo(ts[6], "worry")
    A.install(FPS); std_cam(4.0, 4.3, 5.1, 4.8, 12)
elif SHOT == "c":
    E.bank_inside(); E.counter(); n = A.Actor("ngan", (1.1, 2.55), emos=("smile", "worry", "wonder")); cs = [A.Actor(k, (x, 0.7), emos=("worry", "wonder", "smile")) for k, x in (("an", -4.6), ("hoa", -4.0), ("bao", -3.4), ("binh", -2.8))]
    for i, c in enumerate(cs): c.emo(0, "smile"); c.walk(ts[0] + .3 + i * .3, ts[0] + 2.8 + i * .3, (c.root.location.x, .7), (-2.3 + i * .78, .7)); c.emo(ts[1], "worry"); c.arm_do("b", ts[1], ts[1] + 3, "cheer")
    tag("NHIỀU KHÁCH CÙNG LÚC MUỐN RÚT TIỀN", (0, 1.3, 7.4), 4.6, ts[0] + .6, (.8, .35, .2), .21, h=.8, until=ts[2]); n.emo(ts[1], "worry"); n.arm_do("b", ts[1], ts[2], "hands_up")
    for i, s in enumerate(["CHO VAY DÀI HẠN", "KHÔNG THỂ THU HỒI NGAY"]): tag(s, (0, 1.3, 6.5 - i * .9), 4.0, ts[1] + .5 + i * 1.8, (.14, .26, .52), .22, until=ts[3])
    for i in range(3): E.blk("bagL", (.6, .4, .5), (1.5 + i * .5, 3.3, 3.1), (.8, .7, .3), ol=.015); E.ball("lock", .1, (1.5 + i * .5, 3.1, 3.2), (.3, .3, .3))
    txt("RỦI RO THANH KHOẢN", (0, 1.3, 8.2), .32, (.85, .2, .2), t=ts[0] + .1, until=ts[3])
    tag("QUẢN LÝ CHẶT KỲ HẠN", (0, 1.3, 7.4), 3.8, ts[3] + .4, (.14, .45, .25), .24); tag("TÀI SẢN CÓ TÍNH THANH KHOẢN", (0, 1.3, 6.5), 4.2, ts[3] + 1.4, (.14, .45, .25), .2); n.emo(ts[3], "smile"); n.arm_do("r", ts[3], LEN - .3, "present")
    A.install(FPS); std_cam(3.5, 3.7, 5.0, 4.8, 11)
else:
    E.board_room(); n = A.Actor("ngan", (-1.9, -.5), emos=("smile", "worry", "joy")); m = A.Actor("minh", (1.9, -.5), emos=("smile", "wonder", "joy"))
    tag("RỦI RO LÃI SUẤT", (0, 1.6, 8.7), 3.6, ts[0] + .2, (.85, .35, .2), .26, until=ts[2] + .2)
    b1 = bar(-1.0, 1.8, 1.0, 1.5, ts[0] + .5, ts[0] + 1.2, (.85, .35, .35), 3.0); b2 = bar(1.0, 1.8, 1.0, 3.0, ts[0] + .5, ts[0] + 1.2, (.35, .72, .40), 3.0)
    for o in (txt("CHI PHÍ HUY ĐỘNG", (-1.0, 1.2, 7.0), .2, (.85, .35, .35), t=ts[0] + .8), txt("LÃI CHO VAY", (1.0, 1.2, 7.0), .2, (.2, .55, .3), t=ts[0] + .8)): E.show(o, 0, ts[3])
    bar_to(b1, ts[1] + .3, ts[1] + 2.2, 1.5, 2.7, 3.0); tag("CHI PHÍ TĂNG NHANH", (-1.0, 1.2, 7.7), 2.4, ts[1] + .6, (.8, .25, .25), .2, until=ts[2]); tag("BIÊN LỢI NHUẬN THU HẸP", (1.0, 1.2, 7.0), 2.8, ts[1] + 1.8, (.8, .25, .25), .18, until=ts[2])
    for i, h in enumerate([1.0, 1.9, .9, 1.6]): E.show(bar(-1.6 + i * .8, 1.8, .45, h, ts[2] + .3 + i * .3, ts[2] + .9 + i * .3, (.85, .3, .3) if i % 2 else (.3, .7, .4), 3.0), 0, ts[3])
    tag("GIÁ TRỊ TÀI SẢN TÀI CHÍNH BIẾN ĐỘNG", (0, 1.2, 8.3), 4.8, ts[2] + .3, (.8, .35, .2), .2, until=ts[3])
    for o in [b1, b2]: E.show(o, 0, ts[3])
    tag("CHẤP NHẬN VÀ QUẢN LÝ RỦI RO", (0, 1.4, 8.5), 4.6, ts[3] + .3, (.14, .26, .52), .25)
    for i, s in enumerate(["BIẾT CHỌN KHÁCH HÀNG", "ĐỊNH GIÁ RỦI RO", "QUẢN LÝ THANH KHOẢN", "DUY TRÌ KHẢ NĂNG THANH TOÁN"]): tag(s, (0, 1.4, 7.4 - i * .95), 4.4, ts[4] + .5 + i * 1.8, (.14, .45, .25), .2)
    n.arm_do("r", ts[0], ts[1], "point_side"); n.emo(ts[1], "worry"); m.emo(ts[1], "wonder"); n.arm_do("b", ts[1] + 1, ts[2], "shrug"); n.arm_do("b", ts[3], ts[4] + 2, "present"); n.emo(ts[3], "smile"); n.emo(ts[4], "joy"); m.emo(ts[4], "joy"); m.arm_do("b", ts[4] + 5, LEN - .3, "cheer")
    A.install(FPS); std_cam(4.5, 4.7, 5.2, 4.9, 12)
finish()
