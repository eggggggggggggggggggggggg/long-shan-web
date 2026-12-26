#!/usr/bin/env python3
"""03 等高線：把 _work/catalog/cutouts/*.webp 做成地圖貼紙（白邊＋細黑線），輸出到 03-contour/img/。
從專案根目錄執行：_work/.venv/Scripts/python.exe _work/generators/03-contour/catalog.py
換成實拍照片時：把新的去背圖放進 cutouts/（檔名照舊）再跑一次。
跑完會順便更新 03-contour/index.html 裡這 17 張 <img> 的 width、height、--w，其他地方不動。"""
import json,math,os,re,sys
from PIL import Image,ImageChops,ImageFilter
sys.stdout.reconfigure(encoding='utf-8')
SRC='_work/catalog/cutouts';SITE='03-contour';OUT=SITE+'/img'
# 顯示尺寸（px，電腦版；手機由 CSS 等比縮小）。同一種包裝給同樣的高或寬，貨架上才會一樣大。
SIZE={'cuimei':('h',232),'zisumei':('h',232),'mimei':('h',232),
      'meijing':('w',164),'meijiang':('h',318),'meicu':('h',318),'zisumeizhi':('h',318),
      'meizifen':('w',134),'lvcha':('w',140),'wulong':('w',134),'fengli':('w',134),'tianju':('w',134),'qmei':('w',136),'huayingzi':('w',134),
      'jiangpian':('h',236),'lianwu':('h',224),'baixiang':('h',236)}
X=2            # 輸出倍率
EDGE,LINE=5,1.5 # 白邊、外圈黑線（顯示 px）

def dilate(m,r):
    """圓形外擴 r px：把遮罩往 48 個方向各推一次取最大值。"""
    out=m.copy()
    for rr in ([r,r/2] if r>6 else [r]):
        for i in range(48):
            a=i/48*math.tau;out=ImageChops.lighter(out,ImageChops.offset(m,round(rr*math.cos(a)),round(rr*math.sin(a))))
    return out
def erode(m,r): return ImageChops.invert(dilate(ImageChops.invert(m),r))
def ramp(m,a,b): return m.point([max(0,min(255,round((v-a)/(b-a)*255))) for v in range(256)])

def sticker(pid):
    im=Image.open(f'{SRC}/{pid}.webp').convert('RGBA');im=im.crop(im.getchannel('A').getbbox())
    k,v=SIZE[pid];s=v*X/(im.width if k=='w' else im.height)
    im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    pad=math.ceil((EDGE+LINE)*X)+22
    c=Image.new('RGBA',(im.width+pad*2,im.height+pad*2));c.paste(im,(pad,pad))
    a=ramp(c.getchannel('A').filter(ImageFilter.GaussianBlur(1.8)),120,215)   # 往內收一點，去掉去背的毛邊
    solid=erode(dilate(a,18),18)                                             # 補平提繩、瓶盒之間的小縫
    solid=ImageChops.lighter(solid,a).filter(ImageFilter.GaussianBlur(2));solid=ramp(solid,90,165)
    white=dilate(solid,EDGE*X);line=dilate(solid,(EDGE+LINE)*X)
    out=Image.new('RGBA',c.size,(255,255,255,0))
    out.paste((0,0,0,255),(0,0),line)
    w=Image.new('RGBA',c.size,(255,255,255,255));w.putalpha(white);out=Image.alpha_composite(out,w)
    c.putalpha(a);out=Image.alpha_composite(out,c)
    out=out.crop(out.getchannel('A').getbbox())
    if out.width%2 or out.height%2:
        e=Image.new('RGBA',(out.width+out.width%2,out.height+out.height%2),(255,255,255,0));e.paste(out,(0,out.height%2));out=e
    return out

def main():
    os.makedirs(OUT,exist_ok=True);items=json.load(open('_work/catalog/products.json',encoding='utf-8'))
    p=SITE+'/index.html';h=open(p,encoding='utf-8').read();tot=0
    for it in items:
        i=it['id'];im=sticker(i);f=f'{OUT}/{i}.webp';im.save(f,'WEBP',quality=82,alpha_quality=90,method=6)
        w,g=im.width//X,im.height//X;sz=os.path.getsize(f);tot+=sz
        h,n=re.subn(r'(<img src="img/'+i+r'\.webp"[^>]*?)width="\d+" height="\d+" style="--w:\d+"',rf'\g<1>width="{w}" height="{g}" style="--w:{w}"',h)
        print(f"{it['name']:<8}{w}x{g}  {sz//1024} KB  HTML {'已更新' if n else '找不到這張圖'}")
    open(p,'w',encoding='utf-8',newline='\n').write(h);print(f'合計 {tot//1024} KB')
if __name__=='__main__': main()
