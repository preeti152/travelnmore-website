/* ==========================================================================
   TRAVEL N MORE — site interactions (vanilla JS, no dependencies)
   ========================================================================== */
(() => {
  "use strict";
  const d = document.documentElement;
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const C = window.TNM_CONFIG || {};
  const digits = (v) => String(v || "").replace(/[^\d]/g, "");
  const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

  /* ---------------- Config → contact links ---------------- */
  const LINKS = {
    whatsapp: C.whatsapp ? `https://wa.me/${digits(C.whatsapp)}` : "",
    phone: C.phone ? `tel:+${digits(C.phone)}` : "",
    email: C.email ? `mailto:${C.email}` : "",
    instagram: C.instagram || "",
    facebook: C.facebook || "",
  };
  $$("[data-config]").forEach((el) => {
    let url = LINKS[el.dataset.config];
    const holder = el.closest("[data-config-hide]");
    if (url) {
      if (el.dataset.config === "whatsapp" && el.dataset.waText) url += `?text=${encodeURIComponent(el.dataset.waText)}`;
      el.setAttribute("href", url);
      if (/^https?:/.test(url)) { el.target = "_blank"; el.rel = "noopener"; }
    } else if (holder) holder.hidden = true;
  });
  $$("[data-config-text]").forEach((el) => {
    const v = C[el.dataset.configText];
    if (v) el.textContent = v;
    else if (el.hasAttribute("data-config-only")) { const h = el.closest("[data-config-hide]"); if (h) h.hidden = true; }
  });

  /* ---------------- Toast ---------------- */
  const toastEl = $("[data-toast]");
  let toastT;
  const toast = (msg) => {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add("is-on");
    clearTimeout(toastT);
    toastT = setTimeout(() => toastEl.classList.remove("is-on"), 2600);
  };

  /* ---------------- Header ---------------- */
  const hdr = $("[data-hdr]");
  const bar = $("[data-progress]"), planFab = $("[data-plan-fab]");
  const noFab = /^\/(contact|wishlist)/.test(location.pathname);
  let lastY = scrollY, tick = false;
  const onScroll = () => {
    tick = false;
    const y = scrollY, max = document.documentElement.scrollHeight - innerHeight;
    if (bar) bar.style.transform = "scaleX(" + (max > 0 ? Math.min(1, y / max).toFixed(4) : 0) + ")";
    if (planFab && !noFab) planFab.classList.toggle("is-on", y > 700 && y < max - 500);
    if (hdr) {
      hdr.classList.toggle("is-scrolled", y > 40);
      if (Math.abs(y - lastY) > 6) {
        const hide = y > lastY && y > 500 && !d.classList.contains("mnav-open") && !$(".nav__item.is-open");
        hdr.classList.toggle("is-hidden", hide);
        d.classList.toggle("hdr-shown", !hide && y > 500);
        lastY = y;
      }
    }
  };
  addEventListener("scroll", () => { if (!tick) { tick = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  /* Mega menu */
  $$("[data-mega-wrap]").forEach((wrap) => {
    const trig = $("[data-mega-trigger]", wrap);
    let t;
    const open = (v) => { wrap.classList.toggle("is-open", v); trig.setAttribute("aria-expanded", String(v)); };
    wrap.addEventListener("mouseenter", () => { clearTimeout(t); open(true); });
    wrap.addEventListener("mouseleave", () => { t = setTimeout(() => open(false), 160); });
    wrap.addEventListener("focusin", () => open(true));
    wrap.addEventListener("focusout", (e) => { if (!wrap.contains(e.relatedTarget)) open(false); });
    trig.addEventListener("keydown", (e) => { if (e.key === "Escape") { open(false); trig.focus(); } });
    trig.addEventListener("click", (e) => {
      if (matchMedia("(hover: none)").matches && !wrap.classList.contains("is-open")) { e.preventDefault(); open(true); }
    });
  });

  /* Mobile menu */
  const burger = $("[data-burger]");
  const mnav = $("[data-mnav]");
  const setMenu = (v) => {
    d.classList.toggle("mnav-open", v);
    burger.setAttribute("aria-expanded", String(v));
    burger.setAttribute("aria-label", v ? "Close menu" : "Open menu");
    mnav.inert = !v;
    document.body.style.overflow = v ? "hidden" : "";
  };
  if (burger && mnav) {
    burger.addEventListener("click", () => setMenu(!d.classList.contains("mnav-open")));
    $$("a", mnav).forEach((a) => a.addEventListener("click", () => setMenu(false)));
    addEventListener("keydown", (e) => { if (e.key === "Escape" && d.classList.contains("mnav-open")) { setMenu(false); burger.focus(); } });
  }

  /* ---------------- Reveal ---------------- */
  const reveals = $$("[data-reveal]");
  if (reduce || !("IntersectionObserver" in window)) reveals.forEach((el) => el.classList.add("is-in"));
  else {
    const io = new IntersectionObserver((es) => es.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); }
    }), { rootMargin: "0px 0px -8% 0px", threshold: 0 });
    reveals.forEach((el) => io.observe(el));
  }
  requestAnimationFrame(() => requestAnimationFrame(() => d.classList.add("is-ready")));

  /* ---------------- Parallax (hero media, CTA bands) ---------------- */
  const pars = $$("[data-parallax]");
  if (pars.length && !reduce) {
    let ticking = false;
    const run = () => {
      ticking = false;
      const vh = innerHeight;
      pars.forEach((el) => {
        const r = el.parentElement.getBoundingClientRect();
        if (r.bottom < 0 || r.top > vh) return;
        const c = (r.top + r.height / 2 - vh / 2) / (vh + r.height);
        el.style.transform = `translate3d(0, ${(c * -14).toFixed(2)}%, 0)`;
      });
    };
    addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(run); } }, { passive: true });
    run();
  }

  /* ---------------- Hero slideshow ---------------- */
  const hero = $("[data-hero]");
  if (hero) {
    const slides = $$("[data-slide]", hero);
    const dots = $$("[data-dot]", hero);
    const cap = $("[data-cap]", hero), place = $("[data-place]", hero), count = $("[data-count]", hero);
    const MS = 6500;
    hero.style.setProperty("--slide-ms", MS + "ms");
    let i = 0, timer = null, paused = false;
    const show = (n) => {
      i = (n + slides.length) % slides.length;
      slides.forEach((s, k) => s.classList.toggle("is-on", k === i));
      dots.forEach((b, k) => {
        b.classList.remove("is-on");
        if (k === i) { void b.offsetWidth; b.classList.add("is-on"); }
      });
      if (cap) cap.textContent = slides[i].dataset.caption;
      if (place) place.textContent = slides[i].dataset.place;
      if (count) count.textContent = String(i + 1).padStart(2, "0");
      // warm the next slide's image
      const next = slides[(i + 1) % slides.length].querySelector("img");
      if (next && next.loading === "lazy") next.loading = "eager";
      schedule();
    };
    const schedule = () => { clearTimeout(timer); if (!reduce && !paused) timer = setTimeout(() => show(i + 1), MS); };
    dots.forEach((b) => b.addEventListener("click", () => show(+b.dataset.dot)));
    const setPaused = (v) => { paused = v; hero.classList.toggle("is-paused", v); if (v) clearTimeout(timer); else schedule(); };
    $(".finder", hero) && $(".finder", hero).addEventListener("focusin", () => setPaused(true));
    $(".finder", hero) && $(".finder", hero).addEventListener("focusout", () => setPaused(false));
    document.addEventListener("visibilitychange", () => setPaused(document.hidden));
    let sx = null;
    hero.addEventListener("touchstart", (e) => { sx = e.touches[0].clientX; }, { passive: true });
    hero.addEventListener("touchend", (e) => {
      if (sx === null) return;
      const dx = e.changedTouches[0].clientX - sx;
      if (Math.abs(dx) > 50) show(i + (dx < 0 ? 1 : -1));
      sx = null;
    });
    const warm = () => $$("img[data-srcset]", hero).forEach((im) => { im.srcset = im.dataset.srcset; im.src = im.dataset.src; im.removeAttribute("data-srcset"); });
    if (document.readyState === "complete") setTimeout(warm, 600); else addEventListener("load", () => setTimeout(warm, 600), { once: true });
    if (reduce) hero.classList.add("is-paused");
    schedule();
  }

  /* Finder — drop empty params so URLs stay clean */
  $$("[data-finder]").forEach((f) => f.addEventListener("submit", (e) => {
    e.preventDefault();
    const p = new URLSearchParams();
    new FormData(f).forEach((v, k) => { if (v) p.set(k, v); });
    location.href = "/journeys/" + (p.toString() ? "?" + p : "");
  }));

  /* ---------------- Horizontal scroller ---------------- */
  $$("[data-hscroll]").forEach((w) => {
    const t = $("[data-hscroll-track]", w), bar = $("[data-hs-bar]", w);
    const step = () => Math.max(280, t.clientWidth * 0.7);
    $("[data-hs-prev]", w).addEventListener("click", () => t.scrollBy({ left: -step(), behavior: reduce ? "auto" : "smooth" }));
    $("[data-hs-next]", w).addEventListener("click", () => t.scrollBy({ left: step(), behavior: reduce ? "auto" : "smooth" }));
    const upd = () => {
      const max = t.scrollWidth - t.clientWidth;
      const vis = t.clientWidth / t.scrollWidth;
      bar.style.width = (vis * 100).toFixed(1) + "%";
      bar.style.left = (max > 0 ? (t.scrollLeft / max) * (1 - vis) * 100 : 0).toFixed(1) + "%";
    };
    t.addEventListener("scroll", upd, { passive: true });
    addEventListener("resize", upd);
    upd();
  });

  /* ---------------- Manifesto: words light up as you read ---------------- */
  const man = $("[data-words]");
  if (man) {
    let words = [];
    const split = (node) => Array.from(node.childNodes).forEach((n) => {
      if (n.nodeType === 3) {
        const frag = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach((part) => {
          if (!part) return;
          if (/^\s+$/.test(part)) frag.appendChild(document.createTextNode(" "));
          else { const sp = document.createElement("span"); sp.className = "w"; sp.textContent = part; frag.appendChild(sp); }
        });
        n.replaceWith(frag);
      } else if (n.nodeType === 1) {
        if (n.classList.contains("pill")) n.classList.add("w"); else split(n);
      }
    });
    split(man);
    words = $$(".w", man);
    let prevLit = 0;
    const run = () => {
      const r = man.getBoundingClientRect(), vh = innerHeight;
      const p = Math.min(1, Math.max(0, (vh * 0.82 - r.top) / (r.height + vh * 0.3)));
      const lit = Math.round(p * words.length * 1.08);
      if (lit === prevLit) return;
      const lo = Math.max(0, Math.min(lit, prevLit)), hi = Math.min(words.length, Math.max(lit, prevLit));
      for (let i = lo; i < hi; i++) words[i].classList.toggle("is-lit", i < lit);
      prevLit = lit;
    };
    if (reduce) words.forEach((w) => w.classList.add("is-lit"));
    else { addEventListener("scroll", run, { passive: true }); addEventListener("resize", run); run(); }
  }

  /* ---------------- Timed cards (destinations deck) ---------------- */
  $$("[data-deck]").forEach((deck) => {
    const cards = $$("[data-dk]", deck);
    const wrap = deck.closest("[data-deckwrap]") || document;
    const count = $("[data-dk-count]", wrap), toggle = $("[data-dk-toggle]", wrap);
    const MS = +deck.dataset.ms || 5200;
    deck.style.setProperty("--dk-ms", MS + "ms");
    let idx = 0, playing = !reduce, visible = false, hold = false, timer = null, hoverT = null, quietUntil = 0;
    const fine = matchMedia("(hover: hover) and (pointer: fine)").matches;
    const pad = (n) => String(n + 1).padStart(2, "0");
    const schedule = () => {
      clearTimeout(timer);
      if (playing && visible && !hold) timer = setTimeout(() => show(idx + 1), MS);
    };
    const show = (n, user) => {
      idx = (n + cards.length) % cards.length;
      cards.forEach((c, k) => {
        const on = k === idx;
        c.classList.toggle("is-on", on);
        c.classList.remove("is-play");
        $(".dk__hit", c).setAttribute("aria-expanded", String(on));
        const body = $(".dk__body", c);
        if (on) body.removeAttribute("inert"); else body.setAttribute("inert", "");
      });
      void deck.offsetWidth;
      cards[idx].classList.add("is-play");
      if (count) count.textContent = pad(idx);
      if (user) { hold = false; quietUntil = performance.now() + 1100; }
      schedule();
    };
    let sx = null, sy = 0, dragged = false;
    deck.addEventListener("pointerdown", (e) => {
      if (e.button > 0 || e.target.closest("a, .round-btn")) return;
      sx = e.clientX; sy = e.clientY; dragged = false;
    });
    addEventListener("pointermove", (e) => { if (sx !== null && Math.abs(e.clientX - sx) > 12) dragged = true; }, { passive: true });
    addEventListener("pointerup", (e) => {
      if (sx === null) return;
      const dx = e.clientX - sx, dy = e.clientY - sy;
      sx = null;
      if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.3) show(idx + (dx < 0 ? 1 : -1), true);
    });
    addEventListener("pointercancel", () => { sx = null; });
    const chip = $("[data-dcur]", wrap);
    if (chip && fine && !reduce) {
      d.classList.add("has-dcur");
      let label = "Drag";
      deck.addEventListener("pointermove", (e) => {
        const over = e.target.closest("a, .dk__body *, .round-btn");
        chip.classList.toggle("is-on", !over);
        const card = e.target.closest("[data-dk]");
        const want = card && !card.classList.contains("is-on") ? "Open" : "Drag";
        if (want !== label) { label = want; chip.textContent = want; }
        chip.style.transform = "translate3d(" + e.clientX + "px, " + e.clientY + "px, 0)";
      }, { passive: true });
      deck.addEventListener("pointerleave", () => chip.classList.remove("is-on"));
    }
    cards.forEach((c, k) => {
      $(".dk__hit", c).addEventListener("click", () => { if (dragged) { dragged = false; return; } show(k, true); });
      if (fine) c.addEventListener("pointerenter", () => {
        if (k === idx) return;
        clearTimeout(hoverT);
        hoverT = setTimeout(() => { if (performance.now() >= quietUntil) show(k); }, 140);
      });
      c.addEventListener("pointerleave", () => clearTimeout(hoverT));
    });
    deck.addEventListener("pointerenter", () => { if (fine) { hold = true; deck.classList.add("is-paused"); clearTimeout(timer); } });
    deck.addEventListener("pointerleave", () => { hold = false; deck.classList.remove("is-paused"); schedule(); });
    deck.addEventListener("focusin", () => { hold = true; deck.classList.add("is-paused"); clearTimeout(timer); });
    deck.addEventListener("focusout", () => { hold = false; deck.classList.remove("is-paused"); schedule(); });
    deck.addEventListener("keydown", (e) => {
      if (e.key === "ArrowRight" || e.key === "ArrowDown") { e.preventDefault(); show(idx + 1, true); }
      if (e.key === "ArrowLeft" || e.key === "ArrowUp") { e.preventDefault(); show(idx - 1, true); }
    });
    const prev = $("[data-dk-prev]", wrap), next = $("[data-dk-next]", wrap);
    if (prev) prev.addEventListener("click", () => show(idx - 1, true));
    if (next) next.addEventListener("click", () => show(idx + 1, true));
    const setPlaying = (v) => {
      playing = v;
      if (toggle) {
        toggle.setAttribute("aria-pressed", String(v));
        toggle.setAttribute("aria-label", v ? "Pause the slideshow" : "Play the slideshow");
        toggle.innerHTML = v ? '<svg class="i" aria-hidden="true"><use href="#i-pause"/></svg>' : '<svg class="i" aria-hidden="true"><use href="#i-chev"/></svg>';
      }
      deck.classList.toggle("is-paused", !v);
      if (v) show(idx); else clearTimeout(timer);
    };
    if (toggle) toggle.addEventListener("click", () => setPlaying(!playing));
    if (!playing && toggle) setPlaying(false);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(([e]) => {
        visible = e.isIntersecting;
        if (visible) show(idx); else { clearTimeout(timer); cards[idx].classList.remove("is-play"); }
      }, { threshold: 0.35 }).observe(deck);
    } else { visible = true; show(0); }
  });

  /* ---------------- Hover list with floating photograph ---------------- */
  const al = $("[data-al]"), mf = $("[data-mfloat]");
  if (al && mf && matchMedia("(hover: hover) and (pointer: fine)").matches && !reduce) {
    const imgs = $$("img", mf), rows = $$("a", al);
    const f = { x: 0, y: 0, tx: 0, ty: 0, on: false };
    let raf = null;
    const loop = () => {
      if (raf) return;
      const step = () => {
        const px = f.x;
        f.x += (f.tx - f.x) * 0.14; f.y += (f.ty - f.y) * 0.14;
        mf.style.setProperty("--x", f.x.toFixed(1) + "px");
        mf.style.setProperty("--y", f.y.toFixed(1) + "px");
        mf.style.setProperty("--rot", Math.max(-12, Math.min(12, (f.x - px) * 0.6)).toFixed(2) + "deg");
        raf = (f.on || mf.classList.contains("is-on")) ? requestAnimationFrame(step) : null;
      };
      raf = requestAnimationFrame(step);
    };
    al.addEventListener("pointermove", (e) => { f.tx = e.clientX; f.ty = e.clientY; if (!f.on) { f.x = f.tx; f.y = f.ty; } });
    rows.forEach((a) => a.addEventListener("pointerenter", () => {
      imgs.forEach((im, k) => im.classList.toggle("is-on", k === +a.dataset.img));
      rows.forEach((o) => o.classList.toggle("is-active", o === a));
      mf.classList.add("is-on"); al.classList.add("is-hov"); f.on = true; loop();
    }));
    al.addEventListener("pointerleave", () => { mf.classList.remove("is-on"); al.classList.remove("is-hov"); f.on = false; });
  }

  /* ---------------- Live clocks ---------------- */
  const clocks = $$("[data-tz]");
  if (clocks.length && window.Intl && Intl.DateTimeFormat) {
    const tick = () => {
      const now = new Date();
      clocks.forEach((c) => {
        let hh, mm;
        try {
          const parts = new Intl.DateTimeFormat("en-GB", { timeZone: c.dataset.tz, hour: "2-digit", minute: "2-digit", hour12: false }).formatToParts(now);
          hh = parts.find((p) => p.type === "hour").value; mm = parts.find((p) => p.type === "minute").value;
        } catch (e) { return; }
        if (hh === "24") hh = "00";
        const h = +hh;
        const phase = h >= 5 && h < 8 ? "Sunrise" : h >= 8 && h < 12 ? "Morning" : h >= 12 && h < 17 ? "Afternoon" : h >= 17 && h < 20 ? "Golden hour" : h >= 20 && h < 23 ? "Evening" : "Night";
        $("[data-clock]", c).textContent = hh + ":" + mm;
        $("[data-phase-label]", c).textContent = phase;
        c.dataset.phase = h >= 7 && h < 19 ? "day" : "night";
      });
    };
    tick();
    setInterval(tick, 15000);
  }

  /* ---------------- Region tabs (home) ---------------- */
  $$("[data-tabs]").forEach((tabs) => {
    const grid = tabs.nextElementSibling;
    $$("[data-tab]", tabs).forEach((b) => b.addEventListener("click", () => {
      $$("[data-tab]", tabs).forEach((x) => { x.classList.toggle("is-on", x === b); x.setAttribute("aria-pressed", String(x === b)); });
      const v = b.dataset.tab;
      grid.classList.toggle("is-filtered", v !== "all");
      $$("[data-jcard]", grid).forEach((c) => { c.hidden = v !== "all" && c.dataset.region !== v; });
    }));
  });

  /* ---------------- Season finder ---------------- */
  const season = $("[data-season]");
  if (season) {
    const chips = $$("[data-month]", season), cards = $$("[data-season-grid] [data-months]", season);
    const label = $("[data-season-month]", season), countEl = $("[data-season-count]", season), link = $("[data-season-link]", season);
    const pick = (m) => {
      chips.forEach((c) => c.setAttribute("aria-pressed", String(+c.dataset.month === m)));
      let n = 0;
      cards.forEach((c) => {
        const on = c.dataset.months.split(" ").map(Number).includes(m);
        c.classList.toggle("is-out", !on);
        if (on) n++;
      });
      label.textContent = MONTHS[m - 1];
      countEl.textContent = `${n} destination${n === 1 ? "" : "s"} at their best in ${MONTHS[m - 1]}.`;
      link.href = `/journeys/?month=${m}`;
    };
    chips.forEach((c) => c.addEventListener("click", () => pick(+c.dataset.month)));
    pick(new Date().getMonth() + 1);
  }

  /* ---------------- Wishlist ---------------- */
  const KEY = "tnm-wishlist";
  const getWish = () => { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; } };
  const setWish = (a) => { try { localStorage.setItem(KEY, JSON.stringify(a)); } catch (e) { /* storage off */ } };
  const syncWish = () => {
    const w = getWish();
    $$("[data-heart]").forEach((b) => {
      const on = w.includes(b.dataset.heart);
      b.setAttribute("aria-pressed", String(on));
      const lab = $("[data-heart-label]", b);
      if (lab) lab.textContent = on ? "Saved" : "Save";
    });
    $$("[data-wish-count]").forEach((el) => { el.textContent = w.length; el.hidden = !w.length; });
    const wl = $("[data-wishlist]");
    if (wl) {
      let n = 0;
      $$("[data-wl-grid] [data-jcard]", wl).forEach((c) => { const on = w.includes(c.dataset.slug); c.hidden = !on; if (on) n++; });
      $("[data-wl-count]", wl).textContent = n;
      $("[data-wl-empty]", wl).hidden = n > 0;
      const enq = $("[data-wl-enquire]", wl);
      enq.hidden = n === 0;
      const titles = $$("[data-wl-grid] [data-jcard]:not([hidden]) .jcard__title a", wl).map((a) => a.textContent);
      enq.href = "/contact/?journey=" + encodeURIComponent(titles.join(", "));
    }
  };
  document.addEventListener("click", (e) => {
    const b = e.target.closest("[data-heart]");
    if (!b) return;
    e.preventDefault();
    const slug = b.dataset.heart;
    let w = getWish();
    const adding = !w.includes(slug);
    w = adding ? [...w, slug] : w.filter((s) => s !== slug);
    setWish(w);
    b.classList.remove("pop"); void b.offsetWidth; b.classList.add("pop");
    syncWish();
    toast(adding ? "Saved to your wishlist" : "Removed from your wishlist");
  });
  addEventListener("storage", (e) => { if (e.key === KEY) syncWish(); });
  syncWish();

  /* ---------------- Journeys explorer ---------------- */
  const ex = $("[data-explorer]");
  if (ex) {
    const grid = $("[data-results]", ex), cards = $$("[data-jcard]", grid);
    const q = $("[data-q]", ex), sort = $("[data-sort]", ex);
    const sels = { dest: $('[data-sel="dest"]', ex), month: $('[data-sel="month"]', ex), len: $('[data-sel="len"]', ex) };
    const chips = $$("[data-f]", ex);
    const countEl = $("[data-count]", ex), empty = $("[data-empty]", ex), clears = $$("[data-clear]", ex);
    const order = new Map(cards.map((c, i) => [c, i]));
    const state = () => ({
      q: q.value.trim().toLowerCase(),
      dest: sels.dest.value, month: sels.month.value, len: sels.len.value, sort: sort.value,
      region: chips.filter((c) => c.dataset.f === "region" && c.getAttribute("aria-pressed") === "true").map((c) => c.dataset.v),
      style: chips.filter((c) => c.dataset.f === "style" && c.getAttribute("aria-pressed") === "true").map((c) => c.dataset.v),
    });
    const apply = (push = true) => {
      const s = state();
      let n = 0;
      cards.forEach((c) => {
        const nights = +c.dataset.nights;
        const text = (c.dataset.title + " " + c.textContent).toLowerCase();
        const ok = (!s.q || text.includes(s.q))
          && (!s.dest || c.dataset.dest.split(" ").includes(s.dest))
          && (!s.month || c.dataset.months.split(" ").includes(s.month))
          && (!s.len || (s.len === "short" ? nights <= 6 : s.len === "mid" ? nights >= 7 && nights <= 9 : nights >= 10))
          && (!s.region.length || s.region.includes(c.dataset.region))
          && (!s.style.length || s.style.some((st) => c.dataset.styles.split(" ").includes(st)));
        c.hidden = !ok;
        if (ok) n++;
      });
      const sorted = [...cards].sort((a, b) => {
        if (s.sort === "short") return a.dataset.nights - b.dataset.nights;
        if (s.sort === "long") return b.dataset.nights - a.dataset.nights;
        if (s.sort === "az") return a.dataset.title.localeCompare(b.dataset.title);
        return order.get(a) - order.get(b);
      });
      sorted.forEach((c) => grid.appendChild(c));
      countEl.textContent = n;
      empty.hidden = n > 0;
      grid.hidden = n === 0;
      const active = s.q || s.dest || s.month || s.len || s.region.length || s.style.length;
      clears[0].hidden = !active;
      if (push) {
        const p = new URLSearchParams();
        if (s.q) p.set("q", s.q);
        if (s.dest) p.set("dest", s.dest);
        if (s.month) p.set("month", s.month);
        if (s.len) p.set("len", s.len);
        if (s.region.length) p.set("region", s.region.join(","));
        if (s.style.length) p.set("style", s.style.join(","));
        if (s.sort !== "featured") p.set("sort", s.sort);
        history.replaceState(null, "", location.pathname + (p.toString() ? "?" + p : ""));
      }
    };
    // read URL
    const P = new URLSearchParams(location.search);
    q.value = P.get("q") || "";
    sels.dest.value = P.get("dest") || "";
    sels.month.value = P.get("month") || "";
    sels.len.value = P.get("len") || "";
    sort.value = P.get("sort") || "featured";
    const pre = { region: (P.get("region") || "").split(",").filter(Boolean), style: (P.get("style") || "").split(",").filter(Boolean) };
    chips.forEach((c) => c.setAttribute("aria-pressed", String(pre[c.dataset.f].includes(c.dataset.v))));
    chips.forEach((c) => c.addEventListener("click", () => {
      c.setAttribute("aria-pressed", String(c.getAttribute("aria-pressed") !== "true"));
      apply();
    }));
    let qt;
    q.addEventListener("input", () => { clearTimeout(qt); qt = setTimeout(apply, 160); });
    Object.values(sels).concat(sort).forEach((s) => s.addEventListener("change", () => apply()));
    clears.forEach((b) => b.addEventListener("click", () => {
      q.value = ""; Object.values(sels).forEach((s) => (s.value = "")); sort.value = "featured";
      chips.forEach((c) => c.setAttribute("aria-pressed", "false"));
      apply();
    }));
    apply(false);
  }

  /* ---------------- Sub-nav active section ---------------- */
  const sub = $("[data-subnav]");
  if (sub && "IntersectionObserver" in window) {
    const links = $$("a[href^='#']:not(.btn)", sub);
    const io = new IntersectionObserver((es) => es.forEach((e) => {
      if (e.isIntersecting) links.forEach((a) => a.classList.toggle("is-on", a.getAttribute("href") === "#" + e.target.id));
    }), { rootMargin: "-40% 0px -55% 0px" });
    links.forEach((a) => { const t = $(a.getAttribute("href")); if (t && !t.matches("aside")) io.observe(t); });
  }

  /* ---------------- Lightbox ---------------- */
  const lb = $("[data-lightbox]");
  if (lb) {
    const lbImg = $("[data-lb-img]", lb), lbCap = $("[data-lb-cap]", lb);
    let set = [], idx = 0, lastFocus = null;
    const show = (n) => {
      idx = (n + set.length) % set.length;
      lbImg.src = set[idx].dataset.lbSrc;
      lbCap.textContent = `${set[idx].dataset.lbCap || ""} · ${idx + 1} / ${set.length}`;
    };
    const close = () => { lb.hidden = true; document.body.style.overflow = ""; if (lastFocus) lastFocus.focus(); };
    document.addEventListener("click", (e) => {
      const it = e.target.closest("[data-lb-src]");
      if (!it) return;
      set = $$("[data-lb-src]", it.closest("[data-gallery]") || document);
      lastFocus = it;
      show(set.indexOf(it));
      lb.hidden = false;
      document.body.style.overflow = "hidden";
      $("[data-lb-close]", lb).focus();
    });
    $("[data-lb-close]", lb).addEventListener("click", close);
    $("[data-lb-prev]", lb).addEventListener("click", () => show(idx - 1));
    $("[data-lb-next]", lb).addEventListener("click", () => show(idx + 1));
    lb.addEventListener("click", (e) => { if (e.target === lb) close(); });
    addEventListener("keydown", (e) => {
      if (lb.hidden) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowLeft") show(idx - 1);
      if (e.key === "ArrowRight") show(idx + 1);
    });
  }

  /* ---------------- Contact prefill from URL ---------------- */
  const P = new URLSearchParams(location.search);
  $$("[data-prefill]").forEach((el) => {
    const key = el.dataset.prefill, v = P.get(key);
    if (!v) return;
    if (el.tagName === "SELECT") {
      const opt = Array.from(el.options).find((o) => o.value.toLowerCase() === v.toLowerCase() || o.text.toLowerCase() === v.toLowerCase());
      if (opt) el.value = opt.value;
    } else if (key === "journey") el.value = `I'm interested in: ${v}\n\n`;
  });

  /* ---------------- Forms ---------------- */
  const send = async (payload) => {
    const res = await fetch(C.formEndpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error(String(res.status));
  };
  const setErr = (input, msg) => {
    const f = input.closest(".field");
    let el = $(".field__err", f);
    if (!msg) { f.classList.remove("is-invalid"); input.removeAttribute("aria-invalid"); if (el) el.remove(); return; }
    f.classList.add("is-invalid");
    input.setAttribute("aria-invalid", "true");
    if (!el) { el = document.createElement("span"); el.className = "field__err"; f.appendChild(el); }
    el.textContent = msg;
  };
  $$("[data-form]").forEach((form) => {
    const name = $('[name="name"]', form), contact = $('[name="contact"]', form);
    [name, contact].forEach((i) => i && i.addEventListener("input", () => setErr(i, "")));
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(form).entries());
      let ok = true;
      if (!String(data.name || "").trim()) { setErr(name, "Please tell us your name"); ok = false; }
      const c = String(data.contact || "").trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(c) && digits(c).length < 7) { setErr(contact, "Please add an email or phone number"); ok = false; }
      if (!ok) { $(".is-invalid input", form).focus(); return; }
      const lines = ["New journey enquiry — Travel N More"];
      const labels = { journey: "Journey", name: "Name", contact: "Contact", destination: "Destination", style: "Style", when: "When", length: "Length", travellers: "Travellers", message: "Message" };
      Object.keys(labels).forEach((k) => { if (data[k]) lines.push(`${labels[k]}: ${data[k]}`); });
      lines.push(`Page: ${location.href}`);
      const text = lines.join("\n");
      const btn = $('button[type="submit"]', form), msg = $("[data-done-msg]", form);
      if (C.formEndpoint) {
        btn.disabled = true;
        try { await send({ ...data, _subject: "New journey enquiry — Travel N More", page: location.href }); }
        catch (err) { btn.disabled = false; setErr(contact, "Sorry — that didn't send. Please try again."); return; }
      } else if (C.whatsapp) {
        window.open(`https://wa.me/${digits(C.whatsapp)}?text=${encodeURIComponent(text)}`, "_blank", "noopener");
        msg.textContent = "We've opened WhatsApp with your enquiry written out — just press send.";
      } else if (C.email) {
        location.href = `mailto:${C.email}?subject=${encodeURIComponent("New journey enquiry")}&body=${encodeURIComponent(text)}`;
        msg.textContent = "We've opened an email with your enquiry written out — just press send.";
      } else {
        console.warn("[Travel N More] Set formEndpoint, whatsapp or email in /assets/js/config.js — this enquiry was not delivered.\n\n" + text);
      }
      form.classList.add("is-sent");
      $(".form__done", form).hidden = false;
      form.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "center" });
    });
  });
  $$("[data-newsletter]").forEach((f) => f.addEventListener("submit", async (e) => {
    e.preventDefault();
    const input = $("input", f), out = $(".news__msg", f);
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(input.value.trim())) { out.textContent = "Please enter a valid email address."; input.focus(); return; }
    if (C.formEndpoint) {
      try { await send({ email: input.value.trim(), _subject: "Newsletter sign-up — Travel N More" }); }
      catch (err) { out.textContent = "Sorry — that didn't work. Please try again."; return; }
      out.textContent = "Thank you — you're on the list.";
      input.value = "";
    } else if (C.email) {
      location.href = `mailto:${C.email}?subject=${encodeURIComponent("Newsletter sign-up")}&body=${encodeURIComponent("Please add me: " + input.value.trim())}`;
      out.textContent = "We've opened an email to confirm your sign-up.";
    } else {
      console.warn("[Travel N More] Newsletter not connected — set formEndpoint in /assets/js/config.js");
      out.textContent = "Thank you — you're on the list.";
      input.value = "";
    }
  }));
})();
