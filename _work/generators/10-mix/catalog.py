#!/usr/bin/env python3
"""10-mix 菜單看板的商品貼紙。從專案根目錄執行：
    _work/.venv/Scripts/python.exe _work/generators/10-mix/catalog.py
讀 _work/catalog/cutouts/<id>.webp（去背圖），做成有白色粗邊的貼紙，存到 10-mix/img/<id>.webp，
並把 10-mix/index.html 裡同一張圖的 width/height 一起更新。
換成實拍照片時：把去背圖用同樣檔名放回 cutouts/ 再跑一次。長寬比差很多的話，改下面 SIZE 的數字。"""
import os, re, sys
from math import cos, sin, pi
from PIL import Image, ImageChops, ImageEnhance, ImageFilter, ImageOps
sys.stdout.reconfigure(encoding='utf-8')
SRC, SITE = '_work/catalog/cutouts', '10-mix'
EDGE = 7      # 白邊寬度，畫面上的 px
SCALE = 2     # 檔案是顯示尺寸的幾倍
# 商品本體在電腦版的顯示尺寸（不含白邊）。同一種罐子固定寬度，蓋子才會一樣大；瓶子和袋子固定高度。
JAR, CAN = ('w', 150), ('w', 126)
SIZE = {'cuimei': JAR, 'zisumei': JAR, 'mimei': JAR, 'meijing': ('w', 184),
        'meijiang': ('h', 318), 'meicu': ('h', 318), 'zisumeizhi': ('h', 318),
        'meizifen': CAN, 'lvcha': CAN, 'wulong': CAN, 'fengli': CAN, 'tianju': CAN, 'qmei': CAN, 'huayingzi': CAN,
        'jiangpian': ('h', 236), 'lianwu': ('h', 216), 'baixiang': ('h', 238)}
# 去背沒切乾淨的地方：(左,上,右,下) 比例，這一塊直接擦掉
ERASE = {'qmei': [(.965, .16, 1, 1), (.90, .06, 1, .10), (.93, 0, 1, .07)]}


def dilate(a, r):
    """用圓形往外長 r 個 px"""
    out = a
    for k in (1, .55):
        for i in range(40):
            t = 2 * pi * i / 40
            m = Image.new('L', a.size, 0)
            m.paste(a, (round(r * k * cos(t)), round(r * k * sin(t))))
            out = ImageChops.lighter(out, m)
    return out


def sticker(im, w, h):
    e = EDGE * SCALE
    im = im.resize((w, h), Image.LANCZOS)
    rgb = im.convert('RGB').point([round(255 * (v / 255) ** .86) for v in range(256)] * 3)  # 暗部提亮一點，跟鮮豔的底色才搭
    rgb = ImageEnhance.Contrast(ImageEnhance.Color(rgb).enhance(1.14)).enhance(1.05)
    a = im.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))  # 吃掉一圈雜邊
    pad = e * 3
    mask = Image.new('L', (w + pad * 2, h + pad * 2), 0)
    mask.paste(a.point(lambda v: 255 if v > 110 else 0), (pad, pad))
    grow = e + 14  # 多長一點再縮回來：瓶子和盒子中間的縫、提把的洞會補成白色，跟真的貼紙一樣
    m = ImageOps.invert(dilate(ImageOps.invert(dilate(mask, grow)), grow - e))
    m = m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: max(0, min(255, (v - 112) * 8)))
    out = Image.new('RGBA', m.size, (255, 255, 255, 0))
    out.putalpha(m)
    body = Image.new('RGBA', m.size, (255, 255, 255, 0))
    body.paste(rgb, (pad, pad))
    ba = Image.new('L', m.size, 0)
    ba.paste(a, (pad, pad))
    flat = Image.composite(body.convert('RGB'), Image.new('RGB', m.size, (255, 255, 255)), ba)
    out = flat.convert('RGBA')
    out.putalpha(ImageChops.lighter(m, ba))
    return out.crop(out.getchannel('A').getbbox())


def main():
    os.makedirs(f'{SITE}/img', exist_ok=True)
    p = f'{SITE}/index.html'
    html = open(p, encoding='utf-8', newline='').read()
    total = 0
    for pid, (axis, px) in SIZE.items():
        im = Image.open(f'{SRC}/{pid}.webp').convert('RGBA')
        for l, t, r, b in ERASE.get(pid, []):
            W, H = im.size
            im.paste((0, 0, 0, 0), (round(l * W), round(t * H), round(r * W), round(b * H)))
        im = im.crop(im.getchannel('A').getbbox())
        k = px * SCALE / (im.width if axis == 'w' else im.height)
        s = sticker(im, round(im.width * k), round(im.height * k))
        f = f'{SITE}/img/{pid}.webp'
        s.save(f, quality=80, alpha_quality=90, method=6)
        kb = os.path.getsize(f) / 1024
        total += kb
        dw, dh = round(s.width / SCALE), round(s.height / SCALE)
        limit = 340 if s.height > s.width * 1.9 else 260
        print(f'{pid:<11}顯示 {dw}x{dh}  檔案 {s.width}x{s.height}  {kb:.0f} KB  原圖放大 {k:.2f} 倍{"  !! 太高" if dh > limit else ""}')
        html = re.sub(rf'(<img src="img/{pid}\.webp" width=")\d+(" height=")\d+', rf'\g<1>{dw}\g<2>{dh}', html)
    open(p, 'w', encoding='utf-8', newline='').write(html)
    print(f'合計 {total:.0f} KB')


main()
