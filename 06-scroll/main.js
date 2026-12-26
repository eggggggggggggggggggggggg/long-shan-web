/* 寶來有梅：整幅畫由這支程式即時畫出來。
   InkEngine 是筆、墨、紙；丟進 Web Worker 一格一格算，算好再貼回畫面。 */
function InkEngine() {
  'use strict';
  var S = 512, M = 511;
  var INK = [.105, .125, .135], FAR = [.30, .35, .365], GRN = [.33, .50, .435], QING = [.60, .705, .375],
      YEL = [.775, .70, .36], PAP = [.953, .957, .949], STEEL = [.50, .555, .57];

  function rng(a) {
    a = (a * 2654435761) >>> 0;
    return function () {
      a = a + 0x6D2B79F5 | 0;
      var t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  /* 可無縫接續的雜訊圖：雲（暈染）、毛（筆毛絲）、砂（紙紋） */
  function tex(seed, cells, gain) {
    var o = new Float32Array(S * S), amp = 1, lo = 9, hi = -9, x, y;
    cells.forEach(function (c) {
      var cx = c[0], cy = c[1], r = rng(seed + cx * 131 + cy * 17), g = new Float32Array(cx * cy);
      for (var i = 0; i < g.length; i++) g[i] = r();
      for (y = 0; y < S; y++) {
        var gy = y * cy / S, y0 = Math.floor(gy), fy = gy - y0, y1 = (y0 + 1) % cy; fy = fy * fy * (3 - 2 * fy);
        for (x = 0; x < S; x++) {
          var gx = x * cx / S, x0 = Math.floor(gx), fx = gx - x0, x1 = (x0 + 1) % cx; fx = fx * fx * (3 - 2 * fx);
          var p = g[y0 * cx + x0], q = g[y1 * cx + x0];
          p += (g[y0 * cx + x1] - p) * fx; q += (g[y1 * cx + x1] - q) * fx;
          o[y * S + x] += amp * (p + (q - p) * fy);
        }
      }
      amp *= gain;
    });
    for (x = 0; x < o.length; x++) { if (o[x] < lo) lo = o[x]; if (o[x] > hi) hi = o[x]; }
    for (x = 0; x < o.length; x++) o[x] = (o[x] - lo) / (hi - lo);
    return o;
  }
  var TF = tex(11, [[4, 4], [8, 8], [16, 16], [32, 32], [64, 64], [128, 128]], .56);
  var TB = tex(5, [[6, 128], [16, 256], [48, 512], [10, 40]], .85);
  var TG = tex(7, [[128, 128], [256, 256], [512, 512]], .95);
  function smp(T, x, y) {
    var xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi; xi &= M; yi &= M;
    var a = yi << 9, b = ((yi + 1) & M) << 9, x2 = (xi + 1) & M, p = T[a + xi], q = T[b + xi];
    p += (T[a + x2] - p) * fx; q += (T[b + x2] - q) * fx;
    return p + (q - p) * fy;
  }
  function ss(a, b, x) { x = (x - a) / (b - a); return x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x); }

  /* ── 紙：一格畫面的浮點緩衝 ── */
  function Sheet(ox, oy, w, h, k, live) {
    this.ox = ox; this.oy = oy; this.w = w; this.h = h; this.k = k;
    this.P = new Float32Array(w * h * 4);
    this.D = new Float32Array(w * h);
    this.live = live;
    if (live) { this.B = new Float32Array(w * h).fill(1e9); this.DB = new Float32Array(w * h); }
  }
  Sheet.prototype.hit = function (x0, y0, x1, y1) {
    var k = this.k;
    return (x1 - this.ox) * k > 0 && (y1 - this.oy) * k > 0 && (x0 - this.ox) * k < this.w && (y0 - this.oy) * k < this.h;
  };
  function put(C, i, c, a, b) {
    if (a <= .002) return; if (a > 1) a = 1;
    var P = C.P, j = i << 2, q = 1 - a;
    P[j] = P[j] * q + c[0] * a; P[j + 1] = P[j + 1] * q + c[1] * a; P[j + 2] = P[j + 2] * q + c[2] * a; P[j + 3] = P[j + 3] * q + a;
    if (C.live && b < C.B[i]) C.B[i] = b;
  }

  /* ── 一筆：沿路徑逐點算筆毛、乾濕、飛白 ──
     p: [x, y, 半寬, 出現順序] */
  function stroke(C, p, o) {
    var k = C.k, w = C.w, h = C.h, n = p.length, i, x, y, m0 = 0, x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, tot = 0;
    for (i = 0; i < n; i++) {
      if (p[i][2] > m0) m0 = p[i][2];
      if (p[i][0] < x0) x0 = p[i][0]; if (p[i][0] > x1) x1 = p[i][0];
      if (p[i][1] < y0) y0 = p[i][1]; if (p[i][1] > y1) y1 = p[i][1];
      if (i) tot += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    }
    m0 = m0 * 1.4 + 2;
    if (!C.hit(x0 - m0, y0 - m0, x1 + m0, y1 + m0)) return;
    var D = C.D, DB = C.DB, live = C.live, ox = C.ox, oy = C.oy, c0 = o.col || INK, A = o.a == null ? .85 : o.a,
        d0 = o.dry || 0, d1 = o.dry1 == null ? d0 : o.dry1, rough = o.rough == null ? .25 : o.rough, side = o.side || 0,
        pool = o.pool || 0, sd = ((o.seed || 1) * 37.77) % 509, sx = o.sx || .9, sy = o.sy || 3.2, taper = o.taper == null ? 2.2 : o.taper,
        bx0 = w, by0 = h, bx1 = -1, by1 = -1, arc = 0, minw = .55;
    for (i = 0; i < n - 1; i++) {
      var ax = (p[i][0] - ox) * k, ay = (p[i][1] - oy) * k, dx = (p[i + 1][0] - ox) * k - ax, dy = (p[i + 1][1] - oy) * k - ay,
          L2 = dx * dx + dy * dy, L = Math.sqrt(L2), l = L / k, wa = p[i][2] * k, wb = p[i + 1][2] * k,
          m = Math.max(wa, wb) * (1 + rough) + 2,
          X0 = Math.max(0, Math.floor(Math.min(ax, ax + dx) - m)), X1 = Math.min(w - 1, Math.ceil(Math.max(ax, ax + dx) + m)),
          Y0 = Math.max(0, Math.floor(Math.min(ay, ay + dy) - m)), Y1 = Math.min(h - 1, Math.ceil(Math.max(ay, ay + dy) + m));
      if (L < 1e-4) continue;
      if (X0 <= X1 && Y0 <= Y1) {
        if (X0 < bx0) bx0 = X0; if (X1 > bx1) bx1 = X1; if (Y0 < by0) by0 = Y0; if (Y1 > by1) by1 = Y1;
        var ba = p[i][3] || 0, bb = p[i + 1][3] || 0;
        for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) {
          var px = x + .5 - ax, py = y + .5 - ay, t = (px * dx + py * dy) / L2;
          t = t < 0 ? 0 : t > 1 ? 1 : t;
          var qx = px - dx * t, qy = py - dy * t, ds = Math.sqrt(qx * qx + qy * qy), hw = wa + (wb - wa) * t;
          if (ds > hw * (1 + rough) + 1.2) continue;
          var a = arc + l * t, cr = (dx * py - dy * px) / L, sg = cr < 0 ? -1 : 1, th = 1;
          if (hw < minw) { th = hw / minw; hw = minw; }
          var ed = hw * (1 + rough * 2 * (smp(TF, a * 1.9 + sd, sg * 60 + sd * 3) - .5)) - ds + .5;
          if (ed <= 0) continue; if (ed > 1) ed = 1;
          var vv = cr / hw, wx = x / k + ox, wy = y / k + oy, g = smp(TG, wx * 1.4, wy * 1.4);
          var dr = d0 + (d1 - d0) * (a / tot) + (o.lead ? .55 * Math.exp(-a / o.lead) : 0), q = 1;
          if (dr > 0) {
            q = (smp(TB, a * sx + sd, cr / k * sy + sd * 1.7) * .72 + g * .28 - dr) / .15 + .5;
            if (q <= 0) continue; if (q > 1) q = 1;
          }
          var tone = A * (.72 + .56 * smp(TF, a * .8 + sd * 2, vv * 9 + sd)) * (1 + side * vv);
          if (pool) { var e = Math.abs(vv); tone *= 1 - pool * .5 + pool * e * e * e * 1.2; }
          var v = ed * q * tone * th * (.86 + .28 * g), id = y * w + x;
          if (v > D[id]) { D[id] = v; if (live) DB[id] = ba + (bb - ba) * t + Math.abs(vv) * hw / k * taper; }
        }
      }
      arc += l;
    }
    for (y = by0; y <= by1; y++) for (x = bx0; x <= bx1; x++) {
      i = y * w + x;
      if (D[i] > 0) { put(C, i, c0, D[i], live ? DB[i] : 0); D[i] = 0; }
    }
  }

  /* 線：加一點手抖 */
  function ln(C, pts, hw, o) {
    o = o || {}; var out = [], sd = o.seed || (pts[0][0] * 7.3 + pts[0][1] * 3.1 + pts[pts.length - 1][0]), i, j, a = 0,
        wob = o.wob == null ? 1.1 : o.wob, vary = o.vary == null ? .45 : o.vary;
    var bb = [1e9, 1e9, -1e9, -1e9];
    pts.forEach(function (q) { bb[0] = Math.min(bb[0], q[0]); bb[1] = Math.min(bb[1], q[1]); bb[2] = Math.max(bb[2], q[0]); bb[3] = Math.max(bb[3], q[1]); });
    if (!C.hit(bb[0] - hw - 6, bb[1] - hw - 6, bb[2] + hw + 6, bb[3] + hw + 6)) return;
    for (i = 0; i < pts.length - 1; i++) {
      var x = pts[i][0], y = pts[i][1], dx = pts[i + 1][0] - x, dy = pts[i + 1][1] - y, L = Math.hypot(dx, dy), n = Math.max(1, Math.ceil(L / 9));
      for (j = i ? 1 : 0; j <= n; j++) {
        var t = j / n, aa = a + L * t, e = (smp(TF, aa * .8 + sd * 13, sd * 5) - .5) * 2 * wob,
            wd = hw * (1 + vary * 2 * (smp(TF, aa * 1.1 + sd, sd * 9 + 80) - .5));
        if (o.press) wd *= o.press(i + t, pts.length - 1);
        out.push([x + dx * t - dy / (L || 1) * e, y + dy * t + dx / (L || 1) * e, wd, o.b || 0]);
      }
      a += L;
    }
    stroke(C, out, { col: o.col, a: o.a == null ? .8 : o.a, dry: o.dry == null ? .3 : o.dry, dry1: o.dry1, seed: sd, rough: .3, sx: o.sx, sy: o.sy, side: o.side, taper: 0 });
  }
  function arcPts(x, y, rx, ry, a0, a1, n) {
    var r = []; n = n || 18;
    for (var i = 0; i <= n; i++) { var t = a0 + (a1 - a0) * i / n; r.push([x + Math.cos(t) * rx, y + Math.sin(t) * ry]); }
    return r;
  }
  var TAU = Math.PI * 2;

  /* 墨點：不規則、邊緣積墨、可暈 */
  function blob(C, x, y, rx, ry, o) {
    var R = Math.max(rx, ry) * 1.5 + 3, k = C.k; if (!C.hit(x - R, y - R, x + R, y + R)) return;
    var c = o.col || INK, rot = o.rot || 0, co = Math.cos(rot), si = Math.sin(rot), rough = o.rough == null ? .25 : o.rough, sd = o.seed || x + y,
        f = o.f == null ? 1 : o.f, pool = o.pool || 0, a0 = o.a, mr = Math.min(rx, ry), b = o.b || 0,
        X0 = Math.max(0, Math.floor((x - R - C.ox) * k)), X1 = Math.min(C.w - 1, Math.ceil((x + R - C.ox) * k)),
        Y0 = Math.max(0, Math.floor((y - R - C.oy) * k)), Y1 = Math.min(C.h - 1, Math.ceil((y + R - C.oy) * k));
    for (var j = Y0; j <= Y1; j++) for (var i = X0; i <= X1; i++) {
      var wx = (i + .5) / k + C.ox, wy = (j + .5) / k + C.oy, dx = wx - x, dy = wy - y,
          u = (dx * co + dy * si) / rx, v = (-dx * si + dy * co) / ry, q = Math.sqrt(u * u + v * v) + 1e-6;
      if (q > 1.6) continue;
      var r = 1 + rough * 2 * (smp(TF, u / q * 18 + sd * 7, v / q * 18 + sd * 3) - .5), d = (r - q) * mr;
      if (d <= -f * .5) continue;
      var a = a0 * ss(-f * .5, f, d);
      if (pool) a *= 1 - pool * .45 + pool * Math.exp(-Math.max(d, 0) / (mr * .16 + .8));
      a *= .8 + .4 * smp(TG, wx * 1.4, wy * 1.4);
      if (o.light) a *= 1 - o.light * ss(.55, 0, Math.hypot(u + .3, v + .35));
      put(C, j * C.w + i, c, a, b + q * mr * (o.grow || 0));
    }
  }
  /* 平塗一塊（凸多邊形），邊緣積墨，內部有水漬 */
  function poly(C, pts, o) {
    var k = C.k, x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, E = [], ar = 0, i, n = pts.length;
    for (i = 0; i < n; i++) {
      var p = pts[i], q = pts[(i + 1) % n]; ar += p[0] * q[1] - q[0] * p[1];
      x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]);
    }
    if (!C.hit(x0 - 6, y0 - 6, x1 + 6, y1 + 6)) return;
    for (i = 0; i < n; i++) {
      p = pts[i]; q = pts[(i + 1) % n]; var L = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, s = ar > 0 ? 1 : -1;
      E.push([-(q[1] - p[1]) / L * s, (q[0] - p[0]) / L * s, p[0], p[1]]);
    }
    var X0 = Math.max(0, Math.floor((x0 - 5 - C.ox) * k)), X1 = Math.min(C.w - 1, Math.ceil((x1 + 5 - C.ox) * k)),
        Y0 = Math.max(0, Math.floor((y0 - 5 - C.oy) * k)), Y1 = Math.min(C.h - 1, Math.ceil((y1 + 5 - C.oy) * k)),
        c = o.col || INK, f = o.f || 1.2, pool = o.pool == null ? .5 : o.pool, mot = o.mot == null ? .5 : o.mot, wob = o.wob == null ? 3 : o.wob;
    for (var j = Y0; j <= Y1; j++) for (i = X0; i <= X1; i++) {
      var wx = (i + .5) / k + C.ox, wy = (j + .5) / k + C.oy, d = 1e9;
      for (var e = 0; e < n; e++) { var z = (wx - E[e][2]) * E[e][0] + (wy - E[e][3]) * E[e][1]; if (z < d) d = z; }
      if (d < -4) continue;
      d += (smp(TF, wx * 1.6, wy * 1.6) - .5) * 2 * wob;
      if (d <= 0) continue;
      var a = o.a * ss(0, f, d) * (1 - pool * .4 + pool * Math.exp(-d / 3.5)) * (1 - mot * .5 + mot * smp(TF, wx * .9 + 90, wy * .9)) * (.82 + .36 * smp(TG, wx * 1.4, wy * 1.4));
      if (o.ramp) a *= 1 + o.ramp * ((wy - y0) / (y1 - y0) - .5) * 2;
      put(C, j * C.w + i, c, a, o.b || 0);
    }
  }

  /* 山：一層一層的淡墨，稜線積墨、往下化進霧裡 */
  function ridge(o, x) {
    var m = 0, i, P = o.peaks, sd = o.seed;
    for (i = 0; i < P.length; i++) { var d = 1 - Math.abs(x - P[i][0]) / P[i][2]; if (d > 0) { d = P[i][1] * (.35 * d + .65 * d * d * (3 - 2 * d)); m = m + d - m * d / (Math.max(m, d) + 1) * .9; } }
    var c = 1 - Math.abs(smp(TF, x * .95 + sd * 23, sd * 19 + 5) * 2 - 1);
    return o.y - m * (.74 + .52 * smp(TF, x * .62 + sd * 41, sd * 3)) - (smp(TF, x * .42 + sd * 57, sd * 31) - .5) * (o.amp || 60) - (c * c - .4) * (o.fine || 16) * 1.5 - (smp(TF, x * 3.6 + sd * 7, sd * 13 + 9) - .5) * (o.fine || 16) * .5;
  }
  function range(C, o) {
    if (!C.hit(o.x0, 0, o.x1, 1e6)) return;
    var k = C.k, w = C.w, h = C.h, c = o.col || FAR, fade = o.fade, X0 = Math.max(0, Math.floor((o.x0 - C.ox) * k)), X1 = Math.min(w - 1, Math.ceil((o.x1 - C.ox) * k)),
        sl = o.soft || 90, bot = o.bot || 1e6, sd = o.seed;
    for (var i = X0; i <= X1; i++) {
      var wx = (i + .5) / k + C.ox, r = ridge(o, wx), sp = Math.max(-.75, Math.min(.75, (ridge(o, wx + 16) - ridge(o, wx - 16)) / 32 * 1.1)),
          env = ss(o.x0, o.x0 + sl, wx) * ss(o.x1, o.x1 - sl, wx); if (env <= 0) continue;
      var f = .7 + 14 * Math.pow(smp(TF, wx * .8 + sd * 40, 200), 4) * (o.wet || 1),
          Y0 = Math.max(0, Math.floor((r - f - C.oy) * k)), Y1 = Math.min(h - 1, Math.ceil((Math.min(r + fade * 4.2, bot) - C.oy) * k));
      for (var j = Y0; j <= Y1; j++) {
        var wy = (j + .5) / k + C.oy, d = wy - r, u = d / fade, e = env * ss(-f, f, d), fx = wx - Math.max(d, 0) * sp * 1.15;
        if (o.under) put(C, j * w + i, PAP, o.under * e * Math.exp(-u * u * .22), 0);
        var fo = smp(TF, fx * .85 + sd * 90, d * .16 + sd * 11), fd = smp(TF, fx * .85 + 7 + sd * 90, d * .16 + sd * 11), lit = Math.max(-1, Math.min(1, (fo - fd) * 9)),
            a = o.ink * e * (Math.exp(-u * 1.1) * (.8 + .62 * lit * ss(6, 40, d)) + .5 * Math.exp(-Math.max(d, 0) / 5));
        if (u > .1) { var mm = smp(TF, wx * .3 + sd * 90, wy * .58 + sd * 11); a *= 1 - Math.min(u, 1) * .9 * ss(.62, .38, mm); }
        if (o.tex && d > 0) {
          var n = smp(TF, fx * 2.6 + sd * 21, d * .55 + sd * 77), z = 1 - Math.abs(n * 2 - 1); z = z * z * z; z *= z;
          a += o.tex * env * z * Math.exp(-u * 1.5) * ss(0, 10, d) * ss(.3, .6, smp(TG, wx * .9, wy * .9) * .5 + smp(TF, wx * 2, wy * 2) * .5);
        }
        put(C, j * w + i, c, a * (.74 + .34 * smp(TG, wx * 1.1, wy * 1.1) + .24 * smp(TF, wx * 1.3 + 40, wy * 1.3)), 0);
      }
    }
    if (o.dots) {
      var R = rng(sd * 991), st = o.dstep || 7;
      for (var x = o.x0 + sl * .5; x < o.x1 - sl * .5; x += st) for (var q = 0; q < o.dots; q++) {
        var xx = x + R() * st * 2, dd = Math.pow(R(), 2) * (o.dd || 70), sz = 1.3 + R() * 2.1, al = .22 + R() * .42, cc = R() < .22 ? GRN : INK, ro = (R() - .5) * .4;
        if (smp(TF, xx * 1.5 + sd * 9, dd * 1.2 + 40) > .56) continue;
        var yy = ridge(o, xx) + dd - 1; if (yy > bot) continue;
        blob(C, xx, yy, sz * 1.7, sz * .8, { a: al * (o.da || 1) * (1 - dd / (o.dd || 70) * .5), col: cc, rot: ro, seed: xx, f: 1, rough: .3 });
      }
    }
  }
  /* 大片水墨（雨、霧、潑墨） */
  function cloud(C, r, o) {
    if (!C.hit(r.x, r.y, r.x + r.w, r.y + r.h)) return;
    var k = C.k, X0 = Math.max(0, Math.floor((r.x - C.ox) * k)), X1 = Math.min(C.w - 1, Math.ceil((r.x + r.w - C.ox) * k)),
        Y0 = Math.max(0, Math.floor((r.y - C.oy) * k)), Y1 = Math.min(C.h - 1, Math.ceil((r.y + r.h - C.oy) * k)), c = o.col || INK, sk = o.skew || 0;
    for (var j = Y0; j <= Y1; j++) for (var i = X0; i <= X1; i++) {
      var wx = (i + .5) / k + C.ox, wy = (j + .5) / k + C.oy, u = (wx - r.x) / r.w, v = (wy - r.y) / r.h,
          n = smp(TF, (wx + wy * sk) * (o.fx || .5) + o.seed * 31, wy * (o.fy || .5) + o.seed * 57),
          e = Math.min(ss(0, .22, u), ss(1, .78, u)) * (o.top ? 1 : ss(0, .25, v)) * ss(1, .62, v + (n - .5) * .5),
          a = o.a * e * (.35 + .65 * ss(.25, .75, n));
      if (o.rain) { var b = smp(TB, wy * .25 + o.seed, (wx + wy * sk) * 1.1); a *= .55 + .9 * ss(.3, .8, b); }
      put(C, j * C.w + i, c, a * (.8 + .4 * smp(TG, wx * 1.3, wy * 1.3)), 0);
    }
  }

  /* ── 梅花、葉、果 ── */
  function flower(C, f) {
    var x = f.x, y = f.y, R = f.r, Rm = R * 1.35 + 2, k = C.k; if (!C.hit(x - Rm, y - Rm, x + Rm, y + Rm)) return;
    var r = rng(f.seed), b0 = f.b || 0, i, j, e, tilt = f.tilt, co = Math.cos(f.rot), si = Math.sin(f.rot), pt = [], back = f.kind === 2;
    var a0 = r() * TAU;
    for (e = 0; e < 5; e++) pt.push({ a: a0 + e * TAU / 5 + (r() - .5) * .34, d: .5 + r() * .1, l: .43 + r() * .11, w: .43 + r() * .12, s: r() * 400, o: r() });
    pt.sort(function (p, q) { return p.o - q.o; });
    pt.forEach(function (p) { p.c = Math.cos(p.a); p.n = Math.sin(p.a); });
    var X0 = Math.max(0, Math.floor((x - Rm - C.ox) * k)), X1 = Math.min(C.w - 1, Math.ceil((x + Rm - C.ox) * k)),
        Y0 = Math.max(0, Math.floor((y - Rm - C.oy) * k)), Y1 = Math.min(C.h - 1, Math.ceil((y + Rm - C.oy) * k)), wash = f.wash;
    for (j = Y0; j <= Y1; j++) for (i = X0; i <= X1; i++) {
      var wx = (i + .5) / k + C.ox, wy = (j + .5) / k + C.oy, dx = wx - x, dy = wy - y,
          u = (dx * co + dy * si) / R, v = (-dx * si + dy * co) / (R * tilt), id = j * C.w + i, bq = b0 + Math.sqrt(dx * dx + dy * dy) * 2.4;
      for (e = 4; e >= 0; e--) {
        var p = pt[e], pu = u * p.c + v * p.n - p.d, pv = (-u * p.n + v * p.c), q = Math.sqrt(pu * pu / (p.l * p.l) + pv * pv / (p.w * p.w)) + 1e-6;
        if (q > 1.35) continue;
        var nz = smp(TF, pu / q * 40 + p.s, pv / q * 40 + p.s * 2), d = (1 + (nz - .5) * .42 - q) * p.w * R * (.5 + tilt * .5);
        if (d < -1.2) continue;
        var cov = ss(-.6, .5, d), nn = smp(TF, wx * 3 + p.s, wy * 3), rad = Math.sqrt(u * u + v * v);
        if (wash) {
          put(C, id, PAP, cov * .75, bq);
          put(C, id, FAR, cov * (.1 + .3 * Math.exp(-Math.max(d, 0) / 1.3) + .16 * ss(.5, 0, rad)) * (.5 + .8 * nn), bq);
        } else {
          put(C, id, PAP, cov * .97, bq);
          put(C, id, FAR, cov * (.03 + .2 * ss(.5, .05, rad) + (back ? .1 : 0)) * (.5 + nn), bq);
          var lw = (.1 + 1.15 * smp(TF, pu / q * 26 + p.s * 3, pv / q * 26 + 50)) * Math.max(.7, R / 20), la = ss(lw + .5, lw - .35, Math.abs(d - lw * .4));
          put(C, id, INK, la * f.ink * (.3 + .7 * ss(.3, .62, nn)), bq);
        }
        if (cov > .6) break;
      }
    }
    var late = b0 + R * 2.6;
    if (back) {
      for (e = 0; e < 5; e++) { var a = a0 + (e + .5) * TAU / 5; blob(C, x + Math.cos(a) * R * .16, y + Math.sin(a) * R * .16 * tilt, R * .15, R * .1, { a: .8, col: GRN, rot: a, seed: f.seed + e, b: late }); }
      return;
    }
    var n = 9 + Math.floor(r() * 6);
    for (e = 0; e < n; e++) {
      var an = e * TAU / n + r() * .5, L = R * (.3 + r() * .3), ex = Math.cos(an) * L, ey = Math.sin(an) * L * tilt,
          tx = x + ex * co - ey * si, ty = y + ex * si + ey * co;
      if (!wash) stroke(C, [[x + (tx - x) * .15, y + (ty - y) * .15, .32, late], [tx, ty, .42, late + 6]], { a: .6, seed: e, rough: .1, taper: 0 });
      blob(C, tx, ty, R * .045 + .4, R * .04 + .35, { a: .9, col: r() < .22 ? YEL : INK, seed: e, f: .7, b: late + 8 });
    }
    blob(C, x, y, R * .09, R * .08, { a: .75, col: GRN, seed: 3, b: late });
  }
  /* 花苞：圓頭加萼 */
  function budd(C, f) {
    var a = f.rot, R = f.r, cx = f.x + Math.cos(a) * R * .7, cy = f.y + Math.sin(a) * R * .7, b = f.b || 0;
    blob(C, cx, cy, R * .82, R * .74, { a: .97, col: PAP, rot: a, seed: f.seed, rough: .14, f: .7, b: b, grow: 1 });
    blob(C, cx, cy, R * .82, R * .74, { a: .13, col: FAR, rot: a, seed: f.seed, rough: .14, pool: .9, b: b, grow: 1 });
    ln(C, arcPts(cx, cy, R * .82, R * .75, a - 2.3, a + 1.9, 14), Math.max(.55, R * .06), { a: .85, b: b + 6, wob: .8, dry: .2, seed: f.seed });
    ln(C, arcPts(cx + Math.cos(a + 1.5) * R * .35, cy + Math.sin(a + 1.5) * R * .35, R * .62, R * .62, a - 2.2, a - .4, 8), Math.max(.4, R * .04), { a: .55, b: b + 8, wob: .4, dry: .25, seed: f.seed + 2 });
    for (var i = -1; i <= 1; i++) blob(C, f.x + Math.cos(a + i * .9) * R * .16, f.y + Math.sin(a + i * .9) * R * .16, R * .34, R * .17, { a: .85, col: i ? GRN : INK, rot: a + i * .75, seed: f.seed + i, b: b + 4 });
  }
  function leaf(C, f) {
    var n = 10, L = f.r, p = [], v = [], a = f.rot, x = f.x, y = f.y, b = f.b || 0;
    for (var i = 0; i <= n; i++) {
      var t = i / n; p.push([x, y, L * .24 * Math.pow(Math.sin(Math.PI * Math.pow(t, .72)), .9) + .25, b + t * L]); v.push([x, y, .5 * (1 - t) + .25, b + t * L + 8]);
      a += f.bend / n; x += Math.cos(a) * L / n; y += Math.sin(a) * L / n;
    }
    stroke(C, p, { col: f.col || GRN, a: f.a || .62, dry: .16, dry1: .42, seed: f.seed, rough: .14, side: f.bend > 0 ? .35 : -.35, sx: 1.4, sy: 2.4, taper: 0 });
    stroke(C, v, { a: .6, dry: .2, seed: f.seed + 1, taper: 0 });
  }
  function plum(C, f) {
    var R = f.r, b = f.b || 0, c = f.col || QING, x = f.x, y = f.y;
    blob(C, x, y, R, R * .95, { a: .9, col: PAP, seed: f.seed, rough: .09, f: .8, b: b, grow: 1 });
    blob(C, x, y, R, R * .95, { a: .74, col: c, seed: f.seed, rough: .09, pool: .5, light: .8, b: b, grow: 1 });
    blob(C, x + R * .32, y + R * .36, R * .55, R * .45, { a: .3, col: GRN, seed: f.seed + 4, f: R * .5, rot: .7, b: b + 5 });
    ln(C, arcPts(x, y, R * 1.01, R * .97, f.seed % 6, f.seed % 6 + 4.7, 16), Math.max(.5, R * .055), { a: .72, b: b + 8, wob: .8, dry: .3, seed: f.seed });
    ln(C, arcPts(x - R * .7, y - R * .1, R * .8, R * .9, -.75, .75, 7), Math.max(.4, R * .035), { a: .45, b: b + 9, wob: .3, seed: f.seed + 1 });
    if (f.stem !== 0) ln(C, [[x, y - R * .9], [x + (f.sx || 0), y - R * .9 - (f.stem || R * .6)]], .9, { a: .85, b: b, wob: .4 });
  }

  /* 停在枝上的綠繡眼。x, y 是腳踩的地方，d 是臉朝哪邊（-1 左 1 右） */
  function bird(C, x, y, s, d) {
    function P(a) { return a.map(function (e) { return [x + d * e[0] * s, y - e[1] * s].concat(e.length > 2 ? [e[2] * s] : []); }); }
    function S(a, o) { stroke(C, spline(P(a), 2.4 * s), o); }
    function L(a, w, o) { ln(C, spline(P(a.map(function (e) { return [e[0], e[1], 1]; })), 3 * s).map(function (e) { return [e[0], e[1]]; }), w * s, o); }
    function B(u, v, a, b, o) { var p = P([[u, v]])[0]; blob(C, p[0], p[1], a * s, b * s, o); }
    var body = [[-14, 7, 3.4], [-9, 11, 7], [-2, 15.5, 10.4], [5, 20.8, 10.6], [10.5, 26.6, 9], [13.6, 31, 8.2], [15.4, 32.6, 6.8]], OL = [.42, .515, .36];
    [[-4.5, 4], [2.5, 3]].forEach(function (e, i) { L([[e[0], 9], [e[0] + .8, e[1]], [e[0] + 1.6, -.6]], .62, { a: .85, dry: .1, wob: .3, seed: 4 + i }); L([[e[0] - 1.6, -1.4], [e[0] + 1.4, .2], [e[0] + 4.6, -1.6]], .55, { a: .85, dry: .1, wob: .3, seed: 8 + i }); });
    S([[-10, 9.5, 3.4], [-20, 3, 2.7], [-31, -5.4, 3]], { col: PAP, a: .96, rough: .05, taper: 0 }); S([[-10, 9.5, 3], [-20, 3, 2.3], [-31, -5.4, 2.6]], { col: OL, a: .8, rough: .16, dry: .24, dry1: .5, seed: 5, taper: 0 });
    L([[-12, 10.4], [-21, 4.4], [-31, -3.2]], .5, { a: .8, dry: .3, wob: .4, seed: 6 }); L([[-12, 6.2], [-21, .6], [-31.4, -7.8]], .62, { a: .85, dry: .25, wob: .4, seed: 7 });
    S(body, { col: PAP, a: .98, rough: .05, taper: 0 }); S(body, { col: OL, a: .72, rough: .08, seed: 11, side: -.3 * d, taper: 0 });
    S([[-8, 6.6, 3.8], [0, 9, 6], [7.5, 14, 6.8], [13, 20.4, 5.2]], { col: PAP, a: .8, rough: .2, seed: 3, taper: 0 }); S([[-8, 6, 2], [1, 6.4, 2.8], [9, 11, 2.6]], { col: FAR, a: .2, rough: .35, seed: 9, dry: .2, taper: 0 });
    B(15.6, 25, 4.8, 3.8, { a: .62, col: YEL, seed: 2, f: 3.4 * s, rot: -.8 * d }); B(-10, 6.4, 3, 1.8, { a: .4, col: YEL, seed: 6, f: 2 * s });
    // 翅膀
    S([[6, 21, 3], [0, 17.2, 5.8], [-9, 11.6, 4.4], [-19, 5, 2.2], [-24, 1.6, .7]], { col: OL, a: .92, rough: .1, seed: 21, side: -.4 * d, dry: .1, dry1: .3, taper: 0 });
    L([[5.6, 16.8], [0, 11.8], [-9, 7.4], [-23, 1.2]], .62, { a: .9, dry: .18, wob: .4, seed: 12 });
    [[[1, 17.4], [-7, 12], [-20, 4.6]], [[2.4, 14.8], [-5, 10], [-18, 3.8]], [[-1, 20.6], [-8, 15.4], [-16, 8.4]]].forEach(function (e, i) { L(e, .75, { a: .85, dry: .2, dry1: .55, wob: .4, seed: 15 + i }); });
    [[3.8, 20.2], [.2, 21], [1.8, 17.2]].forEach(function (e, i) { L([[e[0], e[1]], [e[0] - 2.4, e[1] - 1.5]], .45, { a: .55, wob: .2, seed: 30 + i }); });
    // 勾邊：背、胸腹
    L([[21.4, 34.8], [18, 38.6], [13.2, 39.6], [7.8, 37], [1.8, 31.8], [-4.2, 26], [-10.2, 19], [-15.8, 10.6]], .6, { a: .88, dry: .3, wob: .5, seed: 40 });
    L([[21.8, 29.6], [20.8, 24.4], [17.4, 17], [11.6, 10], [4, 5.4], [-6, 3.8], [-13, 5]], .5, { a: .7, dry: .36, wob: .6, seed: 41 });
    // 眼圈、眼、嘴
    B(17, 33, 3.5, 3.3, { a: 1, col: PAP, rough: .06, f: .8, seed: 1 }); B(17.3, 33, 1.95, 1.95, { a: .98, rough: .05, f: .7, seed: 1 }); B(17.9, 33.8, .6, .55, { a: .95, col: PAP, rough: .05, f: .4, seed: 1 });
    S([[21, 32.4, 1.7], [25.4, 31.6, 1.1], [29.6, 30, .3]], { a: .95, rough: .05, seed: 51, taper: 0 });
  }

  /* ── 枝：生長 ── */
  function spline(P, step) {
    var out = [], i, n = P.length;
    for (i = 0; i < n - 1; i++) {
      var a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(n - 1, i + 2)], L = Math.hypot(c[0] - b[0], c[1] - b[1]), m = Math.max(1, Math.round(L / step));
      for (var j = 0; j < m; j++) {
        var t = j / m, t2 = t * t, t3 = t2 * t, r = [];
        for (var q = 0; q < 2; q++) r.push(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t2 + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t3));
        r.push(b[2] + (c[2] - b[2]) * t); out.push(r);
      }
    }
    out.push(P[n - 1].slice(0, 3)); return out;
  }
  function build(sp) {
    var G = { wood: [], bloom: [], moss: [] }, R = rng(sp.seed || 5), keep = sp.keep, H = sp.H, W = sp.W, vert = sp.vert, z = sp.z || 1;
    function prog(p) { return vert ? p[1] : W - p[0]; }
    function free(x, y, m) {
      if (y < 26 * z || y > H - (vert ? 10 : 66) || x < 6 || x > W - 6) return false;
      for (var i = 0; i < keep.length; i++) { var q = keep[i]; if (x > q.x - m && x < q.x + q.w + m && y > q.y - m && y < q.y + q.h + m) return false; }
      return true;
    }
    function season(s) {
      var T = sp.season, i = 0; while (i < T.length - 1 && T[i + 1][0] <= s) i++;
      var a = T[i], b = T[Math.min(i + 1, T.length - 1)], t = b[0] > a[0] ? Math.min(1, Math.max(0, (s - a[0]) / (b[0] - a[0]))) : 0;
      return [1, 2, 3, 4].map(function (q) { return a[q] + (b[q] - a[q]) * t; });
    }
    function dress(x, y, ang, b, big) { // 這個節點上長什麼
      if (!vert && y < 24) return;
      var pr = prog([x, y]), s = season(pr), u = R(), g = (vert ? .82 : 1) * z, sz; if (s[0] > .3) u /= .55 + .75 * ss(.3, .62, smp(TF, pr * .5, y * .5 + 77));
      if (u < s[0]) {
        var n = R() < .3 ? 2 : 1;
        for (var i = 0; i < n; i++) {
          var a = ang + (R() - .5) * 2.6; sz = (11 + R() * R() * 15 + (big || 0)) * g;
          var fx = x + Math.cos(a) * sz * .75, fy = y + Math.sin(a) * sz * .75; if (!free(fx, fy, sz * .8)) continue;
          if (R() < .27) G.bloom.push({ t: 'b', x: x, y: y, r: sz * .46, rot: a, seed: 1 + R() * 9999, b: b + 20 });
          else G.bloom.push({ t: 'f', x: fx, y: fy, r: sz, rot: R() * TAU, tilt: .62 + R() * .38, kind: R() < .16 ? 2 : 0, wash: R() < .22, ink: .55 + R() * .45, seed: 1 + R() * 9999, b: b + 36 + R() * 40 });
        }
      } else if (u < s[0] + s[1]) {
        for (i = 0; i < 2; i++) { a = ang + (i ? .75 : -.7) + (R() - .5) * .6; sz = (24 + R() * 20) * g; if (free(x + Math.cos(a) * sz * 1.05, y + Math.sin(a) * sz * 1.05, 10 * g) && free(x + Math.cos(a) * sz * .55, y + Math.sin(a) * sz * .55, 10 * g)) G.bloom.push({ t: 'l', x: x, y: y, r: sz, rot: a, bend: (R() - .5) * 1.1, seed: 1 + R() * 999, b: b + 24, a: .5 + R() * .25 }); }
      }
      if (R() < s[2]) { sz = (10 + R() * 5) * g; var py = y + sz * 1.7; if (free(x, py, sz)) G.bloom.push({ t: 'p', x: x + (R() - .5) * 6, y: py, r: sz, stem: sz * .7, seed: 1 + R() * 999, b: b + 40, col: R() < s[3] ? YEL : QING }); }
    }
    function twig(x, y, ang, len, w, dep, b, aim) {
      var p = [[x, y, w, b]], st = 7 * z, n = Math.max(3, Math.round(len / st)), kink = 3 + R() * 5 | 0, nodes = [], sd = R() * 999, target = ang;
      for (var i = 1; i <= n; i++) {
        if (aim) { target = Math.atan2(aim[1] - y, aim[0] - x); ang += (target - ang) * .35; }
        else { ang += (R() - .5) * .12; if (--kink <= 0) { ang += (R() < .5 ? -1 : 1) * (.22 + R() * .38); kink = 5 + R() * 7 | 0; nodes.push(i); } ang += (target - ang) * .08; }
        var nx = x + Math.cos(ang) * st, ny = y + Math.sin(ang) * st;
        if (!aim && !free(nx, ny, 9 * z)) { ang += (R() < .5 ? .9 : -.9); nx = x + Math.cos(ang) * st; ny = y + Math.sin(ang) * st; if (!free(nx, ny, 9 * z)) break; }
        x = nx; y = ny; var t = i / n; p.push([x, y, w * (1 - .68 * t), b + i * st * .9]);
        if (aim && Math.hypot(aim[0] - x, aim[1] - y) < st) break;
      }
      if (p.length < 3) return;
      for (i = 0; i < p.length; i++) p[i][2] = w * (1 - .74 * i / (p.length - 1));
      G.wood.push({ p: p, seed: sd, w: w, twig: 1 });
      if (aim) return;
      nodes.forEach(function (i) {
        if (!p[i]) return; var q = p[i], a = Math.atan2(q[1] - p[i - 1][1], q[0] - p[i - 1][0]);
        if (dep > 0 && R() < .8) { var s = R() < .5 ? -1 : 1; twig(q[0], q[1], a + s * (.55 + R() * .6), len * (.3 + R() * .35), q[2] * .66, dep - 1, q[3]); }
        dress(q[0], q[1], a + (R() < .5 ? -1.3 : 1.3), q[3]);
      });
      var e = p[p.length - 1]; dress(e[0], e[1], ang, e[3]);
    }
    sp.trunks.forEach(function (T, ti) {
      var P = spline(T.pts, 6 * z), i, m = -1e9, arc = 0, sd = 3 + ti * 17;
      for (i = 0; i < P.length; i++) { // 老幹的彎折與節瘤
        var w = P[i][2]; if (i) arc += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
        var e = (smp(TF, arc * .9 / z + sd * 50, sd * 20) - .5) * Math.min(w, 26 * z) * 1.5, q = P[Math.min(i + 1, P.length - 1)], o = P[Math.max(i - 1, 0)], L = Math.hypot(q[0] - o[0], q[1] - o[1]) || 1;
        P[i].nx = -(q[1] - o[1]) / L; P[i].ny = (q[0] - o[0]) / L; P[i].e = e;
      }
      arc = 0;
      for (i = 0; i < P.length; i++) {
        P[i][0] += P[i].nx * P[i].e; P[i][1] += P[i].ny * P[i].e;
        if (i) arc += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
        P[i][2] *= .84 + .42 * smp(TF, arc * 1.5 / z + sd * 9, sd * 33);
        m = Math.max(m, prog(P[i])); P[i][3] = T.arc ? prog(P[0]) + arc * T.arc : m + arc * (vert ? .003 : .008); // 弧長只用來排先後，乘太大的話越到卷尾枝條越晚出現
        if (!vert) P[i][3] -= 170 * ss(1950, 1300, P[i][3]);
      }
      G.wood.push({ p: P, seed: sd, w: 99, trunk: 1, brk: T.brk });
      if (T.bare) return;
      var gap = 40 * z, up = 1;
      for (i = 8; i < P.length - 3; i++) {
        gap -= 6 * z; if (gap > 0) continue;
        up = -up; var c = P[i], dir = Math.atan2(P[i + 2][1] - P[i - 2][1], P[i + 2][0] - P[i - 2][0]), sg = up * (vert ? 1 : 1), a = dir + sg * (.75 + R() * .5);
        var len = (90 + R() * 150) * z * (T.len || 1), wd = Math.min(c[2] * .3, 5.4 * z) + 1.3;
        twig(c[0] + Math.cos(a) * c[2] * .5, c[1] + Math.sin(a) * c[2] * .5, a, len, wd, 2, c[3] + 10); gap = (48 + R() * 74) * z / (T.dens || 1);
        if (c[2] > 9 * z && R() < .5) dress(c[0] + Math.cos(a) * c[2], c[1] + Math.sin(a) * c[2], a, c[3] + 20, 3);
      }
      var E = P[P.length - 1]; if (!T.brk) dress(E[0], E[1], dir || 0, E[3]);
    });
    sp.buds.forEach(function (q) { // 可以點的花苞：從最近的老枝拉一根小枝過去
      var best = null, bd = 1e9; G.wood.forEach(function (g) { if (g.aim || (g.twig && g.w < 3.2 * z)) return; g.p.forEach(function (c, i) { if (i < 2) return; var d = Math.hypot(c[0] - q.x, c[1] - q.y) * (g.trunk ? 1 : 1.15); if (d < bd) { bd = d; best = c; } }); });
      if (!best) return; var a = Math.atan2(q.y - best[1], q.x - best[0]);
      if (bd > 14) twig(best[0], best[1], a + (R() < .5 ? .7 : -.7), bd * 1.5, Math.min(best[2] * .6, 4.2 * z), 0, best[3] + 6, [q.x, q.y]);
      q.b = best[3] + bd * .9 + 30; q.rot = a;
      G.bloom = G.bloom.filter(function (f) { return Math.hypot(f.x - q.x, f.y - q.y) > 44 * z; });
    });
    if (sp.perch) { // 鳥停的小枝。放在最後才長，前面的枝條不會因為日期不同而變樣
      var q = sp.perch, m = vert ? 1 : -1, o = null, bd = 1e9, p;
      G.wood.forEach(function (g) { if (g.trunk) g.p.forEach(function (c) { var e = Math.hypot((c[0] - q.x + m * 100 * z) * (vert ? .15 : 1), c[1] - q.y + (vert ? 46 + (q.x - c[0]) * .14 : 64)); if (e < bd) { bd = e; o = c; } }); });
      var dx = q.x - o[0], dy = q.y - o[1];
      p = spline([[o[0], o[1], 5 * z], [o[0] + dx * .16, o[1] + dy * .44, 4.4 * z], [o[0] + dx * .31, o[1] + dy * .5, 4 * z], [o[0] + dx * .5, o[1] + dy * .88, 3.6 * z], [o[0] + dx * .7, o[1] + dy * .84, 3.3 * z], [q.x - m * 14 * z, q.y - z, 3 * z], [q.x + m * 15 * z, q.y + z, 2.3 * z], [q.x + m * 46 * z, q.y - 10 * z, z]], 7 * z);
      var n = p.length, gr = Math.min(6 * z, 150 / n); p.forEach(function (c, i) { c[3] = o[3] + i * gr; }); q.b = o[3] + n * gr + 50;
      G.wood.push({ p: p, seed: 78, w: 5 * z, twig: 1 });
      for (var i = 9; i < n - 12; i += 4 + R() * 7 | 0) dress(p[i][0], p[i][1], (R() < .7 ? -1.6 : 1.6) + (R() - .5) * 1.6, p[i][3]);
      G.bloom = G.bloom.filter(function (f) { return Math.hypot((f.x - q.x) * .8, f.y - q.y + 24 * z) > 46 * z; });
    }
    G.bloom = G.bloom.filter(function (f) { // 花、葉、果子貼到字的拿掉（far 是要留的距離）。長完才拿，枝條不會跟著變樣
      for (var i = 0, n = f.t === 'l' ? 5 : 0; i <= n; i++) {
        var t = n && i / n, a = f.rot + f.bend * t / 2, x = f.x + (n && Math.cos(a) * f.r * t), y = f.y + (n && Math.sin(a) * f.r * t), r = n ? f.r * .24 * Math.sin(Math.PI * t) : f.r;
        if (keep.some(function (q) { return q.far && Math.hypot(Math.max(q.x - x, 0, x - q.x - q.w), Math.max(q.y - y, 0, y - q.y - q.h)) < r + q.far; })) return false;
      }
      return true;
    });
    return G;
  }
  function wood(C, g) {
    var p = g.p, sd = g.seed;
    if (g.twig) {
      stroke(C, p, { a: .9, dry: .12, dry1: .42, seed: sd, rough: .35, side: .15 });
      return;
    }
    var i, n = p.length, q, r = rng(sd * 77);
    // 淡墨打底、乾筆皴擦、兩邊勾勒
    stroke(C, p.map(function (c) { return [c[0], c[1], c[2] * .97, c[3]]; }), { col: PAP, a: .9, seed: sd, rough: .3, taper: 4.5 });
    stroke(C, p, { col: FAR, a: .46, seed: sd, rough: .3, side: .6, pool: .5, taper: 4.5 });
    for (i = 0; i < n; i += 46) { // 每段重新蘸墨
      q = p.slice(Math.max(0, i - 9), i + 52); if (q.length < 3) continue;
      stroke(C, q, { a: .9, dry: .4 + r() * .1, dry1: .7, seed: sd + i, rough: .34, side: .55, sx: .5, sy: 1.7, taper: 4.5, lead: i ? 22 : 0 });
    }
    function off(k1, wd, al, dr, s2) {
      for (var i = 0; i < n; i += 30) {
        var q = [], m = Math.min(n - 1, i + 24 + r() * 16);
        for (var j = i; j <= m; j++) { var a = p[Math.max(0, j - 1)], b = p[Math.min(n - 1, j + 1)], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, t = (j - i) / (m - i), c = p[j], kk = c[2] * k1 * (.94 + .16 * smp(TF, j * 9 + s2, 7)); q.push([c[0] - (b[1] - a[1]) / L * kk, c[1] + (b[0] - a[0]) / L * kk, (wd + c[2] * .055) * (.35 + Math.sin(Math.PI * t) * .9), c[3] + c[2] * 4.2]); }
        stroke(C, q, { a: al, dry: dr, dry1: dr + .18, seed: s2 + i, rough: .4, taper: .5 });
      }
    }
    off(.93, 1.1, .95, .2, sd + 300); off(-.93, .8, .8, .3, sd + 500);
    for (i = 6; i < n - 6; i++) { // 樹皮：短鉤、瘤、苔點
      var c = p[i], big = c[2]; if (big < 6) continue;
      var a = Math.atan2(p[i + 2][1] - p[i - 2][1], p[i + 2][0] - p[i - 2][0]), nx = -Math.sin(a), ny = Math.cos(a);
      if (r() < .34) {
        var v = (r() * 1.7 - .85) * big, l = big * (.35 + r() * .8), x = c[0] + nx * v, y = c[1] + ny * v, cv = (r() - .5) * big * .5;
        stroke(C, [[x, y, .5, c[3] + big], [x + Math.cos(a) * l * .5 + nx * cv, y + Math.sin(a) * l * .5 + ny * cv, .7 + big * .035, c[3] + big + 6], [x + Math.cos(a) * l, y + Math.sin(a) * l, .4, c[3] + big + 12]], { a: .75, dry: .25, dry1: .5, seed: i + sd, taper: 0 });
      }
      if (big > 13 && r() < .018) {
        var kx = c[0] + nx * big * .15, ky = c[1] + ny * big * .15, kr = big * (.26 + r() * .16);
        blob(C, kx, ky, kr * .62, kr * .4, { a: .85, rot: a, seed: i, f: 3, b: c[3] + big });
        for (var o = 1; o < 3; o++) ln(C, arcPts(kx, ky, kr * (.6 + o * .4), kr * (.38 + o * .3), r() * 6, 4 + r() * 6, 14), .9 + big * .02, { a: .7, dry: .4, b: c[3] + big, seed: i + o });
      }
      if (r() < .1) {
        var sgn = r() < .72 ? -1 : 1, dy = ny * sgn < 0 ? sgn : -sgn, m = 1 + r() * 3 | 0;
        for (o = 0; o < m; o++) blob(C, c[0] + nx * dy * big * (.9 + r() * .25) + (r() - .5) * 14, c[1] + ny * dy * big * (.9 + r() * .25) + (r() - .5) * 6, 1.6 + r() * 2.6, 1.2 + r() * 1.7, { a: .9, col: r() < .3 ? GRN : INK, rot: r() * 3, seed: i + o, b: c[3] + big + 10, f: 1.3 });
      }
    }
    if (g.brk) { // 斷口
      var E = p[n - 1], F = p[n - 6], A = Math.atan2(E[1] - F[1], E[0] - F[0]);
      for (i = 0; i < 15; i++) { v = (i / 14 * 2 - 1) * E[2] * .92; l = E[2] * (.4 + r() * 1.5); x = E[0] - Math.sin(A) * v - Math.cos(A) * E[2] * .8; y = E[1] + Math.cos(A) * v - Math.sin(A) * E[2] * .8; var aa = A + (r() - .5) * .35; stroke(C, [[x, y, E[2] * .1, E[3]], [x + Math.cos(aa) * (l + E[2] * .8), y + Math.sin(aa) * (l + E[2] * .8), .4, E[3] + 30]], { a: .92, dry: .2, dry1: .5, seed: i * 7 + sd, taper: 0 }); }
    }
  }

  /* ── 景物 ── 每個畫在一個矩形 r 裡，q 是這個矩形的比例尺 */
  var SC = {};
  SC.hills = function (C, r) {
    var x = r.x, w = r.w, b = r.y + r.h, h = r.h;
    range(C, { x0: x, x1: x + w, y: b - h * .3, peaks: [[x + w * .24, h * .5, w * .3], [x + w * .56, h * .3, w * .26], [x + w * .84, h * .46, w * .22]], seed: 3, amp: h * .3, fine: 14, ink: .22, fade: h * .3, soft: w * .2, wet: 2 });
    range(C, { x0: x, x1: x + w, y: b - h * .08, peaks: [[x + w * .1, h * .4, w * .24], [x + w * .42, h * .42, w * .24], [x + w * .72, h * .22, w * .25]], seed: 8, amp: h * .26, fine: 20, ink: .32, fade: h * .24, soft: w * .18, tex: .2, wet: 1, under: .8, dots: 2, dstep: 9, da: .5, dd: 40 });
  };
  function pole(C, x, y, h, o) { // 水泥電線桿
    o = o || {}; var w = h * .013 + .8, d = o.d || 1;
    poly(C, [[x - w * .7, y - h], [x + w * .7, y - h], [x + w * 1.2, y], [x - w * 1.2, y]], { a: .3 * d, col: FAR, wob: .4 });
    ln(C, [[x - w * .8, y - h], [x - w * 1.3, y]], .8, { a: .8 * d }); ln(C, [[x + w * .8, y - h], [x + w * 1.3, y]], 1.2, { a: .85 * d });
    [.045, .13].forEach(function (t, i) { var l = h * (i ? .075 : .095), yy = y - h + h * t; ln(C, [[x - l, yy + 1], [x + l, yy - 1]], 1.7, { a: .9 * d }); [-1, -.45, .45, 1].forEach(function (e) { blob(C, x + l * e, yy - 4.5, 1.7, 3, { a: .85 * d, seed: x + e }); }); });
    if (o.tr) { var tx = x + w * 1.6 + h * .03, ty = y - h * .74, tw = h * .026, th = h * .085; poly(C, [[tx - tw, ty], [tx + tw, ty], [tx + tw, ty + th], [tx - tw, ty + th]], { a: .5, col: STEEL, wob: 1 }); ln(C, [[tx - tw, ty], [tx + tw, ty], [tx + tw, ty + th], [tx - tw, ty + th], [tx - tw, ty]], 1, { a: .85 }); ln(C, [[tx, ty], [tx - 2, y - h + h * .13]], .7, { a: .7 }); }
    return [x, y - h + h * .045 - 6, h * .095];
  }
  function wire(C, a, b, sag, al) {
    [-1, -.45, 1].forEach(function (e, j) { var p = []; for (var i = 0; i <= 16; i++) { var t = i / 16; p.push([a[0] + a[2] * e + (b[0] + b[2] * e - a[0] - a[2] * e) * t, a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t) * (1 + j * .12)]); } ln(C, p, .62, { a: al || .62, dry: .36, wob: .6, vary: .3 }); });
  }
  /* 台20線：路面、波形護欄、反光鏡、電線桿、山壁 */
  SC.road = function (C, r) {
    var q = r.h / 300, x = r.x, w = r.w, y = r.y, h = r.h, i, t, R = rng(41);
    function ry(t) { var c = Math.max(0, 1 - t / .2); return y + h * (.60 + .16 * Math.sin(t * 3.0 + .35) - .1 * t + .62 * c * c); }
    function rw(t) { return h * (.03 + .2 * Math.pow(1 - t, 1.15)); }
    range(C, { x0: x - 30, x1: x + w + 20, y: y + h * .52, peaks: [[x + w * .16, h * .55, w * .26], [x + w * .74, h * .3, w * .3]], seed: 21, amp: h * .3, fine: 22, ink: .3, fade: h * .28, soft: w * .16, tex: .24, dots: 3, dstep: 7, da: .75, dd: 60 * q, wet: 1.2 });
    var up = [], lo = [], md = [], n = 40;
    for (i = 0; i <= n; i++) { t = i / n; var xx = x + w * (1 - t); up.push([xx, ry(t)]); lo.push([xx, ry(t) + rw(t)]); md.push([xx, ry(t) + rw(t) * .5, rw(t) * .52]); }
    stroke(C, md, { col: PAP, a: .96, rough: .05, taper: 0 }); stroke(C, md, { col: FAR, a: .2, rough: .06, seed: 9, dry: .18, dry1: .3, sx: .4, sy: 1.1, taper: 0 });
    ln(C, up, 1.1 * q, { a: .6, dry: .4 });
    for (i = 1; i < n - 1; i += 3) ln(C, [[md[i][0], md[i][1]], [md[i + 1][0] - 4, md[i + 1][1]]], 1.5 * q, { col: PAP, a: .95, dry: .1 });
    truck(C, x + w * .74, ry(.26) + rw(.26) * .5, .62 * q);
    // 護欄：三道橫線加立柱
    var ht = 27 * q;
    for (i = 0; i < n; i++) if (i % 2 === 0) { t = i / n; var s = .3 + .85 * (1 - t), gx = lo[i][0], gy = lo[i][1]; poly(C, [[gx - 2.2 * s, gy - ht * s], [gx + 2.2 * s, gy - ht * s], [gx + 2.2 * s, gy + 9 * s], [gx - 2.2 * s, gy + 9 * s]], { a: .55, col: STEEL, wob: .5 }); ln(C, [[gx + 2.4 * s, gy - ht * s], [gx + 2.4 * s, gy + 9 * s]], 1.1 * q, { a: .85 }); }
    var rail = lo.map(function (p, i) { var s = .3 + .85 * (1 - i / n); return [p[0], p[1] - ht * s * .68, 7.4 * q * s]; });
    stroke(C, rail, { col: PAP, a: .97, rough: .04, taper: 0 }); stroke(C, rail, { col: STEEL, a: .34, rough: .05, dry: .1, seed: 4, taper: 0 });
    [-1, -.1, 1].forEach(function (e, j) { ln(C, rail.map(function (p) { return [p[0], p[1] + p[2] * e]; }), (j === 1 ? .8 : 1.35) * q, { a: j === 1 ? .55 : .9, dry: .3, wob: .7 }); });
    // 路外側的草
    for (i = 0; i < 520; i++) { t = R(); if (smp(TF, t * 420, 60) < .4) continue; gx = x + w * (1 - t); gy = ry(t) + rw(t) + (3 + R() * 24) * q; var gl = (6 + R() * 13) * q, ga = -1.57 + (R() - .5) * 1.1; stroke(C, [[gx, gy, .9 * q], [gx + Math.cos(ga) * gl, gy + Math.sin(ga) * gl, .3]], { a: .3 + R() * .45, col: R() < .4 ? GRN : INK, dry: .15, dry1: .4, seed: i, taper: 0 }); }
    // 反光鏡
    var mt = .37, mx = x + w * (1 - mt), my = ry(mt) - 2, mh = 104 * q, mr = 17 * q;
    ln(C, [[mx, my], [mx, my - mh]], 2.1 * q, { a: .9, dry: .15 }); blob(C, mx - 3 * q, my - mh - mr * .5, mr, mr * 1.02, { a: 1, col: PAP, rough: .02 }); blob(C, mx - 3 * q, my - mh - mr * .5, mr, mr * 1.02, { a: .36, col: STEEL, rough: .03, pool: .8, light: .9 });
    ln(C, arcPts(mx - 3 * q, my - mh - mr * .5, mr, mr * 1.02, .4, .4 + TAU, 30), 2 * q, { a: .92, dry: .1, wob: .5 }); ln(C, arcPts(mx - 3 * q, my - mh - mr * .35, mr * .6, mr * .35, 3.5, 5.7, 8), 1, { a: .5 });
    // 電線桿由近到遠
    var ps = [[.45, 236], [.68, 166], [.85, 112]].map(function (e, i) { return pole(C, x + w * (1 - e[0]), ry(e[0]) - 3, e[1] * q, { tr: i === 0, d: 1 - i * .14 }); });
    wire(C, ps[0], ps[1], 26 * q); wire(C, ps[1], ps[2], 18 * q, .5); 
  };
  /* 空的小貨車 */
  function truck(C, x, y, s) {
    function P(a) { return a.map(function (e) { return [x + e[0] * s, y + e[1] * s]; }); }
    poly(C, P([[-92, -88], [-52, -88], [-40, -12], [-104, -12], [-102, -50]]), { a: .97, col: PAP, wob: .3 });
    poly(C, P([[-92, -88], [-46, -88], [-40, -10], [-106, -10], [-104, -46]]), { a: .62, col: GRN, wob: .8 });
    poly(C, P([[-88, -80], [-62, -80], [-60, -52], [-98, -52]]), { a: .9, col: PAP, wob: .3 });
    poly(C, P([[-38, -44], [92, -44], [92, -14], [-38, -14]]), { a: .97, col: PAP, wob: .3 }); poly(C, P([[-38, -44], [92, -44], [92, -14], [-38, -14]]), { a: .5, col: GRN, wob: .8 });
    ln(C, P([[-92, -88], [-46, -88], [-40, -12], [-106, -12], [-104, -46], [-92, -88]]), 1.3, { a: .92, dry: .15, wob: .5 }); ln(C, P([[-88, -80], [-62, -80], [-60, -52], [-98, -52], [-88, -80]]), .9, { a: .8, wob: .4 });
    ln(C, P([[-38, -44], [92, -44], [92, -13], [-38, -13]]), 1.3, { a: .92, dry: .15, wob: .5 }); ln(C, P([[-38, -30], [92, -30]]), .8, { a: .6 });
    [-76, 58].forEach(function (e) { blob(C, x + e * s, y - 6 * s, 15 * s, 15 * s, { a: .95, rough: .06, f: .8 }); blob(C, x + e * s, y - 6 * s, 6 * s, 6 * s, { a: .8, col: PAP, rough: .1 }); });
  }
  /* 塑膠醃梅桶 */
  function barrel(C, x, y, rw, h, col, o) {
    o = o || {}; var e = rw * .26, big = rw > 26, l = big ? 1.6 : .95, rb = rw * .9;
    var body = [[x - rw, y - h], [x + rw, y - h], [x + rb, y - e * .4], [x + rb * .6, y + e * .62], [x - rb * .6, y + e * .62], [x - rb, y - e * .4]];
    poly(C, body, { a: .97, col: PAP, wob: .3 }); blob(C, x, y - h, rw, e, { a: .97, col: PAP, rough: .01 });
    poly(C, body, { a: .58, col: col, wob: big ? 2 : .6, mot: .7 }); poly(C, [[x + rw * .35, y - h], [x + rw, y - h], [x + rb, y - e * .4], [x + rb * .42, y + e * .7]], { a: .3, wob: 3, col: INK, f: big ? 16 : 3, pool: 0 });
    if (big) poly(C, [[x - rw * .74, y - h + e], [x - rw * .5, y - h + e * 1.3], [x - rb * .5, y - 2], [x - rb * .72, y - 6]], { a: .5, col: PAP, wob: 4, f: 6, pool: 0 });
    ln(C, [[x - rw, y - h], [x - rb, y - e * .3]], l, { a: .9, dry: .22 }); ln(C, [[x + rw, y - h], [x + rb, y - e * .3]], l * 1.3, { a: .92, dry: .2 });
    ln(C, arcPts(x, y - e * .3, rb, e, 0, Math.PI, 18), l * 1.1, { a: .9, dry: .2 });
    if (big) [.2, .27, .66].forEach(function (t, i) { ln(C, arcPts(x, y - h + h * t, rw * (1.02 - .1 * t), e, .02, Math.PI - .02, 18), i === 1 ? 1.1 : 1.7, { a: .75, dry: .34 }); });
    if (o.open) { blob(C, x, y - h, rw * .95, e * .92, { a: .5, col: INK, rough: .02, f: 3 }); o.open(x, y - h, rw, e); ln(C, arcPts(x, y - h, rw, e, 0, TAU, 30), l * 1.1, { a: .92, dry: .16 }); ln(C, arcPts(x, y - h, rw * .92, e * .86, .4, 5.6, 26), l * .6, { a: .6 }); }
    else { blob(C, x, y - h - (big ? 5 : 0), rw * 1.05, e * 1.05, { a: .97, col: PAP, rough: .01 }); blob(C, x, y - h - (big ? 5 : 0), rw * 1.05, e * 1.05, { a: .34, col: col, rough: .02, pool: .6 }); ln(C, arcPts(x, y - h - (big ? 5 : 0), rw * 1.05, e * 1.05, 0, TAU, 30), l * 1.1, { a: .92, dry: .16 }); if (big) { ln(C, arcPts(x, y - h + 4, rw * 1.05, e * 1.05, .03, Math.PI - .03, 20), l, { a: .85, dry: .2 }); ln(C, arcPts(x, y - h - 6, rw * .72, e * .68, .2, 5.9, 26), l * .5, { a: .5 }); } }
  }
  function stone(C, x, y, rx, ry, s) { blob(C, x, y, rx, ry, { a: .98, col: PAP, seed: s, rough: .22 }); blob(C, x, y, rx, ry, { a: .42, col: FAR, seed: s, rough: .22, pool: .7, light: .6 }); blob(C, x + rx * .25, y + ry * .4, rx * .6, ry * .4, { a: .4, seed: s + 2, f: ry * .5 }); ln(C, arcPts(x, y, rx, ry, 2.6, 6.6, 18), 1.4, { a: .88, dry: .28, wob: 2.4, seed: s }); ln(C, arcPts(x, y, rx * .98, ry, .5, 2.4, 12), 1.8, { a: .8, dry: .35, wob: 2, seed: s + 1 }); }
  function floor(C, r, a) { ln(C, [[r.x + r.w * .03, r.y + r.h * .93], [r.x + r.w * .97, r.y + r.h * .92]], 1.6, { a: a || .5, dry: .45, wob: 3 }); blob(C, r.x + r.w * .5, r.y + r.h * .955, r.w * .42, r.h * .045, { a: .2, col: FAR, f: 14, rough: .3 }); }
  SC.jar = function (C, r) { // 脆梅：玻璃罐
    var q = r.h / 260, y = r.y + r.h * .93, R = rng(5); floor(C, r);
    [[.27, .8], [.72, .84], [.5, 1]].forEach(function (e, n) {
      var x = r.x + r.w * e[0], s = e[1] * q, w = 58 * s, h = 150 * s, yy = y + (n === 2 ? 9 : -4) * q, i;
      var body = [[x - w, yy - h + 14 * s], [x - w + 9 * s, yy - h], [x + w - 9 * s, yy - h], [x + w, yy - h + 14 * s], [x + w, yy - 8 * s], [x + w - 9 * s, yy], [x - w + 9 * s, yy], [x - w, yy - 8 * s]];
      poly(C, body, { a: .97, col: PAP, wob: .3 }); poly(C, body, { a: .2, col: QING, wob: 1 });
      for (i = 0; i < 34; i++) { var row = i / 5 | 0, px = x + ((i % 5) - 2 + (row % 2 ? .3 : -.2)) * 21.5 * s + (R() - .5) * 6 * s, py = yy - 14 * s - row * 18 * s + (R() - .5) * 6 * s; if (Math.abs(px - x) < w - 9 * s && py > yy - h + 20 * s) plum(C, { x: px, y: py, r: (11 + R() * 2) * s, stem: 0, seed: 3 + R() * 99, col: QING }); }
      var lw = w * .84, ly = yy - h - 27 * s, tie = yy - h - 5 * s, KR = [.60, .545, .45], cap = [[x - lw * .8, ly + 5 * s], [x - lw * .45, ly - 3 * s], [x + lw * .4, ly - 4 * s], [x + lw * .82, ly + 4 * s], [x + lw * .98, tie], [x - lw * .98, tie]], hem = [[x - lw * .96, tie], [x + lw * .96, tie], [x + lw * 1.13, tie + 21 * s], [x + lw * .5, tie + 26 * s], [x - lw * .5, tie + 26 * s], [x - lw * 1.13, tie + 21 * s]];
      poly(C, hem, { a: .98, col: PAP, wob: .3 }); poly(C, hem, { a: .5, col: KR, wob: 1.6, mot: .9 }); poly(C, cap, { a: .98, col: PAP, wob: .3 }); poly(C, cap, { a: .56, col: KR, wob: 1.4, mot: .9 });
      for (i = -5; i <= 5; i++) { ln(C, [[x + i * lw * .19, tie + 1], [x + i * lw * (.215 + R() * .02), tie + (13 + R() * 10) * s]], .8, { a: .3 + R() * .3, dry: .3, wob: .6 }); if (i % 2) ln(C, [[x + i * lw * .185, tie - 2 * s], [x + i * lw * .15, ly + (3 + R() * 9) * s]], .7, { a: .3 + R() * .25, dry: .35, wob: .7 }); }
      ln(C, cap.concat([cap[0]]), 1.3 * s, { a: .88, dry: .2, wob: .8 }); ln(C, [hem[0], hem[5]], 1.2 * s, { a: .88, dry: .18 }); ln(C, [hem[1], hem[2]], 1.4 * s, { a: .9, dry: .18 }); ln(C, [hem[5], [x - lw * .8, tie + 25 * s], [x - lw * .45, tie + 22 * s], [x - lw * .1, tie + 27 * s], [x + lw * .35, tie + 23 * s], [x + lw * .75, tie + 27 * s], hem[2]], 1.2 * s, { a: .85, dry: .22, wob: .8 });
      [0, 3.4].forEach(function (e) { ln(C, [[x - lw * .98, tie - e * s], [x, tie + (2.5 - e) * s], [x + lw * .98, tie - e * s]], 1.1 * s, { a: .85, dry: .1, wob: .4 }); });
      ln(C, body.concat([body[0]]), 1.6 * s, { a: .9, dry: .2, wob: .9 });
      poly(C, [[x - w * .72, yy - h * .66], [x + w * .5, yy - h * .66], [x + w * .5, yy - h * .24], [x - w * .72, yy - h * .24]], { a: .93, col: PAP, wob: .6 }); ln(C, [[x - w * .72, yy - h * .66], [x + w * .5, yy - h * .66], [x + w * .5, yy - h * .24], [x - w * .72, yy - h * .24], [x - w * .72, yy - h * .66]], .9 * s, { a: .7, wob: .5 });
      ln(C, [[x + w * .8, yy - h + 24 * s], [x + w * .8, yy - 26 * s]], 2.4 * s, { a: .9, col: PAP, dry: .3 });
    });
  };
  SC.barrel = function (C, r) { // 紫蘇梅：桶醃
    var q = r.h / 260, y = r.y + r.h * .93, x = r.x, w = r.w; floor(C, r);
    barrel(C, x + w * .77, y - 14 * q, 52 * q, 128 * q, STEEL);
    barrel(C, x + w * .24, y - 10 * q, 56 * q, 138 * q, GRN);
    barrel(C, x + w * .51, y + 8 * q, 71 * q, 142 * q, GRN, { open: function (bx, by, rw, e) { var R = rng(8); for (var i = 0; i < 40; i++) { var a = R() * TAU, d = Math.sqrt(R()) * .82; plum(C, { x: bx + Math.cos(a) * d * rw * .92, y: by + Math.sin(a) * d * e * .8 + 1, r: (6.5 + R() * 2.5) * q, stem: 0, seed: 2 + R() * 99, col: i % 3 ? YEL : QING }); } for (i = 0; i < 6; i++) leaf(C, { x: bx + (R() - .5) * rw * 1.2, y: by + (R() - .5) * e, r: (18 + R() * 10) * q, rot: R() * 6, bend: .5, seed: i + 60, col: INK, a: .55 }); } });
    ln(C, [[x + w * .97, y + 14 * q], [x + w * .86, y + 2 * q], [x + w * .74, y + 16 * q], [x + w * .66, y + 8 * q]], 2.6 * q, { a: .8, col: GRN, dry: .15 });
  };
  SC.pot = function (C, r) { // 梅精：快速爐上的大鍋
    var q = r.h / 260, y = r.y + r.h * .93, x = r.x + r.w * .5, i, R = rng(3), w = 104 * q, h = 92 * q, py = y - 58 * q; floor(C, r);
    for (i = 0; i < 7; i++) { var sx = x + (R() - .62) * w * 1.3, sy = py - h - 6 * q, ph0 = R() * 6, sw = []; for (var m = 0; m <= 12; m++) sw.push([sx + Math.sin(ph0 + m * .55) * (5 + m * 1.5) * q, sy - m * 9.5 * q, (3 + m * 1.3) * q * Math.sin(Math.PI * (m + 1) / 14)]); stroke(C, sw, { col: FAR, a: .13, dry: .3, dry1: .62, seed: i + 5, rough: .5, sx: .4, sy: .5, taper: 0 }); }
    // 爐
    [-1, 1].forEach(function (e) { ln(C, [[x + e * 62 * q, py + 6 * q], [x + e * 80 * q, y + 4 * q]], 3.2 * q, { a: .92, dry: .14 }); }); ln(C, [[x - 72 * q, y - 18 * q], [x + 72 * q, y - 18 * q]], 2 * q, { a: .85 }); ln(C, [[x - 82 * q, py + 7 * q], [x + 82 * q, py + 7 * q]], 3 * q, { a: .95, dry: .12 });
    blob(C, x, y - 24 * q, 34 * q, 9 * q, { a: .85, rough: .08 });
    for (i = -5; i <= 5; i++) stroke(C, [[x + i * 6.6 * q, y - 30 * q, 2.6 * q], [x + i * 8 * q, y - (44 + R() * 7) * q, .4]], { a: .8, col: GRN, seed: i + 9, dry: .05, taper: 0 });
    ln(C, [[x + 34 * q, y - 22 * q], [x + 118 * q, y - 10 * q], [x + 158 * q, y + 6 * q]], 2.2 * q, { a: .85, dry: .2 });
    // 鍋
    var B = [[x - w, py - h], [x + w, py - h], [x + w * .98, py - 14 * q], [x + w * .8, py + 3 * q], [x - w * .8, py + 3 * q], [x - w * .98, py - 14 * q]], e = 20 * q;
    poly(C, B, { a: .97, col: PAP, wob: .3 }); poly(C, B, { a: .42, col: STEEL, wob: 1.6, mot: .8 }); poly(C, [[x + w * .4, py - h], [x + w, py - h], [x + w * .96, py - 12 * q], [x + w * .5, py]], { a: .3, f: 18, pool: 0, wob: 4 });
    blob(C, x, py - h, w, e, { a: .97, col: PAP, rough: .01 }); blob(C, x, py - h + 3 * q, w * .9, e * .74, { a: .95, rough: .04, f: 2 }); blob(C, x - w * .25, py - h, w * .3, e * .16, { a: .5, col: PAP, rough: .4, f: 3 });
    ln(C, arcPts(x, py - h, w, e, 0, TAU, 34), 1.8 * q, { a: .92, dry: .16 }); ln(C, [[x - w, py - h], [x - w * .98, py - 14 * q], [x - w * .8, py + 3 * q], [x + w * .8, py + 3 * q], [x + w * .98, py - 14 * q], [x + w, py - h]], 1.8 * q, { a: .92, dry: .2 });
    [-1, 1].forEach(function (s) { ln(C, arcPts(x + s * w, py - h * .66, 13 * q, 12 * q, s > 0 ? -1.4 : 1.7, s > 0 ? 1.4 : 4.6, 10), 3 * q, { a: .9, dry: .14 }); });
    ln(C, [[x + 20 * q, py - h + 4 * q], [x + 92 * q, py - h - 96 * q]], 3.6 * q, { a: .9, dry: .28 }); ln(C, [[x + 23 * q, py - h + 4 * q], [x + 95 * q, py - h - 96 * q]], 1, { a: .6, col: PAP });
  };
  SC.bottle = function (C, r) { // 梅漿：細長瓶、長紙盒、杯、熟梅
    var q = r.h / 260, y = r.y + r.h * .93, x = r.x + r.w * .56, i, w = 24 * q, h = 128 * q, n = 9.5 * q, R = rng(12); floor(C, r);
    var kx = r.x + r.w * .7, kw = 29 * q, kh = 212 * q, K = [[kx - kw, y - kh], [kx + kw, y - kh], [kx + kw, y - 2 * q], [kx - kw, y - 2 * q]], Kt = [[kx - kw, y - kh], [kx - kw + 9 * q, y - kh - 9 * q], [kx + kw + 9 * q, y - kh - 9 * q], [kx + kw, y - kh]], Ks = [[kx + kw, y - kh], [kx + kw + 9 * q, y - kh - 9 * q], [kx + kw + 9 * q, y - 9 * q], [kx + kw, y - 2 * q]];
    [Kt, Ks, K].forEach(function (e, j) { poly(C, e, { a: .98, col: PAP, wob: .3 }); poly(C, e, { a: [.12, .42, .24][j], col: FAR, wob: 1.2, mot: .9 }); ln(C, e.concat([e[0]]), 1.3 * q, { a: .88, dry: .2, wob: .8 }); });
    plum(C, { x: kx + 2 * q, y: y - kh * .3, r: 11 * q, stem: 8 * q, sx: 4 * q, seed: 21, col: YEL }); ln(C, [[kx - 14 * q, y - kh * .2], [kx + 16 * q, y - kh * .2]], .9 * q, { a: .5, dry: .3 });
    var B = [[x - w, y - h + 12 * q], [x - n, y - h - 22 * q], [x + n, y - h - 22 * q], [x + w, y - h + 12 * q], [x + w, y - 5 * q], [x + w - 5 * q, y + 3 * q], [x - w + 5 * q, y + 3 * q], [x - w, y - 5 * q]], N = [[x - n, y - h - 58 * q], [x + n, y - h - 58 * q], [x + n, y - h - 20 * q], [x - n, y - h - 20 * q]];
    [N, B].forEach(function (e) { poly(C, e, { a: .98, col: PAP, wob: .3 }); poly(C, e, { a: .78, col: YEL, wob: 1.1, mot: .8 }); }); poly(C, [[x + w * .3, y - h + 4 * q], [x + w, y - h + 14 * q], [x + w, y - 6 * q], [x + w * .4, y]], { a: .3, col: GRN, f: 9, pool: 0 });
    poly(C, [[x - w, y - h * .72], [x + w * .7, y - h * .72], [x + w * .7, y - h * .22], [x - w, y - h * .22]], { a: .95, col: PAP, wob: .6 }); ln(C, [[x - w, y - h * .72], [x + w * .7, y - h * .72], [x + w * .7, y - h * .22], [x - w, y - h * .22]], .9 * q, { a: .7 });
    ln(C, [N[0], B[1], B[0], B[7], B[6], B[5], B[4], B[3], B[2], N[1]], 1.5 * q, { a: .92, dry: .18 });
    poly(C, [[x - 11.5 * q, y - h - 78 * q], [x + 11.5 * q, y - h - 78 * q], [x + 11 * q, y - h - 48 * q], [x - 11 * q, y - h - 48 * q]], { a: .85, wob: .8 });
    var gx = r.x + r.w * .27, gw = 34 * q, gh = 92 * q; poly(C, [[gx - gw, y - gh * .78], [gx + gw, y - gh * .78], [gx + gw * .8, y + 6 * q], [gx - gw * .8, y + 6 * q]], { a: .4, col: YEL, wob: 1 });
    [[-10, -62, .3], [11, -56, -.4], [-2, -42, .1]].forEach(function (c) { var s = 11 * q, p = []; for (i = 0; i < 5; i++) { var a = c[2] + i * TAU / 4 + .785; p.push([gx + c[0] * q + Math.cos(a) * s, y + c[1] * q + Math.sin(a) * s]); } poly(C, p.slice(0, 4), { a: .75, col: PAP, wob: .4 }); ln(C, p, .9 * q, { a: .7, wob: .5 }); });
    ln(C, [[gx - gw * 1.06, y - gh], [gx - gw * .8, y + 6 * q], [gx + gw * .8, y + 6 * q], [gx + gw * 1.06, y - gh]], 1.4 * q, { a: .9, dry: .2 }); ln(C, arcPts(gx, y - gh, gw * 1.06, 7 * q, 0, TAU, 24), 1.2 * q, { a: .85 }); ln(C, arcPts(gx, y - gh * .78, gw, 6 * q, .1, 3.04, 14), .9 * q, { a: .6 });
    [[.4, 4, 13], [.9, 0, 14], [.96, 8, 12]].forEach(function (e, i) { plum(C, { x: r.x + r.w * e[0], y: y - 6 * q + e[1] * q, r: e[2] * q, stem: 6 * q, sx: 3, seed: 11 + i * 5, col: YEL }); });
  };
  /* 寶來的山、梅園、荖濃溪 */
  function tree(C, x, y, s, R) {
    var i, a, h = s * (.8 + R() * .3); for (i = 0; i < 4; i++) { a = -1.57 + (i - 1.5) * .42 + (R() - .5) * .3; stroke(C, [[x, y, s * .05 + .5], [x + Math.cos(a) * h * .4, y + Math.sin(a) * h * .5, s * .035 + .4], [x + Math.cos(a) * h * .8 + (R() - .5) * 4, y + Math.sin(a) * h * .85, .4]], { a: .8, dry: .15, dry1: .4, seed: R() * 99, taper: 0 }); }
    for (i = 0; i < 17; i++) { a = R() * TAU; var d = Math.sqrt(R()) * s * .6, bx = x + Math.cos(a) * d, by = y - h * .68 + Math.sin(a) * d * .66, br = s * (.09 + R() * .09); blob(C, bx, by, br, br * .9, { a: .95, col: PAP, seed: i + x, rough: .35 }); blob(C, bx, by, br, br * .9, { a: .2, col: FAR, seed: i + x, rough: .35, pool: 1 }); if (R() < .6) blob(C, bx, by, .8 + R() * .7, .8, { a: .75, col: R() < .3 ? GRN : INK, seed: i }); }
  }
  SC.mount = function (C, r) {
    var x = r.x, w = r.w, y = r.y, h = r.h, b = y + h, i, j, q = h / 640, R = rng(77);
    range(C, { x0: x - w * .05, x1: x + w * 1.05, y: y + h * .5, peaks: [[x + w * .28, h * .3, w * .26], [x + w * .6, h * .42, w * .24], [x + w * .88, h * .2, w * .2]], seed: 5, amp: h * .2, fine: 20 * q, ink: .2, fade: h * .22, soft: w * .15, wet: 2.4 });
    range(C, { x0: x - w * .02, x1: x + w, y: y + h * .63, peaks: [[x + w * .14, h * .3, w * .22], [x + w * .45, h * .46, w * .2], [x + w * .76, h * .26, w * .22]], seed: 12, amp: h * .18, fine: 26 * q, ink: .32, fade: h * .22, soft: w * .14, tex: .26, wet: 1.2, under: .82, dots: 2, dstep: 8 * q + 1.5, dd: 60 * q, da: .5 });
    var A = { x0: x + w * .02, x1: x + w * .74, y: y + h * .8, peaks: [[x + w * .24, h * .46, w * .24], [x + w * .5, h * .24, w * .2]], seed: 31, amp: h * .13, fine: 32 * q, ink: .52, fade: h * .24, soft: w * .1, tex: .55, dots: 5, dstep: 6 * q + 1.5, dd: 150 * q, under: .88, col: [.2, .245, .25] };
    range(C, A);
    var Bq = { x0: x + w * .5, x1: x + w * 1.04, y: y + h * .87, peaks: [[x + w * .84, h * .36, w * .26]], seed: 44, amp: h * .12, fine: 26 * q, ink: .42, fade: h * .22, soft: w * .1, tex: .45, dots: 4, dstep: 7 * q + 1.5, dd: 90 * q, under: .95, col: [.2, .25, .25] };
    range(C, Bq);
    // 梅園：順著坡一排一排
    for (j = 0; j < 4; j++) for (i = 0; i < 9; i++) { var tx = x + w * (.6 + i * .047) + (R() - .5) * 14 * q + j * 12 * q, ty = ridge(Bq, tx) + (70 + j * 44 + (R() - .5) * 9) * q, ts = (34 + j * 7) * q; if (tx < x + w * .99 && ty < y + h * .84) tree(C, tx, ty, ts, R); }
    // 荖濃溪
    var rv = [[x + w * .57, y + h * .62, 3 * q], [x + w * .545, y + h * .68, 7 * q], [x + w * .6, y + h * .74, 13 * q], [x + w * .53, y + h * .81, 24 * q], [x + w * .36, y + h * .87, 36 * q], [x + w * .16, y + h * .935, 42 * q], [x - w * .04, y + h * 1.02, 46 * q]], sp = spline(rv, 9);
    [1.9, 1.5, 1.15].forEach(function (m, i) { stroke(C, sp.map(function (p) { return [p[0], p[1], p[2] * m]; }), { col: PAP, a: [.4, .5, .95][i], rough: .42, seed: 2 + i, taper: 0 }); });
    stroke(C, sp, { col: GRN, a: .1, rough: .3, seed: 6, dry: .45, dry1: .6, sx: .35, sy: .7, taper: 0 });
    for (i = 0; i < 20; i++) { var s0 = R() * .82, e = (R() - .5) * 1.8, s1 = Math.min(1, s0 + .06 + R() * .14), p = []; for (j = Math.floor(s0 * sp.length); j < s1 * sp.length; j++) p.push([sp[j][0], sp[j][1] + sp[j][2] * e]); if (p.length > 2) ln(C, p, .6 + 1.1 * q * s0 * 1.4, { a: .3 + R() * .35, dry: .38, wob: 1.6, seed: i }); }
    for (i = 0; i < 46; i++) { s0 = .25 + R() * .75; j = sp[Math.min(sp.length - 1, Math.floor(s0 * sp.length))]; e = R() < .5 ? -1 : 1; var sz = (3 + R() * R() * 24 * s0) * q; if (j[0] < x + 60 * q) continue; stone(C, j[0] + (R() - .5) * 40 * q, j[1] + j[2] * e * (1.02 + R() * .4), sz * 1.4, sz * .85, i + 3); }
    pole(C, x + w * .97, ridge(Bq, x + w * .97) + 30 * q, 92 * q, { d: .75 }); 
  };
  /* 莫拉克：大雨、崩塌的坡 */
  SC.storm = function (C, r) {
    cloud(C, r, { a: .46, seed: 9, top: r.x > 60, skew: .22, rain: 1, fx: .6, fy: .3, col: [.17, .2, .215] });
    var R = rng(19), i; for (i = 0; i < 90; i++) { var x = r.x + r.w * (.1 + R() * .8), y = r.y + r.h * R() * .7, l = 60 + R() * 150; stroke(C, [[x, y, .7], [x - l * .22, y + l, .5]], { a: .25 + R() * .3, dry: .4, dry1: .6, seed: i, taper: 0 }); }
    var b = r.y + r.h, o = { x0: r.x - r.w * .12, x1: r.x + r.w * 1.1, y: b, peaks: [[r.x + r.w * .86, r.h * .3, r.w * .7]], seed: 61, amp: 60, fine: 40, ink: .55, fade: r.h * .16, soft: r.w * .16, tex: .6, under: .7, col: [.17, .2, .21] }; range(C, o);
    for (i = 0; i < 26; i++) { x = r.x + r.w * (.2 + R() * .6); y = ridge(o, x) + 10 + R() * 60; l = 50 + R() * 120; stroke(C, [[x, y, 2 + R() * 6], [x - l * .5, y + l * .55, 1 + R() * 3]], { a: .85, col: PAP, dry: .42, dry1: .55, seed: i + 50, sx: .4, taper: 0 }); }
    for (i = 0; i < 22; i++) stone(C, r.x + r.w * (.02 + R() * .75), b - 6 - R() * 44, 5 + R() * 15, 4 + R() * 9, i + 70);
  };
  /* 燕巢的鐵皮工廠 */
  SC.factory = function (C, r) {
    var q = r.w / 900, bx = r.x, by = r.y + r.h, i, t, R = rng(52);
    function P(x, y) { return [bx + x * q, by - y * q]; }
    function L(a, w, o) { ln(C, a.map(function (e) { return P(e[0], e[1]); }), w * Math.max(q, .55), o); }
    function F(a, o) { poly(C, a.map(function (e) { return P(e[0], e[1]); }), o); }
    var gy = 34, x0 = 210, x1 = 800, ey = 226, dx = -128, dy = 62, rx = -54, ry = 332; // 前牆 x0..x1、簷高、側面斜出去、屋脊
    range(C, { x0: bx - 40 * q, x1: bx + 940 * q, y: by - 150 * q, peaks: [[bx + 60 * q, 200 * q, 330 * q], [bx + 640 * q, 270 * q, 420 * q]], seed: 71, amp: 90 * q, ink: .17, fade: 130 * q, soft: 180 * q, wet: 1.6 });
    // 側面山牆
    var G = [[x0, gy], [x0, ey], [x0 + rx, ry], [x0 + dx, ey + dy], [x0 + dx, gy + dy]];
    F(G, { a: .98, col: PAP, wob: .3 }); F(G, { a: .46, col: FAR, wob: 1.6, mot: .8 });
    for (i = 1; i < 13; i++) { t = i / 13; var gx = x0 + dx * t, lo = gy + dy * t, hi = t < .42 ? ey + (ry - ey) * (t / .42) : ry + (ey + dy - ry) * ((t - .42) / .58); L([[gx, lo], [gx, hi]], .8, { a: .5, dry: .4, wob: .8 }); }
    // 前牆浪板
    var W = [[x0, gy], [x1, gy], [x1, ey], [x0, ey]]; F(W, { a: .98, col: PAP, wob: .3 }); F(W, { a: .2, col: STEEL, wob: 1.4, mot: 1 });
    for (i = 1; i < 66; i++) { gx = x0 + (x1 - x0) * i / 66; L([[gx, gy + 2], [gx, ey - 2]], .7 + (i % 6 === 0 ? .5 : 0), { a: .26 + R() * .22, dry: .42, wob: .7 }); }
    F([[x0, gy], [x1, gy], [x1, gy + 40], [x0, gy + 40]], { a: .22, col: GRN, wob: 2, f: 5 });
    for (i = 0; i < 9; i++) { gx = x0 + 20 + R() * (x1 - x0 - 40); F([[gx, ey], [gx + 7, ey], [gx + 4, ey - 40 - R() * 70], [gx + 2, ey - 40]], { a: .2, col: [.42, .37, .3], wob: 2, f: 4, pool: 0 }); }
    // 屋頂
    var U = [[x0 - 14, ey - 6], [x1 + 14, ey - 6], [x1 + rx + 10, ry], [x0 + rx - 8, ry]]; F(U, { a: .98, col: PAP, wob: .3 }); F(U, { a: .55, col: GRN, wob: 1.8, mot: .9 }); F(U, { a: .2, col: INK, wob: 2, mot: 1, ramp: -.7 });
    [.2, .5, .8].forEach(function (t) { var a = x0 + (x1 - x0) * t; F([[a, ey + 4], [a + 26, ey + 4], [a + 26 + rx * .9, ry - 7], [a + rx * .9, ry - 7]], { a: .72, col: PAP, wob: 1 }); });
    for (i = 0; i <= 62; i++) { t = i / 62; L([[x0 - 12 + (x1 - x0 + 24) * t, ey - 5], [x0 + rx - 6 + (x1 - x0 + 14) * t, ry - 1]], .8, { a: .34 + R() * .26, dry: .38, wob: .7 }); }
    L([[x0 - 14, ey - 6], [x1 + 14, ey - 6]], 2.3, { a: .95, dry: .14 }); L([[x0 + rx - 8, ry], [x1 + rx + 10, ry]], 2, { a: .95, dry: .2 }); L([[x1 + 14, ey - 6], [x1 + rx + 10, ry]], 1.8, { a: .9 }); L([[x0 - 14, ey - 6], [x0 + rx - 8, ry], [x0 + dx - 10, ey + dy - 6]], 2.2, { a: .95, dry: .16 });
    L([[x1, gy], [x1, ey - 6]], 1.8, { a: .9 }); L([[x0, gy], [x0, ey - 6]], 1.8, { a: .92 }); L([[x0 + dx, gy + dy], [x0 + dx, ey + dy - 6]], 1.6, { a: .88 }); L([[x0 + dx, gy + dy], [x0, gy], [x1, gy]], 1.8, { a: .9, dry: .25 });
    // 通風球
    [.12, .32, .52, .72].forEach(function (t, n) { var a = P(x0 + rx + (x1 - x0) * t, ry + 6), s = 15 * q; poly(C, [[a[0] - s * .55, a[1] - 2], [a[0] + s * .55, a[1] - 2], [a[0] + s * .6, a[1] + 11 * q], [a[0] - s * .6, a[1] + 11 * q]], { a: .7, col: STEEL, wob: .5 }); blob(C, a[0], a[1] - s * .72, s, s * .8, { a: .98, col: PAP, rough: .02 }); blob(C, a[0], a[1] - s * .72, s, s * .8, { a: .45, col: STEEL, rough: .03, pool: .5, light: .7 }); for (i = -3; i <= 3; i++) ln(C, arcPts(a[0], a[1] - s * .72, s * Math.abs(i) / 3.4 + .4, s * .8, i < 0 ? 1.7 : -1.45, i < 0 ? 4.6 : 1.45, 8), .75, { a: .7, wob: .3, dry: .2 }); ln(C, arcPts(a[0], a[1] - s * .72, s, s * .8, n, n + TAU, 22), 1.2, { a: .92, dry: .14, wob: .5 }); });
    // 鐵捲門
    var D = [[430, gy], [566, gy], [566, 172], [430, 172]]; F(D, { a: .97, col: PAP, wob: .3 }); F(D, { a: .82, col: INK, wob: 1.2, mot: .5, ramp: .1 }); F([[430, 118], [566, 118], [566, 172], [430, 172]], { a: .97, col: PAP, wob: .4 }); F([[430, 118], [566, 118], [566, 172], [430, 172]], { a: .26, col: STEEL, wob: .8 });
    for (i = 0; i < 8; i++) L([[430, 122 + i * 6.6], [566, 122 + i * 6.6]], .8, { a: .6, wob: .4 }); L([[428, gy], [428, 176], [568, 176], [568, gy]], 1.8, { a: .95, dry: .12 });
    // 窗、門、冷氣
    [[262, 0], [326, 0], [636, 0], [700, 0]].forEach(function (e) { var a = [[e[0], 128], [e[0] + 46, 128], [e[0] + 46, 166], [e[0], 166]]; F(a, { a: .96, col: PAP, wob: .3 }); F(a, { a: .5, col: FAR, wob: .7 }); L(a.concat([a[0]]), 1.2, { a: .9, dry: .15, wob: .5 }); L([[e[0] + 23, 128], [e[0] + 23, 166]], 1, { a: .8 }); });
    var K = [[742, gy], [778, gy], [778, 118], [742, 118]]; F(K, { a: .95, col: PAP, wob: .3 }); F(K, { a: .4, col: STEEL, wob: .6 }); L(K, 1.2, { a: .9 }); L([[742, gy], [742, 118]], 1.2, { a: .9 });
    // 水塔
    var tw = P(690, ry - 26), s = q; [-22, 0, 22].forEach(function (e) { ln(C, [[tw[0] + e * s, tw[1] - 34 * s], [tw[0] + e * 1.25 * s, tw[1] + 24 * s]], 1.4 * s + .3, { a: .9 }); }); ln(C, [[tw[0] - 25 * s, tw[1] - 6 * s], [tw[0] + 25 * s, tw[1] - 10 * s]], 1, { a: .8 });
    var T = [[tw[0] - 25 * s, tw[1] - 96 * s], [tw[0] + 25 * s, tw[1] - 96 * s], [tw[0] + 25 * s, tw[1] - 34 * s], [tw[0] - 25 * s, tw[1] - 34 * s]]; poly(C, T, { a: .98, col: PAP, wob: .3 }); poly(C, T, { a: .42, col: STEEL, wob: 1, mot: 1 }); poly(C, [[tw[0] + 8 * s, tw[1] - 96 * s], [tw[0] + 25 * s, tw[1] - 96 * s], [tw[0] + 25 * s, tw[1] - 34 * s], [tw[0] + 10 * s, tw[1] - 34 * s]], { a: .3, f: 6, pool: 0 }); poly(C, [[tw[0] - 27 * s, tw[1] - 95 * s], [tw[0] - 5 * s, tw[1] - 111 * s], [tw[0] + 5 * s, tw[1] - 111 * s], [tw[0] + 27 * s, tw[1] - 95 * s]], { a: .8, col: STEEL, wob: .6 }); ln(C, T.concat([T[0]]), 1.4, { a: .92, dry: .15 }); [.3, .62].forEach(function (t) { ln(C, [[T[0][0], T[0][1] + 62 * s * t], [T[1][0], T[1][1] + 62 * s * t]], .8, { a: .6 }); }); ln(C, [[tw[0] - 27 * s, tw[1] - 95 * s], [tw[0] - 5 * s, tw[1] - 111 * s], [tw[0] + 5 * s, tw[1] - 111 * s], [tw[0] + 27 * s, tw[1] - 95 * s]], 1.2, { a: .9 });
    // 地面、空棧板、紙箱、電線桿
    L([[-20, 8], [300, 10], [640, 5], [920, 9]], 1.5, { a: .5, dry: .5, wob: 3 }); blob(C, bx + 480 * q, by - 14 * q, 420 * q, 15 * q, { a: .2, col: FAR, f: 12, rough: .4 });
    for (i = 0; i < 5; i++) { var py = gy - 22 + i * 11, px = 620 + (i * 37 % 11 - 5); F([[px, py], [px + 96, py], [px + 96, py + 8], [px, py + 8]], { a: .97, col: PAP, wob: .2 }); F([[px, py + 5], [px + 96, py + 5], [px + 96, py + 8.5], [px, py + 8.5]], { a: .55, col: FAR, wob: .4 }); [0, 41, 82].forEach(function (e) { F([[px + e, py], [px + e + 14, py], [px + e + 14, py + 6], [px + e, py + 6]], { a: .7, col: FAR, wob: .4 }); }); L([[px, py + 8.5], [px + 96, py + 8.5]], 1.3, { a: .9, dry: .2, wob: .7 }); L([[px, py], [px + 96, py]], .9, { a: .7, dry: .3, wob: .7 }); L([[px, py], [px, py + 8.5]], 1, { a: .8 }); L([[px + 96, py], [px + 96, py + 8.5]], 1.1, { a: .85 }); }
    [[336, gy - 20, 58, 40], [386, gy - 26, 46, 34], [346, gy + 20, 44, 30]].forEach(function (e, i) { var X = e[0], Y = e[1], w = e[2], g = e[3], B = [[X, Y], [X + w, Y], [X + w, Y + g], [X, Y + g]]; F(B, { a: .98, col: PAP, wob: .3 }); F(B, { a: .3, col: [.42, .37, .3], wob: 1, mot: .8 }); F([[X, Y + g], [X + w, Y + g], [X + w - 9, Y + g + 8], [X - 9, Y + g + 8]], { a: .97, col: PAP, wob: .3 }); F([[X, Y + g], [X + w, Y + g], [X + w - 9, Y + g + 8], [X - 9, Y + g + 8]], { a: .2, col: [.42, .37, .3], wob: .8 }); L(B.concat([B[0]]), 1.3, { a: .9, dry: .18, wob: .7 }); L([[X, Y + g], [X - 9, Y + g + 8], [X + w - 9, Y + g + 8], [X + w, Y + g]], 1.1, { a: .85, dry: .2, wob: .6 }); L([[X + w * .5, Y + g - 9], [X + w * .5, Y + g], [X + w * .5 - 9, Y + g + 8]], 3, { a: .35, dry: .3, wob: .4 }); });
    var a = pole(C, bx + 872 * q, by - 14 * q, 392 * q, { tr: 1 }), b = pole(C, bx + 26 * q, by - 84 * q, 268 * q, { d: .75 }); wire(C, a, [a[0] + 200 * q, a[1] + 20 * q, a[2]], 12 * q); wire(C, a, b, 46 * q, .5);
    for (i = 0; i < 60; i++) { gx = R() * 920 - 20; if (gx > 430 && gx < 566) continue; var g = P(gx, 6 + R() * 10), gl = (6 + R() * 13) * q, ga = -1.57 + (R() - .5); stroke(C, [[g[0], g[1], .8], [g[0] + Math.cos(ga) * gl, g[1] + Math.sin(ga) * gl, .3]], { a: .5, col: R() < .5 ? GRN : INK, dry: .2, seed: i, taper: 0 }); }
  };
  /* 博古架：板、柱、腳，加上器物落在板上的淡墨影 */
  var WOOD = [.165, .20, .21];
  function board(C, x0, x1, y, h, z) {
    var F = [[x0, y], [x1, y], [x1 - 1.5 * z, y + h], [x0 + 1.5 * z, y + h]]; poly(C, F, { a: .97, col: PAP, wob: .2 }); poly(C, F, { a: .66, col: WOOD, wob: .7, mot: 1, pool: .3 });
    ln(C, [[x0 - 1, y], [x1 + 1, y]], 1.5 * z, { a: .95, dry: .12, wob: .8 }); ln(C, [[x0 + 1, y + h], [x1 - 1, y + h]], 1.2 * z, { a: .88, dry: .3, wob: .8 });
    ln(C, [[x0 + 10 * z, y + h * .5], [x0 + (x1 - x0) * .55, y + h * .56], [x1 - 14 * z, y + h * .45]], .6 * z, { a: .5, dry: .5, wob: .7 });
    ln(C, [[x0, y - 1], [x0 + 1, y + h + 1]], 1.2 * z, { a: .9 }); ln(C, [[x1, y - 1], [x1 - 1, y + h + 1]], 1.2 * z, { a: .9 });
  }
  function post(C, x, y0, y1, w, z, d) {
    var F = [[x - w, y0], [x + w, y0], [x + w, y1], [x - w, y1]]; d = d || 1; poly(C, F, { a: .95, col: PAP, wob: .2 }); poly(C, F, { a: .5 * d, col: WOOD, wob: .6, mot: 1, pool: .2 });
    ln(C, [[x - w, y0], [x - w, y1]], .85 * z, { a: .8 * d, dry: .28, wob: .7 }); ln(C, [[x + w, y0], [x + w, y1]], 1.3 * z, { a: .92 * d, dry: .2, wob: .7 });
  }
  function brace(C, x, y, s, l, z) { // 板下的牙子
    ln(C, [[x, y + l], [x + s * l * .3, y + l * .82], [x + s * l * .42, y + l * .42], [x + s * l * .85, y + l * .3], [x + s * l, y]], 1.1 * z, { a: .8, dry: .2, wob: .5 });
  }
  SC.rack = function (C, r) {
    var z = r.z, h = 10 * z, b = r.boards[0], i; r.boards.forEach(function (q) { if (q.y > b.y) b = q; });
    r.posts.forEach(function (p) { post(C, p.x, p.y0 + 2, p.y1 + 2, 4 * z, z); });
    r.posts.forEach(function (p) { r.boards.forEach(function (q) { if (q.y < p.y0 - 3 || q.y > p.y1 - 40 * z || q.y > p.y0 + 3 && !p.deep) return; if (q.x1 > p.x + 30 * z) brace(C, p.x + 4 * z, q.y + h, 1, 15 * z, z); if (q.x0 < p.x - 30 * z) brace(C, p.x - 4 * z, q.y + h, -1, 15 * z, z); }); });
    if (r.foot) { // 托泥與腳
      ln(C, [[b.x0 - 60 * z, b.y + h + 17 * z], [b.x1 + 50 * z, b.y + h + 16 * z]], 1.4 * z, { a: .45, dry: .48, wob: 3 }); blob(C, (b.x0 + b.x1) / 2, b.y + h + 17 * z, (b.x1 - b.x0) * .5, 7 * z, { a: .22, col: FAR, f: 10 * z, rough: .3 });
      r.posts.forEach(function (p) { if (p.y1 < b.y - 3) return; stroke(C, [[p.x, b.y + h - 1, 6 * z], [p.x + 1 * z, b.y + h + 8 * z, 4.5 * z], [p.x - 1 * z, b.y + h + 16 * z, 6.5 * z]], { a: .9, dry: .12, seed: p.x, taper: 0 }); });
    }
    r.boards.forEach(function (q) { board(C, q.x0 - 9 * z, q.x1 + 9 * z, q.y, h, z); });
    r.objs.forEach(function (o) { shade(C, o, z); });
  };
  function shade(C, o, z) { blob(C, o.x + o.w * .5, o.y + 1, o.w * .53, 4.5 * z, { a: .62, col: INK, f: 5 * z, rough: .2, seed: o.x }); blob(C, o.x + o.w * .1, o.y + 1, o.w * .3, 3 * z, { a: .3, col: INK, f: 6 * z, rough: .3, seed: o.x + 5 }); }
  SC.ji = function (C, r) { // 花几：面板、束腰、四條腿、托泥
    var z = r.z, x0 = r.x, x1 = r.x + r.w, y = r.y, b = r.y + r.h - 6 * z, i = 20 * z, h = 11 * z;
    ln(C, [[x0 - 50 * z, b + 5 * z], [x1 + 60 * z, b + 4 * z]], 1.4 * z, { a: .45, dry: .48, wob: 3 }); blob(C, (x0 + x1) / 2, b + 5 * z, r.w * .55, 6 * z, { a: .26, col: FAR, f: 10 * z, rough: .3 });
    [i + 20 * z, r.w - i - 20 * z].forEach(function (e) { post(C, x0 + e, y + 30 * z, b - 12 * z, 2.6 * z, z, .6); });
    post(C, x0 + i, y + h, b, 4.4 * z, z); post(C, x1 - i, y + h, b, 4.4 * z, z);
    var A = [[x0 + i - 4 * z, y + h], [x1 - i + 4 * z, y + h], [x1 - i + 4 * z, y + h + 13 * z], [x0 + i - 4 * z, y + h + 13 * z]]; poly(C, A, { a: .95, col: PAP, wob: .2 }); poly(C, A, { a: .4, col: WOOD, wob: .6 }); ln(C, [A[3], A[2]], 1.1 * z, { a: .85, dry: .2 });
    brace(C, x0 + i + 4 * z, y + h + 13 * z, 1, 22 * z, z); brace(C, x1 - i - 4 * z, y + h + 13 * z, -1, 22 * z, z);
    board(C, x0 + i - 10 * z, x1 - i + 10 * z, b - 30 * z, 7 * z, z * .8); [x0 + i, x1 - i].forEach(function (x, n) { ln(C, [[x, b - 4 * z], [x + (n ? 7 : -7) * z, b + 3 * z]], 3.4 * z, { a: .9, dry: .12 }); });
    board(C, x0, x1, y, h, z); r.objs.forEach(function (o) { shade(C, o, z); });
  };
  SC.zuo = function (C, r) { // 矮木座
    var z = r.z, x0 = r.x, x1 = r.x + r.w, y = r.y, b = y + r.h; board(C, x0, x1, y, 6 * z, z * .8);
    var A = [[x0 + 8 * z, y + 6 * z], [x1 - 8 * z, y + 6 * z], [x1 - 6 * z, y + 13 * z], [x0 + 6 * z, y + 13 * z]]; poly(C, A, { a: .95, col: PAP, wob: .2 }); poly(C, A, { a: .72, col: WOOD, wob: .5 });
    ln(C, [[x0 + 5 * z, b], [x0 + 3 * z, b - 7 * z], [x0 + 16 * z, y + 13 * z], [(x0 + x1) / 2, y + 15 * z], [x1 - 16 * z, y + 13 * z], [x1 - 3 * z, b - 7 * z], [x1 - 5 * z, b]], 2.4 * z, { a: .92, dry: .14, wob: .5 }); r.objs.forEach(function (o) { shade(C, o, z); });
  };
  SC.fallen = function (C, r) { // 落在地上的梅子
    var R = rng(66), i, n = Math.round(r.w / 26); blob(C, r.x + r.w * .5, r.y + r.h * .62, r.w * .5, r.h * .5, { a: .16, col: FAR, f: 30, rough: .4, seed: 4 }); for (i = 0; i < n * 7; i++) { var bx = r.x + R() * r.w, by = r.y + r.h * (.2 + R() * .8), bl = 5 + R() * 11, ba = -1.57 + (R() - .5) * 1.2; stroke(C, [[bx, by, .9], [bx + Math.cos(ba) * bl, by + Math.sin(ba) * bl, .3]], { a: .3 + R() * .4, col: R() < .5 ? GRN : INK, dry: .2, dry1: .4, seed: i, taper: 0 }); } for (i = 0; i < n; i++) plum(C, { x: r.x + R() * r.w, y: r.y + r.h * (.2 + (i / n) * .7), r: 8 + R() * 4, stem: 0, seed: 2 + R() * 99, col: R() < .7 ? YEL : QING });
  };

  /* 卷尾：落在地上的梅花，還有幾片在飄 */
  SC.petals = function (C, r) {
    var R = rng(88), b = r.y + r.h, i, z = r.w > 500 ? 1 : .8, f = r.w > 500 ? [.05, .11] : [.3, .34];
    function petal(x, y, s, a, t) { // 一頭尖、一頭圓，圓的那頭有缺口
      var e = [], c = Math.cos(a), n = Math.sin(a), j, u, v, g; for (j = 0; j <= 16; j++) { u = j / 16 * TAU; g = Math.pow(Math.sin(u / 2), .8); v = [(1 - Math.cos(u)) * .95 - (j === 8 ? .28 : 0), Math.sin(u) * t * (.55 + .45 * g) * 1.1]; e.push([x + (v[0] * c - v[1] * n) * s, y + (v[0] * n + v[1] * c) * s]); }
      blob(C, x + c * s, y + n * s, s * .92, s * t * .9, { a: .97, col: PAP, rot: a, seed: x, rough: .12, f: .8 }); blob(C, x + c * s * .5, y + n * s * .5, s * .6, s * t * .6, { a: .3, col: FAR, rot: a, seed: x, rough: .3, f: s * .5 });
      ln(C, e, z < 1 ? .75 : .5, { a: .82, dry: z < 1 ? .2 : .28, wob: .5, seed: x });
    }
    blob(C, r.x + r.w * .46, b - r.h * .05, r.w * .46, 20 * z, { a: .15, col: FAR, f: 26, rough: .4, seed: 4 });
    for (i = 0; i < r.w / 34; i++) petal(r.x + r.w * (.04 + R() * .88), b - (6 + R() * 46) * z, (6 + R() * 3) * z, R() * 6, .45 + R() * .25);
    for (i = 0; i < r.w / 74; i++) flower(C, { x: r.x + r.w * (.05 + (i + R() * .8) / (r.w / 74) * .88), y: b - (12 + R() * 30) * z, r: (10 + R() * 7) * z, tilt: .5 + R() * .2, rot: (R() - .5) * .5, kind: R() < .25 ? 2 : 0, wash: R() < .2, ink: .65 + R() * .35, seed: 1 + R() * 999 });
    for (i = 0; i < 6; i++) petal(r.x + r.w * (f[0] + (i * .62 % 1) * f[1]), r.y + r.h * (.05 + i * .13), (7.5 + R() * 2.5) * z, .6 + R() * 2, .55 + R() * .3);
  };

  function out(C) {
    var n = C.w * C.h, o = new Uint8ClampedArray(n * 4), P = C.P; 
    for (var i = 0; i < n; i++) { var j = i << 2, a = P[j + 3]; if (a > .003) { o[j] = P[j] / a * 255; o[j + 1] = P[j + 1] / a * 255; o[j + 2] = P[j + 2] / a * 255; o[j + 3] = a * 255 + ((i * 7919 & 255) / 255 - .5); } }
    return o;
  }
  /* 一格底景 */
  function base(sp, t) {
    var C = new Sheet(t.x, t.y, t.pw, t.ph, sp.k), i, j;
    sp.scenes.forEach(function (s) { if (C.hit(s.x - 260, s.y - 260, s.x + s.w + 260, s.y + s.h + 260)) SC[s.type](C, s); });
    sp.keep.forEach(function (q) { // 留白：字的四周把墨化開
      if (q.soft === 0) return;
      var m = q.m || 30, k = C.k, X0 = Math.max(0, Math.floor((q.x - m - C.ox) * k)), X1 = Math.min(C.w - 1, Math.ceil((q.x + q.w + m - C.ox) * k)), Y0 = Math.max(0, Math.floor((q.y - m - C.oy) * k)), Y1 = Math.min(C.h - 1, Math.ceil((q.y + q.h + m - C.oy) * k));
      for (j = Y0; j <= Y1; j++) for (i = X0; i <= X1; i++) {
        var x = i / k + C.ox, y = j / k + C.oy, dx = Math.max(q.x - x, 0, x - q.x - q.w), dy = Math.max(q.y - y, 0, y - q.y - q.h), d = Math.sqrt(dx * dx + dy * dy); if (d >= m) continue;
        var f = 1 - (q.soft == null ? .8 : q.soft) * ss(m, 0, d + (smp(TF, x * 1.2, y * 1.2) - .5) * m * .7), z = (j * C.w + i) << 2;
        C.P[z] *= f; C.P[z + 1] *= f; C.P[z + 2] *= f; C.P[z + 3] *= f;
      }
    });
    return out(C);
  }
  /* 一格梅枝：每個像素帶著「什麼時候長出來」 */
  function live(sp, G, t) {
    var C = new Sheet(t.x, t.y, t.pw, t.ph, sp.k, true), n = C.w * C.h, i;
    G.wood.forEach(function (g) { if (g.twig) wood(C, g); }); G.wood.forEach(function (g) { if (!g.twig) wood(C, g); });
    var A = out(C), B1 = C.B; C.B = new Float32Array(n).fill(1e9);
    G.bloom.forEach(function (f) { ({ f: flower, b: budd, l: leaf, p: plum })[f.t](C, f); });
    var Z = out(C), B2 = C.B, c = 0, lo = 1e9, hi = -1e9, b;
    for (i = 0; i < n; i++) if (B2[i] < 1e8 && B1[i] < 1e8 && B2[i] < B1[i] + 6) B2[i] = B1[i] + 6;
    for (i = 0; i < n; i++) { b = B1[i]; if (b < 1e8) { c++; if (b < lo) lo = b; if (b > hi) hi = b; } b = B2[i]; if (b < 1e8) { c++; if (b < lo) lo = b; if (b > hi) hi = b; } }
    if (!c) return null;
    var q = 4, nb = Math.floor((hi - lo) / q) + 2, cnt = new Uint32Array(nb + 1), idx = new Uint32Array(c), col = new Uint32Array(c), a32 = new Uint32Array(A.buffer), z32 = new Uint32Array(Z.buffer);
    for (i = 0; i < n; i++) { if (B1[i] < 1e8) cnt[((B1[i] - lo) / q | 0) + 1]++; if (B2[i] < 1e8) cnt[((B2[i] - lo) / q | 0) + 1]++; }
    for (i = 0; i < nb; i++) cnt[i + 1] += cnt[i];
    var pos = cnt.slice();
    for (i = 0; i < n; i++) if (B1[i] < 1e8) { b = (B1[i] - lo) / q | 0; idx[pos[b]] = i; col[pos[b]++] = a32[i]; }
    for (i = 0; i < n; i++) if (B2[i] < 1e8) { b = (B2[i] - lo) / q | 0; idx[pos[b]] = i; col[pos[b]++] = z32[i]; }
    return { lo: lo, q: q, cnt: cnt, idx: idx, col: col };
  }
  /* 單朵：給可以點的花苞用 */
  function single(kind, size, k, f) {
    var C = new Sheet(0, 0, size * k, size * k, k, true), d = { x: size / 2, y: size / 2, seed: f.seed, b: 0, rot: f.rot || 0, r: f.r, tilt: f.tilt || .94, kind: 0 };
    d.ink = 1; if (kind === 'bud') { d.x -= Math.cos(d.rot) * f.r * .5; d.y -= Math.sin(d.rot) * f.r * .5; } (kind === 'bud' ? budd : flower)(C, d); return { px: out(C), B: C.B, w: C.w, h: C.h };
  }
  function perch(size, k, s, d) { var C = new Sheet(0, 0, Math.ceil(size * k), Math.ceil(size * k), k); bird(C, size / 2, size * .74, s, d); return { px: out(C), w: C.w, h: C.h }; }
  return { build: build, perch: perch, base: base, live: live, single: single, noise: { TF: TF, TB: TB, TG: TG, smp: smp } };
}

(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var roll = $('#roll'), stage = $('#stage'), strip = $('#strip'), paint = $('#paint'), nav = $('#nav'), secs = $$('section'), links = $$('#nav a');
  var wide = matchMedia('(min-width:900px) and (min-height:560px)'), calm = matchMedia('(prefers-reduced-motion:reduce)');
  var eng = InkEngine(), sp, geo, tiles = [], workers = [], gen = 0, unit = 1, head = 0, target = 0, last = 0, horiz = false, X = 0, started = false, tauSlow = 0, shelf = null, here = null;

  /* ── 一根老梅枝的走法（電腦：s 從卷首往左算，y 從上往下，w 是半寬） ── */
  /* 每一點：第幾段、離該段右緣多遠、高度、半寬 */
  var WIDE = {
    trunks: [
      { brk: 1, pts: [[0, 628, 985, 66], [0, 712, 856, 58], [0, 800, 765, 50], [0, 902, 694, 45], [0, 952, 592, 41], [0, 1010, 486, 37], [0, 1120, 424, 34], [0, 1252, 398, 31], [0, 1352, 306, 27], [0, 1480, 236, 23], [1, 80, 186, 20], [1, 290, 150, 18], [1, 490, 164, 17], [1, 690, 122, 16], [1, 890, 138, 16], [1, 1080, 214, 16],
        [2, -20, 400, 17], [2, 40, 580, 18], [2, 160, 660, 18], [2, 340, 646, 17], [2, 500, 640, 16], [2, 660, 590, 16], [2, 770, 470, 15], [2, 880, 370, 15], [2, 1060, 306, 15], [2, 1240, 250, 15], [3, 60, 214, 16], [3, 300, 266, 16], [3, 520, 232, 15], [3, 760, 276, 14], [3, 980, 240, 14], [3, 1200, 214, 13], [3, 1380, 150, 13],
        [4, 40, 96, 13], [4, 260, 62, 12], [4, 520, 66, 12], [4, 760, 40, 11], [4, 960, -14, 10], [4, 1200, -56, 10], [4, 1900, -70, 10], [4, 2150, -40, 11], [4, 2340, 40, 12], [4, 2520, 92, 12],
        [5, 100, 96, 12], [5, 300, 78, 12], [5, 600, 96, 12], [5, 900, 74, 12], [5, 1200, 92, 12], [5, 1500, 72, 14], [5, 1730, 100, 16], [6, 24, 176, 18], [6, 76, 330, 20], [6, 82, 500, 22], [6, 116, 650, 25], [6, 236, 744, 28], [6, 440, 774, 30], [6, 680, 756, 32], [6, 850, 712, 35], [6, 946, 640, 37], [6, 992, 556, 38]] },
      { pts: [[6, 700, 756, 11], [6, 850, 802, 10.5], [6, 1010, 792, 9], [6, 1150, 744, 7], [6, 1270, 690, 5], [6, 1350, 640, 3.2], [6, 1400, 588, 1.8]] },
      { pts: [[7, 60, 930, 19], [7, 120, 862, 17], [7, 209, 806, 15], [7, 336, 782, 13.5], [7, 455, 756, 12.5], [7, 575, 692, 12], [7, 651, 566, 11], [7, 715, 420, 10], [7, 830, 328, 9.5], [7, 1030, 284, 9], [7, 1270, 262, 8], [7, 1497, 230, 7.5], [8, 130, 252, 7], [8, 270, 334, 6], [8, 370, 306, 4.6], [8, 440, 250, 3.2], [8, 492, 196, 1.8]] },
      { arc: .5, len: .8, pts: [[0, 905, 690, 20], [0, 1000, 728, 16], [0, 1120, 694, 13], [0, 1230, 706, 10], [0, 1340, 648, 7.5], [0, 1450, 656, 5], [0, 1530, 612, 2]] },
      { arc: .45, len: .8, pts: [[0, 958, 590, 19], [0, 936, 480, 15], [0, 984, 372, 12], [0, 956, 262, 9], [0, 1008, 172, 6], [0, 998, 92, 2.4]] },
      { arc: .4, len: .7, pts: [[0, 1120, 420, 15], [0, 1182, 312, 10], [0, 1160, 222, 8], [0, 1232, 132, 5], [0, 1260, 66, 2]] },
      { arc: .9, len: .7, pts: [[2, 640, 596, 9], [2, 740, 640, 7], [2, 850, 606, 5], [2, 960, 628, 2]] },
      { arc: .9, len: .6, pts: [[8, 130, 252, 5], [8, 210, 182, 4], [8, 290, 152, 3], [8, 370, 104, 1.6]] }],
    //        花   葉   果   黃
    season: [[0, 0, .86, 0, 0, 0], [2, 1140, .8, 0, 0, 0], [3, 230, .5, .1, 0, 0], [3, 440, .06, .8, .35, 0], [3, 880, 0, .85, .6, .1], [3, 1140, 0, .8, .6, 1], [3, 1440, 0, .6, .3, 1], [4, 500, 0, .55, .3, 1], [4, 1100, 0, .4, .1, 1], [5, 0, 0, .55, .25, .8], [5, 500, 0, .5, .16, .4], [5, 1600, 0, .35, 0, 0], [6, 200, .05, .05, 0, 0], [6, 860, .06, .05, 0, 0], [6, 1160, .5, .1, 0, 0], [7, 90, .4, .08, 0, 0], [7, 400, .75, .05, 0, 0], [8, 0, .95, 0, 0, 0]]
  };

  /* ── 今天在一年的哪一格 ── 用台灣的日期，分上、中、下旬。採收以清明為界，十二月下旬算進花季。
     標題底下用朱筆補一行小註，同一格的枝上停一隻鳥。沒有 JS 就只有整年的字 */
  var now = (function () {
    var t = new Date(Date.now() + 288e5), q = t.getUTCFullYear() % 100, m = t.getUTCMonth() + 1, d = t.getUTCDate(), x = d < 11 ? 0 : d < 21 ? 1 : 2,
        qm = Math.floor(q * .2422 + 4.81) - (q >> 2), c = $$('.tags>div'), i = m === 1 || m === 12 && x === 2 ? 0 : m === 3 && x === 2 || m === 4 && d < qm ? 1 : m === 4 ? 2 : m === 5 ? 4 : 5, e = document.createElement('small');
    if (!c[i]) return null; e.className = 'now'; e.append('今天是', document.createElement('br'), m === 4 && d === qm ? '清明' : ['一', '二', '三', '四', '五', '六', '七', '八', '九', '十', '十一', '十二'][m - 1] + '月' + '上中下'[x] + '旬');
    $('h3', c[i]).append(e); return { el: c[i], i: i };
  })();
  function perch() { // 鳥停在那一格標題的正上方，老枝伸一根小枝過去給牠站
    if (!now) return; var r = rel($('h3', now.el)); sp.perch = { x: r.x + r.w * .5 - (horiz ? 0 : 3), y: r.y - (horiz ? 14 : 11), s: horiz ? 1.2 : .92 };
  }
  function niao(q) {
    var z = 96, r = eng.perch(z, sp.k, q.s, -1), c = canvas({ x: q.x - z / 2, y: q.y - z * .74, pw: r.w, ph: r.h }, 'niao');
    c.getContext('2d').putImageData(new ImageData(r.px, r.w, r.h), 0, 0); paint.appendChild(c); q.el = c; sp.keep.push({ x: q.x - 34, y: q.y - 48, w: 68, h: 56, soft: 0 });
  }

  function rel(e) {
    var a = strip.getBoundingClientRect(), b = e.getBoundingClientRect();
    return { x: (b.left - a.left) / unit, y: (b.top - a.top) / unit, w: b.width / unit, h: b.height / unit };
  }
  function layout() {
    gen++; horiz = wide.matches; workers.forEach(function (w) { w.busy = false; }); paint.textContent = ''; tiles = [];
    var vh = stage.clientHeight; unit = horiz ? stage.clientHeight / 900 : 1;
    if (horiz) roll.style.height = Math.round(strip.offsetWidth - stage.clientWidth + innerHeight) + 'px'; else { roll.style.height = ''; strip.style.transform = ''; }
    var W = strip.offsetWidth / unit, H = horiz ? 900 : strip.offsetHeight, dpr = Math.min(devicePixelRatio || 1, 1.5);
    var k = horiz ? Math.min(unit * dpr, 1.5) : dpr;
    sp = { W: W, H: H, k: k, vert: !horiz, seed: 23, z: horiz ? 1 : .8, scenes: [], keep: [], buds: [], trunks: [], season: null };
    $$('.scene').forEach(function (e) { var r = rel(e); r.type = e.dataset.scene; sp.scenes.push(r); });
    $$((horiz ? '.t' : '.t:not(.tags,.tale),.tags>div,.tale>div') + ',h1,.call,.hint,.ask p,.no,.ln,.sign').forEach(function (e) { var r = rel(e); if (r.w && !e.closest('.slip')) { if (e.closest('#wujia .g2')) { r.soft = .55; r.m = 120; } if (e.closest('#mulu') && !e.matches('h2')) r.soft = 0; r.far = 3; sp.keep.push(r); } });
    if (!horiz) $$('article .scene').forEach(function (e) { var r = rel(e); r.x += 26; r.w -= 26; r.soft = 0; sp.keep.push(r); }); // 手機：小枝不要伸到鍋子、杯子上
    shelves();
    $$('.bud').forEach(function (e) { var r = rel(e); sp.buds.push({ x: r.x, y: r.y, el: e }); });
    if (horiz) {
      var at = secs.map(function (s) { return rel(s); }).map(function (r) { return W - r.x - r.w; });
      var wd = Math.max(1, .8 / unit); // 跟 CSS 的 --v 一樣
      sp.trunks = WIDE.trunks.map(function (t) { return { arc: t.arc, brk: t.brk, len: t.len, pts: t.pts.map(function (p) { return [W - at[p[0]] - p[1] * wd, p[2], p[3]]; }) }; });
      sp.season = WIDE.season.map(function (e) { return [at[e[0]] + e[1] * wd].concat(e.slice(2)); });
    }
    else narrow(W, H);
    perch(); geo = eng.build(sp); if (sp.perch) niao(sp.perch);
    sp.buds.forEach(function (b, i) { b.i = i; bud(b); });
    var step = horiz ? 640 : 600, tot = horiz ? W : H, n = Math.ceil(tot / step);
    for (var i = 0; i < n; i++) {
      var a = Math.round(i * step * k), b = Math.round(Math.min((i + 1) * step, tot) * k), o = Math.round((horiz ? H : W) * k);
      tiles.push(horiz ? { x: a / k, y: 0, pw: b - a, ph: o, m0: W - b / k, m1: W - a / k, st: 0 } : { x: 0, y: a / k, pw: o, ph: b - a, m0: a / k, m1: b / k, st: 0 });
    }
    head = calm.matches ? 1e8 : (horiz ? 560 : -40); tauSlow = performance.now(); started = false; last = 0;
    boot(); scroll(); feed(); sketch(); tick();
  }

  /* ── 淡墨起稿 ── 濃墨要在背景算一兩秒，先用很淡的一筆把枝條、花的位置鋪出來，墨再順著它長 */
  var draft = null, haze = null;
  function sketch() {
    var s = horiz ? .34 : .42, c = document.createElement('canvas'), x = c.getContext('2d');
    c.width = Math.ceil(sp.W * s); c.height = Math.ceil(sp.H * s); c.className = 'draft';
    c.style.cssText = 'left:0;top:0;width:' + sp.W * unit + 'px;height:' + sp.H * unit + 'px'; x.scale(s, s); x.lineCap = x.lineJoin = 'round'; x.strokeStyle = x.fillStyle = '#3F4D52';
    geo.wood.forEach(function (g) {
      for (var i = 2, p = g.p; i < p.length + 1; i += 2) { var a = p[i - 2], b = p[Math.min(i, p.length - 1)]; x.lineWidth = a[2] * 1.8; x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(b[0], b[1]); x.stroke(); }
    });
    x.globalAlpha = .4;
    geo.bloom.forEach(function (f) { x.beginPath(); if (f.t === 'l') x.ellipse(f.x + Math.cos(f.rot) * f.r * .5, f.y + Math.sin(f.rot) * f.r * .5, f.r * .5, f.r * .2, f.rot, 0, 7); else x.arc(f.x, f.y, f.r * (f.t === 'b' ? .6 : .8), 0, 7); x.fill(); });
    draft = c; paint.insertBefore(c, paint.firstChild); wait(true); haze = null;
    var r = sp.scenes.filter(function (e) { return e.type === 'hills'; })[0], q = horiz ? .3 : .45; if (!r || X > 40) return;
    var t = { x: r.x - 20, y: r.y - 60, pw: Math.round((r.w + 40) * q), ph: Math.round((r.h + (horiz ? 150 : 110)) * q) }, m = eng.base({ k: q, scenes: [r], keep: sp.keep }, t), v = document.createElement('canvas');
    v.width = t.pw; v.height = t.ph; v.className = 'haze'; v.style.cssText = 'left:' + t.x * unit + 'px;top:' + t.y * unit + 'px;width:' + t.pw / q * unit + 'px;height:' + t.ph / q * unit + 'px';
    v.getContext('2d').putImageData(new ImageData(m, t.pw, t.ph), 0, 0); paint.insertBefore(v, paint.firstChild); haze = { el: v, a: horiz ? sp.W - r.x - r.w : r.y, b: horiz ? sp.W - r.x : r.y + r.h };
  }
  function wait(on) { if (draft && draft.on !== on) { draft.on = on; draft.classList.toggle('on', on); } }

  /* 每一格商品要畫哪幾邊，寫在 CSS 的 --e（t 上板 b 下板 l r 柱），相鄰的板和柱接成一條 */
  function shelves() {
    var B = [], V = [], o = [], z = sp.z, low = 0;
    function join(L, p, a, b, k) {
      for (var i = 0; i < L.length; i++) { var q = L[i]; if (Math.abs(q.k - k) < 4 && a <= q.b + 14 && b >= q.a - 14) { L.splice(i, 1); return join(L, p, Math.min(a, q.a), Math.max(b, q.b), q.k); } }
      L.push({ k: k, a: a, b: b });
    }
    $$('.it').forEach(function (e) {
      var r = rel(e), m = rel($('img', e)), c = rel($('p', e)), n = rel($('.n', e)), cs = getComputedStyle(e), s = cs.getPropertyValue('--e'), st = cs.getPropertyValue('--st').trim(), ob = { x: m.x, y: m.y + m.h, w: m.w };
      m.soft = c.soft = n.soft = 0; c.far = 3; n.far = 10; sp.keep.push(m, c, n); if (!horiz) sp.keep.push({ x: r.x - 8, y: r.y, w: r.w + 16, h: r.h, soft: 0 });
      if (st === 'ji') sp.scenes.push({ type: 'ji', x: r.x, y: r.y + r.h, w: r.w, h: parseFloat(cs.getPropertyValue('--leg')), z: z, objs: [ob] });
      else if (st === 'zuo') sp.scenes.push({ type: 'zuo', late: 1, x: m.x - 8 * z, y: ob.y, w: m.w + 16 * z, h: r.y + r.h - ob.y, z: z, objs: [ob] });
      else o.push(ob);
      if (s.indexOf('b') > -1) join(B, 0, r.x, r.x + r.w, r.y + r.h); if (s.indexOf('t') > -1) join(B, 0, r.x, r.x + r.w, r.y);
      if (s.indexOf('l') > -1) join(V, 0, r.y, r.y + r.h, r.x); if (s.indexOf('r') > -1) join(V, 0, r.y, r.y + r.h, r.x + r.w);
      low = Math.max(low, r.y + r.h);
    });
    if (!B.length) return; var g = rel($('.goods')); $('.goods').classList.remove('inked'); shelf = horiz ? [sp.W - g.x - g.w, sp.W - g.x] : [g.y, g.y + g.h];
    sp.scenes.push({ type: 'rack', x: g.x, y: g.y, w: g.w, h: g.h, z: z, foot: horiz, objs: o, boards: B.map(function (q) { return { x0: q.a, x1: q.b, y: q.k }; }), posts: V.map(function (q) { return { x: q.k, y0: q.a, y1: q.b }; }) });
    sp.scenes.sort(function (a, b) { return (a.late || 0) - (b.late || 0); });
  }

  /* 手機：倒垂的梅枝，順著字的左邊往下長 */
  function narrow(W, H) {
    var S = secs.map(function (s) { return s.offsetTop; }), P = [], st = 80, n = Math.ceil(H / st), i, j, L = [], hw = function (y) { return 22 - 13 * y / H; };
    function lim(y) { // 這個高度附近，字和商品最左邊到哪裡
      var m = W * .62; sp.keep.forEach(function (q) { if (y > q.y - 46 && y < q.y + q.h + 46) m = Math.min(m, q.x); }); return m;
    }
    for (i = -1; i <= n; i++) { var y = i * st, w = hw(Math.max(0, y)); L.push(Math.min(W * (.13 + .075 * Math.sin(y / 210) + .03 * Math.sin(y / 97)), lim(y) - w * 2 - 6)); }
    for (i = 0; i <= n + 1; i++) {
      var s = 0, c = 0; for (j = -1; j <= 1; j++) if (L[i + j] != null) { s += L[i + j]; c++; }
      P.push([Math.max(-70, Math.min(L[i], s / c)), (i - 1) * st, hw(Math.max(0, (i - 1) * st))]);
    }
    P = P.filter(function (p) { return p[1] < H - 90; }); var e = P[P.length - 1]; e[2] = 6; P.push([e[0] + 14, H - 60, 3]);
    sp.trunks = [{ pts: P }];
    sp.season = [[0, .86, 0, 0, 0], [S[3], .7, 0, 0, 0], [S[3] + 220, .4, .2, 0, 0], [S[3] + 420, .05, .8, .5, 0], [S[3] + 760, 0, .8, .8, .3], [S[4], 0, .7, .6, 1], [S[5], 0, .7, .5, 1], [S[5] + 500, 0, .6, .2, .5], [S[6], 0, .3, 0, 0], [S[6] + 300, .05, .05, 0, 0], [S[7] - 300, .3, .1, 0, 0], [S[7], .7, 0, 0, 0], [S[8], .95, 0, 0, 0], [H, .95, 0, 0, 0]];
  }

  /* ── 背景運算 ── */
  function boot() {
    if (workers.length) { workers.forEach(function (w) { w.ready = 0; }); }
    else {
      var n = Math.min(3, Math.max(1, (navigator.hardwareConcurrency || 2) - 1));
      var src = InkEngine.toString() + ';var E=InkEngine(),s,g;onmessage=function(e){var d=e.data;if(d.sp){s=d.sp;g=d.geo;return}var b=E.base(s,d.t),l=E.live(s,g,d.t),t=[b.buffer];if(l)t.push(l.cnt.buffer,l.idx.buffer,l.col.buffer);postMessage({gen:d.gen,i:d.i,b:b,l:l},t)}';
      try {
        var url = URL.createObjectURL(new Blob([src], { type: 'text/javascript' }));
        for (var i = 0; i < n; i++) { var w = new Worker(url); w.onmessage = got; w.onerror = function (e) { e.preventDefault(); workers = []; tiles.forEach(function (t) { if (t.st === 1) t.st = 0; }); feed(); }; workers.push(w); }
      } catch (e) { workers = []; }
    }
    var plain = { W: sp.W, H: sp.H, k: sp.k, vert: sp.vert, z: sp.z, scenes: sp.scenes, keep: sp.keep };
    workers.forEach(function (w) { w.postMessage({ sp: plain, geo: geo }); });
  }
  function view() { var v = (horiz ? stage.clientWidth : innerHeight) / unit; return [X / unit, X / unit + v, v]; }
  function next() {
    var v = view(), c = (v[0] + v[1]) / 2, best = null, bd = 1e9;
    tiles.forEach(function (t, i) { if (t.st) return; var d = t.m1 > v[0] && t.m0 < v[1] ? t.m0 - 1e7 : Math.abs((t.m0 + t.m1) / 2 - c - v[2] * .12); // 畫面裡的先算，從卷首那一側算起
      if (d < bd) { bd = d; best = i; } });
    return best;
  }
  function feed() {
    if (!workers.length) { // 沒有 worker 就在主執行緒慢慢畫
      var i = next(); if (i == null) return; tiles[i].st = 1; var g = gen;
      setTimeout(function () { if (g !== gen) return; got({ data: { gen: g, i: i, b: eng.base(sp, tiles[i]), l: eng.live(sp, geo, tiles[i]) } }); }, 16); return;
    }
    workers.forEach(function (w) {
      if (w.busy) return; var i = next(); if (i == null) return;
      w.busy = true; tiles[i].st = 1; var t = tiles[i]; w.postMessage({ gen: gen, i: i, t: { x: t.x, y: t.y, pw: t.pw, ph: t.ph } });
    });
  }
  function canvas(t, cls) {
    var c = document.createElement('canvas'); c.width = t.pw; c.height = t.ph; if (cls) c.className = cls;
    c.style.cssText = 'left:' + t.x * unit + 'px;top:' + t.y * unit + 'px;width:' + t.pw / sp.k * unit + 'px;height:' + t.ph / sp.k * unit + 'px'; return c;
  }
  function got(e) {
    var d = e.data; if (this && this.postMessage && this !== window) this.busy = false;
    if (d.gen === gen) {
      var t = tiles[d.i], c = canvas(t, 'g'); c.getContext('2d').putImageData(new ImageData(d.b, t.pw, t.ph), 0, 0); paint.insertBefore(c, paint.firstChild); t.st = 2; t.base = c;
      if (shelf && tiles.every(function (q) { return q.st === 2 || q.m1 < shelf[0] || q.m0 > shelf[1]; })) { $('.goods').classList.add('inked'); shelf = null; }
      if (d.l) { t.l = d.l; t.pos = 0; t.cv = canvas(t); t.cx = t.cv.getContext('2d'); t.im = new ImageData(t.pw, t.ph); t.px = new Uint32Array(t.im.data.buffer); paint.appendChild(t.cv); }
      tick();
    }
    feed();
  }

  /* ── 枝條生長 ── */
  function grow() {
    tiles.forEach(function (t) {
      if (!t.l) return; var l = t.l, b = Math.floor((head - l.lo) / l.q), n = l.cnt.length - 1; if (b < 0) return; if (b > n) b = n;
      var to = l.cnt[b], i = t.pos; if (to <= i) return;
      var x0 = 1e9, x1 = -1, y0 = 1e9, y1 = -1, w = t.pw;
      for (; i < to; i++) { var q = l.idx[i], y = q / w | 0, x = q - y * w; t.px[q] = l.col[i]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
      t.pos = to; t.cx.putImageData(t.im, 0, 0, x0, y0, x1 - x0 + 1, y1 - y0 + 1);
      if (to >= l.idx.length) { t.l = t.im = t.px = null; }
    });
    sp.buds.forEach(function (b) { if (!b.on && head > b.b) { b.on = 1; b.el.classList.add('grown'); } });
    if (sp.perch && head > sp.perch.b) sp.perch.el.classList.add('on');
  }
  var raf = 0;
  function tick() { if (!raf) raf = requestAnimationFrame(frame); }
  function frame(now) {
    raf = 0; var v = view(), dt = Math.min(60, now - (last || now - 16)); last = now;
    var edge = 1e9, seen = true; tiles.forEach(function (t) { if (t.st === 2 || t.m1 <= v[0]) return; edge = Math.min(edge, t.m0); if (t.m0 < v[1]) seen = false; }); // edge：連續畫好到哪裡，枝條只長到那裡
    if (haze && tiles.every(function (t) { return t.st === 2 || t.m1 < haze.a || t.m0 > haze.b; })) { haze.el.classList.add('off'); haze = null; }
    if (!started) { started = edge >= v[0] + Math.min(v[2] * .9, 700) || now - tauSlow > 2500; if (started) tauSlow = now; }
    if (!seen) wait(true);
    if (calm.matches) { grow(); if (seen) wait(false); return; }
    if (started) {
      target = v[0] + v[2] * (horiz ? .92 : .86); if (v[1] >= (horiz ? sp.W : sp.H) - 4) target += v[2] * .8 + 900;
      if (target > head + v[2] * 1.7) head = target - v[2] * 1.05;
      var lim = Math.min(target, edge);
      if (lim > head) { var tau = now - tauSlow < 1800 && v[0] < 40 ? 520 : 170; head += Math.max((lim - head) * (1 - Math.exp(-dt / tau)), .5); }
      grow(); if (seen && head > Math.min(target, v[1]) - v[2] * .06) wait(false);
    }
    if (!started || lim > head + .5) tick(); else last = 0;
  }

  /* ── 花苞 ── */
  function bud(b) {
    var el = b.el, btn = $('button', el), sz = 100, k = 2, c = $('canvas', btn) || btn.appendChild(document.createElement('canvas')), cx = c.getContext('2d');
    c.width = c.height = sz * k; c.style.cssText = 'left:-20px;top:-20px;right:auto;bottom:auto;width:' + sz + 'px;height:' + sz + 'px'; el.classList.remove('grown'); b.on = 0;
    if (b.b == null) b.b = 0;
    var A = eng.single('bud', sz, k, { seed: 31 + b.i * 13, r: 17, rot: b.rot || 0 }), F = null, im = new ImageData(A.w, A.h);
    if (!el.classList.contains('open')) { im.data.set(A.px); cx.putImageData(im, 0, 0); }
    b.flower = function (now) {
      F = F || eng.single('flower', sz, k, { seed: 57 + b.i * 29, r: 33, rot: b.i });
      var t0 = 0, done = 0, src = new Uint32Array(F.px.buffer), D = new Uint32Array(im.data.buffer);
      if (calm.matches || now) { im.data.set(F.px); cx.putImageData(im, 0, 0); return; }
      (function f(t) {
        t0 = t0 || t; var h = (t - t0) / 700 * 118; for (var i = 0; i < src.length; i++) if (F.B[i] < h) D[i] = src[i];
        cx.putImageData(im, 0, 0); if (h < 125) requestAnimationFrame(f);
      })(performance.now());
    };
    if (el.classList.contains('open')) b.flower(true);
    btn.onclick = function () {
      var show = !el.classList.contains('show'); shut(); if (!el.classList.contains('open')) { el.classList.add('open'); b.flower(); }
      if (show) place(el); el.classList.toggle('show', show); btn.setAttribute('aria-expanded', show);
    };
  }
  function place(el) {
    var s = $('.slip', el), o = el.getBoundingClientRect(), S = strip.getBoundingClientRect(), x = o.left, y = o.top, w = s.offsetWidth, h = s.offsetHeight,
        L = horiz ? $('#spool').offsetWidth + 12 : S.left + 8, R = horiz ? stage.clientWidth - 14 : S.right - 10, T = horiz ? 30 : nav.offsetHeight + 8, B = innerHeight - (horiz ? 66 : 68),
        low = 1e9, t, l, up;
    [[x + 24 - w, y + 46], [x - 24, y + 46], [x + 24 - w, y - 46 - h], [x - 24, y - 46 - h], [x - 46 - w, B - h], [x + 46, B - h]].forEach(function (p, i) { // 上下左右各試一次，挑蓋到最少字的
      var a = Math.max(L, Math.min(p[0], R - w)), b = Math.max(T, Math.min(p[1], B - h)), c = i * 40 + (Math.abs(b - p[1]) > 2 || i > 3 && Math.abs(a - p[0]) > 2 ? 9e4 : 0);
      sp.keep.forEach(function (q) { var X0 = S.left + q.x * unit, Y0 = S.top + q.y * unit; c += Math.max(0, Math.min(a + w, X0 + q.w * unit) - Math.max(a, X0)) * Math.max(0, Math.min(b + h, Y0 + q.h * unit) - Math.max(b, Y0)); });
      if (c < low) { low = c; l = a; t = b; up = i === 2 || i === 3; }
    });
    s.style.left = l - x + 'px'; s.style.top = t - y + 'px'; s.style.right = s.style.bottom = 'auto'; el.classList.toggle('up', !!up);
  }
  function shut() { $$('.bud.show').forEach(function (e) { e.classList.remove('show'); $('button', e).setAttribute('aria-expanded', 'false'); }); }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') shut();
    if (!horiz || e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === 'ArrowLeft') { go(X + 260); e.preventDefault(); } if (e.key === 'ArrowRight') { go(X - 260); e.preventDefault(); }
  });

  /* ── 捲動 ── */
  function max() { return strip.offsetWidth - stage.clientWidth; }
  function off(s) { return horiz ? Math.min(max(), Math.max(0, strip.offsetWidth - s.offsetLeft - s.offsetWidth)) : s.offsetTop + roll.offsetTop - nav.offsetHeight; }
  function go(y, jump) { cancelAnimationFrame(fl); scrollTo({ top: y, behavior: jump || calm.matches ? 'instant' : 'smooth' }); }
  function scroll() {
    X = horiz ? Math.min(max(), Math.max(0, scrollY)) : Math.max(0, scrollY - roll.offsetTop); if (horiz) strip.style.transform = 'translate3d(' + X + 'px,0,0)';
    var m = horiz ? stage.clientWidth * .5 : innerHeight * .45, cur = 0, O = secs.map(function (s) { return horiz ? strip.offsetWidth - s.offsetLeft - s.offsetWidth : s.offsetTop; });
    O.forEach(function (o, i) { if (o <= X + m) cur = i; }); if (horiz && X > max() - 6) cur = secs.length - 1;
    links.forEach(function (a, i) { if (i === cur) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    var n = secs.length, a = Math.min(O[cur], max()), b = cur < n - 1 ? O[cur + 1] : strip.offsetWidth, f = Math.min(1, Math.max(0, (X + m - O[cur]) / (b - O[cur] || 1)));
    if (innerWidth === W0) here = X > 4 ? [cur, f] : null;
    if (horiz) { var p = X >= max() - 2 ? 1 : (cur + f) / n; nav.style.setProperty('--p', p); $('#spool').style.setProperty('--p', X / max()); }
    tick();
  }
  addEventListener('scroll', scroll, { passive: true });
  var pics = $$('.it img'), mulu = $('#mulu');
  function early() { var d = (horiz ? strip.offsetWidth - mulu.offsetLeft - mulu.offsetWidth : mulu.offsetTop) - X; if (!pics.length || d > 3 * (horiz ? stage.clientWidth : innerHeight)) return; pics.forEach(function (i) { i.loading = 'eager'; }); pics = []; }
  addEventListener('scroll', early, { passive: true });
  stage.addEventListener('dragstart', function (e) { if (horiz) e.preventDefault(); });
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="#"]'); if (!a) return; var s = $(a.getAttribute('href')); if (!s) return;
    e.preventDefault(); go(off(s)); history.replaceState(null, '', a.getAttribute('href')); if (a.className === 'skip') $('.c1 .call').focus({ preventScroll: true });
  });
  stage.addEventListener('focusin', function (e) { // 鍵盤移到畫外的連結時，把畫捲過去
    if (!horiz || !e.target.matches(':focus-visible')) return; var r = e.target.getBoundingClientRect(), w = stage.clientWidth;
    if (r.left < 130 || r.right > w - 40) go(X + w / 2 - (r.left + r.right) / 2, true);
  });
  addEventListener('wheel', function (e) { cancelAnimationFrame(fl); if (horiz && Math.abs(e.deltaX) > Math.abs(e.deltaY)) { e.preventDefault(); scrollBy({ top: -e.deltaX, behavior: 'instant' }); } }, { passive: false });
  // 拖曳：抓著紙走，放開帶一點慣性
  var dr = null, fl = 0;
  stage.addEventListener('pointerdown', function (e) {
    cancelAnimationFrame(fl); if (!horiz || e.button || e.target.closest('a,button') || (e.pointerType === 'mouse' && e.target.closest('p,h1,h2,h3'))) return;
    dr = { x: e.clientX, y: scrollY, id: e.pointerId, v: 0, l: e.clientX, t: e.timeStamp };
  });
  addEventListener('pointermove', function (e) {
    if (!dr || e.pointerId !== dr.id) return; if (!dr.on) { if (Math.abs(e.clientX - dr.x) < 6) return; dr.on = 1; stage.classList.add('drag'); }
    var dt = Math.max(1, e.timeStamp - dr.t); dr.v = dr.v * .6 + (e.clientX - dr.l) / dt * .4; dr.l = e.clientX; dr.t = e.timeStamp; scrollTo({ top: dr.y + e.clientX - dr.x, behavior: 'instant' });
  });
  function end(e) {
    if (!dr) return; var v = e.timeStamp - dr.t > 90 ? 0 : dr.v * 16; dr = null; stage.classList.remove('drag'); if (calm.matches) return;
    (function f() { if (Math.abs(v) < .4) return; scrollBy({ top: v, behavior: 'instant' }); v *= .94; fl = requestAnimationFrame(f); })();
  }
  addEventListener('pointerup', end); addEventListener('pointercancel', end);
  document.addEventListener('pointerdown', function (e) { if (!e.target.closest(horiz ? '.bud' : '.bud button')) shut(); }); // 手機的紙條會蓋住字和別的花苞，點它就收

  /* ── 紙紋 ── */
  (function () {
    var n = 320, c = document.createElement('canvas'), x = c.getContext('2d'), im, i; c.width = c.height = n; im = x.createImageData(n, n);
    for (i = 0; i < n * n; i++) { var v = Math.random(); im.data[i * 4] = im.data[i * 4 + 1] = v < .5 ? 60 : 255; im.data[i * 4 + 2] = v < .5 ? 66 : 255; im.data[i * 4 + 3] = Math.abs(v - .5) * 17; }
    x.putImageData(im, 0, 0);
    for (i = 0; i < 90; i++) { var a = Math.random() * 7, px = 20 + Math.random() * 280, py = 20 + Math.random() * 280, l = 6 + Math.random() * 16; x.strokeStyle = i % 3 ? 'rgba(255,255,255,.5)' : 'rgba(70,84,84,.09)'; x.lineWidth = .7; x.beginPath(); x.moveTo(px, py); x.quadraticCurveTo(px + Math.cos(a) * l * .5 + 4, py + Math.sin(a) * l * .5, px + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke(); }
    strip.style.backgroundImage = 'url("' + c.toDataURL() + '")'; strip.style.backgroundSize = n + 'px';
  })();

  var W0 = 0, H0 = 0, rz;
  function fit() {
    if (innerWidth === W0 && (Math.abs(innerHeight - H0) < 140 && !wide.matches || innerHeight === H0)) return; // 手機網址列收合不重畫
    var at = here; W0 = innerWidth; H0 = innerHeight; layout(); if (!at) return;
    var s = secs[at[0]], o = horiz ? strip.offsetWidth - s.offsetLeft - s.offsetWidth : s.offsetTop, z = horiz ? s.offsetWidth : s.offsetHeight; // 換尺寸以後回到同一段的同一個位置
    go(Math.max(0, o + z * at[1] - (horiz ? stage.clientWidth * .5 : innerHeight * .45)) + (horiz ? 0 : roll.offsetTop), true);
  }
  addEventListener('hashchange', function () { var s = location.hash.length > 1 && document.getElementById(location.hash.slice(1)); if (s) go(off(s), true); });
  addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(fit, 180); });
  function start() { fit(); if (location.hash && $(location.hash)) go(off($(location.hash)), true); }
  if (document.fonts && document.fonts.load) Promise.race([Promise.all([document.fonts.load('20px Kai', '梅'), document.fonts.load('20px Brush', '梅'), document.fonts.load('700 20px Kai', '梅')]), new Promise(function (r) { setTimeout(r, 1200); })]).then(start, start); else start();
})();
