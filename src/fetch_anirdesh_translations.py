"""Fetch Anirdesh's line by line English translations (the Translation tab) for every kirtan that has one.

Writes an/kirtan_trans.json: {"part-no": [[transliterated line, English meaning], ...]}
Run: python3 fetch_anirdesh_translations.py
"""
import json, os, re, subprocess, html
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
B = "https://anirdesh.com/kirtan/"
ks = json.load(open(os.path.join(HERE, "an", "kirtans_full.json"), encoding="utf8"))
todo = [k for k in ks if k["av"][2]]
def strip(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()
def one(k):
    for _ in range(4):
        r = subprocess.run(["curl", "-s", "--max-time", "30", B + f"get_study.php?type=Translation&part={k['part']}&no={k['no']}"], capture_output=True)
        try: d = json.loads(r.stdout); break
        except Exception: d = None
    if not d or not isinstance(d, list): return None
    out = []
    for item in d:
        txt = item.get("english") or ""
        parts = re.findall(r'<p class="text_en_(line|meaning)">(.*?)</p>', txt, re.S)
        line = None
        for kind, body in parts:
            if kind == "line": line = strip(body)
            elif line is not None: out.append([line, strip(body)]); line = None
    return f"{k['part']}-{k['no']}", out
with ThreadPoolExecutor(10) as ex: res = dict(r for r in ex.map(one, todo) if r and r[1])
json.dump(res, open(os.path.join(HERE, "an", "kirtan_trans.json"), "w"), ensure_ascii=False)
print(len(todo), len(res), sum(len(v) for v in res.values()), "lines")
