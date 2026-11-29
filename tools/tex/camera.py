"""Camera preset: trả (zoom, pan_x, pan_y, rot, shake) theo thời gian trong cảnh. pan là tỉ lệ nửa khung (−1..1); shake tính theo px ở 1920 rộng.
Dùng: {"camera":{"preset":"slow_push_in","amount":0.08,"focus":[0.35,0.55]}}   (focus = điểm zoom hướng vào, tỉ lệ khung)"""
import math, random
from .easing import ease


def _ret(zoom=1.0, px=0.0, py=0.0, rot=0.0, shake=0.0): return dict(zoom=zoom, px=px, py=py, rot=rot, shake=shake)

def static(t, dur, a, o): return _ret()
def slow_push_in(t, dur, a, o): return _ret(1 + (a or .08) * ease('in_out_quad', t / max(dur, 1e-6)))
def slow_pull_out(t, dur, a, o): return _ret(1 + (a or .08) * (1 - ease('in_out_quad', t / max(dur, 1e-6))))
def pan_left(t, dur, a, o): return _ret(1.08, px=(a or .12) * (.5 - t / max(dur, 1e-6)) * -2)
def pan_right(t, dur, a, o): return _ret(1.08, px=(a or .12) * (t / max(dur, 1e-6) - .5) * -2)
def follow(t, dur, a, o): return _ret(1.06, px=o.get('follow_x', 0.0) * (a or .5))
def quick_zoom(t, dur, a, o): return _ret(1 + (a or .22) * ease('out_cubic', t / .22))
def reaction_zoom(t, dur, a, o): return _ret(1 + (a or .16) * ease('out_back', t / .3) , rot=1.2 * math.sin(t * 40) * max(0, 1 - t / .4))
def impact_shake(t, dur, a, o): return _ret(1.0, shake=(a or 16) * math.exp(-t * 6))
def comedic_shake(t, dur, a, o): return _ret(1 + .04 * min(1, t / .2), shake=(a or 8) * (1 if t < .6 else math.exp(-(t - .6) * 8)), rot=1.5 * math.sin(t * 50))

PRESETS = {'static': static, 'slow_push_in': slow_push_in, 'slow_pull_out': slow_pull_out, 'pan_left': pan_left, 'pan_right': pan_right, 'follow': follow,
           'quick_zoom': quick_zoom, 'reaction_zoom': reaction_zoom, 'impact_shake': impact_shake, 'comedic_shake': comedic_shake}


def sample(cam, t, dur):
    """cam = {"preset":..., "amount":..., "focus":[fx,fy], "keys":[{"t":..,"preset":..,"amount":..}]}; keys cho phép đổi preset giữa cảnh (t tính từ đầu cảnh)."""
    cam = cam or {}; p, a, t0 = cam.get('preset', 'static'), cam.get('amount'), 0.0
    for k in sorted(cam.get('keys', []), key=lambda k: k['t']):
        if t >= k['t']: p, a, t0 = k.get('preset', p), k.get('amount', a), k['t']
    r = PRESETS.get(p, static)(t - t0, max(dur - t0, 1e-6), a, cam)
    r['focus'] = tuple(cam.get('focus', (.4, .55))); return r


def apply(img, cam, k, rng, fill=(253, 250, 240, 255)):
    """cắt/phóng ảnh canvas theo camera (điểm focus đứng yên khi zoom); shake dịch ngẫu nhiên; trả ảnh cùng kích thước."""
    from PIL import Image
    W, H = img.size; z = max(1.0, cam['zoom']); fx, fy = cam['focus']
    if z <= 1.0001 and abs(cam['px']) < 1e-4 and abs(cam['py']) < 1e-4 and not cam['shake'] and not cam['rot']: return img
    cw, ch = W / z, H / z; sh = cam['shake'] * k
    x0 = fx * W - fx * cw + cam['px'] * W * .25 + (rng.uniform(-sh, sh) if sh else 0); y0 = fy * H - fy * ch + cam['py'] * H * .25 + (rng.uniform(-sh, sh) if sh else 0)
    x0 = min(max(x0, -W * .04), W - cw + W * .04); y0 = min(max(y0, -H * .04), H - ch + H * .04)
    out = img.transform((W, H), Image.AFFINE, (cw / W, 0, x0, 0, ch / H, y0), Image.BILINEAR, fillcolor=fill)
    if cam['rot']: out = out.rotate(cam['rot'], resample=Image.BILINEAR, center=(W / 2, H / 2), fillcolor=fill)
    return out
