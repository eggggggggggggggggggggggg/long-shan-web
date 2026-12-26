#!/usr/bin/env python3
"""繪本「架子」那一頁：畫木架、遮雨棚、紙牌，並把整段 HTML 寫進 index.html 的 <!--goods--> 和 <!--/goods--> 之間。
從專案根目錄執行：_work/.venv/Scripts/python.exe _work/generators/08-picturebook/stall.py
標記以外的 HTML 不會動。品名、定價讀 _work/catalog/products.json；照片先用 catalog.py 做好。"""
import sys, os, re, json, math
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..')); sys.path.insert(0, HERE)
from PIL import Image
from art import rng, sheet, hill, blob, use, rough, vnoise, pstr, f1
from scenes import char, STATES
SITE = f'{ROOT}/08-picturebook'; IMG = f'{SITE}/img'
SKY = '#9fd8c6'

def svgfile(name, w, h, body, par='none'):
    open(f'{IMG}/{name}.svg', 'w', encoding='utf-8', newline='\n').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" preserveAspectRatio="{par}">{body}</svg>\n')
def dashes(x0, x1, ys, c, o, seed, vert=False):
    r = rng(seed); g = ''
    for y in ys:
        a = x0
        while a < x1:
            L = r.randint(40, 210); j = y + r.uniform(-1.5, 1.5); w = r.choice([2.5, 3.5, 5])
            g += (f'<path d="M{f1(j,1)} {a}v{L}" stroke-width="{w}"/>' if vert else f'<path d="M{a} {f1(j,1)}h{L}" stroke-width="{w}"/>'); a += L + r.randint(40, 170)
    return f'<g stroke="{c}" stroke-linecap="round" fill="none" opacity="{o}">{g}</g>'

# ---------- 木板、柱子、棚頂（CSS 背景用） ----------
for k in (1, 2, 3):
    b = sheet([(-60, 30), (1660, 30), (1660, 62), (-60, 62)], '#b97a3f', 5, 1.8, 9, 610 + k, .26, smooth=False)
    b += dashes(-20, 1600, (42, 53), '#7d4a20', .42, 620 + k)
    b += sheet([(-60, 7), (1660, 7), (1660, 31), (-60, 31)], '#e2ad68', 4, 1.5, 9, 630 + k, 0, smooth=False) + dashes(0, 1600, (19,), '#b97a3f', .4, 640 + k)
    svgfile(f'plank{k}', 1600, 78, b, 'xMidYMid slice')
b = sheet([(9, -60), (35, -60), (35, 4260), (9, 4260)], '#a4683a', 4, 1.6, 9, 650, .2, smooth=False) + dashes(0, 4200, (17, 27), '#6f4120', .4, 651, True)
svgfile('post', 48, 4200, b, 'xMidYMin slice')
b = sheet([(-60, 10), (1660, 10), (1660, 34), (-60, 34)], '#8a5530', 5, 1.8, 9, 655, .22, smooth=False) + dashes(0, 1600, (22,), '#5e3718', .4, 656)
svgfile('beam', 1600, 48, b, 'xMidYMid slice')
# ---------- 紙牌、告示 ----------
svgfile('tag1', 170, 96, sheet([(6, 8), (163, 5), (165, 86), (8, 88)], '#fffdf6', 3, 1.3, 6, 661, .22, smooth=False, edgec='#e6dec7', pr=1))
svgfile('tag2', 170, 96, sheet([(7, 5), (164, 8), (162, 88), (5, 85)], '#fffdf6', 3, 1.3, 6, 662, .22, smooth=False, edgec='#e6dec7', pr=1))
svgfile('sign', 600, 300, sheet([(8, 9), (300, 6), (591, 10), (593, 150), (590, 286), (300, 289), (9, 285), (7, 150)], '#fffdf6', 5, 1.8, 8, 663, .22, smooth=False, edgec='#e6dec7', pr=1))

# ---------- 頁面裡的零件 ----------
def strip(fill, seed, edge='#fffdf6'):
    p = [(1, -8), (99, -8), (99, 96)] + [(50 + 49 * math.cos(math.radians(a)), 96 + 27 * math.sin(math.radians(a))) for a in range(15, 180, 15)] + [(1, 96)]
    return sheet(p, fill, 3.4, 1.1, 5, seed, .2, smooth=False, edgec=edge, pr=1) + '<path d="M4 88q24 5 46 1t46 0" fill="none" stroke="#23263d" stroke-width="3" stroke-dasharray="1 9" stroke-linecap="round" opacity=".28"/>'
defs = ''.join(f'<g id="{i}">{strip(c, s, e)}</g>' for i, c, s, e in [('aw1', '#e2574c', 671, '#fffdf6'), ('aw2', '#d94c42', 672, '#fffdf6'), ('aw3', '#fff1cf', 673, '#e9dcb8')])
defs += ''.join(f'<g id="pt{k}">{sheet(blob(0, 0, 52, 52, .06, 11, 680 + k), "currentColor", 3, 1.1, 5, 680 + k, .1, pr=1)}</g>' for k in (1, 2, 3))

def tear(c, i):
    r = rng(300 + i); base = [(x, 26 + 9 * math.sin(x / 170 + i) + 6 * math.sin(x / 61 + i * 2)) for x in range(-20, 1640, 9)]
    m, _, _ = rough(base, False, 9, 2.2, r); e = vnoise(len(m), 6, r)
    up = [(x, y - 9 * (.35 + max(0, .6 + e[k]) * (.7 + .5 * r.random()))) for k, (x, y) in enumerate(m)]
    cl = lambda p: p + [(p[-1][0], 60), (p[0][0], 60)]
    return f'<svg class="tear" viewBox="0 0 1600 50" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false"><path d="{pstr(cl(up))}" fill="#fffdf6"/><path d="{pstr(cl(m))}" fill="{c}"/></svg>'

land = hill([(-40, 250), (260, 190), (560, 260), (900, 200), (1260, 250), (1640, 150)], '#7cc0ab', 7, 3, 9, 691, .06)
land += hill([(-40, 350), (300, 330), (700, 370), (1100, 340), (1640, 300)], '#5ba150', 7, 3, 9, 692, .08, lines=3, linec='#2f7a43', lineo=.28)
land += ''.join(use(t, x, y, s) for t, x, y, s in [('tr2', 62, 610, 1.9), ('tr1', 178, 640, 1.35), ('tr1', 1546, 612, 1.95), ('tr2', 1432, 645, 1.3)])
land += hill([(-40, 610), (400, 632), (800, 616), (1200, 634), (1640, 606)], '#ffd25e', 8, 2.6, 9, 693, .12, lines=2, linec='#d99a1e', lineo=.4, bottom=800)
sky = use('cl1', 1330, 170, 1.0) + use('cl2', 800, 110, .8) + use('cl2', 60, 480, .9)

def cast(i, mood, name, say, box='-64 -76 128 132'):
    s = {k: v for k, v in STATES[i].items() if k not in ('r', 'rm')}; s.update(petal=0, mood=mood); g = re.sub(r'<g class="petals">.*?</g>', '', char(**s), flags=re.S)
    return f'<svg class="cast" viewBox="{box}" aria-hidden="true" focusable="false" data-name="{name}" data-say="{say}">{g}</svg>'
CAST = cast(6, 'awake', '脆梅', '我睡了120天。|我是綠標那罐。') + cast(8, 'sleep', '紫蘇梅', '呼……|我是紫標那罐。') + cast(7, 'awake', '黃梅', '我做成梅漿了。|我在瓶子裡。')

# ---------- 十七樣 ----------
P = json.load(open(f'{ROOT}/_work/catalog/products.json', encoding='utf-8'))
ALT = {'cuimei': '綠標', 'zisumei': '紫標', 'mimei': '橘標'}
COL = dict(cuimei='#b5d36a', zisumei='#c9a3d6', mimei='#ffb85c', meijing='#f7b6c3', meijiang='#ffd25e', meicu='#c3d98a', zisumeizhi='#dcb0cf',
           meizifen='#f7b6c3', lvcha='#8fcf6e', wulong='#d9a94e', fengli='#ffd84f', tianju='#8adbd0', qmei='#ff9f62', huayingzi='#bba6e6', jiangpian='#ffcf8a', lianwu='#f58fa0', baixiang='#a6d95c')
TILT = [-1.4, 1.1, -.7, 1.6, -.9, .7, -1.1, 1.3, -1.6, 1, -.8, 1.5, -1.2, .9, -1.3, .8, 1.4]
KIND = dict(meijing='pot', meijiang='tall', meicu='tall', zisumeizhi='tall', jiangpian='bag', lianwu='box', baixiang='bag')
li = ''
for i, x in enumerate(P):
    w, h = Image.open(f"{IMG}/{x['id']}.webp").size; k = KIND.get(x['id'], 'jar' if i < 3 else 'can')
    note = f"<small>{x['note']}</small>" if x.get('note') else ''
    li += (f'<li class="k-{k}" style="--h:{h // 2};--r:{TILT[i]}deg;--c:{COL[x["id"]]}"><svg class="pt" viewBox="-60 -60 120 120" aria-hidden="true" focusable="false"><use href="#pt{i % 3 + 1}"/></svg>'
           f'<img src="img/{x["id"]}.webp" alt="{ALT.get(x["id"], "")}{x["pack"]}的{x["name"]}" width="{w}" height="{h}" loading="lazy" decoding="async">'
           f'<div class="tag"><p class="no"><span class="vh">編號</span>{i + 1}</p><h3>{x["name"]}</h3>{note}<p><b>{x["price"]}</b>元</p></div></li>\n')
awn = ''.join(f'<svg viewBox="0 0 100 126" class="{"cr" if i % 2 else "rd"}"><use href="#aw{3 if i % 2 else 1 + (i // 2) % 2}"/></svg>' for i in range(13))

html = f'''<!--goods-->
<section class="shop" id="goods" aria-labelledby="gs" style="--sky:{SKY}">
<svg width="0" height="0" class="defs" aria-hidden="true" focusable="false"><defs>{defs}</defs></svg>
{tear(SKY, 13)}<svg class="shopsky" viewBox="0 0 1600 600" preserveAspectRatio="xMidYMin slice" aria-hidden="true" focusable="false">{sky}</svg><svg class="shopland" viewBox="0 0 1600 760" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">{land}</svg>
<div class="shopin">
<div class="intro"><h2 id="gs">架子上有17樣。</h2>
<p>滾了一圈，大家都在這裡。<br>有梅子，也有薑片、蓮霧、<span class="nb">百香果。</span></p>
<p>紙牌上有編號、名字和定價。<br>想要哪幾樣，打電話給農場。</p>
<p class="note">照2026年商品目錄排的。<span class="nb">照片僅供參考，</span><span class="nb">包裝以實物為準。</span></p></div>
<div class="stall">
<div class="top"><p class="hello tip" id="tip" role="status">有七罐長得很像，<br>看編號就不會錯。</p>{CAST}</div>
<div class="wall" aria-hidden="true"></div>
<div class="roof" aria-hidden="true">{awn}</div>
<p class="brand">龍山梅</p>
<ul class="shelf">
{li}</ul>
<div class="order"><h3>要訂，打給農場</h3>
<p>說品名和數量。</p>
<p>運費、怎麼付錢，<span class="nb">電話裡問。</span></p>
<a class="btn" href="tel:+88676882225">打給農場 07-688-2225</a>
<p class="small">我們沒有網路購物車，<span class="nb">訂購都是打電話。</span></p></div>
</div>
</div>
</section>
<!--/goods-->'''
f = f'{SITE}/index.html'; t = open(f, encoding='utf-8').read()
if '<!--goods-->' in t: t = re.sub(r'<!--goods-->.*?<!--/goods-->', lambda m: html, t, flags=re.S)
else: t = t.replace('<section class="grown" id="grownups"', html + '\n<section class="grown" id="grownups"', 1)
open(f, 'w', encoding='utf-8', newline='\n').write(t); print('goods', len(html.encode()) // 1024, 'KB  index', len(t.encode()) // 1024, 'KB')
