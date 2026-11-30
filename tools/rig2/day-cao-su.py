"""Nhân vật thân đậu + tay chân là dây cao su đen mảnh (kiểu ảnh mẫu của người dùng).
Thân/đầu: ảnh liền (FLUX). Tay/chân: đường cong vẽ bằng code, tự uốn cong (độ dài giữ nguyên, kéo xa thì căng thẳng), bàn tay/bàn chân
đi theo mục tiêu qua lò xo nên có độ nảy, trễ như dây thun.

  python tools/rig2/day-cao-su.py <than.png> [thư mục ra]
"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

INK = (58, 34, 36, 255)  # nâu đen như ảnh mẫu


class Spring:
    def __init__(self, p, k=260.0, c=17.0):
        self.p = np.array(p, float); self.v = np.zeros(2); self.k, self.c = k, c

    def step(self, target, dt=1 / 24, sub=6):
        h = dt / sub
        for _ in range(sub):
            a = self.k * (np.array(target, float) - self.p) - self.c * self.v
            self.v += a * h; self.p += self.v * h
        return self.p.copy()


def rubber(S, H, L0, side=1, wob=0.0, t=0.0, n=40, stiff=1.0):
    """Đường cong từ vai S tới tay H, dài ~L0. Gần hơn L0 thì phồng cong về phía 'side' (±1); xa hơn thì căng thẳng."""
    S = np.array(S, float); H = np.array(H, float)
    d = np.linalg.norm(H - S)
    dirv = (H - S) / max(d, 1e-6); nrm = np.array([-dirv[1], dirv[0]]) * side
    h = math.sqrt(max(0.0, 3 / 8 * d * (L0 - d))) if d < L0 else 0.0
    h = min(h * stiff, L0 * 0.6)
    ctrl = (S + H) / 2 + nrm * h * 2.0 * 0.5 * 2  # đỉnh Bézier bậc 2 cách chord h => control cách 2h
    ctrl = (S + H) / 2 + nrm * 2 * h
    u = np.linspace(0, 1, n)[:, None]
    pts = (1 - u) ** 2 * S + 2 * (1 - u) * u * ctrl + u ** 2 * H
    if wob:  # gợn nhẹ như dây thun rung
        pts = pts + nrm * (np.sin(u * math.pi * 2 + t * 14) * u * (1 - u) * 4 * wob)
    return pts


def stroke(draw, pts, w, K, color=INK):
    P = [tuple(map(float, p * K)) for p in pts]
    draw.line(P, fill=color, width=int(w * K), joint="curve")
    r = w * K / 2
    for p in (P[0], P[-1]):
        draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)


class Char:
    """body: PIL RGBA. Neo (điểm gắn) tính theo tỉ lệ khung ảnh thân."""
    def __init__(self, body, shoulder_y=0.60, shoulder_x=0.10, hip_x=0.2, line_w=11, arm_len=None, leg_len=None):
        self.body = body.convert("RGBA"); bw, bh = body.size
        self.bw, self.bh = bw, bh
        self.w = line_w
        self.anch = {"arm_l": (bw * shoulder_x, bh * shoulder_y), "arm_r": (bw * (1 - shoulder_x), bh * shoulder_y),
                     "leg_l": (bw * (0.5 - hip_x), bh * 0.97), "leg_r": (bw * (0.5 + hip_x), bh * 0.97)}
        self.arm_len = arm_len or bh * 0.40; self.leg_len = leg_len or bh * 0.62
        self.sp = {}

    def reset(self, base):
        pass

    def render(self, size, root, tilt=0.0, squash=(1.0, 1.0), tg=None, bend=None, t=0.0, K=2, wob=0.6, zoom=1.0, part='all', advance=True):
        """root = điểm đáy-giữa thân trên khung hình. tg = {'arm_l':(dx,dy),...} mục tiêu tay chân TƯƠNG ĐỐI so với neo, tính trong hệ khung (không xoay theo thân)."""
        W, H = size
        tg = {k: (v[0] * zoom, v[1] * zoom) for k, v in (tg or {}).items()}; bend = bend or {}
        squash = (squash[0] * zoom, squash[1] * zoom); arm_len, leg_len, lw = self.arm_len * zoom, self.leg_len * zoom, self.w * zoom
        big = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
        # biến đổi thân quanh đáy-giữa
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        def T(p):
            x = (p[0] - self.bw / 2) * squash[0]; y = (p[1] - self.bh) * squash[1]
            return np.array([root[0] + x * c - y * s, root[1] + x * s + y * c])
        anchors = {k: T(v) for k, v in self.anch.items()}
        # chân vẽ sau thân, tay vẽ trước hoặc sau tuỳ ý: dùng chân sau, tay trước
        order = ["leg_l", "leg_r"]
        ends = {}
        for k in ("leg_l", "leg_r", "arm_l", "arm_r"):
            a = anchors[k]; rest = (0, leg_len * 0.95) if k.startswith("leg") else ((-arm_len * 0.5 if k.endswith("l") else arm_len * 0.5), arm_len * 0.85)
            off = tg.get(k, rest)
            tgt = a + np.array(off, float)
            if k not in self.sp: self.sp[k] = Spring(tgt, k=200 if k.startswith("arm") else getattr(self, 'leg_k', 240), c=15 if k.startswith("arm") else getattr(self, 'leg_c', 20))
            ends[k] = self.sp[k].step(tgt) if advance else self.sp[k].p.copy()
        self.last_ends = ends; behind = getattr(self, "behind", set())
        def draw_limb(k):
            if k.startswith("leg"):
                pts = rubber(anchors[k], ends[k], leg_len, bend.get(k, 1 if k.endswith("l") else -1), wob * 0.6, t + (0.3 if k.endswith("r") else 0), stiff=getattr(self, 'leg_stiff', 1.0))
            else:
                pts = rubber(anchors[k], ends[k], arm_len, bend.get(k, 1 if k.endswith("l") else -1), wob, t + (0.5 if k.endswith("r") else 0), stiff=getattr(self, 'arm_stiff', 1.0))
            if not hasattr(self, 'last_curves'): self.last_curves = {}
            self.last_curves[k] = pts
            stroke(d, pts, lw * getattr(self, 'limb_w', {}).get(k, 1.0), K, getattr(self, 'limb_color', {}).get(k, INK))
            if k.startswith('leg') and getattr(self, 'boot', 0) > 0:   # bốt cao bồi: cổ bốt + mũi + gót + đinh thúc ngựa vàng
                e = pts[-1] * K; u = lw * K * self.boot; sd = getattr(self, 'shoe_dir', {}).get(k, -1 if k.endswith('l') else 1); col = getattr(self, 'limb_color', {}).get(k, INK)
                d.rounded_rectangle([e[0] - .8 * u, e[1] - 2.7 * u, e[0] + .8 * u, e[1] + .2 * u], radius=int(.35 * u), fill=col)
                d.ellipse([e[0] - (.9 if sd < 0 else .5) * u - (1.2 * u if sd < 0 else 0), e[1] - .55 * u, e[0] + (.9 if sd > 0 else .5) * u + (1.2 * u if sd > 0 else 0), e[1] + .75 * u], fill=col)
                d.rectangle([e[0] - sd * .9 * u - .35 * u, e[1] + .3 * u, e[0] - sd * .9 * u + .35 * u, e[1] + 1.0 * u], fill=col)
                r2 = .3 * u; sx, sy = e[0] - sd * 1.05 * u, e[1] - .2 * u; d.ellipse([sx - r2, sy - r2, sx + r2, sy + r2], fill=(232, 190, 64, 255))
            if k.startswith('leg') and getattr(self, 'shoe', 0) > 0:   # giày đen bầu ở cuối dây chân (hướng theo shoe_dir: -1 trái, +1 phải)
                e = pts[-1] * K; sd = getattr(self, 'shoe_dir', {}).get(k, -1 if k.endswith('l') else 1); sw = lw * 1.9 * getattr(self, 'shoe', 1.0) * K; sh = lw * 0.95 * getattr(self, 'shoe', 1.0) * K
                d.ellipse([e[0] - sw * (0.5 - 0.22 * sd), e[1] - sh * .55, e[0] + sw * (0.5 + 0.22 * sd), e[1] + sh * .55], fill=getattr(self, 'limb_color', {}).get(k, INK))
            if k.startswith('arm') and getattr(self, 'hand_dot', 0.75) > 0:   # bàn tay = chấm tròn đặc ở đầu dây (như ảnh mẫu)
                e = pts[-1] * K; r = lw * getattr(self, 'hand_dot', 0.75) * 1.05 * K; col = getattr(self, 'limb_color', {}).get(k, INK)
                d.ellipse([e[0] - r, e[1] - r, e[0] + r, e[1] + r], fill=col)
        for k in ("leg_l", "leg_r", "arm_l", "arm_r"):   # chân luôn sau thân; tay/chân trong 'behind' cũng vẽ sau thân
            if (k.startswith("leg") or k in behind) and part != 'arms': draw_limb(k)
        # thân
        if part == 'arms': return self._finish_arms(big, d, draw_limb, behind, W, H)
        bw2, bh2 = max(1, int(self.bw * squash[0] * K)), max(1, int(self.bh * squash[1] * K))
        b = self.body.resize((bw2, bh2), Image.LANCZOS)
        m = int(max(bw2, bh2) + 4)
        pad = Image.new("RGBA", (2 * m, 2 * m), (0, 0, 0, 0)); pad.paste(b, (m - bw2 // 2, m - bh2))
        pad = pad.rotate(-tilt, resample=Image.BICUBIC, center=(m, m))
        _clip(big, pad, int(round(root[0] * K - m)), int(round(root[1] * K - m)))
        for k in ("arm_l", "arm_r"):
            if k not in behind and part != 'body': draw_limb(k)
        return big.resize((W, H), Image.LANCZOS)


def _anchor(self, k, root, tilt=0.0, squash=(1.0, 1.0), zoom=1.0):
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); p = self.anch[k]
    x = (p[0] - self.bw / 2) * squash[0] * zoom; y = (p[1] - self.bh) * squash[1] * zoom
    return np.array([root[0] + x * c - y * s, root[1] + x * s + y * c])
Char.anchor = _anchor

def _finish_arms(self, big, d, draw_limb, behind, W, H):
    for k in ("arm_l", "arm_r"):
        if k not in behind: draw_limb(k)
    return big.resize((W, H), Image.LANCZOS)
Char._finish_arms = _finish_arms


def _fit_anchors(self, shoulder_y=0.66, hip_y=0.97, inset=0.10, side=False):
    """Đặt neo vai/hông theo bề rộng THẬT của thân ở hàng đó (không theo khung ảnh, vì vành mũ/tóc rộng hơn thân)."""
    a = np.asarray(self.body.split()[3]) > 128; h, w = a.shape
    def span(fy):
        y = min(h - 1, max(0, int(fy * h))); xs = np.where(a[y])[0]
        return (xs.min(), xs.max()) if len(xs) else (w * .3, w * .7)
    x0, x1 = span(shoulder_y); sy = shoulder_y * h; wd = x1 - x0; cx = (x0 + x1) / 2
    if side: self.anch.update(arm_l=(cx, sy), arm_r=(cx, sy))
    else: self.anch.update(arm_l=(x0 + wd * inset, sy), arm_r=(x1 - wd * inset, sy))
    hx0, hx1 = span(hip_y - .02); hw = hx1 - hx0; hc = (hx0 + hx1) / 2
    if side: self.anch.update(leg_l=(hc - hw * .1, hip_y * h), leg_r=(hc + hw * .1, hip_y * h))
    else: self.anch.update(leg_l=(hc - hw * .22, hip_y * h), leg_r=(hc + hw * .22, hip_y * h))
    return self.anch
Char.fit_anchors = _fit_anchors


def _clip(dst, src, x, y):
    sx0, sy0 = max(0, -x), max(0, -y); dx0, dy0 = max(0, x), max(0, y)
    sx1 = min(src.width, dst.width - x); sy1 = min(src.height, dst.height - y)
    if sx1 > sx0 and sy1 > sy0: dst.alpha_composite(src.crop((sx0, sy0, sx1, sy1)), (dx0, dy0))


# ---------------- chuyển động mẫu ----------------
def clip_idle(t):
    b = math.sin(t * 6.28 * 0.8)
    return dict(root=(0, -2 * b), squash=(1 + .01 * b, 1 - .015 * b), tilt=1.2 * b, tg={}, bend={})

def clip_wave(t, A):
    s = math.sin(t * 6.28 * 2.5)
    return dict(root=(0, 0), tilt=2 * s, squash=(1, 1), tg={"arm_r": (A * 0.55 + 18 * s, -A * 0.75 - 8 * abs(s))}, bend={})

def clip_walk(t, A, L):
    ph = t * 6.28; s = math.sin(ph); c = math.cos(ph)
    lift = lambda v: -max(0.0, v) * L * 0.22
    return dict(root=(0, -abs(c) * 6), tilt=3 * s, squash=(1, 1),
                tg={"leg_l": (s * L * 0.38, L * 0.93 + lift(c)), "leg_r": (-s * L * 0.38, L * 0.93 + lift(-c)),
                    "arm_l": (-A * 0.3 - s * A * 0.4, A * 0.9), "arm_r": (A * 0.3 - s * A * 0.4, A * 0.9)}, bend={})

def clip_jump(t, A, L):
    if t < .25:
        k = math.sin(t / .25 * 1.57); return dict(root=(0, 0), squash=(1 + .1 * k, 1 - .18 * k), tilt=0, tg={"arm_l": (-A * .3, A * .5), "arm_r": (A * .3, A * .5)}, bend={})
    if t < .75:
        k = (t - .25) / .5; y = -230 * 4 * k * (1 - k)
        return dict(root=(0, y), squash=(1 - .04, 1 + .06), tilt=0, tg={"arm_l": (-A * .5, -A * .9), "arm_r": (A * .5, -A * .9), "leg_l": (-L * .25, L * .55), "leg_r": (L * .25, L * .55)}, bend={})
    k = math.sin((t - .75) / .25 * 3.14); return dict(root=(0, 0), squash=(1 + .12 * k, 1 - .2 * k), tilt=0, tg={}, bend={})

def clip_stress(t, A, L):
    a = t * 6.28 * 2
    return dict(root=(0, 0), tilt=8 * math.sin(a), squash=(1, 1),
                tg={"arm_l": (-A * math.cos(a) * .9, -A * math.sin(a) * .9), "arm_r": (A * math.cos(a * 1.3) * .8, -A * math.sin(a * 1.3) * .9),
                    "leg_l": (L * .6 * math.sin(a), L * .5 + L * .3 * math.cos(a)), "leg_r": (-L * .5 * math.sin(a), L * .4)}, bend={})


if __name__ == "__main__":
    body = Image.open(sys.argv[1]).convert("RGBA")
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "output/rig2/cao-su"); out.mkdir(parents=True, exist_ok=True)
    H0 = 250; body = body.resize((round(body.width * H0 / body.height), H0), Image.LANCZOS)
    W, H = 960, 540; GROUND = 470
    ch0 = Char(body)
    A, L = ch0.arm_len, ch0.leg_len
    def bg():
        im = Image.new("RGBA", (W, H), (60, 66, 80, 255)); d = ImageDraw.Draw(im); d.rectangle([0, GROUND, W, H], fill=(48, 52, 62, 255)); return im
    clips = [("dung", clip_idle, 36, 0), ("vay", lambda t: clip_wave(t, A), 48, 0), ("di", lambda t: clip_walk(t, A, L), 48, 1), ("nhay", lambda t: clip_jump(t, A, L), 36, 0), ("xoay-manh", lambda t: clip_stress(t, A, L), 48, 0)]
    allf = []
    for name, f, n, mv in clips:
        ch = Char(body); frames = []
        for i in range(n + 12):  # 12 khung khởi động cho lò xo ổn định (không lưu)
            tt = (i - 12) / n if i >= 12 else 0.0
            p = f(tt % 1.0 if i >= 12 else 0.0)
            rx = W // 2 + (i - 12 - n / 2) * (500 / n) * mv if i >= 12 else W // 2 - 250 * mv
            im = bg(); im.alpha_composite(ch.render((W, H), (rx + p["root"][0], GROUND - L * 0.93 + p["root"][1] - 0 + (L * 0.93) * 0 + 0), p["tilt"], p["squash"], p["tg"], p["bend"], tt))
            if i >= 12: frames.append(im)
        allf += frames
        idx = [int(len(frames) * k / 6) for k in range(6)]
        sheet = Image.new("RGB", (W // 2 * 3, H // 2 * 2))
        for j, i in enumerate(idx): sheet.paste(frames[i].convert("RGB").resize((W // 2, H // 2), Image.LANCZOS), ((j % 3) * W // 2, (j // 3) * H // 2))
        sheet.save(out / f"bang-{name}.png"); print(name, flush=True)
    g = [f.convert("RGB").resize((480, 270), Image.LANCZOS) for f in allf]
    g[0].save(out / "thu.gif", save_all=True, append_images=g[1:], duration=42, loop=0)
