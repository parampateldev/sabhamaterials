import json, subprocess, os, re, unicodedata
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
B = "https://anirdesh.com/kirtan/"
idx = json.load(open(os.path.join(HERE, "an", "kirtan_index.json"), encoding="utf8"))
sel = [x for x in idx if x["audio"] or x["video"] or x["translation"]]
print(len(idx), len(sel))
def one(x):
    for _ in range(3):
        r = subprocess.run(["curl", "-s", "--max-time", "30", B + f"getkirtan.php?part={x['part']}&no={x['no']}"], capture_output=True)
        try:
            d = json.loads(r.stdout); break
        except Exception: d = None
    if not d: return None
    return {"part": x["part"], "no": x["no"], "title": d["title_en"], "titleGu": d["title_gu"], "writer": d.get("writer_en") or "",
            "cat": d.get("category_en") or "", "gu": [l for l in d["gujarati"].split("\n") if l.strip()], "rm": [l for l in d["english"].split("\n") if l.strip()],
            "av": [x["audio"], x["video"], x["translation"]], "videos": d.get("videos")}
with ThreadPoolExecutor(8) as ex: ks = [k for k in ex.map(one, sel) if k]
json.dump(ks, open(os.path.join(HERE, "an", "kirtans_all.json"), "w"), ensure_ascii=False)
import collections
print(len(ks), collections.Counter(k["cat"] for k in ks).most_common(30))
print([k["videos"] for k in ks if k["videos"]][:3])
