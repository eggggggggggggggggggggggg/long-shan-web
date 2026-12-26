"""把影片抽格排成一張圖，左上角標秒數。用法: python _work/video/sheet.py <影片.mp4> <輸出.jpg> [每秒幾格=2] [起秒 迄秒]"""
import sys,subprocess,tempfile,glob,os
from PIL import Image,ImageDraw,ImageFont
v,o=sys.argv[1:3]; r=float(sys.argv[3]) if len(sys.argv)>3 else 2; a=float(sys.argv[4]) if len(sys.argv)>4 else 0; b=sys.argv[5] if len(sys.argv)>5 else None
with tempfile.TemporaryDirectory() as t:
    subprocess.run(['ffmpeg','-v','error','-ss',str(a)]+(['-to',b] if b else [])+['-i',v,'-vf',f'fps={r}:round=down,scale=270:-1',t+'/%04d.png'],check=True)
    f=sorted(glob.glob(t+'/*.png')); w,h=Image.open(f[0]).size; c=8 if h>w else 5; S=Image.new('RGB',(c*(w+6),-(-len(f)//c)*(h+6)),(40,40,40)); d=ImageDraw.Draw(S); F=ImageFont.truetype('arial.ttf',20)
    for i,p in enumerate(f):
        x,y=(i%c)*(w+6),(i//c)*(h+6); S.paste(Image.open(p),(x,y)); d.rectangle([x,y,x+62,y+24],fill=(0,0,0)); d.text((x+4,y+1),f'{a+i/r:.2f}',fill=(255,255,0),font=F)
    S.save(o,quality=88); print(o,len(f),'格',S.size)
