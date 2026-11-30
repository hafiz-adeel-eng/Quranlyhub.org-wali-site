import re,os,sys,glob,urllib.request,urllib.parse,collections,json
BASE='https://www.quranlyhub.org'
OUT='live'
PAGES='../www/pages'
seen={};fail={}
def fetch(path):
    u=BASE+path
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40)
        return r.status,r.read(),r.headers.get('content-type','')
    except urllib.error.HTTPError as e:
        return e.code,b'',''
    except Exception as e:
        return 0,b'',str(e)
def norm(ref,cur='/'):
    ref=ref.strip().strip('\'"')
    if not ref or ref.startswith(('#','mailto:','tel:','javascript:','data:','blob:')):return None
    u=urllib.parse.urljoin(BASE+cur,ref)
    p=urllib.parse.urlparse(u)
    if p.netloc not in ('www.quranlyhub.org','quranlyhub.org'):return None
    return p.path
def refs_html(s,cur):
    out=set()
    for m in re.finditer(r'(?:src|href|poster|data-src|content)\s*=\s*"([^"]+)"',s):out.add(m.group(1))
    for m in re.finditer(r'srcset\s*=\s*"([^"]+)"',s):
        for part in m.group(1).split(','):out.add(part.strip().split(' ')[0])
    for m in re.finditer(r'url\(([^)]+)\)',s):out.add(m.group(1))
    return {norm(r,cur) for r in out}-{None}
def refs_css(s,cur):
    out=set(m.group(1) for m in re.finditer(r'url\(([^)]+)\)',s))|set(m.group(1) for m in re.finditer(r'@import\s+(?:url\()?["\']?([^"\')\s;]+)',s))
    return {norm(r,cur) for r in out}-{None}
def refs_js(s,cur):
    out=set(re.findall(r'["\'`](/[A-Za-z0-9_\-./]+\.(?:webp|png|jpg|jpeg|svg|gif|ico|css|js|json|mp3|mp4|woff2?|ttf|txt|xml|webmanifest|html))["\'`]',s))
    out|=set(re.findall(r'["\'`]((?:\./|\.\./)?[A-Za-z0-9_\-]+/[A-Za-z0-9_\-./]+\.(?:webp|png|jpg|jpeg|svg|gif|mp3|json))["\'`]',s))
    return {norm(r,cur) for r in out}-{None}
queue=collections.deque()
pagepaths=set()
for f in glob.glob(PAGES+'/*.html'):
    name=os.path.basename(f)[:-5]
    p='/' if name=='home' else '/'+name.replace('__','/')+'/'
    pagepaths.add(p)
    s=open(f,encoding='utf8',errors='ignore').read()
    for r in refs_html(s,p):queue.append(r)
for p in ['/robots.txt','/sitemap.xml','/favicon.ico','/404.html','/manifest.json','/site.webmanifest','/palettes.html','/palettes','/llms.txt','/_headers','/_redirects','/ads.txt','/humans.txt','/.well-known/security.txt']:queue.append(p)
htmlqueue=[]
while queue:
    p=queue.popleft()
    if p in seen or p in pagepaths:continue
    code,data,ct=fetch(p)
    seen[p]=(code,len(data),ct)
    if code!=200:fail[p]=code;continue
    # skip html pages we already have (non-listed pages like palettes)
    fp=os.path.join(OUT,p.lstrip('/')) if not p.endswith('/') else os.path.join(OUT,p.lstrip('/'),'index.html')
    os.makedirs(os.path.dirname(fp) or OUT,exist_ok=True)
    open(fp,'wb').write(data)
    if p.endswith('.css') or 'css' in ct:
        for r in refs_css(data.decode('utf8','ignore'),p):queue.append(r)
    elif p.endswith('.js') or 'javascript' in ct:
        for r in refs_js(data.decode('utf8','ignore'),p):queue.append(r)
    elif 'html' in ct:
        for r in refs_html(data.decode('utf8','ignore'),p):queue.append(r)
json.dump({'seen':seen,'fail':fail},open('crawl.json','w'),indent=1)
ok=[p for p,v in seen.items() if v[0]==200]
print('fetched ok',len(ok),'failed',len(fail))
print('failed:',fail)
tot=sum(seen[p][1] for p in ok);print('total bytes',tot)
bytype=collections.Counter(os.path.splitext(p)[1] or '(none)' for p in ok);print(bytype)
