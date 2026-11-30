"""Các cảnh + dựng MP4 cho bản làm lại film-kite (xem kite-dung.py cho tài nguyên/mặt/chữ).
python tools/rig2/kite-canh.py [giây-chụp ...]        -> chỉ xuất khung PNG vào output/rig2/kite/khung/
python tools/rig2/kite-canh.py --mp4                  -> dựng cả video có âm thanh gốc"""
import importlib.util, subprocess, sys
from pathlib import Path
sp = importlib.util.spec_from_file_location("kd", Path(__file__).parent / "kite-dung.py"); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
globals().update({k: v for k, v in vars(K).items() if not k.startswith("__")})


def P(plate_name, u, v, cam):
    """Toạ độ chuẩn hoá của plate -> toạ độ màn hình theo camera (zoom,cx,cy); trả (vị trí, hệ số tỉ lệ)."""
    img = PLATES[plate_name]; pw, ph = img.size; zoom, cx, cy = cam; s = zoom / 1.6
    cw, chh = W * 1.6 / zoom, H * 1.6 / zoom; x0 = min(max(cx * pw - cw / 2, 0), pw - cw); y0 = min(max(cy * ph - chh / 2, 0), ph - chh)
    return ((u * pw - x0) * s, (v * ph - y0) * s), s


_last = {}
def prep(name, shot_id):
    a = actor(name)
    if _last.get(name) != shot_id: a.ch.sp = {}; _last[name] = shot_id
    return a
def hip(feet_y, a, z): return feet_y - 0.93 * a.L * z
def gait(ph):
    ph %= 1.0
    if ph < .5: return .5 - ph / .5, 0.0
    u = (ph - .5) / .5; e = u * u * (3 - 2 * u); return -.5 + e, sin(pi * u)
def walk_tg(a, cyc, amp=.3):
    fl, ll = gait(cyc); fr, lr = gait(cyc + .5); L, A = a.L, a.A
    return {"leg_l": (-L * .1 + fl * L * amp, L * .93 - ll * L * .25), "leg_r": (L * .1 + fr * L * amp, L * .93 - lr * L * .25),
            "arm_l": (-A * .5 - fr * A * .3, A * .8), "arm_r": (A * .5 - fl * A * .3, A * .8)}
def hand(a, k): return a.ch.last_ends[k]
def newlay(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def shot_A(t):                                   # Maya trước đình, cầm dây diều
    cam = (1.0 + .05 * t / 1.65, .5, .62); im = cam_plate(PLATES["cong-vien"], *cam)
    a = prep("maya", "A"); z = 1.1; fy = H * .66; root = (W * .38, hip(fy, a, z)); a.set_face("bored_up" if t > .25 else "bored")
    tg = a.rest(); tg["arm_r"] = (a.A * .75, -a.A * .8 + 6 * sin(t * 3))
    lay = newlay(); shadow(lay, root[0], fy, 130); a.draw(lay, root, z, 2 * sin(t * 2), (1, 1), tg, t); line(lay, hand(a, "arm_r"), (W + 40, -60), 2); im.alpha_composite(lay); return im
def shot_B(t):                                   # cận diều trong tán sồi
    cam = (1.0 + .28 * sm(0, 2.55, t), .5, .5); im = cam_plate(PLATES["tan-soi"], *cam); lay = newlay()
    paste_c(lay, DIEU, (W * .34 + 6 * sin(t * 2.3), H * .38 + 4 * sin(t * 3)), .62 + .14 * sm(0, 2.55, t), 4 * sin(t * 2.6) - 14); im.alpha_composite(lay); return im
def shot_C(t):                                   # Maya kéo dây - "nothing"
    cam = (1.12, .5, .62); im = cam_plate(PLATES["cong-vien"], *cam); a = prep("maya", "C"); z = 1.1; fy = H * .66; root = (W * .5, hip(fy, a, z))
    a.set_face("stern" if t > .55 else "bored_up"); tg = a.rest(); tg["arm_r"] = (a.A * .5, -a.A * .6 + 8 * sin(t * 9) * (t < .6))
    lay = newlay(); shadow(lay, root[0], fy, 130); a.draw(lay, root, z, 0, (1, 1), tg, t); line(lay, hand(a, "arm_r"), (W + 40, -80), 2); im.alpha_composite(lay); return im
def shot_D(t):                                   # bố nhìn lên, tái mặt, leo cành đầu tiên
    cam = (1.0, .72, .62); im = cam_plate(PLATES["goc-cay"], *cam); a = prep("bo", "D"); lay = newlay()
    up = sm(1.5, 2.2, t); z = lerp(.62, 1.0, sm(0, .9, t)); x = lerp(W * .2, W * .45, sm(0, .9, t)); fy = lerp(H * .86, H * .84, sm(0, .9, t)) - up * H * .26
    a.set_face("round" if t < 1.0 else ("scared" if t < 1.5 else ("determined" if t < 2.1 else "strain"))); tg = a.rest()
    if t > 2.0: tg["arm_l"] = (-a.A * .6, -a.A * .8 + 8 * sin(t * 18)); tg["arm_r"] = (a.A * .6, -a.A * .8 - 8 * sin(t * 18))
    root = (x, hip(fy, a, z))
    if up > .05: ImageDraw.Draw(lay).rounded_rectangle([W * .02, fy - 4, W * .85, fy + 24], 12, fill=(78, 48, 30, 255), outline=(40, 24, 16, 255), width=3)
    shadow(lay, x, H * .86, 120 * z); a.draw(lay, root, z, 3 * sin(t * 1.5), (1, 1), tg, t); im.alpha_composite(lay); return im
def shot_E(t):                                   # cận bố ôm cây, run
    cam = (1.15, .8, .55); im = cam_plate(PLATES["goc-cay"], *cam); a = prep("bo", "E"); z = 1.7; lay = newlay()
    a.set_face("scared" if t < 1.0 else "worry"); root = (W * .45 + 2.5 * sin(t * 38), H * .98 - a.L * .2 * z + 3 * sin(t * 31))
    tg = {"arm_l": (-a.A * .9, a.A * .1), "arm_r": (a.A * .95, a.A * .05), "leg_l": (-a.L * .05, a.L * .8), "leg_r": (a.L * .05, a.L * .8)}
    a.draw(lay, root, z, 0, (1, 1), tg, t); im.alpha_composite(lay); return im
def shot_F(t):                                   # xe kiểm lâm tiến lại gần
    cam = (1.0 + .45 * t / 1.2, .5, .52); im = cam_plate(PLATES["duong-den"], *cam); a = prep("kiemlam", "F"); lay = newlay()
    u = sm(0, 1.2, t); s = lerp(.16, .78, u); cy = lerp(H * .53, H * .74, u); cx = W * .5
    a.set_face("smile"); a.draw(lay, (cx, cy - XE.height * s * .5), s * .9, 0, (1, 1), a.rest(), t, part="body"); paste_c(lay, XE, (cx, cy), s); im.alpha_composite(lay); return im
def shot_G(t):                                   # cận kiểm lâm: nén cười
    cam = (1.0, .5, .5); im = cam_plate(PLATES["duong-den"], *cam); a = prep("kiemlam", "G"); lay = newlay()
    k = "smile" if t < 1.2 else ("smug" if t < 1.7 else ("round" if t < 2.1 else ("hold_laugh" if t < 3.8 else "laugh"))); a.set_face(k)
    tilt = -6 * sm(1.4, 2.0, t) + 3 * sin(t * 25) * (t > 2.6)
    a.draw(lay, (W * .5, H * .86), 2.05, tilt, (1, 1), {"arm_l": (-a.A * .5, a.A * .3), "arm_r": (a.A * .5, a.A * .3), "leg_l": (0, 0), "leg_r": (0, 0)}, t, part="body")
    paste_c(lay, XE, (W * .5, H * .96), 1.15); im.alpha_composite(lay); return im
def shot_H(t):                                   # lấy sào, leo lên nóc xe
    cam = (1.0, .5, .5); im = cam_plate(PLATES["duong-den"], *cam); a = prep("kiemlam", "H"); lay = newlay()
    z = 1.35; up = sm(1.2, 3.0, t); a.set_face("determined" if t < 2.8 else "strain"); cart_y = lerp(H * .95, H * 1.35, up); root = (W * .5, lerp(H * .82, H * .58, up))
    paste_c(lay, SAO, (lerp(-60, W * .22, sm(.3, 1.0, t)), H * .55), 1.0)
    tg = {"arm_l": (-a.A * .5, -a.A * .5 * up), "arm_r": (-a.A * .75, -a.A * .9 * min(1, t / 1.2)), "leg_l": (-a.L * .05, a.L * .9), "leg_r": (a.L * .05, a.L * .9)}
    a.draw(lay, root, z, 0, (1, 1), tg, t); paste_c(lay, XE, (W * .5, cart_y), 1.1); im.alpha_composite(lay); return im
def shot_I(t):                                   # sào vươn lên, thiếu hai tấc
    cam = (1.0 + .25 * sm(0, 2.3, t), .5, lerp(.78, .36, sm(0, 2.3, t))); im = cam_plate(PLATES["tan-soi"], *cam); lay = newlay()
    pos, s = P("tan-soi", .33, .42, cam); paste_c(lay, DIEU, pos, .6 * s * 1.25, 4 * sin(t * 2.5) - 14)
    top = lerp(H * 1.1, H * .62, sm(0, 2.0, t)) + (0 if t < 2.0 else -6 * sm(2.0, 2.3, t)); paste_c(lay, SAO, (W * .38, top + SAO.height * .5), 1.0); im.alpha_composite(lay); return im
def shot_J(t):                                   # Maya nín thở
    cam = (1.12, .5, .62); im = cam_plate(PLATES["cong-vien"], *cam); a = prep("maya", "J"); z = 1.1; fy = H * .66; root = (W * .5, hip(fy, a, z))
    a.set_face("round" if t > .15 else "bored"); lay = newlay(); shadow(lay, root[0], fy, 130); a.draw(lay, root, z, 0, (1, 1), a.rest(), t); im.alpha_composite(lay); return im
def shot_K(t):                                   # Biscuit ngậm dây, chạy
    cam = (1.15, .5, .66); im = cam_plate(PLATES["cong-vien"], *cam); lay = newlay(); paste_c(lay, GHE, (W * .3, H * .6), .8)
    m = prep("maya", "K"); mz = 1.05; fy = H * .72; mx = lerp(W * 1.25, W * .78, sm(.9, 1.8, t)); root = (mx, hip(fy, m, mz))
    m.set_face("unamused" if t < 2.4 else "shock"); tg = m.rest(); tg["arm_l"] = (-m.A * .7, -m.A * .3 + 6 * (t > 2.4) * sin(t * 30))
    dog_x = W * .42 - sm(2.0, 3.3, t) * W * .75; dog_y = H * .84
    if t < 1.9: paste_c(lay, CHO, (W * .42, dog_y - CHO.height * .5 + 6), 1.0)
    else: paste_c(lay, CHO_CHAY, (dog_x, dog_y - CHO_CHAY.height * .5 + 4 * abs(sin(t * 14))), 1.2, 0, True)
    shadow(lay, root[0], fy, 120); m.draw(lay, root, mz, 0, (1, 1), tg, t); hp = hand(m, "arm_l"); mouth = (dog_x - 40, dog_y - 90)
    if t > 1.3: line(lay, hp, mouth if t > 2.0 else (hp[0] - 40, hp[1] - 160), 2, sag=18 * (t < 2.4))
    im.alpha_composite(lay); return im
def shot_L(t):                                   # dây căng, diều lắc, tuột cành, bắt gió
    cam = (1.15 + .12 * sm(1.8, 2.7, t), .5, .55); im = cam_plate(PLATES["tan-soi"], *cam); lay = newlay()
    shake = 7 * max(0, 1 - t / .5) * sin(t * 70) + 5 * sin(t * 12) * sm(.5, 1.5, t) * (t < 1.7); drop = sm(1.5, 2.0, t) * 80 - sm(2.0, 2.7, t) * 110
    pos, s = P("tan-soi", .34, .5, cam); c = (pos[0] + shake + sm(1.6, 2.7, t) * 40, pos[1] + drop); rot = -14 + 10 * sin(t * 9) * (t < 1.7) - 30 * sm(1.7, 2.1, t) + 60 * sm(2.2, 2.7, t)
    line(lay, (c[0], c[1] + 30), (W + 60, H * .75 - sm(.1, .4, t) * 60), 2); paste_c(lay, DIEU, c, .68 * s * 1.3, rot); im.alpha_composite(lay); return im
def shot_M(t):                                   # diều vút lên trời
    cam = (1.0, .5, lerp(.7, .32, sm(0, 3.0, t))); im = cam_plate(PLATES["troi"], *cam); lay = newlay()
    u = sm(.3, 3.2, t); c = (lerp(W * .32, W * .66, u), lerp(H * .78, H * .27, u)); s = lerp(.6, .22, u)
    line(lay, (c[0], c[1] + 60 * s), (-30, H * 1.05), 2, sag=-30); paste_c(lay, DIEU, c, s, 18 - 14 * u + 4 * sin(t * 6)); im.alpha_composite(lay); return im
def shot_N(t):                                   # Maya chạy cười, bố trên cây
    cam = (1.0, .68 + .04 * t / 2.7, .62); im = cam_plate(PLATES["goc-cay"], *cam); lay = newlay(); b = prep("bo", "N")
    b.set_face("worry"); ImageDraw.Draw(lay).rounded_rectangle([0, H * .36, W * .6, H * .36 + 20], 10, fill=(78, 48, 30, 255))
    tgb = b.rest(); tgb["arm_r"] = (b.A * .7, -b.A * .5); b.draw(lay, (W * .22, hip(H * .36, b, .8)), .8, 0, (1, 1), tgb, t)
    m = prep("maya", "N"); z = 1.0; fy = H * .9; x = lerp(W * .28, W * .68, sm(0, 2.7, t)); cyc = t * 1.6; tg = walk_tg(m, cyc, .35)
    m.set_face("happy" if t < .6 else "laugh"); root = (x, hip(fy, m, z) - abs(sin(cyc * 2 * pi)) * 8); shadow(lay, x, fy, 120); tg["arm_r"] = (m.A * .6, -m.A * .8)
    m.draw(lay, root, z, 3 * sin(cyc * 6.28), (1, 1), tg, t); line(lay, hand(m, "arm_r"), (W * .22, -40), 2)
    paste_c(lay, CHO_CHAY, (x + W * .28, fy - 50 + 4 * abs(sin(t * 13))), 1.0); im.alpha_composite(lay); return im
def shot_O(t):                                   # kéo xa: sồi già, người nhỏ, diều trên trời
    u = sm(0, 2.9, t); cam = (lerp(2.0, 1.0, u), .5, lerp(.78, .62, u)); im = cam_plate(PLATES["xa"], *cam); lay = newlay(); k = cam[0]
    for name, du, fy_v, face_k in (("maya", -.07, .805, "laugh"), ("kiemlam", .09, .8, "smile"), ("bo", .0, .62, "worry")):
        a = prep(name, "O"); pos, _ = P("xa", .5 + du, fy_v, cam); z = .22 * k; a.set_face(face_k); a.draw(lay, (pos[0], hip(pos[1], a, z)), z, 0, (1, 1), a.rest(), t)
    pos, _ = P("xa", .53, .06, cam); line(lay, P("xa", .43, .8, cam)[0], pos, 1); paste_c(lay, DIEU, pos, .09 * k, -20 + 6 * sin(t * 3)); im.alpha_composite(lay); return im


SHOTS = [(0, 1.65, shot_A), (1.65, 4.2, shot_B), (4.2, 5.3, shot_C), (5.3, 8.0, shot_D), (8.0, 10.8, shot_E), (10.8, 12.0, shot_F), (12.0, 16.0, shot_G), (16.0, 19.7, shot_H),
         (19.7, 22.0, shot_I), (22.0, 23.7, shot_J), (23.7, 27.0, shot_K), (27.0, 29.7, shot_L), (29.7, 33.0, shot_M), (33.0, 35.7, shot_N), (35.7, 38.7, shot_O)]


def frame(t):
    for a, b, fn in SHOTS:
        if a <= t < b: break
    im = post(fn(t - a), t); cap = caption_layer(t)
    if cap is not None: im = Image.alpha_composite(im.convert("RGBA"), cap).convert("RGB")
    return im


if __name__ == "__main__":
    n = int(DUR * FPS); snapset = sorted({round(s * FPS) for s in snaps}); out_dir = OUT / "khung"; out_dir.mkdir(exist_ok=True)
    if MP4:
        FF = ROOT / ".venv-tts/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"
        pr = subprocess.Popen([str(FF), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(REF / "audio.wav"),
                               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-shortest", str(OUT / "film-kite-lam-lai.mp4")], stdin=subprocess.PIPE)
        for i in range(n):
            im = frame(i / FPS); pr.stdin.write(np.asarray(im).tobytes())
        pr.stdin.close(); pr.wait(); print("xong", OUT / "film-kite-lam-lai.mp4")
    else:
        for i in snapset:
            t0 = max(0.0, i / FPS - 1.0)                      # chạy 1 s trước để lò xo ổn định
            for j in range(int(t0 * FPS), i): frame(j / FPS)
            frame(i / FPS).save(out_dir / f"{i / FPS:05.2f}.png"); print("khung", i / FPS, flush=True)
