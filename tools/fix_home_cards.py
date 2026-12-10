"""Correct the per-course fee line on the home page course cards (CAD for Canada, AUD for Australia) and say what AUD buys.
Usage: python3 -I tools/fix_home_cards.py site/index.html"""
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf8').read()
NEW = ['From CAD 42.72 (Canada) or AUD 50 (Australia) a month &middot; 30-minute lessons',
       'From CAD 42.72 (Canada) or AUD 50 (Australia) a month &middot; 30-minute lessons',
       'From CAD 42.72 (Canada) or AUD 60 (Australia) a month &middot; 30-minute lessons',
       'CAD 100 (Canada) or AUD 80 (Australia) a month &middot; Tafseer',
       'From CAD 42.72 a month in Canada &middot; Australian price on request',
       'From CAD 42.72 (Canada) or AUD 50 (Australia) a month &middot; 30-minute lessons']
i = s.index('id="courses"'); j = s.index('</section>', i)
block = s[i:j]; it = iter(NEW)
block = re.sub(r'<p class="card-meta">.*?</p>', lambda m: f'<p class="card-meta">{next(it)}</p>', block, flags=re.S)
s = s[:i] + block + s[j:]
old = 'Australian families pay in AUD: <strong>AUD 50 a month</strong> for Noorani Qaida, Tajweed and basic Islamic Studies, <strong>AUD 60</strong> for Hifz and <strong>AUD 80</strong> for Tafseer.'
new = 'Australian families pay in AUD for 16 classes a month (four a week): <strong>AUD 50</strong> for Noorani Qaida, Tajweed and basic Islamic Studies, <strong>AUD 60</strong> for Hifz and <strong>AUD 80</strong> for Tafseer.'
assert s.count(old) == 1; s = s.replace(old, new)
for a, b in [('In Australia the fees are AUD 50 a month for Noorani Qaida, Tajweed and basic Islamic Studies, AUD 60 for Hifz and AUD 80 for Tafseer.',
              'In Australia the fees are AUD 50 a month for Noorani Qaida, Tajweed and basic Islamic Studies, AUD 60 for Hifz and AUD 80 for Tafseer, each for 16 classes a month, four a week.')]:
    assert s.count(a) == 2, s.count(a); s = s.replace(a, b)
open(p, 'w', encoding='utf8').write(s); print('ok')
