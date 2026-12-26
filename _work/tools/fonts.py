#!/usr/bin/env python3
"""用法: python _work/tools/fonts.py <design_dir>
讀 <design_dir>/fonts.json,把頁面實際用到的字切成小字型檔放到 fonts/,並產生 fonts.css。
fonts.json 例: [{"family":"Display","src":"NotoSerifTC","weight":900},{"family":"Body","src":"NotoSansTC","weight":400}]
每一條可加 "chars":"只要這些字"(標題專用字型可省檔案)。"""
import sys,os,json,re,html,glob
sys.stdout.reconfigure(encoding='utf-8')
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib import instancer
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','fonts-src')
d=os.path.abspath(sys.argv[1]); spec=json.load(open(f'{d}/fonts.json',encoding='utf-8'))
txt=''
for f in glob.glob(f'{d}/*.html')+glob.glob(f'{d}/*.css')+glob.glob(f'{d}/*.js'):
    if f.endswith('fonts.css'): continue
    txt+=html.unescape(open(f,encoding='utf-8').read())
# CSS \xxxx escapes
for m in re.findall(r'\\([0-9a-fA-F]{4,5})',txt): txt+=chr(int(m,16))
base=''.join(chr(c) for c in range(0x20,0x7f))+'，。、；：？！「」『』（）《》〈〉—…～・·％＋－＝／×°℃±　–−“”‘’'
used=set(c for c in txt if ord(c)>=0x20)|set(base)
os.makedirs(f'{d}/fonts',exist_ok=True)
for f in glob.glob(f'{d}/fonts/*'): os.remove(f)
css=[];total=0
for i,s in enumerate(spec):
    font=TTFont(f"{SRC}/{s['src']}.ttf"); cm=font.getBestCmap()
    want=set(s['chars'])|set(base) if s.get('chars') else used
    miss=sorted(c for c in want if ord(c) not in cm and ord(c)>0x2e7f and c in txt)
    o=subset.Options(); o.flavor='woff2'; o.layout_features=['kern','liga','vert','vrt2','palt','vpal','halt','locl','ccmp','mark','mkmk','tnum','lnum']; o.hinting=False; o.desubroutinize=True; o.name_IDs=[0,1,2,13,14]; o.notdef_outline=True
    sb=subset.Subsetter(o); sb.populate(unicodes=[ord(c) for c in want]); sb.subset(font)
    if 'fvar' in font:
        font=instancer.instantiateVariableFont(font,{'wght':s.get('weight',400)})
    name=f"{s['src']}-{s.get('weight',400)}.woff2"; p=f'{d}/fonts/{name}'
    font.flavor='woff2'; font.save(p); sz=os.path.getsize(p); total+=sz
    css.append(f"@font-face{{font-family:'{s['family']}';font-weight:{s.get('cssWeight',s.get('weight',400))};font-style:normal;font-display:swap;src:url('fonts/{name}') format('woff2')}}")
    print(f"{s['family']:<14}{name:<34}{sz//1024} KB  缺字: {''.join(miss) or '無'}")
open(f'{d}/fonts.css','w',encoding='utf-8').write('\n'.join(css)+'\n')
print(f'合計 {total//1024} KB')
