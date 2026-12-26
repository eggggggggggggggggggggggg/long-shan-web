#!/usr/bin/env python3
"""05-label 在 2026-12-26 新增的美術字和圖（目錄標題、梅漿標籤、製造者、代工）。
借用 lib.py、art.py 的函式，字型改讀 _work/fonts-src/。只產生 SVG 片段，不會去動 index.html：
    _work/.venv/Scripts/python.exe _work/generators/05-label/art2026.py <名稱>   → 印出那一段 SVG"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.path.join(HERE, '..', '..', 'fonts-src', 'WDXLLubrifontTC.ttf')
ns = {'__name__': 'lib'}
src = open(os.path.join(HERE, 'lib.py'), encoding='utf-8').read().replace("'/work/fontsrc/ttf/WDXLLubrifontTC.ttf'", repr(FONT))
src += '\n' + open(os.path.join(HERE, 'art.py'), encoding='utf-8').read().replace('from lib import *', '')
exec(compile(src, 'art', 'exec'), ns)
globals().update({k: v for k, v in ns.items() if not k.startswith('__')})
ns['_k'] = 200          # 新的 id 從 w201 起，不跟原本的撞

# 「一」不能撐滿整格
_c['一'] = [[tuple((q[0], .40 + .20 * q[1]) if q else None for q in seg) for seg in c] for c in glyph('一')]

LG = '#A8BC2E'          # 黃疊網點青綠，原本青梅用的那個綠
def scallop_frame(x, y, w, h, st, r, a, b):
    """一圈圓點花邊。"""
    nx, ny = round(w / st), round(h / st); q = [(x + w * i / nx, y) for i in range(nx)] + [(x + w, y + h * i / ny) for i in range(ny)] + [(x + w - w * i / nx, y + h) for i in range(nx)] + [(x, y + h - h * i / ny) for i in range(ny)]
    d = ''.join('M' + pt(p) + 'h0' for p in q)
    return f'<path d="{d}" stroke="{a}" stroke-width="{n(r + 2.8)}" stroke-linecap="round" transform="translate(1.2,1.2)"/><path d="{d}" stroke="{b}" stroke-width="{n(r)}" stroke-linecap="round"/>'
def P(q, **k): return '<path d="M' + 'L'.join(pt(p) for p in q) + 'Z"' + ''.join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items()) + '/>'

# ---------- 目錄 ----------
def h_goods():
    """電腦一行、手機兩行。"""
    t = '十七樣一張看完'; w = 1180; h = 176; cw = 154
    cells = [(i * cw / w, (i + 1) * cw / w) for i in range(3)] + [((i * cw + 102) / w, ((i + 1) * cw + 102) / w) for i in range(3, 7)]
    comma = f'<path d="M508,128q22,-3 22,20q0,22 -26,34l-6,-9q15,-9 15,-19q-14,-2 -13,-13q1,-11 8,-13z" fill="{R}" stroke="{R}" stroke-width="13" stroke-linejoin="round" transform="translate(-3,3)"/><path d="M508,128q22,-3 22,20q0,22 -26,34l-6,-9q15,-9 15,-19q-14,-2 -13,-13q1,-11 8,-13z" fill="{Y}" transform="translate(-6,1)"/>'
    one = f'<svg class="lt one" viewBox="-8 -8 {w + 22} {h + 24}" aria-hidden="true">' + letters(warp(t, box(0, 0, w, h), cells=cells, gap=.09, seg=9), Y, R, 11, 5, 6) + comma + '</svg>'
    two = head(['十七樣', '一張看完'], 'lt two', 620, 190, Y, 24, R, [(24, 0), (0, 24)])
    return one + two
def h_order(): return head(['想訂哪樣', '打給農場'], 'lt', 560, 270, R, 22, N)
def h_more(): return head(['還有十三樣', '都在目錄裡'], 'lt', 640, 240, '#fff', 20, N)
def h_plums(): return head(['四張大的', '都撕得開'], 'lt', 620, 190, '#fff', 22, N, [(30, 0), (0, 30)])
def art_meijiang():
    s = art_d(); a = s.index('<defs><path id='); b = s.index('<g fill="#fff"><text class="st"')
    return s[:a] + letters(warp('梅漿', arch(76, 62, 248, 172, 66, -14), gap=.07), R, N, 11, 4, 5, (-1.5, -1.5)) + s[b:]

# ---------- 製造者 ----------
def tree(x, y, r):
    return f'<path d="M{n(x)},{n(y)}v{n(r * 1.35)}" stroke="{N}" stroke-width="{n(r * .3)}"/><circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{LG}"/><circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="url(#ht-t)"/><path d="M{n(x + r * .25)},{n(y - r * .95)}A{n(r)},{n(r)} 0 0 1 {n(x - r * .1)},{n(y + r)}A{n(r * 1.2)},{n(r * 1.2)} 0 0 0 {n(x + r * .25)},{n(y - r * .95)}Z" fill="{T}"/><circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="none" stroke="{N}" stroke-width="{n(max(3, r * .22))}"/>'
def mountain(q, peak, foot, ol=6):
    """一座山：亮面黃綠加網點，背光面青綠，藏青輪廓。peak→foot 是稜線。"""
    ridge = [peak] + foot; dark = [p for p in q if p[0] >= peak[0]]
    s = P(q, fill=LG) + P(q, fill='url(#ht-t)') + P([peak] + [p for p in dark if p != peak] + foot[::-1], fill=T)
    return s + P(q, fill='none', stroke=N, stroke_width=ol, stroke_linejoin='round') + '<path d="M' + 'L'.join(pt(p) for p in ridge) + f'" fill="none" stroke="{N}" stroke-width="{n(ol * .7)}" stroke-linejoin="round"/>'
def front_farm():
    s = f'<svg viewBox="0 0 600 440" aria-hidden="true"><rect width="600" height="440" fill="{T}"/>' + scallop_frame(16, 16, 568, 408, 18.9, 10.5, N, Y)
    s += f'<clipPath id="cf"><rect x="33" y="33" width="534" height="374"/></clipPath><rect x="30" y="30" width="540" height="380" fill="{N}"/><g clip-path="url(#cf)"><rect x="33" y="33" width="534" height="374" fill="{R}"/><path d="{rays(300, 260, 460, 26, 0, .5, .25)}" fill="{Y}"/>'
    s += '<g transform="translate(0,22)">' + mountain([(20, 330), (92, 238), (126, 262), (196, 176), (236, 214), (262, 200), (330, 330)], (196, 176), [(206, 226), (186, 262), (214, 330)])
    s += mountain([(270, 330), (338, 232), (366, 250), (430, 164), (474, 214), (500, 200), (580, 330)], (430, 164), [(420, 220), (448, 262), (424, 330)])
    s += mountain([(170, 340), (236, 262), (300, 196), (344, 250), (372, 244), (450, 340)], (300, 196), [(312, 250), (288, 290), (310, 340)]) + '</g>'
    # 前景坡地和梅樹
    s += f'<path d="M20,420V318Q150,286 300,312T580,300V420Z" fill="{Y}" stroke="{N}" stroke-width="6"/><path d="M20,420V318Q150,286 300,312T580,300V420Z" fill="url(#ht-t)" opacity=".55"/>'
    s += f'<path d="M330,410C316,384 420,372 404,352C392,338 330,336 344,318L356,317C350,330 424,336 436,352C448,374 380,384 420,410Z" fill="#fff" stroke="{N}" stroke-width="5" stroke-linejoin="round"/>'
    for x, y, r in [(70, 322, 11), (112, 314, 11), (154, 309, 11), (196, 308, 11), (238, 310, 11), (280, 314, 11), (482, 312, 11), (524, 308, 11), (62, 350, 15), (118, 342, 15), (174, 338, 15), (230, 340, 15), (286, 346, 15), (478, 344, 15), (534, 338, 15)]: s += tree(x, y, r)
    s += '</g>'
    s += letters(warp('龍山農場', arch(52, 46, 496, 142, 26, 18), gap=.08), '#fff', N, 13, 5, 6, (-2, -2))
    s += f'<rect x="150" y="372" width="300" height="50" fill="{N}"/><rect x="153" y="375" width="294" height="44" fill="#fff"/><rect x="150" y="377" width="294" height="44" fill="{Y}" {MUL}/><path d="{row("高雄六龜寶來", 168, 382, 262, 32, .12)}" fill="{N}"/>'
    return s + '</svg>'
def factory():
    """鋸齒屋頂的廠房，左下角在 (0,0)，寬 300、高約 150。"""
    s = ''
    # 兩支圓筒
    for x, h, c in [(238, 150, '#fff'), (284, 126, '#fff')]:
        s += f'<path d="M{x},0V{-h}A20,9 0 0 1 {x + 40},{-h}V0Z" fill="{c}"/><path d="M{x + 20},0V{-h - 8}A20,9 0 0 1 {x + 40},{-h}V0Z" fill="url(#ht-n)"/><path d="M{x},0V{-h}A20,9 0 0 1 {x + 40},{-h}V0ZM{x},{-h + 34}H{x + 40}M{x},{-h + 68}H{x + 40}" fill="none" stroke="{N}" stroke-width="5.5" stroke-linejoin="round"/>'
    for i in range(4):
        x = i * 60; s += f'<path d="M{x},-74V-122L{x + 60},-82V-74Z" fill="{R}" stroke="{N}" stroke-width="5.5" stroke-linejoin="round"/><path d="M{x + 8},-80V-106L{x + 26},-94V-80Z" fill="#fff"/>'
    s += f'<rect x="0" y="-78" width="240" height="78" fill="#fff"/><rect x="120" y="-78" width="120" height="78" fill="url(#ht-n)" opacity=".5"/><rect x="0" y="-78" width="240" height="78" fill="none" stroke="{N}" stroke-width="5.5"/>'
    for x in (16, 54, 170, 206): s += f'<rect x="{x}" y="-60" width="22" height="24" fill="{Y}" stroke="{N}" stroke-width="4.5"/><path d="M{x},-48h22M{x + 11},-60v24" stroke="{N}" stroke-width="2.6"/>'
    s += f'<rect x="94" y="-58" width="58" height="58" fill="{T}" stroke="{N}" stroke-width="5"/><path d="M94,-46h58M94,-34h58M94,-22h58M94,-10h58" stroke="{N}" stroke-width="2.6"/>'
    return s
def front_factory():
    s = f'<svg viewBox="0 0 600 440" aria-hidden="true"><rect width="600" height="440" fill="{R}"/>' + scallop_frame(16, 16, 568, 408, 18.9, 10.5, N, '#fff')
    s += f'<clipPath id="cg"><rect x="33" y="33" width="534" height="374"/></clipPath><rect x="30" y="30" width="540" height="380" fill="{N}"/><g clip-path="url(#cg)"><rect x="33" y="33" width="534" height="374" fill="{T}"/><path d="{rays(300, 300, 480, 26, 0, .5, .25)}" fill="#fff" opacity=".16"/>'
    s += f'<circle cx="300" cy="262" r="134" fill="{N}"/><circle cx="300" cy="262" r="129" fill="{Y}"/><path d="{rays(300, 262, 129, 26, 60, .5)}" fill="#fff" opacity=".55"/>'
    # 遠處矮丘
    s += f'<path d="M20,350V300Q90,262 160,296T300,300T450,292T580,304V350Z" fill="{LG}" stroke="{N}" stroke-width="6"/><path d="M20,350V300Q90,262 160,296T300,300T450,292T580,304V350Z" fill="url(#ht-t)"/>'
    s += f'<rect x="20" y="344" width="560" height="80" fill="{Y}"/><rect x="20" y="344" width="560" height="80" fill="url(#ht-r)" opacity=".5"/><rect x="20" y="341" width="560" height="6" fill="{N}"/>'
    s += f'<g transform="translate(138,350)"><use href="#fac"/></g>'
    for x, y, r in [(62, 326, 16), (100, 332, 13), (506, 328, 14), (542, 322, 18)]: s += tree(x, y, r)
    s += '</g>'
    s += letters(warp('七彩湖生技', arch(48, 46, 504, 142, 26, 18), gap=.08), Y, N, 13, 5, 6, (-2, -2))
    s += f'<rect x="190" y="372" width="220" height="50" fill="{N}"/><rect x="193" y="375" width="214" height="44" fill="#fff"/><path d="{row("高雄燕巢", 210, 382, 180, 32, .12)}" fill="{N}"/>'
    return s + '</svg>'
def h_makers(): return head(['製造者'], 'lt', 500, 170, '#fff', 0, N, [(18, 0)])

# ---------- 代工 ----------
def h_oem(): 
    return head(['要找人做梅子', '看這一頁'], 'lt', 900, 170, '#fff', 22, N, [(20, 0), (0, 20)])
def art_oem():
    s = f'<svg viewBox="0 0 680 430" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><rect width="680" height="430" fill="{N}"/><path d="{rays(340, 400, 720, 44, 0, .5, .25)}" fill="{Y}"/>'
    s += f'<rect y="352" width="680" height="78" fill="{T}"/><rect y="349" width="680" height="6" fill="{N}"/>'
    for x, y, r, sc in [(196, 330, 196, 1.2), (484, 330, -16, 1.2), (270, 276, 214, 1.0), (414, 276, -34, 1.0)]: s += use('lf', x, y, sc, r)
    for i, x, y, sc, r in [('p-green', 170, 356, .56, -14), ('p-ripe', 512, 356, .56, 12), ('p-green', 252, 338, .68, -8), ('p-ripe', 430, 338, .68, 8), ('p-mid', 340, 344, .82, 0)]: s += use(i, x, y, sc, r)
    s += letters(warp('梅子代工', arch(46, 30, 588, 214, 50, -34), gap=.07), '#fff', N, 16, 6, 7, (-2, -2))
    return s + '</svg>'
def art_blank():
    """一張還沒印品名的標籤。"""
    s = f'<svg viewBox="0 0 480 290" aria-hidden="true"><rect width="480" height="290" fill="{T}"/>' + scallop_frame(14, 14, 452, 262, 18.7, 9.6, N, Y)
    s += f'<rect x="28" y="28" width="424" height="234" fill="{N}"/><clipPath id="ck"><rect x="31" y="31" width="418" height="228"/></clipPath><g clip-path="url(#ck)"><rect x="31" y="31" width="418" height="228" fill="{R}"/><rect x="31" y="31" width="418" height="228" fill="url(#ht-n)" opacity=".28"/><path d="{star(240, 200, 270, 168, 22, .07, [1, .86, 1.08, .92, 1.04, .82, 1.1])}" fill="{N}"/><path d="{star(237, 198, 262, 162, 22, .07, [1, .86, 1.08, .92, 1.04, .82, 1.1])}" fill="{Y}"/>'
    s += use('lf', 132, 226, .7, 200) + use('lf', 352, 226, .7, -20) + use('p-green', 96, 218, .5, -12) + use('p-ripe', 388, 218, .5, 12) + use('p-green', 172, 222, .46, -4) + use('p-ripe', 312, 222, .46, 6) + use('p-mid', 241, 224, .56, 0) + '</g>'
    s += f'<rect x="60" y="58" width="368" height="112" fill="{N}"/><rect x="55" y="53" width="368" height="112" fill="#fff" stroke="{N}" stroke-width="4"/><rect x="66" y="64" width="346" height="90" fill="none" stroke="{N}" stroke-width="3" stroke-dasharray="9 7"/>'
    s += f'<path d="{row("這裡印你的品名", 82, 85, 314, 48, .12)}" fill="{N}"/>'
    return s + '</svg>'
def art_fac_small():
    return f'<svg viewBox="0 0 400 190" aria-hidden="true"><rect width="400" height="190" fill="{Y}"/><path d="{rays(200, 170, 330, 26, 0, .5, .25)}" fill="#fff"/><rect y="164" width="400" height="26" fill="{T}"/><rect y="161" width="400" height="6" fill="{N}"/><g transform="translate(36,170)"><use href="#fac"/></g></svg>'
def defs2(): return f'<g id="fac">{factory()}</g>'

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); print(globals()[sys.argv[1]]())
