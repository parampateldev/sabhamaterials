"""Attach Anirdesh's line by line English translations (an/kirtan_trans.json) to verses."""
import json, os, re, unicodedata, difflib
HERE = os.path.dirname(os.path.abspath(__file__))
_P = os.path.join(HERE, "an", "kirtan_trans.json")
TRANS = json.load(open(_P, encoding="utf8")) if os.path.exists(_P) else {}
def key(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"(tek|dhruv)\W*$", "", re.sub(r"[^a-z]", "", s) if False else s)
    return re.sub(r"[^a-z]", "", s).removesuffix("tek")
def same(a, b):
    if not a or not b: return False
    if a == b: return True
    if min(len(a), len(b)) >= 10 and (a.startswith(b) or b.startswith(a)): return True
    return difflib.SequenceMatcher(None, a, b).ratio() >= 0.9
def align(kid, verses):
    """verses: list of lists of transliterated lines. Returns, per verse, a list of meanings aligned to its lines, one joined meaning, or None."""
    T = [(key(l), m) for l, m in TRANS.get(kid, [])]
    if not T: return [None] * len(verses)
    p, out = 0, []
    for L in verses:
        ks = [key(x) for x in L]; i = 0; got = []
        while i < len(L):
            hit = None
            for idx in range(p, min(len(T), p + 8)):
                for n in (1, 2, 3):
                    if i + n <= len(L) and same("".join(ks[i:i + n]), T[idx][0]): hit = (idx, n); break
                if hit: break
            if hit: got.append((hit[1], T[hit[0]][1])); p = hit[0] + 1; i += hit[1]
            else: i += 1
        if got and len(got) == len(L) and all(n == 1 for n, _ in got): out.append([m for _, m in got])
        elif got: out.append([" ".join(m for _, m in got)])
        else: out.append(None)
    return out
