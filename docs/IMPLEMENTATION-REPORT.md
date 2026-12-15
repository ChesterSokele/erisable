# Erisable Safaris & Tours — redesign, SEO / AEO / GEO, CRO, accessibility and performance report

Scope: all 20 public pages + new 404 page of the static site (plain HTML + one stylesheet + one script, hosted on Netlify).
No framework was introduced. All testing was done locally (Chromium via Playwright, a local server that mimics Netlify clean URLs and sends the production CSP). Nothing was tested on the live domain, and no real form submission was sent.

**Reference screenshot:** the brief mentions a reference screenshot of the desired navigation. It was not visible to me, so the floating pill navigation follows the written specification. Please compare it with your reference.

---

## A. Design & UX — completed

| Area | What was done |
|---|---|
| Design system | One rewritten `styles.css` with tokens (colour, type scale, spacing, radius, shadow), earth-tone palette (ink/clay/savanna/gold/sand) with accessible contrast, consistent buttons, cards, badges, forms, FAQ, tables. |
| Typography | Fraunces (headings) + Inter (body), **self-hosted** (SIL OFL), `font-display: swap`, metric-matched fallbacks. Inter was previously referenced but never actually loaded. |
| Navigation | Floating pill-shaped glass nav on every page: logo left, Packages / Day Tours / Rentals / About / Gallery / FAQ, prominent "Get a quote" CTA, hamburger ≤1080 px (menu panel with Home + all links + CTA; closes on Esc, outside click, resize; `aria-expanded`). Previously the nav was hidden until scroll and differed per page. Identical markup is generated for all pages. |
| Glassmorphism | Used only where it helps: nav, hero text panels, facts strip, slider controls, glass buttons. `@supports` fallback and `prefers-reduced-transparency` solid fallbacks. |
| Hero readability system | Real `<img>` heroes (never distorted: `object-fit: cover`, per-image `--focus` focal point), per-image scrims (`--scrim-l`, `--scrim-b`) and a dark-glass text panel. **Measured, not eyeballed:** hero text was hidden, the pixels behind each text box were sampled, and contrast was computed (312 text samples over 3 widths incl. all 5 home slides): all pass 4.5:1 (large text 3:1); lowest 4.94:1. This test found and fixed translucent badges (as low as 2.5:1) and the glass WhatsApp button (4.4:1). |
| Package pages | The original package CSS classes were undefined (collapsed heroes, unstyled sections). All 10 pages rebuilt on one template: hero → key-facts strip → overview → included/requirements → highlights → itinerary (where one exists) → page-specific extras → sticky enquiry card → related packages → CTA. Existing content was migrated, not rewritten. **Horse-riding page:** hero, heading and CTA are now clearly visible. |
| Home page | Accessible 5-slide slider (pause button, prev/next, swipe, no autoplay under reduced motion, later slides lazy-loaded), single H1, trust strip, featured packages, ways to travel, comparison table, FAQ preview, CTA. |
| Forms | 13 forms (2 contact + 11 packages): visible labels, required markers, inline validation messages (`aria-invalid`, `aria-describedby`), honeypot, `role="status"` result, success and failure messages. Failure message offers WhatsApp/email. Missing fields added (email/phone on family and self-drive, phone on horse). Self-drive vehicle choice moved *into* its form (it was outside it). |
| Mobile | Tested 320–1920 px. No horizontal overflow on any page; body text ≥16 px; touch targets ≥ 24 px (44 px for primary controls). |
| Content-safe changes | Removed unverifiable trust badges ("500+ Happy Travelers", "5-Star Rated"). Real privacy and terms pages (drafts — see G). New 404 page. |

## B. Technical SEO — completed

* **One canonical URL per page, extensionless** (`/packages`, `/package-horse-riding`, home `/`). The live site served both `/x` and `/x.html` (duplicate content). `_redirects` now 301s every `.html` URL to the clean one; canonical, `og:url`, sitemap and all internal links agree (verified by script on all 21 pages).
* Unique `<title>` (33–60 chars) and meta description (105–163 chars) per page; verified. Keyword-to-page mapping: home = Namibia safari tours & packages; packages = package comparison; tours = day tours/destinations; rentals = 4x4 self-drive rental; each package page = its own trip; FAQ = costs/best time/booking questions; contact = quote/booking.
* Robots meta: indexable pages `index, follow, max-image-preview:large…`; 404 is `noindex, follow`. `robots.txt` cleaned (kept AI-crawler allowances, sitemap line). `google-verification.html` gets `X-Robots-Tag: noindex`.
* `sitemap.xml` is generated from the same page data as the canonicals (20 URLs, extensionless, honest `lastmod`; no fake `priority`/`changefreq`). The 404 page is excluded.
* Removed: meta keywords, geo/ICBM tags, hreflang (single-language site, so not applicable), `googlebot` duplicate meta, fake `twitter:site`.
* Open Graph/Twitter cards per page with a 1200×628 focal-point crop (`images/og/`), with alt text.
* Heading hierarchy: exactly one H1 per page, no skipped levels (audited).
* Images: descriptive file names, honest alt text for each photo, `width`/`height` on every `<img>`, WebP with 480–2000 px `srcset`, LCP image preloaded and not lazy; everything else lazy.
* Internal linking: related-package cards, footer package list, contextual links; no orphan pages (audited).
* Security/cache headers in `netlify.toml`: CSP (hash-based, no `unsafe-inline` for scripts), nosniff, frame deny, referrer policy, permissions policy; HTML revalidates; CSS/JS use a `?v=` cache-buster (the old config marked un-versioned CSS/JS "immutable for 1 year", which would have served stale files); fonts/optimised images immutable.
* Dev-only folders (`/docs`, `/scripts`, `README.txt`) return 404 on the live site.

## C. AEO (answer engine optimisation) — completed within verifiable facts

* FAQ page restructured into grouped `<details>` Q&As written from facts already on the site (best time, what's included, group sizes, durations, riding level, how to book, registration).
* Comparison table on the home page (real data from the three flagship packages), "facts strip" at the top of every package page (duration, group size, level/accommodation) and key-fact lists: easy to extract.
* Entity statement on About: who the business is, where, what it sells, registration.
* No invented policies: where a policy is not published (payment, cancellation) the page says quotes/terms are confirmed in writing.

## D. GEO (generative engine optimisation) — completed

* `llms.txt` rewritten: accurate, extensionless links, business facts, a package list with real durations/group sizes, explicit note that **no prices are published** and that the "fly-in" URL is a Skeleton Coast expedition.
* Valid JSON-LD generated from visible page content (all blocks parse; all `@id` references resolve; no non-canonical URLs; images exist): `TravelAgency` (stable `@id`), `WebSite`, `WebPage`/`AboutPage`/`ContactPage`/`CollectionPage`, `BreadcrumbList`, `TouristTrip` (itinerary parsed from the visible timeline), `Service` (rentals), `FAQPage` (**only** on the FAQ page; questions identical to the visible ones).
* Removed schema that was not supportable: fake price range, 24/7 opening hours, `wa.me` in `sameAs`, wrong type `TouristInformationCenter`, `SearchAction` for a site with no search, FAQPage on the home page where the questions were not all visible. No `Review`/`AggregateRating` (see G).

## E. Performance & accessibility

**Measured (Lighthouse, local server, simulated mobile throttling):** Performance 98–100, Accessibility 100, Best Practices 100, SEO 100 on `/`, `/packages`, `/tours`, `/contact`, `/package-horse-riding`; LCP 1.8–2.5 s mobile / 0.7 s desktop, CLS 0, TBT 0–10 ms. Real-world numbers on Netlify's CDN (gzip/brotli, HTTP/2) will differ; confirm in PageSpeed Insights after deploying.

* Done: Font Awesome CDN stylesheet replaced by a self-hosted 54 KB SVG sprite (CC BY 4.0, attribution comment in the file); removed `analytics.js` (unused, logged to console), the history/pushState hack, and scroll-animations that hid content; reveal animations degrade to visible content without JS; `prefers-reduced-motion` respected (no slider autoplay, no motion); skip link; visible focus rings; `aria-current`; labelled landmarks; WhatsApp float in an `aside` landmark.
* axe-core (WCAG 2.2 A/AA + best-practice rules) on all 21 pages at 1366 and 390 px (42 runs): **0 violations** after fixes (it found: WhatsApp button outside a landmark, invalid `dl` markup in the facts strip — both fixed).
* Limitations: automated tools cover only part of WCAG; no screen-reader (NVDA/VoiceOver) pass or keyboard-only walkthrough by a person was done. Colour contrast over photographs is not checkable by axe; the custom pixel test above covers hero text only.

## F. Test log (all local, Chromium)

| Check | Result |
|---|---|
| 9 viewports (320, 375, 390, 430, 768, 1024, 1366, 1440, 1920) × 21 pages = 189 checks: horizontal overflow, elements beyond viewport, nav clipped, touch targets, body font size, console errors | Pass (the package filter chips scroll sideways inside their own row by design) |
| Metadata audit: title/description length, canonical = `og:url` = sitemap URL, H1 count, heading order, duplicate ids, `lang`, viewport, `alt`, `width`/`height`, unlabelled fields, nameless controls, broken anchors, `rel=noopener`, JSON-LD parse | 0 issues after fixes |
| Internal links (all pages): no `.html` links, no broken targets, no orphan pages, sitemap URLs all exist | Pass |
| HTTP/network: every request on every page returns < 400; every image loads (`naturalWidth > 0`) | Pass |
| CSP: pages loaded under the production CSP, no violations in console | Pass |
| Forms (13): empty submit blocked with errors; valid submit hits the **mocked** Web3Forms endpoint exactly once with `access_key`, `page_url`, honeypot unchecked; endpoint failure shows WhatsApp/email fallback | 54/54 functional assertions pass |
| Mobile menu open/close (button, Esc, outside click), slider next/pause, single active slide, package filter, gallery lightbox open/Esc, reduced-motion, no-JS rendering | Pass |
| axe-core | 0 violations (42 runs) |
| Hero text contrast (pixel-sampled) | 0 failures in 312 samples |
| Lighthouse | see E |

### Page-by-page checklist

Desktop = rendered and reviewed at 1440 px (screenshots); Mobile = reviewed at 390 px for the pages marked ✔ and checked automatically at all 9 widths for every page; Functional = links/buttons/forms/JS; SEO = metadata + JSON-LD audit.

| Page | Desktop | Mobile | Functional | SEO | Outstanding (see G) |
|---|---|---|---|---|---|
| `/` | ✔ | ✔ | ✔ slider, FAQ, CTAs | ✔ | Testimonials & "saves 20–30%" claims unverified |
| `/packages` | ✔ | auto (filter row only viewed) | ✔ filter (5/10 luxury, restores) | ✔ | — |
| `/tours` | ✔ | auto | ✔ | ✔ | Check photo ↔ destination pairings |
| `/rentals` | ✔ | ✔ | ✔ | ✔ | Insurance / 24-7 / satellite-phone claims need owner confirmation |
| `/about` | ✔ | auto | ✔ | ✔ | Owner should add real team/history details |
| `/gallery` | ✔ | auto | ✔ lightbox | ✔ | `fis.jpg` captioned Fish River Canyon is actually Horseshoe Bend, Arizona |
| `/faq` | ✔ | auto | ✔ | ✔ FAQPage | — |
| `/contact` | ✔ | ✔ | ✔ 2 forms (mocked) | ✔ | — |
| `/privacy`, `/terms` | ✔ | auto | ✔ | ✔ | Draft text; legal review needed |
| `/404` | ✔ | auto | ✔ | ✔ noindex | — |
| `/package-14-day-namibia` | auto | auto | ✔ form | ✔ | "Alcoholic beverages"/"Sleeping bag" appear under *Included* (preserved from original) |
| `/package-lodge-camping` | auto | auto | ✔ | ✔ | — |
| `/package-camping-safari` | auto | auto | ✔ | ✔ | — |
| `/package-luxury-safari` | auto | auto | ✔ | ✔ | Names real third-party lodges: confirm partnership/permission |
| `/package-self-drive` | auto | auto | ✔ | ✔ | — |
| `/package-guided-tour` | auto | auto | ✔ | ✔ | Testimonials unverified |
| `/package-horse-riding` | ✔ | ✔ | ✔ | ✔ | Meta description previously said "all riding levels"; body says intermediate+, now consistent |
| `/package-family-adventure` | auto | auto | ✔ | ✔ | — |
| `/package-fly-in-safari` | auto | auto | ✔ | ✔ | Page is a Skeleton Coast 4×4 expedition, not a fly-in; shows N$ 12,500 p.p. (only published price) |
| `/package-tailor-made` | auto | auto | ✔ | ✔ | — |

"auto" = covered by the automated viewport/axe/audit/contrast runs but not individually viewed by me.

## G. Needs your decision or approval / not implemented

**Needs business input (not changed because I will not invent facts):**
1. **Testimonials** ("Sarah & Mark, UK", "The Chen Family, USA") appear on several pages and cannot be verified. They are kept visible but have **no** Review markup. Replace with real, attributable reviews or remove.
2. **Claims to confirm:** "saves 20–30% / at least 30%", full insurance, 24/7 roadside assistance and satellite phone on rentals, "operating year-round", "licensed" tour operator (registration number/licence could be shown).
3. **Fly-in package** is really a Skeleton Coast expedition (4×4 camping). Decide: rename the page/card, or add the genuine fly-in itinerary. The URL slug was kept so no link breaks.
4. **Price display:** only one price exists on the site (N$ 12,500 p.p., Skeleton Coast). Decide whether to publish "from" prices (then add Offer markup).
5. **Privacy & Terms** are conservative factual drafts of what the site actually does; have them reviewed. Payment/cancellation terms are not published anywhere and were not invented.
6. **Photos:** `fis.jpg` (Horseshoe Bend, Arizona, labelled Fish River Canyon); several 612 px, stock-looking images (resolution/rights); `spiz.jpg` is watermarked (unused). Please supply real, licensed replacements.
7. Business hours were removed from structured data (unverified). Provide them if you want them published.

**Recommended next steps (not done):**
* Deploy to a Netlify *deploy preview* first; check redirects (`/x.html` → `/x`), headers (CSP) and that Pretty URLs is on.
* Restrict the Web3Forms access key to `erisablesafaris.com` in the Web3Forms dashboard (the key is public in the page source by design). Send one real test enquiry from the deployed site.
* Submit `sitemap.xml` in Google Search Console, request indexing of key pages, and keep the `.html` → clean-URL redirects indefinitely. Check Rich Results Test / Schema.org validator (not reachable from this environment).
* Create/claim a Google Business Profile for 22 Wecke Street, Windhoek (strongest local GEO signal) and keep name/address/phone identical to the site; add real reviews over time.
* Larger source photos (≥ 2000 px wide) for heroes: the home hero source is only 1080 px wide and will look soft on large screens.
* Consider an optional lead-magnet or a "best time to visit" guide page, and blog/travel-guide content for long-tail queries. Not started: no verified source material.
* Cross-browser (Safari/Firefox) and real-device testing; screen-reader pass; real-user Core Web Vitals after launch.

**Not implemented on purpose:** hreflang (single language), Review/AggregateRating schema, any invented policy/price/itinerary/stock imagery, framework migration, analytics (the old `analytics.js` did nothing but log to the console; add a privacy-friendly analytics tool if wanted and update the privacy page).

---

## Maintenance workflow

```
pip install beautifulsoup4 pillow
python3 scripts/sync_shared.py            # regenerate head/JSON-LD/nav/footer + sitemap.xml
python3 scripts/sync_shared.py --check    # fails if anything is out of sync
python3 scripts/build_assets.py --node-modules <path>   # only when adding photos/icons/fonts
```
Edit page content inside `<main>` by hand. Titles/descriptions/OG images live in the `PAGES` dict of `scripts/sync_shared.py`. Bump `ASSET_V` there after changing `styles.css` or `script.js`.
