#!/usr/bin/env python3
"""
TRAVEL N MORE — static site generator (Python 3 standard library only).

    python3 build.py

Reads content.py and writes every page into ./public as plain HTML.
Deploy ./public anywhere (Vercel serves it with no build step).
"""
import datetime
import html
import json
import os
import shutil

from content import (ARTICLES, DESTINATIONS, EXPERIENCES, FAQ, IMG, JOURNEYS, MONTHS, REGIONS, SERVICES, SITE,
                     STYLES)

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "public")
YEAR = datetime.date.today().year
VERSION = datetime.datetime.now().strftime("%Y%m%d%H%M")

DEST = {d["slug"]: d for d in DESTINATIONS}
REGION_NAME = dict(REGIONS)
written = []


# ---------------------------------------------------------------- helpers
def esc(s):
    return html.escape(str(s), quote=True)


def U(key, w, h=None):
    pid = IMG.get(key, key)
    url = f"https://images.unsplash.com/photo-{pid}?auto=format&amp;fit=crop&amp;q=80&amp;w={w}"
    if h:
        url += f"&amp;h={h}"
    return url


def img(key, alt="", sizes="100vw", widths=(480, 768, 1080, 1440, 1920, 2560), cls="", eager=False, extra=""):
    srcset = ", ".join(f"{U(key, w)} {w}w" for w in widths)
    mid = widths[min(len(widths) - 1, 2)]
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="{U(key, mid)}" srcset="{srcset}" sizes="{sizes}" alt="{esc(alt)}" {load} {extra}>'


def img_defer(key, alt="", sizes="100vw", widths=(768, 1080, 1440, 1920, 2560)):
    """Image whose network request is started by JS after first paint (keeps LCP fast)."""
    srcset = ", ".join(f"{U(key, w)} {w}w" for w in widths)
    return f'<img data-srcset="{srcset}" data-src="{U(key, widths[2])}" sizes="{sizes}" alt="{esc(alt)}" decoding="async">'


def icon(name, cls="i"):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'


def spark(cls="spark"):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-spark"/></svg>'


def months_label(ms):
    """[10,11,12,1,2,3] -> 'Oct – Mar'; handles wrap-around and multiple runs."""
    s = sorted(set(ms))
    if len(s) == 12:
        return "Year-round"
    runs, cur = [], [s[0]]
    for m in s[1:]:
        if m == cur[-1] + 1:
            cur.append(m)
        else:
            runs.append(cur)
            cur = [m]
    runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 1 and runs[-1][-1] == 12:
        runs[0] = runs[-1] + runs[0]
        runs.pop()
    runs.sort(key=lambda r: (r[0] if r[0] >= 3 else r[0] + 12))
    out = []
    for r in runs:
        out.append(MONTHS[r[0] - 1] if len(r) == 1 else f"{MONTHS[r[0] - 1]} – {MONTHS[r[-1] - 1]}")
    return ", ".join(out)


def journey_region(j):
    return DEST[j["dest"][0]]["region"]


def journey_months(j):
    ms = set()
    for s in j["dest"]:
        ms |= set(DEST[s]["ideal"])
    return sorted(ms)


def eyebrow(text, n=None, light=False):
    num = f'<span class="eyebrow__n">{esc(n)}</span>' if n else ""
    return f'<p class="eyebrow">{spark()}<span>{esc(text)}</span>{num}</p>'


def sec_head(eb, title_html, lede="", link=None, n=None, center=False):
    link_html = ""
    if link:
        link_html = f'<a class="link-arrow" href="{link[1]}">{esc(link[0])} {icon("arrow")}</a>'
    lede_html = f'<p class="lede">{lede}</p>' if lede else ""
    cls = "sec-head sec-head--center" if center else "sec-head"
    return (f'<div class="{cls}" data-reveal><div class="sec-head__l">{eyebrow(eb, n)}<h2 class="h2">{title_html}</h2></div>'
            f'<div class="sec-head__r">{lede_html}{link_html}</div></div>')


# ---------------------------------------------------------------- components
def journey_card(j, sizes="(max-width: 700px) 92vw, (max-width: 1100px) 46vw, 30vw", hidden=False):
    d0 = DEST[j["dest"][0]]
    region = journey_region(j)
    styles = " ".join(j["styles"])
    months = " ".join(str(m) for m in journey_months(j))
    chips = "".join(f"<li>{esc(STYLES[s]['short'])}</li>" for s in j["styles"][:3])
    hid = " hidden" if hidden else ""
    return f'''<article class="jcard" data-jcard data-slug="{j['slug']}" data-region="{region}" data-dest="{' '.join(j['dest'])}" data-styles="{styles}" data-nights="{j['nights']}" data-months="{months}" data-title="{esc(j['title'].lower())}"{hid}>
  <a class="jcard__media" href="/journeys/{j['slug']}/" tabindex="-1" aria-hidden="true">{img(j['img'], '', sizes, (480, 768, 1080, 1440))}<span class="jcard__tag">{esc(d0['name'])}</span></a>
  <button class="heart" type="button" data-heart="{j['slug']}" aria-pressed="false" aria-label="Save {esc(j['title'])} to your wishlist">{icon('heart')}</button>
  <div class="jcard__body">
    <p class="jcard__meta"><span>{icon('moon')}{j['nights']} nights</span><span>{icon('calendar')}{esc(months_label(journey_months(j)))}</span></p>
    <h3 class="jcard__title"><a href="/journeys/{j['slug']}/">{esc(j['title'])}</a></h3>
    <p class="jcard__route">{esc(j['route'])}</p>
    <div class="jcard__foot"><ul class="chips-mini">{chips}</ul><span class="jcard__go">{icon('arrow')}</span></div>
  </div>
</article>'''


def dest_card(d, sizes="(max-width: 700px) 92vw, (max-width: 1100px) 46vw, 31vw", cls="dcard"):
    return f'''<a class="{cls}" href="/destinations/{d['slug']}/" data-reveal>
  <figure class="{cls}__media">{img(d['img'], d['name'], sizes, (480, 768, 1080, 1440, 1920))}</figure>
  <div class="{cls}__body">
    <p class="{cls}__country">{esc(d['country'])}</p>
    <h3 class="{cls}__name">{esc(d['name'])}</h3>
    <p class="{cls}__line">{esc(d['tagline'])}</p>
    <p class="{cls}__season">{icon('calendar')}Best {esc(months_label(d['ideal']))}</p>
  </div>
</a>'''


def article_card(a, big=False):
    cls = "acard acard--big" if big else "acard"
    sizes = "(max-width: 900px) 92vw, 60vw" if big else "(max-width: 900px) 92vw, 30vw"
    return f'''<a class="{cls}" href="/journal/{a['slug']}/" data-reveal>
  <figure class="acard__media">{img(a['img'], '', sizes, (480, 768, 1080, 1440, 1920))}</figure>
  <div class="acard__body"><p class="acard__meta"><span>{esc(a['tag'])}</span><span>{a['read']} min read</span></p>
  <h3 class="acard__title">{esc(a['title'])}</h3><p class="acard__dek">{esc(a['dek'])}</p>
  <span class="link-arrow">Read the story {icon('arrow')}</span></div>
</a>'''


def month_chart(d):
    bars = []
    for i, m in enumerate(MONTHS, start=1):
        lvl = "ideal" if i in d["ideal"] else ("good" if i in d["good"] else "off")
        label = {"ideal": "Ideal", "good": "Good", "off": "Off-season"}[lvl]
        bars.append(f'<li class="mchart__m mchart__m--{lvl}" title="{m}: {label}"><span class="mchart__bar"></span><span class="mchart__l">{m[0]}<span class="sr-only">{m[1:]} — {label}</span></span></li>')
    return (f'<div class="mchart"><ol class="mchart__bars">{"".join(bars)}</ol>'
            f'<p class="mchart__key"><span class="k k--ideal"></span>Ideal<span class="k k--good"></span>Good<span class="k k--off"></span>Quieter</p></div>')


def enquiry_form(context="", compact=False, title="Plan this journey"):
    dest_opts = "".join(f'<option value="{esc(d["name"])}">{esc(d["name"])}</option>' for d in DESTINATIONS)
    style_opts = "".join(f'<option value="{esc(v["short"])}">{esc(v["name"])}</option>' for v in STYLES.values())
    ctx = f'<input type="hidden" name="journey" value="{esc(context)}">' if context else ""
    if compact:
        fields = f'''
      <div class="field"><label for="ef-name">Your name</label><input id="ef-name" name="name" autocomplete="name" required></div>
      <div class="field"><label for="ef-contact">Email or phone</label><input id="ef-contact" name="contact" autocomplete="email" required></div>
      <div class="field-row">
        <div class="field"><label for="ef-when">When</label><input id="ef-when" name="when" placeholder="Month or dates"></div>
        <div class="field"><label for="ef-who">Travellers</label><select id="ef-who" name="travellers"><option>2 adults</option><option>1 adult</option><option>Family with children</option><option>3 – 6 people</option><option>Group of 7+</option></select></div>
      </div>
      <div class="field"><label for="ef-msg">Anything we should know?</label><textarea id="ef-msg" name="message" rows="3" placeholder="Celebrations, hotel style, must-sees…"></textarea></div>'''
    else:
        fields = f'''
      <div class="field-row">
        <div class="field"><label for="cf-name">Your name</label><input id="cf-name" name="name" autocomplete="name" required></div>
        <div class="field"><label for="cf-contact">Email or phone</label><input id="cf-contact" name="contact" autocomplete="email" required></div>
      </div>
      <div class="field-row">
        <div class="field"><label for="cf-dest">Destination</label><select id="cf-dest" name="destination" data-prefill="dest"><option value="">Not sure yet</option>{dest_opts}<option value="Somewhere else">Somewhere else</option></select></div>
        <div class="field"><label for="cf-style">Style of journey</label><select id="cf-style" name="style" data-prefill="style"><option value="">Any</option>{style_opts}<option value="Corporate">Corporate & MICE</option><option value="Wedding">Destination wedding</option></select></div>
      </div>
      <div class="field-row field-row--3">
        <div class="field"><label for="cf-when">When</label><input id="cf-when" name="when" placeholder="Month or dates"></div>
        <div class="field"><label for="cf-length">Length</label><select id="cf-length" name="length"><option>Not sure</option><option>Long weekend</option><option selected>About a week</option><option>10 – 14 days</option><option>Two weeks +</option></select></div>
        <div class="field"><label for="cf-who">Travellers</label><select id="cf-who" name="travellers"><option>2 adults</option><option>1 adult</option><option>Family with children</option><option>3 – 6 people</option><option>Group of 7+</option></select></div>
      </div>
      <div class="field"><label for="cf-msg">Tell us more</label><textarea id="cf-msg" name="message" rows="4" placeholder="What would make this trip perfect? Celebrations, hotel style, pace, must-sees…" data-prefill="journey"></textarea></div>'''
    return f'''<form class="form{' form--compact' if compact else ''}" data-form novalidate>
      {ctx}{fields}
      <button class="btn btn--gold btn--block" type="submit">Send my enquiry {icon('arrow')}</button>
      <p class="form__note">No obligation. We reply with ideas, not a sales pitch.</p>
      <div class="form__done" role="status" aria-live="polite" hidden>
        <img src="/assets/brand/emblem-256.webp" alt="" width="64" height="64">
        <p class="h3">Thank you.</p><p data-done-msg>We'll be in touch soon with first ideas for your journey.</p>
      </div>
    </form>'''


def cta_band(title_html="Where to <em>next?</em>", text="Tell us how you like to travel. We'll design the rest.", img_key="infinity_woman"):
    return f'''<section class="cta-band" data-theme="dark">
  <div class="cta-band__media" data-parallax>{img(img_key, '', '100vw', (768, 1080, 1440, 1920, 2560))}</div>
  <div class="wrap cta-band__inner" data-reveal>
    {eyebrow('Begin here')}
    <h2 class="h1">{title_html}</h2>
    <p class="lede">{text}</p>
    <div class="btn-row"><a class="btn btn--gold" href="/contact/">Plan a journey {icon('arrow')}</a>
    <a class="btn btn--ghost-light" href="#" data-config="whatsapp" data-config-hide>{icon('chat')} WhatsApp us</a></div>
  </div>
</section>'''


def page_hero(title_html, eb, lede, img_key, crumbs=None, tall=False, extra=""):
    crumb_html = ""
    if crumbs:
        parts = ['<a href="/">Home</a>'] + [f'<a href="{u}">{esc(t)}</a>' if u else f'<span aria-current="page">{esc(t)}</span>' for t, u in crumbs]
        crumb_html = f'<nav class="crumbs" aria-label="Breadcrumb">{"<i>/</i>".join(parts)}</nav>'
    return f'''<section class="phero{' phero--tall' if tall else ''}" data-theme="dark">
  <div class="phero__media" data-parallax>{img(img_key, '', '100vw', (768, 1080, 1440, 1920, 2560), eager=True)}</div>
  <div class="wrap phero__inner">
    {crumb_html}
    {eyebrow(eb)}
    <h1 class="h1 phero__title">{title_html}</h1>
    {f'<p class="phero__lede">{lede}</p>' if lede else ''}
    {extra}
  </div>
</section>'''


# ---------------------------------------------------------------- layout
SPRITE = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
<symbol id="i-spark" viewBox="0 0 24 24"><path fill="currentColor" stroke="none" d="M12 0C12.9 7.1 16.9 11.1 24 12C16.9 12.9 12.9 16.9 12 24C11.1 16.9 7.1 12.9 0 12C7.1 11.1 11.1 7.1 12 0Z"/></symbol>
<symbol id="i-arrow" viewBox="0 0 24 24"><path d="M4 12h15M13 6l6 6-6 6"/></symbol>
<symbol id="i-heart" viewBox="0 0 24 24"><path d="M12 20s-7.2-4.5-9.1-8.7C1.5 8.2 3.5 5 6.9 5c2 0 3.4 1.1 5.1 3 1.7-1.9 3.1-3 5.1-3 3.4 0 5.4 3.2 4 6.3C19.2 15.5 12 20 12 20z"/></symbol>
<symbol id="i-search" viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></symbol>
<symbol id="i-plane" viewBox="0 0 24 24"><path d="M21 15.5l-8-4.5V5a1.5 1.5 0 0 0-3 0v6l-8 4.5V17l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-4.5l8 2.5z"/></symbol>
<symbol id="i-bed" viewBox="0 0 24 24"><path d="M3 19V6M3 14h18v5M21 14v-1a3 3 0 0 0-3-3h-7v4"/><circle cx="7" cy="11" r="1.8"/></symbol>
<symbol id="i-passport" viewBox="0 0 24 24"><rect x="5" y="3" width="14" height="18" rx="2"/><circle cx="12" cy="10" r="3"/><path d="M9 16.5h6"/></symbol>
<symbol id="i-shield" viewBox="0 0 24 24"><path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/></symbol>
<symbol id="i-car" viewBox="0 0 24 24"><path d="M4 16.5l1.7-5.3A2 2 0 0 1 7.6 9.8h8.8a2 2 0 0 1 1.9 1.4l1.7 5.3V19h-2.5v-1.5H6.5V19H4z"/><circle cx="7.8" cy="14.6" r=".9"/><circle cx="16.2" cy="14.6" r=".9"/></symbol>
<symbol id="i-calendar" viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/></symbol>
<symbol id="i-moon" viewBox="0 0 24 24"><path d="M19.5 14.5A7.5 7.5 0 1 1 9.5 4.5a6 6 0 0 0 10 10z"/></symbol>
<symbol id="i-pin" viewBox="0 0 24 24"><path d="M12 21s-6-5.6-6-11a6 6 0 0 1 12 0c0 5.4-6 11-6 11z"/><circle cx="12" cy="10" r="2.2"/></symbol>
<symbol id="i-users" viewBox="0 0 24 24"><circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6M16 4.8a3 3 0 0 1 0 6M18 14.2c1.8.7 3 2.6 3 5.8"/></symbol>
<symbol id="i-clock" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></symbol>
<symbol id="i-chat" viewBox="0 0 24 24"><path d="M4 20l1.4-4.2A8 8 0 1 1 8.6 19z"/><path d="M9 10.5c.3 1.8 1.7 3.2 3.5 3.5l1-1 1.8.8-.3 1.4c-3.3.2-6-2.5-5.8-5.8l1.4-.3.8 1.8z"/></symbol>
<symbol id="i-mail" viewBox="0 0 24 24"><rect x="3" y="5.5" width="18" height="13" rx="1.5"/><path d="M3.5 6.5l8.5 6 8.5-6"/></symbol>
<symbol id="i-phone" viewBox="0 0 24 24"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a1 1 0 0 1-1 1A16 16 0 0 1 4 5a1 1 0 0 1 1-1z"/></symbol>
<symbol id="i-insta" viewBox="0 0 24 24"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".6"/></symbol>
<symbol id="i-fb" viewBox="0 0 24 24"><path d="M14 8h2.5V5H14c-2.5 0-4 1.6-4 4v1.5H8v3h2V20h3v-6.5h2.6l.5-3H13V9.2c0-.7.4-1.2 1-1.2z"/></symbol>
<symbol id="i-close" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></symbol>
<symbol id="i-chev" viewBox="0 0 24 24"><path d="M9 6l6 6-6 6"/></symbol>
<symbol id="i-chev-l" viewBox="0 0 24 24"><path d="M15 6l-6 6 6 6"/></symbol>
<symbol id="i-plus" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></symbol>
<symbol id="i-compass" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/></symbol>
<symbol id="i-check" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></symbol>
<symbol id="i-sliders" viewBox="0 0 24 24"><path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/></symbol>
<symbol id="i-pause" viewBox="0 0 24 24"><path d="M9 6v12M15 6v12"/></symbol>
<symbol id="i-expand" viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></symbol>
</svg>'''


def mega_menu():
    cols = []
    for key, name in REGIONS:
        links = "".join(f'<li><a href="/destinations/{d["slug"]}/">{esc(d["name"])}</a></li>' for d in DESTINATIONS if d["region"] == key)
        cols.append(f'<div class="mega__col"><p class="mega__h">{esc(name)}</p><ul>{links}</ul></div>')
    return f'''<div class="mega" id="mega-dest" data-mega>
  <div class="wrap mega__inner">
    <div class="mega__cols">{''.join(cols)}</div>
    <a class="mega__feature" href="/#season">
      {img('kyoto_pagoda', '', '320px', (480, 768))}
      <span class="mega__feature-t"><small>Not sure where?</small>Find your season {icon('arrow')}</span>
    </a>
  </div>
</div>'''


def header(active, over):
    def a(href, label, key):
        cur = ' aria-current="page"' if active == key else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    return f'''<header class="hdr{' hdr--over' if over else ''}" data-hdr>
  <div class="wrap hdr__inner">
    <a class="brand" href="/" aria-label="Travel N More — home">
      <img class="brand__emblem" src="/assets/brand/emblem-256.webp" alt="" width="44" height="44">
      <span class="wordmark" aria-hidden="true"></span>
    </a>
    <nav class="nav" aria-label="Primary">
      {a('/journeys/', 'Journeys', 'journeys')}
      <div class="nav__item nav__item--mega" data-mega-wrap>
        <a href="/destinations/" aria-haspopup="true" aria-expanded="false" aria-controls="mega-dest"{' aria-current="page"' if active == 'destinations' else ''} data-mega-trigger>Destinations <svg class="i i--s" aria-hidden="true"><use href="#i-chev"/></svg></a>
        {mega_menu()}
      </div>
      {a('/experiences/', 'Experiences', 'experiences')}
      {a('/services/', 'The More', 'services')}
      {a('/journal/', 'Journal', 'journal')}
      {a('/about/', 'About', 'about')}
    </nav>
    <div class="hdr__actions">
      <a class="hdr__wish" href="/wishlist/" aria-label="Your wishlist">{icon('heart')}<span class="hdr__count" data-wish-count hidden>0</span></a>
      <a class="btn btn--sm btn--gold hdr__cta" href="/contact/">Plan a journey</a>
      <button class="hdr__burger" type="button" aria-expanded="false" aria-controls="mnav" aria-label="Open menu" data-burger><span></span><span></span></button>
    </div>
  </div>
</header>
<div class="mnav" id="mnav" data-mnav inert>
  <div class="mnav__inner">
    <nav class="mnav__links" aria-label="Mobile">
      <a href="/journeys/">Journeys</a>
      <details class="mnav__group"><summary>Destinations {icon('plus')}</summary>
        <div class="mnav__sub">{''.join(f'<a href="/destinations/{d["slug"]}/">{esc(d["name"])}</a>' for d in DESTINATIONS)}<a href="/destinations/">All destinations →</a></div>
      </details>
      <a href="/experiences/">Experiences</a>
      <a href="/services/">The More</a>
      <a href="/journal/">Journal</a>
      <a href="/about/">About</a>
      <a href="/faq/">FAQ</a>
      <a href="/wishlist/">Wishlist <span class="mnav__count" data-wish-count hidden>0</span></a>
    </nav>
    <a class="btn btn--gold btn--block" href="/contact/">Plan a journey {icon('arrow')}</a>
    <div class="mnav__contact">
      <a href="#" data-config="whatsapp" data-config-hide>{icon('chat')}WhatsApp</a>
      <a href="#" data-config="phone" data-config-hide>{icon('phone')}Call</a>
      <a href="#" data-config="email" data-config-hide>{icon('mail')}Email</a>
    </div>
  </div>
</div>'''


def footer():
    dests = "".join(f'<li><a href="/destinations/{d["slug"]}/">{esc(d["name"])}</a></li>' for d in DESTINATIONS[:8])
    exps = "".join(f'<li><a href="/journeys/?style={k}">{esc(v["name"])}</a></li>' for k, v in list(STYLES.items())[:6])
    return f'''<footer class="ftr" data-theme="dark">
  <div class="wrap">
    <div class="ftr__news">
      <div><p class="h3">Letters from the road</p><p class="ftr__muted">Seasonal ideas, new journeys and the occasional secret — a few times a year.</p></div>
      <form class="news" data-newsletter novalidate>
        <label class="sr-only" for="nl-email">Email address</label>
        <input id="nl-email" type="email" name="email" placeholder="Your email address" autocomplete="email" required>
        <button class="btn btn--gold" type="submit">Subscribe</button>
        <p class="news__msg" role="status" aria-live="polite"></p>
      </form>
    </div>
    <div class="ftr__grid">
      <div class="ftr__brand">
        <a class="ftr__logo" href="/" aria-label="Travel N More — home"><img src="/assets/brand/emblem-256.webp" alt="" width="64" height="64" loading="lazy"><span class="wordmark wordmark--gold" aria-hidden="true"></span></a>
        <p class="ftr__muted">A bespoke travel studio. Journeys designed to measure — and all the more that makes them effortless.</p>
        <div class="ftr__social">
          <a href="#" data-config="instagram" data-config-hide aria-label="Instagram">{icon('insta')}</a>
          <a href="#" data-config="facebook" data-config-hide aria-label="Facebook">{icon('fb')}</a>
          <a href="#" data-config="whatsapp" data-config-hide aria-label="WhatsApp">{icon('chat')}</a>
        </div>
      </div>
      <div><p class="ftr__h">Destinations</p><ul>{dests}<li><a href="/destinations/">All destinations</a></li></ul></div>
      <div><p class="ftr__h">Journeys</p><ul>{exps}<li><a href="/journeys/">All journeys</a></li></ul></div>
      <div><p class="ftr__h">Studio</p><ul><li><a href="/about/">About us</a></li><li><a href="/services/">The More</a></li><li><a href="/experiences/">Experiences</a></li><li><a href="/journal/">Journal</a></li><li><a href="/faq/">FAQ</a></li><li><a href="/contact/">Contact</a></li></ul></div>
      <div><p class="ftr__h">Say hello</p><ul class="ftr__contact">
        <li><a href="/contact/">{icon('mail')}Enquiry form</a></li>
        <li data-config-hide><a href="#" data-config="whatsapp">{icon('chat')}<span data-config-text="whatsappDisplay">WhatsApp</span></a></li>
        <li data-config-hide><a href="#" data-config="phone">{icon('phone')}<span data-config-text="phoneDisplay">Call us</span></a></li>
        <li data-config-hide><a href="#" data-config="email">{icon('mail')}<span data-config-text="email">Email</span></a></li>
        <li data-config-hide><span data-config-text="address" data-config-only></span></li>
      </ul></div>
    </div>
    <div class="ftr__mark" aria-hidden="true"><span class="wordmark wordmark--gold"></span></div>
    <div class="ftr__bar">
      <span>© {YEAR} Travel N More. All rights reserved.</span>
      <span class="ftr__legal"><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a><a href="/sitemap.xml">Sitemap</a></span>
    </div>
  </div>
</footer>
<a class="wa-fab" href="#" data-config="whatsapp" data-config-hide aria-label="Chat with us on WhatsApp">{icon('chat')}<span>Chat with us</span></a>
<a class="plan-fab" href="/contact/" data-plan-fab>Plan a journey</a>
<div class="toast" role="status" aria-live="polite" data-toast></div>
<div class="lightbox" data-lightbox hidden><button class="lightbox__x" type="button" aria-label="Close" data-lb-close>{icon('close')}</button><button class="lightbox__nav lightbox__nav--p" type="button" aria-label="Previous" data-lb-prev>{icon('chev-l')}</button><img alt="" data-lb-img><button class="lightbox__nav lightbox__nav--n" type="button" aria-label="Next" data-lb-next>{icon('chev')}</button><p class="lightbox__cap" data-lb-cap></p></div>'''


def write_page(path, title, desc, body, *, active="", over=True, og_img=None, jsonld=None, noindex=False, head_extra=""):
    full_title = title if title.startswith("Travel N More") else f"{title} — Travel N More"
    canon = SITE["url"].rstrip("/") + path
    og = U(og_img, 1200, 630).replace("&amp;", "&") if og_img else SITE["url"].rstrip("/") + "/assets/brand/og.jpg"
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    doc = f'''<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}
<link rel="canonical" href="{esc(canon)}">
<meta name="theme-color" content="#14120f">
<meta property="og:type" content="website"><meta property="og:site_name" content="Travel N More">
<meta property="og:title" content="{esc(full_title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canon)}"><meta property="og:image" content="{esc(og)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/brand/favicon-32.png">
<link rel="apple-touch-icon" href="/assets/brand/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://images.unsplash.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400;1,500&family=Jost:wght@300;400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/styles.css?v={VERSION}">
<script>document.documentElement.classList.replace('no-js','js');if(matchMedia('(prefers-reduced-motion: reduce)').matches)document.documentElement.classList.add('reduce');</script>
{ld}
{head_extra}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="progress" aria-hidden="true" data-progress></div>
{SPRITE}
{header(active, over)}
<main id="main">
{body}
</main>
{footer()}
<script src="/assets/js/config.js?v={VERSION}"></script>
<script src="/assets/js/main.js?v={VERSION}" defer></script>
</body>
</html>'''
    target = os.path.join(OUT, path.strip("/"), "index.html") if path != "/404" else os.path.join(OUT, "404.html")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        f.write(doc)
    if not noindex:
        written.append(path)


# ---------------------------------------------------------------- pages
HERO_SLIDES = [
    ("jetty", "Island time, the Indian Ocean", "Maldives"),
    ("fuji", "Mount Fuji in blossom season", "Japan"),
    ("matterhorn", "Above Zermatt, the Swiss Alps", "Switzerland"),
    ("giraffe", "Golden hour on safari", "Kenya"),
]


def build_home():
    slides = "".join(
        f'<div class="hero__slide{" is-on" if i == 0 else ""}" data-slide data-caption="{esc(c)}" data-place="{esc(p)}">'
        + (img(k, c, "100vw", (768, 1080, 1440, 1920, 2560), eager=True) if i == 0 else img_defer(k, c, "100vw")) + '</div>'
        for i, (k, c, p) in enumerate(HERO_SLIDES))
    first_key = HERO_SLIDES[0][0]
    preload = ('<link rel="preload" as="image" href="' + U(first_key, 1440) + '" imagesrcset="'
               + ", ".join(f"{U(first_key, w)} {w}w" for w in (768, 1080, 1440, 1920, 2560)) + '" imagesizes="100vw" fetchpriority="high">')
    dots = "".join(f'<button type="button" class="hero__dot{" is-on" if i == 0 else ""}" data-dot="{i}" aria-label="Show slide {i + 1}: {esc(p)}"><i></i></button>' for i, (_, _, p) in enumerate(HERO_SLIDES))
    dest_opts = "".join(f'<option value="{d["slug"]}">{esc(d["name"])}</option>' for d in DESTINATIONS)
    style_opts = "".join(f'<option value="{k}">{esc(v["name"])}</option>' for k, v in STYLES.items())
    MN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    month_opts = "".join(f'<option value="{i}">{MN[i - 1]}</option>' for i in range(1, 13))

    hero = f'''<section class="hero hero--center" data-hero data-theme="dark">
  <div class="hero__slides">{slides}</div>
  <div class="hero__shade"></div>
  <div class="wrap hero__inner">
    <div class="hero__copy">
      <p class="hero__pre"><i></i>The art of travel<i></i></p>
      <h1 class="hero__title"><span class="hero__line"><span>Journeys,</span></span> <span class="hero__line"><span><em>beautifully</em> arranged.</span></span></h1>
      <p class="hero__lede">A bespoke travel studio. Tailor-made journeys across India, Asia, Europe and beyond — with every flight, stay and visa handled by one team.</p>
    </div>
    <form class="finder" action="/journeys/" method="get" data-finder>
      <div class="finder__f"><label for="fd-dest">{icon('pin')}Where</label><select id="fd-dest" name="dest"><option value="">Anywhere</option>{dest_opts}</select></div>
      <div class="finder__f"><label for="fd-style">{icon('compass')}Experience</label><select id="fd-style" name="style"><option value="">Any style</option>{style_opts}</select></div>
      <div class="finder__f"><label for="fd-month">{icon('calendar')}When</label><select id="fd-month" name="month"><option value="">Any month</option>{month_opts}</select></div>
      <button class="btn btn--gold finder__go" type="submit">{icon('search')}<span>Find journeys</span></button>
    </form>
  </div>
  <div class="hero__badge" aria-hidden="true">
    <svg viewBox="0 0 200 200"><defs><path id="bp" d="M100,100 m-80,0 a80,80 0 1,1 160,0 a80,80 0 1,1 -160,0"/></defs><text><textPath href="#bp" textLength="498" lengthAdjust="spacing">TRAVEL N MORE · BESPOKE JOURNEYS · </textPath></text></svg>
    <img src="/assets/brand/emblem-256.webp" alt="" width="46" height="46">
  </div>
  <div class="hero__meta wrap">
    <p class="hero__caption" data-caption><span data-place>{HERO_SLIDES[0][2]}</span><em data-cap>{HERO_SLIDES[0][1]}</em></p>
    <div class="hero__dots">{dots}</div>
    <p class="hero__count"><span data-count>01</span> / {len(HERO_SLIDES):02d}</p>
  </div>
</section>'''

    manifesto = f'''<section class="section manifesto" data-theme="dark">
  <div class="wrap">
    {eyebrow('Our philosophy', '01')}
    <p class="manifesto__text" data-words>Some trips are booked. <em>Ours are designed.</em> From a villa above the Indian Ocean <span class="pill">{img('mv_villas', '', '240px', (320, 480))}</span> to a quiet lane in old Kyoto <span class="pill pill--o">{img('kyoto_pagoda', '', '240px', (320, 480))}</span> to a houseboat adrift in Kerala <span class="pill">{img('kerala_boat', '', '240px', (320, 480))}</span> we shape every route, room and moment around you, then take care of each flight, visa and transfer in between — so all you have to do is <em>arrive.</em></p>
    <div class="manifesto__foot" data-reveal>
      <ul class="tags"><li>Holidays</li><li>Flights</li><li>Stays</li><li>Visas</li><li>Experiences</li></ul>
      <a class="link-arrow link-arrow--light" href="/about/">Our story {icon('arrow')}</a>
    </div>
  </div>
</section>'''

    deck_slugs = ["maldives", "rajasthan", "japan", "greece", "east-africa", "bali", "switzerland", "kerala"]
    cards = []
    for i, sl in enumerate(deck_slugs):
        d = DEST[sl]
        on = i == 0
        cards.append(f'''<article class="dk{' is-on' if on else ''}" data-dk>
  {img(d['img'], d['name'], '(max-width: 800px) 92vw, 64vw', (768, 1080, 1440, 1920, 2560), cls='dk__img')}
  <button type="button" class="dk__hit" aria-label="Show {esc(d['name'])}" aria-expanded="{'true' if on else 'false'}"></button>
  <span class="dk__n">{i + 1:02d}</span>
  <span class="dk__rot" aria-hidden="true">{esc(d['name'])}</span>
  <div class="dk__body"{'' if on else ' inert'}>
    <p class="dk__country">{esc(d['country'])}</p>
    <h3 class="dk__name">{esc(d['name'])}</h3>
    <p class="dk__line">{esc(d['tagline'])}</p>
    <p class="dk__season">{icon('calendar')}Best {esc(months_label(d['ideal']))}</p>
    <div class="dk__cta"><a class="btn btn--gold btn--sm" href="/destinations/{d['slug']}/">Explore {esc(d['name'])} {icon('arrow')}</a><a class="link-arrow link-arrow--light" href="/contact/?dest={esc(d['name'])}">Plan it</a></div>
  </div>
  <i class="dk__bar" aria-hidden="true"></i>
</article>''')
    n = len(deck_slugs)
    deck = f'''<section class="section deck-sec on-ink" data-theme="dark" data-deckwrap>
  <div class="wrap">
    {sec_head('Destinations', 'Places that <em>stay</em> with you.', f'{len(DESTINATIONS)} destinations we know by heart — and the experience to plan almost anywhere else.', ('Explore all destinations', '/destinations/'), '02')}
  </div>
  <div class="wrap">
    <div class="deck" data-deck data-ms="5200" role="group" aria-label="Featured destinations — drag or swipe to move">{''.join(cards)}</div>
    <div class="dcur" aria-hidden="true" data-dcur>Drag</div>
    <div class="deck-ctrl">
      <span class="deck-ctrl__count"><b data-dk-count>01</b> / {n:02d}</span><span class="deck-ctrl__hint">Drag, swipe or use the arrows</span>
      <div class="deck-ctrl__btns">
        <button type="button" class="round-btn" data-dk-prev aria-label="Previous destination">{icon('chev-l')}</button>
        <button type="button" class="round-btn" data-dk-toggle aria-pressed="true" aria-label="Pause the slideshow"><svg class="i" aria-hidden="true"><use href="#i-pause"/></svg></button>
        <button type="button" class="round-btn" data-dk-next aria-label="Next destination">{icon('chev')}</button>
      </div>
    </div>
  </div>
</section>'''

    band_dest = [DEST[x]["name"] for x in ("maldives", "rajasthan", "japan", "greece", "kerala", "bali", "switzerland", "east-africa")]
    band_styles = [v["name"] for v in STYLES.values()]
    sp = '<svg class="spark" aria-hidden="true"><use href="#i-spark"/></svg>'
    trk1 = '<span class="band__t">' + "".join(f"<b>{esc(n)}</b>{sp}" for n in band_dest) + '</span>'
    trk2 = '<span class="band__t">' + "".join(f"<b>{esc(n)}</b>{sp}" for n in band_styles) + '</span>'
    band = f'<div class="band" aria-hidden="true"><div class="band__row">{trk1}{trk1}</div><div class="band__row band__row--out band__row--rev">{trk2}{trk2}</div></div>'

    chapters_data = [
        ("001", "The Collection · Journeys", "Composed to <em>measure.</em>",
         f"{len(JOURNEYS)} signature itineraries to begin with — and the freedom to change every one. Pace, route, hotels, length: all yours.",
         "kerala_houseboat", "/journeys/", "Explore journeys"),
        ("002", "The Collection · Stays", "Rooms with <em>soul.</em>",
         "Heritage palaces, jungle villas, overwater hideaways. We choose hotels for character and genuine hosting, never just the star rating.",
         "deck_pool", "/experiences/#honeymoon", "See the experiences"),
        ("003", "The Collection · Experiences", "Moments no itinerary <em>can hold.</em>",
         "Private guides, a chef's table, a sunrise safari, a block-printing workshop — the details that turn a trip into a story.",
         "dining", "/experiences/", "Discover experiences"),
    ]
    chs = []
    for i, (num, eb, title, text, key, href, cta) in enumerate(chapters_data):
        chs.append(f'''<article class="chapter{' chapter--r' if i % 2 else ''}">
  <div class="chapter__frame"><div class="chapter__media" data-parallax>{img(key, '', '(max-width: 900px) 100vw, 52vw', (768, 1080, 1440, 1920))}</div></div>
  <div class="chapter__body" data-reveal>
    <span class="chapter__num" aria-hidden="true">{num}</span>
    {eyebrow(eb)}
    <h2 class="h2">{title}</h2>
    <p class="lede">{text}</p>
    <a class="link-arrow link-arrow--light" href="{href}">{cta} {icon('arrow')}</a>
  </div>
</article>''')
    chapters = f'<section class="chapters" data-theme="dark">{"".join(chs)}</section>'

    mood_items = []
    romans = ["i", "ii", "iii", "iv", "v", "vi", "vii"]
    floats = []
    for i, (k, v) in enumerate(STYLES.items()):
        mood_items.append(f'''<li><a href="/journeys/?style={k}" data-img="{i}">
  <span class="al__thumb">{img(v['img'], '', '80px', (240,))}</span>
  <span class="al__i">{romans[i]}.</span><span class="al__t">{esc(v['name'])}</span><span class="al__d">{esc(v['line'])}</span><span class="al__a">{icon('arrow')}</span></a></li>''')
        floats.append(img(v['img'], '', '340px', (480, 768)))
    mood = f'''<section class="section mood on-ember" data-theme="dark">
  <div class="wrap">
    {sec_head('Journeys by mood', 'How do you want to <em>feel?</em>', 'Start with a feeling, not a brochure. Glide over the list — each name opens a collection of journeys.', ('All journeys', '/journeys/'), '03')}
    <ul class="al" data-al>{''.join(mood_items)}</ul>
  </div>
  <div class="mfloat" aria-hidden="true" data-mfloat>{''.join(floats)}</div>
</section>'''

    tabs = '<button type="button" class="tab is-on" data-tab="all" aria-pressed="true">All</button>' + "".join(
        f'<button type="button" class="tab" data-tab="{k}" aria-pressed="false">{esc(nm)}</button>' for k, nm in REGIONS)
    jcards = "".join(journey_card(j) for j in JOURNEYS)
    sig = f'''<section class="section featured">
  <div class="wrap">
    {sec_head('Signature journeys', 'Itineraries to <em>begin</em> with.', 'Each one is a starting point — change the pace, the hotels or the route, and make it entirely yours.', None, '04')}
    <div class="tabs" role="group" aria-label="Filter journeys by region" data-tabs>{tabs}</div>
    <div class="jgrid jgrid--featured" data-tabgrid>{jcards}</div>
    <div class="center"><a class="btn btn--outline" href="/journeys/">Explore all {len(JOURNEYS)} journeys {icon('arrow')}</a></div>
  </div>
</section>'''

    svc = "".join(f'<li data-reveal data-delay="{i}"><span class="svc__i">{icon(s["icon"])}</span><p class="svc__t">{esc(s["title"])}</p><p class="svc__d">{esc(s["text"])}</p></li>' for i, s in enumerate(SERVICES))
    more = f'''<section class="section more on-ink" data-theme="dark">
  <div class="wrap">
    <div class="more__head" data-reveal>
      <p class="more__big" aria-hidden="true">Travel <span>+</span> <em>more</em></p>
      <div>{eyebrow('The more', '05')}<h2 class="h2">Travel is the beginning.<br>The <em>more</em> is ours.</h2>
      <p class="lede">Everything around the journey, arranged by one team — so nothing falls between the cracks.</p>
      <a class="link-arrow link-arrow--light" href="/services/">Everything we arrange {icon('arrow')}</a></div>
    </div>
    <ul class="svc">{svc}</ul>
  </div>
</section>'''

    MON = MONTHS
    chips = "".join(f'<button type="button" class="mchip" data-month="{i}" aria-pressed="false">{m}</button>' for i, m in enumerate(MON, start=1))
    scards = "".join(f'''<a class="sdcard" href="/destinations/{d['slug']}/" data-months="{' '.join(map(str, d['ideal']))}">
  {img(d['img'], '', '(max-width: 700px) 44vw, 15vw', (320, 480, 768))}
  <span><strong>{esc(d['name'])}</strong><small>{esc(d['country'])}</small></span>
</a>''' for d in DESTINATIONS)
    season = f'''<section class="section season on-deep" id="season" data-theme="dark" data-season>
  <div class="wrap">
    <div class="season__head" data-reveal>
      <div>{eyebrow('Find your season', '06')}<h2 class="h2">Where is <em>perfect</em> in <span data-season-month>January</span>?</h2></div>
      <p class="lede">Pick a month. We'll show the destinations at their very best — weather, festivals and crowds considered.</p>
    </div>
    <div class="mchips" role="group" aria-label="Choose a month">{chips}</div>
    <div class="season__grid" data-season-grid>{scards}</div>
    <p class="season__count"><span data-season-count></span> <a class="link-arrow link-arrow--light" href="/journeys/" data-season-link>See journeys for this month {icon('arrow')}</a></p>
  </div>
</section>'''

    clocks_data = [("Malé", "Maldives", "Indian/Maldives", "maldives", "Lagoon light"), ("Jaipur", "Rajasthan", "Asia/Kolkata", "rajasthan", "Palace courtyards"),
                   ("Tokyo", "Japan", "Asia/Tokyo", "japan", "Lantern-lit lanes"), ("Dubai", "UAE", "Asia/Dubai", "dubai", "Desert horizons"),
                   ("Athens", "Greece", "Europe/Athens", "greece", "Whitewashed evenings"), ("Nairobi", "Kenya", "Africa/Nairobi", "east-africa", "Savanna sky")]
    ck = "".join(f'''<li><a class="clock" href="/destinations/{sl}/" data-tz="{tz}" data-phase="day">
  <span class="clock__dot" aria-hidden="true"></span>
  <span class="clock__city">{city}</span><span class="clock__country">{country}</span>
  <time class="clock__t" data-clock>--:--</time>
  <span class="clock__phase" data-phase-label>—</span><span class="clock__line">{line}</span></a></li>''' for city, country, tz, sl, line in clocks_data)
    clocks = f'''<section class="section clocks on-ink" data-theme="dark">
  <div class="wrap">
    {sec_head('Right now', 'The world, <em>in real time.</em>', 'The places we plan, as they are this very minute — so you know what the light looks like before you go.', None, '07')}
    <ul class="clocks__grid">{ck}</ul>
  </div>
</section>'''

    steps = [("A conversation", "Tell us who's travelling, when, and what you love. We listen for the details that make it yours."),
             ("Your first draft", "We map an itinerary around you — places, pace, stays and experiences — with options to compare."),
             ("Refined together", "We fine-tune until it feels right, then book every flight, room, ticket and transfer."),
             ("Take flight", "Travel with one clear travel document and a planner a message away while you're away.")]
    st = "".join(f'<li class="step" data-reveal data-delay="{i}"><span class="step__n">0{i + 1}</span><h3 class="h4">{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(steps))
    process = f'''<section class="section process">
  <div class="wrap">
    {sec_head('How it works', 'From first idea to <em>take-off.</em>', 'Planning with us is a conversation, not a form. Here is how a journey takes shape.', ('Start the conversation', '/contact/'), '08')}
    <ol class="steps">{st}</ol>
  </div>
</section>'''

    journal = f'''<section class="section journal-teaser on-paper">
  <div class="wrap">
    {sec_head('The journal', 'Stories &amp; <em>travel notes.</em>', 'Seasonal guides and first-hand advice to help you dream — and plan — a little better.', ('Read the journal', '/journal/'), '09')}
    <div class="agrid">{''.join(article_card(a) for a in ARTICLES[:3])}</div>
  </div>
</section>'''

    body = hero + manifesto + deck + band + chapters + mood + sig + more + season + clocks + process + journal + cta_band()
    ld = {"@context": "https://schema.org", "@type": "TravelAgency", "name": "Travel N More", "url": SITE["url"],
          "logo": SITE["url"].rstrip("/") + "/assets/brand/icon-512.png", "description": SITE["description"],
          "image": SITE["url"].rstrip("/") + "/assets/brand/og.jpg"}
    write_page("/", "Travel N More — Bespoke journeys, beautifully arranged", SITE["description"], body, active="home", jsonld=ld, head_extra=preload)


def build_journeys():
    region_chips = "".join(f'<button type="button" class="fchip" data-f="region" data-v="{k}" aria-pressed="false">{esc(n)}</button>' for k, n in REGIONS)
    style_chips = "".join(f'<button type="button" class="fchip" data-f="style" data-v="{k}" aria-pressed="false">{esc(v["short"])}</button>' for k, v in STYLES.items())
    dest_opts = "".join(f'<option value="{d["slug"]}">{esc(d["name"])}</option>' for d in DESTINATIONS)
    month_opts = "".join(f'<option value="{i}">{m}</option>' for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"], start=1))
    cards = "".join(journey_card(j) for j in JOURNEYS)
    body = page_hero("Find your <em>journey.</em>", "Journeys", f"{len(JOURNEYS)} signature itineraries to begin with — every one fully tailored to you.", "resort_sea", [("Journeys", None)]) + f'''
<section class="section explorer" data-explorer>
  <div class="wrap">
    <div class="filters" data-filters>
      <div class="filters__top">
        <label class="search">{icon('search')}<span class="sr-only">Search journeys</span><input type="search" placeholder="Search Japan, safari, honeymoon…" data-q></label>
        <div class="filters__selects">
          <label class="sel"><span>Destination</span><select data-sel="dest"><option value="">All</option>{dest_opts}</select></label>
          <label class="sel"><span>Month</span><select data-sel="month"><option value="">Any</option>{month_opts}</select></label>
          <label class="sel"><span>Length</span><select data-sel="len"><option value="">Any</option><option value="short">Up to 6 nights</option><option value="mid">7 – 9 nights</option><option value="long">10+ nights</option></select></label>
          <label class="sel"><span>Sort</span><select data-sort><option value="featured">Featured</option><option value="short">Shortest first</option><option value="long">Longest first</option><option value="az">A – Z</option></select></label>
        </div>
      </div>
      <div class="filters__chips"><span class="filters__label">Region</span>{region_chips}</div>
      <div class="filters__chips"><span class="filters__label">Style</span>{style_chips}</div>
    </div>
    <div class="results-meta"><p><strong data-count>{len(JOURNEYS)}</strong> journeys</p><button type="button" class="link-arrow" data-clear hidden>Clear filters {icon('close')}</button></div>
    <div class="jgrid" data-results>{cards}</div>
    <div class="empty" data-empty hidden>
      <img src="/assets/brand/emblem-256.webp" alt="" width="72" height="72">
      <p class="h3">Nothing matches — yet.</p>
      <p>Every journey we plan is tailor-made, so tell us what you have in mind and we'll design it.</p>
      <div class="btn-row center"><button type="button" class="btn btn--outline" data-clear>Clear filters</button><a class="btn btn--gold" href="/contact/">Design my journey {icon('arrow')}</a></div>
    </div>
  </div>
</section>''' + cta_band("Can't see it? <em>We'll design it.</em>", "These are starting points. Share your idea and we'll shape a journey entirely around you.", "palm_pool_sunset")
    write_page("/journeys/", "Journeys", "Explore tailor-made journeys across India, Asia, Europe and Africa — filter by destination, month, style and length.", body, active="journeys", og_img="resort_sea")


def build_journey(j):
    d0 = DEST[j["dest"][0]]
    region = journey_region(j)
    ms = months_label(journey_months(j))
    facts = f'''<dl class="facts">
      <div><dt>{icon('moon')}Duration</dt><dd>{j['nights']} nights</dd></div>
      <div><dt>{icon('calendar')}Best time</dt><dd>{esc(ms)}</dd></div>
      <div><dt>{icon('pin')}Region</dt><dd>{esc(REGION_NAME[region])}</dd></div>
      <div><dt>{icon('compass')}Style</dt><dd>{esc(', '.join(STYLES[s]['short'] for s in j['styles']))}</dd></div>
    </dl>'''
    hl = "".join(f"<li>{spark()}{esc(h)}</li>" for h in j["highlights"])
    gal = "".join(f'<button type="button" class="gal__item gal__item--{i}" data-lb-src="{U(k, 2000)}" data-lb-cap="{esc(j["title"])}" aria-label="Open photo {i + 1}">{img(k, "", "(max-width: 900px) 92vw, 40vw", (480, 768, 1080, 1440))}<span class="gal__zoom">{icon("expand")}</span></button>' for i, k in enumerate(j["gallery"][:3]))
    days = "".join(f'<li class="day" data-reveal><span class="day__n">{esc(dl)}</span><div><h3 class="h4">{esc(t)}</h3><p>{esc(tx)}</p></div></li>' for dl, t, tx in j["days"])
    incl = ["Hand-picked hotels, villas or camps", "Private airport and rail transfers", "Daily breakfast, plus selected meals",
            "Specialist guides for key sights", "Internal flights, trains or ferries as needed", "A planner on call throughout your trip"]
    incl_html = "".join(f"<li>{icon('check')}{x}</li>" for x in incl)
    rel = [x for x in JOURNEYS if x["slug"] != j["slug"] and (journey_region(x) == region or set(x["styles"]) & set(j["styles"]))][:3]
    rel_html = "".join(journey_card(x) for x in rel)
    extra = f'''<div class="phero__actions"><a class="btn btn--gold" href="#enquire">Enquire about this journey {icon('arrow')}</a>
      <button class="btn btn--ghost-light heart-btn" type="button" data-heart="{j['slug']}" aria-pressed="false">{icon('heart')}<span data-heart-label>Save</span></button></div>'''
    body = page_hero(esc(j["title"]), f"{d0['name']} · {j['nights']} nights", esc(j["summary"]), j["img"],
                     [("Journeys", "/journeys/"), (j["title"], None)], tall=True, extra=extra) + f'''
<nav class="subnav" aria-label="On this page" data-subnav><div class="wrap subnav__inner">
  <a href="#overview">Overview</a><a href="#itinerary">Itinerary</a><a href="#included">Included</a><a href="#enquire">Enquire</a>
  <a class="btn btn--sm btn--gold subnav__cta" href="#enquire">Enquire</a>
</div></nav>
<section class="section jd">
  <div class="wrap jd__grid">
    <div class="jd__main">
      <div id="overview" class="jd__block" data-reveal>
        {eyebrow('Overview')}
        <p class="jd__route">{icon('pin')}{esc(j['route'])}</p>
        {facts}
        <p class="lede">{esc(j['summary'])} {esc(d0['intro'].split('. ')[0])}.</p>
        <h2 class="h3">Highlights</h2>
        <ul class="hl">{hl}</ul>
      </div>
      <div class="gal" data-gallery>{gal}</div>
      <div id="itinerary" class="jd__block">
        {eyebrow('Day by day')}
        <h2 class="h2">The <em>itinerary</em></h2>
        <p class="body muted">A suggested shape — we adjust every day around your interests, pace and dates.</p>
        <ol class="days">{days}</ol>
      </div>
      <div id="included" class="jd__block" data-reveal>
        {eyebrow('Included')}
        <h2 class="h2">What's <em>typically</em> included</h2>
        <ul class="incl">{incl_html}</ul>
        <div class="price-note">{icon('spark')}<div><p class="h4">Price on request</p><p>Every journey is built around your dates, hotels and room choices, so we share a clear, itemised quote once we know what you'd love. No obligation.</p></div></div>
      </div>
    </div>
    <aside class="jd__aside" id="enquire">
      <div class="enq">
        <p class="enq__eyebrow">Enquire</p>
        <p class="h3">{esc(j['title'])}</p>
        <p class="enq__meta">{j['nights']} nights · Best {esc(ms)}</p>
        {enquiry_form(j['title'], compact=True)}
        <div class="enq__alt"><a href="#" data-config="whatsapp" data-config-hide data-wa-text="Hello! I'd like to know more about {esc(j['title'])}.">{icon('chat')}Ask on WhatsApp</a></div>
      </div>
    </aside>
  </div>
</section>
<section class="section related on-paper"><div class="wrap">{sec_head('You may also love', 'More <em>journeys</em>', '', ('All journeys', '/journeys/'))}<div class="jgrid">{rel_html}</div></div></section>''' + cta_band()
    ld = {"@context": "https://schema.org", "@type": "TouristTrip", "name": j["title"], "description": j["summary"],
          "touristType": [STYLES[s]["name"] for s in j["styles"]],
          "itinerary": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"{dl}: {t}"} for i, (dl, t, _) in enumerate(j["days"])]},
          "provider": {"@type": "TravelAgency", "name": "Travel N More", "url": SITE["url"]}}
    write_page(f"/journeys/{j['slug']}/", j["title"], f"{j['title']}: a {j['nights']}-night tailor-made journey — {j['route']}. {j['summary']}", body,
               active="journeys", og_img=j["img"], jsonld=ld)


def build_destinations():
    chips = "".join(f'<a class="fchip" href="#{k}">{esc(n)}</a>' for k, n in REGIONS)
    sections = []
    for k, n in REGIONS:
        ds = [d for d in DESTINATIONS if d["region"] == k]
        sections.append(f'''<div class="region" id="{k}"><div class="region__head" data-reveal><h2 class="h2">{esc(n)}</h2><span class="region__n">{len(ds):02d} destinations</span></div>
<div class="dgrid">{''.join(dest_card(d) for d in ds)}</div></div>''')
    body = page_hero("The world, <em>curated.</em>", "Destinations", "The places we know by heart — and the expertise to plan almost anywhere else.", "mv_jetty", [("Destinations", None)]) + f'''
<section class="section"><div class="wrap">
  <div class="region-nav" data-reveal><span class="filters__label">Jump to</span>{chips}<a class="link-arrow" href="/#season">Find your season {icon('arrow')}</a></div>
  {''.join(sections)}
</div></section>''' + cta_band("Somewhere <em>else</em> in mind?", "We plan journeys far beyond this list. Tell us where you're dreaming of.", "aurora")
    write_page("/destinations/", "Destinations", "Explore destinations across India, Asia, the Middle East, Africa and Europe — with the best time to visit each.", body, active="destinations", og_img="mv_jetty")


def build_destination(d):
    js = [j for j in JOURNEYS if d["slug"] in j["dest"]]
    hl = "".join(f"<li>{spark()}{esc(h)}</li>" for h in d["highlights"])
    gal_keys = d["gallery"][:3]
    gal = "".join(f'<button type="button" class="gal__item gal__item--{i}" data-lb-src="{U(k, 2000)}" data-lb-cap="{esc(d["name"])}" aria-label="Open photo {i + 1}">{img(k, "", "(max-width: 900px) 92vw, 40vw", (480, 768, 1080, 1440))}<span class="gal__zoom">{icon("expand")}</span></button>' for i, k in enumerate(gal_keys))
    if js:
        jhtml = f'<div class="jgrid">{"".join(journey_card(j) for j in js)}</div>'
    else:
        jhtml = f'<div class="empty empty--inline"><p class="h3">A journey designed around you</p><p>We plan {esc(d["name"])} entirely to measure. Tell us your dates and style, and we will send a first itinerary.</p><a class="btn btn--gold" href="/contact/?dest={esc(d["name"])}">Design my {esc(d["name"])} journey {icon("arrow")}</a></div>'
    pairs = [DEST[p] for p in d.get("pairs", []) if p in DEST]
    pairs_html = "".join(dest_card(p) for p in pairs)
    body = page_hero(esc(d["name"]), d["country"], esc(d["tagline"]), d["img"], [("Destinations", "/destinations/"), (d["name"], None)], tall=True,
                     extra=f'<div class="phero__actions"><a class="btn btn--gold" href="/contact/?dest={esc(d["name"])}">Plan a {esc(d["name"])} journey {icon("arrow")}</a></div>') + f'''
<section class="section dd">
  <div class="wrap dd__grid">
    <div data-reveal>
      {eyebrow('Why go')}
      <h2 class="h2">{esc(d['tagline'])}</h2>
      <p class="lede">{esc(d['intro'])}</p>
      <ul class="hl">{hl}</ul>
    </div>
    <aside class="dd__facts" data-reveal data-delay="1">
      <p class="eyebrow">{spark()}<span>When to go</span></p>
      {month_chart(d)}
      <dl class="facts facts--stack">
        <div><dt>{icon('calendar')}Best time</dt><dd>{esc(months_label(d['ideal']))}</dd></div>
        <div><dt>{icon('moon')}Ideal length</dt><dd>{esc(d['length'])}</dd></div>
        <div><dt>{icon('pin')}Region</dt><dd>{esc(REGION_NAME[d['region']])}</dd></div>
      </dl>
      <a class="btn btn--outline btn--block" href="/contact/?dest={esc(d['name'])}">Ask a specialist {icon('arrow')}</a>
    </aside>
  </div>
  <div class="wrap"><div class="gal gal--{len(gal_keys)}" data-gallery>{gal}</div></div>
</section>
<section class="section on-paper"><div class="wrap">{sec_head('Journeys', f'Journeys in <em>{esc(d["name"])}</em>', 'Signature itineraries to start from — every one tailored to you.')}{jhtml}</div></section>
{f'<section class="section"><div class="wrap">{sec_head("Pairs well with", "Combine it <em>with</em>", "Popular pairings for a longer journey.")}<div class="dgrid">{pairs_html}</div></div></section>' if pairs else ''}''' + cta_band()
    ld = {"@context": "https://schema.org", "@type": "TouristDestination", "name": d["name"], "description": d["intro"],
          "touristType": "Leisure", "containedInPlace": {"@type": "Country", "name": d["country"]}}
    write_page(f"/destinations/{d['slug']}/", f"{d['name']} holidays", f"{d['name']}: {d['tagline']} Best time to visit: {months_label(d['ideal'])}. Tailor-made journeys by Travel N More.",
               body, active="destinations", og_img=d["img"], jsonld=ld)


def build_experiences():
    rows = []
    for i, e in enumerate(EXPERIENCES):
        n = sum(1 for j in JOURNEYS if e["key"] in j["styles"])
        link = f'/journeys/?style={e["key"]}' if n else f'/contact/?style={esc(e["title"])}'
        label = f'See {n} journeys' if n else 'Plan with us'
        rows.append(f'''<article class="zig{' zig--r' if i % 2 else ''}" id="{e['key']}">
  <figure class="zig__media" data-reveal="clip">{img(e['img'], e['title'], '(max-width: 900px) 92vw, 50vw', (480, 768, 1080, 1440, 1920))}</figure>
  <div class="zig__body" data-reveal>
    <span class="zig__n">{i + 1:02d}</span>
    <h2 class="h2">{esc(e['title'])}</h2>
    <p class="lede">{esc(e['text'])}</p>
    <div class="btn-row"><a class="btn btn--outline" href="{link}">{label} {icon('arrow')}</a><a class="link-arrow" href="/contact/?style={esc(e['title'])}">Enquire {icon('arrow')}</a></div>
  </div>
</article>''')
    chips = "".join(f'<a class="fchip" href="#{e["key"]}">{esc(e["title"])}</a>' for e in EXPERIENCES)
    body = page_hero("However you <em>travel.</em>", "Experiences", "Honeymoons to offsites, safaris to spa retreats — journeys shaped around the reason you're going.", "cabana", [("Experiences", None)]) + f'''
<section class="section"><div class="wrap"><div class="region-nav" data-reveal><span class="filters__label">Jump to</span>{chips}</div><div class="zigs">{''.join(rows)}</div></div></section>''' + cta_band()
    write_page("/experiences/", "Experiences", "Honeymoons, family holidays, adventure, wellness, group celebrations, corporate travel, destination weddings and cruises.", body, active="experiences", og_img="cabana")


def build_services():
    cards = "".join(f'''<li class="svc-card" data-reveal data-delay="{i % 3}"><span class="svc__i">{icon(s['icon'])}</span><h2 class="h3">{esc(s['title'])}</h2><p>{esc(s['text'])}</p></li>''' for i, s in enumerate(SERVICES))
    body = page_hero("The <em>more</em> in Travel N More.", "Services", "Everything around the journey, arranged by one team — so nothing falls between the cracks.", "plane_window", [("The More", None)]) + f'''
<section class="section"><div class="wrap">
  {sec_head('What we arrange', 'One team. <em>Every</em> detail.', 'Book a complete journey, or just the piece you need.')}
  <ul class="svc-grid">{cards}</ul>
</div></section>
<section class="section split on-ink" data-theme="dark"><div class="wrap split__grid">
  <figure class="split__media" data-reveal="clip">{img('airport', 'An aircraft at the gate at sunset', '(max-width: 900px) 92vw, 46vw', (480, 768, 1080, 1440))}</figure>
  <div data-reveal>{eyebrow('Why it matters')}<h2 class="h2">When one person holds the <em>whole</em> picture.</h2>
  <p class="lede">A delayed flight changes a transfer, which changes a dinner booking. When the same planner arranges all of it, those knock-on effects are handled before you even notice.</p>
  <ul class="incl incl--light"><li>{icon('check')}One point of contact, start to finish</li><li>{icon('check')}One clear travel document</li><li>{icon('check')}Help with changes while you're away</li></ul>
  <a class="btn btn--gold" href="/contact/">Talk to a planner {icon('arrow')}</a></div>
</div></section>
<section class="section"><div class="wrap">{sec_head('Also by request', 'Groups, events &amp; <em>occasions</em>', '')}
<div class="trio">
  <a class="trio__item" href="/experiences/#corporate" data-reveal>{img('conference', '', '(max-width: 900px) 92vw, 31vw', (480, 768, 1080))}<span><strong>Corporate & MICE</strong><em>Offsites, incentives, conferences</em></span></a>
  <a class="trio__item" href="/experiences/#weddings" data-reveal data-delay="1">{img('wedding_arch', '', '(max-width: 900px) 92vw, 31vw', (480, 768, 1080))}<span><strong>Destination weddings</strong><em>Ceremony, venues and guest travel</em></span></a>
  <a class="trio__item" href="/experiences/#cruises" data-reveal data-delay="2">{img('cruise', '', '(max-width: 900px) 92vw, 31vw', (480, 768, 1080))}<span><strong>Cruises</strong><em>Ocean and river voyages</em></span></a>
</div></div></section>''' + cta_band()
    write_page("/services/", "The More — flights, stays, visas & more", "Flights, hotels, visas, forex, travel insurance, transfers and experiences — arranged by one Travel N More team.", body, active="services", og_img="plane_window")


def build_about():
    values = [("compass", "Tailor-made, always", "No two travellers are alike, so no two journeys should be. We start with you, not a brochure."),
              ("heart", "Character over stars", "We choose stays and guides for warmth, authenticity and hosting — not just the rating."),
              ("chat", "Honest advice", "If a hotel, season or route isn't right for you, we'll say so. Good trips start with straight answers."),
              ("shield", "Care in the details", "Sensible connections, realistic pacing and a plan B — the invisible work that makes travel feel easy.")]
    vh = "".join(f'<li data-reveal data-delay="{i}">{icon(ic)}<h3 class="h4">{t}</h3><p>{d}</p></li>' for i, (ic, t, d) in enumerate(values))
    body = page_hero("Journeys, beautifully <em>arranged.</em>", "About us", "We are a bespoke travel studio. We design journeys to measure — and take care of all the more that makes them effortless.", "balloons", [("About", None)]) + f'''
<section class="section intro"><div class="wrap intro__grid">
  <div class="intro__copy" data-reveal>{eyebrow('Our story')}
    <h2 class="h2">Travel should feel like <em>yours.</em></h2>
    <p class="lede">Travel N More began with a simple belief: the best journeys aren't bought off a shelf. They're designed around the people taking them — their pace, their passions, the occasion they're celebrating.</p>
    <p class="body">So we listen first. Then we put together the whole journey — flights, stays, visas, transfers, guides and the small surprises — so all you have to do is go.</p>
    <p class="body">The name says it: we plan the travel, and the <em>more</em> — everything around it that turns a good trip into an unforgettable one.</p>
  </div>
  <div class="intro__art">
    <figure class="intro__a" data-reveal="clip">{img('backpacker', 'A traveller exploring an old-town lane', '(max-width: 900px) 70vw, 34vw', (480, 768, 1080, 1440))}</figure>
    <figure class="intro__b" data-reveal="clip" data-delay="2">{img('spa', 'A relaxing spa treatment', '(max-width: 900px) 46vw, 20vw', (480, 768, 1080))}</figure>
    <div class="intro__badge" data-reveal data-delay="3"><img src="/assets/brand/emblem-256.webp" alt="" width="56" height="56" loading="lazy"><span>Travel<br>+ more</span></div>
  </div>
</div></section>
<section class="section on-paper"><div class="wrap">{sec_head('What we believe', 'Our <em>principles</em>', '', None)}<ul class="values">{vh}</ul></div></section>
<section class="section quote-band" data-theme="dark">
  <div class="quote-band__media" data-parallax>{img('iceland_vestrahorn', '', '100vw', (768, 1080, 1440, 1920, 2560))}</div>
  <blockquote class="wrap" data-reveal><p class="h1">Some places you visit.<br>Some places <em>stay</em> with you.</p><cite>{spark()}The Travel N More studio</cite></blockquote>
</section>''' + cta_band()
    write_page("/about/", "About us", "Travel N More is a bespoke travel studio designing tailor-made journeys — and everything around them.", body, active="about", og_img="balloons")


def build_journal():
    body = page_hero("Stories &amp; <em>travel notes.</em>", "The journal", "Seasonal guides and first-hand advice to help you dream — and plan — a little better.", "kyoto_pagoda", [("Journal", None)]) + f'''
<section class="section"><div class="wrap">
  <div class="agrid agrid--lead">{article_card(ARTICLES[0], big=True)}{''.join(article_card(a) for a in ARTICLES[1:])}</div>
</div></section>''' + cta_band()
    write_page("/journal/", "Journal", "Travel guides and stories from Travel N More: when to go, where to stay and how to plan.", body, active="journal", og_img="kyoto_pagoda")
    for a in ARTICLES:
        content_html = "".join(f'<h2 class="h3">{esc(t)}</h2>' if k == "h" else f"<p>{esc(t)}</p>" for k, t in a["body"])
        more = "".join(article_card(x) for x in ARTICLES if x["slug"] != a["slug"])[:]
        body = page_hero(esc(a["title"]), a["tag"], esc(a["dek"]), a["img"], [("Journal", "/journal/"), (a["tag"], None)], tall=True) + f'''
<article class="section article"><div class="wrap article__wrap">
  <p class="article__meta">{spark()}<span>{esc(a['tag'])}</span><span>{a['read']} min read</span></p>
  <div class="prose">{content_html}</div>
  <div class="article__cta"><p class="h3">Inspired?</p><p>Tell us when you'd like to travel and we'll shape a journey around it.</p><a class="btn btn--gold" href="/contact/">Plan a journey {icon('arrow')}</a></div>
</div></article>
<section class="section on-paper"><div class="wrap">{sec_head('Keep reading', 'More <em>stories</em>', '', ('All stories', '/journal/'))}<div class="agrid">{more}</div></div></section>'''
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["dek"],
              "image": U(a["img"], 1600).replace("&amp;", "&"), "publisher": {"@type": "Organization", "name": "Travel N More"}}
        write_page(f"/journal/{a['slug']}/", a["title"], a["dek"], body, active="journal", og_img=a["img"], jsonld=ld)


def build_contact():
    body = page_hero("Let's plan <em>something</em> wonderful.", "Contact", "Share a few details and a planner will come back with ideas shaped around you. No obligation — just a conversation.", "infinity_woman", [("Contact", None)]) + f'''
<section class="section contact"><div class="wrap contact__grid">
  <div class="contact__info" data-reveal>
    {eyebrow('Talk to us')}
    <h2 class="h2">However you <em>prefer.</em></h2>
    <p class="lede">Fill in the form and we'll reply with first ideas. Prefer to chat? Reach us directly.</p>
    <ul class="contact__list">
      <li data-config-hide><a href="#" data-config="whatsapp">{icon('chat')}<span><small>WhatsApp</small><b data-config-text="whatsappDisplay">Message us</b></span></a></li>
      <li data-config-hide><a href="#" data-config="phone">{icon('phone')}<span><small>Call</small><b data-config-text="phoneDisplay">Call us</b></span></a></li>
      <li data-config-hide><a href="#" data-config="email">{icon('mail')}<span><small>Email</small><b data-config-text="email">Email us</b></span></a></li>
      <li data-config-hide><span class="contact__static">{icon('pin')}<span><small>Studio</small><b data-config-text="address" data-config-only></b></span></span></li>
    </ul>
    <div class="contact__card">{icon('clock')}<div><p class="h4">What happens next?</p><p>A planner reads every enquiry personally and replies with questions and first ideas. Once it feels right, we take care of every booking.</p></div></div>
  </div>
  <div class="contact__form" data-reveal data-delay="1">{enquiry_form()}</div>
</div></section>
<section class="section on-paper"><div class="wrap">{sec_head('Good to know', 'Questions, <em>answered</em>', '', ('All FAQs', '/faq/'))}
<div class="faq faq--short">{''.join(f'<details class="qa"><summary>{esc(q)}{icon("plus")}</summary><p>{esc(a)}</p></details>' for q, a in FAQ[0][1][:3])}</div></div></section>'''
    write_page("/contact/", "Contact & enquiries", "Plan a tailor-made journey with Travel N More. Send an enquiry, WhatsApp or call our planners.", body, active="contact", og_img="infinity_woman")


def build_faq():
    plus = icon("plus")
    groups = ""
    for g, items in FAQ:
        qas = "".join(f'<details class="qa"><summary>{esc(q)}{plus}</summary><p>{esc(a)}</p></details>' for q, a in items)
        groups += f'<div class="faq__group" data-reveal><h2 class="h3">{esc(g)}</h2><div class="faq">{qas}</div></div>'
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for _, items in FAQ for q, a in items]}
    body = page_hero("Questions, <em>answered.</em>", "FAQ", "How planning works, payments, changes and support.", "cliff_bed", [("FAQ", None)]) + f'''
<section class="section"><div class="wrap faq-wrap">{groups}
<div class="article__cta"><p class="h3">Still curious?</p><p>Ask us anything — we're happy to help, even if you're just starting to dream.</p><a class="btn btn--gold" href="/contact/">Contact us {icon('arrow')}</a></div></div></section>'''
    write_page("/faq/", "Frequently asked questions", "Answers about planning, payments, changes, visas and support with Travel N More.", body, active="faq", og_img="cliff_bed", jsonld=ld)


def build_wishlist():
    cards = "".join(journey_card(j, hidden=True) for j in JOURNEYS)
    body = page_hero("Your <em>wishlist.</em>", "Saved journeys", "Tap the heart on any journey to save it here. Share your favourites with us and we'll start planning.", "mv_villas", [("Wishlist", None)]) + f'''
<section class="section" data-wishlist><div class="wrap">
  <div class="results-meta"><p><strong data-wl-count>0</strong> saved journeys</p><a class="btn btn--sm btn--gold" href="/contact/" data-wl-enquire hidden>Enquire about these {icon('arrow')}</a></div>
  <div class="jgrid" data-wl-grid>{cards}</div>
  <div class="empty" data-wl-empty>
    <svg class="i i--xl" aria-hidden="true"><use href="#i-heart"/></svg>
    <p class="h3">Nothing saved yet.</p><p>Browse journeys and tap the heart to keep the ones you love.</p>
    <a class="btn btn--gold" href="/journeys/">Explore journeys {icon('arrow')}</a>
  </div>
</div></section>'''
    write_page("/wishlist/", "Your wishlist", "Your saved Travel N More journeys.", body, active="wishlist", og_img="mv_villas", noindex=True)


def build_legal():
    privacy = [
        ("Who we are", "Travel N More (\"we\", \"us\") is a travel planning studio. This policy explains how we handle personal information shared with us through this website."),
        ("What we collect", "When you send an enquiry or subscribe, we collect the details you choose to give us — such as your name, email address, phone number, travel dates, preferences and messages. To book travel we may later need passport details and other information required by airlines, hotels or authorities."),
        ("How we use it", "We use your information to respond to enquiries, design and book your journey, send travel documents and, if you subscribe, send occasional newsletters. We do not sell your personal information."),
        ("Sharing", "To arrange your travel we share necessary details with suppliers such as airlines, hotels, transfer companies, insurers and visa service providers. Our website and form providers process data on our behalf."),
        ("Saved wishlist", "Your wishlist is stored only in your own browser (local storage). It is not sent to us unless you include it in an enquiry."),
        ("Your choices", "You can ask to see, correct or delete the information we hold about you, and unsubscribe from newsletters at any time using the link in each email or by contacting us."),
        ("Contact", "For privacy questions, please reach us through the contact page."),
    ]
    terms = [
        ("About these terms", "These terms cover use of this website. Specific booking terms — including payment schedules, changes and cancellations — are provided with each quote and confirmed before you book."),
        ("Information on this site", "Itineraries, seasons and descriptions are offered as inspiration and general guidance. Availability, schedules and conditions change, and every journey is confirmed individually."),
        ("Prices", "Prices are quoted individually according to your dates and choices. A quote is not a booking until confirmed in writing and any required deposit is received."),
        ("Suppliers", "Travel services are provided by independent suppliers such as airlines and hotels, whose own terms also apply."),
        ("Travel documents", "Travellers are responsible for holding valid passports, visas and health documents. We help with guidance, but entry decisions rest with the relevant authorities."),
        ("Images", "Some photographs on this website are from Unsplash and are used for illustration; they may not depict the exact hotels or experiences booked."),
        ("Changes", "We may update these terms from time to time. The version on this page applies to your use of the website."),
    ]

    def legal(path, title, sections, lede):
        content = "".join(f'<h2 class="h3">{esc(t)}</h2><p>{esc(p)}</p>' for t, p in sections)
        body = f'''<section class="section legal"><div class="wrap article__wrap">
  {eyebrow('Legal')}<h1 class="h1">{title}</h1><p class="lede">{lede}</p>
  <div class="prose">{content}<p class="muted"><em>Last updated {datetime.date.today().strftime('%B %Y')}.</em></p></div>
</div></section>'''
        write_page(path, title, lede, body, over=False)

    legal("/privacy/", "Privacy policy", privacy, "How Travel N More collects, uses and protects your personal information.")
    legal("/terms/", "Terms of use", terms, "The terms that apply when you use the Travel N More website.")


def build_404():
    body = f'''<section class="nf" data-theme="dark">
  <div class="nf__media">{img('aurora', '', '100vw', (768, 1080, 1440, 1920), eager=True)}</div>
  <div class="wrap nf__inner"><p class="nf__code">404</p><h1 class="h1">This path isn't on <em>the map.</em></h1>
  <p class="lede">The page you're looking for has moved or never existed. Let's get you back on course.</p>
  <div class="btn-row"><a class="btn btn--gold" href="/">Back home {icon('arrow')}</a><a class="btn btn--ghost-light" href="/journeys/">Explore journeys</a></div></div>
</section>'''
    write_page("/404", "Page not found", "This page could not be found.", body, noindex=True)


def build_sitemap():
    base = SITE["url"].rstrip("/")
    urls = "".join(f"<url><loc>{base}{p}</loc></url>" for p in written)
    with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    with open(os.path.join(OUT, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")


def clean():
    for name in os.listdir(OUT):
        p = os.path.join(OUT, name)
        if name == "assets":
            continue
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    clean()
    build_home()
    build_journeys()
    for j in JOURNEYS:
        build_journey(j)
    build_destinations()
    for d in DESTINATIONS:
        build_destination(d)
    build_experiences()
    build_services()
    build_about()
    build_journal()
    build_contact()
    build_faq()
    build_wishlist()
    build_legal()
    build_404()
    build_sitemap()
    print(f"Built {len(written) + 2} pages into {OUT}")
