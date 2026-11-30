"""Build the Canada index and the Ontario / Alberta / British Columbia hub pages from the live Ontario page shell.
Usage: python3 -I build_hubs.py <src_pages_dir> <out_dir>"""
import sys, re, json, html, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hub_content import INDEX, HUBS
from city_content import CITIES

SRC, OUT = sys.argv[1], sys.argv[2]
esc = lambda t: html.escape(t, quote=False)
attr = lambda t: html.escape(t, quote=True)
NAMES = {k: v['name'] for k, v in CITIES.items()}
BASE = 'https://quranlyhub.org'
ORG = {"@type": "Organization", "name": "QuranlyHub", "url": BASE + "/", "email": "info@quranlyhub.com", "logo": BASE + "/images/logo-mark.webp", "areaServed": {"@type": "Country", "name": "Canada"}}

def link_ph(t):
    def r(m):
        k = m.group(1)
        if k in NAMES: return f'<a href="/online-quran-classes-{k}/">{esc(NAMES[k])}</a>'
        if k == 'courses': return '<a href="/#courses">course list</a>'
        if k == 'pricing': return '<a href="/pricing/">pricing page</a>'
        raise KeyError(k)
    return re.sub(r'\{([a-z-]+)\}', r, t)

def paras(lst): return ''.join(f'<p>{link_ph(esc(t).replace("&#x27;", chr(39)))}</p>' for t in lst)

def sec(inner, tint=False, label=None, hid=None):
    cls = 'section section-tint' if tint else 'section'
    a = f' aria-labelledby="{hid}"' if hid else ''
    return f'  <section class="{cls}"{a}>\n    <div class="container narrow">\n{inner}\n    </div>\n  </section>'

def hub_body(h):
    out = []
    for i, (hd, ps) in enumerate(h['sections']):
        out.append(sec(f'      <h2 id="h-s{i}">{esc(hd)}</h2>\n      {paras(ps)}', False, hid=f'h-s{i}'))
    t = h['table']
    rows = ''.join(f'<tr><th scope="row"><a href="/online-quran-classes-{k}/">{esc(n)}</a></th><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>' for k, n, a, b, c in t['rows'])
    head = ''.join(f'<th scope="col">{esc(x)}</th>' for x in t['head'])
    out.append(sec(f'''      <h2 id="h-compare">The cities compared</h2>
      <div class="table-wrap"><table>
        <thead><tr>{head}</tr></thead>
        <tbody>{rows}</tbody>
      </table></div>''', True, hid='h-compare'))
    for i, (hd, ps) in enumerate(h['after_table']):
        out.append(sec(f'      <h2 id="h-a{i}">{esc(hd)}</h2>\n      {paras(ps)}', i % 2 == 1, hid=f'h-a{i}'))
    out.append(sec('      <p class="table-note">Sources: population counts from Statistics Canada, 2021 Census; clock rules from the provincial governments (<a href="https://www.alberta.ca/albertas-new-time-system">Alberta</a>, <a href="https://www2.gov.bc.ca/gov/content/governments/celebrating-british-columbia/daylight-saving-time">British Columbia</a>, <a href="https://gov.mb.ca/timechange/index.html">Manitoba</a>). Last updated 30 November 2026.</p>', False))
    return '\n\n'.join(out)

def index_body(x):
    out = [sec(f'      {paras(x["intro"])}', False)]
    rows = ''
    for prov, cities, clock, gap in x['table_rows']:
        links = ', '.join(f'<a href="/online-quran-classes-{c}/">{esc(NAMES[c])}</a>' for c in cities)
        rows += f'<tr><th scope="row">{esc(prov)}</th><td>{links}</td><td>{esc(clock)}</td><td>{esc(gap)}</td></tr>'
    out.append(sec(f'''      <h2 id="h-clock">Provinces, cities and clocks</h2>
      <div class="table-wrap"><table>
        <thead><tr><th scope="col">Province</th><th scope="col">City pages</th><th scope="col">Clock</th><th scope="col">Pakistan is ahead by</th></tr></thead>
        <tbody>{rows}</tbody>
      </table></div>''', True, hid='h-clock'))
    for i, (prov, hub, blurb, cities) in enumerate(x['province_blurbs']):
        head = f'<a href="{hub}">{esc(prov)}</a>' if hub else esc(prov)
        lis = ''.join(f'<li><a href="/online-quran-classes-{k}/">{esc(n)}</a>: {esc(t)}</li>' for k, n, t in cities)
        out.append(sec(f'      <h2 id="h-p{i}">{head}</h2>\n      <p>{esc(blurb)}</p>\n      <ul>{lis}</ul>', i % 2 == 1, hid=f'h-p{i}'))
    out.append(sec('      <p class="table-note">Sources: population counts from Statistics Canada, 2021 Census; clock rules from the provincial governments (<a href="https://www.alberta.ca/albertas-new-time-system">Alberta</a>, <a href="https://www2.gov.bc.ca/gov/content/governments/celebrating-british-columbia/daylight-saving-time">British Columbia</a>, <a href="https://gov.mb.ca/timechange/index.html">Manitoba</a>). Last updated 30 November 2026.</p>', False))
    return '\n\n'.join(out)

def itemlist(cities):
    return {"@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": NAMES[c] , "url": f"{BASE}/online-quran-classes-{c}/"} for i, c in enumerate(cities, 1)]}

def make(page, kind):
    s = open(f'{SRC}/online-quran-classes-ontario.html', encoding='utf8').read()
    slug = page['slug']; url = f'{BASE}/online-quran-classes-{slug}/'
    old_title = html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1)).strip()
    old_desc = re.search(r'<meta name="description" content="(.*?)">', s).group(1)
    s = s.replace(html.escape(old_title, quote=False), esc(page['title'])).replace(old_title, page['title'])
    s = s.replace(old_desc, attr(page['desc']))
    s = s.replace('https://quranlyhub.org/online-quran-classes-ontario/', url)
    # structured data: drop the old blocks, add one graph for this page
    s = re.sub(r'<script type="application/ld\+json">.*?</script>\s*', '', s, flags=re.S)
    cities = [c for r in INDEX['table_rows'] for c in r[1]] if kind == 'index' else [r[0] for r in page['table']['rows']]
    crumbs = [("Home", BASE + "/"), (page['crumb'], url)]
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": page['title'], "url": url, "description": page['desc'], "inLanguage": "en-CA", "isPartOf": {"@type": "Organization", "name": "QuranlyHub", "url": BASE + "/"}},
        ORG,
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(crumbs, 1)]},
        itemlist(cities)]}
    ld = '<script type="application/ld+json">\n' + json.dumps(graph, indent=2, ensure_ascii=False) + '\n</script>\n'
    s = s.replace('<link rel="stylesheet" href="/styles-v3.css?v=49">', '<link rel="stylesheet" href="/styles-v3.css?v=49">\n' + ld, 1)
    # breadcrumb text, h1, lead
    s = s.replace('<span aria-current="page">Online Quran Classes in Ontario</span>', f'<span aria-current="page">{esc(page["crumb"])}</span>')
    s = re.sub(r'<h1>.*?</h1>', f"<h1>{esc(page['h1'])}</h1>", s, count=1, flags=re.S)
    s = re.sub(r'<p class="lead">.*?</p>', f"<p class=\"lead\">{esc(page['lead'])}</p>", s, count=1, flags=re.S)
    i_hero_end = s.find('</section>', s.find('<section class="hero')) + len('</section>')
    i_pricing = s.find('<section class="section section-tint" id="pricing"')
    i_faq = s.find('<section class="section" aria-labelledby="h-faq">')
    i_trial = s.find('<section class="section" id="free-trial">')
    assert 0 < i_hero_end < i_pricing < i_faq < i_trial
    body = index_body(page) if kind == 'index' else hub_body(page)
    s = s[:i_hero_end] + '\n\n' + body + '\n\n  ' + s[i_pricing:i_faq] + s[i_trial:]
    return s

if __name__ == '__main__':
    pages = [('index', INDEX)] + [('hub', h) for h in HUBS.values()]
    for kind, p in pages:
        d = f"{OUT}/online-quran-classes-{p['slug']}"
        os.makedirs(d, exist_ok=True)
        open(f'{d}/index.html', 'w', encoding='utf8').write(make(p, kind))
        print(p['slug'])
