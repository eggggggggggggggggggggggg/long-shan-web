from playwright.sync_api import sync_playwright
from PIL import Image
U='file:///work/site/05-label/index.html'
with sync_playwright() as p:
    b=p.chromium.launch()
    for n,(w,h,m) in {'d':(1440,1000,False),'m':(390,844,True),'t':(900,900,False)}.items():
        c=b.new_context(viewport={'width':w,'height':h},is_mobile=m,has_touch=m,reduced_motion='reduce'); g=c.new_page(); g.goto(U); g.wait_for_timeout(700)
        for k in 'abcd': g.evaluate(f"document.querySelector('.item-{k} .peel').click()")
        g.wait_for_timeout(200)
        print(n,g.evaluate("[...document.querySelectorAll('.under')].map(u=>{const r=u.getBoundingClientRect();const k=[...u.querySelectorAll('.uh,p,svg')].map(e=>e.getBoundingClientRect());return [u.id,Math.round(r.height),'top',Math.round(Math.min(...k.map(x=>x.top))-r.top),'bot',Math.round(r.bottom-Math.max(...k.map(x=>x.bottom)))].join(' ')})"), g.evaluate("document.documentElement.scrollWidth"))
        if n=='t': continue
        for i,s in enumerate(['.item-a','.item-b'] if n=='d' else ['.item-a','.item-c','.item-b','.item-d']):
            g.evaluate("s=>scrollTo({top:document.querySelector(s).getBoundingClientRect().top+scrollY-80,behavior:'instant'})",s); g.wait_for_timeout(250); g.screenshot(path=f'o{n}{i}.png')
    S=Image.new('RGB',(1440+20,1000*1+20),(255,0,255))
    for i in(0,1): S.paste(Image.open(f'od{i}.png').convert('RGB').resize((725,503)),(i*735,0))
    for i in range(4): S.paste(Image.open(f'om{i}.png').convert('RGB').resize((225,487)),(i*235,513))
    S.save('o.png')
