/* 2009 年那一段：河從左邊的河床漫進版面，把字推開，再退回去。
   手機沒有空地可以讓字躲，所以字碰到河就反白、散開，順著水往下漂（跟封面標題同一招）。
   字的位置只跟捲動進度有關，停下來就停下來。沒有 JS 或減少動態時，用 CSS 的靜態版。 */
(function(){
  var flood=document.querySelector('.flood');
  if(!flood||!window.CSS||!CSS.supports('clip-path','polygon(0 0,1px 1px,0 1px)'))return;
  var stage=flood.querySelector('.stage'),A=flood.querySelector('.page-a'),B=flood.querySelector('.page-b'),
      river=flood.querySelector('.river'),cv=river.querySelector('canvas'),rt=river.querySelector('.river-text'),
      back=flood.querySelector('.back'),ctx=cv.getContext('2d'),
      calm=matchMedia('(prefers-reduced-motion: reduce)');
  var W=0,H=0,dpr=1,glyphs=[],boxA,boxB,cur=-1,last=0,raf=0,seen=false,bedX,bedW,midX,wide,small,ready=false;

  function clamp(v){return v<0?0:v>1?1:v}
  function ease(v){v=clamp(v);return v*v*(3-2*v)}
  function rnd(i){var s=Math.sin(i*127.1+3.7)*43758.5453;return s-Math.floor(s)}

  /* 把每個字量好位置，另外疊一層同樣位置的字來移動，原文留給螢幕閱讀器 */
  function collect(page){
    var box=document.createElement('div'); box.className='glyphs'; box.setAttribute('aria-hidden','true');
    var o=page.getBoundingClientRect(),list=[],range=document.createRange(),
        tw=document.createTreeWalker(page,NodeFilter.SHOW_TEXT),n;
    while(n=tw.nextNode()){
      if(!n.data.trim()||n.parentNode.closest('.back'))continue;
      var cs=getComputedStyle(n.parentNode),v=cs.writingMode.indexOf('vertical')===0,
          re=/[A-Za-z0-9]+|\S/g,m;
      while(m=re.exec(n.data)){
        range.setStart(n,m.index); range.setEnd(n,m.index+m[0].length);
        var r=range.getBoundingClientRect(); if(!r.width)continue;
        var s=document.createElement('span'); s.textContent=m[0];
        s.style.cssText='left:'+(r.left-o.left)+'px;top:'+(r.top-o.top)+'px;font-size:'+cs.fontSize+';font-weight:'+cs.fontWeight+(v?';writing-mode:vertical-rl':'');
        box.appendChild(s);
        var i=list.length;
        list.push({el:s,x:r.left-o.left+r.width/2,y:r.top-o.top+r.height/2,hw:r.width/2,big:parseFloat(cs.fontSize)>40,a:rnd(i)-.5,b:rnd(i+977),c:rnd(i+4111)-.5,s:rnd(i+2203)});
      }
    }
    page.appendChild(box);
    var wet=null;
    if(small){
      wet=box.cloneNode(true); wet.classList.add('wet'); river.insertBefore(wet,rt);
      list.forEach(function(g,i){g.wet=wet.children[i]});
    }
    return {box:box,wet:wet,list:list};
  }

  /* 靜態版：把捲動時寫上去的樣式都拿掉 */
  function still(){
    flood.classList.remove('is-live');
    river.style.clipPath=rt.style.opacity=A.style.visibility=B.style.visibility=back.style.opacity=back.style.visibility='';
  }

  function layout(){
    ready=false; flood.classList.remove('has-glyphs');
    flood.querySelectorAll('.glyphs').forEach(function(el){el.remove()});
    if(calm.matches)return still();
    flood.classList.add('is-live');
    W=stage.clientWidth; H=stage.clientHeight; small=W<=820;
    /* 畫面太矮放不下就用靜態版 */
    var need=Math.max(A.querySelector('h2').offsetHeight+A.querySelector('.cols').offsetHeight+60,B.querySelector('.cols').offsetHeight+(small?H*.18+70:40),rt.offsetHeight+60);
    if(need>H)return still();
    dpr=Math.min(window.devicePixelRatio||1,2); cv.width=W*dpr; cv.height=H*dpr;
    bedX=small?12:W*.05; bedW=small?14:30;
    midX=W*.5; wide=small?Math.max(W*.47,rt.offsetWidth/2+36):Math.max(rt.offsetWidth/2+92,W*.24);
    boxA=collect(A); boxB=collect(B); glyphs=[boxA,boxB];
    flood.classList.add('has-glyphs'); ready=true; cur=-1; kick();
  }

  /* 某個高度上，水漲了多少。上游先到，也先退 */
  function swell(y,up,down){var k=y/H,lag=.55; return ease(up*(1+lag)-lag*k)*(1-ease(down*(1+lag)-lag*k))}
  function centre(y,e){
    var k=y/H;
    var bed=bedX+Math.sin(k*5.2+.6)*(small?4:13), mid=midX+Math.sin(k*4.1+3.6)*(small?W*.05:W*.045)+Math.sin(k*9+1)*(small?3:9);
    return bed+(mid-bed)*e;
  }
  function half(y,e){
    var k=y/H;
    /* 中段最寬，放得下水面上的字 */
    var w=wide*(small?.74+.3*Math.sin(Math.PI*clamp(k*1.1-.05)):.8+.24*Math.sin(Math.PI*k))+Math.sin(k*23)*4+Math.sin(k*51+2)*2;
    return bedW+(w-bedW)*e;
  }

  function draw(q,t){
    /* 手機用捲了幾 px 來排時間，總長跟 style.css 的 .is-live 高度一起改；電腦用比例 */
    var p=q*(flood.offsetHeight-H),up=small?clamp((p-230)/1170):clamp((q-.13)/.3),down=small?clamp((p-3570)/620):clamp((q-.66)/.23),y,step=H/60,L=[],R=[],i;
    for(i=0;i<=60;i++){
      y=i*step; var e=swell(y,up,down),wob=Math.sin(y*.013+t*.0005)*(2+6*e),c=centre(y,e)+wob,h=half(y,e);
      L.push((c-h).toFixed(1)+'px '+y.toFixed(1)+'px'); R.unshift((c+h).toFixed(1)+'px '+y.toFixed(1)+'px');
    }
    river.style.clipPath='polygon('+L.concat(R).join(',')+')';

    ctx.setTransform(dpr,0,0,dpr,0,0); ctx.clearRect(0,0,W,H);
    ctx.strokeStyle='#3a505c'; ctx.lineWidth=1.5; ctx.lineCap='round';
    for(var j=0;j<13;j++){
      var f=-.92+j*.153+(rnd(j)-.5)*.08; ctx.globalAlpha=j%4===2?1:ease(up*2)*(1-ease(down*1.4)); ctx.setLineDash([220+rnd(j+9)*320,70+rnd(j+31)*180]);
      ctx.lineDashOffset=-(t*(.028+rnd(j+5)*.02)+q*H*1.4); ctx.beginPath();
      for(i=-1;i<=30;i++){y=i*H/29; var e2=swell(clamp(y/H)*H,up,down),x=centre(y,e2)+half(y,e2)*f+Math.sin(y*.012+j)*7*e2; i<0?ctx.moveTo(x,y):ctx.lineTo(x,y)}
      ctx.stroke();
    }

    /* 梅子和電話等水退了才出來，沒出來以前點不到也按不到 */
    var o=ease((down-.85)/.13); back.style.opacity=o; back.style.visibility=o>.02?'':'hidden';
    if(small)return wash(p,up,down);

    /* 前後兩頁的字在水最大的時候交換。前一頁收乾淨了後一頁才出來，中間只留河和正文，兩頁的字不會疊在一起 */
    var a=1-ease((q-.475)/.05),b=ease((q-.55)/.06);
    A.style.visibility=a>0?'visible':'hidden'; B.style.visibility=b>0?'visible':'hidden';
    boxA.box.style.opacity=a; boxB.box.style.opacity=b;
    move(boxA.list,up,down,a>0); move(boxB.list,up,down,b>0);
  }

  /* 手機的順序：水漫上來，前一頁的字反白、漂走；水面空了才放正文；正文收掉，後一頁的字從上游漂回來站好，水才退 */
  function wash(p,up,down){
    var a=clamp((p-895)/1210),b=1-clamp((p-3100)/585);
    show(A,boxA,a<1); show(B,boxB,b<1);
    if(a<1)carry(boxA.list,up,down,a*(.3+.7*a),1);
    if(b<1)carry(boxB.list,up,down,b*b,-1);
    /* 正文完全清楚的距離是 2100 到 3060，大約一個手機畫面高，滑大力一點也看得到 */
    rt.style.opacity=ease((p-1870)/230)*(1-ease((p-3060)/156));
  }
  function show(page,box,on){page.style.visibility=box.wet.style.visibility=on?'visible':'hidden'}
  function carry(list,up,down,f,dir){
    for(var i=0;i<list.length;i++){
      var g=list[i],e=swell(g.y,up,down),k=g.y/H,
          /* 泡進水裡多深，0 是還沒碰到 */
          w=e<=.0005?0:Math.max(ease((centre(g.y,e)+half(g.y,e)-g.x+g.hw*.4+6)/70),ease((e-.75)/.2));
      if(!w){if(g.off!==0){g.el.style.transform=g.wet.style.transform='';g.off=0}continue}
      g.off=1;
      /* 下游的字先走、走得快，行跟行才會拉開，不會疊在一起 */
      var dy=w*(g.c*(g.big?16:24)+f*(g.c*50+dir*H*(dir>0?.8+.6*k:1.55-.5*k))),
          dx=w*(g.a*9+f*(centre(g.y+dy,1)-centre(g.y,1)-(g.x-midX)*.12)),
          ro=w*g.a*(g.big?14:44)*(.6+f);
      g.el.style.transform=g.wet.style.transform='translate('+dx.toFixed(1)+'px,'+dy.toFixed(1)+'px) rotate('+ro.toFixed(1)+'deg)';
    }
  }

  function move(list,up,down,on){
    if(!on)return;
    var reach=130;
    for(var i=0;i<list.length;i++){
      var g=list[i],e=swell(g.y,up,down);
      if(e<=.0005){if(g.off!==0){g.el.style.transform='';g.off=0}continue}
      g.off=1;
      var d=g.x-centre(g.y,e),h=half(g.y,1),near=Math.exp(-Math.abs(d)/300),
          k=g.big?.55:1,
          dx=e*((h+26)*Math.tanh(d/reach)-d*.42+g.a*46*near),
          dy=e*near*120*(.25+g.b)*k+e*g.c*26,
          ro=e*(near*70*g.a+Math.sign(d)*near*13)*k;
      g.el.style.transform='translate('+dx.toFixed(1)+'px,'+dy.toFixed(1)+'px) rotate('+ro.toFixed(1)+'deg)';
    }
  }

  function tick(t){
    raf=0; if(!ready||!seen)return;
    var r=flood.getBoundingClientRect(),q=clamp(-r.top/(flood.offsetHeight-H)),dt=Math.min(t-last,60); last=t;
    cur=cur<0?q:cur+(q-cur)*(1-Math.exp(-dt/130));
    draw(cur,t); raf=requestAnimationFrame(tick);
  }
  function kick(){if(!raf&&seen&&ready)raf=requestAnimationFrame(tick)}

  new IntersectionObserver(function(es){seen=es[es.length-1].isIntersecting; kick()},{rootMargin:'20% 0px'}).observe(flood);
  if(!calm.matches)flood.classList.add('is-live');
  var rs=0; function relayout(){clearTimeout(rs);rs=setTimeout(function(){if(stage.clientWidth!==W||stage.clientHeight!==H||!ready)layout()},160)}
  (document.fonts&&document.fonts.ready||Promise.resolve()).then(function(){
    layout(); if(location.hash){var el=document.getElementById(location.hash.slice(1)); if(el)el.scrollIntoView({behavior:'instant'})}
  });
  addEventListener('resize',relayout);
  calm.addEventListener&&calm.addEventListener('change',function(){W=0;layout()});
})();

/* 合照和名單互相對照：指到一樣，兩邊同一個號碼一起亮 */
(function(){
  var shop=document.getElementById('shop'),now='';
  if(!shop)return;
  function light(n){
    if(n===now)return; now=n;
    shop.querySelectorAll('[data-n]').forEach(function(el){el.classList.toggle('on',el.getAttribute('data-n')===n)});
  }
  shop.addEventListener('mouseover',function(e){var t=e.target.closest('[data-n]');light(t?t.getAttribute('data-n'):'')});
  shop.addEventListener('mouseleave',function(){light('')});
})();

/* 一年的節奏：標出台灣現在是哪一旬。整年的內容 HTML 都寫好了，這裡只加一顆點和一行字。
   從12月下旬（梅花開）數起，一年36旬：0-3 梅花，9-12 採收，13-15 五月，其他是罐子裡醃的時間 */
(function(){
  var year=document.querySelector('.year');
  if(!year)return;
  var d=new Date(Date.now()+288e5),m=d.getUTCMonth(),day=d.getUTCDate(),x=day<11?0:day<21?1:2,i=(m*3+x+1)%36,
      s=i<4?[0,i,4]:i<9?[3,i-4,25]:i<13?[1,i-9,4]:i<16?[2,i-13,3]:[3,i-11,25],
      li=year.children[s[0]],tag=document.createElement('span');
  tag.className='now-tag'; tag.textContent='現在是'+(m+1)+'月'+['上旬','中旬','下旬'][x];
  li.insertBefore(tag,li.firstChild);
  li.style.setProperty('--at',((s[1]+.5)/s[2]).toFixed(3));
  li.classList.add('now'); li.setAttribute('aria-current','date'); year.classList.add('has-now');
})();
