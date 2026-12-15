#!/usr/bin/env python3
"""Generate optimised image derivatives, OG images, the SVG icon sprite and self-hosted fonts.

Usage:  python3 scripts/build_assets.py [--node-modules PATH]

* images/optimized/<descriptive-name>-<width>.webp   responsive WebP derivatives (never upscaled)
* images/optimized/manifest.json                     name -> source file, intrinsic size, available widths
* images/og/<descriptive-name>.jpg                   1.91:1 social-share images
* images/icons.svg                                   SVG sprite (Font Awesome Free, CC BY 4.0) replacing the CDN stylesheet
* fonts/*.woff2                                      Inter (variable) + Fraunces, self-hosted

The original photographs in images/ are left untouched (they stay valid for old links / caches).
Needs Pillow. Fonts and icons are copied from npm packages (@fortawesome/fontawesome-free,
@fontsource-variable/inter, @fontsource/fraunces) which must be installed in --node-modules.
"""
import json, os, re, shutil, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "images")
NM = None
for i, a in enumerate(sys.argv):
    if a == "--node-modules":
        NM = sys.argv[i + 1]
NM = NM or os.path.join(ROOT, "node_modules")

# source file -> (descriptive slug, focal point used for the OG crop as (x, y) fractions)
PHOTOS = {
    "desrt.jpg": ("deadvlei-dead-camelthorn-tree-namib-desert", (0.5, 0.55)),
    "deca.jpg": ("4x4-convoy-on-namib-sand-dunes", (0.6, 0.65)),
    "lodge.jpg": ("safari-lodge-thatched-entrance-namibia", (0.5, 0.55)),
    "bike.jpg": ("quad-bikes-on-namib-dunes", (0.5, 0.6)),
    "camp.jpg": ("campfire-night-safari-camp", (0.6, 0.45)),
    "camp2.jpg": ("campfire-flames-in-stone-fire-pit", (0.5, 0.6)),
    "camp3.jpg": ("campsite-chairs-and-fire-pit-at-dusk", (0.5, 0.6)),
    "cap.jpg": ("sunset-reflected-in-river-northern-namibia", (0.5, 0.5)),
    "coc.jpg": ("cape-fur-seals-on-the-skeleton-coast", (0.5, 0.6)),
    "damara.jpg": ("gravel-road-towards-spitzkoppe", (0.5, 0.5)),
    "des.jpg": ("golden-grass-and-mountains-namib-desert", (0.5, 0.45)),
    "fam.jpg": ("child-watching-elephants-from-safari-vehicle", (0.5, 0.5)),
    "fis.jpg": ("red-rock-canyon-with-river-bend", (0.5, 0.5)),
    "flyin.jpeg": ("light-aircraft-flying-over-namib-dunes", (0.5, 0.5)),
    "gira.jpeg": ("giraffe-and-horseback-riders-on-savanna", (0.5, 0.55)),
    "horse.jpeg": ("horseback-riders-watching-giraffes", (0.5, 0.5)),
    "koa.jpg": ("red-mesas-over-golden-grassland", (0.5, 0.5)),
    "lud.jpg": ("luderitz-colonial-buildings-and-church", (0.5, 0.5)),
    "lux.jpeg": ("white-4x4-safari-vehicle-beside-waterhole", (0.5, 0.5)),
    "nau.jpg": ("deadvlei-camelthorn-trees-at-sunset", (0.5, 0.5)),
    "oce.jpg": ("travellers-on-dune-above-walvis-bay-lagoon", (0.5, 0.55)),
    "selfdr.jpg": ("4x4-parked-on-atlantic-beach-self-drive", (0.5, 0.62)),
    "spits.jpg": ("spitzkoppe-rock-arch-at-sunset", (0.5, 0.5)),
    "standard.jpeg": ("hilux-4x4-with-rooftop-tent-under-acacia", (0.5, 0.5)),
    "sun.jpg": ("sunset-over-savanna-with-photographers", (0.5, 0.35)),
    "swa.jpg": ("swakopmund-colourful-colonial-facades", (0.5, 0.5)),
    "trop.jpg": ("tropic-of-capricorn-sign-namibia", (0.5, 0.65)),
    "water.jpg": ("waterberg-plateau-sandstone-cliffs", (0.5, 0.5)),
    "4x4.jpeg": ("4x4-with-rooftop-tent-at-rock-campsite", (0.5, 0.5)),
}
WIDTHS = [480, 800, 1200, 1600, 2000]


def optimise_images():
    out = os.path.join(IMG, "optimized")
    og = os.path.join(IMG, "og")
    os.makedirs(out, exist_ok=True)
    os.makedirs(og, exist_ok=True)
    manifest = {}
    for src, (slug, (fx, fy)) in PHOTOS.items():
        im = Image.open(os.path.join(IMG, src)).convert("RGB")
        w, h = im.size
        widths = [x for x in WIDTHS if x < w] + [w]
        for tw in widths:
            th = round(h * tw / w)
            im.resize((tw, th), Image.LANCZOS).save(
                os.path.join(out, f"{slug}-{tw}.webp"), "WEBP", quality=78, method=6)
        manifest[slug] = {"src": src, "w": w, "h": h, "widths": widths}
        # Social image: 1.91:1 crop around the focal point
        ow = min(1200, w)
        oh = round(ow / 1.91)
        scale = max(ow / w, oh / h)
        sw, sh = max(ow, round(w * scale)), max(oh, round(h * scale))
        big = im.resize((sw, sh), Image.LANCZOS)
        left = min(max(round(fx * sw - ow / 2), 0), sw - ow)
        top = min(max(round(fy * sh - oh / 2), 0), sh - oh)
        big.crop((left, top, left + ow, top + oh)).save(
            os.path.join(og, f"{slug}.jpg"), "JPEG", quality=84, optimize=True, progressive=True)
    # NTB badge: 900px source is far larger than needed
    ntb = Image.open(os.path.join(IMG, "ntb-logo.jpeg")).convert("RGB")
    for tw in (120, 240):
        ntb.resize((tw, tw), Image.LANCZOS).save(os.path.join(out, f"namibia-tourism-board-registered-badge-{tw}.webp"), "WEBP", quality=88, method=6)
    manifest["namibia-tourism-board-registered-badge"] = {"src": "ntb-logo.jpeg", "w": 240, "h": 240, "widths": [120, 240]}
    logo = Image.open(os.path.join(IMG, "logo.png")).convert("RGBA")
    logo.save(os.path.join(out, "erisable-safaris-logo-132.webp"), "WEBP", quality=95, method=6)
    manifest["erisable-safaris-logo"] = {"src": "logo.png", "w": logo.size[0], "h": logo.size[1], "widths": [logo.size[0]]}
    with open(os.path.join(out, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
    print("images:", len(manifest), "entries")


# icon id used in markup -> Font Awesome 6 file (aliases from the old FA5-style names)
ICONS = {
    # brands
    "whatsapp": "brands/whatsapp", "instagram": "brands/instagram", "facebook": "brands/facebook-f",
    # solid
    "envelope": "envelope", "user-friends": "user-group", "map-marked-alt": "map-location-dot",
    "check-circle": "circle-check", "car": "car", "star": "star", "utensils": "utensils", "clock": "clock",
    "bed": "bed", "user-tie": "user-tie", "campground": "campground", "calendar-alt": "calendar-days",
    "users": "users", "tag": "tag", "shield-alt": "shield-halved", "times-circle": "circle-xmark",
    "road": "road", "phone-alt": "phone", "map": "map", "calendar": "calendar", "route": "route",
    "info-circle": "circle-info", "horse": "horse", "crown": "crown", "sun": "sun", "pencil-alt": "pencil",
    "money-bill-wave": "money-bill-wave", "home": "house", "child": "child", "wine-glass-alt": "wine-glass",
    "wind": "wind", "tree": "tree", "tools": "screwdriver-wrench", "tent": "tent", "suitcase": "suitcase",
    "satellite": "satellite", "question-circle": "circle-question", "paper-plane": "paper-plane",
    "moon": "moon", "map-signs": "signs-post", "lightbulb": "lightbulb", "gas-pump": "gas-pump",
    "fire": "fire", "compass": "compass", "comments": "comments", "wine-bottle": "wine-bottle",
    "wifi": "wifi", "wallet": "wallet", "video": "video", "user-graduate": "user-graduate", "user": "user",
    "tv": "tv", "temperature-high": "temperature-high", "swimming-pool": "person-swimming",
    "suitcase-rolling": "suitcase-rolling", "spa": "spa", "snowflake": "snowflake", "plane": "plane",
    "mountain": "mountain", "images": "images", "hiking": "person-hiking", "heart": "heart",
    "headset": "headset", "gem": "gem", "file-alt": "file-lines", "fan": "fan",
    "exclamation-triangle": "triangle-exclamation", "concierge-bell": "bell-concierge", "cogs": "gears",
    "check": "check", "chair": "chair", "camera": "camera", "calendar-check": "calendar-check",
    "binoculars": "binoculars", "balance-scale": "scale-balanced",
    # new UI icons
    "menu": "bars", "close": "xmark", "chevron-down": "chevron-down", "chevron-left": "chevron-left",
    "chevron-right": "chevron-right", "arrow-right": "arrow-right", "pause": "pause", "play": "play",
    "location-dot": "location-dot", "phone": "phone", "globe": "globe", "leaf": "leaf",
    "certificate": "certificate", "binoculars-2": "binoculars", "paw": "paw", "water": "water",
    "umbrella-beach": "umbrella-beach", "landmark": "landmark", "mountain-sun": "mountain-sun",
    "truck-monster": "truck-monster", "circle-check": "circle-check", "xmark-circle": "circle-xmark",
    "quote": "quote-left",
}


def build_sprite():
    base = os.path.join(NM, "@fortawesome", "fontawesome-free", "svgs")
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" style="display:none">',
             "<!-- Icons: Font Awesome Free by @fontawesome (https://fontawesome.com), CC BY 4.0 licence. Subset generated by scripts/build_assets.py -->"]
    for ident, fa in sorted(ICONS.items()):
        path = os.path.join(base, fa + ".svg") if "/" in fa else os.path.join(base, "solid", fa + ".svg")
        svg = open(path, encoding="utf-8").read()
        vb = re.search(r'viewBox="([^"]+)"', svg).group(1)
        d = "".join(re.findall(r"<path[^>]*?\sd=\"([^\"]+)\"", svg))
        parts.append(f'<symbol id="{ident}" viewBox="{vb}"><path fill="currentColor" d="{d}"/></symbol>')
    parts.append("</svg>")
    open(os.path.join(IMG, "icons.svg"), "w", encoding="utf-8").write("\n".join(parts))
    print("icons:", len(ICONS))


def copy_fonts():
    os.makedirs(os.path.join(ROOT, "fonts"), exist_ok=True)
    pairs = [
        (os.path.join(NM, "@fontsource-variable/inter/files/inter-latin-wght-normal.woff2"), "inter-latin-variable.woff2"),
        (os.path.join(NM, "@fontsource/fraunces/files/fraunces-latin-500-normal.woff2"), "fraunces-latin-500.woff2"),
        (os.path.join(NM, "@fontsource/fraunces/files/fraunces-latin-600-normal.woff2"), "fraunces-latin-600.woff2"),
    ]
    for s, d in pairs:
        shutil.copy(s, os.path.join(ROOT, "fonts", d))
    print("fonts copied (Inter + Fraunces are SIL OFL 1.1)")


if __name__ == "__main__":
    optimise_images()
    build_sprite()
    copy_fonts()
