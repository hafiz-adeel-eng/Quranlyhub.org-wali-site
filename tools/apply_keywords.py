"""Apply keyword-targeted titles, meta descriptions and H1s from the Keyword Planner export (see KEYWORD-MAP-v2.md).
Replaces every occurrence of the old title/description (meta, Open Graph, JSON-LD) so they stay consistent.
Usage: python3 -I tools/apply_keywords.py site"""
import sys, re, html
D = sys.argv[1]
M = {
 '/': ('Online Quran Classes & Quran Lessons Online | QuranlyHub',
       'Online Quran classes for kids and adults in Canada, Australia and worldwide. Live one-to-one Quran lessons online with Ijazah teachers. Free trial.',
       'Online Quran Classes for Kids and Adults: Live One-to-One Quran Lessons Online'),
 '/courses/quran-memorization-hifz/': ('Online Hifz Course | Memorize Quran Online | QuranlyHub',
       'Online Hifz course for kids and adults: memorize Quran online, one-to-one with a Hafiz teacher. Sabaq, sabqi, manzil. From CAD 42.72 or AUD 60. Free trial.',
       'Online Hifz Course: Memorize Quran Online with Sabaq, Sabqi and Manzil'),
 '/courses/quran-reading-tajweed/': ('Tajweed Classes Online | Learn Quran Online | QuranlyHub',
       'Online Tajweed classes: learn to read the Quran with Tajweed, one-to-one with an Ijazah-certified teacher. Kids and adults, beginners welcome. Free trial.',
       'Tajweed Classes Online: Learn Quran Online with Tajweed, Live One-to-One'),
 '/courses/noorani-qaida/': ('Noorani Qaida Online | Learn to Read Quran Online',
       'Learn to read the Quran online for beginners with Noorani Qaida: one-to-one live lessons for kids from age 4 and for adults. Free trial class.',
       'Noorani Qaida Online: Learn to Read Quran Online for Beginners'),
 '/courses/quran-tafseer/': ('Online Tafseer Classes | Quran Tafseer Course',
       'Online Quran Tafseer course: understand the meaning, context and lessons of each passage, one-to-one on Zoom with an MPhil-qualified teacher. Free trial.',
       'Online Tafseer Classes: Quran Tafseer Course, Live One-to-One'),
 '/courses/quranic-arabic/': ('Quranic Arabic Course Online | Learn Quranic Arabic',
       'Learn Quranic Arabic online: root words, Nahw and Sarf, built on the vocabulary of the Quran. One-to-one lessons for adults and teens. Free trial class.',
       'Quranic Arabic Course Online: Understand the Quran in Its Own Words'),
 '/courses/islamic-studies/': ('Islamic Studies Classes Online | Salah, Seerah, Fiqh',
       'Online Islamic Studies classes for kids and adults: Salah, Wudu, daily duas, Seerah, Fiqh and Akhlaq. Live one-to-one lessons on Zoom. Free trial class.',
       'Islamic Studies Classes Online for Kids and Adults: Salah, Seerah and Fiqh'),
 '/quran-classes-for-kids/': ('Quran Classes for Kids Near Me | Online Quran Tutor',
       'Online Quran classes for kids from age 4: one-to-one live lessons with a patient, Ijazah-certified Quran tutor. Noorani Qaida, Tajweed and Hifz. Free trial.',
       'Quran Classes for Kids Near Me: Online Quran Tutor for Children, One-to-One'),
 '/quran-classes-for-adults-in-canada/': ('Online Quran Classes for Adults | Learn Quran Online',
       'Online Quran classes for adults and beginners: learn to read the Quran, fix Tajweed or start Hifz, one-to-one on Zoom at times that fit work. Free trial.',
       'Online Quran Classes for Adults: Learn Quran Online from Zero to Tafseer'),
 '/female-quran-teacher-canada/': ('Female Quran Teacher Near Me | Online Quran for Ladies',
       'Online Quran classes for ladies and girls with a female Quran teacher: one-to-one on Zoom with a Hafiza or Alima, at no extra cost. Free trial class.',
       'Female Quran Teacher Near Me: Online Quran Classes for Ladies and Girls'),
 '/pricing/': ('Quran Classes Price | Online Quran Course Fees',
       'Online Quran classes fees: from CAD 42.72 a month in Canada or AUD 50 in Australia. One-to-one live lessons, no joining fee, one free trial class.',
       'Online Quran Classes Price: Fees from CAD 42.72 (Canada) or AUD 50 (Australia) a Month'),
 '/free-trial/': ('Free Online Quran Classes Trial | QuranlyHub',
       'Book one free 30-minute online Quran trial class: a real one-to-one lesson with an Ijazah-certified teacher. No card needed. Kids and adults welcome.',
       'Free Online Quran Class: Book One Free 30-Minute Trial Lesson'),
 '/our-teachers/': ('Our Quran Teachers | Quran Teaching Online',
       'Meet our Quran teachers: Ijazah-certified, one-to-one Quran teaching online for kids and adults. Hafiz and Hafiza teachers. Free trial class.',
       'Our Quran Teachers: One-to-One Quran Teaching Online for Every Student'),
 '/about-us/': ('About QuranlyHub | Online Quran Academy',
       'QuranlyHub is an online Quran academy teaching live one-to-one Quran classes to kids and adults in Canada, Australia and worldwide. Meet our founder.',
       'About QuranlyHub: An Online Quran Academy with Live One-to-One Teachers'),
}
for u, (t, d, h) in M.items():
    f = D + u + 'index.html'; s = open(f, encoding='utf8').read()
    ot = html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1)).strip()
    od = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
    assert len(t) <= 60 and len(d) <= 160, (u, len(t), len(d))
    s = s.replace(html.escape(ot, quote=False), html.escape(t, quote=False)).replace(od, html.escape(d, quote=True) if '&' in d else d)
    m = re.search(r'(<h1[^>]*>).*?(</h1>)', s, re.S); assert m and s.count('<h1') == 1, u
    s = s[:m.start()] + m.group(1) + html.escape(h, quote=False) + m.group(2) + s[m.end():]
    open(f, 'w', encoding='utf8').write(s); print('ok', u, len(t), len(d))
