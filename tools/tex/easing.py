"""Hàm easing dùng chung (u trong [0,1] → [0,1], có thể vượt nhẹ với back/elastic)."""
import math

def clamp(u): return 0.0 if u < 0 else 1.0 if u > 1 else u
def linear(u): return clamp(u)
def in_quad(u): u = clamp(u); return u * u
def out_quad(u): u = clamp(u); return 1 - (1 - u) ** 2
def in_out_quad(u): u = clamp(u); return 2 * u * u if u < .5 else 1 - (-2 * u + 2) ** 2 / 2
def in_cubic(u): u = clamp(u); return u ** 3
def out_cubic(u): u = clamp(u); return 1 - (1 - u) ** 3
def in_out_cubic(u): u = clamp(u); return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2
def smoothstep(u): u = clamp(u); return u * u * (3 - 2 * u)
def out_back(u, s=1.70158): u = clamp(u); return 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2
def in_back(u, s=1.70158): u = clamp(u); return (s + 1) * u ** 3 - s * u * u
def out_elastic(u):
    u = clamp(u)
    return u if u in (0, 1) else 2 ** (-10 * u) * math.sin((u * 10 - .75) * (2 * math.pi) / 3) + 1
def out_bounce(u):
    u = clamp(u); n, d = 7.5625, 2.75
    if u < 1 / d: return n * u * u
    if u < 2 / d: u -= 1.5 / d; return n * u * u + .75
    if u < 2.5 / d: u -= 2.25 / d; return n * u * u + .9375
    u -= 2.625 / d; return n * u * u + .984375

def bezier(x1, y1, x2, y2):
    """cubic-bezier kiểu CSS"""
    def f(u):
        u = clamp(u); lo, hi = 0.0, 1.0
        for _ in range(24):
            t = (lo + hi) / 2; x = 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t * t * x2 + t ** 3
            if x < u: lo = t
            else: hi = t
        t = (lo + hi) / 2; return 3 * (1 - t) ** 2 * t * y1 + 3 * (1 - t) * t * t * y2 + t ** 3
    return f

EASE = {k: v for k, v in globals().items() if callable(v) and not k.startswith('_') and k not in ('clamp', 'bezier')}
def ease(name, u):
    return EASE.get(name, linear)(u)
