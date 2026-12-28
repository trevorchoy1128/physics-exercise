# D1 新題（批次 D1-b2）：庫侖定律、多個電荷的合力
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import random
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401  （本批無溫度計／燈泡）

TOPICS = {'coul': {'zh': '庫侖定律', 'en': "Coulomb's law"},
          'multi': {'zh': '多個電荷的合力', 'en': 'Net force from several charges'}}

EPS = 8.85e-12
K = 1 / (4 * math.pi * EPS)
E = 1.60e-19
g = 9.81
GN = 6.67e-11
ME = 9.11e-31
MP = 1.67e-27


def coul(q1, q2, r):
    return K * abs(q1 * q2) / r ** 2


# ---------------- 數字格式（四捨五入） ----------------
def _q(x, d):
    return Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)


def sf(x, n=3):
    if x == 0:
        return '0'
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    d = n - 1 - e
    v = _q(x, d)
    if abs(v) >= Decimal(10) ** (e + 1):
        d -= 1
        v = _q(x, d)
    return '%.*f' % (max(d, 0), v)


def sci(x, n=3):
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    m = _q(float('%.12g' % (x / 10 ** e)), n - 1)
    if abs(m) >= 10:
        e += 1
        m = _q(float('%.12g' % (x / 10 ** e)), n - 1)
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def num(x, n=3):
    """0.01 ≤ |x| < 1000 用一般寫法，否則用科學記數（不含 $）。"""
    return sf(x, n) if 0.01 <= abs(x) < 1000 else sci(x, n)


def NN(x, n=2, u='N'):
    return '$%s$ %s' % (num(x, n), u)


EZ = r'（$\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$）'
EN_ = r' ($\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$)'


def cf(q1, q2, r):
    return r'\dfrac{(%s)(%s)}{4\pi(8.85\times10^{-12})(%s)^2}' % (q1, q2, r)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def ch(x, y, s='+', name=None, val=None, r=0.2, npos='above', vpos='below', fill='white'):
    b = r'\draw[fill=%s] (%.3f,%.3f) circle (%.3f);' % (fill, x, y, r)
    h = r * 0.55
    if s in ('+', '-'):
        b += r'\draw[line width=0.7pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x - h, y, x + h, y)
    if s == '+':
        b += r'\draw[line width=0.7pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y - h, x, y + h)
    if name:
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % ((npos,) + _off(x, y, r, npos) + (name,))
    if val:
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % ((vpos,) + _off(x, y, r, vpos) + (val,))
    return b


def _off(x, y, r, pos):
    dx = (1 if 'right' in pos else -1 if 'left' in pos else 0)
    dy = (1 if 'above' in pos else -1 if 'below' in pos else 0)
    k = 0.72 if dx and dy else 1.0
    return (x + dx * r * k, y + dy * r * k)


def dimh(x1, x2, y, lab, pos='below', tick=0.22):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,%.2f) (%.3f,%.3f) -- ++(0,%.2f);' % (x1, y - tick / 2, tick, x2, y - tick / 2, tick))


def dimv(x, y1, y2, lab, pos='left', tick=0.22):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x, y1, x, y2, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(%.2f,0) (%.3f,%.3f) -- ++(%.2f,0);' % (x - tick / 2, y1, tick, x - tick / 2, y2, tick))


def linefig(items, dims=(), extra='', dy=-0.95):
    """items: (x, sign, name, val)；dims: (x1, x2, label)；點電荷排在 y = 0。"""
    b = PIC + extra
    xs = [it[0] for it in items]
    b += r'\draw[gray,dashed] (%.2f,0) -- (%.2f,0);' % (min(xs) - 0.6, max(xs) + 0.6)
    for (x, s, nm, v) in items:
        if s == 'P':
            b += r'\fill (%.3f,0) circle (1.8pt);' % x
            if nm:
                b += r'\node[above,inner sep=3pt] at (%.3f,0) {%s};' % (x, nm)
            if v:
                b += r'\node[below,inner sep=3pt] at (%.3f,0) {%s};' % (x, v)
        else:
            b += ch(x, 0, s, nm, v)
    for (x1, x2, lab) in dims:
        b += dimh(x1, x2, dy, lab)
    return b + END


def hangfig(L, sign_a='+', sign_b='+', r_lab=None, vis=15, a='A', bname='B', side='right'):
    t = {'zh': '絕緣支架', 'en': 'insulating stand'}[L]
    s = 1 if side == 'right' else -1
    th = math.radians(vis)
    Lt = 3.0
    ax, ay = -s * Lt * math.sin(th) * 0 + s * Lt * math.sin(th) * (-1), 3.2 - Lt * math.cos(th)
    # 線向 B 的相反方向偏
    ax = -s * Lt * math.sin(th)
    bx = ax + s * 2.4
    b = PIC
    b += r'\draw[thick] (-1.0,3.2) -- (1.0,3.2);'
    for i in range(9):
        xx = -1.0 + i * 0.25
        b += r'\draw (%.2f,3.2) -- (%.2f,3.4);' % (xx, xx + 0.15)
    b += r'\draw[dashed] (0,3.2) -- (0,%.2f);' % (ay - 0.35)
    b += r'\draw (0,3.2) -- (%.3f,%.3f);' % (ax, ay)
    st, en = (-90, -90 - vis) if s == 1 else (-90, -90 + vis)
    b += r'\draw (0,2.25) arc[start angle=%d,end angle=%d,radius=0.95];' % (st, en)
    mid = math.radians((st + en) / 2)
    b += r'\node at (%.3f,%.3f) {$\theta$};' % (1.25 * math.cos(mid), 3.2 + 1.25 * math.sin(mid))
    b += ch(ax, ay, sign_a, a, None, npos='left' if s == 1 else 'right')
    b += ch(bx, ay, sign_b, bname, None, npos='above')
    b += r'\draw[line width=1.6pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (bx, ay - 0.2, bx, ay - 1.3)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (bx - 0.5, ay - 1.3, bx + 0.5, ay - 1.3)
    b += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % ('right' if s == 1 else 'left', bx + s * 0.05, ay - 0.9, t)
    if r_lab:
        b += dimh(min(ax, bx), max(ax, bx), ay - 0.65, r_lab, pos='below')
    return b + END


def balfig(L, r_lab):
    t = {'zh': ('電子秤', '絕緣棒', '絕緣支架'), 'en': ('electronic balance', 'insulating rod', 'insulating stand')}[L]
    b = PIC
    b += r'\draw[thick] (0,0) rectangle (3.4,0.9); \draw (2.2,0.25) rectangle (3.1,0.65);'
    b += r'\node[below,inner sep=3pt] at (1.7,0) {%s};' % t[0]
    b += r'\draw[line width=1.6pt] (1.2,0.9) -- (1.2,1.88);'
    b += r'\node[right,inner sep=3pt,font=\footnotesize] at (1.25,1.35) {%s};' % t[2]
    b += ch(1.2, 2.1, None, 'B', None, npos='right')
    b += ch(1.2, 3.5, None, 'A', None, npos='above')
    b += r'\draw[line width=1.6pt] (1.4,3.5) -- (4.0,3.5);'
    b += r'\node[above,inner sep=3pt] at (3.0,3.5) {%s};' % t[1]
    b += r'\draw[gray] (1.0,2.1) -- (0.2,2.1) (1.0,3.5) -- (0.2,3.5);'
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (0.35,2.1) -- (0.35,3.5) node[midway,left,inner sep=2pt] {%s};' % r_lab
    return b + END


def graphfig(nx, ny, xs, ys, xstep, ystep, xlab, ylab, cell=0.8, xfmt='%g', yfmt='%g', line=True, xmaxv=None):
    """方格線圖：nx×ny 正方形格，每格代表 xstep / ystep。"""
    b = PIC
    W, H = nx * cell, ny * cell
    for i in range(nx + 1):
        b += r'\draw[gray!45,line width=0.3pt] (%.3f,0) -- (%.3f,%.3f);' % (i * cell, i * cell, H)
    for j in range(ny + 1):
        b += r'\draw[gray!45,line width=0.3pt] (0,%.3f) -- (%.3f,%.3f);' % (j * cell, W, j * cell)
    b += r'\draw[-{Stealth[length=2.4mm]}] (0,0) -- (%.3f,0);' % (W + 0.5)
    b += r'\draw[-{Stealth[length=2.4mm]}] (0,0) -- (0,%.3f);' % (H + 0.5)
    for i in range(1, nx + 1):
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,0) {%s};' % (i * cell, xfmt % (i * xstep))
    for j in range(1, ny + 1):
        b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (j * cell, yfmt % (j * ystep))
    b += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    b += r'\node[right,inner sep=3pt] at (%.3f,0) {%s};' % (W + 0.5, xlab)
    b += r'\node[above,inner sep=3pt] at (0,%.3f) {%s};' % (H + 0.5, ylab)
    for x, y in zip(xs, ys):
        X, Y = x / xstep * cell, y / ystep * cell
        b += r'\draw[thick] (%.3f,%.3f) -- ++(0.1,0.1) (%.3f,%.3f) -- ++(-0.1,0.1) (%.3f,%.3f) -- ++(0.1,-0.1) (%.3f,%.3f) -- ++(-0.1,-0.1);' % (X, Y, X, Y, X, Y, X, Y)
    if line:
        sl = sum(x * y for x, y in zip(xs, ys)) / sum(x * x for x in xs)
        xe = xmaxv if xmaxv else nx * xstep
        ye = sl * xe
        if ye > ny * ystep:
            xe = ny * ystep / sl
            ye = ny * ystep
        b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (xe / xstep * cell, ye / ystep * cell)
    return b + END


def gridfig(nx, ny, items, cell=0.75, pts=()):
    """方格（正方形）；items: (i, j, sign, name)；pts: (i, j, name, pos)。"""
    b = PIC
    for i in range(nx + 1):
        b += r'\draw[gray!50,line width=0.3pt] (%.3f,0) -- (%.3f,%.3f);' % (i * cell, i * cell, ny * cell)
    for j in range(ny + 1):
        b += r'\draw[gray!50,line width=0.3pt] (0,%.3f) -- (%.3f,%.3f);' % (j * cell, nx * cell, j * cell)
    for (i, j, s, nm, pos) in items:
        b += ch(i * cell, j * cell, s, nm, None, r=0.2, npos=pos, fill='white')
    for (i, j, nm, pos) in pts:
        b += r'\fill (%.3f,%.3f) circle (2pt); \node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (i * cell, j * cell, pos, i * cell, j * cell, nm)
    return b + END


def trifig(items, side_lab, s=3.0):
    """等邊三角形 A(左下) B(右下) C(頂)；items: [(sign, name, val)]×3。"""
    P = [(0, 0), (s, 0), (s / 2, s * math.sqrt(3) / 2)]
    b = PIC + r'\draw (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (P[0] + P[1] + P[2])
    pos = [('left', 'below'), ('right', 'below'), ('above', 'right')]
    for (x, y), (sg, nm, v), (np_, vp) in zip(P, items, pos):
        b += ch(x, y, sg, nm, v, npos=np_, vpos=vp)
    b += r'\node[above,inner sep=3pt] at (%.3f,0) {%s};' % (s / 2, side_lab)
    return b + END


def sqfig(corners, centre, side_lab, s=3.0):
    """正方形四角 (左上、右上、右下、左下)；corners: [(sign, name)] 或 None；centre: (sign, name)。"""
    P = [(0, s), (s, s), (s, 0), (0, 0)]
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (s, s)
    b += r'\draw[gray,dashed] (0,0) -- (%.2f,%.2f) (0,%.2f) -- (%.2f,0);' % (s, s, s, s)
    pos = ['above left', 'above right', 'below right', 'below left']
    for (x, y), c, p in zip(P, corners, pos):
        if c:
            b += ch(x, y, c[0], c[1], None, npos=p)
        else:
            b += r'\draw[dashed] (%.2f,%.2f) circle (0.2);' % (x, y)
            b += r'\node[%s,inner sep=6pt] at (%.2f,%.2f) {(%s)};' % (p, x, y, {'zh': '空', 'en': 'empty'}.get('zh'))
    b += ch(s / 2, s / 2, centre[0], centre[1], None, r=0.16, npos='right', fill='gray!25')
    b += r'\node[left,inner sep=4pt] at (0,%.2f) {%s};' % (s / 2, side_lab)
    return b + END


def rightfig(P, A, B, ax, by, alab, blab):
    """P 在 (0,0)，A 在 (ax,0)，B 在 (0,by)；P/A/B = (sign, name)。"""
    b = PIC
    b += r'\draw[gray,dashed] (0,0) -- (%.2f,0) (0,0) -- (0,%.2f);' % (ax, by)
    sx = 1 if ax > 0 else -1
    sy = 1 if by > 0 else -1
    b += ch(0, 0, P[0], P[1], None, npos='below right' if sy > 0 else 'above right', r=0.2)
    b += ch(ax, 0, A[0], A[1], None, npos='above' if sy > 0 else 'below')
    b += ch(0, by, B[0], B[1], None, npos='right' if sx > 0 else 'left')
    b += dimh(min(0, ax), max(0, ax), -0.75 * sy, alab, pos='below' if sy > 0 else 'above')
    b += dimv(-0.8 * sx, min(0, by), max(0, by), blab, pos='left' if sx > 0 else 'right')
    return b + END


def isofig(a, h, base_items, top, alab, hlab):
    """兩電荷在 (±a,0)，P 在 (0,h)。"""
    b = PIC
    b += r'\draw[gray,dashed] (%.2f,0) -- (%.2f,0) (0,0) -- (0,%.2f);' % (-a, a, h)
    b += r'\draw (%.2f,0) -- (0,%.2f) -- (%.2f,0);' % (-a, h, a)
    b += ch(-a, 0, base_items[0][0], base_items[0][1], None, npos='below')
    b += ch(a, 0, base_items[1][0], base_items[1][1], None, npos='below')
    b += ch(0, h, top[0], top[1], None, npos='above')
    b += r'\fill (0,0) circle (1.4pt);'
    b += dimh(0, a, -0.95, alab)
    xd = -a - 0.75
    b += r'\draw[gray] (-0.25,%.2f) -- (%.2f,%.2f) (%.2f,0) -- (%.2f,0);' % (h, xd - 0.15, h, -a - 0.3, xd - 0.15)
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.2f,0) -- (%.2f,%.2f) node[midway,left,inner sep=2pt] {%s};' % (xd, xd, h, hlab)
    return b + END


def domefig(L, d_lab):
    t = {'zh': ('金屬圓頂', '絕緣支柱', '小球'), 'en': ('metal dome', 'insulating column', 'small ball')}[L]
    b = PIC
    b += r'\draw[thick,fill=gray!15] (0,3.0) circle (0.9);'
    b += r'\fill (0,3.0) circle (1.4pt);'
    b += r'\draw[thick] (-0.18,2.12) -- (-0.18,0.4) (0.18,2.12) -- (0.18,0.4); \draw[thick] (-0.8,0.4) rectangle (0.8,0.1);'
    b += r'\node[right,inner sep=3pt] at (0.2,1.2) {%s};' % t[1]
    b += r'\node[left,inner sep=3pt] at (-0.9,3.0) {%s};' % t[0]
    bx = 4.6
    b += ch(bx, 3.0, '+', None, None, r=0.15)
    b += r'\node[right,inner sep=4pt] at (%.2f,3.0) {%s};' % (bx + 0.1, t[2])
    b += r'\draw[line width=1.6pt] (%.2f,2.85) -- (%.2f,0.4); \draw[thick] (%.2f,0.4) -- (%.2f,0.4);' % (bx, bx, bx - 0.5, bx + 0.5)
    b += r'\draw[gray,dashed] (0,3.0) -- (%.2f,3.0);' % (bx - 0.15)
    b += r'\draw[gray] (0,3.05) -- (0,4.45) (%.2f,3.2) -- (%.2f,4.45);' % (bx, bx)
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (0,4.3) -- (%.2f,4.3) node[midway,above,inner sep=2pt] {%s};' % (bx, d_lab)
    return b + END


def rulerfig(xa, xb, la, lb, sa='+', sb='-'):
    u = 0.3
    b = PIC + r'\draw[thick] (0,0) rectangle (%.2f,0.75);' % (31 * u)
    for i in range(0, 31):
        x = (i + 0.5) * u
        L = 0.3 if i % 5 == 0 else 0.16
        b += r'\draw (%.3f,0.75) -- ++(0,-%.2f);' % (x, L)
        if i % 5 == 0:
            b += r'\node[font=\scriptsize,inner sep=1pt] at (%.3f,0.27) {%d};' % (x, i)
    b += r'\node[right,font=\scriptsize] at (%.3f,0.37) {cm};' % (31 * u)
    for x, lab, sg in ((xa, la, sa), (xb, lb, sb)):
        X = (x + 0.5) * u
        b += ch(X, 0.97, sg, None, None, r=0.2)
        b += r'\draw[dashed,gray] (%.3f,0.75) -- (%.3f,0.55);' % (X, X)
        b += r'\node[above,inner sep=6pt] at (%.3f,0.97) {%s};' % (X, lab)
    return b + END


def orbitfig(L):
    t = {'zh': ('質子', '電子'), 'en': ('proton', 'electron')}[L]
    b = PIC + r'\draw[dashed] (0,0) circle (1.6);'
    b += ch(0, 0, '+', None, None, r=0.22)
    b += r'\node[below,inner sep=6pt] at (0,0) {%s};' % t[0]
    a = math.radians(35)
    ex, ey = 1.6 * math.cos(a), 1.6 * math.sin(a)
    b += r'\draw (0.22,0) -- (1.6,0);'
    b += r'\node[below,inner sep=2pt] at (0.9,0) {$r$};'
    b += ch(ex, ey, '-', None, None, r=0.13, fill='gray!25')
    b += r'\node[above right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (ex, ey, t[1])
    return b + END


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


def F2(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
Q = []
ORDER = ['1', '2', '3', '12', '13', '23', '123']
SZ = {'1': '只有 (1)', '2': '只有 (2)', '3': '只有 (3)', '12': '只有 (1) 和 (2)', '13': '只有 (1) 和 (3)',
      '23': '只有 (2) 和 (3)', '123': '(1)、(2) 和 (3)'}
SE = {'1': '(1) only', '2': '(2) only', '3': '(3) only', '12': '(1) and (2) only', '13': '(1) and (3) only',
      '23': '(2) and (3) only', '123': '(1), (2) and (3)'}


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    """correct / wrong：字串或 (中, 英)。答案字母最後才分配。"""
    assert len(wrong) == 3
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'why_zh': why_zh, 'why_en': why_en,
         '_c': correct, '_w': list(wrong)}
    d.update(kw)
    Q.append(d)
    return d


def mcs(topic, diff, zh, en, ans, keys, why_zh, why_en, **kw):
    """判斷題：keys 四個選項（按標準次序排列）。"""
    assert ans in keys and len(keys) == 4
    keys = sorted(keys, key=ORDER.index)
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'why_zh': why_zh, 'why_en': why_en,
         'opts_zh': [SZ[k] for k in keys], 'opts_en': [SE[k] for k in keys], 'answer': 'ABCD'[keys.index(ans)],
         '_chk': SZ[ans], '_chk_en': SE[ans]}
    d.update(kw)
    Q.append(d)
    return d


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, mz, me, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': mz, 'ms_en': me, 'mark': mark}
    d.update(kw)
    return d


def S(topic, diff, marks, lines, zh, en, az, ae):
    Q.append({'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
              'ans_zh': az, 'ans_en': ae})


def frac(a, b, v='F'):
    return r'$\dfrac{%s}{%s}%s$' % (a, b, v)


# ======================================================================
#  coul — MC
# ======================================================================
T = 'coul'

# c1
F = coul(3.0e-9, 6.0e-9, 0.040)
mc(T, 1, r'兩個細小帶電球體分別帶 $+3.0$ nC 和 $+6.0$ nC，兩球心相距 4.0 cm。兩者之間靜電力的量值是多少？' + EZ,
   r'Two small charged spheres carry $+3.0$ nC and $+6.0$ nC respectively, with their centres 4.0 cm apart. What is the magnitude of the electrostatic force between them?' + EN_,
   NN(F), [NN(K * 18e-18 / 0.04), NN(K * 18e-18 / 16), NN(K * 18e-6 / 0.04 ** 2)],
   r'$F=%s=%s$ N。若 $r$ 沒有平方會得 $%s$ N；若 $r$ 用 4.0（cm）代入會得 $%s$ N；若把 nC 當作 $10^{-6}$ C 會得 $%s$ N。' % (cf(r'3.0\times10^{-9}', r'6.0\times10^{-9}', '0.040'), sci(F, 2), sci(K * 18e-18 / 0.04, 2), sci(K * 18e-18 / 16, 2), sci(K * 18e-6 / 0.04 ** 2, 2)),
   r'$F=%s=%s$ N. Not squaring $r$ gives $%s$ N; using 4.0 (cm) for $r$ gives $%s$ N; taking nC as $10^{-6}$ C gives $%s$ N.' % (cf(r'3.0\times10^{-9}', r'6.0\times10^{-9}', '0.040'), sci(F, 2), sci(K * 18e-18 / 0.04, 2), sci(K * 18e-18 / 16, 2), sci(K * 18e-6 / 0.04 ** 2, 2)),
   fig=linefig([(0, '+', 'X', '$+3.0$ nC'), (3.6, '+', 'Y', '$+6.0$ nC')], [(0, 3.6, '4.0 cm')]))

# c2
mc(T, 1, r'兩個點電荷相距 $r$ 時，彼此之間的靜電力為 $F$。兩者的電荷量不變，把距離增加 50\%。靜電力變為多少？',
   r'The electrostatic force between two point charges a distance $r$ apart is $F$. The charges are unchanged and the separation is increased by 50\%. What does the force become?',
   frac(4, 9), [frac(2, 3), frac(9, 4), frac(3, 2)],
   r'新距離 $=1.5r$，$F\propto\dfrac{1}{r^2}$，$F^{\prime} = \dfrac{F}{1.5^2}=\dfrac{4}{9}F$。$\dfrac{2}{3}F$ 是誤把力當作與 $r$ 成反比；$\dfrac{9}{4}F$ 和 $\dfrac{3}{2}F$ 是誤以為力會增大。',
   r'New separation $=1.5r$. Since $F\propto\dfrac{1}{r^2}$, $F^{\prime} = \dfrac{F}{1.5^2}=\dfrac{4}{9}F$. $\dfrac{2}{3}F$ wrongly takes $F\propto\dfrac{1}{r}$; $\dfrac{9}{4}F$ and $\dfrac{3}{2}F$ wrongly assume the force increases.')

# c3
mc(T, 2, r'兩粒帶電小珠 X 和 Y 放在光滑的水平絕緣面上。X 的質量為 $m$，帶電荷 $+q$；Y 的質量為 $4m$，帶電荷 $+3q$。把兩珠同時由靜止釋放，在釋放的一刻，X 和 Y 的加速度量值之比 $a_X : a_Y$ 是多少？（只考慮兩珠之間的靜電力）',
   r'Two charged beads X and Y are placed on a smooth horizontal insulating surface. X has mass $m$ and charge $+q$; Y has mass $4m$ and charge $+3q$. The beads are released from rest at the same time. At the moment of release, what is the ratio of the magnitudes of their accelerations, $a_X : a_Y$? (Consider only the electrostatic force between the beads.)',
   '4 : 1', ['1 : 4', '4 : 3', '12 : 1'],
   r'根據牛頓第三定律，兩珠所受的靜電力大小相等（與各自的電荷無關）。$a=\dfrac{F}{m}$，故 $a_X:a_Y=\dfrac{F}{m}:\dfrac{F}{4m}=4:1$。12 : 1 及 4 : 3 是誤以為各珠所受的力與某一粒珠的電荷成正比；1 : 4 是把比例倒轉。',
   r'By Newton’s third law the two beads experience forces of equal magnitude (independent of their own charges). With $a=\dfrac{F}{m}$, $a_X:a_Y=\dfrac{F}{m}:\dfrac{F}{4m}=4:1$. 12 : 1 and 4 : 3 wrongly assume the force on each bead depends on one bead’s charge; 1 : 4 inverts the ratio.')

# c4
mc(T, 1, r'在庫侖定律 $F=\dfrac{Q_1Q_2}{4\pi\varepsilon_0 r^2}$ 中，真空電容率 $\varepsilon_0$ 的單位是甚麼？',
   r'In Coulomb’s law $F=\dfrac{Q_1Q_2}{4\pi\varepsilon_0 r^2}$, what is the unit of the permittivity of free space $\varepsilon_0$?',
   r'C$^2$ N$^{-1}$ m$^{-2}$', [r'N m$^2$ C$^{-2}$', r'C N$^{-1}$ m$^{-2}$', r'C$^2$ N m$^{-2}$'],
   r'$\varepsilon_0=\dfrac{Q_1Q_2}{4\pi Fr^2}$，單位 $=\dfrac{\mathrm{C}^2}{\mathrm{N\,m}^2}=$ C$^2$ N$^{-1}$ m$^{-2}$。N m$^2$ C$^{-2}$ 是 $\dfrac{1}{4\pi\varepsilon_0}$ 的單位；其餘兩項的電荷或力的次方不對。',
   r'$\varepsilon_0=\dfrac{Q_1Q_2}{4\pi Fr^2}$, so its unit is C$^2$ N$^{-1}$ m$^{-2}$. N m$^2$ C$^{-2}$ is the unit of $\dfrac{1}{4\pi\varepsilon_0}$; the other two have the wrong powers of charge or force.')

# c5
F = coul(E, E, 1.0e-10)
mc(T, 1, r'兩粒電子相距 $1.0\times10^{-10}$ m。兩者之間靜電力的量值是多少？（電子電荷 $=-1.60\times10^{-19}$ C）' + EZ,
   r'Two electrons are $1.0\times10^{-10}$ m apart. What is the magnitude of the electrostatic force between them? (Charge of an electron $=-1.60\times10^{-19}$ C)' + EN_,
   NN(F), [NN(K * E * E / 1e-10), NN(K * E / 1e-20), NN(E * E / (EPS * 1e-20))],
   r'$F=%s=%s$ N。$%s$ N 是 $r$ 沒有平方；$%s$ N 是電荷沒有平方；$%s$ N 是漏了 $4\pi$。' % (cf(r'1.60\times10^{-19}', r'1.60\times10^{-19}', r'1.0\times10^{-10}'), sci(F, 2), sci(K * E * E / 1e-10, 2), sci(K * E / 1e-20, 2), sci(E * E / (EPS * 1e-20), 2)),
   r'$F=%s=%s$ N. $%s$ N: $r$ not squared; $%s$ N: charge not squared; $%s$ N: $4\pi$ omitted.' % (cf(r'1.60\times10^{-19}', r'1.60\times10^{-19}', r'1.0\times10^{-10}'), sci(F, 2), sci(K * E * E / 1e-10, 2), sci(K * E / 1e-20, 2), sci(E * E / (EPS * 1e-20), 2)))

# c6
r6 = math.sqrt(K * 10e-12 / 0.90)
mc(T, 2, r'兩個點電荷分別帶 $+2.0\ \mu$C 和 $+5.0\ \mu$C，它們互相排斥的力為 0.90 N。兩者相距多遠？' + EZ,
   r'Two point charges of $+2.0\ \mu$C and $+5.0\ \mu$C repel each other with a force of 0.90 N. How far apart are they?' + EN_,
   NN(r6, 2, 'm'), [NN(r6 ** 2, 2, 'm'), NN(math.sqrt(K * 10e-18 / 0.9), 2, 'm'), NN(math.sqrt(0.9 / (K * 10e-12)), 2, 'm')],
   r'$r^2=\dfrac{Q_1Q_2}{4\pi\varepsilon_0F}=\dfrac{(2.0\times10^{-6})(5.0\times10^{-6})}{4\pi(8.85\times10^{-12})(0.90)}=%s$ m$^2$，$r=%s$ m。$%s$ m 是忘記開方；$%s$ m 是把 $\mu$C 當作 nC；$%s$ m 是把式子倒轉。' % (sf(r6 ** 2, 3), sf(r6, 2), sf(r6 ** 2, 2), sci(math.sqrt(K * 10e-18 / 0.9), 2), sf(math.sqrt(0.9 / (K * 10e-12)), 2)),
   r'$r^2=\dfrac{Q_1Q_2}{4\pi\varepsilon_0F}=\dfrac{(2.0\times10^{-6})(5.0\times10^{-6})}{4\pi(8.85\times10^{-12})(0.90)}=%s$ m$^2$, so $r=%s$ m. $%s$ m: square root not taken; $%s$ m: $\mu$C taken as nC; $%s$ m: formula inverted.' % (sf(r6 ** 2, 3), sf(r6, 2), sf(r6 ** 2, 2), sci(math.sqrt(K * 10e-18 / 0.9), 2), sf(math.sqrt(0.9 / (K * 10e-12)), 2)))

# c7
q7 = 0.25 * math.sqrt(0.036 / K)
mc(T, 2, r'兩個相同的細小金屬球帶等量的同號電荷，兩球心相距 0.25 m 時，互相排斥的力為 0.036 N。每個球所帶電荷的量值是多少？' + EZ,
   r'Two identical small metal spheres carry equal charges of the same sign. When their centres are 0.25 m apart, they repel each other with a force of 0.036 N. What is the magnitude of the charge on each sphere?' + EN_,
   NN(q7, 2, 'C'), [NN(math.sqrt(0.036 * 0.25 / K), 2, 'C'), NN(q7 ** 2, 2, 'C'), NN(math.sqrt(0.036 / K), 2, 'C')],
   r'$Q^2=4\pi\varepsilon_0Fr^2=4\pi(8.85\times10^{-12})(0.036)(0.25)^2$，$Q=%s$ C。$%s$ C 是 $r$ 沒有平方；$%s$ C 是忘記開方；$%s$ C 是漏了 $r^2$。' % (sci(q7, 2), sci(math.sqrt(0.036 * 0.25 / K), 2), sci(q7 ** 2, 2), sci(math.sqrt(0.036 / K), 2)),
   r'$Q^2=4\pi\varepsilon_0Fr^2=4\pi(8.85\times10^{-12})(0.036)(0.25)^2$, so $Q=%s$ C. $%s$ C: $r$ not squared; $%s$ C: square root not taken; $%s$ C: $r^2$ omitted.' % (sci(q7, 2), sci(math.sqrt(0.036 * 0.25 / K), 2), sci(q7 ** 2, 2), sci(math.sqrt(0.036 / K), 2)))

# c8
mc(T, 2, r'兩個相同的細小金屬球分別帶 $+2q$ 和 $+6q$，兩球心相距 $r$ 時，彼此之間的靜電力為 $F$。把兩球互相接觸，然後分開至兩球心相距 $2r$。兩球之間的靜電力變為多少？',
   r'Two identical small metal spheres carry $+2q$ and $+6q$. When their centres are $r$ apart, the electrostatic force between them is $F$. The spheres are made to touch and are then separated until their centres are $2r$ apart. What is the electrostatic force between them now?',
   frac(1, 3), [frac(4, 3), frac(1, 4), frac(2, 3)],
   r'接觸後每球帶 $\dfrac{2q+6q}{2}=+4q$。$F\propto\dfrac{Q_1Q_2}{r^2}$：$\dfrac{F^{\prime}}{F}=\dfrac{(4q)(4q)/(2r)^2}{(2q)(6q)/r^2}=\dfrac{16}{48}=\dfrac{1}{3}$。$\dfrac{4}{3}F$ 漏了距離改變；$\dfrac{1}{4}F$ 漏了電荷改變；$\dfrac{2}{3}F$ 是距離沒有平方。',
   r'After touching, each sphere carries $\dfrac{2q+6q}{2}=+4q$. $\dfrac{F^{\prime}}{F}=\dfrac{(4q)(4q)/(2r)^2}{(2q)(6q)/r^2}=\dfrac{16}{48}=\dfrac{1}{3}$. $\dfrac{4}{3}F$ ignores the change in separation; $\dfrac{1}{4}F$ ignores the change in charge; $\dfrac{2}{3}F$ does not square the separation.')

# c9
mc(T, 2, r'兩個相同的細小金屬球分別帶 $+5q$ 和 $-3q$，放在絕緣座上，相距 $r$，互相吸引的力為 $F$。把兩球互相接觸，然後放回原處。兩球之間的力是怎樣的？',
   r'Two identical small metal spheres on insulating stands carry $+5q$ and $-3q$ and are a distance $r$ apart. They attract each other with a force $F$. The spheres are made to touch and are then returned to their original positions. What is the force between them now?',
   (r'$\dfrac{F}{15}$，互相排斥', r'$\dfrac{F}{15}$, repulsive'),
   [(r'$\dfrac{F}{15}$，互相吸引', r'$\dfrac{F}{15}$, attractive'), (r'$\dfrac{16F}{15}$，互相排斥', r'$\dfrac{16F}{15}$, repulsive'), (r'$\dfrac{16F}{15}$，互相吸引', r'$\dfrac{16F}{15}$, attractive')],
   r'總電荷 $=+5q-3q=+2q$，接觸後每球帶 $+q$，同號故互相排斥。$\dfrac{F^{\prime}}{F}=\dfrac{q\times q}{5q\times3q}=\dfrac{1}{15}$。$\dfrac{16F}{15}$ 是忘記正負電荷會抵消，誤把每球的電荷當作 $4q$。',
   r'Total charge $=+5q-3q=+2q$, so each sphere then carries $+q$; like charges repel. $\dfrac{F^{\prime}}{F}=\dfrac{q\times q}{5q\times3q}=\dfrac{1}{15}$. $\dfrac{16F}{15}$ forgets that positive and negative charges cancel and takes $4q$ on each sphere.')

# c10
mcs(T, 2, r'下列哪些線圖是一條穿過原點的直線？\\(1) 兩個點電荷的電荷量不變時，靜電力 $F$ 對 $\dfrac{1}{r^2}$ 的線圖（$r$ 為兩者的距離）\\(2) 兩個點電荷的距離不變時，$F$ 對 $Q_1Q_2$ 的線圖\\(3) 兩個點電荷的電荷量不變時，$F$ 對 $\dfrac{1}{r}$ 的線圖',
    r'Which of the following graphs is/are a straight line through the origin?\\(1) The graph of the electrostatic force $F$ against $\dfrac{1}{r^2}$ for two point charges of fixed charges ($r$ = separation)\\(2) The graph of $F$ against $Q_1Q_2$ for two point charges at a fixed separation\\(3) The graph of $F$ against $\dfrac{1}{r}$ for two point charges of fixed charges',
    '12', ['1', '12', '13', '123'],
    r'$F=\dfrac{Q_1Q_2}{4\pi\varepsilon_0}\cdot\dfrac{1}{r^2}$：(1) $F\propto\dfrac{1}{r^2}$，是穿過原點的直線；(2) $r$ 不變時 $F\propto Q_1Q_2$，也是；(3) $F\propto\left(\dfrac{1}{r}\right)^2$，$F$ 對 $\dfrac{1}{r}$ 是曲線（拋物線）。',
    r'$F=\dfrac{Q_1Q_2}{4\pi\varepsilon_0}\cdot\dfrac{1}{r^2}$: (1) $F\propto\dfrac{1}{r^2}$, a straight line through the origin; (2) at fixed $r$, $F\propto Q_1Q_2$, also a straight line through the origin; (3) $F\propto\left(\dfrac{1}{r}\right)^2$, so $F$ against $\dfrac{1}{r}$ is a curve (parabola).')

# c11
r11 = 6.0 * math.sqrt(4.5 / 0.50)
mc(T, 2, r'兩個帶電細小球體相距 6.0 cm 時，彼此之間的靜電力為 $4.5\times10^{-3}$ N。兩球的電荷量不變。兩者相距多遠時，靜電力為 $5.0\times10^{-4}$ N？',
   r'The electrostatic force between two small charged spheres 6.0 cm apart is $4.5\times10^{-3}$ N. The charges on the spheres are unchanged. At what separation is the force $5.0\times10^{-4}$ N?',
   '%s cm' % sf(r11), ['%s cm' % sf(6.0 * 9), '%s cm' % sf(6.0 * math.sqrt(3)), '%s cm' % sf(6.0 / 3)],
   r'力變為 $\dfrac{1}{9}$，$F\propto\dfrac{1}{r^2}$，故 $r$ 變為 $\sqrt{9}=3$ 倍：$r=3\times6.0=%s$ cm。54.0 cm 是誤以為 $F\propto\dfrac{1}{r}$；10.4 cm 是多開了一次方；2.00 cm 是把倍數倒轉。' % sf(r11),
   r'The force becomes $\dfrac{1}{9}$ of the original. Since $F\propto\dfrac{1}{r^2}$, $r$ becomes $\sqrt{9}=3$ times: $r=3\times6.0=%s$ cm. 54.0 cm assumes $F\propto\dfrac{1}{r}$; 10.4 cm takes an extra square root; 2.00 cm inverts the factor.' % sf(r11))

# c12
rat12 = K * E * E / (GN * ME * ME)
mc(T, 2, r'兩粒電子之間的靜電力量值與萬有引力量值之比 $\dfrac{F_{\mathrm{E}}}{F_{\mathrm{G}}}$ 約是多少？（電子電荷 $=-1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg；$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$）' + EZ,
   r'What is the approximate ratio of the magnitude of the electrostatic force to that of the gravitational force between two electrons, $\dfrac{F_{\mathrm{E}}}{F_{\mathrm{G}}}$? (Charge of an electron $=-1.60\times10^{-19}$ C; mass of an electron $=9.11\times10^{-31}$ kg; $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$)' + EN_,
   '$%s$' % sci(rat12, 2), ['$%s$' % sci(K * E / (GN * ME), 2), '$%s$' % sci(1 / rat12, 2), '$%s$' % sci(K * E * E / (GN * MP * MP), 2)],
   r'兩力都與 $r^2$ 成反比，$r$ 消去：$\dfrac{F_{\mathrm{E}}}{F_{\mathrm{G}}}=\dfrac{e^2/(4\pi\varepsilon_0)}{Gm_e^2}=\dfrac{(1.60\times10^{-19})^2/(4\pi\times8.85\times10^{-12})}{(6.67\times10^{-11})(9.11\times10^{-31})^2}=%s$。$%s$ 是電荷及質量都沒有平方；$%s$ 是把比例倒轉；$%s$ 是誤用了質子質量。' % (sci(rat12, 2), sci(K * E / (GN * ME), 2), sci(1 / rat12, 2), sci(K * E * E / (GN * MP * MP), 2)),
   r'Both forces vary as $\dfrac{1}{r^2}$, so $r$ cancels: $\dfrac{F_{\mathrm{E}}}{F_{\mathrm{G}}}=\dfrac{e^2/(4\pi\varepsilon_0)}{Gm_e^2}=\dfrac{(1.60\times10^{-19})^2/(4\pi\times8.85\times10^{-12})}{(6.67\times10^{-11})(9.11\times10^{-31})^2}=%s$. $%s$: charge and mass not squared; $%s$: ratio inverted; $%s$: proton mass used.' % (sci(rat12, 2), sci(K * E / (GN * ME), 2), sci(1 / rat12, 2), sci(K * E * E / (GN * MP * MP), 2)))

# c13
F13 = 0.40e-3 * g * math.tan(math.radians(10))
mc(T, 2, r'一個質量為 0.40 g 的帶電小球 A 以絕緣線懸掛。另一個帶電小球 B 固定在絕緣支架上，與 A 位於同一水平。A 靜止時，絕緣線與鉛垂線成 $\theta=10^\circ$，如圖所示。A 所受靜電力（水平）的量值是多少？（$g=9.81$ m s$^{-2}$）',
   r'A charged small ball A of mass 0.40 g hangs from an insulating thread. Another charged small ball B is fixed on an insulating stand at the same level as A. When A is at rest, the thread makes an angle $\theta=10^\circ$ with the vertical, as shown. What is the magnitude of the (horizontal) electrostatic force on A? ($g=9.81$ m s$^{-2}$)',
   NN(F13), [NN(0.40e-3 * g / math.cos(math.radians(10))), NN(0.40e-3 * g / math.tan(math.radians(10))), NN(0.40 * g * math.tan(math.radians(10)))],
   r'水平：$T\sin\theta=F$；鉛垂：$T\cos\theta=mg$，故 $F=mg\tan\theta=(0.40\times10^{-3})(9.81)\tan10^\circ=%s$ N。$%s$ N 是張力；$%s$ N 是用了 $\dfrac{mg}{\tan\theta}$；$%s$ N 是質量沒有換成 kg。' % (sci(F13, 2), sci(0.40e-3 * g / math.cos(math.radians(10)), 2), sci(0.40e-3 * g / math.tan(math.radians(10)), 2), sf(0.40 * g * math.tan(math.radians(10)), 2)),
   r'Horizontally $T\sin\theta=F$; vertically $T\cos\theta=mg$, so $F=mg\tan\theta=(0.40\times10^{-3})(9.81)\tan10^\circ=%s$ N. $%s$ N is the tension; $%s$ N uses $\dfrac{mg}{\tan\theta}$; $%s$ N does not convert the mass to kg.' % (sci(F13, 2), sci(0.40e-3 * g / math.cos(math.radians(10)), 2), sci(0.40e-3 * g / math.tan(math.radians(10)), 2), sf(0.40 * g * math.tan(math.radians(10)), 2)),
   **F2(hangfig, vis=14))

# c14
F14 = 0.18e-3 * g
mc(T, 2, r'細小金屬球 B 放在絕緣支架上，支架放在電子秤上。電子秤的讀數為 25.00 g。另一個帶電細小金屬球 A 用絕緣棒固定在 B 的正上方，如圖所示，讀數變為 24.82 g。下列哪一項正確？（$g=9.81$ m s$^{-2}$）',
   r'A small metal sphere B is mounted on an insulating stand placed on an electronic balance. The balance reads 25.00 g. Another charged small metal sphere A is held by an insulating rod directly above B, as shown, and the reading becomes 24.82 g. Which of the following is correct? ($g=9.81$ m s$^{-2}$)',
   (r'A 和 B 帶異號電荷，靜電力量值 $=%s$ N' % sci(F14, 2), r'A and B carry unlike charges; magnitude of electrostatic force $=%s$ N' % sci(F14, 2)),
   [(r'A 和 B 帶同號電荷，靜電力量值 $=%s$ N' % sci(F14, 2), r'A and B carry like charges; magnitude of electrostatic force $=%s$ N' % sci(F14, 2)),
    (r'A 和 B 帶異號電荷，靜電力量值 $=%s$ N' % sf(0.18 * g, 2), r'A and B carry unlike charges; magnitude of electrostatic force $=%s$ N' % sf(0.18 * g, 2)),
    (r'A 和 B 帶同號電荷，靜電力量值 $=%s$ N' % sf(0.18 * g, 2), r'A and B carry like charges; magnitude of electrostatic force $=%s$ N' % sf(0.18 * g, 2))],
   r'讀數減少，表示 B 受到向上的力，即 A 吸引 B，兩者帶異號電荷。$F=(25.00-24.82)\times10^{-3}\times9.81=%s$ N。1.8 N 是沒有把 g 換成 kg。' % sci(F14, 2),
   r'The reading decreases, so B is pulled upwards: A attracts B and they carry unlike charges. $F=(25.00-24.82)\times10^{-3}\times9.81=%s$ N. 1.8 N comes from not converting g to kg.' % sci(F14, 2),
   **F2(balfig, '3.0 cm'))

# c16
mc(T, 1, r'兩個點電荷之間的靜電力為 $F$。若其中一個電荷變為原來的三倍，另一個電荷減半，而兩者的距離加倍，靜電力變為多少？',
   r'The electrostatic force between two point charges is $F$. If one charge is tripled, the other is halved and their separation is doubled, what does the force become?',
   frac(3, 8), [frac(3, 4), frac(3, 2), '$6F$'],
   r'$\dfrac{F^{\prime}}{F}=\dfrac{3\times\frac{1}{2}}{2^2}=\dfrac{3}{8}$。$\dfrac{3}{4}F$ 是距離沒有平方；$\dfrac{3}{2}F$ 是漏了距離改變；$6F$ 是把「減半」當作「加倍」並把距離放在分子。',
   r'$\dfrac{F^{\prime}}{F}=\dfrac{3\times\frac{1}{2}}{2^2}=\dfrac{3}{8}$. $\dfrac{3}{4}F$ does not square the separation; $\dfrac{3}{2}F$ ignores the change in separation; $6F$ treats “halved” as “doubled” and puts the separation in the numerator.')

# c17
mc(T, 3, r'兩個點電荷相距 $r$ 時，彼此之間的靜電力為 $F$。兩者的電荷量不變，把它們移近 2.0 cm 後，靜電力變為 $4F$。$r$ 是多少？',
   r'The electrostatic force between two point charges a distance $r$ apart is $F$. The charges are unchanged. After they are moved 2.0 cm closer together, the force becomes $4F$. What is $r$?',
   '4.0 cm', ['2.7 cm', '6.0 cm', '8.0 cm'],
   r'力變為 4 倍，距離變為一半：$r-2.0=\dfrac{r}{2}$，$r=4.0$ cm。2.7 cm 是誤以為 $F\propto\dfrac{1}{r}$（$r-2.0=\dfrac{r}{4}$）；6.0 cm 及 8.0 cm 代入後，力分別只變為 2.25 倍及 1.78 倍。',
   r'The force becomes 4 times, so the separation is halved: $r-2.0=\dfrac{r}{2}$, $r=4.0$ cm. 2.7 cm assumes $F\propto\dfrac{1}{r}$ ($r-2.0=\dfrac{r}{4}$); with 6.0 cm or 8.0 cm the force would only become 2.25 or 1.78 times.')

# c18
q18 = 5.0e9 * E
F18 = coul(q18, q18, 0.020)
F18s = float(sci(F18, 3).replace(r'\times10^{', 'e').replace('}', ''))
N18 = 0.020 * math.sqrt(F18s / K) / E
mc(T, 3, r'兩個相同的不帶電金屬小球各失去相同數目的電子，然後把兩球心相距 2.0 cm 放置，它們互相排斥的力為 $%s$ N。每個球失去了多少粒電子？（電子電荷 $=-1.60\times10^{-19}$ C）' % sci(F18, 3) + EZ,
   r'Two identical uncharged small metal spheres each lose the same number of electrons. They are then placed with their centres 2.0 cm apart and repel each other with a force of $%s$ N. How many electrons has each sphere lost? (Charge of an electron $=-1.60\times10^{-19}$ C)' % sci(F18, 3) + EN_,
   '$%s$' % sci(N18, 2), ['$%s$' % sci(N18 / 2, 2), '$%s$' % sci(2 * N18, 2), '$%s$' % sci(N18 * 100, 2)],
   r'$Q=r\sqrt{4\pi\varepsilon_0F}=0.020\sqrt{4\pi(8.85\times10^{-12})(%s)}=%s$ C；$n=\dfrac{Q}{e}=%s$。$%s$ 是把 $Q$ 當作兩球的總電荷；$%s$ 是誤乘 2；$%s$ 是把 $r$ 用 2.0（cm）代入。' % (sci(F18, 3), sci(N18 * E, 2), sci(N18, 2), sci(N18 / 2, 2), sci(2 * N18, 2), sci(N18 * 100, 2)),
   r'$Q=r\sqrt{4\pi\varepsilon_0F}=0.020\sqrt{4\pi(8.85\times10^{-12})(%s)}=%s$ C; $n=\dfrac{Q}{e}=%s$. $%s$ treats $Q$ as the total charge of both spheres; $%s$ wrongly doubles; $%s$ uses 2.0 (cm) for $r$.' % (sci(F18, 3), sci(N18 * E, 2), sci(N18, 2), sci(N18 / 2, 2), sci(2 * N18, 2), sci(N18 * 100, 2)))

# c19
mc(T, 1, r'兩個點電荷之間的靜電力為 $8.0\times10^{-4}$ N。若兩者的距離減半，而電荷量不變，靜電力變為多少？',
   r'The electrostatic force between two point charges is $8.0\times10^{-4}$ N. If their separation is halved and the charges are unchanged, what does the force become?',
   NN(3.2e-3), [NN(1.6e-3), NN(4.0e-4), NN(2.0e-4)],
   r'$F\propto\dfrac{1}{r^2}$，$r$ 減半，$F$ 變為 4 倍：$4\times8.0\times10^{-4}=3.2\times10^{-3}$ N。$1.6\times10^{-3}$ N 是誤以為 $F\propto\dfrac{1}{r}$；其餘兩項是誤以為力會減小。',
   r'$F\propto\dfrac{1}{r^2}$; halving $r$ makes $F$ 4 times: $4\times8.0\times10^{-4}=3.2\times10^{-3}$ N. $1.6\times10^{-3}$ N assumes $F\propto\dfrac{1}{r}$; the other two wrongly assume the force decreases.')

# c20
mc(T, 2, r'一粒質子（電荷 $+e$，質量 $m$）和一粒 $\alpha$ 粒子（電荷 $+2e$，質量 $4m$）先後放在與同一個固定帶電原子核相距相同的位置。$\alpha$ 粒子所受靜電力引致的加速度是質子的多少倍？（不計其他力）',
   r'A proton (charge $+e$, mass $m$) and an $\alpha$ particle (charge $+2e$, mass $4m$) are placed, in turn, at the same distance from the same fixed charged nucleus. The acceleration of the $\alpha$ particle due to the electrostatic force is how many times that of the proton? (Ignore other forces.)',
   r'$\dfrac{1}{2}$', ['2', r'$\dfrac{1}{4}$', '8'],
   r'$F\propto q$：$\alpha$ 粒子受的力是質子的 2 倍；$a=\dfrac{F}{m}$，質量是 4 倍，故 $a$ 是 $\dfrac{2}{4}=\dfrac{1}{2}$ 倍。2 是漏了質量；$\dfrac{1}{4}$ 是漏了電荷；8 是把質量乘了上去。',
   r'$F\propto q$, so the force on the $\alpha$ particle is 2 times that on the proton; with $a=\dfrac{F}{m}$ and 4 times the mass, $a$ is $\dfrac{2}{4}=\dfrac{1}{2}$ times. 2 ignores the mass; $\dfrac{1}{4}$ ignores the charge; 8 multiplies by the mass.')

# c21
mcs(T, 1, r'兩個點電荷之間的靜電力為 $F$。下列哪些改變會令靜電力變為 $2F$？\\(1) 把其中一個電荷加倍，距離不變\\(2) 把兩者的距離減半，電荷不變\\(3) 把兩個電荷都加倍，並把距離加倍',
    r'The electrostatic force between two point charges is $F$. Which of the following changes would make the force $2F$?\\(1) Doubling one of the charges, keeping the separation unchanged\\(2) Halving the separation, keeping the charges unchanged\\(3) Doubling both charges and doubling the separation',
    '1', ['1', '2', '13', '123'],
    r'(1) $F\propto Q_1Q_2$，變為 $2F$，正確。(2) $F\propto\dfrac{1}{r^2}$，變為 $4F$。(3) $\dfrac{2\times2}{2^2}=1$，力不變。',
    r'(1) $F\propto Q_1Q_2$ gives $2F$: correct. (2) $F\propto\dfrac{1}{r^2}$ gives $4F$. (3) $\dfrac{2\times2}{2^2}=1$: the force is unchanged.')

# c22
mc(T, 1, r'一名學生量度兩個帶電細小球體在不同距離 $r$ 時的靜電力 $F$，兩球的電荷量保持不變。下表是部分結果。表中 X 的數值應是多少？',
   r'A student measures the electrostatic force $F$ between two small charged spheres at different separations $r$, keeping the charges unchanged. The table shows some of the results. What should the value X in the table be?',
   '4.0', ['12', '18', '1.3'],
   r'$F\propto\dfrac{1}{r^2}$：$r$ 由 2.0 cm 增至 6.0 cm（3 倍），$F$ 變為 $\dfrac{1}{9}$：$\dfrac{36}{9}=4.0$ mN（亦可用 $Fr^2$ 不變檢查：$36\times2.0^2=9.0\times4.0^2=4.0\times6.0^2$）。12 是誤以為 $F\propto\dfrac{1}{r}$；18 是用了 $r$ 的差；1.3 是誤以為 $F\propto\dfrac{1}{r^3}$。',
   r'$F\propto\dfrac{1}{r^2}$: $r$ increases from 2.0 cm to 6.0 cm (3 times), so $F$ becomes $\dfrac{1}{9}$: $\dfrac{36}{9}=4.0$ mN (check: $Fr^2$ is constant, $36\times2.0^2=9.0\times4.0^2=4.0\times6.0^2$). 12 assumes $F\propto\dfrac{1}{r}$; 18 uses the difference in $r$; 1.3 assumes $F\propto\dfrac{1}{r^3}$.',
   fig_zh=tab([[r'$r$ / cm', '2.0', '4.0', '6.0'], [r'$F$ / mN', '36', '9.0', 'X']], '|c|c|c|c|'),
   fig_en=tab([[r'$r$ / cm', '2.0', '4.0', '6.0'], [r'$F$ / mN', '36', '9.0', 'X']], '|c|c|c|c|'))

# c23
sl23 = 0.010 / 100
Q23 = math.sqrt(sl23 / K)
mc(T, 3, r'兩個相同的細小球體帶等量的同號電荷 $Q$。一名學生改變兩者的距離 $r$，量度靜電力 $F$，然後繪畫 $F$ 對 $\dfrac{1}{r^2}$ 的線圖，如圖所示。$Q$ 的量值約是多少？' + EZ,
   r'Two identical small spheres carry equal charges $Q$ of the same sign. A student varies their separation $r$, measures the electrostatic force $F$ and plots $F$ against $\dfrac{1}{r^2}$, as shown. What is the approximate magnitude of $Q$?' + EN_,
   NN(Q23, 2, 'C'), [NN(Q23 ** 2, 2, 'C'), NN(sl23, 2, 'C'), NN(2 * Q23, 2, 'C')],
   r'斜率 $=\dfrac{Q^2}{4\pi\varepsilon_0}=\dfrac{40\times10^{-3}}{400}=1.0\times10^{-4}$ N m$^2$，$Q=\sqrt{4\pi(8.85\times10^{-12})(1.0\times10^{-4})}=%s$ C。$%s$ C 是忘記開方；$1.0\times10^{-4}$ C 是把斜率當作電荷；$%s$ C 是誤乘 2。' % (sci(Q23, 2), sci(Q23 ** 2, 2), sci(2 * Q23, 2)),
   r'Slope $=\dfrac{Q^2}{4\pi\varepsilon_0}=\dfrac{40\times10^{-3}}{400}=1.0\times10^{-4}$ N m$^2$, so $Q=\sqrt{4\pi(8.85\times10^{-12})(1.0\times10^{-4})}=%s$ C. $%s$ C: square root not taken; $1.0\times10^{-4}$ C: slope taken as the charge; $%s$ C: wrongly doubled.' % (sci(Q23, 2), sci(Q23 ** 2, 2), sci(2 * Q23, 2)),
   fig_zh=graphfig(5, 5, [100, 200, 300, 400], [10, 20, 30, 40], 100, 10, r'$\dfrac{1}{r^2}$ / m$^{-2}$', r'$F$ / $10^{-3}$ N'),
   fig_en=graphfig(5, 5, [100, 200, 300, 400], [10, 20, 30, 40], 100, 10, r'$\dfrac{1}{r^2}$ / m$^{-2}$', r'$F$ / $10^{-3}$ N'))

# c25
F25 = coul(4e-6, 2e-6, 0.50)
F25b = K * 8e-12 / 0.50
mc(T, 1, r'點電荷 X 帶 $+4.0\ \mu$C，點電荷 Y 帶 $-2.0\ \mu$C，兩者相距 0.50 m。下列哪一項正確描述兩者之間的靜電力？' + EZ,
   r'Point charge X carries $+4.0\ \mu$C and point charge Y carries $-2.0\ \mu$C. They are 0.50 m apart. Which of the following correctly describes the electrostatic force between them?' + EN_,
   ('%s N，互相吸引' % sf(F25, 2), '%s N, attractive' % sf(F25, 2)),
   [('%s N，互相排斥' % sf(F25, 2), '%s N, repulsive' % sf(F25, 2)), ('%s N，互相吸引' % sf(F25b, 2), '%s N, attractive' % sf(F25b, 2)), ('%s N，互相排斥' % sf(F25b, 2), '%s N, repulsive' % sf(F25b, 2))],
   r'$F=%s=%s$ N；異號電荷互相吸引。%s N 是 $r$ 沒有平方。' % (cf(r'4.0\times10^{-6}', r'2.0\times10^{-6}', '0.50'), sf(F25, 2), sf(F25b, 2)),
   r'$F=%s=%s$ N; unlike charges attract. %s N comes from not squaring $r$.' % (cf(r'4.0\times10^{-6}', r'2.0\times10^{-6}', '0.50'), sf(F25, 2), sf(F25b, 2)),
   fig=linefig([(0, '+', 'X', r'$+4.0\ \mu$C'), (3.6, '-', 'Y', r'$-2.0\ \mu$C')], [(0, 3.6, '0.50 m')]))

# c27
q27 = 2.4e-3 * 0.03 ** 2 / (K * 12e-9)
q27b = 2.4e-3 * 0.03 / (K * 12e-9)
q27c = 2.4e-3 * 9 / (K * 12e-9)
mc(T, 2, r'點電荷 X 帶 $+12$ nC，與另一個點電荷 Y 相距 3.0 cm。X 和 Y 互相吸引的力為 $2.4\times10^{-3}$ N。Y 所帶的電荷是多少？' + EZ,
   r'Point charge X carries $+12$ nC and is 3.0 cm from another point charge Y. X and Y attract each other with a force of $2.4\times10^{-3}$ N. What is the charge on Y?' + EN_,
   '$-%s$ C' % sci(q27, 2), ['$+%s$ C' % sci(q27, 2), '$-%s$ C' % sci(q27b, 2), '$-%s$ C' % sci(q27c, 2)],
   r'$Q_Y=\dfrac{4\pi\varepsilon_0Fr^2}{Q_X}=\dfrac{4\pi(8.85\times10^{-12})(2.4\times10^{-3})(0.030)^2}{12\times10^{-9}}=%s$ C；互相吸引，故 Y 帶負電。$+%s$ C 的正負號錯；$-%s$ C 是 $r$ 沒有平方；$-%s$ C 是 $r$ 用了 3.0（cm）。' % (sci(q27, 2), sci(q27, 2), sci(q27b, 2), sci(q27c, 2)),
   r'$Q_Y=\dfrac{4\pi\varepsilon_0Fr^2}{Q_X}=\dfrac{4\pi(8.85\times10^{-12})(2.4\times10^{-3})(0.030)^2}{12\times10^{-9}}=%s$ C; the force is attractive, so Y is negative. $+%s$ C has the wrong sign; $-%s$ C does not square $r$; $-%s$ C uses 3.0 (cm) for $r$.' % (sci(q27, 2), sci(q27, 2), sci(q27b, 2), sci(q27c, 2)))

# c28
mc(T, 3, r'兩個相同的細小金屬球分別帶 $+Q$ 和 $-3Q$，相距 $r$ 時互相吸引的力為 $F$。把兩球互相接觸，然後分開。兩球相距多遠時，它們之間的力的量值再次等於 $F$？',
   r'Two identical small metal spheres carry $+Q$ and $-3Q$. When they are $r$ apart, they attract each other with a force $F$. The spheres are made to touch and are then separated. At what separation is the magnitude of the force between them equal to $F$ again?',
   r'$\dfrac{r}{\sqrt{3}}$', [r'$\dfrac{r}{3}$', r'$\sqrt{3}\,r$', r'$\dfrac{2r}{\sqrt{3}}$'],
   r'接觸後每球帶 $\dfrac{+Q-3Q}{2}=-Q$。$\dfrac{Q\cdot Q}{{r^{\prime}}^2}=\dfrac{Q\cdot3Q}{r^2}$，$r^{\prime}=\dfrac{r}{\sqrt{3}}$。$\dfrac{r}{3}$ 是忘記開方；$\sqrt{3}\,r$ 是把關係倒轉；$\dfrac{2r}{\sqrt{3}}$ 是忘記正負電荷抵消，誤以為每球帶 $2Q$。',
   r'After touching, each sphere carries $\dfrac{+Q-3Q}{2}=-Q$. $\dfrac{Q\cdot Q}{{r^{\prime}}^2}=\dfrac{Q\cdot3Q}{r^2}$ gives $r^{\prime}=\dfrac{r}{\sqrt{3}}$. $\dfrac{r}{3}$: no square root; $\sqrt{3}\,r$: relation inverted; $\dfrac{2r}{\sqrt{3}}$: forgets the charges cancel and takes $2Q$ on each.')

# c29
F29 = coul(E, E, 3.1e-10)
mc(T, 1, r'在氯化鉀晶體中，一個鉀離子 K$^+$（電荷 $+e$）與相鄰的氯離子 Cl$^-$（電荷 $-e$）相距 $3.1\times10^{-10}$ m。兩者之間靜電力的量值是多少？（$e=1.60\times10^{-19}$ C）' + EZ,
   r'In a potassium chloride crystal, a potassium ion K$^+$ (charge $+e$) is $3.1\times10^{-10}$ m from a neighbouring chloride ion Cl$^-$ (charge $-e$). What is the magnitude of the electrostatic force between them? ($e=1.60\times10^{-19}$ C)' + EN_,
   NN(F29), [NN(K * E * E / 3.1e-10), NN(K * E / 3.1e-10 ** 2), NN(E * E / (EPS * 3.1e-10 ** 2))],
   r'$F=%s=%s$ N。$%s$ N 是 $r$ 沒有平方；$%s$ N 是電荷沒有平方；$%s$ N 是漏了 $4\pi$。' % (cf(r'1.60\times10^{-19}', r'1.60\times10^{-19}', r'3.1\times10^{-10}'), sci(F29, 2), sci(K * E * E / 3.1e-10, 2), sci(K * E / 3.1e-10 ** 2, 2), sci(E * E / (EPS * 3.1e-10 ** 2), 2)),
   r'$F=%s=%s$ N. $%s$ N: $r$ not squared; $%s$ N: charge not squared; $%s$ N: $4\pi$ omitted.' % (cf(r'1.60\times10^{-19}', r'1.60\times10^{-19}', r'3.1\times10^{-10}'), sci(F29, 2), sci(K * E * E / 3.1e-10, 2), sci(K * E / 3.1e-10 ** 2, 2), sci(E * E / (EPS * 3.1e-10 ** 2), 2)))

# c30
mc(T, 2, r'兩個點電荷相距 $r$ 時，彼此之間的靜電力為 $F$。現把其中一個電荷加倍，另一個不變。兩者應相距多遠，靜電力才會是 $\dfrac{F}{2}$？',
   r'The electrostatic force between two point charges a distance $r$ apart is $F$. One charge is now doubled and the other is unchanged. At what separation would the force be $\dfrac{F}{2}$?',
   '$2r$', ['$4r$', r'$\sqrt{2}\,r$', r'$\dfrac{r}{2}$'],
   r'$\dfrac{F^{\prime}}{F}=\dfrac{2}{(r^{\prime}/r)^2}=\dfrac{1}{2}$，$\left(\dfrac{r^{\prime}}{r}\right)^2=4$，$r^{\prime}=2r$。$4r$ 是忘記開方；$\sqrt{2}\,r$ 只令力回到 $F$；$\dfrac{r}{2}$ 會令力增大。',
   r'$\dfrac{F^{\prime}}{F}=\dfrac{2}{(r^{\prime}/r)^2}=\dfrac{1}{2}$, so $\left(\dfrac{r^{\prime}}{r}\right)^2=4$ and $r^{\prime}=2r$. $4r$: no square root; $\sqrt{2}\,r$ only brings the force back to $F$; $\dfrac{r}{2}$ increases the force.')

# c31
mc(T, 3, r'一個帶電小球 A 以絕緣線懸掛。另一個帶電小球 B 固定在絕緣支架上，與 A 位於同一水平。A 靜止時，絕緣線與鉛垂線成 $\theta$，如圖所示。現移動 B，使 A 再次靜止時，兩球仍位於同一水平，而兩球心的距離是原來的一半。絕緣線與鉛垂線的新夾角 $\theta^{\prime}$ 符合下列哪一項？',
   r'A charged small ball A hangs from an insulating thread. Another charged small ball B is fixed on an insulating stand at the same level as A. When A is at rest, the thread makes an angle $\theta$ with the vertical, as shown. B is now moved so that when A comes to rest again, the two balls are still at the same level and the separation of their centres is half the original value. Which of the following is satisfied by the new angle $\theta^{\prime}$ between the thread and the vertical?',
   r'$\tan\theta^{\prime}=4\tan\theta$', [r'$\theta^{\prime}=4\theta$', r'$\tan\theta^{\prime}=2\tan\theta$', r'$\theta^{\prime}=2\theta$'],
   r'$\tan\theta=\dfrac{F}{mg}$，故 $\tan\theta\propto F\propto\dfrac{1}{r^2}$。距離減半，$F$ 變為 4 倍，$\tan\theta^{\prime}=4\tan\theta$。角度本身並不與力成正比，所以 $\theta^{\prime}=4\theta$ 不對；$2\tan\theta$ 是誤以為 $F\propto\dfrac{1}{r}$。',
   r'$\tan\theta=\dfrac{F}{mg}$, so $\tan\theta\propto F\propto\dfrac{1}{r^2}$. Halving the separation makes $F$ 4 times, so $\tan\theta^{\prime}=4\tan\theta$. The angle itself is not proportional to the force, so $\theta^{\prime}=4\theta$ is wrong; $2\tan\theta$ assumes $F\propto\dfrac{1}{r}$.',
   **F2(hangfig, vis=14))

# c32
mcs(T, 2, r'考慮以下三對粒子，每對粒子的距離都是 $r$：兩粒質子；兩粒電子；一粒質子和一粒電子。下列哪些敘述正確？\\(1) 三對粒子之間的靜電力量值相同。\\(2) 兩粒質子之間及兩粒電子之間的力都是斥力。\\(3) 在質子和電子那一對中，電子的加速度量值較大。',
   r'Consider the following three pairs of particles, each pair being a distance $r$ apart: two protons; two electrons; a proton and an electron. Which of the following statements is/are correct?\\(1) The magnitudes of the electrostatic forces in the three pairs are the same.\\(2) The forces between the two protons and between the two electrons are both repulsive.\\(3) In the proton–electron pair, the electron has the larger magnitude of acceleration.',
   '123', ['12', '13', '23', '123'],
   r'(1) 三對粒子的電荷量值都是 $e$，距離相同，$F=\dfrac{e^2}{4\pi\varepsilon_0r^2}$ 相同。(2) 同號電荷互相排斥。(3) 兩者受力大小相等，電子質量遠小於質子，$a=\dfrac{F}{m}$ 較大。三項都正確。',
   r'(1) All particles have charge of magnitude $e$ and the separation is the same, so $F=\dfrac{e^2}{4\pi\varepsilon_0r^2}$ is the same. (2) Like charges repel. (3) The forces are equal in magnitude and the electron’s mass is much smaller, so $a=\dfrac{F}{m}$ is larger. All are correct.')

# c33
F33 = 7.5e-4 * (3.0 / 5.0) ** 2
mc(T, 1, r'兩個帶電細小球體相距 3.0 cm 時，彼此之間的靜電力為 $7.5\times10^{-4}$ N。兩球的電荷量不變，把距離增至 5.0 cm。靜電力變為多少？',
   r'The electrostatic force between two small charged spheres 3.0 cm apart is $7.5\times10^{-4}$ N. The charges are unchanged and the separation is increased to 5.0 cm. What does the force become?',
   NN(F33), [NN(7.5e-4 * 3 / 5), NN(7.5e-4 * 5 / 3), NN(7.5e-4 * (5 / 3) ** 2)],
   r'$F^{\prime}=7.5\times10^{-4}\times\left(\dfrac{3.0}{5.0}\right)^2=%s$ N。$%s$ N 是誤以為 $F\propto\dfrac{1}{r}$；其餘兩項是把比例倒轉。' % (sci(F33, 2), sci(7.5e-4 * 3 / 5, 2)),
   r'$F^{\prime}=7.5\times10^{-4}\times\left(\dfrac{3.0}{5.0}\right)^2=%s$ N. $%s$ N assumes $F\propto\dfrac{1}{r}$; the other two invert the ratio.' % (sci(F33, 2), sci(7.5e-4 * 3 / 5, 2)))

# c34
mc(T, 1, r'點電荷 $+2.0\ \mu$C 和 $+3.0\ \mu$C 相距 3.0 cm。下列哪一條算式可以求得兩者之間靜電力的量值（單位：N）？（$\varepsilon_0$ 為真空電容率）',
   r'Point charges of $+2.0\ \mu$C and $+3.0\ \mu$C are 3.0 cm apart. Which of the following expressions gives the magnitude of the electrostatic force between them (in N)? ($\varepsilon_0$ is the permittivity of free space.)',
   r'$\dfrac{(2.0\times10^{-6})(3.0\times10^{-6})}{4\pi\varepsilon_0(0.030)^2}$',
   [r'$\dfrac{(2.0\times10^{-6})(3.0\times10^{-6})}{4\pi\varepsilon_0(0.030)}$', r'$\dfrac{(2.0\times10^{-6})(3.0\times10^{-6})}{4\pi\varepsilon_0(3.0)^2}$', r'$\dfrac{(2.0\times10^{-9})(3.0\times10^{-9})}{4\pi\varepsilon_0(0.030)^2}$'],
   r'$\mu$C $=10^{-6}$ C，3.0 cm $=0.030$ m，而且距離要平方。其餘三項分別是距離沒有平方、距離沒有換成 m、把 $\mu$C 當作 $10^{-9}$ C。',
   r'$\mu$C $=10^{-6}$ C, 3.0 cm $=0.030$ m, and the distance must be squared. The others: distance not squared, distance not converted to m, $\mu$C taken as $10^{-9}$ C.')

# c35
mc(T, 2, r'把總電荷 $+Q$ 分給兩個細小金屬球，一個帶 $q$，另一個帶 $Q-q$。兩球放在固定的距離。$q$ 是多少時，兩球之間的靜電力最大？',
   r'A total charge $+Q$ is shared between two small metal spheres, one carrying $q$ and the other $Q-q$. The spheres are placed at a fixed separation. For what value of $q$ is the electrostatic force between them the greatest?',
   r'$\dfrac{Q}{2}$', [r'$\dfrac{Q}{4}$', r'$\dfrac{Q}{3}$', '$Q$'],
   r'$F\propto q(Q-q)$。試代入：$q=\dfrac{Q}{2}$ 時乘積 $=\dfrac{Q^2}{4}$；$\dfrac{Q}{3}$ 時 $=\dfrac{2Q^2}{9}$；$\dfrac{Q}{4}$ 時 $=\dfrac{3Q^2}{16}$；$q=Q$ 時另一球不帶電，力為零。故兩球平分電荷時力最大。',
   r'$F\propto q(Q-q)$. Trying values: $q=\dfrac{Q}{2}$ gives $\dfrac{Q^2}{4}$; $\dfrac{Q}{3}$ gives $\dfrac{2Q^2}{9}$; $\dfrac{Q}{4}$ gives $\dfrac{3Q^2}{16}$; $q=Q$ leaves the other sphere uncharged, so the force is zero. The force is greatest when the charge is shared equally.')

# c36
mc(T, 3, r'在一個簡單的原子模型中，一粒電子在質子的靜電力作用下，以速率 $v$ 繞質子作半徑為 $r$ 的勻速圓周運動。若電子改為以半徑 $2r$ 作勻速圓周運動，它的速率是多少？',
   r'In a simple model of an atom, an electron moves in uniform circular motion of radius $r$ about a proton at speed $v$, under the electrostatic force of the proton. If the electron instead moves in uniform circular motion of radius $2r$, what is its speed?',
   r'$\dfrac{v}{\sqrt{2}}$', [r'$\dfrac{v}{2}$', r'$\dfrac{v}{4}$', r'$\sqrt{2}\,v$'],
   r'靜電力提供向心力：$\dfrac{e^2}{4\pi\varepsilon_0r^2}=\dfrac{mv^2}{r}$，故 $v^2\propto\dfrac{1}{r}$。半徑加倍，$v$ 變為 $\dfrac{v}{\sqrt{2}}$。$\dfrac{v}{4}$ 是把速率當作與力成正比；$\dfrac{v}{2}$ 是忘記開方。',
   r'The electrostatic force provides the centripetal force: $\dfrac{e^2}{4\pi\varepsilon_0r^2}=\dfrac{mv^2}{r}$, so $v^2\propto\dfrac{1}{r}$. Doubling the radius gives $\dfrac{v}{\sqrt{2}}$. $\dfrac{v}{4}$ takes $v$ proportional to the force; $\dfrac{v}{2}$ forgets the square root.')

# ======================================================================
#  multi — MC
# ======================================================================
T = 'multi'
DIRZ = {'R': '向右', 'L': '向左'}

# m1
fa = coul(4e-9, 1e-9, 0.02); fb = coul(4e-9, 1e-9, 0.04)
mc(T, 2, r'點電荷 X 和 Y 各帶 $+4.0$ nC，相距 6.0 cm。一個 $+1.0$ nC 的點電荷放在 X 和 Y 連線上的 P 點，P 與 X 相距 2.0 cm，如圖所示。P 點的電荷所受的合力是多少？' + EZ,
   r'Point charges X and Y each carry $+4.0$ nC and are 6.0 cm apart. A $+1.0$ nC point charge is placed at P on the line XY, 2.0 cm from X, as shown. What is the net force on the charge at P?' + EN_,
   ('$%s$ N，指向 Y' % sci(fa - fb, 2), '$%s$ N, towards Y' % sci(fa - fb, 2)),
   [('$%s$ N，指向 X' % sci(fa - fb, 2), '$%s$ N, towards X' % sci(fa - fb, 2)), ('$%s$ N，指向 Y' % sci(fa + fb, 2), '$%s$ N, towards Y' % sci(fa + fb, 2)), ('$%s$ N，指向 X' % sci(fa + fb, 2), '$%s$ N, towards X' % sci(fa + fb, 2))],
   r'X 的斥力 $=%s=%s$ N（指向 Y）；Y 的斥力 $=%s$ N（指向 X）。合力 $=%s$ N，指向 Y。$%s$ N 是把兩力直接相加，忽略方向相反。' % (cf(r'4.0\times10^{-9}', r'1.0\times10^{-9}', '0.020'), sci(fa, 3), sci(fb, 3), sci(fa - fb, 2), sci(fa + fb, 2)),
   r'Repulsion by X $=%s=%s$ N (towards Y); repulsion by Y $=%s$ N (towards X). Net force $=%s$ N, towards Y. $%s$ N adds the forces, ignoring that they are opposite.' % (cf(r'4.0\times10^{-9}', r'1.0\times10^{-9}', '0.020'), sci(fa, 3), sci(fb, 3), sci(fa - fb, 2), sci(fa + fb, 2)),
   fig=linefig([(0, '+', 'X', '$+4.0$ nC'), (1.6, '+', 'P', '$+1.0$ nC'), (4.8, '+', 'Y', '$+4.0$ nC')], [(0, 1.6, '2.0 cm'), (1.6, 4.8, '4.0 cm')], dy=-1.0))

# m2
mc(T, 2, r'點電荷 $+Q$ 和 $-2Q$ 分別固定在 X 和 Y，XY $=d$。一個點電荷 $+q$ 放在 XY 延長線上的 Z，YZ $=d$，如圖所示。設 $F=\dfrac{Qq}{4\pi\varepsilon_0d^2}$。$+q$ 所受的合力是多少？',
   r'Point charges $+Q$ and $-2Q$ are fixed at X and Y, with XY $=d$. A point charge $+q$ is placed at Z on XY produced, with YZ $=d$, as shown. Let $F=\dfrac{Qq}{4\pi\varepsilon_0d^2}$. What is the net force on $+q$?',
   (r'$\dfrac{7}{4}F$，指向 Y', r'$\dfrac{7}{4}F$, towards Y'),
   [(r'$\dfrac{9}{4}F$，指向 Y', r'$\dfrac{9}{4}F$, towards Y'), (r'$\dfrac{7}{4}F$，背離 Y', r'$\dfrac{7}{4}F$, away from Y'), (r'$\dfrac{3}{2}F$，指向 Y', r'$\dfrac{3}{2}F$, towards Y')],
   r'$-2Q$ 吸引 $+q$：$2F$，指向 Y；$+Q$ 排斥 $+q$，距離 $2d$：$\dfrac{F}{4}$，背離 Y。合力 $=2F-\dfrac{F}{4}=\dfrac{7}{4}F$，指向 Y。$\dfrac{9}{4}F$ 是把兩力相加；$\dfrac{3}{2}F$ 是 $2d$ 沒有平方。',
   r'$-2Q$ attracts $+q$: $2F$ towards Y; $+Q$ repels $+q$ at distance $2d$: $\dfrac{F}{4}$ away from Y. Net $=2F-\dfrac{F}{4}=\dfrac{7}{4}F$ towards Y. $\dfrac{9}{4}F$ adds the forces; $\dfrac{3}{2}F$ does not square $2d$.',
   fig=linefig([(0, '+', 'X', '$+Q$'), (2.4, '-', 'Y', '$-2Q$'), (4.8, '+', 'Z', '$+q$')], [(0, 2.4, '$d$'), (2.4, 4.8, '$d$')]))

# m3
fA = coul(6e-9, 2e-9, 0.03); fB = coul(4e-9, 2e-9, 0.04); fn = math.hypot(fA, fB)
mc(T, 2, r'一個 $+2.0$ nC 的點電荷放在 P。點電荷 A（$+6.0$ nC）在 P 的左方 3.0 cm，點電荷 B（$+4.0$ nC）在 P 的正下方 4.0 cm，如圖所示。P 點的電荷所受合力的量值是多少？' + EZ,
   r'A $+2.0$ nC point charge is placed at P. Point charge A ($+6.0$ nC) is 3.0 cm to the left of P, and point charge B ($+4.0$ nC) is 4.0 cm directly below P, as shown. What is the magnitude of the net force on the charge at P?' + EN_,
   NN(fn), [NN(fA + fB), NN(fA - fB), NN(coul(10e-9, 2e-9, 0.05))],
   r'$F_A=%s$ N（向右），$F_B=%s$ N（向上），兩力互相垂直：$F=\sqrt{F_A^2+F_B^2}=%s$ N。$%s$ N 是直接相加；$%s$ N 是相減；$%s$ N 是誤把兩電荷合併放在 5.0 cm 外。' % (sci(fA, 3), sci(fB, 3), sci(fn, 2), sci(fA + fB, 2), sci(fA - fB, 2), sci(coul(10e-9, 2e-9, 0.05), 2)),
   r'$F_A=%s$ N (to the right), $F_B=%s$ N (upwards). They are perpendicular: $F=\sqrt{F_A^2+F_B^2}=%s$ N. $%s$ N adds them directly; $%s$ N subtracts them; $%s$ N wrongly treats both charges as one at 5.0 cm.' % (sci(fA, 3), sci(fB, 3), sci(fn, 2), sci(fA + fB, 2), sci(fA - fB, 2), sci(coul(10e-9, 2e-9, 0.05), 2)),
   fig=rightfig(('+', 'P'), ('+', 'A'), ('+', 'B'), -2.4, -3.2, '3.0 cm', '4.0 cm'))

# m4
mc(T, 2, r'點電荷 $+Q$ 和 $+9Q$ 固定在相距 8.0 cm 的兩點。在兩者的連線上，一個細小正電荷應放在哪裏，所受的合力才會是零？',
   r'Point charges $+Q$ and $+9Q$ are fixed 8.0 cm apart. Where on the line joining them should a small positive charge be placed so that the net force on it is zero?',
   ('兩者之間，與 $+Q$ 相距 2.0 cm', 'Between them, 2.0 cm from $+Q$'),
   [('兩者之間，與 $+Q$ 相距 6.0 cm', 'Between them, 6.0 cm from $+Q$'), ('兩者之間，與 $+Q$ 相距 0.80 cm', 'Between them, 0.80 cm from $+Q$'), ('兩者的中點', 'At the midpoint')],
   r'設與 $+Q$ 相距 $x$：$\dfrac{Q}{x^2}=\dfrac{9Q}{(8.0-x)^2}$，$8.0-x=3x$，$x=2.0$ cm。合力為零的點靠近電荷較小的一方。6.0 cm 是靠錯了一方；0.80 cm 是誤以為 $F\propto\dfrac{1}{r}$。',
   r'Let the point be $x$ from $+Q$: $\dfrac{Q}{x^2}=\dfrac{9Q}{(8.0-x)^2}$, $8.0-x=3x$, $x=2.0$ cm. The point is nearer the smaller charge. 6.0 cm is on the wrong side; 0.80 cm assumes $F\propto\dfrac{1}{r}$.')

# m5
mc(T, 3, r'點電荷 $+4Q$ 和 $-Q$ 固定在相距 $d$ 的兩點，如圖所示。在兩者連線（及其延長線）上，一個細小正電荷應放在哪裏，所受的合力才會是零？',
   r'Point charges $+4Q$ and $-Q$ are fixed a distance $d$ apart, as shown. Where on the line through them should a small positive charge be placed so that the net force on it is zero?',
   ('在 $-Q$ 的外側，與 $-Q$ 相距 $d$', 'Outside $-Q$ (on the far side from $+4Q$), a distance $d$ from $-Q$'),
   [(r'在兩者之間，與 $-Q$ 相距 $\dfrac{d}{3}$', r'Between them, $\dfrac{d}{3}$ from $-Q$'), ('在 $+4Q$ 的外側，與 $+4Q$ 相距 $d$', 'Outside $+4Q$ (on the far side from $-Q$), a distance $d$ from $+4Q$'), ('在 $-Q$ 的外側，與 $-Q$ 相距 $2d$', 'Outside $-Q$ (on the far side from $+4Q$), a distance $2d$ from $-Q$')],
   r'兩者之間，兩力同向（都指向 $-Q$），不可能抵消。兩力反向的位置在兩電荷外側，而且要靠近較小的 $-Q$。設與 $-Q$ 相距 $x$：$\dfrac{4Q}{(d+x)^2}=\dfrac{Q}{x^2}$，$d+x=2x$，$x=d$。「兩者之間 $\dfrac{d}{3}$」是當作同號電荷處理；「與 $-Q$ 相距 $2d$」是把 $d+x$ 當作所求距離。',
   r'Between the charges both forces point towards $-Q$ and cannot cancel. The forces are opposite only outside the charges, and the point must be nearer the smaller charge $-Q$. With $x$ from $-Q$: $\dfrac{4Q}{(d+x)^2}=\dfrac{Q}{x^2}$, $d+x=2x$, $x=d$. “Between them, $\dfrac{d}{3}$” treats the charges as like charges; “$2d$ from $-Q$” mistakes $d+x$ for the answer.',
   fig=linefig([(0, '+', None, '$+4Q$'), (2.6, '-', None, '$-Q$')], [(0, 2.6, '$d$')]))

# m6
mcs(T, 2, r'兩個帶正電的點電荷 X 和 Y 固定在一條直線上，X 的電荷比 Y 的大。在兩者之間的 N 點，一個細小測試電荷所受的合力為零。下列哪些敘述正確？\\(1) 若改用一個帶負電的測試電荷，N 點的位置不變。\\(2) 若測試電荷的電荷量加倍，N 點的位置不變。\\(3) N 點較接近 X。',
   r'Two positive point charges X and Y are fixed on a straight line, and the charge of X is larger than that of Y. At a point N between them, the net force on a small test charge is zero. Which of the following statements is/are correct?\\(1) If a negative test charge is used instead, the position of N is unchanged.\\(2) If the charge of the test charge is doubled, the position of N is unchanged.\\(3) N is closer to X.',
   '12', ['1', '12', '13', '123'],
   r'在 N 點 $\dfrac{Q_Xq}{x^2}=\dfrac{Q_Yq}{(d-x)^2}$，$q$ 在兩邊消去，所以 N 的位置與測試電荷的正負及大小無關：(1)、(2) 正確。$Q_X>Q_Y$，所以 N 較接近電荷較小的 Y，(3) 錯。',
   r'At N, $\dfrac{Q_Xq}{x^2}=\dfrac{Q_Yq}{(d-x)^2}$; $q$ cancels, so N does not depend on the sign or size of the test charge: (1) and (2) are correct. Since $Q_X>Q_Y$, N is closer to the smaller charge Y, so (3) is wrong.')

# m7
mc(T, 2, r'三個點電荷各帶 $+Q$，固定在一個等邊三角形的三個頂點。任何兩個電荷之間靜電力的量值為 $F$。作用於其中一個電荷的合力量值是多少？',
   r'Three point charges, each $+Q$, are fixed at the vertices of an equilateral triangle. The magnitude of the electrostatic force between any two of them is $F$. What is the magnitude of the net force on one of the charges?',
   r'$\sqrt{3}\,F$', ['$2F$', '$F$', '0'],
   r'兩個斥力各為 $F$，夾角 $60^\circ$。合力 $=2F\cos30^\circ=\sqrt{3}\,F$。$2F$ 是直接相加，忽略方向；$F$ 是誤用了 $120^\circ$ 夾角。',
   r'The two repulsive forces, each $F$, are $60^\circ$ apart. Net force $=2F\cos30^\circ=\sqrt{3}\,F$. $2F$ adds them ignoring direction; $F$ wrongly uses an angle of $120^\circ$.',
   fig=trifig([('+', 'A', '$+Q$'), ('+', 'B', '$+Q$'), ('+', 'C', '$+Q$')], ''))

# m8
mc(T, 3, r'點電荷 $+Q$、$+Q$ 和 $-Q$ 分別固定在等邊三角形的頂點 A、B 和 C，如圖所示。任何兩個電荷之間靜電力的量值為 $F$。作用於 A 的電荷的合力量值是多少？',
   r'Point charges $+Q$, $+Q$ and $-Q$ are fixed at vertices A, B and C of an equilateral triangle respectively, as shown. The magnitude of the electrostatic force between any two of the charges is $F$. What is the magnitude of the net force on the charge at A?',
   '$F$', [r'$\sqrt{3}\,F$', '$2F$', '0'],
   r'A 受 B 的斥力（沿 BA 方向，背離 B）及 C 的引力（沿 AC 方向，指向 C）。這兩個方向的夾角是 $120^\circ$，兩力各為 $F$，合力 $=2F\cos60^\circ=F$（方向與 BC 平行）。$\sqrt{3}\,F$ 是作用於 C 的合力；$2F$ 是直接相加。',
   r'A is repelled by B (along BA, away from B) and attracted by C (along AC, towards C). These directions are $120^\circ$ apart; each force is $F$, so the net force $=2F\cos60^\circ=F$ (parallel to BC). $\sqrt{3}\,F$ is the net force on C; $2F$ adds them directly.',
   fig=trifig([('+', 'A', '$+Q$'), ('+', 'B', '$+Q$'), ('-', 'C', '$-Q$')], ''))

# m9
mc(T, 1, r'在圖中的正方形方格上，兩個相同的正點電荷固定在 X 和 Y。一個細小正電荷放在 P 點。P 點的電荷所受合力的方向是怎樣的？',
   r'On the square grid shown, two identical positive point charges are fixed at X and Y. A small positive charge is placed at P. What is the direction of the net force on the charge at P?',
   (r'指向右下方，與水平成 $45^\circ$', r'Towards the lower right, at $45^\circ$ to the horizontal'),
   [(r'指向左上方，與水平成 $45^\circ$', r'Towards the upper left, at $45^\circ$ to the horizontal'), (r'指向右上方，與水平成 $45^\circ$', r'Towards the upper right, at $45^\circ$ to the horizontal'), (r'指向左下方，與水平成 $45^\circ$', r'Towards the lower left, at $45^\circ$ to the horizontal')],
   r'X 在 P 的左方，斥力向右；Y 在 P 的正上方，斥力向下。兩者距離相同，兩力大小相等，合力指向右下方，與水平成 $45^\circ$。「左上方」是把斥力當作引力。',
   r'X is to the left of P, so its repulsion is to the right; Y is directly above P, so its repulsion is downwards. The distances are equal, so the forces are equal and the net force is towards the lower right at $45^\circ$. “Upper left” treats the repulsions as attractions.',
   fig=gridfig(5, 4, [(0, 1, '+', 'X', 'left'), (3, 4, '+', 'Y', 'above')], pts=[(3, 1, 'P', 'below right')]))

# m10
mc(T, 2, r'點電荷 $+2Q$、$-Q$ 和 $+Q$ 分別固定在一條直線上的 X、Y 和 Z，XY $=$ YZ $=d$，如圖所示。Y 與 Z 之間靜電力的量值為 $F$。作用於 Z 的電荷的合力是多少？',
   r'Point charges $+2Q$, $-Q$ and $+Q$ are fixed at X, Y and Z on a straight line, with XY $=$ YZ $=d$, as shown. The magnitude of the electrostatic force between Y and Z is $F$. What is the net force on the charge at Z?',
   (r'$\dfrac{F}{2}$，指向 Y', r'$\dfrac{F}{2}$, towards Y'),
   [(r'$\dfrac{3F}{2}$，指向 Y', r'$\dfrac{3F}{2}$, towards Y'), (r'$\dfrac{F}{2}$，背離 Y', r'$\dfrac{F}{2}$, away from Y'), (r'$\dfrac{3F}{2}$，背離 Y', r'$\dfrac{3F}{2}$, away from Y')],
   r'Y 吸引 Z：$F$，指向 Y。X 排斥 Z：$\dfrac{(2Q)(Q)}{4\pi\varepsilon_0(2d)^2}=\dfrac{F}{2}$，背離 Y。合力 $=F-\dfrac{F}{2}=\dfrac{F}{2}$，指向 Y。$\dfrac{3F}{2}$ 是把兩力相加。',
   r'Y attracts Z: $F$ towards Y. X repels Z: $\dfrac{(2Q)(Q)}{4\pi\varepsilon_0(2d)^2}=\dfrac{F}{2}$ away from Y. Net $=F-\dfrac{F}{2}=\dfrac{F}{2}$ towards Y. $\dfrac{3F}{2}$ adds the forces.',
   fig=linefig([(0, '+', 'X', '$+2Q$'), (2.4, '-', 'Y', '$-Q$'), (4.8, '+', 'Z', '$+Q$')], [(0, 2.4, '$d$'), (2.4, 4.8, '$d$')]))

# m11
mc(T, 3, r'兩個可自由移動的點電荷 $+Q$ 和 $+4Q$ 相距 $d$。要令三個電荷全部處於平衡，應在兩者的連線上放置第三個點電荷。第三個電荷的電荷及位置是甚麼？',
   r'Two free point charges $+Q$ and $+4Q$ are a distance $d$ apart. A third point charge is to be placed on the line joining them so that all three charges are in equilibrium. What are the charge and position of the third charge?',
   (r'$-\dfrac{4Q}{9}$，與 $+Q$ 相距 $\dfrac{d}{3}$', r'$-\dfrac{4Q}{9}$, $\dfrac{d}{3}$ from $+Q$'),
   [(r'$-\dfrac{4Q}{9}$，與 $+Q$ 相距 $\dfrac{2d}{3}$', r'$-\dfrac{4Q}{9}$, $\dfrac{2d}{3}$ from $+Q$'), (r'$+\dfrac{4Q}{9}$，與 $+Q$ 相距 $\dfrac{d}{3}$', r'$+\dfrac{4Q}{9}$, $\dfrac{d}{3}$ from $+Q$'), (r'$-\dfrac{2Q}{3}$，與 $+Q$ 相距 $\dfrac{d}{3}$', r'$-\dfrac{2Q}{3}$, $\dfrac{d}{3}$ from $+Q$')],
   r'第三個電荷 $q$ 的合力為零：$\dfrac{Q}{x^2}=\dfrac{4Q}{(d-x)^2}$，$x=\dfrac{d}{3}$（與 $+Q$ 的距離）。$+Q$ 也要平衡：$+4Q$ 推它離開，$q$ 必須吸引它，故 $q$ 為負，$\dfrac{|q|Q}{(d/3)^2}=\dfrac{4Q\cdot Q}{d^2}$，$|q|=\dfrac{4Q}{9}$。$\dfrac{2d}{3}$ 是靠錯了一方；$+\dfrac{4Q}{9}$ 會令兩端的電荷都被推開。',
   r'For $q$ to be in equilibrium: $\dfrac{Q}{x^2}=\dfrac{4Q}{(d-x)^2}$, $x=\dfrac{d}{3}$ from $+Q$. For $+Q$ to be in equilibrium, $+4Q$ pushes it away so $q$ must attract it: $q$ is negative and $\dfrac{|q|Q}{(d/3)^2}=\dfrac{4Q\cdot Q}{d^2}$, $|q|=\dfrac{4Q}{9}$. $\dfrac{2d}{3}$ is on the wrong side; $+\dfrac{4Q}{9}$ would push both outer charges away.')

# m12
fA12 = coul(2e-9, 1e-9, 0.03); fB12 = coul(4e-9, 1e-9, 0.04)
ang12 = math.degrees(math.atan(fB12 / fA12))
mc(T, 2, r'一個 $+1.0$ nC 的點電荷放在 P。點電荷 A（$+2.0$ nC）在 P 的左方 3.0 cm，點電荷 B（$-4.0$ nC）在 P 的正上方 4.0 cm，如圖所示。P 點的電荷所受的合力指向右上方。合力與水平所成的角是多少？' + EZ,
   r'A $+1.0$ nC point charge is placed at P. Point charge A ($+2.0$ nC) is 3.0 cm to the left of P, and point charge B ($-4.0$ nC) is 4.0 cm directly above P, as shown. The net force on the charge at P points to the upper right. What angle does the net force make with the horizontal?' + EN_,
   '$%s^\\circ$' % sf(ang12, 2), ['$%s^\\circ$' % sf(90 - ang12, 2), '$%s^\\circ$' % sf(math.degrees(math.atan(4 / 3)), 2), '$%s^\\circ$' % sf(math.degrees(math.atan(3 / 4)), 2)],
   r'$F_A=%s$ N（向右），$F_B=%s$ N（向上，B 吸引 P）。$\tan\alpha=\dfrac{F_B}{F_A}$，$\alpha=%s^\circ$。$%s^\circ$ 是與鉛垂所成的角；$53^\circ$ 和 $37^\circ$ 是只用了距離比，沒有計算力。' % (sci(fA12, 3), sci(fB12, 3), sf(ang12, 2), sf(90 - ang12, 2)),
   r'$F_A=%s$ N (to the right), $F_B=%s$ N (upwards, B attracts P). $\tan\alpha=\dfrac{F_B}{F_A}$, $\alpha=%s^\circ$. $%s^\circ$ is the angle with the vertical; $53^\circ$ and $37^\circ$ use only the ratio of distances instead of the forces.' % (sci(fA12, 3), sci(fB12, 3), sf(ang12, 2), sf(90 - ang12, 2)),
   fig=rightfig(('+', 'P'), ('+', 'A'), ('-', 'B'), -2.4, 3.2, '3.0 cm', '4.0 cm'))

# m13
mc(T, 1, r'點電荷 $+Q$ 和 $-Q$ 相距 $2d$。一個點電荷 $+q$ 放在兩者連線的中點。$+q$ 所受的合力是多少？',
   r'Point charges $+Q$ and $-Q$ are $2d$ apart. A point charge $+q$ is placed at the midpoint of the line joining them. What is the net force on $+q$?',
   (r'$\dfrac{2Qq}{4\pi\varepsilon_0d^2}$，指向 $-Q$', r'$\dfrac{2Qq}{4\pi\varepsilon_0d^2}$, towards $-Q$'),
   [('零', 'Zero'), (r'$\dfrac{2Qq}{4\pi\varepsilon_0d^2}$，指向 $+Q$', r'$\dfrac{2Qq}{4\pi\varepsilon_0d^2}$, towards $+Q$'), (r'$\dfrac{Qq}{8\pi\varepsilon_0d^2}$，指向 $-Q$', r'$\dfrac{Qq}{8\pi\varepsilon_0d^2}$, towards $-Q$')],
   r'$+Q$ 推 $+q$ 向 $-Q$，$-Q$ 拉 $+q$ 向 $-Q$，兩力同向，各為 $\dfrac{Qq}{4\pi\varepsilon_0d^2}$，合力 $=\dfrac{2Qq}{4\pi\varepsilon_0d^2}$，指向 $-Q$。「零」是誤以為兩力抵消；$\dfrac{Qq}{8\pi\varepsilon_0d^2}$ 是把距離當作 $2d$。',
   r'$+Q$ pushes $+q$ towards $-Q$ and $-Q$ pulls it towards $-Q$; the forces are in the same direction, each $\dfrac{Qq}{4\pi\varepsilon_0d^2}$, so the net force is $\dfrac{2Qq}{4\pi\varepsilon_0d^2}$ towards $-Q$. “Zero” assumes they cancel; $\dfrac{Qq}{8\pi\varepsilon_0d^2}$ uses $2d$ as the distance.')

# m14
mc(T, 2, r'點電荷 $+Q$ 固定在 X，另一個點電荷固定在 Y，XY $=3d$。P 在 XY 上，XP $=d$，如圖所示。放在 P 點的細小電荷所受的合力為零。Y 的電荷是多少？',
   r'A point charge $+Q$ is fixed at X and another point charge is fixed at Y, with XY $=3d$. P is on XY with XP $=d$, as shown. The net force on a small charge placed at P is zero. What is the charge at Y?',
   '$+4Q$', ['$+2Q$', '$-4Q$', '$+9Q$'],
   r'P 在兩者之間而合力為零，Y 必須與 X 同號。$\dfrac{Q}{d^2}=\dfrac{Q_Y}{(2d)^2}$，$Q_Y=+4Q$。$+2Q$ 是誤以為 $F\propto\dfrac{1}{r}$；$-4Q$ 正負號錯；$+9Q$ 是把 PY 當作 $3d$。',
   r'P is between them and the net force is zero, so Y must have the same sign as X. $\dfrac{Q}{d^2}=\dfrac{Q_Y}{(2d)^2}$, $Q_Y=+4Q$. $+2Q$ assumes $F\propto\dfrac{1}{r}$; $-4Q$ has the wrong sign; $+9Q$ takes PY as $3d$.',
   fig=linefig([(0, '+', 'X', '$+Q$'), (1.6, 'P', 'P', None), (4.8, None, 'Y', '?')], [(0, 1.6, '$d$'), (1.6, 4.8, '$2d$')]))

# m15
mc(T, 1, r'三個點電荷各帶 $+Q$，等距地固定在一條直線上的 X、Y 和 Z，相鄰兩個電荷相距 $d$。相鄰兩個電荷之間靜電力的量值為 $F$。作用於 X 的合力量值是多少？',
   r'Three point charges, each $+Q$, are fixed at equal spacing at X, Y and Z on a straight line, with adjacent charges a distance $d$ apart. The magnitude of the electrostatic force between two adjacent charges is $F$. What is the magnitude of the net force on X?',
   r'$\dfrac{5F}{4}$', ['$2F$', r'$\dfrac{3F}{4}$', r'$\dfrac{3F}{2}$'],
   r'Y 推 X：$F$；Z 推 X，距離 $2d$：$\dfrac{F}{4}$，兩力同向（背離 Y）。合力 $=\dfrac{5F}{4}$。$2F$ 是忘記 Z 較遠；$\dfrac{3F}{4}$ 是把兩力相減；$\dfrac{3F}{2}$ 是 $2d$ 沒有平方。',
   r'Y pushes X with $F$; Z, at $2d$, pushes X with $\dfrac{F}{4}$, in the same direction (away from Y). Net $=\dfrac{5F}{4}$. $2F$ ignores that Z is farther; $\dfrac{3F}{4}$ subtracts; $\dfrac{3F}{2}$ does not square $2d$.')

# m16
mc(T, 3, r'四個點電荷固定在邊長為 $a$ 的正方形的四角，其中三個帶 $+Q$，左上角的帶 $-Q$。一個點電荷 $+q$ 放在正方形的中心 O，如圖所示。設 $F=\dfrac{Qq}{4\pi\varepsilon_0a^2}$。$+q$ 所受的合力是多少？',
   r'Four point charges are fixed at the corners of a square of side $a$: three carry $+Q$ and the one at the top-left corner carries $-Q$. A point charge $+q$ is placed at the centre O of the square, as shown. Let $F=\dfrac{Qq}{4\pi\varepsilon_0a^2}$. What is the net force on $+q$?',
   ('$4F$，指向左上角', '$4F$, towards the top-left corner'),
   [('$2F$，指向左上角', '$2F$, towards the top-left corner'), ('$4F$，指向右下角', '$4F$, towards the bottom-right corner'), (r'$2\sqrt{2}\,F$，指向左上角', r'$2\sqrt{2}\,F$, towards the top-left corner')],
   r'各角與 O 相距 $\dfrac{a}{\sqrt{2}}$，每個電荷施於 $+q$ 的力 $=\dfrac{Qq}{4\pi\varepsilon_0(a^2/2)}=2F$。右上角及左下角的兩個斥力互相抵消。左上角的 $-Q$ 吸引 $+q$（指向左上角），右下角的 $+Q$ 推 $+q$（也指向左上角），合力 $=2F+2F=4F$。$2F$ 是只計一個電荷；指向右下角是方向錯。',
   r'Each corner is $\dfrac{a}{\sqrt{2}}$ from O, so each charge exerts $\dfrac{Qq}{4\pi\varepsilon_0(a^2/2)}=2F$ on $+q$. The repulsions from the top-right and bottom-left corners cancel. The $-Q$ at the top left attracts $+q$ towards the top left, and the $+Q$ at the bottom right pushes it the same way: net $=2F+2F=4F$. $2F$ counts only one charge; “bottom-right” has the wrong direction.',
   fig=sqfig([('-', '$-Q$'), ('+', '$+Q$'), ('+', '$+Q$'), ('+', '$+Q$')], ('+', 'O'), '$a$'))

# m17
f17 = coul(5e-9, 2e-9, 0.13); n17 = 2 * f17 * 12 / 13
mc(T, 2, r'兩個 $+5.0$ nC 的點電荷 A 和 B 相距 10.0 cm。一個 $+2.0$ nC 的點電荷放在 AB 的中垂線上的 P 點，P 與 AB 的中點相距 12.0 cm，如圖所示。P 點的電荷所受合力的量值是多少？' + EZ,
   r'Two $+5.0$ nC point charges A and B are 10.0 cm apart. A $+2.0$ nC point charge is placed at P on the perpendicular bisector of AB, 12.0 cm from the midpoint of AB, as shown. What is the magnitude of the net force on the charge at P?' + EN_,
   NN(n17), [NN(2 * f17), NN(2 * f17 * 5 / 13), NN(2 * coul(5e-9, 2e-9, 0.12))],
   r'AP $=\sqrt{5.0^2+12.0^2}=13.0$ cm。每個力 $=%s$ N。水平分量互相抵消，鉛垂分量相加：$F=2\times%s\times\dfrac{12}{13}=%s$ N（背離 AB）。$%s$ N 是直接相加；$%s$ N 是用錯了分量（$\dfrac{5}{13}$）；$%s$ N 是把距離當作 12.0 cm 而且沒有取分量。' % (sci(f17, 3), sci(f17, 3), sci(n17, 2), sci(2 * f17, 2), sci(2 * f17 * 5 / 13, 2), sci(2 * coul(5e-9, 2e-9, 0.12), 2)),
   r'AP $=\sqrt{5.0^2+12.0^2}=13.0$ cm. Each force $=%s$ N. The horizontal components cancel and the vertical components add: $F=2\times%s\times\dfrac{12}{13}=%s$ N (away from AB). $%s$ N adds the forces directly; $%s$ N uses the wrong component ($\dfrac{5}{13}$); $%s$ N uses 12.0 cm as the distance without resolving.' % (sci(f17, 3), sci(f17, 3), sci(n17, 2), sci(2 * f17, 2), sci(2 * f17 * 5 / 13, 2), sci(2 * coul(5e-9, 2e-9, 0.12), 2)),
   fig=isofig(1.5, 3.6, [('+', 'A'), ('+', 'B')], ('+', 'P'), '5.0 cm', '12.0 cm'))


# ======================================================================
#  coul — SQ
# ======================================================================
T = 'coul'

# S1
F = coul(8e-9, 3e-9, 0.06)
sq(T, 1, r'兩個細小金屬球 A 和 B 放在絕緣支架上。A 帶 $+8.0$ nC，B 帶 $+3.0$ nC，兩球心相距 6.0 cm，如圖所示。兩球可視為點電荷。' + EZ,
   r'Two small metal spheres A and B stand on insulating stands. A carries $+8.0$ nC and B carries $+3.0$ nC, with their centres 6.0 cm apart, as shown. The spheres may be treated as point charges.' + EN_,
   [P(2, 3, r'計算 A 施於 B 的靜電力的量值。', r'Calculate the magnitude of the electrostatic force exerted by A on B.',
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'8.0\times10^{-9}', r'3.0\times10^{-9}', '0.060'), sci(F)),
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'8.0\times10^{-9}', r'3.0\times10^{-9}', '0.060'), sci(F)), '1M+1A'),
    P(2, 3, r'一名學生說：「A 的電荷較多，所以 A 施於 B 的力比 B 施於 A 的力大。」這說法是否正確？解釋你的答案。',
      r'A student says, “A has more charge, so the force exerted by A on B is larger than the force exerted by B on A.” Is the student correct? Explain your answer.',
      r'不正確。 \quad 1\\ 兩力是作用力與反作用力（牛頓第三定律），大小相等（$F$ 取決於 $Q_1Q_2$ 的乘積）、方向相反。 \quad 1',
      r'No. \quad 1\\ The two forces form an action–reaction pair (Newton’s third law), equal in magnitude (both depend on the product $Q_1Q_2$) and opposite in direction. \quad 1', '1+1'),
    P(2, 3, r'把 B 移至與 A 相距 12.0 cm 的位置。求兩球之間的靜電力。',
      r'B is moved to a position 12.0 cm from A. Find the electrostatic force between the spheres.',
      r'距離加倍，$F\propto\dfrac{1}{r^2}$，力變為 $\dfrac{1}{4}$ \quad 1M\\ $F^{\prime}=%s$ N（互相排斥） \quad 1A' % sci(F / 4),
      r'The separation is doubled; $F\propto\dfrac{1}{r^2}$, so the force becomes $\dfrac{1}{4}$ \quad 1M\\ $F^{\prime}=%s$ N (repulsive) \quad 1A' % sci(F / 4), '1M+1A')],
   fig=linefig([(0, '+', 'A', '$+8.0$ nC'), (3.6, '+', 'B', '$+3.0$ nC')], [(0, 3.6, '6.0 cm')]))

# S2
C2 = 3.6e-7
rs2 = [2.0, 3.0, 4.0, 5.0, 6.0]
Fs2 = [C2 / (r / 100) ** 2 * 1e3 for r in rs2]  # mN
Q2 = math.sqrt(C2 / K)
F8 = C2 / 0.08 ** 2
sq(T, 2, r'一名學生量度兩個相同的帶電細小球體在不同距離 $r$ 時的靜電力 $F$。兩球帶等量的同號電荷 $Q$，電荷量在實驗期間保持不變。結果如下表所示。' + EZ,
   r'A student measures the electrostatic force $F$ between two identical small charged spheres at different separations $r$. The spheres carry equal charges $Q$ of the same sign, which remain unchanged during the experiment. The results are shown in the table.' + EN_,
   [P(2, 3, r'計算每組數據的 $Fr^2$（以 N m$^2$ 為單位），並由此說明 $F$ 與 $r$ 的關係。',
      r'Calculate $Fr^2$ (in N m$^2$) for each set of data, and hence state the relationship between $F$ and $r$.',
      r'每組 $Fr^2=%s$ N m$^2$（例如 $0.900\times10^{-3}\times0.020^2$） \quad 1\\ $Fr^2$ 是常數，即 $F\propto\dfrac{1}{r^2}$（平方反比）。 \quad 1' % sci(C2, 2),
      r'Each gives $Fr^2=%s$ N m$^2$ (e.g. $0.900\times10^{-3}\times0.020^2$) \quad 1\\ $Fr^2$ is constant, i.e. $F\propto\dfrac{1}{r^2}$ (inverse square). \quad 1' % sci(C2, 2), '1+1'),
    P(2, 3, r'預測兩球相距 8.0 cm 時的靜電力。', r'Predict the electrostatic force when the spheres are 8.0 cm apart.',
      r'$F=\dfrac{%s}{0.080^2}$ \quad 1M\\ $=%s$ N \quad 1A' % (sci(C2, 2), sci(F8)),
      r'$F=\dfrac{%s}{0.080^2}$ \quad 1M\\ $=%s$ N \quad 1A' % (sci(C2, 2), sci(F8)), '1M+1A'),
    P(2, 3, r'求 $Q$ 的量值。', r'Find the magnitude of $Q$.',
      r'$\dfrac{Q^2}{4\pi\varepsilon_0}=Fr^2=%s$ \quad 1M\\ $Q=\sqrt{4\pi(8.85\times10^{-12})(%s)}=%s$ C \quad 1A' % (sci(C2, 2), sci(C2, 2), sci(Q2)),
      r'$\dfrac{Q^2}{4\pi\varepsilon_0}=Fr^2=%s$ \quad 1M\\ $Q=\sqrt{4\pi(8.85\times10^{-12})(%s)}=%s$ C \quad 1A' % (sci(C2, 2), sci(C2, 2), sci(Q2)), '1M+1A')],
   fig_zh=tab([[r'$r$ / cm'] + ['%.1f' % r for r in rs2], [r'$F$ / mN'] + [sf(f, 3) for f in Fs2]], '|c|c|c|c|c|c|'),
   fig_en=tab([[r'$r$ / cm'] + ['%.1f' % r for r in rs2], [r'$F$ / mN'] + [sf(f, 3) for f in Fs2]], '|c|c|c|c|c|c|'))

# S3
F3 = 0.150e-3 * g
q3 = 0.030 * math.sqrt(F3 / K)
sq(T, 2, r'細小金屬球 B 放在絕緣支架上，支架放在電子秤上。另一個帶電細小金屬球 A 用絕緣棒固定在 B 的正上方，兩球心相距 3.0 cm，如圖所示。加入 A 後，電子秤的讀數減少了 0.150 g。（$g=9.81$ m s$^{-2}$）' + EZ,
   r'A small metal sphere B is mounted on an insulating stand placed on an electronic balance. Another charged small metal sphere A is held by an insulating rod directly above B, with their centres 3.0 cm apart, as shown. After A is brought in, the reading of the balance decreases by 0.150 g. ($g=9.81$ m s$^{-2}$)' + EN_,
   [P(2, 3, r'A 和 B 帶同號還是異號電荷？解釋你的答案。', r'Do A and B carry like or unlike charges? Explain your answer.',
      r'讀數減少，表示 B 受到向上的靜電力，即 A 吸引 B。 \quad 1\\ 所以兩球帶異號電荷。 \quad 1',
      r'The reading decreases, so B experiences an upward electrostatic force, i.e. A attracts B. \quad 1\\ Hence they carry unlike charges. \quad 1', '1+1'),
    P(2, 3, r'求兩球之間靜電力的量值。', r'Find the magnitude of the electrostatic force between the spheres.',
      r'$F=0.150\times10^{-3}\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sci(F3), r'$F=0.150\times10^{-3}\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sci(F3), '1M+1A'),
    P(2, 3, r'已知兩球所帶電荷的量值相同。求每球所帶電荷的量值。', r'The two spheres carry charges of the same magnitude. Find the magnitude of the charge on each sphere.',
      r'$Q^2=4\pi(8.85\times10^{-12})(%s)(0.030)^2$ \quad 1M\\ $Q=%s$ C \quad 1A' % (sci(F3), sci(q3)),
      r'$Q^2=4\pi(8.85\times10^{-12})(%s)(0.030)^2$ \quad 1M\\ $Q=%s$ C \quad 1A' % (sci(F3), sci(q3)), '1M+1A'),
    P(1, 2, r'若把 A 升高至兩球心相距 6.0 cm，電子秤的讀數會比沒有 A 時減少多少？', r'If A is raised until the centres are 6.0 cm apart, by how much will the reading be lower than without A?',
      r'距離加倍，力變為 $\dfrac{1}{4}$：減少 $\dfrac{0.150}{4}=%s$ g \quad 1A' % sf(0.150 / 4, 3), r'Doubling the separation makes the force $\dfrac{1}{4}$: decrease $=\dfrac{0.150}{4}=%s$ g \quad 1A' % sf(0.150 / 4, 3), '1A')],
   **F2(balfig, '3.0 cm'))

# S4
F4 = 0.30e-3 * g * math.tan(math.radians(12))
q4 = 0.040 * math.sqrt(F4 / K)
sq(T, 2, r'一個質量為 0.30 g 的帶電小球 A 以絕緣線懸掛。另一個帶電小球 B 固定在絕緣支架上，與 A 位於同一水平。A 靜止時，絕緣線與鉛垂線成 $\theta=12^\circ$，兩球心相距 4.0 cm，如圖所示。兩球帶等量的同號電荷。（$g=9.81$ m s$^{-2}$）' + EZ,
   r'A charged small ball A of mass 0.30 g hangs from an insulating thread. Another charged small ball B is fixed on an insulating stand at the same level as A. When A is at rest, the thread makes an angle $\theta=12^\circ$ with the vertical and the centres are 4.0 cm apart, as shown. The two balls carry equal charges of the same sign. ($g=9.81$ m s$^{-2}$)' + EN_,
   [P(2, 3, r'寫出作用於 A 的三個力及各力的方向。', r'State the three forces acting on A and the direction of each.',
      r'重量（鉛垂向下）、絕緣線的張力（沿線向上）\quad 1\\ B 施於 A 的靜電力（水平，背離 B） \quad 1',
      r'Weight (vertically downwards), tension in the thread (along the thread, upwards) \quad 1\\ Electrostatic force by B (horizontal, away from B) \quad 1', '1+1'),
    P(2, 3, r'求 A 所受靜電力的量值。', r'Find the magnitude of the electrostatic force on A.',
      r'$F=mg\tan\theta=(0.30\times10^{-3})(9.81)\tan12^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % sci(F4),
      r'$F=mg\tan\theta=(0.30\times10^{-3})(9.81)\tan12^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % sci(F4), '1M+1A'),
    P(2, 3, r'求每球所帶電荷的量值。', r'Find the magnitude of the charge on each ball.',
      r'$Q^2=4\pi(8.85\times10^{-12})(%s)(0.040)^2$ \quad 1M\\ $Q=%s$ C \quad 1A' % (sci(F4), sci(q4)),
      r'$Q^2=4\pi(8.85\times10^{-12})(%s)(0.040)^2$ \quad 1M\\ $Q=%s$ C \quad 1A' % (sci(F4), sci(q4)), '1M+1A')],
   **F2(hangfig, vis=12, r_lab='4.0 cm'))

# S5
Fe5 = coul(E, E, 2.0e-15); Fg5 = GN * MP ** 2 / 2.0e-15 ** 2
sq(T, 2, r'在一個氦原子核內，兩粒質子相距約 $2.0\times10^{-15}$ m。（質子電荷 $=+1.60\times10^{-19}$ C；質子質量 $=1.67\times10^{-27}$ kg；$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$）' + EZ,
   r'In a helium nucleus, two protons are about $2.0\times10^{-15}$ m apart. (Charge of a proton $=+1.60\times10^{-19}$ C; mass of a proton $=1.67\times10^{-27}$ kg; $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$)' + EN_,
   [P(2, 3, r'計算兩粒質子之間靜電力的量值。', r'Calculate the magnitude of the electrostatic force between the two protons.',
      r'$F_{\mathrm{E}}=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'1.60\times10^{-19}', r'1.60\times10^{-19}', r'2.0\times10^{-15}'), sf(Fe5)),
      r'$F_{\mathrm{E}}=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'1.60\times10^{-19}', r'1.60\times10^{-19}', r'2.0\times10^{-15}'), sf(Fe5)), '1M+1A'),
    P(2, 3, r'計算兩粒質子之間萬有引力的量值。', r'Calculate the magnitude of the gravitational force between the two protons.',
      r'$F_{\mathrm{G}}=\dfrac{(6.67\times10^{-11})(1.67\times10^{-27})^2}{(2.0\times10^{-15})^2}$ \quad 1M\\ $=%s$ N \quad 1A' % sci(Fg5),
      r'$F_{\mathrm{G}}=\dfrac{(6.67\times10^{-11})(1.67\times10^{-27})^2}{(2.0\times10^{-15})^2}$ \quad 1M\\ $=%s$ N \quad 1A' % sci(Fg5), '1M+1A'),
    P(1, 2, r'比較兩力的量值，並由此說明在原子核內考慮質子之間的作用時，萬有引力是否重要。', r'Compare the magnitudes of the two forces, and hence state whether gravity is important when considering the interaction between protons in a nucleus.',
      r'靜電力約為萬有引力的 $%s$ 倍，萬有引力可以忽略。 \quad 1' % sci(Fe5 / Fg5, 2), r'The electrostatic force is about $%s$ times the gravitational force, so gravity is negligible. \quad 1' % sci(Fe5 / Fg5, 2), '1')])

# S6
F6a = coul(11e-9, 5e-9, 0.05); F6b = coul(3e-9, 3e-9, 0.05); n6 = 8e-9 / E
sq(T, 2, r'兩個相同的細小金屬球 A 和 B 放在絕緣座上，兩球心相距 5.0 cm。A 帶 $+11$ nC，B 帶 $-5.0$ nC，如圖所示。（電子電荷 $=-1.60\times10^{-19}$ C）' + EZ,
   r'Two identical small metal spheres A and B stand on insulating stands with their centres 5.0 cm apart. A carries $+11$ nC and B carries $-5.0$ nC, as shown. (Charge of an electron $=-1.60\times10^{-19}$ C)' + EN_,
   [P(2, 3, r'求兩球之間靜電力的量值，並說明它是引力還是斥力。', r'Find the magnitude of the electrostatic force between the spheres, and state whether it is attractive or repulsive.',
      r'$F=%s$ \quad 1M\\ $=%s$ N，引力（異號電荷） \quad 1A' % (cf(r'11\times10^{-9}', r'5.0\times10^{-9}', '0.050'), sci(F6a)),
      r'$F=%s$ \quad 1M\\ $=%s$ N, attractive (unlike charges) \quad 1A' % (cf(r'11\times10^{-9}', r'5.0\times10^{-9}', '0.050'), sci(F6a)), '1M+1A'),
    P(3, 4, r'把兩球互相接觸，然後放回原處。求每球所帶的電荷及兩球之間新的靜電力。', r'The spheres are made to touch and are then returned to their original positions. Find the charge on each sphere and the new electrostatic force between them.',
      r'每球帶 $\dfrac{+11-5.0}{2}=+3.0$ nC \quad 1A\\ $F^{\prime}=%s$ \quad 1M\\ $=%s$ N，斥力 \quad 1A' % (cf(r'3.0\times10^{-9}', r'3.0\times10^{-9}', '0.050'), sci(F6b)),
      r'Each carries $\dfrac{+11-5.0}{2}=+3.0$ nC \quad 1A\\ $F^{\prime}=%s$ \quad 1M\\ $=%s$ N, repulsive \quad 1A' % (cf(r'3.0\times10^{-9}', r'3.0\times10^{-9}', '0.050'), sci(F6b)), '1A+1M+1A'),
    P(2, 3, r'在兩球接觸期間，電子向哪個方向流動？有多少粒電子轉移了？', r'While the spheres are in contact, in which direction do electrons flow? How many electrons are transferred?',
      r'電子由 B 流向 A。 \quad 1\\ A 的電荷由 $+11$ nC 變為 $+3.0$ nC，獲得 $8.0\times10^{-9}$ C 的電子：$n=\dfrac{8.0\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(n6),
      r'Electrons flow from B to A. \quad 1\\ A changes from $+11$ nC to $+3.0$ nC, gaining $8.0\times10^{-9}$ C of electrons: $n=\dfrac{8.0\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(n6), '1+1A')],
   fig=linefig([(0, '+', 'A', '$+11$ nC'), (3.6, '-', 'B', '$-5.0$ nC')], [(0, 3.6, '5.0 cm')]))

# S7
qs7 = [2, 4, 6, 8]
sl7 = 5e-9 / (4 * math.pi * EPS * 0.05 ** 2)  # N per C
Fs7 = [sl7 * q * 1e-9 / 1e-5 for q in qs7]  # in 1e-5 N
sl7g = Fs7[-1] * 1e-5 / 8e-9
eps7 = 5e-9 / (4 * math.pi * 0.05 ** 2 * sl7g)
sq(T, 2, r'點電荷 X 帶 $+5.0$ nC，固定在絕緣座上。另一個細小球體 Y 放在與 X 相距 5.0 cm 處。一名學生改變 Y 所帶的電荷 $q$，量度 X 施於 Y 的靜電力 $F$，結果繪成下圖。',
   r'Point charge X carries $+5.0$ nC and is fixed on an insulating stand. Another small sphere Y is placed 5.0 cm from X. A student varies the charge $q$ on Y and measures the electrostatic force $F$ exerted by X on Y. The results are plotted in the graph below.',
   [P(1, 2, r'這線圖顯示 $F$ 與 $q$ 有甚麼關係？', r'What relationship between $F$ and $q$ does the graph show?',
      r'$F$ 與 $q$ 成正比（穿過原點的直線）。 \quad 1', r'$F$ is directly proportional to $q$ (a straight line through the origin). \quad 1', '1'),
    P(2, 3, r'求線圖的斜率，並寫出單位。', r'Find the slope of the graph, with its unit.',
      r'斜率 $=\dfrac{%s\times10^{-5}}{8.0\times10^{-9}}$ \quad 1M\\ $=%s$ N C$^{-1}$（接受 $1.7$–$1.9\times10^{4}$） \quad 1A' % (sf(Fs7[-1], 3), sci(sl7g)),
      r'Slope $=\dfrac{%s\times10^{-5}}{8.0\times10^{-9}}$ \quad 1M\\ $=%s$ N C$^{-1}$ (accept $1.7$–$1.9\times10^{4}$) \quad 1A' % (sf(Fs7[-1], 3), sci(sl7g)), '1M+1A'),
    P(2, 3, r'利用所得的斜率估算真空電容率 $\varepsilon_0$。', r'Use the slope to estimate the permittivity of free space $\varepsilon_0$.',
      r'斜率 $=\dfrac{Q_X}{4\pi\varepsilon_0r^2}$ \quad 1M\\ $\varepsilon_0=\dfrac{5.0\times10^{-9}}{4\pi(0.050)^2(%s)}=%s$ C$^2$ N$^{-1}$ m$^{-2}$（接受 $8.4$–$9.4\times10^{-12}$） \quad 1A' % (sci(sl7g), sci(eps7)),
      r'Slope $=\dfrac{Q_X}{4\pi\varepsilon_0r^2}$ \quad 1M\\ $\varepsilon_0=\dfrac{5.0\times10^{-9}}{4\pi(0.050)^2(%s)}=%s$ C$^2$ N$^{-1}$ m$^{-2}$ (accept $8.4$–$9.4\times10^{-12}$) \quad 1A' % (sci(sl7g), sci(eps7)), '1M+1A')],
   fig=graphfig(5, 4, qs7, Fs7, 2, 4, r'$q$ / nC', r'$F$ / $10^{-5}$ N'))

# S8
r8 = 3.0
Q8 = 0.03 * math.sqrt(2.0e-3 / K)
sq(T, 3, r'兩個帶電細小球體相距 $r$ 時，彼此之間的靜電力為 $2.0\times10^{-3}$ N。兩球的電荷量不變，把兩者再分開 3.0 cm 後，靜電力變為 $5.0\times10^{-4}$ N。' + EZ,
   r'The electrostatic force between two small charged spheres a distance $r$ apart is $2.0\times10^{-3}$ N. With the charges unchanged, the spheres are moved a further 3.0 cm apart, and the force becomes $5.0\times10^{-4}$ N.' + EN_,
   [P(3, 4, r'求 $r$。', r'Find $r$.',
      r'力變為 $\dfrac{1}{4}$，故距離變為 2 倍 \quad 1M\\ $r+3.0=2r$ \quad 1M\\ $r=3.0$ cm \quad 1A',
      r'The force becomes $\dfrac{1}{4}$, so the separation becomes 2 times \quad 1M\\ $r+3.0=2r$ \quad 1M\\ $r=3.0$ cm \quad 1A', '1M+1M+1A'),
    P(2, 3, r'若兩球帶等量的電荷，求每球所帶電荷的量值。', r'If the spheres carry charges of equal magnitude, find the magnitude of the charge on each.',
      r'$Q^2=4\pi(8.85\times10^{-12})(2.0\times10^{-3})(0.030)^2$ \quad 1M\\ $Q=%s$ C \quad 1A' % sci(Q8),
      r'$Q^2=4\pi(8.85\times10^{-12})(2.0\times10^{-3})(0.030)^2$ \quad 1M\\ $Q=%s$ C \quad 1A' % sci(Q8), '1M+1A'),
    P(1, 2, r'兩球相距多遠時，靜電力為 $8.0\times10^{-3}$ N？', r'At what separation is the force $8.0\times10^{-3}$ N?',
      r'力是 $r$ 時的 4 倍，距離為 $\dfrac{3.0}{2}=1.5$ cm \quad 1A', r'The force is 4 times that at $r$, so the separation is $\dfrac{3.0}{2}=1.5$ cm \quad 1A', '1A')])

# S9
F9 = coul(1.5e-6, 20e-9, 0.30)
sq(T, 1, r'一部范德格拉夫起電機的金屬圓頂是一個半徑 10 cm 的球體，帶 $+1.5\ \mu$C 的電荷，電荷均勻分佈在圓頂表面（假設小球不影響圓頂上電荷的分佈）。對圓頂外的電荷而言，圓頂可視為位於其中心的點電荷。一個帶 $+20$ nC 的小球放在絕緣支架上，小球中心與圓頂中心相距 30 cm，如圖所示。' + EZ,
   r'The metal dome of a Van de Graaff generator is a sphere of radius 10 cm carrying $+1.5\ \mu$C, spread uniformly over its surface (assume that the small ball does not affect the charge distribution on the dome). For charges outside it, the dome may be treated as a point charge at its centre. A small ball carrying $+20$ nC is on an insulating stand, with its centre 30 cm from the centre of the dome, as shown.' + EN_,
   [P(2, 3, r'求小球所受靜電力的量值。', r'Find the magnitude of the electrostatic force on the small ball.',
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'1.5\times10^{-6}', r'20\times10^{-9}', '0.30'), sci(F9)),
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'1.5\times10^{-6}', r'20\times10^{-9}', '0.30'), sci(F9)), '1M+1A'),
    P(1, 2, r'把小球移至與圓頂中心相距 60 cm 處。求小球所受的靜電力。', r'The ball is moved to 60 cm from the centre of the dome. Find the electrostatic force on it.',
      r'距離加倍，力變為 $\dfrac{1}{4}$：$%s$ N \quad 1A' % sci(F9 / 4), r'Doubling the distance makes the force $\dfrac{1}{4}$: $%s$ N \quad 1A' % sci(F9 / 4), '1A'),
    P(1, 2, r'解釋為何圓頂可視為位於其中心的點電荷，因而距離要量度至圓頂的中心，而不是圓頂的表面。', r'Explain why the dome may be treated as a point charge at its centre, so that the distance is measured to the centre of the dome rather than to its surface.',
      r'電荷均勻分佈在球面上，對球外的電荷而言，效果如同全部電荷集中在球心的點電荷。 \quad 1',
      r'For a charge outside the sphere, a uniformly charged sphere acts as if all its charge were a point charge at its centre. \quad 1', '1')],
   **F2(domefig, '30 cm'))

# S10
q10 = 2.5e11 * E
F10 = coul(q10, q10, 0.40)
sq(T, 2, r'用羊毛布摩擦一個氣球後，氣球獲得了 $2.5\times10^{11}$ 粒電子。（電子電荷 $=-1.60\times10^{-19}$ C）' + EZ,
   r'After a balloon is rubbed with a woollen cloth, it gains $2.5\times10^{11}$ electrons. (Charge of an electron $=-1.60\times10^{-19}$ C)' + EN_,
   [P(1, 2, r'求氣球所帶的電荷。', r'Find the charge on the balloon.',
      r'$Q=-(2.5\times10^{11})(1.60\times10^{-19})=%s$ C \quad 1A' % ('-' + sci(q10, 2)), r'$Q=-(2.5\times10^{11})(1.60\times10^{-19})=%s$ C \quad 1A' % ('-' + sci(q10, 2)), '1A'),
    P(3, 4, r'兩個這樣的氣球以絕緣線懸掛，兩者中心相距 0.40 m。把氣球視為點電荷，估算兩者之間的靜電力，並說明它是引力還是斥力。',
      r'Two such balloons hang from insulating threads with their centres 0.40 m apart. Treating the balloons as point charges, estimate the electrostatic force between them and state whether it is attractive or repulsive.',
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A\\ 斥力（同號電荷） \quad 1' % (cf(r'4.0\times10^{-8}', r'4.0\times10^{-8}', '0.40'), sci(F10)),
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A\\ Repulsive (like charges) \quad 1' % (cf(r'4.0\times10^{-8}', r'4.0\times10^{-8}', '0.40'), sci(F10)), '1M+1A+1'),
    P(1, 2, r'實際的靜電力可能與 (b) 的估算值不同。寫出一個原因。', r'The actual force may differ from the estimate in (b). Give one reason.',
      r'任何一項：氣球很大，不能視為點電荷／電荷不是集中在中心；電荷會逐漸漏走。 \quad 1',
      r'Any one: the balloons are large and cannot be treated as point charges / the charge is not concentrated at the centre; charge leaks away gradually. \quad 1', '1')])

# S11
F11 = 4.0e-3
sq(T, 1, r'兩個點電荷 $Q_1$ 和 $Q_2$ 相距 $r$ 時，彼此之間的靜電力為 $4.0\times10^{-3}$ N。下表列出三個改變（每個改變都由原來的情況開始）。',
   r'The electrostatic force between two point charges $Q_1$ and $Q_2$ a distance $r$ apart is $4.0\times10^{-3}$ N. The table lists three changes (each starting from the original situation).',
   [P(1, 2, r'求改變 P 後的靜電力。', r'Find the force after change P.', r'$2\times4.0\times10^{-3}=8.0\times10^{-3}$ N \quad 1A', r'$2\times4.0\times10^{-3}=8.0\times10^{-3}$ N \quad 1A', '1A'),
    P(2, 3, r'求改變 Q 後的靜電力。', r'Find the force after change Q.',
      r'$F\propto\dfrac{1}{r^2}$，力變為 $\dfrac{1}{9}$ \quad 1M\\ $F^{\prime}=%s$ N \quad 1A' % sci(F11 / 9), r'$F\propto\dfrac{1}{r^2}$, so the force becomes $\dfrac{1}{9}$ \quad 1M\\ $F^{\prime}=%s$ N \quad 1A' % sci(F11 / 9), '1M+1A'),
    P(2, 3, r'一名學生說改變 R 會令靜電力增大。這說法是否正確？試加以解釋。', r'A student says that change R increases the force. Is the student correct? Explain.',
      r'不正確。 \quad 1\\ $\dfrac{F^{\prime}}{F}=\dfrac{3\times3}{3^2}=1$，力不變，仍為 $4.0\times10^{-3}$ N。 \quad 1',
      r'No. \quad 1\\ $\dfrac{F^{\prime}}{F}=\dfrac{3\times3}{3^2}=1$; the force is unchanged at $4.0\times10^{-3}$ N. \quad 1', '1+1')],
   fig_zh=tab([[r'改變', r'$Q_1$', r'$Q_2$', r'距離'], ['P', '加倍', '不變', '不變'], ['Q', '不變', '不變', '變為 $3r$'], ['R', '變為 3 倍', '變為 3 倍', '變為 $3r$']], '|c|c|c|c|'),
   fig_en=tab([['Change', r'$Q_1$', r'$Q_2$', 'Separation'], ['P', 'doubled', 'unchanged', 'unchanged'], ['Q', 'unchanged', 'unchanged', 'becomes $3r$'], ['R', 'tripled', 'tripled', 'becomes $3r$']], '|c|c|c|c|'))

# S12
F12 = 0.20e-3 * g * math.tan(math.radians(8))
q12 = F12 * 0.03 ** 2 / (K * 12e-9)
th12 = math.degrees(math.atan(math.tan(math.radians(8)) / 2))
sq(T, 3, r'一個質量為 0.20 g 的帶電小球 A 以絕緣線懸掛。點電荷 B（$+12$ nC）固定在絕緣支架上，與 A 位於同一水平。A 靜止時，絕緣線與鉛垂線成 $\theta=8.0^\circ$，兩球心相距 3.0 cm，如圖所示。（$g=9.81$ m s$^{-2}$）' + EZ,
   r'A charged small ball A of mass 0.20 g hangs from an insulating thread. A point charge B ($+12$ nC) is fixed on an insulating stand at the same level as A. When A is at rest, the thread makes an angle $\theta=8.0^\circ$ with the vertical and the centres are 3.0 cm apart, as shown. ($g=9.81$ m s$^{-2}$)' + EN_,
   [P(2, 3, r'證明 A 所受的靜電力 $F=mg\tan\theta$，其中 $m$ 為 A 的質量。', r'Show that the electrostatic force on A is $F=mg\tan\theta$, where $m$ is the mass of A.',
      r'A 平衡：鉛垂 $T\cos\theta=mg$，水平 $T\sin\theta=F$ \quad 1\\ 相除得 $F=mg\tan\theta$ \quad 1',
      r'A is in equilibrium: vertically $T\cos\theta=mg$, horizontally $T\sin\theta=F$ \quad 1\\ Dividing gives $F=mg\tan\theta$ \quad 1', '1+1'),
    P(2, 3, r'求 A 所帶的電荷。', r'Find the charge on A.',
      r'$F=(0.20\times10^{-3})(9.81)\tan8.0^\circ=%s$ N \quad 1M\\ $Q_A=\dfrac{4\pi\varepsilon_0Fr^2}{Q_B}=%s$ C（正電荷，因為被 B 排斥） \quad 1A' % (sci(F12), '+' + sci(q12)),
      r'$F=(0.20\times10^{-3})(9.81)\tan8.0^\circ=%s$ N \quad 1M\\ $Q_A=\dfrac{4\pi\varepsilon_0Fr^2}{Q_B}=%s$ C (positive, as it is repelled by B) \quad 1A' % (sci(F12), '+' + sci(q12)), '1M+1A'),
    P(2, 3, r'用一個相同的不帶電金屬小球輕觸 A，然後移走。再移動 B，使 A 靜止時兩球仍位於同一水平，兩球心仍相距 3.0 cm。求絕緣線與鉛垂線的新夾角。',
      r'A is touched briefly by an identical uncharged small metal ball, which is then removed. B is then moved so that when A is at rest the balls are still at the same level and 3.0 cm apart. Find the new angle between the thread and the vertical.',
      r'A 的電荷減半，靜電力減半：$\tan\theta^{\prime}=\dfrac{\tan8.0^\circ}{2}$ \quad 1M\\ $\theta^{\prime}=%s^\circ$ \quad 1A' % sf(th12, 2),
      r'The charge on A is halved, so the force is halved: $\tan\theta^{\prime}=\dfrac{\tan8.0^\circ}{2}$ \quad 1M\\ $\theta^{\prime}=%s^\circ$ \quad 1A' % sf(th12, 2), '1M+1A')],
   **F2(hangfig, vis=10, r_lab='3.0 cm', sign_b='+'))

# S13
F13s = coul(2.0e-13, 2.0e-13, 0.25e-3); a13 = F13s / 1.0e-10
sq(T, 2, r'在一部噴墨打印機內，兩粒相鄰的墨滴各帶 $-2.0\times10^{-13}$ C 的電荷，質量各為 $1.0\times10^{-10}$ kg，兩者相距 0.25 mm。' + EZ,
   r'In an inkjet printer, two neighbouring ink drops each carry a charge of $-2.0\times10^{-13}$ C and have a mass of $1.0\times10^{-10}$ kg. They are 0.25 mm apart.' + EN_,
   [P(2, 3, r'求兩粒墨滴之間靜電力的量值。', r'Find the magnitude of the electrostatic force between the two drops.',
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'2.0\times10^{-13}', r'2.0\times10^{-13}', r'0.25\times10^{-3}'), sci(F13s)),
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'2.0\times10^{-13}', r'2.0\times10^{-13}', r'0.25\times10^{-3}'), sci(F13s)), '1M+1A'),
    P(2, 3, r'求這個力令其中一粒墨滴產生的加速度，並與重力加速度比較。', r'Find the acceleration of one drop produced by this force, and compare it with the acceleration due to gravity.',
      r'$a=\dfrac{F}{m}=\dfrac{%s}{1.0\times10^{-10}}=%s$ m s$^{-2}$ \quad 1A\\ 約為 $g$ 的 %s 倍，不可忽略。 \quad 1' % (sci(F13s), sf(a13), sf(a13 / g, 2)),
      r'$a=\dfrac{F}{m}=\dfrac{%s}{1.0\times10^{-10}}=%s$ m s$^{-2}$ \quad 1A\\ About %s times $g$, so it is not negligible. \quad 1' % (sci(F13s), sf(a13), sf(a13 / g, 2)), '1A+1'),
    P(1, 2, r'若兩粒墨滴的距離加倍，(b) 的加速度會變為多少？', r'If the separation of the drops is doubled, what does the acceleration in (b) become?',
      r'$\dfrac{%s}{4}=%s$ m s$^{-2}$ \quad 1A' % (sf(a13), sf(a13 / 4)), r'$\dfrac{%s}{4}=%s$ m s$^{-2}$ \quad 1A' % (sf(a13), sf(a13 / 4)), '1A')])

# S14
F14s = coul(2e-9, 5e-9, 0.025)
sq(T, 1, r'點電荷 X（$+2.0$ nC）和 Y（$+5.0$ nC）相距 2.5 cm，如圖所示。' + EZ,
   r'Point charges X ($+2.0$ nC) and Y ($+5.0$ nC) are 2.5 cm apart, as shown.' + EN_,
   [P(2, 3, r'計算 X 與 Y 之間靜電力的量值。', r'Calculate the magnitude of the electrostatic force between X and Y.',
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'2.0\times10^{-9}', r'5.0\times10^{-9}', '0.025'), sci(F14s)),
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'2.0\times10^{-9}', r'5.0\times10^{-9}', '0.025'), sci(F14s)), '1M+1A'),
    P(2, 3, r'寫出 X 所受的力及 Y 所受的力的方向。', r'State the directions of the force on X and the force on Y.',
      r'X 所受的力向左（背離 Y）； \quad 1\\ Y 所受的力向右（背離 X）。 \quad 1', r'The force on X is to the left (away from Y); \quad 1\\ the force on Y is to the right (away from X). \quad 1', '1+1'),
    P(1, 2, r'若把 X 換成一個 $-2.0$ nC 的點電荷，放在原處，兩者之間的力有甚麼改變？', r'If X is replaced by a $-2.0$ nC point charge at the same position, how does the force between them change?',
      r'量值不變，但變為引力。 \quad 1', r'The magnitude is unchanged, but the force becomes attractive. \quad 1', '1')],
   fig=linefig([(0, '+', 'X', '$+2.0$ nC'), (3.6, '+', 'Y', '$+5.0$ nC')], [(0, 3.6, '2.5 cm')]))

# S15
sep15 = [30, 15, 10]; tw15 = [20, 79, 182]
pr15 = [s * s * t for s, t in zip(sep15, tw15)]
mean15 = sum(pr15) / 3
p15 = mean15 / 20 ** 2
sq(T, 2, r'一名學生用扭秤研究兩個帶電小球之間的斥力。扭秤的扭轉角 $\theta$ 與靜電力成正比。兩球的電荷保持不變，結果如下表（距離以刻度單位表示）。',
   r'A student uses a torsion balance to study the repulsion between two charged small balls. The angle of twist $\theta$ of the balance is proportional to the electrostatic force. The charges on the balls are unchanged. The results are shown in the table (separation in scale units).',
   [P(2, 3, r'計算每組數據的 $\theta d^2$，並由此說明這些結果是否支持「靜電力與距離的平方成反比」。',
      r'Calculate $\theta d^2$ for each set of data, and hence state whether the results support “the electrostatic force is inversely proportional to the square of the separation”.',
      r'$\theta d^2$ 分別為 %d、%d、%d \quad 1\\ 數值大致相同（最大與最小相差約 2\%%），故 $\theta\propto\dfrac{1}{d^2}$，即 $F\propto\dfrac{1}{d^2}$，結果支持此定律。 \quad 1' % tuple(pr15),
      r'$\theta d^2$ = %d, %d, %d \quad 1\\ They are roughly the same (largest and smallest differ by about 2\%%), so $\theta\propto\dfrac{1}{d^2}$, i.e. $F\propto\dfrac{1}{d^2}$: the results support the law. \quad 1' % tuple(pr15), '1+1'),
    P(2, 3, r'預測距離為 20 個刻度單位時的扭轉角。', r'Predict the angle of twist when the separation is 20 scale units.',
      r'取 $\theta d^2$ 的平均值 $\approx%s$ \quad 1M\\ $\theta=\dfrac{%s}{20^2}\approx%s^\circ$（接受 $44^\circ$–$46^\circ$） \quad 1A' % (sf(mean15, 3), sf(mean15, 3), sf(p15, 2)),
      r'Mean of $\theta d^2\approx%s$ \quad 1M\\ $\theta=\dfrac{%s}{20^2}\approx%s^\circ$ (accept $44^\circ$–$46^\circ$) \quad 1A' % (sf(mean15, 3), sf(mean15, 3), sf(p15, 2)), '1M+1A'),
    P(1, 2, r'寫出一個令 $\theta d^2$ 不完全相同的可能原因。', r'Suggest one possible reason why the values of $\theta d^2$ are not exactly the same.',
      r'任何一項：電荷逐漸漏到空氣中；小球太大，不能完全視為點電荷；讀數有誤差。 \quad 1',
      r'Any one: charge gradually leaks into the air; the balls are not small enough to be point charges; reading errors. \quad 1', '1')],
   fig_zh=tab([[r'距離 $d$ / 刻度單位'] + ['%d' % s for s in sep15], [r'扭轉角 $\theta$ / $^\circ$'] + ['%d' % t for t in tw15]], '|c|c|c|c|'),
   fig_en=tab([[r'Separation $d$ / scale units'] + ['%d' % s for s in sep15], [r'Angle of twist $\theta$ / $^\circ$'] + ['%d' % t for t in tw15]], '|c|c|c|c|'))

# S16
F16a = coul(12e-9, 4e-9, 0.04); F16b = coul(4e-9, 4e-9, 0.04)
F16as = float(sci(F16a, 3).replace(r'\times10^{', 'e').replace('}', ''))
F16bs = float(sci(F16b, 3).replace(r'\times10^{', 'e').replace('}', ''))
pr16 = 4 * math.pi * EPS * F16as * 0.04 ** 2
qa16 = 0.04 * math.sqrt(4 * math.pi * EPS * F16bs)
sq(T, 3, r'兩個相同的細小金屬球 X 和 Y 放在絕緣座上，兩球心相距 4.0 cm，如圖所示。X 帶正電，Y 所帶的電荷未知。兩球互相吸引的力為 $%s$ N。把兩球互相接觸後放回原處，兩球互相排斥的力為 $%s$ N。' % (sci(F16a, 3), sci(F16b, 3)) + EZ,
   r'Two identical small metal spheres X and Y stand on insulating stands with their centres 4.0 cm apart, as shown. X is positively charged and the charge on Y is unknown. The spheres attract each other with a force of $%s$ N. After they are made to touch and returned to their positions, they repel each other with a force of $%s$ N.' % (sci(F16a, 3), sci(F16b, 3)) + EN_,
   [P(2, 3, r'求兩球原來所帶電荷的乘積的量值 $|Q_XQ_Y|$。', r'Find the magnitude of the product of the original charges, $|Q_XQ_Y|$.',
      r'$|Q_XQ_Y|=4\pi\varepsilon_0Fr^2=4\pi(8.85\times10^{-12})(%s)(0.040)^2$ \quad 1M\\ $=%s$ C$^2$ \quad 1A' % (sci(F16a, 3), sci(pr16, 2)),
      r'$|Q_XQ_Y|=4\pi\varepsilon_0Fr^2=4\pi(8.85\times10^{-12})(%s)(0.040)^2$ \quad 1M\\ $=%s$ C$^2$ \quad 1A' % (sci(F16a, 3), sci(pr16, 2)), '1M+1A'),
    P(2, 3, r'求兩球接觸後每球所帶的電荷。', r'Find the charge on each sphere after they have touched.',
      r'$q^2=4\pi(8.85\times10^{-12})(%s)(0.040)^2$ \quad 1M\\ $q=%s$ C（正電荷） \quad 1A' % (sci(F16b, 3), sci(qa16, 2)),
      r'$q^2=4\pi(8.85\times10^{-12})(%s)(0.040)^2$ \quad 1M\\ $q=%s$ C (positive) \quad 1A' % (sci(F16b, 3), sci(qa16, 2)), '1M+1A'),
    P(2, 4, r'由此求 X 和 Y 原來所帶的電荷。', r'Hence find the original charges on X and Y.',
      r'$Q_X+Q_Y=2q=+8.0\times10^{-9}$ C，$Q_XQ_Y=-4.8\times10^{-17}$ C$^2$（異號） \quad 1M\\ 解得 $Q_X=+12$ nC，$Q_Y=-4.0$ nC（因中間數值捨入，接受 $Q_X$ 為 $+11.9$ 至 $+12.1$ nC、$Q_Y$ 為 $-4.1$ 至 $-3.9$ nC） \quad 1A',
      r'$Q_X+Q_Y=2q=+8.0\times10^{-9}$ C and $Q_XQ_Y=-4.8\times10^{-17}$ C$^2$ (unlike) \quad 1M\\ Solving: $Q_X=+12$ nC, $Q_Y=-4.0$ nC (because of rounding in intermediate steps, accept $Q_X$ from $+11.9$ to $+12.1$ nC and $Q_Y$ from $-4.1$ to $-3.9$ nC) \quad 1A', '1M+1A')],
   fig=linefig([(0, '+', 'X', None), (3.6, None, 'Y', '?')], [(0, 3.6, '4.0 cm')]))

# S17
F17 = coul(6e-9, 2.5e-9, 0.15)
sq(T, 1, r'兩粒帶電小珠 A 和 B 固定在一把直尺上方，它們的位置如圖所示。A 帶 $+6.0$ nC，B 帶 $-2.5$ nC。兩粒小珠可視為點電荷。' + EZ,
   r'Two charged beads A and B are fixed above a ruler at the positions shown. A carries $+6.0$ nC and B carries $-2.5$ nC. The beads may be treated as point charges.' + EN_,
   [P(1, 2, r'由圖讀出兩粒小珠的距離。', r'Read the separation of the beads from the figure.', r'$25.0-10.0=15.0$ cm \quad 1A', r'$25.0-10.0=15.0$ cm \quad 1A', '1A'),
    P(2, 3, r'計算兩粒小珠之間靜電力的量值。', r'Calculate the magnitude of the electrostatic force between the beads.',
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'6.0\times10^{-9}', r'2.5\times10^{-9}', '0.150'), sci(F17)),
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'6.0\times10^{-9}', r'2.5\times10^{-9}', '0.150'), sci(F17)), '1M+1A'),
    P(1, 2, r'B 所受的力指向哪一方？', r'In which direction is the force on B?', r'向左（指向 A），因為異號電荷互相吸引。 \quad 1', r'To the left (towards A), since unlike charges attract. \quad 1', '1')],
   fig=rulerfig(10, 25, 'A', 'B', '+', '-'))

# S18
F18s_ = coul(40e-9, 25e-9, 0.02); a18 = F18s_ / 0.50e-3
sq(T, 2, r'點電荷 A（$+40$ nC）固定在光滑的水平絕緣面上。一粒質量為 0.50 g、帶 $+25$ nC 的小珠 B 在與 A 相距 2.0 cm 處由靜止釋放，如圖所示。' + EZ,
   r'A point charge A ($+40$ nC) is fixed on a smooth horizontal insulating surface. A bead B of mass 0.50 g carrying $+25$ nC is released from rest 2.0 cm from A, as shown.' + EN_,
   [P(3, 4, r'求 B 在釋放時所受的靜電力及加速度。', r'Find the electrostatic force on B and its acceleration at the moment of release.',
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A\\ $a=\dfrac{F}{m}=\dfrac{%s}{0.50\times10^{-3}}=%s$ m s$^{-2}$ \quad 1A' % (cf(r'40\times10^{-9}', r'25\times10^{-9}', '0.020'), sci(F18s_), sci(F18s_), sf(a18)),
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A\\ $a=\dfrac{F}{m}=\dfrac{%s}{0.50\times10^{-3}}=%s$ m s$^{-2}$ \quad 1A' % (cf(r'40\times10^{-9}', r'25\times10^{-9}', '0.020'), sci(F18s_), sci(F18s_), sf(a18)), '1M+1A+1A'),
    P(2, 3, r'描述並解釋 B 被釋放後，它的加速度和速率怎樣改變。', r'Describe and explain how the acceleration and the speed of B change after it is released.',
      r'B 被推離 A，距離增大，$F\propto\dfrac{1}{r^2}$ 減小，故加速度減小。 \quad 1\\ 力的方向仍與運動方向相同，所以速率持續增加（但增加得愈來愈慢）。 \quad 1',
      r'B is pushed away from A; as the separation increases, $F\propto\dfrac{1}{r^2}$ decreases, so the acceleration decreases. \quad 1\\ The force is still along the motion, so the speed keeps increasing (but more and more slowly). \quad 1', '1+1'),
    P(1, 2, r'求 B 與 A 相距 4.0 cm 時的加速度。', r'Find the acceleration of B when it is 4.0 cm from A.',
      r'$a^{\prime}=\dfrac{%s}{4}=%s$ m s$^{-2}$ \quad 1A' % (sf(a18), sf(a18 / 4)), r'$a^{\prime}=\dfrac{%s}{4}=%s$ m s$^{-2}$ \quad 1A' % (sf(a18), sf(a18 / 4)), '1A')],
   fig=linefig([(0, '+', 'A', '$+40$ nC'), (3.0, '+', 'B', '$+25$ nC')], [(0, 3.0, '2.0 cm')]))

# S19
F19 = coul(3e-6, 5e-6, 0.20)
F19w = 15 / (4 * math.pi * EPS * 20)
sq(T, 2, r'點電荷 X（$+3.0\ \mu$C）和 Y（$-5.0\ \mu$C）相距 20 cm。一名學生計算兩者之間的靜電力，寫出以下算式：\\ $F=\dfrac{(3.0)(5.0)}{4\pi(8.85\times10^{-12})(20)}=%s$ N' % sci(F19w, 2),
   r'Point charges X ($+3.0\ \mu$C) and Y ($-5.0\ \mu$C) are 20 cm apart. A student calculates the electrostatic force between them as follows:\\ $F=\dfrac{(3.0)(5.0)}{4\pi(8.85\times10^{-12})(20)}=%s$ N' % sci(F19w, 2),
   [P(2, 3, r'指出這名學生算式中的錯誤。', r'Point out the mistakes in the student’s working.',
      r'電荷沒有由 $\mu$C 換成 C（應乘 $10^{-6}$）；距離沒有換成 m。 \quad 1\\ 距離沒有平方。 \quad 1',
      r'The charges are not converted from $\mu$C to C (×$10^{-6}$); the distance is not converted to m. \quad 1\\ The distance is not squared. \quad 1', '1+1'),
    P(2, 3, r'求兩者之間靜電力的正確量值。', r'Find the correct magnitude of the electrostatic force between them.',
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'3.0\times10^{-6}', r'5.0\times10^{-6}', '0.20'), sf(F19)),
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'3.0\times10^{-6}', r'5.0\times10^{-6}', '0.20'), sf(F19)), '1M+1A'),
    P(1, 2, r'這個力是引力還是斥力？', r'Is this force attractive or repulsive?', r'引力（異號電荷）。 \quad 1', r'Attractive (unlike charges). \quad 1', '1')])

# S20
F20 = coul(E, E, 5.3e-11); v20 = math.sqrt(F20 * 5.3e-11 / ME); T20 = 2 * math.pi * 5.3e-11 / v20
sq(T, 3, r'在一個簡單的氫原子模型中，電子以半徑 $r=5.3\times10^{-11}$ m 繞質子作勻速圓周運動，如圖所示。（電子電荷 $=-1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）' + EZ,
   r'In a simple model of the hydrogen atom, the electron moves in uniform circular motion of radius $r=5.3\times10^{-11}$ m about the proton, as shown. (Charge of an electron $=-1.60\times10^{-19}$ C; mass of an electron $=9.11\times10^{-31}$ kg)' + EN_,
   [P(2, 3, r'求質子施於電子的靜電力的量值。', r'Find the magnitude of the electrostatic force exerted by the proton on the electron.',
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'1.60\times10^{-19}', r'1.60\times10^{-19}', r'5.3\times10^{-11}'), sci(F20)),
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'1.60\times10^{-19}', r'1.60\times10^{-19}', r'5.3\times10^{-11}'), sci(F20)), '1M+1A'),
    P(2, 3, r'這個力提供電子所需的向心力。求電子的速率。', r'This force provides the centripetal force on the electron. Find the speed of the electron.',
      r'$F=\dfrac{mv^2}{r}$，$v=\sqrt{\dfrac{(%s)(5.3\times10^{-11})}{9.11\times10^{-31}}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sci(F20), sci(v20)),
      r'$F=\dfrac{mv^2}{r}$, $v=\sqrt{\dfrac{(%s)(5.3\times10^{-11})}{9.11\times10^{-31}}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sci(F20), sci(v20)), '1M+1A'),
    P(2, 3, r'求電子繞質子一周所需的時間。', r'Find the time taken for the electron to go round the proton once.',
      r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(5.3\times10^{-11})}{%s}$ \quad 1M\\ $=%s$ s \quad 1A' % (sci(v20), sci(T20)),
      r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(5.3\times10^{-11})}{%s}$ \quad 1M\\ $=%s$ s \quad 1A' % (sci(v20), sci(T20)), '1M+1A')],
   **F2(orbitfig))

# ======================================================================
#  multi — SQ
# ======================================================================
T = 'multi'

# M1
f1x = coul(6e-9, 2e-9, 0.03); f1z = coul(4e-9, 2e-9, 0.04)
sq(T, 1, r'三個點電荷 X（$+6.0$ nC）、Y（$+2.0$ nC）和 Z（$-4.0$ nC）固定在一條直線上，XY $=3.0$ cm，YZ $=4.0$ cm，如圖所示。' + EZ,
   r'Three point charges X ($+6.0$ nC), Y ($+2.0$ nC) and Z ($-4.0$ nC) are fixed on a straight line, with XY $=3.0$ cm and YZ $=4.0$ cm, as shown.' + EN_,
   [P(2, 3, r'求 X 施於 Y 的力，並寫出方向。', r'Find the force exerted by X on Y and state its direction.',
      r'$F_X=%s$ \quad 1M\\ $=%s$ N，向右（背離 X） \quad 1A' % (cf(r'6.0\times10^{-9}', r'2.0\times10^{-9}', '0.030'), sci(f1x)),
      r'$F_X=%s$ \quad 1M\\ $=%s$ N, to the right (away from X) \quad 1A' % (cf(r'6.0\times10^{-9}', r'2.0\times10^{-9}', '0.030'), sci(f1x)), '1M+1A'),
    P(1, 2, r'求 Z 施於 Y 的力，並寫出方向。', r'Find the force exerted by Z on Y and state its direction.',
      r'$F_Z=%s$ N，向右（指向 Z） \quad 1A' % sci(f1z), r'$F_Z=%s$ N, to the right (towards Z) \quad 1A' % sci(f1z), '1A'),
    P(2, 3, r'求 Y 所受的合力。', r'Find the net force on Y.',
      r'兩力同向，相加 \quad 1M\\ $F=%s$ N，向右 \quad 1A' % sci(f1x + f1z), r'The two forces are in the same direction and add \quad 1M\\ $F=%s$ N, to the right \quad 1A' % sci(f1x + f1z), '1M+1A')],
   fig=linefig([(0, '+', 'X', '$+6.0$ nC'), (2.4, '+', 'Y', '$+2.0$ nC'), (5.6, '-', 'Z', '$-4.0$ nC')], [(0, 2.4, '3.0 cm'), (2.4, 5.6, '4.0 cm')], dy=-1.0))

# M2
f2a = coul(5e-9, 2e-9, 0.04); f2b = coul(3e-9, 2e-9, 0.03); f2n = math.hypot(f2a, f2b); a2 = math.degrees(math.atan(f2b / f2a))
sq(T, 2, r'一個 $+2.0$ nC 的點電荷放在 C。點電荷 A（$+5.0$ nC）在 C 的右方 4.0 cm，點電荷 B（$-3.0$ nC）在 C 的正上方 3.0 cm，如圖所示。' + EZ,
   r'A $+2.0$ nC point charge is placed at C. Point charge A ($+5.0$ nC) is 4.0 cm to the right of C, and point charge B ($-3.0$ nC) is 3.0 cm directly above C, as shown.' + EN_,
   [P(2, 3, r'求 A 和 B 各自施於 C 的電荷的力，並寫出方向。', r'Find the force exerted by each of A and B on the charge at C, and state the directions.',
      r'$F_A=%s$ N，向左 \quad 1\\ $F_B=%s$ N，向上 \quad 1' % (sci(f2a), sci(f2b)), r'$F_A=%s$ N, to the left \quad 1\\ $F_B=%s$ N, upwards \quad 1' % (sci(f2a), sci(f2b)), '1+1'),
    P(2, 3, r'求 C 的電荷所受合力的量值。', r'Find the magnitude of the net force on the charge at C.',
      r'$F=\sqrt{F_A^2+F_B^2}$ \quad 1M\\ $=%s$ N \quad 1A' % sci(f2n), r'$F=\sqrt{F_A^2+F_B^2}$ \quad 1M\\ $=%s$ N \quad 1A' % sci(f2n), '1M+1A'),
    P(1, 2, r'求合力與水平所成的角，並說明合力指向哪一方。', r'Find the angle between the net force and the horizontal, and state where the net force points.',
      r'$\tan\alpha=\dfrac{F_B}{F_A}$，$\alpha=%s^\circ$，指向左上方 \quad 1A' % sf(a2, 3), r'$\tan\alpha=\dfrac{F_B}{F_A}$, $\alpha=%s^\circ$, towards the upper left \quad 1A' % sf(a2, 3), '1A'),
    P(1, 2, r'若把 B 換成 $+3.0$ nC 的點電荷，合力的方向有甚麼改變？', r'If B is replaced by a $+3.0$ nC point charge, how does the direction of the net force change?',
      r'B 改為排斥 C（向下），合力變為指向左下方（與水平所成的角不變）。 \quad 1', r'B now repels C (downwards), so the net force points to the lower left (same angle with the horizontal). \quad 1', '1')],
   fig=rightfig(('+', 'C'), ('+', 'A'), ('-', 'B'), 3.2, 2.4, '4.0 cm', '3.0 cm'))

# M3
sq(T, 2, r'點電荷 X（$+18$ nC）和 Y（$+2.0$ nC）固定在相距 12 cm 的兩點，如圖所示。在 X 和 Y 之間有一點 N，放在 N 的細小正電荷所受的合力為零。',
   r'Point charges X ($+18$ nC) and Y ($+2.0$ nC) are fixed 12 cm apart, as shown. At a point N between X and Y, the net force on a small positive charge is zero.',
   [P(2, 3, r'解釋為何 N 較接近 Y。', r'Explain why N is closer to Y.',
      r'在 N 點兩個斥力的量值要相等。 \quad 1\\ Y 的電荷較小，測試電荷必須較接近 Y，Y 的力才可與 X 的力相等。 \quad 1',
      r'At N the two repulsive forces must be equal in magnitude. \quad 1\\ Y has the smaller charge, so the test charge must be closer to Y for Y’s force to equal X’s. \quad 1', '1+1'),
    P(2, 3, r'求 N 與 X 的距離。', r'Find the distance of N from X.',
      r'$\dfrac{18}{x^2}=\dfrac{2.0}{(12-x)^2}$ \quad 1M\\ $\dfrac{x}{12-x}=3$，$x=9.0$ cm \quad 1A', r'$\dfrac{18}{x^2}=\dfrac{2.0}{(12-x)^2}$ \quad 1M\\ $\dfrac{x}{12-x}=3$, $x=9.0$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'把放在 N 的正電荷沿 XY 稍向 Y 移動。它所受的合力指向哪一方？', r'The positive charge at N is displaced slightly along XY towards Y. In which direction is the net force on it?',
      r'指向 X（返回 N），因為 Y 的斥力增大而 X 的斥力減小。 \quad 1', r'Towards X (back towards N), since the repulsion by Y increases and that by X decreases. \quad 1', '1')],
   fig=linefig([(0, '+', 'X', '$+18$ nC'), (5.4, '+', 'Y', '$+2.0$ nC')], [(0, 5.4, '12 cm')]))

# M4
f4x = coul(9e-9, 1e-9, 0.20); f4y = coul(1e-9, 1e-9, 0.10)
sq(T, 3, r'點電荷 X（$+9.0$ nC）和 Y（$-1.0$ nC）固定在相距 10 cm 的兩點，如圖所示。' + EZ,
   r'Point charges X ($+9.0$ nC) and Y ($-1.0$ nC) are fixed 10 cm apart, as shown.' + EN_,
   [P(1, 2, r'解釋為何在 X 和 Y 之間，沒有一點能令細小正電荷所受的合力為零。', r'Explain why there is no point between X and Y at which the net force on a small positive charge is zero.',
      r'在兩者之間，X 的斥力和 Y 的引力都指向 Y，兩力同向，不能抵消。 \quad 1', r'Between them, the repulsion by X and the attraction by Y both point towards Y; the forces are in the same direction and cannot cancel. \quad 1', '1'),
    P(2, 3, r'在 XY 的延長線上，合力為零的點與 X 相距多遠？', r'On the line XY produced, how far from X is the point at which the net force is zero?',
      r'該點在 Y 的外側（較小電荷的一方），設與 X 相距 $x$：$\dfrac{9.0}{x^2}=\dfrac{1.0}{(x-10)^2}$ \quad 1M\\ $x=3(x-10)$，$x=15$ cm \quad 1A',
      r'The point is beyond Y (the smaller charge). With $x$ from X: $\dfrac{9.0}{x^2}=\dfrac{1.0}{(x-10)^2}$ \quad 1M\\ $x=3(x-10)$, $x=15$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'一個 $+1.0$ nC 的點電荷放在 XY 延長線上與 X 相距 20 cm 的位置（在 Y 的外側）。求它所受的合力。', r'A $+1.0$ nC point charge is placed on XY produced, 20 cm from X (beyond Y). Find the net force on it.',
      r'X 的斥力 $=%s$ N（背離 X），Y 的引力 $=%s$ N（指向 Y） \quad 1M\\ 合力 $=%s$ N，背離 X \quad 1A' % (sci(f4x), sci(f4y), sci(f4x - f4y)),
      r'Repulsion by X $=%s$ N (away from X); attraction by Y $=%s$ N (towards Y) \quad 1M\\ Net force $=%s$ N, away from X \quad 1A' % (sci(f4x), sci(f4y), sci(f4x - f4y)), '1M+1A')],
   fig=linefig([(0, '+', 'X', '$+9.0$ nC'), (3.6, '-', 'Y', '$-1.0$ nC')], [(0, 3.6, '10 cm')]))

# M5
f5 = coul(4e-9, 4e-9, 0.05)
sq(T, 2, r'點電荷 A（$+4.0$ nC）、B（$+4.0$ nC）和 C（$-4.0$ nC）固定在邊長為 5.0 cm 的等邊三角形的三個頂點，如圖所示。' + EZ,
   r'Point charges A ($+4.0$ nC), B ($+4.0$ nC) and C ($-4.0$ nC) are fixed at the vertices of an equilateral triangle of side 5.0 cm, as shown.' + EN_,
   [P(2, 3, r'求任何兩個電荷之間靜電力的量值 $F$。', r'Find the magnitude $F$ of the electrostatic force between any two of the charges.',
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'4.0\times10^{-9}', r'4.0\times10^{-9}', '0.050'), sci(f5)),
      r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'4.0\times10^{-9}', r'4.0\times10^{-9}', '0.050'), sci(f5)), '1M+1A'),
    P(2, 3, r'求 C 所受合力的量值，並描述它的方向。', r'Find the magnitude of the net force on C and describe its direction.',
      r'兩個引力各 $F$，夾角 $60^\circ$：$2F\cos30^\circ=%s$ N \quad 1A\\ 鉛垂向下，指向 AB 的中點 \quad 1' % sci(math.sqrt(3) * f5),
      r'Two attractions, each $F$, $60^\circ$ apart: $2F\cos30^\circ=%s$ N \quad 1A\\ Vertically downwards, towards the midpoint of AB \quad 1' % sci(math.sqrt(3) * f5), '1A+1'),
    P(2, 3, r'求 A 所受合力的量值，並描述它的方向。', r'Find the magnitude of the net force on A and describe its direction.',
      r'B 的斥力（向左）與 C 的引力（指向 C）各為 $F$，夾角 $120^\circ$ \quad 1M\\ 合力 $=F=%s$ N，方向與 BC 平行（由 B 指向 C 的方向） \quad 1A' % sci(f5),
      r'The repulsion by B (to the left) and the attraction by C (towards C), each $F$, are $120^\circ$ apart \quad 1M\\ Net force $=F=%s$ N, parallel to BC (in the direction from B to C) \quad 1A' % sci(f5), '1M+1A')],
   fig=trifig([('+', 'A', '$+4.0$ nC'), ('+', 'B', '$+4.0$ nC'), ('-', 'C', '$-4.0$ nC')], '5.0 cm'))

# M6
f6x = coul(20e-9, 2e-9, 0.04); f6y = coul(5e-9, 2e-9, 0.11)
sq(T, 2, r'兩個點電荷 X（$+20$ nC）和 Y（$+5.0$ nC）固定在一根光滑的水平絕緣棒的兩端，相距 15 cm。一粒帶電小珠 B 穿在棒上，可沿棒自由滑動，如圖所示。' + EZ,
   r'Two point charges X ($+20$ nC) and Y ($+5.0$ nC) are fixed at the ends of a smooth horizontal insulating rod, 15 cm apart. A charged bead B is threaded on the rod and can slide freely along it, as shown.' + EN_,
   [P(2, 3, r'若 B 帶正電，求 B 的平衡位置與 X 的距離。', r'If B is positive, find the distance of its equilibrium position from X.',
      r'$\dfrac{20}{x^2}=\dfrac{5.0}{(15-x)^2}$ \quad 1M\\ $\dfrac{x}{15-x}=2$，$x=10$ cm \quad 1A', r'$\dfrac{20}{x^2}=\dfrac{5.0}{(15-x)^2}$ \quad 1M\\ $\dfrac{x}{15-x}=2$, $x=10$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'若 B 改為帶負電，它在 (a) 的位置是否仍處於平衡？解釋你的答案。', r'If B is negative instead, is it still in equilibrium at the position in (a)? Explain your answer.',
      r'是。兩個力都變為引力，方向都反轉，但量值仍然相等。 \quad 1', r'Yes. Both forces become attractive and reverse in direction, but their magnitudes are still equal. \quad 1', '1'),
    P(2, 3, r'若 B 帶 $+2.0$ nC，並被移至與 X 相距 4.0 cm 處，求它所受的合力。', r'If B carries $+2.0$ nC and is moved to 4.0 cm from X, find the net force on it.',
      r'$F_X=%s$ N（指向 Y），$F_Y=%s$ N（指向 X） \quad 1M\\ 合力 $=%s$ N，指向 Y \quad 1A' % (sci(f6x), sci(f6y), sci(f6x - f6y)),
      r'$F_X=%s$ N (towards Y), $F_Y=%s$ N (towards X) \quad 1M\\ Net force $=%s$ N, towards Y \quad 1A' % (sci(f6x), sci(f6y), sci(f6x - f6y)), '1M+1A')],
   fig=linefig([(0, '+', 'X', '$+20$ nC'), (4.0, None, 'B', None), (6.0, '+', 'Y', '$+5.0$ nC')], [(0, 6.0, '15 cm')],
               extra=r'\draw[line width=2.2pt,gray!60] (0.2,0) -- (5.8,0);'))

# M7
f7a = coul(2e-9, 1e-9, 0.03); f7b = coul(2e-9, 1e-9, 0.05)
fx7 = f7b * 0.8; fy7 = f7a - f7b * 0.6; fn7 = math.hypot(fx7, fy7); an7 = math.degrees(math.atan(fx7 / fy7))
sq(T, 3, r'在圖中的正方形方格上，每格的邊長代表 1.0 cm。點電荷 X（$+2.0$ nC）和 Y（$-2.0$ nC）固定在圖中的位置，一個 $+1.0$ nC 的點電荷放在 P。' + EZ,
   r'On the square grid shown, the side of each square represents 1.0 cm. Point charges X ($+2.0$ nC) and Y ($-2.0$ nC) are fixed at the positions shown, and a $+1.0$ nC point charge is placed at P.' + EN_,
   [P(2, 3, r'求 X 施於 P 點電荷的力，並寫出方向。', r'Find the force exerted by X on the charge at P and state its direction.',
      r'XP $=3.0$ cm，$F_X=%s$ \quad 1M\\ $=%s$ N，鉛垂向上（背離 X） \quad 1A' % (cf(r'2.0\times10^{-9}', r'1.0\times10^{-9}', '0.030'), sci(f7a)),
      r'XP $=3.0$ cm, $F_X=%s$ \quad 1M\\ $=%s$ N, vertically upwards (away from X) \quad 1A' % (cf(r'2.0\times10^{-9}', r'1.0\times10^{-9}', '0.030'), sci(f7a)), '1M+1A'),
    P(1, 2, r'求 Y 施於 P 點電荷的力的量值。', r'Find the magnitude of the force exerted by Y on the charge at P.',
      r'YP $=\sqrt{3.0^2+4.0^2}=5.0$ cm，$F_Y=%s$ N（指向 Y） \quad 1A' % sci(f7b), r'YP $=\sqrt{3.0^2+4.0^2}=5.0$ cm, $F_Y=%s$ N (towards Y) \quad 1A' % sci(f7b), '1A'),
    P(3, 5, r'求 P 點電荷所受合力的量值及方向。', r'Find the magnitude and direction of the net force on the charge at P.',
      r'水平分量：$F_Y\times\dfrac{4}{5}=%s$ N（向右）；鉛垂分量：$F_X-F_Y\times\dfrac{3}{5}=%s$ N（向上） \quad 1M\\ $F=%s$ N \quad 1A\\ 與鉛垂向上的方向成 $%s^\circ$，偏向右 \quad 1A' % (sci(fx7), sci(fy7), sci(fn7), sf(an7, 3)),
      r'Horizontal: $F_Y\times\dfrac{4}{5}=%s$ N (to the right); vertical: $F_X-F_Y\times\dfrac{3}{5}=%s$ N (upwards) \quad 1M\\ $F=%s$ N \quad 1A\\ At $%s^\circ$ to the upward vertical, towards the right \quad 1A' % (sci(fx7), sci(fy7), sci(fn7), sf(an7, 3)), '1M+1A+1A')],
   fig=gridfig(5, 4, [(0, 0, '+', 'X', 'below left'), (4, 0, '-', 'Y', 'below right')], pts=[(0, 3, 'P', 'above left')]))

# M8
f8 = coul(3e-9, 3e-9, 0.02)
sq(T, 1, r'三個點電荷 X、Y 和 Z 各帶 $+3.0$ nC，固定在一條直線上，XY $=$ YZ $=2.0$ cm，如圖所示。' + EZ,
   r'Three point charges X, Y and Z, each $+3.0$ nC, are fixed on a straight line with XY $=$ YZ $=2.0$ cm, as shown.' + EN_,
   [P(1, 2, r'Y 所受的合力是多少？解釋你的答案。', r'What is the net force on Y? Explain your answer.',
      r'零。X 和 Z 施於 Y 的斥力大小相等、方向相反。 \quad 1', r'Zero. The repulsions by X and Z on Y are equal in magnitude and opposite in direction. \quad 1', '1'),
    P(3, 4, r'求 Z 所受的合力。', r'Find the net force on Z.',
      r'Y 的斥力 $=%s$ N \quad 1M\\ X 的斥力（距離 4.0 cm）$=%s$ N，兩力同向 \quad 1M\\ 合力 $=%s$ N，背離 Y \quad 1A' % (sci(f8), sci(f8 / 4), sci(f8 * 1.25)),
      r'Repulsion by Y $=%s$ N \quad 1M\\ Repulsion by X (4.0 cm away) $=%s$ N, in the same direction \quad 1M\\ Net force $=%s$ N, away from Y \quad 1A' % (sci(f8), sci(f8 / 4), sci(f8 * 1.25)), '1M+1M+1A'),
    P(2, 3, r'若把 Y 換成 $-3.0$ nC 的點電荷，求 Z 所受的合力。', r'If Y is replaced by a $-3.0$ nC point charge, find the net force on Z.',
      r'Y 改為吸引 Z（$%s$ N，指向 Y），X 仍排斥 Z（$%s$ N） \quad 1M\\ 合力 $=%s$ N，指向 Y \quad 1A' % (sci(f8), sci(f8 / 4), sci(f8 * 0.75)),
      r'Y now attracts Z ($%s$ N towards Y); X still repels Z ($%s$ N) \quad 1M\\ Net force $=%s$ N, towards Y \quad 1A' % (sci(f8), sci(f8 / 4), sci(f8 * 0.75)), '1M+1A')],
   fig=linefig([(0, '+', 'X', '$+3.0$ nC'), (2.4, '+', 'Y', '$+3.0$ nC'), (4.8, '+', 'Z', '$+3.0$ nC')], [(0, 2.4, '2.0 cm'), (2.4, 4.8, '2.0 cm')]))

# M9
f9 = coul(3e-9, 2e-9, 0.05)
sq(T, 2, r'兩個 $-3.0$ nC 的點電荷 A 和 B 相距 8.0 cm。一個 $+2.0$ nC 的點電荷放在 AB 的中垂線上的 P 點，P 與 AB 的中點相距 3.0 cm，如圖所示。' + EZ,
   r'Two $-3.0$ nC point charges A and B are 8.0 cm apart. A $+2.0$ nC point charge is placed at P on the perpendicular bisector of AB, 3.0 cm from the midpoint of AB, as shown.' + EN_,
   [P(2, 3, r'求 A 施於 P 點電荷的力的量值。', r'Find the magnitude of the force exerted by A on the charge at P.',
      r'AP $=\sqrt{4.0^2+3.0^2}=5.0$ cm \quad 1\\ $F_A=%s=%s$ N \quad 1A' % (cf(r'3.0\times10^{-9}', r'2.0\times10^{-9}', '0.050'), sci(f9)),
      r'AP $=\sqrt{4.0^2+3.0^2}=5.0$ cm \quad 1\\ $F_A=%s=%s$ N \quad 1A' % (cf(r'3.0\times10^{-9}', r'2.0\times10^{-9}', '0.050'), sci(f9)), '1+1A'),
    P(3, 4, r'求 P 點電荷所受合力的量值及方向。', r'Find the magnitude and direction of the net force on the charge at P.',
      r'兩力的水平分量互相抵消 \quad 1\\ 鉛垂分量：$2\times%s\times\dfrac{3}{5}$ \quad 1M\\ $=%s$ N，鉛垂向下（指向 AB 的中點） \quad 1A' % (sci(f9), sci(2 * f9 * 0.6)),
      r'The horizontal components cancel \quad 1\\ Vertical components: $2\times%s\times\dfrac{3}{5}$ \quad 1M\\ $=%s$ N, vertically downwards (towards the midpoint of AB) \quad 1A' % (sci(f9), sci(2 * f9 * 0.6)), '1+1M+1A')],
   fig=isofig(2.4, 1.8, [('-', 'A'), ('-', 'B')], ('+', 'P'), '4.0 cm', '3.0 cm'))

# M10
q10m = 9 * (2 / 8) ** 2
sq(T, 3, r'兩個點電荷 X（$+1.0$ nC）和 Y（$+9.0$ nC）相距 8.0 cm，兩者都可自由移動。要令三個電荷全部處於平衡，在 X 和 Y 的連線上放置第三個點電荷 Z，如圖所示。',
   r'Two point charges X ($+1.0$ nC) and Y ($+9.0$ nC) are 8.0 cm apart and both are free to move. A third point charge Z is placed on the line XY so that all three charges are in equilibrium, as shown.',
   [P(2, 3, r'求 Z 與 X 的距離。', r'Find the distance of Z from X.',
      r'Z 的合力為零：$\dfrac{1.0}{x^2}=\dfrac{9.0}{(8.0-x)^2}$ \quad 1M\\ $8.0-x=3x$，$x=2.0$ cm \quad 1A', r'Net force on Z is zero: $\dfrac{1.0}{x^2}=\dfrac{9.0}{(8.0-x)^2}$ \quad 1M\\ $8.0-x=3x$, $x=2.0$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'考慮 X 的平衡，求 Z 的電荷。', r'By considering the equilibrium of X, find the charge of Z.',
      r'Y 推 X 離開，Z 必須吸引 X，故 Z 帶負電：$\dfrac{|q|(1.0)}{2.0^2}=\dfrac{(9.0)(1.0)}{8.0^2}$ \quad 1M\\ $q=-%s$ nC \quad 1A' % sf(q10m, 2),
      r'Y pushes X away, so Z must attract X and is negative: $\dfrac{|q|(1.0)}{2.0^2}=\dfrac{(9.0)(1.0)}{8.0^2}$ \quad 1M\\ $q=-%s$ nC \quad 1A' % sf(q10m, 2), '1M+1A'),
    P(2, 3, r'證明 Y 也處於平衡。', r'Show that Y is also in equilibrium.',
      r'X 施於 Y 的斥力 $\propto\dfrac{(1.0)(9.0)}{8.0^2}=0.141$；Z 施於 Y 的引力 $\propto\dfrac{(%s)(9.0)}{6.0^2}=0.141$ \quad 1\\ 兩力大小相等、方向相反，Y 平衡。 \quad 1' % sf(q10m, 3),
      r'Repulsion of Y by X $\propto\dfrac{(1.0)(9.0)}{8.0^2}=0.141$; attraction of Y by Z $\propto\dfrac{(%s)(9.0)}{6.0^2}=0.141$ \quad 1\\ They are equal and opposite, so Y is in equilibrium. \quad 1' % sf(q10m, 3), '1+1')],
   fig=linefig([(0, '+', 'X', '$+1.0$ nC'), (1.5, None, 'Z', '?'), (6.0, '+', 'Y', '$+9.0$ nC')], [(0, 6.0, '8.0 cm')]))

# ======================================================================
#  coul — S
# ======================================================================
T = 'coul'
v = coul(2.5e-9, 4e-9, 0.03)
S(T, 1, 2, 3, r'兩個點電荷分別帶 $+2.5$ nC 和 $+4.0$ nC，相距 3.0 cm。求兩者之間靜電力的量值。' + EZ,
  r'Two point charges of $+2.5$ nC and $+4.0$ nC are 3.0 cm apart. Find the magnitude of the electrostatic force between them.' + EN_,
  r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'2.5\times10^{-9}', r'4.0\times10^{-9}', '0.030'), sci(v)),
  r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'2.5\times10^{-9}', r'4.0\times10^{-9}', '0.030'), sci(v)))
S(T, 1, 2, 3, r'兩個帶電細小球體相距 5.0 cm 時，彼此之間的靜電力為 $6.0\times10^{-4}$ N。兩球的電荷量不變。求兩者相距 (i) 10 cm、(ii) 2.5 cm 時的靜電力。',
  r'The electrostatic force between two small charged spheres 5.0 cm apart is $6.0\times10^{-4}$ N. The charges are unchanged. Find the force when they are (i) 10 cm and (ii) 2.5 cm apart.',
  r'(i) $\dfrac{6.0\times10^{-4}}{4}=1.5\times10^{-4}$ N \quad 1A\\ (ii) $4\times6.0\times10^{-4}=2.4\times10^{-3}$ N \quad 1A',
  r'(i) $\dfrac{6.0\times10^{-4}}{4}=1.5\times10^{-4}$ N \quad 1A\\ (ii) $4\times6.0\times10^{-4}=2.4\times10^{-3}$ N \quad 1A')
v = math.sqrt(K * 2.25e-12 / 2.0)
S(T, 2, 2, 3, r'兩個點電荷各帶 $-1.5\ \mu$C，互相排斥的力為 2.0 N。求兩者的距離。' + EZ,
  r'Two point charges, each $-1.5\ \mu$C, repel each other with a force of 2.0 N. Find their separation.' + EN_,
  r'$r^2=\dfrac{(1.5\times10^{-6})^2}{4\pi(8.85\times10^{-12})(2.0)}$ \quad 1M\\ $r=%s$ m \quad 1A' % sf(v),
  r'$r^2=\dfrac{(1.5\times10^{-6})^2}{4\pi(8.85\times10^{-12})(2.0)}$ \quad 1M\\ $r=%s$ m \quad 1A' % sf(v))
v = 0.08 * math.sqrt(4.5e-3 / K)
S(T, 2, 2, 3, r'兩個相同的細小球體帶等量的電荷，兩球心相距 8.0 cm 時，互相排斥的力為 $4.5\times10^{-3}$ N。求每球所帶電荷的量值。' + EZ,
  r'Two identical small spheres carry equal charges. When their centres are 8.0 cm apart, they repel each other with a force of $4.5\times10^{-3}$ N. Find the magnitude of the charge on each sphere.' + EN_,
  r'$Q^2=4\pi(8.85\times10^{-12})(4.5\times10^{-3})(0.080)^2$ \quad 1M\\ $Q=%s$ C \quad 1A' % sci(v),
  r'$Q^2=4\pi(8.85\times10^{-12})(4.5\times10^{-3})(0.080)^2$ \quad 1M\\ $Q=%s$ C \quad 1A' % sci(v))
v = coul(3e-9, 3e-9, 0.03)
S(T, 2, 3, 4, r'兩個相同的細小金屬球分別帶 $+7.0$ nC 和 $-1.0$ nC。兩球互相接觸後分開，兩球心相距 3.0 cm。求兩球之間的靜電力，並說明它是引力還是斥力。' + EZ,
  r'Two identical small metal spheres carry $+7.0$ nC and $-1.0$ nC. They are made to touch and then separated until their centres are 3.0 cm apart. Find the electrostatic force between them and state whether it is attractive or repulsive.' + EN_,
  r'每球帶 $\dfrac{7.0-1.0}{2}=+3.0$ nC \quad 1A\\ $F=%s=%s$ N \quad 1M+1A（斥力）' % (cf(r'3.0\times10^{-9}', r'3.0\times10^{-9}', '0.030'), sci(v)),
  r'Each carries $\dfrac{7.0-1.0}{2}=+3.0$ nC \quad 1A\\ $F=%s=%s$ N \quad 1M+1A (repulsive)' % (cf(r'3.0\times10^{-9}', r'3.0\times10^{-9}', '0.030'), sci(v)))
v = coul(5.6e-9, 5.6e-9, 0.04)
S(T, 2, 3, 4, r'金屬球 X 帶 $-5.6$ nC。(i) X 多了多少粒電子？(ii) X 與一個帶 $+5.6$ nC 的金屬球 Y 相距 4.0 cm（兩者可視為點電荷），求兩者之間的靜電力。（電子電荷 $=-1.60\times10^{-19}$ C）' + EZ,
  r'Metal sphere X carries $-5.6$ nC. (i) How many excess electrons does X have? (ii) X is 4.0 cm from a metal sphere Y carrying $+5.6$ nC (both may be treated as point charges). Find the electrostatic force between them. (Charge of an electron $=-1.60\times10^{-19}$ C)' + EN_,
  r'(i) $n=\dfrac{5.6\times10^{-9}}{1.60\times10^{-19}}=3.5\times10^{10}$ \quad 1A\\ (ii) $F=%s$ \quad 1M\\ $=%s$ N（引力） \quad 1A' % (cf(r'5.6\times10^{-9}', r'5.6\times10^{-9}', '0.040'), sci(v)),
  r'(i) $n=\dfrac{5.6\times10^{-9}}{1.60\times10^{-19}}=3.5\times10^{10}$ \quad 1A\\ (ii) $F=%s$ \quad 1M\\ $=%s$ N (attractive) \quad 1A' % (cf(r'5.6\times10^{-9}', r'5.6\times10^{-9}', '0.040'), sci(v)))
S(T, 1, 2, 3, r'兩個點電荷之間的靜電力為 $1.8\times10^{-3}$ N。若其中一個電荷變為原來的 4 倍，而兩者的距離加倍，求新的靜電力。',
  r'The electrostatic force between two point charges is $1.8\times10^{-3}$ N. If one charge becomes 4 times its original value and the separation is doubled, find the new force.',
  r'$F^{\prime}=1.8\times10^{-3}\times\dfrac{4}{2^2}$ \quad 1M\\ $=1.8\times10^{-3}$ N（不變） \quad 1A',
  r'$F^{\prime}=1.8\times10^{-3}\times\dfrac{4}{2^2}$ \quad 1M\\ $=1.8\times10^{-3}$ N (unchanged) \quad 1A')
v = coul(50e-9, 80e-9, 0.06); a = v / 2.0e-3
S(T, 2, 3, 4, r'一粒質量為 2.0 g、帶 $+50$ nC 的小珠放在光滑的水平絕緣面上，與一個固定的 $+80$ nC 點電荷相距 6.0 cm。求小珠在該處所受的靜電力及加速度。' + EZ,
  r'A bead of mass 2.0 g carrying $+50$ nC is on a smooth horizontal insulating surface, 6.0 cm from a fixed $+80$ nC point charge. Find the electrostatic force on the bead and its acceleration at that position.' + EN_,
  r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A\\ $a=\dfrac{%s}{2.0\times10^{-3}}=%s$ m s$^{-2}$ \quad 1A' % (cf(r'50\times10^{-9}', r'80\times10^{-9}', '0.060'), sci(v), sci(v), sf(a)),
  r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A\\ $a=\dfrac{%s}{2.0\times10^{-3}}=%s$ m s$^{-2}$ \quad 1A' % (cf(r'50\times10^{-9}', r'80\times10^{-9}', '0.060'), sci(v), sci(v), sf(a)))
S(T, 3, 3, 4, r'兩個點電荷的電荷量不變。把兩者移近 1.0 cm 後，它們之間的靜電力變為原來的 2.25 倍。求兩者原來的距離。',
  r'The charges of two point charges are unchanged. After they are moved 1.0 cm closer together, the electrostatic force between them becomes 2.25 times the original. Find their original separation.',
  r'$\left(\dfrac{r}{r-1.0}\right)^2=2.25$ \quad 1M\\ $\dfrac{r}{r-1.0}=1.5$ \quad 1M\\ $r=3.0$ cm \quad 1A',
  r'$\left(\dfrac{r}{r-1.0}\right)^2=2.25$ \quad 1M\\ $\dfrac{r}{r-1.0}=1.5$ \quad 1M\\ $r=3.0$ cm \quad 1A')
v = math.degrees(math.atan(2.4e-3 / (0.50e-3 * g)))
S(T, 2, 2, 3, r'一個質量為 0.50 g 的帶電小球以絕緣線懸掛，它受到一個 $2.4\times10^{-3}$ N 的水平靜電力而保持靜止。求絕緣線與鉛垂線的夾角。（$g=9.81$ m s$^{-2}$）',
  r'A charged small ball of mass 0.50 g hangs from an insulating thread and is at rest under a horizontal electrostatic force of $2.4\times10^{-3}$ N. Find the angle between the thread and the vertical. ($g=9.81$ m s$^{-2}$)',
  r'$\tan\theta=\dfrac{F}{mg}=\dfrac{2.4\times10^{-3}}{(0.50\times10^{-3})(9.81)}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % sf(v),
  r'$\tan\theta=\dfrac{F}{mg}=\dfrac{2.4\times10^{-3}}{(0.50\times10^{-3})(9.81)}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % sf(v))
v = coul(E, E, 2.0e-10)
S(T, 1, 2, 3, r'在氟化鋰晶體中，一個鋰離子 Li$^+$（電荷 $+e$）與相鄰的氟離子 F$^-$（電荷 $-e$）相距 $2.0\times10^{-10}$ m。求兩者之間靜電力的量值。（$e=1.60\times10^{-19}$ C）' + EZ,
  r'In a lithium fluoride crystal, a lithium ion Li$^+$ (charge $+e$) is $2.0\times10^{-10}$ m from a neighbouring fluoride ion F$^-$ (charge $-e$). Find the magnitude of the electrostatic force between them. ($e=1.60\times10^{-19}$ C)' + EN_,
  r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'1.60\times10^{-19}', r'1.60\times10^{-19}', r'2.0\times10^{-10}'), sci(v)),
  r'$F=%s$ \quad 1M\\ $=%s$ N \quad 1A' % (cf(r'1.60\times10^{-19}', r'1.60\times10^{-19}', r'2.0\times10^{-10}'), sci(v)))
v = 0.10 * math.sqrt(1.0e-3 * g / K)
S(T, 3, 3, 4, r'兩個相同的細小球體質量各為 1.0 g，帶等量的同號電荷，兩球心相距 10 cm。若兩球之間的斥力等於其中一個球的重量，求每球所帶電荷的量值。（$g=9.81$ m s$^{-2}$）' + EZ,
  r'Two identical small spheres, each of mass 1.0 g, carry equal charges of the same sign, with their centres 10 cm apart. If the repulsion between them equals the weight of one sphere, find the magnitude of the charge on each sphere. ($g=9.81$ m s$^{-2}$)' + EN_,
  r'$mg=(1.0\times10^{-3})(9.81)=9.81\times10^{-3}$ N \quad 1M\\ $\dfrac{Q^2}{4\pi\varepsilon_0(0.10)^2}=9.81\times10^{-3}$ \quad 1M\\ $Q=%s$ C \quad 1A' % sci(v),
  r'$mg=(1.0\times10^{-3})(9.81)=9.81\times10^{-3}$ N \quad 1M\\ $\dfrac{Q^2}{4\pi\varepsilon_0(0.10)^2}=9.81\times10^{-3}$ \quad 1M\\ $Q=%s$ C \quad 1A' % sci(v))
v = 3.0e-4 * 2 / 1.5 ** 2
S(T, 2, 2, 3, r'點電荷 X（$+Q$）和 Y（$+Q$）相距 $r$，互相排斥的力為 $3.0\times10^{-4}$ N。把 Y 移走，在與 X 相距 $1.5r$ 處放置一個 $-2Q$ 的點電荷 Z。求 X 與 Z 之間的力，並說明它是引力還是斥力。',
  r'Point charges X ($+Q$) and Y ($+Q$) are a distance $r$ apart and repel each other with a force of $3.0\times10^{-4}$ N. Y is removed, and a point charge Z of $-2Q$ is placed $1.5r$ from X. Find the force between X and Z and state whether it is attractive or repulsive.',
  r'$F^{\prime}=3.0\times10^{-4}\times\dfrac{2}{1.5^2}$ \quad 1M\\ $=%s$ N，引力 \quad 1A' % sci(v),
  r'$F^{\prime}=3.0\times10^{-4}\times\dfrac{2}{1.5^2}$ \quad 1M\\ $=%s$ N, attractive \quad 1A' % sci(v))

# ======================================================================
#  multi — S
# ======================================================================
T = 'multi'
fa = coul(3e-9, 1e-9, 0.01); fb = coul(3e-9, 1e-9, 0.03)
S(T, 1, 3, 4, r'兩個點電荷 A 和 B 各帶 $+3.0$ nC，相距 4.0 cm。一個 $+1.0$ nC 的點電荷放在 AB 上與 A 相距 1.0 cm 的位置。求它所受的合力。' + EZ,
  r'Two point charges A and B, each $+3.0$ nC, are 4.0 cm apart. A $+1.0$ nC point charge is placed on AB, 1.0 cm from A. Find the net force on it.' + EN_,
  r'$F_A=%s$ N（指向 B），$F_B=%s$ N（指向 A） \quad 1M+1A\\ 合力 $=%s$ N，指向 B \quad 1A' % (sci(fa), sci(fb), sci(fa - fb)),
  r'$F_A=%s$ N (towards B), $F_B=%s$ N (towards A) \quad 1M+1A\\ Net force $=%s$ N, towards B \quad 1A' % (sci(fa), sci(fb), sci(fa - fb)))
v = math.hypot(2.4e-4, 1.0e-4); a = math.degrees(math.atan(1.0 / 2.4))
S(T, 1, 2, 3, r'一個點電荷受到另外兩個點電荷的力：一個是 $2.4\times10^{-4}$ N，向東；另一個是 $1.0\times10^{-4}$ N，向北。求合力的量值及方向。',
  r'A point charge experiences forces from two other point charges: one of $2.4\times10^{-4}$ N due east and one of $1.0\times10^{-4}$ N due north. Find the magnitude and direction of the net force.',
  r'$F=\sqrt{(2.4\times10^{-4})^2+(1.0\times10^{-4})^2}=%s$ N \quad 1A\\ $\tan\alpha=\dfrac{1.0}{2.4}$，方向為東偏北 $%s^\circ$ \quad 1A' % (sci(v, 2), sf(a)),
  r'$F=\sqrt{(2.4\times10^{-4})^2+(1.0\times10^{-4})^2}=%s$ N \quad 1A\\ $\tan\alpha=\dfrac{1.0}{2.4}$; direction: $%s^\circ$ north of east \quad 1A' % (sci(v, 2), sf(a)))
S(T, 2, 2, 3, r'點電荷 $+2.0$ nC 和 $+8.0$ nC 固定在相距 9.0 cm 的兩點。在兩者的連線上，細小正電荷應放在哪裏，所受的合力才會是零？',
  r'Point charges of $+2.0$ nC and $+8.0$ nC are fixed 9.0 cm apart. Where on the line joining them should a small positive charge be placed so that the net force on it is zero?',
  r'$\dfrac{2.0}{x^2}=\dfrac{8.0}{(9.0-x)^2}$ \quad 1M\\ $9.0-x=2x$，$x=3.0$ cm，即在兩者之間、與 $+2.0$ nC 相距 3.0 cm \quad 1A',
  r'$\dfrac{2.0}{x^2}=\dfrac{8.0}{(9.0-x)^2}$ \quad 1M\\ $9.0-x=2x$, $x=3.0$ cm, i.e. between them, 3.0 cm from the $+2.0$ nC charge \quad 1A')
fy = coul(1e-9, 1e-9, 0.02); fx = coul(2e-9, 1e-9, 0.04)
S(T, 2, 3, 4, r'三個點電荷 X（$-2.0$ nC）、Y（$+1.0$ nC）和 Z（$+1.0$ nC）依次固定在一條直線上，XY $=$ YZ $=2.0$ cm。求 Z 所受的合力。' + EZ,
  r'Three point charges X ($-2.0$ nC), Y ($+1.0$ nC) and Z ($+1.0$ nC) are fixed in that order on a straight line, with XY $=$ YZ $=2.0$ cm. Find the net force on Z.' + EN_,
  r'Y 排斥 Z：$%s$ N（背離 Y） \quad 1M\\ X 吸引 Z（距離 4.0 cm）：$%s$ N（指向 Y） \quad 1A\\ 合力 $=%s$ N，背離 Y \quad 1A' % (sci(fy), sci(fx), sci(fy - fx)),
  r'Y repels Z: $%s$ N (away from Y) \quad 1M\\ X attracts Z (4.0 cm away): $%s$ N (towards Y) \quad 1A\\ Net force $=%s$ N, away from Y \quad 1A' % (sci(fy), sci(fx), sci(fy - fx)))
f = coul(2e-9, 2e-9, 0.03)
S(T, 2, 3, 4, r'三個 $+2.0$ nC 的點電荷固定在邊長為 3.0 cm 的等邊三角形的三個頂點。求作用於其中一個電荷的合力的量值。' + EZ,
  r'Three $+2.0$ nC point charges are fixed at the vertices of an equilateral triangle of side 3.0 cm. Find the magnitude of the net force on one of the charges.' + EN_,
  r'每對電荷之間 $F=%s$ N \quad 1A\\ 兩力夾角 $60^\circ$：$F_{\mathrm{net}}=2F\cos30^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (sci(f), sci(math.sqrt(3) * f)),
  r'For each pair, $F=%s$ N \quad 1A\\ The two forces are $60^\circ$ apart: $F_{\mathrm{net}}=2F\cos30^\circ$ \quad 1M\\ $=%s$ N \quad 1A' % (sci(f), sci(math.sqrt(3) * f)))
f = coul(4e-9, 1e-9, 0.04 / math.sqrt(2))
S(T, 3, 3, 4, r'三個 $+4.0$ nC 的點電荷固定在邊長為 4.0 cm 的正方形的三個角，第四個角沒有電荷。一個 $+1.0$ nC 的點電荷放在正方形的中心。求它所受的合力。' + EZ,
  r'Three $+4.0$ nC point charges are fixed at three corners of a square of side 4.0 cm; the fourth corner is empty. A $+1.0$ nC point charge is placed at the centre of the square. Find the net force on it.' + EN_,
  r'對角的兩個電荷施於中心電荷的力互相抵消，合力等於與空角相對的那個電荷所施的力。 \quad 1\\ 距離 $=\dfrac{4.0}{\sqrt{2}}=2.83$ cm，$F=%s$ N \quad 1M\\ $=%s$ N，指向空角 \quad 1A' % (cf(r'4.0\times10^{-9}', r'1.0\times10^{-9}', '0.0283'), sci(f)),
  r'The forces from the two charges at opposite corners cancel, so the net force equals the force from the charge opposite the empty corner. \quad 1\\ Distance $=\dfrac{4.0}{\sqrt{2}}=2.83$ cm, $F=%s$ \quad 1M\\ $=%s$ N, towards the empty corner \quad 1A' % (cf(r'4.0\times10^{-9}', r'1.0\times10^{-9}', '0.0283'), sci(f)))
S(T, 2, 2, 3, r'點電荷 X（$+4.0$ nC）固定在一條直線上。P 點與 X 相距 3.0 cm，另一個點電荷 Y 固定在 X 的同一方、與 X 相距 9.0 cm 處（P 在 X 和 Y 之間）。放在 P 點的細小電荷所受的合力為零。求 Y 的電荷。',
  r'Point charge X ($+4.0$ nC) is fixed on a straight line. Point P is 3.0 cm from X, and another point charge Y is fixed 9.0 cm from X on the same side (P is between X and Y). The net force on a small charge at P is zero. Find the charge of Y.',
  r'$\dfrac{4.0}{3.0^2}=\dfrac{Q_Y}{6.0^2}$ \quad 1M\\ $Q_Y=+16$ nC \quad 1A', r'$\dfrac{4.0}{3.0^2}=\dfrac{Q_Y}{6.0^2}$ \quad 1M\\ $Q_Y=+16$ nC \quad 1A')


# ---------------- 分配 MC 答案字母 ----------------
def _assign():
    mcq = [q for q in Q if q['kind'] == 'MC']
    target = {'A': 13, 'B': 13, 'C': 12, 'D': 12}
    for q in mcq:
        if 'answer' in q:
            target[q['answer']] -= 1
    pool = [L for L, n in target.items() for _ in range(n)]
    random.Random(21).shuffle(pool)
    it = iter(pool)
    for q in mcq:
        if 'answer' in q:
            continue
        L = next(it)
        pos = 'ABCD'.index(L)
        c, w = q.pop('_c'), q.pop('_w')
        opts = list(w)
        opts.insert(pos, c)
        if any(isinstance(o, tuple) for o in opts):
            q['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
            q['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
            q['_chk'] = c[0] if isinstance(c, tuple) else c
            q['_chk_en'] = c[1] if isinstance(c, tuple) else c
        else:
            q['opts'] = opts
            q['_chk'] = c
        q['answer'] = L


_assign()


def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('coul', 'MC'): 33, ('coul', 'SQ'): 20, ('coul', 'S'): 13,
                           ('multi', 'MC'): 17, ('multi', 'SQ'): 10, ('multi', 'S'): 7}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            idx = 'ABCD'.index(q['answer'])
            o = q.get('opts_zh') or q['opts']
            assert o[idx] == q['_chk'], (i, o[idx], q['_chk'])
            if 'opts_en' in q:
                assert q['opts_en'][idx] == q['_chk_en'], i
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, (i, sum(p['marks'] for p in q['parts']))
        else:
            assert 2 <= q['marks'] <= 3, i
    # 數值重算
    assert abs(r11 - 18.0) < 1e-9
    assert abs(N18 - 5.0e9) / 5.0e9 < 1e-3
    assert abs(q27 - 2.0e-8) / 2.0e-8 < 2e-3
    assert abs(Q23 - 1.05e-7) < 1e-9
    assert abs(fn - math.hypot(fA, fB)) < 1e-15
    assert abs(qa16 - 4.0e-9) / 4.0e-9 < 2e-3 and abs(pr16 - 4.8e-17) / 4.8e-17 < 2e-3
    assert abs(q10m - 0.5625) < 1e-12
    # Y 在 M10 平衡
    assert abs(1.0 * 9.0 / 64 - q10m * 9.0 / 36) < 1e-12
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
