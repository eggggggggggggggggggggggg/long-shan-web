/* 轉盤、商品、筷子、道具的畫法。畫面全部由時間 t（秒）算出來，沒有計時器、沒有未固定的亂數。 */
(function(){
const W=1080,H=1920,FPS=30,TAU=Math.PI*2,D2R=Math.PI/180;
const clamp=(v,a,b)=>v<a?a:v>b?b:v, lerp=(a,b,t)=>a+(b-a)*t;
/* 關鍵格：[格, 值, 緩動]。緩動是「從上一個關鍵格走到這一格」的走法 */
function track(keys){
  const k=keys.map(q=>({f:q[0],v:q[1],e:typeof q[2]==='function'?q[2]:gsap.parseEase(q[2]||'sine.inOut')}));
  return f=>{ if(f<=k[0].f) return k[0].v; for(let i=1;i<k.length;i++) if(f<k[i].f){const a=k[i-1],b=k[i]; return a.v+(b.v-a.v)*b.e((f-a.f)/(b.f-a.f));} return k[k.length-1].v; };
}
/* 預先跑彈簧：輸入每 1/240 秒一個值，輸出同樣取樣率。重複算結果都一樣 */
function spring(input,hz,freq,zeta){ const n=input.length,o=new Float32Array(n); let x=0,v=0; const w=TAU*freq,dt=1/hz; for(let i=0;i<n;i++){ v+=(-w*w*x-2*zeta*w*v+input[i])*dt; x+=v*dt; o[i]=x;} return o; }
const sampler=(arr,hz)=>f=>{const p=clamp(f/FPS*hz,0,arr.length-1.001),i=p|0; return arr[i]+(arr[i+1]-arr[i])*(p-i);};
/* 雜訊抖動：由格數決定 */
const jit=(f,s)=>Math.sin(f*2.399+s*7.1)*.6+Math.sin(f*4.113+s*3.7)*.4;

const cv=(w,h)=>{const c=document.createElement('canvas');c.width=Math.max(1,Math.ceil(w));c.height=Math.max(1,Math.ceil(h));return c;};
const PAD=26, BL=[0,1.2,2.4,3.6,5,6.5];
function sprite(img,Q=1){   // Q：圖比畫面上的大小多留幾倍，模糊半徑要跟著放大
  const w=img.naturalWidth,h=img.naturalHeight,s={w,h,b:[]};
  for(const r of BL){const c=cv(w+PAD*2,h+PAD*2),x=c.getContext('2d'); if(r)x.filter=`blur(${r*Q}px)`; x.drawImage(img,PAD,PAD); s.b.push(c);}
  // 影子剪影
  let c=cv(w+PAD*2,h+PAD*2),x=c.getContext('2d'); x.filter=`blur(${9*Q}px)`; x.drawImage(img,PAD,PAD); x.filter='none'; x.globalCompositeOperation='source-in'; x.fillStyle='#4a2205'; x.fillRect(0,0,c.width,c.height); s.sh=c;
  // 檯面倒影：上下顛倒、往下淡掉
  const rh=Math.min(h,Math.round(150*Q)); c=cv(w+PAD*2,rh); x=c.getContext('2d'); x.filter='blur(2px)'; x.save(); x.scale(1,-1); x.drawImage(img,PAD,-h); x.restore(); x.filter='none'; x.globalCompositeOperation='destination-in'; const g=x.createLinearGradient(0,0,0,rh); g.addColorStop(0,'rgba(0,0,0,.42)'); g.addColorStop(1,'rgba(0,0,0,0)'); x.fillStyle=g; x.fillRect(0,0,c.width,rh); s.rf=c; s.rh=rh;
  return s;
}
/* ---- 投影。世界單位：轉盤半徑 = 1，商品站在半徑 1 的圓上 ---- */
const proj=(c,x,y,z)=>{const s=c.F/(c.d+z); return [c.cx+x*s,c.yc+(c.h-y)*s,s];};
function ring(g,c,r,y,a0=0,a1=TAU,n=96){ for(let i=0;i<=n;i++){const a=a0+(a1-a0)*i/n,p=proj(c,r*Math.sin(a),y,-r*Math.cos(a)); i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]);} }
const COL={wallA:'#ffd152',wallB:'#f9b512',wallC:'#e59a06',wine:'#76102f',wineD:'#4d0a20',wineL:'#8f1a3d',cream:'#fff3d9'};
let noise;
function mkNoise(){ const c=cv(256,256),x=c.getContext('2d'),d=x.createImageData(256,256); let s=1234567; for(let i=0;i<65536;i++){ s=(s*1103515245+12345)&0x7fffffff; const v=(s>>16)&255; d.data[i*4]=d.data[i*4+1]=d.data[i*4+2]=v; d.data[i*4+3]=11;} x.putImageData(d,0,0); noise=c; }

function wall(g,c){
  let q=g.createRadialGradient(430,430,40,480,640,1100); q.addColorStop(0,COL.wallA); q.addColorStop(.55,COL.wallB); q.addColorStop(1,COL.wallC); g.fillStyle=q; g.fillRect(0,0,W,H);
}
function table(g,c){
  const R=1.72,b=proj(c,0,0,R),f=proj(c,0,0,-1.13);
  const a0=Math.acos(R/c.d); g.beginPath(); ring(g,c,R,0,a0,TAU-a0,80); g.lineTo(-900,H+50); g.lineTo(W+900,H+50); g.closePath();
  let q=g.createLinearGradient(0,b[1],0,H); q.addColorStop(0,'#8d1c3e'); q.addColorStop(clamp((f[1]-b[1])/(H-b[1]),.05,.95),COL.wine); q.addColorStop(1,'#560b24'); g.fillStyle=q; g.fill();
  g.lineWidth=Math.max(2,3.5*c.F/2600); g.strokeStyle='rgba(255,190,150,.34)'; g.beginPath(); ring(g,c,R-.004,0,a0,TAU-a0,80); g.stroke();
  // 桌面上的一片柔光
  q=g.createRadialGradient(300,f[1]+120,20,300,f[1]+120,720); q.addColorStop(0,'rgba(255,150,130,.16)'); q.addColorStop(1,'rgba(255,150,130,0)'); g.save(); g.beginPath(); ring(g,c,R,0,a0,TAU-a0,80); g.lineTo(-900,H+50); g.lineTo(W+900,H+50); g.closePath(); g.clip(); g.fillStyle=q; g.fillRect(0,0,W,H); g.restore();
}
function disc(g,c,u){
  const R=1.115,T=.030,top=.052;
  // 轉盤落在桌上的影子
  g.save(); g.filter=`blur(${18*c.F/2600+3}px)`; g.fillStyle='rgba(38,2,14,.62)'; g.beginPath(); const c2={...c,cx:c.cx+26*c.F/2600}; ring(g,c2,R*1.0,-.022); g.fill(); g.restore();
  // 側邊
  g.beginPath(); ring(g,c,R,-T,-Math.PI/2,Math.PI/2,60); ring2(g,c,R,0); g.closePath();
  const l=proj(c,-R,0,0)[0],r=proj(c,R,0,0)[0]; let q=g.createLinearGradient(l,0,r,0); q.addColorStop(0,'#9d7340'); q.addColorStop(.32,'#e8cb97'); q.addColorStop(.5,'#cfa86c'); q.addColorStop(1,'#80572a'); g.fillStyle=q; g.fill();
  // 檯面
  const a=proj(c,0,0,-R),b=proj(c,0,0,R);
  g.beginPath(); ring(g,c,R,0); g.closePath(); q=g.createLinearGradient(0,b[1],0,a[1]); q.addColorStop(0,'#f1d9a8'); q.addColorStop(.5,'#fbebc8'); q.addColorStop(1,'#fff6e2'); g.fillStyle=q; g.fill();
  g.save(); g.clip();
  // 左上柔光箱在亮漆面上的反光
  q=g.createRadialGradient(c.cx-240*c.F/2600,lerp(b[1],a[1],.62),0,c.cx-240*c.F/2600,lerp(b[1],a[1],.62),620*c.F/2600); q.addColorStop(0,'rgba(255,255,255,.75)'); q.addColorStop(1,'rgba(255,255,255,0)'); g.save(); g.fillStyle=q; g.fillRect(-900,b[1]-20,3000,a[1]-b[1]+40); g.restore();
  g.restore();
  // 邊框兩圈線、18 個刻度跟著轉，看得出轉盤在動
  g.strokeStyle='rgba(118,16,47,.78)'; g.lineWidth=Math.max(1.6,5*c.F/2600); g.beginPath(); ring(g,c,1.072,0); g.stroke();
  g.fillStyle='rgba(118,16,47,.78)';
  for(let i=0;i<36;i++){ const m=(i/2-u+.25)*20*D2R; if(Math.cos(m)<-.999) continue; const w=i%2?.010:.0045,r0=1.030,r1=1.060; g.beginPath(); [[r0,-w],[r1,-w],[r1,w],[r0,w]].forEach(([rr,dw],j)=>{const p=proj(c,rr*Math.sin(m+dw),0,-rr*Math.cos(m+dw)); j?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]);}); g.fill(); }
  g.strokeStyle='rgba(255,255,255,.95)'; g.lineWidth=Math.max(1.2,3*c.F/2600); g.beginPath(); ring(g,c,R-.004,0,-Math.PI/2,Math.PI/2,60); g.stroke();
}
function ring2(g,c,r,y){ for(let i=60;i>=0;i--){const a=-Math.PI/2+Math.PI*i/60,p=proj(c,r*Math.sin(a),y,-r*Math.cos(a)); g.lineTo(p[0],p[1]);} }

/* ---- 筷子：朱紅漆，手持端黑漆加金環。tip/butt 是螢幕座標，bend 是中段往垂直方向彎多少 px ---- */
function stick(g,tx,ty,bx,by,bend,k,opt={}){
  const N=30,dx=bx-tx,dy=by-ty,L=Math.hypot(dx,dy)||1,nx=-dy/L,ny=dx/L,P=[];
  for(let i=0;i<=N;i++){const s=i/N,q=bend*6.75*s*(1-s)*(1-s); P.push([tx+dx*s+nx*q,ty+dy*s+ny*q,(14+18.5*Math.pow(s,.85))*k]);}
  const Q=P.map((p,i)=>{const a=P[Math.max(0,i-1)],b=P[Math.min(N,i+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1; return [-(b[1]-a[1])/l,(b[0]-a[0])/l];});
  const hl=(Q[4][0]*-.62+Q[4][1]*-.78)>0?1:-1;          // 亮面朝左上
  const band=(o0,o1,i0,i1,cap)=>{g.beginPath(); for(let i=i0;i<=i1;i++){const p=P[i],q=Q[i]; const x=p[0]+q[0]*p[2]*o0,y=p[1]+q[1]*p[2]*o0; i===i0?g.moveTo(x,y):g.lineTo(x,y);} for(let i=i1;i>=i0;i--){const p=P[i],q=Q[i]; g.lineTo(p[0]+q[0]*p[2]*o1,p[1]+q[1]*p[2]*o1);} g.closePath(); if(cap){g.moveTo(P[0][0]+P[0][2],P[0][1]); g.arc(P[0][0],P[0][1],P[0][2],0,TAU);} };
  if(opt.shadow){ g.fillStyle=opt.shadow; band(-1,1,0,N,true); g.fill(); return; }
  g.fillStyle='#8d0f12'; band(-1,1,0,N,true); g.fill();
  g.fillStyle='#d3211b'; band(hl*-.55,hl*.93,0,N); g.fill(); g.beginPath(); g.arc(P[0][0]+Q[0][0]*hl*P[0][2]*.18,P[0][1]+Q[0][1]*hl*P[0][2]*.18,P[0][2]*.76,0,TAU); g.fill();
  g.fillStyle='#f0463a'; band(hl*.12,hl*.80,0,N); g.fill();
  // 止滑刻紋
  g.strokeStyle='rgba(90,4,8,.62)'; g.lineWidth=2.2*k; for(let j=0;j<5;j++){const s=(.022+j*.0135)*N,i=s|0,fr=s-i,p=P[i],p2=P[i+1],q=Q[i],x=lerp(p[0],p2[0],fr),y=lerp(p[1],p2[1],fr),w=p[2]*.96; g.beginPath(); g.moveTo(x-q[0]*w,y-q[1]*w); g.lineTo(x+q[0]*w,y+q[1]*w); g.stroke();}
  // 黑漆尾段、金環
  const m=Math.round(N*.74); g.fillStyle='#17100f'; band(-1,1,m,N); g.fill(); g.fillStyle='#3a2b29'; band(hl*.2,hl*.8,m,N); g.fill();
  g.fillStyle='#e8b64c'; band(-1.03,1.03,m-1,m); g.fill(); g.fillStyle='#fff0b8'; band(hl*.3,hl*.75,m-1,m); g.fill();
  g.fillStyle='rgba(255,240,225,.88)'; band(hl*.42,hl*.62,1,N-1); g.fill();
}
window.ENG={W,H,FPS,TAU,D2R,clamp,lerp,track,spring,sampler,jit,cv,sprite,proj,ring,COL,mkNoise,wall,table,disc,stick,PAD,BL,noise:()=>noise};
})();
