"""Builds the Dutch prayer-times section of quranlyhub.org into site/nl/.
Usage (repo root): python3 -I tools/nl/build_nl.py site"""
import sys, os, math, json, datetime as dt, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import praytimes as P
SITE = sys.argv[1] if len(sys.argv) > 1 else 'site'
HOST = 'https://www.quranlyhub.org'
BUILD = dt.date(2026, 12, 10)
UPDATED = '10 december 2026'
RAM_START = dt.date(2027, 2, 8); RAM_DAYS = 29; EID_FITR = dt.date(2027, 3, 9); EID_ADHA = dt.date(2027, 5, 16)
KAABA = (21.4225, 39.8262)
WA = 'https://wa.me/923439486140?text=Assalamu%20alaikum%2C%20ik%20wil%20graag%20een%20gratis%20Koran%20proefles%20boeken%20(Nederland).'
# slug: (name, lat, lon, monthly searches "gebedstijden <city>", province)
CITIES = {
 'amsterdam': ('Amsterdam', 52.3676, 4.9041, 40500, 'Noord-Holland'),
 'rotterdam': ('Rotterdam', 51.9244, 4.4777, 40500, 'Zuid-Holland'),
 'den-haag': ('Den Haag', 52.0705, 4.3007, 27100, 'Zuid-Holland'),
 'utrecht': ('Utrecht', 52.0907, 5.1214, 22200, 'Utrecht'),
 'breda': ('Breda', 51.5719, 4.7683, 14800, 'Noord-Brabant'),
 'amersfoort': ('Amersfoort', 52.1561, 5.3878, 9900, 'Utrecht'),
 'tilburg': ('Tilburg', 51.5555, 5.0913, 8100, 'Noord-Brabant'),
 'leiden': ('Leiden', 52.1601, 4.4970, 8100, 'Zuid-Holland'),
 'gouda': ('Gouda', 52.0115, 4.7104, 8100, 'Zuid-Holland'),
 'eindhoven': ('Eindhoven', 51.4416, 5.4697, 6600, 'Noord-Brabant'),
 'almere': ('Almere', 52.3508, 5.2647, 6600, 'Flevoland'),
 'roosendaal': ('Roosendaal', 51.5308, 4.4653, 6600, 'Noord-Brabant'),
 'haarlem': ('Haarlem', 52.3874, 4.6462, 5400, 'Noord-Holland'),
 'arnhem': ('Arnhem', 51.9851, 5.8987, 4400, 'Gelderland'),
 'nijmegen': ('Nijmegen', 51.8126, 5.8372, 4400, 'Gelderland'),
 'dordrecht': ('Dordrecht', 51.8133, 4.6901, 4400, 'Zuid-Holland'),
 'zoetermeer': ('Zoetermeer', 52.0575, 4.4931, 4400, 'Zuid-Holland'),
 'den-bosch': ('Den Bosch', 51.6978, 5.3037, 4400, 'Noord-Brabant'),
 'schiedam': ('Schiedam', 51.9192, 4.3988, 3600, 'Zuid-Holland'),
 'hilversum': ('Hilversum', 52.2292, 5.1669, 3600, 'Noord-Holland'),
 'zaandam': ('Zaandam', 52.4420, 4.8292, 2900, 'Noord-Holland'),
 'helmond': ('Helmond', 51.4793, 5.6570, 2900, 'Noord-Brabant'),
 'delft': ('Delft', 52.0116, 4.3571, 2900, 'Zuid-Holland'),
 'enschede': ('Enschede', 52.2215, 6.8937, 2400, 'Overijssel'),
}
RAMADAN_CITIES = ['amsterdam', 'rotterdam', 'den-haag', 'utrecht', 'breda', 'amersfoort', 'tilburg', 'leiden', 'gouda', 'eindhoven']
MONTHS = ['januari','februari','maart','april','mei','juni','juli','augustus','september','oktober','november','december']
DAYS = ['ma','di','wo','do','vr','za','zo']
def nl_date(d, wd=False): return (['maandag','dinsdag','woensdag','donderdag','vrijdag','zaterdag','zondag'][d.weekday()] + ' ' if wd else '') + f'{d.day} {MONTHS[d.month-1]} {d.year}'
MABBR = ['jan','feb','mrt','apr','mei','jun','jul','aug','sep','okt','nov','dec']
def short(d): return f'{DAYS[d.weekday()]} {d.day} {MABBR[d.month-1]}'
def dur(a, b):
    m = round((b - a).total_seconds() / 60); return f'{m//60} uur en {m%60} minuten', m
def esc(s): return html.escape(s, quote=True)
def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 6371 * 2 * math.asin(math.sqrt(h))
def bearing(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    y = math.sin(lo2-lo1)*math.cos(la2); x = math.cos(la1)*math.sin(la2) - math.sin(la1)*math.cos(la2)*math.cos(lo2-lo1)
    return (math.degrees(math.atan2(y, x)) + 360) % 360

# ---- shared chrome from an existing page ----
src = open(os.path.join(SITE, 'online-quran-classes-toronto', 'index.html'), encoding='utf-8').read()
_he = src.find('</header>') + 9
_bd = src.find('<div class="nav-backdrop"', _he)
if _bd != -1 and _bd - _he < 200: _he = src.find('</div>', _bd) + 6
HEADER = src[src.find('<a class="skip-link"'):_he]
HEADER = HEADER.replace('free%20Quran%20trial%20class%20in%20Canada', 'free%20Quran%20trial%20class%20in%20the%20Netherlands').replace('Skip to content', 'Naar inhoud')
FOOTER = src[src.find('<footer'):src.find('</footer>') + 9]
TAIL = src[src.find('</footer>') + 9:src.find('</body>')]
TAIL = TAIL.replace('free%20Quran%20trial%20class%20in%20Canada', 'free%20Quran%20trial%20class%20in%20the%20Netherlands')
TAIL = TAIL.replace('aria-label="Book a free trial"', 'aria-label="Gratis proefles boeken"').replace('Book Free Trial Class', 'Gratis proefles').replace('href="/#courses">Our Courses</a>', 'href="/nl/gebedstijden/">Gebedstijden</a>').replace('Contact us ↓', 'Vragen? App ons')
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=Playfair+Display:wght@700&display=swap" rel="stylesheet">\n<link rel="stylesheet" href="/styles-v3.css?v=49">\n<link rel="stylesheet" href="/nl/gebedstijden.css?v=2">'
ICON = src[src.find('<link rel="icon"'):src.find('>', src.find('<link rel="icon"')) + 1]
CHEV = '<svg class="icon faq-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"/></svg>'

def page(path, title, desc, h1_block, body, crumbs, faqs, extra_schema=None):
    url = f'{HOST}{path}'
    assert len(title) <= 60, (title, len(title)); assert len(desc) <= 160, (desc, len(desc))
    graph = [
        {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': desc, 'inLanguage': 'nl-NL',
         'dateModified': BUILD.isoformat(), 'isPartOf': {'@type': 'WebSite', 'name': 'QuranlyHub', 'url': HOST + '/'},
         'publisher': {'@type': 'Organization', 'name': 'QuranlyHub', 'url': HOST + '/'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': HOST + u} for i, (n, u) in enumerate(crumbs)]},
    ]
    if faqs:
        graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faqs]})
    if extra_schema: graph += extra_schema
    bc = ' <span aria-hidden="true">›</span> '.join([f'<a href="{u}">{esc(n)}</a>' for n, u in crumbs[:-1]] + [f'<span aria-current="page">{esc(crumbs[-1][0])}</span>'])
    faq_html = ''
    if faqs:
        items = ''.join(f'<div class="faq-item{" open" if i == 0 else ""}"><button class="faq-q" aria-expanded="{"true" if i == 0 else "false"}" aria-controls="faq-a{i+1}" id="faq-q{i+1}"><span>{esc(q)}</span>{CHEV}</button><div class="faq-a" id="faq-a{i+1}" role="region" aria-labelledby="faq-q{i+1}"><p>{esc(a)}</p></div></div>' for i, (q, a) in enumerate(faqs))
        faq_html = f'<section class="section section-tint" aria-labelledby="h-faq"><div class="container narrow"><h2 id="h-faq">Veelgestelde vragen</h2><div class="faq-list">{items}</div></div></section>'
    doc = f'''<!DOCTYPE html>
<html lang="nl-NL">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="nl-NL" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="QuranlyHub">
<meta property="og:locale" content="nl_NL">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{HOST}/images/hero-com-v2.webp">
<meta name="theme-color" content="#0F766E">
{ICON}
{FONTS}
<script type="application/ld+json">
{json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1)}
</script>
</head>
<body>
{HEADER}
<main id="main" class="page-nl">
<div class="container narrow"><nav class="breadcrumbs" aria-label="Kruimelpad">{bc}</nav></div>
<section class="section"><div class="container narrow">
{h1_block}
</div></section>
{body}
{faq_html}
<section class="section"><div class="container narrow"><div class="pt-cta">
<h2>Koranles voor je kind, live en één-op-één</h2>
<p>QuranlyHub geeft live Koranles via Zoom: Noorani Qaida, Koran lezen met Tajweed en Hifz. De les is in het Engels, met uitleg in het Arabisch of Urdu als dat helpt. De eerste les is gratis.</p>
<a class="btn btn-gold" href="{WA}">Boek een gratis proefles via WhatsApp</a>
</div></div></section>
</main>
{FOOTER}
<script src="/nl/gebedstijden.js?v=2" defer></script>
{TAIL}
</body>
</html>
'''
    out = os.path.join(SITE, path.strip('/'), 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(doc)
    return path

KEYS = ['fajr', 'sunrise', 'dhuhr', 'asr', 'maghrib', 'isha']
LABEL = {'fajr': 'Fajr', 'sunrise': 'Shuruq', 'dhuhr': 'Dhuhr', 'asr': 'Asr', 'maghrib': 'Maghrib', 'isha': 'Isha'}
def method_select(): return '<label>Rekenmethode<select class="pt-method">' + ''.join(f'<option value="{k}">{esc(v[0])}</option>' for k, v in P.METHODS.items()) + '</select></label>'

def city_facts(slug):
    n, lat, lon, vol, prov = CITIES[slug]
    d = dt.date(2027, 1, 1); no_isha = []; no_fajr = []; earliest = None; latest_isha = None
    while d.year == 2027:
        t = P.times(d, lat, lon)
        if t['_isha_none']: no_isha.append(d)
        if t['_fajr_none']: no_fajr.append(d)
        fm = t['fajr'].hour * 60 + t['fajr'].minute
        if earliest is None or fm < earliest[0]: earliest = (fm, d, t['fajr'])
        im = (t['isha'].hour * 60 + t['isha'].minute + 720) % 1440  # handle after midnight
        if latest_isha is None or im > latest_isha[0]: latest_isha = (im, d, t['isha'])
        d += dt.timedelta(days=1)
    r1 = P.times(RAM_START, lat, lon); rl = P.times(RAM_START + dt.timedelta(days=RAM_DAYS - 1), lat, lon)
    jun = P.times(dt.date(2027, 6, 21), lat, lon); jun12 = P.times(dt.date(2027, 6, 21), lat, lon, 'uoif'); dec = P.times(dt.date(2026, 12, 21), lat, lon)
    near = sorted((hav((lat, lon), (c[1], c[2])), s) for s, c in CITIES.items() if s != slug)[:3]
    return dict(name=n, lat=lat, lon=lon, vol=vol, prov=prov, no_isha=no_isha, no_fajr=no_fajr, earliest=earliest, latest_isha=latest_isha,
                r1=r1, rl=rl, jun=jun, jun12=jun12, dec=dec, near=near, qibla=round(bearing((lat, lon), KAABA)), mecca=round(hav((lat, lon), KAABA)), mecca_nl=f'{round(hav((lat, lon), KAABA)):,}'.replace(',', '.'))

def today_card(lat, lon, note_date=True):
    t = P.times(BUILD, lat, lon)
    cells = ''.join(f'<div class="pt-cell pt-c-{k}"><span>{LABEL[k]}</span><b data-k="{k}">{P.hm(t[k])}</b></div>' for k in KEYS)
    return t, f'<div class="pt-today">{cells}</div>'

def month_table(lat, lon, y, m):
    rows = ''; d = dt.date(y, m, 1)
    while d.month == m:
        t = P.times(d, lat, lon)
        rows += f'<tr{" class=\"is-today\"" if d == BUILD else ""}><th scope="row">{short(d)}</th>' + ''.join(f'<td>{P.hm(t[k])}</td>' for k in KEYS) + '</tr>'
        d += dt.timedelta(days=1)
    head = '<tr><th scope="col">Datum</th>' + ''.join(f'<th scope="col" class="pt-h-{k}">{LABEL[k]}</th>' for k in KEYS) + '</tr>'
    return f'<div class="pt-table-wrap"><table class="pt-table"><caption class="pt-month-cap">{MONTHS[m-1]} {y}</caption><thead>{head}</thead><tbody class="pt-month-body">{rows}</tbody></table></div>'

def range_txt(ds):
    if not ds: return None
    return f'van {ds[0].day} {MONTHS[ds[0].month-1]} tot en met {ds[-1].day} {MONTHS[ds[-1].month-1]}'

built = []
# ---------- city pages ----------
for slug in CITIES:
    f = city_facts(slug); n = f['name']; lat, lon = f['lat'], f['lon']
    t, card = today_card(lat, lon)
    r1len, _ = dur(f['r1']['fajr'], f['r1']['maghrib']); rllen, _ = dur(f['rl']['fajr'], f['rl']['maghrib'])
    junlen, _ = dur(f['jun']['fajr'], f['jun']['maghrib']); declen, _ = dur(f['dec']['fajr'], f['dec']['maghrib'])
    noisha = range_txt(f['no_isha']); nofajr = range_txt(f['no_fajr'])
    title = f'Gebedstijden {n} vandaag en maandrooster | QuranlyHub'
    if len(title) > 60: title = f'Gebedstijden {n} vandaag en maandrooster'
    desc = f'Gebedstijden {n} voor vandaag: Fajr, Shuruq, Dhuhr, Asr, Maghrib en Isha. Met maandrooster, Qibla-richting ({f["qibla"]}°) en Ramadan 2027.'
    near_links = ', '.join(f'<a href="/nl/gebedstijden/{s}/">gebedstijden {CITIES[s][0]}</a> ({round(km)} km)' for km, s in f['near'])
    ram_link = f'<a href="/nl/ramadan/{slug}/">Ramadan 2027 in {n}: het volledige sahur- en iftarrooster</a>' if slug in RAMADAN_CITIES else '<a href="/nl/ramadan/">Ramadan 2027 in Nederland</a>'
    h1 = f'''<h1>Gebedstijden {n} vandaag</h1>
<p class="pt-answer"><strong>Gebedstijden {n} op <span class="pt-date">{nl_date(BUILD, True)}</span>:</strong> Fajr {P.hm(t["fajr"])}, Shuruq (zonsopkomst) {P.hm(t["sunrise"])}, Dhuhr {P.hm(t["dhuhr"])}, Asr {P.hm(t["asr"])}, Maghrib {P.hm(t["maghrib"])} en Isha {P.hm(t["isha"])}. Berekend voor {n} ({lat:.2f}° N, {lon:.2f}° O) met 18° voor Fajr en 17° voor Isha; de tijden hieronder passen zich elke dag automatisch aan.</p>
<div class="pt-card pt-tool" data-lat="{lat}" data-lon="{lon}">
<div class="pt-controls">{method_select()}<label>Asr<select class="pt-asr"><option value="1">Shafi'i, Maliki, Hanbali</option><option value="2">Hanafi</option></select></label><button type="button" class="pt-btn pt-print">Print of bewaar als PDF</button></div>
{card}
<p class="pt-next" aria-live="polite"></p>
<h2 id="h-maand">Gebedstijden {n} deze maand</h2>
<label class="pt-month-pick pt-noprint">Kies een maand <input type="month" class="pt-month" value="{BUILD.year}-{BUILD.month:02d}" min="2026-01" max="2028-12"></label>
{month_table(lat, lon, BUILD.year, BUILD.month)}
</div>'''
    summer = (f'In {n} zakt de zon {noisha} 2027 nooit 17° onder de horizon. Isha volgens de strikte hoek bestaat dan niet; deze pagina gebruikt daarom de hoek-gebaseerde regel, die Isha op een vast deel van de nacht na zonsondergang zet. ' if noisha else '') + \
             (f'Ook Fajr op 18° bestaat {nofajr} niet, dus ook daar geldt die regel. ' if nofajr else '')
    body = f'''
<section class="section section-tint" aria-labelledby="h-zomer"><div class="container narrow">
<h2 id="h-zomer">Fajr en Isha in de zomer in {n}</h2>
<p>{summer}Daardoor valt Isha in {n} op zijn laatst rond {P.hm(f["latest_isha"][2])} (op {f["latest_isha"][1].day} {MONTHS[f["latest_isha"][1].month-1]}) en Fajr op zijn vroegst rond {P.hm(f["earliest"][2])} (op {f["earliest"][1].day} {MONTHS[f["earliest"][1].month-1]}).</p>
<p>De gekozen hoek maakt in de zomer veel uit. Op 21 juni 2027 valt Fajr in {n} om {P.hm(f["jun"]["fajr"])} met 18°, maar om {P.hm(f["jun12"]["fajr"])} met 12°. Isha valt die avond om {P.hm(f["jun"]["isha"])} met 17° en om {P.hm(f["jun12"]["isha"])} met 12°. Kies hierboven de methode die jouw moskee gebruikt.</p>
</div></section>
<section class="section" aria-labelledby="h-vasten"><div class="container narrow">
<h2 id="h-vasten">Hoe lang vast je in {n}?</h2>
<div class="pt-table-wrap"><table class="pt-table pt-info"><thead><tr><th scope="col">Dag</th><th scope="col">Fajr (einde sahur)</th><th scope="col">Maghrib (iftar)</th><th scope="col">Vastenduur</th></tr></thead><tbody>
<tr><th scope="row">1e Ramadan, {short(RAM_START)} 2027</th><td>{P.hm(f["r1"]["fajr"])}</td><td>{P.hm(f["r1"]["maghrib"])}</td><td>{r1len}</td></tr>
<tr><th scope="row">Laatste vastendag, {short(RAM_START + dt.timedelta(days=RAM_DAYS-1))} 2027</th><td>{P.hm(f["rl"]["fajr"])}</td><td>{P.hm(f["rl"]["maghrib"])}</td><td>{rllen}</td></tr>
<tr><th scope="row">Kortste dag, 21 dec 2026</th><td>{P.hm(f["dec"]["fajr"])}</td><td>{P.hm(f["dec"]["maghrib"])}</td><td>{declen}</td></tr>
<tr><th scope="row">Langste dag, 21 jun 2027</th><td>{P.hm(f["jun"]["fajr"])}</td><td>{P.hm(f["jun"]["maghrib"])}</td><td>{junlen}</td></tr>
</tbody></table></div>
<p class="table-note">Ramadan 2027 begint naar verwachting op maandag 8 februari 2027 (Diyanet-kalender). Moskeeën die de maan zelf willen zien, beginnen soms een dag later. {ram_link}.</p>
</div></section>
<section class="section section-tint" aria-labelledby="h-qibla"><div class="container narrow">
<h2 id="h-qibla">Qibla-richting in {n}</h2>
<div class="pt-qibla"><svg viewBox="0 0 120 120" class="pt-compass" role="img" aria-label="Kompas: Qibla op {f["qibla"]}° vanaf het noorden"><circle cx="60" cy="60" r="54" fill="#fff" stroke="#CCFBF1" stroke-width="6"/><text x="60" y="20" text-anchor="middle" font-size="12" font-weight="700" fill="#134E4A">N</text><text x="104" y="64" text-anchor="middle" font-size="11" fill="#64748B">O</text><text x="60" y="110" text-anchor="middle" font-size="11" fill="#64748B">Z</text><text x="16" y="64" text-anchor="middle" font-size="11" fill="#64748B">W</text><g transform="rotate({f["qibla"]} 60 60)"><path d="M60 22 L67 60 L60 54 L53 60 Z" fill="#F4B900"/><path d="M60 98 L67 60 L60 66 L53 60 Z" fill="#CBD5E1"/></g><circle cx="60" cy="60" r="5" fill="#134E4A"/></svg><div class="pt-qibla-num"><b>{f["qibla"]}°</b><span>vanaf het noorden</span></div></div>
<p>De Qibla ligt vanuit {n} op <strong>{f["qibla"]}° vanaf het noorden</strong>, met de klok mee: ongeveer zuidoost. De Kaaba in Mekka ligt hemelsbreed {f["mecca_nl"]} km verderop. Leg je telefoon plat met het kompas aan en draai tot de pijl op {f["qibla"]}° staat.</p>
</div></section>
<section class="section" aria-labelledby="h-methode"><div class="container narrow">
<h2 id="h-methode">Welke rekenmethode volgt jouw moskee in {n}?</h2>
<p>Moskeeën in {n} gebruiken niet allemaal dezelfde berekening. Turkse moskeeën volgen vaak de tijden van Diyanet (Fajr 18°, Isha 17°, met kleine veiligheidsmarges). Veel Marokkaanse en andere moskeeën in Nederland publiceren hun rooster via Mawaqit, soms met 12° of 15°, of met een vaste tijd voor Isha in de zomer. Een verschil van 5 tot 30 minuten met je moskee is daarom normaal.</p>
<p>Zoek je eigen moskee in {n} op <a href="https://mawaqit.net/" rel="nofollow noopener" target="_blank">mawaqit.net</a> en kies hierboven de hoek die het dichtst in de buurt komt. Voor gezamenlijk gebed geldt altijd het rooster van je moskee.</p>
<h3>Namaz vakitleri {n}</h3>
<p lang="tr">{n} için bugünkü namaz vakitleri yukarıdaki tabloda: imsak (Fajr), güneş, öğle, ikindi, akşam ve yatsı. Diyanet ile aynı açılar için "18° / 17°" seçeneğini kullanın.</p>
<h3>Prayer times {n}</h3>
<p lang="en">Today's prayer times for {n} are in the table above, from Fajr to Isha, with a monthly timetable you can print. Pick the calculation method your local mosque uses.</p>
</div></section>
<section class="section section-tint" aria-labelledby="h-nabij"><div class="container narrow">
<h2 id="h-nabij">Gebedstijden in de buurt van {n}</h2>
<p>Dichtbij {n}: {near_links}. Alle steden staan op de pagina <a href="/nl/gebedstijden/">gebedstijden Nederland</a>.</p>
<p class="table-note">Bron en methode: berekend met het algoritme van PrayTimes.org voor de coördinaten van {n}, tijdzone Europe/Amsterdam (zomer- en wintertijd), afgerond op de minuut. Laatst bijgewerkt: {UPDATED}.</p>
</div></section>'''
    faqs = [
        (f'Hoe laat is Fajr in {n}?', f'Fajr valt in {n} in de winter rond {P.hm(f["dec"]["fajr"])} (21 december) en in de zomer rond {P.hm(f["jun"]["fajr"])} (21 juni), berekend met 18°. De tijd van vandaag staat bovenaan deze pagina en wordt elke dag automatisch bijgewerkt.'),
        (f'Waarom verschillen deze gebedstijden van mijn moskee in {n}?', f'Moskeeën gebruiken verschillende hoeken voor Fajr en Isha (18°, 15° of 12°) en soms vaste marges. Kies op deze pagina de methode van je moskee. Voor het gezamenlijk gebed volg je altijd het rooster van je eigen moskee.'),
        (f'Hoe laat is Isha in {n} in de zomer?', f'Rond eind juni valt Isha in {n} rond {P.hm(f["jun"]["isha"])} met 17°, en rond {P.hm(f["jun12"]["isha"])} met 12°. ' + (f'Omdat de zon {noisha} niet 17° zakt, gebruikt deze pagina dan de hoek-gebaseerde regel.' if noisha else '')),
        (f'Wanneer begint de Ramadan 2027 in {n}?', f'Volgens de Diyanet-kalender is de eerste vastendag maandag 8 februari 2027. In {n} eindigt de sahur die dag om {P.hm(f["r1"]["fajr"])} en is de iftar om {P.hm(f["r1"]["maghrib"])}. Moskeeën die de maan zelf willen zien, kunnen een dag later beginnen.'),
        (f'Wat is de Qibla-richting in {n}?', f'De Qibla ligt vanuit {n} op {f["qibla"]}° vanaf het noorden (zuidoost). De afstand tot de Kaaba in Mekka is ongeveer {f["mecca_nl"]} km.'),
    ]
    crumbs = [('Home', '/'), ('Gebedstijden Nederland', '/nl/gebedstijden/'), (f'Gebedstijden {n}', f'/nl/gebedstijden/{slug}/')]
    built.append(page(f'/nl/gebedstijden/{slug}/', title, desc, h1, body, crumbs, faqs))

# ---------- hub ----------
rows = ''
for slug, (n, lat, lon, vol, prov) in sorted(CITIES.items(), key=lambda x: x[1][0]):
    t = P.times(BUILD, lat, lon)
    rows += f'<tr data-lat="{lat}" data-lon="{lon}"><th scope="row"><a href="/nl/gebedstijden/{slug}/">{n}</a></th>' + ''.join(f'<td data-k="{k}">{P.hm(t[k])}</td>' for k in KEYS) + '</tr>'
ams = city_facts('amsterdam'); maa = None
h1 = f'''<h1>Gebedstijden Nederland vandaag</h1>
<p class="pt-answer"><strong>De gebedstijden verschillen in Nederland per stad tot ongeveer 10 minuten.</strong> In het oosten (Enschede) begint elk gebed eerder dan in het westen (Den Haag), omdat de zon daar eerder opkomt. Kies hieronder je stad voor de tijden van vandaag, het maandrooster en de Ramadan-tijden.</p>
<div class="pt-card pt-hub">
<div class="pt-controls">{method_select()}</div>
<p><strong>Vandaag, <span class="pt-date">{nl_date(BUILD, True)}</span></strong></p>
<div class="pt-table-wrap"><table class="pt-table"><thead><tr><th scope="col">Stad</th>{''.join(f'<th scope="col" class="pt-h-{k}">{LABEL[k]}</th>' for k in KEYS)}</tr></thead><tbody>{rows}</tbody></table></div>
</div>'''
body = f'''
<section class="section section-tint" aria-labelledby="h-methodes"><div class="container narrow">
<h2 id="h-methodes">Rekenmethodes voor gebedstijden in Nederland</h2>
<p>Dhuhr, Asr en Maghrib liggen vast door de stand van de zon. Fajr en Isha hangen af van de hoek die je kiest, en in Nederland is dat verschil groot omdat het hier in de zomer nooit helemaal donker wordt.</p>
<div class="pt-table-wrap"><table class="pt-table pt-info"><thead><tr><th scope="col">Methode</th><th scope="col">Fajr</th><th scope="col">Isha</th><th scope="col">Wie gebruikt het</th></tr></thead><tbody>
<tr><th scope="row">18° / 17°</th><td>18°</td><td>17°</td><td>Muslim World League; dezelfde hoeken als Diyanet (Turkse moskeeën)</td></tr>
<tr><th scope="row">15° / 15°</th><td>15°</td><td>15°</td><td>ISNA (Noord-Amerika), soms gebruikt in Europa</td></tr>
<tr><th scope="row">12° / 12°</th><td>12°</td><td>12°</td><td>UOIF (Frankrijk); veel Europese moskeeën in de zomer</td></tr>
</tbody></table></div>
<p>Als de zon in de zomer niet diep genoeg zakt, gebruikt deze site de hoek-gebaseerde regel: Fajr en Isha liggen dan op een vast deel van de nacht. In Amsterdam bestaat Isha op 17° in 2027 {range_txt(ams["no_isha"])} niet.</p>
</div></section>
<section class="section" aria-labelledby="h-steden"><div class="container narrow">
<h2 id="h-steden">Alle steden</h2>
<ul class="pt-links">{''.join(f'<li><a href="/nl/gebedstijden/{s}/">Gebedstijden {c[0]}</a></li>' for s, c in sorted(CITIES.items(), key=lambda x: x[1][0]))}</ul>
<p>Op zoek naar de vastentijden? Zie <a href="/nl/ramadan/">Ramadan 2027 in Nederland</a>, <a href="/nl/suikerfeest/">Suikerfeest 2027</a> en <a href="/nl/offerfeest/">Offerfeest 2027</a>.</p>
<p class="table-note">Berekend met het PrayTimes.org-algoritme voor elke stad, tijdzone Europe/Amsterdam. Laatst bijgewerkt: {UPDATED}.</p>
</div></section>'''
faqs = [
    ('Zijn de gebedstijden overal in Nederland hetzelfde?', 'Nee. Tussen Enschede in het oosten en Den Haag in het westen zit ongeveer 10 minuten verschil, omdat de zon in het oosten eerder opkomt en ondergaat. Gebruik daarom altijd de tijden van je eigen stad.'),
    ('Welke rekenmethode is de juiste in Nederland?', 'Er is geen enkele officiële methode. Turkse moskeeën volgen meestal Diyanet (18° en 17°), andere moskeeën gebruiken vaak 12° of 15°. Kies de methode van je eigen moskee; de keuze wordt op deze site onthouden.'),
    ('Waarom is Isha in de zomer zo laat?', 'Rond juni wordt het in Nederland niet helemaal donker. De zon zakt dan niet 17° of 18° onder de horizon, waardoor Isha op die hoek niet bestaat. Daarom gebruiken roosters een vervangende regel of een kleinere hoek.'),
    ('Kan ik het rooster printen?', 'Ja. Open de pagina van je stad, kies de maand en klik op "Print of bewaar als PDF".'),
]
built.append(page('/nl/gebedstijden/', 'Gebedstijden Nederland vandaag: alle steden | QuranlyHub',
    'Gebedstijden van vandaag voor 24 Nederlandse steden, van Amsterdam tot Enschede. Met maandrooster, keuze uit 3 rekenmethodes en Ramadan-tijden 2027.',
    h1, body, [('Home', '/'), ('Gebedstijden Nederland', '/nl/gebedstijden/')], faqs))

# ---------- Ramadan hub ----------
rrows = ''
for slug, c in sorted(CITIES.items(), key=lambda x: x[1][0]):
    a = P.times(RAM_START, c[1], c[2]); b = P.times(RAM_START + dt.timedelta(days=RAM_DAYS - 1), c[1], c[2])
    link = f'<a href="/nl/ramadan/{slug}/">{c[0]}</a>' if slug in RAMADAN_CITIES else f'<a href="/nl/gebedstijden/{slug}/">{c[0]}</a>'
    rrows += f'<tr><th scope="row">{link}</th><td>{P.hm(a["fajr"])}</td><td>{P.hm(a["maghrib"])}</td><td>{dur(a["fajr"], a["maghrib"])[0].replace(" uur en ", " u ").replace(" minuten", " min")}</td><td>{P.hm(b["fajr"])}</td><td>{P.hm(b["maghrib"])}</td><td>{dur(b["fajr"], b["maghrib"])[0].replace(" uur en ", " u ").replace(" minuten", " min")}</td></tr>'
a = P.times(RAM_START, 52.3676, 4.9041); b = P.times(RAM_START + dt.timedelta(days=RAM_DAYS - 1), 52.3676, 4.9041)
h1 = f'''<h1>Ramadan 2027 in Nederland: begin, einde en vastentijden</h1>
<p class="pt-answer"><strong>Ramadan 2027 begint in Nederland naar verwachting op maandag 8 februari 2027 en de laatste vastendag is maandag 8 maart.</strong> Het Suikerfeest valt dan op dinsdag 9 maart 2027. In Amsterdam vast je op de eerste dag {dur(a["fajr"], a["maghrib"])[0]} en op de laatste dag {dur(b["fajr"], b["maghrib"])[0]}.</p>'''
body = f'''
<section class="section section-tint" aria-labelledby="h-data"><div class="container narrow">
<h2 id="h-data">Belangrijke data Ramadan 2027</h2>
<div class="pt-table-wrap"><table class="pt-table pt-info pt-keyval"><tbody>
<tr><th scope="row">Eerste vastendag</th><td>maandag 8 februari 2027 (verwacht)</td></tr>
<tr><th scope="row">Laatste vastendag</th><td>maandag 8 maart 2027 (29 dagen)</td></tr>
<tr><th scope="row">Suikerfeest (Eid al-Fitr)</th><td>dinsdag 9 maart 2027</td></tr>
</tbody></table></div>
<p>Deze data volgen de kalender van Diyanet, die veel Turkse moskeeën in Nederland gebruiken. Moskeeën die wachten op het zien van de maan, kunnen een dag later beginnen of eindigen. Kijk voor de definitieve datum bij je eigen moskee.</p>
</div></section>
<section class="section" aria-labelledby="h-steden"><div class="container narrow">
<h2 id="h-steden">Sahur en iftar per stad: eerste en laatste dag</h2>
<div class="pt-table-wrap"><table class="pt-table"><thead><tr><th scope="col">Stad</th><th scope="col">Sahur 8 feb</th><th scope="col">Iftar 8 feb</th><th scope="col">Vasten</th><th scope="col">Sahur 8 mrt</th><th scope="col">Iftar 8 mrt</th><th scope="col">Vasten</th></tr></thead><tbody>{rrows}</tbody></table></div>
<p class="table-note">Einde sahur = Fajr op 18°, iftar = Maghrib (zonsondergang). Veel moskeeën zetten imsak 5 tot 10 minuten vóór Fajr; dat kun je op de stadspagina instellen. Laatst bijgewerkt: {UPDATED}.</p>
</div></section>
<section class="section section-tint" aria-labelledby="h-kort"><div class="container narrow">
<h2 id="h-kort">Waarom de vastendagen in 2027 korter zijn dan in de zomer</h2>
<p>Ramadan schuift elk jaar ongeveer 11 dagen naar voren, omdat de islamitische kalender de maan volgt. In 2027 valt de hele maand in februari en begin maart, dus zijn de dagen in Nederland kort: van ongeveer 11,5 uur vasten op de eerste dag tot ruim 13 uur op de laatste dag. In de zomer kan dat in Nederland oplopen tot meer dan 18 uur.</p>
<p>Wil je deze Ramadan samen met je kinderen aan de Koran werken? Een vast doel per dag, zoals één bladzijde lezen met Tajweed, is goed haalbaar in 29 dagen.</p>
</div></section>'''
faqs = [
    ('Wanneer begint de Ramadan 2027 in Nederland?', 'Naar verwachting op maandag 8 februari 2027, volgens de kalender van Diyanet. Moskeeën die de maan zelf willen zien, kunnen een dag later beginnen.'),
    ('Wanneer is het Suikerfeest 2027?', 'Het Suikerfeest (Eid al-Fitr) valt naar verwachting op dinsdag 9 maart 2027.'),
    ('Hoe lang vasten we in Nederland tijdens Ramadan 2027?', f'Ongeveer 11,5 uur op de eerste dag en ruim 13 uur op de laatste dag. In Amsterdam is dat {dur(a["fajr"], a["maghrib"])[0]} op 8 februari en {dur(b["fajr"], b["maghrib"])[0]} op 8 maart.'),
    ('Wat is het verschil tussen imsak en Fajr?', 'Fajr is het begin van de dageraad en het einde van de sahur. Imsak is een veiligheidsmarge van meestal 5 tot 10 minuten vóór Fajr, die veel roosters aanhouden.'),
]
built.append(page('/nl/ramadan/', 'Ramadan 2027 in Nederland: begin, einde en vastentijden',
    'Ramadan 2027 begint in Nederland naar verwachting op 8 februari. Bekijk sahur- en iftartijden per stad, de vastenduur en de datum van het Suikerfeest.',
    h1, body, [('Home', '/'), ('Gebedstijden Nederland', '/nl/gebedstijden/'), ('Ramadan 2027', '/nl/ramadan/')], faqs))

# ---------- Ramadan city pages ----------
for slug in RAMADAN_CITIES:
    n, lat, lon, vol, prov = CITIES[slug]
    rows = ''; longest = None
    for i in range(RAM_DAYS):
        d = RAM_START + dt.timedelta(days=i); t = P.times(d, lat, lon); txt, mins = dur(t['fajr'], t['maghrib'])
        rows += f'<tr><td>{i+1}</td><th scope="row">{short(d)}</th><td>{P.hm(t["fajr"])}</td><td>{P.hm(t["fajr"])}</td><td>{P.hm(t["maghrib"])}</td><td>{P.hm(t["isha"])}</td><td>{mins//60} u {mins%60:02d}</td></tr>'
    a = P.times(RAM_START, lat, lon); b = P.times(RAM_START + dt.timedelta(days=RAM_DAYS - 1), lat, lon)
    title = f'Ramadan 2027 {n}: sahur- en iftartijden | QuranlyHub'
    if len(title) > 60: title = f'Ramadan 2027 {n}: sahur- en iftartijden'
    desc = f'Ramadan 2027 in {n}: volledig rooster van 8 februari tot 8 maart met sahur, iftar en vastenduur per dag. Eerste iftar om {P.hm(a["maghrib"])}. Printbaar.'
    h1 = f'''<h1>Ramadan 2027 in {n}: sahur- en iftartijden</h1>
<p class="pt-answer"><strong>Op de eerste vastendag, maandag 8 februari 2027, eindigt de sahur in {n} om {P.hm(a["fajr"])} en is de iftar om {P.hm(a["maghrib"])}.</strong> Op de laatste dag, 8 maart, is dat {P.hm(b["fajr"])} en {P.hm(b["maghrib"])}. De vastendag groeit in deze maand van {dur(a["fajr"], a["maghrib"])[0]} naar {dur(b["fajr"], b["maghrib"])[0]}.</p>
<div class="pt-card pt-ramadan" data-lat="{lat}" data-lon="{lon}" data-start="{RAM_START.isoformat()}" data-days="{RAM_DAYS}">
<div class="pt-controls">{method_select()}<label>Imsak<select class="pt-imsak"><option value="0">gelijk aan Fajr</option><option value="5">5 min vóór Fajr</option><option value="10">10 min vóór Fajr</option></select></label><button type="button" class="pt-btn pt-print">Print of bewaar als PDF</button></div>
<h2 id="h-rooster">Ramadan-rooster {n} 2027</h2>
<div class="pt-table-wrap"><table class="pt-table"><thead><tr><th scope="col">Dag</th><th scope="col">Datum</th><th scope="col">Einde sahur</th><th scope="col">Fajr</th><th scope="col">Iftar (Maghrib)</th><th scope="col">Isha</th><th scope="col">Vasten</th></tr></thead><tbody class="pt-ram-body">{rows}</tbody></table></div>
</div>'''
    body = f'''
<section class="section section-tint" aria-labelledby="h-info"><div class="container narrow">
<h2 id="h-info">Goed om te weten over Ramadan in {n}</h2>
<ul>
<li>Ramadan 2027 begint naar verwachting op maandag 8 februari (Diyanet-kalender). Moskeeën die wachten op het zien van de maan, kunnen een dag later beginnen. Het <a href="/nl/suikerfeest/">Suikerfeest</a> valt dan op dinsdag 9 maart.</li>
<li>De tijden zijn berekend voor {n} met 18° voor Fajr. Gebruikt jouw moskee 12° of 15°, kies dat dan hierboven: de sahur eindigt dan later.</li>
<li>Taraweeh begint na Isha, dus rond {P.hm(a["isha"])} aan het begin en {P.hm(b["isha"])} aan het einde van de maand (17°).</li>
</ul>
<p>Dagelijkse gebedstijden voor de rest van het jaar: <a href="/nl/gebedstijden/{slug}/">gebedstijden {n}</a>. Andere steden: <a href="/nl/ramadan/">Ramadan 2027 in Nederland</a>.</p>
<p class="table-note">Berekend met het PrayTimes.org-algoritme voor {n} ({lat:.2f}° N, {lon:.2f}° O), tijdzone Europe/Amsterdam. Laatst bijgewerkt: {UPDATED}.</p>
</div></section>'''
    faqs = [
        (f'Hoe laat is de iftar in {n} op de eerste dag van Ramadan 2027?', f'Op maandag 8 februari 2027 is de iftar in {n} om {P.hm(a["maghrib"])}, bij zonsondergang.'),
        (f'Hoe laat stop ik met eten (sahur) in {n}?', f'Op 8 februari 2027 eindigt de sahur in {n} om {P.hm(a["fajr"])} (Fajr op 18°). Veel moskeeën houden 5 tot 10 minuten eerder aan als imsak; stel dat hierboven in.'),
        (f'Hoe lang vasten we in {n} in 2027?', f'Van {dur(a["fajr"], a["maghrib"])[0]} op de eerste dag tot {dur(b["fajr"], b["maghrib"])[0]} op de laatste dag.'),
    ]
    built.append(page(f'/nl/ramadan/{slug}/', title, desc, h1, body,
        [('Home', '/'), ('Gebedstijden Nederland', '/nl/gebedstijden/'), ('Ramadan 2027', '/nl/ramadan/'), (f'Ramadan {n}', f'/nl/ramadan/{slug}/')], faqs))

# ---------- Eid pages ----------
def eid_page(slug, name, arab, date, arefe, title, desc, extra, faqs):
    rows = ''
    for s, c in sorted(CITIES.items(), key=lambda x: x[1][0]):
        t = P.times(date, c[1], c[2])
        rows += f'<tr><th scope="row"><a href="/nl/gebedstijden/{s}/">{c[0]}</a></th><td>{P.hm(t["fajr"])}</td><td>{P.hm(t["sunrise"])}</td><td>{P.hm(t["dhuhr"])}</td></tr>'
    ta = P.times(date, 52.3676, 4.9041)
    h1 = f'''<h1>{name} 2027 in Nederland: datum en tijden</h1>
<p class="pt-answer"><strong>{name} ({arab}) valt in 2027 naar verwachting op {nl_date(date, True)}.</strong> De dag ervoor, {nl_date(arefe, True)}, is Arafa. Het feestgebed begint meestal 20 tot 45 minuten na zonsopkomst; in Amsterdam komt de zon die dag op om {P.hm(ta["sunrise"])}.</p>'''
    body = f'''
<section class="section section-tint" aria-labelledby="h-tijden"><div class="container narrow">
<h2 id="h-tijden">Zonsopkomst op {name} 2027 per stad</h2>
<p>Het Eid-gebed mag pas beginnen als de zon een stukje boven de horizon staat. Moskeeën maken hun precieze tijd vlak van tevoren bekend; deze tabel helpt je plannen.</p>
<div class="pt-table-wrap"><table class="pt-table"><thead><tr><th scope="col">Stad</th><th scope="col">Fajr</th><th scope="col">Zonsopkomst</th><th scope="col">Dhuhr</th></tr></thead><tbody>{rows}</tbody></table></div>
</div></section>
<section class="section" aria-labelledby="h-meer"><div class="container narrow">
{extra}
<p class="table-note">Datum volgens de kalender van Diyanet; moskeeën die de maan zelf willen zien, kunnen een dag verschillen. Tijden berekend met het PrayTimes.org-algoritme, tijdzone Europe/Amsterdam. Laatst bijgewerkt: {UPDATED}.</p>
</div></section>'''
    return page(f'/nl/{slug}/', title, desc, h1, body, [('Home', '/'), ('Gebedstijden Nederland', '/nl/gebedstijden/'), (f'{name} 2027', f'/nl/{slug}/')], faqs)
built.append(eid_page('suikerfeest', 'Suikerfeest', 'Eid al-Fitr', EID_FITR, dt.date(2027, 3, 8),
    'Suikerfeest 2027: datum en Eid-gebed in Nederland',
    'Suikerfeest 2027 valt naar verwachting op dinsdag 9 maart. Bekijk de zonsopkomst per stad voor het Eid-gebed en wat je vóór het gebed regelt.',
    '<h2 id="h-meer">Wat je vóór het Suikerfeestgebed regelt</h2><ul><li><strong>Zakat al-Fitr</strong> betaal je vóór het Eid-gebed, voor jezelf en iedereen voor wie je zorgt. Vraag het bedrag voor 2027 na bij je moskee.</li><li>Het is sunnah om vóór het gebed iets zoets te eten, bijvoorbeeld een oneven aantal dadels.</li><li>Na het Suikerfeest kun je zes dagen vasten in Shawwal.</li></ul><p>Terug naar <a href="/nl/ramadan/">Ramadan 2027 in Nederland</a>.</p>',
    [('Wanneer is het Suikerfeest 2027?', 'Naar verwachting op dinsdag 9 maart 2027, volgens de kalender van Diyanet. Moskeeën die de maan zelf willen zien, kunnen een dag later vieren.'),
     ('Hoe laat is het Suikerfeestgebed?', 'Meestal 20 tot 45 minuten na zonsopkomst. In Amsterdam komt de zon op 9 maart 2027 op om ' + P.hm(P.times(EID_FITR, 52.3676, 4.9041)['sunrise']) + '. Je moskee maakt de precieze tijd bekend.'),
     ('Wanneer betaal ik Zakat al-Fitr?', 'Vóór het Eid-gebed op de ochtend van het Suikerfeest; veel moskeeën zamelen het al in de laatste dagen van Ramadan in.')]))
built.append(eid_page('offerfeest', 'Offerfeest', 'Eid al-Adha', EID_ADHA, dt.date(2027, 5, 15),
    'Offerfeest 2027: datum en Eid-gebed in Nederland',
    'Offerfeest 2027 valt naar verwachting op zondag 16 mei. Bekijk de zonsopkomst per stad voor het Eid-gebed, de dag van Arafa en de offerdagen.',
    '<h2 id="h-meer">Dag van Arafa en de offerdagen</h2><ul><li>Zaterdag 15 mei 2027 is de dag van Arafa. Vasten op deze dag is sunnah voor wie niet op Hadj is.</li><li>Het offer (qurbani) mag vanaf na het Eid-gebed op 16 mei tot en met de derde dag daarna.</li><li>In Nederland mag je niet zelf thuis slachten; regel je offer via een erkende slachterij of een organisatie.</li></ul>',
    [('Wanneer is het Offerfeest 2027?', 'Naar verwachting op zondag 16 mei 2027, met de dag van Arafa op zaterdag 15 mei, volgens de kalender van Diyanet.'),
     ('Hoe laat is het Offerfeestgebed?', 'Meestal 20 tot 45 minuten na zonsopkomst. In Amsterdam komt de zon op 16 mei 2027 op om ' + P.hm(P.times(EID_ADHA, 52.3676, 4.9041)['sunrise']) + '. Je moskee maakt de precieze tijd bekend.')]))

json.dump(built, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'built.json'), 'w'), indent=1)
print(len(built), 'pages')
