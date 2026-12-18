/* Aim Keys — Cinematic Grove theme: shared interactions. No dependencies. */
(function () {
  'use strict';
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  var revealEls = document.querySelectorAll('[data-reveal]');
  if ('IntersectionObserver' in window && !reduced) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('in'); });
  }

  var navLinks = Array.prototype.slice.call(document.querySelectorAll('.nav a.link[href^="#"]'));
  if (navLinks.length && 'IntersectionObserver' in window) {
    var sections = navLinks.map(function (a) { return document.querySelector(a.getAttribute('href')); }).filter(Boolean);
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        navLinks.forEach(function (a) { a.classList.toggle('active', a.getAttribute('href') === '#' + e.target.id); });
      });
    }, { rootMargin: '-40% 0px -55% 0px' });
    sections.forEach(function (s) { spy.observe(s); });
  }

  document.addEventListener('pointerdown', function (ev) {
    var btn = ev.target.closest('.btn');
    if (!btn || btn.disabled || reduced) return;
    var r = btn.getBoundingClientRect();
    var s = document.createElement('span');
    s.className = 'ripple';
    s.style.setProperty('--rx', ((ev.clientX - r.left) / r.width * 100) + '%');
    s.style.setProperty('--ry', ((ev.clientY - r.top) / r.height * 100) + '%');
    btn.appendChild(s);
    setTimeout(function () { s.remove(); }, 650);
  });

  var fine = window.matchMedia('(hover:hover) and (pointer:fine)').matches;
  if (fine && !reduced) {
    document.querySelectorAll('.glow-card').forEach(function (card) {
      card.addEventListener('pointermove', function (ev) {
        var r = card.getBoundingClientRect();
        card.style.setProperty('--mx', ((ev.clientX - r.left) / r.width * 100) + '%');
        card.style.setProperty('--my', ((ev.clientY - r.top) / r.height * 100) + '%');
        if (card.classList.contains('tilt')) {
          var rx = ((ev.clientY - r.top) / r.height - 0.5) * -4;
          var ry = ((ev.clientX - r.left) / r.width - 0.5) * 5;
          card.style.transform = 'perspective(900px) rotateX(' + rx.toFixed(2) + 'deg) rotateY(' + ry.toFixed(2) + 'deg)';
        }
      });
      card.addEventListener('pointerleave', function () {
        if (card.classList.contains('tilt')) card.style.transform = '';
      });
    });
  }

  document.addEventListener('pointerdown', function (ev) {
    if (reduced) return;
    if (ev.target.closest('a,button,input,textarea,select,label,.card,.nav')) return;
    var b = document.createElement('span');
    b.className = 'burst';
    b.style.left = ev.clientX + 'px';
    b.style.top = ev.clientY + 'px';
    document.body.appendChild(b);
    setTimeout(function () { b.remove(); }, 850);
  });

  window.akCountUp = function (el) {
    if (reduced) { el.textContent = el.getAttribute('data-count'); return; }
    var target = parseInt(el.getAttribute('data-count'), 10) || 0;
    var start = null, dur = 800;
    function step(ts) {
      if (!start) start = ts;
      var p = Math.min((ts - start) / dur, 1);
      el.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  };

  (function () {
    var nav = document.querySelector('.nav');
    if (!nav) return;
    var last = window.scrollY, ticking = false;
    function update() {
      ticking = false;
      var y = window.scrollY;
      var mobile = window.matchMedia('(max-width: 600px)').matches;
      if (mobile && y > 120 && y > last + 4) nav.classList.add('nav-hidden');
      else if (y < last - 4 || y <= 120) nav.classList.remove('nav-hidden');
      last = y;
    }
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; requestAnimationFrame(update); }
    }, { passive: true });
    window.addEventListener('resize', update);
  })();
})();
