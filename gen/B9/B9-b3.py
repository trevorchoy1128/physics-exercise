# B9 新題（批次 B9-b3）：水平圓周運動（汽車轉彎、傾斜路面、錐擺、轉盤）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有用到溫度計／燈泡）
import math

TOPICS = {'horiz': {'zh': '水平圓周運動', 'en': 'Horizontal circular motion'}}
T = 'horiz'
G = 9.81
PI = math.pi
rad = math.radians
deg = math.degrees


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    """x 取 n 位有效數字（四捨五入，保留尾 0）。"""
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
    """科學記數 a\\times10^{b}（不含 $），四捨五入。"""
    from decimal import Decimal, ROUND_HALF_UP
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


def N(x, n=3):
    """力（N）：>= 10000 用科學記數。"""
    return ('$%s$ N' % sci(x, n)) if abs(x) >= 1e4 else sf(x, n) + ' N'


def dgm(x, n=3):
    return sf(x, n) + r'^\circ'


def dg(x, n=3):
    return sf(x, n) + r'$^\circ$'


MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'
RS = r'rad s$^{-1}$'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'
DA = r'{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}'


def tr(L, x):
    return (x[0] if L == 'zh' else x[1]) if isinstance(x, tuple) else x


def F(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def hatch(x1, x2, y, step=0.25, down=True):
    b = ''
    x = x1
    while x <= x2 + 1e-9:
        b += r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x - 0.15, y - 0.15 if down else y + 0.15)
        x += step
    return b


def force(x, y, dx, dy, lab, pos):
    return r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f) node[%s,inner sep=2pt] {%s};' % (AR, x, y, x + dx, y + dy, pos, lab)


def carbody():
    """汽車（從車後看），車底中心在 (0,0)。"""
    b = r'\filldraw[fill=gray!15,draw=black,thick] (-0.95,0.2) rectangle (0.95,0.85);'
    b += r'\filldraw[fill=white,draw=black,thick] (-0.6,0.85) -- (-0.45,1.3) -- (0.45,1.3) -- (0.6,0.85) -- cycle;'
    b += r'\fill (-0.95,0) rectangle (-0.62,0.34) (0.62,0) rectangle (0.95,0.34);'
    return b


def carrear(L, forces=False, lab=None):
    """平路上轉彎的汽車（從車後看），圓心在左方。"""
    b = PIC + r'\draw[thick] (-2.4,0) -- (2.4,0);' + hatch(-2.3, 2.4, 0)
    b += carbody()
    b += r'\draw[%s] (-1.3,1.9) -- (-2.6,1.9) node[left,inner sep=2pt] {%s};' % (AR, tr(L, ('往圓心', 'to centre')))
    if forces:
        b += force(0, 0.55, 0, -1.3, '$W$', 'below right')
        b += force(-0.78, 0, 0, 0.95, '$R$', 'left') + force(0.78, 0, 0, 0.95, '$R$', 'right')
        b += force(-0.78, -0.03, -0.7, 0, '$f$', 'below') + force(0.78, -0.03, -0.7, 0, '$f$', 'below')
    if lab:
        b += r'\node[below,inner sep=4pt] at (0,-0.2) {%s};' % tr(L, lab)
    return b + END


def bank(L, ang=18, thl=r'$\theta$', forces=False, cyc=False, note=None):
    """傾斜路面橫截面，路面向外（右方）升高，圓心在左方。"""
    a = rad(ang)
    Ls = 4.8
    X, Y = Ls * math.cos(a), Ls * math.sin(a)
    b = PIC + r'\fill[gray!20] (0,0) -- (%.3f,%.3f) -- (%.3f,0) -- cycle;' % (X, Y, X)
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f) -- (%.3f,0);' % (X, Y, X)
    b += r'\draw[thick] (-2.4,0) -- (%.3f,0);' % (X + 0.4)
    ra = 1.1 if ang >= 20 else 2.0
    b += r'\draw (%.2f,0) arc[start angle=0,end angle=%.2f,radius=%.2f];' % (ra, ang, ra)
    b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % ((ra + 0.45) * math.cos(a / 2), (ra + 0.45) * math.sin(a / 2), thl)
    s = 2.9
    cx, cy = s * math.cos(a), s * math.sin(a)
    b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]' % (cx, cy, ang)
    if cyc:
        b += r'\filldraw[fill=gray!30,draw=black,thick] (-0.12,0) rectangle (0.12,1.1);'
        b += r'\filldraw[fill=white,draw=black,thick] (0,1.32) circle (0.2);'
    else:
        b += carbody()
    b += r'\end{scope}'
    b += r'\draw[%s] (-0.4,%.3f) -- (-2.2,%.3f) node[left,inner sep=2pt] {%s};' % (AR, Y + 0.9, Y + 0.9, tr(L, ('往圓心', 'to centre')))
    if forces:
        mx, my = cx - 0.55 * math.sin(a), cy + 0.55 * math.cos(a)
        b += force(mx, my, 0, -1.5, '$W$', 'below')
        b += force(cx, cy, -1.6 * math.sin(a), 1.6 * math.cos(a), '$R$', 'above left')
    if note:
        b += r'\node[below,inner sep=3pt] at (1.6,-0.1) {%s};' % tr(L, note)
    return b + END


def cone(L, ang=30, sl=None, rl=None, thl=r'$\theta$', ml=None, forces=False, ls=2.8, floor=None, hl=None):
    """錐擺：O 為懸點。sl 繩長標籤；rl 半徑標籤；floor=(距離文字) 畫地面。"""
    a = rad(ang)
    px, py = ls * math.sin(a), -ls * math.cos(a)
    b = PIC + r'\draw[thick] (-1.3,0) -- (1.3,0);' + hatch(-1.2, 1.4, 0, down=False)
    b += r'\fill (0,0) circle (1.5pt); \node[above left,inner sep=2pt] at (0,0) {O};'
    b += r'\draw[dashed] (0,0) -- (0,%.3f);' % (py - 0.45)
    b += r'\draw[dashed] (0,%.3f) ellipse (%.3f and 0.32);' % (py, px)
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (px, py)
    ra_ = 0.75 if ang >= 28 else 1.3
    b += r'\draw (0,%.3f) arc[start angle=-90,end angle=%.2f,radius=%.3f];' % (-ra_, -90 + ang, ra_)
    rl_ = 1.05 if ang >= 28 else 1.75
    b += r'\node at (%.3f,%.3f) {%s};' % (rl_ * math.sin(a / 2), -rl_ * math.cos(a / 2), thl)
    if sl:
        b += r'\node[above right,inner sep=1pt] at (%.3f,%.3f) {%s};' % (px * 0.55 + 0.08, py * 0.55, sl)
    if rl:
        b += r'\draw[dashed] (0,%.3f) -- (%.3f,%.3f); \fill (0,%.3f) circle (1.2pt);' % (py, px, py, py)
        b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (px / 2, py, rl)
    b += r'\filldraw[fill=gray!60,draw=black] (%.3f,%.3f) circle (0.13);' % (px, py)
    if ml:
        b += r'\node[right,inner sep=6pt] at (%.3f,%.3f) {%s};' % (px, py, ml)
    if forces:
        b += force(px, py, 0, -1.2, '$W$', 'below')
        b += force(px, py, -1.3 * math.sin(a), 1.3 * math.cos(a), '$T$', 'left')
    if hl:
        b += r'\draw[%s] (-1.0,0) -- (-1.0,%.3f) node[midway,left,inner sep=2pt] {%s};' % (DA, py, hl)
        b += r'\draw[gray] (-1.15,%.3f) -- (-0.1,%.3f);' % (py, py)
    if floor:
        fy = py - 1.9
        b += r'\draw[thick] (-1.6,%.3f) -- (%.3f,%.3f);' % (fy, px + 2.2, fy) + hatch(-1.5, px + 2.2, fy)
        b += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,right,inner sep=2pt] {%s};' % (DA, px + 0.6, py, px + 0.6, fy, floor)
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (px + 0.15, py, px + 0.75, py)
    return b + END


def cone2(L):
    """兩個錐擺，懸點相同，擺錘在同一水平面上。"""
    h = 2.4
    b = PIC + r'\draw[thick] (-1.3,0) -- (1.3,0);' + hatch(-1.2, 1.4, 0, down=False)
    b += r'\fill (0,0) circle (1.5pt); \node[above left,inner sep=2pt] at (0,0) {O};'
    b += r'\draw[dashed] (0,0) -- (0,%.3f);' % (-h - 0.5)
    for r_, lab in ((1.0, 'P'), (2.4, 'Q')):
        b += r'\draw[dashed] (0,%.3f) ellipse (%.3f and %.3f);' % (-h, r_, 0.12 * r_ + 0.1)
        b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (r_, -h)
        b += r'\filldraw[fill=gray!60,draw=black] (%.3f,%.3f) circle (0.12);' % (r_, -h)
        b += r'\node[below right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (r_, -h, lab)
    b += r'\draw[%s] (-1.0,0) -- (-1.0,%.3f) node[midway,left,inner sep=2pt] {$h$};' % (DA, -h)
    b += r'\draw[gray] (-1.15,%.3f) -- (-0.1,%.3f);' % (-h, -h)
    return b + END


def turntop(L, objs, opts=None, R=2.0, dims=False):
    """轉盤俯視圖（逆時針轉）。objs: [(距離(圖), 角度, 標籤)]；opts: 在第一件物件畫 A–D 箭咀 [(角度, 字母)]。"""
    b = PIC + r'\filldraw[fill=gray!10,draw=black,thick] (0,0) circle (%.2f);' % R
    b += r'\fill (0,0) circle (1.5pt); \node[below left,inner sep=2pt] at (0,0) {O};'
    b += r'\draw[thick,%s] (%.3f:%.3f) arc[start angle=120,end angle=160,radius=%.3f];' % (AR, 120, R + 0.3, R + 0.3)
    for d, an, lab in objs:
        x, y = d * math.cos(rad(an)), d * math.sin(rad(an))
        b += r'\filldraw[fill=gray!55,draw=black] (%.3f,%.3f) circle (0.13);' % (x, y)
        if dims:
            b += r'\draw[dashed] (0,0) -- (%.3f,%.3f);' % (x, y)
        b += r'\node[%s,inner sep=5pt] at (%.3f,%.3f) {%s};' % ('above' if not opts else 'below right', x, y, lab)
    if opts:
        d, an, _ = objs[0]
        x, y = d * math.cos(rad(an)), d * math.sin(rad(an))
        for t, lt in opts:
            u, v = math.cos(rad(t)), math.sin(rad(t))
            b += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, x + 0.18 * u, y + 0.18 * v, x + 0.75 * u, y + 0.75 * v)
            b += r'\node[font=\bfseries] at (%.3f,%.3f) {%s};' % (x + 0.97 * u, y + 0.97 * v, lt)
    return b + END


def tside(L, rl, ol=('硬幣', 'coin')):
    """轉盤側視圖，物件與轉軸相距 rl。"""
    b = PIC + r'\filldraw[fill=gray!20,draw=black,thick] (-2.4,-0.18) rectangle (2.4,0);'
    b += r'\draw[very thick] (0,-0.18) -- (0,-0.9); \draw[thick] (-0.6,-0.9) -- (0.6,-0.9);'
    b += r'\draw[dashed] (0,0) -- (0,1.5);'
    b += r'\draw[thick,%s] (-0.4,1.3) arc[start angle=200,end angle=340,x radius=0.42,y radius=0.16];' % AR
    b += r'\node[right,inner sep=3pt] at (0.45,1.35) {%s};' % tr(L, ('轉軸', 'axis'))
    b += r'\filldraw[fill=gray!55,draw=black] (1.35,0) rectangle (1.85,0.16);'
    b += r'\node[above,inner sep=2pt] at (1.6,0.16) {%s};' % tr(L, ol)
    b += r'\draw[%s] (0,-0.45) -- (1.6,-0.45);' % DA
    b += r'\node[below,inner sep=2pt] at (0.8,-0.45) {%s};' % rl
    return b + END


def puck(L, ml, Ml, rl):
    """光滑水平桌面中央有小孔；小圓盤以繩穿過小孔連接下垂重物（側視）。"""
    b = PIC + r'\filldraw[fill=gray!15,draw=black,thick] (-3.0,-0.15) rectangle (-0.07,0) (0.07,-0.15) rectangle (2.0,0);'
    b += r'\draw[thick] (-2.8,-0.15) -- (-2.8,-2.4) (1.8,-0.15) -- (1.8,-2.4);'
    b += r'\filldraw[fill=gray!55,draw=black] (-2.45,0) rectangle (-1.95,0.22);'
    b += r'\node[above,inner sep=2pt] at (-2.2,0.22) {%s};' % ml
    b += r'\draw[thick] (-1.95,0.1) -- (0,0.1) -- (0,-1.4);'
    b += r'\filldraw[fill=gray!40,draw=black,thick] (-0.3,-1.4) rectangle (0.3,-1.95);'
    b += r'\node[right,inner sep=4pt] at (0.3,-1.68) {%s};' % Ml
    b += r'\draw[%s] (-2.2,0.75) -- (0,0.75) node[midway,above,inner sep=2pt] {%s};' % (DA, rl)
    b += r'\draw[gray] (-2.2,0.3) -- (-2.2,0.9) (0,0.2) -- (0,0.9);'
    b += r'\node[below right,inner sep=2pt,font=\footnotesize] at (0.05,-0.15) {%s};' % tr(L, ('小孔', 'hole'))
    b += r'\node[above,inner sep=2pt,font=\footnotesize] at (1.1,0) {%s};' % tr(L, ('光滑桌面', 'smooth table'))
    return b + END


def plane(L, ang=30, thl=r'$\theta$', forces=True):
    """從機尾看轉彎的飛機，機翼與水平成 θ，圓心在左方。"""
    a = rad(ang)
    b = PIC + r'\draw[dashed] (-2.6,0) -- (2.6,0);'
    b += r'\begin{scope}[rotate=%.2f]' % ang
    b += r'\draw[line width=2.2pt] (-2.3,0) -- (2.3,0);'
    b += r'\end{scope}'
    b += r'\filldraw[fill=white,draw=black,thick] (0,0) circle (0.3);'
    b += r'\draw (1.6,0) arc[start angle=0,end angle=%.2f,radius=1.6];' % ang
    b += r'\node at (%.3f,%.3f) {%s};' % (1.95 * math.cos(a / 2), 1.95 * math.sin(a / 2) - 0.05, thl)
    if forces:
        b += force(0, 0.3, -2.0 * math.sin(a), 2.0 * math.cos(a), tr(L, ('升力 $L$', 'lift $L$')), 'above left')
        b += force(0, -0.3, 0, -1.2, '$W$', 'below')
    b += r'\draw[%s] (-2.0,-1.3) -- (-3.2,-1.3) node[left,inner sep=2pt] {%s};' % (AR, tr(L, ('往圓心', 'to centre')))
    return b + END


def chair(L, ang=35, al='$a$', ll='$l$', thl=r'$\theta$'):
    """飛椅：豎直轉軸頂有水平臂（長 a），臂端以長 l 的鏈吊座椅，鏈與豎直成 θ。"""
    a = rad(ang)
    l = 2.4
    ax = 2.0
    ex, ey = ax + l * math.sin(a), 0.8 - l * math.cos(a)
    b = PIC + r'\draw[line width=2.5pt] (0,-2.6) -- (0,1.1);'
    b += r'\draw[thick] (-0.8,-2.6) -- (0.8,-2.6);' + hatch(-0.7, 0.9, -2.6)
    b += r'\draw[line width=1.6pt] (0,0.8) -- (%.3f,0.8);' % ax
    b += r'\draw[thick,%s] (-0.4,1.35) arc[start angle=200,end angle=340,x radius=0.42,y radius=0.16];' % AR
    b += r'\draw[%s] (0,1.15) -- (%.3f,1.15) node[midway,above,inner sep=2pt] {%s};' % (DA, ax, al)
    b += r'\draw[gray] (%.3f,0.9) -- (%.3f,1.3);' % (ax, ax)
    b += r'\draw[dashed] (%.3f,0.8) -- (%.3f,%.3f);' % (ax, ax, ey - 0.3)
    b += r'\draw[thick] (%.3f,0.8) -- (%.3f,%.3f);' % (ax, ex, ey)
    b += r'\draw (%.3f,0.15) arc[start angle=-90,end angle=%.2f,radius=0.65];' % (ax, -90 + ang)
    b += r'\node at (%.3f,%.3f) {%s};' % (ax + 0.95 * math.sin(a / 2), 0.8 - 0.95 * math.cos(a / 2), thl)
    b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % ((ax + ex) / 2 + 0.05, (0.8 + ey) / 2 + 0.1, ll)
    b += r'\filldraw[fill=gray!45,draw=black,thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (ex - 0.28, ey - 0.3, ex + 0.28, ey)
    b += r'\draw[%s] (0,-1.95) -- (%.3f,-1.95) node[midway,below,inner sep=2pt] {%s};' % (DA, ex, tr(L, ('圓周運動的半徑 $r$', 'radius $r$')))
    b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,-2.1);' % (ex, ey - 0.35, ex)
    return b + END


def rotor(L, rl):
    """轉筒機動遊戲（側視剖面）；乘客背貼筒壁，地板已降下。"""
    b = PIC + r'\draw[very thick] (-1.9,-0.4) -- (-1.9,3.0) (1.9,-0.4) -- (1.9,3.0);'
    b += r'\draw[dashed] (0,3.0) ellipse (1.9 and 0.3);'
    b += r'\draw[dashed] (0,-0.7) -- (0,3.5);'
    b += r'\draw[thick,%s] (-0.4,3.45) arc[start angle=200,end angle=340,x radius=0.42,y radius=0.16];' % AR
    b += r'\draw[thick,dashed] (-1.85,-0.9) -- (1.85,-0.9);'
    b += r'\node[below,inner sep=2pt,font=\footnotesize] at (0,-0.9) {%s};' % tr(L, ('地板（已降下）', 'floor (lowered)'))
    b += r'\filldraw[fill=white,draw=black,thick] (1.55,2.15) circle (0.22);'
    b += r'\draw[line width=2pt] (1.6,1.9) -- (1.65,0.9) (1.65,0.9) -- (1.55,0.1) (1.65,0.9) -- (1.8,0.1) (1.62,1.6) -- (1.35,1.1);'
    b += r'\draw[%s] (0,0.45) -- (1.9,0.45);' % DA
    b += r'\node[above,inner sep=2pt] at (0.85,0.45) {%s};' % rl
    return b + END


def bung(L):
    """以橡膠塞、玻璃管及砝碼驗證向心力的實驗裝置。"""
    t = {'zh': ('橡膠塞', '玻璃管', '砝碼', '標記', '尼龍線'), 'en': ('rubber bung', 'glass tube', 'slotted masses', 'marker', 'nylon string')}[L]
    b = PIC + r'\filldraw[fill=gray!10,draw=black,thick] (-0.1,-0.9) rectangle (0.1,0.8);'
    b += r'\draw[dashed] (0,0.9) ellipse (2.9 and 0.4);'
    b += r'\draw[thick] (0,0.8) -- (0,0.9) -- (2.9,0.9);'
    b += r'\filldraw[fill=gray!60,draw=black] (2.75,0.72) rectangle (3.15,1.08);'
    b += r'\node[above right,inner sep=2pt] at (2.95,1.08) {%s};' % t[0]
    b += r'\node[left,inner sep=4pt] at (-0.1,0.1) {%s};' % t[1]
    b += r'\draw[thick] (0,-0.9) -- (0,-2.0);'
    b += r'\filldraw[fill=white,draw=black] (-0.12,-1.25) rectangle (0.12,-1.12);'
    b += r'\draw (0.12,-1.18) -- (0.7,-1.18) node[right,inner sep=2pt] {%s};' % t[3]
    for i in range(3):
        b += r'\filldraw[fill=gray!40,draw=black] (-0.35,%.2f) rectangle (0.35,%.2f);' % (-2.0 - 0.18 * i, -2.18 - 0.18 * i)
    b += r'\node[right,inner sep=4pt] at (0.35,-2.27) {%s};' % t[2]
    return b + END


def table(L, rows, hw=2.6, cw=1.45):
    """rows: [(標題, [值...]), ...]（標題可為 (中, 英)）。"""
    ncol = len(rows[0][1]) + 1
    rh = 0.66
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, tr(L, h))
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, tr(L, v))
    return b + END


# ---------------- 題目 helper ----------------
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


Q = []

# =====================================================================
# MC（50）
# =====================================================================
CAR_CL = ('汽車從車後看，圓心在左方。', 'The car is viewed from behind; the centre of the circle is on the left.')

# MC1 易：平路轉彎所需摩擦力
m, v, r = 1350, 14, 70
f = m * v ** 2 / r
Q.append(mc(1,
    r'一輛質量 1350 kg 的汽車以勻速率 14 %s 在水平路面上轉彎，彎道可視為半徑 70 m 的圓弧（下圖從車後看，圓心在左方）。路面對汽車的側向摩擦力是多少？' % MS,
    r'A car of mass 1350 kg rounds a bend on a level road at a constant speed of 14 %s. The bend is an arc of a circle of radius 70 m (the figure shows the car from behind, with the centre on the left). What is the sideways friction acting on the car by the road?' % MS,
    N(f), [N(m * v / r), N(m * v ** 2 / r / 2), N(m * v ** 2 / 70 * 2)], 'A',
    r'摩擦力提供向心力：$f=\dfrac{mv^2}{r}=\dfrac{1350\times14^2}{70}=%s$ N。B：用了 $\dfrac{mv}{r}$；C、D：多除或多乘了 2。' % sf(f, 3),
    r'Friction provides the centripetal force: $f=\dfrac{mv^2}{r}=\dfrac{1350\times14^2}{70}=%s$ N. B: used $\dfrac{mv}{r}$; C, D: wrongly divided or multiplied by 2.' % sf(f, 3),
    **F(carrear)))
assert sf(f, 3) == '3780'

# MC2 易：判斷題（勻速率轉彎）
Q.append(mc(1,
    r'一輛單車在水平路面上以勻速率沿圓形彎道轉彎。下列哪些陳述是正確的？\\(1) 作用於單車（連車手）的合力指向圓心。\\(2) 單車的速度保持不變。\\(3) 路面對輪胎的側向摩擦力指向圓心。',
    r'A bicycle rounds a circular bend on a level road at constant speed. Which of the following statements are correct?\\(1) The net force on the bicycle (with the rider) points towards the centre of the circle.\\(2) The velocity of the bicycle is constant.\\(3) The sideways friction on the tyres by the road points towards the centre.',
    st('13'), [st('12'), st('23'), st('123')], 'B',
    r'勻速圓周運動的合力是向心力，指向圓心，在平路上由側向摩擦力提供，所以 (1)、(3) 正確。速率不變但方向不斷改變，速度不是恆定的，(2) 錯。',
    r'In uniform circular motion the net force is the centripetal force pointing to the centre; on a level road it is provided by sideways friction, so (1) and (3) are correct. The speed is constant but the direction keeps changing, so the velocity is not constant: (2) is wrong.'))

# MC3 易：轉盤上硬幣所受摩擦力的方向
Q.append(mc(1,
    r'下圖為一個水平轉盤的俯視圖。轉盤繞通過 O 的豎直軸以逆時針方向勻速轉動，硬幣 P 隨轉盤轉動而沒有滑動。在圖示的一刻，轉盤對 P 的摩擦力沿哪一個方向？',
    r'The figure shows the top view of a horizontal turntable rotating anticlockwise at a constant rate about a vertical axis through O. Coin P moves with the turntable without slipping. At the instant shown, in which direction is the friction acting on P by the turntable?',
    'D', ['A', 'B', 'C'], 'D',
    r'硬幣作勻速圓周運動，所需的向心力由摩擦力提供，所以摩擦力指向圓心 O（D）。A 是硬幣的速度方向；B 與速度方向相反；C 是「離心」方向，是常見錯誤。',
    r'The coin performs uniform circular motion and friction provides the centripetal force, so friction points towards the centre O (D). A is the direction of the velocity; B is opposite to the velocity; C is the "centrifugal" direction, a common misconception.',
    **F(turntop, [(1.35, 90, 'P')], opts=[(180, 'A'), (0, 'B'), (-90, 'D'), (90, 'C')])))

# MC4 易：錐擺擺錘受的力
Q.append(mc(1,
    r'一個擺錘以輕繩懸掛，在水平面上作勻速圓周運動（錐擺）。忽略空氣阻力。下列哪些力作用於擺錘？\\(1) 擺錘的重量\\(2) 繩的張力\\(3) 向心力',
    r'A bob hung by a light string moves in a horizontal circle at constant speed (a conical pendulum). Air resistance is negligible. Which of the following forces act on the bob?\\(1) the weight of the bob\\(2) the tension in the string\\(3) the centripetal force',
    st('12'), [st('2'), st('13'), st('123')], 'C',
    r'擺錘只受重量和張力兩個力。向心力不是另一種力，而是這兩個力的合力（即張力的水平分量），所以不應另外加上 (3)。',
    r'Only two forces act on the bob: its weight and the tension. The centripetal force is not an extra force; it is the resultant of these two forces (the horizontal component of the tension), so (3) should not be added.'))

# MC5 易：光滑傾斜路面的向心力來源
Q.append(mc(1,
    r'一輛汽車以某速率在光滑的傾斜彎道上沿水平圓周行駛，沒有沿斜面向上或向下滑動。汽車所需的向心力由甚麼提供？',
    r'A car travels along a horizontal circle on a smooth banked curve at a certain speed without sliding up or down the slope. What provides the centripetal force on the car?',
    ('路面對汽車的正向反作用力的水平分量', 'the horizontal component of the normal reaction on the car by the road'),
    [('汽車的重量沿斜面的分量', 'the component of the weight of the car along the slope'),
     ('路面對汽車的摩擦力', 'the friction on the car by the road'),
     ('汽車引擎產生的推動力', 'the driving force produced by the engine')], 'A',
    r'路面光滑，沒有摩擦力。汽車只受重量（豎直）和正向反作用力（垂直於路面），重量沒有水平分量，所以向心力由正向反作用力的水平分量提供。',
    r'The road is smooth, so there is no friction. The car is acted on only by its weight (vertical) and the normal reaction (perpendicular to the road). The weight has no horizontal component, so the centripetal force is the horizontal component of the normal reaction.'))

# MC6 易：半徑 3 倍，同速率
Q.append(mc(1,
    r'一輛汽車以速率 $v$ 駛過水平路面上半徑為 $r$ 的彎道，所需摩擦力為 $f$。之後汽車以相同速率 $v$ 駛過半徑為 $3r$ 的另一個水平彎道。所需的摩擦力是多少？',
    r'A car rounds a bend of radius $r$ on a level road at speed $v$, and the friction required is $f$. The car then rounds another level bend of radius $3r$ at the same speed $v$. What is the friction required?',
    r'$\dfrac{f}{3}$', [r'$\dfrac{f}{9}$', r'$3f$', r'$9f$'], 'A',
    r'$f=\dfrac{mv^2}{r}\propto\dfrac{1}{r}$，半徑變為 3 倍，摩擦力變為 $\dfrac{f}{3}$。B：誤以為與 $r^2$ 成反比；C、D：誤以為與 $r$ 或 $r^2$ 成正比。',
    r'$f=\dfrac{mv^2}{r}\propto\dfrac{1}{r}$; tripling the radius gives $\dfrac{f}{3}$. B: wrongly taken as inversely proportional to $r^2$; C, D: wrongly taken as proportional to $r$ or $r^2$.'))

# MC7 易：錐擺張力
m, th = 0.30, 25
Tn = m * G / math.cos(rad(th))
Q.append(mc(1,
    r'一個質量 0.30 kg 的擺錘作錐擺運動，繩與豎直線成 $25^\circ$，如下圖所示。繩的張力是多少？',
    r'A bob of mass 0.30 kg moves as a conical pendulum with the string at $25^\circ$ to the vertical, as shown. What is the tension in the string?',
    sf(Tn, 3) + ' N', [sf(m * G * math.cos(rad(th)), 3) + ' N', sf(m * G / math.sin(rad(th)), 3) + ' N', sf(m * G, 3) + ' N'], 'B',
    r'豎直方向沒有加速度：$T\cos25^\circ=mg$，$T=\dfrac{0.30\times9.81}{\cos25^\circ}=%s$ N。A：寫成 $mg\cos\theta$；C：誤用 $\sin\theta$；D：誤以為張力等於重量。' % sf(Tn, 3),
    r'No vertical acceleration: $T\cos25^\circ=mg$, $T=\dfrac{0.30\times9.81}{\cos25^\circ}=%s$ N. A: wrote $mg\cos\theta$; C: used $\sin\theta$ wrongly; D: tension wrongly taken as equal to the weight.' % sf(Tn, 3),
    **F(cone, 25, thl=r'$25^\circ$', ml='0.30 kg')))

# MC8 易：轉盤兩硬幣加速度比
Q.append(mc(1,
    r'兩枚硬幣 A 和 B 放在水平轉盤上，與轉軸相距分別為 $r$ 和 $3r$，隨轉盤轉動而沒有滑動。B 的向心加速度是 A 的多少倍？',
    r'Two coins A and B are placed on a horizontal turntable at distances $r$ and $3r$ from the axis respectively, and move with the turntable without slipping. The centripetal acceleration of B is how many times that of A?',
    '3', [r'$\dfrac{1}{3}$', '1', '9'], 'C',
    r'同一轉盤上各點的角速度 $\omega$ 相同，$a=r\omega^2\propto r$，所以 B 的加速度是 A 的 3 倍。A：用了 $a=\dfrac{v^2}{r}$ 卻把 $v$ 當作相同；B：誤以為加速度相同；D：誤以為與 $r^2$ 成正比。',
    r'All points on the turntable have the same $\omega$, and $a=r\omega^2\propto r$, so B has 3 times the acceleration of A. A: used $a=\dfrac{v^2}{r}$ with $v$ wrongly taken as equal; B: accelerations wrongly taken as equal; D: wrongly taken as proportional to $r^2$.'))

# MC9 易：平路最高速率
fm, m, r = 7200, 1200, 50
vm = math.sqrt(fm * r / m)
Q.append(mc(1,
    r'一輛質量 1200 kg 的汽車駛過水平路面上半徑 50 m 的彎道，路面對輪胎可提供的最大側向摩擦力為 7200 N。汽車不打滑的最高速率是多少？',
    r'A car of mass 1200 kg rounds a bend of radius 50 m on a level road. The maximum sideways friction the road can provide on the tyres is 7200 N. What is the maximum speed of the car without skidding?',
    sf(vm, 3) + ' ' + MS, [sf(fm * r / m, 3) + ' ' + MS, sf(math.sqrt(fm / (m * r)), 3) + ' ' + MS, sf(math.sqrt(fm * m / r), 3) + ' ' + MS], 'D',
    r'$f_{\max}=\dfrac{mv^2}{r}$，$v=\sqrt{\dfrac{7200\times50}{1200}}=%s$ %s。A：忘記開方；B：把 $r$ 放在分母；C：把 $m$ 和 $r$ 的位置倒轉。' % (sf(vm, 3), MS),
    r'$f_{\max}=\dfrac{mv^2}{r}$, $v=\sqrt{\dfrac{7200\times50}{1200}}=%s$ %s. A: forgot the square root; B: put $r$ in the denominator; C: swapped $m$ and $r$.' % (sf(vm, 3), MS)))

# MC10 易：飛機轉彎的向心力
Q.append(mc(1,
    r'一架飛機在水平面上沿圓形路徑以勻速率轉彎，機身向圓心一側傾斜，升力垂直於機翼。飛機所需的向心力由甚麼提供？',
    r'An aircraft turns along a horizontal circular path at constant speed with its body tilted towards the centre. The lift is perpendicular to the wings. What provides the centripetal force on the aircraft?',
    ('升力的水平分量', 'the horizontal component of the lift'),
    [('升力的豎直分量', 'the vertical component of the lift'),
     ('飛機的重量', 'the weight of the aircraft'),
     ('引擎的推力', 'the thrust of the engines')], 'B',
    r'升力傾向圓心，其豎直分量與重量平衡，水平分量指向圓心，提供向心力。重量豎直向下，不能提供水平的向心力；推力沿飛行方向（切線方向）。',
    r'The lift is tilted towards the centre. Its vertical component balances the weight and its horizontal component points to the centre, providing the centripetal force. The weight is vertical and cannot provide a horizontal force; the thrust acts along the direction of flight (tangential).'))

# MC11 易：光滑桌面小孔
m, M = 0.15, 0.30
Q.append(mc(1,
    r'一個質量 0.15 kg 的小圓盤放在光滑水平桌面上，以輕繩穿過桌面中央的小孔連接一個質量 0.30 kg 的重物。小圓盤繞小孔作勻速圓周運動，重物保持靜止。小圓盤所受的向心力是多少？',
    r'A small puck of mass 0.15 kg on a smooth horizontal table is connected by a light string through a small hole at the centre of the table to a hanging mass of 0.30 kg. The puck moves in a circle about the hole at constant speed while the hanging mass stays at rest. What is the centripetal force on the puck?',
    sf(M * G, 3) + ' N', [sf(m * G, 3) + ' N', sf((M + m) * G, 3) + ' N', '0.30 N'], 'A',
    r'重物靜止，繩的張力 $=Mg=0.30\times9.81=%s$ N，張力就是小圓盤的向心力。B：用了小圓盤的重量；C：把兩個重量相加；D：忘記乘 $g$。' % sf(M * G, 3),
    r'The hanging mass is at rest, so the tension $=Mg=0.30\times9.81=%s$ N, and the tension is the centripetal force on the puck. B: used the weight of the puck; C: added the two weights; D: forgot to multiply by $g$.' % sf(M * G, 3)))

# MC12 易：哪些因素影響光滑傾斜路面的設計速率
Q.append(mc(1,
    r'一條光滑的傾斜彎道設計成讓汽車以某速率轉彎時無需摩擦力。下列哪些因素會影響這個設計速率？\\(1) 路面的傾斜角\\(2) 彎道的半徑\\(3) 汽車的質量',
    r'A smooth banked curve is designed so that cars rounding it at a certain speed need no friction. Which of the following factors affect this design speed?\\(1) the angle of banking\\(2) the radius of the bend\\(3) the mass of the car',
    st('12'), [st('1'), st('123'), st('23')], 'A',
    r'$\tan\theta=\dfrac{v^2}{rg}$，即 $v=\sqrt{rg\tan\theta}$，只與 $\theta$ 和 $r$ 有關；推導時 $m$ 互相抵消，與汽車質量無關。',
    r'$\tan\theta=\dfrac{v^2}{rg}$, i.e. $v=\sqrt{rg\tan\theta}$, which depends only on $\theta$ and $r$; $m$ cancels out in the derivation, so the mass of the car does not matter.'))

# MC13 易：旋轉木馬上小孩的向心加速度
r, Tp = 2.5, 5.0
a = 4 * PI ** 2 * r / Tp ** 2
Q.append(mc(1,
    r'一名小孩坐在旋轉木馬上，與轉軸相距 2.5 m。旋轉木馬每 5.0 s 轉一圈。小孩的向心加速度是多少？',
    r'A child sits on a merry-go-round 2.5 m from the axis. The merry-go-round makes one revolution every 5.0 s. What is the centripetal acceleration of the child?',
    sf(a, 3) + ' ' + MS2, [sf(2 * PI * r / Tp, 3) + ' ' + MS2, sf(r / Tp ** 2, 3) + ' ' + MS2, sf(2 * PI * r / Tp ** 2, 3) + ' ' + MS2], 'C',
    r'$\omega=\dfrac{2\pi}{T}=\dfrac{2\pi}{5.0}=%s$ %s，$a=r\omega^2=2.5\times%s^2=%s$ %s。A：算出的是速率 $v$；B：漏了 $(2\pi)^2$；D：只乘了一個 $2\pi$。' % (sf(2 * PI / Tp, 3), RS, sf(2 * PI / Tp, 3), sf(a, 3), MS2),
    r'$\omega=\dfrac{2\pi}{T}=\dfrac{2\pi}{5.0}=%s$ %s, $a=r\omega^2=2.5\times%s^2=%s$ %s. A: this is the speed $v$; B: missed $(2\pi)^2$; D: multiplied by $2\pi$ only once.' % (sf(2 * PI / Tp, 3), RS, sf(2 * PI / Tp, 3), sf(a, 3), MS2)))

# MC14 易：錐擺向心力 = T sinθ
Tn, th = 2.5, 35
Q.append(mc(1,
    r'一個錐擺的繩與豎直線成 $35^\circ$，繩的張力為 2.5 N。擺錘所受的向心力是多少？',
    r'The string of a conical pendulum makes $35^\circ$ with the vertical and the tension in the string is 2.5 N. What is the centripetal force on the bob?',
    sf(Tn * math.sin(rad(th)), 3) + ' N', [sf(Tn * math.cos(rad(th)), 3) + ' N', sf(Tn * math.tan(rad(th)), 3) + ' N', '2.50 N'], 'A',
    r'向心力是張力的水平分量：$T\sin35^\circ=2.5\sin35^\circ=%s$ N。B 是張力的豎直分量（等於重量）；C：誤用 $\tan\theta$；D：誤以為整個張力都是向心力。' % sf(Tn * math.sin(rad(th)), 3),
    r'The centripetal force is the horizontal component of the tension: $T\sin35^\circ=2.5\sin35^\circ=%s$ N. B is the vertical component (equal to the weight); C: used $\tan\theta$ wrongly; D: the whole tension wrongly taken as the centripetal force.' % sf(Tn * math.sin(rad(th)), 3)))

# MC15 易：轉盤上兩點
Q.append(mc(1,
    r'兩枚硬幣 P 和 Q 放在以固定角速度轉動的水平轉盤上，P 與轉軸相距 $r$，Q 與轉軸相距 $2r$，兩者都沒有滑動。下列哪些陳述是正確的？\\(1) P 和 Q 的角速度相同。\\(2) Q 的速率較 P 的大。\\(3) P 和 Q 的向心加速度相同。',
    r'Two coins P and Q are on a horizontal turntable rotating at a constant angular velocity. P is at distance $r$ and Q at distance $2r$ from the axis, and neither slips. Which of the following statements are correct?\\(1) P and Q have the same angular velocity.\\(2) Q has a larger speed than P.\\(3) P and Q have the same centripetal acceleration.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'同一轉盤上 $\omega$ 相同，(1) 正確；$v=r\omega$，Q 的 $r$ 較大，速率較大，(2) 正確；$a=r\omega^2$，Q 的加速度是 P 的 2 倍，(3) 錯。',
    r'$\omega$ is the same on the same turntable, so (1) is correct; $v=r\omega$ and Q has the larger $r$, so (2) is correct; $a=r\omega^2$, so Q has twice the acceleration of P and (3) is wrong.'))

# ---------------- MC 中 ----------------
# MC16 中：rpm 換算，轉盤摩擦力
m, r, n = 0.050, 0.10, 45
w = 2 * PI * n / 60
f = m * r * w ** 2
Q.append(mc(2,
    r'一個質量 0.050 kg 的小物件放在唱盤上，與轉軸相距 0.10 m。唱盤每分鐘轉 45 圈，物件沒有滑動。唱盤對物件的摩擦力是多少？',
    r'A small object of mass 0.050 kg is placed on a record turntable 0.10 m from the axis. The turntable makes 45 revolutions per minute and the object does not slip. What is the friction acting on the object by the turntable?',
    sf(f, 3) + ' N', [sf(m * r * 45 ** 2, 3) + ' N', sf(m * r * 0.75 ** 2, 3) + ' N', sf(m * r * w, 3) + ' N'], 'C',
    r'$\omega=\dfrac{45\times2\pi}{60}=%s$ %s，$f=mr\omega^2=0.050\times0.10\times%s^2=%s$ N。A：直接以 45 作 $\omega$；B：只換成每秒圈數 0.75，未乘 $2\pi$；D：$\omega$ 沒有平方。' % (sf(w, 3), RS, sf(w, 3), sf(f, 3)),
    r'$\omega=\dfrac{45\times2\pi}{60}=%s$ %s, $f=mr\omega^2=0.050\times0.10\times%s^2=%s$ N. A: used 45 directly as $\omega$; B: converted only to 0.75 rev per second without multiplying by $2\pi$; D: $\omega$ not squared.' % (sf(w, 3), RS, sf(w, 3), sf(f, 3))))

# MC17 中：傾斜路面設計速率
r, th = 120, 12
v = math.sqrt(r * G * math.tan(rad(th)))
Q.append(mc(2,
    r'一條光滑的傾斜彎道的半徑為 120 m，路面與水平成 $12^\circ$，如下圖所示（橫截面）。汽車以哪一個速率沿水平圓周轉彎時，不會沿斜面向上或向下滑動？',
    r'A smooth banked curve has a radius of 120 m and the road surface makes $12^\circ$ with the horizontal, as shown in the cross-section. At what speed can a car travel round the bend in a horizontal circle without sliding up or down the slope?',
    sf(v, 3) + ' ' + MS, [sf(r * G * math.tan(rad(th)), 3) + ' ' + MS, sf(math.sqrt(r * G / math.tan(rad(th))), 3) + ' ' + MS, sf(math.sqrt(r * math.tan(rad(th))), 3) + ' ' + MS], 'D',
    r'$R\sin\theta=\dfrac{mv^2}{r}$，$R\cos\theta=mg$，所以 $\tan\theta=\dfrac{v^2}{rg}$，$v=\sqrt{120\times9.81\times\tan12^\circ}=%s$ %s。A：忘記開方；B：把 $\tan\theta$ 放在分母；C：漏了 $g$。' % (sf(v, 3), MS),
    r'$R\sin\theta=\dfrac{mv^2}{r}$ and $R\cos\theta=mg$, so $\tan\theta=\dfrac{v^2}{rg}$, $v=\sqrt{120\times9.81\times\tan12^\circ}=%s$ %s. A: forgot the square root; B: put $\tan\theta$ in the denominator; C: missed $g$.' % (sf(v, 3), MS),
    **F(bank, 12, thl=r'$12^\circ$')))

# MC18 中：傾斜路面角度
v, r = 20, 90
tq = v ** 2 / (r * G)
Q.append(mc(2,
    r'工程師要設計一條半徑 90 m 的傾斜彎道，使汽車以 20 %s 轉彎時無需摩擦力。路面與水平所成的角應是多少？' % MS,
    r'An engineer designs a banked curve of radius 90 m so that cars rounding it at 20 %s need no friction. What angle should the road surface make with the horizontal?' % MS,
    dg(deg(math.atan(tq))), [dg(deg(math.asin(tq))), dg(deg(math.atan(1 / tq))), dg(deg(math.atan(v / (r * G))))], 'A',
    r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{20^2}{90\times9.81}=%s$，$\theta=$ %s。B：誤用 $\sin\theta$；C：把比例倒轉；D：$v$ 沒有平方。' % (sf(tq, 3), dg(deg(math.atan(tq)))),
    r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{20^2}{90\times9.81}=%s$, $\theta=$ %s. B: used $\sin\theta$ wrongly; C: ratio inverted; D: $v$ not squared.' % (sf(tq, 3), dg(deg(math.atan(tq))))))

# MC19 中：錐擺速率
Ls, th = 0.60, 30
r = Ls * math.sin(rad(th))
v = math.sqrt(G * r * math.tan(rad(th)))
Q.append(mc(2,
    r'一個錐擺的繩長 0.60 m，繩與豎直線成 $30^\circ$，如下圖所示。擺錘的速率是多少？',
    r'A conical pendulum has a string of length 0.60 m making $30^\circ$ with the vertical, as shown. What is the speed of the bob?',
    sf(v, 3) + ' ' + MS, [sf(math.sqrt(G * Ls * math.tan(rad(th))), 3) + ' ' + MS, sf(math.sqrt(G * r * math.sin(rad(th))), 3) + ' ' + MS,
                          sf(math.sqrt(G * Ls * math.cos(rad(th)) * math.tan(rad(th))), 3) + ' ' + MS], 'B',
    r'半徑 $r=0.60\sin30^\circ=%s$ m；$\tan\theta=\dfrac{v^2}{rg}$，$v=\sqrt{9.81\times%s\times\tan30^\circ}=%s$ %s。A：以繩長作半徑；C：誤用 $\sin\theta$；D：半徑誤用 $L\cos\theta$。' % (sf(r, 2), sf(r, 2), sf(v, 3), MS),
    r'Radius $r=0.60\sin30^\circ=%s$ m; $\tan\theta=\dfrac{v^2}{rg}$, $v=\sqrt{9.81\times%s\times\tan30^\circ}=%s$ %s. A: string length used as the radius; C: used $\sin\theta$ wrongly; D: radius wrongly taken as $L\cos\theta$.' % (sf(r, 2), sf(r, 2), sf(v, 3), MS),
    **F(cone, 30, sl='0.60 m', thl=r'$30^\circ$')))

# MC20 中：平路最高速率（摩擦力為重量的 0.75 倍）
k, r = 0.75, 40
v = math.sqrt(k * G * r)
Q.append(mc(2,
    r'在乾爽的水平路面上，路面對輪胎可提供的最大側向摩擦力是汽車重量的 0.75 倍。汽車駛過半徑 40 m 的彎道而不打滑的最高速率是多少？',
    r'On a dry level road, the maximum sideways friction the road can provide on the tyres is 0.75 times the weight of the car. What is the maximum speed at which the car can round a bend of radius 40 m without skidding?',
    sf(v, 3) + ' ' + MS, [sf(k * G * r, 3) + ' ' + MS, sf(math.sqrt(G * r), 3) + ' ' + MS, sf(math.sqrt(k * r), 3) + ' ' + MS], 'D',
    r'$0.75mg=\dfrac{mv^2}{r}$，$m$ 抵消：$v=\sqrt{0.75\times9.81\times40}=%s$ %s。A：忘記開方；B：漏了 0.75；C：漏了 $g$。' % (sf(v, 3), MS),
    r'$0.75mg=\dfrac{mv^2}{r}$ and $m$ cancels: $v=\sqrt{0.75\times9.81\times40}=%s$ %s. A: forgot the square root; B: missed 0.75; C: missed $g$.' % (sf(v, 3), MS)))

# MC21 中：最大摩擦力 → 最大每分鐘轉數
fm, m, r = 0.060, 0.040, 0.15
w = math.sqrt(fm / (m * r))
rpm = w * 60 / (2 * PI)
Q.append(mc(2,
    r'一枚質量 0.040 kg 的硬幣放在水平轉盤上，與轉軸相距 0.15 m。轉盤對硬幣可提供的最大摩擦力為 0.060 N。硬幣不滑動時，轉盤每分鐘最多可轉多少圈？',
    r'A coin of mass 0.040 kg is placed on a horizontal turntable 0.15 m from the axis. The maximum friction the turntable can provide on the coin is 0.060 N. What is the maximum number of revolutions per minute of the turntable for the coin not to slip?',
    sf(rpm, 3), [sf(w, 3), sf(w ** 2, 3), sf(w * 60, 3)], 'B',
    r'$\omega=\sqrt{\dfrac{f}{mr}}=\sqrt{\dfrac{0.060}{0.040\times0.15}}=%s$ %s；每分鐘圈數 $=\dfrac{%s\times60}{2\pi}=%s$。A：沒有換算 $\omega$；C：忘記開方；D：乘 60 但沒有除以 $2\pi$。' % (sf(w, 3), RS, sf(w, 3), sf(rpm, 3)),
    r'$\omega=\sqrt{\dfrac{f}{mr}}=\sqrt{\dfrac{0.060}{0.040\times0.15}}=%s$ %s; revolutions per minute $=\dfrac{%s\times60}{2\pi}=%s$. A: $\omega$ not converted; C: forgot the square root; D: multiplied by 60 without dividing by $2\pi$.' % (sf(w, 3), RS, sf(w, 3), sf(rpm, 3))))

# MC22 中：硬幣移到 2 倍距離，最大角速度
Q.append(mc(2,
    r'一枚硬幣放在水平轉盤上，與轉軸相距 $r$。轉盤的角速度慢慢增加，當角速度達到 $\omega$ 時硬幣開始滑動。若把硬幣放在與轉軸相距 $2r$ 處再做一次，硬幣開始滑動時轉盤的角速度是多少？（最大摩擦力不變。）',
    r'A coin is placed on a horizontal turntable at a distance $r$ from the axis. The angular velocity of the turntable is increased slowly and the coin starts to slip when it reaches $\omega$. The coin is then placed at a distance $2r$ from the axis and the experiment is repeated. At what angular velocity does the coin start to slip? (The maximum friction is unchanged.)',
    r'$\dfrac{\omega}{\sqrt{2}}$', [r'$\dfrac{\omega}{2}$', r'$\sqrt{2}\,\omega$', r'$2\omega$'], 'A',
    r'$f_{\max}=mr\omega^2$ 不變，所以 $\omega^2\propto\dfrac{1}{r}$：$\omega^{\prime}=\dfrac{\omega}{\sqrt{2}}$。B：漏了開方；C、D：以為距離較遠反而較難滑動。',
    r'$f_{\max}=mr\omega^2$ is unchanged, so $\omega^2\propto\dfrac{1}{r}$: $\omega^{\prime}=\dfrac{\omega}{\sqrt{2}}$. B: missed the square root; C, D: wrongly thought a larger distance makes slipping harder.'))

# MC23 中：飛機轉彎半徑
v, th = 120, 25
r = v ** 2 / (G * math.tan(rad(th)))
Q.append(mc(2,
    r'一架飛機以 120 %s 在水平面上轉彎，機翼與水平成 $25^\circ$，升力垂直於機翼，如下圖所示（從機尾看）。轉彎的半徑是多少？' % MS,
    r'An aircraft turns in a horizontal circle at 120 %s with its wings at $25^\circ$ to the horizontal. The lift is perpendicular to the wings, as shown (viewed from behind). What is the radius of the turn?' % MS,
    '$%s$ m' % sci(r, 3), ['$%s$ m' % sci(v ** 2 / (G * math.sin(rad(th))), 3), '$%s$ m' % sci(v ** 2 * math.tan(rad(th)) / G, 3), '$%s$ m' % sci(v ** 2 / G, 3)], 'C',
    r'$L\cos\theta=mg$，$L\sin\theta=\dfrac{mv^2}{r}$，所以 $r=\dfrac{v^2}{g\tan\theta}=\dfrac{120^2}{9.81\tan25^\circ}=%s$ m。A：誤用 $\sin\theta$；B：把 $\tan\theta$ 放在分子；D：漏了 $\tan\theta$。' % sci(r, 3),
    r'$L\cos\theta=mg$ and $L\sin\theta=\dfrac{mv^2}{r}$, so $r=\dfrac{v^2}{g\tan\theta}=\dfrac{120^2}{9.81\tan25^\circ}=%s$ m. A: used $\sin\theta$ wrongly; B: put $\tan\theta$ in the numerator; D: missed $\tan\theta$.' % sci(r, 3),
    **F(plane, 25, thl=r'$25^\circ$')))

# MC24 中：60° 轉彎，升力是重量多少倍
Q.append(mc(2,
    r'一架飛機在水平面上以勻速率轉彎，機翼與水平成 $60^\circ$，升力垂直於機翼。升力是飛機重量的多少倍？',
    r'An aircraft turns in a horizontal circle at constant speed with its wings at $60^\circ$ to the horizontal. The lift is perpendicular to the wings. The lift is how many times the weight of the aircraft?',
    sf(1 / math.cos(rad(60)), 3), [sf(math.cos(rad(60)), 3), sf(1 / math.sin(rad(60)), 3), sf(math.tan(rad(60)), 3)], 'D',
    r'豎直方向平衡：$L\cos60^\circ=mg$，$\dfrac{L}{mg}=\dfrac{1}{\cos60^\circ}=2.00$。A：寫成 $\cos60^\circ$；B：誤用 $\sin$；C：$\tan60^\circ$ 是向心力與重量之比。',
    r'Vertical balance: $L\cos60^\circ=mg$, $\dfrac{L}{mg}=\dfrac{1}{\cos60^\circ}=2.00$. A: wrote $\cos60^\circ$; B: used $\sin$ wrongly; C: $\tan60^\circ$ is the ratio of the centripetal force to the weight.'))

# MC25 中：光滑桌面小孔 → 速率
m, M, r = 0.25, 0.40, 0.60
v = math.sqrt(M * G * r / m)
Q.append(mc(2,
    r'下圖中，質量 $m=%s$ kg 的小圓盤放在光滑水平桌面上，以輕繩穿過小孔連接質量 $M=%s$ kg 的重物。小圓盤繞小孔作半徑 %s m 的勻速圓周運動，重物保持靜止。小圓盤的速率是多少？' % (sf(m, 2), sf(M, 2), sf(r, 2)),
    r'In the figure, a puck of mass $m=%s$ kg on a smooth horizontal table is connected by a light string through a small hole to a hanging mass $M=%s$ kg. The puck moves at constant speed in a circle of radius %s m about the hole while the hanging mass stays at rest. What is the speed of the puck?' % (sf(m, 2), sf(M, 2), sf(r, 2)),
    sf(v, 3) + ' ' + MS, [sf(math.sqrt(m * G * r / M), 3) + ' ' + MS, sf(M * G * r / m, 3) + ' ' + MS, sf(math.sqrt(M * G / (m * r)), 3) + ' ' + MS], 'A',
    r'$Mg=\dfrac{mv^2}{r}$：$v=\sqrt{\dfrac{%s\times9.81\times%s}{%s}}=%s$ %s。B：把兩個質量倒轉；C：忘記開方；D：把 $r$ 放在分母（算出的是 $\omega$）。' % (sf(M, 2), sf(r, 2), sf(m, 2), sf(v, 3), MS),
    r'$Mg=\dfrac{mv^2}{r}$: $v=\sqrt{\dfrac{%s\times9.81\times%s}{%s}}=%s$ %s. B: masses swapped; C: forgot the square root; D: put $r$ in the denominator (this gives $\omega$).' % (sf(M, 2), sf(r, 2), sf(m, 2), sf(v, 3), MS),
    **F(puck, '$m$', '$M$', '%s m' % sf(r, 2))))

# MC26 中：小孔，半徑加倍
Q.append(mc(2,
    r'一個小圓盤在光滑水平桌面上繞小孔作勻速圓周運動，繩穿過小孔連接一個靜止的下垂重物。若重物不變，而小圓盤改為繞半徑加倍的圓周運動（重物仍保持靜止），小圓盤的速率變為原來的多少倍？',
    r'A puck moves at constant speed in a circle about a small hole on a smooth horizontal table. The string passes through the hole to a hanging mass at rest. If the hanging mass is unchanged but the puck now moves in a circle of twice the radius (the hanging mass is still at rest), the speed of the puck becomes how many times the original?',
    r'$\sqrt{2}$', ['2', r'$\dfrac{1}{\sqrt{2}}$', '1'], 'A',
    r'張力仍等於 $Mg$，即向心力不變：$\dfrac{mv^2}{r}$ 不變，$v^2\propto r$，所以 $v$ 變為 $\sqrt{2}$ 倍。B：漏了開方；C：誤以為 $v^2\propto\dfrac{1}{r}$；D：誤以為速率不變。',
    r'The tension is still $Mg$, so the centripetal force is unchanged: $\dfrac{mv^2}{r}$ is constant, $v^2\propto r$, and $v$ becomes $\sqrt{2}$ times. B: missed the square root; C: wrongly took $v^2\propto\dfrac{1}{r}$; D: speed wrongly taken as unchanged.'))

# MC27 中：km/h 換算
m, vk, r = 1000, 54, 45
v = vk / 3.6
f = m * v ** 2 / r
Q.append(mc(2,
    r'一輛質量 1000 kg 的汽車以 54 km h$^{-1}$ 駛過水平路面上半徑 45 m 的彎道。路面須對汽車提供多大的側向摩擦力？',
    r'A car of mass 1000 kg rounds a bend of radius 45 m on a level road at 54 km h$^{-1}$. How large a sideways friction must the road provide on the car?',
    N(f), [N(m * vk ** 2 / r), N(m * v / r), N(m * v ** 2 / (2 * r))], 'C',
    r'$v=\dfrac{54}{3.6}=15$ %s，$f=\dfrac{mv^2}{r}=\dfrac{1000\times15^2}{45}=%s$ N。A：沒有把 km h$^{-1}$ 換成 %s；B：用了 $\dfrac{mv}{r}$；D：多除了 2。' % (MS, sf(f, 3), MS),
    r'$v=\dfrac{54}{3.6}=15$ %s, $f=\dfrac{mv^2}{r}=\dfrac{1000\times15^2}{45}=%s$ N. A: km h$^{-1}$ not converted to %s; B: used $\dfrac{mv}{r}$; D: wrongly divided by 2.' % (MS, sf(f, 3), MS)))

# MC28 中：判斷題（最大摩擦力與重量成正比）
Q.append(mc(2,
    r'在水平路面上，路面對輪胎可提供的最大側向摩擦力是車輛重量的 $k$ 倍。下列哪些改變會令車輛駛過彎道而不打滑的最高速率增加？\\(1) 彎道的半徑較大\\(2) 車輛的質量較大\\(3) 改用抓地力較佳的輪胎，令 $k$ 增大',
    r'On a level road, the maximum sideways friction the road can provide on the tyres is $k$ times the weight of the vehicle. Which of the following changes would increase the maximum speed at which the vehicle can round a bend without skidding?\\(1) a larger radius of the bend\\(2) a larger mass of the vehicle\\(3) tyres with better grip so that $k$ increases',
    st('13'), [st('1'), st('12'), st('123')], 'B',
    r'$kmg=\dfrac{mv^2}{r}$，$v_{\max}=\sqrt{kgr}$：$r$ 或 $k$ 增大都令 $v_{\max}$ 增加；$m$ 抵消，質量較大不會改變最高速率，(2) 錯。',
    r'$kmg=\dfrac{mv^2}{r}$, $v_{\max}=\sqrt{kgr}$: a larger $r$ or $k$ increases $v_{\max}$; $m$ cancels, so a larger mass does not change the maximum speed and (2) is wrong.'))

# MC29 中：貨車在傾斜路面
Q.append(mc(2,
    r'一輛汽車以速率 $v$ 駛過一條光滑的傾斜彎道時，剛好不會沿斜面向上或向下滑動。一輛質量為汽車 3 倍的貨車要在同一彎道上同樣不滑動，它的速率應是多少？',
    r'A car rounding a smooth banked curve at speed $v$ just does not slide up or down the slope. A lorry of 3 times the mass of the car is to round the same curve without sliding. What should its speed be?',
    '$v$', [r'$\sqrt{3}\,v$', r'$\dfrac{v}{\sqrt{3}}$', '$3v$'], 'D',
    r'$\tan\theta=\dfrac{v^2}{rg}$，與質量無關，所以貨車的速率同樣是 $v$。其他選項都誤以為設計速率與質量有關。',
    r'$\tan\theta=\dfrac{v^2}{rg}$ does not involve the mass, so the lorry should also travel at $v$. The other options wrongly assume that the design speed depends on mass.'))

# MC30 中：傾斜路面的正向反作用力
m, th = 1500, 18
R = m * G / math.cos(rad(th))
Q.append(mc(2,
    r'一輛質量 1500 kg 的汽車在光滑的傾斜彎道上以設計速率轉彎，路面與水平成 $18^\circ$。路面對汽車的正向反作用力是多少？',
    r'A car of mass 1500 kg rounds a smooth banked curve at its design speed. The road makes $18^\circ$ with the horizontal. What is the normal reaction on the car by the road?',
    N(R), [N(m * G * math.cos(rad(th))), N(m * G), N(m * G / math.sin(rad(th)))], 'C',
    r'豎直方向平衡：$R\cos18^\circ=mg$，$R=\dfrac{1500\times9.81}{\cos18^\circ}=%s$ N。A：寫成 $mg\cos\theta$（斜面上靜止物體的情況）；B：誤以為等於重量；D：誤用 $\sin\theta$。' % sci(R, 3),
    r'Vertical balance: $R\cos18^\circ=mg$, $R=\dfrac{1500\times9.81}{\cos18^\circ}=%s$ N. A: wrote $mg\cos\theta$ (the case of a block at rest on an incline); B: wrongly taken as equal to the weight; D: used $\sin\theta$ wrongly.' % sci(R, 3)))

# MC31 中：錐擺角度（由 ω 和 r）
w, r = 5.0, 0.30
tq = w ** 2 * r / G
Q.append(mc(2,
    r'一個錐擺的擺錘以角速度 5.0 %s 作半徑 0.30 m 的水平圓周運動。繩與豎直線所成的角是多少？' % RS,
    r'The bob of a conical pendulum moves in a horizontal circle of radius 0.30 m with an angular velocity of 5.0 %s. What angle does the string make with the vertical?' % RS,
    dg(deg(math.atan(tq))), [dg(deg(math.asin(tq))), dg(deg(math.acos(tq))), dg(deg(math.atan(w * r / G)))], 'B',
    r'$T\sin\theta=mr\omega^2$，$T\cos\theta=mg$，$\tan\theta=\dfrac{r\omega^2}{g}=\dfrac{0.30\times5.0^2}{9.81}=%s$，$\theta=$ %s。A：誤用 $\sin\theta$；C：誤用 $\cos\theta$；D：$\omega$ 沒有平方。' % (sf(tq, 3), dg(deg(math.atan(tq)))),
    r'$T\sin\theta=mr\omega^2$ and $T\cos\theta=mg$, $\tan\theta=\dfrac{r\omega^2}{g}=\dfrac{0.30\times5.0^2}{9.81}=%s$, $\theta=$ %s. A: used $\sin\theta$ wrongly; C: used $\cos\theta$ wrongly; D: $\omega$ not squared.' % (sf(tq, 3), dg(deg(math.atan(tq))))))

# MC32 中：最小半徑
v, k = 25, 0.80
r = v ** 2 / (k * G)
Q.append(mc(2,
    r'一輛電單車以 25 %s 駛過水平彎道。路面對輪胎可提供的最大側向摩擦力是電單車（連車手）重量的 0.80 倍。彎道的半徑最少要多大，電單車才不會打滑？' % MS,
    r'A motorcycle rounds a level bend at 25 %s. The maximum sideways friction the road can provide on the tyres is 0.80 times the weight of the motorcycle (with the rider). What is the minimum radius of the bend for the motorcycle not to skid?' % MS,
    sf(r, 3) + ' m', [sf(v ** 2 / G, 3) + ' m', sf(k * v ** 2 / G, 3) + ' m', sf(v / (k * G), 3) + ' m'], 'D',
    r'$0.80mg=\dfrac{mv^2}{r}$，$r=\dfrac{25^2}{0.80\times9.81}=%s$ m。A：漏了 0.80；B：把 0.80 乘在分子；C：$v$ 沒有平方。' % sf(r, 3),
    r'$0.80mg=\dfrac{mv^2}{r}$, $r=\dfrac{25^2}{0.80\times9.81}=%s$ m. A: missed 0.80; B: multiplied by 0.80 instead of dividing; C: $v$ not squared.' % sf(r, 3)))

# MC33 中：錐擺合力方向
Q.append(mc(2,
    r'一個擺錘作錐擺運動，在水平面上以勻速率作圓周運動。作用於擺錘的合力沿哪一個方向？',
    r'A bob moves as a conical pendulum in a horizontal circle at constant speed. In which direction is the resultant force on the bob?',
    ('水平指向圓周的圓心', 'horizontally towards the centre of the circle'),
    [('沿繩指向懸點', 'along the string towards the point of suspension'),
     ('豎直向上', 'vertically upwards'),
     ('沿圓周的切線方向', 'along the tangent to the circle')], 'C',
    r'擺錘在水平面上作勻速圓周運動，加速度水平指向圓心，所以合力（張力與重量的合力）也水平指向圓心。A 是張力的方向，不是合力的方向；豎直方向的合力為零；切線方向沒有加速度。',
    r'The bob performs uniform circular motion in a horizontal plane, so its acceleration, and hence the resultant of the tension and the weight, points horizontally to the centre. A is the direction of the tension only; the vertical resultant is zero; there is no tangential acceleration.'))

# MC34 中：轉筒乘客的摩擦力
m, r, w = 50, 2.2, 3.0
R = m * r * w ** 2
Q.append(mc(2,
    r'在一個轉筒機動遊戲中，質量 50 kg 的乘客背貼筒壁，隨轉筒以角速度 3.0 %s 作半徑 2.2 m 的水平圓周運動。地板降下後乘客沒有滑下。筒壁對乘客的摩擦力是多少？' % RS,
    r'In a rotor ride, a passenger of mass 50 kg stands with his back against the wall and moves with the drum in a horizontal circle of radius 2.2 m at an angular velocity of 3.0 %s. After the floor is lowered, the passenger does not slide down. What is the friction acting on the passenger by the wall?' % RS,
    sf(m * G, 3) + ' N', [sf(R, 3) + ' N', sf(R + m * G, 4) + ' N', '0 N'], 'B',
    r'乘客沒有沿豎直方向移動，所以向上的摩擦力等於重量：$f=mg=50\times9.81=%s$ N。A 是筒壁的正向反作用力 $mr\omega^2$（提供向心力）；C：把兩者相加；D：誤以為沒有摩擦力。' % sf(m * G, 3),
    r'The passenger has no vertical motion, so the upward friction equals the weight: $f=mg=50\times9.81=%s$ N. A is the normal reaction $mr\omega^2$ from the wall (the centripetal force); C: the two added; D: friction wrongly taken as zero.' % sf(m * G, 3),
    **F(rotor, '2.2 m')))

# MC35 中：火車在水平彎軌
m, v, r = 4.0e4, 15, 300
f = m * v ** 2 / r
Q.append(mc(2,
    r'一列質量 $4.0\times10^{4}$ kg 的火車以 15 %s 駛過一段半徑 300 m 的水平彎軌。外側路軌須對車輪輪緣施加多大的側向力？' % MS,
    r'A train of mass $4.0\times10^{4}$ kg travels round a level curved track of radius 300 m at 15 %s. How large a sideways force must the outer rail exert on the flanges of the wheels?' % MS,
    N(f), [N(m * v / r), N(m * v ** 2 / r * 2), N(m * G)], 'D',
    r'側向力提供向心力：$F=\dfrac{mv^2}{r}=\dfrac{(4.0\times10^4)(15^2)}{300}=%s$ N。A：用了 $\dfrac{mv}{r}$；B：多乘了 2；C：誤用了火車的重量。' % sci(f, 3),
    r'The sideways force provides the centripetal force: $F=\dfrac{mv^2}{r}=\dfrac{(4.0\times10^4)(15^2)}{300}=%s$ N. A: used $\dfrac{mv}{r}$; B: wrongly multiplied by 2; C: used the weight of the train.' % sci(f, 3)))

# MC36 中：傾斜彎道半徑（km/h）
vk, th = 72, 15
v = vk / 3.6
r = v ** 2 / (G * math.tan(rad(th)))
Q.append(mc(2,
    r'一條光滑的傾斜彎道路面與水平成 $15^\circ$，設計讓汽車以 72 km h$^{-1}$ 轉彎時無需摩擦力。彎道的半徑是多少？',
    r'A smooth banked curve has its road surface at $15^\circ$ to the horizontal and is designed so that cars rounding it at 72 km h$^{-1}$ need no friction. What is the radius of the bend?',
    sf(r, 3) + ' m', [sf(vk ** 2 / (G * math.tan(rad(th))), 3) + ' m', sf(v ** 2 * math.tan(rad(th)) / G, 3) + ' m', sf(v / (G * math.tan(rad(th))), 3) + ' m'], 'C',
    r'$v=\dfrac{72}{3.6}=20$ %s；$r=\dfrac{v^2}{g\tan\theta}=\dfrac{20^2}{9.81\tan15^\circ}=%s$ m。A：沒有換算 km h$^{-1}$；B：把 $\tan\theta$ 放在分子；D：$v$ 沒有平方。' % (MS, sf(r, 3)),
    r'$v=\dfrac{72}{3.6}=20$ %s; $r=\dfrac{v^2}{g\tan\theta}=\dfrac{20^2}{9.81\tan15^\circ}=%s$ m. A: km h$^{-1}$ not converted; B: put $\tan\theta$ in the numerator; D: $v$ not squared.' % (MS, sf(r, 3))))

# MC37 中：會否打滑
v, r, k = 15, 30, 0.60
need = v ** 2 / r
mx = k * G
Q.append(mc(2,
    r'一輛汽車以 15 %s 駛進水平路面上半徑 30 m 的彎道。路面對輪胎可提供的最大側向摩擦力是汽車重量的 0.60 倍。下列哪一項正確？' % MS,
    r'A car enters a bend of radius 30 m on a level road at 15 %s. The maximum sideways friction the road can provide on the tyres is 0.60 times the weight of the car. Which of the following is correct?' % MS,
    ('汽車會打滑，因為所需的摩擦力是最大摩擦力的 %s 倍' % sf(need / mx, 3), 'The car skids, because the friction required is %s times the maximum friction' % sf(need / mx, 3)),
    [('汽車不會打滑，因為所需的摩擦力只是最大摩擦力的 %s 倍' % sf(mx / need, 3), 'The car does not skid, because the friction required is only %s times the maximum friction' % sf(mx / need, 3)),
     ('汽車不會打滑，因為最大摩擦力與汽車的質量無關', 'The car does not skid, because the maximum friction does not depend on the mass of the car'),
     ('汽車會打滑，因為有一個向外的離心力作用於汽車', 'The car skids, because an outward centrifugal force acts on the car')], 'B',
    r'所需向心加速度 $\dfrac{v^2}{r}=\dfrac{15^2}{30}=%s$ %s；摩擦力最多只能提供 $0.60g=%s$ %s。所需摩擦力是最大值的 $\dfrac{%s}{%s}=%s$ 倍，大於 1，所以會打滑。A：把比例倒轉；C：最大摩擦力是重量的 0.60 倍，與質量有關（只是比較時 $m$ 抵消）；D：不存在離心力，打滑是因為摩擦力不足以提供向心力。' % (sf(need, 3), MS2, sf(mx, 3), MS2, sf(need, 3), sf(mx, 3), sf(need / mx, 3)),
    r'Required centripetal acceleration $\dfrac{v^2}{r}=\dfrac{15^2}{30}=%s$ %s; friction can provide at most $0.60g=%s$ %s. The friction required is $\dfrac{%s}{%s}=%s$ times the maximum, greater than 1, so the car skids. A: ratio inverted; C: the maximum friction is 0.60 times the weight, so it does depend on mass ($m$ only cancels in the comparison); D: there is no centrifugal force; the car skids because friction is not enough to provide the centripetal force.' % (sf(need, 3), MS2, sf(mx, 3), MS2, sf(need, 3), sf(mx, 3), sf(need / mx, 3))))

# MC38 中：78 rpm 唱盤上一點的加速度
n, r = 78, 0.12
w = 2 * PI * n / 60
a = r * w ** 2
Q.append(mc(2,
    r'一個舊式唱盤每分鐘轉 78 圈。唱盤上一粒塵埃與轉軸相距 0.12 m，隨唱盤轉動而沒有滑動。塵埃的向心加速度是多少？',
    r'An old record turntable makes 78 revolutions per minute. A speck of dust on the turntable 0.12 m from the axis moves with it without slipping. What is the centripetal acceleration of the dust?',
    sf(a, 3) + ' ' + MS2, [sf(r * n ** 2, 3) + ' ' + MS2, sf(r * (n / 60) ** 2, 3) + ' ' + MS2, sf(r * w, 3) + ' ' + MS2], 'D',
    r'$\omega=\dfrac{78\times2\pi}{60}=%s$ %s，$a=r\omega^2=0.12\times%s^2=%s$ %s。A：直接用 78 作 $\omega$；B：只換成每秒 1.3 圈，未乘 $2\pi$；C：算出的是速率 $r\omega$。' % (sf(w, 3), RS, sf(w, 3), sf(a, 3), MS2),
    r'$\omega=\dfrac{78\times2\pi}{60}=%s$ %s, $a=r\omega^2=0.12\times%s^2=%s$ %s. A: used 78 directly as $\omega$; B: converted only to 1.3 rev per second without $2\pi$; C: this is the speed $r\omega$.' % (sf(w, 3), RS, sf(w, 3), sf(a, 3), MS2)))

# MC39 中：光滑桌面上以繩繫於釘的圓盤
m, r, fr = 0.25, 0.60, 2.0
w = 2 * PI * fr
Tn = m * r * w ** 2
Q.append(mc(2,
    r'一個質量 0.25 kg 的圓盤放在光滑水平桌面上，以一條長 0.60 m 的輕繩繫於桌面上的固定釘子，圓盤繞釘子每秒轉 2.0 圈。繩的張力是多少？',
    r'A disc of mass 0.25 kg on a smooth horizontal table is tied by a light string of length 0.60 m to a fixed peg on the table. The disc goes round the peg at 2.0 revolutions per second. What is the tension in the string?',
    sf(Tn, 3) + ' N', [sf(m * r * fr ** 2, 3) + ' N', sf(m * r * (2 * PI) ** 2, 3) + ' N', sf(m * r * w, 3) + ' N'], 'C',
    r'$\omega=2\pi\times2.0=%s$ %s，$T=mr\omega^2=0.25\times0.60\times%s^2=%s$ N。A：以 2.0 作 $\omega$；B：$\omega$ 誤取 $2\pi$（即每秒 1 圈）；D：$\omega$ 沒有平方。' % (sf(w, 3), RS, sf(w, 3), sf(Tn, 3)),
    r'$\omega=2\pi\times2.0=%s$ %s, $T=mr\omega^2=0.25\times0.60\times%s^2=%s$ N. A: used 2.0 as $\omega$; B: took $\omega=2\pi$ (i.e. 1 rev per second); D: $\omega$ not squared.' % (sf(w, 3), RS, sf(w, 3), sf(Tn, 3))))

# MC40 中：設計速率時汽車受的力
Q.append(mc(2,
    r'一輛汽車以設計速率駛過一條傾斜的彎道，汽車沒有沿斜面滑動的趨勢。忽略空氣阻力及沿行駛方向的力。下列哪些力作用於汽車？\\(1) 汽車的重量\\(2) 路面的正向反作用力\\(3) 沿斜面向上的摩擦力',
    r'A car rounds a banked curve at its design speed and has no tendency to slide along the slope. Neglect air resistance and forces along the direction of travel. Which of the following forces act on the car?\\(1) the weight of the car\\(2) the normal reaction from the road\\(3) friction up the slope',
    st('12'), [st('1'), st('13'), st('123')], 'D',
    r'以設計速率行駛時，正向反作用力的水平分量剛好提供所需的向心力，汽車沒有沿斜面滑動的趨勢，所以不需要摩擦力，只受重量和正向反作用力。',
    r'At the design speed, the horizontal component of the normal reaction alone provides the required centripetal force. The car has no tendency to slide along the slope, so no friction is needed; only the weight and the normal reaction act.'))

# ---------------- MC 難 ----------------
# MC41 難：錐擺周期
Ls, th = 0.80, 40
Tp = 2 * PI * math.sqrt(Ls * math.cos(rad(th)) / G)
Q.append(mc(3,
    r'一個錐擺的繩長 0.80 m，繩與豎直線成 $40^\circ$。擺錘轉一圈需時多少？',
    r'A conical pendulum has a string of length 0.80 m making $40^\circ$ with the vertical. How long does the bob take to complete one revolution?',
    sf(Tp, 3) + ' s', [sf(2 * PI * math.sqrt(Ls / G), 3) + ' s', sf(2 * PI * math.sqrt(Ls * math.sin(rad(th)) / G), 3) + ' s', sf(math.sqrt(Ls * math.cos(rad(th)) / G), 3) + ' s'], 'A',
    r'$\tan\theta=\dfrac{r\omega^2}{g}$，$r=L\sin\theta$，得 $\omega^2=\dfrac{g}{L\cos\theta}$；周期 $T=2\pi\sqrt{\dfrac{L\cos\theta}{g}}=2\pi\sqrt{\dfrac{0.80\cos40^\circ}{9.81}}=%s$ s。B：漏了 $\cos\theta$（單擺公式）；C：誤用 $\sin\theta$；D：漏了 $2\pi$。' % sf(Tp, 3),
    r'$\tan\theta=\dfrac{r\omega^2}{g}$ with $r=L\sin\theta$ gives $\omega^2=\dfrac{g}{L\cos\theta}$; period $T=2\pi\sqrt{\dfrac{L\cos\theta}{g}}=2\pi\sqrt{\dfrac{0.80\cos40^\circ}{9.81}}=%s$ s. B: missed $\cos\theta$ (simple pendulum formula); C: used $\sin\theta$ wrongly; D: missed $2\pi$.' % sf(Tp, 3)))

# MC42 難：高於設計速率時正向反作用力的變化
Q.append(mc(3,
    r'一條粗糙傾斜彎道的設計速率為 $v_0$（以 $v_0$ 行駛時無需摩擦力）。一輛汽車先以 $v_0$，然後以高於 $v_0$ 的速率在彎道上沿同一水平圓周行駛，兩次都沒有滑動。與以 $v_0$ 行駛時比較，以較高速率行駛時路面對汽車的正向反作用力有何改變？',
    r'A rough banked curve has a design speed $v_0$ (no friction is needed at $v_0$). A car travels round the same horizontal circle on the curve first at $v_0$ and then at a speed higher than $v_0$, without sliding in either case. Compared with travelling at $v_0$, how does the normal reaction from the road on the car change at the higher speed?',
    ('變大，因為摩擦力沿斜面向下，有向下的豎直分量', 'It becomes larger, because friction acts down the slope and has a downward vertical component'),
    [('變小，因為摩擦力提供了部分向心力', 'It becomes smaller, because friction provides part of the centripetal force'),
     ('不變，因為正向反作用力的豎直分量總是等於汽車的重量', 'It is unchanged, because the vertical component of the normal reaction always equals the weight of the car'),
     ('變小，因為汽車有沿斜面向上滑的趨勢', 'It becomes smaller, because the car tends to slide up the slope')], 'C',
    r'以 $v_0$ 行駛時 $R_0\cos\theta=mg$。速率較高時汽車有沿斜面向上滑的趨勢，摩擦力 $f$ 沿斜面向下，其豎直分量向下，豎直方向：$R\cos\theta=mg+f\sin\theta$，所以 $R>R_0$。同時水平方向 $R\sin\theta+f\cos\theta=\dfrac{mv^2}{r}$ 也需要較大的力。A、D：摩擦力分擔向心力或有向上滑的趨勢，都不會令 $R$ 變小；B：有摩擦力時，$R$ 的豎直分量要同時平衡重量和摩擦力的豎直分量，不再等於重量。',
    r'At $v_0$, $R_0\cos\theta=mg$. At the higher speed the car tends to slide up the slope, so friction $f$ acts down the slope and its vertical component is downwards. Vertically: $R\cos\theta=mg+f\sin\theta$, so $R>R_0$. Horizontally, $R\sin\theta+f\cos\theta=\dfrac{mv^2}{r}$ also needs larger forces. A, D: friction sharing the centripetal force, or the tendency to slide up, does not make $R$ smaller; B: with friction, the vertical component of $R$ must balance both the weight and the vertical component of friction, so it no longer equals the weight.',
    **F(bank, 20)))

# MC43 難：飛椅速率
a_, l_, th = 3.0, 4.0, 35
r = a_ + l_ * math.sin(rad(th))
v = math.sqrt(G * r * math.tan(rad(th)))
Q.append(mc(3,
    r'下圖為遊樂場「飛椅」的示意圖。水平臂長 3.0 m，座椅以長 4.0 m 的鏈吊在臂端。整個裝置以勻速轉動時，鏈與豎直線成 $35^\circ$。把座椅（連乘客）視為質點，忽略鏈的質量，座椅的速率是多少？',
    r'The figure shows a fairground "flying chair" ride. The horizontal arm is 3.0 m long and the chair hangs from the end of the arm by a chain of length 4.0 m. When the ride turns at a constant rate, the chain makes $35^\circ$ with the vertical. Treating the chair (with the rider) as a particle and neglecting the mass of the chain, what is the speed of the chair?',
    sf(v, 3) + ' ' + MS, [sf(math.sqrt(G * l_ * math.sin(rad(th)) * math.tan(rad(th))), 3) + ' ' + MS, sf(math.sqrt(G * a_ * math.tan(rad(th))), 3) + ' ' + MS,
                          sf(math.sqrt(G * (a_ + l_) * math.tan(rad(th))), 3) + ' ' + MS], 'D',
    r'圓周半徑 $r=3.0+4.0\sin35^\circ=%s$ m；$\tan35^\circ=\dfrac{v^2}{rg}$，$v=\sqrt{9.81\times%s\times\tan35^\circ}=%s$ %s。A：半徑只取 $l\sin\theta$；B：半徑只取臂長；C：半徑誤取 $a+l$。' % (sf(r, 3), sf(r, 3), sf(v, 3), MS),
    r'Radius $r=3.0+4.0\sin35^\circ=%s$ m; $\tan35^\circ=\dfrac{v^2}{rg}$, $v=\sqrt{9.81\times%s\times\tan35^\circ}=%s$ %s. A: radius taken as $l\sin\theta$ only; B: radius taken as the arm length only; C: radius wrongly taken as $a+l$.' % (sf(r, 3), sf(r, 3), sf(v, 3), MS),
    **F(chair, 35, '3.0 m', '4.0 m', r'$35^\circ$')))

# MC44 難：轉筒最小角速度
k, r = 0.40, 2.5
w = math.sqrt(G / (k * r))
Q.append(mc(3,
    r'一個轉筒機動遊戲的半徑為 2.5 m。筒壁對乘客可提供的最大摩擦力是筒壁對乘客的正向反作用力的 0.40 倍。地板降下後乘客不會滑下，轉筒的角速度最少是多少？',
    r'A rotor ride has a radius of 2.5 m. The maximum friction the wall can provide on a rider is 0.40 times the normal reaction on the rider by the wall. What is the minimum angular velocity of the drum for the rider not to slide down after the floor is lowered?',
    sf(w, 3) + ' ' + RS, [sf(math.sqrt(k * G / r), 3) + ' ' + RS, sf(G / (k * r), 3) + ' ' + RS, sf(math.sqrt(G / r), 3) + ' ' + RS], 'B',
    r'正向反作用力提供向心力：$R=mr\omega^2$；不滑下需 $0.40R\ge mg$，即 $0.40\,mr\omega^2\ge mg$，$\omega\ge\sqrt{\dfrac{9.81}{0.40\times2.5}}=%s$ %s。A：把 0.40 放錯位置；C：忘記開方；D：漏了 0.40。' % (sf(w, 3), RS),
    r'The normal reaction provides the centripetal force: $R=mr\omega^2$; not sliding requires $0.40R\ge mg$, i.e. $0.40\,mr\omega^2\ge mg$, $\omega\ge\sqrt{\dfrac{9.81}{0.40\times2.5}}=%s$ %s. A: 0.40 put in the wrong place; C: forgot the square root; D: missed 0.40.' % (sf(w, 3), RS)))

# MC45 難：同高度兩個錐擺
Q.append(mc(3,
    r'兩個質量相同的擺錘 P 和 Q 以不同長度的輕繩懸掛於同一點 O，分別作錐擺運動，兩者的圓周在 O 下方同一高度的水平面上，如下圖所示。Q 的圓周半徑較大。下列哪些陳述是正確的？\\(1) P 和 Q 的角速度相同。\\(2) P 和 Q 的繩張力相同。\\(3) Q 的速率較 P 的大。',
    r'Two bobs P and Q of equal mass hang from the same point O by light strings of different lengths. Each moves as a conical pendulum, and both circles lie in the same horizontal plane below O, as shown. The circle of Q has the larger radius. Which of the following statements are correct?\\(1) P and Q have the same angular velocity.\\(2) The tensions in the strings of P and Q are the same.\\(3) Q has a larger speed than P.',
    st('13'), [st('1'), st('23'), st('123')], 'C',
    r'設 $h$ 為 O 至圓周平面的高度，$\tan\theta=\dfrac{r}{h}=\dfrac{r\omega^2}{g}$，得 $\omega^2=\dfrac{g}{h}$，兩者 $\omega$ 相同，(1) 正確；$v=r\omega$，Q 的 $r$ 較大，速率較大，(3) 正確。$T=\dfrac{mg}{\cos\theta}$，Q 的 $\theta$ 較大，張力較大，(2) 錯。',
    r'Let $h$ be the height of O above the plane of the circles. $\tan\theta=\dfrac{r}{h}=\dfrac{r\omega^2}{g}$ gives $\omega^2=\dfrac{g}{h}$, the same for both, so (1) is correct; $v=r\omega$ and Q has the larger $r$, so (3) is correct. $T=\dfrac{mg}{\cos\theta}$ and Q has the larger $\theta$, so its tension is larger: (2) is wrong.',
    **F(cone2)))

# MC46 難：傾斜彎道上的乘客
Q.append(mc(3,
    r'一輛汽車以設計速率駛過一條光滑的傾斜彎道。車內乘客坐在與路面平行的座位上，沒有滑動，車門和安全帶都沒有對乘客施力。下列哪些陳述是正確的？\\(1) 座位對乘客沒有沿座位表面的摩擦力。\\(2) 座位對乘客的正向反作用力大於乘客的重量。\\(3) 作用於乘客的合力為零。',
    r'A car rounds a smooth banked curve at its design speed. A passenger sits on a seat parallel to the road surface without sliding, and the door and seat belt exert no force on him. Which of the following statements are correct?\\(1) The seat exerts no friction on the passenger along the seat surface.\\(2) The normal reaction on the passenger by the seat is greater than his weight.\\(3) The net force on the passenger is zero.',
    st('12'), [st('1'), st('2'), st('23')], 'D',
    r'乘客與汽車一樣以設計速率沿同一圓周運動，正向反作用力的水平分量剛好提供向心力，不需摩擦力，(1) 正確。$R\cos\theta=mg$，所以 $R=\dfrac{mg}{\cos\theta}>mg$，(2) 正確。乘客作圓周運動，合力是指向圓心的向心力，不為零，(3) 錯。',
    r'The passenger moves in the same circle at the design speed, so the horizontal component of the normal reaction alone provides the centripetal force and no friction is needed: (1) is correct. $R\cos\theta=mg$, so $R=\dfrac{mg}{\cos\theta}>mg$: (2) is correct. The passenger is in circular motion, so the net force is the centripetal force towards the centre, not zero: (3) is wrong.'))

# MC47 難：由滑動時的轉速求摩擦力與重量之比
n, r = 30, 0.20
w = 2 * PI * n / 60
k = w ** 2 * r / G
Q.append(mc(3,
    r'一塊橡皮擦放在水平轉盤上，與轉軸相距 0.20 m。轉盤的轉速慢慢增加，當轉速達每分鐘 30 圈時橡皮擦剛開始滑動。轉盤對橡皮擦可提供的最大摩擦力是橡皮擦重量的多少倍？',
    r'An eraser is placed on a horizontal turntable 0.20 m from the axis. The rate of rotation is increased slowly and the eraser just starts to slip when it reaches 30 revolutions per minute. The maximum friction the turntable can provide on the eraser is how many times the weight of the eraser?',
    sf(k, 3), [sf(w * r / G, 3), sf(n ** 2 * r / G, 3), sf((n / 60) ** 2 * r / G, 3)], 'A',
    r'$\omega=\dfrac{30\times2\pi}{60}=\pi$ %s；$kmg=mr\omega^2$，$k=\dfrac{r\omega^2}{g}=\dfrac{0.20\times\pi^2}{9.81}=%s$。B：$\omega$ 沒有平方；C：直接用 30 作 $\omega$；D：只換成每秒 0.5 圈，未乘 $2\pi$。' % (RS, sf(k, 3)),
    r'$\omega=\dfrac{30\times2\pi}{60}=\pi$ %s; $kmg=mr\omega^2$, $k=\dfrac{r\omega^2}{g}=\dfrac{0.20\times\pi^2}{9.81}=%s$. B: $\omega$ not squared; C: used 30 directly as $\omega$; D: converted only to 0.5 rev per second without $2\pi$.' % (RS, sf(k, 3))))

# MC48 難：新設計速率所需傾角
th0, v0, v1 = 20, 15, 20
t1 = math.tan(rad(th0)) * (v1 / v0) ** 2
Q.append(mc(3,
    r'一條光滑傾斜彎道的路面與水平成 $20^\circ$，設計速率為 15 %s。若要在同一半徑的彎道上把設計速率提高至 20 %s，路面與水平所成的角應改為多少？' % (MS, MS),
    r'A smooth banked curve has its road at $20^\circ$ to the horizontal and a design speed of 15 %s. To raise the design speed to 20 %s for a bend of the same radius, what should the angle between the road and the horizontal become?' % (MS, MS),
    dg(deg(math.atan(t1))), [dg(th0 * v1 / v0), dg(th0 * (v1 / v0) ** 2), dg(deg(math.atan(math.tan(rad(th0)) * v1 / v0)))], 'B',
    r'$\tan\theta=\dfrac{v^2}{rg}\propto v^2$：$\tan\theta^{\prime}=\tan20^\circ\times\left(\dfrac{20}{15}\right)^2=%s$，$\theta^{\prime}=$ %s。A、C：誤以為角度本身與 $v$ 或 $v^2$ 成正比；D：誤以為 $\tan\theta\propto v$。' % (sf(t1, 3), dg(deg(math.atan(t1)))),
    r'$\tan\theta=\dfrac{v^2}{rg}\propto v^2$: $\tan\theta^{\prime}=\tan20^\circ\times\left(\dfrac{20}{15}\right)^2=%s$, $\theta^{\prime}=$ %s. A, C: wrongly took the angle itself as proportional to $v$ or $v^2$; D: wrongly took $\tan\theta\propto v$.' % (sf(t1, 3), dg(deg(math.atan(t1))))))

# MC49 難：小孔，由周期求下垂質量
m, r, Tp = 0.20, 0.40, 0.80
w = 2 * PI / Tp
M = m * r * w ** 2 / G
Q.append(mc(3,
    r'一個質量 0.20 kg 的小圓盤放在光滑水平桌面上，以輕繩穿過桌面中央的小孔連接一個下垂的重物。小圓盤繞小孔作半徑 0.40 m 的勻速圓周運動，每 0.80 s 轉一圈，重物保持靜止。重物的質量是多少？',
    r'A puck of mass 0.20 kg on a smooth horizontal table is connected by a light string through a small hole at the centre of the table to a hanging mass. The puck moves in a circle of radius 0.40 m about the hole at constant speed, making one revolution every 0.80 s, while the hanging mass stays at rest. What is the mass of the hanging object?',
    sf(M, 3) + ' kg', [sf(m * r / Tp ** 2 / G, 3) + ' kg', sf(m * r * w ** 2, 3) + ' kg', sf(m * r * w / G, 3) + ' kg'], 'C',
    r'$\omega=\dfrac{2\pi}{0.80}=%s$ %s；$Mg=mr\omega^2$，$M=\dfrac{0.20\times0.40\times%s^2}{9.81}=%s$ kg。A：漏了 $2\pi$；B：沒有除以 $g$（算出的是力）；D：$\omega$ 沒有平方。' % (sf(w, 3), RS, sf(w, 3), sf(M, 3)),
    r'$\omega=\dfrac{2\pi}{0.80}=%s$ %s; $Mg=mr\omega^2$, $M=\dfrac{0.20\times0.40\times%s^2}{9.81}=%s$ kg. A: missed $2\pi$; B: not divided by $g$ (this is the force); D: $\omega$ not squared.' % (sf(w, 3), RS, sf(w, 3), sf(M, 3))))

# MC50 難：繩可承受的最大張力 → 最大角速度
Tm, m, Ls = 8.0, 0.40, 1.0
w = math.sqrt(Tm / (m * Ls))
c = m * G / Tm
Q.append(mc(3,
    r'一個質量 0.40 kg 的擺錘以長 1.0 m 的輕繩懸掛，作錐擺運動。繩最多可承受 8.0 N 的張力。擺錘的角速度最大可以是多少？',
    r'A bob of mass 0.40 kg hangs from a light string of length 1.0 m and moves as a conical pendulum. The string can withstand a tension of at most 8.0 N. What is the maximum possible angular velocity of the bob?',
    sf(w, 3) + ' ' + RS, [sf(math.sqrt(Tm / (m * Ls * c)), 3) + ' ' + RS, sf(math.sqrt(G / Ls), 3) + ' ' + RS, sf(Tm / (m * Ls), 3) + ' ' + RS], 'D',
    r'$T\sin\theta=m(L\sin\theta)\omega^2$，$\sin\theta$ 抵消，$T=mL\omega^2$。$\omega_{\max}=\sqrt{\dfrac{8.0}{0.40\times1.0}}=%s$ %s。A：多除了 $\cos\theta$；B：用了單擺的 $\sqrt{g/L}$；C：忘記開方。' % (sf(w, 3), RS),
    r'$T\sin\theta=m(L\sin\theta)\omega^2$, so $\sin\theta$ cancels and $T=mL\omega^2$. $\omega_{\max}=\sqrt{\dfrac{8.0}{0.40\times1.0}}=%s$ %s. A: wrongly divided by $\cos\theta$; B: used $\sqrt{g/L}$ of a simple pendulum; C: forgot the square root.' % (sf(w, 3), RS)))

# =====================================================================
# SQ（30）
# =====================================================================
# SQ1 易：平路轉彎的汽車
m, v, r = 1100, 12, 40
f = m * v ** 2 / r
Q.append(sq(1,
    r'一輛質量 1100 kg 的汽車以勻速率 12 %s 在水平路面上轉彎，彎道可視為半徑 40 m 的圓弧。下圖從車後看，圓心在左方。忽略空氣阻力。' % MS,
    r'A car of mass 1100 kg rounds a bend on a level road at a constant speed of 12 %s. The bend is an arc of a circle of radius 40 m. The figure shows the car viewed from behind, with the centre on the left. Neglect air resistance.' % MS,
    [P(2, 3, r'在與汽車行駛方向垂直的平面上，寫出作用於汽車的三個力，並指出哪一個力提供向心力。',
       r'In the plane perpendicular to the direction of motion, name the three forces acting on the car and state which one provides the centripetal force.',
       r'重量、路面的正向反作用力、路面的側向摩擦力 \quad 1\\側向摩擦力（指向圓心）提供向心力 \quad 1',
       r'Weight, normal reaction from the road, sideways friction from the road \quad 1\\The sideways friction (towards the centre) provides the centripetal force \quad 1', '1+1'),
     P(2, 3, r'求路面對汽車的側向摩擦力。', r'Find the sideways friction acting on the car by the road.',
       r'$f=\dfrac{mv^2}{r}=\dfrac{1100\times12^2}{40}$ \quad 1M\\$=%s$ N \quad 1A' % sf(f, 3),
       r'$f=\dfrac{mv^2}{r}=\dfrac{1100\times12^2}{40}$ \quad 1M\\$=%s$ N \quad 1A' % sf(f, 3), '1M+1A')],
    **F(carrear)))

# SQ2 易：轉盤上的硬幣（側視）
m, r, w = 0.012, 0.10, 4.0
f = m * r * w ** 2
Q.append(sq(1,
    r'一枚質量 0.012 kg 的硬幣放在水平轉盤上，與轉軸相距 0.10 m，如下圖所示（側視圖）。轉盤以角速度 4.0 %s 轉動，硬幣隨轉盤轉動而沒有滑動。' % RS,
    r'A coin of mass 0.012 kg is placed on a horizontal turntable 0.10 m from the axis, as shown (side view). The turntable rotates at an angular velocity of 4.0 %s and the coin moves with it without slipping.' % RS,
    [P(1, 2, r'轉盤對硬幣的摩擦力沿甚麼方向？', r'In what direction does the friction on the coin by the turntable act?',
       r'水平指向轉軸（圓心） \quad 1', r'Horizontally towards the axis (the centre of the circle) \quad 1', '1'),
     P(2, 3, r'求這個摩擦力的量值。', r'Find the magnitude of this friction.',
       r'$f=mr\omega^2=0.012\times0.10\times4.0^2$ \quad 1M\\$=%s$ N \quad 1A' % sf(f, 3),
       r'$f=mr\omega^2=0.012\times0.10\times4.0^2$ \quad 1M\\$=%s$ N \quad 1A' % sf(f, 3), '1M+1A'),
     P(1, 2, r'若轉盤的角速度增至 8.0 %s 而硬幣仍沒有滑動，摩擦力變為多少？' % RS, r'If the angular velocity increases to 8.0 %s and the coin still does not slip, what does the friction become?' % RS,
       r'$f\propto\omega^2$，變為 4 倍：$%s$ N \quad 1' % sf(4 * f, 3), r'$f\propto\omega^2$, so it becomes 4 times: $%s$ N \quad 1' % sf(4 * f, 3), '1')],
    **F(tside, '0.10 m')))

# SQ3 易：錐擺
m, th = 0.25, 20
Tn = m * G / math.cos(rad(th))
Fc = Tn * math.sin(rad(th))
Q.append(sq(1,
    r'一個質量 0.25 kg 的擺錘以輕繩懸掛於 O，作錐擺運動，繩與豎直線成 $20^\circ$，如下圖所示。忽略空氣阻力。',
    r'A bob of mass 0.25 kg hangs from O by a light string and moves as a conical pendulum with the string at $20^\circ$ to the vertical, as shown. Neglect air resistance.',
    [P(1, 2, r'寫出作用於擺錘的力。', r'Name the forces acting on the bob.',
       r'重量及繩的張力（只有這兩個力） \quad 1', r'Its weight and the tension in the string (these two forces only) \quad 1', '1'),
     P(2, 3, r'求繩的張力。', r'Find the tension in the string.',
       r'$T\cos20^\circ=mg$ \quad 1M\\$T=\dfrac{0.25\times9.81}{\cos20^\circ}=%s$ N \quad 1A' % sf(Tn, 3),
       r'$T\cos20^\circ=mg$ \quad 1M\\$T=\dfrac{0.25\times9.81}{\cos20^\circ}=%s$ N \quad 1A' % sf(Tn, 3), '1M+1A'),
     P(1, 2, r'求擺錘所受的向心力。', r'Find the centripetal force on the bob.',
       r'$F=T\sin20^\circ=%s$ N \quad 1' % sf(Fc, 3), r'$F=T\sin20^\circ=%s$ N \quad 1' % sf(Fc, 3), '1')],
    **F(cone, 20, thl=r'$20^\circ$', ml='0.25 kg')))

# SQ4 易：光滑傾斜彎道（概念）
Q.append(sq(1,
    r'下圖為一條光滑傾斜彎道的橫截面。一輛汽車以設計速率沿水平圓周轉彎，沒有沿斜面向上或向下滑動。',
    r'The figure shows the cross-section of a smooth banked curve. A car rounds the bend in a horizontal circle at the design speed without sliding up or down the slope.',
    [P(1, 2, r'寫出作用於汽車的力（在與行駛方向垂直的平面上）。', r'Name the forces acting on the car (in the plane perpendicular to the direction of motion).',
       r'重量及路面的正向反作用力 \quad 1', r'Its weight and the normal reaction from the road \quad 1', '1'),
     P(1, 2, r'指出哪一個力（或分量）提供汽車所需的向心力。', r'State which force (or component) provides the centripetal force on the car.',
       r'正向反作用力的水平分量 \quad 1', r'The horizontal component of the normal reaction \quad 1', '1'),
     P(2, 3, r'一名學生說：「重型貨車的設計速率應比私家車的低。」這個說法是否正確？試加以解釋。',
       r'A student says, "The design speed for a heavy lorry should be lower than that for a private car." Is this correct? Explain.',
       r'不正確 \quad 1\\$R\sin\theta=\dfrac{mv^2}{r}$、$R\cos\theta=mg$，得 $\tan\theta=\dfrac{v^2}{rg}$，$m$ 抵消，設計速率與質量無關 \quad 1',
       r'Incorrect \quad 1\\From $R\sin\theta=\dfrac{mv^2}{r}$ and $R\cos\theta=mg$, $\tan\theta=\dfrac{v^2}{rg}$; $m$ cancels, so the design speed does not depend on mass \quad 1', '1+1')],
    **F(bank, 16)))

# SQ5 易：橡膠塞實驗
mb, Mh, r = 0.025, 0.20, 0.60
Tn = Mh * G
v = math.sqrt(Tn * r / mb)
Q.append(sq(1,
    r'下圖的裝置用來研究向心力。一個質量 0.025 kg 的橡膠塞繫於尼龍線的一端，尼龍線穿過一支玻璃管，另一端吊着總質量 0.20 kg 的砝碼。手持玻璃管使橡膠塞在水平面上作勻速圓周運動，砝碼保持靜止。假設尼龍線在管頂以上的部分是水平的，並忽略尼龍線與玻璃管之間的摩擦。',
    r'The apparatus in the figure is used to study centripetal force. A rubber bung of mass 0.025 kg is tied to one end of a nylon string. The string passes through a glass tube and slotted masses of total mass 0.20 kg hang from the other end. The tube is held so that the bung moves at constant speed in a horizontal circle while the masses stay at rest. Assume that the part of the string above the tube is horizontal, and neglect friction between the string and the tube.',
    [P(2, 3, r'甚麼力提供橡膠塞的向心力？求這個力的量值。', r'What force provides the centripetal force on the bung? Find its magnitude.',
       r'尼龍線的張力 \quad 1\\張力 $=$ 砝碼的重量 $=0.20\times9.81=%s$ N \quad 1' % sf(Tn, 3),
       r'The tension in the nylon string \quad 1\\Tension $=$ weight of the masses $=0.20\times9.81=%s$ N \quad 1' % sf(Tn, 3), '1+1'),
     P(1, 2, r'實驗時要保持標記剛好在玻璃管底下，而不碰到管。這樣做的目的是甚麼？', r'During the experiment the marker is kept just below the bottom of the tube without touching it. What is the purpose of this?',
       r'保持橡膠塞作圓周運動的半徑不變 \quad 1', r'To keep the radius of the circular motion of the bung constant \quad 1', '1'),
     P(2, 3, r'若橡膠塞作圓周運動的半徑為 0.60 m，求它的速率。', r'If the radius of the circle of the bung is 0.60 m, find its speed.',
       r'$Mg=\dfrac{mv^2}{r}$，$%s=\dfrac{0.025v^2}{0.60}$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(Tn, 3), sf(v, 3), MS),
       r'$Mg=\dfrac{mv^2}{r}$, $%s=\dfrac{0.025v^2}{0.60}$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(Tn, 3), sf(v, 3), MS), '1M+1A')],
    **F(bung)))

# SQ6 易：飛機轉彎
m, th = 1200, 20
L_ = m * G / math.cos(rad(th))
Fc = L_ * math.sin(rad(th))
Q.append(sq(1,
    r'一架質量 1200 kg 的小型飛機在水平面上以勻速率轉彎，機翼與水平成 $20^\circ$，升力 $L$ 垂直於機翼，如下圖所示（從機尾看）。',
    r'A light aircraft of mass 1200 kg turns in a horizontal circle at constant speed with its wings at $20^\circ$ to the horizontal. The lift $L$ is perpendicular to the wings, as shown (viewed from behind).',
    [P(1, 2, r'解釋為何飛機要傾側才能在水平面上轉彎。', r'Explain why the aircraft must bank in order to turn in a horizontal circle.',
       r'傾側後升力有水平分量（指向圓心），可提供轉彎所需的向心力 \quad 1', r'When banked, the lift has a horizontal component (towards the centre) which provides the centripetal force needed for the turn \quad 1', '1'),
     P(2, 3, r'求升力 $L$。', r'Find the lift $L$.',
       r'$L\cos20^\circ=mg$ \quad 1M\\$L=\dfrac{1200\times9.81}{\cos20^\circ}=%s$ N \quad 1A' % sci(L_, 3),
       r'$L\cos20^\circ=mg$ \quad 1M\\$L=\dfrac{1200\times9.81}{\cos20^\circ}=%s$ N \quad 1A' % sci(L_, 3), '1M+1A'),
     P(1, 2, r'求飛機所受的向心力。', r'Find the centripetal force on the aircraft.',
       r'$F=L\sin20^\circ=%s$ N \quad 1' % sf(Fc, 3), r'$F=L\sin20^\circ=%s$ N \quad 1' % sf(Fc, 3), '1')],
    **F(plane, 20, thl=r'$20^\circ$')))

# SQ7 易：車內乘客
m, v, r = 55, 10, 25
f = m * v ** 2 / r
Q.append(sq(1,
    r'一輛汽車在水平路面上急速轉彎。坐在光滑皮椅上、沒有扣安全帶的乘客發覺自己向車門（彎道外側）滑去。',
    r'A car turns sharply on a level road. A passenger without a seat belt, sitting on a smooth leather seat, finds himself sliding towards the door (the outer side of the bend).',
    [P(2, 3, r'一名學生說：「乘客受到一個向外的離心力，所以滑向車門。」試指出這個說法的錯誤，並作出正確的解釋。',
       r'A student says, "The passenger is acted on by an outward centrifugal force, so he slides towards the door." Point out the mistake in this statement and give a correct explanation.',
       r'沒有向外的離心力作用於乘客 \quad 1\\座椅光滑，未能提供足夠的向心力，乘客因慣性傾向保持直線運動，而汽車向內轉，所以乘客相對汽車滑向外側（車門） \quad 1',
       r'No outward centrifugal force acts on the passenger \quad 1\\The smooth seat cannot provide enough centripetal force. By inertia the passenger tends to keep moving in a straight line while the car turns inwards, so relative to the car he slides outwards (towards the door) \quad 1', '1+1'),
     P(2, 3, r'乘客質量為 55 kg。若汽車以 10 %s 駛過半徑 25 m 的彎道，乘客要隨汽車轉彎而不滑動，須受多大的水平力？' % MS,
       r'The passenger has a mass of 55 kg. If the car rounds a bend of radius 25 m at 10 %s, how large a horizontal force must act on the passenger for him to turn with the car without sliding?' % MS,
       r'$F=\dfrac{mv^2}{r}=\dfrac{55\times10^2}{25}$ \quad 1M\\$=%s$ N \quad 1A' % sf(f, 3),
       r'$F=\dfrac{mv^2}{r}=\dfrac{55\times10^2}{25}$ \quad 1M\\$=%s$ N \quad 1A' % sf(f, 3), '1M+1A')]))

# SQ8 易：旋轉木馬
m, r, Tp = 25, 1.8, 6.0
w = 2 * PI / Tp
v = r * w
Fc = m * r * w ** 2
Q.append(sq(1,
    r'一名質量 25 kg 的小孩坐在旋轉木馬上，與轉軸相距 1.8 m。旋轉木馬每 6.0 s 轉一圈，小孩相對旋轉木馬保持靜止。',
    r'A child of mass 25 kg sits on a merry-go-round 1.8 m from the axis. The merry-go-round makes one revolution every 6.0 s and the child stays at rest relative to it.',
    [P(1, 2, r'求旋轉木馬的角速度。', r'Find the angular velocity of the merry-go-round.',
       r'$\omega=\dfrac{2\pi}{6.0}=%s$ %s \quad 1' % (sf(w, 3), RS), r'$\omega=\dfrac{2\pi}{6.0}=%s$ %s \quad 1' % (sf(w, 3), RS), '1'),
     P(1, 2, r'求小孩的速率。', r'Find the speed of the child.',
       r'$v=r\omega=1.8\times%s=%s$ %s \quad 1' % (sf(w, 3), sf(v, 3), MS), r'$v=r\omega=1.8\times%s=%s$ %s \quad 1' % (sf(w, 3), sf(v, 3), MS), '1'),
     P(2, 3, r'求小孩所受的向心力，並指出它由甚麼力提供。', r'Find the centripetal force on the child and state what force provides it.',
       r'$F=mr\omega^2=25\times1.8\times%s^2=%s$ N \quad 1A\\由座位對小孩的摩擦力（及扶手的力）提供 \quad 1' % (sf(w, 3), sf(Fc, 3)),
       r'$F=mr\omega^2=25\times1.8\times%s^2=%s$ N \quad 1A\\Provided by the friction from the seat (and the force from the handrail) \quad 1' % (sf(w, 3), sf(Fc, 3)), '1A+1')]))

# SQ9 易：光滑桌面小孔
m, M, r = 0.10, 0.25, 0.40
Tn = M * G
v = math.sqrt(Tn * r / m)
Q.append(sq(1,
    r'下圖中，一個質量 $m=0.10$ kg 的小圓盤放在光滑水平桌面上，以輕繩穿過桌面中央的小孔連接質量 $M=0.25$ kg 的重物。小圓盤繞小孔作半徑 0.40 m 的勻速圓周運動，重物保持靜止。忽略繩與小孔之間的摩擦。',
    r'In the figure, a puck of mass $m=0.10$ kg on a smooth horizontal table is connected by a light string through a small hole at the centre of the table to a hanging mass $M=0.25$ kg. The puck moves at constant speed in a circle of radius 0.40 m about the hole while the hanging mass stays at rest. Neglect friction between the string and the hole.',
    [P(1, 2, r'甚麼力提供小圓盤的向心力？', r'What force provides the centripetal force on the puck?',
       r'繩的張力 \quad 1', r'The tension in the string \quad 1', '1'),
     P(1, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'重物靜止：$T=Mg=0.25\times9.81=%s$ N \quad 1' % sf(Tn, 3), r'The hanging mass is at rest: $T=Mg=0.25\times9.81=%s$ N \quad 1' % sf(Tn, 3), '1'),
     P(2, 3, r'求小圓盤的速率。', r'Find the speed of the puck.',
       r'$T=\dfrac{mv^2}{r}$，$%s=\dfrac{0.10v^2}{0.40}$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(Tn, 3), sf(v, 3), MS),
       r'$T=\dfrac{mv^2}{r}$, $%s=\dfrac{0.10v^2}{0.40}$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(Tn, 3), sf(v, 3), MS), '1M+1A')],
    **F(puck, '$m$', '$M$', '0.40 m')))

# ---------------- SQ 中 ----------------
# SQ10 中：傾斜彎道設計速率及較慢時的情況
th, r = 14, 150
v = math.sqrt(r * G * math.tan(rad(th)))
Q.append(sq(2,
    r'下圖為一條傾斜彎道的橫截面，路面與水平成 $\theta=14^\circ$，彎道半徑為 150 m。一輛質量為 $m$ 的汽車在彎道上沿水平圓周行駛。',
    r'The figure shows the cross-section of a banked curve. The road makes $\theta=14^\circ$ with the horizontal and the radius of the bend is 150 m. A car of mass $m$ travels round the bend in a horizontal circle.',
    [P(2, 4, r'假設路面光滑。以 $R$ 表示路面的正向反作用力，證明汽車不沿斜面滑動時的速率 $v$ 滿足 $\tan\theta=\dfrac{v^2}{rg}$。',
       r'Assume the road is smooth. Let $R$ be the normal reaction from the road. Show that the speed $v$ for the car not to slide along the slope satisfies $\tan\theta=\dfrac{v^2}{rg}$.',
       r'豎直：$R\cos\theta=mg$ \quad 1M\\水平：$R\sin\theta=\dfrac{mv^2}{r}$；兩式相除得 $\tan\theta=\dfrac{v^2}{rg}$ \quad 1',
       r'Vertical: $R\cos\theta=mg$ \quad 1M\\Horizontal: $R\sin\theta=\dfrac{mv^2}{r}$; dividing gives $\tan\theta=\dfrac{v^2}{rg}$ \quad 1', '1M+1'),
     P(2, 3, r'求這個速率。', r'Find this speed.',
       r'$v=\sqrt{rg\tan\theta}=\sqrt{150\times9.81\times\tan14^\circ}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v, 3), MS),
       r'$v=\sqrt{rg\tan\theta}=\sqrt{150\times9.81\times\tan14^\circ}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v, 3), MS), '1M+1A'),
     P(2, 3, r'實際路面並不光滑。若汽車以低於上述的速率行駛而沒有滑動，路面對汽車的摩擦力沿甚麼方向？試解釋。',
       r'In fact the road is not smooth. If the car travels below the speed above without sliding, in what direction does the friction on the car act? Explain.',
       r'沿斜面向上 \quad 1\\速率較低，所需向心力較小，正向反作用力的水平分量過大，汽車有沿斜面向下（向內）滑的趨勢，摩擦力阻止這趨勢 \quad 1',
       r'Up the slope \quad 1\\At a lower speed less centripetal force is needed; the horizontal component of the normal reaction is too large, so the car tends to slide down (inwards along) the slope and friction opposes this \quad 1', '1+1')],
    **F(bank, 14, thl=r'$\theta$')))

# SQ11 中：乾爽及濕滑路面的最高速率
k1, k2, r = 0.70, 0.40, 55
v1, v2 = math.sqrt(k1 * G * r), math.sqrt(k2 * G * r)
Q.append(sq(2,
    r'一條水平彎道的半徑為 55 m。路面乾爽時，路面對輪胎可提供的最大側向摩擦力是車輛重量的 0.70 倍；下雨時減至 0.40 倍。',
    r'A level bend has a radius of 55 m. When the road is dry, the maximum sideways friction the road can provide on the tyres is 0.70 times the weight of the vehicle; in rain it falls to 0.40 times.',
    [P(2, 3, r'求車輛在乾爽路面上駛過彎道而不打滑的最高速率。', r'Find the maximum speed at which a vehicle can round the bend on the dry road without skidding.',
       r'$0.70mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{0.70\times9.81\times55}=%s$ %s \quad 1A' % (sf(v1, 3), MS),
       r'$0.70mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{0.70\times9.81\times55}=%s$ %s \quad 1A' % (sf(v1, 3), MS), '1M+1A'),
     P(1, 2, r'求下雨時的最高速率。', r'Find the maximum speed in rain.',
       r'$v=\sqrt{0.40\times9.81\times55}=%s$ %s \quad 1' % (sf(v2, 3), MS), r'$v=\sqrt{0.40\times9.81\times55}=%s$ %s \quad 1' % (sf(v2, 3), MS), '1'),
     P(2, 3, r'一名司機認為：「我的車較重，輪胎受到的摩擦力較大，所以可以比輕型車更快地轉彎。」試評論這個說法。',
       r'A driver says, "My car is heavier, so the friction on its tyres is larger and it can take the bend faster than a light car." Comment on this statement.',
       r'較重的車可得的最大摩擦力確實較大，但所需的向心力 $\dfrac{mv^2}{r}$ 也按比例增大 \quad 1\\$m$ 抵消，$v_{\max}=\sqrt{kgr}$ 與質量無關，所以說法不正確 \quad 1',
       r'A heavier car does get a larger maximum friction, but the centripetal force needed, $\dfrac{mv^2}{r}$, increases in the same proportion \quad 1\\$m$ cancels and $v_{\max}=\sqrt{kgr}$ is independent of mass, so the statement is incorrect \quad 1', '1+1')]))

# SQ12 中：橡膠塞實驗數據
mb, r = 0.030, 0.50
Ms = [0.050, 0.100, 0.150, 0.200]
ts = [float(sf(20 * 2 * PI / math.sqrt(M * G / (mb * r)), 3)) for M in Ms]
ws = [20 * 2 * PI / t for t in ts]
Fs = [M * G for M in Ms]
ratios = [Fv / wv ** 2 for Fv, wv in zip(Fs, ws)]
mfit = sum(ratios) / len(ratios) / r
Q.append(sq(2,
    r'一名學生用橡膠塞、尼龍線、玻璃管及砝碼研究向心力。橡膠塞在水平面上作半徑 0.50 m 的勻速圓周運動，尼龍線另一端吊着質量為 $M$ 的砝碼，砝碼保持靜止。學生量度橡膠塞轉 20 圈所需的時間 $t$，結果如下表。假設尼龍線水平，並忽略尼龍線與玻璃管之間的摩擦。',
    r'A student uses a rubber bung, a nylon string, a glass tube and slotted masses to study centripetal force. The bung moves at constant speed in a horizontal circle of radius 0.50 m and masses of mass $M$ hang at rest from the other end of the string. The student measures the time $t$ for the bung to make 20 revolutions. The results are shown in the table. Assume the string is horizontal and neglect friction between the string and the tube.',
    [P(2, 3, r'求 $M=0.150$ kg 時橡膠塞的角速度 $\omega$ 及向心力 $F$。', r'For $M=0.150$ kg, find the angular velocity $\omega$ of the bung and the centripetal force $F$.',
       r'$\omega=\dfrac{20\times2\pi}{%s}=%s$ %s \quad 1A\\$F=Mg=0.150\times9.81=%s$ N \quad 1A' % (sf(ts[2], 3), sf(ws[2], 3), RS, sf(Fs[2], 3)),
       r'$\omega=\dfrac{20\times2\pi}{%s}=%s$ %s \quad 1A\\$F=Mg=0.150\times9.81=%s$ N \quad 1A' % (sf(ts[2], 3), sf(ws[2], 3), RS, sf(Fs[2], 3)), '1A+1A'),
     P(2, 3, r'計算 $M=0.050$ kg 及 $M=0.200$ kg 兩組數據的 $\dfrac{F}{\omega^2}$，並由此說明 $F$ 與 $\omega$ 的關係。',
       r'Calculate $\dfrac{F}{\omega^2}$ for the data with $M=0.050$ kg and $M=0.200$ kg, and hence state the relation between $F$ and $\omega$.',
       r'$M=0.050$ kg：$\omega=%s$ %s，$\dfrac{F}{\omega^2}=%s$；$M=0.200$ kg：$\omega=%s$ %s，$\dfrac{F}{\omega^2}=%s$ \quad 1A\\兩者大致相同，所以 $F\propto\omega^2$ \quad 1' % (sf(ws[0], 3), RS, sf(ratios[0], 3), sf(ws[3], 3), RS, sf(ratios[3], 3)),
       r'$M=0.050$ kg: $\omega=%s$ %s, $\dfrac{F}{\omega^2}=%s$; $M=0.200$ kg: $\omega=%s$ %s, $\dfrac{F}{\omega^2}=%s$ \quad 1A\\They are about the same, so $F\propto\omega^2$ \quad 1' % (sf(ws[0], 3), RS, sf(ratios[0], 3), sf(ws[3], 3), RS, sf(ratios[3], 3)), '1A+1'),
     P(2, 3, r'由此估算橡膠塞的質量。', r'Hence estimate the mass of the bung.',
       r'$F=mr\omega^2$，$\dfrac{F}{\omega^2}=mr$ \quad 1M\\$m\approx\dfrac{%s}{0.50}=%s$ kg \quad 1A' % (sf(ratios[0], 3), sf(ratios[0] / r, 2)),
       r'$F=mr\omega^2$, $\dfrac{F}{\omega^2}=mr$ \quad 1M\\$m\approx\dfrac{%s}{0.50}=%s$ kg \quad 1A' % (sf(ratios[0], 3), sf(ratios[0] / r, 2)), '1M+1A')],
    **F(table, [(('$M$ / kg', '$M$ / kg'), ['0.050', '0.100', '0.150', '0.200']),
                (('轉 20 圈時間 $t$ / s', 'time for 20 rev $t$ / s'), [sf(t, 3) for t in ts])], hw=3.6)))
assert sf(ratios[0] / r, 2) == sf(ratios[3] / r, 2) == '0.030'

# SQ13 中：錐擺的半徑、速率及周期
Ls, th, m = 1.20, 30, 0.50
r = Ls * math.sin(rad(th))
v = math.sqrt(G * r * math.tan(rad(th)))
Tp = 2 * PI * r / v
Q.append(sq(2,
    r'一個質量 0.50 kg 的擺錘以一條長 1.20 m 的輕繩懸掛於 O，作錐擺運動，繩與豎直線成 $30^\circ$，如下圖所示。忽略空氣阻力。',
    r'A bob of mass 0.50 kg hangs from O by a light string of length 1.20 m and moves as a conical pendulum with the string at $30^\circ$ to the vertical, as shown. Neglect air resistance.',
    [P(1, 2, r'求擺錘作圓周運動的半徑 $r$。', r'Find the radius $r$ of the circular motion of the bob.',
       r'$r=1.20\sin30^\circ=%s$ m \quad 1' % sf(r, 3), r'$r=1.20\sin30^\circ=%s$ m \quad 1' % sf(r, 3), '1'),
     P(2, 4, r'求擺錘的速率。', r'Find the speed of the bob.',
       r'$T\cos30^\circ=mg$，$T\sin30^\circ=\dfrac{mv^2}{r}$，$\tan30^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{%s\times9.81\times\tan30^\circ}=%s$ %s \quad 1A' % (sf(r, 3), sf(v, 3), MS),
       r'$T\cos30^\circ=mg$, $T\sin30^\circ=\dfrac{mv^2}{r}$, $\tan30^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{%s\times9.81\times\tan30^\circ}=%s$ %s \quad 1A' % (sf(r, 3), sf(v, 3), MS), '1M+1A'),
     P(2, 3, r'求擺錘轉一圈所需的時間。', r'Find the time for the bob to make one revolution.',
       r'周期 $=\dfrac{2\pi r}{v}=\dfrac{2\pi\times%s}{%s}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(r, 3), sf(v, 3), sf(Tp, 3)),
       r'Period $=\dfrac{2\pi r}{v}=\dfrac{2\pi\times%s}{%s}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(r, 3), sf(v, 3), sf(Tp, 3)), '1M+1A')],
    **F(cone, 30, sl='1.20 m', rl='$r$', thl=r'$30^\circ$', ml='0.50 kg')))

# SQ14 中：轉盤上兩件質量不同的物件
mP, rP, fP = 0.020, 0.06, 0.024
mQ, rQ, fQ = 0.010, 0.10, 0.015
wP, wQ = math.sqrt(fP / (mP * rP)), math.sqrt(fQ / (mQ * rQ))
assert wQ < wP
Q.append(sq(2,
    r'兩件物件 P 和 Q 放在水平轉盤上，俯視圖如下。P 的質量為 0.020 kg，與轉軸 O 相距 0.06 m，轉盤對它可提供的最大摩擦力為 0.024 N；Q 的質量為 0.010 kg，與 O 相距 0.10 m，最大摩擦力為 0.015 N。轉盤的角速度由零慢慢增加。',
    r'Two objects P and Q are placed on a horizontal turntable, as shown in the top view. P has mass 0.020 kg, is 0.06 m from the axis O, and the maximum friction the turntable can provide on it is 0.024 N. Q has mass 0.010 kg, is 0.10 m from O, and its maximum friction is 0.015 N. The angular velocity of the turntable is increased slowly from zero.',
    [P(3, 4, r'分別求 P 和 Q 開始滑動時轉盤的角速度。', r'Find the angular velocity of the turntable at which P and at which Q starts to slip.',
       r'$f_{\max}=mr\omega^2$ \quad 1M\\P：$\omega=\sqrt{\dfrac{0.024}{0.020\times0.06}}=%s$ %s \quad 1A\\Q：$\omega=\sqrt{\dfrac{0.015}{0.010\times0.10}}=%s$ %s \quad 1A' % (sf(wP, 3), RS, sf(wQ, 3), RS),
       r'$f_{\max}=mr\omega^2$ \quad 1M\\P: $\omega=\sqrt{\dfrac{0.024}{0.020\times0.06}}=%s$ %s \quad 1A\\Q: $\omega=\sqrt{\dfrac{0.015}{0.010\times0.10}}=%s$ %s \quad 1A' % (sf(wP, 3), RS, sf(wQ, 3), RS), '1M+1A+1A'),
     P(1, 2, r'哪一件物件先滑動？', r'Which object slips first?', r'Q（所需角速度較低） \quad 1', r'Q (it needs a lower angular velocity) \quad 1', '1'),
     P(1, 2, r'Q 開始滑動後，從轉盤上俯視，它最初大約沿甚麼方向相對地面移動？', r'Just after Q starts to slip, in roughly what direction (relative to the ground, viewed from above) does it move?',
       r'沿圓周在該點的切線方向（摩擦力不足以把它拉回圓周） \quad 1', r'Along the tangent to its circle at that point (friction is not enough to keep it on the circle) \quad 1', '1')],
    **F(turntop, [(0.95, 30, 'P'), (1.6, -40, 'Q')], dims=True)))

# SQ15 中：飛機轉彎角度與升力
m, v, r = 8.0e4, 150, 3000
tq = v ** 2 / (r * G)
th = deg(math.atan(tq))
L_ = m * G / math.cos(rad(th))
Q.append(sq(2,
    r'一架質量 $8.0\times10^{4}$ kg 的客機以 150 %s 在水平面上沿半徑 3000 m 的圓周轉彎。機翼與水平成 $\theta$，升力 $L$ 垂直於機翼，如下圖所示（從機尾看）。' % MS,
    r'An airliner of mass $8.0\times10^{4}$ kg turns in a horizontal circle of radius 3000 m at 150 %s. The wings make an angle $\theta$ with the horizontal and the lift $L$ is perpendicular to the wings, as shown (viewed from behind).' % MS,
    [P(2, 3, r'求 $\theta$。', r'Find $\theta$.',
       r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{150^2}{3000\times9.81}$ \quad 1M\\$\theta=$ %s \quad 1A' % dg(th),
       r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{150^2}{3000\times9.81}$ \quad 1M\\$\theta=$ %s \quad 1A' % dg(th), '1M+1A'),
     P(2, 3, r'求升力 $L$。', r'Find the lift $L$.',
       r'$L\cos\theta=mg$ \quad 1M\\$L=\dfrac{(8.0\times10^4)(9.81)}{\cos%s^\circ}=%s$ N \quad 1A' % (sf(th, 3), sci(L_, 3)),
       r'$L\cos\theta=mg$ \quad 1M\\$L=\dfrac{(8.0\times10^4)(9.81)}{\cos%s^\circ}=%s$ N \quad 1A' % (sf(th, 3), sci(L_, 3)), '1M+1A'),
     P(2, 3, r'若機師以相同速率轉彎，但把機身傾側得更大，轉彎的半徑會怎樣改變？試解釋。', r'If the pilot turns at the same speed but banks more steeply, how will the radius of the turn change? Explain.',
       r'半徑減小 \quad 1\\$r=\dfrac{v^2}{g\tan\theta}$，$v$ 不變而 $\theta$ 增大，$\tan\theta$ 增大，所以 $r$ 減小（升力的水平分量佔較大比例，提供較大的向心力） \quad 1',
       r'The radius decreases \quad 1\\$r=\dfrac{v^2}{g\tan\theta}$; with $v$ unchanged and a larger $\theta$, $\tan\theta$ increases, so $r$ decreases (a larger share of the lift is horizontal, giving a larger centripetal force) \quad 1', '1+1')],
    **F(plane, round(th))))

# SQ16 中：火車彎軌
m, r, v = 5.0e4, 500, 20
Fs_ = m * v ** 2 / r
th = deg(math.atan(v ** 2 / (r * G)))
Q.append(sq(2,
    r'一列質量 $5.0\times10^{4}$ kg 的火車以 20 %s 駛過一段半徑 500 m 的彎軌。' % MS,
    r'A train of mass $5.0\times10^{4}$ kg travels round a curved track of radius 500 m at 20 %s.' % MS,
    [P(2, 3, r'若路軌是水平的，求外側路軌須對車輪輪緣施加的側向力。', r'If the track is level, find the sideways force that the outer rail must exert on the flanges of the wheels.',
       r'$F=\dfrac{mv^2}{r}=\dfrac{(5.0\times10^4)(20^2)}{500}$ \quad 1M\\$=%s$ N \quad 1A' % sci(Fs_, 2),
       r'$F=\dfrac{mv^2}{r}=\dfrac{(5.0\times10^4)(20^2)}{500}$ \quad 1M\\$=%s$ N \quad 1A' % sci(Fs_, 2), '1M+1A'),
     P(1, 2, r'鐵路公司把彎位的外側路軌提高，使路軌傾斜。解釋這樣做有甚麼好處。', r'The railway company raises the outer rail at the bend so that the track is banked. Explain the advantage of doing so.',
       r'路軌對火車的正向反作用力有水平分量提供（部分或全部）向心力，減少輪緣與路軌之間的側向力，從而減少磨損及出軌的危險 \quad 1',
       r'The normal reaction from the track then has a horizontal component that provides (part or all of) the centripetal force, reducing the sideways force between the flanges and the rail, and hence wear and the risk of derailment \quad 1', '1'),
     P(2, 3, r'求路軌應傾斜的角度，使火車以 20 %s 行駛時路軌無需施加側向力。' % MS, r'Find the angle of banking such that no sideways force is needed when the train travels at 20 %s.' % MS,
       r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{20^2}{500\times9.81}$ \quad 1M\\$\theta=$ %s \quad 1A' % dg(th),
       r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{20^2}{500\times9.81}$ \quad 1M\\$\theta=$ %s \quad 1A' % dg(th), '1M+1A')]))

# SQ17 中：轉筒機動遊戲
m, r, w = 60, 2.0, 3.5
R = m * r * w ** 2
kmin = m * G / R
Q.append(sq(2,
    r'下圖為一個轉筒機動遊戲的側視剖面。一名質量 60 kg 的乘客背貼筒壁，隨轉筒以角速度 3.5 %s 作半徑 2.0 m 的水平圓周運動。地板降下後，乘客沒有滑下。' % RS,
    r'The figure shows a side cross-section of a rotor ride. A rider of mass 60 kg stands with his back against the wall and moves with the drum in a horizontal circle of radius 2.0 m at an angular velocity of 3.5 %s. After the floor is lowered, the rider does not slide down.' % RS,
    [P(2, 3, r'寫出地板降下後作用於乘客的三個力，並指出哪一個力提供向心力。', r'Name the three forces acting on the rider after the floor is lowered, and state which one provides the centripetal force.',
       r'重量、筒壁的正向反作用力、筒壁的摩擦力（向上） \quad 1\\正向反作用力（水平指向轉軸）提供向心力 \quad 1',
       r'Weight, normal reaction from the wall, friction from the wall (upwards) \quad 1\\The normal reaction (horizontally towards the axis) provides the centripetal force \quad 1', '1+1'),
     P(1, 2, r'求筒壁對乘客的正向反作用力。', r'Find the normal reaction on the rider by the wall.',
       r'$R=mr\omega^2=60\times2.0\times3.5^2=%s$ N \quad 1' % sf(R, 3), r'$R=mr\omega^2=60\times2.0\times3.5^2=%s$ N \quad 1' % sf(R, 3), '1'),
     P(2, 3, r'筒壁對乘客可提供的最大摩擦力是正向反作用力的 $k$ 倍。求 $k$ 的最小值。', r'The maximum friction the wall can provide on the rider is $k$ times the normal reaction. Find the minimum value of $k$.',
       r'摩擦力須等於重量：$kR\ge mg$ \quad 1M\\$k\ge\dfrac{60\times9.81}{%s}=%s$ \quad 1A' % (sf(R, 3), sf(kmin, 3)),
       r'Friction must equal the weight: $kR\ge mg$ \quad 1M\\$k\ge\dfrac{60\times9.81}{%s}=%s$ \quad 1A' % (sf(R, 3), sf(kmin, 3)), '1M+1A')],
    **F(rotor, '2.0 m')))

# SQ18 中：實驗室的傾斜環形軌道
th, r = 25, 0.80
v = math.sqrt(r * G * math.tan(rad(th)))
Tl = 2 * PI * r / v
Q.append(sq(2,
    r'一輛玩具車在實驗室內一條光滑的傾斜環形軌道上行駛。軌道與水平成 $25^\circ$，玩具車沿半徑 0.80 m 的水平圓周運動而沒有沿軌道向上或向下滑動。下圖為軌道的橫截面。',
    r'A toy car runs on a smooth banked circular track in the laboratory. The track makes $25^\circ$ with the horizontal and the car moves in a horizontal circle of radius 0.80 m without sliding up or down the track. The figure shows the cross-section of the track.',
    [P(2, 3, r'求玩具車的速率。', r'Find the speed of the toy car.',
       r'$\tan25^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{0.80\times9.81\times\tan25^\circ}=%s$ %s \quad 1A' % (sf(v, 3), MS),
       r'$\tan25^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{0.80\times9.81\times\tan25^\circ}=%s$ %s \quad 1A' % (sf(v, 3), MS), '1M+1A'),
     P(2, 3, r'求玩具車行走一圈所需的時間。', r'Find the time taken for the toy car to go round once.',
       r'時間 $=\dfrac{2\pi r}{v}=\dfrac{2\pi\times0.80}{%s}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(v, 3), sf(Tl, 3)),
       r'Time $=\dfrac{2\pi r}{v}=\dfrac{2\pi\times0.80}{%s}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(v, 3), sf(Tl, 3)), '1M+1A'),
     P(1, 2, r'在玩具車上加放一塊砝碼，令它的質量加倍。它要以甚麼速率行駛才不會滑動？', r'A mass is added to the toy car so that its mass is doubled. At what speed must it travel so as not to slide?',
       r'速率不變，仍為 %s %s（$\tan\theta=\dfrac{v^2}{rg}$ 與質量無關） \quad 1' % (sf(v, 3), MS), r'The same speed, %s %s ($\tan\theta=\dfrac{v^2}{rg}$ does not depend on mass) \quad 1' % (sf(v, 3), MS), '1')],
    **F(bank, 25, thl=r'$25^\circ$')))

# SQ19 中：飛椅
a_, l_, th, m = 2.5, 5.0, 40, 70
r = a_ + l_ * math.sin(rad(th))
Tn = m * G / math.cos(rad(th))
v = math.sqrt(G * r * math.tan(rad(th)))
Tp = 2 * PI * r / v
Q.append(sq(2,
    r'下圖為遊樂場「飛椅」的示意圖。水平臂長 2.5 m，座椅以長 5.0 m 的鏈吊在臂端。整個裝置以勻速轉動時，鏈與豎直線成 $40^\circ$。座椅連乘客的總質量為 70 kg，可視為質點，鏈的質量可略去不計。',
    r'The figure shows a fairground "flying chair" ride. The horizontal arm is 2.5 m long and the chair hangs from its end by a chain of length 5.0 m. When the ride turns at a constant rate, the chain makes $40^\circ$ with the vertical. The chair with its rider has a total mass of 70 kg and may be treated as a particle; the mass of the chain is negligible.',
    [P(1, 2, r'求座椅作圓周運動的半徑 $r$。', r'Find the radius $r$ of the circular motion of the chair.',
       r'$r=2.5+5.0\sin40^\circ=%s$ m \quad 1' % sf(r, 3), r'$r=2.5+5.0\sin40^\circ=%s$ m \quad 1' % sf(r, 3), '1'),
     P(2, 3, r'求鏈的張力。', r'Find the tension in the chain.',
       r'$T\cos40^\circ=mg$ \quad 1M\\$T=\dfrac{70\times9.81}{\cos40^\circ}=%s$ N \quad 1A' % sf(Tn, 3),
       r'$T\cos40^\circ=mg$ \quad 1M\\$T=\dfrac{70\times9.81}{\cos40^\circ}=%s$ N \quad 1A' % sf(Tn, 3), '1M+1A'),
     P(2, 3, r'求座椅的速率。', r'Find the speed of the chair.',
       r'$T\sin40^\circ=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{9.81\times%s\times\tan40^\circ}=%s$ %s \quad 1A' % (sf(r, 3), sf(v, 3), MS),
       r'$T\sin40^\circ=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{9.81\times%s\times\tan40^\circ}=%s$ %s \quad 1A' % (sf(r, 3), sf(v, 3), MS), '1M+1A'),
     P(1, 2, r'求裝置轉一圈所需的時間。', r'Find the time for the ride to make one revolution.',
       r'$\dfrac{2\pi r}{v}=%s$ s \quad 1' % sf(Tp, 3), r'$\dfrac{2\pi r}{v}=%s$ s \quad 1' % sf(Tp, 3), '1')],
    **F(chair, 40, '2.5 m', '5.0 m', r'$40^\circ$')))

# SQ20 中：迴旋處
vk, r, k, k2 = 36, 15, 0.75, 0.45
v = vk / 3.6
need = v ** 2 / r
mx = k * G
v2 = math.sqrt(k2 * G * r)
Q.append(sq(2,
    r'一輛汽車以 36 km h$^{-1}$ 駛進一個水平的迴旋處，沿半徑 15 m 的圓周行駛。路面乾爽時，路面對輪胎可提供的最大側向摩擦力是汽車重量的 0.75 倍。',
    r'A car enters a level roundabout at 36 km h$^{-1}$ and travels round a circle of radius 15 m. When the road is dry, the maximum sideways friction the road can provide on the tyres is 0.75 times the weight of the car.',
    [P(3, 4, r'判斷汽車在乾爽路面上會否打滑，並列出計算。', r'Determine, with calculations, whether the car skids on the dry road.',
       r'$v=\dfrac{36}{3.6}=10$ %s \quad 1A\\所需 $\dfrac{v^2}{r}=\dfrac{10^2}{15}=%s$ %s；最大可提供 $0.75g=%s$ %s \quad 1M\\所需的小於最大值，不會打滑 \quad 1A' % (MS, sf(need, 3), MS2, sf(mx, 3), MS2),
       r'$v=\dfrac{36}{3.6}=10$ %s \quad 1A\\Required $\dfrac{v^2}{r}=\dfrac{10^2}{15}=%s$ %s; maximum available $0.75g=%s$ %s \quad 1M\\The required value is less than the maximum, so it does not skid \quad 1A' % (MS, sf(need, 3), MS2, sf(mx, 3), MS2), '1A+1M+1A'),
     P(2, 3, r'路面有油漬時，最大側向摩擦力減至重量的 0.45 倍。求汽車在迴旋處不打滑的最高速率（以 km h$^{-1}$ 表示）。',
       r'When there is oil on the road, the maximum sideways friction falls to 0.45 times the weight. Find the maximum speed (in km h$^{-1}$) at which the car can go round the roundabout without skidding.',
       r'$v=\sqrt{0.45\times9.81\times15}=%s$ %s \quad 1M\\$=%s$ km h$^{-1}$ \quad 1A' % (sf(v2, 3), MS, sf(v2 * 3.6, 3)),
       r'$v=\sqrt{0.45\times9.81\times15}=%s$ %s \quad 1M\\$=%s$ km h$^{-1}$ \quad 1A' % (sf(v2, 3), MS, sf(v2 * 3.6, 3)), '1M+1A')]))

assert need < mx and v2 * 3.6 < vk

# SQ21 中：小孔，由周期求半徑
m, M, Tp, Tp2 = 0.12, 0.36, 1.0, 0.80
w = 2 * PI / Tp
Tn = M * G
r = Tn / (m * w ** 2)
r2 = r * (Tp2 / Tp) ** 2
Q.append(sq(2,
    r'下圖中，質量 $m=0.12$ kg 的小圓盤放在光滑水平桌面上，以輕繩穿過小孔連接質量 $M=0.36$ kg 的重物。小圓盤繞小孔作勻速圓周運動，每 1.0 s 轉一圈，重物保持靜止。',
    r'In the figure, a puck of mass $m=0.12$ kg on a smooth horizontal table is connected by a light string through a small hole to a hanging mass $M=0.36$ kg. The puck moves at constant speed in a circle about the hole, making one revolution every 1.0 s, while the hanging mass stays at rest.',
    [P(1, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'$T=Mg=0.36\times9.81=%s$ N \quad 1' % sf(Tn, 3), r'$T=Mg=0.36\times9.81=%s$ N \quad 1' % sf(Tn, 3), '1'),
     P(2, 3, r'求圓周的半徑 $r$。', r'Find the radius $r$ of the circle.',
       r'$\omega=\dfrac{2\pi}{1.0}=%s$ %s；$T=mr\omega^2$ \quad 1M\\$r=\dfrac{%s}{0.12\times%s^2}=%s$ m \quad 1A' % (sf(w, 3), RS, sf(Tn, 3), sf(w, 3), sf(r, 3)),
       r'$\omega=\dfrac{2\pi}{1.0}=%s$ %s; $T=mr\omega^2$ \quad 1M\\$r=\dfrac{%s}{0.12\times%s^2}=%s$ m \quad 1A' % (sf(w, 3), RS, sf(Tn, 3), sf(w, 3), sf(r, 3)), '1M+1A'),
     P(2, 3, r'兩個質量不變。若要令小圓盤每 0.80 s 轉一圈而重物仍保持靜止，圓周的半徑應是多少？', r'The two masses are unchanged. If the puck is to make one revolution every 0.80 s with the hanging mass still at rest, what should the radius be?',
       r'張力不變，$r\omega^2$ 不變，$r\propto T^2$ \quad 1M\\$r^{\prime}=%s\times\left(\dfrac{0.80}{1.0}\right)^2=%s$ m \quad 1A' % (sf(r, 3), sf(r2, 3)),
       r'The tension is unchanged, so $r\omega^2$ is constant and $r\propto T^2$ \quad 1M\\$r^{\prime}=%s\times\left(\dfrac{0.80}{1.0}\right)^2=%s$ m \quad 1A' % (sf(r, 3), sf(r2, 3)), '1M+1A')],
    **F(puck, '$m$', '$M$', '$r$')))

# SQ22 中：唱盤三個轉速
r = 0.10
rpms = [(r'$33\frac{1}{3}$', 100 / 3), ('45', 45), ('78', 78)]
wsr = [2 * PI * n / 60 for _, n in rpms]
k45, k78 = r * wsr[1] ** 2 / G, r * wsr[2] ** 2 / G
Q.append(sq(2,
    r'一枚硬幣放在唱盤上，與轉軸相距 0.10 m。唱盤有三個轉速設定，結果如下表。',
    r'A coin is placed on a record turntable 0.10 m from the axis. The turntable has three speed settings and the results are shown in the table.',
    [P(2, 3, r'求轉速為每分鐘 45 圈及 78 圈時唱盤的角速度。', r'Find the angular velocity of the turntable at 45 and at 78 revolutions per minute.',
       r'45：$\omega=\dfrac{45\times2\pi}{60}=%s$ %s \quad 1A\\78：$\omega=\dfrac{78\times2\pi}{60}=%s$ %s \quad 1A' % (sf(wsr[1], 3), RS, sf(wsr[2], 3), RS),
       r'45: $\omega=\dfrac{45\times2\pi}{60}=%s$ %s \quad 1A\\78: $\omega=\dfrac{78\times2\pi}{60}=%s$ %s \quad 1A' % (sf(wsr[1], 3), RS, sf(wsr[2], 3), RS), '1A+1A'),
     P(2, 3, r'唱盤對硬幣可提供的最大摩擦力是硬幣重量的 $k$ 倍。由表中結果，求 $k$ 的可能範圍。', r'The maximum friction the turntable can provide on the coin is $k$ times its weight. From the results, find the possible range of $k$.',
       r'不滑動需 $kmg\ge mr\omega^2$，即 $k\ge\dfrac{r\omega^2}{g}$ \quad 1M\\45 圈時不滑：$k\ge%s$；78 圈時滑動：$k<%s$，所以 $%s\le k<%s$ \quad 1A' % (sf(k45, 3), sf(k78, 3), sf(k45, 3), sf(k78, 3)),
       r'Not slipping requires $kmg\ge mr\omega^2$, i.e. $k\ge\dfrac{r\omega^2}{g}$ \quad 1M\\No slipping at 45: $k\ge%s$; slipping at 78: $k<%s$, so $%s\le k<%s$ \quad 1A' % (sf(k45, 3), sf(k78, 3), sf(k45, 3), sf(k78, 3)), '1M+1A'),
     P(1, 2, r'若把硬幣移至與轉軸相距 0.05 m 處，以每分鐘 45 圈轉動，硬幣會否滑動？試解釋。', r'If the coin is moved to 0.05 m from the axis and the turntable rotates at 45 revolutions per minute, will the coin slip? Explain.',
       r'不會。所需向心力 $mr\omega^2\propto r$，$r$ 減半後所需摩擦力更小，而在 0.10 m 時已不會滑動 \quad 1',
       r'No. The centripetal force needed, $mr\omega^2$, is proportional to $r$; halving $r$ needs even less friction, and the coin already does not slip at 0.10 m \quad 1', '1')],
    **F(table, [(('每分鐘轉數', 'rev per minute'), [x for x, _ in rpms]), (('硬幣有否滑動', 'coin slips?'), [('否', 'no'), ('否', 'no'), ('有', 'yes')])], hw=3.0, cw=1.6)))

# SQ23 中：硬幣開始滑動時的角速度（實驗數據）
kk = 0.35
rs = [0.05, 0.08, 0.10, 0.15]
wsl = [float(sf(math.sqrt(kk * G / x), 2)) for x in rs]
prods = [x * y ** 2 for x, y in zip(rs, wsl)]
kest = sum(prods) / len(prods) / G
Q.append(sq(2,
    r'一名學生研究硬幣在水平轉盤上開始滑動時轉盤的角速度 $\omega$。他把同一枚硬幣放在與轉軸相距 $r$ 的不同位置，結果如下表。',
    r'A student investigates the angular velocity $\omega$ of a horizontal turntable at which a coin starts to slip. He places the same coin at different distances $r$ from the axis. The results are shown in the table.',
    [P(2, 3, r'描述如何量度硬幣開始滑動時轉盤的角速度。', r'Describe how the angular velocity of the turntable at which the coin starts to slip can be measured.',
       r'慢慢增加轉盤的轉速，直至硬幣剛開始滑動 \quad 1\\用秒錶量度轉盤在該轉速下轉若干圈（例如 10 圈）所需的時間 $t$，$\omega=\dfrac{2\pi\times10}{t}$ \quad 1',
       r'Increase the rate of rotation slowly until the coin just starts to slip \quad 1\\Use a stopwatch to time a number of revolutions (e.g. 10) at that rate; $\omega=\dfrac{2\pi\times10}{t}$ \quad 1', '1+1'),
     P(2, 3, r'計算各組數據的 $r\omega^2$，並說明結果顯示甚麼。', r'Calculate $r\omega^2$ for each set of data and state what the results show.',
       r'$r\omega^2$ 分別約為 %s %s \quad 1A\\大致相同：硬幣開始滑動時的向心加速度不變（最大摩擦力不變） \quad 1' % ('、'.join(sf(p, 3) for p in prods), MS2),
       r'$r\omega^2$ is about %s %s respectively \quad 1A\\They are about the same: the centripetal acceleration at which the coin slips is constant (the maximum friction is constant) \quad 1' % (', '.join(sf(p, 3) for p in prods), MS2), '1A+1'),
     P(2, 3, r'轉盤對硬幣可提供的最大摩擦力是硬幣重量的 $k$ 倍。估算 $k$。', r'The maximum friction the turntable can provide on the coin is $k$ times its weight. Estimate $k$.',
       r'$kmg=mr\omega^2$，$k=\dfrac{r\omega^2}{g}$ \quad 1M\\平均 $r\omega^2\approx%s$ %s，$k\approx%s$ \quad 1A' % (sf(sum(prods) / 4, 3), MS2, sf(kest, 2)),
       r'$kmg=mr\omega^2$, $k=\dfrac{r\omega^2}{g}$ \quad 1M\\Mean $r\omega^2\approx%s$ %s, $k\approx%s$ \quad 1A' % (sf(sum(prods) / 4, 3), MS2, sf(kest, 2)), '1M+1A')],
    **F(table, [(('$r$ / m', '$r$ / m'), ['%.2f' % x for x in rs]), (('$\\omega$ / rad s$^{-1}$', '$\\omega$ / rad s$^{-1}$'), [sf(y, 2) for y in wsl])], hw=2.8)))

# SQ24 中：錐擺周期與高度 h 的關係
hs = [0.20, 0.40, 0.60, 0.80]
t10 = [float(sf(10 * 2 * PI * math.sqrt(h / G), 3)) for h in hs]
gs = [h * (2 * PI / (t / 10)) ** 2 for h, t in zip(hs, t10)]
Q.append(sq(2,
    r'一個擺錘以輕繩懸掛於 O，作錐擺運動。$h$ 是 O 與擺錘圓周平面之間的豎直距離，如下圖所示。',
    r'A bob hangs from O by a light string and moves as a conical pendulum. $h$ is the vertical distance between O and the plane of the circle of the bob, as shown.',
    [P(2, 4, r'證明擺錘的周期 $T=2\pi\sqrt{\dfrac{h}{g}}$。', r'Show that the period of the bob is $T=2\pi\sqrt{\dfrac{h}{g}}$.',
       r'$\tan\theta=\dfrac{r\omega^2}{g}$，而由幾何 $\tan\theta=\dfrac{r}{h}$ \quad 1M\\$\dfrac{r}{h}=\dfrac{r\omega^2}{g}$，$\omega=\sqrt{\dfrac{g}{h}}$，$T=\dfrac{2\pi}{\omega}=2\pi\sqrt{\dfrac{h}{g}}$ \quad 1',
       r'$\tan\theta=\dfrac{r\omega^2}{g}$, and from the geometry $\tan\theta=\dfrac{r}{h}$ \quad 1M\\$\dfrac{r}{h}=\dfrac{r\omega^2}{g}$, $\omega=\sqrt{\dfrac{g}{h}}$, $T=\dfrac{2\pi}{\omega}=2\pi\sqrt{\dfrac{h}{g}}$ \quad 1', '1M+1'),
     P(2, 3, r'一名學生量度不同 $h$ 時擺錘轉 10 圈所需的時間 $t$，其中一組結果為：$h=0.40$ m 時 $t=%s$ s。由此求 $g$。' % sf(t10[1], 3),
       r'A student measures the time $t$ for 10 revolutions for different $h$. One result is $t=%s$ s when $h=0.40$ m. Use it to find $g$.' % sf(t10[1], 3),
       r'$T=\dfrac{%s}{10}=%s$ s \quad 1M\\$g=\dfrac{4\pi^2h}{T^2}=\dfrac{4\pi^2\times0.40}{%s^2}=%s$ %s \quad 1A' % (sf(t10[1], 3), sf(t10[1] / 10, 3), sf(t10[1] / 10, 3), sf(gs[1], 3), MS2),
       r'$T=\dfrac{%s}{10}=%s$ s \quad 1M\\$g=\dfrac{4\pi^2h}{T^2}=\dfrac{4\pi^2\times0.40}{%s^2}=%s$ %s \quad 1A' % (sf(t10[1], 3), sf(t10[1] / 10, 3), sf(t10[1] / 10, 3), sf(gs[1], 3), MS2), '1M+1A'),
     P(1, 2, r'為甚麼量度 10 圈的時間，而不只量度 1 圈？', r'Why is the time for 10 revolutions measured instead of just 1 revolution?',
       r'減少量度時間的百分誤差（反應時間的影響相對較小） \quad 1', r'To reduce the percentage error in timing (the effect of reaction time becomes relatively small) \quad 1', '1')],
    **F(cone, 35, hl='$h$')))

# ---------------- SQ 難 ----------------
# SQ25 難：傾斜彎道，高於設計速率
th, r, v1 = 16, 100, 25
v0 = math.sqrt(r * G * math.tan(rad(th)))
Q.append(sq(3,
    r'下圖為一條傾斜彎道的橫截面，路面與水平成 $16^\circ$，彎道半徑為 100 m。',
    r'The figure shows the cross-section of a banked curve. The road makes $16^\circ$ with the horizontal and the radius of the bend is 100 m.',
    [P(2, 3, r'求這條彎道的設計速率（即無需摩擦力的速率）。', r'Find the design speed of the bend (the speed at which no friction is needed).',
       r'$\tan16^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v_0=\sqrt{100\times9.81\times\tan16^\circ}=%s$ %s \quad 1A' % (sf(v0, 3), MS),
       r'$\tan16^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v_0=\sqrt{100\times9.81\times\tan16^\circ}=%s$ %s \quad 1A' % (sf(v0, 3), MS), '1M+1A'),
     P(3, 5, r'一輛汽車以 25 %s 沿同一水平圓周駛過彎道而沒有滑動。指出路面對汽車的摩擦力的方向，並解釋為何需要這個摩擦力。' % MS,
       r'A car rounds the bend along the same horizontal circle at 25 %s without sliding. State the direction of the friction on the car by the road and explain why this friction is needed.' % MS,
       r'25 %s 大於設計速率 \quad 1\\所需向心力 $\dfrac{mv^2}{r}$ 較大，單靠正向反作用力的水平分量不足夠，汽車有沿斜面向上滑的趨勢 \quad 1\\摩擦力沿斜面向下，其水平分量指向圓心，補足向心力 \quad 1' % MS,
       r'25 %s is higher than the design speed \quad 1\\The centripetal force needed, $\dfrac{mv^2}{r}$, is larger and the horizontal component of the normal reaction alone is not enough; the car tends to slide up the slope \quad 1\\Friction acts down the slope; its horizontal component points to the centre and supplies the extra centripetal force \quad 1' % MS, '1+1+1'),
     P(1, 2, r'若路面結冰而變得光滑，以 25 %s 行駛的汽車會怎樣？' % MS, r'If the road becomes smooth because of ice, what will happen to a car travelling at 25 %s?' % MS,
       r'汽車會沿斜面向上（向彎道外側）滑，駛向較大半徑的路徑 \quad 1', r'The car slides up the slope (towards the outside of the bend), moving onto a path of larger radius \quad 1', '1')],
    **F(bank, 16, thl=r'$16^\circ$')))

# SQ26 難：錐擺的繩斷後作平拋運動
Ls, th, H = 0.50, 40, 1.20
r = Ls * math.sin(rad(th))
v = math.sqrt(G * r * math.tan(rad(th)))
tf = math.sqrt(2 * H / G)
d = v * tf
D = math.sqrt(r ** 2 + d ** 2)
Q.append(sq(3,
    r'一個擺錘以一條長 0.50 m 的輕繩懸掛，作錐擺運動，繩與豎直線成 $40^\circ$。擺錘的圓周平面在水平地面以上 1.20 m，如下圖所示。某一刻繩突然斷掉。忽略空氣阻力。',
    r'A bob hangs from a light string of length 0.50 m and moves as a conical pendulum with the string at $40^\circ$ to the vertical. The plane of its circle is 1.20 m above the level ground, as shown. At some instant the string suddenly breaks. Neglect air resistance.',
    [P(2, 3, r'求繩斷前擺錘的速率。', r'Find the speed of the bob before the string breaks.',
       r'$r=0.50\sin40^\circ=%s$ m；$\tan40^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{9.81\times%s\times\tan40^\circ}=%s$ %s \quad 1A' % (sf(r, 3), sf(r, 3), sf(v, 3), MS),
       r'$r=0.50\sin40^\circ=%s$ m; $\tan40^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{9.81\times%s\times\tan40^\circ}=%s$ %s \quad 1A' % (sf(r, 3), sf(r, 3), sf(v, 3), MS), '1M+1A'),
     P(1, 2, r'描述繩斷後擺錘的運動。', r'Describe the motion of the bob after the string breaks.',
       r'以速率 $v$ 沿圓周的切線方向水平拋出，作平拋運動（只受重力） \quad 1', r'It is projected horizontally with speed $v$ along the tangent to the circle and undergoes horizontal projectile motion (only gravity acts) \quad 1', '1'),
     P(2, 3, r'求擺錘落地前在水平方向移動的距離。', r'Find the horizontal distance travelled by the bob before it lands.',
       r'$1.20=\dfrac{1}{2}(9.81)t^2$，$t=%s$ s \quad 1M\\水平距離 $=vt=%s$ m \quad 1A' % (sf(tf, 3), sf(d, 3)),
       r'$1.20=\dfrac{1}{2}(9.81)t^2$, $t=%s$ s \quad 1M\\Horizontal distance $=vt=%s$ m \quad 1A' % (sf(tf, 3), sf(d, 3)), '1M+1A'),
     P(2, 3, r'求落地點與圓心正下方的地面位置之間的距離。', r'Find the distance between the landing point and the point on the ground directly below the centre of the circle.',
       r'切線與半徑互相垂直 \quad 1M\\距離 $=\sqrt{%s^2+%s^2}=%s$ m \quad 1A' % (sf(r, 3), sf(d, 3), sf(D, 3)),
       r'The tangent is perpendicular to the radius \quad 1M\\Distance $=\sqrt{%s^2+%s^2}=%s$ m \quad 1A' % (sf(r, 3), sf(d, 3), sf(D, 3)), '1M+1A')],
    **F(cone, 40, sl='0.50 m', thl=r'$40^\circ$', floor='1.20 m')))

# SQ27 難：貨車上的箱
r, v, k = 50, 15, 0.35
need = v ** 2 / r
mx = k * G
vmax = math.sqrt(k * G * r)
Q.append(sq(3,
    r'一輛貨車的平板車斗上放着一個沒有綁緊的木箱。貨車以 15 %s 駛過水平路面上半徑 50 m 的彎道。車斗對木箱可提供的最大摩擦力是木箱重量的 0.35 倍。' % MS,
    r'An unsecured wooden box rests on the flat deck of a lorry. The lorry rounds a bend of radius 50 m on a level road at 15 %s. The maximum friction the deck can provide on the box is 0.35 times the weight of the box.' % MS,
    [P(2, 3, r'通過計算，判斷木箱會否在車斗上滑動。', r'By calculation, determine whether the box slides on the deck.',
       r'所需加速度 $\dfrac{15^2}{50}=%s$ %s；摩擦力最多可提供 $0.35\times9.81=%s$ %s \quad 1M\\所需的大於可提供的，木箱會滑動 \quad 1A' % (sf(need, 3), MS2, sf(mx, 3), MS2),
       r'Acceleration needed $\dfrac{15^2}{50}=%s$ %s; friction can provide at most $0.35\times9.81=%s$ %s \quad 1M\\The required value exceeds what is available, so the box slides \quad 1A' % (sf(need, 3), MS2, sf(mx, 3), MS2), '1M+1A'),
     P(2, 3, r'司機看見木箱滑向車斗的外側（遠離彎道圓心的一側）。他說木箱「被離心力推出去」。試以物理原理正確解釋木箱相對貨車的運動。',
       r'The driver sees the box slide towards the outer side of the deck (away from the centre of the bend). He says the box is "pushed out by a centrifugal force". Explain correctly, using physics principles, the motion of the box relative to the lorry.',
       r'摩擦力不足以提供木箱沿半徑 50 m 圓周運動所需的向心力 \quad 1\\木箱的路徑彎曲得比貨車少（較接近原來的直線方向），而貨車向內轉，所以木箱相對貨車移向外側；並沒有向外的力作用於木箱 \quad 1',
       r'Friction is not enough to provide the centripetal force the box needs to move in the 50 m circle \quad 1\\The path of the box curves less than that of the lorry (closer to its original straight-line direction) while the lorry turns inwards, so the box moves outwards relative to the lorry; no outward force acts on the box \quad 1', '1+1'),
     P(2, 3, r'求貨車駛過這個彎道時，木箱不會滑動的最高速率。', r'Find the maximum speed of the lorry on this bend for the box not to slide.',
       r'$0.35mg=\dfrac{mv^2}{50}$ \quad 1M\\$v=\sqrt{0.35\times9.81\times50}=%s$ %s \quad 1A' % (sf(vmax, 3), MS),
       r'$0.35mg=\dfrac{mv^2}{50}$ \quad 1M\\$v=\sqrt{0.35\times9.81\times50}=%s$ %s \quad 1A' % (sf(vmax, 3), MS), '1M+1A')]))

# SQ28 難：橡膠塞實驗中尼龍線不水平
Mh, mb, Ls = 0.15, 0.020, 0.70
w = math.sqrt(Mh * G / (mb * Ls))
t10 = 10 * 2 * PI / w
Q.append(sq(3,
    r'在「橡膠塞—玻璃管」向心力實驗中，橡膠塞的質量為 $m$，管頂至橡膠塞的尼龍線長度為 $L$，尼龍線下端吊着質量為 $M$ 的砝碼，砝碼保持靜止。實際上，管頂以上的尼龍線並不水平，而是與豎直線成角 $\phi$（$\phi$ 略小於 $90^\circ$）。忽略尼龍線與玻璃管之間的摩擦。',
    r'In the "rubber bung and glass tube" experiment on centripetal force, the bung has mass $m$, the length of string from the top of the tube to the bung is $L$, and masses of mass $M$ hang at rest from the lower end of the string. In fact, the string above the tube is not horizontal but makes an angle $\phi$ with the vertical ($\phi$ slightly less than $90^\circ$). Neglect friction between the string and the tube.',
    [P(2, 3, r'解釋為何尼龍線不可能完全水平。', r'Explain why the string cannot be exactly horizontal.',
       r'橡膠塞受重量（豎直向下） \quad 1\\須由張力的豎直分量與重量平衡，所以尼龍線必須略向下傾斜 \quad 1',
       r'The bung has weight (vertically downwards) \quad 1\\It must be balanced by a vertical component of the tension, so the string must slope slightly downwards \quad 1', '1+1'),
     P(2, 3, r'證明 $Mg=mL\omega^2$，其中 $\omega$ 為橡膠塞的角速度。', r'Show that $Mg=mL\omega^2$, where $\omega$ is the angular velocity of the bung.',
       r'張力 $T=Mg$；圓周半徑 $r=L\sin\phi$ \quad 1M\\水平：$T\sin\phi=m(L\sin\phi)\omega^2$，$\sin\phi$ 抵消，得 $Mg=mL\omega^2$ \quad 1',
       r'Tension $T=Mg$; radius of the circle $r=L\sin\phi$ \quad 1M\\Horizontal: $T\sin\phi=m(L\sin\phi)\omega^2$; $\sin\phi$ cancels, giving $Mg=mL\omega^2$ \quad 1', '1M+1'),
     P(2, 3, r'若 $M=0.15$ kg、$m=0.020$ kg、$L=0.70$ m，求橡膠塞轉 10 圈所需的時間。', r'If $M=0.15$ kg, $m=0.020$ kg and $L=0.70$ m, find the time for the bung to make 10 revolutions.',
       r'$\omega=\sqrt{\dfrac{0.15\times9.81}{0.020\times0.70}}=%s$ %s \quad 1M\\10 圈時間 $=\dfrac{10\times2\pi}{%s}=%s$ s \quad 1A' % (sf(w, 3), RS, sf(w, 3), sf(t10, 3)),
       r'$\omega=\sqrt{\dfrac{0.15\times9.81}{0.020\times0.70}}=%s$ %s \quad 1M\\Time for 10 rev $=\dfrac{10\times2\pi}{%s}=%s$ s \quad 1A' % (sf(w, 3), RS, sf(w, 3), sf(t10, 3)), '1M+1A')],
    **F(bung)))

# SQ29 難：客機轉一整圈
v, th = 100, 35
r = v ** 2 / (G * math.tan(rad(th)))
tt = 2 * PI * r / v
ratio = 1 / math.cos(rad(th))
Q.append(sq(3,
    r'一架客機以 100 %s 在水平面上轉彎，機翼與水平成 $35^\circ$，升力 $L$ 垂直於機翼，如下圖所示（從機尾看）。' % MS,
    r'An airliner turns in a horizontal circle at 100 %s with its wings at $35^\circ$ to the horizontal. The lift $L$ is perpendicular to the wings, as shown (viewed from behind).' % MS,
    [P(2, 3, r'求轉彎的半徑。', r'Find the radius of the turn.',
       r'$\tan35^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$r=\dfrac{100^2}{9.81\tan35^\circ}=%s$ m \quad 1A' % sf(r, 3),
       r'$\tan35^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$r=\dfrac{100^2}{9.81\tan35^\circ}=%s$ m \quad 1A' % sf(r, 3), '1M+1A'),
     P(1, 2, r'求客機轉一整圈所需的時間。', r'Find the time for the airliner to turn through a complete circle.',
       r'$\dfrac{2\pi r}{v}=%s$ s \quad 1' % sf(tt, 3), r'$\dfrac{2\pi r}{v}=%s$ s \quad 1' % sf(tt, 3), '1'),
     P(2, 3, r'一名乘客坐在座位上，座位對他的力的方向與升力相同。求座位對乘客的力與乘客重量之比，並解釋為何乘客轉彎時會感到自己「變重」。',
       r'A passenger sits on a seat, and the force from the seat on him is in the same direction as the lift. Find the ratio of the force from the seat to the weight of the passenger, and explain why the passenger feels "heavier" during the turn.',
       r'豎直：$F\cos35^\circ=mg$，$\dfrac{F}{mg}=\dfrac{1}{\cos35^\circ}=%s$ \quad 1A\\座位對乘客的力大於他的重量（它除了支持重量，還要提供向心力），所以感到變重 \quad 1' % sf(ratio, 3),
       r'Vertical: $F\cos35^\circ=mg$, $\dfrac{F}{mg}=\dfrac{1}{\cos35^\circ}=%s$ \quad 1A\\The force from the seat is larger than his weight (besides supporting the weight it also provides the centripetal force), so he feels heavier \quad 1' % sf(ratio, 3), '1A+1')],
    **F(plane, 35, thl=r'$35^\circ$')))

# SQ30 難：水平彎道與傾斜彎道
m, r, v, th = 900, 60, 20, 20
fx = v ** 2 / (r * G)
v0 = math.sqrt(r * G * math.tan(rad(th)))
Q.append(sq(3,
    r'一條賽道有兩個半徑同為 60 m 的彎道：彎道 X 是水平的，彎道 Y 的路面與水平成 $20^\circ$。一輛質量 900 kg 的賽車以 20 %s 駛過兩個彎道，沿水平圓周行駛而沒有打滑。' % MS,
    r'A race track has two bends, each of radius 60 m. Bend X is level and the road at bend Y makes $20^\circ$ with the horizontal. A racing car of mass 900 kg rounds both bends in horizontal circles at 20 %s without skidding.' % MS,
    [P(2, 3, r'求在彎道 X，路面對賽車的摩擦力，並以賽車重量的倍數表示。', r'At bend X, find the friction on the car by the road and express it as a multiple of the weight of the car.',
       r'$f=\dfrac{mv^2}{r}=\dfrac{900\times20^2}{60}=%s$ N \quad 1A\\$\dfrac{f}{mg}=\dfrac{%s}{900\times9.81}=%s$ \quad 1A' % (sf(m * v ** 2 / r, 3), sf(m * v ** 2 / r, 3), sf(fx, 3)),
       r'$f=\dfrac{mv^2}{r}=\dfrac{900\times20^2}{60}=%s$ N \quad 1A\\$\dfrac{f}{mg}=\dfrac{%s}{900\times9.81}=%s$ \quad 1A' % (sf(m * v ** 2 / r, 3), sf(m * v ** 2 / r, 3), sf(fx, 3)), '1A+1A'),
     P(2, 3, r'求彎道 Y 的設計速率（無需摩擦力的速率）。', r'Find the design speed of bend Y (the speed at which no friction is needed).',
       r'$v_0=\sqrt{rg\tan20^\circ}$ \quad 1M\\$=\sqrt{60\times9.81\times\tan20^\circ}=%s$ %s \quad 1A' % (sf(v0, 3), MS),
       r'$v_0=\sqrt{rg\tan20^\circ}$ \quad 1M\\$=\sqrt{60\times9.81\times\tan20^\circ}=%s$ %s \quad 1A' % (sf(v0, 3), MS), '1M+1A'),
     P(2, 3, r'在彎道 Y，賽車以 20 %s 行駛時，路面對它的摩擦力沿甚麼方向？這個彎道的設計對賽車有甚麼好處？' % MS,
       r'At bend Y, in what direction is the friction on the car when it travels at 20 %s? What is the advantage of this bend design for the car?' % MS,
       r'20 %s 大於設計速率，摩擦力沿斜面向下 \quad 1\\正向反作用力的水平分量已提供大部分向心力，所需摩擦力比彎道 X 的小，賽車較不易打滑（可用較高速率轉彎） \quad 1' % MS,
       r'20 %s is above the design speed, so friction acts down the slope \quad 1\\The horizontal component of the normal reaction already provides most of the centripetal force, so less friction is needed than at bend X and the car is less likely to skid (it can corner faster) \quad 1' % MS, '1+1')]))

# =====================================================================
# S（20）
# =====================================================================
# S1 易
m, v, r = 950, 16, 64
f = m * v ** 2 / r
Q.append(s(1, 2, 3,
    r'一輛質量 950 kg 的汽車以 16 %s 駛過水平路面上半徑 64 m 的彎道。求路面須對汽車提供的側向摩擦力。' % MS,
    r'A car of mass 950 kg rounds a bend of radius 64 m on a level road at 16 %s. Find the sideways friction the road must provide on the car.' % MS,
    r'$f=\dfrac{mv^2}{r}=\dfrac{950\times16^2}{64}$ \quad 1M\\$=%s$ N \quad 1A' % sf(f, 3),
    r'$f=\dfrac{mv^2}{r}=\dfrac{950\times16^2}{64}$ \quad 1M\\$=%s$ N \quad 1A' % sf(f, 3)))

# S2 易
m, r, w = 0.008, 0.09, 5.0
f = m * r * w ** 2
Q.append(s(1, 2, 3,
    r'一枚質量 8.0 g 的鈕扣放在水平轉盤上，與轉軸相距 9.0 cm。轉盤以角速度 5.0 %s 轉動，鈕扣沒有滑動。求轉盤對鈕扣的摩擦力。' % RS,
    r'A button of mass 8.0 g is placed on a horizontal turntable 9.0 cm from the axis. The turntable rotates at an angular velocity of 5.0 %s and the button does not slip. Find the friction on the button by the turntable.' % RS,
    r'$f=mr\omega^2=(8.0\times10^{-3})(0.090)(5.0^2)$ \quad 1M\\$=%s$ N \quad 1A' % sf(f, 2),
    r'$f=mr\omega^2=(8.0\times10^{-3})(0.090)(5.0^2)$ \quad 1M\\$=%s$ N \quad 1A' % sf(f, 2)))

# S3 易
Tn, th = 1.8, 28
Fc = Tn * math.sin(rad(th))
W = Tn * math.cos(rad(th))
Q.append(s(1, 2, 3,
    r'一個錐擺的繩與豎直線成 $28^\circ$，繩的張力為 1.8 N。求擺錘所受的向心力及擺錘的重量。',
    r'The string of a conical pendulum makes $28^\circ$ with the vertical and the tension is 1.8 N. Find the centripetal force on the bob and the weight of the bob.',
    r'向心力 $=1.8\sin28^\circ=%s$ N \quad 1A\\重量 $=1.8\cos28^\circ=%s$ N \quad 1A' % (sf(Fc, 3), sf(W, 3)),
    r'Centripetal force $=1.8\sin28^\circ=%s$ N \quad 1A\\Weight $=1.8\cos28^\circ=%s$ N \quad 1A' % (sf(Fc, 3), sf(W, 3))))

# S4 易
m, M, r = 0.10, 0.15, 0.30
v = math.sqrt(M * G * r / m)
Q.append(s(1, 2, 3,
    r'一個質量 0.10 kg 的小圓盤在光滑水平桌面上，以輕繩穿過桌面中央的小孔連接一個質量 0.15 kg 的靜止重物。小圓盤繞小孔作半徑 0.30 m 的勻速圓周運動。求小圓盤的速率。',
    r'A puck of mass 0.10 kg on a smooth horizontal table is connected by a light string through a small hole at the centre of the table to a hanging mass of 0.15 kg at rest. The puck moves at constant speed in a circle of radius 0.30 m about the hole. Find the speed of the puck.',
    r'$Mg=\dfrac{mv^2}{r}$：$0.15\times9.81=\dfrac{0.10v^2}{0.30}$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 3), MS),
    r'$Mg=\dfrac{mv^2}{r}$: $0.15\times9.81=\dfrac{0.10v^2}{0.30}$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 3), MS)))

# S5 易
r, Tp = 3.0, 8.0
a = 4 * PI ** 2 * r / Tp ** 2
Q.append(s(1, 2, 3,
    r'遊樂場的轉盤每 8.0 s 轉一圈。一名小孩站在轉盤上，與轉軸相距 3.0 m，相對轉盤保持靜止。求小孩的向心加速度。',
    r'A playground roundabout makes one revolution every 8.0 s. A child stands on it 3.0 m from the axis and stays at rest relative to it. Find the centripetal acceleration of the child.',
    r'$\omega=\dfrac{2\pi}{8.0}=%s$ %s \quad 1M\\$a=r\omega^2=3.0\times%s^2=%s$ %s \quad 1A' % (sf(2 * PI / Tp, 3), RS, sf(2 * PI / Tp, 3), sf(a, 3), MS2),
    r'$\omega=\dfrac{2\pi}{8.0}=%s$ %s \quad 1M\\$a=r\omega^2=3.0\times%s^2=%s$ %s \quad 1A' % (sf(2 * PI / Tp, 3), RS, sf(2 * PI / Tp, 3), sf(a, 3), MS2)))

# S6 易
m, v, r = 2.4e4, 12, 180
f = m * v ** 2 / r
Q.append(s(1, 2, 3,
    r'一輛質量 $2.4\times10^{4}$ kg 的電車以 12 %s 駛過一段半徑 180 m 的水平彎軌。求路軌須對電車施加的側向力。' % MS,
    r'A tram of mass $2.4\times10^{4}$ kg travels round a level curved track of radius 180 m at 12 %s. Find the sideways force the rails must exert on the tram.' % MS,
    r'$F=\dfrac{mv^2}{r}=\dfrac{(2.4\times10^4)(12^2)}{180}$ \quad 1M\\$=%s$ N \quad 1A' % sci(f, 3),
    r'$F=\dfrac{mv^2}{r}=\dfrac{(2.4\times10^4)(12^2)}{180}$ \quad 1M\\$=%s$ N \quad 1A' % sci(f, 3)))

# S7 中
r, th = 200, 10
v = math.sqrt(r * G * math.tan(rad(th)))
Q.append(s(2, 2, 3,
    r'一條光滑傾斜彎道的半徑為 200 m，路面與水平成 $10^\circ$。求汽車不沿斜面滑動的轉彎速率。',
    r'A smooth banked curve has a radius of 200 m and the road makes $10^\circ$ with the horizontal. Find the speed at which a car can round it without sliding along the slope.',
    r'$\tan10^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{200\times9.81\times\tan10^\circ}=%s$ %s \quad 1A' % (sf(v, 3), MS),
    r'$\tan10^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{200\times9.81\times\tan10^\circ}=%s$ %s \quad 1A' % (sf(v, 3), MS)))

# S8 中
vk, r = 90, 250
v = vk / 3.6
th = deg(math.atan(v ** 2 / (r * G)))
Q.append(s(2, 2, 3,
    r'一條高速公路的彎道半徑為 250 m，設計讓汽車以 90 km h$^{-1}$ 轉彎時無需摩擦力。路面應與水平成多大的角？',
    r'A bend on an expressway has a radius of 250 m and is designed so that cars rounding it at 90 km h$^{-1}$ need no friction. What angle should the road make with the horizontal?',
    r'$v=\dfrac{90}{3.6}=25$ %s；$\tan\theta=\dfrac{25^2}{250\times9.81}$ \quad 1M\\$\theta=$ %s \quad 1A' % (MS, dg(th)),
    r'$v=\dfrac{90}{3.6}=25$ %s; $\tan\theta=\dfrac{25^2}{250\times9.81}$ \quad 1M\\$\theta=$ %s \quad 1A' % (MS, dg(th))))

# S9 中
k, r = 0.55, 35
v = math.sqrt(k * G * r)
Q.append(s(2, 2, 3,
    r'一名單車手在水平彎道上轉彎，彎道半徑為 35 m。路面對輪胎可提供的最大側向摩擦力是單車連車手重量的 0.55 倍。求他不打滑的最高速率。',
    r'A cyclist rounds a level bend of radius 35 m. The maximum sideways friction the road can provide on the tyres is 0.55 times the weight of the bicycle and rider. Find his maximum speed without skidding.',
    r'$0.55mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{0.55\times9.81\times35}=%s$ %s \quad 1A' % (sf(v, 3), MS),
    r'$0.55mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{0.55\times9.81\times35}=%s$ %s \quad 1A' % (sf(v, 3), MS)))

# S10 中
k, r = 0.30, 0.12
w = math.sqrt(k * G / r)
rpm = w * 60 / (2 * PI)
Q.append(s(2, 3, 4,
    r'一塊小磁石放在水平轉盤上，與轉軸相距 0.12 m。轉盤對磁石可提供的最大摩擦力是磁石重量的 0.30 倍。求磁石不滑動時轉盤的最大轉速（以每分鐘轉數表示）。',
    r'A small magnet is placed on a horizontal turntable 0.12 m from the axis. The maximum friction the turntable can provide on it is 0.30 times its weight. Find the maximum rate of rotation (in revolutions per minute) for the magnet not to slip.',
    r'$0.30mg=mr\omega^2$ \quad 1M\\$\omega=\sqrt{\dfrac{0.30\times9.81}{0.12}}=%s$ %s \quad 1A\\每分鐘轉數 $=\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(w, 3), RS, sf(w, 3), sf(rpm, 3)),
    r'$0.30mg=mr\omega^2$ \quad 1M\\$\omega=\sqrt{\dfrac{0.30\times9.81}{0.12}}=%s$ %s \quad 1A\\Revolutions per minute $=\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(w, 3), RS, sf(w, 3), sf(rpm, 3))))

# S11 中
Ls, th = 0.90, 25
r = Ls * math.sin(rad(th))
v = math.sqrt(G * r * math.tan(rad(th)))
Q.append(s(2, 2, 3,
    r'一個錐擺的繩長 0.90 m，繩與豎直線成 $25^\circ$。求擺錘的速率。',
    r'A conical pendulum has a string of length 0.90 m at $25^\circ$ to the vertical. Find the speed of the bob.',
    r'$r=0.90\sin25^\circ=%s$ m；$\tan25^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(r, 3), sf(v, 3), MS),
    r'$r=0.90\sin25^\circ=%s$ m; $\tan25^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(r, 3), sf(v, 3), MS)))

# S12 中
Ls, th = 0.40, 50
Tp = 2 * PI * math.sqrt(Ls * math.cos(rad(th)) / G)
Q.append(s(2, 2, 3,
    r'一個錐擺的繩長 0.40 m，繩與豎直線成 $50^\circ$。已知錐擺的周期 $T=2\pi\sqrt{\dfrac{L\cos\theta}{g}}$，求擺錘每分鐘轉多少圈。',
    r'A conical pendulum has a string of length 0.40 m at $50^\circ$ to the vertical. Given that the period of a conical pendulum is $T=2\pi\sqrt{\dfrac{L\cos\theta}{g}}$, find the number of revolutions the bob makes per minute.',
    r'$T=2\pi\sqrt{\dfrac{0.40\cos50^\circ}{9.81}}=%s$ s \quad 1M\\每分鐘轉數 $=\dfrac{60}{%s}=%s$ \quad 1A' % (sf(Tp, 3), sf(Tp, 3), sf(60 / Tp, 3)),
    r'$T=2\pi\sqrt{\dfrac{0.40\cos50^\circ}{9.81}}=%s$ s \quad 1M\\Revolutions per minute $=\dfrac{60}{%s}=%s$ \quad 1A' % (sf(Tp, 3), sf(Tp, 3), sf(60 / Tp, 3))))

# S13 中
v, th = 80, 30
r = v ** 2 / (G * math.tan(rad(th)))
Q.append(s(2, 2, 3,
    r'一架小型飛機以 80 %s 在水平面上轉彎，機翼與水平成 $30^\circ$，升力垂直於機翼。求轉彎的半徑。' % MS,
    r'A light aircraft turns in a horizontal circle at 80 %s with its wings at $30^\circ$ to the horizontal. The lift is perpendicular to the wings. Find the radius of the turn.' % MS,
    r'$L\cos30^\circ=mg$，$L\sin30^\circ=\dfrac{mv^2}{r}$，$\tan30^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$r=\dfrac{80^2}{9.81\tan30^\circ}=%s$ m \quad 1A' % sf(r, 3),
    r'$L\cos30^\circ=mg$, $L\sin30^\circ=\dfrac{mv^2}{r}$, $\tan30^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$r=\dfrac{80^2}{9.81\tan30^\circ}=%s$ m \quad 1A' % sf(r, 3)))

# S14 中
m, r, w = 45, 2.4, 3.2
R = m * r * w ** 2
Q.append(s(2, 3, 4,
    r'在一個轉筒機動遊戲中，質量 45 kg 的乘客背貼筒壁，隨轉筒以 3.2 %s 作半徑 2.4 m 的水平圓周運動，地板降下後沒有滑下。求筒壁對乘客的正向反作用力及摩擦力。' % RS,
    r'In a rotor ride, a rider of mass 45 kg with her back against the wall moves with the drum in a horizontal circle of radius 2.4 m at 3.2 %s and does not slide down after the floor is lowered. Find the normal reaction and the friction on the rider by the wall.' % RS,
    r'$R=mr\omega^2=45\times2.4\times3.2^2$ \quad 1M\\$=%s$ N \quad 1A\\摩擦力 $=mg=45\times9.81=%s$ N（向上） \quad 1A' % (sf(R, 3), sf(m * G, 3)),
    r'$R=mr\omega^2=45\times2.4\times3.2^2$ \quad 1M\\$=%s$ N \quad 1A\\Friction $=mg=45\times9.81=%s$ N (upwards) \quad 1A' % (sf(R, 3), sf(m * G, 3))))

# S15 中
vk, k = 108, 0.90
v = vk / 3.6
r = v ** 2 / (k * G)
Q.append(s(2, 2, 3,
    r'一輛賽車以 108 km h$^{-1}$ 駛過水平彎道。路面對輪胎可提供的最大側向摩擦力是賽車重量的 0.90 倍。求彎道半徑的最小值，使賽車不會打滑。',
    r'A racing car rounds a level bend at 108 km h$^{-1}$. The maximum sideways friction the road can provide on the tyres is 0.90 times the weight of the car. Find the minimum radius of the bend for the car not to skid.',
    r'$v=\dfrac{108}{3.6}=30$ %s；$0.90mg=\dfrac{mv^2}{r}$ \quad 1M\\$r=\dfrac{30^2}{0.90\times9.81}=%s$ m \quad 1A' % (MS, sf(r, 3)),
    r'$v=\dfrac{108}{3.6}=30$ %s; $0.90mg=\dfrac{mv^2}{r}$ \quad 1M\\$r=\dfrac{30^2}{0.90\times9.81}=%s$ m \quad 1A' % (MS, sf(r, 3))))

# S16 中
v, r = 60, 400
tq = v ** 2 / (r * G)
th = math.atan(tq)
ratio = 1 / math.cos(th)
Q.append(s(2, 3, 4,
    r'一架飛機以 60 %s 在水平面上沿半徑 400 m 的圓周轉彎，升力垂直於機翼。求機翼與水平所成的角，以及升力與飛機重量之比。' % MS,
    r'An aircraft turns in a horizontal circle of radius 400 m at 60 %s. The lift is perpendicular to the wings. Find the angle between the wings and the horizontal, and the ratio of the lift to the weight of the aircraft.' % MS,
    r'$\tan\theta=\dfrac{60^2}{400\times9.81}$ \quad 1M\\$\theta=$ %s \quad 1A\\$\dfrac{L}{mg}=\dfrac{1}{\cos\theta}=%s$ \quad 1A' % (dg(deg(th)), sf(ratio, 3)),
    r'$\tan\theta=\dfrac{60^2}{400\times9.81}$ \quad 1M\\$\theta=$ %s \quad 1A\\$\dfrac{L}{mg}=\dfrac{1}{\cos\theta}=%s$ \quad 1A' % (dg(deg(th)), sf(ratio, 3))))

# S17 難：飛椅
a_, l_, th = 1.5, 3.5, 30
r = a_ + l_ * math.sin(rad(th))
v = math.sqrt(G * r * math.tan(rad(th)))
Tp = 2 * PI * r / v
Q.append(s(3, 3, 4,
    r'一部「飛椅」機動遊戲的水平臂長 1.5 m，座椅以長 3.5 m 的鏈吊在臂端。轉動時鏈與豎直線成 $30^\circ$。把座椅視為質點，忽略鏈的質量，求座椅的速率及裝置轉一圈所需的時間。',
    r'A "flying chair" ride has a horizontal arm of length 1.5 m, and each chair hangs from the end of the arm by a chain of length 3.5 m. When the ride turns, the chain makes $30^\circ$ with the vertical. Treating the chair as a particle and neglecting the mass of the chain, find the speed of the chair and the time for one revolution.',
    r'$r=1.5+3.5\sin30^\circ=%s$ m \quad 1A\\$v=\sqrt{rg\tan30^\circ}=%s$ %s \quad 1A\\時間 $=\dfrac{2\pi r}{v}=%s$ s \quad 1A' % (sf(r, 3), sf(v, 3), MS, sf(Tp, 3)),
    r'$r=1.5+3.5\sin30^\circ=%s$ m \quad 1A\\$v=\sqrt{rg\tan30^\circ}=%s$ %s \quad 1A\\Time $=\dfrac{2\pi r}{v}=%s$ s \quad 1A' % (sf(r, 3), sf(v, 3), MS, sf(Tp, 3))))

# S18 難：繩最大張力 → 最大角度
Tm, m = 5.0, 0.30
c = m * G / Tm
thm = deg(math.acos(c))
Q.append(s(3, 3, 4,
    r'一個質量 0.30 kg 的擺錘以輕繩懸掛，作錐擺運動。繩最多可承受 5.0 N 的張力而不斷。求繩與豎直線所成的最大角度。若繩長 0.60 m，求這時擺錘的角速度。',
    r'A bob of mass 0.30 kg hangs from a light string and moves as a conical pendulum. The string can withstand a tension of at most 5.0 N. Find the maximum angle between the string and the vertical. If the string is 0.60 m long, find the angular velocity of the bob at this angle.',
    r'$T\cos\theta=mg$：$\cos\theta=\dfrac{0.30\times9.81}{5.0}=%s$ \quad 1M\\$\theta=$ %s \quad 1A\\$T=mL\omega^2$：$\omega=\sqrt{\dfrac{5.0}{0.30\times0.60}}=%s$ %s \quad 1A' % (sf(c, 3), dg(thm), sf(math.sqrt(Tm / (m * 0.60)), 3), RS),
    r'$T\cos\theta=mg$: $\cos\theta=\dfrac{0.30\times9.81}{5.0}=%s$ \quad 1M\\$\theta=$ %s \quad 1A\\$T=mL\omega^2$: $\omega=\sqrt{\dfrac{5.0}{0.30\times0.60}}=%s$ %s \quad 1A' % (sf(c, 3), dg(thm), sf(math.sqrt(Tm / (m * 0.60)), 3), RS)))

# S19 難：傾斜彎道的正向反作用力及設計速率
m, th, r = 1300, 22, 75
R = m * G / math.cos(rad(th))
v = math.sqrt(r * G * math.tan(rad(th)))
Q.append(s(3, 3, 4,
    r'一輛質量 1300 kg 的汽車在一條光滑的傾斜彎道上轉彎，路面與水平成 $22^\circ$，彎道半徑為 75 m。汽車沒有沿斜面滑動。求路面對汽車的正向反作用力及汽車的速率。',
    r'A car of mass 1300 kg rounds a smooth banked curve. The road makes $22^\circ$ with the horizontal and the radius is 75 m. The car does not slide along the slope. Find the normal reaction on the car by the road and the speed of the car.',
    r'$R\cos22^\circ=mg$，$R=\dfrac{1300\times9.81}{\cos22^\circ}=%s$ N \quad 1A\\$R\sin22^\circ=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{75\times9.81\times\tan22^\circ}=%s$ %s \quad 1A' % (sci(R, 3), sf(v, 3), MS),
    r'$R\cos22^\circ=mg$, $R=\dfrac{1300\times9.81}{\cos22^\circ}=%s$ N \quad 1A\\$R\sin22^\circ=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{75\times9.81\times\tan22^\circ}=%s$ %s \quad 1A' % (sci(R, 3), sf(v, 3), MS)))

# S20 難：小孔，半徑改變後的周期
m, M, r = 0.050, 0.20, 0.25
w = math.sqrt(M * G / (m * r))
Tp = 2 * PI / w
Q.append(s(3, 3, 4,
    r'一個質量 0.050 kg 的小圓盤在光滑水平桌面上，以輕繩穿過桌面中央的小孔連接一個質量 0.20 kg 的靜止重物。小圓盤繞小孔作半徑 0.25 m 的勻速圓周運動。求小圓盤轉一圈所需的時間。若半徑變為 4 倍而重物仍靜止，周期變為多少？',
    r'A puck of mass 0.050 kg on a smooth horizontal table is connected by a light string through a small hole at the centre to a hanging mass of 0.20 kg at rest. The puck moves at constant speed in a circle of radius 0.25 m about the hole. Find the time for one revolution. If the radius becomes 4 times as large with the hanging mass still at rest, what does the period become?',
    r'$Mg=mr\omega^2$，$\omega=\sqrt{\dfrac{0.20\times9.81}{0.050\times0.25}}=%s$ %s \quad 1M\\$T=\dfrac{2\pi}{\omega}=%s$ s \quad 1A\\$T\propto\sqrt{r}$，周期變為 2 倍：$%s$ s \quad 1A' % (sf(w, 3), RS, sf(Tp, 3), sf(2 * Tp, 3)),
    r'$Mg=mr\omega^2$, $\omega=\sqrt{\dfrac{0.20\times9.81}{0.050\times0.25}}=%s$ %s \quad 1M\\$T=\dfrac{2\pi}{\omega}=%s$ s \quad 1A\\$T\propto\sqrt{r}$, so the period doubles: $%s$ s \quad 1A' % (sf(w, 3), RS, sf(Tp, 3), sf(2 * Tp, 3))))


# ======================================================================
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en', 'why_zh', 'why_en', 'ans_zh', 'ans_en'):
            assert '上題' not in q.get(k, '') and 'previous question' not in q.get(k, '')
    cnt = Counter(q['kind'] for q in Q)
    assert cnt == Counter({'MC': 50, 'SQ': 30, 'S': 20}), cnt
    dif = Counter(q['diff'] for q in Q)
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert 25 <= dif[1] <= 35 and 45 <= dif[2] <= 55 and 15 <= dif[3] <= 25, dif
    assert all(11 <= ans[k] <= 14 for k in 'ABCD'), ans
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh') or any(p.get('fig_zh') for p in q.get('parts', [])))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig_zh') or any(p.get('fig_zh') for p in q['parts'])))
    assert sqf >= 15, sqf
    return dict(sorted(dif.items())), dict(sorted(ans.items())), figs, sqf


_R = _selfcheck()
if __name__ == '__main__':
    print(len(Q), _R)
