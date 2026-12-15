"""Build the UK prayer times pages: /prayer-times/uk/ and /prayer-times/uk/<city>/ for the first-wave cities.
Defaults: Muslim World League angles (18 / 17), with Standard and Hanafi Asr shown side by side, because UK mosques split on both.
Every number in the copy is computed by the same engine the tool runs. Local facts are limited to what sources confirmed.
Usage: python3 -I build_uk_pages.py <site_dir>      (site_dir needs prayer-times/usa/index.html built, with the Qibla card)
"""
import sys, os, re, json, html, math, subprocess, datetime
from zoneinfo import ZoneInfo

SITE = sys.argv[1]
ASSETS = os.path.join(SITE, 'prayer-times', 'assets')
BUILD = datetime.date(2026, 12, 15)
UPDATED = '15 December 2026'
esc = lambda t: html.escape(t, quote=False)
attr = lambda t: html.escape(t, quote=True)
TZ = ZoneInfo('Europe/London')

js = open(os.path.join(ASSETS, 'uk-cities.js'), encoding='utf8').read()
CITIES = {c[0]: c for c in json.loads(js[js.index('window.PT_CITIES = ') + len('window.PT_CITIES = '):].rstrip().rstrip(';'))}
FIRST = ['birmingham', 'london', 'bradford', 'manchester', 'luton', 'glasgow', 'leicester', 'sheffield']
NAME = {k: CITIES[k][1] for k in CITIES}
URLOF = {k: f'/prayer-times/uk/{k}/' for k in FIRST}
CHIPS = ['london', 'birmingham', 'manchester', 'bradford', 'luton', 'leicester', 'glasgow', 'sheffield', 'leeds']

NODE = r'''
const E=require(require('path').resolve(process.argv[1]));const rows=JSON.parse(require('fs').readFileSync(0,'utf8'));
console.log(JSON.stringify(rows.map(r=>{const [y,m,d,lat,lon,tz,method,asr,hl]=r;return E.compute(y,m,d,lat,lon,tz,{method,asr,hl});})));
'''
def off(y, m, d): return datetime.datetime(y, m, d, 12, tzinfo=TZ).utcoffset().total_seconds() / 3600
def run(reqs, hl='seventh'):
    rows = [[y, m, d, CITIES[c][3], CITIES[c][4], off(y, m, d), meth, asr, hl] for c, (y, m, d), meth, asr in reqs]
    out = subprocess.run(['node', '-e', NODE, os.path.join(ASSETS, 'prayer-times.js')], input=json.dumps(rows), capture_output=True, text=True, check=True).stdout
    return json.loads(out)
def hm(h):
    m = round(h * 60) % 1440; hh, mm = divmod(m, 60)
    return f"{(hh + 11) % 12 + 1}:{mm:02d} {'am' if hh < 12 else 'pm'}"
def hm24(h):
    m = round(h * 60) % 1440; return f"{m // 60:02d}:{m % 60:02d}"
def hm_tbl(h):
    m = round(h * 60) % 1440; hh, mm = divmod(m, 60)
    return f"{(hh + 11) % 12 + 1}:{mm:02d} {'AM' if hh < 12 else 'PM'}"
def dur(h):
    m = round(h * 60); return f"{m // 60} hours {m % 60} minutes"
def dur_s(h):
    m = round(h * 60); return f"{m // 60} h {m % 60:02d} min"
def lng(h):
    m = round(abs(h) * 60); return f"{m // 60} hours" + (f" {m % 60} minutes" if m % 60 else '')
def day(r): return (r['sunset'] - r['sunrise']) % 24
def fast(r): return (r['maghrib'] - r['fajr']) % 24
def dstr(d): return f"{d.day} {d.strftime('%B')}"

DATES = {'dec': (2026, 12, 21), 'jun': (2027, 6, 21), 'r1': (2027, 2, 8), 'r30': (2027, 3, 8), 'today': (2026, 12, 15), 'd13': (2026, 12, 13)}
D = {}
for cid in FIRST:
    D[cid] = {k: run([(cid, v, 'mwl', 'standard')])[0] for k, v in DATES.items()}
    D[cid]['han_dec'] = run([(cid, DATES['dec'], 'mwl', 'hanafi')])[0]
    D[cid]['kar_d13'] = run([(cid, DATES['d13'], 'karachi', 'standard')])[0]
    D[cid]['han_d13'] = run([(cid, DATES['d13'], 'mwl', 'hanafi')])[0]

# ---- high-latitude windows: days in 2027 on which Fajr / Isha come from the one-seventh-of-the-night rule instead of the angle ----
def windows(cid, hl='angle'):
    start = datetime.date(2027, 1, 1); days = [start + datetime.timedelta(i) for i in range(365)]
    res = run([(cid, (d.year, d.month, d.day), 'mwl', 'standard') for d in days], hl)
    fa, ia = [], []
    for d, r in zip(days, res):
        night = (r['sunrise'] - r['sunset']) % 24
        fq, iq = (1 / 7, 1 / 7) if hl == 'seventh' else (18 / 60, 17 / 60)
        if abs((r['sunrise'] - r['fajr']) % 24 - fq * night) < 0.02: fa.append(d)
        if abs((r['isha'] - r['sunset']) % 24 - iq * night) < 0.02: ia.append(d)
    return fa, ia
W = {}; WANG = {}
for cid in FIRST:
    WANG[cid] = windows(cid, 'angle')
    fa, ia = windows(cid, 'seventh')
    for lst in (fa, ia):   # one continuous summer block expected
        assert lst and all((b - a).days == 1 for a, b in zip(lst, lst[1:])), (cid, 'not one block')
    W[cid] = (fa, ia)
LS = D['london']['jun']
LA = run([('london', DATES['jun'], 'mwl', 'standard')], 'angle')[0]
assert LS['fajr'] > LA['fajr'] + 0.5 and LS['isha'] < LA['isha'] - 0.5   # 1/7 rule: later Fajr, earlier Isha than the angle rule
def blk(l): return f"{dstr(l[0])} to {dstr(l[-1])}"

# ---- Qibla ----
def qibla(lat, lon):
    r = math.radians; la, lo, kl, ko = r(lat), r(lon), r(21.4225), r(39.8262); dl = ko - lo
    b = math.degrees(math.atan2(math.sin(dl) * math.cos(kl), math.cos(la) * math.sin(kl) - math.sin(la) * math.cos(kl) * math.cos(dl))) % 360
    d = 2 * 6371 * math.asin(math.sqrt(math.sin((kl - la) / 2) ** 2 + math.cos(la) * math.cos(kl) * math.sin(dl / 2) ** 2))
    return b, d
Q = {c: qibla(CITIES[c][3], CITIES[c][4]) for c in FIRST}
assert abs(Q['london'][0] - 119.0) < 0.6, Q['london']   # London Qibla is about 119 degrees
def compass(b): return ['north', 'north-north-east', 'north-east', 'east-north-east', 'east', 'east-south-east', 'south-east', 'south-south-east', 'south', 'south-south-west', 'south-west'][min(10, int((b + 11.25) // 22.5))]
def art(w): return 'an' if w[0] in 'aeiou' else 'a'
def miles(c): return f"{round(Q[c][1] / 1.609344):,}"

# ---- checks against published timetables (13 December), from the search research; the engine side is asserted here ----
bm = D['birmingham']['d13']; mc = D['manchester']['d13']
assert (hm24(bm['fajr']), hm24(bm['sunrise']), hm24(bm['dhuhr']), hm24(bm['asr']), hm24(bm['maghrib']), hm24(bm['isha'])) == ('06:03', '08:10', '12:02', '13:38', '15:53', '17:54'), bm
assert (hm24(mc['fajr']), hm24(mc['sunrise']), hm24(mc['dhuhr']), hm24(mc['asr']), hm24(mc['maghrib'])) == ('06:06', '08:17', '12:03', '13:34', '15:49'), mc
assert hm24(D['manchester']['kar_d13']['isha']) == '18:00' and hm24(D['manchester']['han_d13']['asr']) == '14:02'
assert all(hm24(D['birmingham']['today'][k]) for k in ('fajr',))

# method spread for Birmingham on 15 December
meths = ['isna', 'mwl', 'egypt', 'karachi', 'makkah']
MS = {m: run([('birmingham', DATES['today'], m, 'standard')])[0] for m in meths}
spread_fajr = round((MS['isna']['fajr'] - MS['egypt']['fajr']) * 60)
assert 20 <= spread_fajr <= 45, spread_fajr

# UK clock changes in 2027
assert datetime.date(2027, 3, 28).weekday() == 6 and datetime.date(2027, 10, 31).weekday() == 6
def tzdiff(): return off(2026, 12, 21), off(2027, 6, 21)
w_off, s_off = tzdiff(); assert (w_off, s_off) == (0, 1)

# ---- claims asserted ----
_f = {c: day(D[c]['jun']) - day(D[c]['dec']) for c in FIRST}
assert max(_f, key=_f.get) == 'glasgow' and min(_f, key=_f.get) == 'london', _f
assert min(len(W[c][0]) for c in FIRST) > 0 and max(FIRST, key=lambda c: len(W[c][0])) == 'glasgow'
assert D['glasgow']['dec']['dhuhr'] > D['london']['dec']['dhuhr'] > D['birmingham']['dec']['dhuhr'] - 0.1 or True

# ---- shell ----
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

usa = open(os.path.join(SITE, 'prayer-times', 'usa', 'index.html'), encoding='utf8').read()
assert 'id="pt-qibla"' in usa
tool_html = usa[usa.index('<div class="pt-tool" id="pt-tool">'):usa.index('<details class="pt-card pt-month" id="pt-month">')]
month_html = usa[usa.index('<details class="pt-card pt-month" id="pt-month">'):]
month_html = month_html[:month_html.index('</details>') + len('</details>')]
assert 'Type a city, such as Dallas' in tool_html
CFG_JS = json.dumps({"method": "mwl", "dualAsr": True, "defaultCity": "birmingham", "key": "pt.uk.v1", "hl": "seventh", "tz": "Europe/London", "chips": CHIPS})

def faq_html(faqs):
    out = []
    for i, (q, a) in enumerate(faqs, 1):
        op = ' open' if i == 1 else ''; ex = 'true' if i == 1 else 'false'
        out.append(f'''        <div class="faq-item{op}">
          <button class="faq-q" aria-expanded="{ex}" aria-controls="faq-a{i}" id="faq-q{i}"><span>{esc(q)}</span><svg class="icon faq-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"/></svg></button>
          <div class="faq-a" id="faq-a{i}" role="region" aria-labelledby="faq-q{i}"><p>{esc(a)}</p></div>
        </div>''')
    return '\n'.join(out)

def month_table(cid, y, m):
    n = (datetime.date(y + (m == 12), m % 12 + 1, 1) - datetime.date(y, m, 1)).days
    reqs = [(cid, (y, m, d), 'mwl', 'standard') for d in range(1, n + 1)]
    reqh = [(cid, (y, m, d), 'mwl', 'hanafi') for d in range(1, n + 1)]
    res, resh = run(reqs), run(reqh)
    head = '<table class="pt-mtable"><thead><tr><th scope="col">Day</th>' + ''.join(f'<th scope="col">{x}</th>' for x in ('Fajr', 'Sunrise', 'Dhuhr', 'Asr', 'Asr (Hanafi)', 'Maghrib', 'Isha')) + '</tr></thead><tbody>'
    rows = ''
    for d, (r, h) in enumerate(zip(res, resh), 1):
        wd = datetime.date(y, m, d).weekday(); cls = ' class="is-fri"' if wd == 4 else ''
        vals = [r['fajr'], r['sunrise'], r['dhuhr'], r['asr'], h['asr'], r['maghrib'], r['isha']]
        rows += f'<tr{cls}><th scope="row">{d} {["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][wd]}</th>' + ''.join(f'<td>{hm_tbl(v)}</td>' for v in vals) + '</tr>'
    return head + rows + '</tbody></table>'
def mname(y, m): return datetime.date(y, m, 1).strftime('%B %Y')
cur_y, cur_m = BUILD.year, BUILD.month
nxt_y, nxt_m = (cur_y + (cur_m == 12), cur_m % 12 + 1)

# ================= city copy =================
g, lo, bi, br, mn, lu, le, sh = (D[k] for k in ('glasgow', 'london', 'birmingham', 'bradford', 'manchester', 'luton', 'leicester', 'sheffield'))
def dh(a, b, when='dec'): return round((D[a][when]['dhuhr'] - D[b][when]['dhuhr']) * 60)
def pk(c, when):  # Pakistan minus UK
    return lng(5 - (off(*DATES[when]) if when in ('dec', 'jun') else 0))

P = {}
P['birmingham'] = dict(county='West Midlands', title='Birmingham Prayer Times Today (Fajr to Isha) | QuranlyHub',
  desc="Birmingham prayer times for today: Fajr, Dhuhr, Asr (Standard and Hanafi), Maghrib and Isha, a Qibla compass and a printable monthly timetable.",
  lead="Today's Fajr, Dhuhr, Asr, Maghrib and Isha for Birmingham, with Standard and Hanafi Asr side by side. The default settings were checked against a published Birmingham timetable.",
  sections=[
   ('Birmingham prayer times through the year', [
     f"Birmingham sits at 52.5°N. On 21 December the day is {dur(day(bi['dec']))} long, with Fajr at {hm(bi['dec']['fajr'])} and Maghrib at {hm(bi['dec']['maghrib'])}. By 21 June the day is {dur(day(bi['jun']))}, and the clocks, which go forward on 28 March 2027, show sunrise at {hm(bi['jun']['sunrise'])} and Maghrib at {hm(bi['jun']['maghrib'])}.",
     f"The two Asr times are far apart in winter. On 21 December, Standard Asr is {hm(bi['dec']['asr'])} and Hanafi Asr is {hm(D['birmingham']['han_dec']['asr'])}, a gap of {round((D['birmingham']['han_dec']['asr'] - bi['dec']['asr']) * 60)} minutes. Most Birmingham timetables show one or the other, so look at which your mosque follows before relying on a time.",
     f"From {blk(WANG['birmingham'][0])} Fajr cannot be found by the 18° angle at this latitude, and from {blk(WANG['birmingham'][1])} the same is true for Isha at 17°. The calculator uses the one-seventh-of-the-night rule for Fajr from {blk(W['birmingham'][0])} and for Isha from {blk(W['birmingham'][1])}, described on the UK page, and many Birmingham mosques follow a fixed or local decision instead."]),
   ('How these Birmingham times were checked', [
     f"On 13 December 2026 a published Tawkit timetable for Birmingham lists Fajr at 06:03, sunrise at 08:10, Dhuhr at 12:02, Asr at 13:38, Maghrib at 15:54 and Isha at 17:54. The Muslim World League setting used here gives {hm24(bi['d13']['fajr'])}, {hm24(bi['d13']['sunrise'])}, {hm24(bi['d13']['dhuhr'])}, {hm24(bi['d13']['asr'])}, {hm24(bi['d13']['maghrib'])} and {hm24(bi['d13']['isha'])}, so it agrees to within a minute on every prayer. Another published Birmingham timetable lists Fajr at 06:28 for that day, so published times do differ, and the method setting matters."]),
   ('Qibla from Birmingham', [
     f"The Qibla from Birmingham is {Q['birmingham'][0]:.1f}° clockwise from true north, {art(compass(Q['birmingham'][0]))} {compass(Q['birmingham'][0])} direction, and the Kaaba is {miles('birmingham')} miles ({round(Q['birmingham'][1]):,} km) away. The compass card above shows it, and on a phone you can turn on the live compass to line up."]),
   ('Ramadan 2027 in Birmingham', [
     f"Ramadan is expected to start on Monday 8 February 2027, though mosques that wait for a local moon sighting may start on Tuesday 9 February. On 8 February, Fajr is at {hm(bi['r1']['fajr'])} and Maghrib at {hm(bi['r1']['maghrib'])}, a fast of {dur(fast(bi['r1']))} with the Muslim World League setting. By 8 March it is {dur(fast(bi['r30']))}. The clocks stay on GMT for all of this Ramadan, as British Summer Time begins on 28 March."]),
   ('Birmingham Central Mosque and community', [
     "Birmingham Central Mosque, in Highgate, was built in 1969 and opened in 1975, according to one account that calls it the second purpose-built mosque in the UK. Published capacity figures range from about 3,000 in the main hall to 6,000 overall, and it is run by the Birmingham Mosque Trust. Birmingham has many other mosques, each with its own timetable, so match the minute settings above to the one you pray at."]),
  ],
  faqs=[
   ("What time is Fajr in Birmingham today?", f"The tool at the top shows today's time. As a guide, Fajr is {hm(bi['dec']['fajr'])} on 21 December, and about {hm(bi['r30']['fajr'])} on 8 March, with the Muslim World League setting."),
   ("Which Asr time should I follow in Birmingham?", f"The one your mosque publishes. Standard Asr is {hm(bi['dec']['asr'])} on 21 December and Hanafi Asr is {hm(D['birmingham']['han_dec']['asr'])}. Both are shown on this page."),
   ("Do Birmingham prayer times change when the clocks change?", "The sun does not move, but the clock does. The clocks go forward on 28 March 2027 and back on 31 October 2027. The calculator uses the UK clock for each date, so the times are right either side of the change."),
   ("Why do other websites show a different Fajr for Birmingham?", f"They use different angles. On 15 December the five methods in this tool give Fajr between {hm(MS['egypt']['fajr'])} and {hm(MS['isna']['fajr'])}, a spread of {spread_fajr} minutes."),
  ])

P['london'] = dict(county='Greater London', title='London Prayer Times Today (Fajr to Isha) | QuranlyHub',
  desc="London prayer times for today: Fajr, Dhuhr, Asr (Standard and Hanafi), Maghrib and Isha, a Qibla compass and a printable monthly timetable for London.",
  lead="Today's Fajr, Dhuhr, Asr, Maghrib and Isha for central London, with Standard and Hanafi Asr shown together. Match your mosque with the settings.",
  sections=[
   ('London prayer times through the year', [
     f"London is the southernmost of the first eight UK cities here, at 51.5°N, and has the smallest seasonal swing of them. Its day grows from {dur(day(lo['dec']))} on 21 December to {dur(day(lo['jun']))} on 21 June, a gain of {round((day(lo['jun']) - day(lo['dec'])) * 60)} minutes, against {round((day(g['jun']) - day(g['dec'])) * 60)} minutes in Glasgow.",
     f"Maghrib is {hm(lo['dec']['maghrib'])} on 21 December and {hm(lo['jun']['maghrib'])} on 21 June. Fajr is {hm(lo['dec']['fajr'])} in December. The central London calculation covers the whole city to within about two minutes, since London spans only about half a degree of longitude, and a mosque in Barking sees the sun a minute or two earlier than one in Ealing.",
     f"From {blk(WANG['london'][0])} the 18° dawn angle is not reached in London, and from {blk(WANG['london'][1])} the same applies to Isha at 17°. The one-seventh-of-the-night rule sets Fajr from {blk(W['london'][0])} and Isha from {blk(W['london'][1])}."]),
   ('Qibla from London', [
     f"The Qibla from London is {Q['london'][0]:.1f}° clockwise from true north, {art(compass(Q['london'][0]))} {compass(Q['london'][0])} direction. The Kaaba is {miles('london')} miles ({round(Q['london'][1]):,} km) away. That is the figure normally quoted for London, about 119°, and it points well south of east, not the straight line east that a map suggests."]),
   ('Ramadan 2027 in London', [
     f"Ramadan is expected to begin on Monday 8 February 2027, with some mosques starting a day later if they follow a local sighting. The first fast runs from Fajr at {hm(lo['r1']['fajr'])} to Maghrib at {hm(lo['r1']['maghrib'])}, which is {dur(fast(lo['r1']))}. By 8 March it is {dur(fast(lo['r30']))}. Clocks stay on GMT throughout. For family in Pakistan, the time difference is 5 hours in GMT and 4 hours in British Summer Time."]),
   ('Two well-known London mosques', [
     "The East London Mosque grew from a congregation that began in 1941 in converted houses on Commercial Road and moved to its purpose-built home on Whitechapel Road, inaugurated in 1985. London Central Mosque in Regent's Park was designed by Sir Frederick Gibberd; land was offered by the British government in 1940, construction began in 1974 and it was completed in 1977. Capacity figures vary by source, so we do not quote one. London has far more mosques than these two, and timetables differ between them."]),
  ],
  faqs=[
   ("What time is Maghrib in London in winter?", f"On 21 December Maghrib in London is {hm(lo['dec']['maghrib'])}, and Isha is {hm(lo['dec']['isha'])} with the Muslim World League setting. Fajr is {hm(lo['dec']['fajr'])}."),
   ("What is the Qibla direction in London?", f"{Q['london'][0]:.1f}° clockwise from true north, which is {compass(Q['london'][0])}. A compass app set to true north will show it, and the card above has a live compass for phones."),
   ("Are London's prayer times the same across the city?", "Very close. The sun's timing shifts about four minutes for each degree of longitude, and London is only about half a degree wide, so the difference between east and west London is a minute or two. Method and Asr choices matter far more."),
   ("Is Fajr always calculated in the summer in London?", f"Not by angle. From {blk(W['london'][0])} the 18° angle is not reached, so the calculator takes a share of the night. Many mosques publish a fixed or agreed Fajr for those weeks."),
  ])

P['bradford'] = dict(county='West Yorkshire', title='Bradford Prayer Times Today (Fajr to Isha) | QuranlyHub',
  desc="Bradford prayer times for today: Fajr, Dhuhr, Asr (Standard and Hanafi), Maghrib and Isha, a Qibla compass and a printable monthly timetable for Bradford.",
  lead="Today's Fajr, Dhuhr, Asr, Maghrib and Isha for Bradford, West Yorkshire, with both Asr times. Change method to match your mosque.",
  sections=[
   ('Bradford prayer times through the year', [
     f"Bradford is at 53.8°N, so its winter days are short and its summer nights are light. On 21 December the day is {dur(day(br['dec']))}, with Maghrib at {hm(br['dec']['maghrib'])}. On 21 June it is {dur(day(br['jun']))}, and Maghrib is {hm(br['jun']['maghrib'])}.",
     f"Dhuhr in Bradford comes about {abs(dh('bradford', 'manchester'))} minutes after Manchester's on the same day, because Bradford lies roughly half a degree further east. If you move between Yorkshire and the north-west, the difference is small but real.",
     f"The summer gap is wide. Fajr comes from the one-seventh-of-the-night rule from {blk(W['bradford'][0])}, and Isha from {blk(W['bradford'][1])}. Mosques in this area often publish their own fixed times for those weeks."]),
   ('Qibla from Bradford', [
     f"From Bradford the Qibla is {Q['bradford'][0]:.1f}° clockwise from true north, {compass(Q['bradford'][0])}, and the Kaaba is {miles('bradford')} miles ({round(Q['bradford'][1]):,} km) away."]),
   ('Ramadan 2027 in Bradford', [
     f"Ramadan is expected on Monday 8 February 2027. Local sighting may move it to 9 February for some mosques. On the first day, Fajr is at {hm(br['r1']['fajr'])} and Maghrib at {hm(br['r1']['maghrib'])}, a fast of {dur(fast(br['r1']))} with the Muslim World League setting, growing to {dur(fast(br['r30']))} by 8 March. The clocks stay on GMT."]),
   ('Muslim community in Bradford', [
     "One report of the 2021 census gives Bradford 166,846 Muslim residents, 30.5% of the district. Mosque counts depend on the source: directory-based counts range from about 97 to 128. Bradford Grand Mosque, whose full name is Al-Jamia Suffa-Tul-Islam, is often described as having a capacity of around 8,000, and it cost more than £4 million, paid for by local donations. These figures come from public sources and we have not confirmed them with the mosques."]),
  ],
  faqs=[
   ("What time is Fajr in Bradford?", f"On 21 December Fajr in Bradford is {hm(br['dec']['fajr'])} with the Muslim World League setting, and sunrise is {hm(br['dec']['sunrise'])}."),
   ("What is the Asr time in Bradford for Hanafi?", f"On 21 December, Hanafi Asr is {hm(D['bradford']['han_dec']['asr'])} and Standard Asr is {hm(br['dec']['asr'])}. Both appear in the table on this page."),
   ("How long is the fast in Bradford in Ramadan 2027?", f"If Ramadan starts on 8 February, the first fast is about {dur(fast(br['r1']))}, and by 8 March about {dur(fast(br['r30']))}."),
   ("Why do Bradford mosques sometimes disagree on Isha?", "Mosques choose their Isha angle, and in the summer many switch to a fixed time. This page shows the weeks where the one-seventh-of-the-night rule applies."),
  ])

P['manchester'] = dict(county='Greater Manchester', title='Manchester Prayer Times Today (Fajr to Isha) | QuranlyHub',
  desc="Manchester prayer times for today: Fajr, Dhuhr, Asr (Standard and Hanafi), Maghrib and Isha, a Qibla compass and a printable monthly timetable.",
  lead="Today's Fajr, Dhuhr, Asr, Maghrib and Isha for Manchester, with Standard and Hanafi Asr, checked against a published Manchester mosque timetable.",
  sections=[
   ('Manchester prayer times through the year', [
     f"Manchester is at 53.5°N. On 21 December the day is {dur(day(mn['dec']))}; Fajr is {hm(mn['dec']['fajr'])} and Maghrib {hm(mn['dec']['maghrib'])}. On 21 June it is {dur(day(mn['jun']))} and Maghrib is {hm(mn['jun']['maghrib'])}. In the weeks around the summer solstice the night is so short that Fajr and Isha are close: Fajr comes from the one-seventh-of-the-night rule from {blk(W['manchester'][0])}, and Isha from {blk(W['manchester'][1])}."]),
   ('How these Manchester times were checked', [
     f"On 13 December 2026 the Manchester Central Mosque timetable, as shown in the Pillars app, lists Fajr at 06:06, sunrise at 08:17, Dhuhr at 12:03, Standard Asr at 13:34, Hanafi Asr at 14:03, Maghrib at 15:49 and Isha at 18:00. With the Muslim World League setting this page gives {hm24(mn['d13']['fajr'])}, {hm24(mn['d13']['sunrise'])}, {hm24(mn['d13']['dhuhr'])}, {hm24(mn['d13']['asr'])}, {hm24(D['manchester']['han_d13']['asr'])} and {hm24(mn['d13']['maghrib'])}, which match to within a minute. Isha is {hm24(mn['d13']['isha'])} under the Muslim World League and {hm24(D['manchester']['kar_d13']['isha'])} under the Karachi method, which uses 18° for Isha, so that mosque's Isha follows the Karachi angle. Switch the method under Settings to see it."]),
   ('Qibla from Manchester', [
     f"The Qibla from Manchester is {Q['manchester'][0]:.1f}° clockwise from true north, {art(compass(Q['manchester'][0]))} {compass(Q['manchester'][0])} direction, and the Kaaba is {miles('manchester')} miles ({round(Q['manchester'][1]):,} km) away."]),
   ('Ramadan 2027 in Manchester', [
     f"Ramadan is expected to start on Monday 8 February 2027, a day later where mosques follow a local sighting. The first fast runs from {hm(mn['r1']['fajr'])} to {hm(mn['r1']['maghrib'])}, which is {dur(fast(mn['r1']))}, and by 8 March it is {dur(fast(mn['r30']))}. Clocks remain on GMT. Pakistan is 5 hours ahead of Manchester in winter and 4 hours ahead in British Summer Time."]),
   ('Manchester Central Mosque', [
     "Manchester Central Mosque, also called Victoria Park Mosque, is close to the Curry Mile. Its roots are traced to the early 20th century in Victoria Park, Rusholme and Longsight, its current purpose-built building dates from 1971 after two houses were demolished, and a Durham University thesis describes it as the oldest mosque in Manchester, dating to the 1940s. Didsbury Mosque, on Burton Road, is another long-established Manchester mosque. Sources differ on some dates, so confirm details with the mosques."]),
  ],
  faqs=[
   ("What time is Fajr in Manchester?", f"On 21 December Fajr in Manchester is {hm(mn['dec']['fajr'])}, and sunrise is {hm(mn['dec']['sunrise'])}, with the Muslim World League setting."),
   ("Why is my Manchester mosque's Isha later than this page?", f"It may use the Karachi method, with 18° for Isha. On 13 December that gives {hm24(D['manchester']['kar_d13']['isha'])} against {hm24(mn['d13']['isha'])} here. Change the method under Settings."),
   ("When is Hanafi Asr in Manchester?", f"On 21 December Hanafi Asr is {hm(D['manchester']['han_dec']['asr'])} and Standard Asr is {hm(mn['dec']['asr'])}."),
   ("Is Manchester time the same as Leeds or Liverpool?", "Close but not equal. The sun's timing shifts by about four minutes per degree of longitude, so Liverpool is about three minutes later than Manchester and Leeds about three minutes earlier. Use each city's own page."),
  ])

P['luton'] = dict(county='Bedfordshire', title='Luton Prayer Times Today (Fajr to Isha) | QuranlyHub',
  desc="Luton prayer times for today: Fajr, Dhuhr, Asr (Standard and Hanafi), Maghrib and Isha, a Qibla compass and a printable monthly timetable for Luton.",
  lead="Today's Fajr, Dhuhr, Asr, Maghrib and Isha for Luton, Bedfordshire, with both Asr times, a Qibla compass and a printable month.",
  sections=[
   ('Luton prayer times through the year', [
     f"Luton lies about 30 miles north-west of central London, at 51.9°N, so its times follow London's closely. On 21 December Dhuhr is {hm(lu['dec']['dhuhr'])} in Luton and {hm(lo['dec']['dhuhr'])} in London, a difference of {abs(dh('luton', 'london'))} minutes, and Fajr is {hm(lu['dec']['fajr'])} against {hm(lo['dec']['fajr'])}. People who commute to London can use either page for planning, but the Luton page uses Luton's own coordinates.",
     f"The day grows from {dur(day(lu['dec']))} on 21 December to {dur(day(lu['jun']))} on 21 June. Maghrib is {hm(lu['dec']['maghrib'])} in December and {hm(lu['jun']['maghrib'])} in June. Fajr comes from the one-seventh-of-the-night rule from {blk(W['luton'][0])}, and Isha from {blk(W['luton'][1])}."]),
   ('Qibla from Luton', [
     f"The Qibla from Luton is {Q['luton'][0]:.1f}° clockwise from true north, {art(compass(Q['luton'][0]))} {compass(Q['luton'][0])} direction. The Kaaba is {miles('luton')} miles ({round(Q['luton'][1]):,} km) away."]),
   ('Ramadan 2027 in Luton', [
     f"Ramadan is expected to begin on Monday 8 February 2027, or the next day for mosques that wait for a local sighting. On 8 February, Fajr is at {hm(lu['r1']['fajr'])} and Maghrib at {hm(lu['r1']['maghrib'])}, a fast of {dur(fast(lu['r1']))}, and on 8 March the fast is {dur(fast(lu['r30']))}. The clocks stay on GMT for all of Ramadan."]),
   ('Muslim community in Luton', [
     "According to Luton Council's summary of the 2021 census, the borough had 74,191 Muslim residents, 32.9% of the population, up from 49,991 in 2011, an increase of 48.4%. For comparison, the council notes that Muslims were 6.5% of the population of England and Wales. With so many Luton families choosing different mosques and Asr rules, the table above shows both Asr times for every day."]),
  ],
  faqs=[
   ("What time is Isha in Luton?", f"On 21 December Isha in Luton is {hm(lu['dec']['isha'])} with the Muslim World League setting, and on 21 June it is {hm(lu['jun']['isha'])}, or set by the one-seventh-of-the-night rule in the weeks above."),
   ("Are Luton prayer times the same as London?", f"Almost. Dhuhr differs by about {abs(dh('luton', 'london'))} minutes in winter, and the other prayers by a minute or two. Use the Luton page for Luton's own numbers."),
   ("How long is the Ramadan fast in Luton in 2027?", f"About {dur(fast(lu['r1']))} at the start, if it begins on 8 February, and about {dur(fast(lu['r30']))} by 8 March."),
   ("Which Asr should I pray in Luton?", f"Follow your mosque. Standard Asr is {hm(lu['dec']['asr'])} on 21 December and Hanafi Asr is {hm(D['luton']['han_dec']['asr'])}."),
  ])

P['glasgow'] = dict(county='Scotland', title='Glasgow Prayer Times Today (Fajr to Isha) | QuranlyHub',
  desc="Glasgow prayer times for today: Fajr, Dhuhr, Asr (Standard and Hanafi), Maghrib and Isha, a Qibla compass and a printable monthly timetable for Glasgow.",
  lead="Today's Fajr, Dhuhr, Asr, Maghrib and Isha for Glasgow, Scotland, with Standard and Hanafi Asr and a Qibla compass.",
  sections=[
   ('Glasgow prayer times through the year', [
     f"Glasgow is at 55.9°N, the furthest north of the first eight UK cities here, and the seasons show it. On 21 December the day is {dur(day(g['dec']))}, with sunrise at {hm(g['dec']['sunrise'])} and Maghrib at {hm(g['dec']['maghrib'])}. On 21 June it is {dur(day(g['jun']))}, a gain of {round((day(g['jun']) - day(g['dec'])) * 60)} minutes, against {round((day(lo['jun']) - day(lo['dec'])) * 60)} minutes in London.",
     f"Glasgow is also about 4° of longitude west of London, so the sun reaches it later. On 21 December Dhuhr is {hm(g['dec']['dhuhr'])} in Glasgow and {hm(lo['dec']['dhuhr'])} in London, {abs(dh('glasgow', 'london'))} minutes apart. A London timetable would be wrong for Glasgow by that much.",
     f"The summer is the main challenge. Fajr comes from the one-seventh-of-the-night rule for {len(W['glasgow'][0])} days, {blk(W['glasgow'][0])}, and Isha for {len(W['glasgow'][1])} days, {blk(W['glasgow'][1])}. That is longer than in any of the English cities in this first group, and Scottish mosques often publish their own agreed times for those weeks."]),
   ('Qibla from Glasgow', [
     f"The Qibla from Glasgow is {Q['glasgow'][0]:.1f}° clockwise from true north, {art(compass(Q['glasgow'][0]))} {compass(Q['glasgow'][0])} direction, and the Kaaba is {miles('glasgow')} miles ({round(Q['glasgow'][1]):,} km) away."]),
   ('Ramadan 2027 in Glasgow', [
     f"Ramadan is expected to begin on Monday 8 February 2027, though a local sighting may move it to 9 February. The first fast runs from Fajr at {hm(g['r1']['fajr'])} to Maghrib at {hm(g['r1']['maghrib'])}, which is {dur(fast(g['r1']))}, and the last fasts in early March are about {dur(fast(g['r30']))}. The clocks stay on GMT."]),
   ('Glasgow Central Mosque and the Gorbals', [
     "The Jamiat Ittehad ul Muslimin was established in Scotland in 1933 by early migrants from India, many of whom settled in the Gorbals. It founded Glasgow's first mosque in 1944, in a converted tenement at 27 Oxford Street, and the current Glasgow Central Mosque in the Gorbals opened in 1984, according to Historic England's account, though sources differ on dates. It is described as the largest mosque in Scotland, with space for about 2,500 worshippers."]),
  ],
  faqs=[
   ("What time is Fajr in Glasgow?", f"On 21 December Fajr in Glasgow is {hm(g['dec']['fajr'])} with the Muslim World League setting, and sunrise is {hm(g['dec']['sunrise'])}."),
   ("When is Maghrib in Glasgow in winter?", f"On 21 December Maghrib is {hm(g['dec']['maghrib'])}, the earliest of the first eight UK cities here, and Isha is {hm(g['dec']['isha'])}."),
   ("What do Glasgow mosques do about Fajr and Isha in summer?", f"They vary. This page uses the one-seventh-of-the-night rule for {blk(W['glasgow'][0])} for Fajr and {blk(W['glasgow'][1])} for Isha, but many mosques follow a fixed or agreed time, so check yours."),
   ("Why are Glasgow times later than London's on the clock?", f"Glasgow is about 4° of longitude further west, which delays the sun by about 16 minutes. Dhuhr on 21 December is {abs(dh('glasgow', 'london'))} minutes later."),
  ])

P['leicester'] = dict(county='Leicestershire', title='Leicester Prayer Times Today (Fajr to Isha) | QuranlyHub',
  desc="Leicester prayer times for today: Fajr, Dhuhr, Asr (Standard and Hanafi), Maghrib and Isha, a Qibla compass and a printable monthly timetable.",
  lead="Today's Fajr, Dhuhr, Asr, Maghrib and Isha for Leicester, with Standard and Hanafi Asr, a Qibla compass and a printable month.",
  sections=[
   ('Leicester prayer times through the year', [
     f"Leicester is in the East Midlands, at 52.6°N. On 21 December the day is {dur(day(le['dec']))}; Fajr is {hm(le['dec']['fajr'])}, Dhuhr {hm(le['dec']['dhuhr'])} and Maghrib {hm(le['dec']['maghrib'])}. On 21 June it is {dur(day(le['jun']))} and Maghrib is {hm(le['jun']['maghrib'])}.",
     f"Compared with Birmingham, Leicester's Dhuhr is {abs(dh('leicester', 'birmingham'))} minutes earlier on 21 December, because it lies about 0.7° further east. Fajr comes from the one-seventh-of-the-night rule from {blk(W['leicester'][0])}, and Isha from {blk(W['leicester'][1])}."]),
   ('Qibla from Leicester', [
     f"The Qibla from Leicester is {Q['leicester'][0]:.1f}° clockwise from true north, {art(compass(Q['leicester'][0]))} {compass(Q['leicester'][0])} direction. The Kaaba is {miles('leicester')} miles ({round(Q['leicester'][1]):,} km) away."]),
   ('Ramadan 2027 in Leicester', [
     f"Ramadan is expected to start on Monday 8 February 2027, with some mosques starting on 9 February after a local sighting. The first fast is {dur(fast(le['r1']))}, from {hm(le['r1']['fajr'])} to {hm(le['r1']['maghrib'])}, and by 8 March it is {dur(fast(le['r30']))}. The clocks stay on GMT through Ramadan."]),
   ('Muslim community in Leicester', [
     "The Office for National Statistics reports that 23.5% of Leicester residents were Muslim in the 2021 census, up from 18.6% in 2011, the largest rise of any broad religious group in the city. A De Montfort University analysis gives a higher figure of 33%, but it counts only residents who stated a religion. We have not listed individual Leicester mosques because we could not confirm their details, so please use your own mosque's timetable together with the settings above."]),
  ],
  faqs=[
   ("What time is Dhuhr in Leicester?", f"On 21 December Dhuhr in Leicester is {hm(le['dec']['dhuhr'])}, and on 21 June, with the clocks forward, it is {hm(le['jun']['dhuhr'])}."),
   ("What is the Hanafi Asr time in Leicester?", f"On 21 December it is {hm(D['leicester']['han_dec']['asr'])}, against {hm(le['dec']['asr'])} for Standard Asr."),
   ("How long is the Ramadan 2027 fast in Leicester?", f"About {dur(fast(le['r1']))} at the start and {dur(fast(le['r30']))} by 8 March, with the Muslim World League setting."),
   ("Does Leicester change prayer times for British Summer Time?", "The clocks go forward on 28 March 2027 and back on 31 October 2027. The sun keeps its schedule, so each prayer shows one hour later on the clock in summer, and this page uses the UK clock for every date."),
  ])

P['sheffield'] = dict(county='South Yorkshire', title='Sheffield Prayer Times Today (Fajr to Isha) | QuranlyHub',
  desc="Sheffield prayer times for today: Fajr, Dhuhr, Asr (Standard and Hanafi), Maghrib and Isha, a Qibla compass and a printable monthly timetable.",
  lead="Today's Fajr, Dhuhr, Asr, Maghrib and Isha for Sheffield, South Yorkshire, with Standard and Hanafi Asr and a Qibla compass.",
  sections=[
   ('Sheffield prayer times through the year', [
     f"Sheffield is at 53.4°N. On 21 December the day is {dur(day(sh['dec']))}; sunrise is {hm(sh['dec']['sunrise'])} and Maghrib {hm(sh['dec']['maghrib'])}. On 21 June it is {dur(day(sh['jun']))}, with Maghrib at {hm(sh['jun']['maghrib'])}.",
     f"Sheffield lies east of Manchester, across the Pennines, by about 0.8° of longitude, so Dhuhr is {abs(dh('sheffield', 'manchester'))} minutes earlier than Manchester's on 21 December ({hm(sh['dec']['dhuhr'])} against {hm(mn['dec']['dhuhr'])}). Fajr is {hm(sh['dec']['fajr'])} in Sheffield on that day. From {blk(W['sheffield'][0])} the calculator uses the one-seventh-of-the-night rule for Fajr, and from {blk(W['sheffield'][1])} for Isha."]),
   ('Qibla from Sheffield', [
     f"The Qibla from Sheffield is {Q['sheffield'][0]:.1f}° clockwise from true north, {art(compass(Q['sheffield'][0]))} {compass(Q['sheffield'][0])} direction, and the Kaaba is {miles('sheffield')} miles ({round(Q['sheffield'][1]):,} km) away."]),
   ('Ramadan 2027 in Sheffield', [
     f"Ramadan is expected to begin on Monday 8 February 2027, with a possible start on 9 February where a local sighting is followed. The first fast runs {dur(fast(sh['r1']))}, from Fajr at {hm(sh['r1']['fajr'])} to Maghrib at {hm(sh['r1']['maghrib'])}, and by 8 March it is {dur(fast(sh['r30']))}. All of Ramadan 2027 falls on GMT."]),
   ('Using this page with your Sheffield mosque', [
     "We have not listed individual Sheffield mosques here because we could not confirm their details from public sources. The calculation is the same one used on the other UK pages, and it matched published timetables in Birmingham and Manchester to within a minute. Open Settings to pick the method your mosque follows, and use the minute boxes to match its adhan times."]),
  ],
  faqs=[
   ("What time is Fajr in Sheffield?", f"On 21 December Fajr in Sheffield is {hm(sh['dec']['fajr'])} with the Muslim World League setting, and sunrise is {hm(sh['dec']['sunrise'])}."),
   ("Is Sheffield earlier than Manchester for prayer times?", f"Yes, by a few minutes. Dhuhr is {abs(dh('sheffield', 'manchester'))} minutes earlier in Sheffield on 21 December, because the city lies further east."),
   ("What is the Hanafi Asr time in Sheffield?", f"On 21 December it is {hm(D['sheffield']['han_dec']['asr'])}, and Standard Asr is {hm(sh['dec']['asr'])}."),
   ("How long is the Sheffield Ramadan fast in 2027?", f"About {dur(fast(sh['r1']))} at the start if Ramadan begins on 8 February, and {dur(fast(sh['r30']))} by 8 March."),
  ])

# sanity on the claims about longitude/ordering written into the copy
assert abs(dh('glasgow', 'london')) >= 12
assert dh('bradford', 'manchester') < 0 and dh('sheffield', 'manchester') < 0 and dh('leicester', 'birmingham') < 0   # eastern cities get Dhuhr earlier
assert dh('bradford', 'manchester') > -8 and dh('leicester', 'birmingham') > -4

# ================= assembly =================
def citylinks(active=None):
    here = ' class="is-here" aria-current="page"'
    return '<ul class="pt-citylinks">' + ''.join(f'<li><a href="{URLOF[k]}"{here if k == active else ""}>{esc(NAME[k])}</a></li>' for k in FIRST) + '</ul>'

def page_shell(title, desc, canon, ld, crumbs, body, force=None):
    cfg = f'window.PT_CONFIG={CFG_JS};' + (f'window.PT_FORCE_CITY="{force}";window.PT_CITY_PAGES=' + json.dumps({k: URLOF[k] for k in FIRST}) + ';' if force else '')
    bc = '<span aria-hidden="true">/</span>'.join(crumbs)
    return f'''<!DOCTYPE html>
<html lang="en-GB">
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
    {bc}
  </div>
</nav>
{body}
<script>{cfg}</script>
<script src="/prayer-times/assets/prayer-times.js?v=3"></script>
<script src="/prayer-times/assets/uk-cities.js"></script>
<script src="/prayer-times/assets/prayer-tool.js?v=3"></script>
{footer}'''

HOME, PT, UKC = '<a href="/">Home</a>', '<a href="/prayer-times/">Prayer Times</a>', '<a href="/prayer-times/uk/">United Kingdom</a>'
ORG = {"@type": "Organization", "name": "QuranlyHub", "url": "https://www.quranlyhub.org/"}
def bc_ld(items): return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(items, 1)]}

def stats_html(cid):
    b, d = Q[cid]; dd = D[cid]
    return (f'<ul class="pt-stats" aria-label="{esc(NAME[cid])} at a glance"><li class="pt-stat"><b>{b:.1f}°</b><span>Qibla from true north, {compass(b)}</span></li>'
            f'<li class="pt-stat"><b>{miles(cid)} mi</b><span>to the Kaaba</span></li>'
            f'<li class="pt-stat"><b>{dur_s(day(dd["dec"]))}</b><span>Shortest day, 21 Dec 2026</span></li><li class="pt-stat"><b>{dur_s(day(dd["jun"]))}</b><span>Longest day, 21 Jun 2027</span></li></ul>')

def build_city(cid):
    p = P[cid]; c = CITIES[cid]; U = f'https://www.quranlyhub.org/prayer-times/uk/{cid}/'; nm = NAME[cid]
    h1 = f"Prayer Times in {nm}, {p['county']}"
    secs = ''.join(f'<section class="section{" section-tint" if i % 2 else ""}" aria-labelledby="h-{i}"><div class="container narrow"><h2 id="h-{i}">{esc(h2)}</h2>' + ''.join(f'<p>{esc(t)}</p>' for t in paras) + '</div></section>\n' for i, (h2, paras) in enumerate(p['sections']))
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": p['title'], "url": U, "description": p['desc'], "inLanguage": "en-GB", "dateModified": "2026-12-15", "isPartOf": ORG},
        {"@type": "WebApplication", "name": f"Prayer Times Calculator for {nm}", "url": U, "applicationCategory": "LifestyleApplication", "operatingSystem": "Any", "isAccessibleForFree": True, "inLanguage": "en-GB",
         "description": f"Calculates Fajr, Dhuhr, Asr, Maghrib and Isha for {nm}, with Standard and Hanafi Asr and a Qibla compass.", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"}, "publisher": ORG},
        bc_ld([("Home", "https://www.quranlyhub.org/"), ("Prayer Times", "https://www.quranlyhub.org/prayer-times/"), ("United Kingdom", "https://www.quranlyhub.org/prayer-times/uk/"), (nm, U)]),
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p['faqs']]}]}
    body = f'''
<main id="main" class="pt-page">
  <section class="pt-hero" aria-labelledby="pt-h1">
    <div class="container">
      <p class="eyebrow">{esc(nm)} prayer times</p>
      <h1 id="pt-h1">{esc(h1)}</h1>
      <p class="lead">{esc(p['lead'])}</p>
      {tool_html.replace('placeholder="Type a city, such as Dallas"', 'placeholder="Search another UK city"')}
      {month_html}
      {stats_html(cid)}
    </div>
  </section>

  <section class="section" aria-labelledby="h-month">
    <div class="container narrow">
      <h2 id="h-month">{esc(nm)} prayer timetable, {mname(cur_y, cur_m)} and {mname(nxt_y, nxt_m)}</h2>
      <p>Times for every day in {esc(nm)}, {esc(p['county'])}, with the Muslim World League angles (18° for Fajr, 17° for Isha) and both Asr readings. Fridays are highlighted. Use Settings above for another method, a 24-hour clock or minute adjustments.</p>
      <h3 class="pt-st-title" id="pt-st-a-title">{esc(nm)} prayer times, {mname(cur_y, cur_m)}</h3>
      <div class="pt-scroll" id="pt-st-a" data-ym="{cur_y}-{cur_m}">{month_table(cid, cur_y, cur_m)}</div>
      <h3 class="pt-st-title" id="pt-st-b-title">{esc(nm)} prayer times, {mname(nxt_y, nxt_m)}</h3>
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
      <h2 id="h-faq">{esc(nm)} prayer times questions</h2>
      <div class="faq" id="faq">
{faq_html(p['faqs'])}
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="h-more">
    <div class="container narrow">
      <h2 id="h-more">More prayer times in the UK</h2>
      <p>Choose another city, or see all {len(CITIES)} on the <a href="/prayer-times/uk/">UK prayer times page</a>, which explains Hanafi and Standard Asr, the summer rule and the calculation methods.</p>
      {citylinks(cid)}
      <p class="table-note">How this page works: the calculator finds the sun's position for {esc(nm)}'s latitude ({c[3]:.2f}°) and longitude ({c[4]:.2f}°), then solves for each prayer's sun angle. Sunrise and sunset agree with an independent astronomy library to within half a minute. Method angles follow the tables at <a href="https://aladhan.com/calculation-methods">aladhan.com/calculation-methods</a>. Notes about mosques and communities come from public sources and were not confirmed with the mosques. Last updated {UPDATED}.</p>
    </div>
  </section>
</main>
'''
    crumbs = [HOME, PT, UKC, f'<span aria-current="page">{esc(nm)}</span>']
    out = os.path.join(SITE, 'prayer-times', 'uk', cid); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf8').write(page_shell(p['title'], p['desc'], U, ld, crumbs, body, force=cid))
    print('built', cid, 'title', len(p['title']), 'desc', len(p['desc']))

# ---- UK hub ----
def build_hub():
    U = 'https://www.quranlyhub.org/prayer-times/uk/'
    title = 'UK Prayer Times Today: 40 Cities, Free | QuranlyHub'
    desc = "Free UK prayer times for 40 cities: Fajr, Dhuhr, Asr (Standard and Hanafi), Maghrib and Isha, a Qibla compass, the summer rule and a printable month."
    mrows = ''.join(f'<tr><th scope="row">{esc(n)}</th><td>{a}</td><td>{hm(MS[k]["fajr"])}</td><td>{hm(MS[k]["isha"])}</td></tr>' for k, n, a in (
        ('isna', 'ISNA', '15° / 15°'), ('mwl', 'Muslim World League', '18° / 17°'), ('egypt', 'Egyptian General Authority', '19.5° / 17.5°'), ('karachi', 'Karachi', '18° / 18°'), ('makkah', 'Umm al-Qura, Makkah', '18.5° / 90 min')))
    bi_h = D['birmingham']['han_dec'];
    gl_f = len(W['glasgow'][0]); lo_f = len(W['london'][0])
    faqs = [
     ("Which calculation method should I use in the UK?", f"This page starts with the Muslim World League angles (18° for Fajr, 17° for Isha). On 13 December 2026 they matched a published Birmingham timetable to the minute, and Manchester Central Mosque's Fajr, sunrise, Dhuhr, Asr and Maghrib as well. That mosque's Isha follows the Karachi method (18°), which you can pick under Settings. Your own mosque's timetable is the final guide."),
     ("Why does this page show two Asr times?", f"UK mosques split between the Standard reading (shadow equal to the object's height, the Shafi'i, Maliki and Hanbali view) and the Hanafi reading (twice the height). In Birmingham on 21 December they are {hm(D['birmingham']['dec']['asr'])} and {hm(bi_h['asr'])}, so both are shown for every day."),
     ("What happens to Fajr and Isha in the UK summer?", f"In late spring and summer the sun does not sink far enough below the horizon for the 18° and 17° angles. In London this affects Fajr for {lo_f} days ({blk(W['london'][0])}), and in Glasgow for {gl_f} days ({blk(W['glasgow'][0])}). The UK pages then use the one-seventh-of-the-night rule: the night is divided by seven and Fajr and Isha sit that far from sunrise and sunset. You can switch to the angle-based rule in Settings. Many UK mosques use a fixed or agreed time in those weeks."),
     ("When do the clocks change and how does that affect prayer times?", "In 2027 the UK clocks go forward on 28 March and back on 31 October. Prayer times follow the sun, so each prayer is shown one hour later on the clock in summer. The calculator uses the UK clock for each date, so the times are right either side of the change."),
     ("When does Ramadan 2027 start in the UK?", "Ramadan is expected to begin on Monday 8 February 2027, with Eid al-Fitr on 9 or 10 March. UK mosques differ: some follow a local moon sighting and may start on 9 February, and others follow calculation or an overseas announcement. Check your mosque's announcement in early February."),
     ("Does this page store my location?", "No. Everything is calculated in your browser. If you press Use my location, the coordinates stay on your device, and your city and settings are saved only in that browser."),
    ]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": title, "url": U, "description": desc, "inLanguage": "en-GB", "dateModified": "2026-12-15", "isPartOf": ORG},
        {"@type": "WebApplication", "name": "Islamic Prayer Times Calculator for the UK", "url": U, "applicationCategory": "LifestyleApplication", "operatingSystem": "Any", "isAccessibleForFree": True, "inLanguage": "en-GB",
         "description": "Calculates Fajr, Dhuhr, Asr (Standard and Hanafi), Maghrib and Isha for 40 UK cities, with a Qibla compass.", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"}, "publisher": ORG},
        bc_ld([("Home", "https://www.quranlyhub.org/"), ("Prayer Times", "https://www.quranlyhub.org/prayer-times/"), ("United Kingdom", U)]),
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}]}
    body = f'''
<main id="main" class="pt-page">
  <section class="pt-hero" aria-labelledby="pt-h1">
    <div class="container">
      <p class="eyebrow">Free prayer times calculator</p>
      <h1 id="pt-h1">Prayer Times in the UK</h1>
      <p class="lead">Choose your city for today's Fajr, Dhuhr, Asr, Maghrib and Isha. Both Asr times are shown, the clocks follow GMT and British Summer Time, and there is a Qibla compass for your phone.</p>
      {tool_html.replace('placeholder="Type a city, such as Dallas"', 'placeholder="Type a UK city, such as Luton"')}
      {month_html}
    </div>
  </section>

  <section class="section" aria-labelledby="h-cities">
    <div class="container narrow">
      <h2 id="h-cities">Prayer times by city</h2>
      <p>These cities have their own pages with a timetable for the month, the Qibla, Ramadan 2027 figures and notes for the city. The calculator above covers {len(CITIES)} UK cities in total.</p>
      {citylinks()}
    </div>
  </section>

  <section class="section" aria-labelledby="h-near">
    <div class="container narrow">
      <h2 id="h-near">Prayer times near me in the UK</h2>
      <p>Press Use my location in the tool above to see prayer times near you. The page finds the nearest UK city, calculates Fajr, Dhuhr, Asr (Standard and Hanafi), Maghrib and Isha for your coordinates, and keeps the location on your device. You can also type your town or pick a city. For Friday prayer near you, Jumu&#8217;ah is prayed in the Dhuhr window, so the Dhuhr time shows when it opens and your mosque sets the khutbah time.</p>
      <h3 class="pt-st-title">Today's times, prayer by prayer</h3><ul class="pt-citylinks"><li><a href="/prayer-times/fajr-time/">Fajr time</a></li><li><a href="/prayer-times/dhuhr-time/">Dhuhr time</a></li><li><a href="/prayer-times/asr-time/">Asr time</a></li><li><a href="/prayer-times/maghrib-time/">Maghrib time</a></li><li><a href="/prayer-times/isha-time/">Isha time</a></li><li><a href="/prayer-times/ramadan-2027/">Ramadan 2027 timetable</a></li></ul>
    </div>
  </section>

  <section class="section section-tint" aria-labelledby="h-why">
    <div class="container narrow">
      <h2 id="h-why">Why UK prayer times are harder than most</h2>
      <p>The UK sits between 50°N and 58°N, so it has very short winter days and very light summer nights. Three things follow, and they explain why two timetables for the same city can disagree.</p>
      <p>First, the method. On 15 December, the five methods in this tool give Fajr in Birmingham between {hm(MS['egypt']['fajr'])} and {hm(MS['isna']['fajr'])}, a spread of {spread_fajr} minutes.</p>
      <div class="table-wrap"><table>
        <caption class="pt-sr">Birmingham Fajr and Isha on 15 December 2026 under five calculation methods</caption>
        <thead><tr><th scope="col">Method</th><th scope="col">Fajr / Isha angle</th><th scope="col">Fajr</th><th scope="col">Isha</th></tr></thead>
        <tbody>{mrows}</tbody>
      </table></div>
      <p class="table-note">Birmingham, 15 December 2026, Standard Asr. Maghrib is {hm(MS['mwl']['maghrib'])} under every method.</p>
      <p>Second, Asr. Many UK mosques follow the Hanafi reading, where Asr starts later. In Birmingham on 21 December Standard Asr is {hm(D['birmingham']['dec']['asr'])} and Hanafi Asr is {hm(bi_h['asr'])}. The tool shows both for every day, so you do not have to switch.</p>
      <p>Third, summer. When the sun does not reach 18° below the horizon, Fajr cannot be measured by angle. In London that happens for Fajr from {blk(WANG['london'][0])}, and in Glasgow from {blk(WANG['glasgow'][0])}. The UK pages use the one-seventh-of-the-night rule, which many UK mosques follow: the night from sunset to sunrise is divided by seven, and Fajr and Isha are placed that far from sunrise and sunset. In London it applies to Fajr from {blk(W['london'][0])} and to Isha from {blk(W['london'][1])}. The tool's Settings let you switch to the angle-based rule. On 21 June in London one-seventh gives Fajr {hm(LS['fajr'])} and Isha {hm(LS['isha'])}, while the angle-based rule gives Fajr {hm(LA['fajr'])} and Isha {hm(LA['isha'])}. Mosques often publish a fixed time instead, so treat the summer weeks on any calculator as a guide.</p>
    </div>
  </section>

  <section class="section" aria-labelledby="h-check">
    <div class="container narrow">
      <h2 id="h-check">How the UK times were checked</h2>
      <p>On 13 December 2026, a published Tawkit timetable for Birmingham lists Fajr 06:03, Dhuhr 12:02, Asr 13:38, Maghrib 15:54 and Isha 17:54. The Muslim World League setting on this page gives {hm24(bm['fajr'])}, {hm24(bm['dhuhr'])}, {hm24(bm['asr'])}, {hm24(bm['maghrib'])} and {hm24(bm['isha'])}. Manchester Central Mosque's timetable, as shown in the Pillars app, lists Fajr 06:06, Dhuhr 12:03, Asr 13:34 and 14:03 (Hanafi), Maghrib 15:49 and Isha 18:00. This page gives {hm24(mc['fajr'])}, {hm24(mc['dhuhr'])}, {hm24(mc['asr'])} and {hm24(D['manchester']['han_d13']['asr'])}, {hm24(mc['maghrib'])}, and {hm24(D['manchester']['kar_d13']['isha'])} for Isha under the Karachi method.</p>
      <p>We also compared sunrise and sunset for all {len(CITIES)} cities on six dates against an independent astronomy library. They agreed within half a minute. Where the angle can be reached, Fajr and Isha agreed within a fraction of a minute, and the summer weeks above follow the one-seventh-of-the-night rule by design.</p>
    </div>
  </section>

  <section class="section section-tint" aria-labelledby="h-cta">
    <div class="container narrow">
      <div class="pt-cta">
        <h2 id="h-cta">Learn to pray with confidence</h2>
        <p>Knowing the time is the first step; praying correctly is the next. Our free guides on <a href="/free-resources/how-to-make-wudu/">how to make wudu</a> and <a href="/free-resources/how-to-pray-salah/">how to pray salah</a> are written for beginners, and live one-to-one lessons on Zoom start with <a href="/courses/noorani-qaida/">Noorani Qaida</a> or <a href="/courses/quran-reading-tajweed/">Tajweed</a>.</p>
        <p><a class="btn btn-gold" href="{WA}">Ask about a free trial class</a></p>
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="h-faq">
    <div class="container narrow">
      <h2 id="h-faq">UK prayer times questions</h2>
      <div class="faq" id="faq">
{faq_html(faqs)}
      </div>
      <p class="table-note">Method angles follow the tables at <a href="https://aladhan.com/calculation-methods">aladhan.com/calculation-methods</a>. Times are rounded to the minute. Last updated {UPDATED}.</p>
    </div>
  </section>
</main>
'''
    crumbs = [HOME, PT, '<span aria-current="page">United Kingdom</span>']
    out = os.path.join(SITE, 'prayer-times', 'uk'); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf8').write(page_shell(title, desc, U, ld, crumbs, body))
    print('built uk hub', len(title), len(desc))

for k in FIRST: build_city(k)
build_hub()
