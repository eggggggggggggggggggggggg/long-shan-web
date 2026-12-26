#!/usr/bin/env python3
"""用法: python _work/tools/lint.py <design_dir> — 檢查禁用詞、外部資源、必要資訊、檔案大小。"""
import sys,os,re,glob,html,json
sys.stdout.reconfigure(encoding='utf-8')
d=os.path.abspath(sys.argv[1]); bad=0
src={f:open(f,encoding='utf-8').read() for f in sum((glob.glob(os.path.join(d,'*.'+x)) for x in ('html','css','js')),[]) if not f.endswith('fonts.css')}
h=src[os.path.join(d,'index.html')]; allt='\n'.join(src.values())
def say(m):
    global bad; bad+=1; print('✗',m)
BF=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','禁用詞.json')
if os.path.exists(BF): BAN=json.load(open(BF,encoding='utf-8'))
else: BAN={}; say('找不到 _work/禁用詞.json，沒有檢查禁用詞')
t=re.sub(r'<(script|style)[^>]*>.*?</\1>','',h,flags=re.S); t=html.unescape(re.sub(r'<[^>]+>','',t))+'\n'.join(v for k,v in src.items() if k.endswith('.js'))
for g,ws in BAN.items():
    for w in ws:
        for m in re.finditer((r'(?<![A-Za-z])'+w+r'(?![A-Za-z])') if w.isascii() and w.isalpha() else (w+'(?!會)' if w=='有機' else re.escape(w)),t): say(f"{g}「{w}」: …{t[max(0,m.start()-14):m.end()+14].strip()}…".replace('\n',' '))
for m in set(re.findall(r'(?:src|href)=["\'](https?://[^"\']+)',h))|set(re.findall(r'url\(["\']?(https?://[^)"\']+)',allt)):
    if not re.match(r'https://(www\.google\.com/maps|maps\.google|www\.facebook\.com/jzz5983d|www\.agriharvest\.tw)',m): say('外部連結/資源 '+m)
for need,pat in {'lang':'lang="zh-Hant','viewport':'name="viewport"','description':'name="description"','title':'<title>','tel 農場':'tel:+88676882225','tel 工廠':'tel:+88676141161','龍山農場':'龍山農場','七彩湖生技':'七彩湖生技','統編':'25163114','h1':'<h1'}.items():
    if pat not in h: say('缺 '+need+' '+pat)
if h.count('<h1')!=1: say(f"h1 有 {h.count('<h1')} 個")
if 'type="module"' in h or 'fetch(' in allt: say('file:// 不能用 module / fetch')
if 'prefers-reduced-motion' not in allt: say('沒有 prefers-reduced-motion')
if ':focus' not in allt: say('沒有自訂 focus 樣式')
sc=re.findall('[国产业农园药种类这们过还应发会来与为东车门问间见现实际]',t)
if sc: say('疑似簡體字: '+''.join(sorted(set(sc))))
sz=sum(os.path.getsize(os.path.join(r,f)) for r,_,fs in os.walk(d) for f in fs); print(f'總大小 {sz//1024} KB'); 
if sz>3000*1024: say('超過 3MB')
# 2026 商品目錄
P=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','catalog','products.json'),encoding='utf-8'))
flat=re.sub(r'\s+','',t).replace('Ｑ','Q'); han={200:'二百|兩百',250:'二百五十|兩百五十',380:'三百八十',480:'四百八十',800:'八百'}
for x in P:
    if not re.search(x['name']+r'(?:(?!'+'|'.join(y['name'] for y in P if y['name'] not in x['name'] and x['name'] not in y['name'])+r').){0,90}?(?<!\d)(?:'+str(x['price'])+'|'+han[x['price']]+r')(?!\d)',flat): say(f"目錄：找不到「{x['name']}」後面 90 字內的定價 {x['price']}")
imgs=re.findall(r'<img\b[^>]*>',h)
if len(imgs)<17: say(f'產品照只有 {len(imgs)} 張，目錄有 17 項')
for i in imgs:
    if not re.search(r'\balt="',i): say('圖片沒有 alt: '+i[:80])
    if not (re.search(r'\bwidth=',i) and re.search(r'\bheight=',i)): say('圖片沒寫 width/height: '+i[:80])
for r in set(re.findall(r'(?:src|href|xlink:href)="(?!https?:|tel:|#|data:|mailto:)([^"#?]+)',h))|set(u for u in re.findall(r'url\(["\']?(?!data:|https?:|#)([^)"\'#]+)',allt)):
    if '_work' in r: say('連到 _work: '+r)
    elif not os.path.exists(os.path.join(d,r)): say('檔案不存在: '+r)
if '香梅漿' in allt: say('還有「香梅漿」，要統一成「梅漿」')
for m in re.finditer(r'(?:價格|價錢)[^。<]{0,20}(?:來電|電話|問)',t): say('有定價了，這句要改: '+m.group(0))
# 字型缺字：HTML 看得到的字要在切好的字型裡
from fontTools.ttLib import TTFont
cov=set()
for f in glob.glob(os.path.join(d,'fonts','*.woff2')): cov|=set(TTFont(f).getBestCmap())
miss=sorted(c for c in set(t) if ord(c)>0x2e7f and ord(c) not in cov)
if miss: say('字型裡沒有這些字，重跑 fonts.py: '+''.join(miss))
print('通過' if not bad else f'{bad} 個問題')
