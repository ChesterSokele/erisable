/* Erisable Safaris & Tours — site behaviour (no dependencies).
   Everything degrades gracefully: without JS the nav links, forms (native POST) and content all still work. */
(function () {
  'use strict';

  var doc = document;
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, c) { return (c || doc).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); };

  doc.documentElement.classList.add('js');

  /* ---------- Navigation ---------- */
  function initNav() {
    var header = $('.site-header');
    var toggle = $('.nav__toggle');
    var menu = $('#primary-menu');
    if (!header) return;

    function onScroll() { header.classList.toggle('is-scrolled', window.scrollY > 24); }
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });

    if (!toggle || !menu) return;
    function setOpen(open, returnFocus) {
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      menu.classList.toggle('is-open', open);
      if (!open && returnFocus) toggle.focus();
    }
    toggle.addEventListener('click', function () { setOpen(toggle.getAttribute('aria-expanded') !== 'true'); });
    doc.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && menu.classList.contains('is-open')) setOpen(false, true);
    });
    doc.addEventListener('click', function (e) {
      if (menu.classList.contains('is-open') && !menu.contains(e.target) && !toggle.contains(e.target)) setOpen(false);
    });
    menu.addEventListener('click', function (e) { if (e.target.closest('a')) setOpen(false); });
    window.matchMedia('(min-width: 1081px)').addEventListener('change', function () { setOpen(false); });
  }

  /* ---------- Footer year ---------- */
  function initYear() {
    $$('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });
  }

  /* ---------- Reveal on scroll (content is visible by default; this only enhances) ---------- */
  function initReveal() {
    var items = $$('.reveal');
    if (!items.length) return;
    if (reduceMotion || !('IntersectionObserver' in window)) {
      items.forEach(function (el) { el.classList.add('is-visible'); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-visible'); io.unobserve(en.target); }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });
    items.forEach(function (el) { io.observe(el); });
  }

  /* ---------- Hero slider ---------- */
  function initSlider() {
    var root = $('[data-slider]');
    if (!root) return;
    var slides = $$('.slide', root);
    if (slides.length < 2) return;
    var current = 0, timer = null, paused = reduceMotion, userPaused = reduceMotion;
    var count = $('[data-slider-count]', root);
    var live = $('[data-slider-live]', root);
    var pauseBtn = $('[data-slider-pause]', root);

    function loadImage(slide) {
      var img = $('img[data-src]', slide);
      if (!img) return;
      if (img.dataset.srcset) img.srcset = img.dataset.srcset;
      img.src = img.dataset.src;
      img.removeAttribute('data-src'); img.removeAttribute('data-srcset');
    }
    function show(i) {
      current = (i + slides.length) % slides.length;
      slides.forEach(function (s, n) {
        var active = n === current;
        s.classList.toggle('is-active', active);
        s.setAttribute('aria-hidden', String(!active));
        if (active) s.removeAttribute('inert'); else s.setAttribute('inert', '');
      });
      loadImage(slides[current]);
      loadImage(slides[(current + 1) % slides.length]);
      if (count) count.textContent = (current + 1) + ' / ' + slides.length;
    }
    function tick() { show(current + 1); }
    function start() { stop(); if (!paused && !userPaused) timer = setInterval(tick, 7000); }
    function stop() { if (timer) { clearInterval(timer); timer = null; } }

    $('[data-slider-next]', root).addEventListener('click', function () { show(current + 1); start(); });
    $('[data-slider-prev]', root).addEventListener('click', function () { show(current - 1); start(); });
    if (pauseBtn) {
      pauseBtn.setAttribute('aria-pressed', String(userPaused));
      pauseBtn.addEventListener('click', function () {
        userPaused = !userPaused;
        pauseBtn.setAttribute('aria-pressed', String(userPaused));
        pauseBtn.setAttribute('aria-label', userPaused ? 'Play slideshow' : 'Pause slideshow');
        if (live) live.setAttribute('aria-live', userPaused ? 'polite' : 'off');
        start();
      });
    }
    root.addEventListener('mouseenter', function () { paused = true; stop(); });
    root.addEventListener('mouseleave', function () { paused = false; start(); });
    root.addEventListener('focusin', function () { paused = true; stop(); });
    root.addEventListener('focusout', function () { paused = false; start(); });
    doc.addEventListener('visibilitychange', function () { if (doc.hidden) stop(); else start(); });

    var x0 = null;
    root.addEventListener('pointerdown', function (e) { if (e.pointerType !== 'mouse') x0 = e.clientX; });
    root.addEventListener('pointerup', function (e) {
      if (x0 === null) return;
      var dx = e.clientX - x0; x0 = null;
      if (Math.abs(dx) > 50) { show(current + (dx < 0 ? 1 : -1)); start(); }
    });

    show(0);
    // preload remaining slides once the page has settled so they never compete with the LCP image
    var idle = window.requestIdleCallback || function (f) { return setTimeout(f, 1500); };
    window.addEventListener('load', function () { idle(function () { slides.forEach(loadImage); }); });
    start();
  }

  /* ---------- Package filter ---------- */
  function initFilter() {
    var buttons = $$('[data-filter]');
    var cards = $$('[data-category]');
    if (!buttons.length || !cards.length) return;
    var status = $('[data-filter-count]');
    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var value = btn.getAttribute('data-filter');
        buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
        var shown = 0;
        cards.forEach(function (card) {
          var match = value === 'all' || card.getAttribute('data-category').split(/\s+/).indexOf(value) > -1;
          card.hidden = !match;
          if (match) shown++;
        });
        if (status) status.textContent = 'Showing ' + shown + (shown === 1 ? ' package' : ' packages');
      });
    });
  }

  /* ---------- Enquiry forms (Web3Forms; falls back to native POST without JS) ---------- */
  function initForms() {
    $$('form[data-enquiry]').forEach(function (form) {
      var status = $('.form-status', form);
      var submit = $('button[type="submit"]', form);
      var dateInput = $('input[type="date"]', form);
      if (dateInput) dateInput.min = new Date().toISOString().slice(0, 10);
      var page = $('input[name="page_url"]', form);
      if (page) page.value = location.href;

      function setStatus(kind, html) {
        if (!status) return;
        status.className = 'form-status is-visible is-' + kind;
        status.innerHTML = html;
      }
      function validateField(el) {
        var field = el.closest('.field');
        var msg = '';
        var v = (el.value || '').trim();
        if (el.required && !v) msg = 'Please fill in this field.';
        else if (el.type === 'email' && v && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) msg = 'Please enter a valid email address.';
        else if (el.type === 'tel' && v && v.replace(/\D/g, '').length < 7) msg = 'Please enter a valid phone / WhatsApp number.';
        else if (el.type === 'number' && v && ((el.min && +v < +el.min) || (el.max && +v > +el.max))) msg = 'Please enter a number between ' + (el.min || 0) + ' and ' + (el.max || '…') + '.';
        if (!field) return !msg;
        field.classList.toggle('is-invalid', !!msg);
        var err = $('.field__error', field);
        if (err) err.textContent = msg;
        el.setAttribute('aria-invalid', msg ? 'true' : 'false');
        return !msg;
      }
      var fields = $$('input:not([type=hidden]):not([type=checkbox]), select, textarea', form);
      fields.forEach(function (el) {
        el.addEventListener('blur', function () { if (el.value || el.closest('.field.is-invalid')) validateField(el); });
        el.addEventListener('input', function () { if (el.closest('.field.is-invalid')) validateField(el); });
      });

      form.addEventListener('submit', function (e) {
        e.preventDefault();
        var firstBad = null;
        fields.forEach(function (el) { if (!validateField(el) && !firstBad) firstBad = el; });
        if (firstBad) { setStatus('error', 'Please check the highlighted fields and try again.'); firstBad.focus(); return; }
        var label = submit ? submit.innerHTML : '';
        if (submit) { submit.disabled = true; submit.textContent = 'Sending…'; }
        setStatus('sending', 'Sending your enquiry…');
        fetch(form.action, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } })
          .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
          .then(function (res) {
            if (res.ok && res.j.success) {
              form.reset();
              setStatus('success', 'Thank you — your enquiry has been sent. We reply within 24 hours; for anything urgent, message us on <a href="https://wa.me/264814599505">WhatsApp</a>.');
            } else { throw new Error(res.j && res.j.message || 'failed'); }
          })
          .catch(function () {
            setStatus('error', 'Sorry, we could not send that just now. Please <a href="https://wa.me/264814599505">message us on WhatsApp</a> or email <a href="mailto:erisablebookings@gmail.com">erisablebookings@gmail.com</a>.');
          })
          .then(function () { if (submit) { submit.disabled = false; submit.innerHTML = label; } });
      });
    });
  }

  /* ---------- Gallery lightbox (native <dialog>) ---------- */
  function initTourMap() {
  /* Tour map: pins/chips show the matching destination card in the side panel; without JS the pins jump to the cards */
  var tmap = document.querySelector('[data-tmap]');
  if (tmap) {
    var panel = tmap.querySelector('[data-tmap-panel]');
    var pins = tmap.querySelectorAll('.pin[data-dest]');
    var chips = tmap.querySelectorAll('button[data-dest]');
    var show = function (slug, fromPin) {
      var card = document.getElementById(slug);
      if (!card) return;
      var clone = card.cloneNode(true);
      clone.removeAttribute('id'); clone.classList.remove('reveal'); clone.classList.add('is-visible');
      panel.innerHTML = ''; panel.appendChild(clone);
      var l = clone.querySelector('img[loading]'); if (l) l.loading = 'eager';
      pins.forEach(function (p) { p.classList.toggle('is-active', p.dataset.dest === slug); });
      chips.forEach(function (c) { c.setAttribute('aria-pressed', c.dataset.dest === slug ? 'true' : 'false'); });
      if (history.replaceState) history.replaceState(null, '', '#' + slug);
      if (fromPin && window.matchMedia('(max-width: 900px)').matches) panel.scrollIntoView({ block: 'nearest', behavior: reduceMotion ? 'auto' : 'smooth' });
    };
    pins.forEach(function (p) { p.addEventListener('click', function (e) { e.preventDefault(); show(p.dataset.dest, true); }); });
    chips.forEach(function (c) { c.addEventListener('click', function () { show(c.dataset.dest, false); }); });
    if (location.hash && document.getElementById(location.hash.slice(1)) && tmap.querySelector('[data-dest="' + location.hash.slice(1) + '"]')) show(location.hash.slice(1), false);
  }
  }

  function initLightbox() {
    var items = $$('[data-lightbox]');
    var dlg = $('#lightbox');
    if (!items.length || !dlg || typeof dlg.showModal !== 'function') return;
    var img = $('img', dlg), cap = $('figcaption', dlg), idx = 0, opener = null;
    function show(i) {
      idx = (i + items.length) % items.length;
      var it = items[idx];
      img.src = it.getAttribute('data-full'); img.alt = it.getAttribute('data-alt') || '';
      cap.textContent = it.getAttribute('data-caption') || '';
    }
    items.forEach(function (it, i) {
      it.addEventListener('click', function () { opener = it; show(i); dlg.showModal(); });
    });
    $('[data-lb-prev]', dlg).addEventListener('click', function () { show(idx - 1); });
    $('[data-lb-next]', dlg).addEventListener('click', function () { show(idx + 1); });
    $('[data-lb-close]', dlg).addEventListener('click', function () { dlg.close(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') show(idx - 1);
      if (e.key === 'ArrowRight') show(idx + 1);
    });
    dlg.addEventListener('close', function () { img.removeAttribute('src'); if (opener) opener.focus(); });
  }

  function init() { initNav(); initYear(); initReveal(); initSlider(); initFilter(); initForms(); initLightbox(); initTourMap(); }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', init); else init();
})();
