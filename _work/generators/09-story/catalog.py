#!/usr/bin/env python3
"""09-story「全員到齊」合照的商品圖。
用法（從專案根目錄）：_work/.venv/Scripts/python.exe _work/generators/09-story/catalog.py

讀 _work/catalog/products.json 和 _work/catalog/cutouts/<id>.webp（去背、透明底），
切掉透明邊、縮到顯示尺寸的 2 倍、依商品底部的輪廓烤一層接觸陰影，輸出到 09-story/img/<id>.webp，
最後把 index.html 裡這些 <img> 的 width / height 改成新圖的尺寸。

換成實拍照片時：把新的去背圖蓋掉 cutouts/ 裡同名的檔案，再跑一次就好。
身高（跟 style.css 的 --h 同一個單位，電腦 1440 寬時就是 px）寫在下面 TALL，改了要兩邊一起改。"""
import hashlib,json,pathlib,re,sys
from PIL import Image,ImageChops,ImageDraw,ImageFilter
sys.stdout.reconfigure(encoding='utf-8')
ROOT=pathlib.Path(__file__).resolve().parents[3]
SRC=ROOT/'_work/catalog/cutouts'; OUT=ROOT/'09-story/img'; HTML=ROOT/'09-story/index.html'
TALL=dict(cuimei=205,zisumei=201,mimei=204,meijing=88,meijiang=300,meicu=300,zisumeizhi=300,
          meizifen=157,lvcha=133,wulong=150,fengli=152,tianju=158,qmei=151,huayingzi=158,
          jiangpian=226,lianwu=196,baixiang=214)
SCALE=2.12          # 1.06（最大版面比例）x 2 倍螢幕
FOOT,SIDE=.06,.05   # 陰影要用的留白，佔商品高度的比例。FOOT 跟 style.css 的 1.06 / -.06 對應

def shadow(alpha,h,foot,side):
    """每一欄找商品最低的點，沿著那條底線畫陰影。瓶子跟盒子前後站也不會有一個浮起來。"""
    W,H=alpha.size; px=alpha.load(); low={}
    for x in range(W):
        for y in range(H-1,int(H*.78),-1):
            if px[x,y]>110: low[x]=y; break
    def band(dy,thick,blur,dx,gain):
        m=Image.new('L',(W+2*side,H+foot)); d=ImageDraw.Draw(m)
        for x,y in low.items(): d.line((x+side+dx,y+dy-thick,x+side+dx,y+dy+thick),fill=255)
        return m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v:v*gain)
    return ImageChops.add(band(0,h*.007,h*.007,0,.6),band(h*.012,h*.014,h*.02,round(h*.012),.42))

def clean_qmei(im):
    """Q梅去背後，蓋子上剩一截綠色封條的殘片。右邊蓋緣用左邊的鏡像補上，垂下來的那截去掉，蓋面的綠降到接近白。
    座標只對目前這張去背圖有效，換了照片（檔案雜湊不同）就自動跳過。"""
    W,H=im.size; mid=267; x0,x1=476,500; low=99
    flip=im.crop((0,0,W,low)).transpose(Image.FLIP_LEFT_RIGHT); side=Image.new('RGBA',(W,low)); side.paste(flip,(2*mid-W+1,0))
    ramp=Image.new('L',(W,1)); ramp.putdata([max(0,min(255,round((x-x0)*255/(x1-x0)))) for x in range(W)]); ramp=ramp.resize((W,low))
    im.paste(Image.composite(side,im.crop((0,0,W,low)),ramp),(0,0))
    px=im.load()
    for x in range(509,W):              # 蓋子下緣往右上收，底下是空的
        edge=106-(x-503)*14/27
        for y in range(int(edge),low+22):
            r,g,b,a=px[x,y]; px[x,y]=(r,g,b,int(a*max(0,1-(y-edge))))
    for y in range(low+2):
        for x in range(W):
            r,g,b,a=px[x,y]; k=max(0,min(1,(g-(r+b)/2-1)/10))
            if a and k: v=min(255,round((r+g+b)/3+7*k)); px[x,y]=tuple(round(c+(v-c)*.9*k) for c in (r,g,b))+(a,)
    return im
CLEAN={'qmei':('65023ebb5d9d642b102e2e13009ae096',clean_qmei)}

def main():
    OUT.mkdir(exist_ok=True); html=HTML.read_text(encoding='utf-8') if HTML.exists() else ''; total=0
    for p in json.loads((ROOT/'_work/catalog/products.json').read_text(encoding='utf-8')):
        i=p['id']; im=Image.open(SRC/f'{i}.webp').convert('RGBA'); im=im.crop(im.getchannel('A').point(lambda v:255 if v>24 else 0).getbbox())
        if i in CLEAN and hashlib.md5((SRC/f'{i}.webp').read_bytes()).hexdigest()==CLEAN[i][0]: im=CLEAN[i][1](im)
        h=min(im.height,round(TALL[i]*SCALE)); w=round(im.width*h/im.height)
        if h<im.height: im=im.resize((w,h),Image.LANCZOS)
        foot,side=round(h*FOOT),round(h*SIDE)
        sh=shadow(im.getchannel('A'),h,foot,side)
        o=Image.new('RGBA',sh.size,(0,0,0,255)); o.putalpha(sh); top=Image.new('RGBA',o.size); top.paste(im,(side,0)); o=Image.alpha_composite(o,top)
        f=OUT/f'{i}.webp'; o.save(f,quality=84,method=6,alpha_quality=92); kb=f.stat().st_size//1024; total+=kb
        note='' if h>=round(TALL[i]*2) else f'  原圖只夠 {h/TALL[i]:.1f} 倍'
        print(f"{p['name']:<8}{o.width}x{o.height}  {kb} KB{note}")
        html=re.sub(rf'(<img src="img/{i}\.webp"[^>]*?) width="\d+" height="\d+"',rf'\1 width="{o.width}" height="{o.height}"',html)
    if html: HTML.write_text(html,encoding='utf-8',newline='\n')
    print(f'合計 {total} KB')
if __name__=='__main__': main()
