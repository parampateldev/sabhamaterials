import re, json, glob, html, os
H=os.path.dirname(os.path.abspath(__file__))
def txt(s):
    s=re.sub(r"<br\s*/?>","\n",s); s=re.sub(r"<[^>]+>","",s); s=html.unescape(s)
    return "\n".join(l.strip() for l in s.split("\n") if l.strip())
out=[]
for f in sorted(glob.glob(H+"/an/diksha/*.html"), key=lambda p:int(re.findall(r"(\d+)\.html",p)[0])):
    t=open(f,encoding="utf8").read()
    parts=re.split(r'<div class="shloks_wrap"',t)[1:]
    for p in parts:
        def g(cls):
            m=re.search(r'<(?:p|div)[^>]*class="%s"[^>]*>(.*?)</(?:p|div)>'%cls,p,re.S); return txt(m.group(1)) if m else ""
        def ga(cls):
            return "\n".join(txt(m) for m in re.findall(r'<(?:p|div)[^>]*class="%s"[^>]*>(.*?)</(?:p|div)>'%cls,p,re.S))
        n=re.search(r'class="shlok_num"[^>]*>(.*?)</',p,re.S)
        out.append({"n":txt(n.group(1)) if n else "","gu":ga("shlok_gu"),"rm":ga("shlok_trans"),"mgu":g("meaning_gu"),"en":g("meaning_en"),"fn":g("fn_en")})
json.dump(out,open(H+"/an/diksha.json","w"),ensure_ascii=False)
print(len(out)); 
for o in out[:2]+out[-1:]: print(json.dumps(o,ensure_ascii=False)[:900])
