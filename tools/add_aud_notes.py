"""Add Australian (AUD) price notes to the pricing page and the six course pages, which stay Canada-targeted.
Usage: python3 -I tools/add_aud_notes.py site"""
import sys
D = sys.argv[1]
AU = '/online-quran-classes-australia/'
def insert_before_section(path, label_id, block):
    s = open(path, encoding='utf8').read()
    if 'id="h-aud"' in s: return False
    i = s.index(f'aria-labelledby="{label_id}"'); j = s.rfind('<section', 0, i)
    s = s[:j] + block + '\n' + s[j:]
    open(path, 'w', encoding='utf8').write(s); return True

pricing = f'''  <section class="section section-tint" aria-labelledby="h-aud">
    <div class="container narrow">
      <h2 id="h-aud">Prices for Australia – in Australian Dollars</h2>
      <p>Families in Australia pay in AUD, not CAD. The lesson is the same: 30 minutes, live and one-to-one on Zoom. Each plan is 16 classes a month, four a week.</p>
      <div class="table-wrap"><table aria-label="Australian prices">
        <thead><tr><th scope="col">Course</th><th scope="col">Price a month</th></tr></thead>
        <tbody>
          <tr><td style="font-weight:700">Noorani Qaida</td><td>AUD 50</td></tr>
          <tr><td style="font-weight:700">Quran reading with Tajweed</td><td>AUD 50</td></tr>
          <tr><td style="font-weight:700">Basic Islamic Studies</td><td>AUD 50</td></tr>
          <tr><td style="font-weight:700">Hifz (Quran Memorization)</td><td>AUD 60</td></tr>
          <tr><td style="font-weight:700">Tafseer</td><td>AUD 80</td></tr>
        </tbody>
      </table></div>
      <p>Quranic Arabic is also taught in Australia; ask us for the Australian price when you book. The second-child discount, payment terms and refund rules above apply in Australia too. See the <a href="{AU}">Australia page</a> for lesson times in every Australian time zone.</p>
    </div>
  </section>
'''
print('pricing', insert_before_section(f'{D}/pricing/index.html', 'h-covers', pricing))
PRICES = {'noorani-qaida': ('Noorani Qaida', 'AUD 50 a month'), 'quran-reading-tajweed': ('Quran reading with Tajweed', 'AUD 50 a month'),
          'quran-memorization-hifz': ('Hifz', 'AUD 60 a month'), 'quran-tafseer': ('Tafseer', 'AUD 80 a month'),
          'islamic-studies': ('Islamic Studies', 'AUD 50 a month for basic Islamic Studies'), 'quranic-arabic': ('Quranic Arabic', None)}
for slug, (name, price) in PRICES.items():
    txt = (f'Learning {name} in Australia? The fee is <strong>{price}</strong>, in Australian dollars, for 16 classes a month (four a week) of 30-minute one-to-one lessons on Zoom.'
           if price else f'Learning {name} in Australia? Fees in Australia are in Australian dollars; ask us for the {name} price when you book.')
    block = f'''  <section class="section" aria-labelledby="h-aud">
    <div class="container narrow">
      <h2 id="h-aud">{name} Classes in Australia</h2>
      <p>{txt} Lesson times for Sydney, Melbourne, Brisbane, Adelaide, Perth and Canberra, and the full Australian price list, are on the <a href="{AU}">Australia page</a>.</p>
    </div>
  </section>
'''
    print(slug, insert_before_section(f'{D}/courses/{slug}/index.html', 'h-faq', block))
