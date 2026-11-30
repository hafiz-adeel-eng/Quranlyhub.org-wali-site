# Copy for the Canada index and the three province hubs. Facts come from the live site (census, masjids) and official
# government time pages (Alberta, BC, Manitoba), as verified on 2026-11-30. See CITY-REWRITE-NOTES.md for the re-verify list.

A = lambda path, text: f'<a href="{path}">{text}</a>'
CITY = lambda slug, text: A(f'/online-quran-classes-{slug}/', text)

# ---------- Canada index ----------
INDEX = dict(
    slug='canada',
    title='Online Quran Classes in Canada by City | QuranlyHub',
    desc='Find your city: live one-to-one online Quran classes in 15 Canadian cities across six provinces, with the clock and Pakistan time gap for each.',
    h1='Online Quran Classes in Canada: Find Your City',
    crumb='Online Quran Classes in Canada',
    lead='Lessons are live on Zoom with one teacher, so any Canadian address works. These are the cities with their own page, grouped by province and by the clock your lesson follows.',
    intro=['Each city page gives the local Muslim community, the masjids families already know, and the lesson times that suit that city. Pick the page closest to you. If your town is not listed, the same classes run for you, and the time is set in your local clock.',
           'Canada no longer has one rule for clocks. British Columbia, Alberta and Manitoba stopped changing their clocks in 2026, while Ontario, Quebec and Nova Scotia still do. The table shows what that means for the gap to Pakistan.'],
    table_rows=[
        ('Ontario', ['toronto','scarborough','mississauga','brampton','ottawa','london','windsor','kitchener-waterloo'], 'EST (UTC-5) in winter, EDT (UTC-4) in summer', '10 hours in winter, 9 in summer'),
        ('Quebec', ['montreal'], 'EST (UTC-5) in winter, EDT (UTC-4) in summer', '10 hours in winter, 9 in summer'),
        ('Nova Scotia', ['halifax'], 'AST (UTC-4) in winter, ADT (UTC-3) in summer', '9 hours in winter, 8 in summer'),
        ('Manitoba', ['winnipeg'], 'MBT (UTC-5) all year since 1 Nov 2026', '10 hours, all year'),
        ('Alberta', ['calgary','edmonton'], 'ABT (UTC-6) all year since 1 Nov 2026', '11 hours, all year'),
        ('British Columbia', ['vancouver','surrey'], 'Pacific Time (UTC-7) all year since March 2026', '12 hours, all year'),
    ],
    province_blurbs=[
        ('Ontario', '/online-quran-classes-ontario/', 'Eight cities, from Windsor in the southwest to Ottawa in the east.', [
            ('toronto','Toronto','626,010 Muslims in the Toronto metropolitan area at the 2021 Census.'),
            ('scarborough','Scarborough','Two masjids on Lawrence Avenue East and the Islamic Foundation on Nugget Avenue.'),
            ('mississauga','Mississauga','17.0% of the city is Muslim, the highest share on this list.'),
            ('brampton','Brampton','59,445 Muslims and 25 masjids and musallahs.'),
            ('ottawa','Ottawa','The Ottawa Mosque on Northwestern Avenue opened in 1975.'),
            ('london','London, Ontario','Home of the London Muslim Mosque, the first in Ontario.'),
            ('windsor','Windsor','11.4% of the city is Muslim.'),
            ('kitchener-waterloo','Kitchener-Waterloo','Three masjids across a region of three cities.')]),
        ('Alberta', '/online-quran-classes-alberta/', 'Two cities on the same year-round clock.', [
            ('calgary','Calgary','The largest Islamic centre in Western Canada is in the northeast.'),
            ('edmonton','Edmonton','Al Rashid Mosque, the first mosque built in Canada, opened in 1938.')]),
        ('British Columbia', '/online-quran-classes-british-columbia/', 'Two cities in Metro Vancouver.', [
            ('vancouver','Vancouver','Al-Masjid Al-Jamia on West 8th Avenue dates from 1965.'),
            ('surrey','Surrey','Newton is a hub of Muslim life, with the Surrey Jamea Masjid on 72 Avenue.')]),
        ('Quebec, Manitoba and Nova Scotia', None, 'One city page each.', [
            ('montreal','Montreal','12.7% of the city is Muslim, in a French-language province.'),
            ('winnipeg','Winnipeg','The Pioneer Mosque in St. Vital was the first in Manitoba.'),
            ('halifax','Halifax','Masjids on both sides of the harbour, in Halifax, Dartmouth and Bedford.')]),
    ],
)

# ---------- Province hubs ----------
ONTARIO = dict(
    slug='ontario',
    title='Online Quran Classes in Ontario | QuranlyHub',
    desc='Live one-to-one online Quran classes in Ontario: compare eight cities from Windsor to Ottawa by community, masjids and Eastern Time lesson slots.',
    h1='Online Quran Classes in Ontario, City by City',
    crumb='Online Quran Classes in Ontario',
    lead='Ontario is home to more than half of Canada\'s Muslims, and the eight cities below have a page each. Lessons run live on Zoom with one teacher, on Eastern Time.',
    sections=[
        ('Ontario at a glance', [
            'The 2021 Census counted 942,990 Muslims in Ontario, 6.7% of the province, out of 1,775,715 across Canada. Most live in and around Toronto, but the largest shares are elsewhere: Mississauga is 17.0% Muslim and Windsor 11.4%.',
            'Every city on this page keeps Eastern Time: EST (UTC-5) in winter and EDT (UTC-4) from the second Sunday in March to the first Sunday in November. Pakistan stays on UTC+5, so it is 10 hours ahead in winter and 9 hours ahead in summer.']),
    ],
    table=dict(head=('City','Muslims, 2021 Census','Share of city','A masjid families know'), rows=[
        ('toronto','Toronto','626,010 (metro area)','9.6% (City of Toronto)','Jami Mosque, Boustead Avenue, 1969'),
        ('scarborough','Scarborough','part of Toronto','part of Toronto','Jaame Masjid Scarborough, Lawrence Avenue East'),
        ('mississauga','Mississauga','120,965','17.0%','Islamic Centre of Canada, South Sheridan Way'),
        ('brampton','Brampton','59,445','9.1%','25 masjids and musallahs across the city'),
        ('ottawa','Ottawa','98,920','9.9%','Ottawa Mosque, Northwestern Avenue, 1975'),
        ('london','London, Ontario','35,875 (metro area)','not listed','London Muslim Mosque, Oxford Street West, 1964'),
        ('windsor','Windsor','25,740','11.4%','Windsor Mosque, Northwood Street, 1993'),
        ('kitchener-waterloo','Kitchener-Waterloo','19,140 (Kitchener)','7.5% (Kitchener)','Kitchener Masjid, Victoria Street North'),
    ]),
    after_table=[
        ('Which Ontario page should I read?', [
            'In the Greater Toronto Area, start with {toronto}, {scarborough}, {mississauga} or {brampton}. The four are close, but each has its own masjids and its own commute.',
            'In eastern Ontario, {ottawa} is the city page. In southwestern Ontario, {windsor}, {london} and {kitchener-waterloo} each have a page of their own, and the three sit along the same highway.',
            'If your town is not named, choose the closest city. The lesson is online, and the time is set in your own clock.']),
        ('How lessons work in Ontario', [
            'A lesson is 30 minutes, live on Zoom, with one teacher and one student. The first lesson is a level check, and the same teacher teaches you every week. Lessons are in English, with Urdu and Arabic support where it helps.',
            'Families here usually book after school, between 5 and 7:30 pm, or on weekend mornings. Adults book early mornings and evenings. The six courses, from Noorani Qaida to Islamic Studies, are on the {courses}, and the fees are on the {pricing}.']),
    ],
)

ALBERTA = dict(
    slug='alberta',
    title='Online Quran Classes in Alberta | QuranlyHub',
    desc='Live one-to-one online Quran classes for Calgary and Edmonton families, on Alberta Time all year. Compare both cities. First trial class free.',
    h1='Online Quran Classes in Alberta: Calgary and Edmonton',
    crumb='Online Quran Classes in Alberta',
    lead='Calgary and Edmonton are three hours apart by road and on the same clock. Lessons run live on Zoom with one teacher, so the city you live in only decides which page to read.',
    sections=[
        ('Alberta Time: one clock, all year', [
            'Alberta adopted permanent Alberta Time (ABT, UTC-6) and stopped changing its clocks from November 2026, according to the Alberta government\'s own page. A lesson booked for 5 pm stays at 5 pm in January and in July.',
            'Pakistan is 11 hours ahead of Alberta all year, so a 5 pm lesson is 4 am the next day there. Saskatchewan, next door, is also on UTC-6, and Manitoba is one hour ahead of Alberta all year.']),
    ],
    table=dict(head=('City','Muslims, 2021 Census','Share of city','A masjid families know'), rows=[
        ('calgary','Calgary','about 95,900','7.4%','Akram Jomaa Islamic Centre, 39 Avenue NE'),
        ('edmonton','Edmonton','about 68,000','about 6.7%','Al Rashid Mosque, 113 Street NW, first mosque built in Canada (1938)'),
    ]),
    after_table=[
        ('Calgary or Edmonton: which page?', [
            '{calgary} covers the northeast, where the Akram Jomaa Islamic Centre serves more than 25,000 Muslims, and the Baitun Nur Mosque and the Al-Salam Centre in other parts of the city.',
            '{edmonton} covers Mill Woods and the south side, served by Markaz-Ul-Islam on 36 Avenue NW, and the Al Rashid Mosque on 113 Street NW, opened in 1938, with the current building opened in 1982.',
            'Families in Red Deer, Lethbridge or anywhere else in Alberta can use either page. The lesson is online and the clock is the same.']),
        ('How lessons work in Alberta', [
            'A lesson is 30 minutes, live on Zoom, with one teacher and one student, and the same teacher every week. Winter sunsets here come between 5:15 and 5:30 pm, so many families book a lesson after school and before dark, or after Maghrib. The six courses are on the {courses}, and the fees are on the {pricing}.']),
    ],
)

BC = dict(
    slug='british-columbia',
    title='Online Quran Classes in British Columbia | QuranlyHub',
    desc='Live one-to-one online Quran classes for Vancouver and Surrey families on Pacific Time all year. Compare both cities. First trial class free.',
    h1='Online Quran Classes in British Columbia: Vancouver and Surrey',
    crumb='Online Quran Classes in British Columbia',
    lead='Vancouver and Surrey sit side by side in Metro Vancouver, on the same clock. Lessons run live on Zoom with one teacher, so you can pick the page for the city you know.',
    sections=[
        ('Pacific Time: one clock, all year', [
            'British Columbia moved to permanent daylight time on March 8, 2026, and now stays on Pacific Time (UTC-7) all year, according to the provincial government. A 5 pm lesson stays at 5 pm in January and in July.',
            'Pakistan is 12 hours ahead of British Columbia all year, the widest gap of any province on our list, so a 5 pm lesson is 5 am the next day there. Alberta is one hour ahead of British Columbia.']),
    ],
    table=dict(head=('City','Muslims, 2021 Census','Share of city','A masjid families know'), rows=[
        ('vancouver','Vancouver','17,910 (110,645 in Metro Vancouver)','2.75% (4.2% Metro)','Al-Masjid Al-Jamia, West 8th Avenue, 1965'),
        ('surrey','Surrey','31,095','5.5%','Surrey Jamea Masjid, 72 Avenue, Newton'),
    ]),
    after_table=[
        ('Vancouver or Surrey: which page?', [
            '{vancouver} covers the city and the rest of Metro Vancouver: Al-Masjid Al-Jamia on West 8th Avenue began in 1965 as a cultural centre for Pakistani-Canadians, and the BC Muslim Association\'s Vancouver Branch, Masjid Al-Haq, also serves the city.',
            '{surrey} covers Newton, Fleetwood and Cloverdale. Surrey has more Muslims than Vancouver proper (31,095 against 17,910), and three masjids that are far apart: the Surrey Jamea Masjid, Masjid-ur-Rahman and Jamia Masjid Aulia Allah.',
            'Burnaby, Richmond and the North Shore use either page. Lesson times are the same.']),
        ('How lessons work in British Columbia', [
            'A lesson is 30 minutes, live on Zoom, with one teacher and one student, and the same teacher every week. The six courses are on the {courses}, and the fees are on the {pricing}.']),
    ],
)

HUBS = {'ontario': ONTARIO, 'alberta': ALBERTA, 'british-columbia': BC}
