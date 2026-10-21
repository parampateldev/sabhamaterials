"""Builds site/data/{kirtans,diksha}.json, site/schedule.json and copies calendar images into site/img/cal."""
import json, re, html, os, shutil, glob, datetime, collections
H = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(H, "site")
os.makedirs(S + "/data", exist_ok=True); os.makedirs(S + "/img/cal", exist_ok=True)
DIG = "0-9૦-૯"

# ---------- kirtans ----------
def unh(s): return html.unescape(s).replace("꠶", "").replace("°", "").replace("​", "")
END = re.compile(r"^(.*?)[\s\-\.…]*[\(\[॥]*\s*([%s]+)\s*[\)\]॥]*\s*$" % DIG)
TEK = re.compile(r"^(.*?)[\s\-\.…]*\(?(ટેક|ṭek\.?|tek)\)?\s*$", re.I)
def split_verses(lines):
    out, cur, tag = [], [], None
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
ks = json.load(open(H + "/an/kirtans_all.json", encoding="utf8"))
res, drop = [], 0
for k in ks:
    g, r = split_verses(k["gu"]), split_verses(k["rm"])
    while g and r and len(g[0][1]) == 1 and g[0][1][0].startswith("(") and len(r[0][1]) == 1 and r[0][1][0].startswith("("): g, r = g[1:], r[1:]
    if not g or len(g) != len(r) or any(a[0] != b[0] for a, b in zip(g, r)): drop += 1; continue
    n = 0; vs = []
    for a, b in zip(g, r):
        if a[0] == "R": tag = "R"
        else: n += 1; tag = n
        vs.append([tag, a[1], b[1]])
    vid = ""
    for v in (k.get("videos") or []):
        m = re.search(r"embed/([\w-]{11})", v)
        if m: vid = m.group(1); break
    res.append({"id": f"{k['part']}-{k['no']}", "t": unh(k["title"]), "tg": unh(k["titleGu"]), "w": k["writer"], "c": k["cat"] or "Other", "v": vid, "m": 1 if k["av"][2] else 0, "vs": vs})
cats = collections.Counter(x["c"] for x in res)
print("kirtans", len(res), "dropped", drop, cats.most_common(40))
json.dump(res, open(S + "/data/kirtans.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))

# ---------- diksha ----------
d = json.load(open(H + "/an/diksha.json", encoding="utf8"))
def fix(s): return re.sub(r"\s+", " ", s.replace("\n", " ")).strip()
out = []
for x in d:
    en = re.sub(r"\s*\(\d+\)\s*$", "", fix(x["en"]))
    gl = [re.sub(r"\s*॥\s*[૦-૯0-9]+\s*॥\s*$", " ॥", l.strip()) for l in x["gu"].split("\n") if l.strip()]
    rl = [re.sub(r"\s+[0-9]+\s*$", "", l.strip()) for l in x["rm"].split("\n") if l.strip()]
    out.append({"n": int(x["n"]) if x["n"] else 0, "gu": gl, "rm": rl, "en": en, "fn": fix(x["fn"])})
json.dump(out, open(S + "/data/diksha.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
print("diksha", len(out))

# ---------- schedule ----------
MONTHS = ["January","February","March","April","May","June","July","August","September","October","November","December"]
months, cur = [], None
for line in open(H + "/baps/cal_2026.txt", encoding="utf8"):
    line = line.rstrip("\n")
    if line.startswith("#"): cur = {"m": int(line[1:]), "days": []}; months.append(cur); continue
    dd, tithi, ev, im = (line.split("|") + ["", "", ""])[:4]
    ev = [e.strip() for e in re.split(r";|,(?! Ekadashi)", ev) if e.strip()] if ev else []
    cur["days"].append({"d": int(dd), "t": tithi, "e": ev, "i": im})
# images: copy and note which exist
for f in glob.glob(H + "/baps/cal/*.jpg"): shutil.copy(f, S + "/img/cal/")
json.dump({"year": 2026, "source": "https://www.baps.org/Calendar.aspx", "months": months}, open(S + "/schedule.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
print("months", [(m["m"], len(m["days"])) for m in months])

# ---------- darshan: reclassify captions (murti vs day) ----------
PER = re.compile(r"swamishri|mahant swami|param pujya|devotee|youth|yuvak|kishor|karyakar|balak|student|assembly|vidvan|group photo|children|volunteers|saints|sadhus|puja|visit|meeting|discuss|bless|arti|thal|rain|walk|garland|inaugurat", re.I)
DEI = re.compile(r"bhagwan|maharaj|shri |krishna|radha|hanuman|ganesh|shiv|gunatit|akshar|harikrishna|ghanshyam|nilkanth|sukhshaiya|murti|swaminarayan|gopalanand|mandir|swami|ji\b", re.I)
for p in glob.glob(S + "/data/darshan/d-*.json"):
    j = json.load(open(p, encoding="utf8"))
    for it in j["items"]:
        c = it["cap"]
        it["k"] = "murti" if DEI.search(c) and not PER.search(c) else "day"
    json.dump(j, open(p, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    print(os.path.basename(p), collections.Counter(i["k"] for i in j["items"]))

# ---------- remove em and en dashes from every data file ----------
def clean_s(x):
    if isinstance(x, str): return x.replace(" \u2014 ", ", ").replace(" \u2013 ", ", ").replace("\u2014", "-").replace("\u2013", "-")
    if isinstance(x, list): return [clean_s(i) for i in x]
    if isinstance(x, dict): return {k: clean_s(v) for k, v in x.items()}
    return x
for p in glob.glob(S + "/data/*.json") + glob.glob(S + "/data/darshan/*.json") + [S + "/schedule.json"]:
    j = json.load(open(p, encoding="utf8"))
    json.dump(clean_s(j), open(p, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
