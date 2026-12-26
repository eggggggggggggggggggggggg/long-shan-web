/* 寶來梅子曆：日期、節氣、年度條。
   日期一律用「台灣時間的第幾天」（從 1970-01-01 起算的整數）來算，跟訪客的時區無關。 */
(function () {
  'use strict';
  var DAY = 864e5, TW = 8 / 24;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------- 節氣：算太陽視黃經，每 15 度一個節氣 ---------- */
  var X = [403406,195207,119433,112392,3891,2819,1721,660,350,334,314,268,242,234,158,132,129,114,99,93,86,78,72,68,64,46,38,37,32,29,28,27,27,25,24,21,21,20,18,17,14,13,13,13,12,10,10,10,10];
  var Y = [270.54861,340.19128,63.91854,331.2622,317.843,86.631,240.052,310.26,247.23,260.87,297.82,343.14,166.79,81.53,3.5,132.75,182.95,162.03,29.8,266.4,249.2,157.6,257.8,185.1,69.9,8,197.1,250.4,65.3,162.7,341.5,291.6,98.5,146.7,110,5.2,342.6,230.9,256.1,45.3,242.9,115.2,151.8,285.3,53.3,126.6,205.7,85.9,146.1];
  var Z = [.9287892,35999.1376958,35999.4089666,35998.7287385,71998.20261,71998.4403,36000.35726,71997.4812,32964.4678,-19.441,445267.1117,45036.884,3.1008,22518.4434,-19.9739,65928.9345,9038.0293,3034.7684,33718.148,3034.448,-2280.773,29929.992,31556.493,149.588,9037.75,107997.405,-4444.176,151.771,67555.316,31556.08,-4561.54,107996.706,1221.655,62894.167,31437.369,14578.298,-31931.757,34777.243,1221.999,62894.511,-4442.039,107997.909,119.066,16859.071,-4.578,26895.292,-39.127,12297.536,90073.778];
  var sin = function (d) { return Math.sin(d * Math.PI / 180); }, cos = function (d) { return Math.cos(d * Math.PI / 180); };
  function sunLon(t) { /* t：UTC，單位是天，1970-01-01 起算 */
    var c = (t + 70 / 86400 - 10957.5) / 36525, s = 0;
    for (var i = 0; i < 49; i++) s += X[i] * sin(Y[i] + Z[i] * c);
    var a = 124.9 - 1934.134 * c, b = 201.11 + 72001.5377 * c;
    var L = 282.7771834 + 36000.76953744 * c + 5.729577951308232e-6 * s
      + 9.74e-5 * cos(177.63 + 35999.01848 * c) - .005575 - .004778 * sin(a) - .0003667 * sin(b);
    return ((L % 360) + 360) % 360;
  }
  var NAMES = ['小寒','大寒','立春','雨水','驚蟄','春分','清明','穀雨','立夏','小滿','芒種','夏至','小暑','大暑','立秋','處暑','白露','秋分','寒露','霜降','立冬','小雪','大雪','冬至'];
  var cache = {};
  function terms(y) { /* 該年 24 個節氣，各落在台灣時間哪一天 */
    if (cache[y]) return cache[y];
    var out = [], base = Date.UTC(y, 0, 1) / DAY;
    for (var k = 0; k < 24; k++) {
      var want = (285 + 15 * k) % 360, lo = base + k * 15.218 - 2, hi = lo + 14;
      for (var n = 0; n < 40; n++) {
        var mid = (lo + hi) / 2, diff = ((sunLon(mid) - want + 540) % 360) - 180;
        if (diff < 0) lo = mid; else hi = mid;
      }
      out.push({ k: k, name: NAMES[k], at: hi, day: Math.floor(hi + TW) });
    }
    return (cache[y] = out);
  }
  if (typeof window === 'undefined') { module.exports = { terms: terms }; return; }

  /* ---------- 日期小工具 ---------- */
  var CN = '〇一二三四五六七八九';
  var MONTHS = ['一月','二月','三月','四月','五月','六月','七月','八月','九月','十月','十一月','十二月'];
  var WEEK = '日一二三四五六';
  function ymd(n) { var d = new Date(n * DAY); return { y: d.getUTCFullYear(), m: d.getUTCMonth(), d: d.getUTCDate(), w: d.getUTCDay() }; }
  function num(y, m, d) { return Date.UTC(y, m, d) / DAY; }
  function dim(y, m) { return new Date(Date.UTC(y, m + 1, 0)).getUTCDate(); }
  function md(n) { var o = ymd(n); return (o.m + 1) + '月' + o.d + '日'; }
  function today() { return Math.floor(Date.now() / DAY + TW); }

  /* 日期往回翻到 1992 年為止，吳崇富那年回寶來 */
  var MIN = num(1992, 0, 1), MAX = num(2099, 11, 31);
  var cur, root = document.documentElement;
  root.classList.add('js');

  function termOf(n) {
    var y = ymd(n).y, all = terms(y - 1).slice(-1).concat(terms(y), terms(y + 1).slice(0, 1)), i = 0;
    while (i + 1 < all.length && all[i + 1].day <= n) i++;
    return { now: all[i], next: all[i + 1] };
  }

  /* ---------- 把資料填進「今天這一頁」 ---------- */
  var el = {};
  $$('[data-f]').forEach(function (e) { el[e.getAttribute('data-f')] = e; });
  var rows = $$('.stage'), scene = $('#branch'), leaf = $('#leaf'), days = $('#days');

  function set(k, v) { if (el[k]) el[k].textContent = v; }

  /* ---------- 手機上收合：行事曆只攤開現在這個節氣，四樣做法只攤開第一樣 ----------
     按鈕由這裡加上去，電腦版用 CSS 藏起來。沒有 JS 就全部攤開。 */
  var shown = null;
  function fold(box, open) {
    var b = $('.fold-btn', box); if (!b) return;
    box.classList.toggle('open', open);
    b.setAttribute('aria-expanded', open);
    b.firstChild.nodeValue = b.getAttribute(open ? 'data-close' : 'data-open');
  }
  function foldable(box, name, before, openText, closeText) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'fold-btn';
    b.setAttribute('data-open', openText); b.setAttribute('data-close', closeText);
    b.innerHTML = openText + '<span class="vh">：' + name + '</span>';
    b.addEventListener('click', function () { fold(box, !box.classList.contains('open')); });
    box.insertBefore(b, before); box.classList.add('fold');
  }
  rows.forEach(function (r) {
    foldable(r, $$('.s-term span', r).map(function (x) { return x.textContent; }).join('、'), $('.s-cell', r), '翻開', '收起');
  });
  $$('.prod').forEach(function (r, i) {
    foldable(r, $('h3', r).textContent, $('dl', r), '看怎麼做、怎麼吃', '收起來'); fold(r, i === 0);
  });
  /* 從價目表的「看做法」跳過來，那一樣要是攤開的 */
  function openTarget() {
    var t = /^#p-\w+$/.test(location.hash) && $(location.hash); if (t) fold(t.closest('.prod'), true);
  }
  window.addEventListener('hashchange', openTarget); openTarget();

  function render(n) {
    cur = Math.max(MIN, Math.min(MAX, n));
    var o = ymd(cur), t = termOf(cur), now = today(), isNow = cur === now;
    set('year', o.y + '年');
    set('roc', '民國' + (o.y - 1911) + '年');
    set('month', MONTHS[o.m]);
    set('day', o.d);
    set('week', '星期' + WEEK[o.w]);
    leaf.classList.toggle('sun', o.w === 0);
    leaf.classList.toggle('one', o.d < 10);

    /* 節氣 */
    var two = function (k, x, y) { el[k].innerHTML = '<span class="nw">' + x + '，</span><span class="nw">' + y + '</span>'; };
    two('next', md(t.next.day) + t.next.name, '還有 ' + (t.next.day - cur) + ' 天');
    set('term', t.now.name);
    var nth = cur - t.now.day + 1;
    set('nth', nth === 1 ? '今天交' + t.now.name : t.now.name + '第 ' + nth + ' 天');
    var qm = terms(o.y)[6].day, target = cur <= qm ? qm : terms(o.y + 1)[6].day;
    el.qm.innerHTML = cur === qm ? '青梅採到今天' : '<span class="nw">離清明</span><span class="nw">還有 ' + (target - cur) + ' 天</span>';

    /* 梅園、罐裡、宜忌：文字都從下面的「梅園行事曆」抄上來 */
    /* 採收到四月下旬為止：五月一到，雖然還在穀雨，也用立夏那一列 */
    var key = t.now.name === '穀雨' && o.m === 4 ? '立夏' : t.now.name;
    var row = rows.filter(function (r) { return r.getAttribute('data-terms').split(' ').indexOf(key) > -1; })[0];
    rows.forEach(function (r) { r.classList.toggle('on', r === row); });
    if (row !== shown) { rows.forEach(function (r) { fold(r, r === row); }); shown = row; }
    set('field', $('.s-field', row).textContent.replace(/\d+/g, ' $& '));
    /* 表格裡標「舉例」的那句不抄，下面的脆梅那行會照當天算 */
    var jar = $('.s-jar', row).cloneNode(true), eg = $('.s-eg', jar); if (eg) eg.remove();
    set('jar', jar.textContent.replace(/\d+/g, ' $& '));
    el.yi.innerHTML = $('.s-yi', row).innerHTML;
    el.ji.innerHTML = $('.s-ji', row).innerHTML;
    scene.setAttribute('data-scene', row.getAttribute('data-scene'));

    var sealed = cur >= qm ? qm : terms(o.y - 1)[6].day, age = cur - sealed;
    /* 清明那天封罐是假設，字面上要看得出是舉例 */
    if (age === 0) two('crisp', '舉例：今天清明封罐', md(sealed + 120) + '滿 120 天');
    else two('crisp', '舉例：' + (cur < qm ? '去年' : '今年') + '清明封罐', '今天第 ' + age + ' 天，' + (age < 120 ? '再等 ' + (120 - age) + ' 天' : '已滿 120 天'));
    var pct = Math.min(1, age / 120);
    $('#fill').setAttribute('y', 82 - 58 * pct);
    $('#fill').setAttribute('height', 58 * pct);
    two('shiso', '舉例：' + (o.m >= 4 ? o.y - 4 : o.y - 5) + ' 年採梅', '到今天醃滿四年');

    var back = $('#back');
    back.textContent = isNow ? '這一頁是今天' : '回到今天';
    back.disabled = isNow;

    set('pick', (o.m + 1) + '月' + o.d + '日，' + el.nth.textContent.replace('今天', ''));
    renderYear(o);
    renderDays(o);
    set('live', o.y + '年' + (o.m + 1) + '月' + o.d + '日，星期' + WEEK[o.w] + '，' + el.nth.textContent + '。' + el.field.textContent);
  }

  function renderYear(o) {
    var ts = terms(o.y);
    set('yNow', o.y);
    $('#yPrev').textContent = '看' + (o.y - 1);
    $('#yNext').textContent = '看' + (o.y + 1);
    $('#yPrev').disabled = o.y <= ymd(MIN).y; $('#yNext').disabled = o.y >= ymd(MAX).y;
    $$('#months button').forEach(function (b, i) {
      var a = ts[i * 2], c = ts[i * 2 + 1], on = i === o.m;
      $('.tt', b).innerHTML = '<span><i>' + ymd(a.day).d + '</i>' + a.name + '</span><span><i>' + ymd(c.day).d + '</i>' + c.name + '</span>';
      b.disabled = false;
      if (on) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
      $$('.xun i', b).forEach(function (x, k) { x.classList.toggle('on', on && k === Math.min(2, Math.floor((o.d - 1) / 10))); });
    });
  }

  function renderDays(o) {
    var n = dim(o.y, o.m), first = num(o.y, o.m, 1), key = o.y + '-' + o.m, now = today();
    if (days.getAttribute('data-key') !== key) {
      var byDay = {}, h = '';
      terms(o.y).forEach(function (t) { byDay[t.day] = t.name; });
      for (var i = 0; i < n; i++) {
        var q = ymd(first + i), tn = byDay[first + i];
        h += '<li' + (i ? '' : ' style="--w:' + (q.w + 1) + '"') + '><button type="button" data-n="' + (first + i) + '" class="' + (q.w === 0 ? 'sun' : '') + '" aria-label="' + (o.m + 1) + '月' + q.d + '日，星期' + WEEK[q.w] + (tn ? '，' + tn : '') + '"><b>' + q.d + '</b><span>' + WEEK[q.w] + '</span>' + (tn ? '<em>' + tn + '</em>' : '') + '</button></li>';
      }
      days.innerHTML = h;
      days.style.setProperty('--n', n);
      days.setAttribute('data-key', key);
    }
    $$('button', days).forEach(function (b) {
      var v = +b.getAttribute('data-n');
      if (v === cur) b.setAttribute('aria-current', 'date'); else b.removeAttribute('aria-current');
      b.classList.toggle('now', v === now);
    });
  }

  /* ---------- 撕頁 ---------- */
  var still = window.matchMedia('(prefers-reduced-motion: reduce)'), flying = 0;
  function go(n) {
    n = Math.max(MIN, Math.min(MAX, n));
    if (n === cur) return;
    var fwd = n > cur, can = !still.matches && leaf.animate && flying < 3;
    var ghost;
    if (can && fwd) { ghost = copy(); }
    render(n);
    if (can && !fwd) { ghost = copy(); }
    if (!ghost) return;
    flying++;
    var far = 'translate(-46px,' + (leaf.offsetHeight + 260) + 'px) rotate(-11deg)';
    var peel = 'translate(-3px,10px) rotate(-2.2deg)', flat = 'none';
    var an = fwd
      ? ghost.animate([{ transform: flat, easing: 'ease-out' }, { transform: peel, offset: .3, easing: 'cubic-bezier(.5,0,.9,.6)' }, { transform: far }], { duration: 560 })
      : ghost.animate([{ transform: 'translate(20px,-' + (leaf.offsetHeight + 60) + 'px) rotate(5deg)', easing: 'cubic-bezier(.2,.7,.3,1)' }, { transform: flat }], { duration: 360 });
    var end = function () { ghost.remove(); flying--; };
    an.onfinish = end; an.oncancel = end;
  }
  function copy() {
    var g = leaf.cloneNode(true);
    g.removeAttribute('id'); g.classList.add('ghost'); g.setAttribute('aria-hidden', 'true'); g.inert = true;
    $$('[id]', g).forEach(function (e) { e.removeAttribute('id'); });
    leaf.parentNode.appendChild(g);
    return g;
  }

  $('#prev').addEventListener('click', function () { go(cur - 1); });
  $('#next').addEventListener('click', function () { go(cur + 1); });
  $('#back').addEventListener('click', function () { go(today()); $('#next').focus({ preventScroll: true }); });
  function shift(y, m) { var o = ymd(cur); go(num(y, m, Math.min(o.d, dim(y, m)))); }
  $('#yPrev').addEventListener('click', function () { var o = ymd(cur); shift(o.y - 1, o.m); });
  $('#yNext').addEventListener('click', function () { var o = ymd(cur); shift(o.y + 1, o.m); });
  $('#months').addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (b) shift(ymd(cur).y, +b.getAttribute('data-m') - 1);
  });
  days.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    var pick = function () {
      go(+b.getAttribute('data-n'));
      var again = $('[aria-current]', days); if (again) again.focus({ preventScroll: true });
    };
    if (e.detail) seeLeaf(pick); else pick(); /* 用鍵盤選的留在原地，焦點才不會跑掉 */
  });
  /* 手機和平板上，日期格離日曆頁很遠。點了日期先捲回日曆頁再撕，不然看不到換了什麼 */
  function seeLeaf(then) {
    var top = parseFloat(getComputedStyle(root).scrollPaddingTop) || 0, r = leaf.getBoundingClientRect();
    if (r.bottom - top > r.height * .6) return then();
    leaf.scrollIntoView({ block: 'start', behavior: still.matches ? 'auto' : 'smooth' });
    if (still.matches) return then();
    var t0 = Date.now();
    (function wait() {
      if (Math.abs(leaf.getBoundingClientRect().top - top) < 2 || Date.now() - t0 > 1200) then(); else requestAnimationFrame(wait);
    })();
  }
  /* 焦點在這一頁時，左右鍵也能翻日期 */
  $('#today').addEventListener('keydown', function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    var step = e.key === 'ArrowLeft' ? -1 : e.key === 'ArrowRight' ? 1 : 0;
    if (!step) return;
    var inDays = days.contains(document.activeElement);
    e.preventDefault(); go(cur + step);
    if (inDays) { var b = $('[aria-current]', days); if (b) b.focus({ preventScroll: true }); }
  });
  /* 日曆掛著過了半夜，要自己換到新的一天 */
  var seen = today();
  document.addEventListener('visibilitychange', function () {
    var t = today(); if (!document.hidden && t !== seen) { if (cur === seen) render(t); else render(cur); seen = t; }
  });

  /* 網址加 ?d=2027-04-05 可以直接打開那一天 */
  var q = /[?&]d=(\d{4})-(\d\d?)-(\d\d?)/.exec(location.search);
  render(q ? num(+q[1], q[2] - 1, +q[3]) : today());
})();
