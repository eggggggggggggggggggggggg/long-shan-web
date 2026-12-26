import os
D=[
('01-almanac','農民曆','打開就是今天這一頁：節氣、梅園在做什麼。可以往前往後翻日子。','想要台灣味、想讓客人常回來看的'),
('02-wait','等','48 小時、10 天、120 天、4 年，用同一把尺畫出來。十二個裡最安靜的一個。','想走禮盒、質感路線的'),
('03-contour','等高線','一張登山地形圖。從燕巢工廠沿南橫公路往上捲，走到寶來梅園。','想強調產地、歡迎人上山的'),
('04-seven','七色','從梅花白到梅精黑，七種顏色，七張滿版海報。','想要大膽、一眼認得的'),
('05-label','老標籤','老蜜餞行的套色標籤，17 樣印成一大張，四樣主打可以撕開看做法。','想要復古、熱鬧、好印在包裝上的'),
('06-scroll','手卷','一幅水墨長卷，從右往左展開。點花苞會開花，說一件小事。','喜歡傳統、穩重的'),
('07-spec','規格書','把代工放第一位。17 項規格表、四條製程線，選好商品就組成詢問單。','主要客人是企業和代工的'),
('08-picturebook','繪本','跟著一顆青梅滾下山，字大句子短，最後有大人看的資料區。','想吸引親子和遊客的'),
('09-story','人物雜誌','一篇長篇報導，兩代人種梅、2009 年的風災、再做一次梅子。','想用故事打動人的'),
('10-mix','調一杯','拉桿調梅漿的濃淡，商品做成手搖店菜單，點好會算合計。','想做年輕客群和飲料代工的'),
('11-typeset','梅子排字','151 顆青梅排出農場電話，往下捲、點商品，同一盤梅子就重新排字。','想讓客人記住電話的'),
('12-keypad','大按鍵','整頁像一支大電話，17 個按鍵就是 17 項商品，按了會記下要買什麼。','長輩和老客戶多的'),
]
cards=''.join(f'''
<li class="d" data-id="{i}">
  <a class="shots" href="{i}/index.html" aria-label="打開第 {n} 號：{t}">
    <img class="pc" src="shared/thumbs/{i}-pc.jpg" width="960" height="600" alt="{t}，電腦版第一屏" {'loading="lazy"' if n>2 else ''}>
    <img class="ph" src="shared/thumbs/{i}-ph.jpg" width="300" height="649" alt="{t}，手機版第一屏" {'loading="lazy"' if n>2 else ''}>
  </a>
  <div class="t"><h2><span class="num">{n}</span>{t}</h2><p>{s}</p><p class="for">適合：{f}</p>
  <div class="act"><a class="open" href="{i}/index.html">打開來看</a><label><input type="checkbox" value="{i}">先留著</label></div></div>
</li>''' for n,(i,t,s,f) in enumerate(D,1))
html=f'''<!doctype html>
<html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>龍山農場、七彩湖生技網站：十二種風格挑一個</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#fff;color:#1b1b1b;font:400 17px/1.7 "Noto Sans TC","Microsoft JhengHei","PingFang TC",sans-serif}}
a{{color:inherit}}:focus-visible{{outline:3px solid #1667d9;outline-offset:3px}}
header,ul{{max-width:1320px;margin:0 auto;padding:0 24px}}header{{padding-top:56px;padding-bottom:24px}}
h1{{font-size:clamp(28px,4vw,44px);line-height:1.3;margin:0 0 12px;font-weight:700;text-wrap:balance}}header p{{margin:0;max-width:44em}}
.bar{{position:sticky;top:0;z-index:2;background:#fff;border-bottom:1px solid #1b1b1b}}
.bar div{{max-width:1320px;margin:0 auto;padding:0 24px;min-height:56px;display:flex;align-items:center;justify-content:space-between;gap:16px}}
button{{font:inherit;min-height:44px;padding:0 18px;background:#fff;border:1px solid #1b1b1b;cursor:pointer}}button[aria-pressed=true]{{background:#1b1b1b;color:#fff}}button:disabled{{opacity:.4;cursor:default}}
ul{{list-style:none;display:grid;grid-template-columns:1fr 1fr;gap:72px 48px;padding-top:40px;padding-bottom:120px}}
.shots{{display:block;position:relative;padding-right:9%;padding-bottom:5%}}.shots img{{display:block;height:auto;border:1px solid #1b1b1b;background:#eee}}
.pc{{width:100%}}.ph{{position:absolute;right:0;bottom:0;width:21%}}
h2{{font-size:26px;line-height:1.3;margin:18px 0 6px}}.num{{display:inline-block;min-width:1.7em;font-weight:400}}
.t p{{margin:0 0 6px}}.for{{color:#555;font-size:15px}}.act{{display:flex;gap:20px;align-items:center;margin-top:12px}}
.open{{display:inline-flex;align-items:center;min-height:44px;padding:0 20px;background:#1b1b1b;color:#fff;text-decoration:none}}.open:hover{{background:#444}}
label{{display:inline-flex;align-items:center;gap:8px;min-height:44px;cursor:pointer}}input{{width:22px;height:22px;accent-color:#1b1b1b}}
body.kept .d:not(.on){{display:none}}
@media(max-width:820px){{ul{{grid-template-columns:1fr;gap:56px}}header{{padding-top:36px}}}}
</style></head><body>
<header><h1>十二種風格，挑一個</h1><p>每一個都是完整的網站，電腦和手機都能看。喜歡的先勾「先留著」，最後只看留下的幾個來比。也可以混搭，例如「3 號的地圖加 9 號的故事」。</p></header>
<div class="bar"><div><span id="c" aria-live="polite">還沒留任何一個</span><button id="b" aria-pressed="false" disabled>只看留下的</button></div></div>
<main><ul>{cards}
</ul></main>
<script>
(function(){{var K='pick10',s=[];try{{s=JSON.parse(localStorage.getItem(K)||'[]')}}catch(e){{}}
var c=document.getElementById('c'),b=document.getElementById('b'),x=[].slice.call(document.querySelectorAll('input'));
function r(){{s=x.filter(function(i){{return i.checked}}).map(function(i){{return i.value}});x.forEach(function(i){{i.closest('.d').classList.toggle('on',i.checked)}});
c.textContent=s.length?'留了 '+s.length+' 個':'還沒留任何一個';b.disabled=!s.length;if(!s.length){{document.body.classList.remove('kept')}}
var k=document.body.classList.contains('kept');b.setAttribute('aria-pressed',k);b.textContent=k?'看全部':'只看留下的';try{{localStorage.setItem(K,JSON.stringify(s))}}catch(e){{}}}}
x.forEach(function(i){{i.checked=s.indexOf(i.value)>-1;i.addEventListener('change',r)}});b.addEventListener('click',function(){{document.body.classList.toggle('kept');r();scrollTo(0,0)}});r()}})();
</script></body></html>'''
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','index.html'),'w',encoding='utf-8').write(html)
