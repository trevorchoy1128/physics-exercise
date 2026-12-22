# A5 新題 批次 A5-b1：氣體壓強與絕對零度（kelvin）、波義耳定律（boyle）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401
import math

TOPICS = {'kelvin': {'zh': '氣體壓強與絕對零度', 'en': 'Gas pressure and absolute zero'},
          'boyle': {'zh': '波義耳定律', 'en': "Boyle's law"}}
T = 'kelvin'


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


# ---------------- 圖：方格坐標圖 ----------------
def graph(xr, yr, xlab, ylab, items='', s=0.5, xt=None, yt=None, xfmt='%g', yfmt='%g', grid=True, origin_lab=True):
    """xr=(x0,x1,dx)、yr=(y0,y1,dy)：每格 dx、dy，每格是 s cm 的正方形。
    xt、yt：每隔幾格標一次數值。items：函數 f(X, Y) 回傳 TikZ（X、Y 把數據轉為 cm）。"""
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
        if abs(v) < 1e-12 and not origin_lab:
            continue
        if abs(v) < 1e-12 and ax == 0 and ay == 0:
            continue
        b += r'\draw (%.3f,%.3f) -- ++(0,-0.08); \node[below,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {%s};' % (
            X(v), ay, X(v), ay - 0.05, (xfmt % v).replace('-', '$-$'))
    for j in range(0, ny + 1, yt):
        v = y0 + j * dy
        if abs(v) < 1e-12 and ax == 0 and ay == 0:
            continue
        b += r'\draw (%.3f,%.3f) -- ++(-0.08,0); \node[left,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {%s};' % (
            ax, Y(v), ax - 0.05, Y(v), yfmt % v)
    if ax == 0 and ay == 0 and origin_lab:
        b += r'\node[below left,font=\footnotesize,inner sep=1.5pt] at (0,0) {0};'
    if callable(items):
        b += items(X, Y)
    else:
        b += items
    return b + END


def curve(X, Y, f, a, b_, n=60, opt='thick'):
    pts = ' -- '.join('(%.3f,%.3f)' % (X(a + (b_ - a) * i / n), Y(f(a + (b_ - a) * i / n))) for i in range(n + 1))
    return r'\draw[%s] %s;' % (opt, pts)


def dot(X, Y, x, y, lab=None, pos='above right'):
    s = r'\fill (%.3f,%.3f) circle (1.5pt);' % (X(x), Y(y))
    if lab:
        s += r'\node[%s,inner sep=2pt,fill=white] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), lab)
    return s


def cross(X, Y, x, y):
    return r'\draw[line width=0.6pt] (%.3f,%.3f) -- ++(0.1,0.1) -- ++(-0.2,-0.2) ++(0,0.2) -- ++(0.2,-0.2);' % (X(x) - 0.0, Y(y) - 0.0)


# ---------------- 圖：表格 ----------------
def table(rows, hw=2.4, cw=1.45, rh=0.62):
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
        ox = {'right': r, 'left': -r}.get(side, 0)
        oy = {'above': r, 'below': -r}.get(side, 0)
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (side, x + ox, y + oy, lab)
    return s


def box_fig(L, a, b_, c):
    """長方體木箱（斜投影），a 長、b_ 闊、c 高（字串標籤）。"""
    W, H, dx, dy = 3.0, 1.4, 1.0, 0.7
    s = PIC
    s += r'\draw[thick,fill=gray!12] (0,0) rectangle (%.2f,%.2f);' % (W, H)
    s += r'\draw[thick,fill=gray!25] (0,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- cycle;' % (H, dx, H + dy, W + dx, H + dy, W, H)
    s += r'\draw[thick,fill=gray!35] (%.2f,0) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- cycle;' % (W, W + dx, dy, W + dx, H + dy, W, H)
    s += r'\draw[thick] (-0.6,0) -- (%.2f,0);' % (W + 0.1)
    s += dimh(0, W, -0.3, a)
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,below right,inner sep=1pt] {%s};' % (W + 0.25, -0.05, W + dx + 0.25, dy - 0.05, b_)
    s += dimv(-0.3, 0, H, c, 'left')
    return s + END


def flask_bath(L, extra=''):
    """燒瓶浸在水浴中，接壓強計；溫度計在水中。"""
    t = {'zh': ('壓強計', '燒瓶', '水', '加熱', '攪拌器'), 'en': ('pressure gauge', 'flask', 'water', 'heat', 'stirrer')}[L]
    s = PIC
    s += r'\fill[gray!15] (0,0) rectangle (4.2,2.9);'
    s += r'\draw[thick] (0,3.4) -- (0,0) -- (4.2,0) -- (4.2,3.4);'
    s += r'\draw (0,2.9) -- (4.2,2.9);'
    s += r'\draw[thick,fill=white] (1.25,1.35) circle (0.85);'
    s += r'\fill[white] (1.08,2.1) rectangle (1.42,3.7);'
    s += r'\draw[thick] (1.08,2.17) -- (1.08,3.7) (1.42,2.17) -- (1.42,3.7);'
    s += r'\node at (1.25,1.35) {%s};' % t[1]
    s += r'\draw[thick] (1.18,3.7) -- (1.18,4.35) -- (3.3,4.35) (1.32,3.7) -- (1.32,4.21) -- (3.3,4.21);'
    s += gauge(3.72, 4.28, 0.42, t[0], 'right')
    s += thermometer(3.0, 0.45, length=3.3, level=0.35)
    s += r'\draw[thick] (2.3,0.3) -- (2.3,3.6) (2.1,0.3) -- (2.5,0.3);'
    s += r'\node[above,font=\footnotesize] at (2.3,3.6) {%s};' % t[4]
    s += r'\node at (3.6,0.4) {%s};' % t[2]
    s += r'\draw[%s,thick] (2.1,-0.85) -- (2.1,-0.12); \node[left] at (2.1,-0.6) {%s};' % (AR, t[3])
    s += extra
    return s + END


def capillary(L):
    """毛細管空氣柱（濃硫酸柱封住），貼在米尺上，浸在水浴中。"""
    t = {'zh': ('米尺', '濃硫酸柱', '空氣柱', '水', '毛細管'), 'en': ('metre rule', 'thread of conc.\\ acid', 'air column', 'water', 'capillary tube')}[L]
    s = PIC
    s += r'\fill[gray!15] (0,0) rectangle (6.4,3.6);'
    s += r'\draw[thick] (0,4.1) -- (0,0) -- (6.4,0) -- (6.4,4.1);'
    s += r'\draw (0,3.6) -- (6.4,3.6);'
    s += r'\draw[fill=white] (1.3,0.3) rectangle (1.75,4.5);'
    for i in range(0, 21):
        yy = 0.4 + i * 0.2
        s += r'\draw[line width=0.3pt] (1.75,%.2f) -- ++(%.2f,0);' % (yy, -0.18 if i % 5 == 0 else -0.1)
    s += r'\node[above] at (1.52,4.5) {%s};' % t[0]
    s += r'\fill[white] (2.0,0.45) rectangle (2.24,4.3); \fill[white] (2.12,0.45) circle (0.12);'
    s += r'\draw[thick] (2.0,4.3) -- (2.0,0.45) arc[start angle=180,end angle=360,radius=0.12] -- (2.24,4.3);'
    s += r'\fill[black!75] (2.04,2.35) rectangle (2.2,2.75);'
    s += r'\draw[thin] (2.24,2.55) -- (2.85,2.85) node[right,font=\footnotesize] {%s};' % t[1]
    s += r'\draw[thin] (2.24,1.4) -- (2.85,1.4) node[right,font=\footnotesize] {%s};' % t[2]
    s += r'\draw[thin] (2.24,3.7) -- (2.85,4.0) node[right,font=\footnotesize] {%s};' % t[4]
    s += thermometer(0.65, 0.5, length=2.6, level=0.4)
    s += r'\node at (5.8,0.4) {%s};' % t[3]
    return s + END


def column_app(L, lab_len=None):
    """波義耳定律空氣柱實驗：玻璃管頂封閉，油封住空氣柱；油儲器接壓強計及打氣筒。"""
    t = {'zh': ('空氣柱', '油', '刻度尺', '壓強計', '接打氣筒', '活門'),
         'en': ('air column', 'oil', 'scale', 'pressure gauge', 'to foot pump', 'valve')}[L]
    s = PIC
    s += r'\fill[gray!35] (1.0,0.6) rectangle (1.4,2.2);'
    s += r'\draw[thick] (1.0,0.6) -- (1.0,4.6) arc[start angle=180,end angle=0,radius=0.2] -- (1.4,0.6);'
    s += r'\draw[thin] (1.36,4.5) -- (2.0,5.0) node[right] {%s};' % t[0]
    s += r'\draw[fill=white] (0.2,0.6) rectangle (0.62,4.8);'
    for i in range(0, 21):
        yy = 0.7 + i * 0.2
        s += r'\draw[line width=0.3pt] (0.62,%.2f) -- ++(%.2f,0);' % (yy, -0.2 if i % 5 == 0 else -0.11)
    s += r'\node[above] at (0.41,4.8) {%s};' % t[2]
    s += r'\fill[gray!35] (0.7,-0.6) rectangle (3.4,0.6);'
    s += r'\draw[thick] (0.7,-0.6) rectangle (3.4,0.6);'
    s += r'\fill[gray!35] (1.02,0.55) rectangle (1.38,0.66);'
    s += r'\node at (2.2,-0.25) {%s};' % t[1]
    s += r'\draw[thick] (2.8,0.6) -- (2.8,1.6) (3.0,0.6) -- (3.0,1.6);'
    s += r'\fill[gray!35] (2.82,0.6) rectangle (2.98,1.6);'
    s += gauge(2.9, 2.02, 0.42, t[3], 'right')
    s += r'\draw[thick] (3.4,-0.1) -- (4.4,-0.1) (3.4,0.1) -- (4.4,0.1);'
    s += r'\draw[thick,fill=white] (3.9,0) circle (0.16); \draw[thick] (3.78,-0.12) -- (4.02,0.12);'
    s += r'\node[below,inner sep=3pt] at (3.9,-0.16) {%s};' % t[5]
    s += r'\node[right] at (4.4,0) {%s};' % t[4]
    if lab_len:
        s += dimv(1.65, 2.2, 4.6, lab_len)
    return s + END


def syringe_fig(L, vread=None, sensor=True, force=None):
    """出口接壓強感應器（或壓強計）的注射器，柱塞在右。"""
    t = {'zh': ('壓強感應器', '數據記錄器', '注射器', '壓強計'), 'en': ('pressure sensor', 'data logger', 'syringe', 'pressure gauge')}[L]
    s = PIC
    s += r'\draw[thick] (1.2,-0.4) -- (5.6,-0.4) (1.2,0.4) -- (5.6,0.4) (1.2,-0.4) -- (1.2,-0.12) -- (0.6,-0.12) (1.2,0.4) -- (1.2,0.12) -- (0.6,0.12);'
    s += r'\draw[thick] (5.6,-0.6) -- (5.6,0.6);'
    for i in range(0, 11):
        x = 1.4 + i * 0.4
        s += r'\draw[line width=0.3pt] (%.2f,0.4) -- ++(0,%.2f);' % (x, -0.2 if i % 5 == 0 else -0.11)
    s += r'\fill[gray!60] (4.0,-0.38) rectangle (4.18,0.38);'
    s += r'\draw[thick] (4.18,-0.08) rectangle (6.6,0.08); \draw[thick] (6.6,-0.45) rectangle (6.75,0.45);'
    s += r'\node[below,inner sep=3pt] at (3.4,-0.4) {%s};' % t[2]
    if force:
        s += r'\draw[very thick,%s] (7.6,0) -- (6.8,0) node[pos=0,right] {%s};' % (AR, force)
    if sensor:
        s += r'\draw[thick,fill=white] (-2.0,-0.35) rectangle (0.6,0.35); \node[font=\footnotesize] at (-0.7,0) {%s};' % t[0]
        s += r'\draw[thick] (-0.7,0.35) -- (-0.7,1.0); \draw[thick,fill=white] (-1.9,1.0) rectangle (0.5,1.6); \node[font=\footnotesize] at (-0.7,1.3) {%s};' % t[1]
    else:
        s += r'\draw[thick] (0.6,-0.12) -- (0.0,-0.12) -- (0.0,0.6) (0.6,0.12) -- (0.24,0.12) -- (0.24,0.6);'
        s += gauge(0.12, 1.0, 0.42, t[3], 'left')
    if vread:
        s += r'\node[above,inner sep=3pt] at (3.4,0.4) {%s};' % vread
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


def pump_fig(L, l1):
    t = {'zh': ('柱塞', '活門', '往輪胎', '打氣筒'), 'en': ('plunger', 'valve', 'to tyre', 'pump barrel')}[L]
    s = PIC
    s += r'\draw[thick] (0,0) -- (5.0,0) -- (5.0,0.38) (0,0) -- (0,1.0) -- (5.0,1.0) -- (5.0,0.62);'
    s += r'\draw[thick] (5.0,0.38) -- (6.4,0.38) (5.0,0.62) -- (6.4,0.62) node[right] {%s};' % t[2]
    s += r'\fill[gray!60] (5.0,0.38) -- (5.25,0.5) -- (5.0,0.62) -- cycle; \draw[thin] (5.15,0.6) -- (5.5,1.3) node[above] {%s};' % t[1]
    s += r'\fill[gray!60] (0.8,0.02) rectangle (1.0,0.98);'
    s += r'\draw[thick] (0.8,0.42) -- (-1.2,0.42) (0.8,0.58) -- (-1.2,0.58) (-1.2,0.0) -- (-1.2,1.0);'
    s += r'\draw[thin] (0.9,0.98) -- (0.6,1.5) node[above] {%s};' % t[0]
    s += r'\node[below,inner sep=2pt] at (2.5,-0.75) {%s};' % t[3]
    s += dimh(1.0, 5.0, -0.25, l1)
    return s + END


def bell_fig(L, h, hw):
    t = {'zh': ('海面', '空氣', '海水', '潛水鐘'), 'en': ('sea surface', 'air', 'sea water', 'diving bell')}[L]
    s = PIC
    s += r'\fill[gray!15] (-0.5,-3.6) rectangle (5.0,0);'
    s += r'\draw (-0.5,0) -- (5.0,0) node[right] {%s};' % t[0]
    s += r'\fill[white] (1.5,-3.0) rectangle (3.3,-1.0);'
    s += r'\fill[gray!15] (1.5,-3.0) rectangle (3.3,-2.2);'
    s += r'\draw (1.5,-2.2) -- (3.3,-2.2);'
    s += r'\draw[very thick] (1.5,-3.0) -- (1.5,-1.0) -- (3.3,-1.0) -- (3.3,-3.0);'
    s += r'\draw[thin] (2.4,-0.7) -- (2.4,-1.0); \draw[thin] (2.4,-0.7) -- (2.4,0) ;'
    s += r'\node at (2.4,-1.6) {%s};' % t[1]
    s += r'\node at (0.5,-3.1) {%s};' % t[2]
    s += r'\node[left] at (1.4,-1.3) {%s};' % t[3]
    s += dimv(3.6, -3.0, -1.0, h)
    s += dimv(3.0, -3.0, -2.2, hw, 'left')
    return s + END


def hook_fig(L):
    t = {'zh': ('牆', '吸盤', '掛鈎'), 'en': ('wall', 'suction cup', 'hook')}[L]
    s = PIC
    s += r'\fill[gray!25] (-0.5,-1.6) rectangle (0,1.6); \draw[thick] (0,-1.6) -- (0,1.6);'
    s += r'\node[rotate=90] at (-0.25,0) {%s};' % t[0]
    s += r'\draw[thick,fill=gray!8] (0,1.0) .. controls (0.35,0.9) and (0.55,0.4) .. (0.6,0.15) -- (0.95,0.15) -- (0.95,-0.15) -- (0.6,-0.15) .. controls (0.55,-0.4) and (0.35,-0.9) .. (0,-1.0);'
    s += r'\draw[thick] (0.95,0) -- (1.35,0) -- (1.35,-0.6) arc[start angle=180,end angle=360,radius=0.18] -- (1.71,-0.45);'
    s += r'\draw[very thick,%s] (1.53,-0.85) -- (1.53,-1.75) node[below] {$W$};' % AR
    s += r'\draw[thin] (0.4,0.75) -- (1.0,1.2) node[right] {%s};' % t[1]
    s += r'\draw[thin] (1.35,-0.3) -- (2.0,-0.1) node[right] {%s};' % t[2]
    s += dimv(-0.75, -1.0, 1.0, '$d$', 'left')
    return s + END


# ---------------- MC / SQ / S helper ----------------
CHECK = []
_LET = list('ABCD' * 13)[:50]
import random as _r
_r.Random(515).shuffle(_LET)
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


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


Q = []


def side(f1, f2, dx, dy=0.0, title=None):
    """把圖 f2（例如表格）放在圖 f1 右邊：f2 平移 (dx, dy)。title 放在 f2 上方。"""
    a = f1[len(PIC):-len(END)] if f1.startswith(PIC) else f1
    b_ = f2[len(PIC):-len(END)]
    s = PIC + a + r'\begin{scope}[shift={(%.2f,%.2f)}]' % (dx, dy) + b_
    if title:
        s += r'\node[above] at (1.5,0.05) {%s};' % title
    return s + r'\end{scope}' + END

# =====================================================================
# 課題 kelvin：MC 17
# =====================================================================
T = 'kelvin'

# K1 易：箱底壓強
F, a, b = 360, 0.60, 0.40
A = a * b
p = F / A
Q.append(mc(1,
    r'一個重 360 N 的長方體木箱平放在水平地面上，箱底是 0.60 m × 0.40 m 的長方形。木箱對地面的壓強是多少？',
    r'A rectangular wooden box of weight 360 N rests on horizontal ground. Its base is a 0.60 m × 0.40 m rectangle. What is the pressure exerted by the box on the ground?',
    '%s Pa' % sf(p, 2), ['%s Pa' % sf(F * A, 3), '%s Pa' % sf(F / b, 3), '%s Pa' % sf(F / (2 * A), 3)],
    r'$A=0.60\times0.40=%s$ m$^2$，$p=\dfrac{F}{A}=\dfrac{360}{%s}=%s$ Pa。$%s$ Pa 是把 $F$ 乘 $A$；$%s$ Pa 只除以闊度 0.40 m；$%s$ Pa 是把面積錯計成 $2A$。' % (sf(A, 2), sf(A, 2), sf(p, 2), sf(F * A, 3), sf(F / b, 3), sf(F / (2 * A), 3)),
    r'$A=0.60\times0.40=%s$ m$^2$, $p=\dfrac{F}{A}=\dfrac{360}{%s}=%s$ Pa. $%s$ Pa multiplies $F$ by $A$; $%s$ Pa divides by the width 0.40 m only; $%s$ Pa takes the area as $2A$.' % (sf(A, 2), sf(A, 2), sf(p, 2), sf(F * A, 3), sf(F / b, 3), sf(F / (2 * A), 3))))

# K2 易：−40 °C 轉 K
Q.append(mc(1,
    r'在極地，氣溫可低至 $-40$ %s。這溫度以開氏溫標表示是多少？' % C,
    r'In polar regions the air temperature can drop to $-40$ %s. What is this temperature on the kelvin scale?' % C,
    '233 K', ['313 K', '$-233$ K', '40 K'],
    r'$T=\theta+273=-40+273=233$ K。313 K 是誤把 40 加上 273；$-233$ K 是正負號弄錯（開氏溫度不可能是負數）；40 K 是沒有換算。',
    r'$T=\theta+273=-40+273=233$ K. 313 K adds +40 to 273; $-233$ K has the wrong sign (a kelvin temperature cannot be negative); 40 K is not converted at all.'))

# K3 易：Pa → kPa
Q.append(mc(1,
    r'一個氣壓計的讀數是 $8.6\times10^{4}$ Pa。這讀數以 kPa 表示是多少？',
    r'A barometer reads $8.6\times10^{4}$ Pa. What is this reading in kPa?',
    '86 kPa', ['8.6 kPa', '860 kPa', '$8.6\\times10^{7}$ kPa'],
    r'1 kPa = 1000 Pa，$8.6\times10^{4}\div1000=86$ kPa。8.6 kPa 及 860 kPa 是小數點移錯位；$8.6\times10^{7}$ kPa 是乘了 1000 而不是除。',
    r'1 kPa = 1000 Pa, so $8.6\times10^{4}\div1000=86$ kPa. 8.6 kPa and 860 kPa shift the decimal point wrongly; $8.6\times10^{7}$ kPa multiplies by 1000 instead of dividing.'))

# K4 中：溫標判斷題
Q.append(mc(2,
    r'下列哪些陳述是正確的？\\(1) 溫度上升 25 %s 等於溫度上升 25 K。\\(2) 物體由 20 %s 加熱至 40 %s，其開氏溫度加倍。\\(3) 0 K 是理論上可能的最低溫度。' % (C, C, C),
    r'Which of the following statements is/are correct?\\(1) A rise in temperature of 25 %s is equal to a rise of 25 K.\\(2) When a body is heated from 20 %s to 40 %s, its kelvin temperature is doubled.\\(3) 0 K is the lowest temperature theoretically possible.' % (C, C, C),
    st('13'), [st('1'), st('2'), st('23')],
    r'(1) 正確：攝氏度與開爾文的每一度大小相同。(2) 錯誤：$\dfrac{313}{293}=1.07$，並非 2 倍。(3) 正確：絕對零度是最低溫度。',
    r'(1) Correct: one degree Celsius has the same size as one kelvin. (2) Wrong: $\dfrac{313}{293}=1.07$, not 2. (3) Correct: absolute zero is the lowest temperature.'))

# K5 難：p–θ 數據外推（兩點在 10 °C 及 90 °C）
t1, p1, t2, p2 = 10.0, 104.0, 90.0, 134.8
m = (p2 - p1) / (t2 - t1)
th0 = t1 - p1 / m
Q.append(mc(3,
    r'一名學生在定容下量度燒瓶內空氣的壓強 $p$。空氣在 10 %s 時 $p=104.0$ kPa，在 90 %s 時 $p=134.8$ kPa。假設 $p$ 與攝氏溫度 $\theta$ 成線性關係，把 $p$–$\theta$ 線外推至 $p=0$，所得的絕對零度估計值是多少？' % (C, C),
    r'A student measures the pressure $p$ of the air in a flask at constant volume. At 10 %s, $p=104.0$ kPa; at 90 %s, $p=134.8$ kPa. Assuming $p$ varies linearly with the Celsius temperature $\theta$, the $p$–$\theta$ line is extrapolated to $p=0$. What is the estimate of absolute zero obtained?' % (C, C),
    r'$%s$ %s' % (sf(th0, 3), C), [r'$%s$ %s' % (sf(-p1 / m, 3), C), r'$%s$ %s' % (sf(-(p2 / m), 3), C), r'$-273$ %s' % C],
    r'斜率 $=\dfrac{134.8-104.0}{90-10}=%s$ kPa %s$^{-1}$。由 10 %s 再下降 $\dfrac{104.0}{%s}=%s$ %s，所以 $\theta=10-%s=%s$ %s。$%s$ %s 忘記由 10 %s（而非 0 %s）起計；$%s$ %s 用了 90 %s 的壓強卻由 0 %s 起計；$-273$ %s 是理論值而非由數據求得。' % (
        sf(m, 3), C, C, sf(m, 3), sf(p1 / m, 3), C, sf(p1 / m, 3), sf(th0, 3), C, sf(-p1 / m, 3), C, C, C, sf(-p2 / m, 3), C, C, C, C),
    r'Slope $=\dfrac{134.8-104.0}{90-10}=%s$ kPa %s$^{-1}$. From 10 %s the temperature must fall a further $\dfrac{104.0}{%s}=%s$ %s, so $\theta=10-%s=%s$ %s. $%s$ %s forgets to start from 10 %s (not 0 %s); $%s$ %s uses the pressure at 90 %s but counts from 0 %s; $-273$ %s is the theoretical value, not obtained from the data.' % (
        sf(m, 3), C, C, sf(m, 3), sf(p1 / m, 3), C, sf(p1 / m, 3), sf(th0, 3), C, sf(-p1 / m, 3), C, C, C, sf(-p2 / m, 3), C, C, C, C)))

# K6 中：開氏溫度加倍
Q.append(mc(2,
    r'一定質量的氣體最初的溫度是 27 %s。若要使氣體的開氏溫度加倍，氣體須被加熱至多少 %s？' % (C, C),
    r'A fixed mass of gas is initially at 27 %s. To what temperature in %s must the gas be heated so that its kelvin temperature is doubled?' % (C, C),
    r'327 %s' % C, [r'54 %s' % C, r'600 %s' % C, r'300 %s' % C],
    r'$T_1=27+273=300$ K，$T_2=600$ K，$\theta_2=600-273=327$ %s。54 %s 是把攝氏溫度直接加倍；600 %s 忘記把 600 K 換回攝氏；300 %s 是把 300 K 當成攝氏溫度。' % (C, C, C, C),
    r'$T_1=27+273=300$ K, $T_2=600$ K, $\theta_2=600-273=327$ %s. 54 %s doubles the Celsius temperature; 600 %s forgets to convert 600 K back to Celsius; 300 %s treats 300 K as a Celsius temperature.' % (C, C, C, C)))

# K7 中：圖釘尖壓強（mm² 轉 m²）
F, Amm = 20.0, 0.40
p = F / (Amm * 1e-6)
Q.append(mc(2,
    r'用 20 N 的力把一枚圖釘按進木板。圖釘尖端與木板接觸的面積是 0.40 mm$^2$。尖端對木板的壓強是多少？',
    r'A drawing pin is pushed into a wooden board with a force of 20 N. The area of contact between the tip of the pin and the board is 0.40 mm$^2$. What is the pressure exerted by the tip on the board?',
    r'$%s$ Pa' % sci(p, 2), [r'$%s$ Pa' % sci(F / Amm, 2), r'$%s$ Pa' % sci(F / (Amm * 1e-3), 2), r'$%s$ Pa' % sci(F / (Amm * 1e-4), 2)],
    r'$0.40$ mm$^2=0.40\times10^{-6}$ m$^2$，$p=\dfrac{20}{0.40\times10^{-6}}=%s$ Pa。$%s$ Pa 沒有換算面積；$%s$ Pa 把 1 mm$^2$ 當成 $10^{-3}$ m$^2$；$%s$ Pa 把 mm$^2$ 當成 cm$^2$ 換算（$10^{-4}$）。' % (sci(p, 2), sci(F / Amm, 2), sci(F / (Amm * 1e-3), 2), sci(F / (Amm * 1e-4), 2)),
    r'$0.40$ mm$^2=0.40\times10^{-6}$ m$^2$, $p=\dfrac{20}{0.40\times10^{-6}}=%s$ Pa. $%s$ Pa does not convert the area; $%s$ Pa takes 1 mm$^2$ as $10^{-3}$ m$^2$; $%s$ Pa converts as if it were cm$^2$ ($10^{-4}$).' % (sci(p, 2), sci(F / Amm, 2), sci(F / (Amm * 1e-3), 2), sci(F / (Amm * 1e-4), 2))))

# K8 中：大氣對書面的力
pa, Ab = 1.0e5, 0.30 * 0.20
F = pa * Ab
Q.append(mc(2,
    r'一本書平放在桌上，書的封面是 30 cm × 20 cm 的長方形。大氣壓強是 $1.0\times10^{5}$ Pa。大氣作用於封面的力是多少？',
    r'A book lies flat on a table. Its front cover is a 30 cm × 20 cm rectangle. The atmospheric pressure is $1.0\times10^{5}$ Pa. What is the force exerted by the atmosphere on the front cover?',
    r'$%s$ N' % sci(F, 2), [r'$%s$ N' % sci(pa * 600, 2), r'$%s$ N' % sci(pa * 0.006, 2), r'$%s$ N' % sci(pa / Ab, 2)],
    r'$A=0.30\times0.20=0.060$ m$^2$，$F=pA=(1.0\times10^{5})(0.060)=%s$ N。$%s$ N 用了 600 cm$^2$ 而沒有轉 m$^2$；$%s$ N 把 600 cm$^2$ 錯轉成 0.006 m$^2$；$%s$ N 是 $p\div A$。' % (sci(F, 2), sci(pa * 600, 2), sci(pa * 0.006, 2), sci(pa / Ab, 2)),
    r'$A=0.30\times0.20=0.060$ m$^2$, $F=pA=(1.0\times10^{5})(0.060)=%s$ N. $%s$ N uses 600 cm$^2$ without converting to m$^2$; $%s$ N wrongly converts 600 cm$^2$ to 0.006 m$^2$; $%s$ N is $p\div A$.' % (sci(F, 2), sci(pa * 600, 2), sci(pa * 0.006, 2), sci(pa / Ab, 2))))

# K9 中：兩條 p–θ 線（不同氣體量）有何共同點
Q.append(mc(2,
    r'兩個體積相同的剛性容器 X 及 Y 分別載有不同質量的空氣，Y 內的空氣較多。分別在定容下把 X 及 Y 加熱，並畫出氣體壓強 $p$ 對攝氏溫度 $\theta$ 的圖線，再把兩條線外推。下列哪項描述最正確？',
    r'Two rigid containers X and Y of the same volume contain different masses of air; Y contains more air. Each is heated at constant volume, the pressure $p$ of the gas is plotted against the Celsius temperature $\theta$, and both lines are extrapolated. Which of the following is the best description?',
    (r'兩條線的斜率不同，但與 $\theta$ 軸相交於同一點（約 $-273$ %s）。' % C, r'The two lines have different slopes but cut the $\theta$-axis at the same point (about $-273$ %s).' % C),
    [(r'兩條線互相平行，與 $\theta$ 軸相交於不同點。', r'The two lines are parallel and cut the $\theta$-axis at different points.'),
     (r'兩條線都穿過原點，但 Y 的線較陡。', r'Both lines pass through the origin, but the line for Y is steeper.'),
     (r'兩條線的斜率不同，Y 的線與 $\theta$ 軸相交於較高的溫度。', r'The lines have different slopes, and the line for Y cuts the $\theta$-axis at a higher temperature.')],
    r'在定容下 $p\propto T$，壓強外推至零的溫度一定是絕對零度 $-273$ %s，與氣體多少無關；Y 的氣體較多，同一溫度下壓強較大，所以線較陡。$p$–$\theta$ 線不會穿過原點（0 %s 時壓強不是零）。' % (C, C),
    r'At constant volume $p\propto T$, so the pressure extrapolates to zero at absolute zero, $-273$ %s, whatever the amount of gas. Y has more gas, so at the same temperature its pressure is higher and its line is steeper. A $p$–$\theta$ line does not pass through the origin (the pressure is not zero at 0 %s).' % (C, C)))

# K10 易：溫度差
Q.append(mc(1,
    r'一杯水的溫度由 300 K 上升至 350 K。以攝氏度表示，水的溫度上升了多少？',
    r'The temperature of a cup of water rises from 300 K to 350 K. What is the rise in temperature in degrees Celsius?',
    r'50 %s' % C, [r'323 %s' % C, r'77 %s' % C, r'$-223$ %s' % C],
    r'溫度差在兩種溫標的數值相同：$350-300=50$ K $=50$ %s。323 %s 是 $50+273$；77 %s 是 350 K 換成攝氏；$-223$ %s 是 $50-273$。' % (C, C, C, C),
    r'A temperature difference has the same value on both scales: $350-300=50$ K $=50$ %s. 323 %s is $50+273$; 77 %s is 350 K in Celsius; $-223$ %s is $50-273$.' % (C, C, C, C)))

# K11 中：10 °C → 20 °C 開氏溫度之比
r_ = 293 / 283
Q.append(mc(2,
    r'一名學生說：「把一定質量的氣體由 10 %s 加熱至 20 %s，氣體的溫度加倍了。」氣體最終與最初的開氏溫度之比 $\dfrac{T_2}{T_1}$ 實際是多少？' % (C, C),
    r'A student says, "When a fixed mass of gas is heated from 10 %s to 20 %s, its temperature is doubled." What is the actual ratio of the final to the initial kelvin temperature, $\dfrac{T_2}{T_1}$?' % (C, C),
    sf(r_, 3), ['2.00', sf(283 / 293, 3), '0.500'],
    r'$T_1=283$ K，$T_2=293$ K，$\dfrac{T_2}{T_1}=\dfrac{293}{283}=%s$。2.00 是直接用攝氏溫度計；%s 是把比倒轉；0.500 是用攝氏溫度並把比倒轉（$10\div20$）。' % (sf(r_, 3), sf(283 / 293, 3)),
    r'$T_1=283$ K, $T_2=293$ K, $\dfrac{T_2}{T_1}=\dfrac{293}{283}=%s$. 2.00 uses Celsius temperatures; %s inverts the ratio; 0.500 uses Celsius temperatures and inverts the ratio ($10\div20$).' % (sf(r_, 3), sf(283 / 293, 3))))

# K12 中：空氣柱長度 V–θ 外推
l1_, l2_ = 12.0, 14.4
m = (l2_ - l1_) / (80 - 20)
th0 = 20 - l1_ / m
Q.append(mc(2,
    r'一條均勻毛細管內封住了一段乾燥空氣柱，空氣的壓強保持不變。空氣柱長度在 20 %s 時是 12.0 cm，在 80 %s 時是 14.4 cm。假設長度與攝氏溫度成線性關係，外推至長度為零時的溫度是多少？' % (C, C),
    r'A column of dry air is trapped in a uniform capillary tube and its pressure is kept constant. The length of the air column is 12.0 cm at 20 %s and 14.4 cm at 80 %s. Assuming the length varies linearly with the Celsius temperature, what is the temperature at which the length would become zero by extrapolation?' % (C, C),
    r'$%s$ %s' % (sf(th0, 3), C), [r'$%s$ %s' % (sf(-l1_ / m, 3), C), r'$%s$ %s' % (sf(-l2_ / m + 0, 3), C), r'$%s$ %s' % (sf(-(l1_ / m) + 80, 3), C)],
    r'斜率 $=\dfrac{14.4-12.0}{80-20}=%s$ cm %s$^{-1}$。由 20 %s 要再下降 $\dfrac{12.0}{%s}=%s$ %s，所以 $\theta=20-%s=%s$ %s。$%s$ %s 由 0 %s 起計；$%s$ %s 用 80 %s 的長度卻由 0 %s 起計；$%s$ %s 錯由 80 %s 起計。' % (
        sf(m, 2), C, C, sf(m, 2), sf(l1_ / m, 3), C, sf(l1_ / m, 3), sf(th0, 3), C, sf(-l1_ / m, 3), C, C, sf(-l2_ / m, 3), C, C, C, sf(-(l1_ / m) + 80, 3), C, C),
    r'Slope $=\dfrac{14.4-12.0}{80-20}=%s$ cm %s$^{-1}$. From 20 %s the temperature must fall a further $\dfrac{12.0}{%s}=%s$ %s, so $\theta=20-%s=%s$ %s. $%s$ %s counts from 0 %s; $%s$ %s uses the length at 80 %s but counts from 0 %s; $%s$ %s wrongly counts from 80 %s.' % (
        sf(m, 2), C, C, sf(m, 2), sf(l1_ / m, 3), C, sf(l1_ / m, 3), sf(th0, 3), C, sf(-l1_ / m, 3), C, C, sf(-l2_ / m, 3), C, C, C, sf(-(l1_ / m) + 80, 3), C, C)))

# K13 難：吸盤淨力
pa, pin, r = 1.0e5, 0.30e5, 0.020
A = math.pi * r ** 2
F = (pa - pin) * A
Q.append(mc(3,
    r'一個圓形吸盤緊貼在光滑的牆上，吸盤與牆之間的空間的半徑是 2.0 cm，內裏空氣的壓強是 $0.30\times10^{5}$ Pa。大氣壓強是 $1.0\times10^{5}$ Pa。空氣把吸盤壓向牆的淨力是多少？',
    r'A circular suction cup is stuck on a smooth wall. The space between the cup and the wall has a radius of 2.0 cm, and the air inside it has a pressure of $0.30\times10^{5}$ Pa. The atmospheric pressure is $1.0\times10^{5}$ Pa. What is the net force by the air pressing the cup against the wall?',
    '%s N' % sf(F, 2), ['%s N' % sf(pa * A, 3), '%s N' % sf(pin * A, 2), '%s N' % sf((pa - pin) * math.pi * 0.04 ** 2, 3)],
    r'$A=\pi(0.020)^2=%s$ m$^2$，淨力 $=(p_0-p_\text{內})A=(0.70\times10^{5})(%s)=%s$ N。%s N 忘記減去吸盤內空氣的壓強；%s N 只計內部空氣的力；%s N 誤把直徑 4.0 cm 當作半徑。' % (sci(A, 3), sci(A, 3), sf(F, 2), sf(pa * A, 3), sf(pin * A, 2), sf((pa - pin) * math.pi * 0.04 ** 2, 3)),
    r'$A=\pi(0.020)^2=%s$ m$^2$, net force $=(p_0-p_\text{in})A=(0.70\times10^{5})(%s)=%s$ N. %s N forgets to subtract the pressure of the air inside; %s N is the force of the inside air only; %s N wrongly uses a radius of 4.0 cm.' % (sci(A, 3), sci(A, 3), sf(F, 2), sf(pa * A, 3), sf(pin * A, 2), sf((pa - pin) * math.pi * 0.04 ** 2, 3))))

# K14 中：定容下壓強變 1.5 倍
T2 = 1.5 * 273
Q.append(mc(2,
    r'一個密封剛性容器內的氣體在 0 %s 時的壓強是 $p_0$。氣體要被加熱至多少 %s，壓強才會變為 $1.5p_0$？' % (C, C),
    r'The gas in a sealed rigid container has a pressure $p_0$ at 0 %s. To what temperature in %s must the gas be heated so that its pressure becomes $1.5p_0$?' % (C, C),
    r'%s %s' % (sf(T2 - 273, 3), C), [r'%s %s' % (sf(T2, 3), C), r'0 %s' % C, r'%s %s' % (sf(T2 + 273, 3), C)],
    r'定容下 $p\propto T$：$T_2=1.5\times273=%s$ K，$\theta_2=%s-273=%s$ %s。%s %s 忘記把 K 換回 %s；0 %s 是把攝氏溫度 $0\times1.5$；%s %s 是把 K 換成 %s 時錯把 273 加上而不是減去。' % (sf(T2, 4), sf(T2, 4), sf(T2 - 273, 3), C, sf(T2, 3), C, C, C, sf(T2 + 273, 3), C, C),
    r'At constant volume $p\propto T$: $T_2=1.5\times273=%s$ K, $\theta_2=%s-273=%s$ %s. %s %s forgets to convert K back to %s; 0 %s multiplies the Celsius temperature, $0\times1.5$; %s %s adds 273 instead of subtracting it when converting K to %s.' % (sf(T2, 4), sf(T2, 4), sf(T2 - 273, 3), C, sf(T2, 3), C, C, C, sf(T2 + 273, 3), C, C)))

# K15 易：壓強單位
Q.append(mc(1,
    r'壓強的單位 Pa 等於下列哪一個？',
    r'The unit of pressure, Pa, is equivalent to which of the following?',
    r'N m$^{-2}$', [r'N m', r'N m$^{2}$', r'N m$^{-1}$'],
    r'$p=\dfrac{F}{A}$，單位是 N ÷ m$^2$ = N m$^{-2}$。N m 是力矩或功的單位；N m$^2$ 是把 $F$ 乘 $A$；N m$^{-1}$ 是力除以長度。',
    r'$p=\dfrac{F}{A}$, so the unit is N ÷ m$^2$ = N m$^{-2}$. N m is the unit of moment or work; N m$^2$ comes from $F$ times $A$; N m$^{-1}$ is force per unit length.'))

# K16 易：最低溫度
Q.append(mc(1,
    r'下列哪一個溫度最低？',
    r'Which of the following temperatures is the lowest?',
    r'$-30$ %s' % C, ['250 K', r'$-20$ %s' % C, '255 K'],
    r'換成開氏：$-30$ %s = 243 K、$-20$ %s = 253 K，所以 $-30$ %s（243 K）低於 250 K 及 255 K，是最低。' % (C, C, C),
    r'In kelvin: $-30$ %s = 243 K and $-20$ %s = 253 K, so $-30$ %s (243 K) is lower than 250 K and 255 K; it is the lowest.' % (C, C, C)))

# K17 難：影響外推結果的因素
Q.append(mc(3,
    r'一名學生把一個連接壓強計的密封燒瓶浸在水浴中，在不同水溫下量度燒瓶內空氣的壓強，再由 $p$–$\theta$ 圖外推求絕對零度。下列哪些改變\underline{不會}令所得的估計值改變？\\(1) 改用容積較大的燒瓶。\\(2) 開始時在燒瓶內困住較高壓強的空氣。\\(3) 每次加熱後未等燒瓶內空氣與水溫度相同便立即讀數。',
    r'A student immerses a sealed flask connected to a pressure gauge in a water bath. The pressure of the air in the flask is measured at different water temperatures, and absolute zero is found by extrapolating the $p$–$\theta$ graph. Which of the following changes would \underline{not} alter the estimate obtained?\\(1) Using a flask of larger volume.\\(2) Trapping air at a higher initial pressure in the flask.\\(3) Taking each reading immediately after heating, before the air in the flask reaches the temperature of the water.',
    st('12'), [st('1'), st('3'), st('123')],
    r'定容下 $p\propto T$，不論燒瓶容積或空氣多少，$p$–$\theta$ 線都會外推至同一點，所以 (1)、(2) 不影響（只改變斜率）。(3) 空氣溫度低於溫度計讀數，量得的壓強偏低，圖線形狀改變，估計值會改變。',
    r'At constant volume $p\propto T$, so whatever the volume of the flask or the amount of air, the $p$–$\theta$ line extrapolates to the same point; (1) and (2) only change the slope. In (3) the air is cooler than the thermometer reading, so the measured pressures are too low and the estimate changes.'))

# =====================================================================
# 課題 kelvin：SQ 10
# =====================================================================

# KS1 易：木箱不同面放置的壓强
W_ = 480.0
d1, d2, d3 = 0.80, 0.50, 0.30
Aa, Ab_, Ac = d1 * d2, d1 * d3, d2 * d3
Q.append(sq(1,
    r'圖中是一個重 480 N 的長方體木箱，尺寸為 0.80 m × 0.50 m × 0.30 m。木箱可以用不同的面平放在水平地面上。',
    r'The figure shows a rectangular wooden box of weight 480 N with dimensions 0.80 m × 0.50 m × 0.30 m. The box can rest on horizontal ground on different faces.',
    [P(2, 2, r'木箱以 0.80 m × 0.50 m 的面放在地上。求木箱對地面的壓強。',
       r'The box rests on its 0.80 m × 0.50 m face. Find the pressure exerted by the box on the ground.',
       r'$A=0.80\times0.50=%s$ m$^2$ \quad 1M\\$p=\dfrac{480}{%s}=%s$ Pa \quad 1A' % (sf(Aa, 2), sf(Aa, 2), sf(W_ / Aa, 3)),
       r'$A=0.80\times0.50=%s$ m$^2$ \quad 1M\\$p=\dfrac{480}{%s}=%s$ Pa \quad 1A' % (sf(Aa, 2), sf(Aa, 2), sf(W_ / Aa, 3)), '1M+1A'),
     P(2, 3, r'木箱應以哪一個面放在地上，對地面的壓強才會最大？求這個最大壓強。',
       r'On which face should the box rest so that the pressure on the ground is the greatest? Find this greatest pressure.',
       r'以 0.50 m × 0.30 m（面積最小）的面放在地上 \quad 1\\$p=\dfrac{480}{%s}=%s$ Pa \quad 1A' % (sf(Ac, 2), sf(W_ / Ac, 4)),
       r'The 0.50 m × 0.30 m face (smallest area) \quad 1\\$p=\dfrac{480}{%s}=%s$ Pa \quad 1A' % (sf(Ac, 2), sf(W_ / Ac, 4)), '1+1A')],
    fig=box_fig('zh', '0.80 m', '0.50 m', '0.30 m')))

# KS2 中：燒瓶水浴實驗 + 數據表
ths = [20, 40, 60, 80]
# 略帶實驗誤差的數據
ps = [101.0, 107.6, 114.5, 121.3]
m = (ps[-1] - ps[0]) / (ths[-1] - ths[0])
th0 = ths[0] - ps[0] / m
rows_zh = [(r'$\theta$ / %s' % C, [str(t) for t in ths]), (r'$p$ / kPa', ['%.1f' % v for v in ps])]
Q.append(sq(2,
    r'一名學生用圖 1 的裝置研究定容下燒瓶內空氣的壓強 $p$ 與溫度 $\theta$ 的關係。燒瓶完全浸在水中，所得結果見表 1。',
    r'A student uses the set-up in Figure 1 to study how the pressure $p$ of the air in a flask varies with the temperature $\theta$ at constant volume. The flask is completely immersed in the water. The results are shown in Table 1.',
    [P(2, 3, r'為何 (i) 燒瓶要完全浸在水中，及 (ii) 每次讀數前要攪拌水並等候一會？',
       r'Why (i) should the flask be completely immersed in the water, and (ii) should the water be stirred and some time allowed before each reading?',
       r'(i) 使燒瓶內所有空氣都與水的溫度相同 \quad 1\\(ii) 使水溫均勻，並讓瓶內空氣達到與水相同的溫度（熱平衡）\quad 1',
       r'(i) So that all the air in the flask is at the temperature of the water \quad 1\\(ii) So that the water temperature is uniform and the air in the flask reaches the same temperature as the water (thermal equilibrium) \quad 1', '1+1'),
     P(3, 4, r'利用表 1 中 20 %s 及 80 %s 的數據，估計絕對零度的攝氏溫度。' % (C, C),
       r'Using the data at 20 %s and 80 %s in Table 1, estimate absolute zero in degrees Celsius.' % (C, C),
       r'斜率 $=\dfrac{%.1f-%.1f}{80-20}=%s$ kPa %s$^{-1}$ \quad 1M\\外推：$\theta=20-\dfrac{%.1f}{%s}$ \quad 1M\\$\theta=%s$ %s \quad 1A' % (ps[-1], ps[0], sf(m, 3), C, ps[0], sf(m, 3), sf(th0, 3), C),
       r'Slope $=\dfrac{%.1f-%.1f}{80-20}=%s$ kPa %s$^{-1}$ \quad 1M\\Extrapolating: $\theta=20-\dfrac{%.1f}{%s}$ \quad 1M\\$\theta=%s$ %s \quad 1A' % (ps[-1], ps[0], sf(m, 3), C, ps[0], sf(m, 3), sf(th0, 3), C), '1M+1M+1A'),
     P(1, 2, r'連接燒瓶與壓強計的膠管有一段在水面以上。這會令估計值與 $-273$ %s 有偏差，試解釋。' % C,
       r'Part of the tubing connecting the flask to the pressure gauge is above the water surface. Explain why this makes the estimate differ from $-273$ %s.' % C,
       r'管內的空氣不在水溫，沒有被加熱至與水相同的溫度，所以量得的壓強升幅偏小 \quad 1',
       r'The air in this part of the tube is not at the water temperature (not heated as much), so the measured rise in pressure is too small \quad 1', '1')],
    fig_zh=side(flask_bath('zh'), table(rows_zh, hw=1.5, cw=1.15), 6.6, 2.2, r'表 1'),
    fig_en=side(flask_bath('en'), table(rows_zh, hw=1.5, cw=1.15), 6.6, 2.2, r'Table 1'),
    cap_zh='圖 1', cap_en='Figure 1'))

# KS3 中：p–θ 圖（方格）求截距
pa0, slope = 90.0, 90.0 / 273
def _ks3(X, Y):
    b = curve(X, Y, lambda t: pa0 + slope * t, 0, 100, 2)
    b += dot(X, Y, 0, pa0) + dot(X, Y, 100, pa0 + slope * 100)
    return b
p100 = pa0 + slope * 100
Q.append(sq(2,
    r'一定質量的氣體被困在一個剛性容器內。圖中顯示氣體壓強 $p$ 隨攝氏溫度 $\theta$ 的變化（0 %s 至 100 %s）。' % (C, C),
    r'A fixed mass of gas is trapped in a rigid container. The graph shows how the pressure $p$ of the gas varies with the Celsius temperature $\theta$ (from 0 %s to 100 %s).' % (C, C),
    [P(1, 1, r'由圖讀出氣體在 0 %s 及 100 %s 時的壓強。' % (C, C),
       r'Read from the graph the pressures of the gas at 0 %s and 100 %s.' % (C, C),
       r'0 %s：90 kPa；100 %s：%s kPa（容許 $\pm1$）\quad 1' % (C, C, sf(p100, 3)),
       r'0 %s: 90 kPa; 100 %s: %s kPa (accept $\pm1$) \quad 1' % (C, C, sf(p100, 3)), '1'),
     P(3, 4, r'利用圖線計算氣體壓強外推至零時的溫度，答案以 %s 表示。' % C,
       r'Use the graph to calculate the temperature, in %s, at which the pressure of the gas would become zero by extrapolation.' % C,
       r'斜率 $=\dfrac{%s-90}{100}=%s$ kPa %s$^{-1}$ \quad 1M\\$0=90+%s\,\theta$ \quad 1M\\$\theta=%s$ %s（約 $-273$ %s）\quad 1A' % (sf(p100, 3), sf(slope, 3), C, sf(slope, 3), sf(-pa0 / slope, 3), C, C),
       r'Slope $=\dfrac{%s-90}{100}=%s$ kPa %s$^{-1}$ \quad 1M\\$0=90+%s\,\theta$ \quad 1M\\$\theta=%s$ %s (about $-273$ %s) \quad 1A' % (sf(p100, 3), sf(slope, 3), C, sf(slope, 3), sf(-pa0 / slope, 3), C, C), '1M+1M+1A'),
     P(1, 2, r'這個溫度以開氏溫標表示是多少？它有甚麼物理意義？',
       r'What is this temperature on the kelvin scale? What is its physical meaning?',
       r'0 K，即絕對零度：理論上最低的溫度 \quad 1',
       r'0 K, i.e.\ absolute zero: the lowest temperature theoretically possible \quad 1', '1')],
    fig=graph((0, 100, 10), (0, 130, 10), r'$\theta$ / %s' % C, r'$p$ / kPa', _ks3, s=0.5, xt=2, yt=2)))

# KS4 中：颱風窗戶淨力
Aw = 1.2 * 0.80
pin_, pout = 1.00e5, 0.96e5
Fn = (pin_ - pout) * Aw
Q.append(sq(2,
    r'一個課室的玻璃窗是 1.2 m × 0.80 m 的長方形。颱風吹襲時，窗外空氣的壓強降至 $0.96\times10^{5}$ Pa，而室內空氣的壓強仍是 $1.00\times10^{5}$ Pa。',
    r'A glass window of a classroom is a 1.2 m × 0.80 m rectangle. During a typhoon the pressure of the air outside the window drops to $0.96\times10^{5}$ Pa, while the pressure of the air inside the room remains $1.00\times10^{5}$ Pa.',
    [P(2, 2, r'求室內空氣作用於窗的力。', r'Find the force exerted on the window by the air inside the room.',
       r'$A=1.2\times0.80=%s$ m$^2$ \quad 1M\\$F=pA=(1.00\times10^{5})(%s)=%s$ N \quad 1A' % (sf(Aw, 2), sf(Aw, 2), sci(pin_ * Aw, 3)),
       r'$A=1.2\times0.80=%s$ m$^2$ \quad 1M\\$F=pA=(1.00\times10^{5})(%s)=%s$ N \quad 1A' % (sf(Aw, 2), sf(Aw, 2), sci(pin_ * Aw, 3)), '1M+1A'),
     P(2, 3, r'求空氣作用於窗的淨力的大小，並指出其方向。', r'Find the magnitude of the net force exerted by the air on the window and state its direction.',
       r'淨力 $=(1.00-0.96)\times10^{5}\times%s=%s$ N \quad 1M+1A\\方向：向室外 \quad（併入 1A）' % (sf(Aw, 2), sf(Fn, 2)),
       r'Net force $=(1.00-0.96)\times10^{5}\times%s=%s$ N \quad 1M+1A\\Direction: outwards (towards outside) \quad (included in 1A)' % (sf(Aw, 2), sf(Fn, 2)), '1M+1A'),
     P(1, 2, r'有人建議颱風時把窗稍為打開一條縫。從壓強的角度解釋這做法如何減低窗被損壞的機會。',
       r'Someone suggests opening the window slightly during a typhoon. In terms of pressure, explain how this reduces the chance of the window being damaged.',
       r'空氣可流出，室內外壓強差減少，作用於窗的淨力減少 \quad 1',
       r'Air can flow out, so the pressure difference between inside and outside decreases and the net force on the window decreases \quad 1', '1')]))

# KS5 易：溫標換算與錯誤說法
r2 = (30 + 273) / (15 + 273)
Q.append(sq(1,
    r'液態氮在 $-196$ %s 沸騰，人體正常體溫是 37 %s。' % (C, C),
    r'Liquid nitrogen boils at $-196$ %s. The normal human body temperature is 37 %s.' % (C, C),
    [P(2, 2, r'把這兩個溫度換算成開氏溫度。', r'Convert these two temperatures to kelvin.',
       r'$-196+273=77$ K \quad 1A\\$37+273=310$ K \quad 1A', r'$-196+273=77$ K \quad 1A\\$37+273=310$ K \quad 1A', '1A+1A'),
     P(2, 3, r'一名學生說：「一定質量的氣體由 15 %s 加熱至 30 %s，它的開氏溫度也加倍。」說明這說法為何錯誤，並計算氣體最終與最初的開氏溫度之比。' % (C, C),
       r'A student says, "When a fixed mass of gas is heated from 15 %s to 30 %s, its kelvin temperature is also doubled." Explain why this statement is wrong, and calculate the ratio of the final to the initial kelvin temperature.' % (C, C),
       r'開氏溫度 $=\theta+273$，攝氏溫度加倍不代表開氏溫度加倍 \quad 1\\$\dfrac{303}{288}=%s$ \quad 1A' % sf(r2, 3),
       r'Kelvin temperature $=\theta+273$; doubling the Celsius temperature does not double the kelvin temperature \quad 1\\$\dfrac{303}{288}=%s$ \quad 1A' % sf(r2, 3), '1+1A')]))

# KS6 中：毛細管空氣柱 + 表
thc = [10, 30, 50, 70]
Lc = [8.32, 8.90, 9.48, 10.06]
mc_ = (Lc[-1] - Lc[0]) / (thc[-1] - thc[0])
th0c = thc[0] - Lc[0] / mc_
_t6 = [(r'$\theta$ / %s' % C, [str(t) for t in thc]), (r'$l$ / cm', ['%.2f' % v for v in Lc])]
Q.append(sq(2,
    r'圖中一條一端封閉的均勻毛細管內，有一段濃硫酸柱把乾燥空氣困住。毛細管與一支米尺固定在一起，並浸在水浴中。空氣柱的壓強保持不變。在不同水溫 $\theta$ 下量得空氣柱長度 $l$，結果見圖右方的表。',
    r'In the figure, a thread of concentrated sulphuric acid traps some dry air in a uniform capillary tube closed at one end. The tube is fixed to a metre rule and immersed in a water bath. The pressure of the air column stays constant. The length $l$ of the air column at different water temperatures $\theta$ is shown in the table on the right of the figure.',
    [P(1, 2, r'為何可用空氣柱的長度代表空氣的體積？', r'Why can the length of the air column be used to represent the volume of the air?',
       r'毛細管的截面積均勻，體積 $V=Al$，$V\propto l$ \quad 1', r'The tube has a uniform cross-sectional area, so $V=Al$ and $V\propto l$ \quad 1', '1'),
     P(3, 4, r'利用表中 10 %s 及 70 %s 的數據，估計絕對零度的攝氏溫度。' % (C, C),
       r'Using the data at 10 %s and 70 %s, estimate absolute zero in degrees Celsius.' % (C, C),
       r'斜率 $=\dfrac{%.2f-%.2f}{70-10}=%s$ cm %s$^{-1}$ \quad 1M\\$\theta=10-\dfrac{%.2f}{%s}$ \quad 1M\\$=%s$ %s \quad 1A' % (Lc[-1], Lc[0], sf(mc_, 3), C, Lc[0], sf(mc_, 3), sf(th0c, 3), C),
       r'Slope $=\dfrac{%.2f-%.2f}{70-10}=%s$ cm %s$^{-1}$ \quad 1M\\$\theta=10-\dfrac{%.2f}{%s}$ \quad 1M\\$=%s$ %s \quad 1A' % (Lc[-1], Lc[0], sf(mc_, 3), C, Lc[0], sf(mc_, 3), sf(th0c, 3), C), '1M+1M+1A'),
     P(1, 2, r'為何要用濃硫酸柱，而不用水柱封住空氣？', r'Why is a thread of concentrated sulphuric acid, rather than water, used to trap the air?',
       r'濃硫酸可吸收水氣，使空氣保持乾燥（用水會有水蒸氣影響結果）\quad 1', r'Concentrated sulphuric acid absorbs water vapour and keeps the air dry (water would add water vapour that affects the results) \quad 1', '1')],
    fig_zh=side(capillary('zh'), table(_t6, hw=1.4, cw=1.1), 7.0, 2.6),
    fig_en=side(capillary('en'), table(_t6, hw=1.4, cw=1.1), 7.0, 2.6)))

# KS7 難：吸盤掛鈎（逆算內部壓強）
dcup = 0.050
Acup = math.pi * (dcup / 2) ** 2
p0 = 1.01e5
Wmax = 120.0
pin_k = p0 - Wmax / Acup
p_mt = 0.80e5
Wmt = (p_mt - pin_k) * Acup
Q.append(sq(3,
    r'一個吸盤掛鈎緊貼在一幅光滑的豎直牆上，吸盤與牆之間困住了一些空氣，吸盤與牆的接觸範圍可視為直徑 $d=5.0$ cm 的圓形。大氣壓強是 $1.01\times10^{5}$ Pa。假設掛鈎所能承受的最大負荷 $W$，等於大氣與吸盤內空氣的壓強差所產生的淨力。測試發現掛鈎最多可掛 120 N 的物件。',
    r'A suction hook is stuck on a smooth vertical wall. Some air is trapped between the suction cup and the wall; the region of contact may be taken as a circle of diameter $d=5.0$ cm. The atmospheric pressure is $1.01\times10^{5}$ Pa. Assume that the maximum load $W$ the hook can hold equals the net force produced by the pressure difference between the atmosphere and the air inside the cup. A test shows that the hook can hold at most 120 N.',
    [P(2, 2, r'求吸盤的面積。', r'Find the area of the suction cup.',
       r'$A=\pi\left(\dfrac{0.050}{2}\right)^2$ \quad 1M\\$=%s$ m$^2$ \quad 1A' % sci(Acup, 3),
       r'$A=\pi\left(\dfrac{0.050}{2}\right)^2$ \quad 1M\\$=%s$ m$^2$ \quad 1A' % sci(Acup, 3), '1M+1A'),
     P(2, 3, r'求吸盤內空氣的壓強。', r'Find the pressure of the air inside the cup.',
       r'$(1.01\times10^{5}-p)(%s)=120$ \quad 1M\\$p=%s$ Pa \quad 1A' % (sci(Acup, 3), sci(pin_k, 3)),
       r'$(1.01\times10^{5}-p)(%s)=120$ \quad 1M\\$p=%s$ Pa \quad 1A' % (sci(Acup, 3), sci(pin_k, 3)), '1M+1A'),
     P(2, 3, r'把掛鈎帶到大氣壓強是 $0.80\times10^{5}$ Pa 的高山上，吸盤內空氣的壓強不變。掛鈎最多可掛多重的物件？',
       r'The hook is taken up a mountain where the atmospheric pressure is $0.80\times10^{5}$ Pa, and the pressure of the air inside the cup is unchanged. What is now the greatest load the hook can hold?',
       r'$W=(0.80\times10^{5}-%s)(%s)$ \quad 1M\\$=%s$ N \quad 1A' % (sci(pin_k, 3), sci(Acup, 3), sf(Wmt, 2)),
       r'$W=(0.80\times10^{5}-%s)(%s)$ \quad 1M\\$=%s$ N \quad 1A' % (sci(pin_k, 3), sci(Acup, 3), sf(Wmt, 2)), '1M+1A')],
    fig_zh=hook_fig('zh'), fig_en=hook_fig('en')))

# KS8 中：定容氣體溫度計
pi_, ps_ = 80.0, 109.3
px = 95.0
thx = (px - pi_) / (ps_ - pi_) * 100
m8 = (ps_ - pi_) / 100
th08 = -pi_ / m8
Q.append(sq(2,
    r'一個定容氣體溫度計在冰點（0 %s）時壓強是 80.0 kPa，在汽點（100 %s）時壓強是 109.3 kPa。假設壓強隨攝氏溫度成線性變化。' % (C, C),
    r'A constant-volume gas thermometer reads a pressure of 80.0 kPa at the ice point (0 %s) and 109.3 kPa at the steam point (100 %s). Assume that the pressure varies linearly with the Celsius temperature.' % (C, C),
    [P(2, 2, r'溫度計放進某液體時，壓強是 95.0 kPa。求液體的溫度。', r'When the thermometer is placed in a liquid, the pressure is 95.0 kPa. Find the temperature of the liquid.',
       r'$\theta=\dfrac{95.0-80.0}{109.3-80.0}\times100$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(thx, 3), C),
       r'$\theta=\dfrac{95.0-80.0}{109.3-80.0}\times100$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(thx, 3), C), '1M+1A'),
     P(2, 3, r'由這些數據估計氣體壓強變為零時的溫度。', r'From these data, estimate the temperature at which the pressure of the gas would become zero.',
       r'斜率 $=\dfrac{109.3-80.0}{100}=%s$ kPa %s$^{-1}$ \quad 1M\\$\theta=-\dfrac{80.0}{%s}=%s$ %s \quad 1A' % (sf(m8, 3), C, sf(m8, 3), sf(th08, 3), C),
       r'Slope $=\dfrac{109.3-80.0}{100}=%s$ kPa %s$^{-1}$ \quad 1M\\$\theta=-\dfrac{80.0}{%s}=%s$ %s \quad 1A' % (sf(m8, 3), C, sf(m8, 3), sf(th08, 3), C), '1M+1A'),
     P(1, 1, r'把 (a) 的答案以開氏溫度表示。', r'Express the answer to (a) in kelvin.',
       r'$%s+273=%s$ K \quad 1A' % (sf(thx, 3), sf(thx + 273, 3)), r'$%s+273=%s$ K \quad 1A' % (sf(thx, 3), sf(thx + 273, 3)), '1A')]))

# KS9 難：兩條 p–θ 線（X、Y）
pX0, pY0 = 60.0, 100.0
sX, sY = pX0 / 273, pY0 / 273
def _ks9(X, Y):
    b = curve(X, Y, lambda t: pX0 + sX * t, 0, 100, 2) + curve(X, Y, lambda t: pY0 + sY * t, 0, 100, 2)
    b += r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {X};' % (X(100), Y(pX0 + sX * 100))
    b += r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {Y};' % (X(100), Y(pY0 + sY * 100))
    return b
pX100, pY100 = pX0 + sX * 100, pY0 + sY * 100
Q.append(sq(3,
    r'兩個剛性容器分別載有氣體 X 及 Y，兩容器的容積相同。圖中顯示兩者的壓強 $p$ 隨攝氏溫度 $\theta$ 的變化。',
    r'Two rigid containers of the same volume contain gases X and Y respectively. The graph shows how the pressure $p$ of each varies with the Celsius temperature $\theta$.',
    [P(3, 4, r'由圖讀出數據，分別計算兩條線外推至 $p=0$ 時的溫度，並證明兩者相同。',
       r'Using readings from the graph, calculate the temperature at which each line reaches $p=0$ by extrapolation, and show that the two values are the same.',
       r'X：斜率 $=\dfrac{%s-60}{100}=%s$，$\theta=-\dfrac{60}{%s}=%s$ %s \quad 1M+1A\\Y：斜率 $=\dfrac{%s-100}{100}=%s$，$\theta=-\dfrac{100}{%s}=%s$ %s，兩者相同（讀數容許 $\pm2$ kPa）\quad 1A' % (
           sf(pX100, 3), sf(sX, 3), sf(sX, 3), sf(-pX0 / sX, 3), C, sf(pY100, 3), sf(sY, 3), sf(sY, 3), sf(-pY0 / sY, 3), C),
       r'X: slope $=\dfrac{%s-60}{100}=%s$, $\theta=-\dfrac{60}{%s}=%s$ %s \quad 1M+1A\\Y: slope $=\dfrac{%s-100}{100}=%s$, $\theta=-\dfrac{100}{%s}=%s$ %s; the two are the same (readings: accept $\pm2$ kPa) \quad 1A' % (
           sf(pX100, 3), sf(sX, 3), sf(sX, 3), sf(-pX0 / sX, 3), C, sf(pY100, 3), sf(sY, 3), sf(sY, 3), sf(-pY0 / sY, 3), C), '1M+1A+1A'),
     P(1, 2, r'哪個容器內的氣體分子較多？試加以解釋。', r'Which container has more gas molecules? Explain.',
       r'Y：在同一溫度及體積下，Y 的壓強較大，表示有較多分子撞擊器壁 \quad 1',
       r'Y: at the same temperature and volume, Y has a higher pressure, showing more molecules hit the walls \quad 1', '1'),
     P(1, 2, r'若把 Y 的溫度由 0 %s 升至 273 %s，其壓強會變為多少？' % (C, C),
       r'If the temperature of Y is raised from 0 %s to 273 %s, what will its pressure become?' % (C, C),
       r'$T$ 由 273 K 變為 546 K，壓強加倍：200 kPa \quad 1A', r'$T$ changes from 273 K to 546 K, so the pressure doubles: 200 kPa \quad 1A', '1A')],
    fig=graph((0, 100, 10), (0, 150, 10), r'$\theta$ / %s' % C, r'$p$ / kPa', _ks9, s=0.45, xt=2, yt=3)))

# KS10 易：人站立的壓強
Wp, Af = 600.0, 150e-4
Q.append(sq(1,
    r'一名重 600 N 的學生站在雪地上，每隻鞋底與雪地的接觸面積是 150 cm$^2$。',
    r'A student of weight 600 N stands on snow. The area of contact between each shoe and the snow is 150 cm$^2$.',
    [P(2, 2, r'學生用兩隻腳站立。求他對雪地的壓強。', r'The student stands on both feet. Find the pressure he exerts on the snow.',
       r'$A=2\times150\times10^{-4}=0.030$ m$^2$ \quad 1M\\$p=\dfrac{600}{0.030}=%s$ Pa \quad 1A' % sci(Wp / (2 * Af), 2),
       r'$A=2\times150\times10^{-4}=0.030$ m$^2$ \quad 1M\\$p=\dfrac{600}{0.030}=%s$ Pa \quad 1A' % sci(Wp / (2 * Af), 2), '1M+1A'),
     P(1, 1, r'若他只用一隻腳站立，壓強變為多少？', r'If he stands on one foot only, what does the pressure become?',
       r'$%s$ Pa（面積減半，壓強加倍）\quad 1A' % sci(Wp / Af, 2), r'$%s$ Pa (area halved, pressure doubled) \quad 1A' % sci(Wp / Af, 2), '1A'),
     P(1, 2, r'解釋為何穿上雪鞋（鞋底面積很大）可減少下陷。', r'Explain why wearing snowshoes (with a very large base area) reduces sinking into the snow.',
       r'重量不變而接觸面積增大，對雪地的壓強減小 \quad 1', r'The weight is unchanged but the contact area is larger, so the pressure on the snow is smaller \quad 1', '1')]))

# =====================================================================
# 課題 kelvin：S 7
# =====================================================================
Q.append(s(1, 2, 2,
    r'液態氮的沸點是 77 K。(a) 以 %s 表示這溫度。(b) 室溫是 25 %s，室溫比液態氮的沸點高多少 K？' % (C, C),
    r'The boiling point of liquid nitrogen is 77 K. (a) Express this temperature in %s. (b) Room temperature is 25 %s. By how many kelvins is room temperature higher than the boiling point of liquid nitrogen?' % (C, C),
    r'(a) $77-273=-196$ %s \quad 1A\\(b) $25-(-196)=221$ K \quad 1A' % C,
    r'(a) $77-273=-196$ %s \quad 1A\\(b) $25-(-196)=221$ K \quad 1A' % C))

We_, Ae_ = 50000.0, 0.10
Q.append(s(1, 2, 2,
    r'一頭重 50 000 N 的大象用四隻腳站在地上，每隻腳與地面的接觸面積是 0.10 m$^2$。求大象對地面的壓強。',
    r'An elephant of weight 50 000 N stands on four feet. The area of contact between each foot and the ground is 0.10 m$^2$. Find the pressure exerted by the elephant on the ground.',
    r'$A=4\times0.10=0.40$ m$^2$ \quad 1M\\$p=\dfrac{50\,000}{0.40}=%s$ Pa \quad 1A' % sci(We_ / (4 * Ae_), 3),
    r'$A=4\times0.10=0.40$ m$^2$ \quad 1M\\$p=\dfrac{50\,000}{0.40}=%s$ Pa \quad 1A' % sci(We_ / (4 * Ae_), 3)))

Ah = 0.80
Fh = (3.0e6 - 1.0e5) * Ah
Q.append(s(2, 2, 3,
    r'一艘潛水艇的艙門面積是 0.80 m$^2$。在深海中，艙門外海水的壓強是 $3.0\times10^{6}$ Pa，艙內空氣的壓強是 $1.0\times10^{5}$ Pa。求作用於艙門的淨力。',
    r'The hatch of a submarine has an area of 0.80 m$^2$. In the deep sea, the pressure of the sea water outside the hatch is $3.0\times10^{6}$ Pa and the pressure of the air inside is $1.0\times10^{5}$ Pa. Find the net force acting on the hatch.',
    r'壓強差 $=3.0\times10^{6}-1.0\times10^{5}=2.9\times10^{6}$ Pa \quad 1M\\淨力 $=(2.9\times10^{6})(0.80)=%s$ N（向艙內）\quad 1A' % sci(Fh, 2),
    r'Pressure difference $=3.0\times10^{6}-1.0\times10^{5}=2.9\times10^{6}$ Pa \quad 1M\\Net force $=(2.9\times10^{6})(0.80)=%s$ N (inwards) \quad 1A' % sci(Fh, 2)))

ta, pa_, tb, pb_ = 25.0, 101.0, 75.0, 118.3
m4 = (pb_ - pa_) / (tb - ta)
th4 = ta - pa_ / m4
Q.append(s(2, 3, 4,
    r'在定容下，一定質量的空氣在 25 %s 時壓強是 101.0 kPa，在 75 %s 時壓強是 118.3 kPa。假設壓強與攝氏溫度成線性關係，由這些數據估計絕對零度的攝氏溫度。' % (C, C),
    r'At constant volume, a fixed mass of air has a pressure of 101.0 kPa at 25 %s and 118.3 kPa at 75 %s. Assuming the pressure varies linearly with the Celsius temperature, estimate absolute zero in degrees Celsius from these data.' % (C, C),
    r'斜率 $=\dfrac{118.3-101.0}{75-25}=%s$ kPa %s$^{-1}$ \quad 1M\\$\theta=25-\dfrac{101.0}{%s}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(m4, 3), C, sf(m4, 3), sf(th4, 3), C),
    r'Slope $=\dfrac{118.3-101.0}{75-25}=%s$ kPa %s$^{-1}$ \quad 1M\\$\theta=25-\dfrac{101.0}{%s}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(m4, 3), C, sf(m4, 3), sf(th4, 3), C)))

Q.append(s(2, 2, 2,
    r'一定質量的氣體最初的溫度是 $-73$ %s。氣體被加熱，使其開氏溫度變為原來的 3 倍。求氣體最終的攝氏溫度。' % C,
    r'A fixed mass of gas is initially at $-73$ %s. It is heated until its kelvin temperature is 3 times the original value. Find the final Celsius temperature of the gas.' % C,
    r'$T_1=-73+273=200$ K，$T_2=600$ K \quad 1M\\$\theta_2=600-273=327$ %s \quad 1A' % C,
    r'$T_1=-73+273=200$ K, $T_2=600$ K \quad 1M\\$\theta_2=600-273=327$ %s \quad 1A' % C))

Fs, As_ = 30.0, 2.0e-4
Q.append(s(2, 2, 2,
    r'一支注射器的出口被封住，柱塞的截面積是 2.0 cm$^2$。用 30 N 的力推柱塞，使柱塞靜止。求這個力令注射器內空氣增加了多少壓強（以 kPa 表示）。（略去摩擦）',
    r'The nozzle of a syringe is sealed. The cross-sectional area of the plunger is 2.0 cm$^2$. A force of 30 N pushes the plunger and the plunger is at rest. Find the increase in the pressure of the air inside the syringe caused by this force, in kPa. (Neglect friction.)',
    r'$\Delta p=\dfrac{30}{2.0\times10^{-4}}$ \quad 1M\\$=%s$ Pa $=%s$ kPa \quad 1A' % (sci(Fs / As_, 2), sf(Fs / As_ / 1000, 3)),
    r'$\Delta p=\dfrac{30}{2.0\times10^{-4}}$ \quad 1M\\$=%s$ Pa $=%s$ kPa \quad 1A' % (sci(Fs / As_, 2), sf(Fs / As_ / 1000, 3))))

px7, p07 = 117.0, 90.0
th7 = 273 * px7 / p07 - 273
Q.append(s(3, 3, 3,
    r'一個定容氣體溫度計內的氣體在 0 %s 時壓強是 90.0 kPa。把溫度計放進一杯熱水中，氣體壓強變為 117.0 kPa。假設氣體在定容下壓強與開氏溫度成正比，求熱水的溫度（以 %s 表示）。' % (C, C),
    r'The gas in a constant-volume gas thermometer has a pressure of 90.0 kPa at 0 %s. When the thermometer is placed in a cup of hot water, the pressure becomes 117.0 kPa. Assuming that the pressure of the gas at constant volume is directly proportional to its kelvin temperature, find the temperature of the hot water in %s.' % (C, C),
    r'$\dfrac{117.0}{90.0}=\dfrac{T}{273}$ \quad 1M\\$T=%s$ K \quad 1A\\$\theta=%s$ %s \quad 1A' % (sf(273 * px7 / p07, 3), sf(th7, 3), C),
    r'$\dfrac{117.0}{90.0}=\dfrac{T}{273}$ \quad 1M\\$T=%s$ K \quad 1A\\$\theta=%s$ %s \quad 1A' % (sf(273 * px7 / p07, 3), sf(th7, 3), C)))

# =====================================================================
# 課題 boyle：MC 33
# =====================================================================
T = 'boyle'

# B1 易
Q.append(mc(1,
    r'一定質量的氣體在定溫下體積由 4.0 L 增至 6.0 L。氣體原來的壓強是 150 kPa，最終壓強是多少？',
    r'A fixed mass of gas expands at constant temperature from 4.0 L to 6.0 L. The original pressure of the gas is 150 kPa. What is the final pressure?',
    '100 kPa', ['225 kPa', '75 kPa', '50 kPa'],
    r'$p_2=\dfrac{p_1V_1}{V_2}=\dfrac{150\times4.0}{6.0}=100$ kPa。225 kPa 是把體積比倒轉；75 kPa 誤以為壓強減半；50 kPa 是壓強的減少量，不是最終壓強。',
    r'$p_2=\dfrac{p_1V_1}{V_2}=\dfrac{150\times4.0}{6.0}=100$ kPa. 225 kPa inverts the volume ratio; 75 kPa assumes the pressure halves; 50 kPa is the decrease in pressure, not the final pressure.'))

# B2 中：快速推柱塞
Q.append(mc(2,
    r'一名學生用一支出口封住的注射器驗證波義耳定律。他把柱塞\underline{很快地}推入，使空氣體積減半，並立即讀取壓強。與按波義耳定律預測的數值比較，量得的壓強會怎樣？',
    r'A student uses a syringe with a sealed nozzle to verify Boyle’s law. He pushes the plunger in \underline{very quickly} so that the volume of the air is halved, and reads the pressure immediately. Compared with the value predicted by Boyle’s law, how is the measured pressure?',
    ('較大，因為空氣被壓縮時溫度上升。', 'Larger, because the temperature of the air rises when it is compressed.'),
    [('較小，因為空氣被壓縮時溫度上升。', 'Smaller, because the temperature of the air rises when it is compressed.'),
     ('相同，因為空氣的質量不變。', 'The same, because the mass of the air is unchanged.'),
     ('較小，因為部分空氣來不及被壓縮。', 'Smaller, because part of the air has no time to be compressed.')],
    r'快速壓縮時外力對空氣作功，空氣來不及把熱傳走，溫度上升；溫度較高時同一體積的壓強較大，所以量得的壓強大於波義耳定律的預測（$2p_1$）。',
    r'When compressed quickly, work is done on the air and there is no time for heat to escape, so its temperature rises. At a higher temperature the pressure for the same volume is larger, so the measured value exceeds the prediction $2p_1$ of Boyle’s law.'))

# B3 易：哪個圖是過原點直線
Q.append(mc(1,
    r'一定質量的氣體在定溫下，下列哪一個圖會是一條穿過原點的直線？',
    r'For a fixed mass of gas at constant temperature, which of the following graphs is a straight line through the origin?',
    (r'$p$ 對 $\dfrac{1}{V}$', r'$p$ against $\dfrac{1}{V}$'),
    [(r'$p$ 對 $V$', r'$p$ against $V$'), (r'$pV$ 對 $p$', r'$pV$ against $p$'), (r'$V$ 對 $p$', r'$V$ against $p$')],
    r'$pV=k$，即 $p=k\cdot\dfrac{1}{V}$，所以 $p$ 對 $\dfrac{1}{V}$ 是穿過原點的直線。$p$ 對 $V$ 及 $V$ 對 $p$ 都是曲線；$pV$ 對 $p$ 是水平線，不穿過原點。',
    r'$pV=k$, i.e.\ $p=k\cdot\dfrac{1}{V}$, so $p$ against $\dfrac{1}{V}$ is a straight line through the origin. $p$ against $V$ and $V$ against $p$ are curves; $pV$ against $p$ is a horizontal line not through the origin.'))

# B4 易
Q.append(mc(1,
    r'一支出口封住的注射器內的空氣在定溫下被慢慢壓縮，體積變為原來的 $\dfrac{1}{3}$。空氣的壓強變為原來的多少倍？',
    r'The air in a syringe with a sealed nozzle is compressed slowly at constant temperature until its volume is $\dfrac{1}{3}$ of the original. How many times the original pressure is the new pressure?',
    '3', [r'$\dfrac{1}{3}$', '9', r'$\dfrac{2}{3}$'],
    r'$p\propto\dfrac{1}{V}$，體積變為 $\dfrac{1}{3}$，壓強變為 3 倍。$\dfrac{1}{3}$ 誤以為 $p\propto V$；9 誤以為 $p\propto\dfrac{1}{V^2}$；$\dfrac{2}{3}$ 是體積減少的比例。',
    r'$p\propto\dfrac{1}{V}$: the volume becomes $\dfrac{1}{3}$, so the pressure becomes 3 times. $\dfrac{1}{3}$ assumes $p\propto V$; 9 assumes $p\propto\dfrac{1}{V^2}$; $\dfrac{2}{3}$ is the fractional decrease in volume.'))

# B5 中
V2 = 2.5e5 * 60 / 1.0e5
Q.append(mc(2,
    r'一個噴霧罐內某部分氣體在定溫下由 $2.5\times10^{5}$ Pa 膨脹至 $1.0\times10^{5}$ Pa。若這部分氣體原來的體積是 60 cm$^3$，最終體積是多少？',
    r'A portion of gas from a spray can expands at constant temperature from $2.5\times10^{5}$ Pa to $1.0\times10^{5}$ Pa. If its original volume is 60 cm$^3$, what is its final volume?',
    '%s cm$^3$' % sf(V2, 3), ['24.0 cm$^3$', '90.0 cm$^3$', '210 cm$^3$'],
    r'$V_2=\dfrac{(2.5\times10^{5})(60)}{1.0\times10^{5}}=%s$ cm$^3$。24.0 cm$^3$ 是把壓強比倒轉；90.0 cm$^3$ 是 $60\times1.5$（只計壓強的減少量）；210 cm$^3$ 是把 150 加上原來的 60。' % sf(V2, 3),
    r'$V_2=\dfrac{(2.5\times10^{5})(60)}{1.0\times10^{5}}=%s$ cm$^3$. 24.0 cm$^3$ inverts the pressure ratio; 90.0 cm$^3$ is $60\times1.5$ (using the decrease in pressure); 210 cm$^3$ adds the original 60 to 150.' % sf(V2, 3)))

# B6 中：為何慢慢改變
Q.append(mc(2,
    r'在波義耳定律實驗中，用打氣筒加壓後要等候一會才讀取空氣柱的長度。主要原因是甚麼？',
    r'In a Boyle’s law experiment, after the pressure is increased with a pump, one should wait for a while before reading the length of the air column. What is the main reason?',
    ('讓空氣柱的溫度回復至室溫，使溫度保持不變。', 'To let the air column return to room temperature so that the temperature stays constant.'),
    [('讓油完全流回油儲器，使空氣的質量不變。', 'To let the oil flow back into the reservoir so that the mass of air stays constant.'),
     ('讓壓強計的指針停止擺動，以減少視差。', 'To let the pointer of the gauge stop swinging, to reduce parallax.'),
     ('讓空氣有時間從管頂漏出，使壓強降低。', 'To allow air to leak out at the top of the tube to lower the pressure.')],
    r'加壓時空氣被壓縮，溫度會稍為上升；等候讓它與周圍達到熱平衡，回復室溫，才符合「溫度不變」的條件。空氣被封住，質量不變，也不應漏氣；視差與等候無關。',
    r'When the air is compressed its temperature rises slightly; waiting lets it reach thermal equilibrium with the surroundings at room temperature, so the condition "constant temperature" holds. The air is sealed, so its mass is unchanged and should not leak; parallax is unrelated to waiting.'))

# B7 中：氣泡上升
V7 = 2.4e5 * 3.0 / 1.0e5
Q.append(mc(2,
    r'一個氣泡在湖底的體積是 3.0 cm$^3$，該處的壓強是 $2.4\times10^{5}$ Pa。氣泡升至水面時，那裏的壓強是 $1.0\times10^{5}$ Pa。假設湖水各處溫度相同，氣泡在水面的體積是多少？',
    r'A gas bubble at the bottom of a lake has a volume of 3.0 cm$^3$, where the pressure is $2.4\times10^{5}$ Pa. It rises to the surface where the pressure is $1.0\times10^{5}$ Pa. Assuming the water is at the same temperature everywhere, what is the volume of the bubble at the surface?',
    '%s cm$^3$' % sf(V7, 2), ['1.3 cm$^3$', '4.2 cm$^3$', '10 cm$^3$'],
    r'$V_2=\dfrac{(2.4\times10^{5})(3.0)}{1.0\times10^{5}}=%s$ cm$^3$。1.3 cm$^3$ 是倒轉壓強比；4.2 cm$^3$ 是 $3.0\times1.4$（只用壓強差）；10 cm$^3$ 是把 7.2 加上原來的 3.0。' % sf(V7, 2),
    r'$V_2=\dfrac{(2.4\times10^{5})(3.0)}{1.0\times10^{5}}=%s$ cm$^3$. 1.3 cm$^3$ inverts the pressure ratio; 4.2 cm$^3$ is $3.0\times1.4$ (using the pressure difference); 10 cm$^3$ adds the original 3.0 to 7.2.' % sf(V7, 2)))

# B8 中：體積減少 20%
Q.append(mc(2,
    r'一定質量的氣體在定溫下被壓縮，體積減少了 20\%。氣體的壓強增加了多少？',
    r'A fixed mass of gas is compressed at constant temperature so that its volume decreases by 20\%. By how much does the pressure of the gas increase?',
    r'25\%', [r'20\%', r'80\%', r'120\%'],
    r'$V_2=0.80V_1$，$p_2=\dfrac{p_1}{0.80}=1.25p_1$，增加 25\%。20\% 誤以為增減相同；80\% 及 120\% 混淆了最終數值與增加量。',
    r'$V_2=0.80V_1$, $p_2=\dfrac{p_1}{0.80}=1.25p_1$, an increase of 25\%. 20\% assumes the same percentage change; 80\% and 120\% confuse the final value with the increase.'))

# B9 中：pV 對 p 圖
Q.append(mc(2,
    r'一定質量的理想氣體在定溫下被壓縮。若把 $pV$ 對 $p$ 作圖，所得的圖線是',
    r'A fixed mass of ideal gas is compressed at constant temperature. If $pV$ is plotted against $p$, the graph obtained is',
    ('一條水平直線。', 'a horizontal straight line.'),
    [('一條穿過原點的直線。', 'a straight line through the origin.'), ('一條雙曲線。', 'a hyperbola.'), ('一條斜向下的直線。', 'a straight line sloping downwards.')],
    r'定溫下 $pV$ 是常數，不隨 $p$ 改變，所以是水平直線。穿過原點的直線是 $p$ 對 $\dfrac{1}{V}$；雙曲線是 $p$ 對 $V$。',
    r'At constant temperature $pV$ is constant and does not change with $p$, so the graph is a horizontal line. A line through the origin is $p$ against $\dfrac{1}{V}$; a hyperbola is $p$ against $V$.'))

# B10 中：p–1/V 兩條線，哪個溫度較高
def _b10(X, Y):
    b = curve(X, Y, lambda x: 9.0 * x, 0, 10, 2) + curve(X, Y, lambda x: 6.0 * x, 0, 10, 2)
    b += r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {$T_1$};' % (X(10), Y(90))
    b += r'\node[right,inner sep=2pt] at (%.3f,%.3f) {$T_2$};' % (X(10), Y(60))
    return b
Q.append(mc(2,
    r'圖中兩條直線顯示同一定質量的氣體在兩個不同溫度 $T_1$ 及 $T_2$ 下，壓強 $p$ 對 $\dfrac{1}{V}$ 的關係。下列哪項正確？',
    r'The two straight lines in the figure show how the pressure $p$ varies with $\dfrac{1}{V}$ for the same fixed mass of gas at two different temperatures $T_1$ and $T_2$. Which of the following is correct?',
    (r'$T_1>T_2$，因為在同一體積下 $T_1$ 的壓強較大。', r'$T_1>T_2$, because at the same volume the pressure at $T_1$ is greater.'),
    [(r'$T_1<T_2$，因為 $T_1$ 的線較陡。', r'$T_1<T_2$, because the line for $T_1$ is steeper.'),
     (r'$T_1=T_2$，因為兩條線都穿過原點。', r'$T_1=T_2$, because both lines pass through the origin.'),
     (r'不能判斷，因為要知道氣體的質量。', r'It cannot be decided, because the mass of the gas must be known.')],
    r'在同一 $\dfrac{1}{V}$（同一體積）下，$T_1$ 線的壓強較大；同一質量的氣體在同一體積下溫度越高，壓強越大，所以 $T_1>T_2$。斜率 $=pV$，溫度越高 $pV$ 越大。',
    r'At the same $\dfrac{1}{V}$ (same volume), the pressure on line $T_1$ is greater. For the same mass of gas at the same volume, a higher temperature gives a higher pressure, so $T_1>T_2$. The slope equals $pV$, which is larger at a higher temperature.',
    fig=graph((0, 10, 1), (0, 100, 10), r'$\dfrac{1}{V}$', r'$p$', _b10, s=0.4, xt=100, yt=100, origin_lab=True)))

# B11 中：p–1/V 線讀數
k11 = 250 * 20.0  # p=250 kPa 時 V=20 cm^3
def _b11(X, Y):
    b = curve(X, Y, lambda x: k11 * x / 100, 0, 6, 2)
    b += dot(X, Y, 5.0, 250) + r'\draw[dashed] (%.3f,0) -- (%.3f,%.3f) -- (0,%.3f);' % (X(5.0), X(5.0), Y(250), Y(250))
    return b
V11 = k11 / 125
Q.append(mc(2,
    r'圖中顯示一定質量的空氣在定溫下壓強 $p$ 對 $\dfrac{1}{V}$ 的圖線，其中 $V$ 以 cm$^3$ 為單位。空氣的壓強是 125 kPa 時，其體積是多少？',
    r'The graph shows the pressure $p$ against $\dfrac{1}{V}$ for a fixed mass of air at constant temperature, where $V$ is in cm$^3$. What is the volume of the air when its pressure is 125 kPa?',
    '%s cm$^3$' % sf(V11, 2), ['10 cm$^3$', '2.5 cm$^3$', '20 cm$^3$'],
    r'由圖：$\dfrac{1}{V}=5.0\times10^{-2}$ cm$^{-3}$ 時 $p=250$ kPa，即 $V=20$ cm$^3$，$pV=5000$ kPa cm$^3$。$V=\dfrac{5000}{125}=%s$ cm$^3$。10 cm$^3$ 誤以為 $V\propto p$；2.5 cm$^3$ 是讀出 $\dfrac{1}{V}$ 值的一半；20 cm$^3$ 是 250 kPa 時的體積。' % sf(V11, 2),
    r'From the graph: at $\dfrac{1}{V}=5.0\times10^{-2}$ cm$^{-3}$, $p=250$ kPa, i.e.\ $V=20$ cm$^3$ and $pV=5000$ kPa cm$^3$. $V=\dfrac{5000}{125}=%s$ cm$^3$. 10 cm$^3$ assumes $V\propto p$; 2.5 cm$^3$ halves the reading of $\dfrac{1}{V}$; 20 cm$^3$ is the volume at 250 kPa.' % sf(V11, 2),
    fig=graph((0, 6, 0.5), (0, 300, 25), r'$\dfrac{1}{V}$ / $10^{-2}$ cm$^{-3}$', r'$p$ / kPa', _b11, s=0.45, xt=2, yt=2)))

# B12 難：氣瓶灌氣球
Vc, pc, Vb, pb = 20.0, 1.2e6, 4.0, 1.2e5
Vtot = pc * Vc / pb
nb = (Vtot - Vc) / Vb
Q.append(mc(3,
    r'一個容積 20 L 的氦氣瓶內氦氣的壓強是 $1.2\times10^{6}$ Pa。用它在定溫下為氣球充氣，每個氣球充氣後的體積是 4.0 L，壓強是 $1.2\times10^{5}$ Pa。氣球最初是完全扁的。最多可充滿多少個氣球？',
    r'A helium cylinder of volume 20 L contains helium at $1.2\times10^{6}$ Pa. It is used at constant temperature to fill balloons; each filled balloon has a volume of 4.0 L and a pressure of $1.2\times10^{5}$ Pa. The balloons are completely flat at first. What is the greatest number of balloons that can be filled?',
    '%d' % nb, ['%d' % (Vtot / Vb), '%d' % (Vc / Vb * 10 / 10 + 0), '%d' % (nb - 5)],
    r'氦氣在 $1.2\times10^{5}$ Pa 下的總體積 $=\dfrac{(1.2\times10^{6})(20)}{1.2\times10^{5}}=%d$ L，但瓶內始終留有 20 L（壓強降至 $1.2\times10^{5}$ Pa 時便不能再充氣），可用 $%d-20=%d$ L，$\dfrac{%d}{4.0}=%d$ 個。%d 個忘記瓶內剩下的氣體；5 個是只用了瓶的容積；%d 個是把瓶內剩下的 20 L 減了兩次（$%d-40=%d$ L）。' % (Vtot, Vtot, Vtot - Vc, Vtot - Vc, nb, Vtot / Vb, nb - 5, Vtot, Vtot - 40),
    r'Total volume of helium at $1.2\times10^{5}$ Pa $=\dfrac{(1.2\times10^{6})(20)}{1.2\times10^{5}}=%d$ L, but 20 L always remains in the cylinder (no more filling once its pressure drops to $1.2\times10^{5}$ Pa), so $%d-20=%d$ L is usable: $\dfrac{%d}{4.0}=%d$ balloons. %d forgets the gas left in the cylinder; 5 uses only the cylinder volume; %d subtracts the 20 L left in the cylinder twice ($%d-40=%d$ L).' % (Vtot, Vtot, Vtot - Vc, Vtot - Vc, nb, Vtot / Vb, nb - 5, Vtot, Vtot - 40)))

# B13 難：兩容器（Y 不是真空）
pX, VX, pY, VY = 200.0, 3.0, 100.0, 2.0
pf = (pX * VX + pY * VY) / (VX + VY)
Q.append(mc(3,
    r'容器 X（容積 3.0 L）載有壓強 200 kPa 的空氣，容器 Y（容積 2.0 L）載有壓強 100 kPa 的空氣，兩者以一條體積可略去的管及活栓連接。把活栓打開，溫度保持不變。最終的壓強是多少？',
    r'Container X (volume 3.0 L) contains air at 200 kPa, and container Y (volume 2.0 L) contains air at 100 kPa. They are connected by a tube of negligible volume with a tap. The tap is opened and the temperature stays constant. What is the final pressure?',
    '%s kPa' % sf(pf, 3), ['150 kPa', '120 kPa', '300 kPa'],
    r'$p(3.0+2.0)=200(3.0)+100(2.0)$，$p=\dfrac{800}{5.0}=%s$ kPa。150 kPa 只是把兩個壓強平均；120 kPa 忽略了 Y 原有的空氣；300 kPa 把兩個壓強相加。' % sf(pf, 3),
    r'$p(3.0+2.0)=200(3.0)+100(2.0)$, $p=\dfrac{800}{5.0}=%s$ kPa. 150 kPa simply averages the two pressures; 120 kPa ignores the air originally in Y; 300 kPa adds the two pressures.' % sf(pf, 3),
    fig_zh=two_vessels('zh', r'3.0 L\\200 kPa', r'2.0 L\\100 kPa'), fig_en=two_vessels('en', r'3.0 L\\200 kPa', r'2.0 L\\100 kPa')))

# B14 易：保持不變的量
Q.append(mc(1,
    r'一支出口封住的注射器內的空氣在定溫下被慢慢壓縮。空氣的下列哪一個量保持不變？',
    r'The air in a syringe with a sealed nozzle is compressed slowly at constant temperature. Which of the following quantities of the air remains unchanged?',
    ('壓強與體積的乘積', 'The product of pressure and volume'),
    [('壓強', 'Pressure'), ('密度', 'Density'), ('壓強與體積之比', 'The ratio of pressure to volume')],
    r'波義耳定律：$pV$ 是常數。壓強增加；質量不變而體積減少，所以密度增加；$\dfrac{p}{V}$ 增加。',
    r'Boyle’s law: $pV$ is constant. The pressure increases; the mass is unchanged but the volume decreases, so the density increases; $\dfrac{p}{V}$ increases.'))

# B15 中：判斷題
Q.append(mc(2,
    r'一定質量的氣體在定溫下被慢慢壓縮。下列哪些陳述是正確的？\\(1) 氣體的密度增加。\\(2) 氣體壓強與體積的乘積不變。\\(3) 氣體的質量減少。',
    r'A fixed mass of gas is compressed slowly at constant temperature. Which of the following statements is/are correct?\\(1) The density of the gas increases.\\(2) The product of the pressure and volume of the gas is unchanged.\\(3) The mass of the gas decreases.',
    st('12'), [st('1'), st('2'), st('23')],
    r'(1) 正確：質量不變，體積減少，密度增加。(2) 正確：波義耳定律 $pV$ 不變。(3) 錯誤：氣體被封住，質量不變。',
    r'(1) Correct: the mass is unchanged and the volume decreases, so the density increases. (2) Correct: by Boyle’s law $pV$ is unchanged. (3) Wrong: the gas is sealed, so its mass is unchanged.'))

# B16 中：單位混合
V16 = 1.0e5 * 0.60 / 250e3 * 1000
Q.append(mc(2,
    r'一定質量的空氣在 $1.0\times10^{5}$ Pa 時體積是 0.60 L。空氣在定溫下被壓縮至 250 kPa，最終體積是多少？',
    r'A fixed mass of air has a volume of 0.60 L at $1.0\times10^{5}$ Pa. It is compressed at constant temperature to 250 kPa. What is the final volume?',
    '%s cm$^3$' % sf(V16, 2), ['1500 cm$^3$', '2400 cm$^3$', '0.24 cm$^3$'],
    r'$1.0\times10^{5}$ Pa $=100$ kPa，$V_2=\dfrac{100\times0.60}{250}=0.24$ L $=%s$ cm$^3$。1500 cm$^3$ 是倒轉壓強比；2400 cm$^3$ 是把 1 L 當成 $10^{4}$ cm$^3$；0.24 cm$^3$ 是沒有把 L 轉成 cm$^3$。' % sf(V16, 2),
    r'$1.0\times10^{5}$ Pa $=100$ kPa, $V_2=\dfrac{100\times0.60}{250}=0.24$ L $=%s$ cm$^3$. 1500 cm$^3$ inverts the pressure ratio; 2400 cm$^3$ takes 1 L as $10^{4}$ cm$^3$; 0.24 cm$^3$ does not convert L into cm$^3$.' % sf(V16, 2)))

# B17 難：打氣 5 次
Vt, pt0, Vp, pp, n = 2.0, 200.0, 0.40, 100.0, 5
pt = pt0 + n * pp * Vp / Vt
Q.append(mc(3,
    r'一個輪胎的容積是 2.0 L（保持不變），胎內空氣的壓強是 200 kPa。用打氣筒為它泵氣，每次把 400 cm$^3$、壓強 100 kPa 的空氣全部推入輪胎。假設溫度不變，泵氣 5 次後胎內空氣的壓強是多少？',
    r'A tyre of fixed volume 2.0 L contains air at 200 kPa. A pump is used to inflate it; each stroke pushes 400 cm$^3$ of air at 100 kPa completely into the tyre. Assuming the temperature is constant, what is the pressure of the air in the tyre after 5 strokes?',
    '%s kPa' % sf(pt, 3), ['220 kPa', '700 kPa', '250 kPa'],
    r'每次推入的空氣在 2.0 L 中佔的壓強 $=\dfrac{100\times0.40}{2.0}=20$ kPa，5 次共加 100 kPa，$p=200+100=%s$ kPa。220 kPa 只計了一次；700 kPa 是每次加 100 kPa；250 kPa 是每次加 10 kPa。' % sf(pt, 3),
    r'Each stroke adds a pressure of $\dfrac{100\times0.40}{2.0}=20$ kPa in the 2.0 L tyre, so 5 strokes add 100 kPa: $p=200+100=%s$ kPa. 220 kPa counts one stroke only; 700 kPa adds 100 kPa per stroke; 250 kPa adds 10 kPa per stroke.' % sf(pt, 3)))

# B18 中：p–V 曲線讀數
k18 = 2.0 * 300
def _b18(X, Y):
    b = curve(X, Y, lambda v: k18 / v, 1.6, 6.0, 80)
    b += dot(X, Y, 2.0, 300) + r'\draw[dashed] (%.3f,0) -- (%.3f,%.3f) -- (0,%.3f);' % (X(2.0), X(2.0), Y(300), Y(300))
    return b
Q.append(mc(2,
    r'圖中曲線顯示一定質量的氣體在定溫下壓強 $p$ 隨體積 $V$ 的變化。氣體的體積是 5.0 L 時，壓強是多少？',
    r'The curve shows how the pressure $p$ of a fixed mass of gas varies with its volume $V$ at constant temperature. What is the pressure when the volume is 5.0 L?',
    '%s kPa' % sf(k18 / 5.0, 3), ['750 kPa', '180 kPa', '60.0 kPa'],
    r'由圖 $pV=(300)(2.0)=600$ kPa L，$p=\dfrac{600}{5.0}=%s$ kPa。750 kPa 誤以為 $p\propto V$；180 kPa 是 $300-\dfrac{600}{5.0}$；60.0 kPa 錯除以 10 L。' % sf(k18 / 5.0, 3),
    r'From the graph $pV=(300)(2.0)=600$ kPa L, so $p=\dfrac{600}{5.0}=%s$ kPa. 750 kPa assumes $p\propto V$; 180 kPa is $300-\dfrac{600}{5.0}$; 60.0 kPa wrongly divides by 10 L.' % sf(k18 / 5.0, 3),
    fig=graph((0, 6, 0.5), (0, 400, 25), r'$V$ / L', r'$p$ / kPa', _b18, s=0.45, xt=2, yt=4)))

# B19 易：壓強加倍，密度
Q.append(mc(1,
    r'一定質量的氣體在定溫下被壓縮，使其壓強加倍。氣體的密度變為原來的多少倍？',
    r'A fixed mass of gas is compressed at constant temperature until its pressure is doubled. How many times the original density is the new density?',
    '2', [r'$\dfrac{1}{2}$', '1', '4'],
    r'壓強加倍，體積減半；質量不變，密度 $=\dfrac{m}{V}$ 變為 2 倍。$\dfrac{1}{2}$ 是體積的變化；1 誤以為密度不變；4 是重複計算。',
    r'The pressure doubles, so the volume halves; the mass is unchanged, so the density $\dfrac{m}{V}$ becomes 2 times. $\dfrac{1}{2}$ is the change in volume; 1 assumes the density is unchanged; 4 double-counts.'))

# B20 難：注射器有死體積
Q.append(mc(3,
    r'一名學生用注射器及壓強感應器驗證波義耳定律。連接注射器與感應器的膠管內有體積 $v$ 的空氣，但他只記錄注射器刻度上的讀數 $V$。若把 $V$ 對 $\dfrac{1}{p}$ 作圖，所得的圖線是',
    r'A student uses a syringe and a pressure sensor to verify Boyle’s law. The tubing connecting the syringe to the sensor contains air of volume $v$, but he records only the reading $V$ on the syringe scale. If $V$ is plotted against $\dfrac{1}{p}$, the graph obtained is',
    (r'一條直線，與 $V$ 軸相交於 $-v$。', r'a straight line cutting the $V$-axis at $-v$.'),
    [(r'一條穿過原點的直線。', r'a straight line through the origin.'),
     (r'一條直線，與 $V$ 軸相交於 $+v$。', r'a straight line cutting the $V$-axis at $+v$.'),
     (r'一條曲線，因為空氣總體積不是 $V$。', r'a curve, because the total volume of the air is not $V$.')],
    r'總體積是 $V+v$：$p(V+v)=k$，$V=k\cdot\dfrac{1}{p}-v$。所以 $V$ 對 $\dfrac{1}{p}$ 仍是直線，斜率 $k$，截距 $-v$（負值）。',
    r'The total volume is $V+v$: $p(V+v)=k$, so $V=k\cdot\dfrac{1}{p}-v$. Hence $V$ against $\dfrac{1}{p}$ is still a straight line with slope $k$ and intercept $-v$ (negative).'))

# B21 中：哪些情況可用波義耳定律
Q.append(mc(2,
    r'在下列哪些情況中，可以用波義耳定律計算氣體的壓強或體積？\\(1) 一個氣泡由溫度均勻的湖底慢慢升至水面。\\(2) 一個氣球慢慢漏氣，溫度不變。\\(3) 一包密封的薯片在溫度不變的情況下被慢慢帶上高山。',
    r'In which of the following situations can Boyle’s law be used to calculate the pressure or volume of the gas?\\(1) A bubble rises slowly from the bottom of a lake of uniform temperature to the surface.\\(2) A balloon leaks slowly at constant temperature.\\(3) A sealed bag of crisps is slowly taken up a mountain at constant temperature.',
    st('13'), [st('12'), st('3'), st('123')],
    r'波義耳定律要求氣體質量及溫度不變。(1)、(3) 符合。(2) 氣球漏氣，球內氣體的質量減少，不能用。',
    r'Boyle’s law requires a fixed mass of gas at constant temperature. (1) and (3) satisfy this. In (2) the balloon leaks, so the mass of gas inside decreases and the law cannot be used.'))

# B22 易：倒置杯壓入水中
V22 = 1.0e5 * 300 / 1.2e5
Q.append(mc(1,
    r'把一個倒置的杯垂直壓入水中，杯內困住了 300 cm$^3$、壓強 $1.0\times10^{5}$ Pa 的空氣。在某深度時，杯內空氣的壓強變為 $1.2\times10^{5}$ Pa。假設溫度不變，杯內空氣的體積是多少？',
    r'An inverted cup is pushed vertically into water, trapping 300 cm$^3$ of air at $1.0\times10^{5}$ Pa. At a certain depth the pressure of the trapped air becomes $1.2\times10^{5}$ Pa. Assuming the temperature is constant, what is the volume of the trapped air?',
    '%s cm$^3$' % sf(V22, 3), ['360 cm$^3$', '240 cm$^3$', '280 cm$^3$'],
    r'$V_2=\dfrac{(1.0\times10^{5})(300)}{1.2\times10^{5}}=%s$ cm$^3$。360 cm$^3$ 是倒轉壓強比；240 cm$^3$ 是把體積減少 20\%%；280 cm$^3$ 是把壓強增加的 $0.2\times10^{5}$ Pa 誤當作 20 cm$^3$ 減去。' % sf(V22, 3),
    r'$V_2=\dfrac{(1.0\times10^{5})(300)}{1.2\times10^{5}}=%s$ cm$^3$. 360 cm$^3$ inverts the pressure ratio; 240 cm$^3$ reduces the volume by 20\%%; 280 cm$^3$ wrongly subtracts 20 cm$^3$ for the pressure rise of $0.2\times10^{5}$ Pa.' % sf(V22, 3)))

# B23 中：兩支注射器壓強之比
pP, pQ = 100 * 50 / 20, 100 * 40 / 10
Q.append(mc(2,
    r'兩支出口封住的注射器 P 及 Q 內的空氣原來的壓強都是 100 kPa。在定溫下，P 內空氣由 50 cm$^3$ 被壓縮至 20 cm$^3$，Q 內空氣由 40 cm$^3$ 被壓縮至 10 cm$^3$。P 與 Q 最終壓強之比 $p_\text{P}:p_\text{Q}$ 是多少？',
    r'The air in two syringes P and Q with sealed nozzles is initially at 100 kPa. At constant temperature, the air in P is compressed from 50 cm$^3$ to 20 cm$^3$, and the air in Q from 40 cm$^3$ to 10 cm$^3$. What is the ratio of the final pressures $p_\text{P}:p_\text{Q}$?',
    '5 : 8', ['2 : 1', '8 : 5', '1 : 1'],
    r'$p_\text{P}=\dfrac{100\times50}{20}=250$ kPa，$p_\text{Q}=\dfrac{100\times40}{10}=400$ kPa，比 $=250:400=5:8$。2 : 1 是兩者最終體積之比；8 : 5 倒轉了；1 : 1 誤以為兩者都被壓縮了 30 cm$^3$ 便相同。',
    r'$p_\text{P}=\dfrac{100\times50}{20}=250$ kPa, $p_\text{Q}=\dfrac{100\times40}{10}=400$ kPa, ratio $=250:400=5:8$. 2 : 1 is the ratio of the final volumes; 8 : 5 is inverted; 1 : 1 assumes both are the same because each is compressed by 30 cm$^3$.'))

# B24 中：找出異常數據
V24 = [10, 15, 20, 25, 30]
p24 = [300, 200, 165, 120, 100]
pv = [a * b for a, b in zip(V24, p24)]
Q.append(mc(2,
    r'一名學生在定溫下量度一定質量空氣的體積 $V$ 及壓強 $p$，結果如下表。其中一組讀數有明顯錯誤。是哪一組？',
    r'A student measures the volume $V$ and pressure $p$ of a fixed mass of air at constant temperature. The results are shown in the table. One set of readings is clearly wrong. Which one?',
    r'$V=20$ cm$^3$', [r'$V=10$ cm$^3$', r'$V=25$ cm$^3$', r'$V=30$ cm$^3$'],
    r'計算 $pV$：%s kPa cm$^3$。只有 $V=20$ cm$^3$ 的 $pV=%d$，其餘都是 3000，所以這組錯誤（應約為 150 kPa）。' % ('、'.join(str(x) for x in pv), pv[2]),
    r'Calculate $pV$: %s kPa cm$^3$. Only $V=20$ cm$^3$ gives $pV=%d$; all others give 3000, so this set is wrong (it should be about 150 kPa).' % (', '.join(str(x) for x in pv), pv[2]),
    fig=table([(r'$V$ / cm$^3$', [str(v) for v in V24]), (r'$p$ / kPa', [str(v) for v in p24])], hw=1.8, cw=1.1)))

# B25 中：單位判斷
Q.append(mc(2,
    r'用 $p_1V_1=p_2V_2$ 計算時，下列哪些陳述是正確的？\\(1) 體積可以用 cm$^3$ 為單位，只要兩邊單位相同。\\(2) 壓強可以用 kPa 為單位，只要兩邊單位相同。\\(3) 代入前必須把溫度轉為 K。',
    r'When using $p_1V_1=p_2V_2$, which of the following statements is/are correct?\\(1) The volumes may be in cm$^3$, as long as the same unit is used on both sides.\\(2) The pressures may be in kPa, as long as the same unit is used on both sides.\\(3) The temperature must be converted to K before substitution.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1)、(2) 正確：式子兩邊單位相消，只要一致便可。(3) 錯誤：波義耳定律的式中沒有溫度（溫度保持不變），不用代入溫度。',
    r'(1) and (2) are correct: the units cancel on both sides, so any consistent unit is fine. (3) is wrong: Boyle’s law contains no temperature (it is constant), so no temperature is substituted.'))

# B26 易：吸氣時肺擴張
p26 = 101 * 2.4 / 2.5
Q.append(mc(1,
    r'一個人吸氣前，肺內空氣的體積是 2.4 L，壓強是 101 kPa。胸腔擴張，使肺的容積增至 2.5 L，此時肺內空氣仍未增加。假設溫度不變，肺內空氣的壓強是多少？',
    r'Before a person breathes in, the air in the lungs has a volume of 2.4 L and a pressure of 101 kPa. The chest expands so that the lung volume increases to 2.5 L before any more air enters. Assuming the temperature is constant, what is the pressure of the air in the lungs?',
    '%s kPa' % sf(p26, 3), ['%s kPa' % sf(101 * 2.5 / 2.4, 3), '100 kPa', '4.04 kPa'],
    r'$p_2=\dfrac{101\times2.4}{2.5}=%s$ kPa。%s kPa 是倒轉體積比；100 kPa 是直接減 1；4.04 kPa 是 $\dfrac{101\times0.1}{2.5}$，只是壓強的改變量。肺內壓強低於大氣壓強，空氣便流入肺。' % (sf(p26, 3), sf(101 * 2.5 / 2.4, 3)),
    r'$p_2=\dfrac{101\times2.4}{2.5}=%s$ kPa. %s kPa inverts the volume ratio; 100 kPa simply subtracts 1; 4.04 kPa is $\dfrac{101\times0.1}{2.5}$, only the change in pressure. The lung pressure is below atmospheric pressure, so air flows in.' % (sf(p26, 3), sf(101 * 2.5 / 2.4, 3))))

# B27 難：逆算原來體積
V27 = 125 * 10 / (125 - 100)
Q.append(mc(3,
    r'一定質量的氣體在定溫下被壓縮。體積減少 10 cm$^3$ 後，壓強由 100 kPa 升至 125 kPa。氣體原來的體積是多少？',
    r'A fixed mass of gas is compressed at constant temperature. When its volume decreases by 10 cm$^3$, its pressure rises from 100 kPa to 125 kPa. What was the original volume of the gas?',
    '%s cm$^3$' % sf(V27, 2), ['40 cm$^3$', '12.5 cm$^3$', '60 cm$^3$'],
    r'$100V=125(V-10)$，$25V=1250$，$V=%s$ cm$^3$。40 cm$^3$ 是最終體積；12.5 cm$^3$ 是 $10\times1.25$；60 cm$^3$ 是把答案再加 10 cm$^3$。' % sf(V27, 2),
    r'$100V=125(V-10)$, $25V=1250$, $V=%s$ cm$^3$. 40 cm$^3$ is the final volume; 12.5 cm$^3$ is $10\times1.25$; 60 cm$^3$ wrongly adds a further 10 cm$^3$ to the answer.' % sf(V27, 2)))

# B28 中：同一等溫線上的點
Q.append(mc(2,
    r'一定質量的氣體在 120 kPa 時體積是 5.0 L。在相同溫度下，氣體的下列哪一組壓強及體積是可能的？',
    r'A fixed mass of gas has a volume of 5.0 L at 120 kPa. Which of the following pairs of pressure and volume is possible for the gas at the same temperature?',
    '80 kPa，7.5 L', ['60 kPa，2.5 L', '150 kPa，6.25 L', '200 kPa，4.0 L'],
    r'$pV=120\times5.0=600$ kPa L。$80\times7.5=600$ ✓；$60\times2.5=150$；$150\times6.25=937.5$；$200\times4.0=800$，都不等於 600。',
    r'$pV=120\times5.0=600$ kPa L. $80\times7.5=600$ ✓; $60\times2.5=150$; $150\times6.25=937.5$; $200\times4.0=800$, none of which equals 600.'))
Q[-1]['opts_en'] = [o.replace('，', ', ') for o in Q[-1].pop('opts')]
Q[-1]['opts_zh'] = [o.replace(', ', '，') for o in Q[-1]['opts_en']]
CHECK[-1] = (Q[-1]['opts_zh'], '80 kPa，7.5 L', Q[-1]['answer'])

# B29 易：定律內容
Q.append(mc(1,
    r'下列哪一項是波義耳定律的正確陳述？',
    r'Which of the following is a correct statement of Boyle’s law?',
    ('一定質量的氣體在溫度不變時，壓強與體積成反比。', 'For a fixed mass of gas at constant temperature, the pressure is inversely proportional to the volume.'),
    [('一定質量的氣體在溫度不變時，壓強與體積成正比。', 'For a fixed mass of gas at constant temperature, the pressure is directly proportional to the volume.'),
     ('一定質量的氣體在體積不變時，壓強與溫度成反比。', 'For a fixed mass of gas at constant volume, the pressure is inversely proportional to the temperature.'),
     ('任何氣體的壓強與體積的乘積都是 1。', 'For any gas, the product of pressure and volume equals 1.')],
    r'波義耳定律：一定質量、溫度不變時 $p\propto\dfrac{1}{V}$。其餘選項把關係或條件弄錯。',
    r'Boyle’s law: for a fixed mass at constant temperature, $p\propto\dfrac{1}{V}$. The other options state the wrong relation or condition.'))

# B30 易：空氣柱長度
L30 = 30.0 * 100 / 150
Q.append(mc(1,
    r'在波義耳定律實驗中，均勻玻璃管內的空氣柱在壓強 100 kPa 時長 30.0 cm。壓強增至 150 kPa 後（溫度不變），空氣柱長多少？',
    r'In a Boyle’s law experiment, the air column in a uniform glass tube is 30.0 cm long at a pressure of 100 kPa. After the pressure is increased to 150 kPa (at constant temperature), how long is the air column?',
    '%s cm' % sf(L30, 3), ['45.0 cm', '15.0 cm', '10.0 cm'],
    r'均勻管 $V\propto l$：$l_2=\dfrac{100\times30.0}{150}=%s$ cm。45.0 cm 是倒轉壓強比；15.0 cm 誤以為長度減半；10.0 cm 是長度的減少量。' % sf(L30, 3),
    r'Uniform tube, $V\propto l$: $l_2=\dfrac{100\times30.0}{150}=%s$ cm. 45.0 cm inverts the pressure ratio; 15.0 cm assumes the length halves; 10.0 cm is the decrease in length.' % sf(L30, 3),
    fig_zh=column_app('zh'), fig_en=column_app('en')))

# B31 難：體積增加 50%，壓強減少百分比
Q.append(mc(3,
    r'一定質量的氣體在定溫下膨脹，體積增加了 50\%。氣體的壓強減少了多少？',
    r'A fixed mass of gas expands at constant temperature so that its volume increases by 50\%. By how much does the pressure of the gas decrease?',
    r'33\%', [r'50\%', r'67\%', r'150\%'],
    r'$V_2=1.5V_1$，$p_2=\dfrac{p_1}{1.5}=0.667p_1$，減少 $33\%$。50\% 誤以為增減百分比相同；67\% 是最終壓強所佔的百分比；150\% 是體積的最終百分比。',
    r'$V_2=1.5V_1$, $p_2=\dfrac{p_1}{1.5}=0.667p_1$, a decrease of 33\%. 50\% assumes equal percentage changes; 67\% is the final pressure as a percentage; 150\% is the final volume as a percentage.'))

# B32 難：抽氣機
Vf, Vpump = 1.0, 0.25
r32 = Vf / (Vf + Vpump)
p32 = 100 * r32 ** 2
Q.append(mc(3,
    r'一個容積 1.0 L 的燒瓶內空氣的壓強是 100 kPa。用一部抽氣泵抽氣，每次抽氣時，泵的 0.25 L 空筒先與燒瓶相通（瓶內空氣膨脹至 1.25 L），然後泵把筒內的空氣排出。假設溫度不變，抽氣 2 次後燒瓶內空氣的壓強是多少？',
    r'A flask of volume 1.0 L contains air at 100 kPa. A vacuum pump is used; in each stroke, the empty 0.25 L barrel of the pump is first connected to the flask (so the air expands to 1.25 L), and then the air in the barrel is expelled. Assuming the temperature is constant, what is the pressure of the air in the flask after 2 strokes?',
    '%s kPa' % sf(p32, 2), ['50 kPa', '80 kPa', '60 kPa'],
    r'每次：$p\to p\times\dfrac{1.0}{1.25}=0.80p$。2 次後 $p=100\times0.80^2=%s$ kPa。80 kPa 只計了 1 次；60 kPa 是每次減 20 kPa；50 kPa 誤以為 2 次共抽走 0.50 L，即一半空氣。' % sf(p32, 2),
    r'Each stroke: $p\to p\times\dfrac{1.0}{1.25}=0.80p$. After 2 strokes $p=100\times0.80^2=%s$ kPa. 80 kPa counts one stroke only; 60 kPa subtracts 20 kPa each time; 50 kPa assumes 2 strokes remove 0.50 L, i.e.\ half of the air.' % sf(p32, 2)))

# B33 易
Q.append(mc(1,
    r'一定質量的空氣在 200 kPa 時體積是 15 cm$^3$。在定溫下，空氣的壓強降至 100 kPa 時，體積是多少？',
    r'A fixed mass of air has a volume of 15 cm$^3$ at 200 kPa. At constant temperature, what is its volume when the pressure falls to 100 kPa?',
    '30 cm$^3$', ['7.5 cm$^3$', '15 cm$^3$', '115 cm$^3$'],
    r'$V_2=\dfrac{200\times15}{100}=30$ cm$^3$。7.5 cm$^3$ 誤以為 $V\propto p$；15 cm$^3$ 誤以為體積不變；115 cm$^3$ 是把 100 加上 15。',
    r'$V_2=\dfrac{200\times15}{100}=30$ cm$^3$. 7.5 cm$^3$ assumes $V\propto p$; 15 cm$^3$ assumes no change; 115 cm$^3$ adds 100 to 15.'))

# =====================================================================
# 課題 boyle：SQ 20
# =====================================================================

# BS1 易：空氣柱裝置
l1b, p1b, p2b = 40.0, 100.0, 160.0
l2b = l1b * p1b / p2b
Q.append(sq(1,
    r'圖中的裝置用來研究空氣柱的壓強 $p$ 與長度 $l$ 的關係。玻璃管的截面均勻，管頂封閉。用打氣筒經活門加壓時，油被壓入玻璃管，空氣柱變短。',
    r'The apparatus in the figure is used to study how the pressure $p$ of an air column varies with its length $l$. The glass tube has a uniform cross-section and is closed at the top. When the pressure is increased with a foot pump through the valve, oil is pushed into the tube and the air column becomes shorter.',
    [P(1, 2, r'實驗中哪兩個量須保持不變？', r'Which two quantities must be kept constant in the experiment?',
       r'空氣的質量及溫度 \quad 1', r'The mass and the temperature of the air \quad 1', '1'),
     P(2, 2, r'壓強是 100 kPa 時，空氣柱長 40.0 cm。求壓強是 160 kPa 時空氣柱的長度。',
       r'At a pressure of 100 kPa the air column is 40.0 cm long. Find its length at a pressure of 160 kPa.',
       r'$V\propto l$，$p_1l_1=p_2l_2$ \quad 1M\\$l_2=\dfrac{100\times40.0}{160}=%s$ cm \quad 1A' % sf(l2b, 3),
       r'$V\propto l$, $p_1l_1=p_2l_2$ \quad 1M\\$l_2=\dfrac{100\times40.0}{160}=%s$ cm \quad 1A' % sf(l2b, 3), '1M+1A'),
     P(2, 3, r'每次加壓後，為何要等候約一分鐘才讀數？讀取空氣柱長度時應注意甚麼？',
       r'Why should one wait about one minute after each increase in pressure before taking readings? What should be noted when reading the length of the air column?',
       r'讓空氣柱的溫度回復室溫（加壓時溫度上升）\quad 1\\視線與油面（彎月面）同高，避免視差 \quad 1',
       r'To let the air column return to room temperature (it warms up on compression) \quad 1\\The eye should be level with the oil surface (meniscus) to avoid parallax \quad 1', '1+1')],
    fig_zh=column_app('zh', '$l$'), fig_en=column_app('en', '$l$')))

# BS2 中：注射器 + 感應器數據
V2s = [20.0, 25.0, 30.0, 40.0, 50.0]
p2s = [250.0, 201.0, 167.0, 125.0, 100.0]
pv2 = [a * b for a, b in zip(V2s, p2s)]
p12 = 5000 / 12.0
Q.append(sq(2,
    r'一名學生用圖中的裝置研究定溫下注射器內空氣的壓強 $p$ 與體積 $V$ 的關係，結果如表所示。',
    r'A student uses the set-up in the figure to study how the pressure $p$ of the air in a syringe varies with its volume $V$ at constant temperature. The results are shown in the table.',
    [P(3, 3, r'計算每組數據的 $pV$，並說明結果是否支持波義耳定律。',
       r'Calculate $pV$ for each set of data, and state whether the results support Boyle’s law.',
       r'$pV$ = %s kPa cm$^3$ \quad 2（全對 2 分，錯一個 1 分）\\$pV$ 大致不變，支持波義耳定律 \quad 1' % '、'.join('%d' % round(x) for x in pv2),
       r'$pV$ = %s kPa cm$^3$ \quad 2 (all correct 2 marks, one wrong 1 mark)\\$pV$ is roughly constant, supporting Boyle’s law \quad 1' % ', '.join('%d' % round(x) for x in pv2), '2+1'),
     P(2, 2, r'預測空氣體積被壓縮至 12 cm$^3$ 時的壓強。', r'Predict the pressure when the air is compressed to 12 cm$^3$.',
       r'$p=\dfrac{5000}{12}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p12, 3), r'$p=\dfrac{5000}{12}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p12, 3), '1M+1A'),
     P(1, 2, r'提出一項改善實驗準確度的做法。', r'Suggest one way to improve the accuracy of the experiment.',
       r'慢慢推柱塞／每次讀數前等候，使溫度不變；或不要用手握住注射器筒身；或用短的連接管減少管內空氣 \quad 1',
       r'Push the plunger slowly / wait before each reading so the temperature stays constant; or do not hold the barrel with the hand; or use short tubing to reduce the air in it \quad 1', '1')],
    fig_zh=side(syringe_fig('zh'), table([(r'$V$ / cm$^3$', ['%g' % v for v in V2s]), (r'$p$ / kPa', ['%g' % v for v in p2s])], hw=1.5, cw=0.95), 8.0, 0.6),
    fig_en=side(syringe_fig('en'), table([(r'$V$ / cm$^3$', ['%g' % v for v in V2s]), (r'$p$ / kPa', ['%g' % v for v in p2s])], hw=1.5, cw=0.95), 8.0, 0.6)))

# BS3 中：p–V 曲線
k3 = 120 * 5.0
def _bs3(X, Y):
    b = curve(X, Y, lambda v: k3 / v, 1.25, 8.0, 80)
    b += dot(X, Y, 5.0, 120, 'P', 'above right') + dot(X, Y, 2.0, 300, 'Q', 'above right')
    return b
Q.append(sq(2,
    r'圖中曲線顯示一定質量的氣體在定溫下壓強 $p$ 隨體積 $V$ 的變化，P 及 Q 是曲線上兩點。',
    r'The curve shows how the pressure $p$ of a fixed mass of gas varies with its volume $V$ at constant temperature. P and Q are two points on the curve.',
    [P(2, 2, r'由圖讀出 P 及 Q 的壓強及體積，並證明它們符合波義耳定律。', r'Read the pressure and volume at P and at Q from the graph, and show that they obey Boyle’s law.',
       r'P：$(5.0\text{ L},120\text{ kPa})$，Q：$(2.0\text{ L},300\text{ kPa})$ \quad 1\\$120\times5.0=300\times2.0=600$ kPa L \quad 1',
       r'P: $(5.0\text{ L},120\text{ kPa})$, Q: $(2.0\text{ L},300\text{ kPa})$ \quad 1\\$120\times5.0=300\times2.0=600$ kPa L \quad 1', '1+1'),
     P(2, 2, r'求氣體體積是 7.5 L 時的壓強。', r'Find the pressure when the volume of the gas is 7.5 L.',
       r'$p=\dfrac{600}{7.5}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(k3 / 7.5, 2), r'$p=\dfrac{600}{7.5}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(k3 / 7.5, 2), '1M+1A'),
     P(1, 2, r'若改為把 $p$ 對 $\dfrac{1}{V}$ 作圖，描述所得的圖線，並寫出其斜率。', r'If $p$ is plotted against $\dfrac{1}{V}$ instead, describe the graph obtained and state its slope.',
       r'穿過原點的直線，斜率 $=pV=600$ kPa L \quad 1', r'A straight line through the origin with slope $=pV=600$ kPa L \quad 1', '1')],
    fig=graph((0, 8, 0.5), (0, 500, 25), r'$V$ / L', r'$p$ / kPa', _bs3, s=0.4, xt=2, yt=4)))

# BS4 易：潛水員呼出的氣泡
V4 = 3.0e5 * 2.0 / 1.0e5
Q.append(sq(1,
    r'一名潛水員在海底呼出一個體積 2.0 cm$^3$ 的氣泡，該處的壓強是 $3.0\times10^{5}$ Pa。氣泡升至海面，海面的壓強是 $1.0\times10^{5}$ Pa。',
    r'A diver at the sea bed breathes out a bubble of volume 2.0 cm$^3$, where the pressure is $3.0\times10^{5}$ Pa. The bubble rises to the sea surface, where the pressure is $1.0\times10^{5}$ Pa.',
    [P(2, 2, r'求氣泡到達海面時的體積。', r'Find the volume of the bubble when it reaches the surface.',
       r'$V_2=\dfrac{(3.0\times10^{5})(2.0)}{1.0\times10^{5}}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V4, 2),
       r'$V_2=\dfrac{(3.0\times10^{5})(2.0)}{1.0\times10^{5}}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V4, 2), '1M+1A'),
     P(1, 1, r'寫出 (a) 中計算所作的一個假設。', r'State one assumption made in the calculation in (a).',
       r'溫度不變（或氣泡內氣體質量不變）\quad 1', r'The temperature is constant (or the mass of gas in the bubble is constant) \quad 1', '1'),
     P(1, 2, r'若海面的水溫比海底高，氣泡在海面的實際體積會比 (a) 的答案大還是小？', r'If the water at the surface is warmer than at the sea bed, will the actual volume of the bubble at the surface be larger or smaller than the answer to (a)?',
       r'較大：溫度升高，氣體在相同壓強下體積較大 \quad 1', r'Larger: at a higher temperature the gas has a larger volume at the same pressure \quad 1', '1')]))

# BS5 難：兩容器，X 300 kPa，Y 50 kPa
pX5, VX5, pY5, VY5 = 300.0, 2.0, 50.0, 3.0
pf5 = (pX5 * VX5 + pY5 * VY5) / (VX5 + VY5)
VXat = pX5 * VX5 / pf5  # X 原有空氣在最終壓強下的體積
Q.append(sq(3,
    r'圖中容器 X（容積 2.0 L）載有壓強 300 kPa 的空氣，容器 Y（容積 3.0 L）載有壓強 50 kPa 的空氣。連接管的體積可略去。把活栓打開，溫度保持不變。',
    r'In the figure, container X (volume 2.0 L) contains air at 300 kPa, and container Y (volume 3.0 L) contains air at 50 kPa. The volume of the connecting tube is negligible. The tap is opened and the temperature stays constant.',
    [P(1, 2, r'活栓打開後，空氣會向哪個方向流動？為甚麼？', r'After the tap is opened, in which direction does the air flow? Why?',
       r'由 X 流向 Y，因為 X 的壓強較高 \quad 1', r'From X to Y, because the pressure in X is higher \quad 1', '1'),
     P(2, 3, r'求最終的壓強。', r'Find the final pressure.',
       r'$p(2.0+3.0)=300(2.0)+50(3.0)$ \quad 1M\\$p=%s$ kPa \quad 1A' % sf(pf5, 3), r'$p(2.0+3.0)=300(2.0)+50(3.0)$ \quad 1M\\$p=%s$ kPa \quad 1A' % sf(pf5, 3), '1M+1A'),
     P(2, 3, r'原本在 X 內的空氣，最終有多少比例仍留在 X 內？', r'What fraction of the air originally in X finally remains in X?',
       r'X 原有空氣在 %s kPa 下的體積 $=\dfrac{300\times2.0}{%s}=%s$ L \quad 1M\\留在 X 的比例 $=\dfrac{2.0}{%s}=%s$ \quad 1A' % (sf(pf5, 3), sf(pf5, 3), sf(VXat, 3), sf(VXat, 3), sf(2.0 / VXat, 2)),
       r'Volume of the original X air at %s kPa $=\dfrac{300\times2.0}{%s}=%s$ L \quad 1M\\Fraction remaining in X $=\dfrac{2.0}{%s}=%s$ \quad 1A' % (sf(pf5, 3), sf(pf5, 3), sf(VXat, 3), sf(VXat, 3), sf(2.0 / VXat, 2)), '1M+1A')],
    fig_zh=two_vessels('zh', r'2.0 L\\300 kPa', r'3.0 L\\50 kPa'), fig_en=two_vessels('en', r'2.0 L\\300 kPa', r'3.0 L\\50 kPa')))

# BS6 中：打氣筒
Vb6, p06, pv6, L6 = 300.0, 100.0, 250.0, 30.0
V6 = Vb6 * p06 / pv6
d6 = L6 * (1 - V6 / Vb6)
Q.append(sq(2,
    r'圖中打氣筒的筒身截面均勻，柱塞與活門之間長 30 cm，困住 300 cm$^3$、壓強 100 kPa 的空氣。輪胎內空氣的壓強是 250 kPa。推入柱塞時，只有當筒內壓強達到 250 kPa，活門才會打開讓空氣進入輪胎。假設溫度不變。',
    r'The barrel of the pump in the figure has a uniform cross-section. The plunger is 30 cm from the valve and traps 300 cm$^3$ of air at 100 kPa. The air in the tyre is at 250 kPa. When the plunger is pushed in, the valve opens to let air into the tyre only when the pressure in the barrel reaches 250 kPa. Assume the temperature is constant.',
    [P(2, 2, r'求活門剛打開時筒內空氣的體積。', r'Find the volume of the air in the barrel when the valve just opens.',
       r'$V=\dfrac{100\times300}{250}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V6, 3), r'$V=\dfrac{100\times300}{250}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V6, 3), '1M+1A'),
     P(2, 2, r'活門打開前，柱塞被推入了多遠？', r'How far has the plunger been pushed in before the valve opens?',
       r'長度 $\propto V$：$30\times\dfrac{%s}{300}=%s$ cm \quad 1M\\推入 $30-%s=%s$ cm \quad 1A' % (sf(V6, 3), sf(L6 * V6 / Vb6, 2), sf(L6 * V6 / Vb6, 2), sf(d6, 2)),
       r'Length $\propto V$: $30\times\dfrac{%s}{300}=%s$ cm \quad 1M\\Pushed in by $30-%s=%s$ cm \quad 1A' % (sf(V6, 3), sf(L6 * V6 / Vb6, 2), sf(L6 * V6 / Vb6, 2), sf(d6, 2)), '1M+1A'),
     P(2, 3, r'實際上快速泵氣時，打氣筒會變暖。解釋這會令活門比 (b) 的計算較早還是較遲打開。', r'In practice, the pump becomes warm when it is used quickly. Explain whether this makes the valve open earlier or later than calculated in (b).',
       r'空氣被壓縮時溫度上升，同一體積下壓強較大 \quad 1\\筒內壓強較早達到 250 kPa，活門較早打開 \quad 1',
       r'The air warms up when compressed, so its pressure is higher at the same volume \quad 1\\The pressure reaches 250 kPa sooner, so the valve opens earlier \quad 1', '1+1')],
    fig_zh=pump_fig('zh', '30 cm'), fig_en=pump_fig('en', '30 cm')))

# BS7 中：p–1/V 數據點
V7s = [12.5, 16.7, 25.0, 50.0]
k7 = 3000.0
def _bs7(X, Y):
    b = curve(X, Y, lambda x: k7 * x / 100, 0, 9, 2, 'thick')
    for v in V7s:
        b += cross(X, Y, 100 / v, k7 / v)
    return b
Q.append(sq(2,
    r'一名學生在定溫下量度注射器內一定質量空氣的壓強 $p$ 及體積 $V$，並把 $p$ 對 $\dfrac{1}{V}$ 作圖，如下所示（$V$ 以 cm$^3$ 為單位）。',
    r'A student measures the pressure $p$ and volume $V$ of a fixed mass of air in a syringe at constant temperature, and plots $p$ against $\dfrac{1}{V}$ as shown ($V$ in cm$^3$).',
    [P(1, 2, r'為何把 $p$ 對 $\dfrac{1}{V}$ 作圖，而不是對 $V$ 作圖？', r'Why is $p$ plotted against $\dfrac{1}{V}$ rather than against $V$?',
       r'若 $p\propto\dfrac{1}{V}$，所得的是穿過原點的直線，較易判斷（$p$ 對 $V$ 是曲線）\quad 1',
       r'If $p\propto\dfrac{1}{V}$, a straight line through the origin is obtained, which is easier to judge ($p$ against $V$ is a curve) \quad 1', '1'),
     P(2, 3, r'求圖線的斜率，並說明它代表甚麼。', r'Find the slope of the graph and state what it represents.',
       r'斜率 $=\dfrac{240}{8.0\times10^{-2}}=%s$ kPa cm$^3$ \quad 1A\\代表 $pV$（常數）\quad 1' % sf(k7, 2),
       r'Slope $=\dfrac{240}{8.0\times10^{-2}}=%s$ kPa cm$^3$ \quad 1A\\It represents $pV$ (the constant) \quad 1' % sf(k7, 2), '1A+1'),
     P(2, 2, r'求空氣的壓強是 150 kPa 時的體積。', r'Find the volume of the air when its pressure is 150 kPa.',
       r'$V=\dfrac{3000}{150}$ \quad 1M\\$=20$ cm$^3$ \quad 1A', r'$V=\dfrac{3000}{150}$ \quad 1M\\$=20$ cm$^3$ \quad 1A', '1M+1A')],
    fig=graph((0, 9, 0.5), (0, 280, 20), r'$\dfrac{1}{V}$ / $10^{-2}$ cm$^{-3}$', r'$p$ / kPa', _bs7, s=0.42, xt=2, yt=2)))

# BS8 易：擠壓膠樽
p8 = 101 * 500 / 450
A8 = 5.0e-4
F8 = (p8 - 101) * 1000 * A8
Q.append(sq(1,
    r'一個扭緊蓋的膠水樽內有 500 cm$^3$、壓強 101 kPa 的空氣。用手擠壓水樽，使內部空氣的體積變為 450 cm$^3$。假設溫度不變。',
    r'A plastic bottle with its cap screwed on contains 500 cm$^3$ of air at 101 kPa. The bottle is squeezed so that the volume of the air inside becomes 450 cm$^3$. Assume the temperature is constant.',
    [P(2, 2, r'求被擠壓後樽內空氣的壓強。', r'Find the pressure of the air inside after squeezing.',
       r'$p_2=\dfrac{101\times500}{450}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p8, 3), r'$p_2=\dfrac{101\times500}{450}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p8, 3), '1M+1A'),
     P(2, 2, r'樽蓋內面的面積是 5.0 cm$^2$，樽外大氣壓強是 101 kPa。求空氣作用於樽蓋的淨力。', r'The inner area of the cap is 5.0 cm$^2$ and the atmospheric pressure outside is 101 kPa. Find the net force exerted by the air on the cap.',
       r'$F=(%s-101)\times10^{3}\times5.0\times10^{-4}$ \quad 1M\\$=%s$ N（向外）\quad 1A' % (sf(p8, 4), sf(F8, 2)),
       r'$F=(%s-101)\times10^{3}\times5.0\times10^{-4}$ \quad 1M\\$=%s$ N (outwards) \quad 1A' % (sf(p8, 4), sf(F8, 2)), '1M+1A')]))

# BS9 中：氣象氣球
V9a, p9a, p9b, V9burst = 2.0, 100.0, 25.0, 6.0
V9 = V9a * p9a / p9b
pb9 = V9a * p9a / V9burst
Q.append(sq(2,
    r'一個未完全充脹的氣象氣球在地面時載有 2.0 m$^3$ 氦氣，壓強是 100 kPa。氣球升空時，球內氦氣的壓強與外面的大氣壓強相同。先假設溫度不變。',
    r'A partly inflated weather balloon contains 2.0 m$^3$ of helium at 100 kPa on the ground. As the balloon rises, the pressure of the helium is equal to the atmospheric pressure outside. First assume the temperature is constant.',
    [P(2, 2, r'在大氣壓強是 25 kPa 的高度，求氣球的體積。', r'Find the volume of the balloon at a height where the atmospheric pressure is 25 kPa.',
       r'$V=\dfrac{100\times2.0}{25}$ \quad 1M\\$=%s$ m$^3$ \quad 1A' % sf(V9, 2), r'$V=\dfrac{100\times2.0}{25}$ \quad 1M\\$=%s$ m$^3$ \quad 1A' % sf(V9, 2), '1M+1A'),
     P(2, 2, r'氣球在體積達到 6.0 m$^3$ 時便會爆破。求氣球爆破時的大氣壓強。', r'The balloon bursts when its volume reaches 6.0 m$^3$. Find the atmospheric pressure at which it bursts.',
       r'$p=\dfrac{100\times2.0}{6.0}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(pb9, 3), r'$p=\dfrac{100\times2.0}{6.0}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(pb9, 3), '1M+1A'),
     P(2, 3, r'實際上高空的氣溫比地面低得多。這會令氣球在較高還是較低的高度爆破？試解釋。', r'In fact the air high up is much colder than at the ground. Will this make the balloon burst at a greater or smaller height? Explain.',
       r'溫度較低時，同一壓強下氦氣的體積較小 \quad 1\\要到壓強更低（更高）的地方體積才達到 6.0 m$^3$，所以在較高的高度爆破 \quad 1',
       r'At a lower temperature the helium has a smaller volume at the same pressure \quad 1\\The volume reaches 6.0 m$^3$ only at a lower pressure, i.e.\ a greater height, so it bursts higher \quad 1', '1+1')]))

# BS10 難：死體積 + 表
v10 = 4.0
k10 = 3600.0
V10 = [20.0, 30.0, 40.0]
p10 = [k10 / (v + v10) for v in V10]
p10r = [round(x) for x in p10]
_v10 = sf((p10r[2] * 40 - p10r[0] * 20) / (p10r[0] - p10r[2]), 2)
Q.append(sq(3,
    r'一名學生用注射器及壓強感應器做波義耳定律實驗。他只記錄注射器刻度上的讀數 $V$，忽略了連接管內空氣的體積 $v$。溫度保持不變，結果如下表：',
    r'A student does a Boyle’s law experiment with a syringe and a pressure sensor. He records only the reading $V$ on the syringe scale, ignoring the volume $v$ of the air in the connecting tube. The temperature is kept constant. The results are shown in the table:',
    [P(2, 2, r'計算每組數據的 $pV$，並說明為何這些結果看來不符合波義耳定律。', r'Calculate $pV$ for each set of data and explain why the results seem not to obey Boyle’s law.',
       r'$pV$ = %s kPa cm$^3$ \quad 1\\$pV$ 隨 $V$ 增大而增加，並非常數 \quad 1' % '、'.join('%d' % (a * b) for a, b in zip(V10, p10r)),
       r'$pV$ = %s kPa cm$^3$ \quad 1\\$pV$ increases with $V$; it is not constant \quad 1' % ', '.join('%d' % (a * b) for a, b in zip(V10, p10r)), '1+1'),
     P(3, 4, r'空氣的總體積是 $V+v$。利用第一及第三組數據求 $v$。', r'The total volume of the air is $V+v$. Use the first and third sets of data to find $v$.',
       r'$%d(20+v)=%d(40+v)$ \quad 1M\\$%dv=%d$ \quad 1M\\$v=%s$ cm$^3$ \quad 1A' % (p10r[0], p10r[2], p10r[0] - p10r[2], p10r[2] * 40 - p10r[0] * 20, sf((p10r[2] * 40 - p10r[0] * 20) / (p10r[0] - p10r[2]), 2)),
       r'$%d(20+v)=%d(40+v)$ \quad 1M\\$%dv=%d$ \quad 1M\\$v=%s$ cm$^3$ \quad 1A' % (p10r[0], p10r[2], p10r[0] - p10r[2], p10r[2] * 40 - p10r[0] * 20, sf((p10r[2] * 40 - p10r[0] * 20) / (p10r[0] - p10r[2]), 2)), '1M+1M+1A'),
     P(2, 2, r'用第二組數據驗證你在 (b) 的答案。', r'Use the second set of data to check your answer to (b).',
       r'$%d\times(30+%s)=%s$ kPa cm$^3$ \quad 1M\\與 $%d\times(20+%s)=%s$ 相近，答案合理 \quad 1' % (p10r[1], _v10, sf(p10r[1] * (30 + float(_v10)), 4), p10r[0], _v10, sf(p10r[0] * (20 + float(_v10)), 4)),
       r'$%d\times(30+%s)=%s$ kPa cm$^3$ \quad 1M\\close to $%d\times(20+%s)=%s$, so the answer is reasonable \quad 1' % (p10r[1], _v10, sf(p10r[1] * (30 + float(_v10)), 4), p10r[0], _v10, sf(p10r[0] * (20 + float(_v10)), 4)), '1M+1')],
    fig=table([(r'$V$ / cm$^3$', ['%g' % v for v in V10]), (r'$p$ / kPa', ['%d' % v for v in p10r])], hw=1.8, cw=1.2)))

# BS11 易：定律及密度
Q.append(sq(1,
    r'一支出口封住的注射器內有 60 cm$^3$、壓強 100 kPa 的空氣。',
    r'A syringe with a sealed nozzle contains 60 cm$^3$ of air at 100 kPa.',
    [P(1, 2, r'寫出波義耳定律。', r'State Boyle’s law.',
       r'一定質量的氣體在溫度不變時，壓強與體積成反比 \quad 1', r'For a fixed mass of gas at constant temperature, the pressure is inversely proportional to the volume \quad 1', '1'),
     P(2, 2, r'在定溫下把空氣壓縮，直至壓強變為 200 kPa。求空氣的體積。', r'The air is compressed at constant temperature until the pressure is 200 kPa. Find the volume of the air.',
       r'$V_2=\dfrac{100\times60}{200}$ \quad 1M\\$=30$ cm$^3$ \quad 1A', r'$V_2=\dfrac{100\times60}{200}$ \quad 1M\\$=30$ cm$^3$ \quad 1A', '1M+1A'),
     P(1, 1, r'空氣的密度變為原來的多少倍？', r'How many times the original density is the new density of the air?',
       r'2 倍（質量不變，體積減半）\quad 1A', r'2 times (same mass, half the volume) \quad 1A', '1A')]))

# BS12 中：氮氣瓶為橡皮艇充氣
Vt12, pt12, Vd12, pd12 = 0.030, 1.2e7, 0.36, 1.2e5
Vtot12 = pt12 * Vt12 / pd12
n12 = (Vtot12 - Vt12) / Vd12
Q.append(sq(2,
    r'一個容積 0.030 m$^3$ 的氣瓶載有壓強 $1.2\times10^{7}$ Pa 的空氣，用來為橡皮艇充氣。每艘橡皮艇充氣後的容積是 0.36 m$^3$，艇內空氣的壓強是 $1.2\times10^{5}$ Pa。橡皮艇最初是扁的（艇內沒有空氣）。假設溫度不變。',
    r'A cylinder of volume 0.030 m$^3$ contains air at $1.2\times10^{7}$ Pa and is used to inflate rubber dinghies. Each inflated dinghy has a volume of 0.36 m$^3$ and the air inside is at $1.2\times10^{5}$ Pa. The dinghies are flat at first (no air inside). Assume the temperature is constant.',
    [P(2, 2, r'求氣瓶內的空氣在 $1.2\times10^{5}$ Pa 下的體積。', r'Find the volume of the air in the cylinder at $1.2\times10^{5}$ Pa.',
       r'$V=\dfrac{(1.2\times10^{7})(0.030)}{1.2\times10^{5}}$ \quad 1M\\$=%s$ m$^3$ \quad 1A' % sf(Vtot12, 2),
       r'$V=\dfrac{(1.2\times10^{7})(0.030)}{1.2\times10^{5}}$ \quad 1M\\$=%s$ m$^3$ \quad 1A' % sf(Vtot12, 2), '1M+1A'),
     P(2, 3, r'這氣瓶最多可為多少艘橡皮艇完全充氣？', r'What is the greatest number of dinghies that can be fully inflated with this cylinder?',
       r'可用體積 $=%s-0.030=%s$ m$^3$（瓶內留有 0.030 m$^3$）\quad 1M\\$\dfrac{%s}{0.36}=%s$，即 %d 艘 \quad 1A' % (sf(Vtot12, 2), sf(Vtot12 - Vt12, 3), sf(Vtot12 - Vt12, 3), sf(n12, 3), int(n12)),
       r'Usable volume $=%s-0.030=%s$ m$^3$ (0.030 m$^3$ stays in the cylinder) \quad 1M\\$\dfrac{%s}{0.36}=%s$, i.e.\ %d dinghies \quad 1A' % (sf(Vtot12, 2), sf(Vtot12 - Vt12, 3), sf(Vtot12 - Vt12, 3), sf(n12, 3), int(n12)), '1M+1A'),
     P(1, 2, r'為何氣瓶內的空氣不能全部用來充氣？', r'Why can’t all the air in the cylinder be used for inflating?',
       r'當瓶內壓強降至 $1.2\times10^{5}$ Pa（與艇內相同）時，空氣便不再流出 \quad 1', r'When the cylinder pressure falls to $1.2\times10^{5}$ Pa (equal to that in the dinghy), air stops flowing out \quad 1', '1')]))

# BS13 中：兩條等溫線
k13a, k13b = 480.0, 300.0
def _bs13(X, Y):
    b = curve(X, Y, lambda v: k13a / v, k13a / 380, 8.0, 80) + curve(X, Y, lambda v: k13b / v, k13b / 380, 8.0, 80)
    b += r'\node[above right,inner sep=2pt] at (%.3f,%.3f) {$T_1$};' % (X(8.0), Y(k13a / 8))
    b += r'\node[below right,inner sep=2pt] at (%.3f,%.3f) {$T_2$};' % (X(8.0), Y(k13b / 8))
    b += r'\draw[dashed] (%.3f,0) -- (%.3f,%.3f);' % (X(4.0), X(4.0), Y(k13a / 4))
    return b
Q.append(sq(2,
    r'圖中兩條曲線顯示同一定質量的氣體在溫度 $T_1$ 及 $T_2$ 下，壓強 $p$ 隨體積 $V$ 的變化。',
    r'The two curves show how the pressure $p$ varies with the volume $V$ for the same fixed mass of gas at temperatures $T_1$ and $T_2$.',
    [P(2, 2, r'由圖讀出 $V=4.0$ L 時兩條曲線的壓強，並由此判斷哪一個溫度較高。', r'Read from the graph the pressures on the two curves at $V=4.0$ L, and hence decide which temperature is higher.',
       r'$T_1$：120 kPa；$T_2$：75 kPa \quad 1\\同一體積下 $T_1$ 的壓強較大，所以 $T_1$ 較高 \quad 1',
       r'$T_1$: 120 kPa; $T_2$: 75 kPa \quad 1\\At the same volume the pressure at $T_1$ is higher, so $T_1$ is higher \quad 1', '1+1'),
     P(2, 2, r'在 $T_2$ 的曲線上，求壓強是 200 kPa 時的體積。', r'On the curve for $T_2$, find the volume when the pressure is 200 kPa.',
       r'$pV=75\times4.0=300$ kPa L \quad 1M\\$V=\dfrac{300}{200}=1.5$ L \quad 1A', r'$pV=75\times4.0=300$ kPa L \quad 1M\\$V=\dfrac{300}{200}=1.5$ L \quad 1A', '1M+1A'),
     P(1, 2, r'若 $T_2=300$ K，利用 $V=4.0$ L 的讀數求 $T_1$。（提示：同一體積下 $p\propto T$）', r'If $T_2=300$ K, use the readings at $V=4.0$ L to find $T_1$. (Hint: at the same volume, $p\propto T$.)',
       r'$T_1=300\times\dfrac{120}{75}=480$ K \quad 1A', r'$T_1=300\times\dfrac{120}{75}=480$ K \quad 1A', '1A')],
    fig=graph((0, 8, 0.5), (0, 400, 25), r'$V$ / L', r'$p$ / kPa', _bs13, s=0.4, xt=2, yt=4)))

# BS14 中：描述實驗步驟
Q.append(sq(2,
    r'你獲提供一支注射器、一個壓強感應器連數據記錄器及一條短膠管，要驗證定溫下一定質量空氣的壓強 $p$ 與體積 $V$ 成反比。',
    r'You are given a syringe, a pressure sensor connected to a data logger, and a short piece of rubber tubing. You are to verify that the pressure $p$ of a fixed mass of air at constant temperature is inversely proportional to its volume $V$.',
    [P(3, 5, r'描述實驗步驟。', r'Describe the experimental procedure.',
       r'把柱塞拉至某刻度（例如 50 cm$^3$），用短膠管把注射器出口接到壓強感應器 \quad 1\\慢慢推入柱塞至不同體積，每次等候一會，記錄 $V$ 及 $p$ \quad 1\\重複取得最少五組數據 \quad 1',
       r'Set the plunger at a reading (e.g.\ 50 cm$^3$) and connect the nozzle to the pressure sensor with the short tubing \quad 1\\Push the plunger slowly to different volumes, wait a while each time, and record $V$ and $p$ \quad 1\\Repeat to obtain at least five sets of data \quad 1', '1+1+1'),
     P(2, 3, r'你會如何處理數據以得出結論？', r'How would you process the data to reach a conclusion?',
       r'把 $p$ 對 $\dfrac{1}{V}$ 作圖 \quad 1\\若得穿過原點的直線，則 $p\propto\dfrac{1}{V}$ \quad 1',
       r'Plot $p$ against $\dfrac{1}{V}$ \quad 1\\If a straight line through the origin is obtained, $p\propto\dfrac{1}{V}$ \quad 1', '1+1'),
     P(1, 2, r'寫出一項確保空氣質量不變的預防措施。', r'State one precaution to make sure the mass of air stays constant.',
       r'確保所有接駁處密封、不漏氣（例如在柱塞塗上少量凡士林）\quad 1', r'Make sure all joints are airtight with no leakage (e.g.\ apply a little petroleum jelly to the plunger) \quad 1', '1')],
    fig_zh=syringe_fig('zh'), fig_en=syringe_fig('en')))

# BS15 中：潛水鐘
H15, p0_15, p1_15 = 2.0, 1.0e5, 1.6e5
h15 = H15 * p0_15 / p1_15
Q.append(sq(2,
    r'圖中一個高 2.0 m、截面均勻、底部開口的潛水鐘，在海面時內部充滿壓強 $1.0\times10^{5}$ Pa 的空氣。潛水鐘被慢慢放入海中，到某深度時，鐘內空氣的壓強是 $1.6\times10^{5}$ Pa，海水進入鐘內，水深為 $h$。假設溫度不變。',
    r'The figure shows a diving bell of height 2.0 m with a uniform cross-section and an open bottom. At the sea surface it is full of air at $1.0\times10^{5}$ Pa. The bell is lowered slowly into the sea. At a certain depth the pressure of the air in the bell is $1.6\times10^{5}$ Pa and sea water has entered to a depth $h$ inside the bell. Assume the temperature is constant.',
    [P(2, 3, r'求鐘內空氣柱的高度及 $h$。', r'Find the height of the air column in the bell and $h$.',
       r'空氣柱高度 $=\dfrac{(1.0\times10^{5})(2.0)}{1.6\times10^{5}}=%s$ m \quad 1M+1A\\$h=2.0-%s=%s$ m \quad（併入 1A）' % (sf(h15, 3), sf(h15, 3), sf(H15 - h15, 2)),
       r'Air column height $=\dfrac{(1.0\times10^{5})(2.0)}{1.6\times10^{5}}=%s$ m \quad 1M+1A\\$h=2.0-%s=%s$ m \quad (included in 1A)' % (sf(h15, 3), sf(h15, 3), sf(H15 - h15, 2)), '1M+1A'),
     P(2, 3, r'為了把海水全部推出鐘外，要從海面經喉管泵入空氣。泵入的空氣在海面（$1.0\times10^{5}$ Pa）時佔多少體積？鐘的截面積是 1.5 m$^2$，並假設鐘內空氣的壓強保持 $1.6\times10^{5}$ Pa。', r'To push all the water out of the bell, air is pumped in from the surface through a hose. What volume does this added air occupy at the surface ($1.0\times10^{5}$ Pa)? The cross-sectional area of the bell is 1.5 m$^2$; assume the pressure of the air in the bell stays at $1.6\times10^{5}$ Pa.',
       r'需加入的空氣在 $1.6\times10^{5}$ Pa 下的體積 $=%s\times1.5=%s$ m$^3$ \quad 1M\\在海面的體積 $=%s\times1.6=%s$ m$^3$ \quad 1A' % (sf(H15 - h15, 2), sf((H15 - h15) * 1.5, 4), sf((H15 - h15) * 1.5, 4), sf((H15 - h15) * 1.5 * 1.6, 2)),
       r'Volume of added air at $1.6\times10^{5}$ Pa $=%s\times1.5=%s$ m$^3$ \quad 1M\\Volume at the surface $=%s\times1.6=%s$ m$^3$ \quad 1A' % (sf(H15 - h15, 2), sf((H15 - h15) * 1.5, 4), sf((H15 - h15) * 1.5, 4), sf((H15 - h15) * 1.5 * 1.6, 2)), '1M+1A')],
    fig_zh=bell_fig('zh', '2.0 m', '$h$'), fig_en=bell_fig('en', '2.0 m', '$h$')))

# BS16 難：抽氣機多次
Vf16, Vp16 = 2.0, 0.50
r16 = Vf16 / (Vf16 + Vp16)
p1_16 = 100 * r16
p3_16 = 100 * r16 ** 3
n16 = next(n for n in range(1, 50) if 100 * r16 ** n < 30)
Q.append(sq(3,
    r'一個容積 2.0 L 的燒瓶內空氣的壓強是 100 kPa。用一部抽氣泵抽氣：每次抽氣，泵的 0.50 L 空筒先與燒瓶相通，然後把筒內空氣排出。假設溫度不變。',
    r'A flask of volume 2.0 L contains air at 100 kPa. A vacuum pump is used: in each stroke, the empty 0.50 L barrel of the pump is first connected to the flask, and then the air in the barrel is expelled. Assume the temperature is constant.',
    [P(2, 2, r'求抽氣一次後燒瓶內空氣的壓強。', r'Find the pressure of the air in the flask after one stroke.',
       r'$p_1=\dfrac{100\times2.0}{2.0+0.50}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p1_16, 2), r'$p_1=\dfrac{100\times2.0}{2.0+0.50}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p1_16, 2), '1M+1A'),
     P(2, 2, r'求抽氣三次後燒瓶內空氣的壓強。', r'Find the pressure after three strokes.',
       r'每次壓強乘以 $0.80$：$p_3=100\times0.80^3$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p3_16, 3), r'Each stroke multiplies the pressure by $0.80$: $p_3=100\times0.80^3$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p3_16, 3), '1M+1A'),
     P(2, 3, r'最少要抽氣多少次，瓶內壓強才會低於 30 kPa？', r'What is the least number of strokes needed for the pressure in the flask to fall below 30 kPa?',
       r'$100\times0.80^{%d}=%s$ kPa，$100\times0.80^{%d}=%s$ kPa \quad 1M\\最少 %d 次 \quad 1A' % (n16 - 1, sf(100 * r16 ** (n16 - 1), 3), n16, sf(100 * r16 ** n16, 3), n16),
       r'$100\times0.80^{%d}=%s$ kPa, $100\times0.80^{%d}=%s$ kPa \quad 1M\\At least %d strokes \quad 1A' % (n16 - 1, sf(100 * r16 ** (n16 - 1), 3), n16, sf(100 * r16 ** n16, 3), n16), '1M+1A')]))

# BS17 易：注射器 + 壓強計 + 推力
p17 = 100 * 40 / 25
F17 = (p17 - 100) * 1e3 * 3.0e-4
Q.append(sq(1,
    r'圖中注射器的出口接上一個壓強計。最初注射器的讀數是 40 cm$^3$，空氣的壓強是 100 kPa（等於大氣壓強）。柱塞被慢慢推入，直至讀數是 25 cm$^3$。假設溫度不變，並略去連接管內的空氣及摩擦。',
    r'In the figure, the nozzle of a syringe is connected to a pressure gauge. Initially the syringe reads 40 cm$^3$ and the air is at 100 kPa (equal to the atmospheric pressure). The plunger is pushed in slowly until the reading is 25 cm$^3$. Assume the temperature is constant, and neglect the air in the connecting tube and friction.',
    [P(2, 2, r'求最終空氣的壓強。', r'Find the final pressure of the air.',
       r'$p_2=\dfrac{100\times40}{25}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p17, 3), r'$p_2=\dfrac{100\times40}{25}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p17, 3), '1M+1A'),
     P(2, 2, r'柱塞的截面積是 3.0 cm$^2$。要使柱塞停在 25 cm$^3$ 處，須施加多大的推力？', r'The cross-sectional area of the plunger is 3.0 cm$^2$. What pushing force is needed to hold the plunger at 25 cm$^3$?',
       r'$F=(%s-100)\times10^{3}\times3.0\times10^{-4}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(p17, 3), sf(F17, 2)), r'$F=(%s-100)\times10^{3}\times3.0\times10^{-4}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(p17, 3), sf(F17, 2)), '1M+1A'),
     P(1, 2, r'若接駁處漏氣，量得的壓強會比 (a) 的答案大還是小？', r'If there is a leak at the joint, will the measured pressure be larger or smaller than the answer to (a)?',
       r'較小：部分空氣漏走，質量減少 \quad 1', r'Smaller: some air escapes, so the mass decreases \quad 1', '1')],
    fig_zh=syringe_fig('zh', vread=None, sensor=False), fig_en=syringe_fig('en', vread=None, sensor=False)))

# BS18 易：呼吸
p18 = 101.0 * 2.80 / 3.00
Q.append(sq(1,
    r'吸氣前，一個人肺內空氣的體積是 2.80 L，壓強是 101.0 kPa（等於大氣壓強）。橫膈膜下移，使肺的容積增至 3.00 L。',
    r'Before breathing in, the air in a person’s lungs has a volume of 2.80 L and a pressure of 101.0 kPa (equal to the atmospheric pressure). The diaphragm moves down and the lung volume increases to 3.00 L.',
    [P(2, 2, r'假設在空氣流入之前溫度不變，求肺內空氣的壓強。', r'Assuming the temperature is constant before any air flows in, find the pressure of the air in the lungs.',
       r'$p_2=\dfrac{101.0\times2.80}{3.00}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p18, 3), r'$p_2=\dfrac{101.0\times2.80}{3.00}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p18, 3), '1M+1A'),
     P(1, 2, r'解釋為何外面的空氣會流入肺部。', r'Explain why air from outside flows into the lungs.',
       r'肺內壓強低於大氣壓強，空氣由高壓處流向低壓處 \quad 1', r'The pressure in the lungs is lower than atmospheric pressure; air flows from high to low pressure \quad 1', '1'),
     P(1, 2, r'吸氣完成後，肺內壓強回復 101.0 kPa，體積是 3.00 L。用波義耳定律說明，原來的 2.80 L 空氣此時只佔肺容積的一部分。', r'After breathing in, the pressure in the lungs returns to 101.0 kPa with a volume of 3.00 L. Using Boyle’s law, explain why the original 2.80 L of air now occupies only part of the lung volume.',
       r'原有空氣回到 101.0 kPa 時體積又是 2.80 L，其餘 0.20 L 由流入的空氣佔據 \quad 1', r'When the original air returns to 101.0 kPa its volume is again 2.80 L; the other 0.20 L is filled by the air that flowed in \quad 1', '1')]))

# BS19 中：繪圖（方格）+ 表
V19 = [10.0, 12.5, 20.0, 25.0, 40.0]
k19 = 2000.0
p19 = [k19 / v for v in V19]
inv19 = [100 / v for v in V19]
Q.append(sq(2,
    r'一名學生在定溫下量度一定質量空氣的壓強 $p$ 及體積 $V$，結果如下表。',
    r'A student measures the pressure $p$ and volume $V$ of a fixed mass of air at constant temperature. The results are shown in the table.',
    [P(1, 1, r'計算每組數據的 $\dfrac{1}{V}$（以 $10^{-2}$ cm$^{-3}$ 為單位）。', r'Calculate $\dfrac{1}{V}$ (in $10^{-2}$ cm$^{-3}$) for each set of data.',
       r'%s \quad 1' % '、'.join(sf(x, 2) for x in inv19), r'%s \quad 1' % ', '.join(sf(x, 2) for x in inv19), '1'),
     P(3, 2, r'在下面的方格紙上，把 $p$ 對 $\dfrac{1}{V}$ 作圖。', r'On the graph paper below, plot $p$ against $\dfrac{1}{V}$.',
       r'五點全部正確 \quad 2（錯一點得 1 分）\\穿過原點的直線 \quad 1', r'All five points correct \quad 2 (one wrong: 1 mark)\\Straight line through the origin \quad 1', '2+1',
       fig=graph((0, 12, 1), (0, 240, 20), r'$\dfrac{1}{V}$ / $10^{-2}$ cm$^{-3}$', r'$p$ / kPa', '', s=0.42, xt=2, yt=2)),
     P(2, 2, r'由圖求空氣體積是 16 cm$^3$ 時的壓強。', r'Use the graph to find the pressure when the volume of the air is 16 cm$^3$.',
       r'$\dfrac{1}{16}=6.25\times10^{-2}$ cm$^{-3}$ \quad 1M\\$p=%s$ kPa（由圖讀出，容許 $\pm3$）\quad 1A' % sf(k19 / 16, 3), r'$\dfrac{1}{16}=6.25\times10^{-2}$ cm$^{-3}$ \quad 1M\\$p=%s$ kPa (read from graph, accept $\pm3$) \quad 1A' % sf(k19 / 16, 3), '1M+1A')],
    fig=table([(r'$V$ / cm$^3$', ['%g' % v for v in V19]), (r'$p$ / kPa', ['%g' % v for v in p19])], hw=1.8, cw=1.1)))

# BS20 難：兩支注射器相連
pA, VA, pB, VB = 100.0, 60.0, 150.0, 40.0
k20 = pA * VA + pB * VB
p20a = k20 / 80
p20b = k20 / 100
Q.append(sq(3,
    r'注射器 A 內有 60 cm$^3$、壓強 100 kPa 的空氣；注射器 B 內有 40 cm$^3$、壓強 150 kPa 的空氣。兩支注射器以一條附有活栓的短管相連（管內體積可略去），活栓最初是關上的。假設溫度不變。',
    r'Syringe A contains 60 cm$^3$ of air at 100 kPa; syringe B contains 40 cm$^3$ of air at 150 kPa. The two syringes are connected by a short tube with a tap (the volume of the tube is negligible); the tap is closed at first. Assume the temperature is constant.',
    [P(2, 2, r'把活栓打開，兩支柱塞都不動。求最終的壓強。', r'The tap is opened and neither plunger moves. Find the final pressure.',
       r'$p(60+40)=100(60)+150(40)$ \quad 1M\\$p=%s$ kPa \quad 1A' % sf(p20b, 3), r'$p(60+40)=100(60)+150(40)$ \quad 1M\\$p=%s$ kPa \quad 1A' % sf(p20b, 3), '1M+1A'),
     P(2, 2, r'然後把柱塞推入，使總體積變為 80 cm$^3$。求此時的壓強。', r'The plungers are then pushed in until the total volume is 80 cm$^3$. Find the pressure now.',
       r'$p=\dfrac{%s\times100}{80}$ \quad 1M\\$=%s$ kPa \quad 1A' % (sf(p20b, 3), sf(p20a, 3)), r'$p=\dfrac{%s\times100}{80}$ \quad 1M\\$=%s$ kPa \quad 1A' % (sf(p20b, 3), sf(p20a, 3)), '1M+1A'),
     P(1, 2, r'一名學生說：「最終壓強是兩個原來壓強的平均值 125 kPa。」指出他的錯誤。', r'A student says, "The final pressure in (a) is the average of the two original pressures, 125 kPa." Point out his mistake.',
       r'兩支注射器內空氣的體積不同，不能簡單平均；應按 $p_1V_1+p_2V_2=p(V_1+V_2)$ 計算 \quad 1', r'The volumes of air are different, so the pressures cannot simply be averaged; use $p_1V_1+p_2V_2=p(V_1+V_2)$ \quad 1', '1')]))

# =====================================================================
# 課題 boyle：S 13
# =====================================================================
Q.append(s(1, 2, 2,
    r'一定質量的氣體在 120 kPa 時體積是 50 cm$^3$。在定溫下，氣體膨脹至 75 cm$^3$。求氣體最終的壓強。',
    r'A fixed mass of gas has a volume of 50 cm$^3$ at 120 kPa. At constant temperature it expands to 75 cm$^3$. Find the final pressure of the gas.',
    r'$p_2=\dfrac{120\times50}{75}$ \quad 1M\\$=80$ kPa \quad 1A', r'$p_2=\dfrac{120\times50}{75}$ \quad 1M\\$=80$ kPa \quad 1A'))

Q.append(s(1, 2, 2,
    r'一個氣缸內的空氣在 $1.0\times10^{5}$ Pa 時體積是 2.0 L。活塞在定溫下把空氣壓縮至 0.50 L。求空氣最終的壓強。',
    r'The air in a cylinder has a volume of 2.0 L at $1.0\times10^{5}$ Pa. A piston compresses the air at constant temperature to 0.50 L. Find the final pressure of the air.',
    r'$p_2=\dfrac{(1.0\times10^{5})(2.0)}{0.50}$ \quad 1M\\$=4.0\times10^{5}$ Pa \quad 1A', r'$p_2=\dfrac{(1.0\times10^{5})(2.0)}{0.50}$ \quad 1M\\$=4.0\times10^{5}$ Pa \quad 1A'))

Q.append(s(1, 2, 2,
    r'均勻玻璃管內的一段空氣柱在 100 kPa 時長 24 cm。壓強在定溫下增至 120 kPa，求空氣柱的新長度。',
    r'An air column in a uniform glass tube is 24 cm long at 100 kPa. The pressure is increased to 120 kPa at constant temperature. Find the new length of the air column.',
    r'$V\propto l$：$l_2=\dfrac{100\times24}{120}$ \quad 1M\\$=20$ cm \quad 1A', r'$V\propto l$: $l_2=\dfrac{100\times24}{120}$ \quad 1M\\$=20$ cm \quad 1A'))

Q.append(s(1, 2, 2,
    r'一個氣泡由池底升至水面，體積變為原來的 3 倍。水面的壓強是 101 kPa，假設水溫各處相同，求池底的壓強。',
    r'A bubble rises from the bottom of a pool to the surface, and its volume becomes 3 times the original. The pressure at the surface is 101 kPa. Assuming the water temperature is the same everywhere, find the pressure at the bottom of the pool.',
    r'$p_1V=101(3V)$ \quad 1M\\$p_1=303$ kPa \quad 1A', r'$p_1V=101(3V)$ \quad 1M\\$p_1=303$ kPa \quad 1A'))

Q.append(s(2, 2, 2,
    r'一定質量的氣體在定溫下被壓縮，體積減少了 40\%。求氣體壓強增加的百分率。',
    r'A fixed mass of gas is compressed at constant temperature so that its volume decreases by 40\%. Find the percentage increase in the pressure of the gas.',
    r'$p_2=\dfrac{p_1}{0.60}=%sp_1$ \quad 1M\\增加 %s\%% \quad 1A' % (sf(1 / 0.6, 3), sf((1 / 0.6 - 1) * 100, 3)),
    r'$p_2=\dfrac{p_1}{0.60}=%sp_1$ \quad 1M\\An increase of %s\%% \quad 1A' % (sf(1 / 0.6, 3), sf((1 / 0.6 - 1) * 100, 3))))

p6s = 2.0e5 * 300 / 500
Q.append(s(2, 2, 2,
    r'一定質量的空氣在 $2.0\times10^{5}$ Pa 時體積是 300 cm$^3$。在定溫下，空氣膨脹至 0.50 L。求空氣最終的壓強（以 Pa 表示）。',
    r'A fixed mass of air has a volume of 300 cm$^3$ at $2.0\times10^{5}$ Pa. At constant temperature it expands to 0.50 L. Find the final pressure of the air in Pa.',
    r'0.50 L $=500$ cm$^3$，$p_2=\dfrac{(2.0\times10^{5})(300)}{500}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p6s, 2),
    r'0.50 L $=500$ cm$^3$, $p_2=\dfrac{(2.0\times10^{5})(300)}{500}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p6s, 2)))

k7s = 4.0 * 150
def _s7(X, Y):
    b = curve(X, Y, lambda v: k7s / v, 1.5, 8.0, 80)
    b += dot(X, Y, 4.0, 150) + r'\draw[dashed] (%.3f,0) -- (%.3f,%.3f) -- (0,%.3f);' % (X(4.0), X(4.0), Y(150), Y(150))
    return b
Q.append(s(2, 2, 2,
    r'圖中曲線顯示一定質量的氣體在定溫下壓強 $p$ 隨體積 $V$ 的變化。求氣體壓強是 250 kPa 時的體積。',
    r'The curve shows how the pressure $p$ of a fixed mass of gas varies with its volume $V$ at constant temperature. Find the volume of the gas when its pressure is 250 kPa.',
    r'由圖 $pV=150\times4.0=600$ kPa L \quad 1M\\$V=\dfrac{600}{250}=%s$ L \quad 1A' % sf(k7s / 250, 2),
    r'From the graph $pV=150\times4.0=600$ kPa L \quad 1M\\$V=\dfrac{600}{250}=%s$ L \quad 1A' % sf(k7s / 250, 2),
    fig=graph((0, 8, 0.5), (0, 400, 25), r'$V$ / L', r'$p$ / kPa', _s7, s=0.4, xt=2, yt=4)))

p8s = 100 * 40 / 32
F8s = (p8s - 100) * 1e3 * 2.5e-4
Q.append(s(2, 3, 3,
    r'一支出口封住的注射器內有 40 cm$^3$、壓強 100 kPa 的空氣，柱塞的截面積是 2.5 cm$^2$，大氣壓強是 100 kPa。柱塞被慢慢推入至 32 cm$^3$。假設溫度不變並略去摩擦，求 (a) 空氣的壓強；(b) 要使柱塞停在該處所需的推力。',
    r'A syringe with a sealed nozzle contains 40 cm$^3$ of air at 100 kPa. The plunger has a cross-sectional area of 2.5 cm$^2$ and the atmospheric pressure is 100 kPa. The plunger is pushed in slowly to 32 cm$^3$. Assuming constant temperature and no friction, find (a) the pressure of the air; (b) the pushing force needed to hold the plunger there.',
    r'(a) $p=\dfrac{100\times40}{32}=%s$ kPa \quad 1A\\(b) $F=(%s-100)\times10^{3}\times2.5\times10^{-4}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(p8s, 3), sf(p8s, 3), sf(F8s, 3)),
    r'(a) $p=\dfrac{100\times40}{32}=%s$ kPa \quad 1A\\(b) $F=(%s-100)\times10^{3}\times2.5\times10^{-4}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(p8s, 3), sf(p8s, 3), sf(F8s, 3))))

Q.append(s(2, 2, 2,
    r'一個容積 4.0 L 的容器載有壓強 250 kPa 的氣體，經活栓連接一個容積 6.0 L 的真空容器。把活栓打開，溫度不變，求最終的壓強。',
    r'A container of volume 4.0 L holds gas at 250 kPa. It is connected through a tap to an evacuated container of volume 6.0 L. The tap is opened at constant temperature. Find the final pressure.',
    r'$p=\dfrac{250\times4.0}{4.0+6.0}$ \quad 1M\\$=100$ kPa \quad 1A', r'$p=\dfrac{250\times4.0}{4.0+6.0}$ \quad 1M\\$=100$ kPa \quad 1A'))

n10 = 1.5 * (300 - 100) / (100 * 0.30)
Q.append(s(2, 3, 3,
    r'一個容積 1.5 L（不變）的輪胎內空氣的壓強是 100 kPa。打氣筒每次把 0.30 L、壓強 100 kPa 的空氣全部推入輪胎。假設溫度不變，最少要泵氣多少次，胎內壓強才達到 300 kPa？',
    r'A tyre of fixed volume 1.5 L contains air at 100 kPa. Each stroke of a pump pushes 0.30 L of air at 100 kPa completely into the tyre. Assuming the temperature is constant, what is the least number of strokes needed for the tyre pressure to reach 300 kPa?',
    r'所需空氣在 100 kPa 下的體積：$\dfrac{300\times1.5}{100}-1.5=3.0$ L \quad 1M\\次數 $=\dfrac{3.0}{0.30}$ \quad 1M\\$=%d$ 次 \quad 1A' % round(n10),
    r'Volume of air needed at 100 kPa: $\dfrac{300\times1.5}{100}-1.5=3.0$ L \quad 1M\\Number of strokes $=\dfrac{3.0}{0.30}$ \quad 1M\\$=%d$ \quad 1A' % round(n10)))

p11 = 22.5 / 0.25
Q.append(s(3, 3, 3,
    r'一定質量的氣體在定溫下被壓縮，體積減少了 $\dfrac{1}{4}$，壓強因而增加了 30 kPa。求氣體原來的壓強。',
    r'A fixed mass of gas is compressed at constant temperature so that its volume decreases by $\dfrac{1}{4}$, and its pressure increases by 30 kPa as a result. Find the original pressure of the gas.',
    r'$pV=(p+30)\left(\dfrac{3}{4}V\right)$ \quad 1M\\$\dfrac{1}{4}p=22.5$ \quad 1M\\$p=%s$ kPa \quad 1A' % sf(p11, 2),
    r'$pV=(p+30)\left(\dfrac{3}{4}V\right)$ \quad 1M\\$\dfrac{1}{4}p=22.5$ \quad 1M\\$p=%s$ kPa \quad 1A' % sf(p11, 2)))

p12s = (400 * 1.5 + 80 * 2.5) / 4.0
Q.append(s(3, 3, 3,
    r'容器 P（容積 1.5 L）載有壓強 400 kPa 的空氣，容器 Q（容積 2.5 L）載有壓強 80 kPa 的空氣，兩者以活栓連接。把活栓打開，溫度不變，求最終的壓強。',
    r'Container P (volume 1.5 L) holds air at 400 kPa and container Q (volume 2.5 L) holds air at 80 kPa. They are connected by a tap. The tap is opened at constant temperature. Find the final pressure.',
    r'$p(1.5+2.5)=400(1.5)+80(2.5)$ \quad 1M\\$=600+200$ \quad 1M\\$p=%s$ kPa \quad 1A' % sf(p12s, 3),
    r'$p(1.5+2.5)=400(1.5)+80(2.5)$ \quad 1M\\$=600+200$ \quad 1M\\$p=%s$ kPa \quad 1A' % sf(p12s, 3)))

p13 = 100 * (3.0 / 4.0) ** 3
Q.append(s(3, 3, 3,
    r'一個容積 3.0 L 的密封容器內空氣的壓強是 100 kPa。一部抽氣泵每次先讓容器內的空氣膨脹進入一個 1.0 L 的空筒，然後把筒內空氣排出。假設溫度不變，求抽氣 3 次後容器內空氣的壓強。',
    r'A sealed container of volume 3.0 L holds air at 100 kPa. In each stroke, a vacuum pump lets the air in the container expand into an empty 1.0 L barrel, and then expels the air in the barrel. Assuming the temperature is constant, find the pressure in the container after 3 strokes.',
    r'每次 $p\to p\times\dfrac{3.0}{4.0}$ \quad 1M\\$p=100\times0.75^3$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p13, 3),
    r'Each stroke $p\to p\times\dfrac{3.0}{4.0}$ \quad 1M\\$p=100\times0.75^3$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p13, 3)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    from collections import Counter
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    want = {('kelvin', 'MC'): 17, ('kelvin', 'SQ'): 10, ('kelvin', 'S'): 7,
            ('boyle', 'MC'): 33, ('boyle', 'SQ'): 20, ('boyle', 'S'): 13}
    assert dict(cnt) == want, cnt
    dd = Counter(q['diff'] for q in Q)
    assert 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    return cnt, dd, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_selfcheck()
