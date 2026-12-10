"""Site-wide pass: Australia in the Locations menu and footer, neutral footer text, sitemap entry, llms.txt.
Usage: python3 -I tools/add_australia_links.py site"""
import sys, glob, re
D = sys.argv[1]
AU = '<a href="/online-quran-classes-australia/">Australia</a>'
CA = '<a href="/online-quran-classes-canada/">Canada</a>'
n = 0
for f in glob.glob(f'{D}/**/index.html', recursive=True):
    s = open(f, encoding='utf8').read(); o = s
    m = re.search(r'(Locations <svg.*?</svg></button>\s*<div class="nav-drop">\n)', s, re.S)
    if m and AU not in s[m.end():m.end() + 400]:
        s = s[:m.end()] + f'          {AU}\n          {CA}\n' + s[m.end():]
    CITY = ''.join(f'          <a href="/online-quran-classes-{c}/">{c.title()}</a>\n' for c in ('sydney', 'melbourne', 'brisbane'))
    if m and 'online-quran-classes-sydney/">Sydney' not in s:
        k = s.index(AU, m.start()) + len(AU) + 1
        s = s[:k] + '\n' + CITY.rstrip('\n') + s[k:]
    old = '<a href="/online-quran-classes-canada/">Quran Classes by City</a>'
    if old in s and 'Quran Classes in Australia</a>' not in s:
        s = s.replace(old, old + '\n      <a href="/online-quran-classes-australia/">Quran Classes in Australia</a>', 1)
    s = s.replace('<p>Live one-to-one Quran classes in Canada, for kids and adults, in every province and time zone.</p>',
                  '<p>Live one-to-one Quran classes for kids and adults in Canada, Australia and worldwide.</p>')
    s = s.replace('<p>&copy; 2026 QuranlyHub. Live one-to-one Quran classes in Canada.</p>', '<p>&copy; 2026 QuranlyHub. Live one-to-one Quran classes online.</p>')
    if s != o:
        open(f, 'w', encoding='utf8').write(s); n += 1
print('pages updated', n)
sm = open(f'{D}/sitemap.xml', encoding='utf8').read()
for slug in ('sydney', 'melbourne', 'brisbane'):
    if f'online-quran-classes-{slug}/' not in sm:
        sm = sm.replace('</urlset>', f'  <url>\n    <loc>https://www.quranlyhub.org/online-quran-classes-{slug}/</loc>\n    <lastmod>2026-12-10</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>')
if 'online-quran-classes-australia' not in sm:
    ent = '  <url>\n    <loc>https://www.quranlyhub.org/online-quran-classes-australia/</loc>\n    <lastmod>2026-12-10</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.9</priority>\n  </url>\n'
    sm = sm.replace('</urlset>', ent + '</urlset>')
sm = re.sub(r'(<loc>https://www\.quranlyhub\.org/</loc>\s*<lastmod>)[^<]*', r'\g<1>2026-12-10', sm)
open(f'{D}/sitemap.xml', 'w', encoding='utf8').write(sm)
print('sitemap urls', sm.count('<loc>'))
