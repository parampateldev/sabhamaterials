"""Match titles of the BAPS Kirtan Channel uploads to kirtans, writing an/yt_matches.json for review.
Run: python3 match_yt.py
"""
import json, re, unicodedata, difflib, os
H = os.path.dirname(os.path.abspath(__file__))
yt = json.load(open(H + "/an/yt_channel_kirtan.json"))
ks = json.load(open(H + "/../public/data/kirtans.json"))
def lat(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^a-z ]", " ", s)
    s = s.replace("aa", "a").replace("ee", "i").replace("oo", "u").replace("ii", "i").replace("uu", "u").replace("w", "v")
    return re.sub(r"\s+", " ", s).strip()
def gu(s): return re.sub(r"[^\u0A80-\u0AFF ]", "", s.replace("્", "")).replace("ં", "").replace("ઁ", "").strip()
def segs(t): return [x.strip() for x in re.split(r"\s\|\s|\s-\s|\|", t) if x.strip()]
def score(a, b, words):
    if not a or not b: return 0
    bw = b.split(); best = 0
    for n in range(max(1, len(a.split()) - 1), len(a.split()) + 2):
        best = max(best, difflib.SequenceMatcher(None, a, " ".join(bw[:n])).ratio())
    return best
have = {k["v"] for k in ks if k["v"]}
byid = {k["id"]: k for k in ks}
SKIP = re.compile(r"\b(arti|dhun|dhoon|diksha|prabhatiya|mangalacharan|manglacharan|playlist kirtan|namavali|dhanpujan)\b", re.I)
accept, review = {}, []
for vid, title, dur in yt:
    if vid in have or SKIP.search(title.split("|")[0]): continue
    lats = [sg for sg in segs(title) if not re.search(r"[\u0A80-\u0AFF\u0900-\u097F]", sg) and len(sg.split()) <= 8]
    if not lats: continue
    c = lat(lats[0])
    if len(c.split()) < 2: continue
    best = (0, None)
    for k in ks:
        sc = score(c, lat(k["t"]), 0)
        if sc > best[0]: best = (sc, k["id"])
    if best[0] >= 0.9:
        k = byid[best[1]]
        if k["v"] or best[1] in accept: continue
        accept[best[1]] = vid
        review.append((round(best[0], 2), title[:55], k["t"][:45], k["c"]))
json.dump(accept, open(H + "/an/yt_accept.json", "w"))
for r in review: print(*r, sep=" | ")
print(len(accept), "accepted of", len(yt), "channel videos;", len(have & {v[0] for v in yt}), "already linked from Anirdesh")
