"""TÀI CHÍNH EP01 — PHẦN 7: kết luận. TC_SHOT=a|b"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tc_core import *
SHOTS = {"a": ["Q701", "Q702", "Q703", "Q704", "Q705"], "b": ["Q706", "Q707", "Q708", "Q709"]}
setup(SHOTS); from tc_core import *   # lấy lại LEN/NF/sc/FONT (import * chỉ chép giá trị lúc import)
ts = [L(k) for k in SHOTS[SHOT]]
if SHOT == "a":
    E.street(); E.bank_front(0, 5.5); m = A.Actor("minh", (-1.8, 1.2), emos=("smile", "wonder", "joy")); t_ = A.Actor("tam", (1.8, 1.2), emos=("smile", "joy")); n = A.Actor("ngan", (0, 0.7), emos=("smile", "joy", "wonder"))
    tag("NGÂN HÀNG KIẾM TIỀN BẰNG CÁCH NÀO?", (0, 2.4, 8.5), 4.6, ts[0] + .2, (.14, .26, .52), .19, h=.8, until=ts[1]); m.emo(ts[0], "wonder"); n.arm_do("r", ts[0], ts[1], "point_side")
    tag("KHÔNG CHỈ LÀ CHÊNH LỆCH LÃI SUẤT", (0, 2.4, 8.5), 4.6, ts[1] + .2, (.85, .3, .2), .19, h=.8, until=ts[2])
    c1 = E.money("c1", (0, 0, 0), 3, .8); E.drift(c1, ts[2] + .5, ts[2] + 3.0, (-1.5, 2.2, 2.0), (-.3, 2.2, 2.0)); E.show(c1, ts[2] + .5, ts[2] + 3.1); c2 = E.money("c2", (0, 0, 0), 3, .8); E.drift(c2, ts[2] + 3.5, ts[2] + 6.0, (.3, 2.2, 2.0), (1.5, 2.2, 2.0)); E.show(c2, ts[2] + 3.5, ts[2] + 6.1)
    tag("NGUỒN VỐN", (-1.3, 2.2, 5.0), 2.0, ts[2] + .3, (.14, .45, .25), .2, until=ts[2] + 6.1); tag("TÍN DỤNG", (1.3, 2.2, 5.0), 1.9, ts[2] + 3.3, (.8, .45, .2), .2, until=ts[2] + 6.1)
    tag("THU NHẬP LÃI", (0, 2.2, 7.4), 2.6, ts[2] + 6.2, (.14, .26, .52), .22); tag("PHÍ · THANH TOÁN · NGOẠI HỐI", (0, 2.2, 6.6), 4.4, ts[2] + 7.8, (.2, .45, .62), .19)
    tag("− CHI PHÍ − TỔN THẤT = LỢI NHUẬN", (0, 2.2, 5.8), 4.6, ts[3] + .6, (.85, .3, .2), .19, h=.7)
    n.emo(ts[3], "smile"); m.head(ts[3], ts[3] + .8, "nod"); t_.arm_do("l", ts[2] + 4, ts[2] + 6, "wave"); m.arm_do("r", ts[2], ts[2] + 3, "present"); n.arm_do("b", ts[4], LEN - .2, "present"); m.emo(ts[4], "joy")
    tag("KẾT NỐI NGƯỜI TIẾT KIỆM · NGƯỜI VAY · DOANH NGHIỆP", (0, 2.4, 4.8), 4.9, ts[4] + .6, (.14, .26, .52), .15, h=.8)
    A.install(FPS); std_cam(4.0, 4.2, 5.1, 4.8, 12)
else:
    E.street(); E.bank_front(0, 6.5); m = A.Actor("minh", (-1.15, .7), emos=("smile", "joy", "think")); n = A.Actor("ngan", (0, .3), emos=("smile", "joy")); t_ = A.Actor("tam", (1.15, .7), emos=("smile", "joy"))
    cr = [A.Actor(k, (x, 1.6), emos=("smile", "joy")) for k, x in (("an", -2.3), ("hoa", 2.3))]
    tag("TIỀN GỬI NHỎ CỦA MỘT CÁ NHÂN", (0, 2.4, 8.4), 4.4, ts[2] + .2, (.14, .26, .52), .21, until=ts[3]); tag("HỖ TRỢ HOẠT ĐỘNG KINH TẾ LỚN HƠN", (0, 2.4, 7.5), 4.6, ts[2] + 1.4, (.14, .45, .25), .2, until=ts[3])
    for i in range(3): c = E.coin("c", (-.5 + i * .5, 2.0, 2.0), .17); E.drift(c, ts[2] + 1.0 + i * .7, ts[2] + 3.5 + i * .7, (-.5 + i * .5, 2.0, 2.0), (-.5 + i * .5, 2.0, 6.0)); E.show(c, ts[2] + 1.0 + i * .7, ts[2] + 3.6 + i * .7)
    txt("HIỂU CÁCH NGÂN HÀNG KIẾM TIỀN", (0, 2.4, 8.5), .3, (.14, .26, .52), t=ts[3] + .3); txt("= HIỂU CÁCH TIỀN VẬN HÀNH", (0, 2.4, 8.0), .3, (.85, .3, .2), t=ts[3] + 1.2)
    txt("TRONG NỀN KINH TẾ HIỆN ĐẠI", (0, 2.4, 7.5), .26, (.14, .26, .52), t=ts[3] + 2.0); tag("HẾT TẬP 01", (0, 2.4, 6.5), 3.0, ts[3] + 3.0, (.85, .3, .2), .3); tag("Ngân hàng và hệ thống tiền tệ", (0, 2.4, 5.7), 4.2, ts[3] + 3.5, (.14, .26, .52), .2)
    m.arm_do("b", ts[1], ts[2], "present"); m.emo(ts[0], "think"); m.arm_do("l", ts[0], ts[1], "think"); n.arm_do("r", ts[0], ts[1], "point_side"); n.emo(ts[2], "joy"); [a.emo(ts[3], "joy") for a in (m, n, t_)]
    m.arm_do("b", ts[3] + .5, LEN - .2, "cheer"); t_.arm_do("b", ts[3] + .7, LEN - .2, "cheer"); n.arm_do("b", ts[3] + 1, LEN - .2, "wave")
    A.install(FPS); std_cam(4.0, 4.3, 5.0, 4.6, 12)
finish()
