import math
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
F=TTFont('/work/fontsrc/ttf/WDXLLubrifontTC.ttf'); GS=F.getGlyphSet(); CM=F.getBestCmap()
def n(v,p=1):
    s=f'{v:.{p}f}'
    if '.' in s: s=s.rstrip('0').rstrip('.')
    return '0' if s in('-0','') else s
def pt(p,k=1): return n(p[0],k)+','+n(p[1],k)
_c={}
def glyph(ch):
    """contours -> list of quads ((p0,c,p1) or (p0,None,p1)), normalised to 0..1 box, y down"""
    if ch in _c: return _c[ch]
    pen=DecomposingRecordingPen(GS); GS[CM[ord(ch)]].draw(pen)
    cs=[];cur=[];p0=None;st=None
    for op,a in pen.value:
        if op=='moveTo': cur=[];p0=st=a[0]
        elif op=='lineTo': cur.append((p0,None,a[0]));p0=a[0]
        elif op=='qCurveTo':
            pts=list(a)
            if pts[-1] is None:
                off=pts[:-1]; s=((off[-1][0]+off[0][0])/2,(off[-1][1]+off[0][1])/2); p0=st=s; pts=off+[s]
            off=pts[:-1]; end=pts[-1]
            for i,c in enumerate(off):
                e=end if i==len(off)-1 else ((c[0]+off[i+1][0])/2,(c[1]+off[i+1][1])/2)
                cur.append((p0,c,e));p0=e
        elif op in('closePath','endPath'):
            if p0!=st: cur.append((p0,None,st))
            if cur: cs.append(cur)
    xs=[p[0] for c in cs for s in c for p in (s[0],s[2])]; ys=[p[1] for c in cs for s in c for p in (s[0],s[2])]
    # digits/latin keep own box
    x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
    f=lambda p:((p[0]-x0)/(x1-x0),(y1-p[1])/(y1-y0))
    r=[[(f(a),f(b) if b else None,f(c)) for a,b,c in k] for k in cs]; _c[ch]=r; return r
def warp(text,fn,cells=None,gap=.08,vertical=False,seg=.22,p=1):
    """fn(u,v)->(x,y). text laid along u (or v if vertical)."""
    N=len(text); out=[]
    cells=cells or [(i/N,(i+1)/N) for i in range(N)]
    for ch,(a,b) in zip(text,cells):
        if ch==' ': continue
        g=(b-a)*gap/2; a+=g;b-=g
        m=(lambda q:fn(q[0],a+(b-a)*q[1])) if vertical else (lambda q:fn(a+(b-a)*q[0],q[1]))
        for c in glyph(ch):
            d='M'+pt(m(c[0][0]),p)
            for p0,cc,p1 in c:
                L=math.hypot(p1[0]-p0[0],p1[1]-p0[1])
                if cc is None:
                    k=max(1,math.ceil(L/seg))
                    for i in range(1,k+1):
                        t=i/k; d+='L'+pt(m((p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t)),p)
                else: d+='Q'+pt(m(cc),p)+' '+pt(m(p1),p)
            out.append(d+'Z')
    return ''.join(out)
def box(x,y,w,h): return lambda u,v:(x+w*u,y+h*v)
def row(t,x,y,w,h,gap=.08,**k): return warp(t,box(x,y,w,h),gap=gap,seg=9,**k)
def col(t,x,y,w,h,gap=.08,**k): return warp(t,box(x,y,w,h),gap=gap,vertical=True,seg=9,**k)
def fan(cx,cy,r_in,r_out,a0,a1):
    def f(u,v):
        a=math.radians(a0+(a1-a0)*u); r=r_out+(r_in-r_out)*v; return cx+r*math.sin(a),cy-r*math.cos(a)
    return f
def arch(x,y,w,h,rt,rb=0):
    """rt: how much the top edge drops at the sides; rb: bottom edge rise(+)/drop at the sides"""
    def f(u,v):
        k=(2*u-1)**2; yt=y+rt*k; yb=y+h-rb*k; return x+w*u,yt+(yb-yt)*v
    return f
def rays(cx,cy,R,N,r0=0,frac=.5,rot=0):
    d=''
    for i in range(N):
        a=2*math.pi*(i+rot)/N; b=a+2*math.pi*frac/N
        P=lambda r,t:pt((cx+r*math.sin(t),cy-r*math.cos(t)))
        d+=('M'+P(r0,a) if r0 else f'M{pt((cx,cy))}')+'L'+P(R,a)+'L'+P(R,b)+('L'+P(r0,b) if r0 else '')+'Z'
    return d
def star(cx,cy,r1,r2,N,rot=0,jit=None):
    q=[]
    for i in range(2*N):
        r=r1 if i%2==0 else r2
        if jit and i%2==0: r*=jit[(i//2)%len(jit)]
        a=math.pi*(i/N)+rot; q.append(pt((cx+r*math.sin(a),cy-r*math.cos(a))))
    return 'M'+'L'.join(q)+'Z'
def scallop(cx,cy,r,N,bulge=1.0):
    d='';q=[(cx+r*math.sin(2*math.pi*i/N),cy-r*math.cos(2*math.pi*i/N)) for i in range(N)]
    s=2*r*math.sin(math.pi/N)/2*1.02*bulge
    d='M'+pt(q[0])
    for p in q[1:]+q[:1]: d+=f'A{n(s)},{n(s)} 0 0 1 {pt(p)}'
    return d+'Z'
def dots(shape,tone,s,maxr,levels=8,ang=45,box_=(-110,-110,110,110),p=1):
    """AM halftone. returns [(strokewidth, d)]; use stroke-linecap round"""
    b={}
    c,sn=math.cos(math.radians(ang)),math.sin(math.radians(ang)); x0,y0,x1,y1=box_
    M=int(max(x1-x0,y1-y0)/s)+3; mx,my=(x0+x1)/2,(y0+y1)/2
    for i in range(-M,M+1):
        for j in range(-M,M+1):
            x=mx+(i*c-j*sn)*s; y=my+(i*sn+j*c)*s
            if not(x0<=x<=x1 and y0<=y<=y1) or not shape(x,y): continue
            t=max(0,min(1,tone(x,y))); r=maxr*math.sqrt(t)
            l=round(r/maxr*levels)
            if l<1: continue
            b.setdefault(l,[]).append((x,y))
    return [(2*maxr*l/levels,''.join(f'M{pt(q,p)}h0' for q in b[l])) for l in sorted(b)]
def dotsvg(ds,color): return f'<g fill="none" stroke="{color}" stroke-linecap="round">'+''.join(f'<path stroke-width="{n(w,2)}" d="{d}"/>' for w,d in ds)+'</g>'
def leaf(L,W,teeth=9,tooth=.10,skew=.42):
    """serrated leaf pointing +x from origin; returns (outline, upper-half, veins)"""
    def hw(t): return W*(math.sin(math.pi*t**skew_p))**1.0*(1-.15*t)
    skew_p=math.log(.5)/math.log(skew)
    up=[(0,0)]
    for i in range(teeth):
        t0=(i+.15)/teeth; t1=(i+.95)/teeth
        up.append((L*(t0),-hw(t0)*(1-tooth))); up.append((L*min(1,t1),-hw(min(.995,t1))*(1+tooth)))
    up.append((L,0)); lo=[(x,-y) for x,y in up[::-1]]
    out='M'+'L'.join(pt(q) for q in up+lo[1:-1])+'Z'
    half='M'+'L'.join(pt(q) for q in up)+'Z'
    v=f'M0,0L{n(L*.95)},0'
    for i in range(1,teeth-1,1 if teeth<7 else 2):
        t=(i+.1)/teeth; t2=min(.96,t+.16); y=hw(t2)*.8
        v+=f'M{n(L*t)},0L{n(L*t2)},{n(-y)}M{n(L*t)},0L{n(L*t2)},{n(y)}'
    return out,half,v
