/* 11 梅子排字：一盤 151 顆青梅，依照捲到的段落或點到的商品，重新排成數字。
   文字全部在 index.html，這裡只管梅子和盤子上的說明。關掉 JS 時，盤子換成 img/tray.webp 的靜態圖。 */
(function () {
  'use strict';
  var KINDS = 10, N = 151;   // img/plums.webp 有幾種梅子；一盤幾顆（剛好排完農場電話）
  var TALL = [160, 190];     // 商品照最高幾 px：罐和袋、長瓶，不要再放大
  // 每個數字的梅子位置，單位是 1/100 顆。由 _work/generators/11-typeset/glyphs.py 算好寫進來，不要手改
  /* GLYPHS */
  var G = {"s":{"0":{"w":5.0,"p":[250,50,154,76,346,76,59,246,89,150,411,150,441,246,50,350,450,350,59,454,89,550,411,550,441,454,154,624,250,650,346,624]},"1":{"w":2.73,"p":[223,50,126,127,50,189,223,151,223,249,223,350,223,451,223,549,223,650]},"2":{"w":5.07,"p":[249,48,74,123,152,63,346,62,427,119,50,219,455,213,425,307,286,445,360,380,211,509,61,635,130,565,260,649,457,650,162,658,358,650]},"3":{"w":5.09,"p":[112,91,202,52,301,52,391,91,60,175,437,178,225,332,320,308,412,273,396,370,459,446,50,527,450,544,102,610,194,647,293,648,387,620]},"4":{"w":4.93,"p":[339,50,246,180,339,249,340,151,185,265,50,448,124,351,339,350,147,467,245,467,339,549,342,450,443,466,339,650]},"5":{"w":4.96,"p":[113,33,215,50,320,50,425,50,98,130,76,226,109,319,201,266,306,268,398,315,445,402,50,543,446,501,112,620,207,649,312,642,402,590]},"6":{"w":5.02,"p":[140,105,225,55,325,54,413,106,89,191,50,286,137,332,226,289,324,295,410,343,53,393,452,437,59,491,442,536,99,583,185,641,289,648,382,614]},"7":{"w":4.97,"p":[50,50,154,50,351,48,252,50,447,68,335,249,385,157,290,343,252,441,223,542,203,645]},"8":{"w":5.05,"p":[250,49,88,142,154,68,348,68,418,142,88,241,419,241,155,313,253,330,351,313,82,395,420,393,50,488,455,485,76,583,157,639,352,638,432,580,254,652]},"9":{"w":5.02,"p":[120,86,213,52,318,59,403,117,60,164,443,209,50,263,449,307,92,357,178,405,276,411,365,368,452,414,413,509,89,594,177,646,277,645,362,595]}},"l":{"4":{"w":9.03,"p":[538,46,554,143,637,50,510,231,635,249,653,152,451,310,638,350,398,393,540,351,339,479,539,451,539,549,637,451,637,549,226,643,282,562,539,650,637,650,169,726,109,812,539,751,539,849,637,751,637,849,50,898,643,950,144,951,249,951,348,951,446,951,539,1050,545,951,637,1050,754,951,853,951,539,1148,637,1148,539,1247,637,1247,539,1345,637,1345]}},"120":{"*":{"w":22.13,"p":[211,28,319,46,1781,50,251,117,624,121,716,73,815,52,848,145,913,51,1012,70,1107,115,1594,107,1682,64,1881,64,1969,107,171,174,339,162,556,195,946,151,1038,186,1176,187,1523,179,2040,179,50,328,118,257,222,258,320,259,519,286,1107,257,1216,277,1471,264,1577,267,1985,267,2091,264,218,356,317,357,509,386,1122,450,1133,352,1229,376,1437,356,1536,357,2025,356,2125,356,219,455,318,456,1076,544,1216,480,1415,452,1513,453,2049,452,2147,452,219,553,318,554,1010,628,1170,574,1403,550,1498,649,1501,551,2061,553,2159,550,2163,650,219,652,318,653,942,700,1046,730,1111,656,1399,650,1403,750,1501,747,2061,749,2065,651,2160,750,219,751,219,849,318,850,318,751,799,836,871,769,975,801,1415,848,1514,848,2049,847,2148,848,726,904,825,942,899,873,1437,944,1537,944,2026,943,2125,944,219,950,318,950,753,1008,1471,1036,1578,1033,1986,1033,2091,1036,219,1051,219,1149,318,1051,318,1149,606,1146,676,1073,1523,1121,2040,1121,219,1250,318,1250,535,1214,631,1250,731,1155,829,1153,929,1153,1030,1153,1128,1153,1229,1153,1594,1193,1682,1236,1781,1250,1881,1236,1969,1193,730,1254,830,1252,929,1252,1028,1252,1126,1252,1225,1252]}},"48":{"*":{"w":21.03,"p":[633,50,732,50,1614,49,642,149,1331,130,1420,82,1516,57,1712,57,1808,82,1895,130,591,233,730,249,741,151,1269,206,1400,200,1823,197,1959,207,531,311,1239,302,1339,277,1886,273,1989,301,472,390,633,350,732,350,1235,400,1331,375,1897,371,1990,402,413,469,633,451,633,549,732,451,732,549,1265,494,1361,469,1448,514,1782,513,1868,465,1961,497,289,633,350,552,633,650,732,650,1324,573,1416,608,1509,648,1710,650,1806,608,1898,573,230,712,1313,731,1408,706,1612,657,1818,706,1914,731,169,792,633,751,633,849,732,751,732,849,1240,797,1406,804,1824,805,1987,796,105,868,740,950,1193,884,1320,854,1908,855,2033,884,50,950,150,956,248,951,346,951,445,951,543,951,633,1050,642,952,732,1050,865,951,963,951,1173,982,1272,956,1954,953,2053,982,633,1148,732,1148,1178,1080,1274,1058,1953,1054,2048,1080,633,1247,732,1247,1214,1174,1313,1152,1397,1214,1822,1217,1909,1157,2012,1174,633,1345,732,1345,1281,1254,1367,1308,1461,1336,1561,1348,1666,1348,1766,1336,1860,1308,1945,1254]}},"6":{"*":{"w":7.53,"p":[197,147,274,85,366,52,383,149,467,52,561,79,638,143,141,228,293,188,104,319,233,266,83,415,195,358,403,449,50,508,210,484,305,456,501,462,592,500,62,613,139,551,159,648,535,581,660,571,64,717,160,746,596,659,696,663,79,816,185,841,605,757,703,761,113,909,247,918,507,926,578,858,633,946,682,858,177,987,266,1033,463,1042,558,1010,363,1050]}},"10":{"*":{"w":11.21,"p":[183,50,282,50,764,50,581,122,667,66,861,67,943,121,153,163,280,151,283,249,519,207,611,240,912,240,1003,202,50,277,185,257,282,350,482,301,571,343,953,343,1041,300,183,355,462,397,552,446,972,447,1062,399,183,454,282,451,282,549,453,497,547,544,1071,497,183,552,282,650,453,603,977,556,1071,598,183,651,183,750,282,750,462,703,552,653,972,654,1061,702,183,848,282,848,482,799,571,757,953,757,1041,801,183,947,282,947,519,893,611,860,913,860,1006,893,183,1045,282,1045,581,978,664,1033,860,1032,946,974,761,1051]}},"1992":{"*":{"w":22.94,"p":[250,50,1999,49,530,84,625,52,723,55,811,100,1200,84,1294,52,1392,55,1481,100,1815,117,1900,65,2097,64,2180,118,134,167,250,151,250,249,425,247,461,154,869,180,1094,247,1130,154,1538,180,1766,203,2231,204,50,254,415,345,897,274,1084,345,1566,274,1754,302,2244,302,250,350,430,442,905,372,1099,442,1574,372,2224,400,250,451,250,549,479,528,830,511,919,470,1148,528,1499,511,1589,470,2175,488,250,650,562,580,660,593,757,578,900,582,1231,580,1329,593,1426,578,1570,582,2046,639,2114,565,879,678,1549,678,1977,710,250,751,250,849,851,772,1521,772,1908,781,465,866,539,932,732,925,805,859,1134,866,1208,932,1401,925,1474,859,1771,923,1839,851,250,950,635,951,1305,951,1888,950,2008,950,2128,950,2234,950]}},"2009":{"*":{"w":22.5,"p":[838,46,1398,46,1991,48,106,115,190,61,294,52,388,84,746,80,930,82,1306,80,1489,82,1816,125,1894,65,2084,80,61,202,452,159,691,162,985,163,1251,162,1545,163,1772,213,2146,156,2177,250,50,302,478,256,661,256,1015,257,1220,256,1574,257,1757,310,2187,348,474,360,645,353,1031,354,1204,353,1590,354,1762,409,2199,446,387,538,439,454,638,550,638,451,1037,452,1197,550,1197,451,1597,452,1794,502,2117,500,325,617,644,648,1030,648,1037,550,1204,648,1590,648,1597,550,1864,571,1960,594,2057,579,2169,648,2200,554,257,697,661,745,1014,745,1220,745,1574,745,2152,745,127,849,191,774,691,839,984,839,1251,839,1544,839,2116,837,63,926,746,920,929,920,1305,920,1489,920,1801,865,1869,936,2057,915,168,950,274,950,375,950,474,950,837,956,1397,956,1966,953]}}};
  /* GLYPHS */

  var root = document.documentElement, $ = function (s, e) { return (e || document).querySelector(s); }, $$ = function (s, e) { return [].slice.call((e || document).querySelectorAll(s)); };
  var tray = $('#tray'), stick = $('.stick'), bar = $('.callbar'), cv = $('canvas', tray), ctx = cv.getContext('2d'), cap = $('.cap', tray), said = $('#said'), dial = $('.dial', tray), mast = $('.mast', tray), why = $('.why', tray);
  var wideQ = matchMedia('(min-width:900px)'), calmQ = matchMedia('(prefers-reduced-motion: reduce)');
  var T, C, B, dpr, wide, strip, cur = '', wait = 0, pick = 0, pickY = 0, act = null, hold = null, holdY = null, plums = [], sheet = new Image(), mips = {}, seed = 7, raf = 0, whyHome = why.innerHTML;
  function rnd() { seed = seed * 16807 % 2147483647; return seed / 2147483647; }

  /* ---------- 商品資料：從頁面上的 17 項讀，不另外寫一份 ---------- */
  var goods = {};
  $$('.cards li[data-n]').forEach(function (li) {
    var n = +li.dataset.n, h = $('h4', li), btn = document.createElement('button'), how = li.dataset.how;
    goods[n] = { li: li, name: $('span', h).textContent, price: $('strong', li).textContent, how: how, brief: how ? $('#' + how).dataset.brief : li.dataset.brief, img: $('img', li) };
    btn.type = 'button';
    while (h.firstChild) btn.appendChild(h.firstChild);
    h.appendChild(btn);
    btn.addEventListener('click', function () { setPick(n === pick ? 0 : n); });
  });

  /* ---------- 排版：把狀態變成 151 個位置 ---------- */
  function put(out, g, x, y, u, d) { for (var i = 0; i < g.p.length; i += 2) out.push({ x: (x + g.p[i] / 100) * u, y: (y + g.p[i + 1] / 100) * u, u: u, d: d, z: 0 }); return g.w; }
  function word(out, t, x, y, u, gap, d0) { for (var i = 0; i < t.length; i++) x += put(out, G.s[t[i]], x, y, u, (d0 || 0) + i) + gap; return x - gap; }
  function pile(out, x0, w, y0, amp) {   // 剩下的梅子倒在盤子底下：先鋪底，再往上疊，表面高高低低（amp 是起伏）。單位是格
    var slots = [], need = N - out.length, bump = [rnd() * 6, rnd() * 6], r, i, x, z;
    for (r = 0; r < 12; r++) for (z = 0; z < 2; z++) for (i = 0; i < w - (r % 2 || z ? 1 : 0); i++) {
      x = .5 + i + (z ? .5 : r % 2 * .5);
      slots.push([x0 + x, y0 - .5 - r * .87 - (z ? .3 + r % 2 * .27 : 0), z, r + z * .9 + amp * (1.1 * Math.sin(x * .42 + bump[0]) + .7 * Math.sin(x * .95 + bump[1]))]);
    }
    slots.sort(function (a, b) { return a[3] - b[3]; });
    slots.slice(0, need).forEach(function (s) { out.push({ x: (s[0] + (rnd() - .5) * .22) * C, y: (s[1] + (rnd() - .5) * .16) * C, u: C, d: 9 + rnd() * 2, z: s[2] }); });
  }
  /* 回傳位置，加上旁邊的字要用的尺寸：w、w2 是兩行數字各多寬，h 是數字底線。單位是格；手機那一條是 px */
  function lay(set) {
    var o = [], w = 0, w2 = 0, h = 7, n = 0, ab = set.split(/[~-]/), tel = set === 'tel' ? ['07', '688', '2225'] : set === 'fac' ? ['07', '614', '1161'] : null;
    seed = 11 + set.length * 7919 + parseInt(ab[0], 10) * 131 || 11;
    if (strip) {
      var u = 76 / 7, y;
      if (tel) {
        var cells = -2.6, gap = .95; tel.forEach(function (t) { cells += 2.6 - gap; t.split('').forEach(function (c) { cells += G.s[c].w + gap; }); });
        u = Math.min(8.4, T / cells);      // 數字最高 59px，上面要留一行小字的位置
        y = (T - 8) / u - 7;
        tel.forEach(function (t) { w = word(o, t, w, y, u, gap, n) + 2.6; n += t.length; });
      } else {
        y = (T - 8) / u - 7; w = word(o, ab[0], 0, y, u, 1);
        if (ab[1]) { w2 = w * u; w = word(o, ab[1], w + 3.1, y, u, 1, 2); }
      }
      pile(o, 0, 23, (T - 100) / C, .3);
      return { pts: o, w: w * u, w2: w2 };
    }
    if (tel) {
      tel.forEach(function (t, r) { word(o, t, 0, r * 8, C, 1, n); n += t.length; });
      if (set === 'fac') pile(o, 17, 6, 23, 1);
      return { pts: o, w: 23 };
    }
    if (pick) { w = word(o, set, 0, 0, C, 1); w2 = word(o, goods[pick].price, 0, 8, C, 1, 2); }                       // 第一行編號，第二行定價
    else if (ab.length > 1 && set.indexOf('~') > 0) { w = word(o, ab[0], 0, 0, C, 1); w2 = word(o, ab[1], 0, 8, C, 1, 2); }   // 幾號，到幾號
    else if (ab.length > 1) { w = put(o, G['6']['*'], 0, 0, C, 0); w2 = w + 3.5; w = w2 + put(o, G['10']['*'], w2, 0, C, 1); h = 11; }
    else if (G[set]) { w = put(o, G[set]['*'], 0, 0, C, 0); h = { '120': 13, '48': 14 }[set] || 10; }
    else { w = put(o, G.l[set], 0, 0, C, 0); h = 14; }
    pile(o, 0, 23, 23, pick || h > 10 && h < 15 && G[set] || w2 ? .28 : .45);      // 上面有字的，堆平一點，不要碰到字
    return { pts: o, w: w, w2: w2, h: h };
  }

  /* ---------- 盤子上的說明 ---------- */
  function at(s) { return ' style="' + Object.keys(s).map(function (k) { return k + ':' + (typeof s[k] === 'number' ? 'calc(' + s[k].toFixed(2) + ' * var(--c))' : s[k]); }).join(';') + '"'; }
  function px(v) { return v.toFixed(1) + 'px'; }
  function lines(t) { return t.split('|').map(function (l) { return '<span>' + l + '</span>'; }).join(''); }
  function tate(t) { return lines(t).replace(/ ?(\d+) ?/g, '<i>$1</i>'); }                      // 直排：數字橫著放進一格
  function unit(t, size, x, base) { return '<p class="u"' + at({ 'font-size': size, left: x, top: base - size * .95 }) + '>' + t + '</p>'; }
  function photo(n, s, tall) { var g = goods[n], i = g.img, k = i.getAttribute('height') / i.getAttribute('width'); s['max-height'] = tall || 'min(' + TALL[k > 1.9 ? 1 : 0] + 'px,calc(7 * var(--c)))'; return '<img src="' + i.getAttribute('src') + '" alt=""' + at(s) + '>'; }
  function call(n) { return '「' + n + ' 號，' + goods[n].name + '。」'; }

  function home() { var s = act.dataset.set; return s === 'tel' ? '排回電話' : act.dataset.a ? '排回 ' + s.replace('~', ' 到 ') + ' ' + (act.dataset.unit || '號') : '排回去'; }      // 不看這一項以後，盤子會排回什麼

  function caption(set, sec, L) {
    var h = '', g = goods[pick], d = sec.dataset;
    if (strip) h = narrow(set, d, L, g);
    else if (g) {
      var len = g.name.length, fs = len < 3 ? (L.w > 6 ? 2.6 : 3.3) : 6.98 / len, x = L.w + 2.35;
      h = unit('號', 1.5, L.w + .45, 7) + '<p class="v nm"' + at({ 'font-size': fs, left: x, top: 0 }) + '>' + g.name + '</p>' +
        '<p class="v"' + at({ 'font-size': 1, left: x + fs + .45, top: 0 }) + '>' + tate(g.brief) + '</p>' +
        photo(pick, { right: 0, bottom: 16, 'max-width': L.w > 6 ? 4.6 : 5.2 }) +
        '<p class="u v"' + at({ 'font-size': 1.5, left: L.w2 + .45, top: 8 }) + '>定價</p>' + unit('元', 2.1, L.w2 + .4, 15) +
        '<p class="v fine"' + at({ right: 0, top: 8 }) + '>' + lines('照片僅供參考，|包裝以實物為準。') + '</p>' +
        '<div class="foot"' + at({ top: 16.1 }) + '><p>跟農場說：' + call(pick) + '</p><div>' + (g.how ? '<a class="go2" href="#' + g.how + '">看怎麼做</a>' : '') + '<button type="button" class="go2 back">' + home() + '</button></div></div>';
    } else if (set === 'fac') {
      h = '<p class="l"' + at({ left: 12, top: 0, 'font-size': 3.3, 'line-height': '1' }) + '>' + lines('七彩湖|生技') + '</p><p class="v"' + at({ right: 0, top: 8, 'font-size': 1 }) + '>' + lines('高雄燕巢，|同一家人的工廠。') + '</p>';
    } else if (d.a) {     // 兩行數字：照片是幾號到幾號，上山是幾月到幾月
      h = unit('到', 1.5, L.w + .45, 7) + unit(d.unit || '號', 1.5, L.w2 + .45, 15) + [d.a, d.b].map(function (t, i) { return '<p class="l"' + at({ 'font-size': 1.6, left: 11.7, bottom: 16 - i * 8 }) + '>' + lines(t) + '</p>'; }).join('');
    } else {
      var side = set === '4', big = !d.of, brief = d.tray;
      h = side ? unit(d.unit, 2.2, 10.4, 14) : unit(d.unit, 2.2, 0, L.h + 2.9);
      h += '<p class="l"' + at({ 'font-size': big ? 1.6 : 1.3, left: side ? 10.6 : d.unit.length * 2.2 + 1, top: side ? .1 : L.h + .75 }) + '>' + lines(brief) + '</p>';
      if (d.of) h += photo(+d.of, side ? { right: 0, bottom: 9 } : { right: 0, top: L.h + 1, }, 'min(' + (d.of === '5' ? 190 : 160) + 'px,calc(5.4 * var(--c)))');
      if (set === '6-10') h += '<p class="u"' + at({ left: 7.95, top: 8, 'font-size': 2.4 }) + '>到</p>';
    }
    cap.className = 'cap' + (g ? ' quick' : ''); cap.innerHTML = h;
    var note = strip && $('.l', cap); if (note && note.offsetLeft + note.offsetWidth > T + 8) note.remove();      // 窄手機：右邊放不下整行說明就不放，不要撐開頁面（盤子右邊有 12px 空的，借 8px）
  }
  function narrow(set, d, L, g) {     // 手機往下捲以後，只剩盤子最下面 92px
    var h, x = L.w + 6, m = d.unit || '號', u = function (t, X) { return '<p class="u" style="font-size:22px;left:' + px(X) + ';top:' + px(T - 30) + '">' + t + '</p>'; };
    if (g) return u('號', x) + '<p class="nm" style="left:' + px(x + 32) + ';top:' + px(T - 85) + '"><b' + (g.name.length > 4 ? ' class="long"' : '') + '>' + g.name + '</b><i>定價 <strong>' + g.price + '</strong> 元</i><span>' + (g.name.length > 4 ? '' : '請說') + '「' + pick + ' 號，' + g.name + '」</span></p>' +
      (T - L.w > 250 ? photo(pick, { right: '0', top: px(T - 86) }, '80px') : '');
    if (set === 'fac') return '<p class="who" style="top:' + px(T - 86) + '">七彩湖生技，山下的工廠</p>';
    h = (L.w2 ? u('到', L.w2 + 6) : '') + u(m, x);
    x += m.length * 22 + 12;
    if (d.note) h += '<p class="l" style="left:' + px(x) + ';bottom:7px">' + lines(d.note) + '</p>';
    return h;
  }

  /* ---------- 梅子 ---------- */
  function mip(u) {   // 先把梅子縮到要畫的大小，畫的時候才不會閃
    var k = Math.round(u * 1.07 * dpr); if (mips[k]) return mips[k];
    var c = document.createElement('canvas'), x; c.width = k * KINDS; c.height = k * 2; x = c.getContext('2d'); x.imageSmoothingQuality = 'high';
    for (var i = 0; i < KINDS; i++) x.drawImage(sheet, i * 96, 0, 96, 96, i * k, 0, k, k);
    var r = x.createRadialGradient(k / 2, k * 1.5, k * .22, k / 2, k * 1.5, k * .5); r.addColorStop(0, 'rgba(18,4,20,.72)'); r.addColorStop(.6, 'rgba(18,4,20,.5)'); r.addColorStop(1, 'rgba(18,4,20,0)');
    x.fillStyle = r; x.fillRect(0, k, k, k);
    c.k = k; return (mips[k] = c);
  }
  function draw() {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, cv.width, cv.height);
    for (var z = 0; z < 2; z++) for (var q = 0; q < 2; q++) for (var i = 0; i < N; i++) {
      var p = plums[i]; if (p.z !== z) continue;
      var X = (p.x + B[3]) * dpr, Y = (p.y + B[0]) * dpr, m = mip(p.t.u), s = p.u / p.t.u * p.f * m.k;
      if (!q) { ctx.drawImage(m, 0, m.k, m.k, m.k, X - s * .47, Y - s * .4, s * 1.12, s * 1.12); continue; }
      var a = Math.cos(p.a), b = Math.sin(p.a); ctx.setTransform(a, b, -b, a, X, Y);
      ctx.drawImage(m, p.k * m.k, 0, m.k, m.k, -s / 2, -s / 2, s, s); ctx.setTransform(1, 0, 0, 1, 0, 0);
    }
  }
  function assign(pts) {   // 每個位置找最近的梅子，數字先挑，剩下的去堆
    var free = plums.slice(), i, j;
    pts.forEach(function (t) {
      var best = 0, bd = 1e9;
      for (j = 0; j < free.length; j++) { var p = free[j], d = (p.x - t.x) * (p.x - t.x) + (p.y - t.y) * (p.y - t.y); d = Math.sqrt(d) + p.r * C * 1.6; if (d < bd) { bd = d; best = j; } }
      free.splice(best, 1)[0].t = t;
    });
    for (i = 0; i < N; i++) plums[i].z = plums[i].t.z;
  }
  var t0 = 0, last = 0, tilt = [0, 0], bump = true;
  function roll(pts, soft) {   // soft：不晃盤子、不互撞，慢慢移過去。風災那一段和跳一下的時候用
    if (pts) assign(pts);
    if (calmQ.matches || document.hidden) { snap(); return; }
    var a = rnd() * 1.6 - .1; tilt = [Math.cos(a), Math.sin(a)]; t0 = performance.now(); bump = !(soft && pts);
    plums.forEach(function (p) {
      var far = Math.hypot(p.t.x - p.x, p.t.y - p.y);
      p.w = soft || far < 3 ? 0 : .02 + Math.min(p.t.d, 7) * .012 + rnd() * .07;   // 有先後：左邊的數字先到，散的最後才堆好
    });
    if (!raf) { last = t0; raf = requestAnimationFrame(tick); }
  }
  function snap() { plums.forEach(function (p) { p.x = p.t.x; p.y = p.t.y; p.u = p.t.u; p.vx = p.vy = 0; p.a = p.a0; }); cancelAnimationFrame(raf); raf = 0; draw(); }
  function tick(now) {
    var t = (now - t0) / 1000, dt = Math.min(.034, (now - last) / 1000 || .016), busy = false, i, j, s, p, q; last = now;
    for (s = 0; s < 2; s++) {
      var h = dt / 2, hit = bump ? Math.max(0, Math.min(1, (.42 - t) / .2)) : 0;
      for (i = 0; i < N; i++) {
        p = plums[i];
        var e = t - p.w, dx = p.t.x - p.x, dy = p.t.y - p.y;
        if (e < 0) { p.vx += tilt[0] * 90 * C * h; p.vy += tilt[1] * 90 * C * h; }        // 盤子一斜，先一起滾
        else { var k = bump ? 80 + 560 * Math.min(1, e / .24) : 90, c = 1.7 * Math.sqrt(k); p.vx += (dx * k - p.vx * c) * h; p.vy += (dy * k - p.vy * c) * h; }
        p.x += p.vx * h; p.y += p.vy * h; var m = p.u * .56;          // 盤子有邊，滾到邊就彈回來
        if (p.x > T + B[1] - m && p.vx > 0) { p.x = T + B[1] - m; p.vx *= -.35; } else if (p.x < m - B[3] && p.vx < 0) { p.x = m - B[3]; p.vx *= -.35; }
        if (p.y > T + B[2] - m && p.vy > 0) { p.y = T + B[2] - m; p.vy *= -.35; } else if (p.y < m - B[0] && p.vy < 0) { p.y = m - B[0]; p.vy *= -.35; } p.u += (p.t.u - p.u) * Math.min(1, h * 14);
        p.a += (p.vx + p.vy * .35) / (p.u * .5) * h;
        if (e > .16) { var r = (p.a - p.a0) % 6.2832; if (r > 3.1416) r -= 6.2832; if (r < -3.1416) r += 6.2832; p.a = p.a0 + r * Math.exp(-h * 20); }
        if (s && (Math.abs(dx) + Math.abs(dy) > .6 || Math.abs(p.vx) + Math.abs(p.vy) > 9 || Math.abs(p.a - p.a0) > .03)) busy = true;
      }
      if (hit > 0) for (i = 1; i < N; i++) for (p = plums[i], j = 0; j < i; j++) {        // 碰到就推開、把速度交給對方一部分
        q = plums[j]; if (p.z !== q.z) continue;
        var ax = p.x - q.x, ay = p.y - q.y, R = (p.u + q.u) * .485; if (ax > R || ax < -R || ay > R || ay < -R) continue;
        var d = Math.sqrt(ax * ax + ay * ay) || .01; if (d >= R) continue;
        ax /= d; ay /= d; var push = (R - d) * .5 * hit, v = ((p.vx - q.vx) * ax + (p.vy - q.vy) * ay);
        p.x += ax * push; p.y += ay * push; q.x -= ax * push; q.y -= ay * push;
        if (v < 0) { v *= .82 * hit; p.vx -= v * ax; p.vy -= v * ay; q.vx += v * ax; q.vy += v * ay; }
      }
    }
    if (busy && t < 1.8) { draw(); raf = requestAnimationFrame(tick); } else snap();
  }

  /* ---------- 什麼時候排什麼 ---------- */
  var secs = $$('[data-set]'), links = $$('.go a'), rows = $$('.prices a');
  function measure() {
    wide = wideQ.matches; T = tray.clientWidth; C = T / 23; dpr = Math.min(2, window.devicePixelRatio || 1);
    var l = tray.getBoundingClientRect().left;
    B = wide ? [l > 40 ? 36 : 24, Math.min(40, l), Math.max(24, innerHeight - tray.offsetTop - T), l] : [12, root.clientWidth - l - T, 7, l];
    cv.width = Math.round((T + B[1] + B[3]) * dpr); cv.height = Math.round((T + B[0] + B[2]) * dpr);
    cv.style.cssText = 'left:' + -B[3] + 'px;top:' + -B[0] + 'px;width:' + (T + B[1] + B[3]) + 'px;height:' + (T + B[0] + B[2]) + 'px'; mips = {};
  }
  /* 標題捲到離頂端 330px 以內，就輪到那一段。快到頁尾時這條線往下移，剛好讓最後一段輪得到 */
  function where() {
    if (hold) { if (holdY === null || Math.abs(scrollY - holdY) < 40) return hold; hold = null; }
    var y = Math.min(330, innerHeight * .55), left = Math.max(0, root.scrollHeight - innerHeight - scrollY), s = secs[0];
    if (left < 500) y += Math.max(0, secs[secs.length - 1].getBoundingClientRect().top - left + 12 - y) * (1 - left / 500);
    secs.forEach(function (e) { if (e.getBoundingClientRect().top <= y) s = e; });
    return s;
  }
  function look(now) {
    var s = where(), low = !wide && innerHeight > 480 && scrollY > T - (strip ? 140 : 98);
    if (s !== act) { if (act) act.classList.remove('now'); act = s; s.classList.add('now'); nav(); }
    if (pick && Math.abs(scrollY - pickY) > innerHeight * .55) mark(0);      // 捲遠了，就回去排那一段的數字
    if (!pick && s.dataset.set === 'tel') low = false;      // 農場電話已經在按鈕上，手機就不再多排一次
    var key = (pick ? 'p' + pick : s.dataset.set) + (low ? '/' : '');
    if (key === cur) { clearTimeout(wait); wait = 0; return; }
    if (now) go(low); else if (!wait) wait = setTimeout(function () { wait = 0; look(true); }, 70);
  }
  function go(low) {
    clearTimeout(wait); wait = 0;
    strip = low; cur = (pick ? 'p' + pick : act.dataset.set) + (low ? '/' : '');
    var set = pick ? String(pick) : act.dataset.set, L = lay(set), home = set === 'tel', fac = set === 'fac', g = goods[pick];
    tray.classList.toggle('strip', low); stick.classList.toggle('open', low); bar.classList.toggle('two-tel', fac && !wide);
    mast.classList.toggle('off', !home); why.classList.toggle('off', !home); why.innerHTML = whyHome;
    cap.hidden = home; if (!home) caption(set, act, L);
    said.textContent = g ? pick + ' 號，' + g.name + '，定價 ' + g.price + ' 元。跟農場說：' + call(pick) : '';
    dial.style.visibility = home || fac ? '' : 'hidden';
    dial.href = fac ? 'tel:+88676141161' : 'tel:+88676882225'; dial.setAttribute('aria-label', fac ? '打給七彩湖生技 07-614-1161' : '打給龍山農場 07-688-2225');
    if (plums.length) roll(L.pts, !pick && 'soft' in act.dataset); else pour(L.pts);
  }
  function pour(pts) {   // 第一次：從盤子左上角倒進來
    for (var i = 0; i < N; i++) plums.push({ x: -C * (2 + rnd() * 9), y: T * (rnd() * 1.1 - .1), vx: C * (14 + rnd() * 10), vy: C * (rnd() * 6 - 1), u: C, f: .97 + rnd() * .07, a0: (rnd() - .5) * .8, a: rnd() * 6, k: i % KINDS, r: rnd(), z: 0 });
    for (i = N - 1; i > 0; i--) { var j = Math.floor(rnd() * (i + 1)), k = plums[i].k; plums[i].k = plums[j].k; plums[j].k = k; }
    roll(pts);
  }
  function mark(n) {
    pick = n;
    rows.forEach(function (a) { if (+a.dataset.n === n) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    Object.keys(goods).forEach(function (k) { goods[k].li.classList.toggle('on', +k === n); });
  }
  function setPick(n) {
    mark(n); pickY = scrollY; look(true);
    if (!n || wide || innerHeight <= 480 || strip || scrollY < 30) return;
    scrollTo({ top: pickY = scrollY < 170 ? 0 : T + 12 - 92, behavior: calmQ.matches ? 'auto' : 'smooth' });      // 手機：盤子只露一半時，捲到看得到結果的位置
  }
  function nav() {
    var id = act.closest('section').id, b = $('.back', cap); if (b) b.textContent = home();
    links.forEach(function (a) { if (a.hash === '#' + id) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
  }

  rows.forEach(function (a) { a.addEventListener('click', function (e) { e.preventDefault(); setPick(+a.dataset.n === pick ? 0 : +a.dataset.n); }); });
  document.addEventListener('click', function (e) {      // 按了頁內連結，盤子就排那一段，直到自己再捲動
    var a = e.target.closest('a[href^="#"]'), t = a && !e.defaultPrevented && $(a.hash); if (!t) return;
    hold = t.closest('[data-set]') || $('[data-set]', t); holdY = null; mark(0);
    setTimeout(function () { holdY = scrollY; look(true); if (a.closest('.how')) setPick(+a.hash.slice(2)); }, 60);
  });
  cap.addEventListener('click', function (e) { if (e.target.closest('.back')) { var n = pick; setPick(0); var a = act.id === 'list' ? rows[n - 1] : $('button', goods[n].li); a.focus({ preventScroll: true }); } });

  /* 指到電話的哪個數字，那幾顆就跳一下，旁邊換成那個數字怎麼背 */
  var says = $$('.digits li'), hop = -1;
  function bounce(d) {
    if (calmQ.matches) return;
    plums.forEach(function (p) { if (p.t.d === d || (d === 0 && p.t.d === 1)) { p.vx += (rnd() - .5) * C * 26; p.vy -= C * (6 + rnd() * 16); } });
    roll(null, true);
  }
  dial.addEventListener('mousemove', function (e) {
    if (!wide || cur !== 'tel') return;
    var r = tray.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, row = Math.floor(y / C / 8), col = Math.floor(x / C / 6), d = col < [2, 3, 4][row] ? [0, 2, 5][row] + col : -1;
    if (d === 1) d = 0;
    if (d === hop) return; hop = d;
    if (d < 0) { why.innerHTML = whyHome; return; }
    var li = says.filter(function (l) { return +l.dataset.d === d; })[0];
    why.innerHTML = tate($('span', li).textContent.replace(/([，。])(?=.)/g, '$1|')); bounce(d);
  });
  dial.addEventListener('mouseleave', function () { hop = -1; why.innerHTML = whyHome; });
  says.forEach(function (li) {
    var on = function () { says.forEach(function (l) { l.classList.toggle('on', l === li); }); if (wide && cur === 'tel') bounce(+li.dataset.d); };
    li.addEventListener('mouseenter', on); li.addEventListener('mouseleave', function () { li.classList.remove('on'); });
    li.addEventListener('click', on);
  });

  sheet.onload = function () {
    measure(); look(true);
    var tk = 0; addEventListener('scroll', function () { if (!tk) tk = requestAnimationFrame(function () { tk = 0; look(false); }); }, { passive: true });
    var w = innerWidth;
    addEventListener('resize', function () { if (!wide && innerWidth === w) return; w = innerWidth; measure(); cur = ''; look(true); snap(); });
  };
  sheet.onerror = function () { root.className = ''; };
  sheet.src = 'img/plums.webp';
})();
