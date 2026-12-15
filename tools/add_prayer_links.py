"""Link the prayer times hub into the site: footer on every page, the free-resources index, the salah guide, and the sitemap.
Idempotent. Usage: python3 -I add_prayer_links.py <site_dir>"""
import sys, os, re, glob
SITE = sys.argv[1]
FOOT_OLD = '      <a href="/free-resources/">Free Resources</a>\n      <a href="/child-safeguarding/">'
FOOT_NEW = '      <a href="/free-resources/">Free Resources</a>\n      <a href="/prayer-times/">Prayer Times</a>\n      <a href="/child-safeguarding/">'
n = 0
for f in glob.glob(f'{SITE}/**/index.html', recursive=True) + [f'{SITE}/404.html']:
    if not os.path.exists(f): continue
    s = open(f, encoding='utf8').read()
    i = s.find('<footer class="site-footer">')
    if i < 0 or '/prayer-times/">Prayer Times' in s[i:]: continue
    if FOOT_OLD in s[i:]:
        open(f, 'w', encoding='utf8').write(s[:i] + s[i:].replace(FOOT_OLD, FOOT_NEW, 1)); n += 1
print('footers updated:', n)

# header "Prayer Times" dropdown (added to every page by the Dutch work): put the hub and USA first
HEAD_OLD = '          <a href="/nl/gebedstijden/" hreflang="nl">Gebedstijden Nederland</a>'
HEAD_NEW = '          <a href="/prayer-times/">All countries</a>\n          <a href="/prayer-times/usa/">United States</a>\n' + HEAD_OLD
h = 0
for f in glob.glob(f'{SITE}/**/*.html', recursive=True):
    s = open(f, encoding='utf8').read()
    if HEAD_OLD in s and '<a href="/prayer-times/usa/">United States</a>' not in s:
        open(f, 'w', encoding='utf8').write(s.replace(HEAD_OLD, HEAD_NEW, 1)); h += 1
UKL = '          <a href="/prayer-times/usa/">United States</a>\n'
u = 0
for f in glob.glob(f'{SITE}/**/*.html', recursive=True):
    s_ = open(f, encoding='utf8').read()
    if UKL in s_ and '<a href="/prayer-times/uk/">United Kingdom</a>' not in s_:
        open(f, 'w', encoding='utf8').write(s_.replace(UKL, UKL + '          <a href="/prayer-times/uk/">United Kingdom</a>\n', 1)); u += 1
print('header dropdowns updated:', h, '| UK link added:', u)

ARROW = '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>'
CARD = f'''        <article class="card">
          <h3 class="card-title">Prayer Times by Country</h3>
          <p class="card-text">Free prayer times for {{N}} US cities: Fajr, Dhuhr, Asr, Maghrib and Isha, a countdown to the next prayer, and a monthly timetable you can print.</p>
          <p class="card-meta">Free tool &middot; Calculated on your device</p>
          <a class="card-link" href="/prayer-times/">Open prayer times {ARROW}</a>
        </article>
'''
import json
js = open(f'{SITE}/prayer-times/assets/us-cities.js', encoding='utf8').read()
N = len(json.loads(js[js.index('window.PT_CITIES = ') + 19:].rstrip().rstrip(';')))
f = f'{SITE}/free-resources/index.html'; s = open(f, encoding='utf8').read()
if '/prayer-times/' not in s[s.find('<main'):s.find('<footer')]:
    marker = '<a class="card-link" href="/free-resources/how-to-make-wudu/">'
    i = s.index(marker); j = s.index('</article>\n', i) + len('</article>\n')
    s = s[:j] + CARD.replace('{N}', str(N)) + s[j:]
    open(f, 'w', encoding='utf8').write(s); print('free-resources card added')

f = f'{SITE}/free-resources/how-to-pray-salah/index.html'; s = open(f, encoding='utf8').read()
old = '<p><strong>Before you pray:</strong> make wudu first. <a href="/free-resources/how-to-make-wudu/">See how to make wudu, step by step</a>.</p>'
if '/prayer-times/' not in s[s.find('<main'):s.find('<footer')] and old in s:
    s = s.replace(old, old + '\n      <p><strong>When to pray:</strong> the five times change every day and from city to city. <a href="/prayer-times/">Find your prayer times</a>.</p>', 1)
    open(f, 'w', encoding='utf8').write(s); print('salah link added')

f = f'{SITE}/sitemap.xml'; s = open(f, encoding='utf8').read()
for loc, pr in (('https://www.quranlyhub.org/prayer-times/', '0.8'), ('https://www.quranlyhub.org/prayer-times/usa/', '0.9')):
    if loc not in s:
        s = s.replace('</urlset>', f'  <url>\n    <loc>{loc}</loc>\n    <lastmod>2026-12-15</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>{pr}</priority>\n  </url>\n</urlset>')
for cs in sorted(glob.glob(f'{SITE}/prayer-times/usa/*/index.html')) + sorted(glob.glob(f'{SITE}/prayer-times/uk/index.html')) + sorted(glob.glob(f'{SITE}/prayer-times/uk/*/index.html')) + sorted(glob.glob(f'{SITE}/prayer-times/*-time/index.html')) + sorted(glob.glob(f'{SITE}/prayer-times/ramadan-*/index.html')):
    rel = cs.split('/prayer-times/')[1][:-len('index.html')]
    loc = 'https://www.quranlyhub.org/prayer-times/' + rel
    if loc not in s:
        s = s.replace('</urlset>', f'  <url>\n    <loc>{loc}</loc>\n    <lastmod>2026-12-15</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>')
for loc in ('https://www.quranlyhub.org/free-resources/', 'https://www.quranlyhub.org/free-resources/how-to-pray-salah/'):
    s = re.sub(r'(<loc>' + re.escape(loc) + r'</loc>\s*<lastmod>)[^<]*', r'\g<1>2026-12-15', s)
open(f, 'w', encoding='utf8').write(s); print('sitemap urls:', s.count('<loc>'))
f = f'{SITE}/llms.txt'
if os.path.exists(f):
    t = open(f, encoding='utf8').read()
    line = '- [Prayer times by country](https://www.quranlyhub.org/prayer-times/): free prayer times calculators, starting with the USA (91 cities) and the Netherlands (Dutch)\n'
    if '/prayer-times/' not in t and '- [Free resources]' in t:
        t = t.replace('- [Free resources]', line + '- [Free resources]', 1); open(f, 'w', encoding='utf8').write(t); print('llms.txt line added')
