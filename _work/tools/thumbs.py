"""重拍挑選頁縮圖，四個網站同時拍。用法: python _work/tools/thumbs.py [站名 ...]（不寫就全部）"""
import sys,io,os,glob,pathlib
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
from PIL import Image
from slot import slot
sys.stdout.reconfigure(encoding='utf-8')
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
def one(n):
    with slot(),sync_playwright() as p:
        b=p.chromium.launch()
        for m,(w,h,tw) in {'pc':(1440,900,960),'ph':(390,844,300)}.items():
            c=b.new_context(viewport={'width':w,'height':h},is_mobile=m=='ph',has_touch=m=='ph',timezone_id='Asia/Taipei',locale='zh-TW',device_scale_factor=1 if m=='pc' else 2); g=c.new_page()
            g.route('**/switcher.js',lambda r:r.abort()); g.goto(pathlib.Path(R,n,'index.html').as_uri()); g.wait_for_timeout(3800)
            im=Image.open(io.BytesIO(g.screenshot())).convert('RGB'); im.resize((tw,round(im.height*tw/im.width)),Image.LANCZOS).save(f'{R}/shared/thumbs/{n}-{m}.jpg',quality=82); c.close()
        b.close()
    return n
ns=sys.argv[1:] or sorted(os.path.basename(d) for d in glob.glob(R+'/[01][0-9]-*'))
with ThreadPoolExecutor(4) as ex:
    for n in ex.map(one,ns): print('縮圖',n)
