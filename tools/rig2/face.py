"""Mặt vẽ bằng code lên thân MẶT TRỐNG (bản 2, tinh hơn): mắt tròn có lòng trắng + đồng tử + điểm sáng, mí mắt (chớp, buồn ngủ, giận cắt mí), lông mày theo cảm xúc, KÍNH (mắt nằm trong mắt kính),
miệng theo hình thật (closed/ah/eh/ee/oh/oo/ss từ viseme.py) có răng/lưỡi, nước mắt, mồ hôi, ria, QUAY MẶT (turn -1..1 dịch cả khuôn mặt trên mặt cầu), nghiêng đầu.
    h = find_head(body_rgba)                       # (cx, cy, r) theo px ảnh
    img = draw(body_rgba, h, emo='scared', mouth=('ah', .8), look=(.3, 0), blink=0.0, style=dict(glasses=True), tilt=0, turn=.2, lids=0.0)"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
BLACK = (24, 20, 22, 255); SKIN = (253, 246, 232, 255)


def find_head(body, region=(0, .7), skin=False):
    """Dò quả cầu đầu màu kem (hoặc da nếu skin=True): thành phần liên thông lớn nhất ở phần trên ảnh -> (cx, cy, r)."""
    a = np.asarray(body.convert("RGBA")); h, w = a.shape[:2]; r, g, b, al = (a[..., i].astype(int) for i in range(4))
    cream = (al > 200) & (r > (190 if skin else 205)) & (g > (160 if skin else 190)) & (b > (130 if skin else 160)) & (r - b < (95 if skin else 70))
    y0, y1 = int(h * region[0]), int(h * region[1]); m = np.zeros_like(cream); m[y0:y1] = cream[y0:y1]
    m = ndi.binary_opening(m, iterations=2); lab, n = ndi.label(m)
    if n == 0: return (w * .5, h * .3, w * .3)
    sizes = ndi.sum(m, lab, range(1, n + 1)); k = 1 + int(np.argmax(sizes)); ys, xs = np.where(lab == k)
    return ((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, ((xs.max() - xs.min()) + (ys.max() - ys.min())) / 4)


EMO = {  # độ cao lông mày (so r), góc (độ; + là đầu trong hạ = giận), khoé miệng (+ cười, - mếu), mí trên (0 mở..1 nhắm), cắt mí giận
    "neutral": (-.36, 0, 0.0, .0, 0), "worry": (-.40, -18, -.25, .0, 0), "sad": (-.36, -22, -.40, .18, 0), "angry": (-.31, 20, -.15, .12, 1), "scared": (-.46, -14, -.2, -.15, 0), "serious": (-.34, 7, -.05, .05, 0),
    "happy": (-.38, -4, .40, .20, 0), "hope": (-.41, -9, .22, .0, 0), "tired": (-.30, -9, -.2, .42, 0), "shock": (-.48, 0, 0.0, -.25, 0), "grit": (-.30, 22, -.1, .15, 1), "squint": (-.33, 16, -.1, .0, 0), "laugh": (-.40, -6, .4, .0, 0),
}


def draw(body, head, emo="neutral", mouth=("closed", 0.0), look=(0.0, 0.0), blink=0.0, style=None, tilt=0.0, turn=0.0, lids=0.0):
    st = dict(eye="ring", glasses=False, eye_r=.15, eye_gap=.34, eye_y=-.03, mouth_y=.46, lw=.04, cheek=None, mouth_col=None, mustache=False, glasses_r=.235, pupil=.46); st.update(style or {})
    K = 3; im = body.convert("RGBA"); w, h = im.size; big = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    cx, cy, r = head[0] * K, head[1] * K, head[2] * K; lw = max(2, int(r * st["lw"])); bh, ba, mc, lid0, cut = EMO.get(emo, EMO["neutral"])
    tx = float(np.clip(turn, -1, 1)) * r * .34; gx = np.cos(np.clip(turn, -1, 1) * .9)                    # quay mặt: dịch + co khoảng cách hai mắt
    ex = r * st["eye_gap"] * gx; ey = cy + r * st["eye_y"]; ER = r * st["eye_r"]; lid = float(np.clip(max(lid0, lids), -.3, 1.0)); lid = 1.0 if blink > .5 else lid
    if st.get("hair"):                                                                                               # tóc VẼ LÊN mặt: đường chân tóc răng cưa / dải tối dưới vành mũ / lưỡi liềm bên mặt
        hs, hcol = st["hair"]; hcol = (*hcol, 255); hm = Image.new("L", big.size, 0); dh = ImageDraw.Draw(hm); edge = None
        if hs == "jag":                                                                                              # mar3: tóc phủ đỉnh, mép răng cưa NGẪU NHIÊN (cao thấp, nhọn tù khác nhau) ngang trán rồi xuống bên phải
            rs = np.random.RandomState(11); pts = [(cx - r * 1.2, cy - r * .18)]; xs = np.linspace(-.95, .58, 11)
            for i, xx in enumerate(xs): pts.append((cx + tx + xx * r, cy - r * ((.66 + rs.uniform(-.04, .06)) if i % 2 == 0 else (.36 + rs.uniform(-.08, .08))) + (0.0 if xx < 0 else r * .06)))
            for i, yy in enumerate(np.linspace(-.22, .48, 8)): pts.append((cx + tx + r * ((.84 if i % 2 == 0 else .58) + rs.uniform(-.04, .05)) + r * .12, cy + r * yy))
            pts += [(cx + r * 1.3, cy + r * .6), (cx + r * 1.3, cy - r * 1.3), (cx - r * 1.3, cy - r * 1.3)]; dh.polygon(pts, fill=255); edge = pts[:-3]
        elif hs == "band":                                                                                           # capt: dải tóc tối ngang trán dưới vành mũ + lưỡi liềm bên phải
            dh.rectangle([cx - r * 1.3, cy - r * 1.3, cx + r * 1.3, cy - r * .62], fill=255); dh.ellipse([cx + tx + r * .80, cy - r * .95, cx + tx + r * 1.45, cy + r * .55], fill=255)
        elif hs == "side":                                                                                           # rb: lưỡi liềm tóc bên phải (và mảnh bên trái)
            dh.ellipse([cx + tx + r * .66, cy - r * .9, cx + tx + r * 1.5, cy + r * .75], fill=255); dh.ellipse([cx + tx - r * 1.25, cy - r * .7, cx + tx - r * .86, cy + r * .45], fill=255)
        cm = Image.new("L", big.size, 0); ImageDraw.Draw(cm).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        big.paste(Image.new("RGBA", big.size, hcol), (0, 0), Image.fromarray(np.minimum(np.asarray(hm), np.asarray(cm)))); d = ImageDraw.Draw(big)
        if edge: d.line(edge, fill=BLACK, width=max(2, lw // 2), joint="curve")
        if hs == "curl": pass
    if st.get("curl"):                                                                                               # off: một lọn xoăn nhỏ hình V trên đỉnh đầu hói
        d.line([(cx - r * .02, cy - r * .70), (cx + r * .22, cy - r * .86), (cx + r * .50, cy - r * .66)], fill=BLACK, width=max(2, lw // 2 + 1), joint="curve")
    if st.get("beard"):                                                                                              # râu đen phủ nửa dưới mặt (vẽ trên da, dưới mắt/miệng)
        bm = Image.new("L", big.size, 0); ImageDraw.Draw(bm).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        bb = Image.new("L", big.size, 0); db = ImageDraw.Draw(bb); db.ellipse([cx + tx - r * 1.05, cy + r * .24, cx + tx + r * 1.05, cy + r * 1.7], fill=255)
        db.ellipse([cx + tx - r * .92, cy + r * .10, cx + tx - r * .25, cy + r * .55], fill=255); db.ellipse([cx + tx + r * .25, cy + r * .10, cx + tx + r * .92, cy + r * .55], fill=255)
        bm = Image.fromarray(np.minimum(np.asarray(bm), np.asarray(bb))); big.paste(Image.new("RGBA", big.size, (22, 18, 20, 255)), (0, 0), bm); d = ImageDraw.Draw(big)
    chev = emo in ("squint", "laugh")
    for side in (-1, 1):
        x = cx + tx + side * ex; lx, ly = look[0] * ER * .45, look[1] * ER * .4
        if chev:                                                                                                     # mắt nhắm tít/cười: hai dấu > <
            sx = side; d.line([(x + sx * ER * 1.0, ey - ER * .8), (x - sx * ER * .7, ey), (x + sx * ER * 1.0, ey + ER * .8)], fill=BLACK, width=lw + 3, joint="curve")
        else:
            if st.get("dot"): d.ellipse([x - ER * .62, ey - ER * .62, x + ER * .62, ey + ER * .62], fill=BLACK)            # mắt chấm đen (không lòng trắng)
            else: d.ellipse([x - ER, ey - ER, x + ER, ey + ER], fill=(255, 255, 255, 255), outline=BLACK, width=lw)         # lòng trắng
            if lid < .98 and not st.get("dot"):
                pr = ER * st["pupil"] * (.7 if emo in ("scared", "shock") else 1.0); px, py = x + lx, ey + ly
                d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=BLACK); d.ellipse([px - pr * .55, py - pr * .85, px - pr * .05, py - pr * .35], fill=(255, 255, 255, 255))   # điểm sáng
            top = ey - ER + 2 * ER * np.clip(lid, 0, 1)                                                                  # mí trên che xuống
            if lid > .02:
                a = np.radians(ba * (-side) * .6 * (1 if cut else 0)); pts = [(x - ER * 1.05, top - 8 * K), (x + ER * 1.05, top - 8 * K), (x + ER * 1.05, top + np.sin(a) * ER * 1.0), (x - ER * 1.05, top - np.sin(a) * ER * 1.0)]
                tmp = Image.new("L", big.size, 0); ImageDraw.Draw(tmp).ellipse([x - ER + lw, ey - ER + lw, x + ER - lw, ey + ER - lw], fill=255); lidm = Image.new("L", big.size, 0); ImageDraw.Draw(lidm).polygon(pts, fill=255)
                m = np.minimum(np.asarray(tmp), np.asarray(lidm)); skin = Image.new("RGBA", big.size, SKIN); big.paste(skin, (0, 0), Image.fromarray(m)); d = ImageDraw.Draw(big)
                d.line([(pts[3][0], pts[3][1]), (pts[2][0], pts[2][1])], fill=BLACK, width=lw)
            elif cut:
                d.line([(x - ER, ey - ER * .55), (x + ER, ey - ER * (.55 - .5 * (1 if side > 0 else -1) * np.sign(ba)))], fill=BLACK, width=lw)
        a = np.radians(ba * (-side)); by = ey + r * (bh + .03) - ER * .2; ln = r * .19
        p0 = (x - np.cos(a) * ln * 1.15, by + np.sin(a) * ln * 1.15); p1 = (x + np.cos(a) * ln * 1.15, by - np.sin(a) * ln * 1.15); inner_first = side > 0           # đầu trong = đầu gần giữa mặt
        wi = (lw + 3) * st.get("brow_k", 1.0) * 1.45 * (1.45 if cut else 1.15); wo = wi * .45; ar = st.get("arch", 0.0) * ln; pa, pb = (p0, p1) if inner_first else (p1, p0)
        nx_, ny_ = -(pb[1] - pa[1]), (pb[0] - pa[0]); nl = max(1e-6, (nx_ ** 2 + ny_ ** 2) ** .5); nx_, ny_ = nx_ / nl, ny_ / nl; nx_, ny_ = (-nx_, -ny_) if ny_ > 0 else (nx_, ny_); L_, R_ = [], []
        for k in range(11):
            u = k / 10; cxp = pa[0] + (pb[0] - pa[0]) * u + nx_ * ar * np.sin(np.pi * u); cyp = pa[1] + (pb[1] - pa[1]) * u + ny_ * ar * np.sin(np.pi * u); wd = (wi + (wo - wi) * u) / 2
            L_.append((cxp + nx_ * wd, cyp + ny_ * wd)); R_.append((cxp - nx_ * wd, cyp - ny_ * wd))
        d.polygon(L_ + R_[::-1], fill=BLACK)
        if emo in ("tired", "sad", "worry") and not chev: d.arc([x - ER, ey + ER * .55, x + ER, ey + ER * 1.55], 25, 155, fill=BLACK, width=max(2, lw // 2))   # bọng mắt
        if st["glasses"]:
            R = r * st["glasses_r"]
            if st.get('glasses_sq'): d.rounded_rectangle([x - R * 1.12, ey - R * .85, x + R * 1.12, ey + R * .85], radius=int(R * .25), outline=BLACK, width=lw + 2)
            else: d.ellipse([x - R, ey - R, x + R, ey + R], outline=BLACK, width=lw + 1)
            ox = R * (1.12 if st.get("glasses_sq") else 1.0); d.line([(x + side * ox, ey - R * .08), (cx + tx + side * r * .97, ey - r * .03)], fill=BLACK, width=lw + 1)         # gọng kính kéo ra cạnh đầu
        if False and emo == "sad" and side == 1: d.ellipse([x + ER * .2, ey + ER * 1.05, x + ER * .65, ey + ER * 1.9], fill=(150, 205, 245, 255), outline=(60, 110, 160, 255), width=max(1, lw // 2))
        if False and emo in ("scared", "shock") and side == -1: d.ellipse([x - ER * 1.6, ey - ER * 1.8, x - ER * 1.2, ey - ER * 1.0], fill=(180, 225, 250, 235))
    if st["glasses"]: R = r * st["glasses_r"]; d.line([cx + tx - ex + R, ey, cx + tx + ex - R, ey], fill=BLACK, width=lw + 1)
    shp, op = mouth; my = cy + r * st["mouth_y"]; mw = r * st.get('mouth_w', .21); MC = st["mouth_col"] or BLACK; TEETH = (252, 250, 244, 255); mo = float(np.clip(op, 0, 1)); mx = cx + tx * 1.15
    if st["mustache"]:
        mm = mw * 1.3; yy_ = my - mw * .55; d.ellipse([mx - mm, yy_ - mw * .24, mx + mm * .05, yy_ + mw * .32], fill=BLACK); d.ellipse([mx - mm * .05, yy_ - mw * .24, mx + mm, yy_ + mw * .32], fill=BLACK)
    if st.get("stubble"):
        rs = np.random.RandomState(7); dr = r * .014
        for _ in range(34):
            ang = rs.uniform(0, np.pi); rad = rs.uniform(.38, .93) * r; px = cx + tx + np.cos(ang) * rad * rs.choice([-1, 1]) * .92; py = cy + r * .30 + np.sin(ang) * rad * .62
            if (px - cx) ** 2 + (py - cy) ** 2 < (r * .93) ** 2 and abs(px - mx) > mw * .3 or py > my + mw * .9: d.ellipse([px - dr, py - dr, px + dr, py + dr], fill=(40, 36, 36, 190))
    LN = (238, 228, 218, 255) if st.get("beard") else BLACK
    if shp == "closed":
        if abs(mc) < .04: d.line([mx - mw * .75, my, mx + mw * .75, my], fill=LN, width=lw + 1)
        elif mc > 0: d.arc([mx - mw, my - mw * .6, mx + mw, my + mw * .6], 20, 160, fill=LN, width=lw + 1)
        else:
            k_ = 1.35 if mc <= -.3 else 1.0; d.arc([mx - mw * k_, my - mw * .1, mx + mw * k_, my + mw * 1.2 * k_], 200, 340, fill=LN, width=lw + 2)
            if mc <= -.3: d.arc([mx - mw * .55, my + mw * 1.25, mx + mw * .55, my + mw * 2.0], 205, 335, fill=LN, width=max(2, lw // 2))      # nếp cằm khi mếu
    elif shp in ("ah", "eh", "oh"):
        wmul, hmul = {"ah": (.85, 1.2), "eh": (1.05, .7), "oh": (.7, 1.0)}[shp]; hh = mw * (.25 + 1.0 * mo) * hmul; ww = mw * wmul * (.8 + .4 * mo)
        d.ellipse([mx - ww, my - hh * .35, mx + ww, my + hh], fill=MC)
        if mo > .3: d.rectangle([mx - ww * .7, my - hh * .3, mx + ww * .7, my - hh * .3 + hh * .22], fill=TEETH)
        if mo > .45: d.ellipse([mx - ww * .55, my + hh * .45, mx + ww * .55, my + hh * .95], fill=(214, 96, 104, 255))
    elif shp == "ee":
        ww = mw * 1.3; hh = mw * (.2 + .4 * mo); d.rounded_rectangle([mx - ww, my - hh * .3, mx + ww, my + hh], radius=int(hh * .5), fill=MC); d.rectangle([mx - ww * .85, my - hh * .25, mx + ww * .85, my + hh * .35], fill=TEETH)
    elif shp == "oo":
        R = mw * (.28 + .3 * mo); d.ellipse([mx - R, my - R * .8, mx + R, my + R * 1.2], fill=MC)
    elif shp == "ss":
        ww = mw * 1.15; hh = mw * (.14 + .17 * mo); d.rounded_rectangle([mx - ww, my, mx + ww, my + hh * 2.2], radius=int(hh), fill=MC); d.rectangle([mx - ww * .9, my + hh * .15, mx + ww * .9, my + hh * 1.5], fill=TEETH)
    elif shp == "grin":                                                                                              # cười nhe răng, có lưỡi
        ww = mw * 1.25; hh = mw * (.55 + .6 * mo); d.pieslice([mx - ww, my - hh * .7, mx + ww, my + hh * 1.3], 0, 180, fill=MC, outline=BLACK, width=lw)
        d.rectangle([mx - ww * .82, my - hh * .02, mx + ww * .82, my + hh * .26], fill=TEETH); d.ellipse([mx - ww * .5, my + hh * .45, mx + ww * .5, my + hh * 1.0], fill=(214, 96, 104, 255))
    elif shp == "grit":                                                                                              # nghiến răng (giận)
        ww = mw * 1.5; hh = mw * .95; d.rounded_rectangle([mx - ww, my - hh * .2, mx + ww, my + hh], radius=int(hh * .3), fill=TEETH, outline=BLACK, width=max(2, lw // 2 + 1))
        for k in range(-2, 3): d.line([mx + k * ww * .38, my - hh * .2, mx + k * ww * .38, my + hh], fill=BLACK, width=max(1, lw // 3))
        d.line([mx - ww, my + hh * .4, mx + ww, my + hh * .4], fill=BLACK, width=max(1, lw // 3))
    if st["cheek"]: R = r * .13; [d.ellipse([cx + tx + s * r * .62 - R, cy + r * .22 - R * .6, cx + tx + s * r * .62 + R, cy + r * .22 + R * .6], fill=st["cheek"]) for s in (-1, 1)]
    big = big.rotate(-tilt, resample=Image.BICUBIC, center=(cx, cy)) if tilt else big
    im.alpha_composite(big.resize((w, h), Image.LANCZOS)); return im
