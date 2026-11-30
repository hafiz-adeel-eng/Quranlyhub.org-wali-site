# SEO audit: quranlyhub.org (30 Nov 2026)

Method: `seo-audit` skill from `hafiz-adeel-eng/SEO-Skills-` (technical, on-page, content, local/international sections). Crawl of all 41 URLs in `sitemap.xml`, fetched through `www.quranlyhub.org` (static HTML on Cloudflare). Related skills used for the recommendations: `schema`, `site-architecture`, `programmatic-seo`, `ai-seo` references.

## What was NOT verified
- Apex `quranlyhub.org` returned 502 from this session's proxy, so I could not confirm that the canonical host serves 200 and that `www` redirects to it. Test this in a browser.
- No Search Console, PageSpeed/Core Web Vitals, backlink or ranking data was available.
- Census numbers, mosque names and time-zone facts on city pages were not fact-checked.
- `quranlyhub.com` could not be fetched, so cross-site duplication with the .com site is unchecked.

## Summary
Technical basics are clean: 41/41 pages return 200, one H1 each, self-referencing canonical on `https://quranlyhub.org/...`, `lang="en-CA"`, viewport, unique titles/descriptions/H1s, no noindex, all images have alt text and width/height, hero image has `fetchpriority="high"`, other images lazy-loaded.
The main risk is content: 15 city pages are mostly one template.

## Findings

### 1. High: city pages are about 85-95% template text
- 15 pages (`/online-quran-classes-<city>/`, excluding Ontario), ~3,200 words each.
- With the city name masked, 5-word-sequence similarity between pairs: median 0.82, max 0.94 (Brampton/Ottawa). Only 1-8% of each page's text appears on no other city page.
- Toronto vs Calgary: 164 of 190 sentences are identical after swapping the name. The unique parts are real local facts (census count, a mosque, time-zone offset to Pakistan, neighbourhood names).
- Same H1 pattern, same description pattern ("... live one-to-one Zoom lessons for kids and adults, in X time. From CAD 42.72 a month, with one free trial class").
- Risk: doorway/scaled-content signals; Google may fold these into one canonical ("Duplicate, Google chose different canonical" in GSC).
- Fix: rewrite each page around genuinely different material (local community, school-hour and prayer-time context, local FAQs, named neighbourhoods, local testimonials with permission), aim for at least 40-50% unique copy per page, or merge the weakest cities into their province page and 301. Do not add more cities until this is fixed. Check GSC for "Duplicate" statuses first.

### 2. High: broken WhatsApp button and 404 link on `/female-quran-teacher-canada/`
- `<a class="btn btn-gold" href="{WA}">` is an unfilled template placeholder (resolves to `/female-quran-teacher-canada/{WA}/`, 404 verified).
- Links to `/online-quran-classes-st-johns/`, which returns 404 (not in sitemap).
- Fix: put the real wa.me link in; remove or build the St. John's page.

### 3. Medium: titles too long
- 26 of 41 titles are over 60 characters, 13 over 70, longest 82 (Kitchener-Waterloo). Google will truncate or rewrite them.
- Fix: for city pages use e.g. `Online Quran Classes in Toronto | QuranlyHub` (about 45 chars); move "Live One-to-One" into the description.
- One description is 179 characters (`female-quran-teacher-canada`); trim to about 155.

### 4. Medium: thin internal linking to some city pages
- Kitchener-Waterloo, London, Scarborough and Windsor have a single internal link each; Edmonton, Halifax, Surrey, Winnipeg have two.
- Fix: add a "Quran classes in your province/city" hub (Ontario, Alberta, BC, Prairies, Quebec/Atlantic) and link city pages from it and from the footer, with descriptive anchors.

### 5. Medium: schema is thin
- Present: FAQPage, WebPage, BreadcrumbList (non-home), Course + Offer on course pages, Organization (name, url, email, logo only).
- Missing: Organization `sameAs`, contact point, `areaServed`; no `Person`/teacher markup; no `Article` on guides. Per the `schema` skill, Google stopped showing FAQ rich results in May 2026 (not verified independently), so FAQPage mainly describes visible content for other consumers.
- Fix: enrich Organization (EducationalOrganization, `areaServed` Canada, `sameAs`, `contactPoint`), add `Article` + author on free-resources guides, validate in Rich Results Test.
- Note: this static site puts JSON-LD in the HTML, so the crawl does see it.

### 6. Medium: trust/consistency signals
- Contact page and descriptions give a Pakistan number (+92 343 9486140) and `info@quranlyhub.com`, on a site targeting Canada. No Canadian phone or address anywhere.
- Home links to a Trustpilot profile for `quranlyhub.com`, and six pages link to quranlyhub.com guides. Make sure the .org/.com relationship is clear (cross-domain duplication, brand consistency) and that the Trustpilot page really covers this site.
- Child-safeguarding contact is a named person with no credentials shown; add teacher bios/credentials on `/our-teachers/` for E-E-A-T.

### 7. Low: other
- `www` serves 200 with an apex canonical instead of a 301 to the apex; set a Cloudflare redirect rule once apex is confirmed healthy.
- No HSTS/CSP/X-Frame-Options response headers seen (Cloudflare Pages `_headers` file can add them).
- `robots.txt` blocks `/palettes.html`, which redirects (308); a leftover dev page, remove it.
- 40 internal links point to `/cdn-cgi/l/email-protection` (Cloudflare email obfuscation), harmless but use a contact form or plain mailto to avoid it.
- OG tags on all pages, but Twitter card tags and `og:image` dimensions on only 11 of 41.
- No `hreflang` (fine for a single en-CA site); no `llms.txt` (optional, ai-seo).

## Priority plan
1. Fix `{WA}` button and the St. John's link (minutes).
2. Shorten the 26 long titles and the one long description.
3. Rewrite city pages with truly unique content, or consolidate; check GSC first.
4. Add a province hub and fix internal links to under-linked city pages.
5. Enrich schema, add teacher credentials, clarify .org/.com and Canadian contact details.
6. Add 301 for www, security headers, remove the `/palettes.html` rule.
