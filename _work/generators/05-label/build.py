import sys; sys.path.insert(0,'/tmp/b05')
from art import *
from urllib.parse import quote
import json
D='/work/site/05-label'
t=open('/tmp/b05/tpl.html').read()
m={'DEFS':defs(),'A':art_a(),'B':art_b(),'C':art_c(),'D':art_d(),'HERO':hero_art(),
'HERORAYS':rays_bg('hero-rays',500,400,1000,1000,28,'#fff'),
'NV1':name_v('龍山農場','#fff','nv'),'NH1':name_h('龍山農場','#fff','nh'),'NV2':name_v('七彩湖生技',Y,'nv'),'NH2':name_h('七彩湖生技',Y,'nh'),
'H_PLUMS':head(['四張標籤','都撕得開'],'lt',620,190,'#fff',22,N,[(30,0),(0,30)]),
'H_FAMILY':head(['大學讀印刷的人','回寶來做梅子'],'lt',900,150,N,16),
'H_OEM':head(['梅子代工'],'lt',900,300,Y,0),
'U_A':big('120天',[(0,.17),(.17,.45),(.45,.73),(.73,1)],'#fff',420,360,'ua'),'U_B':big('四年',None,Y,420,190,'ub'),'U_D':big('6到10倍',[(0,.16),(.19,.42),(.46,.56),(.58,.74),(.77,1)],Y,420,200,'ud',(70,0)),
'H_ORDER':head(['要訂梅子','打電話'],'lt',560,250,'#fff',20,N),
'N1':head(['龍山農場'],'lt',560,120,'#fff'),'N2':head(['七彩湖生技'],'lt',560,120,N),
'MAP1':quote('高雄市六龜區寶來里中正路140之8號'),'MAP2':quote('高雄市燕巢區安招里安林一街5號')}
m.update(swatches())
for k,v in m.items(): t=t.replace(f'@@{k}@@',v)
assert '@@' not in t, t[t.index('@@'):][:40]
open(D+'/index.html','w').write(t)
json.dump([{"family":"Lubrifont","src":"WDXLLubrifontTC","weight":400},{"family":"Sans","src":"NotoSansTC","weight":500},{"family":"Sans","src":"NotoSansTC","weight":800}],open(D+'/fonts.json','w'),ensure_ascii=False,indent=1)
print(len(t.encode())//1024,'KB html')
