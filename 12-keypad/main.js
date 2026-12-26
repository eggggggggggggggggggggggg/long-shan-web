/* 12 大按鍵：按商品鍵記份數，窗子寫出「我要 2 號紫蘇梅 2 份」和合計。資料只留在這一頁，不會送出。 */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var all = function (s) { return [].slice.call(document.querySelectorAll(s)); };
  var KEEP = 'keypad-12', MAX = 99;
  var G = {}, q = {}, last = 0, tall = false;  /* q：幾號要幾份。last：最後按的那樣，加減鍵改的就是它 */
  var lcd = $('lcd'), say = $('say');

  all('.keys .key[data-no]').forEach(function (k) {
    var d = k.dataset;
    G[d.no] = { name: d.name, price: +d.price, el: k, qt: k.querySelector('.qt') };
    k.addEventListener('click', function () { add(+d.no, 1, k); });
  });
  var nos = function () { return Object.keys(q).map(Number).sort(function (a, b) { return a - b; }); };
  var name = function (n) { return n + ' 號' + G[n].name; };
  var item = function (n) { return name(n) + ' ' + q[n] + ' 份'; };
  var money = function () { return nos().reduce(function (a, n) { return a + q[n] * G[n].price; }, 0).toLocaleString('en-US'); };
  function tell(t) { $('live').textContent = t; }

  function add(n, d, btn) {
    var y = btn.getBoundingClientRect().top, v = Math.max(0, Math.min(MAX, (q[n] || 0) + d));
    if (v) { q[n] = v; last = n; } else { delete q[n]; last = nos().pop() || 0; }
    draw(); keep();
    /* 窗子的高度會變。按的那顆鍵留在原位，才能一直按 */
    y = btn.offsetParent ? btn.getBoundingClientRect().top - y : 0;
    if (y) window.scrollBy({ top: y, behavior: 'instant' });
    tell(v ? item(n) + '，合計 ' + money() + ' 元' : name(n) + '拿掉了');
  }
  function keep() { try { sessionStorage.setItem(KEEP, JSON.stringify({ q: q, last: last })); } catch (e) {} }

  function draw() {
    var on = nos().length > 0;
    Object.keys(G).forEach(function (n) {
      G[n].el.classList.toggle('lit', !!q[n]);
      G[n].qt.hidden = !q[n]; G[n].qt.textContent = (q[n] || 0) + ' 份';
    });
    all('[data-add]').forEach(function (b) {  /* 四樣做法旁邊的大鍵 */
      var v = q[b.dataset.add];
      b.classList.toggle('lit', !!v);
      b.querySelector('.t').textContent = v ? '記了 ' + v + ' 份' : '加 1 份';
    });
    document.body.classList.toggle('go-on', on);
    $('idle').hidden = on; $('on').hidden = !on;
    if (!on) { tall = false; lcd.classList.remove('tall'); return; }
    $('tot').textContent = money();
    fit();
  }

  /* 標出加減鍵現在改的是哪一樣 */
  function mark() {
    all('.say .w').forEach(function (w) {
      var on = +w.dataset.no === last;
      w.classList.toggle('last', on); w.setAttribute('aria-pressed', String(on));
    });
    $('minus').setAttribute('aria-label', name(last) + '，減 1 份');
    $('plus').setAttribute('aria-label', name(last) + '，加 1 份');
  }

  /* 句子有三種字級，挑寫得下的最大那種。都寫不下就先寫最後按的那樣，按「看全部」窗子才拉高 */
  function write(ns, rest) {
    say.textContent = '我要 ';
    ns.forEach(function (n, i) {
      var s = document.createElement('span'), w = document.createElement('button');
      s.className = 'it'; w.type = 'button'; w.className = 'w'; w.dataset.no = n; w.textContent = item(n);
      s.append(w, i < ns.length - 1 || rest ? '，' : '。'); say.append(s);
    });
    if (rest) { var r = document.createElement('span'); r.className = 'it'; r.textContent = '還有 ' + rest + ' 樣。'; say.append(r); }
  }
  function fit() {
    var ns = nos(), room = function () { return say.offsetHeight <= say.parentNode.clientHeight; };
    var size = function (c) { say.className = c; return room(); };
    var had = say.contains(document.activeElement) && document.activeElement.dataset.no;  /* 重寫句子以後，焦點放回同一樣 */
    lcd.classList.remove('tall'); write(ns);
    var ok = ['say', 'say mid', 'say sm'].some(size);
    if (ok) tall = false;
    else if (tall) { size('say mid'); lcd.classList.add('tall'); }
    else { write([last], ns.length - 1); size('say') || size('say mid'); }
    $('more').hidden = ok;
    $('more').textContent = tall ? '收起來' : '看全部';
    $('more').setAttribute('aria-expanded', String(tall));
    mark();
    var w = had && say.querySelector('.w[data-no="' + had + '"]');
    if (w) w.focus({ preventScroll: true });
  }
  window.addEventListener('resize', function () { if (last) fit(); });
  if (document.fonts) document.fonts.ready.then(function () { if (last) fit(); });

  $('minus').addEventListener('click', function () { var n = last; add(n, -1, this); if (!last) G[n].el.focus({ preventScroll: true }); });
  $('plus').addEventListener('click', function () { add(last, 1, this); });
  $('more').addEventListener('click', function () { tall = !tall; fit(); lcd.scrollIntoView({ block: 'nearest' }); });
  $('clear').addEventListener('click', function () { q = {}; last = 0; draw(); keep(); tell('全部清掉了'); G[1].el.focus({ preventScroll: true }); });
  /* 點句子裡的一樣，加減鍵就改那一樣 */
  say.addEventListener('click', function (e) { var w = e.target.closest('.w'); if (w) { last = +w.dataset.no; mark(); keep(); } });
  all('[data-add]').forEach(function (b) { b.addEventListener('click', function () { add(+b.dataset.add, 1, b); }); });

  /* 複製：句子、合計、農場電話 */
  var back = 0;
  function copied(ok) {
    var b = $('copy');
    b.textContent = ok ? '好了' : '不行'; b.classList.toggle('ok', ok); b.focus({ preventScroll: true });
    tell(ok ? '複製好了' : '這個瀏覽器不能複製，請直接抄下來');
    clearTimeout(back); back = setTimeout(function () { b.textContent = '複製'; b.classList.remove('ok'); }, 2500);
  }
  function oldCopy(t) {
    var a = document.createElement('textarea'), ok = false;
    a.value = t; a.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
    document.body.append(a); a.select(); try { ok = document.execCommand('copy'); } catch (e) {} a.remove(); return ok;
  }
  $('copy').addEventListener('click', function () {
    var t = '我要 ' + nos().map(item).join('，') + '。\n合計 ' + money() + ' 元，運費另計，以電話說的為準。\n龍山農場 07-688-2225';
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(t).then(function () { copied(true); }, function () { copied(oldCopy(t)); });
    else copied(oldCopy(t));
  });

  $('print').addEventListener('click', function () { window.print(); });

  /* 手機按了就撥。用滑鼠的電腦大多不能撥號，按了就請他拿電話撥旁邊的號碼 */
  var desk = matchMedia('(hover:hover) and (pointer:fine) and (min-width:1024px)');
  all('a[href^="tel:"]').forEach(function (a) {
    var lb = a.querySelector('.lb'), was = lb.textContent, num = a.textContent.match(/\d\d-\d{3}-\d{4}/)[0], t = 0;
    a.addEventListener('click', function (e) {
      if (!desk.matches) return;
      e.preventDefault();
      lb.textContent = '請撥這支'; tell('請拿起電話撥 ' + num);
      clearTimeout(t); t = setTimeout(function () { lb.textContent = was; }, 4000);
    });
  });

  /* 月份鍵：6 到 11 月是同一顆 */
  var mk = all('.mkeys .key');
  function month(k) {
    mk.forEach(function (x) { var on = x === k; x.classList.toggle('lit', on); if (on) x.setAttribute('aria-current', 'true'); else x.removeAttribute('aria-current'); });
    all('.mt').forEach(function (m) {
      var on = '#' + m.id === k.getAttribute('href');
      m.classList.toggle('cur', on);
      if (on) m.querySelector('h3').textContent = k.dataset.l;
    });
  }
  mk.forEach(function (k) { k.addEventListener('click', function (e) { e.preventDefault(); month(k); }); });
  var now = String(new Date().getMonth() + 1);
  month(mk.filter(function (k) { return k.dataset.ms.split(',').indexOf(now) > -1; })[0]);

  /* 打電話時分頁被關掉，回來還在。關掉瀏覽器就沒了 */
  try {
    var s = JSON.parse(sessionStorage.getItem(KEEP) || 'null');
    if (s && s.q) { Object.keys(s.q).forEach(function (n) { if (G[n] && s.q[n] > 0) q[n] = Math.min(MAX, s.q[n] | 0); }); last = q[s.last] ? s.last : 0; }
  } catch (e) {}
  if (!last) last = nos().pop() || 0;
  draw();
})();
