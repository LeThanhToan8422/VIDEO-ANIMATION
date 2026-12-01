"""Cắt chi tiết từ ảnh mẫu của người dùng (assets/weird-town/*.png) thành texture dán lên khối 3D của thị trấn → episodes/weird-town/tex-town/.
Toạ độ là pixel của ảnh gốc (police.png 1536×1024; ô trái-trên ≈ 835×505)."""
from PIL import Image, ImageDraw
from pathlib import Path
R = Path("D:/Projects/VIDEOS-2D-ANIMATION"); O = R / "episodes/weird-town/tex-town"; O.mkdir(parents=True, exist_ok=True)
pol = Image.open(R / "assets/weird-town/police.png").convert("RGB")


def crop(im, box, name, size=None):
    c = im.crop(box)
    if size: c = c.resize(size, Image.LANCZOS)
    c.save(O / name); return c


# khiên: cắt theo đa giác (giống shield_shape) để nền trời trong suốt
bx = (417, 68, 531, 194); sh = pol.crop(bx).convert("RGBA"); w, h = sh.size
right = [(1.0, .86), (1.0, -.05), (.93, -.46), (.72, -.82), (.38, -1.02), (0, -1.12)]
pts = [(0, .98)] + right + [(-x, y) for x, y in reversed(right[:-1])] + [(-1.0, .86)]
poly = [((x + 1) / 2 * w, (1 - (y + 1.12) / 2.10) * h) for x, y in pts]
m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).polygon(poly, fill=255); sh.putalpha(m); sh.save(O / "police-shield.png")
crop(pol, (414, 182, 593, 246), "police-plaque.png")
crop(pol, (627, 168, 673, 236), "police-window.png")
crop(pol, (447, 282, 561, 393), "police-door.png")
crop(pol, (419, 290, 444, 334), "police-lantern.png")
print(sorted(p.name for p in O.iterdir()))

# ---- Crazy Shop (crazy-shop.png 1672x941)
shop = Image.open(R / "assets/weird-town/crazy-shop.png").convert("RGB")
crop(shop, (520, 310, 643, 464), "shop-door.png"); crop(shop, (355, 303, 453, 416), "shop-window.png"); crop(shop, (650, 370, 746, 482), "shop-sale.png"); crop(shop, (449, 388, 502, 470), "shop-postbox.png"); crop(shop, (464, 326, 494, 371), "shop-lantern.png")
ap = shop.crop((392, 84, 616, 226)).convert("RGBA"); px = ap.load()
for yy in range(ap.size[1]):
    for xx in range(ap.size[0]):
        r, g, b, a = px[xx, yy]
        if b > r + 25 and b > 120: px[xx, yy] = (r, g, b, 0)
ap.save(O / "shop-sign.png")


# ---- vật rời (xe, đèn, trụ nước, cọc, ghế, bụi, cây): cắt nền bằng GrabCut → PNG trong suốt (tấm dán hướng máy quay)
import numpy as np, cv2


def cutout(src, box, name, margin=4, iters=6):
    arr = np.array(src.convert("RGB"))[:, :, ::-1].copy(); x0, y0, x1, y1 = box; sub = arr[y0:y1, x0:x1].copy(); h, w = sub.shape[:2]
    mask = np.zeros((h, w), np.uint8); rect = (margin, margin, w - 2 * margin, h - 2 * margin); bg = np.zeros((1, 65)); fg = np.zeros((1, 65))
    cv2.grabCut(sub, mask, rect, bg, fg, iters, cv2.GC_INIT_WITH_RECT)
    m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); m = cv2.GaussianBlur(m, (3, 3), 0)
    rgba = np.dstack([sub[:, :, ::-1], m]); Image.fromarray(rgba).save(O / name); return rgba.shape


for nm, bx in (("car", (15, 340, 315, 470)), ("cones-l", (325, 385, 400, 443)), ("hydrant-r", (715, 382, 812, 448)), ("lamp-r", (740, 212, 785, 445)), ("lamp-l", (150, 230, 190, 345)),
               ("bench", (652, 385, 710, 430)), ("bushes-l", (225, 352, 435, 415)), ("bushes-r", (617, 322, 720, 390)), ("tree-r", (692, 100, 835, 350)), ("tree-l", (87, 232, 187, 345))):
    print(nm, cutout(pol, bx, "police-" + nm + ".png"))
