"""全部用算的聲音，沒有取樣、沒有現成音樂。用法: python src/sound.py assets/mix.wav   （亂數種子固定，每次一樣）
時間都用影片格數，跟 film.js 的 PULL、CY、ST6 對齊。"""
import numpy as np, sys, wave, subprocess, re
from scipy.signal import butter, sosfilt, lfilter, fftconvolve
SR=48000; DUR=19.8; N=int(SR*DUR); T=lambda f:int(round(f/30*SR)); rng=np.random.default_rng(20260412)
dry=np.zeros((N,2)); wet=np.zeros((N,2))
def add(x,f,g=1,pan=0,rv=.2):
    i=T(f); x=np.atleast_2d(x.T).T; n=min(len(x),N-i)
    if n<=0: return
    a=np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.414; y=(x[:n]*a if x.shape[1]==1 else x[:n]); dry[i:i+n]+=y*g; wet[i:i+n]+=y*g*rv
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def lpf(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
t_=lambda s:np.arange(int(SR*s))/SR
def modes(s,fs,ds,am): t=t_(s); return sum(a*np.exp(-t/d)*np.sin(2*np.pi*f*t+k) for k,(f,d,a) in enumerate(zip(fs,ds,am)))
def creak(f0,f1,k,force=1):                       # 枝條繃緊：黏住、滑開、黏住，一顆一顆的脈衝打在木頭的共鳴上
    s=(f1-f0)/30; n=int(SR*(s+.06)); x=np.zeros(n); t=.0
    while t<s:
        u=t/s; rate=(74-26*u)*k*(1+.22*rng.normal()); a=np.sin(np.pi*min(1,u*1.05))**.6*(.55+.45*rng.random()); i=int(t*SR)
        if i<n: x[i]+=a*(1 if rng.random()>.15 else .3)
        t+=1/max(18,rate)
    b=modes(.07,[178*k,330*k,560*k,1040*k,1730*k,2550*k],[.020,.015,.011,.008,.005,.003],[.5,1,.9,.7,.42,.22]); y=fftconvolve(x,b)[:n]
    sw=bp(rng.normal(size=n),500*k,1500*k)*np.interp(np.arange(n)/n,[0,.3,.85,1],[0,.12,.22,0]); return (y+sw)*force
def rustle(s,cnt,lo=2600,hi=9500,seed=1,shape=1.6):   # 葉子：很多短短的高頻
    r=np.random.default_rng(seed); n=int(SR*s); y=np.zeros((n+4000,2))
    for _ in range(cnt):
        u=r.random()**shape; i=int(u*n); m=int(SR*r.uniform(.006,.030)); c=r.uniform(lo,hi); g=bp(r.normal(size=m+400),c*.7,min(20000,c*1.35))[400:]*np.hanning(m)**.8*r.uniform(.25,1)*(1-u*.65); p=r.uniform(-.8,.8); y[i:i+m,0]+=g*(1-p)*.5; y[i:i+m,1]+=g*(1+p)*.5
    return y
def whoosh(s,a,b,seed=2):                         # 掃頻
    r=np.random.default_rng(seed); n=int(SR*s); x=r.normal(size=n+2000); t=np.linspace(0,1,n); out=np.zeros(n); M=24
    fc=np.exp(np.interp(t,[0,.35,1],[np.log(a),np.log(b),np.log(a*.8)]))
    ed=np.linspace(0,n,M+1).astype(int); wn=np.hanning(2*(n//M)+2)
    for i in range(M+1):
        c=int(i*n/M); f=fc[min(n-1,c)]; g=bp(x,f*.72,f*1.4)[2000:2000+n]; w=np.clip(1-np.abs(np.arange(n)-c)/(n/M),0,1); out+=g*w
    return out*np.sin(np.pi*np.clip(t,0,1)**.55)**1.5
def ks(freq,s,bright=.5,damp=.996,seed=3):          # 撥弦 Karplus-Strong，帶小數延遲調準音
    r=np.random.default_rng(seed); n=int(SR*s); per=SR/freq-.5; D=int(per); fr=per-D; ex=r.uniform(-1,1,D+1); ex=lfilter([1-bright],[1,-bright],ex); ex-=ex.mean(); pk=int(D*.17); ex=ex-.85*np.roll(ex,pk)
    x=np.zeros(n); x[:D+1]=ex; a=np.zeros(D+3); a[0]=1; a[D]=-damp*.5*(1-fr); a[D+1]=-damp*.5; a[D+2]=-damp*.5*fr; y=lfilter([1],a,x)
    y=y/np.abs(y).max(); body=y*.75+bp(y,170,320)*.55+bp(y,430,900)*.3; at=np.minimum(1,np.arange(n)/(.0012*SR)); return hp(body*at,70)
def note(freq,s,hold=None,seed=3):
    y=ks(freq,s,.42,.9965,seed)+.42*ks(freq/2,s,.62,.9975,seed+50)+.10*np.pad(modes(s,[freq,freq*2],[.7,.35],[1,.35]),(0,0))[:int(SR*s)]
    if hold is not None: n=len(y); k=np.arange(n)/SR; y=y*np.where(k<hold,1,np.exp(-(k-hold)/.10))     # 放手時手也離開弦，音收短
    e=np.minimum(1,(len(y)-np.arange(len(y)))/(.05*SR)); return y*e
def knock(k=1,g=1):                              # 玻璃罐放到木桌上
    w=modes(.30,[176*k,292*k,540*k,905*k,1420*k],[.055,.038,.022,.012,.007],[1,.85,.55,.32,.2]); gl=modes(.30,[2310*k,3720*k,5280*k],[.075,.045,.022],[.075,.05,.025]); c=hp(rng.normal(size=len(w)),1800)*np.exp(-t_(.30)/.0016)*.35; return (w+gl+c)*g
D4,F4,G4,A4=293.66,349.23,392.0,440.0
# 底噪：很淡的風。10.4 到 10.9 秒整個切掉
n0=rng.normal(size=(N,2)); air=np.stack([lpf(hp(n0[:,i],180),900,1)+.10*hp(n0[:,i],3500) for i in (0,1)],1); f=np.arange(N)/SR*30
env=(.7+.3*np.sin(f/47))*np.interp(f,[0,6,206,217,232,304,310,322,331,500,560,580,594],[.5,1,1,3.4,1,1,0,0,.8,.9,.6,0,0]); air=air*env[:,None]*.0085
# 每次動手：a 開始拉、b 到底、r 放手（跟 film.js 的 PULL 一樣）
P=[(6,18,21,1.0,1.0),(69,80,130,.94,.8),(144,148,150.5,1.12,.55),(152.5,159,198,1.02,.9),(215,229,268,.80,.8),(295,310,322,.68,1.15)]
QUIET=.62                                         # 放手和灌色都收小約 4 dB，讓梗斷那一下跳出來
for i,(a,b,r,k,g) in enumerate(P):
    add(lpf(creak(a-1.5,b,k),3400),a-1.5,.21*g,-.25,.16)
    if i<5:
        w={0:.95,1:.8,2:.45,3:.85,4:.5}[i]*QUIET; add(whoosh(.26 if i<4 else .42,520*(1 if i<4 else .7),1900*(1 if i<4 else .7),30+i),r-.5,.34*w,-.15,.25); add(rustle(.55 if i<4 else .8,int(34*w/QUIET)+8,seed=40+i),r+.5,.58*w,0,.25)
        add(modes(.35,[92*k,151*k],[.10,.06],[1,.5]),r+.2,.30*w,-.2,.1)
# 鏡頭後退
add(whoosh(.75,260,760,62),54,.15,0,.3)
# 梅精的紙盒從罐子後面滑出來
bxs=bp(rng.normal(size=int(SR*.20)),700,2600)*np.hanning(int(SR*.20))**.7*(1+.5*np.sin(2*np.pi*62*t_(.20))); add(bxs,81.5,.16,-.4,.2)
# 換氣：只有葉子
add(rustle(.95,170,2200,8800,60,1.0)*np.interp(np.linspace(0,1,int(SR*.95)+4000),[0,.42,1],[.05,1,0])[:,None],206,.50,0,.3); add(whoosh(1.0,380,1100,61),205,.22,0,.3)
# 灌色：叩 + 撥弦
for (f0,rel,nt,k,pn,s) in ((86,130,D4,1.10,-.25,3),(157,198,F4,1.0,-.2,5),(229.5,268,G4,.97,-.2,7)):
    add(knock(k),f0+.4,.62*QUIET,pn,.22); add(note(nt,2.4,(rel-f0)/30+.02,s),f0+.7,.52,pn*.6,.34)
# 梗斷：前面全靜，這一下最清楚。脆的部分集中在 1 到 4 kHz（手機喇叭放得出來）
L_=int(SR*.30); sn=np.zeros(L_); m=int(SR*.0025); sn[:m]=np.hanning(2*m)[m:]*1.0; q=rng.normal(size=L_); tt=np.arange(L_)/SR
sn+=bp(q,1000,4200)*np.exp(-tt/.0095)*1.5+hp(q,4200)*np.exp(-tt/.004)*.45+modes(.30,[430,980,1540,2350,3300],[.026,.018,.014,.010,.007],[.45,.9,1.0,.8,.5])*.9
for dt_,a_ in ((.011,.55),(.024,.32),(.043,.16)): i=int(dt_*SR); sn[i:]+=bp(q[::-1].copy(),1200,5200)[:L_-i]*np.exp(-tt[:L_-i]/.004)*a_*1.3      # 纖維接著裂開
add(np.tanh(sn*1.1)/1.0,322,1.18,-.12,.34); add(rustle(.85,44,seed=71),323,.44,.2,.25); add(modes(.5,[74,118],[.15,.09],[1,.5]),322.3,.24,-.2,.1); add(whoosh(.40,1500,420,70),323.5,.16,-.2,.2)
# 放到桌上：低的收小，加一層木頭的敲擊聲；梅漿同一格灌滿顏色，第四個音
def thud(g): x=modes(.28,[92,143,236],[.050,.034,.018],[.50,.36,.30])+modes(.28,[420,690,1080,1560],[.026,.019,.012,.007],[.95,.85,.55,.28])+bp(rng.normal(size=int(SR*.28)),500,2200)*np.exp(-t_(.28)/.006)*.45; return x*g
add(thud(1),336.2,.66,-.3,.18); add(thud(1),342.4,.24,-.3,.16); add(thud(1),346.2,.10,-.3,.16); add(note(A4,3.2,None,9),336.9,.60,-.05,.40)
# 台階升起、三樣一件一件放上來
add(whoosh(.40,240,520,80),386,.18,-.2,.2); add(knock(.72),397,.16,-.2,.2)
for f0,nt,k,s in ((401,D4,1.10,13),(407,F4,1.0,15),(413,G4,.97,17)): add(whoosh(.30,700,1500,s+60),f0-10,.12,-.1,.2); add(knock(k),f0+.2,.44,-.25,.22); add(note(nt,2.2,None,s),f0+.5,.50,-.1,.36)
# 翻到電話：四個音一起
add(whoosh(.34,420,1000,90),437.6,.18,0,.2)
for j,(nt,g) in enumerate(((D4/2,.55),(A4/2,.42),(D4,.62),(F4,.55),(G4,.52),(A4,.62))): y=note(nt,4.4,None,20+j); y=y*np.interp(np.arange(len(y))/SR,[0,2.7,3.9,4.4],[1,.8,0,0]); add(y,443+j*1.15,g*.80,-.3+.12*j,.45)
# 電話三段各被拉一下：很輕的木頭聲，不像電話鈴
for f0,k in ((490,1.0),(503,1.12),(516,.90)): add(modes(.16,[330*k,610*k,1150*k],[.030,.020,.010],[1,.6,.3]),f0+4.6,.13,-.1,.3)
# 枝頭又垂下一顆青的
add(rustle(.60,30,seed=77),555,.34,.1,.3); add(modes(.4,[96,160],[.10,.06],[1,.5]),560,.09,.1,.2)
# 小房間殘響
r=np.random.default_rng(5); L=int(SR*1.1); ir=r.normal(size=(L,2))*np.exp(-np.arange(L)/SR/.24)[:,None]; ir[:int(SR*.007)]=0; ir=np.stack([lpf(hp(ir[:,i],220),5200,1) for i in (0,1)],1); ir/=np.sqrt((ir**2).sum(0))
rev=np.stack([fftconvolve(wet[:,i],ir[:,i])[:N] for i in (0,1)],1); gate=np.interp(f,[0,308,310.6,321.6,322,594],[1,1,0,0,1,1]); mix=(dry+rev*.9)*gate[:,None]+air
mix*=np.interp(f,[0,1.2,570,584,594],[0,1,1,0,0])[:,None]
def limit(x,c=.76):                                   # 預看 3 毫秒的限幅，峰值用 4 倍取樣量
    from scipy.signal import resample_poly
    p=np.abs(resample_poly(x,4,1,axis=0)).max(1)[:4*N].reshape(N,4).max(1); g=np.minimum(1,c/np.maximum(p,1e-9)); k=int(SR*.003)
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g=minimum_filter1d(g,2*k+1); a=np.exp(-1/(SR*.060)); y=np.empty(N); v=1.
    for i in range(N): v=min(g[i],1-(1-v)*a) if g[i]>v else g[i]; y[i]=v
    return x*uniform_filter1d(y,k)[:,None]
def save(x,p):
    with wave.open(p,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767+np.random.default_rng(1).uniform(-.5,.5,x.shape)*(np.abs(x).max(1,keepdims=True)>0)).round().astype('<i2').tobytes())
def meas(p):
    s=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,errors='ignore').stderr.split('Summary')[-1]; return float(re.search(r'I:\s+(-?[\d.]+)',s)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',s)[1])
g=.5
for _ in range(6):
    y=limit(mix*g); save(y,sys.argv[1]); I,tp=meas(sys.argv[1]); print(f'增益 {g:.2f}  響度 {I} LUFS  真峰值 {tp} dBTP')
    if abs(I+16)<.25: break
    g*=10**((-16-I)/20)
