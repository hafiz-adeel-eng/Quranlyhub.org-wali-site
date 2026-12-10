"""Check the live site after publishing. Usage: python3 -I tools/post_deploy_check.py https://www.quranlyhub.org [sitemap_path]
Reads URL paths from rewritten/sitemap.xml and checks each live page: HTTP 200, one H1, title <= 60 chars, canonical on
https://www.quranlyhub.org/, no {WA} placeholder, valid JSON-LD, and no 'near me' in Canadian city/hub headings (the Australia pages target it deliberately). Prints a table and exits 1 on any failure."""
import sys, re, json, html, urllib.request
BASE = sys.argv[1].rstrip('/')
SM = sys.argv[2] if len(sys.argv) > 2 else 'rewritten/sitemap.xml'
paths = [re.sub(r'https://(www\.)?quranlyhub\.org', '', u) for u in re.findall(r'<loc>([^<]+)</loc>', open(SM, encoding='utf8').read())]
bad = 0
for p in paths:
    try:
        r = urllib.request.urlopen(urllib.request.Request(BASE + p, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30)
        s = r.read().decode('utf8', 'replace'); code = r.status
    except Exception as e:
        code = getattr(e, 'code', 'ERR'); s = ''
    issues = []
    if code != 200: issues.append(f'HTTP {code}')
    else:
        t = html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1)).strip()
        if s.count('<h1') != 1: issues.append(f'{s.count("<h1")} H1')
        if len(t) > 60: issues.append(f'title {len(t)} chars')
        c = re.search(r'rel="canonical" href="([^"]+)"', s)
        if not c or c.group(1) != 'https://www.quranlyhub.org' + p: issues.append('canonical')
        if '{WA' in s: issues.append('{WA} placeholder')
        for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
            try: json.loads(x)
            except Exception: issues.append('bad JSON-LD'); break
        if '/online-quran-classes-' in p and not any(x in p for x in ('australia','sydney','melbourne','brisbane')) and re.search(r'<h2[^>]*>[^<]*near me', s, re.I): issues.append('near me in H2')
    print(f'{"OK " if not issues else "FAIL"} {p:55} {", ".join(issues)}')
    bad += bool(issues)
print(f'\n{len(paths)-bad} of {len(paths)} pages pass')
sys.exit(1 if bad else 0)
