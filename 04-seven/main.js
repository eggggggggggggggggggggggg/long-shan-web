/* 換色：海報疊在同一個位置，下一張從一個硬邊形狀裡露出來。
   圓、十字、四條、斜邊、皺梅、一滴、九格色票，形狀都來自那一張的內容。 */
(function () {
  var root = document.documentElement, on = root.classList.contains('js');
  var leaves = [].slice.call(document.querySelectorAll('.leaf'));
  var chips = [].slice.call(document.querySelectorAll('.chip'));
  var goods = leaves.length - 1, phone = document.getElementById('phone');
  var flood = document.querySelector('.flood'), theme = document.querySelector('meta[name=theme-color]');
  var S = leaves.map(function (el) { return { el: el, run: el.firstElementChild, poster: el.querySelector('.poster'), top: 0, T: 0, h: 0, state: -1 }; });
  var list = document.querySelector('.list'), blocks = [].slice.call(document.querySelectorAll('.list,.p8 section,.phone'));
  var V = 0, W = 0, hold = 0, cur = -1, mark = '', ticking = false, spot = null;

  function clamp(n) { return n < 0 ? 0 : n > 1 ? 1 : n; }
  function rect(x, y, w, h) { return 'M' + x + ' ' + y + 'h' + w + 'v' + h + 'h' + -w + 'Z'; }
  function far(x, y) { return Math.hypot(Math.max(x, W - x), Math.max(y, V - y)); }

  function layout() {
    var probe = document.createElement('div');
    probe.style.cssText = 'position:absolute;visibility:hidden;height:100vh;height:100lvh';
    document.body.appendChild(probe); V = probe.offsetHeight; probe.remove();
    W = S[0].poster.offsetWidth;
    if (!on) return;
    var y = 0;
    hold = V * 0.55; /* 每張海報停住多久才開始換下一種顏色 */
    S.forEach(function (s, i) { s.T = i ? V * 0.6 : 0; s.h = s.poster.offsetHeight; });
    S.forEach(function (s, i) {
      var nx = S[i + 1];
      s.top = y;
      s.run.style.height = s.h + s.T + 'px';
      s.run.style.top = V - s.h - s.T + 'px';
      s.el.style.height = s.h + s.T + (nx ? hold + nx.T : 0) + 'px';
      s.el.style.marginTop = i ? -(V + s.T) + 'px' : 0;
      y += s.T + (s.h - V) + hold;
    });
  }

  /* 上一張的梅子在畫面上的位置 */
  function plumOf(i) {
    var p = S[i - 1].poster, el = p.querySelector('.plum'), a = el.getBoundingClientRect(), b = p.getBoundingClientRect();
    return [a.left + a.width / 2 - b.left, Math.min(V * 0.98, Math.max(V * 0.04, a.top + a.height / 2))];
  }
  function blob(fn, c, k) {
    var d = '';
    for (var i = 0; i < 144; i++) { var q = fn(2 * Math.PI * i / 144); d += (i ? 'L' : 'M') + (c[0] + q[0] * k).toFixed(1) + ' ' + (c[1] + q[1] * k).toFixed(1); }
    return d + 'Z';
  }
  var shapes = [null,
    function circle(p) {
      var c = plumOf(1), r = far(c[0], c[1]) * Math.pow(p, 1.5) * 1.02;
      return 'M' + (c[0] - r) + ' ' + c[1] + 'a' + r + ' ' + r + ' 0 1 0 ' + 2 * r + ' 0a' + r + ' ' + r + ' 0 1 0 ' + -2 * r + ' 0Z';
    },
    function ten(p) { /* 照筆順：先橫、再豎，然後撐開 */
      var b = S[2].poster.getBoundingClientRect(), h = S[2].poster.querySelector('.h').getBoundingClientRect(), v = S[2].poster.querySelector('.v').getBoundingClientRect();
      var a = clamp(p / 0.25), d = clamp((p - 0.25) / 0.25), e = clamp((p - 0.5) / 0.5);
      var y0 = (h.top - b.top) * (1 - e), y1 = h.bottom - b.top + (V - (h.bottom - b.top)) * e;
      var x0 = (v.left - b.left) * (1 - e), x1 = v.right - b.left + (W - (v.right - b.left)) * e;
      return rect(0, y0, W * a, y1 - y0) + (d ? rect(x0, 0, x1 - x0, V * d) : '');
    },
    function four(p) { /* 四年，四條 */
      var d = '', w = W / 4;
      for (var i = 0; i < 4; i++) d += rect(Math.floor(i * w), 0, Math.ceil(w) + 1, V * clamp((p - i * 0.2) / 0.4));
      return d;
    },
    function slant(p) { /* 順著斜字的方向推過去 */
      var a = (parseFloat(getComputedStyle(S[4].poster).getPropertyValue('--a')) || -20) * Math.PI / 180;
      var x = Math.cos(a), y = Math.sin(a), lo = y * V, s = lo + (x * W - lo) * p, L = (W + V) * 2;
      var e = [x * s, y * s];
      return 'M' + (e[0] - y * L) + ' ' + (e[1] + x * L) + 'L' + (e[0] + y * L) + ' ' + (e[1] - x * L) + 'L' + (e[0] + y * L - x * L) + ' ' + (e[1] - x * L - y * L) + 'L' + (e[0] - y * L - x * L) + ' ' + (e[1] + x * L - y * L) + 'Z';
    },
    function wrinkled(p) {
      var c = plumOf(5);
      return blob(function (t) {
        var r = (0.86 + 0.14 * Math.pow(Math.abs(Math.sin(4.5 * t + 0.35 * Math.sin(2 * t))), 0.55)) * (1 + 0.035 * Math.sin(2 * t + 1));
        return [r * Math.sin(t), -r * Math.cos(t)];
      }, c, far(c[0], c[1]) * 1.22 * Math.pow(p, 1.5));
    },
    function drop(p) {
      var c = plumOf(6);
      return blob(function (t) { return [1.02 * Math.sin(t) * Math.pow(Math.sin(t / 2), 1.7), -1.02 * Math.cos(t) - 0.35]; }, c, far(c[0], c[1]) * 1.9 * Math.pow(p, 1.7));
    },
    function swatches(p) { /* 九格色票一格一格往外長：電腦往右，手機往下 */
      var d = '', n = chips.length, wide = innerWidth > 860;
      for (var i = 0; i < n; i++) {
        var k = clamp((p - i * 0.075) / 0.4), a = Math.floor(i * (wide ? innerHeight : W) / n), b = i === n - 1 ? (wide ? V : W) : Math.ceil((i + 1) * (wide ? innerHeight : W) / n);
        d += wide ? rect(0, a, W * k, b - a) : rect(a, 0, b - a, V * k);
      }
      return d;
    }
  ];

  function settled(i) { return on ? S[i].top + S[i].T : S[i].el.getBoundingClientRect().top + pageYOffset; }

  function paint() {
    ticking = false;
    var y = window.pageYOffset, now = 0;
    S.forEach(function (s, i) {
      if (!on) { if (s.el.getBoundingClientRect().top < V * 0.5) now = i; return; }
      if (!i) return;
      var p = clamp((y - s.top) / s.T), k = p <= 0 ? 0 : p > 0.998 ? 1 : p;
      if (k > 0.55) now = i;
      if (k === s.state) return;
      s.state = k;
      var c = k === 1 ? 'none' : k === 0 ? 'inset(0 0 100% 0)' : 'path("' + shapes[i](k) + '")';
      s.poster.style.clipPath = c; s.poster.style.webkitClipPath = c;
    });
    var at = now === goods && phone.getBoundingClientRect().top < V * 0.5 ? '#phone' : '#' + S[now].el.id;
    if (at !== mark) {
      cur = now; mark = at;
      chips.forEach(function (c) { if (c.getAttribute('href') === at) c.setAttribute('aria-current', 'true'); else c.removeAttribute('aria-current'); });
      theme.content = getComputedStyle(S[now].poster).backgroundColor;
    }
    /* 價目表跟色票連成一條的時候，style.css 會先收起色票的名字 */
    var l = list.getBoundingClientRect();
    root.classList.toggle('on-list', (on ? S[goods].state > 0 : l.top < V * 0.5) && l.bottom > V * 0.5);
    /* 記住現在看到目錄的哪一塊，轉手機或改視窗大小時才回得來 */
    spot = null;
    if (now === goods) blocks.forEach(function (b) {
      var r = b.getBoundingClientRect(), at = V * 0.4;
      if (r.top <= at && r.bottom > at) spot = { el: b, k: (at - r.top) / r.height };
    });
  }
  function ask() { if (!ticking) { ticking = true; requestAnimationFrame(paint); } }

  function jump(y) { window.scrollTo(0, Math.ceil(y - 0.01)); paint(); }

  /* 點色票：那一格先長成整面，再硬切到那張海報 */
  function go(i, from, to, land, color) {
    var done = function () { jump(to ? to() : settled(i)); if (land) land(); };
    if (!on || !from || !flood.animate || i === cur) return done();
    var r = from.getBoundingClientRect(), w = innerWidth, h = innerHeight;
    flood.style.background = color || getComputedStyle(S[i].poster).backgroundColor;
    flood.style.display = 'block';
    var a = flood.animate([
      { clipPath: 'inset(' + r.top + 'px ' + (w - r.right) + 'px ' + (h - r.bottom) + 'px ' + r.left + 'px)' },
      { clipPath: 'inset(' + (w > 860 ? r.top : 0) + 'px 0px ' + (w > 860 ? h - r.bottom : 0) + 'px ' + (w > 860 ? 0 : r.left) + 'px ' + ')', offset: 0.5 },
      { clipPath: 'inset(0px 0px 0px 0px)' }
    ], { duration: 360, easing: 'cubic-bezier(.7,0,.2,1)' });
    var end = function () { done(); flood.style.display = 'none'; };
    a.onfinish = end; a.oncancel = end;
  }

  function indexOf(hash) { for (var i = 0; i < S.length; i++) if ('#' + S[i].el.id === hash) return i; return -1; }
  /* 海報裡面的某一段（電話、價目的某一塊顏色）在頁面上的位置 */
  function inside(el) {
    var bar = innerWidth <= 860 ? 52 : 0, i = leaves.indexOf(el.closest('.leaf'));
    if (!on) return el.getBoundingClientRect().top + pageYOffset - bar;
    return settled(i) + el.getBoundingClientRect().top - S[i].poster.getBoundingClientRect().top - bar;
  }
  function byHash(hash, from) {
    var i = indexOf(hash), el = hash.length > 1 && document.getElementById(hash.slice(1)), leaf = el && el.closest('.leaf');
    if (!leaf) return false;
    /* 鍵盤焦點跟著到目的地，下一次按 Tab 才會從那裡往下走 */
    var land = from && function () { el.tabIndex = -1; el.focus({ preventScroll: true }); };
    if (i >= 0) go(i, from, null, land);
    else { /* 海報上「看定價」的那顆梅子，長成目錄那一塊的顏色。色票長成自己的顏色 */
      var dot = from && from.querySelector('.dot'), to = dot && from.className === 'to', chip = from && from.closest('.bar') && from;
      go(leaves.indexOf(leaf), to ? dot : chip, function () { return inside(el); }, land, (to || chip) && getComputedStyle(to ? el : chip).backgroundColor);
    }
    return true;
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]'), p = e.target.closest && e.target.closest('[data-go]');
    if (p) return go(indexOf('#' + p.dataset.go), p);
    if (a && byHash(a.getAttribute('href'), a)) {
      e.preventDefault();
      history.replaceState(null, '', a.getAttribute('href'));
      if (a.className === 'skip') document.querySelector('.num').focus({ preventScroll: true });
    }
  });

  /* 用鍵盤走到還沒翻開的海報時，直接切過去 */
  document.addEventListener('focusin', function (e) {
    if (!on || e.target.tabIndex < 0) return;
    var leaf = e.target.closest('.leaf'); if (!leaf) return;
    var s = S[leaves.indexOf(leaf)], y = pageYOffset, lo = s.top + s.T;
    var inP = e.target.getBoundingClientRect().top - s.poster.getBoundingClientRect().top;
    var want = lo + Math.min(s.h - V, Math.max(0, inP - V * 0.5));
    if (y < lo || y > lo + s.h - V + hold || e.target.getBoundingClientRect().bottom > innerHeight || e.target.getBoundingClientRect().top < 0) jump(want);
  });

  /* 翻頁鍵、空白鍵：一次翻到下一張停好的海報，不停在換色中途。比畫面高的海報先捲到底再翻，目錄照原本的捲法 */
  var aim = 0, aimed = 0;
  document.addEventListener('keydown', function (e) {
    var d = e.key === 'PageDown' ? 1 : e.key === 'PageUp' ? -1 : e.key === ' ' ? (e.shiftKey ? -1 : 1) : 0;
    if (!on || !d || e.ctrlKey || e.altKey || e.metaKey || e.defaultPrevented) return;
    var y = Date.now() - aimed < 700 ? aim : pageYOffset, i = goods, to;
    while (i && settled(i) > y + 2) i--;
    var top = settled(i), end = top + S[i].h - V, far = V * 0.85;
    if (d > 0) {
      if (i === goods) return;
      to = y < end - 2 ? Math.min(end, y + far) : settled(i + 1);
    } else {
      if (i === goods && y - far > top) return;
      to = y > end + 2 && i < goods ? end : y > top + 2 ? Math.max(top, y - far) : i ? settled(i - 1) + S[i - 1].h - V : 0;
    }
    e.preventDefault();
    aim = Math.ceil(to - 0.01); aimed = Date.now();
    window.scrollTo({ top: aim, behavior: 'smooth' });
  });

  function relayout(resized) {
    var i = Math.max(cur, 0), rel = on && cur >= 0 ? pageYOffset - settled(i) : 0, at = spot;
    layout(); S.forEach(function (s) { s.state = -1; });
    if (!on || cur <= 0) return paint();
    if (at) {
      var p = S[goods].poster.getBoundingClientRect().top, r = at.el.getBoundingClientRect();
      return jump(settled(goods) + Math.max(0, r.top - p + at.k * r.height - V * 0.4));
    }
    jump(settled(i) + (resized ? Math.max(0, Math.min(rel, S[i].h - V)) : rel));
  }
  layout(); paint();
  if (location.hash) byHash(location.hash);
  addEventListener('scroll', ask, { passive: true });
  addEventListener('load', function () { relayout(); if (location.hash) byHash(location.hash); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { relayout(); });
  var lw = innerWidth, lh = innerHeight;
  addEventListener('resize', function () {
    if (innerWidth === lw && innerWidth <= 860 && Math.abs(innerHeight - lh) < 140) return; /* 手機網址列伸縮 */
    lw = innerWidth; lh = innerHeight; relayout(true);
  });
})();
