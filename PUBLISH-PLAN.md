# Publish plan: quranlyhub.org rewrite

What you are publishing: the `rewritten/` folder (44 pages plus `sitemap.xml`). Paths match your live URLs, so `rewritten/online-quran-classes-toronto/index.html` replaces `/online-quran-classes-toronto/`. 41 pages change (every page gets one footer link) and 3 are new: `/online-quran-classes-canada/`, `/online-quran-classes-alberta/`, `/online-quran-classes-british-columbia/`. No URL changes, so no redirects are needed. Images, CSS and scripts are untouched.

I could not publish it myself. The site's source is not in any GitHub repo I can reach (this repo was empty), Cloudflare Pages does not show up in the Cloudflare connector I have (it lists Workers, KV, D1, R2 only), and the API token is limited: it cannot list accounts or zones. I would need your Cloudflare account ID and the Pages project name, and a token with Pages edit permission.

**Important:** a Cloudflare Pages direct upload is a full snapshot, not a patch. Uploading only these 46 files would drop your CSS, images and scripts. Copy `rewritten/` OVER your original project folder (the one you uploaded from before), then deploy that whole folder. If the site deploys from a Git repo, copy the files into the same paths and push. `quranlyhub-update.zip` (sent separately, not committed) holds the 46 files with the right paths.

## Before you publish
1. **Back up the live site.** Download the current files or note the current Cloudflare Pages deployment so you can roll back.
2. **Fix the apex (`quranlyhub.org`).** Confirmed from outside my network (link check, 30 Nov 2026): `https://quranlyhub.org/` and `http://quranlyhub.org/` fail with a DNS error for everyone, while `https://www.quranlyhub.org/` returns 200. The domain was registered on 13 Nov 2026 and the apex has no certificate yet. So the apex has no DNS record. Anyone who types `quranlyhub.org` without www gets nothing, and every link you share without www is dead. The pages in `rewritten/` already use `https://www.quranlyhub.org/` as canonical host, in `og:url`, JSON-LD, the sitemap and `robots.txt`.
   Fix in Cloudflare (the site is served by Cloudflare, so the zone is most likely there; check the nameservers at your registrar if the zone is missing):
   1. DNS > Records > Add record: Type `A`, Name `@`, IPv4 `192.0.2.1`, Proxy status **Proxied** (orange cloud). The address is a placeholder, traffic never reaches it because the redirect below answers first.
   2. Rules > Redirect Rules > Create rule. When: Hostname equals `quranlyhub.org`. Then: Dynamic redirect, expression `concat("https://www.quranlyhub.org", http.request.uri.path)`, status 301, tick **Preserve query string**.
   3. Wait a few minutes. Test: `curl -I https://quranlyhub.org/online-quran-classes-toronto/` must answer `301` with `location: https://www.quranlyhub.org/online-quran-classes-toronto/`.
   4. Search Console: add `quranlyhub.org` as a Domain property so you see both hosts.
   Until step 1 to 3 are done, do not use the non-www address anywhere (profiles, social links, ads).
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

## Full deployable bundle (`site/`)
`site/` is the complete site: the 44 rewritten pages, `sitemap.xml` and `robots.txt`, plus every asset crawled from the live site on 30 Nov 2026 (`styles-v3.css`, 45 images, 196 Qaida audio files, the kids-games scripts, favicons, `404.html`, `palettes.html`). 296 files, 6.8 MB. Every link, image and script reference in the HTML resolves inside the bundle, and all 44 pages pass `tools/post_deploy_check.py` when served locally. `quranlyhub-site-full.zip` (not committed) holds the same files with `index.html` at the zip root.

Not captured, because a crawl cannot see them: Cloudflare Pages `_headers` and `_redirects` files (the live site returned 404 for both, so none appear to exist), and any file on the live deployment that no page links to. Rolling back is safe: Cloudflare Pages keeps the previous deployment (Workers & Pages > quranlyhub-org > Deployments > pick the old one > Rollback).

Deploy from the dashboard: Workers & Pages > quranlyhub-org > Create deployment (or Upload assets) > upload `quranlyhub-site-full.zip` > Deploy to Production.

## Deployed (30 Nov 2026)
The Cloudflare Pages project `quranlyhub-org` is connected to this GitHub repo with automatic deployments. Production branch is `main`, and the build serves the repo root with no build command. I staged the bundle on the branch `site-preview` (preview URL `https://site-preview.quranlyhub-org.pages.dev/`), checked 44 pages and the key assets, then pushed the same commit to `main`. Live result on `https://www.quranlyhub.org`: `tools/post_deploy_check.py` passes 44 of 44, 289 page and asset URLs return 200, `robots.txt` and `sitemap.xml` use www, and the apex redirects to www.

How to publish future changes:
1. Edit and build on the working branch (`ccr-b4a4ceca-6fegwn`): `tools/build_all.sh` then copy into `site/`.
2. `main` holds only the files of `site/` at its root, so internal docs and tools are not served. Push the new site files to `main`; Pages deploys in about a minute.
3. Run `python3 -I tools/post_deploy_check.py https://www.quranlyhub.org`.

Rollback: Workers & Pages > quranlyhub-org > Deployments > the earlier Production deployment (`8e0171de`, 7 days old before this change) > Rollback.
The branch `site-preview` can be deleted on GitHub once you are happy; each branch push also creates a preview deployment on pages.dev.
