"""Collect Anirdesh's own groupings (festival, raag, category, writer) for every kirtan, and find kirtans missing from kirtans_full.json.

Writes an/kirtan_meta.json: {"part-no": {"utsav": [...], "raag": [...], "cats": [...]}} and an/kirtan_missing.json.
Run: python3 fetch_anirdesh_meta.py
"""
import json, os, re, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
B = "https://anirdesh.com/kirtan/"
s = open(os.path.join(HERE, "an", "live_data.js"), encoding="utf8").read()
L = {}
for m in re.finditer(r'^(\w+)\.en = (\[.*?\]);\s*$', s, re.M):
    L[m.group(1)] = json.loads(m.group(2))
def post(ep, body):
    for _ in range(4):
        r = subprocess.run(["curl", "-s", "--max-time", "40", "-X", "POST", "-d", body, B + ep], capture_output=True)
        try: return json.loads(r.stdout)
        except Exception: pass
    return []
jobs = []
for c in L["categories"]: jobs.append(("cats", c["category"], "getCats-Kirtan-List.php", f"part=&lang=EN&category={c['category']}&order=No"))
for c in L["utsavs"]: jobs.append(("utsav", c["utsav"], "getUtsavs-Kirtan-List.php", f"part=&lang=EN&utsav={c['utsav']}&order=No"))
for c in L["raags"]: jobs.append(("raag", c["raag"], "getRaag-kirtan-list.php", f"raag={c['raag_id']}&part=&lang=EN&order=No"))
for c in L["writers"]: jobs.append(("writer", c["writer"], "getWriters-Kirtan-List.php", f"part=&lang=EN&writer={c['writer']}&order=No"))
def run(j):
    kind, name, ep, body = j
    items = post(ep, body.replace(" ", "%20").replace("&", "&") if False else body)
    return kind, name, items if isinstance(items, list) else []
meta, seen = {}, {}
with ThreadPoolExecutor(8) as ex:
    for kind, name, items in ex.map(run, jobs):
        for it in items:
            k = f"{it['Part']}-{it['No']}"
            seen[k] = it
            meta.setdefault(k, {}).setdefault(kind, []).append(name)
        print(kind, name, len(items))
json.dump(meta, open(os.path.join(HERE, "an", "kirtan_meta.json"), "w"), ensure_ascii=False)
have = {f"{k['part']}-{k['no']}" for k in json.load(open(os.path.join(HERE, "an", "kirtans_full.json"), encoding="utf8"))}
miss = [seen[k] for k in seen if k not in have]
json.dump(miss, open(os.path.join(HERE, "an", "kirtan_missing.json"), "w"), ensure_ascii=False)
print("total seen", len(seen), "have", len(have), "missing", len(miss))
