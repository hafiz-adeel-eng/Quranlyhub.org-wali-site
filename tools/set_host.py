"""Make www the canonical host in every output file (canonical, og:url, JSON-LD, sitemap) and write robots.txt.
Usage: python3 -I tools/set_host.py <out_dir> <live_robots_txt>"""
import sys,re,glob,os
OUT,ROBOTS=sys.argv[1],sys.argv[2]
pat=re.compile(r'https://quranlyhub\.org(?![A-Za-z0-9.-])')
n=0
for f in glob.glob(f'{OUT}/**/*',recursive=True):
    if os.path.isfile(f) and f.endswith(('.html','.xml')):
        s=open(f,encoding='utf8').read();t=pat.sub('https://www.quranlyhub.org',s)
        if t!=s:open(f,'w',encoding='utf8').write(t);n+=1
r=open(ROBOTS,encoding='utf8').read()
r=pat.sub('https://www.quranlyhub.org',r)
open(f'{OUT}/robots.txt','w',encoding='utf8').write(r)
print('files updated',n)
