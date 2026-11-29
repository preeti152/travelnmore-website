# Travel N More — website

A multi-page travel studio website: home, journeys explorer, 14 journey pages,
17 destination pages, experiences, services, about, journal, contact, FAQ,
wishlist, privacy, terms and 404.

Plain HTML/CSS/JS in `public/` — no framework, no build step on Vercel.

## Edit content

All text, journeys, destinations, articles and photos live in **`content.py`**.
After editing, regenerate the pages:

```bash
python3 build.py
```

Then commit and push — Vercel redeploys automatically.

## Before going live

1. **`public/assets/js/config.js`** — add WhatsApp, phone, email, Instagram,
   Facebook and a `formEndpoint` (e.g. a free Formspree form). Without
   `formEndpoint`, WhatsApp or email, enquiries are **not delivered**.
2. **`content.py` → `SITE["url"]`** — set your real domain, run
   `python3 build.py` (fixes canonical links, sitemap and share previews).

## Structure

```
content.py              all site content (edit this)
build.py                page generator (python3 build.py)
public/                 the deployed website
  assets/css/styles.css design system
  assets/js/main.js     slideshow, filters, wishlist, forms, lightbox…
  assets/js/config.js   contact details + form endpoint
  assets/brand/         logo, emblem, wordmark, icons
brand-source/           original logo file
vercel.json             Vercel settings (serves /public)
```

Photos are from Unsplash (free licence) served via Unsplash's image CDN.
Replace IDs in `content.py → IMG` with your own photography anytime.
