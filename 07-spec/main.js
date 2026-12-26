(function () {
  'use strict';
  var $ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* 製程管線：一次開一條線 */
  var root = document.querySelector('.line'), lanes = $('.lane');
  function openLane(target) {
    var btn = target && target.querySelector('.valve');
    var before = btn ? btn.getBoundingClientRect().top : 0;
    var at = lanes.indexOf(target);
    lanes.forEach(function (l, i) {
      var on = l === target, b = l.querySelector('.valve');
      l.classList.toggle('open', on);
      l.classList.toggle('pass', i < at);
      b.setAttribute('aria-expanded', on ? 'true' : 'false');
      b.querySelector('.act').textContent = on ? '收起' : '看規格';
    });
    root.classList.toggle('picked', at > -1);
    document.documentElement.classList.toggle('flowing', at > -1);
    /* 上面的線收起來時，讓剛按的閥門留在原位 */
    if (btn) {
      var d = btn.getBoundingClientRect().top - before;
      if (d) window.scrollBy({ top: d, behavior: 'instant' });
    }
  }
  lanes.forEach(function (l) {
    l.querySelector('.run').addEventListener('click', function () {
      openLane(l.classList.contains('open') ? null : l);
    });
  });
  openLane(null);
  /* 目錄裡的「看做法」：打開那條線再捲過去 */
  $('.parts a[href^="#lane-"]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      var l = document.querySelector(a.getAttribute('href'));
      openLane(l); l.scrollIntoView({ block: 'start' });
      l.querySelector('.valve').focus({ preventScroll: true });
    });
  });

  /* 規格表裡的「在目錄看定價」：那一列被篩掉時先全部列出來，再讓連結自己捲過去 */
  $('.spec a[href^="#p-"]').forEach(function (a) {
    a.addEventListener('click', function () {
      if (document.querySelector(a.getAttribute('href')).hidden) tabs[0].click();
    });
  });

  /* 複製 */
  function copy(text, done) {
    function old() {
      var t = document.createElement('textarea'), ok = false;
      t.value = text; t.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
      document.body.appendChild(t); t.select();
      try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
      t.remove(); done(ok);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, old);
    } else { old(); }
  }
  function flash(b, msg) {
    if (!b.dataset.label) b.dataset.label = b.textContent;
    b.textContent = msg; b.classList.add('done');
    clearTimeout(b._t);
    b._t = setTimeout(function () { b.textContent = b.dataset.label; b.classList.remove('done'); }, 2600);
  }
  $('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      copy(b.dataset.copy, function (ok) { flash(b, ok ? '複製好了' : '請手動選取'); });
    });
  });

  /* 詢問單：只在這一頁組文字，不送出 */
  var id = function (x) { return document.getElementById(x); };
  var out = id('text'), dial = id('dial'), hint = id('hint'), said = id('said');
  var DESK = {
    farm: { name: '龍山農場', call: '打給農場 07-688-2225', tel: 'tel:+88676882225' },
    factory: { name: '七彩湖生技', call: '打給七彩湖 07-614-1161', tel: 'tel:+88676141161' }
  };
  var SHOP = '自己吃或送人', OWN = '做自己品牌的產品', RAW = '當加工原料';
  var USE = { '自己吃或送人': '打算自己吃或送人', '調飲料': '打算用來調飲料', '當加工原料': '打算當加工原料', '做自己品牌的產品': '想做自己品牌的產品', '通路進貨': '想進貨到通路賣', '': '用途還在評估' };
  var ASK = { shop: ['現貨', '寄送和運費', '付款方式'], trade: ['最低量', '包裝', '交期', '檢驗文件'] };
  var rows = $('.parts tbody tr'), GOODS = {}, MANY = {}, MAX = 999, alsoByHand = false, useByHand = false;
  rows.forEach(function (r) {
    GOODS[r.dataset.name] = { row: r, no: r.querySelector('.no').textContent, price: +r.dataset.price, note: r.dataset.note };
    MANY[r.dataset.name] = 1;
  });
  function vals(name) { return $('input[name="' + name + '"]:checked').map(function (i) { return i.value; }); }
  function check(name, values) {
    $('input[name="' + name + '"]').forEach(function (i) { i.checked = values.indexOf(i.value) > -1; });
  }
  function isGoods(n) { return !!GOODS[n]; }
  function money(n) { return String(n).replace(/\B(?=(\d{3})+$)/g, ','); }
  function total(names) { return names.reduce(function (t, n) { return t + GOODS[n].price * MANY[n]; }, 0); }

  /* 組文字：每樣一行，編號、品名、幾份、定價 */
  function line(name, use) {
    var g = GOODS[name];
    if (!g) return name + (/代工/.test(name) ? '，品項和數量：' : '，數量：');
    return (use === OWN ? '像目錄 ' : '') + g.no + ' 號' + name + (g.note ? '（' + g.note + '）' : '') + '，' + MANY[name] + ' 份' +
      (use === OWN || use === RAW ? '' : '，定價 ' + g.price + ' 元');
  }
  function compose() {
    var picked = vals('item'), also = vals('also'), to = vals('to')[0], use = vals('use')[0], desk = DESK[to], shop = use === SHOP;
    /* 目錄商品一律跟農場訂，問七彩湖的文字不帶進去，另外給農場電話 */
    var goods = picked.filter(isGoods), inText = to === 'farm' ? goods : [];
    var items = to === 'farm' ? picked : picked.filter(function (i) { return !isGoods(i); });
    var what = items.length === 1 ? '下面這一項' : items.length ? '下面這 ' + items.length + ' 項' : to === 'farm' ? '商品目錄上的品項' : '食品或飲料代工';
    var lines = [desk.name + '您好，我想' + (shop && inText.length && items.length === goods.length ? '訂' : '詢問') + what + '，' + USE[use] + '。'];
    lines = lines.concat(inText.map(function (n) { return line(n, use); }));
    if (inText.length) lines.push((use === OWN || use === RAW ? '' : '定價合計 ' + money(total(goods)) + ' 元。') + '運費另計，以電話說的為準。');
    items.forEach(function (n) { if (!isGoods(n)) lines.push(line(n, use)); });
    if (also.length) lines.push('想先了解：' + also.join('、') + '。');
    lines = lines.concat(shop ? ['姓名：'] : ['公司：', '聯絡人：'], '回電號碼：');
    out.textContent = lines.join('\n').replace(/(\d) (?=[元號份項])/g, '$1\u00a0');   /* 數字和單位不拆行，複製時換回一般空格 */
    dial.textContent = desk.call; dial.href = desk.tel;
    hint.hidden = items.length === picked.length;

    /* 目錄、右側清單、導覽列的數字都跟著勾選走 */
    var n = picked.length, cnt = id('cnt');
    rows.forEach(function (r) {
      var on = goods.indexOf(r.dataset.name) > -1;
      if (!on) MANY[r.dataset.name] = 1;
      r.classList.toggle('on', on);
      r.querySelector('.ad i').textContent = on ? '已在' : '帶進';
    });
    cnt.hidden = !n; cnt.textContent = n;
    id('nav-ask').href = n ? '#maker' : '#ask';
    id('tray-n').textContent = n ? n + ' 項' : '';
    id('tray-go').hidden = !n; id('tray-e').hidden = !!n;
    id('sum').hidden = !goods.length; id('sum-n').textContent = money(total(goods));
    fill(id('tray-q'), picked); fill(id('slip-q'), inText);
    id('many').hidden = !inText.length;
  }

  /* 數量清單：目錄旁邊一份，組好的文字上面一份，兩份同步。已經在的列不重畫，鍵盤焦點才不會跑掉 */
  function fill(ul, names) {
    $('li', ul).forEach(function (li) { if (names.indexOf(li.dataset.name) < 0) ul.removeChild(li); });
    names.forEach(function (name, i) {
      var li = ul.children[i], g = GOODS[name];
      if (!li || li.dataset.name !== name) { li = item(name, g); ul.insertBefore(li, ul.children[i] || null); }
      if (!g) return;
      var box = li.querySelector('input'), b = li.querySelectorAll('button'), q = MANY[name];
      if (box !== document.activeElement || +box.value !== q) box.value = q;
      b[0].textContent = q > 1 ? '－' : '拿掉';
      b[0].classList.toggle('sg', q > 1);
      b[0].setAttribute('aria-label', q > 1 ? name + '少 1 份' : '拿掉' + name);
      b[1].disabled = q >= MAX;
    });
    ul.hidden = !names.length;
  }
  function item(name, g) {
    var li = document.createElement('li');
    li.dataset.name = name;
    li.innerHTML = '<span class="n"></span><b></b>' + (g ? '<span class="step"><button type="button"></button><input type="text" inputmode="numeric" maxlength="3" autocomplete="off"><button type="button" class="sg">＋</button></span>'
      : '<span class="step"><button type="button">拿掉</button></span>');
    li.children[0].textContent = g ? g.no : '';
    li.children[1].textContent = name;
    var b = li.querySelectorAll('button'), box = li.querySelector('input'), last = 0;
    if (!g) {
      b[0].setAttribute('aria-label', '拿掉' + name);
      b[0].addEventListener('click', function () { drop(li, name); });
      return li;
    }
    b[1].setAttribute('aria-label', name + '多 1 份');
    box.setAttribute('aria-label', name + '要幾份');
    b[0].addEventListener('click', function (e) {
      if (MANY[name] > 1) { last = e.timeStamp; return many(name, MANY[name] - 1); }
      if (e.timeStamp - last > 500) drop(li, name);       /* 連按減號減到 1 就停，不會順手把整項拿掉 */
    });
    b[1].addEventListener('click', function () { many(name, MANY[name] + 1); });
    box.addEventListener('focus', function () { box.select(); });
    box.addEventListener('input', function () {
      var v = box.value.normalize('NFKC').replace(/\D/g, '');
      if (v !== box.value) box.value = v;
      if (+v) many(name, +v);
    });
    box.addEventListener('blur', function () { box.value = MANY[name]; });
    box.addEventListener('keydown', function (e) {
      var d = e.key === 'ArrowUp' ? 1 : e.key === 'ArrowDown' ? -1 : 0;
      if (d) { e.preventDefault(); many(name, MANY[name] + d); }
    });
    return li;
  }
  function many(name, q) {
    MANY[name] = Math.max(1, Math.min(MAX, q)); compose();
    said.textContent = name + ' ' + MANY[name] + ' 份，定價合計 ' + money(total(vals('item').filter(isGoods))) + ' 元';
  }
  function drop(li, name) {
    var ul = li.parentNode, at = Array.prototype.indexOf.call(ul.children, li), key = li.contains(document.activeElement);
    toggle(name, false);
    var next = ul.children[Math.min(at, ul.children.length - 1)];
    if (key) (next ? next.querySelector('button') : ul.id === 'tray-q' ? id('tray') : out).focus({ preventScroll: true });
  }

  function byUse() {
    var u = vals('use')[0];
    if (alsoByHand) return;
    if (u === SHOP) check('also', ASK.shop);
    else if (u || vals('to')[0] === 'factory') check('also', ASK.trade);
  }
  /* 沒選過用途的人，用途跟著品項和哪一家走，不會寫成代工買來自己吃 */
  function preset() {
    var trade = vals('item').filter(function (n) { return !isGoods(n); });
    if (!useByHand) check('use', [trade.some(function (n) { return /代工/.test(n); }) ? OWN : trade.length ? RAW : vals('to')[0] === 'factory' ? '' : SHOP]);
    byUse();
  }
  document.querySelector('.pick').addEventListener('change', function (e) {
    var t = e.target;
    if (t.name === 'also') alsoByHand = true;
    if (t.name === 'use') { useByHand = true; byUse(); }
    if (t.name === 'to' || t.name === 'item') preset();
    compose();
  });
  function show() {
    id('slip').scrollIntoView({ block: 'start' });
    out.focus({ preventScroll: true });
  }
  function toggle(name, on) {
    var i = $('input[name="item"]').filter(function (x) { return x.value === name; })[0];
    i.checked = on === undefined ? !i.checked : on;
    if (i.checked) check('to', ['farm']);
    preset(); compose();
    var q = id('tray-q'), li = $('li', q).filter(function (x) { return x.dataset.name === name; })[0];
    if (li) q.scrollTop = li.offsetTop - q.offsetTop - li.offsetHeight;      /* 右欄清單太長要捲時，捲到剛加的那一列 */
    said.textContent = (i.checked ? name + '帶進詢問單了' : name + '拿掉了') + '，現在 ' + vals('item').length + ' 項';
  }
  rows.forEach(function (r) {
    r.querySelector('.ad button').addEventListener('click', function () { toggle(r.dataset.name); });
  });
  $('[data-item]').forEach(function (a) {
    a.addEventListener('click', function (e) { e.preventDefault(); toggle(a.dataset.item, true); show(); });
  });
  /* 需求對照表：品項加進去，用途和要問的事換成那一種 */
  $('[data-set]').forEach(function (b) {
    b.addEventListener('click', function () {
      var p = b.dataset.set.split('|');
      check('item', vals('item').concat(p[0])); check('use', [p[1]]); check('to', [p[2]]);
      useByHand = true; alsoByHand = false; byUse(); compose(); show();
    });
  });

  /* 目錄依包裝形式篩選，「有外盒」跨好幾種包裝 */
  var tabs = $('.filt button');
  tabs.forEach(function (b) {
    b.addEventListener('click', function () {
      var k = b.dataset.kind, n = 0;
      tabs.forEach(function (t) { t.setAttribute('aria-pressed', t === b ? 'true' : 'false'); });
      rows.forEach(function (r) {
        r.hidden = k === 'carton' ? !r.hasAttribute('data-box') : !!k && r.dataset.kind !== k;
        if (!r.hidden) n++;
      });
      said.textContent = '目前列出 ' + n + ' 項';
    });
  });

  /* 產季表：標出現在是哪一旬（台灣時間）。手機只畫到 5 月，6 月以後標籤靠右，只標那一列 */
  (function () {
    var t = new Date(Date.now() + 8 * 36e5), y = t.getUTCFullYear() % 100, m = t.getUTCMonth() + 1, d = t.getUTCDate();
    var x = Math.min(2, Math.floor((d - 1) / 10)), at = m % 12 + x / 3;
    var qing = Math.floor(y * .2422 + 4.81) - Math.floor(y / 4);          /* 清明是 4 月 4 日或 5 日 */
    var k = at >= .6 && at < 2 ? 'bloom' : at >= 3.6 && (at < 4 || m === 4 && d < qing) ? 'before' : m === 4 ? 'after' : 'rest';
    var box = id('season'), li = box.querySelector('[data-now="' + k + '"]'), tag = id('now'), v = document.createElement('span');
    box.style.setProperty('--now', at);
    box.classList.add('dated'); if (at >= 6) box.classList.add('late');
    li.classList.add('here');
    v.className = 'vh'; v.textContent = '（現在）'; li.querySelector('b').appendChild(v);
    tag.textContent = '現在 ' + m + '月' + '上中下'.charAt(x) + '旬'; tag.hidden = false;
  })();
  id('copy').addEventListener('click', function () {
    var b = this;
    copy(out.textContent.replace(/\u00a0/g, ' '), function (ok) {
      if (ok) return flash(b, '複製好了');
      var r = document.createRange(); r.selectNodeContents(out);
      var s = getSelection(); s.removeAllRanges(); s.addRange(r);
      flash(b, '文字選好了，請手動複製');
    });
  });
  compose();
})();
