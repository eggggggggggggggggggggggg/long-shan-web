from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.boundsPen import BoundsPen
import sys
for w in (200,300):
    f=TTFont('/work/fontsrc/ttf/NotoSerifTC.ttf'); o=subset.Options(); o.layout_features=['*']; s=subset.Subsetter(o); s.populate(text='等0123456789,'); s.subset(f)
    f=instancer.instantiateVariableFont(f,{'wght':w}); gs=f.getGlyphSet(); cm=f.getBestCmap(); g=cm[ord('等')]
    print(w,'upm',f['head'].unitsPerEm,'digit widths',[f['hmtx'][cm[ord(c)]][0] for c in '0123456789,'], [x.FeatureTag for x in f['GSUB'].table.FeatureList.FeatureRecord] if 'GSUB' in f else '')
    rp=DecomposingRecordingPen(gs); gs[g].draw(rp); cs=[];cur=[]
    for op in rp.value:
        cur.append(op)
        if op[0] in('closePath','endPath'): cs.append(cur);cur=[]
    out=[]
    for i,c in enumerate(cs):
        p=SVGPathPen(gs,ntos=lambda v:str(round(v))); b=BoundsPen(gs)
        for n,a in c: getattr(p,n)(*a); getattr(b,n)(*a)
        out.append(p.getCommands()); print(i,[round(x) for x in b.bounds])
    open(f'deng{w}.txt','w').write('\n'.join(out))
