#!/usr/bin/env python3
"""用法: python _work/tools/shot.py <design_dir> [選項]
不加選項：電腦 1440x900 和手機 390x844 同時各拍一遍，每一屏拼成總覽圖放到 _work/shots/<name>/，回報錯誤、破圖、橫向溢出、過小文字、照片放太大。
--only desktop|mobile        只拍一種
--size 360x740,1920x1080     改拍指定尺寸（寬度小於 700 當手機）
--at 0,2400                  指定捲動位置(px)，原尺寸單張
--sel "#goods"               只拍這個元素，原尺寸（太高會切成幾張）
--nojs / --calm              關掉 JS / 減少動態
--tag xxx                    檔名加標記，避免蓋掉別次的圖"""
import sys,os,argparse,math,glob,pathlib,io
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
from PIL import Image
from slot import slot
sys.stdout.reconfigure(encoding='utf-8')
a=argparse.ArgumentParser(); a.add_argument('dir')
for o in ('--only','--at','--size','--sel'): a.add_argument(o)
a.add_argument('--tag',default=''); a.add_argument('--nojs',action='store_true'); a.add_argument('--calm',action='store_true'); a=a.parse_args()
d=os.path.abspath(a.dir); name=os.path.basename(d); out=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','shots',name)); os.makedirs(out,exist_ok=True)
CHECK='''()=>{const w=document.documentElement.clientWidth;const over=[],small=[],img=[];
for(const e of document.querySelectorAll('body *')){const r=e.getBoundingClientRect();const cs=getComputedStyle(e);if(cs.visibility=='hidden'||cs.display=='none')continue;
 let p=e.parentElement,clip=false;while(p&&p!==document.body){const o=getComputedStyle(p);if(o.overflowX!='visible'){clip=true;break}p=p.parentElement}
 if(!clip&&r.width>0&&(r.right>w+2||r.left<-2)&&!e.closest('svg,canvas')&&!e.classList.contains('skip'))over.push(e.tagName+'.'+(e.className.baseVal??e.className)+' '+Math.round(r.left)+'~'+Math.round(r.right));
 if([...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim())&&parseFloat(cs.fontSize)<12&&!e.closest('svg'))small.push(e.tagName+'.'+e.className+' '+cs.fontSize)
 if(e.tagName=='IMG'){const s=(e.getAttribute('src')||'').split('/').pop();if(e.complete&&!e.naturalWidth)img.push('破圖 '+s);else if(r.height>380)img.push('照片太大 '+s+' '+Math.round(r.width)+'x'+Math.round(r.height))}}
return {sw:document.documentElement.scrollWidth,w,h:document.documentElement.scrollHeight,over:over.slice(0,8),small:small.slice(0,6),img:img.slice(0,8)}}'''
def run(job):
    mode,w,h=job; log=[]; ph=w<700; pre=f"{mode}{'-nojs' if a.nojs else ''}{'-calm' if a.calm else ''}{'-'+a.tag if a.tag else ''}"
    with slot(),sync_playwright() as p:
        b=p.chromium.launch()
        ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=ph,has_touch=ph,timezone_id='Asia/Taipei',locale='zh-TW',java_script_enabled=not a.nojs,reduced_motion='reduce' if a.calm else 'no-preference')
        pg=ctx.new_page(); errs=[]
        pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('requestfailed',lambda r:errs.append('FAILED '+r.url))
        pg.goto(pathlib.Path(d,'index.html').as_uri()); pg.wait_for_timeout(1000)
        if not a.nojs: pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')"); pg.wait_for_timeout(300)
        info=pg.evaluate(CHECK)
        log.append(f"[{pre} {w}x{h}] 頁高 {info['h']} scrollWidth {info['sw']}/{info['w']}{'  !!橫向溢出' if info['sw']>info['w']+1 else ''}  超出畫面元素: {info['over'] or '無'}  <12px 文字: {info['small'] or '無'}  圖片: {info['img'] or '正常'}  錯誤: {errs or '無'}")
        def grab(**k): return Image.open(io.BytesIO(pg.screenshot(**k))).convert('RGB')
        def go(y): pg.evaluate(f"window.scrollTo({{top:{y},behavior:'instant'}})")
        if a.sel:
            el=pg.locator(a.sel).first; el.scroll_into_view_if_needed(); pg.wait_for_timeout(500); im=Image.open(io.BytesIO(el.screenshot())).convert('RGB'); st=1500
            for k in range(math.ceil(im.height/st)): f=f'{out}/{pre}-sel{k+1}.png'; im.crop((0,k*st,im.width,min(im.height,(k+1)*st))).save(f); log.append(f)
        elif a.at:
            for y in a.at.split(','): go(y); pg.wait_for_timeout(600); f=f'{out}/{pre}-at{y}.png'; grab().save(f); log.append(f)
        else:
            for f in glob.glob(f'{out}/{pre}-sheet*.jpg'): os.remove(f)
            H=info['h']; n=min(math.ceil(H/h),30); ims=[]
            if math.ceil(H/h)>30: log.append(f'只拍前 30 屏，後面還有 {math.ceil(H/h)-30} 屏沒拍')
            for i in range(n):
                go(min(i*h,max(H-h,0))); pg.wait_for_timeout(300); im=grab(); tw=300 if ph else 760; ims.append(im.resize((tw,round(im.height*tw/im.width)),Image.LANCZOS))
            cols,rows=(6,2) if ph else (2,3); per=cols*rows
            for k in range(0,len(ims),per):
                part=ims[k:k+per]; tw,th=part[0].size; r=math.ceil(len(part)/cols); S=Image.new('RGB',(cols*tw+(cols-1)*8,r*th+(r-1)*8),(255,0,255))
                for j,im in enumerate(part): S.paste(im,((j%cols)*(tw+8),(j//cols)*(th+8)))
                f=f'{out}/{pre}-sheet{k//per+1}.jpg'; S.save(f,quality=86); log.append(f)
        b.close()
    return '\n'.join(log)
if a.size: jobs=[(f"w{s.split('x')[0]}",*map(int,s.split('x'))) for s in a.size.split(',')]
else: jobs=[j for j in (('desktop',1440,900),('mobile',390,844)) if not a.only or a.only==j[0]]
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(run,jobs): print(r)
