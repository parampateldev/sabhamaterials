import json, re, os
HERE = os.path.dirname(os.path.abspath(__file__))
AN = os.path.join(HERE, "an")
D = json.load(open(os.path.join(AN, "dhoon.json"), encoding="utf8"))
P = json.load(open(os.path.join(AN, "prarthana.json"), encoding="utf8"))

def clean(s):
    s = s.replace("꠶", "").replace("꠶", "").replace("°", "").replace("†", "")
    s = re.sub(r"\s*ટેક\s*$", "", s)
    s = re.sub(r"\s*ṭek\.?\s*$", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+[0-9૦-૯]+$", "", s)   # trailing verse number
    return s

def gu(src, k): return D[k]["gu"]["lines"] if src == "D" else P[k]["gu"]["lines"]
def en(src, k): return D[k]["en"]["lines"] if src == "D" else P[k]["en"]["lines"]

def groups(lines):
    out, cur = [], []
    for l in lines:
        cur.append(l)
        if re.search(r"(ટેક|ṭek\.?|[0-9૦-૯]+|\.\.\.)\s*$", l):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

# ---- Gujarati for the book's songs, one list of lines per printed block ----
def sl(k, a, b, src="D"): return [clean(x) for x in gu(src, k)[a:b]]
def one(k, i, src="D"): return clean(gu(src, k)[i])
GU = {}

d1 = [gu("D", "swamianenarayan")[i*4:(i+1)*4] for i in range(4)]
GU["dhun-1"] = [[clean(x) for x in g] for g in d1]
GU["dhun-2"] = [[one("laganilagi", i)] for i in range(8)]
g = gu("D", "premepremthi")
GU["dhun-3"] = [[clean(x) for x in g[0:2]], [clean(g[2])], [clean(g[3])], [clean(g[5])]]
g = gu("D", "jayaksharpati")
GU["dhun-4"] = [[clean(g[0])], [clean(g[1])], [clean(x) for x in g[2:4]],
                ["સ્વામી સહજાનંદ મહારાજ, મહંતસ્વામીમાં વિચરે આજ;", "મહંતસ્વામીમાં વિચરે આજ, અનેક જીવોનાં કલ્યાણ કાજ"]]
g = gu("D", "swaminarayannam")
GU["dhun-5"] = [[clean(x) for x in g[0:2]], [clean(x) for x in g[4:6]], [clean(x) for x in g[2:4]], [clean(x) for x in g[6:8]]]
g = gu("D", "bolore")
rf = lambda n: "સ્વામિનારાયણ સ્વામિનારાયણ... બોલો"
GU["dhun-6"] = [[clean(g[0]), clean(g[1]), rf(1)], [clean(g[3]), clean(g[6]), rf(2)],
                [clean(g[10]), clean(g[4]), rf(3)], [clean(g[9]), clean(g[7]), clean(g[11]), rf(4)]]
GU["dhun-7"] = [
 ["હરિ ભજો હરિ ભજો હરિ ઘનશ્યામ,", "સ્વામિનારાયણ નીલકંઠ નામ..."],
 ["હે સર્વોપરી દિવ્ય રાજે અક્ષરધામ,", "કર્તા સાકાર સ્વયં સહજાનંદ શ્યામ... હરિ ભજો..."],
 ["સર્વકર્તા સાકાર શ્રી ઘનશ્યામ,", "ગુણાતીતાનંદ મૂળ અક્ષરધામ... હરિ ભજો..."],
 ["હે પ્રગટ મુક્તિદાતા ગુણાતીત ધામ,", "અક્ષરબ્રહ્મ સંત સોહે શાશ્વત વિરામ... હરિ ભજો..."],
 ["પ્રગટ હરિ ગુરુ રૂપે રાજે ઘનશ્યામ,", "મહંતસ્વામી આજે હરિ કેરું ધામ... હરિ ભજો..."]]

GU["prarthana-1"] = [
 ["હે પરમેશ્વર મંગળદાતા, છીએ અમે સૌ તારા બાળ;", "દે દર્શન તુજ દિવ્ય મનોહર, વંદન કરીએ વારંવાર... ૧"],
 ["સવાર પડે ને પંખી જાગે, કિલકિલ ગાયે તારું ગાન;", "ઝાલર ઝણણે મંદિર ગુંજે, જય જય થાયે તારું નામ... ૨"],
 ["પરહિતકારી તું છે સ્વામી, સકલ જગતનો સર્વાધાર;", "નાના મોટા સૌ માનવનો, એક જ તું છે તારણહાર... ૩"],
 ["ભણતર ગણતર એવું દેજે, દેજે ભક્તિ ને તુજ જ્ઞાન;", "માતાપિતા ને સંતગુરુના, રાજીપાનું કરીએ પાન... ૫"]]
g = gu("P", "svikari")
GU["prarthana-2"] = [[clean(x) for x in g[0:2]], [clean(x) for x in g[2:5]], [clean(x) for x in g[5:8]]]
GU["prarthana-3"] = [
 ["સ્વામી બાપા અમારી તમે રક્ષા કરો,", "મમ મસ્તક પર તમે હસ્ત ધરો..."],
 ["મારા હૈયા તણો સહુ મેલ હરો,", "વળી ભક્તિ તણો રૂડો ભાવ ભરો;", "મારે આશરો એક તમારો રહો... સ્વામી બાપા"],
 ["મારા હાથમાં આપનું કામ હજો,", "મારા મુખમાં આપનું નામ હજો;", "મારે કાને કથા અવિરામ હજો... સ્વામી બાપા"],
 ["મને સદાય સંતોનો સંગ હજો,", "મને પ્રભુ ભજનમાં પ્રસંગ હજો;", "અંગેઅંગમાં ભક્તિનો રંગ હજો... સ્વામી બાપા"]]
GU["prarthana-4"] = [
 ["હે અક્ષર-પુરુષોત્તમ પ્યારા, મંગલ કરનારા;", "પાયે પડીને વંદન કરતા, બાળક સૌ તારા..."],
 ["સર્વોપરી સાકાર દિવ્ય છો, છો કર્તા-હર્તા;", "સંત સ્વરૂપે પ્રગટ રહો છો, મુક્તિના દાતા... હે અક્ષર"],
 ["નિયમ પાલનની શક્તિ દેજો, કષ્ટો હરનારા;", "સંપ, સંયમ ને ભક્તિ દેજો, કરુણા ધરનારા... હે અક્ષર"],
 ["ભણીએ ગણીએ વિનયી બનીએ, થઈએ અમે સારા;", "માતા-પિતા ને જન સેવાના, આશિષ દો ન્યારા... હે અક્ષર"]]
g = gu("P", "amesau")
GU["prarthana-5"] = [[clean(g[0]).replace("મરીશું", "જીવીશું"), clean(g[1])]] + [[clean(x) for x in g[i:i+2]] for i in range(2, 10, 2)]
GU["prarthana-5"][0][0] = clean(g[0]).replace("મરીશું", "જીવીશું")
g = gu("P", "tamarimurti")
GU["prarthana-6"] = [[clean(x) for x in g[0:4]]] + [[clean(x) for x in g[i:i+2]] for i in range(4, 12, 2)]
g = gu("P", "bhulishhu")
GU["prarthana-7"] = [[clean(x) for x in g[0:2]]] + [[clean(x) for x in g[i:i+2]] for i in range(2, 12, 2)]
# bhulishhu verses are two lines each in Gujarati; the book splits them the same way
GU = {k: [[re.sub(r"\s+[૦-૯0-9]+$", "", l) for l in v] for v in vs] for k, vs in GU.items()}
# ---- extras (not in the book) ----
EXTRA = []
def extra(sec, src, key, title_en, part="More"):
    gg = groups([x for x in gu(src, key)])
    rr = groups([x for x in en(src, key)])
    return gg, rr

TEK = {"bhajman": True, "hariharibol": False, "swaminarayanboljo": True}

def split(L, sizes):
    out, i = [], 0
    for n in sizes: out.append(L[i:i+n]); i += n
    return out

def build_extra(sec, src, key, sizes=None, rsizes=None):
    G = gu(src, key); R = en(src, key)
    gg = split(G, sizes) if sizes else groups(G)
    rr = split(R, rsizes or sizes) if (rsizes or sizes) else groups(R)
    title_gu = (D if src == "D" else P)[key]["gu"]["title"]
    title_en = (D if src == "D" else P)[key]["en"]["title"]
    n = max(len(gg), len(rr))
    verses = []
    for i in range(n):
        vg = [clean(x) for x in gg[i]] if i < len(gg) else []
        vr = [clean(x) for x in rr[i]] if i < len(rr) else []
        verses.append({"gu": vg, "rm": vr, "en": None})
    tek = TEK.get(key, "ટેક" in (gg[0][-1] if gg and gg[0] else ""))
    return {"sec": sec, "tek": tek, "id": f"{sec}-x-{key}", "title": title_en, "titleGu": title_gu, "verses": verses,
            "mismatch": len(gg) != len(rr)}

EXTRA += [
  build_extra("dhun", "D", "bhajman", [2, 1, 1, 1]),
  build_extra("dhun", "D", "hariharibol", [4, 4]),
  build_extra("dhun", "D", "swaminarayanboljo", [2]*8),
]
EXTRA.append(build_extra("prarthana", "P", "bhavdharine", [2]*7, [3,3,3,3,2,3,3]))
for k in ["ahonish", "jaykaruna", "padharone", "vandankarie", "shrihari", "swami"]:
    EXTRA.append(build_extra("prarthana", "P", k))

# ---- every Dhoon, Prarthana and Prarthana Pado entry on Anirdesh (run fetch_anirdesh_all.py to refresh) ----
import unicodedata
def _n(t): return re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower())
def _gn(t): return re.sub(r"[^\u0A80-\u0AFF]", "", t)
FULL = os.path.join(AN, "kirtans_full.json")
if os.path.exists(FULL):
    _seen_rm, _seen_gu, _seen_t = set(), set(), set()
    for _src, _d in (("D", D), ("P", P)):
        for _v in _d.values():
            _seen_rm.add(_n(clean(_v["en"]["lines"][0]))[:40]); _seen_gu.add(_gn(clean(_v["gu"]["lines"][0]))[:40]); _seen_t.add(_n(_v["en"]["title"]))
    for e in EXTRA:
        _seen_t.add(_n(e["title"]))
    _full = json.load(open(FULL, encoding="utf8"))
    for _k in _full:
        _sec = "dhun" if _k["cat"] == "Dhoon" else ("prarthana" if _k["cat"] in ("Prarthana", "Prarthana Pado") else None)
        if not _sec or not _k["gu"] or not _k["rm"]: continue
        _gl = [clean(x) for x in _k["gu"] if not x.strip().startswith("†")]
        _rl = [clean(x) for x in _k["rm"] if not x.strip().startswith("†")]
        _gl = [x for x in _gl if x]; _rl = [x for x in _rl if x]
        if not _gl or not _rl: continue
        if _n(_rl[0])[:40] in _seen_rm or _gn(_gl[0])[:40] in _seen_gu or _n(_k["title"]) in _seen_t: continue
        _seen_rm.add(_n(_rl[0])[:40]); _seen_gu.add(_gn(_gl[0])[:40]); _seen_t.add(_n(_k["title"]))
        _gg, _rr = groups(_k["gu"]), groups(_k["rm"])
        _gg = [[clean(x) for x in g if not x.strip().startswith("†") and clean(x)] for g in _gg]; _gg = [g for g in _gg if g]
        _rr = [[clean(x) for x in g if not x.strip().startswith("†") and clean(x)] for g in _rr]; _rr = [g for g in _rr if g]
        _n_v = max(len(_gg), len(_rr))
        _verses = [{"gu": _gg[i] if i < len(_gg) else [], "rm": _rr[i] if i < len(_rr) else [], "en": None} for i in range(_n_v)]
        EXTRA.append({"sec": _sec, "tek": bool(re.search(r"ટેક|ṭek", _k["gu"][0] + _k["rm"][0])), "id": f"{_sec}-k-{_k['part']}-{_k['no']}",
                      "title": _k["title"], "titleGu": _k["titleGu"], "verses": _verses, "mismatch": len(_gg) != len(_rr), "kid": f"{_k['part']}-{_k['no']}"})
    try:
        import transalign
        for e in EXTRA:
            if e.get("kid"):
                for v, m in zip(e["verses"], transalign.align(e["kid"], [x["rm"] for x in e["verses"]])): v["en"] = m
    except ImportError:
        pass

if __name__ == "__main__":
    for e in EXTRA:
        print(e["id"], len(e["verses"]), "MISMATCH" if e["mismatch"] else "")
        for v in e["verses"]: print("   gu", len(v["gu"]), "rm", len(v["rm"]))
    for k, v in GU.items(): print(k, [len(x) for x in v])
