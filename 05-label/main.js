/* 撕標籤。
   把標籤的一角 C 拉到 P，摺線就是 CP 的中垂線：
   靠 P 的那一半還貼著（face），靠 C 的那一半翻過來（flap，沿摺線鏡射）。 */
(function(){
  var calm=matchMedia('(prefers-reduced-motion:reduce)');

  function clip(poly,mx,my,nx,ny,keep){        // 半平面裁切多邊形
    var out=[],n=poly.length,i,a,b,da,db,t;
    for(i=0;i<n;i++){
      a=poly[i];b=poly[(i+1)%n];
      da=((a[0]-mx)*nx+(a[1]-my)*ny)*keep;db=((b[0]-mx)*nx+(b[1]-my)*ny)*keep;
      if(da>=0)out.push(a);
      if((da>=0)!==(db>=0)){t=da/(da-db);out.push([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]);}
    }
    return out;
  }
  function css(poly){
    if(poly.length<3)return 'polygon(0 0,0 0,0 0)';
    return 'polygon('+poly.map(function(p){return p[0].toFixed(1)+'px '+p[1].toFixed(1)+'px';}).join(',')+')';
  }
  function el(cls,par){var e=document.createElement('div');e.className=cls;par.appendChild(e);return e;}

  document.querySelectorAll('.item').forEach(function(item){
    var label=item.querySelector('.label'),face=label.querySelector('.face'),stock=face.querySelector('.stock');
    var btn=item.querySelector('.peel'),txt=btn.querySelector('.peel-t'),name=item.querySelector('h3').textContent;
    var flap=el('flap',label);flap.setAttribute('aria-hidden','true');
    var fc=el('flap-c',flap),fin=el('flap-in',fc),sh=el('flap-sh',fin);
    var round=stock.classList.contains('round');
    if(round)fin.classList.add('round');
    if(stock.classList.contains('arched'))fin.classList.add('arched');
    var grab=el('grab',label);grab.setAttribute('aria-hidden','true');
    var cx=+label.dataset.cx,cy=+label.dataset.cy;
    var w=0,h=0,C=[0,0],P=[0,0],open=false,raf=0,drag=null;

    function measure(){
      w=label.clientWidth;h=face.offsetHeight||label.clientHeight;C=[w*cx,h*cy];
      grab.style.left=C[0]+'px';grab.style.top=C[1]+'px';
    }
    function rest(k){var d=(k||1)*(round?34:Math.max(46,Math.min(w,h)*.14));return [C[0]-d*1.05,C[1]-d*.92];}
    function off(){return [C[0]-w*2.3,C[1]-h*2.3];}      // 整張離開

    function draw(){
      var dx=P[0]-C[0],dy=P[1]-C[1],L=Math.hypot(dx,dy)||1,nx=dx/L,ny=dy/L;
      var mx=(P[0]+C[0])/2,my=(P[1]+C[1])/2;
      var rect=[[0,0],[w,0],[w,h],[0,h]];
      face.style.clipPath=css(clip(rect,mx,my,nx,ny,1));
      fc.style.clipPath=css(clip(rect,mx,my,nx,ny,-1));
      var q=2*(mx*nx+my*ny);
      fc.style.transform='matrix('+[1-2*nx*nx,-2*nx*ny,-2*nx*ny,1-2*ny*ny,q*nx,q*ny].map(function(v){return v.toFixed(5);}).join(',')+')';
      // 捲起來的明暗：從摺線往角落
      var vx=-nx,vy=-ny,a=Math.atan2(vx,-vy),G=Math.abs(w*Math.sin(a))+Math.abs(h*Math.cos(a));
      var s=(mx-w/2)*vx+(my-h/2)*vy+G/2,c=Math.min(90,L*.42);
      sh.style.background='linear-gradient('+a.toFixed(4)+'rad,rgb(21 36 94/.5) '+s.toFixed(1)+'px,rgb(21 36 94/.16) '+(s+c*.35).toFixed(1)+'px,rgb(255 255 255/.9) '+(s+c*.62).toFixed(1)+'px,rgb(21 36 94/.05) '+(s+c).toFixed(1)+'px,rgb(21 36 94/.14) '+(s+L/2+40).toFixed(1)+'px)';
      // 快撕完時整片淡出
      var far=2*Math.max(0-(C[0]*nx+C[1]*ny),w*nx-(C[0]*nx+C[1]*ny),h*ny-(C[0]*nx+C[1]*ny)),k=L/far;
      flap.style.opacity=k<.7?1:Math.max(0,1-(k-.7)/.3);
    }
    function tween(to,ms,done){
      cancelAnimationFrame(raf);
      if(calm.matches||!ms){P=to;draw();if(done)done();return;}
      var from=P.slice(),t0=performance.now();
      (function step(t){
        var u=Math.min(1,Math.max(0,(t-t0)/ms)),e=u<.5?2*u*u:1-Math.pow(-2*u+2,2)/2;
        P=[from[0]+(to[0]-from[0])*e,from[1]+(to[1]-from[1])*e];draw();
        if(u<1)raf=requestAnimationFrame(step);else if(done)done();
      })(t0);
    }
    function say(){
      btn.setAttribute('aria-expanded',String(open));
      txt.textContent=open?'把標籤貼回去':'撕開看'+name+'做法';
      label.classList.toggle('is-open',open);
    }
    function peel(ms){
      open=true;say();item.classList.add('is-moving');
      tween(off(),ms,function(){face.classList.add('gone');flap.classList.add('gone');item.classList.remove('is-moving');});
    }
    function stick(ms){
      if(open){P=off();}
      open=false;say();face.classList.remove('gone');flap.classList.remove('gone');item.classList.add('is-moving');
      tween(rest(),ms,function(){item.classList.remove('is-moving');});
    }

    btn.addEventListener('click',function(){open?stick(620):peel(760);});

    // 從目錄點「看做法」過來：捲到定位就自己撕開
    document.querySelectorAll('a.more[href="#'+item.id+'"]').forEach(function(a){
      a.addEventListener('click',function(){
        if(open)return;
        var last=-1,n=0;
        (function wait(){
          var y=Math.round(label.getBoundingClientRect().top);
          if(open)return;
          if((y===last&&y<innerHeight&&y>-h)||++n>40){peel(760);return;}
          last=y;setTimeout(wait,n<3?160:90);
        })();
      });
    });

    grab.addEventListener('pointerenter',function(e){if(!drag&&!open&&e.pointerType==='mouse')tween(rest(1.45),160);});
    grab.addEventListener('pointerleave',function(){if(!drag&&!open)tween(rest(),200);});
    grab.addEventListener('pointerdown',function(e){
      if(e.button)return;
      e.preventDefault();cancelAnimationFrame(raf);grab.setPointerCapture(e.pointerId);
      drag={x:e.clientX,y:e.clientY,p:P.slice(),moved:0,far:e.pointerType==='mouse'?.42:.3};item.classList.add('is-moving');
    });
    grab.addEventListener('pointermove',function(e){
      if(!drag)return;
      var dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag.moved=Math.max(drag.moved,Math.hypot(dx,dy));
      P=[Math.min(C[0]-10,drag.p[0]+dx),Math.min(C[1]-10,drag.p[1]+dy)];draw();
    });
    function up(e){
      if(!drag)return;var d=drag;drag=null;
      if(e.type==='pointercancel'){stick(260);return;}
      var pulled=Math.hypot(P[0]-C[0],P[1]-C[1])/Math.hypot(w,h);
      if(d.moved<6||pulled>d.far)peel(d.moved<6?760:480);else stick(300);
    }
    grab.addEventListener('pointerup',up);
    grab.addEventListener('pointercancel',up);

    function fit(){measure();if(!w||drag)return;cancelAnimationFrame(raf);P=open?off():rest();draw();item.classList.remove('is-moving');}
    fit();
    if('ResizeObserver' in window)new ResizeObserver(fit).observe(label);else addEventListener('resize',fit);
    if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fit);
  });
})();

/* 一年：把現在這一格印成一枚標籤。照台灣的日期，分上、中、下旬；清明是 4 月 4 日或 5 日，照年份算。 */
(function(){
  var li=document.querySelectorAll('.strip li');if(li.length!==6)return;
  var t=new Date(Date.now()+288e5),yy=t.getUTCFullYear()%100,m=t.getUTCMonth()+1,d=t.getUTCDate();
  var x=d<11?0:d<21?1:2,qm=Math.floor(yy*.2422+4.81)-Math.floor(yy/4);
  var i=m===1||m===12&&x===2?0            // 12月下旬到1月：開花
    :m===3&&x===2||m===4&&d<qm?1          // 3月下旬到清明前
    :m===4?(x<2?2:3)                      // 清明後，4月下旬是最後一批黃的
    :m===5?4:5;                           // 5月產季結束，其他月份在罐子裡
  var p=document.createElement('p');p.className='now';p.innerHTML='<span>現在是</span><b>'+m+'月'+'上中下'.charAt(x)+'旬</b>';
  li[i].className='is-now';li[i].setAttribute('aria-current','date');
  var box=li[i].querySelector('div');box.insertBefore(p,box.firstChild);
})();
