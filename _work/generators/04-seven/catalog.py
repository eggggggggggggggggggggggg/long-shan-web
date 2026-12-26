#!/usr/bin/env python3
"""04 七色的商品照。從專案根目錄執行：
_work/.venv/Scripts/python.exe _work/generators/04-seven/catalog.py

讀 _work/catalog/cutouts/<id>.webp（去背），裁掉透明邊、縮到網頁顯示尺寸的 2 倍，
存成 04-seven/img/<id>.webp，再把 04-seven/index.html 裡對應 <img> 的 width、height 改成新的數字。
換實拍照片：去背後用同樣檔名蓋掉 cutouts/ 裡的檔案，重跑這支就好，HTML 和 CSS 不用動。
有兩張 AI 合成照要先修（見 FIX），用檔案指紋認圖，換了照片就不會再修。"""
import hashlib, json, pathlib, re, sys
from PIL import Image, ImageDraw, ImageFilter
sys.stdout.reconfigure(encoding='utf-8')

SRC = pathlib.Path('_work/catalog/cutouts')
SITE = pathlib.Path('04-seven')
OUT = SITE / 'img'
# 網頁上最大的顯示高度（px），跟 style.css「8 價目」裡的上限一致。罐、袋不超過 260，長瓶長盒不超過 340。
SHOW = dict(cuimei=260, zisumei=260, mimei=260, meijing=200, meijiang=340, meicu=340, zisumeizhi=340,
            meizifen=205, lvcha=250, wulong=250, fengli=250, tianju=250, qmei=250, huayingzi=250,
            jiangpian=260, lianwu=250, baixiang=260)


def soft(size, points, blur):
    """用幾個點圍出一塊，邊緣柔化"""
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).polygon(points, fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur))


def fix_meijing(im):
    """罐身下緣那圈小字是亂碼，但讀得出「300公克」，跟梅精的 50 毫升對不上。換成罐身的底色。"""
    a = im.getchannel('A')
    plain = im.convert('RGB').filter(ImageFilter.RankFilter(13, 45)).filter(ImageFilter.GaussianBlur(3))
    band = [(230, 292), (252, 304), (280, 315), (330, 321), (380, 316), (424, 304), (462, 288),
            (464, 322), (434, 334), (396, 343), (332, 348), (276, 342), (246, 330), (230, 312)]
    out = Image.composite(plain, im.convert('RGB'), soft(im.size, band, 1.5))
    out.putalpha(a)
    return out


def fix_qmei(im):
    """蓋子上有一條黃綠色殘邊，右邊還垂下一小塊。去色，垂下的那塊擦掉。"""
    a = im.getchannel('A')
    grey = im.convert('L').point(lambda v: min(255, round(v * 1.04))).convert('RGB')
    out = Image.composite(grey, im.convert('RGB'), soft(im.size, [(0, 0), (541, 0), (541, 96), (0, 96)], 3))
    d = ImageDraw.Draw(a)
    d.polygon([(541, 60), (536, 78), (530, 92), (522, 100), (516, 118), (541, 118)], fill=0)
    d.polygon([(0, 94), (22, 104), (30, 110), (22, 134), (18, 150), (0, 150)], fill=0)
    out.putalpha(a.filter(ImageFilter.GaussianBlur(.6)))
    return out


FIX = {'cfa61ca6117d0619d0aead382460a3d71b03459b': fix_meijing, '381002c20c0401a8dbdb989643809887f8ca8127': fix_qmei}


def main():
    if not SRC.is_dir() or not SITE.is_dir():
        sys.exit('請從專案根目錄執行')
    OUT.mkdir(exist_ok=True)
    page = SITE / 'index.html'
    html = page.read_text(encoding='utf-8')
    total = 0
    for p in json.loads(pathlib.Path('_work/catalog/products.json').read_text(encoding='utf-8')):
        i = p['id']
        im = Image.open(SRC / f'{i}.webp').convert('RGBA')
        fix = FIX.get(hashlib.sha1((SRC / f'{i}.webp').read_bytes()).hexdigest())
        im = fix(im) if fix else im
        im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 24 else 0).getbbox())
        h = min(im.height, SHOW[i] * 2)                      # 原圖不夠大就用原尺寸，不放大
        im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS) if h != im.height else im
        f = OUT / f'{i}.webp'
        im.save(f, 'WEBP', quality=82, alpha_quality=90, method=6)
        kb = f.stat().st_size / 1024
        total += kb
        html, n = re.subn(rf'(<img src="img/{i}\.webp" width=")\d+(" height=")\d+', rf'\g<1>{im.width}\g<2>{im.height}', html)
        print(f"{p['name']:<8}{i:<12}{im.width}x{im.height}  {h / SHOW[i]:.1f} 倍  {kb:.0f} KB{'' if n else '  （HTML 裡沒有這張）'}")
    page.write_text(html, encoding='utf-8', newline='\n')
    print(f'合計 {total:.0f} KB')


main()
