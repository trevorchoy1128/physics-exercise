# B6 新題（批次 B6-b5）：功、動能、效率 —— 以圖像題為主（F–s 圖面積、能量–高度圖、能量流程圖）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math

TOPICS = {'work': {'zh': '功', 'en': 'Work done'},
          'ke': {'zh': '動能', 'en': 'Kinetic energy'},
          'eff': {'zh': '效率', 'en': 'Efficiency'}}
T = 'work'
G = 9.81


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
    neg = x < 0
    x = abs(x)
    e = math.floor(math.log10(x))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s%s\times10^{%d}' % ('-' if neg else '', m, e)


def g(x):
    """簡單數字（去尾 0）。"""
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def ok(a, b, tol=1e-6):
    assert abs(a - b) <= tol * max(1, abs(b)), (a, b)


MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'
GG = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r' (Take $g=9.81$ m s$^{-2}$.)'


def tr(L, x):
    return (x[0] if L == 'zh' else x[1]) if isinstance(x, tuple) else x


# ---------------- 圖：方格線圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
SQ = 0.5   # 每格邊長（cm），方格必為正方形
FL = r'$F$ / N'
SL = r'$s$ / m'


def graph_in(L, xmax, ymin, ymax, xs, ys, lines=(), xlab=SL, ylab=FL, xl=1, yl=1, marks=(), extra=None, sc=SQ,
             grid=True, fills=()):
    """方格線圖。xs、ys：每格代表的數值；xl、yl：每幾格標一個數字。lines：[(pts, 樣式)]；fills：[pts]（灰色面積）。"""
    X = lambda v: v / xs * sc
    Y = lambda v: v / ys * sc
    nx, nt, nb = int(round(xmax / xs)), int(round(ymax / ys)), int(round(-ymin / ys))
    W, Yt, Yb = nx * sc, nt * sc, -nb * sc
    b = ''
    for pts in fills:
        b += r'\fill[gray!30] %s -- cycle;' % ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts)
    if grid:
        b += r'\draw[gray!45,line width=0.3pt] (0,%.3f) grid[step=%.3f] (%.3f,%.3f);' % (Yb, sc, W, Yt)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (W + 0.5, tr(L, xlab))
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,%.3f) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (Yb, Yt + 0.5, tr(L, ylab))
    dec = lambda st: len(g(st).split('.')[1]) if '.' in g(st) else 0
    dx, dy = dec(xs * xl), dec(ys * yl)
    for j in range(-nb, nt + 1):
        if j != 0 and j % yl == 0:
            b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {$%s$};' % (j * sc, '%.*f' % (dy, j * ys))
    for i in range(1, nx + 1):
        if i % xl == 0:
            b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {$%s$};' % (i * sc, Yb, '%.*f' % (dx, i * xs))
    b += r'\node[below left,inner sep=1.5pt,font=\footnotesize] at (0,0) {0};' if nb == 0 else r'\node[left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    for ln in lines:
        pts, sty = ln if isinstance(ln, tuple) else (ln, 'very thick')
        b += r'\draw[%s] %s;' % (sty, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts))
    for x, y, t, anc in marks:
        b += r'\fill (%.3f,%.3f) circle (1.8pt); \node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (X(x), Y(y), anc, X(x), Y(y), tr(L, t))
    if extra:
        b += extra(X, Y, L)
    return b


def graph(L, *a, **k):
    return PIC + graph_in(L, *a, **k) + END


def gfig(*a, **k):
    return {'fig_zh': graph('zh', *a, **k), 'fig_en': graph('en', *a, **k)}


def fpts(f, a, b, n=40):
    return [(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)]


def sketch(L, xlab, ylab, lines, marks=(), xt=(), yt=(), W=5.0, H=3.2, marks2=False):
    """示意線圖（無方格），lines 用真實座標已縮放到 0–W、0–H。xt/yt：[(位置, 文字)] 軸上刻度。"""
    b = PIC
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.2f,0) node[right,inner sep=2pt] {%s};' % (W + 0.4, tr(L, xlab))
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.2f) node[above,inner sep=2pt] {%s};' % (H + 0.4, tr(L, ylab))
    b += r'\node[below left,inner sep=1.5pt,font=\footnotesize] at (0,0) {0};'
    for ln in lines:
        pts, sty = ln if isinstance(ln, tuple) else (ln, 'very thick')
        b += r'\draw[%s] %s;' % (sty, ' -- '.join('(%.3f,%.3f)' % p for p in pts))
    for x, t in xt:
        b += r'\draw (%.3f,0) -- (%.3f,-0.08); \node[below,inner sep=2pt,font=\footnotesize] at (%.3f,-0.05) {%s};' % (x, x, x, tr(L, t))
    for y, t in yt:
        b += r'\draw (0,%.3f) -- (-0.08,%.3f); \node[left,inner sep=2pt,font=\footnotesize] at (-0.05,%.3f) {%s};' % (y, y, y, tr(L, t))
    for m in marks:
        b += m if isinstance(m, str) else tr(L, m)
    if marks2:   # 縱軸斷開記號
        b += r'\fill[white] (-0.12,0.12) rectangle (0.12,0.26); \draw (-0.12,0.08) -- (0.12,0.16) (-0.12,0.22) -- (0.12,0.30);'
    return b + END


# ---------------- 圖：選項小圖 ----------------
PW, PH, PG = 2.3, 1.5, 3.4
ABCD = ['A', 'B', 'C', 'D']


def nf(f, n=30):
    return [(i / n, f(i / n)) for i in range(n + 1)]


def panels(L, pans):
    b = PIC
    for k, p in enumerate(pans):
        x0 = k * PG
        b += r'\draw[thick,-{Stealth[length=1.6mm]}] (%.2f,0) -- (%.2f,0) node[right,inner sep=1.5pt,font=\footnotesize] {%s};' % (x0, x0 + PW + 0.25, tr(L, p.get('x', '$v$')))
        b += r'\draw[thick,-{Stealth[length=1.6mm]}] (%.2f,0) -- (%.2f,%.2f) node[above,inner sep=1.5pt,font=\footnotesize] {%s};' % (x0, x0, PH + 0.25, tr(L, p['y']))
        b += r'\node[left,inner sep=1.5pt,font=\footnotesize] at (%.2f,0) {0};' % x0
        for ln in p['lines']:
            pts, sty = ln if isinstance(ln, tuple) else (ln, 'very thick')
            b += r'\draw[%s] %s;' % (sty, ' -- '.join('(%.3f,%.3f)' % (x0 + PW * x, PH * y) for x, y in pts))
        b += r'\node[font=\bfseries] at (%.2f,-0.5) {%s};' % (x0 + PW / 2, 'ABCD'[k])
    return b + END


def pfig(pans):
    return {'fig_zh': panels('zh', pans), 'fig_en': panels('en', pans)}


UP = [(0, 0), (1, 0.85)]
FLAT = [(0, 0.55), (1, 0.55)]
DOWN = [(0, 0.85), (1, 0)]
CUP = nf(lambda x: 0.85 * x * x)
CDN = nf(lambda x: 0.85 * (1 - (1 - x) ** 2))
SQRT = nf(lambda x: 0.85 * math.sqrt(x))
CDROP = nf(lambda x: 0.85 * (1 - x) ** 2)
CDROP2 = nf(lambda x: 0.85 * (1 - x * x))


# ---------------- 圖：能量流程圖 ----------------
def flow(L, box, inp, outs, bw=2.3, gap=0.85, lw=3.2):
    """能量流程圖：左邊一個輸入箭咀，方框，右邊多個輸出箭咀（由上至下）。
    box/inp/outs 的文字可為 (中, 英)。"""
    n = len(outs)
    H = max(1.1, gap * n + 0.3)
    b = PIC + r'\draw[thick] (0,%.3f) rectangle (%.3f,%.3f);' % (-H / 2, bw, H / 2)
    b += r'\node[align=center,text width=%.2fcm] at (%.3f,0) {%s};' % (bw - 0.2, bw / 2, tr(L, box))
    b += r'\draw[line width=1.2pt,-{Stealth[length=3mm]}] (%.3f,0) -- (0,0);' % (-lw)
    b += r'\node[above,align=center,inner sep=3pt,font=\footnotesize] at (%.3f,0) {%s};' % (-lw / 2, tr(L, inp))
    for i, t in enumerate(outs):
        y = (n - 1) / 2 * gap - i * gap
        b += r'\draw[line width=1.2pt,-{Stealth[length=3mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (bw, y, bw + 1.3, y)
        b += r'\node[right,align=left,inner sep=3pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (bw + 1.3, y, tr(L, t))
    return b + END


def ffig(*a, **k):
    return {'fig_zh': flow('zh', *a, **k), 'fig_en': flow('en', *a, **k)}


def chain(L, inp, boxes, losses, final, bw=1.9, step=3.6):
    """多級能量流程圖：輸入 → 方框1 → 方框2 → … → 輸出；每個方框向下有一個損失箭咀。"""
    boxes = [(x[0].replace('%', r'\%'), x[1].replace('%', r'\%')) for x in boxes]
    b = PIC
    b += r'\draw[line width=1.2pt,-{Stealth[length=3mm]}] (-2.0,0) -- (0,0);'
    b += r'\node[above,align=center,inner sep=3pt,font=\footnotesize] at (-1.0,0) {%s};' % tr(L, inp)
    for i, bx in enumerate(boxes):
        x = i * step
        b += r'\draw[thick] (%.3f,-0.5) rectangle (%.3f,0.5);' % (x, x + bw)
        b += r'\node[align=center,text width=%.2fcm,font=\footnotesize] at (%.3f,0) {%s};' % (bw - 0.1, x + bw / 2, tr(L, bx))
        b += r'\draw[line width=1.2pt,-{Stealth[length=3mm]}] (%.3f,-0.5) -- (%.3f,-1.4);' % (x + bw / 2, x + bw / 2)
        b += r'\node[below,align=center,inner sep=2pt,font=\footnotesize] at (%.3f,-1.4) {%s};' % (x + bw / 2, tr(L, losses[i]))
        nx = (i + 1) * step if i + 1 < len(boxes) else x + bw + 1.7
        b += r'\draw[line width=1.2pt,-{Stealth[length=3mm]}] (%.3f,0) -- (%.3f,0);' % (x + bw, nx)
        if i + 1 == len(boxes):
            b += r'\node[right,align=left,inner sep=3pt,font=\footnotesize] at (%.3f,0) {%s};' % (nx, tr(L, final))
    return b + END


def cfig(*a, **k):
    return {'fig_zh': chain('zh', *a, **k), 'fig_en': chain('en', *a, **k)}


# ---------------- 圖：表格 ----------------
def table(L, rows, cw=1.3, hw=2.6, rh=0.62):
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, tr(L, h))
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, tr(L, v))
    return b + END


def tfig(rows, **k):
    return {'fig_zh': table('zh', rows, **k), 'fig_en': table('en', rows, **k)}


# ---------------- 圖：情境 ----------------
def crate_rope(L, ang, Flab, slab=None, fric=False):
    """水平地面上的木箱，繩與水平成 ang 角拉動。"""
    r = math.radians(ang)
    b = PIC + r'\draw[thick] (-0.5,0) -- (7.0,0);' + ''.join(
        r'\draw[gray] (%.2f,-0.2) -- (%.2f,0);' % (x / 4 - 0.5, x / 4 - 0.3) for x in range(1, 30))
    b += r'\draw[thick,fill=gray!15] (1.0,0) rectangle (2.6,1.2);'
    x0, y0 = 2.6, 0.6
    x1, y1 = x0 + 2.6 * math.cos(r), y0 + 2.6 * math.sin(r)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y0, x1, y1)
    b += r'\draw[line width=1.1pt,-{Stealth[length=2.5mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[right,inner sep=2pt] {%s};' % (
        x1, y1, x1 + 0.9 * math.cos(r), y1 + 0.9 * math.sin(r), Flab)
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y0, x0 + 2.2, y0)
    b += r'\draw (%.3f,%.3f) arc[start angle=0,end angle=%d,radius=1.1]; \node at (%.3f,%.3f) {$%d^\circ$};' % (
        x0 + 1.1, y0, ang, x0 + 1.45 * math.cos(r / 2), y0 + 1.45 * math.sin(r / 2), ang)
    if fric:
        b += r'\draw[line width=1.1pt,-{Stealth[length=2.5mm]}] (1.0,0.12) -- (0.0,0.12) node[above,inner sep=2pt] {%s};' % fric
    if slab:
        b += r'\draw[-{Stealth[length=2mm]}] (1.0,-0.55) -- (5.2,-0.55) node[midway,below,inner sep=2pt] {%s};' % tr(L, slab)
    return b + END


def slope(L, ang, lab_box, Flab=None, Llab=None, hlab=None):
    """斜面（直角三角形），木箱在斜面上，推力沿斜面向上。"""
    r = math.radians(ang)
    Lx = 6.5
    H = Lx * math.tan(r)
    b = PIC + r'\draw[thick,fill=gray!8] (0,0) -- (%.3f,0) -- (%.3f,%.3f) -- cycle;' % (Lx, Lx, H)
    b += r'\draw (1.0,0) arc[start angle=0,end angle=%d,radius=1.0]; \node at (%.3f,%.3f) {$%d^\circ$};' % (
        ang, 1.35 * math.cos(r / 2), 1.35 * math.sin(r / 2), ang)
    t = 0.62
    cx, cy = t * Lx, t * H
    b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%d] \draw[thick,fill=gray!25] (-0.5,0) rectangle (0.5,0.75); \node at (0,0.37) {%s}; \end{scope}' % (cx, cy, ang, lab_box)
    if Flab:
        sx, sy = cx - 0.5 * math.cos(r) - 0.37 * math.sin(r), cy - 0.5 * math.sin(r) + 0.37 * math.cos(r)
        b += r'\draw[line width=1.1pt,-{Stealth[length=2.5mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[pos=0,above left,inner sep=2pt] {%s};' % (
            sx - 1.3 * math.cos(r), sy - 1.3 * math.sin(r), sx, sy, Flab)
    if Llab:
        nx, ny = -math.sin(r) * 0.5, math.cos(r) * 0.5
        k = 1.0 / 0.5 * 0.75
        b += r'\draw[gray] (0,0) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (nx * k * 1.1, ny * k * 1.1, Lx, H, Lx + nx * k * 1.1, H + ny * k * 1.1)
        b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above left,inner sep=1pt] {%s};' % (
            nx * k, ny * k, Lx + nx * k, H + ny * k, tr(L, Llab))
    if hlab:
        b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,0) -- (%.3f,%.3f) node[midway,right,inner sep=2pt] {%s};' % (Lx + 0.4, Lx + 0.4, H, tr(L, hlab))
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []
Q = []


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
    Q.append(d)
    COR[id(d)] = correct
    return d


COR = {}


def mcg(diff, zh, en, letter, why_zh, why_en, **kw):
    """選圖題：選項 A–D 對應圖中四幅小圖。"""
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'opts': list(ABCD),
         'optfig': True, 'why_zh': why_zh, 'why_en': why_en}
    d.update(kw)
    Q.append(d)
    return d


ST = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
      '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
      '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}


def mst(diff, zh, en, cor, wrong, letter, why_zh, why_en, **kw):
    return mc(diff, zh, en, ST[cor], [ST[w] for w in wrong], letter, why_zh, why_en, **kw)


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


def J(x, n=3):
    return sf(x, n) + ' J'


# #####################################################################
# 課題一：功（work）
# #####################################################################
T = 'work'

# ---------- 功 MC（17 題）----------
# W1 易：恆力 F–s 圖面積
F, d = 12, 5.0
W = F * d
mc(1, r'一個水平力 $F$ 推動一件物件沿水平地面移動。下圖顯示 $F$ 隨物件位移 $s$ 的變化。$F$ 在這 5.0 m 內對物件所做的功是多少？',
   r'A horizontal force $F$ pushes an object along a horizontal floor. The graph shows how $F$ varies with the displacement $s$ of the object. What is the work done by $F$ on the object over these 5.0 m?',
   J(W, 2), [J(W / 2, 2), J(F / d, 2), J(F + d, 2)], 'C',
   r'功 = $F$–$s$ 圖下的面積 = $12\times5.0=%s$ J。A：誤當三角形，多乘了 $\frac{1}{2}$；B：用 $F\div s$；D：把力和位移相加。' % sf(W, 2),
   r'Work done = area under the $F$–$s$ graph $=12\times5.0=%s$ J. A: wrongly treated as a triangle (extra $\frac{1}{2}$); B: $F\div s$ used; D: force and displacement added.' % sf(W, 2),
   **gfig(6, 0, 14, 1, 2, lines=[[(0, 12), (5, 12), (5, 0)]]))

# W2 易：三角形面積（橡筋）
Fm, x = 20, 0.40
W = 0.5 * Fm * x
mc(1, r'一名學生慢慢拉長一條橡筋，拉力 $F$ 隨橡筋伸長量 $x$ 的變化如下圖所示。把橡筋拉長 0.40 m，拉力所做的功是多少？',
   r'A student slowly stretches a rubber band. The graph shows how the pulling force $F$ varies with the extension $x$ of the band. What is the work done by the pulling force in stretching the band by 0.40 m?',
   J(W, 2), [J(Fm * x, 2), J(W / 2, 2), J(Fm / x, 2)], 'A',
   r'功 = 三角形面積 $=\frac{1}{2}\times20\times0.40=%s$ J。B：漏了 $\frac{1}{2}$；C：多除了 2；D：用 $F\div x$。' % sf(W, 2),
   r'Work done = area of the triangle $=\frac{1}{2}\times20\times0.40=%s$ J. B: $\frac{1}{2}$ omitted; C: divided by 2 once more; D: $F\div x$ used.' % sf(W, 2),
   **gfig(0.5, 0, 24, 0.05, 4, xlab=r'$x$ / m', xl=2, lines=[[(0, 0), (0.4, 20)]]))

# W3 易：F–s 圖面積的意義（概念）
mc(1, r'一個力 $F$ 沿物件的位移方向作用。在 $F$ 對位移 $s$ 的線圖中，哪一個量代表 $F$ 對物件所做的功？',
   r'A force $F$ acts along the direction of the displacement of an object. In a graph of $F$ against displacement $s$, which quantity represents the work done by $F$ on the object?',
   ('線圖與 $s$ 軸之間的面積', 'the area between the graph and the $s$-axis'),
   [('線圖的斜率', 'the slope of the graph'), ('線圖在 $F$ 軸上的截距', 'the intercept of the graph on the $F$-axis'),
    ('$F$ 的最大值乘以線圖的斜率', 'the maximum value of $F$ multiplied by the slope of the graph')], 'D',
   r'$W=Fs$，即 $F$–$s$ 圖下的面積（力不恆定時亦適用）。斜率的單位是 N m$^{-1}$，不是功的單位。',
   r'$W=Fs$, i.e. the area under the $F$–$s$ graph (this also works when the force is not constant). The slope has the unit N m$^{-1}$, which is not a unit of work.')

# W4 易：梯形
F1, F2, d = 30, 10, 4.0
W = 0.5 * (F1 + F2) * d
mc(1, r'一部玩具車被一個沿運動方向的力 $F$ 拉動。$F$ 隨位移 $s$ 均勻減少，如下圖所示。在首 4.0 m 內 $F$ 所做的功是多少？',
   r'A toy car is pulled by a force $F$ along its direction of motion. $F$ decreases uniformly with the displacement $s$ as shown. What is the work done by $F$ during the first 4.0 m?',
   J(W, 2), [J(F2 * d, 2), J(F1 * d, 2), J((F1 + F2) * d, 2)], 'B',
   r'梯形面積 $=\frac{1}{2}(30+10)(4.0)=%s$ J。A：只計 10 N 的長方形；C：以最大力 30 N 計；D：漏了 $\frac{1}{2}$。' % sf(W, 2),
   r'Area of the trapezium $=\frac{1}{2}(30+10)(4.0)=%s$ J. A: only the 10 N rectangle; C: the maximum force 30 N used throughout; D: $\frac{1}{2}$ omitted.' % sf(W, 2),
   **gfig(5, 0, 35, 1, 5, lines=[[(0, 30), (4, 10), (4, 0)]]))

# W5 易：摩擦力做負功
f, d = 4.0, 3.0
mc(1, r'一個木塊在粗糙水平桌面上滑行 3.0 m 後停下。下圖顯示桌面對木塊的摩擦力的大小 $f$ 隨木塊位移 $s$ 的變化。在這 3.0 m 內，摩擦力對木塊所做的功是多少？',
   r'A block slides 3.0 m on a rough horizontal table and then stops. The graph shows how the magnitude $f$ of the friction acting on the block by the table varies with the displacement $s$ of the block. What is the work done by the friction on the block over these 3.0 m?',
   r'$-%s$ J' % sf(f * d, 2), [r'$+%s$ J' % sf(f * d, 2), '0', r'$-%s$ J' % sf(f / d, 2)], 'A',
   r'面積 $=4.0\times3.0=12$ J；摩擦力與位移方向相反，所以做負功：$-12$ J。B：漏了負號；C：誤以為木塊最後靜止便沒有做功；D：用 $f\div s$。',
   r'Area $=4.0\times3.0=12$ J. Friction is opposite to the displacement, so it does negative work: $-12$ J. B: sign omitted; C: wrongly thinks no work is done because the block ends at rest; D: $f\div s$ used.',
   **gfig(4, 0, 6, 0.5, 1, xl=2, ylab=r'$f$ / N', lines=[[(0, 4), (3, 4), (3, 0)]]))

# W6 中：長方形 + 三角形
W = 8 * 3 + 0.5 * 8 * 2
mc(2, r'一個沿運動方向的力 $F$ 作用於一部手推車。$F$ 隨手推車位移 $s$ 的變化如下圖所示。在 $s=0$ 至 $s=5$ m 期間，$F$ 所做的總功是多少？',
   r'A force $F$ acts on a trolley along its direction of motion. The graph shows how $F$ varies with the displacement $s$ of the trolley. What is the total work done by $F$ from $s=0$ to $s=5$ m?',
   J(W, 2), [J(8 * 5, 2), J(24, 2), J(0.5 * 8 * 5, 2)], 'C',
   r'面積 = 長方形 $8\times3=24$ J + 三角形 $\frac{1}{2}\times8\times2=8$ J $=%s$ J。A：把整段當作 8 N；B：漏了三角形；D：把整個圖形當作一個三角形 $\frac{1}{2}\times8\times5$。' % sf(W, 2),
   r'Area = rectangle $8\times3=24$ J + triangle $\frac{1}{2}\times8\times2=8$ J $=%s$ J. A: 8 N assumed throughout; B: triangle omitted; D: the whole shape treated as one triangle, $\frac{1}{2}\times8\times5$.' % sf(W, 2),
   **gfig(6, 0, 10, 1, 1, yl=2, lines=[[(0, 8), (3, 8), (5, 0)]]))

# W7 中：F–s 圖中的 F 與水平成角
F, d, a = 50, 6.0, 40
W = F * d * math.cos(math.radians(a))
mc(2, r'一名學生用一條與水平成 $40^\circ$ 的繩拉動一個木箱沿水平地面前進。繩的張力 $T$ 隨木箱位移 $s$ 的變化如下圖所示。在這 6.0 m 內張力對木箱所做的功是多少？',
   r'A student pulls a box along a horizontal floor with a rope at $40^\circ$ to the horizontal. The graph shows how the tension $T$ in the rope varies with the displacement $s$ of the box. What is the work done by the tension on the box over these 6.0 m?',
   J(W), [J(F * d), J(F * d * math.sin(math.radians(a))), J(F * d / math.cos(math.radians(a)))], 'B',
   r'面積 $Ts=50\times6.0=300$ J 只是 $T$ 乘位移；位移方向的分量為 $T\cos40^\circ$，所以 $W=300\cos40^\circ=%s$ J。A：用了整個張力；C：誤用 $\sin40^\circ$；D：除以 $\cos40^\circ$。' % sf(W),
   r'The area $Ts=50\times6.0=300$ J is $T$ times the displacement. Only the component $T\cos40^\circ$ is along the displacement, so $W=300\cos40^\circ=%s$ J. A: the whole tension used; C: $\sin40^\circ$ used; D: divided by $\cos40^\circ$.' % sf(W),
   **gfig(7, 0, 60, 1, 10, ylab=r'$T$ / N', lines=[[(0, 50), (6, 50), (6, 0)]]))

# W8 中：力先正後負
W1, W2 = 15 * 2, -10 * 2.5
W = W1 + W2
mc(2, r'一個沿直線運動的物件受一個力 $F$ 作用，取物件運動方向為正。$F$ 隨物件位移 $s$ 的變化如下圖所示。在 $s=0$ 至 $s=4.5$ m 期間，$F$ 對物件所做的淨功是多少？',
   r'An object moving along a straight line is acted on by a force $F$. Taking the direction of motion as positive, the graph shows how $F$ varies with the displacement $s$ of the object. What is the net work done by $F$ on the object from $s=0$ to $s=4.5$ m?',
   J(W, 1), [J(W1 - W2, 2), J(W1, 2), r'$-%s$ J' % sf(-W2, 2)], 'D',
   r'$s$ 軸上方面積 $=15\times2=30$ J（正功），下方面積 $=10\times2.5=25$ J（負功）。淨功 $=30-25=%s$ J。A：把兩部分面積相加；B：漏了負功部分；C：只計負功部分。' % g(W),
   r'Area above the $s$-axis $=15\times2=30$ J (positive work); area below $=10\times2.5=25$ J (negative work). Net work $=30-25=%s$ J. A: the two areas added; B: negative part omitted; C: only the negative part counted.' % g(W),
   **gfig(5, -15, 20, 0.5, 5, xl=2, lines=[[(0, 15), (2, 15), (2, -10), (4.5, -10), (4.5, 0)]]))

# W9 中：首 3 m 與後 3 m 的功之比
Wa = 0.5 * 3 * 12
Wb = 0.5 * (12 + 24) * 3
mc(2, r'一個沿運動方向的力 $F$ 隨位移 $s$ 均勻增加，如下圖所示。$F$ 在首 3 m 所做的功與在 $s=3$ m 至 $s=6$ m 期間所做的功之比是多少？',
   r'A force $F$ acting along the direction of motion increases uniformly with the displacement $s$ as shown. What is the ratio of the work done by $F$ in the first 3 m to that from $s=3$ m to $s=6$ m?',
   '1 : 3', ['1 : 1', '1 : 2', '1 : 4'], 'A',
   r'首 3 m：$\frac{1}{2}\times3\times12=%s$ J；後 3 m：梯形 $\frac{1}{2}(12+24)\times3=%s$ J。比 $=1:3$。B：以為位移相同功便相同；C：用兩段終點的力 12 N 和 24 N 之比；D：誤以為功與 $s^2$ 成正比而把 $3^2:6^2$ 當作答案。' % (g(Wa), g(Wb)),
   r'First 3 m: $\frac{1}{2}\times3\times12=%s$ J; next 3 m: trapezium $\frac{1}{2}(12+24)\times3=%s$ J. Ratio $=1:3$. B: equal displacements wrongly assumed to give equal work; C: ratio of the end forces 12 N : 24 N; D: $3^2:6^2$ wrongly taken as the ratio.' % (g(Wa), g(Wb)),
   **gfig(7, 0, 28, 1, 4, lines=[[(0, 0), (6, 24)]]))
ok(Wb / Wa, 3)

# W10 中：判斷題（功的概念）
mst(2, r'下列哪些有關功的陳述是正確的？\\(1) 若力與物件的位移互相垂直，該力對物件所做的功為零。\\(2) 功的單位 J 與 N m 相同。\\(3) 只要物件在移動，作用於物件的每一個力都會對它做功。',
    r'Which of the following statements about work done are correct?\\(1) If a force is perpendicular to the displacement of an object, the work done by the force on the object is zero.\\(2) The unit of work, J, is the same as N m.\\(3) As long as an object is moving, every force acting on it does work on it.',
    '12', ['1', '23', '123'], 'B',
    r'(1) 對：$W=Fs\cos90^\circ=0$。(2) 對：1 J = 1 N × 1 m。(3) 錯：例如沿水平地面移動時，重量和法向力與位移垂直，不做功。',
    r'(1) Correct: $W=Fs\cos90^\circ=0$. (2) Correct: 1 J = 1 N × 1 m. (3) Wrong: e.g. for motion along a horizontal floor, the weight and the normal force are perpendicular to the displacement and do no work.')

# W11 中：起重機張力–高度圖（三段）
W = 6500 * 3 + 5000 * 7 + 4000 * 2
mc(2, r'一部起重機把一件貨物由地面豎直吊起 12 m。鋼纜的張力 $T$ 隨貨物上升高度 $h$ 的變化如下圖所示。張力在這 12 m 內對貨物所做的功是多少？',
   r'A crane lifts a load vertically through 12 m from the ground. The graph shows how the tension $T$ in the cable varies with the height $h$ risen by the load. What is the work done by the tension on the load over these 12 m?',
   r'$%s$ J' % sci(W, 3), [r'$%s$ J' % sci(5000 * 12, 3), r'$%s$ J' % sci(6500 * 12, 3), r'$%s$ J' % sci(5000 * 7, 3)], 'C',
   r'面積 $=6500\times3+5000\times7+4000\times2=%s$ J。A：全程用 5000 N；B：全程用最大張力；D：只計中間一段。' % sci(W, 3),
   r'Area $=6500\times3+5000\times7+4000\times2=%s$ J. A: 5000 N used throughout; B: the maximum tension used throughout; D: only the middle stage counted.' % sci(W, 3),
   **gfig(13, 0, 7000, 1, 500, xlab=r'$h$ / m', ylab=r'$T$ / N', yl=2, xl=2, sc=0.42,
          lines=[[(0, 6500), (3, 6500), (3, 5000), (10, 5000), (10, 4000), (12, 4000), (12, 0)]]))

# W12 中：kN 與 cm 單位
Fm, x = 1.5e3, 0.20
W = 0.5 * Fm * x
mc(2, r'在一次撞擊測試中，一個緩衝器被壓縮。緩衝器對測試車的阻力 $F$ 隨壓縮距離 $x$ 的變化如下圖所示。在緩衝器被壓縮 20 cm 的過程中，測試車克服阻力所做的功是多少？',
   r'In a crash test, a buffer is compressed. The graph shows how the resistive force $F$ exerted by the buffer on the test car varies with the compression $x$. How much work is done by the test car against the resistive force while the buffer is compressed by 20 cm?',
   J(W), [J(2 * W), J(W * 100), J(W * 100 * 2)], 'D',
   r'面積 $=\frac{1}{2}\times(1.5\times10^{3})\times0.20=%s$ J。A：漏了 $\frac{1}{2}$；B：cm 未轉為 m；C：兩項錯誤同時犯。' % sf(W),
   r'Area $=\frac{1}{2}\times(1.5\times10^{3})\times0.20=%s$ J. A: $\frac{1}{2}$ omitted; B: cm not converted to m; C: both mistakes.' % sf(W),
   **gfig(25, 0, 1.8, 2.5, 0.2, xlab=r'$x$ / cm', ylab=r'$F$ / kN', xl=2, yl=2, sc=0.45, lines=[[(0, 0), (20, 1.5)]]))

# W13 中：兩個力 P、Q 的比較（判斷題）
mst(2, r'兩個力 P 和 Q 分別推動兩件物件沿各自的運動方向移動。下圖顯示兩個力隨位移 $s$ 的變化：P 不變，Q 由零均勻增加。下列哪些陳述是正確的？\\(1) 在首 6 m 內，P 和 Q 所做的功相同。\\(2) 在首 3 m 內，Q 所做的功比 P 的少。\\(3) 在 $s=3$ m 至 $s=6$ m 期間，Q 所做的功比 P 的多。',
    r'Two forces P and Q push two objects along their own directions of motion. The graph shows how the forces vary with the displacement $s$: P is constant while Q increases uniformly from zero. Which of the following statements are correct?\\(1) In the first 6 m, P and Q do the same amount of work.\\(2) In the first 3 m, Q does less work than P.\\(3) From $s=3$ m to $s=6$ m, Q does more work than P.',
    '123', ['12', '13', '2'], 'A',
    r'(1) P：$10\times6=60$ J；Q：$\frac{1}{2}\times20\times6=60$ J，相同。(2) 首 3 m：P 30 J，Q $\frac{1}{2}\times10\times3=15$ J，對。(3) 後 3 m：P 30 J，Q $60-15=45$ J，對。',
    r'(1) P: $10\times6=60$ J; Q: $\frac{1}{2}\times20\times6=60$ J, the same. (2) First 3 m: P 30 J, Q $\frac{1}{2}\times10\times3=15$ J, correct. (3) Last 3 m: P 30 J, Q $60-15=45$ J, correct.',
    **gfig(7, 0, 24, 1, 2, yl=2,
           lines=[([(0, 10), (6, 10)], 'very thick'), ([(0, 0), (6, 20)], 'very thick,dashed')],
           extra=lambda X, Y, L: r'\node[above,inner sep=2pt] at (%.3f,%.3f) {P};\node[right,inner sep=3pt] at (%.3f,%.3f) {Q};' % (X(1.2), Y(10), X(5.2), Y(16.0))))

# W14 中：由功求最大力（逆向）
Wt = 180.0
F0 = Wt / (0.5 * 2 + 3 + 0.5 * 1)
mc(2, r'一個沿運動方向的力 $F$ 作用於一件物件。$F$ 隨位移 $s$ 的變化如下圖所示，其中最大值 $F_0$ 未知。若 $F$ 在 $s=0$ 至 $s=6$ m 期間共做了 180 J 的功，$F_0$ 是多少？',
   r'A force $F$ acts on an object along its direction of motion. The graph shows how $F$ varies with the displacement $s$, where the maximum value $F_0$ is unknown. If $F$ does a total of 180 J of work from $s=0$ to $s=6$ m, what is $F_0$?',
   sf(F0, 2) + ' N', [sf(Wt / 6, 2) + ' N', sf(Wt / 5, 2) + ' N', sf(Wt / 3, 2) + ' N'], 'B',
   r'面積 $=\frac{1}{2}(2)F_0+3F_0+\frac{1}{2}(1)F_0=4.5F_0=180$，$F_0=%s$ N。A：把 6 m 全當作 $F_0$；C：兩個三角形各當作一半長方形但計錯為 5 m；D：只用中間 3 m 的長方形。' % sf(F0, 2),
   r'Area $=\frac{1}{2}(2)F_0+3F_0+\frac{1}{2}(1)F_0=4.5F_0=180$, so $F_0=%s$ N. A: $F_0$ assumed over all 6 m; C: wrongly took the effective length as 5 m; D: only the middle 3 m rectangle used.' % sf(F0, 2),
   **gfig(7, 0, 5, 1, 1, xl=1, lines=[[(0, 0), (2, 4), (5, 4), (6, 0)]],
          extra=lambda X, Y, L: r'\draw[dashed] (0,%.3f) -- (%.3f,%.3f); \node[left,inner sep=2pt] at (0,%.3f) {$F_0$};' % (Y(4), X(2), Y(4), Y(4)), grid=False, yl=100))
ok(F0, 40)

# W15 難：曲線 F–s 圖，數方格估算面積
fF = lambda x: 8 * math.sqrt(x)
Wc = 8 * (2 / 3) * 4 ** 1.5
mc(3, r'一個沿運動方向的變力 $F$ 隨位移 $s$ 的變化如下圖所示。以數方格的方法估算，$F$ 在 $s=0$ 至 $s=4.0$ m 期間所做的功最接近下列哪一個數值？',
   r'A variable force $F$ acting along the direction of motion varies with the displacement $s$ as shown. By counting squares, which of the following is closest to the work done by $F$ from $s=0$ to $s=4.0$ m?',
   '43 J', ['21 J', '32 J', '64 J'], 'C',
   r'每小格代表 $0.5\times2=1$ J。曲線下約有 43 格（數得約 40–46 格均可接受），所以功約 %s J，最接近 43 J。B：把曲線當作由原點至 (4.0 m, 16 N) 的直線（三角形）；D：當作 16 N 的長方形；A：只取長方形的三分之一。' % sf(Wc, 2),
   r'Each small square represents $0.5\times2=1$ J. There are about 43 squares under the curve (any count of about 40–46 is acceptable), so the work done is about %s J, closest to 43 J. B: the curve treated as a straight line from the origin to (4.0 m, 16 N); D: a 16 N rectangle; A: one third of the rectangle.' % sf(Wc, 2),
   **gfig(4.5, 0, 18, 0.5, 2, xl=2, yl=2, lines=[fpts(fF, 0, 4, 60) + [(4, 0)]]))

# W16 難：W–s 圖斜率 = 力
mc(3, r'一部玩具車被一個沿運動方向的力 $F$ 推動。下圖顯示 $F$ 所做的功 $W$ 隨位移 $s$ 的變化。在 $s=4$ m 至 $s=10$ m 期間，$F$ 的大小是多少？',
   r'A toy car is pushed by a force $F$ along its direction of motion. The graph shows how the work done $W$ by $F$ varies with the displacement $s$. What is the magnitude of $F$ from $s=4$ m to $s=10$ m?',
   '5.0 N', ['15 N', '25 N', '30 N'], 'D',
   r'$W$–$s$ 圖的斜率 $=\dfrac{\Delta W}{\Delta s}=F$：$\dfrac{150-120}{10-4}=5.0$ N。A：$150\div10$；B：$150\div6$；C：首 4 m 的力 $120\div4$。',
   r'The slope of a $W$–$s$ graph $=\dfrac{\Delta W}{\Delta s}=F$: $\dfrac{150-120}{10-4}=5.0$ N. A: $150\div10$; B: $150\div6$; C: the force in the first 4 m, $120\div4$.',
   **gfig(11, 0, 160, 1, 10, xl=2, yl=2, sc=0.4, ylab=r'$W$ / J', lines=[[(0, 0), (4, 120), (10, 150)]]))

# W17 難：沿曲線路徑重力做功（判斷題，含圖）
mst(3, r'一個小球由 A 點經一條彎曲軌道滾到 B 點。A 比 B 高 1.5 m，軌道全長 3.5 m。下列哪些陳述是正確的？\\(1) 重力對小球所做的功只取決於 A 與 B 的高度差。\\(2) 軌道對小球的法向力對小球不做功。\\(3) 若軌道改為由 A 直接到 B 的直斜面，重力所做的功較少。',
    r'A small ball rolls from point A to point B along a curved track. A is 1.5 m higher than B and the total length of the track is 3.5 m. Which of the following statements are correct?\\(1) The work done by gravity on the ball depends only on the difference in height between A and B.\\(2) The normal force from the track does no work on the ball.\\(3) If the track is replaced by a straight incline from A to B, gravity does less work.',
    '12', ['1', '13', '23'], 'C',
    r'(1) 對：重力豎直向下，只有豎直位移 1.5 m 有關，$W=mg(1.5)$。(2) 對：法向力時刻與運動方向垂直。(3) 錯：高度差相同，重力做的功相同，與路徑無關。',
    r'(1) Correct: gravity acts vertically, so only the vertical displacement of 1.5 m matters, $W=mg(1.5)$. (2) Correct: the normal force is always perpendicular to the direction of motion. (3) Wrong: the height difference is the same, so the work done by gravity is the same, whatever the path.',
    fig=PIC + r'\draw[very thick] (0,2.6) .. controls (1.2,0.2) and (2.4,-0.2) .. (3.4,0.8) .. controls (4.0,1.4) and (4.8,1.2) .. (5.6,1.1);'
        r'\fill (0,2.6) circle (2pt) node[above right] {A}; \fill (5.6,1.1) circle (2pt) node[above] {B};'
        r'\draw[dashed] (0,1.1) -- (6.6,1.1) (0,2.6) -- (6.6,2.6);'
        r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (6.4,1.1) -- (6.4,2.6) node[midway,right] {1.5 m};' + END)

# ---------- 功 SQ（10 題）----------
# WS1 易
F, d = 25, 8.0
W = F * d
sq(1, r'一名顧客用一個水平力 $F$ 推動一部購物車沿超級市場的水平地面前進。$F$ 隨購物車位移 $s$ 的變化如下圖所示。',
   r'A customer pushes a shopping trolley along the horizontal floor of a supermarket with a horizontal force $F$. The graph shows how $F$ varies with the displacement $s$ of the trolley.',
   [P(2, 3, r'求 $F$ 在這 8.0 m 內對購物車所做的功。', r'Find the work done by $F$ on the trolley over these 8.0 m.',
      r'$W$ = 面積 $=25\times8.0$ \quad 1M\\$=%s$ J \quad 1A' % g(W), r'$W$ = area $=25\times8.0$ \quad 1M\\$=%s$ J \quad 1A' % g(W), '1M+1A'),
    P(2, 3, r'購物車在這 8.0 m 內以勻速前進。求地面對購物車的摩擦力所做的功。', r'The trolley moves at constant velocity over these 8.0 m. Find the work done by the friction from the floor on the trolley.',
      r'勻速，摩擦力 = 25 N，方向與位移相反 \quad 1\\功 $=-%s$ J \quad 1A' % g(W), r'Constant velocity, so friction = 25 N, opposite to the displacement \quad 1\\Work done $=-%s$ J \quad 1A' % g(W), '1+1A')],
   **gfig(9, 0, 30, 1, 5, lines=[[(0, 25), (8, 25), (8, 0)]]))

# WS2 易
Wl = 40 * 1.2
sq(1, r'一名學生把一個重 40 N 的書包由地面豎直提起 1.2 m，然後提着書包沿水平走廊以勻速步行 15 m。',
   r'A student lifts a school bag of weight 40 N vertically through 1.2 m from the floor, and then carries it along a horizontal corridor at constant velocity for 15 m.',
   [P(2, 3, r'求學生把書包提起時（假設以勻速提起）對書包所做的功。', r'Find the work done by the student on the bag in lifting it (assume it is lifted at constant velocity).',
      r'$W=Fs=40\times1.2$ \quad 1M\\$=%s$ J \quad 1A' % g(Wl), r'$W=Fs=40\times1.2$ \quad 1M\\$=%s$ J \quad 1A' % g(Wl), '1M+1A'),
    P(2, 3, r'在步行 15 m 期間，學生對書包的力做了多少功？解釋你的答案。', r'During the 15 m walk, how much work is done by the student’s force on the bag? Explain your answer.',
      r'功為零 \quad 1A\\學生對書包的力豎直向上，與水平位移垂直（$\cos90^\circ=0$） \quad 1', r'Zero \quad 1A\\The student’s force on the bag is vertically upwards, perpendicular to the horizontal displacement ($\cos90^\circ=0$) \quad 1', '1A+1'),
    P(1, 2, r'在提起書包期間，重力對書包所做的功是多少？', r'What is the work done by gravity on the bag while it is being lifted?',
      r'$-%s$ J \quad 1A' % g(Wl), r'$-%s$ J \quad 1A' % g(Wl), '1A')])

# WS3 易：數據表
F, d = 30, 4.0
WQ = F * d * math.cos(math.radians(60))
sq(1, r'一個 30 N 的力把三件相同的物件 P、Q、R 各沿水平地面移動 4.0 m，力與水平所成的角 $\theta$ 如下表所示。',
   r'A force of 30 N moves each of three identical objects P, Q and R through 4.0 m along a horizontal floor. The angle $\theta$ between the force and the horizontal is shown in the table.',
   [P(1, 2, r'求力對 P 所做的功。', r'Find the work done by the force on P.', r'$W=30\times4.0=%s$ J \quad 1A' % g(F * d), r'$W=30\times4.0=%s$ J \quad 1A' % g(F * d), '1A'),
    P(2, 3, r'求力對 Q 所做的功。', r'Find the work done by the force on Q.',
      r'$W=Fs\cos\theta=30\times4.0\times\cos60^\circ$ \quad 1M\\$=%s$ J \quad 1A' % g(WQ), r'$W=Fs\cos\theta=30\times4.0\times\cos60^\circ$ \quad 1M\\$=%s$ J \quad 1A' % g(WQ), '1M+1A'),
    P(2, 3, r'R 能否被這個力沿水平地面移動？若有其他方法令 R 移動 4.0 m，這個力對 R 所做的功是多少？解釋。',
      r'Can R be moved along the horizontal floor by this force alone? If R is made to move 4.0 m by some other means, what is the work done by this force on R? Explain.',
      r'不能：力是豎直的，沒有水平分量 \quad 1\\功為零，因力與位移垂直 \quad 1', r'No: the force is vertical and has no horizontal component \quad 1\\Zero, because the force is perpendicular to the displacement \quad 1', '1+1')],
   **tfig([(('物件', 'Object'), ['P', 'Q', 'R']), (r'$\theta$', [r'$0^\circ$', r'$60^\circ$', r'$90^\circ$']),
           (('位移 / m', 'Displacement / m'), ['4.0', '4.0', '4.0'])], cw=1.3, hw=3.0))

# WS4 中：橡筋
W1 = 0.5 * 12 * 0.30
W2 = 0.5 * (6 + 12) * 0.15
sq(2, r'一名學生慢慢拉長一條橡筋。拉力 $F$ 隨伸長量 $x$ 的變化如下圖所示。',
   r'A student slowly stretches a rubber band. The graph shows how the pulling force $F$ varies with the extension $x$.',
   [P(2, 3, r'求把橡筋由原長拉長 0.30 m 所需的功。', r'Find the work needed to stretch the band by 0.30 m from its natural length.',
      r'$W=\frac{1}{2}\times12\times0.30$ \quad 1M\\$=%s$ J \quad 1A' % sf(W1, 2), r'$W=\frac{1}{2}\times12\times0.30$ \quad 1M\\$=%s$ J \quad 1A' % sf(W1, 2), '1M+1A'),
    P(2, 3, r'求伸長量由 0.15 m 增至 0.30 m 期間拉力所做的功。', r'Find the work done by the pulling force as the extension increases from 0.15 m to 0.30 m.',
      r'梯形面積 $=\frac{1}{2}(6+12)(0.15)$ \quad 1M\\$=%s$ J \quad 1A' % sf(W2, 3), r'Trapezium area $=\frac{1}{2}(6+12)(0.15)$ \quad 1M\\$=%s$ J \quad 1A' % sf(W2, 3), '1M+1A'),
    P(1, 2, r'解釋為何 (b) 的答案多於 (a) 的答案的一半。', r'Explain why the answer to (b) is more than half of the answer to (a).',
      r'後半段的拉力較大（伸長量相同），線圖下的面積較大 \quad 1', r'The force is larger in the second half (for the same extension), so the area under the graph is larger \quad 1', '1')],
   **gfig(0.35, 0, 14, 0.025, 1, xlab=r'$x$ / m', xl=4, yl=2, sc=0.4, lines=[[(0, 0), (0.30, 12)]]))

# WS5 中：撞擊測試
Wc = 0.5 * 8000 * 0.1 + 8000 * 0.4 + 0.5 * 8000 * 0.1
m = 800
v = math.sqrt(2 * Wc / m)
sq(2, r'在一次撞擊測試中，一輛質量為 800 kg 的測試車撞向一道牆。車頭被壓扁的過程中，牆對車的力 $F$ 隨車頭被壓扁的距離 $x$ 的變化如下圖所示。車最後停下。',
   r'In a crash test, a test car of mass 800 kg hits a wall. While the front of the car crumples, the force $F$ from the wall on the car varies with the crumpling distance $x$ as shown. The car finally stops.',
   [P(2, 3, r'求 $F$ 對車所做的功，並說明其正負號的意思。', r'Find the work done by $F$ on the car and state the meaning of its sign.',
      r'面積 $=\frac{1}{2}(8000)(0.10)\times2+8000(0.40)=%s$ J，功 $=-%s$ J \quad 1A\\負號表示力與位移相反，力令車的能量減少 \quad 1' % (g(Wc), g(Wc)),
      r'Area $=\frac{1}{2}(8000)(0.10)\times2+8000(0.40)=%s$ J, work $=-%s$ J \quad 1A\\Negative: the force is opposite to the displacement and takes energy away from the car \quad 1' % (g(Wc), g(Wc)), '1A+1'),
    P(2, 3, r'假設車的動能全部由 $F$ 移去，求車撞牆時的速率。', r'Assuming all the kinetic energy of the car is removed by $F$, find the speed of the car when it hits the wall.',
      r'$\frac{1}{2}(800)v^2=%s$ \quad 1M\\$v=%s$ %s \quad 1A' % (g(Wc), sf(v), MS), r'$\frac{1}{2}(800)v^2=%s$ \quad 1M\\$v=%s$ %s \quad 1A' % (g(Wc), sf(v), MS), '1M+1A'),
    P(2, 3, r'汽車設計師把車頭的「壓扁區」加長。若車以相同速率撞牆，解釋為何車上的人受到較小的力。', r'Car designers make the crumple zone at the front of the car longer. If the car hits the wall at the same speed, explain why the people in the car experience a smaller force.',
      r'要移去的動能相同，即所需的功（面積）相同 \quad 1\\壓扁距離較長，平均力便較小 \quad 1', r'The same kinetic energy must be removed, i.e. the same work (area) \quad 1\\With a longer crumpling distance, the average force is smaller \quad 1', '1+1')],
   **gfig(0.7, 0, 10, 0.05, 1, xlab=r'$x$ / m', ylab=r'$F$ / kN', xl=2, yl=2, sc=0.42, lines=[[(0, 0), (0.1, 8), (0.5, 8), (0.6, 0)]]))

# WS6 中：繩成角拉木箱
Tn, d, a = 80, 12, 35
Wt = Tn * d * math.cos(math.radians(a))
fr = Tn * math.cos(math.radians(a))
sq(2, r'一名工人用一條與水平成 $35^\circ$ 的繩，以勻速把一個木箱沿粗糙水平地面拉動 12 m，繩的張力為 80 N，如下圖所示。',
   r'A worker pulls a box at constant velocity for 12 m along a rough horizontal floor with a rope at $35^\circ$ to the horizontal, as shown. The tension in the rope is 80 N.',
   [P(2, 3, r'求張力對木箱所做的功。', r'Find the work done by the tension on the box.',
      r'$W=80\times12\times\cos35^\circ$ \quad 1M\\$=%s$ J \quad 1A' % sf(Wt), r'$W=80\times12\times\cos35^\circ$ \quad 1M\\$=%s$ J \quad 1A' % sf(Wt), '1M+1A'),
    P(2, 3, r'求地面對木箱的摩擦力。', r'Find the friction acting on the box by the floor.',
      r'勻速：水平方向合力為零 \quad 1\\$f=80\cos35^\circ=%s$ N \quad 1A' % sf(fr), r'Constant velocity: zero net horizontal force \quad 1\\$f=80\cos35^\circ=%s$ N \quad 1A' % sf(fr), '1+1A'),
    P(1, 2, r'求摩擦力對木箱所做的功。', r'Find the work done by the friction on the box.', r'$-%s$ J \quad 1A' % sf(Wt), r'$-%s$ J \quad 1A' % sf(Wt), '1A'),
    P(1, 2, r'木箱的重量對木箱做了多少功？', r'How much work is done by the weight of the box on the box?',
      r'零（重量與水平位移垂直） \quad 1', r'Zero (the weight is perpendicular to the horizontal displacement) \quad 1', '1')],
   **figs(crate_rope, 35, '80 N', slab=('12 m', '12 m')))

# WS7 中：升降機張力–高度示意圖
m = 1000
T1, T2, T3 = m * G + 1000, m * G, m * G - 1000
Wt = T1 * 2 + T2 * 18 + T3 * 2
Wg = -m * G * 22
ok(Wt + Wg, 0)
kx = lambda h: h / 22 * 5.0
ky = lambda t: (t - 8000) / 3000 * 3.0 + 0.4
lift_fig = lambda L: sketch(L, r'$h$ / m', r'$T$ / kN',
    [[(0, ky(T1)), (kx(2), ky(T1)), (kx(2), ky(T2)), (kx(20), ky(T2)), (kx(20), ky(T3)), (kx(22), ky(T3)), (kx(22), 0)]],
    marks=[r'\draw[dashed] (0,%.3f) -- (%.3f,%.3f) (0,%.3f) -- (%.3f,%.3f) (%.3f,0) -- (%.3f,%.3f) (%.3f,0) -- (%.3f,%.3f);' % (
        ky(T2), kx(2), ky(T2), ky(T3), kx(20), ky(T3), kx(2), kx(2), ky(T2), kx(20), kx(20), ky(T2))],
    marks2=True, xt=[(kx(2), '2'), (kx(20), '20'), (kx(22), '22')], yt=[(ky(T1), '10.81'), (ky(T2), '9.81'), (ky(T3), '8.81')], W=5.4, H=3.6)
sq(2, r'一部質量為 1000 kg 的升降機由地面靜止開始上升，到達 22 m 高處時停下。鋼纜對升降機的張力 $T$ 隨升降機上升高度 $h$ 的變化如下圖所示。' + GG,
   r'A lift of mass 1000 kg starts from rest at the ground and rises until it stops at a height of 22 m. The graph shows how the tension $T$ in the cable acting on the lift varies with the height $h$ risen by the lift.' + GE,
   [P(2, 3, r'求張力在整個上升過程中對升降機所做的功。', r'Find the work done by the tension on the lift during the whole upward journey.',
      r'$W=(10\,810)(2)+(9810)(18)+(8810)(2)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Wt), r'$W=(10\,810)(2)+(9810)(18)+(8810)(2)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Wt), '1M+1A'),
    P(2, 3, r'求重力在這過程中對升降機所做的功。', r'Find the work done by gravity on the lift during this journey.',
      r'$W_g=-mgh=-(1000)(9.81)(22)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Wg), r'$W_g=-mgh=-(1000)(9.81)(22)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Wg), '1M+1A'),
    P(2, 3, r'求作用於升降機的合力所做的功，並解釋這結果與升降機的運動是否吻合。', r'Find the work done by the resultant force on the lift, and explain whether this result agrees with the motion of the lift.',
      r'合力所做的功 $=%s+(%s)=0$ \quad 1A\\吻合：升降機開始和最後都靜止，動能沒有改變 \quad 1' % (sci(Wt), sci(Wg)),
      r'Work done by the resultant force $=%s+(%s)=0$ \quad 1A\\Agrees: the lift starts and ends at rest, so its kinetic energy has not changed \quad 1' % (sci(Wt), sci(Wg)), '1A+1')],
   fig_zh=lift_fig('zh'), fig_en=lift_fig('en'))

# WS8 中：力感應器實驗
W = 0.5 * 6 * 0.2 + 6 * 0.8
sq(2, r'一名學生想量度他拉動一個木塊沿實驗桌移動時拉力所做的功。他可以使用一個力感應器、一個移動感應器及一部數據記錄器。',
   r'A student wants to measure the work done by his pulling force when he pulls a wooden block along a bench. A force sensor, a motion sensor and a data-logger are available.',
   [P(2, 4, r'描述他如何得到拉力 $F$ 對木塊位移 $s$ 的線圖。', r'Describe how he can obtain a graph of the pulling force $F$ against the displacement $s$ of the block.',
      r'把力感應器接在木塊上，沿運動方向（水平）經力感應器拉動木塊 \quad 1\\移動感應器放在木塊後面量度位移，兩者接數據記錄器同時記錄，畫出 $F$ 對 $s$ 的線圖 \quad 1',
      r'Attach the force sensor to the block and pull the block (horizontally, along the direction of motion) through the sensor \quad 1\\Place the motion sensor behind the block to measure its displacement; both are connected to the data-logger, which records them together and plots $F$ against $s$ \quad 1', '1+1'),
    P(1, 2, r'他如何由線圖求出拉力所做的功？', r'How can he find the work done by the pulling force from the graph?',
      r'求線圖與 $s$ 軸之間的面積 \quad 1', r'Find the area between the graph and the $s$-axis \quad 1', '1'),
    P(2, 3, r'他得到的線圖如下所示。求拉力在 $s=0$ 至 $s=1.00$ m 期間所做的功。', r'The graph he obtains is shown below. Find the work done by the pulling force from $s=0$ to $s=1.00$ m.',
      r'面積 $=\frac{1}{2}(6.0)(0.20)+6.0(0.80)$ \quad 1M\\$=%s$ J \quad 1A' % sf(W, 2), r'Area $=\frac{1}{2}(6.0)(0.20)+6.0(0.80)$ \quad 1M\\$=%s$ J \quad 1A' % sf(W, 2), '1M+1A',
      **gfig(1.1, 0, 7, 0.1, 1, xl=2, lines=[[(0, 0), (0.2, 6), (1.0, 6), (1.0, 0)]]))])

# WS9 難：變力推動 + 摩擦
m, f = 2.0, 5.0
WF = 0.5 * 20 * 8
KE8 = WF - f * 8
v8 = math.sqrt(2 * KE8 / m)
smax = (20 - f) / 2.5
ok(smax, 6.0)
sq(3, r'一個質量為 2.0 kg 的木箱靜止在粗糙水平地面上。一個水平力 $F$ 推動木箱，$F$ 隨木箱位移 $s$ 的變化如下圖所示。木箱移動時所受的摩擦力恆為 5.0 N。',
   r'A box of mass 2.0 kg is at rest on a rough horizontal floor. A horizontal force $F$ pushes the box, and $F$ varies with the displacement $s$ of the box as shown. The friction on the box is always 5.0 N while it moves.',
   [P(2, 3, r'求 $F$ 在首 8.0 m 內所做的功。', r'Find the work done by $F$ in the first 8.0 m.',
      r'$W=\frac{1}{2}(20)(8.0)$ \quad 1M\\$=%s$ J \quad 1A' % g(WF), r'$W=\frac{1}{2}(20)(8.0)$ \quad 1M\\$=%s$ J \quad 1A' % g(WF), '1M+1A'),
    P(3, 4, r'求木箱在 $s=8.0$ m 時的速率。', r'Find the speed of the box at $s=8.0$ m.',
      r'克服摩擦力的功 $=5.0\times8.0=40$ J \quad 1M\\動能 $=80-40=%s$ J \quad 1M\\$\frac{1}{2}(2.0)v^2=%s$，$v=%s$ %s \quad 1A' % (g(KE8), g(KE8), sf(v8), MS),
      r'Work done against friction $=5.0\times8.0=40$ J \quad 1M\\KE $=80-40=%s$ J \quad 1M\\$\frac{1}{2}(2.0)v^2=%s$, $v=%s$ %s \quad 1A' % (g(KE8), g(KE8), sf(v8), MS), '1M+1M+1A'),
    P(2, 3, r'木箱在哪一個位置的速率最大？解釋你的答案。', r'At which position is the speed of the box the greatest? Explain your answer.',
      r'$s=6.0$ m \quad 1A\\此前 $F>5.0$ N，合力向前，木箱加速；此後 $F<5.0$ N，合力向後，木箱減速 \quad 1',
      r'$s=6.0$ m \quad 1A\\Before this $F>5.0$ N, the resultant force is forward and the box speeds up; after it $F<5.0$ N, the resultant force is backward and the box slows down \quad 1', '1A+1')],
   **gfig(9, 0, 22, 1, 2, yl=2, lines=[[(0, 20), (8, 0)]]))

# WS10 難：W–s 圖 → F–s 圖
sq(3, r'一部手推車沿直線運動，一個沿運動方向的力 $F$ 作用於手推車。下圖顯示 $F$ 所做的功 $W$ 隨手推車位移 $s$ 的變化。',
   r'A trolley moves along a straight line and a force $F$ acts on it along its direction of motion. The graph shows how the work done $W$ by $F$ varies with the displacement $s$ of the trolley.',
   [P(2, 3, r'求 $s=0$ 至 $s=2$ m 期間 $F$ 的大小。', r'Find the magnitude of $F$ from $s=0$ to $s=2$ m.',
      r'$F$ = 斜率 $=\dfrac{24}{2}$ \quad 1M\\$=12$ N \quad 1A', r'$F$ = slope $=\dfrac{24}{2}$ \quad 1M\\$=12$ N \quad 1A', '1M+1A'),
    P(1, 2, r'求 $s=2$ m 至 $s=5$ m 期間 $F$ 的大小。', r'Find the magnitude of $F$ from $s=2$ m to $s=5$ m.',
      r'$F=\dfrac{36-24}{5-2}=4.0$ N \quad 1A', r'$F=\dfrac{36-24}{5-2}=4.0$ N \quad 1A', '1A'),
    P(2, 4, r'在下面的方格上畫出 $s=0$ 至 $s=7$ m 期間 $F$ 對 $s$ 的線圖。', r'On the grid below, sketch the graph of $F$ against $s$ from $s=0$ to $s=7$ m.',
      r'0–2 m：$F=12$ N 的水平線；2–5 m：$F=4.0$ N 的水平線 \quad 1\\5–7 m：$F=0$ \quad 1', r'0–2 m: horizontal line at $F=12$ N; 2–5 m: horizontal line at $F=4.0$ N \quad 1\\5–7 m: $F=0$ \quad 1', '1+1',
      **gfig(8, 0, 14, 1, 2, yl=1)),
    P(1, 2, r'在 $s=5$ m 至 $s=7$ m 期間，手推車仍在移動。這段期間 $F$ 有何改變？', r'From $s=5$ m to $s=7$ m the trolley is still moving. What has happened to $F$ during this interval?',
      r'$W$ 不再增加，$F$ 已變為零（被移去） \quad 1', r'$W$ no longer increases, so $F$ has become zero (removed) \quad 1', '1')],
   **gfig(8, 0, 40, 1, 4, yl=2, ylab=r'$W$ / J', lines=[[(0, 0), (2, 24), (5, 36), (7, 36)]]))

# ---------- 功 S（7 題）----------
s(1, 2, 3, r'一個水平力 $F$ 推動一個木箱沿水平地面移動。$F$ 隨位移 $s$ 的變化如下圖所示。求 $F$ 在這 3.2 m 內所做的功。',
  r'A horizontal force $F$ pushes a box along a horizontal floor. The graph shows how $F$ varies with the displacement $s$. Find the work done by $F$ over these 3.2 m.',
  r'$W$ = 面積 $=45\times3.2$ \quad 1M\\$=%s$ J \quad 1A' % g(45 * 3.2), r'$W$ = area $=45\times3.2$ \quad 1M\\$=%s$ J \quad 1A' % g(45 * 3.2),
  **gfig(4, 0, 50, 0.4, 5, xl=2, yl=2, lines=[[(0, 45), (3.2, 45), (3.2, 0)]]))

W = 2.5 * G * 1.6
s(1, 2, 3, r'一名學生把一本質量為 2.5 kg 的字典由桌面慢慢提到比桌面高 1.6 m 的書架上。求學生對字典所做的功。' + GG,
  r'A student slowly lifts a dictionary of mass 2.5 kg from a desk to a shelf 1.6 m above the desk. Find the work done by the student on the dictionary.' + GE,
  r'$W=mgh=2.5\times9.81\times1.6$ \quad 1M\\$=%s$ J \quad 1A' % sf(W), r'$W=mgh=2.5\times9.81\times1.6$ \quad 1M\\$=%s$ J \quad 1A' % sf(W))

W = 0.5 * 180 * 0.50
s(2, 2, 3, r'一名射箭手把弓弦慢慢向後拉。拉力 $F$ 隨弓弦被拉後的距離 $x$ 的變化如下圖所示。求把弓弦拉後 0.50 m 所做的功。',
  r'An archer slowly draws back a bowstring. The graph shows how the pulling force $F$ varies with the distance $x$ the string is drawn back. Find the work done in drawing the string back by 0.50 m.',
  r'$W=\frac{1}{2}\times180\times0.50$ \quad 1M\\$=%s$ J \quad 1A' % g(W), r'$W=\frac{1}{2}\times180\times0.50$ \quad 1M\\$=%s$ J \quad 1A' % g(W),
  **gfig(0.6, 0, 200, 0.05, 20, xlab=r'$x$ / m', xl=2, yl=2, sc=0.4, lines=[[(0, 0), (0.5, 180)]]))

W = 120 * 40 * math.cos(math.radians(25))
s(2, 2, 3, r'一隻雪橇犬用一條與水平成 $25^\circ$ 的繩拉着雪橇沿水平雪地前進 40 m，繩的張力為 120 N。求張力對雪橇所做的功。',
  r'A sled dog pulls a sledge 40 m along horizontal snow with a rope at $25^\circ$ to the horizontal. The tension in the rope is 120 N. Find the work done by the tension on the sledge.',
  r'$W=Fs\cos\theta=120\times40\times\cos25^\circ$ \quad 1M\\$=%s$ J \quad 1A' % sci(W), r'$W=Fs\cos\theta=120\times40\times\cos25^\circ$ \quad 1M\\$=%s$ J \quad 1A' % sci(W))

W = 0.5 * (50 + 20) * 6
s(2, 3, 4, r'一個沿運動方向的力 $F$ 作用於一部小車，$F$ 隨位移 $s$ 的變化如下圖所示。(i) 求 $F$ 在這 6.0 m 內所做的功。(ii) 若改用一個恆力在相同位移內做相同的功，這個恆力是多少？',
  r'A force $F$ acts on a cart along its direction of motion and varies with the displacement $s$ as shown. (i) Find the work done by $F$ over these 6.0 m. (ii) If a constant force is used instead to do the same work over the same displacement, what is this constant force?',
  r'(i) $W=\frac{1}{2}(50+20)(6.0)$ \quad 1M\\$=%s$ J \quad 1A\\(ii) $F=\dfrac{210}{6.0}=%s$ N \quad 1A' % (g(W), g(W / 6)),
  r'(i) $W=\frac{1}{2}(50+20)(6.0)$ \quad 1M\\$=%s$ J \quad 1A\\(ii) $F=\dfrac{210}{6.0}=%s$ N \quad 1A' % (g(W), g(W / 6)),
  **gfig(7, 0, 60, 1, 10, lines=[[(0, 50), (6, 20), (6, 0)]]))

W = 70 * G * 40
s(2, 2, 3, r'一名質量為 70 kg 的滑雪者沿一條長 250 m 的彎曲雪道滑下，起點比終點高 40 m。求重力在這過程中對滑雪者所做的功。' + GG,
  r'A skier of mass 70 kg slides down a winding ski run of length 250 m. The starting point is 40 m higher than the finishing point. Find the work done by gravity on the skier during this journey.' + GE,
  r'只考慮豎直位移：$W=mgh=70\times9.81\times40$ \quad 1M\\$=%s$ J \quad 1A' % sci(W), r'Only the vertical displacement matters: $W=mgh=70\times9.81\times40$ \quad 1M\\$=%s$ J \quad 1A' % sci(W))

Wp = 200 * 3.0 * math.cos(math.radians(20))
Wg = -150 * 3.0 * math.sin(math.radians(20))
s(3, 3, 4, r'一個重 150 N 的木箱被一個 200 N 的水平推力沿一個與水平成 $20^\circ$ 的斜面推上 3.0 m（沿斜面量度）。求 (i) 推力所做的功；(ii) 重力所做的功。',
  r'A box of weight 150 N is pushed 3.0 m (measured along the incline) up an incline at $20^\circ$ to the horizontal by a horizontal force of 200 N. Find (i) the work done by the push; (ii) the work done by gravity.',
  r'(i) 推力與位移成 $20^\circ$：$W=200\times3.0\times\cos20^\circ=%s$ J \quad 1M+1A\\(ii) 上升高度 $=3.0\sin20^\circ$，$W_g=-150\times3.0\sin20^\circ=%s$ J \quad 1A' % (sf(Wp), sf(Wg)),
  r'(i) The push makes $20^\circ$ with the displacement: $W=200\times3.0\times\cos20^\circ=%s$ J \quad 1M+1A\\(ii) Height risen $=3.0\sin20^\circ$, $W_g=-150\times3.0\sin20^\circ=%s$ J \quad 1A' % (sf(Wp), sf(Wg)))


# #####################################################################
# 課題二：動能（ke）
# #####################################################################
T = 'ke'
KEL = r'KE / J'

# ---------- 動能 MC（17 題）----------
m, v = 1200, 15
KE = 0.5 * m * v * v
mc(1, r'一輛質量為 1200 kg 的汽車以 15 %s 行駛。汽車的動能是多少？' % MS,
   r'A car of mass 1200 kg travels at 15 %s. What is its kinetic energy?' % MS,
   r'$%s$ J' % sci(KE), [r'$%s$ J' % sci(2 * KE), r'$%s$ J' % sci(0.5 * m * v), r'$%s$ J' % sci(m * v)], 'B',
   r'$\text{KE}=\frac{1}{2}mv^2=\frac{1}{2}(1200)(15)^2=%s$ J。A：漏了 $\frac{1}{2}$；C：$v$ 沒有平方；D：計算了 $mv$。' % sci(KE),
   r'$\text{KE}=\frac{1}{2}mv^2=\frac{1}{2}(1200)(15)^2=%s$ J. A: $\frac{1}{2}$ omitted; C: $v$ not squared; D: $mv$ calculated.' % sci(KE))

mcg(1, r'下列哪一幅線圖最能顯示一件物件的動能 KE 隨其速率 $v$ 的變化？',
    r'Which of the following graphs best shows how the kinetic energy KE of an object varies with its speed $v$?',
    'C', r'$\text{KE}=\frac{1}{2}mv^2$，KE 與 $v^2$ 成正比，線圖是由原點出發、愈來愈陡的曲線（拋物線）。A 表示 KE 與 $v$ 成正比；B 的斜率愈來愈小；D 表示 KE 不變。',
    r'$\text{KE}=\frac{1}{2}mv^2$, so KE is directly proportional to $v^2$: a curve from the origin getting steeper (a parabola). A shows KE proportional to $v$; B has a decreasing slope; D shows constant KE.',
    **pfig([{'y': 'KE', 'lines': [UP]}, {'y': 'KE', 'lines': [SQRT]}, {'y': 'KE', 'lines': [CUP]}, {'y': 'KE', 'lines': [FLAT]}]))

mc(1, r'一名學生量度一件質量為 $m$ 的物件在不同速率 $v$ 時的動能 KE，並畫出 KE 對 $v^2$ 的線圖，得到一條穿過原點的直線。該直線的斜率等於',
   r'A student measures the kinetic energy KE of an object of mass $m$ at different speeds $v$ and plots a graph of KE against $v^2$. A straight line through the origin is obtained. The slope of the line equals',
   r'$\dfrac{m}{2}$', [r'$m$', r'$2m$', r'$\dfrac{1}{2m}$'], 'D',
   r'$\text{KE}=\frac{1}{2}m(v^2)$，與 $y=kx$ 比較，斜率 $k=\dfrac{m}{2}$。A、B 漏了或倒用了 $\frac{1}{2}$；C：誤把 $m$ 放在分母。',
   r'$\text{KE}=\frac{1}{2}m(v^2)$. Comparing with $y=kx$, the slope $k=\dfrac{m}{2}$. A, B: the $\frac{1}{2}$ omitted or misused; C: $m$ wrongly put in the denominator.')

opts4 = [(60, 8.0, ('一名 60 kg 的跑手以 8.0 %s 奔跑' % MS, 'a 60 kg runner running at 8.0 %s' % MS)),
         (0.010, 400, ('一顆 0.010 kg 的子彈以 400 %s 飛行' % MS, 'a 0.010 kg bullet flying at 400 %s' % MS)),
         (1000, 2.0, ('一輛 1000 kg 的汽車以 2.0 %s 緩慢移動' % MS, 'a 1000 kg car moving slowly at 2.0 %s' % MS)),
         (0.15, 40, ('一個 0.15 kg 的棒球以 40 %s 飛行' % MS, 'a 0.15 kg baseball flying at 40 %s' % MS))]
kes = [0.5 * a * b * b for a, b, _ in opts4]
assert max(kes) == kes[2]
mc(1, r'下列哪一件物件的動能最大？', r'Which of the following has the greatest kinetic energy?',
   opts4[2][2], [opts4[0][2], opts4[1][2], opts4[3][2]], 'C',
   r'動能分別為：跑手 %s J、子彈 %s J、汽車 %s J、棒球 %s J。汽車速率雖小，但質量很大，動能最大。' % tuple(g(k) for k in kes),
   r'The kinetic energies are: runner %s J, bullet %s J, car %s J, baseball %s J. Although the car is slow, its mass is very large, so its KE is the greatest.' % tuple(g(k) for k in kes))

mc(1, r'一個球被豎直向上拋出。不計空氣阻力，球到達最高點的一刻，下列哪一項是正確的？',
   r'A ball is thrown vertically upwards. Neglecting air resistance, which of the following is correct at the instant the ball reaches its highest point?',
   ('球的動能為零', 'The kinetic energy of the ball is zero.'),
   [('球的重力勢能為零', 'The gravitational potential energy of the ball is zero.'),
    ('球的動能最大', 'The kinetic energy of the ball is maximum.'),
    ('球的動能和重力勢能都為零', 'Both the kinetic energy and the gravitational potential energy of the ball are zero.')], 'A',
   r'在最高點，球的速率為零，所以動能為零；此時重力勢能最大，不是零。',
   r'At the highest point the speed of the ball is zero, so its KE is zero; its gravitational PE is then maximum, not zero.')

# K6 中：KE–v² 圖求質量
mm = 2 * 75 / 50
mc(2, r'下圖顯示一部手推車的動能 KE 對其速率平方 $v^2$ 的線圖。手推車的質量是多少？',
   r'The graph shows the kinetic energy KE of a trolley against the square of its speed $v^2$. What is the mass of the trolley?',
   sf(mm, 2) + ' kg', [sf(mm / 2, 2) + ' kg', sf(mm * 2, 2) + ' kg', sf(1 / (75 / 50), 2) + ' kg'], 'A',
   r'斜率 $=\dfrac{75}{50}=1.5$ kg $=\dfrac{m}{2}$，所以 $m=%s$ kg。B：把斜率當作質量；C：乘了 4；D：斜率倒數。' % sf(mm, 2),
   r'Slope $=\dfrac{75}{50}=1.5$ kg $=\dfrac{m}{2}$, so $m=%s$ kg. B: slope taken as the mass; C: multiplied by 4; D: reciprocal of the slope.' % sf(mm, 2),
   **gfig(60, 0, 90, 5, 10, xlab=r'$v^2$ / m$^2$ s$^{-2}$', ylab=KEL, xl=2, yl=1, sc=0.42, lines=[[(0, 0), (55, 82.5)]],
          marks=[(50, 75, '', 'right')]))

# K7 中：合力 F–s 圖 → 速率
m = 2.0
Wn = 6 * 3 + 0.5 * 6 * 2
v = math.sqrt(2 * Wn / m)
mc(2, r'一件質量為 2.0 kg 的物件由靜止開始沿直線運動。作用於物件的合力 $F$ 隨位移 $s$ 的變化如下圖所示。物件在 $s=5$ m 時的速率是多少？',
   r'An object of mass 2.0 kg starts from rest and moves along a straight line. The graph shows how the resultant force $F$ on the object varies with the displacement $s$. What is the speed of the object at $s=5$ m?',
   sf(v) + ' ' + MS, [sf(math.sqrt(2 * 18 / m)) + ' ' + MS, sf(math.sqrt(Wn / m)) + ' ' + MS, sf(math.sqrt(2 * Wn)) + ' ' + MS], 'D',
   r'合力所做的功 = 面積 $=6\times3+\frac{1}{2}\times6\times2=24$ J = 動能增加。$\frac{1}{2}(2.0)v^2=24$，$v=%s$ %s。A：漏了三角形部分；B：漏了 KE 公式中的 $\frac{1}{2}$；C：漏了質量。' % (sf(v), MS),
   r'Work done by the resultant force = area $=6\times3+\frac{1}{2}\times6\times2=24$ J = gain in KE. $\frac{1}{2}(2.0)v^2=24$, $v=%s$ %s. A: triangle omitted; B: $\frac{1}{2}$ in the KE formula omitted; C: mass omitted.' % (sf(v), MS),
   **gfig(6, 0, 8, 1, 1, yl=2, lines=[[(0, 6), (3, 6), (5, 0)]]))

# K8 中：KE–s 圖斜率 = 摩擦力
mc(2, r'一個木塊在粗糙水平地面上滑行。下圖顯示木塊的動能 KE 隨其位移 $s$ 的變化。地面對木塊的摩擦力是多少？',
   r'A block slides on a rough horizontal floor. The graph shows how the kinetic energy KE of the block varies with its displacement $s$. What is the friction acting on the block by the floor?',
   '5.0 N', ['320 N', '0.20 N', '10 N'], 'A',
   r'摩擦力所做的功等於動能的減少：$f\times8.0=40$，$f=5.0$ N（即 KE–$s$ 圖斜率的大小）。B：$40\times8$；C：斜率倒數；D：多乘了 2。',
   r'The work done by friction equals the loss in KE: $f\times8.0=40$, $f=5.0$ N (the magnitude of the slope of the KE–$s$ graph). B: $40\times8$; C: reciprocal of the slope; D: multiplied by 2.',
   **gfig(9, 0, 45, 1, 5, ylab=KEL, yl=1, lines=[[(0, 40), (8, 0)]]))
Q[-1]['opts'] = ['320 N', '5.0 N', '0.20 N', '10 N']; Q[-1]['answer'] = 'B'
CHECK[-1] = (Q[-1]['opts'], '5.0 N', 'B')
Q[-1]['why_zh'] = Q[-1]['why_zh'].replace('B：$40\\times8$；C：斜率倒數；D', 'A：$40\\times8$；C：斜率倒數；D')
Q[-1]['why_en'] = Q[-1]['why_en'].replace('B: $40\\times8$; C: reciprocal of the slope; D', 'A: $40\\times8$; C: reciprocal of the slope; D')

# K9 中：KE–h 圖求質量
m = 12 / (G * 2.4)
mc(2, r'一個球由地面豎直向上拋出。不計空氣阻力，下圖顯示球的動能 KE 隨它離地高度 $h$ 的變化。球的質量是多少？' + GG,
   r'A ball is thrown vertically upwards from the ground. Neglecting air resistance, the graph shows how the kinetic energy KE of the ball varies with its height $h$ above the ground. What is the mass of the ball?' + GE,
   sf(m, 2) + ' kg', [sf(12 / 2.4, 2) + ' kg', sf(12 / G, 2) + ' kg', sf(2.4 / 12, 2) + ' kg'], 'C',
   r'在最高點 KE 全部變為勢能：$mg(2.4)=12$，$m=\dfrac{12}{9.81\times2.4}=%s$ kg。A：漏了 $g$；B：漏了高度；D：$2.4\div12$。' % sf(m, 2),
   r'At the top all the KE has become PE: $mg(2.4)=12$, $m=\dfrac{12}{9.81\times2.4}=%s$ kg. A: $g$ omitted; B: height omitted; D: $2.4\div12$.' % sf(m, 2),
   **gfig(3, 0, 14, 0.2, 1, xlab=r'$h$ / m', ylab=KEL, xl=2, yl=2, sc=0.4, lines=[[(0, 12), (2.4, 0)]]))
Q[-1]['opts'] = [sf(12 / 2.4, 2) + ' kg', sf(12 / G, 2) + ' kg', sf(m, 2) + ' kg', sf(2.4 / 12, 2) + ' kg']
CHECK[-1] = (Q[-1]['opts'], sf(m, 2) + ' kg', 'C')

# K10 中：能量–高度圖（KE = 3 PE）
m, H = 0.50, 8.0
E = m * G * H
mc(2, r'一塊質量為 0.50 kg 的石頭由離地 8.0 m 處靜止落下。不計空氣阻力，下圖顯示石頭的重力勢能 PE 及動能 KE 隨離地高度 $h$ 的變化（以地面為 PE 的參考水平）。石頭在哪一個高度時，動能是勢能的 3 倍？',
   r'A stone of mass 0.50 kg is dropped from rest at 8.0 m above the ground. Neglecting air resistance, the graph shows how its gravitational potential energy PE and kinetic energy KE vary with its height $h$ above the ground (taking the ground as the reference level for PE). At what height is the KE of the stone 3 times its PE?',
   '2.0 m', ['6.0 m', '2.7 m', '4.0 m'], 'D',
   r'總能量不變 $=E$。KE $=3$PE 時，PE $=\frac{1}{4}E$，$h=\frac{1}{4}\times8.0=2.0$ m。A：把 PE 和 KE 調轉；B：$8.0\div3$；C：KE = PE 的高度。',
   r'Total energy is constant $=E$. When KE $=3$PE, PE $=\frac{1}{4}E$, so $h=\frac{1}{4}\times8.0=2.0$ m. A: PE and KE swapped; B: $8.0\div3$; C: the height where KE = PE.',
   **gfig(9, 0, 45, 1, 5, xlab=r'$h$ / m', ylab=('能量 / J', 'Energy / J'), yl=1,
          lines=[([(0, 0), (8, E)], 'very thick'), ([(0, E), (8, 0)], 'very thick,dashed')],
          extra=lambda X, Y, L: r'\node[right,inner sep=2pt] at (%.3f,%.3f) {PE};\node[above right,inner sep=2pt] at (%.3f,%.3f) {KE};' % (X(8), Y(E), X(1.0), Y(E * 7 / 8))))
Q[-1]['opts'] = ['6.0 m', '2.7 m', '4.0 m', '2.0 m']
CHECK[-1] = (Q[-1]['opts'], '2.0 m', 'D')

# K11 中：剎車判斷題
mst(2, r'一輛汽車以恆定的剎車力由速率 $v$ 減速至停下。下列哪些陳述是正確的？\\(1) 剎車距離與 $v^2$ 成正比。\\(2) 汽車的動能隨行駛距離均勻減少（KE 對距離的線圖是直線）。\\(3) 剎車所需的時間與 $v^2$ 成正比。',
    r'A car is brought to rest from speed $v$ by a constant braking force. Which of the following statements are correct?\\(1) The braking distance is directly proportional to $v^2$.\\(2) The KE of the car decreases uniformly with the distance travelled (the graph of KE against distance is a straight line).\\(3) The braking time is directly proportional to $v^2$.',
    '12', ['1', '13', '123'], 'B',
    r'(1) 對：$Fd=\frac{1}{2}mv^2$，$d\propto v^2$。(2) 對：每走 1 m，剎車力做同樣多的負功，KE 均勻減少。(3) 錯：減速度不變，$t=\dfrac{v}{a}\propto v$。',
    r'(1) Correct: $Fd=\frac{1}{2}mv^2$, so $d\propto v^2$. (2) Correct: for every metre, the braking force does the same negative work, so KE decreases uniformly. (3) Wrong: the deceleration is constant, so $t=\dfrac{v}{a}\propto v$.')

# K12 中：兩條 KE–v 曲線
mP, mQ = 2.0, 1.0
mc(2, r'下圖顯示兩部小車 P 和 Q 的動能 KE 隨速率 $v$ 的變化。當兩部小車的動能都是 18 J 時，P 與 Q 的速率之比 $v_\text{P}:v_\text{Q}$ 是多少？',
   r'The graph shows how the kinetic energies KE of two carts P and Q vary with their speeds $v$. When both carts have a KE of 18 J, what is the ratio of their speeds $v_\text{P}:v_\text{Q}$?',
   r'$1:\sqrt{2}$', [r'$1:2$', r'$2:1$', r'$\sqrt{2}:1$'], 'A',
   r'由圖：$v=4$ %s 時，P 的 KE 為 16 J，Q 的為 8 J，所以 $m_\text{P}=2.0$ kg，$m_\text{Q}=1.0$ kg。KE 相同時 $v\propto\dfrac{1}{\sqrt{m}}$，$v_\text{P}:v_\text{Q}=1:\sqrt{2}$（即 4.24 %s 和 6.0 %s）。B：以為 $v\propto\dfrac{1}{m}$；C、D：比例倒轉。' % (MS, MS, MS),
   r'From the graph, at $v=4$ %s P has 16 J and Q has 8 J, so $m_\text{P}=2.0$ kg and $m_\text{Q}=1.0$ kg. For the same KE, $v\propto\dfrac{1}{\sqrt{m}}$, so $v_\text{P}:v_\text{Q}=1:\sqrt{2}$ (i.e. 4.24 %s and 6.0 %s). B: $v\propto\dfrac{1}{m}$ assumed; C, D: ratio inverted.' % (MS, MS, MS),
   **gfig(6.5, 0, 40, 0.5, 4, xlab=r'$v$ / m s$^{-1}$', ylab=KEL, xl=2, yl=1,
          lines=[(fpts(lambda v: 0.5 * mP * v * v, 0, 6.2), 'very thick'), (fpts(lambda v: 0.5 * mQ * v * v, 0, 6.4), 'very thick,dashed')],
          extra=lambda X, Y, L: r'\node[left,inner sep=3pt] at (%.3f,%.3f) {P};\node[right,inner sep=3pt] at (%.3f,%.3f) {Q};' % (X(4.6), Y(23), X(6.4), Y(20.5))))
Q[-1]['opts'] = [r'$1:\sqrt{2}$', r'$1:2$', r'$2:1$', r'$\sqrt{2}:1$']

# K13 中：KE–t 選圖
mcg(2, r'一部手推車由靜止開始以勻加速度沿直線運動。下列哪一幅線圖最能顯示手推車的動能 KE 隨時間 $t$ 的變化？',
    r'A trolley starts from rest and moves along a straight line with uniform acceleration. Which of the following graphs best shows how the KE of the trolley varies with time $t$?',
    'B', r'$v=at$，所以 $\text{KE}=\frac{1}{2}m(at)^2\propto t^2$：由原點出發、愈來愈陡的曲線。A 表示 KE $\propto t$（即 $v\propto\sqrt{t}$）；C、D 的斜率愈來愈小。',
    r'$v=at$, so $\text{KE}=\frac{1}{2}m(at)^2\propto t^2$: a curve from the origin getting steeper. A means KE $\propto t$ (i.e. $v\propto\sqrt{t}$); C and D have decreasing slopes.',
    **pfig([{'y': 'KE', 'x': '$t$', 'lines': [UP]}, {'y': 'KE', 'x': '$t$', 'lines': [CUP]}, {'y': 'KE', 'x': '$t$', 'lines': [SQRT]},
            {'y': 'KE', 'x': '$t$', 'lines': [CDN]}]))

# K14 中：網球拍
m = 0.060
Wr = 0.5 * m * (30 ** 2 - 20 ** 2)
mc(2, r'一個質量為 0.060 kg 的網球以 20 %s 飛向一塊球拍，被球拍以 30 %s 反方向擊回。球拍對網球所做的淨功是多少？' % (MS, MS),
   r'A tennis ball of mass 0.060 kg flies towards a racket at 20 %s and is hit back in the opposite direction at 30 %s. What is the net work done by the racket on the ball?' % (MS, MS),
   J(Wr, 2), [J(0.5 * m * (900 + 400), 2), J(0.5 * m * 10 ** 2, 2), J(0.5 * m * 900, 2)], 'C',
   r'功 = 動能改變 $=\frac{1}{2}(0.060)(30^2-20^2)=%s$ J。動能是純量，與方向無關。A：把兩個動能相加；B：用了速率之差 10 %s 計算；D：漏了最初的動能。' % (g(Wr), MS),
   r'Work done = change in KE $=\frac{1}{2}(0.060)(30^2-20^2)=%s$ J. KE is a scalar and does not depend on direction. A: the two KEs added; B: the difference in speed, 10 %s, used; D: initial KE ignored.' % (g(Wr), MS))
Q[-1]['opts'] = [J(0.5 * m * (900 + 400), 2), J(0.5 * m * 10 ** 2, 2), J(Wr, 2), J(0.5 * m * 900, 2)]
CHECK[-1] = (Q[-1]['opts'], J(Wr, 2), 'C')

# K16 難：合力先正後負，有初速
m, u = 0.50, 2.0
KE0 = 0.5 * m * u * u
Wn = 4 * 2 + 0.5 * 4 * 2 - 0.5 * 4 * 2
KE6 = KE0 + Wn
v6 = math.sqrt(2 * KE6 / m)
ok(v6, 6.0)
mc(3, r'一件質量為 0.50 kg 的物件以 2.0 %s 沿直線運動。在 $s=0$ 至 $s=6$ m 期間，作用於物件的合力 $F$（以運動方向為正）隨位移 $s$ 的變化如下圖所示。物件在 $s=6$ m 時的速率是多少？' % MS,
   r'An object of mass 0.50 kg moves along a straight line at 2.0 %s. From $s=0$ to $s=6$ m, the resultant force $F$ on it (taking the direction of motion as positive) varies with the displacement $s$ as shown. What is the speed of the object at $s=6$ m?' % MS,
   sf(v6, 2) + ' ' + MS, [sf(math.sqrt(2 * Wn / m)) + ' ' + MS, sf(math.sqrt(2 * (KE0 + 16) / m)) + ' ' + MS, sf(math.sqrt(KE6 / m)) + ' ' + MS], 'A',
   r'淨功 = 上方面積 − 下方面積 $=(8+4)-4=8$ J。初動能 $=\frac{1}{2}(0.50)(2.0)^2=1$ J，所以 $s=6$ m 時 KE $=9$ J，$v=\sqrt{\dfrac{2\times9}{0.50}}=6.0$ %s。B：漏了初動能；C：把下方面積當作正功；D：漏了 KE 公式中的 $\frac{1}{2}$。' % MS,
   r'Net work = area above − area below $=(8+4)-4=8$ J. Initial KE $=\frac{1}{2}(0.50)(2.0)^2=1$ J, so KE at $s=6$ m is 9 J and $v=\sqrt{\dfrac{2\times9}{0.50}}=6.0$ %s. B: initial KE ignored; C: the area below the axis taken as positive work; D: $\frac{1}{2}$ in the KE formula omitted.' % MS,
   **gfig(6.5, -5, 5, 0.5, 1, xl=2, lines=[[(0, 4), (2, 4), (6, -4), (6, 0)]]))

# K17 難：上拋有空氣阻力（KE–h 圖）
m, K0, hm = 1.0, 20.0, 1.6
f = (K0 - m * G * hm) / hm
mc(3, r'一個質量為 1.0 kg 的球由地面豎直向上拋出，球受空氣阻力作用。下圖顯示球上升時的動能 KE 隨離地高度 $h$ 的變化。球在上升期間所受的平均空氣阻力是多少？' + GG,
   r'A ball of mass 1.0 kg is thrown vertically upwards from the ground and is acted on by air resistance. The graph shows how the KE of the ball varies with its height $h$ above the ground while it rises. What is the average air resistance on the ball during the rise?' + GE,
   sf(f, 2) + ' N', [sf(K0 / hm, 3) + ' N', '9.8 N', sf(K0 / hm + G, 2) + ' N'], 'D',
   r'最高點的勢能 $=mgh=1.0\times9.81\times1.6=%s$ J；損失的能量 $=20-%s=%s$ J $=f\times1.6$，$f=%s$ N。A：KE–$h$ 圖斜率的大小（即重量與阻力之和）；B：只是重量；C：把斜率再加上重量。' % (sf(m * G * hm), sf(m * G * hm), sf(K0 - m * G * hm), sf(f, 2)),
   r'PE at the top $=mgh=1.0\times9.81\times1.6=%s$ J; energy lost $=20-%s=%s$ J $=f\times1.6$, so $f=%s$ N. A: the magnitude of the slope of the KE–$h$ graph (weight plus air resistance); B: the weight only; C: the slope plus the weight.' % (sf(m * G * hm), sf(m * G * hm), sf(K0 - m * G * hm), sf(f, 2)),
   **gfig(2.0, 0, 22, 0.2, 2, xlab=r'$h$ / m', ylab=KEL, xl=2, yl=2, sc=0.45, lines=[[(0, 20), (1.6, 0)]]))

# K18 難：判斷題
mst(3, r'兩個木塊 X 和 Y 的質量分別為 $m$ 和 $4m$，它們以相同的動能在同一粗糙水平面上滑行，所受的摩擦力大小相同。下列哪些陳述是正確的？\\(1) X 和 Y 滑行至停下的距離相同。\\(2) Y 的初速率是 X 的一半。\\(3) X 和 Y 滑行至停下所需的時間相同。',
    r'Two blocks X and Y of masses $m$ and $4m$ slide with the same KE on the same rough horizontal surface, and the frictional forces on them are of the same magnitude. Which of the following statements are correct?\\(1) X and Y slide the same distance before stopping.\\(2) The initial speed of Y is half that of X.\\(3) X and Y take the same time to stop.',
    '12', ['1', '2', '123'], 'C',
    r'(1) 對：$fd=\text{KE}$，$f$ 及 KE 相同，$d$ 相同。(2) 對：KE 相同時 $v\propto\dfrac{1}{\sqrt{m}}$，$v_Y=\frac{1}{2}v_X$。(3) 錯：$d=\frac{1}{2}vt$，$d$ 相同而 $v_Y$ 較小，所以 Y 需時較長（是 X 的 2 倍）。',
    r'(1) Correct: $fd=\text{KE}$; with the same $f$ and KE, $d$ is the same. (2) Correct: for the same KE, $v\propto\dfrac{1}{\sqrt{m}}$, so $v_Y=\frac{1}{2}v_X$. (3) Wrong: $d=\frac{1}{2}vt$; $d$ is the same but $v_Y$ is smaller, so Y takes longer (twice as long as X).')

# ---------- 動能 SQ（10 題）----------
vs = [0.50, 1.0, 1.5, 2.0]
m = 0.80
kes = [0.5 * m * v * v for v in vs]
sq(1, r'一名學生量度一部手推車在不同速率 $v$ 時的動能 KE，部分結果記錄如下表。',
   r'A student measures the kinetic energy KE of a trolley at different speeds $v$. Some of the results are recorded in the table.',
   [P(2, 3, r'求手推車的質量。', r'Find the mass of the trolley.', r'$0.40=\frac{1}{2}m(1.0)^2$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m, 2), r'$0.40=\frac{1}{2}m(1.0)^2$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m, 2), '1M+1A'),
    P(1, 2, r'求表中缺少的數值 X。', r'Find the missing value X in the table.', r'$X=\frac{1}{2}(0.80)(1.5)^2=%s$ J \quad 1A' % sf(kes[2], 2), r'$X=\frac{1}{2}(0.80)(1.5)^2=%s$ J \quad 1A' % sf(kes[2], 2), '1A'),
    P(1, 2, r'若手推車的速率增至 4.0 %s，它的動能是多少？' % MS, r'If the speed of the trolley increases to 4.0 %s, what is its KE?' % MS,
      r'速率是 2.0 %s 時的 2 倍，KE 為 4 倍：$4\times1.6=%s$ J \quad 1A' % (MS, sf(4 * kes[3], 2)), r'Twice the speed at 2.0 %s, so 4 times the KE: $4\times1.6=%s$ J \quad 1A' % (MS, sf(4 * kes[3], 2)), '1A')],
   **tfig([(r'$v$ / m s$^{-1}$', ['0.50', '1.0', '1.5', '2.0']), ('KE / J', ['0.10', '0.40', 'X', '1.6'])], cw=1.2, hw=2.4))
ok(kes[0], 0.10); ok(kes[1], 0.40); ok(kes[3], 1.6)

m, u, v = 900, 10, 20
K1, K2 = 0.5 * m * u * u, 0.5 * m * v * v
sq(1, r'一輛質量為 900 kg 的汽車在一段直路上由 10 %s 加速至 20 %s。' % (MS, MS),
   r'A car of mass 900 kg speeds up from 10 %s to 20 %s along a straight road.' % (MS, MS),
   [P(1, 2, r'求汽車最初的動能。', r'Find the initial KE of the car.', r'$\frac{1}{2}(900)(10)^2=%s$ J \quad 1A' % sci(K1, 2), r'$\frac{1}{2}(900)(10)^2=%s$ J \quad 1A' % sci(K1, 2), '1A'),
    P(2, 3, r'求汽車動能的增加。', r'Find the gain in KE of the car.', r'$\frac{1}{2}(900)(20^2-10^2)$ \quad 1M\\$=%s$ J \quad 1A' % sci(K2 - K1), r'$\frac{1}{2}(900)(20^2-10^2)$ \quad 1M\\$=%s$ J \quad 1A' % sci(K2 - K1), '1M+1A'),
    P(1, 2, r'作用於汽車的合力在這期間做了多少功？', r'How much work is done by the resultant force on the car during this time?', r'$%s$ J（等於動能的增加） \quad 1A' % sci(K2 - K1), r'$%s$ J (equal to the gain in KE) \quad 1A' % sci(K2 - K1), '1A'),
    P(1, 2, r'有人說：「速率加倍，所以動能的增加等於最初的動能。」指出這說法的錯處。', r'Someone says, ‘The speed is doubled, so the gain in KE equals the initial KE.’ Point out what is wrong with this statement.',
      r'KE 與 $v^2$ 成正比，速率加倍時 KE 變為 4 倍，增加的是最初 KE 的 3 倍 \quad 1', r'KE is proportional to $v^2$; doubling the speed makes KE 4 times as large, so the gain is 3 times the initial KE \quad 1', '1')])

L_, t_, m = 0.050, 0.025, 0.80
v = L_ / t_
K = 0.5 * m * v * v
lg = lambda L: (
    PIC + r'\draw[thick] (-0.5,0) -- (7.5,0);'
    r'\draw[thick,fill=gray!15] (0.6,0.25) rectangle (2.8,0.85); \draw[fill=white] (1.0,0.13) circle (0.12) (2.4,0.13) circle (0.12);'
    r'\draw[line width=1.6pt] (1.7,0.85) -- (1.7,1.6); \node[above,font=\footnotesize] at (1.7,1.6) {%s};' % tr(L, ('紙卡', 'card')) +
    r'\draw[thick,fill=white] (4.6,0.9) rectangle (5.0,2.0) (5.6,0.9) rectangle (6.0,2.0); \draw[thick] (4.6,2.0) -- (6.0,2.0);'
    r'\draw[dashed] (5.0,1.3) -- (5.6,1.3); \node[above,font=\footnotesize] at (5.3,2.0) {%s};' % tr(L, ('光閘', 'light gate')) +
    r'\draw[line width=1.1pt,-{Stealth[length=2.5mm]}] (2.9,0.55) -- (3.9,0.55) node[right,inner sep=2pt] {$v$};' + END)
sq(1, r'一部質量為 0.80 kg 的手推車在水平跑道上移動，車上裝有一張闊 5.0 cm 的紙卡。紙卡通過一個光閘，光閘記錄紙卡遮光的時間為 0.025 s，如下圖所示。',
   r'A trolley of mass 0.80 kg carrying a card of width 5.0 cm moves along a horizontal runway. The card passes through a light gate, which records that the card blocks the light for 0.025 s, as shown.',
   [P(1, 2, r'求手推車通過光閘時的速率。', r'Find the speed of the trolley as it passes through the light gate.', r'$v=\dfrac{0.050}{0.025}=%s$ %s \quad 1A' % (sf(v, 2), MS), r'$v=\dfrac{0.050}{0.025}=%s$ %s \quad 1A' % (sf(v, 2), MS), '1A'),
    P(2, 3, r'求手推車此時的動能。', r'Find the KE of the trolley at this moment.', r'$\frac{1}{2}(0.80)(2.0)^2$ \quad 1M\\$=%s$ J \quad 1A' % sf(K, 2), r'$\frac{1}{2}(0.80)(2.0)^2$ \quad 1M\\$=%s$ J \quad 1A' % sf(K, 2), '1M+1A'),
    P(1, 2, r'若改用一張闊 2.0 cm 的紙卡，量得的速率會更接近手推車在光閘位置的瞬時速率。解釋原因。', r'If a card of width 2.0 cm is used instead, the measured speed would be closer to the instantaneous speed of the trolley at the light gate. Explain why.',
      r'量得的是紙卡通過期間的平均速率；紙卡較窄，時間間隔較短，平均速率更接近瞬時速率 \quad 1', r'The measured value is the average speed while the card passes; a narrower card gives a shorter time interval, so the average speed is closer to the instantaneous speed \quad 1', '1')],
   fig_zh=lg('zh'), fig_en=lg('en'))

# KS4 中：KE–s 圖（推動後放手）
m = 2.0
fr = 30 / 3
Fp = 30 / 5 + fr
vmax = math.sqrt(2 * 30 / m)
sq(2, r'一個質量為 2.0 kg 的木箱靜止在粗糙水平地面上。一名工人用一個恆定的水平力 $P$ 推動木箱 5.0 m 後放手，木箱再滑行一段距離後停下。木箱的動能 KE 隨位移 $s$ 的變化如下圖所示。假設摩擦力恆定。',
   r'A box of mass 2.0 kg is at rest on a rough horizontal floor. A worker pushes it with a constant horizontal force $P$ for 5.0 m and then lets go; the box slides some more distance and stops. The graph shows how the KE of the box varies with its displacement $s$. Assume the friction is constant.',
   [P(2, 3, r'利用 $s=5$ m 至 $s=8$ m 的一段線圖，求摩擦力。', r'Using the part of the graph from $s=5$ m to $s=8$ m, find the friction.',
      r'摩擦力所做的功 = KE 的減少：$f\times3.0=30$ \quad 1M\\$f=%s$ N \quad 1A' % sf(fr, 2), r'Work done by friction = loss in KE: $f\times3.0=30$ \quad 1M\\$f=%s$ N \quad 1A' % sf(fr, 2), '1M+1A'),
    P(2, 3, r'求推力 $P$。', r'Find the pushing force $P$.',
      r'首 5 m：$(P-10)\times5.0=30$ \quad 1M\\$P=%s$ N \quad 1A' % sf(Fp, 2), r'First 5 m: $(P-10)\times5.0=30$ \quad 1M\\$P=%s$ N \quad 1A' % sf(Fp, 2), '1M+1A'),
    P(2, 3, r'求木箱的最高速率。', r'Find the maximum speed of the box.',
      r'$\frac{1}{2}(2.0)v^2=30$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vmax), MS), r'$\frac{1}{2}(2.0)v^2=30$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vmax), MS), '1M+1A')],
   **gfig(9, 0, 35, 1, 5, ylab=KEL, lines=[[(0, 0), (5, 30), (8, 0)]]))

# KS5 中：能量–高度圖（自由落下）
m, H = 0.20, 5.0
E = m * G * H
K1 = E - m * G * 1.0
v1 = math.sqrt(2 * K1 / m)
sq(2, r'一個球由離地 5.0 m 處靜止落下，不計空氣阻力。以地面為參考水平，下圖顯示球的重力勢能 PE 隨離地高度 $h$ 的變化。' + GG,
   r'A ball is dropped from rest at 5.0 m above the ground. Air resistance is negligible. Taking the ground as the reference level, the graph shows how the gravitational PE of the ball varies with its height $h$ above the ground.' + GE,
   [P(2, 3, r'由線圖求球的質量。', r'Find the mass of the ball from the graph.',
      r'$h=5.0$ m 時 PE $=9.81$ J：$m(9.81)(5.0)=9.81$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m, 2), r'At $h=5.0$ m, PE $=9.81$ J: $m(9.81)(5.0)=9.81$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m, 2), '1M+1A'),
    P(2, 3, r'求球在離地 1.0 m 時的速率。', r'Find the speed of the ball at 1.0 m above the ground.',
      r'KE $=9.81-(0.20)(9.81)(1.0)=%s$ J \quad 1M\\$v=\sqrt{\dfrac{2(%s)}{0.20}}=%s$ %s \quad 1A' % (sf(K1), sf(K1), sf(v1), MS),
      r'KE $=9.81-(0.20)(9.81)(1.0)=%s$ J \quad 1M\\$v=\sqrt{\dfrac{2(%s)}{0.20}}=%s$ %s \quad 1A' % (sf(K1), sf(K1), sf(v1), MS), '1M+1A'),
    P(2, 3, r'在同一圖上畫出 (i) 球的動能 KE 及 (ii) 球的總機械能隨 $h$ 的變化。', r'On the same graph, sketch how (i) the KE and (ii) the total mechanical energy of the ball vary with $h$.',
      r'(i) 由 ($h=0$, 9.81 J) 至 ($h=5.0$ m, 0) 的直線 \quad 1\\(ii) 9.81 J 的水平線 \quad 1', r'(i) a straight line from ($h=0$, 9.81 J) to ($h=5.0$ m, 0) \quad 1\\(ii) a horizontal line at 9.81 J \quad 1', '1+1')],
   **gfig(5.5, 0, 11, 0.5, 1, xlab=r'$h$ / m', ylab=('能量 / J', 'Energy / J'), xl=2, yl=1, lines=[[(0, 0), (5, E)]], marks=[(5, E, r'(5.0, 9.81)', 'right')],
          extra=lambda X, Y, L: r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {PE};' % (X(4.2), Y(0.2 * G * 4.2))))

# KS6 中：短跑手
m = 60
Wn = 0.5 * 300 * 20
v = math.sqrt(2 * Wn / m)
sq(2, r'一名質量為 60 kg 的短跑手由靜止起跑。作用於他的合力 $F$ 隨他所跑距離 $s$ 的變化如下圖所示。',
   r'A sprinter of mass 60 kg starts from rest. The graph shows how the resultant force $F$ on him varies with the distance $s$ he has run.',
   [P(2, 3, r'求合力在首 20 m 所做的功。', r'Find the work done by the resultant force in the first 20 m.',
      r'$\frac{1}{2}(300)(20)$ \quad 1M\\$=%s$ J \quad 1A' % g(Wn), r'$\frac{1}{2}(300)(20)$ \quad 1M\\$=%s$ J \quad 1A' % g(Wn), '1M+1A'),
    P(2, 3, r'求他跑了 20 m 時的速率。', r'Find his speed after running 20 m.',
      r'$\frac{1}{2}(60)v^2=%s$ \quad 1M\\$v=%s$ %s \quad 1A' % (g(Wn), sf(v, 2), MS), r'$\frac{1}{2}(60)v^2=%s$ \quad 1M\\$v=%s$ %s \quad 1A' % (g(Wn), sf(v, 2), MS), '1M+1A'),
    P(1, 2, r'他在整段過程中雙腿一直用力推地，但合力卻逐漸減至零。提出一個原因。', r'He keeps pushing on the ground with his legs throughout, but the resultant force gradually drops to zero. Suggest a reason.',
      r'速率增加，空氣阻力增加（且雙腿推力減少），兩者最終平衡 \quad 1', r'As his speed increases, air resistance increases (and his push decreases) until they balance \quad 1', '1')],
   **gfig(22, 0, 350, 2, 50, yl=1, xl=2, sc=0.42, lines=[[(0, 300), (20, 0)]]))

# KS7 中：剎車距離表
m = 1500
vv = [10, 15, 20, 25]
dd = [0.06 * x * x for x in vv]
Fb = 0.5 * m * 100 / dd[0]
assert [sf(x, 3) for x in dd[1:]] == ['13.5', '24.0', '37.5'] and abs(dd[0] - 6.0) < 1e-9
d30 = 0.06 * 900
sq(2, r'一輛質量為 1500 kg 的汽車以不同速率 $v$ 行駛，司機以相同的恆定剎車力令汽車停下。下表記錄了各速率的剎車距離 $d$。',
   r'A car of mass 1500 kg travels at different speeds $v$, and the driver brings it to rest with the same constant braking force each time. The table records the braking distance $d$ for each speed.',
   [P(2, 3, r'利用表中數據，證明 $d$ 與 $v^2$ 成正比。', r'Using the data in the table, show that $d$ is directly proportional to $v^2$.',
      r'計算 $\dfrac{d}{v^2}$：$\dfrac{6.0}{100}=\dfrac{13.5}{225}=\dfrac{24.0}{400}=\dfrac{37.5}{625}=0.060$ \quad 1M\\比值不變，所以 $d\propto v^2$ \quad 1', r'Calculate $\dfrac{d}{v^2}$: $\dfrac{6.0}{100}=\dfrac{13.5}{225}=\dfrac{24.0}{400}=\dfrac{37.5}{625}=0.060$ \quad 1M\\The ratio is constant, so $d\propto v^2$ \quad 1', '1M+1'),
    P(1, 2, r'預測汽車以 30 %s 行駛時的剎車距離。' % MS, r'Predict the braking distance when the car travels at 30 %s.' % MS, r'$0.060\times30^2=%s$ m \quad 1A' % sf(d30, 2), r'$0.060\times30^2=%s$ m \quad 1A' % sf(d30, 2), '1A'),
    P(2, 3, r'求剎車力的大小。', r'Find the magnitude of the braking force.',
      r'$F(6.0)=\frac{1}{2}(1500)(10)^2$ \quad 1M\\$F=%s$ N \quad 1A' % sci(Fb), r'$F(6.0)=\frac{1}{2}(1500)(10)^2$ \quad 1M\\$F=%s$ N \quad 1A' % sci(Fb), '1M+1A')],
   **tfig([(r'$v$ / m s$^{-1}$', [str(x) for x in vv]), (r'$d$ / m', ['6.0', '13.5', '24.0', '37.5'])], cw=1.2, hw=2.4))

# KS8 中：箭射入泡沫靶
m, v, d = 0.025, 60, 0.090
K = 0.5 * m * v * v
f = K / d
d2 = d * 1.2 ** 2
sq(2, r'一支質量為 0.025 kg 的箭以 60 %s 水平射入一個泡沫箭靶，在靶內前進 0.090 m 後停下。' % MS,
   r'An arrow of mass 0.025 kg hits a foam target horizontally at 60 %s and stops after travelling 0.090 m into the target.' % MS,
   [P(1, 2, r'求箭射入箭靶時的動能。', r'Find the KE of the arrow as it hits the target.', r'$\frac{1}{2}(0.025)(60)^2=%s$ J \quad 1A' % sf(K, 2), r'$\frac{1}{2}(0.025)(60)^2=%s$ J \quad 1A' % sf(K, 2), '1A'),
    P(2, 3, r'求箭靶對箭的平均阻力。', r'Find the average resistive force from the target on the arrow.', r'$f(0.090)=45$ \quad 1M\\$f=%s$ N \quad 1A' % sf(f, 2), r'$f(0.090)=45$ \quad 1M\\$f=%s$ N \quad 1A' % sf(f, 2), '1M+1A'),
    P(2, 3, r'若箭以快 20% 的速率射入同一箭靶，假設平均阻力不變，箭在靶內前進的距離是多少？', r'If the arrow hits the same target at a speed 20% higher, and the average resistive force is unchanged, how far does it travel into the target?',
      r'$d\propto v^2$：$d=0.090\times1.2^2$ \quad 1M\\$=%s$ m \quad 1A' % sf(d2), r'$d\propto v^2$: $d=0.090\times1.2^2$ \quad 1M\\$=%s$ m \quad 1A' % sf(d2), '1M+1A')])

# KS9 難：上拋有空氣阻力（KE–h 圖）
m, K0, hm = 0.80, 15.0, 1.5
PEt = m * G * hm
loss = K0 - PEt
f = loss / hm
Kback = PEt - f * hm
sq(3, r'一個質量為 0.80 kg 的球由地面豎直向上拋出。下圖顯示球上升期間的動能 KE 隨離地高度 $h$ 的變化。' + GG,
   r'A ball of mass 0.80 kg is thrown vertically upwards from the ground. The graph shows how the KE of the ball varies with its height $h$ above the ground during its rise.' + GE,
   [P(1, 2, r'求球在最高點的重力勢能（以地面為參考水平）。', r'Find the gravitational PE of the ball at its highest point (taking the ground as the reference level).',
      r'$mgh=(0.80)(9.81)(1.5)=%s$ J \quad 1A' % sf(PEt), r'$mgh=(0.80)(9.81)(1.5)=%s$ J \quad 1A' % sf(PEt), '1A'),
    P(2, 3, r'求球上升期間損失的機械能，並說明這些能量轉為甚麼形式。', r'Find the mechanical energy lost during the rise, and state what form this energy is converted into.',
      r'$15.0-%s=%s$ J \quad 1A\\轉為空氣和球的內能（因克服空氣阻力） \quad 1' % (sf(PEt), sf(loss)), r'$15.0-%s=%s$ J \quad 1A\\Converted into internal energy of the air and the ball (work done against air resistance) \quad 1' % (sf(PEt), sf(loss)), '1A+1'),
    P(2, 3, r'求上升期間的平均空氣阻力。', r'Find the average air resistance during the rise.', r'$f(1.5)=%s$ \quad 1M\\$f=%s$ N \quad 1A' % (sf(loss), sf(f)), r'$f(1.5)=%s$ \quad 1M\\$f=%s$ N \quad 1A' % (sf(loss), sf(f)), '1M+1A'),
    P(2, 3, r'假設球下落時所受的平均空氣阻力與上升時相同，求球落回地面時的動能，並在圖上畫出球下落期間 KE 隨 $h$ 的變化。', r'Assuming the average air resistance during the fall is the same as during the rise, find the KE of the ball when it returns to the ground, and sketch on the graph how KE varies with $h$ during the fall.',
      r'KE $=%s-%s=%s$ J \quad 1A\\由 ($h=1.5$ m, 0) 至 ($h=0$, %s J) 的直線 \quad 1' % (sf(PEt), sf(loss), sf(Kback), sf(Kback)), r'KE $=%s-%s=%s$ J \quad 1A\\A straight line from ($h=1.5$ m, 0) to ($h=0$, %s J) \quad 1' % (sf(PEt), sf(loss), sf(Kback), sf(Kback)), '1A+1')],
   **gfig(2.0, 0, 16, 0.25, 2, xlab=r'$h$ / m', ylab=KEL, xl=2, yl=1, lines=[[(0, 15), (1.5, 0)]]))

# KS10 難：橡筋彈射手推車
m = 1.5
Wb = 0.5 * 9 * 0.60
v = math.sqrt(2 * Wb / m)
v2 = math.sqrt(2 * 2 * Wb / m)
sq(3, r'一部質量為 1.5 kg 的手推車放在一條已補償摩擦的跑道上。一條拉長了的橡筋把手推車由靜止向前彈出。橡筋對手推車的力 $F$ 隨手推車位移 $s$ 的變化如下圖所示；$s=0.60$ m 時橡筋已鬆弛。',
   r'A trolley of mass 1.5 kg is placed on a friction-compensated runway. A stretched rubber band launches the trolley forwards from rest. The graph shows how the force $F$ from the band on the trolley varies with the displacement $s$ of the trolley; the band becomes slack at $s=0.60$ m.',
   [P(1, 2, r'解釋為何要使用「已補償摩擦」的跑道。', r'Explain why a friction-compensated runway is used.',
      r'令摩擦力被抵消，作用於手推車的合力就是橡筋的力 \quad 1', r'So that friction is balanced and the resultant force on the trolley is just the force from the band \quad 1', '1'),
    P(2, 3, r'求橡筋對手推車所做的功。', r'Find the work done by the band on the trolley.', r'$\frac{1}{2}(9.0)(0.60)$ \quad 1M\\$=%s$ J \quad 1A' % sf(Wb, 2), r'$\frac{1}{2}(9.0)(0.60)$ \quad 1M\\$=%s$ J \quad 1A' % sf(Wb, 2), '1M+1A'),
    P(2, 3, r'求手推車離開橡筋時的速率。', r'Find the speed of the trolley when it leaves the band.', r'$\frac{1}{2}(1.5)v^2=%s$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(Wb, 2), sf(v), MS), r'$\frac{1}{2}(1.5)v^2=%s$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(Wb, 2), sf(v), MS), '1M+1A'),
    P(2, 3, r'改用兩條相同的橡筋並排，拉長相同的長度後把手推車彈出。求手推車的新速率。', r'Two identical rubber bands side by side are now used, stretched by the same amount, to launch the trolley. Find the new speed of the trolley.',
      r'力加倍，面積（功）加倍，KE 加倍 \quad 1M\\$v=\sqrt{2}\times%s=%s$ %s \quad 1A' % (sf(v), sf(v2), MS), r'The force doubles, so the area (work) and the KE double \quad 1M\\$v=\sqrt{2}\times%s=%s$ %s \quad 1A' % (sf(v), sf(v2), MS), '1M+1A')],
   **gfig(0.7, 0, 10, 0.05, 1, xl=2, yl=2, lines=[[(0, 9), (0.6, 0)]]))

# ---------- 動能 S（7 題）----------
m_d, v_d = 2.4, 12
K = 0.5 * m_d * v_d ** 2
s(1, 2, 3, r'一部質量為 2.4 kg 的無人機以 12 %s 的速率水平飛行。求無人機的動能。' % MS, r'A drone of mass 2.4 kg flies horizontally at a speed of 12 %s. Find its KE.' % MS,
  r'$\text{KE}=\frac{1}{2}(2.4)(12)^2$ \quad 1M\\$=%s$ J \quad 1A' % sf(K), r'$\text{KE}=\frac{1}{2}(2.4)(12)^2$ \quad 1M\\$=%s$ J \quad 1A' % sf(K))

v = math.sqrt(2 * 75 / 6.0)
s(1, 2, 3, r'一件質量為 6.0 kg 的物件的動能是 75 J。求它的速率。', r'An object of mass 6.0 kg has a KE of 75 J. Find its speed.',
  r'$75=\frac{1}{2}(6.0)v^2$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), MS), r'$75=\frac{1}{2}(6.0)v^2$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), MS))

W = 0.5 * 4.0 * 1.0
v = math.sqrt(2 * W / 0.80)
s(2, 2, 3, r'一部質量為 0.80 kg 的小車由靜止開始沿直線運動，作用於它的合力 $F$ 隨位移 $s$ 的變化如下圖所示。求小車在 $s=1.0$ m 時的速率。',
  r'A cart of mass 0.80 kg starts from rest and moves along a straight line. The resultant force $F$ on it varies with the displacement $s$ as shown. Find the speed of the cart at $s=1.0$ m.',
  r'KE = 面積 $=\frac{1}{2}(4.0)(1.0)=2.0$ J \quad 1M\\$\frac{1}{2}(0.80)v^2=2.0$，$v=%s$ %s \quad 1A' % (sf(v), MS), r'KE = area $=\frac{1}{2}(4.0)(1.0)=2.0$ J \quad 1M\\$\frac{1}{2}(0.80)v^2=2.0$, $v=%s$ %s \quad 1A' % (sf(v), MS),
  **gfig(1.2, 0, 5, 0.1, 0.5, xl=2, yl=2, lines=[[(0, 0), (1.0, 4.0), (1.0, 0)]]))

s(2, 3, 4, r'一件物件的速率增加了 5.0 %s 後，它的動能由 50 J 增至 200 J。求物件最初的速率。' % MS,
  r'After the speed of an object increases by 5.0 %s, its KE increases from 50 J to 200 J. Find the initial speed of the object.' % MS,
  r'KE 變為 4 倍，所以速率變為 2 倍 \quad 1M\\$2u=u+5.0$ \quad 1M\\$u=5.0$ %s \quad 1A' % MS, r'KE becomes 4 times, so the speed becomes 2 times \quad 1M\\$2u=u+5.0$ \quad 1M\\$u=5.0$ %s \quad 1A' % MS)

s(2, 2, 3, r'一名滑雪者由靜止沿斜坡滑下。下圖顯示他的動能 KE 隨他沿斜坡所滑距離 $s$ 的變化。求作用於他的合力（沿斜坡方向）。',
  r'A skier slides down a slope from rest. The graph shows how his KE varies with the distance $s$ he has slid along the slope. Find the resultant force on him (along the slope).',
  r'合力 = KE–$s$ 圖的斜率 $=\dfrac{2400}{40}$ \quad 1M\\$=60$ N \quad 1A', r'Resultant force = slope of the KE–$s$ graph $=\dfrac{2400}{40}$ \quad 1M\\$=60$ N \quad 1A',
  **gfig(50, 0, 3000, 5, 300, ylab=KEL, xl=2, yl=2, sc=0.42, lines=[[(0, 0), (40, 2400)]]))

f = 0.5 * 5.0 * 4.0 ** 2 / 2.5
s(2, 2, 3, r'一個質量為 5.0 kg 的木箱以 4.0 %s 在水平地面上滑行，滑行 2.5 m 後停下。求地面對木箱的平均摩擦力。' % MS,
  r'A box of mass 5.0 kg slides at 4.0 %s on a horizontal floor and stops after 2.5 m. Find the average friction on the box by the floor.' % MS,
  r'$f(2.5)=\frac{1}{2}(5.0)(4.0)^2$ \quad 1M\\$f=%s$ N \quad 1A' % sf(f, 2), r'$f(2.5)=\frac{1}{2}(5.0)(4.0)^2$ \quad 1M\\$f=%s$ N \quad 1A' % sf(f, 2))

u = 90 / 3.6
vh = u / math.sqrt(2)
s(3, 3, 4, r'一輛汽車以 90 km h$^{-1}$ 行駛，司機以恆定的剎車力令汽車停下。當汽車行駛了剎車距離的一半時，它的速率是多少（以 %s 為單位）？' % MS,
  r'A car travels at 90 km h$^{-1}$ and the driver brings it to rest with a constant braking force. What is its speed (in %s) when it has travelled half of the braking distance?' % MS,
  r'$u=25$ %s；剎車力做的功與距離成正比，走了一半距離，KE 減至一半 \quad 1M\\$\frac{1}{2}mv^2=\frac{1}{2}\times\frac{1}{2}mu^2$，$v=\dfrac{25}{\sqrt{2}}$ \quad 1M\\$=%s$ %s \quad 1A' % (MS, sf(vh), MS),
  r'$u=25$ %s; the work done by the braking force is proportional to distance, so after half the distance the KE is halved \quad 1M\\$\frac{1}{2}mv^2=\frac{1}{2}\times\frac{1}{2}mu^2$, $v=\dfrac{25}{\sqrt{2}}$ \quad 1M\\$=%s$ %s \quad 1A' % (MS, sf(vh), MS))


# #####################################################################
# 課題三：效率（eff）
# #####################################################################
T = 'eff'
EL = ('電能', 'electrical\\\\energy')

# ---------- 效率 MC（16 題）----------
mc(1, r'下圖是一部電動機把貨物吊起時的能量流程圖。電動機的效率是多少？',
   r'The figure shows the energy flow diagram of an electric motor lifting a load. What is the efficiency of the motor?',
   '70%', ['30%', '43%', '143%'], 'C',
   r'效率 $=\dfrac{\text{有用輸出能量}}{\text{總輸入能量}}=\dfrac{560}{800}\times100\%=70\%$。A：用了浪費的能量；B：$\dfrac{240}{560}$；D：比例倒轉。',
   r'Efficiency $=\dfrac{\text{useful output energy}}{\text{total input energy}}=\dfrac{560}{800}\times100\%=70\%$. A: the wasted energy used; B: $\dfrac{240}{560}$; D: ratio inverted.',
   **ffig(('電動機', 'electric motor'), ('電能 800 J', 'electrical\\\\energy 800 J'),
          [('貨物的重力勢能 560 J', 'gravitational PE of load 560 J'), ('內能 240 J', 'internal energy 240 J')]))
Q[-1]['opts'] = ['30%', '43%', '70%', '143%']

mc(1, r'下圖是一個鎢絲燈泡在 1 s 內的能量流程圖。圖中 X 是多少？',
   r'The figure shows the energy flow diagram of a filament lamp in 1 s. What is X?',
   '54 J', ['66 J', '10 J', '6.0 J'], 'A',
   r'能量守恆：輸出總和 = 輸入，$X=60-6.0=54$ J。B：把兩者相加；C：$60\div6.0$；D：誤以為內能與光能相同。',
   r'Conservation of energy: total output = input, $X=60-6.0=54$ J. B: the two values added; C: $60\div6.0$; D: internal energy wrongly taken to equal light energy.',
   **ffig(('鎢絲燈泡', 'filament lamp'), ('電能 60 J', 'electrical\\\\energy 60 J'), [('光能 6.0 J', 'light energy 6.0 J'), ('內能 X', 'internal energy X')]))

mc(1, r'為甚麼任何機器的效率都不可能大於 100%？',
   r'Why can the efficiency of any machine never be greater than 100%?',
   ('能量不能被創造，有用輸出能量不可能多於輸入能量', 'Energy cannot be created, so the useful output energy cannot exceed the input energy.'),
   [('機器總會損耗一些零件', 'Some parts of the machine always wear out.'),
    ('有用輸出能量總是以內能的形式輸出', 'The useful output energy is always in the form of internal energy.'),
    ('機器的輸入功率總是比輸出功率小', 'The input power of a machine is always less than its output power.')], 'D',
   r'根據能量守恆定律，能量不能被創造。有用輸出能量最多等於輸入能量，實際上總有部分能量轉為內能等浪費的形式。',
   r'By the law of conservation of energy, energy cannot be created. The useful output energy can at most equal the input energy, and in practice some is always converted into wasted forms such as internal energy.')

mc(1, r'在一個水力發電站中，水由水塘經管道流下，推動渦輪機轉動，渦輪機帶動發電機發電。下列哪一項最能描述主要的能量轉換次序？',
   r'In a hydroelectric power station, water flows down from a reservoir through pipes and turns a turbine, which drives a generator. Which of the following best describes the main sequence of energy conversions?',
   ('水的重力勢能 → 水的動能 → 渦輪機的動能 → 電能', 'GPE of water → KE of water → KE of turbine → electrical energy'),
   [('水的動能 → 水的重力勢能 → 渦輪機的動能 → 電能', 'KE of water → GPE of water → KE of turbine → electrical energy'),
    ('水的重力勢能 → 渦輪機的內能 → 電能', 'GPE of water → internal energy of turbine → electrical energy'),
    ('電能 → 渦輪機的動能 → 水的重力勢能', 'electrical energy → KE of turbine → GPE of water')], 'B',
   r'水由高處流下，重力勢能轉為動能；水推動渦輪機，把動能傳給渦輪機；發電機把渦輪機的動能轉為電能。內能是浪費的能量，不是主要轉換步驟；D 是抽水蓄能時的相反過程。',
   r'As water flows down, its GPE becomes KE; the water pushes the turbine, passing KE to it; the generator converts the KE of the turbine into electrical energy. Internal energy is wasted, not a main step; D is the reverse process (pumping water up).')

mc(1, r'一部電動機的輸入功率為 1500 W，有用輸出功率為 1200 W。電動機的效率是多少？',
   r'The input power of an electric motor is 1500 W and its useful output power is 1200 W. What is the efficiency of the motor?',
   '80%', ['20%', '125%', '25%'], 'A',
   r'效率 $=\dfrac{1200}{1500}\times100\%=80\%$。B：浪費功率所佔的比例；C：比例倒轉；D：$\dfrac{300}{1200}$。',
   r'Efficiency $=\dfrac{1200}{1500}\times100\%=80\%$. B: the fraction wasted; C: ratio inverted; D: $\dfrac{300}{1200}$.',
   **ffig(('電動機', 'electric motor'), ('電功率 1500 W', 'electrical\\\\power 1500 W'), [('有用輸出 1200 W', 'useful output 1200 W'), ('浪費 300 W', 'wasted 300 W')]))
Q[-1]['opts'] = ['80%', '20%', '125%', '25%']

# E6 中
m, h, Ein = 25, 4.0, 1600
eta = m * G * h / Ein
mc(2, r'一部電動機把一件 25 kg 的貨物以勻速豎直吊起 4.0 m，期間消耗了 1.6 kJ 電能。電動機的效率是多少？' + GG,
   r'An electric motor lifts a 25 kg load vertically through 4.0 m at constant speed, using 1.6 kJ of electrical energy. What is the efficiency of the motor?' + GE,
   sf(eta * 100, 2) + '%', [sf(m * h / Ein * 100, 3) + '%', sf(Ein / (m * G * h) * 100, 3) + '%', sf((1 - eta) * 100, 2) + '%'], 'D',
   r'有用輸出 $=mgh=25\times9.81\times4.0=%s$ J；效率 $=\dfrac{%s}{1600}=%s\%%$。A：漏了 $g$；B：比例倒轉；C：浪費能量的比例。' % (sf(m * G * h), sf(m * G * h), sf(eta * 100, 2)),
   r'Useful output $=mgh=25\times9.81\times4.0=%s$ J; efficiency $=\dfrac{%s}{1600}=%s\%%$. A: $g$ omitted; B: ratio inverted; C: fraction wasted.' % (sf(m * G * h), sf(m * G * h), sf(eta * 100, 2)))

# E7 中：汽車引擎流程圖 → 所需燃料能量
ex = 1000 - 250 - 300 - 20
need = 5.0e5 / 0.25
mc(2, r'下圖是一部汽車引擎每消耗 1000 J 燃料化學能的能量流程圖，其中只有動能是有用的輸出。若汽車需要 $5.0\times10^{5}$ J 的有用動能，引擎須消耗多少燃料化學能？',
   r'The figure is the energy flow diagram of a car engine for every 1000 J of chemical energy of the fuel used. Only the kinetic energy is useful output. If the car needs $5.0\times10^{5}$ J of useful kinetic energy, how much chemical energy of the fuel must the engine use?',
   r'$%s$ J' % sci(need, 2), [r'$%s$ J' % sci(5.0e5 * 0.25, 2), r'$%s$ J' % sci(5.0e5 / 0.75, 2), r'$%s$ J' % sci(5.0e5 * 1.75, 2)], 'A',
   r'效率 $=\dfrac{250}{1000}=25\%%$。所需能量 $=\dfrac{5.0\times10^{5}}{0.25}=%s$ J。B：乘了效率；C：用了浪費的比例 75%%；D：把浪費的比例加上去。' % sci(need, 2),
   r'Efficiency $=\dfrac{250}{1000}=25\%%$. Energy needed $=\dfrac{5.0\times10^{5}}{0.25}=%s$ J. B: multiplied by the efficiency; C: the wasted fraction 75%% used; D: the wasted fraction added on.' % sci(need, 2),
   **ffig(('汽車引擎', 'car engine'), ('化學能 1000 J', 'chemical\\\\energy 1000 J'),
          [('動能 250 J', 'kinetic energy 250 J'), ('廢氣的內能 %s J' % g(ex), 'internal energy of exhaust %s J' % g(ex)),
           ('引擎的內能 300 J', 'internal energy of engine 300 J'), ('聲能 20 J', 'sound energy 20 J')]))

# E8 中：兩級效率
e_m, e_p = 0.70, 0.45
e_all = e_m * e_p
pc = lambda x: sf(x * 100) + '%'
mc(2, r'下圖顯示一部電動機帶動一套滑輪系統吊起重物。電動機的效率為 70%，滑輪系統的效率為 45%。整個裝置的效率是多少？',
   r'The figure shows an electric motor driving a pulley system to lift a load. The efficiency of the motor is 70% and that of the pulley system is 45%. What is the efficiency of the whole set-up?',
   pc(e_all), [pc((e_m + e_p) / 2), pc(e_m - e_p), pc(e_m + e_p)], 'B',
   r'整體效率 $=0.70\times0.45=%s=%s\%%$。A：取平均值；C：$70\%%-45\%%$；D：把兩個百分數相加。' % (g(e_all), sf(e_all * 100)),
   r'Overall efficiency $=0.70\times0.45=%s=%s\%%$. A: average taken; C: $70\%%-45\%%$; D: the two percentages added.' % (g(e_all), sf(e_all * 100)),
   **cfig(EL, [('電動機\\\\70%', 'motor\\\\70%'), ('滑輪系統\\\\45%', 'pulley\\\\system 45%')],
          [('浪費的能量', 'wasted energy'), ('浪費的能量', 'wasted energy')], ('重物的\\\\重力勢能', 'GPE of\\\\load')))
Q[-1]['opts'] = [pc((e_m + e_p) / 2), pc(e_all), pc(e_m - e_p), pc(e_m + e_p)]
assert Q[-1]['opts'][1] == pc(e_all) and len(set(Q[-1]['opts'])) == 4

# E9 中：電熱水壺（A3 的 mcΔT）
P_, t, mw, dT = 2000, 200, 1.0, 80
eta = mw * 4200 * dT / (P_ * t)
mc(2, r'一個 2000 W 的電熱水壺用了 200 s 把 1.0 kg 的水由 20 °C 加熱至 100 °C。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$。電熱水壺的效率是多少？',
   r'A 2000 W electric kettle takes 200 s to heat 1.0 kg of water from 20 °C to 100 °C. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$. What is the efficiency of the kettle?',
   sf(eta * 100, 2) + '%', [sf(4200 * 100 / (P_ * t) * 100, 3) + '%', sf((1 - eta) * 100, 2) + '%', sf(P_ * t / (mw * 4200 * dT) * 100, 3) + '%'], 'C',
   r'有用能量 $=mc\Delta T=1.0\times4200\times80=%s$ J；輸入 $=Pt=2000\times200=%s$ J；效率 $=%s\%%$。A：用了 100 °C 而非溫度變化 80 °C；B：浪費的比例；D：比例倒轉。' % (sci(mw * 4200 * dT, 3), sci(P_ * t, 2), sf(eta * 100, 2)),
   r'Useful energy $=mc\Delta T=1.0\times4200\times80=%s$ J; input $=Pt=2000\times200=%s$ J; efficiency $=%s\%%$. A: 100 °C used instead of the temperature change 80 °C; B: the wasted fraction; D: ratio inverted.' % (sci(mw * 4200 * dT, 3), sci(P_ * t, 2), sf(eta * 100, 2)))

# E10 中：水泵
m, h, t, Pin = 300, 12, 60, 800
Pu = m * G * h / t
eta = Pu / Pin
mc(2, r'一部輸入功率為 800 W 的水泵在 60 s 內把 300 kg 的水抽高 12 m（不計水的動能）。水泵的效率是多少？' + GG,
   r'A water pump of input power 800 W raises 300 kg of water through 12 m in 60 s (ignore the KE of the water). What is the efficiency of the pump?' + GE,
   sf(eta * 100, 2) + '%', [sf(m * h / t / Pin * 100, 2) + '%', sf(Pin / Pu * 100, 3) + '%', sf((1 - eta) * 100, 2) + '%'], 'D',
   r'有用輸出功率 $=\dfrac{mgh}{t}=\dfrac{300\times9.81\times12}{60}=%s$ W；效率 $=\dfrac{%s}{800}=%s\%%$。A：漏了 $g$；B：比例倒轉；C：浪費的比例。' % (sf(Pu), sf(Pu), sf(eta * 100, 2)),
   r'Useful output power $=\dfrac{mgh}{t}=\dfrac{300\times9.81\times12}{60}=%s$ W; efficiency $=\dfrac{%s}{800}=%s\%%$. A: $g$ omitted; B: ratio inverted; C: the wasted fraction.' % (sf(Pu), sf(Pu), sf(eta * 100, 2)))

# E11 中：判斷題（能量流程圖）
mst(2, r'下圖是一部電動機的能量流程圖。下列哪些陳述是正確的？\\(1) 所有輸出箭咀代表的能量總和等於輸入的電能。\\(2) 大部分浪費的能量轉為內能。\\(3) 若減少電動機內的摩擦，電動機的效率會提高。',
    r'The figure is the energy flow diagram of an electric motor. Which of the following statements are correct?\\(1) The total energy represented by the output arrows equals the input electrical energy.\\(2) Most of the wasted energy becomes internal energy.\\(3) If the friction inside the motor is reduced, the efficiency of the motor increases.',
    '123', ['12', '13', '23'], 'C',
    r'(1) 對：能量守恆，$450+130+20=600$ J。(2) 對：浪費的 150 J 中有 130 J 是內能。(3) 對：摩擦較少，轉為內能的能量較少，有用輸出所佔比例增加。',
    r'(1) Correct: conservation of energy, $450+130+20=600$ J. (2) Correct: 130 J of the 150 J wasted is internal energy. (3) Correct: less friction means less energy becomes internal energy, so a larger fraction is useful output.',
    **ffig(('電動機', 'electric motor'), ('電能 600 J', 'electrical\\\\energy 600 J'),
           [('動能 450 J', 'kinetic energy 450 J'), ('內能 130 J', 'internal energy 130 J'), ('聲能 20 J', 'sound energy 20 J')]))

# E12 中：輸出–輸入圖斜率 = 效率
mc(2, r'下圖顯示一部機器的有用輸出能量 $E_\text{out}$ 隨輸入能量 $E_\text{in}$ 的變化。機器的效率是多少？',
   r'The graph shows how the useful output energy $E_\text{out}$ of a machine varies with its input energy $E_\text{in}$. What is the efficiency of the machine?',
   '35%', ['65%', '54%', '286%'], 'A',
   r'效率 $=\dfrac{E_\text{out}}{E_\text{in}}$ = 斜率 $=\dfrac{700}{2000}=35\%$。B：浪費的比例；C：$\dfrac{700}{1300}$（有用與浪費之比）；D：斜率倒數。',
   r'Efficiency $=\dfrac{E_\text{out}}{E_\text{in}}$ = slope $=\dfrac{700}{2000}=35\%$. B: fraction wasted; C: $\dfrac{700}{1300}$ (useful : wasted); D: reciprocal of the slope.',
   **gfig(2200, 0, 800, 200, 100, xlab=r'$E_\text{in}$ / J', ylab=r'$E_\text{out}$ / J', xl=2, yl=2, sc=0.45, lines=[[(0, 0), (2000, 700)]]))

# E13 中：斜面效率
F, Ls, m, h = 150, 4.0, 30, 1.2
eta = m * G * h / (F * Ls)
mc(2, r'一名工人用一個 150 N、與斜面平行的力，把一個 30 kg 的木箱沿粗糙斜面以勻速推上 4.0 m，木箱上升了 1.2 m 的豎直高度，如下圖所示。以這方法把木箱升高的效率是多少？' + GG,
   r'A worker uses a force of 150 N parallel to a rough incline to push a 30 kg box 4.0 m up the incline at constant speed. The box rises through a vertical height of 1.2 m, as shown. What is the efficiency of raising the box in this way?' + GE,
   sf(eta * 100, 2) + '%', [sf(1.2 / 4.0 * 100, 2) + '%', sf(1 / eta * 100, 3) + '%', sf(m * h / (F * Ls) * 100, 2) + '%'], 'B',
   r'有用輸出 $=mgh=30\times9.81\times1.2=%s$ J；輸入 $=Fs=150\times4.0=600$ J；效率 $=%s\%%$。A：只用了 $\dfrac{h}{s}$；C：比例倒轉；D：漏了 $g$。' % (sf(m * G * h), sf(eta * 100, 2)),
   r'Useful output $=mgh=30\times9.81\times1.2=%s$ J; input $=Fs=150\times4.0=600$ J; efficiency $=%s\%%$. A: only $\dfrac{h}{s}$ used; C: ratio inverted; D: $g$ omitted.' % (sf(m * G * h), sf(eta * 100, 2)),
   **figs(slope, 17, '', Flab='150 N', hlab=('1.2 m', '1.2 m')))
Q[-1]['opts'] = [sf(1.2 / 4.0 * 100, 2) + '%', sf(eta * 100, 2) + '%', sf(1 / eta * 100, 3) + '%', sf(m * h / (F * Ls) * 100, 2) + '%']

# E14 難：發電站三級
eff3 = 0.85 * 0.40 * 0.95
Pe = 1000 * eff3
mc(3, r'下圖顯示一個燃煤發電站的能量流程。鍋爐、渦輪機及發電機的效率分別為 85%、40% 及 95%。若燃料每秒輸入 1000 MJ 的化學能，發電站每秒輸出多少電能？',
   r'The figure shows the energy flow in a coal-fired power station. The efficiencies of the boiler, the turbine and the generator are 85%, 40% and 95% respectively. If the fuel supplies 1000 MJ of chemical energy per second, how much electrical energy does the station output per second?',
   sf(Pe) + ' MJ', [sf(1000 * 0.40) + ' MJ', sf(1000 * (0.85 + 0.40 + 0.95) / 3) + ' MJ', sf(1000 * 0.85 * 0.40) + ' MJ'], 'D',
   r'整體效率 $=0.85\times0.40\times0.95=%s$，電能 $=1000\times%s=%s$ MJ。A：只用了渦輪機的效率；B：取三個效率的平均值；C：漏了發電機。' % (sf(eff3), sf(eff3), sf(Pe)),
   r'Overall efficiency $=0.85\times0.40\times0.95=%s$, electrical energy $=1000\times%s=%s$ MJ. A: only the turbine efficiency used; B: the average of the three efficiencies; C: generator omitted.' % (sf(eff3), sf(eff3), sf(Pe)),
   **cfig(('化學能\\\\1000 MJ', 'chemical energy\\\\1000 MJ'), [('鍋爐\\\\85%', 'boiler\\\\85%'), ('渦輪機\\\\40%', 'turbine\\\\40%'), ('發電機\\\\95%', 'generator\\\\95%')],
          [('內能', 'internal energy'), ('內能', 'internal energy'), ('內能', 'internal energy')], ('電能', 'electrical\\\\energy'), step=3.3))

# E15 難：汽車引擎燃料功率
Fr, v, eta = 600, 25, 0.30
Pf = Fr * v / eta
mc(3, r'一輛汽車以 25 %s 的勻速在水平路上行駛，所受的總阻力為 600 N。引擎的效率為 30%%。燃料每秒須提供多少化學能？' % MS,
   r'A car travels at a constant speed of 25 %s on a level road and the total resistive force on it is 600 N. The efficiency of the engine is 30%%. How much chemical energy must the fuel supply per second?' % MS,
   sf(Pf / 1000, 2) + ' kW', [sf(Fr * v / 1000, 2) + ' kW', sf(Fr * v * eta / 1000, 2) + ' kW', sf(Fr * v / 0.7 / 1000, 3) + ' kW'], 'A',
   r'勻速，引擎推力 = 阻力 = 600 N；有用功率 $=Fv=600\times25=15$ kW；燃料功率 $=\dfrac{15}{0.30}=%s$ kW。B：有用功率；C：乘了效率；D：除以 70%%。' % sf(Pf / 1000, 2),
   r'At constant speed, driving force = resistance = 600 N; useful power $=Fv=600\times25=15$ kW; fuel power $=\dfrac{15}{0.30}=%s$ kW. B: useful power; C: multiplied by the efficiency; D: divided by 70%%.' % sf(Pf / 1000, 2))

# E16 難：判斷題（滑輪系統）
mst(3, r'一名工人用一套滑輪系統以勻速把不同重量的貨物吊起。假設所浪費的能量只用於把下方的活動滑輪（重量固定）一同吊起，摩擦不計。下列哪些陳述是正確的？\\(1) 貨物愈重，滑輪系統的效率愈高。\\(2) 只要貨物夠重，效率可以達到 100%。\\(3) 每把貨物吊高 1 m，浪費的能量都相同，與貨物的重量無關。',
    r'A worker uses a pulley system to lift loads of different weights at constant speed. Assume the only wasted energy is that used to lift the lower movable pulley (of fixed weight) together with the load, and friction is negligible. Which of the following statements are correct?\\(1) The heavier the load, the higher the efficiency of the pulley system.\\(2) If the load is heavy enough, the efficiency can reach 100%.\\(3) For every 1 m the load is raised, the wasted energy is the same, whatever the weight of the load.',
    '13', ['1', '12', '23'], 'B',
    r'效率 $=\dfrac{W_\text{貨}h}{(W_\text{貨}+W_\text{輪})h}=\dfrac{W_\text{貨}}{W_\text{貨}+W_\text{輪}}$。(1) 對：$W_\text{貨}$ 愈大，比值愈接近 1。(2) 錯：$W_\text{輪}$ 不為零，效率永遠小於 100%。(3) 對：浪費的能量 $=W_\text{輪}h$，與貨物重量無關。',
    r'Efficiency $=\dfrac{W_\text{load}h}{(W_\text{load}+W_\text{pulley})h}=\dfrac{W_\text{load}}{W_\text{load}+W_\text{pulley}}$. (1) Correct: the larger $W_\text{load}$, the closer the ratio is to 1. (2) Wrong: $W_\text{pulley}$ is not zero, so the efficiency is always below 100%. (3) Correct: wasted energy $=W_\text{pulley}h$, independent of the load.')

# ---------- 效率 SQ（10 題）----------
X = 1200 - 1000 - 150
eta = 1150 / 1200
sq(1, r'下圖是一個電風筒每秒的能量流程圖。電風筒用來吹出熱風，所以空氣的內能和動能都是有用的輸出。',
   r'The figure shows the energy flow diagram of a hair dryer per second. The hair dryer is used to blow out hot air, so both the internal energy and the kinetic energy of the air are useful output.',
   [P(1, 2, r'求圖中的 X。', r'Find X in the figure.', r'$X=1200-1000-150=%s$ J \quad 1A' % g(X), r'$X=1200-1000-150=%s$ J \quad 1A' % g(X), '1A'),
    P(2, 3, r'求電風筒的效率。', r'Find the efficiency of the hair dryer.', r'效率 $=\dfrac{1000+150}{1200}$ \quad 1M\\$=%s\%%$ \quad 1A' % sf(eta * 100), r'Efficiency $=\dfrac{1000+150}{1200}$ \quad 1M\\$=%s\%%$ \quad 1A' % sf(eta * 100), '1M+1A'),
    P(1, 2, r'鎢絲燈泡也把大部分電能轉為內能，但它的效率很低。解釋為何電風筒的效率卻很高。', r'A filament lamp also converts most of its electrical energy into internal energy, but its efficiency is very low. Explain why the efficiency of the hair dryer is high.',
      r'電風筒的用途是加熱空氣，內能是有用的輸出；燈泡的用途是發光，內能是浪費的 \quad 1', r'The purpose of the hair dryer is to heat air, so internal energy is useful output; for the lamp the purpose is light, so internal energy is wasted \quad 1', '1')],
   **ffig(('電風筒', 'hair dryer'), ('電能 1200 J', 'electrical\\\\energy 1200 J'),
          [('空氣的內能 1000 J', 'internal energy of air 1000 J'), ('空氣的動能 150 J', 'kinetic energy of air 150 J'), ('聲能 X', 'sound energy X')]))

m, h, Ein = 2.0, 1.5, 50
Eu = m * G * h
sq(1, r'一部玩具電動機用 50 J 的電能，把一件 2.0 kg 的重物以勻速豎直吊起 1.5 m。' + GG,
   r'A toy electric motor uses 50 J of electrical energy to lift a 2.0 kg weight vertically through 1.5 m at constant speed.' + GE,
   [P(2, 3, r'求重物增加的重力勢能。', r'Find the gain in gravitational PE of the weight.', r'$mgh=2.0\times9.81\times1.5$ \quad 1M\\$=%s$ J \quad 1A' % sf(Eu), r'$mgh=2.0\times9.81\times1.5$ \quad 1M\\$=%s$ J \quad 1A' % sf(Eu), '1M+1A'),
    P(1, 2, r'求電動機的效率。', r'Find the efficiency of the motor.', r'$\dfrac{%s}{50}=%s\%%$ \quad 1A' % (sf(Eu), sf(Eu / Ein * 100)), r'$\dfrac{%s}{50}=%s\%%$ \quad 1A' % (sf(Eu), sf(Eu / Ein * 100)), '1A'),
    P(2, 3, r'說出浪費的能量的兩種形式，並各說出一個成因。', r'State two forms of the wasted energy and give a cause for each.',
      r'內能：電流令線圈發熱／轉軸的摩擦 \quad 1\\聲能：電動機轉動時發出聲音 \quad 1', r'Internal energy: the current heats the coil / friction at the axle \quad 1\\Sound energy: noise from the motor as it turns \quad 1', '1+1')])

e1, e2 = 5 / 100, 40 / 100
sq(1, r'下表比較一個鎢絲燈泡和一個 LED 燈泡每消耗 100 J 電能時的能量輸出。',
   r'The table compares the energy output of a filament lamp and an LED lamp for every 100 J of electrical energy used.',
   [P(2, 3, r'求兩個燈泡的效率。', r'Find the efficiency of each lamp.', r'鎢絲燈泡：$\dfrac{5.0}{100}=5.0\%$ \quad 1A\\LED 燈泡：$\dfrac{40}{100}=40\%$ \quad 1A', r'Filament lamp: $\dfrac{5.0}{100}=5.0\%$ \quad 1A\\LED lamp: $\dfrac{40}{100}=40\%$ \quad 1A', '1A+1A'),
    P(2, 3, r'兩個燈泡都要輸出 600 J 的光能。LED 燈泡可比鎢絲燈泡少用多少電能？', r'Each lamp is to give out 600 J of light energy. How much less electrical energy does the LED lamp use than the filament lamp?',
      r'鎢絲燈泡：$\dfrac{600}{0.050}=12\,000$ J；LED：$\dfrac{600}{0.40}=1500$ J \quad 1M\\少用 $%s$ J \quad 1A' % sci(12000 - 1500, 3), r'Filament: $\dfrac{600}{0.050}=12\,000$ J; LED: $\dfrac{600}{0.40}=1500$ J \quad 1M\\$%s$ J less \quad 1A' % sci(12000 - 1500, 3), '1M+1A'),
    P(1, 2, r'哪一個燈泡在使用時摸起來較熱？解釋。', r'Which lamp feels hotter when in use? Explain.', r'鎢絲燈泡：它把較大比例（95%）的電能轉為內能 \quad 1', r'The filament lamp: it converts a larger fraction (95%) of the electrical energy into internal energy \quad 1', '1')],
   **tfig([(('燈泡', 'Lamp'), [('鎢絲燈泡', 'filament'), 'LED']), (('電能 / J', 'Electrical energy / J'), ['100', '100']),
           (('光能 / J', 'Light energy / J'), ['5.0', '40']), (('內能 / J', 'Internal energy / J'), ['95', '60'])], cw=2.0, hw=3.6))

# ES4 中：焦耳計實驗
m, h, Ej = 0.50, 0.80, 12.0
Eu = m * G * h
jm = lambda L: (PIC + r'\draw[thick] (0,0) -- (3.0,0) -- (3.0,-0.3) -- (0,-0.3);'
    r'\node[font=\footnotesize] at (1.5,-0.6) {%s};' % tr(L, ('實驗桌', 'bench')) +
    r'\draw[thick,fill=gray!15] (1.2,0) rectangle (2.6,0.7); \node[font=\footnotesize] at (1.9,0.35) {%s};' % tr(L, ('電動機', 'motor')) +
    r'\draw[thick] (2.6,0.35) -- (2.95,0.35); \draw[thick,fill=white] (3.05,0.35) circle (0.12);'
    r'\draw (3.17,0.35) -- (3.17,-2.2); \draw[thick,fill=gray!40] (2.95,-2.2) rectangle (3.39,-2.65); \node[right,font=\footnotesize] at (3.45,-2.45) {0.50 kg};'
    r'\draw[thick,fill=white] (-1.8,0.2) rectangle (0.2,1.2); \node[align=center,font=\footnotesize] at (-0.8,0.7) {%s};' % tr(L, ('焦耳計', 'joulemeter')) +
    r'\draw (0.2,0.5) -- (1.2,0.5) (0.2,0.4) -- (1.2,0.4); \draw (-1.8,0.7) -- (-2.6,0.7) node[left,font=\footnotesize] {%s};' % tr(L, ('接電源', 'to power supply')) + END)
sq(2, r'一名學生用下圖的裝置量度一部電動機吊起重物時的效率。焦耳計量度電動機消耗的電能。',
   r'A student uses the set-up shown to measure the efficiency of an electric motor lifting a weight. The joulemeter measures the electrical energy used by the motor.',
   [P(3, 5, r'描述實驗步驟，並說出須量度的物理量。', r'Describe the procedure and state the quantities to be measured.',
      r'記下焦耳計的起始讀數，開動電動機把重物以勻速吊起 \quad 1\\用米尺量度重物上升的高度 $h$，關掉電動機後記下焦耳計的最後讀數 \quad 1\\以 $mgh$ 除以兩讀數之差求效率（重物質量已知） \quad 1',
      r'Note the initial joulemeter reading; switch on the motor to lift the weight at a steady speed \quad 1\\Measure the height $h$ risen with a metre rule; switch off and note the final joulemeter reading \quad 1\\Efficiency $=mgh$ divided by the difference in readings (mass of the weight known) \quad 1', '1+1+1'),
    P(2, 3, r'重物上升了 0.80 m，焦耳計讀數增加了 12.0 J。求電動機的效率。' + GG, r'The weight rises 0.80 m and the joulemeter reading increases by 12.0 J. Find the efficiency of the motor.' + GE,
      r'$mgh=0.50\times9.81\times0.80=%s$ J \quad 1M\\效率 $=\dfrac{%s}{12.0}=%s\%%$ \quad 1A' % (sf(Eu), sf(Eu), sf(Eu / Ej * 100)), r'$mgh=0.50\times9.81\times0.80=%s$ J \quad 1M\\Efficiency $=\dfrac{%s}{12.0}=%s\%%$ \quad 1A' % (sf(Eu), sf(Eu), sf(Eu / Ej * 100)), '1M+1A'),
    P(1, 2, r'為何重物要以勻速上升？', r'Why should the weight rise at a steady speed?', r'令輸入的能量全部用於增加重物的勢能（重物的動能不變），有用輸出才等於 $mgh$ \quad 1', r'So that the weight’s KE does not change and the useful output is just $mgh$ \quad 1', '1')],
   fig_zh=jm('zh'), fig_en=jm('en'))

# ES5 中：扶手電梯 + 空白能量流程圖
n, m, h, t, Pin = 30, 65, 6.0, 20, 15000
Pu = n * m * G * h / t
sq(2, r'一條扶手電梯在 20 s 內把 30 名乘客（每人平均質量 65 kg）由地下升到 6.0 m 高的一樓。電梯電動機的輸入功率為 15 kW。' + GG,
   r'An escalator carries 30 passengers (average mass 65 kg each) up to the first floor, 6.0 m higher, in 20 s. The input power of the escalator motor is 15 kW.' + GE,
   [P(2, 3, r'求扶手電梯的有用輸出功率。', r'Find the useful output power of the escalator.', r'$\dfrac{mgh}{t}=\dfrac{30\times65\times9.81\times6.0}{20}$ \quad 1M\\$=%s$ W \quad 1A' % sci(Pu), r'$\dfrac{mgh}{t}=\dfrac{30\times65\times9.81\times6.0}{20}$ \quad 1M\\$=%s$ W \quad 1A' % sci(Pu), '1M+1A'),
    P(1, 2, r'求扶手電梯的效率。', r'Find the efficiency of the escalator.', r'$\dfrac{%s}{15\,000}=%s\%%$ \quad 1A' % (sci(Pu), sf(Pu / Pin * 100)), r'$\dfrac{%s}{15\,000}=%s\%%$ \quad 1A' % (sci(Pu), sf(Pu / Pin * 100)), '1A'),
    P(2, 3, r'完成下面每秒的能量流程圖，填上 P 及 Q 的能量形式及數值。', r'Complete the energy flow diagram per second below by filling in the form of energy and the value for P and Q.',
      r'P：乘客的重力勢能，$%s$ J \quad 1\\Q：內能（及聲能），$%s$ J \quad 1' % (sci(Pu), sci(Pin - Pu)), r'P: gravitational PE of passengers, $%s$ J \quad 1\\Q: internal energy (and sound), $%s$ J \quad 1' % (sci(Pu), sci(Pin - Pu)), '1+1',
      **ffig(('扶手電梯', 'escalator'), ('電能 15 000 J', 'electrical\\\\energy 15 000 J'), [('P：\\underline{\\hspace{2.5cm}}', 'P: \\underline{\\hspace{2.5cm}}'), ('Q：\\underline{\\hspace{2.5cm}}', 'Q: \\underline{\\hspace{2.5cm}}')]))])

# ES6 中：水力發電
r_, h, Pout = 5000, 80, 3.0e6
Pp = r_ * G * h
sq(2, r'一個小型水力發電站中，水由水塘經管道下降 80 m 到達渦輪機，每秒流過的水的質量為 5000 kg。發電站輸出的電功率為 3.0 MW。' + GG,
   r'In a small hydroelectric power station, water falls 80 m from a reservoir through pipes to the turbines; 5000 kg of water flows through every second. The electrical power output of the station is 3.0 MW.' + GE,
   [P(2, 3, r'求水每秒損失的重力勢能。', r'Find the gravitational PE lost by the water per second.', r'$5000\times9.81\times80$ \quad 1M\\$=%s$ J \quad 1A' % sci(Pp), r'$5000\times9.81\times80$ \quad 1M\\$=%s$ J \quad 1A' % sci(Pp), '1M+1A'),
    P(1, 2, r'求發電站的效率。', r'Find the efficiency of the power station.', r'$\dfrac{3.0\times10^{6}}{%s}=%s\%%$ \quad 1A' % (sci(Pp), sf(Pout / Pp * 100)), r'$\dfrac{3.0\times10^{6}}{%s}=%s\%%$ \quad 1A' % (sci(Pp), sf(Pout / Pp * 100)), '1A'),
    P(2, 3, r'畫出發電站每秒的能量流程圖，標示各能量形式及數值。', r'Draw an energy flow diagram for the station per second, labelling each form of energy and its value.',
      r'輸入：水的重力勢能 $%s$ J；輸出：電能 $3.0\times10^{6}$ J \quad 1\\浪費：內能／聲能等 $%s$ J \quad 1' % (sci(Pp), sci(Pp - Pout)), r'Input: GPE of water $%s$ J; output: electrical energy $3.0\times10^{6}$ J \quad 1\\Wasted: internal energy / sound etc. $%s$ J \quad 1' % (sci(Pp), sci(Pp - Pout)), '1+1'),
    P(1, 2, r'說出一個令發電站效率低於 100% 的原因。', r'State one reason why the efficiency of the station is below 100%.', r'水與管道之間的摩擦／渦輪機轉軸的摩擦／流出的水仍有動能（任何一項） \quad 1', r'Friction between water and pipes / friction at the turbine axle / the water leaving still has KE (any one) \quad 1', '1')])

# ES7 中：斜面 + F–s 圖
F, Ls, m, h = 120, 3.0, 20, 1.2
Win = F * Ls
Eu = m * G * h
sq(2, r'一名學生用一個與斜面平行的拉力 $F$，把一個 20 kg 的木箱沿粗糙斜面拉上 3.0 m，木箱上升了 1.2 m 的豎直高度。$F$ 隨木箱沿斜面位移 $s$ 的變化如下圖所示。' + GG,
   r'A student pulls a 20 kg box 3.0 m up a rough incline with a force $F$ parallel to the incline; the box rises through a vertical height of 1.2 m. The graph shows how $F$ varies with the displacement $s$ of the box along the incline.' + GE,
   [P(2, 3, r'由線圖求拉力所做的功。', r'Find the work done by the pulling force from the graph.', r'面積 $=120\times3.0$ \quad 1M\\$=%s$ J \quad 1A' % g(Win), r'Area $=120\times3.0$ \quad 1M\\$=%s$ J \quad 1A' % g(Win), '1M+1A'),
    P(2, 3, r'求以這方法把木箱升高的效率。', r'Find the efficiency of raising the box in this way.', r'$mgh=20\times9.81\times1.2=%s$ J \quad 1M\\效率 $=\dfrac{%s}{360}=%s\%%$ \quad 1A' % (sf(Eu), sf(Eu), sf(Eu / Win * 100)), r'$mgh=20\times9.81\times1.2=%s$ J \quad 1M\\Efficiency $=\dfrac{%s}{360}=%s\%%$ \quad 1A' % (sf(Eu), sf(Eu), sf(Eu / Win * 100)), '1M+1A'),
    P(1, 2, r'提出一個提高效率的方法。', r'Suggest one way to increase the efficiency.', r'減少摩擦，例如在斜面塗潤滑劑或在木箱下加滾輪 \quad 1', r'Reduce friction, e.g. lubricate the incline or put rollers under the box \quad 1', '1')],
   **gfig(3.5, 0, 140, 0.5, 20, yl=1, xl=2, lines=[[(0, 120), (3.0, 120), (3.0, 0)]]))

# ES8 中：汽車引擎每秒能量流程圖
Pu = 80 - 40 - 16 - 4
Fr = Pu * 1000 / 20
sq(2, r'一輛汽車以 20 %s 的勻速在水平路上行駛。下圖是引擎每秒的能量流程圖。' % MS,
   r'A car travels at a constant speed of 20 %s on a level road. The figure is the energy flow diagram of the engine per second.' % MS,
   [P(2, 3, r'求 Y 及引擎的效率。', r'Find Y and the efficiency of the engine.', r'$Y=80-40-16-4=%s$ kJ \quad 1A\\效率 $=\dfrac{20}{80}=25\%%$ \quad 1A' % g(Pu), r'$Y=80-40-16-4=%s$ kJ \quad 1A\\Efficiency $=\dfrac{20}{80}=25\%%$ \quad 1A' % g(Pu), '1A+1A'),
    P(2, 3, r'求汽車所受的總阻力。', r'Find the total resistive force on the car.', r'勻速：推力 = 阻力，$P=Fv$ \quad 1M\\$F=\dfrac{20\,000}{20}=%s$ N \quad 1A' % g(Fr), r'Constant speed: driving force = resistance, $P=Fv$ \quad 1M\\$F=\dfrac{20\,000}{20}=%s$ N \quad 1A' % g(Fr), '1M+1A'),
    P(1, 2, r'汽車以勻速行駛，動能不變。引擎每秒輸出的 Y 最終變成甚麼形式的能量？', r'The car moves at constant speed, so its KE does not change. What form of energy does the output Y of the engine finally become?',
      r'克服阻力做功，最終變為空氣、輪胎及路面的內能 \quad 1', r'Work is done against resistance; it finally becomes internal energy of the air, tyres and road \quad 1', '1')],
   **ffig(('汽車引擎', 'car engine'), ('化學能 80 kJ', 'chemical\\\\energy 80 kJ'),
          [('推動汽車的有用能量 Y', 'useful energy to drive the car Y'), ('廢氣的內能 40 kJ', 'internal energy of exhaust 40 kJ'),
           ('冷卻系統的內能 16 kJ', 'internal energy to cooling system 16 kJ'), ('摩擦產生的內能 4 kJ', 'internal energy due to friction 4 kJ')]))

# ES9 難：電動機 + 齒輪箱
Pin, e1, e2, m, h = 500, 0.80, 0.75, 150, 10
Pu = Pin * e1 * e2
t = m * G * h / Pu
Ew = Pin * t - m * G * h
sq(3, r'一部絞車由一部電動機及一個齒輪箱組成，用來把一件 150 kg 的貨物以勻速豎直吊起 10 m。電動機的輸入功率為 500 W，效率為 80%；齒輪箱的效率為 75%。' + GG,
   r'A winch, consisting of an electric motor and a gearbox, is used to lift a 150 kg load vertically through 10 m at constant speed. The input power of the motor is 500 W and its efficiency is 80%; the efficiency of the gearbox is 75%.' + GE,
   [P(2, 3, r'求絞車的整體效率及有用輸出功率。', r'Find the overall efficiency of the winch and its useful output power.', r'$0.80\times0.75=60\%%$ \quad 1A\\$500\times0.60=%s$ W \quad 1A' % g(Pu), r'$0.80\times0.75=60\%%$ \quad 1A\\$500\times0.60=%s$ W \quad 1A' % g(Pu), '1A+1A',
      **cfig(('電能', 'electrical\\\\energy'), [('電動機\\\\80%', 'motor\\\\80%'), ('齒輪箱\\\\75%', 'gearbox\\\\75%')], [('浪費', 'wasted'), ('浪費', 'wasted')], ('貨物的\\\\重力勢能', 'GPE of\\\\load'))),
    P(2, 3, r'求把貨物吊起 10 m 所需的時間。', r'Find the time needed to lift the load through 10 m.', r'$300t=150\times9.81\times10$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), r'$300t=150\times9.81\times10$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), '1M+1A'),
    P(2, 3, r'求這過程中浪費的能量。', r'Find the energy wasted during this process.', r'輸入 $=500\times%s=%s$ J \quad 1M\\浪費 $=%s-%s=%s$ J \quad 1A' % (g(t), g(Pin * t), g(Pin * t), g(m * G * h), sf(Ew)), r'Input $=500\times%s=%s$ J \quad 1M\\Wasted $=%s-%s=%s$ J \quad 1A' % (g(t), g(Pin * t), g(Pin * t), g(m * G * h), sf(Ew)), '1M+1A')])

# ES10 難：效率與負載
ms = [0.20, 0.40, 0.60, 0.80]
ins = [x * G * 1.0 + 4.0 for x in ms]
labs = [sf(x) for x in ins]
e60 = 0.60 * G / float(labs[2])
E10 = 1.0 * G + 4.0
sq(3, r'一名學生用一部電動機把不同質量的重物以勻速豎直吊起 1.0 m，並用焦耳計量度每次所消耗的電能，結果如下表。' + GG,
   r'A student uses an electric motor to lift weights of different masses vertically through 1.0 m at constant speed, and measures the electrical energy used each time with a joulemeter. The results are shown in the table.' + GE,
   [P(2, 3, r'求吊起 0.60 kg 重物時電動機的效率。', r'Find the efficiency of the motor when lifting the 0.60 kg weight.', r'$mgh=0.60\times9.81\times1.0=%s$ J \quad 1M\\效率 $=\dfrac{%s}{%s}=%s\%%$ \quad 1A' % (sf(0.6 * G), sf(0.6 * G), labs[2], sf(e60 * 100)), r'$mgh=0.60\times9.81\times1.0=%s$ J \quad 1M\\Efficiency $=\dfrac{%s}{%s}=%s\%%$ \quad 1A' % (sf(0.6 * G), sf(0.6 * G), labs[2], sf(e60 * 100)), '1M+1A'),
    P(2, 4, r'描述電動機的效率如何隨重物質量改變，並利用表中數據解釋。', r'Describe how the efficiency of the motor changes with the mass of the weight, and explain using the data in the table.',
      r'質量愈大，效率愈高 \quad 1\\每次浪費的能量（輸入 − $mgh$）都約為 4.0 J，不隨負載改變；有用能量增加，浪費部分所佔比例便減少 \quad 1', r'The larger the mass, the higher the efficiency \quad 1\\The wasted energy each time (input − $mgh$) is about 4.0 J, independent of the load; as the useful energy increases, the wasted fraction decreases \quad 1', '1+1'),
    P(2, 3, r'預測吊起 1.0 kg 重物 1.0 m 所需的電能，以及此時的效率。', r'Predict the electrical energy needed to lift a 1.0 kg weight through 1.0 m, and the efficiency in this case.',
      r'$9.81+4.0=%s$ J \quad 1A\\效率 $=\dfrac{9.81}{%s}=%s\%%$ \quad 1A' % (sf(E10), sf(E10), sf(G / E10 * 100)), r'$9.81+4.0=%s$ J \quad 1A\\Efficiency $=\dfrac{9.81}{%s}=%s\%%$ \quad 1A' % (sf(E10), sf(E10), sf(G / E10 * 100)), '1A+1A')],
   **tfig([(('重物質量 / kg', 'Mass of weight / kg'), [sf(x, 2) for x in ms]), (('消耗的電能 / J', 'Electrical energy used / J'), labs)], cw=1.3, hw=4.2))

# ---------- 效率 S（6 題）----------
s(1, 2, 3, r'一把電風扇每秒消耗 50 J 電能，令空氣每秒獲得 36 J 動能。求電風扇的效率。', r'An electric fan uses 50 J of electrical energy per second and gives 36 J of kinetic energy to the air per second. Find the efficiency of the fan.',
  r'效率 $=\dfrac{36}{50}\times100\%$ \quad 1M\\$=72\%$ \quad 1A', r'Efficiency $=\dfrac{36}{50}\times100\%$ \quad 1M\\$=72\%$ \quad 1A')

s(1, 2, 3, r'一部機器的效率為 25%。若它的有用輸出能量為 300 J，求它的輸入能量。', r'A machine has an efficiency of 25%. If its useful output energy is 300 J, find its input energy.',
  r'$0.25=\dfrac{300}{E_\text{in}}$ \quad 1M\\$E_\text{in}=1200$ J \quad 1A', r'$0.25=\dfrac{300}{E_\text{in}}$ \quad 1M\\$E_\text{in}=1200$ J \quad 1A')

X = 2400 - 1500 - 700
s(2, 3, 4, r'下圖是一部攪拌機的能量流程圖，其中只有刀片的動能是有用的輸出。求 (i) 圖中的 X；(ii) 攪拌機的效率。',
  r'The figure is the energy flow diagram of a blender, in which only the kinetic energy of the blades is useful output. Find (i) X in the figure; (ii) the efficiency of the blender.',
  r'(i) $X=2400-1500-700=%s$ J \quad 1A\\(ii) 效率 $=\dfrac{1500}{2400}$ \quad 1M\\$=%s\%%$ \quad 1A' % (g(X), sf(1500 / 2400 * 100)),
  r'(i) $X=2400-1500-700=%s$ J \quad 1A\\(ii) Efficiency $=\dfrac{1500}{2400}$ \quad 1M\\$=%s\%%$ \quad 1A' % (g(X), sf(1500 / 2400 * 100)),
  **ffig(('攪拌機', 'blender'), ('電能 2400 J', 'electrical\\\\energy 2400 J'),
         [('刀片的動能 1500 J', 'KE of blades 1500 J'), ('內能 700 J', 'internal energy 700 J'), ('聲能 X', 'sound energy X')]))

Pin = 500 * G * 15 / 30 / 0.45
s(2, 2, 3, r'一部效率為 45% 的起重機在 30 s 內把一件 500 kg 的貨物以勻速豎直吊起 15 m。求起重機的輸入功率。' + GG,
  r'A crane of efficiency 45% lifts a 500 kg load vertically through 15 m at constant speed in 30 s. Find the input power of the crane.' + GE,
  r'有用功率 $=\dfrac{500\times9.81\times15}{30}=%s$ W \quad 1M\\輸入功率 $=\dfrac{%s}{0.45}=%s$ W \quad 1A' % (sf(500 * G * 15 / 30), sf(500 * G * 15 / 30), sci(Pin)),
  r'Useful power $=\dfrac{500\times9.81\times15}{30}=%s$ W \quad 1M\\Input power $=\dfrac{%s}{0.45}=%s$ W \quad 1A' % (sf(500 * G * 15 / 30), sf(500 * G * 15 / 30), sci(Pin)))

m_w, F_w, s_w, h_w = 55, 200, 8.0, 2.0
Win_w = F_w * s_w
Wout_w = m_w * G * h_w
eta = Wout_w / Win_w
s(2, 3, 4, r'建築地盤上，一名工人用一套滑輪組把一包質量 55 kg 的水泥吊上棚架。他以 200 N 的力把繩拉下 8.0 m，水泥以勻速上升了 2.0 m。求滑輪組的效率。' + GG,
  r'On a construction site, a worker uses a pulley block to raise a 55 kg bag of cement onto the scaffolding. He pulls the rope down 8.0 m with a force of 200 N, and the bag rises 2.0 m at constant speed. Find the efficiency of the pulley block.' + GE,
  r'輸入 $=200\times8.0=%s$ J \quad 1M\\有用輸出 $=55\times9.81\times2.0=%s$ J \quad 1M\\效率 $=\dfrac{%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (g(Win_w), sf(Wout_w), sf(Wout_w, 4), g(Win_w), sf(eta * 100)),
  r'Input $=200\times8.0=%s$ J \quad 1M\\Useful output $=55\times9.81\times2.0=%s$ J \quad 1M\\Efficiency $=\dfrac{%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (g(Win_w), sf(Wout_w), sf(Wout_w, 4), g(Win_w), sf(eta * 100)))

h3 = 2.0 * 0.7 ** 3
s(3, 3, 4, r'一個球由 2.0 m 高處靜止落下，第一次反彈後升到 1.4 m 高。假設每次撞地後球保留的機械能所佔比例都相同，不計空氣阻力。求球第三次反彈後能升到的高度。',
  r'A ball is dropped from rest at a height of 2.0 m and rises to 1.4 m after the first bounce. Assume the fraction of mechanical energy kept by the ball is the same for every bounce, and neglect air resistance. Find the height reached by the ball after the third bounce.',
  r'每次保留的比例 $=\dfrac{mg(1.4)}{mg(2.0)}=0.70$ \quad 1M\\$h_3=2.0\times0.70^3$ \quad 1M\\$=%s$ m \quad 1A' % sf(h3),
  r'Fraction kept each time $=\dfrac{mg(1.4)}{mg(2.0)}=0.70$ \quad 1M\\$h_3=2.0\times0.70^3$ \quad 1M\\$=%s$ m \quad 1A' % sf(h3))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    for q in Q:
        if id(q) in COR:
            c = COR[id(q)]
            i = 'ABCD'.index(q['answer'])
            if 'opts' in q:
                assert q['opts'][i] == c, (q['opts'], c)
            else:
                assert q['opts_zh'][i] == (c[0] if isinstance(c, tuple) else c) and q['opts_en'][i] == (c[1] if isinstance(c, tuple) else c)
    from collections import Counter
    n = Counter()
    for q in Q:
        n[(q['topic'], q['kind'])] += 1
        if q['kind'] == 'MC' and not q.get('optfig'):
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8 and 2 <= len(q['parts']) <= 4, (q['zh'][:30], tot)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    want = {'work': (17, 10, 7), 'ke': (17, 10, 7), 'eff': (16, 10, 6)}
    for t, (a, b, c) in want.items():
        assert (n[(t, 'MC')], n[(t, 'SQ')], n[(t, 'S')]) == (a, b, c), (t, n)
    assert len(Q) == 100
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    return d, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_selfcheck()
