/* 挑選用的切換列。選定風格後，把各頁 index.html 最後一行 <script src="../shared/switcher.js"> 刪掉就會消失。 */
(function () {
  var L = [
    ['01-almanac', '農民曆'], ['02-wait', '等'], ['03-contour', '等高線'], ['04-seven', '七色'], ['05-label', '老標籤'],
    ['06-scroll', '手卷'], ['07-spec', '規格書'], ['08-picturebook', '繪本'], ['09-story', '人物雜誌'], ['10-mix', '調一杯'],
    ['11-typeset', '梅子排字'], ['12-keypad', '大按鍵']
  ];
  var here = location.pathname.split('/').filter(Boolean);
  var i = L.findIndex(function (d) { return here.indexOf(d[0]) > -1; });
  if (i < 0 || window.top !== window.self) return;
  var url = function (k) { return '../' + L[(k + L.length) % L.length][0] + '/index.html'; };
  var host = document.createElement('div');
  host.style.cssText = 'position:fixed;right:12px;bottom:12px;z-index:2147483647';
  var r = host.attachShadow({ mode: 'open' });
  r.innerHTML =
    '<style>nav{display:flex;font:500 14px/1 "Noto Sans TC","Microsoft JhengHei","PingFang TC",sans-serif;background:#fff;border:1px solid #222;color:#222}' +
    'a{color:inherit;text-decoration:none;min-width:44px;height:44px;display:flex;align-items:center;justify-content:center;box-sizing:border-box}' +
    'a+a{border-left:1px solid #ccc}a:hover{background:#eee}a:focus-visible{outline:3px solid #1667d9;outline-offset:-3px}.n{padding:0 12px}' +
    '@media print{nav{display:none}}@media(max-width:600px){.n span{display:none}}</style>' +
    '<nav aria-label="切換設計"><a href="' + url(i - 1) + '" aria-label="上一個：' + L[(i + L.length - 1) % L.length][1] + '">‹</a>' +
    '<a class="n" href="../index.html" title="回到挑選頁">' + (i + 1) + '<span>&nbsp;' + L[i][1] + '，看全部</span></a>' +
    '<a href="' + url(i + 1) + '" aria-label="下一個：' + L[(i + 1) % L.length][1] + '">›</a></nav>';
  document.body.appendChild(host);
})();
