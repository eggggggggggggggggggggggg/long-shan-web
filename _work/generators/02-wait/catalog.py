#!/usr/bin/env python3
"""02 等：把去背商品圖處理成「站在一條細線上」用的 webp。
從專案根目錄執行： _work/.venv/Scripts/python.exe _work/generators/02-wait/catalog.py

讀  _work/catalog/cutouts/<id>.webp（去背、PNG 或 WebP 都可以，改 SRC 就好）
寫  02-wait/img/<id>.webp
並更新 02-wait/index.html 裡每張 <img src="img/<id>.webp"> 的 width、height 和 --h、--f，
文字、順序、價格都不動。換成實拍照片時：放同名去背圖，重跑一次。

處理：補回去背誤挖的洞、抹掉錯字 → 邊緣收半個像素 → 高彩度壓低、往底色靠一點 → 縮到顯示高度的 2 倍（不放大）。"""
import os, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

sys.stdout.reconfigure(encoding='utf-8')
SRC, PHOTO, OUT, PAGE = '_work/catalog/cutouts', '_work/catalog/photos', '02-wait/img', '02-wait/index.html'
BG, INK = (0xDD, 0xE7, 0xE0), (21, 48, 42)          # 頁面底色、墨色
LUM = (.2126, .7152, .0722)

# id: (最大顯示高度 px, 線以下露出的比例)。線從物件底部後面穿過，圓底和透視的盒子才不會像浮著。
SIZE = {
    'cuimei': (224, .030), 'zisumei': (222, .030), 'mimei': (224, .030),
    'meijing': (118, .040),
    'meijiang': (338, .034), 'meicu': (338, .020), 'zisumeizhi': (338, .030),
    'meizifen': (170, .030), 'lvcha': (155, .030), 'wulong': (167, .030), 'fengli': (168, .030),
    'tianju': (170, .030), 'qmei': (170, .030), 'huayingzi': (171, .030),
    'jiangpian': (244, .018), 'lianwu': (224, .060), 'baixiang': (228, .026),
    'plum': (56, .040),
}

# 只對現在這批去背圖有效的修補。原圖尺寸不同（換了照片）就自動略過。
# patch：去背時被誤挖掉的地方，從有背景的原照片（放大 1.5 倍、位移量好）補回來。框裡一律變成不透明。
PATCH = {'meicu': ((727, 1471), (595, 440), (277, 818, 319, 1402)), 'zisumeizhi': ((726, 1479), (569, 439), (304, 1130, 340, 1252))}
# smudge：標籤上合成出來的錯字（梅精罐身那圈還帶著跟規格不合的數字）抹掉。dark=True 用周圍的深色蓋，False 只糊開。
SMUDGE = {
    'meijing': ((465, 355), True, [[(230, 293), (260, 306), (300, 315), (350, 319), (400, 315), (440, 304), (465, 290),
                                    (465, 320), (440, 333), (400, 343), (350, 347), (300, 343), (260, 332), (233, 318)]]),
    'meicu': ((727, 1471), False, [[(46, 1262), (244, 1258), (244, 1312), (46, 1318)], [(332, 1312), (572, 1314), (572, 1366), (332, 1364)]]),
}
# lid：Q梅的蓋子。封口貼紙垂下來的那一小段被去背切斷，只剩半截，沿蓋緣修掉；留在蓋面上的黃綠色收淡，跟旁邊六罐一致。
LID = {'qmei': ((541, 658), [(0, 0), (440, 0), (470, 18), (498, 31), (518, 44), (527, 57), (528, 78), (525, 92), (517, 100), (511, 106), (511, 658), (0, 658)], 106)}
# restack：前面的物件用多邊形圈出來，後面的往下移 dy，讓兩件站在同一個高度。
RESTACK = {
    'meijing': ((465, 355), 43, [(228, 147), (230, 128), (238, 114), (258, 102), (289, 94), (325, 89), (360, 89), (401, 95),
                                 (436, 104), (459, 119), (465, 137), (465, 355), (289, 355), (260, 344), (240, 324), (230, 300), (227, 240)]),
    'baixiang': ((305, 561), 90, [(116, 494), (117, 486), (128, 478), (139, 473), (139, 460), (150, 452), (168, 447), (200, 449), (215, 447),
                                  (240, 449), (262, 456), (276, 463), (305, 478), (305, 561), (170, 561), (140, 535), (120, 515)]),
}


def low(im):
    r, g, b = im.convert('RGB').split()
    return ImageChops.darker(ImageChops.darker(r, g), b)


def high(im):
    r, g, b = im.convert('RGB').split()
    return ImageChops.lighter(ImageChops.lighter(r, g), b)


def clean(pid, im):
    if pid in PATCH and im.size == PATCH[pid][0]:
        (dx, dy), (l, t, r, b) = PATCH[pid][1:]; ph = Image.open(f'{PHOTO}/{pid}.jpg').convert('RGBA')
        part = ph.crop((round((l + dx) / 1.5), round((t + dy) / 1.5), round((r + dx) / 1.5), round((b + dy) / 1.5))).resize((r - l, b - t), Image.BICUBIC)
        hole = im.crop((l, t, r, b)).getchannel('A').point(lambda v: 255 if v < 250 else 0).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
        im.paste(part, (l, t), hole); al = im.getchannel('A'); al.paste(255, (l, t, r, b)); im.putalpha(al)
    if pid in SMUDGE and im.size == SMUDGE[pid][0]:
        rgb, m = im.convert('RGB'), Image.new('L', im.size)
        for poly in SMUDGE[pid][2]: ImageDraw.Draw(m).polygon(poly, fill=255)
        soft = rgb.filter(ImageFilter.MinFilter(15)).filter(ImageFilter.GaussianBlur(5)) if SMUDGE[pid][1] else rgb.filter(ImageFilter.GaussianBlur(7))
        al = im.getchannel('A'); im = Image.composite(soft, rgb, m.filter(ImageFilter.GaussianBlur(2))).convert('RGBA'); im.putalpha(al)
    if pid in LID and im.size == LID[pid][0]:
        _, poly, y1 = LID[pid]; al = im.getchannel('A'); top = im.crop((0, 0, im.width, y1)).convert('RGB')
        green = ImageChops.subtract(top.getchannel('G'), top.getchannel('B')).point(lambda v: min(255, max(0, v - 14) * 9)).filter(ImageFilter.GaussianBlur(1))
        im.paste(Image.composite(satur(top, .22).point(lambda v: min(255, round(v * 1.1 + 8))), top, green), (0, 0))
        m = Image.new('L', (im.width * 4, im.height * 4)); ImageDraw.Draw(m).polygon([(x * 4, y * 4) for x, y in poly], fill=255)
        im.putalpha(ImageChops.multiply(al, m.resize(im.size, Image.LANCZOS)))
    if pid in RESTACK and im.size == RESTACK[pid][0]:
        _, dy, poly = RESTACK[pid]; w, h = im.size
        m = Image.new('L', (w * 4, h * 4)); ImageDraw.Draw(m).polygon([(x * 4, y * 4) for x, y in poly], fill=255)
        m = m.resize((w, h), Image.LANCZOS); al = im.getchannel('A')
        front, back = im.copy(), im.copy()
        front.putalpha(ImageChops.multiply(al, m)); back.putalpha(ImageChops.multiply(al, ImageChops.invert(m)))
        out = Image.new('RGBA', (w, h)); out.alpha_composite(back.crop((0, 0, w, h - dy)), (0, dy)); out.alpha_composite(front)
        im = out
    return im


def satur(rgb, s):
    """飽和度乘上 s，亮度不變"""
    m = []
    for i in range(3): m += [LUM[j] * (1 - s) + (s if i == j else 0) for j in range(3)] + [0]
    return rgb.convert('RGB', tuple(m))


def tone(im):
    rgb, al = im.convert('RGB'), im.getchannel('A')
    vivid = ImageChops.subtract(high(rgb), low(rgb))
    rgb = Image.composite(satur(rgb, .62), satur(rgb, .88), vivid)   # 越鮮豔壓越多：百香的綠袋、蓮霧的粉紅
    ch = []
    for i, c in enumerate(rgb.split()):
        k = (.5 + .5 * BG[i] / max(BG)) * .955                       # 半套底色的色偏；最黑的地方帶一點墨綠
        ch.append(c.point(lambda v, k=k, i=i: min(255, round(v * k + INK[i] * .045))))
    return Image.merge('RGBA', ch + [al])


def main():
    os.makedirs(OUT, exist_ok=True); page = open(PAGE, encoding='utf-8').read(); total = 0
    for pid, (h, foot) in SIZE.items():
        im = clean(pid, Image.open(f'{SRC}/{pid}.webp').convert('RGBA'))
        im = ImageOps.expand(im, 4)      # 原圖裁得剛剛好，補一圈透明邊才收得到最外面那排像素
        al = im.getchannel('A'); al = ImageChops.multiply(al, al.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6)))
        im.putalpha(al); im = im.crop(al.point(lambda v: 255 if v > 24 else 0).getbbox())
        H = min(im.height, h * 2); W = round(im.width * H / im.height)
        # 先乘上透明度再縮，邊緣才不會帶出背景色
        pm = im.convert('RGBa').resize((W, H), Image.LANCZOS).convert('RGBA')
        pm = tone(pm); f = f'{OUT}/{pid}.webp'; pm.save(f, quality=84, alpha_quality=92, method=6)
        kb = os.path.getsize(f) / 1024; total += kb
        def fix(m):
            t = re.sub(r'\bwidth="\d*"', f'width="{W}"', m.group(0)); t = re.sub(r'\bheight="\d*"', f'height="{H}"', t)
            return re.sub(r'--h:[\d.]*;--f:[\d.]*', f'--h:{h};--f:{round(h * foot, 1):g}', t)
        page, n = re.subn(rf'<img\b[^>]*src="img/{pid}\.webp"[^>]*>', fix, page)
        print(f'{pid:<11}{W}x{H}  顯示高 {h}  {kb:5.0f} KB  頁面上 {n} 處')
    open(PAGE, 'w', encoding='utf-8', newline='\n').write(page); print(f'合計 {total:.0f} KB')


if __name__ == '__main__':
    main()
