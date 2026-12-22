# A5 新題 批次 A5-b5：分子運動論公式（kinetic）、理想氣體物態方程（ideal）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401
import math

TOPICS = {'kinetic': {'zh': '分子運動論公式', 'en': 'Kinetic theory equation'},
          'ideal': {'zh': '理想氣體物態方程', 'en': 'Ideal gas equation'}}
T = 'kinetic'
R, NA = 8.31, 6.02e23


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
        e += 1
        m = x / 10 ** e
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def nm(x, n=3):
    """一般數字：太大或太小用科學記數（不含 $）。"""
    if x != 0 and (abs(x) >= 1e5 or abs(x) < 1e-2):
        return sci(x, n)
    return sf(x, n)


def u(x, unit, n=3):
    """選項：'$數字$ 單位'。"""
    return '$%s$ %s' % (nm(x, n), unit) if unit else '$%s$' % nm(x, n)


C = '\u00b0C'
MS = r'm s$^{-1}$'
KZ = r'（$R=8.31$ J mol$^{-1}$ K$^{-1}$，$N_\mathrm{A}=6.02\times10^{23}$ mol$^{-1}$）'
KE = r' ($R=8.31$ J mol$^{-1}$ K$^{-1}$, $N_\mathrm{A}=6.02\times10^{23}$ mol$^{-1}$)'
RZ = r'（$R=8.31$ J mol$^{-1}$ K$^{-1}$）'
RE = r' ($R=8.31$ J mol$^{-1}$ K$^{-1}$)'
KIN = r'$pV=\dfrac{1}{3}Nm\overline{c^2}$'
EK = r'$E_\mathrm{K}=\dfrac{3RT}{2N_\mathrm{A}}$'
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'


def dimv(x, y1, y2, lab, side='right'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x, y1, x, y2, side, lab))


def dimh(x1, x2, y, lab, side='below'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x1, y, x2, y, side, lab))


# ---------------- 圖：方格坐標圖 ----------------
def graph(xr, yr, xlab, ylab, items='', s=0.5, xt=None, yt=None, xfmt='%g', yfmt='%g'):
    """xr=(x0,x1,dx)、yr=(y0,y1,dy)：每格 dx、dy，每格 s cm 正方形。"""
    x0, x1, dx = xr
    y0, y1, dy = yr
    nx, ny = round((x1 - x0) / dx), round((y1 - y0) / dy)
    X = lambda v: (v - x0) / dx * s
    Y = lambda v: (v - y0) / dy * s
    W, H = nx * s, ny * s
    b = PIC + r'\draw[gray!45,line width=0.25pt,step=%.3f] (0,0) grid (%.3f,%.3f);' % (s, W, H)
    b += r'\draw[thick,%s] (0,0) -- (%.3f,0) node[right] {%s};' % (AR, W + 0.45, xlab)
    b += r'\draw[thick,%s] (0,0) -- (0,%.3f) node[above] {%s};' % (AR, H + 0.45, ylab)
    xt, yt = xt or 2, yt or 2
    for i in range(xt, nx + 1, xt):
        v = x0 + i * dx
        b += r'\draw (%.3f,0) -- ++(0,-0.08); \node[below,font=\footnotesize,inner sep=2pt] at (%.3f,-0.05) {%s};' % (X(v), X(v), xfmt % v)
    for j in range(yt, ny + 1, yt):
        v = y0 + j * dy
        b += r'\draw (0,%.3f) -- ++(-0.08,0); \node[left,font=\footnotesize,inner sep=2pt] at (-0.05,%.3f) {%s};' % (Y(v), Y(v), yfmt % v)
    b += r'\node[below left,font=\footnotesize,inner sep=1.5pt] at (0,0) {0};'
    b += items(X, Y) if callable(items) else items
    return b + END


def line(X, Y, x1, y1, x2, y2, opt='thick'):
    return r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, X(x1), Y(y1), X(x2), Y(y2))


def dot(X, Y, x, y, lab=None, pos='above left'):
    s = r'\fill (%.3f,%.3f) circle (1.5pt);' % (X(x), Y(y))
    if lab:
        s += r'\node[%s,inner sep=2pt,fill=white] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), lab)
    return s


# ---------------- 圖：表格 ----------------
def table(rows, hw=2.6, cw=1.45, rh=0.62):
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


# ---------------- 圖：裝置 ----------------
def gauge(x, y, r=0.42, lab=None, side='above'):
    s = r'\draw[thick,fill=white] (%.3f,%.3f) circle (%.3f);' % (x, y, r)
    for a in range(-30, 211, 30):
        c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        s += r'\draw[line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x + 0.78 * r * c, y + 0.78 * r * sn, x + r * c, y + r * sn)
    s += r'\draw[thick,-{Stealth[length=1.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f); \fill (%.3f,%.3f) circle (0.6pt);' % (
        x, y, x + 0.6 * r * math.cos(math.radians(50)), y + 0.6 * r * math.sin(math.radians(50)), x, y)
    if lab:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (side, x + (r if side == 'right' else 0), y + (r if side == 'above' else 0), lab)
    return s


def molecules(x0, y0, x1, y1, n=9, seed=3, arrows=True, skip=()):
    """在長方形內畫 n 個分子（小圓）及速度箭咀，位置固定（偽隨機）。"""
    import random
    rnd = random.Random(seed)
    s = ''
    cols = 3
    rows = (n + cols - 1) // cols
    k = 0
    for i in range(rows):
        for j in range(cols):
            if k >= n:
                break
            x = x0 + (j + 0.5) * (x1 - x0) / cols + rnd.uniform(-0.12, 0.12)
            y = y0 + (i + 0.5) * (y1 - y0) / rows + rnd.uniform(-0.1, 0.1)
            if k in skip:
                k += 1
                continue
            s += r'\fill (%.3f,%.3f) circle (0.06);' % (x, y)
            if arrows:
                a = rnd.uniform(0, 360)
                L = rnd.uniform(0.22, 0.38)
                s += r'\draw[-{Stealth[length=1.2mm]},line width=0.4pt] (%.3f,%.3f) -- ++(%.3f,%.3f);' % (
                    x, y, L * math.cos(math.radians(a)), L * math.sin(math.radians(a)))
            k += 1
    return s


def cylinder_fig(L, gas, data):
    """氣瓶（附壓強計），瓶身寫氣體名稱及數據（data：多行，用 \\\\ 分行）。"""
    t = {'zh': '壓強計', 'en': 'pressure gauge'}[L]
    s = PIC
    s += r'\draw[thick,fill=gray!12,rounded corners=10pt] (0,0) rectangle (1.8,3.6);'
    s += r'\draw[thick,fill=gray!30] (0.65,3.6) rectangle (1.15,4.0);'
    s += r'\draw[thick] (1.15,3.72) -- (2.0,3.72) (1.15,3.88) -- (2.0,3.88);'
    s += gauge(2.42, 3.8, 0.42, t, 'right')
    s += r'\node[align=center] at (0.9,2.6) {%s};' % gas
    s += r'\node[right,align=left,font=\footnotesize] at (2.1,1.6) {%s};' % data
    return s + END


def flask_bath(L, t1=None, extra=''):
    """密封燒瓶浸在水浴中，溫度計在水中。"""
    t = {'zh': ('密封燒瓶', '水', '加熱', '氣體'), 'en': ('sealed flask', 'water', 'heat', 'gas')}[L]
    s = PIC
    s += r'\fill[gray!15] (0,0) rectangle (4.0,2.7);'
    s += r'\draw[thick] (0,3.2) -- (0,0) -- (4.0,0) -- (4.0,3.2);'
    s += r'\draw (0,2.7) -- (4.0,2.7);'
    s += r'\draw[thick,fill=white] (1.35,1.3) circle (0.85);'
    s += r'\fill[white] (1.18,2.05) rectangle (1.52,3.3);'
    s += r'\draw[thick] (1.18,2.12) -- (1.18,3.3) (1.52,2.12) -- (1.52,3.3);'
    s += r'\fill[black] (1.1,3.3) rectangle (1.6,3.55);'
    s += molecules(0.8, 0.75, 1.9, 1.85, n=6, seed=5)
    s += r'\draw[thin] (1.6,3.42) -- (2.2,3.75) node[right] {%s};' % t[0]
    s += thermometer(3.1, 0.45, length=3.1, level=0.4)
    s += r'\node[font=\footnotesize] at (2.45,0.28) {%s};' % t[1]
    s += r'\draw[%s,thick] (2.0,-0.85) -- (2.0,-0.12); \node[left] at (2.0,-0.6) {%s};' % (AR, t[2])
    if t1:
        s += r'\node[right,inner sep=3pt] at (3.25,2.2) {%s};' % t1
    s += extra
    return s + END


def wall_fig(L, ulab='$u$', Llab='$L$', m_lab='$m$'):
    """長方體容器側視：一個分子以速率 u 垂直撞向右壁 X，距離 L。"""
    t = {'zh': ('器壁 X', '器壁 Y', '分子'), 'en': ('wall X', 'wall Y', 'molecule')}[L]
    s = PIC
    s += r'\draw[thick] (0,0) rectangle (5.0,2.2);'
    s += r'\fill[gray!35] (5.0,0) rectangle (5.2,2.2); \fill[gray!35] (-0.2,0) rectangle (0,2.2);'
    s += r'\node[above] at (5.1,2.2) {%s}; \node[above] at (-0.1,2.2) {%s};' % (t[0], t[1])
    s += r'\fill (2.2,1.1) circle (0.12);'
    s += r'\node[below,inner sep=4pt] at (2.2,1.0) {%s %s};' % (t[2], m_lab)
    s += r'\draw[thick,-{Stealth[length=2.2mm]}] (2.4,1.1) -- (3.6,1.1) node[midway,above] {%s};' % ulab
    s += dimh(0, 5.0, -0.35, Llab)
    return s + END


def cube_fig(L):
    """邊長 L 的立方體容器（斜投影），一個分子速度分量 u 垂直於陰影面 X。"""
    t = {'zh': ('面 X', '分子', '質量 $m$'), 'en': ('face X', 'molecule', 'mass $m$')}[L]
    a, dx, dy = 3.0, 1.2, 0.9
    s = PIC
    s += r'\draw[thick,fill=gray!30] (%.2f,0) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- cycle;' % (a, a + dx, dy, a + dx, a + dy, a, a)
    s += r'\draw[thick] (0,0) rectangle (%.2f,%.2f);' % (a, a)
    s += r'\draw[thick] (0,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f);' % (a, dx, a + dy, a + dx, a + dy, a, a)
    s += r'\draw[dashed] (0,0) -- (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (dx, dy, a + dx, dy, dx, dy, dx, a + dy)
    s += r'\fill (1.6,1.6) circle (0.1);'
    s += r'\node[below,inner sep=3pt,align=center,font=\footnotesize] at (1.6,1.5) {%s\\%s};' % (t[1], t[2])
    s += r'\draw[thick,-{Stealth[length=2.2mm]}] (1.75,1.6) -- (2.8,1.6) node[midway,above] {$u$};'
    s += r'\node[right] at (%.2f,%.2f) {%s};' % (a + dx + 0.05, a / 2 + dy / 2, t[0])
    s += dimh(0, a, -0.35, '$L$')
    s += dimv(-0.35, 0, a, '$L$', 'left')
    return s + END


def piston_fig(L, lab=None):
    """水平氣缸，右邊是活塞，內有氣體分子。"""
    t = {'zh': ('氣體', '活塞', '氣缸'), 'en': ('gas', 'piston', 'cylinder')}[L]
    s = PIC
    s += r'\draw[thick] (5.2,0) -- (0,0) -- (0,2.0) -- (5.2,2.0);'
    s += r'\fill[gray!55] (3.6,0.03) rectangle (3.9,1.97);'
    s += r'\draw[thick] (3.9,0.92) -- (5.6,0.92) (3.9,1.08) -- (5.6,1.08) (5.6,0.6) -- (5.6,1.4);'
    s += molecules(0.2, 0.15, 3.4, 1.85, n=9, seed=11, skip=(4,))
    s += r'\node[fill=white,inner sep=1pt] at (1.8,1.0) {%s};' % t[0]
    s += r'\draw[thin] (3.75,1.97) -- (4.2,2.5) node[right] {%s};' % t[1]
    s += r'\node[below,inner sep=3pt] at (1.8,0) {%s};' % t[2]
    if lab:
        s += r'\node[right,align=left] at (5.8,1.0) {%s};' % lab
    return s + END


def syringe_fig(L, vread):
    t = {'zh': ('注射器', '封口', '柱塞', '空氣'), 'en': ('syringe', 'sealed nozzle', 'plunger', 'air')}[L]
    s = PIC
    s += r'\draw[thick] (1.2,-0.4) -- (5.6,-0.4) (1.2,0.4) -- (5.6,0.4) (1.2,-0.4) -- (1.2,-0.12) -- (0.6,-0.12) (1.2,0.4) -- (1.2,0.12) -- (0.6,0.12);'
    s += r'\fill[black] (0.4,-0.18) rectangle (0.6,0.18);'
    s += r'\draw[thick] (5.6,-0.6) -- (5.6,0.6);'
    for i in range(0, 11):
        x = 1.4 + i * 0.4
        s += r'\draw[line width=0.3pt] (%.2f,0.4) -- ++(0,%.2f);' % (x, -0.2 if i % 5 == 0 else -0.11)
    s += r'\fill[gray!60] (4.0,-0.38) rectangle (4.18,0.38);'
    s += r'\draw[thick] (4.18,-0.08) rectangle (6.6,0.08); \draw[thick] (6.6,-0.45) rectangle (6.75,0.45);'
    s += r'\node[below,inner sep=3pt] at (3.4,-0.4) {%s};' % t[0]
    s += r'\node[font=\footnotesize] at (2.6,0) {%s};' % t[3]
    s += r'\draw[thin] (0.5,0.18) -- (0.3,0.8) node[above] {%s};' % t[1]
    s += r'\draw[thin] (4.09,0.38) -- (4.6,0.95) node[right] {%s};' % t[2]
    s += r'\node[above,inner sep=3pt] at (2.6,0.4) {%s};' % vread
    return s + END


def two_flasks(L, a, b_):
    t = {'zh': ('活栓（關上）', '容器 X', '容器 Y'), 'en': ('tap (closed)', 'container X', 'container Y')}[L]
    s = PIC
    s += r'\draw[thick,fill=gray!12] (0,0) rectangle (2.4,1.8); \draw[thick,fill=gray!12] (5.0,0) rectangle (7.8,1.8);'
    s += r'\draw[thick] (2.4,0.82) -- (5.0,0.82) (2.4,0.98) -- (5.0,0.98);'
    s += r'\draw[thick,fill=white] (3.7,0.9) circle (0.2); \draw[thick] (3.7,0.66) -- (3.7,1.14);'
    s += r'\node[above,inner sep=4pt] at (3.7,1.1) {%s};' % t[0]
    s += r'\node[align=center] at (1.2,0.9) {%s};' % a
    s += r'\node[align=center] at (6.4,0.9) {%s};' % b_
    s += r'\node[below] at (1.2,0) {%s}; \node[below] at (6.4,0) {%s};' % (t[1], t[2])
    return s + END


def two_baths(L, la, lb):
    """兩個相同的密封玻璃泡以幼管相連，各浸在不同溫度的水浴中。"""
    t = {'zh': ('玻璃泡 A', '玻璃泡 B', '幼管'), 'en': ('bulb A', 'bulb B', 'narrow tube')}[L]
    s = PIC
    for x0, lab, tl in ((0, t[0], la), (4.6, t[1], lb)):
        s += r'\fill[gray!15] (%.2f,0) rectangle (%.2f,2.2);' % (x0, x0 + 2.8)
        s += r'\draw[thick] (%.2f,2.7) -- (%.2f,0) -- (%.2f,0) -- (%.2f,2.7);' % (x0, x0, x0 + 2.8, x0 + 2.8)
        s += r'\draw (%.2f,2.2) -- (%.2f,2.2);' % (x0, x0 + 2.8)
        s += r'\draw[thick,fill=white] (%.2f,1.1) circle (0.7);' % (x0 + 1.1)
        s += thermometer(x0 + 2.3, 0.35, length=2.6, level=0.3 if x0 == 0 else 0.8)
        s += r'\node[below,align=center,inner sep=3pt] at (%.2f,0) {%s\\%s};' % (x0 + 1.4, lab, tl)
    # 幼管
    s += r'\fill[white] (0.98,1.75) rectangle (1.22,3.3); \fill[white] (5.58,1.75) rectangle (5.82,3.3);'
    s += r'\draw[thick] (0.98,1.77) -- (0.98,3.42) -- (5.82,3.42) -- (5.82,1.77);'
    s += r'\draw[thick] (1.22,1.77) -- (1.22,3.18) -- (5.58,3.18) -- (5.58,1.77);'
    s += r'\node[above] at (3.4,3.42) {%s};' % t[2]
    return s + END


def mini_graphs(kinds, xlab, ylab):
    """四幅小線圖 A–D。kinds：'o' 過原點直線、'i' 正截距直線、'r' 平方根曲線、'q' 抛物線、'h' 水平線、'n' 負截距（x 軸截距為正）。"""
    s = PIC
    w, h = 2.2, 1.8
    for k, kind in enumerate(kinds):
        x0 = k * 3.3
        s += r'\draw[thick,-{Stealth[length=1.6mm]}] (%.2f,0) -- (%.2f,0) node[right,font=\footnotesize] {%s};' % (x0, x0 + w, xlab)
        s += r'\draw[thick,-{Stealth[length=1.6mm]}] (%.2f,0) -- (%.2f,%.2f) node[above,font=\footnotesize] {%s};' % (x0, x0, h, ylab)
        s += r'\node[below left,font=\footnotesize,inner sep=1pt] at (%.2f,0) {0};' % x0
        if kind == 'o':
            s += r'\draw[very thick] (%.2f,0) -- (%.2f,1.4);' % (x0, x0 + 1.8)
        elif kind == 'i':
            s += r'\draw[very thick] (%.2f,0.55) -- (%.2f,1.5);' % (x0, x0 + 1.8)
        elif kind == 'n':
            s += r'\draw[very thick] (%.2f,0) -- (%.2f,1.4);' % (x0 + 0.55, x0 + 1.8)
        elif kind == 'h':
            s += r'\draw[very thick] (%.2f,0.9) -- (%.2f,0.9);' % (x0, x0 + 1.8)
        elif kind in 'rq':
            f = (lambda z: 1.4 * math.sqrt(z / 1.8)) if kind == 'r' else (lambda z: 1.4 * (z / 1.8) ** 2)
            pts = ' -- '.join('(%.3f,%.3f)' % (x0 + 1.8 * i / 40, f(1.8 * i / 40)) for i in range(41))
            s += r'\draw[very thick] %s;' % pts
        s += r'\node[font=\bfseries] at (%.2f,-0.6) {%s};' % (x0 + w / 2, 'ABCD'[k])
    return s + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目建構 ----------------
CHECK = []
Q = []


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, keys=None, **kw):
    """keys：與 [correct]+wrong 對應的排序值（數值題由小至大排列，答案字母自動計）；否則用 letter 插入。"""
    allo = [correct] + list(wrong)
    assert len(allo) == 4
    if keys is not None:
        order = sorted(range(4), key=lambda i: keys[i])
        opts = [allo[i] for i in order]
        letter = 'ABCD'[order.index(0)]
    else:
        opts = list(wrong)
        opts.insert('ABCD'.index(letter), correct)
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        CHECK.append((d['opts_zh'], correct[0] if isinstance(correct, tuple) else correct, letter))
        CHECK.append((d['opts_en'], correct[1] if isinstance(correct, tuple) else correct, letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, correct, letter))
    d.update(kw)
    Q.append(d)
    return d


def mcv(diff, zh, en, vals, unit, why_zh, why_en, n=3, **kw):
    """數值 MC：vals[0] 為正確值，其餘為錯誤值；選項由小至大排列。"""
    opts = [u(v, unit, n) for v in vals]
    return mc(diff, zh, en, opts[0], opts[1:], why_zh, why_en, keys=list(vals), **kw)


ST = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
      '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
      '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}


def mst(diff, zh, en, cor, wrong, letter, why_zh, why_en, **kw):
    """判斷題：cor、wrong 用 '12' 等代碼。"""
    return mc(diff, zh, en, ST[cor], [ST[w] for w in wrong], why_zh, why_en, letter=letter, **kw)


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


def crms(Tk, M):
    return math.sqrt(3 * R * Tk / M)


def ek(Tk):
    return 3 * R * Tk / (2 * NA)


# =====================================================================
# kinetic：MC（33 題）
# =====================================================================
T = 'kinetic'

# ---- 易 ----
p, rho = 1.00e5, 1.62
c = math.sqrt(3 * p / rho)
mcv(1, r'在某溫度下，氬氣的密度為 1.62 kg m$^{-3}$，壓強為 $1.00\times10^{5}$ Pa。氬原子的方均根速率是多少？',
    r'At a certain temperature, argon has a density of 1.62 kg m$^{-3}$ and a pressure of $1.00\times10^{5}$ Pa. What is the r.m.s. speed of the argon atoms?',
    [c, math.sqrt(p / rho), math.sqrt(p / (3 * rho)), 3 * p / rho], MS,
    r'$p=\dfrac{1}{3}\rho\overline{c^2}$，$\sqrt{\overline{c^2}}=\sqrt{\dfrac{3p}{\rho}}=\sqrt{\dfrac{3(1.00\times10^{5})}{1.62}}=%s$ m s$^{-1}$。漏了 3 得 %s；把 3 放在分母得 %s；忘記開方得 $%s$。' % (
        sf(c), sf(math.sqrt(p / rho)), sf(math.sqrt(p / (3 * rho))), sci(3 * p / rho)),
    r'$p=\dfrac{1}{3}\rho\overline{c^2}$, so $\sqrt{\overline{c^2}}=\sqrt{\dfrac{3p}{\rho}}=\sqrt{\dfrac{3(1.00\times10^{5})}{1.62}}=%s$ m s$^{-1}$. Omitting the 3 gives %s; putting 3 in the denominator gives %s; forgetting the square root gives $%s$.' % (
        sf(c), sf(math.sqrt(p / rho)), sf(math.sqrt(p / (3 * rho))), sci(3 * p / rho)))

E = ek(310)
mcv(1, r'人體內某氣泡中氣體的溫度為 37 %s。氣體分子的平均動能是多少？%s' % (C, KZ),
    r'The gas in a small bubble inside the human body is at 37 %s. What is the average kinetic energy of the gas molecules?%s' % (C, KE),
    [E, 2 * E, R * 310 / NA, 1.5 * R * 310], 'J',
    r'%s$=\dfrac{3(8.31)(310)}{2(6.02\times10^{23})}=%s$ J。漏了 $\dfrac{1}{2}$ 得 $%s$ J；漏了 $\dfrac{3}{2}$ 得 $%s$ J；%s J 是一摩爾氣體的總動能。' % (
        EK, sci(E), sci(2 * E), sci(R * 310 / NA), sf(1.5 * R * 310)),
    r'%s$=\dfrac{3(8.31)(310)}{2(6.02\times10^{23})}=%s$ J. Omitting the $\dfrac{1}{2}$ gives $%s$ J; omitting $\dfrac{3}{2}$ gives $%s$ J; %s J is the total kinetic energy of one mole.' % (
        EK, sci(E), sci(2 * E), sci(R * 310 / NA), sf(1.5 * R * 310)))

mcv(1, r'某氣體在 250 K 時分子的方均根速率為 420 m s$^{-1}$。在 1000 K 時，方均根速率是多少？',
    r'The r.m.s. speed of the molecules of a gas at 250 K is 420 m s$^{-1}$. What is the r.m.s. speed at 1000 K?',
    [840, 420 * math.sqrt(2), 1680, 210], MS,
    r'$\sqrt{\overline{c^2}}\propto\sqrt{T}$，$T$ 增至 4 倍，方均根速率增至 2 倍：$420\times2=840$ m s$^{-1}$。1680 m s$^{-1}$ 誤以為與 $T$ 成正比；594 m s$^{-1}$ 誤以為只乘 $\sqrt{2}$。',
    r'$\sqrt{\overline{c^2}}\propto\sqrt{T}$. $T$ becomes 4 times, so the r.m.s. speed doubles: $420\times2=840$ m s$^{-1}$. 1680 m s$^{-1}$ wrongly takes it as proportional to $T$; 594 m s$^{-1}$ wrongly multiplies by $\sqrt{2}$ only.')

mc(1, r'一個房間內有一瓶氦氣及一瓶氖氣，兩者溫度相同。下列哪一個物理量對兩種氣體都相同？',
   r'A cylinder of helium and a cylinder of neon are in the same room at the same temperature. Which of the following quantities is the same for both gases?',
   ('分子的平均動能', 'the average kinetic energy of the molecules'),
   [('分子的方均根速率', 'the r.m.s. speed of the molecules'),
    ('每個分子的質量', 'the mass of each molecule'),
    ('氣體的密度', 'the density of the gas')],
   r'平均動能 %s 只取決於絕對溫度，所以兩者相同。氖原子較重，方均根速率較小；兩瓶氣體的壓強未知，密度不一定相同。' % EK,
   r'The average kinetic energy %s depends only on the absolute temperature, so it is the same. Neon atoms are heavier and have a smaller r.m.s. speed; the pressures are unknown, so the densities need not be equal.' % EK,
   letter='A')

p, c = 1.2e5, 600
rho = 3 * p / c ** 2
mcv(1, r'某氣體的壓強為 $1.2\times10^{5}$ Pa，分子的方均根速率為 600 m s$^{-1}$。氣體的密度是多少？',
    r'A gas has a pressure of $1.2\times10^{5}$ Pa and the r.m.s. speed of its molecules is 600 m s$^{-1}$. What is the density of the gas?',
    [rho, p / c ** 2, p / (3 * c ** 2), 3 * p / c], r'kg m$^{-3}$',
    r'$\rho=\dfrac{3p}{\overline{c^2}}=\dfrac{3(1.2\times10^{5})}{600^2}=%s$ kg m$^{-3}$。漏了 3 得 %s；3 放錯位置得 %s；速率沒有平方得 %s。' % (
        sf(rho, 2), sf(p / c ** 2), sf(p / (3 * c ** 2)), sf(3 * p / c)),
    r'$\rho=\dfrac{3p}{\overline{c^2}}=\dfrac{3(1.2\times10^{5})}{600^2}=%s$ kg m$^{-3}$. Omitting the 3 gives %s; putting the 3 in the wrong place gives %s; not squaring the speed gives %s.' % (
        sf(rho, 2), sf(p / c ** 2), sf(p / (3 * c ** 2)), sf(3 * p / c)), n=3)

m = 0.044 / NA
mcv(1, r'二氧化碳的摩爾質量為 44 g mol$^{-1}$。在 %s 中，二氧化碳分子的 $m$ 是多少？（$N_\mathrm{A}=6.02\times10^{23}$ mol$^{-1}$）' % KIN,
    r'The molar mass of carbon dioxide is 44 g mol$^{-1}$. In %s, what is the value of $m$ for carbon dioxide molecules? ($N_\mathrm{A}=6.02\times10^{23}$ mol$^{-1}$)' % KIN,
    [m, 44 / NA, 0.044 * NA, NA / 0.044], 'kg',
    r'$m$ 是一個分子的質量：$m=\dfrac{0.044}{6.02\times10^{23}}=%s$ kg。用 44 g 而沒有轉為 kg 得 $%s$；乘或除錯得另外兩個選項。' % (sci(m), sci(44 / NA)),
    r'$m$ is the mass of one molecule: $m=\dfrac{0.044}{6.02\times10^{23}}=%s$ kg. Using 44 g without converting to kg gives $%s$; multiplying instead of dividing gives the other options.' % (sci(m), sci(44 / NA)))

mc(1, r'下列哪一幅線圖最能表示理想氣體分子的平均動能 $E_\mathrm{K}$ 怎樣隨絕對溫度 $T$ 改變？',
   r'Which graph best shows how the average kinetic energy $E_\mathrm{K}$ of the molecules of an ideal gas varies with the absolute temperature $T$?',
   'B', ['A', 'C', 'D'],
   r'%s，$E_\mathrm{K}\propto T$，線圖是通過原點的直線。A 在 $T=0$ 時 $E_\mathrm{K}$ 不為零（若橫軸是攝氏溫度才會有正截距）；C 是平方根曲線（方均根速率對 $T$ 的形狀）；D 表示在某個高於 0 K 的溫度時平均動能已為零，並不正確。' % EK,
   r'%s, so $E_\mathrm{K}\propto T$: a straight line through the origin. A gives a non-zero $E_\mathrm{K}$ at $T=0$ (a positive intercept would only appear if the horizontal axis were the Celsius temperature); C is a square-root curve (the shape for the r.m.s. speed against $T$); D wrongly implies that the average KE is already zero at some temperature above 0 K.' % EK,
   letter='B', fig=mini_graphs(['i', 'o', 'r', 'n'], '$T$', '$E_\\mathrm{K}$'), optfig=True)

mc(1, r'一個容器內有氫氣（摩爾質量 2 g mol$^{-1}$）及氧氣（摩爾質量 32 g mol$^{-1}$）的混合物。氫分子的方均根速率與氧分子的方均根速率之比是多少？',
   r'A container holds a mixture of hydrogen (molar mass 2 g mol$^{-1}$) and oxygen (molar mass 32 g mol$^{-1}$). What is the ratio of the r.m.s. speed of the hydrogen molecules to that of the oxygen molecules?',
   '$4:1$', ['$1:4$', '$16:1$', '$1:16$'],
   r'兩者溫度相同，平均動能相同：$\sqrt{\overline{c^2}}\propto\dfrac{1}{\sqrt{M}}$，比例 $=\sqrt{\dfrac{32}{2}}=4$，即 $4:1$。$16:1$ 漏了開方；$1:4$ 把比例倒轉。',
   r'At the same temperature the average kinetic energies are equal, so $\sqrt{\overline{c^2}}\propto\dfrac{1}{\sqrt{M}}$: ratio $=\sqrt{\dfrac{32}{2}}=4$, i.e. $4:1$. $16:1$ forgets the square root; $1:4$ inverts the ratio.',
   letter='A')

mcv(1, r'某氣體在 300 K 時分子的方均根速率為 $c$。要使方均根速率增至 $2c$，氣體的溫度須升至多少？',
    r'The r.m.s. speed of the molecules of a gas at 300 K is $c$. To what temperature must the gas be raised so that the r.m.s. speed becomes $2c$?',
    [1200, 600, 300 * math.sqrt(2), 75], 'K',
    r'$T\propto\overline{c^2}$，速率加倍，$T$ 增至 4 倍：$300\times4=1200$ K。600 K 誤以為 $T\propto c$；424 K 用了 $\sqrt{2}$；75 K 把比例倒轉。',
    r'$T\propto\overline{c^2}$; doubling the speed makes $T$ four times: $300\times4=1200$ K. 600 K wrongly takes $T\propto c$; 424 K wrongly uses $\sqrt{2}$; 75 K inverts the ratio.')

m, v = 4.65e-26, 480
mcv(1, r'一個質量為 $4.65\times10^{-26}$ kg 的氮分子以 480 m s$^{-1}$ 垂直撞向容器壁，並以相同速率反彈。分子動量的改變的量值是多少？',
    r'A nitrogen molecule of mass $4.65\times10^{-26}$ kg hits a container wall at right angles with a speed of 480 m s$^{-1}$ and rebounds with the same speed. What is the magnitude of the change in momentum of the molecule?',
    [2 * m * v, 0, m * v, 4 * m * v], 'N s',
    r'速度由 $+u$ 變為 $-u$，動量改變 $=2mu=2(4.65\times10^{-26})(480)=%s$ N s。0 誤以為速率不變便沒有動量改變；$%s$ N s 漏了 2。' % (sci(2 * m * v), sci(m * v)),
    r'The velocity changes from $+u$ to $-u$, so the change in momentum $=2mu=2(4.65\times10^{-26})(480)=%s$ N s. 0 wrongly assumes no change since the speed is unchanged; $%s$ N s misses the factor 2.' % (sci(2 * m * v), sci(m * v)))

# ---- 中 ----
vs = [300, -300, 500, -500]
cr = math.sqrt(sum(x * x for x in vs) / 4)
mcv(2, r'在某一刻，四個氣體分子沿同一直線運動，速度分別為 $+300$ m s$^{-1}$、$-300$ m s$^{-1}$、$+500$ m s$^{-1}$ 及 $-500$ m s$^{-1}$。這四個分子的方均根速率是多少？',
    r'At a certain instant, four gas molecules move along the same straight line with velocities $+300$ m s$^{-1}$, $-300$ m s$^{-1}$, $+500$ m s$^{-1}$ and $-500$ m s$^{-1}$. What is the r.m.s. speed of these four molecules?',
    [cr, 0, 400, sum(x * x for x in vs) / 4], MS,
    r'$\overline{c^2}=\dfrac{300^2+300^2+500^2+500^2}{4}=%s$，$\sqrt{\overline{c^2}}=%s$ m s$^{-1}$。0 是平均速度；400 是平均速率；$%s$ 忘記開方。' % (
        sci(sum(x * x for x in vs) / 4), sf(cr), sci(sum(x * x for x in vs) / 4)),
    r'$\overline{c^2}=\dfrac{300^2+300^2+500^2+500^2}{4}=%s$, $\sqrt{\overline{c^2}}=%s$ m s$^{-1}$. 0 is the mean velocity; 400 is the mean speed; $%s$ forgets the square root.' % (
        sci(sum(x * x for x in vs) / 4), sf(cr), sci(sum(x * x for x in vs) / 4)))

r_ = 313 / 293
mcv(2, r'一瓶密封的氣體由 20 %s 加熱至 40 %s。加熱後與加熱前，氣體分子平均動能之比是多少？' % (C, C),
    r'A sealed bottle of gas is heated from 20 %s to 40 %s. What is the ratio of the average kinetic energy of the gas molecules after heating to that before heating?' % (C, C),
    [r_, 2.0, math.sqrt(2), 4.0], '',
    r'$E_\mathrm{K}\propto T$（K）：$\dfrac{313}{293}=%s$。2.00 是直接用攝氏溫度相除的錯誤。' % sf(r_),
    r'$E_\mathrm{K}\propto T$ (in K): $\dfrac{313}{293}=%s$. 2.00 comes from wrongly dividing the Celsius temperatures.' % sf(r_))

p, V = 1.5e5, 0.020
mcv(2, r'一個容積 0.020 m$^3$ 的容器載有壓強 $1.5\times10^{5}$ Pa 的理想氣體。所有氣體分子的總動能是多少？',
    r'A container of volume 0.020 m$^3$ holds an ideal gas at a pressure of $1.5\times10^{5}$ Pa. What is the total kinetic energy of all the gas molecules?',
    [1.5 * p * V, p * V, 0.5 * p * V, 3 * p * V], 'J',
    r'$pV=\dfrac{1}{3}Nm\overline{c^2}=\dfrac{2}{3}\left(N\cdot\dfrac{1}{2}m\overline{c^2}\right)$，總動能 $=\dfrac{3}{2}pV=\dfrac{3}{2}(1.5\times10^{5})(0.020)=%s$ J。%s J 只是 $pV$。' % (sf(1.5 * p * V, 2), sf(p * V, 2)),
    r'$pV=\dfrac{1}{3}Nm\overline{c^2}=\dfrac{2}{3}\left(N\cdot\dfrac{1}{2}m\overline{c^2}\right)$, so total KE $=\dfrac{3}{2}pV=\dfrac{3}{2}(1.5\times10^{5})(0.020)=%s$ J. %s J is only $pV$.' % (sf(1.5 * p * V, 2), sf(p * V, 2)))

mc(2, r'要使某理想氣體分子的平均動能是在 27 %s 時的兩倍，氣體的溫度須是多少？' % C,
   r'To what temperature must an ideal gas be brought so that the average kinetic energy of its molecules is twice that at 27 %s?' % C,
   '327 %s' % C, ['873 %s' % C, '151 %s' % C, '600 %s' % C],
   r'$E_\mathrm{K}\propto T$：$T=2\times300=600$ K $=327$ %s。873 %s 把 600 加上 273 而不是減去；600 %s 忘記轉回攝氏；151 %s 誤用 $\sqrt{2}$。' % (C, C, C, C),
   r'$E_\mathrm{K}\propto T$: $T=2\times300=600$ K $=327$ %s. 873 %s adds 273 to 600 instead of subtracting; 600 %s forgets to convert back to Celsius; 151 %s wrongly uses $\sqrt{2}$.' % (C, C, C, C),
   keys=[327, 873, 151, 600])

N, m, V, c = 2.0e23, 6.64e-27, 5.0e-3, 1300
p = N * m * c ** 2 / (3 * V)
mcv(2, r'一個容積 $5.0\times10^{-3}$ m$^3$ 的容器內有 $2.0\times10^{23}$ 個氦原子，每個氦原子的質量為 $6.64\times10^{-27}$ kg，方均根速率為 1300 m s$^{-1}$。氣體的壓強是多少？',
    r'A container of volume $5.0\times10^{-3}$ m$^3$ holds $2.0\times10^{23}$ helium atoms. Each helium atom has a mass of $6.64\times10^{-27}$ kg and the r.m.s. speed is 1300 m s$^{-1}$. What is the pressure of the gas?',
    [p, p / 3, N * m * c / (3 * V), N * m * c ** 2 / (3 * 5.0)], 'Pa',
    r'$p=\dfrac{Nm\overline{c^2}}{3V}=\dfrac{(2.0\times10^{23})(6.64\times10^{-27})(1300^2)}{3(5.0\times10^{-3})}=%s$ Pa。多除了一次 3 得 $%s$ Pa；速率沒有平方得 %s Pa；體積用 5.0 得 %s Pa。' % (
        sci(p), sci(p / 3), sf(N * m * c / (3 * V)), sf(N * m * c ** 2 / 15)),
    r'$p=\dfrac{Nm\overline{c^2}}{3V}=\dfrac{(2.0\times10^{23})(6.64\times10^{-27})(1300^2)}{3(5.0\times10^{-3})}=%s$ Pa. Dividing by 3 twice gives $%s$ Pa; not squaring the speed gives %s Pa; using 5.0 for the volume gives %s Pa.' % (
        sci(p), sci(p / 3), sf(N * m * c / (3 * V)), sf(N * m * c ** 2 / 15)))

c = crms(320, 0.032)
mcv(2, r'氧氣的摩爾質量為 0.032 kg mol$^{-1}$。在 47 %s 時，氧分子的方均根速率是多少？%s' % (C, RZ),
    r'The molar mass of oxygen is 0.032 kg mol$^{-1}$. What is the r.m.s. speed of oxygen molecules at 47 %s?%s' % (C, RE),
    [c, crms(47, 0.032), math.sqrt(R * 320 / 0.032), crms(320, 32)], MS,
    r'$\sqrt{\overline{c^2}}=\sqrt{\dfrac{3RT}{M}}=\sqrt{\dfrac{3(8.31)(320)}{0.032}}=%s$ m s$^{-1}$。用 47 代入 $T$ 得 %s；漏了 3 得 %s；$M$ 用 32 得 %s。' % (
        sf(c), sf(crms(47, 0.032)), sf(math.sqrt(R * 320 / 0.032)), sf(crms(320, 32))),
    r'$\sqrt{\overline{c^2}}=\sqrt{\dfrac{3RT}{M}}=\sqrt{\dfrac{3(8.31)(320)}{0.032}}=%s$ m s$^{-1}$. Using 47 for $T$ gives %s; omitting the 3 gives %s; using 32 for $M$ gives %s.' % (
        sf(c), sf(crms(47, 0.032)), sf(math.sqrt(R * 320 / 0.032)), sf(crms(320, 32))))

r_ = math.sqrt((400 / 4) / (100 / 40))
mcv(2, r'容器 X 內有 400 K 的氦氣（摩爾質量 4 g mol$^{-1}$），容器 Y 內有 100 K 的氬氣（摩爾質量 40 g mol$^{-1}$）。氦原子與氬原子的方均根速率之比是多少？',
    r'Container X holds helium (molar mass 4 g mol$^{-1}$) at 400 K and container Y holds argon (molar mass 40 g mol$^{-1}$) at 100 K. What is the ratio of the r.m.s. speed of the helium atoms to that of the argon atoms?',
    [r_, 2.0, math.sqrt(10), 1 / r_], '',
    r'$\sqrt{\overline{c^2}}\propto\sqrt{\dfrac{T}{M}}$：$\sqrt{\dfrac{400/4}{100/40}}=\sqrt{40}=%s$。2.00 只考慮溫度；3.16 只考慮質量；%s 把比例倒轉。' % (sf(r_), sf(1 / r_)),
    r'$\sqrt{\overline{c^2}}\propto\sqrt{\dfrac{T}{M}}$: $\sqrt{\dfrac{400/4}{100/40}}=\sqrt{40}=%s$. 2.00 considers temperature only; 3.16 considers mass only; %s inverts the ratio.' % (sf(r_), sf(1 / r_)))

mst(2, r'一個密封容器內有氫氣及氧氣的混合物，兩者溫度相同。下列哪些陳述是正確的？\\(1) 氫分子與氧分子的平均動能相同。\\(2) 平均而言，每次撞擊器壁時氫分子的動量改變較氧分子的大。\\(3) 氫分子的方均根速率是氧分子的 4 倍。（摩爾質量：氫 2 g mol$^{-1}$，氧 32 g mol$^{-1}$）',
    r'A sealed container holds a mixture of hydrogen and oxygen at the same temperature. Which of the following statements are correct?\\(1) Hydrogen and oxygen molecules have the same average kinetic energy.\\(2) On average, the change in momentum of a hydrogen molecule in each collision with the wall is larger than that of an oxygen molecule.\\(3) The r.m.s. speed of the hydrogen molecules is 4 times that of the oxygen molecules. (Molar masses: hydrogen 2 g mol$^{-1}$, oxygen 32 g mol$^{-1}$)',
    '13', ['1', '12', '23'], 'B',
    r'(1) 對：同溫度，平均動能相同。(3) 對：$\sqrt{32/2}=4$。(2) 錯：動量 $mc\propto\sqrt{m\cdot\frac{1}{2}mc^2}\propto\sqrt{m}$，氧分子較重，每次撞擊的動量改變較大。',
    r'(1) correct: same temperature, same average KE. (3) correct: $\sqrt{32/2}=4$. (2) wrong: momentum $mc\propto\sqrt{m\cdot\frac{1}{2}mc^2}\propto\sqrt{m}$; oxygen molecules are heavier, so their change in momentum per collision is larger.')

c0 = 450
c1 = c0 * math.sqrt(3 / 1.5)
mcv(2, r'某氣體分子的方均根速率為 450 m s$^{-1}$。若氣體的壓強增至原來的 3 倍，而密度增至原來的 1.5 倍，分子的方均根速率變為多少？',
    r'The r.m.s. speed of the molecules of a gas is 450 m s$^{-1}$. If the pressure of the gas becomes 3 times and its density becomes 1.5 times the original values, what is the new r.m.s. speed?',
    [c1, c0 / math.sqrt(2), 2 * c0, 3 * c0], MS,
    r'$\overline{c^2}=\dfrac{3p}{\rho}$，$\dfrac{p}{\rho}$ 變為 $\dfrac{3}{1.5}=2$ 倍，速率變為 $\sqrt{2}$ 倍：$450\sqrt{2}=%s$ m s$^{-1}$。900 漏了開方；318 把比例倒轉。' % sf(c1),
    r'$\overline{c^2}=\dfrac{3p}{\rho}$; $\dfrac{p}{\rho}$ becomes $\dfrac{3}{1.5}=2$ times, so the speed becomes $\sqrt{2}$ times: $450\sqrt{2}=%s$ m s$^{-1}$. 900 forgets the square root; 318 inverts the ratio.' % sf(c1))

p, V, c = 2.0e5, 0.010, 1200
Mt = 3 * p * V / c ** 2
mcv(2, r'一個容積 10 L 的密封鋼瓶內氣體的壓強為 $2.0\times10^{5}$ Pa，氣體分子的方均根速率為 1200 m s$^{-1}$。瓶內氣體的總質量是多少？（1 L $=10^{-3}$ m$^3$）',
    r'A sealed steel cylinder of volume 10 L holds gas at a pressure of $2.0\times10^{5}$ Pa, and the r.m.s. speed of the gas molecules is 1200 m s$^{-1}$. What is the total mass of the gas in the cylinder? (1 L $=10^{-3}$ m$^3$)',
    [Mt, p * V / c ** 2, 3 * p * 10 / c ** 2, 3 * p * V / c], 'kg',
    r'總質量 $Nm=\dfrac{3pV}{\overline{c^2}}=\dfrac{3(2.0\times10^{5})(0.010)}{1200^2}=%s$ kg。漏了 3 得 $%s$；體積用 10 得 %s；速率沒有平方得 %s。' % (
        sci(Mt), sci(p * V / c ** 2), sf(3 * p * 10 / c ** 2), sf(3 * p * V / c)),
    r'Total mass $Nm=\dfrac{3pV}{\overline{c^2}}=\dfrac{3(2.0\times10^{5})(0.010)}{1200^2}=%s$ kg. Omitting the 3 gives $%s$; using 10 for the volume gives %s; not squaring the speed gives %s.' % (
        sci(Mt), sci(p * V / c ** 2), sf(3 * p * 10 / c ** 2), sf(3 * p * V / c)))

Et = 1.5 * R * 300
mcv(2, r'1.0 mol 理想氣體的溫度為 27 %s。所有氣體分子的總動能是多少？%s' % (C, KZ),
    r'1.0 mol of an ideal gas is at 27 %s. What is the total kinetic energy of all the gas molecules?%s' % (C, KE),
    [Et, ek(300), 1.5 * R * 27, R * 300], 'J',
    r'總動能 $=N_\mathrm{A}\times\dfrac{3RT}{2N_\mathrm{A}}=\dfrac{3}{2}RT=\dfrac{3}{2}(8.31)(300)=%s$ J。$%s$ J 只是一個分子的平均動能；%s J 用了攝氏溫度；%s J 漏了 $\dfrac{3}{2}$。' % (
        sf(Et), sci(ek(300)), sf(1.5 * R * 27), sf(R * 300)),
    r'Total KE $=N_\mathrm{A}\times\dfrac{3RT}{2N_\mathrm{A}}=\dfrac{3}{2}RT=\dfrac{3}{2}(8.31)(300)=%s$ J. $%s$ J is the average KE of one molecule only; %s J uses the Celsius temperature; %s J omits $\dfrac{3}{2}$.' % (
        sf(Et), sci(ek(300)), sf(1.5 * R * 27), sf(R * 300)))

T1 = 320 * 4 / 32
mcv(2, r'氧氣（摩爾質量 32 g mol$^{-1}$）在 320 K 時分子的方均根速率為 $c$。氦氣（摩爾質量 4 g mol$^{-1}$）在甚麼溫度時，氦原子的方均根速率也是 $c$？',
    r'The r.m.s. speed of oxygen molecules (molar mass 32 g mol$^{-1}$) at 320 K is $c$. At what temperature is the r.m.s. speed of helium atoms (molar mass 4 g mol$^{-1}$) also $c$?',
    [T1, 320 * 32 / 4, 320 * math.sqrt(4 / 32), 320], 'K',
    r'$\overline{c^2}=\dfrac{3RT}{M}$ 相同，$\dfrac{T}{M}$ 相同：$T=320\times\dfrac{4}{32}=%s$ K。2560 K 把比例倒轉；113 K 誤用開方；320 K 誤以為同溫度便同速率。' % sf(T1, 2),
    r'Equal $\overline{c^2}=\dfrac{3RT}{M}$ means equal $\dfrac{T}{M}$: $T=320\times\dfrac{4}{32}=%s$ K. 2560 K inverts the ratio; 113 K wrongly takes a square root; 320 K wrongly assumes the same temperature gives the same speed.' % sf(T1, 2))

r_ = math.sqrt(600 / 300)
mcv(2, r'一個剛性密封容器內的氣體由 27 %s 加熱至 327 %s。氣體分子的方均根速率變為原來的多少倍？' % (C, C),
    r'The gas in a rigid sealed container is heated from 27 %s to 327 %s. By what factor does the r.m.s. speed of the gas molecules change?' % (C, C),
    [r_, 2.0, math.sqrt(327 / 27), 327 / 27], '',
    r'$\sqrt{\overline{c^2}}\propto\sqrt{T}$：$\sqrt{\dfrac{600}{300}}=%s$。2.00 是平均動能的倍數；3.48 及 12.1 用了攝氏溫度。' % sf(r_),
    r'$\sqrt{\overline{c^2}}\propto\sqrt{T}$: $\sqrt{\dfrac{600}{300}}=%s$. 2.00 is the factor for the average KE; 3.48 and 12.1 use the Celsius temperatures.' % sf(r_))

grad = 80e3
c = math.sqrt(3 * grad)
mcv(2, r'某氣體在恆溫下被壓縮，線圖顯示氣體壓強 $p$ 怎樣隨其密度 $\rho$ 改變。氣體分子的方均根速率是多少？',
    r'A gas is compressed at constant temperature. The graph shows how the pressure $p$ of the gas varies with its density $\rho$. What is the r.m.s. speed of the gas molecules?',
    [c, math.sqrt(grad), math.sqrt(grad / 3), math.sqrt(3 * 80)], MS,
    r'$p=\dfrac{1}{3}\overline{c^2}\rho$，斜率 $=\dfrac{160\times10^{3}}{2.0}=8.0\times10^{4}$ $=\dfrac{1}{3}\overline{c^2}$，$\sqrt{\overline{c^2}}=\sqrt{3(8.0\times10^{4})}=%s$ m s$^{-1}$。15.5 沒有把 kPa 轉為 Pa；283 漏了 3。' % sf(c),
    r'$p=\dfrac{1}{3}\overline{c^2}\rho$; gradient $=\dfrac{160\times10^{3}}{2.0}=8.0\times10^{4}=\dfrac{1}{3}\overline{c^2}$, so $\sqrt{\overline{c^2}}=\sqrt{3(8.0\times10^{4})}=%s$ m s$^{-1}$. 15.5 does not convert kPa to Pa; 283 omits the 3.' % sf(c),
    fig=graph((0, 2.0, 0.1), (0, 160, 10), r'$\rho$ / kg m$^{-3}$', '$p$ / kPa',
              lambda X, Y: line(X, Y, 0, 0, 2.0, 160), s=0.3, xt=5, yt=4, xfmt='%.1f'))

mc(2, r'容器 X 和 Y 載有同一種理想氣體。X 的體積為 $V$，壓強為 $p$，載有 $n$ 摩爾氣體；Y 的體積為 $2V$，壓強為 $2p$，載有 $4n$ 摩爾氣體。X 與 Y 內氣體分子的方均根速率之比是多少？',
   r'Containers X and Y hold the same ideal gas. X has volume $V$, pressure $p$ and contains $n$ moles; Y has volume $2V$, pressure $2p$ and contains $4n$ moles. What is the ratio of the r.m.s. speed of the molecules in X to that in Y?',
   '$1:1$', ['$1:2$', r'$1:\sqrt{2}$', '$2:1$'],
   r'$T=\dfrac{pV}{nR}$：$T_X=\dfrac{pV}{nR}$，$T_Y=\dfrac{(2p)(2V)}{4nR}=\dfrac{pV}{nR}$，兩者溫度相同，同一種氣體，方均根速率相同。',
   r'$T=\dfrac{pV}{nR}$: $T_X=\dfrac{pV}{nR}$ and $T_Y=\dfrac{(2p)(2V)}{4nR}=\dfrac{pV}{nR}$. The temperatures are equal and the gas is the same, so the r.m.s. speeds are equal.',
   letter='D')

mc(2, r'一定質量的理想氣體被加熱，分子的方均根速率增加了 10%。氣體的絕對溫度增加了百分之幾？'.replace('10%', r'10\%'),
   r'A fixed mass of an ideal gas is heated so that the r.m.s. speed of its molecules increases by 10%. By what percentage does the absolute temperature of the gas increase?'.replace('10%', r'10\%'),
   r'21\%', [r'10\%', r'110\%', r'121\%'],
   r'$T\propto\overline{c^2}$：$\dfrac{T_2}{T_1}=1.10^2=1.21$，即增加 21\%。10\% 誤以為 $T\propto c$；110\% 及 121\% 把新舊比值當作增加的百分率。',
   r'$T\propto\overline{c^2}$: $\dfrac{T_2}{T_1}=1.10^2=1.21$, an increase of 21\%. 10\% wrongly takes $T\propto c$; 110\% and 121\% mistake the ratio for the percentage increase.',
   keys=[21, 10, 110, 121])

# ---- 難 ----
mst(3, r'一個容器內有摩爾數相同的氦氣（摩爾質量 4 g mol$^{-1}$）及氬氣（摩爾質量 40 g mol$^{-1}$）的混合物。下列哪些陳述是正確的？\\(1) 氦原子的平均動能大於氬原子的平均動能。\\(2) 氦原子的方均根速率是氬原子的 $\sqrt{10}$ 倍。\\(3) 容器內氬氣的質量是氦氣的 10 倍。',
    r'A container holds a mixture of equal numbers of moles of helium (molar mass 4 g mol$^{-1}$) and argon (molar mass 40 g mol$^{-1}$). Which of the following statements are correct?\\(1) The average kinetic energy of the helium atoms is greater than that of the argon atoms.\\(2) The r.m.s. speed of the helium atoms is $\sqrt{10}$ times that of the argon atoms.\\(3) The mass of argon in the container is 10 times that of helium.',
    '23', ['1', '12', '3'], 'D',
    r'(1) 錯：同溫度，平均動能相同。(2) 對：$\sqrt{40/4}=\sqrt{10}$。(3) 對：摩爾數相同，質量 $\propto M$。',
    r'(1) wrong: same temperature, same average KE. (2) correct: $\sqrt{40/4}=\sqrt{10}$. (3) correct: equal numbers of moles, so mass $\propto M$.')

c0 = 480
mcv(3, r'一個剛性容器內的氣體分子的方均根速率為 480 m s$^{-1}$。容器漏氣，一半氣體分子逸出；同時氣體溫度改變，使容器內的壓強保持不變。剩下的氣體分子的方均根速率是多少？',
    r'The r.m.s. speed of the gas molecules in a rigid container is 480 m s$^{-1}$. The container leaks and half of the gas molecules escape; at the same time the temperature of the gas changes so that the pressure in the container stays the same. What is the r.m.s. speed of the remaining molecules?',
    [c0 * math.sqrt(2), c0, 2 * c0, 4 * c0], MS,
    r'$p=\dfrac{Nm\overline{c^2}}{3V}$，$p$、$V$ 不變，$N$ 減半，$\overline{c^2}$ 須加倍：$480\sqrt{2}=%s$ m s$^{-1}$。960 漏了開方；1920 誤以為 $\overline{c^2}$ 增至 4 倍；480 誤以為壓強不變則速率不變。' % sf(c0 * math.sqrt(2)),
    r'$p=\dfrac{Nm\overline{c^2}}{3V}$ with $p$ and $V$ unchanged and $N$ halved, so $\overline{c^2}$ doubles: $480\sqrt{2}=%s$ m s$^{-1}$. 960 forgets the square root; 1920 wrongly takes $\overline{c^2}$ as 4 times; 480 wrongly assumes unchanged pressure means unchanged speed.' % sf(c0 * math.sqrt(2)))

nd, E = 2.4e25, 6.0e-21
p = 2 / 3 * nd * E
mcv(3, r'某理想氣體每立方米有 $2.4\times10^{25}$ 個分子，分子的平均動能為 $6.0\times10^{-21}$ J。氣體的壓強是多少？',
    r'An ideal gas has $2.4\times10^{25}$ molecules per cubic metre and the average kinetic energy of the molecules is $6.0\times10^{-21}$ J. What is the pressure of the gas?',
    [p, nd * E / 3, nd * E, 1.5 * nd * E], 'Pa',
    r'$p=\dfrac{1}{3}\dfrac{N}{V}m\overline{c^2}=\dfrac{2}{3}\dfrac{N}{V}\left(\dfrac{1}{2}m\overline{c^2}\right)=\dfrac{2}{3}(2.4\times10^{25})(6.0\times10^{-21})=%s$ Pa。$%s$ Pa 誤把 $\dfrac{1}{3}$ 乘平均動能（漏了 $\dfrac{1}{2}$ 的關係）。' % (sci(p, 2), sci(nd * E / 3, 2)),
    r'$p=\dfrac{1}{3}\dfrac{N}{V}m\overline{c^2}=\dfrac{2}{3}\dfrac{N}{V}\left(\dfrac{1}{2}m\overline{c^2}\right)=\dfrac{2}{3}(2.4\times10^{25})(6.0\times10^{-21})=%s$ Pa. $%s$ Pa wrongly multiplies the average KE by $\dfrac{1}{3}$ (ignoring the factor $\dfrac{1}{2}$).' % (sci(p, 2), sci(nd * E / 3, 2)), n=2)

c0 = 600
f = math.sqrt(2 / 3)
mcv(3, r'一定質量的理想氣體分子的方均根速率為 600 m s$^{-1}$。氣體的壓強增至原來的 2 倍，體積減至原來的 $\dfrac{1}{3}$。氣體分子新的方均根速率是多少？',
    r'The r.m.s. speed of the molecules of a fixed mass of ideal gas is 600 m s$^{-1}$. The pressure of the gas is doubled and its volume is reduced to $\dfrac{1}{3}$ of the original. What is the new r.m.s. speed of the molecules?',
    [c0 * f, c0 * 2 / 3, c0 * math.sqrt(1.5), c0 * math.sqrt(6)], MS,
    r'$pV\propto T$：$\dfrac{T_2}{T_1}=2\times\dfrac{1}{3}=\dfrac{2}{3}$；$\sqrt{\overline{c^2}}\propto\sqrt{T}$：$600\sqrt{\dfrac{2}{3}}=%s$ m s$^{-1}$。400 漏了開方；735 把比例倒轉；1470 誤把體積比當作乘 3。' % sf(c0 * f),
    r'$pV\propto T$: $\dfrac{T_2}{T_1}=2\times\dfrac{1}{3}=\dfrac{2}{3}$; $\sqrt{\overline{c^2}}\propto\sqrt{T}$: $600\sqrt{\dfrac{2}{3}}=%s$ m s$^{-1}$. 400 forgets the square root; 735 inverts the ratio; 1470 wrongly multiplies by 3 for the volume.' % sf(c0 * f))

mst(3, r'一個剛性密封容器內的理想氣體被加熱，分子的平均動能由 $4.0\times10^{-21}$ J 增至 $1.6\times10^{-20}$ J。下列哪些陳述是正確的？\\(1) 分子的方均根速率加倍。\\(2) 氣體的絕對溫度增至原來的 4 倍。\\(3) 氣體的壓強加倍。',
    r'The ideal gas in a rigid sealed container is heated so that the average kinetic energy of its molecules increases from $4.0\times10^{-21}$ J to $1.6\times10^{-20}$ J. Which of the following statements are correct?\\(1) The r.m.s. speed of the molecules doubles.\\(2) The absolute temperature of the gas becomes 4 times the original.\\(3) The pressure of the gas doubles.',
    '12', ['1', '2', '123'], 'C',
    r'平均動能增至 4 倍。(1) 對：$\overline{c^2}$ 增至 4 倍，方均根速率加倍。(2) 對：$E_\mathrm{K}\propto T$。(3) 錯：體積不變，$p\propto T$，壓強增至 4 倍。',
    r'The average KE becomes 4 times. (1) correct: $\overline{c^2}$ becomes 4 times, so the r.m.s. speed doubles. (2) correct: $E_\mathrm{K}\propto T$. (3) wrong: at constant volume $p\propto T$, so the pressure becomes 4 times.')

mst(3, r'容器 X 內有 300 K 的氣體 P，容器 Y 內有 600 K 的氣體 Q。Q 的摩爾質量是 P 的 2 倍。兩種氣體都是理想氣體。下列哪些陳述是正確的？\\(1) P 與 Q 分子的方均根速率相同。\\(2) Q 分子的平均動能是 P 分子的 2 倍。\\(3) 若兩容器內的壓強相同，X 內單位體積的分子數是 Y 的 2 倍。',
    r'Container X holds gas P at 300 K and container Y holds gas Q at 600 K. The molar mass of Q is twice that of P. Both gases are ideal. Which of the following statements are correct?\\(1) The molecules of P and Q have the same r.m.s. speed.\\(2) The average kinetic energy of the molecules of Q is twice that of P.\\(3) If the pressures in the two containers are equal, the number of molecules per unit volume in X is twice that in Y.',
    '123', ['1', '12', '23'], 'D',
    r'(1) 對：$\dfrac{T}{M}$ 相同。(2) 對：$E_\mathrm{K}\propto T$。(3) 對：$\dfrac{N}{V}=\dfrac{pN_\mathrm{A}}{RT}$，同壓強時與 $T$ 成反比。',
    r'(1) correct: $\dfrac{T}{M}$ is the same. (2) correct: $E_\mathrm{K}\propto T$. (3) correct: $\dfrac{N}{V}=\dfrac{pN_\mathrm{A}}{RT}$, inversely proportional to $T$ at the same pressure.')

p, V, Mt, M = 1.5e5, 2.0e-3, 4.8e-4, 0.004
c2 = 3 * p * V / Mt
Tk = c2 * M / (3 * R)
mcv(3, r'一個容積 2.0 L 的密封容器載有 0.48 g 氦氣，壓強為 $1.5\times10^{5}$ Pa。氦的摩爾質量為 4.0 g mol$^{-1}$。氦氣的溫度是多少？%s（1 L $=10^{-3}$ m$^3$）' % RZ,
    r'A sealed container of volume 2.0 L holds 0.48 g of helium at a pressure of $1.5\times10^{5}$ Pa. The molar mass of helium is 4.0 g mol$^{-1}$. What is the temperature of the helium?%s (1 L $=10^{-3}$ m$^3$)' % RE,
    [Tk, c2 * M / R, c2 * M / (6 * R), c2 * M / (2 * R)], 'K',
    r'$\overline{c^2}=\dfrac{3pV}{Nm}=\dfrac{3(1.5\times10^{5})(2.0\times10^{-3})}{4.8\times10^{-4}}=%s$ m$^2$ s$^{-2}$；$T=\dfrac{M\overline{c^2}}{3R}=\dfrac{(0.0040)(%s)}{3(8.31)}=%s$ K。（亦可用 $n=0.12$ mol 及 $pV=nRT$ 核對。）漏了 3 得 %s K。' % (
        sci(c2), sci(c2), sf(Tk), sf(c2 * M / R)),
    r'$\overline{c^2}=\dfrac{3pV}{Nm}=\dfrac{3(1.5\times10^{5})(2.0\times10^{-3})}{4.8\times10^{-4}}=%s$ m$^2$ s$^{-2}$; $T=\dfrac{M\overline{c^2}}{3R}=\dfrac{(0.0040)(%s)}{3(8.31)}=%s$ K. (Check with $n=0.12$ mol and $pV=nRT$.) Omitting the 3 gives %s K.' % (
        sci(c2), sci(c2), sf(Tk), sf(c2 * M / R)))


# =====================================================================
# ideal：MC（17 題）
# =====================================================================
T = 'ideal'

# ---- 易 ----
p, V, Tk = 4.0e5, 250e-6, 293
n = p * V / (R * Tk)
mcv(1, r'一個容積 250 cm$^3$ 的噴霧罐內氣體的壓強為 $4.0\times10^{5}$ Pa，溫度為 20 %s。罐內氣體有多少摩爾？%s' % (C, RZ),
    r'An aerosol can of volume 250 cm$^3$ contains gas at a pressure of $4.0\times10^{5}$ Pa and a temperature of 20 %s. How many moles of gas are in the can?%s' % (C, RE),
    [n, p * V / (R * 20), p * 250 / (R * Tk), p * V / R], 'mol',
    r'$n=\dfrac{pV}{RT}=\dfrac{(4.0\times10^{5})(250\times10^{-6})}{8.31(293)}=%s$ mol。用 20 %s 得 %s；體積沒有轉為 m$^3$ 得 $%s$；漏了 $T$ 得 %s。' % (
        sf(n), C, sf(p * V / (R * 20)), sci(p * 250 / (R * Tk)), sf(p * V / R)),
    r'$n=\dfrac{pV}{RT}=\dfrac{(4.0\times10^{5})(250\times10^{-6})}{8.31(293)}=%s$ mol. Using 20 %s gives %s; not converting the volume to m$^3$ gives $%s$; leaving out $T$ gives %s.' % (
        sf(n), C, sf(p * V / (R * 20)), sci(p * 250 / (R * Tk)), sf(p * V / R)))

p, M, Tk = 100e3, 0.004, 300
rho = p * M / (R * Tk)
mcv(1, r'氦的摩爾質量為 4.0 g mol$^{-1}$。在 100 kPa 及 27 %s 時，氦氣的密度是多少？%s' % (C, RZ),
    r'The molar mass of helium is 4.0 g mol$^{-1}$. What is the density of helium at 100 kPa and 27 %s?%s' % (C, RE),
    [rho, p * M / (R * 27), 1 / rho, p * 4 / (R * Tk)], r'kg m$^{-3}$',
    r'$\rho=\dfrac{m}{V}=\dfrac{nM}{V}=\dfrac{pM}{RT}=\dfrac{(100\times10^{3})(0.0040)}{8.31(300)}=%s$ kg m$^{-3}$。用 27 %s 得 %s；$M$ 用 4.0 得 %s；%s 是把公式倒轉。' % (
        sf(rho), C, sf(p * M / (R * 27)), sf(p * 4 / (R * Tk)), sf(1 / rho)),
    r'$\rho=\dfrac{m}{V}=\dfrac{nM}{V}=\dfrac{pM}{RT}=\dfrac{(100\times10^{3})(0.0040)}{8.31(300)}=%s$ kg m$^{-3}$. Using 27 %s gives %s; using 4.0 for $M$ gives %s; %s inverts the formula.' % (
        sf(rho), C, sf(p * M / (R * 27)), sf(p * 4 / (R * Tk)), sf(1 / rho)))

mc(1, r'在 $pV=nRT$ 中，摩爾氣體常數 $R$ 的單位是甚麼？',
   r'In $pV=nRT$, what is the unit of the molar gas constant $R$?',
   r'J mol$^{-1}$ K$^{-1}$', [r'J K$^{-1}$', r'J mol$^{-1}$', r'Pa m$^{3}$ mol$^{-1}$'],
   r'$R=\dfrac{pV}{nT}$，$pV$ 的單位是 Pa m$^3$ $=$ N m $=$ J，所以 $R$ 的單位是 J mol$^{-1}$ K$^{-1}$。其他選項漏了 mol$^{-1}$ 或 K$^{-1}$。',
   r'$R=\dfrac{pV}{nT}$; the unit of $pV$ is Pa m$^3$ $=$ N m $=$ J, so the unit of $R$ is J mol$^{-1}$ K$^{-1}$. The other options miss mol$^{-1}$ or K$^{-1}$.',
   letter='C')

N = 1.0 / 2.0 * NA
mcv(1, r'氫氣的摩爾質量為 2.0 g mol$^{-1}$。1.0 g 氫氣含有多少個氫分子？（$N_\mathrm{A}=6.02\times10^{23}$ mol$^{-1}$）',
    r'The molar mass of hydrogen is 2.0 g mol$^{-1}$. How many hydrogen molecules are there in 1.0 g of hydrogen? ($N_\mathrm{A}=6.02\times10^{23}$ mol$^{-1}$)',
    [N, NA, 2 * NA, 1000 / 2.0 * NA], '',
    r'$n=\dfrac{1.0}{2.0}=0.50$ mol，$N=nN_\mathrm{A}=%s$。$6.02\times10^{23}$ 誤以為 1.0 g 是 1 mol；$1.20\times10^{24}$ 乘錯 2；$%s$ 把 1.0 g 當作 1000 g。' % (sci(N), sci(1000 / 2.0 * NA)),
    r'$n=\dfrac{1.0}{2.0}=0.50$ mol, $N=nN_\mathrm{A}=%s$. $6.02\times10^{23}$ wrongly treats 1.0 g as 1 mol; $1.20\times10^{24}$ multiplies by 2 by mistake; $%s$ treats 1.0 g as 1000 g.' % (sci(N), sci(1000 / 2.0 * NA)))

mc(1, r'對於一定質量的理想氣體，下列哪一個量保持不變？',
   r'For a fixed mass of an ideal gas, which of the following quantities is constant?',
   r'$\dfrac{pV}{T}$', [r'$\dfrac{pT}{V}$', r'$\dfrac{VT}{p}$', r'$pVT$'],
   r'$pV=nRT$，$n$ 不變時 $\dfrac{pV}{T}=nR$ 為常數。',
   r'$pV=nRT$; with $n$ fixed, $\dfrac{pV}{T}=nR$ is a constant.',
   letter='D')

# ---- 中 ----
p, Tk = 1.0e-6, 300
nd = p * NA / (R * Tk)
mcv(2, r'某真空室內殘餘氣體的壓強為 $1.0\times10^{-6}$ Pa，溫度為 300 K。每立方厘米約有多少個氣體分子？%s' % KZ,
    r'The residual gas in a vacuum chamber has a pressure of $1.0\times10^{-6}$ Pa and a temperature of 300 K. About how many gas molecules are there in each cubic centimetre?%s' % KE,
    [nd * 1e-6, nd, nd * 1e6, nd * 1e-3], '',
    r'$\dfrac{N}{V}=\dfrac{pN_\mathrm{A}}{RT}=\dfrac{(1.0\times10^{-6})(6.02\times10^{23})}{8.31(300)}=%s$ m$^{-3}$；1 cm$^3=10^{-6}$ m$^3$，每 cm$^3$ 有 $%s$ 個。$%s$ 是每 m$^3$ 的數目；其他選項換算方向或倍數錯誤。' % (
        sci(nd), sci(nd * 1e-6), sci(nd)),
    r'$\dfrac{N}{V}=\dfrac{pN_\mathrm{A}}{RT}=\dfrac{(1.0\times10^{-6})(6.02\times10^{23})}{8.31(300)}=%s$ m$^{-3}$; 1 cm$^3=10^{-6}$ m$^3$, so there are $%s$ per cm$^3$. $%s$ is the number per m$^3$; the other options use the wrong conversion factor or direction.' % (
        sci(nd), sci(nd * 1e-6), sci(nd)))

p, M, Tk = 2.0e5, 0.044, 320
rho = p * M / (R * Tk)
mcv(2, r'二氧化碳的摩爾質量為 44 g mol$^{-1}$。在 $2.0\times10^{5}$ Pa 及 47 %s 時，二氧化碳的密度是多少？%s' % (C, RZ),
    r'The molar mass of carbon dioxide is 44 g mol$^{-1}$. What is the density of carbon dioxide at $2.0\times10^{5}$ Pa and 47 %s?%s' % (C, RE),
    [rho, 1 / rho, p / (R * Tk), p * 44 / (R * Tk)], r'kg m$^{-3}$',
    r'$\rho=\dfrac{pM}{RT}=\dfrac{(2.0\times10^{5})(0.044)}{8.31(320)}=%s$ kg m$^{-3}$。%s 是 $\dfrac{n}{V}$（mol m$^{-3}$），漏了乘 $M$；%s 把公式倒轉；%s 的 $M$ 沒有轉為 kg。' % (
        sf(rho), sf(p / (R * Tk)), sf(1 / rho), sf(p * 44 / (R * Tk))),
    r'$\rho=\dfrac{pM}{RT}=\dfrac{(2.0\times10^{5})(0.044)}{8.31(320)}=%s$ kg m$^{-3}$. %s is $\dfrac{n}{V}$ (mol m$^{-3}$), forgetting to multiply by $M$; %s inverts the formula; %s does not convert $M$ to kg.' % (
        sf(rho), sf(p / (R * Tk)), sf(1 / rho), sf(p * 44 / (R * Tk))))

mc(2, r'容器 X 的容積為 $V$，載有壓強 $p$、溫度 $T$ 的理想氣體；容器 Y 的容積也是 $V$，載有壓強 $2p$、溫度 $3T$ 的同一種氣體。X 與 Y 內氣體分子數之比 $N_X:N_Y$ 是多少？',
   r'Container X of volume $V$ holds an ideal gas at pressure $p$ and temperature $T$. Container Y, also of volume $V$, holds the same gas at pressure $2p$ and temperature $3T$. What is the ratio of the numbers of gas molecules $N_X:N_Y$?',
   '$3:2$', ['$2:3$', '$1:6$', '$6:1$'],
   r'$N\propto\dfrac{pV}{T}$：$N_X:N_Y=\dfrac{p}{T}:\dfrac{2p}{3T}=3:2$。$2:3$ 把比例倒轉；$1:6$ 誤把 $p$ 與 $T$ 相乘。',
   r'$N\propto\dfrac{pV}{T}$: $N_X:N_Y=\dfrac{p}{T}:\dfrac{2p}{3T}=3:2$. $2:3$ inverts the ratio; $1:6$ wrongly multiplies $p$ by $T$.',
   letter='C')

rho, p, Tk = 1.78, 1.0e5, 300
M = rho * R * Tk / p
mc(2, r'某未知氣體在 $1.0\times10^{5}$ Pa 及 27 %s 時的密度為 1.78 kg m$^{-3}$。這種氣體最可能是甚麼？%s' % (C, RZ),
   r'An unknown gas has a density of 1.78 kg m$^{-3}$ at $1.0\times10^{5}$ Pa and 27 %s. Which gas is it most likely to be?%s' % (C, RE),
   ('二氧化碳（摩爾質量 44 g mol$^{-1}$）', 'carbon dioxide (molar mass 44 g mol$^{-1}$)'),
   [('氦（摩爾質量 4 g mol$^{-1}$）', 'helium (molar mass 4 g mol$^{-1}$)'),
    ('氮（摩爾質量 28 g mol$^{-1}$）', 'nitrogen (molar mass 28 g mol$^{-1}$)'),
    ('氧（摩爾質量 32 g mol$^{-1}$）', 'oxygen (molar mass 32 g mol$^{-1}$)')],
   r'$M=\dfrac{\rho RT}{p}=\dfrac{1.78(8.31)(300)}{1.0\times10^{5}}=%s$ kg mol$^{-1}$ $\approx$ 44 g mol$^{-1}$，是二氧化碳。若誤用 27 %s，得 $M\approx%s$ g mol$^{-1}$，會誤選氦。' % (
       sf(M), C, sf(rho * R * 27 / p * 1000, 2)),
   r'$M=\dfrac{\rho RT}{p}=\dfrac{1.78(8.31)(300)}{1.0\times10^{5}}=%s$ kg mol$^{-1}$ $\approx$ 44 g mol$^{-1}$: carbon dioxide. Wrongly using 27 %s gives $M\approx%s$ g mol$^{-1}$ and leads to helium.' % (
       sf(M), C, sf(rho * R * 27 / p * 1000, 2)),
   letter='D')

rho, p, Tk = 1.14, 1.0e5, 300
m = rho * R * Tk / (p * NA)
mcv(2, r'某氣體在 $1.0\times10^{5}$ Pa 及 300 K 時的密度為 1.14 kg m$^{-3}$。一個氣體分子的質量是多少？%s' % KZ,
    r'A gas has a density of 1.14 kg m$^{-3}$ at $1.0\times10^{5}$ Pa and 300 K. What is the mass of one gas molecule?%s' % KE,
    [m, rho / NA, m * 1000, rho * R * Tk / p], 'kg',
    r'$M=\dfrac{\rho RT}{p}=%s$ kg mol$^{-1}$，$m=\dfrac{M}{N_\mathrm{A}}=%s$ kg。%s kg 是摩爾質量，未除以 $N_\mathrm{A}$；$%s$ kg 把 kg 誤作 g。' % (
        sf(rho * R * Tk / p), sci(m), sf(rho * R * Tk / p), sci(m * 1000)),
    r'$M=\dfrac{\rho RT}{p}=%s$ kg mol$^{-1}$, $m=\dfrac{M}{N_\mathrm{A}}=%s$ kg. %s kg is the molar mass, not divided by $N_\mathrm{A}$; $%s$ kg confuses kg with g.' % (
        sf(rho * R * Tk / p), sci(m), sf(rho * R * Tk / p), sci(m * 1000)))

nX, nY = 2000 / (R * 500), 500 / (R * 500)
mc(2, r'線圖顯示兩個理想氣體樣本 X 和 Y 的乘積 $pV$ 怎樣隨絕對溫度 $T$ 改變。X 是氦氣（摩爾質量 4 g mol$^{-1}$），Y 是氧氣（摩爾質量 32 g mol$^{-1}$）。X 的質量與 Y 的質量之比是多少？',
   r'The graph shows how the product $pV$ of two ideal gas samples X and Y varies with the absolute temperature $T$. X is helium (molar mass 4 g mol$^{-1}$) and Y is oxygen (molar mass 32 g mol$^{-1}$). What is the ratio of the mass of X to the mass of Y?',
   '$1:2$', ['$4:1$', '$1:8$', '$2:1$'],
   r'斜率 $=nR$：$n_X:n_Y=\dfrac{2000}{500}:\dfrac{500}{500}=4:1$。質量 $=nM$：$(4\times4):(1\times32)=1:2$。$4:1$ 只是摩爾數之比；$1:8$ 只是摩爾質量之比。',
   r'Gradient $=nR$: $n_X:n_Y=\dfrac{2000}{500}:\dfrac{500}{500}=4:1$. Mass $=nM$: $(4\times4):(1\times32)=1:2$. $4:1$ is only the ratio of moles; $1:8$ is only the ratio of molar masses.',
   letter='C',
   fig=graph((0, 500, 50), (0, 2400, 200), '$T$ / K', '$pV$ / J',
             lambda X, Y: line(X, Y, 0, 0, 500, 2000) + line(X, Y, 0, 0, 500, 500)
             + r'\node[above left] at (%.3f,%.3f) {X};' % (X(480), Y(1920)) + r'\node[above left] at (%.3f,%.3f) {Y};' % (X(480), Y(480)),
             s=0.45, xt=2, yt=2))

VX, pX, VY, pY = 3.5, 120, 1.5, 400
pm = (pX * VX + pY * VY) / (VX + VY)
mc(2, r'容器 X（容積 3.5 L）載有壓強 120 kPa 的氣體，容器 Y（容積 1.5 L）載有壓強 400 kPa 的同一種氣體，兩者溫度相同，以一條附活栓的短管相連，如圖所示。打開活栓，氣體溫度保持不變。最後的壓強是多少？（短管的容積可略去不計）',
   r'Container X (volume 3.5 L) holds gas at 120 kPa and container Y (volume 1.5 L) holds the same gas at 400 kPa, both at the same temperature. They are joined by a short tube with a tap, as shown. The tap is opened and the temperature of the gas stays constant. What is the final pressure? (The volume of the tube is negligible.)',
   '%s kPa' % sf(pm), ['%s kPa' % sf(pY * VY / (VX + VY)), '%s kPa' % sf(pX * VX / (VX + VY), 2), '%s kPa' % sf(pX + pY)],
   r'總摩爾數守恆：$p(3.5+1.5)=120(3.5)+400(1.5)$，$p=\dfrac{1020}{5.0}=%s$ kPa。%s kPa 只計 X 的氣體；%s kPa 只計 Y 的氣體；%s kPa 把壓強相加。' % (sf(pm), sf(pX * VX / (VX + VY), 2), sf(pY * VY / (VX + VY)), sf(pX + pY)),
   r'Total moles are conserved: $p(3.5+1.5)=120(3.5)+400(1.5)$, $p=\dfrac{1020}{5.0}=%s$ kPa. %s kPa counts only the gas from X; %s kPa counts only the gas from Y; %s kPa adds the pressures.' % (sf(pm), sf(pX * VX / (VX + VY), 2), sf(pY * VY / (VX + VY)), sf(pX + pY)),
   keys=[pm, pY * VY / (VX + VY), pX * VX / (VX + VY), pX + pY], **figs(two_flasks, '3.5 L\\\\120 kPa', '1.5 L\\\\400 kPa'))
assert abs(pm - 204) < 1e-9

k = (3.0 - 1.0) * 2.0 / 0.50
mc(2, r'一個輪胎的容積為 2.0 L，胎內空氣最初的壓強為 $1.0\times10^{5}$ Pa。打氣筒每推一次把 0.50 L、壓強 $1.0\times10^{5}$ Pa 的空氣推入輪胎。要使胎內壓強升至 $3.0\times10^{5}$ Pa，須推多少次？假設溫度不變，輪胎容積不變。',
   r'A tyre of volume 2.0 L initially contains air at $1.0\times10^{5}$ Pa. Each stroke of a pump pushes 0.50 L of air at $1.0\times10^{5}$ Pa into the tyre. How many strokes are needed to raise the pressure in the tyre to $3.0\times10^{5}$ Pa? Assume the temperature and the volume of the tyre stay constant.',
   '%d' % k, ['2', '4', '12'],
   r'須加入的氣體相當於 $(3.0-1.0)\times10^{5}$ Pa 下的 2.0 L，即 $1.0\times10^{5}$ Pa 下的 4.0 L：$\dfrac{4.0}{0.50}=%d$ 次。12 次忘記胎內原有空氣；4 次沒有把體積換算到 $1.0\times10^{5}$ Pa。' % k,
   r'The air to be added is 2.0 L at $(3.0-1.0)\times10^{5}$ Pa, i.e. 4.0 L at $1.0\times10^{5}$ Pa: $\dfrac{4.0}{0.50}=%d$ strokes. 12 ignores the air already in the tyre; 4 does not convert the volume to $1.0\times10^{5}$ Pa.' % k,
   keys=[k, 2, 4, 12])

Et, Tk = 900, 300
n = 2 * Et / (3 * R * Tk)
mcv(2, r'某理想氣體在 300 K 時所有分子的總動能為 900 J。氣體有多少摩爾？%s' % RZ,
    r'The total kinetic energy of all the molecules of an ideal gas at 300 K is 900 J. How many moles of gas are there?%s' % RE,
    [n, Et / (R * Tk), 3 * Et / (2 * R * Tk), 2 * Et / (3 * R * 27)], 'mol',
    r'總動能 $=\dfrac{3}{2}nRT$，$n=\dfrac{2(900)}{3(8.31)(300)}=%s$ mol。%s 漏了 $\dfrac{3}{2}$；%s 把 $\dfrac{3}{2}$ 倒轉；%s 用了攝氏溫度 27 %s。' % (
        sf(n), sf(Et / (R * Tk)), sf(3 * Et / (2 * R * Tk)), sf(2 * Et / (3 * R * 27)), C),
    r'Total KE $=\dfrac{3}{2}nRT$, $n=\dfrac{2(900)}{3(8.31)(300)}=%s$ mol. %s omits $\dfrac{3}{2}$; %s inverts $\dfrac{3}{2}$; %s uses the Celsius temperature 27 %s.' % (
        sf(n), sf(Et / (R * Tk)), sf(3 * Et / (2 * R * Tk)), sf(2 * Et / (3 * R * 27)), C))

# ---- 難 ----
c, Tk = 515, 300
M = 3 * R * Tk / c ** 2
mc(3, r'在 27 %s 時，某氣體分子的方均根速率為 515 m s$^{-1}$。這種氣體最可能是甚麼？%s' % (C, RZ),
   r'At 27 %s the r.m.s. speed of the molecules of a gas is 515 m s$^{-1}$. Which gas is it most likely to be?%s' % (C, RE),
   ('氮（摩爾質量 28 g mol$^{-1}$）', 'nitrogen (molar mass 28 g mol$^{-1}$)'),
   [('氦（摩爾質量 4 g mol$^{-1}$）', 'helium (molar mass 4 g mol$^{-1}$)'),
    ('氧（摩爾質量 32 g mol$^{-1}$）', 'oxygen (molar mass 32 g mol$^{-1}$)'),
    ('二氧化碳（摩爾質量 44 g mol$^{-1}$）', 'carbon dioxide (molar mass 44 g mol$^{-1}$)')],
   r'$M=\dfrac{3RT}{\overline{c^2}}=\dfrac{3(8.31)(300)}{515^2}=%s$ kg mol$^{-1}$ $\approx$ 28 g mol$^{-1}$，是氮。漏了 3 會得 %s g mol$^{-1}$；用 27 %s 會得 %s g mol$^{-1}$。' % (
       sf(M), sf(R * Tk / c ** 2 * 1000, 2), C, sf(3 * R * 27 / c ** 2 * 1000, 2)),
   r'$M=\dfrac{3RT}{\overline{c^2}}=\dfrac{3(8.31)(300)}{515^2}=%s$ kg mol$^{-1}$ $\approx$ 28 g mol$^{-1}$: nitrogen. Omitting the 3 gives %s g mol$^{-1}$; using 27 %s gives %s g mol$^{-1}$.' % (
       sf(M), sf(R * Tk / c ** 2 * 1000, 2), C, sf(3 * R * 27 / c ** 2 * 1000, 2)),
   keys=[28, 4, 32, 44])

p0 = 1.0e5
p1 = 2 * p0 / (1 + 300 / 600)
mcv(3, r'兩個容積相同的玻璃泡 A 和 B 以幼管相連，最初兩者內的空氣溫度都是 300 K，壓強為 $1.0\times10^{5}$ Pa。之後 A 保持在 300 K，B 被加熱至 600 K。最後兩泡內空氣的壓強是多少？（幼管的容積及玻璃的膨脹可略去不計）',
    r'Two glass bulbs A and B of equal volume are joined by a narrow tube. Initially the air in both is at 300 K and $1.0\times10^{5}$ Pa. A is then kept at 300 K while B is heated to 600 K. What is the final pressure of the air in the bulbs? (Neglect the volume of the tube and the expansion of the glass.)',
    [p1, p0, 1.5 * p0, 2 * p0], 'Pa',
    r'總摩爾數不變：$\dfrac{p_0V}{R(300)}\times2=\dfrac{pV}{R(300)}+\dfrac{pV}{R(600)}$，$p=\dfrac{2p_0}{1+0.5}=%s$ Pa。$2.0\times10^{5}$ Pa 誤以為 B 的氣體不會流到 A；$1.5\times10^{5}$ Pa 用了平均溫度的比例。' % sci(p1),
    r'Total moles are unchanged: $\dfrac{p_0V}{R(300)}\times2=\dfrac{pV}{R(300)}+\dfrac{pV}{R(600)}$, so $p=\dfrac{2p_0}{1+0.5}=%s$ Pa. $2.0\times10^{5}$ Pa wrongly assumes no gas flows from B to A; $1.5\times10^{5}$ Pa uses the ratio of the average temperature.' % sci(p1),
    **figs(two_baths, '300 K', '600 K'))

mst(3, r'一定質量的理想氣體的壓強及體積同時加倍。下列哪些陳述是正確的？\\(1) 氣體的絕對溫度增至原來的 4 倍。\\(2) 氣體分子的方均根速率加倍。\\(3) 氣體的密度減半。',
    r'The pressure and the volume of a fixed mass of an ideal gas are both doubled. Which of the following statements are correct?\\(1) The absolute temperature of the gas becomes 4 times the original.\\(2) The r.m.s. speed of the gas molecules doubles.\\(3) The density of the gas is halved.',
    '123', ['1', '13', '12'], 'D',
    r'(1) 對：$T\propto pV$，$2\times2=4$。(2) 對：$\sqrt{\overline{c^2}}\propto\sqrt{T}$，$\sqrt{4}=2$。(3) 對：質量不變，體積加倍，密度減半。',
    r'(1) correct: $T\propto pV$, $2\times2=4$. (2) correct: $\sqrt{\overline{c^2}}\propto\sqrt{T}$, $\sqrt{4}=2$. (3) correct: same mass, double volume, so the density is halved.')


# =====================================================================
# kinetic：SQ（20 題）
# =====================================================================
T = 'kinetic'

# ---- 易 ----
sp = [150, 300, 300, 450, 600, 750]
mean = sum(sp) / 6
msq = sum(x * x for x in sp) / 6
rms = math.sqrt(msq)
sq(1, r'表中列出某一刻容器內六個氣體分子的速率。',
   r'The table shows the speeds of six gas molecules in a container at a certain instant.',
   [P(1, 2, r'求這六個分子的平均速率。', r'Find the mean speed of these six molecules.',
      r'平均速率 $=\dfrac{150+300+300+450+600+750}{6}=%s$ m s$^{-1}$ \quad 1A' % sf(mean),
      r'Mean speed $=\dfrac{150+300+300+450+600+750}{6}=%s$ m s$^{-1}$ \quad 1A' % sf(mean), '1A'),
    P(2, 3, r'求這六個分子的方均根速率。', r'Find the r.m.s. speed of these six molecules.',
      r'$\overline{c^2}=\dfrac{150^2+300^2+300^2+450^2+600^2+750^2}{6}=%s$ m$^2$ s$^{-2}$ \quad 1M\\$\sqrt{\overline{c^2}}=%s$ m s$^{-1}$ \quad 1A' % (sci(msq), sf(rms)),
      r'$\overline{c^2}=\dfrac{150^2+300^2+300^2+450^2+600^2+750^2}{6}=%s$ m$^2$ s$^{-2}$ \quad 1M\\$\sqrt{\overline{c^2}}=%s$ m s$^{-1}$ \quad 1A' % (sci(msq), sf(rms)), '1M+1A'),
    P(1, 2, r'若每個分子的速率都增至原來的 2 倍，方均根速率變為多少？',
      r'If the speed of every molecule were doubled, what would the r.m.s. speed become?',
      r'方均根速率也加倍：$%s$ m s$^{-1}$ \quad 1A' % sf(2 * rms),
      r'The r.m.s. speed also doubles: $%s$ m s$^{-1}$ \quad 1A' % sf(2 * rms), '1A')],
   fig_zh=table([('分子', ['1', '2', '3', '4', '5', '6']),
              (r'速率 / m s$^{-1}$', [str(x) for x in sp])], hw=2.6, cw=1.0),
   fig_en=table([('molecule', ['1', '2', '3', '4', '5', '6']),
                 (r'speed / m s$^{-1}$', [str(x) for x in sp])], hw=2.6, cw=1.0))

p, V, Tk = 2.5e5, 0.012, 300
E = ek(Tk)
n = p * V / (R * Tk)
Et = 1.5 * p * V
sq(1, r'一個容積 0.012 m$^3$ 的氦氣瓶，瓶內氦氣的壓強為 $2.5\times10^{5}$ Pa，溫度為 27 %s，如圖所示。把氦氣當作理想氣體。%s' % (C, KZ),
   r'A helium cylinder of volume 0.012 m$^3$ contains helium at a pressure of $2.5\times10^{5}$ Pa and a temperature of 27 %s, as shown. Treat helium as an ideal gas.%s' % (C, KE),
   [P(2, 3, r'求一個氦原子的平均動能。', r'Find the average kinetic energy of a helium atom.',
      r'%s$=\dfrac{3(8.31)(300)}{2(6.02\times10^{23})}$ \quad 1M\\$=%s$ J \quad 1A' % (EK, sci(E)),
      r'%s$=\dfrac{3(8.31)(300)}{2(6.02\times10^{23})}$ \quad 1M\\$=%s$ J \quad 1A' % (EK, sci(E)), '1M+1A'),
    P(2, 3, r'求瓶內氦氣的摩爾數。', r'Find the number of moles of helium in the cylinder.',
      r'$n=\dfrac{pV}{RT}=\dfrac{(2.5\times10^{5})(0.012)}{8.31(300)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n),
      r'$n=\dfrac{pV}{RT}=\dfrac{(2.5\times10^{5})(0.012)}{8.31(300)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n), '1M+1A'),
    P(2, 3, r'求瓶內所有氦原子的總動能。', r'Find the total kinetic energy of all the helium atoms in the cylinder.',
      r'總動能 $=nN_\mathrm{A}E_\mathrm{K}$（或 $\dfrac{3}{2}pV$） \quad 1M\\$=\dfrac{3}{2}(2.5\times10^{5})(0.012)=%s$ J \quad 1A' % sf(Et, 2),
      r'Total KE $=nN_\mathrm{A}E_\mathrm{K}$ (or $\dfrac{3}{2}pV$) \quad 1M\\$=\dfrac{3}{2}(2.5\times10^{5})(0.012)=%s$ J \quad 1A' % sf(Et, 2), '1M+1A')],
   fig_zh=cylinder_fig('zh', '氦氣', r'$V=0.012$ m$^3$\\$p=2.5\times10^{5}$ Pa\\$\theta=27$ %s' % C),
   fig_en=cylinder_fig('en', 'helium', r'$V=0.012$ m$^3$\\$p=2.5\times10^{5}$ Pa\\$\theta=27$ %s' % C))

p, rho = 1.01e5, 1.30
c = math.sqrt(3 * p / rho)
sq(1, r'在某溫度下，氧氣的壓強為 $1.01\times10^{5}$ Pa，密度為 1.30 kg m$^{-3}$。根據分子運動論，%s。' % KIN,
   r'At a certain temperature, oxygen has a pressure of $1.01\times10^{5}$ Pa and a density of 1.30 kg m$^{-3}$. According to the kinetic theory, %s.' % KIN,
   [P(1, 2, r'$\overline{c^2}$ 代表甚麼？', r'What does $\overline{c^2}$ represent?',
      r'所有分子速率平方的平均值（方均速率） \quad 1', r'The mean of the squares of the speeds of all the molecules (mean square speed) \quad 1', '1'),
    P(2, 3, r'求氧分子的方均根速率。', r'Find the r.m.s. speed of the oxygen molecules.',
      r'$p=\dfrac{1}{3}\rho\overline{c^2}$，$\sqrt{\overline{c^2}}=\sqrt{\dfrac{3(1.01\times10^{5})}{1.30}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(c),
      r'$p=\dfrac{1}{3}\rho\overline{c^2}$, $\sqrt{\overline{c^2}}=\sqrt{\dfrac{3(1.01\times10^{5})}{1.30}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(c), '1M+1A'),
    P(2, 3, r'把氧氣密封在剛性容器內加熱，直至壓強加倍。求新的方均根速率。',
      r'The oxygen is sealed in a rigid container and heated until its pressure is doubled. Find the new r.m.s. speed.',
      r'密度不變，$\overline{c^2}\propto p$，速率變為 $\sqrt{2}$ 倍 \quad 1M\\$%s\times\sqrt{2}=%s$ m s$^{-1}$ \quad 1A' % (sf(c), sf(c * math.sqrt(2))),
      r'The density is unchanged, $\overline{c^2}\propto p$, so the speed becomes $\sqrt{2}$ times \quad 1M\\$%s\times\sqrt{2}=%s$ m s$^{-1}$ \quad 1A' % (sf(c), sf(c * math.sqrt(2))), '1M+1A')])

cHe = crms(300, 0.004)
sq(1, r'一個房間內有一瓶氦氣（摩爾質量 4.0 g mol$^{-1}$）及一瓶氬氣（摩爾質量 40 g mol$^{-1}$），兩者溫度都是 300 K。%s' % RZ,
   r'A cylinder of helium (molar mass 4.0 g mol$^{-1}$) and a cylinder of argon (molar mass 40 g mol$^{-1}$) are in a room, both at 300 K.%s' % RE,
   [P(2, 3, r'比較氦原子與氬原子的平均動能，並解釋你的答案。', r'Compare the average kinetic energies of the helium atoms and the argon atoms. Explain your answer.',
      r'兩者相同 \quad 1\\平均動能 $E_\mathrm{K}=\dfrac{3RT}{2N_\mathrm{A}}$ 只取決於絕對溫度，而兩者溫度相同 \quad 1',
      r'They are the same \quad 1\\The average KE $E_\mathrm{K}=\dfrac{3RT}{2N_\mathrm{A}}$ depends only on the absolute temperature, which is the same for both \quad 1', '1+1'),
    P(2, 3, r'求氦原子與氬原子的方均根速率之比。', r'Find the ratio of the r.m.s. speed of the helium atoms to that of the argon atoms.',
      r'$\dfrac{1}{2}m\overline{c^2}$ 相同，$\sqrt{\overline{c^2}}\propto\dfrac{1}{\sqrt{M}}$ \quad 1M\\比例 $=\sqrt{\dfrac{40}{4.0}}=%s$ \quad 1A' % sf(math.sqrt(10)),
      r'$\dfrac{1}{2}m\overline{c^2}$ is the same, so $\sqrt{\overline{c^2}}\propto\dfrac{1}{\sqrt{M}}$ \quad 1M\\Ratio $=\sqrt{\dfrac{40}{4.0}}=%s$ \quad 1A' % sf(math.sqrt(10)), '1M+1A'),
    P(2, 3, r'求氦原子的方均根速率。', r'Find the r.m.s. speed of the helium atoms.',
      r'$\sqrt{\overline{c^2}}=\sqrt{\dfrac{3RT}{M}}=\sqrt{\dfrac{3(8.31)(300)}{0.0040}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(cHe),
      r'$\sqrt{\overline{c^2}}=\sqrt{\dfrac{3RT}{M}}=\sqrt{\dfrac{3(8.31)(300)}{0.0040}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(cHe), '1M+1A')])

r_ = 400 / 300
sq(1, r'一個密封燒瓶內的空氣在水浴中由 27 %s 加熱至 127 %s，如圖所示。燒瓶的膨脹可略去不計。' % (C, C),
   r'The air in a sealed flask is heated in a water bath from 27 %s to 127 %s, as shown. The expansion of the flask is negligible.' % (C, C),
   [P(2, 3, r'求加熱後與加熱前空氣分子平均動能之比。', r'Find the ratio of the average kinetic energy of the air molecules after heating to that before heating.',
      r'$E_\mathrm{K}\propto T$，$T_1=300$ K，$T_2=400$ K \quad 1M\\比例 $=\dfrac{400}{300}=%s$ \quad 1A' % sf(r_),
      r'$E_\mathrm{K}\propto T$, $T_1=300$ K, $T_2=400$ K \quad 1M\\Ratio $=\dfrac{400}{300}=%s$ \quad 1A' % sf(r_), '1M+1A'),
    P(1, 2, r'求加熱後與加熱前空氣分子方均根速率之比。', r'Find the ratio of the r.m.s. speed of the air molecules after heating to that before heating.',
      r'$\sqrt{\dfrac{400}{300}}=%s$ \quad 1A' % sf(math.sqrt(r_)), r'$\sqrt{\dfrac{400}{300}}=%s$ \quad 1A' % sf(math.sqrt(r_)), '1A'),
    P(2, 3, r'一名學生說：「溫度由 27 %s 升至 127 %s，所以分子的平均動能增至原來的 4.7 倍。」指出這名學生的錯誤。' % (C, C),
      r'A student says, "The temperature rises from 27 %s to 127 %s, so the average kinetic energy of the molecules becomes 4.7 times the original." Point out the student’s mistake.' % (C, C),
      r'平均動能與絕對溫度（K）成正比，不是與攝氏溫度成正比 \quad 1\\應以 300 K 及 400 K 計，平均動能只增至 1.33 倍 \quad 1',
      r'The average KE is proportional to the absolute temperature (K), not the Celsius temperature \quad 1\\Using 300 K and 400 K, the average KE becomes only 1.33 times \quad 1', '1+1')],
   **figs(flask_bath))

p, rho = 1.01e5, 1.29
c = math.sqrt(3 * p / rho)
sq(1, r'根據分子運動論，理想氣體滿足 %s，其中 $N$ 是分子數，$m$ 是一個分子的質量。' % KIN,
   r'According to the kinetic theory, an ideal gas satisfies %s, where $N$ is the number of molecules and $m$ is the mass of one molecule.' % KIN,
   [P(1, 2, r'證明 $p=\dfrac{1}{3}\rho\overline{c^2}$，其中 $\rho$ 是氣體的密度。', r'Show that $p=\dfrac{1}{3}\rho\overline{c^2}$, where $\rho$ is the density of the gas.',
      r'$Nm$ 是氣體的總質量，$\rho=\dfrac{Nm}{V}$，所以 $p=\dfrac{1}{3}\dfrac{Nm}{V}\overline{c^2}=\dfrac{1}{3}\rho\overline{c^2}$ \quad 1',
      r'$Nm$ is the total mass of the gas, $\rho=\dfrac{Nm}{V}$, so $p=\dfrac{1}{3}\dfrac{Nm}{V}\overline{c^2}=\dfrac{1}{3}\rho\overline{c^2}$ \quad 1', '1'),
    P(2, 3, r'在海平面，空氣的密度為 1.29 kg m$^{-3}$，壓強為 $1.01\times10^{5}$ Pa。求空氣分子的方均根速率。',
      r'At sea level, the density of air is 1.29 kg m$^{-3}$ and the pressure is $1.01\times10^{5}$ Pa. Find the r.m.s. speed of the air molecules.',
      r'$\sqrt{\overline{c^2}}=\sqrt{\dfrac{3(1.01\times10^{5})}{1.29}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(c),
      r'$\sqrt{\overline{c^2}}=\sqrt{\dfrac{3(1.01\times10^{5})}{1.29}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(c), '1M+1A'),
    P(2, 3, r'把一些空氣在恆溫下慢慢壓縮。空氣分子的方均根速率會怎樣改變？解釋你的答案。',
      r'Some air is compressed slowly at constant temperature. How does the r.m.s. speed of the air molecules change? Explain your answer.',
      r'不變 \quad 1\\溫度不變，分子平均動能不變（或 $p$ 與 $\rho$ 以相同比例增加，$\dfrac{p}{\rho}$ 不變） \quad 1',
      r'It is unchanged \quad 1\\The temperature is constant, so the average KE of the molecules is unchanged (or $p$ and $\rho$ increase in the same ratio, so $\dfrac{p}{\rho}$ is unchanged) \quad 1', '1+1')])

# ---- 中 ----
grad = 8.28e-21 / 400
NA_ = 3 * R / (2 * grad)
sq(2, r'線圖顯示某理想氣體分子的平均動能 $E_\mathrm{K}$ 怎樣隨絕對溫度 $T$ 改變。線上的點 P 的坐標為 (400 K, $8.28\times10^{-21}$ J)。',
   r'The graph shows how the average kinetic energy $E_\mathrm{K}$ of the molecules of an ideal gas varies with the absolute temperature $T$. Point P on the line has coordinates (400 K, $8.28\times10^{-21}$ J).',
   [P(1, 2, r'解釋為何線圖是一條通過原點的直線。', r'Explain why the graph is a straight line passing through the origin.',
      r'$E_\mathrm{K}=\dfrac{3R}{2N_\mathrm{A}}T$，$\dfrac{3R}{2N_\mathrm{A}}$ 是常數，所以 $E_\mathrm{K}\propto T$ \quad 1',
      r'$E_\mathrm{K}=\dfrac{3R}{2N_\mathrm{A}}T$ and $\dfrac{3R}{2N_\mathrm{A}}$ is a constant, so $E_\mathrm{K}\propto T$ \quad 1', '1'),
    P(1, 2, r'求線的斜率。', r'Find the gradient of the line.',
      r'斜率 $=\dfrac{8.28\times10^{-21}}{400}=%s$ J K$^{-1}$ \quad 1A' % sci(grad),
      r'Gradient $=\dfrac{8.28\times10^{-21}}{400}=%s$ J K$^{-1}$ \quad 1A' % sci(grad), '1A'),
    P(2, 3, r'已知 $R=8.31$ J mol$^{-1}$ K$^{-1}$，利用斜率求阿佛加德羅常數 $N_\mathrm{A}$。',
      r'Given $R=8.31$ J mol$^{-1}$ K$^{-1}$, use the gradient to find the Avogadro constant $N_\mathrm{A}$.',
      r'斜率 $=\dfrac{3R}{2N_\mathrm{A}}$，$N_\mathrm{A}=\dfrac{3(8.31)}{2(%s)}$ \quad 1M\\$=%s$ mol$^{-1}$ \quad 1A' % (sci(grad), sci(NA_)),
      r'Gradient $=\dfrac{3R}{2N_\mathrm{A}}$, $N_\mathrm{A}=\dfrac{3(8.31)}{2(%s)}$ \quad 1M\\$=%s$ mol$^{-1}$ \quad 1A' % (sci(grad), sci(NA_)), '1M+1A'),
    P(1, 2, r'求在 0 %s 時氣體分子的平均動能。' % C, r'Find the average kinetic energy of the gas molecules at 0 %s.' % C,
      r'$E_\mathrm{K}=(%s)(273)=%s$ J \quad 1A' % (sci(grad), sci(grad * 273)),
      r'$E_\mathrm{K}=(%s)(273)=%s$ J \quad 1A' % (sci(grad), sci(grad * 273)), '1A')],
   fig=graph((0, 500, 50), (0, 10, 1), '$T$ / K', r'$E_\mathrm{K}$ / $10^{-21}$ J',
             lambda X, Y: line(X, Y, 0, 0, 480, 480 * grad * 1e21) + dot(X, Y, 400, 8.28, 'P'), s=0.5, xt=2, yt=2))

m, v, Lb = 4.65e-26, 500, 0.20
dp = 2 * m * v
t = 2 * Lb / v
F = dp / t
sq(2, r'一個長方體容器長 0.20 m。一個質量為 $4.65\times10^{-26}$ kg 的氮分子以 500 m s$^{-1}$ 沿容器的長邊來回運動，每次與器壁 X 及器壁 Y 作彈性碰撞，如圖所示。不計分子與其他分子的碰撞。',
   r'A rectangular box is 0.20 m long. A nitrogen molecule of mass $4.65\times10^{-26}$ kg moves to and fro along the length of the box at 500 m s$^{-1}$, colliding elastically with wall X and wall Y each time, as shown. Ignore collisions with other molecules.',
   [P(2, 3, r'求分子每次撞擊器壁 X 時動量的改變的量值。', r'Find the magnitude of the change in momentum of the molecule each time it hits wall X.',
      r'$\Delta p=mu-(-mu)=2mu$ \quad 1M\\$=2(4.65\times10^{-26})(500)=%s$ N s \quad 1A' % sci(dp),
      r'$\Delta p=mu-(-mu)=2mu$ \quad 1M\\$=2(4.65\times10^{-26})(500)=%s$ N s \quad 1A' % sci(dp), '1M+1A'),
    P(2, 3, r'求分子連續兩次撞擊器壁 X 相隔的時間。', r'Find the time between two successive collisions of the molecule with wall X.',
      r'$t=\dfrac{2L}{u}=\dfrac{2(0.20)}{500}$ \quad 1M\\$=%s$ s \quad 1A' % sci(t, 2),
      r'$t=\dfrac{2L}{u}=\dfrac{2(0.20)}{500}$ \quad 1M\\$=%s$ s \quad 1A' % sci(t, 2), '1M+1A'),
    P(2, 3, r'求這個分子對器壁 X 的平均作用力。', r'Find the average force exerted by this molecule on wall X.',
      r'$F=\dfrac{\Delta p}{t}=\dfrac{%s}{%s}$ \quad 1M\\$=%s$ N \quad 1A' % (sci(dp), sci(t, 2), sci(F)),
      r'$F=\dfrac{\Delta p}{t}=\dfrac{%s}{%s}$ \quad 1M\\$=%s$ N \quad 1A' % (sci(dp), sci(t, 2), sci(F)), '1M+1A')],
   **figs(wall_fig, '$u=500$ m s$^{-1}$', '0.20 m', ''))

grad = 4.5e5 / 500
M = 3 * R / grad
sq(2, r'某理想氣體在不同溫度下分子的方均速率 $\overline{c^2}$ 如線圖所示。%s' % RZ,
   r'The graph shows the mean square speed $\overline{c^2}$ of the molecules of an ideal gas at different temperatures.%s' % RE,
   [P(2, 3, r'求線的斜率。', r'Find the gradient of the line.',
      r'斜率 $=\dfrac{4.5\times10^{5}}{500}$ \quad 1M\\$=%s$ m$^2$ s$^{-2}$ K$^{-1}$ \quad 1A' % sf(grad, 2),
      r'Gradient $=\dfrac{4.5\times10^{5}}{500}$ \quad 1M\\$=%s$ m$^2$ s$^{-2}$ K$^{-1}$ \quad 1A' % sf(grad, 2), '1M+1A'),
    P(3, 4, r'求氣體的摩爾質量，並以此判斷氣體是氦（4 g mol$^{-1}$）、氮（28 g mol$^{-1}$）還是氬（40 g mol$^{-1}$）。',
      r'Find the molar mass of the gas, and hence decide whether the gas is helium (4 g mol$^{-1}$), nitrogen (28 g mol$^{-1}$) or argon (40 g mol$^{-1}$).',
      r'$\overline{c^2}=\dfrac{3R}{M}T$，斜率 $=\dfrac{3R}{M}$ \quad 1M\\$M=\dfrac{3(8.31)}{900}=%s$ kg mol$^{-1}$ \quad 1A\\約 28 g mol$^{-1}$，是氮 \quad 1A' % sf(M),
      r'$\overline{c^2}=\dfrac{3R}{M}T$, gradient $=\dfrac{3R}{M}$ \quad 1M\\$M=\dfrac{3(8.31)}{900}=%s$ kg mol$^{-1}$ \quad 1A\\About 28 g mol$^{-1}$: nitrogen \quad 1A' % sf(M), '1M+1A+1A'),
    P(1, 2, r'若在同一圖上畫出氦氣的線，它與原來的線有何不同？', r'If the line for helium were drawn on the same graph, how would it differ from the original line?',
      r'仍是通過原點的直線，但斜率是原來的 7 倍（$\dfrac{28}{4}$） \quad 1',
      r'It is still a straight line through the origin, but its gradient is 7 times the original ($\dfrac{28}{4}$) \quad 1', '1')],
   fig=graph((0, 500, 50), (0, 5, 0.5), '$T$ / K', r'$\overline{c^2}$ / $10^{5}$ m$^2$ s$^{-2}$',
             lambda X, Y: line(X, Y, 0, 0, 500, 4.5) + dot(X, Y, 500, 4.5), s=0.5, xt=2, yt=2, yfmt='%.0f'))

Mt, V, p = 8.0e-4, 4.8e-3, 1.05e5
c2 = 3 * p * V / Mt
c = math.sqrt(c2)
Tk = 0.004 * c2 / (3 * R)
sq(2, r'一個派對氣球內有 0.80 g 氦氣，體積為 $4.8\times10^{-3}$ m$^3$，壓強為 $1.05\times10^{5}$ Pa。氦的摩爾質量為 4.0 g mol$^{-1}$。%s' % KZ,
   r'A party balloon contains 0.80 g of helium of volume $4.8\times10^{-3}$ m$^3$ at a pressure of $1.05\times10^{5}$ Pa. The molar mass of helium is 4.0 g mol$^{-1}$.%s' % KE,
   [P(2, 3, r'利用 %s 求氦原子的方均根速率。' % KIN, r'Use %s to find the r.m.s. speed of the helium atoms.' % KIN,
      r'$Nm=8.0\times10^{-4}$ kg，$\overline{c^2}=\dfrac{3pV}{Nm}=\dfrac{3(1.05\times10^{5})(4.8\times10^{-3})}{8.0\times10^{-4}}$ \quad 1M\\$\sqrt{\overline{c^2}}=%s$ m s$^{-1}$ \quad 1A' % sf(c),
      r'$Nm=8.0\times10^{-4}$ kg, $\overline{c^2}=\dfrac{3pV}{Nm}=\dfrac{3(1.05\times10^{5})(4.8\times10^{-3})}{8.0\times10^{-4}}$ \quad 1M\\$\sqrt{\overline{c^2}}=%s$ m s$^{-1}$ \quad 1A' % sf(c), '1M+1A'),
    P(2, 3, r'求氦氣的溫度。', r'Find the temperature of the helium.',
      r'$\overline{c^2}=\dfrac{3RT}{M}$，$T=\dfrac{(0.0040)(%s)}{3(8.31)}$ \quad 1M\\$=%s$ K \quad 1A' % (sci(c2), sf(Tk)),
      r'$\overline{c^2}=\dfrac{3RT}{M}$, $T=\dfrac{(0.0040)(%s)}{3(8.31)}$ \quad 1M\\$=%s$ K \quad 1A' % (sci(c2), sf(Tk)), '1M+1A'),
    P(1, 2, r'求一個氦原子的平均動能。', r'Find the average kinetic energy of a helium atom.',
      r'$E_\mathrm{K}=\dfrac{3(8.31)(%s)}{2(6.02\times10^{23})}=%s$ J（用未捨入的 $T$ 計得 $%s$ J，兩者皆可） \quad 1A' % (sf(Tk), sci(ek(float(sf(Tk)))), sci(ek(Tk))),
      r'$E_\mathrm{K}=\dfrac{3(8.31)(%s)}{2(6.02\times10^{23})}=%s$ J (using the unrounded $T$ gives $%s$ J; either is accepted) \quad 1A' % (sf(Tk), sci(ek(float(sf(Tk)))), sci(ek(Tk))), '1A')])

p, V, Tk, M = 1.2e5, 2.5e-3, 290, 0.028
N = p * V * NA / (R * Tk)
m = M / NA
c = math.sqrt(3 * p * V / (N * m))
sq(2, r'一個容積 $2.5\times10^{-3}$ m$^3$ 的密封容器載有氮氣，壓強為 $1.2\times10^{5}$ Pa，溫度為 290 K。氮的摩爾質量為 0.028 kg mol$^{-1}$。%s' % KZ,
   r'A sealed container of volume $2.5\times10^{-3}$ m$^3$ holds nitrogen at a pressure of $1.2\times10^{5}$ Pa and a temperature of 290 K. The molar mass of nitrogen is 0.028 kg mol$^{-1}$.%s' % KE,
   [P(2, 3, r'求容器內氮分子的數目。', r'Find the number of nitrogen molecules in the container.',
      r'$n=\dfrac{pV}{RT}=\dfrac{(1.2\times10^{5})(2.5\times10^{-3})}{8.31(290)}=%s$ mol \quad 1M\\$N=nN_\mathrm{A}=%s$ \quad 1A' % (sf(p * V / (R * Tk)), sci(N)),
      r'$n=\dfrac{pV}{RT}=\dfrac{(1.2\times10^{5})(2.5\times10^{-3})}{8.31(290)}=%s$ mol \quad 1M\\$N=nN_\mathrm{A}=%s$ \quad 1A' % (sf(p * V / (R * Tk)), sci(N)), '1M+1A'),
    P(1, 2, r'求一個氮分子的質量。', r'Find the mass of one nitrogen molecule.',
      r'$m=\dfrac{0.028}{6.02\times10^{23}}=%s$ kg \quad 1A' % sci(m), r'$m=\dfrac{0.028}{6.02\times10^{23}}=%s$ kg \quad 1A' % sci(m), '1A'),
    P(2, 3, r'利用 %s 求氮分子的方均根速率。' % KIN, r'Use %s to find the r.m.s. speed of the nitrogen molecules.' % KIN,
      r'$\overline{c^2}=\dfrac{3pV}{Nm}=\dfrac{3(1.2\times10^{5})(2.5\times10^{-3})}{(%s)(%s)}$ \quad 1M\\$\sqrt{\overline{c^2}}=%s$ m s$^{-1}$ \quad 1A' % (sci(N), sci(m), sf(c)),
      r'$\overline{c^2}=\dfrac{3pV}{Nm}=\dfrac{3(1.2\times10^{5})(2.5\times10^{-3})}{(%s)(%s)}$ \quad 1M\\$\sqrt{\overline{c^2}}=%s$ m s$^{-1}$ \quad 1A' % (sci(N), sci(m), sf(c)), '1M+1A')])

spd = [200, 400, 600, 800]
cnt = [2, 5, 8, 5]
Nt = sum(cnt)
mean = sum(a * b for a, b in zip(spd, cnt)) / Nt
msq = sum(a * a * b for a, b in zip(spd, cnt)) / Nt
rms = math.sqrt(msq)
Tar = 0.040 * msq / (3 * R)


def bars(X, Y):
    b = ''
    for v, k in zip(spd, cnt):
        b += r'\fill[gray!55] (%.3f,0) rectangle (%.3f,%.3f); \draw (%.3f,0) rectangle (%.3f,%.3f);' % (
            X(v - 50), X(v + 50), Y(k), X(v - 50), X(v + 50), Y(k))
    return b


sq(2, r'某一刻，一個容器內 20 個氣體分子的速率分佈如棒形圖所示（每個分子的速率取最接近的 200 m s$^{-1}$、400 m s$^{-1}$、600 m s$^{-1}$ 或 800 m s$^{-1}$）。',
   r'At a certain instant, the speeds of 20 gas molecules in a container are distributed as shown in the bar chart (each speed is taken to the nearest of 200 m s$^{-1}$, 400 m s$^{-1}$, 600 m s$^{-1}$ or 800 m s$^{-1}$).',
   [P(1, 2, r'求這些分子的平均速率。', r'Find the mean speed of these molecules.',
      r'$\dfrac{2(200)+5(400)+8(600)+5(800)}{20}=%s$ m s$^{-1}$ \quad 1A' % sf(mean),
      r'$\dfrac{2(200)+5(400)+8(600)+5(800)}{20}=%s$ m s$^{-1}$ \quad 1A' % sf(mean), '1A'),
    P(2, 3, r'求這些分子的方均根速率。', r'Find the r.m.s. speed of these molecules.',
      r'$\overline{c^2}=\dfrac{2(200^2)+5(400^2)+8(600^2)+5(800^2)}{20}=%s$ m$^2$ s$^{-2}$ \quad 1M\\$\sqrt{\overline{c^2}}=%s$ m s$^{-1}$ \quad 1A' % (sci(msq), sf(rms)),
      r'$\overline{c^2}=\dfrac{2(200^2)+5(400^2)+8(600^2)+5(800^2)}{20}=%s$ m$^2$ s$^{-2}$ \quad 1M\\$\sqrt{\overline{c^2}}=%s$ m s$^{-1}$ \quad 1A' % (sci(msq), sf(rms)), '1M+1A'),
    P(2, 3, r'假設這個方均根速率代表整個氣體，而氣體是氬（摩爾質量 0.040 kg mol$^{-1}$），估算氣體的溫度。%s' % RZ,
      r'Assuming this r.m.s. speed represents the whole gas and the gas is argon (molar mass 0.040 kg mol$^{-1}$), estimate the temperature of the gas.%s' % RE,
      r'$T=\dfrac{M\overline{c^2}}{3R}=\dfrac{(0.040)(%s)}{3(8.31)}$ \quad 1M\\$=%s$ K \quad 1A' % (sci(msq), sf(Tar)),
      r'$T=\dfrac{M\overline{c^2}}{3R}=\dfrac{(0.040)(%s)}{3(8.31)}$ \quad 1M\\$=%s$ K \quad 1A' % (sci(msq), sf(Tar)), '1M+1A')],
   fig_zh=graph((0, 1000, 100), (0, 10, 1), r'速率 / m s$^{-1}$', '分子數目', bars, s=0.45, xt=2, yt=2),
   fig_en=graph((0, 1000, 100), (0, 10, 1), r'speed / m s$^{-1}$', 'number of molecules', bars, s=0.45, xt=2, yt=2))

cH = crms(300, 0.002)
sq(2, r'一個容器內有氫氣（摩爾質量 2.0 g mol$^{-1}$）及氮氣（摩爾質量 28 g mol$^{-1}$）的混合物，溫度為 300 K。%s' % RZ,
   r'A container holds a mixture of hydrogen (molar mass 2.0 g mol$^{-1}$) and nitrogen (molar mass 28 g mol$^{-1}$) at 300 K.%s' % RE,
   [P(1, 2, r'氫分子與氮分子的平均動能之比是多少？', r'What is the ratio of the average kinetic energy of the hydrogen molecules to that of the nitrogen molecules?',
      r'$1:1$（溫度相同） \quad 1A', r'$1:1$ (same temperature) \quad 1A', '1A'),
    P(2, 3, r'求氫分子與氮分子的方均根速率之比。', r'Find the ratio of the r.m.s. speed of the hydrogen molecules to that of the nitrogen molecules.',
      r'$\sqrt{\overline{c^2}}\propto\dfrac{1}{\sqrt{M}}$ \quad 1M\\比例 $=\sqrt{\dfrac{28}{2.0}}=%s$ \quad 1A' % sf(math.sqrt(14)),
      r'$\sqrt{\overline{c^2}}\propto\dfrac{1}{\sqrt{M}}$ \quad 1M\\Ratio $=\sqrt{\dfrac{28}{2.0}}=%s$ \quad 1A' % sf(math.sqrt(14)), '1M+1A'),
    P(2, 3, r'求氫分子的方均根速率。', r'Find the r.m.s. speed of the hydrogen molecules.',
      r'$\sqrt{\dfrac{3(8.31)(300)}{0.0020}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(cH),
      r'$\sqrt{\dfrac{3(8.31)(300)}{0.0020}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(cH), '1M+1A'),
    P(2, 3, r'容器壁上有一個極小的孔。解釋為何最初從小孔漏出的氣體中，氫分子所佔的比例比容器內的大。',
      r'There is a tiny hole in the wall of the container. Explain why, at first, the proportion of hydrogen molecules in the gas escaping through the hole is greater than that in the container.',
      r'氫分子的方均根速率較大（運動較快） \quad 1\\單位時間內有較多氫分子到達小孔而逸出 \quad 1',
      r'Hydrogen molecules have a larger r.m.s. speed (move faster) \quad 1\\so more hydrogen molecules reach the hole and escape per unit time \quad 1', '1+1')])

Ts = [200, 300, 400, 500]
M = 0.040
cs = [crms(x, M) for x in Ts]
csr = [round(x) for x in cs]
ratios = [x * x / tt for x, tt in zip(csr, Ts)]
M_est = 3 * R / (sum(ratios) / 4)
sq(2, r'表中列出某理想氣體在不同溫度下分子的方均根速率。%s' % RZ,
   r'The table shows the r.m.s. speed of the molecules of an ideal gas at different temperatures.%s' % RE,
   [P(2, 3, r'計算每組數據的 $\dfrac{\overline{c^2}}{T}$，並以此說明方均根速率與 $\sqrt{T}$ 成正比。',
      r'Calculate $\dfrac{\overline{c^2}}{T}$ for each set of data, and hence show that the r.m.s. speed is proportional to $\sqrt{T}$.',
      r'$\dfrac{\overline{c^2}}{T}$ 分別為 %s（m$^2$ s$^{-2}$ K$^{-1}$） \quad 1A\\各值大致相同，$\overline{c^2}\propto T$，所以 $\sqrt{\overline{c^2}}\propto\sqrt{T}$ \quad 1' % '、'.join(sf(x) for x in ratios),
      r'$\dfrac{\overline{c^2}}{T}$ = %s (m$^2$ s$^{-2}$ K$^{-1}$) \quad 1A\\The values are about the same, so $\overline{c^2}\propto T$ and $\sqrt{\overline{c^2}}\propto\sqrt{T}$ \quad 1' % ', '.join(sf(x) for x in ratios), '1A+1'),
    P(2, 3, r'求氣體的摩爾質量。', r'Find the molar mass of the gas.',
      r'$\dfrac{\overline{c^2}}{T}=\dfrac{3R}{M}$，$M=\dfrac{3(8.31)}{%s}$ \quad 1M\\$=%s$ kg mol$^{-1}$ \quad 1A' % (sf(sum(ratios) / 4), sf(M_est)),
      r'$\dfrac{\overline{c^2}}{T}=\dfrac{3R}{M}$, $M=\dfrac{3(8.31)}{%s}$ \quad 1M\\$=%s$ kg mol$^{-1}$ \quad 1A' % (sf(sum(ratios) / 4), sf(M_est)), '1M+1A'),
    P(1, 2, r'預測氣體在 800 K 時分子的方均根速率。', r'Predict the r.m.s. speed of the gas molecules at 800 K.',
      r'$%d\times\sqrt{\dfrac{800}{200}}=%s$ m s$^{-1}$ \quad 1A' % (csr[0], sf(csr[0] * 2)),
      r'$%d\times\sqrt{\dfrac{800}{200}}=%s$ m s$^{-1}$ \quad 1A' % (csr[0], sf(csr[0] * 2)), '1A')],
   fig_zh=table([('$T$ / K', [str(x) for x in Ts]), (r'方均根速率 / m s$^{-1}$', [str(x) for x in csr])], hw=3.6, cw=1.3),
   fig_en=table([('$T$ / K', [str(x) for x in Ts]), (r'r.m.s. speed / m s$^{-1}$', [str(x) for x in csr])], hw=3.6, cw=1.3))

sq(2, r'一些空氣被活塞封在氣缸內，如圖所示。把活塞慢慢推入，使空氣的體積由 1.2 L 減至 0.40 L，空氣的溫度保持不變。最初空氣的壓強為 $1.0\times10^{5}$ Pa。',
   r'Some air is trapped in a cylinder by a piston, as shown. The piston is pushed in slowly so that the volume of the air decreases from 1.2 L to 0.40 L, while the temperature of the air stays constant. The initial pressure of the air is $1.0\times10^{5}$ Pa.',
   [P(1, 2, r'求空氣最後的壓強。', r'Find the final pressure of the air.',
      r'$p_2=\dfrac{(1.0\times10^{5})(1.2)}{0.40}=3.0\times10^{5}$ Pa \quad 1A', r'$p_2=\dfrac{(1.0\times10^{5})(1.2)}{0.40}=3.0\times10^{5}$ Pa \quad 1A', '1A'),
    P(1, 2, r'空氣分子的方均根速率有何改變？', r'How does the r.m.s. speed of the air molecules change?',
      r'不變（溫度不變） \quad 1', r'Unchanged (the temperature is unchanged) \quad 1', '1'),
    P(1, 2, r'單位體積內的分子數變為原來的多少倍？', r'By what factor does the number of molecules per unit volume change?',
      r'3 倍 \quad 1A', r'3 times \quad 1A', '1A'),
    P(2, 3, r'用分子運動論解釋為何空氣的壓強增加。', r'Use the kinetic theory to explain why the pressure of the air increases.',
      r'分子的平均速率不變，每次撞擊器壁的平均作用力不變 \quad 1\\單位體積內分子數增加，分子每秒撞擊單位面積器壁的次數增加，所以壓強增加 \quad 1',
      r'The average speed of the molecules is unchanged, so the average force per collision with the wall is unchanged \quad 1\\There are more molecules per unit volume, so the number of collisions per second on each unit area of the wall increases and the pressure increases \quad 1', '1+1')],
   **figs(piston_fig))

c1, c2_ = crms(300, 0.028), crms(260, 0.028)
dec = (300 - 260) / 300 * 100
sq(2, r'把空氣當作摩爾質量為 0.028 kg mol$^{-1}$ 的理想氣體。海平面的氣溫為 27 %s，某山頂的氣溫為 $-13$ %s。%s' % (C, C, RZ),
   r'Treat air as an ideal gas of molar mass 0.028 kg mol$^{-1}$. The air temperature at sea level is 27 %s and at the top of a mountain is $-13$ %s.%s' % (C, C, RE),
   [P(2, 3, r'求海平面空氣分子的方均根速率。', r'Find the r.m.s. speed of the air molecules at sea level.',
      r'$\sqrt{\dfrac{3(8.31)(300)}{0.028}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(c1),
      r'$\sqrt{\dfrac{3(8.31)(300)}{0.028}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(c1), '1M+1A'),
    P(1, 2, r'求山頂空氣分子的方均根速率。', r'Find the r.m.s. speed of the air molecules at the top of the mountain.',
      r'$\sqrt{\dfrac{3(8.31)(260)}{0.028}}=%s$ m s$^{-1}$ \quad 1A' % sf(c2_),
      r'$\sqrt{\dfrac{3(8.31)(260)}{0.028}}=%s$ m s$^{-1}$ \quad 1A' % sf(c2_), '1A'),
    P(2, 3, r'山頂空氣分子的平均動能比海平面的少了百分之幾？', r'By what percentage is the average kinetic energy of the air molecules at the top of the mountain less than that at sea level?',
      r'$E_\mathrm{K}\propto T$：$\dfrac{300-260}{300}\times100\%%$ \quad 1M\\$=%s\%%$ \quad 1A' % sf(dec),
      r'$E_\mathrm{K}\propto T$: $\dfrac{300-260}{300}\times100\%%$ \quad 1M\\$=%s\%%$ \quad 1A' % sf(dec), '1M+1A')])

# ---- 難 ----
sq(3, r'一個邊長為 $L$ 的立方體容器內有 $N$ 個相同的理想氣體分子，每個分子的質量為 $m$。圖中顯示其中一個分子，它的速度垂直於面 X 的分量為 $u$。',
   r'A cubical container of side $L$ holds $N$ identical molecules of an ideal gas, each of mass $m$. The figure shows one of the molecules; the component of its velocity perpendicular to face X is $u$.',
   [P(1, 2, r'分子與面 X 作彈性碰撞。寫出分子動量的改變的量值。', r'The molecule collides elastically with face X. Write down the magnitude of the change in momentum of the molecule.',
      r'$2mu$ \quad 1A', r'$2mu$ \quad 1A', '1A'),
    P(2, 3, r'證明這個分子對面 X 的平均作用力為 $\dfrac{mu^2}{L}$。（不計分子之間的碰撞。）',
      r'Show that the average force exerted by this molecule on face X is $\dfrac{mu^2}{L}$. (Ignore collisions between molecules.)',
      r'連續兩次撞擊面 X 相隔 $\dfrac{2L}{u}$ \quad 1M\\$F=\dfrac{2mu}{2L/u}=\dfrac{mu^2}{L}$ \quad 1',
      r'Time between successive collisions with face X is $\dfrac{2L}{u}$ \quad 1M\\$F=\dfrac{2mu}{2L/u}=\dfrac{mu^2}{L}$ \quad 1', '1M+1'),
    P(3, 5, r'由此證明 %s，其中 $V$ 是容器的容積，$p$ 是氣體壓強。' % KIN,
      r'Hence show that %s, where $V$ is the volume of the container and $p$ is the pressure of the gas.' % KIN,
      r'所有分子對面 X 的總力 $=\dfrac{m}{L}(u_1^2+u_2^2+\cdots+u_N^2)=\dfrac{Nm\overline{u^2}}{L}$ \quad 1M\\分子運動無規則，$\overline{c^2}=\overline{u^2}+\overline{v^2}+\overline{w^2}=3\overline{u^2}$ \quad 1M\\$p=\dfrac{F}{L^2}=\dfrac{Nm\overline{c^2}}{3L^3}$，即 $pV=\dfrac{1}{3}Nm\overline{c^2}$ \quad 1',
      r'Total force on face X $=\dfrac{m}{L}(u_1^2+u_2^2+\cdots+u_N^2)=\dfrac{Nm\overline{u^2}}{L}$ \quad 1M\\The motion is random, so $\overline{c^2}=\overline{u^2}+\overline{v^2}+\overline{w^2}=3\overline{u^2}$ \quad 1M\\$p=\dfrac{F}{L^2}=\dfrac{Nm\overline{c^2}}{3L^3}$, i.e. $pV=\dfrac{1}{3}Nm\overline{c^2}$ \quad 1', '1M+1M+1'),
    P(2, 3, r'利用 $pV=nRT$ 及 $N=nN_\mathrm{A}$，證明分子的平均動能為 %s。' % EK,
      r'Using $pV=nRT$ and $N=nN_\mathrm{A}$, show that the average kinetic energy of the molecules is %s.' % EK,
      r'$\dfrac{1}{3}Nm\overline{c^2}=nRT=\dfrac{N}{N_\mathrm{A}}RT$ \quad 1M\\$\dfrac{1}{2}m\overline{c^2}=\dfrac{3}{2}\cdot\dfrac{RT}{N_\mathrm{A}}=\dfrac{3RT}{2N_\mathrm{A}}$ \quad 1',
      r'$\dfrac{1}{3}Nm\overline{c^2}=nRT=\dfrac{N}{N_\mathrm{A}}RT$ \quad 1M\\$\dfrac{1}{2}m\overline{c^2}=\dfrac{3}{2}\cdot\dfrac{RT}{N_\mathrm{A}}=\dfrac{3RT}{2N_\mathrm{A}}$ \quad 1', '1M+1')],
   **figs(cube_fig))

TB = 300 * 20 / 4
sq(3, r'容器 A 載有 300 K 的氦氣（摩爾質量 4.0 g mol$^{-1}$），容器 B 載有氖氣（摩爾質量 20 g mol$^{-1}$）。兩種氣體分子的方均根速率相同。',
   r'Container A holds helium (molar mass 4.0 g mol$^{-1}$) at 300 K and container B holds neon (molar mass 20 g mol$^{-1}$). The r.m.s. speeds of the molecules of the two gases are the same.',
   [P(2, 3, r'求氖氣的溫度。', r'Find the temperature of the neon.',
      r'$\overline{c^2}=\dfrac{3RT}{M}$ 相同，$\dfrac{T_B}{20}=\dfrac{300}{4.0}$ \quad 1M\\$T_B=%s$ K \quad 1A' % sf(TB, 3),
      r'Equal $\overline{c^2}=\dfrac{3RT}{M}$, so $\dfrac{T_B}{20}=\dfrac{300}{4.0}$ \quad 1M\\$T_B=%s$ K \quad 1A' % sf(TB, 3), '1M+1A'),
    P(1, 2, r'求氦原子與氖原子的平均動能之比。', r'Find the ratio of the average kinetic energy of a helium atom to that of a neon atom.',
      r'$300:1500=1:5$ \quad 1A', r'$300:1500=1:5$ \quad 1A', '1A'),
    P(2, 3, r'若 A 和 B 的容積及壓強都相同，求 A 內氦氣的質量與 B 內氖氣的質量之比。',
      r'If A and B have the same volume and the same pressure, find the ratio of the mass of helium in A to the mass of neon in B.',
      r'$n\propto\dfrac{1}{T}$：$n_A:n_B=1500:300=5:1$ \quad 1M\\質量比 $=5(4.0):1(20)=1:1$ \quad 1A',
      r'$n\propto\dfrac{1}{T}$: $n_A:n_B=1500:300=5:1$ \quad 1M\\Mass ratio $=5(4.0):1(20)=1:1$ \quad 1A', '1M+1A')])

sq(3, r'一個剛性容器內的理想氣體溫度為 280 K。容器漏氣，一半氣體分子逸出。之後把剩下的氣體加熱，直至壓強回復至原來的數值。',
   r'An ideal gas in a rigid container is at 280 K. The container leaks and half of the gas molecules escape. The remaining gas is then heated until its pressure returns to the original value.',
   [P(2, 3, r'求氣體最後的溫度。', r'Find the final temperature of the gas.',
      r'$pV=nRT$，$p$、$V$ 不變，$n$ 減半，$T$ 須加倍 \quad 1M\\$T=560$ K \quad 1A',
      r'$pV=nRT$ with $p$ and $V$ unchanged and $n$ halved, so $T$ must double \quad 1M\\$T=560$ K \quad 1A', '1M+1A'),
    P(1, 2, r'求最後與最初分子的方均根速率之比。', r'Find the ratio of the final r.m.s. speed of the molecules to the initial one.',
      r'$\sqrt{\dfrac{560}{280}}=%s$ \quad 1A' % sf(math.sqrt(2)), r'$\sqrt{\dfrac{560}{280}}=%s$ \quad 1A' % sf(math.sqrt(2)), '1A'),
    P(2, 3, r'容器內氣體分子的總動能最後是最初的多少倍？解釋你的答案。',
      r'How many times the initial value is the final total kinetic energy of the gas molecules in the container? Explain your answer.',
      r'總動能 $=\dfrac{3}{2}pV$（或 $N$ 減半而平均動能加倍） \quad 1\\$p$、$V$ 與最初相同，所以總動能相同，是 1 倍 \quad 1',
      r'Total KE $=\dfrac{3}{2}pV$ (or $N$ is halved while the average KE doubles) \quad 1\\$p$ and $V$ are the same as at first, so the total KE is the same: 1 time \quad 1', '1+1')])

p, Tk = 1.0e5, 300
nd = p * NA / (R * Tk)
d = (1 / nd) ** (1 / 3)
sq(3, r'根據分子運動論，理想氣體滿足 %s。' % KIN,
   r'According to the kinetic theory, an ideal gas satisfies %s.' % KIN,
   [P(2, 3, r'證明 $p=\dfrac{2}{3}\left(\dfrac{N}{V}\right)E_\mathrm{K}$，其中 $E_\mathrm{K}$ 是分子的平均動能。',
      r'Show that $p=\dfrac{2}{3}\left(\dfrac{N}{V}\right)E_\mathrm{K}$, where $E_\mathrm{K}$ is the average kinetic energy of the molecules.',
      r'$p=\dfrac{1}{3}\dfrac{N}{V}m\overline{c^2}$ \quad 1\\$=\dfrac{2}{3}\dfrac{N}{V}\left(\dfrac{1}{2}m\overline{c^2}\right)=\dfrac{2}{3}\left(\dfrac{N}{V}\right)E_\mathrm{K}$ \quad 1',
      r'$p=\dfrac{1}{3}\dfrac{N}{V}m\overline{c^2}$ \quad 1\\$=\dfrac{2}{3}\dfrac{N}{V}\left(\dfrac{1}{2}m\overline{c^2}\right)=\dfrac{2}{3}\left(\dfrac{N}{V}\right)E_\mathrm{K}$ \quad 1', '1+1'),
    P(2, 3, r'求在 $1.0\times10^{5}$ Pa 及 300 K 下，理想氣體每立方米的分子數。%s' % KZ,
      r'Find the number of molecules per cubic metre of an ideal gas at $1.0\times10^{5}$ Pa and 300 K.%s' % KE,
      r'$E_\mathrm{K}=%s$ J，$\dfrac{N}{V}=\dfrac{3p}{2E_\mathrm{K}}$（或 $\dfrac{pN_\mathrm{A}}{RT}$） \quad 1M\\$=%s$ m$^{-3}$ \quad 1A' % (sci(ek(Tk)), sci(nd)),
      r'$E_\mathrm{K}=%s$ J, $\dfrac{N}{V}=\dfrac{3p}{2E_\mathrm{K}}$ (or $\dfrac{pN_\mathrm{A}}{RT}$) \quad 1M\\$=%s$ m$^{-3}$ \quad 1A' % (sci(ek(Tk)), sci(nd)), '1M+1A'),
    P(2, 3, r'每個分子平均佔有的空間可看作一個邊長為 $d$ 的立方體。求 $d$，並與分子的直徑（約 $3\times10^{-10}$ m）比較，說明為何可假設分子本身的體積可略去不計。',
      r'The space occupied on average by each molecule can be regarded as a cube of side $d$. Find $d$, and compare it with the diameter of a molecule (about $3\times10^{-10}$ m) to explain why the volume of the molecules themselves can be assumed negligible.',
      r'$d=\left(\dfrac{1}{%s}\right)^{1/3}=%s$ m \quad 1A\\$d$ 約為分子直徑的 10 倍，分子本身的體積只佔氣體體積極小部分 \quad 1' % (sci(nd), sci(d, 2)),
      r'$d=\left(\dfrac{1}{%s}\right)^{1/3}=%s$ m \quad 1A\\$d$ is about 10 times the molecular diameter, so the molecules themselves occupy only a tiny fraction of the volume of the gas \quad 1' % (sci(nd), sci(d, 2)), '1A+1')])


# =====================================================================
# ideal：SQ（10 題）
# =====================================================================
T = 'ideal'

p, V, Tk, M = 1.5e6, 0.010, 290, 0.040
n = p * V / (R * Tk)
p2 = 9.0e5
used = n * (1 - p2 / p) * M
sq(1, r'一個容積 0.010 m$^3$ 的氬氣瓶用於焊接。瓶內氬氣的壓強為 $1.5\times10^{6}$ Pa，溫度為 17 %s，如圖所示。氬的摩爾質量為 0.040 kg mol$^{-1}$。%s' % (C, KZ),
   r'An argon cylinder of volume 0.010 m$^3$ is used for welding. The argon inside is at a pressure of $1.5\times10^{6}$ Pa and a temperature of 17 %s, as shown. The molar mass of argon is 0.040 kg mol$^{-1}$.%s' % (C, KE),
   [P(2, 3, r'求瓶內氬氣的摩爾數。', r'Find the number of moles of argon in the cylinder.',
      r'$n=\dfrac{(1.5\times10^{6})(0.010)}{8.31(290)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n),
      r'$n=\dfrac{(1.5\times10^{6})(0.010)}{8.31(290)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n), '1M+1A'),
    P(1, 2, r'求瓶內氬氣的質量。', r'Find the mass of argon in the cylinder.',
      r'$%s\times0.040=%s$ kg \quad 1A' % (sf(n), sf(n * M)), r'$%s\times0.040=%s$ kg \quad 1A' % (sf(n), sf(n * M)), '1A'),
    P(1, 2, r'求瓶內氬原子的數目。', r'Find the number of argon atoms in the cylinder.',
      r'$N=%s\times6.02\times10^{23}=%s$ \quad 1A' % (sf(n), sci(n * NA)), r'$N=%s\times6.02\times10^{23}=%s$ \quad 1A' % (sf(n), sci(n * NA)), '1A'),
    P(2, 3, r'用了一些氬氣後，瓶內壓強降至 $9.0\times10^{5}$ Pa，溫度仍為 17 %s。求用去了的氬氣質量。' % C,
      r'After some argon has been used, the pressure in the cylinder falls to $9.0\times10^{5}$ Pa, the temperature still being 17 %s. Find the mass of argon used.' % C,
      r'同 $V$、$T$ 下 $n\propto p$：餘下 $\dfrac{9.0}{15}$ \quad 1M\\用去 $%s\times\left(1-\dfrac{9.0}{15}\right)=%s$ kg \quad 1A' % (sf(n * M), sf(used)),
      r'At the same $V$ and $T$, $n\propto p$: fraction left $=\dfrac{9.0}{15}$ \quad 1M\\Mass used $=%s\times\left(1-\dfrac{9.0}{15}\right)=%s$ kg \quad 1A' % (sf(n * M), sf(used)), '1M+1A')],
   fig_zh=cylinder_fig('zh', '氬氣', r'$V=0.010$ m$^3$\\$p=1.5\times10^{6}$ Pa\\$\theta=17$ %s' % C),
   fig_en=cylinder_fig('en', 'argon', r'$V=0.010$ m$^3$\\$p=1.5\times10^{6}$ Pa\\$\theta=17$ %s' % C))

smp = [('P', 1.0e5, 2.0e-3, 300), ('Q', 2.0e5, 1.5e-3, 400), ('R', 0.50e5, 5.0e-3, 250)]
k = [a * b / c for _, a, b, c in smp]
NR = k[2] / R * NA
sq(1, r'表中列出三個氮氣樣本 P、Q 和 R 的壓強、體積及溫度。%s' % KZ,
   r'The table shows the pressure, volume and temperature of three samples P, Q and R of nitrogen.%s' % KE,
   [P(2, 3, r'計算每個樣本的 $\dfrac{pV}{T}$。', r'Calculate $\dfrac{pV}{T}$ for each sample.',
      r'P：%s J K$^{-1}$；Q：%s J K$^{-1}$；R：%s J K$^{-1}$ \quad 2A（全對 2 分，對兩個 1 分）' % (sf(k[0]), sf(k[1], 2), sf(k[2], 2)),
      r'P: %s J K$^{-1}$; Q: %s J K$^{-1}$; R: %s J K$^{-1}$ \quad 2A (all correct 2 marks, two correct 1 mark)' % (sf(k[0]), sf(k[1], 2), sf(k[2], 2)), '2A'),
    P(1, 2, r'哪一個樣本的分子最多？解釋你的答案。', r'Which sample contains the most molecules? Explain your answer.',
      r'R，因為 $\dfrac{pV}{T}=nR$，$\dfrac{pV}{T}$ 最大的樣本摩爾數最多 \quad 1',
      r'R, because $\dfrac{pV}{T}=nR$; the sample with the largest $\dfrac{pV}{T}$ has the most moles \quad 1', '1'),
    P(2, 3, r'求樣本 R 的分子數。', r'Find the number of molecules in sample R.',
      r'$n=\dfrac{1.0}{8.31}=%s$ mol \quad 1M\\$N=%s$ \quad 1A' % (sf(k[2] / R), sci(NR)),
      r'$n=\dfrac{1.0}{8.31}=%s$ mol \quad 1M\\$N=%s$ \quad 1A' % (sf(k[2] / R), sci(NR)), '1M+1A')],
   fig_zh=table([('樣本', ['P', 'Q', 'R']), ('$p$ / Pa', [r'$1.0\times10^{5}$', r'$2.0\times10^{5}$', r'$0.50\times10^{5}$']),
                 ('$V$ / m$^3$', [r'$2.0\times10^{-3}$', r'$1.5\times10^{-3}$', r'$5.0\times10^{-3}$']), ('$T$ / K', ['300', '400', '250'])], hw=1.8, cw=2.0),
   fig_en=table([('sample', ['P', 'Q', 'R']), ('$p$ / Pa', [r'$1.0\times10^{5}$', r'$2.0\times10^{5}$', r'$0.50\times10^{5}$']),
                 ('$V$ / m$^3$', [r'$2.0\times10^{-3}$', r'$1.5\times10^{-3}$', r'$5.0\times10^{-3}$']), ('$T$ / K', ['300', '400', '250'])], hw=1.8, cw=2.0))

p, V, Tk, M = 1.0e5, 60e-6, 293, 0.029
n = p * V / (R * Tk)
sq(1, r'一支注射器的出口已封住，內有 60 cm$^3$ 空氣，壓強為 $1.0\times10^{5}$ Pa，溫度為 20 %s，如圖所示。空氣的平均摩爾質量為 0.029 kg mol$^{-1}$。%s' % (C, KZ),
   r'A syringe with its nozzle sealed contains 60 cm$^3$ of air at a pressure of $1.0\times10^{5}$ Pa and a temperature of 20 %s, as shown. The average molar mass of air is 0.029 kg mol$^{-1}$.%s' % (C, KE),
   [P(2, 3, r'求注射器內空氣的摩爾數。', r'Find the number of moles of air in the syringe.',
      r'$n=\dfrac{(1.0\times10^{5})(60\times10^{-6})}{8.31(293)}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(n),
      r'$n=\dfrac{(1.0\times10^{5})(60\times10^{-6})}{8.31(293)}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(n), '1M+1A'),
    P(1, 2, r'求注射器內空氣分子的數目。', r'Find the number of air molecules in the syringe.',
      r'$N=%s$ \quad 1A' % sci(n * NA), r'$N=%s$ \quad 1A' % sci(n * NA), '1A'),
    P(1, 2, r'求注射器內空氣的質量。', r'Find the mass of air in the syringe.',
      r'$%s\times0.029=%s$ kg \quad 1A' % (sci(n), sci(n * M)), r'$%s\times0.029=%s$ kg \quad 1A' % (sci(n), sci(n * M)), '1A'),
    P(1, 2, r'把柱塞慢慢推入，直至空氣體積為 20 cm$^3$，溫度不變。求空氣的壓強。',
      r'The plunger is pushed in slowly until the volume of air is 20 cm$^3$, the temperature being unchanged. Find the pressure of the air.',
      r'$p=\dfrac{(1.0\times10^{5})(60)}{20}=3.0\times10^{5}$ Pa \quad 1A', r'$p=\dfrac{(1.0\times10^{5})(60)}{20}=3.0\times10^{5}$ Pa \quad 1A', '1A')],
   **figs(syringe_fig, '60 cm$^3$'))

# ---- 中 ----
Vb, p, M = 2500, 1.0e5, 0.029
r_out = p * M / (R * 283)
r_in = p * M / (R * 363)
load = (r_out - r_in) * Vb
sq(2, r'一個熱氣球的氣囊容積為 2500 m$^3$，底部有開口，所以氣囊內外空氣的壓強都是 $1.0\times10^{5}$ Pa。外面空氣的溫度為 10 %s，氣囊內空氣被加熱至 90 %s。空氣的平均摩爾質量為 0.029 kg mol$^{-1}$。%s' % (C, C, RZ),
   r'The envelope of a hot-air balloon has a volume of 2500 m$^3$ and is open at the bottom, so the air inside and outside is at $1.0\times10^{5}$ Pa. The outside air is at 10 %s and the air inside the envelope is heated to 90 %s. The average molar mass of air is 0.029 kg mol$^{-1}$.%s' % (C, C, RE),
   [P(2, 3, r'證明空氣的密度 $\rho=\dfrac{pM}{RT}$，並求外面空氣的密度。', r'Show that the density of air is $\rho=\dfrac{pM}{RT}$, and find the density of the outside air.',
      r'$\rho=\dfrac{nM}{V}$，$\dfrac{n}{V}=\dfrac{p}{RT}$，所以 $\rho=\dfrac{pM}{RT}$ \quad 1\\$\rho=\dfrac{(1.0\times10^{5})(0.029)}{8.31(283)}=%s$ kg m$^{-3}$ \quad 1A' % sf(r_out),
      r'$\rho=\dfrac{nM}{V}$ and $\dfrac{n}{V}=\dfrac{p}{RT}$, so $\rho=\dfrac{pM}{RT}$ \quad 1\\$\rho=\dfrac{(1.0\times10^{5})(0.029)}{8.31(283)}=%s$ kg m$^{-3}$ \quad 1A' % sf(r_out), '1+1A'),
    P(1, 2, r'求氣囊內空氣的密度。', r'Find the density of the air inside the envelope.',
      r'$\dfrac{(1.0\times10^{5})(0.029)}{8.31(363)}=%s$ kg m$^{-3}$ \quad 1A' % sf(r_in), r'$\dfrac{(1.0\times10^{5})(0.029)}{8.31(363)}=%s$ kg m$^{-3}$ \quad 1A' % sf(r_in), '1A'),
    P(2, 3, r'氣囊排開的外面空氣質量比氣囊內空氣質量多出多少？這是熱氣球（氣囊、吊籃及乘客）所能承托的最大質量。',
      r'By how much does the mass of outside air displaced by the envelope exceed the mass of air inside it? This is the maximum mass (envelope, basket and passengers) the balloon can support.',
      r'$(\rho_\text{外}-\rho_\text{內})V=(%s-%s)(2500)$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(r_out), sf(r_in), sf(load, 2)),
      r'$(\rho_\text{out}-\rho_\text{in})V=(%s-%s)(2500)$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(r_out), sf(r_in), sf(load, 2)), '1M+1A')])

V, Tk, M = 0.020, 400, 0.032
pP = 150e3
n = pP * V / (R * Tk)
cO = crms(Tk, M)
sq(2, r'一個容積 0.020 m$^3$ 的剛性密封容器載有氧氣（摩爾質量 0.032 kg mol$^{-1}$）。線圖顯示氧氣的壓強 $p$ 怎樣隨絕對溫度 $T$ 改變，線上的點 P 為 (400 K, 150 kPa)。%s' % RZ,
   r'A rigid sealed container of volume 0.020 m$^3$ holds oxygen (molar mass 0.032 kg mol$^{-1}$). The graph shows how the pressure $p$ of the oxygen varies with the absolute temperature $T$; point P on the line is (400 K, 150 kPa).%s' % RE,
   [P(1, 2, r'解釋為何線圖是一條通過原點的直線。', r'Explain why the graph is a straight line through the origin.',
      r'$p=\dfrac{nR}{V}T$，$n$、$V$ 不變，所以 $p\propto T$ \quad 1', r'$p=\dfrac{nR}{V}T$ with $n$ and $V$ constant, so $p\propto T$ \quad 1', '1'),
    P(2, 3, r'利用點 P 求容器內氧氣的摩爾數。', r'Use point P to find the number of moles of oxygen in the container.',
      r'$n=\dfrac{pV}{RT}=\dfrac{(150\times10^{3})(0.020)}{8.31(400)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n),
      r'$n=\dfrac{pV}{RT}=\dfrac{(150\times10^{3})(0.020)}{8.31(400)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n), '1M+1A'),
    P(1, 2, r'求容器內氧氣的質量。', r'Find the mass of oxygen in the container.',
      r'$%s\times0.032=%s$ kg \quad 1A' % (sf(n), sf(n * M)), r'$%s\times0.032=%s$ kg \quad 1A' % (sf(n), sf(n * M)), '1A'),
    P(2, 3, r'求在 400 K 時氧分子的方均根速率。', r'Find the r.m.s. speed of the oxygen molecules at 400 K.',
      r'$\sqrt{\dfrac{3RT}{M}}=\sqrt{\dfrac{3(8.31)(400)}{0.032}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(cO),
      r'$\sqrt{\dfrac{3RT}{M}}=\sqrt{\dfrac{3(8.31)(400)}{0.032}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(cO), '1M+1A')],
   fig=graph((0, 500, 50), (0, 200, 20), '$T$ / K', '$p$ / kPa',
             lambda X, Y: line(X, Y, 0, 0, 500, 187.5) + dot(X, Y, 400, 150, 'P'), s=0.5, xt=2, yt=2))

nX = 150e3 * 4.0e-3 / (R * 300)
sq(2, r'容器 X（容積 4.0 L）載有壓強 150 kPa、溫度 300 K 的氮氣，容器 Y（容積 2.0 L）是真空的。兩者以一條附活栓的短管相連，如圖所示。（短管的容積可略去不計）%s' % RZ,
   r'Container X (volume 4.0 L) holds nitrogen at 150 kPa and 300 K, and container Y (volume 2.0 L) is evacuated. They are joined by a short tube with a tap, as shown. (The volume of the tube is negligible.)%s' % RE,
   [P(2, 3, r'求 X 內氮氣的摩爾數。', r'Find the number of moles of nitrogen in X.',
      r'$n=\dfrac{(150\times10^{3})(4.0\times10^{-3})}{8.31(300)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(nX),
      r'$n=\dfrac{(150\times10^{3})(4.0\times10^{-3})}{8.31(300)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(nX), '1M+1A'),
    P(1, 2, r'打開活栓，溫度保持在 300 K。求最後的壓強。', r'The tap is opened and the temperature stays at 300 K. Find the final pressure.',
      r'$p=\dfrac{150(4.0)}{6.0}=100$ kPa \quad 1A', r'$p=\dfrac{150(4.0)}{6.0}=100$ kPa \quad 1A', '1A'),
    P(2, 3, r'之後把整個裝置加熱至 360 K。求氮氣的壓強。', r'The whole apparatus is then heated to 360 K. Find the pressure of the nitrogen.',
      r'$p\propto T$（體積不變） \quad 1M\\$p=100\times\dfrac{360}{300}=120$ kPa \quad 1A', r'$p\propto T$ (constant volume) \quad 1M\\$p=100\times\dfrac{360}{300}=120$ kPa \quad 1A', '1M+1A'),
    P(1, 2, r'在 360 K 時，Y 內有多少摩爾氮氣？', r'At 360 K, how many moles of nitrogen are in Y?',
      r'兩者溫度及壓強相同，$n\propto V$：$%s\times\dfrac{2.0}{6.0}=%s$ mol \quad 1A' % (sf(nX), sf(nX / 3)),
      r'Same temperature and pressure, $n\propto V$: $%s\times\dfrac{2.0}{6.0}=%s$ mol \quad 1A' % (sf(nX), sf(nX / 3)), '1A')],
   **{'fig_zh': two_flasks('zh', '4.0 L\\\\150 kPa\\\\300 K', '2.0 L\\\\真空'),
    'fig_en': two_flasks('en', '4.0 L\\\\150 kPa\\\\300 K', '2.0 L\\\\vacuum')})

Vf, p, Tk = 500e-6, 1.01e5, 300
n = p * Vf / (R * Tk)
mg = n * 0.040
m0 = 152.340
m1 = round(m0 + mg * 1000, 3)
mgas = (m1 - m0) / 1000
Mx = mgas / n
sq(2, r'一名學生用以下方法量度某氣體的摩爾質量：先把一個附活栓的燒瓶抽真空並量度質量，再充入該氣體並量度質量。結果記錄在表中。%s' % RZ,
   r'A student measures the molar mass of a gas as follows: a flask fitted with a tap is evacuated and weighed, then filled with the gas and weighed again. The results are recorded in the table.%s' % RE,
   [P(1, 2, r'求瓶內氣體的質量。', r'Find the mass of the gas in the flask.',
      r'$%.3f-%.3f=%s$ g \quad 1A' % (m1, m0, sf(mgas * 1000)), r'$%.3f-%.3f=%s$ g \quad 1A' % (m1, m0, sf(mgas * 1000)), '1A'),
    P(2, 3, r'求瓶內氣體的摩爾數。', r'Find the number of moles of gas in the flask.',
      r'$n=\dfrac{(1.01\times10^{5})(500\times10^{-6})}{8.31(300)}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(n),
      r'$n=\dfrac{(1.01\times10^{5})(500\times10^{-6})}{8.31(300)}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(n), '1M+1A'),
    P(2, 3, r'求氣體的摩爾質量，並判斷氣體是氮（28 g mol$^{-1}$）、氬（40 g mol$^{-1}$）還是二氧化碳（44 g mol$^{-1}$）。',
      r'Find the molar mass of the gas, and decide whether it is nitrogen (28 g mol$^{-1}$), argon (40 g mol$^{-1}$) or carbon dioxide (44 g mol$^{-1}$).',
      r'$M=\dfrac{%s}{%s}=%s$ g mol$^{-1}$ \quad 1A\\是氬 \quad 1A' % (sf(mgas * 1000), sci(n), sf(Mx * 1000)),
      r'$M=\dfrac{%s}{%s}=%s$ g mol$^{-1}$ \quad 1A\\It is argon \quad 1A' % (sf(mgas * 1000), sci(n), sf(Mx * 1000)), '1A+1A')],
   fig_zh=table([('抽真空後燒瓶的質量', ['%.3f g' % m0]), ('充氣後燒瓶的質量', ['%.3f g' % m1]), ('燒瓶的容積', ['500 cm$^3$']),
                 ('瓶內氣體的壓強', [r'$1.01\times10^{5}$ Pa']), ('瓶內氣體的溫度', ['27 %s' % C])], hw=4.2, cw=2.6),
   fig_en=table([('mass of evacuated flask', ['%.3f g' % m0]), ('mass of flask filled with gas', ['%.3f g' % m1]), ('volume of flask', ['500 cm$^3$']),
                 ('pressure of gas', [r'$1.01\times10^{5}$ Pa']), ('temperature of gas', ['27 %s' % C])], hw=5.0, cw=2.6))

nc = 2.0e7 * 0.012 / (R * 300)
rate = 3.0e5 * 0.015 / (R * 290)
usable = nc * (1 - 5.0e6 / 2.0e7)
tmin = usable / rate
sq(2, r'一個潛水員的氣瓶容積為 12 L，最初瓶內空氣的壓強為 $2.0\times10^{7}$ Pa，溫度為 27 %s。在某深度，潛水員每分鐘吸入 15 L 壓強 $3.0\times10^{5}$ Pa、溫度 17 %s 的空氣。%s（1 L $=10^{-3}$ m$^3$）' % (C, C, RZ),
   r'A diver’s cylinder has a volume of 12 L. Initially the air inside is at $2.0\times10^{7}$ Pa and 27 %s. At a certain depth, the diver breathes in 15 L of air per minute at $3.0\times10^{5}$ Pa and 17 %s.%s (1 L $=10^{-3}$ m$^3$)' % (C, C, RE),
   [P(2, 3, r'求氣瓶內最初空氣的摩爾數。', r'Find the initial number of moles of air in the cylinder.',
      r'$n=\dfrac{(2.0\times10^{7})(0.012)}{8.31(300)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(nc),
      r'$n=\dfrac{(2.0\times10^{7})(0.012)}{8.31(300)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(nc), '1M+1A'),
    P(2, 3, r'求潛水員每分鐘吸入空氣的摩爾數。', r'Find the number of moles of air the diver breathes in per minute.',
      r'$\dfrac{(3.0\times10^{5})(0.015)}{8.31(290)}$ \quad 1M\\$=%s$ mol min$^{-1}$ \quad 1A' % sf(rate),
      r'$\dfrac{(3.0\times10^{5})(0.015)}{8.31(290)}$ \quad 1M\\$=%s$ mol min$^{-1}$ \quad 1A' % sf(rate), '1M+1A'),
    P(2, 3, r'為安全起見，當瓶內壓強降至 $5.0\times10^{6}$ Pa（溫度仍為 27 %s）時潛水員須返回水面。潛水員可在該深度停留多久？' % C,
      r'For safety, the diver must return to the surface when the pressure in the cylinder falls to $5.0\times10^{6}$ Pa (the temperature still being 27 %s). How long can the diver stay at that depth?' % C,
      r'可用的摩爾數 $=%s\times\left(1-\dfrac{5.0\times10^{6}}{2.0\times10^{7}}\right)=%s$ mol \quad 1M\\時間 $=\dfrac{%s}{%s}=%s$ min \quad 1A' % (sf(nc), sf(usable), sf(usable), sf(rate), sf(tmin)),
      r'Usable moles $=%s\times\left(1-\dfrac{5.0\times10^{6}}{2.0\times10^{7}}\right)=%s$ mol \quad 1M\\Time $=\dfrac{%s}{%s}=%s$ min \quad 1A' % (sf(nc), sf(usable), sf(usable), sf(rate), sf(tmin)), '1M+1A')])

# ---- 難 ----
V, M = 0.040, 0.032
n1 = 1.2e7 * V / (R * 300)
n2 = 8.0e6 * V / (R * 280)
lost = (n1 - n2) * M
sq(3, r'一個容積 0.040 m$^3$ 的氧氣瓶最初的壓強為 $1.2\times10^{7}$ Pa，溫度為 27 %s。氣瓶的氣閥輕微漏氣。一星期後，瓶內壓強為 $8.0\times10^{6}$ Pa，溫度為 7 %s。氧的摩爾質量為 0.032 kg mol$^{-1}$。%s' % (C, C, RZ),
   r'An oxygen cylinder of volume 0.040 m$^3$ initially has a pressure of $1.2\times10^{7}$ Pa and a temperature of 27 %s. The valve leaks slightly. After a week, the pressure in the cylinder is $8.0\times10^{6}$ Pa and the temperature is 7 %s. The molar mass of oxygen is 0.032 kg mol$^{-1}$.%s' % (C, C, RE),
   [P(1, 2, r'求最初瓶內氧氣的摩爾數。', r'Find the initial number of moles of oxygen in the cylinder.',
      r'$n_1=\dfrac{(1.2\times10^{7})(0.040)}{8.31(300)}=%s$ mol \quad 1A' % sf(n1), r'$n_1=\dfrac{(1.2\times10^{7})(0.040)}{8.31(300)}=%s$ mol \quad 1A' % sf(n1), '1A'),
    P(2, 3, r'求一星期後瓶內氧氣的摩爾數。', r'Find the number of moles of oxygen in the cylinder after a week.',
      r'$n_2=\dfrac{(8.0\times10^{6})(0.040)}{8.31(280)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n2),
      r'$n_2=\dfrac{(8.0\times10^{6})(0.040)}{8.31(280)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n2), '1M+1A'),
    P(1, 2, r'求漏走了的氧氣質量。', r'Find the mass of oxygen that has leaked out.',
      r'$(%s-%s)(0.032)=%s$ kg \quad 1A' % (sf(n1), sf(n2), sf(lost)), r'$(%s-%s)(0.032)=%s$ kg \quad 1A' % (sf(n1), sf(n2), sf(lost)), '1A'),
    P(2, 3, r'一名學生說：「瓶內氧氣減少了，所以氧分子的方均根速率也減少了。」評論這句話，並求一星期後與最初氧分子方均根速率之比。',
      r'A student says, "There is less oxygen in the cylinder, so the r.m.s. speed of the oxygen molecules has also decreased." Comment on this statement, and find the ratio of the r.m.s. speed after a week to the initial r.m.s. speed.',
      r'方均根速率只取決於溫度（及分子質量），與分子數目無關；速率減少是因為溫度下降 \quad 1\\比例 $=\sqrt{\dfrac{280}{300}}=%s$ \quad 1A' % sf(math.sqrt(280 / 300)),
      r'The r.m.s. speed depends only on the temperature (and molecular mass), not on the number of molecules; it decreases because the temperature falls \quad 1\\Ratio $=\sqrt{\dfrac{280}{300}}=%s$ \quad 1A' % sf(math.sqrt(280 / 300)), '1+1A')])

V0, p0 = 500e-6, 1.0e5
nt = 2 * p0 * V0 / (R * 273)
pf = 2 * p0 / (1 + 273 / 373)
nB = pf * V0 / (R * 373)
sq(3, r'兩個容積都是 500 cm$^3$ 的玻璃泡 A 和 B 以幼管相連，內有空氣。最初兩泡都在 0 %s，壓強為 $1.0\times10^{5}$ Pa。之後 A 浸在 0 %s 的冰水中，B 浸在 100 %s 的沸水中，如圖所示。幼管的容積及玻璃的膨脹可略去不計。%s' % (C, C, C, RZ),
   r'Two glass bulbs A and B, each of volume 500 cm$^3$, are joined by a narrow tube and contain air. Initially both are at 0 %s and $1.0\times10^{5}$ Pa. A is then placed in ice water at 0 %s and B in boiling water at 100 %s, as shown. Neglect the volume of the tube and the expansion of the glass.%s' % (C, C, C, RE),
   [P(2, 3, r'求兩泡內空氣的總摩爾數。', r'Find the total number of moles of air in the two bulbs.',
      r'$n=\dfrac{(1.0\times10^{5})(2\times500\times10^{-6})}{8.31(273)}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(nt),
      r'$n=\dfrac{(1.0\times10^{5})(2\times500\times10^{-6})}{8.31(273)}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(nt), '1M+1A'),
    P(3, 4, r'求最後兩泡內空氣的壓強。', r'Find the final pressure of the air in the bulbs.',
      r'兩泡壓強相同，總摩爾數不變 \quad 1M\\$\dfrac{pV}{R(273)}+\dfrac{pV}{R(373)}=%s$ \quad 1M\\$p=%s$ Pa \quad 1A' % (sci(nt), sci(pf)),
      r'The pressures are equal and the total number of moles is unchanged \quad 1M\\$\dfrac{pV}{R(273)}+\dfrac{pV}{R(373)}=%s$ \quad 1M\\$p=%s$ Pa \quad 1A' % (sci(nt), sci(pf)), '1M+1M+1A'),
    P(1, 2, r'最後 B 內有多少摩爾空氣？', r'Finally, how many moles of air are in B?',
      r'$n_B=\dfrac{(%s)(500\times10^{-6})}{8.31(373)}=%s$ mol \quad 1A' % (sci(pf), sci(nB)),
      r'$n_B=\dfrac{(%s)(500\times10^{-6})}{8.31(373)}=%s$ mol \quad 1A' % (sci(pf), sci(nB)), '1A')],
   **figs(two_baths, '0 %s' % C, '100 %s' % C))


# =====================================================================
# kinetic：S（13 題）
# =====================================================================
T = 'kinetic'

c = crms(300, 0.020)
s(1, 2, 3, r'氖的摩爾質量為 0.020 kg mol$^{-1}$。求在 300 K 時氖原子的方均根速率。%s' % RZ,
  r'The molar mass of neon is 0.020 kg mol$^{-1}$. Find the r.m.s. speed of neon atoms at 300 K.%s' % RE,
  r'$\sqrt{\overline{c^2}}=\sqrt{\dfrac{3(8.31)(300)}{0.020}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(c),
  r'$\sqrt{\overline{c^2}}=\sqrt{\dfrac{3(8.31)(300)}{0.020}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(c))

s(1, 2, 3, r'南極某處的氣溫為 $-40$ %s。求該處空氣分子的平均動能。%s' % (C, KZ),
  r'The air temperature at a place in Antarctica is $-40$ %s. Find the average kinetic energy of the air molecules there.%s' % (C, KE),
  r'$T=-40+273=233$ K \quad 1M\\$E_\mathrm{K}=\dfrac{3(8.31)(233)}{2(6.02\times10^{23})}=%s$ J \quad 1A' % sci(ek(233)),
  r'$T=-40+273=233$ K \quad 1M\\$E_\mathrm{K}=\dfrac{3(8.31)(233)}{2(6.02\times10^{23})}=%s$ J \quad 1A' % sci(ek(233)))

c = math.sqrt(3 * 8.0e4 / 0.95)
s(1, 2, 3, r'在高空某處，空氣的壓強為 $8.0\times10^{4}$ Pa，密度為 0.95 kg m$^{-3}$。求空氣分子的方均根速率。',
  r'At a certain altitude, the air pressure is $8.0\times10^{4}$ Pa and the air density is 0.95 kg m$^{-3}$. Find the r.m.s. speed of the air molecules.',
  r'$p=\dfrac{1}{3}\rho\overline{c^2}$：$\sqrt{\overline{c^2}}=\sqrt{\dfrac{3(8.0\times10^{4})}{0.95}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(c),
  r'$p=\dfrac{1}{3}\rho\overline{c^2}$: $\sqrt{\overline{c^2}}=\sqrt{\dfrac{3(8.0\times10^{4})}{0.95}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(c))

vs = [200, 400, 600, 800]
c = math.sqrt(sum(x * x for x in vs) / 4)
s(1, 2, 3, r'四個氣體分子的速率分別為 200 m s$^{-1}$、400 m s$^{-1}$、600 m s$^{-1}$ 及 800 m s$^{-1}$。求它們的方均根速率，並與它們的平均速率比較。',
  r'Four gas molecules have speeds of 200 m s$^{-1}$, 400 m s$^{-1}$, 600 m s$^{-1}$ and 800 m s$^{-1}$. Find their r.m.s. speed and compare it with their mean speed.',
  r'$\sqrt{\dfrac{200^2+400^2+600^2+800^2}{4}}=%s$ m s$^{-1}$ \quad 1A\\平均速率 500 m s$^{-1}$，方均根速率較大 \quad 1A' % sf(c),
  r'$\sqrt{\dfrac{200^2+400^2+600^2+800^2}{4}}=%s$ m s$^{-1}$ \quad 1A\\The mean speed is 500 m s$^{-1}$, so the r.m.s. speed is larger \quad 1A' % sf(c))

Tk = 0.028 * 1000 ** 2 / (3 * R)
s(2, 2, 3, r'氮的摩爾質量為 0.028 kg mol$^{-1}$。在甚麼溫度時，氮分子的方均根速率為 1000 m s$^{-1}$？%s' % RZ,
  r'The molar mass of nitrogen is 0.028 kg mol$^{-1}$. At what temperature is the r.m.s. speed of nitrogen molecules 1000 m s$^{-1}$?%s' % RE,
  r'$T=\dfrac{M\overline{c^2}}{3R}=\dfrac{(0.028)(1000^2)}{3(8.31)}$ \quad 1M\\$=%s$ K \quad 1A' % sf(Tk),
  r'$T=\dfrac{M\overline{c^2}}{3R}=\dfrac{(0.028)(1000^2)}{3(8.31)}$ \quad 1M\\$=%s$ K \quad 1A' % sf(Tk))

Tk = 293 * (500 / 428) ** 2
s(2, 2, 3, r'在 20 %s 時，氬原子的方均根速率為 428 m s$^{-1}$。氬氣須加熱至多少 %s，氬原子的方均根速率才會達到 500 m s$^{-1}$？' % (C, C),
  r'At 20 %s, the r.m.s. speed of argon atoms is 428 m s$^{-1}$. To what temperature in %s must the argon be heated for the r.m.s. speed to reach 500 m s$^{-1}$?' % (C, C),
  r'$T\propto\overline{c^2}$：$T=293\times\left(\dfrac{500}{428}\right)^2=%s$ K \quad 1M\\$=%s$ %s \quad 1A' % (sf(Tk), sf(Tk - 273), C),
  r'$T\propto\overline{c^2}$: $T=293\times\left(\dfrac{500}{428}\right)^2=%s$ K \quad 1M\\$=%s$ %s \quad 1A' % (sf(Tk), sf(Tk - 273), C))

Et = 1.5 * 3.0 * R * 400
s(2, 2, 3, r'求 3.0 mol 理想氣體在 400 K 時所有分子的總動能。%s' % RZ,
  r'Find the total kinetic energy of all the molecules of 3.0 mol of an ideal gas at 400 K.%s' % RE,
  r'總動能 $=\dfrac{3}{2}nRT$ \quad 1M\\$=\dfrac{3}{2}(3.0)(8.31)(400)=%s$ J \quad 1A' % sci(Et),
  r'Total KE $=\dfrac{3}{2}nRT$ \quad 1M\\$=\dfrac{3}{2}(3.0)(8.31)(400)=%s$ J \quad 1A' % sci(Et))

N, m, V, c = 5.0e22, 3.32e-26, 1.0e-3, 600
p = N * m * c ** 2 / (3 * V)
s(2, 2, 3, r'一個容積 $1.0\times10^{-3}$ m$^3$ 的容器內有 $5.0\times10^{22}$ 個氖原子，每個原子的質量為 $3.32\times10^{-26}$ kg，方均根速率為 600 m s$^{-1}$。求氣體的壓強。',
  r'A container of volume $1.0\times10^{-3}$ m$^3$ holds $5.0\times10^{22}$ neon atoms, each of mass $3.32\times10^{-26}$ kg, with an r.m.s. speed of 600 m s$^{-1}$. Find the pressure of the gas.',
  r'$p=\dfrac{Nm\overline{c^2}}{3V}=\dfrac{(5.0\times10^{22})(3.32\times10^{-26})(600^2)}{3(1.0\times10^{-3})}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p),
  r'$p=\dfrac{Nm\overline{c^2}}{3V}=\dfrac{(5.0\times10^{22})(3.32\times10^{-26})(600^2)}{3(1.0\times10^{-3})}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p))

rho = 3 * 1.0e5 / 1840 ** 2
s(2, 2, 3, r'在某溫度下，氫分子的方均根速率為 1840 m s$^{-1}$，氫氣的壓強為 $1.0\times10^{5}$ Pa。求氫氣的密度。',
  r'At a certain temperature, the r.m.s. speed of hydrogen molecules is 1840 m s$^{-1}$ and the pressure of the hydrogen is $1.0\times10^{5}$ Pa. Find the density of the hydrogen.',
  r'$\rho=\dfrac{3p}{\overline{c^2}}=\dfrac{3(1.0\times10^{5})}{1840^2}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % sf(rho),
  r'$\rho=\dfrac{3p}{\overline{c^2}}=\dfrac{3(1.0\times10^{5})}{1840^2}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % sf(rho))

r_ = math.sqrt(0.352 / 0.349)
s(2, 2, 3, r'在提煉鈾的過程中，兩種六氟化鈾氣體分子的摩爾質量分別為 0.349 kg mol$^{-1}$ 及 0.352 kg mol$^{-1}$。在同一溫度下，較輕分子的方均根速率比較重分子的大百分之幾？',
  r'In uranium enrichment, two kinds of uranium hexafluoride gas molecules have molar masses of 0.349 kg mol$^{-1}$ and 0.352 kg mol$^{-1}$. At the same temperature, by what percentage is the r.m.s. speed of the lighter molecules greater than that of the heavier ones?',
  r'$\dfrac{c_1}{c_2}=\sqrt{\dfrac{0.352}{0.349}}=%s$ \quad 1M\\大約 $%s\%%$ \quad 1A' % ('%.5f' % r_, sf((r_ - 1) * 100)),
  r'$\dfrac{c_1}{c_2}=\sqrt{\dfrac{0.352}{0.349}}=%s$ \quad 1M\\About $%s\%%$ \quad 1A' % ('%.5f' % r_, sf((r_ - 1) * 100)))

E = 7.5e-21
Tk = 2 * NA * E / (3 * R)
c = crms(Tk, 0.032)
s(3, 3, 4, r'某氧氣樣本分子的平均動能為 $7.5\times10^{-21}$ J。求氧氣的溫度及氧分子的方均根速率。（氧的摩爾質量為 0.032 kg mol$^{-1}$）%s' % KZ,
  r'The average kinetic energy of the molecules of a sample of oxygen is $7.5\times10^{-21}$ J. Find the temperature of the oxygen and the r.m.s. speed of the oxygen molecules. (Molar mass of oxygen $=0.032$ kg mol$^{-1}$)%s' % KE,
  r'$T=\dfrac{2N_\mathrm{A}E_\mathrm{K}}{3R}=\dfrac{2(6.02\times10^{23})(7.5\times10^{-21})}{3(8.31)}=%s$ K \quad 1M+1A\\$\sqrt{\overline{c^2}}=\sqrt{\dfrac{3(8.31)(%s)}{0.032}}=%s$ m s$^{-1}$ \quad 1A' % (sf(Tk), sf(Tk), sf(c)),
  r'$T=\dfrac{2N_\mathrm{A}E_\mathrm{K}}{3R}=\dfrac{2(6.02\times10^{23})(7.5\times10^{-21})}{3(8.31)}=%s$ K \quad 1M+1A\\$\sqrt{\overline{c^2}}=\sqrt{\dfrac{3(8.31)(%s)}{0.032}}=%s$ m s$^{-1}$ \quad 1A' % (sf(Tk), sf(Tk), sf(c)))

Tk = 300 * 1.2 ** 2
s(3, 3, 4, r'一定質量的理想氣體最初溫度為 27 %s。把氣體加熱，使分子的方均根速率增加 20\%%。求氣體最後的溫度，以 %s 表示。' % (C, C),
  r'A fixed mass of an ideal gas is initially at 27 %s. The gas is heated so that the r.m.s. speed of its molecules increases by 20\%%. Find the final temperature of the gas in %s.' % (C, C),
  r'$T\propto\overline{c^2}$ \quad 1M\\$T=300\times1.20^2=%s$ K \quad 1M\\$=%s$ %s \quad 1A' % (sf(Tk), sf(Tk - 273), C),
  r'$T\propto\overline{c^2}$ \quad 1M\\$T=300\times1.20^2=%s$ K \quad 1M\\$=%s$ %s \quad 1A' % (sf(Tk), sf(Tk - 273), C))

Et, Tk, mg = 1870, 300, 2.0
n = 2 * Et / (3 * R * Tk)
Mx = mg / n
s(3, 3, 4, r'2.0 g 某未知單原子氣體在 300 K 時，所有原子的總動能為 1870 J。求氣體的摩爾質量，並指出它可能是甚麼氣體。%s' % RZ,
  r'At 300 K, the total kinetic energy of all the atoms in 2.0 g of an unknown monatomic gas is 1870 J. Find the molar mass of the gas and suggest what the gas may be.%s' % RE,
  r'$\dfrac{3}{2}nRT=1870$，$n=\dfrac{2(1870)}{3(8.31)(300)}=%s$ mol \quad 1M\\$M=\dfrac{2.0}{%s}=%s$ g mol$^{-1}$ \quad 1A\\是氦 \quad 1A' % (sf(n), sf(n), sf(Mx)),
  r'$\dfrac{3}{2}nRT=1870$, $n=\dfrac{2(1870)}{3(8.31)(300)}=%s$ mol \quad 1M\\$M=\dfrac{2.0}{%s}=%s$ g mol$^{-1}$ \quad 1A\\It is helium \quad 1A' % (sf(n), sf(n), sf(Mx)))


# =====================================================================
# ideal：S（7 題）
# =====================================================================
T = 'ideal'

n = 150e3 * 3.0e-3 / (R * 298)
s(1, 2, 3, r'一個 3.0 L 的密封膠瓶內空氣的壓強為 150 kPa，溫度為 25 %s。求瓶內空氣的摩爾數。%s' % (C, RZ),
  r'A sealed 3.0 L plastic bottle contains air at 150 kPa and 25 %s. Find the number of moles of air in the bottle.%s' % (C, RE),
  r'$n=\dfrac{(150\times10^{3})(3.0\times10^{-3})}{8.31(298)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n),
  r'$n=\dfrac{(150\times10^{3})(3.0\times10^{-3})}{8.31(298)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n))

N = 4.2 / 28 * NA
s(1, 2, 3, r'氮的摩爾質量為 28 g mol$^{-1}$。求 4.2 g 氮氣所含的氮分子數目。（$N_\mathrm{A}=6.02\times10^{23}$ mol$^{-1}$）',
  r'The molar mass of nitrogen is 28 g mol$^{-1}$. Find the number of nitrogen molecules in 4.2 g of nitrogen. ($N_\mathrm{A}=6.02\times10^{23}$ mol$^{-1}$)',
  r'$n=\dfrac{4.2}{28}=0.15$ mol \quad 1M\\$N=0.15\times6.02\times10^{23}=%s$ \quad 1A' % sci(N),
  r'$n=\dfrac{4.2}{28}=0.15$ mol \quad 1M\\$N=0.15\times6.02\times10^{23}=%s$ \quad 1A' % sci(N))

rho = 2.5e5 * 0.040 / (R * 300)
s(2, 2, 3, r'氬的摩爾質量為 0.040 kg mol$^{-1}$。求在 $2.5\times10^{5}$ Pa 及 300 K 下氬氣的密度。%s' % RZ,
  r'The molar mass of argon is 0.040 kg mol$^{-1}$. Find the density of argon at $2.5\times10^{5}$ Pa and 300 K.%s' % RE,
  r'$\rho=\dfrac{pM}{RT}=\dfrac{(2.5\times10^{5})(0.040)}{8.31(300)}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % sf(rho),
  r'$\rho=\dfrac{pM}{RT}=\dfrac{(2.5\times10^{5})(0.040)}{8.31(300)}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % sf(rho))

nx = 1.2e5 * 500e-6 / (R * 290)
Mx = 1.10e-3 / nx
s(2, 2, 3, r'一個 500 cm$^3$ 的燒瓶載有 1.10 g 某種氣體，壓強為 $1.2\times10^{5}$ Pa，溫度為 290 K。求氣體的摩爾質量（以 g mol$^{-1}$ 表示）。%s' % RZ,
  r'A 500 cm$^3$ flask holds 1.10 g of a gas at $1.2\times10^{5}$ Pa and 290 K. Find the molar mass of the gas in g mol$^{-1}$.%s' % RE,
  r'$n=\dfrac{(1.2\times10^{5})(500\times10^{-6})}{8.31(290)}=%s$ mol \quad 1M\\$M=\dfrac{1.10}{%s}=%s$ g mol$^{-1}$ \quad 1A' % (sci(nx), sci(nx), sf(Mx * 1000)),
  r'$n=\dfrac{(1.2\times10^{5})(500\times10^{-6})}{8.31(290)}=%s$ mol \quad 1M\\$M=\dfrac{1.10}{%s}=%s$ g mol$^{-1}$ \quad 1A' % (sci(nx), sci(nx), sf(Mx * 1000)))

Tk = 1.5e5 * 4.0e-3 / (0.20 * R)
s(2, 2, 3, r'0.20 mol 理想氣體載於 4.0 L 的容器內，壓強為 $1.5\times10^{5}$ Pa。求氣體的溫度，以 %s 表示。%s' % (C, RZ),
  r'0.20 mol of an ideal gas is in a 4.0 L container at a pressure of $1.5\times10^{5}$ Pa. Find the temperature of the gas in %s.%s' % (C, RE),
  r'$T=\dfrac{pV}{nR}=\dfrac{(1.5\times10^{5})(4.0\times10^{-3})}{0.20(8.31)}=%s$ K \quad 1M\\$=%s$ %s \quad 1A' % (sf(Tk), sf(Tk - 273, 2), C),
  r'$T=\dfrac{pV}{nR}=\dfrac{(1.5\times10^{5})(4.0\times10^{-3})}{0.20(8.31)}=%s$ K \quad 1M\\$=%s$ %s \quad 1A' % (sf(Tk), sf(Tk - 273, 2), C))

nd = 400 * NA / (R * 310)
s(2, 2, 3, r'一支光管內的氣體壓強為 400 Pa，溫度為 37 %s。求光管內每立方米的氣體分子數目。%s' % (C, KZ),
  r'The gas in a fluorescent tube is at a pressure of 400 Pa and a temperature of 37 %s. Find the number of gas molecules per cubic metre in the tube.%s' % (C, KE),
  r'$\dfrac{N}{V}=\dfrac{pN_\mathrm{A}}{RT}=\dfrac{400(6.02\times10^{23})}{8.31(310)}$ \quad 1M\\$=%s$ m$^{-3}$ \quad 1A' % sci(nd),
  r'$\dfrac{N}{V}=\dfrac{pN_\mathrm{A}}{RT}=\dfrac{400(6.02\times10^{23})}{8.31(310)}$ \quad 1M\\$=%s$ m$^{-3}$ \quad 1A' % sci(nd))

n1 = 1.5e6 * 0.020 / (R * 300)
n2 = 6.0e5 * 0.020 / (R * 290)
dm = (n1 - n2) * 0.032
s(3, 3, 4, r'一個容積 0.020 m$^3$ 的氧氣瓶最初的壓強為 $1.5\times10^{6}$ Pa，溫度為 27 %s。使用一段時間後，瓶內壓強降至 $6.0\times10^{5}$ Pa，溫度為 17 %s。氧的摩爾質量為 0.032 kg mol$^{-1}$。求用去了的氧氣質量。%s' % (C, C, RZ),
  r'An oxygen cylinder of volume 0.020 m$^3$ initially has a pressure of $1.5\times10^{6}$ Pa and a temperature of 27 %s. After some use, the pressure falls to $6.0\times10^{5}$ Pa and the temperature is 17 %s. The molar mass of oxygen is 0.032 kg mol$^{-1}$. Find the mass of oxygen used.%s' % (C, C, RE),
  r'$n_1=\dfrac{(1.5\times10^{6})(0.020)}{8.31(300)}=%s$ mol \quad 1M\\$n_2=\dfrac{(6.0\times10^{5})(0.020)}{8.31(290)}=%s$ mol \quad 1M\\質量 $=(%s-%s)(0.032)=%s$ kg \quad 1A' % (sf(n1), sf(n2), sf(n1), sf(n2), sf(dm)),
  r'$n_1=\dfrac{(1.5\times10^{6})(0.020)}{8.31(300)}=%s$ mol \quad 1M\\$n_2=\dfrac{(6.0\times10^{5})(0.020)}{8.31(290)}=%s$ mol \quad 1M\\Mass $=(%s-%s)(0.032)=%s$ kg \quad 1A' % (sf(n1), sf(n2), sf(n1), sf(n2), sf(dm)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8 and 2 <= len(q['parts']) <= 4, (tot, q['zh'][:30])
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    assert kinds == Counter({('kinetic', 'MC'): 33, ('kinetic', 'SQ'): 20, ('kinetic', 'S'): 13,
                             ('ideal', 'MC'): 17, ('ideal', 'SQ'): 10, ('ideal', 'S'): 7}), kinds
    dd = Counter(q['diff'] for q in Q)
    assert abs(dd[1] - 30) <= 4 and abs(dd[2] - 50) <= 5 and abs(dd[3] - 20) <= 4, dd
    # 數值重算抽查
    assert abs(crms(300, 0.004) - 1367) < 1 and abs(ek(300) - 6.21e-21) < 1e-23


_selfcheck()
