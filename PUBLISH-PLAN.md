# Publish plan: quranlyhub.org rewrite

What you are publishing: the `rewritten/` folder (44 pages plus `sitemap.xml`). Paths match your live URLs, so `rewritten/online-quran-classes-toronto/index.html` replaces `/online-quran-classes-toronto/`. 41 pages change (every page gets one footer link) and 3 are new: `/online-quran-classes-canada/`, `/online-quran-classes-alberta/`, `/online-quran-classes-british-columbia/`. No URL changes, so no redirects are needed. Images, CSS and scripts are untouched.

I could not publish it myself. The site's source is not in any GitHub repo I can reach (this repo was empty), Cloudflare Pages does not show up in the Cloudflare connector I have (it lists Workers, KV, D1, R2 only), and the API token is limited: it cannot list accounts or zones. I would need your Cloudflare account ID and the Pages project name, and a token with Pages edit permission.

**Important:** a Cloudflare Pages direct upload is a full snapshot, not a patch. Uploading only these 46 files would drop your CSS, images and scripts. Copy `rewritten/` OVER your original project folder (the one you uploaded from before), then deploy that whole folder. If the site deploys from a Git repo, copy the files into the same paths and push. `quranlyhub-update.zip` (sent separately, not committed) holds the 46 files with the right paths.

## Before you publish
1. **Back up the live site.** Download the current files or note the current Cloudflare Pages deployment so you can roll back.
2. **www is now the canonical host.** You told me the site opens on `www`, and the apex returned 502 from my network, so every canonical, `og:url`, JSON-LD URL, the sitemap and `robots.txt` in `rewritten/` now use `https://www.quranlyhub.org/`. In Cloudflare add a Redirect Rule so `quranlyhub.org/*` redirects (301) to `https://www.quranlyhub.org/$1`, and add the apex to Search Console as a domain property so you see both. If the apex DOES open for visitors without a redirect, tell me and I will decide again, because two live hosts split signals.
3. **Re-verify the facts** listed in `CITY-REWRITE-NOTES.md` ("Please re-verify before publishing"): census counts, masjid names, founding years. The pages state them as fact.
4. **Decide on contact details.** The site shows only a Pakistan number (+92 343 9486140) for a Canadian audience. Not changed here.

## Publish in this order
1. **One-page test.** Deploy `online-quran-classes-toronto/index.html` to a Cloudflare Pages preview, or a staging copy. Check on desktop and on a phone: breadcrumb trail, the sunrise and sunset table, FAQ open and close, WhatsApp button, pricing cards. I could not load a browser, so this is the first real look at the layout. If the table or breadcrumb looks wrong, tell me what you see and I will change the markup.
2. **Everything else in one deploy.** Publish all 44 pages and `sitemap.xml` together. The hubs, the Canada page and the city pages link to each other, so a partial deploy leaves broken links.
3. **Run the checker:**
   `python3 -I tools/post_deploy_check.py https://www.quranlyhub.org` (canonical is checked against the www host)
   Expected result: `44 of 44 pages pass`. Before publishing, the same check on your live site scores 14 of 44 (long titles, "near me" headings, 3 missing pages). Locally against `rewritten/` it scores 44 of 44.
4. **Clear caches.** If Cloudflare caches HTML for you, purge those 44 URLs. If you use LiteSpeed or another cache on the origin, purge it too.

## In Google Search Console (same day)
- Submit `https://quranlyhub.org/sitemap.xml` again (it now has 44 URLs, all on www).
- URL Inspection, then Request Indexing, for: home, Canada page, the three hubs, Toronto, Mississauga, Calgary, Vancouver, and the female-teacher page.
- Do not request indexing for every city page by hand; the sitemap and internal links cover them.

## Watch and decide
| When | Check | Act if |
|---|---|---|
| Day 2 | Rerun the checker; Search Console "Pages" report | any page not indexed for a technical reason (noindex, canonical, 5xx) |
| Week 2 | Search Console: impressions and clicks per city page and hub | titles not shown as written (Google rewrote them) |
| Week 4 | Per-city impressions; "Duplicate, Google chose different canonical" status | city pages with that status, or with no impressions, go on the merge list |
| Week 8 | Clicks, trial-class WhatsApp taps by city page (GTM events you already have) | merge or noindex pages with zero impressions and zero taps; keep the rest |

Record the impressions in the last column of `KEYWORD-MAP.md` so the merge decision is made on numbers.

## Roll back
Redeploy the backup from step 1. Nothing here deletes a URL, so rolling back does not break indexed pages. The three new pages would 404 again, so also remove them from the sitemap.

## Still needs material from you
Testimonials or a teacher bio on city pages, a Canadian phone number or address if you have one, and real local facts if you want a St. John's page. I did not invent any of these.
