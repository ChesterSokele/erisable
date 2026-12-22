#!/usr/bin/env python3
"""Writes namibia-tour-map.html (the <main> only; sync_shared.py adds head/header/footer/JSON-LD).

Inputs: scripts/map-data.json (from build_map.js) and the DEST table below. Destination names/descriptions are copied from tours.html;
"visited by" packages come from a scan of the package pages (see scan_packages). Photos are only used where the photo is known to show
that place. Re-running this overwrites the page's <main>; edit DEST (not the HTML) if you want to regenerate.
"""
import glob, json, math, os, re, html
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = json.load(open(os.path.join(ROOT, "scripts/map-data.json")))
LL = {  # lon, lat for the structured data (same as build_map.js)
 "windhoek": (17.08, -22.56), "sossusvlei": (15.29, -24.73), "namib-naukluft": (15.8, -24.35), "swakopmund": (14.53, -22.68), "walvis-bay": (14.51, -22.96),
 "sandwich-harbour": (14.50, -23.38), "cape-cross": (13.96, -21.78), "skeleton-coast": (13.25, -20.1), "damaraland": (14.4, -20.6), "spitzkoppe": (15.19, -21.83),
 "waterberg": (17.23, -20.40), "etosha": (16.3, -18.9), "kaokoland": (13.84, -18.06), "caprivi": (22.5, -17.9), "luderitz": (15.16, -26.65),
 "kolmanskop": (15.23, -26.70), "fish-river-canyon": (17.69, -27.62)}
# slug, display name, tours.html card title, photo slug or None, keywords used to scan package pages
DEST = [
 ("sossusvlei", "Sossusvlei & Deadvlei", "Sossusvlei & Deadvlei", "deadvlei-dead-camelthorn-tree-namib-desert", ["Sossusvlei", "Deadvlei"]),
 ("namib-naukluft", "Namib-Naukluft Park", "Namib-Naukluft Park", "deadvlei-camelthorn-trees-at-sunset", ["Naukluft", "Namib Desert"]),
 ("swakopmund", "Swakopmund", "Swakopmund", "swakopmund-colourful-colonial-facades", ["Swakopmund"]),
 ("walvis-bay", "Walvis Bay", "Walvis Bay", "travellers-on-dune-above-walvis-bay-lagoon", ["Walvis Bay"]),
 ("sandwich-harbour", "Sandwich Harbour", "Sandwich Harbour", None, ["Sandwich Harbour"]),
 ("cape-cross", "Cape Cross Seal Colony", "Cape Cross Seal Colony", "cape-fur-seals-on-the-skeleton-coast", ["Cape Cross"]),
 ("skeleton-coast", "Skeleton Coast", "Skeleton Coast", None, ["Skeleton Coast"]),
 ("damaraland", "Damaraland", "Damaraland", "gravel-road-towards-spitzkoppe", ["Damaraland"]),
 ("spitzkoppe", "Spitzkoppe", "Spitzkoppe", "spitzkoppe-rock-arch-at-sunset", ["Spitzkoppe"]),
 ("etosha", "Etosha National Park", "Etosha National Park", None, ["Etosha"]),
 ("waterberg", "Waterberg Plateau", "Waterberg Plateau", "waterberg-plateau-sandstone-cliffs", ["Waterberg"]),
 ("kaokoland", "Kaokoland", "Kaokoland", "red-mesas-over-golden-grassland", ["Kaokoland", "Himba", "Kaokoveld"]),
 ("caprivi", "Caprivi Strip", "Caprivi Strip", "sunset-reflected-in-river-northern-namibia", ["Caprivi", "Zambezi"]),
 ("luderitz", "Lüderitz", "Lüderitz", "luderitz-colonial-buildings-and-church", ["Lüderitz", "Luderitz"]),
 ("kolmanskop", "Kolmanskop Ghost Town", "Kolmanskop Ghost Town", None, ["Kolmanskop"]),
 ("fish-river-canyon", "Fish River Canyon", "Fish River Canyon", None, ["Fish River"]),
]
PKG_NAMES = {"14-day-namibia": "14-Day All-Inclusive", "lodge-camping": "Lodge & Camping Adventure", "camping-safari": "Camping Safari", "luxury-safari": "Luxury Safari",
             "self-drive": "Self-Drive Adventure", "guided-tour": "Private Guided Tour", "horse-riding": "Horse Riding Safari", "family-adventure": "Family Adventure",
             "fly-in-safari": "Skeleton Coast Expedition", "tailor-made": "Tailor-Made Journey"}
E = html.escape

def tours_descriptions():
    s = BeautifulSoup(open(os.path.join(ROOT, "tours.html"), encoding="utf-8").read(), "html.parser")
    out = {}
    for h in s.select("#destinations article.card h3"):
        out[h.get_text(" ", strip=True)] = h.find_parent("article").find("p").get_text(" ", strip=True)
    return out

def scan_packages():
    res = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "package-*.html"))):
        slug = os.path.basename(f)[8:-5]
        m = BeautifulSoup(open(f, encoding="utf-8").read(), "html.parser").find("main")
        for x in m.select("[aria-label='Related packages'], .cta-band, .related"):
            x.decompose()
        res[slug] = m.get_text(" ")
    return res

def pin_positions():
    pts = {k: list(v) for k, v in MAP["pins"].items()}
    keys = list(pts)
    for _ in range(60):                     # gently push overlapping pins apart (cosmetic only)
        moved = False
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                a, b = pts[keys[i]], pts[keys[j]]
                dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or .01
                if d < 25:
                    push = (25 - d) / 2; ux, uy = dx / d, dy / d
                    if d < .5: ux, uy = 1, 0
                    a[0] -= ux * push; a[1] -= uy * push; b[0] += ux * push; b[1] += uy * push; moved = True
        if not moved: break
    return pts

def main_html():
    desc = tours_descriptions(); pk = scan_packages(); pts = pin_positions()
    W, H = MAP["viewBox"]
    svg = [f'<svg class="tmap__svg" viewBox="0 0 {W} {H}" role="group" aria-labelledby="tmap-title tmap-desc" focusable="false">',
           '<title id="tmap-title">Map of Namibia showing Erisable Safaris tour destinations</title>',
           '<desc id="tmap-desc">Sixteen numbered destinations. Select one to read about it; the same destinations are listed below the map.</desc>',
           f'<rect class="tmap__sea" width="{W}" height="{H}"/>']
    for n, d in MAP["neighbours"].items():
        svg.append(f'<path class="tmap__land" d="{d}"/>')
    svg.append(f'<path class="tmap__nam" d="{MAP["namibia"]}"/>')
    ax, ay = MAP["atlantic"]
    svg.append(f'<text class="tmap__sea-label" x="{ax - 6:.0f}" y="{ay:.0f}" transform="rotate(-90 {ax - 6:.0f} {ay:.0f})">Atlantic Ocean</text>')
    wx, wy = pts["windhoek"]
    svg.append(f'<g class="pin pin--base"><path d="M{wx:.1f} {wy - 12:.1f}l3.5 7.2 7.9 1.1-5.7 5.5 1.4 7.9-7.1-3.8-7.1 3.8 1.4-7.9-5.7-5.5 7.9-1.1z"/><text x="{wx + 14:.1f}" y="{wy + 1:.1f}">Windhoek (our base)</text></g>')
    cards, chips = [], []
    for n, (slug, name, key, photo, kw) in enumerate(DEST, 1):
        x, y = pts[slug]
        left = x > W * 0.62
        lx, anchor = (x - 17, "end") if left else (x + 17, "start")
        svg.append(f'<a class="pin" href="#{slug}" data-dest="{slug}" aria-label="{n}. {E(name)}"><circle class="hit" cx="{x:.1f}" cy="{y:.1f}" r="22"/>'
                   f'<circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r="12"/><text class="num" x="{x:.1f}" y="{y + .5:.1f}">{n}</text>'
                   f'<text class="pin__label" x="{lx:.1f}" y="{y + 1:.1f}" text-anchor="{anchor}">{E(name)}</text></a>')
        chips.append(f'<button class="filter-btn" type="button" data-dest="{slug}" aria-pressed="false"><span class="chip-num">{n}</span> {E(name)}</button>')
        visited = [s for s, t in pk.items() if any(w in t for w in kw)]
        if visited:
            vis = ", ".join(f'<a href="/package-{s}">{E(PKG_NAMES[s])}</a>' for s in visited)
            vis_html = f'<p class="card__facts"><strong>Visited on:</strong> {vis}</p>'
        else:
            vis_html = '<p class="card__facts">Not on a fixed package itinerary yet: ask us to add it to a <a href="/package-tailor-made">tailor-made trip</a> or a day tour.</p>'
        lon, lat = LL[slug]
        media = (f'<div class="card__media"><img alt="" data-photo="{photo}" data-sizes="(min-width:1024px) 380px, (min-width:640px) 45vw, 92vw" loading="lazy" decoding="async"><span class="card__badge">{n}</span></div>'
                 if photo else "")
        num = "" if photo else f'<span class="chip chip--solid">{n}</span>'
        msg = f"Hi Erisable Safaris! I'd like to visit {name} in Namibia. Can you suggest a trip or day tour?"
        cards.append(f'''<article class="card dest reveal" id="{slug}" data-lat="{lat}" data-lon="{lon}">
{media}<div class="card__body">{('<div class="card__meta">' + num + '</div>') if num else ''}<h3>{E(name)}</h3><p>{E(desc[key])}</p>
{vis_html}
<div class="card__actions"><a class="btn btn--sm btn--outline" href="{{{{wa:{msg}}}}}" rel="noopener noreferrer" target="_blank">{{{{i:whatsapp}}}} Ask about {E(name.split(' (')[0])}</a></div>
</div></article>''')
    svg.append("</svg>")
    return f'''<main id="main">
<section class="hero hero--page" style="--focus:50% 50%;--scrim-l:.6;--scrim-b:.66">
<div class="hero__media"><img alt="" data-photo="red-mesas-over-golden-grassland" data-eager data-sizes="100vw"></div>
<div class="container hero__inner"><div class="hero__panel glass glass--dark">
{{{{crumbs}}}}
<h1>Namibia Tour Map: Our Safari and Day Tour Destinations</h1>
<p>Explore the places we take guests across Namibia, from the Sossusvlei dunes to Etosha and the Skeleton Coast. Select a destination to see what is there and which of our trips visit it.</p>
</div></div></section>
<section class="section ambient" id="map">
<div class="container">
<div class="section-head section-head--center reveal"><span class="eyebrow">16 destinations</span><h2>Choose a destination on the map</h2><p>Every numbered pin is a place we arrange tours to. Prices are by quote: tell us where you want to go and when.</p></div>
<div class="tmap" data-tmap>
<div class="tmap__map">{"".join(svg)}
<p class="tmap__note">Schematic map: pin positions are approximate and slightly spread apart where destinations are close together.</p></div>
<div class="tmap__side">
<div aria-label="Choose a destination" class="filters tmap__chips" role="group">{"".join(chips)}</div>
<div aria-live="polite" class="tmap__panel" data-tmap-panel><p class="tmap__prompt">Select a pin on the map or a destination above to see details here.</p></div>
</div></div></div></section>
<section class="section section--cream" id="destinations">
<div class="container">
<div class="section-head reveal"><span class="eyebrow">All destinations</span><h2>Where we take you in Namibia</h2><p>Each destination can be part of a safari package, a tailor-made trip or a day tour. Contact us with your dates and we will recommend the best fit. See also our <a href="/tours">day tours and destinations</a> and <a href="/packages">all 10 packages</a>.</p></div>
<div class="grid grid--3">
{"".join(cards)}
</div></div></section>
<section class="section section--tight"><div class="container"><div class="cta-band on-dark">
<h2>Tell us where you want to go</h2><p>Share the destinations that interest you, your dates and group size and we will suggest an itinerary and send a quote. We reply within 24 hours.</p>
<div class="row row--center"><a class="btn btn--light" href="/contact">Request a free quote {{{{i:arrow-right}}}}</a><a class="btn btn--wa" href="{{{{wa:Hi Erisable Safaris! I've looked at your tour map and would like to plan a Namibia trip.}}}}" rel="noopener noreferrer" target="_blank">{{{{i:whatsapp}}}} Chat on WhatsApp</a></div>
</div></div></section>
</main>
'''

if __name__ == "__main__":
    open(os.path.join(ROOT, "namibia-tour-map.html"), "w", encoding="utf-8").write(main_html())
    print("wrote namibia-tour-map.html")
