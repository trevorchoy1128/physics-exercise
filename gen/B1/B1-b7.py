# B1 新題（批次 B1-b7）：量度速度的方法、量度與誤差、速率與速度（綜合題及難題：實驗設計、數據表分析、逆向推算）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'timer': {'zh': '量度速度的方法', 'en': 'Measuring speed'},
          'meas': {'zh': '量度、有效數字與誤差', 'en': 'Measurement, significant figures and errors'},
          'speed': {'zh': '速率與速度', 'en': 'Speed and velocity'}}
T = 'timer'


def sf(x, n=3):
    """x 取 n 位有效數字（四捨五入，保留尾 0）。"""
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


def dp(x, k=1):
    v = Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP)
    return '%.*f' % (k, v)


def g(x):
    s_ = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s_ in ('-0', '') else s_


MS = r'm s$^{-1}$'
CMS = r'cm s$^{-1}$'
KH = r'km h$^{-1}$'
PC = r'\%'

PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'

LAB = {
    'zh': {'tape': '紙帶', 'move': '紙帶移動方向', 'gate': '光閘', 'timer': '計時器', 'card': '卡紙',
           'ticker': '打點計時器', 'trolley': '小車', 'runway': '跑道', 'logger': '數據記錄器', 'sensor': '運動感應器',
           'len': '長度 / cm', 'strip': '紙帶段', 'motion': '運動方向', 'X': '光閘 X', 'Y': '光閘 Y', 'ac': '低壓交流電源'},
    'en': {'tape': 'ticker tape', 'move': 'direction of motion of tape', 'gate': 'light gate', 'timer': 'timer', 'card': 'card',
           'ticker': 'ticker-tape timer', 'trolley': 'trolley', 'runway': 'runway', 'logger': 'data-logger', 'sensor': 'motion sensor',
           'len': 'length / cm', 'strip': 'strip', 'motion': 'direction of motion', 'X': 'light gate X', 'Y': 'light gate Y', 'ac': 'low-voltage a.c. supply'},
}

def arrow_mid(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, AR, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.7mm]}-{Stealth[length=1.7mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,%.2f) (%.3f,%.3f) -- ++(0,%.2f);' % (x1, y - 0.15, 0.3, x2, y - 0.15, 0.3))


def ruler(lo, hi, s, y, minor=0.1, mid=0.5, major=1.0, labstep=None, x0=0.0, fmt=None):
    """水平直尺：上邊在 y；lo..hi 以 cm 計；s：每 cm 的長度。刻度由上邊向下。"""
    b = r'\draw[fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0 + lo * s - max(0.3 * major * s, 0.3), y, x0 + hi * s + 0.72, y - 0.7)
    b += r'\node[font=\scriptsize,anchor=west,inner sep=1pt] at (%.3f,%.3f) {cm};' % (x0 + hi * s + 0.22, y - 0.5)
    n = int(round((hi - lo) / minor))
    labstep = labstep or major
    for i in range(n + 1):
        v = lo + i * minor
        x = x0 + v * s
        if abs(v / major - round(v / major)) < 1e-6:
            L = 0.3
        elif abs(v / mid - round(v / mid)) < 1e-6:
            L = 0.21
        else:
            L = 0.12
        b += r'\draw[line width=0.35pt] (%.3f,%.3f) -- ++(0,%.2f);' % (x, y, -L)
        if abs(v / labstep - round(v / labstep)) < 1e-6:
            b += r'\node[font=\scriptsize,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x, y - 0.5, (fmt or g)(v))
    return b


def tape(L, xs, s=1.0, labels=None, dims=(), rul=None, move=None, x0=0.0):
    """紙帶：xs 為各點位置（cm）。labels={i: 文字}；dims=[(i, j, 文字, 層)]；rul=(lo, hi) 在紙帶下畫直尺；
    move='r' 或 'l' 在紙帶上方畫紙帶移動方向。"""
    t = LAB[L]
    a, bnd = min(xs) - 0.8, max(xs) + 0.8
    if rul:
        a, bnd = min(a, rul[0] - 0.5), max(bnd, rul[1] + 0.5)
    X = lambda v: x0 + v * s
    b = PIC + r'\fill[gray!8] (%.3f,0) rectangle (%.3f,0.7); \draw (%.3f,0) -- (%.3f,0) (%.3f,0.7) -- (%.3f,0.7);' % (X(a), X(bnd), X(a), X(bnd), X(a), X(bnd))
    b += r'\draw[gray] (%.3f,0) -- (%.3f,0.7) (%.3f,0) -- (%.3f,0.7);' % (X(a), X(a), X(bnd), X(bnd))
    for v in xs:
        b += r'\fill (%.3f,0.35) circle (1.5pt);' % X(v)
    for i, lab in (labels or {}).items():
        b += r'\node[above,inner sep=2pt] at (%.3f,0.7) {%s};' % (X(xs[i]), lab)
    ybase = -0.15
    if rul:
        b += ruler(rul[0], rul[1], s, -0.05, x0=x0)
        ybase = -0.95
    for d in dims:
        i, j, lab = d[0], d[1], d[2]
        lev = d[3] if len(d) > 3 else 0
        y = ybase - 0.35 - 0.75 * lev
        b += r'\draw[gray,densely dotted] (%.3f,0.35) -- (%.3f,%.3f) (%.3f,0.35) -- (%.3f,%.3f);' % (X(xs[i]), X(xs[i]), y - 0.05, X(xs[j]), X(xs[j]), y - 0.05)
        b += r'\draw[{Stealth[length=1.7mm]}-{Stealth[length=1.7mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below,inner sep=2pt,fill=white] {%s};' % (X(xs[i]), y, X(xs[j]), y, lab)
    if move:
        ym = 1.45 if labels else 1.15
        xm = (X(a) + X(bnd)) / 2
        if move == 'r':
            b += arrow_mid(xm - 0.9, ym, xm + 0.9, ym, 'semithick')
        else:
            b += arrow_mid(xm + 0.9, ym, xm - 0.9, ym, 'semithick')
        b += r'\node[right,inner sep=4pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (xm + 0.9, ym, t['move'])
    return b + END


def strobe(L, xs, lo, hi, s=0.1, labels=None, step=10, minor=1, r=0.2, arrow=True):
    """頻閃照片：直尺（cm）上的球影像。xs：球心位置（cm）。"""
    t = LAB[L]
    b = PIC + r'\fill[black!85] (%.3f,-0.95) rectangle (%.3f,1.35);' % ((lo - 3) * s - 0.3, hi * s + 0.9)
    b += ruler(lo, hi, s, 0.0, minor=minor, mid=step / 2, major=step, labstep=step)
    for i, v in enumerate(xs):
        b += r'\draw[white,line width=0.3pt] (%.3f,0.0) -- (%.3f,%.3f);' % (v * s, v * s, 0.55 - r)
        b += r'\fill[white] (%.3f,0.55) circle (%.3f); \draw[gray!70,line width=0.6pt] (%.3f,0.55) circle (%.3f);' % (v * s, r, v * s, r * 0.55)
        if labels and i in labels:
            b += r'\node[white,above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (v * s, 0.55 + r, labels[i])
    if arrow:
        b += arrow_mid((lo + hi) / 2 * s - 0.9, 1.75, (lo + hi) / 2 * s + 0.9, 1.75, 'semithick')
        b += r'\node[right,inner sep=4pt,font=\footnotesize] at (%.3f,1.75) {%s};' % ((lo + hi) / 2 * s + 0.9, t['motion'])
    return b + END


def trolley(x, w=1.8, card=True, ch=0.9):
    b = r'\draw[thick,fill=white] (%.3f,0.3) rectangle (%.3f,0.8);' % (x, x + w)
    b += r'\draw[fill=white] (%.3f,0.15) circle (0.15) (%.3f,0.15) circle (0.15);' % (x + 0.35, x + w - 0.35)
    if card:
        b += r'\draw[fill=gray!35] (%.3f,0.8) rectangle (%.3f,%.3f);' % (x + w / 2 - 0.4, x + w / 2 + 0.4, 0.8 + ch)
    return b


def gatebox(gx, disp=None, lab=None, tx=None, boxlab=None):
    b = r'\draw[very thick] (%.3f,1.05) -- (%.3f,2.3) -- (%.3f,2.3) -- (%.3f,1.05);' % (gx - 0.3, gx - 0.3, gx + 0.3, gx + 0.3)
    b += r'\draw[densely dashed,red!70!black] (%.3f,1.35) -- (%.3f,1.35);' % (gx - 0.3, gx + 0.3)
    if lab:
        b += r'\node[above,inner sep=2pt] at (%.3f,2.3) {%s};' % (gx, lab)
    if disp is not None:
        tx = tx if tx is not None else gx + 1.4
        b += r'\draw (%.3f,2.0) -- (%.3f,2.0) -- (%.3f,2.3);' % (gx + 0.3, tx + 0.3, tx + 0.3)
        b += r'\draw[thick,fill=white] (%.3f,2.3) rectangle (%.3f,3.1); \draw (%.3f,2.45) rectangle (%.3f,2.95);' % (tx, tx + 2.0, tx + 0.15, tx + 1.85)
        b += r'\node[font=\ttfamily] at (%.3f,2.7) {%s};' % (tx + 1.0, disp)
        if boxlab:
            b += r'\node[above,inner sep=2pt] at (%.3f,3.1) {%s};' % (tx + 1.0, boxlab)
    return b


def gatefig(L, card=None, disp=None, flag=None, gx=5.0):
    """光閘裝置（側視，不按比例）。card：卡紙長度文字；disp：計時器顯示；flag=(a, gap) 雙片卡（文字）。"""
    t = LAB[L]
    b = PIC + r'\draw[thick] (0,0) -- (8.2,0);'
    if flag:
        b += trolley(0.4, w=2.2, card=False)
        b += r'\draw[fill=gray!35] (0.75,0.8) rectangle (1.15,1.7) (1.85,0.8) rectangle (2.25,1.7);'
        b += r'\draw[thin] (1.15,0.8) -- (1.85,0.8);'
        b += dimh(0.75, 1.15, 2.0, flag[0], 'above') + dimh(1.15, 1.85, 2.0, flag[1], 'above')
        b += arrow_mid(2.8, 0.55, 3.8, 0.55, 'semithick')
    else:
        b += trolley(0.4)
        if card:
            b += dimh(0.9, 1.7, 2.0, card, 'above')
        b += arrow_mid(2.4, 0.55, 3.4, 0.55, 'semithick')
    b += r'\node[below,inner sep=3pt] at (1.3,0) {%s};' % t['trolley']
    b += gatebox(gx, disp, t['gate'], boxlab=t['timer'] if disp else None)
    return b + END


def gate2(L, dispX, dispY, dist=None, card=None):
    """兩個光閘，各接一部計時器。"""
    t = LAB[L]
    b = PIC + r'\draw[thick] (0,0) -- (10.6,0);'
    b += trolley(0.3)
    if card:
        b += dimh(0.8, 1.6, 2.0, card, 'above')
    b += arrow_mid(2.3, 0.55, 3.3, 0.55, 'semithick')
    b += r'\node[below,inner sep=3pt] at (1.2,0) {%s};' % t['trolley']
    for gx, dsp, nm, tx in ((4.8, dispX, 'X', 2.5), (8.6, dispY, 'Y', 6.3)):
        b += r'\draw[very thick] (%.3f,1.05) -- (%.3f,2.3) -- (%.3f,2.3) -- (%.3f,1.05);' % (gx - 0.3, gx - 0.3, gx + 0.3, gx + 0.3)
        b += r'\draw[densely dashed,red!70!black] (%.3f,1.35) -- (%.3f,1.35);' % (gx - 0.3, gx + 0.3)
        b += r'\node[right,inner sep=3pt] at (%.3f,1.4) {%s};' % (gx + 0.3, nm)
        if dsp is not None:
            b += r'\draw (%.3f,2.3) -- (%.3f,2.7);' % (gx, gx)
            b += r'\draw[thick,fill=white] (%.3f,2.7) rectangle (%.3f,3.5); \draw (%.3f,2.85) rectangle (%.3f,3.35);' % (gx - 1.0, gx + 1.0, gx - 0.85, gx + 0.85)
            b += r'\node[font=\ttfamily] at (%.3f,3.1) {%s};' % (gx, dsp)
    if dist:
        b += dimh(4.8, 8.6, -0.6, dist)
    return b + END


def tickerfig(L, dots=True):
    """打點計時器實驗裝置（側視）。"""
    t = LAB[L]
    b = PIC + r'\draw[thick] (0,0) -- (10,0);'
    b += r'\draw[thick,fill=white] (0.2,0) rectangle (1.9,1.0); \node[align=center,font=\footnotesize] at (1.05,1.45) {%s};' % t['ticker']
    b += r'\draw[fill=gray!8] (-0.6,0.62) rectangle (6.6,0.74);'
    if dots:
        for i in range(12):
            b += r'\fill (%.3f,0.68) circle (0.9pt);' % (2.3 + i * 0.36)
    b += trolley(6.6, card=False)
    b += r'\node[below,inner sep=3pt] at (7.5,0) {%s};' % t['trolley']
    b += r'\node[above,inner sep=3pt] at (4.3,0.74) {%s};' % t['tape']
    b += arrow_mid(8.6, 0.55, 9.6, 0.55, 'semithick')
    return b + END


def tapechart(L, hs, s=0.5, w=0.8, top=None):
    """紙帶圖：每段紙帶（5 個點間隔）並排貼上；hs 為各段長度（cm）。縱軸刻度每 1 cm。"""
    t = LAB[L]
    H = top or math.ceil(max(hs)) + 1
    b = PIC + r'\draw[%s] (0,0) -- (0,%.2f) node[above] {%s};' % (AR, H * s + 0.4, t['len'])
    b += r'\draw (0,0) -- (%.2f,0);' % (len(hs) * w + 0.5)
    for k in range(0, H + 1):
        b += r'\draw[gray!45] (0,%.3f) -- (%.3f,%.3f);' % (k * s, len(hs) * w + 0.3, k * s)
        b += r'\draw (0,%.3f) -- ++(-0.1,0) node[left,font=\scriptsize] {%d};' % (k * s, k)
    for i, h in enumerate(hs):
        x = 0.25 + i * w
        b += r'\draw[fill=gray!15] (%.3f,0) rectangle (%.3f,%.3f);' % (x, x + w, h * s)
        b += r'\node[below,font=\scriptsize] at (%.3f,0) {%d};' % (x + w / 2, i + 1)
    b += r'\node[below,inner sep=8pt,font=\footnotesize] at (%.3f,-0.1) {%s};' % ((len(hs) * w) / 2 + 0.25, t['strip'])
    return b + END


def mmruler(a, b, objs=(), u=1.3, worn=False, extra='', marbles=None, blocks=None):
    """有 mm 刻度的直尺（a 至 b cm）。objs: [(起, 止, 高)] 放在尺上方的物件（灰色長方形）。
    worn=True：尺的左端磨損，左端剛好在 a 處（鋸齒邊）。marbles=(起, 直徑, 數目)；blocks=[x...] 木塊內側位置。"""
    X = lambda c: (c - a) * u
    top = 1.0
    xl = X(a) if worn else X(a) - 0.3
    xr = X(b) + 0.8
    s = PIC
    if worn:
        zz = ' -- '.join('(%.3f,%.3f)' % (xl + (0.06 if i % 2 else 0.0), top - i * top / 8) for i in range(9))
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,0) -- %s;' % (xl, top, xr, top, xr, ' -- '.join(reversed(zz.split(' -- '))))
        s += r'\fill[gray!8] %s -- (%.3f,0) -- (%.3f,%.3f) -- cycle;' % (zz, xr, xr, top)
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,0) -- (%.3f,0);' % (xl, top, xr, top, xr, xl)
        s += r'\draw[thick] %s;' % zz
    else:
        s += r'\draw[thick,fill=gray!8] (%.3f,0) rectangle (%.3f,%.3f);' % (xl, xr, top)
    k0 = int(math.ceil(a * 10 - 1e-9))
    k1 = int(math.floor(b * 10 + 1e-9))
    for k in range(k0, k1 + 1):
        L = 0.42 if k % 10 == 0 else (0.28 if k % 5 == 0 else 0.17)
        s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- ++(0,%.3f);' % (X(k / 10), top, -L)
        if k % 10 == 0:
            s += r'\node[font=\footnotesize,inner sep=1pt] at (%.3f,%.3f) {%d};' % (X(k / 10), top - 0.62, k // 10)
    s += r'\node[font=\footnotesize,inner sep=1pt] at (%.3f,%.3f) {cm};' % (X(b) + 0.48, 0.38)
    for (p, q, h) in objs:
        s += r'\draw[thick,fill=gray!30] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (X(p), top, X(q), top + h)
    if blocks:
        bl, br = blocks
        bh = max(1.1, (marbles[1] * u / 2 + 0.35) if marbles else 1.1)
        s += r'\draw[thick,fill=gray!55] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (X(bl) - 0.6, top, X(bl), top + bh)
        s += r'\draw[thick,fill=gray!55] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (X(br), top, X(br) + 0.6, top + bh)
    if marbles:
        m0, dd, n = marbles
        for i in range(n):
            c = X(m0 + (i + 0.5) * dd)
            s += r'\draw[thick,fill=white] (%.3f,%.3f) circle (%.3f);' % (c, top + dd * u / 2, dd * u / 2 - 0.01)
    return s + extra + END


def balance(txt, obj=None):
    """電子秤，顯示 txt（例如 '45.8 g'）。obj：秤盤上物件的文字（None 表示空秤盤）。"""
    s = PIC + r'\draw[thick,fill=gray!10] (0,0) -- (4.0,0) -- (3.7,1.2) -- (0.3,1.2) -- cycle;'
    s += r'\draw[thick,fill=white] (1.0,0.25) rectangle (3.0,0.85); \node[font=\ttfamily] at (2.0,0.55) {%s};' % txt
    s += r'\draw[thick] (2.0,1.2) -- (2.0,1.4); \draw[thick,fill=gray!40] (0.8,1.4) rectangle (3.2,1.52);'
    if obj:
        s += r'\draw[thick,fill=gray!25] (1.1,1.52) rectangle (2.9,2.4); \node[font=\footnotesize,align=center] at (2.0,1.96) {%s};' % obj
    return s + END


def thermo_fig(lo, hi, value, lab_zh=None):
    """figlib 溫度計，旁邊標 lo、中間值、hi（每小格 (hi-lo)/10）。"""
    x, y, length = 0.0, 0.0, 4.0
    r, w = 0.15, 0.075
    top = y + length
    a = math.degrees(math.acos(w / r))
    jy = y + r * math.sin(math.radians(a))
    level = (value - lo) / (hi - lo)
    s = PIC + thermometer(x, y, length=length, level=level)
    for i in (0, 5, 10):
        yy = jy + 0.2 + i * (top - jy - 0.45) / 10
        s += r'\node[right,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {%g};' % (x + w + 0.12, yy, lo + i * (hi - lo) / 10)
    s += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {$^\circ$C};' % (x + w + 0.1, top + 0.05)
    return s + END


def table(rows, hw=2.4, cw=1.5, rh=0.62):
    """rows: [(標題, [值...]), ...] 畫成表格。"""
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node[text height=1.6ex,text depth=0.3ex] at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node[text height=1.6ex,text depth=0.3ex] at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


# ---------------- helpers ----------------
CHECK = []
_rng = random.Random(1707)
_LET = list('ABCD' * 13)[:50]
_rng.shuffle(_LET)
_li = [0]


def nxt():
    x = _LET[_li[0]]
    _li[0] += 1
    return x


def mc(diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = nxt()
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


def tbl(rows_zh, rows_en, hw_zh=2.4, hw_en=2.4, cw=1.5):
    return {'fig_zh': table(rows_zh, hw=hw_zh, cw=cw), 'fig_en': table(rows_en, hw=hw_en, cw=cw)}


def LL(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


Q = []
# =====================================================================
# timer：MC（17）
# =====================================================================
T = 'timer'

# t1 中：由勻速率及長度求點數
v1 = 0.75
sp1 = v1 * 0.02 * 100          # cm
n1 = round(12.0 / sp1)
Q.append(mc(2,
    r'一輛小車以 %s %s 的勻速率拉着紙帶通過一部 50 Hz 的打點計時器。在一段長 12.0 cm 的紙帶上，由第一點至最後一點共有多少個點（包括首尾兩點）？' % (g(v1), MS),
    r'A trolley moving at a uniform speed of %s %s pulls a ticker tape through a 50 Hz ticker-tape timer. How many dots (including the first and the last) are there on a 12.0 cm length of the tape, from the first dot to the last dot?' % (g(v1), MS),
    str(n1 + 1), [str(n1), str(round(12.0 / (v1 * 0.01 * 100)) + 1), str(round(12.0 / (v1 * 0.04 * 100)) + 1)],
    r'相鄰兩點的間距 $=%s\times0.02=0.015$ m $=%s$ cm。間隔數目 $=\dfrac{12.0}{%s}=%d$，點的數目 $=%d+1=%d$。%d 是間隔數目，未加 1；%d 是誤用 0.01 s；%d 是誤用 0.04 s。' % (g(v1), g(sp1), g(sp1), n1, n1, n1 + 1, n1, round(12.0 / (v1 * 0.01 * 100)) + 1, round(12.0 / (v1 * 0.04 * 100)) + 1),
    r'Dot spacing $=%s\times0.02=0.015$ m $=%s$ cm. Number of intervals $=\dfrac{12.0}{%s}=%d$, so number of dots $=%d+1=%d$. %d is the number of intervals (1 not added); %d uses 0.01 s; %d uses 0.04 s.' % (g(v1), g(sp1), g(sp1), n1, n1, n1 + 1, n1, round(12.0 / (v1 * 0.01 * 100)) + 1, round(12.0 / (v1 * 0.04 * 100)) + 1)))

# t2 難：逆向求打點計時器的頻率
v2, sp2 = 0.45, 1.8
f2 = v2 / (sp2 / 100)
Q.append(mc(3,
    r'一名學生用光閘量得一輛小車的勻速率是 %s %s。同時，小車拉着紙帶通過一部舊的打點計時器，紙帶上相鄰兩點的間距是 %s cm。這部打點計時器的頻率是多少？' % (g(v2), MS, g(sp2)),
    r'A student finds with a light gate that a trolley moves at a uniform speed of %s %s. At the same time, the trolley pulls a ticker tape through an old ticker-tape timer, and the spacing between adjacent dots on the tape is %s cm. What is the frequency of this timer?' % (g(v2), MS, g(sp2)),
    '%s Hz' % g(f2), ['50 Hz', '0.04 Hz', '2.5 Hz'],
    r'相鄰兩點的時間間隔 $=\dfrac{0.018}{%s}=0.04$ s，頻率 $=\dfrac{1}{0.04}=%s$ Hz。50 Hz 只是一般打點計時器的頻率，不可假設；0.04 Hz 把週期當作頻率；2.5 Hz 是把 1.8 cm 誤當作 0.18 m。' % (g(v2), g(f2)),
    r'Time between adjacent dots $=\dfrac{0.018}{%s}=0.04$ s, so frequency $=\dfrac{1}{0.04}=%s$ Hz. 50 Hz is only the usual value and cannot be assumed; 0.04 Hz confuses period with frequency; 2.5 Hz takes 1.8 cm as 0.18 m.' % (g(v2), g(f2))))

# t3 易：紙帶圖判斷運動
Q.append(mc(1,
    r'一輛小車拉着紙帶通過打點計時器。把紙帶由第一點開始每 5 個點的間隔剪成一段，按次序並排貼成下圖。小車的運動情況是怎樣的？',
    r'A trolley pulls a ticker tape through a ticker-tape timer. Starting from the first dot, the tape is cut into strips of 5 dot-intervals each, and the strips are stuck side by side in order as shown. How did the trolley move?',
    ('先減慢，然後以勻速率運動', 'It slowed down and then moved at a uniform speed.'),
    [('先加快，然後以勻速率運動', 'It sped up and then moved at a uniform speed.'),
     ('先以勻速率運動，然後減慢', 'It moved at a uniform speed and then slowed down.'),
     ('先減慢，然後靜止', 'It slowed down and then came to rest.')],
    r'每段紙帶代表相同的時間（5 個間隔 $=0.1$ s）。段長代表該段時間內移動的距離：首 4 段愈來愈短（減慢），最後 3 段長度相同（勻速率）。若小車靜止，紙帶段長度會是零，所以不是「靜止」。',
    r'Each strip represents the same time (5 intervals $=0.1$ s). Its length is the distance moved in that time: the first 4 strips get shorter (slowing down) and the last 3 are equal (uniform speed). A trolley at rest would give strips of zero length, so it did not stop.',
    **LL(tapechart, [4.5, 3.6, 2.7, 1.8, 1.8, 1.8, 1.8][:7])))

# t4 中：紙帶圖（每段 10 個間隔）求平均速率
hs4 = [3, 5, 6, 6]
v4 = hs4[2] / 100 / 0.20
Q.append(mc(2,
    r'一輛小車拉着紙帶通過一部 50 Hz 的打點計時器。紙帶由第一點開始每 10 個點的間隔剪成一段，按次序並排貼成下圖。小車在第 3 段時間內的平均速率是多少？',
    r'A trolley pulls a ticker tape through a 50 Hz ticker-tape timer. Starting from the first dot, the tape is cut into strips of 10 dot-intervals each, and the strips are stuck side by side in order as shown. What is the average speed of the trolley during strip 3?',
    sf(v4, 2) + ' ' + MS, [sf(v4 * 2, 2) + ' ' + MS, sf(0.06 / 0.02, 2) + ' ' + MS, sf(0.06 / 2, 2) + ' ' + MS],
    r'10 個間隔的時間 $=10\times0.02=0.20$ s。第 3 段長 6 cm $=0.06$ m，平均速率 $=\dfrac{0.06}{0.20}=%s$ %s。%s %s 誤用 0.1 s（5 個間隔）；%s %s 誤用 0.02 s；%s %s 把時間誤當作 2 s。' % (sf(v4, 2), MS, sf(v4 * 2, 2), MS, sf(3.0, 2), MS, sf(0.03, 2), MS),
    r'Time for 10 intervals $=10\times0.02=0.20$ s. Strip 3 is 6 cm $=0.06$ m long, so average speed $=\dfrac{0.06}{0.20}=%s$ %s. %s %s uses 0.1 s (5 intervals); %s %s uses 0.02 s; %s %s takes the time as 2 s.' % (sf(v4, 2), MS, sf(v4 * 2, 2), MS, sf(3.0, 2), MS, sf(0.03, 2), MS),
    **LL(tapechart, hs4)))

# t5 中：頻閃照片逆向求閃光頻率
v5, sp5 = 1.5, 6.0
f5 = v5 / (sp5 / 100)
Q.append(mc(2,
    r'一個小球以 %s %s 的勻速率在水平桌面上滾動。下圖是它的頻閃照片，照片中的直尺以 cm 為單位。閃光燈的頻率是多少？' % (g(v5), MS),
    r'A small ball rolls on a horizontal table at a uniform speed of %s %s. The figure is a stroboscopic photograph of the ball; the ruler in the photograph is in cm. What is the flash frequency of the stroboscope?' % (g(v5), MS),
    '%s Hz' % g(f5), ['0.04 Hz', '2.5 Hz', '250 Hz'],
    r'相鄰影像相隔 6.0 cm $=0.060$ m，時間間隔 $=\dfrac{0.060}{%s}=0.04$ s，頻率 $=\dfrac{1}{0.04}=%s$ Hz。0.04 Hz 把時間間隔當作頻率；2.5 Hz 用了 0.6 m；250 Hz 用了 0.006 m。' % (g(v5), g(f5)),
    r'Adjacent images are 6.0 cm $=0.060$ m apart; time interval $=\dfrac{0.060}{%s}=0.04$ s, so frequency $=\dfrac{1}{0.04}=%s$ Hz. 0.04 Hz gives the interval, not the frequency; 2.5 Hz uses 0.6 m; 250 Hz uses 0.006 m.' % (g(v5), g(f5)),
    **LL(strobe, [2, 8, 14, 20, 26], 0, 30, s=0.3, step=10, minor=1)))

# t6 難：光閘卡紙長度的判斷題
o = st('12')
Q.append(mc(3,
    r'一輛小車由斜面頂部滑下，速率愈來愈大。小車上裝有一張卡紙，一名學生用光閘及計時器量度小車經過斜面上 G 點時的速率。以下哪些陳述正確？\\(1) 計時器記錄的是卡紙遮擋光束的時間。\\(2) 卡紙愈短，計算所得的速率愈接近小車在 G 點的瞬時速率。\\(3) 若把卡紙的長度加倍，計時器的讀數會剛好加倍。',
    r'A trolley runs down a slope with increasing speed. A card is mounted on the trolley, and a student uses a light gate and a timer to measure the speed of the trolley as it passes point G on the slope. Which of the following statements are correct?\\(1) The timer records the time during which the card blocks the light beam.\\(2) The shorter the card, the closer the calculated speed is to the instantaneous speed of the trolley at G.\\(3) If the length of the card is doubled, the timer reading will be exactly doubled.',
    o, [st('1'), st('23'), st('123')],
    r'(1) 正確。(2) 正確：計算所得的是卡紙通過光束期間的平均速率，卡紙愈短，這段時間愈短，平均速率愈接近瞬時速率。(3) 錯誤：小車的速率不斷增加，卡紙較長時後半段通過光束時速率較大，所需時間少於原來的兩倍。',
    r'(1) is correct. (2) is correct: the calculated value is the average speed while the card passes the beam; a shorter card gives a shorter time, so the average speed is closer to the instantaneous speed. (3) is wrong: the trolley is speeding up, so the extra length passes the beam at a higher speed and the time is less than double.'))

# t7 中：兩個光閘求 Y 處速率
c7, tX7, tY7 = 4.0, 0.080, 0.050
vX7, vY7 = c7 / 100 / tX7, c7 / 100 / tY7
Q.append(mc(2,
    r'一輛裝有一張 4.0 cm 長卡紙的小車先後通過光閘 X 及光閘 Y，兩部計時器顯示卡紙遮擋光束的時間如下圖所示。小車通過 Y 時的速率是多少？由 X 至 Y，小車的速率怎樣改變？',
    r'A trolley carrying a card 4.0 cm long passes light gate X and then light gate Y. The two timers show the times during which the card blocks the light beams, as shown. What is the speed of the trolley at Y, and how does its speed change from X to Y?',
    ('%s %s；速率增加' % (sf(vY7, 2), MS), '%s %s; the speed increases' % (sf(vY7, 2), MS)),
    [('%s %s；速率減少' % (sf(vY7, 2), MS), '%s %s; the speed decreases' % (sf(vY7, 2), MS)),
     ('%s %s；速率增加' % (sf(vX7, 2), MS), '%s %s; the speed increases' % (sf(vX7, 2), MS)),
     ('%s %s；速率減少' % (sf(tY7 / (c7 / 100), 3), MS), '%s %s; the speed decreases' % (sf(tY7 / (c7 / 100), 3), MS))],
    r'$v_Y=\dfrac{0.040}{0.050}=%s$ %s，$v_X=\dfrac{0.040}{0.080}=%s$ %s。遮擋時間較短表示速率較大，所以速率增加。%s %s 是 X 處的速率；%s 是把時間除以長度。' % (sf(vY7, 2), MS, sf(vX7, 2), MS, sf(vX7, 2), MS, sf(tY7 / (c7 / 100), 3)),
    r'$v_Y=\dfrac{0.040}{0.050}=%s$ %s and $v_X=\dfrac{0.040}{0.080}=%s$ %s. A shorter blocking time means a higher speed, so the speed increases. %s %s is the speed at X; %s comes from time divided by length.' % (sf(vY7, 2), MS, sf(vX7, 2), MS, sf(vX7, 2), MS, sf(tY7 / (c7 / 100), 3)),
    **LL(gate2, '0.080 s', '0.050 s', card='4.0 cm')))

# t8 難：兩光閘之間的平均速率
c8, d8, t8 = 5.0, 0.84, 1.40
vX8, vY8 = c8 / 100 / 0.125, c8 / 100 / 0.050
vav8 = d8 / t8
Q.append(mc(3,
    r'一輛小車上的卡紙長 5.0 cm。小車先後通過相距 %s m 的光閘 X 和 Y，卡紙遮擋 X 及 Y 的光束的時間分別是 0.125 s 及 0.050 s，而卡紙由到達 X 至到達 Y 共需 %s s（如下圖所示）。小車由 X 至 Y 的平均速率是多少？' % (g(d8), dp(t8, 2)),
    r'A card 5.0 cm long is mounted on a trolley. The trolley passes light gates X and Y, which are %s m apart. The card blocks the beams at X and Y for 0.125 s and 0.050 s respectively, and the card takes %s s to travel from X to Y (see the figure). What is the average speed of the trolley from X to Y?' % (g(d8), dp(t8, 2)),
    sf(vav8, 2) + ' ' + MS, [sf((vX8 + vY8) / 2, 2) + ' ' + MS, sf(t8 / d8, 3) + ' ' + MS, sf(0.05 / t8, 2) + ' ' + MS],
    r'平均速率 $=\dfrac{\text{總距離}}{\text{總時間}}=\dfrac{%s}{%s}=%s$ %s。X、Y 處的速率分別是 %s 及 %s %s，但不可直接把兩個速率取平均（得 %s）；%s 是時間除以距離；%s 誤用卡紙長度作距離。' % (g(d8), dp(t8, 2), sf(vav8, 2), MS, sf(vX8, 2), sf(vY8, 3), MS, sf((vX8 + vY8) / 2, 2), sf(t8 / d8, 3), sf(0.05 / t8, 2)),
    r'Average speed $=\dfrac{\text{total distance}}{\text{total time}}=\dfrac{%s}{%s}=%s$ %s. The speeds at X and Y are %s and %s %s, but they cannot simply be averaged (giving %s); %s is time divided by distance; %s wrongly uses the card length as the distance.' % (g(d8), dp(t8, 2), sf(vav8, 2), MS, sf(vX8, 2), sf(vY8, 3), MS, sf((vX8 + vY8) / 2, 2), sf(t8 / d8, 3), sf(0.05 / t8, 2)),
    **LL(gate2, '0.125 s', '0.050 s', dist='0.84 m', card='5.0 cm')))

# t9 易：打點計時器的缺點
Q.append(mc(1,
    r'與光閘相比，用打點計時器量度小車速率的一個缺點是',
    r'Compared with a light gate, a disadvantage of using a ticker-tape timer to measure the speed of a trolley is that',
    ('紙帶與打點計時器之間的摩擦會影響小車的運動。', 'friction between the tape and the timer affects the motion of the trolley.'),
    [('打點計時器不能量度時間。', 'the ticker-tape timer cannot measure time.'),
     ('紙帶上的點只能顯示小車的位置，不能用來求速率。', 'the dots only show positions of the trolley and cannot be used to find speed.'),
     ('打點計時器只可用於以勻速率運動的小車。', 'the ticker-tape timer can only be used for a trolley moving at uniform speed.')],
    r'紙帶要穿過打點計時器，兩者之間有摩擦，會令小車減慢；光閘不接觸小車，沒有這問題。打點計時器以固定時間間隔打點，所以可量時間；點的間距及時間可求速率；加速或減速的小車也可用。',
    r'The tape passes through the timer and friction between them slows the trolley; a light gate does not touch the trolley. The timer prints dots at fixed time intervals, so it does measure time; dot spacing and time give speed; it also works for speeding-up or slowing-down trolleys.'))

# t10 易：頻閃照片影像數目
f10, n10, D10 = 20, 8, 0.70
v10 = D10 / ((n10 - 1) / f10)
Q.append(mc(1,
    r'一張閃光頻率為 %d Hz 的頻閃照片顯示一輛玩具車的 %d 個影像。由第一個影像至最後一個影像，玩具車移動了 %s m。玩具車的平均速率是多少？' % (f10, n10, dp(D10, 2)),
    r'A stroboscopic photograph taken with a flash frequency of %d Hz shows %d images of a toy car. From the first image to the last, the toy car moves %s m. What is the average speed of the toy car?' % (f10, n10, dp(D10, 2)),
    sf(v10, 2) + ' ' + MS, [sf(D10 / (n10 / f10), 3) + ' ' + MS, sf(D10 / (n10 - 1), 2) + ' ' + MS, sf(D10 * f10, 2) + ' ' + MS],
    r'%d 個影像之間有 %d 個間隔，時間 $=%d\times\dfrac{1}{%d}=%s$ s，平均速率 $=\dfrac{%s}{%s}=%s$ %s。%s 用了 %d 個間隔；%s 是每個間隔的距離（m），不是速率；%s 是距離乘頻率，忘記除以間隔數目。' % (n10, n10 - 1, n10 - 1, f10, dp((n10 - 1) / f10, 2), dp(D10, 2), dp((n10 - 1) / f10, 2), sf(v10, 2), MS, sf(D10 / (n10 / f10), 3), n10, sf(D10 / (n10 - 1), 2), sf(D10 * f10, 2)),
    r'%d images have %d intervals, so time $=%d\times\dfrac{1}{%d}=%s$ s and average speed $=\dfrac{%s}{%s}=%s$ %s. %s uses %d intervals; %s is the distance (in m) per interval, not a speed; %s multiplies distance by frequency without dividing by the number of intervals.' % (n10, n10 - 1, n10 - 1, f10, dp((n10 - 1) / f10, 2), dp(D10, 2), dp((n10 - 1) / f10, 2), sf(v10, 2), MS, sf(D10 / (n10 / f10), 3), n10, sf(D10 / (n10 - 1), 2), sf(D10 * f10, 2))))

# t11 中：紙帶附尺，求最大速率
xs11 = [0.0, 0.4, 1.0, 1.8, 2.8, 3.8, 4.8, 5.8]
v11 = (xs11[-1] - xs11[-2]) / 100 / 0.02
vav11 = xs11[-1] / 100 / (0.02 * 7)
Q.append(mc(2,
    r'下圖顯示一輛小車拉動通過 50 Hz 打點計時器的紙帶，P 是最先打出的點，紙帶下面是一把以 cm 為單位的直尺。小車在這段時間內的最大速率是多少？',
    r'The figure shows a ticker tape pulled through a 50 Hz ticker-tape timer by a trolley. P is the first dot printed, and a ruler marked in cm is placed below the tape. What is the maximum speed of the trolley during this time?',
    sf(v11, 2) + ' ' + MS, [sf(vav11, 2) + ' ' + MS, sf(v11 * 2, 2) + ' ' + MS, sf(v11 / 2, 2) + ' ' + MS],
    r'最後幾個間距都是 1.0 cm（最大），速率 $=\dfrac{0.010}{0.02}=%s$ %s。%s %s 是由 P 至最後一點的平均速率 $\dfrac{0.058}{0.14}$；%s %s 誤用 0.01 s；%s %s 誤用 0.04 s。' % (sf(v11, 2), MS, sf(vav11, 2), MS, sf(v11 * 2, 2), MS, sf(v11 / 2, 2), MS),
    r'The last few spacings are all 1.0 cm (the largest), so speed $=\dfrac{0.010}{0.02}=%s$ %s. %s %s is the average speed from P to the last dot, $\dfrac{0.058}{0.14}$; %s %s uses 0.01 s; %s %s uses 0.04 s.' % (sf(v11, 2), MS, sf(vav11, 2), MS, sf(v11 * 2, 2), MS, sf(v11 / 2, 2), MS),
    **LL(tape, xs11, s=1.5, labels={0: '$P$'}, rul=(0, 6))))

# t12 難：兩條紙帶平均速率之比
Q.append(mc(3,
    r'兩輛小車 A 和 B 分別拉着紙帶通過同一部打點計時器。在 A 的紙帶上，一段 20 cm 長的紙帶共有 10 個點；在 B 的紙帶上，一段 20 cm 長的紙帶共有 20 個點（都包括首尾兩點）。在這兩段紙帶所代表的時間內，A 與 B 的平均速率之比是多少？',
    r"Trolleys A and B each pull a ticker tape through the same ticker-tape timer. On A's tape, a 20 cm length contains 10 dots; on B's tape, a 20 cm length contains 20 dots (both counts include the first and last dots). What is the ratio of the average speed of A to that of B over these two lengths of tape?",
    '19 : 9', ['9 : 19', '2 : 1', '1 : 2'],
    r'A：10 個點有 9 個間隔，時間 $=9\times0.02$ s；B：20 個點有 19 個間隔，時間 $=19\times0.02$ s。距離相同，速率與時間成反比：$v_A:v_B=19:9$。2 : 1 是用點的數目代替間隔數目；另外兩個答案把比例倒轉。',
    r'A: 10 dots give 9 intervals, time $=9\times0.02$ s; B: 20 dots give 19 intervals, time $=19\times0.02$ s. For the same distance, speed is inversely proportional to time: $v_A:v_B=19:9$. 2 : 1 uses the number of dots instead of intervals; the other two invert the ratio.'))

# t13 中：頻閃照片 + 單位換算
f13, sp13 = 5, 12
v13 = sp13 / 100 * f13
Q.append(mc(2,
    r'一張頻閃照片以 %d Hz 的閃光頻率拍攝一隻在地上直線爬行的機械玩具。相鄰兩個影像的距離都是 %d cm。以 %s 表示，玩具的速率是多少？' % (f13, sp13, KH),
    r'A stroboscopic photograph of a clockwork toy crawling in a straight line on the floor is taken with a flash frequency of %d Hz. Adjacent images are all %d cm apart. What is the speed of the toy in %s?' % (f13, sp13, KH),
    sf(v13 * 3.6, 2) + ' ' + KH, [sf(v13 / 3.6, 2) + ' ' + KH, sf(v13, 2) + ' ' + KH, sf(v13 * 100, 2) + ' ' + KH],
    r'$v=\dfrac{0.12}{0.2}=%s$ %s $=%s\times3.6=%s$ %s。%s 誤除以 3.6；%s 沒有換單位；%s 把 cm s$^{-1}$ 當作 km h$^{-1}$。' % (sf(v13, 2), MS, sf(v13, 2), sf(v13 * 3.6, 2), KH, sf(v13 / 3.6, 2), sf(v13, 2), sf(v13 * 100, 2)),
    r'$v=\dfrac{0.12}{0.2}=%s$ %s $=%s\times3.6=%s$ %s. %s divides by 3.6 by mistake; %s is not converted; %s treats cm s$^{-1}$ as km h$^{-1}$.' % (sf(v13, 2), MS, sf(v13, 2), sf(v13 * 3.6, 2), KH, sf(v13 / 3.6, 2), sf(v13, 2), sf(v13 * 100, 2))))

# t14 易：縮短遮擋時間
Q.append(mc(1,
    r'一輛小車以某一速率通過光閘。在小車速率不變的情況下，以下哪一項改變可以令計時器量得的遮擋時間較短？',
    r'A trolley passes a light gate at a certain speed. With the speed of the trolley unchanged, which of the following changes would make the blocking time recorded by the timer shorter?',
    ('改用沿運動方向較短的卡紙', 'Using a card that is shorter along the direction of motion'),
    [('改用較高的卡紙', 'Using a taller card'),
     ('改用顏色較深的卡紙', 'Using a darker card'),
     ('改用較重的卡紙', 'Using a heavier card')],
    r'遮擋時間 $=\dfrac{\text{卡紙沿運動方向的長度}}{\text{速率}}$。速率不變時，只有卡紙沿運動方向的長度會影響遮擋時間。卡紙的高度、顏色（只要不透光）與重量都不影響。',
    r'Blocking time $=\dfrac{\text{length of card along the motion}}{\text{speed}}$. At constant speed, only the length of the card along the direction of motion affects it. The height, colour (as long as it is opaque) and weight of the card do not.'))

# t15 易：紙帶開頭的點擠在一起
Q.append(mc(1,
    r'一名學生先開動打點計時器，然後才推動小車。紙帶開頭的一段有很多點擠在一起，甚至重疊。這是因為',
    r'A student switches on the ticker-tape timer first and then pushes the trolley. At the beginning of the tape many dots are crowded together and even overlap. This is because',
    ('開始時小車靜止或移動得很慢。', 'the trolley was at rest or moving very slowly at the beginning.'),
    [('開始時打點計時器的頻率較高。', 'the frequency of the timer was higher at the beginning.'),
     ('開始時小車移動得很快。', 'the trolley was moving very fast at the beginning.'),
     ('紙帶開頭的一段較厚。', 'the beginning of the tape was thicker.')],
    r'打點計時器的頻率固定，每 0.02 s 打一點。小車未動或很慢時，紙帶在 0.02 s 內移動很少，所以點擠在一起。點距大表示快，不是慢。',
    r'The timer has a fixed frequency and prints a dot every 0.02 s. When the trolley is at rest or moving slowly, the tape moves very little in 0.02 s, so the dots crowd together. Large spacing means fast, not slow.'))

# t16 難：縮小比例的頻閃照片
f16, ph16, k16 = 10, 4.8, 5
act16 = ph16 * k16 / 100
v16 = act16 / (4 / f16)
Q.append(mc(3,
    r'一張頻閃照片以 %d Hz 的閃光頻率拍攝一個在地上滾動的球。照片是按 1 : %d 的比例縮小的（照片上 1 cm 代表實際 %d cm）。在照片上，第 1 個影像與第 5 個影像相距 %s cm。球的平均速率是多少？' % (f16, k16, k16, g(ph16)),
    r'A stroboscopic photograph of a ball rolling on the floor is taken with a flash frequency of %d Hz. The photograph is reduced in the ratio 1 : %d (1 cm on the photograph represents %d cm in reality). On the photograph, the 1st and the 5th images are %s cm apart. What is the average speed of the ball?' % (f16, k16, k16, g(ph16)),
    sf(v16, 2) + ' ' + MS, [sf(act16 / (5 / f16), 2) + ' ' + MS, sf(ph16 / 100 / (4 / f16), 2) + ' ' + MS, sf(ph16 / k16 / 100 / (4 / f16), 2) + ' ' + MS],
    r'實際距離 $=%s\times%d=%s$ cm $=%s$ m；第 1 至第 5 個影像有 4 個間隔，時間 $=4\times0.1=0.4$ s。$v=\dfrac{%s}{0.4}=%s$ %s。%s 用了 5 個間隔；%s 忘記按比例放大；%s 把比例倒轉（除以 %d）。' % (g(ph16), k16, g(ph16 * k16), g(act16), g(act16), sf(v16, 2), MS, sf(act16 / 0.5, 2), sf(ph16 / 100 / 0.4, 2), sf(ph16 / k16 / 100 / 0.4, 2), k16),
    r'Actual distance $=%s\times%d=%s$ cm $=%s$ m; from the 1st to the 5th image there are 4 intervals, time $=4\times0.1=0.4$ s. $v=\dfrac{%s}{0.4}=%s$ %s. %s uses 5 intervals; %s forgets to scale up; %s inverts the scale (divides by %d).' % (g(ph16), k16, g(ph16 * k16), g(act16), g(act16), sf(v16, 2), MS, sf(act16 / 0.5, 2), sf(ph16 / 100 / 0.4, 2), sf(ph16 / k16 / 100 / 0.4, 2), k16)))

# t17 易：打點計時器判斷題
Q.append(mc(1,
    r'一部 50 Hz 的打點計時器用來量度一輛小車的運動。以下哪些陳述正確？\\(1) 紙帶上相鄰兩點的時間間隔是 0.02 s。\\(2) 相鄰兩點的間距愈大，小車在該段時間移動得愈慢。\\(3) 每秒打在紙帶上的點的數目與小車的速率無關。',
    r'A 50 Hz ticker-tape timer is used to study the motion of a trolley. Which of the following statements are correct?\\(1) The time interval between adjacent dots on the tape is 0.02 s.\\(2) The larger the spacing between adjacent dots, the slower the trolley moved during that time.\\(3) The number of dots printed on the tape per second does not depend on the speed of the trolley.',
    st('13'), [st('1'), st('12'), st('123')],
    r'(1) 正確：$\dfrac{1}{50}=0.02$ s。(2) 錯誤：間距大表示在 0.02 s 內移動的距離大，即較快。(3) 正確：每秒總是打 50 點，由頻率決定。',
    r'(1) is correct: $\dfrac{1}{50}=0.02$ s. (2) is wrong: a larger spacing means a larger distance in 0.02 s, i.e. faster. (3) is correct: it always prints 50 dots per second, fixed by the frequency.'))

# =====================================================================
# timer：SQ（10）
# =====================================================================
T = 'timer'

# TSQ1 中：紙帶附尺，兩段勻速
xs_a = [0.0, 0.6, 1.2, 1.8, 2.4, 3.2, 4.0, 4.8, 5.6]
va, vb = 0.6 / 100 / 0.02, 0.8 / 100 / 0.02
vPQ = xs_a[-1] / 100 / (8 * 0.02)
Q.append(sq(2,
    r'一輛小車拉着紙帶通過一部 50 Hz 的打點計時器，得出下圖所示的紙帶。P 是最先打出的點，Q 是最後打出的點，紙帶下面是一把以 cm 為單位的直尺。',
    r'A trolley pulls a ticker tape through a 50 Hz ticker-tape timer, giving the tape shown. P is the first dot printed and Q is the last; a ruler marked in cm is placed below the tape.',
    [P(2, 2, r'描述小車由 P 至 Q 的運動。', r'Describe the motion of the trolley from P to Q.',
       r'首 4 個間隔的間距相同（0.6 cm），小車以勻速率運動 \quad 1\\之後間距較大但也相同（0.8 cm），小車以較大的勻速率運動 \quad 1',
       r'The first 4 spacings are equal (0.6 cm): uniform speed \quad 1\\The later spacings are larger but also equal (0.8 cm): a higher uniform speed \quad 1', '1+1'),
     P(2, 3, r'求小車在這兩段運動中的速率。', r'Find the speed of the trolley in each of the two parts of the motion.',
       r'$\dfrac{0.006}{0.02}=%s$ %s \quad 1A\\$\dfrac{0.008}{0.02}=%s$ %s \quad 1A' % (sf(va, 2), MS, sf(vb, 2), MS),
       r'$\dfrac{0.006}{0.02}=%s$ %s \quad 1A\\$\dfrac{0.008}{0.02}=%s$ %s \quad 1A' % (sf(va, 2), MS, sf(vb, 2), MS), '1A+1A'),
     P(2, 3, r'求小車由 P 至 Q 的平均速率。', r'Find the average speed of the trolley from P to Q.',
       r'時間 $=8\times0.02=0.16$ s \quad 1M\\平均速率 $=\dfrac{0.056}{0.16}=%s$ %s \quad 1A' % (sf(vPQ, 2), MS),
       r'Time $=8\times0.02=0.16$ s \quad 1M\\Average speed $=\dfrac{0.056}{0.16}=%s$ %s \quad 1A' % (sf(vPQ, 2), MS), '1M+1A')],
    **LL(tape, xs_a, s=1.5, labels={0: '$P$', 8: '$Q$'}, rul=(0, 6))))

# TSQ2 難：光閘實驗設計
vB = 0.030 / 0.0240
Q.append(sq(3,
    r'一名學生想量度一輛小車由跑道頂部釋放後，到達跑道底部 B 點時的速率。他有一個光閘（連接計時器）、一張卡紙及一把有 mm 刻度的直尺。下圖顯示部分裝置。',
    r'A student wants to measure the speed of a trolley at point B at the bottom of a runway after it is released from the top. He has a light gate (connected to a timer), a card and a ruler with mm graduations. Part of the set-up is shown.',
    [P(3, 4, r'描述他應怎樣安排裝置及要量度甚麼，以求出小車在 B 點的速率。', r'Describe how he should arrange the apparatus and what he should measure in order to find the speed of the trolley at B.',
       r'把卡紙垂直裝在小車上，把光閘放在 B 點，使卡紙經過時遮擋光束 \quad 1\\用直尺量度卡紙沿運動方向的長度 \quad 1\\由跑道頂部釋放小車，記錄計時器顯示的遮擋時間，速率 $=$ 卡紙長度 $\div$ 遮擋時間 \quad 1',
       r'Mount the card vertically on the trolley and place the light gate at B so that the card blocks the beam as it passes \quad 1\\Measure the length of the card along the direction of motion with the ruler \quad 1\\Release the trolley from the top, record the blocking time shown by the timer; speed $=$ card length $\div$ blocking time \quad 1', '1+1+1'),
     P(2, 3, r'卡紙長 3.0 cm，計時器顯示 0.0240 s。求小車在 B 點的速率。', r'The card is 3.0 cm long and the timer shows 0.0240 s. Find the speed of the trolley at B.',
       r'$v=\dfrac{0.030}{0.0240}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(vB, 2), MS), r'$v=\dfrac{0.030}{0.0240}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(vB, 2), MS), '1M+1A'),
     P(2, 3, r'解釋為何用較短的卡紙可以得出較接近小車在 B 點的速率。', r'Explain why a shorter card gives a value closer to the speed of the trolley at B.',
       r'計算所得的是卡紙通過光束期間的平均速率 \quad 1\\卡紙較短，遮擋時間較短，小車在這段時間內速率的改變較小，所以平均速率較接近在 B 點的瞬時速率 \quad 1',
       r'The value calculated is the average speed while the card passes the beam \quad 1\\With a shorter card the blocking time is shorter, the speed changes less during it, so the average speed is closer to the instantaneous speed at B \quad 1', '1+1')],
    **LL(gatefig, card='3.0 cm', disp='0.0240 s')))

# TSQ3 中：紙帶段數據表
L3 = [0.9, 1.5, 2.1, 2.7, 2.7, 2.7]
Q.append(sq(2,
    r'一輛小車拉着紙帶通過一部 50 Hz 的打點計時器。由第一點開始，紙帶每 5 個點的間隔剪成一段，各段的長度記錄如下表。',
    r'A trolley pulls a ticker tape through a 50 Hz ticker-tape timer. Starting from the first dot, the tape is cut into strips of 5 dot-intervals each. The lengths of the strips are recorded in the table.',
    [P(1, 2, r'每一段紙帶代表多少時間？', r'What time does each strip represent?',
       r'$5\times0.02=0.10$ s \quad 1A', r'$5\times0.02=0.10$ s \quad 1A', '1A'),
     P(2, 3, r'求小車在第 1 段及第 6 段時間內的平均速率。', r'Find the average speed of the trolley during strip 1 and during strip 6.',
       r'第 1 段：$\dfrac{%s}{0.10}=%s$ %s \quad 1A\\第 6 段：$\dfrac{%s}{0.10}=%s$ %s \quad 1A' % (g(L3[0] / 100), sf(L3[0] / 100 / 0.10, 2), MS, g(L3[5] / 100), sf(L3[5] / 100 / 0.10, 2), MS),
       r'Strip 1: $\dfrac{%s}{0.10}=%s$ %s \quad 1A\\Strip 6: $\dfrac{%s}{0.10}=%s$ %s \quad 1A' % (g(L3[0] / 100), sf(L3[0] / 100 / 0.10, 2), MS, g(L3[5] / 100), sf(L3[5] / 100 / 0.10, 2), MS), '1A+1A'),
     P(2, 3, r'描述小車的運動。', r'Describe the motion of the trolley.',
       r'首 4 段的長度每段增加 0.6 cm，小車的速率不斷增加（每 0.10 s 增加相同的量）\quad 1\\最後 3 段長度相同，小車以勻速率運動 \quad 1',
       r'The first 4 strips increase by 0.6 cm each, so the speed keeps increasing (by the same amount every 0.10 s) \quad 1\\The last 3 strips are equal, so the trolley moves at a uniform speed \quad 1', '1+1')],
    **tbl([('紙帶段', [str(i + 1) for i in range(6)]), ('長度 / cm', [dp(x, 1) for x in L3])],
          [('strip', [str(i + 1) for i in range(6)]), ('length / cm', [dp(x, 1) for x in L3])], hw_zh=2.2, hw_en=2.4, cw=1.1)))

# TSQ4 中：頻閃照片逆向求頻率、預測間距
v4b, sp4b = 0.90, 4.5
f4b = v4b / (sp4b / 100)
sp30 = v4b / 30 * 100
Q.append(sq(2,
    r'一個小球在水平桌面上以勻速率滾動。光閘量得小球的速率是 %s %s。下圖是小球的頻閃照片，照片中的直尺以 cm 為單位。' % (dp(v4b, 2), MS),
    r'A small ball rolls on a horizontal table at a uniform speed. A light gate shows that the speed of the ball is %s %s. The figure is a stroboscopic photograph of the ball; the ruler in the photograph is in cm.' % (dp(v4b, 2), MS),
    [P(1, 1, r'由照片讀出相鄰兩個影像的距離。', r'Read from the photograph the distance between adjacent images.',
       r'4.5 cm \quad 1A', r'4.5 cm \quad 1A', '1A'),
     P(2, 3, r'求閃光燈的頻率。', r'Find the flash frequency of the stroboscope.',
       r'時間間隔 $=\dfrac{0.045}{%s}=0.05$ s \quad 1M\\頻率 $=\dfrac{1}{0.05}=%s$ Hz \quad 1A' % (dp(v4b, 2), g(f4b)),
       r'Time interval $=\dfrac{0.045}{%s}=0.05$ s \quad 1M\\Frequency $=\dfrac{1}{0.05}=%s$ Hz \quad 1A' % (dp(v4b, 2), g(f4b)), '1M+1A'),
     P(2, 3, r'若閃光頻率改為 30 Hz，而小球的速率不變，預測照片中相鄰兩個影像的距離。', r'If the flash frequency is changed to 30 Hz with the speed of the ball unchanged, predict the distance between adjacent images on the photograph.',
       r'距離 $=%s\times\dfrac{1}{30}$ \quad 1M\\$=0.030$ m $=%s$ cm \quad 1A' % (dp(v4b, 2), sf(sp30, 2)),
       r'Distance $=%s\times\dfrac{1}{30}$ \quad 1M\\$=0.030$ m $=%s$ cm \quad 1A' % (dp(v4b, 2), sf(sp30, 2)), '1M+1A')],
    **LL(strobe, [1.0, 5.5, 10.0, 14.5, 19.0, 23.5], 0, 25, s=0.36, step=5, minor=0.5)))

# TSQ5 中：兩光閘綜合
c5, tX5, tY5, d5, t5 = 2.0, 0.040, 0.025, 0.50, 0.77
vX5, vY5, va5 = c5 / 100 / tX5, c5 / 100 / tY5, d5 / t5
Q.append(sq(2,
    r'一輛小車上裝有一張長 2.0 cm 的卡紙。小車沿跑道先後通過相距 %s m 的光閘 X 和 Y。計時器記錄卡紙遮擋 X 及 Y 的光束的時間（如下圖所示），而卡紙由到達 X 至到達 Y 共需 %s s。' % (dp(d5, 2), dp(t5, 2)),
    r'A card 2.0 cm long is mounted on a trolley. The trolley moves along a runway and passes light gates X and Y, which are %s m apart. The timers record the times for which the card blocks the beams at X and Y (as shown), and the card takes %s s to travel from X to Y.' % (dp(d5, 2), dp(t5, 2)),
    [P(2, 3, r'求小車通過 X 及 Y 時的速率。', r'Find the speed of the trolley at X and at Y.',
       r'$v_X=\dfrac{0.020}{0.040}=%s$ %s \quad 1A\\$v_Y=\dfrac{0.020}{0.025}=%s$ %s \quad 1A' % (sf(vX5, 2), MS, sf(vY5, 2), MS),
       r'$v_X=\dfrac{0.020}{0.040}=%s$ %s \quad 1A\\$v_Y=\dfrac{0.020}{0.025}=%s$ %s \quad 1A' % (sf(vX5, 2), MS, sf(vY5, 2), MS), '1A+1A'),
     P(2, 3, r'求小車由 X 至 Y 的平均速率。', r'Find the average speed of the trolley from X to Y.',
       r'$\dfrac{%s}{%s}$ \quad 1M\\$=%s$ %s \quad 1A' % (dp(d5, 2), dp(t5, 2), sf(va5, 2), MS),
       r'$\dfrac{%s}{%s}$ \quad 1M\\$=%s$ %s \quad 1A' % (dp(d5, 2), dp(t5, 2), sf(va5, 2), MS), '1M+1A'),
     P(1, 2, r'解釋為何 (b) 的答案介乎 X 及 Y 處的速率之間。', r'Explain why the answer to (b) lies between the speeds at X and at Y.',
       r'小車由 X 至 Y 的速率由 %s %s 逐漸增至 %s %s，所以這段路程的平均速率介乎兩者之間 \quad 1' % (sf(vX5, 2), MS, sf(vY5, 2), MS),
       r'The speed of the trolley increases from %s %s to %s %s between X and Y, so its average speed over this distance lies between the two \quad 1' % (sf(vX5, 2), MS, sf(vY5, 2), MS), '1')],
    **LL(gate2, '0.040 s', '0.025 s', dist='0.50 m', card='2.0 cm')))

# TSQ6 易：打點計時器基本計算
n6, L6 = 11, 8.0
t6 = (n6 - 1) * 0.02
v6 = L6 / 100 / t6
Q.append(sq(1,
    r'下圖顯示用打點計時器研究小車運動的裝置。打點計時器的頻率是 50 Hz。',
    r'The figure shows a set-up using a ticker-tape timer to study the motion of a trolley. The frequency of the timer is 50 Hz.',
    [P(1, 1, r'紙帶上相鄰兩點的時間間隔是多少？', r'What is the time interval between adjacent dots on the tape?',
       r'$\dfrac{1}{50}=0.02$ s \quad 1A', r'$\dfrac{1}{50}=0.02$ s \quad 1A', '1A'),
     P(3, 3, r'在紙帶上，由某一點起連續 %d 個點（包括首尾兩點）的總長度是 %s cm。求這段紙帶所代表的時間及小車在這段時間內的平均速率。' % (n6, g(L6) + '.0'),
       r'On the tape, %d consecutive dots (including the first and last) span a total length of %s cm. Find the time represented by this part of the tape and the average speed of the trolley during this time.' % (n6, g(L6) + '.0'),
       r'時間 $=%d\times0.02=%s$ s \quad 1A\\平均速率 $=\dfrac{0.080}{%s}$ \quad 1M\\$=%s$ %s \quad 1A' % (n6 - 1, dp(t6, 2), dp(t6, 2), sf(v6, 2), MS),
       r'Time $=%d\times0.02=%s$ s \quad 1A\\Average speed $=\dfrac{0.080}{%s}$ \quad 1M\\$=%s$ %s \quad 1A' % (n6 - 1, dp(t6, 2), dp(t6, 2), sf(v6, 2), MS), '1A+1M+1A'),
     P(1, 2, r'若小車的速率加倍，紙帶上相鄰兩點的間距會怎樣改變？', r'If the speed of the trolley is doubled, how will the spacing between adjacent dots change?',
       r'間距加倍（時間間隔不變，距離 $=$ 速率 $\times$ 時間）\quad 1', r'The spacing is doubled (same time interval; distance $=$ speed $\times$ time) \quad 1', '1')],
    **LL(tickerfig)))

# TSQ7 難：卡紙長度數據表
Ls7 = [10.0, 8.0, 6.0, 4.0, 2.0]
vs7 = [1.00 - 0.01 * L for L in Ls7]
ts7 = [sf(L / 100 / v, 3) for L, v in zip(Ls7, vs7)]
v10c = 0.100 / float(ts7[0])
v2c = 0.020 / float(ts7[4])
Q.append(sq(3,
    r'一輛小車每次都由斜面上同一位置靜止釋放，沿斜面滑下時速率愈來愈大。小車上先後裝上不同長度的卡紙（每張卡紙的後邊都在小車上同一位置），一個光閘放在斜面上的 G 點。下表記錄了各卡紙遮擋光束的時間。',
    r'A trolley is released from rest at the same position on a slope each time and its speed increases as it runs down. Cards of different lengths are mounted on the trolley in turn (the rear edge of every card is at the same position on the trolley), and a light gate is placed at point G on the slope. The table shows the time for which each card blocks the beam.',
    [P(2, 3, r'求用 10.0 cm 及 2.0 cm 卡紙時所得的速率。', r'Find the speeds obtained with the 10.0 cm card and with the 2.0 cm card.',
       r'$\dfrac{0.100}{%s}=%s$ %s \quad 1A\\$\dfrac{0.020}{%s}=%s$ %s \quad 1A' % (ts7[0], sf(v10c, 3), MS, ts7[4], sf(v2c, 3), MS),
       r'$\dfrac{0.100}{%s}=%s$ %s \quad 1A\\$\dfrac{0.020}{%s}=%s$ %s \quad 1A' % (ts7[0], sf(v10c, 3), MS, ts7[4], sf(v2c, 3), MS), '1A+1A'),
     P(2, 3, r'解釋為何卡紙愈長，所得的速率愈小。', r'Explain why the longer the card, the smaller the speed obtained.',
       r'所得的是卡紙遮擋光束期間的平均速率 \quad 1\\卡紙的後邊位置相同，每次計時都在後邊離開光束（小車在同一位置、同一速率）時結束；卡紙愈長，前邊愈早到達 G，開始遮擋光束時小車在斜面較高處、速率較小，所以這段時間的平均速率較小 \quad 1',
       r'The value obtained is the average speed while the card blocks the beam \quad 1\\The rear edge is at the same position, so timing always ends when the rear edge leaves the beam (trolley at the same position and speed); a longer card starts blocking the beam earlier, when the trolley is higher up the slope and slower, giving a smaller average speed \quad 1', '1+1'),
     P(1, 2, r'由數據估計卡紙後邊通過 G 時小車的瞬時速率。', r'From the data, estimate the instantaneous speed of the trolley when the rear edge of the card passes G.',
       r'約 1.0 %s（卡紙長度趨向零時速率的趨勢值）\quad 1' % MS, r'About 1.0 %s (the trend value as the card length tends to zero) \quad 1' % MS, '1'),
     P(1, 2, r'指出用非常短的卡紙的一個缺點。', r'State one disadvantage of using a very short card.',
       r'卡紙長度量度的百分誤差（及計時的百分誤差）較大 \quad 1', r'The percentage error in measuring the card length (and the time) becomes larger \quad 1', '1')],
    **tbl([('卡紙長度 / cm', [dp(L, 1) for L in Ls7]), ('遮擋時間 / s', ts7)],
          [('card length / cm', [dp(L, 1) for L in Ls7]), ('blocking time / s', ts7)], hw_zh=2.8, hw_en=3.2, cw=1.4)))

# TSQ8 易：頻閃照片附尺
xs8 = [4, 16, 28, 40, 52]
f8 = 8
v8 = 0.12 * f8
Q.append(sq(1,
    r'下圖是一輛在水平地面上移動的玩具車的頻閃照片，閃光頻率為 %d Hz。照片中的直尺以 cm 為單位，玩具車的影像以小球表示其位置。' % f8,
    r'The figure is a stroboscopic photograph of a toy car moving on level ground, taken with a flash frequency of %d Hz. The ruler in the photograph is in cm, and the position of the toy car is shown by the small balls.' % f8,
    [P(1, 1, r'由照片讀出相鄰兩個影像的距離。', r'Read from the photograph the distance between adjacent images.',
       r'12 cm \quad 1A', r'12 cm \quad 1A', '1A'),
     P(2, 3, r'求玩具車的速率。', r'Find the speed of the toy car.',
       r'時間間隔 $=\dfrac{1}{%d}=0.125$ s \quad 1M\\$v=\dfrac{0.12}{0.125}=%s$ %s \quad 1A' % (f8, sf(v8, 2), MS),
       r'Time interval $=\dfrac{1}{%d}=0.125$ s \quad 1M\\$v=\dfrac{0.12}{0.125}=%s$ %s \quad 1A' % (f8, sf(v8, 2), MS), '1M+1A'),
     P(1, 2, r'玩具車是否以勻速率運動？解釋你的答案。', r'Is the toy car moving at a uniform speed? Explain your answer.',
       r'是，相鄰影像的距離相同，即在相同時間內移動相同距離 \quad 1', r'Yes. Adjacent images are equally spaced, i.e. equal distances in equal times \quad 1', '1')],
    **LL(strobe, xs8, 0, 60, s=0.15, step=10, minor=2)))

# TSQ9 中：秒錶 vs 光閘（百分誤差）
pe9a = 0.2 / 0.60 * 100
pe9b = 0.2 / 3.0 * 100
Q.append(sq(2,
    r'一名學生用秒錶量度一個球由桌上記號 P 滾到記號 Q 所需的時間，PQ $=0.30$ m，量得 0.60 s。他按秒錶的反應時間引致的誤差約為 0.2 s。',
    r'A student uses a stop-watch to measure the time for a ball to roll from mark P to mark Q on a bench, PQ $=0.30$ m, and gets 0.60 s. The error due to his reaction time in operating the stop-watch is about 0.2 s.',
    [P(2, 2, r'求所量時間的百分誤差。', r'Find the percentage error of the time measured.',
       r'$\dfrac{0.2}{0.60}\times100%s$ \quad 1M\\$=%s%s$ \quad 1A' % (PC, sf(pe9a, 2), PC), r'$\dfrac{0.2}{0.60}\times100%s$ \quad 1M\\$=%s%s$ \quad 1A' % (PC, sf(pe9a, 2), PC), '1M+1A'),
     P(2, 3, r'建議如何用光閘代替秒錶量度這段時間，並解釋為何較好。', r'Suggest how light gates can be used instead of the stop-watch to measure this time, and explain why this is better.',
       r'在 P 及 Q 各放一個光閘（連接計時器），記錄球由遮擋 P 的光束至遮擋 Q 的光束的時間 \quad 1\\光閘自動計時，沒有反應時間的誤差 \quad 1',
       r'Place a light gate (connected to a timer) at each of P and Q and record the time from when the ball blocks the beam at P to when it blocks the beam at Q \quad 1\\The timing is automatic, so there is no reaction-time error \quad 1', '1+1'),
     P(1, 2, r'另一名學生改為用秒錶量度球滾過 1.50 m 所需的時間，量得 3.0 s。求這次量度的百分誤差。', r'Another student instead uses a stop-watch to time the ball over 1.50 m and gets 3.0 s. Find the percentage error of this measurement.',
       r'$\dfrac{0.2}{3.0}\times100%s=%s%s$ \quad 1A' % (PC, sf(pe9b, 2), PC), r'$\dfrac{0.2}{3.0}\times100%s=%s%s$ \quad 1A' % (PC, sf(pe9b, 2), PC), '1A')]))

# TSQ10 中：假設頻率錯誤
L10 = 12.5
v10a = L10 / 100 / (10 * 0.02)
f10r = 1 / (L10 / 100 / 10 / 0.50)
Q.append(sq(2,
    r'一名學生用一部打點計時器研究一輛以勻速率運動的小車，並假設計時器的頻率是 50 Hz。下圖顯示紙帶的一段，由第一點至最後一點共有 10 個間隔，長 12.5 cm。',
    r'A student studies a trolley moving at uniform speed with a ticker-tape timer, assuming that the frequency of the timer is 50 Hz. The figure shows part of the tape: there are 10 intervals from the first dot to the last, over a length of 12.5 cm.',
    [P(2, 3, r'根據他的假設，求小車的速率。', r'Using his assumption, find the speed of the trolley.',
       r'時間 $=10\times0.02=0.20$ s \quad 1M\\$v=\dfrac{0.125}{0.20}=%s$ %s \quad 1A' % (sf(v10a, 3), MS),
       r'Time $=10\times0.02=0.20$ s \quad 1M\\$v=\dfrac{0.125}{0.20}=%s$ %s \quad 1A' % (sf(v10a, 3), MS), '1M+1A'),
     P(2, 3, r'後來用光閘量得小車的實際速率是 0.50 %s。求這部打點計時器的實際頻率。' % MS, r'A light gate later shows that the actual speed of the trolley is 0.50 %s. Find the actual frequency of the timer.' % MS,
       r'每個間隔的時間 $=\dfrac{0.0125}{0.50}=0.025$ s \quad 1M\\頻率 $=\dfrac{1}{0.025}=%s$ Hz \quad 1A' % g(f10r),
       r'Time per interval $=\dfrac{0.0125}{0.50}=0.025$ s \quad 1M\\Frequency $=\dfrac{1}{0.025}=%s$ Hz \quad 1A' % g(f10r), '1M+1A'),
     P(2, 2, r'這個誤差屬於隨機誤差還是系統誤差？重複量度多次再取平均值能否減少這個誤差？', r'Is this error a random error or a systematic error? Can it be reduced by repeating the measurement and taking the average?',
       r'系統誤差 \quad 1\\不能，每次量度都偏大同一比例 \quad 1', r'Systematic error \quad 1\\No, every measurement is too large by the same proportion \quad 1', '1+1')],
    **LL(tape, [i * 1.25 for i in range(11)], s=0.75, dims=[(0, 10, '12.5 cm')])))

# =====================================================================
# timer：S（7）
# =====================================================================
Q.append(s(1, 2, 2,
    r'一輛小車拉着紙帶通過一部 50 Hz 的打點計時器。紙帶上某段 10 個間隔的長度是 7.4 cm。求小車在這段時間內的平均速率。',
    r'A trolley pulls a ticker tape through a 50 Hz ticker-tape timer. A part of the tape with 10 intervals is 7.4 cm long. Find the average speed of the trolley during this time.',
    r'$t=10\times0.02=0.20$ s \quad 1M\\$v=\dfrac{0.074}{0.20}=%s$ %s \quad 1A' % (sf(0.074 / 0.2, 2), MS),
    r'$t=10\times0.02=0.20$ s \quad 1M\\$v=\dfrac{0.074}{0.20}=%s$ %s \quad 1A' % (sf(0.074 / 0.2, 2), MS)))

Q.append(s(1, 2, 2,
    r'一輛小車上的卡紙長 2.5 cm。卡紙通過光閘時，計時器顯示 0.0125 s。求小車的速率。',
    r'A card on a trolley is 2.5 cm long. As the card passes a light gate, the timer shows 0.0125 s. Find the speed of the trolley.',
    r'$v=\dfrac{0.025}{0.0125}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(0.025 / 0.0125, 2), MS),
    r'$v=\dfrac{0.025}{0.0125}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(0.025 / 0.0125, 2), MS)))

vS3 = 0.048 * 25
Q.append(s(2, 3, 3,
    r'一張頻閃照片以 25 Hz 的閃光頻率拍攝一隻沿直線行走的機械烏龜，相鄰兩個影像相距 4.8 cm。求烏龜的速率，答案分別以 %s 及 %s 表示。' % (MS, KH),
    r'A stroboscopic photograph of a clockwork tortoise walking in a straight line is taken with a flash frequency of 25 Hz. Adjacent images are 4.8 cm apart. Find the speed of the tortoise in %s and in %s.' % (MS, KH),
    r'時間間隔 $=\dfrac{1}{25}=0.04$ s \quad 1M\\$v=\dfrac{0.048}{0.04}=%s$ %s \quad 1A\\$=%s\times3.6=%s$ %s \quad 1A' % (sf(vS3, 2), MS, sf(vS3, 2), sf(vS3 * 3.6, 2), KH),
    r'Time interval $=\dfrac{1}{25}=0.04$ s \quad 1M\\$v=\dfrac{0.048}{0.04}=%s$ %s \quad 1A\\$=%s\times3.6=%s$ %s \quad 1A' % (sf(vS3, 2), MS, sf(vS3, 2), sf(vS3 * 3.6, 2), KH)))

Q.append(s(2, 2, 3,
    r'一輛小車以 1.25 %s 的勻速率拉着紙帶通過一部 50 Hz 的打點計時器。求紙帶上連續 31 個點（包括首尾兩點）所佔的長度。' % MS,
    r'A trolley moving at a uniform speed of 1.25 %s pulls a ticker tape through a 50 Hz ticker-tape timer. Find the length of tape occupied by 31 consecutive dots (including the first and last).' % MS,
    r'30 個間隔，$t=30\times0.02=0.60$ s \quad 1M\\長度 $=1.25\times0.60=%s$ m \quad 1A' % sf(1.25 * 0.6, 2),
    r'30 intervals, $t=30\times0.02=0.60$ s \quad 1M\\Length $=1.25\times0.60=%s$ m \quad 1A' % sf(1.25 * 0.6, 2)))

Q.append(s(2, 2, 3,
    r'一輛小車以 0.64 %s 的速率通過光閘，計時器顯示卡紙遮擋光束 0.075 s。求卡紙的長度，答案以 cm 表示。' % MS,
    r'A trolley passes a light gate at 0.64 %s and the timer shows that the card blocks the beam for 0.075 s. Find the length of the card in cm.' % MS,
    r'長度 $=0.64\times0.075$ \quad 1M\\$=0.048$ m $=%s$ cm \quad 1A' % sf(0.64 * 0.075 * 100, 2),
    r'Length $=0.64\times0.075$ \quad 1M\\$=0.048$ m $=%s$ cm \quad 1A' % sf(0.64 * 0.075 * 100, 2)))

LS6 = [2.0, 2.6, 3.2]
vS6 = sum(LS6) / 100 / (15 * 0.02)
Q.append(s(2, 3, 3,
    r'一部 50 Hz 的打點計時器打出的紙帶由第 1 點至第 16 點剪成三段，每段 5 個間隔，長度依次為 2.0 cm、2.6 cm 及 3.2 cm。求小車由第 1 點至第 16 點的平均速率。',
    r'A ticker tape from a 50 Hz timer is cut from dot 1 to dot 16 into three strips of 5 intervals each. Their lengths are 2.0 cm, 2.6 cm and 3.2 cm in order. Find the average speed of the trolley from dot 1 to dot 16.',
    r'總距離 $=2.0+2.6+3.2=7.8$ cm \quad 1M\\時間 $=15\times0.02=0.30$ s \quad 1M\\平均速率 $=\dfrac{0.078}{0.30}=%s$ %s \quad 1A' % (sf(vS6, 2), MS),
    r'Total distance $=2.0+2.6+3.2=7.8$ cm \quad 1M\\Time $=15\times0.02=0.30$ s \quad 1M\\Average speed $=\dfrac{0.078}{0.30}=%s$ %s \quad 1A' % (sf(vS6, 2), MS)))

vS7 = 1.8 * 0.50 * 4
Q.append(s(3, 3, 3,
    r'一張頻閃照片以 4 Hz 的閃光頻率拍攝一名在跑道上跑步的學生。在照片上 1 cm 代表實際 0.50 m，而相鄰兩個影像相距 1.8 cm。求學生的速率，答案以 %s 表示。' % KH,
    r'A stroboscopic photograph of a student running on a track is taken with a flash frequency of 4 Hz. On the photograph 1 cm represents 0.50 m in reality, and adjacent images are 1.8 cm apart. Find the speed of the student in %s.' % KH,
    r'實際距離 $=1.8\times0.50=0.90$ m，時間間隔 $=\dfrac{1}{4}=0.25$ s \quad 1M\\$v=\dfrac{0.90}{0.25}=%s$ %s \quad 1M\\$=%s\times3.6=%s$ %s \quad 1A' % (sf(vS7, 2), MS, sf(vS7, 2), sf(vS7 * 3.6, 2), KH),
    r'Actual distance $=1.8\times0.50=0.90$ m, time interval $=\dfrac{1}{4}=0.25$ s \quad 1M\\$v=\dfrac{0.90}{0.25}=%s$ %s \quad 1M\\$=%s\times3.6=%s$ %s \quad 1A' % (sf(vS7, 2), MS, sf(vS7, 2), sf(vS7 * 3.6, 2), KH)))

# =====================================================================
# meas：MC（17）
# =====================================================================
T = 'meas'

# m1 中：用 1 m 尺多次量走廊
Q.append(mc(2,
    r'一名學生要量度一條約 9.8 m 長的走廊。以下哪一個原因最能解釋為何用一條 10 m 長的捲尺，比把一把 1 m 長的米尺沿地面連續放約 10 次更好？',
    r'A student wants to measure a corridor about 9.8 m long. Which of the following best explains why using a 10 m measuring tape is better than laying a 1 m metre rule along the floor about 10 times in succession?',
    ('每次移動米尺都會引入誤差，這些誤差會累積。', 'An error is introduced each time the metre rule is moved, and these errors add up.'),
    [('捲尺的最小刻度比米尺的小。', 'The smallest division of the tape is smaller than that of the metre rule.'),
     ('米尺只可以量度 1 m 以下的長度，不能量度走廊。', 'A metre rule can only measure lengths below 1 m, so it cannot measure the corridor.'),
     ('用捲尺量度時不會有任何誤差。', 'There is no error at all when a measuring tape is used.')],
    r'把米尺放約 10 次，每次都要對準上一次的終點，每次都有誤差，誤差會累積；捲尺只需讀首尾兩個讀數。捲尺與米尺的最小刻度通常都是 1 mm；任何量度都有誤差。',
    r'Laying the rule about 10 times means lining up with the previous end each time; each step adds an error and the errors accumulate, while the tape needs only two readings. Both usually have 1 mm divisions, and every measurement has some error.'))

# m2 易：16 次擺動求週期
t20, n20 = 28.8, 16
Q.append(mc(1,
    r'一名學生量得一個單擺擺動 %d 次所需的時間是 %s s。單擺的週期（擺動一次所需的時間）是多少？' % (n20, g(t20)),
    r'A student finds that a simple pendulum takes %s s to make %d oscillations. What is the period (time for one oscillation) of the pendulum?' % (g(t20), n20),
    sf(t20 / n20, 3) + ' s', [sf(n20 / t20, 3) + ' s', sf(t20 / (n20 - 1), 3) + ' s', sf(t20 / (n20 / 2), 3) + ' s'],
    r'週期 $=\dfrac{%s}{%d}=%s$ s。%s s 是 $\dfrac{%d}{%s}$（倒轉了）；%s s 誤用 %d 次；%s s 誤用 %d 次（以為一來一回算兩次擺動）。' % (g(t20), n20, sf(t20 / n20, 3), sf(n20 / t20, 3), n20, g(t20), sf(t20 / (n20 - 1), 3), n20 - 1, sf(t20 / (n20 / 2), 3), n20 // 2),
    r'Period $=\dfrac{%s}{%d}=%s$ s. %s s is $\dfrac{%d}{%s}$ (inverted); %s s uses %d oscillations; %s s uses %d (counting a to-and-fro motion as two oscillations).' % (g(t20), n20, sf(t20 / n20, 3), sf(n20 / t20, 3), n20, g(t20), sf(t20 / (n20 - 1), 3), n20 - 1, sf(t20 / (n20 / 2), 3), n20 // 2)))

# m3 難：逆向求最少擺動次數
Tm3, e3, p3 = 2.2, 0.2, 1.5
tmin3 = e3 / (p3 / 100)
N3 = math.ceil(tmin3 / Tm3)
Nw3 = int(round(e3 / (p3 / 1000) / Tm3))
assert N3 == 7 and Nw3 == 61
Q.append(mc(3,
    r'一個單擺的週期約為 %s s。用秒錶計時，反應時間引致的誤差約為 %s s。若要所量時間的百分誤差不多於 %s%s，最少要量度多少次擺動的時間？' % (g(Tm3), g(e3), g(p3), PC),
    r'The period of a simple pendulum is about %s s. When timing with a stop-watch, the error due to reaction time is about %s s. If the percentage error of the time measured is to be at most %s%s, what is the minimum number of oscillations that should be timed?' % (g(Tm3), g(e3), g(p3), PC),
    str(N3), [str(N3 - 1), str(int(tmin3)), str(Nw3)],
    r'所需時間 $\geq\dfrac{%s}{%s}=%s$ s，擺動次數 $\geq\dfrac{%s}{%s}=%s$，所以最少 %d 次。%d 次只有 $%d\times%s=%s$ s，百分誤差超過 %s%s；%d 是所需的時間（約 %s s），不是次數；%d 是把 %s%s 誤當作 %s%s。' % (g(e3), g(p3 / 100), sf(tmin3, 3), sf(tmin3, 3), g(Tm3), sf(tmin3 / Tm3, 3), N3, N3 - 1, N3 - 1, g(Tm3), g((N3 - 1) * Tm3), g(p3), PC, int(tmin3), sf(tmin3, 3), Nw3, g(p3), PC, g(p3 / 10), PC),
    r'Time needed $\geq\dfrac{%s}{%s}=%s$ s, so number of oscillations $\geq\dfrac{%s}{%s}=%s$, i.e. at least %d. %d oscillations give only $%d\times%s=%s$ s, so the error exceeds %s%s; %d is the time needed (about %s s), not a number of oscillations; %d takes %s%s as %s%s by mistake.' % (g(e3), g(p3 / 100), sf(tmin3, 3), sf(tmin3, 3), g(Tm3), sf(tmin3 / Tm3, 3), N3, N3 - 1, N3 - 1, g(Tm3), g((N3 - 1) * Tm3), g(p3), PC, int(tmin3), sf(tmin3, 3), Nw3, g(p3), PC, g(p3 / 10), PC)))

# m4 中：數據表求平均
r4 = [2.46, 2.51, 2.48, 2.47, 2.53]
m4 = sum(r4) / 5
Q.append(mc(2,
    r'一名學生五次量度一粒膠囊在一支盛滿油的量筒中下沉一段固定距離所需的時間，讀數如下表。以下哪一項是最恰當的結果？',
    r'A student measures five times the time for a capsule to sink a fixed distance in a measuring cylinder filled with oil. The readings are shown in the table. Which of the following is the most appropriate result?',
    dp(m4, 2) + ' s', [dp(m4, 3) + ' s', dp(m4, 1) + ' s', dp(sorted(r4)[2], 2) + ' s'],
    r'五個讀數接近，沒有異常值。平均值 $=\dfrac{%s}{5}=%s$ s，讀數記錄到 0.01 s，平均值也取到 0.01 s。%s s 多寫了一個無意義的位；%s s 少了一位；%s s 是中間的讀數，不是平均值。' % (dp(sum(r4), 2), dp(m4, 2), dp(m4, 3), dp(m4, 1), dp(sorted(r4)[2], 2)),
    r'The five readings are close; none is anomalous. Mean $=\dfrac{%s}{5}=%s$ s; the readings are to 0.01 s, so is the mean. %s s adds a meaningless digit; %s s drops one; %s s is the middle reading, not the mean.' % (dp(sum(r4), 2), dp(m4, 2), dp(m4, 3), dp(m4, 1), dp(sorted(r4)[2], 2)),
    **tbl([('次數', ['1', '2', '3', '4', '5']), ('時間 / s', [dp(x, 2) for x in r4])],
          [('trial', ['1', '2', '3', '4', '5']), ('time / s', [dp(x, 2) for x in r4])], hw_zh=1.8, hw_en=1.8, cw=1.1)))

# m5 易：秒錶歸零錯誤
Q.append(mc(1,
    r'一個有毛病的數字秒錶在歸零後顯示 0.15 s，而不是 0.00 s。一名學生歸零後用它量度一段時間，秒錶最後顯示 8.37 s。所量時間的正確值是多少？',
    r'A faulty digital stop-watch shows 0.15 s instead of 0.00 s after it is reset. A student resets it and uses it to time an event; the final reading is 8.37 s. What is the correct value of the time measured?',
    '8.22 s', ['8.52 s', '8.37 s', '8.07 s'],
    r'秒錶由 0.15 s 開始計時，每個讀數都多了 0.15 s（系統誤差）。正確值 $=8.37-0.15=8.22$ s。8.52 s 是誤加 0.15 s；8.37 s 沒有修正；8.07 s 減了兩次。',
    r'The watch starts counting from 0.15 s, so every reading is 0.15 s too large (a systematic error). Correct value $=8.37-0.15=8.22$ s. 8.52 s adds instead of subtracts; 8.37 s is uncorrected; 8.07 s subtracts twice.'))

# m6 中：視差判斷題
Q.append(mc(2,
    r'一名學生每次讀米尺的讀數時，眼睛都在刻度的左上方斜看。以下哪些陳述正確？\\(1) 這樣會引致系統誤差。\\(2) 多次量度再取平均值，可以消除這個誤差。\\(3) 讀數時把眼睛放在刻度的正上方，可以避免這個誤差。',
    r'Each time a student reads a metre rule, he looks at the scale obliquely from the upper left. Which of the following statements are correct?\\(1) This causes a systematic error.\\(2) Taking the average of many readings can remove this error.\\(3) Placing the eye directly above the mark when reading can avoid this error.',
    st('13'), [st('12'), st('23'), st('3')],
    r'每次都從同一方向斜看，讀數每次都偏向同一邊，屬系統誤差，(1) 正確；取平均值只能減少隨機誤差，(2) 錯誤；眼睛放在刻度正上方可避免視差，(3) 正確。',
    r'Looking from the same side every time shifts every reading the same way: a systematic error, so (1) is correct. Averaging only reduces random errors, so (2) is wrong. Looking from directly above avoids parallax, so (3) is correct.'))

# m7 中：一疊硬幣求厚度
h7 = 3.85
th7 = h7 / 20 * 10
Q.append(mc(2,
    r'一名學生用有 mm 刻度的直尺量得一疊 20 個相同硬幣的高度是 %s cm。以下哪一項以最恰當的有效數字表示一個硬幣的厚度？' % dp(h7, 2),
    r'Using a ruler with mm graduations, a student finds that a stack of 20 identical coins is %s cm high. Which of the following gives the thickness of one coin to the most appropriate number of significant figures?' % dp(h7, 2),
    sf(th7, 3) + ' mm', [dp(th7, 3) + ' mm', sf(th7 / 10, 3) + ' mm', sf(th7 * 10, 3) + ' mm'],
    r'厚度 $=\dfrac{%s}{20}=0.1925$ cm $=1.925$ mm。數據有 3 位有效數字，答案取 %s mm。%s mm 有 4 位有效數字；%s mm 把 cm 當作 mm；%s mm 單位換算錯誤。' % (dp(h7, 2), sf(th7, 3), dp(th7, 3), sf(th7 / 10, 3), sf(th7 * 10, 3)),
    r'Thickness $=\dfrac{%s}{20}=0.1925$ cm $=1.925$ mm. The data have 3 s.f., so the answer is %s mm. %s mm has 4 s.f.; %s mm treats cm as mm; %s mm is a unit-conversion slip.' % (dp(h7, 2), sf(th7, 3), dp(th7, 3), sf(th7 / 10, 3), sf(th7 * 10, 3))))

# m8 難：哪個量主導百分誤差
Q.append(mc(3,
    r'一名學生用米尺量得兩個記號相距 $1.50\pm0.01$ m，再用秒錶量得一個球滾過這段距離需時 $3.0\pm0.2$ s（誤差主要來自反應時間），從而求球的平均速率。以下哪一個做法最能減少所得速率的百分誤差？',
    r'A student measures the distance between two marks to be $1.50\pm0.01$ m with a metre rule, and uses a stop-watch to find that a ball takes $3.0\pm0.2$ s to roll this distance (the error is mainly due to reaction time). He then finds the average speed of the ball. Which of the following would best reduce the percentage error of the speed obtained?',
    ('把兩個記號的距離增加至 6.00 m', 'Increasing the distance between the marks to 6.00 m'),
    [('改用最小刻度較細的尺量度距離', 'Using a ruler with finer divisions to measure the distance'),
     ('改用可讀至 0.001 s 的秒錶', 'Using a stop-watch that reads to 0.001 s'),
     ('重複量度兩個記號之間的距離數次', 'Measuring the distance between the marks several times')],
    r'距離的百分誤差 $=\dfrac{0.01}{1.50}=0.67%s$，時間的百分誤差 $=\dfrac{0.2}{3.0}=6.7%s$，主要來自時間。增加距離令時間變長（約 12 s），反應時間的百分誤差降至約 1.7%s。改善量度距離的方法作用很小；秒錶讀得更細也不能減少反應時間的誤差。' % (PC, PC, PC),
    r'Percentage error of distance $=\dfrac{0.01}{1.50}=0.67%s$; of time $=\dfrac{0.2}{3.0}=6.7%s$, so time dominates. A longer distance gives a longer time (about 12 s), cutting the reaction-time percentage error to about 1.7%s. Improving the distance measurement helps little, and a finer stop-watch does not reduce reaction-time error.' % (PC, PC, PC)))

# m9 易：量度球的圓周
Q.append(mc(1,
    r'一名學生想直接量度一個籃球的圓周長度。以下哪一項儀器最適合？',
    r'A student wants to measure the circumference of a basketball directly. Which of the following instruments is the most suitable?',
    ('軟尺', 'A flexible tape measure'),
    [('米尺', 'A metre rule'), ('30 cm 直尺', 'A 30 cm ruler'), ('量角器', 'A protractor')],
    r'圓周是曲線，軟尺可以緊貼球面繞一圈直接讀數；米尺及直尺是硬的，不能沿曲面量度；量角器量角度。',
    r'The circumference is curved; a flexible tape can wrap around the ball and be read directly. Rigid rules cannot follow a curved surface, and a protractor measures angles.'))

# m10 中：兩個長度的百分誤差
Q.append(mc(2,
    r'用有 mm 刻度的直尺量度長度，估計誤差為 $\pm0.05$ cm。量度長 2.5 cm 的橡皮及長 25.0 cm 的書本，百分誤差分別約是多少？',
    r'When a length is measured with a ruler with mm graduations, the estimated error is $\pm0.05$ cm. What are the percentage errors in measuring an eraser 2.5 cm long and a book 25.0 cm long respectively?',
    ('2%s，0.2%s' % (PC, PC), '2%s, 0.2%s' % (PC, PC)),
    [('4%s，0.4%s' % (PC, PC), '4%s, 0.4%s' % (PC, PC)), ('0.2%s，2%s' % (PC, PC), '0.2%s, 2%s' % (PC, PC)), ('2%s，2%s' % (PC, PC), '2%s, 2%s' % (PC, PC))],
    r'$\dfrac{0.05}{2.5}\times100%s=2%s$；$\dfrac{0.05}{25.0}\times100%s=0.2%s$。量度的長度愈長，百分誤差愈小。4%s、0.4%s 誤用 0.1 cm 作誤差；其餘兩個答案次序錯或以為百分誤差不變。' % (PC, PC, PC, PC, PC, PC),
    r'$\dfrac{0.05}{2.5}\times100%s=2%s$; $\dfrac{0.05}{25.0}\times100%s=0.2%s$. The longer the length, the smaller the percentage error. 4%s and 0.4%s use 0.1 cm as the error; the others swap the order or assume the percentage error is the same.' % (PC, PC, PC, PC, PC, PC)))

# m11 中：面積的有效數字
A11 = 12.4 * 3.0
Q.append(mc(2,
    r'一名學生量得一張長方形卡紙長 12.4 cm、闊 3.0 cm。以下哪一項以最恰當的有效數字表示卡紙的面積？',
    r'A student measures a rectangular card to be 12.4 cm long and 3.0 cm wide. Which of the following gives the area of the card to the most appropriate number of significant figures?',
    sf(A11, 2) + r' cm$^2$', [sf(A11, 3) + r' cm$^2$', sf(A11, 4) + r' cm$^2$', sf(A11, 1) + r' cm$^2$'],
    r'$12.4\times3.0=%s$ cm$^2$。數據中最少的有效數字是 2 位（3.0），答案取 2 位：%s cm$^2$。其餘選項的有效數字太多或太少。' % (sf(A11, 3), sf(A11, 2)),
    r'$12.4\times3.0=%s$ cm$^2$. The least precise datum (3.0) has 2 s.f., so the answer is %s cm$^2$. The other options have too many or too few s.f.' % (sf(A11, 3), sf(A11, 2))))

# m12 中：逆向求紙張數目
Q.append(mc(2,
    r'一種紙張每張的厚度是 0.0118 cm。一名學生量得一疊這種紙的厚度是 2.36 cm。這疊紙約有多少張？',
    r'Each sheet of a kind of paper is 0.0118 cm thick. A student finds that a stack of this paper is 2.36 cm thick. About how many sheets are there in the stack?',
    str(round(2.36 / 0.0118)), [str(round(2.36 / 0.118)), str(round(2.36 / 0.00118)), '236'],
    r'張數 $=\dfrac{2.36}{0.0118}=%d$。%d 及 %d 是小數點位置錯誤；236 是把厚度的數字直接當作張數。' % (round(2.36 / 0.0118), round(2.36 / 0.118), round(2.36 / 0.00118)),
    r'Number of sheets $=\dfrac{2.36}{0.0118}=%d$. %d and %d come from misplacing the decimal point; 236 takes the thickness figure as the number of sheets.' % (round(2.36 / 0.0118), round(2.36 / 0.118), round(2.36 / 0.00118))))

# m13 中：精確與準確（數據表）
Q.append(mc(2,
    r'三名學生 A、B、C 各用秒錶量度一段準確為 10.00 s 的時間三次，結果如下表。哪一名學生的量度精確（讀數很接近）但不準確（偏離真實值）？',
    r'Three students A, B and C each use a stop-watch to time an interval of exactly 10.00 s three times. The results are shown in the table. Whose measurements are precise (readings close together) but not accurate (away from the true value)?',
    ('只有 A', 'A only'), [('只有 B', 'B only'), ('只有 C', 'C only'), ('A 和 C', 'A and C')],
    r'A 的讀數很接近（10.20–10.22 s）但都偏大約 0.21 s：精確但不準確。B 的平均值約 10.00 s 但讀數分散：準確但不精確。C 的讀數接近且接近 10.00 s：既精確又準確。',
    r"A's readings are close together (10.20–10.22 s) but all about 0.21 s too large: precise but not accurate. B's mean is about 10.00 s but the readings are spread out: accurate but not precise. C's are close together and near 10.00 s: both precise and accurate.",
    **tbl([('學生', ['讀數 1 / s', '讀數 2 / s', '讀數 3 / s']), ('A', ['10.21', '10.20', '10.22']), ('B', ['9.82', '10.15', '10.04']), ('C', ['9.99', '10.01', '10.00'])],
          [('student', ['reading 1 / s', 'reading 2 / s', 'reading 3 / s']), ('A', ['10.21', '10.20', '10.22']), ('B', ['9.82', '10.15', '10.04']), ('C', ['9.99', '10.01', '10.00'])], hw_zh=1.4, hw_en=1.6, cw=2.1)))

# m14 易：溫度計讀數（figlib）
Q.append(mc(1,
    r'下圖顯示一支溫度計的一部分，每小格代表 2 $^\circ$C。溫度計的讀數是多少？',
    r'The figure shows part of a thermometer; each small division represents 2 $^\circ$C. What is the reading of the thermometer?',
    r'87 $^\circ$C', [r'83.5 $^\circ$C', r'88 $^\circ$C', r'86 $^\circ$C'],
    r'液柱頂在 86 $^\circ$C 與 88 $^\circ$C 兩條刻度的中間，讀數是 87 $^\circ$C。83.5 $^\circ$C 是把每小格當作 1 $^\circ$C；88 $^\circ$C 及 86 $^\circ$C 只取了最近的刻度，沒有估計。',
    r'The top of the liquid column is halfway between the 86 $^\circ$C and 88 $^\circ$C marks, so the reading is 87 $^\circ$C. 83.5 $^\circ$C takes each division as 1 $^\circ$C; 88 $^\circ$C and 86 $^\circ$C just take a nearby mark without estimating.',
    fig=thermo_fig(80, 100, 87)))

# m15 難：數據表找出系統誤差後求速率
d15 = [1, 2, 3, 4]
v15, off15 = 2.5, 0.10
t15 = [d / v15 + off15 for d in d15]
Q.append(mc(3,
    r'一個球以勻速率滾過一條起點線。一名學生用秒錶量度球由起點線滾到不同距離的記號所需的時間，結果如下表。每個讀數都含有相同的系統誤差。球的速率是多少？',
    r'A ball rolls at a uniform speed past a start line. A student uses a stop-watch to measure the time for the ball to roll from the start line to marks at different distances. The results are shown in the table. Every reading contains the same systematic error. What is the speed of the ball?',
    sf(v15, 2) + ' ' + MS, [sf(1 / t15[0], 2) + ' ' + MS, sf(4 / t15[3], 3) + ' ' + MS, sf(sum(d / t for d, t in zip(d15, t15)) / 4, 2) + ' ' + MS],
    r'每多 1 m，時間都增加 0.40 s，所以速率 $=\dfrac{1}{0.40}=%s$ %s。每個讀數都多了 0.10 s（系統誤差），直接用 $\dfrac{d}{t}$ 會偏小：%s 用了第一組數據；%s 用了最後一組；%s 是四個 $\dfrac{d}{t}$ 的平均值。' % (sf(v15, 2), MS, sf(1 / t15[0], 2), sf(4 / t15[3], 3), sf(sum(d / t for d, t in zip(d15, t15)) / 4, 2)),
    r'Each extra 1 m adds 0.40 s, so speed $=\dfrac{1}{0.40}=%s$ %s. Every reading is 0.10 s too large (systematic error), so $\dfrac{d}{t}$ gives values too small: %s uses the first pair; %s uses the last pair; %s averages the four $\dfrac{d}{t}$ values.' % (sf(v15, 2), MS, sf(1 / t15[0], 2), sf(4 / t15[3], 3), sf(sum(d / t for d, t in zip(d15, t15)) / 4, 2)),
    **tbl([('距離 / m', [str(d) for d in d15]), ('時間 / s', [dp(t, 2) for t in t15])],
          [('distance / m', [str(d) for d in d15]), ('time / s', [dp(t, 2) for t in t15])], hw_zh=2.0, hw_en=2.4, cw=1.2)))

# m16 易：步行速率減少誤差
Q.append(mc(1,
    r'一名學生用秒錶及捲尺量度自己的步行速率。以下哪一個做法最能減少反應時間對結果的影響？',
    r'A student measures his walking speed with a stop-watch and a measuring tape. Which of the following would best reduce the effect of reaction time on the result?',
    ('量度步行一段較長距離（例如 50 m）所需的時間', 'Timing the walk over a longer distance (e.g. 50 m)'),
    [('改用可讀至 0.001 s 的秒錶', 'Using a stop-watch that reads to 0.001 s'),
     ('步行得愈快愈好', 'Walking as fast as possible'),
     ('改用 30 cm 直尺量度距離', 'Using a 30 cm ruler to measure the distance')],
    r'反應時間的誤差大致固定（約 0.2 s），量度的時間愈長，百分誤差愈小。秒錶讀得更細不能減少反應時間；走快會令時間縮短，百分誤差更大；用短尺量長距離反而增加誤差。',
    r'The reaction-time error is roughly fixed (about 0.2 s), so a longer time gives a smaller percentage error. A finer stop-watch does not reduce reaction time; walking faster shortens the time and increases the percentage error; a short ruler adds error to the distance.'))

# m17 中：有效數字判斷題
Q.append(mc(2,
    r'以下哪些數值有 3 位有效數字？\\(1) $3.00\times10^{2}$ m\\(2) 0.0300 kg\\(3) 0.003 s',
    r'Which of the following values have 3 significant figures?\\(1) $3.00\times10^{2}$ m\\(2) 0.0300 kg\\(3) 0.003 s',
    st('12'), [st('1'), st('13'), st('123')],
    r'(1) 3.00 有 3 位；(2) 前面的 0 不計，3、0、0 共 3 位；(3) 只有 1 位（3）。',
    r'(1) 3.00 has 3 s.f.; (2) leading zeros do not count, leaving 3, 0, 0: 3 s.f.; (3) has only 1 s.f. (the 3).'))


def coilfig(L, n=30, w=3.6):
    """鉛筆上緊密繞 n 圈的幼銅線，標出線圈總長度。"""
    t = {'zh': ('鉛筆', '%d 圈' % n), 'en': ('pencil', '%d turns' % n)}[L]
    b = PIC + r'\draw[thick,fill=gray!10] (0,0) rectangle (7.0,0.7);'
    b += r'\draw[thick,fill=gray!30] (7.0,0) -- (7.8,0.35) -- (7.0,0.7);'
    x0 = 1.6
    dx = w / n
    for i in range(n):
        x = x0 + i * dx
        b += r'\draw[line width=0.9pt] (%.3f,-0.04) -- (%.3f,0.74);' % (x + dx * 0.5, x + dx * 0.5 + 0.0)
    b += dimh(x0 + dx * 0.5, x0 + dx * (n - 0.5), 1.1, '1.85 cm', 'above')
    b += r'\node[below,inner sep=3pt] at (%.3f,0) {%s};' % (x0 + w / 2, t[1])
    b += r'\node[right,inner sep=3pt] at (7.8,0.35) {%s};' % t[0]
    return b + END


# =====================================================================
# meas：SQ（10）
# =====================================================================
T = 'meas'

# MSQ1 易：單擺數據表
r1 = [32.4, 32.8, 32.6]
mn1 = sum(r1) / 3
Q.append(sq(1,
    r'一名學生量度一個單擺擺動 20 次所需的時間，重複三次，結果如下表。',
    r'A student measures the time for a simple pendulum to make 20 oscillations, three times. The results are shown in the table.',
    [P(1, 2, r'求 20 次擺動所需時間的平均值。', r'Find the mean time for 20 oscillations.',
       r'$\dfrac{32.4+32.8+32.6}{3}=%s$ s \quad 1A' % dp(mn1, 1), r'$\dfrac{32.4+32.8+32.6}{3}=%s$ s \quad 1A' % dp(mn1, 1), '1A'),
     P(1, 2, r'求單擺的週期。', r'Find the period of the pendulum.',
       r'$\dfrac{%s}{20}=%s$ s \quad 1A' % (dp(mn1, 1), sf(mn1 / 20, 3)), r'$\dfrac{%s}{20}=%s$ s \quad 1A' % (dp(mn1, 1), sf(mn1 / 20, 3)), '1A'),
     P(2, 3, r'解釋為何量度 20 次擺動的時間，而不是只量度 1 次擺動的時間。', r'Explain why the time for 20 oscillations is measured instead of the time for 1 oscillation.',
       r'反應時間引致的誤差大致固定（約 0.2 s）\quad 1\\量度的時間較長，百分誤差較小 \quad 1', r'The reaction-time error is roughly fixed (about 0.2 s) \quad 1\\A longer time measured gives a smaller percentage error \quad 1', '1+1')],
    **tbl([('次數', ['1', '2', '3']), ('20 次擺動的時間 / s', [dp(x, 1) for x in r1])],
          [('trial', ['1', '2', '3']), ('time for 20 oscillations / s', [dp(x, 1) for x in r1])], hw_zh=3.6, hw_en=4.6, cw=1.2)))

# MSQ2 中：繞線量直徑
dia2 = 1.85 / 30 * 10
pe2 = 0.05 / 1.85 * 100
Q.append(sq(2,
    r'一名學生想量度一條幼銅線的直徑。他把銅線緊密地在一支鉛筆上繞 30 圈，然後用有 mm 刻度的直尺量得線圈的總長度是 1.85 cm，如下圖所示。',
    r'A student wants to measure the diameter of a thin copper wire. He winds the wire closely 30 turns around a pencil and finds with a ruler with mm graduations that the total length of the coil is 1.85 cm, as shown.',
    [P(2, 3, r'求銅線的直徑，答案以 mm 表示。', r'Find the diameter of the wire in mm.',
       r'$\dfrac{1.85}{30}$ \quad 1M\\$=0.0617$ cm $=%s$ mm \quad 1A' % sf(dia2, 3), r'$\dfrac{1.85}{30}$ \quad 1M\\$=0.0617$ cm $=%s$ mm \quad 1A' % sf(dia2, 3), '1M+1A'),
     P(1, 2, r'為何不直接用直尺量度一條銅線的直徑？', r'Why is the diameter of the wire not measured directly with the ruler?',
       r'直徑（約 0.6 mm）小於直尺的最小刻度，百分誤差很大 \quad 1', r'The diameter (about 0.6 mm) is smaller than the smallest division of the ruler, so the percentage error would be very large \quad 1', '1'),
     P(1, 2, r'解釋為何繞線時各圈之間不可以有空隙。', r'Explain why there must be no gaps between the turns.',
       r'空隙會令線圈總長度增加，所得的直徑會偏大 \quad 1', r'Gaps would add to the total length of the coil, so the diameter obtained would be too large \quad 1', '1'),
     P(2, 2, r'直尺讀數的估計誤差為 $\pm0.05$ cm。求線圈長度的百分誤差。', r'The estimated error of a ruler reading is $\pm0.05$ cm. Find the percentage error in the length of the coil.',
       r'$\dfrac{0.05}{1.85}\times100%s$ \quad 1M\\$=%s%s$ \quad 1A' % (PC, sf(pe2, 2), PC), r'$\dfrac{0.05}{1.85}\times100%s$ \quad 1M\\$=%s%s$ \quad 1A' % (PC, sf(pe2, 2), PC), '1M+1A')],
    **LL(coilfig)))

# MSQ3 中：數據表、異常值、速率、百分誤差
r3 = [3.12, 3.08, 3.65, 3.10, 3.14]
good3 = [x for x in r3 if x != 3.65]
mn3 = sum(good3) / 4
v3 = 2.00 / mn3
pe3 = 0.2 / mn3 * 100
Q.append(sq(2,
    r'一名學生用秒錶量度一輛電動玩具車在水平地面上以勻速率行駛 2.00 m 所需的時間，五次的讀數如下表。反應時間引致的誤差約為 0.2 s。',
    r'A student uses a stop-watch to time an electric toy car travelling 2.00 m at uniform speed on level ground. The five readings are shown in the table. The error due to reaction time is about 0.2 s.',
    [P(1, 2, r'指出哪一個讀數應該剔除，並說明原因。', r'State which reading should be discarded and give the reason.',
       r'3.65 s，它與其他讀數相差很遠（異常值）\quad 1', r'3.65 s: it differs greatly from the others (an anomalous reading) \quad 1', '1'),
     P(1, 2, r'求餘下讀數的平均值。', r'Find the mean of the remaining readings.',
       r'$\dfrac{3.12+3.08+3.10+3.14}{4}=%s$ s \quad 1A' % dp(mn3, 2), r'$\dfrac{3.12+3.08+3.10+3.14}{4}=%s$ s \quad 1A' % dp(mn3, 2), '1A'),
     P(2, 3, r'求玩具車的速率。', r'Find the speed of the toy car.',
       r'$v=\dfrac{2.00}{%s}$ \quad 1M\\$=%s$ %s \quad 1A' % (dp(mn3, 2), sf(v3, 3), MS), r'$v=\dfrac{2.00}{%s}$ \quad 1M\\$=%s$ %s \quad 1A' % (dp(mn3, 2), sf(v3, 3), MS), '1M+1A'),
     P(2, 2, r'求時間量度的百分誤差。', r'Find the percentage error of the time measurement.',
       r'$\dfrac{0.2}{%s}\times100%s$ \quad 1M\\$=%s%s$ \quad 1A' % (dp(mn3, 2), PC, sf(pe3, 2), PC), r'$\dfrac{0.2}{%s}\times100%s$ \quad 1M\\$=%s%s$ \quad 1A' % (dp(mn3, 2), PC, sf(pe3, 2), PC), '1M+1A')],
    **tbl([('次數', ['1', '2', '3', '4', '5']), ('時間 / s', [dp(x, 2) for x in r3])],
          [('trial', ['1', '2', '3', '4', '5']), ('time / s', [dp(x, 2) for x in r3])], hw_zh=1.8, hw_en=1.8, cw=1.1)))

# MSQ4 易：直尺讀數附圖
a4, b4 = 1.50, 7.25
Q.append(sq(1,
    r'一名學生用一把有 mm 刻度的直尺量度一塊金屬片的長度，如下圖所示。',
    r'A student measures the length of a metal strip with a ruler with mm graduations, as shown.',
    [P(2, 2, r'寫出金屬片左端及右端的讀數。', r'Write down the readings at the left end and the right end of the strip.',
       r'左端：%s cm \quad 1\\右端：%s cm（估計到 0.05 cm 均可）\quad 1' % (dp(a4, 2), dp(b4, 2)), r'Left end: %s cm \quad 1\\Right end: %s cm (estimated to 0.05 cm) \quad 1' % (dp(a4, 2), dp(b4, 2)), '1+1'),
     P(1, 1, r'求金屬片的長度。', r'Find the length of the strip.',
       r'$%s-%s=%s$ cm \quad 1A' % (dp(b4, 2), dp(a4, 2), dp(b4 - a4, 2)), r'$%s-%s=%s$ cm \quad 1A' % (dp(b4, 2), dp(a4, 2), dp(b4 - a4, 2)), '1A'),
     P(2, 2, r'另一名學生把長度記錄為 %s cm。解釋為何 %s cm 是較恰當的記錄。' % (dp(b4 - a4, 1), dp(b4 - a4, 2)), r'Another student records the length as %s cm. Explain why %s cm is a more appropriate record.' % (dp(b4 - a4, 1), dp(b4 - a4, 2)),
       r'直尺的最小刻度是 0.1 cm，讀數可估計至 0.01 cm（多一位估計位）\quad 1\\%s cm 捨去了估計位，未能反映量度的精確度 \quad 1' % dp(b4 - a4, 1), r'The smallest division of the rule is 0.1 cm, so readings can be estimated to 0.01 cm (one estimated digit) \quad 1\\%s cm drops the estimated digit and does not show the precision of the measurement \quad 1' % dp(b4 - a4, 1), '1+1')],
    fig=mmruler(1, 8, objs=[(a4, b4, 0.5)])))

# MSQ5 中：磨損直尺的系統誤差
r5 = [45.62, 45.58, 45.60, 45.64]
mn5 = sum(r5) / 4
Q.append(sq(2,
    r'一名學生用一把直尺量度一張書桌的闊度，把直尺的端點對準書桌的一邊，讀出另一邊的讀數，四次結果如下表。後來他發現直尺的端點已磨損了 0.30 cm（端點其實在 0.30 cm 的位置，零刻度已磨掉），而每次讀數都由端點開始量度。',
    r'A student measures the width of a desk with a ruler, placing the end of the ruler at one edge of the desk and reading the scale at the other edge. The four results are shown in the table. He later finds that the end of the ruler is worn by 0.30 cm (the end is actually at the 0.30 cm position and the zero mark is worn away), and every reading was taken from this end.',
    [P(1, 2, r'求四個讀數的平均值。', r'Find the mean of the four readings.',
       r'$%s$ cm \quad 1A' % dp(mn5, 2), r'$%s$ cm \quad 1A' % dp(mn5, 2), '1A'),
     P(2, 2, r'這是哪一類誤差？取平均值能否減少這個誤差？', r'What type of error is this? Can taking the mean reduce this error?',
       r'系統誤差 \quad 1\\不能，每個讀數都偏大 0.30 cm \quad 1', r'Systematic error \quad 1\\No, every reading is 0.30 cm too large \quad 1', '1+1'),
     P(1, 2, r'求書桌闊度的正確值。', r'Find the correct width of the desk.',
       r'$%s-0.30=%s$ cm \quad 1A' % (dp(mn5, 2), dp(mn5 - 0.30, 2)), r'$%s-0.30=%s$ cm \quad 1A' % (dp(mn5, 2), dp(mn5 - 0.30, 2)), '1A'),
     P(1, 2, r'建議一個用這把直尺量度的較好方法。', r'Suggest a better way to measure with this ruler.',
       r'以清楚的刻度（例如 10.00 cm）對準書桌的一邊，把兩邊讀數相減 \quad 1', r'Align a clear mark (e.g. 10.00 cm) with one edge of the desk and subtract the two readings \quad 1', '1')],
    **tbl([('次數', ['1', '2', '3', '4']), ('讀數 / cm', [dp(x, 2) for x in r5])],
          [('trial', ['1', '2', '3', '4']), ('reading / cm', [dp(x, 2) for x in r5])], hw_zh=1.8, hw_en=2.2, cw=1.3)))

# MSQ6 難：逆向求擺動次數、評論建議
T6, e6, p6 = 0.8, 0.3, 2
tm6 = e6 / (p6 / 100)
N6 = math.ceil(tm6 / T6)
Q.append(sq(3,
    r'一個單擺的週期約為 %s s。一名學生用秒錶計時，開始及停止秒錶的反應時間合共引致約 %s s 的誤差。他希望所量時間的百分誤差不多於 %d%s。' % (g(T6), g(e6), p6, PC),
    r'The period of a simple pendulum is about %s s. A student times it with a stop-watch; the reaction times in starting and stopping the watch together cause an error of about %s s. He wants the percentage error of the time measured to be at most %d%s.' % (g(T6), g(e6), p6, PC),
    [P(2, 2, r'求他最少要量度多長的時間。', r'Find the minimum time he must measure.',
       r'$\dfrac{%s}{t}\leq0.02$ \quad 1M\\$t\geq%s$ s \quad 1A' % (g(e6), g(tm6)), r'$\dfrac{%s}{t}\leq0.02$ \quad 1M\\$t\geq%s$ s \quad 1A' % (g(e6), g(tm6)), '1M+1A'),
     P(2, 2, r'他最少要量度多少次擺動的時間？', r'What is the minimum number of oscillations he must time?',
       r'$\dfrac{%s}{%s}=%s$ \quad 1M\\最少 %d 次 \quad 1A' % (g(tm6), g(T6), g(tm6 / T6), N6), r'$\dfrac{%s}{%s}=%s$ \quad 1M\\At least %d oscillations \quad 1A' % (g(tm6), g(T6), g(tm6 / T6), N6), '1M+1A'),
     P(2, 3, r'另一名學生建議只量度 5 次擺動，但改用可讀至 0.001 s 的秒錶。評論這個建議。', r'Another student suggests timing only 5 oscillations but using a stop-watch that reads to 0.001 s. Comment on this suggestion.',
       r'這個建議不好：主要的誤差來自反應時間（約 0.3 s），不是秒錶的讀數精確度 \quad 1\\5 次擺動只約 4 s，百分誤差約 7.5%s，遠大於 2%s \quad 1' % (PC, PC),
       r'Not a good suggestion: the main error comes from reaction time (about 0.3 s), not the resolution of the watch \quad 1\\5 oscillations take only about 4 s, giving about 7.5%s error, far more than 2%s \quad 1' % (PC, PC), '1+1')]))

# MSQ7 中：電子秤量多粒鋼珠
m40 = 34.6
Q.append(sq(2,
    r'一名學生用一個可讀至 0.1 g 的電子秤量度一粒小鋼珠的質量。只放一粒鋼珠時讀數是 0.9 g；放 40 粒相同的鋼珠時，讀數如下圖所示。讀數的估計誤差是 $\pm0.05$ g。',
    r'A student uses an electronic balance reading to 0.1 g to measure the mass of a small steel ball. With one ball the reading is 0.9 g; with 40 identical balls the reading is as shown. The estimated error of a reading is $\pm0.05$ g.',
    [P(2, 2, r'由 40 粒鋼珠的讀數求一粒鋼珠的質量。', r'Find the mass of one ball from the reading for 40 balls.',
       r'$\dfrac{34.6}{40}$ \quad 1M\\$=%s$ g \quad 1A' % sf(m40 / 40, 3), r'$\dfrac{34.6}{40}$ \quad 1M\\$=%s$ g \quad 1A' % sf(m40 / 40, 3), '1M+1A'),
     P(2, 3, r'分別求量度 1 粒及 40 粒鋼珠時讀數的百分誤差。', r'Find the percentage error of the reading for 1 ball and for 40 balls.',
       r'1 粒：$\dfrac{0.05}{0.9}\times100%s=%s%s$ \quad 1A\\40 粒：$\dfrac{0.05}{34.6}\times100%s=%s%s$ \quad 1A' % (PC, sf(0.05 / 0.9 * 100, 2), PC, PC, sf(0.05 / 34.6 * 100, 2), PC),
       r'1 ball: $\dfrac{0.05}{0.9}\times100%s=%s%s$ \quad 1A\\40 balls: $\dfrac{0.05}{34.6}\times100%s=%s%s$ \quad 1A' % (PC, sf(0.05 / 0.9 * 100, 2), PC, PC, sf(0.05 / 34.6 * 100, 2), PC), '1A+1A'),
     P(1, 2, r'寫出這個方法所作的一個假設。', r'State one assumption made in this method.',
       r'所有鋼珠的質量都相同 \quad 1', r'All the balls have the same mass \quad 1', '1')],
    fig_zh=balance('34.6 g', '40 粒鋼珠'), fig_en=balance('34.6 g', '40 balls')))

# MSQ8 中：路段計時
t8m = 7.60
v8m = 100 / t8m
Q.append(sq(2,
    r'一名學生站在路旁，用秒錶量度一輛汽車駛過一段 100 m 長的直路所需的時間，量得 %s s。他的反應時間引致的誤差約為 0.3 s。' % dp(t8m, 2),
    r'A student standing by a road uses a stop-watch to time a car travelling along a 100 m straight section of the road, and gets %s s. The error due to his reaction time is about 0.3 s.' % dp(t8m, 2),
    [P(2, 3, r'求汽車的平均速率，答案分別以 %s 及 %s 表示。' % (MS, KH), r'Find the average speed of the car in %s and in %s.' % (MS, KH),
       r'$\dfrac{100}{%s}=%s$ %s \quad 1A\\$\dfrac{100}{%s}\times3.6=%s$ %s \quad 1A' % (dp(t8m, 2), sf(v8m, 3), MS, dp(t8m, 2), sf(v8m * 3.6, 3), KH),
       r'$\dfrac{100}{%s}=%s$ %s \quad 1A\\$\dfrac{100}{%s}\times3.6=%s$ %s \quad 1A' % (dp(t8m, 2), sf(v8m, 3), MS, dp(t8m, 2), sf(v8m * 3.6, 3), KH), '1A+1A'),
     P(2, 2, r'求時間量度的百分誤差。', r'Find the percentage error of the time measurement.',
       r'$\dfrac{0.3}{%s}\times100%s$ \quad 1M\\$=%s%s$ \quad 1A' % (dp(t8m, 2), PC, sf(0.3 / t8m * 100, 2), PC), r'$\dfrac{0.3}{%s}\times100%s$ \quad 1M\\$=%s%s$ \quad 1A' % (dp(t8m, 2), PC, sf(0.3 / t8m * 100, 2), PC), '1M+1A'),
     P(1, 2, r'建議一個減少這個百分誤差的方法。', r'Suggest a way to reduce this percentage error.',
       r'量度較長路段（例如 500 m）的時間；或在路段兩端由兩名同學看見汽車到達時揮旗示意（或用自動計時器材）\quad 1', r'Time the car over a longer section (e.g. 500 m), or use automatic timing at both ends \quad 1', '1')]))

# MSQ9 易：有效數字與科學記數法
l9, w9 = 64.5, 42.0
Q.append(sq(1,
    r'一名學生用捲尺量得一個長方形球場長 %s m、闊 %s m。' % (dp(l9, 1), dp(w9, 1)),
    r'A student uses a measuring tape to find that a rectangular pitch is %s m long and %s m wide.' % (dp(l9, 1), dp(w9, 1)),
    [P(1, 1, r'讀數 %s m 有多少位有效數字？' % dp(w9, 1), r'How many significant figures does the reading %s m have?' % dp(w9, 1),
       r'3 位 \quad 1A', r'3 \quad 1A', '1A'),
     P(2, 2, r'求球場的面積，答案取 3 位有效數字並以科學記數法表示。', r'Find the area of the pitch to 3 significant figures, in scientific notation.',
       r'$%s\times%s=%s$ m$^2$ \quad 1M\\$=2.71\times10^{3}$ m$^2$ \quad 1A' % (dp(l9, 1), dp(w9, 1), dp(l9 * w9, 0)),
       r'$%s\times%s=%s$ m$^2$ \quad 1M\\$=2.71\times10^{3}$ m$^2$ \quad 1A' % (dp(l9, 1), dp(w9, 1), dp(l9 * w9, 0)), '1M+1A'),
     P(1, 1, r'求球場的周界長度。', r'Find the perimeter of the pitch.',
       r'$2\times(%s+%s)=%s$ m \quad 1A' % (dp(l9, 1), dp(w9, 1), sf(2 * (l9 + w9), 3)), r'$2\times(%s+%s)=%s$ m \quad 1A' % (dp(l9, 1), dp(w9, 1), sf(2 * (l9 + w9), 3)), '1A')]))

# MSQ10 中：數據表分析系統誤差
d10 = [2, 4, 6, 8]
v10m, off10 = 2.5, 0.15
t10m = [d / v10m + off10 for d in d10]
Q.append(sq(2,
    r'一部玩具車以勻速率駛過起點線。一名學生用秒錶量度玩具車由起點線駛到不同距離所需的時間，結果如下表。他發現每個讀數都含有相同的系統誤差。',
    r'A toy car passes a start line at a uniform speed. A student uses a stop-watch to measure the time for the car to travel from the start line to different distances. The results are shown in the table. He finds that every reading contains the same systematic error.',
    [P(2, 3, r'由表中數據，求玩具車的速率。', r'Using the data in the table, find the speed of the toy car.',
       r'每多行 2 m，時間增加 $%s-%s=0.80$ s \quad 1M\\$v=\dfrac{2}{0.80}=%s$ %s \quad 1A' % (dp(t10m[1], 2), dp(t10m[0], 2), sf(v10m, 2), MS),
       r'Each extra 2 m adds $%s-%s=0.80$ s \quad 1M\\$v=\dfrac{2}{0.80}=%s$ %s \quad 1A' % (dp(t10m[1], 2), dp(t10m[0], 2), sf(v10m, 2), MS), '1M+1A'),
     P(2, 2, r'求每個讀數所含的系統誤差。', r'Find the systematic error in each reading.',
       r'行 2 m 實際需時 $\dfrac{2}{%s}=0.80$ s \quad 1M\\誤差 $=%s-0.80=%s$ s（讀數偏大）\quad 1A' % (sf(v10m, 2), dp(t10m[0], 2), dp(off10, 2)),
       r'2 m actually takes $\dfrac{2}{%s}=0.80$ s \quad 1M\\Error $=%s-0.80=%s$ s (readings too large) \quad 1A' % (sf(v10m, 2), dp(t10m[0], 2), dp(off10, 2)), '1M+1A'),
     P(2, 3, r'另一名學生直接用 $\dfrac{8}{%s}$ 計算速率。指出他所得的值與 (a) 的答案的分別，並解釋原因。' % dp(t10m[3], 2), r'Another student calculates the speed directly as $\dfrac{8}{%s}$. State how his value differs from the answer to (a) and explain why.' % dp(t10m[3], 2),
       r'他得出 %s %s，比 (a) 的答案小 \quad 1\\他所用的時間包含了 %s s 的系統誤差（偏大）；用時間的差可抵銷系統誤差 \quad 1' % (sf(8 / t10m[3], 3), MS, dp(off10, 2)),
       r'He gets %s %s, smaller than the answer to (a) \quad 1\\His time includes the %s s systematic error (too large); using differences in time cancels the systematic error \quad 1' % (sf(8 / t10m[3], 3), MS, dp(off10, 2)), '1+1')],
    **tbl([('距離 / m', [str(d) for d in d10]), ('時間 / s', [dp(t, 2) for t in t10m])],
          [('distance / m', [str(d) for d in d10]), ('time / s', [dp(t, 2) for t in t10m])], hw_zh=2.0, hw_en=2.4, cw=1.2)))

# =====================================================================
# meas：S（7）
# =====================================================================
Q.append(s(1, 2, 2,
    r'一個單擺擺動 25 次需時 42.5 s。求單擺的週期。', r'A simple pendulum takes 42.5 s to make 25 oscillations. Find its period.',
    r'$T=\dfrac{42.5}{25}$ \quad 1M\\$=%s$ s \quad 1A' % sf(42.5 / 25, 3), r'$T=\dfrac{42.5}{25}$ \quad 1M\\$=%s$ s \quad 1A' % sf(42.5 / 25, 3)))

Q.append(s(1, 2, 2,
    r'用有 mm 刻度的直尺量得一支鉛筆長 12.5 cm，估計誤差為 $\pm0.05$ cm。求百分誤差。', r'A pencil is measured to be 12.5 cm long with a ruler with mm graduations; the estimated error is $\pm0.05$ cm. Find the percentage error.',
    r'$\dfrac{0.05}{12.5}\times100%s$ \quad 1M\\$=%s%s$ \quad 1A' % (PC, sf(0.4, 1), PC), r'$\dfrac{0.05}{12.5}\times100%s$ \quad 1M\\$=%s%s$ \quad 1A' % (PC, sf(0.4, 1), PC)))

Q.append(s(2, 2, 3,
    r'一疊 50 張相同的咭片高 1.6 cm。求一張咭片的厚度，答案以 mm 表示。', r'A stack of 50 identical cards is 1.6 cm high. Find the thickness of one card in mm.',
    r'$\dfrac{1.6}{50}=0.032$ cm \quad 1M\\$=%s$ mm \quad 1A' % sf(0.32, 2), r'$\dfrac{1.6}{50}=0.032$ cm \quad 1M\\$=%s$ mm \quad 1A' % sf(0.32, 2)))

Q.append(s(2, 2, 3,
    r'用秒錶計時，反應時間引致的誤差約為 0.25 s。若要時間量度的百分誤差不多於 2%s，最少要量度多長的時間？' % PC,
    r'When timing with a stop-watch, the error due to reaction time is about 0.25 s. What is the minimum time that must be measured for the percentage error to be at most 2%s?' % PC,
    r'$\dfrac{0.25}{t}\leq0.02$ \quad 1M\\$t\geq%s$ s \quad 1A' % g(0.25 / 0.02), r'$\dfrac{0.25}{t}\leq0.02$ \quad 1M\\$t\geq%s$ s \quad 1A' % g(0.25 / 0.02)))

Q.append(s(2, 2, 3,
    r'一個電子秤的秤盤上沒有物件時讀數是 $-0.3$ g。把一個蘋果放在秤盤上，讀數是 152.6 g。求蘋果的正確質量。', r'An electronic balance reads $-0.3$ g with nothing on its pan. With an apple on the pan, the reading is 152.6 g. Find the correct mass of the apple.',
    r'正確質量 $=152.6-(-0.3)$ \quad 1M\\$=%s$ g \quad 1A' % dp(152.9, 1), r'Correct mass $=152.6-(-0.3)$ \quad 1M\\$=%s$ g \quad 1A' % dp(152.9, 1)))

Lmin6 = 0.05 / 0.02
N6s = math.ceil(Lmin6 / 0.05)
Q.append(s(3, 3, 3,
    r'一條幼線的直徑約為 0.5 mm。把它緊密地繞在鉛筆上，用估計誤差為 $\pm0.05$ cm 的直尺量度線圈長度。若要長度的百分誤差不多於 2%s，最少要繞多少圈？' % PC,
    r'A thin thread has a diameter of about 0.5 mm. It is wound closely around a pencil and the coil length is measured with a ruler whose estimated error is $\pm0.05$ cm. What is the minimum number of turns for the percentage error of the length to be at most 2%s?' % PC,
    r'$\dfrac{0.05}{L}\leq0.02$，$L\geq%s$ cm \quad 1M\\每圈 0.5 mm $=0.05$ cm \quad 1M\\圈數 $\geq\dfrac{%s}{0.05}=%d$ \quad 1A' % (g(Lmin6), g(Lmin6), N6s),
    r'$\dfrac{0.05}{L}\leq0.02$, $L\geq%s$ cm \quad 1M\\Each turn is 0.5 mm $=0.05$ cm \quad 1M\\Turns $\geq\dfrac{%s}{0.05}=%d$ \quad 1A' % (g(Lmin6), g(Lmin6), N6s)))

r7 = [4.12, 4.08, 4.55, 4.10]
mn7 = (4.12 + 4.08 + 4.10) / 3
Q.append(s(2, 3, 3,
    r'一名學生四次量度一輛玩具車行駛 3.00 m 所需的時間，讀數是 4.12 s、4.08 s、4.55 s 及 4.10 s。剔除異常值後，求玩具車的平均速率。',
    r'A student times a toy car over 3.00 m four times, obtaining 4.12 s, 4.08 s, 4.55 s and 4.10 s. After discarding the anomalous reading, find the average speed of the toy car.',
    r'剔除 4.55 s \quad 1M\\平均時間 $=\dfrac{4.12+4.08+4.10}{3}=%s$ s \quad 1M\\$v=\dfrac{3.00}{%s}=%s$ %s \quad 1A' % (dp(mn7, 2), dp(mn7, 2), sf(3.00 / mn7, 3), MS),
    r'Discard 4.55 s \quad 1M\\Mean time $=\dfrac{4.12+4.08+4.10}{3}=%s$ s \quad 1M\\$v=\dfrac{3.00}{%s}=%s$ %s \quad 1A' % (dp(mn7, 2), dp(mn7, 2), sf(3.00 / mn7, 3), MS)))


def roadfig(L):
    t = {'zh': ('甲', '乙'), 'en': ('A', 'B')}[L]
    b = PIC + r'\draw[thick] (0,0) -- (9,0);'
    b += r'\fill (0,0) circle (2pt) node[below=3pt] {$P$}; \fill (9,0) circle (2pt) node[below=3pt] {$Q$};'
    b += arrow_mid(0.2, 0.45, 2.0, 0.45, 'semithick') + r'\node[above,inner sep=3pt] at (1.1,0.45) {%s, 20 %s};' % (t[0], KH)
    b += arrow_mid(8.8, 0.45, 7.0, 0.45, 'semithick') + r'\node[above,inner sep=3pt] at (7.9,0.45) {%s, 16 %s};' % (t[1], KH)
    b += dimh(0, 9, -0.75, '18 km')
    return b + END


def hikefig(L):
    t = {'zh': ('起點', '山頂', '北', '山徑（長 4.8 km）'), 'en': ('start', 'peak', 'N', 'trail (4.8 km long)')}[L]
    b = PIC + r'\draw[thick] (0,0) .. controls (2.2,0.6) and (-1.0,1.6) .. (1.3,2.2) .. controls (3.0,2.7) and (-0.6,3.6) .. (0,4.0);'
    b += r'\draw[dashed] (0,0) -- (0,4.0);'
    b += r'\fill (0,0) circle (2pt) node[below=2pt] {%s}; \fill (0,4.0) circle (2pt) node[above=2pt] {%s};' % (t[0], t[1])
    b += r'\node[right,inner sep=4pt,font=\footnotesize] at (1.6,2.3) {%s};' % t[3]
    b += r'\draw[%s] (4.6,2.6) -- (4.6,3.6) node[above] {%s};' % (AR, t[2])
    b += r'\draw[{Stealth[length=1.7mm]}-{Stealth[length=1.7mm]}] (-0.7,0) -- (-0.7,4.0) node[midway,left] {2.0 km};'
    return b + END


# =====================================================================
# speed：MC（16）
# =====================================================================
T = 'speed'

# s1 中：區間速度
v1s = 2400 / 100 * 3.6
Q.append(mc(2,
    r'一條公路上的「區間速度」系統用兩個相距 2.4 km 的鏡頭，記錄每輛汽車通過兩個鏡頭的時間。一輛汽車用了 100 s 由第一個鏡頭駛到第二個鏡頭。該路段的車速限制是 80 %s。汽車在這路段的平均速率是多少？它是否超速？' % KH,
    r'An average-speed camera system on a highway uses two cameras 2.4 km apart to record when each car passes them. A car takes 100 s to travel from the first camera to the second. The speed limit of this section is 80 %s. What is the average speed of the car over this section, and was it speeding?' % KH,
    ('%s %s，有超速' % (dp(v1s, 1), KH), '%s %s; speeding' % (dp(v1s, 1), KH)),
    [('24.0 %s，沒有超速' % KH, '24.0 %s; not speeding' % KH), ('6.67 %s，沒有超速' % KH, '6.67 %s; not speeding' % KH), ('%s %s，沒有超速' % (dp(v1s, 1), KH), '%s %s; not speeding' % (dp(v1s, 1), KH))],
    r'$v=\dfrac{2400}{100}=24.0$ %s $=24.0\times3.6=%s$ %s $>80$ %s，有超速。24.0 是 %s 的數值，未換單位；6.67 是誤除以 3.6。' % (MS, dp(v1s, 1), KH, KH, MS),
    r'$v=\dfrac{2400}{100}=24.0$ %s $=24.0\times3.6=%s$ %s $>80$ %s: speeding. 24.0 is the value in %s, not converted; 6.67 divides by 3.6 by mistake.' % (MS, dp(v1s, 1), KH, KH, MS)))

# s2 易：km/h 乘秒
Q.append(mc(1,
    r'一輛電車以 54 %s 的勻速率行駛 40 s。它行駛了多少距離？' % KH,
    r'A tram travels at a uniform speed of 54 %s for 40 s. How far does it travel?' % KH,
    '600 m', ['2160 m', '0.6 m', '167 m'],
    r'$54$ %s $=\dfrac{54}{3.6}=15$ %s，距離 $=15\times40=600$ m。2160 m 是沒有換單位；0.6 m 是把 0.6 km 寫錯單位；167 m 是多除了一次 3.6。' % (KH, MS),
    r'$54$ %s $=\dfrac{54}{3.6}=15$ %s, distance $=15\times40=600$ m. 2160 m skips the unit conversion; 0.6 m confuses 0.6 km with m; 167 m divides by 3.6 once too often.' % (KH, MS)))

# s3 難：來回平均速率逆向求回程速率
Q.append(mc(3,
    r'一部貨車由倉庫駛往一間超級市場，去程的平均速率是 30 %s。貨車沿同一條路返回倉庫，整段來回行程（不計停留時間）的平均速率是 36 %s。回程的平均速率是多少？' % (KH, KH),
    r'A lorry travels from a warehouse to a supermarket at an average speed of 30 %s. It returns to the warehouse along the same road, and the average speed for the whole round trip (excluding stopping time) is 36 %s. What is the average speed on the return journey?' % (KH, KH),
    '45 ' + KH, ['42 ' + KH, '33 ' + KH, '18 ' + KH],
    r'設單程距離為 $d$：$\dfrac{2d}{36}=\dfrac{d}{30}+\dfrac{d}{v}$，$\dfrac{1}{v}=\dfrac{1}{18}-\dfrac{1}{30}=\dfrac{1}{45}$，$v=45$ %s。42 是以為 $\dfrac{30+v}{2}=36$；33 是兩個已知速率的平均；18 是 $\dfrac{1}{v}$ 計算時漏減。' % KH,
    r'Let the one-way distance be $d$: $\dfrac{2d}{36}=\dfrac{d}{30}+\dfrac{d}{v}$, so $\dfrac{1}{v}=\dfrac{1}{18}-\dfrac{1}{30}=\dfrac{1}{45}$ and $v=45$ %s. 42 assumes $\dfrac{30+v}{2}=36$; 33 averages the two given speeds; 18 forgets the subtraction.' % KH))

# s4 難：跑道上追及一圈
Q.append(mc(3,
    r'兩名學生 A 和 B 在一條 400 m 的圓形跑道上由同一點同時出發，沿同一方向跑步。A 的速率是 5.0 %s，B 的速率是 4.0 %s，兩人的速率都不變。A 第一次追上 B（比 B 多跑一圈）需時多少？' % (MS, MS),
    r'Two students A and B start together from the same point on a 400 m circular track and run in the same direction. A runs at 5.0 %s and B at 4.0 %s, both at constant speed. How long does it take for A to catch up with B for the first time (one lap ahead)?' % (MS, MS),
    '400 s', ['44.4 s', '80 s', '100 s'],
    r'A 要比 B 多跑 400 m。$5.0t-4.0t=400$，$t=400$ s。44.4 s 是 $\dfrac{400}{5.0+4.0}$（反方向時才對）；80 s 及 100 s 分別是 A、B 跑一圈的時間。',
    r'A must run 400 m more than B: $5.0t-4.0t=400$, so $t=400$ s. 44.4 s is $\dfrac{400}{5.0+4.0}$ (true only for opposite directions); 80 s and 100 s are the times for A and B to run one lap.'))

# s5 易：升降機樓層
Q.append(mc(1,
    r'一部升降機用 24 s 由 3 樓上升到 15 樓，中途沒有停下。每層樓高 3.2 m。升降機的平均速率是多少？',
    r'A lift rises from the 3rd floor to the 15th floor in 24 s without stopping. Each floor is 3.2 m high. What is the average speed of the lift?',
    sf(12 * 3.2 / 24, 2) + ' ' + MS, [sf(13 * 3.2 / 24, 2) + ' ' + MS, sf(15 * 3.2 / 24, 2) + ' ' + MS, sf(12 / 24, 2) + ' ' + MS],
    r'上升了 $15-3=12$ 層，距離 $=12\times3.2=38.4$ m，平均速率 $=\dfrac{38.4}{24}=%s$ %s。%s 數錯為 13 層；%s 用了 15 層；%s 沒有乘每層的高度。' % (sf(1.6, 2), MS, sf(13 * 3.2 / 24, 2), sf(2.0, 2), sf(0.5, 2)),
    r'It rises $15-3=12$ floors, distance $=12\times3.2=38.4$ m, average speed $=\dfrac{38.4}{24}=%s$ %s. %s counts 13 floors; %s uses 15 floors; %s forgets the floor height.' % (sf(1.6, 2), MS, sf(13 * 3.2 / 24, 2), sf(2.0, 2), sf(0.5, 2))))

# s6 易：無人機
Q.append(mc(1,
    r'一架航拍機以 12 %s 的勻速率沿直線飛行 2.5 分鐘。它飛行了多少距離？' % MS,
    r'A drone flies in a straight line at a uniform speed of 12 %s for 2.5 minutes. How far does it fly?' % MS,
    '1800 m', ['30 m', '720 m', '180 m'],
    r'$t=2.5\times60=150$ s，距離 $=12\times150=1800$ m。30 m 沒有把分鐘換成秒；720 m 只計了 1 分鐘；180 m 把 2.5 分鐘當作 15 s。',
    r'$t=2.5\times60=150$ s, distance $=12\times150=1800$ m. 30 m does not convert minutes to seconds; 720 m counts only 1 minute; 180 m takes 2.5 min as 15 s.'))

# s7 難：時刻表數據表
dB, dD = 5.4, 20.1
v7s = (dD - dB) / (18 / 60)
Q.append(mc(3,
    r'下表顯示一列火車沿直線路軌行駛的時刻表及各站與 A 站的距離。火車由 B 站開出至到達 D 站（包括在 C 站停留的時間）的平均速率是多少？',
    r'The table shows the timetable of a train on a straight track and the distance of each station from station A. What is the average speed of the train from leaving station B to arriving at station D (including the stop at C)?',
    dp(v7s, 1) + ' ' + KH, [dp((dD - dB) / (19 / 60), 1) + ' ' + KH, dp((dD - dB) / (17 / 60), 1) + ' ' + KH, dp(dD / (18 / 60), 1) + ' ' + KH],
    r'距離 $=20.1-5.4=14.7$ km，時間 10:07 至 10:25 $=18$ 分鐘 $=0.3$ h，平均速率 $=\dfrac{14.7}{0.3}=%s$ %s。%s 由 B 站到達時間 10:06 起計；%s 沒有計算在 C 站停留的 1 分鐘；%s 誤用 A 至 D 的距離。' % (dp(v7s, 1), KH, dp((dD - dB) / (19 / 60), 1), dp((dD - dB) / (17 / 60), 1), dp(dD / 0.3, 1)),
    r'Distance $=20.1-5.4=14.7$ km, time 10:07 to 10:25 $=18$ min $=0.3$ h, average speed $=\dfrac{14.7}{0.3}=%s$ %s. %s starts from the arrival at B (10:06); %s leaves out the 1-minute stop at C; %s uses the distance from A to D.' % (dp(v7s, 1), KH, dp((dD - dB) / (19 / 60), 1), dp((dD - dB) / (17 / 60), 1), dp(dD / 0.3, 1)),
    **tbl([('車站', ['A', 'B', 'C', 'D']), ('與 A 的距離 / km', ['0', '5.4', '12.6', '20.1']), ('到達', ['—', '10:06', '10:15', '10:25']), ('開出', ['10:00', '10:07', '10:16', '—'])],
          [('station', ['A', 'B', 'C', 'D']), ('distance from A / km', ['0', '5.4', '12.6', '20.1']), ('arrives', ['—', '10:06', '10:15', '10:25']), ('departs', ['10:00', '10:07', '10:16', '—'])], hw_zh=3.4, hw_en=3.8, cw=1.3)))

# s8 中：逆向求第二段速率（時間）
Q.append(mc(2,
    r'一輛汽車先以 72 %s 行駛 20 分鐘，再以另一個恆定速率行駛 10 分鐘。若汽車在這 30 分鐘的平均速率是 60 %s，第二段的速率是多少？' % (KH, KH),
    r'A car travels at 72 %s for 20 minutes and then at another constant speed for 10 minutes. If the average speed of the car over these 30 minutes is 60 %s, what is its speed in the second part?' % (KH, KH),
    '36 ' + KH, ['48 ' + KH, '30 ' + KH, '24 ' + KH],
    r'總距離 $=60\times0.5=30$ km，第一段 $=72\times\dfrac{1}{3}=24$ km，第二段 $=6$ km，速率 $=\dfrac{6}{1/6}=36$ %s。48 是以為 $\dfrac{72+v}{2}=60$（時間不相等，不可直接平均）；30 及 24 是把總距離或第一段距離誤當作速率。' % KH,
    r'Total distance $=60\times0.5=30$ km, first part $=72\times\dfrac{1}{3}=24$ km, so second part $=6$ km and speed $=\dfrac{6}{1/6}=36$ %s. 48 assumes $\dfrac{72+v}{2}=60$ (the times are unequal, so no simple average); 30 and 24 take the total or first-part distance as a speed.' % KH))

# s9 難：區間速度判斷題
Q.append(mc(3,
    r'一輛汽車通過一段設有「區間速度」系統的路段，系統計算出它在該路段的平均速率高於車速限制。以下哪些陳述必定正確？\\(1) 汽車在該路段中某些時刻的速率高於車速限制。\\(2) 汽車通過兩個鏡頭時的瞬時速率都高於車速限制。\\(3) 若另一輛汽車在該路段的平均速率低於車速限制，它在該路段的速率從未高於車速限制。',
    r'A car passes along a road section with an average-speed camera system, which calculates that its average speed over the section is above the speed limit. Which of the following statements must be correct?\\(1) At some instants on the section, the speed of the car was above the speed limit.\\(2) The instantaneous speeds of the car at both cameras were above the speed limit.\\(3) If another car has an average speed below the limit on the section, its speed was never above the limit on the section.',
    st('1'), [st('12'), st('13'), st('123')],
    r'(1) 正確：若速率一直不高於限速，平均速率也不會高於限速。(2) 不一定：司機可在鏡頭前減速。(3) 不一定：平均速率較低時，仍可在某段時間超速，再在另一段減慢。',
    r'(1) is correct: if the speed never exceeded the limit, the average could not exceed it. (2) need not be true: the driver may slow down near the cameras. (3) need not be true: a car can exceed the limit for a while and then slow down, still averaging below the limit.'))

# s10 中：cm/s 換 km/h
Q.append(mc(2,
    r'一隻蝸牛以 0.50 cm s$^{-1}$ 的速率爬行。以 %s 表示，這速率是多少？' % KH,
    r'A snail crawls at 0.50 cm s$^{-1}$. What is this speed in %s?' % KH,
    '0.018 ' + KH, ['1.8 ' + KH, '0.0014 ' + KH, '18 ' + KH],
    r'$0.50$ cm s$^{-1}=0.0050$ %s $=0.0050\times3.6=0.018$ %s。1.8 是沒有把 cm 換成 m；0.0014 是誤除以 3.6；18 是 cm 換算錯了 1000 倍。' % (MS, KH),
    r'$0.50$ cm s$^{-1}=0.0050$ %s $=0.0050\times3.6=0.018$ %s. 1.8 does not convert cm to m; 0.0014 divides by 3.6; 18 is out by a factor of 1000 in the cm conversion.' % (MS, KH)))

# s11 中：泳池三個池長
Q.append(mc(2,
    r'一名泳手在 25 m 長的泳池由一端開始，連續游了 3 個池長（共 75 m），最後停在泳池的另一端，共需 60 s。她的平均速率及平均速度的大小分別是',
    r'A swimmer starts at one end of a 25 m pool and swims 3 lengths (75 m in total) without stopping, finishing at the other end of the pool. This takes 60 s. Her average speed and the magnitude of her average velocity are respectively',
    ('%s %s 及 %s %s' % (sf(1.25, 3), MS, sf(25 / 60, 2), MS), '%s %s and %s %s' % (sf(1.25, 3), MS, sf(25 / 60, 2), MS)),
    [('%s %s 及 0' % (sf(1.25, 3), MS), '%s %s and 0' % (sf(1.25, 3), MS)),
     ('%s %s 及 %s %s' % (sf(25 / 60, 2), MS, sf(1.25, 3), MS), '%s %s and %s %s' % (sf(25 / 60, 2), MS, sf(1.25, 3), MS)),
     ('%s %s 及 %s %s' % (sf(1.25, 3), MS, sf(1.25, 3), MS), '%s %s and %s %s' % (sf(1.25, 3), MS, sf(1.25, 3), MS))],
    r'平均速率 $=\dfrac{75}{60}=1.25$ %s。游了單數個池長，最後在另一端，位移是 25 m，平均速度 $=\dfrac{25}{60}=%s$ %s。「0」誤以為回到起點；其餘選項把兩者倒轉或以為兩者相等。' % (MS, sf(25 / 60, 2), MS),
    r'Average speed $=\dfrac{75}{60}=1.25$ %s. After an odd number of lengths she is at the other end, so the displacement is 25 m and average velocity $=\dfrac{25}{60}=%s$ %s. "0" assumes she returns to the start; the others swap the two or treat them as equal.' % (MS, sf(25 / 60, 2), MS)))

# s12 難：逆向求路程（包括停留時間）
d12 = 0.25 / (1 / 90 - 1 / 100)
Q.append(mc(3,
    r'一名司機駕車時的速率一直是 100 %s，途中在油站停留了 15 分鐘。若整段旅程（包括停留時間）的平均速率是 90 %s，旅程的距離是多少？' % (KH, KH),
    r'A driver always drives at 100 %s and stops at a petrol station for 15 minutes on the way. If the average speed for the whole journey (including the stop) is 90 %s, what is the distance of the journey?' % (KH, KH),
    '%s km' % g(d12), ['25 km', '180 km', '250 km'],
    r'$\dfrac{d}{90}=\dfrac{d}{100}+0.25$，$d\left(\dfrac{1}{90}-\dfrac{1}{100}\right)=0.25$，$d=%s$ km。25 km 是 $100\times0.25$；180 km 及 250 km 沒有正確列出時間的關係。' % g(d12),
    r'$\dfrac{d}{90}=\dfrac{d}{100}+0.25$, so $d\left(\dfrac{1}{90}-\dfrac{1}{100}\right)=0.25$ and $d=%s$ km. 25 km is $100\times0.25$; 180 km and 250 km do not set up the time relation correctly.' % g(d12)))

# s13 易：車速錶
Q.append(mc(1,
    r'一輛汽車的車速錶在某一刻顯示 60 %s。這表示' % KH,
    r'At a certain instant, the speedometer of a car reads 60 %s. This means that' % KH,
    ('汽車在該一刻的瞬時速率是 60 %s。' % KH, 'the instantaneous speed of the car at that instant is 60 %s.' % KH),
    [('汽車在整段旅程的平均速率是 60 %s。' % KH, 'the average speed of the car for the whole journey is 60 %s.' % KH),
     ('汽車在之後的一小時必定行駛 60 km。', 'the car will certainly travel 60 km in the next hour.'),
     ('汽車的速度是 60 %s，方向向北。' % KH, 'the velocity of the car is 60 %s due north.' % KH)],
    r'車速錶顯示的是該一刻的速率（瞬時速率）。它不顯示平均速率；之後速率可以改變；車速錶不顯示方向。',
    r'A speedometer shows the speed at that instant (instantaneous speed). It does not give the average speed; the speed may change later; and it shows no direction.'))

# s14 中：手機程式
v14 = 5.2 / (32.5 / 60)
Q.append(mc(2,
    r'一名學生的手機程式顯示她跑步的距離是 5.2 km，所需時間是 32 分 30 秒。她的平均速率是多少？',
    r"A student's phone app shows that she ran 5.2 km in 32 min 30 s. What is her average speed?",
    sf(v14, 2) + ' ' + KH, [sf(5.2 / 0.325, 2) + ' ' + KH, sf(5.2 / 32.5, 2) + ' ' + KH, sf(32.5 / 5.2, 2) + ' ' + KH],
    r'$t=32.5$ 分鐘 $=\dfrac{32.5}{60}$ h，$v=\dfrac{5.2}{32.5/60}=%s$ %s。%s 把 32.5 分鐘當作 0.325 h；%s 是每分鐘的千米數；%s 是每千米所需的分鐘數。' % (sf(v14, 2), KH, sf(5.2 / 0.325, 2), sf(5.2 / 32.5, 2), sf(32.5 / 5.2, 2)),
    r'$t=32.5$ min $=\dfrac{32.5}{60}$ h, $v=\dfrac{5.2}{32.5/60}=%s$ %s. %s takes 32.5 min as 0.325 h; %s is km per minute; %s is minutes per km.' % (sf(v14, 2), KH, sf(5.2 / 0.325, 2), sf(5.2 / 32.5, 2), sf(32.5 / 5.2, 2))))

# s15 中：配速換速率
v15s = 60 / 4.25
Q.append(mc(2,
    r'一名長跑手的配速是每千米 4 分 15 秒，並保持不變。以 %s 表示，他的速率是多少？' % KH,
    r'A distance runner keeps a constant pace of 4 min 15 s per kilometre. What is his speed in %s?' % KH,
    sf(v15s, 3) + ' ' + KH, [sf(60 / 4.15, 3) + ' ' + KH, '4.25 ' + KH, sf(1000 / 255, 3) + ' ' + KH],
    r'每千米 $4+\dfrac{15}{60}=4.25$ 分鐘，$v=\dfrac{60}{4.25}=%s$ %s。%s 把 4 分 15 秒當作 4.15 分鐘；4.25 是每千米的分鐘數；%s 是以 %s 計的數值。' % (sf(v15s, 3), KH, sf(60 / 4.15, 3), sf(1000 / 255, 3), MS),
    r'Each km takes $4+\dfrac{15}{60}=4.25$ min, so $v=\dfrac{60}{4.25}=%s$ %s. %s takes 4 min 15 s as 4.15 min; 4.25 is minutes per km; %s is the value in %s.' % (sf(v15s, 3), KH, sf(60 / 4.15, 3), sf(1000 / 255, 3), MS)))

# s16 中：相向而行相遇
Q.append(mc(2,
    r'X、Y 兩個小鎮相距 25 km，由一條直路連接。汽車 A 由 X 以 60 %s 駛向 Y，同時汽車 B 由 Y 以 40 %s 駛向 X，兩車速率不變。兩車相遇的地點與 X 相距多少？' % (KH, KH),
    r'Two towns X and Y are 25 km apart, joined by a straight road. Car A leaves X for Y at 60 %s and, at the same time, car B leaves Y for X at 40 %s, both at constant speed. How far from X do the two cars meet?' % (KH, KH),
    '15 km', ['10 km', '12.5 km', '25 km'],
    r'兩車合共每小時接近 100 km，相遇時間 $=\dfrac{25}{100}=0.25$ h，A 行了 $60\times0.25=15$ km。10 km 是 B 行的距離；12.5 km 誤以為在中點相遇；25 km 是全程。',
    r'Together they close in at 100 km each hour, so they meet after $\dfrac{25}{100}=0.25$ h; A travels $60\times0.25=15$ km. 10 km is the distance B travels; 12.5 km assumes they meet halfway; 25 km is the whole distance.'))

# =====================================================================
# speed：SQ（10）
# =====================================================================
T = 'speed'

# SSQ1 中：區間速度數據表
tP, tQ = 8 * 3600 + 15 * 60 + 20, 8 * 3600 + 17 * 60 + 35
dt1 = tQ - tP
vav1 = 3000 / dt1 * 3.6
Q.append(sq(2,
    r'一條公路上的「區間速度」系統有兩個相距 3.0 km 的鏡頭 P 和 Q。下表顯示一輛汽車通過兩個鏡頭的時刻。該路段的車速限制是 70 %s。' % KH,
    r'An average-speed camera system on a highway has two cameras P and Q, 3.0 km apart. The table shows the times at which a car passes the two cameras. The speed limit of the section is 70 %s.' % KH,
    [P(1, 1, r'求汽車由 P 駛到 Q 所需的時間。', r'Find the time taken by the car from P to Q.',
       r'%d s \quad 1A' % dt1, r'%d s \quad 1A' % dt1, '1A'),
     P(2, 3, r'求汽車在這路段的平均速率，答案以 %s 表示。' % KH, r'Find the average speed of the car over this section in %s.' % KH,
       r'$\dfrac{3000}{%d}=%s$ %s \quad 1M\\$=%s$ %s \quad 1A' % (dt1, sf(3000 / dt1, 3), MS, sf(vav1, 3), KH),
       r'$\dfrac{3000}{%d}=%s$ %s \quad 1M\\$=%s$ %s \quad 1A' % (dt1, sf(3000 / dt1, 3), MS, sf(vav1, 3), KH), '1M+1A'),
     P(2, 3, r'司機說他經過兩個鏡頭時，車速錶都只顯示 65 %s，所以沒有超速。評論他的說法。' % KH, r'The driver says his speedometer showed only 65 %s when he passed each camera, so he was not speeding. Comment on his claim.' % KH,
       r'65 %s 只是經過鏡頭時的瞬時速率 \quad 1\\平均速率是 %s %s，高於 70 %s，所以在兩鏡頭之間某些時刻他必定超速 \quad 1' % (KH, sf(vav1, 3), KH, KH),
       r'65 %s is only the instantaneous speed at the cameras \quad 1\\The average speed is %s %s, above 70 %s, so he must have exceeded the limit at some time between the cameras \quad 1' % (KH, sf(vav1, 3), KH, KH), '1+1')],
    **tbl([('鏡頭', ['P', 'Q']), ('時刻', ['08:15:20', '08:17:35'])], [('camera', ['P', 'Q']), ('time', ['08:15:20', '08:17:35'])], hw_zh=1.6, hw_en=1.8, cw=2.0)))

# SSQ2 易：上學行程數據表
Q.append(sq(1,
    r'一名學生由家前往學校的行程記錄如下表。',
    r"The table records a student's journey from home to school.",
    [P(1, 1, r'求總距離。', r'Find the total distance.', r'$0.6+9.0+0.4=10.0$ km \quad 1A', r'$0.6+9.0+0.4=10.0$ km \quad 1A', '1A'),
     P(1, 1, r'求總時間（包括等車時間）。', r'Find the total time (including waiting time).', r'$8+4+12+6=30$ 分鐘 \quad 1A', r'$8+4+12+6=30$ min \quad 1A', '1A'),
     P(2, 2, r'求整段行程的平均速率，答案以 %s 表示。' % KH, r'Find the average speed for the whole journey in %s.' % KH,
       r'$\dfrac{10.0}{0.5}$ \quad 1M\\$=20.0$ %s \quad 1A' % KH, r'$\dfrac{10.0}{0.5}$ \quad 1M\\$=20.0$ %s \quad 1A' % KH, '1M+1A'),
     P(1, 2, r'求港鐵車程的平均速率。', r'Find the average speed of the MTR ride.',
       r'$\dfrac{9.0}{12/60}=%s$ %s \quad 1A' % (sf(45, 2), KH), r'$\dfrac{9.0}{12/60}=%s$ %s \quad 1A' % (sf(45, 2), KH), '1A')],
    **tbl([('部分', ['步行', '等車', '港鐵', '步行']), ('距離 / km', ['0.6', '0', '9.0', '0.4']), ('時間 / 分鐘', ['8', '4', '12', '6'])],
          [('part', ['walk', 'wait', 'MTR', 'walk']), ('distance / km', ['0.6', '0', '9.0', '0.4']), ('time / min', ['8', '4', '12', '6'])], hw_zh=2.2, hw_en=2.4, cw=1.2)))

# SSQ3 難：來回行程逆向
Q.append(sq(3,
    r'一名單車手由 A 地沿一條 12 km 長的路踏單車到 B 地，平均速率是 16 %s，然後立即沿原路返回 A 地。他希望整段來回行程的平均速率是 20 %s。' % (KH, KH),
    r'A cyclist rides from A to B along a 12 km road at an average speed of 16 %s, then immediately returns to A along the same road. He wants the average speed for the whole round trip to be 20 %s.' % (KH, KH),
    [P(1, 1, r'求去程所需的時間。', r'Find the time for the outward journey.', r'$\dfrac{12}{16}=0.75$ h \quad 1A', r'$\dfrac{12}{16}=0.75$ h \quad 1A', '1A'),
     P(1, 1, r'求整段來回行程所需的總時間。', r'Find the total time needed for the round trip.', r'$\dfrac{24}{20}=1.2$ h \quad 1A', r'$\dfrac{24}{20}=1.2$ h \quad 1A', '1A'),
     P(2, 2, r'求回程所需的平均速率。', r'Find the average speed needed on the return journey.',
       r'回程時間 $=1.2-0.75=0.45$ h \quad 1M\\$v=\dfrac{12}{0.45}=%s$ %s \quad 1A' % (sf(12 / 0.45, 3), KH), r'Return time $=1.2-0.75=0.45$ h \quad 1M\\$v=\dfrac{12}{0.45}=%s$ %s \quad 1A' % (sf(12 / 0.45, 3), KH), '1M+1A'),
     P(2, 3, r'他的朋友說：「只要回程踏得夠快，來回的平均速率可以達到 32 %s。」解釋為何這是不可能的。' % KH, r'His friend says, "If you ride fast enough on the way back, the average speed for the round trip can reach 32 %s." Explain why this is impossible.' % KH,
       r'平均速率 32 %s 需要總時間 $\dfrac{24}{32}=0.75$ h \quad 1\\去程已用了 0.75 h，回程時間要等於零，不可能 \quad 1' % KH, r'An average of 32 %s needs a total time of $\dfrac{24}{32}=0.75$ h \quad 1\\The outward trip already took 0.75 h, so the return would need zero time, which is impossible \quad 1' % KH, '1+1')]))

# SSQ4 易：游泳分段數據表
sp4 = [28.4, 31.2, 31.8, 30.6]
tt4 = sum(sp4)
Q.append(sq(1,
    r'一名泳手在 50 m 長的泳池進行 200 m 比賽（游 4 個池長，最後回到起點的一端）。下表顯示她每個池長所用的時間。',
    r'A swimmer swims a 200 m race in a 50 m pool (4 lengths, finishing at the starting end). The table shows the time for each length.',
    [P(2, 2, r'求她在整個比賽的平均速率。', r'Find her average speed for the whole race.',
       r'總時間 $=%s$ s \quad 1M\\$\dfrac{200}{%s}=%s$ %s \quad 1A' % (dp(tt4, 1), dp(tt4, 1), sf(200 / tt4, 3), MS), r'Total time $=%s$ s \quad 1M\\$\dfrac{200}{%s}=%s$ %s \quad 1A' % (dp(tt4, 1), dp(tt4, 1), sf(200 / tt4, 3), MS), '1M+1A'),
     P(2, 2, r'哪一個池長她游得最快？求她在該池長的平均速率。', r'In which length was she fastest? Find her average speed in that length.',
       r'第 1 個池長（時間最短）\quad 1\\$\dfrac{50}{28.4}=%s$ %s \quad 1A' % (sf(50 / 28.4, 3), MS), r'Length 1 (shortest time) \quad 1\\$\dfrac{50}{28.4}=%s$ %s \quad 1A' % (sf(50 / 28.4, 3), MS), '1+1A'),
     P(1, 1, r'她在整個比賽的平均速度是多少？', r'What is her average velocity for the whole race?',
       r'0（回到起點，位移為零）\quad 1A', r'0 (back at the start, zero displacement) \quad 1A', '1A')],
    **tbl([('池長', ['1', '2', '3', '4']), ('時間 / s', [dp(x, 1) for x in sp4])], [('length', ['1', '2', '3', '4']), ('time / s', [dp(x, 1) for x in sp4])], hw_zh=1.8, hw_en=1.8, cw=1.2)))

# SSQ5 中：實驗設計：步行速率
w5 = [24.6, 25.0, 24.8]
mw5 = sum(w5) / 3
Q.append(sq(2,
    r'一名學生想量度自己在操場上的平均步行速率。他有一個秒錶及一條 30 m 長的捲尺，並請一名同學幫忙。',
    r'A student wants to measure his average walking speed in the playground. He has a stop-watch and a 30 m measuring tape, and a classmate to help him.',
    [P(3, 4, r'描述他應怎樣進行實驗。', r'Describe how he should carry out the experiment.',
       r'用捲尺在地上量出一段 30.0 m 的直線距離，在兩端劃上記號 \quad 1\\他由起點前開始步行，同學在他經過起點時開動秒錶、經過終點時停止秒錶 \quad 1\\重複數次取時間的平均值，平均速率 $=\dfrac{30.0}{\text{平均時間}}$ \quad 1',
       r'Use the tape to mark out a straight 30.0 m distance on the ground \quad 1\\He starts walking before the start mark; the classmate starts the stop-watch as he passes the start and stops it as he passes the finish \quad 1\\Repeat several times and average the times; average speed $=\dfrac{30.0}{\text{mean time}}$ \quad 1', '1+1+1'),
     P(2, 2, r'三次量得的時間是 24.6 s、25.0 s 及 24.8 s。求他的平均步行速率。', r'The three times measured are 24.6 s, 25.0 s and 24.8 s. Find his average walking speed.',
       r'平均時間 $=%s$ s \quad 1M\\$v=\dfrac{30.0}{%s}=%s$ %s \quad 1A' % (dp(mw5, 1), dp(mw5, 1), sf(30 / mw5, 3), MS), r'Mean time $=%s$ s \quad 1M\\$v=\dfrac{30.0}{%s}=%s$ %s \quad 1A' % (dp(mw5, 1), dp(mw5, 1), sf(30 / mw5, 3), MS), '1M+1A'),
     P(1, 2, r'解釋為何他要在起點前已開始步行。', r'Explain why he should start walking before reaching the start mark.',
       r'經過起點時已達到平常的步行速率，量得的不包括由靜止起步的部分 \quad 1', r'He is already at his normal walking speed when passing the start, so the measurement excludes starting from rest \quad 1', '1')]))

# SSQ6 難：相向而行，一人遲出發
tm6s = (18 - 20 * 0.25) / 36
x6 = 20 * (0.25 + tm6s)
Q.append(sq(3,
    r'P、Q 兩地相距 18 km，由一條直路連接。單車手甲由 P 以 20 %s 駛向 Q；15 分鐘後，單車手乙由 Q 以 16 %s 駛向 P，如下圖所示。兩人的速率都不變。' % (KH, KH),
    r'Places P and Q are 18 km apart, joined by a straight road. Cyclist A rides from P towards Q at 20 %s; 15 minutes later, cyclist B leaves Q towards P at 16 %s, as shown. Both ride at constant speed.' % (KH, KH),
    [P(1, 1, r'乙出發時，甲已行了多遠？', r'How far has A travelled when B sets off?', r'$20\times0.25=5$ km \quad 1A', r'$20\times0.25=5$ km \quad 1A', '1A'),
     P(2, 3, r'乙出發後多久兩人相遇？答案以分鐘表示。', r'How long after B sets off do they meet? Give the answer in minutes.',
       r'$20t+16t=18-5=13$ \quad 1M\\$t=%s$ h $=%s$ 分鐘 \quad 1A' % (sf(tm6s, 3), sf(tm6s * 60, 3)), r'$20t+16t=18-5=13$ \quad 1M\\$t=%s$ h $=%s$ min \quad 1A' % (sf(tm6s, 3), sf(tm6s * 60, 3)), '1M+1A'),
     P(2, 2, r'兩人在距離 P 多遠的地點相遇？', r'How far from P do they meet?',
       r'$5+20\times%s$ \quad 1M\\$=%s$ km \quad 1A' % (sf(tm6s, 3), sf(x6, 3)), r'$5+20\times%s$ \quad 1M\\$=%s$ km \quad 1A' % (sf(tm6s, 3), sf(x6, 3)), '1M+1A')],
    **LL(roadfig)))

# SSQ7 易：升降機數據
Q.append(sq(1,
    r'一座大廈每層樓高 3.0 m。一部升降機由地下（G 樓）用 30 s 上升到 20 樓，停留 20 s，然後用 18 s 下降到 8 樓。取向上為正。',
    r'Each floor of a building is 3.0 m high. A lift rises from the ground floor (G/F) to the 20th floor in 30 s, stops for 20 s, and then descends to the 8th floor in 18 s. Take upwards as positive.',
    [P(1, 1, r'求升降機走過的總距離。', r'Find the total distance travelled by the lift.', r'$60+36=96$ m \quad 1A', r'$60+36=96$ m \quad 1A', '1A'),
     P(1, 1, r'求升降機的位移。', r'Find the displacement of the lift.', r'$+24$ m（向上 24 m）\quad 1A', r'$+24$ m (24 m upwards) \quad 1A', '1A'),
     P(1, 2, r'求升降機在整段時間的平均速率。', r'Find the average speed of the lift over the whole time.', r'$\dfrac{96}{68}=%s$ %s \quad 1A' % (sf(96 / 68, 3), MS), r'$\dfrac{96}{68}=%s$ %s \quad 1A' % (sf(96 / 68, 3), MS), '1A'),
     P(1, 2, r'求升降機在整段時間的平均速度。', r'Find the average velocity of the lift over the whole time.', r'$\dfrac{24}{68}=%s$ %s，向上 \quad 1A' % (sf(24 / 68, 3), MS), r'$\dfrac{24}{68}=%s$ %s, upwards \quad 1A' % (sf(24 / 68, 3), MS), '1A')]))

# SSQ8 中：山徑
Q.append(sq(2,
    r'一名行山人士沿一條長 4.8 km 的彎曲山徑，用 1 小時 20 分鐘由起點走到山頂。山頂在起點正北 2.0 km（不計高度差），如下圖所示。',
    r'A hiker walks along a winding trail 4.8 km long from the start to the peak in 1 h 20 min. The peak is 2.0 km due north of the start (ignore the difference in height), as shown.',
    [P(2, 2, r'求他的平均速率，答案以 %s 表示。' % KH, r'Find his average speed in %s.' % KH,
       r'$t=\dfrac{80}{60}=\dfrac{4}{3}$ h \quad 1M\\$\dfrac{4.8}{4/3}=%s$ %s \quad 1A' % (sf(3.6, 2), KH), r'$t=\dfrac{80}{60}=\dfrac{4}{3}$ h \quad 1M\\$\dfrac{4.8}{4/3}=%s$ %s \quad 1A' % (sf(3.6, 2), KH), '1M+1A'),
     P(2, 2, r'求他的平均速度。', r'Find his average velocity.',
       r'$\dfrac{2.0}{4/3}=%s$ %s \quad 1A\\方向：向北 \quad 1A' % (sf(1.5, 2), KH), r'$\dfrac{2.0}{4/3}=%s$ %s \quad 1A\\Direction: north \quad 1A' % (sf(1.5, 2), KH), '1A+1A'),
     P(1, 2, r'解釋為何 (a) 及 (b) 的答案的大小不同。', r'Explain why the magnitudes of the answers to (a) and (b) are different.',
       r'山徑彎曲，走過的距離（4.8 km）大於位移的大小（2.0 km）\quad 1', r'The trail is winding, so the distance travelled (4.8 km) is greater than the magnitude of the displacement (2.0 km) \quad 1', '1')],
    **LL(hikefig)))

# SSQ9 易：巴士
Q.append(sq(1,
    r'一輛巴士用 36 分鐘行駛了 18.0 km。',
    r'A bus travels 18.0 km in 36 minutes.',
    [P(2, 2, r'求巴士的平均速率，答案以 %s 表示。' % KH, r'Find the average speed of the bus in %s.' % KH,
       r'$t=\dfrac{36}{60}=0.6$ h \quad 1M\\$\dfrac{18.0}{0.6}=30.0$ %s \quad 1A' % KH, r'$t=\dfrac{36}{60}=0.6$ h \quad 1M\\$\dfrac{18.0}{0.6}=30.0$ %s \quad 1A' % KH, '1M+1A'),
     P(1, 1, r'把 (a) 的答案換算成 %s。' % MS, r'Convert the answer to (a) into %s.' % MS,
       r'$\dfrac{30.0}{3.6}=%s$ %s \quad 1A' % (sf(30 / 3.6, 3), MS), r'$\dfrac{30.0}{3.6}=%s$ %s \quad 1A' % (sf(30 / 3.6, 3), MS), '1A'),
     P(1, 1, r'若巴士以相同的平均速率行駛 4.5 km，需時多少分鐘？', r'How many minutes would the bus take to travel 4.5 km at the same average speed?',
       r'$\dfrac{4.5}{30.0}\times60=%s$ 分鐘 \quad 1A' % sf(9.0, 2), r'$\dfrac{4.5}{30.0}\times60=%s$ min \quad 1A' % sf(9.0, 2), '1A')]))

# SSQ10 中：火車延誤，逆向求所需速率
vneed = 80 / 0.75
Q.append(sq(2,
    r'一列火車按時刻表要在 1.5 h 內行駛 120 km。火車以 80 %s 行駛了首 40 km 後，因訊號故障停車 15 分鐘。' % KH,
    r'According to the timetable, a train must travel 120 km in 1.5 h. After travelling the first 40 km at 80 %s, it stops for 15 minutes because of a signal fault.' % KH,
    [P(1, 2, r'求到這時為止火車已用的時間。', r'Find the time used by the train so far.', r'$\dfrac{40}{80}+0.25=0.75$ h \quad 1A', r'$\dfrac{40}{80}+0.25=0.75$ h \quad 1A', '1A'),
     P(2, 2, r'要準時到達，餘下路程的平均速率最少要多少？', r'To arrive on time, what is the minimum average speed for the rest of the journey?',
       r'餘下 80 km，時間 $1.5-0.75=0.75$ h \quad 1M\\$\dfrac{80}{0.75}=%s$ %s \quad 1A' % (sf(vneed, 3), KH), r'80 km left, time $1.5-0.75=0.75$ h \quad 1M\\$\dfrac{80}{0.75}=%s$ %s \quad 1A' % (sf(vneed, 3), KH), '1M+1A'),
     P(2, 2, r'若火車的最高速率是 100 %s，它能否準時到達？解釋你的答案。' % KH, r'If the maximum speed of the train is 100 %s, can it arrive on time? Explain your answer.' % KH,
       r'不能 \quad 1\\所需平均速率 %s %s 大於最高速率，平均速率不可能大於最高速率 \quad 1' % (sf(vneed, 3), KH), r'No \quad 1\\The required average speed %s %s is greater than the maximum speed, and an average speed cannot exceed the maximum speed \quad 1' % (sf(vneed, 3), KH), '1+1')]))

# =====================================================================
# speed：S（6）
# =====================================================================
Q.append(s(1, 2, 2,
    r'一名學生用 6 分鐘踏單車 1.5 km。求他的平均速率，答案以 %s 表示。' % KH, r'A student cycles 1.5 km in 6 minutes. Find his average speed in %s.' % KH,
    r'$t=\dfrac{6}{60}=0.1$ h \quad 1M\\$v=\dfrac{1.5}{0.1}=%s$ %s \quad 1A' % (sf(15, 2), KH), r'$t=\dfrac{6}{60}=0.1$ h \quad 1M\\$v=\dfrac{1.5}{0.1}=%s$ %s \quad 1A' % (sf(15, 2), KH)))

Q.append(s(1, 2, 2,
    r'一輛汽車以 25 %s 的勻速率行駛 3.0 分鐘。求它行駛的距離，答案以 km 表示。' % MS, r'A car travels at a uniform speed of 25 %s for 3.0 minutes. Find the distance travelled in km.' % MS,
    r'$d=25\times(3.0\times60)$ \quad 1M\\$=4500$ m $=%s$ km \quad 1A' % sf(4.5, 2), r'$d=25\times(3.0\times60)$ \quad 1M\\$=4500$ m $=%s$ km \quad 1A' % sf(4.5, 2)))

Q.append(s(2, 3, 3,
    r'一名學生在 400 m 跑道上由起點開始跑了 3 圈，回到起點，共用了 6 分 40 秒。求他的平均速率及平均速度。', r'A student runs 3 laps of a 400 m track from the start, finishing back at the start, in 6 min 40 s. Find his average speed and average velocity.',
    r'$t=6\times60+40=400$ s \quad 1M\\平均速率 $=\dfrac{1200}{400}=%s$ %s \quad 1A\\平均速度 $=0$（位移為零）\quad 1A' % (sf(3.0, 2), MS),
    r'$t=6\times60+40=400$ s \quad 1M\\Average speed $=\dfrac{1200}{400}=%s$ %s \quad 1A\\Average velocity $=0$ (zero displacement) \quad 1A' % (sf(3.0, 2), MS)))

Q.append(s(2, 3, 3,
    r'一名跑手在 1500 m 賽跑中用了 170 s 跑完首 800 m。若他要全程的平均速率達到 5.0 %s，餘下的 700 m 最多可用多少時間？' % MS,
    r'In a 1500 m race, a runner takes 170 s for the first 800 m. If his average speed for the whole race is to be 5.0 %s, what is the maximum time he can take for the remaining 700 m?' % MS,
    r'全程時間 $=\dfrac{1500}{5.0}=300$ s \quad 1M\\餘下時間 $=300-170$ \quad 1M\\$=130$ s \quad 1A',
    r'Total time $=\dfrac{1500}{5.0}=300$ s \quad 1M\\Remaining time $=300-170$ \quad 1M\\$=130$ s \quad 1A'))

Q.append(s(2, 3, 3,
    r'一輛汽車以 30 %s 行駛全程的前一半距離。若全程的平均速率是 40 %s，求汽車在後一半距離的速率。' % (KH, KH),
    r"A car travels the first half of a journey's distance at 30 %s. If the average speed for the whole journey is 40 %s, find the speed of the car in the second half of the distance." % (KH, KH),
    r'設每半程距離為 $d$：$\dfrac{2d}{40}=\dfrac{d}{30}+\dfrac{d}{v}$ \quad 1M\\$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{30}=\dfrac{1}{60}$ \quad 1M\\$v=60$ %s \quad 1A' % KH,
    r'Let each half be $d$: $\dfrac{2d}{40}=\dfrac{d}{30}+\dfrac{d}{v}$ \quad 1M\\$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{30}=\dfrac{1}{60}$ \quad 1M\\$v=60$ %s \quad 1A' % KH))

vp6 = 1000 / 320
Q.append(s(2, 3, 3,
    r'一名跑手的配速是每千米 5 分 20 秒。求他的速率，答案分別以 %s 及 %s 表示（取 3 位有效數字）。' % (MS, KH),
    r"A runner's pace is 5 min 20 s per kilometre. Find his speed in %s and in %s (to 3 significant figures)." % (MS, KH),
    r'$t=5\times60+20=320$ s \quad 1M\\$v=\dfrac{1000}{320}=%s$ %s \quad 1A\\$=%s$ %s \quad 1A' % (sf(vp6, 3), MS, sf(vp6 * 3.6, 3), KH),
    r'$t=5\times60+20=320$ s \quad 1M\\$v=\dfrac{1000}{320}=%s$ %s \quad 1A\\$=%s$ %s \quad 1A' % (sf(vp6, 3), MS, sf(vp6 * 3.6, 3), KH)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    n = {}
    for q in Q:
        n[(q['topic'], q['kind'])] = n.get((q['topic'], q['kind']), 0) + 1
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8 and 2 <= len(q['parts']) <= 4, (m, q['zh'][:30])
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    assert n == {('timer', 'MC'): 17, ('timer', 'SQ'): 10, ('timer', 'S'): 7,
                 ('meas', 'MC'): 17, ('meas', 'SQ'): 10, ('meas', 'S'): 7,
                 ('speed', 'MC'): 16, ('speed', 'SQ'): 10, ('speed', 'S'): 6}, n
    dd = [q['diff'] for q in Q]
    return {k: dd.count(k) for k in (1, 2, 3)}, ''.join(q['answer'] for q in Q if q['kind'] == 'MC')


_STATS = _selfcheck()

if __name__ == '__main__':
    d, a = _STATS
    print('diff', d, 'MC ans', {k: a.count(k) for k in 'ABCD'})
