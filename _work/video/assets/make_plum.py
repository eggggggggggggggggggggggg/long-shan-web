import numpy as np, sys
from PIL import Image, ImageFilter, ImageDraw
from scipy.ndimage import gaussian_filter as G
from scipy.spatial import cKDTree
O=sys.argv[1]
def nz(n,s,seed):
    r=np.random.default_rng(seed).normal(size=(n,n)); r=G(r,s,mode='wrap'); return r/r.std()
def plum(n,alb,alb2,blush,kb,gtop,seed=5):
    y,x=np.mgrid[0:n,0:n].astype(float); c=n/2; R=n*.485
    x=(x-c)/R; y=(y-c)/R
    # 略扁、左右不完全對稱
    th=np.arctan2(y,x); rr=np.sqrt(x*x+y*y)/(1-.018*np.cos(2*th)+.010*np.sin(3*th+.6)-.03*np.exp(-((th+np.pi/2)/.22)**2))
    z=np.sqrt(np.clip(1-rr**2,0,1)); ins=rr<1
    # 果縫：從蒂窩往下彎的一條淺溝
    f=.10+.34*np.sin(np.clip((y+.86)/1.8,0,1)*np.pi)
    w=.055+.03*(y+1); fade=np.clip(1-(y+.9)/1.75,0,1)
    d=(x-f); g=np.exp(-(d/w)**2)*fade
    dim=np.exp(-(((x-.08)/.20)**2+((y+.93)/.13)**2))   # 蒂窩
    H=-.030*g-.15*dim
    gy,gx=np.gradient(H,1/R)
    nx,ny,nn=x-gx*z,y-gy*z,z+.02; m=np.sqrt(nx*nx+ny*ny+nn*nn)
    L=np.array([-.52,-.60,.61]); dif=(nx*L[0]+ny*L[1]+nn*L[2])/m
    lit=np.clip(dif*.70+.30,0,1)**1.25
    lit=lit*(1-.35*dim)*(1-.05*g)
    bounce=np.clip(ny/m,0,1)**2*.16   # 桌面反光
    k=n/1240
    mott=nz(n,70*k,seed)*.5+nz(n,24*k,seed+1)*.3+nz(n,7*k,seed+2)*.2
    A=np.array(alb,float)/255; B=np.array(alb2,float)/255
    t=np.clip(.45+.22*mott+.30*(lit-.5)-.25*gtop*np.exp(-((y+.95)/.55)**2),0,1)[...,None]
    c=A*(1-t)+B*t
    if gtop>0:
        q=(gtop*np.exp(-((y+1.0)/.33)**2)*np.clip(.8+.25*mott,0,1))[...,None]; c=c*(1-q)+np.array([.50,.60,.24])*q
    if kb>0:
        q=(kb*np.clip(dif+.15,0,1)**1.5*np.clip(.55+.35*nz(n,46*k,seed+4),0,1)*np.exp(-(((x+.45)/.55)**2+((y-.05)/.6)**2)))[...,None]
        c=c*(1-q)+np.array(blush)/255.*q
    c=c*(.30+.92*lit[...,None])+c*bounce[...,None]
    # 絨毛：邊緣偏白、偏灰，加極細顆粒
    fz=((1-z)**2.6)*(.35+.55*np.clip(lit+.15,0,1)); fz=fz*(1+.05*nz(n,1.6*k,seed+6)); fz=np.clip(fz,0,.62)[...,None]
    c=c*(1-fz)+np.array([.93,.95,.84])*fz
    sp=np.clip((dif-.80)/.20,0,1)[...,None]**1.4*.26; c=c*(1-sp)+np.array([1,.99,.88])*sp
    c=c*(1+.014*nz(n,max(.6,1.1*k),seed+7)[...,None])
    r=np.random.default_rng(seed+9); S=np.zeros((n,n))
    for _ in range(46):
        a=r.uniform(0,2*np.pi); q=np.sqrt(r.uniform(0,.86)); px,py=c0(q*np.cos(a)),q*np.sin(a); s=r.uniform(.004,.011)
        S=np.maximum(S,np.exp(-((x-px)**2+(y-py)**2)/s**2)*r.uniform(.15,.5))
    c=c*(1-S[...,None])+np.array([.40,.32,.14])*S[...,None]
    al=np.clip((1-rr)*R/2.2,0,1)
    return Image.fromarray((np.dstack([np.clip(c,0,1),al])*255).astype('uint8'),'RGBA')
c0=lambda v:v
P=[('p1',(70,112,40),(134,170,66),(0,0,0),0,0),('p2',(98,140,46),(164,194,82),(0,0,0),0,0),
   ('p3',(150,164,58),(206,208,104),(214,140,80),.25,.25),('p4',(214,164,54),(248,214,112),(214,108,66),.62,.75)]
for nme,a,b,bl,kb,gt in P: plum(1240,a,b,bl,kb,gt).save(f'{O}/{nme}.png')
def branch(W,H,pts,r0,r1,seed,name):
    p=np.array(pts,float); t=np.linspace(0,1,len(p)); tt=np.linspace(0,1,1600)
    from scipy.interpolate import CubicSpline
    X=CubicSpline(t,p[:,0])(tt); Y=CubicSpline(t,p[:,1])(tt)
    rad=r0+(r1-r0)*tt+ (r0*.16)*sum(np.exp(-((tt-q)/.012)**2) for q in(.13,.34,.525,.71,.88))
    tr=cKDTree(np.c_[X,Y]); yy,xx=np.mgrid[0:H,0:W]; d,i=tr.query(np.c_[xx.ravel(),yy.ravel()]); d=d.reshape(H,W); i=i.reshape(H,W)
    tx=np.gradient(X)[i]; ty=np.gradient(Y)[i]; m=np.hypot(tx,ty); s=((xx-X[i])*-ty+(yy-Y[i])*tx)/m
    R=rad[i]; u=s/R; ins=np.clip(R-d+.5,0,1); zz=np.sqrt(np.clip(1-u*u,0,1))
    r=np.random.default_rng(seed); n1=r.normal(size=(400,1600)); n1=G(n1,(2.2,16));n1/=n1.std(); n2=G(r.normal(size=(400,1600)),(9,1.6)); n2/=n2.std()
    v=np.clip(((u+1)/2*399),0,399).astype(int); bark=n1[v,i]*.5+np.clip(n2[v,i]-1.1,0,3)*.6
    lit=np.clip(-u*.62+zz*.55,0,1)
    c=np.array([.31,.25,.19])*(.42+1.05*lit[...,None])*(1+.13*bark[...,None])
    mo=np.clip(-u-.2,0,1)[...,None]*.18; c=c*(1-mo)+np.array([.62,.66,.52])*mo
    Image.fromarray((np.dstack([np.clip(c,0,1),ins])*255).astype('uint8'),'RGBA').save(f'{O}/{name}.png')
branch(1300,360,[(-40,150),(180,178),(420,196),(690,186),(960,150),(1340,86)],21,9,3,'br')
branch(1300,460,[(-60,250),(200,238),(480,252),(760,220),(1040,150),(1360,60)],62,44,4,'brbig')
def leaf(n,seed,name,ca,cb):
    im=np.zeros((n,n,4)); y,x=np.mgrid[0:n,0:n].astype(float); u=x/n; 
    mid=.5+.05*np.sin(u*np.pi); prof=.20*np.sin(np.pi*np.clip(u,0,1)**.82)**.9*(1-u*.12)
    saw=1+.035*(2*((u*34)%1)-1); s=(y/n-mid)/np.maximum(prof*saw,1e-4); a=np.clip((1-abs(s))*prof*n/1.2,0,1)*(u>.02)*(u<.985)
    vein=np.exp(-((((u*9-abs(s)*1.5)%1)-.5)/.06)**2)*.22; rib=np.exp(-(s*prof*n/ (n*.006))**2)
    lit=np.where(s<0,.95,.66)+.12*np.sin(u*3+1)
    c=np.array(ca)/255.*lit[...,None]; c=c*(1-vein[...,None])+np.array(cb)/255.*vein[...,None]*lit[...,None]
    c=c*(1-.7*rib[...,None])+np.array(cb)/255.*.7*rib[...,None]
    c*=1+.03*G(np.random.default_rng(seed).normal(size=(n,n)),2)[...,None]*6
    Image.fromarray((np.dstack([np.clip(c,0,1),a])*255).astype('uint8'),'RGBA').save(f'{O}/{name}.png')
leaf(520,1,'leaf',(92,128,52),(178,198,120))
s=Image.new('RGB',(1640,800),(226,232,212))
for i in range(4):
    q=Image.open(f'{O}/p{i+1}.png').resize((400,400),Image.LANCZOS); s.paste(q,(i*410,10),q)
q=Image.open(f'{O}/br.png'); s.paste(q,(0,420),q); q=Image.open(f'{O}/leaf.png').resize((300,300),Image.LANCZOS); s.paste(q,(1320,440),q); s.save(f'{O}/parts.png')
