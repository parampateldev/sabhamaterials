"""Download the selected Vicharan photos from baps.org and write the site's darshan data.

Sliding window: only the newest KEEP days (default 14, or --keep N) stay on the site. Older days are
dropped from vicharan_sel.txt output, data and images each time this runs, so the page never grows.

Input : vicharan_sel.txt  ("## date|location|page id|gallery id" then "file|caption" lines)
Output: <out>/data/darshan/manifest.json, <out>/data/darshan/d-YYYY-MM-DD.json,
        <out>/img/darshan/YYYY-MM-DD/NN.webp (full) and tNN.webp (thumbnail)
"""
import io, json, os, re, subprocess, sys, time, datetime
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "site")
BASE = "https://www.baps.org/Data/Sites/1/Media/GalleryImages/%s/WebImages/%s"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

SWAMISHRI = re.compile(r"swamishri|mahant swami|swamis?\b|devotee|youth|yuvak|kishor|karyakar|balak|student|assembly|vidvan|sadhu|group photo|children", re.I)
DEITY = re.compile(r"bhagwan|maharaj|shri |krishna|radha|hanuman|ganesh|shiv|gunatit|akshar|harikrishna|ghanshyam|nilkanth|sukhshaiya|murti|brahmaswarup|swaminarayan|gopalanand|mandir", re.I)

def kind(cap):
    if re.search(r"^(Param Pujya|Swamishri|Mirror in Swamishri)", cap) or re.search(r"Swamishri", cap):
        return "day"
    if DEITY.search(cap) and not SWAMISHRI.search(cap):
        return "murti"
    return "day"

def fetch(url, tries=3):
    for i in range(tries):
        r = subprocess.run(["curl", "-sfL", "--max-time", "40", "-A", UA, "-e", "https://www.baps.org/Vicharan", url], capture_output=True)
        if r.returncode == 0 and r.stdout: return r.stdout
        time.sleep(1.5)
    raise RuntimeError("download failed: " + url)

def parse(path):
    days, cur = [], None
    for line in open(path, encoding="utf8"):
        line = line.rstrip("\n")
        if line.startswith("## "):
            d, loc, page, gal = line[3:].split("|")
            cur = {"date": d, "loc": loc, "page": page, "gal": gal, "items": []}; days.append(cur)
        elif line.strip() and cur:
            f, cap = line.split("|", 1); cur["items"].append((f.strip(), cap.strip()))
    return days

def process(job):
    day, idx, f, cap = job
    d = os.path.join(OUT, "img", "darshan", day["date"]); os.makedirs(d, exist_ok=True)
    full, thumb = f"{idx:02d}.webp", f"t{idx:02d}.webp"
    raw = None
    for name in dict.fromkeys([f, re.sub(r"\.JPG$", ".jpg", f), re.sub(r"\.jpg$", ".JPG", f)]):
        try: raw = fetch(BASE % (day["gal"], name), tries=2); break
        except RuntimeError: continue
    if raw is None: raise RuntimeError("download failed: " + f)
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    w, h = im.size
    im.save(os.path.join(d, full), "WEBP", quality=78, method=5)
    t = im.copy(); t.thumbnail((420, 630)); t.save(os.path.join(d, thumb), "WEBP", quality=70, method=5)
    c = im.resize((1, 1), Image.LANCZOS).getpixel((0, 0))
    return {"src": f"img/darshan/{day['date']}/{full}", "thumb": f"img/darshan/{day['date']}/{thumb}",
            "w": w, "h": h, "c": "#%02x%02x%02x" % c, "cap": cap, "k": kind(cap)}

KEEP = int(sys.argv[sys.argv.index("--keep") + 1]) if "--keep" in sys.argv else 14

def prune(keep_dates):
    import shutil, glob
    for f in glob.glob(os.path.join(OUT, "data", "darshan", "d-*.json")):
        if os.path.basename(f)[2:-5] not in keep_dates: os.remove(f)
    for d in glob.glob(os.path.join(OUT, "img", "darshan", "*")):
        if os.path.basename(d) not in keep_dates: shutil.rmtree(d, ignore_errors=True)

def main():
    days = sorted(parse(os.path.join(HERE, "vicharan_sel.txt")), key=lambda x: x["date"], reverse=True)[:KEEP]
    prune({d["date"] for d in days})
    os.makedirs(os.path.join(OUT, "data", "darshan"), exist_ok=True)
    manifest = {"updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "source": "https://www.baps.org/Vicharan", "days": []}
    for day in sorted(days, key=lambda x: x["date"], reverse=True):
        jobs = [(day, i + 1, f, cap) for i, (f, cap) in enumerate(day["items"])]
        with ThreadPoolExecutor(8) as ex: items = list(ex.map(process, jobs))
        dt = datetime.date.fromisoformat(day["date"])
        rec = {"date": day["date"], "label": dt.strftime("%A, %-d %B %Y"), "loc": day["loc"],
               "url": "https://www.baps.org/Vicharan/%d/%s-%s-%d-%s.aspx" % (dt.year, dt.strftime("%d"), dt.strftime("%B"), dt.year, day["page"]),
               "items": items}
        json.dump(rec, open(os.path.join(OUT, "data", "darshan", f"d-{day['date']}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
        cover = next((x for x in items if x["k"] == "day"), items[0])
        manifest["days"].append({"date": day["date"], "label": rec["label"], "short": dt.strftime("%a %-d %b"), "loc": day["loc"],
                                 "n": len(items), "murti": sum(1 for x in items if x["k"] == "murti"), "thumb": cover["thumb"]})
        print(day["date"], len(items), flush=True)
    json.dump(manifest, open(os.path.join(OUT, "data", "darshan", "manifest.json"), "w"), ensure_ascii=False, separators=(",", ":"))

if __name__ == "__main__":
    main()
