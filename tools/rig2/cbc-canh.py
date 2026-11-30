"""Các cảnh + âm thanh + xuất MP4 cho 'Cao bồi Tex' (xem cbc-dung.py cho tài nguyên).
python tools/rig2/cbc-canh.py [giây-chụp ...]   |   --mp4"""
import importlib.util, subprocess, sys
from pathlib import Path
sp = importlib.util.spec_from_file_location("kd", Path(__file__).parent / "cbc-dung.py"); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
globals().update({k: v for k, v in vars(K).items() if not k.startswith("__")})

GROUND = 478
def talkfx(role, t, base=(1.0, 1.0)):
    """Độ nảy khi nói: dùng cho vai không có ảnh miệng (nhân vật phụ)."""
    lv = talk(role, t); return (base[0] * (1 - .02 * lv), base[1] * (1 + .04 * lv)), (2.2 * lv * sin(t * 28))
def face_for(i):
    return {2: "dac-y", 4: "gian", 7: "dac-y", 10: "so", 13: "so", 16: "so", 18: "soc", 20: "dac-y"}.get(i, None)
_tex_face = {"e": "dac-y"}
def tex_front(lay, x, feet, z, t, rot=0.0, tilt=0.0, tg=None, emo=None, part="all"):
    L = active(t)
    if L and L["role"] == "tex" and face_for(L["i"]): _tex_face["e"] = face_for(L["i"])
    if emo: _tex_face["e"] = emo
    lv = talk("tex", t); body = tex_img(_tex_face["e"], "mo" if lv else "dong", rot)
    shadow(lay, x, feet, 120 * z); TEX.draw(lay, (x, TEX.hip_y(feet, z)), z, tilt, (1 - .02 * (lv > 0), 1 + .03 * (lv > 0)), tg or TEX.rest(.7), t, part, body)
def side_tex(lay, x, feet, z, t, tg=None, tilt=0.0, hat=True, rot=0.0, flip=False, root_dy=0.0):
    c = tex_side_cast(); body = tex_side(rot, hat, flip); shadow(lay, x, feet, 140 * z); c.draw(lay, (x, c.hip_y(feet, z) + root_dy), z, tilt, (1, 1), tg or c.rest(.3), t, "all", body)
def horse(lay, x, feet, t, speak=False, flip=False, bob=0.0):
    lv = talk("ngua", t) if speak else 0; s = 1.0 + .02 * lv
    shadow(lay, x, feet, 190); paste_c(lay, S_NGUA, (x, feet - S_NGUA.height * .5 + bob + 2 * lv), s, 1.5 * lv * sin(t * 30), flip)
def sky_fx(t): return None

# ===================================================================== CẢNH 1: cổng thị trấn (câu 1–5)
def scene1(t):
    z = 1.0 + .06 * sm(T(1), T(5), t); im = cam(PL["pho"], z, .5, .6); lay = newlay()
    horse(lay, 770, GROUND, t, True, flip=True, bob=2 * sin(t * 2))
    if S_CHO is not None:                                       # chó già đi ngang rồi đái lên giày Tex (callback "chó nhịn đái")
        u = sm(T(1) + 2.2, T(1) + 3.6, t); dx = lerp(-80, 330, u); lift = sm(T(1) + 3.6, T(1) + 3.8, t); paste_c(lay, S_CHO, (dx, GROUND - S_CHO.height * .5 + 4 * abs(sin(t * 9)) * (1 - lift)), 1.0, -8 * lift)
        if T(1) + 3.75 < t < T(2) + 1.6: line(lay, (dx + 40, GROUND - 52), (375, GROUND - 6), 4, (240, 220, 70, 230), sag=-8)
    f = tex_front(lay, 430, GROUND, 1.2, t, tg=None, rot=3 * sin(t * 4)); im.alpha_composite(tint(lay)); return im

# ===================================================================== CẢNH 2: quán rượu (câu 6–11)
def scene2(t):
    im = cam(PL["quan"], 1.0 + .05 * sm(T(6), T(11), t), .5, .62); lay = newlay(); b = cast("batam"); lao = cast("lao")
    if b:
        sq, tl = talkfx("batam", t); b.draw(lay, (230, b.hip_y(GROUND - 6, 1.15)), 1.15, tl, sq, {**b.rest(.6), "arm_r": (b.A * .7, -b.A * .15 if talk("batam", t) else b.A * .6)}, t)
        if S_CHO is None: pass
    tx = lerp(1000, 600, sm(T(6) - .6, T(6) + .6, t)); cyc = t * 1.4
    tg = TEX.rest(.6) if t > T(6) + .6 else walk_tg(TEX, cyc)
    tex_front(lay, tx, GROUND, 1.2, t, tg=tg, rot=2 * sin(t * 3))
    if lao:                                                      # lão quan tài thò từ ngoài khung, đo cả cái nón
        lx = lerp(1150, 790, sm(T(9) - .8, T(9) + .1, t)) if t < T(11) + 2 else lerp(790, 1200, sm(T(11) + 2.0, T(11) + 3.2, t))
        sq, tl = talkfx("lao", t); lao.draw(lay, (lx, lao.hip_y(GROUND, 1.0)), 1.0, tl, sq, {**lao.rest(.5), "arm_r": (-lao.A * 1.3, -lao.A * .5)}, t)
        if t > T(9): line(lay, (lx - 40, GROUND - 250), (tx + 10, GROUND - 330), 7, (240, 210, 70, 255)); line(lay, (tx + 10, GROUND - 330), (tx + 10, GROUND - 6), 7, (240, 210, 70, 255))
    im.alpha_composite(tint(lay)); return im

# ===================================================================== CẢNH 3: bà cố xuất hiện (câu 12–14)
def scene3(t):
    z = 1.05; im = cam(PL["pho"], z, .5, .6); lay = newlay(); bc = cast("bacco"); horse(lay, 120, GROUND - 4, t, False, bob=2 * sin(t * 2))
    bx = lerp(1100, 700, sm(T(12) - .8, T(12) + .6, t)); tg_b = None
    if bc:
        sq, tl = talkfx("bacco", t); tg_b = {**bc.rest(.5), "arm_l": (-bc.A * .9, -bc.A * .05), "arm_r": (-bc.A * .9, bc.A * .05)}; bc.draw(lay, (bx, bc.hip_y(GROUND, 1.0)), 1.0, tl, sq, tg_b, t)
        if S_SUNG_B is not None: paste_c(lay, S_SUNG_B, (bx - 110, GROUND - 105), 1.0, 0, True)
    tex_front(lay, 330, GROUND, 1.2, t, tg=TEX.rest(.55), rot=4 * sin(t * 40) if t > T(12) else 0, tilt=2 * sin(t * 50)); im.alpha_composite(tint(lay)); return im

# ===================================================================== CẢNH 4: đấu súng (câu 15–19)
def scene4(t):
    z = 1.0 + .05 * sm(T(15), T(19), t); im = cam(PL["dau"], z, .5, .62); lay = newlay(); bc = cast("bacco")
    fire = T(19) + .1; fu = t - fire
    if t > T(17) - .3 and t < fire - .05: im = Image.blend(im, Image.new("RGBA", (W, H), (255, 220, 170, 255)), .06)
    # khán giả nhỏ phía sau
    horse(lay, 150, GROUND - 40, t, True, bob=2 * sin(t * 2));
    if cast("batam"): b = cast("batam"); b.draw(lay, (815, b.hip_y(GROUND - 70, .55)), .55, 0, (1, 1), b.rest(.5), t)
    if cast("lao"): l = cast("lao"); l.draw(lay, (895, l.hip_y(GROUND - 70, .55)), .55, 0, (1, 1), l.rest(.5), t)
    if S_GA is not None: paste_c(lay, S_GA, (lerp(250, 900, sm(fire + 1.6, fire + 3.4, t)), GROUND - 14 - 4 * sin(t * 8)), .8)
    if bc:
        sq, tl = talkfx("bacco", t); draw_tg = {**bc.rest(.5), "arm_l": (-bc.A * .85, -bc.A * .05), "arm_r": (-bc.A * .85, bc.A * .05)}
        bc.draw(lay, (640, bc.hip_y(GROUND, 1.0)), 1.0, tl, sq, draw_tg, t)
        if S_SUNG_B is not None: paste_c(lay, S_SUNG_B, (535, GROUND - 105), 1.0, 0, True)
        if fu > 0:                                                # răng giả bay theo đạn
            tp = (640 - 30 - 220 * fu, GROUND - 205 - 260 * fu + 600 * fu * fu); d = ImageDraw.Draw(lay); d.pieslice([tp[0] - 16, tp[1] - 10, tp[0] + 16, tp[1] + 14], 0, 180, fill=(250, 250, 240, 255), outline=(40, 30, 30, 255))
    # Tex nghiêng, rút súng: bộ ba dây thừng - băng keo - khóa xe đạp
    c = tex_side_cast(); hat_on = not (fu > .08); drawn = t > T(18) - .4; tg = c.rest(.3)
    he = (0, 0)
    root_dy = 0.0; xx = 300 - (45 * max(0, 1 - fu / .5) ** 2 if fu > 0 else 0)
    hp = None
    if drawn: hp = (xx + 120 + 4 * sin(t * 60), GROUND - 205 + 3 * sin(t * 50))
    if hp:
        anc = c.ch.anchor("arm_r", (xx, c.hip_y(GROUND, 1.0)), 0, (1, 1), 1.0); tg = {**tg, "arm_r": (hp[0] - anc[0], hp[1] - anc[1]), "arm_l": (-c.A * .3, -c.A * .3)}
    side_tex(lay, xx, GROUND, 1.0, t, tg=tg, tilt=-14 * max(0, 1 - fu / .5) if fu > 0 else 0, hat=hat_on, rot=3 * sin(t * 8) + (6 * sin(t * 60) if drawn and fu < 0 else 0))
    if drawn:
        he = c.ch.last_ends["arm_r"]; g = S_GUN.resize((int(S_GUN.width * .26), int(S_GUN.height * .26)), Image.LANCZOS)
        rot = (-2 + 4 * sin(t * 45)) if fu < 0 else (-2 - 38 * max(0, 1 - fu / .5)); gg = g.rotate(rot, expand=True, resample=Image.BICUBIC, center=(30, g.height * .65)); lay.alpha_composite(gg, (int(he[0] - 28), int(he[1] - gg.height * .55)))
        muzzle = (he[0] - 28 + g.width * .95, he[1] - gg.height * .55 + g.height * .30); d = ImageDraw.Draw(lay)
        for k, (u0, col, r) in enumerate(((T(18) + .3, (190, 150, 90, 255), 18), (T(18) + 1.4, (230, 230, 230, 255), 14), (T(18) + 2.4, (120, 120, 130, 255), 22))):   # dây thừng, băng keo, khóa xe đạp xuất hiện lần lượt
            if t > u0:
                px = he[0] + 30 + k * 14; py = he[1] - 8
                if k == 2: d.ellipse([px - r, py - r + 6, px + r, py + r + 6], outline=(70, 70, 80, 255), width=5)
                else: d.line([(px - r, py), (px + r, py + 10)], fill=col, width=7)
    # tiếng "ĐOÀNG": lóe lửa, nón bay, vũng nước đái
    out = lay
    if fu > 0 and drawn:
        if fu > .08:
            d_ = fu - .08; hpos = (xx + 5 - 150 * d_, GROUND - 330 - 300 * d_ + 760 * d_ * d_); hat = tex_hat_sprite()
            if hpos[1] < GROUND - 30 and hpos[0] > 170: paste_c(out, hat, hpos, 1.0, -540 * d_)
            else: paste_c(out, hat, (150, GROUND - 190), 1.0, 24)        # nón rơi xuống đeo vào cổ ngựa
        if fu > .5:
            u = sm(fire + .5, fire + 2.2, t); d = ImageDraw.Draw(out); w = lerp(20, 330, u); d.ellipse([xx - 10, GROUND - 9, xx - 10 + w, GROUND + 9], fill=(235, 215, 70, 210))
    im.alpha_composite(tint(out));
    if fu > 0: im = Image.alpha_composite(im, FX.text_pop(W, H, "ĐOÀNG!!", fu, (W // 2 + 40, 130), 130, (255, 90, 50), hold=1.3, rot=-5))
    if 0 < fu < .5: im = FX.camera(im.convert("RGB"), 1.0 + .1 * (1 - fu / .5), (xx, 300), 8 * max(0, 1 - fu / .4), t).convert("RGBA")
    return im
_HS = {}
def tex_hat_sprite():
    if "h" not in _HS:
        bx0, bx1, _ = GH.head_box(tex_side_cast().ch.body.convert("RGBA")) if False else (0, 160, 0); k = 300 / _hat_fixed(BASE_FACE, 0).height * 1.0; _HS["h"] = HAT.resize((int(HAT.width * .28), int(HAT.height * .28)), Image.LANCZOS)
    return _HS["h"]

# ===================================================================== CẢNH 5: kết (câu 20–24)
def scene5(t):
    im = cam(PL["pho"], 1.0 + .04 * sm(T(20), T(24), t), .55, .6); lay = newlay(); bc = cast("bacco"); lao = cast("lao")
    drag = sm(T(23) + .3, T(24) + 1.0, t); tx = lerp(330, 1100, drag) if t > T(23) + .3 else 330; bx = lerp(640, 1250, drag) if t > T(23) + .3 else 640
    horse(lay, 120, GROUND - 4, t, True, bob=2 * sin(t * 2))
    if lao:
        lx = 830 if t < T(23) + .3 else lerp(830, 1250, drag); sq, tl = talkfx("lao", t); lao.draw(lay, (lx, lao.hip_y(GROUND, 1.0)), 1.0, tl, sq, lao.rest(.5), t); paste_c(lay, S_QUANTAI, (lx + 70, GROUND - 120), 1.0)
    if t < T(23) + .3: tex_front(lay, tx, GROUND, 1.2, t, tg=TEX.rest(.8), tilt=0)
    else: side_tex(lay, tx, GROUND, 1.0, t, tg=walk_tg(tex_side_cast(), t * 1.0), tilt=6)
    if bc:
        sq, tl = talkfx("bacco", t); bc.draw(lay, (bx, bc.hip_y(GROUND, 1.0)), 1.0, tl, sq, {**bc.rest(.5), "arm_l": (-bc.A * .8, bc.A * .1)}, t)
        if S_SUNG_B is not None: paste_c(lay, S_SUNG_B, (bx - 100, GROUND - 105), 1.0, 0, True)
    if t > T(21):                                               # bà cố trói Tex bằng chính sợi dây thừng, dắt đi như dắt trâu
        line(lay, (tx + 20, GROUND - 270), (bx - 20, GROUND - 150), 5, (200, 160, 100, 255), sag=14)
    im.alpha_composite(tint(lay)); return im

SCENES = [(0, T(6) - .3, scene1), (T(6) - .3, T(12) - .2, scene2), (T(12) - .2, T(15) - .2, scene3), (T(15) - .2, T(20) - .3, scene4), (T(20) - .3, DURATION + 1, scene5)]
def frame(t):
    for a, b, fn in SCENES:
        if a <= t < b: break
    im = post(fn(t), t); cap = caption(t)
    if cap is not None: im = Image.alpha_composite(im.convert("RGBA"), cap).convert("RGB")
    return im

# ===================================================================== ÂM THANH
SR = 44100
def load_ogg(name, n=1):
    import soundfile as sf
    p = ROOT / "assets/sfx" / f"{name}_{n}.ogg"; x, sr = sf.read(p); x = x if x.ndim == 1 else x.mean(1)
    if sr != SR: x = np.interp(np.linspace(0, len(x), int(len(x) * SR / sr), endpoint=False), np.arange(len(x)), x)
    return x.astype(np.float32)
def synth_gun():
    n = int(SR * 1.2); t = np.arange(n) / SR; noise = np.random.RandomState(3).randn(n); env = np.exp(-t * 14); thump = np.sin(2 * pi * (90 * np.exp(-t * 10)) * t) * np.exp(-t * 7)
    y = noise * env * .7 + thump * .9; y = np.convolve(y, np.ones(6) / 6, mode="same"); return (y / np.abs(y).max() * .9).astype(np.float32)
def wind(dur):
    n = int(SR * dur); x = np.random.RandomState(1).randn(n); k = np.ones(600) / 600; y = np.convolve(x, k, mode="same"); m = .5 + .5 * np.sin(np.linspace(0, dur * .9, n)); return (y * (.4 + .6 * m)).astype(np.float32)
def mix():
    import soundfile as sf
    n = int(SR * (DURATION + 1.5)); mix_ = np.zeros(n, np.float32)
    def put(x, t0, vol=1.0):
        i = int(t0 * SR)
        if i < 0 or i >= n: return
        j = min(n, i + len(x)); mix_[i:j] += x[: j - i] * vol
    put(wind(DURATION + 1.5), 0, .045)
    for L in LINES:
        if L["path"].exists():
            x, sr = sf.read(L["path"]); x = x if x.ndim == 1 else x.mean(1)
            if sr != SR: x = np.interp(np.linspace(0, len(x), int(len(x) * SR / sr), endpoint=False), np.arange(len(x)), x)
            put(x.astype(np.float32), L["t0"], .95)
    put(load_ogg("chuong_lon", 1), T(14) + .3, .5); put(load_ogg("dong_xu", 1), T(15) + .2, .8); put(load_ogg("cua_mo", 1), T(6) - .5, .6)
    for k in range(3): put(load_ogg("buoc_chan", k + 1), T(6) - 1.2 + k * .35, .35)
    put(load_ogg("kim_loai", 2), T(18) + .3, .7); put(load_ogg("clink", 1), T(18) + 1.4, .6); put(load_ogg("kim_loai", 4), T(18) + 2.4, .8)
    put(synth_gun(), T(19) + .1, 1.0); put(load_ogg("thud", 2), T(19) + 1.5, .6); put(load_ogg("nhac_sax", 4), T(19) + .9, .35)
    put(load_ogg("nga_nhe", 1), T(23) + .4, .5)
    mix_ = np.clip(mix_ / max(1.0, np.abs(mix_).max()) * .95, -1, 1)
    sf.write(OUT / "audio.wav", mix_, SR, subtype="PCM_16"); return OUT / "audio.wav"

if __name__ == "__main__":
    if MP4:
        aud = mix(); FF = ROOT / ".venv-tts/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"
        pr = subprocess.Popen([str(FF), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(aud), "-vf", "scale=1280:720:flags=lanczos",
                               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-shortest", str(OUT / "cao-boi-chien.mp4")], stdin=subprocess.PIPE)
        for i in range(int(DURATION * FPS)): pr.stdin.write(np.asarray(frame(i / FPS)).tobytes())
        pr.stdin.close(); pr.wait(); print("xong", OUT / "cao-boi-chien.mp4", round(DURATION, 1), "s")
    else:
        for s in snaps:
            for j in range(max(0, int((s - 1.0) * FPS)), int(s * FPS)): frame(j / FPS)
            frame(s).save(OUT / "khung" / f"{s:06.2f}.png"); print("khung", s, flush=True)
