import re
# 等：把 200/300 兩個字重往更細外推，拆成 11 筆 + 一點
a=open('deng200.txt').read().split('\n'); b=open('deng300.txt').read().split('\n'); K=1.1
def ex(p,q):
    n1=re.findall(r'-?\d+|[A-Za-z]',p); n2=re.findall(r'-?\d+|[A-Za-z]',q)
    if len(n1)!=len(n2) or any(x.isalpha() and x!=y for x,y in zip(n1,n2)): print('mismatch'); return p
    return n1,n2
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
from fontTools.pens.recordingPen import DecomposingRecordingPen
def rec(w):
    f=TTFont('/work/fontsrc/ttf/NotoSerifTC.ttf'); s=subset.Subsetter(subset.Options()); s.populate(text='等'); s.subset(f)
    f=instancer.instantiateVariableFont(f,{'wght':w}); gs=f.getGlyphSet(); r=DecomposingRecordingPen(gs); gs[f.getBestCmap()[ord('等')]].draw(r); return r.value
A,B=rec(200),rec(300); cs=[];cur=''
F=lambda v:('%.1f'%v).rstrip('0').rstrip('.')
def pt(p,q): return p[0]-(q[0]-p[0])*K, -(p[1]-(q[1]-p[1])*K)
for (o,pa),(o2,pb) in zip(A,B):
    assert o==o2
    P=[pt(p,q) if p is not None else None for p,q in zip(pa,pb)]
    if o=='moveTo': cur='M%s %s'%(F(P[0][0]),F(P[0][1])); last=P[0]
    elif o=='lineTo': cur+='L%s %s'%(F(P[0][0]),F(P[0][1]))
    elif o=='curveTo': cur+='C'+' '.join(F(p[0])+' '+F(p[1]) for p in P)
    elif o=='qCurveTo':
        for i in range(len(P)-1):
            c=P[i]; e=P[i+1] if i==len(P)-2 else ((P[i][0]+P[i+1][0])/2,(P[i][1]+P[i+1][1])/2)
            cur+='Q%s %s %s %s'%(F(c[0]),F(c[1]),F(e[0]),F(e[1]))
    else: cs.append(cur+'Z')
body=''.join(cs[:11]); dot=cs[11]
open('deng.svgpart','w').write(f'<path d="{body}" fill="currentColor"/><path class="dot" d="{dot}"/>')
print(dot)
# 月份刻度
ml=[31,28,31,30,31,30,31,31,30,31,30,31]; d=16; m=5; out=[]
while d<1460:
    out.append(f'<i style="--d:{d}">{m}月</i>'); d+=ml[m-1]; m=m%12+1
open('months.part','w').write(''.join(out)); print(len(out),out[:3],out[-3:])
