"""Build the prayer times hub: /prayer-times/index.html (country directory + shared explainers).
Usage: python3 -I build_prayer_hub.py <site_dir>
Numbers in the text come from the same engine the calculators use (site/prayer-times/assets/prayer-times.js)."""
import sys, os, re, json, html, subprocess, datetime
from zoneinfo import ZoneInfo

SITE = sys.argv[1]
ASSETS = os.path.join(SITE, 'prayer-times', 'assets')
OUT = os.path.join(SITE, 'prayer-times')
URL = 'https://www.quranlyhub.org/prayer-times/'
USA_URL = 'https://www.quranlyhub.org/prayer-times/usa/'
TITLE = 'Prayer Times by Country: Free Calculator | QuranlyHub'
DESC = "Free Islamic prayer times calculator by country. Pick a country, then a city, for Fajr, Dhuhr, Asr, Maghrib and Isha, a countdown and a printable month."
UPDATED = '15 December 2026'
esc = lambda t: html.escape(t, quote=False)
attr = lambda t: html.escape(t, quote=True)

js = open(os.path.join(ASSETS, 'us-cities.js'), encoding='utf8').read()
CITIES = {c[0]: c for c in json.loads(js[js.index('window.PT_CITIES = ') + len('window.PT_CITIES = '):].rstrip().rstrip(';'))}
N_US = len(CITIES)
_uk = open(os.path.join(ASSETS, 'uk-cities.js'), encoding='utf8').read()
N_UK = len(json.loads(_uk[_uk.index('window.PT_CITIES = ') + len('window.PT_CITIES = '):].rstrip().rstrip(';')))
NL_DIR = os.path.join(SITE, 'nl', 'gebedstijden')
N_NL = len([d for d in os.listdir(NL_DIR) if os.path.isdir(os.path.join(NL_DIR, d))]) if os.path.isdir(NL_DIR) else 0
assert N_NL > 0, 'Dutch section not found in site dir; build the hub against the current main tree'
NL_CITIES = ['amsterdam', 'rotterdam', 'den-haag', 'utrecht']
assert all(os.path.exists(os.path.join(NL_DIR, c, 'index.html')) for c in NL_CITIES)

NODE = r'''
const E=require(require('path').resolve(process.argv[1]));const rows=JSON.parse(require('fs').readFileSync(0,'utf8'));
console.log(JSON.stringify(rows.map(r=>{const [y,m,d,lat,lon,tz,method,asr]=r;return E.compute(y,m,d,lat,lon,tz,{method,asr});})));
'''
def run(reqs):
    rows = []
    for cid, (y, m, d), method, asr in reqs:
        c = CITIES[cid]
        off = datetime.datetime(y, m, d, 20, tzinfo=datetime.timezone.utc).astimezone(ZoneInfo(c[5])).utcoffset().total_seconds() / 3600
        rows.append([y, m, d, c[3], c[4], off, method, asr])
    out = subprocess.run(['node', '-e', NODE, os.path.join(ASSETS, 'prayer-times.js')], input=json.dumps(rows), capture_output=True, text=True, check=True).stdout
    return json.loads(out)
def hm(h):
    m = round(h * 60) % 1440; hh, mm = divmod(m, 60)
    return f"{(hh + 11) % 12 + 1}:{mm:02d} {'am' if hh < 12 else 'pm'}"

DEC = (2026, 12, 21)
METHODS = [('isna', 'ISNA (Islamic Society of North America)', '15°'), ('mwl', 'Muslim World League', '18°'), ('egypt', 'Egyptian General Authority of Survey', '19.5°'),
           ('karachi', 'University of Islamic Sciences, Karachi', '18°'), ('makkah', 'Umm al-Qura, Makkah', '18.5°')]
res = run([('dallas-tx', DEC, m[0], 'standard') for m in METHODS])
fajr = {m[0]: r['fajr'] for m, r in zip(METHODS, res)}
spread = round((max(fajr.values()) - min(fajr.values())) * 60)
assert fajr['isna'] > fajr['mwl'] > fajr['egypt'] and 15 <= spread <= 60, (fajr, spread)   # bigger angle, earlier Fajr
rows = ''.join(f'<tr><th scope="row">{esc(n)}</th><td>{a}</td><td>{hm(fajr[k])}</td></tr>' for k, n, a in METHODS)

# shell
src = open(os.path.join(SITE, 'online-quran-classes-toronto', 'index.html'), encoding='utf8').read()
_css = re.search(r'<link rel="stylesheet" href="/styles-v3\.css\?v=\d+">', src)
head_fonts = src[src.index('<link rel="icon"'):_css.end()]
header = src[src.index('<a class="skip-link"'):src.index('<div class="nav-backdrop" id="nav-backdrop" hidden></div>') + len('<div class="nav-backdrop" id="nav-backdrop" hidden></div>')]
footer = src[src.index('<footer class="site-footer">'):]
WA_OLD = 'I%20want%20to%20book%20a%20free%20Quran%20trial%20class%20in%20Canada.'; WA_NEW = 'I%20want%20to%20ask%20about%20a%20free%20Quran%20trial%20class.'
fix = lambda s: s.replace(WA_OLD, WA_NEW).replace('href="#pricing"', 'href="/pricing/"').replace('href="#free-trial"', 'href="/free-trial/"')
header, footer = fix(header), fix(footer)
WA = 'https://wa.me/923439486140?text=Assalamu%20alaikum%2C%20' + WA_NEW

FAQ = [
 ("Which countries have prayer times on this site?",
  f"The United States has a calculator with {N_US} cities and the United Kingdom has one with {N_UK} cities, both in English. The Netherlands has {N_NL} city pages in Dutch, under Gebedstijden Nederland. Other countries are not available yet."),
 ("Why do two apps show different prayer times for the same city?",
  f"They use different settings. The calculation method sets the Fajr and Isha angles, and Asr has two readings of the shadow rule. Some apps also add safety minutes. In Dallas on 21 December, Fajr runs from {hm(fajr['isna'])} to {hm(fajr['mwl'])} to {hm(fajr['egypt'])} across just three methods."),
 ("Is a calculator as reliable as my masjid's timetable?",
  "Both start from the sun's position. Your masjid's timetable is the one your community prays by, and it may use a different method or add minutes of caution. Use the calculator to plan your day, and follow your masjid for the congregation."),
 ("Does the calculator store my location?",
  "No. Everything is calculated in your browser. If you press Use my location, the coordinates stay on your device, and your city and settings are saved only in that browser."),
]
def faq_html():
    out = []
    for i, (q, a) in enumerate(FAQ, 1):
        op = ' open' if i == 1 else ''; ex = 'true' if i == 1 else 'false'
        out.append(f'''        <div class="faq-item{op}">
          <button class="faq-q" aria-expanded="{ex}" aria-controls="faq-a{i}" id="faq-q{i}"><span>{esc(q)}</span><svg class="icon faq-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"/></svg></button>
          <div class="faq-a" id="faq-a{i}" role="region" aria-labelledby="faq-q{i}"><p>{esc(a)}</p></div>
        </div>''')
    return '\n'.join(out)

ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "CollectionPage", "name": TITLE, "url": URL, "description": DESC, "inLanguage": "en", "dateModified": "2026-12-15",
     "isPartOf": {"@type": "Organization", "name": "QuranlyHub", "url": "https://www.quranlyhub.org/"}},
    {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Prayer times in the USA", "url": USA_URL}, {"@type": "ListItem", "position": 2, "name": "Prayer times in the United Kingdom", "url": "https://www.quranlyhub.org/prayer-times/uk/"}]},
    {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://www.quranlyhub.org/"},
        {"@type": "ListItem", "position": 2, "name": "Prayer Times", "item": URL}]},
    {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]}

BODY = f'''
<main id="main" class="pt-page">
  <section class="pt-hero" aria-labelledby="pt-h1">
    <div class="container">
      <p class="eyebrow">Free prayer times calculator</p>
      <h1 id="pt-h1">Prayer Times by Country</h1>
      <p class="lead">Pick a country to see today's Fajr, Dhuhr, Asr, Maghrib and Isha for its cities. Each page uses your city's own clock, so daylight saving time is already counted.</p>
      <ul class="pt-countries">
        <li class="pt-country">
          <h2 class="pt-country-name"><a href="/prayer-times/usa/">United States</a></h2>
          <p>{N_US} cities in six time zones. Starts with the ISNA method, follows each city's clock through daylight saving time, and lets you match your masjid with minute adjustments.</p>
          <a class="btn btn-primary" href="/prayer-times/usa/">Open USA prayer times</a>
        </li>
        <li class="pt-country">
          <h2 class="pt-country-name"><a href="/prayer-times/uk/">United Kingdom</a></h2>
          <p>{N_UK} cities, from London and Birmingham to Glasgow. Shows Standard and Hanafi Asr side by side, applies a summer rule for Fajr and Isha, and follows GMT and British Summer Time.</p>
          <a class="btn btn-primary" href="/prayer-times/uk/">Open UK prayer times</a>
        </li>
        <li class="pt-country">
          <h2 class="pt-country-name"><a href="/nl/gebedstijden/" hreflang="nl">Netherlands</a></h2>
          <p>{N_NL} city pages in Dutch, from Amsterdam and Rotterdam to Den Haag and Utrecht, with a Qibla compass and a choice of 18°, 15° or 12° methods.</p>
          <a class="btn btn-primary" href="/nl/gebedstijden/" hreflang="nl" lang="nl">Gebedstijden Nederland</a>
        </li>
      </ul>
      <p class="pt-hint">More countries will follow.</p>
    </div>
  </section>

  <section class="section" aria-labelledby="h-byprayer">
    <div class="container narrow">
      <h2 id="h-byprayer">Today's times, prayer by prayer</h2>
      <p>Looking for one prayer? These pages show today's time for UK and US cities, refreshed daily, with how that prayer changes through the year.</p>
      <ul class="pt-citylinks"><li><a href="/prayer-times/fajr-time/">Fajr time</a></li><li><a href="/prayer-times/dhuhr-time/">Dhuhr time</a></li><li><a href="/prayer-times/asr-time/">Asr time</a></li><li><a href="/prayer-times/maghrib-time/">Maghrib time</a></li><li><a href="/prayer-times/isha-time/">Isha time</a></li><li><a href="/prayer-times/ramadan-2027/">Ramadan 2027 timetable</a></li></ul>
    </div>
  </section>

  <section class="section" aria-labelledby="h-how">
    <div class="container narrow">
      <h2 id="h-how">How a prayer time calculator works</h2>
      <p>A prayer time is the moment the sun reaches a set position in the sky. Fajr and Isha depend on how far below the horizon the sun is. Sunrise and Maghrib depend on the sun touching the horizon, Dhuhr on its highest point, and Asr on the length of a shadow.</p>
      <p>A calculator needs three inputs: your latitude and longitude, the date, and a calculation method. It finds the sun's position for those inputs, solves for each event, and converts the result to your city's clock, including daylight saving time where it applies.</p>
    </div>
  </section>

  <section class="section section-tint" aria-labelledby="h-method">
    <div class="container narrow">
      <h2 id="h-method">Why the method changes the answer</h2>
      <p>The method is the part people forget. It sets the Fajr and Isha angles, and a bigger angle means an earlier Fajr and a later Isha. Here is the same morning, 21 December in Dallas, under each of the five methods the USA calculator offers.</p>
      <div class="table-wrap"><table>
        <caption class="pt-sr">Fajr in Dallas on 21 December 2026 under five calculation methods</caption>
        <thead><tr><th scope="col">Method</th><th scope="col">Fajr angle</th><th scope="col">Fajr in Dallas</th></tr></thead>
        <tbody>{rows}</tbody>
      </table></div>
      <p>The spread is {spread} minutes. Each method is used somewhere: ISNA in North America, the Muslim World League in Europe and parts of the Far East, the Egyptian method in Africa, Syria, Iraq, Lebanon and Malaysia, Karachi in South Asia, and Umm al-Qura on the Arabian Peninsula. The <a href="/prayer-times/usa/#h-method">USA page</a> compares the Isha angles too. Pick the method your local masjid follows.</p>
    </div>
  </section>

  <section class="section" aria-labelledby="h-check">
    <div class="container narrow">
      <h2 id="h-check">How the times were checked</h2>
      <p>We compared the USA calculator with an independent astronomy library for {N_US} US cities on five dates between December 2026 and September 2027. Sunrise, sunset and solar noon agreed within one minute, and Asr matched the shadow rule. Times are rounded to the minute. Method angles follow the published tables at <a href="https://aladhan.com/calculation-methods">aladhan.com/calculation-methods</a>.</p>
    </div>
  </section>

  <section class="section section-tint" aria-labelledby="h-cta">
    <div class="container narrow">
      <div class="pt-cta">
        <h2 id="h-cta">Praying with correct recitation</h2>
        <p>Knowing when to pray is the first step. Reciting Al-Fatiha and the short surahs correctly is the next. Our guides on <a href="/free-resources/how-to-make-wudu/">how to make wudu</a> and <a href="/free-resources/how-to-pray-salah/">how to pray salah</a> are free. For live one-to-one lessons on Zoom, start with <a href="/courses/noorani-qaida/">Noorani Qaida</a> or <a href="/courses/quran-reading-tajweed/">Tajweed</a>.</p>
        <p><a class="btn btn-gold" href="{WA}">Ask about a free trial class</a></p>
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="h-faq">
    <div class="container narrow">
      <h2 id="h-faq">Prayer times questions</h2>
      <div class="faq" id="faq">
{faq_html()}
      </div>
      <p class="table-note">Last updated {UPDATED}.</p>
    </div>
  </section>
</main>
'''

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(TITLE)}</title>
<meta name="description" content="{attr(DESC)}">
<link rel="canonical" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="QuranlyHub">
<meta property="og:title" content="{attr(TITLE)}">
<meta property="og:description" content="{attr(DESC)}">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="https://www.quranlyhub.org/images/hero-com-v2.webp">
<meta name="theme-color" content="#0F1B3D">
{head_fonts}
<link rel="stylesheet" href="/prayer-times/assets/prayer-tool.css?v=1">
<script type="application/ld+json">
{json.dumps(ld, indent=2, ensure_ascii=False)}
</script>
</head>
<body>
{header}
<nav class="breadcrumbs" aria-label="Breadcrumb">
  <div class="container">
    <a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">Prayer Times</span>
  </div>
</nav>
{BODY}
{footer}'''
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(page)
print('hub built', len(page), 'spread', spread, {k: hm(v) for k, v in fajr.items()})
