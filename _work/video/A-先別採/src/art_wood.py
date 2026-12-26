"""畫主枝、小枝、葉子。用法: python art_wood.py <輸出資料夾>"""
import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter as G
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
O=sys.argv[1]; S=4.214
def nz(shape,s,seed):
    r=G(np.random.default_rng(seed).normal(size=shape),s); return r/r.std()
def edge_fill(rgb,A,k=3):
    p=rgb*A[...,None]; b=np.stack([G(p[...,i],k) for i in range(3)],-1)/(G(A,k)[...,None]+1e-4); return np.where((A>.98)[...,None],rgb,np.clip(b,0,1))
def wood(name,pts,radf,box,scale,seed,base,dark,lichen,nodes,q=88,ck=1.):
    x0,y0,x1,y1=box; W=round((x1-x0)*scale); H=round((y1-y0)*scale)
    p=np.array(pts,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(0,d[-1],3000)
    X=CubicSpline(d,p[:,0])(t); Y=CubicSpline(d,p[:,1])(t); tx=np.gradient(X); ty=np.gradient(Y); m=np.hypot(tx,ty); tx/=m; ty/=m
    rad=radf(t/d[-1]); wob=nz((3000,),40,seed)*.05+nz((3000,),14,seed+1)*.03; rad=rad*(1+wob)
    for q0,a,w in nodes: rad=rad*(1+a*np.exp(-((t/d[-1]-q0)/w)**2))
    yy,xx=np.mgrid[0:H,0:W]; wx=(xx+.5)/scale+x0; wy=(yy+.5)/scale+y0
    dist,i=cKDTree(np.c_[X,Y]).query(np.c_[wx.ravel(),wy.ravel()]); dist=dist.reshape(H,W); i=i.reshape(H,W)
    s=(wx-X[i])*-ty[i]+(wy-Y[i])*tx[i]; R=rad[i]; u=np.clip(s/R,-1.2,1.2)
    al=t[i]; nL=int(d[-1]*scale); nR=460; hv=np.arcsin(np.clip(u,-1,1))/np.pi+.5      # 樹皮貼圖繞著圓柱
    iv=np.clip(hv*(nR-1),0,nR-1).astype(int); il=np.clip(al/d[-1]*(nL-1),0,nL-1).astype(int)
    k=scale/4.214
    long=nz((nR,nL),(5,60*k),seed+2); plate=nz((nR,nL),(16,26*k),seed+3); fine=nz((nR,nL),(1.6,3*k),seed+4)
    lent=np.clip(nz((nR,nL),(13,2.0*k),seed+5)-1.55,0,2.0)                                # 橫向皮孔
    crack=np.clip(np.abs(long)*-1+.16,0,.16)/.16                                              # 縱裂
    crack=crack*ck; ht=(.45+.55*ck)*(.45*plate+.25*long*ck+.18*fine+.8*lent-.9*crack)
    hy=np.gradient(G(ht,(1.2,1.2*k)),axis=0)*9; hx=np.gradient(G(ht,(1.2,1.2*k)),axis=1)*9*k
    hy,hx,ht,crack,lent,plate,fine=[a[iv,il] for a in (hy,hx,ht,crack,lent,plate,fine)]
    zz=np.sqrt(np.clip(1-u*u,0,1)); ns=u-hy*.35; nt=-hx*.35; nn=zz+.02
    nX=nt*tx[i]+ns*-ty[i]; nY=nt*ty[i]+ns*tx[i]; mm=np.sqrt(nX**2+nY**2+nn**2); nX/=mm; nY/=mm; nn/=mm
    L=np.array([-.50,-.66,.56]); dk=nX*L[0]+nY*L[1]+nn*L[2]; dif=np.clip((dk+.15)/1.15,0,1)**1.2; bou=np.clip(nY,0,1)**2
    b=np.array(base)/255; dk_=np.array(dark)/255; t0=np.clip(.55+.20*plate+.12*fine,0,1)[...,None]; c=dk_*(1-t0)+b*t0
    c=c*(1-.62*crack[...,None]); c=c*(1-.35*np.clip(lent,0,1)[...,None])+np.array([.62,.52,.40])*.35*np.clip(lent,0,1)[...,None]
    if lichen:
        li=np.clip(nz((nR,nL),(20,30*k),seed+8)-.95,0,1)*np.clip(1+.7*nz((nR,nL),(3,4*k),seed+9),0,1.3); li=np.clip(li[iv,il]*1.3,0,.75)[...,None]*lichen; c=c*(1-li)+np.array([.60,.65,.50])*li
    c=c*(np.array([1.10,1.04,.92])*dif[...,None]*1.25+np.array([.72,.84,.84])*.26*np.clip(.6-.5*nY,0,1)[...,None]+np.array([1,.9,.66])*bou[...,None]*.16)
    A=np.clip((R-dist)*scale+.5,0,1); c=edge_fill(np.clip(c,0,1),A,2.5)
    im=Image.fromarray((np.dstack([c,A])*255+.5).astype('uint8'),'RGBA'); im.save(f'{O}/{name}.webp',quality=q,alpha_quality=100,method=6); return im
# 主枝：左粗右細，節不等距
PTS=[(-90,190),(60,208),(190,223),(330,226),(470,214),(640,202),(800,176),(980,160),(1170,128)]
nodes=[(.075,.30,.007),(.16,.16,.02),(.245,.34,.006),(.40,.26,.007),(.47,.12,.02),(.575,.36,.006),(.70,.22,.008),(.83,.34,.006),(.93,.2,.008)]
im=wood('branch-l',PTS,lambda t:18-10.5*t**.9,(-60,96,1140,256),S,3,(128,108,88),(66,54,44),1,nodes,86)
im.resize((2400,320),Image.LANCZOS).save(f'{O}/branch-s.webp',quality=90,alpha_quality=100,method=6); print('branch',im.size)
# 小枝：直的，畫面上再沿曲線彎
im0=wood('twig',[(-4,12),(60,12.6),(120,11.6),(184,12)],lambda t:5.2-2.0*t,(0,0,180,24),S,31,(132,122,74),(92,82,50),0,[(.27,.34,.02),(.55,.30,.02),(.80,.32,.02),(.985,.45,.03)],92,.18); tw=np.asarray(im0).copy(); tw[...,3]=(tw[...,3]*np.clip(np.arange(tw.shape[1])/70,0,1)[None]).astype('uint8'); Image.fromarray(tw,'RGBA').save(f'{O}/twig.webp',quality=92,alpha_quality=100,method=6)
# 葉子：卵形、尾巴尖、細鋸齒，沿中肋對折一點
def leaf(name,n,seed,bend,fold,ca,cb,back=False):
    H=int(n*.62); yy,xx=np.mgrid[0:H,0:n].astype(float); u=(xx+.5)/n*1.04-.02
    U=[0,.03,.09,.18,.30,.42,.55,.68,.79,.87,.93,.97,1]; Wd=[0,.030,.088,.148,.190,.196,.170,.120,.068,.036,.017,.008,0]
    prof=np.interp(u,U,Wd); prof=G(prof,(0,n*.008))
    mid=.5*H/n+bend*(np.sin(np.pi*np.clip(u,0,1))**1.0-.35*u)
    v=((yy+.5)/n-mid); side=np.sign(v); w=np.abs(v)/np.maximum(prof,1e-5)
    r=np.random.default_rng(seed); ph=(u*46+.25*np.sin(u*17+side)+(side>0)*.4-w*.6)%1; tooth=(ph**1.4)*np.clip(prof*n/60,0,1)
    lim=1-.050*(1-tooth)-.022*np.sin(u*13+seed+side)-.012*np.sin(u*29+side*2); lim=lim*np.where(side>0,1.0,.94)
    A=np.clip((lim-w)*prof*n+.5,0,1)*(u>0)*(u<1)
    vk=9.5; cv=(u*vk-w**1.25*1.35+(side>0)*.45); fr=cv%1; dv=np.minimum(fr,1-fr); vein=np.exp(-(dv/.045)**2)*np.clip(1-w*.75,0,1)*np.clip(w*6,0,1)
    dv2=np.exp(-(dv/.16)**2); rib=np.exp(-(v*n/(n*.0042*(1.25-u*.9)+.8))**2)
    net=nz((H,n),n*.004,seed+2)
    ht=-fold*w*prof*n*.6-dv2*n*.0046*np.clip(1.1-w,0,1)+n*.010*np.sin(u*15+side*1.2+seed)*w**2+net*n*.00022+nz((H,n),n*.05,seed+3)*n*.006
    gy,gx=np.gradient(G(ht,n*.0022)); nn=1/np.sqrt(1+gx**2+gy**2); L=np.array([-.45,-.62,.64]); dk=(-gx*L[0]-gy*L[1]+L[2])*nn; dif=np.clip(dk,0,1.2)
    a=np.array(ca)/255; b=np.array(cb)/255; m=np.clip(.45+.22*nz((H,n),n*.04,seed+4)+.05*net+.25*(w-.5),0,1)[...,None]
    c=a*(1-m)+b*m; c=c*(1-.55*vein[...,None])+np.array([.74,.80,.50])*.55*vein[...,None]; c=c*(1-.8*rib[...,None])+np.array([.80,.82,.52])*.8*rib[...,None]
    c=c*(.34+.92*dif[...,None]); hv=np.array([-.24,-.33,.91]); sp=np.clip((-gx*hv[0]-gy*hv[1]+hv[2])*nn,0,1)**40*.13*(1-rib); c=c+sp[...,None]*np.array([.92,1,.92])
    edge=np.clip((w-(lim-.05))/.05,0,1)[...,None]; c=c*(1-.18*edge)+np.array([.55,.52,.25])*.18*edge
    pk=np.array([.50,.56,.26]); k=((u<.012)*1.0)[...,None]; c=c*(1-k)+pk*k
    c=edge_fill(np.clip(c,0,1),A,2.5); im=Image.fromarray((np.dstack([c,A])*255+.5).astype('uint8'),'RGBA'); im.save(f'{O}/{name}.webp',quality=90,alpha_quality=100,method=6); return im
a=leaf('leaf-a',900,1,.045,.32,(66,104,34),(118,156,62)); b=leaf('leaf-b',620,2,-.05,.22,(78,116,40),(134,168,72)); c=leaf('leaf-c',620,5,.075,.42,(58,96,34),(108,146,58)); print(a.size,b.size)
