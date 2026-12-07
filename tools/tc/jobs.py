"""Danh sách việc render (shot dài trước): in 'tc_pN.py <shot> <phần>' mỗi dòng, kết thúc dòng bằng LF (không CRLF)."""
import json, os, sys
e = json.load(open(f"output/tai-chinh/{os.environ.get('TC_EP', 'ep01')}/expected.json"))
for k, n in sorted(e.items(), key=lambda kv: -kv[1]):
    o, sh = k.split("|")
    s = f"tc_{o}.py"
    sys.stdout.buffer.write((s + " " + sh + " " + o + "\n").encode())
