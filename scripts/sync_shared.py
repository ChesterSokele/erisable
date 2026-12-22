#!/usr/bin/env python3
"""Keep the shared parts of every page identical, without changing how the site is built or hosted.

The site stays plain static HTML (publish = "."). This script only rewrites what must never drift
between pages: <head> metadata, JSON-LD, the floating navigation, the footer, the WhatsApp button,
and responsive <img> attributes. Everything inside <main> is hand-written HTML and is left alone,
except for three small macros that are expanded in place:

    {{i:name}}            -> inline SVG icon from images/icons.svg
    {{wa:Message text}}   -> https://wa.me/264814599505?text=<url-encoded message>
    {{crumbs}}            -> visible breadcrumb trail (same data as the BreadcrumbList JSON-LD)
    <img data-photo="slug" alt="..." [data-sizes=".."] [data-eager] [data-lazy-src]>
                          -> src/srcset/width/height/loading filled from images/optimized/manifest.json

Run:  python3 scripts/sync_shared.py          (rewrites the *.html files in the repo root)
      python3 scripts/sync_shared.py --check  (exit 1 if any file would change)
Page-level SEO data lives in PAGES below. Needs beautifulsoup4.
"""
import json, os, re, sys, urllib.parse
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://erisablesafaris.com"
ASSET_V = "20261228"          # bump when styles.css / script.js change (cache-busting query string)
PHONE_INTL = "+264814599505"
PHONE_DISPLAY = "+264 81 459 9505"
WA = "https://wa.me/264814599505"
EMAIL = "erisablebookings@gmail.com"
MANIFEST = json.load(open(os.path.join(ROOT, "images/optimized/manifest.json")))

NAV = [("Packages", "/packages", "packages"), ("Day Tours", "/tours", "tours"), ("Rentals", "/rentals", "rentals"),
       ("About", "/about", "about"), ("Gallery", "/gallery", "gallery"), ("FAQ", "/faq", "faq")]
FOOT_PACKAGES = [("14-Day All-Inclusive", "/package-14-day-namibia"), ("Lodge & Camping Adventure", "/package-lodge-camping"),
                 ("Camping Safari", "/package-camping-safari"), ("Luxury Safari", "/package-luxury-safari"),
                 ("Self-Drive Adventure", "/package-self-drive"), ("Private Guided Tour", "/package-guided-tour"),
                 ("Horse Riding Safari", "/package-horse-riding"), ("Tailor-Made Journey", "/package-tailor-made")]

# photo slug -> default alt (describes what is actually in the photograph)
ALT = {
    "deadvlei-dead-camelthorn-tree-namib-desert": "Lone dead camelthorn tree on the white clay pan of Deadvlei with orange dunes behind",
    "4x4-convoy-on-namib-sand-dunes": "Convoy of white 4x4 safari vehicles parked on a Namib sand dune under a cloudy blue sky",
    "safari-lodge-thatched-entrance-namibia": "Thatched safari lodge entrance and stone courtyard in the Namibian desert",
    "quad-bikes-on-namib-dunes": "Guests with a quad bike on the Namib dunes under a bright blue sky",
    "campfire-night-safari-camp": "Travellers gathered around a campfire at night in a wilderness camp",
    "campfire-flames-in-stone-fire-pit": "Flames rising from a brick fire pit at a Namibian campsite at dusk",
    "campsite-chairs-and-fire-pit-at-dusk": "Camping chairs around a fire pit beside a lake under storm clouds at dusk",
    "sunset-reflected-in-river-northern-namibia": "Orange sunset reflected in a calm river framed by silhouetted trees",
    "cape-fur-seals-on-the-skeleton-coast": "Cape fur seals resting on the sand at a colony on Namibia's Atlantic coast",
    "gravel-road-towards-spitzkoppe": "Gravel road crossing golden grassland towards the granite peaks of Spitzkoppe",
    "golden-grass-and-mountains-namib-desert": "Golden desert grass and acacia trees in front of mountains in the Namib",
    "child-watching-elephants-from-safari-vehicle": "Child watching elephants cross a track from the open roof of a safari vehicle",
    "red-rock-canyon-with-river-bend": "Red sandstone canyon with a river bending through the gorge",
    "light-aircraft-flying-over-namib-dunes": "Light aircraft flying low over the golden dunes of the Namib Desert",
    "giraffe-and-horseback-riders-on-savanna": "A giraffe standing in dry grass beside two horseback riders on a Namibian savanna",
    "horseback-riders-watching-giraffes": "Three horseback riders watching two giraffes among green trees",
    "red-mesas-over-golden-grassland": "Red flat-topped mesas rising above golden grassland under a blue sky",
    "luderitz-colonial-buildings-and-church": "Colourful colonial buildings and a church tower in Lüderitz beside the railway line",
    "white-4x4-safari-vehicle-beside-waterhole": "White 4x4 safari vehicle parked beside a waterhole at sunset",
    "deadvlei-camelthorn-trees-at-sunset": "Dead camelthorn trees silhouetted against an orange sunset sky at Deadvlei",
    "travellers-on-dune-above-walvis-bay-lagoon": "Four travellers standing on a sand dune above the Atlantic coast near Walvis Bay",
    "4x4-parked-on-atlantic-beach-self-drive": "Black 4x4 parked on a gravel beach beside the Atlantic Ocean with a traveller by the open door",
    "spitzkoppe-rock-arch-at-sunset": "Spitzkoppe's granite peaks glowing at sunset through a red rock arch",
    "hilux-4x4-with-rooftop-tent-under-acacia": "White Toyota Hilux with a rooftop tent parked under an acacia tree at a desert campsite",
    "sunset-over-savanna-with-photographers": "Two travellers photographing the sun setting over golden savanna grass",
    "swakopmund-colourful-colonial-facades": "Row of colourful German colonial buildings in Swakopmund",
    "tropic-of-capricorn-sign-namibia": "Two travellers posing beside the Tropic of Capricorn road sign in the Namibian desert",
    "waterberg-plateau-sandstone-cliffs": "Orange sandstone cliffs of the Waterberg Plateau above green bush at sunset",
    "4x4-with-rooftop-tent-at-rock-campsite": "White 4x4 with an open rooftop tent and camp table beside a rock face",
}

LOGO = {"w": 132, "h": 101}
ORG_DESC = ("Erisable Safaris & Tours is a Namibia Tourism Board-registered tour operator in Windhoek arranging "
            "all-inclusive Namibia safari packages, private guided tours, self-drive trips, day tours and 4x4 rentals.")

# ---------------------------------------------------------------------------
# Page data. `type` drives the JSON-LD; `hero` is the LCP image that gets preloaded.
# ---------------------------------------------------------------------------
H = lambda name, path: (name, path)
HOME = H("Home", "/")
PK = H("Packages", "/packages")
PAGES = {
    "index": dict(path="/", type="home", nav=None, og="deadvlei-dead-camelthorn-tree-namib-desert", hero="deadvlei-dead-camelthorn-tree-namib-desert",
        title="Namibia Safari Tours & Packages 2027 | Erisable Safaris",
        desc="All-inclusive Namibia safari packages, private guided tours, self-drive trips and 4x4 rentals from Windhoek. Namibia Tourism Board-registered. Get a free quote.",
        crumbs=[]),
    "packages": dict(path="/packages", type="collection", nav="packages", og="deadvlei-camelthorn-trees-at-sunset", hero="deadvlei-camelthorn-trees-at-sunset",
        title="Namibia Safari Packages 2027 | Erisable Safaris",
        desc="Compare 10 Namibia safari packages: all-inclusive, lodge & camping, luxury, self-drive, guided, horse riding, family and tailor-made. Request a free quote.",
        crumbs=[HOME, ("Packages", "/packages")]),
    "tours": dict(path="/tours", type="tours", nav="tours", og="travellers-on-dune-above-walvis-bay-lagoon", hero="travellers-on-dune-above-walvis-bay-lagoon",
        title="Namibia Day Tours & Destinations | Erisable Safaris",
        desc="Day tours and excursions across Namibia: Sossusvlei, Etosha, Sandwich Harbour, Skeleton Coast, Swakopmund and more. Enquire for dates and a custom quote.",
        crumbs=[HOME, ("Day Tours", "/tours")]),
    "rentals": dict(path="/rentals", type="rentals", nav="rentals", og="hilux-4x4-with-rooftop-tent-under-acacia", hero="hilux-4x4-with-rooftop-tent-under-acacia",
        title="Namibia 4x4 Rental for Self-Drive Safaris | Erisable",
        desc="Rooftop-tent 4x4s, camping kit and GPS for self-drive trips across Namibia, with local support. Request a rental quote from Erisable Safaris in Windhoek.",
        crumbs=[HOME, ("Vehicle Rentals", "/rentals")]),
    "about": dict(path="/about", type="about", nav="about", og="sunset-over-savanna-with-photographers", hero="sunset-over-savanna-with-photographers",
        title="About Erisable Safaris & Tours | Windhoek Tour Operator",
        desc="Meet Erisable Safaris & Tours, a Namibia Tourism Board-registered operator in Windhoek arranging private tours, safaris and bespoke itineraries across Namibia.",
        crumbs=[HOME, ("About", "/about")]),
    "gallery": dict(path="/gallery", type="gallery", nav="gallery", og="golden-grass-and-mountains-namib-desert", hero="golden-grass-and-mountains-namib-desert",
        title="Namibia Safari Photo Gallery | Erisable Safaris",
        desc="Photos of Namibia's landscapes, wildlife and safari moments: Deadvlei, Spitzkoppe, Swakopmund, the Waterberg Plateau, Lüderitz and more.",
        crumbs=[HOME, ("Gallery", "/gallery")]),
    "faq": dict(path="/faq", type="faq", nav="faq", og="deadvlei-camelthorn-trees-at-sunset", hero=None,
        title="Namibia Safari FAQ: Costs, Best Time & Booking | Erisable",
        desc="Answers on Namibia safari costs, the best time to visit, what is included, visas, safety with children, self-drive vs guided trips and how to book.",
        crumbs=[HOME, ("FAQ", "/faq")]),
    "namibia-tour-map": dict(path="/namibia-tour-map", type="map", nav=None, og="golden-grass-and-mountains-namib-desert", hero="red-mesas-over-golden-grassland",
        title="Namibia Tour Map: Safari Destinations | Erisable Safaris",
        desc="Interactive map of Namibia tour destinations: Sossusvlei, Etosha, Skeleton Coast, Swakopmund, Fish River Canyon and more, with the trips that visit each.",
        crumbs=[HOME, ("Tour Map", "/namibia-tour-map")]),
    "best-time-to-visit-namibia": dict(path="/best-time-to-visit-namibia", type="guide", nav=None, og="child-watching-elephants-from-safari-vehicle", hero="child-watching-elephants-from-safari-vehicle",
        title="Best Time to Visit Namibia in 2027 | Erisable Safaris",
        desc="When to visit Namibia in 2027: seasons, Easter, summer, Thanksgiving and Christmas holiday periods, and which safari packages suit each.",
        crumbs=[HOME, ("Best Time to Visit", "/best-time-to-visit-namibia")]),
    "contact": dict(path="/contact", type="contact", nav="contact", og="campsite-chairs-and-fire-pit-at-dusk", hero="campsite-chairs-and-fire-pit-at-dusk",
        title="Contact & Book a Namibia Safari | Erisable Safaris",
        desc="Request a quote for your Namibia safari by WhatsApp, email or enquiry form. Erisable Safaris, 22 Wecke Street, Windhoek. We reply within 24 hours.",
        crumbs=[HOME, ("Contact", "/contact")]),
    "privacy": dict(path="/privacy", type="legal", nav=None, og="deadvlei-camelthorn-trees-at-sunset", hero=None,
        title="Privacy Policy | Erisable Safaris & Tours",
        desc="How Erisable Safaris & Tours collects and uses the personal information you send through our enquiry forms, WhatsApp and email.",
        crumbs=[HOME, ("Privacy Policy", "/privacy")]),
    "terms": dict(path="/terms", type="legal", nav=None, og="deadvlei-camelthorn-trees-at-sunset", hero=None,
        title="Terms & Conditions | Erisable Safaris & Tours",
        desc="Terms of use for the Erisable Safaris & Tours website and how quotes, enquiries and bookings are handled.",
        crumbs=[HOME, ("Terms & Conditions", "/terms")]),
    "404": dict(path="/404", type="404", nav=None, og="deadvlei-camelthorn-trees-at-sunset", hero=None,
        title="Page not found | Erisable Safaris", desc="This page could not be found. Browse Namibia safari packages, day tours and rentals from Erisable Safaris.",
        crumbs=[], robots="noindex, follow"),
}
def pkg(slug, title, desc, photo, name, short, **kw):
    PAGES["package-" + slug] = dict(path="/package-" + slug, type="package", nav="packages", og=photo, hero=photo, title=title, desc=desc,
                                    name=name, short=short, crumbs=[HOME, PK, (short, "/package-" + slug)], **kw)
pkg("14-day-namibia", "14-Day Namibia Safari: All-Inclusive Package | Erisable",
    "A 14-day, 13-night all-inclusive Namibia safari through Sossusvlei, Swakopmund, Damaraland and Etosha with lodges, meals, park fees and a guide. 2–8 travellers.",
    "4x4-convoy-on-namib-sand-dunes", "14-Day Namibia All-Inclusive Experience", "14-Day All-Inclusive")
pkg("lodge-camping", "12-Day Namibia Lodge & Camping Safari | Erisable Safaris",
    "Twelve days combining 6 lodge nights and 5 nights camping across Sossusvlei, Swakopmund, Damaraland and Etosha. Meals, guide and camping equipment included.",
    "safari-lodge-thatched-entrance-namibia", "12-Day Namibia Lodge & Camping Adventure", "Lodge & Camping")
pkg("camping-safari", "12-Day Namibia Camping Safari | Erisable Safaris",
    "A fully equipped 12-day camping safari through the Namib Desert, Damaraland, Etosha and Waterberg with a guide, camp meals and all camping gear. Groups of 4–10.",
    "campfire-flames-in-stone-fire-pit", "12-Day Namibia Camping Safari", "Camping Safari")
pkg("luxury-safari", "Luxury Namibia Safari with Private Guides | Erisable Safaris",
    "A 12–14 day luxury Namibia safari with five-star lodges, fine dining and private guided activities for 2–6 travellers. Enquire for a tailored itinerary.",
    "white-4x4-safari-vehicle-beside-waterhole", "Luxury Namibia Safari", "Luxury Safari")
pkg("self-drive", "Namibia Self-Drive Safari: Routes & 4x4 Hire | Erisable",
    "Plan a self-drive Namibia safari: 4x4 with rooftop tent, day-by-day route, accommodation bookings and park permits arranged. 7–21 days, fully customisable.",
    "4x4-parked-on-atlantic-beach-self-drive", "Self-Drive Namibia Adventure", "Self-Drive Adventure")
pkg("guided-tour", "Private Guided Namibia Safari with Driver-Guide | Erisable",
    "Travel Namibia with your own private driver-guide and 4x4. Customisable 7–14 day itineraries for 2–22 travellers, with accommodation, meals and park fees.",
    "golden-grass-and-mountains-namib-desert", "Private Guided Namibia Tour", "Private Guided Tour")
pkg("horse-riding", "15-Day Namibia Horse Riding Safari | Erisable Safaris",
    "A 15-day horseback safari in Namibia for confident riders: wildlife viewing from horseback, savannah canters and nature-reserve trails. Groups of 4–8 riders.",
    "giraffe-and-horseback-riders-on-savanna", "15-Day Namibia Horse Riding Safari", "Horse Riding Safari")
pkg("family-adventure", "Namibia Family Safari for Kids & Parents | Erisable Safaris",
    "A family-friendly Namibia safari with flexible pacing, shorter drives, family accommodation and kid-friendly activities. 10–14 days recommended.",
    "child-watching-elephants-from-safari-vehicle", "Namibia Family Adventure", "Family Adventure")
pkg("fly-in-safari", "Skeleton Coast Expedition: 4 Days from Swakopmund | Erisable",
    "A 4-day, 3-night Skeleton Coast expedition from Swakopmund: shipwrecks, Cape Cross seal colony, Clay Castles and desert-adapted wildlife. Groups of 4–8.",
    "light-aircraft-flying-over-namib-dunes", "Skeleton Coast Expedition", "Skeleton Coast Expedition")
pkg("tailor-made", "Tailor-Made Namibia Safari: Custom Trips | Erisable Safaris",
    "Design your own Namibia trip: luxury, camping, fly-in, self-drive or guided. We plan and book accommodation, transport and activities around your dates and budget.",
    "tropic-of-capricorn-sign-namibia", "Tailor-Made Namibia Journey", "Tailor-Made Journey")


def url(path):
    return SITE + (path if path != "/" else "/")

def esc(s):
    return (s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;"))

# ---------------------------------------------------------------------------
# helpers: icons, images, macros
# ---------------------------------------------------------------------------
def icon(name, extra=""):
    cls = "icon" + (" " + extra if extra else "")
    return f'<svg class="{cls}" aria-hidden="true" focusable="false"><use href="/images/icons.svg#{name}"/></svg>'

def srcset(slug):
    m = MANIFEST[slug]
    return ", ".join(f"/images/optimized/{slug}-{w}.webp {w}w" for w in m["widths"])

def best_src(slug):
    m = MANIFEST[slug]
    ws = [w for w in m["widths"] if w >= 800] or m["widths"]
    return f"/images/optimized/{slug}-{ws[0]}.webp"

PIXEL = "data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=="

def expand_img(tag):
    slug = tag["data-photo"]
    m = MANIFEST[slug]
    alt = tag.get("alt")
    if (alt is None or alt == "") and not tag.has_attr("data-decorative"):
        alt = ALT.get(slug, "")
    if tag.has_attr("data-decorative"):
        del tag["data-decorative"]
        alt = ""
    sizes = tag.get("data-sizes", "100vw")
    eager = tag.has_attr("data-eager")
    lazy_src = tag.has_attr("data-lazy-src")
    for a in ("src", "srcset", "sizes", "loading", "decoding", "fetchpriority", "data-src", "data-srcset"):
        if tag.has_attr(a):
            del tag[a]
    tag["alt"] = alt
    if lazy_src:
        tag["src"] = PIXEL
        tag["data-src"] = best_src(slug)
        tag["data-srcset"] = srcset(slug)
        tag["sizes"] = sizes
    else:
        tag["src"] = best_src(slug)
        tag["srcset"] = srcset(slug)
        tag["sizes"] = sizes
    tag["width"] = str(m["w"])
    tag["height"] = str(m["h"])
    tag["decoding"] = "async"
    if eager:
        tag["fetchpriority"] = "high"
    elif not lazy_src:
        tag["loading"] = "lazy"

def crumbs_html(meta):
    items = []
    for i, (name, path) in enumerate(meta["crumbs"]):
        if i == len(meta["crumbs"]) - 1:
            items.append(f'<li><span aria-current="page">{esc(name)}</span></li>')
        else:
            items.append(f'<li><a href="{path}">{esc(name)}</a></li>')
    return '<nav class="crumbs" aria-label="Breadcrumb"><ol>' + "".join(items) + "</ol></nav>"

def wa_link(msg):
    return WA + "?text=" + urllib.parse.quote(msg, safe="")

def expand_macros(html, meta):
    html = re.sub(r"\{\{i:([a-z0-9-]+)(?::([a-z0-9 -]+))?\}\}", lambda m: icon(m.group(1), m.group(2) or ""), html)
    html = re.sub(r"\{\{wa:(.*?)\}\}", lambda m: wa_link(m.group(1).replace("&amp;", "&").replace("&#39;", "'")), html)
    html = html.replace("{{crumbs}}", crumbs_html(meta))
    return html

# ---------------------------------------------------------------------------
# JSON-LD
# ---------------------------------------------------------------------------
def org_node():
    return {
        "@type": "TravelAgency", "@id": SITE + "/#organization",
        "name": "Erisable Safaris & Tours", "alternateName": "Erisable Safaris", "url": SITE + "/",
        "logo": {"@type": "ImageObject", "@id": SITE + "/#logo", "url": SITE + "/images/logo.png", "width": LOGO["w"], "height": LOGO["h"]},
        "image": SITE + "/images/og/deadvlei-dead-camelthorn-tree-namib-desert.jpg",
        "description": ORG_DESC, "email": EMAIL, "telephone": PHONE_INTL,
        "address": {"@type": "PostalAddress", "streetAddress": "22 Wecke Street", "addressLocality": "Windhoek",
                    "addressRegion": "Khomas", "postalCode": "9000", "addressCountry": "NA"},
        "geo": {"@type": "GeoCoordinates", "latitude": -22.5609, "longitude": 17.0658},
        "areaServed": [{"@type": "Country", "name": "Namibia"}, {"@type": "Place", "name": "Southern Africa"}],
        "contactPoint": [{"@type": "ContactPoint", "contactType": "customer service", "telephone": PHONE_INTL, "email": EMAIL, "availableLanguage": "English"}],
        "sameAs": ["https://www.facebook.com/erisablesafaris", "https://www.instagram.com/erisablesafaris"],
    }

def website_node():
    return {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Erisable Safaris & Tours", "inLanguage": "en",
            "description": "Namibia safari packages, guided tours, self-drive trips, day tours and 4x4 rentals from Windhoek.",
            "publisher": {"@id": SITE + "/#organization"}}

def text_of(node):
    return re.sub(r"\s+", " ", node.get_text(" ", strip=True)).replace(" ,", ",").replace(" .", ".").strip()

def build_jsonld(slug, meta, main_soup):
    u = url(meta["path"])
    t = meta["type"]
    page_type = {"collection": "CollectionPage", "tours": "CollectionPage", "about": "AboutPage", "contact": "ContactPage",
                 "faq": "FAQPage", "gallery": "CollectionPage", "map": "CollectionPage"}.get(t, "WebPage")
    page = {"@type": page_type, "@id": u + "#webpage", "url": u, "name": meta["title"], "description": meta["desc"],
            "inLanguage": "en", "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#organization"}}
    img_slug = meta.get("og")
    if img_slug in MANIFEST:
        page["primaryImageOfPage"] = {"@type": "ImageObject", "url": f"{SITE}/images/og/{img_slug}.jpg", "caption": ALT.get(img_slug, "")}
    graph = [org_node(), website_node(), page]
    if len(meta["crumbs"]) > 1:
        page["breadcrumb"] = {"@id": u + "#breadcrumb"}
        graph.append({"@type": "BreadcrumbList", "@id": u + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": url(p)} for i, (n, p) in enumerate(meta["crumbs"])]})
    if t == "package":
        trip = {"@type": "TouristTrip", "@id": u + "#trip", "name": meta["name"], "description": meta["desc"], "url": u,
                "image": f"{SITE}/images/og/{img_slug}.jpg", "provider": {"@id": SITE + "/#organization"},
                "isPartOf": {"@id": u + "#webpage"}}
        steps = []
        for li in main_soup.select("ol.timeline li"):
            time = li.select_one(".time")
            act = li.select_one(".activity")
            if act:
                label = (text_of(time) + ": " if time and text_of(time) else "") + text_of(act)
                steps.append(label)
        if steps:
            trip["itinerary"] = {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": s} for i, s in enumerate(steps)]}
        graph.append(trip)
        page["mainEntity"] = {"@id": u + "#trip"}
    elif t == "collection" and slug == "packages":
        items = []
        for a in main_soup.select("article.card h3 a"):
            items.append({"@type": "ListItem", "position": len(items) + 1, "name": text_of(a), "url": SITE + a["href"]})
        page["mainEntity"] = {"@type": "ItemList", "name": "Namibia safari packages", "numberOfItems": len(items), "itemListElement": items}
    elif t in ("tours", "map"):
        items = []
        for h in main_soup.select("#destinations article.card h3"):
            card = h.find_parent("article")
            desc = card.find("p")
            dest = {"@type": "TouristDestination", "name": text_of(h), "description": text_of(desc) if desc else ""}
            if card.get("data-lat"):   # only the map page carries coordinates
                dest["geo"] = {"@type": "GeoCoordinates", "latitude": float(card["data-lat"]), "longitude": float(card["data-lon"])}
                dest["url"] = u + "#" + card["id"]
            items.append({"@type": "ListItem", "position": len(items) + 1, "item": dest})
        page["mainEntity"] = {"@type": "ItemList", "name": "Namibia destinations and day tours" if t == "tours" else "Namibia tour destinations map", "numberOfItems": len(items), "itemListElement": items}
    elif t == "rentals":
        offers = []
        for h in main_soup.select("#vehicles article.card h3"):
            card = h.find_parent("article")
            desc = card.find("p")
            offers.append({"@type": "Offer", "itemOffered": {"@type": "Service", "name": text_of(h), "description": text_of(desc) if desc else ""}})
        svc = {"@type": "Service", "@id": u + "#service", "name": "4x4 vehicle rentals for self-drive Namibia safaris", "serviceType": "Vehicle rental",
               "description": meta["desc"], "url": u, "provider": {"@id": SITE + "/#organization"}, "areaServed": {"@type": "Country", "name": "Namibia"},
               "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Rental options", "itemListElement": offers}}
        graph.append(svc)
        page["mainEntity"] = {"@id": u + "#service"}
    elif t == "faq":
        qs = []
        for d in main_soup.select("details.faq"):
            q = text_of(d.select_one("summary"))
            a = text_of(d.select_one(".faq__body"))
            qs.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}})
        page["mainEntity"] = qs
    elif t == "gallery":
        imgs = []
        for b in main_soup.select("[data-lightbox]"):
            imgs.append({"@type": "ImageObject", "contentUrl": SITE + b["data-full"], "caption": b.get("data-caption", ""),
                         "description": b.get("data-alt", "")})
        page["hasPart"] = imgs
    elif t == "contact":
        page["mainEntity"] = {"@id": SITE + "/#organization"}
    elif t == "about":
        page["mainEntity"] = {"@id": SITE + "/#organization"}
    return {"@context": "https://schema.org", "@graph": graph}

# ---------------------------------------------------------------------------
# head / header / footer
# ---------------------------------------------------------------------------
def head(slug, meta, jsonld):
    u = url(meta["path"])
    og_slug = meta["og"]
    og_url = f"{SITE}/images/og/{og_slug}.jpg"
    ow = min(1200, MANIFEST[og_slug]["w"])
    oh = round(ow / 1.91)
    robots = meta.get("robots", "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1")
    t = esc(meta["title"])
    d = esc(meta["desc"])
    parts = [
        '<!doctype html>', '<html lang="en">', '<head>', '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f'<title>{t}</title>', f'<meta name="description" content="{d}">',
        f'<link rel="canonical" href="{u}">', f'<meta name="robots" content="{robots}">',
        '<meta name="theme-color" content="#1b1612">',
    ]
    if slug == "index":
        parts.append('<meta name="google-site-verification" content="O6ySPD6GdxB83v9b8H8ySmiGcdQe6E_CZiAakvp_XpU">')
    parts += [
        '<meta property="og:type" content="website">', f'<meta property="og:url" content="{u}">',
        f'<meta property="og:title" content="{t}">', f'<meta property="og:description" content="{d}">',
        f'<meta property="og:image" content="{og_url}">', f'<meta property="og:image:width" content="{ow}">',
        f'<meta property="og:image:height" content="{oh}">', f'<meta property="og:image:alt" content="{esc(ALT.get(og_slug, ""))}">',
        '<meta property="og:site_name" content="Erisable Safaris & Tours">', '<meta property="og:locale" content="en_GB">',
        '<meta name="twitter:card" content="summary_large_image">', f'<meta name="twitter:title" content="{t}">',
        f'<meta name="twitter:description" content="{d}">', f'<meta name="twitter:image" content="{og_url}">',
        f'<meta name="twitter:image:alt" content="{esc(ALT.get(og_slug, ""))}">',
        '<link rel="icon" href="/favicon.ico" sizes="any">',
        '<link rel="icon" type="image/png" sizes="32x32" href="/images/favicon-32x32.png">',
        '<link rel="icon" type="image/png" sizes="16x16" href="/images/favicon-16x16.png">',
        '<link rel="apple-touch-icon" sizes="180x180" href="/images/apple-touch-icon.png">',
        '<link rel="manifest" href="/site.webmanifest">',
        '<link rel="preload" href="/fonts/inter-latin-variable.woff2" as="font" type="font/woff2" crossorigin>',
        '<link rel="preload" href="/fonts/fraunces-latin-500.woff2" as="font" type="font/woff2" crossorigin>',
    ]
    if meta.get("hero"):
        parts.append(f'<link rel="preload" as="image" href="{best_src(meta["hero"])}" imagesrcset="{srcset(meta["hero"])}" imagesizes="100vw" fetchpriority="high">')
    parts += [
        f'<link rel="stylesheet" href="/styles.css?v={ASSET_V}">',
        "<script>document.documentElement.classList.add('js')</script>",
        '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False, separators=(",", ":")) + "</script>",
        "</head>",
    ]
    return "\n".join(parts)

def header(meta):
    cur = meta.get("nav")
    def a(label, path, key, extra=""):
        c = ' aria-current="page"' if key and key == cur else ""
        return f'<li{extra}><a href="{path}"{c}>{label}</a></li>'
    links = ['<li class="nav__home"><a href="/">Home</a></li>'] + [a(n, p, k) for n, p, k in NAV]
    links.append('<li class="nav__menu-cta"><a href="/contact"' + (' aria-current="page"' if cur == "contact" else "") + '>Get a quote</a></li>')
    return f'''<a class="skip-link" href="#main">Skip to main content</a>
<header class="site-header">
  <div class="nav-shell">
    <nav class="nav" aria-label="Primary">
      <a class="brand" href="/" aria-label="Erisable Safaris &amp; Tours — home"><img src="/images/optimized/erisable-safaris-logo-132.webp" width="132" height="101" alt=""><span class="brand__name">Erisable Safaris</span></a>
      <ul class="nav__links" id="primary-menu">
        {chr(10).join("        " + l for l in links).strip()}
      </ul>
      <a class="btn btn--sm nav__cta" href="/contact"{' aria-current="page"' if cur == "contact" else ""}>Get a quote {icon("arrow-right")}</a>
      <button class="nav__toggle" type="button" aria-expanded="false" aria-controls="primary-menu" aria-label="Open menu">{icon("menu", "icon-open")}{icon("close", "icon-close")}</button>
    </nav>
  </div>
</header>'''

def footer(meta):
    pk = "\n".join(f'          <li><a href="{p}">{esc(n)}</a></li>' for n, p in FOOT_PACKAGES)
    ex = "\n".join(f'          <li><a href="{p}">{n}</a></li>' for n, p in [("Home", "/"), ("Packages", "/packages"), ("Day Tours", "/tours"), ("Vehicle Rentals", "/rentals"), ("Tour Map", "/namibia-tour-map"), ("Best Time to Visit", "/best-time-to-visit-namibia"), ("About", "/about"), ("Gallery", "/gallery"), ("FAQ", "/faq"), ("Contact", "/contact")])
    return f'''<footer class="site-footer on-dark">
  <div class="container footer-grid">
    <div class="footer-brand">
      <a class="brand" href="/" aria-label="Erisable Safaris &amp; Tours — home"><img src="/images/optimized/erisable-safaris-logo-132.webp" width="132" height="101" alt="" loading="lazy"><span class="brand__name">Erisable Safaris</span></a>
      <p>Namibia safari packages, private guided tours, day tours and 4x4 rentals, arranged by local experts in Windhoek.</p>
      <div class="footer-ntb"><img src="/images/optimized/namibia-tourism-board-registered-badge-120.webp" srcset="/images/optimized/namibia-tourism-board-registered-badge-120.webp 120w, /images/optimized/namibia-tourism-board-registered-badge-240.webp 240w" sizes="52px" width="52" height="52" alt="Namibia Tourism Board registered badge" loading="lazy"><span>Registered with the Namibia Tourism Board</span></div>
      <ul class="social-links">
        <li><a href="https://www.instagram.com/erisablesafaris" target="_blank" rel="noopener noreferrer" aria-label="Erisable Safaris on Instagram (opens in a new tab)">{icon("instagram")}</a></li>
        <li><a href="https://www.facebook.com/erisablesafaris" target="_blank" rel="noopener noreferrer" aria-label="Erisable Safaris on Facebook (opens in a new tab)">{icon("facebook")}</a></li>
        <li><a href="{WA}" target="_blank" rel="noopener noreferrer" aria-label="Chat on WhatsApp (opens in a new tab)">{icon("whatsapp")}</a></li>
        <li><a href="mailto:{EMAIL}" aria-label="Email Erisable Safaris">{icon("envelope")}</a></li>
      </ul>
    </div>
    <nav aria-labelledby="foot-explore">
      <h2 id="foot-explore">Explore</h2>
      <ul>
{ex}
      </ul>
    </nav>
    <nav aria-labelledby="foot-packages">
      <h2 id="foot-packages">Popular packages</h2>
      <ul>
{pk}
      </ul>
    </nav>
    <div>
      <h2>Contact</h2>
      <ul class="footer-contact">
        <li>{icon("location-dot")}<span>22 Wecke Street,<br>Windhoek, Namibia</span></li>
        <li>{icon("whatsapp")}<a href="{WA}">WhatsApp {PHONE_DISPLAY}</a></li>
        <li>{icon("phone")}<a href="tel:{PHONE_INTL}">{PHONE_DISPLAY}</a></li>
        <li>{icon("envelope")}<a href="mailto:{EMAIL}">{EMAIL}</a></li>
      </ul>
    </div>
  </div>
  <div class="container footer-bottom">
    <span>© <span data-year>2027</span> Erisable Safaris &amp; Tours. All rights reserved.</span>
    <ul><li><a href="/privacy">Privacy</a></li><li><a href="/terms">Terms</a></li></ul>
  </div>
</footer>'''

def wa_float(meta):
    msg = "Hi! I'm interested in the " + meta["name"] + "." if meta["type"] == "package" else "Hi Erisable Safaris! I'd like to plan a Namibia trip."
    return f'<aside aria-label="WhatsApp"><a class="wa-float" href="{wa_link(msg)}" target="_blank" rel="noopener noreferrer" aria-label="Chat on WhatsApp (opens in a new tab)">{icon("whatsapp")}<span>Chat on WhatsApp</span></a></aside>'

# ---------------------------------------------------------------------------
def build(slug, check=False):
    meta = PAGES[slug]
    path = os.path.join(ROOT, slug + ".html")
    src = open(path, encoding="utf-8").read()
    m = re.search(r"<main\b[^>]*>.*?</main>", src, re.S)
    if not m:
        raise SystemExit(f"{slug}.html has no <main>")
    main = m.group(0)
    main = expand_macros(main, meta)
    soup = BeautifulSoup(main, "html.parser")
    main_el = soup.find("main")
    main_el["id"] = "main"
    for tag in soup.select("img[data-photo]"):
        expand_img(tag)
    main_html = str(soup)
    # keep the document readable: BeautifulSoup leaves void tags as <br/>; normalise to HTML5 style
    main_html = re.sub(r"<(br|img|input|hr|use|path)([^>]*?)\s*/>", lambda mm: f"<{mm.group(1)}{mm.group(2)}>" if mm.group(1) in ("br", "img", "input", "hr") else mm.group(0), main_html)
    jsonld = build_jsonld(slug, meta, soup)
    out = "\n".join([head(slug, meta, jsonld), "<body>", header(meta), main_html, footer(meta), wa_float(meta),
                     f'<script src="/script.js?v={ASSET_V}" defer></script>', "</body>", "</html>", ""])
    return path, out, src

LASTMOD = "2026-12-21"   # update when page content changes materially (honest lastmod; do not auto-bump)

def sitemap_xml():
    rows = []
    for slug, meta in PAGES.items():
        if "noindex" in (meta.get("robots") or ""):
            continue
        loc = SITE + meta["path"]
        rows.append(f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{LASTMOD}</lastmod>\n  </url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(rows) + "\n</urlset>\n")

if __name__ == "__main__":
    check = "--check" in sys.argv
    changed = []
    for slug in PAGES:
        if not os.path.exists(os.path.join(ROOT, slug + ".html")):
            print("skip (no source yet):", slug)
            continue
        path, out, src = build(slug)
        if out != src:
            changed.append(slug)
            if not check:
                open(path, "w", encoding="utf-8").write(out)
    sm = sitemap_xml()
    smp = os.path.join(ROOT, "sitemap.xml")
    if not os.path.exists(smp) or open(smp, encoding="utf-8").read() != sm:
        changed.append("sitemap.xml")
        if not check:
            open(smp, "w", encoding="utf-8").write(sm)
    print(("would change: " if check else "updated: ") + ", ".join(changed) if changed else "all pages already in sync")
    sys.exit(1 if (check and changed) else 0)
