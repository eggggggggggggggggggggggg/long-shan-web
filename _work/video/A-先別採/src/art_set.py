"""牆面紋理、桌面、葉影、葉子的影子。用法: python art_set.py <輸出資料夾>（要先跑 art_wood.py）"""
import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter as G, map_coordinates
O=sys.argv[1]; R=np.random.default_rng
def nz(sh,s,seed,mode='wrap'):
    r=G(R(seed).normal(size=sh),s,mode=mode); return r/r.std()
# 牆：批土牆很淡的抹痕，順便打散漸層的色帶
n=768; t=128+2.0*nz((n,n),(22,60),1)+1.5*nz((n,n),(60,22),2)+1.2*nz((n,n),(1.2,5),3)+1.9*nz((n,n),.7,4)+1.2*nz((n,n),7,5)
Image.fromarray(np.clip(t,0,255).astype('uint8')).save(f'{O}/wall.png',optimize=True)
# 桌面：淺色木板，有透視，低對比，字放上去還是清楚
W,H=1080,1120; yy,xx=np.mgrid[0:H,0:W].astype(float); D=900/(yy+330); X=(xx-540)*D*1.0; Dp=D*900     # 深度、橫向
def tex(nx,ny,s,seed,fx,fy,ox=0):
    a=nz((ny,nx),s,seed); return map_coordinates(a,[(Dp*fy)%ny,(X*fx+4000+ox)%nx],order=1,mode='grid-wrap')
edges=np.array([-1e9,560,830,1170,1600,2150,2700,1e9]); pl=np.searchsorted(edges,Dp)
sh=R(5).normal(size=10)*.9; off=(R(6).uniform(0,900,10))
g=np.zeros((H,W))
g+=1.5*tex(2048,512,(1.5,120),11,.9,.42,off[pl])+1.1*tex(2048,512,(.8,46),12,1.1,.5,off[pl])
wav=tex(2048,512,(26,200),13,.8,.3,off[pl]); ring=np.sin((Dp*.115+wav*5.0+off[pl])*1.0); g+=1.3*ring*np.clip(.6+.5*tex(2048,512,(20,150),14,.8,.3),0,1.3)
near=np.clip((yy+120)/700,.35,1); g*=near
base=np.array([[238,231,211],[249,244,231]],float); k=np.clip(yy/900,0,1)[...,None]**.7; c=base[0]*(1-k)+base[1]*k
c=c+g[...,None]*np.array([1.7,2.0,2.5])+sh[pl][...,None]*np.array([1.2,1.5,2.0])
dmin=np.min([np.abs(Dp-e) for e in edges[1:-1]],axis=0)/(Dp/ (yy+330)); seam=np.exp(-(dmin/1.1)**2)*.20+np.exp(-(dmin/5)**2)*.05; c=c*(1-seam[...,None]*np.array([.8,1,1.25])*near[...,None])
c+=R(9).normal(size=(H,W,1))*1.3
hl=np.exp(-(yy/2.4)**2)[...,None]*.35; c=c*(1-hl)+np.array([255,252,242])*hl
Image.fromarray(np.clip(c,0,255).astype('uint8')).save(f'{O}/table.webp',quality=90,method=6)
# 葉影：一叢看不到的樹葉擋在光前面。兩張，遠近模糊不同
lf=[Image.open(f'{O}/leaf-{q}.webp').getchannel('A') for q in 'abc']
def foliage(name,size,seed,twigs,L,blur):
    r=R(seed); S=Image.new('L',(size,size),0)
    from PIL import ImageDraw, ImageChops
    for (x0,y0,a0,ln,cv) in twigs:
        m=max(5,int(ln/(L*.42))); px,py=x0,y0; a=a0; d=ImageDraw.Draw(S)
        for j in range(m*4):
            nx=px+np.cos(a)*ln/(m*4); ny=py+np.sin(a)*ln/(m*4); d.line([px,py,nx,ny],fill=230,width=max(2,int(size*.0065*(1-j/(m*5))))); px,py=nx,ny; a+=cv/(m*4)
            if j%4==2 or (j%4==0 and j>2):
                sd=1 if (j//2)%2 else -1; q=lf[r.integers(3)]; l=L*r.uniform(.7,1.12); fl=r.uniform(.55,1.0); q=q.resize((int(l),max(4,int(l*.62*fl))),Image.LANCZOS)
                c=Image.new('L',(int(l*2.1),int(l*2.1)),0); c.paste(q,(int(l*1.05),int(l*1.05-q.height*.5))); an=a+sd*r.uniform(.5,1.05); c=c.rotate(-np.degrees(an),Image.BICUBIC)
                bx,by=int(px-l*1.05),int(py-l*1.05); t=Image.new('L',S.size,0); t.paste(c,(bx,by)); S=ImageChops.lighter(S,t); d=ImageDraw.Draw(S)
    a=np.asarray(S,float); a=.55*G(a,blur)+.45*G(a,blur*2.6); fe=lambda v:np.clip(v/90,0,1)**1.5; i=np.arange(size); a=a*fe(size-1-i)[:,None]*(fe(i) if name=='fol-a' else fe(size-1-i))[None]; im=Image.new('RGBA',(size,size),(84,98,58,0)); im.putalpha(Image.fromarray(np.clip(a,0,255).astype('uint8'))); im.save(f'{O}/{name}.webp',quality=70,alpha_quality=88,method=6); return im
foliage('fol-a',900,3,[(930,40,2.75,900,.55),(900,330,2.55,620,-.5),(640,-40,2.0,560,.5),(960,640,2.9,420,.4),(360,-60,1.4,420,.6)],190,7)
foliage('fol-b',900,8,[(-30,120,.35,880,.5),(300,-50,1.1,700,-.45),(-40,520,.1,560,.6),(760,-40,1.9,420,-.5)],170,8)
# 單片葉子、枝條的影子
for q in 'abc':
    im=Image.open(f'{O}/leaf-{q}.webp').getchannel('A').resize((300,186)); c=np.zeros((286,400)); c[50:236,50:350]=np.asarray(im,float)
    for nm,b in (('',9),('h',5)):
        o=Image.new('RGBA',(400,286),(70,84,58,0)); o.putalpha(Image.fromarray(np.clip(G(c,b),0,255).astype('uint8'))); o.save(f'{O}/leaf-{q}-s{nm}.webp',quality=70,alpha_quality=90)
im=Image.open(f'{O}/branch-s.webp').getchannel('A').resize((1200,160)); c=np.pad(np.asarray(im,float),((40,40),(0,0))); o=Image.new('RGBA',(1200,240),(70,84,58,0)); o.putalpha(Image.fromarray(np.clip(G(c,(8,8),mode='nearest'),0,255).astype('uint8'))); o.save(f'{O}/branch-sh.webp',quality=70,alpha_quality=90)
a=np.zeros((400,300)); a[60:400,50:240]=1; a=G(a,16); o=Image.new('RGBA',(300,400),(92,72,26,0)); o.putalpha(Image.fromarray((a*255).astype('uint8'))); o.save(f'{O}/soft.webp',quality=70,alpha_quality=92)
