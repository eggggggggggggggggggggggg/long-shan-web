#!/usr/bin/env python3
"""下載完整字型到 _work/fonts-src/(約 180MB,不進 git)。改完網站文字、要重切字型時才需要。用法: python _work/tools/get_fonts.py"""
import os, urllib.request
import sys
sys.stdout.reconfigure(encoding='utf-8')
B = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
F = {
 'NotoSerifTC': 'notoseriftc/NotoSerifTC%5Bwght%5D.ttf', 'NotoSansTC': 'notosanstc/NotoSansTC%5Bwght%5D.ttf',
 'LXGWWenKaiTC-Regular': 'lxgwwenkaitc/LXGWWenKaiTC-Regular.ttf', 'LXGWWenKaiTC-Bold': 'lxgwwenkaitc/LXGWWenKaiTC-Bold.ttf',
 'Huninn': 'huninn/Huninn-Regular.ttf', 'Iansui': 'iansui/Iansui-Regular.ttf',
 'CactusClassicalSerif': 'cactusclassicalserif/CactusClassicalSerif-Regular.ttf', 'WDXLLubrifontTC': 'wdxllubrifonttc/WDXLLubrifontTC-Regular.ttf',
 'ChironGoRoundTC': 'chirongoroundtc/ChironGoRoundTC%5Bwght%5D.ttf', 'YujiSyuku': 'yujisyuku/YujiSyuku-Regular.ttf',
 'BarlowCondensed-SemiBold': 'barlowcondensed/BarlowCondensed-SemiBold.ttf',
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts-src'); os.makedirs(out, exist_ok=True)
for n, p in F.items():
    f = os.path.join(out, n + '.ttf')
    if os.path.exists(f): print('已有', n); continue
    print('下載', n); urllib.request.urlretrieve(B + p, f + '.part'); os.replace(f + '.part', f)
