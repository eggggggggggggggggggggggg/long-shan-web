"""商品去背修邊、紫蘇梅標籤補字、影子變形圖、商品投影。用法: python art_prod.py <輸出資料夾>"""
import numpy as np, sys
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as DT, median_filter as MF, label
O=sys.argv[1]; SRC='C:/tmp/food/_work/video/assets/'
HT={'meijing':305,'cuimei':405,'zisumei':357,'meijiang':500}
ER={'meijing':1.2,'cuimei':1.8,'zisumei':2.0,'meijiang':2.6}           # 往內收幾個像素，吃掉去背殘邊
BLK={'zisumei':[(108,198,174,236),(56,289,161,305),(126,173,178,188)],                    # 還沒塗的壞字：「龍山」和下面那行英文、罐底一排亂碼
     'meijiang':[(26,545,75,565),(44,619,100,637)],                                          # 瓶標中間兩行英文、下緣一排碎字
     'cuimei':[(296,384,394,418),(411,398,431,652),(150,655,308,671)]}
N=12; BW,BH=560,700                                                       # 變形圖一格的大小
def flat(im,b):
    p=im.crop(b).convert('RGB'); w,h=p.size; a=np.asarray(p,float)
    # 用四周的底色往裡面補（只看框邊），才不會留下字的影子
    yy,xx=np.mgrid[0:h,0:w]; e=3; L=np.median(a[:,:e],axis=1); R=np.median(a[:,-e:],axis=1); T=np.median(a[:e],axis=0); B=np.median(a[-e:],axis=0)
    L,R=[G(v,(5,0)) for v in (L,R)]; T,B=[G(v,(7,0)) for v in (T,B)]
    wl,wr,wt,wb=[1/(d+1.5)**1.4 for d in (xx,w-1-xx,yy,h-1-yy)]
    q=(L[:,None]*wl[...,None]+R[:,None]*wr[...,None]+T[None]*wt[...,None]+B[None]*wb[...,None])/(wl+wr+wt+wb)[...,None]
    q+=np.random.default_rng(1).normal(size=(h,w,1))*1.6
    m=np.zeros((h,w)); m[2:-2,2:-2]=1; m=G(m,1.4)[...,None]; return Image.fromarray(np.clip(a*(1-m)+q*m,0,255).astype('uint8'))
def tidy(im):
    # 梅精：瓶蓋上的刮痕和反光碎點壓掉（只壓比周圍亮的），暗部提亮，紙盒左下角沒塗好的黑三角補起來
    a=np.asarray(im.convert('RGB'),float); h,w=a.shape[:2]; yy,xx=np.mgrid[0:h,0:w]
    a[254:274,75:100]=a[234:254,75:100]*.98
    md=np.stack([MF(a[...,i],11) for i in range(3)],-1); sm=np.stack([G(md[...,i],1.6) for i in range(3)],-1)
    e=((xx-346)/113)**2+((yy-124)/38)**2; m=np.clip((1.0-e)/.10,0,1); m=G(m,1.0)[...,None]; low=np.minimum(a,sm+5); a=a*(1-m)+(low*.6+sm*.4)*m
    jar=G(((xx>226)&(yy>88)&~((yy<118)&(xx<250))).astype(float),2)[...,None]; b=255*(a/255)**.80; b=b+(b-b.mean(-1,keepdims=True))*.12; a=a*(1-jar)+b*jar; o=Image.fromarray(np.clip(a,0,255).astype('uint8')).convert('RGBA'); o.putalpha(im.getchannel('A')); return o
def regroup(im):
    # 原圖的紙盒站得比罐子後面很多，放到桌上像浮著。盒子往下移 42、往罐子靠 34，兩個一起站在桌上。回傳合在一起的、只有罐子的、只有盒子的
    from PIL import ImageDraw
    w,h=im.size; k=4; m=Image.new('L',(w*k,h*k),0); ImageDraw.Draw(m).polygon([(x*k,y*k) for x,y in [(356,84),(318,88),(288,92),(268,98),(250,108),(237,118),(229.5,131),(227,145),(226,170),(226.5,205),(228,240),(229,280),(231.5,304),(238,322),(250,336),(262,346),(280,356),(465,356),(465,84)]],fill=255); m=m.resize((w,h),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.5))
    a=np.asarray(im,float)/255; M=np.asarray(m,float)/255; S=np.zeros_like(a); bx=a.copy(); bx[...,3]*=1-M; S[42:,34:]=bx[:-42,:-34]
    al=S[...,3]; miss=(al<.6)&(M>.02); idx=DT(al<.98,return_distances=False,return_indices=True); d=DT(al<.98); fillm=miss&(d<26)&(np.mgrid[0:h,0:w][0]>70); S[fillm]=S[idx[0],idx[1]][fillm]
    j=a.copy(); j[...,3]*=M; A=j[...,3:]+S[...,3:]*(1-j[...,3:]); C=(j[...,:3]*j[...,3:]+S[...,:3]*S[...,3:]*(1-j[...,3:]))/np.maximum(A,1e-4)
    I=lambda q:Image.fromarray((np.clip(q,0,1)*255+.5).astype('uint8'),'RGBA').crop((34,38,w,h)); return I(np.dstack([C,A])),I(j),I(S)
sil={}
def clean(im,er,box=None):                                               # 去背修邊。box 給了就用同一個外框裁，圖層才對得齊
    a=np.asarray(im.convert('RGBA'),float)/255; A=np.pad(a[...,3],6); C=np.pad(a[...,:3],((6,6),(6,6),(0,0)))
    lab,n=label(A>.5); big=np.argmax(np.bincount(lab.ravel())[1:])+1; sol=lab==big
    d=DT(sol)-DT(~sol); d=G(d,1.1); A2=np.clip(d-er+.5,0,1)            # 距離場磨掉鋸齒
    core=d>er+2.2; idx=DT(~core,return_distances=False,return_indices=True); C2=C[idx[0],idx[1]]; t=np.clip((d-er-.4)/2.2,0,1)[...,None]; C2=C2*(1-t)+C*t   # 邊上的顏色換成裡面的顏色
    if box is None: ys=np.where(A2.max(1)>.02)[0]; xs=np.where(A2.max(0)>.02)[0]; box=(ys[0],ys[-1]+1,xs[0],xs[-1]+1)
    y0,y1,x0,x1=box; return np.dstack([np.clip(C2,0,1),A2])[y0:y1,x0:x1],box
def out(q,h,name):
    q=Image.fromarray((q*255+.5).astype('uint8'),'RGBA'); w=round(q.width*h/q.height)
    pm=np.asarray(q,float); pm[...,:3]*=pm[...,3:]/255
    ch=[Image.fromarray(pm[...,i].astype('float32')).resize((w,h),Image.LANCZOS) for i in range(4)]; al=np.clip(np.asarray(ch[3]),0,255); rgb=np.stack([np.asarray(c) for c in ch[:3]],-1)/np.maximum(al/255,.02)[...,None]
    o=Image.fromarray(np.clip(rgb,0,255).astype('uint8'))
    if q.height>h*1.15: o=o.filter(ImageFilter.UnsharpMask(.8,60,2))      # 縮小後補一點銳利
    Image.fromarray(np.dstack([np.asarray(o),al]).astype('uint8'),'RGBA').save(f'{O}/p-{name}.webp',quality=94,alpha_quality=100,method=6); print(name,(w,h),'原圖高',q.height); return al/255
msil={}                                                                   # 變形用的輪廓（梅精先只變成罐子，紙盒落桌後再滑出來）
for k,h in HT.items():
    im=Image.open(SRC+k+'.webp').convert('RGBA')
    for b in BLK.get(k,[]): im.paste(flat(im,b),b[:2])
    if k=='meijing':
        g,j,bx=regroup(tidy(im)); q,box=clean(g,ER[k]); sil[k]=out(q,h,k); msil[k]=out(clean(j,ER[k],box)[0],h,'meijing-jar'); out(clean(bx,ER[k],box)[0],h,'meijing-box')
    else: sil[k]=msil[k]=out(clean(im,ER[k])[0],h,k)
# 變形：圓（梅子的影子）→ 罐子輪廓，用距離場內插，每一格邊緣都清楚
sheet=Image.new('L',(BW*N,BH*4))
def ss(t): return t*t*(3-2*t)
for r,(k,h) in enumerate(HT.items()):
    m=np.zeros((BH,BW)); sh,sw=sil[k].shape; y0=BH-60-sh; x0=(BW-sw)//2; m[y0:y0+sh,x0:x0+sw]=msil[k]; s1=DT(m>.5)-DT(m<=.5); s1=G(s1,.8)
    yy,xx=np.mgrid[0:BH,0:BW]; cy=BH-60-sh/2; cx=BW/2
    for i in range(N):
        t=i/(N-1); e=ss(t); sy=1+.34*np.sin(np.pi*t)                       # 掉下去的時候拉長
        s0=140-np.hypot(xx-cx,(yy-cy)/sy); s=s0*(1-e)+s1*e
        a=np.clip(s+.5,0,1) if t<1 else m; b=20*(1-t)**1.6
        if b>.3: a=G(a,b)
        sheet.paste(Image.fromarray((a*255+.5).astype('uint8')),(i*BW,r*BH))
sheet=sheet.resize((BW*N//2,BH*2),Image.LANCZOS); im=Image.new('RGBA',sheet.size,(70,84,58,0)); im.putalpha(sheet); im.save(f'{O}/morph.webp',quality=80,alpha_quality=92,method=6)
# 貼著底部輪廓的接觸影
for k,h in HT.items():
    a=sil[k]; H,W=a.shape; c=np.zeros((H+120,W+160)); yb=np.array([np.where(a[:,x]>.5)[0][-1] if (a[:,x]>.5).any() else -1 for x in range(W)],float); ok=yb>H*.45
    yy=np.arange(H+120)[:,None]; Yb=np.where(ok,yb,-999)[None]; band=((yy>Yb-10)&(yy<Yb+3)&(Yb>0)).astype(float); lowk=np.clip((Yb-(H-70))/70,.25,1); c[:,60:60+W]=band*lowk
    t=G(c,(1.6,2.5))*.9+G(np.roll(c,(4,8),(0,1)),(7,16))*1.7; im=Image.new('RGBA',(W+160,H+120),(52,40,18,0)); im.putalpha(Image.fromarray((np.clip(t,0,1)*255).astype('uint8'))); im.crop((0,H-80,W+160,H+60)).save(f'{O}/pc-{k}.webp',quality=70,alpha_quality=92,method=6)
# 商品投在桌面和牆上的影子（光從左上來）
for k,h in HT.items():
    a=sil[k]; H,W=a.shape; P=140; c=np.zeros((H+2*P,W+2*P)); c[P:P+H,P:P+W]=a; near=G(c,16)
    im=Image.new('RGBA',(W+2*P,H+2*P),(74,62,30,0)); im.putalpha(Image.fromarray((np.clip(near,0,1)*255).astype('uint8'))); im.resize((im.width//2,im.height//2)).save(f'{O}/ps-{k}.webp',quality=70,alpha_quality=90,method=6)
