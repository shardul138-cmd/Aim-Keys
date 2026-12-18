/* Aim Keys — ambient golden dust canvas (#bg). */
(function () {
  'use strict';
  var c = document.getElementById('bg');
  if (!c) return;
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ctx = c.getContext('2d');
  var W, H, ps = [], running = true;
  var isHome = !!document.querySelector('.hero');
  var N = Math.min(isHome ? 60 : 28, Math.max(18, Math.floor(window.innerWidth / (isHome ? 20 : 32))));
  function resize() { W = c.width = window.innerWidth; H = c.height = window.innerHeight; }
  resize();
  window.addEventListener('resize', resize);
  function seed() {
    ps = [];
    for (var i = 0; i < N; i++) {
      ps.push({ x: Math.random() * W, y: Math.random() * H, r: Math.random() * 1.6 + 0.4, s: Math.random() * 0.35 + 0.08, o: Math.random() * 0.4 + 0.15, ph: Math.random() * Math.PI * 2 });
    }
  }
  seed();
  var t = 0;
  function frame() {
    if (!running) return;
    t += 0.016;
    ctx.clearRect(0, 0, W, H);
    for (var i = 0; i < ps.length; i++) {
      var p = ps[i];
      p.y -= p.s;
      p.x += Math.sin(t * 0.6 + p.ph) * 0.12;
      if (p.y < -4) { p.y = H + 4; p.x = Math.random() * W; }
      var tw = 0.6 + 0.4 * Math.sin(t * 1.4 + p.ph);
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, 6.283);
      ctx.fillStyle = 'rgba(230,197,110,' + (p.o * tw).toFixed(3) + ')';
      ctx.fill();
    }
    requestAnimationFrame(frame);
  }
  if (reduced) {
    ctx.clearRect(0, 0, W, H);
    for (var i = 0; i < ps.length; i++) {
      var p = ps[i];
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.283);
      ctx.fillStyle = 'rgba(230,197,110,' + p.o + ')'; ctx.fill();
    }
    return;
  }
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) { running = false; }
    else if (!running) { running = true; requestAnimationFrame(frame); }
  });
  requestAnimationFrame(frame);
})();
