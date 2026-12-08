"""Downloads the photos used behind verse by verse slides into ../public/img/verse (Mahant Swami Maharaj and Guru Parampara).

Each line of LIST: date|gallery id|file suffix|category file names (category: g1..g7 guru, ap Akshar-Purushottam).
File names come from the captions on that day's baps.org Vicharan page.
"""
import io, os, subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, "..", "public", "img", "verse")
LIST = """
2026_12_05|37117|Navsari|g1:001 ap:002 g7:007,009,014,017,022,026,029,034,044,046,048,050,076,087,089,096
2026_11_29|37106|Tithal|g1:001,009 ap:002 g2:006 g4:007 g6:008 g7:011,012,013,015,016,017,018
2026_12_04|37116|Navsari|g1:001,004 ap:002,005 g7:007,008,009,012,014,017,022,026,027,031,033,036,040,044,047,050
2026_12_02|37113|Tithal|g1:002,005 ap:003 g7:007,008,014,016,020,021,027,028,031,039,043,044,051,053,059,069
2026_11_27|37105|Tithal|g1:001,002,006 ap:003 g7:012,014,018,028,033,046,048,051,054,057,063,065,079,085,089,131
2026_11_23|37101|Tithal|g1:004,005 ap:006 g7:011,017,024,034,037,041,049,052,058,064,066,083,108,111,128,130
2026_11_22|37100|Tithal|g1:001,002 ap:003 g7:007,008,010,013,016,021,022,023,025,026,029,032,033,034,047,052
2026_12_01|37111|Tithal|g1:002,003 g7:009,010,018,020,025,029,030
2026_11_30|37107|Tithal|g1:001 g7:007,008,009,010,011,012,015,018,019,020,034,035,036,047,048,052
2026_11_26|37104|Tithal|g1:001 g7:013,014,017,018,024,043,049,050,051,052,053,055,092,094,097,098
2026_11_25|37103|Tithal|g1:001 g7:015,018,019,021,022,025,045,050,051,052,053,054,055,056,057,058
2026_11_24|37102|Tithal|g1:005 g7:009,014,015,017,018,019,023,028,038,040,044,045,047,048,049,055
"""
# looked at and rejected: mostly hands, objects, crowds, backs or other people
SKIP = set("g7-1122-008 g7-1122-021 g7-1122-022 g7-1122-023 g7-1122-025 g7-1122-032 g7-1122-047 g7-1123-024 g7-1123-037 g7-1123-041 g7-1123-052 g7-1123-064 g7-1123-066 g7-1123-111 g7-1123-128 g7-1123-130 g7-1124-009 g7-1124-014 g7-1124-015 g7-1124-018 g7-1124-023 g7-1124-028 g7-1124-038 g7-1124-049 g7-1124-055 g7-1125-018 g7-1125-019 g7-1125-025 g7-1125-051 g7-1125-053 g7-1125-054 g7-1125-055 g7-1125-056 g7-1125-057 g7-1125-058 g7-1126-018 g7-1126-049 g7-1126-050 g7-1126-052 g7-1126-094 g7-1127-014 g7-1127-018 g7-1127-028 g7-1127-033 g7-1127-046 g7-1127-048 g7-1127-051 g7-1127-085 g7-1127-089 g7-1129-013 g7-1129-017 g7-1130-008 g7-1130-009 g7-1130-010 g7-1130-020 g7-1130-034 g7-1130-035 g7-1130-036 g7-1130-047 g7-1130-048 g7-1130-052 g7-1201-020 g7-1202-014 g7-1202-016 g7-1202-027 g7-1202-031 g7-1202-039 g7-1202-043 g7-1202-044 g7-1202-051 g7-1202-059 g7-1202-069 g7-1204-008 g7-1204-014 g7-1204-027 g7-1204-033 g7-1204-050 g7-1205-009 g7-1205-022 g7-1205-026 g7-1205-034 g7-1205-044 g7-1205-050 g7-1205-087 g7-1205-089".split())
jobs = []
for line in LIST.strip().splitlines():
    date, gal, loc, rest = line.split("|")
    for part in rest.split():
        cat, nums = part.split(":")
        jobs += [(cat, date, gal, f"{date}_{n}_{loc}.jpg", n) for n in nums.split(",")]
def one(j):
    cat, date, gal, name, n = j
    out = os.path.join(OUT, f"{cat}-{date[5:].replace('_', '')}-{n}.webp")
    if os.path.exists(out) or os.path.basename(out)[:-5] in SKIP: return None
    r = subprocess.run(["curl", "-sfL", "--max-time", "40", f"https://www.baps.org/Data/Sites/1/Media/GalleryImages/{gal}/WebImages/{name}"], capture_output=True)
    if r.returncode or not r.stdout: return name
    im = Image.open(io.BytesIO(r.stdout)).convert("RGB"); im.thumbnail((900, 900)); im.save(out, "WEBP", quality=76, method=5)
os.makedirs(OUT, exist_ok=True)
with ThreadPoolExecutor(6) as ex: failed = [x for x in ex.map(one, jobs) if x]
print(len(jobs), "wanted,", len(failed), "failed", failed[:5])
