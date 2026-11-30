"""Duplication + sanity check for rewritten city pages. python3 -I tools/measure.py <dir>"""
import re,glob,json,itertools,html,collections,sys
D=sys.argv[1]
def parts(f):
    raw=open(f,encoding='utf8').read();m=raw[raw.find('<main'):raw.find('</main>')]
    m=re.sub(r'<(script|style)[^>]*>.*?</\1>','',m,flags=re.S)
    return raw,' '.join(html.unescape(re.sub(r'<[^>]+>',' ',m)).split())
P={};R={}
for f in sorted([x for x in glob.glob(D+'/online-quran-classes-*/index.html') if not x.endswith('ontario/index.html')]):
    k=f.split('classes-')[1].split('/')[0];R[k],P[k]=parts(f)
N=['kitchener-waterloo','kitchener','waterloo','toronto','scarborough','mississauga','brampton','ottawa','london','windsor','montreal','calgary','edmonton','vancouver','surrey','halifax','winnipeg']
def mask(t):
    t=t.lower()
    for n in N:t=t.replace(n,'city')
    return t
def g(t,n=5):
    w=re.findall(r"\w+",mask(t));return [tuple(w[i:i+n]) for i in range(len(w)-n+1)]
S={k:set(g(t)) for k,t in P.items()}
v=sorted((len(S[a]&S[b])/len(S[a]|S[b]),a,b) for a,b in itertools.combinations(S,2))
print('pair similarity min %.2f median %.2f max %.2f (%s/%s)'%(v[0][0],v[len(v)//2][0],v[-1][0],v[-1][1],v[-1][2]))
cnt=collections.Counter()
for s in S.values():
    for x in s:cnt[x]+=1
for k in P:
    G=g(P[k]);u=sum(1 for x in G if cnt[x]==1)/len(G);b=sum(1 for x in G if cnt[x]>=10)/len(G)
    ld=[json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>',R[k],re.S)]
    print(k.ljust(20),'words',len(P[k].split()),'unique %.0f%%'%(100*u),'boilerplate %.0f%%'%(100*b),'h1',R[k].count('<h1>'),'ld',len(ld),'faq',sum(1 for x in ld if x.get('@type')=='FAQPage' and len(x['mainEntity'])==3))
