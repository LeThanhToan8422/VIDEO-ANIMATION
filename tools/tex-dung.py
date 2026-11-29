"""Dựng video từ cảnh JSON bằng hệ thống tools/tex.
  python tools/tex-dung.py <cảnh.json> [--mode preview|draft|final] [--ra output/x.mp4] [--jobs N] [--khung 1.2,3.4,...] [--qc] [--bo-qua-qc]
  --khung: chỉ lưu vài khung tĩnh để xem (output/tex-khung/), không dựng video
  --qc: kiểm tra nhịp/chữ/âm thanh/thông số sau khi dựng (luôn kiểm nhịp trước khi dựng)
Chế độ: preview 640×360 @15 · draft 1280×720 @24 · final 1920×1080 @30."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tex import scene as S, qc


def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    path = a[0]; mode = a[a.index('--mode') + 1] if '--mode' in a else 'draft'
    jobs = int(a[a.index('--jobs') + 1]) if '--jobs' in a else 1
    P = S.Project(path); R = S.Renderer(P, mode=mode)
    name = P.meta.get('name', os.path.splitext(os.path.basename(path))[0]); out = a[a.index('--ra') + 1] if '--ra' in a else os.path.join(S.ROOT, 'output', f'{name}-{mode}.mp4')
    items = qc.rhythm(P)
    print(qc.report(items))
    if '--khung' in a:
        d = os.path.join(S.ROOT, 'output', 'tex-khung'); os.makedirs(d, exist_ok=True)
        for t in [float(x) for x in a[a.index('--khung') + 1].split(',')]:
            R.render(t).convert('RGB').save(os.path.join(d, f'{name}-{t:05.2f}.png'))
        print('đã lưu khung vào', d); return
    os.makedirs(os.path.dirname(out), exist_ok=True)
    S.encode(R, out, jobs=jobs); print('→', out)
    if '--qc' in a:
        items += qc.text_fit(R) + qc.file_specs(out, R.size, R.fps, P.total) + qc.audio_check(out) + qc.static_runs(out)
        rp = os.path.splitext(out)[0] + '-qc.md'; print(qc.report(items, rp)); print('báo cáo:', rp)


if __name__ == '__main__':
    main()
