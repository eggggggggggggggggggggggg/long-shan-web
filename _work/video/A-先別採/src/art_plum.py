"""畫四種熟度的梅子（同一顆、同一個光，只換熟度）。用法: python art_plum.py <輸出資料夾>
真的 3D 曲面（蒂窩、果縫、輕微不圓），再算絨毛、皮孔、斑點。亂數種子固定。"""
import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter as G, map_coordinates
from scipy.spatial import cKDTree
O=sys.argv[1]; N=1240; R0=N*.4766
f32=np.float32
def norm(v): v=np.array(v,f32); return v/np.linalg.norm(v)
POLE=norm((.07,-.885,.46))                       # 蒂頭朝上，往鏡頭倒一點
E1=norm(np.cross(POLE,(0,0,1))); E2=np.cross(POLE,E1)
if E2[2]<0: E2=-E2                               # E2 朝鏡頭那面
# 3D 雜訊
def vol(s,seed,n=64):
    r=np.random.default_rng(seed).normal(size=(n,n,n)).astype(f32); r=G(r,s,mode='wrap'); return r/r.std()
V=[vol(2.0,11),vol(1.6,12),vol(1.3,13)]
def noise(p,fr,k):
    n=64; q=[(p[i]*fr+3.1*k+i*1.7)*n/8 for i in range(3)]
    return map_coordinates(V[k],q,order=1,mode='grid-wrap')
PH0=-.62
def radius(d):
    c=np.clip(d[0]*POLE[0]+d[1]*POLE[1]+d[2]*POLE[2],-1,1); th=np.arccos(c)
    ph=np.arctan2(d[0]*E1[0]+d[1]*E1[1]+d[2]*E1[2],d[0]*E2[0]+d[1]*E2[1]+d[2]*E2[2])
    dp=np.angle(np.exp(1j*(ph-PH0-.20*np.sin(th*1.05)+.10*np.sin(th*2.2)))).astype(f32); s=np.sin(th)
    fade=np.clip(1.10-th/2.05,0,1)**1.2*np.clip(th/.16,0,1)
    gr=np.exp(-(dp*s/.050)**2)*.013+np.exp(-(dp*s/.20)**2)*.026
    r=1-.078*np.exp(-(th/.17)**2)-gr*fade+.018*np.cos(2*th)+.016*np.cos(ph*2+.5)*s+.010*np.cos(ph*3-1.2)*s
    return r.astype(f32),th,dp
def g(p):
    m=np.sqrt(p[0]**2+p[1]**2+p[2]**2)+1e-6; r,_,_=radius((p[0]/m,p[1]/m,p[2]/m)); return m-r
yy,xx=np.mgrid[0:N,0:N].astype(f32); x=(xx-N/2+.5)/R0; y=(yy-N/2+.5)/R0
zs=np.linspace(1.06,-.12,46).astype(f32); hit=np.zeros((N,N),bool); hi=np.full((N,N),1.06,f32); lo=np.full((N,N),-.12,f32); mn=np.full((N,N),9,f32); prev=1.06
cand=x*x+y*y<1.12
X,Y=x[cand],y[cand]; h=np.zeros(X.shape,bool); H=np.full(X.shape,1.06,f32); L_=np.full(X.shape,-.12,f32); M=np.full(X.shape,9,f32)
for z in zs:
    v=g((X,Y,np.full(X.shape,z,f32))); M=np.minimum(M,v); new=(~h)&(v<0); L_[new]=z; H[new]=prev; h|=new; prev=z
for _ in range(12):
    m=(H+L_)/2; v=g((X,Y,m)); a=v<0; L_=np.where(a,m,L_); H=np.where(a,H,m)
Z=np.where(h,L_,0); P=(X,Y,Z)
e=.0016; n=np.stack([g((X+e,Y,Z))-g((X-e,Y,Z)),g((X,Y+e,Z))-g((X,Y-e,Z)),g((X,Y,Z+e))-g((X,Y,Z-e))]); n/=np.sqrt((n**2).sum(0))+1e-9
mm=np.sqrt(X*X+Y*Y+Z*Z)+1e-6; _,TH,DP=radius((X/mm,Y/mm,Z/mm)); D=(X/mm,Y/mm,Z/mm)
alpha=np.clip(-M*R0*.9+.6,0,1); alpha=np.where(h,np.maximum(alpha,0),alpha*.0)
# 表面極細的起伏，讓光不會太滑
b1=noise(D,9,2); b2=noise(D,3,1)
rg=np.random.default_rng(77); fz1=G(rg.normal(size=(N,N)).astype(f32),.8); fz1/=fz1.std(); fz2=G(rg.normal(size=(N,N)).astype(f32),(2.4,1.0)); fz2/=fz2.std()
F1,F2=fz1[cand],fz2[cand]
nb=n.copy(); nb[0]+=.018*F1+.02*b1; nb[1]+=.018*F2+.02*b2; nb/=np.sqrt((nb**2).sum(0))
Lk=norm((-.56,-.60,.58)); dk=nb[0]*Lk[0]+nb[1]*Lk[1]+nb[2]*Lk[2]
dif=np.clip((dk+.22)/1.22,0,1)**1.25
ao=(1-.50*np.exp(-(TH/.12)**2))*(1-.20*np.exp(-(DP*np.sin(TH)/.030)**2)*np.clip(1.05-TH/2.2,0,1)*np.clip(TH/.1,0,1))
sky=np.clip(.5-.5*nb[1],0,1); bou=np.clip(nb[1],0,1)**1.5
nz=np.clip(n[2],0,1)
# 皮孔（淺色小點）和少數褐斑，灑在球面上
def sphere_pts(k,seed):
    r=np.random.default_rng(seed); v=r.normal(size=(k,3)); return v/np.linalg.norm(v,axis=1)[:,None], r
pts,r=sphere_pts(1500,21); rad=r.uniform(.0032,.0068,1500); tr=cKDTree(pts); dd,ii=tr.query(np.stack(D,1)); lent=np.exp(-(dd/rad[ii])**2)*r.uniform(.35,1,1500)[ii]
pts,r=sphere_pts(70,22); rad=r.uniform(.0035,.0075,70); tr=cKDTree(pts); dd,ii=tr.query(np.stack(D,1)); wob=1+.35*b1; rus=np.clip(1.4-dd*wob/rad[ii],0,1)*r.uniform(.2,.6,70)[ii]
mot=.5*noise(D,.9,0)+.33*noise(D,2.6,1)+.17*noise(D,7,2)
sun=np.clip(-.62*D[0]-.38*D[1]+.42*D[2],-1,1)       # 曬得到的那一面
def col(c): return np.array(c,f32)/255
def lerp(a,b,t): return a[:,None]*(1-t)+b[:,None]*t if a.ndim==1 else a*(1-t)+b[:,None]*t
ST={1:dict(a=(66,108,40),b=(130,170,72),sat=0,pole=(66,104,40),pq=.35,bl=0),
    2:dict(a=(96,146,42),b=(166,204,84),sat=0,pole=(96,140,46),pq=.35,bl=0),
    3:dict(a=(146,168,54),b=(210,216,106),sat=0,pole=(118,152,52),pq=.75,bl=.08),
    4:dict(a=(226,192,84),b=(248,226,132),sat=0,pole=(150,168,66),pq=.90,bl=.32)}
for k,s in ST.items():
    t=np.clip(.46+.20*mot+.26*sun,0,1); c=lerp(col(s['a']),col(s['b']),t)
    q=s['pq']*np.clip(np.exp(-(TH/.55)**2)+{3:.42,4:.20}.get(k,0)*np.clip(-sun*1.1+.15+.25*mot,0,1),0,1); c=lerp(c,col(s['pole']),q)
    if s['bl']:   # 紅暈：曬到光的那面，一粒一粒的，不是整片橘
        bl=np.clip((sun-.36)*1.9+.22*mot,0,1)*np.clip(.74+.17*b1+.12*F2+.16*noise(D,4.5,0),0,1.2)*np.exp(-(((D[1]-.02)/.62)**2)); c=lerp(c,col((196,74,58) if k<4 else (190,58,66)),np.clip(bl*s['bl'],0,.6))
    c=c*(1+.17*lent)+col((236,238,180))[:,None]*lent*.06
    c=c*(1-rus)+col((112,82,44))[:,None]*rus
    c=c*(1+.022*F1+.018*F2)
    key=np.array([1.06,1.02,.90],f32)[:,None]; fill=np.array([.80,.92,.88] if k<4 else [.98,.94,.80],f32)[:,None]; warm=np.array([1.0,.93,.74],f32)[:,None]
    lit=key*dif*.92+fill*(.24+.19*sky)+warm*(bou*.24+.05)
    o=c*lit*ao
    sss=np.exp(-((dk-.0)/.34)**2)*(.30 if k<4 else .42); o=o*(1+sss*np.array([1.25,1.0,.25] if k<4 else [1.20,1.02,.35],f32)[:,None])      # 明暗交界透一點光
    hv=norm((-.30,-.36,.88)); sp=np.clip(nb[0]*hv[0]+nb[1]*hv[1]+nb[2]*hv[2],0,1)**12*.055*ao; o=o+sp*np.array([1,1,.9],f32)[:,None]
    vel=((1-nz)**1.75*(.17+.66*np.clip(dk+.25,0,1))+.045)*(1+.16*F2+.12*F1); vel=np.clip(vel,0,.62); o=o*(1-vel)+np.array([.86,.91,.74],f32)[:,None]*vel   # 絨毛邊
    im=np.zeros((N,N,4),f32)
    for i in range(3): im[...,i][cand]=np.clip(o[i],0,1)
    im[...,3][cand]=alpha
    A=im[...,3]; u=(im*255+.5).astype('uint8'); I=Image.fromarray(u,'RGBA')
    # 去背邊的顏色往外補，縮小時不會有黑邊
    rgb=im[...,:3]*A[...,None]; bl=np.stack([G(rgb[...,i],3) for i in range(3)],-1)/(G(A,3)[...,None]+1e-4); m=(A>.98)[...,None]; rgb=np.where(m,im[...,:3],np.clip(bl,0,1))
    I=Image.fromarray((np.dstack([rgb,A])*255+.5).astype('uint8'),'RGBA'); I.save(f'{O}/plum-{k}.webp',quality=93,alpha_quality=100,method=6)
    I.resize((640,640),Image.LANCZOS).save(f'{O}/plum-{k}-s.webp',quality=94,alpha_quality=100,method=6); print(k,I.getbbox())
