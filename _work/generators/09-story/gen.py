import math,re
D='/work/site/09-story/'
def interp(pts,y):
    for (a,xa),(b,xb) in zip(pts,pts[1:]):
        if a<=y<=b:
            t=(y-a)/(b-a); 
            t=t*t*(3-2*t) if SM else t
            return xa+(xb-xa)*t
    return pts[-1][1]
SM=False
def cat(pts,y):
    # monotone-ish catmull rom
    n=len(pts)
    for i in range(n-1):
        a,xa=pts[i];b,xb=pts[i+1]
        if a<=y<=b:
            t=(y-a)/(b-a); p0=pts[i-1] if i else (2*a-b,2*xa-xb); p3=pts[i+2] if i+2<n else (2*b-a,2*xb-xa)
            m1=(xb-p0[1])/(b-p0[0])*(b-a); m2=(p3[1]-xa)/(p3[0]-a)*(b-a)
            return (2*t**3-3*t*t+1)*xa+(t**3-2*t*t+t)*m1+(-2*t**3+3*t*t)*xb+(t**3-t*t)*m2
    return pts[-1][1]
def rough(k,s,a): return a*(math.sin(k*31+s)*.6+math.sin(k*67+s*2)*.4)
def poly(L,R,n=48,a=.28):
    l=[(cat(L,i/n)+rough(i/n,1,a),i/n*100) for i in range(n+1)]
    r=[(cat(R,i/n)+rough(i/n,4,a),i/n*100) for i in range(n+1)]
    return ','.join(f'{x:.2f}% {y:.2f}%' for x,y in l+r[::-1])
LD=[(0,56),(.2,50),(.38,34),(.55,9),(.68,-12),(1,-70)]
RD=[(0,98),(.2,92.5),(.38,85),(.55,76),(.75,66),(1,49)]
LM=[(0,47),(.14,36),(.3,8),(.38,-4),(1,-4)]
RM=[(0,103),(.1,97),(.25,80),(.38,74),(.48,82),(.56,104),(1,104)]
css=open('/tmp/gen09/style.src.css').read()
css=css.replace('__COVER_D__',poly(LD,RD,96)).replace('__COVER_M__',poly(LM,RM,80,.6))
n=40
top=[(i/n*100,5+2.6*math.sin(i/n*5+.4)+1*math.sin(i/n*13)) for i in range(n+1)]
bot=[(i/n*100,95+2.6*math.sin(i/n*4.4+2)+1*math.sin(i/n*11+1)) for i in range(n+1)]
css=css.replace('__BAND__',','.join(f'{x:.1f}% {y:.2f}%' for x,y in top+bot[::-1]))
open(D+'style.css','w').write(css)
# flow lines on cover
import random; random.seed(9)
ls=''
for j in range(15):
    f=.05+j*.064+random.uniform(-.015,.015); a=random.uniform(0,.45); b=min(1,a+random.uniform(.35,.75)); d=''
    for i in range(61):
        y=a+(b-a)*i/60; L=cat(LD,y);R=cat(RD,y); x=L+(R-L)*f+math.sin(y*9+j)*.5
        d+=('M' if i==0 else 'L')+f'{x:.1f} {y*100:.1f}'
    ls+=f'<path d="{d}"/>'
def grid(cols,rows,w,h,r,fill='#F0B400',x0=0,y0=0):
    return ''.join(f'<circle cx="{x0+w*(c+.5):g}" cy="{y0+h*(q+.5):g}" r="{r}"/>' for q in range(rows) for c in range(cols))
h=open('/tmp/gen09/index.src.html').read()
h=h.replace('__COVER_LINES__',ls)
h=h.replace('__DOTS_120__','<g fill="#F0B400">'+grid(15,8,30,30,12.5)+'</g>')
h=h.replace('__DOTS_48__','<g fill="#F0B400">'+grid(12,4,30,30,12.5)+'</g>')
h=h.replace('__DOTS_50__','<g fill="#F0B400">'+grid(10,5,29,36,12.5)+'</g><circle cx="342" cy="162" r="12.5"/>')
w='<circle cx="62" cy="118" r="60" fill="#F0B400"/><g fill="#49626F">'+grid(3,2,46,62,19,x0=134,y0=56)+'</g><g fill="none" stroke="#49626F" stroke-width="2">'+grid(2,2,42,62,18,x0=272,y0=56)+'</g>'
h=h.replace('__DOTS_10__',w)
open(D+'index.html','w').write(h)
