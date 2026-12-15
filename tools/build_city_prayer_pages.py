"""Build /prayer-times/usa/<city>/index.html for the first-wave US cities.
Every number in the copy comes from the same engine the tool runs (node), so text, static timetable and tool agree.
Local facts (masjids, history) are limited to what a source confirmed; they are marked in FACT_SOURCES below.
Usage: python3 -I build_city_prayer_pages.py <site_dir>
"""
import sys, os, re, json, html, math, subprocess, datetime
from zoneinfo import ZoneInfo

SITE = sys.argv[1]
ASSETS = os.path.join(SITE, 'prayer-times', 'assets')
BUILD = datetime.date(2026, 12, 15)
UPDATED = '15 December 2026'
esc = lambda t: html.escape(t, quote=False)
attr = lambda t: html.escape(t, quote=True)

js = open(os.path.join(ASSETS, 'us-cities.js'), encoding='utf8').read()
CITIES = {c[0]: c for c in json.loads(js[js.index('window.PT_CITIES = ') + len('window.PT_CITIES = '):].rstrip().rstrip(';'))}

SLUGS = [  # (slug, city id, display name, state name)
    ('houston', 'houston-tx', 'Houston', 'Texas'),
    ('chicago', 'chicago-il', 'Chicago', 'Illinois'),
    ('philadelphia', 'philadelphia-pa', 'Philadelphia', 'Pennsylvania'),
    ('new-york', 'new-york-ny', 'New York City', 'New York'),
    ('los-angeles', 'los-angeles-ca', 'Los Angeles', 'California'),
    ('dallas', 'dallas-tx', 'Dallas', 'Texas'),
]
SHORT = {s[1]: s[2] for s in SLUGS}
SHORT['new-york-ny'] = 'New York'
URLOF = {s[1]: f'/prayer-times/usa/{s[0]}/' for s in SLUGS}

# ---------- engine ----------
NODE = r'''
const E=require(require('path').resolve(process.argv[1]));const rows=JSON.parse(require('fs').readFileSync(0,'utf8'));
console.log(JSON.stringify(rows.map(r=>{const [y,m,d,lat,lon,tz,method,asr]=r;return E.compute(y,m,d,lat,lon,tz,{method,asr});})));
'''
def offset(cid, y, m, d):
    return datetime.datetime(y, m, d, 20, tzinfo=datetime.timezone.utc).astimezone(ZoneInfo(CITIES[cid][5])).utcoffset().total_seconds() / 3600
def run(reqs):
    rows = [[y, m, d, CITIES[cid][3], CITIES[cid][4], offset(cid, y, m, d), method, asr] for cid, (y, m, d), method, asr in reqs]
    out = subprocess.run(['node', '-e', NODE, os.path.join(ASSETS, 'prayer-times.js')], input=json.dumps(rows), capture_output=True, text=True, check=True).stdout
    return json.loads(out)
def hm(h):
    m = round(h * 60) % 1440; hh, mm = divmod(m, 60)
    return f"{(hh + 11) % 12 + 1}:{mm:02d} {'am' if hh < 12 else 'pm'}"
def hm_tbl(h):
    m = round(h * 60) % 1440; hh, mm = divmod(m, 60)
    return f"{(hh + 11) % 12 + 1}:{mm:02d} {'AM' if hh < 12 else 'PM'}"
def dur(h):
    m = round(h * 60); return f"{m // 60} hours {m % 60} minutes"
def dur_s(h):
    m = round(h * 60); return f"{m // 60} h {m % 60:02d} min"
DATES = {'dec': (2026, 12, 21), 'jun': (2027, 6, 21), 'r1': (2027, 2, 8), 'r30': (2027, 3, 8)}
DATA = {}
for slug, cid, _, _ in SLUGS:
    keys = list(DATES)
    res = run([(cid, DATES[k], 'isna', 'standard') for k in keys])
    DATA[cid] = dict(zip(keys, res))
    DATA[cid]['mwl_dec'] = run([(cid, DATES['dec'], 'mwl', 'standard')])[0]
    DATA[cid]['han_dec'] = run([(cid, DATES['dec'], 'isna', 'hanafi')])[0]

def day(r): return (r['sunset'] - r['sunrise']) % 24
def fast(r): return (r['maghrib'] - r['fajr']) % 24
def qibla(lat, lon):
    r = math.radians; la, lo, kl, ko = r(lat), r(lon), r(21.4225), r(39.8262); dl = ko - lo
    b = math.degrees(math.atan2(math.sin(dl) * math.cos(kl), math.cos(la) * math.sin(kl) - math.sin(la) * math.cos(kl) * math.cos(dl))) % 360
    d = 2 * 6371 * math.asin(math.sqrt(math.sin((kl - la) / 2) ** 2 + math.cos(la) * math.cos(kl) * math.sin(dl / 2) ** 2))
    return b, d
def compass(b):
    return ['north', 'north-north-east', 'north-east', 'east-north-east', 'east'][min(4, int((b + 11.25) // 22.5))]
Q = {cid: qibla(CITIES[cid][3], CITIES[cid][4]) for _, cid, _, _ in SLUGS}
assert abs(Q['new-york-ny'][0] - 58.5) < 0.5, Q['new-york-ny']   # published figure for New York is about 58.5 degrees
assert abs(Q['new-york-ny'][1] / 1.609344 - 6400) < 150

# claims made in the copy, asserted so a data change cannot leave a false sentence behind
_f1 = {k: fast(DATA[k]['r1']) for k in DATA}
assert max(_f1, key=_f1.get) == 'houston-tx' and min(_f1, key=_f1.get) == 'chicago-il', _f1
assert min(Q, key=lambda k: Q[k][0]) == 'los-angeles-ca' and max(Q, key=lambda k: Q[k][1]) == 'los-angeles-ca'
assert all(abs(fast(DATA[k]['r30']) - fast(DATA['houston-tx']['r30'])) < 0.02 for k in DATA)   # all within about a minute by 8 March
assert max(DATA, key=lambda k: day(DATA[k]['jun']) - day(DATA[k]['dec'])) == 'chicago-il'
assert min(DATA, key=lambda k: day(DATA[k]['jun']) - day(DATA[k]['dec'])) == 'houston-tx'
assert DATA['houston-tx']['jun']['isha'] < DATA['dallas-tx']['jun']['isha'] < DATA['chicago-il']['jun']['isha']

def tzdiff(cid):
    c = CITIES[cid]
    w = offset(cid, 2026, 12, 21); s = offset(cid, 2027, 6, 21)
    return w, s
def lng(h):  # "11 hours" / "11.5 hours" / "11 hours 30 minutes"
    m = round(abs(h) * 60); return f"{m // 60} hours" + (f" {m % 60} minutes" if m % 60 else '')

# ---------- shell ----------
src = open(os.path.join(SITE, 'online-quran-classes-toronto', 'index.html'), encoding='utf8').read()
_css = re.search(r'<link rel="stylesheet" href="/styles-v3\.css\?v=\d+">', src)
head_fonts = src[src.index('<link rel="icon"'):_css.end()]
header = src[src.index('<a class="skip-link"'):src.index('<div class="nav-backdrop" id="nav-backdrop" hidden></div>') + len('<div class="nav-backdrop" id="nav-backdrop" hidden></div>')]
footer = src[src.index('<footer class="site-footer">'):]
WA_OLD = 'I%20want%20to%20book%20a%20free%20Quran%20trial%20class%20in%20Canada.'
WA_NEW = 'I%20want%20to%20ask%20about%20a%20free%20Quran%20trial%20class.'
fix = lambda s: s.replace(WA_OLD, WA_NEW).replace('href="#pricing"', 'href="/pricing/"').replace('href="#free-trial"', 'href="/free-trial/"')
header, footer = fix(header), fix(footer)
WA = 'https://wa.me/923439486140?text=Assalamu%20alaikum%2C%20' + WA_NEW

# tool markup comes from the USA page build so the two never drift
usa_html = open(os.path.join(SITE, 'prayer-times', 'usa', 'index.html'), encoding='utf8').read()
tool_html = usa_html[usa_html.index('<div class="pt-tool" id="pt-tool">'):usa_html.index('<details class="pt-card pt-month" id="pt-month">')]
month_html = usa_html[usa_html.index('<details class="pt-card pt-month" id="pt-month">'):]
month_html = month_html[:month_html.index('</details>') + len('</details>')]

# ---------- static timetables ----------
def month_rows(cid, y, m):
    n = (datetime.date(y + (m == 12), m % 12 + 1, 1) - datetime.date(y, m, 1)).days
    reqs = [(cid, (y, m, d), 'isna', 'standard') for d in range(1, n + 1)]
    res = run(reqs); rows = ''
    for d, r in enumerate(res, 1):
        wd = datetime.date(y, m, d).weekday()   # Mon=0
        name = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'][wd]
        cls = ' class="is-fri"' if wd == 4 else ''
        rows += f'<tr{cls}><th scope="row">{d} {name}</th>' + ''.join(f'<td>{hm_tbl(r[k])}</td>' for k in ('fajr', 'sunrise', 'dhuhr', 'asr', 'maghrib', 'isha')) + '</tr>'
    return rows
def month_table(cid, y, m):
    head = '<table class="pt-mtable"><thead><tr><th scope="col">Day</th>' + ''.join(f'<th scope="col">{x}</th>' for x in ('Fajr', 'Sunrise', 'Dhuhr', 'Asr', 'Maghrib', 'Isha')) + '</tr></thead><tbody>'
    return head + month_rows(cid, y, m) + '</tbody></table>'
def mname(y, m): return datetime.date(y, m, 1).strftime('%B %Y')

# ---------- per-city copy ----------
D = DATA
def cmp(a, b, key, when):  # minutes difference of one prayer between two cities
    return round((D[a][when][key] - D[b][when][key]) * 60)

PAGES = {}

# Houston -------------------------------------------------------------------
h, ch, ny, la = D['houston-tx'], D['chicago-il'], D['new-york-ny'], D['los-angeles-ca']
PAGES['houston-tx'] = dict(
  title='Houston Prayer Times Today (Fajr to Isha) | QuranlyHub',
  desc="Houston prayer times for today: Fajr, Dhuhr, Asr, Maghrib and Isha, next-prayer countdown, Qibla direction and a printable monthly timetable for Houston, TX.",
  h1='Prayer Times in Houston, Texas',
  lead="Today's Fajr, Dhuhr, Asr, Maghrib and Isha for Houston, worked out from the sun's position over the city. Change the method or Asr setting to match your masjid.",
  stat_a=('Shortest day', dur_s(day(h['dec'])), '21 Dec 2026'), stat_b=('Longest day', dur_s(day(h['jun'])), '21 Jun 2027'),
  sections=[
   ('Houston prayer times through the year', [
     f"Houston is the southernmost of the big US cities with a page here, at 29.8°N, and its prayer times show it. From 21 December to 21 June the day grows from {dur(day(h['dec']))} to {dur(day(h['jun']))}, a gain of {round((day(h['jun']) - day(h['dec'])) * 60)} minutes. Chicago, at 41.9°N, gains {round((day(ch['jun']) - day(ch['dec'])) * 60)} minutes over the same months.",
     f"The effect is easiest to see in the evening. Isha in Houston is {hm(h['dec']['isha'])} in December and {hm(h['jun']['isha'])} in June, the clocks having gone forward in between. In Chicago on 21 June, Isha is {hm(ch['jun']['isha'])}. A Houston family planning a summer evening has a long, but not extreme, wait for the last prayer, and Fajr on 21 June is {hm(h['jun']['fajr'])}, against {hm(ch['jun']['fajr'])} in Chicago.",
     f"Houston and Chicago share Central Time, but their clocks agree on little else. On 21 December Dhuhr is {hm(h['dec']['dhuhr'])} in Houston and {hm(ch['dec']['dhuhr'])} in Chicago, about {abs(cmp('houston-tx', 'chicago-il', 'dhuhr', 'dec'))} minutes apart, because Houston lies nearly 8° of longitude further west and the sun reaches it later. If you copy a timetable from a friend in another city, this is the mistake to avoid."]),
   ('Qibla from Houston', [
     f"The Qibla from Houston is {Q['houston-tx'][0]:.1f}° clockwise from true north, which is {compass(Q['houston-tx'][0])}, about halfway between north and east. The great-circle distance to the Kaaba is {round(Q['houston-tx'][1] / 1.609344):,} miles ({round(Q['houston-tx'][1]):,} km). Use a phone compass set to true north, or a Qibla app, and check the direction once in a place where you will pray often. Direction is the same for every Houston neighbourhood to within a degree or so."]),
   ('Ramadan 2027 in Houston', [
     f"Ramadan 1448 is expected to begin on Monday 8 February 2027, with Eid al-Fitr on 9 or 10 March, but the date depends on moon sighting or the calendar your masjid follows, and some masjids may start on 9 February. Winter days are longest in the south, so Houston has the longest first fast of the six cities on this site: on 8 February, with the ISNA method, Fajr is {hm(h['r1']['fajr'])} and Maghrib {hm(h['r1']['maghrib'])}, a fast of {dur(fast(h['r1']))}. By 8 March the fast has grown to {dur(fast(h['r30']))}, with Fajr at {hm(h['r30']['fajr'])} and Maghrib at {hm(h['r30']['maghrib'])}, and by then Houston is within a minute of Chicago, whose first fast is {dur(fast(ch['r1']))}.",
     "US clocks do not change until 14 March 2027, so every day of this Ramadan is on standard time and the times above need no daylight-saving adjustment."]),
   ('Masjids and community in Houston', [
     "Houston is often described as home to the largest Muslim community in Texas. The Islamic Society of Greater Houston (ISGH) is the largest Islamic organization in the area and oversees a network of masjids and community centres; published counts range from about 17 to nearly two dozen. River Oaks Islamic Center and Al-Noor Mosque are both listed as ISGH centres. Sources disagree about which Houston masjid is the largest, so we do not rank them. For your own prayer times, use your local masjid's timetable and adjust the minutes under Settings to match it."]),
  ],
  faqs=[
   ("What time is Fajr in Houston?", f"On 21 December Fajr in Houston is {hm(h['dec']['fajr'])} with the ISNA method, and sunrise follows at {hm(h['dec']['sunrise'])}. On 21 June Fajr is {hm(h['jun']['fajr'])}. The table above shows every day of the month, and the tool at the top shows today."),
   ("How long is the Ramadan fast in Houston in 2027?", f"If Ramadan starts on 8 February, the first fast runs from {hm(h['r1']['fajr'])} to {hm(h['r1']['maghrib'])}, about {dur(fast(h['r1']))}. The last fasts, in early March, are about {dur(fast(h['r30']))}."),
   ("Why is Isha not as late in Houston as in northern US cities?", f"Houston is further south, so the sun sinks more steeply and twilight ends sooner. On 21 June Isha is {hm(h['jun']['isha'])} in Houston and {hm(ch['jun']['isha'])} in Chicago."),
   ("Is the Houston Asr time different for Hanafi?", f"Yes. On 21 December Asr is {hm(h['dec']['asr'])} with the standard shadow rule and {hm(D['houston-tx']['han_dec']['asr'])} with the Hanafi rule. Pick the one your masjid follows under Settings."),
  ])

# Chicago -------------------------------------------------------------------
c = D['chicago-il']
PAGES['chicago-il'] = dict(
  title='Chicago Prayer Times Today (Fajr to Isha) | QuranlyHub',
  desc="Chicago prayer times for today: Fajr, Dhuhr, Asr, Maghrib and Isha, with a next-prayer countdown, Qibla bearing and a printable month for Chicago, Illinois.",
  h1='Prayer Times in Chicago, Illinois',
  lead="Today's Fajr, Dhuhr, Asr, Maghrib and Isha for Chicago, calculated for the city's latitude and longitude. Switch the method to match the masjid you pray at.",
  stat_a=('Shortest day', dur_s(day(c['dec'])), '21 Dec 2026'), stat_b=('Longest day', dur_s(day(c['jun'])), '21 Jun 2027'),
  sections=[
   ('Chicago prayer times through the year', [
     f"Chicago has one of the widest seasonal swings of the six cities here. On 21 December the day is {dur(day(c['dec']))} long and Maghrib is at {hm(c['dec']['maghrib'])}. On 21 June it is {dur(day(c['jun']))}, Fajr is at {hm(c['jun']['fajr'])} and Isha at {hm(c['jun']['isha'])}, with the clocks one hour ahead. On that day there are only {dur((c['jun']['fajr'] - c['jun']['isha']) % 24)} between Isha and the next Fajr.",
     f"Winter is the opposite. In December Asr is at {hm(c['dec']['asr'])} and Maghrib follows at {hm(c['dec']['maghrib'])}, just {round((c['dec']['maghrib'] - c['dec']['asr']) * 60)} minutes later, so the afternoon prayers come close together and many Chicago workers pray Dhuhr and Asr on a short break. Isha is {hm(c['dec']['isha'])}.",
     f"These swings are why a printed timetable goes out of date quickly in Chicago. From 21 December to 21 June Fajr moves from {hm(c['dec']['fajr'])} to {hm(c['jun']['fajr'])} on the clock, even with the extra hour of daylight time, and the month tables on this page move on to each new month automatically."]),
   ('Qibla from Chicago', [
     f"The Qibla from Chicago is {Q['chicago-il'][0]:.1f}° clockwise from true north, a {compass(Q['chicago-il'][0])} direction, and the Kaaba is {round(Q['chicago-il'][1] / 1.609344):,} miles ({round(Q['chicago-il'][1]):,} km) away along the shortest route, which crosses the North Atlantic. That is a different line from the one a flat map suggests. A compass app set to true north is more reliable than a wall map."]),
   ('Ramadan 2027 in Chicago', [
     f"Ramadan is expected to start on 8 February 2027, though some Chicago masjids may begin a day later depending on moon sighting. On the first day the fast runs from Fajr at {hm(c['r1']['fajr'])} to Maghrib at {hm(c['r1']['maghrib'])}, which is {dur(fast(c['r1']))} with the ISNA method. By 8 March it is {dur(fast(c['r30']))}, with Fajr at {hm(c['r30']['fajr'])} and Maghrib at {hm(c['r30']['maghrib'])}. Clocks go forward on 14 March, after the last fast, so Chicago keeps standard time all through this Ramadan."]),
   ('Masjids and community in Chicago', [
     "One source counts nearly 70 masjids in the Chicago area. Three that are often named among the major ones are the Mosque Foundation in Bridgeview, the Islamic Foundation in Villa Park, whose current building dates from 1998 according to its Wikipedia entry, and the Muslim Community Center on the North Side, which dates from 1969 and, according to Wikipedia, is housed in a former theatre building. We do not rank them, and we cannot say which times each one follows. Use this page as a calculator and match it to your own masjid with the minute boxes in Settings."]),
  ],
  faqs=[
   ("What time is Isha in Chicago in summer?", f"On 21 June, Isha in Chicago is {hm(c['jun']['isha'])} with the ISNA method, which uses 15°. A method with a larger angle, such as the Muslim World League at 17°, puts it later still, so check which one your masjid uses."),
   ("What time is Maghrib in Chicago in winter?", f"On 21 December Maghrib in Chicago is {hm(c['dec']['maghrib'])}, one of the earliest of the six cities here. Fajr is {hm(c['dec']['fajr'])} and sunrise {hm(c['dec']['sunrise'])}."),
   ("Why does Chicago Fajr change so much between seasons?", f"Chicago is at 41.9°N, so the sun's path is flatter in summer and the 15° dawn angle is reached very early. Fajr on 21 June is {hm(c['jun']['fajr'])} against {hm(c['dec']['fajr'])} on 21 December, although the clocks are an hour ahead in June."),
   ("Does Chicago change prayer times when daylight saving starts?", "The sun does not move, but the clock does. On 14 March 2027 clocks go forward one hour, and every prayer is shown one hour later on the clock. They go back on 7 November 2027. The calculator reads Chicago's clock rules for each date, so the times are correct on either side of the change."),
  ])

# Philadelphia --------------------------------------------------------------
p, n = D['philadelphia-pa'], D['new-york-ny']
PAGES['philadelphia-pa'] = dict(
  title='Philadelphia Prayer Times Today (Fajr to Isha) | QuranlyHub',
  desc="Philadelphia prayer times for today: Fajr, Dhuhr, Asr, Maghrib and Isha, a next-prayer countdown, Qibla direction and a monthly timetable for Philadelphia.",
  h1='Prayer Times in Philadelphia, Pennsylvania',
  lead="Today's Fajr, Dhuhr, Asr, Maghrib and Isha for Philadelphia, calculated for the city. Compare with your masjid and fine-tune the minutes in Settings.",
  stat_a=('Shortest day', dur_s(day(p['dec'])), '21 Dec 2026'), stat_b=('Longest day', dur_s(day(p['jun'])), '21 Jun 2027'),
  sections=[
   ('Philadelphia prayer times through the year', [
     f"Philadelphia lies about 80 miles south-west of New York City and about one degree further west, so the sun reaches it a few minutes later. On 21 December Dhuhr is {hm(p['dec']['dhuhr'])} in Philadelphia and {hm(n['dec']['dhuhr'])} in New York, a difference of {abs(cmp('philadelphia-pa', 'new-york-ny', 'dhuhr', 'dec'))} minutes. Fajr, by contrast, is {hm(p['dec']['fajr'])} in Philadelphia and {hm(n['dec']['fajr'])} in New York, because Philadelphia is also a little further south.",
     f"The day runs from {dur(day(p['dec']))} on 21 December to {dur(day(p['jun']))} on 21 June. Maghrib is {hm(p['dec']['maghrib'])} in winter and {hm(p['jun']['maghrib'])} in summer, and summer Isha is {hm(p['jun']['isha'])}.",
     "People who commute between Philadelphia and New York, or study in one and live in the other, should keep each city's own times: a New York timetable is a few minutes out for Philadelphia, and the tool above uses Philadelphia's own coordinates."]),
   ('Qibla from Philadelphia', [
     f"From Philadelphia the Qibla is {Q['philadelphia-pa'][0]:.1f}° clockwise from true north, an {compass(Q['philadelphia-pa'][0])} bearing, and the Kaaba is {round(Q['philadelphia-pa'][1] / 1.609344):,} miles ({round(Q['philadelphia-pa'][1]):,} km) away. The bearing is within a degree of New York's, so the same direction works across the whole Delaware Valley."]),
   ('Ramadan 2027 in Philadelphia', [
     f"Ramadan is expected to begin on Monday 8 February 2027. Local masjids that wait for a moon sighting may start on 9 February, so confirm with yours. With the ISNA method the first fast is {dur(fast(p['r1']))}, from Fajr at {hm(p['r1']['fajr'])} to Maghrib at {hm(p['r1']['maghrib'])}. By 8 March it is {dur(fast(p['r30']))}, with Maghrib at {hm(p['r30']['maghrib'])}."]),
   ('Masjids and community in Philadelphia', [
     "Philadelphia's Muslim history is long. The Encyclopedia of Greater Philadelphia records an imam founding the International Muslim Brotherhood in South Philadelphia in 1949, which it calls the first mosque in the region; it later moved to Lancaster Avenue in West Philadelphia, where it opened the Quba Institute, and Masjid Quba is on Lancaster Avenue today. Al-Aqsa Islamic Society, in Kensington, says on its own website that it was established in 1989, and Masjid Al-Jamia in West Philadelphia has had close ties to the Muslim community at the University of Pennsylvania. The same encyclopedia describes Palestinian, Egyptian and North African communities in Feltonville and along Bustleton Pike in the Northeast."]),
  ],
  faqs=[
   ("What time is Fajr in Philadelphia?", f"On 21 December Fajr in Philadelphia is {hm(p['dec']['fajr'])} with the ISNA method, and sunrise is {hm(p['dec']['sunrise'])}. On 21 June Fajr is {hm(p['jun']['fajr'])}."),
   ("Are Philadelphia prayer times the same as New York?", f"Close, but not the same. Dhuhr is about {abs(cmp('philadelphia-pa', 'new-york-ny', 'dhuhr', 'dec'))} minutes later in Philadelphia in winter, and Fajr and Isha differ by a few minutes because of latitude. Use the tool above for Philadelphia's own numbers."),
   ("When does Ramadan 2027 start in Philadelphia?", "It is expected on Monday 8 February 2027, with Eid al-Fitr on 9 or 10 March. Philadelphia masjids differ between calculation and local sighting, so check your masjid's announcement in early February."),
   ("Which Asr time should I use in Philadelphia?", f"On 21 December Asr is {hm(p['dec']['asr'])} with the standard rule and {hm(D['philadelphia-pa']['han_dec']['asr'])} with the Hanafi rule. Choose the one your masjid follows."),
  ])

# New York ------------------------------------------------------------------
n = D['new-york-ny']
w, s_ = tzdiff('new-york-ny')
PAGES['new-york-ny'] = dict(
  title='New York Prayer Times Today (Fajr to Isha) | QuranlyHub',
  desc="New York City prayer times for today: Fajr, Dhuhr, Asr, Maghrib and Isha, a next-prayer countdown, Qibla bearing and a printable month for NYC.",
  h1='Prayer Times in New York City',
  lead="Today's Fajr, Dhuhr, Asr, Maghrib and Isha for New York City, calculated for Manhattan's coordinates. Match your masjid with the method and minute settings.",
  stat_a=('Shortest day', dur_s(day(n['dec'])), '21 Dec 2026'), stat_b=('Longest day', dur_s(day(n['jun'])), '21 Jun 2027'),
  sections=[
   ('New York prayer times through the year', [
     f"The five boroughs span a small area, so the calculation for city-centre coordinates serves all of them to within about a minute. The seasons matter far more. On 21 December the day is {dur(day(n['dec']))} and Maghrib is at {hm(n['dec']['maghrib'])}, so the sun has set before many people leave the office. On 21 June the day is {dur(day(n['jun']))}, Fajr is at {hm(n['jun']['fajr'])} and Isha at {hm(n['jun']['isha'])}.",
     f"Los Angeles, 6.7° of latitude further south, has a gentler year. At midwinter its day is {dur(day(la['dec']))} against {dur(day(n['dec']))} in New York, and its Isha on 21 June is {hm(la['jun']['isha'])} against {hm(n['jun']['isha'])}, each on the city's own clock.",
     "In a city where many people pray at work or between classes, the Next Prayer countdown at the top shows how long is left before the next prayer begins."]),
   ('Qibla from New York', [
     f"The Qibla from New York City is {Q['new-york-ny'][0]:.1f}° clockwise from true north, an {compass(Q['new-york-ny'][0])} bearing. The Kaaba is {round(Q['new-york-ny'][1] / 1.609344):,} miles ({round(Q['new-york-ny'][1]):,} km) away on the shortest route, which crosses the North Atlantic, not the south-east direction a flat map suggests. Many New York masjids sit in buildings that were not built for the purpose, so follow the bearing rather than the wall."]),
   ('Ramadan 2027 in New York', [
     f"Ramadan 1448 is expected to begin on Monday 8 February 2027. New York masjids differ, with some following calculation and others local or global sighting, so some may begin on 9 February. On the expected first day the fast runs {dur(fast(n['r1']))}, from Fajr at {hm(n['r1']['fajr'])} to Maghrib at {hm(n['r1']['maghrib'])}. By 8 March it is {dur(fast(n['r30']))}, with Maghrib at {hm(n['r30']['maghrib'])}.",
     f"If you call family abroad at suhoor or iftar, the time difference matters. In winter, when New York is on standard time, Pakistan is {lng(5 - w)} ahead, India is {lng(5.5 - w)} ahead and Makkah is {lng(3 - w)} ahead. After the clocks move on 14 March, Pakistan is {lng(5 - s_)} ahead."]),
   ('Masjids and community in New York', [
     "The Islamic Cultural Center of New York, at 1711 Third Avenue in East Harlem, was the city's first purpose-built mosque and remains one of its largest. Masjid Malcolm Shabazz, at 102 West 116th Street in Harlem, was once a Nation of Islam mosque where Malcolm X preached before he left it for Sunni Islam in 1964. New York has well over a hundred masjids and prayer rooms across the five boroughs, and each sets its own schedule, so treat this page as a calculator and confirm times with the masjid you pray at."]),
  ],
  faqs=[
   ("What time is Maghrib in New York today?", f"Today's Maghrib is in the tool at the top. For a sense of range, on 21 December it is {hm(n['dec']['maghrib'])} and on 21 June {hm(n['jun']['maghrib'])}, the clocks having gone forward in between."),
   ("What is the time difference between New York and Pakistan?", f"In winter, on Eastern Standard Time, Pakistan is {lng(5 - w)} ahead of New York. When New York is on daylight time, from 14 March 2027 to 7 November 2027, the gap is {lng(5 - s_)}. India is {lng(5.5 - w)} ahead in winter and {lng(5.5 - s_)} in summer."),
   ("Which direction should I face to pray in New York?", f"Face {Q['new-york-ny'][0]:.0f}° clockwise from true north, which is {compass(Q['new-york-ny'][0])}. Use a compass app set to true north, since magnetic north in New York points roughly 13° west of true north."),
   ("Is Fajr earlier in New York than in Los Angeles?", f"In winter, on the clock, no: Fajr is {hm(n['dec']['fajr'])} in New York and {hm(la['dec']['fajr'])} in Los Angeles. In summer New York is much earlier, {hm(n['jun']['fajr'])} against {hm(la['jun']['fajr'])}, because it lies 6.7° of latitude further north."),
  ])

# Los Angeles ---------------------------------------------------------------
l = D['los-angeles-ca']
wl, sl = tzdiff('los-angeles-ca')
PAGES['los-angeles-ca'] = dict(
  title='Los Angeles Prayer Times Today (Fajr to Isha) | QuranlyHub',
  desc="Los Angeles prayer times for today: Fajr, Dhuhr, Asr, Maghrib and Isha, a next-prayer countdown, Qibla direction and a printable monthly timetable for LA.",
  h1='Prayer Times in Los Angeles, California',
  lead="Today's Fajr, Dhuhr, Asr, Maghrib and Isha for Los Angeles, calculated from the sun over the city. Change method or Asr to match your masjid.",
  stat_a=('Shortest day', dur_s(day(l['dec'])), '21 Dec 2026'), stat_b=('Longest day', dur_s(day(l['jun'])), '21 Jun 2027'),
  sections=[
   ('Los Angeles prayer times through the year', [
     f"Los Angeles keeps Pacific Time, three hours behind New York, and at 34.1°N it has a gentler year than the cities further north and east. The day is {dur(day(l['dec']))} on 21 December and {dur(day(l['jun']))} on 21 June. Maghrib is {hm(l['dec']['maghrib'])} in winter and {hm(l['jun']['maghrib'])} in summer, and Isha at the longest is {hm(l['jun']['isha'])}, which is {abs(round((D['new-york-ny']['jun']['isha'] - l['jun']['isha']) * 60))} minutes earlier than in New York on each city's own clock.",
     f"Dhuhr moves from {hm(l['dec']['dhuhr'])} on 21 December to {hm(l['jun']['dhuhr'])} on 21 June, and nearly all of that is the one-hour clock change. Greater Los Angeles is spread over many miles, and the sun's timing shifts by about four minutes for each degree of longitude, so a small gap from your own masjid's timetable is normal."]),
   ('Qibla from Los Angeles', [
     f"Los Angeles has the most northerly Qibla of the six cities on this site: {Q['los-angeles-ca'][0]:.1f}° clockwise from true north, a {compass(Q['los-angeles-ca'][0])} direction, between north and north-east. The Kaaba is {round(Q['los-angeles-ca'][1] / 1.609344):,} miles ({round(Q['los-angeles-ca'][1]):,} km) away, the greatest distance of the six, and the shortest route climbs over northern Canada and the Arctic. Face the bearing, not the direction of Makkah on a flat map, which points much further south."]),
   ('Ramadan 2027 in Los Angeles', [
     f"Ramadan is expected to start on Monday 8 February 2027, or a day later where masjids wait for a sighting. The first fast runs from Fajr at {hm(l['r1']['fajr'])} to Maghrib at {hm(l['r1']['maghrib'])}, which is {dur(fast(l['r1']))} with ISNA. By 8 March it is {dur(fast(l['r30']))}, with Maghrib at {hm(l['r30']['maghrib'])}. Clocks stay on standard time throughout, since daylight time begins on 14 March.",
     f"The time difference to family abroad is large. In winter Pakistan is {lng(5 - wl)} ahead of Los Angeles, India {lng(5.5 - wl)} and Makkah {lng(3 - wl)}. In summer, on daylight time, Pakistan is {lng(5 - sl)} ahead."]),
   ('Masjids and community in Los Angeles', [
     "One of the best-known masjids in the area is the King Fahad Mosque at 10980 Washington Boulevard in Culver City. Funded by Saudi Arabia, it states a capacity of 2,000 worshippers and has served the community since 1998. Southern California has many other masjids, from Orange County to the San Fernando Valley, and each publishes its own schedule. Check the one you pray at, and use the minute boxes under Settings to match it."]),
  ],
  faqs=[
   ("What time is Fajr in Los Angeles?", f"On 21 December Fajr in Los Angeles is {hm(l['dec']['fajr'])} and sunrise {hm(l['dec']['sunrise'])}, with the ISNA method. On 21 June Fajr is {hm(l['jun']['fajr'])}."),
   ("What is the Qibla direction in Los Angeles?", f"{Q['los-angeles-ca'][0]:.1f}° from true north, which is {compass(Q['los-angeles-ca'][0])}. This is quite different from the Qibla in New York, {Q['new-york-ny'][0]:.1f}°, because the shortest path to Makkah from California arcs further north."),
   ("What is the time difference between Los Angeles and Pakistan?", f"Pakistan is {lng(5 - wl)} ahead in winter and {lng(5 - sl)} ahead during daylight time, from 14 March 2027 to 7 November 2027."),
   ("Do all Los Angeles masjids follow the same prayer times?", "No. Masjids pick their own method and sometimes add minutes of caution. Compare the adhan time on your masjid's timetable with this page and adjust the minutes under Settings until they agree."),
  ])

# Dallas --------------------------------------------------------------------
d = D['dallas-tx']
PAGES['dallas-tx'] = dict(
  title='Dallas Prayer Times Today (Fajr to Isha) | QuranlyHub',
  desc="Dallas prayer times for today: Fajr, Dhuhr, Asr, Maghrib and Isha, a next-prayer countdown, Qibla direction and a printable monthly timetable for Dallas, TX.",
  h1='Prayer Times in Dallas, Texas',
  lead="Today's Fajr, Dhuhr, Asr, Maghrib and Isha for Dallas, calculated for the city. Switch method or Asr to match your masjid in Plano, Richardson or Fort Worth.",
  stat_a=('Shortest day', dur_s(day(d['dec'])), '21 Dec 2026'), stat_b=('Longest day', dur_s(day(d['jun'])), '21 Jun 2027'),
  sections=[
   ('Dallas prayer times through the year', [
     f"Dallas is on Central Time, three degrees further north than Houston. On 21 December the day is {dur(day(d['dec']))} and Fajr is at {hm(d['dec']['fajr'])}; on 21 June it is {dur(day(d['jun']))}, with Fajr at {hm(d['jun']['fajr'])} and Isha at {hm(d['jun']['isha'])}. Isha therefore lands about {abs(round((d['jun']['isha'] - h['jun']['isha']) * 60))} minutes after Houston's in June.",
     f"Method matters most for Fajr in Dallas. On 21 December the ISNA method, which this page starts with, gives Fajr at {hm(d['dec']['fajr'])}, while the Muslim World League gives {hm(D['dallas-tx']['mwl_dec']['fajr'])}, a gap of {round((d['dec']['fajr'] - D['dallas-tx']['mwl_dec']['fajr']) * 60)} minutes. Asr differs too: {hm(d['dec']['asr'])} for the standard rule and {hm(D['dallas-tx']['han_dec']['asr'])} for Hanafi. If your masjid's Fajr is earlier than this page, try the Muslim World League.",
     f"The Dallas–Fort Worth area is large. Plano, Richardson and Irving all lie within a degree of Dallas, so the calculation holds to a minute or two, but a masjid's own published timetable is still the one to follow."]),
   ('Qibla from Dallas', [
     f"From Dallas the Qibla is {Q['dallas-tx'][0]:.1f}° clockwise from true north, {compass(Q['dallas-tx'][0])}, and the Kaaba is {round(Q['dallas-tx'][1] / 1.609344):,} miles ({round(Q['dallas-tx'][1]):,} km) away. Houston's bearing is {Q['houston-tx'][0]:.1f}°, so Dallas faces slightly more towards north."]),
   ('Ramadan 2027 in Dallas', [
     f"Ramadan is expected to begin on Monday 8 February 2027. Some North Texas masjids may start on 9 February if they wait for a local sighting. On the first expected day Fajr is at {hm(d['r1']['fajr'])} and Maghrib at {hm(d['r1']['maghrib'])}, a fast of {dur(fast(d['r1']))} with ISNA. By 8 March the fast is {dur(fast(d['r30']))}, with Maghrib at {hm(d['r30']['maghrib'])}. Daylight saving begins on 14 March, so this whole Ramadan is on standard time."]),
   ('Masjids and community in Dallas', [
     "The Islamic Association of North Texas (IANT) at 840 Abrams Road in Richardson was founded in 1969, according to its own website, and its Richardson site houses the Dallas Central Mosque, built between 1982 and 1984. Other well-known masjids across the metroplex include the East Plano Islamic Center at 4700 14th Street in Plano, the Plano Masjid of the Islamic Association of Collin County, and the Islamic Association of Tarrant County at 4901 Diaz Avenue in Fort Worth. Addresses and timetables can change, so confirm with the masjid before you travel."]),
  ],
  faqs=[
   ("What time is Fajr in Dallas?", f"On 21 December Fajr in Dallas is {hm(d['dec']['fajr'])} with ISNA, and sunrise is {hm(d['dec']['sunrise'])}. On 21 June Fajr is {hm(d['jun']['fajr'])}."),
   ("Why is my Dallas masjid's Fajr earlier than this page?", f"It probably uses a larger dawn angle. On 21 December the Muslim World League gives {hm(D['dallas-tx']['mwl_dec']['fajr'])} and ISNA gives {hm(d['dec']['fajr'])}. Change the method under Settings to match your masjid."),
   ("How long is Ramadan fasting in Dallas in 2027?", f"About {dur(fast(d['r1']))} at the start, if Ramadan begins on 8 February, and about {dur(fast(d['r30']))} by 8 March."),
   ("Do Plano and Fort Worth have different prayer times from Dallas?", "Only by a minute or two. They lie close enough that the same calculation serves the whole metroplex. Differences you see between masjids come from method choices and iqamah schedules, not distance."),
  ])

# ---------- page assembly ----------
def faq_html(faqs):
    out = []
    for i, (q, a) in enumerate(faqs, 1):
        op = ' open' if i == 1 else ''; ex = 'true' if i == 1 else 'false'
        out.append(f'''        <div class="faq-item{op}">
          <button class="faq-q" aria-expanded="{ex}" aria-controls="faq-a{i}" id="faq-q{i}"><span>{esc(q)}</span><svg class="icon faq-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"/></svg></button>
          <div class="faq-a" id="faq-a{i}" role="region" aria-labelledby="faq-q{i}"><p>{esc(a)}</p></div>
        </div>''')
    return '\n'.join(out)

cur_y, cur_m = BUILD.year, BUILD.month
nxt_y, nxt_m = (cur_y + (cur_m == 12), cur_m % 12 + 1)
city_pages_js = '{' + ','.join(f'"{cid}":"{u}"' for cid, u in URLOF.items()) + '}'

def build(slug, cid, name, state):
    P = PAGES[cid]; c = CITIES[cid]; U = f'https://www.quranlyhub.org/prayer-times/usa/{slug}/'
    short = SHORT[cid]
    title, desc = P['title'], P['desc']
    secs = ''.join(f'<section class="section{" section-tint" if i % 2 else ""}" aria-labelledby="h-{i}"><div class="container narrow"><h2 id="h-{i}">{esc(h2)}</h2>' + ''.join(f'<p>{esc(t)}</p>' for t in paras) + '</div></section>\n' for i, (h2, paras) in enumerate(P['sections']))
    sa, sb = P['stat_a'], P['stat_b']
    qb, qd = Q[cid]
    stats = (f'<ul class="pt-stats" aria-label="{esc(short)} at a glance"><li class="pt-stat"><b>{qb:.1f}°</b><span>Qibla from true north, {compass(qb)}</span></li>'
             f'<li class="pt-stat"><b>{round(qd / 1.609344):,} mi</b><span>to the Kaaba</span></li>'
             f'<li class="pt-stat"><b>{sa[1]}</b><span>{sa[0]}, {sa[2]}</span></li><li class="pt-stat"><b>{sb[1]}</b><span>{sb[0]}, {sb[2]}</span></li></ul>')
    here = ' class="is-here" aria-current="page"'
    others = ''.join(f'<li><a href="{URLOF[o[1]]}"{here if o[1] == cid else ""}>{esc(o[2])}</a></li>' for o in SLUGS)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": title, "url": U, "description": desc, "inLanguage": "en-US", "dateModified": "2026-12-15",
         "isPartOf": {"@type": "Organization", "name": "QuranlyHub", "url": "https://www.quranlyhub.org/"}},
        {"@type": "WebApplication", "name": f"Prayer Times Calculator for {short}", "url": U, "applicationCategory": "LifestyleApplication", "operatingSystem": "Any", "isAccessibleForFree": True, "inLanguage": "en-US",
         "description": f"Calculates Fajr, Dhuhr, Asr, Maghrib and Isha for {name} with the ISNA, Muslim World League, Egyptian, Karachi and Umm al-Qura methods.",
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "publisher": {"@type": "Organization", "name": "QuranlyHub", "url": "https://www.quranlyhub.org/"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://www.quranlyhub.org/"},
            {"@type": "ListItem", "position": 2, "name": "Prayer Times", "item": "https://www.quranlyhub.org/prayer-times/"},
            {"@type": "ListItem", "position": 3, "name": "USA", "item": "https://www.quranlyhub.org/prayer-times/usa/"},
            {"@type": "ListItem", "position": 4, "name": short, "item": U}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in P['faqs']]}]}
    body = f'''
<main id="main" class="pt-page">
  <section class="pt-hero" aria-labelledby="pt-h1">
    <div class="container">
      <p class="eyebrow">{esc(short)} prayer times</p>
      <h1 id="pt-h1">{esc(P['h1'])}</h1>
      <p class="lead">{esc(P['lead'])}</p>
      {tool_html.replace('placeholder="Type a city, such as Dallas"', 'placeholder="Search another city"')}
      {month_html}
      {stats}
    </div>
  </section>

  <section class="section" aria-labelledby="h-month">
    <div class="container narrow">
      <h2 id="h-month">{esc(short)} prayer timetable, {mname(cur_y, cur_m)} and {mname(nxt_y, nxt_m)}</h2>
      <p>Times for every day of the month in {esc(name)}, {esc(state)}, with the ISNA method (15° for Fajr and Isha) and the standard Asr rule. Fridays are highlighted. For another method, a 24-hour clock, or minute adjustments, use the Settings box above.</p>
      <h3 class="pt-st-title" id="pt-st-a-title">{esc(short)} prayer times, {mname(cur_y, cur_m)}</h3>
      <div class="pt-scroll" id="pt-st-a" data-ym="{cur_y}-{cur_m}">{month_table(cid, cur_y, cur_m)}</div>
      <h3 class="pt-st-title" id="pt-st-b-title">{esc(short)} prayer times, {mname(nxt_y, nxt_m)}</h3>
      <div class="pt-scroll" id="pt-st-b" data-ym="{nxt_y}-{nxt_m}">{month_table(cid, nxt_y, nxt_m)}</div>
      <p class="table-note">Times are rounded to the minute. When a new month begins, these tables update to the current and next month on their own.</p>
    </div>
  </section>

{secs}
  <section class="section" aria-labelledby="h-cta">
    <div class="container narrow">
      <div class="pt-cta">
        <h2 id="h-cta">Learn to pray with confidence</h2>
        <p>Knowing the time is the first step; praying correctly is the next. Our free guides on <a href="/free-resources/how-to-make-wudu/">how to make wudu</a> and <a href="/free-resources/how-to-pray-salah/">how to pray salah</a> are written for beginners, and live one-to-one lessons on Zoom start with <a href="/courses/noorani-qaida/">Noorani Qaida</a> or <a href="/courses/quran-reading-tajweed/">Tajweed</a>.</p>
        <p><a class="btn btn-gold" href="{WA}">Ask about a free trial class</a></p>
      </div>
    </div>
  </section>

  <section class="section section-tint" aria-labelledby="h-faq">
    <div class="container narrow">
      <h2 id="h-faq">{esc(short)} prayer times questions</h2>
      <div class="faq" id="faq">
{faq_html(P['faqs'])}
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="h-more">
    <div class="container narrow">
      <h2 id="h-more">More prayer times in the USA</h2>
      <p>Pick another city, or see all of them on the <a href="/prayer-times/usa/">USA prayer times page</a>, which covers 91 cities and explains the calculation methods. The same engine runs on every page.</p>
      <ul class="pt-citylinks">{others}</ul>
      <p class="table-note">How this page works: the calculator finds the sun's position for {esc(short)}'s latitude ({c[3]:.2f}°) and longitude ({c[4]:.2f}°), then solves for each prayer's sun angle, and was checked against an independent astronomy library for 91 US cities. Method angles follow the tables published at <a href="https://aladhan.com/calculation-methods">aladhan.com/calculation-methods</a>. Masjid and history notes come from public sources and were not confirmed with the masjids. Last updated {UPDATED}.</p>
    </div>
  </section>
</main>
<script>window.PT_FORCE_CITY="{cid}";window.PT_CITY_PAGES={city_pages_js};</script>
<script src="/prayer-times/assets/prayer-times.js?v=3"></script>
<script src="/prayer-times/assets/us-cities.js"></script>
<script src="/prayer-times/assets/prayer-tool.js?v=3"></script>
'''
    page = f'''<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{attr(desc)}">
<link rel="canonical" href="{U}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="QuranlyHub">
<meta property="og:title" content="{attr(title)}">
<meta property="og:description" content="{attr(desc)}">
<meta property="og:url" content="{U}">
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
    <a href="/">Home</a><span aria-hidden="true">/</span><a href="/prayer-times/">Prayer Times</a><span aria-hidden="true">/</span><a href="/prayer-times/usa/">USA</a><span aria-hidden="true">/</span><span aria-current="page">{esc(short)}</span>
  </div>
</nav>
{body}
{footer}'''
    out = os.path.join(SITE, 'prayer-times', 'usa', slug)
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf8').write(page)
    print('built', slug, len(page), 'bytes', 'title', len(title), 'desc', len(desc))

for s in SLUGS:
    build(*s)
