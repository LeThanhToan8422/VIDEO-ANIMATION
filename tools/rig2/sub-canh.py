"""Các cảnh của film-submarine, bản 2 (dàn cảnh trung/rộng theo vị trí ĐẦU đo từ bản gốc). python tools/rig2/sub-canh.py [giây-chụp ...] | --mp4"""
import importlib.util, subprocess, sys
from pathlib import Path
sp = importlib.util.spec_from_file_location("sd", Path(__file__).parent / "sub-dung.py"); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
globals().update({k: v for k, v in vars(K).items() if not k.startswith("__")})
WARM = (255, 232, 205); COLD = (205, 225, 245); TEAL = (190, 235, 235); DIM = (215, 205, 195)
def hx(f): return f * W
def hy(f): return f * H

def knocks(t0, step=.55, n=6, dur=.2):
    def f(t):
        for i in range(n):
            u = (t - t0 - i * step) / dur
            if 0 <= u < 1: return True, u
        return False, 0
    return f
def swing_tg(c, t, kn, side="arm_l", rest=.5, up=.6):
    tg = c.rest(rest); on, u = kn(t); s = sin(min(1, u) * pi) if on else 0; sg = -1 if side == "arm_l" else 1
    tg[side] = (sg * c.A * (.55 - .2 * s), -c.A * (up - .5 * s)); return tg, on, u
def prop(kind, side="arm_l", ang=-110):
    def f(lay, c):
        e = tuple(float(v) for v in c.ch.last_ends[side]); d = ImageDraw.Draw(lay); L = 62; a = math.radians(ang if side == "arm_l" else 180 - ang); tip = (e[0] + L * cos(a), e[1] + L * sin(a))
        d.line([e, tip], fill=(30, 22, 20, 255), width=8); d.line([e, tip], fill=(120, 80, 50, 255) if kind == "hammer" else (205, 52, 46, 255), width=5); d.rounded_rectangle([tip[0] - 15, tip[1] - 9, tip[0] + 15, tip[1] + 9], 4, fill=(150, 150, 156, 255), outline=(30, 30, 34, 255), width=2)
    return f
def ripple(c, kn, pos):
    def f(lay, tt):
        on, u = kn(tt)
        if on: rings(lay, pos, min(1, u * 1.2), (255, 255, 255))
    return f
def mote(seed): return lambda l, t: particles(l, t, "mote", 30, seed)
def bub(seed): return lambda l, t: particles(l, t, "bubble", 40, seed)
def rain(seed): return lambda l, t: particles(l, t, "rain", 130, seed)
def A(name, hxf, hyf, hd, **k): return dict(name=name, hx=hx(hxf), hy=hy(hyf), hd=hd, **k)
def pole(xf, w=22):                                  # cột/ống tiền cảnh sẽ bị nhòe
    def f(lay, t): d = ImageDraw.Draw(lay); d.rectangle([hx(xf) - w, -10, hx(xf) + w, H + 10], fill=(18, 14, 12, 255)); d.rectangle([hx(xf) + w - 6, -10, hx(xf) + w, H + 10], fill=(150, 110, 60, 160))
    return f
def walk_tg(c, cyc, amp=.32):
    def g(ph):
        ph %= 1.0
        if ph < .5: return .5 - ph / .5, 0.0
        u = (ph - .5) / .5; e = u * u * (3 - 2 * u); return -.5 + e, sin(pi * u)
    fl, ll = g(cyc); fr, lr = g(cyc + .5)
    return {"leg_l": (-c.L * .08 + fl * c.L * amp, c.L * .93 - ll * c.L * .28), "leg_r": (c.L * .08 + fr * c.L * amp, c.L * .93 - lr * c.L * .28), "arm_l": (-c.A * .45 - fr * c.A * .35, c.A * .8), "arm_r": (c.A * .45 - fl * c.A * .35, c.A * .8)}

# 1. 0–1.4 thuyền trưởng gõ cờ-lê (cận vừa), cột tiền cảnh nhòe
def s1(t):
    kn = knocks(.3, .5, 3); c = C("capt"); tg, on, ku = swing_tg(c, t, kn); u = t / 1.4
    return stage_shot("hanhlang", dict(cx=.5, cy=.55, zoom=1.05, dx=lerp(-.15, .15, u), dz=.08 * u), [A("capt", .5, .29, 158, emo="serious", tg=tg, glasses=True, extra=prop("wrench", "arm_l", -115))], t, WARM,
                      [ripple(c, kn, (hx(.30), hy(.43))), mote(3)], fg=pole(.04))
# 2. 1.4–3.0 các thủy thủ bước vào, máy lùi rộng
def s2(t):
    u = (t - 1.4) / 1.6; c = C("capt"); kn = knocks(1.7, .5, 3); tg, on, ku = swing_tg(c, t, kn)
    def step(xs, xe, a, b): return lerp(xs, xe, sm(a, b, t))
    acts = [A("mar3", step(1.15, .78, 1.4, 2.1), .47, 82, emo="worry"), A("mar2", step(1.1, .6, 1.5, 2.2), .45, 80, emo="sad"), A("mar1", step(1.05, .44, 1.6, 2.3), .46, 72, emo="worry"),
            A("capt", .2, .41, 112, emo="serious", tg=tg, glasses=True, extra=prop("wrench", "arm_l", -115))]
    return stage_shot("hanhlang", dict(cx=.5, cy=.5, zoom=1.0, dx=lerp(.15, -.1, u), dz=.15 * u), acts, t, WARM, [ripple(c, kn, (hx(.12), hy(.50))), mote(4)], fg=pole(.97, 14))
# 3. 3.0–4.0 thân tàu chìm → lan can tàu đêm
def s3(t):
    if t < 3.65: u = (t - 3.0) / .65; return stage_shot("vo-tau", dict(cx=.5, cy=lerp(.3, .55, u), zoom=1.1, dz=.2 * u, dy=lerp(-.4, .3, u)), [], t, TEAL, [bub(5)])
    u = (t - 3.65) / .35; return stage_shot("bong-dem", dict(cx=.5, cy=.62, zoom=1.2, dx=lerp(-.5, -.2, u)), [], t, COLD, [mote(6)], focus=.8)
# 4. 4.0–4.7 thủy thủ mũ đỏ bước vào boong (cả người)
def s4(t):
    u = (t - 4.0) / .7; c = C("rb"); cyc = (t - 4.0) * 1.5; x = lerp(.08, .42, sm(4.0, 4.7, t)); tg = walk_tg(c, cyc) if t < 4.65 else c.rest(.5)
    return stage_shot("bong-dem", dict(cx=.5, cy=.5, zoom=1.0, dx=lerp(-.3, .1, u)), [A("rb", x, .33, 115, emo="serious", tg=tg)], t, COLD, [mote(7)])
# 5. 4.7–6.2 thuyền trưởng tuần duyên (trung cận)
def s5(t):
    u = (t - 4.7) / 1.5; return stage_shot("bong-dem", dict(cx=.55, cy=.5, zoom=1.1, dx=lerp(.2, -.1, u)), [A("cg", .6, .31, 135, emo="serious" if t < 5.6 else "angry", look=(-.4, 0))], t, COLD, [mote(8)])
# 6. 6.2–7.7 thủy thủ mũ đỏ chỉ tay kể
def s6(t):
    u = (t - 6.2) / 1.5; c = C("rb"); tg = c.rest(.5); tg["arm_r"] = (c.A * (.55 + .55 * sin(u * 3.2)), -c.A * (.25 + .35 * sin(u * 4)))
    return stage_shot("bong-dem", dict(cx=.45, cy=.5, zoom=1.05, dx=lerp(-.1, .25, u)), [A("rb", .5, .32, 135, emo="neutral", tg=tg, look=(.35, 0))], t, COLD, [mote(9)])
# 7. 7.7–9.3 xa: tàu kia đâm vào trong sương
def s7(t):
    u = (t - 7.7) / 1.6; ram = sm(8.6, 8.85, t) * (1 - sm(8.95, 9.3, t))
    im = stage_shot("bien-va-cham", dict(cx=.5, cy=.55, zoom=1.05 + .08 * u, dz=.25 * u, dy=.2), [], t, COLD, [mote(10)])
    if t > 8.2:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); x = lerp(W + 260, W - 70, sm(8.2, 8.8, t)); d = ImageDraw.Draw(lay); d.polygon([(x, H * .55), (x + 400, H * .55), (x + 400, H), (x - 80, H), (x + 10, H * .75)], fill=(14, 16, 22, 255))
        for k in range(6): d.rectangle([x + 40 + k * 55, H * .6, x + 62 + k * 55, H * .6 + 18], fill=(255, 200, 110, 255))
        im.alpha_composite(lay)
    return shake(im, 8 * ram, t)
# 8. 9.3–10.0 mưa: hai người giơ tay hoảng hốt
def s8(t):
    u = (t - 9.3) / .7; c1, c2 = C("cg"), C("rb"); t1 = c1.rest(.5); t1["arm_r"] = (c1.A * .6, -c1.A * .9); t2 = c2.rest(.5); t2["arm_l"] = (-c2.A * .6, -c2.A * .9)
    return stage_shot("bong-dem", dict(cx=.5, cy=.5, zoom=1.08, dx=lerp(.15, -.15, u)), [A("cg", .28, .37, 124, emo="scared", tg=t1), A("rb", .72, .4, 112, emo="shock", tg=t2)], t, COLD, [rain(11)])
# 9. 10.0–12.0 chìm xuống đáy
def s9(t):
    u = (t - 10.0) / 2.0; return stage_shot("duoinuoc", dict(cx=.4, cy=lerp(.25, .75, u), zoom=1.2, dx=lerp(-.2, .3, u), dz=.15 * u), [], t, TEAL, [bub(12)], focus=.3)
# 10. 12.0–13.3 hành lang: ba thủy thủ ủ rũ
def s10(t):
    u = (t - 12.0) / 1.3; return stage_shot("hanhlang", dict(cx=.5, cy=.55, zoom=1.08, dx=lerp(.25, -.2, u), dz=.12 * u), [A("mar3", .74, .39, 112, emo="worry", look=(-.4, 0)), A("mar1", .13, .41, 100, emo="sad"), A("mar2", .4, .35, 165, emo="sad", look=(.3, 0))], t, WARM, [mote(13)], fg=pole(.98, 16))
# 11. 13.3–15.0 thợ lặn mũ vàng chìm xuống, gõ búa
def s11(t):
    u = (t - 13.3) / 1.7; kn = knocks(14.0, .35, 3); c = C("div1"); tg, on, ku = swing_tg(c, t, kn, "arm_r", up=.45); hyy = lerp(.14, .46, sm(13.3, 14.0, t))
    return stage_shot("vo-tau", dict(cx=.5, cy=.5, zoom=1.1, dy=lerp(-.3, .1, u)), [A("div1", .5, hyy, 210, emo="serious", tg=tg, extra=prop("hammer", "arm_r", -60), occlude=False)], t, TEAL, [ripple(c, kn, (hx(.8), hy(.55))), bub(14)])
# 12. 15.0–17.0 thuyền trưởng gõ lại, chờ
def s12(t):
    u = (t - 15.0) / 2.0; kn = knocks(15.4, .5, 4); c = C("capt"); tg, on, ku = swing_tg(c, t, kn)
    return stage_shot("hanhlang", dict(cx=.5, cy=.55, zoom=1.06, dx=lerp(-.15, .15, u)), [A("capt", .5, .30, 160, emo="serious" if t < 16 else "angry", tg=tg, glasses=t < 15.8, extra=prop("wrench", "arm_l", -115))], t, WARM, [ripple(c, kn, (hx(.28), hy(.44))), mote(15)], fg=pole(.03, 16))
# 13. 17.0–18.3 thợ lặn mũ vàng ngạc nhiên rồi mừng (đặc tả trong mũ)
def s13(t):
    u = (t - 17.0) / 1.3; emo = "shock" if t < 17.35 else ("hope" if t > 17.8 else "worry")
    return stage_shot("duoinuoc", dict(cx=.45, cy=.6, zoom=1.12, dx=lerp(.2, -.2, u)), [A("div1", .5, .40, 250, emo=emo, mouth=("oo", .6) if emo == "shock" else ("closed", 0), look=(sin(t * 2.2), .1))], t, TEAL, [bub(16)])
# 14. 18.3–21.3 bão: cảnh rộng một thợ lặn (người ngồi bàn phía xa), rồi hai thợ lặn đặc tả
def s14(t):
    u = (t - 18.3) / 3.0
    if t < 19.3: return stage_shot("bao", dict(cx=.5, cy=.55, zoom=1.0, dx=lerp(.15, -.15, u * 3), dz=.1 * u), [A("off", .17, .46, 56, emo="serious", glasses=None), A("div1", .58, .45, 125, emo="worry", look=(-.5, 0))], t, COLD, [rain(17)])
    return stage_shot("bao", dict(cx=.55, cy=.55, zoom=1.05, dx=lerp(-.2, .2, u)), [A("div2", .72, .42, 175, emo="sad", look=(-.4, .1)), A("div1", .32, .41, 195, emo="worry" if t < 20.2 else "sad")], t, COLD, [rain(18)])
# 15. 21.3–24.0 hành lang: sáu người gõ, không khí tệ dần
def s15(t):
    u = (t - 21.3) / 2.7; kn = knocks(22.0, .45, 5); c = C("capt"); tg, on, ku = swing_tg(c, t, kn); tired = t > 23.0
    return stage_shot("hanhlang", dict(cx=.5, cy=.5, zoom=1.0, dx=lerp(.15, -.1, u), dz=.12 * u),
                      [A("mar3", .8, .46, 90, emo="scared" if tired else "worry", look=(-.4, 0)), A("mar2", .64, .45, 88, emo="sad"), A("mar1", .46, .46, 80, emo="worry"),
                       A("capt", .2, .39, 125, emo="tired" if tired else "serious", tg=tg, glasses=False, extra=prop("wrench", "arm_l", -115))], t, WARM if not tired else (235, 205, 180), [ripple(c, kn, (hx(.1), hy(.51))), mote(19)])
# 16. 24.0–28.8 thợ lặn mũ đồng xuống, mắc ống thở, được thợ lặn vàng cứu
def s16(t):
    u = (t - 24.0) / 4.8; c = C("div2"); hyy = lerp(.15, .5, sm(24.2, 25.9, t)) + .008 * sin(t * 2); snag = sm(26.6, 27.3, t); tg = c.rest(.5)
    if 25 < t < 26.6: tg["arm_l"] = (-c.A * .6, -c.A * (.35 + .3 * sin(t * 9)))
    acts = [A("div2", .32 + .012 * snag * sin(t * 12), hyy, 185, emo="scared" if t > 26.4 else "angry", mouth=("grit", .6) if t < 26.6 else ("ah", .6), tg=tg, occlude=False)]
    if t > 27.5: acts.append(A("div1", lerp(1.0, .76, sm(27.5, 28.4, t)), lerp(.05, .38, sm(27.5, 28.4, t)), 165, emo="serious", tg=C("div1").rest(.5), occlude=False))
    def hose(lay, tt):
        d = ImageDraw.Draw(lay, "RGBA"); x0 = hx(.32); pts = [(x0 + 50 * sin(tt * 1.2 + k * .5) + k * 4, hy(hyy) - 120 - k * 34) for k in range(0, 30)]
        d.line(pts, fill=(60, 55, 50, 235), width=6)
    return stage_shot("duoinuoc", dict(cx=.45, cy=lerp(.3, .75, u), zoom=1.12, dx=lerp(-.2, .3, u)), acts, t, TEAL, [hose, bub(20)])
# 17. 28.8–30.8 hành lang: câu hỏi — thủy thủ rồi thuyền trưởng
def s17(t):
    u = (t - 28.8) / 2.0
    if t < 30.0: return stage_shot("hanhlang", dict(cx=.5, cy=.55, zoom=1.08, dx=lerp(.25, -.1, u)), [A("mar3", .68, .38, 140, emo="worry", look=(-.4, 0)), A("mar2", .27, .33, 160, emo="sad")], t, WARM, [mote(21)])
    c = C("capt"); kn = knocks(30.1, .5, 2); tg, on, ku = swing_tg(c, t, kn)
    return stage_shot("hanhlang", dict(cx=.5, cy=.55, zoom=1.06), [A("capt", .46, .29, 155, emo="worry", tg=tg, glasses=True, extra=prop("wrench", "arm_l", -115))], t, WARM, [ripple(c, kn, (hx(.27), hy(.43))), mote(22)], fg=pole(.04, 18))
# 18. 30.8–34.0 văn phòng: sĩ quan trả lời; 32.7–34.0 cắt sang thủy thủ nghe tin
def s18(t):
    if 32.7 <= t < 34.0:
        u = (t - 32.7) / 1.3; return stage_shot("hanhlang", dict(cx=.5, cy=.55, zoom=1.06, dx=lerp(.2, -.2, u)), [A("mar2", .24, .42, 135, emo="worry"), A("mar1", .83, .44, 115, emo="hope"), A("mar3", .54, .35, 175, emo="hope" if t < 33.7 else "happy", look=(0, -.3))], t, WARM, [mote(23)])
    u = (t - 30.8) / 3.2; return stage_shot("vanphong", dict(cx=.5, cy=.55, zoom=1.06, dx=lerp(-.2, .2, u), dz=.08 * u), [A("off", .5, .36, 160, emo="serious" if t < 32.0 else "hope", glasses=None)], t, COLD, [rain(24)])
# 19. 34.0–35.3 sĩ quan buồn
def s19(t):
    u = (t - 34.0) / 1.3; emo = "neutral" if t < 34.6 else "sad"; return stage_shot("vanphong", dict(cx=.5, cy=.55, zoom=1.08, dx=lerp(.1, -.1, u)), [A("off", .5, .36, 158, emo=emo, lids=.2 if emo == "sad" else 0)], t, DIM, [rain(25)])
# 20. 35.3–37.8 phòng tối: thuyền trưởng đứng một mình, tiếng gõ đã tắt
def s20(t):
    u = (t - 35.3) / 2.5; c = C("capt"); tg = c.rest(.5); tg["arm_l"] = (-c.A * .15, c.A * .9)
    return stage_shot("toi", dict(cx=.5, cy=.55, zoom=1.04, dz=.05 * u), [A("capt", .5, .33, 150, emo="sad", tg=tg, glasses=False, lids=.25)], t, (150, 175, 210), [], light=(.2, -.5), light_col=(170, 200, 255))

SCENES = [(0, 1.4, s1), (1.4, 3.0, s2), (3.0, 4.0, s3), (4.0, 4.7, s4), (4.7, 6.2, s5), (6.2, 7.7, s6), (7.7, 9.3, s7), (9.3, 10.0, s8), (10.0, 12.0, s9), (12.0, 13.3, s10), (13.3, 15.0, s11), (15.0, 17.0, s12),
          (17.0, 18.3, s13), (18.3, 21.3, s14), (21.3, 24.0, s15), (24.0, 28.8, s16), (28.8, 30.8, s17), (30.8, 34.0, s18), (34.0, 35.3, s19), (35.3, 99, s20)]
def frame(t):
    fn = SCENES[-1][2]
    for a, b, f in SCENES:
        if a <= t < b: fn = f; break
    im = fn(t); im = vignette(im, .42); im = grain(im); cap = caption(t)
    if cap is not None: im = Image.alpha_composite(im, cap)
    fade = min(sm(0, .3, t), 1 - sm(DUR - .8, DUR, t))
    if fade < 1: im = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, fade)
    return im.convert("RGB")

if __name__ == "__main__":
    if MP4:
        FF = ROOT / ".venv-tts/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"
        pr = subprocess.Popen([str(FF), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(REF / "video.mp4"), "-map", "0:v", "-map", "1:a", "-vf", "scale=1080:1920:flags=lanczos",
                               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-shortest", str(OUT / "film-submarine-lam-lai-v2.mp4")], stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)): pr.stdin.write(np.asarray(frame(i / FPS)).tobytes())
        pr.stdin.close(); pr.wait(); print("xong", OUT / "film-submarine-lam-lai-v2.mp4")
    else:
        for s in snaps:
            for j in range(max(0, int((s - .6) * FPS)), int(s * FPS)): frame(j / FPS)
            frame(s).save(OUT / "khung" / f"{s:06.2f}.png"); print("khung", s, flush=True)
