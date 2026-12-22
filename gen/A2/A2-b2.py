# A2 新題 批次 A2-b2：傳導（cond）及對流（convn）
# 重點：傳導及對流的機制、對流路徑、日常情境圖
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math

TOPICS = {'cond': {'zh': '傳導', 'en': 'Conduction'},
          'convn': {'zh': '對流', 'en': 'Convection'}}
T = 'cond'


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    from decimal import Decimal, ROUND_HALF_UP
    if x == 0:
        return '0'
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    d = n - 1 - e
    v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    if abs(v) >= Decimal(10) ** (e + 1):
        d -= 1
        v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return '%.*f' % (max(d, 0), v)


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, n - 1) >= 10:
        e += 1; m = x / 10 ** e
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.4mm]}'


def arr(x1, y1, x2, y2, opt='thick'):
    """箭咀放在線中間。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, AR, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def loop(pts, opt='thick'):
    """閉合（或不閉合）路徑，每段中間一個箭咀。"""
    s = ''
    for (a, b), (c, d) in zip(pts[:-1], pts[1:]):
        s += arr(a, b, c, d, opt)
    return s


def flame(x, y, s=1.0):
    return (r'\draw[line width=0.6pt] (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f);'
            % (x - 0.16 * s, y, x - 0.34 * s, y + 0.35 * s, x - 0.08 * s, y + 0.6 * s, x, y + 0.95 * s,
               x + 0.08 * s, y + 0.6 * s, x + 0.34 * s, y + 0.35 * s, x + 0.16 * s, y) +
            r'\draw[line width=0.4pt] (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f);'
            % (x - 0.07 * s, y, x - 0.16 * s, y + 0.2 * s, x - 0.04 * s, y + 0.35 * s, x, y + 0.5 * s,
               x + 0.04 * s, y + 0.35 * s, x + 0.16 * s, y + 0.2 * s, x + 0.07 * s, y))


def burner(x, y, s=1.0):
    """本生燈：(x, y) 是燈管頂；火焰另畫。"""
    return (r'\draw[line width=0.6pt] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.13 * s, y, x + 0.13 * s, y - 1.0 * s) +
            r'\draw[line width=0.6pt] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.45 * s, y - 1.0 * s, x + 0.45 * s, y - 1.15 * s))


def lab(x, y, tx, pos='right', lx=None, ly=None, fs=r'\footnotesize'):
    """引線標籤：由 (x,y) 拉線到 (lx,ly)。"""
    if lx is None:
        return r'\node[%s,font=%s,inner sep=2pt,align=center] at (%.3f,%.3f) {%s};' % (pos, fs, x, y, tx)
    return (r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, lx, ly) +
            r'\node[%s,font=%s,inner sep=2pt,align=center] at (%.3f,%.3f) {%s};' % (pos, fs, lx, ly, tx))


def coil(x, y, w=0.8, h=0.3, n=6, vertical=False):
    """電熱線圈（鋸齒）。"""
    pts = []
    for i in range(n * 2 + 1):
        t = i / (n * 2)
        o = (h / 2 if i % 2 else -h / 2)
        pts.append((x - w / 2 + t * w, y + o) if not vertical else (x + o, y - w / 2 + t * w))
    return r'\draw[line width=0.7pt] ' + ' -- '.join('(%.3f,%.3f)' % p for p in pts) + ';'


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def Z(L, zh, en):
    return zh if L == 'zh' else en


def table(L, rows, cw=1.45, hw=2.6, rh=0.62):
    """rows: [((中標題, 英標題), [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        hh = h[0] if L == 'zh' else h[1]
        b += r'\node[align=center,font=\footnotesize] at (%.2f,%.2f) {%s};' % (hw / 2, y, hh)
        for c, v in enumerate(vals):
            vv = v if not isinstance(v, tuple) else (v[0] if L == 'zh' else v[1])
            b += r'\node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, vv)
    return b + END


# ---- 1. 熱水槽伸出四條塗蠟的棒 ----
def f_trough(L, lens, names, show=False):
    b = PIC
    b += r'\fill[gray!12] (0,0.05) rectangle (2.2,2.75);'
    b += r'\draw[thick] (0,3.1) -- (0,0) -- (2.2,0) -- (2.2,3.1);'
    b += r'\draw[gray] (0,2.75) -- (2.2,2.75);'
    b += r'\node[font=\footnotesize,align=center] at (0.6,0.45) {%s};' % Z(L, '沸水', 'boiling\\\\water')
    ys = [2.35, 1.75, 1.15, 0.55]
    x1 = 7.4
    for y, ln, nm in zip(ys, lens, names):
        b += r'\fill[gray!55] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (2.2 + ln, y - 0.13, x1, y + 0.13)
        b += r'\draw (1.2,%.3f) rectangle (%.3f,%.3f);' % (y - 0.08, x1, y + 0.08)
        b += r'\draw (%.3f,%.3f) rectangle (%.3f,%.3f);' % (2.2 + ln, y - 0.13, x1, y + 0.13)
        b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x1, y, nm)
        if show:
            b += r'\draw[gray] (2.2,%.3f) -- ++(0,0.2) (%.3f,%.3f) -- ++(0,0.2);' % (y + 0.16, 2.2 + ln, y + 0.16)
            b += r'\draw[{Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (2.2,%.3f) -- (%.3f,%.3f) node[%s,inner sep=1.5pt,font=\scriptsize] {%s cm};' % (y + 0.27, 2.2 + ln, y + 0.27, 'midway,above' if ln >= 1.2 else 'right', sf(ln * 2, 2))
    b += lab(6.6, 2.48, Z(L, '蠟', 'wax'), 'above', 6.6, 2.95)
    b += lab(2.2 + lens[0] / 2, 2.43, Z(L, '蠟已熔化的部分', 'part where wax has melted'), 'above', 3.2, 3.05) if not show else ''
    return b + END


# ---- 2. 斜放試管：冰在底、頂部加熱 ----
def f_icetube(L):
    b = PIC
    b += r'\begin{scope}[rotate=25]'
    b += r'\fill[gray!12] (0.35,-0.35) rectangle (4.6,0.35); \fill[gray!12] (0.35,0) circle (0.35);'
    b += r'\draw[thick] (5.2,0.35) -- (0.35,0.35) arc[start angle=90,end angle=270,radius=0.35] -- (5.2,-0.35);'
    b += r'\draw[gray] (4.6,-0.35) -- (4.6,0.35);'
    b += r'\draw[fill=white] (0.15,-0.25) rectangle (0.85,0.25);'
    b += r'\draw[line width=0.3pt] (0.15,-0.25) -- (0.85,0.25) (0.15,0.25) -- (0.85,-0.25) (0.5,-0.25)--(0.5,0.25);'
    b += r'\draw[line width=0.6pt] (0.95,-0.3) -- (0.95,0.3) (1.05,-0.3) -- (1.05,0.3) (1.15,-0.3) -- (1.15,0.3) (0.9,0.15) -- (1.2,0.15) (0.9,-0.15) -- (1.2,-0.15) (0.9,0) -- (1.2,0);'
    for (bx, by) in [(3.7, 0.1), (3.95, -0.12), (4.2, 0.12), (4.35, -0.05), (3.5, -0.15)]:
        b += r'\draw[line width=0.4pt] (%.2f,%.2f) circle (0.06);' % (bx, by)
    b += r'\end{scope}'
    # 火焰在 x≈3.9 沿管的位置下方
    cx, cy = 3.9 * math.cos(math.radians(25)) + 0.35 * math.sin(math.radians(25)), 3.9 * math.sin(math.radians(25)) - 0.35 * math.cos(math.radians(25))
    b += flame(cx, cy - 1.05, 1.0) + burner(cx, cy - 1.05, 1.0)
    b += lab(0.55, -0.25, Z(L, '冰', 'ice'), 'below', 0.55, -1.0)
    b += lab(0.95, 0.75, Z(L, '鐵絲網（把冰壓在管底）', r'wire gauze\\(keeps the ice at the bottom)'), 'left', 0.3, 1.5)
    b += lab(3.95, 2.0, Z(L, '頂部的水沸騰', 'water at the top boils'), 'above', 4.2, 2.8)
    b += lab(cx + 0.2, cy - 0.6, Z(L, '本生燈', 'Bunsen burner'), 'right', cx + 1.3, cy - 1.4)
    b += lab(2.3, 1.15, Z(L, '水', 'water'), 'above', 2.0, 2.1)
    return b + END


# ---- 3. 木/黃銅棒包紙放在火焰上 ----
def f_paper(L):
    b = PIC
    b += r'\fill[gray!35] (-3,-0.18) rectangle (0,0.18); \draw (-3,-0.18) rectangle (0,0.18);'
    b += r'\draw (0,-0.18) rectangle (3,0.18);'
    b += r'\draw[line width=0.5pt,dashed] (-1.3,-0.26) rectangle (1.3,0.26);'
    b += flame(0, -1.25, 1.0) + burner(0, -1.25, 1.0)
    b += lab(-2.3, 0.18, Z(L, '木', 'wood'), 'above', -2.3, 0.7)
    b += lab(2.3, 0.18, Z(L, '黃銅', 'brass'), 'above', 2.3, 0.7)
    b += lab(-0.6, 0.26, Z(L, '包着棒的紙（虛線）', 'paper wrapped round the rod (dashed)'), 'above', 0.0, 0.95)
    b += lab(0.25, -0.9, Z(L, '本生燈', 'Bunsen burner'), 'right', 1.2, -1.7)
    return b + END


# ---- 4. 鋁塊與塑膠塊上的冰塊 ----
def f_iceblocks(L, labs=('X', 'Y')):
    b = PIC
    for x0, t, nm in [(0, Z(L, '鋁塊', 'aluminium block'), labs[0]), (4, Z(L, '塑膠塊', 'plastic block'), labs[1])]:
        b += r'\draw[thick] (%.2f,0) rectangle (%.2f,0.8);' % (x0, x0 + 2.6)
        if x0 > 0:
            b += r'\fill[gray!35] (%.2f,0.02) rectangle (%.2f,0.78); \draw[thick] (%.2f,0) rectangle (%.2f,0.8);' % (x0 + 0.02, x0 + 2.58, x0, x0 + 2.6)
        b += r'\draw[fill=white] (%.2f,0.8) rectangle (%.2f,1.4);' % (x0 + 1.0, x0 + 1.6)
        b += r'\draw[line width=0.3pt] (%.2f,1.25) -- (%.2f,1.32) (%.2f,0.95) -- (%.2f,1.1);' % (x0 + 1.1, x0 + 1.25, x0 + 1.4, x0 + 1.5)
        b += r'\node[below,font=\footnotesize] at (%.2f,-0.05) {%s %s};' % (x0 + 1.3, nm, t)
        b += lab(x0 + 1.6, 1.25, Z(L, '冰塊', 'ice cube'), 'right', x0 + 2.2, 1.7)
    b += r'\draw[thick] (-0.4,0) -- (7.0,0);'
    return b + END


# ---- 5. 銅鐵複合棒、圖釘 ----
def f_pins(L):
    b = PIC
    b += r'\draw (-3.6,-0.1) rectangle (0,0.1);'
    b += r'\fill[gray!35] (0,-0.1) rectangle (3.6,0.1); \draw (0,-0.1) rectangle (3.6,0.1);'
    for x, nm in [(-3.0, 'A'), (-1.5, 'B'), (1.5, 'C'), (3.0, 'D')]:
        b += r'\fill[gray!70] (%.2f,-0.12) ellipse (0.13 and 0.07);' % x
        b += r'\draw (%.2f,-0.15) -- (%.2f,-0.42); \draw[line width=1.4pt] (%.2f,-0.42) -- (%.2f,-0.42);' % (x, x, x - 0.15, x + 0.15)
        b += r'\node[below,inner sep=2pt] at (%.2f,-0.45) {%s};' % (x, nm)
    b += flame(0, -1.15, 0.9) + burner(0, -1.15, 0.9)
    b += r'\node[above,font=\footnotesize] at (-1.8,0.1) {%s};' % Z(L, '銅', 'copper')
    b += r'\node[above,font=\footnotesize] at (1.8,0.1) {%s};' % Z(L, '鐵', 'iron')
    b += lab(-3.12, -0.12, Z(L, '以蠟黏住的圖釘', 'drawing pins stuck on with wax'), 'below', -3.4, -1.0)
    b += r'\draw[gray] (-1.5,-0.45) -- (-1.5,-0.42);'
    return b + END


# ---- 5b. 沸水槽兩側的銅棒和鐵棒，各黏兩枚圖釘 ----
def f_pins2(L):
    b = PIC
    b += r'\fill[gray!15] (-0.9,0.02) rectangle (0.9,1.5); \draw[thick] (-0.9,1.9) -- (-0.9,0) -- (0.9,0) -- (0.9,1.9); \draw[gray] (-0.9,1.5) -- (0.9,1.5);'
    b += r'\node[font=\footnotesize] at (0,0.45) {%s};' % Z(L, '沸水', 'boiling water')
    b += r'\draw (-4.2,0.93) rectangle (-0.3,1.07);'
    b += r'\fill[gray!35] (0.3,0.93) rectangle (4.2,1.07); \draw (0.3,0.93) rectangle (4.2,1.07);'
    for x, nm in [(-1.9, 'P$_1$'), (-3.3, 'P$_2$'), (1.9, 'Q$_1$'), (3.3, 'Q$_2$')]:
        b += r'\fill[gray!70] (%.2f,0.91) ellipse (0.13 and 0.07);' % x
        b += r'\draw (%.2f,0.88) -- (%.2f,0.61); \draw[line width=1.4pt] (%.2f,0.61) -- (%.2f,0.61);' % (x, x, x - 0.15, x + 0.15)
        b += r'\node[below,inner sep=2pt] at (%.2f,0.58) {%s};' % (x, nm)
    b += r'\node[above,font=\footnotesize] at (-2.6,1.07) {%s};' % Z(L, '銅棒', 'copper rod')
    b += r'\node[above,font=\footnotesize] at (2.6,1.07) {%s};' % Z(L, '鐵棒', 'iron rod')
    b += flame(0, -1.15, 0.9) + burner(0, -1.15, 0.9)
    return b + END


# ---- 6. 兩條棒由熱水傳熱到小杯水 ----
def f_thermorods(L, Tw='80 °C'):
    b = PIC
    b += r'\fill[gray!12] (-1,0.02) rectangle (1,2.0); \draw[thick] (-1,2.5) -- (-1,0) -- (1,0) -- (1,2.5); \draw[gray] (-1,2.0) -- (1,2.0);'
    b += r'\node[font=\footnotesize,align=center] at (0,0.6) {%s\\%s};' % (Z(L, '熱水', 'hot water'), Tw.replace('°C', r'$^\circ$C'))
    for sgn, nm in [(-1, 'X'), (1, 'Y')]:
        x0, xe = 0.3 * sgn, 3.0 * sgn
        b += r'\draw[line width=0.6pt] (%.2f,1.45) -- (%.2f,1.45) -- (%.2f,0.35);' % (x0, xe - 0.0, xe)
        b += r'\draw[line width=0.6pt] (%.2f,1.27) -- (%.2f,1.27) -- (%.2f,0.35);' % (x0, xe - 0.18 * sgn, xe - 0.18 * sgn)
        b += r'\draw[line width=0.6pt] (%.2f,0.35) -- (%.2f,0.35);' % (xe, xe - 0.18 * sgn)
        b += r'\node[above] at (%.2f,1.45) {%s};' % (1.9 * sgn, nm)
        cx = xe + 0.0 * sgn - 0.09 * sgn
        bx0, bx1 = cx - 0.75, cx + 0.75
        b += r'\fill[gray!8] (%.2f,0.02) rectangle (%.2f,0.75); \draw[thick] (%.2f,1.05) -- (%.2f,0) -- (%.2f,0) -- (%.2f,1.05); \draw[gray] (%.2f,0.75) -- (%.2f,0.75);' % (bx0, bx1, bx0, bx0, bx1, bx1, bx0, bx1)
        tx = cx + 0.42 * sgn
        b += thermometer(tx, 0.25, length=2.0, level=0.15)
    b += lab(-3.3, 0.5, Z(L, '冷水', 'cold water'), 'left', -4.1, 0.5)
    b += lab(-3.6, 1.9, Z(L, '溫度計', 'thermometer'), 'left', -4.1, 2.2)
    b += ''
    return b + END


# ---- 7. 電腦晶片散熱器 ----
def f_heatsink(L):
    b = PIC
    b += r'\draw[thick] (-0.6,0) rectangle (5.6,0.2);'
    b += r'\fill (1.6,0.2) rectangle (3.4,0.55);'
    b += r'\fill[gray!60] (1.6,0.55) rectangle (3.4,0.62);'
    b += r'\fill[gray!15] (0.8,0.62) rectangle (4.2,0.95); \draw (0.8,0.62) rectangle (4.2,0.95);'
    for i in range(9):
        x = 0.85 + i * 0.4
        b += r'\fill[gray!15] (%.2f,0.95) rectangle (%.2f,2.5); \draw (%.2f,0.95) rectangle (%.2f,2.5);' % (x, x + 0.12, x, x + 0.12)
    b += lab(3.4, 0.38, Z(L, '晶片', 'chip'), 'right', 4.6, 0.45)
    b += lab(1.6, 0.59, Z(L, '散熱膏', 'thermal paste'), 'left', 0.2, 0.9)
    b += lab(4.21, 1.6, Z(L, '鋁製散熱器的鰭片', 'fins of the aluminium heat sink'), 'right', 4.6, 2.1)
    b += lab(-0.6, 0.1, Z(L, '電路板', 'circuit board'), 'left')
    return b + END


# ---- 8. 鐵絲網放在本生燈上 ----
def f_gauze(L):
    b = PIC
    b += r'\begin{scope}' + r'\clip (-2,-2) rectangle (2,0.0);' + flame(0, -1.2, 1.9) + r'\end{scope}'
    b += burner(0, -1.2, 1.0)
    b += r'\draw[line width=1.2pt] (-1.6,0) -- (1.6,0);'
    for i in range(17):
        x = -1.6 + i * 0.2
        b += r'\draw[line width=0.3pt] (%.2f,-0.06) -- (%.2f,0.06);' % (x, x)
    for x in (-0.25, 0.0, 0.25):
        b += r'\draw[dashed,gray] (%.2f,0.1) .. controls (%.2f,0.5) and (%.2f,0.8) .. (%.2f,1.3);' % (x, x - 0.1, x + 0.1, x)
    b += lab(1.6, 0, Z(L, '銅絲網', 'copper gauze'), 'right')
    b += lab(0.2, -0.5, Z(L, '火焰', 'flame'), 'right', 1.2, -0.6)
    b += lab(0.25, 1.0, Z(L, '未燃燒的煤氣', 'unburnt gas'), 'right', 1.0, 1.15)
    b += lab(0.15, -1.6, Z(L, '本生燈', 'Bunsen burner'), 'right', 1.0, -1.8)
    return b + END


# ---- 9. 兩間屋頂有雪 ----
def f_roof(L):
    b = PIC
    for x0, nm, full in [(0, 'A', False), (4.4, 'B', True)]:
        b += r'\draw[thick] (%.2f,0) rectangle (%.2f,1.6);' % (x0, x0 + 3.0)
        b += r'\draw[thick] (%.2f,1.6) -- (%.2f,2.8) -- (%.2f,1.6);' % (x0 - 0.3, x0 + 1.5, x0 + 3.3)
        b += r'\draw (%.2f,0) rectangle (%.2f,0.9);' % (x0 + 1.2, x0 + 1.8)
        if full:
            b += r'\fill[gray!45] (%.2f,1.6) -- (%.2f,2.8) -- (%.2f,1.6) -- (%.2f,1.75) -- (%.2f,2.98) -- (%.2f,1.75) -- cycle;' % (x0 - 0.3, x0 + 1.5, x0 + 3.3, x0 + 3.3, x0 + 1.5, x0 - 0.3)
        else:
            for t0, t1 in [(0.02, 0.18), (0.85, 0.98)]:
                for side in (0, 1):
                    xa = x0 - 0.3 + (t0 * 1.8 if side == 0 else 3.6 - t1 * 1.8)
                    xb = x0 - 0.3 + (t1 * 1.8 if side == 0 else 3.6 - t0 * 1.8)
                    ya = 1.6 + (xa - x0 + 0.3) / 1.8 * 1.2 if side == 0 else 1.6 + (x0 + 3.3 - xa) / 1.8 * 1.2
                    yb = 1.6 + (xb - x0 + 0.3) / 1.8 * 1.2 if side == 0 else 1.6 + (x0 + 3.3 - xb) / 1.8 * 1.2
                    b += r'\fill[gray!45] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (xa, ya, xb, yb, xb, yb + 0.15, xa, ya + 0.15)
        b += r'\node[below] at (%.2f,-0.05) {%s %s};' % (x0 + 1.5, Z(L, '屋', 'House'), nm)
    b += r'\draw[thick] (-0.8,0) -- (8.2,0);'
    b += lab(7.2, 2.25, Z(L, '雪', 'snow'), 'right', 7.9, 2.6)
    return b + END


# ---- 10. 燈泡上的紙螺旋 ----
def f_spiral(L):
    b = PIC
    b += r'\draw[thick] (-1.5,4.6) -- (1.5,4.6); \draw (0,4.6) -- (0,3.95);'
    pts = []
    N = 240
    for i in range(N + 1):
        t = i / N * 6 * math.pi
        r = 0.1 + 0.8 * t / (6 * math.pi)
        pts.append((r * math.sin(t), 3.95 - 0.085 * t - 0.28 * r * math.cos(t) + 0.28 * 0.1))
    b += r'\draw[line width=0.7pt] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % p for p in pts)
    b += bulb(0, 0.6, 1.0)
    b += r'\draw[thick] (-0.6,-0.45) rectangle (0.6,-0.3);'
    for x in (-0.45, 0.0, 0.45):
        b += r'\draw[gray,%s] (%.2f,1.2) .. controls (%.2f,1.45) and (%.2f,1.6) .. (%.2f,1.9);' % (AR, x, x + 0.12, x - 0.12, x)
    b += lab(0.85, 2.7, Z(L, '紙螺旋', 'paper spiral'), 'right', 1.5, 2.9)
    b += lab(0.4, 0.75, Z(L, '亮着的燈泡', 'lit bulb'), 'right', 1.2, 0.6)
    b += lab(0.0, 4.3, Z(L, '線', 'thread'), 'right', 0.5, 4.3)
    return b + END


# ---- 11. 水缸：加熱器／冷卻管位置、各點 ----
def f_tank(L, heater=None, cooler=None, pts=(), W=6.0, H=3.4):
    """heater/cooler: ('bl'|'bc'|'br'|'tl'|'tc'|'tr')；pts: [(標籤, x, y)]"""
    b = PIC
    b += r'\fill[gray!10] (0,0) rectangle (%.2f,%.2f);' % (W, H - 0.3)
    b += r'\draw[thick] (0,%.2f) -- (0,0) -- (%.2f,0) -- (%.2f,%.2f);' % (H, W, W, H)
    b += r'\draw[gray] (0,%.2f) -- (%.2f,%.2f);' % (H - 0.3, W, H - 0.3)
    pos = {'bl': (0.9, 0.35), 'bc': (W / 2, 0.35), 'br': (W - 0.9, 0.35),
           'tl': (0.9, H - 0.75), 'tc': (W / 2, H - 0.75), 'tr': (W - 0.9, H - 0.75)}
    if heater:
        x, y = pos[heater]
        b += r'\draw[fill=white] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x - 0.55, y - 0.2, x + 0.55, y + 0.2) + coil(x, y, 0.9, 0.25, 6)
        b += r'\node[font=\footnotesize,%s] at (%.2f,%.2f) {%s};' % ('above' if heater[0] == 'b' else 'below', x, y + (0.2 if heater[0] == 'b' else -0.2), Z(L, '加熱器', 'heater'))
    if cooler:
        x, y = pos[cooler]
        b += r'\draw[fill=white] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x - 0.55, y - 0.22, x + 0.55, y + 0.22)
        for k in range(4):
            b += r'\draw[line width=0.3pt] (%.2f,%.2f) -- (%.2f,%.2f);' % (x - 0.45 + k * 0.28, y - 0.15, x - 0.3 + k * 0.28, y + 0.15)
        b += r'\node[font=\footnotesize,%s] at (%.2f,%.2f) {%s};' % ('below' if cooler[0] == 't' else 'above', x, y + (-0.22 if cooler[0] == 't' else 0.22), Z(L, '冰袋', 'ice pack'))
    for nm, x, y in pts:
        b += r'\fill (%.2f,%.2f) circle (1.8pt); \node[above right,inner sep=1.5pt] at (%.2f,%.2f) {%s};' % (x, y, x, y, nm)
    return b + END


# ---- 12. 四格選項：對流路徑 ----
def _beaker_panel(x0, kind):
    w, h = 2.2, 2.2
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,0) -- (%.2f,0) -- (%.2f,%.2f);' % (x0, h + 0.2, x0, x0 + w, x0 + w, h + 0.2)
    s += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (x0, h, x0 + w, h)
    s += flame(x0 + w / 2, -0.75, 0.7)
    c = x0 + w / 2
    L1 = [(c - 0.15, 0.35), (c - 0.15, h - 0.35), (x0 + 0.3, h - 0.35), (x0 + 0.3, 0.35), (c - 0.15, 0.35)]
    R1 = [(c + 0.15, 0.35), (c + 0.15, h - 0.35), (x0 + w - 0.3, h - 0.35), (x0 + w - 0.3, 0.35), (c + 0.15, 0.35)]
    if kind == 'ok':
        s += loop(L1) + loop(R1)
    elif kind == 'rev':
        s += loop(L1[::-1]) + loop(R1[::-1])
    elif kind == 'one':
        s += loop([(x0 + 0.3, 0.35), (x0 + 0.3, h - 0.35), (x0 + w - 0.3, h - 0.35), (x0 + w - 0.3, 0.35), (x0 + 0.3, 0.35)])
    elif kind == 'up':
        for xx in (c - 0.6, c, c + 0.6):
            s += arr(xx, 0.35, xx, h - 0.3)
    return s


def _room_panel(x0, kind):
    w, h = 2.6, 2.0
    s = r'\draw[thick] (%.2f,0) rectangle (%.2f,%.2f);' % (x0, x0 + w, h)
    s += r'\draw[fill=gray!35] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x0 + w - 0.5, h - 0.15, x0 + w, h - 0.45)
    a, bb = x0 + 0.35, x0 + w - 0.35
    lo, hi = 0.3, h - 0.65
    cw = [(bb, hi), (bb, lo), (a, lo), (a, hi), (bb - 0.2, hi)]   # 右邊向下
    if kind == 'ok':
        s += loop(cw)
    elif kind == 'rev':
        s += loop([(bb, lo), (bb, hi), (a, hi), (a, lo), (bb - 0.2, lo)])
    elif kind == 'top':
        s += loop([(bb - 0.1, hi), (a, hi), (a, hi - 0.6), (bb - 0.1, hi - 0.6), (bb - 0.1, hi - 0.05)])
    elif kind == 'up':
        for xx in (a + 0.3, (a + bb) / 2, bb - 0.3):
            s += arr(xx, lo, xx, hi)
    return s


def f_panels(L, kind, order):
    """order：四格的種類，例如 ['rev','ok','one','up']"""
    b = PIC
    step = 3.0 if kind == 'beaker' else 3.3
    for i, k in enumerate(order):
        x0 = i * step
        b += _beaker_panel(x0, k) if kind == 'beaker' else _room_panel(x0, k)
        wdt = 2.2 if kind == 'beaker' else 2.6
        b += r'\node[font=\normalsize] at (%.2f,%.2f) {%s};' % (x0 + wdt / 2, -1.05 if kind == 'beaker' else -0.4, 'ABCD'[i] + '.')
    if kind == 'room':
        b += lab(3 * step + 2.3, 1.75, Z(L, '冷氣機', 'air conditioner'), 'above', 3 * step + 2.3, 2.15)
    return b + END


# ---- 13. 玻璃環管 ----
def f_loop(L, heat='bl', ice='tr'):
    b = PIC
    W, H, t = 4.0, 3.0, 0.3
    b += r'\fill[gray!12] (0,0) rectangle (%.2f,%.2f); \fill[white] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (W, H, t, t, W - t, H - t)
    b += r'\draw[thick] (0,0) rectangle (%.2f,%.2f) (%.2f,%.2f) rectangle (%.2f,%.2f);' % (W, H, t, t, W - t, H - t)
    pos = {'bl': (0.15, 0.15), 'br': (W - 0.15, 0.15), 'tl': (0.15, H - 0.15), 'tr': (W - 0.15, H - 0.15)}
    hx, hy = pos[heat]
    if heat[0] == 'b':
        b += flame(hx + 0.1, -1.1, 0.9) + burner(hx + 0.1, -1.1, 0.9)
        b += lab(hx + 0.3, -1.6, Z(L, '本生燈', 'Bunsen burner'), 'right', hx + 1.0, -1.7)
    else:
        b += r'\draw[line width=0.8pt] ' + ' -- '.join('(%.3f,%.3f)' % (0.4 + 0.1 * i, H + 0.08 if i % 2 else H - t - 0.08) for i in range(9)) + ';'
        b += lab(0.8, H + 0.08, Z(L, '電熱線圈', 'heating coil'), 'above', 0.8, H + 0.55)
    ix, iy = pos[ice]
    if ice[0] == 't':
        b += r'\draw[fill=white] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (ix - 0.7, H, ix + 0.0, H + 0.45)
        b += r'\node[above,font=\footnotesize] at (%.2f,%.2f) {%s};' % (ix - 0.35, H + 0.45, Z(L, '冰', 'ice'))
    else:
        b += r'\draw[fill=white] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (ix - 0.7, -0.45, ix + 0.0, 0.0)
        b += r'\node[below,font=\footnotesize] at (%.2f,%.2f) {%s};' % (ix - 0.35, -0.45, Z(L, '冰袋', 'ice pack'))
    b += r'\node[font=\footnotesize,align=center] at (%.2f,%.2f) {%s};' % (W / 2, H / 2, Z(L, '玻璃環管\\\\（盛滿水）', 'glass loop\\\\(full of water)'))
    for nm, x, y in [('P', W / 2, H - t / 2), ('Q', W - t / 2, H / 2), ('R', W / 2, t / 2), ('S', t / 2, H / 2)]:
        b += r'\fill (%.2f,%.2f) circle (1.6pt);' % (x, y)
        b += r'\node[%s,inner sep=2pt] at (%.2f,%.2f) {%s};' % ({'P': 'below', 'Q': 'left', 'R': 'above', 'S': 'right'}[nm], x + {'P': 0, 'Q': -0.2, 'R': 0, 'S': 0.2}[nm], y + {'P': -0.2, 'Q': 0, 'R': 0.2, 'S': 0}[nm], nm)
    return b + END


# ---- 14. 兩個魚缸，加熱器位置不同 ----
def f_aquarium(L):
    b = PIC
    for x0, nm, top in [(0, 'X', False), (4.2, 'Y', True)]:
        b += r'\fill[gray!10] (%.2f,0) rectangle (%.2f,2.4); \draw[thick] (%.2f,2.7) -- (%.2f,0) -- (%.2f,0) -- (%.2f,2.7);' % (x0, x0 + 3.2, x0, x0, x0 + 3.2, x0 + 3.2)
        b += r'\draw[gray] (%.2f,2.4) -- (%.2f,2.4);' % (x0, x0 + 3.2)
        y = 0.35 if not top else 1.85
        b += r'\draw[fill=white,rounded corners=1pt] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x0 + 0.25, y - 0.12, x0 + 1.55, y + 0.12)
        b += r'\draw (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,3.0);' % (x0 + 0.25, y, x0 + 0.15, y, x0 + 0.15)
        b += r'\node[below] at (%.2f,-0.05) {%s %s};' % (x0 + 1.6, Z(L, '魚缸', 'Tank'), nm)
        b += r'\node[font=\footnotesize,%s] at (%.2f,%.2f) {%s};' % ('above' if not top else 'below', x0 + 0.9, y + (0.12 if not top else -0.12), Z(L, '加熱器', 'heater'))
    return b + END


# ---- 15. 杯中飲品浮着冰塊 ----
def f_drink(L):
    b = PIC
    b += r'\fill[gray!10] (0.08,0.05) -- (-0.15,3.0) -- (2.65,3.0) -- (2.42,0.05) -- cycle;'
    b += r'\draw[thick] (-0.3,3.6) -- (0,0) -- (2.5,0) -- (2.8,3.6);'
    b += r'\draw[gray] (-0.25,3.0) -- (2.75,3.0);'
    for x in (0.25, 1.05, 1.8):
        b += r'\draw[fill=white,rotate around={%d:(%.2f,3.0)}] (%.2f,2.75) rectangle (%.2f,3.25);' % (8 if x > 1 else -6, x + 0.25, x, x + 0.5)
    b += r'\fill (1.25,2.2) circle (1.6pt) node[right,inner sep=2pt] {P}; \fill (1.25,0.5) circle (1.6pt) node[right,inner sep=2pt] {Q};'
    b += lab(2.3, 3.1, Z(L, '冰塊', 'ice cubes'), 'right', 3.2, 3.4)
    b += lab(2.4, 1.4, Z(L, '汽水', 'soft drink'), 'right', 3.2, 1.4)
    return b + END


# ---- 16. 燒杯內的蠟燭及 T 形卡紙 ----
def f_candleT(L):
    b = PIC
    b += r'\draw[thick] (0,4.0) -- (0,0) -- (3.0,0) -- (3.0,4.0);'
    b += r'\draw[line width=1.2pt] (1.5,4.0) -- (1.5,2.3); \draw[line width=1.2pt] (1.0,4.0) -- (2.0,4.0);'
    b += r'\draw (0.55,0) rectangle (0.85,0.9); \draw (0.7,0.9) -- (0.7,1.0);' + flame(0.7, 1.0, 0.55)
    b += r'\draw[fill=white,rotate around={-25:(2.6,4.6)}] (2.4,4.55) rectangle (3.4,4.7);'
    for k in range(3):
        b += r'\draw[gray,dashed] (%.2f,4.45) .. controls (%.2f,4.2) .. (%.2f,4.0);' % (2.4 + 0.15 * k, 2.45 + 0.1 * k, 2.3 + 0.15 * k)
    b += lab(0.85, 0.5, Z(L, '蠟燭', 'candle'), 'right', 1.8, 0.6)
    b += lab(1.5, 2.55, Z(L, 'T 形卡紙', 'T-shaped card'), 'right', 3.3, 2.3)
    b += lab(3.2, 4.45, Z(L, '冒煙的紙', 'smouldering paper'), 'right', 3.6, 4.2)
    b += r'\node[font=\footnotesize] at (0.75,3.7) {X}; \node[font=\footnotesize] at (2.25,3.7) {Y};'
    return b + END


# ---- 17. 房間：地上暖爐、各點 ----
def f_room(L, pts, dev='heater_r'):
    b = PIC
    W, H = 7.0, 3.4
    b += r'\draw[thick] (0,0) rectangle (%.2f,%.2f);' % (W, H)
    if dev == 'heater_r':
        b += r'\draw[fill=white] (%.2f,0) rectangle (%.2f,0.9);' % (W - 1.3, W - 0.2)
        for k in range(5):
            b += r'\draw (%.2f,0.1) -- (%.2f,0.8);' % (W - 1.15 + k * 0.2, W - 1.15 + k * 0.2)
        b += r'\node[above,font=\footnotesize] at (%.2f,0.9) {%s};' % (W - 0.75, Z(L, '暖爐', 'heater'))
    for nm, x, y in pts:
        b += r'\fill (%.2f,%.2f) circle (1.8pt); \node[above right,inner sep=1.5pt] at (%.2f,%.2f) {%s};' % (x, y, x, y, nm)
    b += r'\draw[thick] (-0.3,0) -- (%.2f,0);' % (W + 0.3)
    return b + END


# ---- 18. 燒杯頂部加熱，兩支溫度計 ----
def f_beakertop(L):
    b = PIC
    b += r'\fill[gray!10] (0,0) rectangle (3.0,3.0); \draw[thick] (0,3.5) -- (0,0) -- (3.0,0) -- (3.0,3.5); \draw[gray] (0,3.0) -- (3.0,3.0);'
    b += r'\draw[fill=white] (0.35,2.55) rectangle (1.45,2.85);' + coil(0.9, 2.7, 0.9, 0.2, 6)
    b += r'\draw (0.45,2.85) -- (0.45,3.9) (1.35,2.85) -- (1.35,3.9);'
    b += thermometer(1.95, 2.35, length=1.9, level=0.6, label='T$_1$')
    b += thermometer(2.55, 0.35, length=3.9, level=0.12, label='T$_2$')
    b += lab(0.45, 3.5, Z(L, '浸入式加熱器', 'immersion heater'), 'left', -0.1, 3.9)
    b += lab(1.2, 1.2, Z(L, '水', 'water'), 'right')
    return b + END


# ---- 19. 燒杯：晶體在底部中央 ----
def f_crystal(L):
    b = PIC
    b += r'\fill[gray!10] (0,0) rectangle (3.4,2.6); \draw[thick] (0,3.0) -- (0,0) -- (3.4,0) -- (3.4,3.0); \draw[gray] (0,2.6) -- (3.4,2.6);'
    b += r'\fill (1.7,0.08) circle (0.08);'
    b += r'\draw[thick] (0.5,-0.25) -- (2.9,-0.25);' + r'\draw (0.7,-0.25) -- (0.7,-0.4) (2.7,-0.25)--(2.7,-0.4);'
    b += flame(1.7, -1.3, 0.9) + burner(1.7, -1.3, 0.9)
    b += lab(1.78, 0.1, Z(L, '高錳酸鉀晶體', 'potassium permanganate crystal'), 'right', 2.6, 0.9)
    b += lab(2.9, -0.25, Z(L, '鐵絲網', 'wire gauze'), 'right', 3.5, -0.4)
    for nm, x, y in [('P', 0.35, 1.3), ('Q', 1.7, 2.3), ('R', 3.05, 1.3)]:
        b += r'\fill (%.2f,%.2f) circle (1.5pt); \node[above,inner sep=2pt] at (%.2f,%.2f) {%s};' % (x, y, x, y, nm)
    return b + END


# ---- 20. 廚房抽油煙機 ----
def f_kitchen(L):
    b = PIC
    b += r'\draw[thick] (0,0) -- (0,3.6) -- (6,3.6) -- (6,0); \draw[thick] (-0.3,0) -- (6.3,0);'
    b += r'\draw (0,0) rectangle (3.4,1.2);'
    b += r'\draw[thick] (1.3,1.2) -- (1.3,1.3) (2.7,1.2) -- (2.7,1.3); \draw[thick] (1.2,1.3) -- (2.8,1.3);'
    b += r'\draw[thick] (1.4,1.32) rectangle (2.6,1.95);'
    b += r'\draw[thick,fill=white] (1.0,2.75) -- (3.0,2.75) -- (2.4,3.1) -- (1.6,3.1) -- cycle; \draw[thick] (1.75,3.1) -- (1.75,3.6) (2.25,3.1) -- (2.25,3.6);'
    b += lab(2.8, 2.9, Z(L, '抽油煙機', 'cooker hood'), 'right', 3.6, 3.1)
    b += lab(2.6, 1.7, Z(L, '湯煲', 'soup pot'), 'right', 3.6, 2.0)
    b += lab(3.4, 0.8, Z(L, '煤氣爐', 'gas stove'), 'right', 3.9, 0.8)
    b += r'\draw[line width=2pt,white] (6,2.5) -- (6,3.2); \draw (5.92,2.5) rectangle (6.08,3.2); \node[right] at (6.1,2.85) {X};'
    b += r'\draw[line width=2pt,white] (6,0.3) -- (6,1.0); \draw (5.92,0.3) rectangle (6.08,1.0); \node[right] at (6.1,0.65) {Y};'
    return b + END


Q = []
CHECK = []


def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        CHECK.append((d['opts_zh'], correct[0] if isinstance(correct, tuple) else correct, letter))
        CHECK.append((d['opts_en'], correct[1] if isinstance(correct, tuple) else correct, letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, correct, letter))
    d.update(kw)
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


# =====================================================================
# 傳導 MC（25）
# =====================================================================
T = 'cond'

Q.append(mc(1,
    r'一條玻璃棒的一端放在火焰中加熱，不久另一端也變熱。在玻璃棒中，能量主要如何由熱的一端傳到冷的一端？',
    r'One end of a glass rod is heated in a flame. Soon the other end also becomes hot. How is energy mainly transferred from the hot end to the cold end of the glass rod?',
    ('熱端的粒子振動得較劇烈，把能量逐一傳給鄰近的粒子', 'Particles at the hot end vibrate more vigorously and pass energy on to neighbouring particles'),
    [('熱端的粒子沿棒移動到冷端', 'Particles at the hot end move along the rod to the cold end'),
     ('玻璃內的自由電子把能量帶到冷端', 'Free electrons in the glass carry energy to the cold end'),
     ('熱的玻璃膨脹、密度下降而流向冷端', 'The hot glass expands, becomes less dense and flows to the cold end')], 'B',
    r'玻璃是非金屬，傳導靠粒子振動：熱端粒子振動加劇，碰撞鄰近粒子，把能量一個接一個傳下去。A：固體粒子只在固定位置振動，不會移到另一端；C：玻璃沒有自由電子（自由電子是金屬傳熱快的原因）；D：「流動」是對流，只在流體中出現。',
    r'Glass is a non-metal, so conduction is by particle vibration: particles at the hot end vibrate more and pass energy to their neighbours one by one. A: particles in a solid only vibrate about fixed positions and do not travel; C: glass has no free electrons (they explain why metals conduct well); D: flowing is convection, which occurs only in fluids.'))

Q.append(mc(1,
    r'金屬是熱的良導體，主要是因為金屬',
    r'Metals are good conductors of heat mainly because metals',
    ('有大量自由電子，它們移動得很快，能把能量迅速帶到較冷的部分', 'have many free electrons which move fast and carry energy quickly to the cooler parts'),
    [('的粒子可以在金屬內自由流動', 'have particles that can flow freely within the metal'),
     ('的密度較大，所以含有較多熱', 'are denser and so contain more heat'),
     ('的表面光亮，能反射熱', 'have shiny surfaces which reflect heat')], 'A',
    r'金屬內有大量自由電子，它們在熱的部分獲得動能，快速移動到較冷部分並與粒子碰撞，把能量傳出，所以傳導比只靠粒子振動快得多。B：金屬原子只振動，不會流動；C：物體不「含有熱」；D：反射與輻射有關，與傳導無關。',
    r'Metals contain many free electrons. They gain kinetic energy in the hot part, move quickly to cooler parts and collide with particles there, passing on energy, so conduction is much faster than by particle vibration alone. B: metal atoms only vibrate and do not flow; C: objects do not "contain heat"; D: reflection concerns radiation, not conduction.'))

Q.append(mc(1,
    r'四條大小相同的棒 P、Q、R 和 S 分別以銅、鋁、鐵和玻璃製成（次序未知），每條棒都塗上一層厚度相同的蠟，一端插入沸水中，如下圖所示。數分鐘後，各棒上的蠟熔化了不同的長度。哪一條棒最可能是銅棒？',
    r'Four rods P, Q, R and S of the same size are made of copper, aluminium, iron and glass (in an unknown order). Each rod is coated with a layer of wax of the same thickness and one end is put into boiling water, as shown. After a few minutes, the wax has melted over different lengths on the rods. Which rod is most likely the copper rod?',
    'Q', ['P', 'R', 'S'], 'B',
    r'銅是四種物料中最好的導體，能量沿銅棒傳得最快，所以蠟熔化的長度最長，即 Q。R 的蠟幾乎沒有熔化，是玻璃；P 和 S 是鐵和鋁。',
    r'Copper is the best conductor of the four, so energy travels fastest along it and the wax melts over the greatest length: Q. Hardly any wax on R has melted, so R is glass; P and S are iron and aluminium.',
    **figs(f_trough, [1.2, 2.8, 0.3, 1.9], ['P', 'Q', 'R', 'S'])))

Q.append(mc(2,
    r'一名學生把分別以銅、鋁、鐵和玻璃製成的四條棒塗上厚度相同的蠟，把每條棒的一端插入沸水中，比較數分鐘後各棒上蠟熔化的長度。為了公平比較四種物料的導熱能力，以下哪些因素必須保持相同？\\(1) 各棒的粗幼\\(2) 各棒浸入沸水中的長度\\(3) 各棒的質量',
    r'A student coats four rods made of copper, aluminium, iron and glass with wax of the same thickness, puts one end of each rod into boiling water, and compares the lengths over which the wax has melted after a few minutes. Which of the following must be kept the same to compare the four materials fairly?\\(1) the thickness of the rods\\(2) the length of each rod put into the boiling water\\(3) the mass of the rods',
    st('12'), [st('1'), st('23'), st('123')], 'C',
    r'(1) 較粗的棒每秒可傳導較多能量，須相同；(2) 浸入沸水的長度影響棒吸收能量的多少，須相同；(3) 不同物料密度不同，大小相同的棒質量必然不同，不能（也不需要）保持相同。',
    r'(1) A thicker rod conducts more energy per second, so thickness must be the same; (2) the length in the water affects how much energy enters the rod, so it must be the same; (3) different materials have different densities, so rods of the same size cannot (and need not) have the same mass.'))

Q.append(mc(3,
    r'一條塗了蠟的鐵棒的一端插入沸水中。過了很長時間後，鐵棒上的蠟只熔化到離水面某一距離便停止，不再增加。以下哪一項是最佳解釋？',
    r'One end of a wax-coated iron rod is put into boiling water. After a long time the wax on the rod stops melting at a certain distance from the water and the melted length no longer increases. Which of the following is the best explanation?',
    ('能量不斷由棒的表面散失到四周空氣，所以離沸水愈遠，棒的溫度愈低，超過某距離便低於蠟的熔點', 'Energy is continuously lost from the surface of the rod to the surrounding air, so the rod gets cooler farther from the water; beyond a certain distance it is below the melting point of wax'),
    [('鐵棒已吸收了它所能容納的最多熱量', 'The iron rod has absorbed the maximum amount of heat it can hold'),
     ('鐵棒內的自由電子已全部移到棒的另一端', 'All the free electrons in the iron rod have moved to the other end of the rod'),
     ('整條鐵棒已達到 100 °C，所以傳導停止', 'The whole iron rod has reached 100 °C, so conduction stops')], 'D',
    r'棒一面由沸水獲得能量，一面由表面散失能量到空氣，最後達到穩定：沿棒的溫度逐漸下降，在某一點以外低於蠟的熔點，蠟便不再熔化。A：物體不「容納熱」；B：電子只是傳遞能量，不會全部聚到一端；C：若整條棒都是 100 °C，全部蠟都應已熔化。',
    r'The rod gains energy from the boiling water and loses energy from its surface to the air until a steady state is reached: the temperature falls along the rod and beyond a certain point it is below the melting point of wax. A: objects do not "hold heat"; B: electrons transfer energy but do not all collect at one end; C: if the whole rod were at 100 °C, all the wax would have melted.'))

Q.append(mc(1,
    r'一名學生把一小塊冰用鐵絲網壓在試管底部，然後在試管頂部附近加熱，如下圖所示。頂部的水沸騰了，冰仍未熔化。這實驗顯示',
    r'A student keeps a small piece of ice at the bottom of a test tube with some wire gauze and heats the tube near the top, as shown. The water at the top boils while the ice has not melted. This experiment shows that',
    ('水是熱的不良導體', 'water is a poor conductor of heat'),
    [('冰是熱的良導體', 'ice is a good conductor of heat'),
     ('對流把熱水帶到試管底部', 'convection carries the hot water to the bottom of the tube'),
     ('鐵絲網阻擋了能量傳到冰', 'the wire gauze blocks energy from reaching the ice')], 'A',
    r'頂部的水已沸騰，但能量很難經水向下傳導到底部的冰，所以冰不熔化：水是不良導體。C：熱水密度較小，留在頂部，不會流到底部；B：實驗與冰的導熱能力無關；D：鐵絲網是金屬，是良導體，只用來把冰壓住（冰會浮起）。',
    r'The water at the top boils, yet very little energy is conducted down through the water to the ice, so the ice does not melt: water is a poor conductor. C: hot water is less dense and stays at the top; B: the experiment says nothing about ice as a conductor; D: the gauze is a metal (a good conductor) and only keeps the ice from floating up.',
    **figs(f_icetube)))

Q.append(mc(2,
    r'一小塊冰用鐵絲網壓在盛水試管的底部，然後在試管頂部附近加熱，如下圖所示，以顯示水是熱的不良導體。為甚麼要在試管頂部附近加熱，而不在底部加熱？',
    r'A small piece of ice is held at the bottom of a test tube of water by wire gauze, and the tube is heated near the top, as shown, to show that water is a poor conductor of heat. Why is the tube heated near the top rather than at the bottom?',
    ('受熱的水密度變小，會留在頂部，避免對流把能量帶到冰', 'Heated water becomes less dense and stays at the top, so convection does not carry energy to the ice'),
    [('頂部的玻璃較薄，傳熱較快', 'The glass is thinner at the top, so energy is transferred faster'),
     ('冰的密度較大，在頂部加熱會令冰上升', 'Ice is denser, so heating at the top makes the ice rise'),
     ('在底部加熱會令試管破裂', 'Heating at the bottom would crack the tube')], 'C',
    r'若在底部加熱，熱水會上升、冷水下沉，對流會很快把能量帶到冰，冰便熔化，無法證明水是不良導體。在頂部加熱時熱水留在頂部，能量只能靠傳導向下傳。A、D 不是實驗設計的原因；B：冰的密度比水小，所以要用鐵絲網壓住。',
    r'If the bottom were heated, hot water would rise and cold water sink; convection would quickly carry energy to the ice and melt it, so the experiment could not show that water is a poor conductor. Heated at the top, the hot water stays there and energy can only go down by conduction. A, D: not the reason for the design; B: ice is less dense than water, which is why gauze is needed.',
    **figs(f_icetube)))

Q.append(mc(2,
    r'一小塊冰用鐵絲網壓在盛水試管的底部。在試管頂部附近加熱時，頂部的水沸騰而冰仍未熔化；若改為在冰塊下方（試管底部）加熱，冰會較快熔化。這主要是因為',
    r'A small piece of ice is held at the bottom of a test tube of water by wire gauze. When the tube is heated near the top, the water there boils while the ice does not melt; if the tube is instead heated just below the ice (at the bottom), the ice melts much faster. This is mainly because',
    ('底部的熱水上升，頂部較冷的水下沉，形成對流，不斷把能量帶到冰', 'hot water at the bottom rises and cooler water from above sinks, setting up convection that keeps carrying energy to the ice'),
    [('水在底部的導熱能力較高', 'water conducts heat better at the bottom'),
     ('火焰的輻射只能到達試管底部', 'radiation from the flame can only reach the bottom of the tube'),
     ('冰塊吸收能量後密度增加，沉到更熱的地方', 'the ice becomes denser after absorbing energy and sinks to a hotter place')], 'A',
    r'冰在底部，火焰直接加熱冰附近的試管壁，而且冰附近受熱的水會上升、較冷的水補充，對流令能量持續傳到冰。B：水的導熱能力不因位置改變；C：輻射不限於底部；D：冰本來就被壓在底部，吸收能量不會令它變重。',
    r'The flame now heats the glass next to the ice directly, and water warmed near the ice rises while cooler water replaces it, so convection keeps carrying energy to the ice. B: water does not conduct better at the bottom; C: radiation is not limited to the bottom; D: the ice is already held at the bottom and does not become denser.'))

Q.append(mc(2,
    r'一名學生把一條半段是木、半段是黃銅的棒包上一張紙，紙蓋着兩段的接駁處，然後在接駁處下方加熱，如下圖所示。片刻後，只有包着木的那部分紙燒焦。以下哪一項是正確的解釋？',
    r'A student wraps a piece of paper round a rod that is half wood and half brass, covering the joint. The joint is then heated from below, as shown. After a short while, only the paper over the wood is scorched. Which of the following is the correct explanation?',
    ('黃銅是良導體，把紙的能量迅速傳走，令那部分紙的溫度保持在燃點以下', 'Brass is a good conductor and quickly conducts energy away from the paper, so that part of the paper stays below its burning temperature'),
    [('黃銅反射了火焰的熱，木則吸收熱', 'Brass reflects the heat from the flame while wood absorbs it'),
     ('木是良導體，把能量傳給紙', 'Wood is a good conductor and passes energy to the paper'),
     ('黃銅比木冷，因為金屬摸起來較冷', 'Brass is colder than wood because metals feel colder')], 'D',
    r'黃銅把能量迅速傳離紙，紙溫升得慢，未達燃點；木是不良導體，能量積聚在紙上，紙溫迅速上升而燒焦。A：主要原因是傳導，不是反射；B：木是不良導體；C：開始時兩者溫度相同，「摸起來較冷」是因金屬傳熱快。',
    r'Brass conducts energy away from the paper quickly, so the paper there warms up slowly and does not reach its burning temperature. Wood is a poor conductor, so energy builds up in the paper over it, which heats up and scorches. A: the key process is conduction, not reflection; B: wood is a poor conductor; C: both are at the same temperature at first — metals only feel colder because they conduct heat away faster.',
    **figs(f_paper)))

Q.append(mc(1,
    r'大小相同的鋁塊 X 和塑膠塊 Y 放在室溫的枱面上很久，然後在兩者上各放一塊相同的冰塊，如下圖所示。以下哪一項正確？',
    r'An aluminium block X and a plastic block Y of the same size have been on a bench at room temperature for a long time. Identical ice cubes are then placed on them, as shown. Which of the following is correct?',
    ('X 上的冰較快熔化，因為鋁把能量較快地傳導給冰', 'The ice on X melts faster because aluminium conducts energy to the ice faster'),
    [('Y 上的冰較快熔化，因為塑膠的溫度較高', 'The ice on Y melts faster because the plastic is at a higher temperature'),
     ('X 上的冰較快熔化，因為鋁的溫度較高', 'The ice on X melts faster because the aluminium is at a higher temperature'),
     ('兩塊冰熔化得一樣快，因為兩塊物料溫度相同', 'Both ice cubes melt equally fast because the two blocks are at the same temperature')], 'B',
    r'兩塊物料都在室溫，溫度相同（A、C 錯）。鋁是良導體，能把塊內的能量迅速傳到冰；塑膠是不良導體，接觸冰的部分很快變冷，能量補充得慢。所以 X 上的冰較快熔化（D 錯：溫度相同不代表傳熱率相同）。',
    r'Both blocks are at room temperature, so A and C are wrong. Aluminium is a good conductor and quickly conducts energy from the rest of the block to the ice; plastic is a poor conductor, so the part touching the ice soon cools and energy is replaced slowly. So the ice on X melts faster (D is wrong: equal temperatures do not mean equal rates of energy transfer).',
    **figs(f_iceblocks)))

Q.append(mc(2,
    r'以下哪些關於傳導的敍述是正確的？\\(1) 液體和氣體也能傳導熱，只是一般比固體慢。\\(2) 傳導需要介質。\\(3) 傳導時，粒子由熱的地方移動到冷的地方。',
    r'Which of the following statements about conduction are correct?\\(1) Liquids and gases can also conduct heat, though generally more slowly than solids.\\(2) Conduction requires a medium.\\(3) In conduction, particles move from the hot region to the cold region.',
    st('12'), [st('2'), st('13'), st('123')], 'A',
    r'(1) 正確：液體和氣體也有傳導，但粒子間距較大，傳得很慢。(2) 正確：傳導靠粒子把能量傳給鄰近粒子，真空中不能發生。(3) 錯：傳導時粒子只在原位振動（或碰撞），能量被傳遞，粒子本身不由熱處移到冷處；粒子整體流動的是對流。',
    r'(1) Correct: liquids and gases do conduct, but slowly because their particles are farther apart. (2) Correct: conduction relies on particles passing energy to neighbours, so it cannot occur in a vacuum. (3) Wrong: in conduction energy is passed on while the particles stay roughly in place; bulk movement of particles is convection.'))

Q.append(mc(2,
    r'一般來說，氣體是最差的熱導體。以下哪一項是最佳解釋？',
    r'In general, gases are the poorest conductors of heat. Which of the following is the best explanation?',
    ('氣體粒子相距很遠，粒子間碰撞較少，能量很難由一粒子傳到另一粒子', 'Gas particles are far apart, so they collide with one another less often and energy is passed from particle to particle only slowly'),
    [('氣體粒子移動得很慢', 'Gas particles move very slowly'),
     ('氣體沒有內能', 'Gases have no internal energy'),
     ('氣體受熱時會上升', 'Gases rise when heated')], 'C',
    r'傳導靠粒子把能量傳給鄰近粒子。氣體粒子間距很大，碰撞機會少，所以傳導很慢。A：氣體粒子其實移動得很快；B：氣體有內能；D：受熱上升是對流，與傳導能力無關。',
    r'Conduction relies on particles passing energy to neighbouring particles. Gas particles are widely spaced and collide less often, so conduction is slow. A: gas particles actually move fast; B: gases do have internal energy; D: rising when heated is convection, not conduction.'))

Q.append(mc(2,
    r'一條銅棒的一端被加熱。以下哪些關於銅棒內自由電子的敍述是正確的？\\(1) 熱端的自由電子獲得動能，移動得更快。\\(2) 這些電子快速移到較冷的部分，與那裏的粒子碰撞，把能量傳出。\\(3) 自由電子會累積在冷端，令冷端帶負電。',
    r'One end of a copper rod is heated. Which of the following statements about the free electrons in the rod are correct?\\(1) Free electrons at the hot end gain kinetic energy and move faster.\\(2) These electrons quickly travel to cooler parts and collide with particles there, passing on energy.\\(3) Free electrons collect at the cold end, making the cold end negatively charged.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'(1)(2) 描述了金屬傳導的機制。(3) 錯：自由電子在金屬內不斷向各方向移動，整體上沒有淨移動到冷端，棒不會因加熱而一端帶電。',
    r'(1) and (2) describe how metals conduct. (3) is wrong: free electrons keep moving in all directions and there is no net build-up at the cold end, so heating does not charge one end of the rod.'))

Q.append(mc(1,
    r'一條棒左半段是銅、右半段是鐵，兩段接駁處在火焰正上方。四枚相同的圖釘 A、B、C、D 用蠟黏在棒底，A 與 D、B 與 C 分別與接駁處距離相同，如下圖所示。哪一枚圖釘最先跌下？',
    r'A rod is made of copper on the left half and iron on the right half, with the joint directly above a flame. Four identical drawing pins A, B, C and D are stuck under the rod with wax. A and D are equally far from the joint, and so are B and C, as shown. Which pin falls first?',
    'B', ['A', 'C', 'D'], 'B',
    r'B 離火焰最近，而且在銅（較佳的導體）那邊，所以 B 處的蠟最先熔化。C 雖然同樣近，但鐵傳熱較慢；A、D 較遠。',
    r'B is closest to the flame and on the copper side (the better conductor), so the wax at B melts first. C is just as close but iron conducts more slowly; A and D are farther away.',
    **figs(f_pins)))

Q.append(mc(3,
    r'一條銅棒和一條鐵棒的長度和粗幼相同，分別從左、右兩邊穿過槽壁伸入沸水中，如下圖所示。每條棒底用蠟黏上兩枚相同的圖釘：P$_1$ 和 Q$_1$ 與槽壁的距離相同，P$_2$ 和 Q$_2$ 與槽壁的距離也相同。以下哪些敍述是正確的？\\(1) P$_1$ 比 Q$_1$ 先跌下。\\(2) Q$_1$ 比 Q$_2$ 先跌下。\\(3) Q$_2$ 跌下時，P$_2$ 仍未跌下。',
    r'A copper rod and an iron rod of the same length and thickness pass through the walls of a tank from the left and the right respectively, with one end in boiling water, as shown. Two identical drawing pins are stuck under each rod with wax: P$_1$ and Q$_1$ are the same distance from the tank wall, and so are P$_2$ and Q$_2$. Which of the following statements are correct?\\(1) P$_1$ falls before Q$_1$.\\(2) Q$_1$ falls before Q$_2$.\\(3) When Q$_2$ falls, P$_2$ has not yet fallen.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 對：與沸水距離相同，銅傳熱比鐵快。(2) 對：同一條鐵棒上，Q$_1$ 較近熱源，先達到蠟的熔點。(3) 錯：P$_2$ 與 Q$_2$ 距離相同，銅傳熱較快，P$_2$ 會比 Q$_2$ 先跌下，所以 Q$_2$ 跌下時 P$_2$ 早已跌下。',
    r'(1) Correct: at the same distance from the boiling water, copper conducts faster than iron. (2) Correct: on the same iron rod, Q$_1$ is nearer the heat source and reaches the melting point of wax first. (3) Wrong: P$_2$ and Q$_2$ are the same distance away and copper conducts faster, so P$_2$ falls before Q$_2$; by the time Q$_2$ falls, P$_2$ has already fallen.',
    **figs(f_pins2)))

Q.append(mc(2,
    r'電腦的晶片上裝有一個鋁製散熱器，兩者之間塗上一層散熱膏，如下圖所示。散熱器用鋁製造，主要是因為鋁',
    r'An aluminium heat sink is fitted on a computer chip with a layer of thermal paste in between, as shown. The heat sink is made of aluminium mainly because aluminium',
    ('是熱的良導體，能把晶片的能量迅速傳到鰭片', 'is a good conductor of heat and quickly conducts energy from the chip to the fins'),
    [('是熱的不良導體，能阻止能量傳回晶片', 'is a poor conductor of heat and stops energy flowing back to the chip'),
     ('的表面光亮，能把晶片的熱輻射反射走', 'has a shiny surface that reflects heat radiated by the chip'),
     ('受熱時密度下降，會帶走能量', 'becomes less dense when heated and carries energy away')], 'A',
    r'散熱器的作用是把晶片的能量迅速傳導到大面積的鰭片，再由鰭片以對流和輻射散到空氣中，所以要用良導體。B 方向相反；C：光亮表面反射輻射，會減少散熱；D：鋁是固體，不會流動。',
    r'The heat sink must conduct energy from the chip quickly to the large area of fins, which then lose it to the air by convection and radiation, so a good conductor is needed. B: the opposite; C: a shiny surface would reduce heat loss by radiation; D: aluminium is a solid and does not flow.',
    **figs(f_heatsink)))

Q.append(mc(2,
    r'有些不銹鋼煲的煲底夾有一層銅。這設計的主要好處是',
    r'Some stainless steel pots have a layer of copper sandwiched in the base. The main advantage of this design is that',
    ('銅是良導體，能把爐火的能量迅速而平均地傳遍整個煲底', 'copper is a good conductor, so energy from the flame spreads quickly and evenly over the whole base'),
    [('銅是不良導體，令煲柄不會變熱', 'copper is a poor conductor, so the handle does not get hot'),
     ('銅能吸收更多熱並儲存起來', 'copper can absorb and store more heat'),
     ('銅能減少煲內的對流', 'copper reduces convection inside the pot')], 'D',
    r'不銹鋼的導熱能力較差，火焰只加熱煲底中間的一小片範圍，容易令食物局部燒焦。夾入銅層後，能量迅速沿煲底傳開，煲底各處溫度較平均。A：銅是良導體；B：「儲存熱」是錯誤說法；C：與對流無關。',
    r'Stainless steel is a fairly poor conductor, so a flame heats only a small central patch of the base and food may burn there. A copper layer conducts energy quickly across the base so that its temperature is more even. A: copper is a good conductor; B: "storing heat" is a wrong idea; C: it has nothing to do with convection.'))

Q.append(mc(1,
    r'燒烤用的金屬夾，手柄套上一層橡膠。這是因為橡膠',
    r'The handles of metal barbecue tongs are covered with rubber. This is because rubber',
    ('是熱的不良導體，減少由夾傳到手的能量', 'is a poor conductor of heat and reduces the energy conducted from the tongs to the hand'),
    [('是熱的良導體，把手的熱迅速帶走', 'is a good conductor and quickly takes heat away from the hand'),
     ('能反射爐火的輻射', 'reflects radiation from the fire'),
     ('能阻止手柄附近的對流', 'stops convection near the handle')], 'D',
    r'橡膠是不良導體，由金屬夾經手柄傳導到手的能量很少，手便不會被燙傷。A 錯；B、C 不是主要原因。',
    r'Rubber is a poor conductor, so very little energy is conducted from the metal through the handle to the hand. A is wrong; B and C are not the main reason.'))

Q.append(mc(2,
    r'一塊銅絲網放在本生燈上方，在絲網下面點燃煤氣，火焰只在絲網下面燃燒，絲網上方的煤氣沒有着火，如下圖所示。這是因為',
    r'A piece of copper gauze is held above a Bunsen burner and the gas is lit below the gauze. The flame burns only below the gauze, and the gas above it does not catch fire, as shown. This is because',
    ('銅絲網把能量迅速傳導開去，令網上方的煤氣溫度低於其燃點', 'the copper gauze conducts energy away quickly, so the gas above it stays below its ignition temperature'),
    [('銅絲網阻止煤氣穿過', 'the copper gauze stops the gas from passing through'),
     ('絲網上方沒有空氣', 'there is no air above the gauze'),
     ('銅絲網反射了火焰的輻射', 'the copper gauze reflects radiation from the flame')], 'C',
    r'銅是良導體，火焰傳給絲網的能量迅速沿絲網傳開並散失，穿過絲網的煤氣溫度達不到燃點，所以不會着火。A：煤氣能穿過（圖中虛線）；B：上方有空氣；D：主要不是反射。',
    r'Copper is a good conductor: energy from the flame is quickly conducted along the gauze and spread out, so the gas passing through stays below its ignition temperature and does not burn. A: the gas does pass through (dashed lines); B: there is air above; D: reflection is not the main reason.',
    **figs(f_gauze)))

Q.append(mc(2,
    r'把一隻金屬匙羹和一隻塑膠匙羹分別放入兩杯相同的熱水中，兩杯水起初溫度相同。以下哪一項正確？',
    r'A metal spoon is put into one cup of hot water and a plastic spoon into an identical cup of hot water at the same initial temperature. Which of the following is correct?',
    ('金屬匙羹的柄較快變熱，而且該杯水冷卻得稍快', 'The handle of the metal spoon becomes hot sooner, and its cup of water cools slightly faster'),
    [('塑膠匙羹的柄較快變熱，因為塑膠吸熱較多', 'The handle of the plastic spoon becomes hot sooner because plastic absorbs more heat'),
     ('兩隻匙柄同時變熱，因為水溫相同', 'Both handles become hot at the same time because the water temperature is the same'),
     ('金屬匙羹的柄較快變熱，但兩杯水冷卻得一樣快', 'The handle of the metal spoon becomes hot sooner, but both cups of water cool equally fast')], 'A',
    r'金屬是良導體，能量由水經匙羹迅速傳到匙柄，再由匙柄散到空氣中；所以金屬匙羹那杯水多了一條散熱途徑，冷卻得稍快（D 錯）。B、C 錯：塑膠是不良導體，匙柄較慢變熱。',
    r'Metal is a good conductor, so energy passes quickly from the water through the spoon to the handle and then to the air. The cup with the metal spoon thus has an extra route for losing energy and cools slightly faster (D is wrong). B, C: plastic is a poor conductor, so its handle warms more slowly.'))

Q.append(mc(3,
    r'冬天，室內比室外暖。以下哪些改變會增加每秒經一塊窗玻璃傳導到室外的能量？\\(1) 室外溫度下降\\(2) 換上較薄的玻璃\\(3) 換上面積較大的窗',
    r'In winter, it is warmer indoors than outdoors. Which of the following changes would increase the energy conducted through a window pane to the outside each second?\\(1) the outdoor temperature falls\\(2) a thinner pane of glass is used\\(3) a window of larger area is used',
    st('123'), [st('1'), st('12'), st('23')], 'D',
    r'(1) 室內外溫差增大，傳導率增加；(2) 玻璃較薄，能量要穿過的距離較短，傳導率增加；(3) 面積較大，可同時傳導能量的範圍較大。三項都會增加傳導率。',
    r'(1) A larger temperature difference increases the rate of conduction; (2) a thinner pane means a shorter path, increasing the rate; (3) a larger area allows more energy through at the same time. All three increase the rate.'))

Q.append(mc(3,
    r'煮很稠的粥時，若不攪拌，煲底的粥很容易燒焦，但煮稀的湯則較少出現這情況。以下哪一項是最佳解釋？',
    r'When thick congee is cooked without stirring, the congee at the bottom of the pot burns easily, but this seldom happens with a thin soup. Which of the following is the best explanation?',
    ('稠粥難以流動，對流很弱；粥本身是不良導體，能量積聚在煲底，令底部的粥溫度過高', 'Thick congee hardly flows, so convection is weak; congee is a poor conductor, so energy builds up at the base and the congee there becomes too hot'),
    [('稠粥是良導體，把爐火的熱全部傳到煲底', 'Thick congee is a good conductor and conducts all the heat of the flame to the base'),
     ('稠粥的密度較大，所以吸收較多輻射', 'Thick congee is denser, so it absorbs more radiation'),
     ('稀湯的對流令煲底溫度高於稠粥煲底的溫度', 'Convection in the thin soup makes its base hotter than the base of the congee pot')], 'A',
    r'稀湯在煲底受熱後會上升，冷湯下沉補充，對流把能量帶走，煲底的湯不會過熱。稠粥幾乎不能流動，能量只能靠傳導向上傳，而粥是不良導體，所以底部的粥溫度很高而燒焦。B：粥是不良導體；C：與輻射無關；D：對流令稀湯煲底溫度較低，不是較高。',
    r'Thin soup heated at the base rises and cooler soup sinks to replace it, so convection carries energy away and the soup at the base does not overheat. Thick congee hardly flows, so energy can only move up by conduction, and congee is a poor conductor, so the bottom layer gets very hot and burns. B: congee is a poor conductor; C: radiation is not the point; D: convection keeps the soup base cooler, not hotter.'))

Q.append(mc(2,
    r'在寒冷的天氣，濕透的衣服比乾的衣服令人感到冷得多。從傳導的角度看，以下哪一項是最佳解釋？',
    r'In cold weather, wet clothes make a person feel much colder than dry clothes. In terms of conduction, which of the following is the best explanation?',
    ('衣服纖維間的空氣被水取代，水是比空氣好得多的導體，身體的能量較快傳到外面', 'The air trapped between the fibres is replaced by water, which conducts heat much better than air, so energy is conducted away from the body faster'),
    [('水是比空氣差的導體，把冷困在衣服內', 'Water is a poorer conductor than air and traps the cold inside the clothes'),
     ('濕衣服的溫度一定比空氣低', 'Wet clothes are always at a lower temperature than the air'),
     ('水分子會把冷傳入身體', 'Water molecules carry cold into the body')], 'B',
    r'乾衣服內困住大量空氣，空氣是很差的導體，能減少身體的熱散失。衣服濕透後，空氣被水取代，水的導熱能力比空氣高得多，能量較快由身體傳導出去。A：方向及比較都錯；C：不是主要原因；D：不是「冷」傳入，而是能量傳出。',
    r'Dry clothes trap a lot of air, a very poor conductor, which reduces heat loss from the body. When the clothes are soaked, water replaces the air; water conducts much better than air, so energy is conducted away from the body faster. A: wrong comparison; C: not the main reason; D: "cold" does not flow in — energy flows out.'))

Q.append(mc(3,
    r'下圖顯示冬天下雪後兩間相同的屋 A 和 B，兩屋內部溫度相同。一段時間後，屋 A 屋頂大部分的雪已熔化，屋 B 屋頂的雪則幾乎沒有熔化。以下哪一項是最合理的推論？',
    r'The figure shows two identical houses A and B after snowfall in winter. The inside temperatures of the two houses are the same. After some time, most of the snow on the roof of A has melted, but the snow on the roof of B has hardly melted. Which of the following is the most reasonable deduction?',
    ('屋 B 的天花及屋頂有較好的隔熱層，經屋頂傳導出去的能量較少', 'House B has better insulation in its ceiling and roof, so less energy is conducted out through the roof'),
    [('屋 A 的屋頂隔熱較好，把熱保留在屋頂', 'The roof of A is better insulated and keeps the heat in the roof'),
     ('屋 B 屋頂的雪吸收了較多陽光', 'The snow on B absorbed more sunlight'),
     ('屋 A 內的溫度較低', 'The inside of A is colder')], 'A',
    r'屋 A 經屋頂傳導出去的能量較多，令屋頂溫度較高，雪便熔化；屋 B 的雪不熔，表示經屋頂散失的能量少，即隔熱較好。B 剛好相反；C：兩屋受相同陽光；D：題目說兩屋內部溫度相同。',
    r'More energy is conducted out through the roof of A, so its roof is warmer and the snow melts. The snow on B does not melt, so little energy escapes through B\'s roof: B is better insulated. B is the reverse; C: both houses receive the same sunlight; D: the inside temperatures are the same.',
    **figs(f_roof)))

Q.append(mc(1,
    r'羊毛手套能令手保暖，主要是因為',
    r'Woollen gloves keep the hands warm mainly because',
    ('羊毛纖維之間困住空氣，空氣是熱的不良導體', 'air is trapped between the wool fibres and air is a poor conductor of heat'),
    [('羊毛會產生熱', 'wool produces heat'),
     ('羊毛是熱的良導體', 'wool is a good conductor of heat'),
     ('羊毛阻止冷進入手套', 'wool stops cold from entering the gloves')], 'C',
    r'羊毛纖維之間困住大量空氣，空氣是很差的導體，而且被困住不能形成對流，大大減少手的能量散失。A：手套本身不產生熱；B：羊毛是不良導體；D：「冷」不會傳入，是能量由手傳出。',
    r'Wool fibres trap a lot of air, a very poor conductor that cannot form convection currents when trapped, greatly reducing energy loss from the hands. A: gloves do not produce heat; B: wool is a poor conductor; D: "cold" does not move in — energy moves out.'))


# =====================================================================
# 對流 MC（25）
# =====================================================================
T = 'convn'

Q.append(mc(1,
    r'對流可以在以下哪些物質中發生？',
    r'In which of the following can convection take place?',
    ('只在液體和氣體中', 'in liquids and gases only'),
    [('只在固體中', 'in solids only'), ('只在氣體中', 'in gases only'), ('在固體、液體和氣體中', 'in solids, liquids and gases')], 'B',
    r'對流靠流體整體流動來轉移能量，只有液體和氣體（流體）能流動。固體的粒子固定在原位，不能有對流。',
    r'Convection transfers energy by the bulk movement of a fluid, so only liquids and gases (fluids) can show it. Particles in a solid are fixed in position, so there is no convection in solids.'))

Q.append(mc(1,
    r'在一煲水的底部加熱，底部的水會上升。以下哪一項是正確的解釋？',
    r'A pot of water is heated at the bottom and the water at the bottom rises. Which of the following is the correct explanation?',
    ('受熱的水膨脹，密度變小，被四周較冷、密度較大的水推上', 'The heated water expands and becomes less dense, so it is pushed up by the surrounding cooler, denser water'),
    [('熱會上升', 'Heat rises'),
     ('受熱的水分子變輕', 'The heated water molecules become lighter'),
     ('受熱的水分子體積變大', 'The heated water molecules become larger')], 'C',
    r'受熱的水膨脹（分子間距增大），同一質量佔較大體積，密度變小，被較冷、較密的水推上。A：上升的是熱的流體，不是「熱」本身；B、D：分子的質量和大小都不變。',
    r'Heated water expands (the molecules move farther apart), so the same mass takes up more volume and its density falls; it is pushed up by the cooler, denser water. A: it is the hot fluid, not "heat", that rises; B, D: the mass and size of each molecule do not change.'))

Q.append(mc(1,
    r'一燒杯水在底部中央加熱。下列哪一幅圖最能顯示杯內水的對流路徑？',
    r'A beaker of water is heated at the centre of its base. Which diagram best shows the convection current in the water?',
    'D', ['A', 'B', 'C'], 'D',
    r'火焰上方的水受熱，密度變小，沿中央上升；到了水面向兩旁散開，冷卻後沿杯壁下沉，再在杯底流回中央：D。A 方向相反（中央下沉）；B 只有一個大迴圈，不對稱；C 只有上升，沒有迴圈。',
    r'Water above the flame is heated, becomes less dense and rises up the middle; at the surface it spreads outwards, cools and sinks down the sides, then flows back along the bottom to the centre: D. A is reversed (sinking in the middle); B shows one large loop, which is not symmetrical; C shows only rising water and no circulation.',
    **figs(f_panels, 'beaker', ['rev', 'one', 'up', 'ok'])))

Q.append(mc(1,
    r'一個以紙剪成的螺旋用線掛在一個亮着的燈泡上方，如下圖所示。紙螺旋慢慢轉動，主要是因為',
    r'A paper spiral hangs on a thread above a lit bulb, as shown. The spiral turns slowly, mainly because',
    ('燈泡附近受熱的空氣上升，推動紙螺旋', 'air heated near the bulb rises and pushes on the spiral'),
    [('燈泡發出的光推動紙螺旋', 'light from the bulb pushes the spiral'),
     ('紙螺旋受熱後膨脹', 'the spiral expands when heated'),
     ('能量經線傳導到紙螺旋', 'energy is conducted along the thread to the spiral')], 'C',
    r'燈泡令附近的空氣受熱、密度變小而上升，形成向上的氣流（對流），推動螺旋轉動。A：光的推力極小；B：膨脹不會令它轉動；D：線在螺旋上方，與燈泡無關。',
    r'The bulb heats the air around it, which becomes less dense and rises, forming an upward current (convection) that turns the spiral. A: the push of light is negligible; B: expansion would not make it turn; D: the thread is above the spiral and is not connected to the bulb.',
    **figs(f_spiral)))

Q.append(mc(1,
    r'廚房的抽油煙機裝在爐頭的正上方，主要是因為',
    r'A cooker hood is installed directly above the stove mainly because',
    ('煮食時熱空氣和油煙密度較小，會上升', 'hot air and fumes from cooking are less dense and rise'),
    [('油煙比空氣重，會向上飄', 'fumes are heavier than air and float upwards'),
     ('冷空氣會上升，把油煙帶走', 'cold air rises and carries the fumes away'),
     ('抽油煙機能吸收爐頭的輻射', 'the hood absorbs radiation from the stove')], 'D',
    r'爐頭上方的空氣受熱，密度變小而上升，把油煙一併帶上，所以抽油煙機應裝在正上方。A：比空氣重會下沉；B：冷空氣密度較大，會下沉；C 不是原因。',
    r'Air above the stove is heated, becomes less dense and rises, carrying the fumes with it, so the hood should be directly above. A: something heavier than air would sink; B: cold air is denser and sinks; C is not the reason.'))

Q.append(mc(1,
    r'在孔明燈下方點燃燃料後，孔明燈會升空。這是因為燈內的空氣',
    r'After the fuel under a sky lantern is lit, the lantern rises. This is because the air inside the lantern',
    ('受熱膨脹，部分空氣被擠出，燈內空氣的密度小於外面的冷空氣', 'is heated and expands, some of it is pushed out, and the air inside becomes less dense than the cooler air outside'),
    [('受熱後粒子的質量減少', 'loses mass from each particle when heated'),
     ('受熱後變成真空', 'becomes a vacuum when heated'),
     ('吸收了燃料發出的光', 'absorbs light given out by the fuel')], 'B',
    r'空氣受熱膨脹，燈內的空氣密度變得比四周小，所以燈被四周較密的冷空氣向上推，原理與對流中熱流體上升相同。A：粒子質量不變；C：燈內仍有空氣；D 與升空無關。',
    r'The heated air expands so the air inside becomes less dense than the surrounding air, and the lantern is pushed up by the denser cool air — the same reason hot fluid rises in convection. A: particle mass does not change; C: there is still air inside; D is irrelevant.'))

Q.append(mc(1,
    r'火警的煙霧偵測器通常裝在天花板上，而不是裝在近地面的牆上。以下哪一項是正確的解釋？',
    r'Smoke detectors are usually fitted on the ceiling rather than low on a wall. Which of the following is the correct explanation?',
    ('火產生的熱空氣密度較小，把煙帶上天花板', 'hot air from a fire is less dense and carries the smoke up to the ceiling'),
    [('煙粒子比空氣粒子輕', 'smoke particles are lighter than air particles'),
     ('天花板是熱的良導體', 'the ceiling is a good conductor of heat'),
     ('近地面的空氣流動較快', 'air near the floor moves faster')], 'D',
    r'火令空氣受熱，熱空氣膨脹、密度變小而上升，把煙一併帶到天花板，所以偵測器裝在天花板最早偵測到煙。A：煙粒子其實比空氣分子大得多，是被熱空氣帶上去；B、C 與此無關。',
    r'A fire heats the air, which expands, becomes less dense and rises, carrying the smoke to the ceiling, so a detector there senses smoke earliest. A: smoke particles are much bigger than air molecules — they are carried up by the hot air; B, C are irrelevant.'))

Q.append(mc(2,
    r'一部冷氣機裝在房間右牆的高處。下列哪一幅圖最能顯示房間內空氣的對流路徑？',
    r'An air conditioner is mounted high on the right-hand wall of a room. Which diagram best shows the convection current of the air in the room?',
    'C', ['A', 'B', 'D'], 'C',
    r'冷氣機附近的空氣被冷卻，密度變大，沿右牆下沉，沿地面流向左邊；變暖後沿左牆上升，再沿天花流回冷氣機：C。A 方向相反；B 只在房間上半部循環，下半部的空氣不能被冷卻；D 冷空氣不會上升。',
    r'Air near the air conditioner is cooled, becomes denser and sinks down the right wall, then flows left along the floor; it warms, rises up the left wall and returns along the ceiling to the air conditioner: C. A is reversed; B circulates only in the upper half, so the air near the floor would not be cooled; D: cold air does not rise.',
    **figs(f_panels, 'room', ['rev', 'top', 'ok', 'up'])))

Q.append(mc(2,
    r'一個水缸的左上方放了一個冰袋，底部中央有一個加熱器，如下圖所示。兩者開始運作一段時間後，P、Q、R、S 四點中哪一點的水溫最低？',
    r'A tank of water has an ice pack at the top left and a heater at the centre of its base, as shown. After they have been working for some time, at which of the points P, Q, R and S is the water temperature lowest?',
    'P', ['Q', 'R', 'S'], 'A',
    r'冰袋附近的水被冷卻，密度變大而下沉，沿左邊流到缸底左邊，所以 P（冰袋下方、近缸底）最冷。S 在加熱器正上方，熱水上升經過；Q 在上層，有熱水流過；R 離冰袋較遠。',
    r'Water near the ice pack is cooled, becomes denser and sinks down the left side to the bottom left, so P (below the ice pack, near the bottom) is coldest. S is directly above the heater where warm water rises; Q is in the upper layer where warm water flows; R is far from the ice pack.',
    **figs(f_tank, 'bc', 'tl', [('P', 0.8, 0.9), ('Q', 4.6, 2.5), ('R', 5.3, 1.1), ('S', 3.0, 2.3)])))

Q.append(mc(2,
    r'下圖顯示兩個相同的魚缸 X 和 Y，各放有一支相同的加熱器，但位置不同。以下哪些敍述是正確的？\\(1) 魚缸 X 的水較快全部變暖。\\(2) 魚缸 Y 中，加熱器下方的水會長時間保持較冷。\\(3) 魚缸 Y 中，熱水會沉到缸底。',
    r'The figure shows two identical fish tanks X and Y, each with an identical heater placed at a different position. Which of the following statements are correct?\\(1) All the water in tank X becomes warm sooner.\\(2) In tank Y, the water below the heater stays cool for a long time.\\(3) In tank Y, the warm water sinks to the bottom.',
    st('12'), [st('1'), st('13'), st('23')], 'B',
    r'(1) 對：X 的加熱器在底部，熱水上升、冷水下沉，對流令整缸水變暖。(2) 對：Y 的加熱器在上方，熱水密度小，留在上層，下層的水只靠很慢的傳導受熱。(3) 錯：熱水密度較小，不會下沉。',
    r'(1) Correct: in X the heater is at the bottom; warm water rises and cool water sinks, so convection warms the whole tank. (2) Correct: in Y the heater is near the top; warm, less dense water stays at the top and the lower water is warmed only by slow conduction. (3) Wrong: warm water is less dense and does not sink.',
    **figs(f_aquarium)))

Q.append(mc(2,
    r'一杯汽水的水面浮着幾塊冰，如下圖所示。一段時間後，整杯汽水都變冷。以下哪一項最能描述 P 和 Q 處汽水的流動？',
    r'A few ice cubes float at the surface of a glass of soft drink, as shown. After some time, the whole drink becomes cold. Which of the following best describes the flow of the drink at P and Q?',
    ('冰塊附近被冷卻的汽水下沉，較暖的汽水上升，所以 P、Q 兩處都有汽水上下流動', 'Drink cooled by the ice sinks and warmer drink rises, so there is up-and-down flow at both P and Q'),
    [('冷會由冰塊向下傳，汽水本身不流動', 'Cold spreads down from the ice while the drink itself does not move'),
     ('被冷卻的汽水留在頂部，只有 P 處變冷', 'The cooled drink stays at the top, so only P becomes cold'),
     ('較暖的汽水下沉到 Q，較冷的汽水上升到 P', 'Warmer drink sinks to Q and colder drink rises to P')], 'C',
    r'冰塊冷卻頂部的汽水，被冷卻的汽水密度變大而下沉，較暖的汽水被推上頂部再被冷卻，形成對流，整杯汽水都變冷。A：不是「冷」傳下去，而是流體流動；B：冷汽水密度較大，不會留在頂部；D 方向相反。',
    r'The ice cools the drink at the top; the cooled drink becomes denser and sinks while warmer drink is pushed up to be cooled, so a convection current cools the whole glass. A: it is not "cold" spreading down but fluid moving; B: the cold drink is denser and does not stay at the top; D is reversed.',
    **figs(f_drink)))

Q.append(mc(2,
    r'一支點燃的蠟燭放在燒杯底部左邊，杯口插了一張 T 形卡紙，把杯的上半部分成 X、Y 兩邊。一張冒煙的紙放在 Y 邊上方，如下圖所示。煙會怎樣移動？',
    r'A lit candle stands at the bottom left of a beaker. A T-shaped card in the mouth of the beaker divides its upper part into sides X and Y. A piece of smouldering paper is held above side Y, as shown. How does the smoke move?',
    ('由 Y 邊向下進入燒杯，再由 X 邊升出', 'It goes down into the beaker on side Y and comes out from side X'),
    [('由 X 邊向下進入燒杯，再由 Y 邊升出', 'It goes down into the beaker on side X and comes out from side Y'),
     ('停留在 Y 邊上方，不進入燒杯', 'It stays above side Y and does not enter the beaker'),
     ('由 X 和 Y 兩邊同時進入燒杯', 'It enters the beaker through both X and Y')], 'D',
    r'蠟燭在 X 邊下方，令 X 邊的空氣受熱上升，由 X 邊離開燒杯；Y 邊較冷、較密的空氣便下沉補充，把煙由 Y 邊帶入，再經蠟燭由 X 邊升出。這形成對流。A 方向相反；B、C 錯。',
    r'The candle is below side X, so air on side X is heated and rises out of the beaker. Cooler, denser air on side Y sinks to replace it, carrying the smoke down on side Y; it then passes the candle and rises out on side X. This is a convection current. A is reversed; B and C are wrong.',
    **figs(f_candleT)))

Q.append(mc(2,
    r'以下哪些過程主要涉及對流？\\(1) 電熱水壺內的水被壺底的發熱線圈加熱\\(2) 太陽的能量到達地球\\(3) 冷氣機令整個房間變涼',
    r'Which of the following processes mainly involve convection?\\(1) the water in an electric kettle is heated by the element at the bottom\\(2) energy from the Sun reaches the Earth\\(3) an air conditioner cools the whole room',
    st('13'), [st('1'), st('2'), st('123')], 'B',
    r'(1) 壺底的水受熱上升、冷水下沉，靠對流令全壺水變熱。(2) 太空是真空，太陽的能量以輻射到達地球。(3) 冷空氣下沉、暖空氣上升，靠對流令房間變涼。',
    r'(1) Water heated at the bottom rises and cooler water sinks, so convection heats the whole kettle. (2) Space is a vacuum, so the Sun\'s energy reaches us by radiation. (3) Cool air sinks and warm air rises, so convection cools the room.'))

Q.append(mc(2,
    r'一條盛滿水的玻璃環管，在左下角以本生燈加熱，右上角放一塊冰，如下圖所示。P 和 R 處的水分別向哪個方向流動？',
    r'A glass loop full of water is heated at the bottom left corner by a Bunsen burner, and a piece of ice is placed at the top right corner, as shown. In which directions does the water flow at P and at R?',
    ('P：向右；R：向左', 'P: to the right; R: to the left'),
    [('P：向左；R：向右', 'P: to the left; R: to the right'),
     ('P：向右；R：向右', 'P: to the right; R: to the right'),
     ('水不流動', 'The water does not flow')], 'C',
    r'左下角的水受熱，沿左邊（S）上升，在頂部（P）向右流；在右上角被冰冷卻，密度變大，沿右邊（Q）下沉，再沿底部（R）向左流回受熱處，即順時針流動。A 是逆時針；B 不可能形成迴圈；D：兩處溫度不同，一定有對流。',
    r'Water heated at the bottom left rises up the left side (S) and flows to the right along the top (P); it is cooled by the ice at the top right, becomes denser and sinks down the right side (Q), then flows left along the bottom (R) back to the heated corner — a clockwise flow. A is anticlockwise; B cannot form a loop; D: there are hot and cold regions, so convection occurs.',
    **figs(f_loop, 'bl', 'tr')))

Q.append(mc(2,
    r'夏天打開雪櫃門時，站在雪櫃前的人覺得腳部特別涼。以下哪一項是最佳解釋？',
    r'In summer, a person standing in front of a refrigerator feels a cool draught at the feet when the door is opened. Which of the following is the best explanation?',
    ('雪櫃內的冷空氣密度較大，由雪櫃下部流出並沿地面下沉', 'The cold air in the refrigerator is denser, flows out of the lower part and sinks along the floor'),
    [('冷空氣上升，再在腳部落下', 'Cold air rises and then falls on the feet'),
     ('雪櫃門以傳導把腳變冷', 'The door cools the feet by conduction'),
     ('雪櫃內的「冷」以輻射射向地面', 'The "cold" in the refrigerator is radiated to the floor')], 'A',
    r'冷空氣密度比室內空氣大，門一打開，冷空氣便由雪櫃下部流出並下沉，沿地面散開，所以腳部感到涼。B：冷空氣不會上升；C：人沒有接觸雪櫃門；D：沒有「冷」的輻射。',
    r'Cold air is denser than room air, so when the door opens it flows out of the lower part and sinks, spreading along the floor, and the feet feel cool. B: cold air does not rise; C: the person is not touching the door; D: there is no such thing as radiating "cold".'))

Q.append(mc(2,
    r'晴天時，鷹在一片曬熱了的空地上空不停盤旋，幾乎不用拍翼便能逐漸升高。以下哪一項是正確的解釋？',
    r'On a sunny day, an eagle circles above a patch of sun-heated open ground and gradually gains height with hardly any wing beats. Which of the following is the correct explanation?',
    ('空地令其上方的空氣受熱，熱空氣密度較小而上升，形成上升氣流', 'The ground heats the air above it; the warm air is less dense and rises, forming a rising air current'),
    [('空地上方的空氣較冷，向上流動', 'The air above the ground is cooler and flows upwards'),
     ('陽光的輻射把鷹向上推', 'Radiation from the Sun pushes the eagle up'),
     ('空地以傳導把鷹加熱，令鷹變輕', 'The ground warms the eagle by conduction and makes it lighter')], 'B',
    r'空地吸收陽光後變熱，把貼近地面的空氣加熱，熱空氣膨脹、密度變小而上升，形成上升氣流（熱氣流），鷹乘着它升高。A：冷空氣會下沉；C、D 錯。',
    r'The ground absorbs sunlight and heats the air next to it; the warm air expands, becomes less dense and rises as a rising current (a thermal), which carries the eagle up. A: cool air sinks; C and D are wrong.'))

Q.append(mc(2,
    r'下圖顯示一個房間的剖面，暖爐放在右牆旁的地上，房門窗緊閉。一支燃點的線香放在 R 處（近地面、左牆附近）。線香的煙最初會向哪個方向移動？',
    r'The figure shows a cross-section of a room with a heater on the floor next to the right-hand wall. The doors and windows are closed. A burning incense stick is placed at R (near the floor, by the left wall). In which direction does its smoke move at first?',
    ('沿地面向右，流向暖爐', 'to the right along the floor, towards the heater'),
    [('垂直向上', 'straight up'), ('沿地面向左', 'to the left along the floor'), ('停留在原處', 'it stays where it is')], 'B',
    r'暖爐上方的熱空氣沿右牆上升，沿天花向左流，冷卻後沿左牆下沉，再沿地面向右流回暖爐。R 在左下角，那裏的空氣正沿地面流向暖爐，所以煙向右移動。A：那處沒有上升氣流；C 方向相反；D：房內有對流。',
    r'Warm air above the heater rises up the right wall, flows left along the ceiling, cools and sinks down the left wall, then flows right along the floor back to the heater. R is at the bottom left where air moves along the floor towards the heater, so the smoke moves right. A: there is no rising air there; C is reversed; D: there is a convection current.',
    **figs(f_room, [('P', 0.5, 2.9), ('Q', 6.2, 2.9), ('R', 0.5, 0.25), ('S', 3.4, 1.6)])))

Q.append(mc(2,
    r'以下哪些關於對流的敍述是正確的？\\(1) 對流涉及流體的整體移動。\\(2) 若在固體的底部加熱，固體內也會出現對流。\\(3) 對流時，能量隨流動的流體粒子一起移動。',
    r'Which of the following statements about convection are correct?\\(1) Convection involves the bulk movement of a fluid.\\(2) If a solid is heated from below, convection also occurs inside the solid.\\(3) In convection, energy moves together with the moving fluid particles.',
    st('13'), [st('1'), st('12'), st('123')], 'C',
    r'(1)(3) 正確：對流是受熱的流體整體流動，粒子把能量一併帶走。(2) 錯：固體粒子不能自由移動，不會有對流。',
    r'(1) and (3) are correct: in convection heated fluid moves as a whole and its particles carry the energy along. (2) is wrong: particles in a solid cannot move freely, so there is no convection.'))

m0, V0, V1 = 1.20, 1.00, 1.15
rho1 = m0 / V1
Q.append(mc(2,
    r'1.20 kg 空氣在 20 °C 時的體積是 1.00 m$^3$。空氣受熱後（壓強不變）體積增至 1.15 m$^3$。受熱後空氣的密度是多少？',
    r'At 20 °C, 1.20 kg of air occupies 1.00 m$^3$. After being heated (at constant pressure), its volume increases to 1.15 m$^3$. What is the density of the heated air?',
    r'%s kg m$^{-3}$' % sf(rho1, 3), [r'%s kg m$^{-3}$' % sf(m0 * V1, 3), r'%s kg m$^{-3}$' % sf(m0, 3), r'%s kg m$^{-3}$' % sf(V1 / m0, 3)], 'D',
    r'質量不變：$\rho=\dfrac{m}{V}=\dfrac{1.20}{1.15}=%s$ kg m$^{-3}$，比原來的 1.20 kg m$^{-3}$ 小，所以熱空氣會上升。A：$m\times V$；B：誤以為密度不變；C：$V/m$。' % sf(rho1, 3),
    r'The mass is unchanged: $\rho=\dfrac{m}{V}=\dfrac{1.20}{1.15}=%s$ kg m$^{-3}$, less than 1.20 kg m$^{-3}$, which is why hot air rises. A: $m\times V$; B: assumes the density is unchanged; C: $V/m$.' % sf(rho1, 3)))

Q.append(mc(2,
    r'火警時，消防員教人在充滿煙的走廊中應彎低身子或爬行逃生。從熱傳遞的角度看，這是因為',
    r'In a fire, people are told to keep low or crawl when escaping along a smoky corridor. In terms of heat transfer, this is because',
    ('火產生的熱空氣和煙上升聚在上層，近地面的空氣較涼、較清新', 'hot air and smoke from the fire rise and collect in the upper layer, so the air near the floor is cooler and cleaner'),
    [('近地面的熱空氣較多，可以保暖', 'there is more hot air near the floor to keep people warm'),
     ('煙比空氣重，會留在天花', 'smoke is heavier than air and stays near the ceiling'),
     ('地板是良導體，能把熱傳走', 'the floor is a good conductor and conducts heat away')], 'D',
    r'火令空氣受熱，熱空氣和煙密度較小，上升並聚在走廊上層；近地面是較冷、較清新的空氣，所以應彎低身子。A 錯；B：理由自相矛盾（重的應下沉）；C 不是原因。',
    r'Fire heats the air; hot air and smoke are less dense, rise and collect in the upper part of the corridor, leaving cooler, cleaner air near the floor. A is wrong; B contradicts itself (something heavier would sink); C is not the reason.'))

Q.append(mc(3,
    r'在太空站（失重環境）內點燃一支蠟燭，火焰呈圓球形，而且很暗、很快熄滅。以下哪一項是最佳解釋？',
    r'A candle lit in a space station (in a weightless environment) has a spherical, dim flame that soon goes out. Which of the following is the best explanation?',
    ('失重時熱氣體不會上升，沒有對流把燃燒產生的廢氣帶走及帶來新鮮空氣', 'With no weight, hot gases do not rise, so there is no convection to carry away the burnt gases and bring in fresh air'),
    [('太空站內沒有空氣，所以蠟燭不能燃燒', 'There is no air in the space station, so the candle cannot burn'),
     ('太空站的空氣是很好的導體，把火焰的熱傳走', 'The air in the space station is a very good conductor and conducts heat away from the flame'),
     ('失重時火焰的輻射被困住', 'In weightlessness the radiation of the flame is trapped')], 'B',
    r'在地球上，火焰周圍的熱氣體密度小而上升，令火焰呈尖長形，並不斷引入新鮮空氣。失重時「較輕的上升、較重的下沉」不再發生，沒有對流，廢氣圍着火焰，氧氣只能靠很慢的擴散補充，火焰便呈球形、變暗並熄滅。A：太空站有空氣；C：空氣是不良導體；D 錯。',
    r'On Earth, hot gases around a flame are less dense and rise, giving the flame its tall shape and drawing in fresh air. In weightlessness, "less dense rises, denser sinks" no longer happens, so there is no convection; the burnt gases surround the flame and oxygen arrives only by slow diffusion, so the flame is spherical, dim and goes out. A: there is air in the station; C: air is a poor conductor; D is wrong.'))

Q.append(mc(3,
    r'一條盛滿水的玻璃環管在左上角用電熱線圈加熱，並在右下角下方放一個冰袋，如下圖所示。以下哪一項最能描述管內的水？',
    r'A glass loop full of water is heated at the top left corner by a heating coil, and an ice pack is placed under the bottom right corner, as shown. Which of the following best describes the water in the loop?',
    ('只有很微弱的流動，熱水留在上部，冷水留在下部', 'There is very little flow; the hot water stays at the top and the cold water stays at the bottom'),
    [('水順時針快速流動', 'The water flows quickly clockwise'),
     ('水逆時針快速流動', 'The water flows quickly anticlockwise'),
     ('熱水下沉到右下角，冷水上升到左上角', 'Hot water sinks to the bottom right and cold water rises to the top left')], 'C',
    r'熱水密度小，本來就在上面；冷水密度大，本來就在下面。熱水沒有需要上升、冷水也沒有需要下沉，所以不能形成明顯的對流迴圈，水只有很微弱的流動，能量主要靠很慢的傳導。A、B 錯；D 違反密度原理。',
    r'The hot, less dense water is already at the top and the cold, denser water is already at the bottom. Neither needs to rise or sink, so no strong convection loop forms; there is very little flow and energy moves mainly by slow conduction. A, B are wrong; D goes against the density argument.',
    **figs(f_loop, 'tl', 'br')))

Q.append(mc(3,
    r'兩個相同的房間，一間把電暖爐裝在天花板上，另一間放在地上，兩部暖爐功率相同。開啟一段時間後，以下哪一項最可能正確？',
    r'Two identical rooms each have an electric heater of the same power. One heater is fixed on the ceiling and the other is placed on the floor. After they have been on for some time, which of the following is most likely correct?',
    ('天花暖爐的房間，近地面的空氣仍然較冷，因為熱空氣留在上層，難以形成對流', 'In the room with the ceiling heater, the air near the floor is still cool because the warm air stays in the upper part and convection hardly occurs'),
    [('兩個房間各處的溫度一樣，因為暖爐功率相同', 'Both rooms have the same temperature everywhere because the heaters have the same power'),
     ('天花暖爐的房間地面較暖，因為熱空氣由天花向下流', 'The floor in the room with the ceiling heater is warmer because hot air flows down from the ceiling'),
     ('地上暖爐的房間，熱空氣留在地面附近', 'In the room with the floor heater, the warm air stays near the floor')], 'A',
    r'暖爐在地上時，熱空氣上升、冷空氣下沉補充，對流令整個房間變暖。暖爐在天花時，熱空氣本來就在上層，不會下沉，對流很弱，近地面的空氣仍然較冷。B、C、D 都與此相反。',
    r'With the heater on the floor, warm air rises and cool air sinks to replace it, so convection warms the whole room. With the heater on the ceiling, the warm air is already at the top and does not sink, so convection is weak and the air near the floor stays cool. B, C and D contradict this.'))

Q.append(mc(3,
    r'一個燒杯盛水，一個浸入式加熱器放在近水面處，溫度計 T$_1$ 的玻璃泡在加熱器旁邊，T$_2$ 的玻璃泡在杯底，如下圖所示。加熱 5 分鐘後，以下哪一項最可能正確？',
    r'A beaker contains water. An immersion heater is placed near the water surface; the bulb of thermometer T$_1$ is beside the heater and that of T$_2$ is at the bottom, as shown. After 5 minutes of heating, which of the following is most likely correct?',
    ('T$_1$ 的讀數上升很多，T$_2$ 的讀數幾乎不變', 'The reading of T$_1$ rises a lot while that of T$_2$ hardly changes'),
    [('兩支溫度計的讀數上升得一樣多，因為對流令水溫平均', 'Both readings rise by the same amount because convection evens out the temperature'),
     ('T$_2$ 的讀數上升較多，因為熱水會下沉', 'The reading of T$_2$ rises more because hot water sinks'),
     ('兩支溫度計的讀數都不變，因為水是不良導體', 'Neither reading changes because water is a poor conductor')], 'A',
    r'熱水密度較小，留在上層，不能形成對流把能量帶到杯底；水是不良導體，傳導到底部的能量很少。所以 T$_1$ 讀數大升，T$_2$ 幾乎不變。B：此時對流極弱；C：熱水不會下沉；D：T$_1$ 在加熱器旁，讀數必定上升。',
    r'Hot water is less dense and stays at the top, so no convection carries energy to the bottom, and water is a poor conductor so very little energy is conducted down. So T$_1$ rises a lot while T$_2$ hardly changes. B: convection is very weak here; C: hot water does not sink; D: T$_1$ is next to the heater, so its reading must rise.',
    **figs(f_beakertop)))

Q.append(mc(3,
    r'晚上在沒有風的沙灘上生了一堆營火。圍着營火坐的人發現近地面有微風從四方八面吹向營火。以下哪一項是正確的解釋？',
    r'A campfire is lit on a calm beach at night. People sitting around it notice a gentle breeze near the ground blowing towards the fire from all directions. Which of the following is the correct explanation?',
    ('營火上方的熱空氣上升，四周較冷、較密的空氣沿地面流入補充', 'Hot air above the fire rises and cooler, denser air from the surroundings flows in along the ground to replace it'),
    [('營火把四周的空氣加熱，令空氣向營火膨脹', 'The fire heats the surrounding air, which expands towards the fire'),
     ('營火發出的輻射把空氣吸向營火', 'Radiation from the fire pulls air towards the fire'),
     ('營火上方的冷空氣下沉，再向外吹', 'Cold air above the fire sinks and blows outwards')], 'D',
    r'營火令其上方的空氣受熱、密度變小而上升；四周較冷、較密的空氣沿地面流向營火補充，所以近地面感到有風吹向營火。這是對流。A：膨脹不會令空氣朝營火流；B：輻射不會「吸」空氣；C：營火上方是熱空氣上升，不是冷空氣下沉，而且方向相反。',
    r'The fire heats the air above it, which becomes less dense and rises; cooler, denser air from around flows in along the ground to replace it, so a breeze is felt towards the fire. This is convection. A: expansion would not make air flow towards the fire; B: radiation does not "pull" air; C: hot air rises above the fire, not cold air sinking, and the direction is reversed.'))


# =====================================================================
# 傳導 SQ（15）
# =====================================================================
T = 'cond'

Q.append(sq(1,
    r'一名學生把四條大小相同、塗了蠟的棒 P、Q、R、S 的一端插入沸水中。數分鐘後，各棒上蠟熔化的長度如下圖所示。四條棒分別以銅、鋁、鐵和玻璃製成。',
    r'A student puts one end of each of four wax-coated rods P, Q, R and S of the same size into boiling water. After a few minutes, the lengths over which the wax has melted are as shown. The rods are made of copper, aluminium, iron and glass.',
    [P(1, 1, r'哪一條棒是最佳的熱導體？', r'Which rod is the best conductor of heat?',
       r'P \quad 1A', r'P \quad 1A', '1A'),
     P(2, 3, r'以金屬內的粒子解釋為何能量能迅速沿金屬棒傳到遠端。', r'In terms of the particles in a metal, explain why energy travels quickly along a metal rod.',
       r'金屬內有大量自由電子，在熱端獲得動能後移動得很快 \quad 1\\它們迅速移到較冷部分並與粒子碰撞，把能量傳出（比只靠粒子振動快得多） \quad 1',
       r'A metal has many free electrons which gain kinetic energy at the hot end and move fast \quad 1\\They quickly travel to cooler parts and collide with particles there, passing on energy (much faster than by particle vibration alone) \quad 1', '1+1'),
     P(2, 2, r'寫出兩個在這實驗中須保持相同的因素。', r'State two factors that must be kept the same in this experiment.',
       r'任何兩項：棒的粗幼／長度；浸入沸水的長度；蠟層的厚度；加熱時間 \quad 1+1',
       r'Any two: thickness / length of the rods; length put into the water; thickness of the wax layer; heating time \quad 1+1', '1+1')],
    **figs(f_trough, [2.7, 2.1, 1.4, 0.4], ['P', 'Q', 'R', 'S'], show=True)))

Q.append(sq(1,
    r'下圖顯示一個實驗：一小塊冰用鐵絲網壓在試管底部，試管在近頂部處加熱。',
    r'The figure shows an experiment in which a small piece of ice is held at the bottom of a test tube by wire gauze, and the tube is heated near the top.',
    [P(1, 2, r'描述加熱數分鐘後觀察到的現象。', r'Describe what is observed after a few minutes of heating.',
       r'頂部的水沸騰，但底部的冰仍未熔化 \quad 1', r'The water at the top boils but the ice at the bottom has not melted \quad 1', '1'),
     P(1, 2, r'由此可得出甚麼結論？', r'What conclusion can be drawn?',
       r'水是熱的不良導體 \quad 1', r'Water is a poor conductor of heat \quad 1', '1'),
     P(2, 3, r'解釋為何要用鐵絲網把冰壓住，以及為何要在試管頂部附近加熱。', r'Explain why the ice is held down with wire gauze, and why the tube is heated near the top.',
       r'冰的密度比水小，會浮到頂部熱水處，所以要壓住 \quad 1\\在頂部加熱，熱水密度小留在頂部，避免對流把能量帶到冰（只剩傳導） \quad 1',
       r'Ice is less dense than water and would float up to the hot water, so it is held down \quad 1\\Heating at the top keeps the less dense hot water at the top, so convection does not carry energy to the ice (only conduction remains) \quad 1', '1+1')],
    **figs(f_icetube)))

Q.append(sq(1,
    r'一條棒半段是木、半段是黃銅。一名學生用一張紙緊緊包着接駁處，然後把接駁處放在火焰上方，如下圖所示。',
    r'A rod is half wood and half brass. A student wraps a piece of paper tightly round the joint and holds the joint above a flame, as shown.',
    [P(1, 1, r'哪一部分的紙會先燒焦？', r'Which part of the paper is scorched first?',
       r'包着木的部分 \quad 1A', r'The part over the wood \quad 1A', '1A'),
     P(2, 3, r'解釋你在 (a) 的答案。', r'Explain your answer to (a).',
       r'黃銅是良導體，把紙的能量迅速傳走，那部分紙的溫度升得慢，達不到燃點 \quad 1\\木是不良導體，能量留在紙上，紙的溫度很快升到燃點 \quad 1',
       r'Brass is a good conductor and conducts energy away from the paper quickly, so that part of the paper warms slowly and does not reach its burning temperature \quad 1\\Wood is a poor conductor, so energy stays in the paper, which soon reaches its burning temperature \quad 1', '1+1')],
    **figs(f_paper)))

Q.append(sq(2,
    r'大小相同的鋁塊 X 和塑膠塊 Y 放在室溫 25 °C 的實驗室內很久。一名學生在兩塊上各放一塊相同的冰塊，如下圖所示，然後記錄冰塊完全熔化所需的時間。',
    r'An aluminium block X and a plastic block Y of the same size have been in a laboratory at 25 °C for a long time. A student places identical ice cubes on them, as shown, and records the time for each ice cube to melt completely.',
    [P(1, 1, r'哪一塊冰會先完全熔化？', r'Which ice cube melts completely first?',
       r'X（鋁塊）上的冰 \quad 1A', r'The one on X (aluminium) \quad 1A', '1A'),
     P(2, 3, r'冰熔化所需的能量從哪裏來？解釋為何 (a) 的冰熔化得較快。', r'Where does the energy needed to melt the ice come from? Explain why the ice in (a) melts faster.',
       r'能量由塊（及四周空氣）傳到冰 \quad 1\\鋁是良導體，塊內各處的能量能迅速傳導到冰；塑膠是不良導體，接觸冰的部分變冷後，能量補充得很慢 \quad 1',
       r'Energy comes from the block (and the surrounding air) \quad 1\\Aluminium is a good conductor, so energy from the whole block is quickly conducted to the ice; plastic is a poor conductor, so once the part touching the ice cools, energy is replaced only slowly \quad 1', '1+1'),
     P(2, 2, r'另一名學生說：「實驗開始前，鋁塊的溫度一定比塑膠塊低，因為鋁塊摸起來較冷。」指出這說法的錯誤，並加以解釋。',
       r'Another student says, "Before the experiment, the aluminium block must be colder than the plastic block, because it feels colder." Point out the mistake and explain.',
       r'兩塊都在室內很久，溫度都是 25 °C \quad 1\\鋁摸起來較冷，是因為它把手的能量較快傳走，不是溫度較低 \quad 1',
       r'Both blocks have been in the room for a long time and are both at 25 °C \quad 1\\Aluminium feels colder because it conducts energy away from the hand faster, not because it is colder \quad 1', '1+1')],
    **figs(f_iceblocks)))

Q.append(sq(2,
    r'一條棒左半段是銅、右半段是鐵，接駁處在火焰正上方。四枚相同的圖釘 A、B、C、D 用蠟黏在棒底，A、D 與接駁處相距 12 cm，B、C 相距 6 cm，如下圖所示。',
    r'A rod is copper on the left half and iron on the right half, with the joint directly above a flame. Four identical drawing pins A, B, C and D are stuck under the rod with wax. A and D are 12 cm from the joint; B and C are 6 cm from the joint, as shown.',
    [P(1, 1, r'下表是各圖釘跌下的時間。哪一種金屬是較佳的熱導體？', r'The table shows when each pin falls. Which metal is the better conductor of heat?',
       r'銅 \quad 1A', r'Copper \quad 1A', '1A',
       **{'fig_zh': table('zh', [(('圖釘', 'pin'), ['A', 'B', 'C', 'D']), (('跌下時間 / s', 'time to fall / s'), ['95', '30', '140', ('10 分鐘後仍未跌下', 'not fallen after 10 min')])], cw=2.7, hw=2.4),
          'fig_en': table('en', [(('圖釘', 'pin'), ['A', 'B', 'C', 'D']), (('跌下時間 / s', 'time to fall / s'), ['95', '30', '140', ('10 分鐘後仍未跌下', 'not fallen after 10 min')])], cw=3.2, hw=2.6)}),
     P(2, 3, r'有人說：「A 比 C 離火焰較遠，卻比 C 先跌下，所以數據有錯。」你是否同意？解釋你的答案。', r'Someone says, "A is farther from the flame than C but falls before C, so the data must be wrong." Do you agree? Explain your answer.',
       r'不同意 \quad 1\\銅的導熱能力比鐵好得多，能量沿銅傳 12 cm 可比沿鐵傳 6 cm 更快，所以 A 可以先跌下 \quad 1',
       r'No \quad 1\\Copper conducts much better than iron, so energy can travel 12 cm along copper faster than 6 cm along iron; A can fall first \quad 1', '1+1'),
     P(2, 3, r'為何 D 在 10 分鐘後仍未跌下？', r'Why has D not fallen even after 10 minutes?',
       r'鐵是較差的導體，而且能量不斷由棒的表面散失到空氣 \quad 1\\所以 D 處的溫度一直低於蠟的熔點 \quad 1',
       r'Iron is a poorer conductor and energy is continuously lost from the surface of the rod to the air \quad 1\\so the temperature at D stays below the melting point of wax \quad 1', '1+1')],
    **figs(f_pins)))

tX = [20.0, 21.6, 23.4, 25.0, 26.6]
tY = [20.0, 20.4, 20.8, 21.2, 21.6]
dTX = tX[-1] - tX[0]
eX = 420  # 杯中水每升高 1 °C 需吸收的能量 (J)
EX = eX * dTX
PX = EX / (8 * 60)
Q.append(sq(2,
    r'一名學生用以下裝置比較兩種物料的導熱能力。大小相同的棒 X 和 Y 的一端放入 80 °C 的熱水中，另一端分別放入兩杯各盛有相同份量冷水的小杯中，兩條棒都包上隔熱物料。下表記錄兩杯水的溫度。',
    r'A student uses the set-up below to compare how well two materials conduct heat. Rods X and Y of the same size have one end in hot water at 80 °C and the other end in a small cup containing the same amount of cold water. Both rods are lagged. The table records the temperatures of the water in the two cups.',
    [P(1, 1, r'哪一條棒是較佳的導體？', r'Which rod is the better conductor?',
       r'X \quad 1A', r'X \quad 1A', '1A',
       **{'fig_zh': table('zh', [(('時間 / min', 'time / min'), ['0', '2', '4', '6', '8']), (('X 杯水溫 / °C', 'X cup / °C'), ['%.1f' % v for v in tX]), (('Y 杯水溫 / °C', 'Y cup / °C'), ['%.1f' % v for v in tY])], cw=1.2),
          'fig_en': table('en', [(('時間 / min', 'time / min'), ['0', '2', '4', '6', '8']), (('X 杯水溫 / °C', 'water in X / °C'), ['%.1f' % v for v in tX]), (('Y 杯水溫 / °C', 'water in Y / °C'), ['%.1f' % v for v in tY])], cw=1.2)}),
     P(3, 4, r'計算首 8 分鐘內經棒 X 傳到杯中水的能量，以及平均傳熱率。（杯中的水每升高 1 °C 需吸收 420 J；忽略杯水散失的能量。）',
       r'Calculate the energy conducted through rod X to the water in the cup in the first 8 minutes, and the average rate of energy transfer. (The water in the cup needs 420 J for each 1 °C rise in temperature; neglect energy lost from the cup.)',
       r'$E=420\times%s$ \quad 1M\\$=%s$ J \quad 1A\\$P=\dfrac{E}{t}=\dfrac{%s}{8\times60}=%s$ W \quad 1A' % (sf(dTX, 2), sf(EX, 3), sf(EX, 3), sf(PX, 3)),
       r'$E=420\times%s$ \quad 1M\\$=%s$ J \quad 1A\\$P=\dfrac{E}{t}=\dfrac{%s}{8\times60}=%s$ W \quad 1A' % (sf(dTX, 2), sf(EX, 3), sf(EX, 3), sf(PX, 3)), '1M+1A+1A'),
     P(1, 2, r'為何要把兩條棒包上隔熱物料？', r'Why are the rods lagged?',
       r'減少能量由棒的表面散失到空氣，令能量主要沿棒傳到杯中的水 \quad 1',
       r'To reduce energy lost from the surface of the rods to the air, so that the energy is mainly conducted along the rods to the water \quad 1', '1')],
    **figs(f_thermorods)))

Q.append(sq(2,
    r'下圖顯示電腦晶片上的鋁製散熱器。晶片與散熱器之間塗了一層散熱膏。',
    r'The figure shows an aluminium heat sink on a computer chip. A layer of thermal paste is applied between the chip and the heat sink.',
    [P(1, 2, r'為何散熱器用鋁製造？', r'Why is the heat sink made of aluminium?',
       r'鋁是良導體，能把晶片的能量迅速傳導到鰭片 \quad 1', r'Aluminium is a good conductor and conducts energy quickly from the chip to the fins \quad 1', '1'),
     P(2, 3, r'晶片與散熱器的表面看似平滑，其實有很多細小的凹凸，兩者接觸時中間困着空氣。解釋為何塗上散熱膏可以令晶片散熱更好。',
       r'The surfaces of the chip and the heat sink look smooth but have many tiny bumps, so air is trapped between them when they touch. Explain why applying thermal paste helps the chip lose heat better.',
       r'空氣是很差的導體，困住的空氣大大減慢能量由晶片傳到散熱器 \quad 1\\散熱膏填滿空隙，取代空氣，它的導熱能力比空氣好得多 \quad 1',
       r'Air is a very poor conductor, so trapped air greatly slows the conduction of energy from the chip to the heat sink \quad 1\\The paste fills the gaps and replaces the air; it conducts heat much better than air \quad 1', '1+1'),
     P(1, 2, r'散熱器有很多鰭片。這設計有甚麼好處？', r'The heat sink has many fins. What is the advantage of this design?',
       r'增加與空氣接觸的表面面積，令能量較快以對流（及輻射）散到空氣 \quad 1',
       r'It increases the surface area in contact with the air, so energy is lost faster to the air by convection (and radiation) \quad 1', '1')],
    **figs(f_heatsink)))

Q.append(sq(2,
    r'一塊銅絲網放在本生燈上方。在絲網下方點燃煤氣後，火焰只在絲網下面燃燒，如下圖所示。',
    r'A piece of copper gauze is held above a Bunsen burner. When the gas is lit below the gauze, the flame burns only below the gauze, as shown.',
    [P(2, 3, r'解釋為何絲網上方的煤氣沒有着火。', r'Explain why the gas above the gauze does not catch fire.',
       r'銅是良導體，火焰傳給絲網的能量迅速沿絲網傳開並散失 \quad 1\\穿過絲網的煤氣溫度低於燃點，所以不會着火 \quad 1',
       r'Copper is a good conductor, so energy from the flame is quickly conducted along the gauze and spread out \quad 1\\The gas passing through stays below its ignition temperature and does not burn \quad 1', '1+1'),
     P(1, 2, r'若改用一塊大小相同的薄玻璃纖維網（不良導體），預測會發生甚麼事。', r'Predict what would happen if a glass-fibre mesh (a poor conductor) of the same size were used instead.',
       r'網很快變得很熱，網上方的煤氣也會被點燃，火焰在網的上下兩方都燃燒 \quad 1',
       r'The mesh would soon become very hot and the gas above it would also be ignited, so the flame burns above and below the mesh \quad 1', '1'),
     P(1, 2, r'舊式礦工燈的火焰四周用金屬絲網包圍，以防點燃礦坑內的易燃氣體。根據 (a) 說明它如何運作。', r'Old miners\' safety lamps surround the flame with metal gauze so that flammable gas in the mine is not ignited. Using (a), state how this works.',
       r'金屬絲網把火焰的能量傳走，令絲網外的易燃氣體溫度保持在燃點以下 \quad 1',
       r'The metal gauze conducts energy away from the flame, so the flammable gas outside the gauze stays below its ignition temperature \quad 1', '1')],
    **figs(f_gauze)))

Q.append(sq(2,
    r'一個不銹鋼煲的煲底夾有一層銅，而煲柄是一條空心的不銹鋼管。',
    r'A stainless steel pot has a layer of copper sandwiched in its base, and its handle is a hollow stainless steel tube.',
    [P(2, 3, r'解釋煲底夾有銅層的好處。', r'Explain the advantage of the copper layer in the base.',
       r'銅是良導體 \quad 1\\能把爐火的能量迅速、平均地傳遍整個煲底，避免食物局部燒焦 \quad 1',
       r'Copper is a good conductor \quad 1\\It spreads energy from the flame quickly and evenly over the whole base, so food does not burn in one spot \quad 1', '1+1'),
     P(2, 3, r'用空心的鋼管做煲柄，比用實心鋼條較不易燙手。解釋原因。', r'A hollow steel tube handle is less likely to burn the hand than a solid steel bar. Explain why.',
       r'空心管的金屬截面積較小，能傳導能量的途徑較少 \quad 1\\管內是空氣，空氣是不良導體，所以傳到手的能量較少 \quad 1',
       r'A hollow tube has a smaller cross-section of metal, so there is less metal to conduct energy \quad 1\\The inside is filled with air, a poor conductor, so less energy reaches the hand \quad 1', '1+1')]))

mats = [('銅', 'copper', 1.6), ('鋁', 'aluminium', 2.1), ('鐵', 'iron', 4.5), ('玻璃', 'glass', 12), ('木', 'wood', 21), ('發泡膠', 'polystyrene', 32)]
Q.append(sq(2,
    r'一名學生把相同的冰塊放在六塊大小及厚度都相同的物料板上，各板都放在室溫的實驗室內很久。下表記錄冰塊完全熔化所需的時間。',
    r'A student puts identical ice cubes on six plates of different materials, all of the same size and thickness and kept in a laboratory at room temperature for a long time. The table records the time for each ice cube to melt completely.',
    [P(1, 2, r'把六種物料按導熱能力由高至低排列。', r'Arrange the six materials in order of how well they conduct heat, from best to worst.',
       r'銅、鋁、鐵、玻璃、木、發泡膠 \quad 1A', r'copper, aluminium, iron, glass, wood, polystyrene \quad 1A', '1A'),
     P(2, 3, r'發泡膠是固體，但含有大量細小氣泡。解釋為何發泡膠板上的冰熔化得最慢。', r'Polystyrene is a solid but contains a large number of tiny air bubbles. Explain why the ice on the polystyrene plate melts most slowly.',
       r'發泡膠困住大量空氣，空氣是很差的導體 \quad 1\\空氣被困在小氣泡內不能流動，沒有對流，所以由板傳到冰的能量很少 \quad 1',
       r'Polystyrene traps a lot of air, a very poor conductor \quad 1\\The air is trapped in tiny bubbles and cannot flow, so there is no convection; very little energy reaches the ice from the plate \quad 1', '1+1'),
     P(1, 2, r'黃銅的導熱能力介乎鋁和鐵之間。估計在黃銅板上的冰熔化所需的時間範圍。', r'Brass conducts heat better than iron but not as well as aluminium. Estimate the range of time needed for the ice on a brass plate to melt.',
       r'介乎 2.1 min 與 4.5 min 之間 \quad 1A', r'Between 2.1 min and 4.5 min \quad 1A', '1A')],
    **{'fig_zh': table('zh', [(('物料', 'material'), [m[0] for m in mats]), (('熔化時間 / min', 'time / min'), [str(m[2]) for m in mats])], cw=1.25),
       'fig_en': table('en', [(('物料', 'material'), [m[1] for m in mats]), (('熔化時間 / min', 'time / min'), [str(m[2]) for m in mats])], cw=1.75, hw=2.2)}))

Q.append(sq(3,
    r'煮一大煲稠粥時，若不攪拌，煲底的粥很容易燒焦。',
    r'When a large pot of thick congee is cooked without stirring, the congee at the bottom burns easily.',
    [P(3, 4, r'從熱傳遞的角度解釋為何稠粥比稀湯更容易在煲底燒焦。', r'In terms of heat transfer, explain why thick congee burns at the bottom more easily than a thin soup.',
       r'稀湯在煲底受熱後上升、冷湯下沉，對流不斷把能量帶離煲底 \quad 1\\稠粥難以流動，對流很弱 \quad 1\\粥是不良導體，能量積聚在煲底，底層的粥溫度過高而燒焦 \quad 1',
       r'Thin soup heated at the base rises and cooler soup sinks, so convection keeps carrying energy away from the base \quad 1\\Thick congee hardly flows, so convection is weak \quad 1\\Congee is a poor conductor, so energy builds up at the base and the bottom layer overheats and burns \quad 1', '1+1+1'),
     P(1, 2, r'為何不時攪拌可以減少燒焦？', r'Why does stirring from time to time reduce burning?',
       r'攪拌把煲底熱的粥與上面較冷的粥混合，代替對流把能量帶離煲底 \quad 1',
       r'Stirring mixes the hot congee at the base with cooler congee above, carrying energy away from the base as convection would \quad 1', '1'),
     P(2, 3, r'有人建議改用煲底較厚、夾有銅層的煲。解釋這建議如何減少燒焦。', r'Someone suggests using a pot with a thicker base containing a copper layer. Explain how this reduces burning.',
       r'銅是良導體，能量沿煲底迅速傳開 \quad 1\\煲底溫度較平均，不會在火焰正上方出現特別熱的一點，所以較少燒焦 \quad 1',
       r'Copper is a good conductor, so energy spreads quickly across the base \quad 1\\The base temperature is more even, with no very hot spot above the flame, so burning is less likely \quad 1', '1+1')]))

Q.append(sq(3,
    r'下圖顯示冬天下雪後兩間相同的屋 A 和 B。兩屋內部的溫度相同，屋頂都受到相同的陽光照射。數小時後，屋 A 屋頂大部分的雪已熔化，屋 B 屋頂的雪則幾乎沒有熔化。',
    r'The figure shows two identical houses A and B after snowfall in winter. The inside temperatures are the same and the roofs receive the same sunlight. After a few hours, most of the snow on the roof of A has melted, but the snow on B has hardly melted.',
    [P(1, 1, r'哪一間屋的屋頂隔熱較好？', r'Which house has the better insulated roof?',
       r'屋 B \quad 1A', r'House B \quad 1A', '1A'),
     P(2, 3, r'以傳導解釋你在 (a) 的答案。', r'Explain your answer to (a) in terms of conduction.',
       r'屋 A 經天花及屋頂傳導出去的能量較多，令屋頂溫度升高，雪便熔化 \quad 1\\屋 B 經屋頂傳導出去的能量少，屋頂保持在 0 °C 以下，表示隔熱較好 \quad 1',
       r'More energy is conducted out through the ceiling and roof of A, which warms the roof and melts the snow \quad 1\\Little energy is conducted out through the roof of B, which stays below 0 °C, so B is better insulated \quad 1', '1+1'),
     P(2, 3, r'建議一種可鋪在閣樓地板上的隔熱物料，並解釋它如何減少能量散失。', r'Suggest a material that could be laid on the loft floor as insulation and explain how it reduces energy loss.',
       r'例如：玻璃纖維棉／岩棉／發泡膠 \quad 1\\物料困住大量空氣，空氣是不良導體，而且困住的空氣不能形成對流 \quad 1',
       r'e.g. glass-fibre wool / rock wool / polystyrene \quad 1\\It traps a lot of air, a poor conductor, and the trapped air cannot form convection currents \quad 1', '1+1')],
    **figs(f_roof)))

Q.append(sq(3,
    r'羽絨外套內填滿蓬鬆的羽絨。',
    r'A down jacket is filled with fluffy down feathers.',
    [P(2, 3, r'以粒子解釋為何氣體是很差的熱導體。', r'In terms of particles, explain why gases are very poor conductors of heat.',
       r'傳導靠粒子把能量傳給鄰近粒子 \quad 1\\氣體粒子相距很遠，碰撞較少，能量很難傳遞 \quad 1',
       r'Conduction relies on particles passing energy to neighbouring particles \quad 1\\Gas particles are far apart and collide less often, so energy is hardly passed on \quad 1', '1+1'),
     P(2, 3, r'解釋羽絨外套為何能保暖。', r'Explain why a down jacket keeps a person warm.',
       r'羽絨之間困住大量空氣，空氣是不良導體，減少由身體傳導出去的能量 \quad 1\\空氣被羽絨困住，不能流動，所以也減少對流 \quad 1',
       r'The down traps a lot of air, a poor conductor, which reduces the energy conducted away from the body \quad 1\\The trapped air cannot flow, so convection is also reduced \quad 1', '1+1'),
     P(2, 3, r'羽絨外套濕透後，保暖能力大減。解釋原因。', r'A soaked down jacket keeps the body much less warm. Explain why.',
       r'羽絨之間的空氣被水取代（羽絨也塌下，困住的空氣減少） \quad 1\\水的導熱能力比空氣好得多，能量較快由身體傳導出去 \quad 1',
       r'Water replaces the air between the feathers (and the down collapses, trapping less air) \quad 1\\Water conducts heat much better than air, so energy is conducted away from the body faster \quad 1', '1+1')]))

Q.append(sq(1,
    r'傳導在金屬和非金屬中以不同方式進行。',
    r'Conduction takes place in different ways in metals and non-metals.',
    [P(2, 3, r'以粒子解釋一條木棒的一端被加熱後，另一端如何也慢慢變熱。', r'In terms of particles, explain how the other end of a wooden rod slowly becomes warm when one end is heated.',
       r'熱端的粒子獲得能量，振動加劇 \quad 1\\它們碰撞鄰近的粒子，把能量逐一傳到冷端 \quad 1',
       r'Particles at the hot end gain energy and vibrate more vigorously \quad 1\\They collide with neighbouring particles and pass the energy on, one by one, to the cold end \quad 1', '1+1'),
     P(1, 2, r'金屬除了以上的方式外，還有甚麼方法傳導能量，令傳導快得多？', r'Apart from the above, how else do metals conduct energy, making conduction much faster?',
       r'金屬內的自由電子獲得動能後迅速移到較冷部分，與粒子碰撞把能量傳出 \quad 1',
       r'Free electrons gain kinetic energy and move quickly to cooler parts, passing energy on when they collide with particles \quad 1', '1'),
     P(1, 1, r'為何真空中不能出現傳導？', r'Why can conduction not take place in a vacuum?',
       r'真空中沒有粒子（介質）傳遞能量 \quad 1', r'There are no particles (no medium) in a vacuum to pass on energy \quad 1', '1')]))

Lcu = [0, 3.0, 4.6, 5.5, 5.8, 5.8]
Lfe = [0, 0.8, 1.3, 1.6, 1.7, 1.7]
Q.append(sq(2,
    r'一名學生把大小相同、塗了蠟的銅棒和鐵棒的一端插入沸水中，每 2 分鐘量度一次各棒上蠟熔化的長度，結果如下表所示。',
    r'A student puts one end of a wax-coated copper rod and a wax-coated iron rod of the same size into boiling water, and measures the length over which the wax has melted on each rod every 2 minutes. The results are shown below.',
    [P(1, 2, r'根據數據，哪一種金屬是較佳的導體？寫出一項支持你答案的數據。', r'From the data, which metal is the better conductor? Quote one piece of data to support your answer.',
       r'銅；例如 2 分鐘時銅棒上熔化了 3.0 cm，鐵棒只有 0.8 cm \quad 1A', r'Copper; e.g. at 2 min the wax had melted over 3.0 cm on copper but only 0.8 cm on iron \quad 1A', '1A',
       **{'fig_zh': table('zh', [(('時間 / min', 'time / min'), ['0', '2', '4', '6', '8', '10']), (('銅棒 / cm', 'copper / cm'), ['%.1f' % v for v in Lcu]), (('鐵棒 / cm', 'iron / cm'), ['%.1f' % v for v in Lfe])], cw=1.0, hw=2.4),
          'fig_en': table('en', [(('時間 / min', 'time / min'), ['0', '2', '4', '6', '8', '10']), (('銅棒 / cm', 'copper / cm'), ['%.1f' % v for v in Lcu]), (('鐵棒 / cm', 'iron / cm'), ['%.1f' % v for v in Lfe])], cw=1.0, hw=2.4)}),
     P(2, 3, r'解釋為何 8 分鐘後，兩條棒上蠟熔化的長度都不再增加。', r'Explain why the melted lengths on both rods stop increasing after 8 minutes.',
       r'棒一方面由沸水獲得能量，一方面由表面散失能量到空氣，最後達到穩定 \quad 1\\沿棒的溫度逐漸下降，在某一點以外低於蠟的熔點，蠟不再熔化 \quad 1',
       r'Each rod gains energy from the boiling water and loses energy from its surface to the air until a steady state is reached \quad 1\\The temperature falls along the rod and beyond a certain point is below the melting point of wax, so no more wax melts \quad 1', '1+1'),
     P(1, 2, r'若改用 70 °C 的熱水重做實驗，預測銅棒上蠟熔化的最終長度會怎樣改變。', r'Predict how the final melted length on the copper rod would change if the experiment were repeated with water at 70 °C.',
       r'較短（棒各處的溫度較低，較早降到蠟的熔點以下） \quad 1', r'Shorter (the rod is cooler everywhere, so it falls below the melting point of wax sooner) \quad 1', '1')]))


# =====================================================================
# 對流 SQ（15）
# =====================================================================
T = 'convn'

Q.append(sq(1,
    r'一名學生把一粒高錳酸鉀晶體輕輕放在一燒杯冷水的底部中央，然後在晶體正下方用小火加熱，如下圖所示。',
    r'A student gently places a potassium permanganate crystal at the centre of the bottom of a beaker of cold water and heats the water gently directly below the crystal, as shown.',
    [P(2, 3, r'描述紫色的水的移動路徑。（可參考圖中的 P、Q、R。）', r'Describe the path of the purple water. (You may refer to P, Q and R in the figure.)',
       r'紫色的水由晶體沿中央向上升到 Q（水面） \quad 1\\再向兩旁散開，沿杯壁經 P 和 R 下沉，在杯底流回中央 \quad 1',
       r'Purple water rises from the crystal up the middle to Q (the surface) \quad 1\\It then spreads out to both sides, sinks down the walls past P and R, and flows back along the bottom to the centre \quad 1', '1+1'),
     P(2, 3, r'解釋為何晶體上方的水會上升。', r'Explain why the water above the crystal rises.',
       r'該處的水受熱膨脹，密度變小 \quad 1\\被四周較冷、密度較大的水推上 \quad 1',
       r'The water there is heated, expands and becomes less dense \quad 1\\It is pushed up by the surrounding cooler, denser water \quad 1', '1+1'),
     P(1, 1, r'寫出這種熱傳遞方式的名稱。', r'Name this method of heat transfer.',
       r'對流 \quad 1A', r'Convection \quad 1A', '1A')],
    **figs(f_crystal)))

Q.append(sq(1,
    r'下圖顯示一個房間的剖面，暖爐放在右牆旁的地上，門窗緊閉。',
    r'The figure shows a cross-section of a room with a heater on the floor next to the right-hand wall. The doors and windows are closed.',
    [P(2, 3, r'描述房內空氣的對流路徑，說明空氣在 Q、P 和 R 處向哪個方向移動。', r'Describe the convection current of the air in the room, stating the direction of air movement at Q, P and R.',
       r'Q：熱空氣向上升（再沿天花向左流） \quad 1\\P：沿左牆向下沉；R：沿地面向右流回暖爐 \quad 1',
       r'Q: warm air rises (then flows left along the ceiling) \quad 1\\P: sinks down the left wall; R: flows right along the floor back to the heater \quad 1', '1+1'),
     P(1, 2, r'暖爐開了一段時間後，房內哪裏的空氣最暖？', r'After the heater has been on for some time, where is the air warmest in the room?',
       r'近天花板（房間上層） \quad 1A', r'Near the ceiling (upper part of the room) \quad 1A', '1A'),
     P(1, 2, r'為何暖爐通常放在地上，而不放在近天花板處？', r'Why is a heater usually placed on the floor rather than near the ceiling?',
       r'熱空氣會上升，暖爐在低處才能形成對流，令整個房間變暖 \quad 1',
       r'Warm air rises, so a heater at a low position sets up convection that warms the whole room \quad 1', '1')],
    **figs(f_room, [('P', 0.5, 2.0), ('Q', 6.2, 2.4), ('R', 2.5, 0.25)])))

Q.append(sq(1,
    r'一個紙螺旋用線掛在一個亮着的燈泡上方，如下圖所示。',
    r'A paper spiral hangs on a thread above a lit bulb, as shown.',
    [P(1, 1, r'描述觀察到的現象。', r'Describe what is observed.',
       r'紙螺旋轉動 \quad 1', r'The paper spiral turns \quad 1', '1'),
     P(2, 3, r'解釋 (a) 的現象。', r'Explain the observation in (a).',
       r'燈泡附近的空氣受熱，密度變小而上升 \quad 1\\向上的氣流推動紙螺旋轉動 \quad 1',
       r'Air near the bulb is heated, becomes less dense and rises \quad 1\\The rising air pushes on the spiral and makes it turn \quad 1', '1+1'),
     P(1, 2, r'若把燈關掉，預測一段時間後紙螺旋會怎樣。解釋你的答案。', r'Predict what happens to the spiral some time after the bulb is switched off. Explain your answer.',
       r'紙螺旋停止轉動，因為燈泡冷卻後不再有上升的熱空氣 \quad 1',
       r'The spiral stops turning because once the bulb cools there is no rising warm air \quad 1', '1')],
    **figs(f_spiral)))

Q.append(sq(2,
    r'一支點燃的蠟燭放在燒杯底部左邊，杯口插了一張 T 形卡紙，把杯的上半部分成 X、Y 兩邊。一張冒煙的紙放在 Y 邊上方，如下圖所示。',
    r'A lit candle stands at the bottom left of a beaker. A T-shaped card in the mouth of the beaker divides the upper part into sides X and Y. A piece of smouldering paper is held above side Y, as shown.',
    [P(2, 3, r'描述煙的移動路徑。', r'Describe the path of the smoke.',
       r'煙由 Y 邊向下進入燒杯 \quad 1\\經過蠟燭附近後由 X 邊升出 \quad 1',
       r'The smoke goes down into the beaker on side Y \quad 1\\passes near the candle and rises out on side X \quad 1', '1+1'),
     P(2, 3, r'解釋煙為何這樣移動。', r'Explain why the smoke moves this way.',
       r'蠟燭令 X 邊的空氣受熱，密度變小而上升離開燒杯 \quad 1\\Y 邊較冷、較密的空氣下沉補充，把煙帶入燒杯 \quad 1',
       r'The candle heats the air on side X, which becomes less dense and rises out of the beaker \quad 1\\Cooler, denser air on side Y sinks to replace it, carrying the smoke in \quad 1', '1+1'),
     P(2, 3, r'若拿走 T 形卡紙，蠟燭燃燒一段時間後火焰變得很弱。提出一個可能的解釋。', r'If the T-shaped card is removed, the candle flame becomes very weak after a while. Suggest a possible explanation.',
       r'沒有卡紙分隔，上升的熱氣體與流入的冷空氣在杯口互相阻礙，不能形成穩定的對流 \quad 1\\燃燒後的廢氣不易排出，新鮮空氣（氧氣）補充不足 \quad 1',
       r'Without the card, the rising hot gases and the incoming cool air get in each other\'s way at the mouth, so a steady convection current cannot form \quad 1\\The burnt gases are not removed easily and fresh air (oxygen) is not replaced fast enough \quad 1', '1+1')],
    **figs(f_candleT)))

Q.append(sq(2,
    r'一條盛滿水的玻璃環管，在左下角以本生燈加熱，右上角放一塊冰，如下圖所示。',
    r'A glass loop full of water is heated at the bottom left corner by a Bunsen burner, and a piece of ice is placed at the top right corner, as shown.',
    [P(1, 2, r'水在環管內順時針還是逆時針流動？', r'Does the water flow clockwise or anticlockwise in the loop?',
       r'順時針 \quad 1A', r'Clockwise \quad 1A', '1A'),
     P(2, 3, r'解釋為何冰塊能令水流得更快。', r'Explain why the ice makes the water flow faster.',
       r'冰把右上角的水冷卻，令其密度變大而沿右邊下沉 \quad 1\\左邊的熱水上升、右邊的冷水下沉，兩邊的密度差較大，對流較強 \quad 1',
       r'The ice cools the water at the top right, making it denser so it sinks down the right side \quad 1\\Hot water rises on the left while cold water sinks on the right; the larger density difference gives a stronger convection current \quad 1', '1+1'),
     P(1, 2, r'若在 S 處（左邊管中間）滴入一滴墨水，墨水最先流到哪一點：P、Q 還是 R？', r'If a drop of ink is added at S (the middle of the left tube), which point does the ink reach first: P, Q or R?',
       r'P \quad 1A', r'P \quad 1A', '1A')],
    **figs(f_loop, 'bl', 'tr')))

Q.append(sq(2,
    r'下圖顯示兩個相同的魚缸 X 和 Y，各放有一支相同的加熱器，但位置不同。冬天時，兩缸水的起始溫度相同。',
    r'The figure shows two identical fish tanks X and Y, each with an identical heater at a different position. In winter, the water in both tanks starts at the same temperature.',
    [P(1, 1, r'哪一個魚缸的水會較快全部變暖？', r'In which tank does all the water become warm sooner?',
       r'X \quad 1A', r'X \quad 1A', '1A'),
     P(2, 3, r'解釋你在 (a) 的答案。', r'Explain your answer to (a).',
       r'X 的加熱器在底部，熱水上升、冷水下沉補充，形成對流，整缸水都被加熱 \quad 1\\Y 的加熱器在上方，熱水密度小，留在上層，下層的水只靠很慢的傳導受熱 \quad 1',
       r'In X the heater is at the bottom: warm water rises and cool water sinks to replace it, so a convection current heats all the water \quad 1\\In Y the heater is near the top: the warm, less dense water stays at the top and the lower water is heated only by slow conduction \quad 1', '1+1'),
     P(2, 2, r'魚缸 Y 中，喜歡在缸底活動的魚可能會怎樣？加熱器附近的溫度計讀數會給養魚的人甚麼錯誤印象？', r'In tank Y, what may happen to fish that like to stay near the bottom? What false impression may a thermometer near the heater give the owner?',
       r'缸底的水仍然很冷，魚可能着涼／生病 \quad 1\\溫度計讀數高，令人誤以為整缸水都已夠暖 \quad 1',
       r'The water at the bottom stays cold, so the fish may get too cold / fall ill \quad 1\\The thermometer shows a high reading, giving the false impression that all the water is warm enough \quad 1', '1+1')],
    **figs(f_aquarium)))

Q.append(sq(2,
    r'一杯室溫的汽水，水面浮着幾塊冰，如下圖所示。',
    r'A glass of soft drink at room temperature has a few ice cubes floating on its surface, as shown.',
    [P(2, 3, r'描述 P 和 Q 處汽水的流動，並解釋整杯汽水如何變冷。', r'Describe the flow of the drink at P and Q, and explain how the whole drink becomes cold.',
       r'冰塊附近的汽水被冷卻，密度變大而下沉（經 P 到 Q） \quad 1\\較暖的汽水被推上頂部再被冷卻，形成對流，整杯變冷 \quad 1',
       r'Drink near the ice is cooled, becomes denser and sinks (past P towards Q) \quad 1\\Warmer drink is pushed up to the top to be cooled, forming a convection current that cools the whole glass \quad 1', '1+1'),
     P(2, 3, r'若用一個小金屬網把冰塊壓在杯底，預測經過相同時間後，P 處的汽水會否同樣冷。解釋你的答案。', r'If the ice cubes are held at the bottom of the glass by a small metal net, predict whether the drink at P would be as cold after the same time. Explain your answer.',
       r'不會，P 處的汽水會較暖 \quad 1\\被冷卻的汽水密度大，留在杯底，不會上升，上層的汽水只靠很慢的傳導冷卻 \quad 1',
       r'No, the drink at P would be warmer \quad 1\\The cooled drink is denser and stays at the bottom; it does not rise, so the upper drink is cooled only by slow conduction \quad 1', '1+1')],
    **figs(f_drink)))

Q.append(sq(2,
    r'下圖顯示一個廚房的剖面。抽油煙機裝在煤氣爐正上方，右牆有一個高窗 X 和一個低窗 Y。',
    r'The figure shows a cross-section of a kitchen. A cooker hood is fitted directly above the gas stove. There is a high window X and a low window Y on the right-hand wall.',
    [P(2, 3, r'解釋為何抽油煙機要裝在煤氣爐的正上方。', r'Explain why the cooker hood is fitted directly above the gas stove.',
       r'煮食時爐頭上方的空氣受熱，密度變小而上升 \quad 1\\熱空氣把油煙一併帶上，抽油煙機在正上方便能把它們抽走 \quad 1',
       r'Air above the stove is heated during cooking, becomes less dense and rises \quad 1\\The rising hot air carries the fumes up, so a hood directly above can remove them \quad 1', '1+1'),
     P(2, 3, r'沒有開抽油煙機時，為了令廚房通風，最好同時打開 X 和 Y。解釋原因。', r'With the cooker hood off, it is best to open both X and Y to ventilate the kitchen. Explain why.',
       r'廚房內的熱空氣上升，由高窗 X 流出 \quad 1\\室外較冷的空氣由低窗 Y 流入補充，形成對流，持續換氣 \quad 1',
       r'Hot air in the kitchen rises and flows out through the high window X \quad 1\\Cooler outside air flows in through the low window Y to replace it, setting up convection that keeps the air changing \quad 1', '1+1')],
    **figs(f_kitchen)))

V, r_c, r_h = 0.20, 1.20, 0.95
mc_, mh_ = V * r_c, V * r_h
Q.append(sq(2,
    r'一個孔明燈的紙罩容積為 0.20 m$^3$，開口向下。點燃燈下的燃料後，罩內空氣的密度由 1.20 kg m$^{-3}$ 下降至 0.95 kg m$^{-3}$，而外面空氣的密度保持 1.20 kg m$^{-3}$。',
    r'The paper envelope of a sky lantern has a volume of 0.20 m$^3$ and is open at the bottom. After the fuel under it is lit, the density of the air inside falls from 1.20 kg m$^{-3}$ to 0.95 kg m$^{-3}$, while the outside air stays at 1.20 kg m$^{-3}$.',
    [P(2, 3, r'解釋為何罩內空氣的密度會下降。', r'Explain why the density of the air inside falls.',
       r'空氣受熱膨脹，體積增大 \quad 1\\部分空氣由開口被擠出，罩內空氣的質量減少，而容積不變，所以密度下降 \quad 1',
       r'The air is heated and expands \quad 1\\Some air is pushed out through the opening, so the mass of air inside decreases while the volume is fixed, and the density falls \quad 1', '1+1'),
     P(2, 3, r'計算加熱前後罩內空氣的質量，以及被擠出的空氣的質量。', r'Calculate the mass of air inside before and after heating, and the mass of air pushed out.',
       r'加熱前 $m=\rho V=(1.20)(0.20)=%s$ kg；加熱後 $m=(0.95)(0.20)=%s$ kg \quad 1M\\被擠出的空氣 $=%s$ kg \quad 1A' % (sf(mc_, 3), sf(mh_, 3), sf(mc_ - mh_, 2)),
       r'Before: $m=\rho V=(1.20)(0.20)=%s$ kg; after: $m=(0.95)(0.20)=%s$ kg \quad 1M\\Mass pushed out $=%s$ kg \quad 1A' % (sf(mc_, 3), sf(mh_, 3), sf(mc_ - mh_, 2)), '1M+1A'),
     P(1, 2, r'燃料燒完後，孔明燈最後會落下。解釋原因。', r'When the fuel has burnt out, the lantern eventually comes down. Explain why.',
       r'罩內空氣冷卻，密度增大至與外面空氣相近，不再被推上 \quad 1',
       r'The air inside cools and its density rises to about that of the outside air, so the lantern is no longer pushed up \quad 1', '1')]))

Q.append(sq(2,
    r'晴天時，滑翔機常在一片深色的空地上空盤旋升高。',
    r'On sunny days, gliders often circle and gain height above a patch of dark open ground.',
    [P(2, 3, r'描述並解釋空地上方空氣的移動。', r'Describe and explain the movement of the air above the ground.',
       r'空地吸收陽光變熱，把貼近地面的空氣加熱，空氣膨脹、密度變小 \quad 1\\熱空氣上升，形成上升氣流（四周較冷的空氣流入補充） \quad 1',
       r'The ground absorbs sunlight and heats the air next to it, which expands and becomes less dense \quad 1\\The warm air rises as a rising current (with cooler air flowing in from around to replace it) \quad 1', '1+1'),
     P(1, 2, r'為何滑翔機在空地上空盤旋，而不是直線飛走？', r'Why do gliders circle above the ground instead of flying straight away?',
       r'盤旋可留在上升氣流內，不斷被帶高 \quad 1', r'Circling keeps them inside the rising current so they keep being carried up \quad 1', '1'),
     P(1, 2, r'晚上，地面冷卻得較快。預測晚上空地上方的空氣會否同樣上升。', r'At night, the ground cools quickly. Predict whether the air above the ground still rises at night.',
       r'不會；貼近地面的空氣被冷卻，密度較大，不會上升 \quad 1', r'No; the air next to the ground is cooled and denser, so it does not rise \quad 1', '1')]))

Q.append(sq(2,
    r'大廈發生火警時，火災產生大量熱煙。',
    r'In a fire in a building, a large amount of hot smoke is produced.',
    [P(2, 3, r'解釋為何熱煙會聚集在走廊的上層。', r'Explain why hot smoke collects in the upper part of a corridor.',
       r'火令空氣受熱膨脹，密度變小 \quad 1\\熱空氣被較冷、較密的空氣推上，把煙一併帶到上層 \quad 1',
       r'The fire heats the air, which expands and becomes less dense \quad 1\\The hot air is pushed up by cooler, denser air and carries the smoke to the upper part \quad 1', '1+1'),
     P(1, 2, r'據此，逃生時應怎樣做？', r'Hence, what should people do when escaping?',
       r'彎低身子／爬行，因為近地面的空氣較冷、較清新 \quad 1', r'Keep low / crawl, because the air near the floor is cooler and cleaner \quad 1', '1'),
     P(1, 2, r'樓梯間的防煙門平時要關上。從對流的角度說明原因。', r'Smoke doors on staircases should normally be kept closed. Using ideas of convection, state why.',
       r'樓梯間像煙囱，熱煙會沿樓梯向上升到其他樓層；關門可阻止熱煙流入 \quad 1',
       r'A staircase acts like a chimney: hot smoke would rise up it to other floors; closing the doors stops the smoke from flowing in \quad 1', '1')]))

Q.append(sq(3,
    r'國際太空站內處於失重狀態。',
    r'The inside of the International Space Station is in a weightless condition.',
    [P(2, 3, r'解釋為何太空站內不會出現自然的對流。', r'Explain why natural convection does not occur inside the space station.',
       r'對流靠密度較小的熱流體上升、密度較大的冷流體下沉 \quad 1\\失重時沒有「上升」或「下沉」的效果，熱空氣不會自行離開熱的地方 \quad 1',
       r'Convection relies on less dense hot fluid rising and denser cold fluid sinking \quad 1\\In weightlessness there is no rising or sinking, so hot air does not move away from a hot object by itself \quad 1', '1+1'),
     P(2, 3, r'太空站內的電子儀器都要用風扇散熱。解釋若風扇停止，儀器為何容易過熱。', r'Electronic equipment in the station must be cooled by fans. Explain why the equipment overheats easily if the fans stop.',
       r'儀器周圍的空氣受熱後不會流走，在儀器四周形成一層熱空氣 \quad 1\\空氣是不良導體，能量只能靠很慢的傳導散失，所以儀器溫度不斷上升 \quad 1',
       r'Air heated around the equipment does not move away, so a layer of hot air builds up around it \quad 1\\Air is a poor conductor, so energy is lost only by slow conduction and the temperature of the equipment keeps rising \quad 1', '1+1'),
     P(2, 3, r'太空人在太空站內點燃一支蠟燭，火焰呈圓球形，而且很快熄滅。解釋原因。', r'An astronaut lights a candle in the station. The flame is spherical and soon goes out. Explain why.',
       r'沒有對流，熱氣體不會向上流，火焰向各方向擴散成球形 \quad 1\\燃燒後的廢氣圍着火焰不被帶走，新鮮空氣（氧氣）補充太慢，火焰便熄滅 \quad 1',
       r'With no convection, the hot gases do not flow upwards, so the flame spreads equally in all directions and is spherical \quad 1\\The burnt gases stay around the flame and fresh air (oxygen) is replaced too slowly, so the flame goes out \quad 1', '1+1')]))

hts = ['0.1', '1.0', '2.0', '2.7']
TA = ['22.0', '21.5', '21.0', '20.5']
TB = ['16.0', '18.5', '22.5', '27.0']
Q.append(sq(3,
    r'兩個相同的房間 A 和 B 分別用地暖（在地板內鋪設發熱管）和裝在天花板上的電暖爐取暖，兩者功率相同。開啟兩小時後，在不同高度量度室溫，結果如下表所示。',
    r'Two identical rooms A and B are heated by underfloor heating (heating pipes in the floor) and by an electric heater on the ceiling respectively, with the same power. After two hours, the air temperature is measured at different heights. The results are shown below.',
    [P(1, 1, r'哪一個房間用天花電暖爐取暖？', r'Which room is heated by the ceiling heater?',
       r'房間 B \quad 1A', r'Room B \quad 1A', '1A',
       **{'fig_zh': table('zh', [(('離地高度 / m', 'height / m'), hts), (('房間 A 溫度 / °C', 'room A / °C'), TA), (('房間 B 溫度 / °C', 'room B / °C'), TB)], cw=1.3, hw=3.0),
          'fig_en': table('en', [(('離地高度 / m', 'height above floor / m'), hts), (('房間 A 溫度 / °C', 'room A / °C'), TA), (('房間 B 溫度 / °C', 'room B / °C'), TB)], cw=1.3, hw=3.6)}),
     P(2, 3, r'解釋房間 B 的溫度分佈。', r'Explain the temperature distribution in room B.',
       r'天花暖爐加熱上層空氣，熱空氣密度小，留在上層 \quad 1\\冷空氣留在下層，不能形成對流，所以愈近地面愈冷 \quad 1',
       r'The ceiling heater heats the upper air, which is less dense and stays at the top \quad 1\\The cool air stays below and no convection current forms, so the air gets colder nearer the floor \quad 1', '1+1'),
     P(2, 3, r'解釋為何房間 A 各高度的溫度相差很少。', r'Explain why the temperatures at different heights in room A differ only slightly.',
       r'地板把貼近地面的空氣加熱，熱空氣上升、較冷的空氣下沉補充 \quad 1\\對流令房內空氣不斷混合，各處溫度相近 \quad 1',
       r'The floor heats the air next to it; the warm air rises and cooler air sinks to replace it \quad 1\\The convection current keeps mixing the air, so temperatures are similar everywhere \quad 1', '1+1'),
     P(1, 2, r'哪一個房間令坐着的人感覺較舒適？用表中數據說明。', r'In which room does a seated person feel more comfortable? Use data from the table.',
       r'房間 A；坐着時頭腳附近（0.1 m 至 1.0 m）約 21–22 °C，而房間 B 腳部只有 16.0 °C \quad 1',
       r'Room A; near a seated person (0.1 m to 1.0 m) it is about 21–22 °C, while in room B it is only 16.0 °C at the feet \quad 1', '1')]))

Q.append(sq(3,
    r'一個水缸的左下角有一個加熱器，右上角放了一個冰袋。P、Q、R、S 是缸內四點，如下圖所示。',
    r'A tank of water has a heater at the bottom left and an ice pack at the top right. P, Q, R and S are four points in the tank, as shown.',
    [P(2, 3, r'描述缸內水的對流路徑，說明水在 Q 和 S 處的流動方向。', r'Describe the convection current in the tank, stating the direction of flow at Q and at S.',
       r'水在加熱器上方（P）上升，Q 處沿頂部向右流 \quad 1\\在冰袋下方下沉，S 處沿缸底向左流回加熱器 \quad 1',
       r'Water rises above the heater (at P) and flows to the right along the top at Q \quad 1\\It sinks below the ice pack and flows left along the bottom at S back to the heater \quad 1', '1+1'),
     P(2, 2, r'把四點按水溫由高至低排列，並解釋 R 為何溫度最低。', r'Arrange the four points in order of water temperature from highest to lowest, and explain why R is the coldest.',
       r'P、Q、S、R \quad 1\\R 在冰袋正下方，剛被冰袋冷卻的水沿右邊下沉經過 R \quad 1',
       r'P, Q, S, R \quad 1\\R is directly below the ice pack, where water just cooled by the ice pack sinks down the right side \quad 1', '1+1'),
     P(2, 3, r'若把加熱器移到右上角、冰袋移到左下角，缸內的水會怎樣？解釋你的答案。', r'If the heater is moved to the top right and the ice pack to the bottom left, what happens to the water in the tank? Explain your answer.',
       r'幾乎不會形成對流，熱水留在上層，冷水留在下層 \quad 1\\熱水密度小，本來就在上面；冷水密度大，本來就在下面，所以不會上升或下沉 \quad 1',
       r'Hardly any convection forms: hot water stays at the top and cold water at the bottom \quad 1\\The less dense hot water is already at the top and the denser cold water is already at the bottom, so neither rises nor sinks \quad 1', '1+1')],
    **figs(f_tank, 'bl', 'tr', [('P', 0.9, 1.6), ('Q', 3.0, 2.6), ('R', 5.4, 1.3), ('S', 3.0, 0.35)])))

Q.append(sq(2,
    r'晚上在沒有風的沙灘上生了一堆營火。',
    r'A campfire is lit on a calm beach at night.',
    [P(2, 3, r'圍着營火坐的人感到近地面有微風吹向營火。解釋原因。', r'People sitting around the fire feel a gentle breeze near the ground blowing towards it. Explain why.',
       r'營火上方的空氣受熱，密度變小而上升 \quad 1\\四周較冷、較密的空氣沿地面流入補充，所以有風吹向營火 \quad 1',
       r'Air above the fire is heated, becomes less dense and rises \quad 1\\Cooler, denser air from around flows in along the ground to replace it, giving a breeze towards the fire \quad 1', '1+1'),
     P(1, 2, r'為何營火的火星會向上飄？', r'Why do sparks from the fire float upwards?',
       r'火星被營火上方上升的熱空氣帶上 \quad 1', r'They are carried up by the hot air rising above the fire \quad 1', '1'),
     P(1, 2, r'站在營火旁邊的人主要以哪一種方式受熱？為何不是對流？', r'By which method is a person standing beside the fire mainly warmed? Why is it not convection?',
       r'輻射；熱空氣主要向上升，不會向旁邊流到人身上 \quad 1', r'Radiation; the hot air mainly rises and does not flow sideways to the person \quad 1', '1')]))


# =====================================================================
# 傳導 S（13）
# =====================================================================
T = 'cond'

P1, t1 = 150, 2 * 3600
E1 = P1 * t1
Q.append(s(1, 2, 3,
    r'冬天晚上，能量以 150 W 的速率經一塊窗玻璃傳導到室外。求 2 小時內經這塊玻璃散失的能量。',
    r'On a winter night, energy is conducted through a window pane to the outside at a rate of 150 W. Find the energy lost through the pane in 2 hours.',
    r'$E=Pt=(150)(2\times3600)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E1, 3),
    r'$E=Pt=(150)(2\times3600)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E1, 3)))

E2, t2 = 9000, 15
Q.append(s(1, 2, 3,
    r'在 15 s 內，有 9000 J 能量由電爐經一個鍋的鍋底傳導到鍋內的食物。求經鍋底傳導能量的平均速率。',
    r'In 15 s, 9000 J of energy is conducted from a hot plate through the base of a pan to the food inside. Find the average rate at which energy is conducted through the base.',
    r'$P=\dfrac{E}{t}=\dfrac{9000}{15}$ \quad 1M\\$=%s$ W \quad 1A' % sf(E2 / t2, 3),
    r'$P=\dfrac{E}{t}=\dfrac{9000}{15}$ \quad 1M\\$=%s$ W \quad 1A' % sf(E2 / t2, 3)))

P3, t3 = 40, 3 * 60
Q.append(s(1, 2, 3,
    r'一支 40 W 的電焊筆通電 3 分鐘。假設所有電能都轉為熱，並由筆咀傳導到焊接的電線，求傳到電線的能量。',
    r'A 40 W soldering iron is switched on for 3 minutes. Assuming all the electrical energy becomes heat and is conducted from the tip to the wire being soldered, find the energy transferred to the wire.',
    r'$E=Pt=(40)(3\times60)$ \quad 1M\\$=%s$ J \quad 1A' % sf(P3 * t3, 3),
    r'$E=Pt=(40)(3\times60)$ \quad 1M\\$=%s$ J \quad 1A' % sf(P3 * t3, 3)))

Lm, tm = 4.8, 6
Q.append(s(1, 2, 3,
    r'一條塗了蠟的銅棒一端插入沸水中，6 分鐘內蠟沿棒熔化了 4.8 cm。求蠟熔化的「前緣」沿棒移動的平均速率，以 cm min$^{-1}$ 為單位。',
    r'One end of a wax-coated copper rod is put into boiling water. In 6 minutes, the wax melts over a length of 4.8 cm along the rod. Find the average speed at which the melting edge of the wax moves along the rod, in cm min$^{-1}$.',
    r'平均速率 $=\dfrac{4.8}{6}$ \quad 1M\\$=%s$ cm min$^{-1}$ \quad 1A' % sf(Lm / tm, 2),
    r'Average speed $=\dfrac{4.8}{6}$ \quad 1M\\$=%s$ cm min$^{-1}$ \quad 1A' % sf(Lm / tm, 2)))

m5, d5 = 0.15, 6.0
e5 = 630  # J per °C
E5 = e5 * d5
P5 = E5 / (10 * 60)
Q.append(s(2, 3, 4,
    r'一條金屬棒的一端放在熱水中，另一端放入一杯冷水中，杯中的水每升高 1 °C 需吸收 630 J。10 分鐘內，杯中水溫上升了 6.0 °C。假設杯水沒有散失能量，求經金屬棒傳導能量的平均速率。',
    r'One end of a metal rod is in hot water and the other end is in a cup of cold water. The water in the cup needs 630 J for each 1 °C rise in temperature. In 10 minutes, the temperature of the water in the cup rises by 6.0 °C. Assuming no energy is lost from the cup, find the average rate of energy conducted through the rod.',
    r'$E=630\times6.0=%s$ J \quad 1M+1A\\$P=\dfrac{%s}{10\times60}=%s$ W \quad 1A' % (sf(E5, 3), sf(E5, 3), sf(P5, 3)),
    r'$E=630\times6.0=%s$ J \quad 1M+1A\\$P=\dfrac{%s}{10\times60}=%s$ W \quad 1A' % (sf(E5, 3), sf(E5, 3), sf(P5, 3))))

Pw, Pg, h6 = 1.2, 0.8, 5
Q.append(s(2, 2, 3,
    r'冬天，一個房間的能量以 1.2 kW 經牆壁及以 0.8 kW 經窗戶傳導到室外。若要保持室溫不變，暖爐的輸出功率要多大？暖爐 5 小時共要提供多少能量（以 J 為單位）？',
    r'In winter, energy is conducted out of a room at 1.2 kW through the walls and at 0.8 kW through the windows. What output power must a heater have to keep the room temperature constant? How much energy (in J) must the heater supply in 5 hours?',
    r'功率 $=1.2+0.8=%s$ kW \quad 1A\\$E=Pt=(%s\times10^{3})(5\times3600)=%s$ J \quad 1A' % (sf(Pw + Pg, 2), sf(Pw + Pg, 2), sci((Pw + Pg) * 1e3 * h6 * 3600, 2)),
    r'Power $=1.2+0.8=%s$ kW \quad 1A\\$E=Pt=(%s\times10^{3})(5\times3600)=%s$ J \quad 1A' % (sf(Pw + Pg, 2), sf(Pw + Pg, 2), sci((Pw + Pg) * 1e3 * h6 * 3600, 2))))

mA, T0, T1 = 0.50, 25.0, 19.0
e7 = 450  # J per °C
E7 = e7 * (T0 - T1)
Q.append(s(2, 2, 3,
    r'一塊冰放在一塊鋁塊上，鋁塊的溫度每下降 1 °C 會放出 450 J。冰熔化期間，鋁塊的溫度由 25.0 °C 下降至 19.0 °C。假設鋁塊散失的能量全部傳導到冰，求傳到冰的能量。',
    r'A piece of ice is placed on an aluminium block, which gives out 450 J for each 1 °C fall in its temperature. While the ice melts, the temperature of the block falls from 25.0 °C to 19.0 °C. Assuming all the energy lost by the block is conducted to the ice, find the energy transferred to the ice.',
    r'$E=450\times(25.0-19.0)$ \quad 1M\\$=%s$ J \quad 1A' % sf(E7, 3),
    r'$E=450\times(25.0-19.0)$ \quad 1M\\$=%s$ J \quad 1A' % sf(E7, 3)))

Pst, eff, mw, dT = 1500, 0.60, 1.0, 75
e8 = 4200  # J per °C for the water
t8 = e8 * dT / (Pst * eff)
Q.append(s(2, 3, 4,
    r'一個煲放在 1500 W 的電磁爐上，其中 60\% 的能量經煲底傳導到煲內的水，水每升高 1 °C 需吸收 4200 J。求把水溫提高 75 °C 所需的時間。',
    r'A pot is placed on a 1500 W induction cooker, and 60\% of the energy is conducted through the base of the pot to the water inside, which needs 4200 J for each 1 °C rise in temperature. Find the time needed to raise the water temperature by 75 °C.',
    r'水所需能量 $=4200\times75=%s$ J \quad 1M\\傳到水的功率 $=0.60\times1500=%s$ W \quad 1M\\$t=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sf(e8 * dT, 3), sf(Pst * eff, 3), sf(e8 * dT, 3), sf(Pst * eff, 3), sf(t8, 3)),
    r'Energy needed $=4200\times75=%s$ J \quad 1M\\Power reaching the water $=0.60\times1500=%s$ W \quad 1M\\$t=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sf(e8 * dT, 3), sf(Pst * eff, 3), sf(e8 * dT, 3), sf(Pst * eff, 3), sf(t8, 3))))

P9, m9, d9 = 2.5, 0.20, 5.0
e9 = 840  # J per °C
t9 = e9 * d9 / P9
Q.append(s(2, 2, 3,
    r'能量以 2.5 W 的速率經一條棒傳導到一杯水中，杯中的水每升高 1 °C 需吸收 840 J。忽略能量散失，求水溫上升 5.0 °C 所需的時間，以分鐘為單位。',
    r'Energy is conducted through a rod into a cup of water at a rate of 2.5 W. The water needs 840 J for each 1 °C rise in temperature. Neglecting energy losses, find the time, in minutes, for the water temperature to rise by 5.0 °C.',
    r'$E=840\times5.0=%s$ J；$t=\dfrac{E}{P}=\dfrac{%s}{2.5}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(e9 * d9, 3), sf(e9 * d9, 3), sf(t9, 3), sf(t9 / 60, 3)),
    r'$E=840\times5.0=%s$ J; $t=\dfrac{E}{P}=\dfrac{%s}{2.5}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(e9 * d9, 3), sf(e9 * d9, 3), sf(t9, 3), sf(t9 / 60, 3))))

Pb, Pa, h10 = 2.0, 0.5, 8
Es = (Pb - Pa) * h10
Q.append(s(2, 3, 4,
    r'在屋頂鋪上隔熱物料後，經屋頂傳導出去的能量由 2.0 kW 減至 0.5 kW。求每晚 8 小時可節省多少能量，分別以 kW h 及 J 為單位。',
    r'After insulation is laid in the roof, the rate of energy conducted out through the roof falls from 2.0 kW to 0.5 kW. Find the energy saved in an 8-hour night, in kW h and in J.',
    r'節省的功率 $=2.0-0.5=1.5$ kW \quad 1M\\$E=(1.5)(8)=%s$ kW h \quad 1A\\$=%s\times3.6\times10^{6}=%s$ J \quad 1A' % (sf(Es, 2), sf(Es, 2), sci(Es * 3.6e6, 2)),
    r'Power saved $=2.0-0.5=1.5$ kW \quad 1M\\$E=(1.5)(8)=%s$ kW h \quad 1A\\$=%s\times3.6\times10^{6}=%s$ J \quad 1A' % (sf(Es, 2), sf(Es, 2), sci(Es * 3.6e6, 2))))

dS, k = 3.0, 5
dC = dS * k
Q.append(s(3, 2, 3,
    r'大小相同的鋼棒和銅棒的一端放在同一缸熱水中，另一端各放入一杯相同質量的冷水。在相同條件下，經銅棒傳導能量的速率是經鋼棒的 5 倍。10 分鐘內鋼棒那杯水升溫 3.0 °C。假設兩者傳熱率保持不變，且杯水沒有散失能量，銅棒那杯水在同一時間內升溫多少？',
    r'A steel rod and a copper rod of the same size have one end in the same tank of hot water and the other end in a cup of cold water of the same mass. Under these conditions, energy is conducted through the copper rod 5 times as fast as through the steel rod. In 10 minutes, the water in the steel rod\'s cup rises by 3.0 °C. Assuming constant rates of energy transfer and no energy lost from the cups, by how much does the water in the copper rod\'s cup rise in the same time?',
    r'兩杯水相同，每升高 1 °C 所需能量相同；相同時間內銅棒傳入的能量是鋼棒的 5 倍，所以升溫也是 5 倍 \quad 1M\\$\Delta T_\text{銅}=5\times3.0=%s$ °C \quad 1A' % sf(dC, 2),
    r'The two cups of water are identical, so they need the same energy per 1 °C rise; in the same time the copper rod delivers 5 times as much energy, so the rise is 5 times as large \quad 1M\\$\Delta T_\text{copper}=5\times3.0=%s$ °C \quad 1A' % sf(dC, 2)))

Pc, ms, cs, dT12 = 65, 0.15, 900, 40
e12 = ms * cs  # J per °C (=135)
rate12 = Pc / e12
t12 = dT12 / rate12
Q.append(s(3, 3, 4,
    r'一塊電腦晶片產生熱的功率為 65 W，晶片上裝有一個鋁製散熱器，散熱器每升高 1 °C 需吸收 135 J。若風扇停止，且假設所有能量都傳導到散熱器而沒有散到空氣中，求散熱器溫度上升的速率（°C s$^{-1}$），以及溫度上升 40 °C 所需的時間。',
    r'A computer chip produces heat at 65 W and is fitted with an aluminium heat sink, which needs 135 J for each 1 °C rise in temperature. If the fan stops and all the energy is conducted to the heat sink with none lost to the air, find the rate of rise of temperature of the heat sink (in °C s$^{-1}$) and the time for its temperature to rise by 40 °C.',
    r'每秒升溫 $=\dfrac{65}{135}$ \quad 1M\\$=%s$ °C s$^{-1}$ \quad 1A\\$t=\dfrac{40}{%s}=%s$ s \quad 1A' % (sf(rate12, 3), sf(rate12, 3), sf(t12, 3)),
    r'Rise per second $=\dfrac{65}{135}$ \quad 1M\\$=%s$ °C s$^{-1}$ \quad 1A\\$t=\dfrac{40}{%s}=%s$ s \quad 1A' % (sf(rate12, 3), sf(rate12, 3), sf(t12, 3))))

Ps, h13, cost = 400, 10, 1.2
Pd = Ps / 3
sav = (Ps - Pd) / 1000 * h13
Q.append(s(3, 3, 4,
    r'冬天晚上，能量以 400 W 經一扇單層玻璃窗傳導到室外。換上雙層玻璃窗後，傳導率減至原來的 $\dfrac{1}{3}$。若每晚開暖爐 10 小時補償散失的能量，每度電（1 kW h）收費 1.2 元，求每晚可節省的電費。',
    r'On a winter night, energy is conducted out through a single-glazed window at 400 W. After it is replaced by a double-glazed window, the rate falls to $\dfrac{1}{3}$ of the original. If a heater runs for 10 hours each night to make up for the energy lost, and electricity costs 1.2 dollars per kW h, find the saving in electricity cost each night.',
    r'雙層窗傳導率 $=\dfrac{400}{3}=%s$ W；節省功率 $=400-%s=%s$ W \quad 1M\\節省能量 $=(%s)(10)=%s$ kW h \quad 1M\\節省電費 $=%s\times1.2=%s$ 元 \quad 1A' % (sf(Pd, 3), sf(Pd, 3), sf(Ps - Pd, 3), sf((Ps - Pd) / 1000, 3), sf(sav, 3), sf(sav, 3), sf(sav * cost, 2)),
    r'Rate with double glazing $=\dfrac{400}{3}=%s$ W; power saved $=400-%s=%s$ W \quad 1M\\Energy saved $=(%s)(10)=%s$ kW h \quad 1M\\Saving $=%s\times1.2=%s$ dollars \quad 1A' % (sf(Pd, 3), sf(Pd, 3), sf(Ps - Pd, 3), sf((Ps - Pd) / 1000, 3), sf(sav, 3), sf(sav, 3), sf(sav * cost, 2))))


# =====================================================================
# 對流 S（7）
# =====================================================================
T = 'convn'

m1, V1a, V1b = 2.4, 2.0, 2.2
Q.append(s(1, 2, 3,
    r'2.4 kg 空氣的體積是 2.0 m$^3$。受熱後（壓強不變）體積增至 2.2 m$^3$。求加熱前後空氣的密度。',
    r'2.4 kg of air has a volume of 2.0 m$^3$. After being heated (at constant pressure), its volume increases to 2.2 m$^3$. Find the density of the air before and after heating.',
    r'加熱前 $\rho=\dfrac{2.4}{2.0}=%s$ kg m$^{-3}$ \quad 1A\\加熱後 $\rho=\dfrac{2.4}{2.2}=%s$ kg m$^{-3}$ \quad 1A' % (sf(m1 / V1a, 2), sf(m1 / V1b, 3)),
    r'Before: $\rho=\dfrac{2.4}{2.0}=%s$ kg m$^{-3}$ \quad 1A\\After: $\rho=\dfrac{2.4}{2.2}=%s$ kg m$^{-3}$ \quad 1A' % (sf(m1 / V1a, 2), sf(m1 / V1b, 3))))

mt, dTt = 120, 25
et = 504e3  # J per °C
Et = et * dTt
Q.append(s(1, 2, 3,
    r'太陽能熱水器的儲水缸內的水靠對流在吸熱板與儲水缸之間循環。缸內的水每升高 1 °C 需吸收 504 kJ。一天內缸內水溫上升了 25 °C。求水吸收的能量。',
    r'The water in the storage tank of a solar water heater circulates between the collector panel and the tank by convection. The water in the tank needs 504 kJ for each 1 °C rise in temperature. In one day, its temperature rises by 25 °C. Find the energy absorbed by the water.',
    r'$E=(504\times10^{3})\times25$ \quad 1M\\$=%s$ J \quad 1A' % sci(Et, 3),
    r'$E=(504\times10^{3})\times25$ \quad 1M\\$=%s$ J \quad 1A' % sci(Et, 3)))

Pk, mk, Tk0, Tk1 = 2000, 1.5, 20, 100
ek = 6300  # J per °C
tk = ek * (Tk1 - Tk0) / Pk
Q.append(s(2, 2, 3,
    r'一個 2.0 kW 電熱水壺的發熱線圈裝在壺底，壺內的水靠對流受熱，水每升高 1 °C 需吸收 6300 J。求把水由 20 °C 加熱至 100 °C 所需的最短時間。',
    r'A 2.0 kW electric kettle has its heating element at the bottom; the water inside is heated by convection and needs 6300 J for each 1 °C rise in temperature. Find the minimum time needed to heat the water from 20 °C to 100 °C.',
    r'$E=6300\times(100-20)=%s$ J；$t=\dfrac{E}{P}=\dfrac{%s}{2000}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(ek * 80, 3), sf(ek * 80, 3), sf(tk, 3)),
    r'$E=6300\times(100-20)=%s$ J; $t=\dfrac{E}{P}=\dfrac{%s}{2000}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(ek * 80, 3), sf(ek * 80, 3), sf(tk, 3))))

Pa4, ma4 = 100, 60
ea = 252e3  # J per °C
dTa = Pa4 * 3600 / ea
Q.append(s(2, 2, 3,
    r'一支 100 W 的加熱器放在魚缸底部，對流令整缸水溫度平均，缸內的水每升高 1 °C 需吸收 252 kJ。忽略能量散失，求 1 小時內水溫上升多少。',
    r'A 100 W heater is placed at the bottom of a fish tank. Convection keeps the water temperature uniform, and the water needs 252 kJ for each 1 °C rise in temperature. Neglecting energy losses, find the rise in water temperature in 1 hour.',
    r'$E=Pt=(100)(3600)=%s$ J；升溫 $=\dfrac{%s}{252\times10^{3}}$ \quad 1M\\$=%s$ °C \quad 1A' % (sf(Pa4 * 3600, 3), sf(Pa4 * 3600, 3), sf(dTa, 3)),
    r'$E=Pt=(100)(3600)=%s$ J; rise $=\dfrac{%s}{252\times10^{3}}$ \quad 1M\\$=%s$ °C \quad 1A' % (sf(Pa4 * 3600, 3), sf(Pa4 * 3600, 3), sf(dTa, 3))))

V5, rc5, rh5 = 0.25, 1.20, 0.90
Q.append(s(2, 3, 4,
    r'一個孔明燈的紙罩容積為 0.25 m$^3$。燃料點燃後，罩內空氣的密度由 1.20 kg m$^{-3}$ 降至 0.90 kg m$^{-3}$。求加熱後罩內空氣的質量，以及有多少空氣被擠出紙罩。',
    r'The paper envelope of a sky lantern has a volume of 0.25 m$^3$. After the fuel is lit, the density of the air inside falls from 1.20 kg m$^{-3}$ to 0.90 kg m$^{-3}$. Find the mass of air inside after heating and the mass of air pushed out of the envelope.',
    r'加熱前 $m=(1.20)(0.25)=%s$ kg \quad 1M\\加熱後 $m=(0.90)(0.25)=%s$ kg \quad 1A\\被擠出 $=%s-%s=%s$ kg \quad 1A' % (sf(rc5 * V5, 2), sf(rh5 * V5, 3), sf(rc5 * V5, 2), sf(rh5 * V5, 3), sf((rc5 - rh5) * V5, 3)),
    r'Before: $m=(1.20)(0.25)=%s$ kg \quad 1M\\After: $m=(0.90)(0.25)=%s$ kg \quad 1A\\Pushed out $=%s-%s=%s$ kg \quad 1A' % (sf(rc5 * V5, 2), sf(rh5 * V5, 3), sf(rc5 * V5, 2), sf(rh5 * V5, 3), sf((rc5 - rh5) * V5, 3))))

Pac, mair, cair = 2600, 60, 1000
e6 = mair * cair  # J per °C (=60000)
dT6 = Pac * 60 / e6
Q.append(s(3, 3, 4,
    r'一部冷氣機以 2.6 kW 的速率從房間的空氣中移走能量，對流令房內空氣不斷流經冷氣機。房內空氣的溫度每下降 1 °C 需放出 60 kJ。若忽略由牆壁及窗戶進入房間的能量，求 1 分鐘內室溫下降多少。實際的下降會較大還是較小？',
    r'An air conditioner removes energy from the air in a room at 2.6 kW, and convection keeps the room air flowing past it. The room air gives out 60 kJ for each 1 °C fall in its temperature. Neglecting energy entering through the walls and windows, find the fall in room temperature in 1 minute. Would the actual fall be larger or smaller?',
    r'$E=Pt=(2600)(60)=%s$ J；下降 $=\dfrac{%s}{60\times10^{3}}$ \quad 1M\\$=%s$ °C \quad 1A\\實際較小，因為能量不斷經牆壁、窗戶及傢具進入空氣 \quad 1' % (sf(Pac * 60, 3), sf(Pac * 60, 3), sf(dT6, 2)),
    r'$E=Pt=(2600)(60)=%s$ J; fall $=\dfrac{%s}{60\times10^{3}}$ \quad 1M\\$=%s$ °C \quad 1A\\Smaller, because energy keeps entering the air through the walls, windows and from furniture \quad 1' % (sf(Pac * 60, 3), sf(Pac * 60, 3), sf(dT6, 2))))

Ph, fr, ma7, dT7 = 1500, 0.40, 75, 5.0
e7a = 75e3  # J per °C
t7 = e7a * dT7 / (Ph * fr)
Q.append(s(2, 3, 4,
    r'一部 1.5 kW 的暖爐放在房間地上，對流令房內空氣受熱，房內空氣每升高 1 °C 需吸收 75 kJ。若只有 40\% 的能量留在空氣中（其餘被牆壁及傢具吸收），求室溫上升 5.0 °C 所需的時間。',
    r'A 1.5 kW heater on the floor of a room heats the air in the room by convection; the room air needs 75 kJ for each 1 °C rise in temperature. If only 40\% of the energy stays in the air (the rest is absorbed by the walls and furniture), find the time needed for the room temperature to rise by 5.0 °C.',
    r'空氣所需能量 $=(75\times10^{3})\times5.0=%s$ J \quad 1M\\有效功率 $=0.40\times1500=%s$ W \quad 1M\\$t=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sci(e7a * dT7, 3), sf(Ph * fr, 3), sci(e7a * dT7, 3), sf(Ph * fr, 3), sf(t7, 3)),
    r'Energy needed by the air $=(75\times10^{3})\times5.0=%s$ J \quad 1M\\Useful power $=0.40\times1500=%s$ W \quad 1M\\$t=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sci(e7a * dT7, 3), sf(Ph * fr, 3), sci(e7a * dT7, 3), sf(Ph * fr, 3), sf(t7, 3))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    assert kinds == Counter({('cond', 'MC'): 25, ('cond', 'SQ'): 15, ('cond', 'S'): 13,
                             ('convn', 'MC'): 25, ('convn', 'SQ'): 15, ('convn', 'S'): 7}), kinds
    for q in Q:
        assert q['diff'] in (1, 2, 3)
        if q['kind'] == 'MC':
            assert q['answer'] in 'ABCD'
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8 and 2 <= len(q['parts']) <= 4, (q['zh'][:20], tot)
        if q['kind'] == 'S':
            assert q['marks'] in (2, 3)
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a
    # 數值
    assert sf(PX, 3) == '5.78' and sf(t8, 3) == '350' and sf(dTa, 3) == '1.43'


_selfcheck()
