"""Build /free-resources/times-for-islamic-prayers-usa/index.html.
Shell (head fonts/CSS, header, footer, scripts) comes from a built live page; copy and tool markup are here.
Static sunrise/Fajr/Maghrib table and every number quoted in the text are computed from the same engine the tool runs.
Usage: python3 -I build_prayer_page.py <site_dir>      (site_dir contains online-quran-classes-toronto/index.html)
"""
import sys, os, re, json, html, subprocess, datetime
from zoneinfo import ZoneInfo

SITE = sys.argv[1]
DIR = os.path.join(SITE, 'prayer-times', 'assets')          # shared tool files
OUT = os.path.join(SITE, 'prayer-times', 'usa')
URL = 'https://www.quranlyhub.org/prayer-times/usa/'
TITLE = 'Times for Islamic Prayers Today in the USA | QuranlyHub'
DESC = "Free Islamic prayer times for any US city. See today's Fajr, Dhuhr, Asr, Maghrib and Isha, the next prayer countdown and a printable monthly timetable."
UPDATED = '15 December 2026'
esc = lambda t: html.escape(t, quote=False)
attr = lambda t: html.escape(t, quote=True)

# ---------- numbers from the engine ----------
CITIES = {c[0]: c for c in json.load(open(os.path.join(DIR, 'cities.json')))} if os.path.exists(os.path.join(DIR, 'cities.json')) else None
if CITIES is None:  # parse us-cities.js
    js = open(os.path.join(DIR, 'us-cities.js'), encoding='utf8').read()
    arr = js[js.index('window.PT_CITIES = ') + len('window.PT_CITIES = '):].rstrip().rstrip(';')
    CITIES = {c[0]: c for c in json.loads(arr)}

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
    out = subprocess.run(['node', '-e', NODE, os.path.join(DIR, 'prayer-times.js')], input=json.dumps(rows), capture_output=True, text=True, check=True).stdout
    return json.loads(out)

def hm(h):
    m = round(h * 60) % 1440
    hh, mm = divmod(m, 60)
    return f"{(hh + 11) % 12 + 1}:{mm:02d} {'am' if hh < 12 else 'pm'}"

DEC, JUN = (2026, 12, 21), (2027, 6, 21)
TABLE = ['new-york-ny', 'dearborn-mi', 'chicago-il', 'dallas-tx', 'houston-tx', 'phoenix-az', 'denver-co', 'los-angeles-ca', 'seattle-wa', 'anchorage-ak']
reqs = [(c, d, 'isna', 'standard') for c in TABLE for d in (DEC, JUN)]
res = run(reqs)
T = {}
for (c, d, _, _), r in zip(reqs, res):
    T[(c, d)] = r

def clamped(cid, d):  # Fajr or Isha set by the night-fraction rule (angle never reached or outside the night fraction)
    r = T[(cid, d)]
    night = (r['sunrise'] - r['sunset']) % 24
    f = abs((r['sunrise'] - r['fajr']) % 24 - 15 / 60 * night) < 0.02
    i = abs((r['isha'] - r['sunset']) % 24 - 15 / 60 * night) < 0.02
    return (f, i)

clamp_jun = [c for c in TABLE if clamped(c, JUN)[0]]   # Fajr row of the table
clamp_jun_any = [c for c in TABLE if any(clamped(c, JUN))]
clamp_dec = [c for c in TABLE if any(clamped(c, DEC))]
assert clamp_jun_any == clamp_jun, (clamp_jun, clamp_jun_any)
NAMES_CLAMP = ' and '.join(CITIES[c][1] for c in clamp_jun)
assert 'anchorage-ak' in clamp_jun, clamp_jun
assert not clamp_dec, clamp_dec

# method gap: Dallas, Dec 21, Fajr ISNA vs MWL
a, b, c_ = run([('dallas-tx', DEC, 'isna', 'standard'), ('dallas-tx', DEC, 'mwl', 'standard'), ('dallas-tx', DEC, 'isna', 'hanafi')])
gap_fajr = round((a['fajr'] - b['fajr']) * 60)
gap_asr = round(c_['asr'] * 60 - a['asr'] * 60)
FAJR_ISNA, FAJR_MWL = hm(a['fajr']), hm(b['fajr'])
ASR_STD, ASR_HAN = hm(a['asr']), hm(c_['asr'])
assert 5 <= gap_fajr <= 40 and 20 <= gap_asr <= 90, (gap_fajr, gap_asr)

NY_D, NY_J = T[('new-york-ny', DEC)], T[('new-york-ny', JUN)]
SEA_D, SEA_J = T[('seattle-wa', DEC)], T[('seattle-wa', JUN)]
HOU_D, HOU_J = run([('houston-tx', DEC, 'isna', 'standard'), ('houston-tx', JUN, 'isna', 'standard')])
assert (SEA_J['maghrib'] - SEA_D['maghrib']) > (HOU_J['maghrib'] - HOU_D['maghrib']) + 1, 'seattle vs houston claim'

# ---------- shell from a built page ----------
src = open(os.path.join(SITE, 'online-quran-classes-toronto', 'index.html'), encoding='utf8').read()
_css = re.search(r'<link rel="stylesheet" href="/styles-v3\.css\?v=\d+">', src)
head_fonts = src[src.index('<link rel="icon"'):_css.end()]
header = src[src.index('<a class="skip-link"'):src.index('<div class="nav-backdrop" id="nav-backdrop" hidden></div>') + len('<div class="nav-backdrop" id="nav-backdrop" hidden></div>')]
footer = src[src.index('<footer class="site-footer">'):]
WA_OLD = 'I%20want%20to%20book%20a%20free%20Quran%20trial%20class%20in%20Canada.'
WA_NEW = 'I%20want%20to%20ask%20about%20a%20free%20Quran%20trial%20class.'
def fix(s):
    s = s.replace(WA_OLD, WA_NEW).replace('href="#pricing"', 'href="/pricing/"').replace('href="#free-trial"', 'href="/free-trial/"')
    return s
header, footer = fix(header), fix(footer)
WA = 'https://wa.me/923439486140?text=Assalamu%20alaikum%2C%20' + WA_NEW
# the shell's footer script block also drives the FAQ accordion, menus and WhatsApp bubble: keep it whole.

# ---------- copy ----------
FAQ = [
 ("What are the five daily prayer times in Islam?",
  "Fajr at dawn, Dhuhr after the sun passes its highest point, Asr in the afternoon, Maghrib at sunset and Isha after the evening twilight ends. Sunrise is not a prayer, but it marks the end of Fajr. Choose your city above to see today's exact times."),
 ("Which calculation method should I use in the USA?",
  f"ISNA is the default on this page and was designed for North American latitudes. If your masjid publishes a timetable, use the same method as the masjid. Open Settings and change it until Fajr and Isha match. The choice matters: in Dallas on 21 December, Fajr is {FAJR_ISNA} under ISNA and {FAJR_MWL} under the Muslim World League."),
 ("Do prayer times change with daylight saving time?",
  "The prayers follow the sun, so the clock time shifts by one hour when the clocks change. After clocks go forward in March, each prayer shows one hour later on the clock. After they go back in November, each shows one hour earlier. This page uses your city's own clock for every date, so the times are already correct. Hawaii and most of Arizona stay on standard time all year."),
 ("Why is my masjid's Fajr or Isha time different from this page?",
  "Masjids pick a calculation method, and some add a few minutes of caution to Fajr, Dhuhr or Maghrib. Many also publish the iqamah, the time the congregation stands to pray, which comes after the adhan. Compare against the adhan time, then use the minute adjustments under Settings to match your masjid."),
 ("When does Fajr end?",
  "Fajr ends at sunrise. The Sunrise row on this page shows that time for your city, so it is the last moment to start Fajr."),
 ("What time is Jumu'ah (Friday prayer)?",
  "Jumu'ah is prayed in the Dhuhr window on Friday, after the khutbah. Each masjid sets its own time, and many hold more than one sitting. This page shows when Dhuhr begins. Check your masjid for the Jumu'ah time."),
 ("Are the times correct for my exact location?",
  "They are calculated from the latitude and longitude of the city you pick, or from your device location if you choose Use my location. Two places in the same city differ by well under a minute, because one degree of longitude moves the sun's timing by about four minutes."),
 ("Does this page save or send my location?",
  "No. The calculation runs in your browser. If you press Use my location, the coordinates stay on your device. Your city and settings are remembered in your browser's local storage on that device, and you can clear them by clearing site data."),
]

METHOD_ROWS = [
 ('ISNA (Islamic Society of North America)', '15°', '15°', 'North America. The default on this page.'),
 ('Muslim World League', '18°', '17°', 'Europe and parts of the Far East.'),
 ('Egyptian General Authority of Survey', '19.5°', '17.5°', 'Africa, Syria, Iraq, Lebanon and Malaysia.'),
 ('University of Islamic Sciences, Karachi', '18°', '18°', 'South Asia, including Pakistan.'),
 ('Umm al-Qura, Makkah', '18.5°', '90 min after Maghrib', 'Saudi Arabia and the Arabian Peninsula.'),
]

def table_rows():
    out = ''
    for cid in TABLE:
        c = CITIES[cid]; d, j = T[(cid, DEC)], T[(cid, JUN)]
        star = '*' if cid in clamp_jun else ''
        out += (f'<tr><th scope="row">{esc(c[1])}, {c[2]}</th><td>{hm(d["fajr"])}</td><td>{hm(d["maghrib"])}</td>'
                f'<td>{hm(j["fajr"])}{star}</td><td>{hm(j["maghrib"])}</td></tr>')
    return out

def faq_html():
    items = []
    for i, (q, a) in enumerate(FAQ, 1):
        op = ' open' if i == 1 else ''
        ex = 'true' if i == 1 else 'false'
        items.append(f'''        <div class="faq-item{op}">
          <button class="faq-q" aria-expanded="{ex}" aria-controls="faq-a{i}" id="faq-q{i}"><span>{esc(q)}</span><svg class="icon faq-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"/></svg></button>
          <div class="faq-a" id="faq-a{i}" role="region" aria-labelledby="faq-q{i}"><p>{esc(a)}</p></div>
        </div>''')
    return '\n'.join(items)

DEFS = [
 ('Fajr', 'Starts at true dawn, when the sun is 15° below the horizon in the ISNA method used by default here. It ends at sunrise.'),
 ('Sunrise', 'Not a prayer. It marks the end of the Fajr time.'),
 ('Dhuhr', "Starts just after the sun passes its highest point and runs until Asr. On Fridays, Jumu'ah is prayed in this window, and each masjid sets its own time for it."),
 ('Asr', "Starts when an object's shadow equals its height plus its noon shadow (the Shafi'i, Maliki and Hanbali view, called Standard here), or twice its height (the Hanafi view). It ends at sunset."),
 ('Maghrib', 'Starts at sunset. Its time ends when Isha begins.'),
 ('Isha', 'Starts when the evening twilight has gone, with the sun 15° below the horizon in ISNA. Scholars differ on when it ends, so ask your imam about praying late at night.'),
]
defs_html = ''.join(f'<li class="pt-def"><h3>{n}</h3><p>{esc(t)}</p></li>' for n, t in DEFS)
method_rows = ''.join(f'<tr><th scope="row">{esc(a)}</th><td>{b}</td><td>{c}</td><td>{esc(d)}</td></tr>' for a, b, c, d in METHOD_ROWS)

ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "WebPage", "name": TITLE, "url": URL, "description": DESC, "inLanguage": "en-US", "dateModified": "2026-12-15",
     "isPartOf": {"@type": "Organization", "name": "QuranlyHub", "url": "https://www.quranlyhub.org/"}},
    {"@type": "WebApplication", "name": "Islamic Prayer Times Calculator for the USA", "url": URL, "applicationCategory": "LifestyleApplication",
     "operatingSystem": "Any", "isAccessibleForFree": True, "inLanguage": "en-US",
     "description": "Calculates Fajr, Dhuhr, Asr, Maghrib and Isha for any US city with the ISNA, Muslim World League, Egyptian, Karachi and Umm al-Qura methods.",
     "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "publisher": {"@type": "Organization", "name": "QuranlyHub", "url": "https://www.quranlyhub.org/"}},
    {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://www.quranlyhub.org/"},
        {"@type": "ListItem", "position": 2, "name": "Prayer Times", "item": "https://www.quranlyhub.org/prayer-times/"},
        {"@type": "ListItem", "position": 3, "name": "USA", "item": URL}]},
    {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]}

def dec(h): return hm(h)
dst_note = (f"In New York on 21 December Maghrib is at {dec(NY_D['maghrib'])}. On 21 June, with clocks one hour ahead, it is at {dec(NY_J['maghrib'])}.")

CITY_PAGES = [('houston', 'Houston'), ('chicago', 'Chicago'), ('philadelphia', 'Philadelphia'), ('new-york', 'New York City'), ('los-angeles', 'Los Angeles'), ('dallas', 'Dallas')]
CITY_PAGES = [(a, b) for a, b in CITY_PAGES if os.path.exists(os.path.join(SITE, 'prayer-times', 'usa', a, 'index.html'))]
city_section = ''
if CITY_PAGES:
    city_section = ('<section class="section" aria-labelledby="h-cities"><div class="container narrow"><h2 id="h-cities">Prayer times by city</h2>'
                    '<p>Each of these pages has its own timetable for the month, the Qibla direction and local notes for Ramadan 2027. Every other US city in the list is available in the calculator above.</p>'
                    '<ul class="pt-citylinks">' + ''.join(f'<li><a href="/prayer-times/usa/{a}/">{esc(b)}</a></li>' for a, b in CITY_PAGES) + '</ul></div></section>')

NEAR = ('<section class="section" aria-labelledby="h-near"><div class="container narrow"><h2 id="h-near">Prayer times near me in the USA</h2>'
        '<p>To see prayer times near you, press Use my location in the tool above. The page finds the nearest of the 91 cities, calculates the five prayers for your exact coordinates and keeps them on your device. If you would rather not share a location, type your city or tap one of the popular cities. Looking for Friday prayer near you? Jumu&#8217;ah is prayed in the Dhuhr window, so the Dhuhr time here shows when it opens, and your masjid sets the khutbah time.</p>'
        + """<h3 class="pt-st-title">Today's times, prayer by prayer</h3><ul class="pt-citylinks"><li><a href="/prayer-times/fajr-time/">Fajr time</a></li><li><a href="/prayer-times/dhuhr-time/">Dhuhr time</a></li><li><a href="/prayer-times/asr-time/">Asr time</a></li><li><a href="/prayer-times/maghrib-time/">Maghrib time</a></li><li><a href="/prayer-times/isha-time/">Isha time</a></li><li><a href="/prayer-times/ramadan-2027/">Ramadan 2027 timetable</a></li></ul>""" + '</div></section>')

BODY = f'''
<main id="main" class="pt-page">
  <section class="pt-hero" aria-labelledby="pt-h1">
    <div class="container">
      <p class="eyebrow">Free prayer times calculator</p>
      <h1 id="pt-h1">Times for Islamic Prayers in the USA</h1>
      <p class="lead">Choose your city to see today's Fajr, Dhuhr, Asr, Maghrib and Isha. The times are worked out on your device from the sun's position, so they fit your exact location and follow daylight saving time.</p>

      <div class="pt-tool" id="pt-tool">
        <div class="pt-col pt-col-a">
        <div class="pt-card pt-find">
          <label class="pt-label" for="pt-input">Your city</label>
          <div class="pt-search">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.5" y2="16.5"/></svg>
            <input class="pt-input" id="pt-input" type="text" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="pt-list" autocomplete="off" autocapitalize="words" spellcheck="false" placeholder="Type a city, such as Dallas" value="">
            <button class="pt-clear" id="pt-clear" type="button" aria-label="Clear city"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg></button>
            <ul class="pt-list" id="pt-list" role="listbox" aria-label="Matching cities" hidden></ul>
          </div>
          <button class="pt-locate" id="pt-locate" type="button">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/><circle cx="12" cy="12" r="8"/></svg>
            Use my location
          </button>
          <p class="pt-msg" id="pt-msg" role="status"></p>
          <ul class="pt-chips" id="pt-chips" aria-label="Popular cities"></ul>
        </div>

        <div class="pt-card pt-date">
          <div class="pt-datebar">
            <button class="pt-step" id="pt-prev" type="button" aria-label="Previous day"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="15 18 9 12 15 6"/></svg></button>
            <div class="pt-day"><strong id="pt-day-main"></strong><span id="pt-day-hijri"></span></div>
            <button class="pt-step" id="pt-nextday" type="button" aria-label="Next day"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="9 18 15 12 9 6"/></svg></button>
          </div>
          <button class="pt-today" id="pt-today" type="button">Back to today</button>
        </div>

        <details class="pt-card pt-settings" id="pt-settings">
          <summary>Settings</summary>
          <div class="pt-set-body">
            <div class="pt-field"><label for="pt-method">Calculation method</label><select class="pt-select" id="pt-method"></select></div>
            <div class="pt-field"><label for="pt-asr">Asr calculation</label>
              <select class="pt-select" id="pt-asr"><option value="standard">Standard (Shafi'i, Maliki, Hanbali)</option><option value="hanafi">Hanafi</option></select></div>
            <div class="pt-field"><label for="pt-hl">Far-north rule (long summer twilight)</label>
              <select class="pt-select" id="pt-hl"><option value="angle">Angle-based (default)</option><option value="seventh">One-seventh of the night</option></select>
              <p class="pt-hint">Only changes Fajr and Isha where twilight lasts all night, such as UK summers. Many UK mosques use one-seventh of the night.</p></div>
            <fieldset class="pt-field"><legend>Clock</legend>
              <div class="pt-seg"><button type="button" id="pt-h12" aria-pressed="true">12-hour</button><button type="button" id="pt-h24" aria-pressed="false">24-hour</button></div></fieldset>
            <fieldset class="pt-field"><legend>Fine-tune in minutes</legend>
              <div class="pt-adj" id="pt-adj"></div>
              <p class="pt-hint">Use this to match your masjid's timetable. Positive numbers make a time later.</p></fieldset>
            <button class="pt-reset" id="pt-reset" type="button">Reset settings</button>
          </div>
        </details>
        </div>
        <div class="pt-col pt-col-b">
        <div class="pt-next" id="pt-next" data-target="">
          <p class="pt-next-place" id="pt-place"></p>
          <p class="pt-next-label" id="pt-next-label">Next prayer</p>
          <p class="pt-next-name" id="pt-next-name">Loading</p>
          <p class="pt-next-time" id="pt-next-time"></p>
          <p class="pt-count"><b id="pt-count" aria-hidden="true">--</b><span>to go</span></p>
        </div>

        <div class="pt-card pt-times">
          <ul class="pt-rows" id="pt-rows" aria-label="Prayer times"></ul>
          <p class="pt-foot" id="pt-foot"></p>
        </div>

        <div class="pt-card pt-qibla" id="pt-qibla">
          <h3 class="pt-q-title">Qibla direction</h3>
          <div class="pt-q-body">
            <div class="pt-compass" id="pt-compass" aria-hidden="true"><div class="pt-dial" id="pt-dial"><i class="n">N</i><i class="e">E</i><i class="s">S</i><i class="w">W</i><span class="pt-needle" id="pt-needle"></span></div></div>
            <div>
              <p class="pt-q-deg" id="pt-q-deg">--</p>
              <p class="pt-q-sub" id="pt-q-sub"></p>
              <button class="pt-locate pt-q-live" id="pt-q-live" type="button" hidden>Use phone compass</button>
              <p class="pt-q-note" id="pt-q-note">Measured clockwise from true north. The gold marker shows the direction of the Kaaba.</p>
            </div>
          </div>
        </div>
        </div>
        <div class="pt-sr" id="pt-live" aria-live="polite"></div>
      </div>

      <div class="pt-noscript" id="pt-noscript"><p><strong>The prayer times tool needs JavaScript.</strong> Turn it on to see times for your city. The guide below explains each prayer and the calculation methods without it.</p></div>

      <details class="pt-card pt-month" id="pt-month">
        <summary>Monthly timetable, with print</summary>
        <div class="pt-month-body">
          <div class="pt-month-actions"><h3 id="pt-month-title">Monthly timetable</h3><button class="pt-print" id="pt-print-btn" type="button">Print this month</button></div>
          <div class="pt-scroll" id="pt-month-table"></div>
        </div>
      </details>
    </div>
  </section>

  {city_section}
  {NEAR}
  <section class="section" aria-labelledby="h-what">
    <div class="container narrow">
      <h2 id="h-what">What are the times for Islamic prayers?</h2>
      <p>Muslims pray five times a day, and each prayer starts at a point in the sun's daily path: Fajr at dawn, Dhuhr just after the sun passes its highest point, Asr in the afternoon, Maghrib at sunset and Isha when the evening twilight ends. These points move every day and differ from city to city, so the times above are calculated for the place you choose.</p>
      <ul class="pt-defs">{defs_html}</ul>
    </div>
  </section>

  <section class="section section-tint" aria-labelledby="h-method">
    <div class="container narrow">
      <h2 id="h-method">Which calculation method to use in the USA</h2>
      <p>A method fixes how far below the horizon the sun must be for Fajr and Isha. A bigger angle puts Fajr earlier and Isha later. This page starts with ISNA, which uses 15° for both and was designed for North American latitudes, where an 18° angle pushes Fajr very early in summer.</p>
      <div class="table-wrap"><table>
        <thead><tr><th scope="col">Method</th><th scope="col">Fajr</th><th scope="col">Isha</th><th scope="col">Commonly used in</th></tr></thead>
        <tbody>{method_rows}</tbody>
      </table></div>
      <p>The best method is the one your local masjid follows. Ask the office, or compare its timetable with this page, then switch the method until Fajr and Isha agree. In Dallas on 21 December, ISNA gives Fajr at {FAJR_ISNA} and the Muslim World League gives {FAJR_MWL}, a gap of {gap_fajr} minutes.</p>
      <p>Asr has its own setting. The Standard time uses a shadow equal to the object's height, and the Hanafi time uses twice its height. In Dallas on 21 December that is {ASR_STD} for Standard and {ASR_HAN} for Hanafi.</p>
    </div>
  </section>

  <section class="section" aria-labelledby="h-why">
    <div class="container narrow">
      <h2 id="h-why">Why prayer times change across the USA</h2>
      <p>Three things move the times. The first is the time zone: the 50 states use six of them, Eastern, Central, Mountain, Pacific, Alaska and Hawaii-Aleutian, so the same prayer falls at a different clock time in New York and Los Angeles. The second is the date, because days are short in December and long in June. The third is latitude, and it matters most in the far north.</p>
      <div class="table-wrap"><table>
        <caption class="pt-sr">Fajr and Maghrib on the shortest and longest day in ten US cities</caption>
        <thead><tr><th scope="col">City</th><th scope="col">Fajr, 21 Dec 2026</th><th scope="col">Maghrib, 21 Dec 2026</th><th scope="col">Fajr, 21 Jun 2027</th><th scope="col">Maghrib, 21 Jun 2027</th></tr></thead>
        <tbody>{table_rows()}</tbody>
      </table></div>
      <p class="table-note">ISNA method. December times are on standard time and June times on daylight time, except in Phoenix, which stays on standard time. * Fajr set by the angle-based rule described below.</p>
      <p>Seattle shows the latitude effect. Its Maghrib moves from {dec(SEA_D['maghrib'])} in December to {dec(SEA_J['maghrib'])} in June, and its Fajr from {dec(SEA_D['fajr'])} to {dec(SEA_J['fajr'])}. Houston, much further south, changes far less.</p>
    </div>
  </section>

  <section class="section section-tint" aria-labelledby="h-dst">
    <div class="container narrow">
      <h2 id="h-dst">Prayer times and daylight saving time</h2>
      <p>The sun does not follow the clock, so a prayer keeps its place in the sun's path while the clock number jumps. Most of the USA moves clocks forward on the second Sunday of March and back on the first Sunday of November. In 2027 those dates are 14 March and 7 November. {dst_note}</p>
      <p>Hawaii and most of Arizona do not change their clocks. The calculator reads each city's own clock rules for every date, so you can step to any day, including the day after a change, and the times stay correct.</p>
    </div>
  </section>

  <section class="section" aria-labelledby="h-masjid">
    <div class="container narrow">
      <h2 id="h-masjid">Why your masjid's times may be different</h2>
      <p>Your masjid is the authority for your community, and its timetable can differ from a calculator for ordinary reasons. It may use another method. It may add a few minutes of caution to Fajr, Dhuhr or Maghrib. It may publish the iqamah, which comes after the adhan, instead of the start of the prayer.</p>
      <p>Open Settings and use the minute boxes to match a masjid's adhan times, and the page keeps your choices on that device. Ramadan and Eid dates are not announced here, since they depend on the moon-sighting or calendar approach your masjid follows.</p>
    </div>
  </section>

  <section class="section section-tint" aria-labelledby="h-north">
    <div class="container narrow">
      <h2 id="h-north">Alaska and other far-north places</h2>
      <p>In Anchorage in June the sun never gets 15° below the horizon, so Fajr and Isha cannot be found by angle. When the angle is never reached, or would put Fajr or Isha more than a share of the night away from sunrise or sunset, the calculator uses the angle-based rule: Fajr and Isha each take a share of the night equal to the method's angle divided by 60, which is one quarter of the night for ISNA, and that share is also the limit. Among the ten cities in the table, {NAMES_CLAMP} reach this rule on the longest day. Masjids in far-north cities often set their own local decision, so check yours.</p>
    </div>
  </section>

  <section class="section" aria-labelledby="h-cta">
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
      <p class="table-note">How this page works: the calculator finds the sun's position for your latitude and longitude and the date, then solves for each prayer's sun angle. We compared it with an independent astronomy library for 91 US cities on five dates between December 2026 and September 2027. Sunrise, sunset and solar noon agreed within one minute, and Asr matched the shadow rule. Fajr and Isha matched too, apart from the high-latitude rule above. Method angles follow the published tables at <a href="https://aladhan.com/calculation-methods">aladhan.com/calculation-methods</a>. Times are rounded to the minute. Last updated {UPDATED}.</p>
    </div>
  </section>
</main>
<script src="/prayer-times/assets/prayer-times.js?v=3"></script>
<script src="/prayer-times/assets/us-cities.js"></script>
<script src="/prayer-times/assets/prayer-tool.js?v=3"></script>
'''

page = f'''<!DOCTYPE html>
<html lang="en-US">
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
<link rel="stylesheet" href="/prayer-times/assets/prayer-tool.css?v=3">
<script type="application/ld+json">
{json.dumps(ld, indent=2, ensure_ascii=False)}
</script>
</head>
<body>
{header}
<nav class="breadcrumbs" aria-label="Breadcrumb">
  <div class="container">
    <a href="/">Home</a><span aria-hidden="true">/</span><a href="/prayer-times/">Prayer Times</a><span aria-hidden="true">/</span><span aria-current="page">USA</span>
  </div>
</nav>
{BODY}
{footer}'''

# the shell footer ends with the shared script block; our tool scripts sit before it so they run first
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(page)
print('built', len(page), 'bytes; clamp(Jun):', clamp_jun, 'gap_fajr', gap_fajr, 'gap_asr', gap_asr)
