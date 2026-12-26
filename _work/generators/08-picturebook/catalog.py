#!/usr/bin/env python3
"""繪本的商品照：把去背圖剪成「厚紙剪貼」，輸出 webp 到 08-picturebook/img/，並把 index.html 裡的 width、height 改成新尺寸。
從專案根目錄執行：
    _work/.venv/Scripts/python.exe _work/generators/08-picturebook/catalog.py [品項id ...]
換成實拍照片時：把去背好的圖用同樣檔名放進 _work/catalog/cutouts/（id 見 products.json），重跑這支就好。
實拍以後 FIX 裡的修補都可以刪掉，那是為了修合成照片的毛病。"""
import sys, os, re, json, math
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
from art import rng, vnoise, resample, normals, area
SRC = f'{ROOT}/_work/catalog/cutouts'; SITE = f'{ROOT}/08-picturebook'; OUT = f'{SITE}/img'

# 電腦版的顯示高度（含白邊，px）。檔案存兩倍大。手機版在 style.css 用 --s 縮小。
SHOW = dict(cuimei=236, zisumei=236, mimei=236, meijing=140, meijiang=338, meicu=338, zisumeizhi=338,
            meizifen=206, lvcha=200, wulong=204, fengli=204, tianju=208, qmei=206, huayingzi=208,
            jiangpian=250, lianwu=232, baixiang=246)
PAPER = (255, 253, 246, 255); THICK = (214, 203, 178, 255)      # 白邊、紙的厚度
RIM = 16          # 白邊寬度（檔案像素，顯示時減半）
SS = 3            # 放大畫線再縮小，邊緣才平滑


def lid_green(im):
    """Q梅：蓋子上沾到後面盆栽的綠色，洗成蓋子的灰白，再切掉右邊多出來的一小塊葉子。"""
    w, h = im.size; al = im.getchannel('A'); y1 = int(h * .165)
    g = im.convert('L').point(lambda v: min(250, round(v * .62 + 88))).filter(ImageFilter.GaussianBlur(2.2)); g = Image.merge('RGB', (g, g, g))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rectangle([0, 0, w, y1], fill=255); m = m.filter(ImageFilter.GaussianBlur(9))
    im = Image.composite(g, im.convert('RGB'), m).convert('RGBA')
    ImageDraw.Draw(al).rectangle([int(w * .955), int(h * .1), w, int(h * .3)], fill=0); im.putalpha(al)
    return im


FIX = {'lvcha': lambda im: im.resize((im.width, round(im.height * 1.13)), Image.LANCZOS),   # 照片裡罐底被青苔擋住，補回高度
       'qmei': lid_green}


def biggest(mask):
    """只留最大的一塊，去掉去背剩下的碎屑。"""
    w, h = mask.size; m = mask.copy(); best = (0, None); n = 1; px = m.load()
    for y in range(0, h, 6):
        for x in range(0, w, 6):
            if px[x, y] == 255 and n < 250:
                ImageDraw.floodfill(m, (x, y), n); c = m.histogram()[n]
                if c > best[0]: best = (c, n)
                n += 1
    return m.point(lambda v: 255 if v == best[1] else 0)


def outline(mask):
    """沿著外緣走一圈，回傳一串點。"""
    w, h = mask.size; p = mask.load(); on = lambda x, y: 0 <= x < w and 0 <= y < h and p[x, y] > 127
    s = next((x, y) for y in range(h) for x in range(w) if on(x, y))
    D = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]; o = [s]; c = s; d = 6
    for _ in range(20000):
        for k in range(8):
            e = (d + 6 + k) % 8; q = (c[0] + D[e][0], c[1] + D[e][1])
            if on(*q): c, d = q, e; break
        if c == s: break
        o.append(c)
    return o


def rdp(p, tol):
    """把曲線變成一刀一刀的直線，像剪刀剪的。"""
    if len(p) < 3: return p
    (ax, ay), (bx, by) = p[0], p[-1]; L = math.hypot(bx - ax, by - ay) or 1e-9; k, m = 0, 0
    for i in range(1, len(p) - 1):
        d = abs((bx - ax) * (ay - p[i][1]) - (ax - p[i][0]) * (by - ay)) / L
        if d > m: k, m = i, d
    return rdp(p[:k + 1], tol)[:-1] + rdp(p[k:], tol) if m > tol else [p[0], p[-1]]


def cut(pid, seed):
    im = Image.open(f'{SRC}/{pid}.webp').convert('RGBA')
    if pid in FIX: im = FIX[pid](im)
    im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
    inner = SHOW[pid] * 2 - RIM * 2 - 4; im = im.resize((round(im.width * inner / im.height), inner), Image.LANCZOS)
    pad = RIM + 8; W, H = im.width + pad * 2, im.height + pad * 2
    a = Image.new('L', (W, H), 0); a.paste(im.getchannel('A').point(lambda v: 255 if v > 90 else 0), (pad, pad)); a = biggest(a)
    # 先撐大再縮回來，把瓶子和盒子之間的細縫填滿，最後留 RIM 這麼寬的邊
    big = a.resize((W // 2, H // 2)); g = 20
    ex = Image.new('L', (W // 2 + g * 2, H // 2 + g * 2), 0); ex.paste(big, (g, g))
    grow = lambda m, r: m.filter(ImageFilter.GaussianBlur(r * .62)).point(lambda v: 255 if v > 20 else 0)
    shut = ImageChops.invert(grow(ImageChops.invert(grow(ex, 15)), 15)); rim = grow(ImageChops.lighter(shut, ex), RIM / 2 + .5)
    pts = [((x - g) * 2 + 1, (y - g) * 2 + 1) for x, y in outline(rim)]
    # 稍微磨平，加一點手抖，再剪成一刀一刀
    r = rng(seed); p = resample(pts, 5, True); n = len(p)
    p = [tuple(sum(p[(i + k) % n][j] for k in range(-3, 4)) / 7 for j in (0, 1)) for i in range(n)]
    N = normals(p, True); s = 1 if area(p) > 0 else -1; e = vnoise(n, 11, r)
    p = [(x + s * nx * 1.7 * e[i], y + s * ny * 1.7 * e[i]) for i, ((x, y), (nx, ny)) in enumerate(zip(p, N))]
    h = n // 2; p = rdp(p[:h + 1], 1.5)[:-1] + rdp(p[h:] + p[:1], 1.5)[:-1]
    m = 6; big = Image.new('RGBA', ((W + m * 2) * SS, (H + m * 2) * SS), THICK[:3] + (0,)); d = ImageDraw.Draw(big)
    at = lambda dx, dy: [((x + m + dx) * SS, (y + m + dy) * SS) for x, y in p]
    d.polygon(at(1.5, 4), fill=THICK); d.polygon(at(0, 0), fill=PAPER)
    o = big.resize((W + m * 2, H + m * 2), Image.LANCZOS)
    im = ImageEnhance.Contrast(ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(1.08)).enhance(1.07)).enhance(1.04)
    im.putalpha(ImageChops.multiply(im.getchannel('A'), a.crop((pad, pad, pad + im.width, pad + im.height)).filter(ImageFilter.GaussianBlur(1)).point(lambda v: max(0, min(255, (v - 60) * 2)))))
    o.alpha_composite(im, (pad + m, pad + m)); o = o.crop(o.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())
    o = o.resize((round(o.width * SHOW[pid] * 2 / o.height), SHOW[pid] * 2), Image.LANCZOS)
    o.save(f'{OUT}/{pid}.webp', quality=80, method=6, alpha_quality=90); return o.size


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); P = [x['id'] for x in json.load(open(f'{ROOT}/_work/catalog/products.json', encoding='utf-8'))]
    want = sys.argv[1:] or P; html = open(f'{SITE}/index.html', encoding='utf-8').read(); total = 0
    for pid in want:
        w, h = cut(pid, 500 + P.index(pid)); kb = os.path.getsize(f'{OUT}/{pid}.webp') // 1024; total += kb
        html = re.sub(rf'(src="img/{pid}\.webp"[^>]*?width=")\d+(" height=")\d+', rf'\g<1>{w}\g<2>{h}', html)
        print(f'{pid:<12}{w}x{h}  {kb} KB')
    open(f'{SITE}/index.html', 'w', encoding='utf-8', newline='\n').write(html); print(f'合計 {total} KB')
