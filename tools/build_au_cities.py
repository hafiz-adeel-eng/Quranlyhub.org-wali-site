"""Build the Sydney, Melbourne and Brisbane pages. Each page has its own facts, structure and FAQ; only the course cards, price cards and trial block are shared.
Usage (repo root): python3 -I tools/build_au_cities.py site"""
import sys, os, re, json, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from au_blocks import WA, TICK, course_cards, price_cards

OUT = sys.argv[1]
SHELL = open(f'{OUT}/online-quran-classes-toronto/index.html', encoding='utf8').read()
HOME = open(f'{OUT}/index.html', encoding='utf8').read()
BASE = 'https://www.quranlyhub.org'
UPDATED = '10 December 2026'
esc = lambda t: html.escape(t, quote=False)
ARROW = re.search(r'<a class="btn btn-ghost" href="/#courses">\s*Explore Our Courses\s*(<svg.*?</svg>)', SHELL, re.S).group(1)
WAICON = re.search(r'Assalamu[^"]*">\s*(<svg.*?</svg>)', SHELL, re.S).group(1)
CHEV = re.search(r'(<svg class="icon faq-chevron".*?</svg>)', SHELL, re.S).group(1)
ABS_REL = 'https://www.abs.gov.au/media-centre/media-releases/2021-census-shows-changes-australias-religious-diversity'
ABS = {'sydney': 'https://www.abs.gov.au/census/find-census-data/quickstats/2021/7106_1GSYD',
       'melbourne': 'https://www.abs.gov.au/census/find-census-data/quickstats/2021/7106_2GMEL',
       'brisbane': 'https://www.abs.gov.au/census/find-census-data/quickstats/2021/7106_3GBRI'}

def btn(label='Book Your Free Trial Class', cls='btn btn-gold'):
    return f'<a class="{cls}" href="{WA}">\n          {WAICON}\n          {label}\n        </a>'
def sec(inner, tint=False, hid=None):
    c = 'section section-tint' if tint else 'section'
    a = f' aria-labelledby="{hid}"' if hid else ''
    return f'  <section class="{c}"{a}>\n    <div class="container narrow">\n{inner}\n    </div>\n  </section>'
def P(*ps): return '\n'.join(f'      <p>{p}</p>' for p in ps)
def H2(i, t): return f'      <h2 id="{i}">{t}</h2>\n'
def table(head, rows, label):
    th = ''.join(f'<th scope="col">{h}</th>' for h in head)
    tr = ''.join('<tr>' + ''.join((f'<th scope="row">{c}</th>' if i == 0 else f'<td>{c}</td>') for i, c in enumerate(r)) + '</tr>' for r in rows)
    return f'      <div class="table-wrap"><table aria-label="{label}">\n        <thead><tr>{th}</tr></thead>\n        <tbody>{tr}</tbody>\n      </table></div>'
def fig(src, alt, w, h, cap):
    return (f'      <figure class="page-banner">\n        <img src="/images/{src}" alt="{alt}" width="{w}" height="{h}" loading="lazy">\n'
            f'        <figcaption class="table-note">{cap}</figcaption>\n      </figure>')

CITIES = {}

# ======================================================================= SYDNEY
CITIES['sydney'] = dict(
    name='Sydney', state='New South Wales',
    title='Online Quran Classes in Sydney | Quran Lessons Online',
    desc='Live one-to-one online Quran classes for Sydney kids and adults. Ijazah-certified teachers, AEST and AEDT times, AUD 50 a month for 16 classes. Free trial.',
    h1='Online Quran Classes in Sydney: One Teacher, One Student, on Sydney Time',
    lead='Sydney has the largest Muslim community in Australia, spread over one of the widest cities in the country. A drive to a weekend class can take a Saturday morning. Our teachers join your lesson on Zoom instead, in Sydney time, for 30 minutes that fit between school pickup and dinner. The first class is free.',
    hero_img=('hero-com-v2.webp', 'Boy with a headset attending a live online Quran lesson on a laptop, with his teacher on screen', 930, 879),
    sections=[
        ('s-numbers', 'Sydney&rsquo;s Muslim community in numbers', False, [
            f'At the 2021 Census, <strong>329,566 people in Greater Sydney</strong> were Muslim, 6.3% of the population. That is about two in every five Muslims in Australia (813,392 nationwide; <a href="{ABS_REL}">ABS</a>). Sydney is also home to <strong>31,025 people born in Pakistan</strong>, of whom 28,496, or 91.8%, are Muslim, and 3,654 of the Pakistan-born are aged 0 to 14 (<a href="{ABS["sydney"]}">ABS QuickStats, Greater Sydney</a>).',
            'The Lakemba Mosque, run by the Lebanese Muslim Association, is one of Sydney&rsquo;s best-known mosques, and there are mosques and Islamic schools in many other parts of the city. But a large community does not mean a short journey. Greater Sydney is wide, with long distances between the inner west, the south-west, the north and the outer west, and families in different corners often have a weekend school that is not close.',
            'Those two facts together, a large community and a wide city, are why online one-to-one lessons suit Sydney. Every home in the city is the same distance from your teacher: one click.']),
        ('s-distance', 'Why a Tuesday lesson at home beats a Saturday drive', True, [
            'Parents in Sydney describe the same trade-off. A weekend Islamic school gives a child a place in a group, which is good for belonging and not always good for reading time. In a class of many children, each child may read aloud for only a few minutes. A one-to-one lesson reverses that: for 30 minutes the teacher listens to your child and nobody else.',
            'The two work well together. Keep the weekend school for community and friends, and use the weekday lesson to fix what the group class cannot: a letter the child keeps mispronouncing, a Tajweed rule, the last few lines of a surah that need another go. Tell the teacher which page the weekend class has reached and the lessons follow it.',
            'The commute disappears too. There is no train, no parking near a mosque on a busy Friday, and no Sydney traffic on a school night. The lesson is at the kitchen table or the desk in the bedroom, and parents can sit in.',
            fig('kids-online-quran-class.webp', 'A boy wearing headphones learns the Quran online with a live teacher on his laptop', 1200, 684, 'A Sydney after-school lesson: one child, one teacher, 30 minutes on Zoom.')]),
        ('s-time', 'Sydney time, daylight saving and the gap to Pakistan', False, [
            'Sydney is on Australian Eastern Daylight Time (AEDT, UTC+11) from the first Sunday in October to the first Sunday in April, and on Australian Eastern Standard Time (AEST, UTC+10) for the rest of the year. In 2026 to 2027 the clocks go back on Sunday 4 April 2027 and forward again on Sunday 3 October 2027. Pakistan stays on UTC+5 all year.',
            'So for a teacher in Pakistan, the same Sydney lesson moves by an hour twice a year. Your slot does not. If you book 4:30 pm on Mondays, it stays 4:30 pm on Mondays in Sydney. We handle the change on our side.']),
    ],
    table=dict(head=['Sydney lesson time', 'Pakistan time until 4 April 2027 (AEDT)', 'Pakistan time from 4 April to 3 October 2027 (AEST)'],
               rows=[['4:00 pm', '10:00 am', '11:00 am'], ['4:30 pm', '10:30 am', '11:30 am'], ['6:00 pm', '12:00 pm', '1:00 pm'], ['8:00 pm', '2:00 pm', '3:00 pm']],
               label='Sydney lesson times in Pakistan time'),
    after_table=[
        ('s-light', 'Summer evenings, winter afternoons: how daylight shapes a Sydney lesson', True, [
            'Sydney&rsquo;s seasons are reversed from the Northern Hemisphere, and the length of the day changes the best lesson time. On 21 December the sun rises at about 5:41 am and sets at about 8:05 pm. Children play outside until late, and many families eat dinner after 7. A 4:30 or 5 pm lesson in summer leaves the evening free.',
            'On 21 June the sun rises at about 7:00 am and sets at about 4:53 pm. In winter a 4:30 pm lesson ends close to sunset and Maghrib, so many families move to a slightly earlier slot after school or shift the lesson to after Maghrib. Use a local prayer timetable for the exact daily times; these figures are calculated for Sydney and rounded to the minute.',
            table(['Date', 'Sunrise', 'Sunset', 'Clock'],
                  [['21 December 2026', '5:41 am', '8:05 pm', 'AEDT'], ['21 June 2027', '7:00 am', '4:53 pm', 'AEST']], 'Sunrise and sunset in Sydney')]),
        ('s-year', 'Planning the NSW school year around Quran lessons', False, [
            'In New South Wales, Term 1 of 2027 runs from Wednesday 3 February to Friday 9 April, and Term 2 from Thursday 29 April to Friday 2 July for most schools (<a href="https://education.nsw.gov.au/schooling/calendars/2027">NSW Department of Education</a>). Because the school year starts in the Australian summer, the long break falls over December and January.',
            'That break is the best time for an intensive block. A child doing Hifz can take daily lessons for four or five weeks, then step back to a few lessons a week when Term 1 begins. A child who is still learning letters can finish Noorani Qaida in the holidays and start reading in Term 1.',
            'Ramadan in 2027 begins around the start of Term 1. Tell your teacher how your family&rsquo;s suhoor, school and taraweeh routine looks, and the lesson time is moved so that lessons keep going without clashing with worship.']),
        ('s-week', 'What four lessons a week look like for a Sydney family', True, [
            'The Australian fee covers 16 classes a month, four a week, each 30 minutes. Here is one way a Sydney family might arrange them. It is an example only; you and the teacher agree the real days at the trial.',
            table(['Day', 'Sydney time', 'Pakistan time (AEDT)'], [['Monday', '4:30 pm', '10:30 am'], ['Tuesday', '5:00 pm', '11:00 am'], ['Thursday', '4:30 pm', '10:30 am'], ['Saturday', '2:00 pm', '8:00 am']], 'Example weekly timetable for Sydney'),
            'Four short lessons a week suit children better than one long one. Memory fades between lessons, and young children concentrate for about half an hour. Short, frequent practice with a teacher who knows exactly where they stopped last time is how reading becomes automatic.']),
        ('s-who', 'Who learns with us in Sydney', False, [
            'Children from age 4 begin with <a href="/courses/noorani-qaida/">Noorani Qaida</a>. Adults, including new Muslims and parents who want to keep ahead of their children, start from zero or from where they stopped. Girls and women can ask for a female teacher at no extra cost.',
            'With so many Pakistan-born residents in Sydney, many families speak Urdu at home. Our lessons are in English, with Arabic for recitation and Urdu support where it helps a child or parent follow a rule. You can read more on our <a href="/online-quran-classes-australia/#h-urdu">page for Urdu-speaking families in Australia</a>.']),
    ],
    faq=[
        ('Which Sydney suburbs do you teach?', 'Every one. Lessons run on Zoom, so a family in the inner west, the north, the south-west or the outer suburbs has the same teachers and the same prices.'),
        ('What time is a Sydney lesson in Pakistan?', 'Until 4 April 2027 a 4:30 pm lesson in Sydney is 10:30 am in Pakistan. From 4 April to 3 October 2027 it is 11:30 am. Your Sydney slot stays the same all year.'),
        ('What happens to our lesson when daylight saving ends on 4 April 2027?', 'Nothing changes for you. Your lesson stays at the same time in Sydney. Only the teacher&rsquo;s clock in Pakistan moves by an hour, and we adjust it.'),
        ('Can my child keep going to weekend Islamic school as well?', 'Yes. Tell the teacher which page the weekend class has reached. The online lesson fills the gaps and prepares the next lesson.'),
        ('How do 16 classes a month work?', 'You get four 30-minute lessons a week. For example, Monday, Tuesday, Thursday and Saturday. You agree the days with your teacher at the trial and can change them with notice.'),
        ('How much does it cost in Sydney?', 'AUD 50 a month for Noorani Qaida, Tajweed and basic Islamic Studies, AUD 60 for Hifz, AUD 80 for Tafseer and AUD 90 for Quranic Arabic. Noorani Qaida, Tajweed, Islamic Studies, Hifz and Quranic Arabic are 16 classes a month (four a week), and Tafseer is 12 a month (three a week). A second child gets 10% off and the first lesson is free.'),
    ],
    price_note='Sydney families pay in Australian dollars. We confirm the amount before you pay.',
    related=['melbourne', 'brisbane'],
)

# ======================================================================= MELBOURNE
CITIES['melbourne'] = dict(
    name='Melbourne', state='Victoria',
    title='Online Quran Classes in Melbourne | Quran Lessons Online',
    desc='Live one-to-one online Quran classes for Melbourne kids and adults. Ijazah-certified teachers, Melbourne time, AUD 50 a month for 16 classes. Free trial.',
    h1='Online Quran Classes in Melbourne: Live Lessons for Cold Afternoons and Busy Weeks',
    lead='Melbourne&rsquo;s winter afternoons get dark early, its suburbs spread in every direction, and its Muslim community is one of the largest in the country. A lesson at home on Zoom means no wet drive after school and no waiting for a turn in a crowded class. Your child and a teacher, 30 minutes, in Melbourne time. The first class is free.',
    hero_img=('adults-banner.webp', 'Adult student practising Quran recitation at home with an online teacher', 1200, 800),
    sections=[
        ('m-numbers', 'Melbourne&rsquo;s Muslim community in numbers', False, [
            f'At the 2021 Census, <strong>258,250 people in Greater Melbourne</strong> were Muslim, 5.3% of the population, behind only Greater Sydney in Australia. There were <strong>29,067 people born in Pakistan</strong>, nearly as many as in Sydney, and 27,072 of them (93.1%) are Muslim. Of the Pakistan-born in Melbourne, 3,894, or 13.4%, are aged 0 to 14 (<a href="{ABS["melbourne"]}">ABS QuickStats, Greater Melbourne</a>).',
            'Muslims have prayed in Melbourne for a long time. One account has the first masjid as a house in Carlton bought in 1961. The Preston Mosque, officially the Umar bin Al-Khattab Mosque, was begun in 1975 and finished in 1976, and is listed among Victoria&rsquo;s earliest purpose-built mosques. Today there are dozens of mosques across the metropolitan area.',
            'Plenty of mosques is not the same as a mosque next door. Melbourne is flat and wide, and the same community lives in the north, the west, the south-east and the outer growth suburbs. Online lessons give every one of those families the same teacher, whichever corner they live in.']),
        ('m-weather', 'Four seasons, one lesson: how Melbourne weather shapes the routine', True, [
            'Melbourne is known for changeable weather, and the daylight changes with it. On 21 December the sun rises at about 5:55 am and sets at about 8:41 pm. On 21 June it rises at about 7:35 am and sets at about 5:08 pm. By the time a child is home from school in June, the light is nearly gone.',
            'That is an argument for lessons at home. A lesson at 4:30 pm in winter is indoors, warm and finished by dark, with no drive in the rain. In summer the long evenings leave room for a later slot, after sport or after dinner.',
            table(['Date', 'Sunrise', 'Sunset', 'Clock'], [['21 December 2026', '5:55 am', '8:41 pm', 'AEDT'], ['21 June 2027', '7:35 am', '5:08 pm', 'AEST']], 'Sunrise and sunset in Melbourne'),
            '<span class="table-note">Calculated for Melbourne and rounded to the minute. Use your local prayer timetable for the exact daily times.</span>']),
        ('m-time', 'Melbourne time and the gap to Pakistan', False, [
            'Victoria observes daylight saving, so Melbourne is on AEDT (UTC+11) from the first Sunday in October to the first Sunday in April and on AEST (UTC+10) otherwise. In 2027 the clocks go back on Sunday 4 April and forward on Sunday 3 October. Pakistan is on UTC+5 all year. Your teacher is therefore six hours behind you in summer and five in winter.',
            'The practical effect is a gift for after-school lessons. A 5 pm lesson in Melbourne in summer is 11 am in Pakistan. Even a 7 pm family lesson is 1 pm. Teachers are never asked to work through the night to cover a Melbourne evening.']),
    ],
    table=dict(head=['Melbourne lesson time', 'Pakistan time in summer (AEDT)', 'Pakistan time in winter (AEST)'],
               rows=[['4:00 pm', '10:00 am', '11:00 am'], ['5:00 pm', '11:00 am', '12:00 pm'], ['7:00 pm', '1:00 pm', '2:00 pm'], ['8:30 pm', '2:30 pm', '3:30 pm']],
               label='Melbourne lesson times in Pakistan time'),
    after_table=[
        ('m-year', 'The Victorian school year and your Quran plan', True, [
            'The Victorian school year has four terms. Term 1 begins in late January and the year ends in the middle of December, so the long summer break covers the second half of December and most of January. Check your own school&rsquo;s calendar for the exact dates, because they differ slightly between sectors.',
            'The cold part of the year, from Term 2 to Term 3, is the best time for steady practice. Children are indoors more, homework is lighter in some year levels, and an extra lesson a week is easier to fit in. Use the summer break for a concentrated block of lessons and revision.',
            'Ramadan in 2027 begins around the start of Term 1. Tell the teacher what suhoor, school and taraweeh look like for your family and the lesson time is moved to match.']),
        ('m-hifz', 'Hifz in Melbourne: online lessons next to school programs', False, [
            'Some Islamic schools in Victoria run a Hifz stream for upper-primary students. Al-Siraat College, for example, has a Hifz program for Years 3 to 6 with entry criteria, and applications open each year. A place in a school program is not available to every family, and it is not for every child.',
            'For everyone else, one-to-one online Hifz is a way to start. The method is the same: sabaq (new lesson), sabqi (recent revision) and manzil (old revision), every day. A realistic pace for a school-going child is seven to eight new lines a day, which puts the full Quran at about two to two and a half years with daily revision. We would rather say that plainly than promise a juz a month. See the <a href="/courses/quran-memorization-hifz/">Hifz course page</a> for the detail.',
            fig('quran-on-rehal.webp', 'A Quran resting on a wooden rehal, ready for a recitation lesson', 1000, 667, 'Hifz needs a calm place and daily revision, which a lesson at home supports.')]),
        ('m-who', 'Who learns with us in Melbourne', True, [
            'Parents book for children from age 4. Many adults in Melbourne come back to the Quran after years away, or start for the first time as new Muslims. Girls and women can ask for a female teacher at no extra cost.',
            'With 29,067 Pakistan-born residents in Greater Melbourne, many families speak Urdu at home. Lessons are in English, with Arabic for recitation and Urdu support where it helps. We also teach families from Bangladesh, India, Afghanistan, Somalia and elsewhere; tell us your child&rsquo;s strongest language when you book.']),
        ('m-week', 'An example week for a Melbourne family', False, [
            'The Australian fee covers 16 classes a month, four a week, each 30 minutes. This is one example, with a mix of after-school and weekend slots; you agree your own days with the teacher.',
            table(['Day', 'Melbourne time', 'Pakistan time (AEDT)'], [['Monday', '4:30 pm', '10:30 am'], ['Wednesday', '5:00 pm', '11:00 am'], ['Friday', '4:30 pm', '10:30 am'], ['Sunday', '3:00 pm', '9:00 am']], 'Example weekly timetable for Melbourne')]),
    ],
    faq=[
        ('Do you teach in all of Melbourne, including the outer suburbs?', 'Yes. Lessons are on Zoom, so a family in the north, west, south-east or a growth suburb has the same teachers and prices as a family in the inner city.'),
        ('Is Melbourne time different from Sydney time?', 'No. Both are on AEDT in summer and AEST in winter, and both change on the same dates. A 5 pm lesson is 5 pm in either city. Brisbane does not change its clocks, so it is one hour behind Melbourne in summer.'),
        ('Can online lessons help if my child is in a school Hifz program?', 'Yes. Tell the teacher what the school covers and the online lesson can support revision, Tajweed and pronunciation. If your child is not in a program, you can start Hifz online.'),
        ('What is the best time for lessons in a Melbourne winter?', 'Right after school, between 4 and 5 pm, finishes before dark. Others choose a later slot after Maghrib. Your teacher will agree a time that suits the family.'),
        ('How much does it cost in Melbourne?', 'AUD 50 a month for Noorani Qaida, Tajweed and basic Islamic Studies, AUD 60 for Hifz, AUD 80 for Tafseer and AUD 90 for Quranic Arabic. Noorani Qaida, Tajweed, Islamic Studies, Hifz and Quranic Arabic are 16 classes a month (four a week), and Tafseer is 12 a month (three a week). A second child gets 10% off and the trial is free.'),
        ('Are the lessons really one-to-one?', 'Yes. One teacher and one student on Zoom, every lesson, with the same teacher each week. There are no group classes and no recorded videos.'),
    ],
    price_note='Melbourne families pay in Australian dollars. We confirm the amount before you pay.',
    related=['sydney', 'brisbane'],
)

# ======================================================================= BRISBANE
CITIES['brisbane'] = dict(
    name='Brisbane', state='Queensland',
    title='Online Quran Classes in Brisbane | Quran Lessons Online',
    desc='Live one-to-one online Quran classes in Brisbane. Ijazah-certified teachers, Queensland time all year, AUD 50 a month for 16 classes. Free trial class.',
    h1='Online Quran Classes in Brisbane: A Teacher at Home When the Nearest Class Is Far Away',
    lead='Brisbane&rsquo;s Muslim community is smaller than Sydney&rsquo;s or Melbourne&rsquo;s and spread across a very large metropolitan area, so for many families the nearest Quran class is a long drive away. Our teachers come to you on Zoom, on Queensland time, for 30 minutes at a time that does not move when other states change their clocks. The first class is free.',
    hero_img=('tajweed-banner.webp', 'Student practising Quran recitation with Tajweed on a video call', 1200, 675),
    sections=[
        ('b-numbers', 'Brisbane&rsquo;s Muslim community in numbers', False, [
            f'At the 2021 Census, <strong>46,604 people in Greater Brisbane</strong> were Muslim, 1.8% of the population. That is a smaller community than in Sydney (6.3%) or Melbourne (5.3%), and it is spread across a large area. <strong>4,897 people in Greater Brisbane were born in Pakistan</strong>, and 4,366 of them (89.2%) are Muslim, with 666 aged 0 to 14 (<a href="{ABS["brisbane"]}">ABS QuickStats, Greater Brisbane</a>).',
            'Brisbane&rsquo;s Muslim history is older than most people expect. The Holland Park Mosque is generally described as the oldest mosque in Queensland, with a history that its own centenary publication dates to 1908. The Kuraby Mosque and the Islamic Society of Algester serve families on the south side. A family in the north, the west or the bayside, however, may live a long way from any of them.',
            'A smaller community means fewer classes in any one neighbourhood, with fewer choices of teacher, of time and of level. That is where a teacher on Zoom helps most: the choice does not depend on your postcode.']),
        ('b-distance', 'Distance is the real problem in Brisbane', True, [
            'Greater Brisbane spreads from the bayside to Ipswich and from Logan north to Moreton Bay, and families on the Gold Coast and the Sunshine Coast also use Brisbane time. For a child at primary school, a weekday class across the city is not realistic. A weekend class might be, but only for those who live near it.',
            'An online one-to-one lesson removes the distance and keeps the teacher the same. Your child sits at the same desk every week, opens the same Zoom link, and meets the same person, who remembers the page the last lesson ended on.',
            fig('female-banner.webp', 'A girl studying the Quran on a laptop with her teacher online', 1200, 677, 'Girls and women can ask for a female teacher at no extra cost.')]),
        ('b-time', 'Queensland time: no daylight saving, and a fixed gap to Pakistan', False, [
            'Queensland stays on Australian Eastern Standard Time (AEST, UTC+10) all year and does not observe daylight saving. Pakistan stays on UTC+5. The gap is therefore always five hours, which makes Brisbane the simplest time zone for lessons in Australia: a 4:30 pm lesson is 11:30 am in Pakistan in every month.',
            'There is a catch for families with relatives in the south. From the first Sunday in October to the first Sunday in April (4 April 2027), Sydney and Melbourne are an hour ahead of Brisbane. If your child&rsquo;s cousin in Sydney is in the same Zoom call or family group, check which clock a time refers to.']),
    ],
    table=dict(head=['Brisbane lesson time', 'Pakistan time (all year)', 'Sydney and Melbourne time in summer'],
               rows=[['4:00 pm', '11:00 am', '5:00 pm'], ['4:30 pm', '11:30 am', '5:30 pm'], ['6:00 pm', '1:00 pm', '7:00 pm'], ['7:30 pm', '2:30 pm', '8:30 pm']],
               label='Brisbane lesson times in Pakistan time'),
    after_table=[
        ('b-light', 'Subtropical days: sunrise, sunset and a lesson indoors', True, [
            'Brisbane is closer to the equator than Sydney and Melbourne, so its days vary less through the year. On 21 December the sun rises at about 4:49 am and sets at about 6:42 pm. On 21 June it rises at about 6:37 am and sets at about 5:01 pm. A lesson at 5 pm is in daylight in summer and near sunset in winter.',
            'Summer in Brisbane is hot, humid and stormy, and an afternoon lesson at home in the air conditioning is easier than a trip across the city in peak traffic. Winters are mild and dry, so weather rarely cancels an online lesson.',
            table(['Date', 'Sunrise', 'Sunset', 'Clock'], [['21 December 2026', '4:49 am', '6:42 pm', 'AEST'], ['21 June 2027', '6:37 am', '5:01 pm', 'AEST']], 'Sunrise and sunset in Brisbane'),
            '<span class="table-note">Calculated for Brisbane and rounded to the minute. Use your local prayer timetable for the exact daily times.</span>']),
        ('b-year', 'The Queensland school year', False, [
            'In Queensland, Term 1 of 2027 runs from Wednesday 27 January to Thursday 25 March, and Term 2 from Monday 12 April to Friday 25 June (<a href="https://education.qld.gov.au/about-us/calendar/term-dates">Queensland Department of Education</a>). Term 1 starts earlier than in New South Wales, and Ramadan in 2027 begins around its start.',
            'Queensland schools finish the year in early to mid December and return in late January, so the summer break is shorter than many parents expect. A focused block of lessons over that time can still move a child forward, and it is easy to plan, because your lesson time does not change when clocks change elsewhere.',
            'For Ramadan, tell your teacher about suhoor, school and taraweeh and the lesson time is shifted to match.']),
        ('b-small', 'When the community is small, the teacher matters more', True, [
            'In a larger city a family can try three classes and pick one. In Brisbane the choice is narrower, so the quality of the teacher matters more. Our teachers hold Ijazah with a documented sanad, are identity-verified and reference-checked, and you can sit in on any lesson. Lessons can be recorded, and the teacher&rsquo;s contact is shared with your family.',
            'Families from Pakistan, India, Bangladesh, Afghanistan and elsewhere live in Brisbane. Many speak Urdu at home. Lessons are in English, with Arabic for recitation and Urdu support where it helps. You can read more on our <a href="/online-quran-classes-australia/#h-urdu">Urdu-speaking families page</a>.']),
        ('b-week', 'An example week in Brisbane', False, [
            'The Australian fee covers 16 classes a month, four a week, each 30 minutes. This is one example; you agree your own days with the teacher at the trial.',
            table(['Day', 'Brisbane time', 'Pakistan time (all year)'], [['Tuesday', '4:30 pm', '11:30 am'], ['Wednesday', '5:00 pm', '12:00 pm'], ['Thursday', '4:30 pm', '11:30 am'], ['Saturday', '2:00 pm', '9:00 am']], 'Example weekly timetable for Brisbane')]),
    ],
    faq=[
        ('Do you teach families outside Brisbane city, such as Ipswich, Logan or the Gold Coast?', 'Yes. Lessons are on Zoom and Queensland uses one time zone, so any family on Queensland time has the same teachers and prices.'),
        ('Does Brisbane change its clocks?', 'No. Queensland stays on AEST all year, so the gap to Pakistan is always five hours. A 4:30 pm lesson in Brisbane is 11:30 am in Pakistan in every month.'),
        ('We have family in Sydney. Why is their time different in summer?', 'Sydney and Melbourne move to daylight saving time on the first Sunday in October and back on the first Sunday in April, so they are an hour ahead of Brisbane in summer. Brisbane stays the same.'),
        ('Is there a Quran class near me in Brisbane?', 'There are mosques and community classes in several parts of Brisbane, such as Holland Park, Kuraby and Algester. If none is convenient, or you want one-to-one time with a teacher, an online lesson on Zoom is an option.'),
        ('How much does it cost in Brisbane?', 'AUD 50 a month for Noorani Qaida, Tajweed and basic Islamic Studies, AUD 60 for Hifz, AUD 80 for Tafseer and AUD 90 for Quranic Arabic. Noorani Qaida, Tajweed, Islamic Studies, Hifz and Quranic Arabic are 16 classes a month (four a week), and Tafseer is 12 a month (three a week). A second child gets 10% off and the first lesson is free.'),
        ('Can my daughter learn with a female teacher?', 'Yes. Ask for a female teacher when you book and we match your daughter with a female Hafiza or Alima at no extra cost.'),
    ],
    price_note='Brisbane families pay in Australian dollars. We confirm the amount before you pay.',
    related=['sydney', 'melbourne'],
)

# ======================================================================= assemble
def build(slug, c):
    url = f'{BASE}/online-quran-classes-{slug}/'
    name = c['name']; S = []
    img, alt, w, h = c['hero_img']
    S.append(f'''  <section class="hero hero--course">
    <div class="container">
      <div class="hero-inner">
      <div class="hero-copy">
      <p class="eyebrow">Live Quran learning, one lesson at a time</p>
      <h1>{c['h1']}</h1>
      <p class="lead">{c['lead']}</p>
      <div class="hero-perks">
        <span>One-to-one live lessons</span>
        <span>English, Arabic, and Urdu</span>
        <span>Free trial before payment</span>
      </div>
      <div class="cta-row">
        {btn()}
        <a class="btn btn-ghost" href="#pricing">
          See AUD prices
          {ARROW}
        </a>
      </div>
      <p class="hero-note">No card needed to book. The first class is free.</p>
      </div>
      <figure class="hero-media">
        <img src="/images/{img}" alt="{alt}" width="{w}" height="{h}" fetchpriority="high">
      </figure>
      </div>
    </div>
  </section>''')
    S.append(sec('      <h2 id="h-answer">Online Quran classes in %s: the short answer</h2>\n' % name + P(
        f'<strong>QuranlyHub teaches live one-to-one online Quran classes to children and adults in {name}, {c["state"]}, on Zoom. Most lessons are 30 minutes, four a week (16 a month), in {name} time. Fees are AUD 50 a month for Noorani Qaida, Tajweed and basic Islamic Studies, AUD 60 for Hifz, AUD 80 for Tafseer and AUD 90 for Quranic Arabic. Noorani Qaida, Tajweed, Islamic Studies, Hifz and Quranic Arabic are 16 classes a month (four a week), and Tafseer is 12 a month (three a week). The first lesson is free.</strong>',
        f'Read on for the local detail: the size of the {name} community, how {name} time lines up with Pakistan, what the school year means for a lesson plan, and an example weekly timetable.'), False, 'h-answer'))
    for hid, h2, tint, items in c['sections']:
        inner = H2(hid, h2) + '\n'.join(i if i.lstrip().startswith(('<div', '<table', '<figure', '      <figure', '      <div')) else (f'      <p>{i}</p>' if not i.startswith('<') or i.startswith('<span') or i.startswith('<strong') or i.startswith('<a') else i) for i in items)
        S.append(sec(inner, tint, hid))
    t = c['table']
    S.append(sec(H2('h-times', f'{name} lesson times in Pakistan time') + P(f'Use this table to see what time your {name} lesson is for the teacher. It is the same lesson at the same {name} time all year; only the teacher&rsquo;s clock moves.') + '\n' + table(t['head'], t['rows'], t['label']), True, 'h-times'))
    for hid, h2, tint, items in c['after_table']:
        inner = H2(hid, h2) + '\n'.join(i if i.lstrip().startswith(('<div', '<table', '<figure', '      <figure', '      <div')) else (f'      <p>{i}</p>' if not i.startswith('<') or i.startswith('<span') or i.startswith('<strong') or i.startswith('<a') else i) for i in items)
        S.append(sec(inner, tint, hid))
    S.append(sec(H2('h-near', f'Quran classes near me in {name}: online Quran lessons at home') + P(
        f'If you search for <strong>Quran classes near me</strong> in {name}, you will find mosque classes and weekend schools, which are worth keeping for community. An online Quran teacher adds something a group class cannot: a full 30 minutes on your own recitation, at a time you choose, without travel in {name}.',
        'Beginners start with <a href="/courses/noorani-qaida/">Noorani Qaida</a>, which teaches the Arabic letters and short vowels. Next comes <a href="/courses/quran-reading-tajweed/">Tajweed</a>, the rules of correct recitation, then <a href="/courses/quran-memorization-hifz/">Hifz</a> (memorising the Quran) or <a href="/courses/quran-tafseer/">Tafseer</a> (meaning and explanation). Adults and ladies can learn with a <a href="/female-quran-teacher-canada/">female Quran teacher</a>; kids start from age 4 (<a href="/quran-classes-for-kids/">Quran classes for kids</a>, <a href="/quran-classes-for-adults-in-canada/">adults</a>).',
        'Every teacher is Ijazah-certified, meaning they hold a chain of authorisation to teach the Quran back to the Prophet. See the <a href="/#terms">glossary of Quran learning terms</a> for Qaida, Tajweed, Hifz, Tafseer and Ijazah explained.'), True, 'h-near'))
    S.append(course_cards(HOME, heading=f'Courses you can take in {name}', sub=f'Six courses, one teacher at a time, taught live and one-to-one on Zoom. Fees are in Australian dollars.'))
    S.append(price_cards(intro_h2=f'How much do online Quran classes cost in {name}?', where=f'      <p>{c["price_note"]} See the <a href="/online-quran-classes-australia/#h-times">Australia page</a> for every Australian time zone.</p>\n'))
    fq = ''
    for i, (q, a) in enumerate(c['faq'], 1):
        op = ' open' if i == 1 else ''; ex = 'true' if i == 1 else 'false'
        fq += (f'        <div class="faq-item{op}">\n          <button class="faq-q" aria-expanded="{ex}" aria-controls="faq-a{i}" id="faq-q{i}"><span>{q}</span>{CHEV}</button>\n'
               f'          <div class="faq-a" id="faq-a{i}" role="region" aria-labelledby="faq-q{i}"><p>{a}</p></div>\n        </div>\n')
    S.append(sec(H2('h-faq', f'Questions from {name} families') + '      <div class="faq" id="faq">\n' + fq + '      </div>', True, 'h-faq'))
    rel = ' and '.join(f'<a href="/online-quran-classes-{r}/">Quran classes in {CITIES[r]["name"]}</a>' for r in c['related'])
    S.append(sec(H2('h-related', 'More for Australian families') + P(
        f'See the <a href="/online-quran-classes-australia/">Australia overview</a> for every state and time zone, or read about {rel}. Courses: <a href="/courses/noorani-qaida/">Noorani Qaida</a>, <a href="/courses/quran-reading-tajweed/">Tajweed</a>, <a href="/courses/quran-memorization-hifz/">Hifz</a>, <a href="/courses/quran-tafseer/">Tafseer</a>. Also <a href="/pricing/">pricing</a> and <a href="/our-teachers/">our teachers</a>.',
        f'<span class="table-note">Sources: Census figures from the Australian Bureau of Statistics, 2021 Census (<a href="{ABS_REL}">religion</a>, <a href="{ABS[slug]}">country of birth, {name}</a>). Sunrise and sunset calculated for {name}. Term dates from the state education departments where linked. Last updated {UPDATED}.</span>'), False, 'h-related'))
    S.append(f'''  <section class="section" id="free-trial">
    <div class="container narrow">
      <h2 id="h-trial">Book a free trial class in {name}</h2>
      <p>One 30-minute lesson, a real lesson, no card. Message us your child&rsquo;s age and the days that suit you.</p>
      <div class="cta-row cta-center">
        {btn()}
      </div>
    </div>
  </section>''')
    MAIN = '<main id="main" class="page-home">\n' + '\n\n'.join(S) + '\n</main>'
    # json-ld
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + '#webpage', "url": url, "name": c['title'], "description": c['desc'], "inLanguage": "en-AU", "dateModified": "2026-12-10",
         "isPartOf": {"@type": "WebSite", "name": "QuranlyHub", "url": BASE + '/'}, "breadcrumb": {"@id": url + '#breadcrumb'}, "about": {"@id": url + '#service'}},
        {"@type": "BreadcrumbList", "@id": url + '#breadcrumb', "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + '/'},
            {"@type": "ListItem", "position": 2, "name": "Online Quran Classes in Australia", "item": BASE + '/online-quran-classes-australia/'},
            {"@type": "ListItem", "position": 3, "name": f"Online Quran Classes in {name}", "item": url}]},
        {"@type": "Service", "@id": url + '#service', "name": f"Online Quran classes in {name}", "serviceType": "Online Quran tutoring",
         "provider": {"@type": "EducationalOrganization", "name": "QuranlyHub", "url": BASE + '/', "email": "info@quranlyhub.com", "logo": BASE + "/images/logo-mark.webp"},
         "areaServed": {"@type": "City", "name": name, "containedInPlace": {"@type": "Country", "name": "Australia"}},
         "offers": [
            {"@type": "Offer", "name": "Noorani Qaida, Quran reading with Tajweed, basic Islamic Studies", "price": "50", "priceCurrency": "AUD", "description": "Per month, 16 classes (four a week), 30-minute one-to-one lessons"},
            {"@type": "Offer", "name": "Hifz (Quran memorisation)", "price": "60", "priceCurrency": "AUD", "description": "Per month, 16 classes (four a week), 30-minute one-to-one lessons"},
            {"@type": "Offer", "name": "Tafseer", "price": "80", "priceCurrency": "AUD", "description": "Per month, 16 classes (four a week), one-to-one lessons"}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": html.unescape(q), "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub(r'<[^>]+>', '', a))}} for q, a in c['faq']]}]}
    LD = '<script type="application/ld+json">\n' + json.dumps(ld, indent=2, ensure_ascii=False) + '\n</script>\n'
    i_ld = SHELL.index('<script type="application/ld+json">')
    head = SHELL[:i_ld]
    head = re.sub(r'<title>.*?</title>', f'<title>{esc(c["title"])}</title>', head, flags=re.S)
    for pat, val in [(r'(<meta name="description" content=")[^"]*', c['desc']), (r'(<meta property="og:title" content=")[^"]*', c['title']),
                     (r'(<meta property="og:description" content=")[^"]*', c['desc'])]:
        head = re.sub(pat, lambda m, v=val: m.group(1) + html.escape(v), head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, head)
    head = head.replace('lang="en-CA"', 'lang="en-AU"')
    mid = SHELL[SHELL.index('</head>'):SHELL.index('<main')]
    crumbs = ('<a href="/">Home</a><span aria-hidden="true">/</span><a href="/online-quran-classes-australia/">Quran Classes in Australia</a>'
              f'<span aria-hidden="true">/</span><span aria-current="page">Online Quran Classes in {name}</span>')
    mid = re.sub(r'(<nav class="breadcrumbs".*?<div class="container">\s*).*?(\s*</div>\s*</nav>)', lambda m: m.group(1) + crumbs + m.group(2), mid, flags=re.S)
    tail = SHELL[SHELL.index('</main>') + len('</main>'):]
    page = (head + LD + mid + MAIN + tail).replace('trial%20class%20in%20Canada.', 'trial%20class%20in%20Australia.').replace('trial%20class%20in%20Australia.', f'trial%20class%20in%20{name}.')
    d = f'{OUT}/online-quran-classes-{slug}'; os.makedirs(d, exist_ok=True)
    open(f'{d}/index.html', 'w', encoding='utf8').write(page)
    body = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<svg.*?</svg>', '', MAIN, flags=re.S)))
    own = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', ' '.join(i for _, _, _, items in c['sections'] + c['after_table'] for i in items)))
    print(slug, 'main words', len(body.split()), '| city-specific words', len(own.split()), '| title', len(c['title']), 'desc', len(c['desc']))

for k, v in CITIES.items(): build(k, v)
