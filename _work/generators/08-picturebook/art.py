import random, math
def rng(s): return random.Random(s)
def vnoise(n,per,r):
    m=max(3,round(n/per)); v=[r.uniform(-1,1) for _ in range(m)]; o=[]
    for i in range(n):
        u=i/n*m; a=int(u)%m; b=(a+1)%m; f=u-int(u); f=f*f*(3-2*f); o.append(v[a]*(1-f)+v[b]*f)
    return o
def cr(p,closed,sub=14):
    n=len(p); o=[]
    for i in range(n if closed else n-1):
        g=(lambda k:p[k%n]) if closed else (lambda k:p[max(0,min(n-1,k))])
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for k in range(sub):
            t=k/sub;t2=t*t;t3=t2*t
            o.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t2+(3*b[j]-a[j]-3*c[j]+d[j])*t3) for j in (0,1)))
    if not closed:o.append(p[-1])
    return o
def resample(p,step,closed):
    q=p+[p[0]] if closed else p; L=[0]
    for a,b in zip(q,q[1:]): L.append(L[-1]+math.dist(a,b))
    n=max(6,round(L[-1]/step)); o=[];j=0
    for i in range(n if closed else n+1):
        d=L[-1]*i/n
        while j<len(L)-2 and L[j+1]<d:j+=1
        f=(d-L[j])/max(1e-9,L[j+1]-L[j]); o.append((q[j][0]+(q[j+1][0]-q[j][0])*f,q[j][1]+(q[j+1][1]-q[j][1])*f))
    return o
def normals(p,closed):
    n=len(p);o=[]
    for i in range(n):
        a=p[(i-1)%n] if closed else p[max(0,i-1)]; b=p[(i+1)%n] if closed else p[min(n-1,i+1)]
        dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy) or 1;o.append((dy/l,-dx/l))
    return o
def area(p): return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))/2
def f1(v,pr):
    v=round(v,pr)
    if pr==0:return str(int(v))
    s=f'{v:.{pr}f}'.rstrip('0').rstrip('.'); s=s.replace('0.','.',1) if s.startswith('0.') else s.replace('-0.','-.',1) if s.startswith('-0.') else s
    return s if s not in('','-0') else '0'
def pstr(p,closed=True,pr=0):
    k=10**pr; q=[(round(x*k),round(y*k)) for x,y in p]
    s=f'M{f1(q[0][0]/k,pr)} {f1(q[0][1]/k,pr)}l'; first=True
    for a,b in zip(q,q[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1]
        if dx==0 and dy==0: continue
        for v in(dx,dy):
            t=f1(v/k,pr); s+=t if first or t[0]=='-' else ' '+t; first=False
    return s+('z' if closed else '')
def rough(p,closed,step,amp,r):
    n=len(p);N=normals(p,closed);s=1 if (not closed or area(p)>0) else -1
    a=vnoise(n,60/step,r);b=vnoise(n,20/step,r);c=[r.uniform(-1,1) for _ in range(n)]
    return [(x+s*nx*amp*(1.5*a[i]+.9*b[i]+.45*c[i]),y+s*ny*amp*(1.5*a[i]+.9*b[i]+.45*c[i])) for i,((x,y),(nx,ny)) in enumerate(zip(p,N))],N,s
def sheet(pts,fill,edge=5,amp=1.6,step=7,seed=1,sh=.13,smooth=True,edgec='#fffdf6',pr=0,extra=''):
    """a torn piece of painted paper: shadow, white torn core, colour"""
    r=rng(seed); base=resample(cr(pts,True) if smooth else pts,step,True)
    m,N,s=rough(base,True,step,amp,r); o=''
    if edge:
        e=vnoise(len(m),46/step,r);e2=[r.random() for _ in m]
        w=[(x+s*nx*edge*(.35+max(0,.55+e[i]*.9)*(.7+.5*e2[i])),y+s*ny*edge*(.35+max(0,.55+e[i]*.9)*(.7+.5*e2[i]))) for i,((x,y),(nx,ny)) in enumerate(zip(m,N))]
        d=pstr(w,True,pr)
        if sh:o+=f'<path d="{d}" transform="translate({f1(edge*.5,1)} {f1(edge*1.5,1)})" fill="#1b2440" opacity="{sh}"/>'
        o+=f'<path d="{d}" fill="{edgec}"/>'
    elif sh:
        o+=f'<path d="{pstr(m,True,pr)}" transform="translate(2 6)" fill="#1b2440" opacity="{sh}"/>'
    return o+f'<path d="{pstr(m,True,pr)}" fill="{fill}"{extra}/>'
def hill(ridge,fill,edge=7,amp=2.4,step=9,seed=1,sh=.12,bottom=1080,edgec='#fffdf6',lines=0,linec='#fff',lineo=.18):
    r=rng(seed); base=resample(cr(ridge,False),step,False); m,N,s=rough(base,False,step,amp,r); o=''
    cl=lambda p:p+[(p[-1][0],bottom),(p[0][0],bottom)]
    e=vnoise(len(m),70/step,r)
    w=[(x,y-edge*(.4+max(0,.6+e[i]*1.0)*(.7+.5*r.random()))) for i,(x,y) in enumerate(m)]
    if sh:o+=f'<path d="{pstr(cl(w))}" transform="translate(0 -9)" fill="#1b2440" opacity="{sh}"/>'
    o+=f'<path d="{pstr(cl(w))}" fill="{edgec}"/><path d="{pstr(cl(m))}" fill="{fill}"/>'
    for k in range(lines):
        off=34+k*46+k*k*4; q=[(x,y+off+8*math.sin(x/130+k)) for x,y in resample(cr(ridge,False),60,False)]
        d='M'+' '.join(f'{int(x)} {int(y)}' for x,y in q)
        da=' '.join(str(r.randint(20,190) if j%2==0 else r.randint(26,110)) for j in range(8))
        o+=f'<path d="{d}" fill="none" stroke="{linec}" stroke-width="{r.choice([5,7,9])}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{da}" opacity="{lineo}"/>'
    return o
def blob(cx,cy,rx,ry=None,wob=.08,n=9,seed=1,rot=0):
    ry=ry or rx;r=rng(seed);o=[]
    for i in range(n):
        a=2*math.pi*i/n+rot;k=1+r.uniform(-wob,wob);o.append((cx+math.cos(a)*rx*k,cy+math.sin(a)*ry*k))
    return o
def limbpts(c,closed_tip=True):
    """c=[(x,y,w)] tapering limb outline"""
    xy=cr([(a,b) for a,b,_ in c],False,8); ws=[w for *_,w in c]; n=len(xy)
    W=[ws[min(len(ws)-1,int(i/8))]+(ws[min(len(ws)-1,int(i/8)+1)]-ws[min(len(ws)-1,int(i/8))])*((i/8)%1) for i in range(n)]
    N=normals(xy,False)
    L=[(x+nx*w/2,y+ny*w/2) for (x,y),(nx,ny),w in zip(xy,N,W)];R=[(x-nx*w/2,y-ny*w/2) for (x,y),(nx,ny),w in zip(xy,N,W)]
    tx,ty=xy[-1];px,py=xy[-2];l=math.hypot(tx-px,ty-py) or 1;tip=[(tx+(tx-px)/l*W[-1]*.45,ty+(ty-py)/l*W[-1]*.45)]
    return L+tip+R[::-1]
def limb(c,fill,edge=4,amp=1.8,step=7,seed=1,sh=.12,edgec='#fffdf6',pr=0):
    return sheet(limbpts(c),fill,edge,amp,step,seed,sh,smooth=False,edgec=edgec,pr=pr)
def poly(p,n=1):
    """subdivide straight polygon softly with slightly rounded corners"""
    o=[];m=len(p)
    for i in range(m):
        a,b,c=p[i-1],p[i],p[(i+1)%m]
        for q,s in((a,0),(c,1)):
            l=math.dist(b,q);k=min(12,l*.18)/l;o.append((b[0]+(q[0]-b[0])*k,b[1]+(q[1]-b[1])*k))
    return o
def leafpts(L,w,bend=0):
    a=[(0,0),(L*.18,-w*.36),(L*.45,-w*.52),(L*.75,-w*.3),(L,0+bend),(L*.72,w*.32),(L*.42,w*.5),(L*.16,w*.34)]
    return a
def use(i,x,y,s=1,rot=0,style='',flip=False):
    t=f'translate({f1(x,0)} {f1(y,0)})'+(f'rotate({f1(rot,0)})' if rot else '')+(f'scale({"-" if flip else ""}{f1(s,2)} {f1(s,2)})' if flip else f'scale({f1(s,2)})' if s!=1 else '')
    return f'<use href="#{i}" transform="{t}"'+(f' style="{style}"' if style else '')+'/>'
