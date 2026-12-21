"""Builds public/data/kirtans.json from an/kirtans_full.json, an/kirtan_meta.json and the checked YouTube channels.

Videos come only from Anirdesh's own links and only when the channel is a BAPS one (checked with YouTube's public oEmbed).
Run: python3 prep_kirtans.py
"""
import json, os, re, html, collections, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import transalign
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
DIG = "૦-૯0-9"
def unh(s): return html.unescape(s).replace("꠶", "").replace("°", "").replace("​", "")
END = re.compile(r"^(.*?)[\s\-\.…]*[\(\[॥]*\s*([%s]+)\s*[\)\]॥]*\s*$" % DIG)
TEK = re.compile(r"^(.*?)[\s\-\.…]*\(?(ટેક|ṭek\.?|tek|ધ્રુવ|dhruv)\)?\s*$", re.I)
RAAG = re.compile(r"^\s*(રાગ|રાગઃ|Rāg|Raag|Rag)\s*[:：]\s*(.*)$", re.I)
def split_verses(lines):
    out, cur = [], []
    for l in lines:
        l = re.sub(r"\s+", " ", unh(l)).strip()
        if not l: continue
        m = TEK.match(l); n = END.match(l) if not m else None
        if m: cur.append(m.group(1).strip()); out.append(["R", cur]); cur = []
        elif n and n.group(1).strip(): cur.append(n.group(1).strip()); out.append([None, cur]); cur = []
        elif n: out.append([None, cur]) if cur else None; cur = []
        else: cur.append(l)
    if cur: out.append([None, cur])
    return out
def clean(lines):
    rg, out = "", []
    for l in lines:
        m = RAAG.match(unh(l))
        if m and not out and not rg: rg = m.group(2).strip(); continue
        out.append(l)
    return out, rg
# ---- video channels ----
ks = json.load(open(H + "/an/kirtans_full.json", encoding="utf8"))
meta = json.load(open(H + "/an/kirtan_meta.json", encoding="utf8"))
CACHE = H + "/an/yt_oembed.json"
cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
ids = sorted({m.group(1) for k in ks for v in (k.get("videos") or []) for m in [re.search(r"embed/([\w-]{11})", v)] if m} - set(cache))
def oe(i):
    for _ in range(3):
        r = subprocess.run(["curl", "-s", "--max-time", "20", f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={i}&format=json"], capture_output=True)
        try: j = json.loads(r.stdout); return i, [j["author_name"], j["title"]]
        except Exception: pass
    return i, None
with ThreadPoolExecutor(8) as ex:
    for i, r in ex.map(oe, ids): cache[i] = r
json.dump(cache, open(CACHE, "w"), ensure_ascii=False)
def baps(i):
    a = (cache.get(i) or [""])[0]
    return a.startswith("BAPS")
PREF = ["BAPS Kirtan Channel", "BAPS Swaminarayan Sanstha - Topic"]
def pick(k):
    got = []
    for v in (k.get("videos") or []):
        m = re.search(r"embed/([\w-]{11})", v)
        if m and baps(m.group(1)): got.append(m.group(1))
    got.sort(key=lambda i: PREF.index(cache[i][0]) if cache[i][0] in PREF else 9)
    return got[0] if got else ""
ACC = json.load(open(H + "/an/yt_accept.json")) if os.path.exists(H + "/an/yt_accept.json") else {}
# ---- build ----
def logical(lines):
    """Group wrapped lines: a line that starts with spaces continues the line before it."""
    out = []
    for l in lines:
        if not l.strip(): continue
        t = re.sub(r"\s+", " ", unh(l)).strip()
        if out and re.match(r"^\s+", l): out[-1].append(t)
        else: out.append([t])
    return out
def strip_mark(phys):
    """Remove a trailing verse number or tek marker from the last physical line. Returns (lines, tag)."""
    last = phys[-1]
    m = TEK.match(last)
    if m: return phys[:-1] + [m.group(1).strip()], "R"
    n = END.match(last)
    if n and n.group(1).strip(): return phys[:-1] + [n.group(1).strip()], "N"
    return phys, None
def verses_of(logi):
    vs, cur = [], []
    for ph in logi:
        ph2, tag = strip_mark(ph)
        cur.append(ph2)
        if tag: vs.append((tag, cur)); cur = []
    if cur: vs.append(("N", cur))
    return vs
res, tiers = [], collections.Counter()
ks.sort(key=lambda k: (k['part'], k['no']))
for k in ks:
    gl, rg1 = clean(k["gu"]); rl, rg2 = clean(k["rm"])
    g, r = split_verses(gl), split_verses(rl)
    while g and r and len(g[0][1]) == 1 and g[0][1][0].startswith("(") and len(r[0][1]) == 1 and r[0][1][0].startswith("("): g, r = g[1:], r[1:]
    vs = []
    key = f"{k['part']}-{k['no']}"
    if g and len(g) == len(r) and all(a[0] == b[0] for a, b in zip(g, r)):
        n = 0
        for a, b in zip(g, r):
            if a[0] == "R": tag = "R"
            else: n += 1; tag = n
            vs.append([tag, a[1], b[1]])
        tiers["verse"] += 1
    else:
        gv = verses_of(logical(gl)); rlog = logical(rl)
        if sum(len(v[1]) for v in gv) == len(rlog) and gv:
            i, n = 0, 0
            for tag, lines in gv:
                part = rlog[i:i + len(lines)]; i += len(lines)
                part[-1], _ = strip_mark(part[-1])
                if tag == "R": t = "R"
                else: n += 1; t = n
                vs.append([t, [x for ph in lines for x in ph], [x for ph in part for x in ph]])
            tiers["logical"] += 1
        else:
            fg = [re.sub(r"\s+", " ", unh(x)).strip() for x in gl if x.strip()]
            fr = [re.sub(r"\s+", " ", unh(x)).strip() for x in rl if x.strip()]
            fg = [x for x in fg if not re.match(r"^[\-_=\s]+$", x)]; fr = [x for x in fr if not re.match(r"^[\-_=\s]+$", x)]
            n = max(1, -(-max(len(fg), len(fr)) // 6))
            cut = lambda a, i: a[round(i * len(a) / n):round((i + 1) * len(a) / n)]
            vs = [[i + 1, cut(fg, i), cut(fr, i)] for i in range(n)]; tiers["whole"] += 1
    vs = [v for v in vs if not (len(v[2]) == 1 and re.match(r"^(pad|padh|pada|pado)\s*\d*\.?$", v[2][0].strip(), re.I))] or vs
    n = 0
    for v in vs:
        if v[0] != "R": n += 1; v[0] = n
    for v, e in zip(vs, transalign.align(key, [v[2] for v in vs])):
        if e: v.append(e)
    m = meta.get(key, {})
    res.append({"id": key, "t": unh(k["title"]), "tg": unh(k["titleGu"]), "w": k["writer"], "c": k["cat"] or "Other", "v": pick(k) or ACC.get(key, ""), "m": 1 if k["av"][2] else 0,
                "a": 1 if k["av"][0] else 0, "u": m.get("utsav", []), "rg": rg2 or m.get("raag", [""])[0] if (rg2 or m.get("raag")) else "", "vs": vs})
print("with meanings", sum(1 for x in res if any(len(v) > 3 for v in x["vs"])))
print("kirtans", len(res), dict(tiers), "with BAPS video", sum(1 for x in res if x["v"]), "utsav", sum(1 for x in res if x["u"]), "raag", sum(1 for x in res if x["rg"]))
print(collections.Counter(x["c"] for x in res).most_common(60))
print("non BAPS video skipped:", collections.Counter((cache.get(i) or ["?"])[0] for i in cache if not baps(i)).most_common(12))
json.dump(res, open(H + "/../public/data/kirtans.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
