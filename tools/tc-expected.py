"""In số khung kỳ vọng của một shot: python tools/tc-expected.py <phần|ep01v2> <shot>"""
import json, sys
print(json.load(open("output/tc/expected.json")).get(f"{sys.argv[1]}|{sys.argv[2]}", 0))
