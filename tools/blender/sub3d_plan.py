"""Lịch dựng film-submarine bản 3D: 20 cảnh theo giây, thuần Python (không cần bpy). Xuất plan.json (mỗi khung: phông, máy quay, nhân vật, hiệu ứng) + tạo ảnh mặt.
  .venv-tts/Scripts/python tools/blender/sub3d_plan.py            -> output/rig2/sub3d/plan.json
Nhân vật đặt theo VỊ TRÍ + ĐƯỜNG KÍNH ĐẦU (px, khung 540x960) đo từ bản gốc, quy ra toạ độ 3D bằng máy quay cơ sở của cảnh."""
import json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import faces, bodies; bodies.make_all()

W, H, FPS, DUR = 540, 960, 24, 37.83
LENS = 35.0; FPX = LENS / 36.0 * H                    # tiêu cự theo px (cảm biến 36 theo chiều cao)
D = .30; HZ = (1.7 + 1.3 + .30) * D      # tâm đầu cao hơn sàn (khớp Actor.hz = leg+tl+.4D)
sin, cos, pi = math.sin, math.cos, math.pi
def sm(a, b, t): u = min(max((t - a) / (b - a), 0), 1); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u
def hx(f): return f * W
def hy(f): return f * H
HELM = {"div1", "div2"}

# ------------------------------------------------------------------ cảnh phụ trợ
def knocks(t0, step=.55, n=6, dur=.2):
    def f(t):
        for i in range(n):
            u = (t - t0 - i * step) / dur
            if 0 <= u < 1: return True, u
        return False, 0
    return f
def blink(t, ph):  return 1.0 if ((t + ph) % 3.6) < .13 else 0.0
def idle(t, ph=0.0, k=1.0):
    return dict(bob=.012 * k * sin(t * 2.3 + ph), lean=.025 * k * sin(t * 1.1 + ph), head_yaw=.10 * k * sin(t * .8 + ph) + .04 * sin(t * 1.9 + ph * 2), head_pitch=.035 * k * sin(t * 1.3 + ph * 1.7))
def walk(ph):
    """Bước chân: trả (foot_l, foot_r, bob) theo pha 0..1."""
    def g(p):
        p %= 1.0
        if p < .5: return (0, .5 - p / .5, 0.0)
        u = (p - .5) / .5; e = u * u * (3 - 2 * u); return (0, -.5 + e, sin(pi * u))
    fl, fr = g(ph), g(ph + .5)
    return (0, fl[1] * .55, fl[2] * .45), (0, fr[1] * .55, fr[2] * .45), abs(sin(ph * 2 * pi)) * .035

def A(name, hxp, hyp, hd, **k): return dict(name=name, hx=hxp, hy=hyp, hd=hd, **k)

def finish(t, a, cam, ground=True, floor_z=0.0):
    """Từ mô tả cảnh -> trạng thái nhân vật cuối cùng (toạ độ 3D, tư thế, mặt)."""
    name = a["name"]; hd = a["hd"]                              # hd của mũ lặn = đường kính mũ
    d = D * FPX / hd; ph = (sum(map(ord, name)) % 100) / 15.0
    x = cam[0] + (a["hx"] - W / 2) / FPX * d; y = cam[1] + d
    if ground: z = floor_z - a.get("sink", 0.0)                                                  # gốc nhân vật = bàn chân trên sàn
    else: z = cam[2] + (H / 2 - a["hy"]) / FPX * d - HZ                                          # nổi trong nước: theo hy
    st = idle(t, ph, a.get("idle", 1.0)); b = dict(name=name, uid=a.get("uid", name), pos=[x, y, z], yaw=a.get("yaw", 0.0), **st)
    b["head_yaw"] += a.get("head_yaw", 0.0); b["head_pitch"] += a.get("head_pitch", 0.0); b["head_roll"] = a.get("head_roll", 0.0)
    if "walk" in a:
        fl, fr, bb = walk(a["walk"]); b["foot_l"], b["foot_r"] = list(fl), list(fr); b["bob"] += bb; b["arm_l"] = [-.15, -.15 * sin(a["walk"] * 2 * pi), -1.25]; b["arm_r"] = [.15, .15 * sin(a["walk"] * 2 * pi), -1.25]
    for kk in ("arm_l", "arm_r", "foot_l", "foot_r", "bob", "lean"):
        if kk in a: b[kk] = a[kk]
    b["d"] = d; b["prop"] = a.get("prop")
    b["face"] = str(faces.face(name, a.get("emo", "neutral"), a.get("mouth", ("closed", 0.0)), a.get("look", (0.0, 0.0)), blink(t, ph) if not a.get("noblink") else 0.0, a.get("lids", 0.0), a.get("glasses"), size=512))
    b["hid"] = bool(a.get("hide")); return b

def cam_for(main, base_y, dist_hint=None):
    """Chiều cao máy quay sao cho nhân vật chính đứng trên sàn: đầu (z=HZ) hiện ở hy."""
    hd = main["hd"]; d = D * FPX / hd
    return HZ - (H / 2 - main["hy"]) / FPX * d

# ------------------------------------------------------------------ các cảnh. Mỗi hàm trả dict cảnh cho thời điểm t
def shot(setname, base_y, acts, t, ground=True, cam_z=None, cam_x=0.0, move=(0, 0, 0), grade=None, fx=(), key=(-1.3, -1.6, 1.0), keyc=(1, .9, .78), keyE=700, rimc=(.45, .6, 1.0), rimE=300, focus=None, fstop=2.2, setargs=None, extra=None, shake=0.0, floor_z=0.0, fade=1.0, pitch=0.0, expo=1.0):
    main = acts[0] if acts else dict(name="capt", hx=270, hy=480, hd=160)
    cz = cam_z if cam_z is not None else (cam_for(main, base_y) + floor_z if ground else 1.5)
    cam = (cam_x, base_y, cz); st = [finish(t, a, cam, a.get("ground", ground), floor_z) for a in acts]
    mv = (move[0], move[1], move[2]); camf = [cam[0] + mv[0], cam[1] + mv[1], cam[2] + mv[2]]
    foc = st[0]["pos"] if st else [cam[0], cam[1] + 3, cam[2]]
    fy = focus if focus is not None else (foc[1] - camf[1])
    return dict(set=setname, setargs=setargs or {}, cam=camf, lens=LENS, focus=fy, fstop=fstop, actors=st, grade=grade or "warm", fx=list(fx), key=list(key), keyc=list(keyc), keyE=keyE, rimc=list(rimc), rimE=rimE, extra=extra or {}, shake=shake, fade=fade, pitch=pitch, expo=expo)

def swing(c_t, kn, rest_up=.55, hit=-.15):
    on, u = kn(c_t); s = sin(min(1, u) * pi) if on else 0
    return [-.42, -.10, rest_up - (rest_up - hit) * s], on, u
WARM, COLD, TEAL, DIM = "warm", "cold", "teal", "dim"

def s1(t):
    kn = knocks(.3, .5, 3); u = t / 1.4; hand, on, ku = swing(t, kn)
    return shot("hanhlang", -6.0, [A("capt", hx(.5), hy(.29), 158, emo="serious", glasses=True, arm_l=hand, prop="wrench", yaw=-.10)], t, move=(lerp(-.12, .12, u), 0, 0), grade=WARM, fx=[("ring", knocks_ring(kn, t, (hx(.30), hy(.43)))), ("mote", 3)], setargs=dict(fg=(-.30, -5.3)), focus=1.8)
def knocks_ring(kn, t, pos):
    on, u = kn(t); return [pos[0], pos[1], min(1, u * 1.2)] if on else None

def s2(t):
    u = (t - 1.4) / 1.6; kn = knocks(1.7, .5, 3); hand, on, ku = swing(t, kn)
    def stepx(xs, xe, a, b): return lerp(xs, xe, sm(a, b, t))
    def wk(a, b, speed): return (t - a) * speed if a <= t <= b else None
    acts = [A("capt", hx(.2), hy(.41), 112, emo="serious", glasses=True, arm_l=hand, prop="wrench", yaw=-.1)]
    for nm, xs, xe, a, b, hd, hyy, emo in (("mar3", 1.15, .78, 1.4, 2.1, 82, .47, "worry"), ("mar2", 1.1, .60, 1.5, 2.2, 80, .45, "sad"), ("mar1", 1.05, .44, 1.6, 2.3, 72, .46, "worry")):
        d = dict(emo=emo, yaw=-.55 if a < t < b else 0.0)
        if a <= t <= b: d["walk"] = (t - a) * 1.6
        acts.append(A(nm, hx(stepx(xs, xe, a, b)), hy(hyy), hd, **d))
    return shot("hanhlang", -6.0, acts, t, move=(lerp(.15, -.1, u), 0, 0), grade=WARM, fx=[("ring", knocks_ring(kn, t, (hx(.12), hy(.50)))), ("mote", 4)], setargs=dict(fg=(1.0, -5.0)), focus=3.0)

def s3(t):
    if t < 3.65:
        u = (t - 3.0) / .65; return shot("votau", -1.0, [], t, ground=False, cam_z=lerp(.5, 2.5, u), grade=TEAL, fx=[("bubble", 5)], move=(0, 0, 0), keyE=300, key=(0, -2, 2), keyc=(.5, 1, .9), focus=6.0, fstop=3.5)
    u = (t - 3.65) / .35; return shot("bongdem", 0.0, [], t, ground=False, cam_z=1.6, grade=COLD, cam_x=lerp(-.6, -.3, u), fx=[("mote", 6)], setargs=dict(hull=True), focus=6, fstop=2.8, keyE=100)

def s4(t):
    u = (t - 4.0) / .7; x = lerp(.08, .42, sm(4.0, 4.7, t)); w = 4.0 <= t < 4.65
    d = dict(emo="serious")
    if w: d["walk"] = (t - 4.0) * 1.5; d["yaw"] = .5
    return shot("bongdem", 0.0, [A("rb", hx(x), hy(.33), 115, **d)], t, move=(lerp(-.2, .1, u), 0, 0), grade=COLD, fx=[("mote", 7)], keyc=(1, .93, .85), keyE=400)

def s5(t):
    u = (t - 4.7) / 1.5; return shot("bongdem", 0.0, [A("cg", hx(.6), hy(.31), 135, emo="serious" if t < 5.6 else "angry", head_yaw=.25 * sin(t * 1.3 + 1) - .3)], t, move=(lerp(.15, -.1, u), 0, 0), grade=COLD, fx=[("mote", 8)], keyc=(1, .93, .85), keyE=400)

def s6(t):
    u = (t - 6.2) / 1.5; ar = [.55 + .55 * sin(u * 3.2), -.1, -.1 + .6 * sin(u * 4)]
    return shot("bongdem", 0.0, [A("rb", hx(.5), hy(.32), 135, emo="neutral", arm_r=ar, look=(.4, 0), head_yaw=-.25)], t, move=(lerp(-.1, .2, u), 0, 0), grade=COLD, fx=[("mote", 9)], keyc=(1, .93, .85), keyE=400)

def s7(t):
    ram = sm(8.2, 8.8, t); shk = 8 * sm(8.6, 8.85, t) * (1 - sm(8.95, 9.3, t)); u = (t - 7.7) / 1.6
    return shot("bienvacham", 0.0, [A("rb", hx(.38), hy(.5), 62, emo="serious", sink=0), A("mar1", hx(.64), hy(.5), 60, emo="worry")], t, move=(lerp(0, .12, u), lerp(0, .5, u), 0), grade=DIM, fx=[("mote", 10)], keyE=150, keyc=(1, .92, .82), setargs={}, extra=dict(ram_x=lerp(80, 0, ram)), shake=shk, focus=4.8, fstop=2.5)

def s8(t):
    u = (t - 9.3) / .7
    return shot("bongdem", 0.0, [A("cg", hx(.28), hy(.37), 124, emo="scared", arm_r=[.6, -.1, 1.0], yaw=.2), A("rb", hx(.72), hy(.4), 112, emo="shock", arm_l=[-.6, -.1, 1.0], yaw=-.2)], t, move=(lerp(.12, -.12, u), 0, 0), grade=COLD, fx=[("rain", 11)], keyc=(1, .93, .85), keyE=500)

def s9(t):
    u = (t - 10.0) / 2.0; return shot("votau", -1.0, [], t, ground=False, cam_z=lerp(4.0, -.5, u), cam_x=lerp(-.5, .5, u), grade=TEAL, fx=[("bubble", 12)], move=(0, 0, 0), keyE=300, key=(0, -2, 2), keyc=(.5, 1, .9), focus=6.0, fstop=3.5)

def s10(t):
    u = (t - 12.0) / 1.3
    return shot("hanhlang", -6.0, [A("mar2", hx(.4), hy(.35), 165, emo="sad", look=(.3, 0)), A("mar3", hx(.74), hy(.39), 112, emo="worry", look=(-.4, 0)), A("mar1", hx(.13), hy(.41), 100, emo="sad")], t, move=(lerp(.2, -.2, u), 0, 0), grade=WARM, fx=[("mote", 13)], setargs=dict(fg=(1.05, -5.2)), focus=2.2)

def s11(t):
    u = (t - 13.3) / 1.7; kn = knocks(14.0, .35, 3); on, ku = kn(t); s = sin(min(1, ku) * pi) if on else 0; hyy = lerp(.14, .46, sm(13.3, 14.0, t))
    hand = [.40, -.10, .9 - .75 * s]
    return shot("votau", -1.0, [A("div1", hx(.5), hy(hyy), 210, emo="serious", arm_r=hand, prop="hammer", ground=False, idle=.6)], t, ground=False, cam_z=1.5 + .4 * u, grade=TEAL, fx=[("ring", knocks_ring(kn, t, (hx(.8), hy(.55)))), ("bubble", 14)], keyE=400, key=(-1, -1.5, 1.2), keyc=(.7, 1, .9), focus=1.6, fstop=2.2, pitch=.30)

def s12(t):
    u = (t - 15.0) / 2.0; kn = knocks(15.4, .5, 4); hand, on, ku = swing(t, kn)
    return shot("hanhlang", -6.0, [A("capt", hx(.5), hy(.30), 160, emo="serious" if t < 16 else "angry", glasses=(t < 15.8), arm_l=hand, prop="wrench", yaw=-.1)], t, move=(lerp(-.12, .12, u), 0, 0), grade=WARM, fx=[("ring", knocks_ring(kn, t, (hx(.28), hy(.44)))), ("mote", 15)], setargs=dict(fg=(-.3, -5.3)), focus=1.8)

def s13(t):
    u = (t - 17.0) / 1.3; emo = "shock" if t < 17.35 else ("hope" if t > 17.8 else "worry")
    return shot("duoinuoc", -1.0, [A("div1", hx(.45), hy(.40), 250, emo=emo, mouth=("oo", .6) if emo == "shock" else ("closed", 0), look=(sin(t * 2.2), .1), ground=False, idle=.5)], t, ground=False, cam_z=1.4, cam_x=lerp(.1, -.1, u), grade=TEAL, fx=[("bubble", 16)], keyE=300, key=(-1, -1.2, 1), keyc=(.7, 1, .95), focus=1.3, fstop=1.8, pitch=.30)

def s14(t):
    u = (t - 18.3) / 3.0
    if t < 19.3:
        return shot("bao", -1.0, [A("div1", hx(.58), hy(.45), 125, emo="worry", look=(-.5, 0), idle=.5), A("off", hx(.17), hy(.46), 56, emo="serious", glasses=None, sink=.38)], t, grade=DIM, fx=[("rain", 17)], move=(lerp(.1, -.1, u * 3), 0, 0), keyE=250, keyc=(1, .93, .86), focus=3.5, pitch=.30)
    return shot("bao", -1.0, [A("div1", hx(.32), hy(.41), 195, emo="worry" if t < 20.2 else "sad", idle=.6), A("div2", hx(.72), hy(.42), 175, emo="sad", look=(-.4, .1))], t, grade=DIM, fx=[("rain", 18)], move=(lerp(-.12, .12, u), 0, 0), keyE=300, keyc=(1, .93, .86), focus=2.0, pitch=.30)

def s15(t):
    u = (t - 21.3) / 2.7; kn = knocks(22.0, .45, 5); hand, on, ku = swing(t, kn); tired = t > 23.0
    acts = [A("capt", hx(.2), hy(.39), 125, emo="tired" if tired else "serious", glasses=False, arm_l=hand, prop="wrench", yaw=-.1), A("mar1", hx(.46), hy(.46), 80, emo="worry"), A("mar2", hx(.64), hy(.45), 88, emo="sad"), A("mar3", hx(.8), hy(.46), 90, emo="scared" if tired else "worry", look=(-.4, 0))]
    return shot("hanhlang", -6.0, acts, t, move=(lerp(.12, -.1, u), 0, 0), grade=WARM, fx=[("ring", knocks_ring(kn, t, (hx(.1), hy(.51)))), ("mote", 19)], focus=2.4)

def s16(t):
    u = (t - 24.0) / 4.8; hyy = lerp(.15, .5, sm(24.2, 25.9, t)) + .008 * sin(t * 2); snag = sm(26.6, 27.3, t)
    arm = [-.6, -.1, -.5 + .6 * sin(t * 9)] if 25 < t < 26.6 else None
    d2 = dict(emo="scared" if t > 26.4 else "angry", mouth=("grit", .6) if t < 26.6 else ("ah", .6), ground=False, idle=.7)
    if arm: d2["arm_l"] = arm
    acts = [A("div2", hx(.32 + .012 * snag * sin(t * 12)), hy(hyy), 185, **d2)]
    if t > 27.5: acts.append(A("div1", hx(lerp(1.0, .76, sm(27.5, 28.4, t))), hy(lerp(.05, .38, sm(27.5, 28.4, t))), 165, emo="serious", ground=False, prop="hammer", arm_r=[.4, -.1, .1]))
    return shot("duoinuoc", -1.0, acts, t, ground=False, cam_z=lerp(.6, 2.2, u), cam_x=lerp(-.15, .15, u), grade=TEAL, fx=[("hose", (.32, hyy)), ("bubble", 20)], keyE=350, key=(-1, -1.2, 1), keyc=(.7, 1, .95), focus=1.6, fstop=2.0)

def s17(t):
    u = (t - 28.8) / 2.0
    if t < 30.0: return shot("hanhlang", -6.0, [A("mar3", hx(.68), hy(.38), 140, emo="worry", look=(-.4, 0)), A("mar2", hx(.27), hy(.33), 160, emo="sad")], t, move=(lerp(.2, -.1, u), 0, 0), grade=WARM, fx=[("mote", 21)], focus=2.1)
    kn = knocks(30.1, .5, 2); hand, on, ku = swing(t, kn)
    return shot("hanhlang", -6.0, [A("capt", hx(.46), hy(.29), 155, emo="worry", glasses=True, arm_l=hand, prop="wrench", yaw=-.1)], t, grade=WARM, fx=[("ring", knocks_ring(kn, t, (hx(.27), hy(.43)))), ("mote", 22)], setargs=dict(fg=(-.3, -5.3)), focus=1.8)

def s18(t):
    if 32.7 <= t < 34.0:
        u = (t - 32.7) / 1.3
        return shot("hanhlang", -6.0, [A("mar3", hx(.54), hy(.35), 175, emo="hope" if t < 33.7 else "happy", look=(0, -.3)), A("mar2", hx(.24), hy(.42), 135, emo="worry"), A("mar1", hx(.83), hy(.44), 115, emo="hope")], t, move=(lerp(.15, -.15, u), 0, 0), grade=WARM, fx=[("mote", 23)], focus=2.0)
    u = (t - 30.8) / 3.2
    return shot("vanphong", 0.0, [A("off", hx(.40), hy(.36), 245, emo="serious" if t < 32.0 else "hope", glasses=None, arm_l=[-.20, 0, -1.2], arm_r=[.25, -.05, -.85], head_roll=.13)], t, move=(lerp(-.15, .15, u), 0, 0), grade=DIM, fx=[("rainl", 24)], keyE=350, keyc=(1, .85, .7), focus=1.13, expo=.74)

def s19(t):
    u = (t - 34.0) / 1.3; emo = "neutral" if t < 34.6 else "sad"
    return shot("vanphong", 0.0, [A("off", hx(.45), hy(.40), 210, emo=emo, lids=.2 if emo == "sad" else 0)], t, move=(lerp(.08, -.08, u), 0, 0), grade=WARM, fx=[("mote", 25)], keyE=350, keyc=(1, .85, .7), focus=1.2, expo=.80)

def s20(t):
    u = (t - 35.3) / 2.5
    return shot("toi", -6.0, [A("capt", hx(.5), hy(.40), 185, emo="sad", glasses=False, lids=.25, arm_l=[-.15, 0, -.6], yaw=0)], t, move=(0, lerp(0, .3, u), 0), grade="night", keyE=18, key=(.5, -1.0, .6), keyc=(.7, .72, .8), rimE=0, focus=1.9, fstop=2.0)

SCENES = [(0, 1.4, s1), (1.4, 3.0, s2), (3.0, 4.0, s3), (4.0, 4.7, s4), (4.7, 6.2, s5), (6.2, 7.7, s6), (7.7, 9.3, s7), (9.3, 10.0, s8), (10.0, 12.0, s9), (12.0, 13.3, s10), (13.3, 15.0, s11), (15.0, 17.0, s12),
          (17.0, 18.3, s13), (18.3, 21.3, s14), (21.3, 24.0, s15), (24.0, 28.8, s16), (28.8, 30.8, s17), (30.8, 34.0, s18), (34.0, 35.3, s19), (35.3, 99, s20)]

def frame(t):
    for i, (a, b, f) in enumerate(SCENES):
        if a <= t < b: sc = f(t); sc["scene"] = i + 1; sc["t"] = round(t, 4); break
    sc["fade"] = min(sm(0, .3, t), 1 - sm(DUR - .8, DUR, t)); return sc

def main():
    ts = [float(a) for a in sys.argv[1:] if not a.startswith("--")]
    out = ROOT / "output/rig2/sub3d"; out.mkdir(parents=True, exist_ok=True)
    times = ts if ts else [i / FPS for i in range(int(DUR * FPS))]
    frames = []
    for i, t in enumerate(times):
        sc = frame(t); sc["idx"] = i if not ts else int(round(t * FPS)); frames.append(sc)
    (out / ("plan-test.json" if ts else "plan.json")).write_text(json.dumps(frames, ensure_ascii=False), encoding="utf-8"); print("khung:", len(frames))

if __name__ == "__main__":
    main()
