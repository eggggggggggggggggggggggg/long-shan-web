/* 小青梅沿著路線滾下山。路線的轉折點畫在每一頁的 SVG 裡（.w），停留點是 .k。 */
(function () {
  'use strict';
  var root = document.documentElement, book = document.getElementById('book');
  var scenes = [].slice.call(document.querySelectorAll('.scene'));
  var bubble = document.getElementById('bubble'), roller = document.getElementById('roller');
  var portrait = window.matchMedia('(max-aspect-ratio: 1/1), (max-width: 700px)');
  var rolling = root.classList.contains('js');
  var S = window.PLUM_STATES, said = {}, bubbleTimer, bubbleY = 0;

  function lineFor(i) {
    var l = scenes[i].getAttribute('data-say').split('|'); said[i] = (said[i] === undefined ? -1 : said[i]) + 1;
    return l[said[i] % l.length];
  }
  /* 每一行字在頁面上的位置。小青梅、它走過的點點、對話泡泡都要閃開這些地方。
     more：泡泡另外還要閃開書名、招牌、罐子標籤、書籤和角落的切換列。 */
  function textBoxes(more) {
    var sy = window.pageYOffset, out = [], rg = document.createRange();
    [].forEach.call(document.querySelectorAll('.say h2,.say p,.picks li,.rainnote,.say svg,.say .btn,#goods h2,#goods .intro p,#goods h3,#goods .tag p'), function (e) {
      var whole = e.tagName === 'svg' || e.className === 'btn' || e.className === 'btn b2', l;
      if (whole) l = [e.getBoundingClientRect()]; else { rg.selectNodeContents(e); l = rg.getClientRects(); }
      [].forEach.call(l, function (q) { if (q.width > 2 && q.height > 2) out.push([q.left, q.top + sy + q.height * .1, q.right, q.bottom + sy - q.height * .1]); });
    });
    if (more) [].forEach.call(document.querySelectorAll('.title span,.scene .land text,.marks a,body>div[style*="fixed"]'), function (e) {
      var q = e.getBoundingClientRect(); if (q.width > 2 && getComputedStyle(e).visibility !== 'hidden') out.push([q.left, q.top + sy, q.right, q.bottom + sy]);
    });
    return out;
  }
  function gap(T, x, y) {                    // 這一點離最近的字有多遠
    var m = 1e4; for (var i = 0; i < T.length; i++) { var t = T[i], dy = Math.max(t[1] - y, 0, y - t[3]); if (dy < m) m = Math.min(m, Math.hypot(Math.max(t[0] - x, 0, x - t[2]), dy)); } return m;
  }
  /* x，y：說話的梅子在頁面上的位置。台詞裡的 ~ 是可以斷成兩行的地方：
     一行和兩行都在梅子四周試一圈，挑不蓋字、不出畫面、離梅子最近的那個。 */
  function speak(line, x, y, r) {
    var part = line.split('~'), vw = root.clientWidth, T = textBoxes(true), top = window.pageYOffset + 6, bot = top + window.innerHeight - 12, best;
    bubble.className = '';
    (part[1] ? [part.join(''), part.join('\n')] : part).forEach(function (txt, v) {
      bubble.textContent = txt; var bw = bubble.offsetWidth, bh = bubble.offsetHeight, C = [];
      [14, 44].forEach(function (g) { [y - r * .55 - bh, y - bh * .5, y - r * .9 - bh, y - r * 1.3 - bh, y - bh * .2, y + r * .2, y - r * 1.8 - bh, y - r * 2.3 - bh].forEach(function (t, i) { C.push(['', x + r + g, t, g + i * 6], ['flip', x - r - g - bw, t, g + 3 + i * 6]); }); });
      [0, -8, 13, 26, 41, 56, 73, 90, 110, 130, 152, 175, 200].forEach(function (k) { [.3, .5, .72, .14, .86, 0, 1].forEach(function (f, i) { C.push(['up', x - bw * f, y - r * 1.6 - bh - k, 24 + Math.abs(k) * 3 + i * 2], ['down', x - bw * f, y + r * 1.2 + 12 + k, 32 + Math.abs(k) * 3 + i * 2]); }); });
      C.forEach(function (c) {
        var bx = Math.max(8, Math.min(vw - 8 - bw, c[1])), by = c[2], hit = c[3] + v * 30 + (Math.max(0, top - by) + Math.max(0, by + bh - bot)) * 60;
        T.forEach(function (t) { var o = Math.max(0, Math.min(bx + bw + 4, t[2]) - Math.max(bx - 4, t[0])) * Math.max(0, Math.min(by + bh + 4, t[3]) - Math.max(by - 4, t[1])); if (o) hit += 300 + o * 2; });   // 擦到一點點也算蓋到
        hit += Math.max(0, Math.min(bx + bw, x + r * .9) - Math.max(bx, x - r * .9)) * Math.max(0, Math.min(by + bh, y + r * .9) - Math.max(by, y - r * .9));
        if (!best || hit < best[0]) best = [hit, c[0], bx, by, txt, bw];
      });
    });
    bubble.textContent = best[4];
    bubble.style.setProperty('--tip', Math.max(20, Math.min(best[5] - 20, x - best[2])) + 'px');
    bubble.style.transform = 'translate(' + best[2] + 'px,' + best[3] + 'px)';
    bubble.className = 'on ' + best[1]; bubbleY = window.pageYOffset;
    clearTimeout(bubbleTimer); bubbleTimer = setTimeout(hush, 3400);
  }
  function pokeable(g, box, lines, say) {    // 不會滾的梅子：也可以戳
    var n = 0, svg = g.closest('svg'); if (svg === g) svg = null; else svg.removeAttribute('aria-hidden');
    g.removeAttribute('aria-hidden'); g.setAttribute('role', 'button'); g.setAttribute('tabindex', '0');
    g.addEventListener('mousedown', function (e) { e.preventDefault(); });      // 用點的不要留下焦點框，鍵盤才有
    function poke() { if (say) return say(lines[n++ % lines.length]); var b = box.getBoundingClientRect(); speak(lines[n++ % lines.length], b.left + b.width / 2, b.top + b.height / 2 + window.pageYOffset, b.width / 2); }
    g.addEventListener('click', poke);
    g.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); poke(); } });
  }
  function hush() { bubble.classList.remove('on'); }

  /* 到架子和大人區，書籤只留「打電話」 */
  if ('IntersectionObserver' in window) {
    var seen = {}, io = new IntersectionObserver(function (l) {
      l.forEach(function (e) { seen[e.target.id] = e.isIntersecting; });
      document.body.classList.toggle('atend', !!(seen.goods || seen.grownups));
    }, { rootMargin: '0px 0px -45% 0px' });
    io.observe(document.getElementById('goods')); io.observe(document.getElementById('grownups'));
  }
  /* 手機：往下捲時收起「大人看這裡」 */
  var lastY = window.pageYOffset;
  window.addEventListener('scroll', function () {
    var y = window.pageYOffset; if (Math.abs(y - lastY) < 8 && y > 40) return;
    document.body.classList.toggle('down', y > lastY && y > 40); lastY = y;
  }, { passive: true });
  /* 棚頂上那三顆：台詞說在旁邊那個泡泡裡，說完換回原來的提示 */
  var tip = document.getElementById('tip'), tip0 = tip.innerHTML, tipTimer;
  [].forEach.call(document.querySelectorAll('.cast'), function (g) {
    var face = g.querySelector('.ch'), mood = face.getAttribute('data-mood');
    g.setAttribute('aria-label', '戳一下' + g.getAttribute('data-name'));
    pokeable(g, g, g.getAttribute('data-say').split('|'), function (line) {
      tip.textContent = line; clearTimeout(tipTimer); tipTimer = setTimeout(function () { tip.innerHTML = tip0; }, 3400);
      if (mood !== 'sleep') { face.setAttribute('data-mood', 'oh'); setTimeout(function () { face.setAttribute('data-mood', mood); }, 750); }
      if (rolling && g.animate) g.animate([{ transform: 'none' }, { transform: 'translateY(-26px) rotate(-7deg)', offset: .42 }, { transform: 'scale(1.07,.92)', transformOrigin: '50% 100%', offset: .84 }, { transform: 'none' }], { duration: 560, easing: 'ease-out' });
    });
  });

  /* 不要動畫的人：每一頁都有一顆不會滾的小青梅，一樣可以戳 */
  if (!rolling) {
    [].forEach.call(document.querySelectorAll('.still'), function (g) {
      g.setAttribute('aria-label', '戳一下小青梅'); pokeable(g, g.querySelector('.bd'), g.closest('.scene').getAttribute('data-say').split('|'));
    });
    window.addEventListener('scroll', function () { if (Math.abs(window.pageYOffset - bubbleY) > 120) hush(); }, { passive: true });
    return;
  }

  /* ---------- 會滾的那一顆 ---------- */
  var ch = roller.querySelector('.ch'), spin = document.getElementById('spin'), bd = roller.querySelector('.bd'), petals = roller.querySelector('.petals');
  var trail = document.getElementById('trail'), dots = [], lit = 0;
  var R = [0,-46,26,-47,47,-27,47,1,47,29,27,47,1,47,-27,47,-47,28,-47,0,-47,-27,-26,-46,0,-46];
  var D = [0,-68,9,-44,43,-20,43,10,43,34,25,50,0,50,-25,50,-43,34,-43,10,-43,-20,-9,-44,0,-68];
  /* 直式畫面離開每一頁的路線（寬、高的比例）。沒寫的用預設。 */
  var OUT = { 0: [[1, .46], [.985, .66], [.96, .97]], 4: [[.66, .68], [.68, .82], [.955, .925], [.955, .985]], 11: [[.42, .95], [.74, .99]] };
  var pts = [], cap = [], len = [], LK = [], tops = [], anchors = [], unit = [], sceneH = [], yard = document.querySelector('.s5'), layers = [];
  var cur = 0, rot = 0, lastX = null, lastMood = '', poking = 0, running = false, now = 0, still = 0;

  function hex(h) { return [1, 3, 5].map(function (i) { return parseInt(h.substr(i, 2), 16); }); }
  var C = S.map(function (s) { return s.slice(0, 4).map(hex); });
  function mix(a, b, t) { return 'rgb(' + a.map(function (v, i) { return Math.round(v + (b[i] - v) * t); }).join(',') + ')'; }
  function lerp(a, b, t) { return a + (b - a) * t; }

  function measure() {
    var sy = window.pageYOffset, vw = root.clientWidth, raw = [], keys = [], p = portrait.matches;
    tops = []; unit = []; sceneH = []; layers = [];
    scenes.forEach(function (s, i) {
      var b = s.getBoundingClientRect(), top = b.top + sy; tops.push(top); sceneH.push(b.height);
      var mid = s.querySelector('.land.mid'); unit.push(mid.getBoundingClientRect().width / 1600);
      [].forEach.call(s.querySelectorAll('.land.back,.land.front'), function (l) { layers.push({ el: l, i: i, f: l.classList.contains('back') ? .1 : -.09, on: null }); });
      if (p && i) {
        var low = s.querySelector('.say').getBoundingClientRect().bottom + sy;
        raw.push([vw - 21, top + b.height * .07], [vw - 21, Math.max(top + b.height * .2, low - 46)]);
      }
      [].forEach.call(mid.querySelectorAll('.w'), function (c) {
        if (!c.getClientRects().length) return;
        var q = c.getBoundingClientRect(); 
        if (c.classList.contains('k')) keys.push(raw.length);
        raw.push([q.left + q.width / 2, q.top + q.height / 2 + sy]);
      });
      if (p && i < scenes.length - 1) (OUT[i] || [[.4, .93], [.74, .985]]).forEach(function (q) { raw.push([vw * q[0], top + b.height * q[1]]); });
    });
    // Catmull-Rom → 折線
    pts = []; len = []; LK = []; var L = 0;
    for (var i = 0; i < raw.length; i++) {
      if (keys.indexOf(i) >= 0) LK.push(L);
      if (i === raw.length - 1) break;
      var a = raw[Math.max(0, i - 1)], b1 = raw[i], c1 = raw[i + 1], d = raw[Math.min(raw.length - 1, i + 2)];
      for (var k = 0; k < 24; k++) {
        var t = k / 24, t2 = t * t, t3 = t2 * t, q = [0, 1].map(function (j) {
          return .5 * (2 * b1[j] + (c1[j] - a[j]) * t + (2 * a[j] - 5 * b1[j] + 4 * c1[j] - d[j]) * t2 + (3 * b1[j] - a[j] - 3 * c1[j] + d[j]) * t3);
        });
        if (pts.length) L += Math.hypot(q[0] - pts[pts.length - 1][0], q[1] - pts[pts.length - 1][1]);
        if (k === 0 && keys.indexOf(i) >= 0) LK[LK.length - 1] = L;
        pts.push(q); len.push(L);
      }
    }
    // 捲到哪裡時小青梅該站在停留點：螢幕矮的時候晚一點，免得它在畫面外
    var vh = window.innerHeight; anchors = keys.map(function (k, i) { return i ? tops[i] + Math.max(0, Math.min(sceneH[i] * .4, raw[k][1] - tops[i] - vh * .76)) : 0; });
    var e = raw[raw.length - 1]; L += Math.hypot(e[0] - pts[pts.length - 1][0], e[1] - pts[pts.length - 1][1]); pts.push(e); len.push(L); LK[LK.length - 1] = L;
    // 旁邊有字的地方，小青梅縮小一點過去，不壓到字。葉子和花瓣比身體大，也要算
    var T = textBoxes(), j; cap = pts.map(function (q, i) {
      var st = state(len[i]), near = Math.min(Math.abs(len[i] - LK[st.i]), Math.abs(len[i] - LK[st.i + 1])), out = Math.max(1.95 - st.drop * .4, 1 + st.petal * .85);
      return Math.max(9, (gap(T, q[0], q[1]) - 4) / lerp(1.12, out, Math.min(1, near / 60)));
    });
    for (j = 1; j < cap.length; j++) cap[j] = Math.min(cap[j], cap[j - 1] + (len[j] - len[j - 1]) * .4);
    for (j = cap.length - 2; j >= 0; j--) cap[j] = Math.min(cap[j], cap[j + 1] + (len[j + 1] - len[j]) * .4);
    // 走過的路：一點一點，顏色就是當時的顏色
    trail.textContent = ''; dots = []; lit = 0; trail.style.height = (tops[tops.length - 1] + sceneH[sceneH.length - 1]) + 'px';
    var frag = document.createDocumentFragment(), n = 0;
    for (var m = LK[0] + 60; m < L - 40; m += 30) {
      var o = at(m); if (gap(T, o[0], o[1]) < 14) { n++; continue; }
      var st = state(m), c = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      c.setAttribute('cx', Math.round(o[0] + (n % 2 ? 3 : -3))); c.setAttribute('cy', Math.round(o[1])); c.setAttribute('r', [5, 4, 6, 4.5][n % 4]);
      c.setAttribute('fill', st.c[0]); c.setAttribute('stroke', '#fffdf6'); c.setAttribute('stroke-width', 2);
      frag.appendChild(c); dots.push([m, c]); n++;
    }
    trail.appendChild(frag); lastX = null;
  }
  function at(l) {
    var a = 0, b = len.length - 1; if (l <= 0) return pts[0].concat(cap[0]); if (l >= len[b]) return pts[b].concat(cap[b]);
    while (b - a > 1) { var m = (a + b) >> 1; if (len[m] <= l) a = m; else b = m; }
    var f = (l - len[a]) / ((len[b] - len[a]) || 1); return [lerp(pts[a][0], pts[b][0], f), lerp(pts[a][1], pts[b][1], f), lerp(cap[a], cap[b], f)];
  }
  function state(l) {
    var i = 0; while (i < LK.length - 2 && l >= LK[i + 1]) i++;
    var f = Math.max(0, Math.min(1, (l - LK[i]) / (LK[i + 1] - LK[i]))), g = Math.max(0, Math.min(1, (f - .18) / .64)), p = portrait.matches ? 7 : 6;
    return { i: i, f: f, c: [0, 1, 2, 3].map(function (k) { return mix(C[i][k], C[i + 1][k], g); }), petal: lerp(S[i][4], S[i + 1][4], g), drop: lerp(S[i][5], S[i + 1][5], g),
      r: lerp(S[i][p] * unit[i], S[i + 1][p] * unit[i + 1], g), mood: f < .2 ? S[i][8] : f > .86 ? S[i + 1][8] : 'awake', near: f < .5 ? i : i + 1 };
  }
  function target() {
    var y = window.pageYOffset, i = 0, n = anchors.length;
    while (i < n - 1 && y >= anchors[i + 1] - 1) i++;
    if (i === n - 1) return LK[n - 1];
    var t = Math.max(0, Math.min(1, (y - anchors[i]) / (anchors[i + 1] - anchors[i]))); t = lerp(t, t * t * (3 - 2 * t), .55);
    return lerp(LK[i], LK[i + 1], t);
  }
  function parallax() {
    var y = window.pageYOffset, h = window.innerHeight;
    layers.forEach(function (l) {
      var d = y - tops[l.i], vis = d > -h * 1.1 && d < sceneH[l.i] * 1.05;
      if (vis !== l.on) { l.el.style.willChange = vis ? 'transform' : ''; l.on = vis; }
      var m = Math.max(-h, Math.min(h, d)) * l.f; if (l.f < 0) m = Math.max(m, -44 * unit[l.i]);   // 前景只往下多畫了一點，再往上推就會露出底邊
      if (vis) l.el.style.transform = 'translate3d(0,' + m.toFixed(1) + 'px,0)';
    });
  }
  function draw() {
    var o = at(cur), s = state(cur), k = (s.r = Math.min(s.r, o[2])) / 47;
    if (lastX) {
      var dx = o[0] - lastX[0], dy = o[1] - lastX[1], dist = Math.hypot(dx, dy);
      var dir = Math.abs(dx) > .15 ? (dx > 0 ? 1 : -1) : 0;
      rot += dir * Math.min(dist, Math.abs(dx) + Math.abs(dy) * .35) / s.r * 57.3 * (1 - s.drop);
      if (dist < 2.5) { var up = Math.round(rot / 360) * 360; rot += (up - rot) * (.24 - dist * .06); }   // 停下來就站正
    }
    lastX = [o[0], o[1], cur];
    if (s.drop > .6) { var u2 = Math.round(rot / 360) * 360; rot += (u2 - rot) * .2; }      // 變成一滴以後，尖尖要朝上
    roller.style.transform = 'translate3d(' + o[0].toFixed(1) + 'px,' + o[1].toFixed(1) + 'px,0) scale(' + k.toFixed(3) + ')';
    spin.setAttribute('transform', 'rotate(' + rot.toFixed(1) + ')');
    var st = ch.style; st.setProperty('--b', s.c[0]); st.setProperty('--s', s.c[1]); st.setProperty('--f', s.c[2]); st.setProperty('--l', s.c[3]); st.setProperty('--d', s.drop.toFixed(2));
    petals.setAttribute('transform', 'scale(' + s.petal.toFixed(3) + ')'); petals.style.transform = 'none'; petals.style.display = s.petal < .03 ? 'none' : '';
    var a = R.map(function (v, i) { return (v + (D[i] - v) * s.drop).toFixed(1); });
    bd.setAttribute('d', 'M' + a[0] + ' ' + a[1] + [0, 1, 2, 3].map(function (i) { return 'C' + a.slice(2 + 6 * i, 8 + 6 * i).join(' '); }).join('') + 'Z');
    var mood = poking > now ? 'oh' : s.mood; if (mood !== lastMood) { ch.setAttribute('data-mood', mood); lastMood = mood; }
    while (lit < dots.length && dots[lit][0] < cur) dots[lit++][1].setAttribute('class', 'on');
    while (lit > 0 && dots[lit - 1][0] > cur) dots[--lit][1].removeAttribute('class');
    if (yard) { var ar = Math.max(0, Math.min(1, (cur - LK[4]) / (LK[5] - LK[4]))); yard.style.setProperty('--arr', Math.max(0, (ar - .82) / .18).toFixed(2)); }
    document.body.classList.toggle('go', cur > LK[0] + 24);
    return s;
  }
  function frame(t) {
    now = t; var T = target(), d = T - cur;
    cur = Math.abs(d) > 5000 ? T : Math.abs(d) < .3 ? T : cur + d * .16;
    draw(); parallax();
    var up = Math.round(rot / 360) * 360; still = (cur === T && Math.abs(up - rot) < .3 && poking < now) ? still + 1 : 0;
    if (still > 3) { running = false; return; }
    requestAnimationFrame(frame);
  }
  function wake() { still = 0; if (!running) { running = true; requestAnimationFrame(frame); } }

  function poke() {
    var o = at(cur), s = state(cur); speak(lineFor(s.near), o[0], o[1], Math.min(s.r, o[2])); poking = performance.now() + 750;
    var svg = roller.firstElementChild, turn = s.near % 2 ? -360 : 360, spinIt = s.drop < .5;
    if (svg.animate) svg.animate([
      { transform: 'translateY(0) scale(1.12,.86)', offset: 0 }, { transform: 'translateY(-46px) scale(.95,1.06) rotate(' + (spinIt ? turn * .5 : 8) + 'deg)', offset: .42 },
      { transform: 'translateY(0) scale(1.1,.88) rotate(' + (spinIt ? turn : 0) + 'deg)', offset: .84 }, { transform: 'translateY(0) scale(1) rotate(' + (spinIt ? turn : 0) + 'deg)', offset: 1 }
    ], { duration: 720, easing: 'ease-out' });
    wake();
  }
  roller.hidden = false; roller.addEventListener('click', poke);
  window.addEventListener('scroll', function () { if (Math.abs(window.pageYOffset - bubbleY) > 120) hush(); wake(); }, { passive: true });
  var rs; function remeasure() { clearTimeout(rs); rs = setTimeout(function () { measure(); cur = target(); wake(); }, 120); }
  var w0 = root.clientWidth; window.addEventListener('resize', function () { if (root.clientWidth !== w0 || !portrait.matches) { w0 = root.clientWidth; remeasure(); } });
  window.addEventListener('load', remeasure);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(remeasure);
  measure(); cur = target(); wake();
})();
