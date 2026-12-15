"""Static checks for the prayer times pages. Usage: python3 -I check_prayer_pages.py <site_dir>"""
import sys, re, json, os
from html.parser import HTMLParser
SITE = sys.argv[1]
PAGES = ['prayer-times/index.html', 'prayer-times/usa/index.html'] + sorted(os.path.relpath(os.path.join(d, 'index.html'), SITE) for d in (os.path.join(SITE, 'prayer-times', 'usa', x) for x in os.listdir(os.path.join(SITE, 'prayer-times', 'usa'))) if os.path.isdir(d))
bad = 0
def fail(m):
    global bad; bad += 1; print('  FAIL', m)
for pg in PAGES:
    s = open(f'{SITE}/{pg}', encoding='utf8').read(); print(pg)
    title = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    if len(title) > 60: fail(f'title {len(title)} chars')
    desc = re.search(r'<meta name="description" content="(.*?)">', s).group(1)
    if not 100 <= len(desc) <= 160: fail(f'description {len(desc)} chars')
    if len(re.findall(r'<h1[ >]', s)) != 1: fail('h1 count')
    canon = re.search(r'<link rel="canonical" href="(.*?)">', s).group(1)
    if not canon.startswith('https://www.quranlyhub.org/prayer-times/'): fail('canonical ' + canon)
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try: json.loads(m.group(1))
        except Exception as e: fail('jsonld ' + str(e))
    ids = set(re.findall(r'\sid="([^"]+)"', s))
    dup = [i for i in ids if len(re.findall(r'\sid="' + re.escape(i) + '"', s)) > 1]
    if dup: fail('duplicate ids ' + str(dup))
    for h in set(re.findall(r'href="([^"#?]*)(#[^"]*)?"', s)):
        path, frag = h
        if path.startswith('/') and not path.startswith('//') and not path.startswith('/cdn-cgi'):
            t = f'{SITE}{path}'
            ok = os.path.exists(t) if '.' in os.path.basename(path.rstrip('/')) else os.path.exists(t.rstrip('/') + '/index.html') or path == '/'
            if not ok: fail('broken link ' + path)
    for h in re.findall(r'href="(#[^"]+)"', s):
        if h[1:] not in ids: fail('missing anchor ' + h)
    for src in re.findall(r'(?:src|href)="(/prayer-times/assets/[^"?]+)', s):
        if not os.path.exists(SITE + src): fail('missing asset ' + src)
    if '{' in re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S).replace('{WA}', 'X') and re.search(r'\{[A-Za-z_]+\}', re.sub(r'<script.*?</script>', '', s, flags=re.S)): fail('placeholder left')
    print('  title', len(title), '| desc', len(desc), '| h1 ok | words', len(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>', '', s, flags=re.S)).split()))
# hub anchor into USA page
usa = open(f'{SITE}/prayer-times/usa/index.html', encoding='utf8').read()
if 'id="h-method"' not in usa: fail('hub links to #h-method which is missing')
print('FAILURES:', bad); sys.exit(1 if bad else 0)
