import base64, glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import songdata
src = open(os.path.join(H, "src.html"), encoding="utf8").read()
imgs = {}
for f in sorted(glob.glob(os.path.join(H, "out", "*.webp"))):
    imgs[os.path.splitext(os.path.basename(f))[0]] = "data:image/webp;base64," + base64.b64encode(open(f, "rb").read()).decode()
dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
extra = [{k: v for k, v in e.items() if k != "mismatch"} for e in songdata.EXTRA]
cal = open(os.path.join(H, "site", "schedule.json"), encoding="utf8").read()
src = src.replace("/*NEWCSS*/", open(os.path.join(H, "new_css.css"), encoding="utf8").read()).replace("/*NEWJS*/", open(os.path.join(H, "new_js.js"), encoding="utf8").read())
out = src.replace("/*CAL*/", cal).replace("/*IMGS*/", dump(imgs)).replace("/*GU*/", dump(songdata.GU)).replace("/*EXTRA*/", dump(extra))
out = out.replace("/*VPICS*/[]", dump(sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(H, "..", "public", "img", "verse", "*.webp")))))
assert "—" not in out and "–" not in out, "dash found"
dest = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, "sabhamaterials.html")
open(dest, "w", encoding="utf8").write(out)
print(dest, len(out))
