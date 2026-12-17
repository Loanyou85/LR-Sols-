/* LR Sols — scripts du site (sans dépendance) */
(function () {
  'use strict';
  var doc = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hdr = document.querySelector('.hdr');

  /* Hauteur de l'en-tête -> variable CSS (décalage des ancres, méga-menu) */
  function setHH() { if (hdr) doc.style.setProperty('--hh', hdr.offsetHeight + 'px'); }
  setHH();
  window.addEventListener('resize', setHH);

  /* ---------- Menu mobile (burger) ---------- */
  var burger = document.querySelector('.burger');
  var nav = document.getElementById('nav');
  function setNav(open) {
    if (!burger || !nav) return;
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    burger.setAttribute('aria-label', open ? 'Fermer le menu' : 'Ouvrir le menu');
    nav.classList.toggle('open', open);
  }
  if (burger) burger.addEventListener('click', function () { setNav(burger.getAttribute('aria-expanded') !== 'true'); });

  /* ---------- « Mes réalisations » : liste déroulante au clic / accordéon mobile ---------- */
  var megaBtn = document.querySelector('.mega-btn');
  var mega = document.getElementById('mega');
  function setMega(open, focusBtn) {
    if (!megaBtn || !mega) return;
    megaBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    mega.classList.toggle('open', open);
    if (open) mega.removeAttribute('inert'); else mega.setAttribute('inert', '');
    if (!open && focusBtn) megaBtn.focus();
  }
  if (megaBtn) {
    setMega(false);
    megaBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      setMega(megaBtn.getAttribute('aria-expanded') !== 'true');
    });
  }
  document.addEventListener('click', function (e) {
    if (mega && mega.classList.contains('open') && !mega.contains(e.target) && !megaBtn.contains(e.target)) {
      if (window.innerWidth >= 960) setMega(false);
    }
    if (nav && nav.classList.contains('open') && !hdr.contains(e.target)) setNav(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    if (document.querySelector('.lb.open')) return; // géré par la lightbox
    if (mega && mega.classList.contains('open')) { setMega(false, true); return; }
    if (nav && nav.classList.contains('open')) { setNav(false); burger.focus(); }
  });
  /* Fermer la bande quand le focus clavier quitte le menu */
  if (mega) mega.addEventListener('focusout', function (e) {
    if (window.innerWidth >= 960 && e.relatedTarget && !mega.contains(e.relatedTarget) && e.relatedTarget !== megaBtn) setMega(false);
  });
  /* Ancre sur la même page : refermer les menus */
  document.querySelectorAll('.nav a').forEach(function (a) { a.addEventListener('click', function () { setNav(false); setMega(false); }); });

  /* ---------- Apparitions au défilement ---------- */
  var reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduce) {
    var revealObs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); revealObs.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    reveals.forEach(function (el) { revealObs.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('in'); });
  }

  /* ---------- Hero : parallaxe (désactivée sur mobile) ---------- */
  var hero = document.querySelector('.hero');
  var heroBg = document.querySelector('.hero-bg');
  if (hero && heroBg && !reduce) {
    var mq = window.matchMedia('(min-width: 769px)');
    var ticking = false;
    var paint = function () {
      ticking = false;
      if (!mq.matches) { heroBg.style.transform = ''; return; }
      var y = window.scrollY || window.pageYOffset;
      if (y > hero.offsetHeight + 200) return;
      heroBg.style.transform = 'translate3d(0,' + (y * 0.45).toFixed(1) + 'px,0)';
    };
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(paint); } }, { passive: true });
    if (mq.addEventListener) mq.addEventListener('change', paint);
  }

  /* Animations du hero en pause quand il n'est plus à l'écran (économie batterie / GPU) */
  if (hero && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (en) { hero.classList.toggle('is-off', !en[0].isIntersecting); }).observe(hero);
  }

  /* ---------- Hero : sol de parquet 3D en CSS (si la photo est absente) ---------- */
  function plankTexture() {
    var c = document.createElement('canvas');
    var W = 480, H = 1600, cols = 6, pw = W / cols;
    c.width = W; c.height = H;
    var g = c.getContext('2d');
    var seed = 7;
    function rnd() { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }
    for (var i = 0; i < cols; i++) {
      var y = -rnd() * 900;
      while (y < H) {
        var len = 620 + rnd() * 520;
        var l = 64 + rnd() * 12, s = 40 + rnd() * 16, h = 30 + rnd() * 7;
        g.fillStyle = 'hsl(' + h + ',' + s + '%,' + l + '%)';
        g.fillRect(i * pw, y, pw, len);
        g.strokeStyle = 'hsla(' + (h - 4) + ',40%,' + (l - 18) + '%,0.22)';
        g.lineWidth = 1;
        for (var k = 0; k < 7; k++) {
          var x = i * pw + 6 + rnd() * (pw - 12);
          g.beginPath(); g.moveTo(x, y);
          g.bezierCurveTo(x + (rnd() - .5) * 10, y + len * .33, x + (rnd() - .5) * 10, y + len * .66, x + (rnd() - .5) * 6, y + len);
          g.stroke();
        }
        g.fillStyle = 'rgba(70,45,20,.55)';
        g.fillRect(i * pw, y, pw, 2);
        y += len;
      }
      g.fillStyle = 'rgba(70,45,20,.6)';
      g.fillRect(i * pw, 0, 1.5, H);
    }
    return c.toDataURL('image/jpeg', 0.85);
  }
  function buildFloor() {
    if (!heroBg || heroBg.querySelector('.room')) return;
    var f = document.createElement('div');
    f.className = 'room';
    f.innerHTML = '<div class="room-ceil"></div><div class="room-wall l"></div><div class="room-wall r"></div><div class="room-floor"></div><div class="room-glow"></div>';
    var tex = '';
    try { tex = plankTexture(); } catch (err) { /* canvas indisponible */ }
    f.querySelector('.room-floor').style.backgroundImage =
      'linear-gradient(to bottom, rgba(255,255,255,0) 0%, rgba(255,255,255,.12) 20%, rgba(243,246,250,.7) 55%, #F3F6FA 78%)' + (tex ? ', url(' + tex + ')' : ', none');
    var zoom = heroBg.querySelector('.hero-zoom');
    if (zoom) { zoom.innerHTML = ''; zoom.appendChild(f); } else heroBg.appendChild(f);
  }
  if (heroBg) {
    var heroImg = heroBg.querySelector('img');
    if (!heroImg || heroBg.getAttribute('data-mode') === '3d') buildFloor();
    else {
      heroImg.addEventListener('error', buildFloor);
      if (heroImg.complete && heroImg.naturalWidth === 0) buildFloor();
    }
  }

  /* ---------- Photo manquante -> cadre de remplacement lisible ---------- */
  function placeholder(img) {
    if (img.dataset.ph || img.closest('.hero-bg')) return;
    img.dataset.ph = '1';
    var d = document.createElement('div');
    d.className = 'img-ph';
    d.setAttribute('role', 'img');
    d.setAttribute('aria-label', img.alt || 'Photo');
    d.textContent = 'Photo à venir';
    img.replaceWith(d);
  }
  document.addEventListener('error', function (e) { if (e.target && e.target.tagName === 'IMG') placeholder(e.target); }, true);
  document.querySelectorAll('img').forEach(function (img) { if (img.complete && img.naturalWidth === 0 && img.getAttribute('src') && img.loading !== 'lazy') placeholder(img); });

  /* ---------- Lightbox ---------- */
  var lb, lbImg, lbCap, lbCount, group = [], idx = 0, lastFocus = null;
  function ensureLb() {
    if (lb) return;
    lb = document.createElement('div');
    lb.className = 'lb';
    lb.setAttribute('role', 'dialog');
    lb.setAttribute('aria-modal', 'true');
    lb.setAttribute('aria-label', 'Visionneuse de photos');
    var icon = function (d) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + d + '"/></svg>'; };
    lb.innerHTML = '<figure><img alt=""><figcaption><span class="lb-cap"></span><span class="lb-count"></span></figcaption></figure>' +
      '<button class="lb-btn lb-prev" type="button" aria-label="Photo précédente">' + icon('M15 5l-7 7 7 7') + '</button>' +
      '<button class="lb-btn lb-next" type="button" aria-label="Photo suivante">' + icon('M9 5l7 7-7 7') + '</button>' +
      '<button class="lb-btn lb-close" type="button" aria-label="Fermer la visionneuse">' + icon('M6 6l12 12M18 6L6 18') + '</button>';
    document.body.appendChild(lb);
    lbImg = lb.querySelector('img'); lbCap = lb.querySelector('.lb-cap'); lbCount = lb.querySelector('.lb-count');
    lb.querySelector('.lb-prev').addEventListener('click', function () { show(idx - 1); });
    lb.querySelector('.lb-next').addEventListener('click', function () { show(idx + 1); });
    lb.querySelector('.lb-close').addEventListener('click', closeLb);
    lb.addEventListener('click', function (e) { if (e.target === lb) closeLb(); });
    lb.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { e.preventDefault(); closeLb(); }
      else if (e.key === 'ArrowLeft') show(idx - 1);
      else if (e.key === 'ArrowRight') show(idx + 1);
      else if (e.key === 'Tab') { // garder le focus dans la visionneuse
        var f = lb.querySelectorAll('button'), first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
    var x0 = null;
    lb.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) { if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) show(idx + (dx < 0 ? 1 : -1)); x0 = null; });
  }
  function show(i) {
    idx = (i + group.length) % group.length;
    var a = group[idx], im = a.querySelector('img');
    lbImg.src = a.getAttribute('href');
    lbImg.alt = im ? im.alt : '';
    lbCap.textContent = im ? im.alt : '';
    lbCount.textContent = group.length > 1 ? '(' + (idx + 1) + ' / ' + group.length + ')' : '';
    var multi = group.length > 1;
    lb.querySelector('.lb-prev').hidden = !multi; lb.querySelector('.lb-next').hidden = !multi;
  }
  function closeLb() {
    lb.classList.remove('open');
    document.body.style.overflow = '';
    if (lastFocus) lastFocus.focus();
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-lb]');
    if (!a || a.querySelector('.img-ph')) return;
    e.preventDefault();
    ensureLb();
    group = Array.prototype.slice.call(document.querySelectorAll('a[data-lb="' + a.getAttribute('data-lb') + '"]')).filter(function (x) { return !x.querySelector('.img-ph'); });
    lastFocus = a;
    show(group.indexOf(a));
    lb.classList.add('open');
    document.body.style.overflow = 'hidden';
    lb.querySelector('.lb-close').focus();
  });

  /* ---------- Formulaire de contact (maquette : pas d'envoi réel) ---------- */
  var form = document.getElementById('devis');
  if (form) {
    var check = function (el) {
      var wrap = el.closest('.field') || el.closest('.consent');
      var ok = el.checkValidity();
      if (wrap) wrap.classList.toggle('err', !ok);
      el.setAttribute('aria-invalid', ok ? 'false' : 'true');
      return ok;
    };
    form.querySelectorAll('input,select,textarea').forEach(function (el) {
      el.addEventListener('blur', function () { if (el.value || el.type === 'checkbox') check(el); });
      el.addEventListener('input', function () { var w = el.closest('.field,.consent'); if (w && w.classList.contains('err')) check(el); });
    });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var firstBad = null;
      form.querySelectorAll('input,select,textarea').forEach(function (el) { if (!check(el) && !firstBad) firstBad = el; });
      var ok = document.getElementById('form-ok');
      if (firstBad) { firstBad.focus(); ok.classList.remove('show'); return; }
      ok.classList.add('show');
      ok.focus();
      form.reset();
    });
  }
})();
