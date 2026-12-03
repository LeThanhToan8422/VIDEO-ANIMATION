"""Chuyện Tôi Kể: dựng bộ dữ liệu huấn luyện LoRA nhân vật (SDXL) từ bảng nhân vật chuẩn của tập.
Dùng: python tools/ctk-lora-data.py [thư-mục-ra]   (mặc định output/ctk-lora/data)
Cắt từng hình nhân vật khỏi các bảng chuan/*.png (+ vài đầu cận mặt từ bieu-cam/), tăng cường (lật, co giãn, dịch), đặt lên khung 768x768 nền trắng,
ghi metadata.jsonl {file_name, text}. Mỗi nhân vật một từ khoá riêng: ctkti, ctksoi, ctkba, ctkme."""
import json, random, sys
import cv2, numpy as np
from pathlib import Path
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
NV = ROOT / "episodes/chuyen-toi-ke/ep01/nhan-vat"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "output/ctk-lora/data"
S = 768
CAP = {
 "ti": "ctkti, a cartoon boy with messy spiky brown hair, big brown eyes, red hooded cape with the hood down, beige shirt with a small black bow, dark shorts, brown boots",
 "soi": "ctksoi, a cartoon tall thin gray wolf with pointed ears with pink insides, long snout, black nose, yellow eyes, thick dark eyebrows, tuft of fur on the head, light gray chest",
 "ba": "ctkba, a cartoon plump elderly grandmother with silver hair in a bun, small round black glasses, rosy cheeks, plum purple dress",
 "me": "ctkme, a cartoon adult woman with dark brown hair in a bun, small earrings, jade green buttoned blouse, orange-brown skirt",
}
SHEETS = [("ti", "chuan/CHAR_01_TI.png"), ("soi", "chuan/CHAR_02_SOI.png"), ("ba", "chuan/CHAR_03_BA.png"), ("me", "chuan/CHAR_04_ME.png")]
HEADS = [("ti", "bieu-cam/BC_TI_22.png"), ("soi", "bieu-cam/BC_SOI_21.png"), ("soi", "bieu-cam/BC_SOI_22.png"), ("ba", "bieu-cam/BC_BA_22.png")]

def figures(path, min_area=6000, dil=25, head=False):
    im = cv2.imread(str(path)); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    mask = (g < 235).astype(np.uint8)
    mask = cv2.dilate(mask, np.ones((dil, dil), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < min_area * 4 or w < 60 or h < 80: continue
        if head and (h > 1.45 * w or w > 0.45 * im.shape[1]): continue  # bỏ ô gộp nhiều đầu
        out.append((x, y, w, h))
    out.sort()
    return im, out

def paste(fig, rng, scale_rng=(0.8, 1.0), flip=False):
    im = Image.fromarray(cv2.cvtColor(fig, cv2.COLOR_BGR2RGB))
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    k = rng.uniform(*scale_rng) * S / max(im.size); im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    cv = Image.new("RGB", (S, S), "white")
    x = (S - im.width) // 2 + rng.randint(-int(S * .08), int(S * .08)); y = (S - im.height) // 2 + rng.randint(-int(S * .05), int(S * .05))
    cv.paste(im, (x, y)); return cv

def main():
    rng = random.Random(7); img_dir = OUT; img_dir.mkdir(parents=True, exist_ok=True)
    for f in img_dir.glob("*"): f.unlink()
    meta = []; count = {}
    def add(key, img, tail):
        count[key] = count.get(key, 0) + 1; fn = f"{key}_{count[key]:03d}.png"; img.save(img_dir / fn)
        meta.append({"file_name": fn, "text": f"{CAP[key]}, {tail}, plain white background, 2d cartoon illustration"})
    for key, rel in SHEETS:
        im, boxes = figures(NV / rel); print(key, len(boxes), "hình")
        for (x, y, w, h) in boxes:
            pad = 18; fig = im[max(0, y - pad):y + h + pad, max(0, x - pad):x + w + pad]
            for v in range(5):
                add(key, paste(fig, rng, flip=bool(v % 2)), "full body character sheet pose")
            hd = fig[: int(fig.shape[0] * {'ti': .5, 'soi': .42, 'ba': .45, 'me': .42}[key])]  # đầu + vai
            if key != "soi" or True:
                for v in range(2): add(key, paste(hd, rng, (0.7, 0.95), flip=bool(v)), "close-up of the head and face")
    for key, rel in HEADS:
        im, boxes = figures(NV / rel, min_area=2500, dil=7, head=True); print(key, rel, len(boxes), "đầu")
        for (x, y, w, h) in boxes:
            pad = 14; fig = im[max(0, y - pad):y + h + pad, max(0, x - pad):x + w + pad]
            for v in range(2): add(key, paste(fig, rng, (0.7, 0.95), flip=bool(v)), "close-up of the head with an expressive face")
    with open(img_dir / "metadata.jsonl", "w", encoding="utf-8") as f:
        for m in meta: f.write(json.dumps(m, ensure_ascii=False) + "\n")
    print("tổng", len(meta), "ảnh", count, "->", img_dir)

if __name__ == "__main__": main()
