# B3 新題（批次 B3-b7）：摩擦力與終端速度、升降機與視重、牛頓第二定律（綜合題、數據分析、多段運動、逆向推算）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math
import random

TOPICS = {'fric': {'zh': '摩擦力與終端速度', 'en': 'Friction and terminal velocity'},
          'lift': {'zh': '升降機與視重', 'en': 'Lifts and apparent weight'},
          'n2': {'zh': '牛頓第二定律', 'en': "Newton's second law"}}

G = 9.81
GZ = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r' (Take $g=9.81$ m s$^{-2}$.)'
A2 = r'm s$^{-2}$'
MS = r'm s$^{-1}$'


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
    e = math.floor(math.log10(abs(x)) + 1e-12)
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def N(x, n=3):
    """力（N）：|x| ≥ 10000 用科學記數。"""
    return (r'$%s$ N' % sci(x, n)) if abs(x) >= 1e4 else '%s N' % sf(x, n)


def ok(x, y, tol=1e-9):
    assert abs(x - y) < tol * max(1, abs(y)), (x, y)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>=Stealth]'
END = r'\end{tikzpicture}'
LB = {'zh': {'scale': '磅秤', 'sb': '彈簧秤', 'cable': '鋼纜', 'string': '繩', 'lift': '升降機'},
      'en': {'scale': 'scale', 'sb': 'spring balance', 'cable': 'cable', 'string': 'string', 'lift': 'lift'}}


def hatch(x0, y0, x1, y1, d=0.18):
    """手繪斜線陰影（代替 patterns 庫）。"""
    b = r'\begin{scope}\clip (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0, y0, x1, y1)
    h = y1 - y0
    x = x0 - h
    while x < x1:
        b += r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y0, x + h, y1)
        x += d
    return b + r'\end{scope}'


def person(x, y):
    """站立的人（簡圖），腳底在 (x, y)。"""
    return (r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f);' % (x - 0.22, y, x, y + 0.8, x + 0.22, y) +
            r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y + 0.8, x, y + 1.65) +
            r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f);' % (x - 0.3, y + 1.0, x, y + 1.5, x + 0.3, y + 1.0) +
            r'\draw[thick] (%.2f,%.2f) circle (0.22);' % (x, y + 1.9))


def lift(L, kind='person', arrows=(), inner=None):
    """升降機。kind: person / box / hang / stack / hang2。arrows: [(標籤, 'up'/'down')]，畫在升降機右邊。"""
    t = LB[L]
    W, H = 2.8, 3.2
    b = PIC
    b += hatch(0.6, 4.2, 2.2, 4.4) + r'\draw (0.6,4.2) -- (2.2,4.2);'
    b += r'\draw[thick] (1.4,4.2) -- (1.4,%.2f);' % H
    b += r'\node[right,font=\footnotesize] at (1.45,3.75) {%s};' % t['cable']
    b += r'\draw[line width=1.2pt] (0,0) rectangle (%.2f,%.2f);' % (W, H)
    if kind == 'person':
        b += r'\draw[fill=gray!25] (0.8,0) rectangle (2.0,0.2);'
        b += person(1.4, 0.2)
        b += r'\draw (0.85,0.1) -- (-0.4,0.55) node[left,font=\footnotesize] {%s};' % t['scale']
    elif kind == 'box':
        b += r'\draw[fill=gray!25] (0.7,0) rectangle (2.1,0.2);'
        b += r'\draw[thick,fill=white] (0.95,0.2) rectangle (1.85,1.1);'
        if inner:
            b += r'\node at (1.4,0.65) {%s};' % inner
        b += r'\draw (0.75,0.1) -- (-0.4,0.55) node[left,font=\footnotesize] {%s};' % t['scale']
    elif kind == 'hang':
        b += r'\draw[thick] (1.4,%.2f) -- (1.4,2.85);' % H
        b += r'\draw[thick,fill=white] (1.2,1.95) rectangle (1.6,2.85);'
        b += r'\draw (1.25,2.6) -- (1.55,2.6) (1.25,2.4) -- (1.55,2.4) (1.25,2.2) -- (1.55,2.2);'
        b += r'\draw[thick] (1.4,1.95) -- (1.4,1.55);'
        b += r'\draw[thick,fill=gray!25] (0.85,0.85) rectangle (1.95,1.55);'
        if inner:
            b += r'\node[font=\footnotesize] at (1.4,1.2) {%s};' % inner
        b += r'\draw (1.2,2.4) -- (-0.4,2.4) node[left,font=\footnotesize] {%s};' % t['sb']
    elif kind == 'hang2':
        b += r'\draw[thick] (1.4,%.2f) -- (1.4,2.55);' % H
        b += r'\draw[thick,fill=gray!25] (1.1,2.0) rectangle (1.7,2.55); \node at (1.4,2.275) {P};'
        b += r'\draw[thick] (1.4,2.0) -- (1.4,1.35);'
        b += r'\draw[thick,fill=gray!25] (1.05,0.7) rectangle (1.75,1.35); \node at (1.4,1.025) {Q};'
        b += r'\node[right] at (1.45,2.88) {X}; \node[right] at (1.45,1.68) {Y};'
    elif kind == 'stack':
        b += r'\draw[thick,fill=gray!15] (0.6,0) rectangle (2.2,0.9); \node at (1.4,0.45) {B};'
        b += r'\draw[thick,fill=gray!35] (0.9,0.9) rectangle (1.9,1.6); \node at (1.4,1.25) {A};'
    for i, (lab, d) in enumerate(arrows):
        x = 3.35 + 0.95 * i
        y0, y1 = (1.0, 2.2) if d == 'up' else (2.2, 1.0)
        b += r'\draw[->,thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y0, x, y1)
        b += r'\node[right,inner sep=2pt] at (%.2f,1.6) {%s};' % (x, lab)
    return b + END


def graph(xmax, dx, ymin, ymax, dy, xlab, ylab, lines=(), steps=(), kx=1, ky=1, c=0.45, xtl=None, ytl=None,
          dash=(), vals=True, vfmt=None):
    """方格線圖（方格是正方形）。dx, dy：每格代表的數值；kx, ky：每幾格標一個刻度。
    lines：[[(x,y),...], ...] 折線；steps：[(x0,x1,y,標籤)] 水平段（讀數–時間圖）。"""
    X = lambda v: v / dx * c
    Y = lambda v: v / dy * c
    W, Y0, Y1 = X(xmax), Y(ymin), Y(ymax)
    b = PIC
    b += r'\draw[gray!40,step=%.3f] (0,%.3f) grid (%.3f,%.3f);' % (c, Y0, W, Y1)
    b += r'\draw[->] (0,%.3f) -- (0,%.3f) node[above] {%s};' % (Y0, Y1 + 0.45, ylab)
    b += r'\draw[->] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.45, xlab)
    nx = int(round(xmax / dx))
    for i in range(0, nx + 1, kx):
        if i == 0:
            continue
        lab = (xtl or (lambda v: ('%g' % v)))(i * dx)
        yy = Y0 if ymin < 0 else 0
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (X(i * dx), yy, lab)
    if ymin >= 0:
        b += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    ny0, ny1 = int(round(ymin / dy)), int(round(ymax / dy))
    for j in range(ny0, ny1 + 1):
        if j == 0 or j % ky or (ymin < 0 and j == ny0):
            continue
        lab = (ytl or (lambda v: ('$%g$' % v)))(j * dy)
        b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (Y(j * dy), lab)
    if ymin < 0:
        b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    for pts in lines:
        b += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % (X(p[0]), Y(p[1])) for p in pts) + ';'
    prev = None
    for st_ in steps:
        x0, x1, y, lab = st_[:4]
        pos = st_[4] if len(st_) > 4 else 'above'
        if prev is not None:
            b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x0), Y(prev), X(x0), Y(y))
        b += r'\draw[very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x0), Y(y), X(x1), Y(y))
        if lab:
            xl = (X(x0) + X(x1)) / 2 if pos == 'above' else X(x0) + 0.08
            b += r'\node[%s,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (pos, xl, Y(y) + (0.05 if pos == 'above' else -0.05), lab)
        prev = y
    for (x, y) in dash:
        b += r'\draw[dashed] (%.3f,0) -- (%.3f,%.3f);' % (X(x), X(x), Y(y))
    return b + END


def table(rows, cw=1.5, hw=2.6, rh=0.62):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    if isinstance(cw, (int, float)):
        cw = [cw] * (ncol - 1)
    W = hw + sum(cw)
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    x = hw
    xs = []
    for cc in range(ncol - 1):
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
        xs.append(x + cw[cc] / 2)
        x += cw[cc]
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for cc, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (xs[cc], y, v)
    return b + END


def tfig(zh_rows, en_rows, **k):
    return {'fig_zh': table(zh_rows, **k), 'fig_en': table(en_rows, **k)}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def ground(x0, x1, y=0.0):
    return (hatch(x0, y - 0.2, x1, y) +
            r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x0, y, x1, y))


def blocks(L, labs, ws, force=None, string=False, fside='left', smooth=True):
    """地上一排方塊。labs: 方塊標籤（可含質量）；ws: 寬；force=(標籤)；string=True 時方塊之間用繩連接。"""
    b = PIC
    x = 1.6
    pos = []
    gap = 1.2 if string else 0.0
    for lab, w in zip(labs, ws):
        b += r'\draw[thick,fill=gray!15] (%.2f,0) rectangle (%.2f,0.9); \node at (%.2f,0.45) {%s};' % (x, x + w, x + w / 2, lab)
        pos.append((x, x + w))
        x += w + gap
    if string:
        for i in range(len(pos) - 1):
            b += r'\draw[thick] (%.2f,0.45) -- (%.2f,0.45);' % (pos[i][1], pos[i + 1][0])
    end = x - gap
    b += ground(0.2, end + 2.0)
    if force:
        if fside == 'left':
            b += r'\draw[->,very thick] (0.2,0.45) -- (1.55,0.45) node[midway,above] {%s};' % force
        else:
            b += r'\draw[->,very thick] (%.2f,0.45) -- (%.2f,0.45) node[midway,above] {%s};' % (end + 0.05, end + 1.6, force)
    if smooth:
        b += r'\node[below,font=\footnotesize] at (%.2f,-0.25) {%s};' % ((end + 1.6) / 2 + 0.3, '光滑水平面' if L == 'zh' else 'smooth horizontal surface')
    return b + END


def train(L):
    t = {'zh': ('機車', '車卡 1', '車卡 2', '前進方向'), 'en': ('locomotive', 'carriage 1', 'carriage 2', 'direction of motion')}[L]
    b = PIC
    xs = [(6.4, 9.0, t[0]), (3.4, 5.9, t[1]), (0.4, 2.9, t[2])]
    for (x0, x1, lab) in xs:
        b += r'\draw[thick,fill=gray!12] (%.2f,0.25) rectangle (%.2f,1.25); \node at (%.2f,0.75) {%s};' % (x0, x1, (x0 + x1) / 2, lab)
        b += r'\draw[thick,fill=white] (%.2f,0.15) circle (0.15) (%.2f,0.15) circle (0.15);' % (x0 + 0.45, x1 - 0.45)
    b += r'\draw[thick] (5.9,0.6) -- (6.4,0.6) (2.9,0.6) -- (3.4,0.6);'
    b += r'\node[above] at (6.15,0.6) {P}; \node[above] at (3.15,0.6) {Q};'
    b += r'\draw[->,thick] (9.2,1.6) -- (10.4,1.6) node[midway,above] {%s};' % t[3]
    b += r'\draw[thick] (0,0) -- (10.6,0);'
    return b + END


def pulley(L, m1, m2):
    t = {'zh': ('光滑桌面', '小車'), 'en': ('smooth table', 'trolley')}[L]
    b = PIC
    b += r'\draw[thick] (0,1.6) -- (5.0,1.6) -- (5.0,-1.6);'
    b += hatch(0, 1.4, 5.0, 1.6)
    b += r'\draw[thick,fill=gray!15] (1.0,1.75) rectangle (2.8,2.45); \node at (1.9,2.1) {%s};' % m1
    b += r'\draw[thick,fill=white] (1.35,1.68) circle (0.08) (2.45,1.68) circle (0.08);'
    b += r'\node[below,font=\footnotesize] at (2.0,1.35) {%s};' % t[0]
    b += r'\draw[thick] (2.8,2.1) -- (5.25,2.1);'
    b += r'\draw[thick] (5.25,1.85) circle (0.25); \draw[thick] (5.0,1.6) -- (5.25,1.85);'
    b += r'\draw[thick] (5.5,1.85) -- (5.5,0.2);'
    b += r'\draw[thick,fill=gray!35] (5.2,-0.5) rectangle (5.8,0.2); \node[right] at (5.85,-0.15) {%s};' % m2
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
_LET = list('ABCD' * 13)[:50]
random.Random(7307).shuffle(_LET)
_li = [0]


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = _LET[_li[0]]; _li[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    assert len(opts) == 3
    opts.insert(pos, correct)
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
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


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def both(x):
    return (x, x)




Q = []
VT = r'$v$ / m s$^{-1}$'
TS = r'$t$ / s'


def nm(x, n=3):
    """數學模式內的數值（不含 $）。"""
    return sci(x, n) if abs(x) >= 1e4 else sf(x, n)


# ---------------- 本批次額外圖件 ----------------
AT = r'$a$ / m s$^{-2}$'


def addtxt(g, items, dx, dy, c=0.45):
    """在 graph() 的圖上加點及標籤：items = [(x, y, 標籤, 位置)]。"""
    s = ''
    for (x, y, lab, pos) in items:
        X, Y = x / dx * c, y / dy * c
        s += r'\fill (%.3f,%.3f) circle (1.6pt); \node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X, Y, pos, X, Y, lab)
    return g[:-len(END)] + s + END


def curve(f, t0, t1, n=40):
    return [(t0 + (t1 - t0) * i / n, f(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]


def fbox(lab, left=None, right=None, up=None, down=None, grd=True, w=1.8, h=1.0):
    """地上（或空中）一個方塊，四邊可加力箭咀（箭咀由方塊出發）。"""
    b = PIC
    b += r'\draw[thick,fill=gray!15] (0,0) rectangle (%.2f,%.2f); \node at (%.2f,%.2f) {%s};' % (w, h, w / 2, h / 2, lab)
    if grd:
        b += ground(-1.9, w + 1.9)
    if left:
        b += r'\draw[->,very thick] (0,%.2f) -- (-1.6,%.2f) node[midway,above] {%s};' % (h / 2, h / 2, left)
    if right:
        b += r'\draw[->,very thick] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,above] {%s};' % (w, h / 2, w + 1.6, h / 2, right)
    if up:
        b += r'\draw[->,very thick] (%.2f,%.2f) -- (%.2f,%.2f) node[right] {%s};' % (w / 2, h, w / 2, h + 1.2, up)
    if down:
        b += r'\draw[->,very thick] (%.2f,%.2f) -- (%.2f,%.2f) node[right] {%s};' % (w / 2, h / 2, w / 2, -1.0, down)
    return b + END


def drone(up, down):
    b = PIC
    b += r'\draw[thick,fill=gray!20] (-0.7,0) rectangle (0.7,0.35);'
    b += r'\draw[thick] (-0.7,0.3) -- (-1.3,0.55) (0.7,0.3) -- (1.3,0.55);'
    b += r'\draw[very thick] (-1.75,0.6) -- (-0.85,0.6) (0.85,0.6) -- (1.75,0.6);'
    b += r'\draw[->,very thick] (0,0.35) -- (0,1.6) node[right] {%s};' % up
    b += r'\draw[->,very thick] (0,0.15) -- (0,-1.1) node[right] {%s};' % down
    return b + END


def fourR(L, order):
    """四幅 R–t 簡圖 P、Q、R、S。order：每幅的三段高度（相對 W：+1 高於、0 等於、-1 低於）。"""
    b = PIC
    for k, seg in enumerate(order):
        x0 = k * 3.4
        b += r'\draw[->] (%.2f,0) -- (%.2f,2.2) node[above,font=\footnotesize] {$R$};' % (x0, x0)
        b += r'\draw[->] (%.2f,0) -- (%.2f,0) node[below,font=\footnotesize] {$t$};' % (x0, x0 + 2.8)
        b += r'\draw[dashed] (%.2f,1.1) -- (%.2f,1.1);' % (x0, x0 + 2.6)
        b += r'\node[left,font=\footnotesize] at (%.2f,1.1) {$W$};' % x0
        ys = [1.1 + 0.55 * v for v in seg]
        xs = [(0.0, 0.8), (0.8, 1.8), (1.8, 2.6)]
        prev = None
        for (a, c_), y in zip(xs, ys):
            if prev is not None and abs(prev - y) > 1e-6:
                b += r'\draw[thin,dotted] (%.2f,%.2f) -- (%.2f,%.2f);' % (x0 + a, prev, x0 + a, y)
            b += r'\draw[very thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x0 + a, y, x0 + c_, y)
            prev = y
        b += r'\node[font=\bfseries] at (%.2f,-0.55) {%s};' % (x0 + 1.3, 'PQRS'[k])
    return b + END


# =====================================================================
#                       牛頓第二定律  MC（16）
# =====================================================================
T = 'n2'

# N1 易：表中求小車質量
Fs, As = [0.60, 1.20, 1.80, 2.40], [0.40, 0.80, 1.20, 1.60]
mN1 = Fs[-1] / As[-1]
Q.append(mc(T, 1,
    r'一名學生在已補償摩擦的跑道上，用力感應器以不同的合力 $F$ 拉動同一架小車，並量度小車的加速度 $a$，結果如下表。小車的質量是多少？',
    r'On a friction-compensated runway, a student uses a force sensor to pull the same trolley with different net forces $F$ and measures the acceleration $a$ of the trolley. The results are shown in the table. What is the mass of the trolley?',
    '%s kg' % sf(mN1), ['%s kg' % sf(As[-1] / Fs[-1]), '%s kg' % sf(2.40 / 0.80), '%s kg' % sf(0.60 / 0.80)],
    r'每組數據 $\dfrac{F}{a}$ 都相同：$m=\dfrac{2.40}{1.60}=%s$ kg。%s kg 是 $\dfrac{a}{F}$（倒轉了）；%s kg 和 %s kg 是把不同行的 $F$ 和 $a$ 配錯了。' % (sf(mN1), sf(As[-1] / Fs[-1]), sf(2.40 / 0.80), sf(0.60 / 0.80)),
    r'$\dfrac{F}{a}$ is the same for every pair: $m=\dfrac{2.40}{1.60}=%s$ kg. %s kg is $\dfrac{a}{F}$ (inverted); %s kg and %s kg pair an $F$ with an $a$ from a different column.' % (sf(mN1), sf(As[-1] / Fs[-1]), sf(2.40 / 0.80), sf(0.60 / 0.80)),
    **tfig([('$F$ / N', ['%.2f' % x for x in Fs]), (A2.join(['$a$ / ', '']), ['%.2f' % x for x in As])],
           [('$F$ / N', ['%.2f' % x for x in Fs]), (A2.join(['$a$ / ', '']), ['%.2f' % x for x in As])], cw=1.3, hw=2.2)))

# N2 易：v–t 圖求合力
m, v1, t1 = 2.5, 6.0, 4.0
a = v1 / t1
Q.append(mc(T, 1,
    r'下圖顯示一架 $2.5$ kg 的遙控車在水平直路上由靜止開始運動的速度–時間線圖。在首 $4.0$ s 內，作用於遙控車的合力是多少？',
    r'The graph shows the velocity–time graph of a $2.5$ kg remote-controlled car starting from rest on a straight level road. What is the net force acting on the car during the first $4.0$ s?',
    N(m * a), [N(m * v1), N(m / a), N(m * t1)],
    r'$a=\dfrac{6.0}{4.0}=%s$ %s，$F=ma=2.5\times%s=%s$ N。%s 是 $mv$；%s 是 $\dfrac{m}{a}$；%s 是 $m\times t$，都不是合力。' % (sf(a, 2), A2, sf(a, 2), sf(m * a), N(m * v1), N(m / a), N(m * t1)),
    r'$a=\dfrac{6.0}{4.0}=%s$ %s, $F=ma=2.5\times%s=%s$ N. %s is $mv$; %s is $\dfrac{m}{a}$; %s is $m\times t$ — none of them is the net force.' % (sf(a, 2), A2, sf(a, 2), sf(m * a), N(m * v1), N(m / a), N(m * t1)),
    fig=graph(6, 1, 0, 8, 1, TS, VT, lines=[[(0, 0), (4, 6), (6, 6)]], kx=1, ky=2)))

# N3 易：比例
Q.append(mc(T, 1,
    r'一個合力 $F$ 使質量為 $m$ 的物體以加速度 $a$ 加速。若合力增至 $3F$，而物體的質量減至 $\dfrac{m}{2}$，物體的加速度會變成多少？',
    r'A net force $F$ gives an object of mass $m$ an acceleration $a$. If the net force is increased to $3F$ and the mass of the object is reduced to $\dfrac{m}{2}$, what will the acceleration become?',
    both('$6a$'), [both('$1.5a$'), both('$3a$'), both('$0.5a$')],
    r'$a\propto\dfrac{F}{m}$：$a_{\text{新}}=\dfrac{3F}{m/2}=6\times\dfrac{F}{m}=6a$。$1.5a$ 是誤以為 $a\propto Fm$；$3a$ 是忽略了質量的改變；$0.5a$ 是只考慮質量而且以為 $a\propto m$。',
    r'$a\propto\dfrac{F}{m}$: $a_{\text{new}}=\dfrac{3F}{m/2}=6\times\dfrac{F}{m}=6a$. $1.5a$ wrongly takes $a\propto Fm$; $3a$ ignores the change in mass; $0.5a$ considers the mass only and wrongly takes $a\propto m$.'))

# N4 易：渡輪阻力
m, Fth, a = 3.0e4, 4.5e4, 0.80
R = Fth - m * a
Q.append(mc(T, 1,
    r'一艘質量為 $3.0\times10^{4}$ kg 的電動渡輪在平靜水面上沿直線行駛。推進器產生 $4.5\times10^{4}$ N 的向前推力，渡輪的加速度為 $0.80$ %s。水對渡輪的阻力是多少？' % A2,
    r'An electric ferry of mass $3.0\times10^{4}$ kg travels in a straight line on calm water. The propellers produce a forward thrust of $4.5\times10^{4}$ N and the acceleration of the ferry is $0.80$ %s. What is the resistive force of the water on the ferry?' % A2,
    N(R), [N(m * a), N(Fth + m * a), N(Fth)],
    r'$F_{\text{推}}-R=ma\Rightarrow R=4.5\times10^{4}-3.0\times10^{4}\times0.80=%s$ N。%s 是 $ma$（把它當作阻力）；%s 是把 $ma$ 加到推力上；%s 是以為阻力等於推力（只在勻速時成立）。' % (nm(R), N(m * a), N(Fth + m * a), N(Fth)),
    r'$F_{\text{thrust}}-R=ma\Rightarrow R=4.5\times10^{4}-3.0\times10^{4}\times0.80=%s$ N. %s is $ma$ taken as the resistance; %s adds $ma$ to the thrust; %s assumes the resistance equals the thrust (true only at constant velocity).' % (nm(R), N(m * a), N(Fth + m * a), N(Fth))))

# N5 易：每 0.50 s 速率增加 2.0
m = 1.5
a = 2.0 / 0.50
Q.append(mc(T, 1,
    r'一個恆定的合力作用於一架 $1.5$ kg 的小車，小車的速率每 $0.50$ s 增加 $2.0$ %s。合力的大小是多少？' % MS,
    r'A constant net force acts on a $1.5$ kg trolley, and the speed of the trolley increases by $2.0$ %s every $0.50$ s. What is the magnitude of the net force?' % MS,
    N(m * a), [N(m * 2.0), N(m * 0.50), N(m / a)],
    r'$a=\dfrac{2.0}{0.50}=%s$ %s，$F=1.5\times%s=%s$ N。%s 是把速率增加量 $2.0$ %s 當作加速度；%s 是把時間當作加速度；%s 是 $\dfrac{m}{a}$。' % (sf(a, 2), A2, sf(a, 2), sf(m * a), N(m * 2.0), MS, N(m * 0.5), N(m / a)),
    r'$a=\dfrac{2.0}{0.50}=%s$ %s, $F=1.5\times%s=%s$ N. %s treats the increase in speed $2.0$ %s as the acceleration; %s treats the time as the acceleration; %s is $\dfrac{m}{a}$.' % (sf(a, 2), A2, sf(a, 2), sf(m * a), N(m * 2.0), MS, N(m * 0.5), N(m / a))))

# N6 中：打點計時器紙帶
L6 = [1.8, 3.4, 5.0, 6.6]
m = 0.80
dL = (L6[1] - L6[0]) / 100
a = dL / 0.10 / 0.10
ok(a, 1.6)
Q.append(mc(T, 2,
    r'一架 $0.80$ kg 的小車拉着紙帶穿過 50 Hz 的打點計時器，在已補償摩擦的跑道上加速。把紙帶由起點起每 5 個點間隔剪成一段（每段代表 $0.10$ s），各段的長度如下表。作用於小車的合力是多少？',
    r'A $0.80$ kg trolley pulls a tape through a 50 Hz ticker-tape timer and accelerates along a friction-compensated runway. The tape is cut into strips of 5 dot-intervals each (each strip represents $0.10$ s). The lengths of consecutive strips are shown in the table. What is the net force on the trolley?',
    N(m * a, 2), [N(m * dL / 0.10, 2), N(m * dL / 0.02 ** 2, 2), N(m * a * 100, 2)],
    r'每段的平均速度：$\dfrac{0.018}{0.10}=0.18$ %s、$0.34$ %s……每 $0.10$ s 增加 $0.16$ %s，$a=\dfrac{0.16}{0.10}=1.6$ %s，$F=0.80\times1.6=%s$ N。%s 是只用 $\dfrac{\Delta s}{T}$（漏除一次 $T$）；%s 是把每段時間當作 $0.02$ s；%s 是沒有把 cm 換成 m。' % (MS, MS, MS, A2, sf(m * a, 2), N(m * dL / 0.10, 2), N(m * dL / 0.02 ** 2, 2), N(m * a * 100, 2)),
    r'Average velocity of each strip: $\dfrac{0.018}{0.10}=0.18$ %s, $0.34$ %s, … It increases by $0.16$ %s every $0.10$ s, so $a=\dfrac{0.16}{0.10}=1.6$ %s and $F=0.80\times1.6=%s$ N. %s uses only $\dfrac{\Delta s}{T}$ (one $T$ missing); %s takes each strip as $0.02$ s; %s forgets to convert cm to m.' % (MS, MS, MS, A2, sf(m * a, 2), N(m * dL / 0.10, 2), N(m * dL / 0.02 ** 2, 2), N(m * a * 100, 2)),
    **tfig([('紙帶段', ['1', '2', '3', '4']), ('長度 / cm', ['%.1f' % x for x in L6])],
           [('strip', ['1', '2', '3', '4']), ('length / cm', ['%.1f' % x for x in L6])], cw=1.2, hw=2.4)))

# N7 中：判斷 v–t 曲線
Q.append(mc(T, 2,
    r'下圖顯示一部汽車在水平直路上由靜止開始行駛的速度–時間線圖。在圖示期間，以下哪些敘述必定正確？\\(1) 作用於汽車的合力不斷減小。\\(2) 汽車的驅動力不斷減小。\\(3) 汽車的加速度不斷減小。',
    r'The graph shows the velocity–time graph of a car starting from rest on a straight level road. Which of the following statements must be correct during the period shown?\\(1) The net force acting on the car keeps decreasing.\\(2) The driving force of the car keeps decreasing.\\(3) The acceleration of the car keeps decreasing.',
    st('13'), [st('123'), st('3'), st('23')],
    r'斜率（加速度）不斷減小 (3) ✓，由 $F=ma$，合力亦不斷減小 (1) ✓。合力 $=$ 驅動力 $-$ 阻力；即使驅動力不變，阻力隨速率增加也會令合力減小，所以 (2) 不一定正確。選 (1)(2)(3) 是把合力與驅動力混為一談。',
    r'The slope (acceleration) keeps decreasing, (3) ✓; by $F=ma$ the net force also keeps decreasing, (1) ✓. Net force $=$ driving force $-$ resistance; even with a constant driving force, the resistance increases with speed, so (2) need not be true. Choosing (1), (2) and (3) confuses the net force with the driving force.',
    fig=graph(20, 2, 0, 24, 4, TS, VT, lines=[curve(lambda t: 22 * (1 - math.exp(-t / 6)), 0, 20)], kx=1, ky=1)))

# N8 中：無人機（推力小於重量，向下加速）
m, Fth = 1.5, 12.0
a = G - Fth / m
Q.append(mc(T, 2,
    r'一部 $1.5$ kg 的無人機在空中懸停，然後操作員把旋翼的向上推力減至 $12$ N，無人機開始豎直下降。空氣阻力可略去不計。推力減小後，無人機的加速度的大小是多少？%s' % GZ,
    r'A $1.5$ kg drone is hovering in the air. The operator then reduces the upward thrust of its rotors to $12$ N, and the drone starts to descend vertically. Air resistance is negligible. What is the magnitude of the acceleration of the drone after the thrust is reduced?%s' % GE,
    '%s %s' % (sf(a), A2), ['%s %s' % (sf(Fth / m), A2), '%s %s' % (sf(Fth / m + G), A2), '%s %s' % (sf((Fth - G) / m), A2)],
    r'$mg-F_{\text{推}}=ma\Rightarrow a=\dfrac{1.5\times9.81-12}{1.5}=%s$ %s（向下）。%s 漏了重量（只計推力）；%s 是把重量與推力相加；%s 是減去 $g$ 而不是 $mg$。' % (sf(a), A2, sf(Fth / m), sf(Fth / m + G), sf((Fth - G) / m)),
    r'$mg-F_{\text{thrust}}=ma\Rightarrow a=\dfrac{1.5\times9.81-12}{1.5}=%s$ %s (downwards). %s leaves out the weight (thrust only); %s adds the weight to the thrust; %s subtracts $g$ instead of $mg$.' % (sf(a), A2, sf(Fth / m), sf(Fth / m + G), sf((Fth - G) / m)),
    fig=drone(r'$12$ N', r'$W$')))

# N9 中：哪些線圖是過原點直線
Q.append(mc(T, 2,
    r'一名學生以恆定的合力拉動小車，並在小車上加砝碼以改變總質量 $m$，量度加速度 $a$。若牛頓第二定律成立，以下哪些線圖會是一條穿過原點的直線？\\(1) $a$ 對 $\dfrac{1}{m}$\\(2) $\dfrac{1}{a}$ 對 $m$\\(3) $a$ 對 $m$',
    r'A student pulls a trolley with a constant net force and adds masses to the trolley to change its total mass $m$, measuring the acceleration $a$. If Newton’s second law holds, which of the following graphs will be a straight line through the origin?\\(1) $a$ against $\dfrac{1}{m}$\\(2) $\dfrac{1}{a}$ against $m$\\(3) $a$ against $m$',
    st('12'), [st('1'), st('3'), st('123')],
    r'$a=\dfrac{F}{m}$，$F$ 不變：$a\propto\dfrac{1}{m}$ (1) ✓；同時 $\dfrac{1}{a}=\dfrac{m}{F}\propto m$ (2) ✓。$a$ 對 $m$ 是一條曲線（雙曲線），不是直線 (3) ✗。只選 (1) 的同學忽略了 (2) 是同一關係的另一種寫法。',
    r'$a=\dfrac{F}{m}$ with $F$ constant: $a\propto\dfrac{1}{m}$, (1) ✓; also $\dfrac{1}{a}=\dfrac{m}{F}\propto m$, (2) ✓. $a$ against $m$ is a curve (hyperbola), not a straight line, (3) ✗. Choosing (1) only misses that (2) is the same relation written another way.'))

# N10 中：巴士剎車
m, u, v, sd = 1.5e4, 18.0, 6.0, 40.0
a = (u ** 2 - v ** 2) / (2 * sd)
ok(a, 3.6)
Q.append(mc(T, 2,
    r'一部 $1.5\times10^{4}$ kg 的巴士在水平直路上剎車，在 40 m 內速率由 18 %s 均勻減至 $6.0$ %s。作用於巴士的合力的大小是多少？' % (MS, MS),
    r'A bus of mass $1.5\times10^{4}$ kg brakes on a straight level road. Its speed decreases uniformly from 18 %s to $6.0$ %s over 40 m. What is the magnitude of the net force on the bus?' % (MS, MS),
    N(m * a), [N(m * (u - v) / sd), N(m * (u ** 2 + v ** 2) / (2 * sd)), N(m * u ** 2 / (2 * sd))],
    r'$v^2=u^2+2as\Rightarrow a=\dfrac{6.0^2-18^2}{2\times40}=-3.6$ %s，$F=1.5\times10^{4}\times3.6=%s$ N。%s 是把 $\dfrac{u-v}{s}$ 當作加速度（用了距離代替時間）；%s 是把 $u^2$ 與 $v^2$ 相加；%s 是以為巴士停下（$v=0$）。' % (A2, nm(m * a), N(m * (u - v) / sd), N(m * (u ** 2 + v ** 2) / (2 * sd)), N(m * u ** 2 / (2 * sd))),
    r'$v^2=u^2+2as\Rightarrow a=\dfrac{6.0^2-18^2}{2\times40}=-3.6$ %s, $F=1.5\times10^{4}\times3.6=%s$ N. %s uses $\dfrac{u-v}{s}$ as the acceleration (distance instead of time); %s adds $u^2$ and $v^2$; %s assumes the bus stops ($v=0$).' % (A2, nm(m * a), N(m * (u - v) / sd), N(m * (u ** 2 + v ** 2) / (2 * sd)), N(m * u ** 2 / (2 * sd)))))

# N11 中：推動後放手，逆向求推力
m, a1, a2 = 8.0, 2.0, 1.5
f = m * a2
F = m * a1 + f
Q.append(mc(T, 2,
    r'一個 $8.0$ kg 的木箱原本靜止在粗糙水平地面上。一個恆定的水平推力使木箱以 $2.0$ %s 加速；其後推力移除，木箱以 $1.5$ %s 減速至停下。假設摩擦力恆定。推力是多少？' % (A2, A2),
    r'An $8.0$ kg crate is initially at rest on rough level ground. A constant horizontal push makes it accelerate at $2.0$ %s. The push is then removed and the crate decelerates at $1.5$ %s until it stops. Assume the friction is constant. What is the push?' % (A2, A2),
    N(F, 2), [N(m * a1, 2), N(m * (a1 - a2), 2), N(f, 2)],
    r'放手後只有摩擦力：$f=8.0\times1.5=12$ N。推動時：$F-f=ma_1\Rightarrow F=8.0\times2.0+12=%s$ N。%s 是漏了摩擦力；%s 是把兩個加速度相減；%s 只是摩擦力。' % (sf(F, 2), N(m * a1, 2), N(m * (a1 - a2), 2), N(f, 2)),
    r'After the push is removed, only friction acts: $f=8.0\times1.5=12$ N. While pushing: $F-f=ma_1\Rightarrow F=8.0\times2.0+12=%s$ N. %s leaves out the friction; %s subtracts the two accelerations; %s is just the friction.' % (sf(F, 2), N(m * a1, 2), N(m * (a1 - a2), 2), N(f, 2))))

# N12 中：機械人載貨後加速度
a1, a2, dm = 1.2, 0.80, 3.0
mr = a2 * dm / (a1 - a2)
ok(mr, 6.0)
Q.append(mc(T, 2,
    r'一部送貨機械人在水平地面上以恆定的合力加速時，加速度為 $1.2$ %s。它載上 $3.0$ kg 的貨物後，以相同的合力加速，加速度變為 $0.80$ %s。機械人（不連貨物）的質量是多少？' % (A2, A2),
    r'A delivery robot accelerating on level ground under a constant net force has an acceleration of $1.2$ %s. After it picks up a $3.0$ kg parcel, the same net force gives it an acceleration of $0.80$ %s. What is the mass of the robot (without the parcel)?' % (A2, A2),
    '%s kg' % sf(mr, 2), ['%s kg' % sf(dm * a2 / a1, 2), '%s kg' % sf(dm * a1 / a2, 2), '%s kg' % sf(mr + dm, 2)],
    r'$F=1.2m=0.80(m+3.0)\Rightarrow0.40m=2.4\Rightarrow m=%s$ kg。%s kg 和 %s kg 是把貨物質量直接乘以加速度之比；%s kg 是載貨後的總質量。' % (sf(mr, 2), sf(dm * a2 / a1, 2), sf(dm * a1 / a2, 2), sf(mr + dm, 2)),
    r'$F=1.2m=0.80(m+3.0)\Rightarrow0.40m=2.4\Rightarrow m=%s$ kg. %s kg and %s kg simply multiply the parcel’s mass by a ratio of the accelerations; %s kg is the total mass with the parcel.' % (sf(mr, 2), sf(dm * a2 / a1, 2), sf(dm * a1 / a2, 2), sf(mr + dm, 2))))

# N13 中：釣魚絲最大加速度
m, Tm = 2.5, 35.0
a = Tm / m - G
Q.append(mc(T, 2,
    r'一條釣魚絲最多能承受 35 N 的張力。用它把一條 $2.5$ kg 的魚豎直向上拉出水面後，魚在空中向上加速。釣魚絲不斷的話，魚的向上加速度最大是多少？%s' % GZ,
    r'A fishing line can withstand a maximum tension of 35 N. It is used to lift a $2.5$ kg fish vertically out of the water, and the fish accelerates upwards in the air. What is the maximum upward acceleration of the fish if the line is not to break?%s' % GE,
    '%s %s' % (sf(a), A2), ['%s %s' % (sf(Tm / m), A2), '%s %s' % (sf(Tm / m + G), A2), '%s %s' % (sf(a / m), A2)],
    r'$T-mg=ma\Rightarrow a=\dfrac{35-2.5\times9.81}{2.5}=%s$ %s。%s 漏了重量；%s 是把重量當作向上；%s 是再多除了一次質量。' % (sf(a), A2, sf(Tm / m), sf(Tm / m + G), sf(a / m)),
    r'$T-mg=ma\Rightarrow a=\dfrac{35-2.5\times9.81}{2.5}=%s$ %s. %s leaves out the weight; %s treats the weight as upward; %s divides by the mass a second time.' % (sf(a), A2, sf(Tm / m), sf(Tm / m + G), sf(a / m))))

# N14 難：兩次推動求摩擦力
f = 10.0
ok((30 - f), 2 * (20 - f))
Q.append(mc(T, 3,
    r'一個木箱原本靜止在粗糙水平地面上，所受的摩擦力恆定。以 30 N 的水平力推它時，木箱需時 $t$ 達到某一速率 $v$；改用 20 N 的水平力推它時，需時 $2t$ 才達到同一速率 $v$。木箱所受的摩擦力是多少？',
    r'A crate is initially at rest on rough level ground and the friction on it is constant. When pushed by a horizontal force of 30 N, the crate takes time $t$ to reach a certain speed $v$. When pushed by a horizontal force of 20 N, it takes $2t$ to reach the same speed $v$. What is the friction on the crate?',
    '10 N', ['0', '20 N', '40 N'],
    r'達到同一速率，所需時間與加速度成反比：$a_{30}=2a_{20}$。$\dfrac{30-f}{m}=2\times\dfrac{20-f}{m}\Rightarrow30-f=40-2f\Rightarrow f=10$ N。0 是以為時間只與推力成反比（忽略摩擦力）；20 N 是以為較小的推力就是摩擦力；40 N 是把 2 乘錯在 $(30-f)$ 一方。',
    r'To reach the same speed, the time taken is inversely proportional to the acceleration: $a_{30}=2a_{20}$. $\dfrac{30-f}{m}=2\times\dfrac{20-f}{m}\Rightarrow30-f=40-2f\Rightarrow f=10$ N. 0 assumes the time depends only on the push (ignoring friction); 20 N assumes the smaller push equals the friction; 40 N puts the factor 2 on the $(30-f)$ side.'))

# N15 難：氣墊導軌兩段運動逆向求力
m, t1, tt, stot = 0.50, 2.0, 5.0, 1.6
a = stot / (0.5 * t1 ** 2 + t1 * (tt - t1))
ok(a, 0.2)
aw1 = stot / (0.5 * tt ** 2)
aw2 = stot / (0.5 * t1 ** 2)
aw3 = stot / (t1 ** 2 + t1 * (tt - t1))
Q.append(mc(T, 3,
    r'一架 $0.50$ kg 的滑車原本靜止在水平氣墊導軌上（摩擦可略去不計）。一個恆定的水平力 $F$ 作用於滑車 $2.0$ s 後移除。由開始至 $t=5.0$ s，滑車共移動了 $1.6$ m。$F$ 是多少？',
    r'A $0.50$ kg glider is initially at rest on a horizontal air track (friction negligible). A constant horizontal force $F$ acts on it for $2.0$ s and is then removed. From the start to $t=5.0$ s, the glider travels a total of $1.6$ m. What is $F$?',
    N(m * a, 2), [N(m * aw1, 2), N(m * aw2, 2), N(m * aw3, 2)],
    r'首 2.0 s：$s_1=\tfrac12a(2.0)^2=2a$，末速 $2a$；之後 3.0 s 勻速：$s_2=2a\times3.0=6a$。$8a=1.6\Rightarrow a=0.20$ %s，$F=0.50\times0.20=%s$ N。%s 是以為力作用了整整 5.0 s；%s 是以為力移除後滑車停下；%s 是第一段漏了 $\tfrac12$。' % (A2, sf(m * a, 2), N(m * aw1, 2), N(m * aw2, 2), N(m * aw3, 2)),
    r'First 2.0 s: $s_1=\tfrac12a(2.0)^2=2a$, final speed $2a$; next 3.0 s at constant speed: $s_2=2a\times3.0=6a$. $8a=1.6\Rightarrow a=0.20$ %s, $F=0.50\times0.20=%s$ N. %s assumes the force acts for the whole 5.0 s; %s assumes the glider stops once the force is removed; %s misses the $\tfrac12$ in the first stage.' % (A2, sf(m * a, 2), N(m * aw1, 2), N(m * aw2, 2), N(m * aw3, 2))))

# N16 難：v–t 圖，由滑行段求阻力，再求驅動力
m = 1400
a1, a2 = 14 / 7, 14 / 28
Rr = m * a2
Fd = m * a1 + Rr
Q.append(mc(T, 3,
    r'一部 1400 kg 的汽車在水平直路上由靜止開始行駛，$t=7$ s 時司機關掉引擎，汽車滑行至停下。下圖是汽車的速度–時間線圖。假設阻力在整個過程中恆定。引擎在首 7 s 內的驅動力是多少？',
    r'A 1400 kg car starts from rest on a straight level road. At $t=7$ s the driver switches off the engine and the car coasts to a stop. The graph shows its velocity–time graph. Assume the resistive force is constant throughout. What is the driving force of the engine during the first 7 s?',
    N(Fd), [N(m * a1), N(m * a1 - Rr), N(Rr)],
    r'滑行段：$a=\dfrac{14}{28}=0.50$ %s，阻力 $=1400\times0.50=%s$ N。加速段：$a=\dfrac{14}{7}=2.0$ %s，$F-%s=1400\times2.0\Rightarrow F=%s$ N。%s 是漏了阻力；%s 是把阻力的方向弄錯；%s 只是阻力。' % (A2, sf(Rr), A2, sf(Rr), sf(Fd), N(m * a1), N(m * a1 - Rr), N(Rr)),
    r'Coasting stage: $a=\dfrac{14}{28}=0.50$ %s, resistance $=1400\times0.50=%s$ N. Accelerating stage: $a=\dfrac{14}{7}=2.0$ %s, $F-%s=1400\times2.0\Rightarrow F=%s$ N. %s leaves out the resistance; %s takes the resistance in the wrong direction; %s is just the resistance.' % (A2, sf(Rr), A2, sf(Rr), sf(Fd), N(m * a1), N(m * a1 - Rr), N(Rr)),
    fig=graph(36, 2, 0, 16, 2, TS, VT, lines=[[(0, 0), (7, 14), (35, 0)]], kx=2, ky=1, c=0.4)))

# =====================================================================
#                       牛頓第二定律  SQ（10）
# =====================================================================
# SQ1 易：無人機
m, Fth = 1.2, 14.0
W = m * G
a = (Fth - W) / m
Q.append(sq(T, 1,
    r'一部 $1.2$ kg 的無人機由地面豎直起飛。起飛時旋翼產生 14 N 的向上推力，空氣阻力可略去不計，如圖所示。%s' % GZ,
    r'A $1.2$ kg drone takes off vertically from the ground. At take-off its rotors produce an upward thrust of 14 N, and air resistance is negligible, as shown.%s' % GE,
    [P(1, 1, r'求無人機的重量 $W$。', r'Find the weight $W$ of the drone.',
       r'$W=1.2\times9.81=%s$ N \quad 1A' % sf(W), r'$W=1.2\times9.81=%s$ N \quad 1A' % sf(W), '1A'),
     P(2, 2, r'求無人機起飛時的加速度。', r'Find the acceleration of the drone at take-off.',
       r'$a=\dfrac{14-%s}{1.2}$ \quad 1M\\$=%s$ %s（向上） \quad 1A' % (sf(W), sf(a), A2), r'$a=\dfrac{14-%s}{1.2}$ \quad 1M\\$=%s$ %s (upwards) \quad 1A' % (sf(W), sf(a), A2), '1M+1A'),
     P(2, 2, r'其後無人機以恆定速率豎直上升。此時推力是多少？解釋你的答案。', r'Later the drone rises vertically at a constant speed. What is the thrust now? Explain your answer.',
       r'恆速 $\Rightarrow$ 加速度為零，合力為零 \quad 1\\推力 $=W=%s$ N \quad 1A' % sf(W), r'Constant velocity $\Rightarrow$ zero acceleration, so the net force is zero \quad 1\\Thrust $=W=%s$ N \quad 1A' % sf(W), '1+1A')],
    fig=drone(r'14 N', r'$W$')))

# SQ2 易：紙帶，補償摩擦
L2 = [2.0, 3.2, 4.4, 5.6]
m = 0.75
a = 0.12 / 0.10
Q.append(sq(T, 1,
    r'一名學生用 50 Hz 的打點計時器研究一架 $0.75$ kg 小車的運動。小車在已補償摩擦的跑道上受一個恆定的合力拉動。她把紙帶由起點起每 5 個點間隔剪成一段（每段代表 $0.10$ s），各段的長度如下表。',
    r'A student uses a 50 Hz ticker-tape timer to study the motion of a $0.75$ kg trolley. The trolley is pulled by a constant net force on a friction-compensated runway. She cuts the tape into strips of 5 dot-intervals each (each strip represents $0.10$ s). The lengths of consecutive strips are shown in the table.',
    [P(1, 2, r'描述如何補償跑道的摩擦。', r'Describe how the friction of the runway can be compensated.',
       r'把跑道的一端墊高，直至輕推小車後，小車沿跑道以恆速向下移動（紙帶上的點間距相等）。 \quad 1', r'Raise one end of the runway until the trolley, after a gentle push, moves down the runway at constant speed (evenly spaced dots on the tape). \quad 1', '1'),
     P(2, 3, r'求小車的加速度。', r'Find the acceleration of the trolley.',
       r'平均速度由 $\dfrac{0.020}{0.10}=0.20$ %s 增至 $\dfrac{0.032}{0.10}=0.32$ %s，相隔 $0.10$ s \quad 1M\\$a=\dfrac{0.32-0.20}{0.10}=%s$ %s \quad 1A' % (MS, MS, sf(a, 2), A2),
       r'Average velocity increases from $\dfrac{0.020}{0.10}=0.20$ %s to $\dfrac{0.032}{0.10}=0.32$ %s in $0.10$ s \quad 1M\\$a=\dfrac{0.32-0.20}{0.10}=%s$ %s \quad 1A' % (MS, MS, sf(a, 2), A2), '1M+1A'),
     P(1, 1, r'求作用於小車的合力。', r'Find the net force acting on the trolley.',
       r'$F=0.75\times%s=%s$ N \quad 1A' % (sf(a, 2), sf(m * a, 2)), r'$F=0.75\times%s=%s$ N \quad 1A' % (sf(a, 2), sf(m * a, 2)), '1A')],
    **tfig([('紙帶段', ['1', '2', '3', '4']), ('長度 / cm', ['%.1f' % x for x in L2])],
           [('strip', ['1', '2', '3', '4']), ('length / cm', ['%.1f' % x for x in L2])], cw=1.2, hw=2.4)))

# SQ3 易：雪橇
m, Tn, f, t = 120, 240, 60, 6.0
a = (Tn - f) / m
Q.append(sq(T, 1,
    r'一部雪地電單車以一條水平的繩拉動一架 120 kg 的雪橇（連貨物），雪橇由靜止開始在水平雪地上沿直線加速。繩的張力為 240 N，雪地對雪橇的摩擦力為 60 N，如圖所示。',
    r'A snowmobile pulls a 120 kg sledge (with its load) with a horizontal rope. The sledge starts from rest and accelerates in a straight line on level snow. The tension in the rope is 240 N and the friction from the snow on the sledge is 60 N, as shown.',
    [P(1, 1, r'求作用於雪橇的合力。', r'Find the net force acting on the sledge.', r'$240-60=180$ N \quad 1A', r'$240-60=180$ N \quad 1A', '1A'),
     P(2, 2, r'求雪橇的加速度。', r'Find the acceleration of the sledge.', r'$a=\dfrac{180}{120}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a, 2), A2), r'$a=\dfrac{180}{120}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a, 2), A2), '1M+1A'),
     P(2, 2, r'求雪橇在 $6.0$ s 後的速率。', r'Find the speed of the sledge after $6.0$ s.', r'$v=u+at=0+%s\times6.0$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a, 2), sf(a * t, 2), MS), r'$v=u+at=0+%s\times6.0$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a, 2), sf(a * t, 2), MS), '1M+1A')],
    fig_zh=fbox('雪橇', left='60 N', right='240 N'), fig_en=fbox('sledge', left='60 N', right='240 N')))

# SQ4 中：a 對 1/m
ms = [0.50, 0.75, 1.00, 1.25, 1.50]
F4 = 0.60
as4 = [F4 / x for x in ms]
Q.append(sq(T, 2,
    r'一名學生用一個恆定的合力拉動小車，並在小車上加砝碼以改變小車（連砝碼）的總質量 $m$，量得加速度 $a$ 如下表。',
    r'A student pulls a trolley with a constant net force and adds masses to change the total mass $m$ of the trolley (with masses). The measured accelerations $a$ are shown in the table.',
    [P(2, 3, r'計算每組數據的 $\dfrac{1}{m}$，並以此說明 $a$ 與 $\dfrac{1}{m}$ 成正比。', r'Calculate $\dfrac{1}{m}$ for each set of data, and use it to show that $a$ is directly proportional to $\dfrac{1}{m}$.',
       r'$\dfrac{1}{m}$ / kg$^{-1}$：2.00、1.33、1.00、0.80、0.67 \quad 1\\每組 $a\div\dfrac{1}{m}$（即 $ma$）都等於 0.60，比值不變，所以 $a\propto\dfrac{1}{m}$ \quad 1',
       r'$\dfrac{1}{m}$ / kg$^{-1}$: 2.00, 1.33, 1.00, 0.80, 0.67 \quad 1\\For every set $a\div\dfrac{1}{m}$ (i.e. $ma$) equals 0.60, a constant ratio, so $a\propto\dfrac{1}{m}$ \quad 1', '1+1'),
     P(1, 1, r'求拉動小車的合力。', r'Find the net force pulling the trolley.', r'$F=ma=0.50\times1.20=0.60$ N \quad 1A', r'$F=ma=0.50\times1.20=0.60$ N \quad 1A', '1A'),
     P(1, 2, r'解釋為何用 $a$ 對 $\dfrac{1}{m}$ 作圖，比用 $a$ 對 $m$ 作圖更容易得出結論。', r'Explain why plotting $a$ against $\dfrac{1}{m}$ makes it easier to draw a conclusion than plotting $a$ against $m$.',
       r'$a$ 對 $\dfrac{1}{m}$ 會得出一條穿過原點的直線，可直接顯示正比關係；$a$ 對 $m$ 只得出一條曲線，難以判斷關係。 \quad 1', r'$a$ against $\dfrac{1}{m}$ gives a straight line through the origin, which shows direct proportionality directly; $a$ against $m$ gives a curve, from which the relation is hard to judge. \quad 1', '1'),
     P(1, 1, r'預測總質量為 $2.00$ kg 時小車的加速度。', r'Predict the acceleration when the total mass is $2.00$ kg.', r'$a=\dfrac{0.60}{2.00}=0.30$ %s \quad 1A' % A2, r'$a=\dfrac{0.60}{2.00}=0.30$ %s \quad 1A' % A2, '1A')],
    **tfig([('$m$ / kg', ['%.2f' % x for x in ms]), (A2.join(['$a$ / ', '']), ['%.2f' % x for x in as4])],
           [('$m$ / kg', ['%.2f' % x for x in ms]), (A2.join(['$a$ / ', '']), ['%.2f' % x for x in as4])], cw=1.2, hw=2.2)))

# SQ5 中：巴士三段
m, Rb = 1.2e4, 3000
a1, a3 = 12 / 8, 12 / 6
F1 = m * a1 + Rb
Fb = m * a3 - Rb
Q.append(sq(T, 2,
    r'一部 $1.2\times10^{4}$ kg 的巴士由一個車站開往下一個車站，下圖是它的速度–時間線圖。巴士所受的阻力（不包括剎車力）恆為 3000 N。在 $t=28$ s 時司機關掉引擎並開始剎車。',
    r'A bus of mass $1.2\times10^{4}$ kg travels from one stop to the next. Its velocity–time graph is shown below. The resistive force on the bus (not including the braking force) is constant at 3000 N. At $t=28$ s the driver switches off the engine and starts to brake.',
    [P(2, 2, r'求巴士在首 8 s 內的驅動力。', r'Find the driving force of the bus during the first 8 s.',
       r'$a=\dfrac{12}{8}=1.5$ %s \quad 1M\\$F-3000=1.2\times10^{4}\times1.5\Rightarrow F=%s$ N \quad 1A' % (A2, nm(F1)), r'$a=\dfrac{12}{8}=1.5$ %s \quad 1M\\$F-3000=1.2\times10^{4}\times1.5\Rightarrow F=%s$ N \quad 1A' % (A2, nm(F1)), '1M+1A'),
     P(2, 2, r'巴士在 $t=8$ s 至 $t=28$ s 期間的驅動力是多少？解釋你的答案。', r'What is the driving force of the bus from $t=8$ s to $t=28$ s? Explain your answer.',
       r'巴士以恆速行駛，加速度為零，合力為零 \quad 1\\驅動力 $=$ 阻力 $=3000$ N \quad 1A', r'The bus moves at constant velocity, so its acceleration and the net force are zero \quad 1\\Driving force $=$ resistance $=3000$ N \quad 1A', '1+1A'),
     P(2, 2, r'求最後一段的剎車力。', r'Find the braking force in the last stage.',
       r'$a=\dfrac{12}{6}=2.0$ %s，向後的總力 $=1.2\times10^{4}\times2.0=2.4\times10^{4}$ N \quad 1M\\剎車力 $=2.4\times10^{4}-3000=%s$ N \quad 1A' % (A2, nm(Fb)), r'$a=\dfrac{12}{6}=2.0$ %s, total backward force $=1.2\times10^{4}\times2.0=2.4\times10^{4}$ N \quad 1M\\Braking force $=2.4\times10^{4}-3000=%s$ N \quad 1A' % (A2, nm(Fb)), '1M+1A')],
    fig=graph(36, 2, 0, 14, 2, TS, VT, lines=[[(0, 0), (8, 12), (28, 12), (34, 0)]], kx=2, ky=1, c=0.4)))

# SQ6 中：船滑行表
ts6, vs6 = [0, 2.0, 4.0, 6.0], [6.0, 5.2, 4.4, 3.6]
m = 350
d6 = (vs6[0] - vs6[-1]) / 6.0
R6 = m * d6
F6 = m * 0.80 + R6
Q.append(sq(T, 2,
    r'一艘 350 kg 的小艇在平靜水面上沿直線行駛。$t=0$ 時引擎關掉，小艇滑行。下表列出小艇在不同時刻的速率。假設水的阻力在這速率範圍內恆定。',
    r'A 350 kg boat travels in a straight line on calm water. At $t=0$ its engine is switched off and it coasts. The table shows its speed at different times. Assume the water resistance is constant over this range of speeds.',
    [P(2, 2, r'求小艇的減速度。', r'Find the deceleration of the boat.',
       r'$a=\dfrac{3.6-6.0}{6.0}$ \quad 1M\\減速度 $=%s$ %s \quad 1A' % (sf(d6, 2), A2), r'$a=\dfrac{3.6-6.0}{6.0}$ \quad 1M\\Deceleration $=%s$ %s \quad 1A' % (sf(d6, 2), A2), '1M+1A'),
     P(1, 1, r'求水對小艇的阻力。', r'Find the water resistance on the boat.', r'$R=350\times%s=%s$ N \quad 1A' % (sf(d6, 2), sf(R6)), r'$R=350\times%s=%s$ N \quad 1A' % (sf(d6, 2), sf(R6)), '1A'),
     P(2, 2, r'在同一速率範圍內，引擎要提供多大的推力，才可使小艇以 $0.80$ %s 加速？' % A2, r'In the same range of speeds, what thrust must the engine provide to give the boat an acceleration of $0.80$ %s?' % A2,
       r'$F-%s=350\times0.80$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(R6), sf(F6)), r'$F-%s=350\times0.80$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(R6), sf(F6)), '1M+1A')],
    **tfig([('$t$ / s', ['%.1f' % x for x in ts6]), (MS.join(['$v$ / ', '']), ['%.1f' % x for x in vs6])],
           [('$t$ / s', ['%.1f' % x for x in ts6]), (MS.join(['$v$ / ', '']), ['%.1f' % x for x in vs6])], cw=1.2, hw=2.2)))

# SQ7 中：飛機着陸
m, u, sd, Frev = 6.0e4, 70.0, 700.0, 1.5e5
a = u ** 2 / (2 * sd)
Ftot = m * a
Fw = Ftot - Frev
a2 = (Frev + Fw / 2) / m
s2 = u ** 2 / (2 * a2)
Q.append(sq(T, 2,
    r'一架 $6.0\times10^{4}$ kg 的飛機以 70 %s 着陸，然後在水平跑道上均勻地減速，滑行 700 m 後停下。減速期間，引擎提供 $1.5\times10^{5}$ N 的反推力，其餘的減速力來自輪子的剎車（其他阻力可略去不計）。' % MS,
    r'An aircraft of mass $6.0\times10^{4}$ kg lands at 70 %s and then decelerates uniformly on a level runway, stopping after 700 m. During the deceleration, the engines provide a reverse thrust of $1.5\times10^{5}$ N and the rest of the retarding force comes from the wheel brakes (other resistances negligible).' % MS,
    [P(2, 2, r'求飛機的減速度。', r'Find the deceleration of the aircraft.',
       r'$0=70^2-2a(700)$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), r'$0=70^2-2a(700)$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a, 2), A2), '1M+1A'),
     P(2, 2, r'求輪子剎車所提供的力。', r'Find the force provided by the wheel brakes.',
       r'總減速力 $=6.0\times10^{4}\times%s=%s$ N \quad 1M\\剎車力 $=%s-1.5\times10^{5}=%s$ N \quad 1A' % (sf(a, 2), nm(Ftot, 2), nm(Ftot, 2), nm(Fw, 2)),
       r'Total retarding force $=6.0\times10^{4}\times%s=%s$ N \quad 1M\\Braking force $=%s-1.5\times10^{5}=%s$ N \quad 1A' % (sf(a, 2), nm(Ftot, 2), nm(Ftot, 2), nm(Fw, 2)), '1M+1A'),
     P(2, 3, r'跑道濕滑時，輪子的剎車力只有原來的一半，而反推力不變。求飛機停下所需的滑行距離。', r'On a wet runway, the braking force from the wheels is only half of its original value, while the reverse thrust is unchanged. Find the distance needed for the aircraft to stop.',
       r'$a_{\text{濕}}=\dfrac{1.5\times10^{5}+%s}{6.0\times10^{4}}=%s$ %s \quad 1M\\$s=\dfrac{70^2}{2\times%s}=%s$ m \quad 1A' % (nm(Fw / 2, 2), sf(a2, 2), A2, sf(a2, 2), sf(s2)),
       r'$a_{\text{wet}}=\dfrac{1.5\times10^{5}+%s}{6.0\times10^{4}}=%s$ %s \quad 1M\\$s=\dfrac{70^2}{2\times%s}=%s$ m \quad 1A' % (nm(Fw / 2, 2), sf(a2, 2), A2, sf(a2, 2), sf(s2)), '1M+1A')]))

# SQ8 中：熱氣球拋沙包
M, dm = 500, 25
U = M * G
a8 = dm * G / (M - dm)
Q.append(sq(T, 2,
    r'一個總質量為 500 kg 的熱氣球（連乘客及沙包）正以恆定速率豎直下降。乘客把一個 25 kg 的沙包拋出熱氣球。假設拋出沙包後的一刻，空氣對熱氣球的總向上力不變。%s' % GZ,
    r'A hot-air balloon of total mass 500 kg (including passengers and sandbags) is descending vertically at a constant speed. A passenger throws a 25 kg sandbag out of the balloon. Assume that, just after the sandbag is thrown out, the total upward force from the air on the balloon is unchanged.%s' % GE,
    [P(1, 2, r'求空氣對熱氣球的總向上力。', r'Find the total upward force from the air on the balloon.',
       r'恆速 $\Rightarrow$ 合力為零，向上力 $=500\times9.81=%s$ N \quad 1A' % sf(U), r'Constant velocity $\Rightarrow$ zero net force, upward force $=500\times9.81=%s$ N \quad 1A' % sf(U), '1A'),
     P(2, 2, r'求拋出沙包後一刻熱氣球的加速度。', r'Find the acceleration of the balloon just after the sandbag is thrown out.',
       r'合力 $=%s-475\times9.81=%s$ N（向上） \quad 1M\\$a=\dfrac{%s}{475}=%s$ %s，向上 \quad 1A' % (sf(U), sf(dm * G), sf(dm * G), sf(a8), A2),
       r'Net force $=%s-475\times9.81=%s$ N (upwards) \quad 1M\\$a=\dfrac{%s}{475}=%s$ %s upwards \quad 1A' % (sf(U), sf(dm * G), sf(dm * G), sf(a8), A2), '1M+1A'),
     P(1, 2, r'描述熱氣球隨後的運動（假設向上力仍然不變）。', r'Describe the subsequent motion of the balloon (assume the upward force remains unchanged).',
       r'熱氣球仍向下移動，但速率逐漸減小，停下後開始向上加速。 \quad 1', r'The balloon still moves downwards but slows down; after stopping momentarily it starts to accelerate upwards. \quad 1', '1')]))

# SQ9 難：航空母艦彈射
m, vt, sd, Fe = 2.0e4, 70.0, 90.0, 1.2e5
a = vt ** 2 / (2 * sd)
Fc = m * a - Fe
tc = vt / a
Q.append(sq(T, 3,
    r'一架 $2.0\times10^{4}$ kg 的戰機在航空母艦的甲板上由靜止開始，經 90 m 的彈射跑道加速至 70 %s 起飛。期間引擎提供 $1.2\times10^{5}$ N 的推力，其餘的力由彈射器提供。假設加速度均勻，阻力可略去不計。' % MS,
    r'A fighter jet of mass $2.0\times10^{4}$ kg starts from rest on the deck of an aircraft carrier and is accelerated to 70 %s over a 90 m catapult track. During this time its engines provide a thrust of $1.2\times10^{5}$ N, and the rest of the force is provided by the catapult. Assume the acceleration is uniform and resistance is negligible.' % MS,
    [P(2, 2, r'求戰機的加速度。', r'Find the acceleration of the jet.',
       r'$70^2=0+2a(90)$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), A2), r'$70^2=0+2a(90)$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), A2), '1M+1A'),
     P(2, 2, r'求彈射器施於戰機的力。', r'Find the force exerted by the catapult on the jet.',
       r'總力 $=2.0\times10^{4}\times%s=%s$ N \quad 1M\\彈射力 $=%s$ N \quad 1A' % (sf(a), nm(m * a), nm(Fc)), r'Total force $=2.0\times10^{4}\times%s=%s$ N \quad 1M\\Catapult force $=%s$ N \quad 1A' % (sf(a), nm(m * a), nm(Fc)), '1M+1A'),
     P(1, 1, r'求彈射所需的時間。', r'Find the time taken for the launch.', r'$t=\dfrac{70}{%s}=%s$ s \quad 1A' % (sf(a), sf(tc)), r'$t=\dfrac{70}{%s}=%s$ s \quad 1A' % (sf(a), sf(tc)), '1A'),
     P(1, 2, r'飛行員在彈射時感到被「壓」向椅背。用牛頓運動定律解釋。', r'During the launch the pilot feels “pressed” into the back of the seat. Explain using Newton’s laws of motion.',
       r'飛行員要以同一加速度向前加速，必須有向前的合力；這個力由椅背向前推他提供（他由於慣性傾向保持原來的運動狀態），所以他感到椅背壓着自己。 \quad 1', r'To accelerate forwards with the jet, the pilot needs a forward net force; this is provided by the seat back pushing him forwards (by inertia he tends to keep his original state of motion), so he feels pressed into the seat. \quad 1', '1')]))

# SQ10 難：雪橇 v–t 圖，聯立求質量及摩擦力
Fp = 150.0
a1, a2 = 3.0 / 2.0, 3.0 / 10.0
mS = Fp / (a1 + a2)
fS = mS * a2
dS = 0.5 * 3.0 * 12.0
Q.append(sq(T, 3,
    r'一名小孩坐在雪橇上。父親以 150 N 的水平力推雪橇 $2.0$ s 後放手，雪橇在水平雪地上滑行至停下。下圖是雪橇的速度–時間線圖。假設雪地對雪橇的摩擦力恆定。',
    r'A child sits on a sledge. Her father pushes the sledge with a horizontal force of 150 N for $2.0$ s and then lets go. The sledge slides on level snow until it stops. The graph shows the velocity–time graph of the sledge. Assume the friction from the snow on the sledge is constant.',
    [P(2, 2, r'由線圖求雪橇在推動時及滑行時的加速度。', r'From the graph, find the accelerations of the sledge while being pushed and while sliding freely.',
       r'推動時：$a_1=\dfrac{3.0}{2.0}=1.5$ %s \quad 1A\\滑行時：$a_2=\dfrac{0-3.0}{10}=-0.30$ %s \quad 1A' % (A2, A2), r'Pushed: $a_1=\dfrac{3.0}{2.0}=1.5$ %s \quad 1A\\Sliding: $a_2=\dfrac{0-3.0}{10}=-0.30$ %s \quad 1A' % (A2, A2), '1A+1A'),
     P(3, 4, r'求小孩連雪橇的總質量及摩擦力。', r'Find the total mass of the child and sledge, and the friction.',
       r'滑行：$f=0.30m$ \quad 1M\\推動：$150-f=1.5m$ \quad 1M\\$150=1.8m\Rightarrow m=%s$ kg，$f=%s$ N \quad 1A' % (sf(mS), sf(fS)),
       r'Sliding: $f=0.30m$ \quad 1M\\Pushed: $150-f=1.5m$ \quad 1M\\$150=1.8m\Rightarrow m=%s$ kg, $f=%s$ N \quad 1A' % (sf(mS), sf(fS)), '1M+1M+1A'),
     P(1, 2, r'求雪橇由開始至停下共移動的距離。', r'Find the total distance travelled by the sledge from the start until it stops.',
       r'面積 $=\tfrac12\times12\times3.0=%s$ m \quad 1A' % sf(dS, 2), r'Area $=\tfrac12\times12\times3.0=%s$ m \quad 1A' % sf(dS, 2), '1A')],
    fig=graph(14, 1, 0, 4, 0.5, TS, VT, lines=[[(0, 0), (2, 3), (12, 0)]], kx=2, ky=2)))

# =====================================================================
#                       牛頓第二定律  S（6）
# =====================================================================
def S3(diff, marks, lines, zh, en, az, ae, **kw):
    Q.append(s(T, diff, marks, lines, zh, en, az, ae, **kw))


S3(1, 2, 2, r'一部 $0.80$ kg 的無人機在空中靜止懸停，空氣阻力可略去不計。求旋翼產生的向上推力。%s' % GZ,
   r'A $0.80$ kg drone hovers at rest in the air, with negligible air resistance. Find the upward thrust produced by its rotors.%s' % GE,
   r'懸停 $\Rightarrow a=0$，推力 $=$ 重量 \quad 1M\\$=0.80\times9.81=%s$ N \quad 1A' % sf(0.8 * G), r'Hovering $\Rightarrow a=0$, thrust $=$ weight \quad 1M\\$=0.80\times9.81=%s$ N \quad 1A' % sf(0.8 * G))
S3(1, 2, 2, r'一名 50 kg 的滑板手（連滑板）在水平地面上受 35 N 的合力。求他的加速度。', r'A 50 kg skateboarder (with board) on level ground is acted on by a net force of 35 N. Find his acceleration.',
   r'$a=\dfrac{35}{50}$ \quad 1M\\$=0.70$ %s \quad 1A' % A2, r'$a=\dfrac{35}{50}$ \quad 1M\\$=0.70$ %s \quad 1A' % A2)
S3(2, 2, 3, r'一列 $2.4\times10^{4}$ kg 的電車在 12 s 內速率由 15 %s 均勻減至 $9.0$ %s。求作用於電車的合力的大小。' % (MS, MS),
   r'A tram of mass $2.4\times10^{4}$ kg slows down uniformly from 15 %s to $9.0$ %s in 12 s. Find the magnitude of the net force on the tram.' % (MS, MS),
   r'$a=\dfrac{9.0-15}{12}=-0.50$ %s \quad 1M\\$F=2.4\times10^{4}\times0.50=1.2\times10^{4}$ N \quad 1A' % A2, r'$a=\dfrac{9.0-15}{12}=-0.50$ %s \quad 1M\\$F=2.4\times10^{4}\times0.50=1.2\times10^{4}$ N \quad 1A' % A2)
a4 = (0.064 / 0.20 - 0.040 / 0.20) / 0.20
S3(2, 3, 4, r'一架 $1.2$ kg 的小車拉着紙帶穿過 50 Hz 的打點計時器加速。紙帶上相連兩段各 10 個點間隔（每段 $0.20$ s）的長度分別為 $4.0$ cm 和 $6.4$ cm。求作用於小車的合力。',
   r'A $1.2$ kg trolley pulls a tape through a 50 Hz ticker-tape timer as it accelerates. Two consecutive sections of the tape, each of 10 dot-intervals ($0.20$ s), are $4.0$ cm and $6.4$ cm long. Find the net force on the trolley.',
   r'平均速度：$\dfrac{0.040}{0.20}=0.20$ %s，$\dfrac{0.064}{0.20}=0.32$ %s \quad 1M\\$a=\dfrac{0.32-0.20}{0.20}=%s$ %s \quad 1A\\$F=1.2\times%s=%s$ N \quad 1A' % (MS, MS, sf(a4, 2), A2, sf(a4, 2), sf(1.2 * a4, 2)),
   r'Average velocities: $\dfrac{0.040}{0.20}=0.20$ %s, $\dfrac{0.064}{0.20}=0.32$ %s \quad 1M\\$a=\dfrac{0.32-0.20}{0.20}=%s$ %s \quad 1A\\$F=1.2\times%s=%s$ N \quad 1A' % (MS, MS, sf(a4, 2), A2, sf(a4, 2), sf(1.2 * a4, 2)))
S3(2, 2, 3, r'一名 60 kg 的溜冰者原本靜止在光滑冰面上，她用手推場邊的牆 $0.50$ s，牆對她的平均水平力為 180 N。求她離開牆時的速率。',
   r'A 60 kg skater is initially at rest on smooth ice. She pushes against the rink wall for $0.50$ s, and the average horizontal force of the wall on her is 180 N. Find her speed as she leaves the wall.',
   r'$a=\dfrac{180}{60}=3.0$ %s \quad 1M\\$v=3.0\times0.50=1.5$ %s \quad 1A' % (A2, MS), r'$a=\dfrac{180}{60}=3.0$ %s \quad 1M\\$v=3.0\times0.50=1.5$ %s \quad 1A' % (A2, MS))
a6 = 0.12 / 0.40
v6 = a6 * 1.5
s6 = 0.5 * a6 * 1.5 ** 2 + v6 * 2.5
S3(3, 3, 4, r'一架 $0.40$ kg 的滑車原本靜止在水平氣墊導軌上（摩擦可略去不計）。一個 $0.12$ N 的水平力作用於滑車 $1.5$ s 後移除。求滑車在首 $4.0$ s 內移動的距離。',
   r'A $0.40$ kg glider is initially at rest on a horizontal air track (friction negligible). A horizontal force of $0.12$ N acts on it for $1.5$ s and is then removed. Find the distance travelled by the glider in the first $4.0$ s.',
   r'$a=\dfrac{0.12}{0.40}=0.30$ %s，$v=0.30\times1.5=%s$ %s \quad 1M\\$s_1=\tfrac12(0.30)(1.5)^2=%s$ m，$s_2=%s\times2.5=%s$ m \quad 1M\\總距離 $=%s$ m \quad 1A' % (A2, sf(v6, 2), MS, sf(0.5 * a6 * 2.25), sf(v6, 2), sf(v6 * 2.5), sf(s6)),
   r'$a=\dfrac{0.12}{0.40}=0.30$ %s, $v=0.30\times1.5=%s$ %s \quad 1M\\$s_1=\tfrac12(0.30)(1.5)^2=%s$ m, $s_2=%s\times2.5=%s$ m \quad 1M\\Total distance $=%s$ m \quad 1A' % (A2, sf(v6, 2), MS, sf(0.5 * a6 * 2.25), sf(v6, 2), sf(v6 * 2.5), sf(s6)))


# =====================================================================
#                       升降機與視重  MC（17）
# =====================================================================
T = 'lift'

# L1 易：手機加速度計 a–t 圖讀磅秤
m = 65
R = m * (G + 1.2)
Q.append(mc(T, 1,
    r'一名乘客用手機的加速度計程式記錄升降機的加速度 $a$（取向上為正），得出下圖。升降機由靜止開始移動。若乘客的質量為 65 kg，在 $t=0$ 至 $t=2$ s 期間，她腳下磅秤的讀數是多少？%s' % GZ,
    r'A passenger uses an accelerometer app on her phone to record the acceleration $a$ of a lift (upwards positive), giving the graph below. The lift starts from rest. If the passenger’s mass is 65 kg, what is the reading of the scale under her feet from $t=0$ to $t=2$ s?%s' % GE,
    N(R), [N(m * (G - 1.2)), N(m * G), N(m * 1.2)],
    r'$a=+1.2$ %s（向上）：$R=m(g+a)=65(9.81+1.2)=%s$ N。%s 是加速度方向弄錯；%s 只是重量；%s 只是 $ma$。' % (A2, sf(R), N(m * (G - 1.2)), N(m * G), N(m * 1.2)),
    r'$a=+1.2$ %s (upwards): $R=m(g+a)=65(9.81+1.2)=%s$ N. %s uses the wrong direction of $a$; %s is just the weight; %s is just $ma$.' % (A2, sf(R), N(m * (G - 1.2)), N(m * G), N(m * 1.2)),
    fig=graph(12, 1, -1.2, 1.6, 0.4, TS, AT, steps=[(0, 2, 1.2, ''), (2, 8, 0, ''), (8, 11, -0.8, ''), (11, 12, 0, '')], kx=2, ky=1, ytl=lambda v: '$%.1f$' % v)))

# L2 易：貨運升降機鋼纜張力
M, a = 800, 0.50
Tn = M * (G + a)
Q.append(mc(T, 1,
    r'一部 800 kg 的空載貨運升降機由靜止開始以 $0.50$ %s 向上加速。鋼纜的張力是多少？%s' % (A2, GZ),
    r'An empty goods lift of mass 800 kg starts from rest and accelerates upwards at $0.50$ %s. What is the tension in the cable?%s' % (A2, GE),
    N(Tn), [N(M * (G - a)), N(M * G), N(M * a)],
    r'$T-Mg=Ma\Rightarrow T=800(9.81+0.50)=%s$ N。%s 是加速度方向弄錯；%s 是以為張力等於重量；%s 只是 $Ma$。' % (sf(Tn), N(M * (G - a)), N(M * G), N(M * a)),
    r'$T-Mg=Ma\Rightarrow T=800(9.81+0.50)=%s$ N. %s uses the wrong direction of $a$; %s assumes the tension equals the weight; %s is just $Ma$.' % (sf(Tn), N(M * (G - a)), N(M * G), N(M * a))))

# L3 易：哪些情況 R < W
Q.append(mc(T, 1,
    r'一名乘客站在升降機的地板上。在以下哪些情況中，地板對她的正向反作用力小於她的重量？\\(1) 升降機由靜止開始向下移動\\(2) 升降機向上移動，快到達頂層時減速\\(3) 升降機以恆定速率向下移動',
    r'A passenger stands on the floor of a lift. In which of the following situations is the normal reaction from the floor on her less than her weight?\\(1) The lift starts to move downwards from rest.\\(2) The lift is moving upwards and slows down as it approaches the top floor.\\(3) The lift moves downwards at a constant speed.',
    st('12'), [st('1'), st('13'), st('123')],
    r'$R<mg$ 表示加速度向下。(1) 向下加速：加速度向下 ✓；(2) 向上減速：加速度向下 ✓；(3) 恆速：$a=0$，$R=mg$ ✗。只選 (1) 是以為「變輕」必定是向下移動；選 (3) 是以為向下移動便會變輕。',
    r'$R<mg$ means the acceleration is downwards. (1) speeding up downwards: acceleration downwards ✓; (2) slowing down while moving up: acceleration downwards ✓; (3) constant speed: $a=0$, $R=mg$ ✗. Choosing (1) only assumes “feeling lighter” requires moving down; choosing (3) assumes moving down alone makes one lighter.'))

# L4 易：彈簧秤逆向求質量
Rr, a = 23.4, 1.9
m4 = Rr / (G + a)
Q.append(mc(T, 1,
    r'一個物體掛在升降機天花板下的彈簧秤上。升降機以 $1.9$ %s 向上加速時，彈簧秤的讀數為 $23.4$ N。物體的質量是多少？%s' % (A2, GZ),
    r'An object hangs from a spring balance fixed to the ceiling of a lift. When the lift accelerates upwards at $1.9$ %s, the reading of the spring balance is $23.4$ N. What is the mass of the object?%s' % (A2, GE),
    '%s kg' % sf(m4), ['%s kg' % sf(Rr / G), '%s kg' % sf(Rr / (G - a)), '%s kg' % sf(Rr / a)],
    r'$T=m(g+a)\Rightarrow m=\dfrac{23.4}{9.81+1.9}=%s$ kg。%s kg 是以為讀數等於重量；%s kg 是加速度方向弄錯；%s kg 是把讀數當作合力。' % (sf(m4), sf(Rr / G), sf(Rr / (G - a)), sf(Rr / a)),
    r'$T=m(g+a)\Rightarrow m=\dfrac{23.4}{9.81+1.9}=%s$ kg. %s kg assumes the reading equals the weight; %s kg uses the wrong direction of $a$; %s kg treats the reading as the net force.' % (sf(m4), sf(Rr / G), sf(Rr / (G - a)), sf(Rr / a)),
    **figs(lift, 'hang')))

# L5 易：讀數大於質量 → 加速度方向
Q.append(mc(T, 1,
    r'一名 $60.0$ kg 的學生站在升降機內以 kg 為刻度的磅上。某時刻磅顯示 $63.0$ kg。以下哪項正確描述升降機在該時刻的情況？',
    r'A $60.0$ kg student stands on a scale calibrated in kg in a lift. At a certain instant the scale shows $63.0$ kg. Which of the following correctly describes the lift at that instant?',
    ('加速度向上；升降機可能向上或向下移動', 'acceleration upwards; the lift may be moving up or down'),
    [('加速度向上；升降機必定向上移動', 'acceleration upwards; the lift must be moving up'),
     ('加速度向下；升降機可能向上或向下移動', 'acceleration downwards; the lift may be moving up or down'),
     ('加速度向下；升降機必定向下移動', 'acceleration downwards; the lift must be moving down')],
    r'讀數大於質量 $\Rightarrow R>mg\Rightarrow$ 合力及加速度向上。加速度向上可以是「向上加速」，也可以是「向下減速」，所以不能斷定移動方向。選「必定向上移動」是把加速度方向與運動方向混淆。',
    r'Reading greater than the mass $\Rightarrow R>mg\Rightarrow$ the net force and acceleration are upwards. An upward acceleration may be “speeding up while moving up” or “slowing down while moving down”, so the direction of motion cannot be decided. “Must be moving up” confuses the direction of acceleration with the direction of motion.'))

# L6 中：a–t 圖求最高速率
Q.append(mc(T, 2,
    r'下圖顯示一部升降機的加速度 $a$ 隨時間 $t$ 的變化（取向上為正）。升降機在 $t=0$ 時靜止。升降機的最高速率是多少？',
    r'The graph shows how the acceleration $a$ of a lift varies with time $t$ (upwards positive). The lift is at rest at $t=0$. What is the maximum speed of the lift?',
    '2.5 %s' % MS, ['1.0 %s' % MS, '5.0 %s' % MS, '12 %s' % MS],
    r'$a$–$t$ 圖下的面積 $=$ 速度的改變。$t=0$ 至 $2.5$ s：$\Delta v=1.0\times2.5=2.5$ %s；之後 $a=0$，速率保持 $2.5$ %s，最後減速至零。1.0 %s 是把加速度的數值當作速率；5.0 %s 是把兩段面積的大小相加；12 %s 是把總時間乘以 1.0。' % (MS, MS, MS, MS, MS),
    r'Area under the $a$–$t$ graph $=$ change in velocity. From $t=0$ to $2.5$ s: $\Delta v=1.0\times2.5=2.5$ %s; then $a=0$ and the speed stays at $2.5$ %s before decreasing to zero. 1.0 %s takes the value of $a$ as the speed; 5.0 %s adds the magnitudes of both areas; 12 %s multiplies the total time by 1.0.' % (MS, MS, MS, MS, MS),
    fig=graph(13, 1, -1.5, 1.5, 0.5, TS, AT, steps=[(0, 2.5, 1.0, ''), (2.5, 9.5, 0, ''), (9.5, 12, -1.0, ''), (12, 13, 0, '')], kx=2, ky=1, ytl=lambda v: '$%.1f$' % v)))

# L7 中：a–t 圖，t = 11 s 的速度
v10 = 0.6 * 3
v11 = v10 - 0.6 * 1
Q.append(mc(T, 2,
    r'一部升降機在 $t=0$ 時靜止，其加速度 $a$ 隨時間 $t$ 的變化如下圖所示（取向上為正）。升降機在 $t=11$ s 時的速度是多少？',
    r'A lift is at rest at $t=0$. Its acceleration $a$ varies with time $t$ as shown below (upwards positive). What is the velocity of the lift at $t=11$ s?',
    ('%s %s，向上' % (sf(v11, 2), MS), '%s %s upwards' % (sf(v11, 2), MS)),
    [('%s %s，向上' % (sf(0.6, 2), MS), '%s %s upwards' % (sf(0.6, 2), MS)),
     ('%s %s，向上' % (sf(v10, 2), MS), '%s %s upwards' % (sf(v10, 2), MS)),
     ('%s %s，向下' % (sf(v11, 2), MS), '%s %s downwards' % (sf(v11, 2), MS))],
    r'$t=0$ 至 3 s：$v=0.60\times3=1.8$ %s（向上）；3–10 s 恆速；10–11 s：$v=1.8-0.60\times1=1.2$ %s，仍向上。0.60 %s 是只計 10–11 s 那一段；1.8 %s 是忘記減速；「向下」是以為加速度為負便向下移動。' % (MS, MS, MS, MS),
    r'$t=0$ to 3 s: $v=0.60\times3=1.8$ %s (upwards); 3–10 s constant velocity; 10–11 s: $v=1.8-0.60\times1=1.2$ %s, still upwards. 0.60 %s counts only the 10–11 s section; 1.8 %s forgets the deceleration; “downwards” assumes a negative acceleration means moving down.' % (MS, MS, MS, MS),
    fig=graph(14, 1, -0.8, 0.8, 0.2, TS, AT, steps=[(0, 3, 0.6, ''), (3, 10, 0, ''), (10, 13, -0.6, ''), (13, 14, 0, '')], kx=2, ky=1, ytl=lambda v: '$%.1f$' % v)))

# L8 中：kg 磅顯示多 10%
a8 = G * (66.0 - 60.0) / 60.0
Q.append(mc(T, 2,
    r'一名 $60.0$ kg 的乘客站在升降機內以 kg 為刻度的磅上（顯示的數值 $=\dfrac{\text{作用於磅的力}}{9.81}$）。某段時間內磅顯示 $66.0$ kg。升降機在這段時間內的加速度是多少？',
    r'A $60.0$ kg passenger stands on a scale calibrated in kg in a lift (value shown $=\dfrac{\text{force on the scale}}{9.81}$). For a period of time the scale shows $66.0$ kg. What is the acceleration of the lift during this period?',
    ('%s %s，向上' % (sf(a8), A2), '%s %s upwards' % (sf(a8), A2)),
    [('%s %s，向上' % ('6.00', A2), '%s %s upwards' % ('6.00', A2)),
     ('%s %s，向上' % ('0.100', A2), '%s %s upwards' % ('0.100', A2)),
     ('%s %s，向下' % (sf(a8), A2), '%s %s downwards' % (sf(a8), A2))],
    r'$R=66.0\times9.81$，$R-mg=ma\Rightarrow a=\dfrac{(66.0-60.0)\times9.81}{60.0}=%s$ %s，向上。6.00 是把讀數之差（kg）當作加速度；0.100 是只計算比例而沒有乘以 $g$；「向下」是方向弄錯。' % (sf(a8), A2),
    r'$R=66.0\times9.81$, $R-mg=ma\Rightarrow a=\dfrac{(66.0-60.0)\times9.81}{60.0}=%s$ %s upwards. 6.00 takes the difference in readings (kg) as the acceleration; 0.100 is only the fraction, not multiplied by $g$; “downwards” has the wrong direction.' % (sf(a8), A2)))

# L9 中：觀光塔升降機
m, v, d = 55, 8.0, 16.0
a = v ** 2 / (2 * d)
R = m * (G + a)
Q.append(mc(T, 2,
    r'一座觀光塔的高速升降機由靜止開始均勻地向上加速，上升 16 m 後速率達到 $8.0$ %s。一名 55 kg 的遊客站在升降機內的磅秤上。在加速期間，磅秤的讀數是多少？%s' % (MS, GZ),
    r'The high-speed lift of an observation tower accelerates uniformly upwards from rest and reaches $8.0$ %s after rising 16 m. A 55 kg visitor stands on a scale in the lift. What is the reading of the scale during the acceleration?%s' % (MS, GE),
    N(R), [N(m * G), N(m * (G - a)), N(m * a)],
    r'$v^2=2as\Rightarrow a=\dfrac{8.0^2}{2\times16}=2.0$ %s；$R=55(9.81+2.0)=%s$ N。%s 是以為讀數等於重量；%s 是加速度方向弄錯；%s 只是 $ma$。' % (A2, sf(R), N(m * G), N(m * (G - a)), N(m * a)),
    r'$v^2=2as\Rightarrow a=\dfrac{8.0^2}{2\times16}=2.0$ %s; $R=55(9.81+2.0)=%s$ N. %s assumes the reading equals the weight; %s uses the wrong direction of $a$; %s is just $ma$.' % (A2, sf(R), N(m * G), N(m * (G - a)), N(m * a))))

# L10 中：下降中減速停下
m, v, d = 20, 4.0, 2.0
a = v ** 2 / (2 * d)
R = m * (G + a)
Q.append(mc(T, 2,
    r'一部升降機以 $4.0$ %s 向下移動，然後均勻地減速，再下降 $2.0$ m 後停下。升降機地板上放着一個 20 kg 的箱子。減速期間，地板對箱子的正向反作用力是多少？%s' % (MS, GZ),
    r'A lift moving downwards at $4.0$ %s decelerates uniformly and stops after descending a further $2.0$ m. A 20 kg box rests on the floor of the lift. What is the normal reaction from the floor on the box during the deceleration?%s' % (MS, GE),
    N(R), [N(m * (G - a)), N(m * G), N(m * (G + v ** 2 / d))],
    r'$a=\dfrac{4.0^2}{2\times2.0}=4.0$ %s，向上（向下移動而減速）。$R=20(9.81+4.0)=%s$ N。%s 是以為加速度向下；%s 只是重量；%s 是在 $v^2=2as$ 中漏了 2。' % (A2, sf(R), N(m * (G - a)), N(m * G), N(m * (G + v ** 2 / d))),
    r'$a=\dfrac{4.0^2}{2\times2.0}=4.0$ %s upwards (moving down and slowing down). $R=20(9.81+4.0)=%s$ N. %s takes the acceleration as downwards; %s is just the weight; %s leaves out the 2 in $v^2=2as$.' % (A2, sf(R), N(m * (G - a)), N(m * G), N(m * (G + v ** 2 / d)))))

# L11 中：由鋼纜張力求加速度
M, Tn = 1000, 9000
a = Tn / M - G
Q.append(mc(T, 2,
    r'一部升降機連乘客的總質量為 1000 kg。某段時間內鋼纜的張力為 9000 N。升降機在這段時間內的加速度是多少？%s' % GZ,
    r'A lift with its passengers has a total mass of 1000 kg. For a period of time the tension in the cable is 9000 N. What is the acceleration of the lift during this period?%s' % GE,
    ('%s %s，向下' % (sf(-a, 2), A2), '%s %s downwards' % (sf(-a, 2), A2)),
    [('%s %s，向上' % (sf(-a, 2), A2), '%s %s upwards' % (sf(-a, 2), A2)),
     ('%s %s，向上' % (sf(Tn / M), A2), '%s %s upwards' % (sf(Tn / M), A2)),
     ('%s %s，向下' % (sf(Tn / M + G), A2), '%s %s downwards' % (sf(Tn / M + G), A2))],
    r'重量 $=1000\times9.81=9810$ N $>9000$ N，合力向下 810 N，$a=\dfrac{810}{1000}=%s$ %s，向下。「向上」是方向弄錯；%s 是 $\dfrac{T}{M}$，漏了重量；%s 是把重量與張力相加。' % (sf(-a, 2), A2, sf(Tn / M), sf(Tn / M + G)),
    r'Weight $=1000\times9.81=9810$ N $>9000$ N, so the net force is 810 N downwards and $a=\dfrac{810}{1000}=%s$ %s downwards. “Upwards” has the wrong direction; %s is $\dfrac{T}{M}$, leaving out the weight; %s adds the weight to the tension.' % (sf(-a, 2), A2, sf(Tn / M), sf(Tn / M + G))))

# L12 中：彈簧秤讀數由 25.0 N 變 28.5 N
R0, R1 = 25.0, 28.5
a12 = G * (R1 - R0) / R0
Q.append(mc(T, 2,
    r'升降機靜止時，掛在天花板下彈簧秤上的物體令彈簧秤讀數為 $25.0$ N。升降機開始移動後，讀數變為 $28.5$ N。升降機的加速度是多少？%s' % GZ,
    r'When a lift is at rest, an object hanging from a spring balance on the ceiling gives a reading of $25.0$ N. After the lift starts to move, the reading becomes $28.5$ N. What is the acceleration of the lift?%s' % GE,
    ('%s %s，向上' % (sf(a12), A2), '%s %s upwards' % (sf(a12), A2)),
    [('%s %s，向上' % (sf(R1 - R0), A2), '%s %s upwards' % (sf(R1 - R0), A2)),
     ('%s %s，向上' % (sf((R1 - R0) / R0), A2), '%s %s upwards' % (sf((R1 - R0) / R0), A2)),
     ('%s %s，向上' % (sf(R1 / (R0 / G)), A2), '%s %s upwards' % (sf(R1 / (R0 / G)), A2))],
    r'$m=\dfrac{25.0}{9.81}=%s$ kg；$a=\dfrac{28.5-25.0}{%s}=%s$ %s，向上。%s 是把讀數之差當作加速度；%s 是比例，沒有乘以 $g$；%s 是 $\dfrac{T}{m}$，漏了重量。' % (sf(R0 / G), sf(R0 / G), sf(a12), A2, sf(R1 - R0), sf((R1 - R0) / R0), sf(R1 / (R0 / G))),
    r'$m=\dfrac{25.0}{9.81}=%s$ kg; $a=\dfrac{28.5-25.0}{%s}=%s$ %s upwards. %s takes the difference in readings as the acceleration; %s is only the fraction, not multiplied by $g$; %s is $\dfrac{T}{m}$, leaving out the weight.' % (sf(R0 / G), sf(R0 / G), sf(a12), A2, sf(R1 - R0), sf((R1 - R0) / R0), sf(R1 / (R0 / G)))))

# L13 中：選 R–t 圖
pos = 'ABCD'.index(_LET[_li[0]])
cor = (-1, 0, 1)
wr = [(1, 0, -1), (-1, 0, -1), (-1, 0, 0)]
order = wr[:pos] + [cor] + wr[pos:]
labs = 'PQRS'
Q.append(mc(T, 2,
    r'一名乘客站在升降機內的磅秤上。升降機由頂層靜止開始向下加速，然後以恆速下降，最後減速並停在地下。$W$ 為乘客的重量。以下哪幅線圖最能顯示磅秤讀數 $R$ 隨時間 $t$ 的變化？',
    r'A passenger stands on a scale in a lift. The lift starts from rest at the top floor and accelerates downwards, then descends at constant speed, and finally slows down and stops at the ground floor. $W$ is the weight of the passenger. Which graph best shows how the scale reading $R$ varies with time $t$?',
    labs[pos], [l for l in labs if l != labs[pos]],
    r'向下加速：加速度向下，$R<W$；恆速：$R=W$；向下減速：加速度向上，$R>W$。所以是「低於 $W$、等於 $W$、高於 $W$」的線圖 %s。其他線圖分別把首尾兩段的方向倒轉、以為減速時仍「變輕」，或以為停下前讀數已回復 $W$。' % labs[pos],
    r'Speeding up downwards: acceleration downwards, $R<W$; constant speed: $R=W$; slowing down while moving down: acceleration upwards, $R>W$. So the answer is graph %s (“below $W$, equal to $W$, above $W$”). The other graphs reverse the first and last stages, assume the passenger still “feels lighter” while slowing down, or assume the reading returns to $W$ before stopping.' % labs[pos],
    fig=fourR('zh', order)))

# L14 中：兩個讀數求加速度
R1, R2 = 690.0, 600.0
mL = R2 / G
a14 = (R1 - R2) / mL
Q.append(mc(T, 2,
    r'一名乘客站在升降機內的磅秤上。升降機由靜止開始向上加速時，磅秤讀數為 690 N；其後升降機以恆速上升時，讀數為 600 N。升降機加速時的加速度是多少？%s' % GZ,
    r'A passenger stands on a scale in a lift. While the lift accelerates upwards from rest, the reading is 690 N; later, while the lift rises at constant speed, the reading is 600 N. What is the acceleration of the lift while it is accelerating?%s' % GE,
    '%s %s' % (sf(a14), A2), ['%s %s' % (sf(90 / 60), A2), '%s %s' % (sf(R1 / mL), A2), '%s %s' % (sf(90 / 600), A2)],
    r'恆速時 $R=mg\Rightarrow m=\dfrac{600}{9.81}=%s$ kg。加速時 $690-600=ma\Rightarrow a=\dfrac{90}{%s}=%s$ %s。%s 是用了 $m\approx60$ kg（即取 $g=10$）；%s 是 $\dfrac{R}{m}$，漏了重量；%s 是 $\dfrac{90}{600}$，把重量當作質量。' % (sf(mL), sf(mL), sf(a14), A2, sf(1.5), sf(R1 / mL), sf(0.15)),
    r'At constant speed $R=mg\Rightarrow m=\dfrac{600}{9.81}=%s$ kg. While accelerating, $690-600=ma\Rightarrow a=\dfrac{90}{%s}=%s$ %s. %s uses $m\approx60$ kg (i.e. $g=10$); %s is $\dfrac{R}{m}$, leaving out the weight; %s is $\dfrac{90}{600}$, using the weight as the mass.' % (sf(mL), sf(mL), sf(a14), A2, sf(1.5), sf(R1 / mL), sf(0.15))))

# L15 難：三段讀數求總距離
m = 50
Ra, Rb, Rc = m * (G + 2.0), m * G, m * (G - 1.5)
a1, t1, t2 = 2.0, 1.5, 5.0
vm = a1 * t1
a3 = 1.5
t3 = vm / a3
s1, s2, s3 = 0.5 * vm * t1, vm * t2, 0.5 * vm * t3
stot = s1 + s2 + s3
Q.append(mc(T, 3,
    r'一名 50 kg 的乘客站在升降機內的磅秤上。升降機由靜止開始向上移動，磅秤讀數如下：$t=0$ 至 $1.5$ s 為 $%.1f$ N；$t=1.5$ s 至 $6.5$ s 為 $%.1f$ N；之後為 $%.1f$ N，直至升降機停下。升降機共上升了多少？%s' % (Ra, Rb, Rc, GZ),
    r'A 50 kg passenger stands on a scale in a lift. The lift starts from rest and moves upwards. The scale readings are: $%.1f$ N from $t=0$ to $1.5$ s; $%.1f$ N from $t=1.5$ s to $6.5$ s; then $%.1f$ N until the lift stops. How far does the lift rise in total?%s' % (Ra, Rb, Rc, GE),
    '%s m' % sf(stot), ['%s m' % sf(s2), '%s m' % sf(vm * t1 + s2 + vm * t3), '%s m' % sf(s1 + s2)],
    r'$a_1=\dfrac{%.1f-%.1f}{50}=2.0$ %s，$v_{\max}=3.0$ %s；$a_3=\dfrac{%.1f-%.1f}{50}=-1.5$ %s，需時 $2.0$ s 停下。距離 $=\tfrac12(3.0)(1.5)+3.0(5.0)+\tfrac12(3.0)(2.0)=%s$ m。%s m 只計恆速段；%s m 是在加速段及減速段用了 $v_{\max}t$（漏了 $\tfrac12$）；%s m 是漏了減速段。' % (Ra, Rb, A2, MS, Rc, Rb, A2, sf(stot), sf(s2), sf(vm * t1 + s2 + vm * t3), sf(s1 + s2)),
    r'$a_1=\dfrac{%.1f-%.1f}{50}=2.0$ %s, $v_{\max}=3.0$ %s; $a_3=\dfrac{%.1f-%.1f}{50}=-1.5$ %s, taking $2.0$ s to stop. Distance $=\tfrac12(3.0)(1.5)+3.0(5.0)+\tfrac12(3.0)(2.0)=%s$ m. %s m counts only the constant-speed stage; %s m uses $v_{\max}t$ for the speeding-up and slowing-down stages (missing $\tfrac12$); %s m leaves out the slowing-down stage.' % (Ra, Rb, A2, MS, Rc, Rb, A2, sf(stot), sf(s2), sf(vm * t1 + s2 + vm * t3), sf(s1 + s2))))

# L16 難：由彈簧秤推算乘客讀數
m0, Rs, mp = 2.0, 12.0, 70
aL = G - Rs / m0
Rp = mp * (G - aL)
Q.append(mc(T, 3,
    r'升降機內，一個 $2.0$ kg 的物體掛在天花板下的彈簧秤上，而一名 70 kg 的乘客站在地板的磅秤上。某時刻彈簧秤的讀數為 $12.0$ N。同一時刻磅秤的讀數是多少？%s' % GZ,
    r'In a lift, a $2.0$ kg object hangs from a spring balance on the ceiling, and a 70 kg passenger stands on a scale on the floor. At a certain instant the reading of the spring balance is $12.0$ N. What is the reading of the scale at the same instant?%s' % GE,
    N(Rp), [N(840), N(mp * G), N(mp * (G + aL))],
    r'物體：$2.0\times9.81-12.0=2.0a\Rightarrow a=%s$ %s，向下。乘客的加速度相同：$R=70(9.81-%s)=%s$ N（亦即 $R$ 與重量之比同樣是 $\dfrac{12.0}{19.62}$）。840 N 是把 12.0 N 直接乘以 70；%s 只是重量；%s 是加速度方向弄錯。' % (sf(aL), A2, sf(aL), sf(Rp), N(mp * G), N(mp * (G + aL))),
    r'Object: $2.0\times9.81-12.0=2.0a\Rightarrow a=%s$ %s downwards. The passenger has the same acceleration: $R=70(9.81-%s)=%s$ N (the ratio of $R$ to the weight is again $\dfrac{12.0}{19.62}$). 840 N multiplies 12.0 N by 70 directly; %s is just the weight; %s uses the wrong direction of $a$.' % (sf(aL), A2, sf(aL), sf(Rp), N(mp * G), N(mp * (G + aL)))))

# L17 難：a–t 圖判斷
Q.append(mc(T, 3,
    r'一部升降機在 $t=0$ 時靜止，其加速度 $a$ 隨時間 $t$ 的變化如下圖所示（取向上為正）。一名乘客站在升降機內的磅秤上。以下哪些敘述正確？\\(1) 升降機在 $t=2$ s 至 $t=6$ s 期間的速率最高。\\(2) 在 $t=7$ s 時，升降機正在向下移動。\\(3) 在 $t=9$ s 時，磅秤的讀數等於乘客的重量。',
    r'A lift is at rest at $t=0$. Its acceleration $a$ varies with time $t$ as shown below (upwards positive). A passenger stands on a scale in the lift. Which of the following statements are correct?\\(1) The speed of the lift is greatest from $t=2$ s to $t=6$ s.\\(2) At $t=7$ s, the lift is moving downwards.\\(3) At $t=9$ s, the scale reading equals the weight of the passenger.',
    st('13'), [st('12'), st('3'), st('123')],
    r'0–2 s：$v$ 增至 $1.5\times2=3.0$ %s；2–6 s 保持 3.0 %s（最高）(1) ✓。6–8 s：$a$ 向下，升降機仍向上移動但減速，至 $t=8$ s 剛好停下 (2) ✗。8–10 s：靜止，$a=0$，$R=W$ (3) ✓。選 (2) 是以為加速度為負便向下移動。' % (MS, MS),
    r'0–2 s: $v$ increases to $1.5\times2=3.0$ %s; 2–6 s it stays at 3.0 %s (the greatest), (1) ✓. 6–8 s: $a$ is downwards; the lift is still moving up but slowing down, stopping exactly at $t=8$ s, (2) ✗. 8–10 s: at rest, $a=0$, $R=W$, (3) ✓. Choosing (2) assumes a negative acceleration means moving down.' % (MS, MS),
    fig=graph(10, 1, -2.0, 2.0, 0.5, TS, AT, steps=[(0, 2, 1.5, ''), (2, 6, 0, ''), (6, 8, -1.5, ''), (8, 10, 0, '')], kx=2, ky=1, ytl=lambda v: '$%.1f$' % v)))

# =====================================================================
#                       升降機與視重  SQ（10）
# =====================================================================
# LQ1 易：加速度計表
m = 58
Ra, Rc = m * (G + 0.80), m * (G - 0.60)
Q.append(sq(T, 1,
    r'一名 58 kg 的乘客站在升降機內的磅秤上，並用手機的加速度計程式記錄升降機的加速度 $a$（取向上為正）。升降機在 $t=0$ 時靜止，結果如下表。%s' % GZ,
    r'A 58 kg passenger stands on a scale in a lift and uses an accelerometer app on his phone to record the acceleration $a$ of the lift (upwards positive). The lift is at rest at $t=0$. The results are shown in the table.%s' % GE,
    [P(2, 2, r'求 $t=0$ 至 3 s 期間磅秤的讀數。', r'Find the scale reading from $t=0$ to 3 s.',
       r'$R-mg=ma$ \quad 1M\\$R=58(9.81+0.80)=%s$ N \quad 1A' % sf(Ra), r'$R-mg=ma$ \quad 1M\\$R=58(9.81+0.80)=%s$ N \quad 1A' % sf(Ra), '1M+1A'),
     P(1, 1, r'求 $t=11$ s 至 15 s 期間磅秤的讀數。', r'Find the scale reading from $t=11$ s to 15 s.',
       r'$R=58(9.81-0.60)=%s$ N \quad 1A' % sf(Rc), r'$R=58(9.81-0.60)=%s$ N \quad 1A' % sf(Rc), '1A'),
     P(2, 2, r'求升降機的最高速率。', r'Find the maximum speed of the lift.',
       r'$v=0+0.80\times3$ \quad 1M\\$=2.4$ %s \quad 1A' % MS, r'$v=0+0.80\times3$ \quad 1M\\$=2.4$ %s \quad 1A' % MS, '1M+1A')],
    **tfig([('時間 / s', ['0–3', '3–11', '11–15']), (A2.join(['$a$ / ', '']), ['$+0.80$', '0', '$-0.60$'])],
           [('time / s', ['0–3', '3–11', '11–15']), (A2.join(['$a$ / ', '']), ['$+0.80$', '0', '$-0.60$'])], cw=1.5, hw=2.2)))

# LQ2 易：彈簧秤 4.00 kg
m = 4.00
Q.append(sq(T, 1,
    r'一個 $4.00$ kg 的物體掛在升降機天花板下的彈簧秤上，如圖所示。%s' % GZ,
    r'A $4.00$ kg object hangs from a spring balance fixed to the ceiling of a lift, as shown.%s' % GE,
    [P(1, 1, r'升降機靜止時，彈簧秤的讀數是多少？', r'What is the reading of the spring balance when the lift is at rest?',
       r'$4.00\times9.81=%s$ N \quad 1A' % sf(m * G), r'$4.00\times9.81=%s$ N \quad 1A' % sf(m * G), '1A'),
     P(2, 2, r'升降機以 $1.2$ %s 向下加速時，彈簧秤的讀數是多少？' % A2, r'What is the reading when the lift accelerates downwards at $1.2$ %s?' % A2,
       r'$mg-T=ma$ \quad 1M\\$T=4.00(9.81-1.2)=%s$ N \quad 1A' % sf(m * (G - 1.2)), r'$mg-T=ma$ \quad 1M\\$T=4.00(9.81-1.2)=%s$ N \quad 1A' % sf(m * (G - 1.2)), '1M+1A'),
     P(1, 2, r'物體的重量並沒有改變。解釋為何 (b) 的讀數與 (a) 不同。', r'The weight of the object has not changed. Explain why the reading in (b) differs from that in (a).',
       r'物體與升降機一起向下加速，需要向下的合力，所以彈簧秤的拉力必須小於重量。 \quad 1', r'The object accelerates downwards with the lift, so it needs a downward net force; hence the pull of the spring balance must be less than the weight. \quad 1', '1')],
    **figs(lift, 'hang', inner='4.00 kg')))

# LQ3 易：kg 磅
m, a = 52, 1.5
R = m * (G + a)
Q.append(sq(T, 1,
    r'一名 52 kg 的女孩站在升降機內以 kg 為刻度的浴室磅上（顯示的數值 $=\dfrac{\text{作用於磅的力}}{9.81}$）。升降機由靜止開始以 $1.5$ %s 向上加速。%s' % (A2, GZ),
    r'A 52 kg girl stands on a bathroom scale calibrated in kg in a lift (value shown $=\dfrac{\text{force on the scale}}{9.81}$). The lift starts from rest and accelerates upwards at $1.5$ %s.%s' % (A2, GE),
    [P(2, 2, r'求磅對女孩的正向反作用力。', r'Find the normal reaction of the scale on the girl.',
       r'$R=m(g+a)=52(9.81+1.5)$ \quad 1M\\$=%s$ N \quad 1A' % sf(R), r'$R=m(g+a)=52(9.81+1.5)$ \quad 1M\\$=%s$ N \quad 1A' % sf(R), '1M+1A'),
     P(1, 1, r'磅顯示的數值是多少？', r'What value does the scale show?', r'$\dfrac{%s}{9.81}=%s$ kg \quad 1A' % (sf(R), sf(R / G)), r'$\dfrac{%s}{9.81}=%s$ kg \quad 1A' % (sf(R), sf(R / G)), '1A'),
     P(1, 1, r'寫出另一種升降機的運動，會令磅顯示相同的數值。', r'State another motion of the lift that would give the same reading.',
       r'升降機向下移動，並以 $1.5$ %s 減速。 \quad 1' % A2, r'The lift moves downwards and decelerates at $1.5$ %s. \quad 1' % A2, '1')],
    **figs(lift, 'person', arrows=[(r'$1.5$ %s' % A2, 'up')])))

# LQ4 中：向下為正的 v–t 圖
m = 75
a1, a3 = 4.0 / 2.5, 4.0 / 4.0
R1, R3 = m * (G - a1), m * (G + a3)
dist = 0.5 * 4 * 2.5 + 4 * 10 + 0.5 * 4 * 4
Q.append(sq(T, 2,
    r'一部升降機由頂層靜止開始向下移動，最後停在地下。下圖是它的速度–時間線圖（取向下為正）。一名 75 kg 的乘客站在升降機內的磅秤上。%s' % GZ,
    r'A lift starts from rest at the top floor, moves downwards and finally stops at the ground floor. Its velocity–time graph is shown below (downwards positive). A 75 kg passenger stands on a scale in the lift.%s' % GE,
    [P(2, 2, r'求 $t=0$ 至 $2.5$ s 期間磅秤的讀數。', r'Find the scale reading from $t=0$ to $2.5$ s.',
       r'$a=\dfrac{4.0}{2.5}=1.6$ %s（向下） \quad 1M\\$R=75(9.81-1.6)=%s$ N \quad 1A' % (A2, sf(R1)), r'$a=\dfrac{4.0}{2.5}=1.6$ %s (downwards) \quad 1M\\$R=75(9.81-1.6)=%s$ N \quad 1A' % (A2, sf(R1)), '1M+1A'),
     P(2, 2, r'求 $t=12.5$ s 至 $16.5$ s 期間磅秤的讀數。', r'Find the scale reading from $t=12.5$ s to $16.5$ s.',
       r'$a=\dfrac{4.0}{4.0}=1.0$ %s（向上） \quad 1M\\$R=75(9.81+1.0)=%s$ N \quad 1A' % (A2, sf(R3)), r'$a=\dfrac{4.0}{4.0}=1.0$ %s (upwards) \quad 1M\\$R=75(9.81+1.0)=%s$ N \quad 1A' % (A2, sf(R3)), '1M+1A'),
     P(2, 2, r'求升降機下降的總距離。', r'Find the total distance descended by the lift.',
       r'面積 $=\tfrac12(4.0)(2.5)+4.0(10)+\tfrac12(4.0)(4.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(dist, 2), r'Area $=\tfrac12(4.0)(2.5)+4.0(10)+\tfrac12(4.0)(4.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(dist, 2), '1M+1A')],
    fig=graph(18, 1, 0, 5, 0.5, TS, VT, lines=[[(0, 0), (2.5, 4), (12.5, 4), (16.5, 0)]], kx=2, ky=2)))

# LQ5 中：觀光塔
vm, a, H, m = 10.0, 1.25, 300.0, 60
t1 = vm / a
d1 = vm ** 2 / (2 * a)
R = m * (G + a)
ttot = 2 * t1 + (H - 2 * d1) / vm
Q.append(sq(T, 2,
    r'一座 300 m 高觀光塔的升降機由地面靜止開始向上移動，最後停在頂層。升降機的最高速率為 10 %s，加速及減速時的加速度大小都是 $1.25$ %s。一名 60 kg 的遊客站在升降機內的磅秤上。%s' % (MS, A2, GZ),
    r'The lift of a 300 m tall observation tower starts from rest at the ground and moves upwards, finally stopping at the top. Its maximum speed is 10 %s, and the magnitude of its acceleration when speeding up and slowing down is $1.25$ %s. A 60 kg visitor stands on a scale in the lift.%s' % (MS, A2, GE),
    [P(2, 2, r'求升降機由靜止加速至最高速率所需的時間及所上升的距離。', r'Find the time taken and the distance risen as the lift speeds up from rest to its maximum speed.',
       r'$t=\dfrac{10}{1.25}=%s$ s \quad 1A\\$s=\dfrac{10^2}{2\times1.25}=%s$ m \quad 1A' % (sf(t1, 2), sf(d1, 2)), r'$t=\dfrac{10}{1.25}=%s$ s \quad 1A\\$s=\dfrac{10^2}{2\times1.25}=%s$ m \quad 1A' % (sf(t1, 2), sf(d1, 2)), '1A+1A'),
     P(2, 2, r'求加速期間磅秤的讀數。', r'Find the scale reading while the lift is speeding up.',
       r'$R=60(9.81+1.25)$ \quad 1M\\$=%s$ N \quad 1A' % sf(R), r'$R=60(9.81+1.25)$ \quad 1M\\$=%s$ N \quad 1A' % sf(R), '1M+1A'),
     P(2, 3, r'求升降機由地面到達頂層所需的最短時間。', r'Find the minimum time for the lift to travel from the ground to the top.',
       r'加速及減速各需 %s s、各上升 %s m；恆速段 $=\dfrac{300-2(%s)}{10}=%s$ s \quad 1M\\總時間 $=%s$ s \quad 1A' % (sf(t1, 2), sf(d1, 2), sf(d1, 2), sf((H - 2 * d1) / vm, 2), sf(ttot, 2)),
       r'Speeding up and slowing down each take %s s and cover %s m; constant-speed stage $=\dfrac{300-2(%s)}{10}=%s$ s \quad 1M\\Total time $=%s$ s \quad 1A' % (sf(t1, 2), sf(d1, 2), sf(d1, 2), sf((H - 2 * d1) / vm, 2), sf(ttot, 2)), '1M+1A')]))

# LQ6 中：鋼纜張力表
M = 1200
T1, T2, T3 = 1.30e4, M * G, 1.06e4
a1, a3 = T1 / M - G, T3 / M - G
Q.append(sq(T, 2,
    r'一部升降機連乘客的總質量為 1200 kg。下表列出升降機在一次行程中三個階段的鋼纜張力。%s' % GZ,
    r'A lift with its passengers has a total mass of 1200 kg. The table shows the tension in the cable during three stages of a journey.%s' % GE,
    [P(2, 2, r'求階段 I 的加速度。', r'Find the acceleration in stage I.',
       r'$T-Mg=Ma\Rightarrow a=\dfrac{1.30\times10^{4}-1200\times9.81}{1200}$ \quad 1M\\$=%s$ %s，向上 \quad 1A' % (sf(a1), A2), r'$T-Mg=Ma\Rightarrow a=\dfrac{1.30\times10^{4}-1200\times9.81}{1200}$ \quad 1M\\$=%s$ %s upwards \quad 1A' % (sf(a1), A2), '1M+1A'),
     P(1, 1, r'求階段 III 的加速度。', r'Find the acceleration in stage III.',
       r'$a=\dfrac{1.06\times10^{4}-1200\times9.81}{1200}=%s$ %s，即 %s %s 向下 \quad 1A' % (sf(a3), A2, sf(-a3), A2), r'$a=\dfrac{1.06\times10^{4}-1200\times9.81}{1200}=%s$ %s, i.e. %s %s downwards \quad 1A' % (sf(a3), A2, sf(-a3), A2), '1A'),
     P(1, 2, r'在階段 II，升降機的加速度是多少？', r'What is the acceleration of the lift in stage II?',
       r'$Mg=1200\times9.81=%s$ N，即 $T=Mg$，合力為零，加速度為零。 \quad 1' % sci(T2), r'$Mg=1200\times9.81=%s$ N, i.e. $T=Mg$, so the net force and the acceleration are zero. \quad 1' % sci(T2), '1'),
     P(1, 2, r'一名同學說：「由這些張力數據，可以斷定升降機正在向上移動。」解釋這說法是否正確。', r'A classmate says, “From these tension data we can conclude that the lift is moving upwards.” Explain whether this is correct.',
       r'不正確。張力只決定加速度。向上的加速度可以是向上加速，也可以是向下減速，所以單憑張力不能斷定升降機的移動方向。 \quad 1',
       r'Not correct. The tension determines only the acceleration. An upward acceleration could mean speeding up while moving up or slowing down while moving down, so the direction of motion cannot be decided from the tension alone. \quad 1', '1')],
    **tfig([('階段', ['I', 'II', 'III']), ('張力 / N', [r'$1.30\times10^{4}$', r'$%s$' % sci(T2), r'$1.06\times10^{4}$'])],
           [('stage', ['I', 'II', 'III']), ('tension / N', [r'$1.30\times10^{4}$', r'$%s$' % sci(T2), r'$1.06\times10^{4}$'])], cw=1.8, hw=2.2)))

# LQ7 中：廚房電子秤 500 g
g1, g2, g3 = 545, 500, 470
a1 = G * (g1 - 500) / 500
a3 = G * (500 - g3) / 500
vmx = a1 * 2
ok(vmx, a3 * 3)
Q.append(sq(T, 2,
    r'一名學生把一個 500 g 的物體放在升降機地板上的電子秤上。電子秤以 g 為刻度（顯示的數值 $=\dfrac{\text{作用於秤的力}}{9.81}\times1000$）。升降機在 $t=0$ 至 1 s 靜止，之後開始移動。下表列出電子秤的讀數。%s' % GZ,
    r'A student places a 500 g object on an electronic scale on the floor of a lift. The scale is calibrated in g (value shown $=\dfrac{\text{force on the scale}}{9.81}\times1000$). The lift is at rest from $t=0$ to 1 s and then starts to move. The table shows the scale readings.%s' % GE,
    [P(2, 2, r'求 $t=1$ s 至 3 s 期間升降機的加速度。', r'Find the acceleration of the lift from $t=1$ s to 3 s.',
       r'$R-mg=ma\Rightarrow a=\dfrac{(0.545-0.500)\times9.81}{0.500}$ \quad 1M\\$=%s$ %s，向上 \quad 1A' % (sf(a1), A2), r'$R-mg=ma\Rightarrow a=\dfrac{(0.545-0.500)\times9.81}{0.500}$ \quad 1M\\$=%s$ %s upwards \quad 1A' % (sf(a1), A2), '1M+1A'),
     P(1, 1, r'求 $t=8$ s 至 11 s 期間升降機的加速度。', r'Find the acceleration of the lift from $t=8$ s to 11 s.',
       r'$a=\dfrac{(0.500-0.470)\times9.81}{0.500}=%s$ %s，向下 \quad 1A' % (sf(a3), A2), r'$a=\dfrac{(0.500-0.470)\times9.81}{0.500}=%s$ %s downwards \quad 1A' % (sf(a3), A2), '1A'),
     P(1, 2, r'升降機是向上還是向下移動？解釋你的答案。', r'Is the lift moving up or down? Explain your answer.',
       r'向上。升降機由靜止開始，首段加速度向上，所以它開始向上移動（之後減速停下）。 \quad 1', r'Upwards. The lift starts from rest and its first acceleration is upwards, so it starts moving up (and later slows to a stop). \quad 1', '1'),
     P(2, 2, r'求升降機的最高速率。', r'Find the maximum speed of the lift.',
       r'$v=%s\times2$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a1), sf(vmx), MS), r'$v=%s\times2$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a1), sf(vmx), MS), '1M+1A')],
    **tfig([('時間 / s', ['0–1', '1–3', '3–8', '8–11', '11 以後']), ('讀數 / g', ['500', '545', '500', '470', '500'])],
           [('time / s', ['0–1', '1–3', '3–8', '8–11', 'after 11']), ('reading / g', ['500', '545', '500', '470', '500'])], cw=1.35, hw=2.2)))

# LQ8 中：火箭升空的太空人
m, a = 70, 15.0
R = m * (G + a)
Q.append(sq(T, 2,
    r'一枚火箭在地面附近豎直升空，加速度為 $15.0$ %s（向上）。一名 70 kg 的太空人坐在火箭內的座椅上。%s' % (A2, GZ),
    r'A rocket rises vertically near the Earth’s surface with an upward acceleration of $15.0$ %s. A 70 kg astronaut sits on a seat in the rocket.%s' % (A2, GE),
    [P(2, 2, r'求座椅對太空人的正向反作用力。', r'Find the normal reaction of the seat on the astronaut.',
       r'$R-mg=ma$ \quad 1M\\$R=70(9.81+15.0)=%s$ N \quad 1A' % sf(R), r'$R-mg=ma$ \quad 1M\\$R=70(9.81+15.0)=%s$ N \quad 1A' % sf(R), '1M+1A'),
     P(1, 1, r'求正向反作用力與太空人重量之比。', r'Find the ratio of the normal reaction to the astronaut’s weight.',
       r'$\dfrac{9.81+15.0}{9.81}=%s$ \quad 1A' % sf((G + a) / G), r'$\dfrac{9.81+15.0}{9.81}=%s$ \quad 1A' % sf((G + a) / G), '1A'),
     P(1, 2, r'太空人感到自己「重了」。她的重量有沒有改變？解釋你的答案。', r'The astronaut feels “heavier”. Has her weight changed? Explain your answer.',
       r'沒有。重量 $mg$ 不變；她感到的是座椅的正向反作用力（視重），而這力大於重量。 \quad 1', r'No. Her weight $mg$ is unchanged; what she feels is the normal reaction of the seat (apparent weight), which is greater than her weight. \quad 1', '1'),
     P(1, 2, r'其後引擎關掉，火箭只受重力作用，繼續向上移動並減速（空氣阻力不計）。座椅對太空人的正向反作用力是多少？解釋你的答案。', r'Later the engines are switched off and the rocket, acted on by gravity only, continues upwards while slowing down (air resistance neglected). What is the normal reaction of the seat on the astronaut? Explain.',
       r'零。太空人與火箭都以 $g$ 向下加速，只需重量提供合力，所以 $R=0$。 \quad 1', r'Zero. The astronaut and the rocket both accelerate downwards at $g$; her weight alone provides the net force, so $R=0$. \quad 1', '1')]))

# LQ9 難：a–t 圖整個行程
m = 64
Rmax, Rmin = m * (G + 1.6), m * (G - 0.8)
vm = 1.6 * 2.5
dist = 0.5 * vm * 2.5 + vm * 7 + 0.5 * vm * 5
ok(vm, 0.8 * 5)
Q.append(sq(T, 3,
    r'一名 64 kg 的乘客站在升降機內的磅秤上。升降機在 $t=0$ 時靜止，其加速度 $a$ 隨時間 $t$ 的變化如下圖所示（取向上為正）。%s' % GZ,
    r'A 64 kg passenger stands on a scale in a lift. The lift is at rest at $t=0$, and its acceleration $a$ varies with time $t$ as shown below (upwards positive).%s' % GE,
    [P(2, 2, r'求升降機的最高速率。', r'Find the maximum speed of the lift.',
       r'$a$–$t$ 圖下的面積 $=1.6\times2.5$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(vm, 2), MS), r'Area under the $a$–$t$ graph $=1.6\times2.5$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(vm, 2), MS), '1M+1A'),
     P(2, 2, r'求行程中磅秤的最大讀數和最小讀數。', r'Find the maximum and minimum scale readings during the journey.',
       r'最大：$64(9.81+1.6)=%s$ N \quad 1A\\最小：$64(9.81-0.8)=%s$ N \quad 1A' % (sf(Rmax), sf(Rmin)), r'Maximum: $64(9.81+1.6)=%s$ N \quad 1A\\Minimum: $64(9.81-0.8)=%s$ N \quad 1A' % (sf(Rmax), sf(Rmin)), '1A+1A'),
     P(2, 3, r'證明升降機在 $t=14.5$ s 時停下，並求升降機上升的總距離。', r'Show that the lift stops at $t=14.5$ s, and find the total distance risen by the lift.',
       r'最後一段 $\Delta v=-0.8\times5=-4.0$ %s，速率由 4.0 %s 減至零 \quad 1\\距離 $=\tfrac12(4.0)(2.5)+4.0(7)+\tfrac12(4.0)(5)=%s$ m \quad 1A' % (MS, MS, sf(dist, 2)),
       r'Last stage: $\Delta v=-0.8\times5=-4.0$ %s, so the speed falls from 4.0 %s to zero \quad 1\\Distance $=\tfrac12(4.0)(2.5)+4.0(7)+\tfrac12(4.0)(5)=%s$ m \quad 1A' % (MS, MS, sf(dist, 2)), '1+1A')],
    fig=graph(16, 1, -1.2, 2.0, 0.4, TS, AT, steps=[(0, 2.5, 1.6, ''), (2.5, 9.5, 0, ''), (9.5, 14.5, -0.8, ''), (14.5, 16, 0, '')], kx=2, ky=1, ytl=lambda v: '$%.1f$' % v)))

# LQ10 難：貨運升降機鋼纜限制
Tm, M1, M2, v = 1.9e4, 1500, 1800, 2.5
am1 = Tm / M1 - G
s1 = v ** 2 / (2 * am1)
am2 = Tm / M2 - G
s2 = v ** 2 / (2 * am2)
Q.append(sq(T, 3,
    r'一部貨運升降機的鋼纜最多能承受 $1.9\times10^{4}$ N 的張力。升降機連貨物的總質量為 1500 kg。%s' % GZ,
    r'The cable of a goods lift can withstand a maximum tension of $1.9\times10^{4}$ N. The total mass of the lift and its load is 1500 kg.%s' % GE,
    [P(2, 2, r'求升降機向上加速度的最大值。', r'Find the maximum upward acceleration of the lift.',
       r'$T-Mg=Ma\Rightarrow a=\dfrac{1.9\times10^{4}-1500\times9.81}{1500}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(am1), A2), r'$T-Mg=Ma\Rightarrow a=\dfrac{1.9\times10^{4}-1500\times9.81}{1500}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(am1), A2), '1M+1A'),
     P(1, 2, r'升降機以 $2.5$ %s 向下移動時需要停下。解釋為何此時鋼纜的張力大於升降機連貨物的重量。' % MS, r'The lift, moving downwards at $2.5$ %s, has to stop. Explain why the tension in the cable is then greater than the weight of the lift and load.' % MS,
       r'向下移動而減速，加速度向上，合力向上，所以 $T>Mg$。 \quad 1', r'Moving down and slowing down means the acceleration, and hence the net force, is upwards, so $T>Mg$. \quad 1', '1'),
     P(2, 2, r'求 (b) 中升降機停下所需的最短距離。', r'Find the minimum stopping distance of the lift in (b).',
       r'最大減速度 $=%s$ %s \quad 1M\\$s=\dfrac{2.5^2}{2\times%s}=%s$ m \quad 1A' % (sf(am1), A2, sf(am1), sf(s1)), r'Maximum deceleration $=%s$ %s \quad 1M\\$s=\dfrac{2.5^2}{2\times%s}=%s$ m \quad 1A' % (sf(am1), A2, sf(am1), sf(s1)), '1M+1A'),
     P(2, 3, r'若貨物增加，令總質量變為 1800 kg，升降機由 $2.5$ %s 向下停下的最短距離變為多少？' % MS, r'If the load is increased so that the total mass is 1800 kg, what is the new minimum distance for the lift to stop from $2.5$ %s while moving down?' % MS,
       r'$a=\dfrac{1.9\times10^{4}-1800\times9.81}{1800}=%s$ %s \quad 1M\\$s=\dfrac{2.5^2}{2\times%s}=%s$ m \quad 1A' % (sf(am2), A2, sf(am2), sf(s2)), r'$a=\dfrac{1.9\times10^{4}-1800\times9.81}{1800}=%s$ %s \quad 1M\\$s=\dfrac{2.5^2}{2\times%s}=%s$ m \quad 1A' % (sf(am2), A2, sf(am2), sf(s2)), '1M+1A')]))

# =====================================================================
#                       升降機與視重  S（7）
# =====================================================================
def SL(diff, marks, lines, zh, en, az, ae, **kw):
    Q.append(s(T, diff, marks, lines, zh, en, az, ae, **kw))


R = 64 * (G - 1.3)
SL(1, 2, 2, r'一名 64 kg 的乘客站在升降機內的磅秤上。升降機以 $1.3$ %s 向下加速。求磅秤的讀數。%s' % (A2, GZ),
   r'A 64 kg passenger stands on a scale in a lift. The lift accelerates downwards at $1.3$ %s. Find the scale reading.%s' % (A2, GE),
   r'$mg-R=ma$ \quad 1M\\$R=64(9.81-1.3)=%s$ N \quad 1A' % sf(R), r'$mg-R=ma$ \quad 1M\\$R=64(9.81-1.3)=%s$ N \quad 1A' % sf(R))
SL(1, 2, 2, r'一部升降機連乘客的總質量為 1050 kg，以恆定速率向上移動。求鋼纜的張力。%s' % GZ,
   r'A lift with its passengers has a total mass of 1050 kg and moves upwards at a constant speed. Find the tension in the cable.%s' % GE,
   r'恆速 $\Rightarrow T=Mg$ \quad 1M\\$T=1050\times9.81=%s$ N \quad 1A' % sci(1050 * G), r'Constant velocity $\Rightarrow T=Mg$ \quad 1M\\$T=1050\times9.81=%s$ N \quad 1A' % sci(1050 * G))
a = 560 / 50 - G
SL(2, 2, 3, r'一名 50 kg 的乘客站在升降機內的磅秤上，磅秤的讀數為 560 N。求升降機加速度的大小和方向。%s' % GZ,
   r'A 50 kg passenger stands on a scale in a lift and the reading is 560 N. Find the magnitude and direction of the acceleration of the lift.%s' % GE,
   r'$560-50\times9.81=50a$ \quad 1M\\$a=%s$ %s，向上 \quad 1A' % (sf(a), A2), r'$560-50\times9.81=50a$ \quad 1M\\$a=%s$ %s upwards \quad 1A' % (sf(a), A2))
a = 3.6 / 3.0
Tn = 1.2 * (G + a)
SL(2, 3, 3, r'一部升降機由靜止開始均勻地向上加速，$3.0$ s 後速率達 $3.6$ %s。一個 $1.2$ kg 的包裹掛在升降機天花板下的彈簧秤上。求加速期間彈簧秤的讀數。%s' % (MS, GZ),
   r'A lift accelerates uniformly upwards from rest and reaches $3.6$ %s after $3.0$ s. A $1.2$ kg parcel hangs from a spring balance on the ceiling of the lift. Find the reading of the spring balance during the acceleration.%s' % (MS, GE),
   r'$a=\dfrac{3.6}{3.0}=1.2$ %s \quad 1M\\$T-mg=ma$ \quad 1M\\$T=1.2(9.81+1.2)=%s$ N \quad 1A' % (A2, sf(Tn)), r'$a=\dfrac{3.6}{3.0}=1.2$ %s \quad 1M\\$T-mg=ma$ \quad 1M\\$T=1.2(9.81+1.2)=%s$ N \quad 1A' % (A2, sf(Tn)))
a = G * (58.0 - 52.0) / 58.0
SL(2, 2, 3, r'一名 $58.0$ kg 的乘客站在升降機內以 kg 為刻度的磅上（顯示的數值 $=\dfrac{\text{作用於磅的力}}{9.81}$）。某時刻磅顯示 $52.0$ kg。求升降機加速度的大小和方向。',
   r'A $58.0$ kg passenger stands on a scale calibrated in kg in a lift (value shown $=\dfrac{\text{force on the scale}}{9.81}$). At a certain instant the scale shows $52.0$ kg. Find the magnitude and direction of the acceleration of the lift.',
   r'$mg-R=ma\Rightarrow a=\dfrac{(58.0-52.0)\times9.81}{58.0}$ \quad 1M\\$=%s$ %s，向下 \quad 1A' % (sf(a), A2), r'$mg-R=ma\Rightarrow a=\dfrac{(58.0-52.0)\times9.81}{58.0}$ \quad 1M\\$=%s$ %s downwards \quad 1A' % (sf(a), A2))
a = 6.0 ** 2 / (2 * 9.0)
R = 80 * (G - a)
SL(3, 3, 4, r'一部升降機以 $6.0$ %s 向上移動，然後均勻地減速，再上升 $9.0$ m 後停下。求減速期間站在磅秤上的 80 kg 乘客的磅秤讀數。%s' % (MS, GZ),
   r'A lift moving upwards at $6.0$ %s decelerates uniformly and stops after rising a further $9.0$ m. Find the scale reading of an 80 kg passenger during the deceleration.%s' % (MS, GE),
   r'$0=6.0^2-2a(9.0)\Rightarrow a=2.0$ %s（向下） \quad 1M+1A\\$R=80(9.81-2.0)=%s$ N \quad 1A' % (A2, sf(R)), r'$0=6.0^2-2a(9.0)\Rightarrow a=2.0$ %s (downwards) \quad 1M+1A\\$R=80(9.81-2.0)=%s$ N \quad 1A' % (A2, sf(R)))
a = G * (15.0 - 13.2) / 15.0
SL(3, 3, 4, r'升降機靜止時，掛在天花板下彈簧秤上的物體令讀數為 $15.0$ N。升降機移動時，讀數變為 $13.2$ N。求升降機加速度的大小和方向。%s' % GZ,
   r'When a lift is at rest, an object hanging from a spring balance on the ceiling gives a reading of $15.0$ N. While the lift is moving, the reading becomes $13.2$ N. Find the magnitude and direction of the acceleration of the lift.%s' % GE,
   r'$m=\dfrac{15.0}{9.81}=%s$ kg \quad 1M\\$15.0-13.2=ma$ \quad 1M\\$a=%s$ %s，向下 \quad 1A' % (sf(15 / G), sf(a), A2), r'$m=\dfrac{15.0}{9.81}=%s$ kg \quad 1M\\$15.0-13.2=ma$ \quad 1M\\$a=%s$ %s downwards \quad 1A' % (sf(15 / G), sf(a), A2))


# =====================================================================
#                       摩擦力與終端速度  MC（17）
# =====================================================================
T = 'fric'


def sky(t, vt=50.0, topen=30.0, v2=6.0, tau=50.0 / 9.81, tau2=1.2):
    if t <= topen:
        return vt * (1 - math.exp(-t / tau))
    v30 = vt * (1 - math.exp(-topen / tau))
    return v2 + (v30 - v2) * math.exp(-(t - topen) / tau2)


# F1 易：貨車加速，箱子所受的摩擦力
Q.append(mc(T, 1,
    r'一部貨車在水平路上由靜止開始向前加速，車斗上一個沒有綁緊的箱子與貨車一起加速，沒有滑動。貨車車斗對箱子的摩擦力是',
    r'A lorry accelerates forwards from rest on a level road. An unfastened box on its flat bed accelerates together with the lorry without sliding. The friction exerted by the lorry bed on the box is',
    ('向前，因為要使箱子與貨車一起加速。', 'forwards, because it makes the box accelerate with the lorry.'),
    [('向後，因為摩擦力總是與運動方向相反。', 'backwards, because friction always opposes the motion.'),
     ('零，因為箱子相對貨車靜止。', 'zero, because the box is at rest relative to the lorry.'),
     ('向前，而大小等於箱子的重量。', 'forwards, and equal in magnitude to the weight of the box.')],
    r'箱子向前加速，必須受向前的合力；水平方向只有摩擦力，所以摩擦力向前（靜摩擦力阻止箱子相對車斗向後滑）。「總是與運動方向相反」是錯誤的口訣；箱子相對貨車靜止不代表沒有摩擦力；摩擦力的大小 $=ma$，與重量無關。',
    r'The box accelerates forwards, so it needs a forward net force; the only horizontal force is friction, so the friction is forwards (static friction stops the box sliding backwards relative to the bed). “Friction always opposes the motion” is a wrong rule; being at rest relative to the lorry does not mean zero friction; the friction equals $ma$, which has nothing to do with the weight.'))

# F2 易：單車後輪的摩擦力
Q.append(mc(T, 1,
    r'一名單車手在水平路上踏單車向前加速。路面對單車後輪（由踏板帶動的輪）的摩擦力的方向是',
    r'A cyclist pedals and accelerates forwards on a level road. What is the direction of the friction from the road on the rear wheel (the wheel driven by the pedals)?',
    ('向前', 'forwards'), [('向後', 'backwards'), ('豎直向上', 'vertically upwards'), ('沒有摩擦力', 'there is no friction')],
    r'後輪轉動時，輪底與路面接觸的部分有向後滑的趨勢，路面對輪的摩擦力因此向前，這正是推動單車前進的力。以為摩擦力必定「阻礙前進」便會選向後；豎直向上的是正向反作用力，不是摩擦力。',
    r'As the rear wheel turns, the part of the tyre touching the road tends to slip backwards, so the friction from the road on the wheel is forwards — this is the force that drives the bicycle forwards. Thinking friction must “oppose moving forwards” gives backwards; the vertical upward force is the normal reaction, not friction.'))

# F3 易：推不動的箱子
Q.append(mc(T, 1,
    r'一名學生以 30 N 的水平力推一個放在粗糙水平地面上的 20 kg 木箱，木箱沒有移動。地面對木箱的摩擦力是多少？%s' % GZ,
    r'A student pushes a 20 kg crate on rough level ground with a horizontal force of 30 N, but the crate does not move. What is the friction from the ground on the crate?%s' % GE,
    both('30 N'), [both('0'), both('%s N' % sf(20 * G)), ('大於 30 N', 'greater than 30 N')],
    r'木箱靜止，合力為零，所以靜摩擦力剛好等於推力 30 N（方向相反）。以為靜止便沒有摩擦力會選 0；%s N 是木箱的重量；「大於 30 N」是誤以為摩擦力要比推力大才推不動——若摩擦力大於推力，木箱會向後加速。' % sf(20 * G),
    r'The crate is at rest, so the net force is zero and the static friction exactly equals the push, 30 N (in the opposite direction). Thinking “at rest means no friction” gives 0; %s N is the weight of the crate; “greater than 30 N” wrongly thinks friction must exceed the push — if it did, the crate would accelerate backwards.' % sf(20 * G)))

# F4 易：羽毛球終端速度
m = 0.0050
Q.append(mc(T, 1,
    r'一個 $0.0050$ kg 的羽毛球以終端速度豎直下墜。羽毛球所受的空氣阻力是多少？%s' % GZ,
    r'A $0.0050$ kg shuttlecock falls vertically at its terminal velocity. What is the air resistance on the shuttlecock?%s' % GE,
    '%s N' % sf(m * G), ['0', '%s N' % sf(m), '%s N' % sf(m * G * 10)],
    r'終端速度 $\Rightarrow a=0$，空氣阻力 $=mg=0.0050\times9.81=%s$ N。0 是以為勻速便沒有力；%s N 是只寫質量；%s N 是把質量當作 $0.050$ kg（單位換算錯誤）。' % (sf(m * G), sf(m), sf(m * G * 10)),
    r'Terminal velocity $\Rightarrow a=0$, air resistance $=mg=0.0050\times9.81=%s$ N. 0 assumes no force acts at constant velocity; %s N is just the mass; %s N takes the mass as $0.050$ kg (unit slip).' % (sf(m * G), sf(m), sf(m * G * 10))))

# F5 易：開傘後一刻
Q.append(mc(T, 1,
    r'一名跳傘員以終端速度下降，然後打開降落傘。在打開降落傘後的一刻，跳傘員仍向下移動。他的加速度方向及速率的變化是',
    r'A skydiver falls at terminal velocity and then opens his parachute. Just after opening the parachute, he is still moving downwards. The direction of his acceleration and the change in his speed are',
    ('加速度向上；速率減小', 'acceleration upwards; speed decreasing'),
    [('加速度向下；速率減小', 'acceleration downwards; speed decreasing'),
     ('加速度向上；速率增加', 'acceleration upwards; speed increasing'),
     ('加速度向下；速率增加', 'acceleration downwards; speed increasing')],
    r'打開降落傘後空氣阻力突然大於重量，合力及加速度向上；加速度與速度（向下）相反，所以速率減小。選「加速度向下」是以為加速度一定與運動方向相同；選「速率增加」是以為向上的加速度會令他向上加速。',
    r'Once the parachute opens, the air resistance suddenly exceeds the weight, so the net force and acceleration are upwards; the acceleration is opposite to the (downward) velocity, so the speed decreases. “Acceleration downwards” assumes acceleration is always along the motion; “speed increasing” wrongly thinks an upward acceleration speeds him up.'))

# F6 中：跳傘員加速度
m, R = 95, 600
a = G - R / m
Q.append(mc(T, 2,
    r'一名 95 kg 的跳傘員（連裝備）在打開降落傘前豎直下墜。某時刻他所受的空氣阻力為 600 N。他在該時刻的加速度是多少？%s' % GZ,
    r'A skydiver of mass 95 kg (with equipment) falls vertically before opening his parachute. At a certain instant the air resistance on him is 600 N. What is his acceleration at that instant?%s' % GE,
    ('%s %s，向下' % (sf(a), A2), '%s %s downwards' % (sf(a), A2)),
    [('%s %s，向上' % (sf(R / m), A2), '%s %s upwards' % (sf(R / m), A2)),
     ('%s %s，向下' % (sf(G + R / m), A2), '%s %s downwards' % (sf(G + R / m), A2)),
     ('%s %s，向下' % (sf(G), A2), '%s %s downwards' % (sf(G), A2))],
    r'$mg-R=ma\Rightarrow a=9.81-\dfrac{600}{95}=%s$ %s，向下。%s 是只計空氣阻力；%s 是把空氣阻力當作向下；%s 是忽略了空氣阻力。' % (sf(a), A2, sf(R / m), sf(G + R / m), sf(G)),
    r'$mg-R=ma\Rightarrow a=9.81-\dfrac{600}{95}=%s$ %s downwards. %s considers the air resistance only; %s takes the air resistance as downwards; %s ignores the air resistance.' % (sf(a), A2, sf(R / m), sf(G + R / m), sf(G))))

# F7 中：阻力與速率成正比
f7 = 0.20 / 0.50
a7 = G * (1 - f7)
Q.append(mc(T, 2,
    r'一粒小鋼珠在油中由靜止開始豎直下沉。油對鋼珠的總向上力與鋼珠的速率成正比，鋼珠的終端速度為 $0.50$ %s。當鋼珠的速率為 $0.20$ %s 時，它的加速度是多少？%s' % (MS, MS, GZ),
    r'A small steel ball sinks vertically from rest in oil. The total upward force of the oil on the ball is directly proportional to the speed of the ball, and the terminal velocity of the ball is $0.50$ %s. What is the acceleration of the ball when its speed is $0.20$ %s?%s' % (MS, MS, GE),
    '%s %s' % (sf(a7), A2), ['%s %s' % (sf(G * f7), A2), '%s %s' % (sf(G), A2), '%s %s' % (sf(G * (1 - f7 ** 2)), A2)],
    r'終端速度時向上力 $=mg$；向上力 $\propto v$，所以 $v=0.20$ %s 時向上力 $=\dfrac{0.20}{0.50}mg=0.40mg$。$a=\dfrac{mg-0.40mg}{m}=0.60g=%s$ %s。%s 是 $0.40g$（把向上力的比例當作加速度）；%s 是忽略了向上力；%s 是誤用「與速率的平方成正比」。' % (MS, sf(a7), A2, sf(G * f7), sf(G), sf(G * (1 - f7 ** 2))),
    r'At terminal velocity the upward force $=mg$; since the upward force $\propto v$, at $v=0.20$ %s it is $\dfrac{0.20}{0.50}mg=0.40mg$. $a=\dfrac{mg-0.40mg}{m}=0.60g=%s$ %s. %s is $0.40g$ (the fraction of the upward force taken as the acceleration); %s ignores the upward force; %s wrongly uses “proportional to the square of the speed”.' % (MS, sf(a7), A2, sf(G * f7), sf(G), sf(G * (1 - f7 ** 2)))))

# F8 中：恆速推動後加大推力
m, F0, F1 = 18, 48, 66
a = (F1 - F0) / m
Q.append(mc(T, 2,
    r'一名工人以 48 N 的水平力推一個 18 kg 的木箱，木箱在粗糙水平地面上以恆速移動。其後他把推力增至 66 N，摩擦力不變。木箱的加速度是多少？',
    r'A worker pushes an 18 kg crate with a horizontal force of 48 N, and the crate moves at constant velocity on rough level ground. He then increases the push to 66 N while the friction stays the same. What is the acceleration of the crate?',
    '%s %s' % (sf(a), A2), ['%s %s' % (sf(F1 / m), A2), '%s %s' % (sf(F0 / m), A2), '%s %s' % (sf((F0 + F1) / m), A2)],
    r'恆速 $\Rightarrow$ 摩擦力 $=48$ N。$a=\dfrac{66-48}{18}=%s$ %s。%s 是漏了摩擦力；%s 是以 48 N 當作合力；%s 是把摩擦力當作與推力同向。' % (sf(a), A2, sf(F1 / m), sf(F0 / m), sf((F0 + F1) / m)),
    r'Constant velocity $\Rightarrow$ friction $=48$ N. $a=\dfrac{66-48}{18}=%s$ %s. %s leaves out the friction; %s takes 48 N as the net force; %s treats the friction as acting in the same direction as the push.' % (sf(a), A2, sf(F1 / m), sf(F0 / m), sf((F0 + F1) / m))))

# F9 中：v–t 圖上哪一點空氣阻力最大
g9 = graph(45, 5, 0, 60, 10, TS, VT, lines=[curve(sky, 0, 30, 30), curve(sky, 30, 45, 30)], kx=1, ky=1)
g9 = addtxt(g9, [(4, sky(4), 'P', 'above left'), (8, sky(8), 'Q', 'above left'), (24, sky(24), 'R', 'above'), (30.6, sky(30.6), 'S', 'right')], 5, 10)
Q.append(mc(T, 2,
    r'下圖顯示一名跳傘員由靜止跳出飛機後的速度–時間線圖（取向下為正）。他在 $t=30$ s 時打開降落傘。在圖中 P、Q、R、S 哪一點，作用於跳傘員的空氣阻力最大？',
    r'The graph shows the velocity–time graph of a skydiver after jumping from an aircraft from rest (downwards positive). He opens his parachute at $t=30$ s. At which of the points P, Q, R and S on the graph is the air resistance on the skydiver the greatest?',
    'S', ['P', 'Q', 'R'],
    r'P、Q：加速中，空氣阻力小於重量；R：終端速度，空氣阻力等於重量；S：剛打開降落傘，速率急降，斜率（加速度）向上而且很大，空氣阻力遠大於重量，所以最大。選 R 是以為速率最高時空氣阻力必定最大，忽略了降落傘令空氣阻力大增。',
    r'P, Q: still speeding up, air resistance less than the weight; R: terminal velocity, air resistance equals the weight; S: just after the parachute opens, the speed drops sharply — the slope (acceleration) is large and upwards, so the air resistance is far greater than the weight and is the greatest. Choosing R assumes the air resistance is greatest at the highest speed, ignoring the large increase caused by the parachute.',
    fig=g9))

# F10 中：兩個不同面積的降落傘
Q.append(mc(T, 2,
    r'兩個質量相同的物資箱 X 和 Y 由同一高度靜止投下，各配一個降落傘（投下時已張開），X 的降落傘面積較大。以下哪些敘述正確？\\(1) X 的終端速度較 Y 的小。\\(2) 兩者以終端速度下降時，所受的空氣阻力相等。\\(3) 剛投下的一刻，兩者的加速度相同。',
    r'Two supply boxes X and Y of the same mass are dropped from rest from the same height, each with a parachute that is already open. The parachute of X has a larger area. Which of the following statements are correct?\\(1) The terminal velocity of X is smaller than that of Y.\\(2) When both fall at terminal velocity, the air resistance on them is the same.\\(3) Just after release, both have the same acceleration.',
    st('123'), [st('12'), st('1'), st('13')],
    r'(1) 面積較大，在相同速率下空氣阻力較大，較早達到 $R=mg$，所以終端速度較小 ✓。(2) 終端速度時 $R=mg$，兩者質量相同，空氣阻力相等 ✓。(3) 剛投下時 $v=0$，空氣阻力為零，兩者的加速度都是 $g$ ✓。以為面積大的降落傘在終端速度時阻力較大便會漏選 (2)。',
    r'(1) The larger area gives a larger air resistance at the same speed, so $R=mg$ is reached at a lower speed: smaller terminal velocity ✓. (2) At terminal velocity $R=mg$; the masses are equal, so the air resistances are equal ✓. (3) Just after release $v=0$, the air resistance is zero and both accelerate at $g$ ✓. Thinking the larger parachute has more air resistance at terminal velocity leads to missing (2).'))

# F11 中：輸送帶
Q.append(mc(T, 2,
    r'一個 $4.0$ kg 的箱子放在水平輸送帶上，隨輸送帶一起向前移動，沒有滑動。以下哪些敘述正確？\\(1) 輸送帶以 $0.50$ %s 向前加速時，箱子所受的摩擦力為 $2.0$ N，方向向前。\\(2) 輸送帶向前移動而減速時，箱子所受的摩擦力向後。\\(3) 輸送帶以恆速移動時，箱子需要一個向前的摩擦力才能保持移動。' % A2,
    r'A $4.0$ kg box sits on a horizontal conveyor belt and moves forwards with the belt without slipping. Which of the following statements are correct?\\(1) When the belt speeds up forwards at $0.50$ %s, the friction on the box is $2.0$ N forwards.\\(2) When the belt is moving forwards and slowing down, the friction on the box is backwards.\\(3) When the belt moves at constant velocity, the box needs a forward friction to keep moving.' % A2,
    st('12'), [st('1'), st('13'), st('123')],
    r'箱子的加速度與輸送帶相同，水平方向只有摩擦力，所以摩擦力的方向就是加速度的方向。(1) $f=ma=4.0\times0.50=2.0$ N，向前 ✓；(2) 減速時加速度向後，摩擦力向後 ✓；(3) 恆速時 $a=0$，合力為零，箱子不受摩擦力也會保持移動 ✗。選 (3) 是以為物體要有力才能保持運動；只選 (1) 是以為摩擦力總是沿運動方向。',
    r'The box has the same acceleration as the belt and friction is the only horizontal force, so the friction is along the acceleration. (1) $f=ma=4.0\times0.50=2.0$ N forwards ✓; (2) slowing down, the acceleration and hence the friction are backwards ✓; (3) at constant velocity $a=0$, the net force is zero and the box keeps moving without any friction ✗. Choosing (3) assumes a force is needed to keep an object moving; choosing (1) only assumes friction always acts along the motion.'))

# F12 中：玩具降落傘數據表
ts12 = [0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2]
vs12 = [0, 1.20, 1.85, 2.15, 2.25, 2.25, 2.25]
m12 = 0.012
Q.append(mc(T, 2,
    r'一名學生用運動感應器記錄一個 $0.012$ kg 的玩具降落傘由靜止豎直落下的速率 $v$，結果如下表。在 $t=1.0$ s 時，玩具降落傘所受的空氣阻力是多少？%s' % GZ,
    r'A student uses a motion sensor to record the speed $v$ of a $0.012$ kg toy parachute falling vertically from rest. The results are shown in the table. What is the air resistance on the toy parachute at $t=1.0$ s?%s' % GE,
    '%s N' % sf(m12 * G), ['0', '%s N' % sf(m12 * 2.25), '%s N' % sf(12 * G)],
    r'$t=0.8$ s 後速率不變（2.25 %s），已達終端速度，$a=0$，空氣阻力 $=mg=0.012\times9.81=%s$ N。0 是以為勻速便沒有空氣阻力；%s N 是 $mv$，沒有意義；%s N 是把質量當作 12 kg（g 與 kg 混淆）。' % (MS, sf(m12 * G), sf(m12 * 2.25), sf(12 * G)),
    r'After $t=0.8$ s the speed stays at 2.25 %s, so terminal velocity has been reached, $a=0$ and the air resistance $=mg=0.012\times9.81=%s$ N. 0 assumes no air resistance at constant velocity; %s N is $mv$, meaningless here; %s N takes the mass as 12 kg (g and kg confused).' % (MS, sf(m12 * G), sf(m12 * 2.25), sf(12 * G)),
    **tfig([('$t$ / s', ['%.1f' % x for x in ts12]), (MS.join(['$v$ / ', '']), ['%.2f' % x if x else '0' for x in vs12])],
           [('$t$ / s', ['%.1f' % x for x in ts12]), (MS.join(['$v$ / ', '']), ['%.2f' % x if x else '0' for x in vs12])], cw=0.95, hw=2.0)))

# F13 中：書本滑行 v–t 圖
m, v0, t0 = 0.80, 2.4, 0.60
a = v0 / t0
Q.append(mc(T, 2,
    r'一名學生把一本 $0.80$ kg 的書推出，書在水平桌面上滑行至停下。下圖是書離手後的速度–時間線圖。桌面對書的摩擦力是多少？',
    r'A student pushes a $0.80$ kg book so that it slides across a horizontal table until it stops. The graph shows the velocity–time graph of the book after it leaves the hand. What is the friction from the table on the book?',
    N(m * a, 2), [N(m * v0), N(m * t0), N(m * G)],
    r'$a=\dfrac{0-2.4}{0.60}=-4.0$ %s，摩擦力 $=0.80\times4.0=%s$ N。%s 是 $mv$；%s 是 $m\times t$；%s 是書的重量。' % (A2, sf(m * a, 2), N(m * v0), N(m * t0), N(m * G)),
    r'$a=\dfrac{0-2.4}{0.60}=-4.0$ %s, friction $=0.80\times4.0=%s$ N. %s is $mv$; %s is $m\times t$; %s is the weight of the book.' % (A2, sf(m * a, 2), N(m * v0), N(m * t0), N(m * G)),
    fig=graph(0.8, 0.1, 0, 3.0, 0.5, TS, VT, lines=[[(0, 2.4), (0.6, 0), (0.8, 0)]], kx=2, ky=1, xtl=lambda v: '%.1f' % v, ytl=lambda v: '$%.1f$' % v)))

# F14 中：靜摩擦較大
m = 20
a = (50 - 40) / m
Q.append(mc(T, 2,
    r'一個 20 kg 的木箱放在粗糙水平地面上。要令木箱開始移動，水平推力最少要 50 N；木箱移動後，只需 40 N 的水平推力便可使它保持恆速。若木箱開始移動後，推力仍保持 50 N，木箱的加速度是多少？',
    r'A 20 kg crate rests on rough level ground. A horizontal push of at least 50 N is needed to start it moving; once it is moving, a horizontal push of only 40 N keeps it moving at constant velocity. If the push is kept at 50 N after the crate starts to move, what is the acceleration of the crate?',
    '%s %s' % (sf(a, 2), A2), ['0', '%s %s' % (sf(50 / m, 2), A2), '%s %s' % (sf(90 / m, 2), A2)],
    r'移動時的摩擦力 $=40$ N（恆速時推力等於摩擦力），比令木箱開始移動所需的最大靜摩擦力 50 N 小。$a=\dfrac{50-40}{20}=%s$ %s。0 是以為移動時摩擦力仍是 50 N；%s %s 是漏了摩擦力；%s %s 是把摩擦力當作與推力同向。' % (sf(a, 2), A2, sf(50 / m, 2), A2, sf(90 / m, 2), A2),
    r'The friction while moving is 40 N (equal to the push at constant velocity), smaller than the maximum static friction of 50 N needed to start the motion. $a=\dfrac{50-40}{20}=%s$ %s. 0 assumes the friction is still 50 N while moving; %s %s leaves out the friction; %s %s takes the friction in the same direction as the push.' % (sf(a, 2), A2, sf(50 / m, 2), A2, sf(90 / m, 2), A2)))

# F15 難：汽車最高速率與一半速率時的加速度
m, Fd, fr = 1200, 3000, 400
Ra_top = Fd - fr
a15 = (Fd - fr - Ra_top / 4) / m
Q.append(mc(T, 3,
    r'一部 1200 kg 的汽車在水平直路上行駛，引擎的驅動力恆為 3000 N，路面的滾動阻力恆為 400 N，而空氣阻力與速率的平方成正比。汽車達到最高速率 $v_{\max}$ 後以恆速行駛。當汽車的速率為 $\dfrac{v_{\max}}{2}$ 時，它的加速度是多少？',
    r'A 1200 kg car travels on a straight level road. The driving force of the engine is constant at 3000 N, the rolling resistance from the road is constant at 400 N, and the air resistance is proportional to the square of the speed. The car reaches its top speed $v_{\max}$ and then moves at constant speed. What is the acceleration of the car when its speed is $\dfrac{v_{\max}}{2}$?',
    '%s %s' % (sf(a15), A2), ['%s %s' % (sf((Fd - fr - Ra_top / 2) / m), A2), '%s %s' % (sf((Fd - fr) / m), A2), '0'],
    r'最高速率時合力為零：空氣阻力 $=3000-400=2600$ N。速率減半，空氣阻力變為 $\dfrac{2600}{4}=650$ N。$a=\dfrac{3000-400-650}{1200}=%s$ %s。%s %s 是把空氣阻力當作與速率成正比（1300 N）；%s %s 是忽略了空氣阻力；0 是以為汽車已達恆速。' % (sf(a15), A2, sf((Fd - fr - Ra_top / 2) / m), A2, sf((Fd - fr) / m), A2),
    r'At top speed the net force is zero: air resistance $=3000-400=2600$ N. At half the speed the air resistance is $\dfrac{2600}{4}=650$ N. $a=\dfrac{3000-400-650}{1200}=%s$ %s. %s %s takes the air resistance as proportional to the speed (1300 N); %s %s ignores the air resistance; 0 assumes the car is already at constant speed.' % (sf(a15), A2, sf((Fd - fr - Ra_top / 2) / m), A2, sf((Fd - fr) / m), A2)))

# F16 難：降落傘令 k 增至 16 倍
Q.append(mc(T, 3,
    r'一名跳傘員所受的空氣阻力 $R=kv^2$，其中 $v$ 是速率，$k$ 是常數。未開傘時他的終端速度為 50 %s。打開降落傘後，$k$ 增至原來的 16 倍。他的新終端速度是多少？' % MS,
    r'The air resistance on a skydiver is $R=kv^2$, where $v$ is the speed and $k$ is a constant. Before his parachute opens his terminal velocity is 50 %s. After the parachute opens, $k$ becomes 16 times its original value. What is his new terminal velocity?' % MS,
    '%s %s' % (sf(50 / 4), MS), ['%s %s' % (sf(50 / 16), MS), '%s %s' % (sf(50 / 2, 2), MS), '%s %s' % (sf(50 * 4), MS)],
    r'終端速度時 $kv^2=mg\Rightarrow v=\sqrt{\dfrac{mg}{k}}\propto\dfrac{1}{\sqrt{k}}$。$k$ 變 16 倍，$v$ 變 $\dfrac{1}{4}$：$\dfrac{50}{4}=12.5$ %s。%s %s 是以為 $v\propto\dfrac{1}{k}$；25 %s 是除以 2 而非開方；200 %s 是把關係倒轉了。' % (MS, sf(50 / 16), MS, MS, MS),
    r'At terminal velocity $kv^2=mg\Rightarrow v=\sqrt{\dfrac{mg}{k}}\propto\dfrac{1}{\sqrt{k}}$. With $k$ 16 times larger, $v$ becomes $\dfrac{1}{4}$: $\dfrac{50}{4}=12.5$ %s. %s %s assumes $v\propto\dfrac{1}{k}$; 25 %s divides by 2 instead of taking the square root; 200 %s inverts the relation.' % (MS, sf(50 / 16), MS, MS, MS)))

# F17 難：有空氣阻力的上拋（上升與下降時間、回到拋出點的速率）
Q.append(mc(T, 3,
    r'一個球由地面被豎直向上拋出，上升至最高點後落回拋出點。空氣阻力不可忽略，並隨速率增加。以下哪些敘述正確？\\(1) 球上升所需的時間比下降所需的時間短。\\(2) 球回到拋出點時的速率小於拋出時的速率。\\(3) 球在最高點時的加速度為零。',
    r'A ball is thrown vertically upwards from the ground, rises to its highest point and falls back to the point of projection. Air resistance is not negligible and increases with speed. Which of the following statements are correct?\\(1) The time taken to rise is shorter than the time taken to fall.\\(2) The speed of the ball when it returns to the point of projection is less than its speed of projection.\\(3) The acceleration of the ball at the highest point is zero.',
    st('12'), [st('123'), st('1'), st('23')],
    r'上升時重量和空氣阻力都向下，減速度 $>g$；下降時空氣阻力向上，加速度 $<g$。上升和下降的距離 $h$ 相同。(1) 由 $h=\tfrac12at^2$（上升段可倒過來看作由靜止加速），加速度較大的上升段所需時間較短 ✓。(2) 由 $v^2=2ah$，下降段的加速度較小，回到拋出點時的速率較小 ✓。(3) 最高點速率為零，空氣阻力為零，只受重量，加速度為 $g$，不是零 ✗。選 (3) 是把「速度為零」與「加速度為零」混淆；只選 (1) 是忽略了兩段加速度不同對末速率的影響。',
    r'While rising, the weight and air resistance both act downwards, so the deceleration is greater than $g$; while falling, the air resistance acts upwards, so the acceleration is less than $g$. Both stages cover the same distance $h$. (1) From $h=\tfrac12at^2$ (the rising stage can be viewed in reverse as speeding up from rest), the stage with the larger acceleration takes less time ✓. (2) From $v^2=2ah$, the smaller acceleration while falling gives a smaller speed on return ✓. (3) At the top the speed is zero, so the air resistance is zero and only the weight acts: the acceleration is $g$, not zero ✗. Choosing (3) confuses zero velocity with zero acceleration; choosing (1) only ignores the effect of the different accelerations on the final speed.'))

# =====================================================================
#                       摩擦力與終端速度  SQ（10）
# =====================================================================
# FQ1 易：推箱子表
m = 15
a = (34 - 28) / m
Q.append(sq(T, 1,
    r'一名學生用不同大小的水平力推一個 15 kg 的木箱，木箱放在粗糙水平地面上。他的觀察記錄如下表。',
    r'A student pushes a 15 kg crate on rough level ground with horizontal forces of different sizes. His observations are recorded in the table.',
    [P(1, 1, r'推力為 20 N 時，地面對木箱的摩擦力是多少？', r'What is the friction from the ground on the crate when the push is 20 N?', r'20 N \quad 1A', r'20 N \quad 1A', '1A'),
     P(1, 2, r'推力由 10 N 增至 20 N 時，木箱都沒有移動。解釋為何摩擦力會隨推力改變。', r'The crate does not move when the push increases from 10 N to 20 N. Explain why the friction changes with the push.',
       r'木箱靜止，合力為零，所以靜摩擦力自動調整至與推力大小相等、方向相反（直至達到最大值）。 \quad 1', r'The crate stays at rest, so the net force is zero; the static friction adjusts itself to be equal and opposite to the push (until it reaches its maximum). \quad 1', '1'),
     P(2, 2, r'木箱移動後，學生把推力由 28 N 增至 34 N。求木箱的加速度。', r'After the crate is moving, the student increases the push from 28 N to 34 N. Find the acceleration of the crate.',
       r'恆速時摩擦力 $=28$ N \quad 1M\\$a=\dfrac{34-28}{15}=%s$ %s \quad 1A' % (sf(a, 2), A2), r'At constant velocity the friction $=28$ N \quad 1M\\$a=\dfrac{34-28}{15}=%s$ %s \quad 1A' % (sf(a, 2), A2), '1M+1A')],
    **tfig([('推力 / N', ['10', '20', '35', '28']), ('觀察', ['靜止', '靜止', '剛開始移動', '以恆速移動'])],
           [('push / N', ['10', '20', '35', '28']), ('observation', ['at rest', 'at rest', 'just starts', 'constant velocity'])], cw=[1.4, 1.4, 2.4, 2.8], hw=2.2)))

# FQ2 易：跳傘 v–t 圖（定性）
g2 = graph(45, 5, 0, 60, 10, TS, VT, lines=[curve(sky, 0, 30, 30), curve(sky, 30, 45, 30)], kx=1, ky=1)
g2 = addtxt(g2, [(18, sky(18), 'B', 'above'), (30, sky(30), 'C', 'above right'), (36, sky(36), 'D', 'above'), (45, sky(45), 'E', 'above')], 5, 10)
Q.append(sq(T, 1,
    r'下圖顯示一名跳傘員由靜止跳出飛機後的速度–時間線圖（取向下為正）。他在 C 點打開降落傘。',
    r'The graph shows the velocity–time graph of a skydiver who jumps from an aircraft from rest (downwards positive). He opens his parachute at point C.',
    [P(2, 3, r'解釋為何跳傘員由 $t=0$ 至 B 期間的加速度逐漸減小。', r'Explain why the acceleration of the skydiver decreases from $t=0$ to B.',
       r'速率增加，空氣阻力隨之增加 \quad 1\\合力 $=W-R$ 減小，所以加速度減小 \quad 1', r'As the speed increases, the air resistance increases \quad 1\\The net force $W-R$ decreases, so the acceleration decreases \quad 1', '1+1'),
     P(1, 1, r'比較 B 至 C 期間空氣阻力與跳傘員重量的大小。', r'Compare the air resistance with the weight of the skydiver from B to C.', r'兩者相等（終端速度）。 \quad 1', r'They are equal (terminal velocity). \quad 1', '1'),
     P(1, 1, r'寫出 C 至 D 期間作用於跳傘員的合力的方向。', r'State the direction of the net force on the skydiver from C to D.', r'向上。 \quad 1', r'Upwards. \quad 1', '1')],
    fig=g2))

# FQ3 易：汽車恆速
m, Fd, F2 = 1200, 2400, 3000
Q.append(sq(T, 1,
    r'一部 1200 kg 的汽車在水平直路上以恆速行駛，引擎的驅動力為 2400 N，如圖所示（$f$ 為總阻力）。',
    r'A 1200 kg car travels at constant velocity on a straight level road. The driving force of the engine is 2400 N, as shown ($f$ is the total resistive force).',
    [P(1, 1, r'寫出總阻力 $f$ 的大小。', r'State the magnitude of the total resistive force $f$.', r'2400 N \quad 1A', r'2400 N \quad 1A', '1A'),
     P(1, 2, r'一名同學說：「汽車以恆速行駛，所以不需要驅動力。」指出這說法的錯誤。', r'A classmate says, “The car moves at constant velocity, so no driving force is needed.” Point out the mistake.',
       r'恆速只表示合力為零；汽車受阻力，需要驅動力與阻力平衡，否則汽車會減速。 \quad 1', r'Constant velocity only means the net force is zero; the car experiences resistance, so a driving force is needed to balance it, otherwise the car would slow down. \quad 1', '1'),
     P(2, 2, r'司機把驅動力增至 3000 N。求汽車在該刻的加速度。', r'The driver increases the driving force to 3000 N. Find the acceleration of the car at that instant.',
       r'$a=\dfrac{3000-2400}{1200}$ \quad 1M\\$=0.50$ %s \quad 1A' % A2, r'$a=\dfrac{3000-2400}{1200}$ \quad 1M\\$=0.50$ %s \quad 1A' % A2, '1M+1A'),
     P(1, 2, r'驅動力保持 3000 N。解釋為何汽車的加速度其後逐漸減小。', r'The driving force stays at 3000 N. Explain why the acceleration of the car then gradually decreases.',
       r'速率增加令空氣阻力增加，合力減小，所以加速度減小（直至合力為零，汽車再以較高的恆速行駛）。 \quad 1', r'The speed increases, so the air resistance increases and the net force decreases; hence the acceleration decreases (until the net force is zero and the car moves at a higher constant speed). \quad 1', '1')],
    fig_zh=fbox('汽車', left='$f$', right='2400 N'), fig_en=fbox('car', left='$f$', right='2400 N')))

# FQ4 中：咖啡濾紙
ts4 = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]
vs4 = [0, 0.55, 0.85, 1.00, 1.06, 1.08, 1.08, 1.08]
m = 0.0015
Rt = m * G
R4 = m * (G - 4.0)
Q.append(sq(T, 2,
    r'一名學生用運動感應器記錄一張 $1.5$ g 的咖啡濾紙由靜止豎直落下的速率 $v$，結果如下表。%s' % GZ,
    r'A student uses a motion sensor to record the speed $v$ of a $1.5$ g coffee filter falling vertically from rest. The results are shown in the table.%s' % GE,
    [P(1, 1, r'寫出濾紙的終端速度。', r'State the terminal velocity of the filter.', r'$1.08$ %s \quad 1A' % MS, r'$1.08$ %s \quad 1A' % MS, '1A'),
     P(1, 1, r'求濾紙以終端速度下降時所受的空氣阻力。', r'Find the air resistance on the filter when it falls at terminal velocity.',
       r'$R=mg=0.0015\times9.81=%s$ N \quad 1A' % sf(Rt), r'$R=mg=0.0015\times9.81=%s$ N \quad 1A' % sf(Rt), '1A'),
     P(2, 2, r'在某一刻，濾紙的加速度為 $4.0$ %s。求該刻濾紙所受的空氣阻力。' % A2, r'At a certain instant the acceleration of the filter is $4.0$ %s. Find the air resistance on the filter at that instant.' % A2,
       r'$mg-R=ma$ \quad 1M\\$R=0.0015(9.81-4.0)=%s$ N \quad 1A' % sf(R4), r'$mg-R=ma$ \quad 1M\\$R=0.0015(9.81-4.0)=%s$ N \quad 1A' % sf(R4), '1M+1A'),
     P(2, 3, r'學生把兩張相同的濾紙疊在一起（形狀不變），重做實驗。預測終端速度會怎樣改變，並解釋。', r'The student stacks two identical filters together (same shape) and repeats the experiment. Predict how the terminal velocity changes, and explain.',
       r'終端速度增加。 \quad 1\\重量加倍，要更大的空氣阻力才可平衡重量；空氣阻力隨速率增加，所以要達到較高的速率才有 $R=mg$。 \quad 1',
       r'The terminal velocity increases. \quad 1\\The weight is doubled, so a larger air resistance is needed to balance it; since the air resistance increases with speed, a higher speed must be reached before $R=mg$. \quad 1', '1+1')],
    **tfig([('$t$ / s', ['%.1f' % x for x in ts4]), (MS.join(['$v$ / ', '']), ['%.2f' % x if x else '0' for x in vs4])],
           [('$t$ / s', ['%.1f' % x for x in ts4]), (MS.join(['$v$ / ', '']), ['%.2f' % x if x else '0' for x in vs4])], cw=0.95, hw=2.0)))

# FQ5 中：72 kg 跳傘員數值
m, R1, R2 = 72, 540, 1800
a1 = G - R1 / m
W = m * G
a2 = (R2 - W) / m
g5 = graph(45, 5, 0, 60, 10, TS, VT, lines=[curve(sky, 0, 30, 30), curve(sky, 30, 45, 30)], kx=1, ky=1)
Q.append(sq(T, 2,
    r'一名 72 kg 的跳傘員（連裝備）由靜止跳出飛機，他的速度–時間線圖如下（取向下為正）。他在 $t=30$ s 時打開降落傘。%s' % GZ,
    r'A 72 kg skydiver (with equipment) jumps from an aircraft from rest. His velocity–time graph is shown below (downwards positive). He opens his parachute at $t=30$ s.%s' % GE,
    [P(1, 2, r'寫出跳傘員在 $t=0$ 時的加速度，並解釋。', r'State the acceleration of the skydiver at $t=0$ and explain.',
       r'$9.81$ %s（$g$），因為 $t=0$ 時速率為零，沒有空氣阻力，只受重量。 \quad 1' % A2, r'$9.81$ %s ($g$), because at $t=0$ the speed is zero, so there is no air resistance and only the weight acts. \quad 1' % A2, '1'),
     P(2, 2, r'某時刻跳傘員所受的空氣阻力為 540 N。求該刻他的加速度。', r'At a certain instant the air resistance on the skydiver is 540 N. Find his acceleration at that instant.',
       r'$mg-R=ma$ \quad 1M\\$a=9.81-\dfrac{540}{72}=%s$ %s，向下 \quad 1A' % (sf(a1), A2), r'$mg-R=ma$ \quad 1M\\$a=9.81-\dfrac{540}{72}=%s$ %s downwards \quad 1A' % (sf(a1), A2), '1M+1A'),
     P(2, 2, r'打開降落傘後的一刻，空氣阻力為 1800 N。求該刻跳傘員加速度的大小和方向。', r'Just after the parachute opens, the air resistance is 1800 N. Find the magnitude and direction of the skydiver’s acceleration at that instant.',
       r'$R-mg=ma\Rightarrow a=\dfrac{1800-%s}{72}$ \quad 1M\\$=%s$ %s，向上 \quad 1A' % (sf(W), sf(a2), A2), r'$R-mg=ma\Rightarrow a=\dfrac{1800-%s}{72}$ \quad 1M\\$=%s$ %s upwards \quad 1A' % (sf(W), sf(a2), A2), '1M+1A')],
    fig=g5))

# FQ6 中：木塊滑行表
ts6, vs6 = [0, 0.2, 0.4, 0.6], [1.80, 1.44, 1.08, 0.72]
m = 0.50
d = (1.80 - 0.72) / 0.6
f6 = m * d
tst = 0.72 / d
ds = 1.80 ** 2 / (2 * d)
Q.append(sq(T, 2,
    r'一個 $0.50$ kg 的木塊被推出後，在水平實驗桌上滑行。一名學生用運動感應器量得木塊在不同時刻的速率 $v$，如下表。假設摩擦力恆定。',
    r'A $0.50$ kg wooden block slides on a horizontal bench after being pushed. A student uses a motion sensor to measure the speed $v$ of the block at different times, as shown in the table. Assume the friction is constant.',
    [P(2, 2, r'求木塊的減速度。', r'Find the deceleration of the block.',
       r'$a=\dfrac{0.72-1.80}{0.6}$ \quad 1M\\減速度 $=%s$ %s \quad 1A' % (sf(d, 2), A2), r'$a=\dfrac{0.72-1.80}{0.6}$ \quad 1M\\Deceleration $=%s$ %s \quad 1A' % (sf(d, 2), A2), '1M+1A'),
     P(1, 1, r'求桌面對木塊的摩擦力。', r'Find the friction from the bench on the block.', r'$f=0.50\times%s=%s$ N \quad 1A' % (sf(d, 2), sf(f6, 2)), r'$f=0.50\times%s=%s$ N \quad 1A' % (sf(d, 2), sf(f6, 2)), '1A'),
     P(2, 3, r'求木塊由 $t=0$ 至停下共滑行的距離。', r'Find the total distance slid by the block from $t=0$ until it stops.',
       r'$0=1.80^2-2(%s)s$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(d, 2), sf(ds, 2)), r'$0=1.80^2-2(%s)s$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(d, 2), sf(ds, 2)), '1M+1A')],
    **tfig([('$t$ / s', ['%.1f' % x for x in ts6]), (MS.join(['$v$ / ', '']), ['%.2f' % x for x in vs6])],
           [('$t$ / s', ['%.1f' % x for x in ts6]), (MS.join(['$v$ / ', '']), ['%.2f' % x for x in vs6])], cw=1.2, hw=2.2)))

# FQ7 中：R = 2.0 v^2 求最高速率
m, Fd, k = 1400, 2800, 2.0
vmax = math.sqrt(Fd / k)
a20 = (Fd - k * 20 ** 2) / m
Q.append(sq(T, 2,
    r'一部 1400 kg 的汽車在水平直路上行駛，引擎的驅動力恆為 2800 N。汽車所受的空氣阻力 $R=2.0v^2$（$R$ 以 N 為單位，$v$ 以 %s 為單位），其他阻力可略去不計。' % MS,
    r'A 1400 kg car travels on a straight level road with a constant driving force of 2800 N. The air resistance on the car is $R=2.0v^2$ ($R$ in N, $v$ in %s); other resistances are negligible.' % MS,
    [P(2, 2, r'求汽車的最高速率。', r'Find the top speed of the car.',
       r'最高速率時 $2.0v^2=2800$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vmax), MS), r'At top speed $2.0v^2=2800$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vmax), MS), '1M+1A'),
     P(2, 2, r'求汽車速率為 20 %s 時的加速度。' % MS, r'Find the acceleration of the car when its speed is 20 %s.' % MS,
       r'$R=2.0\times20^2=800$ N \quad 1M\\$a=\dfrac{2800-800}{1400}=%s$ %s \quad 1A' % (sf(a20), A2), r'$R=2.0\times20^2=800$ N \quad 1M\\$a=\dfrac{2800-800}{1400}=%s$ %s \quad 1A' % (sf(a20), A2), '1M+1A'),
     P(1, 2, r'描述汽車由靜止開始的速度–時間線圖的形狀，並說明線圖的斜率如何變化。', r'Describe the shape of the velocity–time graph of the car starting from rest, and state how its slope changes.',
       r'曲線由原點開始向上，斜率（加速度）逐漸減小，最後趨向水平線 $v=%s$ %s。 \quad 1' % (sf(vmax), MS), r'A curve rising from the origin whose slope (acceleration) gradually decreases, finally levelling off at $v=%s$ %s. \quad 1' % (sf(vmax), MS), '1')]))

# FQ8 中：羽毛與硬幣
mf, vf, mc_, Rc = 0.0040, 0.80, 0.0080, 0.020
ac = G - Rc / mc_
Q.append(sq(T, 2,
    r'一名老師在課室內把一根 $0.0040$ kg 的羽毛和一枚 $0.0080$ kg 的硬幣由同一高度同時由靜止放開。%s' % GZ,
    r'In a classroom, a teacher releases a $0.0040$ kg feather and a $0.0080$ kg coin from rest from the same height at the same time.%s' % GE,
    [P(2, 3, r'解釋為何羽毛很快便達到一個很低的終端速度。', r'Explain why the feather quickly reaches a very low terminal velocity.',
       r'羽毛的表面積大而重量小 \quad 1\\在很低的速率下，空氣阻力已增至等於其重量，合力為零，此後以恆速下降 \quad 1', r'The feather has a large surface area but a small weight \quad 1\\At a very low speed the air resistance already equals its weight, the net force becomes zero and it then falls at constant speed \quad 1', '1+1'),
     P(1, 1, r'羽毛以 $0.80$ %s 的終端速度下降。求此時羽毛所受的空氣阻力。' % MS, r'The feather falls at a terminal velocity of $0.80$ %s. Find the air resistance on it.' % MS,
       r'$R=mg=0.0040\times9.81=%s$ N \quad 1A' % sf(mf * G), r'$R=mg=0.0040\times9.81=%s$ N \quad 1A' % sf(mf * G), '1A'),
     P(2, 2, r'某時刻硬幣所受的空氣阻力為 $0.020$ N。求該刻硬幣的加速度。', r'At a certain instant the air resistance on the coin is $0.020$ N. Find the acceleration of the coin at that instant.',
       r'$a=\dfrac{mg-R}{m}=9.81-\dfrac{0.020}{0.0080}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(ac), A2), r'$a=\dfrac{mg-R}{m}=9.81-\dfrac{0.020}{0.0080}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(ac), A2), '1M+1A'),
     P(1, 2, r'若在抽走空氣的長管內重做實驗，預測結果並解釋。', r'Predict the result if the experiment is repeated in a long tube with the air pumped out, and explain.',
       r'兩者同時到達管底：沒有空氣阻力，兩者都只受重量，加速度都是 $g$。 \quad 1', r'Both reach the bottom together: with no air resistance, each is acted on by its weight only, so both accelerate at $g$. \quad 1', '1')]))

# FQ9 難：跳傘全程 v–t 圖
m = 85
W = m * G
g9b = graph(60, 5, 0, 60, 10, TS, VT, lines=[curve(sky, 0, 30, 30), curve(sky, 30, 56, 40), [(56, sky(56)), (56, 0)]], kx=1, ky=1)
Q.append(sq(T, 3,
    r'一名 85 kg 的跳傘員（連裝備）由靜止跳出飛機。下圖是他的速度–時間線圖（取向下為正）。他在 $t=30$ s 時打開降落傘，在 $t=56$ s 時着陸。%s' % GZ,
    r'An 85 kg skydiver (with equipment) jumps from an aircraft from rest. The graph shows his velocity–time graph (downwards positive). He opens his parachute at $t=30$ s and lands at $t=56$ s.%s' % GE,
    [P(1, 1, r'求 $t=20$ s 時跳傘員所受的空氣阻力。', r'Find the air resistance on the skydiver at $t=20$ s.', r'終端速度，$R=mg=85\times9.81=%s$ N \quad 1A' % sf(W), r'Terminal velocity, $R=mg=85\times9.81=%s$ N \quad 1A' % sf(W), '1A'),
     P(2, 2, r'線圖在 $t=0$ 時的斜率應是多少？解釋你的答案。', r'What should the slope of the graph be at $t=0$? Explain your answer.',
       r'$9.81$ %s \quad 1A\\$t=0$ 時速率為零，空氣阻力為零，只受重量，$a=g$ \quad 1' % A2, r'$9.81$ %s \quad 1A\\At $t=0$ the speed is zero, so the air resistance is zero; only the weight acts and $a=g$ \quad 1' % A2, '1A+1'),
     P(2, 3, r'一名同學說：「$t=50$ s 時跳傘員的速率比 $t=20$ s 時小得多，所以空氣阻力也較小。」指出這說法是否正確，並解釋。', r'A classmate says, “At $t=50$ s the speed is much lower than at $t=20$ s, so the air resistance is also smaller.” State whether this is correct and explain.',
       r'不正確。 \quad 1\\兩個時刻跳傘員都以恆速下降，合力為零，空氣阻力都等於重量 %s N（開傘後面積大，在較低速率已產生同樣大的阻力）。 \quad 1' % sf(W),
       r'Not correct. \quad 1\\At both instants he falls at constant speed, so the net force is zero and the air resistance equals his weight, %s N, in both cases (the open parachute produces the same resistance at a lower speed). \quad 1' % sf(W), '1+1'),
     P(2, 3, r'描述並解釋跳傘員在 $t=30$ s 至 $t=35$ s 期間速率的變化。', r'Describe and explain how the skydiver’s speed changes from $t=30$ s to $t=35$ s.',
       r'打開降落傘令空氣阻力突然大於重量，合力向上，跳傘員減速 \quad 1\\速率減小令空氣阻力減小，減速度逐漸減小，直至空氣阻力再等於重量，達到新的（較低的）終端速度 \quad 1',
       r'Opening the parachute makes the air resistance suddenly greater than the weight; the net force is upwards and he slows down \quad 1\\As the speed falls the air resistance decreases, so the deceleration decreases until the air resistance again equals the weight and a new (lower) terminal velocity is reached \quad 1', '1+1')],
    fig=g9b))

# FQ10 難：貨車剎車，箱子靜摩擦力
m, fmax, v = 300, 1350, 24.0
amax = fmax / m
smin = v ** 2 / (2 * amax)
Q.append(sq(T, 3,
    r'一個 300 kg 的木箱沒有綁緊，放在貨車的水平車斗上。車斗對木箱的最大靜摩擦力為 1350 N。貨車在水平直路上向前行駛。',
    r'An unfastened 300 kg crate sits on the horizontal flat bed of a lorry. The maximum static friction from the bed on the crate is 1350 N. The lorry travels forwards on a straight level road.',
    [P(1, 1, r'貨車剎車減速而木箱沒有滑動時，車斗對木箱的摩擦力的方向是怎樣的？', r'When the lorry brakes and the crate does not slide, what is the direction of the friction from the bed on the crate?',
       r'向後（與貨車的行駛方向相反）。 \quad 1', r'Backwards (opposite to the direction of travel). \quad 1', '1'),
     P(2, 2, r'求貨車的最大減速度，使木箱不會在車斗上滑動。', r'Find the maximum deceleration of the lorry for which the crate does not slide on the bed.',
       r'$f_{\max}=ma_{\max}$ \quad 1M\\$a_{\max}=\dfrac{1350}{300}=%s$ %s \quad 1A' % (sf(amax, 2), A2), r'$f_{\max}=ma_{\max}$ \quad 1M\\$a_{\max}=\dfrac{1350}{300}=%s$ %s \quad 1A' % (sf(amax, 2), A2), '1M+1A'),
     P(2, 2, r'貨車以 24 %s 行駛。求木箱不滑動時，貨車停下所需的最短距離。' % MS, r'The lorry travels at 24 %s. Find the minimum stopping distance of the lorry for which the crate does not slide.' % MS,
       r'$0=24^2-2(%s)s$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(amax, 2), sf(smin, 2)), r'$0=24^2-2(%s)s$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(amax, 2), sf(smin, 2)), '1M+1A'),
     P(1, 2, r'若司機以更大的減速度剎車，木箱會怎樣？用慣性解釋。', r'What happens to the crate if the driver brakes with a greater deceleration? Explain using inertia.',
       r'摩擦力不足以令木箱與貨車一起減速；木箱由於慣性傾向保持原來的速度，相對車斗向前滑。 \quad 1', r'The friction is not enough to slow the crate down with the lorry; by inertia the crate tends to keep its original velocity, so it slides forwards relative to the bed. \quad 1', '1')]))

# =====================================================================
#                       摩擦力與終端速度  S（7）
# =====================================================================
def SF(diff, marks, lines, zh, en, az, ae, **kw):
    Q.append(s(T, diff, marks, lines, zh, en, az, ae, **kw))


SF(1, 2, 2, r'一個空投物資箱連降落傘的總質量為 150 kg，正以終端速度豎直下降。求物資箱（連降落傘）所受的空氣阻力。%s' % GZ,
   r'An air-dropped supply crate with its parachute has a total mass of 150 kg and is falling vertically at terminal velocity. Find the air resistance on the crate (with its parachute).%s' % GE,
   r'終端速度 $\Rightarrow R=mg$ \quad 1M\\$R=150\times9.81=%s$ N \quad 1A' % sf(150 * G), r'Terminal velocity $\Rightarrow R=mg$ \quad 1M\\$R=150\times9.81=%s$ N \quad 1A' % sf(150 * G))
SF(1, 2, 2, r'一個 $2.5$ kg 的木塊在水平桌面上滑行，水平方向只受 $4.0$ N 的摩擦力。求木塊減速度的大小。',
   r'A $2.5$ kg block slides on a horizontal table, acted on horizontally by a friction of $4.0$ N only. Find the magnitude of its deceleration.',
   r'$a=\dfrac{4.0}{2.5}$ \quad 1M\\$=1.6$ %s \quad 1A' % A2, r'$a=\dfrac{4.0}{2.5}$ \quad 1M\\$=1.6$ %s \quad 1A' % A2)
SF(2, 2, 3, r'一個 $0.15$ kg 的球在空氣中豎直下墜。某時刻它的加速度為 $6.5$ %s（向下）。求該刻球所受的空氣阻力。%s' % (A2, GZ),
   r'A $0.15$ kg ball falls vertically through air. At a certain instant its acceleration is $6.5$ %s downwards. Find the air resistance on the ball at that instant.%s' % (A2, GE),
   r'$mg-R=ma$ \quad 1M\\$R=0.15(9.81-6.5)=%s$ N \quad 1A' % sf(0.15 * (G - 6.5)), r'$mg-R=ma$ \quad 1M\\$R=0.15(9.81-6.5)=%s$ N \quad 1A' % sf(0.15 * (G - 6.5)))
a = 1.5 ** 2 / (2 * 0.75)
SF(2, 3, 3, r'一本 $0.40$ kg 的書以 $1.5$ %s 在水平桌面上開始滑行，滑行 $0.75$ m 後停下。求桌面對書的摩擦力（假設恆定）。' % MS,
   r'A $0.40$ kg book starts sliding across a horizontal table at $1.5$ %s and stops after $0.75$ m. Find the friction from the table on the book (assumed constant).' % MS,
   r'$0=1.5^2-2a(0.75)$ \quad 1M\\$a=%s$ %s \quad 1A\\$f=0.40\times%s=%s$ N \quad 1A' % (sf(a, 2), A2, sf(a, 2), sf(0.4 * a, 2)), r'$0=1.5^2-2a(0.75)$ \quad 1M\\$a=%s$ %s \quad 1A\\$f=0.40\times%s=%s$ N \quad 1A' % (sf(a, 2), A2, sf(a, 2), sf(0.4 * a, 2)))
SF(2, 2, 3, r'一部 1000 kg 的汽車在水平直路上關掉引擎滑行，速率在 $4.0$ s 內由 20 %s 均勻減至 18 %s。求汽車所受的總阻力。' % (MS, MS),
   r'A 1000 kg car coasts with its engine off on a straight level road. Its speed decreases uniformly from 20 %s to 18 %s in $4.0$ s. Find the total resistive force on the car.' % (MS, MS),
   r'$a=\dfrac{18-20}{4.0}=-0.50$ %s \quad 1M\\$f=1000\times0.50=500$ N \quad 1A' % A2, r'$a=\dfrac{18-20}{4.0}=-0.50$ %s \quad 1M\\$f=1000\times0.50=500$ N \quad 1A' % A2)
a = G * (1 - (4.0 / 8.0) ** 2)
SF(3, 3, 4, r'一個 $0.050$ kg 的球在空氣中由靜止下墜，空氣阻力與速率的平方成正比，球的終端速度為 $8.0$ %s。求球的速率為 $4.0$ %s 時的加速度。%s' % (MS, MS, GZ),
   r'A $0.050$ kg ball falls from rest through air. The air resistance is proportional to the square of its speed, and its terminal velocity is $8.0$ %s. Find the acceleration of the ball when its speed is $4.0$ %s.%s' % (MS, MS, GE),
   r'終端速度時 $R=mg$；$v$ 減半，$R=\dfrac{mg}{4}$ \quad 1M\\$a=\dfrac{mg-mg/4}{m}=0.75g$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a), A2), r'At terminal velocity $R=mg$; at half the speed $R=\dfrac{mg}{4}$ \quad 1M\\$a=\dfrac{mg-mg/4}{m}=0.75g$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a), A2))
F7 = 2000 * (40 / 30) ** 2
SF(3, 3, 4, r'一部汽車在水平直路上行駛，所受的阻力與速率的平方成正比（其他阻力可略去不計）。驅動力為 2000 N 時，汽車的最高速率為 30 %s。若要汽車的最高速率達到 40 %s，驅動力要多大？' % (MS, MS),
   r'A car travels on a straight level road. The resistive force on it is proportional to the square of its speed (other resistances negligible). With a driving force of 2000 N its top speed is 30 %s. What driving force is needed for a top speed of 40 %s?' % (MS, MS),
   r'最高速率時驅動力 $=$ 阻力 $\propto v^2$ \quad 1M\\$F=2000\times\left(\dfrac{40}{30}\right)^2$ \quad 1M\\$=%s$ N \quad 1A' % sf(F7), r'At top speed driving force $=$ resistance $\propto v^2$ \quad 1M\\$F=2000\times\left(\dfrac{40}{30}\right)^2$ \quad 1M\\$=%s$ N \quad 1A' % sf(F7))


# =====================================================================
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
            assert q['answer'] in 'ABCD'
    from collections import Counter
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('fric', 'MC'): 17, ('fric', 'SQ'): 10, ('fric', 'S'): 7,
                           ('lift', 'MC'): 17, ('lift', 'SQ'): 10, ('lift', 'S'): 7,
                           ('n2', 'MC'): 16, ('n2', 'SQ'): 10, ('n2', 'S'): 6}), cnt
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k, v in q.items():
            if isinstance(v, str) and not k.startswith('fig'):
                assert '<br>' not in v and "\\'" not in v, (k, v[:40])
    d = Counter(q['diff'] for q in Q)
    assert len(Q) == 100 and 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    return d, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_STATS = _selfcheck()

if __name__ == '__main__':
    print(_STATS)
    print('fig:', sum(1 for q in Q if 'fig' in q or 'fig_zh' in q))
