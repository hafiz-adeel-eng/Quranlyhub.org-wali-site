"""Home page semantic layer: course comparison (entities x attributes), glossary of Quran-learning terms, two more FAQs, entity schema.
Run once: python3 -I tools/add_home_semantics.py site/index.html"""
import sys, re, json
p = sys.argv[1]; s = open(p, encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)

rep('Online Quran Courses – Noorani Qaida, Tajweed, Hifz, Tafseer and More', 'Quran Courses Online – Noorani Qaida, Tajweed, Hifz, Tafseer and Quranic Arabic')
rep('If you searched for Quran classes near me because that drive stopped working for your family, you are not alone.',
    'If you searched for Quran classes near me because that drive stopped working for your family, you are not alone. Whether you call it Quran classes, Quran lessons online or an online Quran academy, the idea is the same: a qualified teacher, a live lesson, and your own time zone.')

COMPARE = '''  <!-- Which course -->
  <section class="section" id="which-course" aria-labelledby="h-which">
    <div class="container narrow">
      <h2 id="h-which">Which Quran Course Should I Choose? Courses Compared</h2>
      <p>Pick the course by what the student can do today. A child who cannot yet read Arabic letters starts with Noorani Qaida. A student who reads slowly moves to Tajweed. Memorisation, meaning and Arabic grammar come after reading is steady. The table shows each course by level, what you learn and the monthly fee.</p>
      <div class="table-wrap"><table aria-label="Quran courses compared by level, content and fee">
        <thead><tr><th scope="col">Course</th><th scope="col">Starting level</th><th scope="col">What you learn</th><th scope="col">Fee a month (CAD in Canada, AUD in Australia)</th></tr></thead>
        <tbody>
          <tr><th scope="row"><a href="/courses/noorani-qaida/">Noorani Qaida</a></th><td>None. Kids from age 4 and adult beginners</td><td>Arabic letters, sounds, joining, harakat and tanween</td><td>CAD 42.72 &middot; AUD 50</td></tr>
          <tr><th scope="row"><a href="/courses/quran-reading-tajweed/">Quran reading with Tajweed</a></th><td>Can read letters, even slowly</td><td>Reading from the mushaf with the rules of pronunciation and makharij</td><td>CAD 42.72 &middot; AUD 50</td></tr>
          <tr><th scope="row"><a href="/courses/quran-memorization-hifz/">Hifz</a></th><td>Able to read the Quran; Juz Amma is a common start</td><td>Memorisation with sabaq, sabqi and manzil, and daily revision</td><td>CAD 42.72 &middot; AUD 60</td></tr>
          <tr><th scope="row"><a href="/courses/quran-tafseer/">Tafseer</a></th><td>Can already read the Quran</td><td>Meaning, context and lessons of each passage, including Tafsir Ibn Kathir in English</td><td>CAD 100 &middot; AUD 80</td></tr>
          <tr><th scope="row"><a href="/courses/quranic-arabic/">Quranic Arabic</a></th><td>Can read the Quran</td><td>Root words and core grammar: Nahw (sentence structure) and Sarf (word forms)</td><td>CAD 42.72 &middot; AUD on request</td></tr>
          <tr><th scope="row"><a href="/courses/islamic-studies/">Islamic Studies</a></th><td>None</td><td>Salah, Wudu, daily duas, Seerah, Fiqh and Akhlaq</td><td>CAD 42.72 &middot; AUD 50</td></tr>
        </tbody>
      </table></div>
      <p class="table-note">Canadian fees are for 8 or 16 classes a month (Tafseer 12). Australian fees: Qaida, Tajweed, Islamic Studies and Hifz are 16 classes a month, four a week; Tafseer is 12 a month, three a week. Each lesson is 30 minutes, live and one-to-one. Full terms on the <a href="/pricing/">pricing page</a>.</p>
    </div>
  </section>

'''
rep('  <!-- Learners -->\n', COMPARE + '  <!-- Learners -->\n')

GLOSS = '''  <!-- Glossary -->
  <section class="section section-tint" id="terms" aria-labelledby="h-terms">
    <div class="container narrow">
      <h2 id="h-terms">Quran Learning Terms Explained: Qaida, Tajweed, Hifz, Tafseer and Ijazah</h2>
      <p>New to online Quran learning? These are the words you will meet when you search for Quran classes, Quran teachers and Quran courses online, each explained in plain English.</p>
      <dl class="course-list">
        <div><dt>What is Noorani Qaida?</dt><dd>Noorani Qaida is a beginner&rsquo;s primer for reading Arabic as it is written in the Quran. It teaches the letters, their sounds, how letters join, and the short vowel marks, so that a child or adult can read the Quran without help. Most students begin here. See the <a href="/courses/noorani-qaida/">Noorani Qaida course</a>.</dd></div>
        <div><dt>What is Tajweed?</dt><dd>Tajweed is the set of rules for reciting the Quran correctly. It covers where each letter is pronounced (the makharij), how long a vowel is held (Madd), nasal sounds (Ghunnah) and where to pause (Waqf). Correct Tajweed protects the meaning of a word. See <a href="/courses/quran-reading-tajweed/">Tajweed classes online</a>.</dd></div>
        <div><dt>What is Hifz?</dt><dd>Hifz is memorising the Quran. A student learns a new portion (sabaq), revises recent portions (sabqi) and old portions (manzil) every day. A person who has memorised the whole Quran is called a Hafiz, or a Hafiza for a woman. See the <a href="/courses/quran-memorization-hifz/">online Hifz course</a>.</dd></div>
        <div><dt>What is Tafseer?</dt><dd>Tafseer is the explanation of the Quran: the meaning of words, the context in which a passage was revealed, and the lessons drawn from it. Classical works such as Tafsir Ibn Kathir are used. It suits students who can already read. See <a href="/courses/quran-tafseer/">online Tafseer classes</a>.</dd></div>
        <div><dt>What is Quranic Arabic?</dt><dd>Quranic Arabic is the Arabic of the Quran: its core vocabulary and grammar, taught through Nahw (how sentences are built) and Sarf (how words change form), so that you can follow what you recite. See the <a href="/courses/quranic-arabic/">Quranic Arabic course</a>.</dd></div>
        <div><dt>What are Ijazah and sanad?</dt><dd>An Ijazah is a teacher&rsquo;s formal permission to teach the Quran, and a sanad is the documented chain of teachers behind that recitation, reaching back to the Prophet &#65018;. Every QuranlyHub teacher holds an Ijazah with a documented sanad. Meet <a href="/our-teachers/">our teachers</a>.</dd></div>
      </dl>
    </div>
  </section>

'''
rep('  <!-- H2-6 Time zones -->\n', GLOSS + '  <!-- H2-6 Time zones -->\n')

# two more FAQs (HTML + JSON-LD)
NEWQ = [('What are Al Quran classes?', 'Al Quran classes is another spelling for Quran classes: lessons in reading, reciting, memorising or understanding the Quran. At QuranlyHub they are live and one-to-one on Zoom, with an Ijazah-certified teacher, for children from age 4 and for adults.'),
        ('Is there an online Quran academy for beginners?', 'Yes. QuranlyHub is an online Quran academy that starts beginners with Noorani Qaida, then moves to Tajweed, Hifz, Tafseer or Quranic Arabic. Adults and new Muslims can start from zero, and the first trial lesson is free.')]
chev = re.search(r'(<svg class="icon faq-chevron".*?</svg>)', s, re.S).group(1)
n0 = len(re.findall(r'class="faq-item', s)); html_items = ''
for k, (q, a) in enumerate(NEWQ, n0 + 1):
    html_items += (f'        <div class="faq-item">\n          <button class="faq-q" aria-expanded="false" aria-controls="faq-a{k}" id="faq-q{k}"><span>{q}</span>{chev}</button>\n'
                   f'          <div class="faq-a" id="faq-a{k}" role="region" aria-labelledby="faq-q{k}"><p>{a}</p></div>\n        </div>\n')
i = s.index('id="faq"'); j = s.index('</div>\n    </div>\n  </section>', i)
s = s[:j] + html_items.rstrip('\n') + '\n      ' + s[j:]
ld = ''.join(f',\n    {{"@type": "Question", "name": "{q}", "acceptedAnswer": {{"@type": "Answer", "text": "{a}"}}}}' for q, a in NEWQ)
m = re.search(r'("acceptedAnswer": \{"@type": "Answer", "text": "[^\n]*"\}\})\s*\n\s*\]\s*\n\}\s*\n</script>', s)
assert m, 'faq ld end'
s = s[:m.end(1)] + ld + s[m.end(1):]
# entity schema
ENT = ',\n      "about": [{"@type": "Thing", "name": "Quran", "sameAs": "https://en.wikipedia.org/wiki/Quran"}, {"@type": "Thing", "name": "Tajweed", "sameAs": "https://en.wikipedia.org/wiki/Tajwid"}, {"@type": "Thing", "name": "Tafsir", "sameAs": "https://en.wikipedia.org/wiki/Tafsir"}, {"@type": "Thing", "name": "Ijazah", "sameAs": "https://en.wikipedia.org/wiki/Ijazah"}]'
rep('"inLanguage": "en",', '"inLanguage": "en"' + ENT + ',')
open(p, 'w', encoding='utf8').write(s)
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S): json.loads(blk)
print('ok; faq items', len(re.findall(r'class="faq-item', s)))
