# 產生 index.html（只是省得手打重複的 SVG，成品是純靜態檔）
import math
def use(id,x,y,s=1,r=0): return f'<use href="#{id}" transform="translate({x} {y}) rotate({r}) scale({s})"/>'
A=[(62,72,1.15,10),(178,88,1.25,0),(300,54,1.05,20),(212,136,1.3,-12),(334,76,1.25,30)]
B=[(92,178,1.2,5),(228,205,1.15,40),(194,36,1.05,15),(306,149,1.1,-20)]
C=[(54,124,.95,50),(160,212,.95,0),(134,176,.9,33),(268,113,1,8),(347,139,.85,12),(121,146,.8,20),(28,204,1,25)]
buds=[(57,98,1),(196,60,.9),(183,112,1),(318,22,1),(248,208,.9),(328,146,.9),(280,102,1),(104,196,1),(352,64,.9),(40,196,.9)]
fr=[(66,92,1),(48,138,.95),(188,70,1),(172,108,1.05),(214,152,1.1),(236,146,.95),(302,72,1),(326,98,1),(196,220,1),(300,164,1),(110,176,1.05),(270,128,.9)]
lv=[(60,72,1,-60),(56,112,1,-150),(80,184,1.1,-50),(180,82,1.1,-140),(196,34,1,-70),(188,50,.9,-10),(206,136,1.1,-110),(228,204,1.1,20),(176,210,1,-30),(300,50,1,-150),(316,20,.9,-40),(336,76,1.1,20),(306,150,1,-60),(346,140,1,30),(258,122,1,-80),(128,186,1,-110),(24,206,1,-70)]
bz=[(60,72),(56,112),(80,184),(180,82),(196,34),(206,136),(228,204),(300,50),(316,20),(336,76),(306,150),(346,140),(258,122),(128,186)]
branch='<g fill="none" stroke="#000" stroke-linecap="square" stroke-linejoin="miter"><path stroke-width="12" d="M-8 217 66 188 118 193 186 140 246 131"/><path stroke-width="7.5" d="M244 131 300 92 368 63"/><path stroke-width="5" d="M66 188 54 124 62 72M118 193 160 213 230 205 256 212M186 140 177 88 196 32M246 131 306 150 350 139"/><path stroke-width="3.5" d="M300 92 298 52 320 18M177 88 158 62M54 124 32 104"/></g>'
def g(c,items,id): return f'<g class="{c}">'+''.join(use(id,*i) for i in items)+'</g>'
rain='<g class="rain" stroke="#0c4a35" stroke-width="2.2">'+''.join(f'<path d="M{x} {y}l-9 34"/>' for x,y in [(30,4),(84,24),(116,60),(140,8),(228,14),(250,62),(262,2),(338,6),(20,60),(350,96),(100,116),(150,100),(280,186),(30,150),(330,180),(90,214),(212,176)])+'</g>'
fallen='<g class="fallen">'+''.join(use('fy',*i) for i in [(112,221,1),(262,223,1),(289,220,.95),(338,223,1),(40,223,1)])+'</g>'
petals='<g class="petals">'+''.join(f'<ellipse cx="{x}" cy="{y}" rx="7.5" ry="5.5" transform="rotate({r} {x} {y})" fill="#fadfe2" stroke="#c4161c" stroke-width="1.8"/>' for x,y,r in [(116,60,20),(142,104,-30),(252,66,40),(92,220,10),(256,176,-15),(196,232,25),(300,212,-40),(30,60,30),(340,190,12)])+'</g>'
big=lambda L:[(x,y,round(k*1.28,2),r) for x,y,k,r in L]
SCENE=f'''<svg id="branch" class="branch" data-scene="ripe" viewBox="0 0 360 250" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
{rain}{g('budz',[(x,y,1) for x,y in bz],'bz')}{g('leaves',lv,'lf')}{branch}
{g('buds',buds,'bd')}{g('fa',big(A),'fl')}{g('fb',big(B),'fl')}{g('fc',big(C),'fl')}
{g('fg',fr,'fg')}{g('fr',fr,'fr')}{g('fy',fr[:9],'fy')}
{petals}{fallen}
</svg>'''
petal=''.join(f'<circle cx="{9.4*math.sin(math.radians(72*i)):.1f}" cy="{-9.4*math.cos(math.radians(72*i)):.1f}" r="7.8"/>' for i in range(5))
stam=''.join(f'<path d="M0 0 {8.6*math.sin(math.radians(36+72*i)):.1f} {-8.6*math.cos(math.radians(36+72*i)):.1f}"/>' for i in range(5))
DEFS=f'''<svg class="defs" width="0" height="0" aria-hidden="true" focusable="false"><defs>
<pattern id="dr" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" fill="#fadfe2"/><circle cx="2.5" cy="2.5" r="1.55" fill="#c4161c"/></pattern>
<pattern id="lg" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><rect width="4" height="4" fill="#fadfe2"/><rect width="4" height="2.3" fill="#0c4a35"/></pattern>
<g id="fl"><g fill="#fadfe2" stroke="#c4161c" stroke-width="2.6">{petal}</g><circle r="6" fill="#fadfe2"/><g stroke="#c4161c" stroke-width="1.4">{stam}</g><circle r="2.8" fill="#c4161c"/></g>
<circle id="bd" r="5.2" fill="#c4161c"/>
<path id="bz" d="M0 3Q-5-4 0-12 5-4 0 3Z" fill="#0c4a35"/>
<g id="lf"><path d="M0 0Q10-13 27-9 36-6 44 0 34 7 25 8 9 10 0 0Z" fill="#0c4a35"/><path d="M4 0H34" stroke="#fadfe2" stroke-width="1.4"/></g>
<g id="fg"><circle r="13.5" fill="#0c4a35" stroke="#fadfe2" stroke-width="2"/><path d="M1-11Q-7 0 0 11" fill="none" stroke="#fadfe2" stroke-width="1.8"/></g>
<g id="fr"><circle r="14" fill="url(#lg)" stroke="#0c4a35" stroke-width="2.4"/><path d="M1-12Q-7 0 0 12" fill="none" stroke="#0c4a35" stroke-width="2.2"/></g>
<g id="fy"><circle r="14" fill="url(#dr)" stroke="#c4161c" stroke-width="2.4"/><path d="M1-12Q-7 0 0 12" fill="none" stroke="#c4161c" stroke-width="2.2"/></g>
</defs></svg>'''

def plum(kind):
    base={'5':('#0c4a35','#0c4a35','#fadfe2'),'7':('url(#pg)','#0c4a35','#0c4a35'),'8':('url(#pg)','#0c4a35','#0c4a35'),'y':('url(#pr)','#c4161c','#c4161c')}[kind]
    extra=''
    if kind=='8': extra='<path d="M60 13A47 47 0 0 1 60 107Q44 60 60 13Z" fill="#fadfe2"/><path d="M60 13A47 47 0 0 1 60 107Q44 60 60 13Z" fill="url(#pr)"/>'
    pats='' if kind=='5' else ('<defs><pattern id="pg" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><rect width="7" height="7" fill="#fadfe2"/><rect width="7" height="4" fill="#0c4a35"/></pattern><pattern id="pr" width="7.4" height="7.4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7.4" height="7.4" fill="#fadfe2"/><circle cx="3.7" cy="3.7" r="2.5" fill="#c4161c"/></pattern></defs>' if kind=='7' else '')
    st='#c4161c' if kind=='y' else '#0c4a35'
    return f'<svg class="plum" viewBox="0 0 120 120" aria-hidden="true" focusable="false">{pats}<circle cx="60" cy="60" r="47" fill="{base[0]}" stroke="{base[1]}" stroke-width="5"/>{extra}<circle cx="60" cy="60" r="47" fill="none" stroke="{st}" stroke-width="5"/><path d="M63 15Q36 58 58 105" fill="none" stroke="{base[2]}" stroke-width="4.5"/><path d="M62 16 68 2" stroke="#000" stroke-width="6"/></svg>'

P=[('春分','梅精','5','五到六分熟','48','小時','小火連續熬，中間不熄火',
    '清明前採。果肉硬，手採。','去籽取肉、榨汁，再熬。50 公斤青梅熬成 1 公斤。','顏色烏黑，入口很酸，之後回甘。','青梅','50 毫升／瓶'),
   ('清明前','脆梅','7','七分熟','120','天','封罐以後要等的時間',
    '七分熟就採，採收期限只有十天。','低鹽醃漬後封罐。','直接吃。剩的梅汁可以加水加冰。','青梅、糖、鹽。不添加色素、香料、防腐劑。','650 公克／罐'),
   ('清明後','紫蘇梅','8','八分熟','4','年','梅胚至少要醃這麼久',
    '清明一過，果肉變軟才採。','先用鹽漬約兩星期，再加糖醃。醃滿年份，配上契作農戶種的<span class="nw">紫蘇葉</span>。','直接吃，或拿來燉雞湯、拌<span class="nw">龍鬚菜</span>。','八分熟梅果、紫蘇、糖、鹽。不添加色素、香料、防腐劑。','650 公克／罐'),
   ('穀雨','香梅漿','y','黃熟','6–10','倍','加水稀釋，冷熱都可以',
    '留在樹上變黃才採，果香最濃。','去籽留肉，打成果漿熬煮。','調飲料。開封後放冰箱，三個月內喝完。','黃熟梅','600 毫升／瓶')]
prod=''
for t,n,k,ripe,num,unit,cap,a,b,c,d,e in P:
    prod+=f'''<li class="prod">
<div class="p-head"><span class="p-term">{t}</span><div class="p-ripe">{plum(k)}<span>{ripe}</span></div></div>
<h3>{n}</h3>
<p class="p-num"><b class="tall">{num}</b><span class="u">{unit}</span><span class="cap">{cap}</span></p>
<dl><div><dt>採</dt><dd>{a}</dd></div><div><dt>做</dt><dd>{b}</dd></div><div><dt>吃</dt><dd>{c}</dd></div><div><dt>料</dt><dd>{d}</dd></div><div><dt>裝</dt><dd>{e}</dd></div></dl>
</li>
'''
S=[('冬至','十二月下旬','flower-few','梅花開了，海拔高的地方先開。','樹上在開花，罐裡的梅子還在醃。',['打電話問花開到哪','熱水沖梅漿'],['沒打電話就上山','清明後才想做脆梅']),
 ('小寒','一月上旬','flower-full','元旦過後一週左右，梅花開得最盛。','紫蘇梅的梅胚又過一年。至少要醃四年。',['抬頭看梅花','熱水沖梅漿'],['等到二月才想看花','沒打電話就上山']),
 ('大寒','一月下旬','flower-end','花期到了尾聲。','梅子在罐裡繼續醃。',['打電話問今年的梅','紫蘇梅燉雞湯'],['等到二月才想看花','清明後才想做脆梅']),
 ('立春 雨水 驚蟄','二月到三月中','bare','花期過了，等三月下旬開採。','梅子在罐裡繼續醃。',['打電話問今年的梅','先談代工'],['清明後才想做脆梅','沒打電話就上山']),
 ('春分','三月下旬','green','採收開始。青梅五到七分熟，果肉硬，用手採。','脆梅封罐，要等 120 天。梅精小火熬 48 小時，中間不熄火。',['手採青梅','小火熬梅精'],['採脆梅拖過十天','熬到一半熄火']),
 ('清明','四月上旬','ripe','過了清明，梅子八分熟，果肉變軟，改做紫蘇梅和Q梅。','紫蘇梅先用鹽漬約兩星期，再加糖醃。',['採八分熟的梅','鹽漬紫蘇梅'],['現在才想做脆梅','梅胚沒滿四年就開']),
 ('穀雨','四月下旬','yellow','留在樹上的梅子變黃，果香最濃。採收到四月下旬為止。','黃熟梅去籽留肉，打成果漿，熬成香梅漿。',['等梅子在樹上變黃','熬香梅漿'],['梅子還青就急著採','現在才想做脆梅']),
 ('立夏 小滿','五月','rain','梅雨來，梅子落盡，產季結束。','今年的脆梅還沒滿 120 天，再等等。',['打電話問做好的梅','梅漿加水加冰'],['這時候上山找梅子','脆梅沒滿日子就開']),
 ('芒種 夏至 小暑 大暑 立秋 處暑 白露 秋分 寒露 霜降 立冬 小雪 大雪','六月到十二月中','rest','產季結束了，等年底梅樹開花。','梅子在罐裡繼續醃。清明前封罐的脆梅，到八月上旬都滿 120 天。',['梅漿加水加冰','打電話談代工'],['這時候上山找梅子','清明後才想做脆梅'])]
import re
tcy=lambda t:re.sub(r' ?(\d+|Q) ?',r'<span class="tcy">\1</span>',t)
stage=''
for t,when,sc,f,j,y,ji in S:
    ts=t.split(' ')
    nm=''.join(f'<span>{x}</span>' for x in ts) if len(ts)<4 else '<span>芒種</span><small>到</small><span>大雪</span>'
    li=lambda L:''.join(f'<li>{x}</li>' for x in L)
    stage+=f'''<li class="stage{' on' if t=='清明' else ''}" data-terms="{t}" data-scene="{sc}">
<h3 class="s-term">{nm}</h3><p class="s-when">{when}</p>
<div class="s-cell"><b class="k">梅園</b><p class="s-field">{tcy(f)}</p></div>
<div class="s-cell"><b class="k">罐裡</b><p class="s-jar">{tcy(j)}</p></div>
<div class="s-cell yi"><b class="k">宜</b><ul class="s-yi">{li(y)}</ul></div>
<div class="s-cell ji"><b class="k">忌</b><ul class="s-ji">{li(ji)}</ul></div>
</li>
'''
XUN=['花花花','醃醃醃','醃醃採','採採採','雨雨雨']+['醃醃醃']*6+['醃醃花']
T27=[(5,20),(4,19),(6,21),(5,20),(6,21),(6,21),(7,23),(8,23),(8,23),(8,23),(7,22),(7,22)]
TN='小寒 大寒 立春 雨水 驚蟄 春分 清明 穀雨 立夏 小滿 芒種 夏至 小暑 大暑 立秋 處暑 白露 秋分 寒露 霜降 立冬 小雪 大雪 冬至'.split()
MN='一月 二月 三月 四月 五月 六月 七月 八月 九月 十月 十一月 十二月'.split()
CL={'花':'x-f','採':'x-c','雨':'x-r','醃':'x-y'}
months=''.join(f'''<li><button type="button" data-m="{i+1}" disabled{' aria-current="true"' if i==3 else ''}><b>{MN[i]}</b><span class="tt"><span><i>{T27[i][0]}</i>{TN[2*i]}</span><span><i>{T27[i][1]}</i>{TN[2*i+1]}</span></span><span class="xun">{''.join(f'<i class="{CL[c]}">{c}</i>' for c in XUN[i])}</span></button></li>
''' for i in range(12))
H=[('1961','以前','民國50年','吳家從臺南將軍搬到寶來。',''),
 ('1970','年代','民國59到68年','父親吳同義在山區推廣種梅，把梅子加工成醃漬梅。早年這些梅子外銷日本。',''),
 ('1992','','民國81年','吳崇富從台北回到寶來。他大學讀印刷，當過登山社社長，退伍後在台北做廣告。回來以後成立寶來第一家梅子加工廠，就是龍山農場。種自己的梅，也收附近梅農的梅，很多是布農族人。','w2'),
 ('2001','','民國90年','寶來發展觀光，吳家在自家梅園開了溫泉旅館。',''),
 ('2009','','民國98年8月8日','莫拉克風災。開幕三個月的森林 Villa 沖走了，酒莊沖走了，梅樹林流失十餘公頃。溫泉旅館被劃在土石流危險地帶，不能復業。員工都平安。','w2 black'),
 ('災後','','2009年以後','吳崇富回到老本行，用新的做法，把梅子加工再做一次。','zh'),
 ('2010','','民國99年','一月二十八日，七彩湖生技在燕巢設立。十二月十六日，工廠登記核准。',''),
 ('2016','','民國105年','十二月，七彩湖生技登記為出進口廠商。','')]
hist=''.join(f'''<li class="{c}"><h3><b>{y}</b>{f'<span>{x}</span>' if x else ''}</h3><p class="h-roc">{r}</p><p class="h-txt">{t}</p></li>
''' for y,x,r,t,c in H)

# 相配圖的小圖：實心圓底，圖案用紙色鏤空
p='#fadfe2'
def disc(col,inner): return f'<svg viewBox="0 0 120 120" aria-hidden="true" focusable="false"><circle cx="60" cy="60" r="58" fill="{col}"/>{inner}</svg>'
R,G='#c4161c','#0c4a35'
glass=lambda col,lvl,ins:f'<path d="M36 26H84L77 96H43Z" fill="none" stroke="{p}" stroke-width="5" stroke-linejoin="round"/><path d="M{36+ (lvl-26)*.1+4:.1f} {lvl}H{84-(lvl-26)*.1-4:.1f}L74 92H46Z" fill="{p}"/>{ins}'
IC={
'juice':disc(R,glass(R,48,f'<g fill="{R}"><circle cx="54" cy="80" r="8"/><circle cx="68" cy="72" r="8"/></g>')),
'ice':disc(G,glass(G,42,f'<g fill="none" stroke="{G}" stroke-width="4" stroke-linejoin="round"><path d="M46 52 60 48 63 62 50 66Z"/><path d="M62 66 73 70 69 82 57 78Z"/></g>')),
'shiso':disc(R,f'<path d="M60 14 68 24 77 25 81 36 91 41 90 53 97 62 90 72 88 84 76 88 60 104 44 88 32 84 30 72 23 62 30 53 29 41 39 36 43 25 52 24Z" fill="{p}"/><g stroke="{R}" stroke-width="3" fill="none"><path d="M60 24V100M60 44 42 34M60 44 78 34M60 88 40 78M60 88 80 78"/></g><circle cx="60" cy="63" r="21" fill="{R}"/><path d="M62 47Q50 62 59 80" fill="none" stroke="{p}" stroke-width="3.5"/>'),
'soup':disc(G,f'<path d="M20 62H100Q98 98 74 100H46Q22 98 20 62Z" fill="{p}"/><path d="M38 58Q38 40 55 37 71 35 75 48L77 58Z" fill="{p}"/><path d="M73 44 91 28" stroke="{p}" stroke-width="7"/><circle cx="92" cy="22" r="6" fill="{p}"/><circle cx="98" cy="30" r="6" fill="{p}"/><path d="M34 74H86" stroke="{G}" stroke-width="3.5"/><path d="M34 34Q28 27 34 20T34 8" fill="none" stroke="{p}" stroke-width="4" transform="translate(4 6)"/>'),
'vine':disc(G,f'<g fill="none" stroke="{p}" stroke-width="5" stroke-linecap="round"><path d="M52 108Q50 70 66 24"/><path d="M57 66Q78 62 86 48 92 34 80 32 71 33 74 42 78 48 84 43"/><path d="M53 88Q34 82 28 66 26 54 36 53 44 55 41 63 37 67 33 62"/></g><path d="M62 40Q40 44 30 26 48 16 66 24Z" fill="{p}"/><path d="M53 90Q72 72 94 82 88 102 53 90Z" fill="{p}"/>'),
'syrup':disc(R,f'<path d="M50 14H70V34Q82 42 82 56V104H38V56Q38 42 50 34Z" fill="{p}"/><path d="M50 24H70" stroke="{R}" stroke-width="4"/><circle cx="60" cy="74" r="14" fill="{R}"/><path d="M61 63Q53 74 59 85" fill="none" stroke="{p}" stroke-width="3"/>'),
'hot':disc(G,f'<path d="M24 54H82V78Q82 100 60 100H46Q24 100 24 78Z" fill="{p}"/><path d="M82 62H90Q100 62 100 72 100 84 82 84" fill="none" stroke="{p}" stroke-width="6"/><g fill="none" stroke="{p}" stroke-width="4.5" stroke-linecap="round"><path d="M40 44Q34 36 40 29T40 15M55 44Q49 36 55 29T55 15M70 44Q64 36 70 29T70 15"/></g>'),
'dial':disc('#000',f'<circle cx="60" cy="60" r="42" fill="{p}"/>'+''.join(f'<circle cx="{60+29*math.sin(math.radians(a)):.1f}" cy="{60-29*math.cos(math.radians(a)):.1f}" r="6.4" fill="#000"/>' for a in range(50,341,29)[:10] if True)+'<circle cx="60" cy="60" r="14" fill="#000"/>'),
}
PAIR=[('juice','ice','脆梅汁配冰水','脆梅吃完，罐裡剩的梅汁加水加冰。'),
('shiso','soup','紫蘇梅配雞湯','燉雞湯的時候放幾顆進去。'),
('shiso','vine','紫蘇梅配龍鬚菜','龍鬚菜燙好，跟紫蘇梅一起拌。'),
('syrup','ice','香梅漿配冷水','1 份梅漿，6 到 10 份水。'),
('syrup','hot','香梅漿配熱水','比例一樣，冬天這樣喝。')]
pairs=''.join(f'<li><div class="duo">{IC[a]}{IC[b]}</div><div><h3>{t}</h3><p>{d}</p></div></li>\n' for a,b,t,d in PAIR)
pairs+=f'<li class="ask"><div class="duo">{IC["dial"]}</div><div><h3>你家還有別的配法</h3><p><a href="tel:+88676882225">打電話講給我們聽</a></p></div></li>\n'

# 海拔圖：400 到 1300 公尺，y = 280-(h-300)*0.24
import re
yy=lambda h:300-(h-300)*0.25
hill='M0 300V284L26 270 48 246 74 232 94 196 120 180 141 142 163 126 182 88 200 76 218 46 232 36 246 56 256 70 268 104 282 122 292 160 304 186 312 226 326 250 334 300Z'
trees=[(66,254),(90,238),(84,262),(106,206),(112,226),(124,192),(136,206),(130,236),(142,168),(150,186),(160,158),(158,204),(172,176),(170,132),(184,152),(190,192),(188,112),(206,130),(204,168),(218,98),(228,146),(222,182),(240,112),(246,166),(262,144),(258,192),(236,206),(276,176),(206,214),(176,226),(232,72),(286,214)]
hill=re.sub(r'([ML ]|(?<=\d) )(\d+) (\d+)',lambda m:f'{m[1]}{int(m[2])*.82:.0f} {m[3]}',hill.replace('M0 300V284L','M0 300 0 284 '))
trees=[(round(a*.82),b) for a,b in trees]
hillsvg=f'''<svg viewBox="0 0 420 330" role="img" aria-label="海拔示意圖。梅園從約400公尺分布到1,300公尺，主要在800公尺上下。寶來瞭望台在1,200公尺，荖濃溪在山腳。">
<defs><pattern id="hl" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="1.7" y="2" fill="#0c4a35"/></pattern></defs>
<path d="{hill}" fill="url(#hl)" stroke="#0c4a35" stroke-width="3" stroke-linejoin="miter"/>
<g fill="#fadfe2" stroke="#c4161c" stroke-width="3">{''.join(f'<circle cx="{x}" cy="{y+4}" r="5.6"/>' for x,y in trees)}</g>
<g stroke="#000" stroke-width="1.4"><path d="M184 {yy(1300)}H420M210 {yy(1200)}H420" /><path d="M102 {yy(800)}H420" stroke-width="3"/><path d="M15 {yy(400)}H420"/></g>
<path d="M164 {yy(1200)+3}l-10-19h20z" fill="#c4161c"/><path d="M164 {yy(1200)}H212" stroke="#000" stroke-width="1.4"/>
<g fill="none" stroke="#0c4a35" stroke-width="3"><path d="M0 310q10-8 20 0t20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0M0 322q10-8 20 0t20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0"/></g>
</svg>'''
L=lambda h,t,c='':f'<li class="{c}" style="top:{yy(h)/330*100:.2f}%"><b>{h:,}</b>{t}</li>'
hill_labels='<ol class="alt" aria-hidden="true">'+L(1300,'梅園最高處')+L(1200,'寶來瞭望台','under')+L(800,'梅園多在這一帶','main')+L(400,'梅園最低處')+'</ol>'

MAP='https://www.google.com/maps/search/?api=1&amp;query='
from urllib.parse import quote
A1,A2='高雄市六龜區寶來里中正路140之8號','高雄市燕巢區安招里安林一街5號'
flower4=''.join(f'<svg class="cor c{i}" viewBox="-20 -20 40 40" aria-hidden="true" focusable="false"><g fill="currentColor">{petal}</g><circle r="3.6" fill="var(--hole)"/></svg>' for i in range(4))

html=f'''<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>寶來梅子曆｜龍山農場、七彩湖生技</title>
<meta name="description" content="龍山農場在高雄六龜寶來種梅、收梅、做梅子加工。七彩湖生技是同一家人在高雄燕巢的食品工廠。脆梅、紫蘇梅、梅精、香梅漿，也談代工。農場電話 07-688-2225。">
<meta name="theme-color" content="#c4161c">
<link rel="stylesheet" href="fonts.css">
<link rel="stylesheet" href="style.css">
</head>
<body>
{DEFS}
<a class="skip" href="#today">跳到今天這一頁</a>
<div class="book">
<header class="tabs">
<a class="t-name" href="#today">寶來梅子曆</a>
<nav aria-label="目錄"><a href="#where">兩個地方</a><a href="#plums">四樣梅</a><a href="#year">行事曆</a><a href="#history">大事</a><a href="#oem">代工</a><a href="#shops">店家</a></nav>
<a class="t-call" href="tel:+88676882225">打給農場<span> 07-688-2225</span></a>
</header>
<main>

<section id="today" class="today" aria-label="今天這一頁">
<div class="names">
<h1><span>龍山農場</span><span>七彩湖生技</span></h1>
<p>同一家人，在高雄做梅子。<br>山上寶來是農場，<br>山下燕巢是工廠。</p>
</div>

<div class="term">
<p class="t-big" data-f="term">清明</p>
<ul>
<li data-f="nth">今天交清明</li>
<li data-f="qm">青梅採到今天</li>
<li data-f="next"><span class="nw">4月20日穀雨，</span><span class="nw">還有 15 天</span></li>
</ul>
</div>

<div class="stack" >
<div id="leaf" class="leaf one">
<p class="l-top"><span data-f="year">2027年</span><b data-f="month">四月</b><span data-f="roc">民國116年</span></p>
<div class="l-yi"><b>宜</b><ul data-f="yi"><li>採八分熟的梅</li><li>鹽漬紫蘇梅</li></ul></div>
<p class="l-day"><span class="tall" data-f="day">5</span></p>
<div class="l-ji"><b>忌</b><ul data-f="ji"><li>現在才想做脆梅</li><li>梅胚沒滿四年就開</li></ul></div>
<p class="l-week" data-f="week">星期一</p>
</div>
</div>
<div class="turn">
<button type="button" id="prev">翻回前一天</button><button type="button" id="back" disabled>這一頁是今天</button><button type="button" id="next">撕到後一天</button>
</div>

<div class="now">
<div class="n-field">
{SCENE}
<h2>梅園</h2>
<p data-f="field">過了清明，梅子八分熟，果肉變軟，改做紫蘇梅和Q梅。</p>
</div>
<div class="n-jar">
<svg class="jar" viewBox="0 0 70 96" aria-hidden="true" focusable="false"><rect id="fill" x="8" y="82" width="54" height="0" fill="#0c4a35"/><g fill="#fadfe2" stroke="#0c4a35" stroke-width="2.4"><circle cx="20" cy="73" r="8.5"/><circle cx="38" cy="74" r="8.5"/><circle cx="52" cy="66" r="8"/><circle cx="29" cy="59" r="8.5"/><circle cx="44" cy="50" r="8.5"/><circle cx="19" cy="45" r="8.5"/><circle cx="33" cy="37" r="8"/><circle cx="51" cy="34" r="8"/></g><path d="M8 22H62V84H8Z" fill="none" stroke="#000" stroke-width="4"/><path d="M4 7H66V22H4Z" fill="#c4161c"/></svg>
<div>
<h2>罐裡</h2>
<p data-f="jar">紫蘇梅先用鹽漬約兩星期，再加糖醃。</p>
<dl><div><dt>脆梅</dt><dd data-f="crisp">清明封罐的話，8月3日滿 120 天</dd></div><div><dt>紫蘇梅</dt><dd data-f="shiso">梅胚至少醃四年才配紫蘇葉</dd></div></dl>
</div>
</div>
<p class="n-note">這裡照往年的節奏推算，每年早晚差幾天。上山前先打電話。</p>
</div>

<div class="band">
<div class="b-year"><button type="button" id="yPrev" class="js-only">看2026</button><b data-f="yNow">2027</b><button type="button" id="yNext" class="js-only">看2028</button></div>
<ol id="months" class="months" aria-label="十二個月，點了跳到那個月">
{months}</ol>
</div>
<ol id="days" class="days js-only" aria-label="這個月的每一天"></ol>
<p class="vh" aria-live="polite" data-f="live"></p>
</section>

<section id="where" class="sheet s-green" aria-labelledby="h-where">
<h2 id="h-where" class="spine"><span>一家人</span><span>兩個地方</span></h2>
<div class="where">
<div class="w-two">
<article><h3>龍山農場</h3><p class="w-at">高雄六龜寶來，南橫公路（台20線）旁</p><p>種梅，也向附近的梅農收梅，把梅子做成脆梅、紫蘇梅、梅精、梅漿。梅子加工代工是主軸，同時做自己的品牌。</p></article>
<article><h3>七彩湖生技</h3><p class="w-at">高雄燕巢</p><p>食品工廠。登記的產業類別是「08 食品製造業」，也登記做飲料製造。2016 年起是登記的出進口廠商。</p></article>
</div>
<div class="w-hill">
<h3>寶來的梅園在多高的地方</h3>
<div class="hill">{hillsvg}{hill_labels}</div>
<p class="w-river">山腳是荖濃溪。單位是公尺，都是約數。</p>
</div>
<dl class="w-facts">
<div><dt>位置</dt><dd>梅園集中在竹林休閒農業區。冬天開花，高處先開。</dd></div>
<div><dt>品種</dt><dd>胭脂梅、二青種。果粒小，賣相比不上南投的大青種，熟了以後果香濃，適合加工。</dd></div>
<div><dt>樹齡</dt><dd>六龜的梅樹多是 30 到 40 年以上的老樹。</dd></div>
<div><dt>香氣</dt><dd>六龜區農會形容，熟梅帶水蜜桃、蘋果、百香果的香氣。</dd></div>
<div><dt>山區</dt><dd>南橫山區的青梅，約占全台七成以上（農傳媒 2021）。</dd></div>
<div><dt>高雄</dt><dd>全台青梅種植面積最大的縣市，約 1,378 公頃（高雄市農業局 2025）。</dd></div>
</dl>
</div>
</section>

<section id="plums" class="sheet s-red" aria-labelledby="h-plums">
<h2 id="h-plums" class="spine"><span>四樣梅</span><span>照節氣採</span></h2>
<div class="plums">
<ol class="prods">
{prod}</ol>
<p class="p-more">Q梅和其他梅製品，還有每一樣現在有沒有貨，<a href="tel:+88676882225">打 07-688-2225 問農場</a>。</p>
</div>
</section>

<section id="year" class="sheet s-green" aria-labelledby="h-year">
<h2 id="h-year" class="spine"><span>梅園</span><span>行事曆</span></h2>
<ol class="stages">
<li class="labels" aria-hidden="true"><span>節氣</span><span></span><span>梅園</span><span>罐裡</span><span>宜</span><span>忌</span></li>
{stage}</ol>
</section>

<section id="pairs" class="sheet s-red" aria-labelledby="h-pairs">
<h2 id="h-pairs" class="spine"><span>梅子</span><span>相配圖</span></h2>
<div class="pairs">
<p class="lead">農民曆封底都有一張食物相剋圖。<br>我們只畫配得來的。</p>
<ul>
{pairs}</ul>
</div>
</section>

<section id="history" class="sheet s-black" aria-labelledby="h-history">
<h2 id="h-history" class="spine"><span>吳家</span><span>歷年大事</span></h2>
<div class="history">
<ol>
{hist}</ol>
<p class="h-foot">家族梅園全盛時期約 30 公頃。龍山農場曾獲「全省優良農場」。</p>
</div>
</section>

<section id="oem" class="sheet s-green" aria-labelledby="h-oem">
<h2 id="h-oem" class="spine"><span>找我們</span><span>代工</span></h2>
<div class="oem">
<div class="o-say">
<p class="lead">龍山農場的主要工作，<br>就是幫別人把梅子做好。</p>
<p>農場過去供應黃梅原料給蜜餞廠和飲料業者，現在以梅子加工代工為主。七彩湖生技在燕巢有登記的食品工廠，也有出進口廠商登記。</p>
<p>數量、包裝、交期、檢驗文件，談過才知道。直接打電話最快。</p>
<p class="o-btn"><a class="btn" href="tel:+88676882225">打給龍山農場 07-688-2225</a><a class="btn alt-btn" href="tel:+88676141161">打給七彩湖生技 07-614-1161</a></p>
</div>
<div class="memo">
<h3>打電話以前，先想好這幾樣</h3>
<dl>
<div><dt>做什麼</dt><dd>脆梅、紫蘇梅、梅精、梅漿，或別的梅製品。</dd></div>
<div><dt>多少</dt><dd>講個大概就可以開始談。</dd></div>
<div><dt>怎麼包</dt><dd>想裝多大、用什麼裝，先講出來。</dd></div>
<div><dt>幾時要</dt><dd>脆梅的青梅清明前採，採收期限只有十天。要趕那一批，早點打來。</dd></div>
<div><dt>文件</dt><dd>先問清楚你的通路要哪些檢驗文件。</dd></div>
</dl>
</div>
</div>
</section>

<section id="shops" class="shops" aria-labelledby="h-shops">
<h2 id="h-shops">店家電話</h2>
<address class="ad ad1">{flower4}
<p class="ad-do">種梅　收梅　梅子加工　代工</p>
<h3>龍山農場</h3>
<a class="ad-tel" href="tel:+88676882225"><span>打給農場</span><b>07-688-2225</b></a>
<p class="ad-at">{A1}</p>
<p class="ad-tip">去之前請先來電</p>
<p class="ad-links"><a href="{MAP}{quote(A1)}" target="_blank" rel="noopener">用 Google 地圖看農場位置</a><a href="https://www.facebook.com/jzz5983d/" target="_blank" rel="noopener">看農場的臉書粉專</a></p>
</address>
<address class="ad ad2">{flower4}
<p class="ad-do">食品製造　飲料製造　出進口</p>
<h3>七彩湖生技<small>有限公司</small></h3>
<p class="ad-en" lang="en">CHITSAIHU BIOTECH CO., LTD.</p>
<a class="ad-tel" href="tel:+88676141161"><span>打給工廠</span><b>07-614-1161</b></a>
<p class="ad-at">{A2}</p>
<dl class="ad-no"><div><dt>統一編號</dt><dd>25163114</dd></div><div><dt>食品業者登錄字號</dt><dd>E-125163114-00001-6</dd></div></dl>
<p class="ad-links"><a href="{MAP}{quote(A2)}" target="_blank" rel="noopener">用 Google 地圖看工廠位置</a></p>
</address>
</section>
</main>

<footer class="colophon">
<p class="gift">龍山農場　七彩湖生技　敬贈</p>
<p>節氣依太陽位置推算，以台灣時間為準。訂購、詢問都用電話。</p>
<p>資料來源：農傳媒 2021、元氣網 2020、《高雄農訓》第102期 2011、六龜區農會 2025、高雄市農業局 2025。</p>
</footer>
</div>
<script src="main.js"></script>
</body>
</html>
'''
open('/work/site/01-almanac/index.html','w').write(html)
