import math
from lib import *
Y,R,T,N='#FFC62B','#DB3323','#007F76','#15245E'
MUL='style="mix-blend-mode:multiply"'
_k=0
def letters(d,fill='#fff',out=N,sw=9,dx=4,dy=5,off=(-1.5,-1.5),thin=0):
    """white/coloured letters with a thick key-plate outline+drop, fill plate slightly off register"""
    global _k; _k+=1; i=f'w{_k}'
    s=f'<defs><path id="{i}" d="{d}"/></defs><g fill="{out}" stroke="{out}" stroke-width="{sw}" stroke-linejoin="round"><use href="#{i}" transform="translate({dx},{dy})"/><use href="#{i}"/></g>'
    s+=f'<use href="#{i}" fill="{fill}"'+(f' stroke="{fill}" stroke-width="{thin}"' if thin else '')+f' transform="translate({off[0]},{off[1]})"/>'
    return s
# ---------- symbols ----------
PL='M4,-86C34,-112 100,-88 100,2C100,62 56,102 2,102C-56,102 -100,60 -100,0C-100,-86 -36,-112 4,-86Z'
inpl=lambda x,y:math.hypot(x,(y-3)*1.0)<99
def shade(x,y): return ((x*.72+y*.70)/100+1)/2      # 0 light (upper-left) .. 1 dark (lower-right)
def rim(x,y): return max(0,math.hypot(x+18,y+20)/118)
S=6.6
G=dots(inpl,lambda x,y:.16+1.0*rim(x,y)**3.2,S,S*.72,9)
M8=dots(inpl,lambda x,y:.05+.80*rim(x,y)**2.6,S,S*.72,9)
RB=dots(inpl,lambda x,y:-.14+.62*max(0,shade(-x*.9,y*.5+20))**1.8,S,S*.70,9,ang=15)
RY=dots(inpl,lambda x,y:-.05+1.05*shade(x,y)**1.9,S,S*.72,9,ang=15)
def plum(i,body):
    return f'''<g id="{i}"><path d="{PL}" fill="#fff"/><path d="{PL}" fill="{Y}" transform="translate(-3,2.5)"/>{body}<path d="M-62,-34C-54,-62 -34,-76 -14,-78C-34,-64 -46,-50 -50,-30C-52,-22 -64,-24 -62,-34Z" fill="#fff"/><path d="M3,-86C50,-44 56,34 22,99C40,32 34,-40 3,-86Z" fill="{N}"/><path d="{PL}" fill="none" stroke="{N}" stroke-width="7"/><path d="M-12,-84Q4,-70 24,-88" fill="none" stroke="{N}" stroke-width="7" stroke-linecap="round"/></g>'''
def defs():
    s=plum('p-green',f'<path d="{PL}" fill="#A8BC2E" transform="translate(1,-1)"/><g {MUL}>{dotsvg(G,T)}</g>')
    s+=plum('p-mid',f'<g {MUL}>{dotsvg(M8,T)}{dotsvg(RB,R)}</g>')
    s+=plum('p-ripe',f'<g {MUL}>{dotsvg(RY,R)}</g>')
    o,h,v=leaf(100,27,9,.10,.46)
    s+=f'<g id="lf"><path d="{o}" fill="{T}"/><path d="{h}" fill="{Y}" {MUL} transform="translate(1,-1.5)"/><path d="{v}" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/><path d="{o}" fill="none" stroke="{N}" stroke-width="4" stroke-linejoin="round"/></g>'
    o,h,v=leaf(100,43,8,.15,.36)
    s+=f'<g id="shiso"><path d="{o}" fill="#93306B"/><path d="{o}" fill="url(#ht-n)"/><path d="{h}" fill="{N}" {MUL} opacity=".35"/><path d="{v}" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/><path d="{o}" fill="none" stroke="{N}" stroke-width="3.6" stroke-linejoin="round"/></g>'
    # blossom
    b=''
    P=[(27*math.sin(2*math.pi*i/5),-27*math.cos(2*math.pi*i/5)) for i in range(5)]
    c=''.join(f'<circle cx="{n(x)}" cy="{n(y)}" r="20.5"/>' for x,y in P)
    b+=f'<g fill="{N}" stroke="{N}" stroke-width="8">{c}</g><g fill="#fff">{c}</g><circle r="17" fill="#fff"/>'
    b+=f'<g fill="{R}" transform="translate(1.5,1)"><circle r="7"/>'+''.join(f'<circle cx="{n(20*math.sin(2*math.pi*(i+.5)/10))}" cy="{n(-20*math.cos(2*math.pi*(i+.5)/10))}" r="2.6"/>' for i in range(10))+'</g>'
    b+=f'<path d="'+''.join(f'M0,0L{n(17*math.sin(2*math.pi*(i+.5)/10))},{n(-17*math.cos(2*math.pi*(i+.5)/10))}' for i in range(10))+f'" stroke="{R}" stroke-width="1.8"/>'
    s+=f'<g id="blos">{b}</g>'
    s+=f'<g id="bud"><circle r="13" fill="{R}" stroke="{N}" stroke-width="4.5"/><path d="M-6,-5A8,8 0 0 1 2,-8" stroke="#fff" stroke-width="3.4" fill="none" stroke-linecap="round"/></g>'
    s+=f'<pattern id="ht-n" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="3.5" cy="3.5" r="2.35" fill="{N}"/></pattern>'
    s+=f'<pattern id="ht-t" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="4" cy="4" r="2" fill="{T}"/></pattern>'
    s+=f'<pattern id="ht-w" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="3" cy="3" r="1.25" fill="{T}"/></pattern>'
    s+=f'<pattern id="ht-r" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(15)"><circle cx="3.5" cy="3.5" r="2" fill="{R}"/></pattern>'
    return s
def use(i,x,y,s=1,r=0,fx=1): return f'<use href="#{i}" transform="translate({n(x)},{n(y)})'+(f' rotate({n(r)})' if r else '')+f' scale({n(s*fx,3)},{n(s,3)})"/>'
def smile(cx,cy,r_in,r_out,a):
    def f(u,v):
        t=math.radians(-a+2*a*u); r=r_in+(r_out-r_in)*v; return cx+r*math.sin(t),cy+r*math.cos(t)
    return f
def poly(fn,k=24):
    q=[fn(i/k,0) for i in range(k+1)]+[fn(1-i/k,1) for i in range(k+1)]; return 'M'+'L'.join(pt(p) for p in q)+'Z'
def ribbon_smile(cx,cy,r0,r1,a,fill,back,sw=6,tail=15,drop=18):
    A=math.radians; s=''
    for sg in(-1,1):
        P=lambda r,t:(cx+r*math.sin(A(sg*t)),cy+r*math.cos(A(sg*t)))
        q=[P(r0+drop,a-7),P(r0+drop,a+tail),P((r0+r1)/2+drop,a+tail-6),P(r1+drop,a+tail),P(r1+drop,a-7)]
        s+=f'<path d="M{"L".join(pt(p) for p in q)}Z" fill="{back}" stroke="{N}" stroke-width="{sw}" stroke-linejoin="round"/>'
        q=[P(r1,a),P(r1+drop,a-7),P(r1,a-7)]
        s+=f'<path d="M{"L".join(pt(p) for p in q)}Z" fill="{N}" stroke="{N}" stroke-width="{sw}" stroke-linejoin="round"/>'
    d=poly(smile(cx,cy,r0,r1,a))
    return s+f'<path d="{d}" fill="{fill}" stroke="{N}" stroke-width="{sw}" stroke-linejoin="round"/>'
def branch(pts,w0,w1):
    """tapered angular branch polygon"""
    L=[];Rr=[];k=len(pts)-1
    for i,(x,y) in enumerate(pts):
        a=pts[max(0,i-1)];b=pts[min(k,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dy); w=(w0+(w1-w0)*i/k)/2
        L.append((x-dy/l*w,y+dx/l*w)); Rr.append((x+dy/l*w,y-dx/l*w))
    return 'M'+'L'.join(pt(p) for p in L+Rr[::-1])+'Z'
# ---------- hero ----------
def hero_art():
    cx,cy=400,346
    s=f'<svg class="hero-art" viewBox="46 -8 708 640" aria-hidden="true">'
    s+=f'<path d="{scallop(cx,cy,212,40)}" fill="{N}"/><circle cx="{cx}" cy="{cy}" r="207" fill="#fff"/><circle cx="{cx+1.5}" cy="{cy+1.5}" r="196" fill="{T}"/>'
    s+=f'<path d="{rays(cx,cy,196,30,60,.5)}" fill="#fff" opacity=".16"/>'
    # leaves behind
    for x,y,r,sc,f in[(300,300,200,1.5,1),(270,400,170,1.45,1),(505,300,-28,1.55,1),(530,405,14,1.4,1),(420,250,-72,1.25,1),(340,255,-118,1.3,1)]:
        s+=use('lf',x,y,sc,r)
    br=branch([(196,238),(262,262),(318,232),(392,262),(450,238),(520,262),(588,214)],20,9)
    s+=f'<path d="{br}" fill="{N}"/><path d="{branch([(318,238),(300,196),(322,160)],12,5)}{branch([(452,240),(470,196),(452,168)],12,5)}" fill="{N}"/>'
    s+=f'<path d="M336,262Q334,280 330,300M398,258Q404,300 408,330M478,250Q486,280 484,300" stroke="{N}" stroke-width="8" fill="none"/>'
    s+=use('p-green',312,372,.88,-8)+use('p-mid',498,366,.90,10)+use('p-ripe',404,408,1.02,0)
    s+=use('blos',240,250,.86,10)+use('blos',326,166,.74,-14)+use('blos',560,232,.82,20)+use('blos',448,176,.62,5)+use('bud',392,236,.8)+use('bud',286,206,.6)+use('bud',512,196,.66)
    s+=ribbon_smile(cx,cy,196,262,56,'#fff',Y,7)
    s+=f'<path d="{warp("種梅收梅做梅子",smile(cx,cy,205,254,51),cells=[(0,.13),(.13,.26),(.31,.44),(.44,.57),(.62,.7467),(.7467,.8733),(.8733,1)],gap=.12)}" fill="{N}"/>'
    s+=letters(warp('高雄寶來的梅子',fan(cx,cy,240,346,-77,77),gap=.10),R,N,8,4,5)
    return s+'</svg>'
def rays_bg(cls,cx,cy,w,h,N_,col1): return f'<svg class="{cls}" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><path d="{rays(cx,cy,1400,N_)}" fill="{col1}"/></svg>'
def name_v(t,fill,cls):
    h=len(t)*200
    return f'<svg class="{cls}" viewBox="-8 -8 216 {h+20}" preserveAspectRatio="none" aria-hidden="true">'+letters(col(t,0,0,196,h,.10),fill,N,8,5,6,(-1.5,-1.5))+'</svg>'
def name_h(t,fill,cls):
    w=len(t)*150
    return f'<svg class="{cls}" viewBox="-6 -8 {w+16} 218" preserveAspectRatio="none" aria-hidden="true">'+letters(row(t,0,0,w,196,.10),fill,N,8,4,6,(-1.5,-1.5))+'</svg>'
# ---------- A 脆梅 ----------
def art_a():
    s=f'<svg viewBox="0 0 480 480" aria-hidden="true"><rect x="8" y="8" width="464" height="464" fill="{T}"/>'
    q=[];a,b=21,459;st=(b-a)/30
    for i in range(30): q+=[(a+i*st,a),(b,a+i*st),(b-i*st,b),(a,b-i*st)]
    assert len(q)==120
    s+=f'<path d="{"".join("M"+pt(p)+"h0" for p in q)}" stroke="{N}" stroke-width="12.4" stroke-linecap="round" transform="translate(1.2,1.2)"/><path d="{"".join("M"+pt(p)+"h0" for p in q)}" stroke="{Y}" stroke-width="9.6" stroke-linecap="round"/>'
    s+=f'<clipPath id="ca"><rect x="35" y="35" width="410" height="410"/></clipPath><rect x="33" y="33" width="414" height="414" fill="{N}"/><g clip-path="url(#ca)"><rect x="35" y="35" width="410" height="410" fill="{R}"/>'
    s+=f'<rect x="35" y="35" width="410" height="410" fill="url(#ht-n)" opacity=".28"/>'
    j=[1,.86,1.08,.92,1.04,.82,1.1]
    s+=f'<path d="{star(244,316,262,168,22,.07,j)}" fill="{N}"/><path d="{star(240,312,254,162,22,.07,j)}" fill="#fff"/><path d="{star(238,314,230,150,22,.07,j)}" fill="{Y}"/>'
    for x,y,r,sc in[(120,330,165,1.05),(368,326,18,1.05),(180,290,-140,.95),(306,288,-42,.95)]: s+=use('lf',x,y,sc,r)
    for x,y,sc,r in[(98,372,.56,-14),(384,372,.56,12),(174,340,.64,-6),(306,340,.64,8),(240,372,.70,0)]: s+=use('p-green',x,y,sc,r)
    s+='</g>'
    s+=letters(warp('脆梅',arch(58,50,364,196,34,-26),gap=.07),'#fff',N,13,5,6,(-2,-2))
    s+=f'<rect x="92" y="404" width="296" height="54" fill="{N}"/><rect x="95" y="407" width="290" height="48" fill="#fff"/><rect x="92" y="409" width="290" height="48" fill="{Y}" {MUL}/>'
    s+=f'<path d="{warp("封罐120天",box(108,412,264,38),cells=[(0,.19),(.19,.38),(.43,.52),(.53,.65),(.66,.78),(.82,1)],gap=.10,seg=9)}" fill="{N}"/>'
    return s+'</svg>'
# ---------- B 紫蘇梅 ----------
def art_b():
    s=f'<svg viewBox="0 0 400 580" aria-hidden="true">'
    for ins,w,c in[(13,12,N),(28,9,R),(41,9,T),(53,8,Y)]:
        W_,H_=400-2*ins,580-2*ins; g=2.6; d=''; e=w/2
        for i in range(2):
            x0,x1=ins+W_*i/2+(g if i else -e),ins+W_*(i+1)/2-(g if i==0 else -e)
            d+=f'M{n(x0)},{ins}H{n(x1)}M{n(x0)},{580-ins}H{n(x1)}'
        for i in range(4):
            y0,y1=ins+H_*i/4+(g if i else e+2*g),ins+H_*(i+1)/4-(g if i<3 else e+2*g)
            d+=f'M{ins},{n(y0)}V{n(y1)}M{400-ins},{n(y0)}V{n(y1)}'
        s+=f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}"/>'
    s+=f'<clipPath id="cb"><rect x="60" y="60" width="280" height="460"/></clipPath><g clip-path="url(#cb)"><rect x="60" y="60" width="280" height="460" fill="{T}"/>'
    for y,r in[(112,-30),(200,-4),(290,18),(372,34)]:
        s+=use('shiso',250,y,1.12,r)+use('shiso',150,y,1.12,-r,-1)
    s+='</g>'
    tab='M122,96C122,80 150,84 160,70H240C250,84 278,80 278,96V398C278,414 250,410 240,424H160C150,410 122,414 122,398Z'
    s+=f'<path d="{tab}" fill="{N}" stroke="{N}" stroke-width="9" transform="translate(3,4)"/><path d="{tab}" fill="#fff" stroke="{N}" stroke-width="5"/><path d="{tab}" fill="{Y}" {MUL} transform="translate(-3,2)"/>'
    s+=letters(col('紫蘇梅',136,90,128,314,.08),'#fff',N,8,3,4,(-1.5,-1.5))
    s+=use('p-mid',96,414,.36,-10)+use('p-mid',304,414,.36,10)
    s+=f'<rect x="60" y="434" width="280" height="86" fill="{N}"/><rect x="60" y="438" width="280" height="82" fill="#fff"/>'
    s+=f'<g fill="{N}" text-anchor="middle"><text class="st" x="200" y="464" font-size="23" textLength="250" lengthAdjust="spacingAndGlyphs">梅胚至少醃四年</text><text class="sb" x="200" y="488" font-size="15.5">原料 梅果、紫蘇、糖、鹽</text><text class="sb" x="200" y="510" font-size="15.5">內容量 650 公克</text></g>'
    return s+'</svg>'
# ---------- C 梅精 ----------
def art_c():
    c=230
    s=f'<svg viewBox="0 0 460 460" aria-hidden="true"><circle cx="{c}" cy="{c}" r="222" fill="{N}"/>'
    p=''.join(f'M{pt((c+203*math.sin(2*math.pi*i/50),c-203*math.cos(2*math.pi*i/50)))}h0' for i in range(50))
    s+=f'<path d="{p}" stroke="{Y}" stroke-width="20" stroke-linecap="round"/><path d="{p}" stroke="#5E9A2B" stroke-width="18" stroke-linecap="round" transform="translate(1.6,1.6)"/>'
    p2=''.join(f'M{pt((c-3+203*math.sin(2*math.pi*i/50),c-3-203*math.cos(2*math.pi*i/50)))}h0' for i in range(50))
    s+=f'<path d="{p2}" stroke="#fff" stroke-width="5.5" stroke-linecap="round"/>'
    s+=f'<circle cx="{c}" cy="{c}" r="184" fill="#fff"/><circle cx="{c+1.5}" cy="{c+1}" r="180" fill="{Y}"/><path d="{rays(c,c,180,48,40,.5)}" fill="{N}"/>'
    pl=lambda k:poly(arch(c-150-k,c-86-k,300+2*k,172+2*k,30,30))
    s+=f'<path d="{pl(9)}" fill="{N}"/><path d="{pl(5)}" fill="#fff"/><path d="{pl(-2)}" fill="{R}" transform="translate(1.5,1.5)"/>'
    s+=letters(warp('梅精',arch(c-126,c-74,252,124,24,4),gap=.08),'#fff',N,9,4,5,(-1.5,-1.5))
    s+=f'<text class="sb" x="{c}" y="{c+74}" text-anchor="middle" font-size="17" fill="#fff">青梅 50 毫升</text>'
    # top & bottom arc texts on yellow tablets
    s+=f'<path d="{poly(fan(c,c,122,170,-52,52))}" fill="{Y}" stroke="{N}" stroke-width="4"/><path d="{warp("小火連熬48小時",fan(c,c,130,162,-47,47),cells=[(0,.13),(.13,.26),(.26,.39),(.39,.52),(.545,.62),(.625,.70),(.74,.87),(.87,1)],gap=.10)}" fill="{N}"/>'
    s+=f'<path d="{poly(smile(c,c,122,170,52))}" fill="#fff" stroke="{N}" stroke-width="4"/><path d="{warp("50公斤熬成1公斤",smile(c,c,130,162,47),cells=[(0,.07),(.075,.145),(.165,.295),(.295,.425),(.425,.555),(.555,.685),(.70,.735),(.75,.875),(.875,1)],gap=.10)}" fill="{N}"/>'
    return s+'</svg>'
# ---------- D 香梅漿 ----------
def art_d():
    s=f'<svg viewBox="0 0 400 580" aria-hidden="true">'
    A=lambda i:f'M{i},{580-i}V200A{200-i},{200-i} 0 0 1 {400-i},200V{580-i}Z'
    s+=f'<path d="{A(8)}" fill="{R}"/><path d="{A(30)}" fill="{N}"/><path d="{A(33)}" fill="#fff"/><path d="{A(33)}" fill="{Y}" transform="translate(-1.5,1.5)"/>'
    # scale pattern (青海波-like arcs avoided) : flower studs on red band
    q=[]
    for i in range(1,18): 
        a=math.pi*(i/18)-math.pi/2; q.append((200+181*math.sin(a),200-181*math.cos(a)))
    for i in range(0,12): q+=[(19,200+i*31.6),(381,200+i*31.6)]
    for i in range(1,12): q.append((19+i*30.17,561))
    s+=f'<path d="{"".join("M"+pt(p)+"h0" for p in q)}" stroke="#fff" stroke-width="11" stroke-linecap="round"/><path d="{"".join("M"+pt(p)+"h0" for p in q)}" stroke="{N}" stroke-width="4.5" stroke-linecap="round"/>'
    s+=f'<clipPath id="cd"><path d="{A(33)}"/></clipPath><g clip-path="url(#cd)"><path d="{rays(200,430,520,32)}" fill="#fff" opacity=".55"/>'
    # table
    s+=f'<rect x="30" y="470" width="340" height="90" fill="{T}"/><rect x="30" y="467" width="340" height="5" fill="{N}"/></g>'
    # glass
    gx=lambda y:(-62-(462-y)*.10,62+(462-y)*.10); top,bot=258,462; Hh=bot-top; cell=(Hh-6)/11
    def band(i,j,ins=0):
        y1=bot-4-i*cell;y0=bot-4-j*cell; a,b=gx(y1),gx(y0); return f'M{n(200+a[0]+ins)},{n(y1)}L{n(200+b[0]+ins)},{n(y0)}H{n(200+b[1]-ins)}L{n(200+a[1]-ins)},{n(y1)}Z'
    s+=use('p-ripe',92,424,.52,-8)+use('p-ripe',310,428,.48,10)+use('lf',62,372,.62,-60)+use('lf',338,378,.6,-118)
    s+=f'<path d="{band(-.35,11.5,-7)}" fill="{N}"/><path d="{band(0,11.3)}" fill="#fff"/>'
    s+=f'<path d="{band(1,7)}" fill="url(#ht-w)"/><path d="{band(0,1)}" fill="{Y}"/><path d="{band(0,1)}" fill="url(#ht-r)"/>'
    for k in range(1,11):
        y=bot-4-k*cell; a=gx(y); s+=f'<path d="M{n(200+a[0]+2)},{n(y)}H{n(200+a[1]-2)}" stroke="{N}" stroke-width="{2.4 if k<=7 else 2}"'+('' if k<=7 else ' stroke-dasharray="5 5"')+'/>'
    s+=f'<path d="M{n(200+gx(300)[0]+13)},286L{n(200+gx(440)[0]+13)},440" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".85"/>'
    s+=letters(warp('香梅漿',arch(70,66,260,164,70,-14),gap=.08,cells=[(0,.30),(.30,.70),(.70,1)]),R,N,9,4,5,(-1.5,-1.5))
    s+=f'<g fill="#fff"><text class="st" x="200" y="506" text-anchor="middle" font-size="25" textLength="270" lengthAdjust="spacingAndGlyphs">加水稀釋 6 到 10 倍</text><text class="sb" x="200" y="534" text-anchor="middle" font-size="16">原料 黃熟梅　600 毫升</text></g>'
    return s+'</svg>'
# ---------- lettering headings ----------
def head(rows,cls,w,rh,fill,gap=10,out=None,arcs=None):
    h=len(rows)*rh+(len(rows)-1)*gap; s=f'<svg class="{cls}" viewBox="-6 -6 {w+18} {h+20}" aria-hidden="true">'
    for i,t in enumerate(rows):
        fn=box(0,i*(rh+gap),w,rh)
        if arcs: fn=arch(0,i*(rh+gap),w,rh,*arcs[i])
        d=warp(t,fn,gap=.09,seg=.22 if arcs else 9)
        s+=letters(d,fill,out,6,3,4) if out else f'<path d="{d}" fill="{fill}"/>'
    return s+'</svg>'

def sw(inner,bg): return f'<svg viewBox="0 0 200 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="200" height="200" fill="{bg}"/>{inner}</svg>'
def swatches():
    o={}
    o['S1']=sw(f'<path d="{branch([(-10,214),(50,150),(92,146),(150,84),(214,58)],20,8)}{branch([(92,146),(96,96),(70,52)],9,4)}" fill="{T}"/>'+use('blos',62,128,1.0,8)+use('blos',142,92,1.12,-10)+use('blos',74,46,.8,20)+use('bud',182,56,.9)+use('bud',118,158,.8)+use('blos',172,164,.62,0),N)
    o['S2']=sw(use('p-green',96,122,1.55,-6),Y)
    o['S3']=sw(use('p-mid',104,122,1.55,4),T)
    o['S4']=sw(use('p-ripe',96,122,1.55,-4),N)
    rain=''.join(f'M{x},{y}l-14,34' for x,y in[(30,8),(72,-10),(118,14),(166,-4),(196,30),(12,64),(56,50),(98,72),(146,60),(186,92),(36,112),(80,104),(126,122),(168,132)])
    o['S5']=sw(f'<path d="{rain}" stroke="#fff" stroke-width="6" stroke-linecap="round"/><rect y="176" width="200" height="24" fill="{N}"/>'+use('p-ripe',58,160,.2,-60)+use('p-ripe',150,162,.17,80)+use('lf',84,168,.34,8),T)
    jar='M52,70C52,60 60,58 62,48H138C140,58 148,60 148,70V166C148,178 142,184 130,184H70C58,184 52,178 52,166Z'
    pl=''.join(use('p-green',x,y,.17,r) for x,y,r in[(72,164,0),(101,166,20),(129,163,-10),(84,138,10),(114,139,-20),(70,114,30),(99,111,0),(130,114,10)])
    o['S6']=sw(f'<path d="{jar}" fill="{N}" stroke="{N}" stroke-width="10" stroke-linejoin="round" transform="translate(3,3)"/><path d="{jar}" fill="#fff" stroke="{N}" stroke-width="6"/><path d="M55,92H145V166C145,176 140,181 130,181H70C60,181 55,176 55,166Z" fill="{Y}"/>{pl}<rect x="54" y="22" width="92" height="28" rx="4" fill="#fff" stroke="{N}" stroke-width="6"/><path d="M66,24V48M78,24V48M90,24V48M102,24V48M114,24V48M126,24V48M136,24V48" stroke="{N}" stroke-width="3"/>',R)
    return o

def big(t,cells,fill,w,h,cls,arc=None):
    fn=arch(0,0,w,h,*arc) if arc else box(0,0,w,h)
    return f'<svg class="big-l {cls}" viewBox="-6 -8 {w+16} {h+20}" preserveAspectRatio="none" aria-hidden="true">'+letters(warp(t,fn,cells=cells,gap=.10,seg=.22 if arc else 9),fill,N,9,4,5,(-1.5,-1.5))+'</svg>'
