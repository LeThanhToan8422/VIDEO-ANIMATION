"""Lip-sync thực dụng từ file giọng: phát hiện có tiếng nói (ngưỡng im lặng, giữ đuôi) + độ to → độ mở miệng 0 (ngậm) / 1 (mở vừa) / 2 (mở to) theo từng khung hình.
KHÔNG phải nhận dạng âm vị (chưa có công cụ tiếng Việt đáng tin); miệng ngậm hẳn khi im lặng, không đóng/mở đều đặn. Có thể ghi đè tay:
  {"lipsync":{"silence":0.03,"hold_ms":70,"loud":0.55,"override":[{"t0":1.2,"t1":1.5,"level":2}]}}"""
import json, os, hashlib
import numpy as np

try: import soundfile as sf
except Exception: sf = None

CACHE = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')), '.cache', 'tex-lipsync')


def envelope(path, fps=60):
    if sf is None: raise RuntimeError('cần soundfile (có trong .venv-tts)')
    x, sr = sf.read(path); x = x if x.ndim == 1 else x.mean(1); hop = int(sr / fps)
    n = len(x) // hop; e = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1)); return e, fps


def levels(path, cfg=None, fps=30):
    """trả mảng độ mở miệng (0/1/2) tại `fps` khung/giây"""
    cfg = cfg or {}; thr = cfg.get('silence', .03); hold = int(cfg.get('hold_ms', 70) / 1000 * fps); loud = cfg.get('loud', .55)
    key = hashlib.sha1(f'{path}|{os.path.getmtime(path)}|{json.dumps(cfg, sort_keys=True)}|{fps}'.encode()).hexdigest()[:14]; cf = os.path.join(CACHE, key + '.json')
    if os.path.exists(cf) and not cfg.get('override'): return np.array(json.load(open(cf)))
    e, efps = envelope(path, 60); pk = np.percentile(e, 98) or 1.0; e = e / pk
    n = int(len(e) / efps * fps) + 1; out = np.zeros(n, int); sm = np.zeros(n)
    for i in range(n):
        seg = e[int(i / fps * efps): max(int(i / fps * efps) + 1, int((i + 1) / fps * efps))]; sm[i] = seg.max() if len(seg) else 0
    act = sm > thr; last = -99
    for i in range(n):                       # giữ đuôi để miệng không chớp trong khoảng nghỉ rất ngắn giữa các âm tiết
        if act[i]: last = i
        if i - last <= hold and last >= 0: out[i] = 1
    for i in range(n):
        if act[i] and sm[i] > loud: out[i] = 2
    for i in range(1, n - 1):                # khử nhấp nháy: không để 1 khung lẻ loi
        if out[i] != out[i - 1] and out[i] != out[i + 1] and out[i - 1] == out[i + 1]: out[i] = out[i - 1]
    for o in cfg.get('override', []):
        out[int(o['t0'] * fps): int(o['t1'] * fps)] = o['level']
    os.makedirs(CACHE, exist_ok=True)
    if not cfg.get('override'): json.dump(out.tolist(), open(cf, 'w'))
    return out
