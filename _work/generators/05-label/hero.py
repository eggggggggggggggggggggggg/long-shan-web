from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for n,(w,h) in {'h1280':(1280,720),'h1920':(1920,1080),'h1440':(1440,900),'h820':(820,1180),'h360':(360,740)}.items():
        g=b.new_page(viewport={'width':w,'height':h}); g.goto('file:///work/site/05-label/index.html'); g.wait_for_timeout(500); g.screenshot(path=f'{n}.png'); print(n,g.evaluate("[document.documentElement.scrollWidth,document.querySelector('.hero').getBoundingClientRect().bottom]")); g.close()
