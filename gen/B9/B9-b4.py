# B9 新題（批次 B9-b4）：垂直圓周運動（頂點及底點列式：過山車、水桶、拱橋……）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math

TOPICS = {'vert': {'zh': '垂直圓周運動', 'en': 'Vertical circular motion'}}
T = 'vert'
G = 9.81
GZ = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r'(Take $g=9.81$ m s$^{-2}$.)'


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


def F(x, n=3):
    """數值（含 $）：>= 10^4 用科學記數。"""
    if abs(x) >= 1e4:
        e = math.floor(math.log10(abs(x)))
        m = sf(x / 10 ** e, n)
        if float(m) >= 10:
            e += 1
            m = sf(x / 10 ** e, n)
        return r'$%s\times10^{%d}$' % (m, e)
    return '$%s$' % sf(x, n)


def V(x, n=3):
    """F() 但不含 $（放在算式內）。"""
    return F(x, n).strip('$')


MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'
RS = r'rad s$^{-1}$'
KMH = r'km h$^{-1}$'


def tr(L, x):
    return (x[0] if L == 'zh' else x[1]) if isinstance(x, tuple) else x


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.4mm]}'


def arcarrow(cx, cy, R, a1, a2, opt='thick'):
    """圓弧，箭咀在弧中間。"""
    am = (a1 + a2) / 2
    return (r'\draw[%s,%s] (%.3f,%.3f) arc[start angle=%.1f,end angle=%.1f,radius=%.3f];' %
            (opt, AR, cx + R * math.cos(math.radians(a1)), cy + R * math.sin(math.radians(a1)), a1, am, R) +
            r'\draw[%s] (%.3f,%.3f) arc[start angle=%.1f,end angle=%.1f,radius=%.3f];' %
            (opt, cx + R * math.cos(math.radians(am)), cy + R * math.sin(math.radians(am)), am, a2, R))


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, AR, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimv(x, y1, y2, lab, side='right'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x, y1, x, y2, side, lab))


def pivot(x, y, w=0.7):
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x - w / 2, y, x + w / 2, y)
    for i in range(6):
        xx = x - w / 2 + 0.05 + i * (w - 0.1) / 5
        s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (xx, y, xx + 0.12, y + 0.12)
    return s


def car(x, y, w=1.0, h=0.38, rot=0):
    """汽車（側視）：(x, y) 為車底中點（車輪著地點）。"""
    s = r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.1f]' % (x, y, rot)
    s += r'\draw[thick,fill=white] (%.3f,0.12) rectangle (%.3f,%.3f);' % (-w / 2, w / 2, 0.12 + h)
    s += r'\draw[thick,fill=white] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (
        -w * 0.28, 0.12 + h, -w * 0.18, 0.12 + h + 0.24, w * 0.2, 0.12 + h + 0.24, w * 0.3, 0.12 + h)
    s += r'\draw[thick,fill=white] (%.3f,0.12) circle (0.12) (%.3f,0.12) circle (0.12);' % (-w * 0.3, w * 0.3)
    return s + r'\end{scope}'


def f_string(L, at='top', rlab=None, m=None, direction=True, R=1.5):
    """小球繫於輕繩，在豎直平面上作圓周運動。"""
    zh = L == 'zh'
    b = PIC + r'\draw[dashed,gray] (0,0) circle (%.2f);' % R
    b += r'\fill (0,0) circle (1.8pt); \node[left,inner sep=3pt] at (0,0) {O};'
    ys = {'top': R, 'bottom': -R}
    for k in (at if isinstance(at, (list, tuple)) else [at]):
        y = ys[k]
        b += r'\draw[thick] (0,0) -- (0,%.3f);' % (y - (0.15 if y > 0 else -0.15))
        b += r'\fill[gray!50] (0,%.3f) circle (0.15); \draw (0,%.3f) circle (0.15);' % (y, y)
    k0 = at[0] if isinstance(at, (list, tuple)) else at
    if rlab:
        b += r'\node[right,inner sep=3pt] at (0,%.3f) {%s};' % (ys[k0] / 2, rlab)
    if direction:
        b += arcarrow(0, 0, R + 0.3, 140, 100)
    b += r'\node[right,inner sep=2pt] at (0.18,%.3f) {%s};' % (ys[k0] + (0.12 if k0 == 'top' else -0.12), m or '')
    b += r'\draw (%.3f,-%.3f) rectangle (%.3f,%.3f);' % (-R - 0.6, R + 0.5, R + 0.9, R + 0.5) if False else ''
    return b + END


def f_bucket(L, rlab=None, at='top', R=1.5):
    zh = L == 'zh'
    b = PIC + r'\draw[dashed,gray] (0,0) circle (%.2f);' % R
    b += r'\fill (0,0) circle (1.8pt); \node[left,inner sep=3pt] at (0,0) {O};'
    s = 1 if at == 'top' else -1
    yo, yb = s * (R - 0.15), s * (R + 0.3)   # 桶口、桶底
    b += r'\draw[thick] (0,0) -- (0,%.3f);' % (s * (R - 0.45))
    b += r'\draw[thick] (-0.33,%.3f) .. controls (-0.2,%.3f) and (0.2,%.3f) .. (0.33,%.3f);' % (yo, s * (R - 0.5), s * (R - 0.5), yo)
    b += r'\fill[gray!35] (-0.25,%.3f) -- (0.25,%.3f) -- (0.29,%.3f) -- (-0.29,%.3f) -- cycle;' % (yb, yb, s * (R + 0.05), s * (R + 0.05))
    b += r'\draw[thick] (-0.33,%.3f) -- (-0.25,%.3f) -- (0.25,%.3f) -- (0.33,%.3f);' % (yo, yb, yb, yo)
    b += r'\node[right,inner sep=3pt] at (0.4,%.3f) {%s};' % (s * (R + 0.08), '水桶' if zh else 'bucket')
    if rlab:
        b += r'\node[right,inner sep=3pt] at (0,%.3f) {%s};' % (s * R / 2.6, rlab)
    b += arcarrow(0, 0, R + 0.55, 150, 115)
    return b + END


def f_hump(L, rlab='$r$', kind='hump', lab=None):
    """拱橋（kind='hump'）或凹陷路面（kind='dip'）上的汽車；O 為圓心。"""
    zh = L == 'zh'
    R = 3.0
    b = PIC
    if kind == 'hump':
        b += r'\draw[very thick] (%.3f,%.3f) arc[start angle=125,end angle=55,radius=%.2f];' % (R * math.cos(math.radians(125)), R * math.sin(math.radians(125)), R)
        b += r'\draw[very thick] (%.3f,%.3f) -- ++(-1.0,0) (%.3f,%.3f) -- ++(1.0,0);' % (R * math.cos(math.radians(125)), R * math.sin(math.radians(125)), R * math.cos(math.radians(55)), R * math.sin(math.radians(55)))
        b += car(0, R)
        b += r'\draw[dashed] (0,0) -- (0,%.3f);' % R
        b += r'\fill (0,0) circle (1.8pt); \node[below,inner sep=3pt] at (0,0) {O};'
        b += r'\node[right,inner sep=3pt] at (0,%.3f) {%s};' % (R * 0.45, rlab)
        b += ray(-1.1, R + 0.85, 1.1, R + 0.85)
        if lab:
            b += r'\fill (0,%.3f) circle (1.8pt); \node[below right,inner sep=2pt] at (0.02,%.3f) {%s};' % (R, R, lab)
        b += r'\node[below,inner sep=3pt] at (%.3f,%.3f) {%s};' % (R * math.cos(math.radians(125)) - 0.5, R * math.sin(math.radians(125)), '拱橋' if zh else 'bridge')
    else:
        b += r'\draw[very thick] (%.3f,%.3f) arc[start angle=235,end angle=305,radius=%.2f];' % (R * math.cos(math.radians(235)), R + R * math.sin(math.radians(235)), R)
        b += r'\draw[very thick] (%.3f,%.3f) -- ++(-1.0,0) (%.3f,%.3f) -- ++(1.0,0);' % (R * math.cos(math.radians(235)), R + R * math.sin(math.radians(235)), R * math.cos(math.radians(305)), R + R * math.sin(math.radians(305)))
        b += car(0, 0)
        b += r'\draw[dashed] (0,%.3f) -- (0,0.9);' % R
        b += r'\fill (0,%.3f) circle (1.8pt); \node[above,inner sep=3pt] at (0,%.3f) {O};' % (R, R)
        b += r'\node[right,inner sep=3pt] at (0,%.3f) {%s};' % (R * 0.62, rlab)
        b += ray(-1.1, -0.45, 1.1, -0.45)
        if lab:
            b += r'\node[below,inner sep=2pt] at (0,-0.55) {%s};' % lab
    return b + END


def f_loop(L, rlab='$r$', h=None, hlab=None, start=None, pts=('P', 'Q')):
    """豎直翻圈路軌；P 頂點、Q 底點。h：起點高度（以 r 為單位，畫斜坡）。"""
    zh = L == 'zh'
    R = 1.4
    b = PIC
    b += r'\draw[very thick] (0,%.3f) circle (%.2f);' % (R, R)
    b += r'\draw[dashed] (0,%.3f) -- (%.3f,%.3f);' % (R, R * math.cos(math.radians(30)), R + R * math.sin(math.radians(30)))
    b += r'\node[above left,inner sep=1pt] at (%.3f,%.3f) {%s};' % (0.55 * R * math.cos(math.radians(30)), R + 0.55 * R * math.sin(math.radians(30)), rlab)
    b += r'\fill (0,%.3f) circle (1.6pt); \node[below,inner sep=2pt] at (0,%.3f) {O};' % (R, R)
    b += r'\fill (0,%.3f) circle (2pt); \node[above,inner sep=3pt] at (0,%.3f) {%s};' % (2 * R, 2 * R, pts[0])
    b += r'\fill (0,0) circle (2pt); \node[below,inner sep=3pt] at (0,0) {%s};' % pts[1]
    if h:
        H = h * R
        x0 = -4.6
        b += r'\draw[very thick] (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,0) .. (-1.4,0) -- (0,0) -- (2.4,0);' % (x0, H, x0 + 1.6, H * 0.2, -2.6)
        b += r'\fill[gray!50] (%.3f,%.3f) circle (0.14); \draw (%.3f,%.3f) circle (0.14);' % (x0 + 0.12, H + 0.13, x0 + 0.12, H + 0.13)
        if start:
            b += r'\node[above,inner sep=4pt] at (%.3f,%.3f) {%s};' % (x0 + 0.12, H + 0.13, start)
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0 - 0.1, H, x0 - 0.7, H)
        b += r'\draw[gray] (-5.4,0) -- (-1.4,0);' if False else r'\draw[gray] (%.3f,0) -- (%.3f,0);' % (x0 - 0.7, x0 + 0.3)
        b += dimv(x0 - 0.5, 0, H, hlab or '$h$', 'left')
    else:
        b += r'\draw[very thick] (-2.6,0) -- (2.6,0);'
        b += ray(-2.5, -0.35, -1.0, -0.35)
    return b + END


def f_ferris(L, rlab='$r$'):
    zh = L == 'zh'
    R = 1.8
    b = PIC
    b += r'\draw[thick] (0,0) -- (-1.3,-2.6) (0,0) -- (1.3,-2.6); \draw[thick] (-1.8,-2.6) -- (1.8,-2.6);'
    b += r'\draw[very thick] (0,0) circle (%.2f);' % R
    for i in range(8):
        a = math.radians(45 * i)
        b += r'\draw (0,0) -- (%.3f,%.3f);' % (R * math.cos(a), R * math.sin(a))
    for i, (lab, an) in enumerate((('P', 90), ('Q', 270))):
        x, y = R * math.cos(math.radians(an)), R * math.sin(math.radians(an))
        b += r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.22, y - 0.42, x + 0.22, y - 0.05)
        b += r'\fill (%.3f,%.3f) circle (1.4pt);' % (x, y)
    b += r'\node[above,inner sep=3pt] at (0,%.3f) {P};' % R
    b += r'\node[left,inner sep=3pt] at (-0.25,%.3f) {Q};' % (-R - 0.25)
    b += r'\fill (0,0) circle (1.8pt); \node[fill=white,inner sep=1pt] at (%.3f,%.3f) {O};' % (0.42 * math.cos(math.radians(157.5)), 0.42 * math.sin(math.radians(157.5)))
    b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (R * math.cos(math.radians(-22.5)), R * math.sin(math.radians(-22.5)), rlab)
    b += r'\draw[dashed] (0,0) -- (%.3f,%.3f);' % (R * math.cos(math.radians(-22.5)), R * math.sin(math.radians(-22.5)))
    b += arcarrow(0, 0, R + 0.4, 60, 20)
    return b + END


def f_dive(L, rlab='$r$'):
    """飛機在豎直圓弧的最低點拉起。"""
    zh = L == 'zh'
    R = 2.6
    b = PIC
    b += r'\draw[thick,dashed] (%.3f,%.3f) arc[start angle=205,end angle=335,radius=%.2f];' % (R * math.cos(math.radians(205)), R + R * math.sin(math.radians(205)), R)
    b += arcarrow(0, R, R, 215, 250, 'thick,dashed')
    b += r'\fill (0,%.3f) circle (1.8pt); \node[above,inner sep=3pt] at (0,%.3f) {O};' % (R, R)
    b += r'\draw[dashed] (0,%.3f) -- (0,0.15);' % R
    b += r'\node[right,inner sep=3pt] at (0,%.3f) {%s};' % (R * 0.55, rlab)
    # 飛機（側視，機頭向右）
    b += r'\draw[thick,fill=white] (-0.55,0.1) -- (-0.75,0.45) -- (-0.6,0.45) -- (-0.3,0.12) -- cycle;'
    b += r'\draw[thick,fill=white] (-0.8,0.12) -- (0.55,0.12) .. controls (0.75,0.12) and (0.85,0.02) .. (0.85,0) .. controls (0.85,-0.02) and (0.75,-0.1) .. (0.55,-0.1) -- (-0.7,-0.1) -- cycle;'
    b += r'\draw[thick,fill=white] (0.05,-0.04) -- (-0.25,-0.3) -- (-0.1,-0.3) -- (0.3,-0.04);'
    b += r'\node[below,inner sep=3pt] at (0.6,-0.35) {%s};' % ('最低點' if zh else 'lowest point')
    return b + END


def f_swing(L, ang=50, llab='$L$', hlab='$h$', obj=None, show_ang=True):
    zh = L == 'zh'
    Lr = 2.6
    b = PIC + pivot(0, 0, 1.0)
    a = math.radians(ang)
    x1, y1 = -Lr * math.sin(a), -Lr * math.cos(a)
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (x1, y1)
    b += r'\draw[dashed] (0,0) -- (0,%.3f);' % (-Lr)
    b += r'\draw[dashed,gray] (%.3f,%.3f) arc[start angle=%.1f,end angle=%.1f,radius=%.2f];' % (x1, y1, 270 - ang, 270 + ang * 0.6, Lr)
    b += r'\fill[gray!50] (%.3f,%.3f) circle (0.16); \draw (%.3f,%.3f) circle (0.16);' % (x1, y1, x1, y1)
    b += r'\draw[dashed] (0,%.3f) circle (0.16);' % (-Lr)
    b += r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x1 / 2 - 0.05, y1 / 2, llab)
    if show_ang:
        b += r'\draw (0,-0.6) arc[start angle=270,end angle=%.1f,radius=0.6]; \node at (%.3f,%.3f) {$%d^\circ$};' % (270 - ang, 0.95 * math.cos(math.radians(270 - ang / 2)), 0.95 * math.sin(math.radians(270 - ang / 2)), ang)
    if hlab:
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 - 0.25, y1, x1 - 0.9, y1, -0.25, -Lr - 0.16, x1 - 0.9, -Lr - 0.16)
        b += dimv(x1 - 0.7, -Lr - 0.16, y1, hlab, 'left')
    if obj:
        b += r'\node[right,inner sep=4pt] at (0.16,%.3f) {%s};' % (-Lr, obj)
    return b + END


def f_road(L, labs=('P', 'Q', 'R', 'S')):
    """有駝峰及凹位的路面：P 駝峰頂、Q 凹位底、R 平路、S 斜坡。"""
    pts = [(-4.0, 0.0), (-3.0, 0.0), (-2.2, 0.4), (-1.5, 1.0), (-0.9, 1.2), (-0.3, 1.0), (0.4, 0.35), (1.1, -0.15),
           (1.8, -0.35), (2.5, -0.15), (3.1, 0.25), (3.8, 0.5), (4.4, 0.5)]
    b = PIC + r'\draw[very thick] plot[smooth,tension=0.6] coordinates {%s};' % ' '.join('(%.2f,%.2f)' % p for p in pts)
    mk = [(-3.4, 0.0, labs[2], 'below'), (-0.9, 1.2, labs[0], 'above'), (1.8, -0.35, labs[1], 'below'), (0.4, 0.35, labs[3], 'above right')]
    for x, y, t, anc in mk:
        if not t:
            continue
        b += r'\fill (%.2f,%.2f) circle (2pt); \node[%s,inner sep=3pt] at (%.2f,%.2f) {%s};' % (x, y, anc, x, y, t)
    b += ray(-3.9, 0.45, -2.9, 0.45)
    return b + END


def f_coaster(L):
    """過山車：A 起點（山頂）、B 谷底、C 駝峰頂。"""
    zh = L == 'zh'
    b = PIC
    b += r'\draw[very thick] (-4.2,3.0) .. controls (-3.2,3.0) and (-2.4,0.2) .. (-1.4,0.2) .. controls (-0.4,0.2) and (0.4,1.8) .. (1.3,1.8) .. controls (2.2,1.8) and (2.8,0.6) .. (3.8,0.6);'
    b += r'\draw[gray] (-4.6,-0.2) -- (4.2,-0.2);'
    b += r'\fill (-4.2,3.0) circle (2pt); \node[above,inner sep=3pt] at (-4.2,3.0) {A};'
    b += r'\fill (-1.4,0.2) circle (2pt); \node[below,inner sep=3pt] at (-1.4,0.2) {B};'
    b += r'\fill (1.3,1.8) circle (2pt); \node[above,inner sep=3pt] at (1.3,1.8) {C};'
    b += r'\node[font=\footnotesize] at (0,-0.55) {%s};' % ('地面' if zh else 'ground')
    return b + END


def f_rodball(L, R=1.4, lab=None):
    """輕桿一端繫小球，繞 O 在豎直平面上轉動；小球在最高點。"""
    b = PIC + r'\draw[dashed,gray] (0,0) circle (%.2f);' % R
    b += r'\draw[line width=2.2pt,gray!70] (0,0) -- (0,%.3f);' % (R - 0.16)
    b += r'\fill (0,0) circle (2pt); \node[left,inner sep=3pt] at (-0.05,0) {O};'
    b += r'\fill[gray!50] (0,%.3f) circle (0.16); \draw (0,%.3f) circle (0.16);' % (R, R)
    if lab:
        b += r'\node[right,inner sep=4pt] at (0.16,%.3f) {%s};' % (R, lab)
    b += arcarrow(0, 0, R + 0.35, 140, 100)
    return b + END


# 受力圖選項
def _fbd_panel(x0, arrows, obj='ball'):
    """arrows：[(x, dy, 標籤, 標籤方位)]，箭由 (x, 0) 畫到 (x, dy)。"""
    b = r'\begin{scope}[shift={(%.2f,0)}]' % x0
    if obj == 'ball':
        b += r'\draw[gray] (0,-0.4) -- (0,-1.9); \fill[gray] (0,-1.9) circle (1.5pt);'
        b += r'\fill[gray!25] (0,0) circle (0.4); \draw (0,0) circle (0.4);'
    else:
        b += r'\draw[thick,fill=gray!15] (-0.45,-0.2) rectangle (0.45,0.2);'
    for x, dy, lab, pos in arrows:
        b += r'\draw[very thick,-{Stealth[length=2mm]}] (%.2f,0) -- (%.2f,%.2f) node[%s,inner sep=1.5pt,font=\footnotesize] {%s};' % (
            x, x, dy, pos, lab)
    return b + r'\end{scope}'


def fbd_fig(L, panels, obj='ball', gap=3.3):
    b = PIC
    for k, arr in enumerate(panels):
        b += _fbd_panel(k * gap, arr, obj)
        b += r'\node[font=\bfseries] at (%.2f,-2.4) {%s};' % (k * gap, 'ABCD'[k])
    return b + END


# ---------------- 題目 helper ----------------
Q = []
CHK = []


def mcn(diff, zh, en, val, wrongs, unit, why_zh, why_en, n=3, letter=None, **kw):
    """數值選項（由小至大排列）。unit 可為 (zh, en)。"""
    vals = [val] + list(wrongs)
    strs = [F(v, n) for v in vals]
    order = sorted(range(4), key=lambda i: vals[i])
    uz, ue = (unit if isinstance(unit, tuple) else (unit, unit))
    oz = ['%s %s' % (strs[i], uz) if uz else strs[i] for i in order]
    oe = ['%s %s' % (strs[i], ue) if ue else strs[i] for i in order]
    ans = 'ABCD'[order.index(0)]
    assert len(set(strs)) == 4, (zh[:30], strs)
    if letter:
        assert ans == letter, (zh[:30], ans, letter)
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': ans,
         'why_zh': why_zh, 'why_en': why_en}
    if oz == oe:
        d['opts'] = oz
    else:
        d['opts_zh'], d['opts_en'] = oz, oe
    d['_chk'] = '%s %s' % (strs[0], uz) if uz else strs[0]
    d.update(kw)
    Q.append(d)
    return d


def mct(diff, zh, en, opts, letter, why_zh, why_en, **kw):
    """文字選項：opts 為 [(zh, en), ...]（第 0 個為正確答案），按 letter 放入。"""
    pos = 'ABCD'.index(letter)
    o = list(opts[1:])
    o.insert(pos, opts[0])
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'opts_zh': [tr('zh', x) for x in o], 'opts_en': [tr('en', x) for x in o],
         'why_zh': why_zh, 'why_en': why_en, '_chk': tr('zh', opts[0])}
    d.update(kw)
    Q.append(d)
    return d


O3Z = {'1': '只有 (1)', '2': '只有 (2)', '3': '只有 (3)', '12': '只有 (1) 和 (2)', '13': '只有 (1) 和 (3)',
       '23': '只有 (2) 和 (3)', '123': '(1)、(2) 和 (3)'}
O3E = {'1': '(1) only', '2': '(2) only', '3': '(3) only', '12': '(1) and (2) only', '13': '(1) and (3) only',
       '23': '(2) and (3) only', '123': '(1), (2) and (3)'}


def mcs(diff, zh, en, keys, correct, why_zh, why_en, **kw):
    """判斷題：keys 為四個組合（依 A–D 次序），correct 為正確組合。"""
    letter = 'ABCD'[keys.index(correct)]
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'opts_zh': [O3Z[k] for k in keys], 'opts_en': [O3E[k] for k in keys],
         'why_zh': why_zh, 'why_en': why_en, '_chk': O3Z[correct]}
    d.update(kw)
    Q.append(d)
    return d


def mcg(diff, zh, en, letter, figz, fige, why_zh, why_en, **kw):
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'opts': list('ABCD'),
         'optfig': True, 'fig_zh': figz, 'fig_en': fige, 'why_zh': why_zh, 'why_en': why_en, '_chk': letter}
    d.update(kw)
    Q.append(d)
    return d


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def SQ(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def S(diff, marks, lines, zh, en, az, ae):
    Q.append({'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
              'ans_zh': az, 'ans_en': ae})


def ms(*rows):
    return r'\\ '.join(rows)


# =====================================================================
#                              MC（50 題）
# =====================================================================

# MC1 過山車翻圈最高點最低速率
r = 12.0
v = math.sqrt(G * r)
mcn(1, r'過山車路軌上有一個半徑 12 m 的豎直圓環。車廂在圓環內側行駛，要經過圓環最高點而不脫離路軌，車廂在最高點的最低速率是多少？' + GZ,
    r'A roller-coaster track has a vertical loop of radius 12 m. The car runs on the inside of the loop. What is the minimum speed of the car at the top of the loop so that it does not leave the track? ' + GE,
    v, [math.sqrt(2 * G * r), 2 * math.sqrt(G * r), G * r], MS,
    r'最低速率時路軌的力為零，只靠重量提供向心力：$mg=\dfrac{mv^2}{r}$，$v=\sqrt{gr}=\sqrt{9.81\times12}=%s$ m s$^{-1}$。%s 是 $\sqrt{2gr}$，%s 是 $\sqrt{4gr}$，%s 是忘記開方。' % (sf(v), sf(math.sqrt(2 * G * r)), sf(2 * v), sf(G * r)),
    r'At the minimum speed the track exerts no force; the weight alone provides the centripetal force: $mg=\dfrac{mv^2}{r}$, $v=\sqrt{gr}=\sqrt{9.81\times12}=%s$ m s$^{-1}$. %s is $\sqrt{2gr}$, %s is $\sqrt{4gr}$ and %s comes from forgetting the square root.' % (sf(v), sf(math.sqrt(2 * G * r)), sf(2 * v), sf(G * r)))

# MC2 水桶最高點：桶底對水的力
m, v, r = 0.80, 3.5, 0.75
N = m * v ** 2 / r - m * G
mcn(1, r'一名學生在豎直平面上揮動一桶水，水作半徑 0.75 m 的圓周運動。桶中水的質量為 0.80 kg。水桶經過最高點時的速率為 3.5 m s$^{-1}$。此時桶底對水的力的量值是多少？' + GZ,
    r'A student swings a bucket of water in a vertical circle. The water moves in a circle of radius 0.75 m. The mass of the water is 0.80 kg. The speed of the bucket at the highest point is 3.5 m s$^{-1}$. What is the magnitude of the force exerted by the base of the bucket on the water at this moment? ' + GE,
    N, [m * v / r, m * v ** 2 / r, m * v ** 2 / r + m * G], 'N',
    r'最高點：$N+mg=\dfrac{mv^2}{r}$，$N=\dfrac{0.80\times3.5^2}{0.75}-0.80\times9.81=%s-%s=%s$ N。%s N 是把 $v$ 當作 $v^2$；%s N 是漏了重量；%s N 是把重量方向弄錯（底點的式子）。' % (sf(m * v ** 2 / r), sf(m * G), sf(N), sf(m * v / r), sf(m * v ** 2 / r), sf(m * v ** 2 / r + m * G)),
    r'At the top: $N+mg=\dfrac{mv^2}{r}$, $N=\dfrac{0.80\times3.5^2}{0.75}-0.80\times9.81=%s-%s=%s$ N. %s N uses $v$ instead of $v^2$; %s N ignores the weight; %s N takes the weight in the wrong direction (the equation for the bottom).' % (sf(m * v ** 2 / r), sf(m * G), sf(N), sf(m * v / r), sf(m * v ** 2 / r), sf(m * v ** 2 / r + m * G)),
    **figs(f_bucket, '0.75 m'))

# MC3 拱橋頂部的正向反作用力
m, v, r = 1100, 12.0, 35.0
N = m * G - m * v ** 2 / r
mcn(1, r'一輛質量為 1100 kg 的汽車以 12 m s$^{-1}$ 駛過一條拱橋的頂部，拱橋頂部可視為半徑 35 m 的圓弧。橋面對汽車的正向反作用力是多少？' + GZ,
    r'A car of mass 1100 kg passes over the top of a hump-backed bridge at 12 m s$^{-1}$. The top of the bridge can be regarded as a circular arc of radius 35 m. What is the normal reaction from the bridge on the car? ' + GE,
    N, [m * v ** 2 / r, m * G, m * G + m * v ** 2 / r], 'N',
    r'頂點：$mg-N=\dfrac{mv^2}{r}$，$N=1100\times9.81-\dfrac{1100\times12^2}{35}=%s-%s=%s$ N。%s N 只是所需的向心力；%s N 是汽車的重量（以為向心力不影響 $N$）；%s N 是用了底點的式子。' % (sf(m * G), sf(m * v ** 2 / r), sf(N), sf(m * v ** 2 / r), sf(m * G), F(m * G + m * v ** 2 / r)),
    r'At the top: $mg-N=\dfrac{mv^2}{r}$, $N=1100\times9.81-\dfrac{1100\times12^2}{35}=%s-%s=%s$ N. %s N is only the centripetal force needed; %s N is the weight of the car; %s N uses the equation for a lowest point.' % (sf(m * G), sf(m * v ** 2 / r), sf(N), sf(m * v ** 2 / r), sf(m * G), F(m * G + m * v ** 2 / r)),
    **figs(f_hump, '35 m'))

# MC4 頂點向心力來源（概念）
mct(1, r'過山車車廂在一個豎直圓環的內側行駛，經過圓環的最高點，此時車廂頭向下。車廂在最高點所需的向心力由甚麼提供？',
    r'A roller-coaster car runs on the inside of a vertical loop and passes the top of the loop upside down. What provides the centripetal force on the car at the top?',
    [('車廂的重量與路軌對車廂的正向反作用力的合力', 'the resultant of the weight of the car and the normal reaction from the track'),
     ('只有車廂的重量', 'the weight of the car only'),
     ('只有路軌對車廂的正向反作用力', 'the normal reaction from the track only'),
     ('一個向上的離心力', 'an upward centrifugal force')], 'C',
    r'最高點時重量與路軌的正向反作用力都指向下（指向圓心），兩者的合力提供向心力：$mg+N=\dfrac{mv^2}{r}$。只有在最低速率時 $N=0$，才只由重量提供。向心力不是另一種力，也沒有「離心力」作用於車廂。',
    r'At the top both the weight and the normal reaction act downwards (towards the centre); their resultant provides the centripetal force: $mg+N=\dfrac{mv^2}{r}$. Only at the minimum speed is $N=0$ and the weight alone provides it. Centripetal force is not an extra force, and no "centrifugal force" acts on the car.')

# MC5 繩張力最大的位置
mct(1, r'一個小球繫於輕繩的一端，在豎直平面上作圓周運動。小球在哪一個位置時繩的張力最大？',
    r'A small ball tied to one end of a light string moves in a vertical circle. At which position is the tension in the string the greatest?',
    [('最低點', 'the lowest point'), ('最高點', 'the highest point'), ('與圓心同一水平的位置', 'level with the centre'),
     ('各位置的張力都相同', 'the tension is the same at all positions')], 'D',
    r'最低點：$T-mg=\dfrac{mv^2}{r}$，$T=mg+\dfrac{mv^2}{r}$，張力要同時抵消重量及提供向心力，而且小球在最低點速率最大，所以張力最大。最高點 $T=\dfrac{mv^2}{r}-mg$，最小。',
    r'At the lowest point $T-mg=\dfrac{mv^2}{r}$, so $T=mg+\dfrac{mv^2}{r}$: the tension must balance the weight and provide the centripetal force, and the speed is greatest there, so the tension is the greatest. At the top $T=\dfrac{mv^2}{r}-mg$, the least.')

# MC6 小球在底點的張力
m, r, v = 0.25, 0.50, 4.0
Tn = m * G + m * v ** 2 / r
mcn(1, r'一個質量為 0.25 kg 的小球繫於一條長 0.50 m 的輕繩，在豎直平面上作圓周運動。小球經過最低點時的速率為 4.0 m s$^{-1}$。此時繩的張力是多少？' + GZ,
    r'A small ball of mass 0.25 kg is tied to a light string of length 0.50 m and moves in a vertical circle. When the ball passes the lowest point, its speed is 4.0 m s$^{-1}$. What is the tension in the string at this moment? ' + GE,
    Tn, [m * G, m * v ** 2 / r - m * G, m * v ** 2 / r], 'N',
    r'最低點：$T-mg=\dfrac{mv^2}{r}$，$T=0.25\times9.81+\dfrac{0.25\times4.0^2}{0.50}=%s+%s=%s$ N。%s N 只是重量；%s N 是用了最高點的式子；%s N 漏了重量。' % (sf(m * G), sf(m * v ** 2 / r), sf(Tn), sf(m * G), sf(m * v ** 2 / r - m * G), sf(m * v ** 2 / r)),
    r'At the lowest point $T-mg=\dfrac{mv^2}{r}$, $T=0.25\times9.81+\dfrac{0.25\times4.0^2}{0.50}=%s+%s=%s$ N. %s N is only the weight; %s N uses the equation for the top; %s N ignores the weight.' % (sf(m * G), sf(m * v ** 2 / r), sf(Tn), sf(m * G), sf(m * v ** 2 / r - m * G), sf(m * v ** 2 / r)),
    **figs(f_string, 'bottom', '0.50 m'))

# MC7 凹陷路面底部 N 與重量
mct(1, r'一輛電單車以勻速率駛過路面一個凹位的最低點，路面在該處可視為一段圓弧。設電單車（連車手）的重量為 $W$，路面對電單車的正向反作用力為 $N$。在最低點時，以下哪一項正確？',
    r'A motorcycle passes the lowest point of a dip in the road at a constant speed. The road there can be regarded as a circular arc. Let $W$ be the weight of the motorcycle (with rider) and $N$ the normal reaction from the road. Which of the following is correct at the lowest point?',
    [('$N>W$，合力向上', '$N>W$ and the net force is upwards'), ('$N=W$，合力為零', '$N=W$ and the net force is zero'),
     ('$N<W$，合力向下', '$N<W$ and the net force is downwards'), ('$N>W$，合力向下', '$N>W$ and the net force is downwards')], 'A',
    r'最低點的圓心在上方，合力（向心力）必須向上：$N-W=\dfrac{mv^2}{r}>0$，所以 $N>W$。電單車有向心加速度，合力不會是零。',
    r'At the lowest point the centre is above, so the net (centripetal) force must be upwards: $N-W=\dfrac{mv^2}{r}>0$, so $N>W$. The motorcycle has a centripetal acceleration, so the net force is not zero.',
    **figs(f_hump, '$r$', 'dip'))

# MC8 頂點加速度方向
mct(1, r'一個小球繫於輕繩，在豎直平面上作圓周運動。小球經過最高點時，它的加速度的方向是怎樣？',
    r'A small ball tied to a light string moves in a vertical circle. What is the direction of its acceleration when it passes the highest point?',
    [('豎直向下', 'vertically downwards'), ('豎直向上', 'vertically upwards'), ('水平，沿小球的運動方向', 'horizontal, along the direction of motion'),
     ('加速度為零', 'the acceleration is zero')], 'D',
    r'在最高點，重量和張力都豎直向下，合力指向圓心（向下），所以加速度豎直向下。這時兩個力都沒有水平分量，切向加速度為零。小球的速度在改變方向，加速度不會是零。',
    r'At the top the weight and the tension both act vertically downwards, so the net force points to the centre (downwards) and the acceleration is vertically downwards. Neither force has a horizontal component, so there is no tangential acceleration. The velocity keeps changing direction, so the acceleration is not zero.')

# MC9 摩天輪頂點
m, r, Tp = 55, 20.0, 80.0
w = 2 * math.pi / Tp
Fc = m * w ** 2 * r
N = m * G - Fc
mcn(2, r'一個半徑為 20 m 的摩天輪以勻速率轉動，每 80 s 轉一圈。一名質量為 55 kg 的乘客坐在車廂內。乘客經過最高點時，座位對乘客的正向反作用力是多少？' + GZ,
    r'A Ferris wheel of radius 20 m rotates at a constant speed, making one revolution every 80 s. A passenger of mass 55 kg sits in a car. What is the normal reaction from the seat on the passenger when the passenger passes the highest point? ' + GE,
    N, [Fc, m * G, m * G + Fc], 'N',
    r'$\omega=\dfrac{2\pi}{80}=%s$ rad s$^{-1}$，所需向心力 $mr\omega^2=55\times20\times%s^2=%s$ N。最高點：$mg-N=mr\omega^2$，$N=%s-%s=%s$ N。%s N 只是向心力；%s N 是重量；%s N 是最低點的值。' % (sf(w), sf(w), sf(Fc), sf(m * G), sf(Fc), sf(N), sf(Fc), sf(m * G), sf(m * G + Fc)),
    r'$\omega=\dfrac{2\pi}{80}=%s$ rad s$^{-1}$; centripetal force needed $mr\omega^2=55\times20\times%s^2=%s$ N. At the top: $mg-N=mr\omega^2$, $N=%s-%s=%s$ N. %s N is only the centripetal force; %s N is the weight; %s N is the value at the lowest point.' % (sf(w), sf(w), sf(Fc), sf(m * G), sf(Fc), sf(N), sf(Fc), sf(m * G), sf(m * G + Fc)))

# MC10 最低速率時頂點張力
mct(1, r'一個質量為 $m$ 的小球繫於輕繩，在豎直平面上作圓周運動。小球以可能的最低速率經過最高點而繩剛好仍然拉緊。此時繩的張力是多少？',
    r'A small ball of mass $m$ tied to a light string moves in a vertical circle. The ball passes the highest point at the minimum possible speed with the string just remaining taut. What is the tension in the string at this moment?',
    [('$0$', '$0$'), ('$\\dfrac{mg}{2}$', '$\\dfrac{mg}{2}$'), ('$mg$', '$mg$'), ('$2mg$', '$2mg$')], 'A',
    r'最低速率時，重量剛好足以提供所需的向心力：$mg=\dfrac{mv^2}{r}$，繩只是剛好拉緊，張力為零。若張力等於 $mg$，向心力便是 $2mg$，速率並非最低。',
    r'At the minimum speed the weight alone just provides the centripetal force: $mg=\dfrac{mv^2}{r}$. The string is just taut and the tension is zero. If the tension were $mg$, the centripetal force would be $2mg$ and the speed would not be the minimum.')

# MC11 拱橋最高安全速率（km/h）
r = 45.0
v = math.sqrt(G * r)
mcn(2, r'一條拱橋頂部可視為半徑 45 m 的圓弧。汽車經過橋頂時若要保持與橋面接觸，它的最高速率是多少？' + GZ,
    r'The top of a hump-backed bridge can be regarded as a circular arc of radius 45 m. What is the maximum speed of a car at the top of the bridge if it is to stay in contact with the road? ' + GE,
    v * 3.6, [v / 3.6, v, math.sqrt(2 * G * r) * 3.6], KMH,
    r'剛好離開橋面時 $N=0$：$mg=\dfrac{mv^2}{r}$，$v=\sqrt{9.81\times45}=%s$ m s$^{-1}$ $=%s\times3.6=%s$ km h$^{-1}$。%s 是沒有換算單位；%s 是除以 3.6；%s 是用了 $\sqrt{2gr}$。' % (sf(v), sf(v), sf(v * 3.6), sf(v), sf(v / 3.6), sf(math.sqrt(2 * G * r) * 3.6)),
    r'The car just leaves the road when $N=0$: $mg=\dfrac{mv^2}{r}$, $v=\sqrt{9.81\times45}=%s$ m s$^{-1}$ $=%s\times3.6=%s$ km h$^{-1}$. %s has not been converted; %s divides by 3.6; %s uses $\sqrt{2gr}$.' % (sf(v), sf(v), sf(v * 3.6), sf(v), sf(v / 3.6), sf(math.sqrt(2 * G * r) * 3.6)))

# MC12 勻速率：底點與頂點張力差
m = 0.40
d = 2 * m * G
mcn(2, r'一個質量為 0.40 kg 的小球繫於輕繩，在豎直平面上以勻速率作圓周運動。繩在最低點的張力比在最高點的張力大多少？' + GZ,
    r'A small ball of mass 0.40 kg tied to a light string moves in a vertical circle at a constant speed. By how much is the tension in the string at the lowest point greater than that at the highest point? ' + GE,
    d, [m * G / 2, m * G, 4 * m * G], 'N',
    r'速率不變，所需向心力 $\dfrac{mv^2}{r}$ 相同。最高點 $T_1=\dfrac{mv^2}{r}-mg$，最低點 $T_2=\dfrac{mv^2}{r}+mg$，所以 $T_2-T_1=2mg=2\times0.40\times9.81=%s$ N，與速率及半徑無關。%s N（$mg$）是只考慮了其中一點的重量。' % (sf(d), sf(m * G)),
    r'The speed is constant, so the centripetal force $\dfrac{mv^2}{r}$ is the same. At the top $T_1=\dfrac{mv^2}{r}-mg$; at the bottom $T_2=\dfrac{mv^2}{r}+mg$, so $T_2-T_1=2mg=2\times0.40\times9.81=%s$ N, independent of the speed and radius. %s N ($mg$) counts the weight at one point only.' % (sf(d), sf(m * G)))

# MC13 水桶最低轉速（rpm）
r = 0.70
w = math.sqrt(G / r)
rpm = w * 60 / (2 * math.pi)
mcn(2, r'一名學生把一桶水在豎直平面上揮動，水的圓周運動半徑為 0.70 m。要使水在最高點不會瀉出，水桶每分鐘最少要轉多少圈？' + GZ,
    r'A student swings a bucket of water in a vertical circle. The radius of the circular motion of the water is 0.70 m. What is the minimum number of revolutions per minute so that the water does not spill at the highest point? ' + GE,
    rpm, [w / (2 * math.pi), w, w * 60], '',
    r'最高點：$mg=mr\omega^2$，$\omega=\sqrt{\dfrac{g}{r}}=\sqrt{\dfrac{9.81}{0.70}}=%s$ rad s$^{-1}$。每分鐘圈數 $=\dfrac{%s\times60}{2\pi}=%s$。%s 是每秒圈數；%s 是沒有換算的 rad s$^{-1}$；%s 是乘了 60 但沒有除以 $2\pi$。' % (sf(w), sf(w), sf(rpm), sf(w / (2 * math.pi)), sf(w), sf(w * 60)),
    r'At the top: $mg=mr\omega^2$, $\omega=\sqrt{\dfrac{g}{r}}=\sqrt{\dfrac{9.81}{0.70}}=%s$ rad s$^{-1}$. Revolutions per minute $=\dfrac{%s\times60}{2\pi}=%s$. %s is revolutions per second; %s is the value in rad s$^{-1}$; %s multiplies by 60 without dividing by $2\pi$.' % (sf(w), sf(w), sf(rpm), sf(w / (2 * math.pi)), sf(w), sf(w * 60)))

# MC14 過山車頂點座位的力
m, r, v = 60, 11.0, 14.0
N = m * v ** 2 / r - m * G
mcn(2, r'一名質量為 60 kg 的乘客坐在過山車車廂內，車廂以 14 m s$^{-1}$ 經過一個半徑 11 m 的豎直圓環的最高點，乘客頭向下。座位對乘客的力的量值是多少？' + GZ,
    r'A passenger of mass 60 kg sits in a roller-coaster car which passes the top of a vertical loop of radius 11 m at 14 m s$^{-1}$, with the passenger upside down. What is the magnitude of the force exerted by the seat on the passenger? ' + GE,
    N, [m * G, m * v ** 2 / r, m * v ** 2 / r + m * G], 'N',
    r'最高點座位的力和重量都向下：$N+mg=\dfrac{mv^2}{r}$，$N=\dfrac{60\times14^2}{11}-60\times9.81=%s-%s=%s$ N。%s N 是重量；%s N 漏了重量；%s N 是把重量當作向上。' % (sf(m * v ** 2 / r), sf(m * G), sf(N), sf(m * G), sf(m * v ** 2 / r), sf(m * v ** 2 / r + m * G)),
    r'At the top the seat force and the weight both act downwards: $N+mg=\dfrac{mv^2}{r}$, $N=\dfrac{60\times14^2}{11}-60\times9.81=%s-%s=%s$ N. %s N is the weight; %s N ignores the weight; %s N takes the weight as upwards.' % (sf(m * v ** 2 / r), sf(m * G), sf(N), sf(m * G), sf(m * v ** 2 / r), sf(m * v ** 2 / r + m * G)),
    **figs(f_loop, '11 m'))

# MC15 飛機俯衝後拉起：座位的力
m, r, v = 75, 600.0, 150.0
N = m * G + m * v ** 2 / r
mcn(2, r'一架飛機俯衝後在豎直平面上沿半徑 600 m 的圓弧拉起。飛機在圓弧最低點的速率為 150 m s$^{-1}$。質量為 75 kg 的機師在最低點時，座位對他的力是多少？' + GZ,
    r'After a dive, an aircraft pulls up along a vertical circular arc of radius 600 m. The speed of the aircraft at the lowest point of the arc is 150 m s$^{-1}$. What is the force exerted by the seat on the pilot of mass 75 kg at the lowest point? ' + GE,
    N, [m * G, m * v ** 2 / r - m * G, m * v ** 2 / r], 'N',
    r'最低點：$N-mg=\dfrac{mv^2}{r}$，$N=75\times9.81+\dfrac{75\times150^2}{600}=%s+%s=%s$ N。%s N 是重量；%s N 是用了最高點的式子；%s N 漏了重量。' % (sf(m * G), sf(m * v ** 2 / r), sf(N), sf(m * G), sf(m * v ** 2 / r - m * G), sf(m * v ** 2 / r)),
    r'At the lowest point $N-mg=\dfrac{mv^2}{r}$, $N=75\times9.81+\dfrac{75\times150^2}{600}=%s+%s=%s$ N. %s N is the weight; %s N uses the equation for the top; %s N ignores the weight.' % (sf(m * G), sf(m * v ** 2 / r), sf(N), sf(m * G), sf(m * v ** 2 / r - m * G), sf(m * v ** 2 / r)),
    **figs(f_dive, '600 m'))

# MC16 拱橋判斷題
mcs(2, r'一輛汽車以勻速率駛過一條拱橋的頂部，並保持與橋面接觸。以下哪些有關汽車在橋頂時的陳述是正確的？\\ (1) 橋面對汽車的正向反作用力小於汽車的重量。\\ (2) 作用於汽車的合力豎直向下。\\ (3) 若汽車以較高的速率駛過橋頂（仍與橋面接觸），橋面對汽車的正向反作用力會較大。',
    r'A car passes over the top of a hump-backed bridge at a constant speed and stays in contact with the road. Which of the following statements about the car at the top of the bridge is/are correct?\\ (1) The normal reaction from the road on the car is smaller than the weight of the car.\\ (2) The net force acting on the car is vertically downwards.\\ (3) If the car passes the top at a higher speed (still in contact with the road), the normal reaction from the road on the car is larger.',
    ['12', '13', '23', '123'], '12',
    r'橋頂：$mg-N=\dfrac{mv^2}{r}$。(1) 對：$N=mg-\dfrac{mv^2}{r}<mg$。(2) 對：合力是向心力，指向下方的圓心。(3) 錯：$v$ 越大，$\dfrac{mv^2}{r}$ 越大，$N$ 越小。',
    r'At the top: $mg-N=\dfrac{mv^2}{r}$. (1) Correct: $N=mg-\dfrac{mv^2}{r}<mg$. (2) Correct: the net force is the centripetal force, pointing down to the centre. (3) Incorrect: a larger $v$ gives a larger $\dfrac{mv^2}{r}$, so $N$ is smaller.')

# MC17 盪繩過河：最高速率
m, Lr, Tmax = 68, 6.0, 1200.0
v = math.sqrt((Tmax - m * G) * Lr / m)
mcn(2, r'一名質量為 68 kg 的男子捉住一條長 6.0 m 的繩盪過一條小河。繩可承受的最大張力為 1200 N。他經過最低點時的速率最大可以是多少而繩不會斷？' + GZ,
    r'A man of mass 68 kg holds a rope of length 6.0 m and swings across a stream. The rope can withstand a maximum tension of 1200 N. What is the maximum speed he can have at the lowest point without breaking the rope? ' + GE,
    v, [math.sqrt(Tmax * Lr / m), math.sqrt((Tmax + m * G) * Lr / m), (Tmax - m * G) * Lr / m], MS,
    r'最低點：$T-mg=\dfrac{mv^2}{r}$，$1200-68\times9.81=\dfrac{68v^2}{6.0}$，$v=%s$ m s$^{-1}$。%s 漏了重量；%s 把重量方向弄錯；%s 是 $v^2$ 的值。' % (sf(v), sf(math.sqrt(Tmax * Lr / m)), sf(math.sqrt((Tmax + m * G) * Lr / m)), sf((Tmax - m * G) * Lr / m)),
    r'At the lowest point $T-mg=\dfrac{mv^2}{r}$: $1200-68\times9.81=\dfrac{68v^2}{6.0}$, $v=%s$ m s$^{-1}$. %s ignores the weight; %s takes the weight in the wrong direction; %s is the value of $v^2$.' % (sf(v), sf(math.sqrt(Tmax * Lr / m)), sf(math.sqrt((Tmax + m * G) * Lr / m)), sf((Tmax - m * G) * Lr / m)))

# MC18 環形路軌頂點的加速度
r, v = 0.40, 2.5
a = v ** 2 / r
mcn(2, r'一件小木塊沿一條半徑 0.40 m 的豎直圓形路軌的內側滑行，經過最高點時的速率為 2.5 m s$^{-1}$。木塊在最高點時的加速度的量值是多少？' + GZ,
    r'A small block slides along the inside of a vertical circular track of radius 0.40 m. Its speed at the highest point is 2.5 m s$^{-1}$. What is the magnitude of the acceleration of the block at the highest point? ' + GE,
    a, [a - G, v / r, a + G], MS2,
    r'在最高點，加速度就是向心加速度 $a=\dfrac{v^2}{r}=\dfrac{2.5^2}{0.40}=%s$ m s$^{-2}$（由重量和正向反作用力的合力提供）。%s 是減去了 $g$；%s 是 $\dfrac{v}{r}$；%s 是加上 $g$。加速度只由速率和半徑決定，不必再加減 $g$。' % (sf(a), sf(a - G), sf(v / r), sf(a + G)),
    r'At the highest point the acceleration is the centripetal acceleration $a=\dfrac{v^2}{r}=\dfrac{2.5^2}{0.40}=%s$ m s$^{-2}$ (provided by the resultant of the weight and the normal reaction). %s subtracts $g$; %s is $\dfrac{v}{r}$; %s adds $g$. The acceleration depends only on the speed and radius; there is no need to add or subtract $g$.' % (sf(a), sf(a - G), sf(v / r), sf(a + G)))

# MC19 托盤上的水杯（判斷題）
mcs(2, r'表演者把一杯放在托盤上的水在豎直平面上快速揮動。托盤經過最高點時，水杯倒轉，但水沒有瀉出，水杯也沒有離開托盤。以下哪些有關水杯經過最高點時的陳述是正確的？\\ (1) 水所需的向心力不小於水的重量。\\ (2) 有一個向上的離心力與水的重量互相抵消。\\ (3) 水杯的加速度不小於 $g$。',
    r'A performer swings a glass of water placed on a tray rapidly in a vertical circle. At the highest point the glass is upside down, but the water does not spill and the glass does not leave the tray. Which of the following statements about the glass passing the highest point is/are correct?\\ (1) The centripetal force required by the water is not less than the weight of the water.\\ (2) An upward centrifugal force cancels the weight of the water.\\ (3) The acceleration of the glass is not less than $g$.',
    ['1', '12', '23', '13'], '13',
    r'(1) 對：最高點 $N+mg=\dfrac{mv^2}{r}$，$N\ge0$，所以 $\dfrac{mv^2}{r}\ge mg$。(2) 錯：沒有離心力；水的重量正是提供向心力的一部分，水並非受力平衡。(3) 對：加速度 $\dfrac{v^2}{r}\ge g$。',
    r'(1) Correct: at the top $N+mg=\dfrac{mv^2}{r}$ with $N\ge0$, so $\dfrac{mv^2}{r}\ge mg$. (2) Incorrect: there is no centrifugal force; the weight of the water is part of the centripetal force and the water is not in equilibrium. (3) Correct: the acceleration $\dfrac{v^2}{r}\ge g$.')

# MC20 勻速率，v^2 = 3gr：底點與頂點張力比
mct(2, r'一個小球繫於一條長 $r$ 的輕繩，在豎直平面上以勻速率 $v$ 作圓周運動，其中 $v^2=3gr$。繩在最低點的張力與在最高點的張力之比是多少？',
    r'A small ball tied to a light string of length $r$ moves in a vertical circle at a constant speed $v$, where $v^2=3gr$. What is the ratio of the tension in the string at the lowest point to that at the highest point?',
    [('$2:1$', '$2:1$'), ('$1:1$', '$1:1$'), ('$3:2$', '$3:2$'), ('$4:3$', '$4:3$')], 'C',
    r'$\dfrac{mv^2}{r}=3mg$。最高點 $T_1=3mg-mg=2mg$；最低點 $T_2=3mg+mg=4mg$，比為 $4:2=2:1$。$4:3$ 是把最低點的張力與向心力相比；$1:1$ 是以為速率不變張力便不變。',
    r'$\dfrac{mv^2}{r}=3mg$. At the top $T_1=3mg-mg=2mg$; at the bottom $T_2=3mg+mg=4mg$, so the ratio is $4:2=2:1$. $4:3$ compares the bottom tension with the centripetal force; $1:1$ assumes the tension is unchanged because the speed is constant.')

# MC21 輕桿 vs 輕繩（判斷題）
mcs(2, r'一個小球分別以 (i) 輕繩和 (ii) 輕桿繫於固定點 O，在豎直平面上繞 O 作半徑 $r$ 的圓周運動。以下哪些陳述是正確的？\\ (1) 用輕繩時，小球在最高點的速率最少為 $\sqrt{gr}$。\\ (2) 用輕桿時，小球可以以小於 $\sqrt{gr}$ 的速率經過最高點，因為輕桿可以向上推小球。\\ (3) 用輕桿時，若小球以 $\sqrt{gr}$ 經過最高點，輕桿對小球的力為零。',
    r'A small ball is attached to a fixed point O by (i) a light string and (ii) a light rod respectively, and moves in a vertical circle of radius $r$ about O. Which of the following statements is/are correct?\\ (1) With the string, the speed of the ball at the highest point must be at least $\sqrt{gr}$.\\ (2) With the rod, the ball can pass the highest point at a speed less than $\sqrt{gr}$, because the rod can push the ball upwards.\\ (3) With the rod, if the ball passes the highest point at $\sqrt{gr}$, the force from the rod on the ball is zero.',
    ['12', '13', '23', '123'], '123',
    r'(1) 對：繩只能拉，最高點 $T=\dfrac{mv^2}{r}-mg\ge0$，$v\ge\sqrt{gr}$。(2) 對：輕桿可以推，最高點 $mg-F=\dfrac{mv^2}{r}$，$v$ 可小於 $\sqrt{gr}$。(3) 對：$v=\sqrt{gr}$ 時重量剛好等於所需向心力，輕桿不用施力。',
    r'(1) Correct: a string can only pull; at the top $T=\dfrac{mv^2}{r}-mg\ge0$, so $v\ge\sqrt{gr}$. (2) Correct: a rod can push; at the top $mg-F=\dfrac{mv^2}{r}$, so $v$ can be less than $\sqrt{gr}$. (3) Correct: at $v=\sqrt{gr}$ the weight exactly equals the centripetal force needed, so the rod exerts no force.',
    **figs(f_rodball))

# MC22 磅秤讀數
m, r, v = 50.0, 20.0, 8.0
rd = (m * G - m * v ** 2 / r) / G
mcn(2, r'一名質量為 50 kg 的乘客坐在一個放在汽車座位上的磅秤上。汽車以 8.0 m s$^{-1}$ 駛過一個駝峰的最高點，駝峰頂部可視為半徑 20 m 的圓弧。此時磅秤的讀數（以 kg 為單位）是多少？' + GZ,
    r'A passenger of mass 50 kg sits on a weighing scale placed on a car seat. The car passes the highest point of a hump at 8.0 m s$^{-1}$. The top of the hump can be regarded as a circular arc of radius 20 m. What is the reading of the scale (in kg) at this moment? ' + GE,
    rd, [m * v ** 2 / (G * r), m, (m * G + m * v ** 2 / r) / G], 'kg',
    r'磅秤讀數 $=\dfrac{N}{g}$。頂點：$N=mg-\dfrac{mv^2}{r}=50\times9.81-\dfrac{50\times8.0^2}{20}=%s$ N，讀數 $=\dfrac{%s}{9.81}=%s$ kg。%s kg 是以為讀數不變；%s kg 是用了最低點的式子；%s kg 是向心力除以 $g$。' % (sf(m * G - m * v ** 2 / r), sf(m * G - m * v ** 2 / r), sf(rd), sf(m), sf((m * G + m * v ** 2 / r) / G), sf(m * v ** 2 / (G * r))),
    r'Scale reading $=\dfrac{N}{g}$. At the top: $N=mg-\dfrac{mv^2}{r}=50\times9.81-\dfrac{50\times8.0^2}{20}=%s$ N, so the reading $=\dfrac{%s}{9.81}=%s$ kg. %s kg assumes the reading is unchanged; %s kg uses the equation for a lowest point; %s kg is the centripetal force divided by $g$.' % (sf(m * G - m * v ** 2 / r), sf(m * G - m * v ** 2 / r), sf(rd), sf(m), sf((m * G + m * v ** 2 / r) / G), sf(m * v ** 2 / (G * r))))

# MC23 摩天輪：乘客在頂點感到失重的周期
r = 25.0
Tp = 2 * math.pi * math.sqrt(r / G)
mcn(2, r'一個半徑為 25 m 的摩天輪以勻速率轉動。若乘客經過最高點時剛好感到「失重」（座位對乘客的力為零），摩天輪轉一圈需時多少？' + GZ,
    r'A Ferris wheel of radius 25 m rotates at a constant speed. If a passenger just feels "weightless" at the highest point (the seat exerts no force on the passenger), how long does the wheel take to make one revolution? ' + GE,
    Tp, [math.sqrt(r / G), math.pi * math.sqrt(r / G), math.sqrt(G * r)], 's',
    r'失重時 $mg=\dfrac{mv^2}{r}$，$v=\sqrt{gr}=%s$ m s$^{-1}$。周期 $=\dfrac{2\pi r}{v}=2\pi\sqrt{\dfrac{r}{g}}=%s$ s。%s s 漏了 $2\pi$；%s s 只用了 $\pi$；%s 其實是速率的數值。' % (sf(math.sqrt(G * r)), sf(Tp), sf(math.sqrt(r / G)), sf(math.pi * math.sqrt(r / G)), sf(math.sqrt(G * r))),
    r'Weightless means $mg=\dfrac{mv^2}{r}$, $v=\sqrt{gr}=%s$ m s$^{-1}$. Period $=\dfrac{2\pi r}{v}=2\pi\sqrt{\dfrac{r}{g}}=%s$ s. %s s omits $2\pi$; %s s uses $\pi$ only; %s is actually the numerical value of the speed.' % (sf(math.sqrt(G * r)), sf(Tp), sf(math.sqrt(r / G)), sf(math.pi * math.sqrt(r / G)), sf(math.sqrt(G * r))))

# MC24 U 形滑道底部
m, r, v = 52, 4.0, 7.0
N = m * (G + v ** 2 / r)
mcn(2, r'一名質量為 52 kg 的滑板手以 7.0 m s$^{-1}$ 經過一條 U 形滑道的最低點，滑道在該處可視為半徑 4.0 m 的圓弧。滑道對滑板手（連滑板，滑板質量可略去）的正向反作用力是多少？' + GZ,
    r'A skateboarder of mass 52 kg passes the lowest point of a half-pipe at 7.0 m s$^{-1}$. The half-pipe there can be regarded as a circular arc of radius 4.0 m. What is the normal reaction from the half-pipe on the skateboarder (the mass of the skateboard is negligible)? ' + GE,
    N, [m * v ** 2 / r - m * G, m * G, m * v ** 2 / r], 'N',
    r'最低點：$N-mg=\dfrac{mv^2}{r}$，$N=52\times9.81+\dfrac{52\times7.0^2}{4.0}=%s+%s=%s$ N。%s N 是用了頂點的式子；%s N 是重量；%s N 漏了重量。' % (sf(m * G), sf(m * v ** 2 / r), sf(N), sf(m * v ** 2 / r - m * G), sf(m * G), sf(m * v ** 2 / r)),
    r'At the lowest point $N-mg=\dfrac{mv^2}{r}$, $N=52\times9.81+\dfrac{52\times7.0^2}{4.0}=%s+%s=%s$ N. %s N uses the equation for a top; %s N is the weight; %s N ignores the weight.' % (sf(m * G), sf(m * v ** 2 / r), sf(N), sf(m * v ** 2 / r - m * G), sf(m * G), sf(m * v ** 2 / r)))

# MC25 路面哪一點 N 最大
mct(2, r'一輛單車以勻速率沿圖示的路面行駛。P 是駝峰的最高點，Q 是凹位的最低點，R 在水平路段上，S 在斜坡上。單車在哪一點時路面對單車的正向反作用力最大？',
    r'A bicycle travels at a constant speed along the road shown. P is the top of a hump, Q is the bottom of a dip, R is on a level section and S is on a slope. At which point is the normal reaction from the road on the bicycle the greatest?',
    [('Q', 'Q'), ('P', 'P'), ('R', 'R'), ('S', 'S')], 'B',
    r'Q 點圓心在上方：$N=mg+\dfrac{mv^2}{r}>mg$。P 點 $N=mg-\dfrac{mv^2}{r}<mg$；R 點 $N=mg$；S 點只有重量垂直於斜面的分量，$N<mg$。所以 Q 點最大。',
    r'At Q the centre is above: $N=mg+\dfrac{mv^2}{r}>mg$. At P $N=mg-\dfrac{mv^2}{r}<mg$; at R $N=mg$; at S only the component of the weight perpendicular to the slope is balanced, $N<mg$. So N is greatest at Q.',
    **figs(f_road))

# MC26 由水平放手的單擺：底點張力 3mg
m = 0.20
Tn = 3 * m * G
mcn(2, r'一個質量為 0.20 kg 的擺錘繫於輕繩的一端。把繩拉至水平並拉直後，從靜止釋放擺錘。擺錘經過最低點時繩的張力是多少？（略去空氣阻力。）' + GZ,
    r'A pendulum bob of mass 0.20 kg is tied to one end of a light string. The string is pulled taut to the horizontal and the bob is released from rest. What is the tension in the string when the bob passes the lowest point? (Neglect air resistance.) ' + GE,
    Tn, [m * G, 2 * m * G, 4 * m * G], 'N',
    r'能量守恆：$\dfrac{1}{2}mv^2=mgL$，$\dfrac{mv^2}{L}=2mg$。最低點 $T=mg+2mg=3mg=3\times0.20\times9.81=%s$ N（與繩長無關）。%s N 是 $2mg$（漏了重量）；%s N 是 $mg$；%s N 是 $4mg$（以為 $v^2=2gL$ 後再乘 2）。' % (sf(Tn), sf(2 * m * G), sf(m * G), sf(4 * m * G)),
    r'Conservation of energy: $\dfrac{1}{2}mv^2=mgL$, so $\dfrac{mv^2}{L}=2mg$. At the bottom $T=mg+2mg=3mg=3\times0.20\times9.81=%s$ N (independent of the length). %s N is $2mg$ (weight omitted); %s N is $mg$; %s N is $4mg$.' % (sf(Tn), sf(2 * m * G), sf(m * G), sf(4 * m * G)))

# MC27 入圈最低速率 sqrt(5gr)
r = 7.5
u = math.sqrt(5 * G * r)
mcn(3, r'一卡過山車車廂沿光滑路軌進入一個半徑 7.5 m 的豎直圓環，車廂在圓環內側行駛。要完成整個圓環而不脫離路軌，車廂在圓環最低點的速率最少要是多少？（略去摩擦及空氣阻力。）' + GZ,
    r'A roller-coaster car enters a vertical loop of radius 7.5 m along a smooth track and runs on the inside of the loop. What is the minimum speed of the car at the lowest point of the loop so that it completes the loop without leaving the track? (Neglect friction and air resistance.) ' + GE,
    u, [math.sqrt(G * r), math.sqrt(2 * G * r), math.sqrt(4 * G * r)], MS,
    r'最高點最低速率 $v_t^2=gr$。能量守恆（上升 $2r$）：$u^2=v_t^2+2g(2r)=5gr$，$u=\sqrt{5\times9.81\times7.5}=%s$ m s$^{-1}$。%s 是 $\sqrt{gr}$（頂點速率）；%s 是 $\sqrt{4gr}$（以為頂點速率可以是零）；%s 是 $\sqrt{2gr}$（以為頂點速率為零，且高度只用了 $r$）。' % (sf(u), sf(math.sqrt(G * r)), sf(math.sqrt(4 * G * r)), sf(math.sqrt(2 * G * r))),
    r'Minimum speed at the top: $v_t^2=gr$. Conservation of energy (rising $2r$): $u^2=v_t^2+2g(2r)=5gr$, $u=\sqrt{5\times9.81\times7.5}=%s$ m s$^{-1}$. %s is $\sqrt{gr}$ (the speed at the top); %s is $\sqrt{4gr}$ (assuming the speed at the top can be zero); %s is $\sqrt{2gr}$ (taking the speed at the top as zero and a height of $r$ only).' % (sf(u), sf(math.sqrt(G * r)), sf(math.sqrt(4 * G * r)), sf(math.sqrt(2 * G * r))),
    **figs(f_loop, '7.5 m'))

# MC28 最低釋放高度 2.5r
r = 6.0   # 以 0.1 m 為單位（即 0.60 m）
h = 2.5 * r
mcn(3, r'一架玩具車由光滑路軌上的靜止位置釋放，沿路軌滑下後進入一個半徑 0.60 m 的豎直圓環（如圖）。要使玩具車能完成整個圓環而不脫離路軌，釋放點離圓環最低點的高度 $h$ 最少要是多少？（略去摩擦及空氣阻力。）',
    r'A toy car is released from rest on a smooth track. It runs down the track and enters a vertical loop of radius 0.60 m (see the figure). What is the minimum height $h$ of the release point above the lowest point of the loop so that the toy car completes the loop without leaving the track? (Neglect friction and air resistance.)',
    h / 10, [2 * r / 10, 3 * r / 10, 2.25 * r / 10], 'm',
    r'最高點最低速率 $v^2=gr$。能量守恆：$mg(h-2r)=\dfrac{1}{2}m(gr)$，$h=2.5r=2.5\times0.60=%s$ m。%s m 是 $2r$（以為到頂點時速率可以是零）；%s m 是 $3r$；%s m 是 $2.25r$（動能項用錯）。' % (sf(h / 10), sf(2 * r / 10), sf(3 * r / 10), sf(2.25 * r / 10)),
    r'Minimum speed at the top: $v^2=gr$. Conservation of energy: $mg(h-2r)=\dfrac{1}{2}m(gr)$, so $h=2.5r=2.5\times0.60=%s$ m. %s m is $2r$ (assuming the speed at the top can be zero); %s m is $3r$; %s m is $2.25r$ (kinetic energy term used wrongly).' % (sf(h / 10), sf(2 * r / 10), sf(3 * r / 10), sf(2.25 * r / 10)),
    **figs(f_loop, '0.60 m', 2.9))

# MC29 失重所需的駝峰半徑
v = 15.0
r = v ** 2 / G
mcn(2, r'一輛汽車以 54 km h$^{-1}$ 駛過一個駝峰的頂部。若車內乘客在頂部剛好感到「失重」，駝峰頂部的曲率半徑是多少？' + GZ,
    r'A car passes over the top of a hump at 54 km h$^{-1}$. If the passengers just feel "weightless" at the top, what is the radius of curvature of the top of the hump? ' + GE,
    r, [v / G, 2 * r, 54 ** 2 / G], 'm',
    r'$54$ km h$^{-1}=15$ m s$^{-1}$。失重：$mg=\dfrac{mv^2}{r}$，$r=\dfrac{v^2}{g}=\dfrac{15^2}{9.81}=%s$ m。%s m 是沒有換算單位；%s m 是 $\dfrac{2v^2}{g}$；%s m 是 $\dfrac{v}{g}$。' % (sf(r), sf(54 ** 2 / G), sf(2 * r), sf(v / G)),
    r'$54$ km h$^{-1}=15$ m s$^{-1}$. Weightless: $mg=\dfrac{mv^2}{r}$, $r=\dfrac{v^2}{g}=\dfrac{15^2}{9.81}=%s$ m. %s m has not converted the unit; %s m is $\dfrac{2v^2}{g}$; %s m is $\dfrac{v}{g}$.' % (sf(r), sf(54 ** 2 / G), sf(2 * r), sf(v / G)))

# MC30 水桶最低點
m, r, v = 1.2, 0.85, 5.0
N = m * G + m * v ** 2 / r
mcn(2, r'一名學生在豎直平面上揮動一桶水，水作半徑 0.85 m 的圓周運動。桶中水的質量為 1.2 kg。水桶經過最低點時的速率為 5.0 m s$^{-1}$。此時桶底對水的力是多少？' + GZ,
    r'A student swings a bucket of water in a vertical circle. The water moves in a circle of radius 0.85 m. The mass of the water is 1.2 kg. The speed of the bucket at the lowest point is 5.0 m s$^{-1}$. What is the force exerted by the base of the bucket on the water at this moment? ' + GE,
    N, [m * v / r, m * v ** 2 / r - m * G, m * v ** 2 / r], 'N',
    r'最低點：$N-mg=\dfrac{mv^2}{r}$，$N=1.2\times9.81+\dfrac{1.2\times5.0^2}{0.85}=%s+%s=%s$ N。%s N 是 $\dfrac{mv}{r}$；%s N 是用了最高點的式子；%s N 漏了重量。' % (sf(m * G), sf(m * v ** 2 / r), sf(N), sf(m * v / r), sf(m * v ** 2 / r - m * G), sf(m * v ** 2 / r)),
    r'At the lowest point $N-mg=\dfrac{mv^2}{r}$, $N=1.2\times9.81+\dfrac{1.2\times5.0^2}{0.85}=%s+%s=%s$ N. %s N is $\dfrac{mv}{r}$; %s N uses the equation for the top; %s N ignores the weight.' % (sf(m * G), sf(m * v ** 2 / r), sf(N), sf(m * v / r), sf(m * v ** 2 / r - m * G), sf(m * v ** 2 / r)),
    **figs(f_bucket, '0.85 m', 'bottom'))

# MC31 受力圖：最高點的小球
def _p31(L):
    zh = L == 'zh'
    Wl, Tl = '$W$', '$T$'
    cf = '離心力' if zh else 'centrifugal'
    cp = '向心力' if zh else 'centripetal'
    return fbd_fig(L, [
        [(-0.25, -1.4, Wl, 'left'), (0.25, 1.1, Tl, 'right')],
        [(-0.25, -1.4, Wl, 'left'), (0.25, -1.1, Tl, 'right')],
        [(-0.25, -1.4, Wl, 'left'), (0.25, -1.1, Tl, 'right'), (0, 1.1, cf, 'above')],
        [(-0.28, -1.4, Wl, 'left'), (0.08, -0.95, Tl, 'left'), (0.3, -1.4, cp, 'right')],
    ])


mcg(2, r'一個小球繫於輕繩，在豎直平面上作圓周運動，繩的另一端固定於圓心。下圖中，小球位於最高點，繩由小球向下延伸至圓心。哪一幅圖正確顯示作用於小球的所有力？（$W$：重量；$T$：繩的張力）',
    r'A small ball tied to a light string moves in a vertical circle; the other end of the string is fixed at the centre. In the figures, the ball is at the highest point and the string runs downwards from the ball to the centre. Which figure correctly shows all the forces acting on the ball? ($W$: weight; $T$: tension in the string)',
    'B', _p31('zh'), _p31('en'),
    r'最高點只有兩個力：重量 $W$（向下）及繩的張力 $T$（沿繩指向圓心，即向下）。A 的張力方向錯（繩只能拉向圓心）；C 加了不存在的「離心力」；D 把向心力當作另一個力，其實向心力就是 $W$ 與 $T$ 的合力。',
    r'Only two forces act at the top: the weight $W$ (downwards) and the tension $T$ (along the string towards the centre, i.e. downwards). A has the tension in the wrong direction (a string can only pull towards the centre); C adds a non-existent "centrifugal force"; D treats the centripetal force as an extra force, but it is just the resultant of $W$ and $T$.')


# MC32 受力圖：拱橋頂的汽車
def _p32(L):
    return fbd_fig(L, [
        [(0, -1.1, '$W$', 'right'), (0, 1.1, '$N$', 'right')],
        [(0, -1.1, '$W$', 'right'), (0, 1.5, '$N$', 'right')],
        [(0, -1.1, '$W$', 'right'), (0, 0.6, '$N$', 'right')],
        [(0, -0.6, '$W$', 'right'), (0, 1.1, '$N$', 'right')],
    ], obj='car')


mcg(2, r'一輛汽車以勻速率駛過一條拱橋的頂部（以方塊表示汽車，只考慮豎直方向的力）。哪一幅圖最能顯示作用於汽車的力？箭咀的長度代表力的大小。（$W$：重量；$N$：正向反作用力）',
    r'A car passes over the top of a hump-backed bridge at a constant speed (the car is represented by a block; consider vertical forces only). Which figure best shows the forces acting on the car? The lengths of the arrows represent the magnitudes of the forces. ($W$: weight; $N$: normal reaction)',
    'C', _p32('zh'), _p32('en'),
    r'橋頂的圓心在下方，合力必須向下：$W-N=\dfrac{mv^2}{r}>0$，所以 $N$ 比 $W$ 短。A 表示 $N=W$（合力為零）；B、D 表示 $N>W$（合力向上，是凹位底的情況）。',
    r'At the top the centre is below, so the net force must be downwards: $W-N=\dfrac{mv^2}{r}>0$, so $N$ is shorter than $W$. A shows $N=W$ (zero net force); B and D show $N>W$ (net force upwards, as at the bottom of a dip).')

# MC33 單擺最低點合力方向
mct(1, r'一個單擺的擺錘在豎直平面上來回擺動。擺錘經過最低點時，作用於擺錘的合力的方向是怎樣？（略去空氣阻力。）',
    r'The bob of a simple pendulum swings to and fro in a vertical plane. What is the direction of the net force on the bob when it passes the lowest point? (Neglect air resistance.)',
    [('豎直向上', 'vertically upwards'), ('豎直向下', 'vertically downwards'), ('水平，沿擺錘的運動方向', 'horizontal, along the direction of motion'),
     ('合力為零', 'the net force is zero')], 'A',
    r'擺錘沿圓弧運動，在最低點圓心（懸點）在正上方。這時張力大於重量，合力 $T-mg=\dfrac{mv^2}{L}$ 豎直向上，指向圓心。擺錘的速率在最低點最大，切向合力為零，但向心合力不為零。',
    r'The bob moves along an arc; at the lowest point the centre (point of suspension) is directly above. The tension is greater than the weight, and the net force $T-mg=\dfrac{mv^2}{L}$ is vertically upwards, towards the centre. The speed is a maximum at the lowest point, so there is no tangential force, but the centripetal net force is not zero.')

# MC34 由兩點張力求質量
T1, T2 = 2.0, 6.0
m = (T2 - T1) / (2 * G)
mcn(3, r'一個小球繫於輕繩，在豎直平面上以勻速率作圓周運動。繩在最高點的張力為 2.0 N，在最低點的張力為 6.0 N。小球的質量是多少？' + GZ,
    r'A small ball tied to a light string moves in a vertical circle at a constant speed. The tension in the string is 2.0 N at the highest point and 6.0 N at the lowest point. What is the mass of the ball? ' + GE,
    m, [(T2 - T1) / G, (T2 + T1) / G, T1 / (2 * G)], 'kg',
    r'速率不變，$\dfrac{mv^2}{r}$ 相同：$T_1+mg=T_2-mg$，$2mg=6.0-2.0$，$m=\dfrac{4.0}{2\times9.81}=%s$ kg。%s kg 是 $\dfrac{T_2-T_1}{g}$（漏了 2）；%s kg 是 $\dfrac{T_1+T_2}{g}$；%s kg 只用了頂點張力。' % (sf(m), sf((T2 - T1) / G), sf((T2 + T1) / G), sf(T1 / (2 * G))),
    r'The speed is constant, so $\dfrac{mv^2}{r}$ is the same: $T_1+mg=T_2-mg$, $2mg=6.0-2.0$, $m=\dfrac{4.0}{2\times9.81}=%s$ kg. %s kg is $\dfrac{T_2-T_1}{g}$ (factor 2 omitted); %s kg is $\dfrac{T_1+T_2}{g}$; %s kg uses the tension at the top only.' % (sf(m), sf((T2 - T1) / G), sf((T2 + T1) / G), sf(T1 / (2 * G))))

# MC35 由兩點張力求速率
T1, T2, r = 1.5, 5.5, 0.45
m = (T2 - T1) / (2 * G)
Fc = T1 + m * G
v = math.sqrt(Fc * r / m)
mcn(3, r'一個小球繫於一條長 0.45 m 的輕繩，在豎直平面上以勻速率作圓周運動。繩在最高點的張力為 1.5 N，在最低點的張力為 5.5 N。小球的速率是多少？' + GZ,
    r'A small ball tied to a light string of length 0.45 m moves in a vertical circle at a constant speed. The tension in the string is 1.5 N at the highest point and 5.5 N at the lowest point. What is the speed of the ball? ' + GE,
    v, [math.sqrt(T1 * r / m), math.sqrt(T2 * r / m), Fc * r / m], MS,
    r'$2mg=5.5-1.5=4.0$ N，$m=%s$ kg，$mg=2.0$ N。最高點 $\dfrac{mv^2}{r}=T_1+mg=3.5$ N，$v=\sqrt{\dfrac{3.5\times0.45}{%s}}=%s$ m s$^{-1}$。%s 漏了重量（只用 $T_1$）；%s 把最低點張力當作向心力；%s 是 $v^2$。' % (sf(m), sf(m), sf(v), sf(math.sqrt(T1 * r / m)), sf(math.sqrt(T2 * r / m)), sf(Fc * r / m)),
    r'$2mg=5.5-1.5=4.0$ N, so $m=%s$ kg and $mg=2.0$ N. At the top $\dfrac{mv^2}{r}=T_1+mg=3.5$ N, $v=\sqrt{\dfrac{3.5\times0.45}{%s}}=%s$ m s$^{-1}$. %s ignores the weight (uses $T_1$ only); %s takes the bottom tension as the centripetal force; %s is $v^2$.' % (sf(m), sf(m), sf(v), sf(math.sqrt(T1 * r / m)), sf(math.sqrt(T2 * r / m)), sf(Fc * r / m)))

# MC36 駝峰與凹位 N 差
m, v, r = 900, 10.0, 30.0
d = 2 * m * v ** 2 / r
mcn(2, r'一輛質量為 900 kg 的汽車以相同的速率 10 m s$^{-1}$ 先後駛過一個駝峰的最高點和一個凹位的最低點，兩處路面都可視為半徑 30 m 的圓弧。路面對汽車的正向反作用力在凹位最低點比在駝峰最高點大多少？' + GZ,
    r'A car of mass 900 kg passes the top of a hump and then the bottom of a dip, both at the same speed of 10 m s$^{-1}$. The road at both places can be regarded as circular arcs of radius 30 m. By how much is the normal reaction from the road on the car at the bottom of the dip greater than that at the top of the hump? ' + GE,
    d, [m * v ** 2 / r, 2 * m * G, d + 2 * m * G], 'N',
    r'駝峰頂 $N_1=mg-\dfrac{mv^2}{r}$，凹位底 $N_2=mg+\dfrac{mv^2}{r}$，差 $=\dfrac{2mv^2}{r}=\dfrac{2\times900\times10^2}{30}=%s$ N。%s N 漏了 2；%s N 是 $N_1+N_2=2mg$（把兩者相加）；%s N 是再多加了 $2mg$。' % (sf(d), sf(m * v ** 2 / r), F(2 * m * G), F(d + 2 * m * G)),
    r'At the hump $N_1=mg-\dfrac{mv^2}{r}$; at the dip $N_2=mg+\dfrac{mv^2}{r}$. Difference $=\dfrac{2mv^2}{r}=\dfrac{2\times900\times10^2}{30}=%s$ N. %s N omits the factor 2; %s N is $N_1+N_2=2mg$ (adding the two forces); %s N wrongly adds an extra $2mg$.' % (sf(d), sf(m * v ** 2 / r), F(2 * m * G), F(d + 2 * m * G)))

# MC37 鞦韆最低點張力
mct(1, r'一名小孩坐在鞦韆上來回擺動。小孩經過最低點時，鞦韆兩條繩的總張力與小孩（連座板）的重量相比是怎樣？',
    r'A child sits on a swing and swings to and fro. When the child passes the lowest point, how does the total tension in the two ropes of the swing compare with the weight of the child (with the seat)?',
    [('大於重量', 'greater than the weight'), ('等於重量', 'equal to the weight'), ('小於重量', 'less than the weight'), ('等於零', 'zero')], 'D',
    r'最低點的圓心在上方，需要向上的向心力：$T-mg=\dfrac{mv^2}{L}$，所以 $T>mg$。若 $T=mg$，合力為零，小孩便不會沿圓弧運動。',
    r'At the lowest point the centre is above, so an upward centripetal force is needed: $T-mg=\dfrac{mv^2}{L}$, so $T>mg$. If $T=mg$ the net force would be zero and the child would not move along the arc.')

# MC38 最低速率時頂點加速度
mct(1, r'一卡過山車車廂以可能的最低速率經過豎直圓環的最高點（車廂在圓環內側）。此時車廂的加速度是多少？',
    r'A roller-coaster car passes the top of a vertical loop at the minimum possible speed (the car runs on the inside of the loop). What is the acceleration of the car at this moment?',
    [('$g$，豎直向下', '$g$, vertically downwards'), ('零', 'zero'), ('$g$，豎直向上', '$g$, vertically upwards'), ('$2g$，豎直向下', '$2g$, vertically downwards')], 'A',
    r'最低速率時路軌的力為零，只有重量作用，$a=\dfrac{v^2}{r}=g$，方向指向圓心（向下）。車廂在作圓周運動，加速度不會是零；$2g$ 是把重量及一個等於重量的正向反作用力相加。',
    r'At the minimum speed the track exerts no force; only the weight acts, so $a=\dfrac{v^2}{r}=g$, towards the centre (downwards). The car moves in a circle, so its acceleration is not zero; $2g$ wrongly adds a normal reaction equal to the weight.')

# MC39 乾衣機滾筒
r = 0.25
w = math.sqrt(G / r)
rpm = w * 60 / (2 * math.pi)
mcn(2, r'一部乾衣機的滾筒軸是水平的，滾筒半徑為 0.25 m。若要使衣物在經過最高點時仍緊貼滾筒內壁而不會掉下，滾筒每分鐘最少要轉多少圈？' + GZ,
    r'The drum of a tumble dryer rotates about a horizontal axis. The radius of the drum is 0.25 m. What is the minimum number of revolutions per minute of the drum so that the clothes stay pressed against the inner wall at the highest point instead of falling? ' + GE,
    rpm, [w / (2 * math.pi), w, w * 60], '',
    r'最高點剛好不掉下：$mg=mr\omega^2$，$\omega=\sqrt{\dfrac{9.81}{0.25}}=%s$ rad s$^{-1}$。每分鐘圈數 $=\dfrac{%s\times60}{2\pi}=%s$。%s 是每秒圈數；%s 是 rad s$^{-1}$ 的值；%s 是乘了 60 但沒有除以 $2\pi$。' % (sf(w), sf(w), sf(rpm), sf(w / (2 * math.pi)), sf(w), sf(w * 60)),
    r'Just not falling at the top: $mg=mr\omega^2$, $\omega=\sqrt{\dfrac{9.81}{0.25}}=%s$ rad s$^{-1}$. Revolutions per minute $=\dfrac{%s\times60}{2\pi}=%s$. %s is revolutions per second; %s is the value in rad s$^{-1}$; %s multiplies by 60 without dividing by $2\pi$.' % (sf(w), sf(w), sf(rpm), sf(w / (2 * math.pi)), sf(w), sf(w * 60)))

# MC40 摩天輪頂底 N 差
m, r, Tp = 60, 30.0, 120.0
w = 2 * math.pi / Tp
d = 2 * m * r * w ** 2
mcn(3, r'一個半徑為 30 m 的摩天輪以勻速率轉動，每 120 s 轉一圈。一名質量為 60 kg 的乘客坐在車廂內。座位對乘客的力在最低點比在最高點大多少？' + GZ,
    r'A Ferris wheel of radius 30 m rotates at a constant speed, making one revolution every 120 s. A passenger of mass 60 kg sits in a car. By how much is the force exerted by the seat on the passenger at the lowest point greater than that at the highest point? ' + GE,
    d, [d / 2, 2 * m * G, 2 * m * G + d], 'N',
    r'$\omega=\dfrac{2\pi}{120}$，$mr\omega^2=60\times30\times\left(\dfrac{2\pi}{120}\right)^2=%s$ N。最低點 $N_2=mg+mr\omega^2$，最高點 $N_1=mg-mr\omega^2$，差 $=2mr\omega^2=%s$ N。%s N 漏了 2；%s N 是 $2mg$；%s N 多加了 $2mg$。' % (sf(d / 2), sf(d), sf(d / 2), sf(2 * m * G), sf(2 * m * G + d)),
    r'$\omega=\dfrac{2\pi}{120}$, $mr\omega^2=60\times30\times\left(\dfrac{2\pi}{120}\right)^2=%s$ N. At the bottom $N_2=mg+mr\omega^2$; at the top $N_1=mg-mr\omega^2$. Difference $=2mr\omega^2=%s$ N. %s N omits the factor 2; %s N is $2mg$; %s N adds an extra $2mg$.' % (sf(d / 2), sf(d), sf(d / 2), sf(2 * m * G), sf(2 * m * G + d)),
    **figs(f_ferris, '30 m'))

# MC41 繩的最大張力：底點最高速率
m, r, Tmax = 0.50, 0.80, 25.0
v = math.sqrt((Tmax - m * G) * r / m)
mcn(3, r'一塊質量為 0.50 kg 的石繫於一條長 0.80 m 的繩，在豎直平面上作圓周運動。繩可承受的最大張力為 25 N。石經過最低點時的速率最大可以是多少而繩不會斷？' + GZ,
    r'A stone of mass 0.50 kg is tied to a string of length 0.80 m and moves in a vertical circle. The string can withstand a maximum tension of 25 N. What is the maximum speed of the stone at the lowest point without breaking the string? ' + GE,
    v, [math.sqrt(Tmax * r / m), math.sqrt((Tmax + m * G) * r / m), (Tmax - m * G) * r / m], MS,
    r'最低點：$T-mg=\dfrac{mv^2}{r}$，$25-0.50\times9.81=\dfrac{0.50v^2}{0.80}$，$v=%s$ m s$^{-1}$。%s 漏了重量；%s 用了最高點的式子；%s 是 $v^2$。' % (sf(v), sf(math.sqrt(Tmax * r / m)), sf(math.sqrt((Tmax + m * G) * r / m)), sf((Tmax - m * G) * r / m)),
    r'At the lowest point $T-mg=\dfrac{mv^2}{r}$: $25-0.50\times9.81=\dfrac{0.50v^2}{0.80}$, $v=%s$ m s$^{-1}$. %s ignores the weight; %s uses the equation for the top; %s is $v^2$.' % (sf(v), sf(math.sqrt(Tmax * r / m)), sf(math.sqrt((Tmax + m * G) * r / m)), sf((Tmax - m * G) * r / m)))

# MC42 玩具車駝峰
m, r, v = 0.12, 0.30, 1.2
N = m * G - m * v ** 2 / r
mcn(1, r'一架質量為 0.12 kg 的玩具車以 1.2 m s$^{-1}$ 駛過玩具路軌上一個駝峰的最高點，駝峰頂部可視為半徑 0.30 m 的圓弧。路軌對玩具車的正向反作用力是多少？' + GZ,
    r'A toy car of mass 0.12 kg passes the top of a hump on a toy track at 1.2 m s$^{-1}$. The top of the hump can be regarded as a circular arc of radius 0.30 m. What is the normal reaction from the track on the toy car? ' + GE,
    N, [m * v / r, m * G, m * G + m * v ** 2 / r], 'N',
    r'頂點：$N=mg-\dfrac{mv^2}{r}=0.12\times9.81-\dfrac{0.12\times1.2^2}{0.30}=%s-%s=%s$ N。%s N 是 $\dfrac{mv}{r}$；%s N 是重量；%s N 是用了最低點的式子。' % (sf(m * G), sf(m * v ** 2 / r), sf(N), sf(m * v / r), sf(m * G), sf(m * G + m * v ** 2 / r)),
    r'At the top $N=mg-\dfrac{mv^2}{r}=0.12\times9.81-\dfrac{0.12\times1.2^2}{0.30}=%s-%s=%s$ N. %s N is $\dfrac{mv}{r}$; %s N is the weight; %s N uses the equation for a lowest point.' % (sf(m * G), sf(m * v ** 2 / r), sf(N), sf(m * v / r), sf(m * G), sf(m * G + m * v ** 2 / r)))

# MC43 N = 0.60mg：求速率
r = 40.0
v = math.sqrt(0.4 * G * r)
mcn(3, r'一輛汽車駛過一個駝峰的最高點，駝峰頂部可視為半徑 40 m 的圓弧。此時路面對汽車的正向反作用力是汽車重量的 60\%。汽車的速率是多少？' + GZ,
    r'A car passes the top of a hump which can be regarded as a circular arc of radius 40 m. At this moment the normal reaction from the road on the car is 60\% of the weight of the car. What is the speed of the car? ' + GE,
    v, [math.sqrt(0.6 * G * r), math.sqrt(G * r), math.sqrt(1.6 * G * r)], MS,
    r'$mg-0.60mg=\dfrac{mv^2}{r}$，$v=\sqrt{0.40\times9.81\times40}=%s$ m s$^{-1}$。%s 是把 $0.60mg$ 當作向心力；%s 是 $N=0$ 時的速率；%s 是用了最低點的式子（$1.6mg$）。' % (sf(v), sf(math.sqrt(0.6 * G * r)), sf(math.sqrt(G * r)), sf(math.sqrt(1.6 * G * r))),
    r'$mg-0.60mg=\dfrac{mv^2}{r}$, $v=\sqrt{0.40\times9.81\times40}=%s$ m s$^{-1}$. %s takes $0.60mg$ as the centripetal force; %s is the speed when $N=0$; %s uses the equation for a lowest point ($1.6mg$).' % (sf(v), sf(math.sqrt(0.6 * G * r)), sf(math.sqrt(G * r)), sf(math.sqrt(1.6 * G * r))))

# MC44 勻速率判斷題
mcs(3, r'一個小球繫於輕繩，在豎直平面上以勻速率作圓周運動。比較小球在最高點和最低點時的情況，以下哪些陳述是正確的？\\ (1) 作用於小球的合力的量值在兩點相同。\\ (2) 繩在最低點的張力比在最高點大 $mg$。\\ (3) 雖然速率不變，繩的張力仍會改變。',
    r'A small ball tied to a light string moves in a vertical circle at a constant speed. Comparing the ball at the highest point and at the lowest point, which of the following statements is/are correct?\\ (1) The magnitude of the net force on the ball is the same at the two points.\\ (2) The tension in the string at the lowest point is greater than that at the highest point by $mg$.\\ (3) Although the speed is constant, the tension in the string changes.',
    ['1', '12', '23', '13'], '13',
    r'(1) 對：合力即向心力 $\dfrac{mv^2}{r}$，速率不變所以量值相同。(2) 錯：$T_{\text{底}}-T_{\text{頂}}=\left(\dfrac{mv^2}{r}+mg\right)-\left(\dfrac{mv^2}{r}-mg\right)=2mg$。(3) 對：重量方向相對於圓心不斷改變，張力要隨之改變。',
    r'(1) Correct: the net force is the centripetal force $\dfrac{mv^2}{r}$, the same since the speed is constant. (2) Incorrect: $T_{\text{bottom}}-T_{\text{top}}=\left(\dfrac{mv^2}{r}+mg\right)-\left(\dfrac{mv^2}{r}-mg\right)=2mg$. (3) Correct: the direction of the weight relative to the centre keeps changing, so the tension must change.')

# MC45 能量守恆：頂點→底點速率
r, vt = 6.5, 9.0
vb = math.sqrt(vt ** 2 + 4 * G * r)
mcn(3, r'一卡過山車車廂以 9.0 m s$^{-1}$ 經過一個半徑 6.5 m 的豎直圓環的最高點，然後沿圓環滑到最低點。略去摩擦及空氣阻力，車廂在最低點的速率是多少？' + GZ,
    r'A roller-coaster car passes the top of a vertical loop of radius 6.5 m at 9.0 m s$^{-1}$ and then moves along the loop to the lowest point. Neglecting friction and air resistance, what is the speed of the car at the lowest point? ' + GE,
    vb, [math.sqrt(vt ** 2 + 2 * G * r), math.sqrt(vt ** 2 + 8 * G * r), vb ** 2], MS,
    r'下降高度 $=2r=13$ m。$\dfrac{1}{2}mv_b^2=\dfrac{1}{2}mv_t^2+mg(2r)$，$v_b=\sqrt{9.0^2+4\times9.81\times6.5}=%s$ m s$^{-1}$。%s 是高度只用了 $r$；%s 是高度用了 $4r$；%s 是 $v_b^2$。' % (sf(vb), sf(math.sqrt(vt ** 2 + 2 * G * r)), sf(math.sqrt(vt ** 2 + 8 * G * r)), sf(vb ** 2)),
    r'Drop in height $=2r=13$ m. $\dfrac{1}{2}mv_b^2=\dfrac{1}{2}mv_t^2+mg(2r)$, $v_b=\sqrt{9.0^2+4\times9.81\times6.5}=%s$ m s$^{-1}$. %s uses a height of $r$; %s uses a height of $4r$; %s is $v_b^2$.' % (sf(vb), sf(math.sqrt(vt ** 2 + 2 * G * r)), sf(math.sqrt(vt ** 2 + 8 * G * r)), sf(vb ** 2)))

# MC46 海盜船
m, r, v = 45, 12.0, 11.0
N = m * G + m * v ** 2 / r
mcn(2, r'在遊樂場的「海盜船」上，乘客的座位與轉軸的距離為 12 m。海盜船擺到最低點時，乘客的速率為 11 m s$^{-1}$。座位對一名質量為 45 kg 的乘客的力是多少？' + GZ,
    r'On a "pirate ship" ride in an amusement park, the seats are 12 m from the pivot. When the ship swings to the lowest point, the speed of the passengers is 11 m s$^{-1}$. What is the force exerted by the seat on a passenger of mass 45 kg? ' + GE,
    N, [m * v ** 2 / r - m * G, m * G, m * v ** 2 / r], 'N',
    r'最低點：$N=mg+\dfrac{mv^2}{r}=45\times9.81+\dfrac{45\times11^2}{12}=%s+%s=%s$ N。%s N 是用了頂點的式子；%s N 是重量；%s N 漏了重量。' % (sf(m * G), sf(m * v ** 2 / r), sf(N), sf(m * v ** 2 / r - m * G), sf(m * G), sf(m * v ** 2 / r)),
    r'At the lowest point $N=mg+\dfrac{mv^2}{r}=45\times9.81+\dfrac{45\times11^2}{12}=%s+%s=%s$ N. %s N uses the equation for a top; %s N is the weight; %s N ignores the weight.' % (sf(m * G), sf(m * v ** 2 / r), sf(N), sf(m * v ** 2 / r - m * G), sf(m * G), sf(m * v ** 2 / r)))

# MC47 拱橋上加速
mct(1, r'一輛汽車駛過一條拱橋的頂部，並保持與橋面接觸。若汽車以較高的速率駛過橋頂，橋面對汽車的正向反作用力會怎樣？',
    r'A car passes over the top of a hump-backed bridge and stays in contact with the road. If the car passes the top at a higher speed, how does the normal reaction from the road on the car change?',
    [('減少', 'It decreases.'), ('增加', 'It increases.'), ('不變', 'It remains unchanged.'), ('增加至大於汽車的重量', 'It increases to more than the weight of the car.')], 'C',
    r'$N=mg-\dfrac{mv^2}{r}$。速率越高，所需向心力 $\dfrac{mv^2}{r}$ 越大，$N$ 便越小。',
    r'$N=mg-\dfrac{mv^2}{r}$. The higher the speed, the larger the centripetal force $\dfrac{mv^2}{r}$ needed, so $N$ is smaller.')

# MC48 質量加倍：頂點最低速率
mct(1, r'一個小球繫於輕繩，在豎直平面上作圓周運動。若換上質量為原來兩倍的小球（繩長不變），小球在最高點所需的最低速率會怎樣？',
    r'A small ball tied to a light string moves in a vertical circle. If it is replaced by a ball of twice the mass (same string length), how does the minimum speed required at the highest point change?',
    [('不變', 'It remains unchanged.'), ('減半', 'It is halved.'), ('增至 $\\sqrt{2}$ 倍', 'It becomes $\\sqrt{2}$ times as large.'), ('增至 2 倍', 'It is doubled.')], 'D',
    r'$mg=\dfrac{mv^2}{r}$，兩邊的 $m$ 可約去，$v=\sqrt{gr}$，與質量無關。',
    r'$mg=\dfrac{mv^2}{r}$; $m$ cancels on both sides, so $v=\sqrt{gr}$, independent of the mass.')

# MC49 半徑加倍：頂點最低速率
mct(2, r'一名學生在豎直平面上揮動一桶水。若他把手臂伸直，使水的圓周運動半徑增至原來的 2 倍，水在最高點不會瀉出所需的最低速率會怎樣？',
    r'A student swings a bucket of water in a vertical circle. If he straightens his arm so that the radius of the circular motion of the water becomes 2 times the original, how does the minimum speed at the highest point for the water not to spill change?',
    [('增至 $\\sqrt{2}$ 倍', 'It becomes $\\sqrt{2}$ times as large.'), ('不變', 'It remains unchanged.'), ('增至 2 倍', 'It is doubled.'), ('增至 4 倍', 'It becomes 4 times as large.')], 'A',
    r'$v_{\min}=\sqrt{gr}\propto\sqrt{r}$。半徑變 2 倍，最低速率變 $\sqrt{2}$ 倍。「2 倍」是以為 $v\propto r$；「4 倍」是以為 $v\propto r^2$。',
    r'$v_{\min}=\sqrt{gr}\propto\sqrt{r}$. Doubling the radius makes the minimum speed $\sqrt{2}$ times as large. "Doubled" assumes $v\propto r$; "4 times" assumes $v\propto r^2$.')

# MC50 飛機翻圈頂點機師失重的半徑
v = 120.0
r = v ** 2 / G
mcn(3, r'一架特技飛機在豎直平面上翻圈飛行，以 120 m s$^{-1}$ 經過圓圈的最高點，此時機師頭向下，但剛好不受座位或安全帶的力。圓圈的半徑是多少？' + GZ,
    r'A stunt aircraft flies a vertical loop and passes the top of the loop at 120 m s$^{-1}$. At that moment the pilot is upside down but is just not acted on by any force from the seat or seat belt. What is the radius of the loop? ' + GE,
    r, [v / G, r / 2, 2 * r], 'm',
    r'只有重量提供向心力：$mg=\dfrac{mv^2}{r}$，$r=\dfrac{120^2}{9.81}=%s$ m。%s m 是 $\dfrac{v^2}{2g}$；%s 是 $\dfrac{2v^2}{g}$；%s m 是 $\dfrac{v}{g}$。' % (V(r), sf(r / 2), V(2 * r), sf(v / G)),
    r'Only the weight provides the centripetal force: $mg=\dfrac{mv^2}{r}$, $r=\dfrac{120^2}{9.81}=%s$ m. %s m is $\dfrac{v^2}{2g}$; %s m is $\dfrac{2v^2}{g}$; %s m is $\dfrac{v}{g}$.' % (V(r), sf(r / 2), V(2 * r), sf(v / G)))


# =====================================================================
#                              SQ（30 題）
# =====================================================================

# SQ1 小球最高點
m, r, v = 0.15, 0.45, 2.8
Tq = m * v ** 2 / r - m * G
vmin = math.sqrt(G * r)
SQ(1, r'一個質量為 0.15 kg 的小球繫於一條長 0.45 m 的輕繩的一端，繩的另一端固定於 O 點。小球在豎直平面上繞 O 作圓周運動。圖 1 顯示小球經過最高點的情況。' + GZ,
   r'A small ball of mass 0.15 kg is tied to one end of a light string of length 0.45 m. The other end of the string is fixed at point O. The ball moves in a vertical circle about O. Figure 1 shows the ball passing the highest point. ' + GE,
   [P(2, 2, r'在圖 1 中畫出並標示小球在最高點時所受的力。', r'In Figure 1, draw and label the forces acting on the ball at the highest point.',
      ms(r'重量 $W$（或 $mg$），豎直向下 \quad 1', r'繩的張力 $T$，沿繩向下指向 O \quad 1'),
      ms(r'Weight $W$ (or $mg$), vertically downwards \quad 1', r'Tension $T$, along the string downwards towards O \quad 1'), '1+1'),
    P(2, 3, r'小球經過最高點時的速率為 2.8 m s$^{-1}$。求此時繩的張力。', r'The speed of the ball at the highest point is 2.8 m s$^{-1}$. Find the tension in the string at this moment.',
      ms(r'$T+mg=\dfrac{mv^2}{r}$，$T=\dfrac{0.15\times2.8^2}{0.45}-0.15\times9.81$ \quad 1M', r'$=%s$ N \quad 1A' % sf(Tq)),
      ms(r'$T+mg=\dfrac{mv^2}{r}$, $T=\dfrac{0.15\times2.8^2}{0.45}-0.15\times9.81$ \quad 1M', r'$=%s$ N \quad 1A' % sf(Tq)), '1M+1A'),
    P(2, 3, r'求小球要經過最高點而繩仍保持拉緊，它在最高點的最低速率。', r'Find the minimum speed of the ball at the highest point for the string to remain taut.',
      ms(r'最低速率時 $T=0$：$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times0.45}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin)),
      ms(r'At the minimum speed $T=0$: $mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times0.45}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin)), '1M+1A')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_string, 'top', '0.45 m'))

# SQ2 拱橋上的汽車
m, r, v = 950, 28.0, 10.0
N = m * G - m * v ** 2 / r
vmax = math.sqrt(G * r)
SQ(1, r'一輛質量為 950 kg 的汽車駛過一條拱橋，拱橋頂部可視為半徑 28 m 的圓弧，O 為圓心（圖 1）。' + GZ,
   r'A car of mass 950 kg passes over a hump-backed bridge. The top of the bridge can be regarded as a circular arc of radius 28 m with centre O (Figure 1). ' + GE,
   [P(2, 3, r'汽車以 10 m s$^{-1}$ 經過橋頂。求橋面對汽車的正向反作用力。', r'The car passes the top of the bridge at 10 m s$^{-1}$. Find the normal reaction from the bridge on the car.',
      ms(r'$mg-N=\dfrac{mv^2}{r}$，$N=950\times9.81-\dfrac{950\times10^2}{28}$ \quad 1M', r'$=%s$ N \quad 1A' % sf(N)),
      ms(r'$mg-N=\dfrac{mv^2}{r}$, $N=950\times9.81-\dfrac{950\times10^2}{28}$ \quad 1M', r'$=%s$ N \quad 1A' % sf(N)), '1M+1A'),
    P(2, 3, r'求汽車經過橋頂時仍能與橋面保持接觸的最高速率。', r'Find the maximum speed at which the car can pass the top of the bridge and still stay in contact with the road.',
      ms(r'剛好離開時 $N=0$：$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times28}=%s$ m s$^{-1}$ \quad 1A' % sf(vmax)),
      ms(r'Just leaving the road: $N=0$, $mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times28}=%s$ m s$^{-1}$ \quad 1A' % sf(vmax)), '1M+1A'),
    P(2, 3, r'汽車經過橋頂時，乘客感到自己「變輕」了。解釋這現象。', r'When the car passes the top of the bridge, the passengers feel "lighter". Explain this.',
      ms(r'在橋頂，合力（向心力）向下指向圓心，所以座位對乘客的向上的力小於乘客的重量。 \quad 1', r'人感覺到的「重量」是座位的支持力，支持力變小，所以感到變輕。 \quad 1'),
      ms(r'At the top the net (centripetal) force is downwards towards the centre, so the upward force from the seat on a passenger is less than the passenger’s weight. \quad 1', r'The "weight" we feel is the support force from the seat; it is smaller, so the passengers feel lighter. \quad 1'), '1+1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_hump, '28 m'))

# SQ3 水桶
m, r, v = 0.60, 0.65, 3.2
vmin = math.sqrt(G * r)
N = m * v ** 2 / r - m * G
SQ(1, r'一名學生在豎直平面上揮動一桶水。桶中水的質量為 0.60 kg，水作半徑 0.65 m 的圓周運動，圓心為 O（圖 1）。' + GZ,
   r'A student swings a bucket of water in a vertical circle. The mass of the water is 0.60 kg and the water moves in a circle of radius 0.65 m with centre O (Figure 1). ' + GE,
   [P(2, 3, r'求水在最高點不會瀉出的最低速率。', r'Find the minimum speed at the highest point for the water not to spill.',
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times0.65}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin)),
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times0.65}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin)), '1M+1A'),
    P(2, 3, r'水桶以 3.2 m s$^{-1}$ 經過最高點。求桶底對水的力。', r'The bucket passes the highest point at 3.2 m s$^{-1}$. Find the force exerted by the base of the bucket on the water.',
      ms(r'$N+mg=\dfrac{mv^2}{r}$，$N=\dfrac{0.60\times3.2^2}{0.65}-0.60\times9.81$ \quad 1M', r'$=%s$ N（向下） \quad 1A' % sf(N)),
      ms(r'$N+mg=\dfrac{mv^2}{r}$, $N=\dfrac{0.60\times3.2^2}{0.65}-0.60\times9.81$ \quad 1M', r'$=%s$ N (downwards) \quad 1A' % sf(N)), '1M+1A'),
    P(2, 3, r'在最高點，水桶倒轉，但水沒有瀉出。解釋為何水不會瀉出。', r'At the highest point the bucket is upside down, but the water does not spill. Explain why.',
      ms(r'水作圓周運動所需的向心力 $\dfrac{mv^2}{r}$ 大於（或等於）水的重量。 \quad 1', r'重量全部用作提供向心力（不足的由桶底向下推補足），水沿圓周運動而不會離開桶底。 \quad 1'),
      ms(r'The centripetal force $\dfrac{mv^2}{r}$ needed by the water is greater than (or equal to) its weight. \quad 1', r'All of the weight is used to provide the centripetal force (the base pushes down to supply the rest), so the water follows the circle and stays against the base. \quad 1'), '1+1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_bucket, '0.65 m'))

# SQ4 過山車翻圈（頂點及底點，能量）
m, r, vt = 58, 10.0, 12.0
Nt = m * vt ** 2 / r - m * G
vb2 = vt ** 2 + 4 * G * r
vb = math.sqrt(vb2)
Nb = m * G + m * vb2 / r
SQ(2, r'圖 1 顯示過山車路軌上一個半徑 10 m 的豎直圓環，P 和 Q 分別是圓環的最高點和最低點。一名質量為 58 kg 的乘客坐在車廂內，車廂在圓環內側行駛。' + GZ,
   r'Figure 1 shows a vertical loop of radius 10 m on a roller-coaster track. P and Q are the highest and lowest points of the loop respectively. A passenger of mass 58 kg sits in a car which runs on the inside of the loop. ' + GE,
   [P(2, 3, r'車廂以 12 m s$^{-1}$ 經過 P。求座位對乘客的力的量值。', r'The car passes P at 12 m s$^{-1}$. Find the magnitude of the force exerted by the seat on the passenger.',
      ms(r'$N+mg=\dfrac{mv^2}{r}$，$N=\dfrac{58\times12^2}{10}-58\times9.81$ \quad 1M', r'$=%s$ N \quad 1A' % sf(Nt)),
      ms(r'$N+mg=\dfrac{mv^2}{r}$, $N=\dfrac{58\times12^2}{10}-58\times9.81$ \quad 1M', r'$=%s$ N \quad 1A' % sf(Nt)), '1M+1A'),
    P(1, 1, r'寫出 (a) 中的力在 P 點的方向。', r'State the direction of the force in (a) at P.',
      r'豎直向下（指向圓心） \quad 1', r'Vertically downwards (towards the centre) \quad 1', '1'),
    P(2, 3, r'略去摩擦及空氣阻力，求車廂在 Q 的速率。', r'Neglecting friction and air resistance, find the speed of the car at Q.',
      ms(r'$\dfrac{1}{2}mv_Q^2=\dfrac{1}{2}mv_P^2+mg(2r)$，$v_Q^2=12^2+4\times9.81\times10$ \quad 1M', r'$v_Q=%s$ m s$^{-1}$ \quad 1A' % sf(vb)),
      ms(r'$\dfrac{1}{2}mv_Q^2=\dfrac{1}{2}mv_P^2+mg(2r)$, $v_Q^2=12^2+4\times9.81\times10$ \quad 1M', r'$v_Q=%s$ m s$^{-1}$ \quad 1A' % sf(vb)), '1M+1A'),
    P(2, 3, r'求座位在 Q 對乘客的力，並以乘客重量的倍數表示。', r'Find the force exerted by the seat on the passenger at Q, and express it as a multiple of the passenger’s weight.',
      ms(r'$N-mg=\dfrac{mv^2}{r}$，$N=58\times9.81+\dfrac{58\times%s}{10}=%s$ N \quad 1M' % (sf(vb2, 4), sf(Nb)), r'$\dfrac{N}{mg}=%s$，約為重量的 %s 倍 \quad 1A' % (sf(Nb / (m * G)), sf(Nb / (m * G)))),
      ms(r'$N-mg=\dfrac{mv^2}{r}$, $N=58\times9.81+\dfrac{58\times%s}{10}=%s$ N \quad 1M' % (sf(vb2, 4), sf(Nb)), r'$\dfrac{N}{mg}=%s$, about %s times the weight \quad 1A' % (sf(Nb / (m * G)), sf(Nb / (m * G)))), '1M+1A')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_loop, '10 m'))

# SQ5 摩天輪
m, r, Tp = 48, 18.0, 90.0
v = 2 * math.pi * r / Tp
Fc = m * v ** 2 / r
Tw = 2 * math.pi * math.sqrt(r / G)
SQ(2, r'圖 1 所示的摩天輪半徑為 18 m，以勻速率轉動，每 90 s 轉一圈。一名質量為 48 kg 的乘客坐在車廂內。P 和 Q 分別是最高點和最低點。' + GZ,
   r'The Ferris wheel shown in Figure 1 has a radius of 18 m and rotates at a constant speed, making one revolution every 90 s. A passenger of mass 48 kg sits in a car. P and Q are the highest and lowest points respectively. ' + GE,
   [P(1, 2, r'求乘客的速率。', r'Find the speed of the passenger.',
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi\times18}{90}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi\times18}{90}=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1A'),
    P(3, 4, r'分別求座位在 P 和 Q 對乘客的力。', r'Find the force exerted by the seat on the passenger at P and at Q respectively.',
      ms(r'所需向心力 $\dfrac{mv^2}{r}=%s$ N \quad 1M' % sf(Fc), r'P：$N=mg-\dfrac{mv^2}{r}=%s$ N \quad 1A' % sf(m * G - Fc), r'Q：$N=mg+\dfrac{mv^2}{r}=%s$ N \quad 1A' % sf(m * G + Fc)),
      ms(r'Centripetal force needed $\dfrac{mv^2}{r}=%s$ N \quad 1M' % sf(Fc), r'P: $N=mg-\dfrac{mv^2}{r}=%s$ N \quad 1A' % sf(m * G - Fc), r'Q: $N=mg+\dfrac{mv^2}{r}=%s$ N \quad 1A' % sf(m * G + Fc)), '1M+1A+1A'),
    P(2, 3, r'若要使乘客經過 P 時剛好感到「失重」，摩天輪轉一圈需時多少？', r'If the passenger is to feel just "weightless" at P, how long should the wheel take to make one revolution?',
      ms(r'$mg=\dfrac{mv^2}{r}$，$v=\sqrt{gr}$；$T=\dfrac{2\pi r}{v}=2\pi\sqrt{\dfrac{18}{9.81}}$ \quad 1M', r'$=%s$ s \quad 1A' % sf(Tw)),
      ms(r'$mg=\dfrac{mv^2}{r}$, $v=\sqrt{gr}$; $T=\dfrac{2\pi r}{v}=2\pi\sqrt{\dfrac{18}{9.81}}$ \quad 1M', r'$=%s$ s \quad 1A' % sf(Tw)), '1M+1A')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_ferris, '18 m'))

# SQ6 力感測器數據：求 m 和 r
m6, r6 = 0.25, 0.60
vs = [0.0, 1.0, 1.5, 2.0, 2.5]
Ts = [m6 * G + m6 * x ** 2 / r6 for x in vs]
Tstr = [sf(t) for t in Ts]
m_est = float(Tstr[0]) / G
r_est = m_est * 2.0 ** 2 / (float(Tstr[3]) - float(Tstr[0]))
T3 = m6 * G + m6 * 9 / r6
tz = tab([[r'擺錘在最低點的速率 $v$ / m s$^{-1}$'] + [sf(x, 2) if x else '0' for x in vs], [r'繩的張力 $T$ / N'] + Tstr], '|c|c|c|c|c|c|')
te = tab([[r'Speed of bob at lowest point $v$ / m s$^{-1}$'] + [sf(x, 2) if x else '0' for x in vs], [r'Tension in string $T$ / N'] + Tstr], '|c|c|c|c|c|c|')
SQ(3, r'一名學生用力感測器量度單擺的繩在擺錘經過最低點時的張力 $T$，並用光閘量度擺錘在最低點的速率 $v$。擺錘質量 $m$ 和擺長 $r$（懸點至擺錘中心）都未知。結果如下表。' + GZ,
   r'A student uses a force sensor to measure the tension $T$ in the string of a pendulum when the bob passes the lowest point, and uses a light gate to measure the speed $v$ of the bob at the lowest point. The mass $m$ of the bob and the length $r$ (from the point of suspension to the centre of the bob) are unknown. The results are shown in the table below. ' + GE,
   [P(2, 3, r'寫出 $T$、$v$、$m$、$r$ 和 $g$ 的關係式，並解釋為何 $v>0$ 時 $T$ 大於擺錘的重量。', r'Write an equation relating $T$, $v$, $m$, $r$ and $g$, and explain why $T$ is greater than the weight of the bob when $v>0$.',
      ms(r'$T-mg=\dfrac{mv^2}{r}$（或 $T=mg+\dfrac{mv^2}{r}$） \quad 1', r'在最低點合力（向心力）向上，張力要抵消重量之外再提供向心力。 \quad 1'),
      ms(r'$T-mg=\dfrac{mv^2}{r}$ (or $T=mg+\dfrac{mv^2}{r}$) \quad 1', r'At the lowest point the net (centripetal) force is upwards, so the tension must balance the weight and also provide the centripetal force. \quad 1'), '1+1'),
    P(3, 4, r'利用表中數據求 $m$ 和 $r$。', r'Use the data in the table to find $m$ and $r$.',
      ms(r'$v=0$ 時 $T=mg$：$m=\dfrac{%s}{9.81}=%s$ kg \quad 1A' % (Tstr[0], sf(m_est)), r'$v=2.0$ m s$^{-1}$ 時：$%s-%s=\dfrac{%s\times2.0^2}{r}$ \quad 1M' % (Tstr[3], Tstr[0], sf(m_est)), r'$r=%s$ m \quad 1A' % sf(r_est, 2)),
      ms(r'When $v=0$, $T=mg$: $m=\dfrac{%s}{9.81}=%s$ kg \quad 1A' % (Tstr[0], sf(m_est)), r'When $v=2.0$ m s$^{-1}$: $%s-%s=\dfrac{%s\times2.0^2}{r}$ \quad 1M' % (Tstr[3], Tstr[0], sf(m_est)), r'$r=%s$ m \quad 1A' % sf(r_est, 2)), '1A+1M+1A'),
    P(2, 3, r'預測擺錘以 3.0 m s$^{-1}$ 經過最低點時繩的張力。', r'Predict the tension in the string when the bob passes the lowest point at 3.0 m s$^{-1}$.',
      ms(r'$T=%s\times9.81+\dfrac{%s\times3.0^2}{%s}$ \quad 1M' % (sf(m_est), sf(m_est), sf(r_est, 2)), r'$=%s$ N \quad 1A' % sf(T3)),
      ms(r'$T=%s\times9.81+\dfrac{%s\times3.0^2}{%s}$ \quad 1M' % (sf(m_est), sf(m_est), sf(r_est, 2)), r'$=%s$ N \quad 1A' % sf(T3)), '1M+1A')],
   fig_zh=tz, fig_en=te)

# SQ7 駝峰與凹位
m, r, v = 2000, 25.0, 12.0
NP = m * G - m * v ** 2 / r
NQ = m * G + m * v ** 2 / r
vmax = math.sqrt(G * r)
SQ(2, r'一輛質量為 2000 kg 的客貨車以勻速率 12 m s$^{-1}$ 駛過圖 1 所示的路面。P 是駝峰的最高點，Q 是凹位的最低點，兩處路面都可視為半徑 25 m 的圓弧。' + GZ,
   r'A van of mass 2000 kg travels at a constant speed of 12 m s$^{-1}$ along the road shown in Figure 1. P is the top of a hump and Q is the bottom of a dip. The road at both places can be regarded as circular arcs of radius 25 m. ' + GE,
   [P(2, 3, r'求路面在 P 對客貨車的正向反作用力。', r'Find the normal reaction from the road on the van at P.',
      ms(r'$N_P=mg-\dfrac{mv^2}{r}=2000\times9.81-\dfrac{2000\times12^2}{25}$ \quad 1M', r'$=%s$ N \quad 1A' % sf(NP)),
      ms(r'$N_P=mg-\dfrac{mv^2}{r}=2000\times9.81-\dfrac{2000\times12^2}{25}$ \quad 1M', r'$=%s$ N \quad 1A' % sf(NP)), '1M+1A'),
    P(2, 3, r'求路面在 Q 對客貨車的正向反作用力。', r'Find the normal reaction from the road on the van at Q.',
      ms(r'$N_Q=mg+\dfrac{mv^2}{r}$ \quad 1M', r'$=%s$ N \quad 1A' % V(NQ)),
      ms(r'$N_Q=mg+\dfrac{mv^2}{r}$ \quad 1M', r'$=%s$ N \quad 1A' % V(NQ)), '1M+1A'),
    P(2, 3, r'客貨車在 P 時若要保持與路面接觸，它的最高速率是多少？', r'What is the maximum speed of the van at P if it is to stay in contact with the road?',
      ms(r'$N=0$：$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times25}=%s$ m s$^{-1}$ \quad 1A' % sf(vmax)),
      ms(r'$N=0$: $mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times25}=%s$ m s$^{-1}$ \quad 1A' % sf(vmax)), '1M+1A'),
    P(1, 2, r'客貨車在哪一點時避震彈簧被壓縮得最多？簡單說明。', r'At which point are the suspension springs of the van compressed the most? Briefly explain.',
      r'Q，因為路面在 Q 的正向反作用力最大（大於重量）。 \quad 1', r'Q, because the normal reaction from the road is the greatest there (greater than the weight). \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_road, ('P', 'Q', '', '')))

# SQ8 盪繩過河（能量）
m, Lr, h = 72, 5.0, 1.8
v = math.sqrt(2 * G * h)
Tn = m * G + m * v ** 2 / Lr
SQ(2, r'一名質量為 72 kg 的男子捉住一條長 5.0 m 的繩，由靜止開始盪過一條小河（圖 1）。起點比最低點高 1.8 m。略去空氣阻力，並把男子當作質點。' + GZ,
   r'A man of mass 72 kg holds a rope of length 5.0 m and swings across a stream from rest (Figure 1). The starting point is 1.8 m above the lowest point. Neglect air resistance and treat the man as a particle. ' + GE,
   [P(2, 3, r'求男子經過最低點時的速率。', r'Find the speed of the man at the lowest point.',
      ms(r'$\dfrac{1}{2}mv^2=mgh$，$v=\sqrt{2\times9.81\times1.8}$ \quad 1M', r'$=%s$ m s$^{-1}$ \quad 1A' % sf(v)),
      ms(r'$\dfrac{1}{2}mv^2=mgh$, $v=\sqrt{2\times9.81\times1.8}$ \quad 1M', r'$=%s$ m s$^{-1}$ \quad 1A' % sf(v)), '1M+1A'),
    P(2, 3, r'求男子經過最低點時繩的張力。', r'Find the tension in the rope when the man passes the lowest point.',
      ms(r'$T=mg+\dfrac{mv^2}{L}=72\times9.81+\dfrac{72\times%s}{5.0}$ \quad 1M' % sf(v ** 2, 4), r'$=%s$ N \quad 1A' % sf(Tn)),
      ms(r'$T=mg+\dfrac{mv^2}{L}=72\times9.81+\dfrac{72\times%s}{5.0}$ \quad 1M' % sf(v ** 2, 4), r'$=%s$ N \quad 1A' % sf(Tn)), '1M+1A'),
    P(2, 3, r'該繩可承受的最大張力為 1100 N。用這條繩盪過小河是否安全？解釋你的答案。', r'The rope can withstand a maximum tension of 1100 N. Is it safe to swing across the stream with this rope? Explain your answer.',
      ms(r'不安全。 \quad 1', r'在最低點所需的張力 %s N 大於 1100 N，繩會在最低點附近斷裂。 \quad 1' % sf(Tn)),
      ms(r'Not safe. \quad 1', r'The tension needed at the lowest point, %s N, exceeds 1100 N, so the rope would break near the lowest point. \quad 1' % sf(Tn)), '1+1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_swing, 50, '5.0 m', '1.8 m', None, False))

# SQ9 玩具車翻圈（能量，難）
m, r, h = 0.050, 0.25, 0.70
vmin = math.sqrt(G * r)
hmin = 2.5 * r
vt2 = 2 * G * (h - 2 * r)
N = m * vt2 / r - m * G
SQ(3, r'一架質量為 0.050 kg 的玩具車由光滑路軌上高度 $h$ 的位置從靜止釋放，滑下後進入一個半徑 0.25 m 的豎直圓環，P 和 Q 分別是圓環的最高點和最低點（圖 1）。略去摩擦及空氣阻力，並把玩具車當作質點。' + GZ,
   r'A toy car of mass 0.050 kg is released from rest at a height $h$ on a smooth track. It runs down and enters a vertical loop of radius 0.25 m. P and Q are the highest and lowest points of the loop respectively (Figure 1). Neglect friction and air resistance and treat the toy car as a particle. ' + GE,
   [P(2, 3, r'求玩具車在 P 不脫離路軌的最低速率。', r'Find the minimum speed of the toy car at P for it not to leave the track.',
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times0.25}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin)),
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times0.25}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin)), '1M+1A'),
    P(2, 3, r'求 $h$ 的最小值。', r'Find the minimum value of $h$.',
      ms(r'$mg(h-2r)=\dfrac{1}{2}m(gr)$ \quad 1M', r'$h=2.5r=%s$ m \quad 1A' % sf(hmin)),
      ms(r'$mg(h-2r)=\dfrac{1}{2}m(gr)$ \quad 1M', r'$h=2.5r=%s$ m \quad 1A' % sf(hmin)), '1M+1A'),
    P(3, 4, r'若 $h=0.70$ m，求路軌在 P 對玩具車的力。', r'If $h=0.70$ m, find the force exerted by the track on the toy car at P.',
      ms(r'$v_P^2=2g(h-2r)=2\times9.81\times(0.70-0.50)=%s$ m$^2$ s$^{-2}$ \quad 1M' % sf(vt2), r'$N+mg=\dfrac{mv_P^2}{r}$，$N=\dfrac{0.050\times%s}{0.25}-0.050\times9.81$ \quad 1M' % sf(vt2), r'$=%s$ N（向下） \quad 1A' % sf(N)),
      ms(r'$v_P^2=2g(h-2r)=2\times9.81\times(0.70-0.50)=%s$ m$^2$ s$^{-2}$ \quad 1M' % sf(vt2), r'$N+mg=\dfrac{mv_P^2}{r}$, $N=\dfrac{0.050\times%s}{0.25}-0.050\times9.81$ \quad 1M' % sf(vt2), r'$=%s$ N (downwards) \quad 1A' % sf(N)), '1M+1M+1A'),
    P(1, 2, r'實際上路軌並非光滑。玩具車要完成圓環，$h$ 的最小值會較 (b) 的答案大還是小？', r'In practice the track is not smooth. For the toy car to complete the loop, is the minimum value of $h$ larger or smaller than the answer to (b)?',
      r'較大（部分能量因摩擦損失，要由較高處釋放）。 \quad 1', r'Larger (some energy is lost due to friction, so it must start higher). \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_loop, '0.25 m', 2.9, '$h$'))

# SQ10 飛機俯衝後拉起
m, r, v = 80, 800.0, 180.0
a = v ** 2 / r
N = m * (G + a)
SQ(2, r'一架飛機俯衝後沿半徑 800 m 的豎直圓弧拉起（圖 1）。飛機在圓弧最低點的速率為 180 m s$^{-1}$。機師的質量為 80 kg。' + GZ,
   r'After a dive, an aircraft pulls up along a vertical circular arc of radius 800 m (Figure 1). The speed of the aircraft at the lowest point of the arc is 180 m s$^{-1}$. The mass of the pilot is 80 kg. ' + GE,
   [P(2, 3, r'求機師在最低點的向心加速度，並以 $g$ 的倍數表示。', r'Find the centripetal acceleration of the pilot at the lowest point, and express it as a multiple of $g$.',
      ms(r'$a=\dfrac{v^2}{r}=\dfrac{180^2}{800}=%s$ m s$^{-2}$ \quad 1A' % sf(a), r'$=%s\,g$ \quad 1A' % sf(a / G)),
      ms(r'$a=\dfrac{v^2}{r}=\dfrac{180^2}{800}=%s$ m s$^{-2}$ \quad 1A' % sf(a), r'$=%s\,g$ \quad 1A' % sf(a / G)), '1A+1A'),
    P(2, 3, r'求座位在最低點對機師的力。', r'Find the force exerted by the seat on the pilot at the lowest point.',
      ms(r'$N-mg=ma$，$N=80\times(9.81+%s)$ \quad 1M' % sf(a), r'$=%s$ N \quad 1A' % sf(N)),
      ms(r'$N-mg=ma$, $N=80\times(9.81+%s)$ \quad 1M' % sf(a), r'$=%s$ N \quad 1A' % sf(N)), '1M+1A'),
    P(2, 3, r'機師在最低點時感到自己被緊緊壓向座位，好像重了很多。解釋這現象。', r'At the lowest point the pilot feels pressed hard into the seat, as if much heavier. Explain this.',
      ms(r'在最低點合力要向上指向圓心，座位向上推機師的力要大於重量。 \quad 1', r'座位的力約為機師重量的 %s 倍，他感到的「重量」就是這個支持力，所以感到重了很多。 \quad 1' % sf(N / (m * G))),
      ms(r'At the lowest point the net force must point upwards to the centre, so the upward push of the seat must exceed the weight. \quad 1', r'The seat force is about %s times the pilot’s weight; the "weight" he feels is this support force, so he feels much heavier. \quad 1' % sf(N / (m * G))), '1+1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_dive, '800 m'))

# SQ11 托盤上的水杯
r = 0.78
vmin = math.sqrt(G * r)
Tmax = 2 * math.pi * r / vmin
SQ(1, r'表演者把一杯放在托盤上的水在豎直平面上揮動，水杯作半徑 0.78 m 的圓周運動。在最高點，水杯在托盤下面倒轉。' + GZ,
   r'A performer swings a glass of water placed on a tray in a vertical circle. The glass moves in a circle of radius 0.78 m. At the highest point the glass is upside down beneath the tray. ' + GE,
   [P(2, 3, r'求水杯在最高點不會離開托盤的最低速率。', r'Find the minimum speed of the glass at the highest point for it not to leave the tray.',
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times0.78}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin)),
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times0.78}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin)), '1M+1A'),
    P(2, 3, r'若表演者以勻速率揮動托盤，每轉一圈最多可以用多少時間？', r'If the performer swings the tray at a constant speed, what is the maximum time allowed for each revolution?',
      ms(r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi\times0.78}{%s}$ \quad 1M' % sf(vmin), r'$=%s$ s \quad 1A' % sf(Tmax)),
      ms(r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi\times0.78}{%s}$ \quad 1M' % sf(vmin), r'$=%s$ s \quad 1A' % sf(Tmax)), '1M+1A'),
    P(2, 3, r'若水杯在最高點的速率低於 (a) 的答案，會發生甚麼事？解釋你的答案。', r'What would happen if the speed of the glass at the highest point were lower than the answer to (a)? Explain your answer.',
      ms(r'所需的向心力 $\dfrac{mv^2}{r}$ 小於重量（托盤不能向上拉水杯）， \quad 1', r'重量令水杯以大於所需的加速度下墜，水杯（及水）離開托盤跌下。 \quad 1'),
      ms(r'The centripetal force needed, $\dfrac{mv^2}{r}$, is less than the weight (the tray cannot pull the glass upwards), \quad 1', r'so the weight makes the glass fall with a larger acceleration than needed; the glass (and water) leaves the tray and falls. \quad 1'), '1+1')])

# SQ12 特技汽車翻圈
m, r, vb = 1200, 6.0, 18.0
vmin = math.sqrt(G * r)
N = m * G + m * vb ** 2 / r
ureq = math.sqrt(5 * G * r)
SQ(2, r'在一個特技表演中，一輛質量為 1200 kg（連司機）的汽車在一個半徑 6.0 m 的豎直圓環內側行駛（圖 1）。P 和 Q 分別是圓環的最高點和最低點。把汽車當作質點。' + GZ,
   r'In a stunt show, a car of mass 1200 kg (including the driver) runs on the inside of a vertical loop of radius 6.0 m (Figure 1). P and Q are the highest and lowest points of the loop respectively. Treat the car as a particle. ' + GE,
   [P(2, 3, r'求汽車在 P 不脫離路軌的最低速率。', r'Find the minimum speed of the car at P for it not to leave the track.',
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times6.0}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin)),
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times6.0}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin)), '1M+1A'),
    P(2, 3, r'汽車以 18.0 m s$^{-1}$ 經過 Q。求路軌在 Q 對汽車的力。', r'The car passes Q at 18.0 m s$^{-1}$. Find the force exerted by the track on the car at Q.',
      ms(r'$N=mg+\dfrac{mv^2}{r}=1200\times9.81+\dfrac{1200\times18.0^2}{6.0}$ \quad 1M', r'$=%s$ N \quad 1A' % V(N)),
      ms(r'$N=mg+\dfrac{mv^2}{r}=1200\times9.81+\dfrac{1200\times18.0^2}{6.0}$ \quad 1M', r'$=%s$ N \quad 1A' % V(N)), '1M+1A'),
    P(3, 4, r'假設汽車在圓環上沒有加油，並略去摩擦及空氣阻力。汽車在 Q 的速率 18.0 m s$^{-1}$ 是否足以完成整個圓環？用計算支持你的答案。', r'Assume the car does not accelerate itself on the loop, and neglect friction and air resistance. Is a speed of 18.0 m s$^{-1}$ at Q enough for the car to complete the loop? Support your answer with calculation.',
      ms(r'$v_P^2=v_Q^2-2g(2r)=18.0^2-4\times9.81\times6.0=%s$ m$^2$ s$^{-2}$ \quad 1M' % sf(vb ** 2 - 4 * G * r), r'$v_P=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(vb ** 2 - 4 * G * r)), r'大於 (a) 的最低速率 %s m s$^{-1}$，所以足夠。 \quad 1' % sf(vmin)),
      ms(r'$v_P^2=v_Q^2-2g(2r)=18.0^2-4\times9.81\times6.0=%s$ m$^2$ s$^{-2}$ \quad 1M' % sf(vb ** 2 - 4 * G * r), r'$v_P=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(vb ** 2 - 4 * G * r)), r'This is greater than the minimum speed %s m s$^{-1}$ in (a), so it is enough. \quad 1' % sf(vmin)), '1M+1A+1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_loop, '6.0 m'))

# SQ13 輕桿與輕繩
m, r, v = 0.40, 0.50, 1.5
vmin = math.sqrt(G * r)
Fc = m * v ** 2 / r
Fr = m * G - Fc
SQ(2, r'一個質量為 0.40 kg 的小球繫於一枝長 0.50 m 的輕桿的一端，輕桿的另一端可繞 O 點自由轉動，小球在豎直平面上作圓周運動（圖 1）。' + GZ,
   r'A small ball of mass 0.40 kg is fixed to one end of a light rod of length 0.50 m. The other end of the rod can turn freely about point O, and the ball moves in a vertical circle (Figure 1). ' + GE,
   [P(2, 3, r'若把輕桿換成一條同樣長度的輕繩，求小球在最高點的最低速率。', r'If the rod were replaced by a light string of the same length, find the minimum speed of the ball at the highest point.',
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times0.50}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin)),
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times0.50}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin)), '1M+1A'),
    P(3, 4, r'用輕桿時，小球以 1.5 m s$^{-1}$ 經過最高點。求輕桿對小球的力的量值，並寫出它的方向。', r'With the rod, the ball passes the highest point at 1.5 m s$^{-1}$. Find the magnitude of the force exerted by the rod on the ball and state its direction.',
      ms(r'所需向心力 $\dfrac{mv^2}{r}=\dfrac{0.40\times1.5^2}{0.50}=%s$ N，小於 $mg=%s$ N \quad 1M' % (sf(Fc), sf(m * G)), r'$mg-F=\dfrac{mv^2}{r}$，$F=%s$ N \quad 1A' % sf(Fr), r'方向豎直向上（輕桿向上推小球） \quad 1'),
      ms(r'Centripetal force needed $\dfrac{mv^2}{r}=\dfrac{0.40\times1.5^2}{0.50}=%s$ N, less than $mg=%s$ N \quad 1M' % (sf(Fc), sf(m * G)), r'$mg-F=\dfrac{mv^2}{r}$, $F=%s$ N \quad 1A' % sf(Fr), r'Vertically upwards (the rod pushes the ball up) \quad 1'), '1M+1A+1'),
    P(1, 2, r'解釋為何用輕繩時，小球不能以 1.5 m s$^{-1}$ 經過最高點而繩保持拉緊。', r'Explain why, with a string, the ball cannot pass the highest point at 1.5 m s$^{-1}$ with the string taut.',
      r'繩只能拉（張力沿繩指向 O），不能向上推小球；重量大於所需的向心力，繩會變鬆。 \quad 1', r'A string can only pull (tension towards O); it cannot push the ball up. The weight exceeds the centripetal force needed, so the string goes slack. \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_rodball))

# SQ14 鞦韆
m, Lr, v = 22, 2.4, 3.6
Tn = m * G + m * v ** 2 / Lr
SQ(1, r'一名小孩坐在鞦韆上，小孩連座板的質量為 22 kg。鞦韆的兩條鏈長 2.4 m（由懸點量至小孩的重心）。小孩經過最低點時的速率為 3.6 m s$^{-1}$（圖 1）。' + GZ,
   r'A child sits on a swing. The mass of the child together with the seat is 22 kg. The two chains of the swing are 2.4 m long (measured from the point of suspension to the centre of mass of the child). The speed of the child at the lowest point is 3.6 m s$^{-1}$ (Figure 1). ' + GE,
   [P(2, 2, r'畫出小孩（連座板）在最低點時所受的力，並加以標示。', r'Draw and label the forces acting on the child (with the seat) at the lowest point.',
      ms(r'重量 $mg$，豎直向下 \quad 1', r'鏈的總張力 $T$，豎直向上（且比重量長） \quad 1'),
      ms(r'Weight $mg$, vertically downwards \quad 1', r'Total tension $T$ in the chains, vertically upwards (longer than the weight) \quad 1'), '1+1'),
    P(2, 3, r'求兩條鏈在最低點的總張力。', r'Find the total tension in the two chains at the lowest point.',
      ms(r'$T-mg=\dfrac{mv^2}{L}$，$T=22\times9.81+\dfrac{22\times3.6^2}{2.4}$ \quad 1M', r'$=%s$ N \quad 1A' % sf(Tn)),
      ms(r'$T-mg=\dfrac{mv^2}{L}$, $T=22\times9.81+\dfrac{22\times3.6^2}{2.4}$ \quad 1M', r'$=%s$ N \quad 1A' % sf(Tn)), '1M+1A'),
    P(1, 2, r'假設兩條鏈的張力相等，每條鏈的張力是多少？', r'Assuming the tensions in the two chains are equal, what is the tension in each chain?',
      r'$\dfrac{%s}{2}=%s$ N \quad 1A' % (sf(Tn), sf(Tn / 2)), r'$\dfrac{%s}{2}=%s$ N \quad 1A' % (sf(Tn), sf(Tn / 2)), '1A')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_swing, 40, '2.4 m', None, None, False))

# SQ15 水桶（勻速率，周期）
m, r = 2.0, 0.80
Tlong = 2 * math.pi * math.sqrt(r / G)
w = 2 * math.pi / 1.2
Fc = m * w ** 2 * r
SQ(3, r'一名學生在豎直平面上以勻速率揮動一桶水。桶中水的質量為 2.0 kg，水作半徑 0.80 m 的圓周運動。' + GZ,
   r'A student swings a bucket of water in a vertical circle at a constant speed. The mass of the water is 2.0 kg and the water moves in a circle of radius 0.80 m. ' + GE,
   [P(2, 3, r'求水桶轉一圈最多可以用多少時間，而水在最高點不會瀉出。', r'Find the maximum time the bucket may take for one revolution so that the water does not spill at the highest point.',
      ms(r'$mg=mr\omega^2$，$\omega=\sqrt{\dfrac{g}{r}}$；$T=\dfrac{2\pi}{\omega}=2\pi\sqrt{\dfrac{0.80}{9.81}}$ \quad 1M', r'$=%s$ s \quad 1A' % sf(Tlong)),
      ms(r'$mg=mr\omega^2$, $\omega=\sqrt{\dfrac{g}{r}}$; $T=\dfrac{2\pi}{\omega}=2\pi\sqrt{\dfrac{0.80}{9.81}}$ \quad 1M', r'$=%s$ s \quad 1A' % sf(Tlong)), '1M+1A'),
    P(3, 4, r'該學生每 1.2 s 轉一圈。分別求桶底在最高點和最低點對水的力。', r'The student makes one revolution every 1.2 s. Find the force exerted by the base of the bucket on the water at the highest point and at the lowest point respectively.',
      ms(r'$\omega=\dfrac{2\pi}{1.2}=%s$ rad s$^{-1}$，$mr\omega^2=%s$ N \quad 1M' % (sf(w), sf(Fc)), r'最高點：$N=mr\omega^2-mg=%s$ N \quad 1A' % sf(Fc - m * G), r'最低點：$N=mr\omega^2+mg=%s$ N \quad 1A' % sf(Fc + m * G)),
      ms(r'$\omega=\dfrac{2\pi}{1.2}=%s$ rad s$^{-1}$, $mr\omega^2=%s$ N \quad 1M' % (sf(w), sf(Fc)), r'Highest point: $N=mr\omega^2-mg=%s$ N \quad 1A' % sf(Fc - m * G), r'Lowest point: $N=mr\omega^2+mg=%s$ N \quad 1A' % sf(Fc + m * G)), '1M+1A+1A'),
    P(2, 3, r'解釋為何水桶以勻速率轉動，桶底對水的力在最低點仍比在最高點大。', r'Explain why the force exerted by the base on the water is greater at the lowest point than at the highest point, even though the bucket moves at a constant speed.',
      ms(r'兩點所需的向心力相同（都是 $mr\omega^2$）。 \quad 1', r'在最高點，重量指向圓心，幫忙提供向心力；在最低點，重量背向圓心，桶底的力要先抵消重量再提供向心力，所以較大。 \quad 1'),
      ms(r'The centripetal force needed is the same at both points ($mr\omega^2$). \quad 1', r'At the top the weight points towards the centre and helps provide it; at the bottom the weight points away from the centre, so the base must balance the weight as well as provide the centripetal force, giving a larger force. \quad 1'), '1+1')])

# SQ16 U 形滑道（能量）
m, h, r = 50, 2.0, 3.5
v = math.sqrt(2 * G * h)
N = m * G + m * v ** 2 / r
SQ(2, r'一名滑板手（連滑板質量為 50 kg）由一條 U 形滑道的邊緣從靜止開始滑下，起點比滑道最低點高 2.0 m。滑道底部可視為半徑 3.5 m 的圓弧。略去摩擦及空氣阻力。' + GZ,
   r'A skateboarder (total mass with the skateboard 50 kg) starts from rest at the edge of a half-pipe, 2.0 m above the lowest point. The bottom of the half-pipe can be regarded as a circular arc of radius 3.5 m. Neglect friction and air resistance. ' + GE,
   [P(2, 3, r'求滑板手在最低點的速率。', r'Find the speed of the skateboarder at the lowest point.',
      ms(r'$\dfrac{1}{2}mv^2=mgh$，$v=\sqrt{2\times9.81\times2.0}$ \quad 1M', r'$=%s$ m s$^{-1}$ \quad 1A' % sf(v)),
      ms(r'$\dfrac{1}{2}mv^2=mgh$, $v=\sqrt{2\times9.81\times2.0}$ \quad 1M', r'$=%s$ m s$^{-1}$ \quad 1A' % sf(v)), '1M+1A'),
    P(2, 3, r'求滑道在最低點對滑板手的正向反作用力。', r'Find the normal reaction from the half-pipe on the skateboarder at the lowest point.',
      ms(r'$N=mg+\dfrac{mv^2}{r}=50\times9.81+\dfrac{50\times%s}{3.5}$ \quad 1M' % sf(v ** 2, 4), r'$=%s$ N \quad 1A' % sf(N)),
      ms(r'$N=mg+\dfrac{mv^2}{r}=50\times9.81+\dfrac{50\times%s}{3.5}$ \quad 1M' % sf(v ** 2, 4), r'$=%s$ N \quad 1A' % sf(N)), '1M+1A'),
    P(2, 3, r'另一條滑道的高度相同，但底部圓弧的半徑較大。預測滑板手在這滑道最低點受到的正向反作用力會較大、較小還是相同，並解釋。', r'Another half-pipe has the same height but a larger radius at the bottom. Predict whether the normal reaction on the skateboarder at the lowest point is larger, smaller or the same, and explain.',
      ms(r'較小。 \quad 1', r'高度相同，最低點的速率相同；$r$ 較大，所需向心力 $\dfrac{mv^2}{r}$ 較小，所以 $N=mg+\dfrac{mv^2}{r}$ 較小。 \quad 1'),
      ms(r'Smaller. \quad 1', r'With the same height the speed at the bottom is the same; with a larger $r$ the centripetal force $\dfrac{mv^2}{r}$ is smaller, so $N=mg+\dfrac{mv^2}{r}$ is smaller. \quad 1'), '1+1')])

# SQ17 拉力賽車越過山頂
m, r, v = 1150, 30.0, 15.0
vmax = math.sqrt(G * r)
N = m * G - m * v ** 2 / r
SQ(1, r'一輛拉力賽車駛過路面一個山頂，山頂可視為半徑 30 m 的圓弧，O 為圓心（圖 1）。賽車的質量為 1150 kg。' + GZ,
   r'A rally car passes over the crest of a hill. The crest can be regarded as a circular arc of radius 30 m with centre O (Figure 1). The mass of the car is 1150 kg. ' + GE,
   [P(2, 3, r'求賽車經過山頂時仍能保持與路面接觸的最高速率。', r'Find the maximum speed at which the car can pass the crest and still stay in contact with the road.',
      ms(r'$N=0$：$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times30}=%s$ m s$^{-1}$ \quad 1A' % sf(vmax)),
      ms(r'$N=0$: $mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times30}=%s$ m s$^{-1}$ \quad 1A' % sf(vmax)), '1M+1A'),
    P(2, 3, r'若賽車以高於 (a) 的速率經過山頂，會發生甚麼事？解釋你的答案。', r'What happens if the car passes the crest at a speed higher than the answer to (a)? Explain your answer.',
      ms(r'所需的向心力 $\dfrac{mv^2}{r}$ 大於重量，而路面只能向上推，不能把汽車拉向圓心。 \quad 1', r'重量不足以提供所需的向心力，賽車會離開路面（「飛起」）。 \quad 1'),
      ms(r'The centripetal force needed, $\dfrac{mv^2}{r}$, is greater than the weight, and the road can only push up; it cannot pull the car towards the centre. \quad 1', r'The weight is not enough to provide the centripetal force, so the car leaves the road ("takes off"). \quad 1'), '1+1'),
    P(2, 3, r'求賽車以 54 km h$^{-1}$ 經過山頂時路面對賽車的正向反作用力。', r'Find the normal reaction from the road on the car when it passes the crest at 54 km h$^{-1}$.',
      ms(r'$54$ km h$^{-1}=15$ m s$^{-1}$；$N=mg-\dfrac{mv^2}{r}=1150\times9.81-\dfrac{1150\times15^2}{30}$ \quad 1M', r'$=%s$ N \quad 1A' % sf(N)),
      ms(r'$54$ km h$^{-1}=15$ m s$^{-1}$; $N=mg-\dfrac{mv^2}{r}=1150\times9.81-\dfrac{1150\times15^2}{30}$ \quad 1M', r'$=%s$ N \quad 1A' % sf(N)), '1M+1A')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_hump, '30 m'))

# SQ18 過山車 A→B→C（能量＋頂底點）
m, hA, vA, hB, rB, hC, rC = 400, 30.0, 3.0, 2.0, 15.0, 18.0, 12.0
vB2 = vA ** 2 + 2 * G * (hA - hB)
NB = m * G + m * vB2 / rB
vC2 = vA ** 2 + 2 * G * (hA - hC)
vCmax = math.sqrt(G * rC)
SQ(3, r'圖 1 顯示一段過山車路軌。車廂（連乘客）的質量為 400 kg，以 3.0 m s$^{-1}$ 經過離地 30 m 的 A 點。B 是谷底，離地 2.0 m，該處路軌可視為半徑 15 m 的圓弧；C 是駝峰頂，離地 18 m，該處路軌可視為半徑 12 m 的圓弧。車廂在路軌上面行駛。略去摩擦及空氣阻力。' + GZ,
   r'Figure 1 shows part of a roller-coaster track. The car (with passengers) of mass 400 kg passes point A, 30 m above the ground, at 3.0 m s$^{-1}$. B is the bottom of a valley, 2.0 m above the ground, where the track can be regarded as a circular arc of radius 15 m. C is the top of a hump, 18 m above the ground, where the track can be regarded as a circular arc of radius 12 m. The car runs on top of the track. Neglect friction and air resistance. ' + GE,
   [P(2, 3, r'求車廂在 B 的速率。', r'Find the speed of the car at B.',
      ms(r'$\dfrac{1}{2}mv_B^2=\dfrac{1}{2}mv_A^2+mg(h_A-h_B)$，$v_B^2=3.0^2+2\times9.81\times28$ \quad 1M', r'$v_B=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(vB2))),
      ms(r'$\dfrac{1}{2}mv_B^2=\dfrac{1}{2}mv_A^2+mg(h_A-h_B)$, $v_B^2=3.0^2+2\times9.81\times28$ \quad 1M', r'$v_B=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(vB2))), '1M+1A'),
    P(2, 3, r'求路軌在 B 對車廂的正向反作用力。', r'Find the normal reaction from the track on the car at B.',
      ms(r'$N=mg+\dfrac{mv_B^2}{r}=400\times9.81+\dfrac{400\times%s}{15}$ \quad 1M' % sf(vB2, 4), r'$=%s$ N \quad 1A' % V(NB)),
      ms(r'$N=mg+\dfrac{mv_B^2}{r}=400\times9.81+\dfrac{400\times%s}{15}$ \quad 1M' % sf(vB2, 4), r'$=%s$ N \quad 1A' % V(NB)), '1M+1A'),
    P(3, 4, r'車廂到達 C 時是否仍能與路軌保持接觸？用計算支持你的答案。', r'Can the car stay in contact with the track when it reaches C? Support your answer with calculation.',
      ms(r'$v_C^2=3.0^2+2\times9.81\times(30-18)=%s$，$v_C=%s$ m s$^{-1}$ \quad 1M' % (sf(vC2), sf(math.sqrt(vC2))), r'在 C 保持接觸的最高速率 $=\sqrt{gr}=\sqrt{9.81\times12}=%s$ m s$^{-1}$ \quad 1A' % sf(vCmax), r'$v_C>%s$ m s$^{-1}$，所以不能（車廂會離開路軌，需要防脫輪扣住路軌）。 \quad 1' % sf(vCmax)),
      ms(r'$v_C^2=3.0^2+2\times9.81\times(30-18)=%s$, $v_C=%s$ m s$^{-1}$ \quad 1M' % (sf(vC2), sf(math.sqrt(vC2))), r'Maximum speed for contact at C $=\sqrt{gr}=\sqrt{9.81\times12}=%s$ m s$^{-1}$ \quad 1A' % sf(vCmax), r'$v_C>%s$ m s$^{-1}$, so it cannot (the car would leave the track unless extra wheels hold it onto the rail). \quad 1' % sf(vCmax)), '1M+1A+1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_coaster))

# SQ19 實驗：驗證 T = mg + mv^2/r
SQ(2, r'一名學生想用一個單擺驗證：擺錘經過最低點時，繩的張力 $T$ 與速率 $v$ 的關係為 $T=mg+\dfrac{mv^2}{r}$，其中 $m$ 是擺錘的質量，$r$ 是懸點至擺錘中心的距離。他有一個力感測器（接數據記錄器，掛在懸點）、一個光閘、一把米尺、一把游標卡尺及一個電子秤。',
   r'A student wants to use a pendulum to verify that, when the bob passes the lowest point, the tension $T$ in the string and the speed $v$ are related by $T=mg+\dfrac{mv^2}{r}$, where $m$ is the mass of the bob and $r$ is the distance from the point of suspension to the centre of the bob. He has a force sensor (connected to a data-logger and attached at the point of suspension), a light gate, a metre rule, a vernier caliper and an electronic balance.',
   [P(3, 5, r'描述實驗步驟。', r'Describe the procedure of the experiment.',
      ms(r'用電子秤量 $m$；用米尺（及游標卡尺量擺錘直徑 $d$）求 $r$。 \quad 1', r'把光閘放在最低點；把擺錘拉到某高度由靜止釋放，記錄光閘遮光時間 $t$ 及力感測器的最大讀數 $T$。 \quad 1', r'由不同高度釋放，重複實驗取得多組 $(v, T)$。 \quad 1'),
      ms(r'Measure $m$ with the balance; find $r$ with the metre rule (and the vernier caliper for the bob’s diameter $d$). \quad 1', r'Place the light gate at the lowest point; release the bob from rest at some height and record the time $t$ it blocks the light gate and the maximum reading $T$ of the force sensor. \quad 1', r'Release from different heights and repeat to get several sets of $(v, T)$. \quad 1'), '1+1+1'),
    P(1, 2, r'說明如何由量度得到 $v$。', r'State how $v$ is obtained from the measurements.',
      r'$v=\dfrac{d}{t}$（擺錘直徑除以遮光時間） \quad 1', r'$v=\dfrac{d}{t}$ (diameter of the bob divided by the time it blocks the light gate) \quad 1', '1'),
    P(2, 3, r'他以 $T$ 為縱軸、$v^2$ 為橫軸作圖。若關係式成立，線圖應是怎樣的？寫出線圖的斜率和縱軸截距。', r'He plots $T$ on the vertical axis against $v^2$ on the horizontal axis. If the relation holds, what should the graph be like? State the slope and the vertical intercept of the graph.',
      ms(r'一條（不經原點的）直線 \quad 1', r'斜率 $=\dfrac{m}{r}$，縱軸截距 $=mg$ \quad 1'),
      ms(r'A straight line (not through the origin) \quad 1', r'Slope $=\dfrac{m}{r}$, vertical intercept $=mg$ \quad 1'), '1+1')])

# SQ20 勻速率石塊：頂底張力、繩斷
m, r, v = 0.12, 0.60, 4.0
Fc = m * v ** 2 / r
SQ(2, r'一塊質量為 0.12 kg 的石繫於一條繩，在豎直平面上以勻速率 4.0 m s$^{-1}$ 作半徑 0.60 m 的圓周運動，O 為圓心（圖 1）。' + GZ,
   r'A stone of mass 0.12 kg tied to a string moves in a vertical circle of radius 0.60 m at a constant speed of 4.0 m s$^{-1}$, with centre O (Figure 1). ' + GE,
   [P(3, 4, r'分別求繩在最高點和最低點的張力。', r'Find the tension in the string at the highest point and at the lowest point respectively.',
      ms(r'$\dfrac{mv^2}{r}=\dfrac{0.12\times4.0^2}{0.60}=%s$ N \quad 1M' % sf(Fc), r'最高點：$T=%s-%s=%s$ N \quad 1A' % (sf(Fc), sf(m * G), sf(Fc - m * G)), r'最低點：$T=%s+%s=%s$ N \quad 1A' % (sf(Fc), sf(m * G), sf(Fc + m * G))),
      ms(r'$\dfrac{mv^2}{r}=\dfrac{0.12\times4.0^2}{0.60}=%s$ N \quad 1M' % sf(Fc), r'Highest point: $T=%s-%s=%s$ N \quad 1A' % (sf(Fc), sf(m * G), sf(Fc - m * G)), r'Lowest point: $T=%s+%s=%s$ N \quad 1A' % (sf(Fc), sf(m * G), sf(Fc + m * G))), '1M+1A+1A'),
    P(2, 3, r'若繩不斷加快轉動，繩最可能在哪一點斷？解釋你的答案。', r'If the stone is whirled faster and faster, at which point is the string most likely to break? Explain your answer.',
      ms(r'最低點。 \quad 1', r'在最低點，張力要抵消重量之外再提供向心力（$T=mg+\dfrac{mv^2}{r}$），所以張力最大。 \quad 1'),
      ms(r'At the lowest point. \quad 1', r'There the tension must balance the weight as well as provide the centripetal force ($T=mg+\dfrac{mv^2}{r}$), so the tension is the greatest. \quad 1'), '1+1'),
    P(2, 3, r'假設繩在石塊經過最高點時突然斷了。描述石塊隨後的運動。', r'Suppose the string suddenly breaks when the stone passes the highest point. Describe the subsequent motion of the stone.',
      ms(r'石塊以 4.0 m s$^{-1}$ 沿該點的切線方向（水平）飛出， \quad 1', r'之後只受重量作用，作拋體運動（沿拋物線下落）。 \quad 1'),
      ms(r'The stone moves off horizontally along the tangent at that point at 4.0 m s$^{-1}$, \quad 1', r'and then, acted on by its weight only, moves as a projectile (along a parabola). \quad 1'), '1+1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_string, ['top', 'bottom'], '0.60 m'))

# SQ21 碗底的彈珠
m, r, v = 0.020, 0.20, 0.90
N = m * G + m * v ** 2 / r
SQ(1, r'一粒質量為 0.020 kg 的彈珠在一個光滑的半球形碗內來回滾動。碗的內半徑為 0.20 m。彈珠經過碗底時的速率為 0.90 m s$^{-1}$。把彈珠當作質點。' + GZ,
   r'A marble of mass 0.020 kg rolls to and fro inside a smooth hemispherical bowl of inner radius 0.20 m. The speed of the marble at the bottom of the bowl is 0.90 m s$^{-1}$. Treat the marble as a particle. ' + GE,
   [P(2, 2, r'畫出彈珠在碗底時所受的力，並加以標示。', r'Draw and label the forces acting on the marble at the bottom of the bowl.',
      ms(r'重量 $mg$，豎直向下 \quad 1', r'碗的正向反作用力 $N$，豎直向上（比重量長） \quad 1'),
      ms(r'Weight $mg$, vertically downwards \quad 1', r'Normal reaction $N$ from the bowl, vertically upwards (longer than the weight) \quad 1'), '1+1'),
    P(2, 3, r'求碗在碗底對彈珠的正向反作用力。', r'Find the normal reaction from the bowl on the marble at the bottom.',
      ms(r'$N-mg=\dfrac{mv^2}{r}$，$N=0.020\times9.81+\dfrac{0.020\times0.90^2}{0.20}$ \quad 1M', r'$=%s$ N \quad 1A' % sf(N)),
      ms(r'$N-mg=\dfrac{mv^2}{r}$, $N=0.020\times9.81+\dfrac{0.020\times0.90^2}{0.20}$ \quad 1M', r'$=%s$ N \quad 1A' % sf(N)), '1M+1A'),
    P(1, 2, r'若彈珠靜止在碗底，碗對它的正向反作用力是多少？', r'If the marble is at rest at the bottom of the bowl, what is the normal reaction on it?',
      r'$N=mg=%s$ N \quad 1A' % sf(m * G), r'$N=mg=%s$ N \quad 1A' % sf(m * G), '1A')])

# SQ22 空中飛人（能量）
m, Lr, ang = 55, 4.0, 60
h = Lr * (1 - math.cos(math.radians(ang)))
v = math.sqrt(2 * G * h)
Tn = m * G + m * v ** 2 / Lr
SQ(2, r'一名質量為 55 kg 的空中飛人捉住一枝鞦韆橫桿，橫桿以兩條長 4.0 m 的繩吊着（繩長由懸點量至她的重心）。她由靜止開始擺動，起點時繩與豎直方向成 $60^\circ$（圖 1）。略去空氣阻力及繩和橫桿的質量。' + GZ,
   r'A trapeze artist of mass 55 kg holds a trapeze bar hung by two ropes of length 4.0 m (measured from the point of suspension to her centre of mass). She starts swinging from rest with the ropes at $60^\circ$ to the vertical (Figure 1). Neglect air resistance and the masses of the ropes and the bar. ' + GE,
   [P(2, 3, r'求她經過最低點時的速率。', r'Find her speed at the lowest point.',
      ms(r'$h=L(1-\cos60^\circ)=%s$ m；$\dfrac{1}{2}mv^2=mgh$ \quad 1M' % sf(h, 2), r'$v=\sqrt{2\times9.81\times%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(h, 2), sf(v))),
      ms(r'$h=L(1-\cos60^\circ)=%s$ m; $\dfrac{1}{2}mv^2=mgh$ \quad 1M' % sf(h, 2), r'$v=\sqrt{2\times9.81\times%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(h, 2), sf(v))), '1M+1A'),
    P(2, 3, r'求兩條繩在最低點的總張力。', r'Find the total tension in the two ropes at the lowest point.',
      ms(r'$T=mg+\dfrac{mv^2}{L}=55\times9.81+\dfrac{55\times%s}{4.0}$ \quad 1M' % sf(v ** 2, 4), r'$=%s$ N \quad 1A' % sf(Tn)),
      ms(r'$T=mg+\dfrac{mv^2}{L}=55\times9.81+\dfrac{55\times%s}{4.0}$ \quad 1M' % sf(v ** 2, 4), r'$=%s$ N \quad 1A' % sf(Tn)), '1M+1A'),
    P(2, 3, r'證明：只要起點時繩與豎直方向成 $60^\circ$，最低點的總張力必定是她重量的 2 倍，與繩長無關。', r'Show that, as long as the ropes start at $60^\circ$ to the vertical, the total tension at the lowest point is always twice her weight, whatever the length of the ropes.',
      ms(r'$v^2=2gL(1-\cos60^\circ)=gL$ \quad 1', r'$T=mg+\dfrac{m(gL)}{L}=2mg$，$L$ 被約去 \quad 1'),
      ms(r'$v^2=2gL(1-\cos60^\circ)=gL$ \quad 1', r'$T=mg+\dfrac{m(gL)}{L}=2mg$; $L$ cancels \quad 1'), '1+1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_swing, 60, '4.0 m', '$h$', None, True))

# SQ23 單槓大迴環（輕桿式，能量）
m, r, vt = 60, 1.2, 2.0
Fct = m * vt ** 2 / r
Ft = m * G - Fct
vb2 = vt ** 2 + 4 * G * r
Fb = m * G + m * vb2 / r
SQ(3, r'一名質量為 60 kg 的體操運動員在單槓上作「大迴環」，她的重心繞單槓作半徑 1.2 m 的豎直圓周運動，身體保持挺直。她的重心以 2.0 m s$^{-1}$ 經過最高點。把她當作位於重心的質點，並略去摩擦及空氣阻力。' + GZ,
   r'A gymnast of mass 60 kg performs a "giant swing" on a horizontal bar. Her centre of mass moves in a vertical circle of radius 1.2 m about the bar, with her body kept straight. Her centre of mass passes the highest point at 2.0 m s$^{-1}$. Treat her as a particle at her centre of mass and neglect friction and air resistance. ' + GE,
   [P(2, 3, r'求她在最高點所需的向心力，並與她的重量比較。', r'Find the centripetal force she needs at the highest point and compare it with her weight.',
      ms(r'$\dfrac{mv^2}{r}=\dfrac{60\times2.0^2}{1.2}=%s$ N \quad 1A' % sf(Fct), r'小於重量 $%s$ N \quad 1' % sf(m * G)),
      ms(r'$\dfrac{mv^2}{r}=\dfrac{60\times2.0^2}{1.2}=%s$ N \quad 1A' % sf(Fct), r'It is less than her weight $%s$ N. \quad 1' % sf(m * G)), '1A+1'),
    P(2, 3, r'求單槓在最高點經她的手臂對她的力，並寫出方向。', r'Find the force exerted by the bar on her (through her arms) at the highest point, and state its direction.',
      ms(r'$mg-F=\dfrac{mv^2}{r}$，$F=%s-%s=%s$ N \quad 1A' % (sf(m * G), sf(Fct), sf(Ft)), r'方向豎直向上（單槓向上撐着她） \quad 1'),
      ms(r'$mg-F=\dfrac{mv^2}{r}$, $F=%s-%s=%s$ N \quad 1A' % (sf(m * G), sf(Fct), sf(Ft)), r'Vertically upwards (the bar pushes her up) \quad 1'), '1A+1'),
    P(2, 3, r'求她的重心經過最低點時的速率。', r'Find the speed of her centre of mass at the lowest point.',
      ms(r'$\dfrac{1}{2}mv_b^2=\dfrac{1}{2}mv_t^2+mg(2r)$，$v_b^2=2.0^2+4\times9.81\times1.2$ \quad 1M', r'$v_b=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(vb2))),
      ms(r'$\dfrac{1}{2}mv_b^2=\dfrac{1}{2}mv_t^2+mg(2r)$, $v_b^2=2.0^2+4\times9.81\times1.2$ \quad 1M', r'$v_b=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(vb2))), '1M+1A'),
    P(2, 3, r'求單槓在最低點對她的力。', r'Find the force exerted by the bar on her at the lowest point.',
      ms(r'$F-mg=\dfrac{mv_b^2}{r}$，$F=%s+\dfrac{60\times%s}{1.2}$ \quad 1M' % (sf(m * G), sf(vb2, 4)), r'$=%s$ N（向上） \quad 1A' % sf(Fb)),
      ms(r'$F-mg=\dfrac{mv_b^2}{r}$, $F=%s+\dfrac{60\times%s}{1.2}$ \quad 1M' % (sf(m * G), sf(vb2, 4)), r'$=%s$ N (upwards) \quad 1A' % sf(Fb)), '1M+1A')])

# SQ24 數據表：駝峰上不同速率的 N
m24, r24 = 800, 20.0
vs = [0.0, 5.0, 10.0, 12.0]
Ns = [m24 * G - m24 * x ** 2 / r24 for x in vs]
Nstr = ['%d' % round(n) for n in Ns]
mm = Ns[0] / G
rr = mm * 100 / (Ns[0] - Ns[2])
v0 = math.sqrt(G * rr)
tz = tab([[r'速率 $v$ / m s$^{-1}$'] + [sf(x, 2) if x else '0' for x in vs], [r'正向反作用力 $N$ / N'] + Nstr], '|c|c|c|c|c|')
te = tab([[r'Speed $v$ / m s$^{-1}$'] + [sf(x, 2) if x else '0' for x in vs], [r'Normal reaction $N$ / N'] + Nstr], '|c|c|c|c|c|')
SQ(2, r'工程師用感應器量度一輛汽車以不同速率駛過一個駝峰最高點時，路面對汽車的正向反作用力 $N$。結果如下表。' + GZ,
   r'Engineers use sensors to measure the normal reaction $N$ from the road on a car when it passes the top of a hump at different speeds. The results are shown in the table below. ' + GE,
   [P(1, 2, r'求汽車的質量。', r'Find the mass of the car.',
      r'$v=0$ 時 $N=mg$：$m=\dfrac{%s}{9.81}=%s$ kg \quad 1A' % (Nstr[0], sf(mm)), r'When $v=0$, $N=mg$: $m=\dfrac{%s}{9.81}=%s$ kg \quad 1A' % (Nstr[0], sf(mm)), '1A'),
    P(2, 3, r'求駝峰頂部的曲率半徑。', r'Find the radius of curvature of the top of the hump.',
      ms(r'$mg-N=\dfrac{mv^2}{r}$：$%s-%s=\dfrac{%s\times10^2}{r}$ \quad 1M' % (Nstr[0], Nstr[2], sf(mm)), r'$r=%s$ m \quad 1A' % sf(rr)),
      ms(r'$mg-N=\dfrac{mv^2}{r}$: $%s-%s=\dfrac{%s\times10^2}{r}$ \quad 1M' % (Nstr[0], Nstr[2], sf(mm)), r'$r=%s$ m \quad 1A' % sf(rr)), '1M+1A'),
    P(2, 3, r'預測汽車以甚麼速率駛過駝峰頂部時，$N$ 會變成零。', r'Predict the speed at which $N$ becomes zero at the top of the hump.',
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(rr), sf(v0))),
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(rr), sf(v0))), '1M+1A'),
    P(1, 2, r'解釋為何速率越高，$N$ 越小。', r'Explain why $N$ is smaller at a higher speed.',
      r'速率越高，所需向心力 $\dfrac{mv^2}{r}$ 越大；$N=mg-\dfrac{mv^2}{r}$，所以 $N$ 越小。 \quad 1', r'A higher speed needs a larger centripetal force $\dfrac{mv^2}{r}$; since $N=mg-\dfrac{mv^2}{r}$, $N$ is smaller. \quad 1', '1')],
   fig_zh=tz, fig_en=te)

# SQ25 過山車防脫輪
m, r, v = 500, 9.5, 5.0
vmin = math.sqrt(G * r)
Fc = m * v ** 2 / r
Fup = m * G - Fc
SQ(2, r'過山車路軌上有一個半徑 9.5 m 的豎直圓環，P 和 Q 分別是圓環的最高點和最低點（圖 1）。車廂（連乘客）的質量為 500 kg。車廂裝有扣住路軌的防脫輪，路軌可以向上拉住車廂。' + GZ,
   r'A roller-coaster track has a vertical loop of radius 9.5 m. P and Q are the highest and lowest points of the loop respectively (Figure 1). The mass of the car (with passengers) is 500 kg. The car has up-stop wheels that lock onto the rail, so the rail can pull the car upwards. ' + GE,
   [P(2, 3, r'若沒有防脫輪，求車廂在 P 不會脫離路軌的最低速率。', r'Without the up-stop wheels, find the minimum speed of the car at P for it not to leave the track.',
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times9.5}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin)),
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times9.5}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin)), '1M+1A'),
    P(3, 4, r'某次車廂只以 5.0 m s$^{-1}$ 經過 P。求路軌經防脫輪對車廂的力的量值，並寫出方向。', r'On one occasion the car passes P at only 5.0 m s$^{-1}$. Find the magnitude of the force exerted by the rail on the car through the up-stop wheels, and state its direction.',
      ms(r'所需向心力 $\dfrac{mv^2}{r}=\dfrac{500\times5.0^2}{9.5}=%s$ N，小於 $mg=%s$ N \quad 1M' % (sf(Fc), sf(m * G)), r'$mg-F=\dfrac{mv^2}{r}$，$F=%s$ N \quad 1A' % sf(Fup), r'方向豎直向上（背向圓心） \quad 1'),
      ms(r'Centripetal force needed $\dfrac{mv^2}{r}=\dfrac{500\times5.0^2}{9.5}=%s$ N, less than $mg=%s$ N \quad 1M' % (sf(Fc), sf(m * G)), r'$mg-F=\dfrac{mv^2}{r}$, $F=%s$ N \quad 1A' % sf(Fup), r'Vertically upwards (away from the centre) \quad 1'), '1M+1A+1'),
    P(1, 2, r'說明防脫輪在這情況下的作用。', r'State the function of the up-stop wheels in this situation.',
      r'重量大於所需向心力，車廂本會離開路軌跌下；防脫輪讓路軌向上拉住車廂，使它仍沿圓環運動。 \quad 1', r'The weight exceeds the centripetal force needed, so the car would fall off the track; the up-stop wheels let the rail pull the car up so it keeps moving along the loop. \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_loop, '9.5 m'))

# SQ26 貨車駛過凹陷路面
m, r, v, Nmax = 8000, 50.0, 15.0, 1.2e5
N = m * G + m * v ** 2 / r
vmax = math.sqrt((Nmax - m * G) * r / m)
SQ(1, r'一輛質量為 8000 kg 的貨車駛過一段凹陷路面的最低點，該處路面可視為半徑 50 m 的圓弧，O 為圓心（圖 1）。' + GZ,
   r'A lorry of mass 8000 kg passes the lowest point of a dip in the road. The road there can be regarded as a circular arc of radius 50 m with centre O (Figure 1). ' + GE,
   [P(2, 3, r'貨車以 15 m s$^{-1}$ 經過最低點。求路面對貨車的正向反作用力。', r'The lorry passes the lowest point at 15 m s$^{-1}$. Find the normal reaction from the road on the lorry.',
      ms(r'$N-mg=\dfrac{mv^2}{r}$，$N=8000\times9.81+\dfrac{8000\times15^2}{50}$ \quad 1M', r'$=%s$ N \quad 1A' % V(N)),
      ms(r'$N-mg=\dfrac{mv^2}{r}$, $N=8000\times9.81+\dfrac{8000\times15^2}{50}$ \quad 1M', r'$=%s$ N \quad 1A' % V(N)), '1M+1A'),
    P(2, 3, r'該段路面最多只能承受 $1.2\times10^{5}$ N 的正向力。求貨車經過最低點的最高速率。', r'The road there can withstand a normal force of at most $1.2\times10^{5}$ N. Find the maximum speed of the lorry at the lowest point.',
      ms(r'$1.2\times10^{5}-8000\times9.81=\dfrac{8000v^2}{50}$ \quad 1M', r'$v=%s$ m s$^{-1}$ \quad 1A' % sf(vmax)),
      ms(r'$1.2\times10^{5}-8000\times9.81=\dfrac{8000v^2}{50}$ \quad 1M', r'$v=%s$ m s$^{-1}$ \quad 1A' % sf(vmax)), '1M+1A'),
    P(1, 2, r'貨車司機在最低點感到自己變重了。簡單解釋。', r'The lorry driver feels heavier at the lowest point. Briefly explain.',
      r'合力要向上指向圓心，座位向上的力大於他的重量。 \quad 1', r'The net force must point upwards to the centre, so the upward force from the seat is greater than his weight. \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_hump, '50 m', 'dip'))

# SQ27 由水平釋放：T = 3mg
m, Lr = 0.30, 0.80
v = math.sqrt(2 * G * Lr)
Tn = m * G + m * v ** 2 / Lr
SQ(3, r'一個質量為 0.30 kg 的小球繫於一條長 0.80 m 的輕繩，繩的另一端固定於 O 點。把小球拉至與 O 同一水平而繩拉直，然後由靜止釋放小球。略去空氣阻力。' + GZ,
   r'A small ball of mass 0.30 kg is tied to a light string of length 0.80 m whose other end is fixed at point O. The ball is pulled to the same level as O with the string taut, and then released from rest. Neglect air resistance. ' + GE,
   [P(2, 3, r'求小球經過最低點時的速率。', r'Find the speed of the ball at the lowest point.',
      ms(r'$\dfrac{1}{2}mv^2=mgL$，$v=\sqrt{2\times9.81\times0.80}$ \quad 1M', r'$=%s$ m s$^{-1}$ \quad 1A' % sf(v)),
      ms(r'$\dfrac{1}{2}mv^2=mgL$, $v=\sqrt{2\times9.81\times0.80}$ \quad 1M', r'$=%s$ m s$^{-1}$ \quad 1A' % sf(v)), '1M+1A'),
    P(2, 3, r'求小球經過最低點時繩的張力。', r'Find the tension in the string when the ball passes the lowest point.',
      ms(r'$T=mg+\dfrac{mv^2}{L}=0.30\times9.81+\dfrac{0.30\times%s}{0.80}$ \quad 1M' % sf(v ** 2, 4), r'$=%s$ N \quad 1A' % sf(Tn)),
      ms(r'$T=mg+\dfrac{mv^2}{L}=0.30\times9.81+\dfrac{0.30\times%s}{0.80}$ \quad 1M' % sf(v ** 2, 4), r'$=%s$ N \quad 1A' % sf(Tn)), '1M+1A'),
    P(2, 3, r'證明最低點的張力等於 $3mg$。', r'Show that the tension at the lowest point equals $3mg$.',
      ms(r'$v^2=2gL$，所以 $\dfrac{mv^2}{L}=2mg$ \quad 1', r'$T=mg+2mg=3mg$ \quad 1'),
      ms(r'$v^2=2gL$, so $\dfrac{mv^2}{L}=2mg$ \quad 1', r'$T=mg+2mg=3mg$ \quad 1'), '1+1'),
    P(1, 2, r'若改用一條長 1.6 m 的輕繩重做實驗，最低點的張力會怎樣改變？', r'If the experiment is repeated with a light string of length 1.6 m, how does the tension at the lowest point change?',
      r'不變（仍是 $3mg$，與繩長無關）。 \quad 1', r'It is unchanged (still $3mg$, independent of the length). \quad 1', '1')])

# SQ28 特技飛機翻圈頂點
m, r, v = 65, 500.0, 90.0
v0 = math.sqrt(G * r)
N = m * v ** 2 / r - m * G
SQ(2, r'一架特技飛機在豎直平面上作半徑 500 m 的翻圈飛行。機師的質量為 65 kg。飛機經過圓圈最高點時，機師頭向下。' + GZ,
   r'A stunt aircraft flies a vertical loop of radius 500 m. The mass of the pilot is 65 kg. When the aircraft passes the top of the loop, the pilot is upside down. ' + GE,
   [P(2, 3, r'求飛機在最高點的速率，使機師剛好不受座位或安全帶的力。', r'Find the speed of the aircraft at the top so that the pilot is just not acted on by any force from the seat or seat belt.',
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times500}=%s$ m s$^{-1}$ \quad 1A' % sf(v0)),
      ms(r'$mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{9.81\times500}=%s$ m s$^{-1}$ \quad 1A' % sf(v0)), '1M+1A'),
    P(2, 3, r'若飛機以 90 m s$^{-1}$ 經過最高點，求座位對機師的力的量值及方向。', r'If the aircraft passes the top at 90 m s$^{-1}$, find the magnitude and direction of the force exerted by the seat on the pilot.',
      ms(r'$N+mg=\dfrac{mv^2}{r}$，$N=\dfrac{65\times90^2}{500}-65\times9.81=%s$ N \quad 1A' % sf(N), r'方向豎直向下（指向圓心） \quad 1'),
      ms(r'$N+mg=\dfrac{mv^2}{r}$, $N=\dfrac{65\times90^2}{500}-65\times9.81=%s$ N \quad 1A' % sf(N), r'Vertically downwards (towards the centre) \quad 1'), '1A+1'),
    P(2, 3, r'若飛機只以 60 m s$^{-1}$ 經過最高點，解釋為何機師必須扣上安全帶。', r'If the aircraft passes the top at only 60 m s$^{-1}$, explain why the pilot must wear a seat belt.',
      ms(r'所需向心力 $\dfrac{mv^2}{r}$ 小於重量（速率低於 (a) 的答案）。 \quad 1', r'座位不能拉住機師，機師會離開座位向下跌；要靠安全帶向上拉住他。 \quad 1'),
      ms(r'The centripetal force needed, $\dfrac{mv^2}{r}$, is less than the weight (the speed is below the answer to (a)). \quad 1', r'The seat cannot pull the pilot, so he would fall away from the seat; the seat belt must pull him upwards. \quad 1'), '1+1')])

# SQ29 拱橋概念
m, N0 = 1000, 7000.0
Fc0 = m * G - N0
SQ(1, r'一輛質量為 1000 kg 的汽車以勻速率駛過一條拱橋，P 是橋頂，O 是拱橋圓弧的圓心（圖 1）。汽車在 P 時，橋面對汽車的正向反作用力為 7000 N。' + GZ,
   r'A car of mass 1000 kg passes over a hump-backed bridge at a constant speed. P is the top of the bridge and O is the centre of the arc of the bridge (Figure 1). At P, the normal reaction from the bridge on the car is 7000 N. ' + GE,
   [P(1, 1, r'寫出汽車在 P 時的加速度方向。', r'State the direction of the acceleration of the car at P.',
      r'豎直向下（指向 O） \quad 1', r'Vertically downwards (towards O) \quad 1', '1'),
    P(2, 3, r'求汽車在 P 時所受的合力。', r'Find the net force on the car at P.',
      ms(r'合力 $=mg-N=1000\times9.81-7000$ \quad 1M', r'$=%s$ N（向下） \quad 1A' % sf(Fc0)),
      ms(r'Net force $=mg-N=1000\times9.81-7000$ \quad 1M', r'$=%s$ N (downwards) \quad 1A' % sf(Fc0)), '1M+1A'),
    P(2, 3, r'若汽車的速率加倍，它在 P 時還能保持與橋面接觸嗎？解釋你的答案。', r'If the speed of the car is doubled, can it still stay in contact with the bridge at P? Explain your answer.',
      ms(r'所需向心力變為 4 倍：$4\times%s=%s$ N \quad 1' % (sf(Fc0), sf(4 * Fc0)), r'大於重量 %s N，重量不足以提供向心力，所以不能（汽車會離開橋面）。 \quad 1' % sf(m * G)),
      ms(r'The centripetal force needed becomes 4 times: $4\times%s=%s$ N \quad 1' % (sf(Fc0), sf(4 * Fc0)), r'This is greater than the weight %s N, so the weight cannot provide it; the car cannot stay in contact (it leaves the bridge). \quad 1' % sf(m * G)), '1+1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(f_hump, '$r$', 'hump', 'P'))

# SQ30 機械臂（輕桿）
m, r, w = 3.0, 1.5, 2.0
Fc = m * w ** 2 * r
w0 = math.sqrt(G / r)
SQ(2, r'工廠的一枝機械臂抓住一件質量為 3.0 kg 的物件，令物件在豎直平面上以勻角速率 2.0 rad s$^{-1}$ 作半徑 1.5 m 的圓周運動。機械臂可以向物件施加拉力或推力。' + GZ,
   r'A robotic arm in a factory holds an object of mass 3.0 kg and moves it in a vertical circle of radius 1.5 m at a constant angular speed of 2.0 rad s$^{-1}$. The arm can exert either a pull or a push on the object. ' + GE,
   [P(1, 2, r'求物件所需的向心力。', r'Find the centripetal force needed by the object.',
      r'$mr\omega^2=3.0\times1.5\times2.0^2=%s$ N \quad 1A' % sf(Fc), r'$mr\omega^2=3.0\times1.5\times2.0^2=%s$ N \quad 1A' % sf(Fc), '1A'),
    P(2, 3, r'求機械臂在最高點對物件的力的量值及方向。', r'Find the magnitude and direction of the force exerted by the arm on the object at the highest point.',
      ms(r'$mg=%s$ N 大於所需向心力；$mg-F=mr\omega^2$，$F=%s$ N \quad 1A' % (sf(m * G), sf(m * G - Fc)), r'向上（推力） \quad 1'),
      ms(r'$mg=%s$ N exceeds the centripetal force needed; $mg-F=mr\omega^2$, $F=%s$ N \quad 1A' % (sf(m * G), sf(m * G - Fc)), r'Upwards (a push) \quad 1'), '1A+1'),
    P(2, 3, r'求機械臂在最低點對物件的力的量值及方向。', r'Find the magnitude and direction of the force exerted by the arm on the object at the lowest point.',
      ms(r'$F-mg=mr\omega^2$，$F=%s$ N \quad 1A' % sf(m * G + Fc), r'向上（拉力，指向圓心） \quad 1'),
      ms(r'$F-mg=mr\omega^2$, $F=%s$ N \quad 1A' % sf(m * G + Fc), r'Upwards (a pull, towards the centre) \quad 1'), '1A+1'),
    P(2, 3, r'角速率要增至多少，機械臂在最高點對物件的力才會是零？', r'To what value must the angular speed be increased so that the arm exerts no force on the object at the highest point?',
      ms(r'$mg=mr\omega^2$ \quad 1M', r'$\omega=\sqrt{\dfrac{9.81}{1.5}}=%s$ rad s$^{-1}$ \quad 1A' % sf(w0)),
      ms(r'$mg=mr\omega^2$ \quad 1M', r'$\omega=\sqrt{\dfrac{9.81}{1.5}}=%s$ rad s$^{-1}$ \quad 1A' % sf(w0)), '1M+1A')])


# =====================================================================
#                              S（20 題）
# =====================================================================

def S2(diff, zh, en, step_zh, step_en, res, unit, marks=2, lines=3, n=3):
    """兩分：1M（列式）+1A（答案）。"""
    rz = r'$=%s$ %s \quad 1A' % (V(res, n), unit)
    S(diff, marks, lines, zh + GZ, en + ' ' + GE, ms(step_zh + r' \quad 1M', rz), ms(step_en + r' \quad 1M', rz))
    return res


# S1
S_chk = []
r = 4.5
S_chk.append(S2(1, r'一條玩具過山車路軌上有一個半徑 4.5 m 的豎直圓環。求車廂在圓環內側經過最高點而不脫離路軌的最低速率。',
                r'A roller-coaster track has a vertical loop of radius 4.5 m. Find the minimum speed of the car at the top of the loop, running on the inside, for it not to leave the track.',
                r'$mg=\dfrac{mv^2}{r}$，$v=\sqrt{9.81\times4.5}$', r'$mg=\dfrac{mv^2}{r}$, $v=\sqrt{9.81\times4.5}$', math.sqrt(G * r), MS))
# S2
m, r, v = 1300, 50.0, 14.0
S_chk.append(S2(1, r'一輛質量為 1300 kg 的汽車以 14 m s$^{-1}$ 駛過一個駝峰的最高點，駝峰頂部可視為半徑 50 m 的圓弧。求路面對汽車的正向反作用力。',
                r'A car of mass 1300 kg passes the top of a hump at 14 m s$^{-1}$. The top of the hump can be regarded as a circular arc of radius 50 m. Find the normal reaction from the road on the car.',
                r'$N=mg-\dfrac{mv^2}{r}=1300\times9.81-\dfrac{1300\times14^2}{50}$', r'$N=mg-\dfrac{mv^2}{r}=1300\times9.81-\dfrac{1300\times14^2}{50}$', m * G - m * v ** 2 / r, 'N'))
# S3
m, r, v = 0.18, 0.70, 3.0
S_chk.append(S2(1, r'一個質量為 0.18 kg 的小球繫於一條長 0.70 m 的輕繩，在豎直平面上作圓周運動。小球以 3.0 m s$^{-1}$ 經過最低點。求此時繩的張力。',
                r'A small ball of mass 0.18 kg tied to a light string of length 0.70 m moves in a vertical circle. It passes the lowest point at 3.0 m s$^{-1}$. Find the tension in the string at this moment.',
                r'$T=mg+\dfrac{mv^2}{r}=0.18\times9.81+\dfrac{0.18\times3.0^2}{0.70}$', r'$T=mg+\dfrac{mv^2}{r}=0.18\times9.81+\dfrac{0.18\times3.0^2}{0.70}$', m * G + m * v ** 2 / r, 'N'))
# S4
r = 0.55
S_chk.append(S2(1, r'一名小孩在豎直平面上揮動一個盛水的小膠桶，水作半徑 0.55 m 的圓周運動。求水在最高點不會瀉出的最低速率。',
                r'A child swings a small plastic bucket of water in a vertical circle. The water moves in a circle of radius 0.55 m. Find the minimum speed at the highest point for the water not to spill.',
                r'$mg=\dfrac{mv^2}{r}$，$v=\sqrt{9.81\times0.55}$', r'$mg=\dfrac{mv^2}{r}$, $v=\sqrt{9.81\times0.55}$', math.sqrt(G * r), MS))
# S5
m, r, v = 40, 12.0, 2.0
S_chk.append(S2(1, r'一個半徑為 12 m 的摩天輪以勻速率轉動，乘客的速率為 2.0 m s$^{-1}$。求座位對一名質量為 40 kg 的乘客在最高點的力。',
                r'A Ferris wheel of radius 12 m rotates at a constant speed; the speed of the passengers is 2.0 m s$^{-1}$. Find the force exerted by the seat on a passenger of mass 40 kg at the highest point.',
                r'$N=mg-\dfrac{mv^2}{r}=40\times9.81-\dfrac{40\times2.0^2}{12}$', r'$N=mg-\dfrac{mv^2}{r}=40\times9.81-\dfrac{40\times2.0^2}{12}$', m * G - m * v ** 2 / r, 'N'))
# S6
m, r, v = 12000, 60.0, 10.0
S_chk.append(S2(1, r'一輛質量為 12000 kg 的巴士以 10 m s$^{-1}$ 駛過一段凹陷路面的最低點，該處路面可視為半徑 60 m 的圓弧。求路面對巴士的正向反作用力。',
                r'A bus of mass 12000 kg passes the lowest point of a dip in the road at 10 m s$^{-1}$. The road there can be regarded as a circular arc of radius 60 m. Find the normal reaction from the road on the bus.',
                r'$N=mg+\dfrac{mv^2}{r}=12000\times9.81+\dfrac{12000\times10^2}{60}$', r'$N=mg+\dfrac{mv^2}{r}=12000\times9.81+\dfrac{12000\times10^2}{60}$', m * G + m * v ** 2 / r, 'N'))
# S7
r = 60.0
v = math.sqrt(G * r)
rz = ms(r'$mg=\dfrac{mv^2}{r}$，$v=\sqrt{9.81\times60}=%s$ m s$^{-1}$ \quad 1M+1A' % sf(v), r'$=%s\times3.6=%s$ km h$^{-1}$ \quad 1A' % (sf(v), sf(v * 3.6)))
re = ms(r'$mg=\dfrac{mv^2}{r}$, $v=\sqrt{9.81\times60}=%s$ m s$^{-1}$ \quad 1M+1A' % sf(v), r'$=%s\times3.6=%s$ km h$^{-1}$ \quad 1A' % (sf(v), sf(v * 3.6)))
S(2, 3, 3, r'一條郊區道路上有一個山丘，山頂可視為半徑 60 m 的圓弧。求汽車駛過山頂而不離開路面的最高速率，答案以 km h$^{-1}$ 表示。' + GZ,
  r'A country road goes over a hill whose top can be regarded as a circular arc of radius 60 m. Find the maximum speed at which a car can pass over the top without leaving the road. Give the answer in km h$^{-1}$. ' + GE, rz, re)
S_chk.append(v * 3.6)
# S8
m, r, Ns = 64, 7.0, 300.0
v = math.sqrt((Ns + m * G) * r / m)
S_chk.append(S2(2, r'一名質量為 64 kg 的乘客隨過山車車廂經過一個半徑 7.0 m 的豎直圓環的最高點，此時座位對他的力為 300 N，方向向下。求車廂在最高點的速率。',
                r'A passenger of mass 64 kg in a roller-coaster car passes the top of a vertical loop of radius 7.0 m. At that moment the seat exerts a downward force of 300 N on him. Find the speed of the car at the top.',
                r'$N+mg=\dfrac{mv^2}{r}$：$300+64\times9.81=\dfrac{64v^2}{7.0}$', r'$N+mg=\dfrac{mv^2}{r}$: $300+64\times9.81=\dfrac{64v^2}{7.0}$', v, MS))
# S9
r = 350.0
v = math.sqrt(3 * G * r)
S_chk.append(S2(2, r'一架飛機沿半徑 350 m 的豎直圓弧俯衝後拉起。在圓弧最低點，座位對機師的力是機師重量的 4 倍。求飛機在最低點的速率。',
                r'An aircraft pulls out of a dive along a vertical circular arc of radius 350 m. At the lowest point the force exerted by the seat on the pilot is 4 times the pilot’s weight. Find the speed of the aircraft at the lowest point.',
                r'$4mg-mg=\dfrac{mv^2}{r}$，$v=\sqrt{3\times9.81\times350}$', r'$4mg-mg=\dfrac{mv^2}{r}$, $v=\sqrt{3\times9.81\times350}$', v, MS))
# S10
m, T1 = 0.25, 3.0
S_chk.append(S2(2, r'一個質量為 0.25 kg 的小球繫於輕繩，在豎直平面上以勻速率作圓周運動。繩在最高點的張力為 3.0 N。求繩在最低點的張力。',
                r'A small ball of mass 0.25 kg tied to a light string moves in a vertical circle at a constant speed. The tension in the string at the highest point is 3.0 N. Find the tension at the lowest point.',
                r'$\dfrac{mv^2}{r}$ 相同：$T_2=T_1+2mg=3.0+2\times0.25\times9.81$', r'$\dfrac{mv^2}{r}$ is the same: $T_2=T_1+2mg=3.0+2\times0.25\times9.81$', T1 + 2 * m * G, 'N'))
# S11
m, r, n = 0.90, 0.60, 50
w = n * 2 * math.pi / 60
N = m * w ** 2 * r - m * G
rz = ms(r'$\omega=\dfrac{50\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M' % sf(w), r'$N=mr\omega^2-mg=0.90\times0.60\times%s^2-0.90\times9.81$ \quad 1M' % sf(w), r'$=%s$ N \quad 1A' % sf(N))
re = ms(r'$\omega=\dfrac{50\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M' % sf(w), r'$N=mr\omega^2-mg=0.90\times0.60\times%s^2-0.90\times9.81$ \quad 1M' % sf(w), r'$=%s$ N \quad 1A' % sf(N))
S(2, 3, 4, r'一桶水在豎直平面上以每分鐘 50 圈的勻速率轉動，水作半徑 0.60 m 的圓周運動。桶中水的質量為 0.90 kg。求桶底在最高點對水的力。' + GZ,
  r'A bucket of water is swung in a vertical circle at a constant rate of 50 revolutions per minute. The water moves in a circle of radius 0.60 m and its mass is 0.90 kg. Find the force exerted by the base of the bucket on the water at the highest point. ' + GE, rz, re)
S_chk.append(N)
# S12
m, Lr, h = 0.50, 1.2, 0.35
v2 = 2 * G * h
Tn = m * G + m * v2 / Lr
rz = ms(r'$v^2=2gh=2\times9.81\times0.35=%s$ m$^2$ s$^{-2}$ \quad 1M' % sf(v2), r'$T=mg+\dfrac{mv^2}{L}=0.50\times9.81+\dfrac{0.50\times%s}{1.2}$ \quad 1M' % sf(v2), r'$=%s$ N \quad 1A' % sf(Tn))
re = ms(r'$v^2=2gh=2\times9.81\times0.35=%s$ m$^2$ s$^{-2}$ \quad 1M' % sf(v2), r'$T=mg+\dfrac{mv^2}{L}=0.50\times9.81+\dfrac{0.50\times%s}{1.2}$ \quad 1M' % sf(v2), r'$=%s$ N \quad 1A' % sf(Tn))
S(2, 3, 4, r'一個質量為 0.50 kg 的擺錘繫於一條長 1.2 m 的輕繩。擺錘由比最低點高 0.35 m 的位置從靜止釋放。略去空氣阻力，求擺錘經過最低點時繩的張力。' + GZ,
  r'A pendulum bob of mass 0.50 kg is tied to a light string of length 1.2 m. The bob is released from rest at a point 0.35 m above its lowest point. Neglecting air resistance, find the tension in the string when the bob passes the lowest point. ' + GE, rz, re)
S_chk.append(Tn)
# S13
r = 32.0
S_chk.append(S2(2, r'一輛汽車駛過一個駝峰的最高點，駝峰頂部可視為半徑 32 m 的圓弧。此時路面對汽車的正向反作用力是汽車重量的 70\%。求汽車的速率。',
                r'A car passes the top of a hump which can be regarded as a circular arc of radius 32 m. At that moment the normal reaction from the road on the car is 70\% of its weight. Find the speed of the car.',
                r'$mg-0.70mg=\dfrac{mv^2}{r}$，$v=\sqrt{0.30\times9.81\times32}$', r'$mg-0.70mg=\dfrac{mv^2}{r}$, $v=\sqrt{0.30\times9.81\times32}$', math.sqrt(0.3 * G * r), MS))
# S14
r = 20.0
S_chk.append(S2(2, r'一段凹陷路面的最低點可視為半徑 20 m 的圓弧。為免避震系統損壞，路面對汽車的正向反作用力不可超過汽車重量的 1.5 倍。求汽車經過最低點的最高速率。',
                r'The lowest point of a dip in the road can be regarded as a circular arc of radius 20 m. To avoid damage to the suspension, the normal reaction from the road on a car must not exceed 1.5 times the car’s weight. Find the maximum speed of a car at the lowest point.',
                r'$1.5mg-mg=\dfrac{mv^2}{r}$，$v=\sqrt{0.5\times9.81\times20}$', r'$1.5mg-mg=\dfrac{mv^2}{r}$, $v=\sqrt{0.5\times9.81\times20}$', math.sqrt(0.5 * G * r), MS))
# S15
r, vt = 5.0, 10.0
S_chk.append(S2(2, r'一卡過山車車廂以 10 m s$^{-1}$ 經過一個半徑 5.0 m 的豎直圓環的最高點。略去摩擦及空氣阻力，求車廂到達圓環最低點時的速率。',
                r'A roller-coaster car passes the top of a vertical loop of radius 5.0 m at 10 m s$^{-1}$. Neglecting friction and air resistance, find the speed of the car when it reaches the lowest point of the loop.',
                r'$\dfrac{1}{2}mv_b^2=\dfrac{1}{2}mv_t^2+mg(2r)$，$v_b=\sqrt{10^2+4\times9.81\times5.0}$', r'$\dfrac{1}{2}mv_b^2=\dfrac{1}{2}mv_t^2+mg(2r)$, $v_b=\sqrt{10^2+4\times9.81\times5.0}$', math.sqrt(vt ** 2 + 4 * G * r), MS))
# S16
v, r = 4.0, 0.80
ratio = (v ** 2 / r + G) / (v ** 2 / r - G)
rz = ms(r'最高點 $N_1=m\left(\dfrac{v^2}{r}-g\right)=m(%s)$；最低點 $N_2=m\left(\dfrac{v^2}{r}+g\right)=m(%s)$ \quad 1M' % (sf(v ** 2 / r - G), sf(v ** 2 / r + G)), r'$\dfrac{N_2}{N_1}=%s$ \quad 1A' % sf(ratio))
re = ms(r'Top: $N_1=m\left(\dfrac{v^2}{r}-g\right)=m(%s)$; bottom: $N_2=m\left(\dfrac{v^2}{r}+g\right)=m(%s)$ \quad 1M' % (sf(v ** 2 / r - G), sf(v ** 2 / r + G)), r'$\dfrac{N_2}{N_1}=%s$ \quad 1A' % sf(ratio))
S(2, 2, 3, r'一桶水在豎直平面上以勻速率 4.0 m s$^{-1}$ 作半徑 0.80 m 的圓周運動。求桶底在最低點對水的力與在最高點對水的力之比。' + GZ,
  r'A bucket of water moves in a vertical circle of radius 0.80 m at a constant speed of 4.0 m s$^{-1}$. Find the ratio of the force exerted by the base on the water at the lowest point to that at the highest point. ' + GE, rz, re)
S_chk.append(ratio)
# S17
r = 0.75
v = math.sqrt(2 * G * r)
rz = ms(r'$T+mg=\dfrac{mv^2}{r}$，$T=mg$：$2mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{2\times9.81\times0.75}=%s$ m s$^{-1}$ \quad 1A' % sf(v))
re = ms(r'$T+mg=\dfrac{mv^2}{r}$ with $T=mg$: $2mg=\dfrac{mv^2}{r}$ \quad 1M', r'$v=\sqrt{2\times9.81\times0.75}=%s$ m s$^{-1}$ \quad 1A' % sf(v))
S(3, 2, 3, r'一個小球繫於一條長 0.75 m 的輕繩，在豎直平面上作圓周運動。小球經過最高點時，繩的張力剛好等於小球的重量。求小球在最高點的速率。' + GZ,
  r'A small ball tied to a light string of length 0.75 m moves in a vertical circle. When the ball passes the highest point, the tension in the string is exactly equal to the weight of the ball. Find the speed of the ball at the highest point. ' + GE, rz, re)
S_chk.append(v)
# S18
v = 20.0
r = v ** 2 / (0.6 * G)
rz = ms(r'$N=0.40mg$：$mg-0.40mg=\dfrac{mv^2}{r}$ \quad 1M', r'$r=\dfrac{20^2}{0.60\times9.81}=%s$ m \quad 1A' % sf(r))
re = ms(r'$N=0.40mg$: $mg-0.40mg=\dfrac{mv^2}{r}$ \quad 1M', r'$r=\dfrac{20^2}{0.60\times9.81}=%s$ m \quad 1A' % sf(r))
S(3, 2, 3, r'一名乘客坐在汽車座位上的磅秤上。汽車以 20 m s$^{-1}$ 駛過一個駝峰的最高點時，磅秤的讀數降至汽車靜止時的 40\%。求駝峰頂部的曲率半徑。' + GZ,
  r'A passenger sits on a weighing scale on a car seat. When the car passes the top of a hump at 20 m s$^{-1}$, the reading of the scale drops to 40\% of its reading when the car is at rest. Find the radius of curvature of the top of the hump. ' + GE, rz, re)
S_chk.append(r)
# S19
m, h, r = 0.10, 1.2, 0.40
vt2 = 2 * G * (h - 2 * r)
N = m * vt2 / r - m * G
rz = ms(r'$v_t^2=2g(h-2r)=2\times9.81\times(1.2-0.80)=%s$ m$^2$ s$^{-2}$ \quad 1M' % sf(vt2), r'$N=\dfrac{mv_t^2}{r}-mg=\dfrac{0.10\times%s}{0.40}-0.10\times9.81$ \quad 1M' % sf(vt2), r'$=%s$ N \quad 1A' % sf(N))
re = ms(r'$v_t^2=2g(h-2r)=2\times9.81\times(1.2-0.80)=%s$ m$^2$ s$^{-2}$ \quad 1M' % sf(vt2), r'$N=\dfrac{mv_t^2}{r}-mg=\dfrac{0.10\times%s}{0.40}-0.10\times9.81$ \quad 1M' % sf(vt2), r'$=%s$ N \quad 1A' % sf(N))
S(3, 3, 4, r'一件質量為 0.10 kg 的小木塊由光滑路軌上比最低點高 1.2 m 的位置從靜止滑下，進入一個半徑 0.40 m 的豎直圓環，並在圓環內側滑行。求木塊經過圓環最高點時路軌對它的力。' + GZ,
  r'A small block of mass 0.10 kg slides from rest down a smooth track, starting 1.2 m above the lowest point, and enters a vertical loop of radius 0.40 m, sliding on the inside. Find the force exerted by the track on the block when it passes the top of the loop. ' + GE, rz, re)
S_chk.append(N)
# S20
m, r, Tm = 0.30, 0.50, 12.0
w = math.sqrt((Tm - m * G) / (m * r))
rpm = w * 60 / (2 * math.pi)
rz = ms(r'最低點張力最大：$12-0.30\times9.81=0.30\times0.50\times\omega^2$ \quad 1M', r'$\omega=%s$ rad s$^{-1}$ \quad 1A' % sf(w), r'每分鐘 $\dfrac{%s\times60}{2\pi}=%s$ 圈 \quad 1A' % (sf(w), sf(rpm)))
re = ms(r'The tension is greatest at the lowest point: $12-0.30\times9.81=0.30\times0.50\times\omega^2$ \quad 1M', r'$\omega=%s$ rad s$^{-1}$ \quad 1A' % sf(w), r'Revolutions per minute $=\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(w), sf(rpm)))
S(3, 3, 4, r'一塊質量為 0.30 kg 的石繫於一條長 0.50 m 的繩，在豎直平面上以勻速率作圓周運動。繩可承受的最大張力為 12 N。求石塊每分鐘最多可轉多少圈而繩不會斷。' + GZ,
  r'A stone of mass 0.30 kg is tied to a string of length 0.50 m and moves in a vertical circle at a constant speed. The string can withstand a maximum tension of 12 N. Find the maximum number of revolutions per minute without breaking the string. ' + GE, rz, re)
S_chk.append(rpm)


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter(q['kind'] for q in Q)
    assert cnt == Counter({'MC': 50, 'SQ': 30, 'S': 20}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3) and q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            o = q.get('opts_zh') or q['opts']
            assert o['ABCD'.index(q['answer'])] == q['_chk'], (i, o, q['_chk'])
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
        for k, v in q.items():
            if isinstance(v, str) and k != '_chk':
                assert '<br>' not in v and '上題' not in v, (i, k)
    # 重算幾個關鍵數值
    assert abs(math.sqrt(9.81 * 12) - 10.85) < 0.01
    assert abs(S_chk[1] - 7657) < 1 and abs(S_chk[7] - 10.07) < 0.01 and abs(S_chk[18] - 0.981) < 1e-3
    assert abs(S_chk[19] - 74.2) < 0.05
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
