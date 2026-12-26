"""合成整支聲音，全部用 numpy 算，亂數種子固定，沒有任何現成音樂、人聲、鈴聲。
用法: python tools/dump_cues.py && python tools/make_sound.py   → assets/sound.wav（48k 立體聲，20 秒）"""
import numpy as np, json, os, wave
from numpy.fft import rfft,irfft,rfftfreq
T=os.path.dirname(os.path.abspath(__file__)); C=json.load(open(T+'/cues.json',encoding='utf-8')); S=C['S']
SR=48000; N=SR*20; FPS=30; rng=np.random.default_rng(6882225)
dry=np.zeros((N+SR*3,2)); wet=np.zeros_like(dry); mus=np.zeros_like(dry)
at=lambda n,k=0:(S[n]+k)/FPS
def put(x,t,g=1.,pan=0.,rev=.15,bus=None):
    i=int(round(t*SR)); 
    if i<0: x=x[-i:]; i=0
    a=(pan+1)*np.pi/4; st=np.stack([x*np.cos(a),x*np.sin(a)],1)*g*1.25; n=min(len(st),len(dry)-i)
    (dry if bus is None else bus)[i:i+n]+=st[:n]; wet[i:i+n]+=st[:n]*rev
def tt(d): return np.arange(int(d*SR))/SR
def modal(fs,ds,gs,d,click=0,cd=.002):
    t=tt(d); x=sum(g*np.sin(2*np.pi*f*t+p)*np.exp(-t/q) for f,q,g,p in zip(fs,ds,gs,rng.uniform(0,.6,len(fs))))
    if click: x=x+click*rng.normal(size=len(t))*np.exp(-t/cd)
    x[:24]*=np.linspace(0,1,24); return x
def band(x,lo,hi,soft=.25):
    F=rfftfreq(len(x),1/SR); X=rfft(x); m=1/(1+(lo/np.maximum(F,1))**(1/soft))/(1+(F/hi)**(1/soft)); return irfft(X*m,len(x))
def noise(d,lo,hi): x=band(rng.normal(size=int(d*SR)),lo,hi); return x/np.abs(x).max()
# --- 音色
def clack(p=1.,b=1.): # 兩支筷子相碰
    f=np.array([1480,2310,3720,5400,7600])*p*rng.uniform(.985,1.015); a=modal(f,[.030,.022,.014,.009,.006],[.9,.75,.5,.32,.2],.16,.55*b,.0016); k=int(.021*SR); c=np.zeros(len(a)+k); c[:len(a)]+=a; c[k:]+=a*.32; return c
def tok(p=1.): return modal(np.array([620,1130,2150,3300])*p,[.034,.022,.012,.006],[1,.55,.3,.18],.18,.35,.0014)
def thud(f=92,d=.10): t=tt(.45); return np.sin(2*np.pi*(f*t+f*.55*.03*(1-np.exp(-t/.03))))*np.exp(-t/d)+modal([410,760],[.03,.02],[.30,.2],.45,.35,.004)
def glass(p=1.): return modal(np.array([2180,3470,5230,7010])*p,[.11,.08,.05,.03],[.5,.4,.28,.15],.5,.12,.001)
def bonk(p=1.): t=tt(.3); return (np.sin(2*np.pi*(360*p*t+22*p*(1-np.exp(-t/.02))))*np.exp(-t/.055)+.5*np.sin(2*np.pi*820*p*t)*np.exp(-t/.025))+.5*np.pad(clack(1.1,.6),(0,len(t)))[:len(t)]
def whoosh(d,lo=300,hi=3200,peak=.6):
    n=int(d*SR); x=rng.normal(size=n); t=np.linspace(0,1,n); e=np.where(t<peak,(t/peak)**2.2,np.maximum(0,(1-t)/(1-peak))**1.6)
    a=noise(d,lo,hi*.45)[:n]; b=noise(d,hi*.4,hi*1.6)[:n]; return (a*(1-e*.5)+b*e)*e
def marimba(f,d=.9,b=1.): t=tt(d); return (np.sin(2*np.pi*f*t)*np.exp(-t/(.34*(440/f)**.35))+.34*b*np.sin(2*np.pi*3.98*f*t)*np.exp(-t/.055)+.12*b*np.sin(2*np.pi*9.4*f*t)*np.exp(-t/.018))*np.minimum(1,t/.0012)
def pizz(f,d=.55,bright=.45): # 撥弦
    n=int(d*SR); P=SR/f; L=int(P); r=rng.uniform(-1,1,L); r=np.convolve(np.r_[r,r],np.ones(5)/5,'same')[:L]; y=np.zeros(n); y[:L]=r; k=.5+.0*bright
    for i in range(L,n,L):
        m=min(L,n-i); s=y[i-L:i]; s=np.r_[s[-1:],s]; y[i:i+m]=(.985*(.55*s[1:]+.45*s[:-1]))[:m]
    t=tt(d)[:n]; return (y*1.1+.6*np.sin(2*np.pi*f*t)*np.exp(-t/.16))*np.exp(-t/.20)
def gong(f=392): return modal(np.array([1,1.52,2.31,2.94,4.1,5.6])*f,[.50,.42,.30,.24,.15,.09],[.8,.6,.55,.4,.3,.2],1.4,.25,.003)
def roll(d,g0,g1,rate=26): # 筷子急敲鼓邊
    x=np.zeros(int(d*SR)+9000); k=0; t=0
    while t<d:
        q=t/d; h=tok(1.15+.12*q+rng.uniform(-.02,.02))*(g0+(g1-g0)*q)*rng.uniform(.8,1); i=int(t*SR); x[i:i+len(h)]+=h[:len(x)-i]; t+=1/rate
    return x
def slide(f0,f1,d,g=1.): t=tt(d); q=t/d; f=f0*(f1/f0)**q; ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.18*np.sin(2*ph)+.03*rng.normal(size=len(t)))*np.sin(np.pi*np.clip(q,0,1))**.6*g
hz=lambda m:440*2**((m-69)/12)
# --- 轉盤：每走一小格一聲棘輪，動得快有風聲
w=np.array(C['wheel']); wt=np.arange(len(w))/8/FPS; prev=np.floor(w*7)
for i in range(1,len(w)):
    q=np.floor(w[i]*7)
    if q!=np.floor(w[i-1]*7):
        v=abs(w[i]-w[i-1])*8; put(tok(1.55+rng.uniform(-.07,.07))*np.exp(-tt(.18)/.02),wt[i],.10+.30*min(1,v*3),0,.05)
v=np.abs(np.gradient(w))*8
i=0
while i<len(v):   # 找出每一次衝刺
    if v[i]>.09:
        j=i
        while j<len(v) and v[j]>.02: j+=1
        d=max(.16,(j-i)/8/FPS*1.15); 
        if d<.7: put(whoosh(d,220,2600,.35),wt[i]-.02,.42*min(1,v[i:j].max()*3.2),-.15,.18); put(glass(rng.uniform(.9,1.12)),wt[min(j,len(wt)-1)]-.03,.09,rng.uniform(-.3,.3),.3)
        i=j
    i+=1
# --- 筷子
spring_=lambda p=1.: (lambda t:np.sin(2*np.pi*(150*p*t+9*np.sin(2*np.pi*13*t)*np.exp(-t/.16)))*np.exp(-t/.17)+.5*np.sin(2*np.pi*(302*p*t+14*np.sin(2*np.pi*13*t)*np.exp(-t/.16)))*np.exp(-t/.12))(tt(.7))
def creak(d,f0,f1): # 竹子、繩子繃緊
    x=np.zeros(int(d*SR)+3000); t=0
    while t<d:
        q=t/d; f=f0+(f1-f0)*q; h=modal([f,f*2.1,f*3.3],[.010,.007,.004],[.8,.5,.3],.05,.3,.001)*(.35+.65*q); i=int(t*SR); x[i:i+len(h)]+=h[:len(x)-i]; t+=.030-.017*q+rng.uniform(0,.004)
    return x
# 脆梅：一開場就夾在半空中，滑掉、落地、彈一下
put(creak(.32,640,1250),0,.75,.05,.12); put(slide(1500,520,.15,.7),9.7/30,.30,.05,.15); put(clack(1.06),12/30,.85,0,.22)
put(thud(88,.11),15/30,1.15,0,.15); put(glass(.75),15/30,.55,.05,.35); put(glass(.82),21.1/30,.20,.05,.3); put(thud(110,.05),21.1/30,.28)
put(clack(1.2,.5),17.6/30,.5,.05,.18); put(clack(1.24,.5),20.6/30,.5,.05,.18)                         # 夾兩下空氣，確認筷子沒壞
put(whoosh(.11,600,4200,.8),27.4/FPS,.35); put(clack(1.0),29.4/FPS,1.0,.0,.22); put(clack(1.12,.5),32.8/FPS,.33)
put(bonk(1.0),37.3/FPS,.75,.1,.2); put(clack(1.1,.4),43/FPS,.2,.1)
put(slide(210,330,.24,.5)*.6,46/FPS,.18,.1,.1)                              # 慢慢轉頭瞪它
for k,q,g in((48.6,1.0,.34),(51.2,1.12,.34),(53.8,1.0,.2)): put(glass(q),k/FPS,g,-.05,.25); put(tok(1.5),k/FPS,g*.6)   # 罐子晃兩下
put(roll(.24,.10,.34,24),56/FPS,.7,.05,.12); put(whoosh(.11,600,4200,.8),62/FPS,.35); put(clack(.98),64/FPS,1.0,0,.22)
B='紫蘇梅'; put(bonk(.88),at(B,3.4),.75,-.2,.2); put(clack(1.1,.4),at(B,8),.2,-.2)
put(slide(250,190,.24,.5)*.6,at(B,11),.16,-.2,.1)
for k,m in((20,57),(30,59)): put(pizz(hz(m)),at(B,k),.95,-.15,.2); put(tok(.9),at(B,k),.38,-.15)
for k,m in((22.6,64),(31.4,65)): put(pizz(hz(m)),at(B,k),.7,.25,.2)
put(tok(1.3),at(B,37),.3,-.1); put(pizz(hz(72),.3),at(B,38),.7,.25,.2)
put(roll(.18,.12,.36,26),at(B,38.8),.7,0,.1); put(whoosh(.12,600,4200,.8),at(B,42),.4,.1); put(clack(1.02),at(B,44.6),1.0,.2,.22)
B='蜜梅'; put(bonk(.80),at(B,4.4),.8,-.2,.2); put(roll(.30,.18,.60,30),at(B,5.5),.85,-.05,.1)
for i,k in enumerate((14,19,24)): put(whoosh(.10,700,5000,.85),at(B,k)-.08,.42); put(clack(.92+.05*i),at(B,k),.95,.0,.18); put(thud(130,.05),at(B,k),.35)
B='梅精'
for i,k in enumerate((9.5,12.5,15.5)): put(tok(.82),at(B,k),.95,.15,.25); put(glass(.7),at(B,k),.06,.15)
put(whoosh(.11,600,4200,.8),at(B,23),.4,.1); put(clack(1.05),at(B,25),1.0,.15,.22)
# 梅漿：使盡全力，兩支筷子打結。梅醋：掙不開、掙不開、彈開
B='梅漿'; put(clack(1.1,.4),at(B,3),.25,.2); put(roll(.24,.12,.5,28),at(B,5),.8,.1,.1); put(whoosh(.13,500,4600,.85),at(B,9.6),.5,.1)
put(clack(.86),at(B,13),1.0,-.05,.22); put(bonk(.7),at(B,13),.9,-.05,.2); put(spring_(.8),at(B,13.6),.45,-.05,.2)
put(creak(.17,380,560),at(B,16.4),.62,-.05,.12)
B='梅醋'; put(creak(.33,400,1050),at(B,2.2),.85,0,.12); put(roll(.33,.10,.5,30),at(B,2.4),.6,0,.1)
for k,q in((8.8,.82),(11.2,.92)): put(glass(q),at(B,k),.26,-.1,.25)
put(spring_(1.7),at(B,12.6),.85,.05,.25); put(slide(420,1500,.12,.7),at(B,12.6),.32,.05,.2); put(clack(1.15,.5),at(B,17.4),.3,.1)
# 紫蘇梅汁：夾住、慢慢上去、慢慢滑下來
B='紫蘇梅汁'; put(clack(1.25,.3),at(B,7.6),.42,-.1,.2); put(glass(.8),at(B,7.6),.24,-.1,.3)
t=tt(.42); chord=sum(np.sin(2*np.pi*hz(m)*t*(1+.0015*np.sin(2*np.pi*6*t)))for m in(64,67,71,76)); swell=chord*np.minimum(1,(t/.22))**1.3*.17; swell[-900:]*=np.linspace(1,0,900); put(swell,at(B,8.2),.85,0,.4)
put(slide(1180,430,.33,.8),at(B,15.4),.36,-.1,.25); put(thud(96,.07),at(B,25),.75,-.1,.15); put(glass(.75),at(B,25),.42,-.1,.35); put(clack(1.2),at(B,26.4),.85,0,.22); put(glass(.8),at(B,27),.14,-.1,.3)
# 七個一樣的蓋子 = 七個音，停在第七音，第八個音留給電話
for i,(f,m) in enumerate(zip(C['HIT'],(72,74,76,77,79,81,83))): put(marimba(hz(m),1.0),f/FPS,.52,-.35+.1*i,.3); put(tok(1.05+.04*i),f/FPS,.62,0,.12)
put(clack(1.0,.6),at('七罐',45.5),.5,0,.2); put(slide(420,170,.30,.5)*.7,at('七罐',53),.26,0,.2)
B='薑片'; put(gong(392),at(B,6.5),.38,-.05,.35); put(tok(.7),at(B,5),.4)
put(creak(.22,520,820),at('蓮霧',8.5),.42,-.4,.12); put(creak(.42,560,1250),at('蓮霧',18.5),.62,-.4,.12); put(creak(.30,240,330),at('蓮霧',20),.40,.0,.12)
put(roll(.42,.08,.45,28),at('蓮霧',18.5),.55,.1,.12)
put(spring_(1.),at('百香',1),.70,-.1,.2); put(whoosh(.40,250,3600,.45),at('百香',.5),.85,-.5,.25)
for k,g in((3,.40),(5.6,.24),(8,.12)): put(thud(150,.04),at('百香',k),g,-.25,.12)       # 蓮霧盒彈回來
put(marimba(hz(84),.8,.6),at('百香',10),.28,.0,.45)
# --- 全桌：音樂停掉，只剩轉盤、蟲聲、筷子掉在盤子上
L=at('全桌',0)
put(whoosh(.38,160,1500,.5),L,.35)
put(slide(1700,480,.20,.6),at('全桌',5.4),.20,.05,.3)
for k,g,p in((11.5,.85,1),(12.3,.6,1.07),(17.4,.36,1.1),(18.2,.24,1.16),(20.4,.13,1.2),(21.2,.10,1.22)): put(clack(p),L+k/FPS,g,.05,.4)
t=tt(1.55); ch=np.zeros(len(t))
for s in(.08,.56,1.04): 
    for j in range(4): q=(t-s-j*.045); ch+=np.where((q>0)&(q<.026),np.sin(np.pi*np.clip(q/.026,0,1)),0)*np.sin(2*np.pi*4350*t)
put(ch,L+.28,.085,.55,.5)
put(pizz(hz(45),.8),L+26/FPS,.55,0,.35)
# --- 斗笠、電話
B='斗笠'; put(whoosh(.42,200,2200,.55),at(B,1),.45); put(clack(1.1,.4),at(B,6),.35,.1)
for k,m in((7,57),(10,60),(13,64)): put(pizz(hz(m)),at(B,k),.62,0,.2)
put(tok(1.1),at(B,18.4),.45,-.2); put(creak(.17,330,520),at(B,18.8),.6,-.1,.12); put(tok(.9),at(B,24),.3,-.1); F=C['FLIP']/FPS; put(whoosh(.50,350,5200,.25),F,.75,.3,.25); t=tt(.16); put(np.sin(2*np.pi*(300*t+2600*t*t))*np.exp(-t/.05),F+.03,.75,0,.2); put(gong(523),F+2/FPS,.34,0,.4)
for k,m in((35,57),(38,60)): put(pizz(hz(m),.3),at(B,k),.5,0,.2)
P=at('電話',-2); put(clack(1.06),P,.85,.05,.2)
for m,g in((84,.60),(76,.30),(79,.30),(60,.34)): put(marimba(hz(m),1.6),P+.02,g,0,.4)       # 第八個音
put(whoosh(.36,180,2400,.6),P,.55); put(thud(66,.16),at('電話',6),1.0,0,.2); put(gong(262),at('電話',6),.40,0,.4)
# --- 音樂：撥弦低音加木魚，6 格一拍（每分鐘 150）；只在筷子跟轉盤過招時出現
G=lambda n:(3+6*n)/FPS
def groove(f0,f1,pat,blk,g=1.):
    n=int(np.ceil((f0-3)/6)); k=0
    while 3+6*n<f1:
        m=pat[k%len(pat)]; t=G(n)
        if m: put(pizz(hz(m),.45),t,.62*g,-.08,.12,mus)
        if blk[k%len(blk)]: put(tok(1.0 if blk[k%len(blk)]==1 else 1.35),t,.17*g,.3,.12,mus)
        n+=1; k+=1
groove(S['梅精'],S['梅漿']+12,[45,0,48,0,50,51,52,0],[0,2,0,2,0,2,1,2],1.3)
groove(S['七罐']+3,S['七罐']+44,[48,55,48,55,53,55,47],[1,2,1,2,1,2,1],1.2)
groove(S['薑片'],S['百香']-1,[45,0,48,0,50,51,52,57],[1,2,2,2,1,2,2,2],1.35)
# 片尾：四小節開心的收尾，最後一下落在 19.2 秒
E=S['電話']+13; beat=[(0,48,84),(1,0,79),(2,55,0),(3,0,81),(4,52,83),(5,0,0),(6,55,84),(7,0,0),(8,53,81),(9,0,84),(10,57,0),(11,0,81),(12,55,79),(13,0,0),(14,47,83),(15,55,0)]
for k,b,m in beat:
    t=(E+6*k)/FPS
    if b: put(pizz(hz(b),.5),t,.72,-.08,.15,mus)
    if m: put(marimba(hz(m-12),.7),t,.42,.18,.3,mus); put(marimba(hz(m),.6,.5),t,.16,.25,.35,mus)
    put(tok(1.0 if k%4==2 else 1.35),t,.30 if k%4==2 else .12,.3,.12,mus)
t=(E+96)/FPS
for m,g in((48,.9),(72,.55),(76,.40),(79,.40),(84,.40)): put(marimba(hz(m),1.6) if m>50 else pizz(hz(m),1.0),t,g,0,.4,mus)
put(clack(1.0),t,.38,.1,.3)
# --- 小房間殘響、匯總
ir=np.zeros((int(.55*SR),2)); q=tt(.55)
for c in(0,1): ir[:,c]=rng.normal(size=len(q))*np.exp(-q/.085)*(q>.006); ir[:,c]=band(ir[:,c],250,5200); ir[:,c]/=np.sqrt((ir[:,c]**2).sum())
n=len(wet)+len(ir); rv=np.stack([irfft(rfft(wet[:,c],n)*rfft(ir[:,c],n),n)[:len(wet)] for c in(0,1)],1)
x=(dry+mus*.95+rv*.9)[:N]
F=rfftfreq(N,1/SR); hp=1/(1+(34/np.maximum(F,.1))**6); x=np.stack([irfft(rfft(x[:,c])*hp,N) for c in(0,1)],1)
# K 加權響度（BS.1770）
def kw(y):
    F=rfftfreq(len(y),1/SR); z=np.exp(1j*2*np.pi*F/SR); 
    b=(1.53512485958697,-2.69169618940638,1.19839281085285); a=(1,-1.69065929318241,.73248077421585); H=(b[0]+b[1]/z+b[2]/z**2)/(a[0]+a[1]/z+a[2]/z**2)
    a=(1,-1.99004745483398,.99007225036621); H*=(1-2/z+1/z**2)/(a[0]+a[1]/z+a[2]/z**2); return irfft(rfft(y)*H,len(y))
def lufs(x):
    k=np.stack([kw(x[:,c]) for c in(0,1)],1); b=int(.4*SR); h=int(.1*SR); e=np.array([(k[i:i+b]**2).mean(0).sum() for i in range(0,len(k)-b,h)]); l=-.691+10*np.log10(e+1e-12); g=e[l>-70]; r=-.691+10*np.log10(g.mean())-10; return -.691+10*np.log10(e[(l>-70)&(l>r)].mean())
def limit(x,ceil): # 前看式限幅
    p=np.abs(x).max(1); w=int(.0025*SR); g=np.minimum(1,ceil/np.maximum(p,1e-9)); 
    from numpy.lib.stride_tricks import sliding_window_view as sw
    g=np.pad(g,(w,w),constant_values=1); g=sw(g,2*w+1).min(1); r=np.copy(g); a=np.exp(-1/(.060*SR))
    for i in range(1,len(r)): r[i]=min(g[i],1-(1-r[i-1])*a)
    k=np.hanning(2*w+1); k/=k.sum(); r=np.convolve(np.pad(r,(w,w),'edge'),k,'valid'); return x*np.minimum(r,g if False else r)[:,None]
CE=10**(-2.0/20); 
gain=10**((-16-lufs(x))/20); y=x*gain
for _ in range(6): y=limit(x*gain,CE); d=-16-lufs(y); gain*=10**(d/20)
y=np.clip(y,-CE*1.02,CE*1.02); f=int(.05*SR); y[-f:]*=np.linspace(1,0,f)[:,None]
print('LUFS',round(lufs(y),2),'peak dBFS',round(20*np.log10(np.abs(y).max()),2))
o=os.path.join(T,'..','assets','sound.wav'); W=wave.open(o,'wb'); W.setnchannels(2); W.setsampwidth(2); W.setframerate(SR); W.writeframes((y*32767+rng.uniform(-.5,.5,y.shape)).astype('<i2').tobytes()); W.close(); print(o,len(y)/SR,'s')
