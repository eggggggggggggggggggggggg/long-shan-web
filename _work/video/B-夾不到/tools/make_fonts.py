"""切出短片用到的字。用法: python tools/make_fonts.py"""
import os,re
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib import instancer
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); S='C:/tmp/food/_work/fonts-src/'
t=re.sub(r'<(script|style).*?</\1>|<[^>]+>','',open(D+'/index.html',encoding='utf-8').read(),flags=re.S)
han=sorted({c for c in t if ord(c)>0x20}|set('0123456789-Q'))
for src,w,out,ch in(('ChironGoRoundTC',900,'round',han),('ChironGoRoundTC',600,'round600',han),('BarlowCondensed-SemiBold',None,'barlow',list('0123456789-'))):
    f=TTFont(S+src+'.ttf'); cm=f.getBestCmap(); miss=[c for c in ch if ord(c) not in cm]; print(out,len(ch),'缺:',miss)
    o=subset.Options(); o.flavor='woff2'; o.layout_features=['kern','liga','palt','halt','locl','ccmp','tnum']; o.hinting=False; s=subset.Subsetter(o); s.populate(text=''.join(ch)); s.subset(f)
    if w and 'fvar' in f: f=instancer.instantiateVariableFont(f,{'wght':w})
    f.flavor='woff2'; p=f'{D}/assets/fonts/{out}.woff2'; f.save(p); print(p,os.path.getsize(p))
