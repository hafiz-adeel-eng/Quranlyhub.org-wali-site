"""Shared building blocks for the Australia pages: the home page's course cards and price cards, in AUD."""
import re, html

WA = 'https://wa.me/923439486140?text=Assalamu%20alaikum%2C%20I%20want%20to%20book%20a%20free%20Quran%20trial%20class%20in%20Australia.'
TICK = '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"/></svg>'
# course order on the home page: qaida, tajweed, hifz, tafseer, arabic, islamic studies
AUD_META = ['AUD 50 a month &middot; 16 classes, 4 a week &middot; 30-minute lessons',
            'AUD 50 a month &middot; 16 classes, 4 a week &middot; 30-minute lessons',
            'AUD 60 a month &middot; 16 classes, 4 a week &middot; 30-minute lessons',
            'AUD 80 a month &middot; 12 classes, 3 a week &middot; lessons longer than 30 minutes',
            'AUD 90 a month &middot; 16 classes, 4 a week &middot; 30-minute lessons',
            'AUD 50 a month for basic Islamic Studies &middot; 16 classes, 4 a week']

def course_cards(home_html, heading='Online Quran courses you can take in Australia', sub='Six courses, one teacher at a time. Every course is taught live, one-to-one, on Zoom, with fees in Australian dollars.'):
    i = home_html.index('id="courses"'); j = home_html.index('</section>', i)
    block = home_html[home_html.rfind('<section', 0, i):j]
    arts = re.findall(r'<article class="card course-card">.*?</article>', block, re.S)
    assert len(arts) == 6, len(arts)
    out = []
    for a, m in zip(arts, AUD_META):
        out.append(re.sub(r'<p class="card-meta">.*?</p>', f'<p class="card-meta">{m}</p>', a, flags=re.S))
    return ('  <section class="section section-tint" aria-labelledby="h-au-courses">\n    <div class="container">\n'
            f'      <p class="section-label">Courses</p>\n      <h2 id="h-au-courses">{heading}</h2>\n      <p class="section-sub">{sub}</p>\n'
            '      <div class="card-grid">\n        ' + '\n        '.join(out) + '\n      </div>\n    </div>\n  </section>')

def price_cards(intro_h2='How much do online Quran classes cost in Australia?', label='Pricing in Australian dollars', where=''):
    def li(t): return f'<li>{TICK}{t}</li>'
    cards = [
        ('Foundations', None, 'AUD 50', ['Noorani Qaida', 'Quran reading with Tajweed', 'Basic Islamic Studies', '16 classes a month, 4 a week', 'About AUD 3.13 a class', '30-minute lessons on Zoom'], ''),
        ('Hifz', 'Most requested', 'AUD 60', ['Memorisation with sabaq, sabqi and manzil', 'Kids and adults, at a pace that fits school or work', '16 classes a month, 4 a week', 'About AUD 3.75 a class', '30-minute lessons on Zoom'], ' price-featured'),
        ('Tafseer', None, 'AUD 80', ['Meaning, context and lessons of each passage', 'For students who can already read the Quran', '12 classes a month, 3 a week', 'About AUD 6.67 a class', 'Lessons run longer than 30 minutes'], ''),
    ]
    h = ''
    for name, badge, amt, feats, cls in cards:
        b = f'          <p class="price-badge">{badge}</p>\n' if badge else ''
        h += (f'        <article class="price-card{cls}">\n{b}          <p class="price-name">{name}</p>\n          <p class="price-amount">{amt}</p>\n          <p class="price-per">a month</p>\n'
              f'          <ul class="price-features">\n            ' + '\n            '.join(li(f) for f in feats) + f'\n          </ul>\n          <a class="btn btn-gold btn-block" href="{WA}">Book Free Trial</a>\n        </article>\n')
    return (f'  <section class="section" id="pricing" aria-labelledby="pricing-label">\n    <div class="container">\n      <p class="section-label" id="pricing-label">{label}</p>\n'
            f'      <h2 id="h-price" style="text-align:center">{intro_h2}</h2>\n'
            '      <p style="text-align:center;max-width:46rem;margin:0 auto 1.5rem">The price on this page is the price you pay. There is no joining fee, no hidden charge, and no charge for the trial class.</p>\n'
            '      <div class="price-grid">\n' + h + '      </div>\n    </div>\n'
            '    <div class="container narrow">\n      <p>A second child in the same family gets 10% off. Fees are paid in advance, for the month ahead, by bank transfer; we send the details on WhatsApp once you decide to continue, and we confirm the exact amount in Australian dollars before you pay. You can cancel at any time. If your teacher misses a lesson, you get a makeup class. If your child misses a lesson, there is no makeup class. There is no refund if a student leaves on their own, but if a teacher cannot continue for a personal reason, we refund the rest of that month&rsquo;s fee. Quranic Arabic costs AUD 90 a month in Australia. The full terms are on the <a href="/pricing/">pricing page</a>.</p>\n'
            + where + '    </div>\n  </section>')
