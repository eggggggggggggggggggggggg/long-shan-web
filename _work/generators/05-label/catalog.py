#!/usr/bin/env python3
"""05-label 商品照 → 套色小標籤圖。從專案根目錄執行：
    _work/.venv/Scripts/python.exe _work/generators/05-label/catalog.py [id ...]
讀 _work/catalog/cutouts/*.webp（去背），輸出 05-label/img/<id>.webp（約 2 倍解析度，透明底）。
換成實拍照片時，把新的去背圖放回同一個檔名再跑一次即可；尺寸印在畫面上，寬高比變了要改 index.html 的 width/height。

做法跟真的套色印刷一樣：先算每個顏色要幾成的黃、朱紅、青綠、藏青（只准 0/25/50/75/100%），
各版用自己角度的網線切成網點，再錯開一點點疊印。最淺的黃印成平的米白底，不打網點，畫面才乾淨。
藏青是線條版，另外描出輪廓和字。"""
import sys, os, json, math
from PIL import Image, ImageChops as C, ImageFilter as F, ImageEnhance as E, ImageOps
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
SRC, OUT = os.path.join(ROOT, '_work', 'catalog', 'cutouts'), os.path.join(ROOT, '05-label', 'img')
INK = {'y': (255, 198, 43), 'r': (219, 51, 35), 't': (0, 127, 118), 'n': (21, 36, 94)}   # 跟 style.css 的 --y --r --t --n 一樣
CREAM = (255, 238, 196)   # 米白：黃版 25% 的地方
# id: (顯示寬 px, 亮部提高 gamma, 飽和度, 對比)。同一種罐子寬度相同，大小才合理
SPEC = {
    'cuimei': (150, .84, 1.7, 1.12), 'zisumei': (152, .74, 2.3, 1.10), 'mimei': (150, .82, 1.5, 1.12),
    'meijing': (204, .72, 1.5, 1.15),
    'meijiang': (151, .92, 1.45, 1.12), 'meicu': (161, .82, 1.8, 1.12), 'zisumeizhi': (160, .74, 2.3, 1.10),
    'meizifen': (126, .86, 1.5, 1.12), 'lvcha': (126, .58, 1.7, 1.12), 'wulong': (126, .62, 1.7, 1.12), 'fengli': (126, .56, 1.7, 1.12),
    'tianju': (126, .66, 1.7, 1.12), 'qmei': (126, .58, 1.7, 1.12), 'huayingzi': (126, .62, 1.7, 1.12),
    'jiangpian': (146, .92, 1.6, 1.10), 'lianwu': (170, .90, 1.5, 1.10), 'baixiang': (133, .84, 1.35, 1.10),
}
# 罐身上的毛筆品名：框出每個字（佔去背圖寬高的比例），字周圍的網點挖掉，才不會糊成一團。換照片要重新框
NAME = {
    'cuimei': [(.34, .635, .545, .735), (.53, .70, .72, .81)],
    'zisumei': [(.32, .58, .46, .685), (.44, .685, .565, .765), (.565, .66, .745, .76)],
    'mimei': [(.475, .615, .62, .735), (.61, .695, .80, .81)],
}
VIOLET = {'zisumei', 'zisumeizhi'}   # 紫色只有朱紅加藏青湊得出來，朱紅版要夠重，不然會發灰
W = 4            # 工作解析度：1 css px = 4 px，最後縮成 2 倍圖
PITCH = 3.7      # 網線間距（css px）
OUTLINE = 2.3    # 輪廓線粗（css px）
DROP = (2.6, 2.6)  # 輪廓線往右下的厚度，跟標籤美術字同一套
SHIFT = {'y': (-1.0, .7), 'r': (.8, -.5), 't': (.3, .9)}   # 套印錯位（css px），藏青版當基準
ANGLE = {'y': 0, 'r': 15, 't': 45, 'n': 75}
LV = (0, .25, .5, .75, 1)

def lut():
    """RGB → 四版網點面積。像人工分色：先把顏色提亮，用黃、紅、青綠湊出色相；暗的地方才交給藏青版。"""
    combos = []
    for y in LV:
        for r in LV:
            for t in LV:
                for n in (0, .25, .5):
                    if t and r and t + r > 1: continue               # 紅綠疊太多會變泥巴
                    c = [1, 1, 1]
                    for k, a in zip('yrtn', (y, r, t, n)):
                        for i in range(3): c[i] *= (CREAM[i] / 255 if k == 'y' and a == .25 else 1 - a * (1 - INK[k][i] / 255))
                    combos.append((c[0], c[1], c[2], .003 * (r + t) + .012 * (r > 0 and t > 0) + .004 * (r == .25), (y, r, t, n)))
    S = 17; tab = []
    for b in range(S):
        for g in range(S):
            for r in range(S):
                R, G, B = r / 16, g / 16, b / 16; V = max(R, G, B); L = .30 * R + .59 * G + .11 * B
                up = (1 - (1 - V) * .42) / V if V > .02 else 1
                R, G, B = (R * up, G * up, B * up) if V > .02 else (.58, .58, .58)
                violet = B > G + .03 and R > G + .02 and B > R * .82
                pt, pn, pr = (.05 if R > G + .05 else 0), (0 if violet else .06), (.04 if G > R - .02 else 0)
                if violet: R, G, B = R * .90, G * .84, B
                best = min(combos, key=lambda c: .30 * (c[0] - R) ** 2 + .50 * (c[1] - G) ** 2 + .20 * (c[2] - B) ** 2 + .42 * ((c[0] - c[1]) - (R - G)) ** 2 + .30 * ((c[1] - c[2]) - (G - B)) ** 2 + c[3] + pt * c[4][2] + pn * c[4][3] + pr * c[4][1])
                y, r_, t, n = best[4]; dark = max(0, min(1 if L < .15 else .78, (.46 - L) / .28))
                tab += [y, r_, t, max(n, dark)]
    return F.Color3DLUT(S, tab, channels=4, target_mode='CMYK')

def screen(size, angle, pitch):
    """圓網點的門檻圖：值越小越先著墨。"""
    p = max(8, round(pitch)); cell = []
    for j in range(p):
        for i in range(p):
            u, v = (i + .5) / p * 2 * math.pi, (j + .5) / p * 2 * math.pi
            cell.append((2 - math.cos(u) * -1 - math.cos(v) * -1) + 1e-6 * (i * 7 + j * 13))
    rank = {q: k for k, q in enumerate(sorted(range(p * p), key=lambda q: cell[q]))}
    im = Image.new('L', (p, p)); im.putdata([int(4 + 246 * rank[q] / (p * p - 1)) for q in range(p * p)])
    D = int(math.hypot(*size)) + 2 * p; D += D % 2
    big = Image.new('L', (D, D)); big.paste(im, (0, 0)); s = p
    while s < D:
        big.paste(big.crop((0, 0, min(s, D - s), D)), (s, 0)); s *= 2
    s = p
    while s < D:
        big.paste(big.crop((0, 0, D, min(s, D - s))), (0, s)); s *= 2
    big = big.rotate(angle, Image.BICUBIC); x, y = (D - size[0]) // 2, (D - size[1]) // 2
    return big.crop((x, y, x + size[0], y + size[1]))

def ink(tone, scr):
    """網點面積 > 門檻 的地方著墨；整成 5 階，最淺和最深直接留白或實地。"""
    q = tone.point(lambda v: 0 if v < 34 else 66 if v < 96 else 122 if v < 160 else 178 if v < 222 else 255)
    return C.subtract(q, scr).point(lambda v: 255 if v > 0 else 0)

def grow(mask, r):
    """把遮罩往外推 r px，圓角。"""
    return mask.filter(F.GaussianBlur(r)).point(lambda v: 255 if v > 20 else 0) if r > 1 else mask

def moved(im, d): return C.offset(im, 0, 0) if d == (0, 0) else im.transform(im.size, Image.AFFINE, (1, 0, -d[0], 0, 1, -d[1]))

def make(pid, L3):
    w, gam, sat, con = SPEC[pid]
    src = Image.open(os.path.join(SRC, pid + '.webp')).convert('RGBA')
    pad = int((OUTLINE + max(DROP) + 1.5) * W)
    iw, ih = w * W, round(w * W * src.height / src.width); size = (iw + 2 * pad, ih + 2 * pad)
    # 去背邊緣先往外補色，縮放時才不會吃到黑邊
    base = Image.new('RGB', src.size, (255, 255, 255)); rgb = src.convert('RGB'); a = src.getchannel('A')
    solid = a.point(lambda v: 255 if v > 200 else 0); base.paste(rgb, (0, 0), solid)
    for r in (2, 4, 8, 16):
        bl = Image.merge('RGBA', (*base.split(), solid)); prem = [C.multiply(c, solid).filter(F.GaussianBlur(r)) for c in base.split()]; am = solid.filter(F.GaussianBlur(r))
        fill = Image.merge('RGB', [c for c in prem]); filled = am.point(lambda v: 255 if v > 90 else 0)
        base.paste(fill, (0, 0), C.subtract(filled, solid)); solid = C.lighter(solid, filled)
    im = Image.new('RGB', size, (255, 255, 255)); im.paste(base.resize((iw, ih), Image.LANCZOS), (pad, pad))
    mask = Image.new('L', size, 0); mask.paste(a.resize((iw, ih), Image.LANCZOS), (pad, pad))
    mask = mask.filter(F.GaussianBlur(W * .7)).point(lambda v: 255 if v > 118 else 0)
    # 色版：抹掉細節、整理階調
    tone = ImageOps.autocontrast(im, cutoff=(.4, .4), mask=mask) if con else im
    tone = tone.point(lambda v: round(255 * (v / 255) ** gam)); tone = E.Contrast(tone).enhance(con); tone = E.Color(tone).enhance(sat)
    flat = tone.filter(F.MedianFilter(7)).filter(F.MedianFilter(7)).filter(F.GaussianBlur(W * .8))
    y, r, t, n = flat.filter(L3).split()
    if pid in VIOLET:
        R_, G_, B_ = flat.split(); pur = C.subtract(C.darker(R_, B_), G_).point(lambda v: 255 if v > 8 else 0)
        r = C.lighter(r, C.multiply(pur, Image.new('L', size, 150))); y = C.subtract(y, pur); t = C.subtract(t, pur)
    # 線條版：比周圍暗的細節（字、摺痕、梅子的皺紋）描成實線
    g = tone.convert('L'); near = g.filter(F.GaussianBlur(W * 2.6)); d = C.subtract(near, g.filter(F.GaussianBlur(W * .32)))
    line = d.point(lambda v: 255 if v > 26 else 0).filter(F.GaussianBlur(1.6)).point(lambda v: 255 if v > 132 else 0)
    faint = C.multiply(d.point(lambda v: 255 if v > 9 else 0), near.point(lambda v: 255 if v > 214 else 0)).filter(F.GaussianBlur(2)).point(lambda v: 255 if v > 140 else 0)   # 白蓋子上的圈，淡但要看得到
    line = C.lighter(line, faint)
    plates = {}
    for k, ch in zip('yrtn', (y.point(lambda v: 0 if v < 96 else v), r, t, n)): plates[k] = ink(ch, screen(size, ANGLE[k], PITCH * W))
    # 比周圍亮的細節（深底上的白字、反光）在藏青版留白
    hi = C.subtract(g.filter(F.GaussianBlur(W * .32)), near).point(lambda v: 255 if v > 38 else 0).filter(F.GaussianBlur(1.6)).point(lambda v: 255 if v > 132 else 0)
    for k in 'yrtn': plates[k] = C.subtract(plates[k], hi)
    if pid in NAME:
        box = Image.new('L', size, 0)
        for x0, y0, x1, y1 in NAME[pid]: box.paste(255, (pad + round(x0 * iw), pad + round(y0 * ih), pad + round(x1 * iw), pad + round(y1 * ih)))
        raw = im.convert('L').filter(F.GaussianBlur(W * .22)); word = C.subtract(raw.filter(F.GaussianBlur(W * 7)), raw).point(lambda v: 255 if v > 34 else 0)
        word = C.multiply(word.filter(F.GaussianBlur(1.4)).point(lambda v: 255 if v > 128 else 0), box); halo = C.multiply(grow(word, W * 1.8), mask)
        for k in 'yrtn': plates[k] = C.subtract(plates[k], halo)
        line = C.lighter(C.subtract(line, halo), word)
    key = C.multiply(C.lighter(plates['n'], line), mask)
    paper = Image.new('RGB', size, (255, 255, 255))
    paper.paste(CREAM, (0, 0), moved(C.multiply(C.subtract(y.point(lambda v: 255 if v > 34 else 0), hi), mask), tuple(round(v * W) for v in SHIFT['y'])))
    for k in 'yrt':
        p = moved(C.multiply(plates[k], mask), tuple(round(v * W) for v in SHIFT[k]))
        paper = C.multiply(paper, Image.composite(Image.new('RGB', size, INK[k]), Image.new('RGB', size, (255, 255, 255)), p))
    paper.paste(INK['n'], (0, 0), key)
    out = grow(mask, OUTLINE * W); drop = out
    for i in range(1, 9): drop = C.lighter(drop, moved(out, tuple(round(v * W * i / 8) for v in DROP)))
    full = Image.new('RGB', size, INK['n']); body = C.lighter(mask, C.lighter(*[C.multiply(moved(mask, tuple(round(v * W) for v in SHIFT[k])), out) for k in 'yt']))
    full.paste(paper, (0, 0), body)
    rgba = Image.merge('RGBA', (*full.split(), drop)); o = (round(size[0] / 2), round(size[1] / 2))
    prem = Image.new('RGB', size, INK['n']); prem.paste(full, (0, 0), drop)
    small = prem.resize(o, Image.LANCZOS); al = drop.resize(o, Image.LANCZOS); small.putalpha(al)
    os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, pid + '.webp'); small.save(f, quality=80, method=6, alpha_quality=90)
    print(f'{pid:11} width="{o[0]}" height="{o[1]}"  顯示 {o[0] // 2}x{o[1] // 2}  {os.path.getsize(f) // 1024} KB')
    return os.path.getsize(f)

if __name__ == '__main__':
    ids = sys.argv[1:] or [p['id'] for p in json.load(open(os.path.join(ROOT, '_work', 'catalog', 'products.json'), encoding='utf-8'))]
    L3 = lut(); print('合計', sum(make(i, L3) for i in ids) // 1024, 'KB')
