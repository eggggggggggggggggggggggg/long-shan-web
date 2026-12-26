t=open('/tmp/w2/index.tpl',encoding='utf-8').read()
t=t.replace('@DENG@',open('/tmp/w2/deng.svgpart').read()).replace('@MONTHS@',open('/tmp/w2/months.part').read())
t=t.replace('<script src="plum.js"></script>\n','')
D='/work/site/02-wait/'
open(D+'index.html','w',encoding='utf-8').write(t)
open(D+'main.js','w',encoding='utf-8').write(open('/tmp/w2/plum.js',encoding='utf-8').read()+'\n'+open('/tmp/w2/app.js',encoding='utf-8').read())
