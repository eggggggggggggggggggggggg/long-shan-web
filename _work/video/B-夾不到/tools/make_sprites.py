"""把 17 樣去背圖縮到影片要用的大小，蓋掉亂碼小字，修去背的毛邊。用法: python tools/make_sprites.py <道具png資料夾> [只重做哪幾樣,逗號分開]
顯示高度 H 和 acting.js 的 HEI 一樣；Q 是多留的倍率，鏡頭推近時也不會超過原圖。輸出到 assets/img/"""
import os,sys
import numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageFont
R='C:/tmp/food/_work/'; T=os.path.dirname(os.path.abspath(__file__)); O=os.path.join(T,'..','assets','img'); os.makedirs(O,exist_ok=True)
H=dict(cuimei=362,zisumei=358,mimei=366,meijing=318,meijiang=520,meicu=520,zisumeizhi=520,meizifen=298,lvcha=252,wulong=284,fengli=288,tianju=299,qmei=286,huayingzi=300,jiangpian=490,lianwu=440,baixiang=470)
Q=dict(cuimei=1.25,meijiang=1.3,meicu=1.3,zisumeizhi=1.3,meizifen=1.3)
FIX={'cuimei','zisumei','meijiang','meijing'}   # 用 _work/video/assets 裡已塗掉錯字的版本
# 要蓋掉的小字（原圖像素）。c = 深字淺底，o = 淺字深底，數字是筆畫要多粗才會被吃掉
SCRUB=dict(
 meicu=[(480,728,552,848,'c',27),(546,580,598,849,'o',33),(652,610,684,968,'c',17),(330,1066,492,1114,'c',13),(334,1104,380,1154,'c',55),(328,1318,570,1370,'c',21),(360,1406,516,1456,'c',21),(216,928,243,1062,'c',21),(50,1096,178,1142,'c',13),(52,1130,88,1168,'c',41),(46,1276,242,1312,'c',21)],
 zisumeizhi=[(60,1000,106,1082,'c',11),(250,994,308,1078,'c',11),(214,1024,246,1058,'m',31),(176,978,226,1112,'m',31),(540,936,574,1234,'o',13),(534,1218,580,1266,'m',41),(400,1322,556,1372,'o',21),(358,1356,596,1404,'o',21),(646,540,694,968,'o',21)],
 mimei=[(164,181,208,202,'c',9),(209,184,234,314,'c',11),(6,266,78,322,'c',9),(86,310,196,325,'c',9),(192,302,206,318,'c',17),(148,236,209,259,'c',11)],
 zisumei=[(105,215,174,236,'c',11)],
 meizifen=[(14,274,86,462,'c',17),(106,450,334,482,'c',17),(446,338,504,458,'c',13)],
 lvcha=[(8,116,45,203,'c',9),(57,192,162,206,'c',9),(207,144,221,198,'c',9)],
 wulong=[(10,130,49,230,'c',9),(62,214,174,229,'c',9),(224,160,243,223,'c',9)],
 fengli=[(14,222,90,397,'c',15),(112,373,308,397,'c',15),(389,276,416,374,'c',13)],
 tianju=[(11,190,73,333,'c',13),(90,311,245,332,'c',13),(309,238,335,322,'c',11)],
 qmei=[(20,308,67,528,'c',17),(88,487,316,521,'c',17),(434,370,512,510,'c',15)],
 huayingzi=[(20,272,82,472,'c',17),(434,336,476,452,'c',13),(150,391,248,441,'c',25),(80,322,102,464,'c',21),(128,452,342,474,'c',17)],
 jiangpian=[(118,138,202,162,'c',23)],
 baixiang=[(102,142,172,158,'c',35),(98,158,204,200,'c',35),(160,184,204,210,'c',35),(134,208,150,226,'c',25)])
CUT=dict(   # 去背時多留的白色小鉤
 cuimei=[(0,112),(49,112),(56,118),(76,122),(72,136),(62,152),(50,172),(38,190),(26,208),(14,221),(2,227),(0,227)],
 zisumei=[(0,57),(26,57),(37,60),(38,66),(32,78),(20,92),(5,107),(0,108)],
 mimei=[(196,57),(240,57),(240,112),(236,112),(222,99),(206,80),(197,67)])
def morph(p,mode,s):
    if mode=='m': return p.filter(ImageFilter.MedianFilter(min(s,25)|1)).filter(ImageFilter.GaussianBlur(8))
    a,b=(ImageFilter.MaxFilter,ImageFilter.MinFilter) if mode=='c' else (ImageFilter.MinFilter,ImageFilter.MaxFilter)
    return p.filter(a(s)).filter(b(s)).filter(ImageFilter.GaussianBlur(s*.32))
def scrub(im,k):
    a=im.split()[3]; rgb=im.convert('RGB'); rng=np.random.default_rng(7)
    for x0,y0,x1,y1,mode,s in SCRUB.get(k,[]):
        m0=s+4; X0,Y0,X1,Y1=max(0,x0-m0),max(0,y0-m0),min(im.width,x1+m0),min(im.height,y1+m0)
        # 只拿框內的顏色算，框外的大字、邊框不會被帶進來
        p=rgb.crop((x0,y0,x1,y1)); w,h=p.size; pad=Image.fromarray(np.pad(np.array(p),((s,s),(s,s),(0,0)),'reflect' if min(w,h)>s else 'edge'))
        q=np.array(morph(pad,mode,s).crop((s,s,s+w,s+h))).astype(np.float32); q+=rng.normal(0,1.6,(h,w,1))
        m=Image.new('L',(w,h),0); e=max(2,min(4,min(w,h)//6)); m.paste(255,(e,e,w-e,h-e)); rgb.paste(Image.fromarray(np.clip(q,0,255).astype('uint8')),(x0,y0),m.filter(ImageFilter.GaussianBlur(e*.55)))
    rgb=rgb.convert('RGBA'); rgb.putalpha(a); return rgb
def edge(im,soft):
    """邊緣三個像素改用裡面的顏色，原背景的白邊就不見了；soft>0 時把階梯狀的邊磨平"""
    A=np.array(im).astype(np.float32); al=im.split()[3]
    if soft: b=np.array(al.filter(ImageFilter.GaussianBlur(soft))).astype(np.float32)/255; t=np.clip((b-.42)/.34,0,1); na=t*t*(3-2*t)*255
    else: na=np.array(al.filter(ImageFilter.MinFilter(3))).astype(np.float32)
    inn=np.array(al.filter(ImageFilter.MinFilter(7)))>250; m=inn.astype(np.float32)
    ker=np.exp(-(np.arange(-8,9)/3.)**2/2).astype(np.float32); ker/=ker.sum()
    def f(x):
        for ax in(0,1): p=np.pad(x,[(8,8) if a==ax else (0,0) for a in(0,1)]); x=sum(ker[i]*(p[i:i+x.shape[0]] if ax==0 else p[:,i:i+x.shape[1]]) for i in range(17))
        return x
    d=f(m); c=np.dstack([f(A[...,i]*m) for i in range(3)])/np.maximum(d,1e-3)[...,None]; use=(~inn)&(d>.02); A[use,:3]=c[use]; A[...,3]=na; return Image.fromarray(np.clip(A,0,255).astype('uint8'),'RGBA')
def shrink(im,w,h):
    A=np.array(im).astype(np.float32)/255; al=A[...,3:]; P=np.array(Image.fromarray(((A[...,:3]*al)*255).astype('uint8')).resize((w,h),Image.LANCZOS)).astype(np.float32)
    al=np.array(Image.fromarray((al[...,0]*255).astype('uint8')).resize((w,h),Image.LANCZOS)).astype(np.float32); return Image.fromarray(np.dstack([np.clip(P/np.maximum(al[...,None]/255,1/255),0,255),al]).astype('uint8'),'RGBA')
def poly(im,pts):
    m=Image.new('L',(im.width*4,im.height*4),255); ImageDraw.Draw(m).polygon([(x*4,y*4) for x,y in pts],fill=0); a=np.minimum(np.array(im.split()[3]),np.array(m.resize(im.size,Image.LANCZOS))); im.putalpha(Image.fromarray(a)); return im
ONLY=sys.argv[2].split(',') if len(sys.argv)>2 else None
for k,h0 in H.items():
    if ONLY and k not in ONLY: continue
    im=Image.open(R+(f'video/assets/{k}.webp' if k in FIX else f'catalog/cutouts/{k}.webp')).convert('RGBA'); h=round(h0*Q.get(k,1)); assert h<=im.height,(k,im.size)
    if k=='jiangpian':   # 貼紙寫「老薑薑片」，目錄品名是薑片，拿旁邊的牛皮紙蓋掉
        a=im.split()[3]; src=im.crop((150,30,224,72)).transpose(Image.FLIP_LEFT_RIGHT).convert('RGB'); m=Image.new('L',src.size,0); m.paste(255,(4,4,70,38)); im.paste(src,(238,30),m.filter(ImageFilter.GaussianBlur(2.5))); im.putalpha(a)
        A=np.array(im); g=A[...,:3].astype(int); yy,xx=np.mgrid[0:A.shape[0],0:A.shape[1]]; bad=(yy>A.shape[0]*.93)&(xx>A.shape[1]*.70)&((g.max(2)-g.min(2)<62)&(g.max(2)>120)); bad=np.array(Image.fromarray((bad*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))>0; A[...,3][bad]=0; im=Image.fromarray(A)   # 右下角去背殘留的白角
    if k=='qmei':        # 罐蓋右邊黏著一片葉子
        A=np.array(im); yy,xx=np.mgrid[0:A.shape[0],0:A.shape[1]]; g=A[...,:3].astype(int); grn=(g[...,1]-g[...,2]>28)&(yy<112)&(xx>505)
        A[...,3][(xx>528)&(yy<130)]=0; A[...,3][(yy>98)&(yy<140)&(xx>512)]=0; A[...,3][grn]=0; im=Image.fromarray(A); a=im.split()[3].filter(ImageFilter.MedianFilter(5)); im.putalpha(a)
    if k=='zisumeizhi':  # 瓶身右緣去背時破了一個洞，補回瓶子的深褐色
        A=np.array(im); W_,H_=im.size; q=A[int(H_*.74):int(H_*.86),int(W_*.41):int(W_*.47)]; q[q[...,3]<250]=(48,25,17,255); im=Image.fromarray(A)
    im=scrub(im,k)
    if k=='baixiang':    # 袋上品名印成「百杳の心」，換成目錄的字
        a=im.split()[3]; f=ImageFont.truetype(R+'fonts-src/ChironGoRoundTC.ttf',22*4); f.set_variation_by_axes([800]); L=Image.new('L',(im.width*4,im.height*4),0); ImageDraw.Draw(L).text((151*4,174*4),'百香の心',font=f,fill=235,anchor='mm'); L=L.resize(im.size,Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6)); im.paste((44,36,24),(0,0),L); im.putalpha(a)
    if k in CUT: im=poly(im,CUT[k])
    im=edge(im,2.0 if k in('zisumei','mimei') else 1.2 if k=='cuimei' else 0); w=round(im.width*h/im.height); out=shrink(im,w,h)
    if k=='jiangpian':   # 袋底缺角切齊
        out=poly(out,[(w*x,h*y) for x,y in((.66,1.01),(.70,.990),(.880,.938),(.99,.915),(1.02,.915),(1.02,1.02))])
    out.save(f'{O}/{k}.webp',quality=92,method=6)
    if k=='jiangpian':   # 提繩單獨一層，筷子要從繩子後面穿過去
        A=np.array(out).astype(int); r,g,b=A[...,0],A[...,1],A[...,2]; m=((g-r>4)&(g<150)&(r<110)).astype('uint8')*255
        m=Image.fromarray(m); yy,xx=np.mgrid[0:h,0:w]; keep=(yy>h*.13)&(yy<h*.71)&(xx>w*.17)&(xx<w*.75)&~((yy<h*.31)&(xx>w*.325)&(xx<w*.62)); m=Image.fromarray(np.array(m)*keep.astype('uint8')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.7))
        o=out.copy(); o.putalpha(Image.fromarray(np.minimum(np.array(m),np.array(out)[...,3]))); o.save(f'{O}/rope.webp',quality=92)
        # 目錄照片裡袋子前面那堆薑片，另外切出來放在袋子前面，比例跟袋子一樣
        ph=Image.open(R+'catalog/photos/jiangpian.jpg').convert('RGB').crop((590,1236,790,1356)); G=[(601,1293),(612,1284),(627,1278),(640,1279),(648,1279),(647,1270),(652,1262),(660,1258),(678,1259),(688,1264),(698,1259),(708,1256),(714,1248),(720,1246),(730,1248),(736,1251),(746,1256),(745,1261),(740,1262),(741,1272),(746,1274),(744,1277),(739,1279),(736,1283),(742,1281),(755,1283),(768,1286),(775,1286),(774,1293),(776,1302),(777,1309),(773,1313),(762,1307),(750,1307),(745,1310),(747,1318),(749,1330),(747,1338),(741,1343),(730,1346),(718,1344),(708,1340),(700,1332),(692,1330),(684,1321),(681,1315),(665,1322),(650,1327),(635,1333),(625,1334),(619,1330),(616,1322),(619,1312),(625,1304),(615,1305),(610,1299)]
        m=Image.new('L',(800,480),0); ImageDraw.Draw(m).polygon([((x-590)*4,(y-1236)*4) for x,y in G],fill=255); ph.putalpha(m.filter(ImageFilter.GaussianBlur(3)).resize((200,120),Image.LANCZOS)); ph=edge(ph,0); ph=ph.crop(ph.getbbox()); q=h/553; ph=shrink(ph,round(ph.width*q),round(ph.height*q)); ph.save(f'{O}/ginger.webp',quality=94); print('ginger',ph.size)
rng=np.random.default_rng(11)
for k in('phone','handset','hat'):
    im=Image.open(f'{sys.argv[1]}/{k}.png'); im=im.crop(im.getbbox())
    if k=='hat':         # 太乾淨會像圖庫素材：加竹葉的深淺、舊漬和細顆粒
        A=np.array(im).astype(np.float32); hh,ww=A.shape[:2]; f=np.ones((hh,ww),np.float32)
        for s,g in((5,.035),(22,.035),(70,.05)): z=np.array(Image.fromarray(rng.normal(0,1,(hh//s+2,ww//s+2)).astype(np.float32)).resize((ww,hh),Image.BICUBIC)); f+=g*z
        y=np.linspace(0,1,hh)[:,None]; f*=1.03-.17*y**2; f+=rng.normal(0,.05,(hh,ww)); A[...,:3]=np.clip(A[...,:3]*f[...,None]*np.array([.97,.93,.86],np.float32),0,255); im=Image.fromarray(A.astype('uint8'),'RGBA')
    im.save(f'{O}/{k}.webp',quality=93,method=6); print(k,im.size)
# 梅子：原圖蒂頭那一段是平的，像被裁掉一刀，把上緣拱起來
def dome(im):
    im=im.crop(im.getbbox()); w,h=im.size; A=np.array(im).astype(np.float32); pad=round(h*.07); o=np.zeros((h+pad,w,4),np.float32); top=(A[...,3]>128).argmax(0).astype(float); has=(A[...,3]>128).any(0)
    cx=w/2
    mid=h*.46
    for i in range(w):
        if not has[i]: continue
        q=abs(i-cx)/(w*.33); t0=top[i]+pad-(h*.036*np.cos(q*np.pi/2)**2 if q<1 else 0)
        yy=np.arange(h+pad); s=np.where(yy<mid+pad,top[i]+(yy-t0)*(mid-top[i])/(mid+pad-t0),yy-pad); s=np.clip(s,0,h-1.001); j=s.astype(int); fr=(s-j)[:,None]; col=A[j,i]*(1-fr)+A[np.minimum(j+1,h-1),i]*fr; col[yy<t0-1]=0; o[:,i]=col
    return Image.fromarray(np.clip(o,0,255).astype('uint8'),'RGBA')
leaf=Image.open(R+'video/assets/leaf.webp').convert('RGBA'); leaf=leaf.crop(leaf.getbbox())
for i in(1,2,3,4):
    im=dome(Image.open(R+f'video/assets/plum-{i}.webp').convert('RGBA')); s=300; im=im.resize((s,round(im.height*s/im.width)),Image.LANCZOS)
    C=Image.new('RGBA',(460,460),(0,0,0,0)); C.alpha_composite(im,(80,120))
    if i in(2,4):        # 帶蒂帶葉的兩顆，一看就是梅子不是桃子
        S4=4; L=Image.new('RGBA',(460*S4,460*S4),(0,0,0,0)); d=ImageDraw.Draw(L); p=[(232,146),(230,124),(238,104),(250,88)]
        for a,b in zip(p,p[1:]): d.line([(a[0]*S4,a[1]*S4),(b[0]*S4,b[1]*S4)],fill=(82,64,46,255),width=9*S4)
        for a in p: d.ellipse([(a[0]-4.5)*S4,(a[1]-4.5)*S4,(a[0]+4.5)*S4,(a[1]+4.5)*S4],fill=(82,64,46,255))
        L=L.resize((460,460),Image.LANCZOS); lf=leaf.resize((190,round(leaf.height*190/leaf.width)),Image.LANCZOS); bx=Image.new('RGBA',(400,400),(0,0,0,0)); bx.alpha_composite(lf,(200,200-lf.height//2)); r=bx.rotate(28 if i==2 else 16,Image.BICUBIC)
        sh=Image.new('RGBA',(460,460),(0,0,0,0)); sm=Image.new('L',(460,460),0); sm.paste(r.split()[3],(238-200+4,106-200+16)); sm=sm.filter(ImageFilter.GaussianBlur(7)); a0=np.array(C.split()[3]); sm=np.minimum(np.array(sm)*.5,a0*.5).astype('uint8'); sh.putalpha(Image.fromarray(sm)); C.alpha_composite(sh); C.alpha_composite(L); C.paste(r,(238-200,106-200),r)
    C.save(f'{O}/plum{i}.webp',quality=92)
