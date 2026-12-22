# A4 新題 批次 A4-b7：物態改變的應用（app）、多段加熱計算（multi）、混合與物態改變（mix）
# 焦點：綜合題及難題：生活情境（燙傷、雪櫃）結合多步計算。
import math
import random
import re
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {
    'app': {'zh': '物態改變的應用', 'en': 'Applications of change of state'},
    'multi': {'zh': '多段加熱計算', 'en': 'Multi-stage heating'},
    'mix': {'zh': '混合與物態改變', 'en': 'Mixing with change of state'},
}
T = 'app'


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
    """科學記數（不含 $）。"""
    e = math.floor(math.log10(abs(x)))
    m = float(sf(x / 10 ** e, n))
    if m >= 10:
        e += 1
        m = float(sf(x / 10 ** e, n))
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def E(x, n=3):
    """數值（含 $ 或不含）：|x|>=1e4 用科學記數。"""
    if abs(x) >= 1e4 or abs(x) < 1e-3:
        return '$' + sci(x, n) + '$'
    return sf(x, n)


def M(x, n=3):
    """數學模式內用的數值（不含 $）。"""
    if abs(x) >= 1e4 or abs(x) < 1e-3:
        return sci(x, n)
    return sf(x, n)


def g(x):
    """刻度數字。"""
    if abs(x - round(x)) < 1e-9:
        return '%d' % round(x)
    return ('%.2f' % x).rstrip('0').rstrip('.')


CW, CI, CS, LF, LV, LVB = 4200, 2100, 2000, 3.34e5, 2.26e6, 2.4e6
GIV = {
    'cw': (r'水的比熱容量 $=4200$ J kg$^{-1}$ °C$^{-1}$', r'specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$'),
    'ci': (r'冰的比熱容量 $=2100$ J kg$^{-1}$ °C$^{-1}$', r'specific heat capacity of ice $=2100$ J kg$^{-1}$ °C$^{-1}$'),
    'cs': (r'蒸汽的比熱容量 $=2000$ J kg$^{-1}$ °C$^{-1}$', r'specific heat capacity of steam $=2000$ J kg$^{-1}$ °C$^{-1}$'),
    'lf': (r'冰的熔解比潛熱 $=3.34\times10^{5}$ J kg$^{-1}$', r'specific latent heat of fusion of ice $=3.34\times10^{5}$ J kg$^{-1}$'),
    'lv': (r'水在 100 °C 時的汽化比潛熱 $=2.26\times10^{6}$ J kg$^{-1}$', r'specific latent heat of vaporization of water at 100 °C $=2.26\times10^{6}$ J kg$^{-1}$'),
    'lvb': (r'水在室溫或體溫下的汽化比潛熱 $=2.4\times10^{6}$ J kg$^{-1}$', r'specific latent heat of vaporization of water at room or body temperature $=2.4\times10^{6}$ J kg$^{-1}$'),
}


def GZ(keys):
    return r'\\已知：' + '；'.join(GIV[k][0] for k in keys.split()) + '。'


def GE(keys):
    return r'\\Given: ' + '; '.join(GIV[k][1] for k in keys.split()) + '.'


NL_Z = '假設沒有熱散失到周圍，容器吸收的熱可忽略。'
NL_E = ' Assume no heat is lost to the surroundings and the heat absorbed by the container is negligible.'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
ARW = r'-{Stealth[length=1.8mm]}'


def flow(x1, y1, x2, y2, w='1.1pt'):
    """管道一段，箭咀在中間（表示流向）。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[line width=%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (w, x1, y1, mx, my) +
            r'\draw[line width=%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (w, mx, my, x2, y2))


def wavy_up(x, y, h=0.6):
    return (r'\draw[%s,decorate,decoration={snake,amplitude=0.6mm,segment length=2.2mm,post length=1.5mm}] (%.3f,%.3f) -- (%.3f,%.3f);'
            % (ARW, x, y, x, y + h))


def fig_fridge(L, letters=True):
    """雪櫃側視示意圖：冷凍格內的冷凍管 X、背面的散熱管 Y、壓縮機。箭咀表示致冷劑流向。"""
    t = {'zh': ('冷凍格', '冷藏格', '壓縮機', '雪櫃背面（外面）', '致冷劑流向'),
         'en': ('freezer', 'fridge compartment', 'compressor', 'back (outside)', 'flow of refrigerant')}[L]
    b = PIC
    b += r'\draw[thick] (0,0) rectangle (3.0,5.0); \draw[thick] (0,3.6) -- (3.0,3.6);'
    b += r'\node[font=\footnotesize] at (1.5,5.25) {%s};' % t[0]
    b += r'\node at (1.5,1.9) {%s};' % t[1]
    # 冷凍管（蛇形）
    ys = [4.75, 4.45, 4.15, 3.85]
    b += flow(3.0, 4.75, 2.6, 4.75)
    pts = []
    for i, y in enumerate(ys):
        xa, xb = (2.6, 0.4) if i % 2 == 0 else (0.4, 2.6)
        pts.append((xa, y)); pts.append((xb, y))
    b += r'\draw[line width=1.1pt,rounded corners=1.5mm] %s;' % ' -- '.join('(%.2f,%.2f)' % p for p in pts)
    b += r'\draw[line width=1.1pt,-{Stealth[length=2.2mm]}] (2.6,4.45) -- (1.5,4.45);'
    b += flow(2.6, 3.85, 3.15, 3.85)
    # 往壓縮機
    b += flow(3.15, 3.85, 3.15, 0.4)
    b += r'\draw[line width=1.1pt] (3.15,0.4) -- (3.3,0.4);'
    b += r'\draw[thick,fill=gray!30] (3.3,0.1) rectangle (4.1,0.75);'
    # 散熱管（背面，蛇形向上）
    b += flow(3.7, 0.75, 3.7, 1.05)
    cp = [(3.7, 1.05)]
    yy = 1.05
    k = 0
    while yy < 4.3:
        xa = 3.45 if k % 2 == 0 else 3.95
        cp.append((xa, yy)); yy += 0.36; cp.append((xa, yy)); k += 1
    cp.append((3.7, yy)); cp.append((3.7, 4.75))
    b += r'\draw[line width=1.1pt] %s;' % ' -- '.join('(%.2f,%.2f)' % p for p in cp)
    b += flow(3.7, 4.75, 3.0, 4.75)
    b += r'\draw[densely dashed,gray] (3.05,-0.25) -- (3.05,5.4);'
    b += r'\node[below,font=\footnotesize] at (3.75,0.05) {%s};' % t[2]
    b += r'\node[above right,font=\footnotesize] at (3.2,5.0) {%s};' % t[3]
    if letters:
        b += r'\draw (1.5,3.85) -- (1.5,3.2); \node[below] at (1.5,3.2) {X};'
        b += r'\node[right] at (4.05,2.6) {Y};'
    return b + END


def cup(x0, x1, y0, y1, wl, fill='gray!15'):
    """聚苯乙烯杯（梯形），wl 為水面高度。"""
    k = 0.12
    b = r'\fill[%s] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (
        fill, x0 + k, y0, x1 - k, y0, x1 - k + (wl - y0) / (y1 - y0) * k * 2, wl, x0 + k - (wl - y0) / (y1 - y0) * k * 2, wl)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (
        x0 - k, y1, x0 + k, y0, x1 - k, y0, x1 + k, y1)
    b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x0 + k - (wl - y0) / (y1 - y0) * k * 2, wl, x1 - k + (wl - y0) / (y1 - y0) * k * 2, wl)
    return b


def ice(x, y, s=0.32, a=12):
    return r'\draw[fill=white,rotate around={%d:(%.3f,%.3f)}] (%.3f,%.3f) rectangle ++(%.3f,%.3f);' % (a, x, y, x - s / 2, y - s / 2, s, s)


def fig_cup(L, kind='ice', labs=None):
    """kind：'ice' 冰塊浮在飲品上；'heater' 冰水混合物加電熱器；'metal' 金屬塊放入碎冰。"""
    t = {'zh': {'cup': '聚苯乙烯杯', 'ice': '冰塊', 'heater': '浸沒式電熱器', 'crushed': '碎冰及水', 'metal': '金屬塊',
                'th': '溫度計', 'ps': '接電源'},
         'en': {'cup': 'polystyrene cup', 'ice': 'ice cubes', 'heater': 'immersion heater', 'crushed': 'crushed ice and water',
                'metal': 'metal block', 'th': 'thermometer', 'ps': 'to power supply'}}[L]
    b = PIC
    b += cup(0, 2.6, 0, 2.6, 2.0)
    if kind == 'ice':
        for (x, y, a) in [(0.55, 1.95, 10), (1.05, 1.98, -15), (1.95, 1.95, 20)]:
            b += ice(x, y, 0.34, a)
        b += thermometer(1.5, 0.35, length=3.0, level=0.45)
        b += r'\draw (1.95,2.1) -- (3.1,2.6) node[right] {%s};' % t['ice']
        b += r'\draw (1.58,3.0) -- (3.1,3.2) node[right] {%s};' % t['th']
        b += r'\draw (2.45,1.0) -- (3.1,1.0) node[right] {%s};' % (labs or t['cup'])
    elif kind == 'heater':
        for (x, y, a) in [(0.45, 0.4, 10), (0.85, 0.75, -20), (0.5, 1.2, 30), (2.25, 0.4, 5), (2.25, 0.95, -10),
                          (0.9, 1.7, 15), (2.22, 1.62, 25), (0.45, 1.75, -5)]:
            b += ice(x, y, 0.28, a)
        b += r'\draw[line width=1.2pt] (1.25,3.2) -- (1.25,0.6) -- (1.45,0.6) -- (1.45,3.2);'
        b += r'\draw (1.3,3.2) .. controls (1.3,3.6) and (0.6,3.6) .. (0.3,3.5);'
        b += r'\node[left,font=\footnotesize] at (0.3,3.5) {%s};' % t['ps']
        b += thermometer(1.85, 1.15, length=2.6, level=0.12)
        b += r'\draw (1.45,2.5) -- (3.1,2.9) node[right] {%s};' % t['heater']
        b += r'\draw (2.3,1.3) -- (3.1,1.6) node[right] {%s};' % t['crushed']
        b += r'\draw (2.45,0.5) -- (3.1,0.5) node[right] {%s};' % (labs or t['cup'])
    else:
        for (x, y, a) in [(0.4, 0.35, 10), (0.75, 0.7, -20), (0.4, 1.1, 30), (2.1, 0.4, 5), (2.2, 0.9, -10),
                          (0.45, 1.6, 15), (2.15, 1.5, 25), (0.85, 1.25, -5), (1.75, 1.25, 12)]:
            b += ice(x, y, 0.28, a)
        b += r'\draw[thick,fill=gray!55] (1.0,0.05) rectangle (1.65,0.75);'
        b += thermometer(1.32, 1.05, length=2.6, level=0.12)
        b += r'\draw (1.6,0.4) -- (3.1,0.25) node[right] {%s};' % t['metal']
        b += r'\draw (2.3,1.6) -- (3.1,1.8) node[right] {%s};' % t['crushed']
        b += r'\draw (2.5,2.45) -- (3.1,2.6) node[right] {%s};' % (labs or t['cup'])
    return b + END


def fig_steam(L):
    """蒸汽由導管通入燒杯的水中，燒杯內有溫度計。"""
    t = {'zh': ('蒸汽發生器', '100 °C 蒸汽', '水', '電子秤'), 'en': ('steam generator', 'steam at 100 °C', 'water', 'electronic balance')}[L]
    b = PIC
    b += r'\draw[thick,fill=gray!8] (0,0) rectangle (1.6,1.45); \node[align=center,font=\footnotesize] at (0.8,0.72) {%s};' % t[0].replace('蒸汽發生器', '蒸汽\\\\發生器').replace('steam generator', 'steam\\\\generator')
    b += r'\draw[line width=1.6pt] (1.6,1.3) -- (3.6,1.3) -- (3.6,0.35);'
    b += r'\draw[line width=0.6pt,white] (1.6,1.3) -- (3.6,1.3) -- (3.6,0.35);'
    b += r'\draw[%s] (1.9,1.5) -- (2.6,1.5); \node[above] at (2.25,1.55) {%s};' % (ARW, t[1])
    b += r'\draw[thick] (2.9,1.15) -- (2.9,-0.45) -- (4.7,-0.45) -- (4.7,1.15);'
    b += r'\fill[gray!15] (2.93,-0.42) rectangle (4.67,0.95); \draw (2.93,0.95) -- (4.67,0.95);'
    for (x, y, r) in [(3.6, 0.45, 0.07), (3.5, 0.62, 0.05), (3.68, 0.78, 0.06)]:
        b += r'\draw[fill=white] (%.2f,%.2f) circle (%.2f);' % (x, y, r)
    b += thermometer(4.25, -0.15, length=2.5, level=0.35)
    b += r'\draw (4.6,0.3) -- (5.2,0.3) node[right] {%s};' % t[2]
    b += r'\draw[thick] (2.6,-0.45) rectangle (5.0,-0.85); \node[font=\footnotesize] at (3.8,-0.65) {%s};' % t[3]
    return b + END


def fig_coolbox(L):
    """保冷箱：上層冰袋，下層罐裝飲品。"""
    t = {'zh': ('冰袋（0 °C 的冰）', '罐裝飲品', '保冷箱'), 'en': ('ice pack (ice at 0 °C)', 'canned drinks', 'cool box')}[L]
    b = PIC
    b += r'\draw[thick] (0,0) rectangle (3.4,2.2); \draw[thick] (-0.1,2.2) rectangle (3.5,2.45);'
    b += r'\draw[thick,fill=gray!8] (0.15,0.1) rectangle (3.25,2.1);'
    b += r'\draw[fill=gray!25,rounded corners=2pt] (0.3,1.55) rectangle (3.1,1.95);'
    for x in (0.45, 1.25, 2.05):
        b += r'\draw[fill=white,rounded corners=2pt] (%.2f,0.15) rectangle (%.2f,1.4);' % (x, x + 0.7)
        b += r'\draw (%.2f,1.3) -- (%.2f,1.3);' % (x + 0.05, x + 0.65)
    b += r'\draw (2.9,1.75) -- (3.9,2.1) node[right] {%s};' % t[0]
    b += r'\draw (2.6,0.8) -- (3.9,0.8) node[right] {%s};' % t[1]
    b += r'\node[below] at (1.7,0) {%s};' % t[2]
    return b + END


def curve(L, pts, x1, dx, y0, y1, dy, c=0.45, xt=1, yt=1, labs=(), xunit='min', xl=None, dash=(), dashlab=()):
    """溫度–時間（或能量）線圖（正方形方格）。"""
    nx, ny = round(x1 / dx), round((y1 - y0) / dy)
    W, H = nx * c, ny * c
    X = lambda v: v / dx * c
    Y = lambda v: (v - y0) / dy * c
    if xl is None:
        xl = (r'時間 $t$ / %s' if L == 'zh' else r'$t$ / %s') % xunit
    yl = r'溫度 $\theta$ / °C' if L == 'zh' else r'$\theta$ / °C'
    b = PIC
    b += r'\draw[gray!45,line width=0.3pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (c, W, H)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.35, xl)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.35, yl)
    if y0 < 0:
        b += r'\draw[thick] (0,%.3f) -- (%.3f,%.3f);' % (Y(0), W, Y(0))
    for i in range(0, nx + 1, xt):
        b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below,inner sep=2pt] {\footnotesize %s};' % (i * c, g(i * dx))
    for j in range(0, ny + 1, yt):
        v = y0 + j * dy
        b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left,inner sep=2pt] {\footnotesize %s};' % (j * c, ('$-%s$' % g(-v)) if v < 0 else g(v))
    b += r'\draw[line width=1.1pt] %s;' % ' -- '.join('(%.3f,%.3f)' % (X(p), Y(q)) for p, q in pts)
    for xv, yv in dash:
        b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(xv), Y(y0), X(xv), Y(yv))
    for xv, yv, tx, anc in labs:
        b += r'\fill (%.3f,%.3f) circle (1.4pt); \node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X(xv), Y(yv), anc, X(xv), Y(yv), tx)
    return b + END


def sketch(L, pts, ylabels=(), letters=(), xlab=None, W=6.0, H=3.4, ymin=None, ymax=None, xmax=None, xticks=()):
    """不按比例的略圖：pts 為 (t, θ)；ylabels：[(θ, 文字)] 在 y 軸標示並畫虛線；letters：[(t, θ, 字, anchor)]。"""
    xmax = xmax or max(p[0] for p in pts) * 1.08
    ymin = min(p[1] for p in pts) if ymin is None else ymin
    ymax = max(p[1] for p in pts) if ymax is None else ymax
    X = lambda v: v / xmax * W
    if ymin < 0:
        neg = max(-ymin / (ymax - ymin) * H, 0.9)
        Y = lambda v: neg + v / ymax * (H - neg) if v >= 0 else neg * (1 - v / ymin)
    else:
        Y = lambda v: (v - ymin) / (ymax - ymin) * H
    xl = xlab or (r'時間 $t$' if L == 'zh' else r'time $t$')
    yl = r'溫度 $\theta$ / °C' if L == 'zh' else r'temperature $\theta$ / °C'
    y0 = Y(0) if ymin < 0 else 0
    b = PIC
    b += r'\draw[-{Stealth[length=2mm]}] (0,%.3f) -- (%.3f,%.3f) node[right] {%s};' % (y0, W + 0.4, y0, xl)
    b += r'\draw[-{Stealth[length=2mm]}] (0,%.3f) -- (0,%.3f) node[above] {%s};' % (min(0, Y(ymin)), H + 0.5, yl)
    b += r'\node[below left,inner sep=2pt] at (0,%.3f) {0};' % y0 if ymin >= 0 else ''
    for v, tx in ylabels:
        if abs(v) > 1e-9 or ymin < 0:
            b += r'\node[left,inner sep=2pt] at (0,%.3f) {\footnotesize %s};' % (Y(v), tx)
            b += r'\draw (0,%.3f) -- ++(-0.08,0);' % Y(v)
    for v, tx in xticks:
        b += r'\draw[dashed,gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(v[0]), y0, X(v[0]), Y(v[1]))
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {\footnotesize %s};' % ('above left' if abs(v[1]) < 1e-9 else 'below', X(v[0]), y0, tx)
    b += r'\draw[line width=1.1pt] %s;' % ' -- '.join('(%.3f,%.3f)' % (X(p), Y(q)) for p, q in pts)
    for xv, yv, tx, anc in letters:
        b += r'\fill (%.3f,%.3f) circle (1.4pt); \node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X(xv), Y(yv), anc, X(xv), Y(yv), tx)
    return b + END


def table(rows, widths, rh=0.62):
    """rows：[[格1, 格2, ...], ...]，第一列為標題列。"""
    xs = [0]
    for w in widths:
        xs.append(xs[-1] + w)
    W, H = xs[-1], rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-rh, W, -rh)
    for r_ in range(2, len(rows)):
        b += r'\draw[gray] (0,%.2f) -- (%.2f,%.2f);' % (-r_ * rh, W, -r_ * rh)
    for x in xs[1:-1]:
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r_, row in enumerate(rows):
        y = -(r_ + 0.5) * rh
        for c, v in enumerate(row):
            b += r'\node at (%.2f,%.2f) {%s};' % ((xs[c] + xs[c + 1]) / 2, y, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tabs(rz, re_, widths, rh=0.62):
    return {'fig_zh': table(rz, widths, rh), 'fig_en': table(re_, widths, rh)}


# ---------------- 題目 helper ----------------
_LET = list('ABCD' * 12 + 'CD')
random.Random(432).shuffle(_LET)
_LI = [0]
CHECK = []


def _next_letter():
    l = _LET[_LI[0] % len(_LET)]
    _LI[0] += 1
    return l


def mc(diff, zh, en, cor, wrongs, ez, ee, **kw):
    """cor：正確選項（字串或 (中, 英)）；wrongs：[(選項, 中文成因, 英文成因)]×3；成因可留空。答案字母自動分配。"""
    letter = _next_letter()
    pos = 'ABCD'.index(letter)
    opts = [w[0] for w in wrongs]
    opts.insert(pos, cor)
    reasons = [(w[1], w[2]) for w in wrongs]
    reasons.insert(pos, None)
    assert len(opts) == 4
    rz = [('%s：%s' % ('ABCD'[i], r[0])) for i, r in enumerate(reasons) if r and r[0]]
    re_ = [('%s: %s' % ('ABCD'[i], r[1])) for i, r in enumerate(reasons) if r and r[1]]
    why_zh = ez + (('\\\\' + '；'.join(rz) + '。') if rz else '')
    why_en = ee + (('\\\\' + '; '.join(re_) + '.') if re_ else '')
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        CHECK.append((d['opts_zh'], cor[0] if isinstance(cor, tuple) else cor, letter))
        CHECK.append((d['opts_en'], cor[1] if isinstance(cor, tuple) else cor, letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, cor, letter))
    d.update(kw)
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def W(o, z='', e=''):
    return (o, z, e)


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


def J(x, n=3):
    """能量／數值，數學模式內。"""
    return M(x, n)


def near(a, b, tol=1e-6):
    assert abs(a - b) <= tol * max(1, abs(b)), (a, b)


Q = []

# =====================================================================
# 物態改變的應用（app）：MC 17、SQ 10、S 7
# =====================================================================
T = 'app'

# ---- MC1 易：雪櫃冷凍管 X ----
Q.append(mc(1,
    r'下圖是雪櫃的示意圖，箭咀表示致冷劑在管道內的流向。致冷劑流經冷凍格內的管道 X 時，發生甚麼物態改變？它從冷凍格吸收還是放出能量？',
    r'The figure shows a refrigerator. The arrows show the direction of flow of the refrigerant in the pipes. When the refrigerant flows through pipe X inside the freezer, what change of state takes place, and does it absorb energy from or release energy to the freezer?',
    ('由液態變成氣態（汽化）；吸收能量', 'liquid to gas (vaporization); absorbs energy'),
    [W(('由氣態變成液態（凝結）；吸收能量', 'gas to liquid (condensation); absorbs energy'), '凝結時放出潛熱，不會吸收能量', 'condensation releases latent heat, it does not absorb energy'),
     W(('由液態變成氣態（汽化）；放出能量', 'liquid to gas (vaporization); releases energy'), '汽化需要吸收潛熱', 'vaporization needs to absorb latent heat'),
     W(('由氣態變成液態（凝結）；放出能量', 'gas to liquid (condensation); releases energy'), '這是雪櫃背面管道 Y 內發生的情況', 'this is what happens in pipe Y at the back')],
    r'致冷劑在冷凍格內的管道中汽化，汽化需要潛熱，這些能量從冷凍格（管道周圍的空氣和食物）吸收，所以冷凍格變冷。',
    r'The refrigerant vaporizes in the pipe inside the freezer. Vaporization requires latent heat, which is absorbed from the freezer (the air and food around the pipe), so the freezer becomes cold.',
    **figs(fig_fridge)))

# ---- MC2 易：背面管道 Y 溫暖 ----
Q.append(mc(1,
    r'下圖是雪櫃的示意圖，箭咀表示致冷劑在管道內的流向。用手觸摸雪櫃背面的管道 Y，感到溫暖。下列哪一項是主要原因？',
    r'The figure shows a refrigerator. The arrows show the direction of flow of the refrigerant in the pipes. Pipe Y at the back of the refrigerator feels warm when touched. Which of the following is the main reason?',
    ('致冷劑在 Y 內凝結成液體，放出潛熱', 'The refrigerant condenses into a liquid in Y and releases latent heat.'),
    [W(('致冷劑在 Y 內汽化，放出潛熱', 'The refrigerant vaporizes in Y and releases latent heat.'), '汽化吸收潛熱，不會放出潛熱', 'vaporization absorbs latent heat instead of releasing it'),
     W(('冷凍格內的熱空氣經 Y 排出雪櫃', 'Hot air from the freezer is expelled through Y.'), '管道內流動的是致冷劑，不是冷凍格的空氣', 'the pipe carries refrigerant, not air from the freezer'),
     W(('致冷劑在 Y 內熔解，放出潛熱', 'The refrigerant melts in Y and releases latent heat.'), '致冷劑在管道內是在液態與氣態之間改變；而且熔解是吸收潛熱', 'the refrigerant changes between liquid and gas; besides, melting absorbs latent heat')],
    r'壓縮機把氣態致冷劑壓縮後送到背面的管道 Y，致冷劑在 Y 內凝結成液體，放出潛熱，所以 Y 是溫暖的；這些熱散到房間的空氣中。',
    r'The compressor compresses the refrigerant vapour and sends it to pipe Y at the back. The refrigerant condenses into a liquid in Y and releases latent heat, so Y is warm. The heat is given out to the air in the room.',
    **figs(fig_fridge)))

# ---- MC3 易：壓力鍋 ----
Q.append(mc(1,
    r'登山人士在高山上用普通煲煮麪，煲內的水在約 88 °C 便沸騰。與在海平面煮麪相比，下列哪一項正確？',
    r'A hiker cooks noodles in an ordinary pot high up on a mountain, where the water in the pot boils at about 88 °C. Compared with cooking at sea level, which of the following is correct?',
    ('沸騰的水溫度只有約 88 °C，麪吸收熱較慢，需時較長才煮熟', 'The boiling water is only at about 88 °C, so the noodles absorb heat more slowly and take longer to cook.'),
    [W(('水較早沸騰，所以麪較快煮熟', 'The water boils sooner, so the noodles cook faster.'), '水雖然較早沸騰，但之後溫度不能再上升，水溫較低，麪反而較慢煮熟', 'the water boils sooner, but its temperature cannot rise further; the water is cooler, so the noodles cook more slowly'),
     W(('高山上的氣壓較高，所以水的沸點較低', 'The atmospheric pressure is higher on the mountain, so the boiling point is lower.'), '高山上的氣壓較低，氣壓較低時沸點才降低', 'the pressure is lower on the mountain, and it is a lower pressure that lowers the boiling point'),
     W(('水在 88 °C 沸騰時不需吸收汽化潛熱', 'The water boiling at 88 °C does not need to absorb latent heat of vaporization.'), '水在任何溫度沸騰都要吸收汽化潛熱', 'water boiling at any temperature must absorb latent heat of vaporization')],
    r'高山上氣壓較低，水的沸點低於 100 °C。水沸騰後溫度保持約 88 °C，不能再上升（供給的能量用作汽化潛熱）。食物在較低溫度的水中吸收熱較慢，所以要較長時間才煮熟。',
    r'The atmospheric pressure is lower on a high mountain, so the boiling point of water is below 100 °C. Once boiling, the water stays at about 88 °C and cannot get hotter (the energy supplied becomes latent heat of vaporization). The food absorbs heat more slowly in the cooler water, so it takes longer to cook.'))

# ---- MC4 易：疫苗運送箱判斷題 ----
Q.append(mc(1,
    r'疫苗運送箱內放有一些 0 °C 的冰袋，令疫苗保持低溫。下列哪些敘述是正確的？\\(1) 冰熔化時從箱內吸收能量，但溫度保持在 0 °C。\\(2) 若改用同質量、0 °C 的冷水袋，箱內的溫度會較快上升。\\(3) 冰全部熔化之前，冰袋的溫度會逐漸上升。',
    r'Some ice packs at 0 °C are put in a vaccine carrier to keep the vaccines cold. Which of the following statements are correct?\\(1) When the ice melts, it absorbs energy from inside the box while its temperature stays at 0 °C.\\(2) If cold-water packs of the same mass at 0 °C are used instead, the temperature inside the box rises faster.\\(3) Before all the ice has melted, the temperature of the ice packs rises gradually.',
    st('12'),
    [W(st('1'), '', ''), W(st('13'), '', ''), W(st('123'), '', '')],
    r'(1) 正確：熔解時吸收潛熱，溫度不變。(2) 正確：冷水袋沒有潛熱可吸收，吸熱後溫度立即上升。(3) 錯誤：冰與冰熔成的水並存時，溫度保持 0 °C，冰全部熔化後溫度才上升。',
    r'(1) Correct: melting absorbs latent heat at constant temperature. (2) Correct: cold-water packs have no latent heat to absorb, so their temperature rises as soon as they absorb heat. (3) Wrong: while ice and water coexist, the temperature stays at 0 °C; it rises only after all the ice has melted.'))

# ---- MC5 易：蒸汽熨斗 ----
m = 0.012
E1 = m * LV
Q.append(mc(1,
    r'蒸汽熨斗噴出 12 g、100 °C 的蒸汽。蒸汽在衣服上凝結成 100 °C 的水。蒸汽放出多少能量？' + GZ('cw lf lv'),
    r'A steam iron gives out 12 g of steam at 100 °C. The steam condenses on the clothes into water at 100 °C. How much energy is released by the steam?' + GE('cw lf lv'),
    r'$%s$ J' % sci(E1),
    [W(r'$%s$ J' % sci(12 * LV), '沒有把 12 g 換成 0.012 kg', '12 g not converted to 0.012 kg'),
     W(r'$%s$ J' % sci(m * LF), '誤用了冰的熔解比潛熱', 'the specific latent heat of fusion was used'),
     W(r'$%s$ J' % sci(m * LV + m * CW * 100), '多加了水降溫 100 °C 的能量；凝結成的水仍是 100 °C', 'energy for cooling the water by 100 °C was added, but the water stays at 100 °C')],
    r'$E=ml_v=0.012\times(2.26\times10^{6})=%s$ J。' % sci(E1),
    r'$E=ml_v=0.012\times(2.26\times10^{6})=%s$ J.' % sci(E1)))
near(E1, 27120)

# ---- MC6 中：蒸汽燙傷 ----
m, Ts = 0.0015, 36
E1 = m * LV
E2 = m * CW * (100 - Ts)
Q.append(mc(2,
    r'揭開火鍋的鍋蓋時，1.5 g、100 °C 的蒸汽落在手背上，凝結成水，再冷卻至皮膚溫度 36 °C。蒸汽及凝結成的水共放出多少能量給手？' + GZ('cw lv'),
    r'When the lid of a hot pot is lifted, 1.5 g of steam at 100 °C lands on the back of a hand. It condenses into water, which then cools to the skin temperature of 36 °C. How much energy in total is given to the hand by the steam and the condensed water?' + GE('cw lv'),
    r'$%s$ J' % sci(E1 + E2),
    [W(r'$%s$ J' % sci(E1), '只計凝結，漏了水由 100 °C 冷卻至 36 °C', 'only condensation counted; cooling of the water from 100 °C to 36 °C omitted'),
     W(r'$%s$ J' % sci(E1 + m * CW * 100), '把溫度改變當作 100 °C', 'the temperature change taken as 100 °C'),
     W(r'%s J' % sf(E2), '只計水的冷卻，漏了凝結放出的潛熱', 'only the cooling of water counted; latent heat omitted')],
    r'凝結：$ml_v=0.0015(2.26\times10^{6})=%s$ J；冷卻：$mc\Delta T=0.0015(4200)(100-36)=%s$ J；共 $%s$ J。' % (sf(E1), sf(E2), sci(E1 + E2)),
    r'Condensation: $ml_v=0.0015(2.26\times10^{6})=%s$ J; cooling: $mc\Delta T=0.0015(4200)(100-36)=%s$ J; total $%s$ J.' % (sf(E1), sf(E2), sci(E1 + E2))))

# ---- MC7 中：單車手出汗 ----
Pw = 800
mm = Pw * 3600 / LVB
Q.append(mc(2,
    r'一名單車手踏單車時，身體每秒額外產生 800 J 的熱。若這些熱全部靠汗水從皮膚蒸發帶走，一小時內要蒸發多少汗水？' + GZ('lvb'),
    r'While cycling, the body of a cyclist produces an extra 800 J of heat every second. If all this heat is removed by the evaporation of sweat from the skin, what mass of sweat must evaporate in one hour?' + GE('lvb'),
    '%s kg' % sf(mm),
    [W('%s kg' % sf(Pw * 60 / LVB), '只計算了一分鐘', 'only one minute was considered'),
     W('%s kg' % sf(Pw * 3600 / LV), '誤用水在 100 °C 時的汽化比潛熱', 'the latent heat at 100 °C was used'),
     W(r'$%s$ kg' % sci(Pw / LVB), '沒有乘以時間（只計一秒）', 'not multiplied by the time (one second only)')],
    r'一小時內的熱 $E=Pt=800\times3600=%s$ J；$m=\dfrac{E}{l_v}=\dfrac{%s}{2.4\times10^{6}}=%s$ kg。' % (sci(Pw * 3600), sci(Pw * 3600), sf(mm)),
    r'Heat in one hour $E=Pt=800\times3600=%s$ J; $m=\dfrac{E}{l_v}=\dfrac{%s}{2.4\times10^{6}}=%s$ kg.' % (sci(Pw * 3600), sci(Pw * 3600), sf(mm))))
near(mm, 1.2)

# ---- MC8 難：雪櫃致冷劑汽化速率 → 結冰時間 ----
rate, lr = 1.2e-3, 2.0e5
Pc = rate * lr
Pu = 0.5 * Pc
mw, Tw = 0.50, 15
Ew = mw * (CW * Tw + LF)
t1 = Ew / Pu / 60
Q.append(mc(3,
    r'雪櫃的致冷劑在冷凍格內的管道中以每秒 1.2 g 的速率汽化，致冷劑的汽化比潛熱是 $2.0\times10^{5}$ J kg$^{-1}$。冷凍格內有一盤 0.50 kg、15 °C 的水，致冷劑吸收的能量中有 50\%% 取自這盤水。水全部變成 0 °C 的冰需時多久？' % () + GZ('cw lf'),
    r'In a refrigerator, the refrigerant vaporizes in the pipes inside the freezer at a rate of 1.2 g per second. The specific latent heat of vaporization of the refrigerant is $2.0\times10^{5}$ J kg$^{-1}$. A tray of 0.50 kg of water at 15 °C is in the freezer, and 50\%% of the energy absorbed by the refrigerant comes from this water. How long does it take for all the water to become ice at 0 °C?' % () + GE('cw lf'),
    '%s min' % sf(t1),
    [W('%s min' % sf(Ew / Pc / 60), '沒有考慮只有 50\\% 能量取自水', 'the 50\\% fraction was ignored'),
     W('%s min' % sf(mw * LF / Pu / 60), '漏了水由 15 °C 降至 0 °C 的一段', 'the cooling of water from 15 °C to 0 °C was omitted'),
     W('%s min' % sf(mw * LF / Pc / 60), '漏了降溫一段，又沒有考慮 50\\%', 'cooling stage omitted and the 50\\% fraction ignored')],
    r'致冷劑吸熱速率 $=(1.2\times10^{-3})(2.0\times10^{5})=%s$ W，取自水的速率 $=%s$ W。$E=0.50[4200(15)+3.34\times10^{5}]=%s$ J；$t=\dfrac{%s}{%s}=%s$ s $=%s$ min。' % (sf(Pc), sf(Pu), sci(Ew), sci(Ew), sf(Pu), sf(Ew / Pu), sf(t1)),
    r'Rate of heat absorption by refrigerant $=(1.2\times10^{-3})(2.0\times10^{5})=%s$ W; rate taken from the water $=%s$ W. $E=0.50[4200(15)+3.34\times10^{5}]=%s$ J; $t=\dfrac{%s}{%s}=%s$ s $=%s$ min.' % (sf(Pc), sf(Pu), sci(Ew), sci(Ew), sf(Pu), sf(Ew / Pu), sf(t1))))
near(t1, 27.57, 1e-3)

# ---- MC9 中：人造雪機 ----
rm = 30 / 60
e_kg = CW * 8 + LF + CI * 2
Pn = rm * e_kg
Q.append(mc(2,
    r'滑雪場的造雪機每分鐘把 30 kg、8 °C 的水變成 $-2$ °C 的雪（冰）。造雪機從水中移走熱的平均速率是多少？' + GZ('cw ci lf'),
    r'A snow-making machine at a ski resort turns 30 kg of water at 8 °C into snow (ice) at $-2$ °C every minute. What is the average rate at which heat is removed from the water?' + GE('cw ci lf'),
    '%s kW' % sf(Pn / 1000),
    [W('%s kW' % sf(rm * (CW * 8 + CI * 2) / 1000), '漏了凝固時放出的潛熱', 'the latent heat of freezing was omitted'),
     W(r'$%s$ kW' % sci(30 * e_kg / 1000), '沒有把每分鐘換成每秒', 'per minute not converted to per second'),
     W('%s kW' % sf(rm * (CW * 8 + LF) / 1000), '漏了冰由 0 °C 降至 $-2$ °C 的一段', 'the cooling of ice from 0 °C to $-2$ °C was omitted')],
    r'每 kg：$4200(8)+3.34\times10^{5}+2100(2)=%s$ J；每秒 0.50 kg，速率 $=0.50\times%s=%s$ W $\approx%s$ kW。' % (sci(e_kg), sci(e_kg), sci(Pn), sf(Pn / 1000)),
    r'Per kg: $4200(8)+3.34\times10^{5}+2100(2)=%s$ J; 0.50 kg per second, so rate $=0.50\times%s=%s$ W $\approx%s$ kW.' % (sci(e_kg), sci(e_kg), sci(Pn), sf(Pn / 1000))))
near(Pn, 185900)

# ---- MC10 中：暖包 ----
mh, lh, Ph = 0.080, 2.6e5, 4.0
Eh = mh * lh
th = Eh / Ph
Q.append(mc(2,
    r'一個可重用的暖包內有 0.080 kg 液體。按下暖包內的金屬片後，液體在 54 °C 開始結晶（凝固），放出潛熱，結晶期間溫度保持 54 °C。這種物質的熔解比潛熱是 $2.6\times10^{5}$ J kg$^{-1}$。若暖包以 4.0 W 的平均速率把熱傳給手，單靠結晶時放出的潛熱可供暖多久？',
    r'A reusable hand warmer contains 0.080 kg of liquid. When a metal disc inside is clicked, the liquid starts to crystallize (solidify) at 54 °C, releasing latent heat, and the temperature stays at 54 °C during crystallization. The specific latent heat of fusion of the substance is $2.6\times10^{5}$ J kg$^{-1}$. If the warmer gives heat to the hands at an average rate of 4.0 W, for how long can the latent heat released on crystallization alone keep the hands warm?',
    '%s min' % sf(th / 60),
    [W('%s min' % sf(Eh / Ph / 3600), '把 s 換成 min 時誤除以 3600（3600 是 1 h 的秒數）', 'the time in s was wrongly divided by 3600 (the number of seconds in 1 h) instead of 60'),
     W('%s min' % sf(mh * LF / Ph / 60), '誤用了冰的熔解比潛熱', 'the specific latent heat of fusion of ice was used'),
     W('%s min' % sf(Eh / Ph), '得出的 %s 是以 s 計，沒有換成 min' % sf(Eh / Ph), 'the value %s is in s and was not converted to min' % sf(Eh / Ph))],
    r'$E=ml=0.080(2.6\times10^{5})=%s$ J；$t=\dfrac{E}{P}=\dfrac{%s}{4.0}=%s$ s $=%s$ min。' % (sf(Eh), sf(Eh), sf(th), sf(th / 60)),
    r'$E=ml=0.080(2.6\times10^{5})=%s$ J; $t=\dfrac{E}{P}=\dfrac{%s}{4.0}=%s$ s $=%s$ min.' % (sf(Eh), sf(Eh), sf(th), sf(th / 60))))

# ---- MC11 中：雪櫃判斷題 ----
Q.append(mc(2,
    r'下列有關雪櫃的敘述，哪些是正確的？\\(1) 致冷劑在冷凍格內的管道中汽化時，它的溫度必須低於冷凍格內食物的溫度。\\(2) 壓縮機把氣態致冷劑壓縮後，致冷劑在雪櫃背面的管道中凝結。\\(3) 雪櫃背面的散熱管被灰塵覆蓋或緊貼牆壁，不會影響致冷效果。',
    r'Which of the following statements about a refrigerator are correct?\\(1) When the refrigerant vaporizes in the pipes inside the freezer, its temperature must be lower than that of the food in the freezer.\\(2) After the compressor compresses the refrigerant vapour, the refrigerant condenses in the pipes at the back of the refrigerator.\\(3) Covering the cooling pipes at the back with dust, or placing them against a wall, does not affect the cooling.',
    st('12'),
    [W(st('1'), '', ''), W(st('23'), '', ''), W(st('123'), '', '')],
    r'(1) 正確：熱只會由較熱的物體傳到較冷的物體，致冷劑要比食物冷，才可從食物吸收汽化所需的潛熱。(2) 正確：氣態致冷劑被壓縮後在背面管道中凝結，放出潛熱。(3) 錯誤：凝結放出的潛熱要靠空氣帶走；散熱管被灰塵覆蓋或緊貼牆壁時散熱較差，致冷效果會變差。',
    r'(1) Correct: heat flows only from a hotter body to a colder one, so the refrigerant must be colder than the food to absorb the latent heat it needs to vaporize. (2) Correct: the compressed refrigerant vapour condenses in the pipes at the back, releasing latent heat. (3) Wrong: the latent heat released on condensation must be carried away by the air; dust or a nearby wall reduces this, so the cooling becomes less effective.'))

# ---- MC12 難：疫苗冰袋 ----
n, mp, Ti, Pl = 4, 0.40, -20, 6.0
Ei = n * mp * (CI * 20 + LF)
tl = Ei / Pl / 3600
Q.append(mc(3,
    r'一個疫苗運送箱內有 4 個冰袋，每個冰袋有 0.40 kg、$-20$ °C 的冰。熱以 6.0 W 的平均速率由外面傳入箱內，並全部被冰吸收。由開始計，要多久冰才全部熔化？' + GZ('ci cw lf'),
    r'A vaccine carrier contains 4 ice packs, each with 0.40 kg of ice at $-20$ °C. Heat flows into the carrier at an average rate of 6.0 W and is all absorbed by the ice. Starting from the beginning, how long does it take for all the ice to melt?' + GE('ci cw lf'),
    '%s h' % sf(tl),
    [W('%s h' % sf(n * mp * LF / Pl / 3600), '漏了冰由 $-20$ °C 升至 0 °C 的一段', 'the warming of ice from $-20$ °C to 0 °C was omitted'),
     W('%s h' % sf(mp * (CI * 20 + LF) / Pl / 3600), '只計算了一個冰袋', 'only one ice pack was considered'),
     W('%s h' % sf(n * mp * (CW * 20 + LF) / Pl / 3600), '冰升溫一段誤用了水的比熱容量', 'the specific heat capacity of water was used for ice')],
    r'冰的總質量 $=4\times0.40=1.6$ kg。$E=1.6[2100(20)+3.34\times10^{5}]=%s$ J；$t=\dfrac{%s}{6.0}=%s$ s $=%s$ h。' % (sci(Ei), sci(Ei), sci(Ei / Pl), sf(tl)),
    r'Total mass of ice $=4\times0.40=1.6$ kg. $E=1.6[2100(20)+3.34\times10^{5}]=%s$ J; $t=\dfrac{%s}{6.0}=%s$ s $=%s$ h.' % (sci(Ei), sci(Ei), sci(Ei / Pl), sf(tl))))

# ---- MC13 易：魚檔用碎冰 ----
Q.append(mc(1,
    r'天氣預測晚上氣溫會跌至 $-3$ °C。果農整晚不斷向果樹上的果實噴水，果實表面結了一層冰，但果實沒有凍壞。下列哪一項是主要原因？',
    r'The air temperature is forecast to fall to $-3$ °C at night. A fruit farmer keeps spraying water onto the fruit on the trees all night. A layer of ice forms on the fruit, but the fruit is not damaged by frost. Which of the following is the main reason?',
    ('水在果實表面凝固時放出潛熱，令果實的溫度保持在約 0 °C', 'The water releases latent heat as it freezes on the fruit, keeping the fruit at about 0 °C.'),
    [W(('水在果實表面凝固時吸收潛熱，令果實變暖', 'The water absorbs latent heat as it freezes on the fruit, warming the fruit.'), '凝固時放出潛熱，不是吸收', 'freezing releases latent heat instead of absorbing it'),
     W(('水在果實表面蒸發時放出潛熱，令果實變暖', 'The water releases latent heat as it evaporates from the fruit, warming the fruit.'), '蒸發時吸收潛熱，會令果實變冷', 'evaporation absorbs latent heat and would cool the fruit'),
     W(('冰的比熱容量比水大，冰層可儲存較多熱', 'Ice has a higher specific heat capacity than water, so the ice layer stores more heat.'), '冰的比熱容量（2100 J kg$^{-1}$ °C$^{-1}$）比水的小；保護果實的是凝固放出的潛熱', 'ice has a lower specific heat capacity (2100 J kg$^{-1}$ °C$^{-1}$) than water; it is the latent heat released on freezing that protects the fruit')],
    r'水在果實表面凝固時放出熔解潛熱（每 kg $3.34\times10^{5}$ J）。只要不斷有水在凝固，冰水混合物的溫度便保持在 0 °C，果實的溫度不會跌至 $-3$ °C。',
    r'As the water freezes on the fruit, it releases latent heat of fusion ($3.34\times10^{5}$ J per kg). As long as water keeps freezing, the ice–water mixture stays at 0 °C, so the fruit does not cool to $-3$ °C.'))

# ---- MC14 中：冷風機 ----
mv = 0.60
Pe = mv * LVB / 3600
Q.append(mc(2,
    r'冷風機的風扇把空氣吹過濕墊，濕墊上的水每小時有 0.60 kg 蒸發。水蒸發時從空氣帶走熱的平均速率是多少？' + GZ('lvb'),
    r'The fan of an evaporative air cooler blows air through a wet pad, and 0.60 kg of water evaporates from the pad every hour. What is the average rate at which heat is removed from the air by the evaporation?' + GE('lvb'),
    '%s W' % sf(Pe),
    [W(r'$%s$ W' % sci(mv * LVB), '沒有除以時間 3600 s', 'not divided by the time of 3600 s'),
     W('%s W' % sf(mv * LV / 3600), '誤用水在 100 °C 時的汽化比潛熱', 'the latent heat at 100 °C was used'),
     W('%s W' % sf(mv * LVB / 3600 / 60), '時間換算錯誤，多除了 60', 'wrong time conversion (divided by 60 again)')],
    r'$P=\dfrac{ml_v}{t}=\dfrac{0.60(2.4\times10^{6})}{3600}=%s$ W。' % sf(Pe),
    r'$P=\dfrac{ml_v}{t}=\dfrac{0.60(2.4\times10^{6})}{3600}=%s$ W.' % sf(Pe)))
near(Pe, 400)

# ---- MC15 難：液態氮雪糕 ----
mc_, cc, Tc, lc, ln = 1.0, 3000, 20, 2.5e5, 2.0e5
EN = mc_ * (cc * Tc + lc)
mN = EN / ln
Q.append(mc(3,
    r'甜品店把液態氮倒入 1.0 kg、20 °C 的雪糕漿中製作雪糕。液態氮在 $-196$ °C 沸騰，從雪糕漿吸收熱後變成氮氣離開。雪糕漿先冷卻至 0 °C，再在 0 °C 全部凝固。最少要用多少液態氮？\\已知：雪糕漿的比熱容量 $=3000$ J kg$^{-1}$ °C$^{-1}$；雪糕漿的熔解比潛熱 $=2.5\times10^{5}$ J kg$^{-1}$；液態氮的汽化比潛熱 $=2.0\times10^{5}$ J kg$^{-1}$。假設氮變成氣體後立即離開，沒有再吸收熱。',
    r'A dessert shop makes ice cream by pouring liquid nitrogen into 1.0 kg of ice-cream mix at 20 °C. The liquid nitrogen boils at $-196$ °C and leaves as nitrogen gas after absorbing heat from the mix. The mix first cools to 0 °C and then completely freezes at 0 °C. What is the minimum mass of liquid nitrogen needed?\\Given: specific heat capacity of the mix $=3000$ J kg$^{-1}$ °C$^{-1}$; specific latent heat of fusion of the mix $=2.5\times10^{5}$ J kg$^{-1}$; specific latent heat of vaporization of liquid nitrogen $=2.0\times10^{5}$ J kg$^{-1}$. Assume the nitrogen leaves immediately after becoming a gas and absorbs no further heat.',
    '%s kg' % sf(mN),
    [W('%s kg' % sf(mc_ * lc / ln), '漏了雪糕漿由 20 °C 冷卻至 0 °C 的一段', 'the cooling of the mix from 20 °C to 0 °C was omitted'),
     W('%s kg' % sf(mc_ * cc * Tc / ln), '漏了雪糕漿凝固放出的潛熱', 'the latent heat released on freezing was omitted'),
     W('%s kg' % sf(mc_ * (CW * Tc + lc) / ln), '誤用了水的比熱容量', 'the specific heat capacity of water was used')],
    r'雪糕漿放出 $E=1.0[3000(20)+2.5\times10^{5}]=%s$ J；液態氮 $m=\dfrac{%s}{2.0\times10^{5}}=%s$ kg。' % (sci(EN), sci(EN), sf(mN)),
    r'Heat released by the mix $E=1.0[3000(20)+2.5\times10^{5}]=%s$ J; liquid nitrogen $m=\dfrac{%s}{2.0\times10^{5}}=%s$ kg.' % (sci(EN), sci(EN), sf(mN))))
near(mN, 1.55)

# ---- MC16 中：蒸汽與沸水判斷題 ----
Q.append(mc(2,
    r'考慮質量相同的 100 °C 蒸汽和 100 °C 沸水。下列哪些敘述是正確的？\\(1) 蒸汽在皮膚上凝結時放出潛熱，但溫度不變。\\(2) 蒸汽分子的平均動能與沸水分子的平均動能相同。\\(3) 蒸汽的內能比沸水的內能多。',
    r'Consider equal masses of steam at 100 °C and boiling water at 100 °C. Which of the following statements are correct?\\(1) When the steam condenses on the skin, it releases latent heat while its temperature stays unchanged.\\(2) The average kinetic energy of the steam molecules equals that of the water molecules.\\(3) The steam has more internal energy than the boiling water.',
    st('123'),
    [W(st('1'), '', ''), W(st('12'), '', ''), W(st('13'), '', '')],
    r'(1) 正確。(2) 正確：溫度相同，分子平均動能相同。(3) 正確：蒸汽分子間距大，分子勢能較高；水汽化時吸收的潛熱儲存為分子勢能，所以蒸汽內能較多。這也是蒸汽燙傷較嚴重的原因。',
    r'(1) Correct. (2) Correct: same temperature, so same average molecular kinetic energy. (3) Correct: steam molecules are far apart and have higher potential energy; the latent heat absorbed on vaporization is stored as molecular potential energy, so steam has more internal energy. This is why steam scalds are more serious.'))

# ---- MC17 中：抽濕機 ----
md = 0.90
Pd = md * LVB / 3600
Q.append(mc(2,
    r'抽濕機令房間空氣中的水蒸氣在冷卻管上凝結。抽濕機每小時收集到 0.90 kg 的水。水蒸氣凝結時放出熱的平均速率是多少？' + GZ('lf lvb'),
    r'A dehumidifier makes water vapour in the air of a room condense on its cold coils. It collects 0.90 kg of water every hour. What is the average rate at which heat is released when the water vapour condenses?' + GE('lf lvb'),
    '%s W' % sf(Pd),
    [W('%s W' % sf(md * LV / 3600), '誤用水在 100 °C 時的汽化比潛熱', 'the latent heat at 100 °C was used'),
     W(r'$%s$ W' % sci(md * LVB), '沒有除以時間 3600 s', 'not divided by the time of 3600 s'),
     W('%s W' % sf(md * LF / 3600), '誤用了冰的熔解比潛熱', 'the specific latent heat of fusion was used')],
    r'$P=\dfrac{ml_v}{t}=\dfrac{0.90(2.4\times10^{6})}{3600}=%s$ W。這些熱令抽濕機附近的空氣變暖。' % sf(Pd),
    r'$P=\dfrac{ml_v}{t}=\dfrac{0.90(2.4\times10^{6})}{3600}=%s$ W. This heat warms the air around the dehumidifier.' % sf(Pd)))
near(Pd, 600)

# ---------------- app SQ ----------------
# SQ1 中：雪櫃
Pf, mw, Tw = 95, 0.35, 24
E1, E2 = mw * CW * Tw, mw * LF
tf = (E1 + E2) / Pf
Q.append(sq(2,
    r'下圖是雪櫃的示意圖，箭咀表示致冷劑在管道內的流向。X 是冷凍格內的管道，Y 是雪櫃背面的管道。' + GZ('cw lf'),
    r'The figure shows a refrigerator. The arrows show the direction of flow of the refrigerant. X is the pipe inside the freezer and Y is the pipe at the back of the refrigerator.' + GE('cw lf'),
    [P(2, 3, r'致冷劑流經 X 時發生甚麼物態改變？解釋為何這可令冷凍格變冷。',
       r'What change of state does the refrigerant undergo in X? Explain why this makes the freezer cold.',
       r'由液態變成氣態（汽化）。 \quad 1\\汽化時要吸收潛熱，這些能量取自冷凍格內的空氣和食物。 \quad 1',
       r'From liquid to gas (vaporization). \quad 1\\Vaporization requires latent heat, which is absorbed from the air and food in the freezer. \quad 1', '1+1'),
     P(3, 4, r'冷凍格以 95 W 的穩定速率從一盤 0.35 kg、24 °C 的水中移走熱。求水全部變成 0 °C 的冰所需的時間，以 min 為單位。',
       r'The freezer removes heat from a tray of 0.35 kg of water at 24 °C at a steady rate of 95 W. Find the time needed for all the water to become ice at 0 °C, in min.',
       r'降溫：$0.35(4200)(24)=%s$ J \quad 1M\\凝固：$0.35(3.34\times10^{5})=%s$ J \quad 1M\\$t=\dfrac{%s}{95}=%s$ s $=%s$ min \quad 1A' % (sf(E1), sci(E2), sci(E1 + E2), sf(tf), sf(tf / 60)),
       r'Cooling: $0.35(4200)(24)=%s$ J \quad 1M\\Freezing: $0.35(3.34\times10^{5})=%s$ J \quad 1M\\$t=\dfrac{%s}{95}=%s$ s $=%s$ min \quad 1A' % (sf(E1), sci(E2), sci(E1 + E2), sf(tf), sf(tf / 60)), '1M+1M+1A'),
     P(2, 3, r'說明書要求雪櫃背面與牆壁之間要留空位，讓空氣流通。解釋原因。',
       r'The user manual states that a gap should be left between the back of the refrigerator and the wall so that air can flow. Explain why.',
       r'致冷劑在 Y 內凝結時放出潛熱。 \quad 1\\空氣流通可把這些熱帶走，致冷劑才能有效地凝結（雪櫃致冷效果較好）。 \quad 1',
       r'The refrigerant releases latent heat when it condenses in Y. \quad 1\\Air flow carries this heat away so that the refrigerant can condense effectively (the refrigerator cools better). \quad 1', '1+1')],
    **figs(fig_fridge)))

# SQ2 中：三種燙傷比較（表）
cases = [('P', 0.002, 100, True), ('Q', 0.002, 100, False), ('R', 0.010, 60, False)]
Ts = 35
Ec = {}
for k, m_, T0, stm in cases:
    Ec[k] = m_ * (LV if stm else 0) + m_ * CW * (T0 - Ts)
rz = [['情況', '物質', '質量', '初溫'], ['P', '蒸汽', '2.0 g', '100 °C'], ['Q', '沸水', '2.0 g', '100 °C'], ['R', '熱茶（當作水）', '10 g', '60 °C']]
re_ = [['Case', 'Substance', 'Mass', 'Initial temp.'], ['P', 'steam', '2.0 g', '100 °C'], ['Q', 'boiling water', '2.0 g', '100 °C'], ['R', 'hot tea (as water)', '10 g', '60 °C']]
Q.append(sq(2,
    r'下表列出三種可能令手燙傷的情況。在每種情況中，物質落在手上，最後都變成 35 °C 的水。' + GZ('cw lv'),
    r'The table shows three situations that may scald a hand. In each case the substance lands on the hand and finally becomes water at 35 °C.' + GE('cw lv'),
    [P(3, 5, r'計算在每種情況中物質放出給手的能量。',
       r'Calculate the energy given to the hand by the substance in each case.',
       r'P：$0.002(2.26\times10^{6})+0.002(4200)(65)=%s$ J \quad 1A\\Q：$0.002(4200)(65)=%s$ J \quad 1A\\R：$0.010(4200)(25)=%s$ J \quad 1A' % (sf(Ec['P']), sf(Ec['Q']), sf(Ec['R'])),
       r'P: $0.002(2.26\times10^{6})+0.002(4200)(65)=%s$ J \quad 1A\\Q: $0.002(4200)(65)=%s$ J \quad 1A\\R: $0.010(4200)(25)=%s$ J \quad 1A' % (sf(Ec['P']), sf(Ec['Q']), sf(Ec['R'])), '1A+1A+1A'),
     P(2, 3, r'一名學生說：「R 的質量最大，所以 R 造成的燙傷最嚴重。」根據 (a) 的結果評論這說法，並解釋 P 放出的能量為何特別多。',
       r'A student says, "R has the largest mass, so R causes the most serious scald." Comment on this statement using your results in (a), and explain why P releases so much energy.',
       r'說法錯誤：P 放出的能量最多（約為 R 的 %s 倍）。 \quad 1\\蒸汽凝結時放出大量潛熱（每 g 約 2260 J），遠多於水降溫放出的能量。 \quad 1' % sf(Ec['P'] / Ec['R'], 2),
       r'The statement is wrong: P releases the most energy (about %s times that of R). \quad 1\\Steam releases a large amount of latent heat when it condenses (about 2260 J per g), much more than water gives out on cooling. \quad 1' % sf(Ec['P'] / Ec['R'], 2), '1+1')],
    **tabs(rz, re_, [1.1, 3.2, 1.4, 2.2])))
near(Ec['P'], 5066)

# SQ3 易：保冷箱
mi, Pl = 0.50, 12
Ei = mi * LF
tl = Ei / Pl
Q.append(sq(1,
    r'一個保冷箱內放有一個冰袋（內有 0.50 kg、0 °C 的冰）及一些罐裝飲品，如下圖所示。熱以 12 W 的平均速率由外面傳入箱內，並全部被冰吸收。' + GZ('lf'),
    r'A cool box contains an ice pack (with 0.50 kg of ice at 0 °C) and some canned drinks, as shown. Heat flows into the box at an average rate of 12 W and is all absorbed by the ice.' + GE('lf'),
    [P(2, 3, r'求冰全部熔化所需的能量。', r'Find the energy needed to melt all the ice.',
       r'$E=ml_f=0.50(3.34\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ei),
       r'$E=ml_f=0.50(3.34\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ei), '1M+1A'),
     P(2, 3, r'冰可維持多少小時才全部熔化？', r'For how many hours does the ice last before all of it has melted?',
       r'$t=\dfrac{E}{P}=\dfrac{%s}{12}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sci(Ei), sf(tl), sf(tl / 3600)),
       r'$t=\dfrac{E}{P}=\dfrac{%s}{12}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sci(Ei), sf(tl), sf(tl / 3600)), '1M+1A'),
     P(2, 3, r'解釋為何在冰全部熔化之前，飲品的溫度可保持接近 0 °C。', r'Explain why the drinks stay close to 0 °C before all the ice has melted.',
       r'傳入箱內的熱被冰吸收作熔解的潛熱，冰熔化時溫度保持 0 °C。 \quad 1\\飲品比冰暖時，熱便由飲品傳給冰，所以飲品保持接近 0 °C。 \quad 1',
       r'Heat entering the box is absorbed by the ice as latent heat of fusion; the ice stays at 0 °C while melting. \quad 1\\Whenever the drinks are warmer than the ice, heat flows from the drinks to the ice, so the drinks stay close to 0 °C. \quad 1', '1+1')],
    **figs(fig_coolbox)))

# SQ4 難：壓力鍋快速洩壓
mp, Tb = 1.5, 120
Er = mp * CW * (Tb - 100)
mvap = Er / LV
Q.append(sq(3,
    r'壓力鍋內有 1.5 kg 的水。煮食時鍋內氣壓較高，水在 120 °C 沸騰。' + GZ('cw lv'),
    r'A pressure cooker contains 1.5 kg of water. During cooking the pressure inside is higher and the water boils at 120 °C.' + GE('cw lv'),
    [P(2, 3, r'解釋為何用壓力鍋煮食物較快。', r'Explain why food cooks faster in a pressure cooker.',
       r'鍋內的水和蒸汽溫度約 120 °C，比普通煲的 100 °C 高。 \quad 1\\溫差較大，食物吸收熱較快，所以較快煮熟。 \quad 1',
       r'The water and steam inside are at about 120 °C, higher than 100 °C in an ordinary pot. \quad 1\\The larger temperature difference makes the food absorb heat faster, so it cooks faster. \quad 1', '1+1'),
     P(3, 4, r'若突然打開氣閥，鍋內氣壓下降，水的沸點變回 100 °C。120 °C 的水迅速冷卻至 100 °C，放出的能量全部用來把部分的水變成蒸汽。估算有多少水變成蒸汽。',
       r'If the valve is suddenly opened, the pressure falls and the boiling point becomes 100 °C again. The water at 120 °C quickly cools to 100 °C and the energy released is all used to turn some of the water into steam. Estimate the mass of water that becomes steam.',
       r'水放出 $E=1.5(4200)(120-100)=%s$ J \quad 1M\\$m=\dfrac{E}{l_v}=\dfrac{%s}{2.26\times10^{6}}$ \quad 1M\\$=%s$ kg（約 %s g） \quad 1A' % (sci(Er), sci(Er), sf(mvap), sf(mvap * 1000)),
       r'Energy released $E=1.5(4200)(120-100)=%s$ J \quad 1M\\$m=\dfrac{E}{l_v}=\dfrac{%s}{2.26\times10^{6}}$ \quad 1M\\$=%s$ kg (about %s g) \quad 1A' % (sci(Er), sci(Er), sf(mvap), sf(mvap * 1000)), '1M+1M+1A'),
     P(2, 3, r'根據 (b) 的結果，解釋為何不應在鍋內氣壓仍高時打開鍋蓋。',
       r'Using the result of (b), explain why the lid should not be opened while the pressure inside is still high.',
       r'會突然有大量（約 %s g）蒸汽噴出。 \quad 1\\蒸汽在皮膚上凝結時放出大量潛熱，造成嚴重燙傷。 \quad 1' % sf(mvap * 1000, 2),
       r'A large amount (about %s g) of steam would suddenly rush out. \quad 1\\The steam condenses on the skin and releases a large amount of latent heat, causing serious scalds. \quad 1' % sf(mvap * 1000, 2), '1+1')]))
near(mvap, 0.05575, 1e-3)

# SQ5 易：單車手出汗
Pb, fr, hrs = 600, 0.75, 1.5
Eb = Pb * fr * hrs * 3600
mb = Eb / LVB
Q.append(sq(1,
    r'一名單車手在 1.5 小時的訓練中，身體以 600 W 的平均速率產生熱，其中 75\%% 靠汗水從皮膚蒸發帶走。' % () + GZ('lvb'),
    r'During a 1.5-hour training session, the body of a cyclist produces heat at an average rate of 600 W. 75\%% of this heat is removed by the evaporation of sweat from the skin.' % () + GE('lvb'),
    [P(2, 3, r'求汗水蒸發帶走的能量。', r'Find the energy removed by the evaporation of sweat.',
       r'$E=0.75\times600\times(1.5\times3600)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Eb),
       r'$E=0.75\times600\times(1.5\times3600)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Eb), '1M+1A'),
     P(2, 3, r'求從皮膚蒸發的汗水質量。', r'Find the mass of sweat evaporated from the skin.',
       r'$m=\dfrac{E}{l_v}=\dfrac{%s}{2.4\times10^{6}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(Eb), sf(mb)),
       r'$m=\dfrac{E}{l_v}=\dfrac{%s}{2.4\times10^{6}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(Eb), sf(mb)), '1M+1A'),
     P(1, 2, r'單車手不停用毛巾抹走皮膚上的汗水。解釋為何這樣做會令身體散熱的效果變差。',
       r'The cyclist keeps wiping the sweat off the skin with a towel. Explain why this makes the body lose heat less effectively.',
       r'被抹走的汗水沒有在皮膚上蒸發，不會從身體吸收汽化潛熱。 \quad 1',
       r'The sweat wiped away does not evaporate from the skin, so it does not take latent heat of vaporization from the body. \quad 1', '1')]))
near(mb, 1.0125)

# SQ6 中：製冰格（表）
n_, mc1, T0, T1, Pt = 16, 0.020, 20, -15, 45
e1 = mc1 * (CW * T0 + LF + CI * (-T1))
tt = n_ * e1 / Pt
rz = [['項目', '數據'], ['冰格的格數', '16'], ['每格水的質量', '20 g'], ['水的初溫', '20 °C'], ['冰的最終溫度', '$-15$ °C'], ['從冰格移走熱的速率', '45 W']]
re_ = [['Item', 'Data'], ['number of compartments', '16'], ['mass of water in each', '20 g'], ['initial temperature of water', '20 °C'], ['final temperature of ice', '$-15$ °C'], ['rate of heat removal from the tray', '45 W']]
Q.append(sq(2,
    r'一名學生把一個注滿水的製冰格放入冷凍格，有關數據見下表。' + GZ('cw ci lf'),
    r'A student puts an ice-cube tray filled with water into a freezer. The data are shown in the table.' + GE('cw ci lf'),
    [P(3, 4, r'求從一格水移走的熱（由 20 °C 的水變成 $-15$ °C 的冰）。',
       r'Find the heat removed from the water in one compartment (from water at 20 °C to ice at $-15$ °C).',
       r'$0.020(4200)(20)+0.020(3.34\times10^{5})$ \quad 1M\\$+0.020(2100)(15)$ \quad 1M\\$=%s$ J \quad 1A' % sf(e1),
       r'$0.020(4200)(20)+0.020(3.34\times10^{5})$ \quad 1M\\$+0.020(2100)(15)$ \quad 1M\\$=%s$ J \quad 1A' % sf(e1), '1M+1M+1A'),
     P(2, 3, r'求整個製冰格的水變成 $-15$ °C 的冰所需的時間，以 min 為單位。',
       r'Find the time needed for the water in the whole tray to become ice at $-15$ °C, in min.',
       r'$t=\dfrac{16\times%s}{45}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(e1), sf(tt), sf(tt / 60)),
       r'$t=\dfrac{16\times%s}{45}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(e1), sf(tt), sf(tt / 60)), '1M+1A'),
     P(2, 3, r'在 (b) 這段時間內，雪櫃附近的空氣變暖了。解釋原因。',
       r'During the time in (b), the air near the refrigerator becomes warmer. Explain why.',
       r'從水中移走的熱（包括凝固時放出的潛熱）由致冷劑在背面凝結時放到房間。 \quad 1\\壓縮機消耗的電能也變成熱放出。 \quad 1',
       r'The heat removed from the water (including the latent heat released on freezing) is given out to the room when the refrigerant condenses at the back. \quad 1\\The electrical energy used by the compressor also ends up as heat. \quad 1', '1+1')],
    **tabs(rz, re_, [5.4, 1.8])))
near(e1, 8990)

# SQ7 中：蒸汽熨斗
Tt, rate_g, Pr = 25, 30, 1600
ekg = CW * (100 - Tt) + LV
Pn = rate_g / 1000 / 60 * ekg
Q.append(sq(2,
    r'一個蒸汽熨斗的額定功率是 1600 W。水箱內的水溫度為 25 °C，熨斗每分鐘噴出 30 g、100 °C 的蒸汽。' + GZ('cw lv'),
    r'A steam iron is rated at 1600 W. The water in its tank is at 25 °C, and the iron gives out 30 g of steam at 100 °C every minute.' + GE('cw lv'),
    [P(2, 3, r'求把 1.0 kg、25 °C 的水變成 100 °C 的蒸汽所需的能量。',
       r'Find the energy needed to turn 1.0 kg of water at 25 °C into steam at 100 °C.',
       r'$1.0(4200)(100-25)+1.0(2.26\times10^{6})$ \quad 1M\\$=%s$ J \quad 1A' % sci(ekg),
       r'$1.0(4200)(100-25)+1.0(2.26\times10^{6})$ \quad 1M\\$=%s$ J \quad 1A' % sci(ekg), '1M+1A'),
     P(2, 3, r'求產生蒸汽所需的功率。', r'Find the power needed to produce the steam.',
       r'每秒產生 $\dfrac{0.030}{60}=5.0\times10^{-4}$ kg 蒸汽 \quad 1M\\$P=5.0\times10^{-4}\times%s=%s$ W \quad 1A' % (sci(ekg), sf(Pn)),
       r'Steam produced per second $=\dfrac{0.030}{60}=5.0\times10^{-4}$ kg \quad 1M\\$P=5.0\times10^{-4}\times%s=%s$ W \quad 1A' % (sci(ekg), sf(Pn)), '1M+1A'),
     P(1, 2, r'(b) 的答案小於 1600 W。提出一個原因。', r'The answer to (b) is less than 1600 W. Suggest one reason.',
       r'部分能量用來加熱熨斗的底板（或散失到周圍）。 \quad 1',
       r'Part of the energy is used to heat the soleplate of the iron (or is lost to the surroundings). \quad 1', '1'),
     P(2, 3, r'解釋為何蒸汽能把大量能量傳給衣服。', r'Explain why the steam can transfer a large amount of energy to the clothes.',
       r'蒸汽在較冷的衣服上凝結。 \quad 1\\凝結時放出大量潛熱，令衣服纖維迅速變熱。 \quad 1',
       r'The steam condenses on the cooler clothes. \quad 1\\It releases a large amount of latent heat on condensing, so the fibres heat up quickly. \quad 1', '1+1')]))
near(Pn, 1287.5)

# SQ8 中：溜冰場（表）
mR, TR0, TR1, PR = 9000, 12, -4, 250e3
ER = mR * (CW * TR0 + LF + CI * (-TR1))
tR = ER / PR
rz = [['項目', '數據'], ['水的總質量', '9000 kg'], ['水的初溫', '12 °C'], ['冰的最終溫度', '$-4$ °C'], ['製冷系統移走熱的速率', '250 kW']]
re_ = [['Item', 'Data'], ['total mass of water', '9000 kg'], ['initial temperature of water', '12 °C'], ['final temperature of ice', '$-4$ °C'], ['rate of heat removal', '250 kW']]
Q.append(sq(2,
    r'室內溜冰場在地面鋪上一層水，再由地下的製冷系統把水變成冰。有關數據見下表。' + GZ('cw ci lf'),
    r'An indoor ice rink spreads a layer of water on the floor, which is then frozen by a refrigeration system under the floor. The data are shown in the table.' + GE('cw ci lf'),
    [P(3, 4, r'求製冷系統要從水中移走的熱。', r'Find the heat that the refrigeration system must remove from the water.',
       r'$9000[4200(12)+3.34\times10^{5}+2100(4)]$ \quad 1M+1M\\$=%s$ J \quad 1A' % sci(ER),
       r'$9000[4200(12)+3.34\times10^{5}+2100(4)]$ \quad 1M+1M\\$=%s$ J \quad 1A' % sci(ER), '2M+1A'),
     P(2, 3, r'求所需時間，以小時為單位。', r'Find the time needed, in hours.',
       r'$t=\dfrac{%s}{250\times10^{3}}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sci(ER), sf(tR), sf(tR / 3600)),
       r'$t=\dfrac{%s}{250\times10^{3}}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sci(ER), sf(tR), sf(tR / 3600)), '1M+1A'),
     P(1, 2, r'在 (a) 的三個階段中，哪一個階段要移走最多熱？', r'In which of the three stages in (a) must the most heat be removed?',
       r'水在 0 °C 凝固成冰的階段（$ml_f$ 遠大於另外兩段的 $mc\Delta T$）。 \quad 1',
       r'The stage when water freezes into ice at 0 °C ($ml_f$ is much larger than $mc\Delta T$ of the other two stages). \quad 1', '1')],
    **tabs(rz, re_, [4.2, 1.8])))

# SQ9 難：乾冰與冰（表）
mD, lD, PD = 0.80, 5.7e5, 10
tD = mD * lD / PD
tW = mD * LF / PD
rz = [['物質', '物態改變的溫度', '比潛熱 / J kg$^{-1}$'], ['乾冰（固態二氧化碳）', '$-78$ °C', r'$5.7\times10^{5}$'], ['冰', '0 °C', r'$3.34\times10^{5}$']]
re_ = [['Substance', 'Temp. of change', 'Specific latent heat / J kg$^{-1}$'], ['dry ice (solid CO$_2$)', '$-78$ °C', r'$5.7\times10^{5}$'], ['ice', '0 °C', r'$3.34\times10^{5}$']]
Q.append(sq(3,
    r'外賣店用保溫箱運送雪糕。箱內可放 0.80 kg 乾冰或 0.80 kg、0 °C 的冰。乾冰在 $-78$ °C 時由固態直接變成氣態。熱以 10 W 的平均速率傳入箱內，並全部被乾冰（或冰）吸收；假設兩種情況的速率相同。有關數據見下表。',
    r'A delivery shop transports ice cream in an insulated box. The box can hold either 0.80 kg of dry ice or 0.80 kg of ice at 0 °C. At $-78$ °C, dry ice changes directly from solid to gas. Heat flows into the box at an average rate of 10 W and is all absorbed by the dry ice (or ice); assume the rate is the same in both cases. The data are shown in the table.',
    [P(1, 1, r'寫出乾冰在 $-78$ °C 時發生的物態改變的名稱。', r'Name the change of state that dry ice undergoes at $-78$ °C.',
       r'昇華 \quad 1', r'Sublimation \quad 1', '1'),
     P(2, 3, r'乾冰可維持多少小時才全部變成氣體？', r'For how many hours does the dry ice last before all of it has turned into gas?',
       r'$t=\dfrac{0.80(5.7\times10^{5})}{10}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sci(tD), sf(tD / 3600)),
       r'$t=\dfrac{0.80(5.7\times10^{5})}{10}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sci(tD), sf(tD / 3600)), '1M+1A'),
     P(1, 2, r'若改用 0.80 kg、0 °C 的冰，冰可維持多少小時才全部熔化？', r'If 0.80 kg of ice at 0 °C is used instead, for how many hours does it last before all of it has melted?',
       r'$t=\dfrac{0.80(3.34\times10^{5})}{10}=%s$ s $=%s$ h \quad 1A' % (sci(tW), sf(tW / 3600)),
       r'$t=\dfrac{0.80(3.34\times10^{5})}{10}=%s$ s $=%s$ h \quad 1A' % (sci(tW), sf(tW / 3600)), '1A'),
     P(2, 3, r'除了 (b) 和 (c) 的比較外，再寫出兩個用乾冰運送雪糕比用冰好的原因。',
       r'Apart from the comparison in (b) and (c), give two reasons why dry ice is better than ice for transporting ice cream.',
       r'乾冰的溫度（$-78$ °C）遠低於 0 °C，可令雪糕保持凝固；0 °C 的冰不能令雪糕保持在 0 °C 以下。 \quad 1\\乾冰昇華後變成氣體，不會留下液態水弄濕雪糕。 \quad 1',
       r'Dry ice is at $-78$ °C, far below 0 °C, so it keeps the ice cream frozen; ice at 0 °C cannot keep the ice cream below 0 °C. \quad 1\\Dry ice turns directly into gas and leaves no liquid water to wet the ice cream. \quad 1', '1+1')],
    **tabs(rz, re_, [3.6, 3.0, 4.6])))

# SQ10 難：冷卻塔
mtot, dT = 1000, 10
m_ap = mtot * CW * dT / LVB
m_ex = mtot * CW * dT / (LVB + CW * dT)
Pp = 5.0e8
rate_e = Pp / LVB
Q.append(sq(3,
    r'發電廠用冷卻塔冷卻熱水：40 °C 的熱水由塔頂灑下，部分的水蒸發，其餘的水冷卻至 30 °C 後流到塔底。' + GZ('cw lvb'),
    r'A power station cools hot water in a cooling tower. Hot water at 40 °C is sprayed down from the top of the tower. Some of the water evaporates and the rest cools to 30 °C before reaching the bottom.' + GE('cw lvb'),
    [P(2, 3, r'用分子運動的觀點，解釋為何部分的水蒸發可令其餘的水冷卻。',
       r'Using the kinetic theory, explain why the evaporation of some of the water cools the rest of the water.',
       r'動能較大（速率較高）的分子才可以逸出水面。 \quad 1\\餘下分子的平均動能減少，所以溫度下降。 \quad 1',
       r'Only molecules with higher kinetic energy (higher speeds) can escape from the water surface. \quad 1\\The average kinetic energy of the remaining molecules decreases, so the temperature falls. \quad 1', '1+1'),
     P(3, 4, r'每有 1000 kg 熱水進入冷卻塔，估算有多少水蒸發。（可假設冷卻的水的質量約為 1000 kg。）',
       r'For every 1000 kg of hot water entering the tower, estimate the mass of water that evaporates. (You may take the mass of water that cools as about 1000 kg.)',
       r'其餘的水放出 $1000(4200)(40-30)=%s$ J \quad 1M\\$m\,(2.4\times10^{6})=%s$ \quad 1M\\$m\approx%s$ kg（若用 $1000-m$ 計，得 %s kg，亦可） \quad 1A' % (sci(mtot * CW * dT), sci(mtot * CW * dT), sf(m_ap), sf(m_ex)),
       r'Heat released by the rest of the water $=1000(4200)(40-30)=%s$ J \quad 1M\\$m\,(2.4\times10^{6})=%s$ \quad 1M\\$m\approx%s$ kg (%s kg if $1000-m$ is used, also accepted) \quad 1A' % (sci(mtot * CW * dT), sci(mtot * CW * dT), sf(m_ap), sf(m_ex)), '1M+1M+1A'),
     P(2, 3, r'冷卻塔要以 $5.0\times10^{8}$ W 的速率把熱帶走。若這些熱全部靠水蒸發帶走，求每秒蒸發的水的質量。',
       r'The cooling tower must remove heat at a rate of $5.0\times10^{8}$ W. If all this heat is removed by evaporation, find the mass of water evaporated per second.',
       r'$m=\dfrac{5.0\times10^{8}\times1}{2.4\times10^{6}}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(rate_e),
       r'$m=\dfrac{5.0\times10^{8}\times1}{2.4\times10^{6}}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(rate_e), '1M+1A')]))

# ---------------- app S ----------------
ms_ = 0.050
Q.append(s(1, 2, 3,
    r'奶樽蒸汽消毒器內有 0.050 kg、100 °C 的蒸汽在奶樽上凝結成 100 °C 的水。求蒸汽放出的能量。' + GZ('lv'),
    r'In a baby-bottle steam steriliser, 0.050 kg of steam at 100 °C condenses on the bottles into water at 100 °C. Find the energy released by the steam.' + GE('lv'),
    r'$E=ml_v=0.050(2.26\times10^{6})$ \quad 1M\\$=%s$ J \quad 1A' % sci(ms_ * LV),
    r'$E=ml_v=0.050(2.26\times10^{6})$ \quad 1M\\$=%s$ J \quad 1A' % sci(ms_ * LV)))

mb2, tg = 0.15, 48
Eb2 = mb2 * LVB
Q.append(s(1, 3, 4,
    r'在一場 48 分鐘的籃球比賽中，一名球員有 0.15 kg 的汗水從皮膚蒸發。求汗水蒸發帶走的熱，以及帶走熱的平均速率。' + GZ('lvb'),
    r'During a 48-minute basketball game, 0.15 kg of sweat evaporates from the skin of a player. Find the heat removed by the evaporation and the average rate of heat removal.' + GE('lvb'),
    r'$E=0.15(2.4\times10^{6})=%s$ J \quad 1M+1A\\$P=\dfrac{%s}{48\times60}=%s$ W \quad 1A' % (sci(Eb2), sci(Eb2), sf(Eb2 / (tg * 60))),
    r'$E=0.15(2.4\times10^{6})=%s$ J \quad 1M+1A\\$P=\dfrac{%s}{48\times60}=%s$ W \quad 1A' % (sci(Eb2), sci(Eb2), sf(Eb2 / (tg * 60)))))
near(Eb2 / (tg * 60), 125)

Ei3 = 0.60 * 2.0e5
Q.append(s(2, 2, 3,
    r'雪糕機的冷凍缸以 75 W 的穩定速率從 0.60 kg 的雪糕漿移走熱。雪糕漿已冷卻至其凝固點，其熔解比潛熱為 $2.0\times10^{5}$ J kg$^{-1}$。雪糕漿全部凝固需時多少分鐘？',
    r'The freezing bowl of an ice-cream maker removes heat from 0.60 kg of ice-cream mix at a steady rate of 75 W. The mix has already been cooled to its freezing point, and its specific latent heat of fusion is $2.0\times10^{5}$ J kg$^{-1}$. How many minutes does it take for all the mix to freeze?',
    r'$t=\dfrac{ml}{P}=\dfrac{0.60(2.0\times10^{5})}{75}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(Ei3 / 75), sf(Ei3 / 75 / 60)),
    r'$t=\dfrac{ml}{P}=\dfrac{0.60(2.0\times10^{5})}{75}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(Ei3 / 75), sf(Ei3 / 75 / 60))))

m4 = 0.0008
E4a, E4b = m4 * LV, m4 * CW * (100 - 37)
Q.append(s(2, 3, 4,
    r'0.80 g、100 °C 的蒸汽從電飯煲的氣孔噴到手指上，凝結成水，再冷卻至 37 °C。求手指吸收的能量。' + GZ('cw lv'),
    r'0.80 g of steam at 100 °C from the vent of a rice cooker lands on a finger. It condenses into water, which then cools to 37 °C. Find the energy absorbed by the finger.' + GE('cw lv'),
    r'凝結：$0.0008(2.26\times10^{6})=%s$ J \quad 1M\\冷卻：$0.0008(4200)(100-37)=%s$ J \quad 1M\\共 $%s$ J \quad 1A' % (sf(E4a), sf(E4b), sci(E4a + E4b)),
    r'Condensation: $0.0008(2.26\times10^{6})=%s$ J \quad 1M\\Cooling: $0.0008(4200)(100-37)=%s$ J \quad 1M\\Total $%s$ J \quad 1A' % (sf(E4a), sf(E4b), sci(E4a + E4b))))

m5, c5, l5 = 0.010, 1600, 1.6e5
E5 = m5 * (c5 * (34 - 20) + l5)
Q.append(s(2, 3, 4,
    r'一塊 10 g、20 °C 的朱古力放入口中，先升溫至其熔點 34 °C，然後全部熔化。朱古力吸收了多少能量？\\已知：固態朱古力的比熱容量 $=1600$ J kg$^{-1}$ °C$^{-1}$；朱古力的熔解比潛熱 $=1.6\times10^{5}$ J kg$^{-1}$。',
    r'A 10 g piece of chocolate at 20 °C is put into the mouth. It first warms up to its melting point of 34 °C and then melts completely. How much energy does the chocolate absorb?\\Given: specific heat capacity of solid chocolate $=1600$ J kg$^{-1}$ °C$^{-1}$; specific latent heat of fusion of chocolate $=1.6\times10^{5}$ J kg$^{-1}$.',
    r'升溫：$0.010(1600)(34-20)=%s$ J \quad 1M\\熔解：$0.010(1.6\times10^{5})=%s$ J \quad 1M\\共 %s J \quad 1A' % (sf(m5 * c5 * 14), sf(m5 * l5), sf(E5)),
    r'Warming: $0.010(1600)(34-20)=%s$ J \quad 1M\\Melting: $0.010(1.6\times10^{5})=%s$ J \quad 1M\\Total %s J \quad 1A' % (sf(m5 * c5 * 14), sf(m5 * l5), sf(E5))))
near(E5, 1824)

m6 = 40
E6 = m6 * (CW * 18 + LF + CI * 8)
Q.append(s(2, 3, 4,
    r'製冰廠把 40 kg、18 °C 的水製成一大塊 $-8$ °C 的冰。求要從水中移走的熱。' + GZ('cw ci lf'),
    r'An ice factory turns 40 kg of water at 18 °C into a block of ice at $-8$ °C. Find the heat that must be removed from the water.' + GE('cw ci lf'),
    r'$40(4200)(18)+40(3.34\times10^{5})$ \quad 1M\\$+40(2100)(8)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E6),
    r'$40(4200)(18)+40(3.34\times10^{5})$ \quad 1M\\$+40(2100)(8)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E6)))
near(E6, 1.7056e7)

Pac, fac = 2500, 0.30
m7 = Pac * fac * 3600 / LVB
Q.append(s(3, 3, 4,
    r'一部冷氣機以 2.5 kW 的速率從房間的空氣中移走熱，其中 30\%% 是空氣中的水蒸氣在冷卻管上凝結時放出的潛熱。凝結的水由喉管排走。冷氣機每小時排走多少水？' % () + GZ('lvb'),
    r'An air conditioner removes heat from the air of a room at a rate of 2.5 kW. 30\%% of this is the latent heat released when water vapour in the air condenses on the cold coils. The condensed water is drained away through a pipe. What mass of water is drained away every hour?' % () + GE('lvb'),
    r'用於凝結的熱 $=0.30\times2500\times3600=%s$ J \quad 1M\\$m=\dfrac{%s}{2.4\times10^{6}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(Pac * fac * 3600), sci(Pac * fac * 3600), sf(m7)),
    r'Heat for condensation $=0.30\times2500\times3600=%s$ J \quad 1M\\$m=\dfrac{%s}{2.4\times10^{6}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(Pac * fac * 3600), sci(Pac * fac * 3600), sf(m7))))
near(m7, 1.125)

# =====================================================================
# 多段加熱計算（multi）：MC 17、SQ 10、S 7
# =====================================================================
T = 'multi'

# ---- MC1 易：露營熔雪 ----
m = 0.75
E1 = m * (LF + CW * 30)
Q.append(mc(1,
    r'露營時，一名學生用爐把 0.75 kg、0 °C 的雪熔化，再把雪水加熱至 30 °C 飲用。雪（及雪水）共吸收多少能量？' + GZ('ci cw lf'),
    r'While camping, a student uses a stove to melt 0.75 kg of snow at 0 °C and then heats the melted snow to 30 °C for drinking. How much energy in total is absorbed by the snow (and the melted snow)?' + GE('ci cw lf'),
    r'$%s$ J' % sci(E1),
    [W(r'$%s$ J' % sci(m * CW * 30), '漏了熔解所需的潛熱', 'the latent heat of fusion was omitted'),
     W(r'$%s$ J' % sci(m * LF), '只計熔解，漏了雪水升溫', 'only melting was counted; heating of the water omitted'),
     W(r'$%s$ J' % sci(m * (LF + CI * 30)), '雪水升溫誤用了冰的比熱容量', 'the specific heat capacity of ice was used for the water')],
    r'$E=ml_f+mc\Delta T=0.75(3.34\times10^{5})+0.75(4200)(30)=%s$ J。' % sci(E1),
    r'$E=ml_f+mc\Delta T=0.75(3.34\times10^{5})+0.75(4200)(30)=%s$ J.' % sci(E1)))
near(E1, 345000)

# ---- MC2 易：算式 ----
Q.append(mc(1,
    r'把質量為 $m$、$-8$ °C 的雪變成 50 °C 的水。下列哪一個算式可求出所需的能量（單位：J）？$m$ 以 kg 計。' + GZ('ci cw lf lv'),
    r'Snow of mass $m$ at $-8$ °C is changed into water at 50 °C. Which of the following expressions gives the energy needed (in J)? $m$ is in kg.' + GE('ci cw lf lv'),
    r'$m(2100)(8)+m(3.34\times10^{5})+m(4200)(50)$',
    [W(r'$m(4200)(58)+m(3.34\times10^{5})$', '冰升溫一段誤用了水的比熱容量', 'the specific heat capacity of water was used for the ice'),
     W(r'$m(2100)(8)+m(4200)(50)$', '漏了熔解所需的潛熱', 'the latent heat of fusion was omitted'),
     W(r'$m(2100)(8)+m(3.34\times10^{5})+m(4200)(50)+m(2.26\times10^{6})$', '水沒有沸騰，不需汽化潛熱', 'the water does not boil, so no latent heat of vaporization is needed')],
    r'三段：冰由 $-8$ °C 升至 0 °C（用 $c_\text{冰}$）；在 0 °C 熔解（$ml_f$）；水由 0 °C 升至 50 °C（用 $c_\text{水}$）。',
    r'Three stages: ice from $-8$ °C to 0 °C (use $c_\text{ice}$); melting at 0 °C ($ml_f$); water from 0 °C to 50 °C (use $c_\text{water}$).'))

# ---- MC3 易：冰條 ----
m, c3, l3 = 0.12, 3800, 3.0e5
E3 = m * (c3 * 20 + l3)
Q.append(mc(1,
    r'把 120 g、20 °C 的冰條漿放入冷凍格，冰條漿冷卻至其凝固點 0 °C 後全部凝固。冷凍格從冰條漿移走多少熱？\\已知：冰條漿的比熱容量 $=3800$ J kg$^{-1}$ °C$^{-1}$；冰條漿的熔解比潛熱 $=3.0\times10^{5}$ J kg$^{-1}$。',
    r'120 g of ice-lolly mix at 20 °C is put into a freezer. The mix cools to its freezing point of 0 °C and then freezes completely. How much heat is removed from the mix by the freezer?\\Given: specific heat capacity of the mix $=3800$ J kg$^{-1}$ °C$^{-1}$; specific latent heat of fusion of the mix $=3.0\times10^{5}$ J kg$^{-1}$.',
    r'$%s$ J' % sci(E3),
    [W(r'$%s$ J' % sci(m * c3 * 20), '漏了凝固時放出的潛熱', 'the latent heat released on freezing was omitted'),
     W(r'$%s$ J' % sci(m * l3), '漏了冷卻至 0 °C 的一段', 'the cooling to 0 °C was omitted'),
     W(r'$%s$ J' % sci(120 * (c3 * 20 + l3)), '沒有把 120 g 換成 0.12 kg（當作 120 kg）', '120 g not converted to 0.12 kg (taken as 120 kg)')],
    r'$E=0.12(3800)(20)+0.12(3.0\times10^{5})=%s$ J。' % sci(E3),
    r'$E=0.12(3800)(20)+0.12(3.0\times10^{5})=%s$ J.' % sci(E3)))

# ---- MC4 中：桑拿蒸汽機 ----
Pw = 3000
ekg = CW * 82 + LV
r4 = Pw * 60 / ekg
Q.append(mc(2,
    r'一部 3.0 kW 的蒸汽浴蒸汽機把 18 °C 的自來水變成 100 °C 的蒸汽。假設沒有能量損失，蒸汽機每分鐘產生多少蒸汽？' + GZ('cw lv'),
    r'A 3.0 kW steam-bath generator turns tap water at 18 °C into steam at 100 °C. Assuming no energy loss, what mass of steam does it produce per minute?' + GE('cw lv'),
    '%s kg' % sf(r4),
    [W('%s kg' % sf(Pw * 60 / LV), '漏了水由 18 °C 升至 100 °C 的一段', 'the heating of water from 18 °C to 100 °C was omitted'),
     W(r'$%s$ kg' % sci(Pw / ekg), '只計算了一秒', 'only one second was considered'),
     W('%s kg' % sf(Pw * 60 / (CW * 100 + LV)), '把溫度改變當作 100 °C', 'the temperature change taken as 100 °C')],
    r'每 kg 需 $4200(100-18)+2.26\times10^{6}=%s$ J；每分鐘供給 $3000\times60=1.8\times10^{5}$ J；$m=\dfrac{1.8\times10^{5}}{%s}=%s$ kg。' % (sci(ekg), sci(ekg), sf(r4)),
    r'Energy per kg $=4200(100-18)+2.26\times10^{6}=%s$ J; energy per minute $=3000\times60=1.8\times10^{5}$ J; $m=\dfrac{1.8\times10^{5}}{%s}=%s$ kg.' % (sci(ekg), sci(ekg), sf(r4))))

# ---- MC5 中：微波爐翻熱急凍湯 ----
m, Pm, ef = 0.50, 900, 0.70
E5 = m * (CI * 18 + LF + CW * 60)
t5 = E5 / (Pm * ef) / 60
Q.append(mc(2,
    r'一個 900 W 的微波爐所供給的能量中，有 70\%% 被食物吸收。用它把 0.50 kg、$-18$ °C 的急凍湯加熱至 60 °C，需時多久？急凍湯可當作冰，熔化後當作水。' % () + GZ('ci cw lf'),
    r'70\%% of the energy supplied by a 900 W microwave oven is absorbed by the food. How long does it take to heat 0.50 kg of frozen soup from $-18$ °C to 60 °C? Treat the frozen soup as ice and the melted soup as water.' % () + GE('ci cw lf'),
    '%s min' % sf(t5),
    [W('%s min' % sf(E5 / Pm / 60), '沒有考慮只有 70\\% 能量被吸收', 'the 70\\% absorption was ignored'),
     W('%s min' % sf(m * (CI * 18 + CW * 60) / (Pm * ef) / 60), '漏了熔解所需的潛熱', 'the latent heat of fusion was omitted'),
     W('%s min' % sf(m * (LF + CW * 60) / (Pm * ef) / 60), '漏了冰由 $-18$ °C 升至 0 °C 的一段', 'the warming of ice from $-18$ °C to 0 °C was omitted')],
    r'$E=0.50[2100(18)+3.34\times10^{5}+4200(60)]=%s$ J；吸收功率 $=0.70\times900=630$ W；$t=\dfrac{%s}{630}=%s$ s $=%s$ min。' % (sci(E5), sci(E5), sf(E5 / 630), sf(t5)),
    r'$E=0.50[2100(18)+3.34\times10^{5}+4200(60)]=%s$ J; power absorbed $=0.70\times900=630$ W; $t=\dfrac{%s}{630}=%s$ s $=%s$ min.' % (sci(E5), sci(E5), sf(E5 / 630), sf(t5))))
near(t5, 8.2513, 1e-3)

# ---- MC6 難：由線圖求質量再求 t1 ----
P6 = 420
m6 = P6 * 60 / (CI * 20)
tm = m6 * LF / P6 / 60
t1 = 1.0 + tm
m6w = P6 * 60 / (CW * 20)
Q.append(mc(3,
    r'露營爐以 420 W 的穩定速率把能量傳給鍋內一些 $-20$ °C 的冰。下圖顯示冰的溫度隨時間的變化（不按比例）：冰在 $t=1.0$ min 時到達 0 °C，在 $t=t_1$ 時剛好全部熔化。求 $t_1$。假設沒有能量損失。' + GZ('ci cw lf'),
    r'A camping stove supplies energy at a steady rate of 420 W to some ice at $-20$ °C in a pot. The graph (not to scale) shows how the temperature varies with time: the ice reaches 0 °C at $t=1.0$ min and has just completely melted at $t=t_1$. Find $t_1$. Assume no energy loss.' + GE('ci cw lf'),
    '%s min' % sf(t1),
    [W('%s min' % sf(tm), '這只是熔解所需的時間，沒有加上首 1.0 min', 'this is only the melting time; the first 1.0 min was not added'),
     W('%s min' % sf(1 + m6w * LF / P6 / 60), '求冰的質量時誤用了水的比熱容量', 'the specific heat capacity of water was used to find the mass of ice'),
     W('%s min' % sf(m6w * LF / P6 / 60), '誤用水的比熱容量，又沒有加上首 1.0 min', 'water\'s specific heat capacity used and the first 1.0 min not added')],
    r'首 60 s：$420(60)=m(2100)(20)$，$m=%s$ kg。熔解：$t=\dfrac{%s(3.34\times10^{5})}{420}=%s$ s $=%s$ min；$t_1=1.0+%s=%s$ min。' % (sf(m6, 2), sf(m6, 2), sf(tm * 60), sf(tm), sf(tm), sf(t1)),
    r'First 60 s: $420(60)=m(2100)(20)$, $m=%s$ kg. Melting: $t=\dfrac{%s(3.34\times10^{5})}{420}=%s$ s $=%s$ min; $t_1=1.0+%s=%s$ min.' % (sf(m6, 2), sf(m6, 2), sf(tm * 60), sf(tm), sf(tm), sf(t1)),
    fig_zh=sketch('zh', [(0, -20), (1, 0), (8, 0), (10, 40)], ylabels=[(-20, '$-20$'), (0, '0')], xlab=r'時間 $t$ / min',
                  xticks=[((1, 0), '1.0'), ((8, 0), '$t_1$')], xmax=11),
    fig_en=sketch('en', [(0, -20), (1, 0), (8, 0), (10, 40)], ylabels=[(-20, '$-20$'), (0, '0')], xlab=r'$t$ / min',
                  xticks=[((1, 0), '1.0'), ((8, 0), '$t_1$')], xmax=11)))
near(m6, 0.6)

# ---- MC7 中：製冰機 ----
n7, m7 = 24, 0.015
e7 = m7 * (CW * 18 + LF + CI * 12)
Q.append(mc(2,
    r'製冰機把 24 粒冰的水（每粒 15 g、18 °C）製成 $-12$ °C 的冰。共要從水中移走多少熱？' + GZ('cw ci lf'),
    r'An ice maker turns water for 24 ice cubes (15 g each, at 18 °C) into ice at $-12$ °C. How much heat in total must be removed from the water?' + GE('cw ci lf'),
    r'$%s$ J' % sci(n7 * e7),
    [W(r'$%s$ J' % sci(e7), '只計算了一粒冰', 'only one ice cube was considered'),
     W(r'$%s$ J' % sci(n7 * m7 * (CW * 18 + LF)), '漏了冰由 0 °C 降至 $-12$ °C 的一段', 'the cooling of ice from 0 °C to $-12$ °C was omitted'),
     W(r'$%s$ J' % sci(n7 * m7 * (CW * 18 + LF + CW * 12)), '冰降溫一段誤用了水的比熱容量', 'the specific heat capacity of water was used for the ice')],
    r'總質量 $=24\times0.015=0.36$ kg。$E=0.36[4200(18)+3.34\times10^{5}+2100(12)]=%s$ J。' % sci(n7 * e7),
    r'Total mass $=24\times0.015=0.36$ kg. $E=0.36[4200(18)+3.34\times10^{5}+2100(12)]=%s$ J.' % sci(n7 * e7)))

# ---- MC8 中：冷凍格除冰 ----
m8, P8 = 1.2, 250
t8 = m8 * (CI * 15 + LF) / P8
Q.append(mc(2,
    r'冷凍格的內壁積了 1.2 kg、$-15$ °C 的冰。除冰時，一個 250 W 的除冰電熱器把能量全部傳給冰。冰全部熔成 0 °C 的水需時多久？' + GZ('ci cw lf'),
    r'1.2 kg of ice at $-15$ °C has built up on the inner walls of a freezer. During defrosting, a 250 W defrost heater gives all its energy to the ice. How long does it take for all the ice to become water at 0 °C?' + GE('ci cw lf'),
    '%s min' % sf(t8 / 60),
    [W('%s min' % sf(m8 * LF / P8 / 60), '漏了冰由 $-15$ °C 升至 0 °C 的一段', 'the warming of ice from $-15$ °C to 0 °C was omitted'),
     W('%s min' % sf(m8 * (CW * 15 + LF) / P8 / 60), '冰升溫一段誤用了水的比熱容量', 'the specific heat capacity of water was used for the ice'),
     W('%s min' % sf(t8 / 3600), '時間換算錯誤（多除了 60）', 'wrong time conversion (divided by 60 again)')],
    r'$E=1.2[2100(15)+3.34\times10^{5}]=%s$ J；$t=\dfrac{%s}{250}=%s$ s $=%s$ min。' % (sci(m8 * (CI * 15 + LF)), sci(m8 * (CI * 15 + LF)), sf(t8), sf(t8 / 60)),
    r'$E=1.2[2100(15)+3.34\times10^{5}]=%s$ J; $t=\dfrac{%s}{250}=%s$ s $=%s$ min.' % (sci(m8 * (CI * 15 + LF)), sci(m8 * (CI * 15 + LF)), sf(t8), sf(t8 / 60))))

# ---- MC9 中：判斷題（各段能量比較） ----
assert LF > CW * 79 and LV / LF > 6 and abs(CI * 10 - CW * 5) < 1e-9
Q.append(mc(2,
    r'考慮 1 kg 的冰或水。下列哪些敘述是正確的？\\(1) 把 0 °C 的冰全部熔化所需的能量，多於把 0 °C 的水加熱至 79 °C 所需的能量。\\(2) 把 100 °C 的水全部變成蒸汽所需的能量，是把 0 °C 的冰全部熔化所需能量的 6 倍以上。\\(3) 把冰由 $-10$ °C 加熱至 0 °C 所需的能量，多於把水由 0 °C 加熱至 5 °C 所需的能量。' + GZ('ci cw lf lv'),
    r'Consider 1 kg of ice or water. Which of the following statements are correct?\\(1) The energy needed to melt ice at 0 °C completely is more than that needed to heat water from 0 °C to 79 °C.\\(2) The energy needed to turn water at 100 °C completely into steam is more than 6 times that needed to melt ice at 0 °C completely.\\(3) The energy needed to heat ice from $-10$ °C to 0 °C is more than that needed to heat water from 0 °C to 5 °C.' + GE('ci cw lf lv'),
    st('12'),
    [W(st('2'), '', ''), W(st('13'), '', ''), W(st('123'), '', '')],
    r'(1) $3.34\times10^{5}$ J $>4200(79)=%s$ J，正確。(2) $\dfrac{2.26\times10^{6}}{3.34\times10^{5}}=%s>6$，正確。(3) $2100(10)=4200(5)=21000$ J，兩者相等，錯誤。' % (sci(CW * 79), sf(LV / LF)),
    r'(1) $3.34\times10^{5}$ J $>4200(79)=%s$ J, correct. (2) $\dfrac{2.26\times10^{6}}{3.34\times10^{5}}=%s>6$, correct. (3) $2100(10)=4200(5)=21000$ J, they are equal, so wrong.' % (sci(CW * 79), sf(LV / LF))))

# ---- MC10 中：蒸餾冷凝器 ----
m10 = 0.30
E10 = m10 * (LV + CW * 70)
Q.append(mc(2,
    r'在蒸餾實驗中，100 °C 的蒸汽在冷凝器內凝結，凝結的水離開冷凝器時是 30 °C。收集到 0.30 kg 蒸餾水時，冷凝器的冷卻水共帶走多少熱？' + GZ('cw lv'),
    r'In a distillation, steam at 100 °C condenses in a condenser and the condensed water leaves the condenser at 30 °C. When 0.30 kg of distilled water has been collected, how much heat in total has been carried away by the cooling water of the condenser?' + GE('cw lv'),
    r'$%s$ J' % sci(E10),
    [W(r'$%s$ J' % sci(m10 * LV), '只計凝結，漏了水由 100 °C 冷卻至 30 °C', 'only condensation counted; cooling from 100 °C to 30 °C omitted'),
     W(r'$%s$ J' % sci(m10 * (LV + CW * 100)), '把溫度改變當作 100 °C', 'the temperature change taken as 100 °C'),
     W(r'$%s$ J' % sci(m10 * CW * 70), '漏了凝結放出的潛熱', 'the latent heat of condensation was omitted')],
    r'$E=0.30(2.26\times10^{6})+0.30(4200)(100-30)=%s$ J。' % sci(E10),
    r'$E=0.30(2.26\times10^{6})+0.30(4200)(100-30)=%s$ J.' % sci(E10)))

# ---- MC11 中：電蒸爐 ----
m11, P11, e11, t11 = 0.60, 1000, 0.80, 600
Ea = P11 * e11 * t11
Eh = m11 * CW * 80
mv11 = (Ea - Eh) / LV
Q.append(mc(2,
    r'電蒸爐的水箱有 0.60 kg、20 °C 的水。電熱器的功率是 1000 W，其中 80\%% 的能量被水吸收。開動 10 min 後，水箱內還剩下多少水？' % () + GZ('cw lv'),
    r'The water tank of an electric steamer contains 0.60 kg of water at 20 °C. The heater has a power of 1000 W and 80\%% of its energy is absorbed by the water. How much water is left in the tank after 10 min of operation?' % () + GE('cw lv'),
    '%s kg' % sf(m11 - mv11),
    [W('%s kg' % sf(m11 - (P11 * t11 - Eh) / LV), '沒有考慮只有 80\\% 能量被水吸收', 'the 80\\% absorption was ignored'),
     W('%s kg' % sf(mv11), '這是變成蒸汽的水的質量，不是剩下的水', 'this is the mass of water turned into steam, not the water left'),
     W('%s kg' % sf(m11 - Ea / LV), '漏了水先由 20 °C 升至 100 °C', 'the heating of water from 20 °C to 100 °C first was omitted')],
    r'吸收能量 $=0.80(1000)(600)=%s$ J；升溫用去 $0.60(4200)(80)=%s$ J；餘下 $%s$ J 用來汽化：$m=\dfrac{%s}{2.26\times10^{6}}=%s$ kg；剩下 $0.60-%s=%s$ kg。' % (sci(Ea), sci(Eh), sci(Ea - Eh), sci(Ea - Eh), sf(mv11), sf(mv11), sf(m11 - mv11)),
    r'Energy absorbed $=0.80(1000)(600)=%s$ J; heating uses $0.60(4200)(80)=%s$ J; the remaining $%s$ J vaporizes water: $m=\dfrac{%s}{2.26\times10^{6}}=%s$ kg; water left $=0.60-%s=%s$ kg.' % (sci(Ea), sci(Eh), sci(Ea - Eh), sci(Ea - Eh), sf(mv11), sf(mv11), sf(m11 - mv11))))

# ---- MC12 中：有散熱的電熱水壺 ----
P12, loss = 2200, 200
E12 = 1.0 * CW * 85 + 0.20 * LV
Q.append(mc(2,
    r'一個 2200 W 的電熱水壺盛有 1.0 kg、15 °C 的水，自動開關失靈。加熱期間，水壺以 200 W 的平均速率把熱散失到周圍。由開始加熱計，要多久才有 0.20 kg 的水變成蒸汽？' + GZ('cw lv'),
    r'A 2200 W electric kettle contains 1.0 kg of water at 15 °C and its automatic switch is faulty. During heating, the kettle loses heat to the surroundings at an average rate of 200 W. From the start of heating, how long does it take for 0.20 kg of the water to become steam?' + GE('cw lv'),
    '%s min' % sf(E12 / (P12 - loss) / 60),
    [W('%s min' % sf(E12 / P12 / 60), '沒有減去散失的 200 W', 'the 200 W loss was not subtracted'),
     W('%s min' % sf(E12 / (P12 + loss) / 60), '把散失的功率加上去而不是減去', 'the 200 W loss was added instead of subtracted'),
     W('%s min' % sf(0.20 * LV / (P12 - loss) / 60), '漏了水由 15 °C 升至 100 °C 的一段', 'the heating of water from 15 °C to 100 °C was omitted')],
    r'$E=1.0(4200)(85)+0.20(2.26\times10^{6})=%s$ J；有效功率 $=2200-200=2000$ W；$t=%s$ s $=%s$ min。' % (sci(E12), sf(E12 / 2000), sf(E12 / 2000 / 60)),
    r'$E=1.0(4200)(85)+0.20(2.26\times10^{6})=%s$ J; useful power $=2200-200=2000$ W; $t=%s$ s $=%s$ min.' % (sci(E12), sf(E12 / 2000), sf(E12 / 2000 / 60))))

# ---- MC13 難：冷凍格由降溫時間推算 ----
m13, t13 = 0.50, 12 * 60
R13 = m13 * CW * 25 / t13
tt13 = m13 * (LF + CI * 10) / R13 / 60
Q.append(mc(3,
    r'把一盤 0.50 kg、25 °C 的水放入冷凍格，冷凍格以穩定的速率從水中移走熱。水用了 12 min 冷卻至 0 °C。之後還要多久，水才會全部變成 $-10$ °C 的冰？' + GZ('cw ci lf'),
    r'A tray of 0.50 kg of water at 25 °C is put into a freezer, which removes heat from it at a steady rate. The water takes 12 min to cool to 0 °C. How much longer does it take for all the water to become ice at $-10$ °C?' + GE('cw ci lf'),
    '%s min' % sf(tt13),
    [W('%s min' % sf(m13 * LF / R13 / 60), '漏了冰由 0 °C 降至 $-10$ °C 的一段', 'the cooling of ice from 0 °C to $-10$ °C was omitted'),
     W('%s min' % sf(m13 * (LF + CW * 10) / R13 / 60), '冰降溫一段誤用了水的比熱容量', 'the specific heat capacity of water was used for the ice'),
     W('%s min' % sf(tt13 + 12), '答案多加了首 12 min（題目問「之後」所需時間）', 'the first 12 min was added (the question asks for the time after that)')],
    r'移走熱的速率 $=\dfrac{0.50(4200)(25)}{720}=%s$ W。之後：$E=0.50[3.34\times10^{5}+2100(10)]=%s$ J，$t=\dfrac{%s}{%s}=%s$ s $=%s$ min。' % (sf(R13), sci(m13 * (LF + CI * 10)), sci(m13 * (LF + CI * 10)), sf(R13), sf(tt13 * 60), sf(tt13)),
    r'Rate of heat removal $=\dfrac{0.50(4200)(25)}{720}=%s$ W. Afterwards: $E=0.50[3.34\times10^{5}+2100(10)]=%s$ J, $t=\dfrac{%s}{%s}=%s$ s $=%s$ min.' % (sf(R13), sci(m13 * (LF + CI * 10)), sci(m13 * (LF + CI * 10)), sf(R13), sf(tt13 * 60), sf(tt13))))
near(tt13, 40.57, 1e-3)

# ---- MC14 易：蠟燭 ----
m14, c14, l14 = 0.30, 2200, 1.8e5
E14 = m14 * (c14 * 35 + l14)
Q.append(mc(1,
    r'製作蠟燭時，把 0.30 kg、25 °C 的固態蠟加熱至其熔點 60 °C，並令它全部熔化。蠟吸收多少能量？\\已知：固態蠟的比熱容量 $=2200$ J kg$^{-1}$ °C$^{-1}$；蠟的熔解比潛熱 $=1.8\times10^{5}$ J kg$^{-1}$。',
    r'In candle making, 0.30 kg of solid wax at 25 °C is heated to its melting point of 60 °C and then melted completely. How much energy does the wax absorb?\\Given: specific heat capacity of solid wax $=2200$ J kg$^{-1}$ °C$^{-1}$; specific latent heat of fusion of wax $=1.8\times10^{5}$ J kg$^{-1}$.',
    r'$%s$ J' % sci(E14),
    [W(r'$%s$ J' % sci(m14 * c14 * 35), '漏了熔解所需的潛熱', 'the latent heat of fusion was omitted'),
     W(r'$%s$ J' % sci(m14 * l14), '漏了升溫至 60 °C 的一段', 'the heating to 60 °C was omitted'),
     W(r'$%s$ J' % sci(m14 * (c14 * 60 + l14)), '把溫度改變當作 60 °C', 'the temperature change taken as 60 °C')],
    r'$E=0.30(2200)(60-25)+0.30(1.8\times10^{5})=%s$ J。' % sci(E14),
    r'$E=0.30(2200)(60-25)+0.30(1.8\times10^{5})=%s$ J.' % sci(E14)))

# ---- MC15 中：調溫朱古力求比潛熱 ----
E15 = 800 * 300
l15 = E15 - 1.0 * 1600 * 20
Q.append(mc(2,
    r'一個 800 W 的加熱器用 5.0 min 把 1.0 kg、25 °C 的固態朱古力加熱至 45 °C。朱古力在 34 °C 熔化，45 °C 時已全部熔化。固態及液態朱古力的比熱容量都是 1600 J kg$^{-1}$ °C$^{-1}$。假設加熱器的能量全部被朱古力吸收，朱古力的熔解比潛熱是多少？',
    r'An 800 W heater takes 5.0 min to heat 1.0 kg of solid chocolate from 25 °C to 45 °C. The chocolate melts at 34 °C and has completely melted at 45 °C. The specific heat capacity of both solid and liquid chocolate is 1600 J kg$^{-1}$ °C$^{-1}$. Assuming all the energy from the heater is absorbed by the chocolate, what is the specific latent heat of fusion of the chocolate?',
    r'$%s$ J kg$^{-1}$' % sci(l15),
    [W(r'$%s$ J kg$^{-1}$' % sci(E15), '沒有減去升溫所需的能量', 'the energy for the temperature rise was not subtracted'),
     W(r'$%s$ J kg$^{-1}$' % sci(E15 - 1600 * 9), '只減去固態由 25 °C 升至 34 °C 一段的升溫能量，漏了液態由 34 °C 升至 45 °C 一段', 'only the heating of the solid from 25 °C to 34 °C was subtracted; the heating of the liquid from 34 °C to 45 °C was omitted'),
     W(r'$%s$ J kg$^{-1}$' % sci(E15 - 1600 * 45), '把溫度改變當作 45 °C', 'the temperature change taken as 45 °C')],
    r'供給能量 $=800(5.0\times60)=%s$ J；升溫（固態 25→34 °C 及液態 34→45 °C）共 $1.0(1600)(20)=32000$ J；$l=\dfrac{%s-32000}{1.0}=%s$ J kg$^{-1}$。' % (sci(E15), sci(E15), sci(l15)),
    r'Energy supplied $=800(5.0\times60)=%s$ J; heating (solid 25→34 °C and liquid 34→45 °C) needs $1.0(1600)(20)=32000$ J in total; $l=\dfrac{%s-32000}{1.0}=%s$ J kg$^{-1}$.' % (sci(E15), sci(E15), sci(l15))))

# ---- MC16 難：比例推算 ----
tp = 4.0
tt16 = tp * (CI * 10 + LF + CW * 40) / LF
Q.append(mc(3,
    r'一個功率恆定的電熱器加熱一些 $-10$ °C 的雪。雪在 0 °C 熔化的過程維持了 4.0 min。由開始加熱計，要多久雪水才升至 40 °C？假設沒有能量損失。' + GZ('ci cw lf'),
    r'A heater of constant power heats some snow at $-10$ °C. The melting of the snow at 0 °C lasts 4.0 min. From the start of heating, how long does it take for the melted snow to reach 40 °C? Assume no energy loss.' + GE('ci cw lf'),
    '%s min' % sf(tt16),
    [W('%s min' % sf(tp * (LF + CW * 40) / LF), '漏了雪由 $-10$ °C 升至 0 °C 的一段', 'the warming of snow from $-10$ °C to 0 °C was omitted'),
     W('%s min' % sf(tp * (CW * 10 + LF + CW * 40) / LF), '雪升溫一段誤用了水的比熱容量', 'the specific heat capacity of water was used for the snow'),
     W('%s min' % sf(tp * (CI * 10 + CW * 40) / LF), '漏了熔解所需的 4.0 min', 'the 4.0 min for melting was left out')],
    r'時間與能量成正比：$\dfrac{t}{4.0}=\dfrac{2100(10)+3.34\times10^{5}+4200(40)}{3.34\times10^{5}}$，$t=%s$ min。（不需知道雪的質量和電熱器的功率。）' % sf(tt16),
    r'Time is proportional to energy: $\dfrac{t}{4.0}=\dfrac{2100(10)+3.34\times10^{5}+4200(40)}{3.34\times10^{5}}$, $t=%s$ min. (The mass of snow and the power of the heater are not needed.)' % sf(tt16)))
near(tt16, 6.263, 1e-3)

# ---- MC17 易：桑拿熱石 ----
m17 = 0.25
E17 = m17 * (CW * 80 + LV)
Q.append(mc(1,
    r'在桑拿浴室內，把 0.25 kg、20 °C 的水倒在熱石上，水全部變成 100 °C 的蒸汽。水從熱石吸收多少能量？' + GZ('cw lv'),
    r'In a sauna, 0.25 kg of water at 20 °C is poured onto hot stones and all of it becomes steam at 100 °C. How much energy does the water absorb from the stones?' + GE('cw lv'),
    r'$%s$ J' % sci(E17),
    [W(r'$%s$ J' % sci(m17 * LV), '只計汽化，漏了水由 20 °C 升至 100 °C', 'only vaporization counted; heating from 20 °C to 100 °C omitted'),
     W(r'$%s$ J' % sci(m17 * CW * 80), '漏了汽化所需的潛熱', 'the latent heat of vaporization was omitted'),
     W(r'$%s$ J' % sci(m17 * (CW * 100 + LV)), '把溫度改變當作 100 °C', 'the temperature change taken as 100 °C')],
    r'$E=0.25(4200)(80)+0.25(2.26\times10^{6})=%s$ J。' % sci(E17),
    r'$E=0.25(4200)(80)+0.25(2.26\times10^{6})=%s$ J.' % sci(E17)))

# ---------------- multi SQ ----------------
# SQ1 易：露營熔雪（略圖）
m1, P1 = 0.50, 700
Em1 = m1 * LF
pts1 = [(0, -10), (0.6, 0), (4.6, 0), (8.6, 100), (11, 100)]
let1 = [(0, -10, 'P', 'right'), (0.6, 0, 'Q', 'above left'), (4.6, 0, 'R', 'below right'), (8.6, 100, 'S', 'above left')]
Q.append(sq(1,
    r'露營時，一名學生用爐加熱鍋內 0.50 kg、$-10$ °C 的雪，爐以 700 W 的穩定速率把能量傳給雪（及雪水）。下圖顯示溫度隨時間的變化（不按比例）。假設沒有其他能量損失。' + GZ('ci cw lf'),
    r'While camping, a student heats 0.50 kg of snow at $-10$ °C in a pot. The stove supplies energy to the snow (and the melted snow) at a steady rate of 700 W. The graph (not to scale) shows how the temperature varies with time. Assume no other energy loss.' + GE('ci cw lf'),
    [P(1, 1, r'在哪一段時間內，鍋內同時有冰和水？', r'During which part of the graph do ice and water coexist in the pot?',
       r'QR \quad 1', r'QR \quad 1', '1'),
     P(2, 3, r'求在 QR 段內雪吸收的能量。', r'Find the energy absorbed by the snow during QR.',
       r'$E=ml_f=0.50(3.34\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % sci(Em1),
       r'$E=ml_f=0.50(3.34\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % sci(Em1), '1M+1A'),
     P(2, 3, r'求 QR 段所需的時間。', r'Find the time taken for QR.',
       r'$t=\dfrac{%s}{700}$ \quad 1M\\$=%s$ s \quad 1A' % (sci(Em1), sf(Em1 / P1)),
       r'$t=\dfrac{%s}{700}$ \quad 1M\\$=%s$ s \quad 1A' % (sci(Em1), sf(Em1 / P1)), '1M+1A'),
     P(1, 2, r'解釋為何 PQ 段比 RS 段斜。', r'Explain why PQ is steeper than RS.',
       r'冰的比熱容量比水的小，吸收相同的能量時，冰的溫度上升得較多。 \quad 1',
       r'Ice has a smaller specific heat capacity than water, so for the same energy absorbed its temperature rises more. \quad 1', '1')],
    fig_zh=sketch('zh', pts1, ylabels=[(-10, '$-10$'), (100, '100')], letters=let1),
    fig_en=sketch('en', pts1, ylabels=[(-10, '$-10$'), (100, '100')], letters=let1)))

# SQ2 中：冰條（表）
n2, m2, c_l, fp, l2, c_s, Tf, P2 = 8, 0.060, 3800, -2, 2.8e5, 1900, -16, 60
e2 = m2 * (c_l * (22 - fp) + l2 + c_s * (fp - Tf))
t2 = n2 * e2 / P2
rz = [['冰條漿的數據', ''], ['液態時的比熱容量', r'3800 J kg$^{-1}$ °C$^{-1}$'], ['凝固點', '$-2$ °C'],
      ['熔解比潛熱', r'$2.8\times10^{5}$ J kg$^{-1}$'], ['固態時的比熱容量', r'1900 J kg$^{-1}$ °C$^{-1}$']]
re_ = [['Data of the ice-lolly mix', ''], ['specific heat capacity (liquid)', r'3800 J kg$^{-1}$ °C$^{-1}$'], ['freezing point', '$-2$ °C'],
       ['specific latent heat of fusion', r'$2.8\times10^{5}$ J kg$^{-1}$'], ['specific heat capacity (solid)', r'1900 J kg$^{-1}$ °C$^{-1}$']]
Q.append(sq(2,
    r'一名學生製作 8 條冰條，每條有 60 g、22 °C 的冰條漿。冰條漿放入冷凍格後，最後變成 $-16$ °C 的冰條。冷凍格以 60 W 的穩定速率從冰條漿移走熱。冰條漿的數據見下表。',
    r'A student makes 8 ice lollies, each from 60 g of mix at 22 °C. The mix is put into a freezer and finally becomes ice lollies at $-16$ °C. The freezer removes heat from the mix at a steady rate of 60 W. The data of the mix are shown in the table.',
    [P(3, 4, r'求從一條冰條移走的熱。', r'Find the heat removed from one ice lolly.',
       r'$0.060(3800)[22-(-2)]+0.060(2.8\times10^{5})$ \quad 1M\\$+0.060(1900)[-2-(-16)]$ \quad 1M\\$=%s$ J \quad 1A' % sci(e2),
       r'$0.060(3800)[22-(-2)]+0.060(2.8\times10^{5})$ \quad 1M\\$+0.060(1900)[-2-(-16)]$ \quad 1M\\$=%s$ J \quad 1A' % sci(e2), '1M+1M+1A'),
     P(2, 3, r'求 8 條冰條全部變成 $-16$ °C 所需的時間，以 min 為單位。', r'Find the time needed for all 8 lollies to reach $-16$ °C, in min.',
       r'$t=\dfrac{8\times%s}{60}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sci(e2), sf(t2), sf(t2 / 60)),
       r'$t=\dfrac{8\times%s}{60}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sci(e2), sf(t2), sf(t2 / 60)), '1M+1A'),
     P(2, 3, r'冰條漿在凝固期間，冷凍格一直從它移走熱，但它的溫度保持在 $-2$ °C。用分子的觀點解釋。',
       r'While the mix is freezing, the freezer keeps removing heat from it, but its temperature stays at $-2$ °C. Explain in terms of molecules.',
       r'凝固時分子互相靠近，分子勢能減少，放出的能量（潛熱）被移走。 \quad 1\\分子的平均動能不變，所以溫度不變。 \quad 1',
       r'On freezing, the molecules move closer together and their potential energy decreases; the energy released (latent heat) is removed. \quad 1\\The average kinetic energy of the molecules is unchanged, so the temperature is unchanged. \quad 1', '1+1')],
    **tabs(rz, re_, [4.4, 3.0])))
near(e2, 23868)

# SQ3 難：方格線圖求功率、c_冰
m3 = 0.30
P3 = m3 * LF / 240
c3 = P3 * 30 / (m3 * 20)
tb3 = m3 * LV / P3
assert abs(m3 * CW * 100 / P3 / 60 - 5.0) < 0.05
pts3 = [(0, -20), (0.5, 0), (4.5, 0), (9.5, 100), (10, 100)]
Q.append(sq(3,
    r'一個浸沒式電熱器加熱 0.30 kg、$-20$ °C 的冰，下圖顯示溫度隨時間的變化。電熱器的功率恆定，其能量全部被冰（或水）吸收。' + GZ('cw lv'),
    r'An immersion heater heats 0.30 kg of ice at $-20$ °C. The graph shows how the temperature varies with time. The heater has a constant power and all its energy is absorbed by the ice (or water).' + GE('cw lv'),
    [P(2, 3, r'已知冰的熔解比潛熱是 $3.34\times10^{5}$ J kg$^{-1}$。利用線圖求電熱器的功率。',
       r'The specific latent heat of fusion of ice is $3.34\times10^{5}$ J kg$^{-1}$. Use the graph to find the power of the heater.',
       r'熔解時間 $=4.5-0.5=4.0$ min $=240$ s \quad 1M\\$P=\dfrac{0.30(3.34\times10^{5})}{240}=%s$ W \quad 1A' % sf(P3),
       r'Melting time $=4.5-0.5=4.0$ min $=240$ s \quad 1M\\$P=\dfrac{0.30(3.34\times10^{5})}{240}=%s$ W \quad 1A' % sf(P3), '1M+1A'),
     P(2, 3, r'利用線圖估算冰的比熱容量。', r'Use the graph to estimate the specific heat capacity of ice.',
       r'冰由 $-20$ °C 升至 0 °C 需時 0.5 min $=30$ s \quad 1M\\$c=\dfrac{%s\times30}{0.30\times20}=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % (sf(P3), sci(c3)),
       r'Ice warms from $-20$ °C to 0 °C in 0.5 min $=30$ s \quad 1M\\$c=\dfrac{%s\times30}{0.30\times20}=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % (sf(P3), sci(c3)), '1M+1A'),
     P(2, 3, r'水在 $t=9.5$ min 時開始沸騰。若繼續加熱，再要多少分鐘水才全部煲乾？',
       r'The water starts to boil at $t=9.5$ min. If heating continues, how many more minutes does it take for all the water to boil away?',
       r'$t=\dfrac{0.30(2.26\times10^{6})}{%s}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(P3), sf(tb3), sf(tb3 / 60)),
       r'$t=\dfrac{0.30(2.26\times10^{6})}{%s}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(P3), sf(tb3), sf(tb3 / 60)), '1M+1A'),
     P(2, 3, r'線圖中冰升溫的一段比水升溫的一段斜得多。解釋原因。',
       r'The part of the graph for the ice warming up is much steeper than that for the water warming up. Explain why.',
       r'兩段的質量和吸熱速率相同。 \quad 1\\冰的比熱容量約為水的一半，每秒溫度上升較多，所以較斜。 \quad 1',
       r'The mass and the rate of heat absorption are the same in both parts. \quad 1\\The specific heat capacity of ice is about half that of water, so its temperature rises more per second, giving a steeper line. \quad 1', '1+1')],
    **figs(curve, pts3, 10, 0.5, -20, 100, 10, c=0.45, xt=2, yt=2)))

# SQ4 中：蒸汽除牆紙機
P4, e4, m4 = 2000, 0.85, 3.0
Pu4 = P4 * e4
t4a = m4 * CW * 80 / Pu4
r4 = Pu4 * 60 / LV
t4c = t4a / 60 + m4 / r4
Q.append(sq(2,
    r'一部蒸汽除牆紙機的電熱器功率為 2.0 kW，其中 85\%% 的能量被水吸收。水箱盛有 3.0 kg、20 °C 的水。' % () + GZ('cw lv'),
    r'A steam wallpaper stripper has a heater of power 2.0 kW, and 85\%% of its energy is absorbed by the water. The tank holds 3.0 kg of water at 20 °C.' % () + GE('cw lv'),
    [P(2, 3, r'求水開始沸騰所需的時間，以 min 為單位。', r'Find the time taken for the water to start boiling, in min.',
       r'$t=\dfrac{3.0(4200)(80)}{0.85\times2000}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(t4a), sf(t4a / 60)),
       r'$t=\dfrac{3.0(4200)(80)}{0.85\times2000}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(t4a), sf(t4a / 60)), '1M+1A'),
     P(2, 3, r'水沸騰後，求每分鐘產生的蒸汽質量。', r'After the water boils, find the mass of steam produced per minute.',
       r'$m=\dfrac{1700\times60}{2.26\times10^{6}}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(r4),
       r'$m=\dfrac{1700\times60}{2.26\times10^{6}}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(r4), '1M+1A'),
     P(2, 3, r'由開始加熱計，水箱要多少分鐘才會煲乾？', r'From the start of heating, after how many minutes does the tank boil dry?',
       r'沸騰時間 $=\dfrac{3.0}{%s}=%s$ min \quad 1M\\總時間 $=%s+%s=%s$ min \quad 1A' % (sf(r4), sf(m4 / r4), sf(t4a / 60), sf(m4 / r4), sf(t4c)),
       r'Boiling time $=\dfrac{3.0}{%s}=%s$ min \quad 1M\\Total time $=%s+%s=%s$ min \quad 1A' % (sf(r4), sf(m4 / r4), sf(t4a / 60), sf(m4 / r4), sf(t4c)), '1M+1A')]))

# SQ5 難：冷凍格有熱漏入
Pc5, Pl5, m5 = 90, 15, 0.80
Pn5 = Pc5 - Pl5
Ea, Eb, Ec = m5 * CW * 25, m5 * LF, m5 * CI * 18
t5 = (Ea + Eb + Ec) / Pn5
Q.append(sq(3,
    r'把 0.80 kg、25 °C 的水放入冷凍格，最後變成 $-18$ °C 的冰。冷凍格的製冷系統以 90 W 的速率從水（或冰）移走熱，但同時有熱以 15 W 的速率由外面漏入並被水（或冰）吸收。' + GZ('cw ci lf'),
    r'0.80 kg of water at 25 °C is put into a freezer and finally becomes ice at $-18$ °C. The cooling system removes heat from the water (or ice) at 90 W, but at the same time heat leaks in from outside at 15 W and is absorbed by the water (or ice).' + GE('cw ci lf'),
    [P(1, 1, r'求水（或冰）淨失去熱的速率。', r'Find the net rate at which the water (or ice) loses heat.',
       r'$90-15=75$ W \quad 1A', r'$90-15=75$ W \quad 1A', '1A'),
     P(3, 4, r'分別求以下各階段要移走的熱：(i) 水由 25 °C 冷卻至 0 °C；(ii) 水在 0 °C 凝固；(iii) 冰由 0 °C 冷卻至 $-18$ °C。',
       r'Find the heat to be removed in each stage: (i) water cools from 25 °C to 0 °C; (ii) water freezes at 0 °C; (iii) ice cools from 0 °C to $-18$ °C.',
       r'(i) $0.80(4200)(25)=%s$ J \quad 1A\\(ii) $0.80(3.34\times10^{5})=%s$ J \quad 1A\\(iii) $0.80(2100)(18)=%s$ J \quad 1A' % (sci(Ea), sci(Eb), sci(Ec)),
       r'(i) $0.80(4200)(25)=%s$ J \quad 1A\\(ii) $0.80(3.34\times10^{5})=%s$ J \quad 1A\\(iii) $0.80(2100)(18)=%s$ J \quad 1A' % (sci(Ea), sci(Eb), sci(Ec)), '1A+1A+1A'),
     P(2, 3, r'求總共所需的時間，以 h 為單位。', r'Find the total time needed, in h.',
       r'$t=\dfrac{%s}{75}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sci(Ea + Eb + Ec), sf(t5), sf(t5 / 3600)),
       r'$t=\dfrac{%s}{75}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sci(Ea + Eb + Ec), sf(t5), sf(t5 / 3600)), '1M+1A'),
     P(1, 2, r'解釋為何不應把很熱的食物直接放入冷凍格。', r'Explain why very hot food should not be put directly into the freezer.',
       r'冷凍格要移走額外的熱，令格內其他食物的溫度上升（可能部分解凍）。 \quad 1',
       r'The freezer has to remove extra heat, which raises the temperature of other food in it (which may partly thaw). \quad 1', '1')]))
near(t5, 5085.87, 1e-3)

# SQ6 易：煮牛油（表）
m6b, cs6, mp6, l6, cl6, P6 = 0.20, 2500, 32, 2.0e5, 2200, 300
E6a = m6b * cs6 * (mp6 - 5)
E6b = m6b * l6
E6c = m6b * cl6 * (40 - mp6)
t6 = (E6a + E6b + E6c) / P6
rz = [['某牛油的數據', ''], ['熔點', '32 °C'], ['固態時的比熱容量', r'2500 J kg$^{-1}$ °C$^{-1}$'],
      ['熔解比潛熱', r'$2.0\times10^{5}$ J kg$^{-1}$'], ['液態時的比熱容量', r'2200 J kg$^{-1}$ °C$^{-1}$']]
re_ = [['Data of a type of butter', ''], ['melting point', '32 °C'], ['specific heat capacity (solid)', r'2500 J kg$^{-1}$ °C$^{-1}$'],
       ['specific latent heat of fusion', r'$2.0\times10^{5}$ J kg$^{-1}$'], ['specific heat capacity (liquid)', r'2200 J kg$^{-1}$ °C$^{-1}$']]
Q.append(sq(1,
    r'焗蛋糕前，把 0.20 kg、5 °C 的牛油（剛從雪櫃取出）放在鍋中加熱，直至變成 40 °C 的液態牛油。鍋以 300 W 的速率把能量傳給牛油。牛油的數據見下表。',
    r'Before baking a cake, 0.20 kg of butter at 5 °C (just taken out of the refrigerator) is heated in a pan until it becomes liquid butter at 40 °C. The pan supplies energy to the butter at a rate of 300 W. The data of the butter are shown in the table.',
    [P(2, 3, r'求固態牛油由 5 °C 升至熔點所需的能量。', r'Find the energy needed to heat the solid butter from 5 °C to its melting point.',
       r'$0.20(2500)(32-5)$ \quad 1M\\$=%s$ J \quad 1A' % sf(E6a), r'$0.20(2500)(32-5)$ \quad 1M\\$=%s$ J \quad 1A' % sf(E6a), '1M+1A'),
     P(1, 2, r'求牛油全部熔化所需的能量。', r'Find the energy needed to melt all the butter.',
       r'$0.20(2.0\times10^{5})=%s$ J \quad 1A' % sci(E6b), r'$0.20(2.0\times10^{5})=%s$ J \quad 1A' % sci(E6b), '1A'),
     P(1, 2, r'求液態牛油由熔點升至 40 °C 所需的能量。', r'Find the energy needed to heat the liquid butter from its melting point to 40 °C.',
       r'$0.20(2200)(40-32)=%s$ J \quad 1A' % sf(E6c), r'$0.20(2200)(40-32)=%s$ J \quad 1A' % sf(E6c), '1A'),
     P(2, 3, r'求整個過程所需的時間。', r'Find the time needed for the whole process.',
       r'$t=\dfrac{%s+%s+%s}{300}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(E6a), sf(E6b), sf(E6c), sf(t6)),
       r'$t=\dfrac{%s+%s+%s}{300}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(E6a), sf(E6b), sf(E6c), sf(t6)), '1M+1A')],
    **tabs(rz, re_, [4.4, 3.0])))

# SQ7 中：θ–Q 線圖
m7 = 0.10
QA, QB = m7 * CI * 40 / 1000, m7 * CI * 40 / 1000 + m7 * LF / 1000
QC = QB + m7 * CW * 50 / 1000
pts7 = [(0, -40), (QA, 0), (QB, 0), (QC, 50)]
lab7 = [(QA, 0, 'A', 'above left'), (QB, 0, 'B', 'below right'), (QC, 50, 'C', 'above left')]
Q.append(sq(2,
    r'把 0.10 kg、$-40$ °C 的冰加熱。下圖顯示溫度 $\theta$ 隨冰（或水）吸收的能量 $Q$ 的變化。在 A、B、C 三點，$Q$ 分別是 %s kJ、%s kJ 和 %s kJ。' % (sf(QA, 2), sf(QB, 3), sf(QC, 3)),
    r'0.10 kg of ice at $-40$ °C is heated. The graph shows how the temperature $\theta$ varies with the energy $Q$ absorbed by the ice (or water). At points A, B and C, $Q$ is %s kJ, %s kJ and %s kJ respectively.' % (sf(QA, 2), sf(QB, 3), sf(QC, 3)),
    [P(1, 1, r'線圖中哪一段表示冰正在熔化？', r'Which part of the graph shows the ice melting?', r'AB \quad 1', r'AB \quad 1', '1'),
     P(2, 3, r'利用線圖求冰的熔解比潛熱。', r'Use the graph to find the specific latent heat of fusion of ice.',
       r'熔解吸收 $%s-%s=%s$ kJ \quad 1M\\$l_f=\dfrac{%s\times10^{3}}{0.10}=%s$ J kg$^{-1}$ \quad 1A' % (sf(QB, 3), sf(QA, 2), sf(QB - QA, 3), sf(QB - QA, 3), sci(LF)),
       r'Energy for melting $=%s-%s=%s$ kJ \quad 1M\\$l_f=\dfrac{%s\times10^{3}}{0.10}=%s$ J kg$^{-1}$ \quad 1A' % (sf(QB, 3), sf(QA, 2), sf(QB - QA, 3), sf(QB - QA, 3), sci(LF)), '1M+1A'),
     P(2, 3, r'利用線圖求冰的比熱容量。', r'Use the graph to find the specific heat capacity of ice.',
       r'$c=\dfrac{%s\times10^{3}}{0.10\times40}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % (sf(QA, 2), sf(CI)),
       r'$c=\dfrac{%s\times10^{3}}{0.10\times40}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % (sf(QA, 2), sf(CI)), '1M+1A'),
     P(2, 3, r'利用線圖求水的比熱容量，並由此解釋為何 BC 段比 OA 段平。',
       r'Use the graph to find the specific heat capacity of water, and hence explain why BC is less steep than OA.',
       r'$c_\text{水}=\dfrac{(%s-%s)\times10^{3}}{0.10\times50}=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A\\水的比熱容量較大，吸收相同能量時溫度上升較少，所以 BC 段較平。 \quad 1' % (sf(QC, 3), sf(QB, 3), sf(CW)),
       r'$c_\text{water}=\dfrac{(%s-%s)\times10^{3}}{0.10\times50}=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A\\Water has a larger specific heat capacity, so its temperature rises less for the same energy absorbed; BC is less steep. \quad 1' % (sf(QC, 3), sf(QB, 3), sf(CW)), '1A+1')],
    fig_zh=curve('zh', pts7, 65, 5, -40, 60, 10, c=0.42, xt=2, yt=2, labs=lab7, xl=r'吸收的能量 $Q$ / kJ'),
    fig_en=curve('en', pts7, 65, 5, -40, 60, 10, c=0.42, xt=2, yt=2, labs=lab7, xl=r'energy absorbed $Q$ / kJ')))

# SQ8 中：結冰的水管
m8, P8, e8 = 0.60, 350, 0.60
Pu8 = P8 * e8
t8a = m8 * CI * 6 / Pu8
t8b = m8 * LF / Pu8
Q.append(sq(2,
    r'寒冷的晚上，一段戶外水管內的水結成 0.60 kg、$-6$ °C 的冰。用一支 350 W 的熱風槍吹向水管，只有 60\%% 的能量被冰（或冰熔成的水）吸收。' % () + GZ('ci lf'),
    r'On a cold night, the water in an outdoor pipe freezes into 0.60 kg of ice at $-6$ °C. A 350 W heat gun is used to blow hot air at the pipe, and only 60\%% of its energy is absorbed by the ice (or the melted water).' % () + GE('ci lf'),
    [P(1, 1, r'求冰吸收能量的速率。', r'Find the rate at which the ice absorbs energy.', r'$0.60\times350=%s$ W \quad 1A' % sf(Pu8), r'$0.60\times350=%s$ W \quad 1A' % sf(Pu8), '1A'),
     P(2, 3, r'求冰開始熔化所需的時間。', r'Find the time taken for the ice to start melting.',
       r'$t=\dfrac{0.60(2100)(6)}{%s}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(Pu8), sf(t8a)),
       r'$t=\dfrac{0.60(2100)(6)}{%s}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(Pu8), sf(t8a)), '1M+1A'),
     P(2, 3, r'冰開始熔化後，還要多少分鐘才全部熔化？', r'After the ice starts melting, how many more minutes does it take to melt completely?',
       r'$t=\dfrac{0.60(3.34\times10^{5})}{%s}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(Pu8), sf(t8b), sf(t8b / 60)),
       r'$t=\dfrac{0.60(3.34\times10^{5})}{%s}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(Pu8), sf(t8b), sf(t8b / 60)), '1M+1A'),
     P(1, 2, r'解釋為何 (c) 的時間遠長於 (b) 的時間。', r'Explain why the time in (c) is much longer than that in (b).',
       r'熔解所需的潛熱（$ml_f$）遠大於冰升溫 6 °C 所需的能量（$mc\Delta T$）。 \quad 1',
       r'The latent heat needed for melting ($ml_f$) is much larger than the energy needed to warm the ice by 6 °C ($mc\Delta T$). \quad 1', '1')]))

# SQ9 難：比例分配時間（略圖）
eA, eB, eC, eD = CI * 10, LF, CW * 100, LV
tot = eA + eB + eC + eD
pts9 = [(0, -10), (1, 0), (5, 0), (9, 100), (14, 100)]
let9 = [(0, -10, 'P', 'right'), (1, 0, 'Q', 'above left'), (5, 0, 'R', 'below right'), (9, 100, 'S', 'above left'), (14, 100, 'T', 'above')]
Q.append(sq(3,
    r'一個功率恆定的電熱器把一些 $-10$ °C 的冰加熱，直至全部變成 100 °C 的蒸汽，共需 30 min。下圖顯示溫度隨時間的變化（不按比例）。假設沒有能量損失。' + GZ('ci cw lf lv'),
    r'A heater of constant power heats some ice at $-10$ °C until all of it has become steam at 100 °C. The whole process takes 30 min. The graph (not to scale) shows how the temperature varies with time. Assume no energy loss.' + GE('ci cw lf lv'),
    [P(2, 3, r'求把每 kg 冰由 $-10$ °C 變成 100 °C 的蒸汽所需的總能量。', r'Find the total energy needed to change each kg of ice at $-10$ °C into steam at 100 °C.',
       r'$2100(10)+3.34\times10^{5}+4200(100)+2.26\times10^{6}$ \quad 1M\\$=%s$ J \quad 1A' % sci(tot),
       r'$2100(10)+3.34\times10^{5}+4200(100)+2.26\times10^{6}$ \quad 1M\\$=%s$ J \quad 1A' % sci(tot), '1M+1A'),
     P(2, 3, r'求 QR 段和 ST 段各需多少分鐘。', r'Find the time taken for QR and for ST, in minutes.',
       r'QR：$30\times\dfrac{3.34\times10^{5}}{%s}=%s$ min \quad 1M+1A\\ST：$30\times\dfrac{2.26\times10^{6}}{%s}=%s$ min' % (sci(tot), sf(30 * eB / tot), sci(tot), sf(30 * eD / tot)),
       r'QR: $30\times\dfrac{3.34\times10^{5}}{%s}=%s$ min \quad 1M+1A\\ST: $30\times\dfrac{2.26\times10^{6}}{%s}=%s$ min' % (sci(tot), sf(30 * eB / tot), sci(tot), sf(30 * eD / tot)), '1M+1A'),
     P(1, 2, r'解釋為何 ST 段需時最長。', r'Explain why ST takes the longest time.',
       r'水的汽化比潛熱遠大於其他各段每 kg 所需的能量（電熱器功率恆定，時間與能量成正比）。 \quad 1',
       r'The specific latent heat of vaporization is much larger than the energy per kg needed in the other stages (the power is constant, so time is proportional to energy). \quad 1', '1'),
     P(1, 2, r'若冰的質量減半，並改用功率減半的電熱器，整個過程需時多久？', r'If the mass of ice is halved and a heater of half the power is used, how long does the whole process take?',
       r'30 min（所需能量和功率都減半，時間不變） \quad 1', r'30 min (both the energy and the power are halved, so the time is unchanged) \quad 1', '1')],
    fig_zh=sketch('zh', pts9, ylabels=[(-10, '$-10$'), (100, '100')], letters=let9),
    fig_en=sketch('en', pts9, ylabels=[(-10, '$-10$'), (100, '100')], letters=let9)))

# SQ10 易：酒店製冰機
md = 25
ek = CW * 15 + LF
Ed = md * ek
Q.append(sq(1,
    r'酒店的製冰機每天把 25 kg、15 °C 的水製成 0 °C 的冰。' + GZ('cw lf'),
    r'The ice machine of a hotel turns 25 kg of water at 15 °C into ice at 0 °C every day.' + GE('cw lf'),
    [P(2, 3, r'求把 1 kg、15 °C 的水變成 0 °C 的冰要移走的熱。', r'Find the heat to be removed to turn 1 kg of water at 15 °C into ice at 0 °C.',
       r'$1(4200)(15)+1(3.34\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % sci(ek), r'$1(4200)(15)+1(3.34\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % sci(ek), '1M+1A'),
     P(1, 2, r'求每天要移走的熱。', r'Find the heat to be removed each day.', r'$25\times%s=%s$ J \quad 1A' % (sci(ek), sci(Ed)), r'$25\times%s=%s$ J \quad 1A' % (sci(ek), sci(Ed)), '1A'),
     P(2, 3, r'求製冰機移走熱的平均速率。', r'Find the average rate of heat removal by the machine.',
       r'$P=\dfrac{%s}{24\times3600}$ \quad 1M\\$=%s$ W \quad 1A' % (sci(Ed), sf(Ed / 86400)), r'$P=\dfrac{%s}{24\times3600}$ \quad 1M\\$=%s$ W \quad 1A' % (sci(Ed), sf(Ed / 86400)), '1M+1A')]))

# ---------------- multi S ----------------
e1 = 0.20 * (CI * 18 + LF)
Q.append(s(1, 2, 3,
    r'把 0.20 kg、$-18$ °C 的冰變成 0 °C 的水，需要多少能量？' + GZ('ci cw lf'),
    r'How much energy is needed to change 0.20 kg of ice at $-18$ °C into water at 0 °C?' + GE('ci cw lf'),
    r'$0.20(2100)(18)+0.20(3.34\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % sci(e1),
    r'$0.20(2100)(18)+0.20(3.34\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % sci(e1)))

e2 = 0.030 * (LV + CW * 50)
Q.append(s(1, 2, 3,
    r'蒸籠內有 0.030 kg、100 °C 的蒸汽在蓋上凝結成水，水滴下前冷卻至 50 °C。蒸汽共放出多少能量？' + GZ('cw lv'),
    r'In a steamer, 0.030 kg of steam at 100 °C condenses on the lid into water, which cools to 50 °C before dripping. How much energy in total is released by the steam?' + GE('cw lv'),
    r'$0.030(2.26\times10^{6})+0.030(4200)(100-50)$ \quad 1M\\$=%s$ J \quad 1A' % sci(e2),
    r'$0.030(2.26\times10^{6})+0.030(4200)(100-50)$ \quad 1M\\$=%s$ J \quad 1A' % sci(e2)))

m3s = 600 * 600 / (LF + CW * 30)
Q.append(s(2, 2, 3,
    r'一個 600 W 的電熱器用 10 min 熔化 0 °C 的雪，並把雪水加熱至 30 °C。最多可得到多少 30 °C 的水？假設沒有能量損失。' + GZ('cw lf'),
    r'A 600 W heater is used for 10 min to melt snow at 0 °C and heat the melted snow to 30 °C. What is the maximum mass of water at 30 °C that can be obtained? Assume no energy loss.' + GE('cw lf'),
    r'$600(10\times60)=m[3.34\times10^{5}+4200(30)]$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m3s),
    r'$600(10\times60)=m[3.34\times10^{5}+4200(30)]$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m3s)))

e4 = 0.30 * (CW * 15 + LF + CI * 5)
Q.append(s(2, 3, 4,
    r'冷凍格以 120 W 的穩定速率從 0.30 kg、15 °C 的水移走熱，直至水變成 $-5$ °C 的冰。所需時間是多少分鐘？' + GZ('cw ci lf'),
    r'A freezer removes heat at a steady rate of 120 W from 0.30 kg of water at 15 °C until it becomes ice at $-5$ °C. How many minutes does it take?' + GE('cw ci lf'),
    r'$E=0.30[4200(15)+3.34\times10^{5}+2100(5)]=%s$ J \quad 1M+1A\\$t=\dfrac{%s}{120}=%s$ s $=%s$ min \quad 1A' % (sci(e4), sci(e4), sf(e4 / 120), sf(e4 / 120 / 60)),
    r'$E=0.30[4200(15)+3.34\times10^{5}+2100(5)]=%s$ J \quad 1M+1A\\$t=\dfrac{%s}{120}=%s$ s $=%s$ min \quad 1A' % (sci(e4), sci(e4), sf(e4 / 120), sf(e4 / 120 / 60))))

m5s = 0.5 * 2000 * 120 / (CI * 25 + LF)
Q.append(s(2, 3, 4,
    r'一個 2.0 kW 的微波爐只有 50\%% 的能量被冰吸收。在 2.0 min 內，最多可把多少 $-25$ °C 的冰全部變成 0 °C 的水？' % () + GZ('ci lf'),
    r'Only 50\%% of the energy from a 2.0 kW microwave oven is absorbed by ice. In 2.0 min, what is the maximum mass of ice at $-25$ °C that can be completely changed into water at 0 °C?' % () + GE('ci lf'),
    r'吸收的能量 $=0.50(2000)(120)=1.2\times10^{5}$ J \quad 1A\\$1.2\times10^{5}=m[2100(25)+3.34\times10^{5}]$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m5s),
    r'Energy absorbed $=0.50(2000)(120)=1.2\times10^{5}$ J \quad 1A\\$1.2\times10^{5}=m[2100(25)+3.34\times10^{5}]$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m5s)))

e6 = 0.20 * (CW * 20 + LF)
Q.append(s(2, 2, 3,
    r'把 0.20 kg、20 °C 的水放入冷凍格，40 min 後水全部變成 0 °C 的冰。求冷凍格從水中移走熱的平均速率。' + GZ('cw lf'),
    r'0.20 kg of water at 20 °C is put into a freezer. After 40 min, all the water has become ice at 0 °C. Find the average rate at which the freezer removes heat from the water.' + GE('cw lf'),
    r'$E=0.20(4200)(20)+0.20(3.34\times10^{5})=%s$ J \quad 1M\\$P=\dfrac{%s}{40\times60}=%s$ W \quad 1A' % (sci(e6), sci(e6), sf(e6 / 2400)),
    r'$E=0.20(4200)(20)+0.20(3.34\times10^{5})=%s$ J \quad 1M\\$P=\dfrac{%s}{40\times60}=%s$ W \quad 1A' % (sci(e6), sci(e6), sf(e6 / 2400))))

ta, tb = 3.0 * CW * 100 / LF, 3.0 * LV / LF
Q.append(s(3, 3, 4,
    r'一個功率恆定的電熱器用 3.0 min 把一些 0 °C 的冰全部熔化。若繼續用同一電熱器加熱，熔成的水由 0 °C 升至 100 °C 並全部煲乾，還需要多少分鐘？假設沒有能量損失。' + GZ('cw lf lv'),
    r'A heater of constant power takes 3.0 min to melt some ice at 0 °C completely. If the same heater continues to heat the melted water from 0 °C to 100 °C until it has all boiled away, how many more minutes are needed? Assume no energy loss.' + GE('cw lf lv'),
    r'升溫：$3.0\times\dfrac{4200(100)}{3.34\times10^{5}}=%s$ min \quad 1M\\汽化：$3.0\times\dfrac{2.26\times10^{6}}{3.34\times10^{5}}=%s$ min \quad 1M\\共 %s min \quad 1A' % (sf(ta), sf(tb), sf(ta + tb)),
    r'Heating: $3.0\times\dfrac{4200(100)}{3.34\times10^{5}}=%s$ min \quad 1M\\Vaporization: $3.0\times\dfrac{2.26\times10^{6}}{3.34\times10^{5}}=%s$ min \quad 1M\\Total %s min \quad 1A' % (sf(ta), sf(tb), sf(ta + tb))))

# =====================================================================
# 混合與物態改變（mix）：MC 16、SQ 10、S 6
# =====================================================================
T = 'mix'


def solve_lin(a, b):
    """a + b*T = 0 → T。"""
    return -a / b


# ---- MC1 易：凍檸茶 ----
mi, mt, Tt = 0.030, 0.25, 30
Tf = (mt * CW * Tt - mi * LF) / (mt * CW + mi * CW)
Q.append(mc(1,
    r'把 0.030 kg、0 °C 的冰放入 0.25 kg、30 °C 的檸檬茶中，冰全部熔化。檸檬茶的比熱容量與水相同。混合物的末溫是多少？' + NL_Z + GZ('cw lf'),
    r'0.030 kg of ice at 0 °C is put into 0.25 kg of lemon tea at 30 °C and all the ice melts. The lemon tea has the same specific heat capacity as water. What is the final temperature of the mixture?' + NL_E + GE('cw lf'),
    '%s °C' % sf(Tf),
    [W('%s °C' % sf((mt * CW * Tt - mi * LF) / (mt * CW)), '漏了熔成的水由 0 °C 升至末溫所吸收的熱', 'the heat absorbed by the melted ice warming from 0 °C was omitted'),
     W('%s °C' % sf(mt * Tt / (mt + mi)), '漏了熔解所需的潛熱', 'the latent heat of fusion was omitted'),
     W('%s °C' % sf(Tt - mi * LF / ((mt + mi) * CW)), '誤把熔成的水當作也由 30 °C 降溫', 'the melted ice was wrongly treated as cooling from 30 °C too')],
    r'茶放出的熱 = 冰熔解 + 冰水升溫：$0.25(4200)(30-T)=0.030(3.34\times10^{5})+0.030(4200)T$，$T=%s$ °C。' % sf(Tf),
    r'Heat lost by tea = melting + warming of melted ice: $0.25(4200)(30-T)=0.030(3.34\times10^{5})+0.030(4200)T$, $T=%s$ °C.' % sf(Tf)))
near(Tf, 18.265, 1e-3)

# ---- MC2 易：冰水混合物放入冷凍格 ----
Q.append(mc(1,
    r'把一杯 0 °C 的冰水混合物放入 $-10$ °C 的冷凍格內。在杯內的水全部凝固之前，下列哪一項正確？',
    r'A cup of ice–water mixture at 0 °C is put into a freezer at $-10$ °C. Before all the water in the cup has frozen, which of the following is correct?',
    ('杯內的溫度保持 0 °C，水凝固時放出的潛熱被冷凍格移走', 'The temperature in the cup stays at 0 °C; the latent heat released as the water freezes is removed by the freezer.'),
    [W(('杯內的溫度逐漸下降至 $-10$ °C，水同時逐漸凝固', 'The temperature in the cup falls gradually to $-10$ °C while the water freezes.'), '冰和水並存時溫度保持 0 °C；水全部凝固後，冰的溫度才會下降', 'while ice and water coexist the temperature stays at 0 °C; it falls only after all the water has frozen'),
     W(('冰吸收水的潛熱，令水凝固', 'The ice absorbs latent heat from the water, making the water freeze.'), '冰和水溫度相同，兩者之間沒有熱傳遞；水凝固放出的熱傳到較冷的冷凍格', 'the ice and water are at the same temperature, so no heat flows between them; the heat released goes to the colder freezer'),
     W(('冰和水的質量都不變，因為兩者溫度相同', 'The masses of ice and water stay unchanged because they are at the same temperature.'), '冷凍格的溫度較低，熱由冰水混合物流到冷凍格，水會逐漸凝固', 'the freezer is colder, so heat flows from the mixture to the freezer and the water gradually freezes')],
    r'冷凍格比冰水混合物冷，熱由杯流到冷凍格。杯內的水凝固時放出潛熱，所以在水全部凝固之前，冰水混合物的溫度保持在 0 °C。',
    r'The freezer is colder than the ice–water mixture, so heat flows from the cup to the freezer. The water releases latent heat as it freezes, so the mixture stays at 0 °C until all the water has frozen.'))

# ---- MC3 中：判斷題（-10 °C 冰與 0 °C 冰）----
Q.append(mc(2,
    r'把等質量的 $-10$ °C 冰和 0 °C 冰分別加入兩杯相同的 25 °C 汽水中，兩杯的冰最後都全部熔化。下列哪些敘述是正確的？\\(1) 加入 $-10$ °C 冰的一杯，末溫較低。\\(2) 兩杯中的冰熔化時吸收的潛熱相同。\\(3) $-10$ °C 的冰升溫至 0 °C 所吸收的熱，多於冰熔化時吸收的潛熱。' + GZ('ci lf'),
    r'Equal masses of ice at $-10$ °C and ice at 0 °C are added separately to two identical glasses of soda at 25 °C. All the ice in both glasses finally melts. Which of the following statements are correct?\\(1) The glass with the ice at $-10$ °C has the lower final temperature.\\(2) The ice in the two glasses absorbs the same amount of latent heat on melting.\\(3) The heat absorbed by the ice at $-10$ °C warming to 0 °C is more than the latent heat it absorbs on melting.' + GE('ci lf'),
    st('12'),
    [W(st('1'), '', ''), W(st('13'), '', ''), W(st('123'), '', '')],
    r'(1) 正確：$-10$ °C 的冰要先吸收熱升溫至 0 °C，從汽水吸收的熱較多。(2) 正確：兩杯冰的質量相同，熔化吸收的潛熱 $ml_f$ 相同。(3) 錯誤：每 kg 冰升溫 10 °C 只吸收 $2100(10)=2.1\times10^{4}$ J，遠少於熔解潛熱 $3.34\times10^{5}$ J。',
    r'(1) Correct: the ice at $-10$ °C must first absorb heat to warm to 0 °C, so it takes more heat from the soda. (2) Correct: the masses are equal, so the latent heat $ml_f$ absorbed is the same. (3) Wrong: each kg of ice warming by 10 °C absorbs only $2100(10)=2.1\times10^{4}$ J, much less than the latent heat $3.34\times10^{5}$ J.'))

# ---- MC4 中：蒸汽通入水 ----
ms, mw, Tw = 0.010, 0.30, 20
T4 = (ms * LV + ms * CW * 100 + mw * CW * Tw) / (ms * CW + mw * CW)
T4a = Tw + ms * LV / (mw * CW)
T4b = (ms * 100 + mw * Tw) / (ms + mw)
T4c = (ms * LF + ms * CW * 100 + mw * CW * Tw) / (ms * CW + mw * CW)
Q.append(mc(2,
    r'把 0.010 kg、100 °C 的蒸汽通入 0.30 kg、20 °C 的水中，蒸汽全部凝結。水的末溫是多少？' + NL_Z + GZ('cw lf lv'),
    r'0.010 kg of steam at 100 °C is passed into 0.30 kg of water at 20 °C and all the steam condenses. What is the final temperature of the water?' + NL_E + GE('cw lf lv'),
    '%s °C' % sf(T4),
    [W('%s °C' % sf(T4a), '漏了凝結成的水由 100 °C 降至末溫放出的熱', 'the heat released by the condensed water cooling from 100 °C was omitted'),
     W('%s °C' % sf(T4b), '漏了凝結放出的潛熱', 'the latent heat of condensation was omitted'),
     W('%s °C' % sf(T4c), '誤用了冰的熔解比潛熱', 'the specific latent heat of fusion was used')],
    r'$0.010(2.26\times10^{6})+0.010(4200)(100-T)=0.30(4200)(T-20)$，$T=%s$ °C。' % sf(T4),
    r'$0.010(2.26\times10^{6})+0.010(4200)(100-T)=0.30(4200)(T-20)$, $T=%s$ °C.' % sf(T4)))
near(T4, 39.94, 1e-3)

# ---- MC5 中：最多熔多少冰（杯有熱容量）----
mw5, C5, T5 = 0.40, 150, 70
mx = (mw5 * CW + C5) * T5 / LF
Q.append(mc(2,
    r'一個熱容量為 150 J °C$^{-1}$ 的杯盛有 0.40 kg、70 °C 的水，杯和水的溫度相同。不斷加入 0 °C 的冰，最多可以熔化多少冰？假設沒有熱散失到周圍。' + GZ('ci cw lf'),
    r'A cup of heat capacity 150 J °C$^{-1}$ contains 0.40 kg of water at 70 °C, and the cup is at the same temperature as the water. Ice at 0 °C is added continuously. What is the maximum mass of ice that can be melted? Assume no heat is lost to the surroundings.' + GE('ci cw lf'),
    '%s kg' % sf(mx),
    [W('%s kg' % sf(mw5 * CW * T5 / LF), '漏了杯降溫放出的熱', 'the heat released by the cup was omitted'),
     W('%s kg' % sf((mw5 * CW + C5) * T5 / LV), '誤用了汽化比潛熱', 'the specific latent heat of vaporization was used'),
     W('%s kg' % sf((mw5 * CI + C5) * T5 / LF), '水降溫一段誤用了冰的比熱容量', 'the specific heat capacity of ice was used for the water')],
    r'水和杯降至 0 °C 放出 $[0.40(4200)+150](70)=%s$ J；$m=\dfrac{%s}{3.34\times10^{5}}=%s$ kg。' % (sci(mx * LF), sci(mx * LF), sf(mx)),
    r'Heat released by water and cup cooling to 0 °C $=[0.40(4200)+150](70)=%s$ J; $m=\dfrac{%s}{3.34\times10^{5}}=%s$ kg.' % (sci(mx * LF), sci(mx * LF), sf(mx))))

# ---- MC6 中：冰塊 -20 °C 放入少量水，剩多少冰 ----
mi6, Ti6, mw6, Tw6 = 0.080, -20, 0.12, 15
Ew = mw6 * CW * Tw6
Ei = mi6 * CI * (-Ti6)
mel = (Ew - Ei) / LF
assert Ew > Ei and mel < mi6
Q.append(mc(2,
    r'把 0.080 kg、$-20$ °C 的冰放入 0.12 kg、15 °C 的水中。達至熱平衡時，最後剩下多少冰？' + NL_Z + GZ('ci cw lf'),
    r'0.080 kg of ice at $-20$ °C is put into 0.12 kg of water at 15 °C. When thermal equilibrium is reached, how much ice is left?' + NL_E + GE('ci cw lf'),
    '%s kg' % sf(mi6 - mel),
    [W('%s kg' % sf(mi6 - Ew / LF), '漏了冰由 $-20$ °C 升至 0 °C 所吸收的熱', 'the heat absorbed by the ice warming from $-20$ °C was omitted'),
     W('%s kg' % sf(mi6 - (Ew - mi6 * CW * 20) / LF), '冰升溫一段誤用了水的比熱容量', 'the specific heat capacity of water was used for the ice'),
     W('%s kg' % sf(mel), '這是熔化了的冰的質量', 'this is the mass of ice melted')],
    r'水降至 0 °C 放出 $0.12(4200)(15)=%s$ J；冰升至 0 °C 吸收 $0.080(2100)(20)=%s$ J；餘下 %s J 熔冰 $\dfrac{%s}{3.34\times10^{5}}=%s$ kg；剩下 $0.080-%s=%s$ kg，末溫 0 °C。' % (sf(Ew), sf(Ei), sf(Ew - Ei), sf(Ew - Ei), sf(mel), sf(mel), sf(mi6 - mel)),
    r'Water cooling to 0 °C releases $0.12(4200)(15)=%s$ J; ice warming to 0 °C absorbs $0.080(2100)(20)=%s$ J; the remaining %s J melts $\dfrac{%s}{3.34\times10^{5}}=%s$ kg; ice left $=0.080-%s=%s$ kg, final temperature 0 °C.' % (sf(Ew), sf(Ei), sf(Ew - Ei), sf(Ew - Ei), sf(mel), sf(mel), sf(mi6 - mel))))

# ---- MC7 易：馬蹄鐵放入冰水 ----
mh, ch, Th = 0.50, 450, 300
mm7 = mh * ch * Th / LF
Q.append(mc(1,
    r'鐵匠把一塊 0.50 kg、300 °C 的馬蹄鐵放入一大桶 0 °C 的冰水混合物中。馬蹄鐵冷卻至 0 °C 時，桶內仍有冰。有多少冰熔化了？鐵的比熱容量 $=450$ J kg$^{-1}$ °C$^{-1}$。' + NL_Z + GZ('lf lv'),
    r'A blacksmith puts a 0.50 kg horseshoe at 300 °C into a large bucket of ice-water mixture at 0 °C. When the horseshoe has cooled to 0 °C, there is still ice in the bucket. What mass of ice has melted? Specific heat capacity of iron $=450$ J kg$^{-1}$ °C$^{-1}$.' + NL_E + GE('lf lv'),
    '%s kg' % sf(mm7),
    [W('%s kg' % sf(mh * ch * Th / LV), '誤用了汽化比潛熱', 'the specific latent heat of vaporization was used'),
     W('%s kg' % sf(mh * CW * Th / LF), '誤用了水的比熱容量計算鐵放出的熱', 'the specific heat capacity of water was used for the iron'),
     W('%s kg' % sf(mh * ch * (Th - 100) / LF), '誤以為鐵只冷卻至 100 °C', 'the iron was wrongly taken to cool to 100 °C only')],
    r'$0.50(450)(300)=m(3.34\times10^{5})$，$m=%s$ kg。' % sf(mm7),
    r'$0.50(450)(300)=m(3.34\times10^{5})$, $m=%s$ kg.' % sf(mm7)))

# ---- MC8 難：蒸汽通入冰 ----
ms8, mi8 = 0.020, 0.15
T8 = (ms8 * LV + ms8 * CW * 100 - mi8 * LF) / (ms8 * CW + mi8 * CW)
T8b = (ms8 * LV + ms8 * CW * 100 - mi8 * LF) / (ms8 * CW)
T8c = (ms8 * LV + ms8 * CW * 100) / (ms8 * CW + mi8 * CW)
assert ms8 * LV < mi8 * LF < ms8 * (LV + CW * 100)
Q.append(mc(3,
    r'把 0.020 kg、100 °C 的蒸汽通入 0.15 kg、0 °C 的冰中，蒸汽全部凝結。最後的溫度是多少？' + NL_Z + GZ('cw lf lv'),
    r'0.020 kg of steam at 100 °C is passed into 0.15 kg of ice at 0 °C and all the steam condenses. What is the final temperature?' + NL_E + GE('cw lf lv'),
    '%s °C' % sf(T8),
    [W('0 °C', '只比較凝結潛熱（$%s$ J）與熔冰所需（$%s$ J），漏了凝結成的水降溫放出的熱' % (sci(ms8 * LV), sci(mi8 * LF)), 'only the latent heat of condensation ($%s$ J) was compared with that needed to melt the ice ($%s$ J); the heat from the condensed water cooling was omitted' % (sci(ms8 * LV), sci(mi8 * LF))),
     W('%s °C' % sf(T8b), '漏了冰熔成的水由 0 °C 升溫所吸收的熱', 'the heat absorbed by the melted ice warming from 0 °C was omitted'),
     W('%s °C' % sf(T8c), '漏了冰熔解所需的潛熱', 'the latent heat of fusion of the ice was omitted')],
    r'$0.020(2.26\times10^{6})+0.020(4200)(100-T)=0.15(3.34\times10^{5})+0.15(4200)T$，$T=%s$ °C。' % sf(T8),
    r'$0.020(2.26\times10^{6})+0.020(4200)(100-T)=0.15(3.34\times10^{5})+0.15(4200)T$, $T=%s$ °C.' % sf(T8)))
near(T8, 4.902, 1e-3)

# ---- MC9 中：用 -5 °C 冰冷卻水 ----
need = 0.35 * CW * 30
m9 = need / (CI * 5 + LF + CW * 10)
Q.append(mc(2,
    r'要把 0.35 kg、40 °C 的水冷卻至 10 °C，需要加入多少 $-5$ °C 的冰？' + NL_Z + GZ('ci cw lf'),
    r'What mass of ice at $-5$ °C must be added to cool 0.35 kg of water from 40 °C to 10 °C?' + NL_E + GE('ci cw lf'),
    '%s kg' % sf(m9),
    [W('%s kg' % sf(need / (LF + CW * 10)), '漏了冰由 $-5$ °C 升至 0 °C 的一段', 'the warming of ice from $-5$ °C to 0 °C was omitted'),
     W('%s kg' % sf(need / (CI * 5 + LF)), '漏了冰熔成的水由 0 °C 升至 10 °C', 'the warming of the melted ice from 0 °C to 10 °C was omitted'),
     W('%s kg' % sf(need / (CI * 5 + CW * 10)), '漏了熔解所需的潛熱', 'the latent heat of fusion was omitted')],
    r'$0.35(4200)(30)=m[2100(5)+3.34\times10^{5}+4200(10)]$，$%s=m(%s)$，$m=%s$ kg。' % (sf(need), sci(CI * 5 + LF + CW * 10), sf(m9)),
    r'$0.35(4200)(30)=m[2100(5)+3.34\times10^{5}+4200(10)]$, $%s=m(%s)$, $m=%s$ kg.' % (sf(need), sci(CI * 5 + LF + CW * 10), sf(m9))))

# ---- MC10 中：玻璃杯有熱容量 ----
md, cd, Cg, Td, mi10 = 0.25, 4000, 180, 28, 0.040
T10 = ((md * cd + Cg) * Td - mi10 * LF) / (md * cd + Cg + mi10 * CW)
Q.append(mc(2,
    r'一個熱容量為 180 J °C$^{-1}$ 的玻璃杯盛有 0.25 kg、28 °C 的飲品（比熱容量 $=4000$ J kg$^{-1}$ °C$^{-1}$），杯與飲品溫度相同。加入 0.040 kg、0 °C 的冰，冰全部熔化。末溫是多少？假設沒有熱散失到周圍。' + GZ('cw lf'),
    r'A glass of heat capacity 180 J °C$^{-1}$ contains 0.25 kg of a drink (specific heat capacity $=4000$ J kg$^{-1}$ °C$^{-1}$) at 28 °C, the glass being at the same temperature. 0.040 kg of ice at 0 °C is added and all of it melts. What is the final temperature? Assume no heat is lost to the surroundings.' + GE('cw lf'),
    '%s °C' % sf(T10),
    [W('%s °C' % sf((md * cd * Td - mi10 * LF) / (md * cd + mi10 * CW)), '漏了玻璃杯放出的熱', 'the heat released by the glass was omitted'),
     W('%s °C' % sf(((md * cd + Cg) * Td - mi10 * LF) / (md * cd + Cg)), '漏了熔成的水升溫吸收的熱', 'the heat absorbed by the melted ice warming up was omitted'),
     W('%s °C' % sf((md * cd + Cg) * Td / (md * cd + Cg + mi10 * CW)), '漏了熔解所需的潛熱', 'the latent heat of fusion was omitted')],
    r'$[0.25(4000)+180](28-T)=0.040(3.34\times10^{5})+0.040(4200)T$，$T=%s$ °C。' % sf(T10),
    r'$[0.25(4000)+180](28-T)=0.040(3.34\times10^{5})+0.040(4200)T$, $T=%s$ °C.' % sf(T10)))

# ---- MC11 中：等質量冰與 80 °C 水 判斷題 ----
T11 = (CW * 80 - LF) / (2 * CW)
assert 0 < T11 < 1
Q.append(mc(2,
    r'把質量相同的 0 °C 冰和 80 °C 水混合。下列哪些敘述是正確的？\\(1) 冰會全部熔化。\\(2) 末溫約為 40 °C。\\(3) 末溫只略高於 0 °C。\\' + NL_Z + GZ('cw lf'),
    r'Equal masses of ice at 0 °C and water at 80 °C are mixed. Which of the following statements are correct?\\(1) All the ice melts.\\(2) The final temperature is about 40 °C.\\(3) The final temperature is only slightly above 0 °C.\\' + NL_E + GE('cw lf'),
    st('13'),
    [W(st('1'), '', ''), W(st('2'), '', ''), W(st('3'), '', '')],
    r'每 kg 水由 80 °C 降至 0 °C 放出 $4200(80)=%s$ J，略多於熔化 1 kg 冰所需的 $3.34\times10^{5}$ J，所以冰全部熔化；餘下的熱只能令 2 kg 水升溫 $\dfrac{%s}{2(4200)}=%s$ °C。(2) 錯誤：40 °C 是沒有考慮潛熱的結果。' % (sci(CW * 80), sf(CW * 80 - LF), sf(T11, 2)),
    r'Each kg of water cooling from 80 °C to 0 °C releases $4200(80)=%s$ J, slightly more than the $3.34\times10^{5}$ J needed to melt 1 kg of ice, so all the ice melts. The remaining heat can only warm 2 kg of water by $\dfrac{%s}{2(4200)}=%s$ °C. (2) is wrong: 40 °C is the result when latent heat is ignored.' % (sci(CW * 80), sf(CW * 80 - LF), sf(T11, 2))))

# ---- MC12 難：蒸汽熔 -10 °C 冰，求冰質量 ----
ms12 = 0.010
Eg = ms12 * (LV + CW * 80)
per = CI * 10 + LF + CW * 20
m12 = Eg / per
Q.append(mc(3,
    r'把 0.010 kg、100 °C 的蒸汽通入質量為 $m$、$-10$ °C 的冰中。蒸汽全部凝結，冰全部熔化，最後的溫度是 20 °C。$m$ 是多少？' + NL_Z + GZ('ci cw lf lv'),
    r'0.010 kg of steam at 100 °C is passed into ice of mass $m$ at $-10$ °C. All the steam condenses, all the ice melts, and the final temperature is 20 °C. What is $m$?' + NL_E + GE('ci cw lf lv'),
    '%s kg' % sf(m12),
    [W('%s kg' % sf(Eg / (LF + CW * 20)), '漏了冰由 $-10$ °C 升至 0 °C 的一段', 'the warming of ice from $-10$ °C to 0 °C was omitted'),
     W('%s kg' % sf(ms12 * LV / per), '漏了凝結成的水由 100 °C 降至 20 °C 放出的熱', 'the heat released by the condensed water cooling from 100 °C to 20 °C was omitted'),
     W('%s kg' % sf(Eg / (CI * 10 + LF)), '漏了冰熔成的水由 0 °C 升至 20 °C', 'the warming of the melted ice from 0 °C to 20 °C was omitted')],
    r'蒸汽放出 $0.010[2.26\times10^{6}+4200(80)]=%s$ J；冰吸收 $m[2100(10)+3.34\times10^{5}+4200(20)]=m(%s)$；$m=%s$ kg。' % (sf(Eg), sci(per), sf(m12)),
    r'Heat released by steam $=0.010[2.26\times10^{6}+4200(80)]=%s$ J; heat absorbed by ice $=m[2100(10)+3.34\times10^{5}+4200(20)]=m(%s)$; $m=%s$ kg.' % (sf(Eg), sci(per), sf(m12))))

# ---- MC13 易：手搖茶加冰 ----
need13 = 0.20 * CW * 75
m13 = need13 / (LF + CW * 10)
Q.append(mc(1,
    r'飲品店要把 0.20 kg、85 °C 的紅茶冷卻至 10 °C，應加入多少 0 °C 的冰？紅茶的比熱容量與水相同。' + NL_Z + GZ('cw lf'),
    r'A drink shop wants to cool 0.20 kg of black tea from 85 °C to 10 °C by adding ice at 0 °C. What mass of ice is needed? The tea has the same specific heat capacity as water.' + NL_E + GE('cw lf'),
    '%s kg' % sf(m13),
    [W('%s kg' % sf(need13 / LF), '漏了冰熔成的水由 0 °C 升至 10 °C', 'the warming of the melted ice from 0 °C to 10 °C was omitted'),
     W('%s kg' % sf(need13 / (CW * 10)), '漏了熔解所需的潛熱', 'the latent heat of fusion was omitted'),
     W('%s kg' % sf(0.20 * CW * 85 / LF), '把紅茶的溫度改變當作 85 °C，又漏了冰水升溫', 'the temperature change of the tea taken as 85 °C and the warming of melted ice omitted')],
    r'$0.20(4200)(85-10)=m[3.34\times10^{5}+4200(10)]$，$m=\dfrac{%s}{%s}=%s$ kg。' % (sf(need13), sci(LF + CW * 10), sf(m13)),
    r'$0.20(4200)(85-10)=m[3.34\times10^{5}+4200(10)]$, $m=\dfrac{%s}{%s}=%s$ kg.' % (sf(need13), sci(LF + CW * 10), sf(m13))))

# ---- MC14 難：-15 °C 冰放入大量 0 °C 水 ----
mi14 = 0.20
mf = mi14 * CI * 15 / LF
Q.append(mc(3,
    r'把一塊 0.20 kg、$-15$ °C 的冰放入一大桶 0 °C 的水中，水的質量遠大於冰。達至熱平衡時，會發生甚麼事？' + NL_Z + GZ('ci cw lf'),
    r'A 0.20 kg block of ice at $-15$ °C is put into a large tank of water at 0 °C. The mass of water is much larger than that of the ice. What happens when thermal equilibrium is reached?' + NL_E + GE('ci cw lf'),
    ('約 %s kg 的水凝固成冰，末溫 0 °C' % sf(mf, 2), 'About %s kg of water freezes into ice; final temperature 0 °C' % sf(mf, 2)),
    [W(('沒有水凝固，也沒有冰熔化，末溫 0 °C', 'No water freezes and no ice melts; final temperature 0 °C'), '冰升溫至 0 °C 要吸收熱，這些熱來自部分的水凝固', 'the ice absorbs heat as it warms to 0 °C; this heat comes from some water freezing'),
     W(('約 %s kg 的冰熔化，末溫 0 °C' % sf(mf, 2), 'About %s kg of ice melts; final temperature 0 °C' % sf(mf, 2)), '水不能令冰升溫至 0 °C 以上，冰不會熔化', 'the water cannot warm the ice above 0 °C, so no ice melts'),
     W(('約 %s kg 的水凝固成冰，末溫 0 °C' % sf(mi14 * CW * 15 / LF, 2), 'About %s kg of water freezes into ice; final temperature 0 °C' % sf(mi14 * CW * 15 / LF, 2)), '冰升溫一段誤用了水的比熱容量', 'the specific heat capacity of water was used for the ice')],
    r'水已是 0 °C，不能再降溫；冰升至 0 °C 吸收的熱 $0.20(2100)(15)=%s$ J 只能來自部分的水凝固：$m=\dfrac{%s}{3.34\times10^{5}}=%s$ kg。' % (sf(mi14 * CI * 15), sf(mi14 * CI * 15), sf(mf)),
    r'The water is already at 0 °C and cannot cool further. The heat absorbed by the ice warming to 0 °C, $0.20(2100)(15)=%s$ J, can only come from some water freezing: $m=\dfrac{%s}{3.34\times10^{5}}=%s$ kg.' % (sf(mi14 * CI * 15), sf(mi14 * CI * 15), sf(mf))))

# ---- MC15 中：蒸汽加熱水，求蒸汽質量 ----
need15 = 0.25 * CW * 60
m15 = need15 / (LV + CW * 25)
Q.append(mc(2,
    r'把 100 °C 的蒸汽通入 0.25 kg、15 °C 的水中，直至水溫升至 75 °C。有多少蒸汽凝結了？' + NL_Z + GZ('cw lv'),
    r'Steam at 100 °C is passed into 0.25 kg of water at 15 °C until the water temperature reaches 75 °C. What mass of steam has condensed?' + NL_E + GE('cw lv'),
    '%s g' % sf(m15 * 1000),
    [W('%s g' % sf(need15 / LV * 1000), '漏了凝結成的水由 100 °C 降至 75 °C 放出的熱', 'the heat released by the condensed water cooling from 100 °C to 75 °C was omitted'),
     W('%s g' % sf(need15 / (LV + CW * 60) * 1000), '凝結成的水的溫度改變誤用了 60 °C', 'the temperature change of the condensed water wrongly taken as 60 °C'),
     W('%s g' % sf(need15 / (CW * 25) * 1000), '漏了凝結放出的潛熱', 'the latent heat of condensation was omitted')],
    r'$m[2.26\times10^{6}+4200(100-75)]=0.25(4200)(75-15)$，$m=\dfrac{%s}{%s}=%s$ kg $=%s$ g。' % (sf(need15), sci(LV + CW * 25), sf(m15), sf(m15 * 1000)),
    r'$m[2.26\times10^{6}+4200(100-75)]=0.25(4200)(75-15)$, $m=\dfrac{%s}{%s}=%s$ kg $=%s$ g.' % (sf(need15), sci(LV + CW * 25), sf(m15), sf(m15 * 1000))))

# ---- MC16 中：求水的初溫 ----
mi16, mw16 = 0.060, 0.25
th16 = mi16 * (CI * 15 + LF) / (mw16 * CW)
Q.append(mc(1,
    r'把 0.060 kg、$-15$ °C 的冰放入 0.25 kg 的水中。最後冰剛好全部熔化，末溫是 0 °C。水的初溫是多少？' + NL_Z + GZ('ci cw lf'),
    r'0.060 kg of ice at $-15$ °C is put into 0.25 kg of water. Finally all the ice has just melted and the final temperature is 0 °C. What was the initial temperature of the water?' + NL_E + GE('ci cw lf'),
    '%s °C' % sf(th16),
    [W('%s °C' % sf(mi16 * LF / (mw16 * CW)), '漏了冰由 $-15$ °C 升至 0 °C 的一段', 'the warming of ice from $-15$ °C to 0 °C was omitted'),
     W('%s °C' % sf(mi16 * (CW * 15 + LF) / (mw16 * CW)), '冰升溫一段誤用了水的比熱容量', 'the specific heat capacity of water was used for the ice'),
     W('%s °C' % sf(mi16 * CI * 15 / (mw16 * CW)), '漏了熔解所需的潛熱', 'the latent heat of fusion was omitted')],
    r'$0.25(4200)\theta=0.060[2100(15)+3.34\times10^{5}]$，$\theta=%s$ °C。' % sf(th16),
    r'$0.25(4200)\theta=0.060[2100(15)+3.34\times10^{5}]$, $\theta=%s$ °C.' % sf(th16)))

# ---------------- mix SQ ----------------
# SQ1 易：可樂加冰（圖）
mi, mc1, Tc = 0.050, 0.20, 25
E1 = mi * LF
T1 = (mc1 * CW * Tc - E1) / (mc1 * CW + mi * CW)
T1w = mc1 * Tc / (mc1 + mi)
Q.append(sq(1,
    r'把 0.050 kg、0 °C 的冰塊放入聚苯乙烯杯內 0.20 kg、25 °C 的可樂中，如下圖所示。冰塊全部熔化。可樂的比熱容量與水相同。' + NL_Z + GZ('cw lf'),
    r'0.050 kg of ice cubes at 0 °C are put into 0.20 kg of cola at 25 °C in a polystyrene cup, as shown. All the ice melts. The cola has the same specific heat capacity as water.' + NL_E + GE('cw lf'),
    [P(2, 3, r'求冰塊全部熔化所需的能量。', r'Find the energy needed to melt all the ice.',
       r'$0.050(3.34\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % sci(E1), r'$0.050(3.34\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % sci(E1), '1M+1A'),
     P(3, 4, r'求可樂的末溫。', r'Find the final temperature of the cola.',
       r'$0.20(4200)(25-T)=%s+0.050(4200)T$ \quad 1M+1M\\$T=%s$ °C \quad 1A' % (sci(E1), sf(T1)),
       r'$0.20(4200)(25-T)=%s+0.050(4200)T$ \quad 1M+1M\\$T=%s$ °C \quad 1A' % (sci(E1), sf(T1)), '2M+1A'),
     P(2, 3, r'若改為加入 0.050 kg、0 °C 的冷水，末溫會是 %s °C。解釋為何加冰的末溫低得多。' % sf(T1w),
       r'If 0.050 kg of cold water at 0 °C were added instead, the final temperature would be %s °C. Explain why the final temperature is much lower when ice is added.' % sf(T1w),
       r'冰要先從可樂吸收熔解潛熱才變成 0 °C 的水。 \quad 1\\之後冰水與冷水一樣再吸熱升溫，所以可樂失去較多熱，末溫較低。 \quad 1',
       r'The ice must first absorb latent heat of fusion from the cola to become water at 0 °C. \quad 1\\After that the melted ice warms up like cold water does, so the cola loses more heat and ends at a lower temperature. \quad 1', '1+1')],
    **figs(fig_cup, 'ice')))
near(T1, 4.0952, 1e-3)

# SQ2 中：蒸汽通入水（圖）
mw2, T0, Tf2 = 0.40, 18, 50
Eg2 = mw2 * CW * (Tf2 - T0)
per2 = LV + CW * (100 - Tf2)
m2 = Eg2 / per2
Q.append(sq(2,
    r'把 100 °C 的蒸汽通入燒杯內 0.40 kg、18 °C 的水中，燒杯放在電子秤上，如下圖所示。當水溫升至 50 °C 時停止通入蒸汽。' + NL_Z + GZ('cw lv'),
    r'Steam at 100 °C is passed into 0.40 kg of water at 18 °C in a beaker placed on an electronic balance, as shown. The steam is stopped when the water temperature reaches 50 °C.' + NL_E + GE('cw lv'),
    [P(2, 3, r'求水吸收的熱。', r'Find the heat absorbed by the water.',
       r'$0.40(4200)(50-18)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Eg2), r'$0.40(4200)(50-18)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Eg2), '1M+1A'),
     P(1, 2, r'求每 kg 蒸汽凝結並冷卻至 50 °C 時放出的熱。', r'Find the heat released by each kg of steam when it condenses and cools to 50 °C.',
       r'$2.26\times10^{6}+4200(50)=%s$ J \quad 1A' % sci(per2), r'$2.26\times10^{6}+4200(50)=%s$ J \quad 1A' % sci(per2), '1A'),
     P(2, 3, r'電子秤的讀數增加了多少？', r'By how much does the reading of the electronic balance increase?',
       r'$m=\dfrac{%s}{%s}$ \quad 1M\\$=%s$ kg（約 %s g） \quad 1A' % (sci(Eg2), sci(per2), sf(m2), sf(m2 * 1000)),
       r'$m=\dfrac{%s}{%s}$ \quad 1M\\$=%s$ kg (about %s g) \quad 1A' % (sci(Eg2), sci(per2), sf(m2), sf(m2 * 1000)), '1M+1A'),
     P(1, 2, r'解釋為何只需很少蒸汽便能令水溫上升 32 °C。', r'Explain why only a small mass of steam is needed to raise the water temperature by 32 °C.',
       r'每 kg 蒸汽凝結時放出大量潛熱（$2.26\times10^{6}$ J），遠多於同質量的水降溫放出的熱。 \quad 1',
       r'Each kg of steam releases a large amount of latent heat ($2.26\times10^{6}$ J) on condensing, much more than the same mass of water gives out on cooling. \quad 1', '1')],
    **figs(fig_steam)))

# SQ3 中：急凍青豆放入湯（表）
mp, cpf, Tp, lp, cpt = 0.10, 1800, -18, 2.5e5, 3500
ms3, cs3, Cb, Ts3 = 0.40, 4000, 300, 90
Ep = mp * cpf * (-Tp) + mp * lp
T3 = ((ms3 * cs3 + Cb) * Ts3 - Ep) / (ms3 * cs3 + Cb + mp * cpt)
rz = [['', '數據'], ['急凍青豆', r'0.10 kg，$-18$ °C'], ['急凍青豆的比熱容量', r'1800 J kg$^{-1}$ °C$^{-1}$'], ['青豆在 0 °C 解凍的比潛熱', r'$2.5\times10^{5}$ J kg$^{-1}$'],
      ['解凍後青豆的比熱容量', r'3500 J kg$^{-1}$ °C$^{-1}$'], ['湯', r'0.40 kg，90 °C'], ['湯的比熱容量', r'4000 J kg$^{-1}$ °C$^{-1}$'], ['碗的熱容量（90 °C）', r'300 J °C$^{-1}$']]
re_ = [['', 'Data'], ['frozen peas', r'0.10 kg, $-18$ °C'], ['s.h.c. of frozen peas', r'1800 J kg$^{-1}$ °C$^{-1}$'], ['s.l.h. of thawing at 0 °C', r'$2.5\times10^{5}$ J kg$^{-1}$'],
       ['s.h.c. of thawed peas', r'3500 J kg$^{-1}$ °C$^{-1}$'], ['soup', r'0.40 kg, 90 °C'], ['s.h.c. of soup', r'4000 J kg$^{-1}$ °C$^{-1}$'], ['heat capacity of bowl (at 90 °C)', r'300 J °C$^{-1}$']]
Q.append(sq(2,
    r'為了令一碗熱湯快些涼，把一些急凍青豆放入湯中。有關數據見下表。假設沒有熱散失到周圍。',
    r'To cool a bowl of hot soup faster, some frozen peas are added to it. The data are shown in the table (s.h.c. = specific heat capacity; s.l.h. = specific latent heat). Assume no heat is lost to the surroundings.',
    [P(2, 3, r'求青豆變成 0 °C 的解凍青豆所吸收的熱。', r'Find the heat absorbed by the peas in becoming thawed peas at 0 °C.',
       r'$0.10(1800)(18)+0.10(2.5\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ep), r'$0.10(1800)(18)+0.10(2.5\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ep), '1M+1A'),
     P(3, 4, r'求湯的末溫。', r'Find the final temperature of the soup.',
       r'$[0.40(4000)+300](90-T)=%s+0.10(3500)T$ \quad 1M+1M\\$T=%s$ °C \quad 1A' % (sci(Ep), sf(T3)),
       r'$[0.40(4000)+300](90-T)=%s+0.10(3500)T$ \quad 1M+1M\\$T=%s$ °C \quad 1A' % (sci(Ep), sf(T3)), '2M+1A'),
     P(1, 2, r'實際的末溫會比 (b) 的答案高還是低？說明原因。', r'Would the actual final temperature be higher or lower than the answer to (b)? Explain.',
       r'較低：湯和碗同時把熱散失到周圍的空氣。 \quad 1',
       r'Lower: the soup and bowl also lose heat to the surrounding air. \quad 1', '1')],
    **tabs(rz, re_, [5.2, 3.2], rh=0.58)))
near(T3, 63.449, 1e-3)

# SQ4 易：最多熔多少冰
mw4, Tw4 = 0.50, 45
Er4 = mw4 * CW * Tw4
mx4 = Er4 / LF
Q.append(sq(1,
    r'一個保溫瓶盛有 0.50 kg、45 °C 的水。' + NL_Z + GZ('cw lf'),
    r'A vacuum flask contains 0.50 kg of water at 45 °C.' + NL_E + GE('cw lf'),
    [P(2, 3, r'求水由 45 °C 冷卻至 0 °C 放出的熱。', r'Find the heat released when the water cools from 45 °C to 0 °C.',
       r'$0.50(4200)(45)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Er4), r'$0.50(4200)(45)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Er4), '1M+1A'),
     P(2, 3, r'不斷加入 0 °C 的冰，最多可熔化多少冰？', r'Ice at 0 °C is added continuously. What is the maximum mass of ice that can be melted?',
       r'$m=\dfrac{%s}{3.34\times10^{5}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(Er4), sf(mx4)), r'$m=\dfrac{%s}{3.34\times10^{5}}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(Er4), sf(mx4)), '1M+1A'),
     P(2, 3, r'若一次過加入 0.40 kg、0 °C 的冰，描述最後的情況（溫度及冰的質量）。', r'If 0.40 kg of ice at 0 °C is added at once, describe the final situation (temperature and mass of ice).',
       r'末溫 0 °C \quad 1\\剩下 $0.40-%s=%s$ kg 冰 \quad 1' % (sf(mx4), sf(0.40 - mx4)), r'Final temperature 0 °C \quad 1\\Ice left $=0.40-%s=%s$ kg \quad 1' % (sf(mx4), sf(0.40 - mx4)), '1+1')]))

# SQ5 難：冰水混合後用電熱器（圖）
mw5, Tw5, mi5, P5 = 0.15, 30, 0.12, 50
Er5 = mw5 * CW * Tw5
mel5 = Er5 / LF
left5 = mi5 - mel5
t5a = left5 * LF / P5
t5b = (mw5 + mi5) * CW * 20 / P5
assert left5 > 0
Q.append(sq(3,
    r'一個聚苯乙烯杯盛有 0.15 kg、30 °C 的水。一名學生加入 0.12 kg、0 °C 的碎冰，攪拌一段時間後，發現仍有冰未熔化。之後他接通一個 50 W 的浸沒式電熱器，如下圖所示。假設杯與外界沒有熱交換，杯的熱容量可忽略。' + GZ('cw lf'),
    r'A polystyrene cup contains 0.15 kg of water at 30 °C. A student adds 0.12 kg of crushed ice at 0 °C. After stirring for some time, some ice is still unmelted. He then switches on a 50 W immersion heater, as shown. Assume no heat exchange with the surroundings and the heat capacity of the cup is negligible.' + GE('cw lf'),
    [P(3, 4, r'求接通電熱器前杯內剩下的冰的質量。', r'Find the mass of ice left in the cup before the heater is switched on.',
       r'水降至 0 °C 放出 $0.15(4200)(30)=%s$ J \quad 1M\\熔冰 $\dfrac{%s}{3.34\times10^{5}}=%s$ kg \quad 1M\\剩下 $0.12-%s=%s$ kg \quad 1A' % (sf(Er5), sf(Er5), sf(mel5), sf(mel5), sf(left5)),
       r'Water cooling to 0 °C releases $0.15(4200)(30)=%s$ J \quad 1M\\Ice melted $=\dfrac{%s}{3.34\times10^{5}}=%s$ kg \quad 1M\\Ice left $=0.12-%s=%s$ kg \quad 1A' % (sf(Er5), sf(Er5), sf(mel5), sf(mel5), sf(left5)), '1M+1M+1A'),
     P(2, 3, r'接通電熱器後，要多久冰才全部熔化？', r'After the heater is switched on, how long does it take for all the ice to melt?',
       r'$t=\dfrac{%s(3.34\times10^{5})}{50}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(left5), sf(t5a)),
       r'$t=\dfrac{%s(3.34\times10^{5})}{50}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(left5), sf(t5a)), '1M+1A'),
     P(2, 3, r'冰全部熔化後，杯內的水再要多久才升至 20 °C？', r'After all the ice has melted, how much longer does it take for the water in the cup to reach 20 °C?',
       r'水的總質量 $=0.15+0.12=0.27$ kg \quad 1M\\$t=\dfrac{0.27(4200)(20)}{50}=%s$ s \quad 1A' % sf(t5b),
       r'Total mass of water $=0.15+0.12=0.27$ kg \quad 1M\\$t=\dfrac{0.27(4200)(20)}{50}=%s$ s \quad 1A' % sf(t5b), '1M+1A'),
     P(1, 2, r'在 (b) 的時間內，溫度計的讀數保持不變。解釋原因。', r'During the time in (b), the thermometer reading stays constant. Explain why.',
       r'電熱器的能量全部用來熔冰（作潛熱），冰水混合物的溫度保持 0 °C。 \quad 1',
       r'All the energy from the heater is used to melt the ice (as latent heat), so the ice-water mixture stays at 0 °C. \quad 1', '1')],
    **figs(fig_cup, 'heater')))

# SQ6 中：威士忌石與冰（表）
mw6, cw6, Tw6 = 0.060, 3000, 25
mst, cst, Tst = 0.10, 790, -18
T6 = (mw6 * cw6 * Tw6 + mst * cst * Tst) / (mw6 * cw6 + mst * cst)
Ei6 = mst * CI * 18
Er6 = mw6 * cw6 * Tw6
mel6 = (Er6 - Ei6) / LF
assert Er6 > Ei6 and mel6 < mst
rz = [['', '數據'], ['威士忌', r'0.060 kg，25 °C'], ['威士忌的比熱容量', r'3000 J kg$^{-1}$ °C$^{-1}$'], ['花崗岩「冰石」', r'0.10 kg，$-18$ °C'],
      ['花崗岩的比熱容量', r'790 J kg$^{-1}$ °C$^{-1}$'], ['冰塊', r'0.10 kg，$-18$ °C']]
re_ = [['', 'Data'], ['whisky', r'0.060 kg, 25 °C'], ['s.h.c. of whisky', r'3000 J kg$^{-1}$ °C$^{-1}$'], ["granite ``whisky stones''", r'0.10 kg, $-18$ °C'],
       ['s.h.c. of granite', r'790 J kg$^{-1}$ °C$^{-1}$'], ['ice cubes', r'0.10 kg, $-18$ °C']]
Q.append(sq(2,
    r'酒保可用從冷凍格取出的花崗岩「冰石」或冰塊冷卻一杯威士忌。有關數據見下表。' + NL_Z + GZ('ci lf'),
    r'A bartender can cool a glass of whisky with granite "whisky stones" or with ice cubes taken from a freezer. The data are shown in the table (s.h.c. = specific heat capacity).' + NL_E + GE('ci lf'),
    [P(2, 3, r'若用冰石，求威士忌的末溫。', r'If the stones are used, find the final temperature of the whisky.',
       r'$0.060(3000)(25-T)=0.10(790)[T-(-18)]$ \quad 1M\\$T=%s$ °C \quad 1A' % sf(T6),
       r'$0.060(3000)(25-T)=0.10(790)[T-(-18)]$ \quad 1M\\$T=%s$ °C \quad 1A' % sf(T6), '1M+1A'),
     P(3, 4, r'若用冰塊，證明末溫是 0 °C，並求熔化了的冰的質量。', r'If the ice cubes are used, show that the final temperature is 0 °C and find the mass of ice melted.',
       r'冰升至 0 °C 需 $0.10(2100)(18)=%s$ J；威士忌降至 0 °C 放出 $0.060(3000)(25)=%s$ J \quad 1M\\%s J 多於 %s J，但餘下的 %s J 不足以熔化全部冰，所以末溫是 0 °C \quad 1\\熔冰 $\dfrac{%s}{3.34\times10^{5}}=%s$ kg（約 %s g） \quad 1A' % (sf(Ei6), sf(Er6), sf(Er6), sf(Ei6), sf(Er6 - Ei6), sf(Er6 - Ei6), sf(mel6), sf(mel6 * 1000)),
       r'Ice warming to 0 °C needs $0.10(2100)(18)=%s$ J; whisky cooling to 0 °C releases $0.060(3000)(25)=%s$ J \quad 1M\\%s J exceeds %s J, but the remaining %s J is far from enough to melt all the ice, so the final temperature is 0 °C \quad 1\\Ice melted $=\dfrac{%s}{3.34\times10^{5}}=%s$ kg (about %s g) \quad 1A' % (sf(Ei6), sf(Er6), sf(Er6), sf(Ei6), sf(Er6 - Ei6), sf(Er6 - Ei6), sf(mel6), sf(mel6 * 1000)), '1M+1+1A'),
     P(1, 2, r'雖然冰塊的冷卻效果較好，有些人仍選用冰石。提出一個原因。', r'Although ice cubes cool the whisky more, some people still choose the stones. Suggest one reason.',
       r'冰石不會熔化，不會沖淡威士忌。 \quad 1', r'The stones do not melt, so they do not dilute the whisky. \quad 1', '1')],
    **tabs(rz, re_, [4.0, 3.2], rh=0.58)))
near(T6, 11.884, 1e-3)

# SQ7 易：5 g 蒸汽通入水
ms7, mw7, Tw7 = 0.005, 0.20, 20
T7 = (ms7 * LV + ms7 * CW * 100 + mw7 * CW * Tw7) / (ms7 * CW + mw7 * CW)
Q.append(sq(1,
    r'把 5.0 g、100 °C 的蒸汽通入 0.20 kg、20 °C 的水中，蒸汽全部凝結。' + NL_Z + GZ('cw lv'),
    r'5.0 g of steam at 100 °C is passed into 0.20 kg of water at 20 °C and all the steam condenses.' + NL_E + GE('cw lv'),
    [P(2, 3, r'求蒸汽凝結成 100 °C 的水時放出的熱。', r'Find the heat released when the steam condenses into water at 100 °C.',
       r'$0.005(2.26\times10^{6})$ \quad 1M\\$=%s$ J \quad 1A' % sci(ms7 * LV), r'$0.005(2.26\times10^{6})$ \quad 1M\\$=%s$ J \quad 1A' % sci(ms7 * LV), '1M+1A'),
     P(3, 4, r'求水的末溫。', r'Find the final temperature of the water.',
       r'$%s+0.005(4200)(100-T)=0.20(4200)(T-20)$ \quad 1M+1M\\$T=%s$ °C \quad 1A' % (sci(ms7 * LV), sf(T7)),
       r'$%s+0.005(4200)(100-T)=0.20(4200)(T-20)$ \quad 1M+1M\\$T=%s$ °C \quad 1A' % (sci(ms7 * LV), sf(T7)), '2M+1A')]))
near(T7, 35.075, 1e-3)

# SQ8 中：用熔冰求金屬比熱容量（圖）
mb, Tb, mm8 = 0.20, 100, 0.027
Em8 = mm8 * LF
cm8 = Em8 / (mb * Tb)
Q.append(sq(2,
    r'一名學生把一塊 0.20 kg 的金屬塊放在沸水中一段時間，然後迅速移到盛有 0 °C 碎冰及水的聚苯乙烯杯內，如下圖所示。金屬塊冷卻至 0 °C 時，量得有 0.027 kg 的冰熔化。' + GZ('lf'),
    r'A student leaves a 0.20 kg metal block in boiling water for some time and then quickly transfers it into a polystyrene cup containing crushed ice and water at 0 °C, as shown. When the block has cooled to 0 °C, 0.027 kg of ice is found to have melted.' + GE('lf'),
    [P(2, 3, r'求冰吸收的熱。', r'Find the heat absorbed by the ice.',
       r'$0.027(3.34\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % sf(Em8), r'$0.027(3.34\times10^{5})$ \quad 1M\\$=%s$ J \quad 1A' % sf(Em8), '1M+1A'),
     P(2, 3, r'求金屬的比熱容量。', r'Find the specific heat capacity of the metal.',
       r'$0.20\,c\,(100-0)=%s$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % (sf(Em8), sf(cm8)),
       r'$0.20\,c\,(100-0)=%s$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % (sf(Em8), sf(cm8)), '1M+1A'),
     P(1, 2, r'為何要用碎冰，而不用大冰塊？', r'Why is crushed ice used instead of large ice cubes?',
       r'碎冰與金屬塊及水的接觸較好，熱傳遞較快，混合物各處保持 0 °C。 \quad 1',
       r'Crushed ice makes better contact with the block and the water, so heat transfer is faster and the whole mixture stays at 0 °C. \quad 1', '1'),
     P(1, 2, r'若移動金屬塊時太慢，所得的比熱容量會偏大還是偏小？說明原因。', r'If the block is transferred too slowly, will the value of specific heat capacity obtained be too large or too small? Explain.',
       r'偏小：金屬塊在空氣中先散失了一些熱，熔化的冰較少。 \quad 1',
       r'Too small: the block loses some heat to the air first, so less ice melts. \quad 1', '1')],
    **figs(fig_cup, 'metal')))

# SQ9 難：蒸汽通入冰水混合物
mi9, mw9 = 0.30, 0.20
Em9 = mi9 * LF
ms9a = Em9 / (LV + CW * 100)
mtot9 = mi9 + mw9 + ms9a
E9b = mtot9 * CW * 30
ms9b = E9b / (LV + CW * 70)
Q.append(sq(3,
    r'一個容器盛有 0.30 kg 冰和 0.20 kg 水，兩者都是 0 °C。把 100 °C 的蒸汽通入容器。' + NL_Z + GZ('cw lf lv'),
    r'A container holds 0.30 kg of ice and 0.20 kg of water, both at 0 °C. Steam at 100 °C is passed into the container.' + NL_E + GE('cw lf lv'),
    [P(1, 2, r'求冰全部熔化所需的熱。', r'Find the heat needed to melt all the ice.',
       r'$0.30(3.34\times10^{5})=%s$ J \quad 1A' % sci(Em9), r'$0.30(3.34\times10^{5})=%s$ J \quad 1A' % sci(Em9), '1A'),
     P(2, 3, r'求冰剛好全部熔化時已凝結的蒸汽質量。', r'Find the mass of steam condensed when the ice has just completely melted.',
       r'每 kg 蒸汽凝結並冷卻至 0 °C 放出 $2.26\times10^{6}+4200(100)=%s$ J \quad 1M\\$m=\dfrac{%s}{%s}=%s$ kg \quad 1A' % (sci(LV + CW * 100), sci(Em9), sci(LV + CW * 100), sf(ms9a)),
       r'Each kg of steam condensing and cooling to 0 °C releases $2.26\times10^{6}+4200(100)=%s$ J \quad 1M\\$m=\dfrac{%s}{%s}=%s$ kg \quad 1A' % (sci(LV + CW * 100), sci(Em9), sci(LV + CW * 100), sf(ms9a)), '1M+1A'),
     P(3, 4, r'之後繼續通入蒸汽，直至容器內的水升至 30 °C。求還需要凝結多少蒸汽。', r'Steam continues to be passed in until the water in the container reaches 30 °C. Find the additional mass of steam that must condense.',
       r'水的質量 $=0.30+0.20+%s=%s$ kg \quad 1M\\$%s(4200)(30)=m[2.26\times10^{6}+4200(70)]$ \quad 1M\\$m=%s$ kg \quad 1A' % (sf(ms9a), sf(mtot9), sf(mtot9), sf(ms9b)),
       r'Mass of water $=0.30+0.20+%s=%s$ kg \quad 1M\\$%s(4200)(30)=m[2.26\times10^{6}+4200(70)]$ \quad 1M\\$m=%s$ kg \quad 1A' % (sf(ms9a), sf(mtot9), sf(mtot9), sf(ms9b)), '1M+1M+1A')]))

# SQ10 中：加冰後飲品溫度線圖
md10, Td10, mi10 = 0.20, 25, 0.10
mel10 = md10 * CW * Td10 / LF
left10 = mi10 - mel10
Pin = left10 * LF / ((12 - 1.5) * 60)
pts10 = [(0, 25), (1.5, 0), (12, 0), (16, Pin * 240 / ((md10 + mi10) * CW))]
Q.append(sq(2,
    r'在 $t=0$ 時，把 0.10 kg、0 °C 的冰塊放入杯內 0.20 kg、25 °C 的飲品中。飲品的比熱容量與水相同，杯的熱容量可忽略。下圖顯示飲品的溫度隨時間的變化。' + GZ('cw lf'),
    r'At $t=0$, 0.10 kg of ice cubes at 0 °C are put into 0.20 kg of a drink at 25 °C in a cup. The drink has the same specific heat capacity as water and the heat capacity of the cup is negligible. The graph shows how the temperature of the drink varies with time.' + GE('cw lf'),
    [P(2, 3, r'解釋為何飲品的溫度由 $t=1.5$ min 至 $t=12$ min 保持在 0 °C。', r'Explain why the temperature of the drink stays at 0 °C from $t=1.5$ min to $t=12$ min.',
       r'杯內仍有冰，冰和水並存。 \quad 1\\吸收的熱用來熔冰（作潛熱），溫度不變。 \quad 1',
       r'There is still ice in the cup; ice and water coexist. \quad 1\\The heat absorbed is used to melt the ice (as latent heat), so the temperature does not change. \quad 1', '1+1'),
     P(2, 3, r'假設首 1.5 min 內沒有熱由周圍傳入，求在 $t=1.5$ min 時杯內剩下的冰的質量。', r'Assuming no heat flows in from the surroundings during the first 1.5 min, find the mass of ice left in the cup at $t=1.5$ min.',
       r'熔冰 $=\dfrac{0.20(4200)(25)}{3.34\times10^{5}}=%s$ kg \quad 1M\\剩下 $0.10-%s=%s$ kg \quad 1A' % (sf(mel10), sf(mel10), sf(left10)),
       r'Ice melted $=\dfrac{0.20(4200)(25)}{3.34\times10^{5}}=%s$ kg \quad 1M\\Ice left $=0.10-%s=%s$ kg \quad 1A' % (sf(mel10), sf(mel10), sf(left10)), '1M+1A'),
     P(2, 3, r'1.5 min 後，熱由周圍傳入杯內，冰在 $t=12$ min 時剛好全部熔化。估算熱由周圍傳入的平均速率。', r'After 1.5 min, heat flows into the cup from the surroundings and the ice has just completely melted at $t=12$ min. Estimate the average rate at which heat flows in.',
       r'$P=\dfrac{%s(3.34\times10^{5})}{(12-1.5)\times60}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(left10), sf(Pin)),
       r'$P=\dfrac{%s(3.34\times10^{5})}{(12-1.5)\times60}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(left10), sf(Pin)), '1M+1A')],
    **figs(curve, pts10, 16, 1, 0, 30, 5, c=0.45, xt=2, yt=1)))

# ---------------- mix S ----------------
T1s = (0.30 * CW * 50 - 0.10 * LF) / (0.40 * CW)
Q.append(s(1, 3, 4,
    r'把 0.10 kg、0 °C 的冰放入 0.30 kg、50 °C 的水中，冰全部熔化。求末溫。' + NL_Z + GZ('cw lf'),
    r'0.10 kg of ice at 0 °C is put into 0.30 kg of water at 50 °C and all the ice melts. Find the final temperature.' + NL_E + GE('cw lf'),
    r'$0.30(4200)(50-T)=0.10(3.34\times10^{5})+0.10(4200)T$ \quad 1M+1M\\$T=%s$ °C \quad 1A' % sf(T1s),
    r'$0.30(4200)(50-T)=0.10(3.34\times10^{5})+0.10(4200)T$ \quad 1M+1M\\$T=%s$ °C \quad 1A' % sf(T1s)))

Ei2 = 0.12 * CI * 15
Q.append(s(1, 2, 3,
    r'0.12 kg、$-15$ °C 的冰升溫至 0 °C 所需的熱，全部來自一些 30 °C 的水冷卻至 0 °C。求水的質量。' + GZ('ci cw'),
    r'The heat needed to warm 0.12 kg of ice from $-15$ °C to 0 °C all comes from some water at 30 °C cooling to 0 °C. Find the mass of the water.' + GE('ci cw'),
    r'$0.12(2100)(15)=m(4200)(30)$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(Ei2 / (CW * 30)),
    r'$0.12(2100)(15)=m(4200)(30)$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(Ei2 / (CW * 30))))

T3s = ((0.25 * CW + 120) * 40 - 0.04 * LF) / (0.25 * CW + 120 + 0.04 * CW)
Q.append(s(2, 3, 4,
    r'一個熱容量為 120 J °C$^{-1}$ 的保溫瓶盛有 0.25 kg、40 °C 的水，瓶與水溫度相同。加入 0.040 kg、0 °C 的冰，冰全部熔化。求末溫。假設沒有熱散失到周圍。' + GZ('cw lf'),
    r'A vacuum flask of heat capacity 120 J °C$^{-1}$ contains 0.25 kg of water at 40 °C, the flask being at the same temperature. 0.040 kg of ice at 0 °C is added and all of it melts. Find the final temperature. Assume no heat is lost to the surroundings.' + GE('cw lf'),
    r'$[0.25(4200)+120](40-T)$ \quad 1M\\$=0.040(3.34\times10^{5})+0.040(4200)T$ \quad 1M\\$T=%s$ °C \quad 1A' % sf(T3s),
    r'$[0.25(4200)+120](40-T)$ \quad 1M\\$=0.040(3.34\times10^{5})+0.040(4200)T$ \quad 1M\\$T=%s$ °C \quad 1A' % sf(T3s)))

T4s = (0.60 * CW * 80 - 0.15 * (CI * 10 + LF)) / (0.60 * CW + 0.15 * CW)
Q.append(s(2, 3, 4,
    r'把 0.15 kg、$-10$ °C 的冰放入 0.60 kg、80 °C 的湯中，冰全部熔化。湯的比熱容量與水相同。求末溫。' + NL_Z + GZ('ci cw lf'),
    r'0.15 kg of ice at $-10$ °C is put into 0.60 kg of soup at 80 °C and all the ice melts. The soup has the same specific heat capacity as water. Find the final temperature.' + NL_E + GE('ci cw lf'),
    r'$0.60(4200)(80-T)$ \quad 1M\\$=0.15(2100)(10)+0.15(3.34\times10^{5})+0.15(4200)T$ \quad 1M\\$T=%s$ °C \quad 1A' % sf(T4s),
    r'$0.60(4200)(80-T)$ \quad 1M\\$=0.15(2100)(10)+0.15(3.34\times10^{5})+0.15(4200)T$ \quad 1M\\$T=%s$ °C \quad 1A' % sf(T4s)))
near(T4s, 47.095, 1e-3)

mel5s = 0.18 * CW * 35 / LF
Q.append(s(2, 3, 4,
    r'把 0.25 kg、0 °C 的冰放入 0.18 kg、35 °C 的水中。求達至熱平衡時剩下的冰的質量。' + NL_Z + GZ('cw lf'),
    r'0.25 kg of ice at 0 °C is put into 0.18 kg of water at 35 °C. Find the mass of ice left when thermal equilibrium is reached.' + NL_E + GE('cw lf'),
    r'水降至 0 °C 放出 $0.18(4200)(35)=%s$ J \quad 1M\\熔冰 $\dfrac{%s}{3.34\times10^{5}}=%s$ kg \quad 1M\\剩下 $0.25-%s=%s$ kg（末溫 0 °C） \quad 1A' % (sf(0.18 * CW * 35), sf(0.18 * CW * 35), sf(mel5s), sf(mel5s), sf(0.25 - mel5s)),
    r'Water cooling to 0 °C releases $0.18(4200)(35)=%s$ J \quad 1M\\Ice melted $=\dfrac{%s}{3.34\times10^{5}}=%s$ kg \quad 1M\\Ice left $=0.25-%s=%s$ kg (final temperature 0 °C) \quad 1A' % (sf(0.18 * CW * 35), sf(0.18 * CW * 35), sf(mel5s), sf(mel5s), sf(0.25 - mel5s))))
near(mel5s, 26460 / 3.34e5)

ms6, mi6 = 0.030, 0.070
need6 = mi6 * (CI * 10 + LF + CW * 100)
cond6 = need6 / LV
assert cond6 < ms6
Q.append(s(3, 3, 4,
    r'把 0.030 kg、100 °C 的蒸汽與 0.070 kg、$-10$ °C 的冰放在一個密封的隔熱容器內混合。證明最後的溫度是 100 °C，並求最後剩下多少蒸汽。' + GZ('ci cw lf lv'),
    r'0.030 kg of steam at 100 °C and 0.070 kg of ice at $-10$ °C are mixed in a sealed, insulated container. Show that the final temperature is 100 °C and find the mass of steam left at the end.' + GE('ci cw lf lv'),
    r'冰升溫、熔化並升至 100 °C 需 $0.070[2100(10)+3.34\times10^{5}+4200(100)]=%s$ J，少於全部蒸汽凝結放出的 $0.030(2.26\times10^{6})=%s$ J，所以末溫是 100 °C \quad 1M\\凝結的蒸汽 $=\dfrac{%s}{2.26\times10^{6}}=%s$ kg \quad 1M\\剩下 $0.030-%s=%s$ kg \quad 1A' % (sf(need6), sf(ms6 * LV), sf(need6), sf(cond6), sf(cond6), sf(ms6 - cond6)),
    r'Warming the ice, melting it and heating it to 100 °C needs $0.070[2100(10)+3.34\times10^{5}+4200(100)]=%s$ J, less than the $0.030(2.26\times10^{6})=%s$ J released if all the steam condenses, so the final temperature is 100 °C \quad 1M\\Steam condensed $=\dfrac{%s}{2.26\times10^{6}}=%s$ kg \quad 1M\\Steam left $=0.030-%s=%s$ kg \quad 1A' % (sf(need6), sf(ms6 * LV), sf(need6), sf(cond6), sf(cond6), sf(ms6 - cond6))))
near(cond6, 54250 / 2.26e6)


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    alloc = {'app': (17, 10, 7), 'multi': (17, 10, 7), 'mix': (16, 10, 6)}
    for tp, (a, b, c) in alloc.items():
        k = Counter(q['kind'] for q in Q if q['topic'] == tp)
        assert (k['MC'], k['SQ'], k['S']) == (a, b, c), (tp, k)
    assert len(Q) == 100
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert min(ans.values()) >= 10, ans
    pct = re.compile(r'(?<!\\)%')

    def texts(q):
        for k, v in q.items():
            if isinstance(v, str) and not k.startswith('fig'):
                yield v
            elif isinstance(v, list):
                for x in v:
                    if isinstance(x, str):
                        yield x
                    elif isinstance(x, dict):
                        for kk, vv in x.items():
                            if isinstance(vv, str) and not kk.startswith('fig'):
                                yield vv
    for q in Q:
        for t in texts(q):
            assert not pct.search(t), t
            assert t.count('$') % 2 == 0, t
            assert '<br' not in t and '上題' not in t, t
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh']
            assert 2 <= len(q['parts']) <= 4, q['zh']
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    return d, ans


_selfcheck()
