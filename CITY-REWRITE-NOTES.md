# City pages rewrite: quranlyhub.org (30 Nov 2026)

Drop-in replacements for the 15 pages `/online-quran-classes-<city>/` (Ontario hub left as is) are in `rewritten/online-quran-classes-<city>/index.html`. Each is the live page with its head, header, footer, pricing grid and trial section kept, and the body copy replaced. Rebuild any time with `tools/build_city_pages.py`, measure with `tools/measure.py`.

## Result (measured, 5-word-sequence similarity, city names masked)
| | Before (live) | After |
|---|---|---|
| Pair similarity, median / max | 0.82 / 0.94 | 0.26 / 0.33 |
| Text unique to the page | 1-8% | 41-61% (Toronto 61%) |
| Words per page | about 3,200 | about 770-1,030 |

The remaining shared text is the pricing grid, hero perks, the one-paragraph courses list and the trial section. Pages are about 75% shorter on purpose: the old length came from repeating the same sections in every city. If you want longer pages, add more local material, not the old shared sections.

## Guidelines applied (from your saved notes; I did not have your .com spec document)
- Every page has its own angle, built from that city's facts, not a name swap.
- Page copy in English only; replies to you in Roman Urdu.
- No invented facts: only facts already on your live site, official provincial time pages, or values I computed (sunrise/sunset). Nothing is marked `[NEED]` on the pages; things I could not confirm were left out and are listed below.
- I measured duplication and checked claims before reporting; promises your site does not make were removed.
- Skills used from `hafiz-adeel-eng/SEO-Skills-`: `seo-audit` (incl. International SEO and Local SEO references), `programmatic-seo` (unique value per location page, thin/duplicate content rules), `schema` (FAQPage kept in sync with visible FAQs), `site-architecture`.

## What changed on each page
Title (about 44 chars), meta description, H1, hero lead, community, a city-specific section, lesson times with computed sunrise/sunset and the gap to Pakistan, children/adults/female-teacher blocks, three city-specific FAQs (with matching FAQPage JSON-LD), and a short courses paragraph. The old shared "cost" and "adults" sections are replaced by a pointer to `/pricing/` so the refund/cancellation terms live in one place.

## Caught while verifying
- The live Winnipeg page said Winnipeg uses CST/CDT and Pakistan is 10 or 11 hours ahead. Manitoba moved to MBT (UTC-5) all year from 1 Nov 2026 (gov.mb.ca/timechange), so Pakistan is 10 hours ahead all year. The rewritten page says this.
- I first wrote several lines promising lessons can be moved or paused. Your pricing page says a lesson missed by the student is not made up, so I removed them.
- Time zones checked against government pages: Alberta (ABT, UTC-6 all year from 1 Nov 2026), BC (UTC-7 all year since March 2026), Manitoba (above). Ontario, Quebec and Nova Scotia still change clocks. The existing Calgary, Edmonton, Vancouver and Surrey claims were already correct.

## Please re-verify before publishing (copied from your live site, not re-checked by me)
Census counts and shares for each city; mosque names, street names and founding years (Jami Mosque 1969, Islamic Foundation of Toronto 1969, ISNA 1982, London Muslim Mosque 1964, Ottawa Mosque 1975, Al Rashid 1938/1982, Pioneer Mosque 1975, Winnipeg Central 2004, Manitoba Grand 2007, Windsor Mosque 1993, Khadijah Masjid 2002, Al-Masjid Al-Jamia 1965, and the others); Akram Jomaa "largest Islamic centre in Western Canada" and "more than 25,000 Muslims"; Khadijah "more than 1,000 worshippers". Sunrise/sunset are computed approximations for 21 Dec 2026 and 21 Jun 2027 and the pages say "about".

## Not done / for you to decide
- `{WA}` broken button and the St. John's 404 on `/female-quran-teacher-canada/` are not fixed here (separate page).
- Titles on the other pages (26 over 60 characters) are not changed.
- Internal linking from a province hub is not added yet; the four weakest city pages still need more inbound links.
- I could not load pages in a browser, so the new table and headings use the site's existing CSS; check the look on one page first.
- The Ontario hub page still carries the old shared text and the Ontario-wide census paragraph.
- `quranlyhub.org` (apex) returned 502 through my network; I used `www`. Confirm the apex works.
