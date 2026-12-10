"""Tafseer AUD 80 = 12 classes a month (3 a week, lessons longer than 30 min); Quranic Arabic AUD 90 a month. Run from repo root."""
import re, glob
files = glob.glob('site/**/*.html', recursive=True) + ['site/llms.txt', 'tools/au_blocks.py', 'tools/build_australia.py', 'tools/build_au_cities.py']
NEW = ('AUD 60 for Hifz, AUD 80 for Tafseer and AUD 90 for Quranic Arabic. Noorani Qaida, Tajweed, Islamic Studies and Hifz are '
       '16 classes a month (four a week), and Tafseer is 12 a month (three a week)')
R = [
 (re.compile(r'AUD 60 for Hifz and AUD 80 for Tafseer(?:, each for 16 classes a month(?: \(four a week\)|, four a week)?)?'), NEW),
 ('Hifz costs AUD 60 a month and Tafseer costs AUD 80 a month. Each plan is 16 classes a month, four a week, and each lesson is 30 minutes, one-to-one on Zoom.',
  'Hifz costs AUD 60 a month, Tafseer costs AUD 80 a month and Quranic Arabic costs AUD 90 a month. Noorani Qaida, Tajweed, Islamic Studies and Hifz are 16 classes a month, four a week; Tafseer is 12 classes a month, three a week. Lessons are one-to-one on Zoom.'),
 ('AUD 60 for Hifz; AUD 80 for Tafseer', 'AUD 60 for Hifz; AUD 80 for Tafseer; AUD 90 for Quranic Arabic'),
 ("'30 minutes, 16 classes a month (four a week)'", "'30 minutes, 16 classes a month (four a week); Tafseer is 12 a month (three a week) and runs longer'"),
 ('30 minutes, 16 classes a month (four a week)</td>', '30 minutes, 16 classes a month (four a week); Tafseer is 12 a month (three a week) and runs longer</td>'),
 ('AUD 80 a month &middot; 16 classes, 4 a week &middot; 30-minute lessons', 'AUD 80 a month &middot; 12 classes, 3 a week &middot; lessons longer than 30 minutes'),
 ('Australian price on request &middot; 30-minute lessons', 'AUD 90 a month &middot; one-to-one on Zoom'),
 ("['Meaning, context and lessons of each passage', 'For students who can already read the Quran', '16 classes a month, 4 a week', 'About AUD 5 a class']",
  "['Meaning, context and lessons of each passage', 'For students who can already read the Quran', '12 classes a month, 3 a week', 'About AUD 6.67 a class', 'Lessons run longer than 30 minutes']"),
 ('CAD 100 (Canada) or AUD 80 (Australia) a month &middot; Tafseer', 'CAD 100 (Canada) or AUD 80 (Australia) a month &middot; Tafseer, 12 classes'),
 ('From CAD 42.72 a month in Canada &middot; Australian price on request', 'From CAD 42.72 a month in Canada &middot; AUD 90 a month in Australia'),
 ('<td>AUD 80</td></tr>\n        </tbody>', '<td>AUD 80 (12 classes a month)</td></tr>\n          <tr><td style="font-weight:700">Quranic Arabic</td><td>AUD 90</td></tr>\n        </tbody>'),
 ('Quranic Arabic is also taught in Australia; ask us for the Australian price when you book.', 'Quranic Arabic costs AUD 90 a month in Australia.'),
 ('Each plan is 16 classes a month, four a week.', 'Qaida, Tajweed, Islamic Studies and Hifz are 16 classes a month, four a week; Tafseer is 12 a month, three a week, with lessons longer than 30 minutes.'),
 ('The fee is <strong>AUD 80 a month</strong>, in Australian dollars, for 16 classes a month (four a week) of 30-minute one-to-one lessons on Zoom.',
  'The fee is <strong>AUD 80 a month</strong>, in Australian dollars, for 12 classes a month (three a week) of one-to-one lessons on Zoom. Tafseer lessons run longer than 30 minutes.'),
 ('Fees in Australia are in Australian dollars; ask us for the Quranic Arabic price when you book.', 'The fee is <strong>AUD 90 a month</strong>, in Australian dollars, for one-to-one lessons on Zoom.'),
 ("'quran-tafseer': ('Tafseer', 'AUD 80 a month')", "'quran-tafseer': ('Tafseer', 'AUD 80 a month')"),
 ('Tafseer\', None, \'AUD 80\'', 'Tafseer\', None, \'AUD 80\''),
 ('AUD 80 (Tafseer)', 'AUD 80 (Tafseer), AUD 90 (Quranic Arabic)'),
]
cnt = {}
for f in files:
    s = o = open(f).read()
    for i, (a, b) in enumerate(R):
        n = len(a.findall(s)) if hasattr(a, 'findall') else s.count(a)
        if n:
            s = a.sub(b, s) if hasattr(a, 'sub') else s.replace(a, b); cnt[i] = cnt.get(i, 0) + n
    if s != o: open(f, 'w').write(s)
print(sorted(cnt.items()))
