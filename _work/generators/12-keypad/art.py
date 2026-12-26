#!/usr/bin/env python3
"""12-keypad 的梅枝。從專案根目錄執行：
    _work/.venv/Scripts/python.exe _work/generators/12-keypad/art.py
把三段 SVG 寫進 index.html 的標記中間：
  <!-- art:twig -->    話機上那一小枝
  <!-- art:branch -->  電話線變成梅枝（電腦，橫的）
  <!-- art:branch-m --> 電話線變成梅枝（手機，直的）
  <!-- art:m12 --> 等六個 月份窗子裡的同一枝，每個月不一樣：開花、結果、變黃、落盡
梅花和梅子不會同時長在樹上：12 月底和 1 月只有花，3 月以後只有葉子和梅子。"""
import math, re, sys
sys.stdout.reconfigure(encoding='utf-8')
F = '12-keypad/index.html'
INK, PLUM, SHADE, CREASE, LF, LF2, RIB = '#2A1236', '#A5D13F', '#86B52B', '#5F8A1B', '#3C8B46', '#2A6E37', '#8FC07F'
GREEN, RIPE = (PLUM, SHADE, CREASE), ('#EDB540', '#D3932A', '#A5681A')
r1 = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')
pt = lambda x, y: f'{r1(x)} {r1(y)}'


def leaf(x, y, ang, L, W, bend=.16):
    """尖頭的卵形葉，兩邊一深一淺，中間一條葉脈。ang 是葉尖的方向（度，0 向右）。"""
    a = math.radians(ang)
    def T(u, v):  # u 沿葉長，v 往左右，加一點彎
        v += bend * L * math.sin(math.pi * u * .9) * .5
        return x + math.cos(a) * u * L - math.sin(a) * v, y + math.sin(a) * u * L + math.cos(a) * v
    s, e = T(0, 0), T(1, 0)
    rib = f'{pt(*T(.35, 0))} {pt(*T(.68, 0))} {pt(*e)}'
    back = f'{pt(*T(.68, 0))} {pt(*T(.35, 0))} {pt(*s)}'
    up = f'M{pt(*s)}C{pt(*T(.08, -W * .72))} {pt(*T(.62, -W * .72))} {pt(*e)}C{back}z'
    dn = f'M{pt(*s)}C{pt(*T(.08, W * .72))} {pt(*T(.62, W * .72))} {pt(*e)}C{back}z'
    return f'<path fill="{LF}" d="{up}"/><path fill="{LF2}" d="{dn}"/><path fill="none" stroke="{RIB}" stroke-width="{r1(max(1.2, W * .05))}" stroke-linecap="round" d="M{pt(*s)}C{pt(*T(.35, 0))} {pt(*T(.6, 0))} {pt(*T(.82, 0))}"/>'


def plum(x, y, r, ang=90, stem=.55, c=None):
    """青梅：圓，下緣一片暗面，一條縫線，短果梗。ang 是果梗到果頂的方向（度，90 向下）。x,y 是果梗接樹枝的點。"""
    PLUM, SHADE, CREASE = c or GREEN
    a = math.radians(ang)
    cx, cy = x + math.cos(a) * r * (1 + stem * .55), y + math.sin(a) * r * (1 + stem * .55)
    R = lambda px, py: (cx + (px * math.sin(a) + py * math.cos(a)) * r, cy + (-px * math.cos(a) + py * math.sin(a)) * r)
    top = R(0, -.86)
    o = f'<path fill="none" stroke="{INK}" stroke-width="{r1(r * .13)}" stroke-linecap="round" d="M{pt(x, y)}L{pt(*top)}"/>'
    o += f'<circle cx="{r1(cx)}" cy="{r1(cy)}" r="{r1(r)}" fill="{PLUM}"/>'
    # 暗面固定在右下，光線才一致
    q = [(math.cos(math.radians(t)) * r, math.sin(math.radians(t)) * r) for t in (-38, 142)]
    o += f'<path fill="{SHADE}" d="M{pt(cx + q[0][0], cy + q[0][1])}A{r1(r)} {r1(r)} 0 0 1 {pt(cx + q[1][0], cy + q[1][1])}A{r1(r * 1.32)} {r1(r * 1.32)} 0 0 0 {pt(cx + q[0][0], cy + q[0][1])}z"/>'
    o += f'<path fill="none" stroke="{CREASE}" stroke-width="{r1(r * .085)}" stroke-linecap="round" d="M{pt(*R(0, -.8))}C{pt(*R(.42, -.5))} {pt(*R(.46, .12))} {pt(*R(.2, .56))}"/>'
    return o


def spline(P, n=14):
    out = []
    Q = [P[0]] + P + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (-a[j] + 3 * b[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(b))))
    out.append(P[-1])
    return out


def limb(P, n=14):
    """P = [(x, y, 粗細)…]，畫成粗細會變的樹枝"""
    S = spline(P, n)
    l, r = [], []
    for i, (x, y, w) in enumerate(S):
        a, b = S[max(i - 1, 0)], S[min(i + 1, len(S) - 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / d * w / 2, (b[0] - a[0]) / d * w / 2
        l.append((x + nx, y + ny)); r.append((x - nx, y - ny))
    w = S[-1][2] / 2
    return f'<path fill="{INK}" d="M' + 'L'.join(pt(*p) for p in l) + f'A{r1(w)} {r1(w)} 0 0 0 ' + 'L'.join(pt(*p) for p in r[::-1]) + 'z"/>'


def twig():
    o = leaf(150, 62, -152, 74, 36) + leaf(196, 50, -62, 66, 32, -.16) + leaf(112, 74, 128, 66, 30)
    o += limb([(262, 26, 9), (214, 46, 8), (160, 58, 6.5), (104, 76, 5), (60, 70, 3.5)])
    o += leaf(62, 70, 196, 62, 28, -.16) + leaf(228, 40, 70, 58, 26, .14)
    o += plum(186, 54, 31, 98) + plum(128, 68, 27, 78)
    return f'<svg class="twig" viewBox="0 0 264 150" width="264" height="150" aria-hidden="true" focusable="false">{o}</svg>'


def branch():
    """橫的：左上角接電話線（x=60），往右長，果子垂在下面"""
    main = [(60, 0, 11), (60, 60, 11), (72, 128, 13), (128, 182, 17), (230, 196, 20), (372, 172, 21), (520, 176, 19), (676, 150, 17), (840, 162, 14), (1000, 134, 11), (1160, 140, 8), (1300, 112, 5)]
    A = [(372, 172, 13), (430, 120, 10), (520, 84, 7), (600, 72, 4)]
    B = [(676, 150, 11), (740, 100, 8), (812, 62, 5), (860, 34, 3.5)]
    C = [(230, 196, 11), (300, 240, 8), (372, 262, 5)]
    D = [(840, 162, 9), (912, 206, 7), (986, 226, 4)]
    E_ = [(1000, 134, 8), (1066, 90, 6), (1130, 66, 3.5)]
    o = ''
    for a in [(300, 178, -120, 96, 44), (452, 104, -148, 92, 42), (560, 172, 58, 90, 42), (640, 152, -70, 86, 40), (786, 72, -152, 84, 38), (930, 146, -58, 86, 40), (1086, 138, 52, 80, 36), (1206, 132, -64, 78, 36), (1092, 78, -142, 74, 34)]:
        o += leaf(*a)
    o += ''.join(limb(b) for b in (A, B, C, D, E_, main))
    for a in [(520, 84, -34, 90, 40, -.16), (600, 72, 14, 84, 36), (860, 34, -26, 80, 34, .14), (372, 262, 22, 92, 40), (330, 250, 118, 74, 34), (986, 226, 12, 84, 36), (1130, 66, -20, 78, 34), (1300, 112, -30, 78, 34), (1250, 122, 42, 74, 34, -.16), (150, 188, 118, 84, 38), (760, 154, 110, 78, 36)]:
        o += leaf(*a)
    for p in [(420, 172, 40, 96), (486, 176, 44, 84), (700, 152, 42, 92), (806, 160, 38, 100), (300, 238, 36, 98), (936, 212, 38, 86), (1036, 134, 36, 94), (1160, 138, 33, 86), (566, 78, 34, 86), (816, 62, 31, 94)]:
        o += plum(p[0], p[1], p[2], p[3])
    return f'<svg class="branch" viewBox="0 0 1390 330" width="1390" height="330" aria-hidden="true" focusable="false">{o}</svg>'


def branch_m():
    main = [(44, 0, 11), (44, 34, 11), (54, 82, 13), (104, 116, 16), (180, 116, 16), (262, 92, 13), (340, 100, 11), (420, 82, 9), (520, 98, 7), (620, 80, 5), (690, 50, 3.5)]
    A = [(180, 116, 10), (226, 66, 7), (276, 40, 4)]
    o = ''
    for a in [(136, 118, -118, 72, 34), (300, 92, -62, 68, 32), (222, 70, -146, 66, 30), (232, 104, 60, 66, 32)]:
        o += leaf(*a)
    o += limb(A) + limb(main)
    for a in [(276, 40, 4, 68, 30), (84, 104, 142, 66, 30), (352, 96, 52, 64, 30, -.16)]:
        o += leaf(*a)
    for a in [(690, 50, -30, 66, 30), (560, 92, -58, 64, 30), (470, 90, 70, 62, 28)]:
        o += leaf(*a)
    for p in [(420, 86, 31, 96), (612, 82, 28, 90), (150, 118, 32, 98), (206, 110, 34, 82), (318, 98, 30, 92), (254, 50, 25, 88)]:
        o += plum(*p)
    return f'<svg class="branch-m" viewBox="0 0 390 200" width="390" height="200" aria-hidden="true" focusable="false">{o}</svg>'


def blossom(x, y, r, turn=0):
    """五瓣白梅，中間一圈花蕊"""
    o, P = '', [(math.radians(turn + 72 * i - 90)) for i in range(5)]
    for a in P:
        o += f'<circle cx="{r1(x + math.cos(a) * r * .55)}" cy="{r1(y + math.sin(a) * r * .55)}" r="{r1(r * .47)}"/>'
    o = f'<g fill="#fff" stroke="#8E64B6" stroke-width="{r1(max(1.4, r * .08))}">{o}</g><circle cx="{r1(x)}" cy="{r1(y)}" r="{r1(r * .42)}" fill="#fff"/>'
    ray = ''.join(f'M{pt(x, y)}L{pt(x + math.cos(a + .63) * r * .5, y + math.sin(a + .63) * r * .5)}' for a in P)
    tip = ''.join(f'<circle cx="{r1(x + math.cos(a + .63) * r * .52)}" cy="{r1(y + math.sin(a + .63) * r * .52)}" r="{r1(r * .085)}"/>' for a in P)
    return o + f'<path stroke="{INK}" stroke-width="{r1(r * .06)}" d="{ray}"/><g fill="{INK}">{tip}<circle cx="{r1(x)}" cy="{r1(y)}" r="{r1(r * .13)}"/></g>'


def bud(x, y, r):
    return f'<circle cx="{r1(x)}" cy="{r1(y)}" r="{r1(r)}" fill="#fff" stroke="#8E64B6" stroke-width="1.6"/><path fill="{INK}" d="M{pt(x - r, y + r * .3)}A{r1(r)} {r1(r)} 0 0 0 {pt(x + r, y + r * .3)}z"/>'


def months():
    """月份窗子裡的同一枝：右邊長出來，往左伸。viewBox -40 0 560 240"""
    main = [(540, 150, 19), (440, 132, 16), (330, 146, 13), (220, 128, 10), (120, 142, 7), (30, 124, 4)]
    up = [(400, 134, 10), (350, 84, 8), (276, 48, 6), (206, 40, 3.5)]
    down = [(250, 132, 7), (196, 172, 5.5), (140, 190, 3.5)]
    limbs = limb(up) + limb(down) + limb(main)
    wrap = lambda o: f'<svg class="mart" viewBox="-40 0 560 240" width="560" height="240" aria-hidden="true" focusable="false">{o}</svg>'
    m12 = limbs + ''.join(blossom(*b) for b in [(286, 50, 25, 10), (222, 34, 22, 40), (338, 84, 20, -8)])
    m12 += ''.join(bud(*b) for b in [(182, 46, 7), (388, 108, 7), (300, 128, 7), (208, 112, 7), (130, 126, 7), (60, 116, 6), (30, 116, 6), (152, 178, 6), (196, 158, 6), (446, 114, 7)])
    m1 = limbs + ''.join(blossom(*b) for b in [(286, 50, 25, 10), (222, 34, 23, 40), (342, 86, 24, -8), (396, 116, 22, 20), (458, 124, 25, 0), (316, 140, 25, 30), (250, 122, 22, 8), (186, 134, 25, -20), (120, 134, 22, 14), (62, 126, 21, 36), (190, 178, 22, 5), (138, 194, 20, 25)])
    m1 += ''.join(bud(*b) for b in [(24, 118, 7), (178, 44, 7), (92, 150, 6)])
    L = [(440, 128, -112, 66, 30), (352, 88, -70, 60, 28), (292, 58, -150, 60, 28), (330, 140, 118, 62, 28), (160, 134, -112, 58, 26)]
    T = [(206, 40, 172, 60, 28), (30, 124, 200, 56, 24, -.16), (140, 190, 164, 58, 26), (80, 136, 100, 54, 24)]
    tree = ''.join(leaf(*a) for a in L) + limbs + ''.join(leaf(*a) for a in T)
    m3 = tree + ''.join(plum(*p) for p in [(400, 138, 21, 92), (292, 142, 20, 88), (240, 46, 19, 96), (196, 172, 18, 84), (110, 142, 18, 92)])
    m4 = tree + ''.join(plum(*p) for p in [(456, 138, 28, 96), (384, 142, 27, 86), (240, 46, 25, 96)]) + ''.join(plum(*p, c=RIPE) for p in [(280, 142, 28, 90), (190, 174, 25, 88), (104, 142, 25, 94)])
    rain = ''.join(f'M{x} {y}l-9 26' for x, y in [(486, 20), (420, 46), (456, 172), (372, 14), (318, 18), (388, 176), (232, 88), (164, 60), (100, 84), (118, 12), (52, 36), (330, 186), (262, 178), (34, 160)])
    m5 = f'<path fill="none" stroke="#8E64B6" stroke-width="4" stroke-linecap="round" d="{rain}"/>' + tree
    m5 += ''.join(plum(*p, stem=-.9, c=c) for p, c in [((250, 206, 21, 100), RIPE), ((302, 207, 20, 60), GREEN), ((70, 207, 20, 130), RIPE)])
    return {'m12': wrap(m12), 'm1': wrap(m1), 'm3': wrap(m3), 'm4': wrap(m4), 'm5': wrap(m5)}


if __name__ == '__main__':
    s = open(F, encoding='utf-8').read()
    for k, v in (('twig', twig()), ('branch', branch()), ('branch-m', branch_m()), *months().items()):
        s, c = re.subn(rf'(<!-- art:{k} -->).*?(<!-- /art:{k} -->)', lambda m: m[1] + v + m[2], s, flags=re.S)
        print(k, len(v) // 1024, 'KB', c, '處')
    open(F, 'w', encoding='utf-8', newline='\n').write(s)
