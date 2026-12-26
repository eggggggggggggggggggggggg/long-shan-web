#!/usr/bin/env python3
"""做三張圖。從專案根目錄執行： _work/.venv/Scripts/python.exe _work/generators/11-typeset/card.py
1. 11-typeset/img/pricecard.jpg  「存成圖片，傳給別人」下載的直式價目（A4 比例，深紫底）
2. 11-typeset/img/print.jpg      同一張的白底版，直接列印網頁時印這張
3. 11-typeset/img/tray.webp      關掉 JS 時盤子上的靜態梅子
品名、定價讀 _work/catalog/products.json。改了價錢或電話要重跑。"""
import io, json, pathlib, random, sys
sys.path[:0] = ['_work/tools', '_work/generators/11-typeset']
sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image
from playwright.sync_api import sync_playwright
from slot import slot
import glyphs

ROOT = pathlib.Path('.').resolve()
OUT = ROOT / '11-typeset/img'
KINDS = 10
C = 47.6
prods = json.loads((ROOT / '_work/catalog/products.json').read_text(encoding='utf-8'))


def plums(rows, pitch, c):
    R, out, k = random.Random(5), [], 0
    for r, t in enumerate(rows):
        x = 0
        for ch in t:
            pts, w, _ = glyphs.line(ch, {ch: (2.7 if ch == '1' else 5, 7)}, 0)
            for px, py in pts:
                z = c * R.uniform(1.04, 1.12); X, Y = (x + px) * c, (r * pitch + py) * c
                out.append((X, Y, z, R.randrange(KINDS), R.uniform(-23, 23)))
            x += w + 1
    sh = ''.join(f'<u style="left:{X - z * .42:.1f}px;top:{Y - z * .36:.1f}px;width:{z:.1f}px;height:{z:.1f}px"></u>' for X, Y, z, _, _ in out)
    pl = ''.join(f'<i style="left:{X - z / 2:.1f}px;top:{Y - z / 2:.1f}px;width:{z:.1f}px;height:{z:.1f}px;background-size:{z * KINDS:.1f}px {z:.1f}px;background-position:{-k * z:.1f}px 0;transform:rotate({a:.0f}deg)"></i>' for X, Y, z, k, a in out)
    return sh + pl, len(out)


def page(body, css, shadow):
    f = (ROOT / '_work/fonts-src').as_uri()
    return f'''<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:L;src:url({f}/CactusClassicalSerif.ttf)}}@font-face{{font-family:H;src:url({f}/NotoSansTC.ttf);font-weight:100 900}}
*{{box-sizing:border-box;margin:0;padding:0}}i,u{{position:absolute;display:block}}
i{{background-image:url({(OUT / 'plums.webp').as_uri()})}}u{{border-radius:50%;background:radial-gradient(circle,{shadow} 30%,transparent 70%)}}
{css}</style>{body}'''


def card(bg, fg, soft, rule, bar, barfg, border, shadow):
    p, n = plums(('07', '688', '2225'), 7.6, C)
    li = ''.join(f'<li><b>{i}</b><span>{x["name"]}</span><em>{x["price"]}</em></li>' for i, x in enumerate(prods, 1))
    css = f'''body{{width:1240px;height:1754px;background:{bg};color:{fg};font:500 27px/1.5 H;padding:58px 72px 0;position:relative}}
.t{{position:relative;height:{22.2 * C:.0f}px}}h1{{position:absolute;left:{12 * C:.0f}px;top:0;font:400 {3.5 * C:.0f}px/1 L}}
.v{{position:absolute;writing-mode:vertical-rl;font:400 {.76 * C:.0f}px/1.7 L}}
.c{{display:flex;align-items:center;justify-content:space-between;height:84px;margin:22px 0 14px;padding:0 28px;background:{bar};color:{barfg};border:{border};font:700 32px H}}.c b{{font-size:46px}}
ol{{list-style:none;columns:2;column-gap:52px;border-top:2px solid {rule}}}li{{display:flex;align-items:center;height:42px;border-bottom:2px solid {rule};break-inside:avoid;font-size:27px}}li b{{width:52px;font-weight:700}}li span{{flex:1}}li em{{font-style:normal;font-weight:700}}
.f{{display:flex;justify-content:space-between;margin-top:14px;font-size:22px;line-height:1.5;color:{soft}}}.f p:last-child{{text-align:right}}'''
    body = f'''<div class="t">{p}<h1>龍山<br>農場</h1><p class="v" style="left:{19.55 * C:.0f}px;top:{.2 * C:.0f}px;letter-spacing:.06em">高雄六龜寶來<br>種梅，做龍山梅</p><p class="v" style="right:{.1 * C:.0f}px;top:{7.9 * C:.0f}px">打給農場，<br>說品名和數量</p></div>
<div class="c"><span>打電話跟農場訂</span><b>07-688-2225</b></div><ol>{li}</ol>
<div class="f"><p>龍山梅 2026 年商品目錄，單位是元。<br>運費另計，以電話說的為準。</p><p>高雄市六龜區寶來里中正路140之8號<br>去之前請先來電</p></div>'''
    return page(body, css, shadow), n


def main():
    with slot(), sync_playwright() as pw:
        b = pw.chromium.launch(); tmp = ROOT / '_work/tmp/11-typeset/card.html'; tmp.parent.mkdir(parents=True, exist_ok=True)
        def shoot(html, w, h, **k):
            tmp.write_text(html, encoding='utf-8'); g = b.new_page(viewport={'width': w, 'height': h}); g.goto(tmp.as_uri()); g.evaluate('document.fonts.ready'); g.wait_for_timeout(700)
            if g.evaluate('document.documentElement.scrollHeight') > h: print('!! 內容超出', g.evaluate('document.documentElement.scrollHeight'), '>', h)
            im = Image.open(io.BytesIO(g.screenshot(**k))); g.close(); return im
        for name, a in {'pricecard': ('#3b1c3a', '#f6efe4', '#d5c3d1', '#6f4c6d', '#c6da5a', '#1d1424', '0', 'rgba(18,4,20,.6)'),
                        'print': ('#fff', '#1d1424', '#443a48', '#b9adb8', '#fff', '#1d1424', '4px solid #1d1424', 'rgba(40,30,20,.32)')}.items():
            html, n = card(*a); shoot(html, 1240, 1754).convert('RGB').save(OUT / f'{name}.jpg', quality=84, optimize=True, progressive=True)
            print(name, n, '顆', (OUT / f'{name}.jpg').stat().st_size // 1024, 'KB')
        t, n = plums(('07', '688', '2225'), 8, 48)
        im = shoot(page(t, 'body{background:transparent}', 'rgba(18,4,20,.6)'), 1104, 1104, omit_background=True)
        im.save(OUT / 'tray.webp', 'WEBP', quality=80, alpha_quality=85, method=6); print('tray', n, '顆', im.size, (OUT / 'tray.webp').stat().st_size // 1024, 'KB')
        b.close()


main()
