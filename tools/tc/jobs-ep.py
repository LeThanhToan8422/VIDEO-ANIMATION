"""Danh sách việc render một tập có cảnh riêng ở tools/blender/<tập>/pN.py: in '<tập>/pN.py <shot> pN' (shot dài trước). LF, không CRLF."""
import json, os, sys
EP = os.environ.get("TC_EP", "ep02"); e = json.load(open(f"output/tai-chinh/{EP}/expected.json"))
for k, n in sorted(e.items(), key=lambda kv: -kv[1]):
    o, sh = k.split("|"); sys.stdout.buffer.write((f"{EP}/{o}.py {sh} {o}\n").encode())
