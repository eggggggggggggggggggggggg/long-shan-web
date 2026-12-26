/* 一顆用線刻出來的梅子。t 從 0（剛下鹽）到 1（第 1,460 天） */
var Plum=(function(){
  var P=[],i;for(i=0;i<256;i++)P[i]=i;
  var s=7;function rnd(){s=(s*16807)%2147483647;return s/2147483647}
  for(i=255;i>0;i--){var j=Math.floor(rnd()*(i+1)),q=P[i];P[i]=P[j];P[j]=q}
  P=P.concat(P);
  function f(x){return x*x*x*(x*(x*6-15)+10)}
  function g(h,x,y,z){h&=15;var u=h<8?x:y,v=h<4?y:(h===12||h===14?x:z);return((h&1)?-u:u)+((h&2)?-v:v)}
  function L(a,b,t){return a+(b-a)*t}
  function noise(x,y,z){var X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z);x-=X;y-=Y;z-=Z;X&=255;Y&=255;Z&=255;
    var u=f(x),v=f(y),w=f(z),A=P[X]+Y,AA=P[A&255]+Z,AB=P[(A+1)&255]+Z,B=P[(X+1)&255]+Y,BA=P[B&255]+Z,BB=P[(B+1)&255]+Z;
    AA&=255;AB&=255;BA&=255;BB&=255;
    return L(L(L(g(P[AA],x,y,z),g(P[BA],x-1,y,z),u),L(g(P[AB],x,y-1,z),g(P[BB],x-1,y-1,z),u),v),
             L(L(g(P[AA+1],x,y,z-1),g(P[BA+1],x-1,y,z-1),u),L(g(P[AB+1],x,y-1,z-1),g(P[BB+1],x-1,y-1,z-1),u),v),w)}
  var R=64,S=220,TH0=0.62; // 圈數、每圈取樣、縫合線的經度
  function radius(ph,th,t){
    var sp=Math.sin(ph),cp=Math.cos(ph),x=sp*Math.cos(th),y=cp,z=sp*Math.sin(th);
    var r=1+0.035*cp*cp-0.02*sp;
    r-=0.26*Math.exp(-Math.pow(ph/0.30,2));                       // 蒂窩
    r+=0.03*Math.exp(-Math.pow((Math.PI-ph)/0.22,2));             // 果尖
    var d=Math.atan2(Math.sin(th-TH0),Math.cos(th-TH0))*sp;
    var run=Math.min(1,(Math.PI-ph)/0.9);
    r-=0.075*Math.exp(-d*d/0.012)*run; r+=0.03*Math.exp(-Math.pow((d-0.3)/0.24,2))*run*sp;
    if(t>0){
      var K=66,e=0.68*Math.pow(t,0.7), n1=noise(x*1.7+K,y*0.8+3,z*1.7+5);
      var w1=noise(x*2.5+n1*0.5+K*2,y*0.45+n1*0.3+2,z*2.5+31), w2=noise(x*4.4+w1*0.6+K,y*0.8+11,z*4.4+17);
      var fade=Math.min(1,sp*1.25);
      r-=e*0.085*Math.exp(-w1*w1/0.012)*fade;
      r-=e*0.030*Math.exp(-w2*w2/0.016)*fade;
      r+=e*0.07*n1; r*=1-0.13*e;
    }
    return r;
  }
  var ax=0.62,az=-0.30,cx=Math.cos(ax),sx=Math.sin(ax),cz=Math.cos(az),sz=Math.sin(az);
  function pos(ph,th,t,o){var r=radius(ph,th,t),sp=Math.sin(ph);var x=r*sp*Math.cos(th),y=r*Math.cos(ph),z=r*sp*Math.sin(th);
    var y1=y*cx-z*sx,z1=y*sx+z*cx; o[0]=x*cz-y1*sz;o[1]=x*sz+y1*cz;o[2]=z1;return o}
  var lx=-0.52,ly=0.66,lz=0.54;
  function draw(ctx,cX,cY,rad,t,color,minW,maxW,rings){
    ctx.fillStyle=color;var N=rings||R,a=[0,0,0],b=[0,0,0],c=[0,0,0],E=0.03;
    for(var k=0;k<N;k++){
      var ph=0.05+(Math.PI-0.1)*(k+0.5)/N, n=Math.max(40,Math.round(S*Math.sin(ph)+30)),pts=[];
      for(var i=0;i<=n;i++){
        var th=i/n*Math.PI*2; pos(ph,th,t,a);pos(ph+E,th,t,b);pos(ph,th+E/Math.max(0.15,Math.sin(ph)),t,c);
        var ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=c[0]-a[0],vy=c[1]-a[1],vz=c[2]-a[2];
        var nx=vy*uz-vz*uy,ny=vz*ux-vx*uz,nz=vx*uy-vy*ux,m=Math.sqrt(nx*nx+ny*ny+nz*nz)||1;nx/=m;ny/=m;nz/=m;
        var lam=Math.max(0,nx*lx+ny*ly+nz*lz), rim=1-Math.max(0,nz);
        var sh=1-lam; sh=Math.pow(sh,1.35); 
        var hx=lx,hy=ly,hz=lz+1,hm=Math.sqrt(hx*hx+hy*hy+hz*hz),sp=Math.pow(Math.max(0,(nx*hx+ny*hy+nz*hz)/hm),38);
        var w=minW+(maxW-minW)*sh-(minW*1.1)*sp; 
        // 圈與圈擠在一起的地方收細
        w*=Math.min(1,0.35+Math.max(0,nz)*1.3);
        pts.push([cX+a[0]*rad,cY-a[1]*rad,nz>0.02?Math.max(0,w):-1]);
      }
      // 連續可見的段落各畫成一條有粗細的帶子
      var st=0;while(st<=n&&pts[st][2]>=0)st++; if(st>n)st=0;
      var run=[];
      for(var q=0;q<=n+1;q++){var p=pts[(st+q)%n];
        if(p[2]>0.02&&q<=n){run.push(p)}else{if(run.length>2)ribbon(ctx,run);run=[]}}
    }
  }
  function ribbon(ctx,r){var n=r.length,i,L1=[],R1=[];
    for(i=0;i<n;i++){var a=r[Math.max(0,i-1)],b=r[Math.min(n-1,i+1)],dx=b[0]-a[0],dy=b[1]-a[1],m=Math.sqrt(dx*dx+dy*dy)||1,h=r[i][2]/2*Math.min(1,Math.min(i,n-1-i)/3+0.15);
      L1.push([r[i][0]-dy/m*h,r[i][1]+dx/m*h]);R1.push([r[i][0]+dy/m*h,r[i][1]-dx/m*h])}
    ctx.beginPath();ctx.moveTo(L1[0][0],L1[0][1]);for(i=1;i<n;i++)ctx.lineTo(L1[i][0],L1[i][1]);for(i=n-1;i>=0;i--)ctx.lineTo(R1[i][0],R1[i][1]);ctx.closePath();ctx.fill()}
  return{draw:draw}
})();

(function(){
  var $=function(i){return document.getElementById(i)},long=$('long'),now=long.querySelector('.now'),
      day=$('day'),when=$('when'),left=$('left'),cv=$('plum'),spent=$('spent'),screens=$('screens');
  var DAYS=1460,PX=6,START=6,cur=-1,wait=false;
  // 這一趟：t0 開始捲的時間、skip 按連結跳過、fast 用飛的跳過幾天、done 結語寫好了
  var t0=0,skip=false,fast=0,done=false,clickAt=-1e9,last=0,said=spent.innerHTML;

  // 換算成這個螢幕要捲幾屏
  function tell(){screens.textContent='在你這個螢幕上要捲 '+Math.round(DAYS*PX/innerHeight)+' 個畫面'}

  // 下鹽從 4 月 15 日算起，天數換成月份
  var ML=[31,28,31,30,31,30,31,31,30,31,30,31],YR=['一','二','三','四'];
  function month(d){d=(d+104)%365;for(var m=0;d>=ML[m];m++)d-=ML[m];return m+1}

  // 線條用的顏色，比長條深一點才看得清楚
  var ST=[[0,63,107,82],[.12,95,116,64],[.3,138,106,34],[.46,150,86,24],[.7,116,57,25],[1,78,40,27]];
  function hue(t){for(var i=1;i<ST.length;i++)if(t<=ST[i][0]){var a=ST[i-1],b=ST[i],k=(t-a[0])/(b[0]-a[0]);
    return 'rgb('+[1,2,3].map(function(j){return Math.round(a[j]+(b[j]-a[j])*k)}).join()+')'}return 'rgb(78,40,27)'}
  function plum(){
    var w=cv.clientWidth;if(!w)return;var r=Math.min(3,devicePixelRatio||1),W=Math.round(w*r);
    if(cv.width!==W||cv.height!==W){cv.width=W;cv.height=W}
    var x=cv.getContext('2d'),t=cur/DAYS,small=w<120,wr=small?t*.45:t;x.setTransform(r,0,0,r,0,0);x.clearRect(0,0,w,w);
    Plum.draw(x,w/2,w/2,w*.465,wr,hue(t),small?.3:.5,small?1.35:w/105,small?28:Math.round(46+w/22));
  }
  function digits(n){return n.toLocaleString('en-US').split('').map(function(c){return c===','?'<i class="c">,</i>':'<i>'+c+'</i>'}).join('')}

  function nb(s){return '<span class="nb">'+s+'</span>'}
  function finish(){
    done=true;var s=Math.round((performance.now()-t0)/1000);
    spent.innerHTML=skip?'你跳過去了。梅子沒有'+nb('這個按鈕，')+nb('要等 1,460 天。')
      :fast>DAYS/4?said
      :'你用 '+nb((s>=60?Math.floor(s/60)+' 分 '+(s%60)+' 秒':s+' 秒')+'捲完這一條。')+nb('梅子用了 1,460 天。');
  }
  // 按了會跳過長條的連結
  addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a[href^="#"]'),to=a&&$(a.getAttribute('href').slice(1));
    if(!to||cur===DAYS||to.getBoundingClientRect().top<long.getBoundingClientRect().bottom-1)return;
    clickAt=performance.now();if(t0)skip=true;
  });
  function update(force){
    wait=false;
    var L=long.getBoundingClientRect(),d=Math.round((now.getBoundingClientRect().top-L.top)/PX);
    d=Math.max(0,Math.min(DAYS,d));
    var t=performance.now(),dt=Math.max(16,t-last);last=t;
    if(d===cur&&force!==true)return;
    if(d<START){t0=0;done=false}                                          // 回到起點，重新計時
    else if(!t0){t0=t;fast=0;skip=t-clickAt<3000}
    var go=d-Math.max(cur,0);if(go*PX/dt>15||go*PX>innerHeight*1.5)fast+=go; // 一毫秒超過 15 像素，或一次跳過一屏半，手捲不出來
    cur=d;day.innerHTML=digits(d);
    var y=Math.min(3,Math.floor(d/365));
    when.textContent=d===DAYS?'滿四年':'第'+YR[y]+'年，'+month(d)+' 月';
    left.textContent=d===DAYS?'可以開了':'還要 '+(DAYS-d).toLocaleString('en-US')+' 天';
    now.classList.toggle('full',d===DAYS);plum();
    if(d===DAYS){clickAt=-1e9;if(!done)finish()}
  }
  function ask(){if(!wait){wait=true;requestAnimationFrame(update)}}
  addEventListener('scroll',ask,{passive:true});
  addEventListener('resize',function(){tell();update(true)});
  tell();update(true);
})();
