"""Build the per-prayer pages (/prayer-times/fajr-time/ ... isha-time/) and the Ramadan 2027 timetable page.
They target the high-volume keyword families "fajr time", "dhuhr/zuhr time", "asr time", "maghrib time today", "isha time",
"iftar time today", "sehri/suhoor time" in the UK and the USA. Tables show today's times for UK cities (Muslim World League)
and US cities (ISNA); /prayer-times/assets/prayer-today.js refreshes them for the visitor's date. Numbers come from the same engine.
Usage: python3 -I build_prayer_time_pages.py <site_dir>   (run after build_uk_pages.py and the US builders)
"""
import sys, os, re, json, html, subprocess, datetime
from zoneinfo import ZoneInfo

SITE = sys.argv[1]
ASSETS = os.path.join(SITE, 'prayer-times', 'assets')
BUILD = datetime.date(2026, 12, 15); UPDATED = '15 December 2026'
esc = lambda t: html.escape(t, quote=False); attr = lambda t: html.escape(t, quote=True)

def load(f):
    s = open(os.path.join(ASSETS, f), encoding='utf8').read()
    return {c[0]: c for c in json.loads(s[s.index('window.PT_CITIES = ') + 19:].rstrip().rstrip(';'))}
UKC, USC = load('uk-cities.js'), load('us-cities.js')
UK = ['london', 'birmingham', 'manchester', 'bradford', 'luton', 'glasgow', 'leicester', 'sheffield']
US = ['new-york-ny', 'chicago-il', 'houston-tx', 'dallas-tx', 'philadelphia-pa', 'los-angeles-ca']
UKPAGE = {k: f'/prayer-times/uk/{k}/' for k in UK}
USPAGE = {'new-york-ny': '/prayer-times/usa/new-york/', 'chicago-il': '/prayer-times/usa/chicago/', 'houston-tx': '/prayer-times/usa/houston/',
          'dallas-tx': '/prayer-times/usa/dallas/', 'philadelphia-pa': '/prayer-times/usa/philadelphia/', 'los-angeles-ca': '/prayer-times/usa/los-angeles/'}
ALL = {**{k: UKC[k] for k in UK}, **{k: USC[k] for k in US}}
METHOD = {**{k: 'mwl' for k in UK}, **{k: 'isna' for k in US}}
SHORT = {k: ALL[k][1] for k in ALL}; SHORT['new-york-ny'] = 'New York'

NODE = r'''
const E=require(require('path').resolve(process.argv[1]));const rows=JSON.parse(require('fs').readFileSync(0,'utf8'));
console.log(JSON.stringify(rows.map(r=>{const [y,m,d,lat,lon,tz,method,asr,hl]=r;return E.compute(y,m,d,lat,lon,tz,{method,asr,hl});})));
'''
def off(cid, y, m, d): return datetime.datetime(y, m, d, 12, tzinfo=ZoneInfo(ALL[cid][5])).utcoffset().total_seconds() / 3600
def HL(c, hl): return hl or ('seventh' if ALL[c][5] == 'Europe/London' else 'angle')
def run(reqs, hl=None):
    rows = [[y, m, d, ALL[c][3], ALL[c][4], off(c, y, m, d), meth, asr, HL(c, hl)] for c, (y, m, d), meth, asr in reqs]
    return json.loads(subprocess.run(['node', '-e', NODE, os.path.join(ASSETS, 'prayer-times.js')], input=json.dumps(rows), capture_output=True, text=True, check=True).stdout)
_cache = {}
def T(c, d, meth=None, asr='standard'):
    k = (c, d, meth or METHOD[c], asr)
    if k not in _cache: _cache[k] = run([(c, d, meth or METHOD[c], asr)])[0]
    return _cache[k]
def hm(h):
    m = round(h * 60) % 1440; hh, mm = divmod(m, 60); return f"{(hh + 11) % 12 + 1}:{mm:02d} {'am' if hh < 12 else 'pm'}"
def hmu(h):
    m = round(h * 60) % 1440; hh, mm = divmod(m, 60); return f"{(hh + 11) % 12 + 1}:{mm:02d} {'AM' if hh < 12 else 'PM'}"
def dur(h): m = round(h * 60); return f"{m // 60} hours {m % 60} minutes"
def durs(h): m = round(h * 60); return f"{m // 60} h {m % 60:02d} min"
def mins(h): return round(h * 60)
DEC, JUN, TODAY, R1, R30 = (2026, 12, 21), (2027, 6, 21), (2026, 12, 15), (2027, 2, 8), (2027, 3, 8)

def HLATTR(c): return ' data-hl="seventh"' if ALL[c][5] == 'Europe/London' else ''
def windows(cid, hl='angle'):
    days = [datetime.date(2027, 1, 1) + datetime.timedelta(i) for i in range(365)]
    res = run([(cid, (d.year, d.month, d.day), 'mwl', 'standard') for d in days], hl); fa, ia = [], []
    for d, r in zip(days, res):
        night = (r['sunrise'] - r['sunset']) % 24
        fq, iq = (1 / 7, 1 / 7) if hl == 'seventh' else (18 / 60, 17 / 60)
        if abs((r['sunrise'] - r['fajr']) % 24 - fq * night) < 0.02: fa.append(d)
        if abs((r['isha'] - r['sunset']) % 24 - iq * night) < 0.02: ia.append(d)
    assert fa and ia and all((b - a).days == 1 for a, b in zip(fa, fa[1:])) and all((b - a).days == 1 for a, b in zip(ia, ia[1:]))
    return fa, ia
WIN = {c: windows(c) for c in ('london', 'glasgow', 'birmingham')}
WIN7 = {c: windows(c, 'seventh') for c in ('london', 'glasgow', 'birmingham')}
dstr = lambda d: f"{d.day} {d.strftime('%B')}"
blk = lambda l: f"{dstr(l[0])} to {dstr(l[-1])}"

# ---- shell ----
src = open(os.path.join(SITE, 'online-quran-classes-toronto', 'index.html'), encoding='utf8').read()
_css = re.search(r'<link rel="stylesheet" href="/styles-v3\.css\?v=\d+">', src)
head_fonts = src[src.index('<link rel="icon"'):_css.end()]
header = src[src.index('<a class="skip-link"'):src.index('<div class="nav-backdrop" id="nav-backdrop" hidden></div>') + len('<div class="nav-backdrop" id="nav-backdrop" hidden></div>')]
footer = src[src.index('<footer class="site-footer">'):]
WA_OLD = 'I%20want%20to%20book%20a%20free%20Quran%20trial%20class%20in%20Canada.'; WA_NEW = 'I%20want%20to%20ask%20about%20a%20free%20Quran%20trial%20class.'
fix = lambda s: s.replace(WA_OLD, WA_NEW).replace('href="#pricing"', 'href="/pricing/"').replace('href="#free-trial"', 'href="/free-trial/"')
header, footer = fix(header), fix(footer)
WA = 'https://wa.me/923439486140?text=Assalamu%20alaikum%2C%20' + WA_NEW
ORG = {"@type": "Organization", "name": "QuranlyHub", "url": "https://www.quranlyhub.org/"}

def faq_html(faqs):
    out = []
    for i, (q, a) in enumerate(faqs, 1):
        op = ' open' if i == 1 else ''; ex = 'true' if i == 1 else 'false'
        out.append(f'''        <div class="faq-item{op}">
          <button class="faq-q" aria-expanded="{ex}" aria-controls="faq-a{i}" id="faq-q{i}"><span>{esc(q)}</span><svg class="icon faq-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"/></svg></button>
          <div class="faq-a" id="faq-a{i}" role="region" aria-labelledby="faq-q{i}"><p>{esc(a)}</p></div>
        </div>''')
    return '\n'.join(out)

COLS = {'fajr': [('fajr', 'Fajr starts'), ('sunrise', 'Fajr ends (sunrise)')],
        'dhuhr': [('dhuhr', 'Dhuhr starts'), ('asr', 'Dhuhr ends (Asr)')],
        'asr': [('asr', 'Asr (Standard)'), ('asrh', 'Asr (Hanafi)'), ('maghrib', 'Asr ends (Maghrib)')],
        'maghrib': [('maghrib', 'Maghrib'), ('isha', 'Isha'), ('gap', 'Maghrib to Isha')],
        'isha': [('isha', 'Isha'), ('maghrib', 'Maghrib'), ('gap', 'Maghrib to Isha')]}
def val(r, rh, k):
    if k == 'asrh': return hmu(rh['asr'])
    if k == 'gap': return durs((r['isha'] - r['maghrib']) % 24)
    return hmu(r[k])
def live_table(prayer, ids, label, link_map, methname):
    cols = COLS[prayer]
    head = '<tr><th scope="col">City</th>' + ''.join(f'<th scope="col">{l}</th>' for _, l in cols) + '</tr>'
    body = ''
    for c in ids:
        r, rh = T(c, TODAY), T(c, TODAY, asr='hanafi')
        body += (f'<tr data-lat="{ALL[c][3]}" data-lon="{ALL[c][4]}" data-tz="{ALL[c][5]}" data-method="{METHOD[c]}"{HLATTR(c)}><th scope="row"><a href="{link_map[c]}">{esc(SHORT[c])}</a></th>'
                 + ''.join(f'<td data-k="{k}">{val(r, rh, k)}</td>' for k, _ in cols) + '</tr>')
    return (f'<h3 class="pt-st-title">{label}</h3><div class="table-wrap"><table class="pt-today"><caption class="pt-sr">{label}</caption><thead>{head}</thead><tbody>{body}</tbody></table></div>'
            f'<p class="table-note">{methname}. Times are for the city centre and rounded to the minute.</p>')

def shell(title, desc, canon, ld, crumb, body):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{attr(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="QuranlyHub">
<meta property="og:title" content="{attr(title)}">
<meta property="og:description" content="{attr(desc)}">
<meta property="og:url" content="{canon}">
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
    <a href="/">Home</a><span aria-hidden="true">/</span><a href="/prayer-times/">Prayer Times</a><span aria-hidden="true">/</span><span aria-current="page">{esc(crumb)}</span>
  </div>
</nav>
{body}
<script src="/prayer-times/assets/prayer-times.js?v=3"></script>
<script src="/prayer-times/assets/prayer-today.js"></script>
{footer}'''

NAV = [('fajr-time', 'Fajr time'), ('dhuhr-time', 'Dhuhr time'), ('asr-time', 'Asr time'), ('maghrib-time', 'Maghrib time'), ('isha-time', 'Isha time'), ('ramadan-2027', 'Ramadan 2027 timetable')]
def navlinks(active):
    here = ' class="is-here" aria-current="page"'
    return '<ul class="pt-citylinks">' + ''.join(f'<li><a href="/prayer-times/{s}/"{here if s == active else ""}>{n}</a></li>' for s, n in NAV) + '</ul>'
FIND = ('<p>Want the full calculator for your own city? Use the <a href="/prayer-times/uk/">UK prayer times page</a> or the <a href="/prayer-times/usa/">USA prayer times page</a>. '
        'Both have a Use my location button, a Qibla compass and a printable month.</p>')

# ================= data used in copy =================
L, B, G, NY, H, CH = 'london', 'birmingham', 'glasgow', 'new-york-ny', 'houston-tx', 'chicago-il'
ms5 = ['isna', 'mwl', 'egypt', 'karachi', 'makkah']
BM = {m: T(B, TODAY, m) for m in ms5}; NYM = {m: T(NY, TODAY, m) for m in ms5}
# Maghrib is the same under every method (claim used in the Maghrib page)
assert len({round(BM[m]['maghrib'] * 60) for m in ms5}) == 1
assert len({round(NYM[m]['maghrib'] * 60) for m in ms5}) == 1

def _asrgap(c, d): return mins(T(c, d, asr='hanafi')['asr'] - T(c, d)['asr'])
for _c in (L, G, NY, H):
    assert _asrgap(_c, JUN) > _asrgap(_c, DEC) > 0, _c      # copy says the Hanafi gap is larger in summer than in winter
assert T(H, DEC)['maghrib'] > T(G, DEC)['maghrib']
assert T(G, DEC)['dhuhr'] > T(L, DEC)['dhuhr'] and T(H, DEC)['dhuhr'] > T(CH, DEC)['dhuhr']
assert T(L, JUN)['dhuhr'] > T(L, DEC)['dhuhr'] + 0.9
PAGES = {}
def P(slug, **kw): PAGES[slug] = kw

# ---------------- FAJR ----------------
f_gap_b = mins(BM['isna']['fajr'] - BM['egypt']['fajr'])
P('fajr-time', name='Fajr', title='Fajr Time Today: UK and USA Cities | QuranlyHub',
  h1='Fajr Time Today in the UK and USA',
  desc="Fajr time today for London, Birmingham, Manchester, New York, Chicago and more, updated daily, with the angle each method uses and the UK summer rule.",
  lead="Fajr prayer time today for eight UK and six US cities, refreshed for today's date. Below the tables: what sets Fajr, why it differs between websites, and what happens in the UK summer.",
  sections=[
   ('What is Fajr time?', [
     f"Fajr starts at true dawn, when light first spreads along the horizon, and it ends at sunrise. The start is found by the angle of the sun below the horizon: 18° in the Muslim World League method used for the UK cities above, 15° in ISNA, used for the US cities. A larger angle gives an earlier Fajr. On 15 December in Birmingham the five methods in our tool give Fajr from {hm(BM['egypt']['fajr'])} to {hm(BM['isna']['fajr'])}, a spread of {f_gap_b} minutes, which is why two websites can show different Fajr times for the same city and both be calculated correctly.",
     f"Fajr ends at sunrise. In London on 21 December that is {hm(T(L, DEC)['sunrise'])} and Fajr starts at {hm(T(L, DEC)['fajr'])}, so the Fajr window is {dur(T(L, DEC)['sunrise'] - T(L, DEC)['fajr'])} long. In New York on the same day, with ISNA, it is {hm(T(NY, DEC)['fajr'])} to {hm(T(NY, DEC)['sunrise'])}."]),
   ('How Fajr time changes through the year', [
     f"Fajr moves a long way between December and June, and further the further north you are. London goes from {hm(T(L, DEC)['fajr'])} on 21 December to {hm(T(L, JUN)['fajr'])} on 21 June, on a clock that has gone forward one hour. Glasgow goes from {hm(T(G, DEC)['fajr'])} to {hm(T(G, JUN)['fajr'])}. Houston, much further south, goes from {hm(T(H, DEC)['fajr'])} to {hm(T(H, JUN)['fajr'])}, and New York from {hm(T(NY, DEC)['fajr'])} to {hm(T(NY, JUN)['fajr'])}."]),
   ('Fajr time in the UK summer', [
     f"In the UK the sun does not sink 18° below the horizon in the middle of summer, so a Fajr found by angle does not exist. In London this lasts {len(WIN['london'][0])} days, from {blk(WIN['london'][0])}, and in Glasgow {len(WIN['glasgow'][0])} days, from {blk(WIN['glasgow'][0])}. On the UK pages our calculator then uses the one-seventh-of-the-night rule, which applies to Fajr in London from {blk(WIN7['london'][0])} and in Glasgow from {blk(WIN7['glasgow'][0])}: the night is divided by seven and Fajr is placed one part before sunrise. You can switch to the angle-based rule in the tool's Settings. Many UK mosques publish a fixed or agreed Fajr for the same weeks, so use your mosque's timetable if it has one."]),
   ('Fajr time in Ramadan 2027', [
     f"Suhoor ends when Fajr starts. On 8 February 2027, the expected first day of Ramadan, Fajr is at {hm(T(L, R1)['fajr'])} in London, {hm(T(B, R1)['fajr'])} in Birmingham, {hm(T(NY, R1)['fajr'])} in New York and {hm(T(H, R1)['fajr'])} in Houston. The full list is on the <a href=\"/prayer-times/ramadan-2027/\">Ramadan 2027 timetable</a>."]),
  ],
  faqs=[
   ("What time is Fajr today?", "The tables at the top show today's Fajr for UK and US cities, and the Use my location button on the UK and USA pages shows it for where you are. The times refresh every day."),
   ("What time does Fajr end?", f"Fajr ends at sunrise. In London on 21 December sunrise is {hm(T(L, DEC)['sunrise'])}; in New York it is {hm(T(NY, DEC)['sunrise'])}. The right-hand column of the first table shows today's value."),
   ("Why does my mosque's Fajr differ from this page?", "Mosques choose a method, and some add a few minutes of caution. The UK table uses the Muslim World League (18°), and the US table uses ISNA (15°). Open a city page and change the method to match your mosque."),
   ("Is Fajr namaz time the same as Fajr prayer time?", "Yes. Namaz is the Urdu and Persian word for salah, the prayer, so Fajr namaz time and Fajr prayer time mean the same thing."),
  ])

# ---------------- DHUHR ----------------
P('dhuhr-time', name='Dhuhr', title='Dhuhr (Zuhr) Time Today: UK and USA | QuranlyHub',
  h1='Dhuhr (Zuhr) Time Today in the UK and USA',
  desc="Dhuhr and Zuhr time today for UK and US cities, refreshed daily, with when it ends, how clock changes move it, and how Friday Jumu'ah fits in.",
  lead="Dhuhr prayer time today, also spelled Zuhr or Zohar, for eight UK and six US cities. It shows when Dhuhr starts and when it ends.",
  sections=[
   ('What is Dhuhr time?', [
     f"Dhuhr starts just after the sun passes its highest point and lasts until Asr begins. It is the only prayer set by the sun's position at midday, not by an angle, so every calculation method gives the same Dhuhr time. In London on 21 December Dhuhr starts at {hm(T(L, DEC)['dhuhr'])} and Asr starts at {hm(T(L, DEC)['asr'])}, a window of {dur(T(L, DEC)['asr'] - T(L, DEC)['dhuhr'])}. In June the window is {dur(T(L, JUN)['asr'] - T(L, JUN)['dhuhr'])}. With the later Hanafi Asr the winter window in London is {dur(T(L, DEC, asr='hanafi')['asr'] - T(L, DEC)['dhuhr'])}."]),
   ('Why Dhuhr time depends on where you are', [
     f"Dhuhr depends on longitude. The sun reaches Glasgow, about 4° west of London, later, so on 21 December Dhuhr is {hm(T(G, DEC)['dhuhr'])} in Glasgow and {hm(T(L, DEC)['dhuhr'])} in London. Houston lies nearly 8° west of Chicago, and Dhuhr there is {hm(T(H, DEC)['dhuhr'])} against {hm(T(CH, DEC)['dhuhr'])}, even though both are on Central Time.",
     f"The clock also matters. London's Dhuhr is {hm(T(L, DEC)['dhuhr'])} in December but {hm(T(L, JUN)['dhuhr'])} in June, because the clocks go forward on 28 March 2027. New York moves from {hm(T(NY, DEC)['dhuhr'])} to {hm(T(NY, JUN)['dhuhr'])}, as US clocks change on 14 March."]),
   ("Dhuhr and Friday (Jumu'ah) prayer", [
     "On Friday, Jumu'ah is prayed in place of Dhuhr, within the Dhuhr window and after the khutbah. Each mosque sets its own Jumu'ah time, and many hold more than one sitting, so a calculator cannot give the Jumu'ah time. The table shows when the Dhuhr window opens, and the time of the khutbah is on your mosque's own timetable. If you are searching for Friday prayer or Jummah near you, start from your city page for the Dhuhr start and call or check your nearest mosque."]),
  ],
  faqs=[
   ("What time is Dhuhr today?", "The tables at the top show today's Dhuhr for UK and US cities. They refresh every day, and the city pages show it for your exact city."),
   ("What time does Dhuhr end?", f"Dhuhr ends when Asr starts. In London on 21 December that is {hm(T(L, DEC)['asr'])} for Standard Asr and {hm(T(L, DEC, asr='hanafi')['asr'])} for Hanafi Asr."),
   ("Is Zuhr time the same as Dhuhr time?", "Yes. Zuhr, Zohar, Duhr and Dhuhr are different spellings of the same prayer, and the same calculation applies."),
   ("Does the calculation method change Dhuhr?", "No. Methods change the Fajr and Isha angles, and the Asr reading changes Asr. Dhuhr is set by the sun's highest point, though some mosques add a minute or two of caution."),
  ])

# ---------------- ASR ----------------
def asrgap(c, d): return mins(T(c, d, asr='hanafi')['asr'] - T(c, d)['asr'])
P('asr-time', name='Asr', title='Asr Time Today: Standard and Hanafi, UK and USA | QuranlyHub',
  h1='Asr Time Today in the UK and USA',
  desc="Asr time today for UK and US cities with both the Standard and Hanafi times, refreshed daily, plus when Asr ends and how the gap changes by season.",
  lead="Asr prayer time today for eight UK and six US cities, with the Standard and Hanafi readings side by side, and the time Asr ends.",
  sections=[
   ('Two Asr times, and why', [
     f"Asr starts when an object's shadow reaches a set length. In the Standard reading, used by the Shafi'i, Maliki and Hanbali schools, the shadow equals the object's height plus its noon shadow. In the Hanafi reading it is twice the height plus the noon shadow, so Asr starts later. Neither is a mistake. Your mosque follows one of them, and the tables show both.",
     f"The gap changes with the season and the latitude. In London it is {asrgap(L, DEC)} minutes on 21 December and {asrgap(L, JUN)} minutes on 21 June. In Glasgow it is {asrgap(G, DEC)} minutes in December and {asrgap(G, JUN)} in June. In New York it is {asrgap(NY, DEC)} and {asrgap(NY, JUN)} minutes, and in Houston {asrgap(H, DEC)} and {asrgap(H, JUN)}. The Hanafi reading starts later, and the gap is wider in summer than in winter, because a high summer sun makes shadows shorter, so they take longer to double."]),
   ('How long does Asr last?', [
     f"Asr ends at sunset, when Maghrib starts. In London on 21 December Standard Asr starts at {hm(T(L, DEC)['asr'])} and Maghrib is at {hm(T(L, DEC)['maghrib'])}, so there are {dur(T(L, DEC)['maghrib'] - T(L, DEC)['asr'])}. With Hanafi Asr at {hm(T(L, DEC, asr='hanafi')['asr'])}, there are {dur(T(L, DEC)['maghrib'] - T(L, DEC, asr='hanafi')['asr'])}. In Glasgow the Hanafi window is only {dur(T(G, DEC)['maghrib'] - T(G, DEC, asr='hanafi')['asr'])}.",
     "Because the winter Asr window is short in northern cities, praying Dhuhr and Asr soon after work or school avoids missing it. That is why many UK mosques publish a fixed Asr time through the winter."]),
   ('Which Asr should you follow?', [
     "Follow your mosque. Mosques in both the UK and the USA differ, and we do not know which reading yours uses, so we show both. The city pages for the UK show Standard and Hanafi Asr for every day of the month, and the USA pages have an Asr setting that switches between them."]),
  ],
  faqs=[
   ("What time is Asr today?", "The tables at the top show today's Asr for UK and US cities, in both readings. They refresh every day."),
   ("What is the difference between Hanafi and Standard Asr?", f"Hanafi Asr starts later because the shadow must be twice the object's height. In London on 21 December the gap is {asrgap(L, DEC)} minutes."),
   ("What time does Asr end?", f"Asr ends at sunset. In London on 21 December that is {hm(T(L, DEC)['maghrib'])}; in New York it is {hm(T(NY, DEC)['maghrib'])}."),
   ("Is Asar time the same as Asr time?", "Yes. Asar and Asr are spellings of the same prayer. The same calculation applies."),
  ])

# ---------------- MAGHRIB ----------------
P('maghrib-time', name='Maghrib', title='Maghrib Time Today: UK and USA Cities | QuranlyHub',
  h1='Maghrib Time Today in the UK and USA',
  desc="Maghrib time today for UK and US cities, refreshed daily, with the sunset link, how it moves through the year, and how it sets the iftar time.",
  lead="Maghrib prayer time today for eight UK and six US cities, refreshed for today's date, with the time Isha starts.",
  sections=[
   ('What is Maghrib time?', [
     f"Maghrib starts at sunset, when the sun's disc has gone below the horizon. Every calculation method gives the same Maghrib time. On 15 December our tool shows Birmingham's Maghrib at {hm(BM['mwl']['maghrib'])} under all five methods, and New York's at {hm(NYM['isna']['maghrib'])}. Some mosques add a minute or two so the sun has clearly set, and that is the usual reason a mosque's Maghrib is a little later than a calculator's.",
     f"Maghrib lasts until Isha begins. In Birmingham on 15 December that is {dur(BM['mwl']['isha'] - BM['mwl']['maghrib'])}; in New York with ISNA it is {dur(NYM['isna']['isha'] - NYM['isna']['maghrib'])}."]),
   ('How Maghrib time changes through the year', [
     f"Maghrib is the prayer people notice most, because the working day ends around it in winter. London goes from {hm(T(L, DEC)['maghrib'])} on 21 December to {hm(T(L, JUN)['maghrib'])} on 21 June. Glasgow goes from {hm(T(G, DEC)['maghrib'])} to {hm(T(G, JUN)['maghrib'])}. New York goes from {hm(T(NY, DEC)['maghrib'])} to {hm(T(NY, JUN)['maghrib'])}, and Houston from {hm(T(H, DEC)['maghrib'])} to {hm(T(H, JUN)['maghrib'])}.",
     f"The difference between north and south is clear in winter: Glasgow's Maghrib is {mins(T(H, DEC)['maghrib'] - T(G, DEC)['maghrib']) // 60} hours {mins(T(H, DEC)['maghrib'] - T(G, DEC)['maghrib']) % 60} minutes earlier on the clock than Houston's on 21 December."]),
   ('Maghrib time and iftar', [
     f"In Ramadan, iftar is at Maghrib. On 8 February 2027, the expected first day, Maghrib is {hm(T(L, R1)['maghrib'])} in London, {hm(T(B, R1)['maghrib'])} in Birmingham, {hm(T(NY, R1)['maghrib'])} in New York and {hm(T(H, R1)['maghrib'])} in Houston. See the <a href=\"/prayer-times/ramadan-2027/\">Ramadan 2027 timetable</a> for every day."]),
  ],
  faqs=[
   ("What time is Maghrib today?", "The tables at the top show today's Maghrib for UK and US cities, and they refresh every day."),
   ("Is Maghrib the same as sunset?", "Yes, the calculated start of Maghrib is sunset. Some mosques add one to three minutes of caution, so check your mosque's timetable."),
   ("What is the Maghrib namaz time?", "Maghrib namaz time is the same as Maghrib prayer time, the evening prayer after sunset. The tables at the top show today's time."),
   ("When does Maghrib end?", f"Maghrib ends when Isha starts. In Birmingham on 15 December Isha is at {hm(BM['mwl']['isha'])}, {dur(BM['mwl']['isha'] - BM['mwl']['maghrib'])} after Maghrib."),
  ])

# ---------------- ISHA ----------------
P('isha-time', name='Isha', title='Isha Time Today: UK and USA Cities | QuranlyHub',
  h1='Isha Time Today in the UK and USA',
  desc="Isha time today for UK and US cities, refreshed daily, with the angles each method uses, the summer rule in the UK and how late Isha is in June.",
  lead="Isha prayer time today for eight UK and six US cities, refreshed for today's date, with the gap after Maghrib.",
  sections=[
   ('What is Isha time?', [
     f"Isha starts when the evening twilight has gone, measured by the sun's angle below the horizon: 17° in the Muslim World League method used for the UK cities above, 15° in ISNA for the US cities, 18° in the Karachi method, and a fixed 90 minutes after Maghrib in Umm al-Qura. On 15 December in Birmingham the methods give Isha from {hm(BM['makkah']['isha'])} to {hm(BM['karachi']['isha'])}, a spread of {mins(BM['karachi']['isha'] - BM['makkah']['isha'])} minutes.",
     "Scholars differ on when Isha ends, with views including midnight or the half of the night. Ask your imam, because a calculator can only give when it starts."]),
   ('How late is Isha in summer?', [
     f"Isha is late in northern cities in June. London's is {hm(T(L, JUN)['isha'])} on 21 June, Glasgow's {hm(T(G, JUN)['isha'])}, Chicago's {hm(T(CH, JUN)['isha'])} and New York's {hm(T(NY, JUN)['isha'])}. In Houston it is {hm(T(H, JUN)['isha'])}. In December it is {hm(T(L, DEC)['isha'])} in London, {hm(T(G, DEC)['isha'])} in Glasgow and {hm(T(H, DEC)['isha'])} in Houston.",
     f"In the UK summer the 17° angle is not reached. The UK pages use the one-seventh-of-the-night rule for Isha: in London for {len(WIN7['london'][1])} days, from {blk(WIN7['london'][1])}, and in Glasgow for {len(WIN7['glasgow'][1])} days, from {blk(WIN7['glasgow'][1])}. Isha is placed one-seventh of the night after sunset, and you can switch to the angle-based rule in Settings. Many UK mosques use a fixed or agreed Isha in those weeks."]),
   ('Isha time and Ramadan', [
     f"Taraweeh is prayed after Isha. On 8 February 2027, the expected first day of Ramadan, Isha is {hm(T(L, R1)['isha'])} in London, {hm(T(B, R1)['isha'])} in Birmingham, {hm(T(NY, R1)['isha'])} in New York and {hm(T(H, R1)['isha'])} in Houston. See the <a href=\"/prayer-times/ramadan-2027/\">Ramadan 2027 timetable</a>."]),
  ],
  faqs=[
   ("What time is Isha today?", "The tables at the top show today's Isha for UK and US cities, and they refresh every day."),
   ("Why is Isha different on different websites?", f"Sites use different angles. On 15 December the five methods in our tool give Isha in Birmingham between {hm(BM['makkah']['isha'])} and {hm(BM['karachi']['isha'])}."),
   ("What is the Isha namaz time?", "Isha namaz time is the same as Isha prayer time, the night prayer. The tables at the top show today's time."),
   ("When does Isha end?", "Scholars differ, with views including midnight or the half of the night. Your imam or mosque can tell you which they follow."),
  ])

# ================= assemble prayer pages =================
def build_prayer(slug):
    p = PAGES[slug]; U = f'https://www.quranlyhub.org/prayer-times/{slug}/'; prayer = slug.split('-')[0]
    secs = ''.join(f'<section class="section{" section-tint" if i % 2 else ""}" aria-labelledby="h-{i}"><div class="container narrow"><h2 id="h-{i}">{esc(h2)}</h2>' + ''.join(f'<p>{t}</p>' if '<a ' in t else f'<p>{esc(t)}</p>' for t in paras) + '</div></section>\n' for i, (h2, paras) in enumerate(p['sections']))
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": p['title'], "url": U, "description": p['desc'], "inLanguage": "en", "dateModified": "2026-12-15", "isPartOf": ORG},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate([("Home", "https://www.quranlyhub.org/"), ("Prayer Times", "https://www.quranlyhub.org/prayer-times/"), (p['name'] + ' time', U)], 1)]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p['faqs']]}]}
    body = f'''
<main id="main" class="pt-page">
  <section class="pt-hero" aria-labelledby="pt-h1">
    <div class="container">
      <p class="eyebrow">{esc(p['name'])} prayer time</p>
      <h1 id="pt-h1">{esc(p['h1'])}</h1>
      <p class="lead">{esc(p['lead'])}</p>
      <p class="pt-hint"><strong data-today-label>{BUILD.strftime('%A')} {BUILD.day} {BUILD.strftime('%B %Y')}</strong></p>
      {live_table(prayer, UK, f"{p['name']} time today, UK cities", UKPAGE, 'Muslim World League (18° Fajr, 17° Isha). Both Asr readings where shown')}
      {live_table(prayer, US, f"{p['name']} time today, US cities", USPAGE, 'ISNA method (15° Fajr and Isha), standard Asr unless shown')}
      {FIND}
    </div>
  </section>
{secs}
  <section class="section section-tint" aria-labelledby="h-faq">
    <div class="container narrow">
      <h2 id="h-faq">{esc(p['name'])} time questions</h2>
      <div class="faq" id="faq">
{faq_html(p['faqs'])}
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="h-more">
    <div class="container narrow">
      <h2 id="h-more">Other prayer times</h2>
      {navlinks(slug)}
      <div class="pt-cta" style="margin-top:22px">
        <h2 id="h-cta">Learn to pray with confidence</h2>
        <p>Our free guides on <a href="/free-resources/how-to-make-wudu/">how to make wudu</a> and <a href="/free-resources/how-to-pray-salah/">how to pray salah</a> are written for beginners, and live one-to-one Quran lessons on Zoom start with <a href="/courses/noorani-qaida/">Noorani Qaida</a>.</p>
        <p><a class="btn btn-gold" href="{WA}">Ask about a free trial class</a></p>
      </div>
      <p class="table-note">Times come from the same calculation as the city pages, which agreed with published Birmingham and Manchester timetables to within a minute and with an independent astronomy library for sunrise and sunset. Last updated {UPDATED}.</p>
    </div>
  </section>
</main>
'''
    out = os.path.join(SITE, 'prayer-times', slug); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf8').write(shell(p['title'], p['desc'], U, ld, p['name'] + ' time', body))
    print('built', slug, len(p['title']), len(p['desc']))

# ================= Ramadan 2027 =================
RD = [datetime.date(2027, 2, 8) + datetime.timedelta(i) for i in range(30)]   # 8 Feb .. 9 Mar
def ram_table(cid):
    res = run([(cid, (d.year, d.month, d.day), METHOD[cid], 'standard') for d in RD]); rows = ''
    for i, (d, r) in enumerate(zip(RD, res), 1):
        rows += f'<tr><th scope="row">{i}</th><td>{d.strftime("%a")} {d.day} {d.strftime("%b")}</td><td>{hmu(r["fajr"])}</td><td>{hmu(r["maghrib"])}</td><td>{durs((r["maghrib"] - r["fajr"]) % 24)}</td></tr>'
    return rows
def build_ramadan():
    slug = 'ramadan-2027'; U = f'https://www.quranlyhub.org/prayer-times/{slug}/'
    title = 'Ramadan 2027 Timetable: Suhoor and Iftar Times | QuranlyHub'
    desc = "Ramadan 2027 timetable for UK and US cities: suhoor end (Fajr) and iftar (Maghrib) for each day, fasting hours and when Ramadan is expected to start."
    key = [(2027, 2, 8), (2027, 2, 15), (2027, 2, 22), (2027, 3, 1), (2027, 3, 8)]
    def keytable(ids, link, label, note):
        head = '<tr><th scope="col">City</th>' + ''.join(f'<th scope="col">{datetime.date(*k).day} {datetime.date(*k).strftime("%b")}</th>' for k in key) + '</tr>'
        body = ''
        for c in ids:
            cells = ''.join('<td>' + hmu(T(c, k)['fajr']) + ' / ' + hmu(T(c, k)['maghrib']) + '</td>' for k in key)
            body += f'<tr><th scope="row"><a href="{link[c]}">{esc(SHORT[c])}</a></th>{cells}</tr>'
        return f'<h3 class="pt-st-title">{label}</h3><div class="table-wrap"><table><caption class="pt-sr">{label}</caption><thead>{head}</thead><tbody>{body}</tbody></table></div><p class="table-note">{note} Each cell shows suhoor ends (Fajr) / iftar (Maghrib).</p>'
    full = ''
    for c in UK + US:
        full += (f'<details class="pt-card pt-month" id="rt-{c}"><summary>{esc(SHORT[c])}: all 30 days</summary><div class="pt-month-body"><div class="pt-scroll"><table class="pt-mtable"><thead><tr><th scope="col">Day</th><th scope="col">Date</th><th scope="col">Suhoor ends (Fajr)</th><th scope="col">Iftar (Maghrib)</th><th scope="col">Fast</th></tr></thead><tbody>{ram_table(c)}</tbody></table></div></div></details>')
    flon, ffas = T(L, R1), T(NY, R1)
    faqs = [
     ("When does Ramadan 2027 start?", "Ramadan 1448 is expected to begin on Monday 8 February 2027, with Eid al-Fitr on 9 or 10 March. The new moon is on 6 February, and mosques that follow a local sighting may start on 9 February. Check your mosque's announcement in early February."),
     ("What time is suhoor in Ramadan 2027?", f"Suhoor ends when Fajr starts. On 8 February Fajr is {hm(T(L, R1)['fajr'])} in London, {hm(T(B, R1)['fajr'])} in Birmingham, {hm(T(NY, R1)['fajr'])} in New York and {hm(T(H, R1)['fajr'])} in Houston."),
     ("What time is iftar in Ramadan 2027?", f"Iftar is at Maghrib. On 8 February it is {hm(T(L, R1)['maghrib'])} in London, {hm(T(B, R1)['maghrib'])} in Birmingham, {hm(T(NY, R1)['maghrib'])} in New York and {hm(T(H, R1)['maghrib'])} in Houston."),
     ("How long is the fast in Ramadan 2027?", f"At the start the fast is {dur((T(L, R1)['maghrib'] - T(L, R1)['fajr']) % 24)} in London and {dur((T(NY, R1)['maghrib'] - T(NY, R1)['fajr']) % 24)} in New York. By 8 March it is {dur((T(L, R30)['maghrib'] - T(L, R30)['fajr']) % 24)} in London and {dur((T(NY, R30)['maghrib'] - T(NY, R30)['fajr']) % 24)} in New York."),
     ("Do the clocks change during Ramadan 2027?", "No. UK clocks go forward on 28 March 2027 and US clocks on 14 March, both after Ramadan is expected to end, so every time on this page is on standard time (GMT in the UK)."),
    ]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": title, "url": U, "description": desc, "inLanguage": "en", "dateModified": "2026-12-15", "isPartOf": ORG},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate([("Home", "https://www.quranlyhub.org/"), ("Prayer Times", "https://www.quranlyhub.org/prayer-times/"), ("Ramadan 2027 timetable", U)], 1)]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}]}
    body = f'''
<main id="main" class="pt-page">
  <section class="pt-hero" aria-labelledby="pt-h1">
    <div class="container">
      <p class="eyebrow">Ramadan 2027</p>
      <h1 id="pt-h1">Ramadan 2027 Timetable: Suhoor and Iftar Times</h1>
      <p class="lead">Suhoor and iftar times for eight UK and six US cities, for every day from 8 February to 9 March 2027, the expected dates of Ramadan 1448. Dates run by the calendar day, so if your mosque starts a day later, use the next row.</p>
      {keytable(UK, UKPAGE, 'UK cities: suhoor ends / iftar', 'Muslim World League method (18° Fajr), GMT.')}
      {keytable(US, USPAGE, 'US cities: suhoor ends / iftar', 'ISNA method (15° Fajr), local standard time.')}
    </div>
  </section>

  <section class="section" aria-labelledby="h-start">
    <div class="container narrow">
      <h2 id="h-start">When does Ramadan 2027 start?</h2>
      <p>Ramadan 1448 is expected to begin on Monday 8 February 2027. The new moon is on 6 February, and most calendar sources give 8 February as the first fast and 9 or 10 March for Eid al-Fitr. Mosques that wait for a local moon sighting may start on 9 February. In the UK and the USA there is no single authority, so neighbouring mosques sometimes start on different days. We could not find an official announcement yet, and the date will be set nearer the time.</p>
      <p>No clocks change during Ramadan 2027: the UK goes forward on 28 March and the USA on 14 March. Every time on this page is therefore on standard time.</p>
    </div>
  </section>

  <section class="section section-tint" aria-labelledby="h-fast">
    <div class="container narrow">
      <h2 id="h-fast">How long are the fasts?</h2>
      <p>Early in Ramadan the days are short in the north. On 8 February the fast is {dur((flon['maghrib'] - flon['fajr']) % 24)} in London, {dur((T(G, R1)['maghrib'] - T(G, R1)['fajr']) % 24)} in Glasgow, {dur((ffas['maghrib'] - ffas['fajr']) % 24)} in New York and {dur((T(H, R1)['maghrib'] - T(H, R1)['fajr']) % 24)} in Houston. By 8 March the days have lengthened and the fast is {dur((T(L, R30)['maghrib'] - T(L, R30)['fajr']) % 24)} in London, {dur((T(G, R30)['maghrib'] - T(G, R30)['fajr']) % 24)} in Glasgow, {dur((T(NY, R30)['maghrib'] - T(NY, R30)['fajr']) % 24)} in New York and {dur((T(H, R30)['maghrib'] - T(H, R30)['fajr']) % 24)} in Houston, which is within a few minutes of each other.</p>
      <p>The UK fasts here use the 18° Fajr angle, which gives an earlier suhoor end than the 15° ISNA angle used for the US cities. If your mosque uses a different angle, open its city page and change the method.</p>
    </div>
  </section>

  <section class="section" aria-labelledby="h-full">
    <div class="container narrow">
      <h2 id="h-full">Full 30-day timetable by city</h2>
      <p>Open a city to see suhoor and iftar times for each day, with the day of Ramadan counted from a start on 8 February.</p>
      {full}
    </div>
  </section>

  <section class="section section-tint" aria-labelledby="h-faq">
    <div class="container narrow">
      <h2 id="h-faq">Ramadan 2027 questions</h2>
      <div class="faq" id="faq">
{faq_html(faqs)}
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="h-more">
    <div class="container narrow">
      <h2 id="h-more">Prayer times by prayer</h2>
      {navlinks(slug)}
      {FIND}
      <div class="pt-cta" style="margin-top:22px">
        <h2 id="h-cta">Prepare for Ramadan with Quran lessons</h2>
        <p>Many families plan Quran reading for Ramadan early. Our live one-to-one lessons on Zoom start with <a href="/courses/noorani-qaida/">Noorani Qaida</a> or <a href="/courses/quran-reading-tajweed/">Tajweed</a>.</p>
        <p><a class="btn btn-gold" href="{WA}">Ask about a free trial class</a></p>
      </div>
      <p class="table-note">Times are calculated and rounded to the minute, so a mosque's timetable may differ by a few minutes. Last updated {UPDATED}.</p>
    </div>
  </section>
</main>
'''
    out = os.path.join(SITE, 'prayer-times', slug); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf8').write(shell(title, desc, U, ld, 'Ramadan 2027 timetable', body).replace('<script src="/prayer-times/assets/prayer-today.js"></script>\n', ''))
    print('built ramadan', len(title), len(desc))

for s in ('fajr-time', 'dhuhr-time', 'asr-time', 'maghrib-time', 'isha-time'): build_prayer(s)
build_ramadan()
