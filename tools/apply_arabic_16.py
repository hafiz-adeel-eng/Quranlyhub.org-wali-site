import glob
files = glob.glob('site/**/*.html', recursive=True) + ['site/llms.txt'] + glob.glob('tools/au_blocks.py') + ['tools/build_australia.py', 'tools/build_au_cities.py']
R = [
 ('Noorani Qaida, Tajweed, Islamic Studies and Hifz are 16 classes a month', 'Noorani Qaida, Tajweed, Islamic Studies, Hifz and Quranic Arabic are 16 classes a month'),
 ('Qaida, Tajweed, Islamic Studies and Hifz are 16 classes a month', 'Qaida, Tajweed, Islamic Studies, Hifz and Quranic Arabic are 16 classes a month'),
 ('AUD 90 a month &middot; one-to-one on Zoom', 'AUD 90 a month &middot; 16 classes, 4 a week &middot; 30-minute lessons'),
 ('The fee is <strong>AUD 90 a month</strong>, in Australian dollars, for one-to-one lessons on Zoom.', 'The fee is <strong>AUD 90 a month</strong>, in Australian dollars, for 16 classes a month (four a week) of 30-minute one-to-one lessons on Zoom.'),
 ('CAD 42.72 a month in Canada &middot; AUD 90 a month in Australia', 'CAD 42.72 a month in Canada &middot; AUD 90 a month in Australia'),
 ('<td>AUD 90</td>', '<td>AUD 90 (16 classes a month)</td>'),
]
c = {}
for f in files:
    s = o = open(f).read()
    for i, (a, b) in enumerate(R):
        n = s.count(a)
        if n and a != b: s = s.replace(a, b); c[i] = c.get(i, 0) + n
    if s != o: open(f, 'w').write(s)
print(sorted(c.items()))
