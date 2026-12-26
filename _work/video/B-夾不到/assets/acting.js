/* 演出：轉盤、筷子、鏡頭的關鍵格，單位是格（30 格 = 1 秒）。改戲只改這個檔。 */
(function(){
const E=ENG,{W,H,FPS,D2R,clamp,lerp,track,spring,sampler,jit,proj}=E;
const ITEMS=['cuimei','zisumei','mimei','meijing','meijiang','meicu','zisumeizhi','meizifen','lvcha','wulong','fengli','tianju','qmei','huayingzi','jiangpian','lianwu','baixiang','hat'];
const HEI=[362,358,366,318,520,520,520,298,252,284,288,299,286,300,490,440,470,207];
const LEN=1230, STEP=20*D2R;
/* ---- 每一段從第幾格開始。改長短只改這裡，段內的關鍵格都是相對值（index.html 的字幕秒數也要跟著改） ---- */
const S={脆梅:0,紫蘇梅:64,蜜梅:108,梅精:133,梅漿:158,梅醋:182,紫蘇梅汁:205,七罐:236,薑片:302,蓮霧:324,百香:355,全桌:383,斗笠:430,電話:472};
const seq=parts=>{const o=[]; for(const [n,ks] of Object.entries(parts)) for(const k of ks) o.push([S[n]+k[0],k[1],k[2]]); return track(o);};
/* ---- 轉盤位置：數字是第幾樣在正前方（0 = 脆梅）。它也是演員：筷子一合它就跑，跑完又裝沒事 ---- */
const wheel=seq({
  脆梅:[[0,0],[26.4,0],[31.4,.56,'power3.out'],[34,.57,'none'],[39,0,'power2.in'],[62,0]],
  紫蘇梅:[[6,1,'back.out(1.3)'],[21,1],[25,.87,'power3.out'],[29,.87],[32.5,.73,'power3.out'],[37,.73],[39,.68,'power3.out'],[43,.68]],
  蜜梅:[[7,2,'back.out(1.1)'],[12,2],[15.5,1.62,'power3.out'],[17,1.62],[20.5,2.38,'power3.inOut'],[22.5,2.38]],
  梅精:[[6,3,'back.out(1.4)'],[23,3]],
  梅漿:[[6,4,'back.out(1.5)'],[11,4],[15,4.34,'power3.out'],[22,4.36]],
  梅醋:[[6,5,'back.out(1.5)'],[21,5]],
  紫蘇梅汁:[[6,6,'back.out(1.5)'],[29,6]],
  七罐:[[5,7,'sine.in'],[41,13,'none'],[65,13]],
  薑片:[[7,14,'back.out(1.4)'],[21,14]],
  蓮霧:[[7,15,'back.out(1.4)'],[30,15]],
  百香:[[7,16,'back.out(1.4)']],
  全桌:[[9,16],[37,17,'sine.inOut']]});
/* ---- 筷子：x y 是兩支筷尖中點，gap 是張開多少（負的 = 交叉），ang 是筷身方向（90 = 直立，小於 90 筷身往右倒） ---- */
const sx=seq({
  脆梅:[[0,530],[10,528],[12.5,512],[20,504],[23.4,520],[26.4,508],[29.4,506],[35.6,506],[39,644,'power2.in'],[41,668,'power2.out'],[43.5,636],[45,646],[49,622],[54.5,622],[60,566],[64,504,'power3.in']],
  紫蘇梅:[[1,506],[4.5,370,'power1.in'],[6.5,346,'power2.out'],[9,372],[11,366],[17,374],[20,418,'power2.out'],[27,418],[30,462,'power2.out'],[36,462],[37.5,476,'power2.out'],[39.5,468],[41.5,506],[44.6,616,'power3.in']],
  蜜梅:[[2.5,616],[5.5,370,'power1.in'],[7.5,346,'power2.out'],[9,370],[12,492,'power2.inOut'],[14,490,'power3.in'],[16.5,498],[19,488,'power3.in'],[21.5,498],[24,490,'power3.in']],
  梅精:[[2,496],[8,612,'power2.inOut'],[20,612],[22.5,622],[25,600,'power4.in']],
  梅漿:[[1,600],[5,618],[9.5,520,'power2.inOut'],[13,442,'power4.in'],[24,452]],
  梅醋:[[2,458],[8,482],[13,496],[17,512,'sine.out'],[23,448,'power2.inOut']],
  紫蘇梅汁:[[3,440],[25.6,440],[28,452,'power3.out'],[31,462]],
  七罐:[[3,504],[41,504],[46,504],[53,504],[62,494]],
  薑片:[[7,500]]});
const sy=seq({
  脆梅:[[0,440],[10,458],[12,416,'power3.out'],[14.5,400],[20,406],[23,456,'sine.inOut'],[26.4,372,'sine.out'],[29.4,646,'power3.in'],[35.6,642],[39,634],[45,642],[49,624],[54.5,624],[60,512,'power2.out'],[64,644,'power3.in']],
  紫蘇梅:[[9,642],[14,626],[17,644],[18.5,612],[20,644,'power2.in'],[27,644],[28.5,612],[30,644,'power2.in'],[36,644],[37,630],[38.5,644],[41.5,494,'power2.out'],[44.6,648,'power3.in']],
  蜜梅:[[7,644],[11,450,'power2.out'],[14,670,'power3.in'],[16.5,490,'power2.out'],[19,670,'power3.in'],[21.5,490,'power2.out'],[24,670,'power3.in']],
  梅精:[[2,640],[5,540,'sine.out'],[8,618],[9.5,676,'power2.in'],[11,622,'sine.out'],[12.5,676,'power2.in'],[14,622,'sine.out'],[15.5,676,'power2.in'],[17,640,'sine.out'],[20,636],[22.5,560,'power2.out'],[25,690,'power4.in']],
  梅漿:[[1,690],[5,430,'power2.out'],[9.5,340,'sine.out'],[13,604,'power4.in'],[16,588],[19,560],[24,486,'sine.inOut']],
  梅醋:[[7,452],[11,436],[12.5,424],[14,372,'power2.out'],[18,404],[23,340]],
  紫蘇梅汁:[[1,330],[6.5,566,'sine.inOut'],[8.5,568],[13.6,488,'sine.inOut'],[22,488],[25.4,464],[28,410,'power3.out'],[31,424]],
  七罐:[[3,560],[41,560],[46,470,'power2.out'],[53,470],[62,650,'sine.inOut']],
  薑片:[[7,640]]});
const gap=seq({
  脆梅:[[0,206],[10,197],[12,0,'power4.in'],[14.6,0],[16.2,86,'power2.out'],[17.6,0,'power3.in'],[19.2,72,'power2.out'],[20.6,0,'power3.in'],[22,0],[26.4,312,'power2.out'],[29.4,0,'power4.in'],[31.2,46,'power2.out'],[32.8,0,'power2.in'],[34,12],[35.4,0],[39,0],[41,36],[43,0],[54.5,0],[60,310,'power2.out'],[64,0,'power4.in']],
  紫蘇梅:[[2,30,'power2.out'],[4,0,'power2.in'],[36,0],[41.5,290,'power2.out'],[44.6,0,'power4.in']],
  蜜梅:[[2.5,30,'power2.out'],[4.5,0,'power2.in'],[24,0]],
  梅精:[[2,110,'power2.out'],[8,0],[19,0],[22.5,240,'power2.out'],[25,0,'power4.in']],
  梅漿:[[1.5,34,'power2.out'],[5,190],[9.5,320],[13,-196,'power4.in'],[14.6,-150,'power2.out'],[16.5,-190],[24,-190]],
  梅醋:[[10,-206],[12.4,-250,'power2.in'],[14.4,350,'power3.out'],[17.5,210],[20,250],[23,160]],
  紫蘇梅汁:[[5,150],[7.6,46,'power2.in'],[25.4,38],[26.4,0,'power3.in'],[28.2,54,'power2.out'],[30.4,0,'power2.in']],
  七罐:[[3,64],[41,64],[46,-110,'back.out(2)'],[53,-110],[62,56,'sine.inOut']],
  薑片:[[7,30]]});
const ang=seq({
  脆梅:[[0,77],[10,75],[12,81,'power3.out'],[20,79],[23.2,68],[26.4,81],[29.4,75,'power3.in'],[35.6,75],[40,97,'power2.out'],[44,90],[46,92],[50,55],[54.5,55],[60,74],[64,68,'power3.in']],
  紫蘇梅:[[1,68],[5.5,53,'power2.out'],[10,60],[11,60],[17,92],[21,96],[36,96],[37.5,100],[41.5,82],[44.6,99,'power3.in']],
  蜜梅:[[2.5,99],[6.5,60,'power2.out'],[9,70],[11,85],[14,87,'power3.in'],[19,80],[24,88]],
  梅精:[[4,78],[8,100],[20,100],[22.5,84],[25,72,'power4.in']],
  梅漿:[[1,72],[9.5,78],[13,84,'power4.in'],[24,86]],
  梅醋:[[12,86],[15,80,'power2.out'],[23,76]],
  紫蘇梅汁:[[25.4,76],[28,84,'power3.out']],
  七罐:[[3,82],[41,82],[46,90],[53,90],[62,82]],
  薑片:[[7,66]]});
/* 夾太大力，兩支筷子交叉打結：1 = 打結，尾端張得很開 */
const knot=seq({脆梅:[[0,0]],梅漿:[[9.5,0],[13,1,'power4.in'],[24,1]],梅醋:[[12.2,1],[14.2,0,'power2.out']]});
/* 想掙開：先試一下，停，再用力抖 */
const yank=f=>{ const a=f-S.梅漿; let e=0; if(a>=16&&a<22) e=Math.sin((a-16)/6*Math.PI)*.6; const b=f-S.梅醋; if(b>=2&&b<13) e=clamp((b-2)/8,0,1)*1.15; return e; };
/* 第 0 格就夾在半空中的脆梅：抬多高、斜幾度、離鏡頭近一點（放大倍率）、落地壓扁 */
const heldY=seq({脆梅:[[0,176],[9.9,160,'sine.in'],[15,0,'power1.in'],[18.1,30,'power2.out'],[21.1,0,'power2.in'],[22.3,7,'power2.out'],[23.5,0,'power2.in']]});
const heldR=seq({脆梅:[[0,11],[4,14],[7,14.5],[9.9,20,'power1.in'],[15,-5,'power1.inOut'],[18.1,3],[21.1,-1.6],[23.5,0]]});
const heldX=seq({脆梅:[[0,26],[9.9,24],[15,0,'sine.in']]});
const heldS=seq({脆梅:[[0,1.2],[9.9,1.2],[15,1,'sine.in']]});
const squash=seq({脆梅:[[0,0],[14.9,0],[15.9,1,'power2.out'],[17.9,-.35],[21.1,0],[21.9,.35],[23.5,0]]});
/* 敲罐蓋：兩支輪流，值 = 往上抬多少 px。七個一模一樣的蓋子剛好是七個音 */
const HIT=[0,1,2,3,4,5,6].map(i=>S.七罐+5+i*6), LID=[298,252,284,288,299,286,300], H0=S.七罐, H1=S.七罐+46;
const lift=(f,who)=>{ if(f<H0||f>H1) return 0; const mine=HIT.filter((_,i)=>i%2===who); let best=170; for(const h of mine){const d=Math.abs(f-h); best=Math.min(best,d*40-d*d*2.8);} const fade=clamp((f-H0)/3,0,1)*clamp((H1-f)/4,0,1); return Math.max(0,best)*fade; };
const hitY=(f,c)=>{ let i=0; for(let k=0;k<7;k++) if(f>=HIT[k]-3) i=k; const P=itemPos(7+i,wheel(HIT[i]),c); return P.y-LID[i]*P.s*boost(c,7+i)+12; };
/* 筷子手動彎曲、紙袋傾斜（拔河） */
const bendM=seq({脆梅:[[0,0]],薑片:[[11,0],[21,12]],蓮霧:[[8,30],[14,80,'power2.out'],[18,88],[27,152,'power2.out'],[31,182]],百香:[[3,-120],[8,-40]]});
const bagT=seq({脆梅:[[0,0]],薑片:[[7,0],[12,5],[18,0]],蓮霧:[[7,0],[14,9,'power2.out'],[18,6.5,'sine.inOut'],[27,16,'power2.out'],[31,17.5]],百香:[[2,-14,'power2.out'],[8,0]]});
/* 筷身壓在蓮霧盒上，整疊跟著快被推倒，筷子一走又彈回來 */
const lean=seq({脆梅:[[0,0]],蓮霧:[[8,0],[14,3.2,'power2.out'],[18,3],[27,8,'power2.out'],[31,9.5]],百香:[[2.6,-7,'power2.out'],[5.4,4.5],[8,-2],[10,0]]});
/* 罐子躲開以後裝沒事，再左右晃兩下，存心的。梅醋看筷子打結也晃一下 */
const tease=seq({脆梅:[[0,0],[47,0],[49,-5.5,'power2.out'],[51.5,5,'sine.inOut'],[54,-3,'sine.inOut'],[56,0]]});
const smug=seq({脆梅:[[0,0]],梅醋:[[7,0],[9,-3.6,'power2.out'],[11.4,3.4,'sine.inOut'],[14,0]]});
const flinch=seq({脆梅:[[0,0]],紫蘇梅:[[37.5,0],[39,6,'power2.out'],[42,0]]});
/* 紫蘇梅汁：真的夾起來了，然後慢慢、慢慢滑回去 */
const bottle=seq({脆梅:[[0,0]],紫蘇梅汁:[[8.4,0],[13.6,82,'sine.inOut'],[15.4,82],[25,0,'power1.in'],[26,7,'power2.out'],[27,0,'power2.in']]});
/* 鏡頭：0 近景，1 全桌 */
const wide=seq({脆梅:[[0,0]],全桌:[[0,0],[12,1,'power3.inOut']],斗笠:[[1,1],[13,0,'power3.inOut']]});
/* 夾起來那一下鏡頭慢慢湊過去，滑掉就彈回來；敲七罐時稍微退後 */
const push=seq({脆梅:[[0,0]],紫蘇梅汁:[[4,0],[14,1,'sine.inOut'],[25,1],[28.6,0,'power3.out']]}), ZX=440, ZY=884, ZK=.18;
const back=seq({脆梅:[[0,0]],七罐:[[0,0],[9,1,'sine.inOut'],[55,1],[64,0,'sine.inOut']]});
const CL={F:2600,d:3.6,h:.555,cx:504,yc:350}, WD={F:1130,d:3.6,h:2.3,cx:490,yc:-132}, CR={F:2600,d:3.6,h:.555,cx:600,yc:535};   // 近景、全桌、掀斗笠
/* 斗笠和電話 */
const M=S.斗笠,PH=S.電話,FLIP=M+25;
const hatL=seq({脆梅:[[0,0]],斗笠:[[18.6,0],[22.6,9,'sine.inOut'],[24,6.5],[25,12,'power2.in']]});   // 被筷子撬起一邊，卡半拍
const hatA=seq({斗笠:[[0,12],[25,12],[27.5,20,'power2.in'],[47,540,'none']]}), hatX=seq({斗笠:[[0,25],[25,25],[27.5,60,'power2.in'],[45,980,'power1.out']]}), hatY=seq({斗笠:[[0,-33],[25,-33],[27.5,-110,'power2.in'],[37,-600,'power2.out'],[49,-330,'power2.in']]});
const pop=seq({斗笠:[[0,.5],[25,.5],[28.5,1.12,'power2.out'],[32,.95],[35.5,1.02],[39,1]]});
const flood=seq({脆梅:[[0,0]],電話:[[0,0],[9,1,'back.out(1.25)']]});
const hsL=seq({脆梅:[[0,0]],電話:[[-2,0],[9,1,'back.out(1.35)']]});      // 話筒被提起來
const crane=track([[0,0],[PH-2,0],[PH+12,560,'power2.inOut']]);        // 話筒往上提，鏡頭跟著抬，桌面沉到畫面外
const at=(n,k)=>S[n]+k;
const CLACK=[[12,.35],[15,1.2],[29.4,1],[37.6,.5],[64,1],[at('紫蘇梅',3.5),.5],[at('紫蘇梅',44.6),1],[at('蜜梅',4.5),.5],[at('蜜梅',14),.7],[at('蜜梅',19),.7],[at('蜜梅',24),.8],[at('梅精',25),1],[at('梅漿',13),1.2],[at('梅醋',12.6),.8],[at('紫蘇梅汁',25),.6],[at('紫蘇梅汁',26.4),.6],[at('全桌',11.5),.5],[FLIP+2,.8]];
const shake=f=>{let x=0,y=0; for(const[k,a]of CLACK) if(f>=k&&f<k+12){const q=(f-k),e=Math.exp(-q/2.4)*a; x+=Math.cos(q*2.6)*4*e; y+=Math.cos(q*2.1)*8*e;} return [x,y];};

/* ---- 預先算慣性：轉盤加速度讓商品搖，筷尖加速度讓筷身彎 ---- */
const HZ=240,NF=604,n=NF/FPS*HZ|0,acc=new Float32Array(n),tipA=new Float32Array(n);
const f2=i=>i/HZ*FPS, sm=(fn,f)=>(fn(f-.35)+fn(f)*2+fn(f+.35))/4;
for(let i=0;i<n;i++){const f=f2(i),h=.5; acc[i]=(sm(wheel,f+h)-2*sm(wheel,f)+sm(wheel,f-h))/(h*h); const a=ang(f)*D2R,q=g=>sm(sx,g)*Math.sin(a)+sm(sy,g)*Math.cos(a); tipA[i]=(q(f+h)-2*q(f)+q(f-h))/(h*h);}
const lim=(a,m)=>{const o=new Float32Array(a.length);for(let i=0;i<a.length;i++)o[i]=clamp(a[i],-m,m);return o;};
const rock=[spring(lim(acc,.12),HZ,4.6,.16),spring(lim(acc,.12),HZ,3.4,.14)].map(a=>sampler(a,HZ)); // 罐子、瓶袋盒
const flex=sampler(spring(lim(tipA,34),HZ,6.4,.20),HZ);
let SP={};

const during=(f,n,a,b)=>f>=S[n]+a&&f<=S[n]+b;
function pose(f,c){
  let x=sx(f),y=sy(f),g=gap(f),a=ang(f);
  if(f<10.5){ const m=.7+f/4.5; x+=jit(f,1)*1.6*m; y+=jit(f,5)*1.4*m; g+=jit(f,2)*2; }   // 快夾不住了，手在抖
  { const e=yank(f); if(e>0){ x+=Math.sin(f*2.05)*15*e; y+=Math.sin(f*1.55+1)*8*e; a+=Math.sin(f*2.05+.6)*4.6*e; g+=Math.sin(f*2.05+1.7)*30*e; } }
  if(during(f,'蜜梅',7,13)){ x+=jit(f,1)*8; y+=jit(f,5)*6; }                      // 氣到發抖
  if(during(f,'紫蘇梅汁',9,25.5)){ const m=clamp((f-S.紫蘇梅汁-9)/4,0,1); x+=jit(f,1)*2.4*m; y+=jit(f,5)*1.8*m; }
  const l=[lift(f,0),lift(f,1)];
  if(f>=H0&&f<=H1){ const m=clamp((f-H0)/4,0,1)*clamp((H1-f)/5,0,1); y=lerp(y,hitY(f,c||camera(f)),m); }
  return {x,y,g,a,l,n:knot(f),b:flex(f)*20+bendM(f)+(during(f,'蜜梅',7,13)?jit(f,4)*12:0)};
}
function tips(p,k=1){
  const a=p.a*D2R,d=[Math.cos(a),-Math.sin(a)],n=[Math.sin(a),Math.cos(a)],G=(30+p.g)*k,lev=G/2*Math.cos(a)/Math.sin(a)*.85,gb=(84+Math.abs(p.g)*.24)*k,o=[];
  for(const s of[-1,1]){const W2=gb+(p.n||0)*430*k,lf=p.l[s<0?0:1],tx=p.x+n[0]*G/2*s+d[0]*(lev*s+lf),ty=p.y+n[1]*G/2*s+d[1]*(lev*s+lf); o.push([tx,ty,p.x+d[0]*LEN*k+n[0]*W2/2*s+d[0]*lf*.35,p.y+d[1]*LEN*k+n[1]*W2/2*s+d[1]*lf*.35]);}
  return o;
}
const itemPos=(i,u,c)=>{let th=(i-u)*STEP; th=((th+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI; const p=proj(c,Math.sin(th),0,-Math.cos(th)); return {th,x:p[0],y:p[1],s:p[2]/1000,z:-Math.cos(th)};};
function camera(f){const w=wide(f)+back(f)*.15,c={},N=f>S.全桌+20?CR:CL; for(const k in CL) c[k]=k==='F'?Math.exp(lerp(Math.log(N.F),Math.log(WD.F),w)):lerp(N[k],WD[k],w); { const yf=q=>q.yc+q.h*q.F/(q.d-1); c.yc=lerp(yf(N),yf(WD),w)-c.h*c.F/(c.d-1)+crane(f); } const s=shake(f),z=1+ZK*push(f); if(z>1){ c.F*=z; c.cx=ZX+(c.cx-ZX)*z; c.yc=ZY+(c.yc-ZY)*z; } c.z=z; c.cx+=s[0]; c.yc+=s[1]; c.w=w; c.sh=s; return c;}

function placed(g,P,tilt,w,fn){ // 以底邊的一角當支點搖晃，不會陷進檯面
  const pv=(tilt>0?1:-1)*w*.40; g.save(); g.translate(P.x+pv,P.y); g.rotate(tilt*D2R); g.translate(-pv,0); fn(); g.restore(); }
function tiltOf(i,f,P){ const tall=(i>=4&&i<=6)||i>=14; let t=(tall?rock[1](f)*34:rock[0](f)*30)*Math.cos(P.th); t=clamp(t,-9,9); if(i===14) t+=bagT(f); if(i===0) t+=tease(f); if(i===1) t+=flinch(f); if(i===5) t+=smug(f); if(i===15) t+=lean(f); return i===17?t*.3+hatL(f):t; }
const boost=(c,i)=>1+(i===14?-.20:i>=15&&i<17||i>=4&&i<=6?-.06:.10)*c.w;   // 全桌時高的收小一點，後面的才不會被擋光
function drawItem(g,i,f,u,c,layer){
  const P=itemPos(i,u,c),k=P.s*boost(c,i); if(P.x<-420||P.x>W+420) return; const s=SP[ITEMS[i]]; const PAD=E.PAD;
  let scale=HEI[i]/s.h*k, t=tiltOf(i,f,P);
  if(i===17){ if(layer) return; scale=430/790*k; }
  const w=s.w*scale,h=s.h*scale;
  const up=i===0?heldY(f):0;
  if(layer==='shadow'){ g.save(); g.translate(P.x+up*.55,P.y); g.globalAlpha=.30*(1-up/300); g.transform(1,0,-.62,.16,0,0); g.drawImage(s.sh,-w/2-PAD*scale,-h-PAD*scale,w+2*PAD*scale,h+2*PAD*scale); g.restore();
    g.save(); g.globalAlpha=.5*(1-up/260); g.translate(P.x+6*k,P.y-7*k); g.scale(1,.13); const r=w*.56,q=g.createRadialGradient(0,0,r*.35,0,0,r); q.addColorStop(0,'rgba(60,22,4,.95)'); q.addColorStop(1,'rgba(60,22,4,0)'); g.fillStyle=q; g.beginPath(); g.arc(0,0,r,0,7); g.fill(); g.restore(); return; }
  if(layer==='refl'){ if(up>40) return; g.save(); g.globalAlpha=.8*(1-up/40); g.drawImage(s.rf,P.x-w/2-PAD*scale,P.y-6*k,w+2*PAD*scale,s.rh*scale); g.restore(); return; }
  const bl=c.w>.5?0:clamp((1-P.s-.10)/.34,0,1)*(1-c.w*2)*5.2; let bi=0; for(let j=0;j<E.BL.length;j++) if(Math.abs(E.BL[j]-bl)<Math.abs(E.BL[bi]-bl)) bi=j;
  const im=s.b[bi];
  if(i===0&&f<23.5){ // 以罐蓋（筷子夾的地方）當支點歪著，掉下去再彈一下
    const S0=heldS(f),gh=h*.86,sq=squash(f)*.055,R=heldR(f)*D2R; g.save(); g.translate(P.x+heldX(f),P.y-up-gh); g.rotate(R); g.scale(S0*(1+sq*.7),S0*(1-sq)); g.translate(0,gh); g.drawImage(im,-w/2-PAD*scale,-h-PAD*scale,w+2*PAD*scale,h+2*PAD*scale); g.restore(); return; }
  if(i===6&&bottle(f)>0){ // 瓶子和紙盒分開畫
    const dy=bottle(f),sx0=s.w*.475+PAD; g.save(); g.translate(P.x,P.y); g.drawImage(SP.zhiBox,-w/2-PAD*scale,-h-PAD*scale,w+2*PAD*scale,h+2*PAD*scale); g.drawImage(SP.zhiBot,-w/2-PAD*scale,-h-PAD*scale-dy,w+2*PAD*scale,h+2*PAD*scale); g.restore(); return; }
  let sq=1; for(let q=0;q<7;q++) if(i===7+q){const d=f-HIT[q]; if(d>=0&&d<9) sq=1-.075*Math.exp(-d/2)*Math.cos(d*1.5);}
  placed(g,P,t,w,()=>g.drawImage(im,-w/2-PAD*scale,-(h+PAD*scale)*sq,w+2*PAD*scale,(h+2*PAD*scale)*sq));
  if(i===14){ const G=SP.ginger,gw=G.w*k,gh=G.h*k,gx=P.x+w*.02,gy=P.y+17*k; g.save(); g.globalAlpha=.55; g.translate(gx+gw*.5,gy-4*k); g.scale(1,.17); const q=g.createRadialGradient(0,0,gw*.25,0,0,gw*.62); q.addColorStop(0,'rgba(60,22,4,.95)'); q.addColorStop(1,'rgba(60,22,4,0)'); g.fillStyle=q; g.beginPath(); g.arc(0,0,gw*.62,0,7); g.fill(); g.restore(); g.drawImage(G.b[bi],gx-PAD*k,gy-gh-PAD*k,gw+2*PAD*k,gh+2*PAD*k); }
}
function loop(f,u,c){ // 提繩圈裡的位置
  const P=itemPos(14,u,c),k=P.s*boost(c,14),t=tiltOf(14,f,P)*D2R,h=490*k,w=300*k,pv=(t>0?1:-1)*w*.40, lx=-.03*w-pv, ly=-.42*h; return [P.x+pv+lx*Math.cos(t)-ly*Math.sin(t),P.y+lx*Math.sin(t)+ly*Math.cos(t)]; }
function rope(g,f,u,c){ const P=itemPos(14,u,c),k=P.s*boost(c,14),s=SP.rope,h=490*k,w=s.w*h/s.h,PAD=E.PAD,q=h/s.h; placed(g,P,tiltOf(14,f,P),w,()=>g.drawImage(s.b[0],-w/2-PAD*q,-h-PAD*q,w+2*PAD*q,h+2*PAD*q)); }

/* 電話線：捲線 */
function cord(g,x0,y0,x1,y1,x2,y2,x3,y3,r,n){
  const pt=s=>{const a=1-s;return [a*a*a*x0+3*a*a*s*x1+3*a*s*s*x2+s*s*s*x3,a*a*a*y0+3*a*a*s*y1+3*a*s*s*y2+s*s*s*y3];};
  const A=[0]; for(let i=1;i<=80;i++){const p=pt(i/80),q=pt((i-1)/80); A.push(A[i-1]+Math.hypot(p[0]-q[0],p[1]-q[1]));}   // 照弧長走，捲線的圈才會一樣密
  const even=v=>{const L=v*A[80]; let j=1; while(j<80&&A[j]<L) j++; return (j-1+(L-A[j-1])/((A[j]-A[j-1])||1))/80;};
  g.beginPath(); const N=n*14; for(let i=0;i<=N;i++){const e=i/N,s=clamp(even(e),0,1),p=pt(s),q=pt(Math.min(1,s+.002)),p0=pt(Math.max(0,s-.002)),l=Math.hypot(q[0]-p0[0],q[1]-p0[1])||1,tx=(q[0]-p0[0])/l,ty=(q[1]-p0[1])/l,a=e*n*E.TAU,m=Math.min(1,e*14,(1-e)*14)*r; const X=p[0]-ty*Math.cos(a)*m+tx*Math.sin(a)*m*.55,Y=p[1]+tx*Math.cos(a)*m+ty*Math.sin(a)*m*.55; i?g.lineTo(X,Y):g.moveTo(X,Y);}
  g.lineJoin='round'; g.lineWidth=r*.62; g.strokeStyle='#120d0b'; g.stroke(); g.lineWidth=r*.16; g.strokeStyle='rgba(255,226,180,.42)'; g.translate(-r*.08,-r*.10); g.stroke(); g.translate(r*.08,r*.10);
}
const FN={x:616,y:728,r:-9,s:.735};     // 片尾話筒的位置
function handsetPose(f,P){ const L=hsL(f),pk=pop(f),x0=P.x-6,y0=P.y-262*pk,q=clamp((f-PH-12)/200,0,1); const t=(f-PH-10)/FPS, sway=f>PH+10?Math.sin(t*3.6)*Math.exp(-t*.55)*4.2+Math.sin(t*1.9)*.7*clamp(t,0,1):0;
  return {x:lerp(x0,FN.x,L),y:lerp(y0,FN.y,L)-Math.sin(clamp(L,0,1)*Math.PI)*60,r:lerp(0,FN.r,L)+sway,s:lerp(.449*pk,FN.s,L)}; }
function drawPhone(g,f,u,c){
  const P=itemPos(17,u,c),k=P.s*boost(c,17); const s=SP.phone,pk=pop(f),kk=360/638*k,w=s.w*kk*(2-pk)*.5+s.w*kk*.5,h=s.h*kk*pk,PAD=E.PAD;
  g.save(); g.globalAlpha=.5; g.translate(P.x+10,P.y-10); g.scale(1,.15); const q=g.createRadialGradient(0,0,60,0,0,215); q.addColorStop(0,'rgba(40,14,4,.95)'); q.addColorStop(1,'rgba(40,14,4,0)'); g.fillStyle=q; g.beginPath(); g.arc(0,0,215,0,7); g.fill(); g.restore();
  g.drawImage(s.b[0],P.x-w/2-PAD*kk,P.y-h-PAD*kk+6,w+2*PAD*kk,h+2*PAD*kk);
  return P;
}
function floodDraw(g,f){ const L=flood(f); if(L<=0) return; const y=lerp(H+140,856,L),bow=lerp(150,26,clamp(L,0,1));
  g.save(); g.shadowColor='rgba(60,10,0,.45)'; g.shadowBlur=34; g.shadowOffsetY=-8; g.beginPath(); g.moveTo(-60,y+bow*.8); g.quadraticCurveTo(300,y-bow,W*.62,y+bow*.12); g.quadraticCurveTo(W*.86,y+bow*.9,W+60,y+bow*.1); g.lineTo(W+60,H+60); g.lineTo(-60,H+60); g.closePath(); const q=g.createLinearGradient(0,y,0,H); q.addColorStop(0,'#86173a'); q.addColorStop(.3,E.COL.wine); q.addColorStop(1,'#4f0920'); g.fillStyle=q; g.fill(); g.restore();
  g.lineWidth=4; g.strokeStyle='rgba(255,196,160,.38)'; g.beginPath(); g.moveTo(-60,y+bow*.8); g.quadraticCurveTo(300,y-bow,W*.62,y+bow*.12); g.quadraticCurveTo(W*.86,y+bow*.9,W+60,y+bow*.1); g.stroke(); }
/* 梅子圖：460 見方，果子直徑 300、圓心在 (230,274)，兩顆帶蒂帶葉 */
function plum(g,k,x,y,R,rot){ const s=SP[k],q=R/150,P=E.PAD; g.save(); g.translate(x,y); g.rotate(rot); g.drawImage(s.b[0],(-230-P)*q,(-274-P)*q,(s.w+2*P)*q,(s.h+2*P)*q); g.restore(); }
function blob(g,x,y,R,a){ g.save(); g.globalAlpha=a; g.translate(x,y); g.scale(1,.24); const q=g.createRadialGradient(0,0,R*.25,0,0,R*1.25); q.addColorStop(0,'rgba(24,0,8,.95)'); q.addColorStop(1,'rgba(24,0,8,0)'); g.fillStyle=q; g.beginPath(); g.arc(0,0,R*1.25,0,7); g.fill(); g.restore(); }
/* 片尾滾進來的三顆，在平台按鈕區裡，只當裝飾 */
const PL=[['plum4',250,1520,84,-1,PH+10,-.12],['plum1',420,1590,78,-1,PH+13,.7],['plum2',800,1545,80,1,PH+12,.16]];
function plums(g,f){ for(const[k,x,y,R,d,t0,r0]of PL){ if(f<t0) continue; const q=clamp((f-t0)/26,0,1),e=1-Math.pow(1-q,3),X=x+d*(1-e)*820; blob(g,X+R*.2,y+R*.92,R,.6); plum(g,k,X,y,R,r0-d*(1-e)*820/R*(k==='plum1'?1:.42)); } }
/* 桌布上放著的梅子：筷子夾空、罐子落地，它們會被震得跳起來；敲七罐時一人一拍 */
const TP=[['plum4',-.158,-2.355,.072,-.16],['plum1',-.058,-2.43,.063,.9],['plum2',.138,-2.38,.067,.14],['plum2',.84,-1.70,.085,.4],['plum3',-.72,-1.74,.085,-.5],['plum3',.62,-2.10,.09,.25],['plum1',-.47,-2.02,.085,.6],['plum4',.62,-1.93,.09,-.4],['plum3',.53,-2.25,.085,.2]];
function tablePlums(g,f,c){ TP.forEach(([k,x,z,r,rot],i)=>{ const p=proj(c,x,0,z); if(c.d+z<.4||p[1]>H+300) return; const R=r*p[2]/2; let hop=0,tw=0;
  for(const[q,a]of CLACK){const d=f-q-1-(i%3)*.7; if(d>=0&&d<10){const h=Math.sin(d/10*Math.PI)*46*a; if(h>hop){hop=h; tw=Math.sin(d/10*Math.PI*2)*.22*a*(i%2?1:-1);} }}
  for(let j=0;j<7;j++) if(j%3===i%3){const d=f-HIT[j]; if(d>=0&&d<8){hop=Math.max(hop,Math.sin(d/8*Math.PI)*30); tw=Math.sin(d/8*Math.PI*2)*.14*(i%2?1:-1);}}
  hop*=p[2]/2000; blob(g,p[0]+R*.22,p[1]+R*.05,R*(1-hop/300),.62*(1-hop/160)); plum(g,k,p[0],p[1]-R*.9-hop,R,rot+tw); }); }

function sticksAt(f,u,c){ // 回傳兩支筷子 [tipx,tipy,buttx,butty] 與粗細
  const [dx,dy]=c.sh;
  const lie=()=>{ return [[-.52,.13,.50,-.05,0],[-.44,-.20,.56,.16,.8]].map(([ax,az,bx,bz,dl],i)=>{ const t=f-dl; const h=dropH(t),tw=dropR(t)*(i?1:-1),q=-u*STEP+.35+tw,mx=(ax+bx)/2,mz=(az+bz)/2,tl=dropT(t)*(i?1:-1);
    const R=(X,Z,y)=>{const x=X*Math.cos(q)-Z*Math.sin(q),z=X*Math.sin(q)+Z*Math.cos(q);return proj(c,x,y,z);}; const a=R(ax,az,.03+Math.max(0,h-tl)),b=R(bx,bz,.03+Math.max(0,h+tl)); return [a[0],a[1],b[0],b[1],(a[2]+b[2])/2000*1.25]; }); };
  if(f>=S.全桌+1){
    // 躺平 → 站起來 → 掀斗笠 → 嚇一跳 → 夾話筒
    const P=itemPos(17,u,c),hp=handsetPose(f,P);
    const rs=RISE(f); if(f<S.全桌+5) return null; const X=rx(f),Y=ry(f),G=rg(f),A=ra(f); let p={x:X,y:Y,g:G,a:A,l:[0,0],b:flexR(f)};
    const L=hsL(f); if(f>=PH-2){ const m=clamp((f-PH+2)/1,0,1),t=hp.r*D2R; p.x=lerp(X,hp.x+8,m); p.y=lerp(Y,hp.y+34*hp.s/.45*.5+10,m); p.a=A+hp.r*.35; }
    const o=tips(p,lerp(1,1.16,L)).map(q=>[...q,lerp(1,1.16,L)]); if(rs>=1) return {s:o,b:p.b};
    const l=lie(),e=rs; return {s:o.map((q,i)=>q.map((v,j)=>lerp(l[i][j],v,e)+(j===1||j===3?-Math.sin(e*Math.PI)*90:0))),b:0,lying:rs<.02,high:f<S.全桌+11.5};
  }
  const p=pose(f,c);
  const h0=S.薑片+4,h1=S.百香+3;
  if(f>=h0&&f<=h1){ const q=loop(f,u,c),m=clamp((f-h0)/3,0,1); p.x=lerp(p.x,q[0]+6-dx,m); p.y=lerp(p.y,q[1]+42-dy,m); const hx=1010,hy=-420; const aim=Math.atan2(-(hy-p.y),hx-p.x)/D2R; p.a=lerp(p.a,aim,clamp((f-S.薑片-11)/10,0,1)); p.g=lerp(p.g,14,m); if(during(f,'蓮霧',9,31)){ const m=clamp((f-S.蓮霧-9)/20,.3,1); p.y+=jit(f,3)*4*m; p.x+=jit(f,6)*3*m; } }
  if(f>h1){ const q=clamp((f-h1)/8,0,1),e=q*q; p.x=lerp(hold.x,-1500,e); p.y=lerp(hold.y,700,q); p.a=lerp(hold.a,9,Math.min(1,q*1.6)); p.g=30; }
  if(c.z>1){ const z=c.z; return {s:tips(p).map(q=>[ZX+(q[0]-ZX)*z+dx,ZY+(q[1]-ZY)*z+dy,ZX+(q[2]-ZX)*z+dx,ZY+(q[3]-ZY)*z+dy,z]),b:p.b*z}; }
  p.x+=dx; p.y+=dy; return {s:tips(p).map(q=>[...q,1]),b:p.b};
}
const sticksOnTable=(f,u,c)=>[[-.52,.13,.50,-.05],[-.44,-.20,.56,.16]].map(([ax,az,bx,bz])=>{const q=-u*STEP+.35,R=(X,Z)=>proj(c,X*Math.cos(q)-Z*Math.sin(q),0,X*Math.sin(q)+Z*Math.cos(q)),a=R(ax,az),b=R(bx,bz); return [a[0],a[1],b[0],b[1],(a[2]+b[2])/2000*1.25];});
let hold={x:0,y:0,a:0};
/* 掉下來：高度、轉、翹（世界單位），落地 11.5 格，再彈兩下 */
const dropH=seq({脆梅:[[0,2.6]],全桌:[[5,2.6],[11.5,0,'power1.in'],[14.4,.30,'power2.out'],[17.4,0,'power2.in'],[18.9,.07,'power2.out'],[20.4,0,'power2.in']]});
const dropR=seq({脆梅:[[0,.9]],全桌:[[5,.9],[11.5,.16,'none'],[17.4,-.03],[20.4,0]]});
const dropT=seq({脆梅:[[0,.5]],全桌:[[5,.5],[11.5,0,'sine.in'],[14.4,.16,'power2.out'],[17.4,0,'power2.in']]});
const RISE=seq({斗笠:[[0,0],[3,0],[13,1,'power2.inOut']]});
const rx=seq({斗笠:[[0,800],[13,800],[18,394,'power2.inOut'],[19,408],[22.6,422,'sine.inOut'],[24,418],[25,440,'power2.in'],[29,790,'power3.out'],[33,842],[37.5,652],[40,646]]});
const ry=seq({斗笠:[[0,600],[13,600],[18,1052,'power2.inOut'],[19,1054],[22.6,1026,'sine.inOut'],[24,1036],[25,1010,'power2.in'],[29,560,'power3.out'],[33,570],[37.5,690],[40,700]]});
const rg=seq({斗笠:[[0,20],[13,20],[18,0],[25,0],[29,170,'power3.out'],[33,140],[37.6,110],[39.8,30,'power3.in']]});
const ra=seq({斗笠:[[0,72],[13,72],[18,46,'power2.inOut'],[25,54,'power2.in'],[29,62,'power3.out'],[37,47],[40,55]]});
const flexR=seq({斗笠:[[0,0],[18.6,0],[22.6,58],[24,44],[25,80],[27,-60],[30,28],[34,-10],[38,0]]});

/* 夾到空氣：筷尖旁邊幾筆短線，關掉聲音也知道「喀」了一下 */
const MARK=[[12,516,424],[29.4,506,646],[64,504,644],[at('紫蘇梅',44.6),616,648],[at('蜜梅',14),490,690],[at('蜜梅',19),488,690],[at('蜜梅',24),490,690],[at('梅精',25),600,690],[at('梅漿',13),442,604],[at('梅醋',12.8),496,424],[at('紫蘇梅汁',26.4),444,452]];
function marks(g,f,c){ const sh=c.sh,z=c.z||1; for(const[k,x,y]of MARK){ const d=f-k; if(d<0||d>=6) continue; const q=1-Math.pow(1-d/6,2.2); g.save(); g.translate(ZX+(x-ZX)*z+sh[0],ZY+(y-ZY)*z+sh[1]+6); g.lineCap='round'; g.strokeStyle=E.COL.wine; g.lineWidth=13*(1-d/6.5);
    for(const t of[-168,-140,-40,-12,24,156]){ const r=t*D2R,a=40+q*52,b=a+56*(1-q)+8; g.beginPath(); g.moveTo(Math.cos(r)*a,Math.sin(r)*a); g.lineTo(Math.cos(r)*b,Math.sin(r)*b); g.stroke(); } g.restore(); } }

function once(g,f){
  const u=wheel(f),c=camera(f); g.globalAlpha=1; g.imageSmoothingQuality='high';
  E.wall(g,c);
  const ST=sticksAt(f,u,c), off=!ST||f>S.百香+11&&f<S.全桌+5;
  // 筷子落在牆上的影子
  if(!off&&!ST.lying){ g.save(); g.filter='blur(16px)'; for(const s of ST.s) E.stick(g,s[0]+74,s[1]+58,s[2]+74,s[3]+58,ST.b,s[4]*1.05,{shadow:'rgba(140,72,0,.26)'}); g.restore(); }
  E.table(g,c); E.disc(g,c,u);
  const ord=[...Array(18).keys()].map(i=>[i,itemPos(i,u,c).z]).sort((a,b)=>b[1]-a[1]).map(q=>q[0]);
  const phoneOn=f>=FLIP;
  g.save(); g.beginPath(); E.ring(g,c,1.115,0); g.closePath(); g.clip();
  for(const i of ord) drawItem(g,i,f,u,c,'refl');
  for(const i of ord) drawItem(g,i,f,u,c,'shadow');
  g.restore(); tablePlums(g,f,c);
  // 躺平時筷子在商品圈裡面：後半圈先畫，筷子，前半圈
  let laid=false; const lay=()=>{ if(!off&&ST.lying){ const lift=dropH(f); g.save(); g.filter=`blur(${5+lift*14}px)`; const sh=lift>.02?.5/(1+lift*2.2):.5; const gr=lift>.02?sticksOnTable(f,u,c):ST.s; for(const s of gr) E.stick(g,s[0]+5+lift*40,s[1]+7,s[2]+5+lift*40,s[3]+7,0,s[4],{shadow:`rgba(60,24,0,${sh})`}); g.restore(); if(!ST.high) for(const s of ST.s) E.stick(g,s[0],s[1],s[2],s[3],0,s[4]); } laid=true; };
  for(const i of ord){ if(!laid&&itemPos(i,u,c).z<0) lay();
    if(i===17){ if(phoneOn){ if(flood(f)<1.0) drawPhone(g,f,u,c); } else { if(f>M+18.6) drawPhone(g,f,u,c); drawItem(g,i,f,u,c); } continue; }
    drawItem(g,i,f,u,c); }
  if(!off&&ST.lying&&ST.high) for(const s of ST.s) E.stick(g,s[0],s[1],s[2],s[3],0,s[4]);
  if(!off&&!ST.lying){
    if(f>=S.薑片+4&&f<=S.百香+11){ for(const s of ST.s) E.stick(g,...s.slice(0,4),ST.b,s[4]); rope(g,f,u,c); }
    else if(phoneOn){
      const P=itemPos(17,u,c),hp=handsetPose(f,P),s=SP.handset,grab=f>=PH-3,PAD=E.PAD;
      const rr=hp.r*D2R,ex=hp.x+(-262*Math.cos(rr)-56*Math.sin(rr))*hp.s,ey=hp.y+(-262*Math.sin(rr)+56*Math.cos(rr))*hp.s, L=hsL(f),ho=ey-FN.y;
      const lx=lerp(P.x-150,-90,L),ly=lerp(P.y-60,FN.y-46,L); cord(g,ex,ey,lerp(ex-30,ex-26,L),lerp(ey+70,ey+48,L),lerp(P.x-250,ex-210,L),lerp(P.y+60,ey+30,L),lx,ly,8+6*L,Math.round(20+6*L));
      floodDraw(g,f); plums(g,f);
      if(grab) E.stick(g,...ST.s[0].slice(0,4),ST.b,ST.s[0][4]);
      g.save(); g.translate(hp.x,hp.y); g.rotate(rr); g.drawImage(s.b[0],(-s.w/2-PAD)*hp.s,(-s.h/2-PAD)*hp.s,(s.w+2*PAD)*hp.s,(s.h+2*PAD)*hp.s); g.restore();
      if(grab) E.stick(g,...ST.s[1].slice(0,4),ST.b,ST.s[1][4]); else for(const q of ST.s) E.stick(g,...q.slice(0,4),ST.b,q[4]);
    }
    else { marks(g,f,c); for(const s of ST.s) E.stick(g,...s.slice(0,4),ST.b,s[4]); }
  }
  if(f>=FLIP&&f<FLIP+26){ // 飛走的斗笠
    const P=itemPos(17,u,c),s=SP.hat,k=430/790,w=s.w*k,h=s.h*k,PAD=E.PAD*k; g.save(); g.translate(P.x+hatX(f),P.y-h/2+hatY(f)); g.rotate(hatA(f)*D2R); g.drawImage(s.b[0],-w/2-PAD,-h/2-PAD,w+2*PAD,h+2*PAD); g.restore(); }
  g.save(); g.fillStyle=g.createPattern(E.noise(),'repeat'); g.fillRect(0,0,W,H); g.restore();
}
/* 動態模糊：一格裡取幾個瞬間平均，動多快取多少 */
const acu=[];
function speed(f){ const h=.25,a=wheel(f-h),b=wheel(f+h),c1=camera(f-h),c2=camera(f+h); let d=Math.abs(b-a)*342+Math.abs(c1.F-c2.F)*.12; { const yn=q=>q.yc+q.h*q.F/(q.d-2.38); if(yn(c1)<H+300||yn(c2)<H+300) d=Math.max(d,Math.abs(yn(c1)-yn(c2))); }/* 桌布上的梅子離鏡頭最近，鏡頭一動它們最快 */ if(f<24) d=Math.max(d,Math.abs(heldY(f+h)-heldY(f-h))+Math.abs(heldR(f+h)-heldR(f-h))*5); const p=sticksAt(f-h,a,c1),q=sticksAt(f+h,b,c2); if(p&&q&&!(f>S.百香+11&&f<S.全桌+5)) for(let i=0;i<2;i++) d=Math.max(d,Math.hypot(p.s[i][0]-q.s[i][0],p.s[i][1]-q.s[i][1]),Math.hypot(p.s[i][2]-q.s[i][2],p.s[i][3]-q.s[i][3])); if(f>FLIP&&f<FLIP+26) d=Math.max(d,60); if(f>PH&&f<PH+12) d=Math.max(d,40); return d; }
let buf;
function draw(ctx,t){
  const f=clamp(t*FPS,0,NF-1); const d=speed(f),K=d<3?1:clamp(Math.ceil(d/5),2,44);
  if(K===1){ once(ctx,f); return K; }
  buf=buf||E.cv(W,H); const b=buf.getContext('2d');
  for(let i=0;i<K;i++){ b.globalAlpha=1; once(b,Math.max(0,f+((i+.5)/K-.5)*.5)); ctx.globalAlpha=1/(i+1); ctx.drawImage(buf,0,0); } ctx.globalAlpha=1; return K;
}
async function load(){
  const names=[...new Set([...ITEMS,'rope','ginger','phone','handset','plum1','plum2','plum3','plum4'])];
  await Promise.all(names.map(async k=>{const im=new Image(); im.src=`assets/img/${k}.webp`; await im.decode(); const n=ITEMS.indexOf(k); SP[k]=E.sprite(im,n>=0&&n<17?im.naturalHeight/HEI[n]:1);}));
  // 紫蘇梅汁：瓶子和紙盒切成兩張
  const s=SP.zisumeizhi,PAD=E.PAD,cut=(keep)=>{const c=E.cv(s.w+PAD*2,s.h+PAD*2),x=c.getContext('2d'); x.drawImage(s.b[0],0,0); x.globalCompositeOperation=keep?'destination-in':'destination-out'; x.beginPath(); BOT.forEach(([a,b],i)=>i?x.lineTo(PAD+a*s.w,PAD+b*s.h):x.moveTo(PAD+a*s.w,PAD+b*s.h)); x.closePath(); x.fill(); return c;};
  SP.zhiBot=cut(true); SP.zhiBox=cut(false);
  E.mkNoise(); { const k=S.百香+3,u=wheel(k),c=camera(k),l=loop(k,u,c); hold={x:l[0]+6,y:l[1]+42,a:Math.atan2(420+l[1]+42,1010-l[0]-6)/D2R}; }
}
const BOT=[[-.05,.15],[.38,.15],[.395,.62],[.415,.66],[.434,.70],[.440,.77],[.443,.85],[.458,.88],[.45,.94],[.41,1.0],[.36,1.05],[-.05,1.05]];
window.ACT={load,draw,wheel,bottle,HIT,CLACK,S,FLIP,_:{pose,camera,speed}};
})();
