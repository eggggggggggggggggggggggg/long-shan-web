import math
def leaf(cx,cy,L,W,n=11,d=.09):
    # heart-ish serrated leaf pointing up; returns path
    pts=[]
    def half(s):
        out=[]
        for i in range(n+1):
            t=i/n
            y=cy+L*.5-L*t
            w=W*.5*math.sin(math.pi*min(1,(t*.93+.07))**.72)**.85
            out.append((cx+s*w,y))
        return out
    r=half(1); l=half(-1)
    p=f"M{cx:.0f} {cy+L*.5:.0f}"
    def ser(a,s):
        q=''
        for i in range(1,len(a)):
            x0,y0=a[i-1];x1,y1=a[i]
            mx=(x0+x1)/2+s*W*d; my=(y0+y1)/2-L*.035
            q+=f"Q{(x0+mx)/2+s*W*d*.7:.0f} {(y0+my)/2+L*.012:.0f} {mx:.0f} {my:.0f}L{x1:.0f} {y1:.0f}"
        return q
    p+=ser(r,1)
    ll=l[::-1]
    for i in range(1,len(ll)):
        x0,y0=ll[i-1];x1,y1=ll[i]
        mx=(x0+x1)/2-W*d; my=(y0+y1)/2-L*.035
        p+=f"L{mx:.0f} {my:.0f}Q{(x1+mx)/2-W*d*.7:.0f} {(y1+my)/2+L*.012:.0f} {x1:.0f} {y1:.0f}"
    return p+"Z"
def scallop(cx,cy,r,n,a):
    p=''
    for i in range(n+1):
        t=2*math.pi*i/n; x=cx+r*math.cos(t); y=cy+r*math.sin(t)
        p+= f"M{x:.1f} {y:.1f}" if i==0 else f"A{a} {a} 0 0 1 {x:.1f} {y:.1f}"
    return p+"Z"
print(leaf(260,260,430,330)); print(); print(scallop(100,100,88,16,18))
