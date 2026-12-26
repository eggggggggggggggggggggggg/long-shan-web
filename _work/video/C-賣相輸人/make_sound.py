"""用 numpy 合成整支片的聲音，亂數種子固定。用法: python make_sound.py → assets/sound.wav
時間用格數（30fps），跟 index.html 的時間軸對齊。沒有音樂檔、沒有人聲。"""
import subprocess,wave,re
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent; SR=48000; DUR=19.9; N=int(SR*DUR); R=np.random.default_rng(2225)
dry=np.zeros((N+SR*4,2)); wet=np.zeros((N+SR*4,2))
t_=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo,hi,s=.35):
    """頻域濾波，邊緣用對數平滑"""
    X=np.fft.rfft(x,len(x)*2); f=np.fft.rfftfreq(len(x)*2,1/SR)+1e-6
    g=1/(1+np.exp(-np.log2(f/lo)/s*4))/(1+np.exp(np.minimum(60,np.log2(f/hi)/s*4))); return np.fft.irfft(X*g)[:len(x)]
def noise(d,lo,hi): x=bp(R.normal(size=int(d*SR)),lo,hi); return x/(np.abs(x).max()+1e-9)
def put(fr,x,g=1,pan=0,rv=.12):
    i=int(round(fr/30*SR)); a=(pan+1)*np.pi/4; s=np.stack([x*np.cos(a),x*np.sin(a)],1)*g*1.414; dry[i:i+len(s)]+=s; wet[i:i+len(s)]+=s*rv
def edge(x,a=.002,b=.01):
    n,m=int(a*SR),int(b*SR); x=x.copy(); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m); return x
def osc(f): return np.sin(2*np.pi*np.cumsum(f)/SR)
# ---- 樂器 ----
def tok(f=430,d=.12,k=.022):       # 小東西碰到木頭
    t=t_(d); x=osc(f*(1+.35*np.exp(-t/.004)))*np.exp(-t/k)+.5*osc(np.full_like(t,f*2.43))*np.exp(-t/(k*.5)); x[:len(t)]+=noise(d,900,5000)*np.exp(-t/.003)*.5; return edge(x,.0005)
def clunk(f=150,d=.35):            # 重一點的木頭聲
    t=t_(d); return edge(osc(f*(1+.6*np.exp(-t/.012)))*np.exp(-t/.06)+.45*osc(np.full_like(t,f*2.7))*np.exp(-t/.03)+.5*noise(d,300,2600)*np.exp(-t/.010),.0005)
def drum(f=62,d=1.1,k=.30,slap=.7): # 大鼓。手機喇叭放不出 200Hz 以下，所以鼓身（300-850）和鼓皮（1-3.2k）要夠
    t=t_(d); b=osc(f*(1+1.5*np.exp(-t/.022)))*np.exp(-t/k); m=osc(f*2.05*(1+.5*np.exp(-t/.02)))*np.exp(-t/(k*.42))*.80; o=osc(np.full_like(t,f*3.3))*np.exp(-t/.09)*.6+osc(np.full_like(t,f*5.6))*np.exp(-t/.065)*.75+osc(np.full_like(t,f*8.3))*np.exp(-t/.045)*.6
    body=noise(d,300,850)*np.exp(-t/.060)*1.5; skin=noise(d,1000,3200)*np.exp(-t/.020)*1.2
    return edge(np.tanh((b*.40+m*.7+o+body+(.45+slap*.8)*skin)*1.35)/1.1,.0008,.05)
def gong(d=4.2,f0=128):            # 大鑼：高頻慢慢綻開，音高微微往下掉
    t=t_(d); x=np.zeros_like(t); rat=[1,1.49,1.98,2.44,2.91,3.46,4.12,4.87,5.71,6.62,7.9,9.3,11.2,13.1,15.7,18.4,22.3,26.1,31.5]
    for i,r in enumerate(rat):
        at=.004+.045*i/len(rat)*3; dc=1.7/(1+.14*i); x+=osc(f0*r*R.uniform(.992,1.008)*(1+.035*np.exp(-t/.35)))*(1-np.exp(-t/at))*np.exp(-t/dc)*(1/(1+.07*i))*(1+.25*np.sin(2*np.pi*R.uniform(2,6)*t+i))
    x/=np.abs(x).max(); return edge(np.tanh(1.5*(x+.22*noise(d,1800,9000)*np.exp(-t/.16))),.0008,.6)
def xiao(d=.55,f0=560):            # 小鑼：音高往上翹
    t=t_(d); f=f0*(1-.13*np.exp(-t/.07)); x=sum(a*osc(f*r)*np.exp(-t/k) for r,a,k in((1,1,.17),(1.52,.55,.13),(2.31,.5,.10),(3.6,.35,.06),(5.2,.22,.04))); return edge(x/1.8+noise(d,2500,9000)*np.exp(-t/.02)*.25,.0006,.05)
def bo(d=.5,k=.12):                # 鈸
    t=t_(d); x=noise(d,2600,13000)*np.exp(-t/k); x+=.5*sum(osc(np.full_like(t,f))*np.exp(-t/(k*.9)) for f in(2710,3530,4290,5170,6410,7730))/6; return edge(x,.001,.05)
def whoosh(d,lo,hi,pk=.6):
    t=np.linspace(0,1,int(d*SR)); x=np.zeros_like(t); fs=np.geomspace(lo,hi,5)
    for i,f in enumerate(fs): x+=noise(d,f*.7,f*1.5)*np.exp(-((t-(i+.5)/5)/.22)**2)
    return edge(x*np.where(t<pk,(t/pk)**2,((1-t)/(1-pk))**1.5),.004,.02)
def creak(d,f0,f1,rate0,rate1):    # 木頭吱嘎：一顆一顆的黏滑
    t=t_(d); r=np.linspace(rate0,rate1,len(t)); ph=np.cumsum(r)/SR; p=(np.diff(np.floor(ph),prepend=0)>0).astype(float)*R.uniform(.5,1,len(t)); k=t_(.03); f=np.linspace(f0,f1,3)
    ir=sum(np.sin(2*np.pi*g*k)*np.exp(-k/.005) for g in(f[1],f[1]*1.7,f[1]*2.9)); n=len(p)+len(ir); return edge(np.fft.irfft(np.fft.rfft(p,n)*np.fft.rfft(ir,n),n)[:len(t)]*np.sin(np.pi*np.linspace(.04,.96,len(t)))**.5,.01,.03)
def pen(d,seed=0):                 # 粗筆刷過紙板
    t=np.linspace(0,1,int(d*SR)); return edge(noise(d,1500,6500)*(.55+.45*np.abs(np.sin(2*np.pi*(1.2*t+.1*seed))))*np.sin(np.pi*np.clip(t,.02,.98))**.4,.004,.02)
def rip(d=.20):                    # 撕日曆
    t=np.linspace(0,1,int(d*SR)); x=noise(d,1800,8500)*(.35+.65*(R.random(len(t))>.55)); return edge(bp(x,1200,9000)*np.where(t<.25,t/.25,(1-t)**.8),.002,.03)
def rustle(d=.12): t=np.linspace(0,1,int(d*SR)); return edge(noise(d,2500,9000)*np.sin(np.pi*t)**2,.004,.02)
# ---- 1 醜梅子掉下來，34 格撞到「人」----
put(12,tok(410),.80,.35); put(12,clunk(210,.2),.28,.35); put(26,tok(470),.46,.42); put(27,edge(noise(.22,160,700)*np.linspace(.2,1,int(.22*SR))**1.5,.01,.01),.16,.35)
put(34,tok(620,.10,.018),.52,.3); put(34,clunk(240,.2),.42,.28); put(35,creak(.18,900,1300,60,150),.30,.2); put(45,clunk(165),.74,.1); put(45,tok(330,.1),.16,.05); put(49,tok(300,.08),.10,.1)
# ---- 2 「小」縮下去，大的砸下來 ----
t=t_(.17); put(71,edge(osc(np.geomspace(980,190,len(t))*(1+.05*np.sin(2*np.pi*34*t)))*np.linspace(1,.35,len(t)),.004,.03),.40,.1); put(75,tok(300,.1),.28,.05)
put(74,whoosh(.2,300,1300,.9),.10,.4); put(80,clunk(112,.4),1.0,.35); put(80,tok(300,.14,.03),.50,.35); put(80,noise(.16,320,1500)*np.exp(-t_(.16)/.035),.62,.35)
put(88,tok(520),.40,.1); put(90,pen(.31),.56,.1)
# ---- 3 「酸」倒抽一口氣，憋住發抖，彈開 ----
put(115,clunk(118,.4),.84,.0); put(115,tok(1750,.16,.030),.20,.15); put(118,tok(1500,.1,.02),.09,-.1)
q=np.linspace(0,1,int(.30*SR)); put(120,edge(noise(.30,3600,9500)*q**.9,.01,.012),.60,.2)
d=.47; q=np.linspace(0,1,int(d*SR)); put(129,edge(osc((1080+120*q)*(1+.05*np.sin(2*np.pi*15*q*d)))*(.55+.45*np.sin(2*np.pi*15*q*d))*np.minimum(1,q*8),.01,.015),.13,.25)
t=t_(.12); put(143,edge(osc(np.geomspace(240,820,len(t)))*np.exp(-t/.035),.001),.52,.25)
# ---- 4 日曆撕三張 ----
for i,f in enumerate((171,180,189)): put(f-2,rip(),.32+.04*i,.25); put(f,tok(640,.2,.036),.36+.04*i,.15,.22); put(f,creak(.10,420,380,50,30),.16,.05)
put(189,clunk(170,.25),.50,.15); put(212,rustle(),.10,.2)
# ---- 5 ----
put(246,creak(.12,1500,1500,90,140),.07,.3)
for f,a in((1046.5,1),(1568,.5),(2093,.35),(3140,.15)): t=t_(1.1); put(250,edge(np.sin(2*np.pi*f*t)*np.exp(-t/.32),.003),.19*a,.3,.4)
g=gong(1.4,128)[::-1]; put(279-1.25*30,edge(g[-int(1.25*SR):]*np.linspace(0,1,int(1.25*SR))**2.2,.05,.01),.24,0,.25); put(251,whoosh(.5,220,1500,.7),.18,.2,.2)
# ---- 6 輸人（鼓）不輸陣（鑼）----
put(282,drum(62,1.2,.34),.92,0,.22); put(282,bo(.35,.07),.30,.1)
put(291,drum(78,.6,.16),.80,-.25,.18); put(291,xiao(.4,520),.20,-.2); put(294,drum(78,.6,.16),.84,.0,.18); put(294,xiao(.4,580),.22,0); put(298,drum(58,1.2,.36),.98,.1,.22); put(298,gong(3.0,132),.50,0,.25); put(298,bo(.7,.18),.46,.15)
put(306,whoosh(.28,300,1400),.10,.2); put(313,clunk(130,.3),.40,0); put(316,clunk(150,.3),.34,0)
# 踏步：六拍，鼓踩在落地，鈸和小鑼踩在中間
O=8
for i,f in enumerate((312,320,328,336,344,352)):
    f+=O; put(f,drum(62 if i%2==0 else 70,.8,.22),.76+.03*i,(-.25,.1,-.1,.2,-.1,0)[i],.2)
    put(f,clunk(190,.22),.18+.05*i,(-.4,.4,-.2,.3,-.1,0)[i])          # 罐子落地
    put(f+4,bo(.36,.08),.38+.02*i,.35,.2)
    if i%2: put(f,xiao(),.42,-.3,.25); put(f+4,xiao(.4,600),.28,-.3,.25)
    put(f+4,drum(110,.35,.09,.9),.30,.25)
for k,(f,g) in enumerate(((356,.34),(357.4,.40),(358.8,.46),(360,.56))): put(f+O,drum(116,.3,.08,1),g,.2-.1*k)
put(361+O,whoosh(.32,240,1700,.8),.14,0,.1)
# 跺腳
put(370+O,drum(54,1.8,.50,.9),1.12,0,.3); put(370+O,drum(82,.7,.18),.55,-.2,.25); put(370+O,gong(4.4,122),.66,.05,.3); put(370+O,bo(1.2,.32),.66,.1,.3); put(370+O,clunk(140,.4),.5,0)
put(371+O,whoosh(.26,180,900,.8),.24,0); put(376+O,clunk(92,.3),.36,0)
put(381+O,clunk(230,.25),.72,.1,.2); put(381+O,tok(880,.1),.25,.1)
put(389+O,tok(390,.12),.50,.4); put(399+O,tok(440,.1),.22,.4)
# 點名：脆梅、梅漿、薑片，一人一聲鼓加小鑼
for i,f in enumerate((403,419,435)):
    put(f-5,whoosh(.17,300,1500,.7),.10,(-.3,.3,-.3)[i]); put(f,drum(74+4*i,.6,.15),.74+.04*i,(-.25,.25,-.25)[i],.2); put(f+1,xiao(.5,(540,600,680)[i]),.46,(.2,-.2,.2)[i],.25); put(f+1,clunk(210,.2),.40,(.2,-.2,.2)[i])
    put(f+8,bo(.3,.06),.24,.3,.2)
# ---- 7 翻牌、片尾小動作 ----
put(451,whoosh(.24,260,1300,.8),.20); put(460,clunk(175,.3),.62,0,.2); put(460,drum(66,.9,.24,.5),.60,0,.25); put(460,gong(4.0,136),.26,0,.35); put(464,tok(410,.12),.44,.4); put(468,xiao(.9,540),.20,-.2,.4)
for n,(t0,g) in enumerate(((498,.17),(534,.15))):      # 全隊原地踏一步：瓶罐依序輕輕落地
    for j,c in enumerate((5,5,7)):
        for i in range(c): f=t0+((c-1-i) if n else i)*1.5+j*2+6; put(f,tok(R.uniform(900,2100),.09,.012),g*R.uniform(.6,1),-.5+i/(c-1)); put(f,clunk(R.uniform(200,280),.12),g*.8,-.5+i/(c-1))
put(522,tok(430,.12),.34,.4); put(558,tok(400,.12),.40,.4); put(558,clunk(210,.2),.16,.4)
# ---- 空間、壓限、響度 ----
k=t_(.9); ir=np.stack([bp(R.normal(size=len(k)),180,6500)*np.exp(-k/.19) for _ in range(2)],1); ir/=np.sqrt((ir**2).sum(0)); n=len(wet)+len(ir)
rev=np.stack([np.fft.irfft(np.fft.rfft(wet[:,c],n)*np.fft.rfft(ir[:,c],n),n)[:len(wet)] for c in(0,1)],1)
mix=(dry+rev*.9)[:N]
for c in(0,1): mix[:,c]=bp(mix[:,c],34,30000,.6)   # 手機喇叭放不出來的超低頻切掉，省下音量
fade=np.ones(N); a,b=int(18.7*SR),int(19.6*SR); fade[a:b]=np.cos(np.linspace(0,np.pi/2,b-a))**1.5; fade[b:]=0; mix*=fade[:,None]
def limit(x,c=.80):
    p=np.abs(x).max(1); w=int(.004*SR); g=np.minimum(1,c/np.maximum(p,1e-9))
    for s in range(1,w,max(1,w//24)): g[:-s]=np.minimum(g[:-s],np.minimum(1,c/np.maximum(p[s:],1e-9)))   # 提早壓
    o=np.empty_like(g); v=1.; r=np.exp(-1/(.06*SR))
    for i,q in enumerate(g): v=q if q<v else 1-(1-v)*r if 1-(1-v)*r<q else q; o[i]=v
    return x*np.convolve(o,np.ones(48)/48,'same')[:,None]
def save(x):
    y=(np.clip(x,-1,1)*32767).round().astype('<i2'); w=wave.open(str(H/'assets/sound.wav'),'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()
def lufs():
    e=subprocess.run(['ffmpeg','-hide_banner','-i',str(H/'assets/sound.wav'),'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,errors='replace').stderr.split('Summary')[-1]
    return float(re.search(r'I:\s+(-?[\d.]+)',e)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',e)[1])
g=.5
for _ in range(5):
    y=limit(mix*g); save(y); L,P=lufs(); print(f'增益 {g:.3f}  響度 {L} LUFS  峰值 {P} dBTP')
    if abs(L+16)<.15: break
    g*=10**((-16-L)/20)

# ---- 自我檢查：手機喇叭聽得到的部分（350Hz 以上），每一下最大的 60 毫秒 ----
hp=np.stack([bp(y[:,c],350,30000,.15) for c in(0,1)],1).mean(1); w=int(.06*SR)
def lv(f,x=hp): i=int(f/30*SR); q=x[i:i+int(.2*SR)]**2; return 10*np.log10(np.convolve(q,np.ones(w)/w,'valid').max()+1e-12)
print('350Hz 以上 dB：','  '.join(f'{n} {lv(f):.1f}' for n,f in(('梅子落地',12),('撞到人',34),('大梅子',80),('日曆一',171),('日曆三',189),('輸人',282),('不',291),('輸',294),('陣',298),('踏步',320),('跺腳',378),('脆梅',403),('翻牌',460))))
