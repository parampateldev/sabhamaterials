"""List every upload of the BAPS owned YouTube channels, for matching to kirtans.

Writes an/yt_channel_<name>.json as [[videoId, title, durationText], ...].
Run: python3 fetch_yt_baps.py
"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
CHANNELS = {
    "kirtan": "https://www.youtube.com/@BAPSKirtanChannel/{tab}",
    "topic": "https://www.youtube.com/channel/UCTdP6h8viripS5EGPZcsivg/{tab}",
}
def get(url, data=None):
    cmd = ["curl", "-s", "--max-time", "40", "-L", "-A", UA, "-H", "Accept-Language: en-US,en;q=0.9", "-b", "CONSENT=YES+1; SOCS=CAI"]
    if data is not None: cmd += ["-H", "Content-Type: application/json", "--data-binary", json.dumps(data)]
    return subprocess.run(cmd + [url], capture_output=True).stdout.decode("utf8", "replace")
def walk(o, out, cont):
    if isinstance(o, dict):
        vr = o.get("videoRenderer") or o.get("gridVideoRenderer")
        if vr and "videoId" in vr:
            t = "".join(r.get("text", "") for r in vr.get("title", {}).get("runs", [])) or vr.get("title", {}).get("simpleText", "")
            dur = vr.get("lengthText", {}).get("simpleText", "")
            out.append([vr["videoId"], t, dur])
        lv = o.get("lockupViewModel")
        if lv and lv.get("contentType") == "LOCKUP_CONTENT_TYPE_VIDEO":
            t = lv.get("metadata", {}).get("lockupMetadataViewModel", {}).get("title", {}).get("content", "")
            out.append([lv["contentId"], t, ""])
        ci = o.get("continuationItemRenderer")
        if ci:
            tok = ci.get("continuationEndpoint", {}).get("continuationCommand", {}).get("token")
            if tok: cont.append(tok)
        for v in o.values(): walk(v, out, cont)
    elif isinstance(o, list):
        for v in o: walk(v, out, cont)
def run(name, url):
    html = get(url)
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.S)
    if not m: print(name, "no data in", url, len(html)); return []
    key = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', html).group(1)
    ver = re.search(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)"', html).group(1)
    out, cont = [], []
    walk(json.loads(m.group(1)), out, cont)
    seen = set()
    while cont:
        tok = cont.pop()
        if tok in seen: continue
        seen.add(tok)
        r = get(f"https://www.youtube.com/youtubei/v1/browse?key={key}", {"context": {"client": {"clientName": "WEB", "clientVersion": ver, "hl": "en", "gl": "US"}}, "continuation": tok})
        try: j = json.loads(r)
        except Exception: break
        n0 = len(out); walk(j, out, cont)
        print(name, len(out), end="\r", flush=True)
    uniq = {}
    for v in out: uniq.setdefault(v[0], v)
    return list(uniq.values())
if __name__ == "__main__":
    for name, tpl in CHANNELS.items():
        allv = {}
        for tab in ["videos", "releases"]:
            for v in run(name + "/" + tab, tpl.format(tab=tab)): allv.setdefault(v[0], v)
        json.dump(list(allv.values()), open(os.path.join(HERE, "an", f"yt_channel_{name}.json"), "w"), ensure_ascii=False)
        print("\n", name, len(allv))
