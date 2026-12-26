#!/usr/bin/env python3
"""從目錄封面照裁出一顆一顆的青梅，做成 11-typeset/img/plums.webp（橫排一列，每格 96px，透明底）。
從專案根目錄執行： _work/.venv/Scripts/python.exe _work/generators/11-typeset/plums.py

換成老闆自己拍的青梅：照片蓋掉 SRC，下面 PLUMS 填每顆的中心和半徑（照片上的 px），重跑。
顆數要跟 main.js 開頭的 KINDS 一樣。"""
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
sys.stdout.reconfigure(encoding='utf-8')
SRC = '_work/catalog/photos/cover-plums.jpg'
OUT = '11-typeset/img/plums.webp'
CELL, BODY = 96, 92          # 一格多大、梅子本體多大
# (中心x, 中心y, 半徑x, 半徑y, 提亮)。圈要畫在果皮裡面一點，畫到外面會帶到黑邊，印在白紙上很明顯
PLUMS = [
    (382.7, 647.8, 73, 71, 1.24), (544.9, 795.5, 77, 76, 1.12), (754.7, 829.0, 78, 71, 1.10),
    (569.8, 964.5, 80, 82, 1.32), (287.3, 1015.4, 80, 80.5, 1.0), (987.4, 940.1, 82.5, 77, 1.18),
    (646.9, 596.4, 73.5, 70.5, 1.12), (779.2, 592.5, 63, 62.5, 1.10), (443.4, 494.9, 66.5, 65.5, 1.42),
    (1162.0, 1222.0, 82, 85, .97),
]


def cut(im, cx, cy, rx, ry, up):
    r = round(max(rx, ry)) + 6
    S = 4
    box = im.crop((round(cx) - r, round(cy) - r, round(cx) + r, round(cy) + r))
    m = Image.new('L', (r * 2 * S, r * 2 * S), 0)
    ImageDraw.Draw(m).ellipse(((r - rx) * S, (r - ry) * S, (r + rx) * S, (r + ry) * S), fill=255)
    m = m.resize(box.size, Image.LANCZOS)
    box = ImageEnhance.Color(ImageEnhance.Brightness(box).enhance(up)).enhance(1.16)
    # 下緣壓暗一點點，放在深色底上才有重量
    shade = Image.new('L', box.size, 0)
    ImageDraw.Draw(shade).ellipse((-r * .25, -r * .35, r * 1.95, r * 1.75), fill=255)
    shade = shade.filter(ImageFilter.GaussianBlur(r * .22))
    box = Image.composite(box, ImageEnhance.Brightness(box).enhance(.68), shade)
    box = box.point([round(255 * (v / 255) ** .9) for v in range(256)] * 3)
    box.putalpha(m)
    k = BODY / (2 * max(rx, ry))
    box = box.resize((round(box.width * k), round(box.height * k)), Image.LANCZOS)
    c = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    c.paste(box, ((CELL - box.width) // 2, (CELL - box.height) // 2))
    return c


def main():
    im = Image.open(SRC).convert('RGB')
    s = Image.new('RGBA', (CELL * len(PLUMS), CELL), (0, 0, 0, 0))
    for i, p in enumerate(PLUMS):
        s.paste(cut(im, *p), (i * CELL, 0))
    s.save(OUT, 'WEBP', quality=88, alpha_quality=95, method=6)
    print(f'{OUT} {s.size} {len(PLUMS)} 顆')


main()
