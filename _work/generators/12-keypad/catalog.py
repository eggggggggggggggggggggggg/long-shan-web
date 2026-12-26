#!/usr/bin/env python3
"""12-keypad 的商品照和 17 顆商品鍵。從專案根目錄執行：
    _work/.venv/Scripts/python.exe _work/generators/12-keypad/catalog.py
1. 讀 _work/catalog/cutouts/<id>.webp（去背圖），縮成顯示尺寸的 2 倍，存到 12-keypad/img/<id>.webp。
2. 照 products.json 的順序，把 index.html 裡 <!-- keys --> 到 <!-- /keys --> 之間的 17 顆鍵重寫一次。
   改價錢、換品名、加減商品：改 products.json 再跑一次，然後重跑 fonts.py。
換成實拍照片：把去背圖用同樣檔名放回 cutouts/ 再跑一次。"""
import json, re, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
sys.stdout.reconfigure(encoding='utf-8')
SRC, SITE = '_work/catalog/cutouts', '12-keypad'
# 大螢幕上一顆鍵裡的顯示尺寸（px）。同一種罐子寬度一樣，蓋子才會一樣大；瓶子和盒子固定高度。
JAR, CAN = ('w', 104), ('w', 112)
SIZE = {'cuimei': JAR, 'zisumei': JAR, 'mimei': JAR, 'meijing': ('w', 134),
        'meijiang': ('h', 164), 'meicu': ('h', 164), 'zisumeizhi': ('h', 164),
        'meizifen': CAN, 'lvcha': CAN, 'wulong': CAN, 'fengli': CAN, 'tianju': CAN, 'qmei': CAN, 'huayingzi': CAN,
        'jiangpian': ('h', 156), 'lianwu': ('h', 156), 'baixiang': ('h', 160)}
# 四樣有做法的，另外出一張大一點的，放在說明那一段的大鍵上
BIG = {'cuimei': ('h', 180), 'zisumei': ('h', 180), 'meijing': ('w', 150), 'meijiang': ('h', 200)}
# 合成照標籤上的小字是亂碼（梅精罐底還讀得出錯的重量），先糊掉。每一塊是多邊形，座標是比例
BLUR = {'meijing': [[(.485, .80), (.60, .86), (.75, .885), (.88, .87), (1, .80), (1, .92), (.88, .965), (.75, .975), (.60, .95), (.485, .89)],
                    [(.20, .42), (.31, .40), (.31, .66), (.20, .70)], [(.41, .36), (.51, .34), (.51, .74), (.41, .76)]],
        'cuimei': [[(.83, .48), (1, .46), (1, .86), (.85, .86)], [(.04, .72), (.27, .75), (.27, .90), (.04, .86)], [(.27, .84), (.84, .82), (.84, .90), (.27, .90)], [(.60, .49), (.84, .48), (.84, .55), (.60, .56)], [(.05, .49), (.27, .50), (.27, .57), (.05, .56)]],
        'zisumei': [[(.81, .52), (1, .50), (1, .86), (.81, .87)], [(0, .70), (.17, .72), (.17, .84), (0, .80)], [(.22, .82), (.80, .80), (.80, .87), (.22, .87)], [(.56, .46), (.82, .46), (.82, .54), (.56, .54)]],
        'meijiang': [[(.05, .85), (.40, .86), (.40, .90), (.05, .89)], [(.45, .90), (.95, .90), (.95, .96), (.45, .96)], [(.46, .77), (.76, .77), (.76, .825), (.46, .825)], [(.06, .74), (.25, .74), (.25, .775), (.06, .775)]]}
ALT = {'jiangpian': '牛皮紙提袋', 'lianwu': '粉紅色紙盒', 'baixiang': '綠色夾鏈袋',
       'meijing': '深色圓罐和六角紙盒', 'meijiang': '玻璃瓶和長紙盒', 'meicu': '玻璃瓶和長紙盒', 'zisumeizhi': '玻璃瓶和長紙盒'}
# 去背沒切乾淨的地方：(左,上,右,下) 比例，直接擦掉
ERASE = {'qmei': [(.965, .16, 1, 1), (.90, .06, 1, .10), (.93, 0, 1, .07)]}


def load(pid):
    im = Image.open(f'{SRC}/{pid}.webp').convert('RGBA')
    a = im.getchannel('A')
    d = ImageDraw.Draw(a)
    for l, t, r, b in ERASE.get(pid, []):
        d.rectangle([l * im.width, t * im.height, r * im.width, b * im.height], fill=0)
    a = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7))
    rgb = im.convert('RGB').point([round(255 * (v / 255) ** .84) for v in range(256)] * 3)  # 縮到很小，暗部提亮才看得清楚
    out = ImageEnhance.Contrast(ImageEnhance.Color(rgb).enhance(1.12)).enhance(1.06).convert('RGBA')
    out.putalpha(a)
    return out.crop(a.getbbox())


def smudge(im, pid):
    rgb, a = im.convert('RGB'), im.getchannel('A')
    k = im.width / 300
    m = Image.new('L', im.size, 0)
    for poly in BLUR.get(pid, []):
        ImageDraw.Draw(m).polygon([(x * im.width, y * im.height) for x, y in poly], fill=255)
    soft = rgb.filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(5 * k))
    out = Image.composite(soft, rgb, m.filter(ImageFilter.GaussianBlur(2 * k))).convert('RGBA')
    out.putalpha(a)
    return out


def fit(im, spec):
    k, v = spec
    return (v, round(v * im.height / im.width)) if k == 'w' else (round(v * im.width / im.height), v)


def main():
    P = json.load(open('_work/catalog/products.json', encoding='utf-8'))
    li, size = [], {}
    for n, p in enumerate(P, 1):
        pid = p['id']
        im = smudge(load(pid), pid)
        w, h = fit(im, SIZE[pid])
        im.resize((w * 2, h * 2), Image.LANCZOS).save(f'{SITE}/img/{pid}.webp', quality=82, method=6)
        if pid in BIG:
            W, H = fit(im, BIG[pid])
            im.resize((W * 2, H * 2), Image.LANCZOS).save(f'{SITE}/img/{pid}-big.webp', quality=82, method=6)
            size[pid + '-big'] = (W, H)
        alt = ALT.get(pid) or p['pack']
        li.append(f'''      <li><button class="key" type="button" data-no="{n}" data-name="{p['name']}" data-price="{p['price']}">
        <span class="no">{n}</span><b class="nm{' nm6' if len(p['name']) > 5 else ''}">{p['name']}</b><span class="pr"><span class="vh">定價 </span>{p['price']} 元</span>
        <img class="im im-{pid}" src="img/{pid}.webp" width="{w}" height="{h}" alt="{alt}">
        <span class="qt" hidden></span></button></li>''')
        print(n, p['name'], w, h)
    f = f'{SITE}/index.html'
    s = open(f, encoding='utf-8').read()
    s, c = re.subn(r'(<!-- keys -->\n).*?(<!-- /keys -->)', lambda m: m[1] + '\n'.join(li) + '\n' + m[2], s, flags=re.S)
    for k, (W, H) in size.items():
        s = re.sub(rf'(src="img/{k}\.webp") width="\d*" height="\d*"', rf'\1 width="{W}" height="{H}"', s)
    open(f, 'w', encoding='utf-8', newline='\n').write(s)
    print('寫回 index.html' if c else '!! index.html 找不到 keys 標記', size)


if __name__ == '__main__':
    main()
