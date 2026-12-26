import math,re
cx,cy,L,W,n=260,262,440,360,9
def o(t,s):
    w=W*.5*math.sin(math.pi*t**.8)**.72 if 0<t<1 else 0
    return (cx+s*w, cy+L*.5-L*t)
def side(s):
    pts=[]
    ts=[.03+ (1-.03)*(i/n)**1.0 for i in range(n+1)]
    out=[]
    for i in range(n):
        x0,y0=o(ts[i],s);x1,y1=o(ts[i+1],s)
        dx,dy=x1-x0,y1-y0;l=math.hypot(dx,dy);nx,ny=(-dy/l,dx/l)
        if nx*s<0: nx,ny=-nx,-ny
        if i==n-1: tip=(cx,cy-L*.5-6); c=(x0+dx*.55+nx*13,y0+dy*.55+ny*13); inn=tip
        else:
            tip=(x1+nx*11+dx/l*5,y1+ny*11+dy/l*5); c=(x0+dx*.5+nx*21,y0+dy*.5+ny*21); inn=(x1-nx*3,y1-ny*3)
        out.append((( x0-nx*3 if i else x0, y0-ny*3 if i else y0),c,tip,inn))
    return out
f=lambda p:f"{p[0]:.0f} {p[1]:.0f}"
r=side(1);l=side(-1)
d=f"M{cx} {cy+L*.5-4:.0f}L{f(r[0][0])}"
for a,c,t,i in r: d+=f"Q{f(c)} {f(t)}"+(f"L{f(i)}" if i!=t else "")
for a,c,t,i in l[::-1]: 
    if i!=t: d+=f"L{f(t)}"
    d+=f"Q{f(c)} {f(a)}"
d+="Z"
p='/work/site/10-mix/index.html';h=open(p).read()
a=h.index('<g class="leaf">');b=h.index('</g>',a)+4
veins="M260 496V74M260 420L352 352M260 420L168 352M260 340L388 256M260 340L132 256M260 258L374 172M260 258L146 172M260 180L332 116M260 180L188 116"
h=h[:a]+f'<g class="leaf"><g transform="rotate(38 260 260)"><path d="{d}" fill="#5B1A4E"/><path d="{veins}" stroke="#8D3A79" stroke-width="6" stroke-linecap="round" fill="none"/></g></g>'+h[b:]
# wrinkles: meridian arcs
a=h.index('<path class="wr w0"');b=h.index('<path d="M316 178',a)
h=h[:a]+'''<path class="wr w0" d="M270 154C228 196 222 320 256 382"/>
            <path class="wr w1" d="M212 176C184 214 180 262 190 300"/>
            <path class="wr w2" d="M306 190C288 236 290 300 306 344"/>
            <path class="wr w3" d="M168 262C168 284 174 304 184 320M340 268C338 290 334 312 324 330M224 340C228 352 233 362 240 370"/>
            '''+h[b:]
open(p,'w').write(h)
p='/work/site/10-mix/style.css';s=open(p).read()
s=s.replace("stroke:#3C0719;stroke-width:8;stroke-linecap:round;transition:opacity .4s;opacity:.7","stroke:#3C0719;stroke-width:7;stroke-linecap:round;transition:opacity .4s;opacity:.5")
s=s.replace(".essence .tag{",".essence .copy>p{max-width:24em}\n.essence .tag{").replace("transform:scale(1.35)","transform:scale(1.18)")
open(p,'w').write(s)
p='/work/site/10-mix/main.js';s=open(p).read()
s=s.replace("梅汁也喝掉了。","好了，可以喝。"); open(p,'w').write(s)
