"""So bảng các góc nhìn: python tools/blender/wt_turn_cmp.py -> output/wt/_turn-<nv>.jpg (hàng trên: mẫu, hàng dưới: bản dựng)."""
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
ref = Image.open(ROOT / "episodes/weird-town/ref/turnaround-sheet.png").convert("RGB")
rows = {"bob": (0, 282), "shadow": (282, 548), "grumpy": (548, 805), "beep": (805, 1024)}
tags = ["v1front", "v2q34f", "v3left", "v4back", "v5q34b", "v6right", "v7q34r"]
for n, (y0, y1) in rows.items():
    r = ref.crop((195, y0, 1210, y1)); r = r.resize((1400, int(r.height * 1400 / r.width)))
    ims = [Image.open(ROOT / f"output/wt/{n}-{t}.png").convert("RGB").crop((120, 60, 520, 840)) for t in tags]
    h = r.height; ims = [i.resize((200, int(200 * i.height / i.width))) for i in ims]
    mh = max(i.height for i in ims); s = Image.new("RGB", (1400, h + mh), "white"); s.paste(r, (0, 0))
    for k, i in enumerate(ims): s.paste(i, (k * 200, h))
    s.save(ROOT / f"output/wt/_turn-{n}.jpg", quality=88)
