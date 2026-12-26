"""用 numpy 光線行進畫三個道具：轉盤電話機身、話筒、斗笠。用法: python tools/make_props.py <輸出資料夾> [預覽=1]
同一組燈（左上柔光箱、右側長條燈、黃牆、米白檯面）給三樣用，跟商品照的光向一致。"""
import numpy as np, sys, time
from PIL import Image
O=sys.argv[1]; PREV=len(sys.argv)>2
f32=np.float32
def v(*a): return np.array(a,f32)
def norm(a): return a/np.sqrt((a*a).sum(-1,keepdims=True))
def smax(a,b,k): h=np.clip(.5+.5*(a-b)/k,0,1); return b+(a-b)*h+k*h*(1-h)
def smin(a,b,k): return -smax(-a,-b,k)
def ln(q): return np.sqrt((q*q).sum(-1))
def rcyl(r,h,R,H,rd): # 圓角圓柱
    dx=r-(R-rd); dy=abs(h)-(H-rd); return np.minimum(np.maximum(dx,dy),0)+np.sqrt(np.maximum(dx,0)**2+np.maximum(dy,0)**2)-rd
# ---------- 電話機身
FN=norm(v(0,np.sin(np.radians(50)),np.cos(np.radians(50)))); FP=v(0,3.0,10.4)
UU=v(1,0,0); VV=np.cross(FN,UU)
DC=FP+(-VV)*0+0; 
t=np.radians(50); DC=FP+v(0,np.cos(t),-np.sin(t))*5.6   # 轉盤中心在斜面上
def body(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; k=2.6
    c,s=np.cos(np.radians(9)),np.sin(np.radians(9))
    d=smax(np.maximum(-y,y-10.6+.0),abs(x)*c+y*s-10.4,k)
    d=smax(d,-z*c+y*s-8.6,k); d=smax(d,(p-FP)@FN,k); d=smax(d,z-11.0,1.5); d=smax(d,y-10.4,1.6)
    # 叉座
    q=np.stack([abs(x)-5.0,y-11.0,z+1.6],-1); b=np.maximum(abs(q)-v(.55,2.1,1.9),0); cr=ln(b)-.55
    # 叉座中間凹下去放話筒
    cr=np.maximum(cr,-(np.sqrt((y-14.2)**2+(z+1.4)**2)-1.75))
    return np.minimum(d,smin(d,cr,.7))
def dialparts(p):
    q=p-DC; h=q@FN; a=q@UU; b=q@VV; r=np.sqrt(a*a+b*b)
    plate=rcyl(r,h-.15,5.35,.45,.18)
    wheel=rcyl(r,h-1.05,4.95,.22,.16)
    hole=np.full(r.shape,9.,f32)
    for i in range(10):
        th=np.radians(62+i*29.5); hole=np.minimum(hole,np.sqrt((a-3.62*np.cos(th))**2+(b-3.62*np.sin(th))**2)-.80)
    wheel=smax(wheel,-hole,.16)
    cap=rcyl(r,h-1.25,1.75,.35,.2)
    th=np.radians(25); stop=ln(np.maximum(abs(np.stack([(a-4.9*np.cos(-th)),(b-4.9*np.sin(-th)),h-1.2],-1))-v(.55,.10,.10),0))-.16
    return plate,wheel,cap,stop
def phone(p):
    d=body(p); m=np.zeros(d.shape,np.int8)
    for i,e in enumerate(dialparts(p),1): m=np.where(e<d,i,m); d=np.minimum(d,e)
    foot=np.full(d.shape,9.,f32)
    return d*.92,m
# ---------- 話筒
def handset(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; ax=abs(x)
    yc=1.35-.030*x*x; r=1.38+.10*np.clip(ax-3,0,9)*.45
    flat=np.sqrt(((y-yc)*1.0)**2+(z*.90)**2)-r; h=smax(flat*.86,ax-8.4,1.2)
    # 聽筒：軸往下、略往內
    a=np.radians(16); qx=ax-8.4; qy=y+1.5
    u=qx*np.cos(a)+qy*np.sin(a); w=-qx*np.sin(a)+qy*np.cos(a); rr=np.sqrt(u*u+z*z)
    cup=rcyl(rr,w,2.75,1.35,.7); lip=rcyl(rr,w+1.45,3.25,.62,.42)
    d=smin(h,cup,1.7); groove=np.maximum(0,.0)
    d2=smin(d,lip,.22)
    # 線頭（左端）
    cord=np.maximum(np.sqrt((x+10.4)**2+z*z)-.42,abs(y+2.9)-1.2); d3=smin(d2,cord,.3)
    return d3*.88,np.zeros(d.shape,np.int8)
# ---------- 斗笠
def hat(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; r=np.sqrt(x*x+z*z)
    f=12.2*(1-np.clip(r/20.5,0,1)**.92)*1.0; f=np.where(r<1.6,f-(1.6-r)*.0,f)
    knob=np.sqrt((r/1.9)**2+((y-12.0)/.75)**2)-1; knob=knob*.6
    d=np.maximum((y-f)*.84,-(y-f+.42)*.84); d=np.maximum(d,r-20.5)
    rim=np.sqrt((r-20.5)**2+(y-.05)**2)-.42
    d=np.minimum(np.minimum(d,rim),knob); m=np.where(rim<=d+1e-4,1,0); m=np.where(knob<=d+1e-4,2,m)
    return d*.9,m.astype(np.int8)
KEY=norm(v(-.55,.72,.55)); STR=norm(v(.92,.25,.35))
def env(d):
    y=d[...,1]; wall=np.array([1.,.70,.14],f32)*.62; floor=np.array([1.,.93,.78],f32)*.55; top=np.array([1.,.86,.55],f32)*.40
    t=np.clip(y*2.2+.35,0,1)[...,None]; c=floor*(1-t)+wall*t; t=np.clip((y-.35)*1.6,0,1)[...,None]; c=c*(1-t)+top*t
    # 方形柔光箱：有明確邊界才像攝影棚
    a=norm(np.cross(v(0,1,0),KEY)); b=np.cross(KEY,a); k=d@KEY
    sx=(d@a)/np.maximum(k,.05); sy=(d@b)/np.maximum(k,.05)
    box=np.clip((.42-abs(sx))/.14,0,1)*np.clip((.55-abs(sy))/.14,0,1)*(k>.1)
    k2=d@STR; a2=norm(np.cross(v(0,1,0),STR)); sx=(d@a2)/np.maximum(k2,.05); st=np.clip((.13-abs(sx))/.05,0,1)*(k2>.1)*np.clip((.75-abs(y-.25))/.2,0,1)
    return c+(box[...,None]*np.array([1,.98,.94],f32)*7+st[...,None]*np.array([1,.95,.85],f32)*2.6)
def shade_mat(name,p,m,n):
    A=np.zeros(p.shape,f32); F0=np.full(m.shape,.045,f32); bump=None
    if name=='hat':
        r=np.sqrt(p[...,0]**2+p[...,2]**2); th=np.arctan2(p[...,2],p[...,0])
        seg=np.floor((th+np.pi)/(2*np.pi)*44); rng=np.random.default_rng(3); tone=rng.uniform(-1,1,64)[seg.astype(int)%64]
        fr=((th+np.pi)/(2*np.pi)*44)%1; edge=np.exp(-((fr-.02)/.045)**2)
        fib=np.sin(th*620+3*np.sin(r*.7))*.5+np.sin(th*377+1.3)*.5
        base=np.array([.50,.27,.085],f32); A[...]=base*(1+.13*tone+.05*fib-.33*edge)[...,None]
        ring=np.exp(-((((r-1.2)/2.05)%1-.5)/.055)**2); A*=(1-.62*ring)[...,None]
        for s in(1,-1):
            q=((th*s*14/ (2*np.pi)+r*.135)%1-.5)/.030; w=np.exp(-q*q)*np.clip((r-2)/3,0,1); A[...]=A*(1-.55*w[...,None])+np.array([.72,.46,.18],f32)*.55*w[...,None]
        A[m==1]=np.array([.24,.09,.03],f32); A[m==2]=np.array([.24,.09,.03],f32); F0[:]=.02
        return A,F0,.35
    if name=='handset': A[:]=.004; return A,F0*.95,1.
    A[:]=.004; F0[:]=.040; A[m==1]=np.array([.93,.84,.66],f32); F0[m==1]=.03; A[m==3]=np.array([.93,.84,.66],f32); F0[m==3]=.03
    A[m==4]=.25; F0[m==4]=.6
    return A,F0,1.
def render(name,sdf,W,H,ppu,tgt,yaw,pitch,out,D=70.,roll=0,ss=2,plane=None):
    t0=time.time(); W2,H2=W*ss,H*ss; y,x=np.mgrid[0:H2,0:W2].astype(f32)
    sx=((x+.5)/ss-W/2)/ppu; sy=-((y+.5)/ss-H/2)/ppu
    ya,pi=np.radians(yaw),np.radians(pitch)
    fw=-v(np.sin(ya)*np.cos(pi),np.sin(pi),np.cos(ya)*np.cos(pi)); rt=norm(np.cross(fw,v(0,1,0))); up=np.cross(rt,fw)
    ro=np.array(tgt,f32)-fw*D; tar=np.array(tgt,f32)+sx[...,None]*rt+sy[...,None]*up
    rd=norm(tar-ro).reshape(-1,3).astype(f32); n=len(rd); T=np.full(n,D-26,f32); alive=np.arange(n); hit=np.zeros(n,bool)
    for i in range(150):
        p=ro+rd[alive]*T[alive,None]; d,_=sdf(p.astype(f32)); T[alive]+=d; h=d<.0035; hit[alive[h]]=True
        alive=alive[(~h)&(T[alive]<D+30)]
        if len(alive)==0: break
    I=np.where(hit)[0]; p=(ro+rd[I]*T[I,None]).astype(f32); d,m=sdf(p)
    e=.02; N=np.zeros_like(p)
    for s in((1,-1,-1),(-1,-1,1),(-1,1,-1),(1,1,1)):
        o=np.array(s,f32); N+=o*sdf(p+o*e)[0][:,None]
    N=norm(N); V=-rd[I]; A,F0,gl=shade_mat(name,p,m,N)
    ao=np.zeros(len(p),f32); 
    for k in range(1,6): h=.22*k*k*.6; ao+=np.clip(h-sdf(p+N*h)[0],0,None)/h*(.5**k)*1.1
    ao=np.clip(1-ao*1.15,.08,1)
    # 柔影
    sh=np.ones(len(p),f32); t=np.full(len(p),.25,f32)
    for k in range(38):
        d=sdf(p+N*.06+KEY*t[:,None])[0]; sh=np.minimum(sh,np.clip(7*d/t+.15,0,1)); t+=np.clip(d,.12,1.6)
    ndl=np.clip(N@KEY,0,1); wrap=np.clip(N@KEY*.6+.4,0,1)
    amb=env(N*.9)*.0+np.where(N[:,1:2]>0,np.array([1.,.84,.52],f32),np.array([1.,.90,.72],f32))*.42
    col=A*(np.array([1,.97,.90],f32)*2.15*(ndl*sh)[:,None]+amb*ao[:,None]*(.6+.4*wrap[:,None]))
    R=norm(2*(V*N).sum(-1,keepdims=True)*N-V); fr=F0+(1-F0)*(1-np.clip((V*N).sum(-1),0,1))**5*.75
    occ=np.clip(ao*1.3-.15,0,1)
    ref=env(R)
    # 反射被自己擋住的部分變暗
    o2=np.clip(sdf(p+R*1.6)[0]/1.2,0,1); col+=ref*(fr*occ*(.25+.75*o2)*gl)[:,None]
    if name=='hat': col+=np.array([1,.95,.8],f32)*(np.clip((R@KEY),0,1)**18*.10*sh)[:,None]
    col=col/(1+col*.18)*1.10; col=np.clip(col,0,1)**(1/2.2)
    im=np.zeros((n,4),f32); im[I,:3]=col; im[I,3]=1; im=im.reshape(H2,W2,4)
    q=im.reshape(H,ss,W,ss,4).sum((1,3)); a=q[...,3:]; rgb=np.where(a>0,q[...,:3]/np.maximum(a,1e-6),0); al=a/(ss*ss)
    Image.fromarray((np.dstack([rgb,al])*255+.5).astype('uint8'),'RGBA').save(out); print(out,round(time.time()-t0,1),'s')
s=.5 if PREV else 1; S=2 if PREV else 3
P=lambda a:int(a*s)
render('phone',phone,P(720),P(560),25.5*s,(0,5.6,0),22,15,f'{O}/phone.png',ss=S)
render('handset',handset,P(760),P(360),32*s,(0,-.6,0),20,13,f'{O}/handset.png',ss=S)
render('hat',hat,P(820),P(460),18.6*s,(0,4.0,0),10,14,f'{O}/hat.png',D=90,ss=S)
