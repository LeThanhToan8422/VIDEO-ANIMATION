"""Chữ trên màn hình: kiểu (DIALOGUE, NARRATION, IMPORTANT, SHOUT, WHISPER, REACTION, SFX, TITLE, SUBTITLE) × hiệu ứng vào (FADE_IN, POP_IN, BOUNCE, SLIDE_IN, TYPEWRITER, SHAKE, SCALE, WORD_HIGHLIGHT).
Font Arial Bold của Windows hỗ trợ đủ dấu tiếng Việt. Tự xuống dòng theo vùng, báo tràn khung (an toàn lề)."""
import math, random
from PIL import Image, ImageDraw, ImageFont
from .easing import ease

FONT = 'C:/Windows/Fonts/arialbd.ttf'
STYLES = {  # size ở 1080p
    'DIALOGUE': dict(size=64, fill=(255, 224, 40), stroke=(20, 14, 12), sw=7),
    'NARRATION': dict(size=52, fill=(255, 255, 255), stroke=(20, 14, 12), sw=6),
    'IMPORTANT': dict(size=72, fill=(255, 110, 60), stroke=(20, 14, 12), sw=8),
    'SHOUT': dict(size=104, fill=(255, 70, 50), stroke=(20, 14, 12), sw=10),
    'WHISPER': dict(size=44, fill=(200, 220, 255), stroke=(20, 24, 40), sw=5),
    'REACTION': dict(size=96, fill=(255, 235, 60), stroke=(20, 14, 12), sw=10),
    'SFX': dict(size=120, fill=(255, 90, 60), stroke=(255, 255, 255), sw=10),
    'TITLE': dict(size=120, fill=(255, 255, 255), stroke=(40, 25, 15), sw=12),
    'SUBTITLE': dict(size=48, fill=(255, 255, 255), stroke=(20, 14, 12), sw=5),
}
_fc = {}
def font(sz):
    sz = max(8, int(sz))
    if sz not in _fc:
        try: _fc[sz] = ImageFont.truetype(FONT, sz)
        except Exception: _fc[sz] = ImageFont.load_default()
    return _fc[sz]

def wrap(d, txt, f, maxw, sw):
    lines, cur = [], ''
    for w in txt.split():
        t2 = (cur + ' ' + w).strip()
        if d.textbbox((0, 0), t2, font=f, stroke_width=sw)[2] <= maxw: cur = t2
        else: lines.append(cur); cur = w
    lines.append(cur); return lines


def anim_params(anim, lt, dur_total, n_words, n_chars):
    """→ (alpha 0..1, scale, dx px@1080, dy px@1080, shake, chars_visible, word_index)"""
    a, sc, dx, dy, sh, ch, wi = 1.0, 1.0, 0.0, 0.0, 0.0, n_chars, -1
    if anim == 'FADE_IN': a = min(1, lt / .25)
    elif anim == 'POP_IN': u = lt / .2; sc = .6 + .4 * ease('out_back', u); a = min(1, lt / .08)
    elif anim == 'BOUNCE': sc = .5 + .5 * ease('out_bounce', lt / .45); dy = -60 * (1 - ease('out_bounce', lt / .45))
    elif anim == 'SLIDE_IN': dx = 160 * (1 - ease('out_cubic', lt / .25)); a = min(1, lt / .12)
    elif anim == 'TYPEWRITER': ch = int(n_chars * min(1, lt / max(.3, min(dur_total * .6, 1.6))))
    elif anim == 'SHAKE': sh = 8 * max(0.0, 1 - lt / .6) + 2; sc = 1 + .15 * max(0, 1 - lt / .2)
    elif anim == 'SCALE': sc = 1 + .08 * math.sin(lt * 4) + .3 * max(0, 1 - lt / .25); a = min(1, lt / .1)
    elif anim in ('WORD_HIGHLIGHT', 'CHARACTER_HIGHLIGHT'): wi = int(min(.999, lt / max(dur_total, .3)) * n_words); a = min(1, lt / .12)
    return a, sc, dx, dy, sh, ch, wi


def draw(canvas, spec, lt, dur, K, area, rng):
    """spec: {text, style, anim, area:[x0,y0,x1,y1] (tỉ lệ), align}. Vẽ lên canvas RGBA; trả bbox (px) để QC tràn khung."""
    txt = spec['text']; st = STYLES.get(spec.get('style', 'DIALOGUE'), STYLES['DIALOGUE']); anim = spec.get('anim', 'POP_IN')
    W, H = canvas.size; ar = spec.get('area') or area; x0, y0, x1, y1 = ar[0] * W, ar[1] * H, ar[2] * W, ar[3] * H
    size = st['size'] * K * spec.get('scale', 1.0); sw = max(2, int(st['sw'] * K)); f = font(size)
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    words = txt.split(); a, sc, dx, dy, sh, chars, wi = anim_params(anim, lt, dur, len(words), len(txt))
    lines = wrap(d, txt, f, x1 - x0, sw); lh = size * 1.22; total_h = lh * len(lines)
    while total_h > (y1 - y0) and size > 22 * K:   # nhỏ dần cho vừa vùng
        size *= .92; f = font(size); lines = wrap(d, txt, f, x1 - x0, sw); lh = size * 1.22; total_h = lh * len(lines)
    ty = y0 + ((y1 - y0) - total_h) / 2 + dy * K; align = spec.get('align', 'center'); shown = 0; widx = 0
    bbox = [W, H, 0, 0]
    for ln in lines:
        wln = d.textbbox((0, 0), ln, font=f, stroke_width=sw)[2]; tx = (x0 + (x1 - x0 - wln) / 2) if align == 'center' else x0
        tx += dx * K + (rng.uniform(-sh, sh) * K if sh else 0)
        if anim == 'TYPEWRITER':
            vis = max(0, min(len(ln), chars - shown)); shown += len(ln) + 1; s = ln[:vis]
            if s: d.text((tx, ty), s, font=f, fill=st['fill'] + (255,), stroke_width=sw, stroke_fill=st['stroke'] + (255,))
        elif wi >= 0:
            cx = tx
            for w in ln.split():
                hi = widx == wi; col = (255, 255, 255) if hi else st['fill']; ww = d.textbbox((0, 0), w + ' ', font=f, stroke_width=sw)[2]
                d.text((cx, ty - (6 * K if hi else 0)), w, font=f, fill=col + (255,), stroke_width=sw, stroke_fill=st['stroke'] + (255,)); cx += ww; widx += 1
        else:
            d.text((tx, ty), ln, font=f, fill=st['fill'] + (255,), stroke_width=sw, stroke_fill=st['stroke'] + (255,))
        bb = d.textbbox((tx, ty), ln, font=f, stroke_width=sw); bbox = [min(bbox[0], bb[0]), min(bbox[1], bb[1]), max(bbox[2], bb[2]), max(bbox[3], bb[3])]; ty += lh
    if sc != 1.0:
        cx, cy = (bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2; layer = layer.resize((int(W * sc), int(H * sc)), Image.BILINEAR)
        layer = layer.crop((int(cx * sc - cx), int(cy * sc - cy), int(cx * sc - cx) + W, int(cy * sc - cy) + H))
    if a < 1.0: layer.putalpha(layer.getchannel('A').point(lambda v: int(v * a)))
    canvas.alpha_composite(layer)
    return tuple(int(v) for v in bbox)
