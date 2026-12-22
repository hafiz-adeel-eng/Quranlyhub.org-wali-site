#!/usr/bin/env python3
"""Build /free-resources/<slug>/ guides from tools/articles_content.py using the how-to-make-wudu page as the shell.
Usage: build_articles.py SITE_ROOT   (additive: also adds cards to /free-resources/, sitemap.xml, llms.txt)"""
import sys, os, re, json, html
sys.path.insert(0, os.path.dirname(__file__))
import articles_content as AC
SITE = sys.argv[1]; DATE0 = '2026-12-17'; BASE = 'https://www.quranlyhub.org'
tpl = open(os.path.join(SITE, 'free-resources/how-to-make-wudu/index.html'), encoding='utf-8').read()
WA = 'https://wa.me/923439486140?text=Assalamu%20alaikum%2C%20I%20want%20to%20book%20a%20free%20Quran%20trial%20class.'
BY = {a['slug']: a for a in AC.ARTICLES}
CHEV = re.search(r'<svg class="icon faq-chevron".*?</svg>', tpl, re.S).group(0)
ARROW = '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>'

def sub1(s, a, b):
    assert s.count(a) == 1, (a[:60], s.count(a)); return s.replace(a, b)
def cut(s, a, b):  # replace region from marker a up to (not incl.) marker b
    i = s.index(a); j = s.index(b, i); return s[:i], s[j:]

def page(a):
    DATE = a.get('date', DATE0)
    url = f"{BASE}/free-resources/{a['slug']}/"; full = a['title'] + ' | QuranlyHub'
    assert len(full) <= 60 and 100 <= len(a['desc']) <= 160, (a['slug'], len(full), len(a['desc']))
    s = tpl
    # head meta
    h0 = s.index('<title>'); h1 = s.index('<link rel="icon"')
    e = html.escape
    head = (f'<title>{e(full)}</title>\n<meta name="description" content="{e(a["desc"])}">\n<link rel="canonical" href="{url}">\n'
            f'<meta property="og:type" content="article">\n<meta property="og:site_name" content="QuranlyHub">\n<meta property="og:title" content="{e(full)}">\n'
            f'<meta property="og:description" content="{e(a["desc"])}">\n<meta property="og:url" content="{url}">\n<meta property="og:image" content="{BASE}/images/logo-mark.webp">\n'
            f'<meta name="twitter:card" content="summary">\n<meta name="theme-color" content="#0F766E">\n')
    # keep everything between theme-color and the first ld+json (icons/fonts/css)
    mid_i = s.index('<link rel="icon"'); ld_i = s.index('<script type="application/ld+json">')
    mid = s[mid_i:ld_i]
    faq = [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': an}} for q, an in a['faq']]
    ld1 = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': faq}
    ld2 = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Article', 'headline': a['h1'], 'description': a['desc'], 'url': url, 'inLanguage': 'en', 'datePublished': DATE, 'dateModified': DATE,
         'author': {'@type': 'Person', 'name': 'Adeel Ahmad', 'url': BASE + '/about-us/'}, 'publisher': {'@type': 'Organization', 'name': 'QuranlyHub', 'url': BASE + '/', 'logo': {'@type': 'ImageObject', 'url': BASE + '/images/logo-mark.webp'}},
         'mainEntityOfPage': url},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Free Resources', 'item': BASE + '/free-resources/'},
            {'@type': 'ListItem', 'position': 3, 'name': a['title'], 'item': url}]}]}
    lds = ''.join(f'<script type="application/ld+json">\n{json.dumps(x, indent=2, ensure_ascii=False)}\n</script>\n' for x in (ld1, ld2))
    tail_i = s.index('</head>')
    css = '<style>.ar{font-family:"Noto Naskh Arabic",serif;font-size:1.25em;line-height:1.8}.ar-cell{font-family:"Noto Naskh Arabic",serif;font-size:1.6rem;line-height:1.6;text-align:center;white-space:nowrap}.ar-table th,.ar-table td{padding:6px 8px;vertical-align:middle}.ar-table td:last-child{min-width:220px}.table-wrap{overflow-x:auto}</style>\n'
    s = s[:h0] + head + mid + lds + css + s[tail_i:]
    # breadcrumb
    s = sub1(s, '<span aria-current="page">How to Make Wudu</span>', f'<span aria-current="page">{e(a["title"])}</span>')
    s = sub1(s, '<p class="back-link"><a href="/">&larr; online Quran classes in Canada</a></p>', '<p class="back-link"><a href="/free-resources/">&larr; all free resources</a></p>')
    s = s.replace('%20in%20Canada.', '.')
    # main
    m0 = s.index('<main'); m1 = s.index('</main>') + 7
    cta_i = s.index('<section class="section section-tint" id="free-trial">', m0)
    cta = s[cta_i:m1 - 7]
    cta = re.sub(r'<p><strong>Practise Here.*?</p>', '<p><strong>Learn with a teacher.</strong> This guide works best alongside one-to-one lessons. Your first class is free: one 30-minute lesson with a real teacher, no card needed. Book on WhatsApp <a href="https://wa.me/923439486140">+92 343 9486140</a> or see <a href="/pricing/">pricing</a> and the <a href="/our-teachers/">teachers</a> before you decide.</p>', cta, flags=re.S)
    hero = (f'<main id="main" class="page-home">\n  <section class="hero hero--course">\n    <div class="container">\n      <div class="hero-inner">\n      <div class="hero-copy">\n      <p class="eyebrow">{a["eyebrow"]}</p>\n      <h1>{e(a["h1"])}</h1>\n      <p class="lead">{e(a["lead"])}</p>\n'
            f'      <div class="hero-perks">\n' + ''.join(f'        <span>{e(p)}</span>\n' for p in a['perks']) + '      </div>\n'
            f'      <div class="cta-row">\n        <a class="btn btn-gold" href="#free-trial">Book a free trial class</a>\n      </div>\n      </div>\n      </div>\n    </div>\n  </section>\n\n  ')
    body = ''.join(a['sections']())
    faqh = ''.join(
        f'<div class="faq-item{" open" if i == 1 else ""}"><button class="faq-q" aria-expanded="{"true" if i == 1 else "false"}" aria-controls="faq-a{i}" id="faq-q{i}"><span>{e(q)}</span>{CHEV}</button><div class="faq-a" id="faq-a{i}" role="region" aria-labelledby="faq-q{i}"><p>{e(an)}</p></div></div>'
        for i, (q, an) in enumerate(a['faq'], 1))
    rel = ''.join(f'<li><a href="/free-resources/{r}/">{e(BY[r]["title"])}</a></li>' for r in a['related'])
    faqs = (f'<section class="section section-tint" aria-labelledby="h-faq">\n    <div class="container narrow">\n      <h2 id="h-faq">{e(a["h1"].split(":")[0])}: Frequently Asked Questions</h2>\n      <div class="faq" id="faq">\n        {faqh}\n      </div>\n'
            f'      <h3>Keep Learning</h3>\n      <ul>{rel}<li><a href="/free-resources/">All free resources</a></li></ul>\n      <p class="freshness">Last reviewed: {DATE}. Written by Adeel Ahmad, MPhil in Tafseer.</p>\n    </div>\n  </section>\n\n  ')
    cta = cta.replace('section section-tint" id="free-trial"', 'section" id="free-trial"')
    s = s[:m0] + hero + body + '\n  ' + faqs + cta + '\n</main>' + s[m1:]
    s = s.replace('<span class="__cf_email__"', '<span class="__cf_email__"')
    return s

for a in AC.ARTICLES:
    d = os.path.join(SITE, 'free-resources', a['slug']); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page(a)); print('built', a['slug'])

# ---- hub cards, sitemap, llms.txt (idempotent)
hub = os.path.join(SITE, 'free-resources/index.html'); h = open(hub, encoding='utf-8').read()
cards = ''.join(f'''        <article class="card">
          <h3 class="card-title">{html.escape(a["title"])}</h3>
          <p class="card-text">{html.escape(a["desc"])}</p>
          <p class="card-meta">Free guide</p>
          <a class="card-link" href="/free-resources/{a["slug"]}/">Read the guide {ARROW}</a>
        </article>
''' for a in AC.ARTICLES)
if '/free-resources/tajweed-rules/' not in h:
    marker = '<section class="section section-tint" id="learn-to-read"'
    i = h.index(marker); j = h.index('</section>', i) + 10
    new = (f'\n\n  <section class="section" id="tajweed-guides" aria-labelledby="h-tajweed">\n    <div class="container">\n      <p class="section-label">Tajweed and Arabic Letters</p>\n      <h2 id="h-tajweed">Tajweed Rules and the Arabic Alphabet</h2>\n      <p class="section-sub">Short guides for readers who want to recite correctly.</p>\n      <div class="card-grid">\n{cards}      </div>\n    </div>\n  </section>')
    h = h[:j] + new + h[j:]
    h = h.replace('<a href="#learn-to-read">Learn to Read the Quran</a>', '<a href="#learn-to-read">Learn to Read the Quran</a> &middot; <a href="#tajweed-guides">Tajweed Guides</a>', 1)
    open(hub, 'w', encoding='utf-8').write(h)
sm = os.path.join(SITE, 'sitemap.xml'); x = open(sm, encoding='utf-8').read()
for a in AC.ARTICLES:
    loc = f'{BASE}/free-resources/{a["slug"]}/'
    if loc not in x:
        x = x.replace('</urlset>', f'  <url>\n    <loc>{loc}</loc>\n    <lastmod>{a.get('date', DATE0)}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n</urlset>')
open(sm, 'w', encoding='utf-8').write(x)
lt = os.path.join(SITE, 'llms.txt'); t = open(lt, encoding='utf-8').read()
if 'tajweed-rules' not in t:
    t = t.rstrip('\n') + '\n' + ''.join(f'- [{a["title"]}]({BASE}/free-resources/{a["slug"]}/): free guide\n' for a in AC.ARTICLES)
    open(lt, 'w', encoding='utf-8').write(t)
h = open(hub, encoding='utf-8').read(); changed = False
for a in AC.ARTICLES:
    if f'/free-resources/{a["slug"]}/' not in h:
        card = f'''        <article class="card">
          <h3 class="card-title">{html.escape(a["title"])}</h3>
          <p class="card-text">{html.escape(a["desc"])}</p>
          <p class="card-meta">Free guide</p>
          <a class="card-link" href="/free-resources/{a["slug"]}/">Read the guide {ARROW}</a>
        </article>
'''
        i = h.index('id="tajweed-guides"'); j = h.index('</article>', h.rindex('<article', i, h.index('</section>', i))) + len('</article>\n')
        h = h[:j] + card + h[j:]; changed = True
if changed: open(hub, 'w', encoding='utf-8').write(h)
print('done')
