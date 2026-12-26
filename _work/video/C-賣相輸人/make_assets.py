"""切字型（順便修兩個字形）、縮商品圖、塗掉錯字、畫醜梅子和木箱裡的梅子、做紙紋。用法: python make_assets.py [只做哪些: font prod plum grain]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageEnhance,ImageFilter
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.varLib import instancer
from fontTools import subset
H=Path(__file__).resolve().parent; W=H.parent.parent; SRC=W/'fonts-src'; A=H/'assets'; DO=sys.argv[1:] or ['font','prod','plum','grain']
BIG='賣相輸人果粒也小梅精還很酸紫蘇慢熟了香不陣龍山農場脆漿薑片一二三四'
TXT='我們寶來的梅子但是胚至少醃一二三四年17項到齊這樣還想吃？就打高雄照片僅供參考，包裝以實物為準 '
def G(x,s,mode=None):
    """高斯模糊（numpy，前兩軸）。mode='wrap' 首尾相接，其他鏡射邊緣"""
    s=(s,s) if np.isscalar(s) else s; x=np.asarray(x,float)
    for ax,q in enumerate(s[:2]):
        if not q: continue
        n=x.shape[ax]; pad=0 if mode=='wrap' else min(n-1,int(4*q)+1) if n>1 else 0
        y=np.pad(x,[(pad,pad) if i==ax else (0,0) for i in range(x.ndim)],mode='reflect') if pad else x
        f=np.fft.rfftfreq(y.shape[ax]); k=np.exp(-2*(np.pi*f*q)**2).reshape([-1 if i==ax else 1 for i in range(x.ndim)])
        y=np.fft.irfft(np.fft.rfft(y,axis=ax)*k,y.shape[ax],axis=ax); x=np.take(y,range(pad,pad+n),axis=ax)
    return x
def fix_glyphs(f):
    """招牌體的「小」左右兩筆幾乎直立，縮小像「川」；「梅」少了穿出去的一橫，像「相」。直接改輪廓"""
    cm=f.getBestCmap(); gl=f['glyf']
    g=gl[cm[ord('小')]]; co=[list(p) for p in g.coordinates]; e=g.endPtsOfContours
    for a,b,top,to,ang in((e[0]+1,e[1],(187,752),(254,560),-15),(e[1]+1,e[2],(578,752),(520,560),15)):
        c,s=np.cos(np.radians(ang)),np.sin(np.radians(ang))
        for i in range(a,b+1):
            x,y=co[i][0]-top[0],(co[i][1]-top[1])*.56; x=x*.92; co[i]=[round(to[0]+x*c-y*s),round(to[1]+x*s+y*c)]
    g.coordinates=GlyphCoordinates([tuple(p) for p in co]); g.recalcBounds(gl); f['hmtx'][cm[ord('小')]]=(765,g.xMin)
    g=gl[cm[ord('梅')]]; co=[list(p) for p in g.coordinates]; e=g.endPtsOfContours; st=[0]+[k+1 for k in e[:-1]]
    for k in range(len(e)):
        xs=[co[i][0] for i in range(st[k],e[k]+1)]
        for i in range(st[k],e[k]+1):
            x=co[i][0]
            if max(xs)<=345: co[i][0]=round(49+(x-49)*.80)              # 木字旁收窄
            elif k!=1: co[i][0]=round(392+(x-364)*(668-392)/(716-364))   # 母的框收窄，讓出左右
            else: co[i][0]=round(352+(x-365)*(716-352)/(716-365))
    y0,y1,x0,x1,r=205,314,318,752,44; bar=[]
    for (cx,cy),q in zip(((x1-r,y1-r),(x1-r,y0+r),(x0+r,y0+r),(x0+r,y1-r)),(0,1,2,3)):   # 順時針，跟外框同方向
        d=[((0,r),(r,r),(r,0)),((r,0),(r,-r),(0,-r)),((0,-r),(-r,-r),(-r,0)),((-r,0),(-r,r),(0,r))][q]
        bar+=[((cx+d[0][0],cy+d[0][1]),1),((cx+d[1][0],cy+d[1][1]),0),((cx+d[2][0],cy+d[2][1]),1)]
    bar=bar[::-1]
    g.coordinates=GlyphCoordinates([tuple(p) for p in co]+[p for p,_ in bar]); fl=bytearray(g.flags)+bytearray(o for _,o in bar); fl[0]|=0x40; g.flags=fl
    g.endPtsOfContours=list(e)+[e[-1]+len(bar)]; g.numberOfContours+=1; g.recalcBounds(gl); f['hmtx'][cm[ord('梅')]]=(765,g.xMin)
    if hasattr(g,'program'): g.program.fromBytecode(b'')
def cut(name,text,out,wght=None):
    f=TTFont(SRC/f'{name}.ttf')
    if wght: f=instancer.instantiateVariableFont(f,{'wght':wght})
    miss=[c for c in text if c!=' ' and ord(c) not in f.getBestCmap()]; assert not miss,miss
    if out=='big.woff2': fix_glyphs(f)
    o=subset.Options(); o.flavor='woff2'; o.hinting=False; o.layout_features=['kern','palt','locl']; s=subset.Subsetter(o); s.populate(text=text); s.subset(f); f.flavor='woff2'; f.save(A/'fonts'/out)
if 'font' in DO:
    cut('WDXLLubrifontTC',BIG,'big.woff2'); cut('NotoSansTC',TXT,'sans900.woff2',900); cut('NotoSansTC',TXT,'sans500.woff2',500); cut('BarlowCondensed-SemiBold','0123456789-','num.woff2')

# ---- 商品 ----
# 還露在外面的錯字、殘字、「調理」：用旁邊的底色補平。h 左右內插，l、r 只取左邊或右邊，v 上下內插
PAINT={'meicu':[(488,738,548,852,'h'),(552,584,592,852,'h')],
 'meijing':[(207,128,227,250,'l'),(228,205,247,300,'r'),(232,288,262,316,'v'),(430,292,461,316,'v')],
 'zisumei':[(108,200,171,232,'h'),(58,289,156,305,'v'),(4,240,16,288,'r')],
 'cuimei':[(296,384,394,421,'h'),(414,400,430,650,'l'),(150,653,306,674,'v')]}
def paint(im,k):
    a=np.asarray(im).astype(float); r=np.random.default_rng(3)
    for x0,y0,x1,y1,m in PAINT.get(k,[]):
        h,w=y1-y0,x1-x0
        if m=='v':
            p=G(a[y0-5:y0,x0:x1,:3].mean(0),(5,0)); q=G(a[y1:y1+5,x0:x1,:3].mean(0),(5,0)); t=np.linspace(0,1,h)[:,None,None]; c=p[None]*(1-t)+q[None]*t
        else:
            p=G(a[y0:y1,max(0,x0-7):max(1,x0-1),:3].mean(1),(4,0)); q=G(a[y0:y1,x1+1:x1+7,:3].mean(1),(4,0)); t=dict(h=np.linspace(0,1,w),l=np.zeros(w),r=np.ones(w))[m][None,:,None]; c=p[:,None]*(1-t)+q[:,None]*t
        c=c+G(r.normal(size=(h,w)),.8)[...,None]*3.5; mk=np.zeros((h,w)); mk[2:-2,2:-2]=1; mk=G(mk,1.6)[...,None]; a[y0:y1,x0:x1,:3]=a[y0:y1,x0:x1,:3]*(1-mk)+c*mk
    return Image.fromarray(a.clip(0,255).round().astype('uint8'),'RGBA')
def shrink(im,n):
    """預乘 alpha 再縮，去背邊緣才不會帶白邊；alpha 往內收一點"""
    a=np.asarray(im).astype(float)/255; al=a[...,3:]; pm=np.dstack([a[...,:3]*al,al])
    q=np.dstack([np.asarray(Image.fromarray(pm[...,i].astype('float32')).resize((n,round(im.height*n/im.width)),Image.LANCZOS)) for i in range(4)]).clip(0,1); al=q[...,3:]
    rgb=np.where(al>1e-3,q[...,:3]/np.maximum(al,1e-3),0); return Image.fromarray((np.dstack([rgb.clip(0,1),np.clip((al-.18)/.80,0,1)])*255).round().astype('uint8'),'RGBA')
def light(im,b,c):
    a=im.getchannel('A'); q=ImageEnhance.Contrast(ImageEnhance.Brightness(im.convert('RGB')).enhance(b)).enhance(c); q.putalpha(a); return q
if 'prod' in DO:
    Wd=dict(meicu=143,meijiang=134,jiangpian=150,zisumeizhi=142,baixiang=128,lianwu=156,cuimei=128,meijing=465,zisumei=234,mimei=130,meizifen=104,lvcha=104,wulong=104,fengli=104,tianju=104,qmei=104,huayingzi=104)
    def src(k): p=H.parent/'assets'/f'{k}.webp'; return paint(Image.open(p if p.exists() else W/'catalog/cutouts'/f'{k}.webp').convert('RGBA'),k)
    for k,w in Wd.items(): im=src(k); light(shrink(im,min(im.width,round(w*1.5))),1.12 if k in('meijing','zisumei') else 1.07,1.04).save(A/'p'/f'{k}.webp',quality=92,alpha_quality=100)
    for k,w in dict(cuimei=290,meijiang=218,jiangpian=288).items(): im=src(k); light(shrink(im,min(im.width,round(w*1.5))),1.08,1.04).save(A/'p'/f'{k}-big.webp',quality=92,alpha_quality=100)   # 點名那三樣

# ---- 梅子：改自 _work/video/assets/make_plum.py，加上歪、凹、疤、黑斑 ----
def nz(n,s,seed): r=np.random.default_rng(seed).normal(size=(n,n)); r=G(r,s,mode='wrap'); return r/r.std()
def plum(n,alb,alb2,gtop=0,seed=5,ugly=1.,blush=0.,scabs=None,scars=((.06,-.44,.27,.45,.35),(.02,.66,.20,-.35,-.4))):
    y,x=np.mgrid[0:n,0:n].astype(float); c=n/2; R=n*.485; x=(x-c)/R; y=(y-c)/R; th=np.arctan2(y,x); k=n/1240
    dent=lambda a,w,d:d*np.exp(-((np.angle(np.exp(1j*(th-a))))/w)**2)
    rr=np.hypot(x,y)/(1-.018*np.cos(2*th)-.03*np.exp(-((th+np.pi/2)/.22)**2)-ugly*(.030*np.cos(2*th+.9)+.016*np.sin(3*th+1.2)+dent(.30,.30,.085)+dent(2.75,.26,.040))-.052*ugly)
    z=np.sqrt(np.clip(1-rr**2,0,1)); f=.10+.34*np.sin(np.clip((y+.86)/1.8,0,1)*np.pi); w=.055+.03*(y+1); fade=np.clip(1-(y+.9)/1.75,0,1)
    g=np.exp(-((x-f)/w)**2)*fade; dim=np.exp(-(((x-.08)/.20)**2+((y+.93)/.13)**2))
    # 疤：位置固定、邊緣用雜訊撕開；兩道長疤是枝葉磨的
    S=np.zeros((n,n)); e=nz(n,30*k,seed+20)*.22+nz(n,10*k,seed+21)*.10
    for px,py,rx,ry,a in ([(-.26,.08,.30,.17,.45),(.40,.40,.13,.09,-.6)] if scabs is None else scabs):
        u=(x-px)*np.cos(a)+(y-py)*np.sin(a); v=-(x-px)*np.sin(a)+(y-py)*np.cos(a); S=np.maximum(S,np.clip((1-np.hypot(u/rx,v/ry)+e)*4.2,0,1))
    for px,py,L,a,b in scars:
        u=(x-px)*np.cos(a)+(y-py)*np.sin(a); v=-(x-px)*np.sin(a)+(y-py)*np.cos(a)-b*u*u*2; S=np.maximum(S,np.clip((1-np.abs(v)/(.030*np.clip(1-(u/L)**2,.02,1))+e*.5)*2,0,1)*(np.abs(u)<L))
    S=S*ugly; crack=np.clip(nz(n,5*k,seed+30)-1.1,0,1)*S
    Hh=-.030*g-.15*dim+S*.013+nz(n,34*k,seed+31)*.0075*ugly; gy,gx=np.gradient(Hh,1/R); nx,ny,nn=x-gx*z,y-gy*z,z+.02; m=np.sqrt(nx*nx+ny*ny+nn*nn)
    L=np.array([-.52,-.60,.61]); dif=(nx*L[0]+ny*L[1]+nn*L[2])/m; lit=np.clip(dif*.70+.30,0,1)**1.25*(1-.35*dim)*(1-.05*g); bounce=np.clip(ny/m,0,1)**2*.13
    mott=nz(n,70*k,seed)*.5+nz(n,24*k,seed+1)*.3+nz(n,7*k,seed+2)*.2; A_=np.array(alb,float)/255; B=np.array(alb2,float)/255
    t=np.clip(.45+.26*mott+.30*(lit-.5)-.25*gtop*np.exp(-((y+.95)/.55)**2),0,1)[...,None]; col=A_*(1-t)+B*t
    if gtop: q=(gtop*np.exp(-((y+1.0)/.40)**2)*np.clip(.8+.25*mott,0,1))[...,None]; col=col*(1-q)+np.array([.47,.56,.22])*q
    if blush: q=(blush*np.clip(dif+.15,0,1)**1.5*np.exp(-(((x+.45)/.55)**2+((y-.05)/.6)**2)))[...,None]; col=col*(1-q)+np.array([.78,.36,.20])*q
    s=(S*.86)[...,None]; brown=np.array([.53,.40,.21])*(1+.16*nz(n,6*k,seed+33)[...,None]); rim=np.clip(4*S*(1-S),0,1)[...,None]*.35
    col=col*(1-s)+brown*s; col=col*(1-rim)+np.array([.30,.24,.09])*rim; col=col*(1-crack[...,None]*.55)
    col=col*(.27+.95*lit[...,None])+col*bounce[...,None]
    fz=np.clip(((1-z)**3.0)*(.22+.40*np.clip(lit+.10,0,1)),0,.38)[...,None]*(1-s*.7); col=col*(1-fz)+np.array([.86,.90,.66])*fz
    sp=np.clip((dif-.82)/.18,0,1)[...,None]**1.4*.20*(1-s); col=col*(1-sp)+np.array([1,.99,.88])*sp
    r=np.random.default_rng(seed+9); D=np.zeros((n,n))
    for _ in range(46): a=r.uniform(0,2*np.pi); q=np.sqrt(r.uniform(0,.86)); D=np.maximum(D,np.exp(-((x-q*np.cos(a))**2+(y-q*np.sin(a))**2)/r.uniform(.006,.013)**2)*r.uniform(.2,.6))
    for _ in range(int(6*ugly)): a=r.uniform(0,2*np.pi); q=np.sqrt(r.uniform(0,.7)); D=np.maximum(D,np.clip(1.6*np.exp(-((x-q*np.cos(a))**2+(y-q*np.sin(a))**2)/r.uniform(.022,.040)**2),0,1)*.78)   # 黑斑
    col=col*(1-D[...,None])+np.array([.24,.17,.07])*D[...,None]
    return Image.fromarray((np.dstack([np.clip(col,0,1),np.clip((1-rr)*R/2.2,0,1)])*255).astype('uint8'),'RGBA')
def leafed(p,n):
    """加果梗和一片被蟲咬過的葉子，看得出是樹上的果子。畫布 1.5 倍，梅子放在 (.25,.45)"""
    c=Image.new('RGBA',(round(n*1.5),round(n*1.5)),(0,0,0,0)); lf=Image.open(H.parent/'assets/leaf.webp').convert('RGBA'); s=lf.width
    al=np.asarray(lf.getchannel('A')).astype(float); yy,xx=np.mgrid[0:s,0:s]; bite=np.ones((s,s))
    for bx,by,br in((.62,.36,.075),(.53,.33,.05),(.34,.60,.034)): bite*=np.clip((np.hypot(xx/s-bx,yy/s-by)-br)*s/2,0,1)
    lf.putalpha(Image.fromarray((al*bite).astype('uint8'))); lf=ImageEnhance.Brightness(lf).enhance(.95); L=lf.resize((round(n*.60),)*2,Image.LANCZOS).rotate(24,Image.BICUBIC,expand=True)
    X,Y=n*(.25+.54),n*(.45+.035); c.alpha_composite(L,(round(X-n*.068),round(Y-n*.085-L.height*.705)))
    st=Image.new('RGBA',c.size,(0,0,0,0)); yy,xx=np.mgrid[0:c.height,0:c.width].astype(float); t=np.clip((Y+n*.03-yy)/(n*.17),0,1); cx=X+n*(-.012+.05*t*t); hw=n*(.022+.012*t**3); a=np.clip((hw-np.abs(xx-cx))/1.2+.5,0,1)*(yy<Y+n*.03)*(yy>Y-n*.14)
    u=(xx-cx)/hw; rgb=np.array([.36,.27,.14])*(1.05-.5*np.clip(u,-1,1))[...,None]; st=Image.fromarray((np.dstack([rgb.clip(0,1),a])*255).astype('uint8'),'RGBA')
    c.alpha_composite(st); c.alpha_composite(p,(round(n*.25),round(n*.45))); c2=Image.new('RGBA',c.size,(0,0,0,0)); m=np.asarray(st).copy(); m[...,3]=(m[...,3]*(yy>Y-n*.02)).astype('uint8'); c.alpha_composite(Image.fromarray(m)); return c
GREEN=((92,126,42),(160,184,78)); MID=((150,158,54),(204,200,96)); RIPE=((212,158,38),(246,208,92))
if 'plum' in DO:
    n=620
    for nm,(a,b),gt,bl in(('g',GREEN,0,0),('m',MID,.3,.1),('y',RIPE,.8,.22)): leafed(plum(n,a,b,gt,5,1,bl),n).resize((432,432),Image.LANCZOS).save(A/'p'/f'ugly-{nm}.webp',quality=92,alpha_quality=100)
    im=Image.open(H.parent/'assets/plum-2.webp').convert('RGBA'); im=im.crop(im.getchannel('A').getbbox()); a=im.getchannel('A'); im=ImageEnhance.Brightness(im.convert('RGB')).enhance(1.18); im.putalpha(a); im.resize((440,round(440*im.height/im.width)),Image.LANCZOS).save(A/'p'/'big-plum.webp',quality=92,alpha_quality=100)
    # 木箱裡的梅子：兩排，前後疊，後排暗
    r=np.random.default_rng(12); SC=[[],[(.3,-.1,.15,.20,.1)],[],[(-.35,.2,.20,.12,.4)],[]]; LN=[(),(),((.1,-.2,.28,.9,.3),),(),()]
    for nm,(a,b),gt in(('g',GREEN,0),('y',RIPE,.35)):
        V=[plum(300,a,b,gt,40+i*3,.75,0,SC[i],LN[i]) for i in range(5)]
        for s in range(3):
            q=np.random.default_rng(50+s); st=Image.new('RGBA',(1200,150),(26,16,6,255))
            for row,(yy,dk) in enumerate(((-62,.50),(14,.92))):
                x=-90+row*62+s*37%60
                while x<1230:
                    d=int(q.integers(126,152)); v=V[int(q.integers(5))].rotate(float(q.uniform(-180,180)),Image.BICUBIC).resize((d,d),Image.LANCZOS); al=v.getchannel('A')
                    sh=Image.new('RGBA',(d+40,d+40),(0,0,0,0)); sh.paste((14,8,2,170),(20,20),al); st.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)),(max(0,x-20),0)) if x>20 else None
                    v=ImageEnhance.Brightness(v.convert('RGB')).enhance(dk); lay=Image.new('RGBA',(1200,150),(0,0,0,0)); lay.paste(v,(x,yy+int(q.integers(-6,7))),al); st.alpha_composite(lay); x+=int(d*.93)
            st.convert('RGB').save(A/'p'/f'crate-{nm}{s}.webp',quality=88)
# ---- 紙紋：可無縫拼貼的灰階雜訊 ----
if 'grain' in DO:
    r=np.random.default_rng(7); n=r.normal(size=(512,512)); F=np.fft.fft2(n); fx=np.fft.fftfreq(512)[:,None]; fy=np.fft.fftfreq(512)[None]; k=np.hypot(fx,fy)
    def band(s): x=np.real(np.fft.ifft2(F*np.exp(-(k*s)**2))); return x/x.std()
    fib=np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(512,512)))*np.exp(-(fx*26)**2-(fy*3)**2))); fib/=fib.std(); g=band(1.6)*.75+fib*.28
    Image.fromarray(np.dstack([np.zeros((512,512,3)),np.clip(g*.5+.35,0,1)*255]).round().astype('uint8'),'RGBA').save(A/'grain.png')
