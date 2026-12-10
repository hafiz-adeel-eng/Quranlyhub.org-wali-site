"""Full local audit of site/: titles, descriptions, H1, canonical, JSON-LD, links, anchors, images, duplicates, sitemap.
Usage: python3 -I tools/audit_site.py site"""
import sys, re, os, json, glob, html, collections
D = sys.argv[1]
pages = {}
for f in glob.glob(f'{D}/**/index.html', recursive=True):
    u = '/' + os.path.relpath(f, D).replace('index.html', '').replace('\\', '/')
    pages[u] = open(f, encoding='utf8').read()
issues = collections.defaultdict(list)
titles, descs = collections.defaultdict(list), collections.defaultdict(list)
def ids(s): return set(re.findall(r'\bid="([^"]+)"', s))
for u, s in sorted(pages.items()):
    t = html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1)).strip()
    d = re.search(r'<meta name="description" content="([^"]*)"', s)
    d = html.unescape(d.group(1)) if d else ''
    titles[t].append(u); descs[d].append(u)
    if len(t) > 62: issues[u].append(f'title {len(t)}')
    if not d or len(d) > 160: issues[u].append(f'desc {len(d)}')
    if s.count('<h1') != 1: issues[u].append(f'h1 x{s.count("<h1")}')
    c = re.search(r'rel="canonical" href="([^"]+)"', s)
    if not c or c.group(1) != 'https://www.quranlyhub.org' + u: issues[u].append('canonical')
    for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try: json.loads(x)
        except Exception as e: issues[u].append('bad json-ld')
    for m in re.finditer(r'<img [^>]*>', s):
        tag = m.group(0); src = re.search(r'src="([^"]+)"', tag)
        if 'alt="' not in tag: issues[u].append('img no alt ' + (src.group(1) if src else ''))
        if src and src.group(1).startswith('/') and not os.path.exists(D + src.group(1).split('?')[0]): issues[u].append('missing img ' + src.group(1))
    for h in set(re.findall(r'href="(/[^"]*)"', s)):
        p, _, frag = h.partition('#'); p = p.split('?')[0]
        if p.startswith('/cdn-cgi'): continue
        tgt = D + p + ('index.html' if p.endswith('/') else '')
        if not os.path.exists(tgt): issues[u].append('broken link ' + h); continue
        if frag and tgt.endswith('.html') and frag not in ids(open(tgt, encoding='utf8').read()): issues[u].append('missing anchor ' + h)
    for h in set(re.findall(r'href="#([^"]+)"', s)):
        if h not in ids(s): issues[u].append('missing local anchor #' + h)
    if '{WA' in s or 'TODO' in s or 'NEED' in s or 'lorem' in s.lower(): issues[u].append('placeholder text')
    fq = len(re.findall(r'"@type": ?"Question"', s)); fh = s.count('class="faq-item')
    if fq != fh: issues[u].append(f'faq schema {fq} vs html {fh}')
for t, us in titles.items():
    if len(us) > 1: print('DUP TITLE', t, us)
for t, us in descs.items():
    if len(us) > 1: print('DUP DESC', t[:60], us)
sm = set(re.findall(r'<loc>https://www\.quranlyhub\.org([^<]*)</loc>', open(f'{D}/sitemap.xml').read()))
print('in sitemap not on disk:', sorted(sm - set(pages))); print('on disk not in sitemap:', sorted(set(pages) - sm))
for u in sorted(issues): print(u, issues[u])
print('pages', len(pages), 'with issues', len(issues))
