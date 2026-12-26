#!/usr/bin/env python3
"""把目錄的去背照轉成農民曆廣告那種單色網點圖，輸出到 01-almanac/img/。

從專案根目錄執行：
  _work/.venv/Scripts/python.exe _work/generators/01-almanac/catalog.py           全部重做
  _work/.venv/Scripts/python.exe _work/generators/01-almanac/catalog.py cuimei    只做一張
  加 --sheet 會另外存一張總覽 _work/tmp/01-almanac/halftone.png

換實拍照片：把去背的檔案（透明底 webp 或 png）放進 _work/catalog/cutouts/，檔名照 products.json 的 id，
重跑這支就好。index.html 裡那張 img 的 width、height 會自動跟著改，其他內容不動。
綠墨、紅墨、顯示高度、明暗都在下面的 ITEMS。只用到 Pillow。"""
import json, math, os, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
SRC = os.path.join(ROOT, '_work', 'catalog', 'cutouts')
OUT = os.path.join(ROOT, '01-almanac', 'img')
INK = {'r': (0xc4, 0x16, 0x1c), 'g': (0x0c, 0x4a, 0x35)}   # style.css 的 --red、--green
PAPER = (0xfa, 0xdf, 0xe2)

X2 = 2        # 圖檔是顯示尺寸的 2 倍
SS = 3        # 先用 3 倍算網點再縮，邊緣才不會鋸齒
TILE = 8      # 網目：圖檔上每 8px 一個循環（45 度，點距約 2.8 個 CSS px）
PAD, TOP = 5, 2   # 左右、上面留給輪廓線和影子的空間（CSS px）；下面不留，罐底直接踩在格線上

# id: 顯示高度(CSS px), gamma（越大越亮）
ITEMS = {
    'cuimei': (174, 1.3), 'zisumei': (174, 1.35), 'mimei': (174, 1.3), 'meijing': (86, 1.35),
    'meijiang': (232, 1.2), 'meicu': (232, 1.3), 'zisumeizhi': (232, 1.4),
    'meizifen': (136, 1.25), 'lvcha': (136, 1.35), 'wulong': (136, 1.35), 'fengli': (136, 1.4),
    'tianju': (136, 1.3), 'qmei': (136, 1.35), 'huayingzi': (136, 1.35),
    'jiangpian': (180, 1.1), 'lianwu': (148, 1.1), 'baixiang': (184, 1.15),
}


def screen(n):
    """45 度圓點網屏。用排名當門檻，灰階和墨量才會成正比。"""
    v = {(x, y): math.cos(2 * math.pi * (x + .5) / n) * math.cos(2 * math.pi * (y + .5) / n) for x in range(n) for y in range(n)}
    t = Image.new('L', (n, n))
    for i, k in enumerate(sorted(v, key=v.get)):
        t.putpixel(k, round(8 + (i + .5) / (n * n) * 239))   # 留一點頭尾，沒有墨的地方才會全空
    return t


def tiled(t, size):
    im = Image.new('L', size)
    for y in range(0, size[1], t.height):
        for x in range(0, size[0], t.width):
            im.paste(t, (x, y))
    return im


def load(pid):
    im = Image.open(os.path.join(SRC, pid + '.webp')).convert('RGBA')
    im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 40 else 0).getbbox())
    if pid == 'lvcha' and im.width / im.height > .88:
        # 綠茶梅的原照罐底埋在青苔裡，罐子會矮一截。標籤以下借烏龍茶梅那張（同一款罐子）補齊。
        # 換成實拍照以後比例正常，這段會自動跳過。
        base = Image.open(os.path.join(SRC, 'wulong.webp')).convert('RGBA')
        base = base.crop(base.getchannel('A').point(lambda a: 255 if a > 40 else 0).getbbox())
        base = base.resize((im.width, round(base.height * im.width / base.width)), Image.LANCZOS)
        cut = Image.new('L', im.size, 0)
        w, h = im.size
        ImageDraw.Draw(cut).polygon([(0, 0), (w, 0)] + [(w - x, h * .845 + h * .072 * math.sin(math.pi * x / w)) for x in range(0, w + 1, 4)], fill=255)
        mask = ImageChops.multiply(cut.filter(ImageFilter.GaussianBlur(1.2)), im.getchannel('A'))
        body = base.copy()
        body.paste(im, (0, 0), mask)
        # 標籤以上只留綠茶梅自己的輪廓
        a = Image.new('L', base.size, 0)
        a.paste(im.getchannel('A'), (0, 0))
        low = Image.new('L', base.size, 0)
        ImageDraw.Draw(low).rectangle((0, round(h * .8), w, base.height), fill=255)
        body.putalpha(ImageChops.lighter(a, ImageChops.multiply(base.getchannel('A'), low)))
        im = body
    return im


def halftone(pid, ink):
    dh, gamma = ITEMS[pid]
    src = load(pid)
    dw = round(dh * src.width / src.height)
    k = X2 * SS
    w, h = dw * k, dh * k
    im = src.resize((w, h), Image.LANCZOS)
    W, H = (dw + 2 * PAD) * k, (dh + TOP) * k
    alpha = Image.new('L', (W, H), 0)
    alpha.paste(im.getchannel('A'), (PAD * k, TOP * k))
    solid = alpha.point(lambda a: 255 if a > 110 else 0)
    # 灰階：綠色頻道多一點，標籤底色會比較亮，字比較清楚
    r, g, b, a = im.split()
    grey = Image.blend(g, Image.merge('RGB', (r, g, b)).convert('L'), .4)
    grey = ImageOps.autocontrast(grey, cutoff=(1.5, 2), mask=a.point(lambda v: 255 if v > 200 else 0))
    lut = [round(255 * (i / 255) ** (1 / gamma)) for i in range(256)]
    grey = grey.point(lut)
    grey = grey.filter(ImageFilter.UnsharpMask(radius=w * .035, percent=45, threshold=0))   # 大塊明暗拉開
    grey = grey.filter(ImageFilter.UnsharpMask(radius=2.2 * SS, percent=170, threshold=0))    # 字和邊緣
    tone = Image.new('L', (W, H), 0)                                                             # 墨量 0–255
    tone.paste(ImageOps.invert(grey).point([round(6 + i * 236 / 255) for i in range(256)]), (PAD * k, TOP * k))
    # 腳下的影子：往右偏一點，只在貼著格線的地方，也用網點印
    shadow = ImageChops.offset(solid, 5 * k, 0).filter(ImageFilter.GaussianBlur(1.6 * k))
    ramp = Image.new('L', (1, H), 0)
    for y in range(H):
        t = max(0, 1 - (H - 1 - y) / (11 * k))
        ramp.putpixel((0, y), round(200 * t ** 1.3))
    shadow = ImageChops.multiply(shadow, ramp.resize((W, H)))
    tone = Image.composite(tone, shadow, solid)
    # 網點：墨量大於門檻的地方著墨
    thr = tiled(screen(TILE * SS), (W, H))
    dots = ImageChops.subtract(tone, thr, 1, 128).point(lambda v: max(0, min(255, (v - 128) * 12 + 128)))
    # 輪廓線
    th = round(1.1 * k) | 1
    line = ImageChops.subtract(solid.filter(ImageFilter.MaxFilter(3)), solid.filter(ImageFilter.MinFilter(th)))
    cov = ImageChops.lighter(dots, line).resize((W // SS, H // SS), Image.BOX)
    cov = cov.point(lambda v: min(255, round(v / 17) * 17))
    out = Image.new('RGBA', cov.size, INK[ink] + (0,))
    out.putalpha(cov)
    path = os.path.join(OUT, pid + '.webp')
    out.save(path, 'WEBP', lossless=True, quality=100, method=6, exact=True)
    return out, dw + 2 * PAD, dh + TOP, os.path.getsize(path)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    products = json.load(open(os.path.join(ROOT, '_work', 'catalog', 'products.json'), encoding='utf-8'))
    only = [a for a in sys.argv[1:] if not a.startswith('--')]
    page = os.path.join(ROOT, '01-almanac', 'index.html')
    html = open(page, encoding='utf-8').read()
    done, total = [], 0
    for i, p in enumerate(products):
        if only and p['id'] not in only:
            continue
        ink = 'rg'[i % 2]      # 紅綠輪流，格子表裡相鄰兩格就不會同色
        im, w, h, size = halftone(p['id'], ink)
        total += size
        # 照片比例變了，HTML 裡的寬高跟著改
        html = re.sub(rf'(src="img/{p["id"]}\.webp"[^>]*?) width="\d+" height="\d+" style="--w:\d+"', rf'\1 width="{w}" height="{h}" style="--w:{w}"', html)
        done.append(im)
        print(f"{p['name']:<8}\t{p['id']}.webp\t{'紅' if ink == 'r' else '綠'}墨\twidth=\"{w}\" height=\"{h}\"\t{size // 1024} KB")
    open(page, 'w', encoding='utf-8', newline='\n').write(html)
    print(f'{len(done)} 張，共 {total // 1024} KB')
    if '--sheet' in sys.argv:
        S = Image.new('RGB', (7 * 280, 3 * 500), PAPER)
        for i, im in enumerate(done):
            S.paste(im, (i % 7 * 280 + 5, i // 7 * 500 + 490 - im.height), im)
        d = os.path.join(ROOT, '_work', 'tmp', '01-almanac')
        os.makedirs(d, exist_ok=True)
        S.save(os.path.join(d, 'halftone.png'))
        S.resize((980, 750), Image.LANCZOS).save(os.path.join(d, 'halftone-1x.png'))
