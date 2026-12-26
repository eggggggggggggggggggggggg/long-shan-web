/* 等高線地圖：地形由程式算出高度場，再用 marching squares 畫等高線。
   路線、河流、梅園的位置讀自 HTML 裡的 <i data-w>、<i data-r>、<i data-g>，商品架讀自 .goods .tag，改版面時地圖會自己跟著重畫。
   捲動要順，所以：地形在 worker 裡一塊一塊畫，主執行緒只負責貼上；走過的白線切成小段，每次只動一段；「你在這裡」是獨立的一層。 */
(function(){
'use strict';
var D=document,$=function(s,r){return (r||D).querySelector(s)},$$=function(s,r){return [].slice.call((r||D).querySelectorAll(s))};
var sheet=$('.sheet'),tilesBox=$('.tiles'),svg=$('.route'),me=$('.me'),NS='http://www.w3.org/2000/svg';
var still=matchMedia('(prefers-reduced-motion:reduce)').matches;
var clamp=function(v,a,b){return v<a?a:v>b?b:v},lerp=function(a,b,t){return a+(b-a)*t},ss=function(a,b,v){v=clamp((v-a)/(b-a),0,1);return v*v*(3-2*v)};

/* ---------- 地形引擎 ----------
   這個函式不碰頁面，整段會變成文字丟進 worker，所以裡面不能用到外面的變數。
   worker 開不起來的瀏覽器就直接在主執行緒跑同一份。 */
function Engine(){
'use strict';
var TH=640,GC=24,W=0,H=0,S=1,wide=true,R=[],Rv=[],Ey=[0,0],rects=[],groves=[],slides=[],shelves=[],towns={},end=null,G,gw,gh,trees=[],streams=[],houses=[],peaks=[],labels=[];
function clamp(v,a,b){return v<a?a:v>b?b:v}
function lerp(a,b,t){return a+(b-a)*t}
function ss(a,b,v){v=clamp((v-a)/(b-a),0,1);return v*v*(3-2*v)}
function mk(w,h){if(typeof document==='undefined')return new OffscreenCanvas(w,h);var c=document.createElement('canvas');c.width=w;c.height=h;return c}
// 雜訊
var P=new Float32Array(65536);(function(){var s=20;for(var i=0;i<65536;i++){s=(s*1664525+1013904223)>>>0;P[i]=s/2147483648-1}})();
function rnd(i){return P[(i*7919+13)&65535]*.5+.5}
var nv=0,nx=0,ny=0;
function noised(x,y){ // value noise，順便算出斜率
  var ix=Math.floor(x),iy=Math.floor(y),fx=x-ix,fy=y-iy;
  var ux=fx*fx*fx*(fx*(fx*6-15)+10),uy=fy*fy*fy*(fy*(fy*6-15)+10),dx=30*fx*fx*(fx*(fx-2)+1),dy=30*fy*fy*(fy*(fy-2)+1);
  var r0=(iy&255)<<8,r1=((iy+1)&255)<<8,c0=ix&255,c1=(ix+1)&255,a=P[r0|c0],b=P[r0|c1],c=P[r1|c0],d=P[r1|c1],k=a-b-c+d;
  nv=a+(b-a)*ux+(c-a)*uy+k*ux*uy;nx=dx*((b-a)+k*uy);ny=dy*((c-a)+k*ux);
}
function relief(x,y,oct){ // 斜率大的地方細節變少，看起來像被水切過的山
  var s=0,a=1,dx=0,dy=0,t;
  for(var i=0;i<oct;i++){noised(x,y);dx+=nx*a;dy+=ny*a;s+=a*nv/(1+.55*(dx*dx+dy*dy));a*=.5;t=x*1.6-y*1.2+31.7;y=x*1.2+y*1.6+11.3;x=t}
  return s;
}

function curve(pts,rad,amp,wl,seed){ // 折線修圓角，再加一點山路的彎
  var out=[],i,j,n=pts.length;
  function add(x,y){var l=out[out.length-1];if(!l||Math.hypot(x-l[0],y-l[1])>.5)out.push([x,y])}
  function line(ax,ay,bx,by){var d=Math.hypot(bx-ax,by-ay),k=Math.max(1,Math.round(d/6));for(var q=1;q<=k;q++)add(lerp(ax,bx,q/k),lerp(ay,by,q/k))}
  add(pts[0].x,pts[0].y);var px=pts[0].x,py=pts[0].y;
  for(i=1;i<n-1;i++){
    var A=pts[i-1],B=pts[i],C=pts[i+1],d1=Math.hypot(B.x-A.x,B.y-A.y),d2=Math.hypot(C.x-B.x,C.y-B.y);
    var r1=Math.min(d1/2,rad),r2=Math.min(d2/2,rad),sx=B.x+(A.x-B.x)*r1/d1,sy=B.y+(A.y-B.y)*r1/d1,ex=B.x+(C.x-B.x)*r2/d2,ey=B.y+(C.y-B.y)*r2/d2;
    line(px,py,sx,sy);var k=Math.max(4,Math.round((r1+r2)/6));
    for(j=1;j<=k;j++){var t=j/k,u=1-t;add(u*u*sx+2*u*t*B.x+t*t*ex,u*u*sy+2*u*t*B.y+t*t*ey)}
    px=ex;py=ey;
  }
  line(px,py,pts[n-1].x,pts[n-1].y);
  var L=0,res=[],tot=0;for(i=1;i<out.length;i++)tot+=Math.hypot(out[i][0]-out[i-1][0],out[i][1]-out[i-1][1]);
  for(i=0;i<out.length;i++){
    var p=out[Math.max(0,i-2)],q2=out[Math.min(out.length-1,i+2)],tx=q2[0]-p[0],ty=q2[1]-p[1],m=Math.hypot(tx,ty)||1;
    if(i)L+=Math.hypot(out[i][0]-out[i-1][0],out[i][1]-out[i-1][1]);
    noised(L/wl,seed);var w=nv;noised(L/(wl*.41)+9,seed+3);w=(w+nv*.35)*amp*ss(0,50,L)*ss(0,50,tot-L);
    res.push({x:out[i][0]-ty/m*w,y:out[i][1]+tx/m*w});
  }
  L=0;for(i=0;i<res.length;i++){if(i)L+=Math.hypot(res[i].x-res[i-1].x,res[i].y-res[i-1].y);res[i].l=L}
  return res;
}
function nearest(pts,x,y){var b=0,bd=1e9;for(var i=0;i<pts.length;i++){var d=(pts[i].x-x)*(pts[i].x-x)+(pts[i].y-y)*(pts[i].y-y);if(d<bd){bd=d;b=i}}return b}
function grid(){ // 粗網格：離路、離河、離字多遠
  gw=Math.ceil(W/GC)+3;gh=Math.ceil(H/GC)+3;G=[0,1,2].map(function(){return new Float32Array(gw*gh).fill(999)});
  function stamp(arr,pts,rad){var c=Math.ceil(rad/GC);for(var i=0;i<pts.length;i+=3){var p=pts[i],cx=Math.round(p.x/GC)+1,cy=Math.round(p.y/GC)+1;
    for(var y=Math.max(0,cy-c);y<=Math.min(gh-1,cy+c);y++)for(var x=Math.max(0,cx-c);x<=Math.min(gw-1,cx+c);x++){var d=Math.hypot((x-1)*GC-p.x,(y-1)*GC-p.y);if(d<arr[y*gw+x])arr[y*gw+x]=d}}}
  stamp(G[0],R,170);stamp(G[1],Rv,360);
  rects.forEach(function(r){var c=8;for(var y=Math.max(0,Math.floor(r.y/GC)-c);y<=Math.min(gh-1,Math.ceil((r.y+r.h)/GC)+c);y++)for(var x=Math.max(0,Math.floor(r.x/GC)-c);x<=Math.min(gw-1,Math.ceil((r.x+r.w)/GC)+c);x++){
    var X=(x-1)*GC,Y=(y-1)*GC,dx=Math.max(r.x-X,0,X-r.x-r.w),dy=Math.max(r.y-Y,0,Y-r.y-r.h),d=Math.hypot(dx,dy);if(d<G[2][y*gw+x])G[2][y*gw+x]=d}});
}
function sam(a,x,y){x=clamp(x/GC+1,0,gw-1.01);y=clamp(y/GC+1,0,gh-1.01);var i=x|0,j=y|0,u=x-i,v=y-j,o=j*gw+i;return (a[o]*(1-u)+a[o+1]*u)*(1-v)+(a[o+gw]*(1-u)+a[o+gw+1]*u)*v}
function height(x,y,oct){
  var e=clamp(y/8,0,Ey.length-1.01),i=e|0,E=Ey[i]+(Ey[i+1]-Ey[i])*(e-i);
  var m=ss(20,330,E),L=lerp(272,400,m)*S;
  var A=lerp(wide?150:112,152,m)*(lerp(.5,.42,m)+lerp(.5,.58,m)*ss(0,150*S,sam(G[2],x,y)))*(.5+.5*ss(0,130*S,sam(G[0],x,y)));
  var h=E+A*relief(x/L+3.1,y/L+7.4,oct||5)+m*46*Math.pow(Math.abs(x/W-.5)*2,2);
  var dr=sam(G[1],x,y);if(dr<360){var g=dr/(170*S);h-=(40+50*m)*Math.exp(-g*g)}
  if(end){var dx=(x-end.x)/(250*S),dy=(y-end.y)/(230*S);h+=70*Math.exp(-dx*dx-dy*dy)}
  // 補給站：每一排商品底下是一道陡坎，等高線擠在一起，看起來像層架
  for(i=0;i<shelves.length;i++){var s=shelves[i],q=y-s.y;if(q>-s.up&&q<s.dn)h+=s.a*(q<0?ss(-s.up,0,q):1-ss(0,s.dn,q))*ss(-s.pad,0,x-s.x0)*ss(-s.pad,0,s.x1-x)}
  return h;
}
// 找溪溝、山頭、標高的時候不用那麼細，先算一張粗的高度表來查，省一大半時間
var Q,qw,QC=16;
function coarse(){qw=Math.ceil(W/QC)+4;var n=Math.ceil(H/QC)+4;Q=new Float32Array(qw*n);for(var j=0,o=0;j<n;j++)for(var i=0;i<qw;i++)Q[o++]=height((i-1)*QC,(j-1)*QC,4)}
function quick(x,y){x=clamp(x/QC+1,0,qw-1.01);y=clamp(y/QC+1,0,Q.length/qw-1.01);var i=x|0,j=y|0,u=x-i,v=y-j,o=j*qw+i;return (Q[o]*(1-u)+Q[o+1]*u)*(1-v)+(Q[o+qw]*(1-u)+Q[o+qw+1]*u)*v}
function plant(){
  var i,x,y;trees=[];var st=wide?25:19;
  groves.forEach(function(g,gi){var row=0;for(y=g.y-g.ry*1.2;y<g.y+g.ry*1.2;y+=st*.8,row++)for(x=g.x-g.rx*1.2+(row%2)*st/2;x<g.x+g.rx*1.2;x+=st){
    var u=(x-g.x)/g.rx,v=(y-g.y)/g.ry;noised(x/90,y/90+gi*7);if(Math.pow(Math.abs(u),2.6)+Math.pow(Math.abs(v),2.6)+nv*.45<.86&&sam(G[2],x,y)>16&&sam(G[0],x,y)>17&&x>-10&&x<W+10)trees.push([x,y])}});
  // 溪溝：從山坡往低處流，流得進荖濃溪或圖外才畫
  streams=[];var occ={},key=function(x,y){return Math.round(x/16)+'_'+Math.round(y/16)};var n=Math.round(W*H/(wide?52000:26000));
  for(i=0;i<n;i++){x=rnd(i)*W;y=rnd(i+5000)*H;var busy=false;for(var u=-3;u<=3;u++)for(var v=-3;v<=3;v++)if(occ[key(x+u*16,y+v*16)])busy=true;if(busy)continue;var p=[{x:x,y:y}],ok=false,vx=0,vy=0;
    for(var k=0;k<170;k++){var e=5,hx=quick(x+e,y)-quick(x-e,y),hy=quick(x,y+e)-quick(x,y-e),l=Math.hypot(hx,hy);if(l<.02)break;
      vx=vx*.55-hx/l;vy=vy*.55-hy/l;l=Math.hypot(vx,vy)||1;x+=vx/l*7;y+=vy/l*7;p.push({x:x,y:y});
      if(x<-6||x>W+6||y<-6||sam(G[1],x,y)<9||occ[key(x,y)]){ok=true;break}}
    if(ok&&p.length>26){streams.push(p);p.forEach(function(a){occ[key(a.x,a.y)]=1})}}
  // 聚落：路邊的小黑方塊
  houses=[];['start','factory','farm'].forEach(function(m,mi){var c=towns[m];if(!c)return;var b=nearest(R,c.x,c.y);
    for(var t=0;t<(m==='farm'?34:24);t++){var o=clamp(b+Math.round((rnd(t+mi*90)-.5)*(wide?90:50)),2,R.length-3),q=R[o],r=R[o+2],a=Math.atan2(r.y-q.y,r.x-q.x),sd=rnd(t+mi*90+400)>.5?1:-1,ds=(13+rnd(t+800+mi*90)*(wide?46:20))*sd;
      var hx=q.x-Math.sin(a)*ds,hy=q.y+Math.cos(a)*ds;if(Math.hypot(hx-c.x,hy-c.y)>30&&sam(G[0],hx,hy)>9&&sam(G[2],hx,hy)>(wide?16:9))houses.push([hx,hy,a,5+rnd(t+77)*7,4+rnd(t+99)*4])}});
  // 高度數字：只標 400、800、1200
  labels=[];[400,800,1200].forEach(function(lv){for(var c=0;c<(wide?7:3);c++){var X=W*(c+.5)/(wide?7:3),best=null;
    for(var Y=0;Y<H-60;Y+=6){var a=quick(X,Y)-lv,b=quick(X,Y+6)-lv;if(a*b<=0){var gx=quick(X+7,Y)-quick(X-7,Y),gy=quick(X,Y+7)-quick(X,Y-7),an=Math.atan2(gx,-gy);if(an>Math.PI/2)an-=Math.PI;if(an<-Math.PI/2)an+=Math.PI;
      if(sam(G[2],X,Y)>34&&!slides.some(function(q){return Math.hypot(q.x-X,q.y-Y)<220})&&sam(G[0],X,Y)>30&&sam(G[1],X,Y)>30&&Math.abs(an)<1&&!labels.some(function(l){return Math.hypot(l[0]-X,l[1]-Y)<200*S}))best=best||[X,Y,an,lv]}}
    if(best)labels.push(best)}});
  // 三角點：找附近的山頭
  peaks=[];for(i=0;i<260&&peaks.length<(wide?12:9);i++){x=rnd(i+900)*W;y=rnd(i+1900)*H;for(k=0;k<70;k++){var bx=x,by=y,bh=quick(x,y);[[9,0],[-9,0],[0,9],[0,-9]].forEach(function(d){var z=quick(x+d[0],y+d[1]);if(z>bh){bh=z;bx=x+d[0];by=y+d[1]}});if(bx===x&&by===y)break;x=bx;y=by}
    if(x>20&&x<W-20&&y>30&&y<H-30&&sam(G[2],x,y)>26&&sam(G[0],x,y)>34&&sam(G[1],x,y)>70&&!peaks.some(function(q){return Math.hypot(q[0]-x,q[1]-y)<H/20})){
      for(k=0;k<14;k++){var hh=height(x,y),X=x,Y=y;[[4,0],[-4,0],[0,4],[0,-4]].forEach(function(d){var z=height(x+d[0],y+d[1]);if(z>hh){hh=z;X=x+d[0];Y=y+d[1]}});if(X===x&&Y===y)break;x=X;y=Y} // 粗表找到以後再對準
      if(sam(G[0],x,y)>28&&sam(G[2],x,y)>16)peaks.push([x,y])}}
}

// 分層設色
var STOP=[[-200,198,227,181],[50,211,234,196],[100,221,239,208],[200,231,244,220],[300,240,248,231],[450,248,252,243],[700,253,254,248],[850,254,254,249],[1000,252,251,235],[1100,251,247,221],[1200,248,241,205],[1300,243,231,185]];
var LUT=new Uint8Array(1800*3);(function(){for(var i=0;i<1800;i++){var h=i-200,c=STOP[0];STOP.forEach(function(s){if(h>=s[0])c=s});LUT[i*3]=c[1];LUT[i*3+1]=c[2];LUT[i*3+2]=c[3]}})();


function tint(d,q,z,s){var l=clamp(Math.round(z)+200,0,1799)*3;
  if(s>0){s*=.48;d[q]=LUT[l]+(255-LUT[l])*s;d[q+1]=LUT[l+1]+(255-LUT[l+1])*s;d[q+2]=LUT[l+2]+(255-LUT[l+2])*s}
  else{s*=-.34;d[q]=LUT[l]*(1-s);d[q+1]=LUT[l+1]*(1-s*.82);d[q+2]=LUT[l+2]*(1-s*.86)}d[q+3]=255}
function slope(gx,gy){return clamp((gx+gy)*.62/Math.sqrt(1+(gx*gx+gy*gy)*.6),-1,1)}
// 整張圖的小縮圖：只有顏色和暈渲，磚還沒到的地方先看到它
function preview(){var n=Q.length/qw,cv=mk(qw,n),g=cv.getContext('2d'),im=g.createImageData(qw,n);
  for(var j=0,o=0;j<n;j++)for(var i=0;i<qw;i++,o++)tint(im.data,o*4,Q[o],slope((Q[i<qw-1?o+1:o]-Q[i?o-1:o])/(2*QC),(Q[j<n-1?o+qw:o]-Q[j?o-qw:o])/(2*QC)));
  g.putImageData(im,0,0);return cv}
// 一塊一塊畫
var off;
function drawTile(n,dpr){
  var y0=n*TH,hh=Math.min(TH,H-y0);
  var cv=mk(Math.round(W*dpr),Math.round(hh*dpr));
  var g=cv.getContext('2d'),c=wide?6:4,nxn=Math.ceil(W/c)+4,nyn=Math.ceil(hh/c)+4,h=new Float32Array(nxn*nyn),i,j,o;
  for(j=0;j<nyn;j++)for(i=0;i<nxn;i++)h[j*nxn+i]=height((i-1)*c,y0+(j-1)*c);
  // 底色和暈渲
  var sh=new Float32Array(nxn*nyn);for(j=0;j<nyn;j++)for(i=0;i<nxn;i++){o=j*nxn+i;var gx=(h[j*nxn+Math.min(i+1,nxn-1)]-h[j*nxn+Math.max(i-1,0)])/(2*c),gy=(h[Math.min(j+1,nyn-1)*nxn+i]-h[Math.max(j-1,0)*nxn+i])/(2*c);
    sh[o]=slope(gx,gy)}
  off=off||mk(1,1);var f=2,pw=Math.ceil(W/f),ph=Math.ceil(hh/f);off.width=pw;off.height=ph;var og=off.getContext('2d'),im=og.createImageData(pw,ph),d=im.data,q=0;
  for(j=0;j<ph;j++){var fy=(j+.5)*f/c+1,jy=fy|0,v=fy-jy,r0=jy*nxn,r1=r0+nxn;for(i=0;i<pw;i++){var fx=(i+.5)*f/c+1,ix=fx|0,u=fx-ix,a=(1-u)*(1-v),b=u*(1-v),e=(1-u)*v,k=u*v;
    var z=h[r0+ix]*a+h[r0+ix+1]*b+h[r1+ix]*e+h[r1+ix+1]*k,s=sh[r0+ix]*a+sh[r0+ix+1]*b+sh[r1+ix]*e+sh[r1+ix+1]*k;
    tint(d,q,z,s);q+=4}}
  og.putImageData(im,0,0);g.scale(dpr,dpr);g.imageSmoothingEnabled=true;g.drawImage(off,0,0,pw*f,ph*f);
  // 等高線
  var mid=new Path2D(),idx=new Path2D();
  for(j=0;j<nyn-1;j++)for(i=0;i<nxn-1;i++){o=j*nxn+i;var A=h[o],B=h[o+1],C=h[o+nxn+1],E=h[o+nxn],mn=Math.min(A,B,C,E),mx=Math.max(A,B,C,E),x=(i-1)*c,y=(j-1)*c;
    for(var lv=Math.ceil(mn/10)*10;lv<=mx;lv+=10){var p=[];
      if((A<lv)!==(B<lv))p.push(x+c*(lv-A)/(B-A),y);if((B<lv)!==(C<lv))p.push(x+c,y+c*(lv-B)/(C-B));if((E<lv)!==(C<lv))p.push(x+c*(lv-E)/(C-E),y+c);if((A<lv)!==(E<lv))p.push(x,y+c*(lv-A)/(E-A));
      if(p.length>=4){var t=lv%50===0?idx:mid;t.moveTo(p[0],p[1]);t.lineTo(p[2],p[3]);if(p.length===8){t.moveTo(p[4],p[5]);t.lineTo(p[6],p[7])}}}}
  g.lineCap='round';g.strokeStyle='#b88350';g.lineWidth=.85;g.stroke(mid);g.strokeStyle='#9c6332';g.lineWidth=1.7;g.stroke(idx);
  g.translate(0,-y0);
  function near(y,m){return y>y0-m&&y<y0+hh+m}
  // 方格線
  var gs=wide?240:130;g.strokeStyle='rgba(0,0,0,.2)';g.lineWidth=.7;g.beginPath();for(x=gs*.3;x<W;x+=gs){g.moveTo(x,y0);g.lineTo(x,y0+hh)}for(y=Math.ceil(y0/gs)*gs;y<y0+hh+1;y+=gs){g.moveTo(0,y);g.lineTo(W,y)}g.stroke();
  // 溪溝
  g.strokeStyle='#4b9bd0';g.lineJoin='round';streams.forEach(function(p){if(!p.some(function(a){return near(a.y,10)}))return;for(var i=0;i<p.length-1;i+=6){g.lineWidth=.8+1.1*i/p.length;g.beginPath();g.moveTo(p[i].x,p[i].y);for(var k=1;k<=6&&i+k<p.length;k++)g.lineTo(p[i+k].x,p[i+k].y);g.stroke()}});
  // 荖濃溪
  if(Rv.length){[[2.6,'#2478b5'],[0,'#b9def2']].forEach(function(s){g.strokeStyle=s[1];g.lineCap='round';for(var i=0;i<Rv.length-2;i+=2){if(!near(Rv[i].y,60))continue;noised(Rv[i].l/150,77);g.lineWidth=(wide?25:16)*(1+nv*.42)+s[0];g.beginPath();g.moveTo(Rv[i].x,Rv[i].y);g.lineTo(Rv[i+1].x,Rv[i+1].y);g.lineTo(Rv[i+2].x,Rv[i+2].y);g.stroke()}});
    g.strokeStyle='#5fa9d6';g.lineWidth=1;for(i=8;i<Rv.length-8;i+=9){var a0=Rv[i],a1=Rv[i+4];if(!near(a0.y,20))continue;var w=(rnd(i)-.5)*(wide?13:7),m=Math.hypot(a1.x-a0.x,a1.y-a0.y)||1,ox=-(a1.y-a0.y)/m*w,oy=(a1.x-a0.x)/m*w;g.beginPath();g.moveTo(a0.x+ox,a0.y+oy);g.lineTo(a1.x+ox,a1.y+oy);g.stroke()}}
  // 崩塌地
  slides.forEach(function(s,si){var rx=wide?168:125,ry=wide?92:56;if(!near(s.y,ry+40))return;g.save();
    g.beginPath();for(var a=0;a<=60;a++){var th=a/60*6.2832;noised(Math.cos(th)*1.7+5,Math.sin(th)*1.7+si+9);var r=1+nv*.3;g[a?'lineTo':'moveTo'](s.x+Math.cos(th)*rx*r,s.y+Math.sin(th)*ry*r)}g.closePath();g.fillStyle='rgba(255,252,240,.88)';g.fill();g.clip();
    g.fillStyle='#7d4a1e';for(a=0;a<(wide?620:330);a++){var xx=s.x+(rnd(a)-.5)*rx*2.7,yy=s.y+(rnd(a+3000)-.5)*ry*2.7,z=.7+rnd(a+6000)*1.5;g.beginPath();g.arc(xx,yy,z,0,7);g.fill()}g.restore();
    g.strokeStyle='#7d4a1e';g.lineWidth=2.2;g.beginPath();var pt=[];for(a=33;a<=57;a++){th=a/60*6.2832;noised(Math.cos(th)*1.7+5,Math.sin(th)*1.7+si+9);r=1+nv*.3;pt.push([s.x+Math.cos(th)*rx*r,s.y+Math.sin(th)*ry*r])}pt.forEach(function(p,i){g[i?'lineTo':'moveTo'](p[0],p[1])});g.stroke();
    g.lineWidth=1.3;g.beginPath();pt.forEach(function(p){g.moveTo(p[0],p[1]);g.lineTo(p[0]+(s.x-p[0])*.1,p[1]+13)});g.stroke()});
  // 梅園
  trees.forEach(function(t){if(!near(t[1],12))return;var r=wide?5:4;g.fillStyle='#fff';g.beginPath();g.arc(t[0],t[1],r+1.6,0,7);g.fill();g.fillStyle='#3f9145';g.beginPath();g.arc(t[0],t[1],r,0,7);g.fill();g.fillRect(t[0]-.8,t[1]+r-1,1.6,4.5)});
  // 房子
  g.fillStyle='#000';houses.forEach(function(b){if(!near(b[1],14))return;g.save();g.translate(b[0],b[1]);g.rotate(b[2]);g.fillRect(-b[3]/2,-b[4]/2,b[3],b[4]);g.restore()});
  // 三角點
  peaks.forEach(function(p){if(!near(p[1],14))return;g.beginPath();g.moveTo(p[0],p[1]-9);g.lineTo(p[0]+9,p[1]+6.500);g.lineTo(p[0]-9,p[1]+6.500);g.closePath();g.fillStyle='#fff';g.fill();g.strokeStyle='#000';g.lineWidth=1.7;g.stroke();g.fillStyle='#000';g.beginPath();g.arc(p[0],p[1]+1.300,1.900,0,7);g.fill()});
  return cv;
}

return{curve:curve,TH:TH,
  color:function(h){var l=clamp(Math.round(h)+200,0,1799)*3;return'rgb('+LUT[l]+','+LUT[l+1]+','+LUT[l+2]+')'},
  set:function(s){W=s.W;H=s.H;S=s.S;wide=s.wide;R=s.R;Rv=s.Rv;Ey=s.Ey;rects=s.rects;groves=s.groves;slides=s.slides;shelves=s.shelves;towns=s.towns;end=R[R.length-1];grid();coarse();plant();return labels},
  preview:preview,cell:QC,tile:drawTile};
}

/* ---------- 梅園的一年：你在這裡 ----------
   照台灣時間算上、中、下旬。清明每年不是 4 月 4 日就是 5 日，用公式算。「留在樹上變黃」沒有日期可以對，不標。 */
(function(){
  var t=new Date(Date.now()+288e5),m=t.getUTCMonth()+1,d=t.getUTCDate(),y=t.getUTCFullYear()%100,qing=Math.floor(y*.2422+4.81)-Math.floor(y/4);
  var i=m===1||m===12&&d>20?0:m===3&&d>20||m===4&&d<qing?1:m===4?2:m===5?4:5,li=$$('.year li')[i],p=D.createElement('p');
  p.className='here';p.innerHTML=$('.me svg').outerHTML+'現在是 '+m+' 月'+(d<11?'上':d<21?'中':'下')+'旬';
  li.classList.add('now');li.setAttribute('aria-current','date');li.insertBefore(p,li.firstChild);
})();

/* ---------- 量版面 ---------- */
var W=0,H=0,S=1,wide=true,R=[],RL=0,Rv=[],end=null,marks={},docH=0,stp=0,eng=Engine(),TH=eng.TH;
function pos(e){var a=e.getBoundingClientRect(),b=sheet.getBoundingClientRect();return{x:a.left-b.left,y:a.top-b.top,w:a.width,h:a.height,e:e}}
function bare(p){return{x:p.x,y:p.y,w:p.w,h:p.h,rx:p.rx,ry:p.ry}}
function shown(e){return getComputedStyle(e).display!=='none'}
function nearest(pts,x,y){var b=0,bd=1e9;for(var i=0;i<pts.length;i++){var d=(pts[i].x-x)*(pts[i].x-x)+(pts[i].y-y)*(pts[i].y-y);if(d<bd){bd=d;b=i}}return b}
function toD(p){var s='M'+p[0].x.toFixed(1)+' '+p[0].y.toFixed(1);for(var i=1;i<p.length;i++)s+='L'+p[i].x.toFixed(1)+' '+p[i].y.toFixed(1);return s}
function measure(){
  var r=sheet.getBoundingClientRect();W=Math.round(r.width);H=Math.round(r.height);wide=innerWidth>=1100;S=clamp(W/1440,.5,1.25);docH=D.documentElement.scrollHeight;
  var w=$$('[data-w]').filter(shown).map(pos);
  R=eng.curve(w,wide?300:120,wide?9:3.5,wide?74:46,2.5);RL=R[R.length-1].l;end=R[R.length-1];
  var riv=$$('[data-r]').filter(shown).map(pos);Rv=riv.length>1?eng.curve(riv,wide?400:160,wide?13:7,wide?120:80,40.5):[];
  // 沿路線的高度
  var ks=[];w.forEach(function(p){if(p.e.dataset.e)ks.push([p.y,+p.e.dataset.e])});ks.sort(function(a,b){return a[0]-b[0]});
  var Ey=new Float32Array(Math.ceil(H/8)+3);
  for(var i=0,k=0;i<Ey.length;i++){var y=i*8;while(k<ks.length-1&&ks[k+1][0]<y)k++;
    var a=ks[k],b=ks[Math.min(k+1,ks.length-1)];Ey[i]=y<=a[0]?a[1]:b===a?a[1]:lerp(a[1],b[1],clamp((y-a[0])/(b[0]-a[0]),0,1))}
  for(var q=0;q<3;q++){var c=Ey.slice(),n=18;for(i=0;i<Ey.length;i++){var s=0,m=0;for(var j=-n;j<=n;j++){var o=clamp(i+j,0,Ey.length-1);s+=c[o];m++}Ey[i]=s/m}}
  // 文字的位置，地形在這裡會緩一點
  var rects=$$('h1 span,.hero-t,h2>span,.road h2,.story h2,.oem h2,.col p,.road p,.plate,.box,.ev,.year li,.year h3,.compass,.start,.intro p,.goods h3,.goods li').map(pos).filter(function(p){return p.w>0});
  var groves=$$('[data-g]').filter(shown).map(function(e){var p=pos(e),c=getComputedStyle(e),sec=e.parentNode.getBoundingClientRect();
    function len(v,base){v=v.trim();return v.slice(-1)==='%'?parseFloat(v)/100*base:parseFloat(v)}
    p.rx=len(c.getPropertyValue(wide?'--gw':'--mgw'),sec.width)/2;p.ry=len(c.getPropertyValue(wide?'--gh':'--mgh'),sec.height)/2;return p});
  // 商品架：同一排的名牌合成一道坎
  var shelves=[];$$('.goods .tag').map(pos).forEach(function(p){var l=shelves[shelves.length-1];
    if(l&&Math.abs(l.y-p.y)<8){l.x0=Math.min(l.x0,p.x);l.x1=Math.max(l.x1,p.x+p.w);l.dn=Math.max(l.dn,p.h)}else shelves.push({x0:p.x,x1:p.x+p.w,y:p.y,dn:p.h})});
  shelves.forEach(function(s){s.y+=s.dn-(wide?26:18);s.up=wide?300:150;s.dn=wide?74:46;s.a=wide?115:80;s.pad=wide?120:34;s.x0-=wide?20:4;s.x1+=wide?20:4});
  var towns={};['start','factory','farm'].forEach(function(m){var e=$('[data-m='+m+']');if(e)towns[m]=bare(pos(e))});
  return{W:W,H:H,S:S,wide:wide,R:R,Rv:Rv,Ey:Ey,rects:rects.map(bare),groves:groves.map(bare),slides:$$('[data-s]').filter(shown).map(pos).map(bare),shelves:shelves,towns:towns};
}

/* ---------- 地圖磚：一次畫一塊，先畫看得到的，再往外預畫 ---------- */
var inked=0,tiles={},gen=0,pool=[],doing={},cap=6,va=0,vb=0,dir=1,dpr=1,job=null;
function boot(E){var e=E();onmessage=function(m){var d=m.data;if(d.set){var l=e.set(d.set),v=e.preview().transferToImageBitmap();postMessage({g:d.g,labels:l,b:v},[v])}else{var b=e.tile(d.n,d.dpr).transferToImageBitmap();postMessage({g:d.g,n:d.n,b:b},[b])}}}
function crew(w){var o={w:w,busy:false,ready:false};pool.push(o);if(!w)return;
  w.onmessage=function(m){var d=m.data;if(d.g!==gen){if(d.b)d.b.close();return}
    var c=D.createElement('canvas');c.width=d.b.width;c.height=d.b.height;c.getContext('bitmaprenderer').transferFromImageBitmap(d.b);
    if(d.labels){o.ready=true;if(o===pool[0])land(d.labels,c)}else{o.busy=false;delete doing[d.n];put(d.n,c)}pump()};
  w.onerror=function(e){if(e.preventDefault)e.preventDefault();if(pool.length&&pool[0].w){pool=[];doing={};crew(null);if(job)local(job)}}}
try{if(window.Worker&&window.OffscreenCanvas&&window.ImageBitmapRenderingContext&&new OffscreenCanvas(1,1).getContext('2d')){
  var src=URL.createObjectURL(new Blob(['('+boot+')('+Engine+')'],{type:'text/javascript'}));crew(new Worker(src));if((navigator.hardwareConcurrency||2)>3)crew(new Worker(src))}}catch(e){pool=[]}
if(!pool.length)crew(null);
function local(s){var l=eng.set(s);pool[0].ready=true;land(l,eng.preview());pump()}
function land(l,c){heights(l);var k=eng.cell;c.className='far';c.style.cssText='left:'+-1.5*k+'px;top:'+-1.5*k+'px;width:'+c.width*k+'px;height:'+c.height*k+'px';var old=$('.far',tilesBox);if(old)old.remove();tilesBox.insertBefore(c,tilesBox.firstChild)}
function put(n,c){var y=n*TH,h=Math.min(TH,H-y);c.style.cssText='top:'+y+'px;width:'+W+'px;height:'+h+'px';if(tiles[n])tiles[n].remove();tiles[n]=c;tilesBox.appendChild(c);
  for(var i=va;i<=Math.min(vb,Math.ceil(H/TH)-1);i++)if(!tiles[i])return;clearTimeout(inked);inked=setTimeout(function(){tilesBox.classList.add('on')},300)} // 看得到的都畫好了，收掉墊底的靜態等高線
function far(n){return n<va?(va-n)*(dir<0?1:1.5):n>vb?(n-vb)*(dir>0?1:1.5):0}
function pump(){
  var idle=pool.filter(function(o){return o.ready&&!o.busy});if(!idle.length)return;
  var mx=Math.ceil(H/TH)-1,want=[],i;for(i=0;i<=mx;i++)want.push(i);
  want.sort(function(a,b){return far(a)-far(b)});want=want.slice(0,Math.max(cap,vb-va+2));
  Object.keys(tiles).forEach(function(k){if(want.indexOf(+k)<0){tiles[k].width=0;tiles[k].remove();delete tiles[k]}});
  want.filter(function(n){return !tiles[n]&&!doing[n]}).slice(0,idle.length).forEach(function(n,q){var o=idle[q],g=gen;o.busy=true;doing[n]=1;
    if(o.w)o.w.postMessage({g:g,n:n,dpr:dpr});else setTimeout(function(){o.busy=false;delete doing[n];if(g!==gen)return pump();put(n,eng.tile(n,dpr));pump()},far(n)?60:0)});
}
function look(y){var a=clamp(Math.floor((y-stp)/TH),0,1e4),b=Math.max(a,Math.floor((y-stp+innerHeight)/TH));if(a!==va||b!==vb){dir=a+b>=va+vb?1:-1;va=a;vb=b;pump()}}

/* ---------- 路線 ---------- */
function el(n,a,p){var e=D.createElementNS(NS,n);for(var k in a)e.setAttribute(k,a[k]);(p||svg).appendChild(e);return e}
var lastI=0,walk=[],wi=0,SEG=48,ymap,sts;
var ICON={
  factory:'<path d="M-15 11V-5l9 6v-6l9 6v-6l9 6V11Z" fill="#000"/><path d="M8-1V-14h5V2" fill="#000"/>',
  farm:'<path d="M-14 12V-2L0-13 14-2V12Z" fill="#000"/><path d="M-4 12V2H4V12Z" fill="#fff"/>',
  tree:'<circle r="9" cy="-3" fill="#3f9145"/><path d="M0 0V13" stroke="#000" stroke-width="2.500"/>',
  jar:'<path d="M-7-15H7L11-6H-11Z" fill="#000"/><path d="M-9-5H9Q12-3 12 1V10Q12 13 9 13H-9Q-12 13-12 10V1Q-12-3-9-5Z" fill="#fff" stroke="#000" stroke-width="2.400"/><path d="M-9.500 7a3.700 3.700 0 1 0 7.400 0a3.700 3.700 0 1 0-7.400 0M2 7.500a3.700 3.700 0 1 0 7.400 0a3.700 3.700 0 1 0-7.400 0M-4 .5a3.700 3.700 0 1 0 7.400 0a3.700 3.700 0 1 0-7.400 0" fill="#000"/>',
  bottle:'<path d="M-3-16H3V-6Q8-2 8 3V14H-8V3Q-8-2-3-6Z" fill="#000"/><path d="M-8 3H8V10H-8Z" fill="#fff"/>',
  can:'<path d="M-13-13H13V-7H-13Z" fill="#000"/><path d="M-10.500-6H10.500V13H-10.500Z" fill="#fff" stroke="#000" stroke-width="2.400"/><circle cx="0" cy="4" r="5.500" fill="#000"/>',
  bag:'<path d="M-10-5H10L12 14H-12Z" fill="#000"/><path d="M-5-4V-9Q0-15 5-9V-4" fill="none" stroke="#000" stroke-width="2.400"/><path d="M-6 2H6V9H-6Z" fill="#fff"/>',
  top:'<path d="M-13 13L-5-6H5L13 13M-9 4H9M-8-6H8" fill="none" stroke="#000" stroke-width="2.600"/><path d="M-10-6L0-14 10-6Z" fill="#000"/>'
};
function route(){
  svg.innerHTML='';svg.setAttribute('width',W);svg.setAttribute('height',H);svg.style.cssText='--rw2:'+(wide?15:11)+';--rw1:'+(wide?11:7.6)+';--rw0:'+(wide?2.6:2);
  var d=toD(R);
  $$('[data-b]').filter(shown).forEach(function(e){var p=pos(e),f=pos($('[data-m=fork]')),i=nearest(R,f.x,f.y),c=eng.curve([R[i],{x:lerp(R[i].x,p.x,.35),y:R[i].y+(p.y>R[i].y?14:-4)},p],60,wide?3:0,40,8),b=toD(c);el('path',{'class':'b-case',d:b});el('path',{'class':'b-fill',d:b})});
  el('path',{'class':'r-case',d:d});el('path',{'class':'r-fill',d:d});
  walk=[];wi=0;for(var s0=0;s0<R.length-1;s0+=SEG){var pt=R.slice(s0,s0+SEG+1),ln=pt[pt.length-1].l-pt[0].l;walk.push({a:pt[0].l,n:ln,e:el('path',{'class':'r-walk',d:toD(pt),visibility:'hidden'})})}
  // 路名、河名
  if(Rv.length){var rev=Rv[0].x>Rv[Rv.length-1].x&&!wide?Rv:Rv,p2=[],i;
    var from=nearest(Rv,wide?W*.86:W*.95,Rv[0].y+(wide?60:40)),n=wide?110:40;p2=rev.slice(from,from+n).map(function(p){return{x:p.x,y:p.y}}).reverse();
    if(p2.length>5){el('path',{id:'pv',d:toD(p2)});var t=el('text',{'class':'t-river','font-size':wide?40:25,'letter-spacing':wide?24:8,dy:wide?-24:-15}),tp=el('textPath',{href:'#pv',startOffset:'4%'},t);tp.textContent='荖濃溪'}}
  marks={};$$('[data-m]').filter(shown).forEach(function(e){var p=pos(e),q=R[nearest(R,p.x,p.y)],m=e.dataset.m;marks[m]=q;
    if(m==='shield'){var s=el('g',{'class':'sh',transform:'translate('+q.x+' '+q.y+') scale('+(wide?1.25:1)+')'});s.innerHTML='<path d="M0-28C9-24 19-24 27-26C30-6 24 16 0 30C-24 16-30-6-27-26C-19-24-9-24 0-28Z" style="fill:#fff"/><path d="M0-24C8-20.500 17-20.500 24-22C26-5 21 13 0 25.500C-21 13-26-5-24-22C-17-20.500-8-20.500 0-24Z" style="fill:#175fa3"/><text y="9" text-anchor="middle" font-size="25">20</text>'}
    else if(ICON[m]){var k=el('g',{transform:'translate('+q.x+' '+q.y+') scale('+(wide?(m==='jar'||m==='bottle'||m==='can'||m==='bag'?1.1:1.3):.84)+')'});k.innerHTML='<circle r="23" fill="#fff" stroke="#000" stroke-width="2.200"/>'+ICON[m]}
  });
  // 台 20 線路名沿著公路走
  var sp=marks.shield;if(sp&&wide){var c0=nearest(R,sp.x,sp.y),seg=R.slice(Math.max(0,c0-120),c0-8).map(function(p){return{x:p.x,y:p.y}}).reverse();el('path',{id:'pr',d:toD(seg)});var t2=el('text',{'font-size':34,'letter-spacing':22,dy:50,fill:'#000'}),q2=el('textPath',{href:'#pr',startOffset:'6%'},t2);q2.textContent='南橫公路'}
  // y 對到路線長度
  ymap=new Int32Array(H+2);var j=0,my=-1;for(var y=0;y<=H;y++){while(j<R.length-1&&R[j].y<y)j++;ymap[y]=j}
  lastI=R.length-1;while(lastI>2&&RL-R[lastI].l<(wide?46:34))lastI--;
  sts=$$('[data-st]').map(function(s){return s.getBoundingClientRect().top+scrollY-stp});
}
// 高度數字：只標 400、800、1200，位置由引擎挑
function heights(L){$$('.hts',svg).forEach(function(e){e.remove()});var g=el('g',{'class':'hts','font-size':wide?17:14});svg.insertBefore(g,svg.firstChild);
  L.forEach(function(l){el('text',{transform:'translate('+l[0].toFixed(1)+' '+l[1].toFixed(1)+') rotate('+(l[2]*57.2958).toFixed(1)+')',dy:'.36em','text-anchor':'middle'},g).textContent=l[3]===1200?'1,200':l[3]})}

/* ---------- 高度計 ---------- */
var links=$$('.gauge ol a'),lis=$$('.gauge li'),rv=$('.read-v'),rp=$('.read-p'),stick=$('.stick'),pc=$('.prof-c'),pl=$('.prof-l'),plen=pl.getTotalLength(),PP=[];for(var pi=0;pi<=200;pi++){var pq=pl.getPointAtLength(plen*pi/200);PP.push([pq.x.toFixed(1),pq.y.toFixed(1)])}
// 高度只有這幾個數字有根據，其他地方只寫位置，不寫公尺
var READ=[['山下','燕巢，工廠'],['開始上山','南橫公路，台 20 線'],['到寶來了','龍山農場'],['繼續往上','寶來的山路'],['約 400 公尺','梅園從這裡開始'],['約 800 公尺','竹林，梅園'],['補給站','17 樣商品和定價'],['約 800 公尺','停下來看圖例'],['快到瞭望台','談代工的岔路'],['1,200 公尺','寶來瞭望台']];
var cur=0,cs=-1,cr=-1,raf=0,roadY=0,lastBend=0,grove=0;
function target(sy,vh){var max=Math.max(1,docH-vh),p=clamp(sy/max,0,1),a=R[0].y+stp,b=end.y+stp-max,q=ss(0,.05,p),v=vh*.52;
  var y=sy+lerp(a,v,q);var z=ss(.93,1,p);y=lerp(y,Math.max(b+max,0),z);return clamp(y-stp,R[0].y,end.y)}
var last=0;function tick(now){
  raf=0;if(!ymap)return;now=now||performance.now();var sy=scrollY,vh=innerHeight;look(sy);var dt=Math.min(120,now-(last||now-16));last=now;var t=Math.min(ymap[Math.round(clamp(target(sy,vh),0,H))],lastI);
  if(still||Math.abs(t-cur)>700)cur=t;else cur+=(t-cur)*(1-Math.exp(-dt/95));if(Math.abs(t-cur)<.4)cur=t;
  var i=clamp(Math.floor(cur),0,R.length-2),f=cur-i,x=lerp(R[i].x,R[i+1].x,f),y=lerp(R[i].y,R[i+1].y,f),l=lerp(R[i].l,R[i+1].l,f);
  me.style.transform='translate3d('+x.toFixed(1)+'px,'+y.toFixed(1)+'px,0)';
  var w=clamp(Math.floor(i/SEG),0,walk.length-1),n;for(n=Math.min(w,wi);n<=Math.max(w,wi);n++)if(n!==w){walk[n].e.setAttribute('stroke-dasharray','none');walk[n].e.setAttribute('visibility',n<w?'visible':'hidden')}wi=w;walk[w].e.setAttribute('visibility','visible');walk[w].e.setAttribute('stroke-dasharray',(l-walk[w].a).toFixed(1)+' '+(walk[w].n+9));
  var ref=clamp(sy-stp+vh*.5,0,H),k=0;if(sy+vh>=docH-4)ref=H;
  while(k<sts.length-1&&sts[k+1]<=ref)k++;
  var nx=k<sts.length-1?sts[k+1]:end.y+1,fr=clamp((ref-sts[k])/(nx-sts[k]),0,1),lv=(k+(k<sts.length-1?fr:0))/(sts.length-1);
  if(ref<sts[0])lv=0;
  stick.style.setProperty('--h',(lv*100).toFixed(1)+'%');var pp=PP[Math.round(lv*200)];pc.setAttribute('cx',pp[0]);pc.setAttribute('cy',pp[1]);
  var r=k===0?(ref>roadY?1:0):k===1?2:k===2?(ref>lastBend?4:3):k===3&&ref<grove?4:k+2;
  if(k!==cs){cs=k;links.forEach(function(a,n){n===k?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current')})}
  if(r!==cr){cr=r;rv.textContent=READ[r][0];rp.textContent=READ[r][1]}
  if(cur!==t)ask();else last=0;
}
function ask(){if(!raf)raf=requestAnimationFrame(tick)}

/* ---------- 開始 ---------- */
var sig='';
function build(){
  stp=sheet.getBoundingClientRect().top+scrollY;
  var s=sheet.offsetWidth+'x'+sheet.offsetHeight;if(s===sig)return;sig=s;
  var c=cur&&R.length?cur:0,st=measure();Object.keys(tiles).forEach(function(k){tiles[k].remove()});tiles={};clearTimeout(inked);tilesBox.classList.remove('on');me.style.visibility='visible';
  route();roadY=$('#road').getBoundingClientRect().top+scrollY-stp;var lb=$('.bends li:last-child');lastBend=lb.getBoundingClientRect().bottom+scrollY-stp;grove=$('#orchard h2').getBoundingClientRect().top+scrollY-stp;
  // 磚還沒畫好之前，先用同一套分層設色鋪底
  var bg=[];for(var i=0;i<=24;i++)bg.push(eng.color(st.Ey[Math.min(st.Ey.length-1,Math.round(H*i/24/8))])+' '+(i/24*100).toFixed(1)+'%');tilesBox.style.background='linear-gradient('+bg+')';
  dpr=Math.min(devicePixelRatio||1,2);cap=clamp(Math.floor(8e7/(W*TH*dpr*dpr*4)),4,24);
  gen++;doing={};job=st;pool.forEach(function(o){o.busy=o.ready=false});va=clamp(Math.floor((scrollY-stp)/TH),0,1e4);vb=Math.floor((scrollY-stp+innerHeight)/TH);
  if(pool[0].w)pool.forEach(function(o){o.w.postMessage({g:gen,set:st})});else local(st);
  cur=c?ymap[Math.round(clamp(target(scrollY,innerHeight),0,H))]:0;tick();
}
var toc=$('.toc'),lad=$('.ladder');
function menu(o){lad.classList.toggle('open',o);toc.setAttribute('aria-expanded',o);tick()}
toc.addEventListener('click',function(){menu(!lad.classList.contains('open'))});
lad.addEventListener('click',function(e){if(e.target.closest('a'))menu(false)});
D.addEventListener('keydown',function(e){if(e.key==='Escape'&&lad.classList.contains('open')){menu(false);toc.focus()}});
D.addEventListener('click',function(e){if(lad.classList.contains('open')&&!e.target.closest('.gauge'))menu(false)});
addEventListener('scroll',ask,{passive:true});
var tm=0;function later(){clearTimeout(tm);tm=setTimeout(build,140)}
addEventListener('resize',function(){docH=D.documentElement.scrollHeight;later();ask()});
if(window.ResizeObserver)new ResizeObserver(later).observe(sheet);
// 等字型載好再量一次就好，最多等半秒
if(D.fonts&&D.fonts.ready){sheet.offsetWidth;var once=function(){if(!sig)build()};D.fonts.ready.then(function(){if(!sig)build();else{sig='';build()}});setTimeout(once,500)}else build();
})();
