"""把轉盤位置、段落起點、撞擊時間從 acting.js 讀出來存成 cues.json，聲音就不會跟畫面對不上。"""
import sys,os,json,functools,threading,http.server
sys.path.insert(0,'C:/tmp/food/_work/tools')
from slot import slot
from playwright.sync_api import sync_playwright
T=os.path.dirname(os.path.abspath(__file__)); D=os.path.dirname(T)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
http.server.ThreadingHTTPServer.request_queue_size=128
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=D)); threading.Thread(target=srv.serve_forever,daemon=True).start()
with slot(), sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); pg.wait_for_function('window.__ready',timeout=60000)
    r=pg.evaluate("()=>({S:ACT.S,FLIP:ACT.FLIP,HIT:ACT.HIT,CLACK:ACT.CLACK,wheel:Array.from({length:4801},(_,i)=>ACT.wheel(i/8))})"); b.close()
json.dump(r,open(T+'/cues.json','w',encoding='utf-8'),ensure_ascii=False); print({k:r[k] for k in('S','FLIP','HIT')})
