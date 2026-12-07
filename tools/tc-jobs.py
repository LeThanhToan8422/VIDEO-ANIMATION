"""Danh sách việc render (shot dài trước): in 'tc_pN.py <shot> <phần>' mỗi dòng, kết thúc dòng bằng LF (không CRLF)."""
import json, sys
e = json.load(open("output/tc/expected.json"))
for k, n in sorted(e.items(), key=lambda kv: -kv[1]):
    o, sh = k.split("|")
    s = "tc_p1.py" if o == "ep01v2" else f"tc_{o}.py"
    sys.stdout.buffer.write((s + " " + sh + " " + o + "\n").encode())
