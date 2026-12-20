/* Aim Keys — cinematic deep-emerald forest with golden light rays (#bg).
   Layered silhouette trees, drifting canopy leaves, sun shafts, and golden dust. */
(function () {
  'use strict';
  var c = document.getElementById('bg');
  if (!c) return;
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ctx = c.getContext('2d');
  var W = 0, H = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
  var trees = [], leaves = [], dust = [], rays = [];
  var running = true, t = 0, last = performance.now();
  var isHome = !!document.querySelector('.hero');

  function resize() {
    W = window.innerWidth; H = window.innerHeight;
    c.width = Math.floor(W * dpr); c.height = Math.floor(H * dpr);
    c.style.width = W + 'px'; c.style.height = H + 'px';
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    build();
  }

  function rnd(a, b) { return a + Math.random() * (b - a); }
  function pick(arr) { return arr[Math.floor(Math.random() * arr.length)]; }

  // Emerald + gold palette tuned to the theme
  var TRUNK = ['#0a2416', '#071d12', '#062016', '#0c2e1b'];
  var CANOPY = ['#0b4530', '#0f5237', '#0c3d29', '#125b3d', '#0a3523'];
  var GOLD = ['rgba(245,216,138,', 'rgba(214,174,85,', 'rgba(255,214,120,'];

  // --- trees: irregular trunk + stacked blobby canopy clumps ---
  function drawTree(x, baseY, h, w, sway, hue) {
    var i;
    var trunkW = w * 0.16;
    ctx.fillStyle = hue.trunk;
    ctx.beginPath();
    ctx.moveTo(x - trunkW, baseY);
    ctx.quadraticCurveTo(x + rnd(-trunkW, trunkW) * 0.3, baseY - h * 0.5, x + sway, baseY - h);
    ctx.quadraticCurveTo(x + rnd(0, trunkW), baseY - h * 0.5, x + trunkW, baseY);
    ctx.closePath();
    ctx.fill();
    // branches
    ctx.strokeStyle = hue.trunk;
    ctx.lineCap = 'round';
    for (i = 0; i < 3; i++) {
      var by = baseY - h * rnd(0.35, 0.8);
      var dx = rnd(-h * 0.28, h * 0.28);
      ctx.lineWidth = trunkW * rnd(0.4, 0.75);
      ctx.beginPath(); ctx.moveTo(x + sway * (1 - (baseY - by) / h), by);
      ctx.lineTo(x + dx, by - h * rnd(0.08, 0.2)); ctx.stroke();
    }
    // canopy clumps
    var cx = x, cy = baseY - h;
    for (i = 0; i < rnd(12, 20) | 0; i++) {
      var ox = cx + rnd(-h * 0.32, h * 0.32);
      var oy = cy + rnd(-h * 0.16, h * 0.34);
      var or = rnd(h * 0.11, h * 0.24);
      ctx.fillStyle = hue.canopy;
      ctx.beginPath();
      ctx.arc(ox, oy, or, 0, 6.283);
      ctx.fill();
    }
  }

  function build() {
    trees = []; leaves = []; rays = [];
    var dockY = H * (isHome ? 0.62 : 0.7);
    var n = Math.max(5, Math.floor(W / 130));
    for (var i = 0; i < n; i++) {
      var x = rnd(-W * 0.06, W * 1.06);
      var h = rnd(H * 0.32, H * 0.62);
      trees.push({
        x: x, baseY: dockY + rnd(-6, 40), h: h, w: h * rnd(0.5, 0.9),
        sway: rnd(-h * 0.05, h * 0.05), ph: Math.random() * 6.283,
        far: Math.random() > 0.5,
        hue: { trunk: pick(TRUNK), canopy: pick(CANOPY) }
      });
      // foreground tall tree for parallax depth
      if (i % 3 === 0) {
        trees.push({
          x: rnd(W * 0.1, W * 0.9), baseY: H, h: H * rnd(0.72, 0.95), w: H * rnd(0.3, 0.42),
          sway: 0, ph: Math.random() * 6.283, far: false,
          hue: { trunk: pick(TRUNK), canopy: pick(CANOPY) }
        });
      }
    }
    // light rays (golden shafts)
    var rn = reduced ? 3 : 6;
    for (var r = 0; r < rn; r++) {
      rays.push({ x: rnd(W * 0.1, W * 0.9), w: rnd(40, 130), a: rnd(0.05, 0.16), sp: rnd(0.0002, 0.0008), ph: Math.random() * 6.283 });
    }
    // leaves
    var ln = reduced ? 16 : Math.min(90, Math.max(28, Math.floor(W / 18)));
    if (!leaves.length) {
      for (var l = 0; l < ln; l++) {
        leaves.push({ x: rnd(0, W), y: rnd(0, H), s: rnd(2, 5), vy: rnd(0.2, 0.8), vx: rnd(-0.4, 0.4), ph: Math.random() * 6.283, col: pick(CANOPY) });
      }
    }
    // dust
    var dn = Math.min(isHome ? 60 : 28, Math.max(18, Math.floor(W / 20)));
    if (!dust.length) {
      for (var d = 0; d < dn; d++) {
        dust.push({ x: Math.random() * W, y: Math.random() * H, r: Math.random() * 1.6 + 0.4, s: Math.random() * 0.35 + 0.08, o: Math.random() * 0.4 + 0.15, ph: Math.random() * 6.283 });
      }
    }
  }

  function frame(now) {
    if (!running) return;
    var dt = Math.min((now - last) / 1000, 0.05); last = now;
    t += dt;
    ctx.clearRect(0, 0, W, H);

    // sky glow
    var g = ctx.createRadialGradient(W / 2, H * 0.2, 0, W / 2, H * 0.2, Math.max(W, H));
    g.addColorStop(0, 'rgba(38,116,71,0.20)');
    g.addColorStop(0.5, 'rgba(6,26,18,0.10)');
    g.addColorStop(1, 'rgba(3,11,7,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);

    // golden light rays
    for (var i = 0; i < rays.length; i++) {
      var ry = rays[i];
      var tw = 0.5 + 0.5 * Math.sin(t * 2 + ry.ph);
      var rg = ctx.createLinearGradient(ry.x, 0, ry.x + ry.w * 0.25, H);
      rg.addColorStop(0, 'rgba(245,216,138,' + (ry.a * tw).toFixed(3) + ')');
      rg.addColorStop(0.5, 'rgba(245,216,138,' + (ry.a * tw * 0.4).toFixed(3) + ')');
      rg.addColorStop(1, 'rgba(245,216,138,0)');
      ctx.fillStyle = rg;
      ctx.save();
      ctx.translate(ry.x, 0);
      ctx.rotate(-0.35 + Math.sin(t * 0.4 + ry.ph) * 0.06);
      ctx.beginPath();
      ctx.moveTo(-ry.w * 0.3, -20);
      ctx.lineTo(ry.w * 0.5, -20);
      ctx.lineTo(ry.w * 1.6, H * 1.2);
      ctx.lineTo(-ry.w * 0.9, H * 1.2);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }

    // far trees first
    var far = trees.filter(function (T) { return T.far; });
    var near = trees.filter(function (T) { return !T.far; });
    far.forEach(function (T) { drawTree(T.x, T.baseY, T.h, T.w, T.sway + Math.sin(t * 0.5 + T.ph) * T.h * 0.02, T.hue); });
    // mist band
    var mg = ctx.createLinearGradient(0, H * 0.55, 0, H);
    mg.addColorStop(0, 'rgba(6,26,18,0)');
    mg.addColorStop(1, 'rgba(157,181,166,0.06)');
    ctx.fillStyle = mg; ctx.fillRect(0, H * 0.55, W, H * 0.45);
    near.forEach(function (T) { drawTree(T.x, T.baseY, T.h, T.w, T.sway + Math.sin(t * 0.7 + T.ph) * T.h * 0.03, T.hue); });

    // drifting leaves
    for (var l = 0; l < leaves.length; l++) {
      var L = leaves[l];
      L.y += L.vy * dt * 14; L.x += (L.vx + Math.sin(t * 0.8 + L.ph) * 0.3) * dt * 14;
      L.rot = (L.rot || 0) + dt * 0.6;
      if (L.y > H + 20 || L.x < -20 || L.x > W + 20) { L.y = -20; L.x = rnd(0, W); }
      ctx.save(); ctx.translate(L.x, L.y); ctx.rotate(L.rot);
      ctx.fillStyle = L.col; ctx.globalAlpha = 0.7;
      ctx.beginPath(); ctx.ellipse(0, 0, L.s, L.s * 0.5, 0, 0, 6.283); ctx.fill();
      ctx.restore();
    }

    // golden dust motes
    for (var d = 0; d < dust.length; d++) {
      var p = dust[d];
      p.y -= p.s; p.x += Math.sin(t * 0.6 + p.ph) * 0.12;
      if (p.y < -4) { p.y = H + 4; p.x = Math.random() * W; }
      var tw2 = 0.6 + 0.4 * Math.sin(t * 1.4 + p.ph);
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.283);
      ctx.fillStyle = 'rgba(230,197,110,' + (p.o * tw2).toFixed(3) + ')'; ctx.fill();
    }

    requestAnimationFrame(frame);
  }

  if (reduced) {
    var g2 = ctx.createRadialGradient(W / 2, H * 0.2, 0, W / 2, H * 0.2, H);
    g2.addColorStop(0, 'rgba(38,116,71,0.20)'); g2.addColorStop(1, 'rgba(3,11,7,0)');
    ctx.fillStyle = g2; ctx.fillRect(0, 0, W, H);
    trees.forEach(function (T) { drawTree(T.x, T.baseY, T.h, T.w, T.sway, T.hue); });
  } else {
    window.addEventListener('resize', resize);
  }

  document.addEventListener('visibilitychange', function () {
    if (document.hidden) { running = false; }
    else if (!running) { running = true; last = performance.now(); requestAnimationFrame(frame); }
  });

  resize();
  requestAnimationFrame(frame);
})();
