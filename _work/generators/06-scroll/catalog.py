#!/usr/bin/env python3
"""把去背的商品照放上手卷：照片原本的顏色，外圍用毛筆勾一圈細墨線、留一點水暈，跟四周的水墨接得起來。
從專案根目錄執行：
    _work/.venv/Scripts/python.exe _work/generators/06-scroll/catalog.py [id ...]
加 --ink 會做回原本的黑白水墨（淡墨五階的暈染、細墨線、紙紋）。
來源 _work/catalog/cutouts/<id>.webp（要有透明背景），輸出 06-scroll/img/<id>.webp。
換成實拍照片：先去背、存成同檔名，再跑一次。尺寸變了會印出新的 width/height，照著改 index.html。

水墨版輸出的是「墨色＋濃度」：RGB 是墨，A 是濃度。疊在紙上等於 multiply，不必靠 mix-blend-mode。"""
import sys, os, json, random
from PIL import Image, ImageFilter
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
SRC, OUT = os.path.join(ROOT, '_work', 'catalog', 'cutouts'), os.path.join(ROOT, '06-scroll', 'img')

# 電腦版 900 高的畫面上，每一項畫多寬（單位 px）。輸出是兩倍。
W = dict(cuimei=134, zisumei=134, mimei=134, meijing=172, meijiang=139, meicu=146, zisumeizhi=146,
         meizifen=140, lvcha=140, wulong=140, fengli=140, tianju=140, qmei=140, huayingzi=140,
         jiangpian=146, lianwu=172, baixiang=130)
# 濃淡微調：gain 對比、lift 往亮拉。照片換掉以後多半要重調。
TUNE = dict(lianwu=dict(lift=.03), jiangpian=dict(lift=.04), meicu=dict(lift=.08), meijing=dict(lift=.08),
            lvcha=dict(lift=.05), wulong=dict(lift=.05), fengli=dict(lift=.05), qmei=dict(lift=.05), huayingzi=dict(lift=.05), tianju=dict(lift=.03))

def noise(w, h, cells, seed):
    """幾層放大的亂數疊起來，0..1"""
    r = random.Random(seed); acc = None; amp = 1; tot = 0
    for c in cells:
        n = (max(2, round(w / c) + 1), max(2, round(h / c) + 1))
        im = Image.frombytes('L', n, r.randbytes(n[0] * n[1])).resize((w, h), Image.BICUBIC)
        d = im.tobytes(); acc = [v * amp for v in d] if acc is None else [a + v * amp for a, v in zip(acc, d)]
        tot += amp; amp *= .6
    lo, hi = min(acc), max(acc); s = 1 / (hi - lo or 1)
    return [(v - lo) * s for v in acc]

def ss(a, b, x):
    x = (x - a) / (b - a); return 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)

def blur(L, r): return [v / 255 for v in L.filter(ImageFilter.GaussianBlur(r)).tobytes()]

STEPS = [(.10, .10), (.30, .17), (.50, .20), (.67, .22), (.82, .22)]      # 墨分五色：在哪個深度、加多少墨

def photo(im, w, h):
    """縮放照片：先把顏色往透明處推出去，邊緣才不會混進別的顏色。暗的地方稍微提亮，紙上才不會一團黑"""
    A = im.getchannel('A').point(lambda v: 255 if v > 200 else 0); acc = Image.new('RGBA', im.size, (0, 0, 0, 0)); acc.paste(im, (0, 0), A)
    for r in (2, 5, 12):
        pm = acc.convert('RGBa').filter(ImageFilter.GaussianBlur(r)).convert('RGBA')
        pm.putalpha(pm.getchannel('A').point(lambda v: 255 if v > 3 else 0)); pm.paste(acc, (0, 0), acc); acc = pm
    base = Image.new('RGB', im.size, (128, 128, 122)); base.paste(acc, (0, 0), acc)
    return base.resize((w, h), Image.LANCZOS).point([round(255 * (v / 255) ** .88) for v in range(256)] * 3).tobytes()

def ink(pid, color=True):
    im = Image.open(os.path.join(SRC, pid + '.webp')).convert('RGBA')
    im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
    w = W[pid] * 2; h = round(im.height * w / im.width); T = TUNE.get(pid, {}); seed = sum(map(ord, pid))
    # 先鋪在自己的邊緣色上再縮放，去背的邊才不會吃進黑或白
    base = Image.new('RGB', im.size, (128, 128, 122)); base.paste(im, (0, 0), im)
    rgb = base.resize((w, h), Image.LANCZOS); px = photo(im, w, h) if color else None; A = im.getchannel('A').resize((w, h), Image.LANCZOS)
    g = rgb.convert('L', matrix=(.36, .50, .14, 0))
    vals = sorted(v for v, a in zip(g.tobytes(), A.tobytes()) if a > 200); lo = vals[len(vals) // 60]; hi = vals[-len(vals) // 40]
    g = g.point(lambda v: max(0, min(255, round((v - lo) * 255 / max(60, hi - lo)))))
    soft = g.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.6))
    S, loc = [v / 255 for v in soft.tobytes()], blur(g, w * .12)
    d1, d2 = blur(g, .8), blur(g, 2.1)                                    # 細線：DoG
    al, ab = blur(A, .9), blur(A, 3.4); halo = blur(A, 9)
    pad = Image.new('L', (w + 24, h + 24)); pad.paste(A, (12, 12)); rim = blur(pad.filter(ImageFilter.GaussianBlur(1.8)).crop((12, 12, w + 12, h + 12)), 0)   # 補一圈空白，貼著圖邊的輪廓才勾得到
    wob, fib, grn = noise(w, h, (46, 20, 9), seed), noise(w, h, (30, 7, 3), seed + 1), noise(w, h, (3, 1.4), seed + 2)
    out = bytearray(w * h * 4); lift = T.get('lift', 0); gain = T.get('gain', 1)
    for i in range(w * h):
        a = al[i]; wb = wob[i] - .5
        if a < .01:
            v = halo[i] * .035 * (1 + wb)                                 # 輪廓外一點點水暈
            if v > .004: out[i * 4:i * 4 + 4] = bytes((74, 87, 92, round(v * 255)))
            continue
        lum = S[i] * .72 + (S[i] - loc[i]) * .55 + .28 * .55              # 壓掉整片光影，留局部明暗
        dep = 1 - min(1, max(0, (lum - .5) * gain + .5 + lift)) + wb * .13
        wash = .035
        for at, amt in STEPS: wash += amt * ss(at - .075, at + .075, dep)
        wash = wash * .72 + max(0, dep) * .78 * .28
        wash *= .9 + .26 * fib[i] + .16 * (grn[i] - .5)                   # 筆毛、紙紋
        ln = ss(.012, .075, d2[i] - d1[i]) * (.55 + .45 * ss(.25, .5, fib[i]))
        ed = max(0, min(1, (a - ab[i]) * 3.2 + ss(.5, .0, abs(a - .55)) * .45))   # 外輪廓勾線，粗細跟著雜訊走
        ed *= .35 + .85 * ss(.22, .62, fib[i] * .5 + wob[i] * .5)
        if color:                                                         # 彩色：照片原色，只在輪廓上勾墨
            th = .10 + .16 * ss(.25, .7, wob[i] * .6 + fib[i] * .4)       # 線的粗細跟著雜訊走
            e = max(0, 1 - (max(0, abs(rim[i] - .52) - th) / .14) ** 2) * (.5 + .3 * fib[i]) * ss(.3, .8, a); q = ss(.3, .8, a); j = i * 3
            out[i * 4:i * 4 + 4] = bytes([round(px[j + c] * (1 - e) + (30, 36, 40)[c] * e) for c in (0, 1, 2)] + [round(q * 255)])
            continue
        v = 1 - (1 - wash) * (1 - ln * .62) * (1 - ed * .78)
        v = min(.93, v) * ss(.0, .75, a)
        t = min(1, v * 1.15)                                              # 淡墨偏青灰，濃墨近黑
        out[i * 4:i * 4 + 4] = bytes((round(74 - 47 * t), round(88 - 56 * t), round(92 - 57 * t), round(v * 255)))
    im = Image.frombytes('RGBA', (w, h), bytes(out)); p = os.path.join(OUT, pid + '.webp')
    im.save(p, 'WEBP', quality=80 if color else 60, alpha_quality=80 if color else 72, method=6, exact=False)
    print(f'{pid:<11}{w}x{h}  {os.path.getsize(p) // 1024} KB'); return os.path.getsize(p)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    args = [x for x in sys.argv[1:] if x != '--ink']; col = '--ink' not in sys.argv
    ids = args or [p['id'] for p in json.load(open(os.path.join(ROOT, '_work', 'catalog', 'products.json'), encoding='utf-8'))]
    print('合計', sum(ink(i, col) for i in ids) // 1024, 'KB')
