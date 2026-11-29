"""Thư viện HÀNH ĐỘNG dạng dữ liệu: mỗi hành động = các PHA (lấy đà → ... → hồi phục) với đường cong easing, trả về biến đổi cho sprite.
Tham số biến đổi: dx, dy (px ở độ phân giải 1920×1080, + xuống), sx, sy (co giãn quanh chân), rot (độ), shake (px), smear (0..1).
Hành động vòng lặp (loop=True) dùng thời gian tuyệt đối; hành động một lần dùng lt/dur rồi giữ ở tư thế cuối.
Gắn thêm sự kiện hiệu ứng: events = [(u, 'tên hiệu ứng', {tuỳ chọn})] — u theo tiến độ hành động; scene.py phát ra tại thời điểm đó."""
import math
from .easing import ease, out_back, smoothstep

NEUTRAL = dict(dx=0.0, dy=0.0, sx=1.0, sy=1.0, rot=0.0, shake=0.0, smear=0.0)


def keys(frames):
    """frames: [(u, {param: value}, easing)] sắp theo u; nội suy các tham số giữa hai khung chính (khung đầu mặc định NEUTRAL)."""
    def f(u):
        u = max(0.0, min(1.0, u)); out = dict(NEUTRAL); prev_u, prev = 0.0, dict(NEUTRAL)
        for ku, vals, ez in frames:
            cur = {**prev, **vals}
            if u <= ku:
                w = ease(ez, (u - prev_u) / max(1e-9, ku - prev_u)); out = {k: prev[k] + (cur[k] - prev[k]) * w for k in NEUTRAL}; return out
            prev_u, prev = ku, cur
        return {k: prev[k] for k in NEUTRAL}
    return f


def _idle(t, **p):
    b = .5 - .5 * math.cos(2 * math.pi * t / 3.2)
    return {**NEUTRAL, 'sy': 1 + .012 * b, 'sx': 1 - .006 * b, 'rot': .5 * math.sin(2 * math.pi * t / 5.1), 'dx': 2 * math.sin(2 * math.pi * t / 6.3)}

def _talk(t, **p):
    amp = p.get('amp', 1.0); b = .5 - .5 * math.cos(2 * math.pi * 3.2 * t)
    return {**NEUTRAL, 'sy': 1 + .026 * b * amp, 'sx': 1 - .01 * b * amp, 'rot': 1.2 * amp * math.sin(2 * math.pi * 1.3 * t), 'dx': 4 * amp * math.sin(2 * math.pi * .9 * t)}

def _laugh(t, **p):
    b = abs(math.sin(2 * math.pi * 4.2 * t)); return {**NEUTRAL, 'dy': -14 * b, 'sy': 1 + .04 * b, 'sx': 1 - .02 * b, 'rot': 3 * math.sin(2 * math.pi * 2.1 * t)}

def _tremble(t, **p):
    a = p.get('amp', 1.0); return {**NEUTRAL, 'dx': 6 * a * math.sin(t * 95), 'rot': .8 * a * math.sin(t * 71), 'sy': 1 + .008 * math.sin(t * 40)}

def _cry(t, **p):
    return {**NEUTRAL, 'dy': 6 * abs(math.sin(2 * math.pi * 2.4 * t)), 'sy': 1 - .015 * abs(math.sin(2 * math.pi * 2.4 * t)), 'rot': 1.5 * math.sin(2 * math.pi * 1.2 * t)}

def _walk(t, **p):   # đi kiểu cắt: nhún + nghiêng luân phiên + trượt ngang đều (không cử động chân)
    sp = p.get('speed', 2.0); ph = 2 * math.pi * sp * t
    return {**NEUTRAL, 'dy': -16 * abs(math.sin(ph)), 'rot': 4 * math.sin(ph), 'sy': 1 + .03 * abs(math.sin(ph + .4)), 'sx': 1 - .015 * abs(math.sin(ph + .4)), 'smear': .0}

def _run(t, **p):
    sp = p.get('speed', 3.2); ph = 2 * math.pi * sp * t
    return {**NEUTRAL, 'dy': -30 * abs(math.sin(ph)), 'rot': 9 + 4 * math.sin(ph), 'sy': 1 + .05 * abs(math.sin(ph + .4)), 'sx': 1 - .02 * abs(math.sin(ph + .4)), 'smear': .5}

LOOPS = {'idle': _idle, 'talk': _talk, 'laugh': _laugh, 'tremble': _tremble, 'cry': _cry, 'walk': _walk, 'run': _run}

# ---- hành động một lần: (thời lượng mặc định giây, hàm tiến độ u→biến đổi, sự kiện hiệu ứng)
ONCE = {
    'pop_in': (0.45, keys([(.35, dict(sy=1.12, sx=.9), 'out_quad'), (.7, dict(sy=.94, sx=1.05), 'in_out_quad'), (1.0, dict(), 'out_back')]), []),
    'surprise': (0.7, keys([(.12, dict(sy=1.12, sx=.92, dy=-18, rot=-4), 'out_quad'), (.3, dict(sy=1.1, sx=.94, dy=-14, rot=-5, dx=-14), 'linear'),
                            (1.0, dict(dx=-10, rot=-2), 'out_cubic')]), [(0.0, 'shock_lines', {'at': 'head', 'dur': .6}), (0.05, 'exclaim', {'at': 'head', 'dy': -140, 'dur': .8})]),
    'draw_gun': (0.28, keys([(.5, dict(rot=-4, dx=-10, sy=.97), 'out_quad'), (1.0, dict(rot=3, dx=12, sx=1.05), 'in_cubic')]), []),
    'recoil': (0.9, keys([(.13, dict(dx=26, rot=4, shake=14), 'out_quad'), (1.0, dict(dx=0, rot=0, shake=0), 'out_cubic')]), [(0.0, 'muzzle_flash', {'at': 'muzzle', 'dur': .16}), (0.0, 'smoke', {'at': 'muzzle', 'dur': .8, 'delay': .1})]),
    'jump': (0.9, keys([(.12, dict(sy=.88, sx=1.1, dy=0), 'out_quad'), (.45, dict(sy=1.1, sx=.94, dy=-150), 'out_cubic'), (.75, dict(sy=1.03, sx=.98, dy=-150), 'linear'),
                        (.9, dict(sy=1.0, sx=1.0, dy=0), 'in_cubic'), (1.0, dict(sy=.9, sx=1.08, dy=0), 'out_quad')]), [(.1, 'speed_lines', {'at': 'chest', 'dur': .6}), (.9, 'dust', {'at': 'feet', 'dur': .6})]),
    'fall': (1.0, keys([(.2, dict(rot=-10, dy=-90), 'out_quad'), (.28, dict(rot=0, dy=0, sy=.88, sx=1.1, shake=18), 'in_cubic'), (.5, dict(sy=1.0, sx=1.0, shake=0), 'out_elastic'), (1.0, dict(), 'linear')]),
             [(.27, 'dust', {'at': 'feet', 'dur': .8}), (.3, 'stars', {'at': 'head', 'dur': 1.6, 'dy': -90})]),
    'nod': (0.5, keys([(.3, dict(dy=10, rot=-2, sy=.98), 'out_quad'), (.6, dict(dy=-3, rot=1), 'in_out_quad'), (1.0, dict(), 'out_quad')]), []),
    'shake_head': (0.6, keys([(.2, dict(rot=3), 'out_quad'), (.5, dict(rot=-3), 'in_out_quad'), (.8, dict(rot=2), 'in_out_quad'), (1.0, dict(), 'out_quad')]), []),
    'shrug': (0.6, keys([(.35, dict(dy=-10, sy=1.02, rot=2), 'out_quad'), (1.0, dict(), 'out_back')]), []),
    'punch_in': (0.4, keys([(.4, dict(sy=1.18, sx=.9, dy=-20), 'out_cubic'), (1.0, dict(), 'out_back')]), [(.4, 'impact', {'at': 'chest', 'dur': .3})]),
    'slide_smear': (0.25, keys([(1.0, dict(smear=1.0), 'out_quad')]), []),
}


# idle theo cảm xúc: cảm xúc mạnh thì 'đứng yên' vẫn rung/cười nhẹ (không phải đứng đơ)
EMOTION_IDLE = {'gian': ('tremble', {'amp': .35}), 'so': ('tremble', {'amp': .55}), 'cuoi': ('laugh', {}), 'buon': ('cry', {}), 'boi-roi': ('tremble', {'amp': .15})}


def sample(name, lt, dur=None, **params):
    """trả (biến đổi, danh sách sự kiện [(thời điểm giây tương đối, effect, opts)])"""
    if name in LOOPS: return LOOPS[name](lt, **params), []
    if name in ONCE:
        d0, f, ev = ONCE[name]; d = dur or d0
        return f(lt / d), [(u * d, t, o) for u, t, o in ev]
    return dict(NEUTRAL), []


def events_of(name, dur=None):
    if name in ONCE:
        d0, f, ev = ONCE[name]; d = dur or d0; return [(u * d, t, o) for u, t, o in ev]
    return []
