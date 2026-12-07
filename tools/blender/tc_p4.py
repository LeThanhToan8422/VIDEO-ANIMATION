"""TÀI CHÍNH EP01 — PHẦN 4: các nguồn thu khác ngoài lãi vay (phí, thẻ, ngoại hối, đầu tư). TC_SHOT=a..d"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tc_core import *
SHOTS = {"a": ["Q401", "Q402", "Q403", "Q404", "Q405", "Q406"], "b": ["Q407", "Q408", "Q409", "Q410"], "c": ["Q411", "Q412", "Q413", "Q414"], "d": ["Q415", "Q416", "Q417", "Q418", "Q419"]}
setup(SHOTS); from tc_core import *   # lấy lại LEN/NF/sc/FONT (import * chỉ chép giá trị lúc import)
ts = [L(k) for k in SHOTS[SHOT]]
if SHOT == "a":
    E.bank_inside(); E.counter(); n = A.Actor("ngan", (1.1, 2.55), emos=("smile", "joy"))
    cs = [A.Actor(k, (x0, 0.7), emos=("smile", "wonder", "joy")) for k, x0 in (("an", -4.0), ("hoa", -3.3), ("bao", 4.0))]
    for i, (c, x1) in enumerate(zip(cs, (-2.0, -1.0, 2.3))): c.walk(0, 2.2 + i * .5, (c.root.location.x, .7), (x1, .7))
    n.arm_do("b", ts[1], ts[1] + 2.5, "present"); n.head(ts[1], ts[1] + .8, "nod")
    txt("NGUỒN THU CÒN LẠI", (0, 1.3, 6.7), .3, (.14, .26, .52), t=ts[1] + .3, until=ts[2])
    tag("NGUỒN THU THỨ NHẤT", (0, 1.3, 7.3), 3.8, ts[2] + .2, (.14, .26, .52), .26); tag("PHÍ DỊCH VỤ", (0, 1.3, 6.5), 3.0, ts[2] + 1.0, (.8, .35, .2), .3, h=.7)
    for i, (s, x, z) in enumerate([("CHUYỂN TIỀN", -1.4, 5.5), ("THANH TOÁN HÓA ĐƠN", 1.3, 5.1), ("QUẢN LÝ TÀI KHOẢN", -1.4, 4.4), ("THẺ", 1.3, 3.95)]): tag(s, (x, 1.3, z), 2.4 if len(s) > 6 else 1.4, ts[3] + .5 + i * 1.5, (.2, .45, .62), .17)
    for i in range(14): c = E.coin("cn", (-.3 + (i % 5) * .3, 1.4, 1.4 + (i // 5) * .1), .14); E.pop(c, ts[5] + .2 + i * .22, FPS, .3)
    txt("× HÀNG TRIỆU GIAO DỊCH", (0, 1.3, 2.9), .3, (.85, .4, .1), t=ts[5] + .3)
    c0 = cs[0]; c0.arm_do("r", ts[3] + 1, ts[3] + 3, "wave"); cs[1].arm_do("l", ts[4], ts[4] + 2.5, "hold"); n.emo(ts[5], "joy"); n.arm_do("b", ts[5] + .5, LEN - .3, "cheer")
    A.install(FPS); std_cam(3.5, 3.7, 5.0, 4.8, 11)
elif SHOT == "b":
    E.board_room(); m = A.Actor("minh", (-1.9, -.4), emos=("smile", "joy", "wonder")); sh = A.Actor("ngan", (1.9, -.4), emos=("smile", "joy"))
    names = [("NGÂN HÀNG PHÁT HÀNH THẺ", 8.0), ("TỔ CHỨC THẺ", 6.8), ("NGÂN HÀNG THANH TOÁN", 5.6), ("ĐƠN VỊ CHẤP NHẬN THANH TOÁN", 4.4)]
    for i, (s, z) in enumerate(names): tag(s, (0, 1.6, z), 3.8, ts[0] + .5 + i * 1.8, (.14, .26, .52), .21, h=.7)
    for i in range(3): arrow((0, 1.6, 7.6 - i * 1.2), (0, 1.6, 7.0 - i * 1.2), (.9, .75, .3), ts[1] + 1 + i * 1.0)
    fee = E.coin("fee", (0, 1.2, 8.4), .2); E.drift(fee, ts[2] + .3, ts[2] + 5.0, (0, 1.2, 7.4), (0, 1.2, 4.9)); E.show(fee, ts[2] + .3, ts[2] + 5.1)
    txt("PHÍ ĐƯỢC PHÂN CHIA THEO THỎA THUẬN", (0, 1.6, 3.7), .22, (.85, .4, .1), t=ts[2] + 1.0)
    cardp = E.blk("card", (.55, .05, .35), (0, 0, 0), (.95, .75, .25), ol=.015); E.show(cardp, ts[0] + .2, None); m.attach(cardp, "r", ts[0] + .2, LEN, (-.05, -.3, 0)); m.arm_do("r", ts[0], LEN, "tilt_hold")
    m.emo(ts[3], "wonder"); sh.arm_do("b", ts[1], ts[1] + 3, "present"); sh.head(ts[1], ts[1] + .8, "nod")
    txt("NGƯỜI DÙNG THẺ KHÔNG TRỰC TIẾP", (0, 1.6, 3.2), .22, (.14, .26, .52), t=ts[3] + .5); txt("TRẢ TOÀN BỘ KHOẢN PHÍ", (0, 1.6, 2.85), .22, (.14, .26, .52), t=ts[3] + 1.2); sh.emo(ts[3], "joy"); sh.arm_do("b", ts[3] + 2, LEN - .3, "shrug")
    A.install(FPS); std_cam(5.0, 5.2, 5.2, 4.9, 12)
elif SHOT == "c":
    E.street(); E.bank_front(0, 5.5); t_ = A.Actor("tam", (-1.7, 1.2), emos=("smile", "worry", "joy", "wonder")); n = A.Actor("ngan", (1.7, 1.2), emos=("smile", "joy", "worry"))
    g = E.globe(0, 3.0, 5.6, .9); E.pop(g, ts[0] + .3, FPS, .5); tag("NGUỒN THU THỨ BA", (0, 2.4, 7.4), 3.6, ts[0] + .3, (.14, .26, .52), .26); tag("KINH DOANH NGOẠI HỐI", (0, 2.4, 6.6), 3.6, ts[0] + 1.2, (.8, .35, .2), .24)
    iv = E.blk("inv", (.55, .04, .7), (0, 0, 0), (1, .95, .8), ol=.015); E.show(iv, ts[1] + .3, ts[2] - .2); t_.attach(iv, "r", ts[1] + .3, ts[2] - .2, (-.05, -.3, 0)); t_.arm_do("r", ts[1] + .2, ts[2], "present")
    tag("THANH TOÁN CHO NHÀ CUNG CẤP: USD", (-0, 2.4, 4.4), 4.2, ts[1] + .8, (.2, .45, .62), .2); tag("MUA NGOẠI TỆ QUA NGÂN HÀNG", (0, 2.4, 3.7), 4.2, ts[2] + .2, (.14, .45, .25), .2); tag("PHÍ + CHÊNH LỆCH TỶ GIÁ MUA / BÁN", (0, 2.4, 3.0), 4.4, ts[2] + 1.8, (.14, .45, .25), .19)
    st = txt("RỦI RO BIẾN ĐỘNG TỶ GIÁ", (0, 2.4, 4.4), .28, (.85, .2, .2), t=ts[3] + .3); E.show(st, ts[3] + .2, None)
    for i, h in enumerate([1.0, 1.7, .8, 1.5, .6]): bar(-1.0 + i * .5, 2.6, .3, h, ts[3] + .4 + i * .4, ts[3] + .8 + i * .4, (.85, .3, .3) if i % 2 else (.3, .7, .4), 3.0)
    t_.emo(ts[3], "worry"); n.emo(ts[3], "worry"); n.arm_do("b", ts[3] + 1.5, LEN - .3, "shrug"); n.arm_do("r", ts[0], ts[1], "point_up"); t_.head(ts[2], ts[2] + .8, "nod")
    A.install(FPS); std_cam(4.5, 4.7, 5.0, 4.8, 12)
else:
    E.vault(); E.safe(0, 3.0); n = A.Actor("ngan", (-1.7, .6), emos=("smile", "joy", "worry")); m = A.Actor("minh", (1.7, .6), emos=("smile", "wonder", "joy"))
    tag("NGUỒN THU THỨ TƯ", (0, 0.4, 7.6), 3.8, ts[0] + .3, (.14, .26, .52), .26); tag("ĐẦU TƯ & KINH DOANH TÀI SẢN TÀI CHÍNH", (0, .4, 6.9), 4.6, ts[0] + 1.2, (.8, .35, .2), .2, h=.6, until=ts[3])
    for i, (s, x) in enumerate([("TRÁI PHIẾU", -1.3), ("GIẤY TỜ CÓ GIÁ", 1.3)]):
        d = E.blk("doc", (1.2, .05, .8), (x, 1.6, 4.5), (1, .95, .8), ol=.015); E.pop(d, ts[1] + .3 + i * 1.5, FPS, .4); E.show(d, 0, ts[3]); txt(s, (x, 1.5, 4.45), .15, (.2, .2, .2), t=ts[1] + .5 + i * 1.5, until=ts[3])
    for i, s in enumerate(["THU NHẬP LÃI", "CỔ TỨC", "LỢI NHUẬN MUA BÁN"]): tag(s, (0, .8, 5.7 - i * .6), 3.0, ts[2] + .3 + i * 1.3, (.14, .45, .25), .2, h=.5, until=ts[3])
    tag("NHƯNG CŨNG CÓ THỂ THUA LỖ", (0, .8, 3.7), 4.2, ts[2] + 4.4, (.8, .25, .25), .22, until=ts[3])
    for i, (s, x, z) in enumerate([("PHÍ", -1.15, 3.9), ("THẺ", 1.15, 3.9), ("NGOẠI HỐI", -1.15, 3.1), ("ĐẦU TƯ", 1.15, 3.1)]): tag(s, (x, 0.2, z), 2.0, ts[3] + .6 + i * 1.0, (.2, .45, .62), .22, until=None, h=.6)
    txt("HỆ THỐNG LIÊN KẾT VỚI NỀN KINH TẾ", (0, .2, 8.3), .2, (1, .9, .4), t=ts[4] + .5)
    n.emo(ts[2] + 4, "worry"); m.head(ts[1], ts[1] + .8, "nod"); n.arm_do("r", ts[1], ts[2], "point_side"); n.arm_do("b", ts[4], LEN - .3, "present"); m.emo(ts[4], "joy")
    A.install(FPS); std_cam(4.3, 4.6, 5.2, 4.9, 12)
finish()
