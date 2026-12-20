#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the 8 dedicated country pages + a country hub, using the Australia page as the shell.

Usage: build_country_pages.py SITE_ROOT
Idempotent: pages are rewritten; sitemap/llms.txt/footer links are added once.
"""
import sys, os, re, json, html, subprocess, datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from country_content import COUNTRIES

SITE = sys.argv[1] if len(sys.argv) > 1 else "."
ORIGIN = "https://www.quranlyhub.org"
TODAY = "2026-12-19"
PK = ZoneInfo("Asia/Karachi")
WA_BASE = "https://wa.me/923439486140?text="

au = open(os.path.join(SITE, "online-quran-classes-australia/index.html"), encoding="utf-8").read()
HEAD_TOP = au[:au.index('<script type="application/ld+json">')]
BODY_PRE = au[au.index("</head>"):au.index('<nav class="breadcrumbs"')]
TAIL = au[au.index("</main>"):]
WA_ICON = re.search(r'<svg class="icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17\.472[^"]*"/></svg>', au).group(0)
CHEV = '<svg class="icon faq-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"/></svg>'
ARROW = '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>'

def wa_url(place):
    import urllib.parse
    return WA_BASE + urllib.parse.quote(f"Assalamu alaikum, I want to book a free Quran trial class in {place}.", safe="")

AU_WA = wa_url("Australia")
assert AU_WA in au, "WhatsApp URL pattern changed"

def esc(s): return html.escape(s, quote=True)
def strip_tags(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()

def fmt_clock(dt):
    h = dt.hour % 12 or 12
    ap = "am" if dt.hour < 12 else "pm"
    return f"{h}:{dt.minute:02d} {ap}"

def convert(zone, h, m, month, day):
    z = ZoneInfo(zone)
    dt = datetime.datetime(2027, month, day, h, m, tzinfo=z)
    pk = dt.astimezone(PK)
    off_local = dt.utcoffset().total_seconds() / 3600
    gap = 5 - off_local
    label = fmt_clock(pk)
    delta = (pk.date() - dt.date()).days
    if delta == 1: label += " (next day)"
    elif delta == -1: label += " (previous day)"
    return label, gap, off_local

def last_sunday(y, m):
    d = datetime.date(y, m + 1, 1) - datetime.timedelta(days=1) if m < 12 else datetime.date(y, 12, 31)
    while d.weekday() != 6: d -= datetime.timedelta(days=1)
    return d

def gap_text(g):
    g = float(g)
    return (str(int(g)) if g == int(g) else str(g)) + " hours"

# --- daylight via the site's own prayer engine -------------------------------------------
CITY = {"singapore": (1.3521, 103.8198, 8, 8), "netherlands": (52.3676, 4.9041, 1, 2), "ireland": (53.3498, -6.2603, 0, 1),
        "germany": (52.52, 13.405, 1, 2), "france": (48.8566, 2.3522, 1, 2), "italy": (41.9028, 12.4964, 1, 2),
        "norway": (59.9139, 10.7522, 1, 2), "belgium": (50.8503, 4.3517, 1, 2)}
JS = r"""
const E=require(process.argv[1]);const C=JSON.parse(process.argv[2]);
const f=h=>{h=((h%24)+24)%24;let m=Math.round(h*60);return String(Math.floor(m/60)%24).padStart(2,'0')+':'+String(m%60).padStart(2,'0')};
const o={};
for(const k in C){const [la,lo,w,s]=C[k];o[k]={};
 for(const [n,y,m,d,tz] of [['jun',2027,6,21,s],['dec',2027,12,21,w]]){
  const r=E.compute(y,m,d,la,lo,tz,{method:'mwl',asr:'standard',hl:'angle'});
  o[k][n]={fajr:f(r.fajr),sunrise:f(r.sunrise),maghrib:f(r.maghrib),isha:f(r.isha),day:+(((r.maghrib-r.sunrise)+24)%24).toFixed(1)};
 }}
console.log(JSON.stringify(o));
"""
engine = os.path.abspath(os.path.join(SITE, "prayer-times/assets/prayer-times.js"))
DAY = json.loads(subprocess.check_output(["node", "-e", JS, engine, json.dumps(CITY)]).decode())

def table(label, head, rows, first_th=True):
    h = "".join(f'<th scope="col">{c}</th>' for c in head)
    b = ""
    for r in rows:
        cells = "".join((f'<th scope="row">{c}</th>' if (i == 0 and first_th) else f"<td>{c}</td>") for i, c in enumerate(r))
        b += f"<tr>{cells}</tr>"
    return f'<div class="table-wrap"><table aria-label="{esc(label)}">\n        <thead><tr>{h}</tr></thead>\n        <tbody>{b}</tbody>\n      </table></div>'

RATES = {"SGD": 0.885, "EUR": 0.582, "NOK": 6.72}   # AUD -> local, approximate mid-market (OFX cross rates, read 20 Dec 2026)
STEP = {"SGD": 5, "EUR": 1, "NOK": 5}
SYM = {"SGD": "SGD ", "EUR": "\u20ac", "NOK": "NOK "}
RATE_DATE = "20 December 2026"
def conv(aud, cur):
    v = aud * RATES[cur]; st = STEP[cur]
    return SYM[cur] + f"{int(round(v / st) * st):,}"
PRICE_ROWS = [("Noorani Qaida, Tajweed, Islamic Studies", "AUD 50", "16 a month (four a week)"), ("Hifz (memorisation)", "AUD 60", "16 a month"),
              ("Tafseer", "AUD 80", "12 a month (three a week)"), ("Quranic Arabic", "AUD 90", "16 a month")]

def build(c):
    name = c["name"]; key = c["key"]
    path = f"/online-quran-classes-{key}/"
    url = ORIGIN + path
    waurl = wa_url(name.replace("the ", "") if key == "netherlands" else name)
    waurl = wa_url("the Netherlands" if key == "netherlands" else name)
    z = c["zone"]
    # time table
    rows = []
    for label, h, m in c["slots"]:
        w, gw, ow = convert(z, h, m, 1, 15)
        s, gs, os_ = convert(z, h, m, 7, 15)
        rows.append((label, w, s))
    gw = convert(z, 12, 0, 1, 15)[1]; gs = convert(z, 12, 0, 7, 15)[1]
    if gw < 0:
        gap_line = f"{gap_text(abs(gw))} with {c['city']} ahead of Pakistan, all year"
    elif gw == gs:
        gap_line = f"{gap_text(gw)}, all year"
    else:
        gap_line = f"{gap_text(gw)} in winter, {gap_text(gs)} in summer"
    tz_table = table(f"{c['city']} lesson times against Pakistan time", ("Lesson time in " + c["city"], "In Pakistan, in winter (January)", "In Pakistan, in summer (July)"), rows)
    if key == "singapore":
        tz_table = table("Singapore lesson times against Pakistan time", ("Lesson time in Singapore", "In Pakistan (all year)"), [(r[0], r[1]) for r in rows])
    dst = ""
    if key != "singapore":
        a, b = last_sunday(2027, 3), last_sunday(2027, 10)
        dst = f"In 2027 the clocks go forward on Sunday {a.day} March and back on Sunday {b.day} October."
    d = DAY[key]
    dl_rows = [
        ("21 June", d["jun"]["sunrise"], d["jun"]["fajr"], d["jun"]["maghrib"], d["jun"]["isha"], f'{d["jun"]["day"]:.1f} h'),
        ("21 December", d["dec"]["sunrise"], d["dec"]["fajr"], d["dec"]["maghrib"], d["dec"]["isha"], f'{d["dec"]["day"]:.1f} h')]
    dl_table = table(f"{c['city']} daylight and prayer-time estimates", ("Date (2027)", "Sunrise", "Fajr", "Maghrib", "Isha", "Daylight"), dl_rows)
    lb = c["lb"]
    lb_html = ""
    if lb:
        terms = ", ".join(f"<em>{t}</em>" for t in lb["terms"])
        sent = f'<p lang="{lb["code"]}">{lb["sentence"]}</p>' if lb["sentence"] else ""
        lb_html = f'''
  <section class="section" aria-labelledby="h-lang">
    <div class="container narrow">
      <h2 id="h-lang">{lb["label"]}: {lb["head"]}</h2>
      <p>Search terms people in {name} use for this include {terms}.</p>
      {sent}

    </div>
  </section>
'''
    why = "\n      ".join(f"<p>{p}</p>" for p in c["why"])
    local = "\n      ".join(f"<p>{p}</p>" for p in c["local"])
    compare = table(f"Quran class options in {name}", c["compare_head"], c["compare_rows"])
    PL = {'singapore':'Reference fee: AUD 50 a month for 16 half-hour lessons in Noorani Qaida or Tajweed; a Singapore dollar quote comes on WhatsApp first.','netherlands':'Lessons start from AUD 50 a month (16 half-hour classes); we confirm the euro amount for the Netherlands before you pay anything.','ireland':'Fees start at AUD 50 a month for 16 half-hour lessons; for Ireland we quote in euro, and the first class costs nothing.','germany':'The published starting fee is AUD 50 a month for 16 half-hour lessons; German families receive a euro quote before committing.','france':'Our published list starts at AUD 50 a month for 16 half-hour lessons; for France the euro price is confirmed on WhatsApp, and the trial lesson is free.','italy':'Published fees begin at AUD 50 a month for 16 half-hour lessons; Italian families get a euro quote first, then decide after the free trial.','norway':'Fees start at AUD 50 a month for 16 half-hour lessons; for Norway we quote in kroner, after the free trial class.','belgium':'The published starting fee is AUD 50 a month for 16 half-hour lessons; Belgian families receive a euro quote before any payment.'}
    cur = c["cur"]
    L50 = conv(50, cur)
    glance_fix = [(q, f"About {L50} a month for 16 half-hour lessons (list price AUD 50, converted)" if q == "Fees" else a) for q, a in c["glance"]]
    faq_fix = []
    for q, a in c["faq"]:
        if q.startswith("How much do online Quran classes cost"):
            a = f"About {L50} a month for Noorani Qaida or Tajweed (16 half-hour lessons), converted from AUD 50. Hifz is about {conv(60, cur)}. The first lesson is free."
        faq_fix.append((q, a))
    rows_loc = [(a, b, c_, conv(int(c_.split()[1]), cur)) for a, c_, b in PRICE_ROWS]
    price_tbl = table(f"Indicative fees in {cur}", ("Course", "Lessons", "List price (AUD)", f"About ({cur})"), [(a, b, c_, d) for a, b, c_, d in rows_loc])
    c = dict(c, glance=glance_fix, faq=faq_fix, price_lead=f"About {L50} a month for 16 half-hour lessons in Noorani Qaida, Tajweed or basic Islamic Studies. The first lesson is free.",
             price_extra=f"Indicative {cur} amounts, converted from our AUD list at roughly mid-market rates on {RATE_DATE}. Rates move, so the exact figure is confirmed on WhatsApp before you pay.")
    links = " &middot; ".join(f'<a href="{h}">{t}</a>' for h, t in c["course_links"])
    glance = table(f"Online Quran classes in {name} at a glance", ("Question", "Answer"), [(q, a) for q, a in c["glance"]])
    faq_items = ""
    for i, (q, a) in enumerate(c["faq"], 1):
        openc = " open" if i == 1 else ""
        faq_items += f'''        <div class="faq-item{openc}">
          <button class="faq-q" aria-expanded="{"true" if i == 1 else "false"}" aria-controls="faq-a{i}" id="faq-q{i}"><span>{esc(q)}</span>{CHEV}</button>
          <div class="faq-a" id="faq-a{i}" role="region" aria-labelledby="faq-q{i}"><p>{esc(a)}</p></div>
        </div>
'''
    sources = "; ".join(f'<a href="{u}">{esc(t)}</a>' for t, u in c["sources"])
    others = [x for x in COUNTRIES if x["key"] != key]
    other_links = ", ".join(f'<a href="/online-quran-classes-{x["key"]}/">{x["name"].replace("the Netherlands","the Netherlands")}</a>' for x in others)
    price_h2 = f"How much do online Quran classes cost in {name}?"
    main = f'''<main id="main" class="page-home">
  <section class="hero hero--course">
    <div class="container">
      <div class="hero-inner">
      <div class="hero-copy">
      <p class="eyebrow">Live Quran learning, one lesson at a time</p>
      <h1>{esc(c["h1"])}</h1>
      <p class="lead">{c["lead"]}</p>
      <div class="hero-perks">
        {"".join(f"<span>{p}</span>" for p in c["perks"])}
      </div>
      <div class="cta-row">
        <a class="btn btn-gold" href="{waurl}">
          {WA_ICON}
          Book Your Free Trial Class
        </a>
        <a class="btn btn-ghost" href="#pricing">
          See reference fees
          {ARROW}
        </a>
      </div>
      <p class="hero-note">No card needed to book. The first class is free.</p>
      </div>
      <figure class="hero-media">
        <img src="/images/hero-com-v2.webp" alt="Boy with a headset attending a live online Quran lesson on a laptop, with his teacher on screen" width="930" height="879" fetchpriority="high">
      </figure>
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="h-answer">
    <div class="container narrow">
      <h2 id="h-answer">Online Quran classes in {name}: the short answer</h2>
      <p><strong>{c["answer"]}</strong></p>
      {glance}
    </div>
  </section>

  <section class="section section-tint" aria-labelledby="h-why">
    <div class="container narrow">
      <h2 id="h-why">{c["why_h2"]}</h2>
      {why}
    </div>
  </section>

  <section class="section" aria-labelledby="h-local">
    <div class="container narrow">
      <h2 id="h-local">{c["local_h2"]}</h2>
      {local}
    </div>
  </section>
{lb_html}
  <section class="section section-tint" aria-labelledby="h-times">
    <div class="container narrow">
      <h2 id="h-times">Lesson times: {c["city"]} against Pakistan</h2>
      <p><strong>{c["city"]} runs on {c["clock"]}; Pakistan is on UTC+5 all year. The gap is {gap_line}.</strong> {c["time_extra"]}</p>
      {tz_table}
      <p><span class="table-note">Offsets calculated with the IANA time zone database for 15 January and 15 July 2027. {dst}</span></p>
      <h3>Daylight in {c["city"]}, and what it means for lessons</h3>
      <p>{c["daylight_lead"]}</p>
      {dl_table}
      <p><span class="table-note">Estimates from our own prayer-time engine (Muslim World League angles, standard Asr, night-share rule for high latitudes), rounded to the minute. They are for planning lessons only. For prayer, follow your local masjid timetable. See the <a href="/prayer-times/">prayer times hub</a> for the tool.</span></p>
    </div>
  </section>

  <section class="section" aria-labelledby="h-compare">
    <div class="container narrow">
      <h2 id="h-compare">{c["compare_h2"]}</h2>
      <p>{c["compare_intro"]}</p>
      {compare}
      <p>{c["compare_after"]}</p>
    </div>
  </section>

  <section class="section section-tint" id="pricing" aria-labelledby="h-price">
    <div class="container narrow">
      <h2 id="h-price">{price_h2}</h2>
      <p><strong>{c["price_lead"]}</strong></p>
      <p>{c["price_extra"]}</p>
      {price_tbl}
      <p>The full published list, with Hifz, Tafseer and Quranic Arabic, is on the <a href="/pricing/">pricing page</a>. A second child gets 10% off.</p>
    </div>
  </section>

  <section class="section" aria-labelledby="h-course">
    <div class="container narrow">
      <h2 id="h-course">Where to start: Noorani Qaida, Tajweed or Hifz?</h2>
      <p>{c["course_lead"]}</p>
      <p>{links}</p>
      <p>Not sure which level fits? Message us your age or your child&rsquo;s age and what they can already read. We will place you honestly in the trial lesson. See also <a href="/our-teachers/">our teachers</a>, who hold Ijazah.</p>
    </div>
  </section>

  <section class="section section-tint" aria-labelledby="h-faq">
    <div class="container narrow">
      <h2 id="h-faq">Online Quran classes in {name}: questions parents ask</h2>
      <div class="faq" id="faq">
{faq_items}      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="h-related">
    <div class="container narrow">
      <h2 id="h-related">Also see</h2>
      <p>We teach families in other countries too: {other_links}, <a href="/online-quran-classes-canada/">Canada</a> and <a href="/online-quran-classes-australia/">Australia</a>. See all on the <a href="/online-quran-classes/">country list</a>.</p>
      <p><span class="table-note">Sources: {sources}. Search volumes: Google Ads Keyword Planner, December 2026. Competitor details are from public search results at that date.</span></p>
    </div>
  </section>

  <section class="section section-tint" id="free-trial">
    <div class="container narrow">
      <h2 id="h-trial">Book a free trial class in {name}</h2>
      <p>One 30-minute lesson, a real lesson, no card. Message us your city, your child&rsquo;s age and the days that suit you.</p>
      <div class="cta-row cta-center">
        <a class="btn btn-gold" href="{waurl}">
          {WA_ICON}
          Book Your Free Trial Class
        </a>
      </div>
    </div>
  </section>
'''
    # JSON-LD
    faq_ld = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": c["title"], "description": c["desc"], "inLanguage": c["lang"],
         "dateModified": TODAY, "isPartOf": {"@type": "WebSite", "name": "QuranlyHub", "url": ORIGIN + "/"},
         "breadcrumb": {"@id": url + "#breadcrumb"}, "about": [{"@id": url + "#service"},
            {"@type": "Thing", "name": "Quran", "sameAs": "https://en.wikipedia.org/wiki/Quran"},
            {"@type": "Thing", "name": "Tajweed", "sameAs": "https://en.wikipedia.org/wiki/Tajwid"}]},
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": ORIGIN + "/"},
            {"@type": "ListItem", "position": 2, "name": "Online Quran Classes", "item": ORIGIN + "/online-quran-classes/"},
            {"@type": "ListItem", "position": 3, "name": f"Online Quran Classes in {name}", "item": url}]},
        {"@type": "Service", "@id": url + "#service", "name": f"Online Quran classes in {name}", "serviceType": "Online Quran teaching",
         "provider": {"@type": "EducationalOrganization", "name": "QuranlyHub", "url": ORIGIN + "/"},
         "areaServed": {"@type": "Country", "name": name.replace("the ", "") if key == "netherlands" else name},
         "availableLanguage": ["English", "Urdu"], "description": strip_tags(c["answer"])},
        {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": faq_ld}]}
    head = HEAD_TOP
    head = head.replace('lang="en-AU"', f'lang="{c["lang"]}"')
    head = head.replace("Online Quran Classes in Australia | Quran Lessons Online", esc(c["title"]))
    old_desc = re.search(r'<meta name="description" content="([^"]*)">', head).group(1)
    head = head.replace(old_desc, esc(c["desc"]))
    head = head.replace("/online-quran-classes-australia/", path)
    assert "Australia" not in head and "AUD" not in head, head[:2000]
    pre = BODY_PRE.replace(AU_WA, waurl)
    bc = f'''<nav class="breadcrumbs" aria-label="Breadcrumb">
  <div class="container">
    <a href="/">Home</a><span aria-hidden="true">/</span><a href="/online-quran-classes/">Online Quran Classes</a><span aria-hidden="true">/</span><span aria-current="page">{name[0].upper()+name[1:]}</span>
  </div>
</nav>

'''
    tail = TAIL.replace(AU_WA, waurl)
    page = head + '<script type="application/ld+json">\n' + json.dumps(ld, ensure_ascii=False, indent=2) + "\n</script>\n" + pre + bc + main + tail
    out = os.path.join(SITE, f"online-quran-classes-{key}")
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(page)
    return rows, gw, gs

def build_hub(info):
    path = "/online-quran-classes/"; url = ORIGIN + path
    title = "Online Quran Classes by Country | QuranlyHub"
    desc = "Live one-to-one online Quran classes for Canada, Australia, Singapore, the Netherlands, Ireland, Germany, France, Italy, Norway and Belgium, with time zones."
    rows = []
    for c in COUNTRIES:
        gw, gs = info[c["key"]]
        if gw < 0: gap = f"{gap_text(abs(gw))}, Singapore ahead (all year)"
        else: gap = f"Pakistan ahead by {gap_text(gw)}" if gw == gs else f"Pakistan ahead by {gap_text(gw)} in winter, {gap_text(gs)} in summer"
        rows.append((f'<a href="/online-quran-classes-{c["key"]}/">{c["name"][0].upper()+c["name"][1:]}</a>', c["city"], gap, c["kw_note"].split(": ", 1)[1].rstrip(".")))
    tbl = table("Online Quran classes by country", ("Country", "Reference city", "Time gap to Pakistan", "Local search terms (monthly, Google Ads)"), rows)
    waurl = wa_url("my country")
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc, "inLanguage": "en", "dateModified": TODAY,
         "isPartOf": {"@type": "WebSite", "name": "QuranlyHub", "url": ORIGIN + "/"}, "breadcrumb": {"@id": url + "#breadcrumb"}},
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": ORIGIN + "/"},
            {"@type": "ListItem", "position": 2, "name": "Online Quran Classes", "item": url}]}]}
    head = HEAD_TOP.replace('lang="en-AU"', 'lang="en"').replace("Online Quran Classes in Australia | Quran Lessons Online", title)
    old = re.search(r'<meta name="description" content="([^"]*)">', head).group(1)
    head = head.replace(old, desc).replace("/online-quran-classes-australia/", path)
    cards = "".join(f'<li><a href="/online-quran-classes-{c["key"]}/">Online Quran classes in {c["name"]}</a></li>' for c in COUNTRIES)
    main = f'''<main id="main" class="page-home">
  <section class="hero hero--course">
    <div class="container">
      <div class="hero-inner">
      <div class="hero-copy">
      <p class="eyebrow">Live Quran learning, one lesson at a time</p>
      <h1>Online Quran Classes by Country: Live One-to-One Lessons Worldwide</h1>
      <p class="lead">QuranlyHub teaches the Quran online from Gujranwala, Pakistan, to families in Canada, Australia, Europe and Singapore. Choose your country to see your time zone against Pakistan, local notes and the language lessons are taught in.</p>
      <div class="cta-row">
        <a class="btn btn-gold" href="{waurl}">
          {WA_ICON}
          Book Your Free Trial Class
        </a>
      </div>
      </div>
      <figure class="hero-media">
        <img src="/images/hero-com-v2.webp" alt="Boy with a headset attending a live online Quran lesson on a laptop, with his teacher on screen" width="930" height="879" fetchpriority="high">
      </figure>
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="h-list">
    <div class="container narrow">
      <h2 id="h-list">Where we teach online</h2>
      <p><strong>We teach live, one-to-one Quran classes on Zoom in any country. Lessons are in English or Urdu; the first class is free. The time gap to Pakistan is 3 to 5 hours, so most families use after-school and evening slots.</strong></p>
      {tbl}
      <p><span class="table-note">Gaps computed with the IANA time zone database. Search volumes are Google Ads Keyword Planner averages read in December 2026.</span></p>
      <p>Also: <a href="/online-quran-classes-canada/">Canada</a> and its cities, <a href="/online-quran-classes-australia/">Australia</a>, <a href="/online-quran-classes-london/">London</a>.</p>
      <ul>{cards}</ul>
    </div>
  </section>

  <section class="section" id="pricing">
    <div class="container narrow">
      <h2 id="h-fees">Fees</h2>
      <p>Fees start at AUD 50 a month for 16 half-hour lessons; each country page shows the approximate amount in your local currency (Singapore dollars, euro or Norwegian kroner). See the <a href="/pricing/">pricing page</a> for the full list.</p>
    </div>
  </section>

  <section class="section section-tint" id="free-trial">
    <div class="container narrow">
      <h2 id="h-trial">Book a free trial class</h2>
      <p>One 30-minute lesson, a real lesson, no card. Message us your country, your child&rsquo;s age and the days that suit you.</p>
      <div class="cta-row cta-center">
        <a class="btn btn-gold" href="{waurl}">
          {WA_ICON}
          Book Your Free Trial Class
        </a>
      </div>
    </div>
  </section>
'''
    bc = '''<nav class="breadcrumbs" aria-label="Breadcrumb">
  <div class="container">
    <a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">Online Quran Classes</span>
  </div>
</nav>

'''
    pre = BODY_PRE.replace(AU_WA, waurl); tail = TAIL.replace(AU_WA, waurl)
    page = head + '<script type="application/ld+json">\n' + json.dumps(ld, ensure_ascii=False, indent=2) + "\n</script>\n" + pre + bc + main + tail
    os.makedirs(os.path.join(SITE, "online-quran-classes"), exist_ok=True)
    open(os.path.join(SITE, "online-quran-classes/index.html"), "w", encoding="utf-8").write(page)

def add_sitemap_llms():
    sm = os.path.join(SITE, "sitemap.xml"); s = open(sm, encoding="utf-8").read()
    paths = ["/online-quran-classes/"] + [f"/online-quran-classes-{c['key']}/" for c in COUNTRIES]
    add = ""
    for p in paths:
        if ORIGIN + p + "<" not in s:
            add += f"  <url><loc>{ORIGIN}{p}</loc><lastmod>{TODAY}</lastmod></url>\n"
    if add:
        s = s.replace("</urlset>", add + "</urlset>"); open(sm, "w", encoding="utf-8").write(s)
    ll = os.path.join(SITE, "llms.txt"); t = open(ll, encoding="utf-8").read()
    marker = "- [Online Quran classes in Canada]"
    if "online-quran-classes-singapore" not in t:
        line = "- [Online Quran classes by country](" + ORIGIN + "/online-quran-classes/): " + ", ".join(
            f"[{c['name'][0].upper()+c['name'][1:]}]({ORIGIN}/online-quran-classes-{c['key']}/)" for c in COUNTRIES) + ". Time zones against Pakistan, local notes, English or Urdu lessons\n"
        assert marker in t
        t = t.replace(marker, line + marker, 1); open(ll, "w", encoding="utf-8").write(t)

def add_footer_link():
    old = '<a href="/online-quran-classes-australia/">Quran Classes in Australia</a>'
    new = old + '\n      <a href="/online-quran-classes/">Quran Classes by Country</a>'
    n = 0
    for root, dirs, files in os.walk(SITE):
        if ".git" in root: continue
        for f in files:
            if f != "index.html" and not f.endswith(".html"): continue
            p = os.path.join(root, f)
            try: s = open(p, encoding="utf-8").read()
            except Exception: continue
            if old in s and 'Quran Classes by Country' not in s:
                # keep indentation of the original line
                m = re.search(r"([ \t]*)" + re.escape(old), s)
                ind = m.group(1)
                s = s.replace(ind + old, ind + old + "\n" + ind + '<a href="/online-quran-classes/">Quran Classes by Country</a>', 1)
                open(p, "w", encoding="utf-8").write(s); n += 1
    return n

if __name__ == "__main__":
    info = {}
    for c in COUNTRIES:
        rows, gw, gs = build(c); info[c["key"]] = (gw, gs)
        print("built", c["key"], "gap", gw, gs)
    build_hub(info)
    add_sitemap_llms()
    print("footer links added to", add_footer_link(), "pages")
