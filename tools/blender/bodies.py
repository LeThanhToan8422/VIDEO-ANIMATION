"""Hoạ tiết áo VẼ PHẲNG lên thân (như bản gốc: cổ áo, cà vạt, túi có viền mảnh, cúc, thắt lưng) — chạy bằng Python thường có PIL.
Ảnh RGBA 512²; toạ độ theo đơn vị D (đường kính đầu), gốc ở tâm thân, z lên trên. Khớp mat_toon(tex=…, uvscale=1/(tl_m*1.2))."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "output/rig2/sub3d/bodies"; OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(Path(__file__).resolve().parent))
PR_TL = 1.3; S = 1024; K = 1 / (PR_TL * 1.2); INK = (24, 20, 22, 255)
CREAM, WHITE, GOLD = (246, 240, 218, 255), (250, 250, 252, 255), (236, 196, 64, 255)
BELT = {"belt": (10, 9, 10), "belt_g": (9, 9, 12), "belt_br": (92, 50, 22), "belt_k": (12, 10, 9), "belt_t": (112, 84, 48)}
TIE = {"tie": (12, 12, 16), "tie_r": (196, 28, 24), "tie_g": (14, 30, 20)}
NECK = .60                                                                    # z (D) của mép cổ thân so với tâm (tl/2 = .65, hơi thấp hơn)


def P(x, z): return ((x * K + .5) * S, (.5 - z * K) * S)
def poly(d, pts, fill, ink=True, w=.012): d.polygon([P(*p) for p in pts], fill=fill, outline=INK if ink else None, width=max(2, int(w * K * S)) if ink else 0)
def rect(d, x0, z0, x1, z1, fill=None, w=.012, r=.0): d.rounded_rectangle([*P(x0, z1), *P(x1, z0)], radius=int(r * K * S), fill=fill, outline=INK, width=max(2, int(w * K * S)))
def dot(d, x, z, r, fill): a = P(x, z); rr = r * K * S; d.ellipse([a[0] - rr, a[1] - rr, a[0] + rr, a[1] + rr], fill=fill, outline=INK, width=max(1, int(.006 * K * S)))


def make(key, details, vest=False):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); dts = set(details)
    if vest:                                                                    # áo gi-lê đỏ phủ nửa trên thân (div2)
        poly(d, [(-.46, NECK), (.46, NECK), (.40, -.08), (-.40, -.08)], (172, 58, 52, 255), ink=True, w=.014)
        poly(d, [(-.10, NECK), (.10, NECK), (.0, -.04)], (150, 92, 54, 255), ink=True, w=.010)
    if "lapel" in dts:                                                                          # áo vest dài: góc sơ-mi trắng + hai ve áo kẻ viền
        if "collar_w" in dts: poly(d, [(-.11, NECK + .02), (.11, NECK + .02), (0, .12)], WHITE)
        for sx in (-1, 1): d.line([P(sx * .03, NECK + .02), P(sx * .27, NECK - .12), P(sx * .21, .02), P(sx * .13, -.16)], fill=INK, width=max(3, int(.014 * K * S)), joint="curve")
    cw = WHITE if "collar_w" in dts else CREAM
    if "collar" in dts or "collar_w" in dts:                                    # hai cánh cổ áo phẳng hình tam giác sát cổ
        poly(d, [(-.03, NECK + .02), (-.22, NECK + .03), (-.13, NECK - .24)], cw); poly(d, [(.03, NECK + .02), (.22, NECK + .03), (.13, NECK - .24)], cw)
    for nm, col in TIE.items():
        if nm in dts: poly(d, [(-.045, NECK - .05), (.045, NECK - .05), (.060, -.12), (0, -.21), (-.060, -.12)], (*col, 255), w=.010)
    if "pockets" in dts:
        for sx in (-1, 1):
            x0, x1 = (.10, .31) if sx > 0 else (-.31, -.10); rect(d, x0, -.20, x1, .01, None, w=.012); d.line([P(x0, -.07), P(x1, -.07)], fill=INK, width=max(2, int(.010 * K * S)))
    if "buttons" in dts or "buttons_s" in dts or "gold_buttons" in dts:
        col = GOLD if "gold_buttons" in dts else ((230, 226, 206, 255) if "buttons" in dts else (34, 36, 54, 255))
        if "gold_buttons" in dts:
            for sx in (-1, 1):
                for z in (.32, .12, -.08): dot(d, sx * .11, z, .030, col)
        else:
            for z in (.30, .08, -.14): dot(d, 0, z, .028, col)
    for nm, col in BELT.items():
        if nm in dts:
            d.rectangle([*P(-.6, -.30), *P(.6, -.39)], fill=(*col, 255)); d.line([P(-.6, -.30), P(.6, -.30)], fill=INK, width=2); d.line([P(-.6, -.39), P(.6, -.39)], fill=INK, width=2)
            rect(d, -.065, -.415, .065, -.275, (224, 214, 170, 255), w=.010, r=.012); rect(d, -.032, -.39, .032, -.30, None, w=.008); break
    if "collar_round" in dts: d.ellipse([*P(-.26, NECK + .02), *P(.26, NECK - .15)], fill=WHITE, outline=INK, width=4)
    NS = NECK - .14                                                                              # khăn tụt xuống dưới cằm vì đầu chồng lên thân .2 D
    if "scarf_y" in dts or "scarf_r" in dts:                                                   # khăn quàng PHẲNG như gốc: cổ chữ V rộng ngang vai + đuôi khăn rủ giữa ngực, có nếp gấp
        col = (246, 200, 40, 255) if "scarf_y" in dts else (200, 32, 30, 255); dark = tuple(int(c * .72) for c in col[:3]) + (255,)
        poly(d, [(-.47, NS + .05), (.47, NS + .05), (.45, NS - .10), (.14, NS - .22), (-.14, NS - .22), (-.45, NS - .10)], col, w=.012)
        for sx in (-1, 1): d.line([P(sx * .20, NS + .04), P(sx * .27, NS - .12)], fill=dark, width=max(2, int(.010 * K * S))); d.line([P(sx * .36, NS + .03), P(sx * .39, NS - .08)], fill=dark, width=max(2, int(.008 * K * S)))
        tx_ = -.04 if "scarf_r" in dts else .0; tl_ = .62 if "scarf_y" in dts else .74
        poly(d, [(tx_ - .075, NS - .16), (tx_ + .075, NS - .16), (tx_ + .07, NS - tl_), (tx_ - .07, NS - tl_)], col, w=.012); d.line([P(tx_ - .02, NS - .24), P(tx_ - .02, NS - tl_ + .03)], fill=dark, width=max(2, int(.008 * K * S)))
        if "scarf_r" in dts:                                                                    # viền ren trắng hình vỏ sò quanh cổ
            for i in range(-4, 5): xx = i * .095; d.ellipse([*P(xx - .052, NS - .115), *P(xx + .052, NS - .205)], fill=WHITE, outline=INK, width=max(2, int(.007 * K * S)))
    p = OUT / f"{key}.png"; im.save(p); return p


def make_all():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    src = (Path(__file__).resolve().parent / "sub3d.py").read_text(encoding="utf-8"); import re, ast
    a = src.index("SPEC = {"); b = src.index("\n}\n", a) + 2; ns = {}; code = src[a:b].replace("CREAM", "(1,1,1)"); exec(code, ns); SPEC = ns["SPEC"]
    ex = {"mar2": ("collar_round",)}; return {k: str(make(k, tuple(v["details"]) + ex.get(k, ()), vest=(k == "div2"))) for k, v in SPEC.items()}


if __name__ == "__main__": print(make_all())
