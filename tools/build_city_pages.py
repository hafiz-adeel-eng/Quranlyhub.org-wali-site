"""Rebuild the 15 city landing pages from the live HTML in SRC, swapping in the copy from city_content.py.
Usage: python3 -I build_city_pages.py <src_pages_dir> <out_dir>
src_pages_dir holds the fetched live pages named online-quran-classes-<slug>.html
"""
import sys, re, json, html, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from city_content import CITIES
from suntimes import out as SUN
from city_extra import EXTRA
from city_faqs import FAQS
from city_links import RELATED

SRC, OUT = sys.argv[1], sys.argv[2]
esc = lambda t: html.escape(t, quote=False)
attr = lambda t: html.escape(t, quote=True)

def clock(h):  # hour (0-47) to text
    day = 'the next day ' if h >= 24 else ''
    h %= 24
    ap = 'am' if h < 12 else 'pm'
    return f"{(h-1)%12+1} {ap}", day

def gap_sentence(slug, c):
    s = SUN[slug]; d, j = s['pk_dec'], s['pk_jun']
    t1, d1 = clock(17+d); t2, d2 = clock(17+j)
    if d == j:
        return (f"Pakistan is {d} hours ahead of {c['name']} all year, so a 5 pm lesson here is {t1} {d1.strip()} in Pakistan, "
                "which helps when you plan a call with family back home.").replace('  ', ' ')
    return (f"Pakistan is {d} hours ahead of {c['name']} in winter and {j} hours ahead in summer, so 5 pm here is {t1} {d1.strip()} in Pakistan in December and {t2} {d2.strip()} in June, "
            "which helps when you plan a call with family back home.").replace('  ', ' ')

GOV = {
 'alberta': '<a href="https://www.alberta.ca/albertas-new-time-system">Government of Alberta, Alberta\'s new time system</a>',
 'bc': '<a href="https://www2.gov.bc.ca/gov/content/governments/celebrating-british-columbia/daylight-saving-time">Government of British Columbia, daylight saving time</a>',
 'mb': '<a href="https://gov.mb.ca/timechange/index.html">Government of Manitoba, time change</a>',
}
DEFAULT_SOURCE = 'Sources: population counts from Statistics Canada, 2021 Census; sunrise and sunset calculated for the city and rounded to the minute. Last updated 30 November 2026.'
def _src(g): return f'Sources: population counts from Statistics Canada, 2021 Census; clock rules from {GOV[g]}; sunrise and sunset calculated for the city and rounded to the minute. Last updated 30 November 2026.'
SOURCES = {'calgary': _src('alberta'), 'edmonton': _src('alberta'), 'vancouver': _src('bc'), 'surrey': _src('bc'), 'winnipeg': _src('mb')}

def build_sections(slug, c):
    s = SUN[slug]
    n = c['name']
    p = lambda t: f"<p>{esc(t)}</p>"
    out = []
    out.append(f'''  <section class="section" aria-label="{attr(n)} Muslim community">
    <div class="container narrow">
      {''.join(p(t) for t in c['community'])}
    </div>
  </section>''')
    if c['near']:
        out.append(f'''  <section class="section section-tint" aria-labelledby="h-near">
    <div class="container narrow">
      <h2 id="h-near">{esc(c['near_h2'])}</h2>
      {''.join(p(t) for t in c['near'])}
    </div>
  </section>''')
    eh, ep = EXTRA[slug]
    out.append(f'''  <section class="section" aria-labelledby="h-extra">
    <div class="container narrow">
      <h2 id="h-extra">{esc(eh)}</h2>
      {''.join(p(t) for t in ep)}
    </div>
  </section>''')
    out.append(f'''  <section class="section section-tint" aria-labelledby="h-times">
    <div class="container narrow">
      <h2 id="h-times">Lesson times in {esc(n)}: sunrise, sunset and the gap to Pakistan</h2>
      <p>These times are calculated for {esc(n)} and are close to, not exact. Use your local prayer calendar for the daily timetable. {esc(gap_sentence(slug, c))}</p>
      <table class="data-table">
        <thead><tr><th scope="col">Date</th><th scope="col">Sunrise</th><th scope="col">Sunset</th></tr></thead>
        <tbody>
          <tr><th scope="row">December 21</th><td>{s['dec_rise']}</td><td>{s['dec_set']}</td></tr>
          <tr><th scope="row">June 21</th><td>{s['jun_rise']}</td><td>{s['jun_set']}</td></tr>
        </tbody>
      </table>
    </div>
  </section>''')
    out.append(f'''  <section class="section" aria-labelledby="h-related">
    <div class="container narrow">
      <h2 id="h-related">Nearby cities</h2>
      <p>{RELATED[slug]}</p>
      <p>For a female teacher in {esc(n)}, see our <a href="/female-quran-teacher-canada/">female Quran teacher page</a> and ask for her when you book. The trial class is then with her.</p>
      <p class="table-note">{SOURCES.get(slug, DEFAULT_SOURCE)}</p>
    </div>
  </section>''')
    return '\n\n'.join(out)

def faq_html(n, faqs):
    items = []
    for i, (q, a) in enumerate(faqs, 1):
        op = ' open' if i == 1 else ''
        ex = 'true' if i == 1 else 'false'
        items.append(f'''        <div class="faq-item{op}">
          <button class="faq-q" aria-expanded="{ex}" aria-controls="faq-a{i}" id="faq-q{i}"><span>{esc(q)}</span><svg class="icon faq-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"/></svg></button>
          <div class="faq-a" id="faq-a{i}" role="region" aria-labelledby="faq-q{i}"><p>{esc(a)}</p></div>
        </div>''')
    return '\n'.join(items)

def faq_jsonld(faqs):
    return json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
        indent=2, ensure_ascii=False)

def rebuild(slug, c):
    c = dict(c, faqs=FAQS[slug])
    src = open(f'{SRC}/online-quran-classes-{slug}.html', encoding='utf8').read()
    s = src
    old_title = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    old_desc = re.search(r'<meta name="description" content="(.*?)">', s).group(1)
    # head
    s = s.replace(old_title, attr(c['title']))
    s = s.replace(old_desc, attr(c['desc']))
    # hero
    s = re.sub(r'<h1>.*?</h1>', f"<h1>{esc(c['h1'])}</h1>", s, count=1, flags=re.S)
    s = re.sub(r'<p class="lead">.*?</p>', f"<p class=\"lead\">{esc(c['lead'])}</p>", s, count=1, flags=re.S)
    # body: replace everything between the hero section end and the courses section; keep courses; drop old adults/female/cost
    i_hero_end = s.find('</section>', s.find('<section class="hero')) + len('</section>')
    i_courses = s.find('<section class="section" aria-labelledby="h-courses">')
    i_courses_end = s.find('</section>', i_courses) + len('</section>')
    i_pricing = s.find('<section class="section section-tint" id="pricing"')
    i_faq = s.find('<section class="section" aria-labelledby="h-faq">')
    i_trial = s.find('<section class="section" id="free-trial">')
    assert 0 < i_hero_end < i_courses < i_courses_end < i_pricing < i_faq < i_trial, slug
    n0 = c['name']
    courses = f'''<section class="section" aria-labelledby="h-courses">
    <div class="container narrow">
      <h2 id="h-courses">Courses available to {esc(n0)} students</h2>
      <p>Start with <a href="/courses/noorani-qaida/">Noorani Qaida</a> if you cannot yet read, then <a href="/courses/quran-reading-tajweed/">Tajweed</a>, <a href="/courses/quran-memorization-hifz/">Hifz</a>, <a href="/courses/quran-tafseer/">Tafseer</a>, <a href="/courses/quranic-arabic/">Quranic Arabic</a> or <a href="/courses/islamic-studies/">Islamic Studies</a>. The trial class is where the teacher hears the recitation and says which course fits.</p>
    </div>
  </section>'''
    pricing = s[i_pricing:i_faq]
    n = c['name']
    price_note = f'''  <section class="section" aria-label="Fees">
    <div class="container narrow">
      <p>Fees are the same in every city and the full terms, including cancellation and the 10% second-child discount, are on the <a href="/pricing/">pricing page</a>.</p>
    </div>
  </section>

  '''
    faq = f'''<section class="section" aria-labelledby="h-faq">
    <div class="container narrow">
      <h2 id="h-faq">Questions from {esc(n)} families</h2>
      <div class="faq" id="faq">
{faq_html(n, c['faqs'])}
      </div>
    </div>
  </section>

  '''
    s = s[:i_hero_end] + '\n\n' + build_sections(slug, c) + '\n\n  ' + courses + '\n\n  ' + price_note + pricing + faq + s[i_trial:]
    # structured data: swap the FAQPage block
    s = re.sub(r'(<script type="application/ld\+json">\s*)\{\s*"@context": "https://schema.org",\s*"@type": "FAQPage".*?\n\}(\s*</script>)',
               lambda m: m.group(1) + faq_jsonld(c['faqs']) + m.group(2), s, count=1, flags=re.S)
    # any remaining occurrence of the old title/description in the WebPage JSON-LD
    s = s.replace(html.unescape(old_title), c['title']).replace(html.unescape(old_desc), c['desc'])
    return s

if __name__ == '__main__':
    for slug, c in CITIES.items():
        page = rebuild(slug, c)
        d = f'{OUT}/online-quran-classes-{slug}'
        os.makedirs(d, exist_ok=True)
        open(f'{d}/index.html', 'w', encoding='utf8').write(page)
        print(slug, len(page))
