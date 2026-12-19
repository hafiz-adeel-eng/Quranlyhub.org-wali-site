#!/usr/bin/env python3
import sys,os,re,json,html,itertools
SITE=sys.argv[1]
keys=["singapore","netherlands","ireland","germany","france","italy","norway","belgium"]
pages={k:f"online-quran-classes-{k}/index.html" for k in keys}; pages["hub"]="online-quran-classes/index.html"
bad=0
def err(m):
    global bad; bad+=1; print("FAIL",m)
texts={}
for k,p in pages.items():
    s=open(os.path.join(SITE,p),encoding="utf-8").read()
    t=re.search(r"<title>(.*?)</title>",s).group(1); d=re.search(r'name="description" content="([^"]*)"',s).group(1)
    if len(t)>60: err(f"{k} title {len(t)}")
    if not 100<=len(d)<=165: err(f"{k} desc {len(d)}")
    if s.count("<h1")!=1: err(f"{k} h1 count")
    ids=re.findall(r'\sid="([^"]+)"',s)
    dup={i for i in ids if ids.count(i)>1}
    if dup: err(f"{k} dup ids {dup}")
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',s,re.S):
        json.loads(m)
    
    if re.search(r"\bAustralian (?!dollar)|Sydney|Melbourne",s.split("<main")[1].split("</main>")[0]): err(f"{k} AU leftovers")
    # internal links
    for h in set(re.findall(r'href="(/[^"#?]*)',s)):
        pp=os.path.join(SITE,h.lstrip("/"))
        if h=="/" or os.path.exists(pp) or os.path.exists(pp+"index.html") or os.path.exists(pp.rstrip("/")+".html") or h.startswith("/cdn-cgi"): continue
        err(f"{k} broken link {h}")
    for a in re.findall(r'href="#([^"]+)"',s):
        if a not in ids: err(f"{k} missing anchor #{a}")
    main=s.split("<main")[1].split("</main>")[0]
    # FAQ JSON-LD vs visible
    faqs=[x for x in json.loads(re.findall(r'<script type="application/ld\+json">(.*?)</script>',s,re.S)[0])["@graph"] if x["@type"]=="FAQPage"]
    for f in faqs:
        for q in f["mainEntity"]:
            if html.escape(q["name"],quote=True) not in s: err(f"{k} faq q not visible")
    txt=re.sub(r"<script.*?</script>|<style.*?</style>","",main,flags=re.S); txt=re.sub(r"<[^>]+>"," ",txt); txt=html.unescape(txt)
    texts[k]=re.sub(r"\s+"," ",txt).lower()
    print(k,"title",len(t),"desc",len(d),"words",len(txt.split()))
names=["singapore","netherlands","ireland","germany","france","italy","norway","belgium","amsterdam","dublin","berlin","paris","rome","oslo","brussels","dutch","german","french","italian","norwegian","irish","belgian"]
def grams(t,n=5):
    for n_ in names: t=re.sub(r"\b"+n_+r"\b","X",t)
    w=t.split(); return {tuple(w[i:i+n]) for i in range(len(w)-n+1)}
G={k:grams(v) for k,v in texts.items() if k!="hub"}
mx=0
for a,b in itertools.combinations(G,2):
    j=len(G[a]&G[b])/len(G[a]|G[b]); mx=max(mx,j)
    print(f"{a}-{b} {j:.2f}") if j>0.20 else None
print("max jaccard",round(mx,3)); print("FAILS",bad)
sys.exit(1 if bad else 0)
