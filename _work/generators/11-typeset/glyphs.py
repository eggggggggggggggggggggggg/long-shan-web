#!/usr/bin/env python3
"""算出每個數字要把青梅放在哪裡，寫進 11-typeset/main.js 的 G（兩行 GLYPHS 標記中間）。
從專案根目錄執行： _work/.venv/Scripts/python.exe _work/generators/11-typeset/glyphs.py [--sheet]
--sheet 另外存預覽圖 _work/tmp/11-typeset/glyphs.png

單位是「一顆梅子」。每個字給筆畫的路徑（100x150 的框），照路徑等距放梅子，再推開疊到的。
三套字：s 單排（電話、編號、定價、手機上方那一條），l 粗筆畫（3、4、5），其他是配合數字長度另外調寬窄的。"""
import json, math, re, sys
sys.stdout.reconfigure(encoding='utf-8')

P = {
    '0': ['M50 0 C84 0 100 32 100 75 C100 118 84 150 50 150 C16 150 0 118 0 75 C0 32 16 0 50 0'],
    '1': ['M100 0 L100 150', 'M0 34 L84 5'],
    '2': ['M0 42 C0 14 20 0 50 0 C82 0 100 16 100 42 C100 72 60 96 3 146', 'M3 150 L100 150'],
    '3': ['M3 30 C10 10 26 0 50 0 C80 0 96 14 96 37 C96 59 78 70 46 70', 'M58 71 C86 74 100 87 100 111 C100 137 78 150 48 150 C22 150 6 140 0 119'],
    '4': ['M74 0 L74 150', 'M66 11 L0 104 L100 104'],
    '5': ['M94 0 L14 0 L7 66 C20 57 36 53 50 53 C82 53 100 72 100 101 C100 132 80 150 48 150 C24 150 8 142 0 122'],
    '6': ['M90 14 C82 4 70 0 56 0 C18 0 0 36 0 92 C0 130 18 150 50 150 C82 150 100 130 100 103 C100 76 82 60 52 60 C28 60 10 70 2 88'],
    '7': ['M0 0 L100 0 C72 44 46 92 38 150'],
    '8': ['M50 70 C22 70 7 56 7 35 C7 12 24 0 50 0 C76 0 93 12 93 35 C93 56 78 70 50 70', 'M50 70 C18 70 0 86 0 110 C0 137 20 150 50 150 C80 150 100 137 100 110 C100 86 82 70 50 70'],
}
P['9'] = [re.sub(r'(-?[\d.]+) (-?[\d.]+)', lambda m: f'{100 - float(m[1]):g} {150 - float(m[2]):g}', P['6'][0])]
# 粗的地方：(第幾筆, 從幾成, 到幾成, 往哪邊加一排)。左右由走筆方向看，1 是左手邊
THICK = {
    '0': [(0, .11, .39, -1), (0, .61, .89, -1)],
    '1': [(0, 0, 1, -1)],
    '2': [(0, .24, .84, -1), (1, .14, 1, 1)],
    '3': [(0, .36, .82, -1), (1, .16, .66, -1)],
    '4': [(0, 0, 1, -1)],
    '5': [(0, 0, .22, 1), (0, .46, .86, -1)],
    '6': [(0, .10, .47, 1), (0, .60, .80, 1)],
    '7': [(0, .0, .40, -1), (0, .44, 1, -1)],
    '8': [(0, .10, .37, -1), (0, .63, .90, -1), (1, .10, .40, 1), (1, .60, .90, 1)],
}
THICK['9'] = THICK['6']


def poly(d, w, h, n=60):
    """路徑 → 細密折線，單位換成梅子"""
    t = [float(x) if re.match(r'-?[\d.]', x) else x for x in re.findall(r'[MLC]|-?[\d.]+', d)]
    out, i, c, cur = [], 0, 'M', (0, 0)
    while i < len(t):
        if isinstance(t[i], str): c = t[i]; i += 1
        k = {'M': 2, 'L': 2, 'C': 6}[c]; a = [(t[i + j], t[i + j + 1]) for j in range(0, k, 2)]; i += k
        if c == 'M': out.append(a[0])
        elif c == 'L': out += [(cur[0] + (a[0][0] - cur[0]) * s / n, cur[1] + (a[0][1] - cur[1]) * s / n) for s in range(1, n + 1)]
        else:
            for s in range(1, n + 1):
                u = s / n; v = 1 - u; q = (cur, *a)
                out.append(tuple(v**3 * q[0][z] + 3 * v * v * u * q[1][z] + 3 * v * u * u * q[2][z] + u**3 * q[3][z] for z in (0, 1)))
        cur = a[-1]
    return [(x / 100 * (w - 1), y / 150 * (h - 1)) for x, y in out]


def walk(pl, s0=0., s1=1.):
    """折線的一段，重新等距切細"""
    L = [0]
    for a, b in zip(pl, pl[1:]): L.append(L[-1] + math.dist(a, b))
    T = L[-1]; N = max(2, round((s1 - s0) * T / .05)); out = []; j = 0
    for i in range(N + 1):
        s = (s0 + (s1 - s0) * i / N) * T
        while j < len(L) - 2 and L[j + 1] < s: j += 1
        u = (s - L[j]) / ((L[j + 1] - L[j]) or 1); out.append(tuple(pl[j][z] + (pl[j + 1][z] - pl[j][z]) * u for z in (0, 1)))
    return out


def off(pl, side, gap):
    out = []
    for i, p in enumerate(pl):
        a, b = pl[max(0, i - 1)], pl[min(len(pl) - 1, i + 1)]; d = math.dist(a, b) or 1
        out.append((p[0] + (b[1] - a[1]) / d * gap * side, p[1] - (b[0] - a[0]) / d * gap * side))
    return out


def beads(pl, closed):
    T = sum(math.dist(a, b) for a, b in zip(pl, pl[1:])); n = max(1, round(T / 1.0)) if closed else max(1, math.floor(T / .985 + .15))
    w = walk(pl); return [w[round(i * (len(w) - 1) / n)] for i in range(n if closed else n + 1)]


def glyph(ch, w, h, thick=False, gap=.95):
    cur, pts = [], []
    for k, d in enumerate(P[ch]):
        pl = walk(poly(d, w, h)); closed = math.dist(pl[0], pl[-1]) < .3
        for p in beads(pl, closed): cur.append(pl); pts.append(list(p))
    if thick:
        for k, a, b, side in THICK[ch]:
            q = off(walk(poly(P[ch][k], w, h), a, b), side, gap)
            for p in beads(q, False): cur.append(q); pts.append(list(p))
    # 疊得太兇的先拿掉，再互相推開，推完拉回自己的筆畫
    keep = []
    for i, p in enumerate(pts):
        if all(math.dist(p, pts[j]) > .56 for j in keep): keep.append(i)
    pts = [pts[i] for i in keep]; cur = [cur[i] for i in keep]
    for it in range(260):
        for i in range(len(pts)):
            for j in range(i):
                dx, dy = pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]; d = math.hypot(dx, dy) or .01
                if d < .985:
                    f = (.985 - d) / d * .5; pts[i][0] += dx * f; pts[i][1] += dy * f; pts[j][0] -= dx * f; pts[j][1] -= dy * f
        if it < 240:
            for i, p in enumerate(pts):
                q = min(cur[i][::3], key=lambda c: (c[0] - p[0])**2 + (c[1] - p[1])**2); p[0] += (q[0] - p[0]) * .22; p[1] += (q[1] - p[1]) * .22
    worst = min(math.dist(a, b) for i, a in enumerate(pts) for b in pts[:i])
    return pts, worst


def line(text, dims, gap, **k):
    """一列數字：dims 是 {字: 寬}，回傳 (點, 總寬)"""
    x, out, low = 0, [], 9
    for c in text:
        w, h = dims[c]; g, worst = glyph(c, w, h, **k); low = min(low, worst); mx = min(p[0] for p in g)
        out += [(p[0] - mx + x + .5, p[1] + .5) for p in g]; x += max(p[0] for p in g) - mx + 1 + gap
    return out, x - gap, low


def build():
    D = '0123456789'; G = {}
    # 單排，5 格寬 7 格高
    S = {c: (5, 7) for c in D}; S['1'] = (2.7, 7)
    G['s'] = {c: line(c, S, 0) for c in D}
    # 粗筆畫，給 3 件事、4 年、5 件事
    L = {c: (9.4, 14) for c in '345'}
    G['l'] = {c: line(c, L, 0, thick=True) for c in L}
    # 三位數、兩位數、四位數
    M = {'1': (3.6, 13), '2': (8.2, 13), '0': (8.6, 13)}; G['120'] = {'*': line('120', M, .7, thick=True)}
    M = {'4': (10.2, 14), '8': (9.8, 14)}; G['48'] = {'*': line('48', M, 1.1, thick=True)}
    M = {'6': (7.4, 11), '1': (3.3, 11), '0': (7.2, 11)}; G['6'] = {'*': line('6', M, .7, thick=True)}; G['10'] = {'*': line('10', M, .7, thick=True)}
    M = {'1': (3, 10), '9': (5.9, 10), '2': (5.9, 10)}; G['1992'] = {'*': line('1992', M, .65)}
    M = {'2': (5.3, 10), '0': (5, 10), '9': (5.3, 10)}; G['2009'] = {'*': line('2009', M, .6)}
    return G


def main():
    G = build(); out = {}
    for k, v in G.items():
        out[k] = {c: {'w': round(w, 2), 'p': [round(z * 100) for p in sorted(pts, key=lambda p: (round(p[1]), p[0])) for z in p]} for c, (pts, w, _) in v.items()}
        print(k, ' '.join(f"{c}:{len(x[0])}顆/寬{x[1]:.1f}/最擠{x[2]:.2f}" for c, x in v.items()))
    n = lambda t: sum(len(G['s'][c][0]) for c in t)
    print('農場電話', n('076882225'), '工廠電話', n('076141161'), '編號加定價最多', max(n(str(i) + p) for i in range(1, 18) for p in ('200', '250', '380', '480', '800')))
    js = '11-typeset/main.js'
    try: src = open(js, encoding='utf-8').read()
    except FileNotFoundError: src = ''
    body = 'var G = ' + json.dumps(out, separators=(',', ':')) + ';'
    if '/* GLYPHS */' in src:
        a, _, z = src.split('/* GLYPHS */'); open(js, 'w', encoding='utf-8', newline='\n').write(a + '/* GLYPHS */\n  ' + body + '\n  /* GLYPHS */' + z); print('已寫進', js, len(body) // 1024, 'KB')
    if '--sheet' in sys.argv: sheet(G)


def sheet(G):
    from PIL import Image
    import random
    sp = Image.open('11-typeset/img/plums.webp'); n = sp.width // 96; sp = [sp.crop((i * 96, 0, i * 96 + 96, 96)) for i in range(n)]; R = random.Random(3)
    im = Image.new('RGB', (2300, 1750), '#3b1c3a'); u = 26
    def put(pts, X, Y, u):
        for x, y in pts:
            z = round(u * R.uniform(1.0, 1.08)); q = sp[R.randrange(n)].rotate(R.uniform(-25, 25), Image.BICUBIC).resize((z, z), Image.LANCZOS); im.paste(q, (round(X + x * u - z / 2), round(Y + y * u - z / 2)), q)
    x = 20
    for c in '0123456789': put(G['s'][c][0], x, 20, u); x += (G['s'][c][1] + 1) * u
    for i, c in enumerate('345'): put(G['l'][c][0], 20 + i * 10.6 * u * .95, 230, u * .95)
    put(G['2009']['*'][0], 60, 660, u)
    put(G['120']['*'][0], 1420, 230, u); put(G['48']['*'][0], 1420, 600, u); put(G['6']['*'][0], 1420, 1000, u); put(G['10']['*'][0], 1700, 1000, u); put(G['1992']['*'][0], 1420, 1320, u)
    for r, t in enumerate(('07', '688', '2225')):
        for i, c in enumerate(t): put(G['s'][c][0], 20 + i * 6 * 24, 1050 + r * 8 * 24 - 20, 24)
    im.save('_work/tmp/11-typeset/glyphs.png')


if __name__ == '__main__': main()
