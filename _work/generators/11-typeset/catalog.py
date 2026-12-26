#!/usr/bin/env python3
"""11 梅子排字的商品照。從專案根目錄執行：
_work/.venv/Scripts/python.exe _work/generators/11-typeset/catalog.py

讀 _work/catalog/cutouts/<id>.webp（去背），收掉毛邊、縮到網頁顯示尺寸的 2 倍，存成 11-typeset/img/<id>.webp，
再把 11-typeset/index.html 裡對應 <img> 的 width、height 改成新的數字。
換實拍照片：去背後用同樣檔名蓋掉 cutouts/ 裡的檔案，重跑這支就好。
有幾張合成照要先修（見 FIX），用檔案指紋認圖，換了照片就不會再修。"""
import hashlib, json, pathlib, re, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
sys.stdout.reconfigure(encoding='utf-8')

SRC = pathlib.Path('_work/catalog/cutouts')
SITE = pathlib.Path('11-typeset')
OUT = SITE / 'img'
# 最大顯示高度（px），main.js 的 TALL 也是這兩個數字。罐、袋 160，長瓶長盒 190。
# 不要再放大：照片是合成的，標籤小字放大後是亂碼。
SHOW = dict(cuimei=160, zisumei=160, mimei=160, meijing=150, meijiang=190, meicu=190, zisumeizhi=190,
            meizifen=160, lvcha=160, wulong=160, fengli=160, tianju=160, qmei=160, huayingzi=160,
            jiangpian=160, lianwu=160, baixiang=160)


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


def fix_meicu(im):
    """瓶身和紙盒的小字是亂碼，最下面那行還讀得出「釀造」（這兩個字不能出現）。換成標籤的底色。"""
    a, rgb = im.getchannel('A'), im.convert('RGB')
    light = rgb.filter(ImageFilter.RankFilter(17, 215)).filter(ImageFilter.GaussianBlur(3))      # 淺底深字：取亮的
    m = Image.new('L', im.size, 0)
    for box in [[(47, 1276), (140, 1285), (238, 1276), (238, 1301), (140, 1309), (47, 1300)],    # 瓶身最下面一行
                [(332, 1320), (568, 1332), (568, 1364), (332, 1352)],                            # 紙盒最下面一行
                [(54, 1098), (174, 1104), (174, 1134), (54, 1130)], [(336, 1070), (490, 1078), (490, 1113), (336, 1108)],
                [(220, 932), (240, 932), (240, 1060), (220, 1060)], [(366, 1406), (512, 1414), (512, 1452), (366, 1446)]]:
        m.paste(255, mask=soft(im.size, box, 1.2))
    out = Image.composite(light, rgb, m)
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


FIX = {'e55e7a556c2001a710702af103f7b31c08ded558': fix_meicu,
       'cfa61ca6117d0619d0aead382460a3d71b03459b': fix_meijing, '381002c20c0401a8dbdb989643809887f8ca8127': fix_qmei}


def edge(im):
    """深色底上，去背留下的白邊會很明顯。邊緣往內收一圈，再柔化。"""
    a = im.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7))
    im.putalpha(a)
    return im


def main():
    if not SRC.is_dir() or not SITE.is_dir():
        sys.exit('請從專案根目錄執行')
    OUT.mkdir(exist_ok=True)
    page = SITE / 'index.html'
    html = page.read_text(encoding='utf-8') if page.exists() else ''
    total = 0
    for p in json.loads(pathlib.Path('_work/catalog/products.json').read_text(encoding='utf-8')):
        i = p['id']
        im = Image.open(SRC / f'{i}.webp').convert('RGBA')
        fix = FIX.get(hashlib.sha1((SRC / f'{i}.webp').read_bytes()).hexdigest())
        im = edge(fix(im) if fix else im)
        im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 24 else 0).getbbox())
        h = min(im.height, SHOW[i] * 2)                      # 原圖不夠大就用原尺寸，不放大
        im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS) if h != im.height else im
        rgb = ImageEnhance.Brightness(im.convert('RGB')).enhance(1.06)
        rgb.putalpha(im.getchannel('A'))
        f = OUT / f'{i}.webp'
        rgb.save(f, 'WEBP', quality=82, alpha_quality=90, method=6)
        kb = f.stat().st_size / 1024
        total += kb
        html, n = re.subn(rf'(<img src="img/{i}\.webp" width=")\d+(" height=")\d+', rf'\g<1>{im.width}\g<2>{im.height}', html)
        print(f"{p['name']:<8}{i:<12}{im.width}x{im.height}  {h / SHOW[i]:.1f} 倍  {kb:.0f} KB{'' if n else '  （HTML 裡沒有這張）'}")
    if html:
        page.write_text(html, encoding='utf-8', newline='\n')
    print(f'合計 {total:.0f} KB')


main()
