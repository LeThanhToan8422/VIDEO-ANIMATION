"""Cảnh JSON → khung hình → video. Mọi tọa độ định nghĩa ở 1920×1080 (K = chiều rộng/1920). Hàm render_frame là hàm thuần của thời gian → chạy song song được.
Cấu trúc (xem episodes/tex-demo/scene.json): project{name,fps,size,music}, scenes[{template,duration,background,ground,camera,characters[{x,scale,timeline[]}],dialogue[],effects[],sfx[],transition}]."""
import copy, json, math, os, random, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import actions, camera, effects, lipsync, text as txt
from .easing import ease
from .sprites import Character, ROOT, load_config

FF = os.path.join(ROOT, '.venv-tts', 'Lib', 'site-packages', 'imageio_ffmpeg', 'binaries', 'ffmpeg-win-x86_64-v9.0.2.exe')
MODES = {'preview': dict(size=(640, 360), fps=15), 'draft': dict(size=(1280, 720), fps=24), 'final': dict(size=(1920, 1080), fps=30)}
BG_DEFAULT = {'type': 'gradient', 'colors': [[253, 250, 240], [236, 226, 205]]}

# ------------------------------------------------------------------ template cảnh (gộp sâu: dữ liệu của cảnh ghi đè mẫu)
TEMPLATES = {
    'dialogue': {'camera': {'preset': 'slow_push_in', 'amount': .05, 'focus': [.3, .5]}, 'text_side': 'auto'},
    'full_character': {'camera': {'preset': 'static'}},
    'reaction': {'camera': {'preset': 'reaction_zoom', 'amount': .11, 'focus': [.3, .6]}},
    'action': {'camera': {'preset': 'static'}},
    'comedic': {'camera': {'preset': 'comedic_shake', 'amount': 8, 'focus': [.35, .5]}},
    'emotional': {'camera': {'preset': 'slow_push_in', 'amount': .09, 'focus': [.3, .35]}},
    'story': {'camera': {'preset': 'pan_right', 'amount': .08}},
    'explainer': {'camera': {'preset': 'static'}, 'text_side': 'right'},
}
def merge(a, b):
    out = copy.deepcopy(a)
    for k, v in b.items(): out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else copy.deepcopy(v)
    return out


class Project:
    def __init__(self, path_or_dict):
        spec = json.load(open(path_or_dict, encoding='utf-8')) if isinstance(path_or_dict, str) else path_or_dict
        self.base = os.path.dirname(os.path.abspath(path_or_dict)) if isinstance(path_or_dict, str) else ROOT
        self.spec = spec; self.meta = spec.get('project', {}); self.scenes = []; t = 0.0
        for i, s in enumerate(spec['scenes']):
            s = merge(TEMPLATES.get(s.get('template'), {}), s); s.setdefault('id', f's{i + 1}'); s['start'] = t; t += s['duration']; self.scenes.append(s)
        self.total = t

    def path(self, p):
        if os.path.isabs(p): return p
        for b in (self.base, ROOT):
            q = os.path.join(b, p)
            if os.path.exists(q): return q
        return os.path.join(ROOT, p)

    def scene_at(self, t):
        for i, s in enumerate(self.scenes):
            if s['start'] <= t < s['start'] + s['duration']: return i, s
        return len(self.scenes) - 1, self.scenes[-1]


# ------------------------------------------------------------------ vẽ
def _bg(project, scene, size):
    W, H = size; b = scene.get('background') or BG_DEFAULT
    if b['type'] == 'image':
        im = Image.open(project.path(b['path'])).convert('RGB'); s = max(W * 1.04 / im.width, H * 1.04 / im.height)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS); l, t = (im.width - W) // 2, (im.height - H) // 2
        out = im.crop((l, t, l + W, t + H))
        if b.get('dim'): out = Image.eval(out, lambda v: int(v * (1 - b['dim'])))
        return out.convert('RGBA')
    if b['type'] == 'color': return Image.new('RGBA', size, tuple(b['color']) + (255,))
    c0, c1 = np.array(b['colors'][0], float), np.array(b['colors'][1], float); g = np.linspace(0, 1, H)[:, None, None]
    arr = (c0 * (1 - g) + c1 * g).repeat(W, 1).astype(np.uint8); return Image.fromarray(arr, 'RGB').convert('RGBA')


class Renderer:
    def __init__(self, project, mode='draft', size=None, fps=None):
        self.p = project; m = MODES[mode]; self.size = size or m['size']; self.fps = fps or m['fps']; self.W, self.H = self.size; self.K = self.W / 1920
        self.char = Character(); self._bg = {}; self._lip = {}; self.cfg = self.char.cfg
        self._prep()

    # ---- chuẩn bị: mở rộng sự kiện hiệu ứng của hành động thành danh sách tuyệt đối theo cảnh
    def _prep(self):
        for sc in self.p.scenes:
            sc['_fx'] = [dict(e) for e in sc.get('effects', [])]
            for ci, ch in enumerate(sc.get('characters', [])):
                tl = sorted(ch['timeline'], key=lambda e: e['t']); ch['timeline'] = tl
                for i, e in enumerate(tl):
                    end = tl[i + 1]['t'] if i + 1 < len(tl) else sc['duration']
                    for (rt, name, o) in actions.events_of(e.get('action', 'idle'), e.get('dur')):
                        sc['_fx'].append({**o, 'type': name, 't': e['t'] + rt + o.get('delay', 0), 'dur': o.get('dur', .6), 'char': ci})
            sc['_dlg'] = sorted(sc.get('dialogue', []), key=lambda d: d['t'])
            for d in sc['_dlg']:
                d['_lv'] = None
                if d.get('audio') and d.get('lip', True):
                    d['_lv'] = lipsync.levels(self.p.path(d['audio']), {**self.p.meta.get('lipsync', {}), **d.get('lipsync', {})}, self.fps)
                    if not d.get('dur'): d['dur'] = len(d['_lv']) / self.fps + .25
                d.setdefault('dur', 2.0)
            rg = random.Random(hash(sc['id']) & 0xffff); tb = []; tt = rg.uniform(1.2, 3.0)
            while tt < sc['duration']: tb.append(tt); tt += rg.uniform(2.6, 5.0)
            sc['_blink'] = tb

    def bg(self, i):
        if i not in self._bg: self._bg[i] = _bg(self.p, self.p.scenes[i], self.size)
        return self._bg[i].copy()

    def _entry(self, ch, t):
        tl = ch['timeline']; idx = 0
        for i, e in enumerate(tl):
            if e['t'] <= t: idx = i
        return idx, tl[idx]

    def draw_character(self, canvas, sc, ci, t, fx_layer_info):
        K, W, H = self.K, self.W, self.H; ch = sc['characters'][ci]; ref = self.char.ref
        idx, e = self._entry(ch, t); lt = t - e['t']; tl = ch['timeline']; end = tl[idx + 1]['t'] if idx + 1 < len(tl) else sc['duration']
        pose = self.char.pose(e.get('pose', 'dung')); emo = e.get('emotion', self.cfg['defaults']['emotion'])
        # thoại đang nói → cảm xúc theo thoại, miệng theo lip-sync
        mouth, talking = 'dong', False
        for d in sc['_dlg']:
            if d['t'] <= t < d['t'] + d['dur'] and d.get('speaker', 'tex') == ch.get('id', 'tex'):
                if d.get('emotion') and not e.get('emotion_lock'): emo = d['emotion']
                talking = d.get('lip', True); lv = d['_lv']
                if lv is not None:
                    fi = int((t - d['t']) * self.fps); level = int(lv[fi]) if 0 <= fi < len(lv) else 0; mouth = ('dong', 'mo', 'mo-to')[level]
                elif d.get('lip', True): mouth = 'mo' if int((t - d['t']) * 7) % 2 == 0 else 'dong'
        blink = mouth == 'dong' and any(0 <= t - b < .13 for b in sc['_blink'])
        act = e.get('action', 'idle')
        if act == 'idle' and talking: act = 'talk'
        elif act == 'idle' and emo in actions.EMOTION_IDLE and e.get('emotion_idle', True): act, e = actions.EMOTION_IDLE[emo][0], {**e, 'params': actions.EMOTION_IDLE[emo][1]}
        tr, _ = actions.sample(act, lt if act in actions.ONCE else t, e.get('dur'), **(e.get('params') or {}))
        # ghép thêm: vào dáng mới (smear) + đổi cảm xúc (giật nhẹ)
        if idx > 0 and sc.get('smear', True) and lt < .07 and tl[idx - 1].get('pose') != e.get('pose'): tr['sx'] *= 1.16; tr['sy'] *= .93
        if idx > 0 and lt < .12 and tl[idx - 1].get('emotion') != e.get('emotion') and e.get('emotion'): tr['sy'] *= 1 + .04 * (1 - lt / .12)
        # vị trí ngang (có thể trượt)
        x0 = e.get('x', ch.get('x', .3)); x1 = e.get('x_to', x0); u = ease(e.get('x_ease', 'in_out_cubic'), lt / max(.01, e.get('x_dur', end - e['t']))) if x1 != x0 else 0
        x = (x0 + (x1 - x0) * u) * W + tr['dx'] * K
        flip = e.get('flip', ch.get('flip', False)); height = ch.get('scale', self.cfg['defaults']['height'])
        s = height * H / (ref.bbox[3] - ref.bbox[1]); ground = sc.get('ground', .93) * H
        feet_y = ground - (pose.gap - ref.gap) * s + tr['dy'] * K
        img = pose.image(emo, mouth, blink); w0, h0 = img.size
        sx, sy = tr['sx'], tr['sy']; w, h = max(2, int(w0 * s * sx)), max(2, int(h0 * s * sy)); im = img.resize((w, h), Image.BILINEAR)
        ax = (pose.cx - pose.bbox[0]) * s * sx
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT); ax = w - ax
        rot = tr['rot'] * (-1 if flip else 1); sh_off = 0
        if tr['shake']: r_ = random.Random(int(t * 1000)); sh_off = r_.uniform(-tr['shake'], tr['shake']) * K
        # bóng đất
        air = max(0.0, (ground - feet_y) / (H * .3)); sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0)); rw = .17 * H * (1 - .35 * min(1, air))
        ImageDraw.Draw(sh).ellipse((x - rw, ground - .015 * H, x + rw, ground + .02 * H), fill=(150, 110, 90, int(120 * (1 - .5 * min(1, air)))))
        canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6 * K)))
        px, py = x + sh_off, feet_y
        if abs(rot) > .01:
            r = math.radians(rot); cxr, cyr = w / 2 - ax, -h / 2; im = im.rotate(-rot, expand=True, resample=Image.BICUBIC)
            nx = cxr * math.cos(r) - cyr * math.sin(r); ny = cxr * math.sin(r) + cyr * math.cos(r)
            left, top = int(px + nx - im.width / 2), int(py + ny - im.height / 2)
        else: left, top = int(px - ax), int(py - h)
        canvas.alpha_composite(im, (left, top)) if 0 <= left < W and 0 <= top < H else canvas.alpha_composite(im, (max(0, left), max(0, top)), (max(0, -left), max(0, -top)))
        def anchor(name):
            axx, ayy = pose.anchors.get(name, pose.anchors['chest']); lx = (axx - pose.bbox[0]) * s * sx; ly = (ayy - pose.bbox[1]) * s * sy
            if flip: lx = w - lx
            return (px - ax + lx, py - h + ly)
        fx_layer_info[ci] = anchor
        return dict(emotion=emo, pose=pose.name, mouth=mouth)

    def render(self, t_global):
        i, sc = self.p.scene_at(t_global); t = t_global - sc['start']; K, W, H = self.K, self.W, self.H
        scene = self.bg(i); fxl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fxl); anchors = {}
        for ci in range(len(sc.get('characters', []))): self.draw_character(scene, sc, ci, t, anchors)
        rng = random.Random(int(t_global * 1000))
        for f in sc['_fx']:
            u = (t - f['t']) / max(f.get('dur', .6), 1e-6)
            if not 0 <= u <= 1 or f['type'] not in effects.EFFECTS: continue
            at = f.get('at', 'chest'); an = anchors.get(f.get('char', 0))
            if at == 'screen': ax_, ay_ = f.get('x', .5) * W, f.get('y', .5) * H
            elif an: ax_, ay_ = an(at)
            else: continue
            ctx = dict(x=ax_ + f.get('dx', 0) * K, y=ay_ + f.get('dy', 0) * K, k=K, rng=rng)
            effects.EFFECTS[f['type']](d, u, ctx, **{k: v for k, v in f.items() if k in ('size', 'n', 'spin', 'radius', 'text')})
        scene.alpha_composite(fxl)
        cam = camera.sample(sc.get('camera'), t, sc['duration']); scene = camera.apply(scene, cam, K, rng)
        # chữ (không chịu zoom camera)
        side = sc.get('text_side', 'auto'); chx = sc.get('characters', [{}])[0].get('x', .3) if sc.get('characters') else .3
        area = [.5, .12, .96, .74] if (side == 'right' or (side == 'auto' and chx < .5)) else [.04, .12, .5, .74]
        bboxes = []
        for dlg in sc['_dlg']:
            if dlg['t'] <= t < dlg['t'] + dlg['dur'] and dlg.get('text') and dlg.get('show', True):
                bboxes.append(txt.draw(scene, dlg, t - dlg['t'], dlg['dur'], K, area, rng))
        for cap in sc.get('captions', []):
            if cap['t'] <= t < cap['t'] + cap['dur']: bboxes.append(txt.draw(scene, cap, t - cap['t'], cap['dur'], K, cap.get('area') or area, rng))
        self._last_bboxes = bboxes
        # chuyển cảnh vào
        tr = sc.get('transition') or {}; td = tr.get('dur', .0)
        if i > 0 and td and t < td and tr.get('type', 'cut') != 'cut':
            u = t / td; prev = self.render(sc['start'] - 1e-3) if tr['type'] in ('slide',) else None
            if tr['type'] == 'flash': ov = Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - u) ** 1.5))); scene.alpha_composite(ov)
            elif tr['type'] == 'slide':
                off = int(W * (1 - ease('out_cubic', u))); out = prev.copy(); out.paste(scene, (off, 0)); scene = out
            elif tr['type'] == 'zoom':
                z = 1 + .6 * (1 - ease('out_cubic', u)); scene = camera.apply(scene, dict(zoom=z, px=0, py=0, rot=0, shake=0, focus=(.5, .5)), K, rng)
                ov = Image.new('RGBA', (W, H), (255, 255, 255, int(160 * (1 - u)))); scene.alpha_composite(ov)
        return scene

    # ---- âm thanh: thoại + SFX + nhạc nền → một file wav
    def audio_events(self):
        ev = []
        for sc in self.p.scenes:
            for d in sc.get('dialogue', []):
                if d.get('audio'): ev.append((sc['start'] + d['t'], self.p.path(d['audio']), d.get('vol', 1.0)))
            for s in sc.get('sfx', []): ev.append((sc['start'] + s['t'], self.p.path(s['file']), s.get('vol', .7)))
        return ev


def encode(renderer, out_path, jobs=1, quiet=False, preview_only=None):
    p = renderer.p; fps = renderer.fps; n = int(p.total * fps); W, H = renderer.size
    silent = os.path.join(tempfile.gettempdir(), 'tex-silent.mp4')
    pr = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', silent], stdin=subprocess.PIPE)
    frames = range(n) if preview_only is None else preview_only
    if jobs > 1:
        import multiprocessing as mp
        with mp.get_context('spawn').Pool(jobs, initializer=_init, initargs=(p.spec, p.base, renderer.size, fps)) as pool:
            for k, b in enumerate(pool.imap(_work, frames, chunksize=8)):
                pr.stdin.write(b)
                if not quiet and k % 150 == 0: print(f'  khung {k}/{len(frames)}', flush=True)
    else:
        for k, f in enumerate(frames):
            pr.stdin.write(renderer.render(f / fps).convert('RGB').tobytes())
            if not quiet and k % 150 == 0: print(f'  khung {k}/{len(frames)}', flush=True)
    pr.stdin.close(); pr.wait()
    ev = [e for e in renderer.audio_events() if os.path.exists(e[1])]; music = p.meta.get('music')
    cmd = [FF, '-y', '-loglevel', 'error', '-i', silent]
    for _, f, _ in ev: cmd += ['-i', f]
    if music and os.path.exists(p.path(music['file'])): cmd += ['-stream_loop', '-1', '-i', p.path(music['file'])]
    inputs = len(ev) + (1 if music and os.path.exists(p.path(music['file'])) else 0)
    if inputs:
        fc = ''.join(f'[{k + 1}:a]adelay={int(t * 1000)}|{int(t * 1000)},volume={v}[a{k}];' for k, (t, f, v) in enumerate(ev))
        mix = ''.join(f'[a{k}]' for k in range(len(ev)))
        if len(ev) != inputs: fc += f'[{len(ev) + 1}:a]volume={music.get("vol", .15)},atrim=0:{p.total}[bgm];'; mix += '[bgm]'
        fc += f'{mix}amix=inputs={inputs}:normalize=0,volume=0.85,alimiter=limit=0.89,atrim=0:{p.total}[aout]'
        cmd += ['-filter_complex', fc, '-map', '0:v', '-map', '[aout]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', out_path]
    else: cmd += ['-c', 'copy', out_path]
    subprocess.run(cmd, check=True); return out_path


_R = None
def _init(spec, base, size, fps):
    global _R
    pj = Project(spec); pj.base = base; _R = Renderer(pj, size=size, fps=fps)
def _work(f): return _R.render(f / _R.fps).convert('RGB').tobytes()
