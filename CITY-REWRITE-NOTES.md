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
- Skills: I first read only `seo-audit` (for the audit). I read `copywriting`, its `references/ai-tells.md`, `programmatic-seo`, and `seo-audit/references/ai-writing-detection.md` and `local-seo-pages-and-measurement.md` only AFTER the first rewrite, and corrected the pages against them (see next section). `schema` and `site-architecture` were not read; the FAQPage JSON-LD was kept in sync with the visible FAQs by the build script, not by following the `schema` skill.

## Checked against the repo's writing guidelines (second pass)
Rules taken from `copywriting` + `ai-tells.md`, `ai-writing-detection.md`, `programmatic-seo`, and the local-pages reference.
- No em or en dashes in the page copy (0 found). No "robust/seamless/leverage/unlock/delve" type vocabulary (0). No "Whether you are X, Y or Z" openers (0; one "whether you want a male or female teacher" remains in the kept trial section from the live site).
- Fixed contrast reveals ("not X, Y") that I had written: Toronto (2), Calgary (1), Ottawa (1), and filler "very" (5), plus stock phrases ("spoilt for places", "heart of the community").
- Swap test: the same "when does the sun set" FAQ sat on most pages, and the same "female teacher available" sentence on four. Replaced with 45 distinct FAQs (3 per city, none repeated) and one pointer sentence linking to `/female-quran-teacher-canada/`, which also gives that page 15 inbound links.
- Claims must be supportable: removed promises your site does not make (moving or pausing lessons). Facts not on your site were not added; unverified items are listed below.
- Local-pages rule (no fake branches, state it is a service area): copy says lessons are online on Zoom and never implies an office or staffed branch.
- Still weak against the rules: "Adults/children can book early or late" style lines are close to identical in several cities (a swap-test miss); about 15% of sentences repeat on 2 or more pages. The intro "decompose and lock" and "read aloud" steps were done by me alone, not by a native reader. Have someone read two pages aloud before publishing.

## What changed on each page
Title (about 44 chars), meta description, H1, hero lead, community, one or two city-specific sections, lesson times with computed sunrise/sunset and the gap to Pakistan, nearby-city links with a sources line, a short courses paragraph, and two to four city-specific FAQs (with matching FAQPage JSON-LD). The old shared "cost" and "adults" sections are replaced by a pointer to `/pricing/` so the refund/cancellation terms live in one place.

## Caught while verifying
- The live Winnipeg page said Winnipeg uses CST/CDT and Pakistan is 10 or 11 hours ahead. Manitoba moved to MBT (UTC-5) all year from 1 Nov 2026 (gov.mb.ca/timechange), so Pakistan is 10 hours ahead all year. The rewritten page says this.
- I first wrote several lines promising lessons can be moved or paused. Your pricing page says a lesson missed by the student is not made up, so I removed them.
- Time zones checked against government pages: Alberta (ABT, UTC-6 all year from 1 Nov 2026), BC (UTC-7 all year since March 2026), Manitoba (above). Ontario, Quebec and Nova Scotia still change clocks. The existing Calgary, Edmonton, Vancouver and Surrey claims were already correct.

## Please re-verify before publishing (copied from your live site, not re-checked by me)
Census counts and shares for each city; mosque names, street names and founding years (Jami Mosque 1969, Islamic Foundation of Toronto 1969, ISNA 1982, London Muslim Mosque 1964, Ottawa Mosque 1975, Al Rashid 1938/1982, Pioneer Mosque 1975, Winnipeg Central 2004, Manitoba Grand 2007, Windsor Mosque 1993, Khadijah Masjid 2002, Al-Masjid Al-Jamia 1965, and the others); Akram Jomaa "largest Islamic centre in Western Canada" and "more than 25,000 Muslims"; Khadijah "more than 1,000 worshippers". Sunrise/sunset are computed approximations for 21 Dec 2026 and 21 Jun 2027 and the pages say "about".

## Other fixes (second pass, in `rewritten/`, built by `tools/fix_pages.py`)
- `/female-quran-teacher-canada/`: the button was `href="{WA}"` with a `{WA_ICON}` placeholder; both now use the same WhatsApp link and icon as the other pages. The link to the non-existent `/online-quran-classes-st-johns/` is removed (text stays, no page is invented). Meta description cut from 179 to 151 characters.
- Stale time-zone claims fixed on the home, female-teacher and kids pages: Winnipeg (10 hours all year), Calgary and Edmonton (11 hours all year, Alberta Time), Vancouver and Surrey (12 hours all year), plus the "daylight saving" paragraphs. The kids page also said BC stopped changing clocks while its table still showed 13/12 hours; now consistent.
- Titles over 60 characters shortened on 11 pages (home, about-us, contact, pricing, free-trial, three course pages, two free-resources pages, Ontario hub). Each change touches only `<title>`, `og:title` and the JSON-LD name (6 changed lines per page). The home title is now "Quran Classes Near Me in Canada | QuranlyHub"; "Online Quran Classes" stays in the H1.

## Province hubs and internal links (third pass; `tools/build_hubs.py`, `tools/link_pass.py`, rebuild all with `tools/build_all.sh`)
Rules from the `site-architecture` skill (read this time): hub-and-spoke, no orphans, descriptive anchors, breadcrumbs, 3-click rule.
- New `/online-quran-classes-canada/`: location index. Province, city pages, clock and Pakistan gap in one table, then a short list per province. Linked from the footer "Learners" column of all 41 pages, so every city page is two clicks from any page.
- New `/online-quran-classes-alberta/` and `/online-quran-classes-british-columbia/` (two cities each) and a rewritten `/online-quran-classes-ontario/` (eight cities, comparison table by census share and masjid). Each hub has its own facts and a compared-cities table; similarity to any city page is 0.14-0.19.
- No hub for Quebec, Manitoba or Nova Scotia: one city each, so a hub would only repeat the city page (the programmatic-seo and local-pages references say consolidate when a variant adds nothing). Those cities link to the Canada page instead.
- Each city page has a "Nearby cities" paragraph with a link up to its hub (or the Canada page) and sideways to real neighbours.
- Home page: city names in the time-zone table are now links, plus a "Find your city" line to the index and the three hubs.
- `sitemap.xml` in `rewritten/` adds the three new URLs and sets lastmod 2026-11-30 on the city pages.
- Inbound internal links per city page went from 1-2 (weakest) to 3 or more (Winnipeg, Halifax lowest at 3; most are 43 because of the footer). No orphan pages across the 44 pages. Link check: no broken internal links (the six `quranlyhub.com` article links on one page are external).
- Breadcrumbs now show the hierarchy (Home > Quran Classes in Canada > Ontario > Toronto) in both the visible trail and the BreadcrumbList JSON-LD, while the URLs stay flat. The site-architecture skill prefers breadcrumbs that mirror the URL path, but moving 15 indexed URLs to `/online-quran-classes/ontario/toronto/` needs 301s and risks ranking and backlink loss for a small gain, so I left the URLs alone. Google reads breadcrumb markup independently of the URL.
- FAQ markup: the `schema` skill says Google stopped FAQ rich results in May 2026 (I did not verify that independently). The FAQPage JSON-LD on city pages is harmless but earns no rich result. The hubs have no FAQ markup.

## Second read of the repo guidelines (what it changed)
After a fuller read of `programmatic-seo`, `local-seo.md` and `schema` I made these changes: removed "near me" from the city H2s (the business is online-only, and the local-seo reference says not to imply a branch; the pages say lessons are on Zoom); added `areaServed: Canada` to the hub Organization markup; added the missing checks below.
- programmatic-seo "over-generation / no search demand": I have no search-volume data for the 15 cities. After indexing, check Search Console impressions per city page for 4 to 8 weeks. Merge or noindex any city page with no impressions and no clicks, instead of keeping it for completeness.
- Keyword cannibalization: each hub targets the province, each city page its city, so queries do not overlap. Watch Search Console for a hub and a city page swapping places on the same query.
- Not read: `ai-seo`, `content-strategy`, `copy-editing`, `copywriting/references/copy-frameworks.md`. The copy was not run through `copy-editing`.

## Full pass against the repository (fourth pass)
Read in full this time: `seo-audit` (+ ai-writing-detection, local-seo, local-pages), `copywriting` (+ ai-tells), `copy-editing`, `programmatic-seo` (+ playbooks, Locations), `site-architecture`, `schema`, `ai-seo` (structure and authority pillars, "What NOT to Do"), `content-strategy`. Skimmed only: `natural-transitions.md` (marketing pages should start with the content, which they do), `copy-frameworks.md`, `ai-seo/references/*`. There is no `.agents/product-marketing.md` in your repo, so no product context file was available.

What the repo rules changed in the pages:
- Swap test (copywriting, copy-editing Specificity sweep): removed the "For children, adults and sisters" block from every city page. Its sentences were the same on every page with only the masjid names changed. The masjid-pairing idea stays where it is city-specific, inside each city's FAQ. A short pointer to the female-teacher page stays.
- Uneven density (ai-tells "perfect balance"): city pages no longer share one skeleton. Surrey, Halifax and Winnipeg have no "near me"-style section (their extra section carries the local content); Winnipeg has 2 FAQs, Toronto, Mississauga and Montreal have 4, the rest 3.
- ai-tells fixes: colon reveals, a negation list ("no fuel, no scraping a windshield, and no waiting for a bus") and contrast reveals rewritten; label colons in headings and "Sources:" lines kept on purpose. 0 em or en dashes, 0 stock vocabulary in page copy.
- ai-seo authority pillar: every city page, hub and the Canada index now ends with a sources line naming Statistics Canada (2021 Census) and, where clocks changed, the Alberta, BC and Manitoba government pages as links, plus "Last updated 30 November 2026". No quotes or testimonials were invented (the pillar suggests quotes; I have none from you).
- ai-seo "What NOT to Do": copy is for people, not chopped into fragments for AI; no separate "AI version" exists.
- Locations playbook value requirements (real local data, local providers, location-specific regulation): met by masjid names and streets, census counts, and each province's clock rules. Not met: map integration and pricing per location (your fees are national).
- content-strategy output: `KEYWORD-MAP.md` lists one primary keyword and stage per page, with the cannibalization rule. It has no volume data.
- Not done: a `copy-editing` Seven Sweeps pass by a second reader, and any "Prove It" evidence such as testimonials or a teacher bio on city pages, which needs real material from you (`[NEED: proof]`).

## Not done / for you to decide
- Pages still listing "Mountain" or "Central" as zone names in running text (course pages, hifz-for-adults, home) are not wrong enough to change, but Alberta Time and Manitoba Time are the correct names now.
- I confirmed the clock rules for Ontario, Quebec and Nova Scotia only. New Brunswick, PEI and Newfoundland are not checked, so the pages name only the three confirmed provinces.
- `/online-quran-classes-st-johns/` does not exist. Build it only if you have real local facts for it.
- I could not load pages in a browser, so check the new table and headings on one page first.
- The Ontario hub page body still carries the old shared text and the Ontario-wide census paragraph.
- `quranlyhub.org` (apex) returned 502 through my network; I used `www`. Confirm the apex works.
