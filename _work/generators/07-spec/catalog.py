#!/usr/bin/env python3
"""07 規格書：商品目錄的型錄小圖。從專案根目錄執行：
    _work/.venv/Scripts/python.exe _work/generators/07-spec/catalog.py
讀 _work/catalog/products.json 的 id，找 _work/catalog/cutouts/<id>.webp（去背），
輸出 07-spec/img/<id>.webp，每張都是同樣大小的透明畫布（224x252，網頁上顯示 112x126）。

- 每一樣都站在同一條地線上、左右置中。白底、細框、十字規線由 style.css 畫，不在圖裡。
- HEIGHT 是「在畫布上多高」，長瓶最高，罐子矮，梅精最矮。同一種容器用同一個數字。
  透明罐改用寬度對齊（CAN_W），因為每張照片裁切的高度略有不同，罐口寬度才是一致的。
- 換成實拍照片時：把新的去背圖用同樣檔名放進 cutouts/，再跑一次。"""
import json, pathlib, sys
from PIL import Image, ImageEnhance, ImageFilter

sys.stdout.reconfigure(encoding='utf-8')
ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC, OUT = ROOT / '_work/catalog/cutouts', ROOT / '07-spec/img'
W, H = 224, 252          # 顯示尺寸的 2 倍
GROUND = 245             # 地線的 y
CAN_W = 142              # 透明罐的寬
WIDTH = {'lvcha': 151}   # 這張的罐底裁得比較短，放寬一點，跟別罐一樣高
HEIGHT = {'cuimei': 184, 'zisumei': 184, 'mimei': 184, 'meijing': 122,
          'meijiang': 234, 'meicu': 234, 'zisumeizhi': 234,
          'jiangpian': 212, 'lianwu': 204, 'baixiang': 214}


def contact_shadow(alpha):
    """沿著每一直行的最低點畫一條貼地的影子，瓶和盒前後站也對得上。"""
    w, h = alpha.size
    px, m = alpha.load(), Image.new('L', (W, H), 0)
    mp, x0, y0 = m.load(), (W - w) // 2, GROUND - h
    for x in range(w):
        low = next((y for y in range(h - 1, -1, -1) if px[x, y] > 128), None)
        if low is None or low < h * .74:      # 提把、盒角不落地，不畫
            continue
        for y in range(low - 3, low + 5):
            if 0 <= y0 + y < H:
                mp[x0 + x, y0 + y] = 255
    return m.filter(ImageFilter.GaussianBlur(3.2)).point(lambda v: int(v * .5))


def main():
    OUT.mkdir(exist_ok=True)
    total = 0
    for p in json.loads((ROOT / '_work/catalog/products.json').read_text(encoding='utf-8')):
        im = Image.open(SRC / f"{p['id']}.webp").convert('RGBA')
        im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox())
        k = HEIGHT[p['id']] / im.height if p['id'] in HEIGHT else WIDTH.get(p['id'], CAN_W) / im.width
        w, h = round(im.width * k), round(im.height * k)
        im = im.resize((w, h), Image.LANCZOS)
        a = im.getchannel('A')
        rgb = im.convert('RGB').point(lambda v: round(255 * (v / 255) ** .86))   # 暗部提亮，深色梅子才看得出來
        rgb = ImageEnhance.Color(rgb).enhance(.96).filter(ImageFilter.UnsharpMask(1.1, 70, 2))
        cv = Image.new('RGBA', (W, H), (14, 51, 88, 0))
        cv.putalpha(contact_shadow(a))
        top = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        top.paste(rgb, ((W - w) // 2, GROUND - h))
        ta = Image.new('L', (W, H), 0); ta.paste(a, ((W - w) // 2, GROUND - h)); top.putalpha(ta)
        f = OUT / f"{p['id']}.webp"
        Image.alpha_composite(cv, top).save(f, quality=84, method=6, alpha_quality=90)
        total += f.stat().st_size
        print(f"{p['name']:<8}{w}x{h}  {f.stat().st_size // 1024} KB")
    print(f'合計 {total // 1024} KB')


main()
