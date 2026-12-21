"""Fetch the kirtans that the category, festival, raag and writer lists show but kirtans_full.json lacks, and merge them in.
Run after fetch_anirdesh_meta.py.
"""
import json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
B = "https://anirdesh.com/kirtan/"
full = json.load(open(os.path.join(HERE, "an", "kirtans_full.json"), encoding="utf8"))
miss = json.load(open(os.path.join(HERE, "an", "kirtan_missing.json"), encoding="utf8"))
def one(x):
    for _ in range(4):
        r = subprocess.run(["curl", "-s", "--max-time", "30", B + f"getkirtan.php?part={x['Part']}&no={x['No']}"], capture_output=True)
        try: d = json.loads(r.stdout); break
        except Exception: d = None
    if not d: return None
    return {"part": x["Part"], "no": x["No"], "title": d["title_en"], "titleGu": d["title_gu"], "writer": d.get("writer_en") or "",
            "cat": d.get("category_en") or "", "gu": [l for l in d["gujarati"].split("\n") if l.strip()], "rm": [l for l in d["english"].split("\n") if l.strip()],
            "av": [x["audio"], x["video"], x["translation"]], "videos": d.get("videos"), "hindi": d.get("hindi")}
with ThreadPoolExecutor(10) as ex: add = [k for k in ex.map(one, miss) if k]
have = {(k["part"], k["no"]) for k in full}
full += [k for k in add if (k["part"], k["no"]) not in have]
json.dump(full, open(os.path.join(HERE, "an", "kirtans_full.json"), "w"), ensure_ascii=False)
print(len(miss), len(add), "now", len(full))
