(function(){
'use strict';
var $=function(s,r){return (r||document).querySelector(s)}, $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var calm=window.matchMedia('(prefers-reduced-motion: reduce)');
var clamp=function(v,a,b){return v<a?a:v>b?b:v}, lerp=function(a,b,t){return a+(b-a)*t};

/* ═════════ 杯子 ═════════ */
var hero=$('#mix'), slot=$('#slot'), track=$('#track'), input=$('#ratio'), cv=$('#scene'), counter=$('.counter'), notch=$$('.notch').map(function(e){return {e:e,k:+e.style.getPropertyValue('--k')/4}}), who=$('.who');
var ctx=cv.getContext('2d'), off=document.createElement('canvas'), ox=off.getContext('2d');
var MIN=6, MAX=10, BOTTLE=600, CUP=500;
var ICE={6:6,7:6,8:5,9:4,10:3}, ICEWORD={6:'多冰',7:'多冰',8:'正常',9:'少冰',10:'少冰'};

/* L 液面、D 背後的大數字、K 拉桿：三個都追著 T（目標份數）跑，速度不同 */
var S={T:8,L:8,D:8,Dv:0,K:8,Kv:0,hot:0,hotT:0,pour:0,t:0}, drag=null;
var N=44, h=new Float32Array(N), v=new Float32Array(N), ice=[], drops=[], bubs=[], G=null, bgc='#BFF0DC', tbc='#FFC93C', dgc='#C2185B', dpr=1;

/* 迷你杯 */
var cupsBox=$('.cups'); for(var c=0;c<13;c++) cupsBox.appendChild(document.createElement('i'));

function label(){
  var n=+input.value, hot=S.hotT===1, ml=BOTTLE*(1+n), cups=Math.floor(ml/CUP);
  $$('[data-n]',hero).forEach(function(e){e.textContent=n});
  $$('.levels li').forEach(function(e){e.classList.toggle('on',+e.dataset.l===n)});
  $('[data-ice]').textContent=hot?'不放':ICEWORD[n];
  $$('[data-ml]').forEach(function(e){e.textContent=ml.toLocaleString('en-US')});
  $('[data-cups]').textContent=cups;
  $$('.cups i').forEach(function(e,i){e.classList.toggle('f',i<cups)});
  input.setAttribute('aria-valuetext','加 '+n+' 份水，'+$('.levels .on strong').textContent+'，一瓶大約調出 '+ml+' 毫升');
}
function setN(n,fromInput){
  n=clamp(Math.round(n),MIN,MAX);
  if(+input.value!==n||fromInput){input.value=n;label()}
  if(drag===null) S.T=n;
  iceCount(); wake();
}

function measure(){
  var hr=hero.getBoundingClientRect(), r=slot.getBoundingClientRect();
  dpr=Math.min(window.devicePixelRatio||1,hr.width<800?2:1.5);
  var H=r.height, W=r.width, x=r.left-hr.left+W/2, y=r.top-hr.top;
  var base=y+H, table=base-Math.max(34,H*.085);
  var mob=hr.width<=760;
  counter.style.height=(hr.height-table)+'px';
  var ch=Math.min(hr.height,base+90);
  cv.style.height=ch+'px';
  if(cv.width!==Math.round(hr.width*dpr)||cv.height!==Math.round(ch*dpr)){
    cv.width=off.width=Math.round(hr.width*dpr); cv.height=off.height=Math.round(ch*dpr);
  }
  var R=W/2, t=W*.036, was=G;
  G={w:hr.width,h:ch,x:x,y:y,H:H,W:W,R:R,t:t,table:table,mob:mob,ry:W*.055,
     y0:y+H*.085,yb:y+H*.925,Rb:R*.75,ir:W*.135,
     fs:mob?Math.min(480,H*1.36):Math.min(940,H*1.6),dw:mob?hr.width*1.02:Math.min(hr.width*.62,W*2.9),gap:ch*1.15};
  var wr=who.getBoundingClientRect(), side=wr.right-hr.left<x&&wr.bottom>r.top; G.wr=side?x-(wr.right-hr.left)-14:0; /* 說明文字在杯子左邊時，數字最寬只能到這裡 */
  G.F=G.yb-G.y0;
  if(was) ice.forEach(function(o){o.x*=G.W/was.W; o.y=G.y+(o.y-was.y)*G.H/was.H});
  G.lev=function(n){return G.yb-G.F*(1+n)/11};
  G.hw=function(yy){return lerp(G.R,G.Rb,(yy-G.y)/G.H)};
  G.ihw=function(yy){return G.hw(yy)-G.t};
}
function colors(){
  bgc=getComputedStyle(hero).backgroundColor; tbc=getComputedStyle(counter).backgroundColor;
  dgc=getComputedStyle(hero).getPropertyValue('--digit').trim()||'#C2185B';
}

/* 液面高度：u 從 -1 到 1 */
function surf(u){
  var f=(clamp(u,-1,1)+1)/2*(N-1), i=Math.min(N-2,f|0), a=f-i;
  return G.lev(S.L)+lerp(h[i],h[i+1],a);
}
function push(u,p,w){
  for(var i=0;i<N;i++){var d=(i/(N-1)*2-1-u)/w; v[i]+=p*Math.exp(-d*d)}
}

/* ─── 冰塊：浮力、碰撞、入水的水花 ─── */
function iceCount(){
  var want=S.hotT?0:ICE[+input.value], live=ice.filter(function(o){return !o.melt});
  for(var i=live.length;i<want;i++) ice.push({x:(i%3-1)*G.ir*1.7+(Math.random()-.5)*12,y:G.y-60-i*G.ir*2.6-Math.random()*40,vx:0,vy:200,a:(Math.random()-.5)*1.2,va:(Math.random()-.5)*4,s:1,k:.9+Math.random()*.16,inn:false});
  for(var j=live.length-1;j>=want;j--) live[j].melt=1;
}
function stepIce(dt){
  var i,j,o,q;
  for(i=ice.length-1;i>=0;i--){
    o=ice[i]; if(o.melt){o.s-=dt*(S.hotT?1.5:2.4); if(o.s<=.05){ice.splice(i,1);continue}}
    var r=G.ir*o.k*o.s, sy=surf(o.x/G.R), f=clamp((o.y+r-sy)/(2*r),0,1);
    if(!o.inn&&f>.25){o.inn=true; push(o.x/G.R,Math.min(o.vy,900)*.42,.22); splash(o.x,sy,5,o.vy*.35)}
    if(f<.02) o.inn=false;
    o.vy+=(1700-1700*1.16*f)*dt; o.vy*=1-3.4*f*dt; o.vx*=1-3*f*dt; o.va*=1-2.2*dt;
    o.va+=(-Math.sin(o.a*2)*1.4*f+o.vx*.004)*dt*6;
    o.x+=o.vx*dt; o.y+=o.vy*dt; o.a+=o.va*dt;
  }
  for(var k=0;k<3;k++) for(i=0;i<ice.length;i++){
    o=ice[i]; var ro=G.ir*o.k*o.s*1.07;
    for(j=i+1;j<ice.length;j++){
      q=ice[j]; var rq=G.ir*q.k*q.s*1.07, dx=q.x-o.x, dy=q.y-o.y, d=Math.hypot(dx,dy)||1, m=ro+rq-d;
      if(m>0){dx/=d;dy/=d;o.x-=dx*m/2;o.y-=dy*m/2;q.x+=dx*m/2;q.y+=dy*m/2;
        var rel=(q.vx-o.vx)*dx+(q.vy-o.vy)*dy; if(rel<0){o.vx+=dx*rel*.6;o.vy+=dy*rel*.6;q.vx-=dx*rel*.6;q.vy-=dy*rel*.6}}
    }
    if(o.y>G.y-G.ir){var lim=G.ihw(o.y)-ro*.98; if(o.x>lim){o.x=lim;o.vx*=-.2} if(o.x<-lim){o.x=-lim;o.vx*=-.2}}
    if(o.y>G.yb-ro){o.y=G.yb-ro;o.vy*=-.2}
  }
}
function splash(x,y,n,p){
  if(calm.matches) return;
  for(var i=0;i<n;i++) drops.push({x:x+(Math.random()-.5)*16,y:y-4,vx:(Math.random()-.5)*230,vy:-90-Math.random()*Math.min(p,320),r:2.5+Math.random()*4.5});
}

function step(dt){
  S.t+=dt;
  if(drag!==null) S.T=drag;
  var gap=S.T-S.L, dl=clamp(gap*5.5,-5.2,5.2)*dt; S.L+=Math.abs(dl)>Math.abs(gap)?gap:dl;
  S.pour+=((gap>.05?1:0)-S.pour)*Math.min(1,dt*(gap>.05?20:12));
  var dT=drag!==null?Math.round(drag):S.T;
  S.Dv+=((dT-S.D)*150-S.Dv*20)*dt; S.D+=S.Dv*dt;
  S.Kv+=((S.T-S.K)*(drag!==null?1400:420)-S.Kv*(drag!==null?70:26))*dt; S.K+=S.Kv*dt;
  S.hot+=(S.hotT-S.hot)*Math.min(1,dt*7);
  if(S.pour>.3){
    push(-.3,150*dt*S.pour*(4+Math.random()*5),.13);
    if(Math.random()<dt*34) splash(-.3*G.R,surf(-.3),1,220);
    if(Math.random()<dt*46) bubs.push({x:-.3*G.R+(Math.random()-.5)*34,y:surf(-.3)+30+Math.random()*G.H*.26,r:2+Math.random()*5});
  } else if(gap<-.05) push(.5,-60*dt,.4);
  if(S.hot>.6&&Math.random()<dt*3) bubs.push({x:(Math.random()-.5)*G.Rb*1.3,y:G.yb-8,r:2+Math.random()*3});
  var a=new Float32Array(N),i;
  for(i=0;i<N;i++){var l=h[Math.max(0,i-1)],r=h[Math.min(N-1,i+1)]; a[i]=-34*h[i]+1150*(l+r-2*h[i])-2.1*v[i]}
  var m=0; for(i=0;i<N;i++){v[i]+=a[i]*dt;h[i]+=v[i]*dt;m+=h[i]} m/=N;
  for(i=0;i<N;i++){h[i]=clamp(h[i]-m*.2,-G.H*.07,G.H*.07)}
  stepIce(dt);
  for(i=drops.length-1;i>=0;i--){var d=drops[i];d.vy+=1500*dt;d.x+=d.vx*dt;d.y+=d.vy*dt;
    if(d.y>G.table+40||(d.vy>0&&Math.abs(d.x)<G.ihw(d.y)&&d.y>surf(d.x/G.R)+4)) drops.splice(i,1)}
  for(i=bubs.length-1;i>=0;i--){var b=bubs[i];b.y-=(46+b.r*13)*dt;b.x+=Math.sin(S.t*7+b.r*9)*14*dt; if(b.y<surf(b.x/G.R)+5) bubs.splice(i,1)}
}

/* ─── 畫 ─── */
function mix(a,b,t){return 'rgb('+a.map(function(x,i){return Math.round(lerp(x,b[i],t))}).join(',')+')'}
function digits(c){
  c.fillStyle=dgc; c.textAlign='center'; c.textBaseline='alphabetic';
  for(var n=MIN;n<=MAX;n++){
    var dy=(n-S.D)*G.gap; if(Math.abs(dy)>G.h*1.1) continue;
    var fs=G.fs; c.font='900 '+fs+'px Round, "Noto Sans TC", sans-serif';
    var w=c.measureText(n).width, lim=G.wr?Math.min(G.dw,n===10?G.wr/.34:(G.wr-G.W*.1)*2):G.dw; if(w>lim){fs*=lim/w;c.font='900 '+fs+'px Round, "Noto Sans TC", sans-serif'}
    c.fillText(n,clamp(G.x+(n===10?0:-G.W*.1),0,G.w),G.table-(G.mob?14:20)+dy);
  }
}
function body(c,top,inset,rb){ /* 杯身輪廓，從 top 往下 */
  var b=G.y+G.H-inset, xt=G.hw(top)-inset, xb=G.hw(b)-inset;
  c.moveTo(G.x-xt,top); c.lineTo(G.x-xb-(xt-xb)*0,b-rb); c.quadraticCurveTo(G.x-xb+1,b,G.x-xb+rb,b);
  c.lineTo(G.x+xb-rb,b); c.quadraticCurveTo(G.x+xb-1,b,G.x+xb,b-rb); c.lineTo(G.x+xt,top);
}
function edge(c,sign,amp,rev){ /* 液面橢圓的前緣(+1)或後緣(-1) */
  var R=G.ihw(G.lev(S.L)), k=40;
  for(var i=0;i<=k;i++){
    var u=(rev?k-i:i)/k*2-1, x=G.x+u*R, y=surf(u)*1, base=G.lev(S.L);
    y=base+(y-base)*amp+(sign*G.ry)*Math.sqrt(Math.max(0,1-u*u))+Math.sin(S.t*1.5+u*3.2)*1.6;
    c.lineTo(x,y);
  }
}
function liquid(c){
  var R=G.ihw(G.lev(S.L)), xb=G.ihw(G.yb), rb=G.W*.09;
  c.beginPath(); edge(c,1,1,false);
  c.lineTo(G.x+xb,G.yb-rb); c.quadraticCurveTo(G.x+xb-2,G.yb,G.x+xb-rb,G.yb);
  c.lineTo(G.x-xb+rb,G.yb); c.quadraticCurveTo(G.x-xb+2,G.yb,G.x-xb,G.yb-rb); c.closePath();
}
function rrect(c,x,y,w,hh,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+hh,r);c.arcTo(x+w,y+hh,x,y+hh,r);c.arcTo(x,y+hh,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
function cube(o){
  var r=G.ir*o.k*o.s, q=r*.9;
  ctx.save(); ctx.translate(G.x+o.x,o.y); ctx.rotate(o.a);
  rrect(ctx,-q,-q,q*2,q*2,r*.42); ctx.fillStyle='rgba(255,255,255,.62)'; ctx.fill();
  rrect(ctx,-q*.62,-q*.62,q*1.24,q*1.24,r*.3); ctx.fillStyle='rgba(255,255,255,.42)'; ctx.fill();
  ctx.beginPath(); ctx.moveTo(-q*.72,q*.2); ctx.lineTo(-q*.72,-q*.4); ctx.quadraticCurveTo(-q*.72,-q*.74,-q*.36,-q*.74); ctx.lineTo(-q*.05,-q*.74);
  ctx.strokeStyle='#fff'; ctx.lineWidth=r*.13; ctx.lineCap='round'; ctx.stroke(); ctx.restore();
}
function straw(x0,y0,x1,y1,w,a){
  if(a<=.01) return;
  ctx.save(); ctx.globalAlpha=a; ctx.lineCap='butt'; ctx.lineWidth=w; ctx.strokeStyle='#FF5A92';
  ctx.beginPath();ctx.moveTo(x0,y0);ctx.lineTo(x1,y1);ctx.stroke();
  var L=Math.hypot(x1-x0,y1-y0),ux=(x1-x0)/L,uy=(y1-y0)/L,sp=w*1.9; ctx.strokeStyle='#fff';
  for(var s=sp*.5;s<L-w*.5;s+=sp*2){ctx.beginPath();ctx.moveTo(x0+ux*s,y0+uy*s);ctx.lineTo(x0+ux*Math.min(L,s+sp*.8),y0+uy*Math.min(L,s+sp*.8));ctx.stroke()}
  ctx.lineWidth=w*.14; ctx.strokeStyle='rgba(255,255,255,.75)'; var nx=-uy*w*.27,ny=ux*w*.27;
  ctx.beginPath();ctx.moveTo(x0+nx,y0+ny);ctx.lineTo(x1+nx,y1+ny);ctx.stroke(); ctx.restore();
}

function draw(){
  var ls=G.lev(S.L), R=G.ihw(ls), cold=1-S.hot, t=clamp((1/(1+S.L)-1/11)/(1/7-1/11),0,1), i,u;
  /* 背景圖層：給折射取樣用 */
  ox.setTransform(dpr,0,0,dpr,0,0); ox.fillStyle=bgc; ox.fillRect(0,0,G.w,G.h); digits(ox); ox.fillStyle=tbc; ox.fillRect(0,G.table,G.w,G.h);
  ctx.setTransform(dpr,0,0,dpr,0,0); ctx.clearRect(0,0,G.w,G.h);
  ctx.save(); ctx.beginPath(); ctx.rect(0,0,G.w,G.table); ctx.clip(); digits(ctx); ctx.restore();

  var bot=G.y+G.H, amberHi=mix([255,214,92],[255,170,30],t), amberLo=mix([255,184,40],[222,96,0],t);
  /* 桌上的影子和透過杯子的光 */
  ctx.save(); ctx.translate(G.x+G.W*.16,bot-2); ctx.scale(1,.11);
  ctx.fillStyle='rgba(58,15,43,.26)'; ctx.beginPath(); ctx.arc(0,0,G.W*.56,0,7); ctx.fill();
  ctx.fillStyle=mix([255,236,150],[255,150,40],t); ctx.beginPath(); ctx.arc(G.W*.1,0,G.W*.3,0,7); ctx.fill(); ctx.restore();

  /* 熱飲的把手 */
  if(S.hot>.02){
    ctx.save(); ctx.globalAlpha=S.hot; ctx.lineCap='round'; ctx.lineWidth=G.W*.095; ctx.strokeStyle='rgba(255,255,255,.72)';
    var hx=G.x-G.hw(G.y+G.H*.25)+G.W*.02, o=Math.min(G.W*(G.mob?.25:.3),(hx-G.W*.05-6)/.86)*S.hot;
    ctx.beginPath(); ctx.moveTo(hx,G.y+G.H*.25); ctx.bezierCurveTo(hx-o*1.15,G.y+G.H*.22,hx-o*1.1,G.y+G.H*.68,hx+G.W*.05,G.y+G.H*.64); ctx.stroke();
    ctx.lineWidth=G.W*.02; ctx.strokeStyle='#fff'; ctx.stroke(); ctx.restore();
  }
  /* 空杯 */
  ctx.beginPath(); body(ctx,G.y,0,G.W*.11); ctx.closePath(); ctx.fillStyle='rgba(255,255,255,.42)'; ctx.fill();
  ctx.beginPath(); ctx.ellipse(G.x,G.y,G.R,G.ry,0,0,7); ctx.fillStyle='rgba(255,255,255,.4)'; ctx.fill();

  /* 吸管：水面上下錯開 */
  var sw=G.W*.082, lift=(1-cold)*G.H*.5, sx1=G.x+G.W*.36, sy1=G.y-G.H*(G.w<1280?.1:.15)-lift, sx0=G.x-G.W*.02, sy0=G.yb-6;
  var at=function(y){return lerp(sx0,sx1,(sy0-y)/(sy0-sy1))}, sxm=at(ls);

  /* 液體本體 */
  ctx.save(); liquid(ctx); ctx.clip();
  var sW=G.mob?3:4, top=ls-G.ry-24, hh=G.yb-top+2;
  for(var x=G.x-R;x<G.x+R;x+=sW){
    u=(x+sW/2-G.x)/R; var src=G.x+R*(.5*u+.34*u*u*u)+G.W*.05, rip=(surf(u)-ls)*.6+Math.sin(S.t*1.5+u*7)*2.2;
    ctx.drawImage(off,clamp(src,0,G.w-6)*dpr,top*dpr,Math.max(1,sW*.6*dpr),Math.min(hh*dpr,off.height-top*dpr),x,top+rip,sW+.8,hh);
  }
  var g=ctx.createLinearGradient(0,ls,0,G.yb); g.addColorStop(0,amberHi); g.addColorStop(1,amberLo);
  ctx.globalAlpha=lerp(.76,.9,t)+S.hot*.06; ctx.fillStyle=g; ctx.fillRect(G.x-R-4,top,R*2+8,hh);
  ctx.globalAlpha=1;
  /* 兩側較深、中間一道亮：俐落的色塊 */
  var xb=G.ihw(G.yb);
  ctx.fillStyle=mix([244,150,20],[196,70,0],t); ctx.globalAlpha=.5;
  ctx.beginPath(); ctx.moveTo(G.x+R,top); ctx.lineTo(G.x+R*.8,top); ctx.quadraticCurveTo(G.x+xb*.92,(ls+G.yb)/2,G.x+xb*.55,G.yb+4); ctx.lineTo(G.x+xb+6,G.yb+4); ctx.fill();
  ctx.fillStyle='#FFF1B0'; ctx.globalAlpha=.34;
  ctx.beginPath(); ctx.moveTo(G.x-R*.6,top); ctx.lineTo(G.x-R*.3,top); ctx.lineTo(G.x-xb*.2,G.yb); ctx.lineTo(G.x-xb*.56,G.yb); ctx.fill(); ctx.globalAlpha=1;
  straw(sx0-G.W*.05,sy0,sxm-G.W*.055,ls-8,sw*1.22,cold*.8);
  for(i=0;i<bubs.length;i++){var b=bubs[i];ctx.beginPath();ctx.arc(G.x+b.x,b.y,b.r,0,7);ctx.fillStyle='rgba(255,255,255,.75)';ctx.fill()}
  ctx.restore();

  /* 水面 */
  ctx.beginPath(); edge(ctx,1,1,false); edge(ctx,-1,.55,true); ctx.closePath(); ctx.fillStyle=mix([255,239,170],[255,205,96],t); ctx.fill();
  /* 水柱 */
  if(S.pour>.02){
    var px=G.x-.3*G.R, w=G.W*.12*S.pour, py=surf(-.3)+G.ry*.4; ctx.beginPath(); ctx.moveTo(px-w*.62,-10);
    for(i=0;i<=16;i++){var yy=lerp(-10,py,i/16);ctx.lineTo(px-w*lerp(.62,.5,i/16)+Math.sin(yy*.045-S.t*26)*w*.1,yy)}
    for(i=16;i>=0;i--){yy=lerp(-10,py,i/16);ctx.lineTo(px+w*lerp(.62,.5,i/16)+Math.sin(yy*.05-S.t*24+1)*w*.1,yy)}
    ctx.fillStyle='rgba(143,217,242,.92)'; ctx.fill();
    ctx.beginPath(); ctx.moveTo(px-w*.2,-10); ctx.lineTo(px-w*.16,py-6); ctx.lineWidth=w*.17; ctx.strokeStyle='#fff'; ctx.lineCap='round'; ctx.stroke();
    ctx.beginPath(); ctx.ellipse(px,py,w*1.1,w*.34,0,0,7); ctx.fillStyle='rgba(255,255,255,.85)'; ctx.fill();
  }
  /* 冰塊先完整畫，水面下再蓋一層茶色 */
  for(i=0;i<ice.length;i++) cube(ice[i]);
  if(ice.length){ctx.save(); liquid(ctx); ctx.clip(); ctx.globalAlpha=lerp(.26,.42,t); ctx.fillStyle=amberLo; ctx.fillRect(G.x-R-4,ls-G.ry-40,R*2+8,G.H); ctx.restore()}
  straw(sxm,ls+2,sx1,sy1,sw,cold);

  /* 杯子正面 */
  ctx.beginPath(); body(ctx,G.yb+1,0,G.W*.11); ctx.closePath(); ctx.fillStyle='rgba(255,255,255,.6)'; ctx.fill();
  ctx.save(); ctx.beginPath(); ctx.ellipse(G.x+G.W*.04,(G.yb+bot)/2,xb*.72,(bot-G.yb)*.24,0,0,7); ctx.fillStyle=amberHi; ctx.globalAlpha=.9; ctx.fill(); ctx.restore();
  ctx.lineJoin='round'; ctx.lineCap='round';
  ctx.beginPath(); body(ctx,G.y,0,G.W*.11); ctx.lineWidth=G.W*.02; ctx.strokeStyle='#fff'; ctx.stroke();
  ctx.beginPath(); ctx.ellipse(G.x,G.y,G.R,G.ry,0,0,7); ctx.lineWidth=G.W*.024; ctx.stroke();
  /* 刻度 */
  ctx.font='900 '+Math.round(G.W*.062)+'px Round, sans-serif'; ctx.textAlign='right'; ctx.textBaseline='middle';
  for(var n=MIN;n<=MAX;n++){
    var ty=G.lev(n)+G.ry*.55, tx=G.x+G.hw(ty)-G.W*.075; ctx.lineWidth=G.W*.014; ctx.strokeStyle='#fff';
    ctx.beginPath(); ctx.moveTo(tx,ty); ctx.lineTo(tx-G.W*(n%2?.05:.085),ty); ctx.stroke();
  }
  /* 高光 */
  var hl=function(a,b,off2,w){var ya=G.y+G.H*a,yb=G.y+G.H*b;ctx.beginPath();ctx.moveTo(G.x-G.hw(ya)+off2,ya);ctx.lineTo(G.x-G.hw(yb)+off2*.95,yb);ctx.lineWidth=w;ctx.strokeStyle='rgba(255,255,255,.92)';ctx.stroke()};
  hl(.12,.62,G.W*.1,G.W*.042); hl(.69,.72,G.W*.1,G.W*.042);
  /* 杯外水珠 */
  if(cold>.05){ctx.globalAlpha=cold; [[.30,.55,.020],[.22,.63,.013],[.36,.7,.016],[-.18,.8,.018],[.12,.84,.012],[-.27,.86,.012],[.31,.42,.012]].forEach(function(p){
    var dx=G.x+p[0]*G.W,dy=G.y+p[1]*G.H,r=p[2]*G.W; ctx.beginPath();ctx.moveTo(dx,dy-r*2.1);ctx.bezierCurveTo(dx+r*.5,dy-r,dx+r,dy-r*.4,dx+r,dy);ctx.arc(dx,dy,r,0,Math.PI);ctx.bezierCurveTo(dx-r,dy-r*.4,dx-r*.5,dy-r,dx,dy-r*2.1);ctx.fillStyle='rgba(255,255,255,.88)';ctx.fill()}); ctx.globalAlpha=1}
  /* 水花 */
  ctx.fillStyle=amberHi; for(i=0;i<drops.length;i++){var d=drops[i];ctx.beginPath();ctx.arc(G.x+d.x,d.y,d.r,0,7);ctx.fill()}
  /* 熱氣 */
  if(S.hot>.03){
    var y1=G.mob?ls-4:G.y+G.H*.02, sh=G.mob?y1-G.y+34:Math.min(G.H*.34,G.y-20);
    for(i=0;i<3;i++){
      var bx=G.x+(i-1)*G.W*.27, tall=sh*(i===1?1:.74);
      ctx.beginPath();
      for(var s=0;s<=26;s++){var q=s/26; var px2=bx+Math.sin(q*6.4-S.t*2.3+i*1.7)*G.W*.05*(.4+q),py2=y1-q*tall; s?ctx.lineTo(px2,py2):ctx.moveTo(px2,py2)}
      ctx.globalAlpha=S.hot*.94; ctx.lineWidth=G.W*.062; ctx.lineCap='round'; ctx.strokeStyle='#fff'; ctx.stroke(); ctx.globalAlpha=1;
    }
  }
  var kp=clamp((S.K-MIN)/(MAX-MIN),-.02,1.02); track.style.setProperty('--p',kp);
  notch.forEach(function(o){o.e.classList.toggle('wet',o.k<kp)});
}

/* ─── 迴圈：看不到就停 ─── */
var raf=0,last=0,seen=true,colT=0;
function loop(now){
  raf=0; var dt=Math.min(.05,(now-last)/1000||.016); last=now;
  if(now<colT) colors();
  var k=Math.max(1,Math.ceil(dt/.0125)); for(var i=0;i<k;i++) step(dt/k);
  draw(); if(seen&&!document.hidden) raf=requestAnimationFrame(loop);
}
function settle(){S.L=S.D=S.K=S.T;S.Dv=S.Kv=S.pour=0;S.hot=S.hotT;h.fill(0);v.fill(0);
  iceCount(); for(var i=0;i<900;i++) stepIce(.0125); ice=ice.filter(function(o){return !o.melt}); h.fill(0);v.fill(0);drops=[];bubs=[]}
function wake(){
  if(calm.matches){if(drag!==null)S.T=Math.round(drag);settle();colors();draw();return}
  if(!raf&&seen){last=performance.now();raf=requestAnimationFrame(loop)}
}

/* ─── 操作 ─── */
input.addEventListener('input',function(){drag=null;setN(+input.value,true)});
function fromTrack(e){var r=track.getBoundingClientRect(),k=parseFloat(getComputedStyle(track).getPropertyValue('--kn'));return clamp(MIN+(MAX-MIN)*(1-(e.clientY-r.top-k/2)/(r.height-k)),MIN,MAX)}
function fromGlass(e){var y=e.clientY-hero.getBoundingClientRect().top;return clamp((G.yb-y)/G.F*11-1,MIN,MAX)}
function grab(el,fn,ok){
  el.addEventListener('pointerdown',function(e){
    if(e.button||!ok(e)) return; e.preventDefault(); try{el.setPointerCapture(e.pointerId)}catch(_){}
    input.focus({preventScroll:true}); drag=fn(e); setN(drag);
    var mv=function(ev){drag=fn(ev);setN(drag)}, up=function(){drag=null;setN(+input.value,true);el.removeEventListener('pointermove',mv);el.removeEventListener('pointerup',up);el.removeEventListener('pointercancel',up)};
    el.addEventListener('pointermove',mv);el.addEventListener('pointerup',up);el.addEventListener('pointercancel',up);
  });
}
grab(track,fromTrack,function(){return true}); grab(slot,fromGlass,function(e){return e.pointerType==='mouse'});
$$('input[name=temp]').forEach(function(r){r.addEventListener('change',function(){
  S.hotT=r.value==='hot'?1:0; hero.dataset.temp=r.value; label(); colT=performance.now()+900; iceCount(); push(0,60,.5); wake();
})});
/* 滑鼠晃過杯子，水跟著晃 */
var mx=null; hero.addEventListener('pointermove',function(e){
  if(e.pointerType!=='mouse'||!G||calm.matches) return; var r=slot.getBoundingClientRect();
  if(e.clientX>r.left&&e.clientX<r.right&&e.clientY>r.top&&e.clientY<r.bottom){ if(mx!==null){var d=clamp(e.clientX-mx,-40,40); for(var i=0;i<N;i++) v[i]+=d*(i/(N-1)-.5)*1.7} mx=e.clientX } else mx=null;
});

function init(){measure();colors();label();settle();draw();wake()}
input.value=8; var c0=$('input[name=temp][value=cold]'); if(c0) c0.checked=true;
init();
if(document.fonts&&document.fonts.load) document.fonts.load('900 200px Round','678910').then(function(){measure();draw()}).catch(function(){});
var rz; new ResizeObserver(function(){clearTimeout(rz);rz=setTimeout(function(){var y=G.y,H=G.H,x=G.x;measure();if(Math.abs(y-G.y)+Math.abs(H-G.H)+Math.abs(x-G.x)>1){settle()}draw()},60)}).observe(hero);
if('IntersectionObserver' in window) new IntersectionObserver(function(es){seen=es[0].isIntersecting;if(seen&&!calm.matches)wake()}).observe(cv);
document.addEventListener('visibilitychange',function(){if(!document.hidden&&!calm.matches)wake()});

/* ═════════ 菜單：點一下照片加一份，記在單子上 ═════════ */
var slip=$('#slip'), list=$('.picked',slip), said=$('#said'), jump=$('.jump'), copyB=$('.copy-slip',slip), hand=$('.byhand',slip), area=$('textarea',slip), shout=document.createElement('span'), sT, cT;
shout.className='shout'; shout.setAttribute('aria-hidden','true');
function make(tag,cls,txt){var e=document.createElement(tag);if(cls)e.className=cls;if(txt!==undefined)e.textContent=txt;return e}
function stepper(o,word,fn){var b=make('button',word==='減'?'less':'more');b.type='button';b.setAttribute('aria-label',o.name+word+'一份');b.addEventListener('click',fn);return b}
var items=$$('.it').map(function(el){
  var o={el:el,no:el.dataset.no,name:el.dataset.n,p:+el.dataset.p,q:0,hit:$('.hit',el)}, st=make('span','step'), plus=$('.plus',el), row=make('li'), rn=make('span','rn'), rs=make('span','rs');
  /* 照片右上角：加號往左長成「減、幾份、加」 */
  plus.parentNode.insertBefore(st,plus); o.cnt=make('b','cnt'); o.cnt.setAttribute('aria-hidden','true');
  st.appendChild(stepper(o,'減',function(){add(o,-1,true);if(!o.q)o.hit.focus({preventScroll:true})})); st.appendChild(o.cnt); st.appendChild(plus);
  o.hit.addEventListener('click',function(){add(o,1,true)});
  /* 單子上的一行 */
  rn.appendChild(make('b','rno',o.no)); var nm=$('.nm',el).cloneNode(true); nm.className='rnm'; rn.appendChild(nm);
  o.num=make('b','cnt'); o.sum=make('b','rp');
  rs.appendChild(stepper(o,'減',function(){var nx=row.nextSibling||row.previousSibling;add(o,-1);if(!o.q){if(nx)$('.less',nx).focus({preventScroll:true});else slip.focus({preventScroll:true})}}));
  rs.appendChild(o.num); rs.appendChild(stepper(o,'加',function(){add(o,1)}));
  row.appendChild(rn); row.appendChild(rs); row.appendChild(o.sum); o.row=row;
  return o;
});
var comma=function(n){return n.toLocaleString('en-US')}, picked=function(){return items.filter(function(o){return o.q})}, total=function(){return items.reduce(function(a,o){return a+o.q*o.p},0)};
function add(o,d,loud){
  var q=clamp(o.q+d,0,99); if(q===o.q) return; o.q=q; paint(o);
  said.textContent=o.name+(q?q+' 份。':'拿掉了。')+slipUI();
  if(!loud) return;
  o.el.classList.remove('yay'); shout.remove(); void o.el.offsetWidth; if(d>0) o.el.classList.add('yay');
  shout.textContent=!q?'不要了。':d<0?'剩 '+q+' 份。':q===1?o.name+'，好！':'再一份，好！'; $('.pic',o.el).appendChild(shout);
  clearTimeout(sT); sT=setTimeout(function(){shout.remove()},1300);
}
function paint(o){o.el.classList.toggle('on',o.q>0);o.cnt.textContent=o.num.textContent=o.q;o.sum.textContent=comma(o.q*o.p)}
function slipUI(){
  var on=picked(), t=comma(total());
  items.forEach(function(o){if(!o.q&&o.row.parentNode)list.removeChild(o.row)});
  on.forEach(function(o,i){if(list.children[i]!==o.row)list.insertBefore(o.row,list.children[i]||null)});
  $('.empty',slip).hidden=on.length>0; $$('.sum,.calc,.does',slip).forEach(function(e){e.hidden=!on.length});
  hand.hidden=true; clearTimeout(cT); copyB.textContent='複製單子';
  $('.sum b',slip).textContent=t; jump.hidden=!on.length; $('b',jump).textContent=on.length;
  return on.length?'點了 '+on.length+' 樣，定價加起來 '+t+' 元。':'單子是空的。';
}
$('.wipe',slip).addEventListener('click',function(){items.forEach(function(o){o.q=0;o.el.classList.remove('yay');paint(o)});said.textContent=slipUI();slip.focus({preventScroll:true})});

/* 複製單子：新的方法不行就用舊的，都不行就把字攤開讓人自己選 */
function slipText(){return picked().map(function(o){return o.no+' 號 '+o.name+'　'+o.q+' 份'})
  .concat('定價加起來 '+comma(total())+' 元。運費另計，以電話說的為準。','打給龍山農場 07-688-2225').join('\n')}
function copyDone(){hand.hidden=true;copyB.textContent='複製好了';said.textContent='單子複製好了。';clearTimeout(cT);cT=setTimeout(function(){copyB.textContent='複製單子'},2600)}
function copyOld(){
  var ok=false; hand.hidden=false; area.value=slipText(); area.style.height='auto'; area.style.height=area.scrollHeight+4+'px'; area.focus({preventScroll:true}); area.setSelectionRange(0,area.value.length);
  try{ok=document.execCommand('copy')}catch(_){}
  if(ok){copyDone();copyB.focus({preventScroll:true})} else {said.textContent='這個瀏覽器不讓網頁複製，字在下面，請自己選起來複製。';area.scrollIntoView({block:'nearest'})}
}
copyB.addEventListener('click',function(){
  if(navigator.clipboard&&navigator.clipboard.writeText) navigator.clipboard.writeText(slipText()).then(copyDone,copyOld); else copyOld();
});
slip.tabIndex=-1; slipUI();
if('IntersectionObserver' in window) new IntersectionObserver(function(es){jump.classList.toggle('there',es[0].isIntersecting)},{rootMargin:'0px 0px -120px'}).observe(slip);

/* ═════════ 跑馬燈 ═════════ */
var mq=$('#marquee'), mb=$('.mq-btn'); mb.addEventListener('click',function(){var s=mq.classList.toggle('stop');mb.setAttribute('aria-pressed',s);mb.setAttribute('aria-label',s?'讓跑馬燈繼續':'暫停跑馬燈')});

/* ═════════ 梅精：舔一口 ═════════ */
var face=$('#face'), lick=$('#lick'), lsay=$('#lick-say'), busy=false;
lick.addEventListener('click',function(){
  if(busy) return; busy=true; var q=calm.matches?0:1; face.classList.remove('sweet','sour'); face.classList.add('go'); lsay.textContent='';
  setTimeout(function(){face.classList.remove('go');face.classList.add('sour');lsay.textContent='酸！'},430*q);
  setTimeout(function(){lsay.textContent='等一下…'},1500+430*q);
  setTimeout(function(){face.classList.remove('sour');face.classList.add('sweet');lsay.textContent='回甘了。'},2600+430*q);
  setTimeout(function(){face.classList.remove('sweet');lick.textContent='再舔一口';busy=false},5200+430*q);
});
var pup=$('.pupils'); if(!calm.matches) $('#essence').addEventListener('pointermove',function(e){
  var r=face.getBoundingClientRect(),dx=e.clientX-(r.left+r.width/2),dy=e.clientY-(r.top+r.height*.36),d=Math.hypot(dx,dy)||1,m=Math.min(1,d/260);
  pup.style.transform='translate('+(dx/d*42*m)+'px,'+(dy/d*52*m)+'px)';
});

/* ═════════ 脆梅：吃完加水加冰 ═════════ */
var jar=$('#jar'), eat=$('#eat'), esay=$('#eat-say'), pl=$$('.pl',jar).sort(function(a,b){return +b.style.getPropertyValue('--i')-+a.style.getPropertyValue('--i')}), juice=$('.juice',jar), left=5;
function jarUI(){
  jar.dataset.n=left; juice.style.transform='translateY('+(jar.classList.contains('drink')?0:(5-left)*44)+'px)';
  eat.textContent=jar.classList.contains('drink')?'再開一罐':left?'吃一顆脆梅':'加水、加冰';
  esay.textContent=jar.classList.contains('drink')?'好了，可以喝。':left===5?'':left?'還有 '+left+' 顆':'剩下的汁，先別倒。';
}
function eatOne(p){if(!left||p.classList.contains('gone'))return;p.classList.add('gone');left--;jarUI()}
eat.addEventListener('click',function(){
  if(jar.classList.contains('drink')){jar.classList.remove('drink');pl.forEach(function(p){p.classList.remove('gone')});left=5}
  else if(left){eatOne(pl.filter(function(p){return !p.classList.contains('gone')})[0]);return}
  else jar.classList.add('drink');
  jarUI();
});
pl.forEach(function(p){p.addEventListener('click',function(){eatOne(p)})}); jarUI();

/* ═════════ 紫蘇梅：等四年，下鍋 ═════════ */
var plate=$('#plate'), wait=$('#wait'), wsay=$('#wait-say'), yr=0, W=[['剛下罐，還不能吃。','再等一年'],['滿 1 年，還不行。','再等一年'],['滿 2 年，繼續放著。','再等一年'],['滿 3 年，不要偷開。','再等一年'],['滿 4 年，可以配紫蘇了。','丟進雞湯'],['下鍋，跟雞一起燉。','再醃一罐']];
function plateUI(){plate.dataset.y=yr;wsay.textContent=W[yr][0];wait.textContent=W[yr][1]}
wait.addEventListener('click',function(){yr=(yr+1)%6;plateUI()}); plateUI();

/* ═════════ 代工：杯子上的品牌名 ═════════ */
var bn=$('#brandname'), bo=$('#brand-out'); bn.addEventListener('input',function(){bo.textContent=bn.value.trim()||'你的品牌名'});
})();
