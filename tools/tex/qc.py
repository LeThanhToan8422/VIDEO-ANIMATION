"""Kiểm tra chất lượng tự động: (1) nhịp thị giác từ dữ liệu cảnh — khoảng không đổi quá lâu; (2) chữ tràn lề an toàn; (3) âm thanh (đỉnh, độ to); (4) thông số file xuất; (5) đoạn hình ĐỨNG YÊN quá lâu (đo chênh lệch khung).
Báo cáo: danh sách {'level': 'lỗi'|'cảnh báo'|'ok', 'msg': ...}. Không thay thế mắt người: chỉ bắt lỗi đo được."""
import re, subprocess
import numpy as np
from . import scene as S

GAP_WARN, GAP_ERR = 4.0, 6.0


def change_times(project):
    """mốc giây (toàn cục) có thay đổi thị giác: đầu cảnh, đổi dáng/cảm xúc/hành động, hiệu ứng, chữ mới, mốc camera, thay đổi lớn của camera"""
    ts = []
    for sc in project.scenes:
        s0 = sc['start']; ts.append(s0)
        for ch in sc.get('characters', []):
            prev = None
            for e in ch['timeline']:
                key = (e.get('pose'), e.get('emotion'), e.get('action'))
                if prev is not None and key != prev: ts.append(s0 + e['t'])
                prev = key
                if e.get('x_to') is not None and e['x_to'] != e.get('x', ch.get('x')): ts += [s0 + e['t'] + k * .5 for k in range(int(e.get('x_dur', 1.0) / .5) + 1)]
                if e.get('action') in ('walk', 'run', 'laugh', 'cry', 'tremble', 'talk'): ts += [s0 + e['t'] + k * 1.0 for k in range(int(max(0.0, e.get('dur', 0) or 0)) + 1)]
        ts += [s0 + f['t'] for f in sc.get('effects', [])] + [s0 + d['t'] for d in sc.get('dialogue', [])] + [s0 + c['t'] for c in sc.get('captions', [])]
        cam = sc.get('camera') or {}; ts += [s0 + k['t'] for k in cam.get('keys', [])]
        if cam.get('preset') in ('quick_zoom', 'reaction_zoom', 'impact_shake', 'comedic_shake'): ts.append(s0)
        for d in sc.get('dialogue', []):            # thoại dài: coi mỗi ~2,6 giây là một nhịp chữ/mặt (mặt đổi theo lip-sync, chữ nhấn từng từ)
            dur = d.get('dur') or 0
            ts += [s0 + d['t'] + k * 2.6 for k in range(1, int(dur / 2.6) + 1)]
    return sorted(set(round(t, 3) for t in ts))


def rhythm(project):
    out = []; ts = [0.0] + change_times(project) + [project.total]; ts = sorted(set(ts))
    gaps = [(b - a, a, b) for a, b in zip(ts, ts[1:])]
    worst = max(gaps)
    for g, a, b in gaps:
        if g > GAP_ERR: out.append(dict(level='lỗi', msg=f'{a:.1f}s–{b:.1f}s ({g:.1f}s) không có thay đổi thị giác (> {GAP_ERR}s)'))
        elif g > GAP_WARN: out.append(dict(level='cảnh báo', msg=f'{a:.1f}s–{b:.1f}s ({g:.1f}s) lâu không đổi (> {GAP_WARN}s)'))
    if not out: out.append(dict(level='ok', msg=f'nhịp thị giác: khoảng đổi dài nhất {worst[0]:.1f}s (≤ {GAP_WARN}s)'))
    return out


def text_fit(renderer, samples=3):
    """vẽ vài khung giữa mỗi thoại, kiểm bbox chữ nằm trong lề an toàn 4%"""
    p = renderer.p; out = []; W, H = renderer.size; m = .04; bad = 0
    for sc in p.scenes:
        for d in sc.get('dialogue', []) + sc.get('captions', []):
            if not d.get('text'): continue
            dur = d.get('dur') or 2.0
            for k in range(1, samples + 1):
                tt = sc['start'] + d['t'] + dur * k / (samples + 1); renderer.render(tt)
                for bb in renderer._last_bboxes:
                    if bb[0] < W * m or bb[2] > W * (1 - m) or bb[1] < H * m or bb[3] > H * (1 - m):
                        bad += 1; out.append(dict(level='cảnh báo', msg=f'chữ tràn lề an toàn ở {tt:.1f}s ({d["text"][:30]}…)')); break
    if not bad: out.append(dict(level='ok', msg='chữ nằm trong lề an toàn'))
    return out


def audio_check(path, ff=S.FF):
    r = subprocess.run([ff, '-i', path, '-af', 'volumedetect', '-vn', '-f', 'null', '-'], capture_output=True, text=True); t = r.stderr
    mx = re.search(r'max_volume:\s*(-?[\d.]+) dB', t); mean = re.search(r'mean_volume:\s*(-?[\d.]+) dB', t); out = []
    if not mx: return [dict(level='cảnh báo', msg='không đo được âm thanh (có thể không có tiếng)')]
    mxv, mv = float(mx.group(1)), float(mean.group(1))
    if mxv > -0.3: out.append(dict(level='lỗi', msg=f'âm thanh có thể vỡ: đỉnh {mxv} dB'))
    if mv < -30: out.append(dict(level='cảnh báo', msg=f'âm thanh nhỏ: trung bình {mv} dB'))
    if not out: out.append(dict(level='ok', msg=f'âm thanh ổn: đỉnh {mxv} dB, trung bình {mv} dB'))
    return out


def file_specs(path, size, fps, dur, ff=S.FF):
    t = subprocess.run([ff, '-i', path], capture_output=True, text=True).stderr; out = []
    m = re.search(r'Video:.*?(\d{3,4})x(\d{3,4}).*?(\d+(?:\.\d+)?) fps', t); d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', t)
    if m and (int(m.group(1)), int(m.group(2))) != tuple(size): out.append(dict(level='lỗi', msg=f'kích thước {m.group(1)}x{m.group(2)} ≠ {size}'))
    if m and abs(float(m.group(3)) - fps) > .6: out.append(dict(level='lỗi', msg=f'fps {m.group(3)} ≠ {fps}'))
    if d:
        sec = int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3))
        if abs(sec - dur) > .3: out.append(dict(level='cảnh báo', msg=f'độ dài {sec:.2f}s ≠ {dur:.2f}s'))
    if 'Audio:' not in t: out.append(dict(level='cảnh báo', msg='không có luồng âm thanh'))
    if not out: out.append(dict(level='ok', msg=f'thông số file đúng: {size[0]}x{size[1]} @ {fps} fps, {dur:.1f}s'))
    return out


def static_runs(path, ff=S.FF, fps=5, thr=0.9, max_static=3.0):
    """đọc video nhỏ xám 64×36 ở 5 fps; chuỗi khung gần như giống nhau > max_static giây = cảnh báo đứng yên"""
    r = subprocess.run([ff, '-v', 'error', '-i', path, '-vf', f'fps={fps},scale=64:36,format=gray', '-f', 'rawvideo', '-'], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8); n = len(a) // (64 * 36)
    if n < 2: return []
    a = a[: n * 64 * 36].reshape(n, -1).astype(np.int16); d = np.abs(np.diff(a, axis=0)).mean(1); out = []; run = 0
    for i, v in enumerate(d):
        run = run + 1 if v < thr else 0
        if run == int(max_static * fps): out.append(dict(level='cảnh báo', msg=f'hình gần như đứng yên từ ~{(i - run + 1) / fps:.1f}s (> {max_static}s)'))
    return out or [dict(level='ok', msg=f'không có đoạn hình đứng yên > {max_static}s')]


def report(items, path=None):
    lines = ['# Báo cáo kiểm tra', ''] + [f"- [{i['level']}] {i['msg']}" for i in items]
    if path: open(path, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    return '\n'.join(lines)
