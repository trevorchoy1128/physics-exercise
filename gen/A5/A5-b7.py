# A5 新題 批次 A5-b7：活塞與兩步過程（piston）、理想氣體物態方程（ideal）、以分子運動解釋（explain）
# focus：綜合題及難題（結合多條定律、實驗數據及分子解釋）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401
import math

TOPICS = {'piston': {'zh': '活塞與兩步過程', 'en': 'Pistons and two-step processes'},
          'ideal': {'zh': '理想氣體物態方程', 'en': 'Ideal gas equation'},
          'explain': {'zh': '以分子運動解釋', 'en': 'Molecular explanations'}}
T = 'piston'

R = 8.31
NA = 6.02e23
G = 9.81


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
    ms = '%.*f' % (n - 1, x / 10 ** e)
    if abs(float(ms)) >= 10:
        e += 1
        ms = '%.*f' % (n - 1, x / 10 ** e)
    return r'%s\times10^{%d}' % (ms, e)


def S(x, n=3):
    """$...$ 科學記數"""
    return '$' + sci(x, n) + '$'


C = '\u00b0C'
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'


def dimv(x, y1, y2, lab, side='right'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x, y1, x, y2, side, lab))


def dimh(x1, x2, y, lab, side='below'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x1, y, x2, y, side, lab))


# ---------------- 圖：方格坐標圖（正方形格） ----------------
def graph(xr, yr, xlab, ylab, items='', s=0.5, xt=None, yt=None, xfmt='%g', yfmt='%g', grid=True):
    x0, x1, dx = xr
    y0, y1, dy = yr
    nx, ny = round((x1 - x0) / dx), round((y1 - y0) / dy)
    X = lambda v: (v - x0) / dx * s
    Y = lambda v: (v - y0) / dy * s
    W, H = nx * s, ny * s
    b = PIC
    if grid:
        b += r'\draw[gray!45,line width=0.25pt,step=%.3f] (0,0) grid (%.3f,%.3f);' % (s, W, H)
    ax = X(0) if x0 <= 0 <= x1 else 0
    ay = Y(0) if y0 <= 0 <= y1 else 0
    b += r'\draw[thick,%s] (0,%.3f) -- (%.3f,%.3f) node[right] {%s};' % (AR, ay, W + 0.45, ay, xlab)
    b += r'\draw[thick,%s] (%.3f,0) -- (%.3f,%.3f) node[above] {%s};' % (AR, ax, ax, H + 0.45, ylab)
    xt = xt or 2
    yt = yt or 2
    for i in range(0, nx + 1, xt):
        v = x0 + i * dx
        if abs(v) < 1e-12 and ax == 0 and ay == 0:
            continue
        b += r'\draw (%.3f,%.3f) -- ++(0,-0.08); \node[below,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {%s};' % (
            X(v), ay, X(v), ay - 0.05, (xfmt % v).replace('-', '$-$'))
    for j in range(0, ny + 1, yt):
        v = y0 + j * dy
        if abs(v) < 1e-12 and ay == 0:
            continue
        b += r'\draw (%.3f,%.3f) -- ++(-0.08,0); \node[left,font=\footnotesize,inner sep=1.5pt%s] at (%.3f,%.3f) {%s};' % (
            ax, Y(v), ',fill=white' if ax != 0 else '', ax - 0.05, Y(v), yfmt % v)
    if ax == 0 and ay == 0:
        b += r'\node[below left,font=\footnotesize,inner sep=1.5pt] at (0,0) {0};'
    b += items(X, Y) if callable(items) else items
    return b + END


def curve(X, Y, f, a, b_, n=60, opt='thick'):
    pts = ' -- '.join('(%.3f,%.3f)' % (X(a + (b_ - a) * i / n), Y(f(a + (b_ - a) * i / n))) for i in range(n + 1))
    return r'\draw[%s] %s;' % (opt, pts)


def dot(X, Y, x, y, lab=None, pos='above right'):
    s = r'\fill (%.3f,%.3f) circle (1.6pt);' % (X(x), Y(y))
    if lab:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), lab)
    return s


def seg(X, Y, a, b_, arrow=True):
    """p–V 圖上由 a 到 b 的直線過程，箭咀在線中間"""
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(a[0]), Y(a[1]), X(b_[0]), Y(b_[1]))
    if arrow:
        mx, my = (X(a[0]) + X(b_[0])) / 2, (Y(a[1]) + Y(b_[1])) / 2
        ux, uy = X(b_[0]) - X(a[0]), Y(b_[1]) - Y(a[1])
        L = math.hypot(ux, uy)
        s += r'\draw[thick,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (mx - 0.05 * ux / L, my - 0.05 * uy / L, mx + 0.08 * ux / L, my + 0.08 * uy / L)
    return s


def mid_arrow_curve(X, Y, f, a, b_):
    xm = (a + b_) / 2
    x2 = xm + (b_ - a) * 0.02
    return r'\draw[thick,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(xm), Y(f(xm)), X(x2), Y(f(x2)))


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
        s += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (side, x + (r if side == 'right' else 0), y + (r if side == 'above' else 0), lab)
    return s


def vcyl(L, h=2.0, load=None, dim=None, inv=False, hang=None, top=4.0, W=1.8, gaugeon=False, rod=False):
    """豎直氣缸及無摩擦活塞。inv=False：開口向上，活塞在氣體上面；inv=True：開口向下，活塞在氣體下面。"""
    t = {'zh': ('氣體', '活塞', '壓強計', '桿'), 'en': ('gas', 'piston', 'pressure gauge', 'rod')}[L]
    s = PIC
    th = 0.3
    if not inv:
        s += r'\fill[gray!12] (0,0) rectangle (%.2f,%.2f);' % (W, h)
        s += r'\draw[very thick] (0,%.2f) -- (0,0) -- (%.2f,0) -- (%.2f,%.2f);' % (top, W, W, top)
        s += r'\draw[thick,fill=gray!55] (0.03,%.2f) rectangle (%.2f,%.2f);' % (h, W - 0.03, h + th)
        s += r'\node at (%.2f,%.2f) {%s};' % (W / 2, h / 2, t[0])
        if gaugeon:
            s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f) node[right,inner sep=2pt] {%s};' % (W - 0.3, h + th / 2, W + 0.4, h + th / 2 - 0.35, t[1])
        else:
            s += r'\draw[thin] (0.3,%.2f) -- (-0.4,%.2f) node[left,inner sep=2pt] {%s};' % (h + th / 2, h + th / 2 + 0.35, t[1])
        if load:
            s += r'\draw[thick,fill=gray!25] (0.4,%.2f) rectangle (%.2f,%.2f); \node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (
                h + th, W - 0.4, h + th + 0.6, W / 2, h + th + 0.3, load)
        if rod:
            s += r'\draw[thick,fill=white] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (W / 2 - 0.08, h + th, W / 2 + 0.08, top + 0.6)
            s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f) node[right,inner sep=2pt] {%s};' % (W / 2 + 0.08, top + 0.3, W + 0.5, top + 0.5, t[3])
        if dim:
            s += dimv(W + 0.3, 0, h, dim)
        if gaugeon:
            s += r'\draw[thick] (0,0.5) -- (-0.9,0.5) -- (-0.9,1.0) (0,0.66) -- (-0.74,0.66) -- (-0.74,1.0);'
            s += gauge(-0.82, 1.42, 0.42) + r'\node[above left,inner sep=1pt] at (-0.45,1.84) {%s};' % t[2]
    else:
        s += r'\fill[gray!12] (0,%.2f) rectangle (%.2f,%.2f);' % (top - h, W, top)
        s += r'\draw[very thick] (0,0) -- (0,%.2f) -- (%.2f,%.2f) -- (%.2f,0);' % (top, W, top, W)
        s += r'\draw[thick,fill=gray!55] (0.03,%.2f) rectangle (%.2f,%.2f);' % (top - h - th, W - 0.03, top - h)
        s += r'\node at (%.2f,%.2f) {%s};' % (W / 2, top - h / 2, t[0])
        s += r'\draw[thin] (0.3,%.2f) -- (-0.4,%.2f) node[left,inner sep=2pt] {%s};' % (top - h - th / 2, top - h - th / 2 - 0.35, t[1])
        if hang:
            yb = top - h - th
            s += r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (W / 2, yb, W / 2, yb - 0.6)
            s += r'\draw[thick,fill=gray!25] (%.2f,%.2f) rectangle (%.2f,%.2f); \node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (
                W / 2 - 0.5, yb - 0.6, W / 2 + 0.5, yb - 1.15, W / 2, yb - 0.875, hang)
        if dim:
            s += dimv(W + 0.3, top - h, top, dim)
    return s + END


def hcyl(L, x=3.0, clamp=False, two=None, dim=None, Lc=6.0, gaugeon=False):
    """水平氣缸。two=None：右端開口，活塞右面是大氣；two=(lab1, lab2)：兩端封閉，活塞把兩份氣體分開。"""
    t = {'zh': ('氣體', '活塞', '夾', '大氣', '壓強計'), 'en': ('gas', 'piston', 'clamp', 'atmosphere', 'pressure gauge')}[L]
    H, th = 1.4, 0.3
    s = PIC
    s += r'\fill[gray!12] (0,0) rectangle (%.2f,%.2f);' % (x, H)
    if two:
        s += r'\fill[gray!12] (%.2f,0) rectangle (%.2f,%.2f);' % (x + th, Lc, H)
        s += r'\draw[very thick] (0,0) rectangle (%.2f,%.2f);' % (Lc, H)
        s += r'\node at (%.2f,%.2f) {%s}; \node at (%.2f,%.2f) {%s};' % (x / 2, H / 2, two[0], (x + th + Lc) / 2, H / 2, two[1])
    else:
        s += r'\draw[very thick] (%.2f,0) -- (0,0) -- (0,%.2f) -- (%.2f,%.2f);' % (Lc, H, Lc, H)
        s += r'\node at (%.2f,%.2f) {%s};' % (x / 2, H / 2, t[0])
        s += r'\node[font=\footnotesize] at (%.2f,%.2f) {%s};' % ((x + th + Lc) / 2 + 0.2, H / 2, t[3])
    s += r'\draw[thick,fill=gray!55] (%.2f,0.03) rectangle (%.2f,%.2f);' % (x, x + th, H - 0.03)
    s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f) node[above,inner sep=2pt] {%s};' % (x + th / 2, H - 0.1, x + th / 2 + 0.3, H + 0.55, t[1])
    if clamp:
        for yy in (0.0, H):
            sg = 1 if yy == 0 else -1
            s += r'\fill[black!80] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x + th, yy, x + th + 0.15, yy + sg * 0.22)
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f) node[below,inner sep=2pt] {%s};' % (x + th + 0.12, 0.1, x + th + 0.6, -0.45, t[2])
    if dim:
        s += dimh(0, x, -0.3, dim)
    if gaugeon:
        s += r'\draw[thick] (0.5,%.2f) -- (0.5,%.2f) (0.66,%.2f) -- (0.66,%.2f);' % (H, H + 0.55, H, H + 0.55)
        s += gauge(0.58, H + 0.97, 0.42, t[4], 'right')
    return s + END


def syringe_fig(L, force=None):
    t = {'zh': ('壓強計', '注射器', '空氣'), 'en': ('pressure gauge', 'syringe', 'air')}[L]
    s = PIC
    s += r'\fill[gray!12] (1.2,-0.4) rectangle (4.0,0.4);'
    s += r'\draw[thick] (1.2,-0.4) -- (5.6,-0.4) (1.2,0.4) -- (5.6,0.4) (1.2,-0.4) -- (1.2,-0.12) -- (0.6,-0.12) (1.2,0.4) -- (1.2,0.12) -- (0.6,0.12);'
    s += r'\draw[thick] (5.6,-0.6) -- (5.6,0.6);'
    for i in range(0, 11):
        x = 1.4 + i * 0.4
        s += r'\draw[line width=0.3pt] (%.2f,0.4) -- ++(0,%.2f);' % (x, -0.2 if i % 5 == 0 else -0.11)
    s += r'\fill[gray!60] (4.0,-0.38) rectangle (4.18,0.38);'
    s += r'\draw[thick] (4.18,-0.08) rectangle (6.6,0.08); \draw[thick] (6.6,-0.45) rectangle (6.75,0.45);'
    s += r'\node at (2.6,-0.1) {%s};' % t[2]
    s += r'\node[below,inner sep=3pt] at (3.4,-0.4) {%s};' % t[1]
    if force:
        s += r'\draw[very thick,%s] (7.6,0) -- (6.8,0); \node[above] at (7.3,0.05) {%s};' % (AR, force)
    s += r'\draw[thick] (0.6,-0.12) -- (0.0,-0.12) -- (0.0,0.6) (0.6,0.12) -- (0.24,0.12) -- (0.24,0.6);'
    s += gauge(0.12, 1.02, 0.42, t[0], 'above')
    return s + END


def flask_bath(L):
    t = {'zh': ('壓強計', '燒瓶', '水', '加熱', '攪拌器', '空氣'), 'en': ('pressure gauge', 'flask', 'water', 'heat', 'stirrer', 'air')}[L]
    s = PIC
    s += r'\fill[gray!15] (0,0) rectangle (4.2,2.9);'
    s += r'\draw[thick] (0,3.4) -- (0,0) -- (4.2,0) -- (4.2,3.4);'
    s += r'\draw (0,2.9) -- (4.2,2.9);'
    s += r'\draw[thick,fill=white] (1.25,1.35) circle (0.85);'
    s += r'\fill[white] (1.08,2.1) rectangle (1.42,3.7);'
    s += r'\draw[thick] (1.08,2.17) -- (1.08,3.7) (1.42,2.17) -- (1.42,3.7);'
    s += r'\node at (1.25,1.35) {%s};' % t[5]
    s += r'\draw[thin] (0.6,0.8) -- (-0.4,0.5) node[left] {%s};' % t[1]
    s += r'\draw[thick] (1.18,3.7) -- (1.18,4.35) -- (3.3,4.35) (1.32,3.7) -- (1.32,4.21) -- (3.3,4.21);'
    s += gauge(3.72, 4.28, 0.42, t[0], 'right')
    s += thermometer(3.0, 0.45, length=3.3, level=0.35)
    s += r'\draw[thick] (2.3,0.3) -- (2.3,3.6) (2.1,0.3) -- (2.5,0.3);'
    s += r'\node[above,font=\footnotesize] at (2.3,3.6) {%s};' % t[4]
    s += r'\node at (3.72,0.3) {%s};' % t[2]
    s += r'\draw[%s,thick] (2.1,-0.85) -- (2.1,-0.12); \node[left] at (2.1,-0.6) {%s};' % (AR, t[3])
    return s + END


def two_vessels(L, a, b_):
    t = {'zh': ('活栓', '容器 X', '容器 Y'), 'en': ('tap', 'container X', 'container Y')}[L]
    s = PIC
    s += r'\draw[thick,fill=gray!12] (0,0) rectangle (2.2,1.8); \draw[thick,fill=gray!12] (4.2,0) rectangle (6.8,1.8);'
    s += r'\draw[thick] (2.2,0.82) -- (4.2,0.82) (2.2,0.98) -- (4.2,0.98);'
    s += r'\draw[thick,fill=white] (3.2,0.9) circle (0.2); \draw[thick] (3.2,0.66) -- (3.2,1.14);'
    s += r'\node[above,inner sep=4pt] at (3.2,1.1) {%s};' % t[0]
    s += r'\node[align=center] at (1.1,0.9) {%s};' % a
    s += r'\node[align=center] at (5.5,0.9) {%s};' % b_
    s += r'\node[below] at (1.1,0) {%s}; \node[below] at (5.5,0) {%s};' % (t[1], t[2])
    return s + END


def two_flasks(L):
    t = {'zh': ('燒瓶 A', '燒瓶 B', '冰水', '熱水', '細管'), 'en': ('flask A', 'flask B', 'ice water', 'hot water', 'narrow tube')}[L]
    s = PIC
    for cx, i in ((1.2, 0), (5.0, 1)):
        s += r'\fill[gray!15] (%.2f,0) rectangle (%.2f,1.9);' % (cx - 1.1, cx + 1.1)
        s += r'\draw[thick] (%.2f,2.3) -- (%.2f,0) -- (%.2f,0) -- (%.2f,2.3);' % (cx - 1.1, cx - 1.1, cx + 1.1, cx + 1.1)
        s += r'\draw (%.2f,1.9) -- (%.2f,1.9);' % (cx - 1.1, cx + 1.1)
        s += r'\draw[thick,fill=white] (%.2f,1.0) circle (0.7);' % cx
        s += r'\fill[white] (%.2f,1.6) rectangle (%.2f,2.7);' % (cx - 0.15, cx + 0.15)
        s += r'\draw[thick] (%.2f,1.68) -- (%.2f,2.7) (%.2f,1.68) -- (%.2f,2.7);' % (cx - 0.15, cx - 0.15, cx + 0.15, cx + 0.15)
        s += r'\node at (%.2f,1.0) {%s};' % (cx, t[i])
        s += r'\node[below,inner sep=3pt] at (%.2f,0) {%s};' % (cx, t[2 + i])
    s += r'\draw[thick] (1.13,2.7) -- (1.13,3.17) -- (5.07,3.17) -- (5.07,2.7) (1.27,2.7) -- (1.27,3.03) -- (4.93,3.03) -- (4.93,2.7);'
    s += r'\node[above,inner sep=2pt] at (3.1,3.17) {%s};' % t[4]
    return s + END


def box_room(L, a, b_, c):
    W, H, dx, dy = 3.0, 1.4, 1.0, 0.7
    s = PIC
    s += r'\draw[thick,fill=gray!8] (0,0) rectangle (%.2f,%.2f);' % (W, H)
    s += r'\draw[thick,fill=gray!18] (0,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- cycle;' % (H, dx, H + dy, W + dx, H + dy, W, H)
    s += r'\draw[thick,fill=gray!28] (%.2f,0) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- cycle;' % (W, W + dx, dy, W + dx, H + dy, W, H)
    s += dimh(0, W, -0.3, a)
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,below right,inner sep=1pt] {%s};' % (W + 0.25, -0.05, W + dx + 0.25, dy - 0.05, b_)
    s += dimv(-0.3, 0, H, c, 'left')
    return s + END


def cube_fig(L, lab):
    """立方體容器，一粒分子在兩相對壁之間垂直來回。"""
    t = {'zh': ('分子', '壁 X', '壁 Y'), 'en': ('molecule', 'wall X', 'wall Y')}[L]
    a, dx, dy = 2.6, 1.0, 0.7
    s = PIC
    s += r'\draw[thick] (0,0) rectangle (%.2f,%.2f);' % (a, a)
    s += r'\draw[thick] (0,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f);' % (a, dx, a + dy, a + dx, a + dy, a, a)
    s += r'\draw[thick] (%.2f,0) -- (%.2f,%.2f) -- (%.2f,%.2f);' % (a, a + dx, dy, a + dx, a + dy)
    s += r'\draw[dashed] (0,0) -- (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (dx, dy, dx, a + dy, dx, dy, a + dx, dy)
    yy = 1.3
    s += r'\draw[dashed,gray] (0.35,%.2f) -- (%.2f,%.2f);' % (yy, a + 0.35, yy)
    s += r'\fill (1.2,%.2f) circle (2.4pt);' % yy
    s += r'\draw[thick,%s] (1.3,%.2f) -- (2.0,%.2f) node[above,midway] {$u$};' % (AR, yy, yy)
    s += r'\draw[thin] (1.12,%.2f) -- (0.75,2.0) node[above,font=\footnotesize,inner sep=2pt] {%s};' % (yy + 0.08, t[0])
    s += r'\node[left,font=\footnotesize] at (0,2.2) {%s};' % t[1]
    s += r'\node[right,font=\footnotesize] at (%.2f,2.2) {%s};' % (a + dx, t[2])
    s += dimh(0, a, -0.3, lab)
    return s + END


def pump_fig(L, l1):
    t = {'zh': ('柱塞', '活門', '往輪胎', '打氣筒'), 'en': ('plunger', 'valve', 'to tyre', 'pump barrel')}[L]
    s = PIC
    s += r'\fill[gray!12] (1.0,0) rectangle (5.0,1.0);'
    s += r'\draw[thick] (0,0) -- (5.0,0) -- (5.0,0.38) (0,0) -- (0,1.0) -- (5.0,1.0) -- (5.0,0.62);'
    s += r'\draw[thick] (5.0,0.38) -- (6.4,0.38) (5.0,0.62) -- (6.4,0.62) node[right] {%s};' % t[2]
    s += r'\fill[gray!60] (5.0,0.38) -- (5.25,0.5) -- (5.0,0.62) -- cycle; \draw[thin] (5.15,0.6) -- (5.5,1.3) node[above] {%s};' % t[1]
    s += r'\fill[gray!60] (0.8,0.02) rectangle (1.0,0.98);'
    s += r'\draw[thick] (0.8,0.42) -- (-1.2,0.42) (0.8,0.58) -- (-1.2,0.58) (-1.2,0.0) -- (-1.2,1.0);'
    s += r'\draw[thin] (0.9,0.98) -- (0.6,1.5) node[above] {%s};' % t[0]
    s += r'\node[below,inner sep=2pt] at (2.5,-0.85) {%s};' % t[3]
    s += dimh(1.0, 5.0, -0.25, l1)
    return s + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- MC / SQ / S helper ----------------
CHECK = []
_LET = list('ABCD' * 13)[:50]
import random as _r
_r.Random(5077).shuffle(_LET)
_LI = iter(_LET)


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    letter = letter or next(_LI)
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


def sts(c, *w):
    return st(c), [st(x) for x in w]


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


Q = []
# ================= 活塞與兩步過程 piston =================
T = 'piston'
gz = r'（$g = 9.81$ m s$^{-2}$）'
ge = r'($g = 9.81$ m s$^{-2}$)'


def Pa(x, n=3):
    return S(x, n) + ' Pa'


# P1
m_, A_, p0 = 2.0, 4.0e-4, 1.01e5
p = p0 + m_ * G / A_
Q.append(mc(1,
    r'圖中一個豎直氣缸以一個無摩擦的活塞封住一些氣體，活塞靜止。活塞的質量為 2.0 kg，截面積為 $4.0\times10^{-4}$ m$^2$，大氣壓強為 $1.01\times10^{5}$ Pa。氣缸內氣體的壓強是多少？' + gz,
    r'The figure shows a vertical cylinder in which some gas is trapped by a frictionless piston at rest. The piston has mass 2.0 kg and cross-sectional area $4.0\times10^{-4}$ m$^2$. The atmospheric pressure is $1.01\times10^{5}$ Pa. What is the pressure of the gas in the cylinder? ' + ge,
    Pa(p), [Pa(m_ * G / A_), Pa(p0 - m_ * G / A_), Pa(p0 + m_ / A_)],
    r'活塞平衡：$pA = p_0A + mg$，$p = 1.01\times10^{5} + \dfrac{2.0\times9.81}{4.0\times10^{-4}} = ' + sci(p) + r'$ Pa。只計 $mg/A$ 是漏了大氣壓；用減號是方向弄錯；漏了 $g$ 得 ' + Pa(p0 + m_ / A_) + '。',
    r'For the piston in equilibrium: $pA = p_0A + mg$, so $p = 1.01\times10^{5} + \dfrac{2.0\times9.81}{4.0\times10^{-4}} = ' + sci(p) + r'$ Pa. Using $mg/A$ alone omits the atmosphere; subtracting reverses the direction of the weight; omitting $g$ gives ' + Pa(p0 + m_ / A_) + '.',
    **figs(vcyl, h=2.0)))

# P2 倒轉氣缸
m_, A_ = 1.5, 5.0e-4
p = p0 - m_ * G / A_
Q.append(mc(2,
    r'一個開口向下的豎直氣缸以一個無摩擦的活塞封住一些氣體，活塞在氣體下面並保持靜止（見圖）。活塞的質量為 1.5 kg，截面積為 $5.0\times10^{-4}$ m$^2$，大氣壓強為 $1.01\times10^{5}$ Pa。氣體的壓強是多少？' + gz,
    r'A vertical cylinder with its open end facing downwards traps some gas with a frictionless piston, which is below the gas and at rest (see the figure). The piston has mass 1.5 kg and cross-sectional area $5.0\times10^{-4}$ m$^2$. The atmospheric pressure is $1.01\times10^{5}$ Pa. What is the pressure of the gas? ' + ge,
    Pa(p), [Pa(p0 + m_ * G / A_), Pa(m_ * G / A_), Pa(p0)],
    r'活塞受向上的大氣壓力 $p_0A$，向下的氣體壓力 $pA$ 及重量 $mg$：$p_0A = pA + mg$，$p = 1.01\times10^{5} - \dfrac{1.5\times9.81}{5.0\times10^{-4}} = ' + sci(p) + r'$ Pa。用加號是把開口向上的情況照搬。',
    r'Forces on the piston: upward atmospheric force $p_0A$; downward gas force $pA$ and weight $mg$. $p_0A = pA + mg$, so $p = 1.01\times10^{5} - \dfrac{1.5\times9.81}{5.0\times10^{-4}} = ' + sci(p) + r'$ Pa. Adding the term copies the open-end-up case.',
    **figs(vcyl, h=1.8, inv=True)))

# P3 水平氣缸受熱
l1, T1, T2 = 20.0, 290, 375
l2 = l1 * T2 / T1
Q.append(mc(1,
    r'一個水平氣缸的右端開向大氣，一個可自由移動的無摩擦活塞封住一段長 20.0 cm 的空氣柱。空氣由 17 ' + C + r' 慢慢加熱至 102 ' + C + r'。空氣柱的新長度是多少？',
    r'A horizontal cylinder is open to the atmosphere at its right end. A frictionless piston that can move freely traps an air column of length 20.0 cm. The air is slowly heated from 17 ' + C + r' to 102 ' + C + r'. What is the new length of the air column?',
    sf(l2) + ' cm', [sf(l1 * 102 / 17) + ' cm', sf(l1 * T1 / T2) + ' cm', sf(l1) + ' cm'],
    r'活塞可自由移動，氣體壓強恆等於大氣壓強，$V \propto T$：$l_2 = 20.0\times\dfrac{375}{290} = ' + sf(l2) + r'$ cm。用攝氏温度得 ' + sf(l1 * 102 / 17) + r' cm；比例倒轉得 ' + sf(l1 * T1 / T2) + r' cm；以為長度不變是誤用壓強定律。',
    r'The piston is free, so the pressure stays at atmospheric pressure and $V \propto T$: $l_2 = 20.0\times\dfrac{375}{290} = ' + sf(l2) + r'$ cm. Using Celsius gives ' + sf(l1 * 102 / 17) + r' cm; inverting the ratio gives ' + sf(l1 * T1 / T2) + r' cm; an unchanged length wrongly treats the volume as fixed.',
    **figs(hcyl, x=2.6, dim='20.0 cm')))

# P4 加砝碼
A_, mp, madd, h1 = 2.0e-3, 4.0, 6.0, 30.0
p1 = p0 + mp * G / A_
p2 = p0 + (mp + madd) * G / A_
h2 = h1 * p1 / p2
h_wrong = h1 * p1 / (p0 + madd * G / A_)
Q.append(mc(3,
    r'一個豎直氣缸開口向上，以一個質量 4.0 kg、截面積 $2.0\times10^{-3}$ m$^2$ 的無摩擦活塞封住一些氣體，氣柱高 30.0 cm。在活塞上慢慢放上一個 6.0 kg 的砝碼，氣體温度保持不變。氣柱的新高度是多少？（大氣壓強 $= 1.01\times10^{5}$ Pa，$g = 9.81$ m s$^{-2}$）',
    r'A vertical cylinder, open at the top, traps some gas with a frictionless piston of mass 4.0 kg and cross-sectional area $2.0\times10^{-3}$ m$^2$. The gas column is 30.0 cm high. A 6.0 kg mass is gently placed on the piston and the gas temperature stays constant. What is the new height of the gas column? (atmospheric pressure $= 1.01\times10^{5}$ Pa, $g = 9.81$ m s$^{-2}$)',
    sf(h2) + ' cm', [sf(h1 * 4 / 10) + ' cm', sf(h1 * p2 / p1) + ' cm', sf(h_wrong) + ' cm'],
    r'$p_1 = 1.01\times10^{5} + \dfrac{4.0\times9.81}{2.0\times10^{-3}} = ' + sci(p1) + r'$ Pa，$p_2 = 1.01\times10^{5} + \dfrac{10.0\times9.81}{2.0\times10^{-3}} = ' + sci(p2) + r'$ Pa。定温：$h_2 = 30.0\times\dfrac{p_1}{p_2} = ' + sf(h2) + r'$ cm。' + sf(h1 * 4 / 10) + r' cm 漏了大氣壓；' + sf(h_wrong) + r' cm 在新壓強中漏了活塞重量。',
    r'$p_1 = 1.01\times10^{5} + \dfrac{4.0\times9.81}{2.0\times10^{-3}} = ' + sci(p1) + r'$ Pa, $p_2 = 1.01\times10^{5} + \dfrac{10.0\times9.81}{2.0\times10^{-3}} = ' + sci(p2) + r'$ Pa. At constant temperature, $h_2 = 30.0\times\dfrac{p_1}{p_2} = ' + sf(h2) + r'$ cm. ' + sf(h1 * 4 / 10) + r' cm ignores the atmosphere; ' + sf(h_wrong) + r' cm leaves out the weight of the piston in the new pressure.',
    **figs(vcyl, h=2.2, load='6.0 kg', dim='30.0 cm')))

# P5 判斷
c, w = sts('13', '12', '23', '123')
Q.append(mc(2,
    r'一個豎直氣缸開口向上，以一個可自由移動的無摩擦活塞封住一些氣體。氣體被慢慢加熱。以下哪些陳述是正確的？\par (1) 氣體的壓強保持不變。\par (2) 氣體的體積與其攝氏温度成正比。\par (3) 氣體分子的平均動能增加。',
    r'A vertical cylinder, open at the top, traps some gas with a frictionless piston that can move freely. The gas is slowly heated. Which of the following statements are correct?\par (1) The pressure of the gas remains constant.\par (2) The volume of the gas is directly proportional to its Celsius temperature.\par (3) The average kinetic energy of the gas molecules increases.',
    c, w,
    r'(1) 對：活塞平衡，$p = p_0 + mg/A$ 不變。(2) 錯：體積與開氏温度成正比，不是攝氏温度。(3) 對：温度上升，分子平均動能增加。',
    r'(1) Correct: the piston is in equilibrium so $p = p_0 + mg/A$ is unchanged. (2) Wrong: the volume is proportional to the kelvin temperature, not the Celsius temperature. (3) Correct: a higher temperature means a larger average KE.'))

# P6 兩步：定温壓縮再定容加熱
pA, VA, VB, TA, TC = 100, 2.0, 1.0, 300, 400
pB = pA * VA / VB
pC = pB * TC / TA
Q.append(mc(2,
    r'一定質量的氣體原來的壓強為 100 kPa、體積為 2.0 L、温度為 300 K。氣體先在定温下被壓縮至 1.0 L，然後在定容下被加熱至 400 K。氣體最終的壓強是多少？',
    r'A fixed mass of gas is initially at 100 kPa, 2.0 L and 300 K. It is first compressed at constant temperature to 1.0 L, and then heated at constant volume to 400 K. What is the final pressure of the gas?',
    sf(pC) + ' kPa', [sf(pA * TC / TA) + ' kPa', sf(pB * TA / TC) + ' kPa', sf(pB) + ' kPa'],
    r'第一步（波義耳定律）：$p_B = 100\times\dfrac{2.0}{1.0} = 200$ kPa。第二步（壓強定律）：$p_C = 200\times\dfrac{400}{300} = ' + sf(pC) + r'$ kPa。' + sf(pA * TC / TA) + r' kPa 漏了第一步；' + sf(pB * TA / TC) + r' kPa 是温度比倒轉。',
    r'Step 1 (Boyle’s law): $p_B = 100\times\dfrac{2.0}{1.0} = 200$ kPa. Step 2 (pressure law): $p_C = 200\times\dfrac{400}{300} = ' + sf(pC) + r'$ kPa. ' + sf(pA * TC / TA) + r' kPa omits step 1; ' + sf(pB * TA / TC) + r' kPa inverts the temperature ratio.'))

# P7 p–V 圖判斷温度改變
def fig_p7(L):
    def it(X, Y):
        s_ = seg(X, Y, (5, 2), (2, 2)) + seg(X, Y, (2, 2), (2, 5))
        s_ += dot(X, Y, 5, 2, 'A', 'below right') + dot(X, Y, 2, 2, 'B', 'below left') + dot(X, Y, 2, 5, 'C', 'above left')
        return s_
    return graph((0, 6, 1), (0, 6, 1), '$V$', '$p$', it, s=0.55, xt=10, yt=10, grid=False)

c = ('温度下降', 'decreases')
Q.append(mc(2,
    r'圖中的 $p$–$V$ 圖顯示一定質量的理想氣體由狀態 A 變至 B，再由 B 變至 C。在 A→B 及 B→C 兩個過程中，氣體的温度分別怎樣改變？',
    r'The $p$–$V$ graph shows a fixed mass of ideal gas changing from state A to B, and then from B to C. How does the temperature of the gas change during A→B and during B→C respectively?',
    ('A→B：下降；B→C：上升', 'A→B: decreases; B→C: increases'),
    [('A→B：上升；B→C：下降', 'A→B: increases; B→C: decreases'),
     ('A→B：不變；B→C：上升', 'A→B: unchanged; B→C: increases'),
     ('A→B：下降；B→C：不變', 'A→B: decreases; B→C: unchanged')],
    r'A→B 壓強不變而體積減小，由 $V/T$ 恆定知 $T$ 下降。B→C 體積不變而壓強增大，由 $p/T$ 恆定知 $T$ 上升。以為 A→B 温度不變是把水平線當作等温線。',
    r'A→B: pressure constant, volume decreases, so by $V/T$ = constant, $T$ falls. B→C: volume constant, pressure rises, so by $p/T$ = constant, $T$ rises. Saying A→B is at constant temperature mistakes a horizontal line for an isotherm.',
    **figs(fig_p7)))

# P8 注射器推力
F_, Acm, V1 = 30.0, 2.0, 50.0
A_ = Acm * 1e-4
pp0 = 1.0e5
p2 = pp0 + F_ / A_
V2 = V1 * pp0 / p2
V2w = V1 * pp0 / (F_ / A_)
V2u = V1 * pp0 / (pp0 + F_ / (Acm * 1e-2))
Q.append(mc(2,
    r'一支出口封住的注射器內有 50.0 cm$^3$ 空氣，壓強等於大氣壓強 $1.0\times10^{5}$ Pa。柱塞的截面積為 2.0 cm$^2$。用 30.0 N 的力把柱塞慢慢推入並保持不動，温度不變。忽略摩擦，空氣的新體積是多少？',
    r'A syringe with its outlet sealed contains 50.0 cm$^3$ of air at atmospheric pressure $1.0\times10^{5}$ Pa. The plunger has cross-sectional area 2.0 cm$^2$. A force of 30.0 N slowly pushes the plunger in and then holds it still; the temperature is unchanged. Neglecting friction, what is the new volume of the air?',
    sf(V2) + ' cm$^3$', [sf(V2w) + ' cm$^3$', sf(V1 * p2 / pp0) + ' cm$^3$', sf(V2u) + ' cm$^3$'],
    r'$A = 2.0\times10^{-4}$ m$^2$；$p_2 = 1.0\times10^{5} + \dfrac{30.0}{2.0\times10^{-4}} = ' + sci(p2, 2) + r'$ Pa；$V_2 = 50.0\times\dfrac{1.0\times10^{5}}{' + sci(p2, 2) + r'} = ' + sf(V2) + r'$ cm$^3$。' + sf(V2w) + r' cm$^3$ 漏了大氣壓；' + sf(V2u) + r' cm$^3$ 把 cm$^2$ 誤換為 $10^{-2}$ m$^2$。',
    r'$A = 2.0\times10^{-4}$ m$^2$; $p_2 = 1.0\times10^{5} + \dfrac{30.0}{2.0\times10^{-4}} = ' + sci(p2, 2) + r'$ Pa; $V_2 = 50.0\times\dfrac{1.0\times10^{5}}{' + sci(p2, 2) + r'} = ' + sf(V2) + r'$ cm$^3$. ' + sf(V2w) + r' cm$^3$ omits atmospheric pressure; ' + sf(V2u) + r' cm$^3$ converts cm$^2$ to $10^{-2}$ m$^2$ wrongly.'))

# P9 夾住再放開
h1, T1, T2 = 24.0, 300, 360
h2 = h1 * T2 / T1
Q.append(mc(3,
    r'一個豎直氣缸開口向上，以一個無摩擦的活塞封住一些 300 K 的氣體，活塞平衡時氣柱高 24.0 cm。先把活塞夾緊，再把氣體加熱至 360 K。然後放開夾子，並使氣體保持在 360 K。活塞再次靜止時，氣柱的高度是多少？',
    r'A vertical cylinder, open at the top, traps some gas at 300 K with a frictionless piston. In equilibrium the gas column is 24.0 cm high. The piston is first clamped, and the gas is heated to 360 K. The clamp is then released while the gas is kept at 360 K. What is the height of the gas column when the piston comes to rest again?',
    sf(h2) + ' cm', [sf(h1) + ' cm', sf(h1 * T1 / T2) + ' cm', sf(h1 * (T2 / T1) ** 2) + ' cm'],
    r'活塞再次靜止時，氣體壓強回復為 $p_0 + mg/A$（與開始時相同），温度為 360 K。比較開始及最終狀態，壓強相同：$h_2 = 24.0\times\dfrac{360}{300} = ' + sf(h2) + r'$ cm。夾緊期間壓強曾上升，但最終壓強只由活塞平衡決定。把兩步的比例各乘一次得 ' + sf(h1 * 1.44) + ' cm。',
    r'When the piston is at rest again, the gas pressure returns to $p_0 + mg/A$, the same as at the start, and the temperature is 360 K. Comparing initial and final states at equal pressure: $h_2 = 24.0\times\dfrac{360}{300} = ' + sf(h2) + r'$ cm. The pressure rose while clamped, but the final pressure is fixed by the equilibrium of the piston. Applying the ratio twice gives ' + sf(h1 * 1.44) + ' cm.'))

# P10 由壓強計讀數求活塞質量
pg, A_ = 1.25e5, 3.0e-3
pa = 1.00e5
m_ = (pg - pa) * A_ / G
Q.append(mc(1,
    r'一個豎直氣缸開口向上，以一個無摩擦的活塞封住一些氣體，活塞靜止。連接氣缸的壓強計顯示氣體的壓強為 $1.25\times10^{5}$ Pa，大氣壓強為 $1.00\times10^{5}$ Pa。活塞的截面積為 $3.0\times10^{-3}$ m$^2$。活塞的質量是多少？' + gz,
    r'A vertical cylinder, open at the top, traps some gas with a frictionless piston at rest. A pressure gauge connected to the cylinder shows that the gas pressure is $1.25\times10^{5}$ Pa. The atmospheric pressure is $1.00\times10^{5}$ Pa and the cross-sectional area of the piston is $3.0\times10^{-3}$ m$^2$. What is the mass of the piston? ' + ge,
    sf(m_) + ' kg', [sf(pg * A_ / G) + ' kg', sf((pg - pa) * A_) + ' kg', sf(pa * A_ / G) + ' kg'],
    r'$mg = (p - p_0)A = (1.25-1.00)\times10^{5}\times3.0\times10^{-3} = 75$ N，$m = 75/9.81 = ' + sf(m_) + r'$ kg。' + sf(pg * A_ / G) + r' kg 漏減大氣壓；75.0 kg 忘了除以 $g$。',
    r'$mg = (p - p_0)A = (1.25-1.00)\times10^{5}\times3.0\times10^{-3} = 75$ N, so $m = 75/9.81 = ' + sf(m_) + r'$ kg. ' + sf(pg * A_ / G) + r' kg forgets to subtract the atmospheric pressure; 75.0 kg forgets to divide by $g$.',
    **figs(vcyl, h=2.0, gaugeon=True)))

# P11 定壓加熱再定温壓縮
p1 = 150
pf = p1 * 2.0 / 1.5
Q.append(mc(2,
    r'一定質量的氣體原來在 150 kPa、1.5 L、300 K。氣體先在定壓下被加熱至 400 K，然後在定温下被壓縮，直至體積回復為 1.5 L。氣體最終的壓強是多少？',
    r'A fixed mass of gas is initially at 150 kPa, 1.5 L and 300 K. It is first heated at constant pressure to 400 K, and then compressed at constant temperature until its volume is 1.5 L again. What is the final pressure of the gas?',
    sf(pf) + ' kPa', [sf(p1 * 1.5 / 2.0) + ' kPa', sf(p1) + ' kPa', sf(p1 * (4 / 3) ** 2) + ' kPa'],
    r'定壓：$V = 1.5\times\dfrac{400}{300} = 2.0$ L。定温：$p = 150\times\dfrac{2.0}{1.5} = ' + sf(pf) + r'$ kPa。亦可直接用 $pV/T$ 恆定（體積相同，$p\propto T$）。以為體積回復便壓強回復（150 kPa）是忽略了温度已改變；' + sf(p1 * 1.5 / 2.0) + r' kPa 是第二步的體積比倒轉；' + sf(p1 * (4 / 3) ** 2) + r' kPa 是把温度比再多乘一次。',
    r'Constant pressure: $V = 1.5\times\dfrac{400}{300} = 2.0$ L. Constant temperature: $p = 150\times\dfrac{2.0}{1.5} = ' + sf(pf) + r'$ kPa. Directly, $pV/T$ is constant and the volume is the same, so $p \propto T$. Thinking the pressure returns to 150 kPa ignores the temperature change; ' + sf(p1 * 1.5 / 2.0) + r' kPa inverts the volume ratio in step 2; ' + sf(p1 * (4 / 3) ** 2) + r' kPa applies the temperature ratio twice.'))

# P12 概念
Q.append(mc(1,
    r'一個水平氣缸的右端開向大氣，一個無摩擦的活塞封住一些氣體並保持靜止。氣缸內氣體的壓強',
    r'A horizontal cylinder is open to the atmosphere at its right end. A frictionless piston trapping some gas is at rest. The pressure of the gas in the cylinder is',
    ('等於大氣壓強。', 'equal to the atmospheric pressure.'),
    [('大於大氣壓強，因為活塞有重量。', 'greater than the atmospheric pressure because the piston has weight.'),
     ('小於大氣壓強，因為氣體被封住。', 'less than the atmospheric pressure because the gas is trapped.'),
     ('等於零，因為活塞靜止。', 'zero because the piston is at rest.')],
    r'活塞水平方向只受氣體壓力及大氣壓力，靜止時兩者平衡，所以 $p = p_0$。活塞的重量是豎直的，不影響水平方向的平衡。',
    r'Horizontally the piston is acted on only by the gas force and the atmospheric force; at rest they balance, so $p = p_0$. The weight of the piston is vertical and does not affect the horizontal balance.',
    **figs(hcyl, x=2.8)))

# P13 p–V 圖
def fig_p13(L):
    f = lambda v: 300 / v
    def it(X, Y):
        s_ = curve(X, Y, f, 1.0, 3.0, opt='thick') + mid_arrow_curve(X, Y, f, 1.0, 3.0)
        s_ += seg(X, Y, (3, 100), (1, 100))
        s_ += dot(X, Y, 1, 300, 'A', 'above right') + dot(X, Y, 3, 100, 'B', 'above right') + dot(X, Y, 1, 100, 'C', 'below right')
        return s_
    return graph((0, 4, 0.5), (0, 350, 50), '$V$ / L', '$p$ / kPa', it, s=0.55, xt=2, yt=2)

TA = 300
TC = TA * 1 / 3
Q.append(mc(1,
    r'一定質量的理想氣體由 A 沿等温線變至 B，然後在定壓下由 B 變至 C，如 $p$–$V$ 圖所示。氣體在 A 的温度為 300 K。氣體在 C 的温度是多少？',
    r'A fixed mass of ideal gas changes from A to B along an isotherm, and then from B to C at constant pressure, as shown in the $p$–$V$ graph. The temperature of the gas at A is 300 K. What is its temperature at C?',
    sf(TC) + ' K', [sf(TA * 3) + ' K', sf(TA) + ' K', sf(TA / 9, 3) + ' K'],
    r'$T_B = T_A = 300$ K（等温）。B→C 定壓，$V$ 由 3.0 L 減至 1.0 L：$T_C = 300\times\dfrac{1.0}{3.0} = ' + sf(TC) + r'$ K。亦可比較 A 及 C：體積相同，壓強為 $\tfrac13$，故 $T_C = \tfrac13 T_A$。900 K 是比例倒轉。',
    r'$T_B = T_A = 300$ K (isotherm). B→C is at constant pressure with $V$ falling from 3.0 L to 1.0 L: $T_C = 300\times\dfrac{1.0}{3.0} = ' + sf(TC) + r'$ K. Alternatively, A and C have the same volume and C has $\tfrac13$ of the pressure, so $T_C = \tfrac13 T_A$. 900 K inverts the ratio.',
    **figs(fig_p13)))

# P14 冷卻
h1 = 18.0
h2 = h1 * 300 / 360
Q.append(mc(1,
    r'一個豎直氣缸開口向上，以一個可自由移動的無摩擦活塞封住一些氣體。氣體在 87 ' + C + r' 時氣柱高 18.0 cm。氣體冷卻至 27 ' + C + r'，氣柱的新高度是多少？',
    r'A vertical cylinder, open at the top, traps some gas with a frictionless piston that can move freely. At 87 ' + C + r' the gas column is 18.0 cm high. The gas cools to 27 ' + C + r'. What is the new height of the gas column?',
    sf(h2) + ' cm', [sf(h1 * 27 / 87) + ' cm', sf(h1 * 360 / 300) + ' cm', sf(h1) + ' cm'],
    r'壓強不變，$h \propto T$：$h_2 = 18.0\times\dfrac{300}{360} = ' + sf(h2) + r'$ cm。' + sf(h1 * 27 / 87) + r' cm 用了攝氏温度。',
    r'The pressure is constant, so $h \propto T$: $h_2 = 18.0\times\dfrac{300}{360} = ' + sf(h2) + r'$ cm. ' + sf(h1 * 27 / 87) + r' cm uses Celsius temperatures.'))

# P15 氣缸由開口向上轉為開口向下
m_, A_, h1 = 3.0, 6.0e-4, 10.0
p1 = p0 + m_ * G / A_
p2 = p0 - m_ * G / A_
h2 = h1 * p1 / p2


def fig_p15(L):
    a = vcyl(L, h=1.4, top=3.2, W=1.5).replace(END, '')
    b_ = vcyl(L, h=1.4, top=3.2, W=1.5, inv=True).replace(PIC, '')
    t = {'zh': ('（甲）開口向上', '（乙）開口向下'), 'en': ('(I) open end up', '(II) open end down')}[L]
    a += r'\node[below,inner sep=4pt] at (0.75,-0.1) {%s};' % t[0]
    b_ = r'\begin{scope}[xshift=4.2cm]' + b_.replace(END, '') + r'\node[below,inner sep=4pt] at (0.75,-0.1) {%s};\end{scope}' % t[1] + END
    return a + b_


Q.append(mc(3,
    r'一個豎直氣缸以一個質量 3.0 kg、截面積 $6.0\times10^{-4}$ m$^2$ 的無摩擦活塞封住一些氣體。氣缸開口向上時（圖甲），氣柱高 10.0 cm。把氣缸慢慢倒轉，使開口向下（圖乙），活塞沒有掉出，温度不變。氣柱的新高度是多少？（大氣壓強 $= 1.01\times10^{5}$ Pa，$g = 9.81$ m s$^{-2}$）',
    r'A vertical cylinder traps some gas with a frictionless piston of mass 3.0 kg and cross-sectional area $6.0\times10^{-4}$ m$^2$. With the open end up (Figure I), the gas column is 10.0 cm high. The cylinder is slowly turned upside down so that the open end faces down (Figure II). The piston does not fall out and the temperature is unchanged. What is the new height of the gas column? (atmospheric pressure $= 1.01\times10^{5}$ Pa, $g = 9.81$ m s$^{-2}$)',
    sf(h2) + ' cm', [sf(h1) + ' cm', sf(h1 * p2 / p1) + ' cm', sf(h1 * p1 / p0) + ' cm'],
    r'$\dfrac{mg}{A} = \dfrac{3.0\times9.81}{6.0\times10^{-4}} = ' + sci(m_ * G / A_) + r'$ Pa。$p_1 = ' + sci(p1) + r'$ Pa，$p_2 = ' + sci(p2) + r'$ Pa。$h_2 = 10.0\times\dfrac{p_1}{p_2} = ' + sf(h2) + r'$ cm。' + sf(h1 * p2 / p1) + r' cm 是比例倒轉；' + sf(h1 * p1 / p0) + r' cm 以為倒轉後氣體壓強等於大氣壓。',
    r'$\dfrac{mg}{A} = \dfrac{3.0\times9.81}{6.0\times10^{-4}} = ' + sci(m_ * G / A_) + r'$ Pa. $p_1 = ' + sci(p1) + r'$ Pa, $p_2 = ' + sci(p2) + r'$ Pa. $h_2 = 10.0\times\dfrac{p_1}{p_2} = ' + sf(h2) + r'$ cm. ' + sf(h1 * p2 / p1) + r' cm inverts the ratio; ' + sf(h1 * p1 / p0) + r' cm assumes the final gas pressure is atmospheric.',
    **figs(fig_p15)))

# P16 判斷：波義耳定律條件
c, w = sts('12', '1', '13', '123')
Q.append(mc(1,
    r'一名學生把一支出口封住的注射器的柱塞推入，以驗證波義耳定律。下列哪些做法是恰當的？\par (1) 慢慢推入柱塞。\par (2) 確保出口封緊，沒有空氣漏出。\par (3) 整個實驗中用手緊握注射器的空氣部分，使它穩定。',
    r'A student pushes in the plunger of a syringe with its outlet sealed to verify Boyle’s law. Which of the following practices are appropriate?\par (1) Push the plunger in slowly.\par (2) Make sure the outlet is sealed so that no air leaks out.\par (3) Hold the air-filled part of the syringe tightly by hand throughout the experiment to keep it steady.',
    c, w,
    r'波義耳定律要求温度及氣體質量不變。(1) 慢推讓熱量有時間散失，温度保持不變；(2) 防止漏氣，氣體質量不變。(3) 手的熱會令空氣温度上升，不恰當。',
    r'Boyle’s law requires constant temperature and constant mass. (1) Pushing slowly lets heat escape so the temperature stays constant; (2) prevents leakage so the mass is constant. (3) Body heat from the hand warms the air, so it is not appropriate.'))

# P17 兩步（比例）
Q.append(mc(2,
    r'一定質量的氣體原來的壓強為 $p$、體積為 $V$。氣體先在定容下被加熱，使壓強變為 $2p$；然後在定温下膨脹至體積為 $3V$。氣體最終的壓強是多少？',
    r'A fixed mass of gas initially has pressure $p$ and volume $V$. It is first heated at constant volume until its pressure becomes $2p$, and then allowed to expand at constant temperature to a volume of $3V$. What is the final pressure of the gas?',
    r'$\tfrac{2}{3}p$', [r'$\tfrac{3}{2}p$', r'$6p$', r'$\tfrac{1}{3}p$'],
    r'第二步定温：$2p\times V = p_f\times3V$，$p_f = \tfrac23 p$。$\tfrac13 p$ 漏了第一步；$6p$ 把體積比乘錯方向。',
    r'Step 2 is at constant temperature: $2p\times V = p_f\times3V$, so $p_f = \tfrac23 p$. $\tfrac13 p$ omits step 1; $6p$ multiplies by the volume ratio instead of dividing.'))

# ---------- piston SQ ----------
# PS1
m_, A_, h1 = 5.0, 2.5e-3, 20.0
p = p0 + m_ * G / A_
h2 = h1 * 350 / 290
Q.append(sq(2,
    r'一個豎直氣缸開口向上，以一個質量 5.0 kg、截面積 $2.5\times10^{-3}$ m$^2$ 的無摩擦活塞封住一些空氣，如圖所示。空氣在 17 ' + C + r' 時氣柱高 20.0 cm。大氣壓強為 $1.01\times10^{5}$ Pa。' + gz,
    r'A vertical cylinder, open at the top, traps some air with a frictionless piston of mass 5.0 kg and cross-sectional area $2.5\times10^{-3}$ m$^2$, as shown. At 17 ' + C + r' the air column is 20.0 cm high. The atmospheric pressure is $1.01\times10^{5}$ Pa. ' + ge,
    [P(2, 3, r'計算氣缸內空氣的壓強。', r'Calculate the pressure of the air in the cylinder.',
       r'$p = p_0 + \dfrac{mg}{A} = 1.01\times10^{5} + \dfrac{5.0\times9.81}{2.5\times10^{-3}}$ (1M) $= ' + sci(p) + r'$ Pa (1A)',
       r'$p = p_0 + \dfrac{mg}{A} = 1.01\times10^{5} + \dfrac{5.0\times9.81}{2.5\times10^{-3}}$ (1M) $= ' + sci(p) + r'$ Pa (1A)', '1M+1A'),
     P(2, 3, r'空氣被慢慢加熱至 77 ' + C + r'。計算氣柱的新高度。', r'The air is slowly heated to 77 ' + C + r'. Calculate the new height of the air column.',
       r'壓強不變，$\dfrac{h_1}{T_1} = \dfrac{h_2}{T_2}$：$h_2 = 20.0\times\dfrac{350}{290}$ (1M) $= ' + sf(h2) + r'$ cm (1A)',
       r'Pressure constant, $\dfrac{h_1}{T_1} = \dfrac{h_2}{T_2}$: $h_2 = 20.0\times\dfrac{350}{290}$ (1M) $= ' + sf(h2) + r'$ cm (1A)', '1M+1A'),
     P(2, 3, r'解釋為何在加熱期間空氣的壓強保持不變。', r'Explain why the pressure of the air remains constant during the heating.',
       r'活塞可自由移動，在任何時刻都處於平衡（慢慢加熱）(1)；空氣壓力須等於大氣壓力加活塞重量，$pA = p_0A + mg$，三者都不變，故 $p$ 不變 (1)。',
       r'The piston is free to move and is in equilibrium at all times (slow heating) (1); the gas force must equal the atmospheric force plus the weight, $pA = p_0A + mg$, all of which are constant, so $p$ is constant (1).', '2')],
    **figs(vcyl, h=2.0, dim='20.0 cm')))

# PS2 兩步過程
pA, VA, TA, VB, VC = 100, 2.0, 300, 0.80, 1.2
pB = pA * VA / VB
TC = TA * VC / VB
Q.append(sq(3,
    r'一定質量的理想氣體在狀態 A 時的壓強為 100 kPa、體積為 2.0 L、温度為 300 K。氣體先在定温下被慢慢壓縮至 0.80 L（狀態 B），然後在定壓下被加熱，直至體積為 1.2 L（狀態 C）。',
    r'A fixed mass of ideal gas in state A has pressure 100 kPa, volume 2.0 L and temperature 300 K. It is first slowly compressed at constant temperature to 0.80 L (state B), and then heated at constant pressure until its volume is 1.2 L (state C).',
    [P(2, 3, r'計算氣體在 B 的壓強。', r'Calculate the pressure of the gas at B.',
       r'$p_B = \dfrac{100\times2.0}{0.80}$ (1M) $= ' + sf(pB) + r'$ kPa (1A)',
       r'$p_B = \dfrac{100\times2.0}{0.80}$ (1M) $= ' + sf(pB) + r'$ kPa (1A)', '1M+1A'),
     P(2, 3, r'計算氣體在 C 的温度。', r'Calculate the temperature of the gas at C.',
       r'$T_C = 300\times\dfrac{1.2}{0.80}$ (1M) $= ' + sf(TC) + r'$ K (1A)',
       r'$T_C = 300\times\dfrac{1.2}{0.80}$ (1M) $= ' + sf(TC) + r'$ K (1A)', '1M+1A'),
     P(2, 3, r'描述 A→B 及 B→C 在 $p$–$V$ 圖上的形狀。', r'Describe the shapes of A→B and B→C on a $p$–$V$ graph.',
       r'A→B：一段曲線，$p$ 隨 $V$ 減小而增大（$p \propto 1/V$）(1)；B→C：一條水平直線，$V$ 由 0.80 L 增至 1.2 L (1)。',
       r'A→B: a curve along which $p$ rises as $V$ falls ($p \propto 1/V$) (1); B→C: a horizontal straight line, $V$ increasing from 0.80 L to 1.2 L (1).', '2'),
     P(2, 3, r'以分子運動論解釋為何 A→B 期間氣體的壓強增大。', r'Using kinetic theory, explain why the pressure of the gas increases during A→B.',
       r'温度不變，分子的平均速率不變，每次撞擊器壁的平均動量改變不變 (1)；體積減小，單位體積內分子數目增加，分子每秒撞擊單位面積器壁的次數增加，故壓強增大 (1)。',
       r'The temperature is constant, so the average speed of the molecules and the average momentum change per collision are unchanged (1). The volume decreases, so there are more molecules per unit volume and more collisions per unit area of wall per second, so the pressure increases (1).', '2')]))

# PS3 注射器加砝碼數據
A_ = 1.5e-4
V0 = 30.0
k = G / A_
masses = [0, 0.5, 1.0, 1.5]
vals = [V0 * p0 / (p0 + mm * k) for mm in masses]
p_1 = p0 + 1.0 * k
V_2 = V0 * p0 / (p0 + 2.0 * k)
def fig_ps3(L):
    h = {'zh': ('砝碼質量 $m$ / kg', '空氣體積 $V$ / cm$^3$'), 'en': ('added mass $m$ / kg', 'air volume $V$ / cm$^3$')}[L]
    return table([(h[0], ['%.1f' % mm for mm in masses]), (h[1], [sf(v) for v in vals])], hw=3.4, cw=1.3)

Q.append(sq(2,
    r'一支豎直放置的注射器出口封住，柱塞向上，柱塞的截面積為 $1.5\times10^{-4}$ m$^2$。一名學生在柱塞頂放上不同質量的砝碼，每次等待一會才讀取空氣體積，結果如下表。忽略柱塞的重量及摩擦。大氣壓強為 $1.01\times10^{5}$ Pa。' + gz,
    r'A syringe is held vertically with its outlet sealed and its plunger at the top. The plunger has cross-sectional area $1.5\times10^{-4}$ m$^2$. A student places different masses on top of the plunger, waits a while each time, and then reads the air volume. The results are shown in the table. Neglect the weight of the plunger and friction. The atmospheric pressure is $1.01\times10^{5}$ Pa. ' + ge,
    [P(2, 3, r'計算砝碼質量為 1.0 kg 時空氣的壓強。', r'Calculate the pressure of the air when the added mass is 1.0 kg.',
       r'$p = 1.01\times10^{5} + \dfrac{1.0\times9.81}{1.5\times10^{-4}}$ (1M) $= ' + sci(p_1) + r'$ Pa (1A)',
       r'$p = 1.01\times10^{5} + \dfrac{1.0\times9.81}{1.5\times10^{-4}}$ (1M) $= ' + sci(p_1) + r'$ Pa (1A)', '1M+1A'),
     P(2, 3, r'利用表中 $m = 0$ 的數據，預測砝碼質量為 2.0 kg 時空氣的體積。', r'Using the data for $m = 0$ in the table, predict the air volume when the added mass is 2.0 kg.',
       r'$p_2 = 1.01\times10^{5} + \dfrac{2.0\times9.81}{1.5\times10^{-4}} = ' + sci(p0 + 2 * k) + r'$ Pa；$V = \dfrac{30.0\times1.01\times10^{5}}{' + sci(p0 + 2 * k) + r'}$ (1M) $= ' + sf(V_2) + r'$ cm$^3$ (1A)',
       r'$p_2 = 1.01\times10^{5} + \dfrac{2.0\times9.81}{1.5\times10^{-4}} = ' + sci(p0 + 2 * k) + r'$ Pa; $V = \dfrac{30.0\times1.01\times10^{5}}{' + sci(p0 + 2 * k) + r'}$ (1M) $= ' + sf(V_2) + r'$ cm$^3$ (1A)', '1M+1A'),
     P(1, 2, r'解釋為何每次放上砝碼後要等待一會才讀數。', r'Explain why the student waits a while after adding each mass before taking the reading.',
       r'壓縮時空氣温度稍為上升，要等它回復室温，使温度保持不變 (1)。',
       r'Compression warms the air slightly; waiting lets it return to room temperature so that the temperature is constant (1).', '1'),
     P(1, 2, r'實際上柱塞與注射器之間有摩擦。這會令所量得的體積較預測值大還是小？', r'In practice there is friction between the plunger and the syringe. Would this make the measured volume larger or smaller than predicted?',
       r'較大：摩擦力抵消部分砝碼重量，空氣壓強較預測小，故體積較大 (1)。',
       r'Larger: friction supports part of the weight, so the air pressure is less than predicted and the volume is larger (1).', '1')],
    **figs(fig_ps3)))

# PS4 夾住加熱後放開（水平）
l1, A_ = 25.0, 8.0e-4
pa = 1.0e5
pH = pa * 420 / 300
Fc = (pH - pa) * A_
l2 = l1 * pH / pa
Q.append(sq(2,
    r'一個水平氣缸的右端開向大氣，一個截面積 $8.0\times10^{-4}$ m$^2$ 的無摩擦活塞封住一段長 25.0 cm 的空氣柱，空氣的壓強為 $1.0\times10^{5}$ Pa（等於大氣壓強），温度為 300 K。活塞被夾子固定，然後把空氣加熱至 420 K。',
    r'A horizontal cylinder is open to the atmosphere at its right end. A frictionless piston of cross-sectional area $8.0\times10^{-4}$ m$^2$ traps an air column of length 25.0 cm. The air is at $1.0\times10^{5}$ Pa (equal to atmospheric pressure) and 300 K. The piston is fixed by a clamp and the air is heated to 420 K.',
    [P(2, 3, r'計算加熱後空氣的壓強。', r'Calculate the pressure of the air after heating.',
       r'定容：$p = 1.0\times10^{5}\times\dfrac{420}{300}$ (1M) $= ' + sci(pH, 2) + r'$ Pa (1A)',
       r'Constant volume: $p = 1.0\times10^{5}\times\dfrac{420}{300}$ (1M) $= ' + sci(pH, 2) + r'$ Pa (1A)', '1M+1A'),
     P(2, 3, r'計算夾子對活塞施加的力的大小。', r'Calculate the magnitude of the force exerted by the clamp on the piston.',
       r'$F = (p - p_0)A = (' + sci(pH, 2) + r' - 1.0\times10^{5})\times8.0\times10^{-4}$ (1M) $= ' + sf(Fc, 2) + r'$ N (1A)',
       r'$F = (p - p_0)A = (' + sci(pH, 2) + r' - 1.0\times10^{5})\times8.0\times10^{-4}$ (1M) $= ' + sf(Fc, 2) + r'$ N (1A)', '1M+1A'),
     P(2, 3, r'然後放開夾子，空氣保持在 420 K。計算活塞再次靜止時空氣柱的長度。', r'The clamp is then released and the air is kept at 420 K. Calculate the length of the air column when the piston comes to rest again.',
       r'最終壓強 $= 1.0\times10^{5}$ Pa；定温：$l = 25.0\times\dfrac{' + sci(pH, 2) + r'}{1.0\times10^{5}}$ (1M) $= ' + sf(l2) + r'$ cm (1A)',
       r'Final pressure $= 1.0\times10^{5}$ Pa; at constant temperature, $l = 25.0\times\dfrac{' + sci(pH, 2) + r'}{1.0\times10^{5}}$ (1M) $= ' + sf(l2) + r'$ cm (1A)', '1M+1A')],
    **figs(hcyl, x=2.6, clamp=True, dim='25.0 cm')))

# PS5 冰水中，要移走多少砝碼
mp, ml, A_, h1 = 1.0, 3.0, 1.0e-3, 15.0
p1 = p0 + (mp + ml) * G / A_
h2 = h1 * 273 / 293
p3 = p1 * 273 / 293   # 要回到 15.0 cm（0 °C）所需壓強
mtot = (p3 - p0) * A_ / G
mrem = mp + ml - mtot
Q.append(sq(3,
    r'一個豎直氣缸開口向上，以一個質量 1.0 kg、截面積 $1.0\times10^{-3}$ m$^2$ 的無摩擦活塞封住一些空氣。活塞上放了一個 3.0 kg 的砝碼。空氣在 20 ' + C + r' 時氣柱高 15.0 cm。大氣壓強為 $1.01\times10^{5}$ Pa。' + gz,
    r'A vertical cylinder, open at the top, traps some air with a frictionless piston of mass 1.0 kg and cross-sectional area $1.0\times10^{-3}$ m$^2$. A 3.0 kg mass rests on the piston. At 20 ' + C + r' the air column is 15.0 cm high. The atmospheric pressure is $1.01\times10^{5}$ Pa. ' + ge,
    [P(2, 3, r'計算空氣的壓強。', r'Calculate the pressure of the air.',
       r'$p_1 = 1.01\times10^{5} + \dfrac{4.0\times9.81}{1.0\times10^{-3}}$ (1M) $= ' + sci(p1) + r'$ Pa (1A)',
       r'$p_1 = 1.01\times10^{5} + \dfrac{4.0\times9.81}{1.0\times10^{-3}}$ (1M) $= ' + sci(p1) + r'$ Pa (1A)', '1M+1A'),
     P(2, 3, r'把氣缸放入 0 ' + C + r' 的冰水中，直至空氣温度為 0 ' + C + r'。計算氣柱的新高度。', r'The cylinder is placed in ice water at 0 ' + C + r' until the air is at 0 ' + C + r'. Calculate the new height of the air column.',
       r'壓強不變：$h_2 = 15.0\times\dfrac{273}{293}$ (1M) $= ' + sf(h2) + r'$ cm (1A)',
       r'Constant pressure: $h_2 = 15.0\times\dfrac{273}{293}$ (1M) $= ' + sf(h2) + r'$ cm (1A)', '1M+1A'),
     P(3, 4, r'空氣保持在 0 ' + C + r'。要使氣柱回復至 15.0 cm，須把砝碼換成一個較輕的砝碼。計算新砝碼的質量。', r'The air is kept at 0 ' + C + r'. To bring the air column back to 15.0 cm, the mass on the piston is replaced by a lighter one. Calculate the mass of this lighter mass.',
       r'氣柱回復 15.0 cm，即與開始時體積相同，$p \propto T$：$p_3 = p_1\times\dfrac{273}{293} = ' + sci(p3) + r'$ Pa (1M)；$(m_p + m)g = (p_3 - p_0)A = ' + sf((p3 - p0) * A_) + r'$ N (1M)；$m = ' + sf(mtot) + r' - 1.0 = ' + sf(mtot - mp, 2) + r'$ kg（接受 2.0–2.1 kg）(1A)',
       r'The column returns to 15.0 cm, i.e. the same volume as at the start, so $p \propto T$: $p_3 = p_1\times\dfrac{273}{293} = ' + sci(p3) + r'$ Pa (1M); $(m_p + m)g = (p_3 - p_0)A = ' + sf((p3 - p0) * A_) + r'$ N (1M); $m = ' + sf(mtot) + r' - 1.0 = ' + sf(mtot - mp, 2) + r'$ kg (accept 2.0–2.1 kg) (1A)', '2M+1A')],
    **figs(vcyl, h=2.0, load='3.0 kg', dim='15.0 cm')))

# PS6 打氣筒
F_, A_, l1 = 40.0, 5.0e-4, 30.0
p2 = 1.0e5 + F_ / A_
l2 = l1 * 1.0e5 / p2
Q.append(sq(1,
    r'圖中打氣筒的出口被封住，柱塞與出口之間的空氣柱長 30.0 cm，壓強等於大氣壓強 $1.0\times10^{5}$ Pa。柱塞的截面積為 $5.0\times10^{-4}$ m$^2$。用 40 N 的力慢慢推入柱塞，然後保持不動。忽略摩擦，温度不變。',
    r'The outlet of the pump in the figure is sealed. The air column between the plunger and the outlet is 30.0 cm long and is at atmospheric pressure $1.0\times10^{5}$ Pa. The plunger has cross-sectional area $5.0\times10^{-4}$ m$^2$. A force of 40 N slowly pushes the plunger in and then holds it still. Neglect friction; the temperature is constant.',
    [P(2, 3, r'計算打氣筒內空氣的新壓強。', r'Calculate the new pressure of the air in the pump.',
       r'$p = 1.0\times10^{5} + \dfrac{40}{5.0\times10^{-4}}$ (1M) $= ' + sci(p2, 2) + r'$ Pa (1A)',
       r'$p = 1.0\times10^{5} + \dfrac{40}{5.0\times10^{-4}}$ (1M) $= ' + sci(p2, 2) + r'$ Pa (1A)', '1M+1A'),
     P(2, 3, r'計算空氣柱的新長度。', r'Calculate the new length of the air column.',
       r'$l_2 = 30.0\times\dfrac{1.0\times10^{5}}{' + sci(p2, 2) + r'}$ (1M) $= ' + sf(l2) + r'$ cm (1A)',
       r'$l_2 = 30.0\times\dfrac{1.0\times10^{5}}{' + sci(p2, 2) + r'}$ (1M) $= ' + sf(l2) + r'$ cm (1A)', '1M+1A'),
     P(1, 2, r'為何要慢慢推入柱塞？', r'Why should the plunger be pushed in slowly?',
       r'讓空氣有時間把熱散失，使温度保持不變（波義耳定律才適用）(1)。',
       r'So that heat can escape and the temperature stays constant (for Boyle’s law to apply) (1).', '1')],
    **figs(pump_fig, '30.0 cm')))

# PS7 柴油引擎壓縮
V1, p1_, T1, V2, p2_ = 450.0, 1.0e5, 300, 30.0, 4.0e6
T2 = T1 * p2_ * V2 / (p1_ * V1)
pB = p1_ * V1 / V2
Q.append(sq(2,
    r'柴油引擎的氣缸內有 450 cm$^3$ 空氣，壓強為 $1.0\times10^{5}$ Pa，温度為 27 ' + C + r'。活塞迅速把空氣壓縮至 30 cm$^3$，此時空氣的壓強為 $4.0\times10^{6}$ Pa。假設沒有空氣漏出。',
    r'A cylinder of a diesel engine contains 450 cm$^3$ of air at $1.0\times10^{5}$ Pa and 27 ' + C + r'. The piston rapidly compresses the air to 30 cm$^3$, when the air pressure is $4.0\times10^{6}$ Pa. Assume no air leaks out.',
    [P(2, 3, r'計算壓縮後空氣的温度（以 ' + C + r' 表示）。', r'Calculate the temperature of the air after compression, in ' + C + '.',
       r'$T_2 = 300\times\dfrac{4.0\times10^{6}\times30}{1.0\times10^{5}\times450}$ (1M) $= ' + sf(T2) + r'$ K $= ' + sf(T2 - 273) + r'$ ' + C + r' (1A)',
       r'$T_2 = 300\times\dfrac{4.0\times10^{6}\times30}{1.0\times10^{5}\times450}$ (1M) $= ' + sf(T2) + r'$ K $= ' + sf(T2 - 273) + r'$ ' + C + r' (1A)', '1M+1A'),
     P(1, 2, r'若壓縮時温度不變，空氣的壓強會是多少？', r'What would the pressure be if the temperature stayed constant during the compression?',
       r'$p = 1.0\times10^{5}\times\dfrac{450}{30} = ' + sci(pB, 2) + r'$ Pa (1A)',
       r'$p = 1.0\times10^{5}\times\dfrac{450}{30} = ' + sci(pB, 2) + r'$ Pa (1A)', '1A'),
     P(2, 3, r'以分子運動解釋為何實際壓強比 (b) 的答案大。', r'In terms of molecular motion, explain why the actual pressure is greater than the answer to (b).',
       r'迅速壓縮令空氣温度上升，分子的平均動能及速率增加 (1)；分子撞擊器壁時動量改變較大，而且撞擊更頻密，故壓強比只因體積減小所得的更大 (1)。',
       r'Rapid compression raises the temperature, so the average KE and speed of the molecules increase (1). Each collision gives a larger momentum change and collisions are more frequent, so the pressure is higher than that due to the volume decrease alone (1).', '2')]))

# PS8 長方形循環
pA_, VA_, TA_ = 200, 1.0, 300
TB_ = TA_ * 3.0
TC_ = TA_ * 3.0 * 100 / 200
TD_ = TA_ * 100 / 200
def fig_ps8(L):
    def it(X, Y):
        s_ = seg(X, Y, (1, 200), (3, 200)) + seg(X, Y, (3, 200), (3, 100)) + seg(X, Y, (3, 100), (1, 100)) + seg(X, Y, (1, 100), (1, 200))
        s_ += dot(X, Y, 1, 200, 'A', 'above left') + dot(X, Y, 3, 200, 'B', 'above right') + dot(X, Y, 3, 100, 'C', 'below right') + dot(X, Y, 1, 100, 'D', 'below left')
        return s_
    return graph((0, 4, 0.5), (0, 250, 25), '$V$ / L', '$p$ / kPa', it, s=0.55, xt=2, yt=2)

Q.append(sq(2,
    r'一定質量的理想氣體經歷循環 A→B→C→D→A，如 $p$–$V$ 圖所示。氣體在 A 的温度為 300 K。',
    r'A fixed mass of ideal gas goes through the cycle A→B→C→D→A shown in the $p$–$V$ graph. The temperature of the gas at A is 300 K.',
    [P(3, 4, r'求氣體在 B、C 及 D 的温度。', r'Find the temperatures of the gas at B, C and D.',
       r'$T_B = 300\times\dfrac{3.0}{1.0} = ' + sf(TB_) + r'$ K (1)；$T_C = ' + sf(TB_) + r'\times\dfrac{100}{200} = ' + sf(TC_) + r'$ K (1)；$T_D = 300\times\dfrac{100}{200} = ' + sf(TD_) + r'$ K (1)',
       r'$T_B = 300\times\dfrac{3.0}{1.0} = ' + sf(TB_) + r'$ K (1); $T_C = ' + sf(TB_) + r'\times\dfrac{100}{200} = ' + sf(TC_) + r'$ K (1); $T_D = 300\times\dfrac{100}{200} = ' + sf(TD_) + r'$ K (1)', '3'),
     P(1, 1, r'哪一個過程是氣體在定容下冷卻？', r'Which process is the gas being cooled at constant volume?',
       r'B→C (1)', r'B→C (1)', '1'),
     P(2, 3, r'以分子運動解釋 D→A 期間氣體壓強如何增大。', r'In terms of molecular motion, explain how the gas pressure increases during D→A.',
       r'D→A 體積不變而温度上升，分子平均速率增加 (1)；分子撞擊器壁更頻密，且每次撞擊的動量改變更大，所以壓強增大 (1)。',
       r'During D→A the volume is constant and the temperature rises, so the average speed of the molecules increases (1). Molecules hit the walls more often and with a larger momentum change per collision, so the pressure increases (1).', '2')],
    **figs(fig_ps8)))

# PS9 兩室氣缸
Ltot, l0 = 40.0, 20.0
TL, TR = 400, 300
LL = Ltot * TL / (TL + TR)
LR = Ltot - LL
pf = 1.0e5 * l0 / LR
Q.append(sq(3,
    r'一個兩端封閉的水平氣缸長 40.0 cm（忽略活塞厚度），一個可自由移動的無摩擦活塞把它分為 X、Y 兩室，兩室載有同一種氣體。開始時兩室的氣體都是 300 K、$1.0\times10^{5}$ Pa，各長 20.0 cm。然後把 X 室的氣體加熱至 400 K，Y 室的氣體保持在 300 K。',
    r'A horizontal cylinder of length 40.0 cm, closed at both ends, is divided into compartments X and Y by a frictionless piston that can move freely (neglect the piston thickness). Both contain the same gas. Initially the gas in each compartment is at 300 K and $1.0\times10^{5}$ Pa, and each is 20.0 cm long. The gas in X is then heated to 400 K while the gas in Y is kept at 300 K.',
    [P(1, 2, r'解釋為何活塞再次靜止時兩室氣體的壓強相等。', r'Explain why the pressures in the two compartments are equal when the piston comes to rest again.',
       r'活塞靜止時合力為零，兩邊氣體對活塞的力相等，而兩邊面積相同，故壓強相等 (1)。',
       r'At rest the net force on the piston is zero; the forces from the two gases are equal and act on the same area, so the pressures are equal (1).', '1'),
     P(3, 4, r'求 X 室的新長度。', r'Find the new length of compartment X.',
       r'對每室 $\dfrac{pl}{T}$ 恆定，最終壓強相同：$\dfrac{l_X}{400} \cdot \dfrac{300}{l_Y} = 1$，即 $\dfrac{l_X}{l_Y} = \dfrac{400}{300}$ (1M)；$l_X + l_Y = 40.0$ (1M)；$l_X = 40.0\times\dfrac{4}{7} = ' + sf(LL) + r'$ cm (1A)',
       r'For each compartment $\dfrac{pl}{T}$ is constant and the final pressures are equal: $\dfrac{l_X}{l_Y} = \dfrac{400}{300}$ (1M); $l_X + l_Y = 40.0$ (1M); $l_X = 40.0\times\dfrac{4}{7} = ' + sf(LL) + r'$ cm (1A)', '2M+1A'),
     P(2, 3, r'求最終的壓強。', r'Find the final pressure.',
       r'Y 室定温：$p = 1.0\times10^{5}\times\dfrac{20.0}{' + sf(LR) + r'}$ (1M) $= ' + sci(pf) + r'$ Pa (1A)',
       r'Y at constant temperature: $p = 1.0\times10^{5}\times\dfrac{20.0}{' + sf(LR) + r'}$ (1M) $= ' + sci(pf) + r'$ Pa (1A)', '1M+1A')],
    **figs(hcyl, x=2.85, two=('X', 'Y'), Lc=6.0)))

# PS10 桿固定活塞
A_, pg, pa = 0.012, 2.5e5, 1.0e5
Fg, Fa = pg * A_, pa * A_
Q.append(sq(1,
    r'一個豎直氣缸開口向上，一個截面積 0.012 m$^2$ 的活塞封住一些氣體。一支桿把活塞固定（見圖）。壓強計顯示氣體的壓強為 $2.5\times10^{5}$ Pa，大氣壓強為 $1.0\times10^{5}$ Pa。忽略活塞的重量。',
    r'A vertical cylinder, open at the top, has some gas trapped by a piston of cross-sectional area 0.012 m$^2$. A rod holds the piston in place (see the figure). The pressure gauge shows that the gas pressure is $2.5\times10^{5}$ Pa. The atmospheric pressure is $1.0\times10^{5}$ Pa. Neglect the weight of the piston.',
    [P(2, 2, r'計算氣體對活塞施加的力。', r'Calculate the force exerted by the gas on the piston.',
       r'$F = pA = 2.5\times10^{5}\times0.012$ (1M) $= ' + sf(Fg, 2) + r'$ N (1A)',
       r'$F = pA = 2.5\times10^{5}\times0.012$ (1M) $= ' + sf(Fg, 2) + r'$ N (1A)', '1M+1A'),
     P(1, 2, r'計算大氣對活塞施加的力。', r'Calculate the force exerted by the atmosphere on the piston.',
       r'$1.0\times10^{5}\times0.012 = ' + sf(Fa, 2) + r'$ N (1A)', r'$1.0\times10^{5}\times0.012 = ' + sf(Fa, 2) + r'$ N (1A)', '1A'),
     P(2, 2, r'求桿對活塞施加的力的大小及方向。', r'Find the magnitude and direction of the force exerted by the rod on the piston.',
       r'$' + sf(Fg, 2) + ' - ' + sf(Fa, 2) + ' = ' + sf(Fg - Fa, 2) + r'$ N (1A)，向下 (1)',
       r'$' + sf(Fg, 2) + ' - ' + sf(Fa, 2) + ' = ' + sf(Fg - Fa, 2) + r'$ N (1A), downwards (1)', '1A+1')],
    **figs(vcyl, h=2.0, rod=True, gaugeon=True)))

# ---------- piston S ----------
m_, A_ = 0.80, 2.0e-4
p = p0 + m_ * G / A_
Q.append(s(1, 2, 3,
    r'一個豎直氣缸開口向上，以一個質量 0.80 kg、截面積 $2.0\times10^{-4}$ m$^2$ 的無摩擦活塞封住一些氣體。大氣壓強為 $1.01\times10^{5}$ Pa。計算氣體的壓強。' + gz,
    r'A vertical cylinder, open at the top, traps some gas with a frictionless piston of mass 0.80 kg and cross-sectional area $2.0\times10^{-4}$ m$^2$. The atmospheric pressure is $1.01\times10^{5}$ Pa. Calculate the pressure of the gas. ' + ge,
    r'$p = 1.01\times10^{5} + \dfrac{0.80\times9.81}{2.0\times10^{-4}}$ (1M) $= ' + sci(p) + r'$ Pa (1A)',
    r'$p = 1.01\times10^{5} + \dfrac{0.80\times9.81}{2.0\times10^{-4}}$ (1M) $= ' + sci(p) + r'$ Pa (1A)'))

V2 = 500 * 330 / 300
Q.append(s(1, 2, 3,
    r'一個水平氣缸以一個可自由移動的無摩擦活塞封住 500 cm$^3$ 空氣，温度為 300 K。空氣被加熱至 330 K。計算空氣的新體積。',
    r'A horizontal cylinder traps 500 cm$^3$ of air at 300 K with a frictionless piston that can move freely. The air is heated to 330 K. Calculate the new volume of the air.',
    r'壓強不變：$V_2 = 500\times\dfrac{330}{300}$ (1M) $= ' + sf(V2) + r'$ cm$^3$ (1A)',
    r'Constant pressure: $V_2 = 500\times\dfrac{330}{300}$ (1M) $= ' + sf(V2) + r'$ cm$^3$ (1A)'))

pg, pa, Acm = 150e3, 101e3, 50.0
m_ = (pg - pa) * Acm * 1e-4 / G
Q.append(s(2, 2, 3,
    r'一個豎直氣缸開口向上，以一個截面積 50 cm$^2$ 的無摩擦活塞封住一些氣體。氣體的壓強為 150 kPa，大氣壓強為 101 kPa。計算活塞的質量。' + gz,
    r'A vertical cylinder, open at the top, traps some gas with a frictionless piston of cross-sectional area 50 cm$^2$. The gas pressure is 150 kPa and the atmospheric pressure is 101 kPa. Calculate the mass of the piston. ' + ge,
    r'$mg = (150 - 101)\times10^{3}\times50\times10^{-4} = ' + sf((pg - pa) * Acm * 1e-4) + r'$ N (1M)；$m = ' + sf(m_) + r'$ kg (1A)',
    r'$mg = (150 - 101)\times10^{3}\times50\times10^{-4} = ' + sf((pg - pa) * Acm * 1e-4) + r'$ N (1M); $m = ' + sf(m_) + r'$ kg (1A)'))

pf = 120 * 3.0 / 2.0 * 360 / 300
Q.append(s(2, 3, 4,
    r'一定質量的氣體在 120 kPa、3.0 L、300 K。氣體先在定温下被壓縮至 2.0 L，然後在定容下被加熱至 360 K。計算氣體最終的壓強。',
    r'A fixed mass of gas is at 120 kPa, 3.0 L and 300 K. It is first compressed at constant temperature to 2.0 L, and then heated at constant volume to 360 K. Calculate the final pressure of the gas.',
    r'定温：$p = 120\times\dfrac{3.0}{2.0} = 180$ kPa (1M)；定容：$p_f = 180\times\dfrac{360}{300}$ (1M) $= ' + sf(pf) + r'$ kPa (1A)',
    r'Constant temperature: $p = 120\times\dfrac{3.0}{2.0} = 180$ kPa (1M); constant volume: $p_f = 180\times\dfrac{360}{300}$ (1M) $= ' + sf(pf) + r'$ kPa (1A)'))

mp, ma, A_, h1 = 1.0, 1.5, 5.0e-4, 10.0
p1 = p0 - mp * G / A_
p2 = p0 - (mp + ma) * G / A_
h2 = h1 * p1 / p2
Q.append(s(3, 3, 4,
    r'一個豎直氣缸開口向下，以一個質量 1.0 kg、截面積 $5.0\times10^{-4}$ m$^2$ 的無摩擦活塞封住一些氣體，活塞在氣體下面，氣柱高 10.0 cm。在活塞下慢慢掛上一個 1.5 kg 的物體，温度不變，活塞沒有掉出。計算氣柱的新高度。（大氣壓強 $= 1.01\times10^{5}$ Pa，$g = 9.81$ m s$^{-2}$）',
    r'A vertical cylinder with its open end facing down traps some gas with a frictionless piston of mass 1.0 kg and cross-sectional area $5.0\times10^{-4}$ m$^2$. The piston is below the gas and the gas column is 10.0 cm high. A 1.5 kg object is slowly hung below the piston; the temperature is unchanged and the piston does not fall out. Calculate the new height of the gas column. (atmospheric pressure $= 1.01\times10^{5}$ Pa, $g = 9.81$ m s$^{-2}$)',
    r'$p_1 = 1.01\times10^{5} - \dfrac{1.0\times9.81}{5.0\times10^{-4}} = ' + sci(p1) + r'$ Pa；$p_2 = 1.01\times10^{5} - \dfrac{2.5\times9.81}{5.0\times10^{-4}} = ' + sci(p2) + r'$ Pa (1M)；$h_2 = 10.0\times\dfrac{p_1}{p_2}$ (1M) $= ' + sf(h2) + r'$ cm (1A)',
    r'$p_1 = 1.01\times10^{5} - \dfrac{1.0\times9.81}{5.0\times10^{-4}} = ' + sci(p1) + r'$ Pa; $p_2 = 1.01\times10^{5} - \dfrac{2.5\times9.81}{5.0\times10^{-4}} = ' + sci(p2) + r'$ Pa (1M); $h_2 = 10.0\times\dfrac{p_1}{p_2}$ (1M) $= ' + sf(h2) + r'$ cm (1A)',
    **figs(vcyl, h=1.8, inv=True, hang='1.5 kg', dim='10.0 cm')))

pH = 1.0e5 * 348 / 290
Fc = (pH - 1.0e5) * 6.0e-4
Q.append(s(2, 3, 4,
    r'一個水平氣缸的右端開向大氣，活塞被夾子固定，封住 290 K、$1.0\times10^{5}$ Pa（等於大氣壓強）的空氣。活塞的截面積為 $6.0\times10^{-4}$ m$^2$。空氣被加熱至 348 K。計算夾子須對活塞施加多大的力。',
    r'A horizontal cylinder is open to the atmosphere at its right end. A clamped piston traps air at 290 K and $1.0\times10^{5}$ Pa (equal to atmospheric pressure). The piston has cross-sectional area $6.0\times10^{-4}$ m$^2$. The air is heated to 348 K. Calculate the force the clamp must exert on the piston.',
    r'$p = 1.0\times10^{5}\times\dfrac{348}{290} = ' + sci(pH, 2) + r'$ Pa (1M)；$F = (p - p_0)A = ' + sci(pH - 1e5, 2) + r'\times6.0\times10^{-4}$ (1M) $= ' + sf(Fc, 2) + r'$ N (1A)',
    r'$p = 1.0\times10^{5}\times\dfrac{348}{290} = ' + sci(pH, 2) + r'$ Pa (1M); $F = (p - p_0)A = ' + sci(pH - 1e5, 2) + r'\times6.0\times10^{-4}$ (1M) $= ' + sf(Fc, 2) + r'$ N (1A)'))

l1 = 36.0
l2 = l1 * 1.0 / 2.4
Q.append(s(2, 2, 3,
    r'打氣筒的空氣柱長 36.0 cm，壓強為 $1.0\times10^{5}$ Pa。打氣筒的活門在筒內壓強達 $2.4\times10^{5}$ Pa 時才打開，讓空氣進入輪胎。假設温度不變，柱塞須推入多少距離活門才會打開？',
    r'The air column in a pump is 36.0 cm long and at $1.0\times10^{5}$ Pa. The valve opens to let air into the tyre only when the pressure in the pump reaches $2.4\times10^{5}$ Pa. Assuming constant temperature, how far must the plunger be pushed in before the valve opens?',
    r'$l_2 = 36.0\times\dfrac{1.0}{2.4} = ' + sf(l2) + r'$ cm (1M)；推入距離 $= 36.0 - ' + sf(l2) + ' = ' + sf(l1 - l2) + r'$ cm (1A)',
    r'$l_2 = 36.0\times\dfrac{1.0}{2.4} = ' + sf(l2) + r'$ cm (1M); distance pushed in $= 36.0 - ' + sf(l2) + ' = ' + sf(l1 - l2) + r'$ cm (1A)'))

# ================= 理想氣體物態方程 ideal =================
T = 'ideal'
rz = r'（$R = 8.31$ J mol$^{-1}$ K$^{-1}$）'
re_ = r'($R = 8.31$ J mol$^{-1}$ K$^{-1}$)'
rnz = r'（$R = 8.31$ J mol$^{-1}$ K$^{-1}$，$N_A = 6.02\times10^{23}$ mol$^{-1}$）'
rne = r'($R = 8.31$ J mol$^{-1}$ K$^{-1}$, $N_A = 6.02\times10^{23}$ mol$^{-1}$)'

# I1
p, V, TT = 2.0e5, 0.025, 300
n = p * V / (R * TT)
Q.append(mc(1,
    r'一個容積為 0.025 m$^3$ 的容器載有壓強 $2.0\times10^{5}$ Pa、温度 27 ' + C + r' 的理想氣體。容器內氣體的摩爾數是多少？' + rz,
    r'A container of volume 0.025 m$^3$ holds an ideal gas at pressure $2.0\times10^{5}$ Pa and temperature 27 ' + C + r'. How many moles of gas are in the container? ' + re_,
    sf(n) + ' mol', [sf(p * V / (R * 27)) + ' mol', S(n * 1e-3) + ' mol', S(n * 1e3) + ' mol'],
    r'$n = \dfrac{pV}{RT} = \dfrac{2.0\times10^{5}\times0.025}{8.31\times300} = ' + sf(n) + r'$ mol。' + sf(p * V / (R * 27)) + r' mol 用了攝氏温度；其餘兩個是壓強或體積單位換算錯誤。',
    r'$n = \dfrac{pV}{RT} = \dfrac{2.0\times10^{5}\times0.025}{8.31\times300} = ' + sf(n) + r'$ mol. ' + sf(p * V / (R * 27)) + r' mol uses the Celsius temperature; the other two come from unit errors in pressure or volume.'))

# I2
p, V, TT = 1.0e5, 500e-6, 293
n = p * V / (R * TT)
N = n * NA
Q.append(mc(2,
    r'一個燒瓶載有 500 cm$^3$ 空氣，壓強為 $1.0\times10^{5}$ Pa，温度為 20 ' + C + r'。燒瓶內約有多少粒空氣分子？' + rnz,
    r'A flask contains 500 cm$^3$ of air at $1.0\times10^{5}$ Pa and 20 ' + C + r'. Approximately how many air molecules are in the flask? ' + rne,
    S(N), [S(p * 500 / (R * TT) * NA), S(p * V / (R * 20) * NA), S(n)],
    r'$n = \dfrac{1.0\times10^{5}\times5.00\times10^{-4}}{8.31\times293} = ' + sci(n) + r'$ mol；$N = nN_A = ' + sci(N) + r'$。$' + sci(p * 500 / (R * TT) * NA) + r'$ 沒有把 cm$^3$ 換成 m$^3$；$' + sci(p * V / (R * 20) * NA) + r'$ 用了攝氏温度；$' + sci(n) + r'$ 是摩爾數，忘了乘 $N_A$。',
    r'$n = \dfrac{1.0\times10^{5}\times5.00\times10^{-4}}{8.31\times293} = ' + sci(n) + r'$ mol; $N = nN_A = ' + sci(N) + r'$. $' + sci(p * 500 / (R * TT) * NA) + r'$ leaves the volume in cm$^3$; $' + sci(p * V / (R * 20) * NA) + r'$ uses the Celsius temperature; $' + sci(n) + r'$ is the number of moles, not multiplied by $N_A$.'))

# I3 氧氣瓶質量
p, V, TT, M = 1.5e7, 0.010, 290, 0.032
n = p * V / (R * TT)
m_ = n * M
Q.append(mc(2,
    r'一個容積 0.010 m$^3$ 的氧氣瓶載有壓強 $1.5\times10^{7}$ Pa、温度 17 ' + C + r' 的氧氣。氧氣的摩爾質量為 32 g mol$^{-1}$。瓶內氧氣的質量是多少？' + rz,
    r'An oxygen cylinder of volume 0.010 m$^3$ contains oxygen at $1.5\times10^{7}$ Pa and 17 ' + C + r'. The molar mass of oxygen is 32 g mol$^{-1}$. What is the mass of oxygen in the cylinder? ' + re_,
    sf(m_) + ' kg', [sf(p * V / (R * 17) * M) + ' kg', S(n * 32) + ' kg', sf(n * 0.016) + ' kg'],
    r'$n = \dfrac{1.5\times10^{7}\times0.010}{8.31\times290} = ' + sf(n) + r'$ mol；$m = nM = ' + sf(n) + r'\times0.032 = ' + sf(m_) + r'$ kg。' + sf(p * V / (R * 17) * M) + r' kg 用了攝氏温度；$' + sci(n * 32) + r'$ kg 是 g 沒有換成 kg；' + sf(n * 0.016) + r' kg 用了氧原子的摩爾質量。',
    r'$n = \dfrac{1.5\times10^{7}\times0.010}{8.31\times290} = ' + sf(n) + r'$ mol; $m = nM = ' + sf(n) + r'\times0.032 = ' + sf(m_) + r'$ kg. ' + sf(p * V / (R * 17) * M) + r' kg uses Celsius; $' + sci(n * 32) + r'$ kg forgets to convert g to kg; ' + sf(n * 0.016) + r' kg uses the molar mass of oxygen atoms.'))

# I4 密度
p, M = 1.01e5, 0.029
rho0 = p * M / (R * 273)
rho40 = p * M / (R * 313)
Q.append(mc(2,
    r'空氣的摩爾質量為 0.029 kg mol$^{-1}$。在壓強 $1.01\times10^{5}$ Pa、温度 40 ' + C + r' 時，空氣的密度是多少？' + rz,
    r'The molar mass of air is 0.029 kg mol$^{-1}$. What is the density of air at a pressure of $1.01\times10^{5}$ Pa and a temperature of 40 ' + C + r'? ' + re_,
    sf(rho40) + ' kg m$^{-3}$', [sf(rho0) + ' kg m$^{-3}$', sf(rho0 * 313 / 273) + ' kg m$^{-3}$', S(rho40 * 1e3) + ' kg m$^{-3}$'],
    r'取 1 m$^3$：$n = \dfrac{pV}{RT}$，$\rho = \dfrac{nM}{V} = \dfrac{pM}{RT} = \dfrac{1.01\times10^{5}\times0.029}{8.31\times313} = ' + sf(rho40) + r'$ kg m$^{-3}$。' + sf(rho0) + r' 是 0 ' + C + r' 的密度；' + sf(rho0 * 313 / 273) + r' 以為密度隨温度上升；$' + sci(rho40 * 1e3) + r'$ 是用了 g mol$^{-1}$。',
    r'For 1 m$^3$: $n = \dfrac{pV}{RT}$, so $\rho = \dfrac{nM}{V} = \dfrac{pM}{RT} = \dfrac{1.01\times10^{5}\times0.029}{8.31\times313} = ' + sf(rho40) + r'$ kg m$^{-3}$. ' + sf(rho0) + r' is the density at 0 ' + C + r'; ' + sf(rho0 * 313 / 273) + r' assumes density rises with temperature; $' + sci(rho40 * 1e3) + r'$ uses g mol$^{-1}$.'))

# I5 pV/T
p2 = 100 * 2.0 / 0.50 * 400 / 300
Q.append(mc(1,
    r'一定質量的理想氣體在 100 kPa、2.0 L、27 ' + C + r'。氣體被壓縮至 0.50 L，同時温度升至 127 ' + C + r'。氣體的新壓強是多少？',
    r'A fixed mass of ideal gas is at 100 kPa, 2.0 L and 27 ' + C + r'. It is compressed to 0.50 L while its temperature rises to 127 ' + C + r'. What is the new pressure of the gas?',
    sf(p2) + ' kPa', ['400 kPa', sf(100 * 4 * 127 / 27) + ' kPa', '300 kPa'],
    r'$p_2 = 100\times\dfrac{2.0}{0.50}\times\dfrac{400}{300} = ' + sf(p2) + r'$ kPa。400 kPa 漏了温度改變；' + sf(100 * 4 * 127 / 27) + r' kPa 用了攝氏温度；300 kPa 是温度比倒轉。',
    r'$p_2 = 100\times\dfrac{2.0}{0.50}\times\dfrac{400}{300} = ' + sf(p2) + r'$ kPa. 400 kPa ignores the temperature change; ' + sf(100 * 4 * 127 / 27) + r' kPa uses Celsius; 300 kPa inverts the temperature ratio.'))

# I6 用了多少氣體
fr = (4.0 / 6.0) * (300 / 285)
used = 1 - fr
Q.append(mc(3,
    r'一個容積固定的氣瓶在 300 K 時瓶內氣體的壓強為 $6.0\times10^{5}$ Pa。用去部分氣體後，瓶內氣體在 285 K 時的壓強為 $4.0\times10^{5}$ Pa。用去的氣體佔原有氣體的比例是多少？',
    r'A gas cylinder of fixed volume contains gas at $6.0\times10^{5}$ Pa at 300 K. After some gas has been used, the gas in the cylinder is at $4.0\times10^{5}$ Pa at 285 K. What fraction of the original gas has been used?',
    sf(used), [sf(1 / 3), sf(1 - (4 / 6) * (285 / 300)), sf(fr)],
    r'$n \propto \dfrac{p}{T}$（$V$ 不變）：$\dfrac{n_2}{n_1} = \dfrac{4.0}{6.0}\times\dfrac{300}{285} = ' + sf(fr) + r'$，用去 $1 - ' + sf(fr) + ' = ' + sf(used) + r'$。' + sf(1 / 3) + r' 忽略了温度下降；' + sf(1 - (4 / 6) * (285 / 300)) + r' 温度比倒轉；' + sf(fr) + r' 是餘下的比例。',
    r'$n \propto \dfrac{p}{T}$ ($V$ constant): $\dfrac{n_2}{n_1} = \dfrac{4.0}{6.0}\times\dfrac{300}{285} = ' + sf(fr) + r'$, so the fraction used is $1 - ' + sf(fr) + ' = ' + sf(used) + r'$. ' + sf(1 / 3) + r' ignores the temperature drop; ' + sf(1 - (4 / 6) * (285 / 300)) + r' inverts the temperature ratio; ' + sf(fr) + r' is the fraction remaining.'))

# I7 兩容器相連
pf = (350 * 1.2 + 150 * 2.8) / 4.0
Q.append(mc(2,
    r'容器 X（1.2 L）載有 350 kPa 的空氣，容器 Y（2.8 L）載有 150 kPa 的空氣，兩者温度相同。打開活栓，温度保持不變。最終的壓強是多少？',
    r'Container X (1.2 L) holds air at 350 kPa and container Y (2.8 L) holds air at 150 kPa, both at the same temperature. The tap is opened and the temperature stays constant. What is the final pressure?',
    sf(pf) + ' kPa', ['250 kPa', '500 kPa', sf(350 * 1.2 / 4.0) + ' kPa'],
    r'總摩爾數不變，$p_XV_X + p_YV_Y = p(V_X + V_Y)$：$p = \dfrac{350\times1.2 + 150\times2.8}{4.0} = ' + sf(pf) + r'$ kPa。250 kPa 是兩個壓強的簡單平均；500 kPa 是把兩個壓強相加；' + sf(350 * 1.2 / 4.0) + r' kPa 漏了 Y 原有的空氣。',
    r'The total number of moles is conserved: $p_XV_X + p_YV_Y = p(V_X + V_Y)$, so $p = \dfrac{350\times1.2 + 150\times2.8}{4.0} = ' + sf(pf) + r'$ kPa. 250 kPa is a simple average of the pressures; 500 kPa adds the two pressures; ' + sf(350 * 1.2 / 4.0) + r' kPa ignores the air originally in Y.',
    **figs(two_vessels, r'1.2 L\\350 kPa', r'2.8 L\\150 kPa')))

# I8 判斷
c, w = sts('12', '1', '2', '123')
Q.append(mc(2,
    r'考慮一定質量的理想氣體。以下哪些陳述是正確的？\par (1) 若壓強及開氏温度都加倍，體積不變。\par (2) 若體積及開氏温度都減半，壓強不變。\par (3) 若攝氏温度由 20 ' + C + r' 升至 40 ' + C + r'，而體積不變，壓強會加倍。',
    r'Consider a fixed mass of ideal gas. Which of the following statements are correct?\par (1) If both the pressure and the kelvin temperature are doubled, the volume is unchanged.\par (2) If both the volume and the kelvin temperature are halved, the pressure is unchanged.\par (3) If the Celsius temperature rises from 20 ' + C + r' to 40 ' + C + r' at constant volume, the pressure doubles.',
    c, w,
    r'由 $\dfrac{pV}{T}$ 恆定：(1) $\dfrac{(2p)V}{2T} = \dfrac{pV}{T}$，$V$ 不變，對；(2) $\dfrac{p(V/2)}{T/2} = \dfrac{pV}{T}$，$p$ 不變，對；(3) 錯：$\dfrac{p_2}{p_1} = \dfrac{313}{293} = ' + sf(313 / 293) + r'$，不是 2。',
    r'Using $\dfrac{pV}{T}$ = constant: (1) correct; (2) correct; (3) wrong: $\dfrac{p_2}{p_1} = \dfrac{313}{293} = ' + sf(313 / 293) + r'$, not 2.'))

# I9 R 單位
Q.append(mc(1,
    r'在理想氣體物態方程 $pV = nRT$ 中，普適氣體常數 $R$ 的單位是',
    r'In the ideal gas equation $pV = nRT$, the unit of the universal gas constant $R$ is',
    r'J mol$^{-1}$ K$^{-1}$', [r'J K$^{-1}$', r'Pa m$^{3}$ K$^{-1}$', r'J mol$^{-1}$'],
    r'$R = \dfrac{pV}{nT}$；Pa m$^3$ = N m$^{-2}$ m$^3$ = N m = J，故單位為 J mol$^{-1}$ K$^{-1}$。其他選項漏了 mol$^{-1}$ 或 K$^{-1}$。',
    r'$R = \dfrac{pV}{nT}$; Pa m$^3$ = N m$^{-2}$ m$^3$ = N m = J, so the unit is J mol$^{-1}$ K$^{-1}$. The other options omit mol$^{-1}$ or K$^{-1}$.'))

# I10 氦氣球
V2 = 6.0 * (100 / 50) * (250 / 300)
Q.append(mc(2,
    r'一個氦氣球在地面時體積為 6.0 m$^3$，氦氣的壓強為 100 kPa，温度為 27 ' + C + r'。氣球升至高空，氦氣的壓強降至 50 kPa，温度降至 $-23$ ' + C + r'。假設沒有氦氣漏出，氣球的體積變為多少？',
    r'A helium balloon on the ground has volume 6.0 m$^3$; the helium is at 100 kPa and 27 ' + C + r'. The balloon rises until the helium is at 50 kPa and $-23$ ' + C + r'. Assuming no helium escapes, what is the new volume of the balloon?',
    sf(V2) + ' m$^3$', ['12.0 m$^3$', sf(6.0 * 2 * 300 / 250) + ' m$^3$', sf(6.0 * 0.5 * 250 / 300) + ' m$^3$'],
    r'$V_2 = 6.0\times\dfrac{100}{50}\times\dfrac{250}{300} = ' + sf(V2) + r'$ m$^3$。12.0 m$^3$ 漏了温度下降；' + sf(6.0 * 2 * 300 / 250) + r' 是温度比倒轉；' + sf(6.0 * 0.5 * 250 / 300) + r' 是壓強比倒轉。',
    r'$V_2 = 6.0\times\dfrac{100}{50}\times\dfrac{250}{300} = ' + sf(V2) + r'$ m$^3$. 12.0 m$^3$ ignores the temperature drop; ' + sf(6.0 * 2 * 300 / 250) + r' inverts the temperature ratio; ' + sf(6.0 * 0.5 * 250 / 300) + r' inverts the pressure ratio.'))

# I11 打氣入輪胎
V, TT = 0.020, 290
dn = 1.0e5 * V / (R * TT)
Q.append(mc(2,
    r'一個輪胎的容積為 0.020 m$^3$（假設不變）。在 17 ' + C + r' 下把空氣打入輪胎，胎內空氣的壓強由 200 kPa 升至 300 kPa，温度不變。打入了多少摩爾空氣？' + rz,
    r'A tyre has a volume of 0.020 m$^3$ (assumed constant). Air is pumped into it at 17 ' + C + r' and the pressure rises from 200 kPa to 300 kPa at constant temperature. How many moles of air have been pumped in? ' + re_,
    sf(dn) + ' mol', [sf(3 * dn) + ' mol', sf(2 * dn) + ' mol', sf(1.0e5 * V / (R * 17)) + ' mol'],
    r'$\Delta n = \dfrac{\Delta p\,V}{RT} = \dfrac{1.0\times10^{5}\times0.020}{8.31\times290} = ' + sf(dn) + r'$ mol。' + sf(3 * dn) + r' 是最終總摩爾數；' + sf(2 * dn) + r' 是原有摩爾數；' + sf(1.0e5 * V / (R * 17)) + r' 用了攝氏温度。',
    r'$\Delta n = \dfrac{\Delta p\,V}{RT} = \dfrac{1.0\times10^{5}\times0.020}{8.31\times290} = ' + sf(dn) + r'$ mol. ' + sf(3 * dn) + r' is the final total; ' + sf(2 * dn) + r' is the original amount; ' + sf(1.0e5 * V / (R * 17)) + r' uses Celsius.'))

# I12 pV–T 圖
def fig_i12(L):
    def it(X, Y):
        s_ = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(0), Y(0), X(400), Y(2000))
        s_ += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(0), Y(0), X(400), Y(1000))
        s_ += r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {X};' % (X(400), Y(2000))
        s_ += r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {Y};' % (X(400), Y(1000))
        return s_
    return graph((0, 400, 25), (0, 2000, 125), '$T$ / K', '$pV$ / J', it, s=0.35, xt=4, yt=4)

nX = 1500 / (R * 300)
Q.append(mc(3,
    r'圖中線 X 及 Y 顯示兩份理想氣體的 $pV$ 隨開氏温度 $T$ 的變化。氣體 X 有多少摩爾？' + rz,
    r'Lines X and Y in the graph show how $pV$ varies with kelvin temperature $T$ for two samples of ideal gas. How many moles are there in sample X? ' + re_,
    sf(nX) + ' mol', [sf(nX / 2) + ' mol', sf(1500 / 300) + ' mol', sf(1500 / 300 * R) + ' mol'],
    r'$pV = nRT$，斜率 $= nR$。線 X 經過 (300 K, 1500 J)：斜率 $= 5.00$ J K$^{-1}$，$n = \dfrac{5.00}{8.31} = ' + sf(nX) + r'$ mol。' + sf(nX / 2) + r' mol 是 Y；5.00 mol 忘了除以 $R$；' + sf(1500 / 300 * R) + r' mol 乘了 $R$。',
    r'$pV = nRT$, so the slope is $nR$. Line X passes through (300 K, 1500 J): slope $= 5.00$ J K$^{-1}$, $n = \dfrac{5.00}{8.31} = ' + sf(nX) + r'$ mol. ' + sf(nX / 2) + r' mol is for Y; 5.00 mol forgets to divide by $R$; ' + sf(1500 / 300 * R) + r' mol multiplies by $R$.',
    **figs(fig_i12)))

# I13 判斷：He 與 O2
c, w = sts('13', '1', '12', '123')
Q.append(mc(1,
    r'兩個相同的密封容器分別載有 1.0 mol 氦氣及 1.0 mol 氧氣，兩者温度相同。以下哪些陳述是正確的？\par (1) 兩者的壓強相同。\par (2) 兩者的質量相同。\par (3) 兩者的分子數目相同。',
    r'Two identical sealed containers hold 1.0 mol of helium and 1.0 mol of oxygen respectively, at the same temperature. Which of the following statements are correct?\par (1) They have the same pressure.\par (2) They have the same mass.\par (3) They have the same number of molecules.',
    c, w,
    r'$p = \dfrac{nRT}{V}$，$n$、$T$、$V$ 相同，壓強相同；分子數 $= nN_A$ 相同。兩種氣體的摩爾質量不同，所以質量不同。',
    r'$p = \dfrac{nRT}{V}$ with equal $n$, $T$ and $V$, so the pressures are equal; the number of molecules $nN_A$ is the same. The molar masses differ, so the masses differ.'))

# I14 放走部分氣體
Q.append(mc(2,
    r'一個剛性容器內的氣體由 300 K 加熱至 400 K。加熱時打開一個活門讓部分氣體逸出，使容器內的壓強保持不變。逸出的氣體佔原有氣體的比例是多少？',
    r'The gas in a rigid container is heated from 300 K to 400 K. During heating a valve lets some gas escape so that the pressure in the container stays constant. What fraction of the original gas escapes?',
    r'$\tfrac14$', [r'$\tfrac34$', r'$\tfrac13$', '0'],
    r'$p$、$V$ 不變，$nT$ 不變：$n_2 = n_1\times\dfrac{300}{400} = \tfrac34 n_1$，逸出 $n_1 - \tfrac34 n_1 = \tfrac14 n_1$，即原有氣體的 $\tfrac14$。$\tfrac34$ 是餘下的比例。$\tfrac13$ 是誤以為「温度升高 $\dfrac{400-300}{300} = \tfrac13$，所以逸出 $\tfrac13$」：若原有氣體在 400 K 下保持同一壓強，體積會由 $V$ 脹至 $\tfrac43 V$，多出的 $\tfrac13 V$ 被推出容器；但這 $\tfrac13 V$ 佔全部 $\tfrac43 V$ 的 $\dfrac{1/3}{4/3} = \tfrac14$，所以逸出的是原有氣體的 $\tfrac14$。$\tfrac13$ 其實是逸出氣體與餘下氣體之比（$\tfrac14 \div \tfrac34$），不是與原有氣體之比。',
    r'With $p$ and $V$ constant, $nT$ is constant: $n_2 = n_1\times\dfrac{300}{400} = \tfrac34 n_1$, so $n_1 - \tfrac34 n_1 = \tfrac14 n_1$ escapes, i.e. $\tfrac14$ of the original gas. $\tfrac34$ is the fraction remaining. $\tfrac13$ comes from thinking that the temperature rises by $\dfrac{400-300}{300} = \tfrac13$, so $\tfrac13$ escapes. At 400 K and the same pressure the original gas would occupy $\tfrac43 V$, and the extra $\tfrac13 V$ is pushed out; but this is $\dfrac{1/3}{4/3} = \tfrac14$ of the whole $\tfrac43 V$, so $\tfrac14$ of the original gas escapes. $\tfrac13$ is in fact the ratio of the escaped gas to the remaining gas ($\tfrac14 \div \tfrac34$), not to the original gas.'))

# I15 每立方米分子數
nd = 1.01e5 * NA / (R * 373)
Q.append(mc(2,
    r'在 100 ' + C + r' 及 $1.01\times10^{5}$ Pa 下，每立方米理想氣體約含多少粒分子？' + rnz,
    r'At 100 ' + C + r' and $1.01\times10^{5}$ Pa, approximately how many molecules are there in each cubic metre of an ideal gas? ' + rne,
    S(nd), [sf(nd / NA), S(nd * 1e-3), S(1.01e5 * NA / (R * 100))],
    r'$\dfrac{N}{V} = \dfrac{pN_A}{RT} = \dfrac{1.01\times10^{5}\times6.02\times10^{23}}{8.31\times373} = ' + sci(nd) + r'$ m$^{-3}$。' + sf(nd / NA) + r' 是每立方米的摩爾數；$' + sci(nd * 1e-3) + r'$ 是每升的分子數；$' + sci(1.01e5 * NA / (R * 100)) + r'$ 用了攝氏温度 100。',
    r'$\dfrac{N}{V} = \dfrac{pN_A}{RT} = \dfrac{1.01\times10^{5}\times6.02\times10^{23}}{8.31\times373} = ' + sci(nd) + r'$ m$^{-3}$. ' + sf(nd / NA) + r' is moles per cubic metre; $' + sci(nd * 1e-3) + r'$ is molecules per litre; $' + sci(1.01e5 * NA / (R * 100)) + r'$ uses the Celsius temperature 100.'))

# I16 一半氣體被抽走及加熱
Q.append(mc(2,
    r'一個剛性密封容器內的理想氣體在 300 K。抽走一半氣體後，把餘下的氣體加熱至 450 K。最終壓強與原來壓強之比是多少？',
    r'An ideal gas in a sealed rigid container is at 300 K. Half of the gas is removed and the remaining gas is heated to 450 K. What is the ratio of the final pressure to the original pressure?',
    '0.75', ['3.0', '1.5', '0.33'],
    r'$p \propto nT$：$\dfrac{p_2}{p_1} = \dfrac12\times\dfrac{450}{300} = 0.75$。1.5 漏了抽走一半；3.0 把 $n$ 的比例乘錯方向；0.33 是温度比倒轉。',
    r'$p \propto nT$: $\dfrac{p_2}{p_1} = \dfrac12\times\dfrac{450}{300} = 0.75$. 1.5 forgets that half the gas is removed; 3.0 multiplies by 2 instead of ½; 0.33 inverts the temperature ratio.'))

# I17 不同温度兩容器相連
nx = 200 * 1.0 / 400
ny = 100 * 2.0 / 300
pf = (nx + ny) * 300 / 3.0
Q.append(mc(3,
    r'容器 X（1.0 L）載有 200 kPa、400 K 的空氣；容器 Y（2.0 L）載有 100 kPa、300 K 的空氣。用細管把兩者連接，最後全部空氣的温度都變為 300 K。最終的壓強是多少？',
    r'Container X (1.0 L) holds air at 200 kPa and 400 K; container Y (2.0 L) holds air at 100 kPa and 300 K. They are joined by a narrow tube and finally all the air is at 300 K. What is the final pressure?',
    sf(pf) + ' kPa', [sf(400 / 3) + ' kPa', '150 kPa', sf((nx + ny) * 400 / 3.0) + ' kPa'],
    r'$\dfrac{pV}{T}$ 與摩爾數成正比：$\dfrac{200\times1.0}{400} + \dfrac{100\times2.0}{300} = \dfrac{p\times3.0}{300}$，$p = ' + sf(pf) + r'$ kPa。' + sf(400 / 3) + r' kPa 忽略了 X 的温度不同；150 kPa 是壓強平均；' + sf((nx + ny) * 400 / 3.0) + r' kPa 用錯了最終温度。',
    r'$\dfrac{pV}{T}$ is proportional to the number of moles: $\dfrac{200\times1.0}{400} + \dfrac{100\times2.0}{300} = \dfrac{p\times3.0}{300}$, so $p = ' + sf(pf) + r'$ kPa. ' + sf(400 / 3) + r' kPa ignores the different temperature of X; 150 kPa averages the pressures; ' + sf((nx + ny) * 400 / 3.0) + r' kPa uses the wrong final temperature.'))

# ---------- ideal SQ ----------
# IS1 潛水氣瓶
V, p, TT, M = 0.015, 1.8e7, 295, 0.029
n = p * V / (R * TT)
m_ = n * M
Vfree = V * (p - 3.0e5) / 3.0e5
Q.append(sq(3,
    r'一個潛水氣瓶的容積為 0.015 m$^3$，載有壓強 $1.8\times10^{7}$ Pa、温度 22 ' + C + r' 的壓縮空氣。空氣的摩爾質量為 0.029 kg mol$^{-1}$。' + rz,
    r'A diving cylinder of volume 0.015 m$^3$ contains compressed air at $1.8\times10^{7}$ Pa and 22 ' + C + r'. The molar mass of air is 0.029 kg mol$^{-1}$. ' + re_,
    [P(2, 3, r'計算瓶內空氣的摩爾數。', r'Calculate the number of moles of air in the cylinder.',
       r'$n = \dfrac{1.8\times10^{7}\times0.015}{8.31\times295}$ (1M) $= ' + sf(n) + r'$ mol (1A)',
       r'$n = \dfrac{1.8\times10^{7}\times0.015}{8.31\times295}$ (1M) $= ' + sf(n) + r'$ mol (1A)', '1M+1A'),
     P(1, 2, r'計算瓶內空氣的質量。', r'Calculate the mass of air in the cylinder.',
       r'$m = ' + sf(n) + r'\times0.029 = ' + sf(m_) + r'$ kg (1A)', r'$m = ' + sf(n) + r'\times0.029 = ' + sf(m_) + r'$ kg (1A)', '1A'),
     P(3, 4, r'潛水員在水下吸入壓強為 $3.0\times10^{5}$ Pa、温度為 22 ' + C + r' 的空氣。當瓶內壓強降至 $3.0\times10^{5}$ Pa 時便不能再供氣。計算潛水員可吸入的空氣在 $3.0\times10^{5}$ Pa 下的體積。', r'Under water the diver breathes air at $3.0\times10^{5}$ Pa and 22 ' + C + r'. The cylinder can no longer supply air once its pressure falls to $3.0\times10^{5}$ Pa. Calculate the volume, at $3.0\times10^{5}$ Pa, of the air available to the diver.',
       r'可用的空氣 $\propto (p_1 - p_2)V$ (1M)；温度相同：$V_{\text{用}} = \dfrac{(1.8\times10^{7} - 3.0\times10^{5})\times0.015}{3.0\times10^{5}}$ (1M) $= ' + sf(Vfree) + r'$ m$^3$ (1A)',
       r'Usable air $\propto (p_1 - p_2)V$ (1M); at the same temperature, $V_{\text{used}} = \dfrac{(1.8\times10^{7} - 3.0\times10^{5})\times0.015}{3.0\times10^{5}}$ (1M) $= ' + sf(Vfree) + r'$ m$^3$ (1A)', '2M+1A'),
     P(1, 2, r'以分子運動解釋為何用氣時瓶內壓強下降（温度不變）。', r'In terms of molecular motion, explain why the pressure in the cylinder falls as air is used (at constant temperature).',
       r'瓶內分子數目減少，分子每秒撞擊單位面積瓶壁的次數減少，故壓強下降 (1)。',
       r'There are fewer molecules in the cylinder, so there are fewer collisions per second on each unit area of the wall and the pressure falls (1).', '1')]))

# IS2 燒瓶
V, p, T1, T2 = 250e-6, 1.01e5, 293, 353
n = p * V / (R * T1)
N = n * NA
p2 = p * T2 / T1


def fig_is2(L):
    t = {'zh': ('空氣', '塞子', '燒瓶'), 'en': ('air', 'stopper', 'flask')}[L]
    s_ = PIC
    s_ += r'\draw[thick,fill=gray!8] (0,1.0) circle (1.0);'
    s_ += r'\fill[gray!8] (-0.22,1.8) rectangle (0.22,2.8);'
    s_ += r'\draw[thick] (-0.22,1.97) -- (-0.22,2.8) (0.22,1.97) -- (0.22,2.8);'
    s_ += r'\draw[thick,fill=gray!55] (-0.28,2.6) -- (0.28,2.6) -- (0.24,3.1) -- (-0.24,3.1) -- cycle;'
    s_ += r'\node at (0,1.0) {%s};' % t[0]
    s_ += r'\draw[thin] (0.26,2.85) -- (0.9,3.1) node[right] {%s};' % t[1]
    s_ += r'\draw[thin] (0.85,0.5) -- (1.4,0.3) node[right] {%s};' % t[2]
    s_ += r'\node[below,inner sep=3pt] at (0,0) {250 cm$^3$};'
    return s_ + END


Q.append(sq(1,
    r'一個燒瓶載有 250 cm$^3$ 空氣，在 20 ' + C + r' 時壓強為 $1.01\times10^{5}$ Pa，然後用塞子塞緊，如圖所示。' + rnz,
    r'A flask contains 250 cm$^3$ of air at $1.01\times10^{5}$ Pa and 20 ' + C + r'. It is then closed with a stopper, as shown. ' + rne,
    [P(2, 3, r'計算燒瓶內空氣的摩爾數。', r'Calculate the number of moles of air in the flask.',
       r'$n = \dfrac{1.01\times10^{5}\times2.50\times10^{-4}}{8.31\times293}$ (1M) $= ' + sci(n) + r'$ mol (1A)',
       r'$n = \dfrac{1.01\times10^{5}\times2.50\times10^{-4}}{8.31\times293}$ (1M) $= ' + sci(n) + r'$ mol (1A)', '1M+1A'),
     P(1, 2, r'計算燒瓶內空氣分子的數目。', r'Calculate the number of air molecules in the flask.',
       r'$N = nN_A = ' + sci(N) + r'$ (1A)', r'$N = nN_A = ' + sci(N) + r'$ (1A)', '1A'),
     P(2, 3, r'燒瓶被放入 80 ' + C + r' 的熱水中，塞子沒有鬆脫。計算瓶內空氣的新壓強。', r'The flask is placed in hot water at 80 ' + C + r' and the stopper stays in place. Calculate the new pressure of the air.',
       r'$p_2 = 1.01\times10^{5}\times\dfrac{353}{293}$ (1M) $= ' + sci(p2) + r'$ Pa (1A)',
       r'$p_2 = 1.01\times10^{5}\times\dfrac{353}{293}$ (1M) $= ' + sci(p2) + r'$ Pa (1A)', '1M+1A')],
    **figs(fig_is2)))

# IS3 數據表求 n
Vc, n_true = 2.0e-3, 0.10
Ts = [280, 320, 360, 400]
ps = [round(n_true * R * t_ / Vc / 1e3) for t_ in Ts]   # kPa，整數
ratio = [pp / t_ for pp, t_ in zip(ps, Ts)]
rmean = sum(ratio) / 4
n_est = rmean * 1e3 * Vc / R
p450 = rmean * 450


def fig_is3(L):
    h = {'zh': ('温度 $T$ / K', '壓強 $p$ / kPa'), 'en': ('temperature $T$ / K', 'pressure $p$ / kPa')}[L]
    return table([(h[0], [str(t_) for t_ in Ts]), (h[1], [str(pp) for pp in ps])], hw=3.2, cw=1.2)


Q.append(sq(2,
    r'一名學生把一定質量的氣體封在一個容積 $2.0\times10^{-3}$ m$^3$ 的剛性容器內，量度不同温度時的壓強，結果如下表。' + rz,
    r'A student seals a fixed mass of gas in a rigid container of volume $2.0\times10^{-3}$ m$^3$ and measures its pressure at different temperatures. The results are shown in the table. ' + re_,
    [P(2, 3, r'利用表中數據，說明 $p$ 與 $T$ 成正比。', r'Use the data to show that $p$ is directly proportional to $T$.',
       r'計算 $p/T$：' + '、'.join(sf(x) for x in ratio) + r' kPa K$^{-1}$ (1)；各值大致相同，故 $p \propto T$ (1)。',
       r'Calculate $p/T$: ' + ', '.join(sf(x) for x in ratio) + r' kPa K$^{-1}$ (1); the values are nearly the same, so $p \propto T$ (1).', '2'),
     P(2, 3, r'求容器內氣體的摩爾數。', r'Find the number of moles of gas in the container.',
       r'$n = \dfrac{pV}{RT} = \dfrac{' + sf(rmean) + r'\times10^{3}\times2.0\times10^{-3}}{8.31}$ (1M) $= ' + sf(n_est, 2) + r'$ mol (1A)',
       r'$n = \dfrac{pV}{RT} = \dfrac{' + sf(rmean) + r'\times10^{3}\times2.0\times10^{-3}}{8.31}$ (1M) $= ' + sf(n_est, 2) + r'$ mol (1A)', '1M+1A'),
     P(1, 2, r'預測氣體在 450 K 時的壓強。', r'Predict the pressure of the gas at 450 K.',
       r'$p = ' + sf(rmean) + r'\times450 \approx ' + sf(p450) + r'$ kPa (1A)', r'$p = ' + sf(rmean) + r'\times450 \approx ' + sf(p450) + r'$ kPa (1A)', '1A'),
     P(1, 2, r'寫出一項確保量度準確的做法。', r'State one practice that makes the measurements accurate.',
       r'每次讀數前等待氣體與水浴達到相同温度／攪拌水浴／確保容器密封不漏氣（任何一項）(1)',
       r'Wait for the gas to reach the temperature of the bath before each reading / stir the bath / make sure the container does not leak (any one) (1)', '1')],
    **figs(fig_is3)))

# IS4 氣瓶漏氣
V = 0.050
p1, T1, T2, p2m = 6.0e5, 300, 320, 5.4e5
pexp = p1 * T2 / T1
n1 = p1 * V / (R * T1)
n2 = p2m * V / (R * T2)


def fig_is4(L):
    h = {'zh': ('', '早上', '下午', '壓強計讀數 / Pa', '温度 / K'), 'en': ('', 'morning', 'afternoon', 'gauge reading / Pa', 'temperature / K')}[L]
    return table([(h[0], [h[1], h[2]]), (h[3], [S(p1, 2), S(p2m, 2)]), (h[4], ['300', '320'])], hw=3.4, cw=1.9)


Q.append(sq(3,
    r'一個容積 0.050 m$^3$ 的剛性氣瓶放在室外。下表是某天早上及下午氣瓶的壓強計讀數（瓶內氣體的壓強）及氣體温度。' + rz,
    r'A rigid gas cylinder of volume 0.050 m$^3$ is kept outdoors. The table shows the gauge readings (pressure of the gas inside) and the gas temperatures one morning and afternoon. ' + re_,
    [P(2, 3, r'若氣瓶沒有漏氣，下午的壓強應該是多少？', r'If the cylinder did not leak, what should the afternoon pressure be?',
       r'$p = 6.0\times10^{5}\times\dfrac{320}{300}$ (1M) $= ' + sci(pexp) + r'$ Pa (1A)',
       r'$p = 6.0\times10^{5}\times\dfrac{320}{300}$ (1M) $= ' + sci(pexp) + r'$ Pa (1A)', '1M+1A'),
     P(3, 4, r'計算漏出了多少摩爾氣體。', r'Calculate the number of moles of gas that leaked out.',
       r'$n_1 = \dfrac{6.0\times10^{5}\times0.050}{8.31\times300} = ' + sf(n1) + r'$ mol (1M)；$n_2 = \dfrac{5.4\times10^{5}\times0.050}{8.31\times320} = ' + sf(n2) + r'$ mol (1M)；漏出 $' + sf(n1 - n2) + r'$ mol (1A)',
       r'$n_1 = \dfrac{6.0\times10^{5}\times0.050}{8.31\times300} = ' + sf(n1) + r'$ mol (1M); $n_2 = \dfrac{5.4\times10^{5}\times0.050}{8.31\times320} = ' + sf(n2) + r'$ mol (1M); leaked $' + sf(n1 - n2) + r'$ mol (1A)', '2M+1A'),
     P(1, 2, r'一名學生說：「下午壓強下降了 $0.6\times10^{5}$ Pa，所以漏出了十分之一的氣體。」指出他的錯誤。', r'A student says, “The pressure fell by $0.6\times10^{5}$ Pa, so one tenth of the gas leaked out.” Point out his mistake.',
       r'他忽略了温度上升：沒有漏氣時壓強應上升，所以漏出的比例大於十分之一（約 ' + sf((n1 - n2) / n1, 2) + r'）(1)。',
       r'He ignored the temperature rise: without leakage the pressure would have risen, so more than one tenth leaked (about ' + sf((n1 - n2) / n1, 2) + r') (1).', '1')],
    **figs(fig_is4)))

# IS5 房間空氣
Vr = 5.0 * 4.0 * 3.0
p, M = 1.01e5, 0.029
n1 = p * Vr / (R * 298)
m1 = n1 * M
n2 = p * Vr / (R * 308)
m2 = n2 * M
dm = float(sf(m1)) - float(sf(m2))
Q.append(sq(2,
    r'一個房間長 5.0 m、闊 4.0 m、高 3.0 m，房內空氣的壓強為 $1.01\times10^{5}$ Pa，温度為 25 ' + C + r'。空氣的摩爾質量為 0.029 kg mol$^{-1}$。' + rz,
    r'A room is 5.0 m long, 4.0 m wide and 3.0 m high. The air in it is at $1.01\times10^{5}$ Pa and 25 ' + C + r'. The molar mass of air is 0.029 kg mol$^{-1}$. ' + re_,
    [P(2, 3, r'計算房內空氣的摩爾數。', r'Calculate the number of moles of air in the room.',
       r'$n = \dfrac{1.01\times10^{5}\times60}{8.31\times298}$ (1M) $= ' + sci(n1) + r'$ mol (1A)',
       r'$n = \dfrac{1.01\times10^{5}\times60}{8.31\times298}$ (1M) $= ' + sci(n1) + r'$ mol (1A)', '1M+1A'),
     P(1, 2, r'計算房內空氣的質量。', r'Calculate the mass of air in the room.',
       r'$m = ' + sci(n1) + r'\times0.029 = ' + sf(m1) + r'$ kg (1A)', r'$m = ' + sci(n1) + r'\times0.029 = ' + sf(m1) + r'$ kg (1A)', '1A'),
     P(2, 3, r'窗戶打開，房內空氣的壓強保持不變。房內温度升至 35 ' + C + r'。計算有多少千克空氣離開房間。', r'The window is open so the air pressure in the room stays the same. The room temperature rises to 35 ' + C + r'. Calculate the mass of air that leaves the room.',
       r'$n_2 = \dfrac{1.01\times10^{5}\times60}{8.31\times308} = ' + sci(n2) + r'$ mol，$m_2 = ' + sci(n2) + r'\times0.029 = ' + sf(m2) + r'$ kg (1M)；$\Delta m = ' + sf(m1) + ' - ' + sf(m2) + ' = ' + '%.1f' % dm + r'$ kg（接受 2.30–2.32 kg）(1A)',
       r'$n_2 = \dfrac{1.01\times10^{5}\times60}{8.31\times308} = ' + sci(n2) + r'$ mol, $m_2 = ' + sci(n2) + r'\times0.029 = ' + sf(m2) + r'$ kg (1M); $\Delta m = ' + sf(m1) + ' - ' + sf(m2) + ' = ' + '%.1f' % dm + r'$ kg (accept 2.30–2.32 kg) (1A)', '1M+1A')],
    **figs(box_room, '5.0 m', '4.0 m', '3.0 m')))

# IS6 熱氣球
Vb, p, M = 3000.0, 1.0e5, 0.029
m_in = p * Vb * M / (R * 360)
m_out = p * Vb * M / (R * 285)
Q.append(sq(2,
    r'一個熱氣球的氣囊容積為 3000 m$^3$，底部開口，所以囊內空氣的壓強等於大氣壓強 $1.0\times10^{5}$ Pa。囊外空氣的温度為 12 ' + C + r'，囊內空氣被加熱至 87 ' + C + r'。空氣的摩爾質量為 0.029 kg mol$^{-1}$。' + rz,
    r'The envelope of a hot-air balloon has volume 3000 m$^3$ and is open at the bottom, so the air inside is at atmospheric pressure $1.0\times10^{5}$ Pa. The outside air is at 12 ' + C + r' and the air inside is heated to 87 ' + C + r'. The molar mass of air is 0.029 kg mol$^{-1}$. ' + re_,
    [P(2, 3, r'計算氣囊內 87 ' + C + r' 空氣的質量。', r'Calculate the mass of the air at 87 ' + C + r' inside the envelope.',
       r'$m = \dfrac{pVM}{RT} = \dfrac{1.0\times10^{5}\times3000\times0.029}{8.31\times360}$ (1M) $= ' + sf(m_in) + r'$ kg (1A)',
       r'$m = \dfrac{pVM}{RT} = \dfrac{1.0\times10^{5}\times3000\times0.029}{8.31\times360}$ (1M) $= ' + sf(m_in) + r'$ kg (1A)', '1M+1A'),
     P(1, 2, r'若氣囊內是 12 ' + C + r' 的空氣，其質量是多少？', r'What would the mass of the air in the envelope be at 12 ' + C + r'?',
       r'$' + sf(m_in) + r'\times\dfrac{360}{285} = ' + sf(m_out) + r'$ kg（接受 3670–3680 kg）(1A)', r'$' + sf(m_in) + r'\times\dfrac{360}{285} = ' + sf(m_out) + r'$ kg (accept 3670–3680 kg) (1A)', '1A'),
     P(2, 3, r'解釋為何加熱囊內空氣會減少囊內空氣的質量。', r'Explain why heating the air in the envelope reduces the mass of air inside it.',
       r'壓強及體積不變，由 $pV = nRT$，$T$ 上升時 $n$ 必須減少 (1)；部分空氣由底部開口被推出，囊內空氣的質量（密度）減少 (1)。',
       r'With $p$ and $V$ constant, $pV = nRT$ requires $n$ to fall as $T$ rises (1); some air is pushed out through the opening, so the mass (density) of the air inside decreases (1).', '2')]))

# IS7 兩燒瓶相連，一冷一熱
V = 300e-6
p0_ = 1.0e5
ntot = 2 * p0_ * V / (R * 290)
pf = 2 * p0_ / (290 * (1 / 273 + 1 / 353))
Q.append(sq(3,
    r'兩個容積各為 300 cm$^3$ 的燒瓶 A 及 B 以一條細管相連（細管容積可忽略）。開始時兩瓶內空氣的温度都是 290 K，壓強為 $1.0\times10^{5}$ Pa。然後把燒瓶 A 放入冰水（273 K），燒瓶 B 放入 80 ' + C + r' 的熱水（353 K），如圖所示。' + rz,
    r'Two flasks A and B, each of volume 300 cm$^3$, are connected by a narrow tube of negligible volume. Initially the air in both is at 290 K and $1.0\times10^{5}$ Pa. Flask A is then put into ice water (273 K) and flask B into hot water at 80 ' + C + r' (353 K), as shown. ' + re_,
    [P(2, 3, r'計算兩瓶內空氣的總摩爾數。', r'Calculate the total number of moles of air in the two flasks.',
       r'$n = \dfrac{1.0\times10^{5}\times6.0\times10^{-4}}{8.31\times290}$ (1M) $= ' + sci(ntot) + r'$ mol (1A)',
       r'$n = \dfrac{1.0\times10^{5}\times6.0\times10^{-4}}{8.31\times290}$ (1M) $= ' + sci(ntot) + r'$ mol (1A)', '1M+1A'),
     P(1, 2, r'解釋為何最後兩瓶內空氣的壓強相同。', r'Explain why the air in the two flasks finally has the same pressure.',
       r'兩瓶相通；若壓強不同，空氣會由高壓流向低壓，直至壓強相等 (1)。',
       r'The flasks are connected; if the pressures differed, air would flow from high to low pressure until they were equal (1).', '1'),
     P(3, 4, r'計算最終的壓強。', r'Calculate the final pressure.',
       r'$n_A + n_B = n$：$\dfrac{pV}{R(273)} + \dfrac{pV}{R(353)} = \dfrac{2p_0V}{R(290)}$ (1M)；$p = \dfrac{2\times1.0\times10^{5}}{290\left(\dfrac{1}{273} + \dfrac{1}{353}\right)}$ (1M) $= ' + sci(pf) + r'$ Pa (1A)',
       r'$n_A + n_B = n$: $\dfrac{pV}{R(273)} + \dfrac{pV}{R(353)} = \dfrac{2p_0V}{R(290)}$ (1M); $p = \dfrac{2\times1.0\times10^{5}}{290\left(\dfrac{1}{273} + \dfrac{1}{353}\right)}$ (1M) $= ' + sci(pf) + r'$ Pa (1A)', '2M+1A'),
     P(1, 2, r'哪一個燒瓶內的空氣較多？', r'Which flask contains more air?',
       r'燒瓶 A（壓強、體積相同，温度較低，$n \propto 1/T$）(1)',
       r'Flask A (same pressure and volume but lower temperature; $n \propto 1/T$) (1)', '1')],
    **figs(two_flasks)))

# IS8 V–T 圖求 n
nH = 1.0e5 * 2.5e-3 / (R * 300)
mH = nH * 0.004


def fig_is8(L):
    def it(X, Y):
        s_ = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(0), Y(0), X(400), Y(400 * 2.5 / 300))
        s_ += dot(X, Y, 300, 2.5)
        return s_
    return graph((0, 400, 25), (0, 4.0, 0.25), '$T$ / K', r'$V$ / $10^{-3}$ m$^3$', it, s=0.35, xt=4, yt=4, yfmt='%.1f')


Q.append(sq(2,
    r'圖中顯示一定質量的氦氣在恆定壓強 $1.0\times10^{5}$ Pa 下，體積 $V$ 隨開氏温度 $T$ 的變化。氦的摩爾質量為 0.0040 kg mol$^{-1}$。' + rz,
    r'The graph shows how the volume $V$ of a fixed mass of helium varies with kelvin temperature $T$ at a constant pressure of $1.0\times10^{5}$ Pa. The molar mass of helium is 0.0040 kg mol$^{-1}$. ' + re_,
    [P(2, 3, r'利用圖線的斜率，求氦氣的摩爾數。', r'Use the slope of the graph to find the number of moles of helium.',
       r'斜率 $= \dfrac{2.5\times10^{-3}}{300} = \dfrac{nR}{p}$ (1M)；$n = \dfrac{1.0\times10^{5}\times2.5\times10^{-3}}{8.31\times300} = ' + sf(nH) + r'$ mol (1A)',
       r'Slope $= \dfrac{2.5\times10^{-3}}{300} = \dfrac{nR}{p}$ (1M); $n = \dfrac{1.0\times10^{5}\times2.5\times10^{-3}}{8.31\times300} = ' + sf(nH) + r'$ mol (1A)', '1M+1A'),
     P(1, 2, r'計算氦氣的質量。', r'Calculate the mass of the helium.',
       r'$m = ' + sf(nH) + r'\times0.0040 = ' + sci(mH, 2) + r'$ kg (1A)', r'$m = ' + sf(nH) + r'\times0.0040 = ' + sci(mH, 2) + r'$ kg (1A)', '1A'),
     P(2, 2, r'若壓強保持在 $2.0\times10^{5}$ Pa 重做實驗，圖線會有甚麼不同？解釋你的答案。', r'If the experiment is repeated at a constant pressure of $2.0\times10^{5}$ Pa, how would the graph differ? Explain.',
       r'仍是穿過原點的直線，但斜率減半 (1)；斜率 $= nR/p$，$p$ 加倍 (1)。',
       r'Still a straight line through the origin, but with half the slope (1); slope $= nR/p$ and $p$ is doubled (1).', '2')],
    **figs(fig_is8)))

# IS9 露營氣罐
V = 0.40e-3
n = 4.0e5 * V / (R * 300)
Q.append(sq(1,
    r'一個露營用的密封氣罐容積為 0.40 L，罐內氣體的壓強為 $4.0\times10^{5}$ Pa，温度為 27 ' + C + r'。' + rnz,
    r'A sealed camping gas canister has volume 0.40 L. The gas inside is at $4.0\times10^{5}$ Pa and 27 ' + C + r'. ' + rne,
    [P(1, 1, r'把氣罐的容積以 m$^3$ 表示。', r'Express the volume of the canister in m$^3$.',
       r'$' + sci(V, 2) + r'$ m$^3$ (1A)', r'$' + sci(V, 2) + r'$ m$^3$ (1A)', '1A'),
     P(2, 3, r'計算罐內氣體的摩爾數。', r'Calculate the number of moles of gas in the canister.',
       r'$n = \dfrac{4.0\times10^{5}\times4.0\times10^{-4}}{8.31\times300}$ (1M) $= ' + sf(n) + r'$ mol (1A)',
       r'$n = \dfrac{4.0\times10^{5}\times4.0\times10^{-4}}{8.31\times300}$ (1M) $= ' + sf(n) + r'$ mol (1A)', '1M+1A'),
     P(1, 2, r'計算罐內氣體分子的數目。', r'Calculate the number of gas molecules in the canister.',
       r'$N = ' + sf(n) + r'\times6.02\times10^{23} = ' + sci(n * NA) + r'$ (1A)', r'$N = ' + sf(n) + r'\times6.02\times10^{23} = ' + sci(n * NA) + r'$ (1A)', '1A')]))

# IS10 真空室
V, p, TT = 0.20, 1.0, 300
N = p * V / (R * TT) * NA
Q.append(sq(2,
    r'實驗室的一個真空室容積為 0.20 m$^3$。抽氣後，室內剩餘氣體的壓強為 1.0 Pa，温度為 300 K。' + rnz,
    r'A vacuum chamber in a laboratory has volume 0.20 m$^3$. After pumping, the remaining gas in it is at 1.0 Pa and 300 K. ' + rne,
    [P(2, 3, r'計算室內剩餘氣體分子的數目。', r'Calculate the number of gas molecules remaining in the chamber.',
       r'$n = \dfrac{1.0\times0.20}{8.31\times300} = ' + sci(N / NA) + r'$ mol (1M)；$N = ' + sci(N) + r'$ (1A)',
       r'$n = \dfrac{1.0\times0.20}{8.31\times300} = ' + sci(N / NA) + r'$ mol (1M); $N = ' + sci(N) + r'$ (1A)', '1M+1A'),
     P(2, 3, r'計算每立方厘米內平均有多少粒分子。', r'Calculate the average number of molecules per cubic centimetre.',
       r'$0.20$ m$^3 = 2.0\times10^{5}$ cm$^3$ (1M)；$\dfrac{' + sci(N) + r'}{2.0\times10^{5}} = ' + sci(N / 2e5) + r'$ cm$^{-3}$ (1A)',
       r'$0.20$ m$^3 = 2.0\times10^{5}$ cm$^3$ (1M); $\dfrac{' + sci(N) + r'}{2.0\times10^{5}} = ' + sci(N / 2e5) + r'$ cm$^{-3}$ (1A)', '1M+1A'),
     P(1, 2, r'真空室被加熱至 360 K，沒有氣體進出。計算新的壓強。', r'The chamber is warmed to 360 K with no gas entering or leaving. Calculate the new pressure.',
       r'$p = 1.0\times\dfrac{360}{300} = 1.2$ Pa (1A)', r'$p = 1.0\times\dfrac{360}{300} = 1.2$ Pa (1A)', '1A')]))

# ---------- ideal S ----------
n = 2.5e5 * 0.030 / (R * 350)
Q.append(s(1, 2, 3,
    r'一個容積 0.030 m$^3$ 的容器載有壓強 $2.5\times10^{5}$ Pa、温度 350 K 的理想氣體。計算氣體的摩爾數。' + rz,
    r'A container of volume 0.030 m$^3$ holds an ideal gas at $2.5\times10^{5}$ Pa and 350 K. Calculate the number of moles of gas. ' + re_,
    r'$n = \dfrac{pV}{RT} = \dfrac{2.5\times10^{5}\times0.030}{8.31\times350}$ (1M) $= ' + sf(n) + r'$ mol (1A)',
    r'$n = \dfrac{pV}{RT} = \dfrac{2.5\times10^{5}\times0.030}{8.31\times350}$ (1M) $= ' + sf(n) + r'$ mol (1A)'))

V = 0.75 * R * 323 / 1.2e5
Q.append(s(1, 2, 3,
    r'計算 0.75 mol 理想氣體在 50 ' + C + r' 及 $1.2\times10^{5}$ Pa 下的體積。' + rz,
    r'Calculate the volume of 0.75 mol of ideal gas at 50 ' + C + r' and $1.2\times10^{5}$ Pa. ' + re_,
    r'$V = \dfrac{nRT}{p} = \dfrac{0.75\times8.31\times323}{1.2\times10^{5}}$ (1M) $= ' + sf(V) + r'$ m$^3$ (1A)',
    r'$V = \dfrac{nRT}{p} = \dfrac{0.75\times8.31\times323}{1.2\times10^{5}}$ (1M) $= ' + sf(V) + r'$ m$^3$ (1A)'))

TT = 1.5e5 * 0.010 / (0.50 * R)
Q.append(s(2, 3, 4,
    r'0.50 mol 理想氣體載於一個 10 L 的容器內，壓強為 150 kPa。求氣體的温度，以 ' + C + r' 表示。' + rz,
    r'0.50 mol of ideal gas is held in a 10 L container at 150 kPa. Find the temperature of the gas in ' + C + '. ' + re_,
    r'$V = 0.010$ m$^3$，$p = 1.5\times10^{5}$ Pa (1M)；$T = \dfrac{pV}{nR} = \dfrac{1.5\times10^{5}\times0.010}{0.50\times8.31} = ' + sf(TT) + r'$ K (1M)；$= ' + sf(TT - 273, 2) + r'$ ' + C + r' (1A)',
    r'$V = 0.010$ m$^3$, $p = 1.5\times10^{5}$ Pa (1M); $T = \dfrac{pV}{nR} = \dfrac{1.5\times10^{5}\times0.010}{0.50\times8.31} = ' + sf(TT) + r'$ K (1M); $= ' + sf(TT - 273, 2) + r'$ ' + C + r' (1A)'))

n = 3.0e6 * 0.050 / (R * 293)
Q.append(s(2, 3, 4,
    r'一個 50 L 的鋼瓶載有壓強 $3.0\times10^{6}$ Pa、温度 20 ' + C + r' 的氮氣。氮氣的摩爾質量為 0.028 kg mol$^{-1}$。計算瓶內氮氣的質量。' + rz,
    r'A 50 L steel cylinder contains nitrogen at $3.0\times10^{6}$ Pa and 20 ' + C + r'. The molar mass of nitrogen is 0.028 kg mol$^{-1}$. Calculate the mass of nitrogen in the cylinder. ' + re_,
    r'$n = \dfrac{3.0\times10^{6}\times0.050}{8.31\times293} = ' + sf(n) + r'$ mol (1M+1M)；$m = ' + sf(n) + r'\times0.028 = ' + sf(n * 0.028) + r'$ kg (1A)',
    r'$n = \dfrac{3.0\times10^{6}\times0.050}{8.31\times293} = ' + sf(n) + r'$ mol (1M+1M); $m = ' + sf(n) + r'\times0.028 = ' + sf(n * 0.028) + r'$ kg (1A)'))

N = 3.0e5 * 2.5e-3 / (R * 283) * NA
Q.append(s(2, 2, 3,
    r'一個 2.5 L 的密封容器載有壓強 $3.0\times10^{5}$ Pa、温度 10 ' + C + r' 的二氧化碳氣體。計算容器內二氧化碳分子的數目。' + rnz,
    r'A 2.5 L sealed container holds carbon dioxide gas at $3.0\times10^{5}$ Pa and 10 ' + C + r'. Calculate the number of carbon dioxide molecules in it. ' + rne,
    r'$n = \dfrac{3.0\times10^{5}\times2.5\times10^{-3}}{8.31\times283} = ' + sf(n := 3.0e5 * 2.5e-3 / (R * 283)) + r'$ mol (1M)；$N = nN_A = ' + sci(N) + r'$ (1A)',
    r'$n = \dfrac{3.0\times10^{5}\times2.5\times10^{-3}}{8.31\times283} = ' + sf(n) + r'$ mol (1M); $N = nN_A = ' + sci(N) + r'$ (1A)'))

fr = (6.0 / 9.0) * (303 / 283)
Q.append(s(3, 3, 4,
    r'一個容積固定的氣瓶在 30 ' + C + r' 時壓強為 $9.0\times10^{5}$ Pa。用去部分氣體後，瓶內氣體在 10 ' + C + r' 時壓強為 $6.0\times10^{5}$ Pa。求瓶內餘下的氣體佔原有氣體的比例。',
    r'A gas cylinder of fixed volume is at $9.0\times10^{5}$ Pa at 30 ' + C + r'. After some gas is used, the gas left is at $6.0\times10^{5}$ Pa at 10 ' + C + r'. Find the fraction of the original gas that remains.',
    r'$n \propto \dfrac{p}{T}$ (1M)；$\dfrac{n_2}{n_1} = \dfrac{6.0}{9.0}\times\dfrac{303}{283}$ (1M) $= ' + sf(fr, 2) + r'$ (1A)',
    r'$n \propto \dfrac{p}{T}$ (1M); $\dfrac{n_2}{n_1} = \dfrac{6.0}{9.0}\times\dfrac{303}{283}$ (1M) $= ' + sf(fr, 2) + r'$ (1A)'))

rho = 1.0e5 * 0.0040 / (R * 300)
Q.append(s(2, 2, 3,
    r'氦的摩爾質量為 0.0040 kg mol$^{-1}$。計算氦氣在 $1.0\times10^{5}$ Pa 及 27 ' + C + r' 下的密度。' + rz,
    r'The molar mass of helium is 0.0040 kg mol$^{-1}$. Calculate the density of helium at $1.0\times10^{5}$ Pa and 27 ' + C + '. ' + re_,
    r'$\rho = \dfrac{pM}{RT} = \dfrac{1.0\times10^{5}\times0.0040}{8.31\times300}$ (1M) $= ' + sf(rho) + r'$ kg m$^{-3}$ (1A)',
    r'$\rho = \dfrac{pM}{RT} = \dfrac{1.0\times10^{5}\times0.0040}{8.31\times300}$ (1M) $= ' + sf(rho) + r'$ kg m$^{-3}$ (1A)'))

# ================= 以分子運動解釋 explain =================
T = 'explain'

# E1
Q.append(mc(1,
    r'以下哪一項不是理想氣體分子運動論的基本假設？',
    r'Which of the following is NOT an assumption of the kinetic theory of an ideal gas?',
    ('所有分子都以相同的速率運動。', 'All molecules move with the same speed.'),
    [('分子本身的體積與容器的體積相比可以忽略。', 'The volume of the molecules is negligible compared with the volume of the container.'),
     ('除碰撞期間外，分子之間沒有作用力。', 'There are no forces between molecules except during collisions.'),
     ('分子之間及分子與器壁之間的碰撞是完全彈性的。', 'Collisions between molecules and with the walls are perfectly elastic.')],
    r'分子作隨機運動，速率各不相同，只有平均動能由温度決定。其餘三項都是基本假設。',
    r'The molecules move randomly with a range of speeds; only the average KE is fixed by the temperature. The other three are basic assumptions.'))

# E2
Q.append(mc(1,
    r'根據分子運動論，密封容器內氣體的壓強是由於',
    r'According to kinetic theory, the pressure of a gas in a sealed container is due to',
    ('分子撞擊器壁時動量改變，器壁受到力。', 'the change in momentum of molecules hitting the walls, which exerts a force on the walls.'),
    [('分子之間互相吸引。', 'the attraction between molecules.'),
     ('分子受到的重力。', 'the weight of the molecules.'),
     ('分子互相碰撞時損失動能。', 'the loss of kinetic energy when molecules collide with each other.')],
    r'分子撞擊器壁後反彈，動量改變；由牛頓第二定律，器壁對分子施力；由牛頓第三定律，分子亦對器壁施大小相等、方向相反的力。單位面積上的平均力就是壓強。理想氣體分子之間沒有吸引力，碰撞亦沒有損失動能。',
    r'Molecules rebound from the walls, so their momentum changes; by Newton’s second law the wall exerts a force on them, and by Newton’s third law they exert an equal and opposite force on the wall. The average force per unit area is the pressure. Ideal gas molecules have no attraction and lose no KE in collisions.'))

# E3
Q.append(mc(1,
    r'一定質量的氣體在定温下被壓縮，其壓強增大。以下哪項是最好的解釋？',
    r'A fixed mass of gas is compressed at constant temperature and its pressure increases. Which of the following is the best explanation?',
    ('分子撞擊單位面積器壁的頻率增加。', 'Molecules hit each unit area of the walls more frequently.'),
    [('分子的平均速率增加。', 'The average speed of the molecules increases.'),
     ('分子的體積變大。', 'The molecules become larger.'),
     ('分子撞擊器壁時的平均力增加。', 'The average force per collision with the walls increases.')],
    r'温度不變，分子平均速率及每次撞擊的平均動量改變都不變；體積減小令單位體積內分子增多，撞擊單位面積器壁的頻率增加。',
    r'At constant temperature the average speed and the average momentum change per collision are unchanged; the smaller volume means more molecules per unit volume, so collisions per unit area are more frequent.'))

# E4
c, w = sts('13', '123', '12', '1')
Q.append(mc(2,
    r'一個剛性密封容器內的氣體被冷卻。以下哪些陳述是正確的？\par (1) 分子的平均速率減小。\par (2) 分子之間的平均距離減小。\par (3) 每次撞擊器壁時，分子的平均動量改變減小。',
    r'The gas in a rigid sealed container is cooled. Which of the following statements are correct?\par (1) The average speed of the molecules decreases.\par (2) The average separation of the molecules decreases.\par (3) The average change in momentum per collision with the walls decreases.',
    c, w,
    r'(1) 對：温度下降，分子平均動能及平均速率減小。(2) 錯：容器剛性密封，分子數目及體積都不變，單位體積內的分子數目不變，所以分子之間的平均距離不變。(3) 對：速率較小，反彈時動量改變較小。(1) 和 (3) 令壓強下降。',
    r'(1) Correct: a lower temperature means a smaller average KE and speed. (2) Wrong: the container is rigid and sealed, so the number of molecules and the volume are unchanged; the number per unit volume, and hence the average separation, is unchanged. (3) Correct: slower molecules have a smaller momentum change on rebound. (1) and (3) make the pressure fall.'))

# E5 定壓加熱
c, w = sts('13', '12', '23', '123')
Q.append(mc(3,
    r'一定質量的氣體在恆定壓強下被加熱，體積增大。以下哪些陳述是正確的？\par (1) 分子每次撞擊器壁的平均力增大。\par (2) 分子每秒撞擊單位面積器壁的次數增加。\par (3) 分子之間的平均距離增大。',
    r'A fixed mass of gas is heated at constant pressure and its volume increases. Which of the following statements are correct?\par (1) The average force per collision of a molecule with the wall increases.\par (2) The number of collisions per second on each unit area of wall increases.\par (3) The average separation of the molecules increases.',
    c, w,
    r'(1) 對：温度上升，分子速率增加，每次撞擊的動量改變（平均力）增大。(2) 錯：壓強不變而每次撞擊的力增大，所以每秒撞擊單位面積的次數必須減少（體積增大使分子較疏）。(3) 對：分子數目不變而體積增大。',
    r'(1) Correct: higher temperature means faster molecules and a larger momentum change (force) per collision. (2) Wrong: the pressure is constant while each collision is harder, so the collision rate per unit area must decrease (the larger volume spreads the molecules out). (3) Correct: the same number of molecules occupies a larger volume.'))

# E6 漏氣
Q.append(mc(1,
    r'一個剛性容器在定温下慢慢漏氣，容器內的壓強下降。以下哪項是正確的解釋？',
    r'A rigid container slowly leaks gas at constant temperature and the pressure inside falls. Which of the following is the correct explanation?',
    ('單位體積內的分子數目減少，撞擊器壁的頻率減少。', 'There are fewer molecules per unit volume, so collisions with the walls are less frequent.'),
    [('分子的平均速率減小。', 'The average speed of the molecules decreases.'),
     ('分子撞擊器壁時的平均力減小。', 'The average force per collision with the walls decreases.'),
     ('分子之間的吸引力增加。', 'The attraction between the molecules increases.')],
    r'温度不變，分子平均速率及每次撞擊的動量改變不變；分子數目減少，撞擊頻率減少，所以壓強下降。',
    r'At constant temperature the average speed and the momentum change per collision are unchanged; with fewer molecules, collisions are less frequent, so the pressure falls.'))

# E7
Q.append(mc(1,
    r'氦氣及氧氣處於相同的温度。兩種氣體的分子有相同的',
    r'Helium and oxygen are at the same temperature. Their molecules have the same',
    ('平均動能。', 'average kinetic energy.'),
    [('平均速率。', 'average speed.'), ('平均動量。', 'average momentum.'), ('質量。', 'mass.')],
    r'分子平均動能只由開氏温度決定，與氣體種類無關。氧分子質量較大，平均速率較小。',
    r'The average KE of the molecules depends only on the kelvin temperature, not on the type of gas. Oxygen molecules are more massive, so their average speed is smaller.'))

# E8 定温壓縮至一半
c, w = sts('13', '1', '12', '23')
Q.append(mc(2,
    r'一定質量的理想氣體在定温下被壓縮至原來體積的一半。以下哪些陳述是正確的？\par (1) 分子每秒撞擊單位面積器壁的次數加倍。\par (2) 分子的平均動能加倍。\par (3) 每次撞擊器壁時分子的平均動量改變不變。',
    r'A fixed mass of ideal gas is compressed at constant temperature to half its original volume. Which of the following statements are correct?\par (1) The number of collisions per second on each unit area of wall doubles.\par (2) The average kinetic energy of the molecules doubles.\par (3) The average change in momentum per collision with the wall is unchanged.',
    c, w,
    r'壓強加倍（波義耳定律）。温度不變，平均動能不變（(2) 錯），每次撞擊的平均動量改變不變（(3) 對），所以壓強加倍全因撞擊頻率加倍（(1) 對）。',
    r'The pressure doubles (Boyle’s law). The temperature is unchanged, so the average KE is unchanged ((2) wrong) and so is the average momentum change per collision ((3) correct); the doubling of pressure is due entirely to doubling of the collision rate ((1) correct).'))

# E9 絕對零度
Q.append(mc(1,
    r'根據理想氣體的分子運動論，在絕對零度時',
    r'According to the kinetic theory of an ideal gas, at absolute zero',
    ('分子的平均動能為零，氣體的壓強為零。', 'the average KE of the molecules is zero and the gas pressure is zero.'),
    [('分子的平均動能最大。', 'the average KE of the molecules is a maximum.'),
     ('氣體的體積最大。', 'the volume of the gas is a maximum.'),
     ('分子的質量為零。', 'the mass of the molecules is zero.')],
    r'平均動能與開氏温度成正比，$T = 0$ K 時平均動能為零，分子不撞擊器壁，壓強為零。',
    r'The average KE is proportional to the kelvin temperature, so at $T = 0$ K it is zero; molecules no longer hit the walls and the pressure is zero.'))

# E10 動量改變
m_, u = 7.3e-26, 380
dp = 2 * m_ * u
Q.append(mc(2,
    r'一粒質量為 $7.3\times10^{-26}$ kg 的分子以 380 m s$^{-1}$ 垂直撞向器壁，並以相同速率反彈。分子動量改變的大小是多少？',
    r'A molecule of mass $7.3\times10^{-26}$ kg hits a wall perpendicularly at 380 m s$^{-1}$ and rebounds with the same speed. What is the magnitude of the change in momentum of the molecule?',
    S(dp, 2) + ' kg m s$^{-1}$', [S(dp / 2, 2) + ' kg m s$^{-1}$', '0', S(2 * dp, 2) + ' kg m s$^{-1}$'],
    r'取向牆為正：$\Delta p = (-mu) - (mu) = -2mu$，大小 $= 2\times7.3\times10^{-26}\times380 = ' + sci(dp, 2) + r'$ kg m s$^{-1}$。$' + sci(dp / 2, 2) + r'$ 漏了因數 2；0 是把動量當作純量（速率不變便以為動量不變）。',
    r'Taking towards the wall as positive: $\Delta p = (-mu) - (mu) = -2mu$, magnitude $= 2\times7.3\times10^{-26}\times380 = ' + sci(dp, 2) + r'$ kg m s$^{-1}$. $' + sci(dp / 2, 2) + r'$ misses the factor 2; 0 treats momentum as a scalar (same speed, so no change).'))

# E11 撞擊頻率
m_, u, Lc = 5.0e-26, 400, 0.10
u8, L8 = 450, 0.15
f = u8 / (2 * L8)
Fav = m_ * u ** 2 / Lc
Q.append(mc(2,
    r'一粒分子在一個邊長 0.15 m 的立方體容器內，以 450 m s$^{-1}$ 在兩個相對的壁 X 及 Y 之間垂直來回運動（不與其他分子碰撞），如圖所示。這粒分子每秒撞擊壁 Y 多少次？',
    r'A molecule moves to and fro at 450 m s$^{-1}$ perpendicularly between two opposite walls X and Y of a cubical container of side 0.15 m, without colliding with other molecules, as shown. How many times per second does it hit wall Y?',
    sf(f, 2), [sf(u8 / L8, 2), sf(u8 / (4 * L8), 2), sf(u8 * L8)],
    r'相鄰兩次撞擊壁 Y 之間分子走了 $2L = 0.30$ m，時間 $= \dfrac{0.30}{450} = 6.67\times10^{-4}$ s，每秒 $' + sf(f, 2) + r'$ 次。' + sf(u8 / L8, 2) + r' 次是以為走 $L$ 便再撞擊同一壁；' + sf(u8 / (4 * L8), 2) + r' 次是把來回距離當作 $4L$；' + sf(u8 * L8) + r' 是把速率乘以邊長，單位不對。',
    r'Between successive hits on wall Y the molecule travels $2L = 0.30$ m, taking $\dfrac{0.30}{450} = 6.67\times10^{-4}$ s, so it hits Y ' + sf(f, 2) + r' times per second. ' + sf(u8 / L8, 2) + r' assumes it returns to the same wall after travelling only $L$; ' + sf(u8 / (4 * L8), 2) + r' takes the round trip as $4L$; ' + sf(u8 * L8) + r' multiplies the speed by the side length, which has the wrong unit.',
    **figs(cube_fig, '0.15 m')))

# E12 平均力
Q.append(mc(3,
    r'一粒質量為 $5.0\times10^{-26}$ kg 的分子在一個邊長 0.10 m 的立方體容器內，以 400 m s$^{-1}$ 在兩個相對的壁之間垂直來回運動，與器壁作彈性碰撞。這粒分子對其中一個壁施加的平均力是多少？',
    r'A molecule of mass $5.0\times10^{-26}$ kg moves to and fro at 400 m s$^{-1}$ perpendicularly between two opposite walls of a cubical container of side 0.10 m, colliding elastically with the walls. What is the average force exerted by this molecule on one of these walls?',
    S(Fav, 2) + ' N', [S(Fav / 2, 2) + ' N', S(2 * Fav, 2) + ' N', S(2 * m_ * u, 2) + ' N'],
    r'每次撞擊 $\Delta p = 2mu = 4.0\times10^{-23}$ kg m s$^{-1}$；每秒撞擊 $\dfrac{u}{2L} = 2000$ 次；$F = 2mu\times\dfrac{u}{2L} = \dfrac{mu^2}{L} = ' + sci(Fav, 2) + r'$ N。$' + sci(Fav / 2, 2) + r'$ N 用了 $\Delta p = mu$；$' + sci(2 * Fav, 2) + r'$ N 用了每秒 $u/L$ 次；$' + sci(2 * m_ * u, 2) + r'$ 只是一次撞擊的動量改變。',
    r'Each hit: $\Delta p = 2mu = 4.0\times10^{-23}$ kg m s$^{-1}$; hits per second $= \dfrac{u}{2L} = 2000$; $F = 2mu\times\dfrac{u}{2L} = \dfrac{mu^2}{L} = ' + sci(Fav, 2) + r'$ N. $' + sci(Fav / 2, 2) + r'$ N uses $\Delta p = mu$; $' + sci(2 * Fav, 2) + r'$ N uses $u/L$ hits per second; $' + sci(2 * m_ * u, 2) + r'$ is only the momentum change in one hit.'))

# E13 真實氣體
Q.append(mc(2,
    r'真實氣體在下列哪種情況下的表現最接近理想氣體？',
    r'Under which conditions does a real gas behave most like an ideal gas?',
    ('低壓強、高温度', 'low pressure and high temperature'),
    [('高壓強、低温度', 'high pressure and low temperature'), ('高壓強、高温度', 'high pressure and high temperature'), ('低壓強、低温度', 'low pressure and low temperature')],
    r'低壓強時分子相距很遠，分子本身的體積及分子間作用力都可以忽略；高温度時分子動能大，分子間吸引力的影響相對較小，氣體亦遠離液化。',
    r'At low pressure the molecules are far apart, so their own volume and the intermolecular forces are negligible; at high temperature the molecules have large KE, so attractions matter less and the gas is far from liquefying.'))

# E14 布朗運動
Q.append(mc(1,
    r'在煙霧室中用顯微鏡觀察，可見發亮的煙粒作不規則的運動。以下哪項是最好的解釋？',
    r'In a smoke cell viewed through a microscope, bright smoke particles are seen moving irregularly. Which of the following is the best explanation?',
    ('快速而隨機運動的空氣分子從各方向不均勻地撞擊煙粒。', 'Fast, randomly moving air molecules hit the smoke particles unevenly from different directions.'),
    [('煙粒受熱後膨脹。', 'The smoke particles expand when heated.'),
     ('煙粒之間互相吸引。', 'The smoke particles attract each other.'),
     ('煙粒受到的重力不斷改變。', 'The weight of the smoke particles keeps changing.')],
    r'空氣分子太小看不見，但它們快速隨機地撞擊煙粒；任一時刻各方向的撞擊不平衡，所以煙粒作不規則運動。',
    r'Air molecules are too small to see, but they hit the smoke particles rapidly and randomly; at any instant the impacts from different directions do not balance, so the particles move irregularly.'))

# E15 迅速推注射器
c, w = sts('12', '1', '2', '123')
Q.append(mc(3,
    r'一支出口封住的注射器的柱塞被迅速推入，使空氣體積減半。最終壓強大於原來壓強的兩倍。以下哪些陳述有助解釋這個結果？\par (1) 分子撞擊單位面積器壁的頻率增加。\par (2) 移動中的柱塞使撞擊它的分子反彈得更快，分子的平均動能增加。\par (3) 注射器內空氣分子的數目增加。',
    r'The plunger of a syringe with its outlet sealed is pushed in rapidly, halving the air volume. The final pressure is more than twice the original pressure. Which of the following statements help to explain this result?\par (1) The molecules hit each unit area of the walls more frequently.\par (2) The moving plunger makes molecules that hit it rebound faster, so the average KE of the molecules increases.\par (3) The number of air molecules in the syringe increases.',
    c, w,
    r'體積減半令撞擊頻率增加 (1)，若温度不變壓強只會加倍；迅速壓縮時熱量來不及散失，分子被向內移動的柱塞「彈」得更快，平均動能（温度）上升 (2)，所以壓強多於兩倍。出口封住，分子數目不變 (3) 錯。',
    r'Halving the volume makes collisions more frequent (1), which alone would only double the pressure. With rapid compression there is no time for heat to escape: molecules rebound faster from the inward-moving plunger, so the average KE (temperature) rises (2) and the pressure more than doubles. The outlet is sealed, so the number of molecules is unchanged, (3) wrong.'))

# E16 兩容器 N 與 T
c, w = sts('123', '12', '13', '1')
Q.append(mc(2,
    r'兩個相同的密封容器 X 及 Y 載有同一種理想氣體。X 內的分子數目是 Y 的兩倍，而 Y 的開氏温度是 X 的兩倍。以下哪些陳述是正確的？\par (1) 兩者的壓強相同。\par (2) Y 的分子每次撞擊器壁時的平均動量改變較大。\par (3) X 的分子每秒撞擊單位面積器壁的次數較多。',
    r'Two identical sealed containers X and Y hold the same ideal gas. X has twice as many molecules as Y, and the kelvin temperature of Y is twice that of X. Which of the following statements are correct?\par (1) The two pressures are equal.\par (2) The average momentum change per collision with the wall is greater for molecules in Y.\par (3) Molecules in X make more collisions per second on each unit area of wall.',
    c, w,
    r'(1) $p \propto NT$：$2N\times T = N\times2T$，相同。(2) Y 温度較高，分子速率較大，每次撞擊的動量改變較大。(3) 壓強相同而 Y 每次撞擊較「重」，所以 X 的撞擊必須較頻密。',
    r'(1) $p \propto NT$: $2N\times T = N\times2T$, equal. (2) Y is hotter, so its molecules are faster and each collision gives a larger momentum change. (3) The pressures are equal but each collision in Y is harder, so collisions in X must be more frequent.'))

# ---------- explain SQ ----------
# ES1 注射器
Q.append(sq(2,
    r'圖中一支注射器的出口接上壓強計，注射器內封住 60 cm$^3$ 空氣，壓強為 $1.0\times10^{5}$ Pa。柱塞被慢慢推入，直至空氣體積為 30 cm$^3$。',
    r'In the figure, the outlet of a syringe is connected to a pressure gauge. The syringe traps 60 cm$^3$ of air at $1.0\times10^{5}$ Pa. The plunger is pushed in slowly until the air volume is 30 cm$^3$.',
    [P(1, 2, r'計算空氣的最終壓強。', r'Calculate the final pressure of the air.',
       r'$p = 1.0\times10^{5}\times\dfrac{60}{30} = 2.0\times10^{5}$ Pa (1A)', r'$p = 1.0\times10^{5}\times\dfrac{60}{30} = 2.0\times10^{5}$ Pa (1A)', '1A'),
     P(2, 3, r'解釋為何柱塞要慢慢推入。', r'Explain why the plunger is pushed in slowly.',
       r'推入柱塞時對空氣做功，空氣温度會上升 (1)；慢慢推讓熱量有時間散失到四周，使空氣温度保持不變，波義耳定律才適用 (1)。',
       r'Pushing the plunger does work on the air, which tends to warm it (1); pushing slowly lets heat escape to the surroundings so the temperature stays constant and Boyle’s law applies (1).', '2'),
     P(3, 4, r'以分子運動論解釋為何體積減半時壓強加倍。', r'Using kinetic theory, explain why the pressure doubles when the volume is halved.',
       r'温度不變，分子平均速率不變，每次撞擊器壁的平均動量改變（平均力）不變 (1)；體積減半，單位體積內分子數目加倍 (1)；分子每秒撞擊單位面積器壁的次數加倍，所以壓強加倍 (1)。',
       r'The temperature is constant, so the average speed and the average momentum change (force) per collision are unchanged (1). Halving the volume doubles the number of molecules per unit volume (1), so the number of collisions per second on each unit area of wall doubles and the pressure doubles (1).', '3')],
    **figs(syringe_fig)))

# ES2 燒瓶加熱
p2 = 100 * 348 / 288
Q.append(sq(2,
    r'一名學生用圖中的裝置研究定容下空氣的壓強與温度的關係。燒瓶內的空氣在 15 ' + C + r' 時壓強為 100 kPa。',
    r'A student uses the apparatus shown to study how the pressure of air at constant volume depends on temperature. At 15 ' + C + r' the air in the flask is at 100 kPa.',
    [P(3, 4, r'以分子運動解釋為何加熱時燒瓶內空氣的壓強增大。', r'In terms of molecular motion, explain why the pressure of the air in the flask increases when it is heated.',
       r'温度上升，分子平均動能及平均速率增加 (1)；分子撞擊瓶壁時動量改變較大（平均力較大）(1)；而且撞擊更頻密，所以壓強增大 (1)。',
       r'As the temperature rises, the average KE and speed of the molecules increase (1); each collision with the wall gives a larger momentum change (larger force) (1); and collisions are more frequent, so the pressure increases (1).', '3'),
     P(2, 3, r'計算空氣在 75 ' + C + r' 時的壓強。', r'Calculate the pressure of the air at 75 ' + C + '.',
       r'$p_2 = 100\times\dfrac{348}{288}$ (1M) $= ' + sf(p2) + r'$ kPa (1A)', r'$p_2 = 100\times\dfrac{348}{288}$ (1M) $= ' + sf(p2) + r'$ kPa (1A)', '1M+1A'),
     P(1, 2, r'為何要不斷攪拌水？', r'Why should the water be stirred continuously?',
       r'使水温均勻，令温度計讀數等於燒瓶內空氣的温度 (1)。', r'To keep the water temperature uniform so that the thermometer reading equals the temperature of the air in the flask (1).', '1')],
    **figs(flask_bath)))

# ES3 定壓加熱：為何體積必須增大
h1 = 12.0
h2 = h1 * 363 / 303
Q.append(sq(3,
    r'一個豎直氣缸開口向上，以一個可自由移動的無摩擦活塞封住一些氣體，如圖所示。氣體在 30 ' + C + r' 時氣柱高 12.0 cm，然後被慢慢加熱至 90 ' + C + r'。',
    r'A vertical cylinder, open at the top, traps some gas with a frictionless piston that can move freely, as shown. At 30 ' + C + r' the gas column is 12.0 cm high. The gas is then slowly heated to 90 ' + C + '.',
    [P(2, 3, r'計算氣柱的最終高度。', r'Calculate the final height of the gas column.',
       r'壓強不變：$h_2 = 12.0\times\dfrac{363}{303}$ (1M) $= ' + sf(h2) + r'$ cm (1A)', r'Constant pressure: $h_2 = 12.0\times\dfrac{363}{303}$ (1M) $= ' + sf(h2) + r'$ cm (1A)', '1M+1A'),
     P(3, 4, r'以分子運動解釋為何氣體被加熱時活塞會上升，而氣體壓強卻保持不變。', r'In terms of molecular motion, explain why the piston rises when the gas is heated while the gas pressure stays constant.',
       r'温度上升，分子速率增加，撞擊活塞時動量改變較大、撞擊較頻密，氣體對活塞的力暫時大於大氣壓力加活塞重量，活塞上升 (1)；體積增大令單位體積內分子數目減少，撞擊單位面積的頻率減少 (1)；活塞上升至兩者效應抵消、氣體壓強回復至 $p_0 + mg/A$ 時再次平衡 (1)。',
       r'As the temperature rises the molecules move faster: they hit the piston harder and more often, so the gas force briefly exceeds the atmospheric force plus the weight and the piston rises (1). The larger volume lowers the number of molecules per unit volume, so collisions per unit area become less frequent (1). The piston stops when the two effects cancel and the pressure is back to $p_0 + mg/A$ (1).', '3'),
     P(1, 2, r'在加熱期間，分子每秒撞擊單位面積器壁的次數增加、減少還是不變？', r'During the heating, does the number of collisions per second on each unit area of wall increase, decrease or stay the same?',
       r'減少（壓強不變而每次撞擊的力增大）(1)', r'Decreases (the pressure is constant but each collision is harder) (1)', '1')],
    **figs(vcyl, h=1.8, dim='12.0 cm')))

# ES4 基本假設與真實氣體
Q.append(sq(2,
    r'分子運動論把理想氣體看作由大量作隨機運動的分子組成。',
    r'Kinetic theory models an ideal gas as a large number of molecules in random motion.',
    [P(2, 3, r'寫出兩項有關理想氣體分子的基本假設（「分子作隨機運動」除外）。', r'State two basic assumptions about the molecules of an ideal gas (other than “the molecules move randomly”).',
       r'任何兩項，每項 1 分：分子本身的體積與容器體積相比可忽略；除碰撞期間外分子間沒有作用力；碰撞是完全彈性的；碰撞所需時間與碰撞之間的時間相比可忽略。',
       r'Any two, 1 mark each: the volume of the molecules is negligible compared with that of the container; no intermolecular forces except during collisions; collisions are perfectly elastic; the duration of a collision is negligible compared with the time between collisions.', '1+1'),
     P(2, 3, r'解釋為何真實氣體在極高壓強下不再遵守 $pV = nRT$。', r'Explain why a real gas no longer obeys $pV = nRT$ at very high pressure.',
       r'高壓下分子很擠迫，分子本身的體積不能再忽略 (1)；分子之間距離很近，分子間的吸引力不能忽略 (1)。',
       r'At high pressure the molecules are crowded together, so their own volume is no longer negligible (1); they are close together, so the intermolecular attractions are no longer negligible (1).', '2'),
     P(1, 2, r'為何在室温及大氣壓強下的空氣可以當作理想氣體？', r'Why can air at room temperature and atmospheric pressure be treated as an ideal gas?',
       r'分子之間的平均距離遠大於分子的大小，分子體積及分子間作用力都可忽略 (1)。', r'The average separation of the molecules is much larger than their size, so the molecular volume and intermolecular forces are negligible (1).', '1')]))

# ES5 立方體內一粒氦分子
m_, u, Lc = 6.6e-27, 1200, 0.20
dp = 2 * m_ * u
tt = 2 * Lc / u
Fav = dp / tt
Q.append(sq(3,
    r'一粒質量為 $6.6\times10^{-27}$ kg 的氦分子在一個邊長 0.20 m 的立方體容器內，以 1200 m s$^{-1}$ 在壁 X 及壁 Y 之間垂直來回運動，與器壁作彈性碰撞，如圖所示。忽略分子之間的碰撞。',
    r'A helium molecule of mass $6.6\times10^{-27}$ kg moves to and fro at 1200 m s$^{-1}$ perpendicularly between walls X and Y of a cubical container of side 0.20 m, colliding elastically with the walls, as shown. Ignore collisions between molecules.',
    [P(2, 3, r'計算分子每次撞擊壁 Y 時動量改變的大小。', r'Calculate the magnitude of the change in momentum of the molecule each time it hits wall Y.',
       r'$\Delta p = 2mu = 2\times6.6\times10^{-27}\times1200$ (1M) $= ' + sci(dp, 2) + r'$ kg m s$^{-1}$ (1A)',
       r'$\Delta p = 2mu = 2\times6.6\times10^{-27}\times1200$ (1M) $= ' + sci(dp, 2) + r'$ kg m s$^{-1}$ (1A)', '1M+1A'),
     P(1, 2, r'計算分子相鄰兩次撞擊壁 Y 之間的時間。', r'Calculate the time between successive collisions of the molecule with wall Y.',
       r'$t = \dfrac{2L}{u} = \dfrac{0.40}{1200} = ' + sci(tt) + r'$ s (1A)', r'$t = \dfrac{2L}{u} = \dfrac{0.40}{1200} = ' + sci(tt) + r'$ s (1A)', '1A'),
     P(2, 3, r'求分子對壁 Y 施加的平均力。', r'Find the average force exerted by the molecule on wall Y.',
       r'$F = \dfrac{\Delta p}{t} = \dfrac{' + sci(dp, 2) + r'}{' + sci(tt) + r'}$ (1M) $= ' + sci(Fav, 2) + r'$ N (1A)',
       r'$F = \dfrac{\Delta p}{t} = \dfrac{' + sci(dp, 2) + r'}{' + sci(tt) + r'}$ (1M) $= ' + sci(Fav, 2) + r'$ N (1A)', '1M+1A'),
     P(1, 2, r'一粒分子對器壁的力是斷斷續續的。解釋為何真實氣體對器壁的壓強是穩定的。', r'The force from one molecule on the wall is intermittent. Explain why the pressure of a real gas on the wall is steady.',
       r'容器內有極大量分子，每秒撞擊器壁的次數極多，各次撞擊平均起來產生穩定的力 (1)。', r'There is an enormous number of molecules making a huge number of collisions per second, so the impacts average out to a steady force (1).', '1')],
    **figs(cube_fig, '0.20 m')))

# ES6 輪胎在熱路面
p2 = 230 * 318 / 288
Q.append(sq(1,
    r'一輛汽車在炎熱的路面上行駛一段時間後，輪胎內空氣的温度由 15 ' + C + r' 升至 45 ' + C + r'。輪胎內空氣原來的壓強為 230 kPa，假設輪胎的容積不變。',
    r'After a car has been driven on a hot road for some time, the temperature of the air in a tyre rises from 15 ' + C + r' to 45 ' + C + r'. The original pressure of the air in the tyre is 230 kPa. Assume that the volume of the tyre is unchanged.',
    [P(2, 3, r'計算輪胎內空氣的新壓強。', r'Calculate the new pressure of the air in the tyre.',
       r'$p_2 = 230\times\dfrac{318}{288}$ (1M) $= ' + sf(p2) + r'$ kPa (1A)', r'$p_2 = 230\times\dfrac{318}{288}$ (1M) $= ' + sf(p2) + r'$ kPa (1A)', '1M+1A'),
     P(2, 3, r'以分子運動解釋為何輪胎內空氣的壓強上升。', r'In terms of molecular motion, explain why the air pressure in the tyre rises.',
       r'温度上升，分子平均速率增加 (1)；分子撞擊胎壁更頻密，而且每次撞擊的動量改變更大，所以壓強上升 (1)。',
       r'The temperature rises, so the average speed of the molecules increases (1); they hit the tyre wall more often and with a larger momentum change per collision, so the pressure rises (1).', '2'),
     P(1, 2, r'為何應在輪胎冷卻時量度胎壓？', r'Why should the tyre pressure be checked when the tyre is cold?',
       r'胎壓隨温度改變；建議胎壓是以冷胎（室温）為準，熱胎讀數會偏高 (1)。', r'The pressure depends on temperature; recommended values are for cold tyres, and a hot tyre gives a higher reading (1).', '1')]))

# ES7 氦與氮同温
Q.append(sq(3,
    r'兩個相同的密封容器分別載有相同數目的氫分子及氧分子，兩者温度相同。氧分子的質量是氫分子的 16 倍。',
    r'Two identical sealed containers hold the same number of hydrogen molecules and oxygen molecules respectively, at the same temperature. An oxygen molecule is 16 times as massive as a hydrogen molecule.',
    [P(1, 2, r'比較兩種分子的平均動能。', r'Compare the average kinetic energies of the two kinds of molecules.',
       r'相同，因為平均動能只由開氏温度決定 (1)。', r'Equal, because the average KE depends only on the kelvin temperature (1).', '1'),
     P(2, 3, r'哪一種分子的平均速率較大？解釋你的答案。', r'Which kind of molecule has the greater average speed? Explain.',
       r'氫分子 (1)；平均動能 $\tfrac12 mv^2$ 相同而氫分子質量較小，所以速率較大 (1)。', r'Hydrogen (1); the average KE $\tfrac12 mv^2$ is the same but hydrogen molecules have smaller mass, so they move faster (1).', '2'),
     P(3, 4, r'一名學生說：「氫分子較快，撞擊器壁較頻密，所以氫氣的壓強較大。」解釋為何這個說法不正確。', r'A student says, “Hydrogen molecules are faster and hit the walls more often, so the hydrogen pressure is greater.” Explain why this is incorrect.',
       r'由 $pV = nRT$，$n$、$V$、$T$ 相同，所以壓強相同 (1)。氫分子撞擊較頻密 (1)，但它們質量較小，每次撞擊的動量改變較小 (1)，兩者效應抵消。',
       r'By $pV = nRT$ with the same $n$, $V$ and $T$, the pressures are equal (1). Hydrogen molecules do hit more often (1), but being lighter they give a smaller momentum change per collision (1); the effects cancel.', '3')]))

# ES8 p–θ 圖外推
pk = lambda th: 100 * (th + 273) / 273
p50 = pk(50)


def fig_es8(L):
    def it(X, Y):
        s_ = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(0), Y(pk(0)), X(100), Y(pk(100)))
        s_ += r'\draw[thick,dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(-273), Y(0), X(0), Y(pk(0)))
        for th in (0, 25, 50, 75, 100):
            s_ += dot(X, Y, th, pk(th))
        return s_
    return graph((-300, 150, 25), (0, 150, 12.5), r'$\theta$ / ' + C, '$p$ / kPa', it, s=0.35, xt=4, yt=4)


Q.append(sq(2,
    r'一名學生在定容下量度一定質量空氣在 0 ' + C + r' 至 100 ' + C + r' 之間的壓強 $p$，並把結果畫成 $p$ 對攝氏温度 $\theta$ 的圖。虛線是把直線延長的部分。',
    r'A student measures the pressure $p$ of a fixed mass of air at constant volume between 0 ' + C + r' and 100 ' + C + r', and plots $p$ against the Celsius temperature $\theta$. The dashed line is the extrapolation of the straight line.',
    [P(1, 2, r'由圖讀出延長線與 $\theta$ 軸的交點。', r'From the graph, read the intercept of the extrapolated line on the $\theta$-axis.',
       r'約 $-273$ ' + C + r'（接受 $-280$ 至 $-265$ ' + C + r'）(1)', r'About $-273$ ' + C + r' (accept $-280$ to $-265$ ' + C + r') (1)', '1'),
     P(2, 3, r'以分子運動解釋為何理想氣體的壓強在這個温度時會變為零。', r'In terms of molecular motion, explain why the pressure of an ideal gas would become zero at this temperature.',
       r'分子平均動能與開氏温度成正比，在 0 K（$-273$ ' + C + r'）時平均動能為零 (1)；分子不再運動，不會撞擊器壁，所以壓強為零 (1)。',
       r'The average KE of the molecules is proportional to the kelvin temperature and is zero at 0 K ($-273$ ' + C + r') (1); the molecules stop moving and no longer hit the walls, so the pressure is zero (1).', '2'),
     P(1, 2, r'利用圖線求空氣在 50 ' + C + r' 時的壓強。', r'Use the graph to find the pressure of the air at 50 ' + C + '.',
       r'約 ' + sf(p50) + r' kPa（接受 117 至 120 kPa）(1)', r'About ' + sf(p50) + r' kPa (accept 117 to 120 kPa) (1)', '1'),
     P(1, 2, r'為何實際上空氣的壓強不能一直降至零？', r'Why can the pressure of real air not actually fall all the way to zero?',
       r'温度很低時空氣會液化（不再是氣體），$p \propto T$ 不再適用 (1)。', r'At very low temperatures air liquefies (it is no longer a gas), so $p \propto T$ no longer holds (1).', '1')],
    **figs(fig_es8)))

# ES9 薯片袋上山
V2 = 0.80 * (101 / 78) * (283 / 298)
Q.append(sq(2,
    r'一包密封的薯片在海平面時袋內空氣的體積為 0.80 L，壓強為 101 kPa，温度為 25 ' + C + r'。把它帶到山頂，袋子脹起來；山頂的大氣壓強為 78 kPa，温度為 10 ' + C + r'。假設袋子柔軟，袋內空氣壓強總等於外面的大氣壓強。',
    r'A sealed packet of crisps at sea level contains 0.80 L of air at 101 kPa and 25 ' + C + r'. It is taken to a mountain top, where it puffs up; there the atmospheric pressure is 78 kPa and the temperature is 10 ' + C + r'. Assume the packet is flexible, so the air inside is always at the outside atmospheric pressure.',
    [P(3, 4, r'計算袋內空氣在山頂時的體積。', r'Calculate the volume of the air in the packet at the mountain top.',
       r'$\dfrac{p_1V_1}{T_1} = \dfrac{p_2V_2}{T_2}$ (1M)；$V_2 = 0.80\times\dfrac{101}{78}\times\dfrac{283}{298}$ (1M) $= ' + sf(V2) + r'$ L (1A)',
       r'$\dfrac{p_1V_1}{T_1} = \dfrac{p_2V_2}{T_2}$ (1M); $V_2 = 0.80\times\dfrac{101}{78}\times\dfrac{283}{298}$ (1M) $= ' + sf(V2) + r'$ L (1A)', '2M+1A'),
     P(3, 4, r'以分子運動解釋為何袋子在山頂會脹起。', r'In terms of molecular motion, explain why the packet puffs up at the mountain top.',
       r'山頂空氣較稀薄，袋外分子撞擊袋面的頻率較少，外面壓強較小 (1)；起初袋內分子撞擊袋面的效應大於袋外，袋子向外脹 (1)；體積增大令袋內單位體積的分子數目減少，撞擊頻率減少，直至內外壓強相等 (1)。',
       r'At the top the air is thinner, so outside molecules hit the packet less often and the outside pressure is lower (1). At first the molecules inside push harder than those outside, so the packet expands (1). The larger volume reduces the number of molecules per unit volume inside and their collision rate, until the inside and outside pressures are equal (1).', '3')]))

# ES10 煙霧室
def fig_es10(L):
    t = {'zh': ('顯微鏡', '煙霧室', '光', '玻璃蓋'), 'en': ('microscope', 'smoke cell', 'light', 'glass cover')}[L]
    s_ = PIC
    s_ += r'\draw[thick,fill=gray!8] (0,0) rectangle (2.4,1.2);'
    s_ += r'\draw[thick] (-0.1,1.2) -- (2.5,1.2);'
    for (x, y) in ((0.5, 0.4), (0.9, 0.8), (1.4, 0.5), (1.8, 0.9), (1.2, 0.25), (2.0, 0.35), (0.6, 0.95)):
        s_ += r'\fill (%.2f,%.2f) circle (1.1pt);' % (x, y)
    s_ += r'\draw[thick,fill=white] (0.9,1.45) rectangle (1.5,3.0); \draw[thick,fill=white] (0.8,1.25) rectangle (1.6,1.45); \draw[thick,fill=white] (0.85,3.0) rectangle (1.55,3.2);'
    s_ += r'\node[right] at (1.6,2.4) {%s};' % t[0]
    s_ += r'\node[below,inner sep=3pt] at (1.2,0) {%s};' % t[1]
    s_ += r'\draw[thin] (2.45,1.2) -- (3.0,1.5) node[right] {%s};' % t[3]
    s_ += r'\draw[thick,%s] (-1.4,0.6) -- (-0.15,0.6); \node[above] at (-0.9,0.6) {%s};' % (AR, t[2])
    return s_ + END


Q.append(sq(1,
    r'一名學生把煙注入煙霧室，用光從側面照射，再用顯微鏡觀察，如圖所示。',
    r'A student puts some smoke into a smoke cell, illuminates it from the side and observes it through a microscope, as shown.',
    [P(1, 2, r'描述在顯微鏡中看到的情況。', r'Describe what is seen through the microscope.',
       r'發亮的光點（煙粒）作不規則、隨機的運動 (1)。', r'Bright specks (smoke particles) moving in an irregular, random way (1).', '1'),
     P(2, 3, r'解釋煙粒為何這樣運動。', r'Explain why the smoke particles move like this.',
       r'看不見的空氣分子快速隨機地撞擊煙粒 (1)；任一時刻各方向的撞擊不平衡，煙粒受到的合力方向不斷改變 (1)。',
       r'Invisible air molecules hit the smoke particles rapidly and randomly (1); at any instant the impacts from different sides do not balance, so the net force on a particle keeps changing direction (1).', '2'),
     P(1, 2, r'若把煙霧室加熱，預測煙粒的運動會有甚麼改變。', r'Predict how the motion of the smoke particles would change if the smoke cell were warmed.',
       r'運動變得更劇烈／更快（空氣分子速率增加）(1)。', r'The motion becomes more vigorous / faster (the air molecules move faster) (1).', '1')],
    **figs(fig_es10)))

# ---------- explain S ----------
m_, u = 5.3e-26, 450
dp = 2 * m_ * u
Q.append(s(1, 2, 3,
    r'一粒質量為 $5.3\times10^{-26}$ kg 的氧分子以 450 m s$^{-1}$ 垂直撞向器壁，並以相同速率反彈。計算分子動量改變的大小。',
    r'An oxygen molecule of mass $5.3\times10^{-26}$ kg hits a wall perpendicularly at 450 m s$^{-1}$ and rebounds with the same speed. Calculate the magnitude of its change in momentum.',
    r'$\Delta p = 2mu = 2\times5.3\times10^{-26}\times450$ (1M) $= ' + sci(dp) + r'$ kg m s$^{-1}$ (1A)',
    r'$\Delta p = 2mu = 2\times5.3\times10^{-26}\times450$ (1M) $= ' + sci(dp) + r'$ kg m s$^{-1}$ (1A)'))

m_, u, rate, A_ = 4.8e-26, 480, 2.2e23, 1.0e-4
F_ = 2 * m_ * u * rate
pr = F_ / A_
Q.append(s(2, 3, 4,
    r'容器內的氣體分子質量為 $4.8\times10^{-26}$ kg。假設每秒有 $2.2\times10^{23}$ 粒分子以 480 m s$^{-1}$ 垂直撞擊器壁上 1.0 cm$^2$ 的面積並以相同速率反彈。估算氣體對器壁的壓強。',
    r'The gas molecules in a container have mass $4.8\times10^{-26}$ kg. Suppose that each second $2.2\times10^{23}$ molecules hit an area of 1.0 cm$^2$ of the wall perpendicularly at 480 m s$^{-1}$ and rebound with the same speed. Estimate the pressure of the gas on the wall.',
    r'每次 $\Delta p = 2mu = ' + sci(2 * m_ * u) + r'$ kg m s$^{-1}$ (1M)；$F = ' + sci(2 * m_ * u) + r'\times2.2\times10^{23} = ' + sf(F_) + r'$ N (1M)；$p = \dfrac{' + sf(F_) + r'}{1.0\times10^{-4}} = ' + sci(pr) + r'$ Pa (1A)',
    r'Each hit $\Delta p = 2mu = ' + sci(2 * m_ * u) + r'$ kg m s$^{-1}$ (1M); $F = ' + sci(2 * m_ * u) + r'\times2.2\times10^{23} = ' + sf(F_) + r'$ N (1M); $p = \dfrac{' + sf(F_) + r'}{1.0\times10^{-4}} = ' + sci(pr) + r'$ Pa (1A)'))

m_, u, Lc = 3.0e-26, 300, 0.050
F_ = m_ * u ** 2 / Lc
Q.append(s(2, 3, 4,
    r'一粒質量為 $3.0\times10^{-26}$ kg 的分子在一個邊長 0.050 m 的立方體容器內，以 300 m s$^{-1}$ 在兩個相對的壁之間垂直來回運動，與器壁作彈性碰撞。計算這粒分子對其中一個壁的平均力。',
    r'A molecule of mass $3.0\times10^{-26}$ kg moves to and fro at 300 m s$^{-1}$ perpendicularly between two opposite walls of a cubical container of side 0.050 m, colliding elastically. Calculate the average force it exerts on one of these walls.',
    r'$\Delta p = 2mu = ' + sci(2 * m_ * u) + r'$ kg m s$^{-1}$；$t = \dfrac{2L}{u} = ' + sci(2 * Lc / u) + r'$ s (1M)；$F = \dfrac{\Delta p}{t}$ (1M) $= ' + sci(F_) + r'$ N (1A)',
    r'$\Delta p = 2mu = ' + sci(2 * m_ * u) + r'$ kg m s$^{-1}$; $t = \dfrac{2L}{u} = ' + sci(2 * Lc / u) + r'$ s (1M); $F = \dfrac{\Delta p}{t}$ (1M) $= ' + sci(F_) + r'$ N (1A)'))

Q.append(s(1, 2, 3,
    r'一定質量的氣體在定温下由 3.0 L 被壓縮至 1.2 L。分子每秒撞擊單位面積器壁的次數變為原來的多少倍？簡單解釋。',
    r'A fixed mass of gas is compressed at constant temperature from 3.0 L to 1.2 L. By what factor does the number of collisions per second on each unit area of wall change? Explain briefly.',
    r'温度不變，每次撞擊的平均力不變，撞擊頻率 $\propto p \propto \dfrac1V$ (1M)；$\dfrac{3.0}{1.2} = 2.5$ 倍 (1A)',
    r'At constant temperature the average force per collision is unchanged, so the collision rate $\propto p \propto \dfrac1V$ (1M); factor $= \dfrac{3.0}{1.2} = 2.5$ (1A)'))

Q.append(s(2, 2, 3,
    r'一個剛性密封容器內的理想氣體由 47 ' + C + r' 加熱至 207 ' + C + r'。求 (i) 氣體壓強及 (ii) 分子平均動能各變為原來的多少倍。',
    r'An ideal gas in a sealed rigid container is heated from 47 ' + C + r' to 207 ' + C + r'. Find the factor by which (i) the gas pressure and (ii) the average KE of the molecules change.',
    r'$\dfrac{T_2}{T_1} = \dfrac{480}{320} = 1.5$ (1M)；(i) 壓強變為 1.5 倍，(ii) 平均動能變為 1.5 倍 (1A)',
    r'$\dfrac{T_2}{T_1} = \dfrac{480}{320} = 1.5$ (1M); (i) the pressure becomes 1.5 times and (ii) the average KE becomes 1.5 times the original (1A)'))

Q.append(s(3, 3, 4,
    r'一定質量的理想氣體在恆定壓強下由 300 K 加熱至 375 K。求 (i) 單位體積內分子數目及 (ii) 分子平均動能各變為原來的多少倍，並由此說明每秒撞擊單位面積器壁的次數會增加還是減少。',
    r'A fixed mass of ideal gas is heated at constant pressure from 300 K to 375 K. Find the factor by which (i) the number of molecules per unit volume and (ii) the average KE of the molecules change, and hence state whether the number of collisions per second on each unit area of wall increases or decreases.',
    r'(i) $V \propto T$，單位體積分子數 $\propto \dfrac1V$：變為 $\dfrac{300}{375} = 0.80$ 倍 (1A)；(ii) 平均動能 $\propto T$：變為 $\dfrac{375}{300} = 1.25$ 倍 (1A)；壓強不變而每次撞擊的力增大，所以撞擊次數減少 (1)',
    r'(i) $V \propto T$, and the number per unit volume $\propto \dfrac1V$: factor $\dfrac{300}{375} = 0.80$ (1A); (ii) average KE $\propto T$: factor $\dfrac{375}{300} = 1.25$ (1A); the pressure is constant while each collision is harder, so the collision rate decreases (1)'))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    import collections
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, q['zh'][:30]
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en'):
            assert '上題' not in q[k] and 'previous question' not in q[k]
    cnt = collections.Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == {('piston', 'MC'): 17, ('piston', 'SQ'): 10, ('piston', 'S'): 7,
                   ('ideal', 'MC'): 17, ('ideal', 'SQ'): 10, ('ideal', 'S'): 7,
                   ('explain', 'MC'): 16, ('explain', 'SQ'): 10, ('explain', 'S'): 6}, cnt
    d = collections.Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    return d, collections.Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_selfcheck()
