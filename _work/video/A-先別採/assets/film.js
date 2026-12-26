/* 先別採：594 格，每一格都由格數直接算出來，沒有亂數、沒有即時物理。
   世界座標＝第 2 到 7 鏡的畫面座標。第 1 鏡只是把鏡頭推近 4.214 倍。
   改時間：這裡的 CUT、PULL、CY、PLK、ST6 和 index.html 的 data-start、src/sound.py 要一起改。 */
(function () {
'use strict';
const FPS = 30, END = 594, W = 1080, H = 1920, Z0 = 4.214, TBL = 1124, BASE = 1180;
const CUT = { 2: 67, 3: 143, 4: 209, 5: 280, 6: 376, 7: 438 }, PLK = 322, LAND = 336, G0 = 554;   // 各鏡換字的格、梗斷、落桌、片尾青梅垂下來
const cv = document.getElementById('stage'), out = cv.getContext('2d', { alpha: false });
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const buf = mk(W, H), bx = buf.getContext('2d', { alpha: false });
const ease = n => gsap.parseEase(n);
const cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lp = (a, b, t) => a + (b - a) * t;
const E = { p1io: ease('power1.inOut'), p1i: ease('power1.in'), p1o: ease('power1.out'), p2io: ease('power2.inOut'), p2o: ease('power2.out'), p2i: ease('power2.in'), p3io: ease('power3.inOut'), p3o: ease('power3.out'), sio: ease('sine.inOut'), bk: ease('back.out(1.5)') };
const seg = (f, a, b, e) => { const t = cl((f - a) / (b - a)); return e ? e(t) : t; };
// 放手以後的回彈：從 1 開始、初速 0 的阻尼擺動；kick 是被帶動的零件，從 0 開始
const resp = (d, T, z) => { if (d <= 0) return 1; const w = 2 * Math.PI / T, k = z / Math.sqrt(1 - z * z) * w; return Math.exp(-k * d) * (Math.cos(w * d) + k / w * Math.sin(w * d)); };
const kick = (d, T, z) => { if (d <= 0) return 0; const w = 2 * Math.PI / T, k = z / Math.sqrt(1 - z * z) * w; return Math.exp(-k * d) * Math.sin(w * d); };

/* ---------- 五次動手 ---------- */
// a 預備（先往上收一點）、s 開始往下、b 到底、r 放手、A 拉多深（世界座標）
const PULL = [
  { a: 3,   s: 6,   b: 18,    r: 21,    A: 17,   e: E.p2io, up: .07, T: 8.6,  z: .15, sw: 2.2 },
  { a: 67,  s: 69,  b: 80,    r: 130,   A: 70,   e: E.p2io, up: .06, T: 7.2,  z: .23, sw: 5 },
  { a: 143, s: 144, b: 148,   r: 150.5, A: 32,   e: E.p1io, up: 0,   T: 6.4,  z: .24, sw: 3 },
  { a: 152, s: 152.5, b: 159, r: 198,   A: 62,   e: E.p3io, up: 0,   T: 7.2,  z: .20, sw: 6 },
  { a: 212, s: 215, b: 229,   r: 268,   A: 80,   e: E.sio,  up: .05, T: 11.5, z: .38, sw: 4 },
  { a: 292, s: 295, b: 310,   r: PLK,   A: 105,  e: E.p1io, up: .04, T: 9.5,  z: .12, sw: 0 },
];
const hold = (p, f) => { if (f <= p.a || f >= p.r) return 0; if (f < p.s) return -p.A * p.up * E.sio((f - p.a) / (p.s - p.a)); const u = p.A * p.up; return -u + (p.A + u) * p.e(cl((f - p.s) / (p.b - p.s))); };
const sumHold = f => { let v = 0; for (const p of PULL) v += hold(p, f); return v; };
// 「採」字：手
function hand(f) { let v = sumHold(f); for (const p of PULL) if (f >= p.r) v += p.A * resp(f - p.r, p.T * .95, .62); return v; }
// 枝和小枝：慢兩格，放手後各自有自己的快慢
function wood(f) {
  let h = 0; for (const p of PULL) if (f < p.r) h += hold(p, Math.max(p.a, f - 2));
  let br = .42 * h, tw = .58 * h;
  for (const p of PULL) if (f >= p.r) { br += .42 * p.A * resp(f - p.r, p.T * 1.5, p.z * .85); tw += .58 * p.A * resp(f - p.r, p.T, p.z); }
  return { br, tw };
}
const swing = f => { let v = 0; for (const p of PULL) v += p.sw * kick(f - p.r, p.T * 2.1, .20); return v * Math.PI / 180; };
const flick = (f, T, z) => { let v = 0; for (const p of PULL) v += Math.sqrt(p.A / 60) * kick(f - p.r, T, z); return v; };
const wind = f => { const e = Math.sin(Math.PI * cl((f - 206) / 27)); return e * e; };

/* ---------- 鏡頭 ---------- */
function cam(f) { const dr = .055 * E.p1i(cl((f - 22) / 34)), e = dr + (1 - dr) * E.p3io(cl((f - 55) / 18)), z = Math.pow(Z0, 1 - e), k = (z - 1) / (Z0 - 1); return { z, cx: 330 + 210 * k, cy: 414 + 456 * k }; }
const lift = f => -300 * E.p3o(cl((f - CUT[7]) / 10)), liftP = f => -160 * E.p3o(cl((f - CUT[7]) / 10));

/* ---------- 圖 ---------- */
const IM = {}; const need = { 'branch-l': 1, 'branch-s': 1, 'branch-sh': 1, twig: 1, morph: 1, table: 1, 'fol-a': 1, 'fol-b': 1, soft: 1 };
for (const q of 'abc') { need['leaf-' + q] = 1; need['leaf-' + q + '-s'] = 1; need['leaf-' + q + '-sh'] = 1; }
for (const q of [1, 2, 3, 4]) { need['plum-' + q] = 1; need['plum-' + q + '-s'] = 1; }
const PR = { meijing: { w: 421, h: 305, r: 0, lay: 1 }, cuimei: { w: 258, h: 405, r: 1 }, zisumei: { w: 231, h: 357, r: 2 }, meijiang: { w: 230, h: 500, r: 3 } };
for (const k in PR) { need['p-' + k] = 1; need['ps-' + k] = 1; need['pc-' + k] = 1; }
need['p-meijing-jar'] = need['p-meijing-box'] = 1;
const load = (n, e) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { IM[n] = i; ok(); }; i.onerror = () => no(new Error('讀不到 ' + n)); i.src = 'assets/' + n + '.' + e; });
let wallPat, twigS, SIL = {}, LIT = {}; const GC = mk(560, 560), gx = GC.getContext('2d');
const AC = mk(W, H), acc = AC.getContext('2d', { alpha: false });
const PC = mk(1240, 1240), px = PC.getContext('2d'), QC = mk(1240, 1240), qx = QC.getContext('2d');
function prep() {
  wallPat = out.createPattern(IM.wall, 'repeat');
  twigS = mk(380, 51); const t = twigS.getContext('2d'); t.imageSmoothingQuality = 'high'; t.drawImage(IM.twig, 0, 0, 380, 51);
  // 影子的外形（SIL）和影子裡淡淡的瓶身明暗（LIT，去掉顏色染成影子的灰綠）
  for (const [k, w, h] of [...Object.keys(PR).map(k => [k, PR[k].w, PR[k].h]), ['meijing-jar', 421, 305], ['meijing-box', 421, 305]]) {
    const c = mk(w, h), x = c.getContext('2d'); x.drawImage(IM['p-' + k], 0, 0); x.globalCompositeOperation = 'source-in'; x.fillStyle = 'rgb(70,84,58)'; x.fillRect(0, 0, w, h); SIL[k] = c;
    const l = mk(w, h), y = l.getContext('2d'); y.drawImage(IM['p-' + k], 0, 0); y.globalCompositeOperation = 'color'; y.fillStyle = 'rgb(112,130,96)'; y.fillRect(0, 0, w, h); y.globalCompositeOperation = 'destination-in'; y.drawImage(IM['p-' + k], 0, 0); LIT[k] = l;
  }
}

/* ---------- 枝 ---------- */
const bell = x => Math.exp(-Math.pow((x - 235) / 430, 2));
const BR = [[-60, 193], [60, 208], [190, 223], [330, 226], [470, 214], [640, 202], [800, 176], [980, 160], [1140, 134]];
const brY = x => { for (let i = 1; i < BR.length; i++) if (x <= BR[i][0]) { const a = BR[i - 1], b = BR[i]; return lp(a[1], b[1], (x - a[0]) / (b[0] - a[0])); } return 134; };
const TB = { x: 163, y: 231 }, TT = { x: 332, y: 278 };
function twigAt(w) {               // 小枝的根部、彎點、末端
  const by = TB.y + w.br * bell(TB.x), dy = TT.y - TB.y + w.tw + w.br * (1 - bell(TB.x)), u = cl(w.tw / 60, -.3, 1), c = 175 + 6 * u, dx = Math.sqrt(Math.max(400, c * c - dy * dy));
  const tx = TB.x + dx, ty = by + dy, bow = lp(15, 7, cl(u)), nx = dy / c, ny = -dx / c;
  return { bx: TB.x, by, tx, ty, cx: (TB.x + tx) / 2 + nx * bow - 6 * u, cy: (by + ty) / 2 + ny * bow * 1.6 };
}
const bez = (g, t) => { const a = 1 - t; return { x: a * a * g.bx + 2 * a * t * g.cx + t * t * g.tx, y: a * a * g.by + 2 * a * t * g.cy + t * t * g.ty, r: Math.atan2(2 * a * (g.cy - g.by) + 2 * t * (g.ty - g.cy), 2 * a * (g.cx - g.bx) + 2 * t * (g.tx - g.cx)) }; };
function drawBranch(c, C, br, oy) {
  const big = C.z > 1.5, im = big ? IM['branch-l'] : IM['branch-s'], k = im.width / 1200, st = 4;
  for (let sx = 0; sx < W; sx += st) { const wx = (sx - C.cx) / C.z + 330, src = (wx + 60) * k, sw = st / C.z * k; if (src < 0 || src + sw > im.width) continue; const y = C.cy + (96 + br * bell(wx) - 414) * C.z + oy; c.drawImage(im, src, 0, sw, im.height, sx, y, st, 160 * C.z); }
}
function drawTwig(c, C, g, oy) {
  const im = C.z > 1.6 ? IM.twig : twigS, n = C.z > 1.6 ? 56 : 34, sw = im.width / n; let p = bez(g, 0);
  for (let i = 0; i < n; i++) { const q = bez(g, (i + 1) / n), m = bez(g, (i + .5) / n), L = Math.hypot(q.x - p.x, q.y - p.y); c.save(); c.translate(C.cx + (m.x - 330) * C.z, C.cy + (m.y - 414) * C.z + oy); c.rotate(m.r); c.drawImage(im, i * sw, 0, sw, im.height, -(L * C.z) / 2 - .5, -12 * C.z, L * C.z + 1, 24 * C.z); c.restore(); p = q; }
}

/* ---------- 葉 ---------- */
// on: 't' 長在小枝上（t 是位置）、'b' 長在主枝上（x 是位置）。front 畫在梅子前面
const LF = [
  { id: 'main', on: 't', t: 1, s: 'a', L: 212, a: -7, f: 1, T: 17, k: 9, front: 1 },
  { on: 't', t: .52, s: 'b', L: 122, a: 150, f: -1, T: 13, k: 12 },
  { on: 't', t: .74, s: 'c', L: 112, a: -58, f: 1, T: 12, k: 10, back: 1 },
  { on: 'b', x: 66, dy: 8, s: 'c', L: 138, a: 38, f: 1, T: 15, k: 5 },
  { on: 'b', x: 40, dy: -8, s: 'b', L: 150, a: -42, f: 1, T: 14, k: 5, back: 1 },
  { on: 'b', x: 520, dy: -6, s: 'b', L: 146, a: -34, f: 1, T: 14, k: 6, back: 1 },
  { on: 'b', x: 548, dy: -6, s: 'c', L: 118, a: -104, f: -1, T: 13, k: 6, back: 1 },
  { id: 'drop', on: 'b', x: 912, dy: 4, s: 'a', L: 168, a: 27, f: 1, T: 16, k: 4 },
  { on: 'b', x: 846, dy: -5, s: 'c', L: 132, a: -66, f: 1, T: 13, k: 4, back: 1 },
  { on: 'b', x: 940, dy: -4, s: 'b', L: 150, a: -24, f: 1, T: 15, k: 4, back: 1 },
];
function leafPose(l, f, g, w) {
  let x, y, r = 0;
  if (l.on === 't') { const p = bez(g, l.t), q = bez(twigAt({ br: 0, tw: 0 }), l.t); x = p.x; y = p.y; r = (p.r - q.r) * (l.front ? .55 : .8); }
  else { x = l.x; y = brY(l.x) + l.dy + w.br * bell(l.x); }
  const wd = wind(f) * Math.sin(f * .52 + (l.x || l.t * 90) * .021) * 7 + wind(f) * 5;
  return { x, y, a: (l.a + l.k * flick(f - 1, l.T, .13) * (l.f) + wd) * Math.PI / 180 + r };
}
function drawLeaf(c, C, l, P, oy) {
  const im = IM['leaf-' + l.s], s = l.L / im.width * C.z; c.save(); c.translate(C.cx + (P.x - 330) * C.z, C.cy + (P.y - 414) * C.z + oy); c.rotate(P.a);
  { const z = C.z, pg = c.createLinearGradient(0, -1.8 * z, 0, 1.8 * z); pg.addColorStop(0, '#A9B064'); pg.addColorStop(.5, '#7F8A44'); pg.addColorStop(1, '#4A5526'); c.fillStyle = pg; c.beginPath(); c.moveTo(-3 * z, -2 * z); c.quadraticCurveTo(5 * z, -1.2 * z, 12 * z, -.7 * z); c.lineTo(12 * z, .7 * z); c.quadraticCurveTo(5 * z, 1.2 * z, -3 * z, 2 * z); c.fill(); }
  c.translate(7 * C.z, 0); c.scale(s, s * l.f * (P.sy || 1)); c.drawImage(im, 0, -im.height / 2); c.restore();
}
function drawLeafShadow(c, C, l, P, oy, al) {
  const im = IM['leaf-' + l.s + '-s'], s = l.L / 300 * C.z; c.save(); c.globalAlpha = al; c.translate(C.cx + (P.x + 62 - 330) * C.z, C.cy + (P.y + 112 - 414) * C.z + oy); c.rotate(P.a); c.translate(7 * C.z, 0); c.scale(s, s * l.f); c.drawImage(im, -50, -143); c.restore();
}

/* ---------- 梅子 ---------- */
function ripe(f) { if (f < CUT[3]) return [1]; if (f < CUT[3] + 7) return [1, 2, seg(f, CUT[3], CUT[3] + 7, E.p1io)]; if (f < CUT[4]) return [2]; if (f < CUT[4] + 14) return [2, 3, seg(f, CUT[4], CUT[4] + 14, E.sio)]; if (f < CUT[5]) return [3]; if (f < CUT[5] + 18) return [3, 4, seg(f, CUT[5], CUT[5] + 18, E.sio), 1]; return [4]; }
function plumTex(f, size, dim, shade, only) {           // 在小畫布上把熟度、葉影、亮度合好
  const n = Math.min(1240, Math.ceil(size)), big = n > 700, r = only || ripe(f), I = q => IM['plum-' + q + (big ? '' : '-s')];
  px.setTransform(1, 0, 0, 1, 0, 0); px.globalCompositeOperation = 'source-over'; px.globalAlpha = 1; px.clearRect(0, 0, 1240, 1240); px.imageSmoothingQuality = 'high'; px.drawImage(I(r[0]), 0, 0, n, n);
  if (r.length > 1) {
    if (r[3]) {                                     // 從曬到光的左邊開始黃
      qx.setTransform(1, 0, 0, 1, 0, 0); qx.globalCompositeOperation = 'source-over'; qx.clearRect(0, 0, 1240, 1240); qx.imageSmoothingQuality = 'high'; qx.drawImage(I(r[1]), 0, 0, n, n); qx.globalCompositeOperation = 'destination-in';
      const g = qx.createLinearGradient(-n * .1, n * .25, n * 1.05, n * .7), m = lp(-.32, 1, r[2]); g.addColorStop(cl(m), '#000'); if (m < 0) g.addColorStop(0, 'rgba(0,0,0,' + cl(1 + m / .32) + ')'); g.addColorStop(cl(m + .32), 'rgba(0,0,0,0)'); qx.fillStyle = g; qx.fillRect(0, 0, n, n); px.drawImage(QC, 0, 0);
    } else { px.globalAlpha = r[2]; px.drawImage(I(r[1]), 0, 0, n, n); px.globalAlpha = 1; }
  }
  px.globalCompositeOperation = 'source-atop';
  if (shade) shade(px, n);
  if (dim > 0) { px.fillStyle = 'rgba(8,16,4,' + dim + ')'; px.fillRect(0, 0, n, n); }
  px.globalCompositeOperation = 'source-over'; return n;
}
const PS = 294.3;                                    // 梅子圖在世界座標的邊長（果身約 275）
const ST = 136, PX = 196, PY = 1140, SC = .46;       // 梗到果心的距離；落桌的位置和大小（真的梅子一罐裝得下很多顆，所以越掉越遠越小）
function plumState(f, g) {
  if (f < PLK) { const th = swing(f), r = ST; return { x: g.tx - 2 * Math.cos(th) - r * Math.sin(th), y: g.ty + r * Math.cos(th) - 2 * Math.sin(th), rot: th, hang: 1, sy: 1, h: 0, s: 1 }; }
  const g0 = twigAt(wood(PLK - .01)), x0 = g0.tx - 2, y0 = g0.ty + ST, D = LAND - PLK, t = (f - PLK) / D;
  if (t < 1) { const q = t * t; return { x: lp(x0, PX + 14, .30 * t + .70 * E.sio(t)) - 30 * Math.sin(Math.PI * t), y: lp(y0, PY, q), rot: -.30 * E.p1io(t), hang: 0, sy: 1, h: PY - lp(y0, PY, q), s: lp(1, SC, E.sio(t) * .55 + q * .45) }; }
  const d = f - LAND, roll = E.p2o(cl(d / 12)); let h = 0; if (d < 6.2) h = 26 * 4 * (d / 6.2) * (1 - d / 6.2); else if (d < 10) { const q = (d - 6.2) / 3.8; h = 7 * 4 * q * (1 - q); }
  const sq = .06 * Math.max(0, 1 - Math.abs(d) / 1.6) + .02 * Math.max(0, 1 - Math.abs(d - 6.2) / 1.2);
  return { x: PX + 14 - 14 * roll, y: PY - h + sq * 60, rot: -.30 - .22 * roll, hang: 0, sy: 1 - sq, h, s: SC };
}

// 同一枝上另外兩顆，沒人去拉，只跟著枝晃
const MATE = [{ x: 1004, d: 150, dy: 96, T: 19, p: 0 }, { x: 16, d: 158, dy: 100, T: 21, p: 2 }];
function mates(c, C, f, w, oy, shadow) {
  for (const m of MATE) {
    const X = C.cx + (m.x - 330) * C.z; if (X < -m.d * C.z || X > W + m.d * C.z) continue;
    const by = brY(m.x) + w.br * bell(m.x), a = (1.6 * flick(f - 2, m.T, .10) + 5 * wind(f) * Math.sin(f * .42 + m.p) + .8 * Math.sin(f / 23 + m.p)) * Math.PI / 180, x = m.x - Math.sin(a) * m.dy, y = by + Math.cos(a) * m.dy, D = m.d * C.z / .92;
    if (shadow) { morph(c, 'cuimei', 0, C.cx + (x + 62 - 330) * C.z, C.cy + (y + 108 - 414) * C.z + oy, .20, C.z * m.d / 280); continue; }
    c.save(); c.translate(X, C.cy + (by - 414) * C.z + oy); c.rotate(a + Math.PI / 2); c.drawImage(twigS, 60, 10, 90, 30, -4 * C.z, -5 * C.z, (m.dy - m.d * .36) * C.z, 10 * C.z); c.restore();
    const n = plumTex(f - 2 - m.p, D, 0, null); c.save(); c.translate(C.cx + (x - 330) * C.z, C.cy + (y - 414) * C.z + oy); c.rotate(a + (m.p ? .16 : -.12)); if (m.p) c.scale(-1, 1); c.drawImage(PC, 0, 0, n, n, -D / 2, -D / 2, D, D); c.restore();
  }
}
// 片尾：枝頭又垂下一顆青的，接回第一格
function nextOne(c, f) {
  if (f < G0) return; const d = f - G0, q = d < 7 ? 1 - E.p2o(d / 7) * 1.0 : 0, y = -250 * q + 16 * kick(d - 7, 13, .16), a = (3.2 * kick(d - 5, 21, .09)) * Math.PI / 180, r = 150, ax = 640, ay = -34 + y;
  c.save(); c.globalAlpha = .20; c.drawImage(IM.morph, 0, 350, 280, 350, ax + 50 - 150, ay + 176 + 70 - 245 * (150 / 280) * 1.35, 300, 375); c.restore();
  c.save(); c.translate(ax, ay); c.rotate(a); c.save(); c.rotate(Math.PI / 2); c.drawImage(twigS, 40, 6, 200, 38, -30, -8, 150, 16); c.restore();
  const lf = (k, L, x, yy, an, fl) => { const im = IM['leaf-' + k], q2 = L / im.width; c.save(); c.translate(x, yy); c.rotate((an + 5 * kick(d - 6, 12, .14) * fl) * Math.PI / 180); c.scale(q2, q2 * fl); c.drawImage(im, 0, -im.height / 2); c.restore(); };
  lf('c', 118, -2, 84, 152, -1); const n = plumTex(f, r / .92, 0, null, [1]); c.drawImage(PC, 0, 0, n, n, -r / .92 / 2 - 2, 176 - r / .92 / 2, r / .92, r / .92); lf('a', 138, 0, 98, 12, 1); c.restore();
}

/* ---------- 影子變商品 ---------- */
const CY = [{ k: 'meijing', x: 332, m0: 71, m1: 81, f0: 86, f1: 93, d0: 130, d1: 135.5, b1: CUT[3] }, { k: 'cuimei', x: 330, m0: 147, m1: 156.5, f0: 157, f1: 163, d0: 198, d1: 203.5, b1: CUT[4] }, { k: 'zisumei', x: 330, m0: 218, m1: 229, f0: 229.5, f1: 236, d0: 268, d1: 273.5, b1: CUT[5] }, { k: 'meijiang', x: 385, m0: 298, m1: 310, f0: LAND, f1: LAND + 6, d0: 1e6, d1: 1e6, b1: 1e6 }];
const cyc = f => CY.find(c => f > c.m0 && f < c.b1);
function wave(c, w, h, lv, f, amp) { const y = h * (1 - lv); c.beginPath(); c.moveTo(-6, h + 8); c.lineTo(-6, y); for (let x = -6; x <= w + 6; x += 6) c.lineTo(x, y + amp * Math.sin(x / w * 5.2 + f * 1.15) + amp * .4 * Math.sin(x / w * 11 - f * .8)); c.lineTo(w + 6, h + 8); c.closePath(); }
// x 中心、base 底、h 高、lv 灌到哪（0 影子，1 全彩）、sx sy 壓扁
// dt 影子裡瓶身的清楚程度，bo 紙盒還躲在罐子後面多少（只有梅精）
function product(c, k, x, base, h, lv, f, sx, sy, al, dt = 1, bo = 0) {
  const q = PR[k], s = h / q.h, one = Math.abs(s - 1) < .002 && Math.abs(sy - 1) < .002; let ox = x - q.w * s * sx / 2, oy = base - h * sy; if (one) { ox = Math.round(ox); oy = Math.round(oy); }
  if (lv > .01) { const p = IM['ps-' + k]; c.save(); c.globalAlpha = .30 * lv; c.drawImage(p, ox + (30 - 140) * s, oy + (10 - 140) * s, p.width * 2 * s * sx, p.height * 2 * s * sy); c.restore(); c.save(); c.globalAlpha = .62 * lv; const pc = IM['pc-' + k]; c.drawImage(pc, ox - 60 * s * sx, base - 80 * s, pc.width * s * sx, pc.height * s); c.restore(); }
  c.save(); c.translate(ox, oy); c.scale(s * sx, s * sy); c.imageSmoothingQuality = 'high'; const amp = 7 * Math.sin(Math.PI * cl(lv));
  if (lv < .999) { const lay = q.lay && bo > .001; gx.setTransform(1, 0, 0, 1, 0, 0); gx.globalCompositeOperation = 'source-over'; gx.globalAlpha = 1; gx.clearRect(0, 0, 560, 560);
    for (const [n, d] of lay ? [['meijing-box', bo * 118], ['meijing-jar', 0]] : [[k, 0]]) { gx.save(); if (d) { gx.beginPath(); gx.rect(0, 0, 330, 560); gx.clip(); } gx.globalAlpha = 1; gx.drawImage(SIL[n], d, 0); gx.globalAlpha = .55 * dt; gx.drawImage(LIT[n], d, 0); gx.restore(); }
    c.save(); c.globalAlpha = al * .66; if (lv > .001) { const y = q.h; c.beginPath(); c.rect(-6, -6, q.w + 12, y + 14); wave2(c, q.w, q.h, lv, f, amp); c.clip('evenodd'); } c.drawImage(GC, 0, 0); c.restore(); }
  if (lv > .001) { c.save(); if (lv < .999) { wave(c, q.w, q.h, lv, f, amp); c.clip(); } c.drawImage(IM['p-' + k], 0, 0); c.restore(); }
  c.restore();
}
function wave2(c, w, h, lv, f, amp) { const y = h * (1 - lv); c.moveTo(-6, h + 8); c.lineTo(-6, y); for (let x = -6; x <= w + 6; x += 6) c.lineTo(x, y + amp * Math.sin(x / w * 5.2 + f * 1.15) + amp * .4 * Math.sin(x / w * 11 - f * .8)); c.lineTo(w + 6, h + 8); c.closePath(); }
function contact(c, x, y, rx, ry, a) { if (a < .004) return; c.save(); c.translate(x, y); c.scale(rx, ry); const g = c.createRadialGradient(0, 0, 0, 0, 0, 1.25); g.addColorStop(0, 'rgba(58,44,20,' + a + ')'); g.addColorStop(.62, 'rgba(58,44,20,' + a * .62 + ')'); g.addColorStop(1, 'rgba(58,44,20,0)'); c.fillStyle = g; c.fillRect(-1.3, -1.3, 2.6, 2.6); c.restore(); }
function morph(c, k, u, x, yc, al, z) { const i = Math.round(cl(u) * 11), q = PR[k]; c.save(); c.globalAlpha = al; c.drawImage(IM.morph, i * 280, q.r * 350, 280, 350, x - 280 * z, yc - (640 - q.h / 2) * z, 560 * z, 700 * z); c.restore(); }

/* ---------- 台階 ---------- */
const DROP = 10, ST6 = { up: 386, a: 401, b: 407, c: 413 };         // 第 6 鏡：台階升起、三樣落定的格
function plinth(c, x0, x1, base, h, sd) {
  if (h < 1) return; const y = base - h, d = 26, g = c.createLinearGradient(x0, y, x1, base); g.addColorStop(0, '#FBF3DF'); g.addColorStop(.5, '#F3E7CB'); g.addColorStop(1, '#E3D2AC');
  c.save(); c.beginPath(); c.rect(-20, 0, W + 40, base); c.clip();
  if (h > 40) { const q = IM.soft, a = cl((h - 40) / 80) * .30; c.save(); c.globalAlpha = a; c.drawImage(q, x0 + 10, y - d + 10, x1 - x0 + 78, h + 60); c.restore(); }
  c.fillStyle = g; c.fillRect(x0, y, x1 - x0, h);
  c.fillStyle = '#CBB687'; c.beginPath(); c.moveTo(x1, y); c.lineTo(x1 + sd, y - d); c.lineTo(x1 + sd, base - d); c.lineTo(x1, base); c.fill();
  const t = c.createLinearGradient(0, y - d, 0, y); t.addColorStop(0, '#FAF2DE'); t.addColorStop(1, '#FFFDF3'); c.fillStyle = t; c.beginPath(); c.moveTo(x0, y); c.lineTo(x0 + sd * .9, y - d); c.lineTo(x1 + sd, y - d); c.lineTo(x1, y); c.closePath(); c.fill();
  c.fillStyle = 'rgba(255,253,240,.8)'; c.fillRect(x0, y - 1, x1 - x0, 2);
  const b = c.createLinearGradient(0, base - 60, 0, base); b.addColorStop(0, 'rgba(96,70,26,0)'); b.addColorStop(1, 'rgba(96,70,26,.22)'); c.fillStyle = b; c.fillRect(x0, base - 60, x1 - x0, 60);
  c.restore();
}

/* ---------- 牆 ---------- */
const hx = s => [1, 3, 5].map(i => parseInt(s.substr(i, 2), 16)), WL = [[0, '#DEEBC8', '#F4F7E3'], [CUT[3], '#DEEBC8', '#F4F7E3'], [CUT[3] + 8, '#E4E9CC', '#F3F3E0'], [CUT[4], '#E4E9CC', '#F3F3E0'], [CUT[4] + 16, '#EEE6C3', '#F7F0DA'], [CUT[5], '#EEE6C3', '#F7F0DA'], [CUT[5] + 18, '#F8D98C', '#FBEBC8'], [999, '#F8D98C', '#FBEBC8']].map(a => [a[0], hx(a[1]), hx(a[2])]);
function wallC(f) { let i = 1; while (WL[i][0] <= f) i++; const a = WL[i - 1], b = WL[i], t = (f - a[0]) / (b[0] - a[0]), m = q => 'rgb(' + [0, 1, 2].map(j => lp(a[q][j], b[q][j], t).toFixed(1)).join() + ')'; return [m(1), m(2)]; }
function foliage(c, C, f, oy) {
  const e = E.sio(cl((f - 207) / 23)), gust = 1 + .35 * wind(f), dx = 5.5 * Math.sin(f / 30), dy = 3 * Math.sin(f / 41 + 1);
  const put = (im, x, y, s, a, r) => { c.save(); c.globalAlpha = a; c.translate(C.cx + (x - 330) * C.z, C.cy + (y - 414) * C.z + oy); c.rotate(r); c.drawImage(im, 0, 0, s * C.z, s * C.z); c.restore(); };
  if (e < 1) put(IM['fol-a'], 150 + dx + 1560 * e, -70 + dy + 60 * e, 1300, .17 * gust, .02 * Math.sin(f / 37));
  if (e > 0) put(IM['fol-b'], -60 + dx - 1640 * (1 - e), -60 + dy - 60 * (1 - e), 1420, .16 * gust, .02 * Math.sin(f / 37));
}
function foliageT(c, C, f, oy) {
  const e = E.sio(cl((f - 207) / 23)), dx = 6 * Math.sin(f / 30 + .4), put = (im, x, y, a) => { c.save(); c.globalAlpha = a; c.translate(C.cx, C.cy + oy); c.scale(C.z, C.z); c.translate(-330, -414); c.transform(1.35, 0, -.34, .62, x, y); c.drawImage(im, 0, 0, 1000, 1000); c.restore(); };
  if (e < 1) put(IM['fol-a'], 260 + dx + 1700 * e, 1084, .15); if (e > 0) put(IM["fol-b"], -45 + dx - 1800 * (1 - e), 1084, .15);
}

/* ---------- 一格 ---------- */
function scene(c, f) {
  const C = cam(f), w = wood(f), g = twigAt(w), oy = lift(f), P = plumState(f, g), S = (x, y) => [C.cx + (x - 330) * C.z, C.cy + (y - 414) * C.z + oy];
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high';
  // 牆
  const wc = wallC(f), wg = c.createLinearGradient(0, oy, 0, 1250 + oy); wg.addColorStop(0, wc[0]); wg.addColorStop(1, wc[1]); c.fillStyle = wg; c.fillRect(0, 0, W, H);
  const lg = c.createRadialGradient(150, 260 + oy, 40, 150, 260 + oy, 1250); lg.addColorStop(0, 'rgba(255,255,236,.42)'); lg.addColorStop(.55, 'rgba(255,255,236,0)'); lg.addColorStop(1, 'rgba(96,92,40,.10)'); c.fillStyle = lg; c.fillRect(0, 0, W, H);
  foliage(c, C, f, oy);
  // 枝葉和梅子在牆上的影子
  const poses = LF.map(l => leafPose(l, f, g, w)), dropped = f >= PLK + 2;
  c.save(); c.globalAlpha = .17; { const st = 12, im = IM['branch-sh']; for (let sx = 0; sx < W; sx += st) { const wx = (sx - C.cx) / C.z + 330 - 62, s0 = wx + 60, sw = st / C.z; c.drawImage(im, cl(s0, 0, 1200 - sw), 0, sw, 240, sx, C.cy + (96 - 40 + 112 + w.br * bell(wx) - 414) * C.z + oy, st, 240 * C.z); } } c.restore();
  LF.forEach((l, i) => { if (l.id === 'drop' && dropped) return; drawLeafShadow(c, C, l, poses[i], oy, .17); });
  mates(c, C, f, w, oy, 1);
  const cy = cyc(f), sh = { x: P.x + 66, y: P.y + 112 };
  let u = 0; if (cy) u = f <= cy.m1 ? seg(f, cy.m0, cy.m1) : f >= cy.d1 ? 1 - seg(f, cy.d1, cy.b1, E.p2o) : 1;
  if (P.hang) { const p = S(sh.x, sh.y); morph(c, 'cuimei', 0, p[0], p[1], (cy ? .28 * (1 - cl(u * 3)) + .10 * u : .28) * lp(1, .72, (C.z - 1) / 3.214), C.z); }
  // 桌面
  const ty = S(0, TBL)[1];
  if (ty < H) {
    const a = c.createLinearGradient(0, ty - 46, 0, ty); a.addColorStop(0, 'rgba(92,78,30,0)'); a.addColorStop(1, 'rgba(92,78,30,.13)'); c.fillStyle = a; c.fillRect(0, ty - 46, W, 46);
    c.save(); c.beginPath(); c.rect(0, ty, W, H - ty); c.clip(); c.drawImage(IM.table, C.cx - 330 * C.z, ty, 1080 * C.z, 1120 * C.z);
    const y5 = seg(f, CUT[5], CUT[5] + 18); c.fillStyle = 'rgba(250,206,110,' + (.05 + .10 * y5) + ')'; c.fillRect(0, ty, W, H - ty); foliageT(c, C, f, oy); c.restore();
  }
  // 台階和商品
  const q6 = E.p2io(cl((f - ST6.up) / 11));
  if (f >= CUT[6]) {                                     // 先出字，再升台階；三樣一件一件放上去，都是有顏色的
    plinth(c, 330, 560, 1172 + oy, 258 * q6, 13); plinth(c, 118, 336, 1172 + oy, 172 * q6, 13);
    const j = 1 + .035 * kick(f - ST6.up - 11, 8, .3); product(c, 'meijiang', lp(385, 218, q6), lp(BASE, 1001, q6) + oy, lp(500, 410, q6), 1, f, 2 - j, j, 1);
    const st = (k, x, base, h, l) => { const u = cl((f - (l - DROP)) / DROP); if (u <= 0) return; const sq = 1 - .055 * kick(f - l + 1, 8, .28); product(c, k, x, lp(-30, base, E.p2o(u)) + oy, h, 1, f, 2 - sq, sq, 1); };   // 從畫面上面放下來，快到的時候慢
    st('meijing', 446, 1172 - 250, 166, ST6.a); st('zisumei', 463, BASE + 5, 282, ST6.c); st('cuimei', 327, BASE + 5, 282, ST6.b);
  } else if (cy) {
    const q = PR[cy.k], yp = BASE - q.h / 2, d = f - cy.m1;
    if (u < 1) { const down = f <= cy.m1, ex = down ? E.p1o(u) : u, ey = down ? u * u : u; morph(c, cy.k, down ? E.p1io(u) : u, lp(sh.x, cy.x, ex), lp(sh.y, yp, ey), lp(.26, .62, u) * (down ? 1 : .35 + .65 * u), 1); }
    else { let lv = f >= cy.d0 ? 1 - E.p2i(cl((f - cy.d0) / (cy.d1 - cy.d0))) : E.p2o(cl((f - cy.f0) / (cy.f1 - cy.f0))); if (f < cy.f0) lv = 0; const sq = 1 - .055 * kick(d, 8, .3) - (cy.f0 > cy.m1 + 1 ? .05 * kick(f - cy.f0, 8, .28) : 0) + (f >= cy.d0 ? .03 * kick(f - cy.d0, 9, .3) : 0), bo = q.lay ? (f < cy.d0 ? 1 - E.p2o(cl((d - .5) / 6)) : E.p2i(cl((f - cy.d0) / (cy.d1 - cy.d0)))) : 0; product(c, cy.k, cy.x, BASE, q.h, lv, f, 2 - sq, sq, 1, cl(d / 5), bo); }
  }
  // 枝、葉、梅子
  mates(c, C, f, w, oy, 0);
  LF.forEach((l, i) => { if (l.back) drawLeaf(c, C, l, poses[i], oy); });
  drawBranch(c, C, w.br, oy);
  drawTwig(c, C, g, oy);
  LF.forEach((l, i) => { if (!l.back && !l.front && !(l.id === 'drop' && dropped)) drawLeaf(c, C, l, poses[i], oy); });
  const dim = .28 * (1 - E.p1io(cl((f - 54) / 16)));
  const D = PS * C.z;
  if (P.hang) {
    const ml = LF[0], mp = poses[0], n = plumTex(f, D, dim, (x, n) => {       // 主葉投在梅子上的影子
      const k = n / PS, im = IM['leaf-a-sh'], s = ml.L / 300 * k; x.save(); x.globalAlpha = .42; x.translate(n / 2, n / 2); x.rotate(-P.rot); x.translate((mp.x + 13 - P.x) * k, (mp.y + 27 - P.y) * k); x.rotate(mp.a + .05); x.scale(s, s * 1.05); x.drawImage(im, -50, -143); x.restore();
    });
    const p = S(P.x, P.y); c.save(); c.translate(p[0], p[1]); c.rotate(P.rot); c.drawImage(PC, 0, 0, n, n, -D / 2, -D / 2, D, D); c.restore();
    // 果梗：從小枝末端進到蒂窩
    const ca = Math.cos(P.rot), sa = Math.sin(P.rot), ex = P.x + 7 * ca + 112 * sa, ey = P.y + 7 * sa - 112 * ca, A = S(g.tx, g.ty), B = S(ex, ey), L = Math.hypot(B[0] - A[0], B[1] - A[1]);
    c.save(); c.translate(A[0], A[1]); c.rotate(Math.atan2(B[1] - A[1], B[0] - A[0])); const tw = C.z > 1.6 ? IM.twig : twigS; c.beginPath(); c.moveTo(-3 * C.z, -4 * C.z); c.lineTo(L, -3.1 * C.z); c.quadraticCurveTo(L + 3.4 * C.z, 0, L, 3.1 * C.z); c.lineTo(-3 * C.z, 4 * C.z); c.clip(); c.drawImage(tw, tw.width * .3, tw.height * .28, tw.width * .22, tw.height * .44, -3 * C.z, -4 * C.z, L + 7 * C.z, 8 * C.z);
    const sg = c.createLinearGradient(L * .45, 0, L, 0); sg.addColorStop(0, 'rgba(24,34,10,0)'); sg.addColorStop(1, 'rgba(24,34,10,.55)'); c.fillStyle = sg; c.fillRect(L * .4, -5 * C.z, L, 10 * C.z); c.restore();
  } else {                                                                    // 斷掉以後留在枝上的一小截
    const A = S(g.tx, g.ty); c.save(); c.translate(A[0], A[1]); c.rotate(1.5 + swingStub(f)); c.drawImage(twigS, 110, 13, 40, 24, -2, -4, 15, 8); c.fillStyle = '#C9C98A'; c.beginPath(); c.ellipse(13, 0, 1.8, 3.4, 0, 0, 7); c.fill(); c.restore();
  }
  knot(c, C, g, oy); drawLeaf(c, C, LF[0], poses[0], oy);
  fallLeaf(c, f); nextOne(c, f);
  if (!P.hang) {
    const y = P.y + oy, k = cl(1 - P.h / 420), gy = PY + 66 * 1 + oy, r = 140 * P.s; c.save(); if (k > 0) { contact(c, P.x + r * .24 + P.h * .10, gy - 2, r * 1.2 + P.h * .10, r * .21 + P.h * .02, .32 * k * k); contact(c, P.x + 4, gy, r * .66, r * .10, .58 * k * k * k); } c.restore();
    const D = PS * P.s, n = plumTex(f, D, 0, null); c.save(); c.translate(P.x, y); c.scale(2 - P.sy, P.sy); c.rotate(P.rot); c.drawImage(PC, 0, 0, n, n, -D / 2, -D / 2, D, D); c.restore();
  }
  // 牆和桌面的細紋，也用來打散色帶
  c.save(); c.globalCompositeOperation = 'overlay'; c.fillStyle = wallPat; c.fillRect(0, 0, W, H); c.restore();
}
function knot(c, C, g, oy) {                                                    // 小枝末端的芽節，蓋住梗和葉柄接上去的地方
  const z = C.z, r = 5.2 * z, x = C.cx + (g.tx - 330) * z, y = C.cy + (g.ty - 414) * z + oy, h = c.createRadialGradient(x - r * .4, y - r * .5, r * .1, x, y, r * 1.1); h.addColorStop(0, '#A89A5C'); h.addColorStop(.55, '#6F6238'); h.addColorStop(1, '#2E2814'); c.fillStyle = h; c.beginPath(); c.ellipse(x, y, r * 1.05, r * .92, .4, 0, 7); c.fill();
}
const swingStub = f => .25 * kick(f - PLK, 9, .12);
function fallLeaf(c, f) {                                                      // 梗斷時整枝一震，右邊掉下一片葉子，走畫面右緣，不擋字
  if (f < PLK + 2) return; const s = cl((f - PLK - 2) / 60), X = 772, Y = 1598, x0 = 993, y0 = 214, dr = q => (q - (1 - Math.exp(-8 * q)) / 8) / (1 - (1 - Math.exp(-8)) / 8);
  const y = lp(y0, Y, dr(s)), fade = 1 - E.sio(cl((s - .78) / .22)), x = lp(x0, 1012, cl(s * 2.2)) + 24 * Math.sin(s * 10.6) * fade + (X - 1012) * E.p2io(cl((s - .70) / .30));
  const rot = lp(.40, .471 + (Math.cos(s * 10.6) - 1) * .42, fade), tilt = lp(.78, .50 + .50 * Math.abs(Math.cos(s * 7.9)), fade), oy = liftP(f), h = Y - y, im = IM['leaf-a'], q = 168 / im.width;
  const sh = (x1, y1, a, ks) => { c.save(); c.globalAlpha = a; c.translate(x1, y1); c.rotate(rot); c.scale(168 / 300, 168 / 300 * tilt); c.drawImage(IM['leaf-a-' + ks], -200, -143); c.restore(); };
  if (y < 1010) sh(x + 62, y + 112, .17 * cl((1010 - y) / 90), 's');
  const k = cl(1 - h / 460); if (k > 0) sh(x + 9 + h * .16, Y + 9 + oy, .36 * k * k, 'sh');
  c.save(); c.translate(x, y + oy); c.rotate(rot); c.scale(q, q * tilt); c.drawImage(im, -im.width / 2, -im.height / 2); c.restore();
}

/* ---------- 快的地方每格多算幾次再平均，等於快門 ---------- */
const SH = .40;                                          // 快門開多久（格）
function speed(f) {
  const a = f - SH / 2, b = f + SH / 2, A = cam(a), B = cam(b), pa = plumState(a, twigAt(wood(a))), pb = plumState(b, twigAt(wood(b)));
  let m = Math.hypot(pb.x - pa.x, pb.y - pa.y) * B.z + Math.abs(B.z - A.z) / B.z * 760 + Math.abs(lift(b) - lift(a)); const c = cyc(f); if (c && (f < c.m1 || f > c.d1)) m = Math.max(m, 24); if (c && c.k === 'meijing' && f < c.f0) m = Math.max(m, 14);
  if (f > 207 && f < 230) m = Math.max(m, 40 * wind(f)); if (f > ST6.up && f < ST6.up + 11) m = Math.max(m, 24); for (const l of [ST6.a, ST6.b, ST6.c]) if (f > l - DROP - 1 && f < l) m = Math.max(m, 340 * SH * Math.pow(cl(1 - (f - l + DROP) / DROP), 2)); if (f > G0 - 1 && f < G0 + 8) m = Math.max(m, 30); return m;
}
function draw(f) {
  f = cl(f, 0, END - .001); const m = speed(f), n = m < 3 ? 1 : Math.min(24, 3 + Math.floor(m / 2.4)); out.setTransform(1, 0, 0, 1, 0, 0); out.globalCompositeOperation = 'source-over';
  if (n === 1) { scene(out, f); return; }
  acc.globalCompositeOperation = 'source-over'; for (let i = 0; i < n; i++) { scene(bx, Math.max(0, f + SH * ((i + .5) / n - .5))); acc.setTransform(1, 0, 0, 1, 0, 0); acc.globalAlpha = 1 / (i + 1); acc.drawImage(buf, 0, 0); } acc.globalAlpha = 1; out.drawImage(AC, 0, 0);
}

/* ---------- 字 ---------- */
const $ = i => document.getElementById(i), zoom = $('zoom1'), cai = [1, 2, 3, 4, 5].map(i => $('cai' + i)), num = [1, 2, 3].map(i => $('n' + i));
// 電話分三段各被拉一下再彈回去，跟「採」同一個動作，順便幫人把號碼斷成三段記
const TUG = [490, 503, 516], tug = d => d <= 0 ? 0 : d < 5 ? E.p1io(d / 5) : resp(d - 5, 7, .34);
function type(f) {
  const C = cam(f), v = hand(f); gsap.set(zoom, { x: C.cx - 540, y: C.cy - 870, scale: C.z / Z0 });
  gsap.set(cai[0], { y: v * Z0, rotation: 3.5 * v / 17 }); for (let i = 1; i < 5; i++) gsap.set(cai[i], { y: v, rotation: 7 * cl(v / 70, -.3, 1.15) });
  $('why').style.visibility = f >= 25.5 ? 'visible' : 'hidden';
  num.forEach((e, i) => gsap.set(e, { y: 15 * tug(f - TUG[i]) }));
}
let last = -1;
function at(sec) { const f = Math.round(sec * FPS * 1000) / 1000; if (f === last) return; last = f; type(f); draw(f); }

window.__timelines = window.__timelines || {};
const ready = Promise.all([load('wall', 'png'), ...Object.keys(need).map(n => load(n, 'webp')), document.fonts.load('900 100px Song9', '採'), document.fonts.load('700 48px Song7', '龍'), document.fonts.load('500 40px Hei5', '照'), document.fonts.load('600 171px Num6', '0')]).then(() => {
  prep(); at(0);
  const s = { t: 0 }, tl = gsap.timeline({ paused: true, onUpdate: () => at(tl.time()) });
  tl.to(s, { t: 19.8, duration: 19.8, ease: 'none' }, 0);
  window.addEventListener('hf-seek', e => at(e.detail.time));
  window.__film = { at, draw, hand, PULL, CY };
  window.__timelines.main = tl;
});
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {}; window.__hf.buildReady.film = ready;
})();
