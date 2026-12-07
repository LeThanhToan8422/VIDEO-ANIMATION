"""In số khung kỳ vọng của một shot: python tools/tc/expected.py <phần p1..p7> <shot>"""
import json, os, sys
print(json.load(open(f"output/tai-chinh/{os.environ.get('TC_EP', 'ep01')}/expected.json")).get(f"{sys.argv[1]}|{sys.argv[2]}", 0))
