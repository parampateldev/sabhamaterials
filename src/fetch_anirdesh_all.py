"""Pull every kirtan from Anirdesh (not only those with audio, video or translation).

Writes an/kirtans_full.json. Prarthana and Dhoon entries from it feed the Prarthana and Dhun sections.
Run: python3 fetch_anirdesh_all.py
"""
import json, os, subprocess, collections
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
B = "https://anirdesh.com/kirtan/"
idx = json.load(open(os.path.join(HERE, "an", "kirtan_index.json"), encoding="utf8"))
have = {(x["part"], x["no"]) for x in idx}
# pick up anything new on the site
for cat in ["Prarthana", "Dhoon", "Prabhatiya", "Dhun"]:
    r = subprocess.run(["curl", "-s", "--max-time", "30", "-X", "POST", "-d", f"part=&lang=EN&category={cat}&order=No", B + "getCats-Kirtan-List.php"], capture_output=True)
    try:
        for it in json.loads(r.stdout):
            k = (it["Part"], it["No"])
            if k not in have:
                have.add(k); idx.append({"audio": it["audio"], "video": it["video"], "translation": it["translation"], "part": it["Part"], "no": it["No"], "title": it["Title"]})
    except Exception:
        pass
def one(x):
    for _ in range(4):
        r = subprocess.run(["curl", "-s", "--max-time", "30", B + f"getkirtan.php?part={x['part']}&no={x['no']}"], capture_output=True)
        try:
            d = json.loads(r.stdout); break
        except Exception: d = None
    if not d: return None
    return {"part": x["part"], "no": x["no"], "title": d["title_en"], "titleGu": d["title_gu"], "writer": d.get("writer_en") or "",
            "cat": d.get("category_en") or "", "gu": [l for l in d["gujarati"].split("\n") if l.strip()], "rm": [l for l in d["english"].split("\n") if l.strip()],
            "av": [x["audio"], x["video"], x["translation"]], "videos": d.get("videos")}
with ThreadPoolExecutor(10) as ex: ks = [k for k in ex.map(one, idx) if k]
json.dump(ks, open(os.path.join(HERE, "an", "kirtans_full.json"), "w"), ensure_ascii=False)
print(len(idx), len(ks), collections.Counter(k["cat"] for k in ks).most_common(60))
