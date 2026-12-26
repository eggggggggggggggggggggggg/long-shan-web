# 產生 index.html（只是省得手打重複的管線標記，成品是純 HTML）
import urllib.parse as u
def use(i,w,h,c=''): return f'<svg class="sym {c}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-hidden="true" focusable="false"><use href="#{i}"/></svg>'
def gauge(f,extra=0):
    C=75.4
    e=f'<circle cx="36" cy="36" r="12" fill="none" stroke="#FFCF00" stroke-opacity=".45" stroke-width="24" stroke-dasharray="{C*extra:.1f} {C}" stroke-dashoffset="{-C*f:.1f}" transform="rotate(-90 36 36)"/>' if extra else ''
    return f'<svg class="sym" width="72" height="72" viewBox="0 0 72 72" aria-hidden="true" focusable="false"><circle cx="36" cy="36" r="30" fill="#fff" stroke="#0E3358" stroke-width="3"/>{e}<circle cx="36" cy="36" r="12" fill="none" stroke="#FFCF00" stroke-width="24" stroke-dasharray="{C*f:.1f} {C}" transform="rotate(-90 36 36)"/><circle cx="36" cy="36" r="26" fill="none" stroke="#0E3358" stroke-width="5" stroke-dasharray="2 14.34" stroke-dashoffset="1" transform="rotate(-90 36 36)"/></svg>'
n=lambda s:f'<span class="n">{s}</span>'
def st(col,sym,big,note='',cls=''):
    return f'            <li class="st c{col} {cls}">{sym}<p class="big">{big}</p>'+(f'<p class="note">{note}</p>' if note else '')+'</li>\n'
jar=use('s-jar',72,72); off=use('s-off',72,72)
tanks='<span class="tanks">'+use('s-slim',32,72)*4+'</span>'
lanes=[
 dict(id='extract',name='梅精',st=[
  st(1,gauge(.5,.1),n('5–6')+' 分熟','清明前，手採'),
  st(2,use('s-pit',72,72),'去籽','取果肉'),
  st(3,use('s-press',72,72),'榨汁'),
  st(4,use('s-kettle',72,72),n('48')+' 小時','小火連續熬，不間斷'),
  st(5,use('s-reduce',72,72,'turn'),n('50')+' 公斤變 '+n('1')+' 公斤','濃縮','tight'),
  st(6,use('s-vial',72,72),n('50')+' 毫升','一瓶','end'),
  st(7,off,'用法','請來電詢問','buyer')],
  spec=[('規格','50 毫升／瓶'),('原料','青梅'),('採收','清明前，五到六分熟，手採'),('做法','去籽取肉、榨汁，小火連續熬 48 小時，中間不停'),('濃縮','50 公斤熬成 1 公斤'),('顏色味道','顏色烏黑。入口很酸，之後回甘')]),
 dict(id='crisp',name='脆梅',st=[
  st(1,gauge(.7),n('7')+' 分熟','清明前，手採'),
  st(2,use('s-timer',72,72),n('10')+' 天','採收期限'),
  st(4,use('s-tank',72,72),'低鹽醃漬','加糖、鹽'),
  st(5,use('s-cap',72,72),n('120')+' 天','封罐'),
  st(6,jar,n('650')+' 公克','一罐','end'),
  st(7,off,'直接吃','梅汁加水加冰','buyer')],
  spec=[('規格','650 公克／罐'),('原料','青梅、糖、鹽'),('採收','清明前，七分熟，手採。採收期限只有十天'),('做法','低鹽醃漬後封罐，封罐 120 天'),('添加物','不添加色素、香料、防腐劑'),('吃法','直接吃。剩的梅汁可以加水加冰')]),
 dict(id='shiso',name='紫蘇梅',st=[
  st(1,gauge(.8),n('8')+' 分熟','清明後，果肉變軟'),
  st(3,use('s-tank',72,72),'約 '+n('2')+' 星期','先用鹽漬'),
  st(4,tanks,'至少 '+n('4')+' 年','加糖醃梅胚','long'),
  st(5,use('s-leaf',72,72),'加紫蘇葉','契作農戶種的'),
  st(6,jar,n('650')+' 公克','一罐','end'),
  st(7,off,'直接吃','也可以燉湯、拌菜','buyer')],
  spec=[('規格','650 公克／罐'),('原料','八分熟梅果、紫蘇、糖、鹽'),('採收','清明後，八分熟，果肉變軟'),('做法','先用鹽漬約兩星期，再加糖醃。梅胚至少醃四年，再配上契作農戶種的紫蘇葉'),('添加物','不添加色素、香料、防腐劑'),('吃法','直接吃，或拿來燉雞湯、拌龍鬚菜')]),
 dict(id='puree',name='香梅漿',st=[
  st(1,gauge(1),'黃熟','留在樹上變黃才採'),
  st(2,use('s-pit',72,72),'去籽','留果肉'),
  st(3,use('s-pulp',72,72),'打成果漿'),
  st(4,use('s-kettle',72,72),'熬煮'),
  st(6,use('s-bottle',72,72),n('600')+' 毫升','一瓶','end'),
  st(7,use('s-glass',72,72),n('6–10')+' 倍','加水，冷熱都可以','buyer')],
  spec=[('規格','600 毫升／瓶'),('原料','黃熟梅'),('採收','等梅子在樹上變黃才採'),('做法','去籽留肉，打成果漿熬煮'),('稀釋','加水 6 到 10 倍，冷熱都可以'),('保存','開封後冷藏，三個月內喝完')]),
]
L=''
for l in lanes:
    dl=''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a,b in l['spec'])+'<div class="ask"><dt>最低量、包裝、交期、檢驗文件</dt><dd>來電談</dd></div>'
    L+=f'''        <li class="lane" data-lane="{l['name']}">
          <div class="run">
            <h3><button class="valve" type="button" aria-expanded="true" aria-controls="spec-{l['id']}">{use('s-valve',56,56,'v')}<span class="plate"><b>{l['name']}</b><span class="act">看規格</span></span></button></h3>
            <ol class="stations">
{''.join(l['st'])}            </ol>
          </div>
          <div class="spec" id="spec-{l['id']}"><div class="spec-in">
            <dl class="sheet" aria-label="{l['name']}規格表">{dl}</dl>
            <a class="btn line" href="#ask" data-item="{l['name']}">把{l['name']}帶進詢問單</a>
          </div></div>
        </li>
'''
m=lambda a:'https://www.google.com/maps/search/?api=1&amp;query='+u.quote(a)
A1='高雄市六龜區寶來里中正路140之8號'; A2='高雄市燕巢區安招里安林一街5號'
h=open('/work/work/tpl07.html',encoding='utf-8').read()
h=h.replace('%%LANES%%',L).replace('%%MAP1%%',m(A1)).replace('%%MAP2%%',m(A2))
import re
h=re.sub(r'%%use:([\w-]+):(\d+):(\d+)%%',lambda k:use(k[1],k[2],k[3]),h)
h=h.replace('%%gauge7%%',gauge(.7))
open('/work/site/07-spec/index.html','w',encoding='utf-8').write(h)
