"""快速抽格（不經 HyperFrames，自己開瀏覽器）。用法:
python preview.py <輸出.jpg> <寬px> <格,格,...|起-迄/間隔> [每列幾張]"""
import sys,os,io,functools,threading,http.server
sys.path.insert(0,'C:/tmp/food/_work/tools')
from slot import slot
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
D=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
out,w=sys.argv[1],int(sys.argv[2]); fs=[]
for q in sys.argv[3].split(','):
    if '-' in q: a,b=q.split('-'); b,s=(b.split('/')+['1'])[:2]; fs+=list(range(int(a),int(b)+1,int(s)))
    else: fs.append(float(q) if '.' in q else int(q))
col=int(sys.argv[4]) if len(sys.argv)>4 else max(1,min(len(fs),1900//w))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
http.server.ThreadingHTTPServer.request_queue_size=128
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D)); threading.Thread(target=srv.serve_forever,daemon=True).start()
JS="""f=>{const t=f/30+1e-4,tl=window.__timelines.main; tl.seek(t,false); document.querySelectorAll('.clip').forEach(e=>{const s=+e.dataset.start,d=+e.dataset.duration; e.style.visibility=(t>=s&&t<s+d)?'visible':'hidden';}); return 1}"""
with slot(), sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920}); pg.on('console',lambda m:print('console',m.text)); pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); pg.wait_for_function('window.__ready',timeout=60000); pg.evaluate('document.fonts.ready.then(()=>1)')
    ims=[]
    for f in fs: pg.evaluate(JS,f); ims.append(Image.open(io.BytesIO(pg.screenshot(type='jpeg',quality=92))))
    b.close()
h=round(1920*w/1080); S=Image.new('RGB',(col*(w+6),-(-len(ims)//col)*(h+6)),(30,30,30)); d=ImageDraw.Draw(S); F=ImageFont.truetype('arial.ttf',max(14,w//14))
for i,(f,im) in enumerate(zip(fs,ims)):
    x,y=i%col*(w+6),i//col*(h+6); S.paste(im.resize((w,h),Image.LANCZOS),(x,y)); d.rectangle([x,y,x+w//4,y+w//12],fill=(0,0,0)); d.text((x+3,y),str(f),fill=(255,255,0),font=F)
S.save(out,quality=90); print(out,S.size)
