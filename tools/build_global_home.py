"""Re-position the home page from Canada-only to open for every country (Canada + Australia first).
Run once on the Canada-only home page: python3 -I tools/build_global_home.py site/index.html
Every replacement asserts that its target exists exactly as expected, so a second run fails loudly."""
import sys, re

P = sys.argv[1]
s = open(P, encoding='utf8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)

WA_OLD = 'trial%20class%20in%20Canada.'
WA_NEW = 'trial%20class.'
assert s.count(WA_OLD) >= 5
s = s.replace(WA_OLD, WA_NEW)

# ---- head, hero, schema
TITLE = 'Online Quran Classes in Canada, Australia | QuranlyHub'
DESC = 'Live one-to-one online Quran classes for kids and adults in Canada, Australia and worldwide. Ijazah-certified teachers, free trial, fees in CAD or AUD.'
rep('Quran Classes Near Me in Canada | QuranlyHub', TITLE, 3)
OLD_D = 'Quran classes near me in Canada for kids and adults. Live one-to-one lessons with Ijazah-certified teachers, from CAD 42.72 a month. Free trial class.'
rep(OLD_D, DESC, 3)
rep('"inLanguage": "en-CA"', '"inLanguage": "en"')
rep('"logo": "https://www.quranlyhub.org/images/logo-mark.webp"',
    '"logo": "https://www.quranlyhub.org/images/logo-mark.webp",\n      "areaServed": [{"@type": "Country", "name": "Canada"}, {"@type": "Country", "name": "Australia"}]')
rep('<h1>Quran Classes Near Me in Canada – Online Quran Classes with Live One-to-One Teachers</h1>',
    '<h1>Online Quran Classes for Kids and Adults – Live One-to-One Teachers, Anywhere</h1>')
rep('QuranlyHub teaches online Quran classes in Canada, live and one-to-one, for kids and adults in every province and time zone. Your child gets a dedicated Ijazah-certified teacher, a 30-minute lesson on Zoom, and a free trial class before you pay anything. Classes cost CAD 42.72 a month for 8 lessons or CAD 56.95 a month for 16, and a second child gets 10% off.',
    'QuranlyHub teaches the Quran online, live and one-to-one, to kids and adults in Canada, Australia and around the world. Your child gets a dedicated Ijazah-certified teacher, a 30-minute lesson on Zoom in your own time zone, and a free trial class before you pay anything. Fees start at CAD 42.72 a month in Canada or AUD 50 a month in Australia, and a second child gets 10% off.')

# ---- intro (global) + country chooser
rep('<h2 id="h-intro">Why Canadian Muslim Families Search for Quran Classes Near Me</h2>',
    '<h2 id="h-intro">Why Muslim Families Search for Quran Classes Near Me</h2>')
rep('<p>Canada counted 1,775,715 Muslims', '<p>QuranlyHub is an online Quran academy. Every lesson is live and one-to-one on Zoom, so where you live does not decide who teaches you. Most of our families are in Canada and Australia, and students from other countries are welcome too.</p>\n      <p>In Canada, the 2021 Census counted 1,775,715 Muslims')
rep('Add Mississauga, Brampton and Scarborough, and you have most of the country&rsquo;s Muslim families within one metropolitan area.</p>',
    'Add Mississauga, Brampton and Scarborough, and you have most of the country&rsquo;s Muslim families within one metropolitan area.</p>\n      <p>In Australia, the 2021 Census counted 813,392 Muslims, 3.2% of the population (<a href="https://www.abs.gov.au/media-centre/media-releases/2021-census-shows-changes-australias-religious-diversity">Australian Bureau of Statistics</a>), across a continent where the nearest mosque or weekend school can be a long drive away.</p>')
rep('No drive through snow.', 'No long drive, in snow or in summer heat.')

CHOOSER = '''  <!-- Choose your country -->
  <section class="section" id="countries" aria-labelledby="h-countries">
    <div class="container">
      <p class="section-label">Choose your country</p>
      <h2 id="h-countries">Online Quran Classes in Canada, Australia and Beyond</h2>
      <p class="section-sub">Same teachers, same one-to-one lesson. Pick the page for your country to see prices in your currency and lesson times on your clock.</p>
      <div class="card-grid">
        <article class="card">
          <h3 class="card-title">Canada</h3>
          <p class="card-text">All six time zones, from Newfoundland to Pacific. Fees from CAD 42.72 a month. City pages for Toronto, Vancouver, Calgary, Montreal and more.</p>
          <a class="card-link" href="/online-quran-classes-canada/">Quran classes in Canada</a>
        </article>
        <article class="card">
          <h3 class="card-title">Australia</h3>
          <p class="card-text">Sydney, Melbourne, Brisbane, Perth, Adelaide and Canberra. Fees from AUD 50 a month, and lesson times that suit the Australian school day.</p>
          <a class="card-link" href="/online-quran-classes-australia/">Quran classes in Australia</a>
        </article>
        <article class="card">
          <h3 class="card-title">Somewhere else</h3>
          <p class="card-text">Living in another country? Message us your city and your child&rsquo;s age and we will confirm which time slots are possible. The first lesson is free.</p>
          <a class="card-link" href="https://wa.me/923439486140?text=Assalamu%20alaikum%2C%20I%20want%20to%20book%20a%20free%20Quran%20trial%20class.">Ask on WhatsApp</a>
        </article>
      </div>
    </div>
  </section>

'''
rep('  <!-- Courses -->\n', CHOOSER + '  <!-- Courses -->\n')

# ---- courses / learners / why
rep('Online Quran Courses in Canada – Noorani Qaida, Tajweed, Hifz, Tafseer and More', 'Online Quran Courses – Noorani Qaida, Tajweed, Hifz, Tafseer and More')
rep('Who Learns Quran with Us in Canada – Kids, Adults, Sisters and New Muslims', 'Who Learns Quran with Us – Kids, Adults, Sisters and New Muslims')
rep('Most of our Canadian students are between 4 and 14. They come after school, usually between 5 and 7:30 pm in their own time zone, or on Saturday and Sunday mornings.',
    'Most of our students are between 4 and 14. They come after school, usually between 4 and 7:30 pm in their own time zone, or on weekends.', 2)
rep('Why Canadian Families Choose QuranlyHub', 'Why Families Choose QuranlyHub')
rep('Affordable Canadian prices', 'Clear prices in your currency')
rep('From CAD 42.72 a month for 8 classes, with a 10% discount for a second child. No joining fee, no hidden charges.',
    'From CAD 42.72 a month in Canada or AUD 50 in Australia, with a 10% discount for a second child. No joining fee, no hidden charges.')
rep('in every Canadian time zone &ndash; after school', 'in Canadian and Australian time zones &ndash; after school')

# ---- course card prices
rep('CAD 42.72 a month for 8 classes &middot; 30-minute lessons', 'From CAD 42.72 (Canada) or AUD 50 (Australia) a month &middot; 30-minute lessons', 5)

# ---- kids
rep('Online Quran Classes for Kids Near Me in Canada', 'Online Quran Classes for Kids Near Me')
rep('<h3>Fitted around Canadian school life</h3>', '<h3>Fitted around school life in Canada and Australia</h3>')
rep('Lessons fit around Canadian school life. The school year runs from September to June, with a Christmas break, a March break and a long summer.',
    'Lessons fit around the school year where you live. In Canada the year runs from September to June, with a Christmas break, a March break and a long summer. In Australia it runs on four terms from late January or early February to mid-December, with the long holiday over the Australian summer.')
rep('Many families take extra classes in the summer and over March break, and pause over Christmas and New Year.',
    'Many families take extra classes in the long holiday and pause for a short family break.')

# ---- female / hifz / cost / adults
rep('Female Quran Teacher Near Me in Canada for Girls and Sisters', 'Female Quran Teacher Near Me for Girls and Sisters')
rep('Online Hifz Classes in Canada – Sabaq, Sabqi and Manzil', 'Online Hifz Classes – Sabaq, Sabqi and Manzil')
rep('most Canadian families want Hifz alongside school', 'most families want Hifz alongside school')
rep('How Much Do Online Quran Classes Cost in Canada?', 'How Much Do Online Quran Classes Cost?')
rep('<p>The price on this page is the price you pay. There&rsquo;s no joining fee, no hidden charges, and no charge for the trial class.</p>',
    '<p>The price on this page is the price you pay. There&rsquo;s no joining fee, no hidden charges, and no charge for the trial class. The plans below are the Canadian prices in CAD. Australian families pay in AUD: <strong>AUD 50 a month</strong> for Noorani Qaida, Tajweed and basic Islamic Studies, <strong>AUD 60</strong> for Hifz and <strong>AUD 80</strong> for Tafseer. See the <a href="/online-quran-classes-australia/#pricing">Australia pricing</a>.</p>')
rep('How does that compare? Ihsan charges', 'How does that compare in Canada? Ihsan charges')
rep('are hard to find in most Canadian cities', 'are hard to find in most cities')
rep('Online Quran Classes for Adults in Canada – Qaida, Tajweed and Tafseer', 'Online Quran Classes for Adults – Qaida, Tajweed and Tafseer')

# ---- time zones
rep('Quran Classes Near Me in Canada – Class Times in Your Time Zone', 'Quran Classes Near Me – Class Times in Your Time Zone')
rep('<p>Canada spans six time zones, and we schedule in yours.', '<p>Canada spans six time zones and Australia five, and we schedule in yours.')
rep('<h3>Class times across Canada&rsquo;s six time zones</h3>', '<h3>Class times across Canada&rsquo;s six time zones</h3>\n      <p>Australian families: your times are on the <a href="/online-quran-classes-australia/#h-times">Australia page</a>. A 4:30 pm lesson in Sydney is 10:30 am in Pakistan in summer, and a 4:30 pm lesson in Perth is 1:30 pm.</p>')
rep('<h3>Your 5 pm class is a 5 pm class</h3>', '<h3>In Canada, your 5 pm class is a 5 pm class</h3>')
rep('Here&rsquo;s the honest part. A 5 pm class in Toronto starts', 'Here&rsquo;s the honest part about Canada. A 5 pm class in Toronto starts')

# ---- safety
rep('Are Online Quran Classes Safe for Children in Canada?', 'Are Online Quran Classes Safe for Children?')
rep('<p>In Canada, the most thorough check', '<p>In Australia, a Working With Children Check is issued by each state or territory for work in that jurisdiction, and we do not claim our teachers hold one. In Canada, the most thorough check')

# ---- trial / FAQ / locations
rep('Book a Free Trial Class in Canada', 'Book a Free Trial Class')
rep('Online Quran Classes in Canada – Frequently Asked Questions', 'Online Quran Classes – Frequently Asked Questions')
rep('How much do online Quran classes in Canada cost?', 'How much do online Quran classes cost?', 2)
OLDA = 'Tafseer costs CAD 100 a month for 12 classes, three days a week. A second child gets 10% off, and the trial class is free.'
NEWA = 'Tafseer costs CAD 100 a month for 12 classes, three days a week. In Australia the fees are AUD 50 a month for Noorani Qaida, Tajweed and basic Islamic Studies, AUD 60 for Hifz and AUD 80 for Tafseer. A second child gets 10% off, and the trial class is free.'
rep(OLDA, NEWA, 2)
OLDT = 'Newfoundland, Atlantic, Eastern, Central, Mountain or Pacific, usually after school between 5 and 7:30 pm, or on weekend mornings.'
NEWT = 'in Canada (Newfoundland, Atlantic, Eastern, Central, Mountain or Pacific) or in Australia (Sydney, Melbourne, Brisbane, Adelaide, Darwin or Perth), usually after school or in the evening, or at the weekend. Living elsewhere? Message us your city and we will confirm what is possible.'
rep(OLDT, NEWT, 2)
rep('Quran Classes Near Me in Canada – Cities and Provinces We Serve', 'Quran Classes Near Me – Countries, Cities and Provinces We Serve')
rep('<nav class="city-list" aria-label="Cities">\n', '<nav class="city-list" aria-label="Cities">\n        <a href="/online-quran-classes-australia/">Australia</a>\n        <a href="/online-quran-classes-canada/">Canada</a>\n')
rep('<p>Live one-to-one Quran classes in Canada, for kids and adults, in every province and time zone.</p>',
    '<p>Live one-to-one Quran classes for kids and adults in Canada, Australia and worldwide.</p>')
rep('<p>&copy; 2026 QuranlyHub. Live one-to-one Quran classes in Canada.</p>', '<p>&copy; 2026 QuranlyHub. Live one-to-one Quran classes online.</p>')

open(P, 'w', encoding='utf8').write(s)
left = [m.start() for m in re.finditer('Canad', re.sub(r'<script.*?</script>', '', s, flags=re.S))]
print('home rewritten; remaining Canada mentions in visible html:', len(left))
