from art import *
INK='#23263d'; PAPER='#fffdf6'
# ---------- shared pieces ----------
def defs():
    o=''
    # leaf (points right, base at 0,0) colour = currentColor
    o+='<g id="lf">'+sheet(leafpts(100,46,6),'currentColor',2.6,.9,5,11,0,pr=1)+'<path d="M6 1Q50-6 92 5M34-2l14-12M54-2l12-10M38 0l12 12M58 1l12 9" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" opacity=".35"/></g>'
    o+='<g id="lf2">'+sheet(leafpts(100,54,-10),'currentColor',2.6,.9,5,12,0,pr=1)+'<path d="M6 0Q50 2 90-8M32 0l14-14M52 0l12-12M36 1l14 12" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" opacity=".35"/></g>'
    # plain plum, r~46, colour var(--c)
    o+='<g id="pl">'+sheet([(0,-46),(30,-38),(47,0),(32,37),(0,47),(-33,36),(-47,0),(-31,-37)],'var(--c,#8fc447)',2.6,.8,5,21,.12,pr=1)
    o+='<path d="M4-43C20-26 24-4 17 14" fill="none" stroke="#1b2440" stroke-width="3.4" stroke-linecap="round" opacity=".28"/><path d="M-33-8C-32-21-24-30-15-33" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".5"/></g>'
    # blossoms
    for i,(c,e,s) in enumerate([('#fffaf6','#f6cfd8',31),('#f7b6c3','#fffaf6',41),('#f4a0b0','#fff3f3',47)]):
        g='';r=rng(s)
        for k in range(5):
            a=-90+k*72+r.uniform(-7,7);t=math.radians(a);d=27+r.uniform(-1.5,2)
            g+=sheet(blob(math.cos(t)*d,math.sin(t)*d,23+r.uniform(-1.5,2),23+r.uniform(-2,2),.07,8,s+k),c,2.6,.8,4.5,s+k,.10,edgec=e,pr=1)
        st=''.join(f'M0 0L{f1(math.cos(t)*l,0)} {f1(math.sin(t)*l,0)}' for t,l in [(math.radians(j*40+r.uniform(-9,9)),r.uniform(17,25)) for j in range(9)])
        do=''.join(f'<circle cx="{f1(math.cos(t)*l,0)}" cy="{f1(math.sin(t)*l,0)}" r="2.7"/>' for t,l in [(math.radians(j*40+r.uniform(-9,9)),r.uniform(18,26)) for j in range(9)])
        g+=f'<path d="{st}" stroke="#c8506d" stroke-width="1.6"/><g fill="#e9a21f">{do}</g><circle r="6" fill="#c8506d"/>'
        o+=f'<g id="bl{i+1}">{g}</g>'
    # puff
    o+='<g id="pf1">'+sheet(blob(0,0,50,44,.11,10,51),'currentColor',4,1.8,6,51,.10,pr=0)+'</g><g id="pf2">'+sheet(blob(0,0,56,40,.13,11,52),'currentColor',4,1.8,6,52,.10,pr=0)+'</g>'
    # round tree, base at 0,0
    o+='<g id="tr1">'+limb([(0,6,17),(3,-40,12),(0,-86,8)],'#6d4a35',2,1,6,61,0)+sheet(blob(0,-104,58,50,.10,10,62),'#2f7a43',4,2,6,62,.12)+sheet(blob(-14,-116,34,26,.14,9,63),'#5ba150',0,1.6,6,63,0)+'</g>'
    o+='<g id="tr2">'+limb([(0,6,15),(-3,-40,11),(2,-80,8)],'#6d4a35',2,1,6,64,0)+sheet(blob(2,-100,48,56,.10,10,65),'#3f8a45',4,2,6,65,.12)+sheet(blob(14,-116,24,28,.14,9,66),'#8cc063',0,1.6,6,66,0)+'</g>'
    # cloud
    o+='<g id="cl1">'+sheet([(-150,30),(-140,-8),(-96,-22),(-74,-62),(-20,-72),(22,-46),(66,-58),(104,-28),(148,-14),(160,26),(80,38),(-60,38)],'#ffffff',6,2.6,8,71,.10,edgec='#e4f3f8')+'</g>'
    o+='<g id="cl2">'+sheet([(-110,22),(-96,-10),(-50,-20),(-26,-46),(30,-44),(56,-14),(110,-6),(122,22),(40,32),(-50,32)],'#ffffff',6,2.6,8,72,.10,edgec='#e4f3f8')+'</g>'
    # little blossom marker
    o+='<g id="bm">'+''.join(f'<circle cx="{f1(math.cos(math.radians(-90+72*k))*9,1)}" cy="{f1(math.sin(math.radians(-90+72*k))*9,1)}" r="8" fill="#f9c3ce"/>' for k in range(5))+'<circle r="4.5" fill="#ffd25e"/></g>'
    return o

# ---------- the character: a stubborn little green plum ----------
RND=[0,-46, 26,-47,47,-27,47,1, 47,29,27,47,1,47, -27,47,-47,28,-47,0, -47,-27,-26,-46,0,-46]
DRP=[0,-68, 9,-44,43,-20,43,10, 43,34,25,50,0,50, -25,50,-43,34,-43,10, -43,-20,-9,-44,0,-68]
def bpath(a): return f'M{a[0]} {a[1]}'+''.join('C'+' '.join(str(v) for v in a[2+6*i:8+6*i]) for i in range(4))+'Z'
FACE=('<g class="eyes awake"><ellipse cx="-20" cy="3" rx="4.6" ry="6.6"/><ellipse cx="9" cy="3" rx="4.6" ry="6.6"/></g>'
 '<g class="eyes sleep" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round"><path d="M-27 4q7 6 14 0M2 4q7 6 14 0"/></g>'
 '<g class="eyes sour" fill="none" stroke="currentColor" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"><path d="M-27-3l12 6-12 6M17-3L5 3l12 6"/></g>'
 '<path class="brow" d="M-28-9l14 .5M2-12q7-4.5 14-1" fill="none" stroke="currentColor" stroke-width="4.4" stroke-linecap="round"/>'
 '<path class="brow worry" d="M-28-7l12-6M4-13l12 6" fill="none" stroke="currentColor" stroke-width="4.4" stroke-linecap="round"/>'
 '<path class="mouth flat" d="M-12 19q6 4 13-1" fill="none" stroke="currentColor" stroke-width="3.8" stroke-linecap="round"/>'
 '<ellipse class="mouth oh" cx="-5" cy="20" rx="5" ry="6.5"/>'
 '<g class="cheek" fill="#ef7f86" stroke="none" opacity=".62"><ellipse cx="-32" cy="15" rx="7" ry="4.6"/><ellipse cx="21" cy="15" rx="7" ry="4.6"/></g>')
def petals():
    o='';
    for k in range(5):
        t=math.radians(-90+k*72+[3,-4,5,-3,2][k]);o+=sheet(blob(math.cos(t)*46,math.sin(t)*46,37,37,.06,8,81+k),['#fffaf6','#fbdbe1','#fffaf6','#fbdbe1','#fffaf6'][k],3,1,5,81+k,.12,edgec='#f4a0b0',pr=1)
    return o
def char(body='#8fc447',shade='#5f9331',face=INK,leaf='#3f8a45',petal=0,drop=0,mood='awake',cls=''):
    a=[r+(d-r)*drop for r,d in zip(RND,DRP)]
    return (f'<g class="ch {cls}" data-mood="{mood}" style="--b:{body};--s:{shade};--f:{face};--l:{leaf};--p:{petal};--d:{drop}">'
     f'<g class="petals">{petals()}</g>'
     '<g class="stem"><path d="M0-42C-2-52 2-58 5-64" fill="none" stroke="#7a5236" stroke-width="6" stroke-linecap="round"/><path d="M3-58C14-76 38-78 54-64C40-50 16-48 3-58Z" fill="var(--l)" stroke="#fffdf6" stroke-width="2.4" stroke-linejoin="round"/><path d="M8-59Q28-66 46-64" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".5"/></g>'
     f'<path class="bd" d="{bpath(a)}" fill="var(--b)" stroke="#fffdf6" stroke-width="3.4"/>'
     '<path class="shade" d="M-36 28C-18 42 22 42 38 22C34 38 18 45 1 45C-17 45-30 38-36 28Z" fill="var(--s)" opacity=".75"/>'
     '<path class="groove" d="M3-42C21-30 30-8 25 9" fill="none" stroke="var(--s)" stroke-width="4" stroke-linecap="round"/>'
     '<path class="shine" d="M-33-12C-31-23-24-31-15-34" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".6"/>'
     f'<g class="face" fill="currentColor">{FACE}</g></g>')
GREEN=dict(body='#8fc447',shade='#5f9331'); 
STATES=[ # size (radius in art units), mobile size
 dict(GREEN,r=92,rm=80,mood='awake'),
 dict(body='#ffe08a',shade='#e9b54a',leaf='#7fb35a',petal=1,r=50,rm=46,mood='awake'),
 dict(body='#a9d05a',shade='#76a53a',r=46,rm=44,mood='awake'),
 dict(GREEN,r=48,rm=46,mood='awake'),
 dict(GREEN,r=70,rm=52,mood='awake'),
 dict(GREEN,r=54,rm=52,mood='awake'),
 dict(body='#b3bb4a',shade='#838a2c',r=56,rm=56,mood='sleep'),
 dict(body='#ffc42e',shade='#dc9312',leaf='#5ba150',r=64,rm=58,mood='awake'),
 dict(body='#a8325c',shade='#761f42',leaf='#7a3566',face='#ffeede',r=84,rm=72,mood='sleep'),
 dict(body='#8c2a50',shade='#5e1a38',leaf='#5ba150',face='#ffeede',r=52,rm=50,mood='worry'),
 dict(body='#22121a',shade='#4a2735',leaf='#22121a',face='#ffeede',drop=1,r=62,rm=58,mood='sour'),
 dict(body='#22121a',shade='#4a2735',leaf='#22121a',face='#ffeede',drop=1,r=52,rm=48,mood='awake'),
 dict(body='#22121a',shade='#4a2735',leaf='#22121a',face='#ffeede',drop=1,r=64,rm=56,mood='awake')]
def K(i,x,y,cls=''):
    s=dict(STATES[i]); r=s.pop('r'); s.pop('rm')
    return f'<g class="still {cls}" transform="translate({x} {y})scale({f1(r/47,2)})">{char(**s)}</g><circle class="w k {cls}" cx="{x}" cy="{y}" r="1"/>'
def w(x,y,cls=''): return f'<circle class="w {cls}" cx="{x}" cy="{y}" r="1"/>'
def plums(l,c='#8fc447'): return f'<g style="--c:{c}">'+''.join(use('pl',x,y,s,rot) for x,y,s,rot in l)+'</g>'
def leaves(l): return ''.join(use('lf' if i%2 else 'lf2',x,y,s,rot,f'color:{c}') for i,(x,y,s,rot,c) in enumerate(l))
LG='#5ba150';DG='#2f7a43';YG='#8cc063';BARK='#5e4132'

# ---------- S0 cover ----------
def s0():
    back=sheet(blob(1430,480,96,96,.02,16,3),'#ffd25e',7,2,7,3,.08)+use('cl1',700,262,.9)
    back+=hill([(-40,560),(200,470),(420,520),(700,440),(980,540),(1250,480),(1640,590)],'#9ccbd8',7,3,9,4,.06)
    back+=hill([(-40,620),(300,560),(640,650),(1000,620),(1300,680),(1640,660)],'#79b89a',7,3,9,5,.08,lines=2)
    back+=''.join(use('tr1' if k%2 else 'tr2',x,y,s) for k,(x,y,s) in enumerate([(1180,665,.42),(1236,672,.5),(1300,680,.45),(1370,682,.52),(1560,672,.46)]))
    mid='<g class="slope">'+hill([(-40,600),(250,615),(600,668),(900,740),(1200,812),(1640,884)],'#5ba150',8,3,9,6,.12,lines=6,linec='#2f7a43',lineo=.28)+'</g>'
    mid+=''.join(use('tr1' if k%2 else 'tr2',x,y,s,cls) for k,(x,y,s,cls) in enumerate([(610,880,.9,0),(730,915,1,0),(330,905,1.05,0),(1010,965,1.0,0)])).replace('<use','<use class="d-only"')
    mid+='<g class="bough">'+limb([(-80,262,70),(110,214,46),(320,232,32),(520,196,20),(690,226,10)],BARK,5,2.4,7,7)+limb([(330,232,20),(420,268,13),(500,330,7)],BARK,3,1.6,6,8)+limb([(150,216,18),(200,150,11),(290,110,6)],BARK,3,1.6,6,9)+limb([(248,226,13),(276,262,9),(290,300,8)],BARK,3,1,6,10)
    mid+=leaves([(300,240,1.15,28,LG),(120,232,1.5,70,DG),(60,238,1.4,110,LG),(420,264,1.3,-24,LG),(500,328,1.2,40,DG),(470,300,1.05,100,YG),(560,200,1.3,30,LG),(690,226,1.3,14,DG),(640,214,1.1,-50,YG),(420,206,1.2,-62,DG),(200,150,1.2,-20,LG),(290,110,1.3,10,DG),(240,130,1.1,-70,YG),(30,220,1.4,-60,DG),(100,214,1.2,-40,LG),(560,205,1.1,100,DG)])
    mid+=plums([(120,372,1.05,8),(596,318,.8,6)])+'<path d="M112 230Q122 280 121 326M590 206L596 282" stroke="#7a5236" stroke-width="7" fill="none" stroke-linecap="round"/>'
    mid+=K(0,292,392)+'</g>'+w(420,600,'d-only')+w(800,672,'d-only')+w(1240,790,'d-only')+w(1500,850,'d-only')
    front=hill([(-40,955),(300,948),(700,975),(1100,1005),(1640,985)],'#2f7a43',7,3,9,12,.12)
    front+='<g class="d-only">'+leaves([(-30,1010,3.2,-62,'#1f5a34'),(40,1030,2.6,-30,'#3f8a45'),(1610,1020,3,-128,'#1f5a34')])+'</g>'
    return back,mid,front,''

# ---------- S1 winter ----------
def s1():
    r=rng(5)
    back=hill([(-40,640),(300,610),(620,600),(900,400),(1180,470),(1640,300)],'#9db6d6',7,3,9,14,.06)
    back+=hill([(-40,680),(340,640),(760,640),(1180,520),(1640,430)],'#f3c3cd',7,3,9,15,.06)
    pts=[]
    for row in range(5):
        for k in range(15):
            x=-20+k*118+r.uniform(-30,30)+row*37;y=690-(x+40)*.15+row*48+r.uniform(-16,16)
            pts.append((x,y,r.uniform(.8,1.45),row))
    cols=['#fffaf6','#fbdfe4','#f7c0cb','#f4a0b0']
    back+=''.join(use('pf1' if r.random()<.5 else 'pf2',x,y,s,r.uniform(-12,12),f'color:{r.choice(cols[:3] if row<3 else cols)}') for x,y,s,row in pts)
    mid=hill([(-40,890),(400,850),(900,820),(1640,730)],'#fbe7ea',8,3,9,16,.10,lines=4,linec='#f4a0b0',lineo=.4)
    mid+=limb([(1760,1060,190),(1560,860,130),(1385,700,86),(1180,640,54),(960,650,34),(800,598,20),(690,612,9)],'#4b3a41',6,3,8,17)
    mid+=limb([(1440,745,60),(1420,590,38),(1480,450,24),(1470,330,10)],'#4b3a41',5,2.4,7,18)+limb([(1180,640,30),(1130,540,19),(1170,450,8)],'#4b3a41',4,2,7,19)+limb([(960,650,20),(900,720,12),(820,745,6)],'#4b3a41',3,2,7,20)+limb([(1420,590,22),(1330,520,14),(1290,430,7)],'#4b3a41',3,2,7,22)
    B=[(1470,335,1.25,1),(1500,430,.95,2),(1424,470,.8,1),(1290,430,1.05,3),(1345,505,.75,1),(1170,452,1.15,2),(1112,528,.85,1),(1200,625,1.05,1),(1310,655,.9,2),(690,612,1.05,2),(790,590,.85,1),(818,750,1.0,1),(902,712,.75,3),(880,625,.7,2),(1420,640,1.2,1),(1560,560,1.3,3),(1080,662,.75,3),(1530,760,1.35,2)]
    mid+=''.join(use(f'bl{c}',x,y,s,(i*47)%72) for i,(x,y,s,c) in enumerate(B))
    mid+=w(1500,130,'d-only')+w(1330,330,'d-only')+K(1,1010,572)+w(760,800,'d-only')+w(420,905,'d-only')
    front='<g class="d-only">'+use('bl1',120,930,2.4,10)+use('bl3',300,1010,1.9,40)+use('bl2',-10,1010,2.2,60)+'</g>'
    return back,mid,front,''

# ---------- S2 father ----------
def sap(x,y,s,c1='#8cc063',c2='#5ba150'):
    return f'<g transform="translate({x} {y})scale({s})">'+limb([(0,4,8),(3,-60,6),(-2,-120,3)],'#7a5236',1.5,.8,6,x%97,0)+use('lf',0,-112,.62,-70,f'color:{c1}')+use('lf2',2,-86,.62,-24,f'color:{c2}')+use('lf',2,-78,.6,205,f'color:{c1}')+use('lf2',2,-54,.55,-36,f'color:{c1}')+use('lf',0,-50,.55,214,f'color:{c2}')+'</g>'
def s2():
    back='<g class="sun2">'+sheet(blob(430,455,262,258,.035,13,24),'#ffb547',9,3,8,24,.06)+'</g>'
    back+=hill([(-40,600),(280,640),(620,640),(1000,690),(1300,660),(1640,690)],'#d9a94e',7,3,9,25,.08)
    back+=hill([(-40,700),(300,690),(700,730),(1100,740),(1640,780)],'#a5ab4a',7,3,9,26,.08,lines=2)
    mid=hill([(-40,740),(300,752),(760,800),(1200,850),(1640,900)],'#6f9f48',8,3,9,27,.12,lines=5,linec='#3f7038',lineo=.35)
    mid+=''.join(sap(x,y,s) for x,y,s in [(760,812,.72),(905,836,.76),(1055,858,.8),(1210,880,.84),(1370,902,.9),(1540,928,.95),(80,770,.7),(180,775,.7)])
    # father from behind
    f=limb([(300,800,120),(232,905,96),(210,1090,90)],'#3f719c',5,2,7,30)+limb([(560,800,120),(622,905,96),(640,1090,90)],'#3f719c',5,2,7,31)
    f+=sheet([(430,690),(540,715),(608,790),(612,900),(600,1100),(262,1100),(250,900),(254,790),(322,715)],'#4e86b5',7,2.4,7,32)
    f+='<path d="M430 760C426 860 430 960 428 1000M330 780q-18 60-14 140M530 780q18 60 14 140" fill="none" stroke="#2f5d86" stroke-width="7" stroke-linecap="round" opacity=".5"/>'
    f+=sheet([(338,716),(430,742),(522,716),(530,752),(430,786),(330,752)],'#fffdf6',4,1.6,6,33,edgec='#dfe6ee')
    f+=sheet([(430,476),(470,520),(560,600),(660,668),(664,692),(560,722),(430,736),(300,722),(196,692),(200,668),(300,600),(390,520)],'#e8c069',7,2.4,7,34)
    f+='<path d="M430 492L250 690M430 492L330 716M430 492L430 726M430 492L530 716M430 492L610 690M372 556Q430 584 488 556M304 616Q430 666 556 616M238 672Q430 730 622 672" fill="none" stroke="#a9782f" stroke-width="4.5" stroke-linecap="round" opacity=".7"/>'
    mid+=f'<g class="dad">{f}</g>'
    mid+=w(270,120,'d-only')+w(110,330,'d-only')+w(150,560,'d-only')+w(560,470,'d-only')+K(2,748,768,'d-only')+K(2,632,926,'m-only')+w(1000,850,'d-only')+w(1360,900,'d-only')
    front='<g class="d-only">'+sap(-0,1040,1.8)+sap(1560,1090,2)+'</g>'
    return back,mid,front,''

# ---------- S3 1992 ----------
def s3():
    back=use('cl1',1270,300,1.5)+use('cl2',760,230,1.1)+use('cl2',1560,420,1.3)
    back+=hill([(-40,720),(260,700),(560,670),(840,500),(1080,300),(1230,360),(1420,250),(1640,390)],'#86b3d1',8,3.4,9,40,.08)
    back+=hill([(-40,750),(300,730),(640,710),(960,560),(1190,480),(1400,560),(1640,470)],'#5f9f9b',8,3,9,41,.1,lines=2)
    mid=hill([(-40,790),(360,740),(760,730),(1060,625),(1300,600),(1640,660)],'#5ba150',8,3,9,42,.12,lines=3,linec='#2f7a43',lineo=.3)
    road=[(1000,1130,560),(1010,940,360),(1180,800,190),(1290,735,110),(1200,688,66),(1090,660,42),(1130,628,24),(1200,608,12)]
    mid+=limb(road,'#5b6278',7,2,8,43)
    mid+='<path d="M985 1090C985 1000 1000 930 1060 872" fill="none" stroke="#ffd25e" stroke-width="13" stroke-dasharray="74 34" stroke-linecap="round"/><path d="M1106 838C1160 800 1220 780 1252 758" fill="none" stroke="#ffd25e" stroke-width="7" stroke-dasharray="36 22" stroke-linecap="round"/>'
    mid+=''.join(use(t,x,y,s) for t,x,y,s in [('tr1',1440,740,.95),('tr2',1530,770,1.1),('tr1',900,720,.6),('tr2',830,738,.66),('tr1',760,752,.72),('tr2',1390,680,.6)])
    # the hiker, seen from behind
    x0,y0=1000,0
    h=limb([(968,800,52),(958,872,44),(948,940,38)],'#33405f',4,1.4,6,44)+limb([(1030,800,52),(1052,866,44),(1040,930,38)],'#33405f',4,1.4,6,45)
    h+=sheet([(922,934),(964,928),(974,958),(966,972),(916,970)],'#7a4a30',3,1,5,46)+sheet([(1022,922),(1062,920),(1070,948),(1060,962),(1016,960)],'#7a4a30',3,1,5,47)
    h+=limb([(918,610,50),(886,690,40),(906,760,32)],'#f0eee2',4,1.4,6,48)+limb([(1082,610,50),(1116,690,40),(1096,760,32)],'#f0eee2',4,1.4,6,49)
    h+=sheet(blob(1000,500,50,54,.03,10,50),'#2b2630',4,1.6,6,50)+limb([(1000,540,42),(1000,574,44)],'#d79f78',0,1,6,51)
    h+=sheet([(950,508),(956,470),(1000,446),(1044,470),(1050,508),(1000,520)],'#ffd25e',3,1.2,6,52)
    h+=sheet([(926,574),(1000,560),(1074,574),(1094,640),(1090,770),(1064,812),(936,812),(910,770),(906,640)],'#e2574c',7,1.8,7,53)
    h+=sheet([(934,694),(1000,700),(1066,694),(1070,772),(1052,790),(948,790),(930,772)],'#c8433c',3,1.4,6,54)+limb([(918,566,50),(1000,556,54),(1082,566,50)],'#4fa6a0',5,1.6,6,55)
    h+='<path d="M960 532v62M1040 532v62M916 652Q1000 674 1086 652M1000 700v84" fill="none" stroke="#5e2320" stroke-width="7" stroke-linecap="round" opacity=".65"/>'
    mid+=f'<g class="son">{h}</g>'
    mid+=w(1490,130,'d-only')+w(1460,420,'d-only')+K(3,1190,872)+w(800,930,'d-only')+w(420,975,'d-only')
    front='<g class="d-only">'+hill([(-40,960),(240,985),(560,1040),(700,1090)],'#2f7a43',7,3,9,56,.12)+'</g>'
    return back,mid,front,''

# ---------- S4 harvest ----------
def s4():
    back=sheet(blob(1230,560,150,150,.04,12,60),'#fff1b0',8,2.6,8,60,.05)
    back+=hill([(-40,800),(300,770),(700,800),(1100,770),(1640,800)],'#f0a77f',7,3,9,61,.06)
    back+=hill([(-40,870),(360,840),(800,870),(1240,840),(1640,860)],'#d98a6e',7,3,9,62,.08)
    mid=hill([(-40,930),(400,900),(900,920),(1640,900)],'#7a9a4c',8,3,9,63,.1,lines=2,linec='#3f7038')
    b='<g class="d-only">'+limb([(-60,392,58),(220,430,42),(520,412,32),(860,440,25),(1180,410,17),(1420,436,9)],BARK,5,2.4,7,64)
    b+=limb([(300,428,14),(318,466,10),(322,506,8)],BARK,2,1,6,65)+limb([(790,436,13),(800,470,9),(800,500,7)],BARK,2,1,6,66)+limb([(1240,412,11),(1256,452,8),(1254,486,7)],BARK,2,1,6,67)
    b+=leaves([(120,412,1.4,-50,LG),(200,430,1.3,60,DG),(390,420,1.3,-40,YG),(470,412,1.4,40,LG),(620,420,1.3,-58,DG),(690,430,1.2,48,YG),(880,438,1.3,-34,LG),(960,432,1.2,50,DG),(1100,418,1.3,-52,LG),(1160,412,1.2,46,YG),(1330,424,1.2,-38,DG),(1420,436,1.4,12,LG)])
    b+=plums([(800,556,1.35,8)],'#b9cf57')+plums([(710,508,.8,-8)],'#b9cf57')+plums([(1254,546,1.45,4)],'#ffc42e')+plums([(1352,508,.95,-12)],'#ffc42e')+plums([(214,520,.85,8)])
    b+='</g>'
    m='<g class="m-only">'+limb([(1140,470,50),(1050,560,36),(1012,690,26),(1030,830,17),(1000,960,8)],BARK,5,2.4,7,68)
    m+=limb([(1040,560,11),(978,566,8)],BARK,2,1,6,69)+limb([(1012,700,10),(960,712,7)],BARK,2,1,6,70)+limb([(1028,840,9),(978,850,7)],BARK,2,1,6,71)
    m+=leaves([(1080,524,.95,30,LG),(1018,640,.9,10,DG),(1024,760,.9,-24,YG),(1012,900,.9,20,LG),(1090,515,.9,-80,DG)])
    m+=plums([(930,730,.98,6)],'#b9cf57')+plums([(950,868,1.02,4)],'#ffc42e')+'</g>'
    mid+=b+m
    # picker's arm (sleeve + hand) reaching for our plum
    arm=limb([(60,1060,150),(170,900,118),(262,765,92)],'#e2574c',6,2.2,7,72)+sheet([(226,706),(318,752),(300,790),(204,744)],'#fffdf6',3,1.4,6,73,edgec='#e4dccb')
    fing=sheet([(262,722),(262,664),(290,628),(330,624),(362,650),(366,700),(338,744),(296,756)],'#d79f78',4,1.4,6,74)+limb([(284,668,30),(268,610,27),(276,560,22)],'#d79f78',3,1,5,75)
    mid+=f'<g class="d-only arm">{arm}{fing}</g>'
    mid+=w(140,90,'d-only')+w(110,330,'d-only')+K(4,326,582,'d-only')+w(640,800,'d-only')+w(1150,880,'d-only')+w(1500,940,'d-only')+K(4,900,585,'m-only')
    over='<g class="d-only">'+limb([(352,690,34),(382,640,30),(376,594,24)],'#d79f78',3,1,5,76)+limb([(322,712,30),(346,664,27),(336,622,22)],'#cf9670',3,1,5,77)+'</g>'
    front='<g class="d-only">'+sheet([(210,870),(260,900),(400,985),(410,1010),(210,1050),(10,1010),(20,985),(160,900)],'#e8c069',7,2.4,7,78)+'<path d="M210 884L70 1002M210 884L140 1020M210 884L210 1030M210 884L290 1020M210 884L350 1002" fill="none" stroke="#a9782f" stroke-width="4.5" stroke-linecap="round" opacity=".7"/></g>'
    return back,mid,front,over

# ---------- S5 steelyard ----------
def s5():
    back=hill([(-40,690),(300,640),(620,650),(1000,450),(1300,520),(1640,410)],'#a9d3cb',7,3,9,80,.05)
    back+=hill([(-40,760),(340,720),(760,700),(1200,590),(1640,630)],'#7fbba6',7,3,9,81,.06)
    back+=sheet([(-60,730),(200,705),(560,720),(900,670),(1200,660),(1660,630),(1660,700),(1200,725),(800,740),(400,770),(-60,770)],'#eef8f3',0,3,9,82,0,extra=' opacity=".8"')
    mid=hill([(-40,880),(420,868),(900,850),(1640,800)],'#4f9455',8,3,9,83,.12,lines=3,linec='#1f5a34',lineo=.3)
    mid+=''.join(use(t,x,y,s) for t,x,y,s in [('tr1',1490,838,1.5),('tr2',240,884,.8),('tr1',130,890,.95)])
    mid+='<g class="yard">'+limb([(1700,150,120),(1420,215,80),(1160,240,52),(900,215,26),(760,232,10)],BARK,6,2.6,8,84)
    mid+=leaves([(900,220,1.6,150,DG),(800,226,1.5,20,LG),(780,232,1.4,170,YG),(960,222,1.3,70,LG),(1250,236,1.6,64,DG),(1330,232,1.5,118,LG),(1090,240,1.2,110,YG),(1480,226,1.6,80,LG)])
    mid+='<path d="M1062 238L1068 392" stroke="#c9a15a" stroke-width="11" fill="none"/><path d="M1062 238L1068 392" stroke="#fffdf6" stroke-width="3" stroke-dasharray="9 9" fill="none" opacity=".7"/>'
    rod=limb([(968,424,30),(1068,408,26),(1240,380,20),(1470,344,12)],'#8a5a36',4,1.2,7,85)+''.join(f'<circle cx="{x}" cy="{f1(408-(x-1068)*.161,0)}" r="4" fill="#ffd25e"/>' for x in range(1110,1450,28))
    rod+='<circle cx="1068" cy="404" r="13" fill="#fffdf6"/><circle cx="1068" cy="404" r="7" fill="#5e4132"/>'
    wt=f'<path d="M1212 372V470" stroke="#c9a15a" stroke-width="8"/>'+sheet([(1184,470),(1240,470),(1254,548),(1236,566),(1188,566),(1170,548)],'#4a4f66',5,1.4,6,86)
    mid+=f'<g class="rod">{rod}{wt}</g>'
    bk='<path d="M986 420L852 690M986 420L1124 690M986 420L988 660" stroke="#c9a15a" stroke-width="8" fill="none" stroke-linecap="round"/>'
    bk+=plums([(890,680,.98,10),(1086,682,.98,-14),(930,628,.94,30),(1046,630,.94,60),(940,702,1,0),(1036,706,1,24),(990,716,1,0)])
    mid+=f'<g class="bask">{bk}</g></g>'
    mid+=w(1480,110,'d-only')+w(1420,420,'d-only')+w(1180,560,'d-only')+K(5,988,626)+w(700,830,'d-only')+w(320,930,'d-only')
    bas=sheet([(830,690),(990,704),(1146,690),(1132,780),(1092,868),(990,882),(886,868),(846,780)],'#d9a554',6,2,7,87)
    st=''
    for k,y in enumerate((742,786,830)): st+=f'<path d="M{846+k*12} {y-8}Q990 {y+12} {1132-k*12} {y-8}" />'
    for x in range(870,1120,30): st+=f'<path d="M{x} 706L{f1(990+(x-990)*.78,0)} 870"/>'
    bas+=f'<g fill="none" stroke="#9a6a2c" stroke-width="7" stroke-linecap="round" opacity=".6">{st}</g>'+limb([(822,694,30),(990,708,32),(1154,694,30)],'#b67f38',4,1.6,7,88)
    over=f'<g class="yard"><g class="bask">{bas}</g></g>'
    front='<g class="d-only">'+hill([(-40,965),(500,985),(1000,1010),(1640,960)],'#1f5a34',7,3,9,89,.1)+'</g>'
    return back,mid,front,over

# ---------- S6 jar ----------
def moon(x,y,r,ph,s): # ph -1..1 phase; full =1
    o=sheet(blob(x,y,r,r,.03,12,s),'#fff3c4',4,1.4,6,s,0)
    return o
def s6():
    back=''.join(moon(x,y,r,1,90+i) for i,(x,y,r) in enumerate([(130,330,44),(330,240,48),(560,232,52),(770,318,58)]))
    back=f'<g class="moons">{back}</g>'
    back+=hill([(-40,690),(300,640),(700,770),(1100,815),(1400,800),(1640,810)],'#8791c9',7,3,9,95,.06)+hill([(-40,770),(400,770),(900,865),(1300,865),(1640,875)],'#6c74b3',7,3,9,96,.08)
    mid=hill([(-40,880),(400,884),(900,900),(1640,930)],'#4a4f8c',8,3,9,97,.12,lines=2,linec='#2a2e5e',lineo=.4)
    j=sheet([(300,470),(620,470),(664,520),(672,600),(668,860),(640,914),(560,930),(360,930),(280,914),(252,860),(248,600),(256,520)],'#dff0ea',7,1.6,7,98,.16)
    j+=sheet([(262,590),(460,600),(658,588),(656,856),(630,902),(556,916),(364,916),(290,902),(264,856)],'#d6e08c',0,1.6,7,99,0)
    P=[(312,862,1,10),(404,872,1,-20),(500,874,1.02,30),(596,866,1,0),(344,780,1.02,40),(588,776,1,-12),(300,690,.98,0),(382,690,.95,20),(620,690,.96,30),(548,680,1,-30),(470,652,.9,10)]
    j+=plums(P,'#a9b542')
    mid+=f'<g class="jar">{j}'+K(6,466,772)+'</g>'
    lid=sheet([(290,408),(630,408),(642,430),(640,470),(626,486),(294,486),(280,470),(278,430)],'#e2574c',5,1.4,6,100)+'<path d="M300 446H620" stroke="#a83a33" stroke-width="7" stroke-linecap="round" stroke-dasharray="3 17"/>'
    gl='<path d="M284 540C276 640 278 760 286 850" fill="none" stroke="#fff" stroke-width="17" stroke-linecap="round" opacity=".6"/><path d="M640 560C644 620 644 680 642 730" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" opacity=".5"/>'
    tag=sheet([(560,820),(720,806),(730,906),(570,922)],'#fffdf6',4,1.6,6,101,.16,edgec='#ece6d3',smooth=False)+'<g transform="rotate(-5 645 864)" fill="#23263d" text-anchor="middle"><text x="645" y="864" font-size="50">脆梅</text><text x="645" y="896" font-size="23">650 公克</text></g>'
    over=f'<g class="jar">{lid}{gl}{tag}</g>'
    mid+=w(80,120,'d-only')+w(150,300,'d-only')+w(320,400,'d-only').replace('class="w','class="w')  # in
    # order matters: put K after 'in' points
    a,b=mid.split('<g class="jar">',1); ins=''.join(w(x,y,'d-only') for x,y in [(90,110),(120,380),(300,560)])
    mid=a+ins+'<g class="jar">'+b.replace(w(80,120,'d-only')+w(150,300,'d-only')+w(320,400,'d-only'),'')+w(800,900,'d-only')+w(1240,950,'d-only')+w(1490,985,'d-only')
    return back,mid,'',over

# ---------- S7 yellow ----------
def s7():
    back=use('cl2',900,240,1.2)+hill([(-40,700),(300,675),(700,690),(1100,580),(1640,610)],'#8fd0b4',7,3,9,110,.06)+hill([(-40,790),(400,770),(820,780),(1250,690),(1640,730)],'#74b56a',7,3,9,111,.08,lines=2)
    mid=hill([(-40,900),(420,880),(900,860),(1640,820)],'#f2b83c',8,3,9,112,.12,lines=3,linec='#c98512',lineo=.4)
    t=limb([(1640,1000,150),(1560,760,100),(1500,560,80),(1430,380,50)],BARK,6,2.6,8,113)+limb([(1500,540,46),(1330,430,30),(1180,400,12)],BARK,5,2.2,7,114)
    t+=sheet([(960,250),(1040,150),(1200,120),(1300,30),(1480,20),(1660,40),(1690,460),(1560,520),(1440,440),(1330,470),(1220,410),(1080,430),(980,370)],'#4f9a4b',8,3.4,9,115)+sheet([(1100,250),(1200,180),(1340,200),(1420,130),(1560,140),(1640,260),(1520,360),(1360,330),(1230,350),(1120,330)],'#7dba58',5,3,9,116,.08)
    t+=leaves([(1060,410,1.5,90,DG),(1180,400,1.4,120,LG),(990,360,1.4,140,DG),(1320,450,1.4,70,LG)])
    t+=plums([(1060,330,1.05,8),(1186,262,1.15,-14),(1290,390,1.1,20),(1400,240,1.2,0),(1540,390,1.15,-20),(1520,220,1,10),(1130,440,.95,30),(1300,150,.95,0)],'#ffc42e')
    mid+=f'<g class="ytree">{t}</g>'
    g=sheet([(1150,560),(1360,560),(1346,740),(1330,900),(1300,920),(1210,920),(1180,900),(1164,740)],'#e6f6fa',6,1.4,6,117,.16)
    g+=sheet([(1164,640),(1255,650),(1348,638),(1338,740),(1322,890),(1296,906),(1214,906),(1188,890),(1172,740)],'#f6a92c',0,1.4,6,118,0)
    for k,(x,y,ro) in enumerate([(1206,680,12),(1290,690,-16),(1246,752,28)]): g+=f'<g transform="translate({x} {y})rotate({ro})">'+sheet([(-32,-32),(32,-32),(32,32),(-32,32)],'#fff6d8',3,1,5,120+k,0,smooth=False,edgec='#fff')+'</g>'
    g+=limb([(1290,700,15),(1322,560,15),(1362,430,14)],'#e2574c',3,1,6,124)+'<path d="M1176 590C1178 690 1188 800 1200 880" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round" opacity=".7"/>'
    mid+=w(1490,560,'d-only')+w(1420,700,'d-only')+f'<g class="glass">{g}</g>'+K(7,1040,820)+w(760,880,'d-only')+w(380,930,'d-only')
    return back,mid,'',''

# ---------- S8 four years ----------
def perilla(L,W,fill,seed,vein='#c77fae'):
    r=rng(seed);side=[]
    prof=[(0,.10),(.06,.55),(.18,.88),(.34,1),(.5,.93),(.66,.72),(.82,.42),(.93,.16),(1,0)]
    def wd(t):
        for (a,b),(c,d) in zip(prof,prof[1:]):
            if a<=t<=c: return b+(d-b)*(t-a)/(c-a)
        return 0
    n=17;top=[];bot=[]
    for i in range(n+1):
        t=i/n; top+= [(L*t,-W/2*wd(t))]
        if i<n: u=(i+.62)/n; top+=[(L*(u+.02),-W/2*(wd(u)*1.0+.09))]
    for i in range(n,-1,-1):
        t=i/n; bot+= [(L*t,W/2*wd(t))]
        if i>0: u=(i-.38)/n; bot+=[(L*(u+.02),W/2*(wd(u)*1.0+.09))]
    o=sheet(top+bot[1:-1],fill,6,1.4,6,seed,.18,smooth=False,edgec='#f3dbe9')
    d=f'M{int(L*.02)} 0Q{int(L*.5)} {int(-W*.05)} {int(L*.95)} 0'
    for t in(.14,.3,.46,.62,.76):
        h=W/2*wd(t+.1)*.82; d+=f'M{int(L*t)} {int(-W*.03)}Q{int(L*(t+.07))} {int(-h*.6)} {int(L*(t+.15))} {int(-h)}M{int(L*t)} {int(-W*.01)}Q{int(L*(t+.07))} {int(h*.6)} {int(L*(t+.15))} {int(h)}'
    return o+f'<path d="{d}" fill="none" stroke="{vein}" stroke-width="6" stroke-linecap="round" opacity=".6"/>'
def place(g,x,y,rot,s=1): return f'<g transform="translate({x} {y})rotate({rot})scale({s})">{g}</g>'
def s8():
    r=rng(9);back=''
    back='<g class="stars">'
    for k in range(34):
        x,y=r.choice([r.uniform(0,790),r.uniform(0,790),r.uniform(1440,1600)]),r.uniform(60,560);s=r.choice([3,4,5,7]);back+=f'<circle cx="{int(x)}" cy="{int(y)}" r="{s}" fill="#fff3c4" opacity="{r.choice([.5,.75,1])}"/>'
    back+='</g><g class="moon8">'+sheet(blob(250,270,86,86,.03,12,130),'#fff3c4',6,1.8,7,130,0)+'</g>'
    back+=hill([(-40,560),(300,500),(620,600),(980,720),(1300,740),(1640,700)],'#2c3f74',6,3,9,131,0,edgec='#5a6ea6')+hill([(-40,740),(400,690),(860,770),(1300,810),(1640,790)],'#24346a',6,3,9,132,0,edgec='#5a6ea6')
    mid='<g class="bed">'+place(perilla(760,560,'#5a2350',133,'#a4628f'),30,870,-16)+place(perilla(700,520,'#7a3566',134),880,1010,-152)+w(90,110,'d-only')+w(70,400,'d-only')+w(230,600,'d-only')+K(8,500,566)+'</g>'+w(900,820,'d-only')+w(1300,900,'d-only')+w(1500,960,'d-only')
    over='<g class="bed">'+place(perilla(820,520,'#8f4279',135,'#e0a2c8'),110,940,-8)+'</g>'
    front='<g class="d-only">'+place(perilla(760,560,'#6a2c5b',136,'#b0709c'),1700,1120,-164)+place(perilla(560,420,'#8f4279',137,'#e0a2c8'),800,1150,-28)+'</g>'
    return back,mid,front,over

# ---------- S9 storm ----------
def rain(n,seed,c,o,l=(50,130),x=(0,1700),y=(-60,960)):
    r=rng(seed);d=''
    for _ in range(n):
        a,b,L,t=r.uniform(*x),r.uniform(*y),r.uniform(*l),r.uniform(3,7)
        d+=f'M{int(a)} {int(b)}l{f1(-L*.26,0)} {int(L)} {f1(t,0)} 3 {f1(L*.26,0)} {int(-L)}z'
    return f'<path d="{d}" fill="{c}" opacity="{o}"/>'
def s9():
    back=rain(52,140,'#8fa5ba',.55,x=(620,1700))+rain(16,149,'#8fa5ba',.28,x=(0,620))
    back+=hill([(-40,600),(280,560),(640,560),(1000,400),(1340,480),(1640,380)],'#3a4c62',6,3,9,141,.1,edgec='#66798e')
    back+=hill([(-40,720),(360,690),(760,680),(1160,560),(1640,600)],'#32445a',6,3,9,142,.1,edgec='#5c6f85')
    mid=hill([(-40,850),(380,830),(860,790),(1240,690),(1640,680)],'#3f5a50',8,3,9,143,.12,edgec='#93a7a0')
    mid+=sheet([(1010,560),(1060,556),(1090,640),(1040,700),(930,740),(760,790),(560,840),(300,880),(-60,900),(-60,1100),(1000,1100),(900,1000),(820,960),(900,880),(1060,800),(1180,720),(1200,640),(1140,560)],'#9b8468',8,3.4,9,144,.14,edgec='#e4d9c6')
    mid+='<g fill="none" stroke="#c9b699" stroke-width="9" stroke-linecap="round" opacity=".7"><path d="M1060 640Q1070 700 960 760T640 870"/><path d="M1120 660Q1120 740 980 820T760 920"/><path d="M560 890Q300 940 40 950"/><path d="M700 960Q420 1010 200 1000"/></g>'
    # trees left standing + uprooted one carried by the river
    mid+=''.join(use(t,x,y,s,ro) for t,x,y,s,ro in [('tr1',1400,740,1.0,-9),('tr2',1520,752,1.2,-7),('tr2',860,800,.7,-10),('tr1',770,812,.75,-12)])+use('tr1',430,960,1.0,98)+use('tr2',830,860,.6,84)
    um='<path d="M1250 906C1262 830 1262 760 1246 700" fill="none" stroke="#3f7038" stroke-width="13" stroke-linecap="round"/>'
    um2=place(sheet([(-190,40),(-150,-40),(-60,-92),(40,-94),(140,-50),(196,30),(120,16),(60,40),(0,20),(-60,44),(-120,20)],'#6fae57',7,2,7,145)+'<path d="M0-86C-4-40-2-10 0 16M-4-60C-60-50-110-20-140 10M4-60C60-54 110-24 144 6" fill="none" stroke="#dff0c8" stroke-width="6" stroke-linecap="round" opacity=".55"/>',1240,716,7)
    g=hill([(860,1010),(1000,930),(1200,900),(1640,880)],'#56774f',8,3,9,146,.12,edgec='#c9d6c0')
    mid+=g+f'<g class="umb">{um}</g>'+w(1500,120,'d-only')+w(1480,460,'d-only')+w(1420,760,'d-only')+f'<g class="umb">'+K(9,1180,858)+'</g>'+w(940,960,'d-only')+w(420,1000,'d-only')
    over=f'<g class="umb">{um2}</g>'
    front=rain(18,147,'#dbe6ef',.5,(110,230),x=(700,1700))
    return back,mid,front,over

# ---------- S10 pot ----------
def s10():
    back='<g class="sky48">'
    for i,(x,y) in enumerate([(100,380),(290,262),(520,262),(712,380)]):
        if i%2==0: back+=sheet(blob(x,y,62,62,.05,11,150+i),'#ffb547',6,1.8,7,150+i,0)
        else: back+=sheet([(x+22,y-60),(x-24,y-48),(x-56,y-4),(x-40,y+42),(x+8,y+60),(x+44,y+38),(x+4,y+24),(x-14,y-8),(x-4,y-38)],'#fff3c4',5,1.4,6,150+i,0)
    back+='</g>'+hill([(-40,640),(400,640),(900,760),(1300,800),(1640,780)],'#3b2f63',6,3,9,155,0,edgec='#6f61a0')
    mid=hill([(-40,900),(500,890),(1100,910),(1640,890)],'#2a2148',7,3,9,156,.1,edgec='#6f61a0')
    st='<g class="stm" opacity=".9">'+sheet([(360,600),(330,540),(372,480),(340,420),(392,360),(402,420),(382,470),(420,530),(410,600)],'#8d7fb8',4,2.4,7,157,0,edgec='#b9aedb')+sheet([(590,600),(570,550),(610,500),(580,440),(626,390),(640,440),(620,490),(654,550),(640,600)],'#7c6eaa',4,2.4,7,158,0,edgec='#b9aedb')+'</g>'
    br=sheet([(150,800),(820,800),(850,1100),(120,1100)],'#b5533c',8,2.6,8,159,.2,smooth=False)
    ln=''.join(f'M{150-i*4} {846+i*46}H{824+i*4}' for i in range(5))+''.join(f'M{x+(i%2)*46} {800+i*46}v46' for i in range(5) for x in range(190,800,92))
    br+=f'<path d="{ln}" stroke="#7d3526" stroke-width="6" stroke-linecap="round" opacity=".5"/>'
    br+=sheet([(330,1090),(334,960),(390,900),(486,884),(580,900),(636,960),(640,1090)],'#1a1020',6,2,7,160,0)
    fl=sheet([(360,1090),(350,1010),(392,1040),(400,950),(450,1000),(486,910),(520,1000),(566,944),(576,1036),(616,1006),(610,1090)],'#ff8a3d',4,2,6,161,0)+sheet([(410,1090),(406,1040),(440,1050),(484,970),(524,1050),(562,1036),(560,1090)],'#ffd25e',0,2,6,162,0)
    pot=sheet([(150,640),(486,690),(822,640),(800,730),(720,812),(600,852),(486,860),(372,852),(252,812),(172,730)],'#2f2a3c',7,2,8,163,.2,edgec='#8f86ad')
    pot+=sheet(blob(486,640,346,66,.015,16,164),'#4a4460',7,1.8,8,164,0,edgec='#a79fc4')+sheet(blob(486,646,306,48,.02,16,165),'#1d0f18',0,1.6,8,165,0)
    pot+='<path d="M250 640Q330 616 440 616M560 668Q640 664 700 648" fill="none" stroke="#7a4a62" stroke-width="9" stroke-linecap="round" opacity=".9"/>'+sheet(blob(130,650,40,26,.05,9,166),'#2f2a3c',4,1.4,6,166,0,edgec='#8f86ad')+sheet(blob(842,650,40,26,.05,9,167),'#2f2a3c',4,1.4,6,167,0,edgec='#8f86ad')
    mid+=''.join(w(x,y,'d-only') for x,y in[(110,100),(210,240),(480,360)])+f'<g class="pot">{st}{br}{fl}{pot}{K(10,486,560)}</g>'+w(900,760,'d-only')+w(1240,890,'d-only')+w(1490,960,'d-only')
    return back,mid,'',''

# ---------- S11 factory ----------
def s11():
    back=use('cl1',780,240,1.1)+use('cl2',1480,250,1.25)+hill([(-40,720),(260,710),(560,690),(800,500),(1200,410),(1640,470)],'#8fc3c9',7,3,9,170,.06)+hill([(-40,735),(360,718),(800,670),(1240,590),(1640,640)],'#6fb08a',7,3,9,171,.08,lines=1)
    mid=hill([(-40,740),(500,716),(1000,730),(1640,716)],'#8cc063',7,3,9,172,.1)
    f=sheet([(840,470),(1480,470),(1484,770),(836,770)],'#fffdf6',6,1.6,7,173,.16,smooth=False,edgec='#dfe5ea')
    for i in range(4):
        x=828+i*164; f+=sheet([(x,478),(x+4,380),(x+172,470),(x+172,482)],['#e2574c','#f2994a','#e2574c','#f2994a'][i],5,1.6,7,174+i,.1,smooth=False)
    f+=sheet([(900,610),(1080,610),(1080,772),(900,772)],'#4f8fb0',4,1.2,6,180,0,smooth=False,edgec='#cddbe4')+'<path d="M912 646H1070M912 682H1070M912 718H1070" stroke="#2f6684" stroke-width="6" stroke-linecap="round" opacity=".6"/>'
    for i in range(3): f+=sheet([(1150+i*108,620),(1222+i*108,620),(1222+i*108,700),(1150+i*108,700)],'#ffd25e',4,1.2,6,181+i,0,smooth=False,edgec='#cddbe4')+f'<path d="M{1186+i*108} 624V696M{1154+i*108} 660H{1218+i*108}" stroke="#fffdf6" stroke-width="7"/>'
    f+='<text x="1160" y="572" text-anchor="middle" font-size="62" fill="#23263d" letter-spacing="8">七彩湖生技</text>'
    mid+=''.join(use(t,x,y,s) for t,x,y,s in [('tr2',760,748,.8),('tr1',1560,750,1.05)])+f'<g class="fac">{f}</g>'
    cs=['#e8695c','#f5a04a','#ffd25e','#7dbb5e','#4fa6a0','#4b86c2','#8a5ba0']
    for i,c in enumerate(cs):
        y=770+i*38; mid+=hill([(-40,y+34+i*3),(400,y+10+i*2),(900,y+12),(1300,y-6-i*0),(1640,y-16+i*2)],c,6,2.6,9,190+i,.08)
        if i==2: ins=w(1490,110,'d-only')+w(1530,420,'d-only')+w(1420,740,'d-only')+w(1384,640,'m-only')+w(1330,790,'m-only')+K(11,1150,804)+w(760,860,'d-only')+w(460,950,'d-only'); 
    mid+=ins
    return back,mid,'',''

# ---------- S12 phone ----------
def s12():
    back=use('cl1',250,300,1.1)+hill([(-40,640),(300,560),(700,620),(1100,540),(1640,620)],'#e77f93',7,3,9,200,.05)+hill([(-40,730),(420,680),(900,720),(1300,670),(1640,720)],'#d8758d',7,3,9,201,.07)
    mid=hill([(-40,830),(500,812),(1100,820),(1640,806)],'#ffd25e',8,2.6,9,202,.12)
    p='<path d="M1030 850C1130 900 1090 960 1180 950S1240 880 1330 930S1420 1000 1530 960S1640 900 1700 930S1840 1010 2080 940" fill="none" stroke="#fffdf6" stroke-width="22" stroke-linecap="round"/><path d="M1030 850C1130 900 1090 960 1180 950S1240 880 1330 930S1420 1000 1530 960S1640 900 1700 930S1840 1010 2080 940" fill="none" stroke="#a83a33" stroke-width="13" stroke-linecap="round"/>'
    p+=sheet([(660,650),(940,650),(990,720),(1050,850),(1062,900),(1040,926),(560,926),(538,900),(550,850),(610,720)],'#e2574c',8,2,7,203,.2)
    p+=sheet([(700,628),(724,628),(730,690),(694,690)],'#a83a33',3,1,5,204,0)+sheet([(876,628),(900,628),(906,690),(870,690)],'#a83a33',3,1,5,205,0)
    p+=sheet(blob(800,796,104,98,.02,14,206),'#fffdf6',6,1.4,6,206,.14,edgec='#f0d9cf')
    import math as m
    for k in range(10):
        a=m.radians(-60+k*30); p+=f'<circle cx="{f1(800+m.cos(a)*74,0)}" cy="{f1(796+m.sin(a)*70,0)}" r="13.5" fill="#23263d"/>'
    p+=sheet(blob(800,796,37,35,.04,9,207),'#ffd25e',3,1,5,207,0)
    p+=sheet([(520,640),(526,580),(580,552),(690,556),(800,546),(910,556),(1020,552),(1074,580),(1080,640),(1040,668),(968,662),(944,622),(800,612),(656,622),(632,662),(560,668)],'#c8433c',8,2,7,208,.18)
    p+='<path d="M590 580Q700 574 800 572" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" opacity=".45"/>'
    mid+=w(110,120,'d-only')+w(150,420,'d-only')+w(360,560,'d-only')+f'<g class="phone">{p}{K(12,800,494)}</g>'
    return back,mid,'',''
ALL=[s0,s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12]
