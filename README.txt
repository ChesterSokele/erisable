Erisable Safaris & Tours - static website
=========================================

Plain HTML + one stylesheet (styles.css) + one script (script.js). Hosted on Netlify (publish directory ".", no build step).
Canonical URLs are extensionless (/packages, /package-horse-riding); _redirects 301s the old .html addresses.

Editing
-------
* Page content lives inside <main> of each *.html file. Edit it by hand.
* Everything shared (<head> metadata, canonical/OG tags, JSON-LD, floating nav, footer, WhatsApp button, responsive <img> attributes)
  and sitemap.xml are GENERATED. Change them in scripts/sync_shared.py (PAGES dict for titles/descriptions/images), then run:

      pip install beautifulsoup4 pillow
      python3 scripts/sync_shared.py            # rewrite pages + sitemap.xml
      python3 scripts/sync_shared.py --check    # CI-style check, exits 1 if anything is out of sync

  Macros usable inside <main>:  {{i:icon-name}}  {{wa:Pre-filled WhatsApp text}}  {{crumbs}}
  <img data-photo="slug" alt="..."> fills src/srcset/width/height from images/optimized/manifest.json.
* After changing styles.css or script.js, bump ASSET_V in scripts/sync_shared.py and re-run it (cache busting).

Images, fonts, icons
--------------------
* Original photos stay in images/ (untouched). scripts/build_assets.py generates images/optimized (WebP sizes), images/og (social
  previews), images/icons.svg (Font Awesome Free icons, CC BY 4.0) and fonts/ (Inter + Fraunces, SIL OFL 1.1; installed from npm
  packages: @fontsource-variable/inter, @fontsource/fraunces, @fortawesome/fontawesome-free, sharp not needed - Pillow is used).
  To add a photo: add it to the PHOTOS table in build_assets.py, run it, then add a description to ALT in sync_shared.py.
* scripts/make_favicons.py regenerates the favicon set from images/logo.png.

Forms
-----
Enquiry forms post to Web3Forms (api.web3forms.com) with fetch and fall back to WhatsApp/email if the request fails. The Web3Forms access
key in the forms is a public client-side key by design; restrict it to erisablesafaris.com in the Web3Forms dashboard.

Content that needs the owner's confirmation is listed in the implementation report delivered with this change.
