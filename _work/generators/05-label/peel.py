from playwright.sync_api import sync_playwright
from PIL import Image
U='file:///work/site/05-label/index.html'
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1440,'height':900}); errs=[]; g.on('pageerror',lambda e:errs.append(str(e)))
    g.goto(U); g.wait_for_timeout(800)
    def corner(sel): return g.evaluate("s=>{const r=document.querySelector(s+' .grab').getBoundingClientRect();return [r.left+78,r.top+78]}",sel)
    def scr(sel,dy=90): g.evaluate("([s,d])=>{scrollTo({top:document.querySelector(s).getBoundingClientRect().top+scrollY-d,behavior:'instant'})}",[sel,dy]); g.wait_for_timeout(300)
    scr('.item-a')
    x,y=corner('.la'); g.mouse.move(x-20,y-20); g.mouse.down(); g.mouse.move(x-200,y-140,steps=6); g.mouse.move(x-330,y-250,steps=6)
    g.screenshot(path='/tmp/b05/k1.png'); g.mouse.up(); g.wait_for_timeout(900)
    x,y=corner('.lc'); g.mouse.move(x-10,y-10); g.mouse.down(); g.mouse.move(x-150,y-170,steps=8); g.screenshot(path='/tmp/b05/k2.png')
    g.mouse.up(); g.wait_for_timeout(900); print('c open',g.get_attribute('.item-c .peel','aria-expanded'),'a open',g.get_attribute('.item-a .peel','aria-expanded'))
    # small pull springs back
    scr('.item-b'); x,y=corner('.lb'); g.mouse.move(x-10,y-10); g.mouse.down(); g.mouse.move(x-120,y-60,steps=5); g.mouse.up(); g.wait_for_timeout(700); print('b after small pull',g.get_attribute('.item-b .peel','aria-expanded'))
    # keyboard
    g.focus('.item-b .peel'); g.keyboard.press('Enter'); g.wait_for_timeout(380); g.screenshot(path='/tmp/b05/k3.png'); g.wait_for_timeout(900)
    g.focus('.item-d .peel'); g.keyboard.press('Space'); g.wait_for_timeout(1200); g.screenshot(path='/tmp/b05/k4.png')
    g.keyboard.press('Space'); g.wait_for_timeout(1000); print('d closed',g.get_attribute('.item-d .peel','aria-expanded'), g.evaluate("document.documentElement.scrollWidth"),errs)
    ims=[Image.open(f'/tmp/b05/k{i}.png').convert('RGB').resize((960,600)) for i in(1,2,3,4)]
    S=Image.new('RGB',(1928,1208),(255,0,255)); [S.paste(im,((i%2)*968,(i//2)*608)) for i,im in enumerate(ims)]; S.save('/tmp/b05/k.png')
