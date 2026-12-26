import sys; sys.path.insert(0,'/tmp/pb')
from scenes import *
OUT='/work/site/08-picturebook'
def land(s,cls,vis=''): return f'<svg class="land {cls}" viewBox="0 0 1600 1000" aria-hidden="true" focusable="false">{s}</svg>' if s else ''
SKY=['#bfe3f2','#cbdcef','#ffe08c','#bfe3f2','#ffd3a3','#d5ece6','#b3bbe8','#a8dcf0','#1f2e5a','#46586e','#2b2550','#aee0ec','#f4a0b0']
def tear(c,i):
    r=rng(300+i); base=[(x,26+9*math.sin(x/170+i)+6*math.sin(x/61+i*2)) for x in range(-20,1640,9)]
    m,_,_=rough(base,False,9,2.2,r); e=vnoise(len(m),6,r)
    up=[(x,y-9*(.35+max(0,.6+e[k])*(.7+.5*r.random()))) for k,(x,y) in enumerate(m)]
    cl=lambda p:p+[(p[-1][0],60),(p[0][0],60)]
    return f'<svg class="tear" viewBox="0 0 1600 50" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false"><path d="{pstr(cl(up))}" fill="#fffdf6"/><path d="{pstr(cl(m))}" fill="{c}"/></svg>'
bm=lambda n:'<svg class="bm" viewBox="-20 -20 40 40" aria-hidden="true"><use href="#bm"/></svg>'*n
def cups():
    g='';
    for i in range(11):
        x=i*40+18; c='#f6a92c' if i==0 else '#5fb4d8'; op='1' if i<7 else '.5'
        if i>0:x+=16
        g+=f'<g transform="translate({x} 0)"><path d="M-15 6L-12 44Q0 48 12 44L15 6Z" fill="#fffdf6" stroke="#23263d" stroke-width="2.6" stroke-linejoin="round"/><path d="M-13 {15 if i else 12}L-11 42Q0 45 11 42L13 {15 if i else 12}Z" fill="{c}" opacity="{op}"/></g>'
    return f'<svg class="cups" viewBox="0 0 456 52" role="img" aria-label="一杯梅漿，配六到十杯水">{g}</svg>'
def fifty():
    r=rng(77);g=''
    for i in range(50): g+=f'<use href="#pl" transform="translate({f1(14+(i%25)*17.4+r.uniform(-1.5,1.5),1)} {f1(14+(i//25)*19+r.uniform(-1.5,1.5),1)})rotate({r.randint(-40,40)})scale(.17)"/>'
    return f'<svg class="fifty" viewBox="0 0 520 48" role="img" aria-label="五十顆青梅熬成一滴梅精" style="--c:#a9d05a">{g}<path d="M490 4C493 14 503 20 503 30C503 39 497 44 490 44C483 44 477 39 477 30C477 20 487 14 490 4Z" fill="#120609" stroke="#ffeede" stroke-width="2.4"/><path d="M483 30q0 6 4 8" stroke="#fff" stroke-width="2.6" fill="none" stroke-linecap="round" opacity=".8"/></svg>'
T=[None]*13
T[1]='''<h2 id="p1">故事從冬天開始。</h2>
<p>十二月底，山上的梅花開了。<br>高的地方先開。<br>元旦過後一個星期，開得最滿。</p>
<p>那時候，小青梅還是一朵花。</p>
<p class="note">這裡是高雄六龜的寶來，在荖濃溪旁邊。梅園多半在海拔800公尺上下，很多梅樹都三、四十歲了。</p>'''
T[2]='''<h2 id="p2">有一位爸爸，<br>找大家來種梅。</h2>
<p>民國50年以前，<br>吳家從臺南將軍搬到寶來。</p>
<p>1970年代，爸爸吳同義<br>在山上推廣種梅。<br>梅子採下來，他拿去醃。<br>早年，這些梅子賣到日本。</p>'''
T[3]='''<h2 id="p3">1992年，<br class="m-br">兒子回來了。</h2>
<p>他叫吳崇富。<br>大學讀印刷，當過登山社社長，<br>退伍以後在台北做廣告。</p>
<p>回到寶來，<br>他開了這裡第一家梅子加工廠，<br>名字叫龍山農場。</p>
<p class="note">農場在南橫公路（台20線）旁邊。</p>'''
T[4]='''<h2 id="p4">什麼時候摘，<br class="m-br">看清明。</h2>
<p>三月下旬開始摘，摘到四月下旬。<br class="m-br">摘的日子不一樣，<br class="m-br">做出來也不一樣。</p>'''
T[5]='''<h2 id="p5">鄰居的梅子也來了。</h2>
<p>龍山農場種自己的梅，<br>也收附近梅農的梅。<br>很多梅農是布農族人。</p>
<p>一籃一籃，掛上去秤。</p>
<p class="note">這裡種的是胭脂梅和二青種，個子小，長得不起眼。六龜區農會說，熟了以後有水蜜桃、蘋果和百香果的香氣。</p>'''
T[6]='''<h2 id="p6">想早點下山的，<br>進罐子。</h2>
<p>七分熟就摘，<br>能摘的日子只有十天。<br>加糖，加一點鹽，把罐子封好。</p>
<p class="big">睡 120 天。</p>
<p>月亮圓了四次，<svg class="moon4 m-only" viewBox="0 0 116 28" aria-hidden="true"><g fill="#fff3c4" stroke="#fffdf6" stroke-width="2"><circle cx="14" cy="14" r="11"/><circle cx="43" cy="14" r="11"/><circle cx="72" cy="14" r="11"/><circle cx="101" cy="14" r="11"/></g></svg><br>脆梅醒了。</p>
<p class="note">打開就能吃。剩下的梅汁，加水加冰也好喝。</p>'''
T[7]='''<h2 id="p7">有一些梅子不急。</h2>
<p>它們留在樹上，<br>等到整顆變黃，最香的時候才摘。<br>去掉籽，打成果漿，下鍋熬。<br>這是香梅漿。</p>
<p class="tight">一份梅漿，加六到十份水。</p>'''+cups()+'''
<p class="note">冷的熱的都可以。開了瓶要冰，三個月內喝完。</p>'''
T[8]=f'''<h2 id="p8">最會睡的，睡四年。</h2>
<p class="years"><span>{bm(1)}第一年，山上開花。它在睡。</span>
<span>{bm(2)}第二年，山上開花。它在睡。</span>
<span>{bm(3)}第三年，它翻了一個身。</span>
<span>{bm(4)}第四年過完，<br>有人幫它蓋上紫蘇葉。</span></p>
<p>早安，紫蘇梅。</p>
<p class="note">八分熟的梅子先用鹽漬約兩星期，再加糖醃。至少四年以後，才配上契作農戶種的紫蘇葉。</p>'''
T[9]='''<h2 id="p9">後來，<br>下了一場很大的雨。</h2>
<p>2009年8月8日，莫拉克颱風。<br>水從山上下來，<br>帶走十多公頃的梅樹，<br class="m-br">帶走酒莊，<br>也帶走剛開幕三個月的森林 Villa。<br>2001年開在梅園裡的溫泉旅館，<br>從此不能再開。</p>
<p>員工都平安。</p>
<p>雨停了，吳崇富回去做梅子。<br>用新的做法，再做一次。</p>'''
T[10]='''<h2 id="p10">不怕熱的，進大鍋。</h2>
<p>清明以前的青梅，<br>去籽，榨汁，開小火。</p>
<p>白天，晚上，白天，晚上。<br>熬 48 個小時，火不能停。</p>
<p class="tight">50公斤，熬到剩1公斤。</p>'''+fifty()+'''
<p>又黑又亮，又很酸。<br>這是梅精。</p>
<p class="note">入口很酸，過一會兒回甘。一瓶50毫升。</p>'''
T[11]='''<h2 id="p11">山下也有一個家。</h2>
<p>小青梅滾到高雄燕巢，<br>看見一間工廠。<br>它叫七彩湖生技。</p>
<p>2010年1月設立，<br>同一年12月，工廠登記核准。<br>登記做的是食品和飲料。</p>
<p>山上的農場，山下的工廠，<br>是同一家人。</p>'''
T[12]='''<h2 id="p12">滾到電話旁邊，<br>故事就說完了。</h2>
<p>想吃梅子，打電話。<br>想上山看看，先打電話。<br>想請我們做梅子，也打電話。</p>
<p class="calls"><a class="btn" href="tel:+88676882225">打給農場 07-688-2225</a><a class="btn b2" href="tel:+88676141161">打給工廠 07-614-1161</a></p>'''
SAY=[None,'我還沒長成梅子呢。|山頂那幾朵，比我早開。|外面好冷。','我以後會長得跟大家一樣高嗎？|他的帽子好大。','他的背包好重。|登山社的，走得很快。|等等我！',
'輕一點，用手摘。|我現在很硬喔。','坐穩了。|我一個人，秤不出來啦。|大家擠一擠。','噓。還沒120天。|呼……|再睡一下。','我變黃了。|聞到了嗎？|再等一天就好。',
'呼……|現在是第幾年？|紫蘇葉好香。','我們在這裡等雨停。|大家都平安。','好熱！|好酸！|還要熬多久？','七種顏色，我數過了。|這裡有工廠耶。','打電話啦。|再滾一次？']
SAY[0]='戳我幹嘛？|往下捲，我就出發。|我很硬，不怕摔。'
SAY[2]='他的帽子好大。|我要長高。|這裡以後都是梅樹。'
secs=''
for i,fn in enumerate(ALL):
    b,m,f,o=fn(); extra='';txt=''
    if i==0:
        txt=f'''<h1 class="title" aria-label="小青梅滾下山"><span>小</span><span>青</span><span>梅</span><span>滾</span><span>下</span><span>山</span></h1>'''
        inner=f'''<div class="land titleland">{txt}</div>
<div class="say cover"><p class="sub">龍山農場和七彩湖生技的繪本</p><p>一家人做四種梅子：<br>脆梅、紫蘇梅、梅精、香梅漿。</p><p>山上是高雄六龜的農場，<br>山下是高雄燕巢的工廠。</p></div>
<p class="hello">往下捲，<br class="m-br">我就出發。</p>'''
    else:
        inner=f'<div class="say">{T[i]}</div>'
        if i==4: inner+='''<div class="land capland"><ul class="picks"><li>清明以前，又青又硬。<br><b>做脆梅，熬梅精。</b></li><li>清明以後，八分熟，<br class="m-br">變軟。<br><b>做紫蘇梅、Q梅。</b></li><li>留在樹上變黃，最香。<br><b>做香梅漿。</b></li></ul></div>
<p class="note rainnote">五月，梅雨來了，梅子落光，今年就收工。</p>'''
    lab='' if i==0 else f' aria-labelledby="p{i}"'
    secs+=f'''
<section class="scene s{i}"{lab} style="--sky:{SKY[i]}" data-say="{SAY[i]}">
{tear(SKY[i],i) if i else ''}<div class="art">{land(b,"back")}{land(m,"mid")}</div>{f'<div class="art fr">{land(f,"front")}</div>' if f else ''}{f'<div class="art ov">{land(o,"over")}</div>' if o else ''}
{inner}
</section>'''
S=STATES; import json
js_states=json.dumps([[s['body'],s['shade'],s.get('face',INK),s.get('leaf','#3f8a45'),s.get('petal',0),s.get('drop',0),s['r'],s['rm'],s['mood']] for s in S],separators=(',',':'))
grown=open('/tmp/pb/grown.html',encoding='utf-8').read()
html=f'''<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>小青梅滾下山｜龍山農場、七彩湖生技</title>
<meta name="description" content="高雄六龜寶來的龍山農場和高雄燕巢的七彩湖生技，同一家人。種梅、收梅，做脆梅、紫蘇梅、梅精、香梅漿，也接梅子加工代工。電話 07-688-2225、07-614-1161。">
<meta name="theme-color" content="#bfe3f2">
<link rel="stylesheet" href="fonts.css">
<link rel="stylesheet" href="style.css">
<script>if(!matchMedia('(prefers-reduced-motion: reduce)').matches)document.documentElement.className='js'</script>
</head>
<body>
<svg width="0" height="0" class="defs" aria-hidden="true" focusable="false"><defs>{defs()}</defs></svg>
<a class="ribbon" href="#grownups">大人看這裡</a>
<main id="book">{secs}
<svg id="trail" aria-hidden="true" focusable="false"></svg>
<button id="roller" type="button" aria-label="戳一下小青梅" hidden><svg viewBox="-90 -90 180 180" aria-hidden="true" focusable="false"><g id="spin">{char(**{k:v for k,v in STATES[0].items() if k not in('r','rm')})}</g></svg></button>
<p id="bubble" role="status" aria-live="polite"></p>
{grown}
</main>
<script>var PLUM_STATES={js_states};</script>
<script src="main.js"></script>
</body>
</html>
'''
open(OUT+'/index.html','w',encoding='utf-8').write(html); print(len(html.encode())//1024,'KB')
