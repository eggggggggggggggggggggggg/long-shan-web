"""切出片中用到的字。用法: _work/.venv/Scripts/python.exe src/fonts.py（在 A-先別採 底下跑）"""
import os
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib import instancer
S='../../fonts-src/'
J=[('NotoSerifTC',900,'serif-900','先別採看要做什麼青的就熬梅精熟點再醃脆清明後紫蘇黃了才煮漿早晚不一樣哪打來訂龍山農場高雄六龜'),('NotoSerifTC',700,'serif-700','龍山農場'),
   ('NotoSansTC',500,'sans-500','照片僅供參考，包裝以實物為準'),('BarlowCondensed-SemiBold',None,'barlow-600','0123456789-')]
for src,w,out,ch in J:
    f=TTFont(S+src+'.ttf'); cm=f.getBestCmap(); miss=[c for c in ch if ord(c) not in cm]
    o=subset.Options(); o.flavor='woff2'; o.layout_features=['kern','vert','vrt2','tnum','lnum','ccmp']; o.hinting=False; o.notdef_outline=True; o.name_IDs=[0,1,2,13,14]
    s=subset.Subsetter(o); s.populate(unicodes=[ord(c) for c in ch]); s.subset(f)
    if 'fvar' in f: f=instancer.instantiateVariableFont(f,{'wght':w})
    f.flavor='woff2'; p=f'assets/fonts/{out}.woff2'; f.save(p); print(out,os.path.getsize(p),'缺字',miss or '無')
