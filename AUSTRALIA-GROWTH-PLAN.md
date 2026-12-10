# Australia + global repositioning: plan, GSC reading, competitor analysis (10 Dec 2026)

Skills used from `hafiz-adeel-eng/SEO-Skills-`: `ai-seo` (answer blocks, extractable tables, FAQ, llms.txt, per-engine index check), `programmatic-seo` (one strong location page first, no template swaps), `schema` (Service, Offer in AUD, BreadcrumbList, FAQPage as page description only), `seo-audit` (title/description length, headings, internal links), `site-architecture` (country hubs: Canada, Australia).

## 1. What Search Console says (last 28 days, export of 10 Dec 2026)
| Metric | Value |
|---|---|
| Clicks / impressions | 8 / 234 (first impression 14 Nov, one day after the domain was registered on 13 Nov) |
| Average position by page | home 44.7, Hifz course 66.7, Ottawa 39.9, female teacher 32.8 |
| Countries | Canada 144 impressions at position 55; Pakistan 25 impressions, 6 clicks, position 10; Australia 6 impressions at position 36.5 |
| Top query | "online hifz course" 35 impressions at position 84; other Hifz queries add about 20 more |
| Trend | impressions rose from about 5 a day (mid-Nov) to 15 to 30 a day in December |

Reading: the site is four weeks old. Positions 40 to 90 are normal for a new domain with no backlinks, and impressions are rising. Nothing is "broken": the problem is zero authority and zero links, not a technical fault (the checker passes 45 of 45 pages). The one clear early signal is **Hifz**: it is the biggest impression source and the page sits at position 67, so the Hifz course page and a Hifz guide are the best place to push first. Pakistan clicks (6 of 8) are probably people who know the site; do not read them as demand.

Not available: the Windsor Search Console connector only holds `quranlyhub.com` and `hobartappliancecare.com`, so I used your export. Add `quranlyhub.org` as a Domain property and connect it if you want automatic reports.

## 2. Competitor analysis: online Quran classes in Australia
Method: web searches for "online Quran classes Australia", Sydney/Melbourne, Hifz, plus one direct fetch of tarteelequran.com.au. Kalimah Center, Quran Class, Kanzol and others refused or blocked automated fetches (HTTP 406/404), so for them I only have search-result snippets. Treat provider claims as unverified.

| Competitor | What I saw | Gap we can use |
|---|---|---|
| Kalimah Center (many city pages: Sydney, Melbourne, Canberra, kids, adults) | Native Arabic tutors, male and female, free trial with enrolment. Prices shown in GBP on one page (GBP 2 a group session, GBP 8 an hour private), AUD 4 a session on another, AUD 25 and 60 an hour on a third | Contradictory currency and price. We show one clear AUD price |
| TarteeleQuran (.com.au) | About 1,300 words, 86 images, no table, no FAQ markup, one mention of Sydney and two of Melbourne | Thin local content; no time-zone help, no census facts |
| Quran Class, Kanzol, Super Muslim, Al-Dirassa, Imam Ali College | Generic "Australia" pages; free trial, male and female tutors, Qaida, Tajweed, Hifz | No Urdu or Pakistani-family angle, no school-term or daylight-saving content |
| Preply and Superprof (marketplaces) | Many individual Sydney and Melbourne tutors; Preply lists roughly USD 3 to 40 or more per lesson | Quality varies; no continuity guarantee. We offer one teacher, fixed monthly price |
| Al-Siraat (Victorian school Hifz program) | School-based, entry criteria | Different audience (enrolled students) |

Where our page wins: (1) a clock table for all Australian zones against Pakistan time, with the point that Australian after-school hours are the Pakistani daytime; (2) ABS Census facts with sources; (3) Urdu and Pakistani-family angle (89,633 Pakistan-born, 111,000+ Urdu speakers); (4) AUD prices in one table and in Offer schema; (5) Australian school terms, summer-holiday Hifz block, Ramadan 2027 in Term 1; (6) honest child-safety statement.

## 3. What was changed
- `/online-quran-classes-australia/` (about 3,200 words, 5 images, 3 tables, 9 FAQs, Service/Offer/FAQ/Breadcrumb schema).
- Home page opened to all countries: title, description, H1, intro, country chooser (Canada, Australia, elsewhere), headings, AUD fees, time-zone note, FAQ and schema. Canada content stays in labelled sections.
- Site-wide: Australia and Canada in the Locations menu, "Quran Classes in Australia" in the footer, neutral footer text, sitemap (45 URLs), `llms.txt`.
- Build scripts: `tools/build_australia.py`, `tools/build_global_home.py`, `tools/add_australia_links.py`. `site/` is now the source of truth for the live pages.

## 4. What I need from you
1. **AUD plans:** how many lessons a month do AUD 50 / 60 / 80 include (8? 16? three days a week for Tafseer?). The page says "per month" and 30-minute lessons but no class count. Also the AUD price for Quranic Arabic, which the page says to ask for.
2. **Time slots:** can teachers cover Australian early mornings (before 8 am Sydney is the middle of the night in Pakistan)? The page says it depends on the teacher.
3. **Payments:** the page says bank transfer with the AUD amount confirmed first. Do you have an Australian-friendly method (Wise, PayPal, card link)? It would lift conversions.
4. **Proof:** real reviews or short video testimonials from Australian students (with permission), teacher photos and short bios with Ijazah details. Nothing on the page is invented, so this is the biggest trust gap.
5. **Contact:** an Australian WhatsApp or phone number if you have one; the site shows only +92.
6. **Search Console and Bing:** add `quranlyhub.org` as a Domain property, submit the sitemap, and add the site to Bing Webmaster Tools (ChatGPT and Copilot use the Bing index). Also give me GA4 or GTM access if you want conversion tracking per country.
7. **Links:** permission to start outreach (Pakistani and Muslim community pages in Australia, Islamic school directories, your teachers' social profiles, a YouTube channel). Links are the main thing missing for ranking.
8. **Deploy:** the Cloudflare Pages project `quranlyhub-org` deploys from `main`. I pushed to the working branch only. Tell me to publish to `main`, or merge it yourself.
9. **Next pages:** after 4 to 6 weeks of data, decide whether Sydney and Melbourne get their own pages. I did not add city pages now, to avoid thin or duplicate content.

## 5. 30-day plan
| Week | Action |
|---|---|
| 1 | Deploy, submit sitemap in Google and Bing, request indexing for home, Australia, Hifz, Canada. Fill items 1 to 6 above |
| 2 | Hifz push: expand the Hifz course page and the memorise-at-home guide; add three Australian reviews; first 10 community links |
| 3 | Review GSC by country and query; fix titles Google rewrites; add Quranic Arabic AUD price |
| 4 | Decide on Sydney and Melbourne pages from impressions; test 10 AI prompts (below) in ChatGPT, Perplexity, Google AI Mode and record whether QuranlyHub is cited |

AI prompts to track: "online Quran classes Australia", "Quran teacher for kids Sydney online", "online Hifz classes Australia", "Urdu speaking Quran teacher Australia", "how much do online Quran lessons cost in Australia".

## 6. Verified and not verified
Verified from sources: 813,392 Muslims (3.2%), 684,002 Hindus (2.7%) (ABS release); 89,633 Pakistan-born, 92.2% Islam (ABS QuickStats); Urdu speakers more than 111,000, up more than 60% (SBS, second-hand); all clock offsets computed from UTC; page passes the checker (45 of 45), renders without script errors at desktop and 390 px width.
Not verified: Ramadan 2027 timing (I wrote only "Term 1"); school-term start and end dates beyond "late January or early February to mid-December"; competitors' current prices; your AUD plan details (item 1); the statement that WWCC is state-issued (general knowledge, check a state page before relying on it).

## 7. Re-verification pass (10 Dec 2026)
Tool: `tools/audit_site.py site` (titles, descriptions, H1, canonical, JSON-LD, every internal link and anchor, images, duplicate titles and descriptions, FAQ schema against visible FAQ, sitemap against disk). Result: 45 of 45 pages clean after fixes.
Fixed:
- Six pages (about, contact, free trial, pricing, safeguarding, our teachers) had a menu link to `#pricing` with no such anchor; it now goes to `/pricing/`.
- Removed statements on the Australia and home pages that I could not support: a quoted "many parents tell us" remark, "most of our students in Australia are 4 to 14", "most families book 4 to 7:30 pm", "most of our families are in Canada and Australia", and generalisations about migrants and competitors. The "largest non-Christian religion" claim is now "larger than Hinduism (684,002, 2.7%)", which the ABS release states.
- Pricing page and the six course pages now carry the AUD fees; they stay Canada-targeted on purpose, because they hold the Canada rankings and the Hifz impressions.
Checked against sources: Canada 1,775,715 Muslims, 4.9% (Statistics Canada). Not checked against Statistics Canada: city counts such as Toronto 626,010 and Montreal 365,675 (found only in a secondary source); mosque names and founding years on city pages; competitor prices quoted on the home page (Ihsan, Jamia Fatima Tu Zahra, Noor Ul Quran, OQTutor); the 10% second-child discount and refund rules (taken from your existing pages).

## 8. City pages, 16-class plan, WhatsApp text (10 Dec 2026, later)
- New pages: `/online-quran-classes-sydney/`, `/online-quran-classes-melbourne/`, `/online-quran-classes-brisbane/` (about 2,100 to 2,200 words each). Each has its own ABS figures (Greater Capital City areas: Muslims Sydney 329,566, Melbourne 258,250, Brisbane 46,604; Pakistan-born 31,025, 29,067, 4,897), its own daylight-saving or no-daylight-saving story, calculated sunrise and sunset, state school terms, an example four-lessons-a-week timetable, local mosque facts, and six local FAQs. About 57 to 60% of each page's 5-word sequences appear on no other city page; the rest is the shared course cards, price cards and trial block. Built by `tools/build_au_cities.py`, shared blocks in `tools/au_blocks.py`.
- Plan wording: AUD fees are for 16 classes a month, four a week (per class about AUD 3.13, 3.75 and 5). Applied to Australia page, city pages, home page, pricing page, course pages, schema and `llms.txt`. I applied 16 classes to Tafseer too; confirm, because the Canadian Tafseer plan is 12 classes.
- Home page course cards now show the right fee per course (the Hifz card wrongly said AUD 50 after my first pass; fixed, plus Tafseer and Quranic Arabic lines). The Australia and city pages use the home page's course cards and price cards, in AUD.
- WhatsApp: the message pre-filled in every WhatsApp button (header, hero, price cards, mobile bar, floating icon) now names the place: Australia page "...trial class in Australia.", city pages "...in Sydney / Melbourne / Brisbane.", home page has no country, Canada pages still say Canada.
- Layout fix: between 1025 and 1240 px wide the header was wider than the screen and the Book Free Trial button was cut off on every page (it also happened before my changes). CSS tightened; stylesheet version bumped to v=50 so caches refresh.
- Facts used on city pages: NSW and Queensland 2027 term dates from the state education departments; Victoria described only as "late January to mid-December" (I found its dates only on a third-party calendar); Holland Park Mosque "generally described as Queensland's oldest" (sources disagree on the founding date, so no year is stated as fact beyond its own centenary title); Preston Mosque 1975 to 1976 and Al-Siraat Hifz program from search results, not checked on the originals; Lakemba Mosque year omitted because sources conflict (1972 vs 1977).

## 9. Keyword pass (10 Dec 2026)
Keyword Planner CSV applied: titles, descriptions and H1 on 14 pages (`tools/apply_keywords.py`), home entity table and glossary plus 2 FAQs (`tools/add_home_semantics.py`), "Quran classes near me" sections on Australia and the three city pages, extra FAQs and entity schema on the Australia page. See `KEYWORD-MAP-v2.md`. Audit: 48 pages, 0 issues. Limits: volumes are Pakistan-market and bucketed.
