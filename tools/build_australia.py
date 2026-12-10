"""Build /online-quran-classes-australia/ from the live Toronto page shell (header, footer, CSS classes).
Usage (repo root): python3 -I tools/build_australia.py site
Writes <dir>/online-quran-classes-australia/index.html"""
import sys, re, os, json, html

OUT = sys.argv[1]
SHELL = open(f'{OUT}/online-quran-classes-toronto/index.html', encoding='utf8').read()
BASE = 'https://www.quranlyhub.org'
SLUG = 'online-quran-classes-australia'
URL = f'{BASE}/{SLUG}/'
UPDATED = '10 December 2026'
WA = 'https://wa.me/923439486140?text=Assalamu%20alaikum%2C%20I%20want%20to%20book%20a%20free%20Quran%20trial%20class%20in%20Australia.'

TITLE = 'Online Quran Classes in Australia: One-to-One | QuranlyHub'
DESC = ('Live one-to-one online Quran classes in Australia for kids and adults. Ijazah-certified teachers, your time zone, from AUD 50 a month. Free trial.')
H1 = 'Online Quran Classes in Australia: Live One-to-One Lessons for Kids and Adults'

esc = lambda t: html.escape(t, quote=False)
ARROW = re.search(r'<a class="btn btn-ghost" href="/#courses">\s*Explore Our Courses\s*(<svg.*?</svg>)', SHELL, re.S).group(1)
WAICON = re.search(r'Assalamu[^"]*">\s*(<svg.*?</svg>)', SHELL, re.S).group(1)
CHEV = re.search(r'(<svg class="icon faq-chevron".*?</svg>)', SHELL, re.S).group(1)
TICK = '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"/></svg>'

def btn(label='Book Your Free Trial Class', cls='btn btn-gold'):
    return f'<a class="{cls}" href="{WA}">\n          {WAICON}\n          {label}\n        </a>'

def sec(inner, tint=False, hid=None, extra=''):
    c = 'section section-tint' if tint else 'section'
    a = f' aria-labelledby="{hid}"' if hid else ''
    return f'  <section class="{c}"{a}{extra}>\n    <div class="container narrow">\n{inner}\n    </div>\n  </section>'

def P(*ps): return '\n'.join(f'      <p>{p}</p>' for p in ps)

def table(head, rows, label):
    th = ''.join(f'<th scope="col">{h}</th>' for h in head)
    tr = ''.join('<tr>' + ''.join((f'<th scope="row">{c}</th>' if i == 0 else f'<td>{c}</td>') for i, c in enumerate(r)) + '</tr>' for r in rows)
    return (f'      <div class="table-wrap"><table aria-label="{label}">\n        <thead><tr>{th}</tr></thead>\n        <tbody>{tr}</tbody>\n      </table></div>')

def fig(src, alt, w, h, cap, eager=False):
    pri = ' fetchpriority="high"' if eager else ' loading="lazy"'
    return (f'      <figure class="page-banner">\n        <img src="/images/{src}" alt="{alt}" width="{w}" height="{h}"{pri}>\n'
            f'        <figcaption class="table-note">{cap}</figcaption>\n      </figure>')

# ---------------------------------------------------------------- facts (all sourced, see SOURCES)
ABS_REL = 'https://www.abs.gov.au/media-centre/media-releases/2021-census-shows-changes-australias-religious-diversity'
ABS_PK = 'https://www.abs.gov.au/census/find-census-data/quickstats/2021/7106_AUS'
SBS_URDU = 'https://www.sbs.com.au/language/english/find-out-how-many-people-speak-urdu-in-your-suburb'

# clock maths: lesson at 4:30 pm local, shown in Pakistan time (UTC+5, no daylight saving)
ZONES = [
    ('Sydney, Melbourne, Canberra, Hobart', 'AEDT (UTC+11) from October to April, AEST (UTC+10) from April to October', '10:30 am', '11:30 am', '6 hours in summer, 5 in winter'),
    ('Brisbane, Gold Coast, Cairns', 'AEST (UTC+10) all year, no daylight saving', '11:30 am', '11:30 am', '5 hours all year'),
    ('Adelaide', 'ACDT (UTC+10:30) from October to April, ACST (UTC+9:30) from April to October', '11:00 am', '12:00 pm', '5.5 hours in summer, 4.5 in winter'),
    ('Darwin', 'ACST (UTC+9:30) all year, no daylight saving', '12:00 pm', '12:00 pm', '4.5 hours all year'),
    ('Perth', 'AWST (UTC+8) all year, no daylight saving', '1:30 pm', '1:30 pm', '3 hours all year'),
]

def svg_times():
    rows = [('Sydney, Melbourne', 'summer (Oct–Apr)', '10:30 am'), ('Brisbane', 'all year', '11:30 am'),
            ('Adelaide', 'summer (Oct–Apr)', '11:00 am'), ('Perth', 'all year', '1:30 pm')]
    parts = ['<svg viewBox="0 0 720 300" role="img" aria-labelledby="tz-t tz-d" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;max-width:720px;font-family:Inter,Arial,sans-serif">',
             '<title id="tz-t">A 4:30 pm lesson in Australia is a late-morning or early-afternoon lesson in Pakistan</title>',
             '<desc id="tz-d">Four rows. Sydney and Melbourne in summer: 4:30 pm becomes 10:30 am in Pakistan. Brisbane: 11:30 am. Adelaide in summer: 11:00 am. Perth: 1:30 pm.</desc>',
             '<rect width="720" height="300" rx="14" fill="#F3F8F7"/>',
             '<text x="24" y="34" font-size="15" font-weight="700" fill="#0F4F49">Same lesson, two clocks</text>',
             '<text x="230" y="60" font-size="12" fill="#52606D" text-anchor="middle">Your lesson, Australia</text>',
             '<text x="590" y="60" font-size="12" fill="#52606D" text-anchor="middle">Teacher&#8217;s clock, Pakistan</text>']
    for i, (city, note, pk) in enumerate(rows):
        y = 76 + i * 54
        parts += [f'<text x="24" y="{y+20}" font-size="13" font-weight="600" fill="#1F2933">{city}</text>',
                  f'<text x="24" y="{y+36}" font-size="11" fill="#52606D">{note}</text>',
                  f'<rect x="170" y="{y}" width="120" height="40" rx="10" fill="#0F766E"/>',
                  f'<text x="230" y="{y+25}" font-size="14" font-weight="700" fill="#fff" text-anchor="middle">4:30 pm</text>',
                  f'<path d="M300 {y+20} H 520" stroke="#B8860B" stroke-width="2" stroke-dasharray="5 4"/>',
                  f'<path d="M520 {y+20} l-8 -5 v10 z" fill="#B8860B"/>',
                  f'<rect x="530" y="{y}" width="120" height="40" rx="10" fill="#FFF4D1" stroke="#D4A017"/>',
                  f'<text x="590" y="{y+25}" font-size="14" font-weight="700" fill="#5C4400" text-anchor="middle">{pk}</text>']
    parts.append('</svg>')
    return '\n'.join(parts)

# ---------------------------------------------------------------- body
S = []

S.append('''  <section class="hero hero--course">
    <div class="container">
      <div class="hero-inner">
      <div class="hero-copy">
      <p class="eyebrow">Live Quran learning, one lesson at a time</p>
      <h1>''' + esc(H1) + '''</h1>
      <p class="lead">QuranlyHub teaches the Quran online to children and adults across Australia, live and one-to-one on Zoom. Lessons are scheduled on your clock, in Sydney, Melbourne, Brisbane, Perth, Adelaide, Canberra or anywhere else. Fees start at AUD 50 a month, and the first class is free.</p>
      <div class="hero-perks">
        <span>One-to-one live lessons</span>
        <span>English, Arabic, and Urdu</span>
        <span>Free trial before payment</span>
      </div>
      <div class="cta-row">
        ''' + btn() + '''
        <a class="btn btn-ghost" href="#pricing">
          See AUD prices
          ''' + ARROW + '''
        </a>
      </div>
      <p class="hero-note">No card needed to book. The first class is free.</p>
      </div>
      <figure class="hero-media">
        <img src="/images/hero-com-v2.webp" alt="Boy with a headset attending a live online Quran lesson on a laptop, with his teacher on screen" width="930" height="879" fetchpriority="high">
      </figure>
      </div>
    </div>
  </section>''')

S.append(sec('      <h2 id="h-answer">Online Quran classes in Australia: the short answer</h2>\n' + P(
    '<strong>QuranlyHub offers live one-to-one online Quran classes in Australia, taught on Zoom by Ijazah-certified teachers. Lessons last 30 minutes and are booked in your own Australian time zone. Fees are AUD 50 a month for Noorani Qaida, Tajweed and basic Islamic Studies, AUD 60 for Hifz and AUD 80 for Tafseer. The first lesson is free.</strong>',
    'The table below is the same answer in a form you can scan. Everything in it is explained further down the page, with the reasons behind it.') + '\n' +
    table(['Question', 'Answer'], [
        ['What is taught', 'Noorani Qaida, Quran reading with Tajweed, Hifz (memorisation), Tafseer and basic Islamic Studies'],
        ['Format', 'Live, one-to-one, on Zoom. One teacher, one student, every lesson. No group classes and no recorded videos'],
        ['Lesson length', '30 minutes'],
        ['Price (AUD, per month)', 'AUD 50 for Qaida, Tajweed and basic Islamic Studies; AUD 60 for Hifz; AUD 80 for Tafseer'],
        ['Trial', 'One free 30-minute lesson, no card needed'],
        ['Languages', 'English, Arabic and Urdu support'],
        ['Time zones', 'All of them: AEST, AEDT, ACST, ACDT and AWST. Your slot stays fixed in your time when the clocks change'],
        ['Female teacher', 'Available on request for girls and women, at no extra cost'],
    ], 'Online Quran classes in Australia at a glance'), False, 'h-answer'))

S.append(sec('      <h2 id="h-why">Why Australian families are choosing online Quran lessons</h2>\n' + P(
    f'Australia is a country of long distances and busy weeks. The 2021 Census counted <strong>813,392 Muslims, 3.2% of the population</strong>, and Islam is the largest non-Christian religion in the country ({"<a href=" + chr(34) + ABS_REL + chr(34) + ">Australian Bureau of Statistics</a>"}). That is a large community, but it is spread over a continent. A family in outer Western Sydney may have a mosque and a weekend school ten minutes away. A family in Canberra, Hobart, Darwin, Cairns or a regional town in Victoria may have neither.',
    'Even where a weekend school exists, many parents tell us the same thing: one hour on Saturday morning in a room of twenty children does not give each child much time to read aloud. Sport, school homework and a long drive take the rest of the weekend. A 30-minute lesson at the kitchen table on a Tuesday afternoon, with a teacher who listens to your child alone, fits the week better and gets more reading done per minute.',
    'It also suits adults. Many Australian Muslims came to the country as students or skilled migrants, work long hours, and never learned to read the Quran properly. Others are reverts who want to read it for themselves. An evening lesson at home, with no one watching except the teacher, removes the embarrassment that keeps many adults from starting.') + '\n' +
    fig('kids-online-quran-class.webp', 'A boy wearing headphones learns the Quran online with a live teacher on his laptop', 1200, 684,
        'An Australian after-school lesson: one child, one teacher, 30 minutes on Zoom.'), True, 'h-why'))

S.append(sec('      <h2 id="h-urdu">For Pakistani, Indian and Urdu-speaking families in Australia</h2>\n' + P(
    f'About <strong>89,633 people in Australia were born in Pakistan</strong> at the 2021 Census, and 92.2% of them are Muslim (<a href="{ABS_PK}">ABS QuickStats</a>). SBS, citing the same Census, reports that Urdu speakers in Australia grew by more than 60% to over 111,000 (<a href="{SBS_URDU}">SBS Urdu</a>). Many of these families moved for work or study and now raise children who speak English at school and Urdu at home, if they speak it at all.',
    'For these families the question is often about language as much as religion. A child who hears “Bismillah” at home but has never been shown the shape of a letter needs a teacher who can explain a rule in simple English, then repeat it in Urdu if the child is stuck. Our lessons are taught in English, Arabic and Urdu support, so a parent can ask for the explanation to be given in whichever language the child understands best.',
    'Our founder and teacher, Adeel Ahmad, holds an MPhil in Tafseer, trained at Tanzeem-ul-Madaris and has taught for ten years. Teachers on the academy hold Ijazah with a documented sanad, a chain of transmission for the recitation they teach. You can read about them on the <a href="/our-teachers/">teachers page</a>.',
    'The same applies to families from Bangladesh, India, Afghanistan, Somalia, Lebanon and elsewhere. If your child is more comfortable in a particular language, tell us when you book, and we will match you with a teacher who can use it.'), False, 'h-urdu'))

S.append(sec('      <h2 id="h-times">Lesson times: your Australian clock against the teacher&rsquo;s clock</h2>\n' + P(
    'Australia has five main time zones in use, and three of them change their clocks. New South Wales, Victoria, Tasmania, the ACT and South Australia move to daylight saving time on the first Sunday in October and back on the first Sunday in April. Queensland, the Northern Territory and Western Australia do not change. Pakistan stays on UTC+5 all year. So the gap between your lesson and your teacher moves by an hour twice a year in the south-east, and not at all in Brisbane, Darwin or Perth.',
    'Here is the useful part. Australian after-school hours fall in the middle of the Pakistani day. A 4:30 pm lesson in Sydney is a late-morning lesson for a teacher in Pakistan. So teachers do not need night shifts to cover Australian after-school hours, and the slot holds all year.') + '\n' +
    '      <div class="table-note" style="margin:1.25rem 0">\n' + svg_times() + '\n      </div>\n' +
    table(['Where you live', 'Clock', '4:30 pm there is, in Pakistan', 'Gap to Pakistan'],
          [[z[0], z[1], (z[2] if z[2] == z[3] else f'{z[2]} (daylight saving) or {z[3]} (standard time)'), z[4]] for z in ZONES],
          'Australian time zones against Pakistan time') + '\n' + P(
    'Most families book between 4 and 7:30 pm on school days, or in the middle of the day on weekends. Evening lessons for working adults are easy to arrange: 8 pm in Melbourne in summer is 2 pm in Pakistan. Very early morning lessons, before school, depend on a teacher being available and need to be agreed at the trial. We will tell you honestly if the time you ask for is not possible.',
    '<span class="table-note">Offsets calculated from UTC for the dates shown. Check your state&rsquo;s clock change dates each year; the daylight saving rules are set by each state and territory.</span>'), True, 'h-times'))

S.append('''  <section class="section" id="pricing" aria-labelledby="pricing-label">
    <div class="container">
      <p class="section-label" id="pricing-label">Pricing in Australian dollars</p>
      <h2 id="h-price" style="text-align:center">How much do online Quran classes cost in Australia?</h2>
      <p style="text-align:center;max-width:46rem;margin:0 auto 1.5rem">The price on this page is the price you pay. There is no joining fee, no hidden charge, and no charge for the trial class.</p>
      <div class="price-grid">
        <article class="price-card">
          <p class="price-name">Foundations</p>
          <p class="price-amount">AUD 50</p>
          <p class="price-per">a month</p>
          <ul class="price-features">
            <li>''' + TICK + '''Noorani Qaida</li>
            <li>''' + TICK + '''Quran reading with Tajweed</li>
            <li>''' + TICK + '''Basic Islamic Studies</li>
            <li>''' + TICK + '''30-minute one-to-one lessons on Zoom</li>
          </ul>
          <a class="btn btn-gold btn-block" href="''' + WA + '''">Book Free Trial</a>
        </article>
        <article class="price-card price-featured">
          <p class="price-badge">Most requested</p>
          <p class="price-name">Hifz</p>
          <p class="price-amount">AUD 60</p>
          <p class="price-per">a month</p>
          <ul class="price-features">
            <li>''' + TICK + '''Memorisation with sabaq, sabqi and manzil</li>
            <li>''' + TICK + '''Kids and adults, at a pace that fits school or work</li>
            <li>''' + TICK + '''30-minute one-to-one lessons on Zoom</li>
          </ul>
          <a class="btn btn-gold btn-block" href="''' + WA + '''">Book Free Trial</a>
        </article>
        <article class="price-card">
          <p class="price-name">Tafseer</p>
          <p class="price-amount">AUD 80</p>
          <p class="price-per">a month</p>
          <ul class="price-features">
            <li>''' + TICK + '''Meaning, context and lessons of each passage</li>
            <li>''' + TICK + '''For students who can already read the Quran</li>
            <li>''' + TICK + '''One-to-one lessons on Zoom</li>
          </ul>
          <a class="btn btn-gold btn-block" href="''' + WA + '''">Book Free Trial</a>
        </article>
      </div>
    </div>
    <div class="container narrow">''' + '\n' + P(
    'A second child in the same family gets 10% off. Fees are paid in advance, for the month ahead, by bank transfer; we send the details on WhatsApp once you decide to continue, and we confirm the exact amount in Australian dollars before you pay, so there are no surprises from exchange rates. You can cancel at any time. If your teacher misses a lesson, you get a makeup class. If your child misses a lesson, there is no makeup class. There is no refund if a student leaves on their own, but if a teacher cannot continue for a personal reason, we refund the rest of that month&rsquo;s fee.',
    'If you are searching for free Quran classes in Australia, here is the honest answer: the first lesson is free, with no card and no obligation, and after that it is AUD 50 a month for Qaida or Tajweed. Quranic Arabic is also taught; ask us for the Australian price when you book. The full terms are on the <a href="/pricing/">pricing page</a>.') + '''
    </div>
  </section>''')

S.append(sec('      <h2 id="h-courses">What your child or you can learn</h2>\n' + P(
    'Every course is taught one-to-one. The path is the same for children and adults; only the pace changes.') + '''
      <dl class="course-list">
        <div><dt><a href="/courses/noorani-qaida/">Noorani Qaida.</a></dt><dd>The starting point for anyone who cannot yet read Arabic letters. Letters, sounds, joining, harakat and tanween, in small steps, until the student reads the Quran alone. Children from age 4 and adults starting from zero begin here.</dd></div>
        <div><dt><a href="/courses/quran-reading-tajweed/">Quran reading with Tajweed.</a></dt><dd>Reading the whole Quran from the mushaf with the rules of pronunciation: Noon Sakinah and Tanween, Meem Sakinah, Qalqalah, Madd, Ghunnah, Waqf and the makharij, the places in the mouth where each letter is formed. A letter from the wrong place can change a word, which is why Tajweed is taught and not skipped.</dd></div>
        <div><dt><a href="/courses/quran-memorization-hifz/">Hifz.</a></dt><dd>Memorisation with sabaq (new lesson), sabqi (recent revision) and manzil (old revision), for children alongside school and for adults alongside work.</dd></div>
        <div><dt><a href="/courses/quran-tafseer/">Tafseer.</a></dt><dd>Understanding what you recite: word-by-word meaning, the context of each passage and its lessons, including Tafsir Ibn Kathir in English. It suits students who can already read.</dd></div>
        <div><dt><a href="/courses/quranic-arabic/">Quranic Arabic.</a></dt><dd>The core vocabulary and grammar of the Quran, Nahw and Sarf, so you can follow the Arabic directly.</dd></div>
        <div><dt><a href="/courses/islamic-studies/">Basic Islamic Studies.</a></dt><dd>Salah, Wudu, daily duas, Seerah, Fiqh basics and Akhlaq. Our free guides on <a href="/free-resources/how-to-pray-salah/">how to pray</a> and <a href="/free-resources/how-to-make-wudu/">how to make wudu</a> are a good place to start.</dd></div>
      </dl>''', True, 'h-courses'))

S.append(sec('      <h2 id="h-kids">Quran classes for kids in Australia: fitting a school year that starts in summer</h2>\n' + P(
    'The Australian school year runs on four terms, starting in late January or early February and ending in mid-December, with the long holiday in the Australian summer. That is the opposite of the Northern Hemisphere calendar, and it changes how a Quran plan should be built. Term 1 is the best time to start a new routine, because the habit forms before sport, exams and winter illness arrive. The December and January holidays are a natural moment for an intensive block: daily lessons for a few weeks, then back to two or three a week when school starts.',
    'Most of our students in Australia are between 4 and 14. A lesson is 30 minutes, long enough to learn something real and short enough for a young child to stay with it. The teacher opens with a quick recap, teaches the new part, listens to your child read and corrects line by line, and ends with a small task for the week. You can sit in on any lesson, and lessons can be recorded.',
    'Ramadan moves about eleven days earlier each year, and in 2027 it falls in Term 1. We adjust timings around suhoor, iftar and taraweeh so lessons continue without clashing with worship. Tell your teacher what your family&rsquo;s routine looks like and the slot is moved.',
    'If your child already attends a weekend Islamic school, online lessons work alongside it. Tell the teacher which page the class has reached, and the one-to-one lesson fills the gaps: a letter the child keeps mispronouncing, a Tajweed rule that did not stick, a surah to prepare.') , False, 'h-kids'))

S.append(sec('      <h2 id="h-adults">Quran classes for adults in Australia</h2>\n' + P(
    'Adults learn with us from zero, or from wherever they stopped years ago. Shift workers, university students, nurses and parents all book around their roster, and an evening lesson in Australia is an afternoon lesson for the teacher, so late slots are easy. There is no beginners&rsquo; class to feel embarrassed in, because there is no class. It is you and one teacher.',
    'Many adults begin with Noorani Qaida for a few weeks, move to Tajweed to fix old habits, and then choose between Hifz of selected surahs and Tafseer. New Muslims often start with the <a href="/quran-classes-for-new-muslims/">new Muslim programme</a>, which begins with the letters and the basics of prayer. Our <a href="/quran-classes-for-adults-in-canada/">adults page</a> describes the full adult path in detail; the lessons are the same in every country.') + '\n' +
    fig('adults-banner.webp', 'An adult student practising Quran recitation at home with an online teacher', 1200, 800,
        'Adult lessons: the same 30 minutes, fitted around work and family.'), True, 'h-adults'))

S.append(sec('      <h2 id="h-female">A female Quran teacher in Australia, for girls and women</h2>\n' + P(
    'Many families ask for a female teacher for a daughter, and many women prefer one for themselves. Ask when you book, and we match you with a female Hafiza or Alima at no extra cost. The lesson is the same: one-to-one, live, 30 minutes. See the <a href="/female-quran-teacher-canada/">female teacher page</a> for how matching works.'), False, 'h-female'))

S.append(sec('      <h2 id="h-hifz">Online Hifz in Australia: memorising the Quran alongside school or work</h2>\n' + P(
    'Online Hifz is the course most people search for when they find us. A realistic pace for a school-going child is seven to eight new lines a day with daily revision of the manzil, which puts the full Quran at roughly two to two and a half years. A child who has two lessons a week and no daily revision will not memorise a juz a month, and we would rather tell you so than promise it.',
    'Because Australia&rsquo;s summer holiday is long, an intensive Hifz block between mid-December and late January can move a child forward by a clear margin. Plan the block with your teacher before it starts, agree a daily revision slot at home, and return to a lighter pace when Term 1 begins. Adults can memorise selected surahs, such as Juz Amma, without committing to the whole Quran. Read more about the method on the <a href="/courses/quran-memorization-hifz/">Hifz course page</a>, or try the free <a href="/free-resources/how-to-memorize-quran-at-home/">guide to memorising the Quran at home</a>.') + '\n' +
    fig('hifz-hero.webp', 'Student memorising the Quran with a mushaf and a Hifz teacher', 400, 534,
        'Hifz depends on daily revision at home, not only on lesson time.'), True, 'h-hifz'))

S.append(sec('      <h2 id="h-compare">Online Quran classes in Australia: how the options compare</h2>\n' + P(
    'Parents in Australia usually weigh four options. This comparison describes how each option works in general, not any one provider, so you can decide what matters to you.') + '\n' +
    table(['Option', 'Lesson format', 'What to check'],
          [['Local mosque or weekend school', 'Group class, usually once a week', 'Travel time, class size, how many minutes your child reads aloud'],
           ['Marketplace tutors (individual tutors listed on a platform)', 'One-to-one, but the tutor is an individual and quality varies a lot', 'Credentials, a documented Ijazah, whether you keep the same tutor, cancellation terms'],
           ['Large online academies', 'Often group or rotating teachers', 'Whether you get the same teacher each week, currency of the price, what the trial includes'],
           ['QuranlyHub', 'One-to-one live, same teacher every week, AUD pricing, free trial', 'Ask for the trial and judge the teacher yourself']],
          'Ways to learn the Quran in Australia compared') + '\n' + P(
    'Whichever you choose, ask for a trial lesson, and check three things: is it really one-to-one, will your child keep the same teacher, and is the price clear in Australian dollars with the cancellation terms written down.'), False, 'h-compare'))

S.append(sec('      <h2 id="h-safety">Are online Quran classes safe for children in Australia?</h2>\n' + P(
    'It is the right question to ask. In Australia, a Working With Children Check is issued by each state or territory to people working with children in that jurisdiction. We do not claim that our teachers hold one. What we offer instead is a set of practices you can check yourself:') + '''
      <ul class="safety-list">
        <li>''' + TICK + '''Teachers are identity-verified and reference-checked before their first lesson, and hold Ijazah with a documented sanad.</li>
        <li>''' + TICK + '''You can sit in on any lesson, and lessons can be recorded.</li>
        <li>''' + TICK + '''Your teacher&rsquo;s contact is shared with your family, so you can reach them directly.</li>
        <li>''' + TICK + '''Our safeguarding contact, Adeel Ahmad, can be reached at any time. Read the full <a href="/child-safeguarding/">child safeguarding policy</a>.</li>
      </ul>''', True, 'h-safety'))

S.append(sec('      <h2 id="h-start">How to start in three steps</h2>\n' + '''      <ol class="steps">
        <li><strong>Message us on WhatsApp.</strong> Tell us your city, your child&rsquo;s age and level, and the days that suit you.</li>
        <li><strong>Take the free trial.</strong> One 30-minute lesson on Zoom with the teacher we suggest. You can sit in.</li>
        <li><strong>Decide.</strong> If you continue, you pay the monthly fee in advance by bank transfer, and your slot is fixed in your time zone.</li>
      </ol>
      <div class="cta-row">
        ''' + btn() + '''
      </div>''', False, 'h-start'))

FAQ = [
    ('How much do online Quran classes cost in Australia?', 'Noorani Qaida, Quran reading with Tajweed and basic Islamic Studies cost AUD 50 a month. Hifz costs AUD 60 a month and Tafseer costs AUD 80 a month. Each lesson is 30 minutes, one-to-one on Zoom. A second child gets 10% off and the trial lesson is free.'),
    ('Are the classes live and one-to-one?', 'Yes. Every lesson is live on Zoom with one teacher and one student. There are no group classes and no pre-recorded videos. You keep the same teacher each week.'),
    ('Do you work with Australian time zones?', 'Yes. Lessons are booked in Sydney, Melbourne, Brisbane, Adelaide, Darwin, Perth and Canberra time, and the slot stays fixed in your time when daylight saving starts or ends. A 4:30 pm lesson in Sydney is 10:30 am in Pakistan in summer and 11:30 am in winter.'),
    ('What age can my child start?', 'From age 4. Young children begin with Noorani Qaida in 30-minute lessons that stay short, patient and repetitive.'),
    ('Can my daughter have a female teacher?', 'Yes. Ask for a female teacher when you book and we match your daughter with a female Hafiza or Alima at no extra cost. Women can ask for one too.'),
    ('Do you teach in Urdu?', 'Lessons are taught in English, with Arabic for recitation and Urdu support where it helps a child or parent follow a rule. Tell us your preference when you book.'),
    ('Can I sit in on my child&rsquo;s lessons?', 'Yes. You can sit in on any lesson, and lessons can be recorded. Your teacher&rsquo;s contact is shared with your family.'),
    ('How do I pay from Australia?', 'Fees are paid in advance for the month, by bank transfer. We confirm the amount in Australian dollars before you pay and send the bank details on WhatsApp.'),
    ('Is there a free trial?', 'Yes. The first lesson is free, no card is needed, and you are under no obligation to continue.'),
]
faq_html = ''
for i, (q, a) in enumerate(FAQ, 1):
    op = ' open' if i == 1 else ''
    ex = 'true' if i == 1 else 'false'
    faq_html += (f'        <div class="faq-item{op}">\n          <button class="faq-q" aria-expanded="{ex}" aria-controls="faq-a{i}" id="faq-q{i}"><span>{q}</span>{CHEV}</button>\n'
                 f'          <div class="faq-a" id="faq-a{i}" role="region" aria-labelledby="faq-q{i}"><p>{a}</p></div>\n        </div>\n')
S.append(sec('      <h2 id="h-faq">Online Quran classes in Australia: questions parents ask</h2>\n      <div class="faq" id="faq">\n' + faq_html + '      </div>', True, 'h-faq'))

S.append(sec('      <h2 id="h-related">Also see</h2>\n' + P(
    'Teaching families in Canada as well? See <a href="/online-quran-classes-canada/">Quran classes across Canada</a>. Not sure which course to pick? Read about <a href="/courses/noorani-qaida/">Noorani Qaida</a>, <a href="/courses/quran-reading-tajweed/">Tajweed</a> and <a href="/courses/quran-tafseer/">Tafseer</a>, or <a href="/quran-classes-for-kids/">Quran classes for kids</a>. Families in other countries are welcome too: message us your city and we will confirm what time slots are possible.',
    f'<span class="table-note">Sources: Census figures from the Australian Bureau of Statistics, 2021 Census (<a href="{ABS_REL}">religion</a>, <a href="{ABS_PK}">country of birth</a>) and <a href="{SBS_URDU}">SBS</a> for Urdu speakers. Time-zone offsets calculated from UTC. Prices set by QuranlyHub in Australian dollars. Last updated {UPDATED}.</span>'), False, 'h-related'))

S.append('''  <section class="section section-tint" id="free-trial">
    <div class="container narrow">
      <h2 id="h-trial">Book a free trial class in Australia</h2>
      <p>One 30-minute lesson, a real lesson, no card. Message us your city, your child&rsquo;s age and the days that suit you.</p>
      <div class="cta-row cta-center">
        ''' + btn() + '''
      </div>
    </div>
  </section>''')

MAIN = '<main id="main" class="page-home">\n' + '\n\n'.join(S) + '\n</main>'

# ---------------------------------------------------------------- JSON-LD
faq_ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": html.unescape(q), "acceptedAnswer": {"@type": "Answer", "text": html.unescape(a)}} for q, a in FAQ]}
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "WebPage", "@id": URL + '#webpage', "url": URL, "name": TITLE, "description": DESC, "inLanguage": "en-AU",
     "dateModified": "2026-12-10", "isPartOf": {"@type": "WebSite", "name": "QuranlyHub", "url": BASE + '/'},
     "breadcrumb": {"@id": URL + '#breadcrumb'}, "about": {"@id": URL + '#service'}},
    {"@type": "BreadcrumbList", "@id": URL + '#breadcrumb', "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + '/'},
        {"@type": "ListItem", "position": 2, "name": "Online Quran Classes in Australia", "item": URL}]},
    {"@type": "Service", "@id": URL + '#service', "name": "Online Quran classes in Australia", "serviceType": "Online Quran tutoring",
     "provider": {"@type": "EducationalOrganization", "name": "QuranlyHub", "url": BASE + '/', "email": "info@quranlyhub.com", "logo": BASE + "/images/logo-mark.webp"},
     "areaServed": {"@type": "Country", "name": "Australia"},
     "audience": {"@type": "Audience", "audienceType": "Children and adults learning the Quran"},
     "offers": [
        {"@type": "Offer", "name": "Noorani Qaida, Quran reading with Tajweed, basic Islamic Studies", "price": "50", "priceCurrency": "AUD", "description": "Per month, 30-minute one-to-one lessons"},
        {"@type": "Offer", "name": "Hifz (Quran memorisation)", "price": "60", "priceCurrency": "AUD", "description": "Per month, 30-minute one-to-one lessons"},
        {"@type": "Offer", "name": "Tafseer", "price": "80", "priceCurrency": "AUD", "description": "Per month, one-to-one lessons"}]},
    faq_ld]}
LD = '<script type="application/ld+json">\n' + json.dumps(ld, indent=2, ensure_ascii=False) + '\n</script>\n'

# ---------------------------------------------------------------- assemble
i_ld = SHELL.index('<script type="application/ld+json">')
head = SHELL[:i_ld]
head = re.sub(r'<title>.*?</title>', f'<title>{esc(TITLE)}</title>', head, flags=re.S)
head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(DESC), head)
head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + URL, head)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(TITLE), head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + html.escape(DESC), head)
head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + URL, head)
head = head.replace('lang="en-CA"', 'lang="en-AU"')
i_end = SHELL.index('</head>')
mid = SHELL[i_end:SHELL.index('<main')]
mid = re.sub(r'(<nav class="breadcrumbs".*?<div class="container">\s*).*?(\s*</div>\s*</nav>)',
             lambda m: m.group(1) + '<a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">Online Quran Classes in Australia</span>' + m.group(2), mid, flags=re.S)
tail = SHELL[SHELL.index('</main>') + len('</main>'):]
page = head + LD + mid + MAIN + tail
page = page.replace('trial%20class%20in%20Canada.', 'trial%20class%20in%20Australia.')
os.makedirs(f'{OUT}/{SLUG}', exist_ok=True)
open(f'{OUT}/{SLUG}/index.html', 'w', encoding='utf8').write(page)
txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<svg.*?</svg>', '', MAIN, flags=re.S)))
print('written', f'{OUT}/{SLUG}/index.html', 'main words:', len(txt.split()), 'title len', len(TITLE), 'desc len', len(DESC))
