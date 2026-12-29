# D5 新題（批次 D5-b7）：兩導線的合磁場、線圈與螺線管、量度磁場的實驗
# focus：綜合題及難題——多步比例、設計實驗、逆向推算
# 限制：不用電勢、不用任何磁場探測儀器（只用指南針、磁針、鐵屑）、電磁感應、F = BIl
import math
import random
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有溫度計／燈泡圖）

TOPICS = {
    'combine': {'zh': '兩導線的合磁場', 'en': 'Combined fields of two wires'},
    'coil': {'zh': '線圈與螺線管', 'en': 'Coils and solenoids'},
    'exp': {'zh': '量度及研究磁場的實驗', 'en': 'Experiments on magnetic fields'},
}
T = 'combine'
MU0 = 4 * math.pi * 1e-7
K = 2e-7  # μ0/(2π)
MU_ZH = r'（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）'
MU_EN = r'($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)'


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
    from decimal import Decimal, ROUND_HALF_UP
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


def BT(x, n=3):
    """磁場（T），科學記數，含 $。"""
    return r'$%s$ T' % sci(x, n)


def Bvec(wire, p):
    """長直導線 (x, y, I)（I > 0 表示出紙，單位 m、A）在 p 點的磁場向量。"""
    x, y, I = wire
    rx, ry = p[0] - x, p[1] - y
    r2 = rx * rx + ry * ry
    return (K * I * (-ry) / r2, K * I * rx / r2)


def vadd(*v):
    return (sum(a[0] for a in v), sum(a[1] for a in v))


def mag(v):
    return math.hypot(v[0], v[1])


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line width=0.6pt]'
END = r'\end{tikzpicture}'


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def wsym(x, y, d, r=0.2):
    """⊙（d='o'，出紙）或 ⊗（d='x'，入紙）。"""
    b = r'\draw[line width=0.9pt,fill=white] (%.3f,%.3f) circle (%.2f);' % (x, y, r)
    if d == 'o':
        b += r'\fill (%.3f,%.3f) circle (%.3f);' % (x, y, r * 0.28)
    else:
        c = r * 0.707
        b += r'\draw[line width=0.9pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
            x - c, y - c, x + c, y + c, x - c, y + c, x + c, y - c)
    return b


def dimh(x1, x2, y, lab, pos='below', tick=0.25):
    return (r'\draw[gray] (%.3f,%.3f) -- ++(0,%.2f) (%.3f,%.3f) -- ++(0,%.2f);' % (x1, y - tick / 2, tick, x2, y - tick / 2, tick) +
            r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab))


def dimv(x, y1, y2, lab, pos='right', tick=0.25):
    return (r'\draw[gray] (%.3f,%.3f) -- ++(%.2f,0) (%.3f,%.3f) -- ++(%.2f,0);' % (x - tick / 2, y1, tick, x - tick / 2, y2, tick) +
            r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x, y1, x, y2, pos, lab))


def wires(L, ws, pts=(), dims=(), extra='', axis=None):
    """截面圖：ws = [(x, y, 'o'/'x', 標籤, 標籤位置)]；pts = [(x, y, 標籤, 位置)]；
    dims = [('h', x1, x2, y, 文字) 或 ('v', x, y1, y2, 文字, 位置)]；axis = (x1, x2, y) 虛線。"""
    b = PIC
    if axis:
        b += r'\draw[dashed,gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (axis[0], axis[2], axis[1], axis[2])
    b += extra
    for d in dims:
        if d[0] == 'h':
            b += dimh(d[1], d[2], d[3], d[4], d[5] if len(d) > 5 else 'below')
        else:
            b += dimv(d[1], d[2], d[3], d[4], d[5] if len(d) > 5 else 'right')
    for (x, y, d, lab, pos) in ws:
        b += wsym(x, y, d)
        if lab:
            ox, oy = {'above': (0, 0.2), 'below': (0, -0.2), 'left': (-0.2, 0), 'right': (0.2, 0)}.get(pos, (0, 0))
            b += r'\node[%s,inner sep=3pt,align=center] at (%.3f,%.3f) {%s};' % (pos, x + ox, y + oy, lab)
    for (x, y, lab, pos) in pts:
        b += r'\fill (%.3f,%.3f) circle (1.7pt); \node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x, y, pos, x, y, lab)
    return b + END


def compass(x, y, ang, r=0.32):
    """指南針：ang 為 N 極所指方向（度，0 = 向右，90 = 向上）。N 端塗黑。"""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy * 0.09, ux * 0.09
    tip = (x + ux * r * 0.85, y + uy * r * 0.85)
    tail = (x - ux * r * 0.85, y - uy * r * 0.85)
    b = r'\draw[line width=0.8pt,fill=white] (%.3f,%.3f) circle (%.2f);' % (x, y, r)
    b += r'\fill (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (tip[0], tip[1], x + px, y + py, x - px, y - py)
    b += r'\draw[fill=white] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (tail[0], tail[1], x + px, y + py, x - px, y - py)
    return b


def north(x, y, L):
    lab = '北' if L == 'zh' else 'N'
    return r'\draw[-{Stealth[length=2.4mm]},line width=0.9pt] (%.2f,%.2f) -- (%.2f,%.2f) node[above,inner sep=2pt] {%s};' % (x, y, x, y + 0.9, lab)


def batt(x, y, pos='L'):
    """水平電池：長板為正極。pos='L' 正極在左。兩端接點為 (x-0.07, y) 及 (x+0.07, y)。"""
    xl, xs = (x - 0.07, x + 0.07) if pos == 'L' else (x + 0.07, x - 0.07)
    return (r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (xl, y - 0.34, xl, y + 0.34) +
            r'\draw[line width=2.2pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (xs, y - 0.17, xs, y + 0.17))


def midarrow(x1, y1, x2, y2, opt='line width=0.9pt'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = (x2 - x1) * 0.06, (y2 - y1) * 0.06
    return r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx - dx, my - dy, mx + dx, my + dy)


def solenoid(L, n=8, p=0.45, h=0.65, arrows=None, ends=('X', 'Y'), battery=None, core=False, extra='', comp=None):
    """螺線管（水平）。前面的線段實線、後面虛線。arrows='up'/'down'：在前面線段畫電流箭咀。
    battery='L'/'R'：在下方接電池（正極在左／右）。comp=(x, y, 角度)：指南針。"""
    x0 = 0.0
    x1 = x0 + n * p
    b = PIC
    if core:
        b += r'\fill[gray!25] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0 - 0.35, -h * 0.6, x1 + 0.35, h * 0.6)
        b += r'\draw (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0 - 0.35, -h * 0.6, x1 + 0.35, h * 0.6)
    for i in range(n):
        xa = x0 + i * p
        b += r'\draw[gray,dashed,line width=0.6pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (xa + p / 2, h, xa + p, -h)
    for i in range(n):
        xa = x0 + i * p
        b += r'\draw[line width=1.2pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (xa, -h, xa + p / 2, h)
        if arrows and i in (1, n // 2, n - 2):
            if arrows == 'up':
                b += midarrow(xa, -h, xa + p / 2, h)
            else:
                b += midarrow(xa + p / 2, h, xa, -h)
    if ends:
        b += r'\node[left,inner sep=6pt] at (%.3f,0) {%s}; \node[right,inner sep=6pt] at (%.3f,0) {%s};' % (
            x0 - (0.35 if core else 0), ends[0], x1 + (0.35 if core else 0), ends[1])
    if battery:
        yb = -h - 1.3
        xm = (x0 + x1) / 2
        b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, -h, x0, yb, xm - 0.07, yb)
        b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, -h, x1, yb, xm + 0.07, yb)
        b += batt(xm, yb, battery)
    if comp:
        b += compass(*comp)
    b += extra
    return b + END


def coilface(L, cw=True, lab=True):
    """面向觀察者的圓形線圈，箭咀表示電流方向；O 為中心。"""
    R = 1.3
    b = PIC + r'\draw[line width=1.4pt] (0,0) circle (%.2f);' % R
    b += r'\draw[line width=1.4pt] (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (-0.15, -R, -0.15, -R - 1.0, 0.15, -R, 0.15, -R - 1.0)
    b += r'\fill[white] (-0.12,%.2f) rectangle (0.12,%.2f);' % (-R - 0.05, -R + 0.05)
    for ang in (90, 210, 330):
        a = math.radians(ang)
        x, y = R * math.cos(a), R * math.sin(a)
        tx, ty = (math.sin(a), -math.cos(a)) if cw else (-math.sin(a), math.cos(a))
        b += r'\draw[line width=1.0pt,-{Stealth[length=2.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.15 * tx, y - 0.15 * ty, x + 0.2 * tx, y + 0.2 * ty)
    if lab:
        b += r'\fill (0,0) circle (1.6pt); \node[above right,inner sep=2pt] at (0,0) {O};'
    return b + END


def graph(L, xlab, ylab, xmax, ymax, nx, ny, xstep_lab, ystep_lab, line=None, pts=(), s=0.55, xfmt='%g', yfmt='%g'):
    """方格線圖（正方形格，每格 s）：x 軸 0..xmax 分 nx 格；y 軸 0..ymax 分 ny 格。
    line = ((x1, y1), (x2, y2)) 數據單位；pts = 數據點。xstep_lab/ystep_lab：每隔多少格標數字。"""
    W, H = nx * s, ny * s
    X = lambda v: v / xmax * W
    Y = lambda v: v / ymax * H
    b = PIC + r'\draw[gray!45,line width=0.3pt,step=%.3f] (0,0) grid (%.3f,%.3f);' % (s, W, H)
    b += r'\draw[-{Stealth[length=2.2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.5, xlab)
    b += r'\draw[-{Stealth[length=2.2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.5, ylab)
    for i in range(0, nx + 1, xstep_lab):
        b += r'\node[below,font=\footnotesize] at (%.3f,0) {%s};' % (i * s, xfmt % (xmax * i / nx))
    for j in range(ystep_lab, ny + 1, ystep_lab):
        b += r'\node[left,font=\footnotesize] at (0,%.3f) {%s};' % (j * s, yfmt % (ymax * j / ny))
    if line:
        (a1, b1), (a2, b2) = line
        b += r'\draw[line width=1.1pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(a1), Y(b1), X(a2), Y(b2))
    for (u, v) in pts:
        b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- ++(0.16,0.16) (%.3f,%.3f) -- ++(0.16,-0.16);' % (X(u) - 0.08, Y(v) - 0.08, X(u) - 0.08, Y(v) + 0.08)
    return b + END


def tablev(L, head, rows, cws, rh=0.62):
    """直排表格：head = [欄標題...]，rows = [[值...], ...]，cws = 各欄寬。"""
    W = sum(cws)
    H = rh * (len(rows) + 1)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows) + 1):
        b += r'\draw%s (0,%.2f) -- (%.2f,%.2f);' % ('[line width=0.9pt]' if r == 1 else '', -r * rh, W, -r * rh)
    x = 0
    xs = []
    for c in cws:
        xs.append(x + c / 2)
        x += c
        if x < W - 1e-6:
            b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, row in enumerate([head] + rows):
        y = -(r + 0.5) * rh
        for c, v in enumerate(row):
            b += r'\node at (%.2f,%.2f) {%s};' % (xs[c], y, v)
    return b + END


def tableh(L, rows, hw, cw, rh=0.62):
    """橫排表格：rows = [(標題, [值...]), ...]。"""
    ncol = len(rows[0][1])
    W = hw + ncol * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    b += r'\draw[line width=0.9pt] (%.2f,0) -- (%.2f,%.2f);' % (hw, hw, -H)
    for c in range(1, ncol):
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (hw + c * cw, hw + c * cw, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
Q = []
_AUTO = []   # 待分配答案字母的 MC


def mc(diff, zh, en, correct, wrong, why_zh, why_en, sort=False, **kw):
    """correct / wrong 可以是字串或 (中, 英)。sort=True：數值選項由小至大排列，答案字母由位置決定。"""
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'why_zh': why_zh, 'why_en': why_en,
         '_c': correct, '_w': list(wrong), '_sort': sort}
    d.update(kw)
    Q.append(d)
    if not sort:
        _AUTO.append(d)
    return d


def _num(o):
    import re
    s = o[0] if isinstance(o, tuple) else o
    s = s.replace(',', '')
    m = re.search(r'(-?\d+(?:\.\d+)?)\\times10\^\{(-?\d+)\}', s)
    if m:
        return float(m.group(1)) * 10 ** int(m.group(2))
    m = re.search(r'-?\d+(\.\d+)?', s)
    return float(m.group(0))


def _build(d, letter):
    opts = list(d['_w'])
    opts.insert('ABCD'.index(letter), d['_c'])
    d['answer'] = letter
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        c = d['_c']
        CHECK.append((d['opts_zh'], c[0] if isinstance(c, tuple) else c, letter))
        CHECK.append((d['opts_en'], c[1] if isinstance(c, tuple) else c, letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, d['_c'], letter))


def _finalize():
    cnt = {k: 0 for k in 'ABCD'}
    for d in Q:
        if d['kind'] == 'MC' and d['_sort']:
            allo = sorted([d['_c']] + d['_w'], key=_num)
            letter = 'ABCD'[allo.index(d['_c'])]
            d['_w'] = [o for o in allo if o is not d['_c']]
            _build(d, letter)
            cnt[letter] += 1
    n = sum(1 for d in Q if d['kind'] == 'MC')
    target = {k: n // 4 + (1 if i < n % 4 else 0) for i, k in enumerate('ABCD')}
    pool = []
    for k in 'ABCD':
        pool += [k] * max(0, target[k] - cnt[k])
    while len(pool) < len(_AUTO):
        pool.append('ABCD'[len(pool) % 4])
    rng = random.Random(5707)
    rng.shuffle(pool)
    for d, letter in zip(_AUTO, pool):
        _build(d, letter)
    for d in Q:
        if d['kind'] == 'MC':
            for k in ('_c', '_w', '_sort'):
                d.pop(k, None)


def st(n):
    """判斷題選項 (中, 英)。"""
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sts(c, *w):
    return st(c), [st(x) for x in w]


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


# =====================================================================
# 兩導線的合磁場 MC（17）
# =====================================================================
T = 'combine'

# c1 易：反向電流中點的磁場大小
I, d = 3.0, 0.12
B1 = K * I / (d / 2)
v = vadd(Bvec((-0.06, 0, I), (0, 0)), Bvec((0.06, 0, -I), (0, 0)))
assert abs(mag(v) - 2 * B1) < 1e-12
mc(1,
   r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 12 cm，各載有 3.0 A 的電流，X 的電流出紙、Y 的電流入紙（如圖）。M 為 XY 的中點。兩電流在 M 點所產生的合磁場的大小是多少？' + MU_ZH,
   r'Two long straight parallel wires X and Y are perpendicular to the paper and 12 cm apart. Each carries a current of 3.0 A; the current in X is out of the paper and that in Y is into the paper (see the figure). M is the mid-point of XY. What is the magnitude of the resultant magnetic field at M due to the two currents? ' + MU_EN,
   '0', [BT(B1, 2), BT(2 * B1, 2), BT(4 * B1, 2)],
   r'每條導線在 M 點產生 $B=\dfrac{\mu_0I}{2\pi r}=\dfrac{(4\pi\times10^{-7})(3.0)}{2\pi(0.06)}=%s$ T。用右手握拳定則，兩者在 M 點的方向相同（都向上），所以合磁場 $=2\times%s=%s$ T。0 是誤以為兩磁場抵消；$%s$ T 只計一條導線；$%s$ T 是把 $2\pi r$ 寫成 $\pi r$。' % (sci(B1, 2), sci(B1, 2), sci(2 * B1, 2), sci(B1, 2), sci(4 * B1, 2)),
   r'Each wire gives $B=\dfrac{\mu_0I}{2\pi r}=\dfrac{(4\pi\times10^{-7})(3.0)}{2\pi(0.06)}=%s$ T at M. By the right-hand grip rule both fields at M point the same way (upwards), so the resultant is $2\times%s=%s$ T. 0 wrongly assumes the fields cancel; $%s$ T counts one wire only; $%s$ T uses $\pi r$ instead of $2\pi r$.' % (sci(B1, 2), sci(B1, 2), sci(2 * B1, 2), sci(B1, 2), sci(4 * B1, 2)),
   sort=True,
   fig=wires('zh', [(0, 0, 'o', 'X', 'above'), (4, 0, 'x', 'Y', 'above')], pts=[(2, 0, 'M', 'below')],
             dims=[('h', 0, 4, -0.9, '12 cm')], axis=(-0.6, 4.6, 0)))

# c2 易：外側一點的合磁場方向
v = vadd(Bvec((0, 0, -1), (0.09, 0)), Bvec((0.06, 0, 1), (0.09, 0)))
assert v[1] > 0 and abs(v[0]) < 1e-15
mc(1,
   r'兩條平行長直導線 X 和 Y 垂直於紙面，載有大小相等的電流，X 的電流入紙、Y 的電流出紙。P 點在 XY 連線上、Y 的右方（如圖）。P 點的合磁場方向是',
   r'Two long straight parallel wires X and Y are perpendicular to the paper and carry currents of equal magnitude; the current in X is into the paper and that in Y is out of the paper. Point P lies on line XY to the right of Y (see the figure). The direction of the resultant magnetic field at P is',
   ('向上（指向紙的頂部）', 'upwards (towards the top of the page)'),
   [('向下（指向紙的底部）', 'downwards (towards the bottom of the page)'), ('向右', 'to the right'), ('零（沒有磁場）', 'zero (no field)')],
   r'在 P 點，Y（出紙）的磁場向上，X（入紙）的磁場向下。P 離 Y 較近，Y 的磁場較強，所以合磁場向上。選「向下」是只考慮 X 或把出紙入紙的方向弄反；磁場方向與導線的連線垂直，不會向右；兩磁場大小不同，不會抵消。',
   r'At P the field of Y (out of the paper) points upwards and that of X (into the paper) points downwards. P is closer to Y, so the field of Y is stronger and the resultant is upwards. ‘Downwards’ considers X only or mixes up the directions; the fields are perpendicular to line XY so cannot point to the right; the two fields have different magnitudes so they do not cancel.',
   fig=wires('zh', [(0, 0, 'x', 'X', 'above'), (2.6, 0, 'o', 'Y', 'above')], pts=[(4.0, 0, 'P', 'above')], axis=(-0.6, 4.6, 0)))

# c3 易：同向等電流——合磁場為零的位置
mc(1,
   r'兩條平行長直導線垂直於紙面，載有大小相等、方向相同的電流。在紙面上（即垂直於導線的平面上），合磁場為零的位置是',
   r'Two long straight parallel wires are perpendicular to the paper and carry equal currents in the same direction. On the paper (the plane perpendicular to the wires), the resultant magnetic field is zero',
   ('只在兩導線之間的中點', 'only at the mid-point between the wires'),
   [('在兩導線連線的垂直平分線上的每一點', 'at every point on the perpendicular bisector of the line joining the wires'),
    ('在兩導線的連線上、兩導線外側的某一點', 'at a point on the line through the wires, outside the pair'),
    ('沒有任何一點', 'at no point at all')],
   r'在中點，兩磁場大小相等、方向相反，互相抵消。在垂直平分線上的其他點，兩磁場大小相等但方向不是相反：沿垂直平分線方向的分量抵消，平行於兩導線連線的分量相加，合磁場不為零。在兩導線外側，兩磁場方向相同，不會抵消。',
   r'At the mid-point the two fields are equal and opposite, so they cancel. At other points on the perpendicular bisector the fields are equal but not opposite: the components along the bisector cancel while the components parallel to the line joining the wires add, so the resultant is not zero. Outside the pair the two fields are in the same direction and cannot cancel.')

# c4 易：兩個互相垂直的磁場相加
mc(1,
   r'在 P 點，導線 X 的電流所產生的磁場為 6.0 $\mu$T，方向向右；導線 Y 的電流所產生的磁場為 8.0 $\mu$T，方向向上。P 點的合磁場的大小是多少？',
   r'At point P, the magnetic field due to the current in wire X is 6.0 $\mu$T to the right, and that due to the current in wire Y is 8.0 $\mu$T upwards. What is the magnitude of the resultant magnetic field at P?',
   r'10 $\mu$T', [r'2.0 $\mu$T', r'7.0 $\mu$T', r'14 $\mu$T'],
   r'磁場是向量，兩者互相垂直：$B=\sqrt{6.0^2+8.0^2}=10\ \mu$T。14 $\mu$T 是把大小直接相加；2.0 $\mu$T 是直接相減；7.0 $\mu$T 是取平均。',
   r'Magnetic fields are vectors and these two are perpendicular: $B=\sqrt{6.0^2+8.0^2}=10\ \mu$T. 14 $\mu$T adds the magnitudes directly; 2.0 $\mu$T subtracts them; 7.0 $\mu$T takes the average.',
   sort=True)

# c5 易：遠處的磁場
mc(1,
   r'兩條平行長直導線靠得很近，載有大小同為 $I$、方向相同的電流。在離兩導線很遠（距離遠大於兩導線的間距）的一點，合磁場大約等於',
   r'Two long straight parallel wires are very close together and carry currents of the same magnitude $I$ in the same direction. At a point very far from the wires (distance much larger than their separation), the resultant magnetic field is approximately equal to that of',
   ('一條載有 $2I$ 的長直導線在同一距離產生的磁場', 'a single long straight wire carrying $2I$ at the same distance'),
   [('零', 'zero (no field)'),
    ('一條載有 $I$ 的長直導線在同一距離產生的磁場', 'a single long straight wire carrying $I$ at the same distance'),
    ('一條載有 $\\dfrac{I}{2}$ 的長直導線在同一距離產生的磁場', 'a single long straight wire carrying $\\dfrac{I}{2}$ at the same distance')],
   r'在遠處，該點與兩導線的距離幾乎相同，兩磁場的方向也幾乎相同，所以合磁場約為一條導線的兩倍，即相當於一條載有 $2I$ 的導線。只有電流方向相反時，遠處的磁場才會接近零。',
   r'Far away, the point is almost equidistant from the two wires and their fields point in almost the same direction, so the resultant is about twice that of one wire, i.e. like one wire carrying $2I$. The far field would be nearly zero only if the currents were opposite.')

# c6 中：導線上下排列，右方一點的方向
a, hh = 0.03, 0.04
v = vadd(Bvec((0, a, 1), (hh, 0)), Bvec((0, -a, 1), (hh, 0)))
assert v[1] > 0 and abs(v[0]) < 1e-15
mc(2,
   r'兩條平行長直導線 X 和 Y 垂直於紙面，X 在 Y 的正上方，兩者載有大小相等、出紙的電流。P 點在 XY 的垂直平分線上、兩導線的右方（如圖）。P 點的合磁場方向是',
   r'Two long straight parallel wires X and Y are perpendicular to the paper, with X directly above Y. They carry equal currents out of the paper. Point P lies on the perpendicular bisector of XY, to the right of the wires (see the figure). The direction of the resultant magnetic field at P is',
   ('向上', 'upwards'), [('向下', 'downwards'), ('向右', 'to the right'), ('向左', 'to the left')],
   r'每個磁場都與該導線到 P 的連線垂直。X 在 P 的磁場指向右上方，Y 在 P 的磁場指向左上方，兩者大小相等，左右分量抵消，上下分量相加，所以合磁場向上。選「向下」是把出紙電流的磁場方向弄反；向左或向右是誤把磁場方向當作沿着導線到 P 的連線。',
   r'Each field is perpendicular to the line from its wire to P. At P the field of X points up and to the right, and that of Y points up and to the left. They have equal magnitudes, so the horizontal components cancel and the vertical components add: the resultant is upwards. ‘Downwards’ reverses the field direction of an outward current; left or right wrongly takes the field along the line from the wire to P.',
   fig=wires('zh', [(0, 1.0, 'o', 'X', 'left'), (0, -1.0, 'o', 'Y', 'left')], pts=[(2.6, 0, 'P', 'right')],
             extra=r'\draw[dashed,gray] (-0.6,0) -- (3.2,0); \draw[gray] (0,1.0) -- (2.6,0) -- (0,-1.0);'))

# c7 中：同向不等電流的零磁場位置
I1, I2, dd = 1.5, 4.5, 16.0
x0 = dd * I1 / (I1 + I2)
xo = dd * I1 / (I2 - I1)
mc(2,
   r'兩條平行長直導線 P 和 Q 相距 16 cm，P 載有 1.5 A、Q 載有 4.5 A 的電流，兩電流方向相同。在垂直於導線並通過兩導線的直線上，合磁場為零的位置在',
   r'Two long straight parallel wires P and Q are 16 cm apart. P carries 1.5 A and Q carries 4.5 A, in the same direction. On the line perpendicular to and passing through both wires, the resultant magnetic field is zero at a point',
   ('兩導線之間，離 P %s cm' % sf(x0, 2), 'between the wires, %s cm from P' % sf(x0, 2)),
   [('兩導線之間，離 P %s cm' % sf(dd - x0, 2), 'between the wires, %s cm from P' % sf(dd - x0, 2)),
    ('兩導線之間的中點', 'at the mid-point between the wires'),
    ('P 的外側，離 P %s cm' % sf(xo, 2), 'outside P (on the side away from Q), %s cm from P' % sf(xo, 2))],
   r'電流同向，零點在兩導線之間，並靠近電流較小的 P。設離 P $x$：$\dfrac{1.5}{x}=\dfrac{4.5}{16-x}$，$x=%s$ cm。%s cm 是把零點放在靠近 Q 的一邊；中點只適用於兩電流相等；外側的答案是電流反向時的情況。' % (sf(x0, 2), sf(dd - x0, 2)),
   r'With currents in the same direction the zero point lies between the wires, nearer the smaller current P. Let it be $x$ from P: $\dfrac{1.5}{x}=\dfrac{4.5}{16-x}$, $x=%s$ cm. %s cm puts it nearer Q; the mid-point only applies to equal currents; the point outside P is the case of opposite currents.' % (sf(x0, 2), sf(dd - x0, 2)))

# c8 中：反向不等電流的零磁場位置
I1, I2, dd = 1.5, 4.0, 8.0
xo = dd * I1 / (I2 - I1)
xb = dd * I1 / (I1 + I2)
mc(2,
   r'兩條平行長直導線 P 和 Q 相距 8.0 cm，P 載有 1.5 A 出紙的電流，Q 載有 4.0 A 入紙的電流。在垂直於導線並通過兩導線的直線上，合磁場為零的位置在',
   r'Two long straight parallel wires P and Q are 8.0 cm apart. P carries 1.5 A out of the paper and Q carries 4.0 A into the paper. On the line perpendicular to and passing through both wires, the resultant magnetic field is zero at a point',
   ('P 的外側（遠離 Q 的一邊），離 P %s cm' % sf(xo, 2), 'outside P (on the side away from Q), %s cm from P' % sf(xo, 2)),
   [('兩導線之間，離 P %s cm' % sf(xb, 2), 'between the wires, %s cm from P' % sf(xb, 2)),
    ('Q 的外側（遠離 P 的一邊），離 Q %s cm' % sf(xo, 2), 'outside Q (on the side away from P), %s cm from Q' % sf(xo, 2)),
    ('P 的外側（遠離 Q 的一邊），離 P %s cm' % sf(xo + dd, 2), 'outside P (on the side away from Q), %s cm from P' % sf(xo + dd, 2))],
   r'電流反向時，兩導線之間的磁場同向，不會抵消；零點在外側並靠近電流較小的 P。設離 P $x$：$\dfrac{1.5}{x}=\dfrac{4.0}{x+8.0}$，$x=%s$ cm。%s cm 是用了同向電流的方法；Q 外側靠近大電流，大電流的磁場較強，不可能抵消；%s cm 是把離 Q 的距離當作離 P 的距離。' % (sf(xo, 2), sf(xb, 2), sf(xo + dd, 2)),
   r'With opposite currents the fields between the wires are in the same direction and cannot cancel; the zero point is outside, nearer the smaller current P. Let it be $x$ from P: $\dfrac{1.5}{x}=\dfrac{4.0}{x+8.0}$, $x=%s$ cm. %s cm uses the method for currents in the same direction; outside Q the larger current is nearer, so its field always dominates; %s cm is the distance from Q taken as the distance from P.' % (sf(xo, 2), sf(xb, 2), sf(xo + dd, 2)))

# c9 中：反向等電流判斷題
c, w = sts('123', '12', '13', '23')
mc(2,
   r'兩條平行長直導線載有大小相等、方向相反的電流。考慮在垂直於導線的平面上的點。以下哪些陳述是正確的？\\(1) 兩導線之間的中點的合磁場是一條導線所產生的磁場的兩倍。\\(2) 在通過兩導線的直線上，沒有一點的合磁場為零（不計無限遠處）。\\(3) 在離兩導線很遠的地方，合磁場比只有一條導線時的磁場弱。',
   r'Two long straight parallel wires carry equal currents in opposite directions. Consider points on a plane perpendicular to the wires. Which of the following statements is/are correct?\\(1) The resultant field at the mid-point between the wires is twice the field due to one wire.\\(2) On the line through the two wires, there is no point (apart from infinity) where the resultant field is zero.\\(3) Far away from the wires, the resultant field is weaker than the field of one wire alone.',
   c, w,
   r'(1) 正確：在中點兩磁場同向，大小相等，合磁場為兩倍。(2) 正確：兩導線之間磁場同向；外側離較近的導線較近，其磁場永遠較強，不能抵消。(3) 正確：遠處兩磁場大小相近而方向幾乎相反，大部分互相抵消。',
   r'(1) Correct: at the mid-point the two equal fields are in the same direction. (2) Correct: between the wires the fields are in the same direction; outside, the nearer wire always gives the stronger field, so they cannot cancel. (3) Correct: far away the two fields have nearly equal magnitudes and nearly opposite directions, so they largely cancel.')

# c10 中：豎直導線向下電流與地磁場的中性點
I, BE = 12.0, 3.0e-5
r = K * I / BE
vE = Bvec((0, 0, -I), (r, 0))   # 由上俯視：向下電流 = 入紙；x 向東、y 向北
assert vE[1] < 0
mc(2,
   r'一條豎直長直導線載有 12 A 向下的電流。該處地球磁場的水平分量為 $3.0\times10^{-5}$ T，指向北。在導線周圍的水平面上，合磁場（水平方向）為零的一點在' + MU_ZH,
   r'A vertical long straight wire carries a downward current of 12 A. The horizontal component of the Earth’s magnetic field there is $3.0\times10^{-5}$ T, pointing north. On a horizontal plane around the wire, the point where the resultant (horizontal) magnetic field is zero is ' + MU_EN,
   ('導線正東 %s cm' % sf(r * 100, 2), '%s cm due east of the wire' % sf(r * 100, 2)),
   [('導線正西 %s cm' % sf(r * 100, 2), '%s cm due west of the wire' % sf(r * 100, 2)),
    ('導線正北 %s cm' % sf(r * 100, 2), '%s cm due north of the wire' % sf(r * 100, 2)),
    ('導線正東 %s cm' % sf(r * 50, 2), '%s cm due east of the wire' % sf(r * 50, 2))],
   r'$r=\dfrac{\mu_0I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(12)}{2\pi(3.0\times10^{-5})}=%s$ m。由上俯視，向下的電流（入紙）產生順時針方向的磁場，在導線正東的磁場指向南，與地磁場抵消。正西的磁場指向北，會加強；正北的磁場是東西方向，不能抵消；%s cm 是把 $\mu_0/2\pi$ 誤作 $\mu_0/4\pi$。' % (sf(r, 2), sf(r * 50, 2)),
   r'$r=\dfrac{\mu_0I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(12)}{2\pi(3.0\times10^{-5})}=%s$ m. Seen from above, the downward current (into the page) produces a clockwise field; due east of the wire this field points south and cancels the Earth’s field. Due west it points north and adds; due north it is east–west and cannot cancel; %s cm wrongly uses $\mu_0/4\pi$ for $\mu_0/2\pi$.' % (sf(r, 2), sf(r * 50, 2)))

# c11 中：同向不等電流中點的磁場
I1, I2, dd = 2.5, 6.0, 0.14
Bm = K * (I2 - I1) / (dd / 2)
mc(2,
   r'兩條平行長直導線相距 14 cm，分別載有 2.5 A 和 6.0 A 同方向的電流。兩導線之間的中點的合磁場的大小是多少？' + MU_ZH,
   r'Two long straight parallel wires 14 cm apart carry currents of 2.5 A and 6.0 A in the same direction. What is the magnitude of the resultant magnetic field at the mid-point between the wires? ' + MU_EN,
   BT(Bm, 2), [BT(K * (I1 + I2) / (dd / 2), 2), BT(K * (I2 - I1) / dd, 2), BT(MU0 * (I2 - I1) / (math.pi * dd / 2), 2)],
   r'同向電流在中點的磁場方向相反：$B=\dfrac{\mu_0(6.0-2.5)}{2\pi(0.07)}=%s$ T。$%s$ T 是把兩者相加；$%s$ T 是把 $r$ 用作 0.14 m；$%s$ T 是把 $2\pi r$ 寫成 $\pi r$。' % (sci(Bm, 2), sci(K * (I1 + I2) / (dd / 2), 2), sci(K * (I2 - I1) / dd, 2), sci(MU0 * (I2 - I1) / (math.pi * dd / 2), 2)),
   r'Currents in the same direction give opposite fields at the mid-point: $B=\dfrac{\mu_0(6.0-2.5)}{2\pi(0.07)}=%s$ T. $%s$ T adds the two fields; $%s$ T uses $r=0.14$ m; $%s$ T uses $\pi r$ instead of $2\pi r$.' % (sci(Bm, 2), sci(K * (I1 + I2) / (dd / 2), 2), sci(K * (I2 - I1) / dd, 2), sci(MU0 * (I2 - I1) / (math.pi * dd / 2), 2)),
   sort=True)

# c12 中：由中點磁場逆向求電流
Bm, dd = 5.0e-3, 0.008
I = Bm / (2 * K / (dd / 2))
mc(2,
   r'一條直流電源的雙芯電纜由兩條平行導線組成，兩導線相距 8.0 mm，載有大小相等、方向相反的電流。兩導線之間的中點的磁場為 5.0 mT。每條導線中的電流是多少？' + MU_ZH,
   r'A twin-core d.c. power cable consists of two parallel wires 8.0 mm apart, carrying equal currents in opposite directions. The magnetic field at the mid-point between the wires is 5.0 mT. What is the current in each wire? ' + MU_EN,
   '%s A' % sf(I, 2), ['%s A' % sf(2 * I, 2), '%s A' % sf(I / 2, 2), '%s A' % sf(4 * I, 2)],
   r'在中點兩磁場同向：$5.0\times10^{-3}=2\times\dfrac{\mu_0I}{2\pi(0.004)}$，$I=%s$ A。%s A 是只計一條導線；%s A 是把 $r$ 取作 2.0 mm；%s A 是只計一條導線並把 $r$ 取作 8.0 mm。' % (sf(I, 2), sf(2 * I, 2), sf(I / 2, 2), sf(4 * I, 2)),
   r'At the mid-point the two fields are in the same direction: $5.0\times10^{-3}=2\times\dfrac{\mu_0I}{2\pi(0.004)}$, $I=%s$ A. %s A counts one wire only; %s A takes $r$ as 2.0 mm; %s A counts one wire and takes $r$ as 8.0 mm.' % (sf(I, 2), sf(2 * I, 2), sf(I / 2, 2), sf(4 * I, 2)),
   sort=True)
assert abs(2 * K * I / 0.004 - 5.0e-3) < 1e-12

# c13 中：多步比例——反轉一條導線的電流
mc(2,
   r'兩條平行長直導線分別載有 $I$ 和 $3I$ 同方向的電流。兩導線之間的中點的合磁場大小為 $B_0$。若把載有 $3I$ 的導線的電流反向（大小不變），中點的合磁場大小變為',
   r'Two long straight parallel wires carry currents $I$ and $3I$ in the same direction. The magnitude of the resultant field at the mid-point between them is $B_0$. If the current $3I$ is reversed (magnitude unchanged), the magnitude of the resultant field at the mid-point becomes',
   r'$2B_0$', [r'$B_0$', r'$\dfrac{B_0}{2}$', r'$4B_0$'],
   r'設一條載 $I$ 的導線在中點產生 $b$。同向時兩磁場相反：$B_0=3b-b=2b$。反向後兩磁場同向：$3b+b=4b=2B_0$。選 $B_0$ 是以為只是方向改變；$\dfrac{B_0}{2}$ 是把比例倒轉；$4B_0$ 是把 $4b$ 誤當作 $4B_0$。',
   r'Let the wire carrying $I$ give $b$ at the mid-point. Same direction: the fields are opposite, $B_0=3b-b=2b$. After reversing: the fields add, $3b+b=4b=2B_0$. $B_0$ assumes only the direction changes; $\dfrac{B_0}{2}$ inverts the ratio; $4B_0$ mistakes $4b$ for $4B_0$.')

# c14 難：由零點逆向求另一電流
IX, XY, YR = 4.5, 4.0, 2.0
IY = IX * YR / (XY + YR)
mc(3,
   r'P、Q 和 R 是同一直線上的三點。導線 X 放在 P，導線 Y 放在 Q，兩者是平行長直導線，並垂直於這條直線。PQ = 4.0 cm，R 在 Q 的外側（遠離 P 的一邊），QR = 2.0 cm。X 載有 4.5 A 的電流。若 R 點的合磁場為零，Y 中的電流是',
   r'P, Q and R are three points on a straight line. Wire X is placed at P and wire Y at Q; they are long straight parallel wires perpendicular to the line. PQ = 4.0 cm and R is outside Q (on the side away from P), with QR = 2.0 cm. X carries a current of 4.5 A. If the resultant magnetic field at R is zero, the current in Y is',
   ('%s A，與 X 的電流方向相反' % sf(IY, 2), '%s A, opposite to the current in X' % sf(IY, 2)),
   [('%s A，與 X 的電流方向相同' % sf(IY, 2), '%s A, in the same direction as the current in X' % sf(IY, 2)),
    ('%s A，與 X 的電流方向相反' % sf(IX * YR / XY, 2), '%s A, opposite to the current in X' % sf(IX * YR / XY, 2)),
    ('%s A，與 X 的電流方向相反' % sf(IX * (XY + YR) / YR, 2), '%s A, opposite to the current in X' % sf(IX * (XY + YR) / YR, 2))],
   r'R 在兩導線外側，兩磁場要方向相反才可抵消，所以電流方向相反。$\dfrac{4.5}{0.06}=\dfrac{I_Y}{0.02}$，$I_Y=%s$ A。%s A 是用了 PQ 而非 PR；%s A 是把比例倒轉。電流同向時，外側的兩磁場同向，不可能為零。' % (sf(IY, 2), sf(IX * YR / XY, 2), sf(IX * (XY + YR) / YR, 2)),
   r'R is outside both wires, so the fields there must be opposite to cancel: the currents are opposite. $\dfrac{4.5}{0.06}=\dfrac{I_Y}{0.02}$, $I_Y=%s$ A. %s A uses PQ instead of PR; %s A inverts the ratio. With currents in the same direction, the fields outside are in the same direction and cannot cancel.' % (sf(IY, 2), sf(IX * YR / XY, 2), sf(IX * (XY + YR) / YR, 2)))

# c15 難：指南針偏轉 30°，求電流
BE, h, th = 3.6e-5, 0.025, 25
I = BE * math.tan(math.radians(th)) * h / K
mc(3,
   r'一條長直導線沿南北方向水平放在一個指南針正上方 2.5 cm 處。該處地球磁場的水平分量為 $3.6\times10^{-5}$ T。導線通電後，指南針由北偏轉了 $25^\circ$。導線中的電流是多少？（忽略地球磁場的豎直分量）' + MU_ZH,
   r'A long straight wire lies horizontally in the north–south direction 2.5 cm directly above a compass. The horizontal component of the Earth’s magnetic field there is $3.6\times10^{-5}$ T. When a current flows in the wire, the compass turns $25^\circ$ away from north. What is the current in the wire? (Ignore the vertical component of the Earth’s field.) ' + MU_EN,
   '%s A' % sf(I, 2), ['%s A' % sf(BE * math.tan(math.radians(65)) * h / K, 2), '%s A' % sf(BE * math.sin(math.radians(th)) * h / K, 2), '%s A' % sf(BE * h / K, 2)],
   r'導線的磁場（東西方向）與地磁場（向北）垂直：$\tan25^\circ=\dfrac{B_w}{B_E}$，$B_w=%s$ T，$I=\dfrac{2\pi rB_w}{\mu_0}=%s$ A。%s A 是用了 $\tan65^\circ$；%s A 是用了 $\sin25^\circ$；%s A 是把 $B_w$ 當作等於 $B_E$。' % (sci(BE * math.tan(math.radians(th)), 3), sf(I, 2), sf(BE * math.tan(math.radians(65)) * h / K, 2), sf(BE * math.sin(math.radians(th)) * h / K, 2), sf(BE * h / K, 2)),
   r'The field of the wire (east–west) is perpendicular to the Earth’s field (north): $\tan25^\circ=\dfrac{B_w}{B_E}$, $B_w=%s$ T, $I=\dfrac{2\pi rB_w}{\mu_0}=%s$ A. %s A uses $\tan65^\circ$; %s A uses $\sin25^\circ$; %s A takes $B_w=B_E$.' % (sci(BE * math.tan(math.radians(th)), 3), sf(I, 2), sf(BE * math.tan(math.radians(65)) * h / K, 2), sf(BE * math.sin(math.radians(th)) * h / K, 2), sf(BE * h / K, 2)),
   sort=True)

# c16 難：直角位置的合磁場
Xw, Yw, Pp = (0, 0, 3.0), (0.08, 0, 3.0), (0, 0.06)
bx, by = Bvec(Xw, Pp), Bvec(Yw, Pp)
Br = mag(vadd(bx, by))
mc(3,
   r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 8.0 cm，各載有 3.0 A 出紙的電流。P 點在 X 的正上方 6.0 cm（如圖）。P 點的合磁場的大小是多少？' + MU_ZH,
   r'Two long straight parallel wires X and Y are perpendicular to the paper and 8.0 cm apart. Each carries a current of 3.0 A out of the paper. Point P is 6.0 cm directly above X (see the figure). What is the magnitude of the resultant magnetic field at P? ' + MU_EN,
   BT(Br, 2), [BT(mag(bx) + mag(by), 2), BT(mag(bx) - mag(by), 2), BT(math.hypot(mag(bx), mag(by)), 2)],
   r'$B_X=\dfrac{\mu_0(3.0)}{2\pi(0.06)}=%s$ T，向左；YP = 10 cm，$B_Y=%s$ T，與 YP 垂直，分量為向左 $%s$ T、向下 $%s$ T。合磁場 $=\sqrt{(%s)^2+(%s)^2}=%s$ T。$%s$ T 是直接相加；$%s$ T 是直接相減；$%s$ T 是誤以為兩磁場互相垂直。' % (
       sci(mag(bx), 2), sci(mag(by), 2), sci(abs(by[0]), 2), sci(abs(by[1]), 2), sci(abs(bx[0] + by[0]), 3), sci(abs(by[1]), 2), sci(Br, 2), sci(mag(bx) + mag(by), 2), sci(mag(bx) - mag(by), 2), sci(math.hypot(mag(bx), mag(by)), 2)),
   r'$B_X=\dfrac{\mu_0(3.0)}{2\pi(0.06)}=%s$ T, to the left; YP = 10 cm, $B_Y=%s$ T, perpendicular to YP, with components $%s$ T to the left and $%s$ T downwards. Resultant $=\sqrt{(%s)^2+(%s)^2}=%s$ T. $%s$ T adds the magnitudes; $%s$ T subtracts them; $%s$ T wrongly treats the two fields as perpendicular.' % (
       sci(mag(bx), 2), sci(mag(by), 2), sci(abs(by[0]), 2), sci(abs(by[1]), 2), sci(abs(bx[0] + by[0]), 3), sci(abs(by[1]), 2), sci(Br, 2), sci(mag(bx) + mag(by), 2), sci(mag(bx) - mag(by), 2), sci(math.hypot(mag(bx), mag(by)), 2)),
   sort=True,
   fig=wires('zh', [(0, 0, 'o', 'X', 'below'), (3.2, 0, 'o', 'Y', 'below')], pts=[(0, 2.4, 'P', 'above')],
             dims=[('h', 0, 3.2, -1.1, '8.0 cm'), ('v', -0.8, 0, 2.4, '6.0 cm', 'left')],
             extra=r'\draw[gray,dashed] (0,0) -- (0,2.4) -- (3.2,0) -- cycle;'))
assert bx[0] < 0 and by[0] < 0 and by[1] < 0

# c17 難：2I 與 I 反向判斷題
c, w = sts('13', '1', '12', '23')
mc(3,
   r'兩條平行長直導線 X 和 Y 相距 $d$。X 載有 $2I$ 出紙的電流，Y 載有 $I$ 入紙的電流。考慮通過兩導線並垂直於導線的直線。以下哪些陳述是正確的？\\(1) 合磁場為零的一點在 Y 的外側（遠離 X 的一邊）。\\(2) 該點與 Y 的距離為 $2d$。\\(3) 兩導線之間的中點的合磁場是只由 Y 所產生的磁場的 3 倍。',
   r'Two long straight parallel wires X and Y are a distance $d$ apart. X carries a current $2I$ out of the paper and Y carries $I$ into the paper. Consider the line through and perpendicular to both wires. Which of the following statements is/are correct?\\(1) The point of zero resultant field is outside Y (on the side away from X).\\(2) That point is a distance $2d$ from Y.\\(3) The resultant field at the mid-point between the wires is 3 times the field due to Y alone.',
   c, w,
   r'(1) 正確：電流反向，零點在外側並靠近電流較小的 Y。(2) 錯誤：$\dfrac{2I}{x+d}=\dfrac{I}{x}$，$x=d$。(3) 正確：在中點兩磁場同向，X 的是 Y 的兩倍，合磁場為 Y 的 3 倍。',
   r'(1) Correct: the currents are opposite, so the zero point is outside, nearer the smaller current Y. (2) Incorrect: $\dfrac{2I}{x+d}=\dfrac{I}{x}$ gives $x=d$. (3) Correct: at the mid-point the fields are in the same direction and that of X is twice that of Y, so the resultant is 3 times that of Y.')

# =====================================================================
# 兩導線的合磁場 SQ（10）
# =====================================================================

# cs1 易
I, dd = 3.0, 0.10
BPM = K * I / 0.05
BN = K * I * (1 / 0.05 + 1 / 0.15)
v = vadd(Bvec((0, 0, I), (0.15, 0)), Bvec((0.10, 0, I), (0.15, 0)))
assert v[1] > 0
sq(1,
   r'兩條平行長直導線 P 和 Q 垂直於紙面，相距 10 cm，各載有 3.0 A 出紙的電流。M 為 PQ 的中點，N 在 PQ 連線上、Q 的右方 5.0 cm（如圖）。' + MU_ZH,
   r'Two long straight parallel wires P and Q are perpendicular to the paper and 10 cm apart. Each carries a current of 3.0 A out of the paper. M is the mid-point of PQ and N lies on line PQ, 5.0 cm to the right of Q (see the figure). ' + MU_EN,
   [P(2, 3, r'求只由 P 的電流在 M 點所產生的磁場的大小。', r'Find the magnitude of the magnetic field at M due to the current in P alone.',
      r'$B=\dfrac{\mu_0I}{2\pi r}=\dfrac{(4\pi\times10^{-7})(3.0)}{2\pi(0.05)}$ \quad 1M\\$=%s$ T \quad 1A' % sci(BPM, 3),
      r'$B=\dfrac{\mu_0I}{2\pi r}=\dfrac{(4\pi\times10^{-7})(3.0)}{2\pi(0.05)}$ \quad 1M\\$=%s$ T \quad 1A' % sci(BPM, 3), '1M+1A'),
    P(1, 2, r'M 點的合磁場是多少？解釋你的答案。', r'What is the resultant magnetic field at M? Explain your answer.',
      r'零：兩電流在 M 點產生的磁場大小相等、方向相反，互相抵消。 \quad 1',
      r'Zero: the fields due to the two currents at M are equal in magnitude and opposite in direction, so they cancel. \quad 1', '1'),
    P(2, 3, r'求 N 點的合磁場的大小，並說明其方向。', r'Find the magnitude of the resultant field at N and state its direction.',
      r'$B=\dfrac{\mu_0(3.0)}{2\pi}\left(\dfrac{1}{0.05}+\dfrac{1}{0.15}\right)=%s$ T \quad 1A\\兩磁場同向，向上（指向紙的頂部） \quad 1A' % sci(BN, 3),
      r'$B=\dfrac{\mu_0(3.0)}{2\pi}\left(\dfrac{1}{0.05}+\dfrac{1}{0.15}\right)=%s$ T \quad 1A\\Both fields point the same way: upwards (towards the top of the page) \quad 1A' % sci(BN, 3), '2A')],
   fig=wires('zh', [(0, 0, 'o', 'P', 'above'), (3.0, 0, 'o', 'Q', 'above')], pts=[(1.5, 0, 'M', 'above'), (4.5, 0, 'N', 'above')],
             dims=[('h', 0, 3.0, -0.8, '10 cm'), ('h', 3.0, 4.5, -0.8, '5.0 cm')], axis=(-0.6, 5.1, 0)))

# cs2 中：豎直導線、地磁場、兩個指南針
I, r, BE = 6.0, 0.02, 3.0e-5
Bw = K * I / r
ve, vw = Bvec((0, 0, I), (r, 0)), Bvec((0, 0, I), (-r, 0))
assert ve[1] > 0 and vw[1] < 0


def cs2fig(L):
    b = PIC + r'\draw[line width=0.9pt] (-3.2,-1.6) rectangle (3.2,1.6);'
    b += wsym(0, 0, 'o') + r'\node[above,inner sep=3pt] at (0,0.2) {%s};' % ('導線' if L == 'zh' else 'wire')
    b += compass(-1.8, 0, 90) + compass(1.8, 0, 90)
    b += r'\node[below,inner sep=2pt] at (-1.8,-0.34) {W}; \node[below,inner sep=2pt] at (1.8,-0.34) {E};'
    b += dimh(0, 1.8, -1.15, '2.0 cm')
    b += north(2.7, 0.3, L)
    b += r'\node[below right,inner sep=3pt,font=\footnotesize] at (-3.2,1.6) {%s};' % ('俯視圖' if L == 'zh' else 'top view')
    return b + END


sq(2,
   r'一條豎直長直導線垂直穿過一塊水平木板，載有 6.0 A 向上的電流。兩個小指南針 E 和 W 放在木板上，分別在導線正東及正西 2.0 cm 處。圖為俯視圖（$\odot$ 表示電流向上），圖中指南針所示為導線未通電時的情況。該處地球磁場的水平分量為 $3.0\times10^{-5}$ T，指向北。' + MU_ZH,
   r'A vertical long straight wire passes through a horizontal board and carries a current of 6.0 A upwards. Two small compasses E and W are placed on the board, 2.0 cm due east and due west of the wire respectively. The figure shows the top view ($\odot$ means the current is upwards); the compasses are shown as they are before the current is switched on. The horizontal component of the Earth’s magnetic field there is $3.0\times10^{-5}$ T, pointing north. ' + MU_EN,
   [P(2, 3, r'求電流在 2.0 cm 處所產生的磁場的大小。', r'Find the magnitude of the magnetic field due to the current at a distance of 2.0 cm.',
      r'$B=\dfrac{(4\pi\times10^{-7})(6.0)}{2\pi(0.02)}$ \quad 1M\\$=%s$ T \quad 1A' % sci(Bw, 2),
      r'$B=\dfrac{(4\pi\times10^{-7})(6.0)}{2\pi(0.02)}$ \quad 1M\\$=%s$ T \quad 1A' % sci(Bw, 2), '1M+1A'),
    P(2, 3, r'通電後，求 E 處合磁場的大小及方向。', r'With the current on, find the magnitude and direction of the resultant field at E.',
      r'由上俯視，向上電流的磁場為逆時針方向，在 E 處指向北 \quad 1\\合磁場 $=%s+%s=%s$ T，指向北 \quad 1A' % (sci(Bw, 2), sci(BE, 2), sci(Bw + BE, 2)),
      r'Seen from above, the field of an upward current is anticlockwise, pointing north at E \quad 1\\Resultant $=%s+%s=%s$ T, north \quad 1A' % (sci(Bw, 2), sci(BE, 2), sci(Bw + BE, 2)), '1+1A'),
    P(2, 3, r'通電後，W 的 N 極指向哪方？解釋你的答案。', r'With the current on, in which direction does the N-pole of W point? Explain your answer.',
      r'在 W 處電流的磁場指向南，大小 $%s$ T 大於地磁場 $%s$ T \quad 1\\合磁場 $%s$ T 指向南，所以 N 極指向南 \quad 1' % (sci(Bw, 2), sci(BE, 2), sci(Bw - BE, 2)),
      r'At W the field of the current points south, and its magnitude $%s$ T is larger than the Earth’s field $%s$ T \quad 1\\The resultant $%s$ T points south, so the N-pole points south \quad 1' % (sci(Bw, 2), sci(BE, 2), sci(Bw - BE, 2)), '2')],
   **figs(cs2fig))

# cs3 易：外側一點，兩反向電流
I = 1.5
bX, bY = K * I / 0.02, K * I / 0.08
v = vadd(Bvec((0, 0, -I), (-0.02, 0)), Bvec((0.06, 0, I), (-0.02, 0)))
assert v[1] > 0 and abs(mag(v) - (bX - bY)) < 1e-15
sq(1,
   r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 6.0 cm，各載有 1.5 A 的電流，X 的電流入紙、Y 的電流出紙。P 點在 XY 連線上、X 的左方 2.0 cm（如圖）。' + MU_ZH,
   r'Two long straight parallel wires X and Y are perpendicular to the paper and 6.0 cm apart. Each carries a current of 1.5 A; the current in X is into the paper and that in Y is out of the paper. Point P lies on line XY, 2.0 cm to the left of X (see the figure). ' + MU_EN,
   [P(1, 2, r'求只由 X 在 P 點所產生的磁場的大小。', r'Find the magnitude of the field at P due to X alone.',
      r'$B_X=\dfrac{\mu_0(1.5)}{2\pi(0.02)}=%s$ T \quad 1A' % sci(bX, 3),
      r'$B_X=\dfrac{\mu_0(1.5)}{2\pi(0.02)}=%s$ T \quad 1A' % sci(bX, 3), '1A'),
    P(1, 2, r'求只由 Y 在 P 點所產生的磁場的大小。', r'Find the magnitude of the field at P due to Y alone.',
      r'$B_Y=\dfrac{\mu_0(1.5)}{2\pi(0.08)}=%s$ T \quad 1A' % sci(bY, 3),
      r'$B_Y=\dfrac{\mu_0(1.5)}{2\pi(0.08)}=%s$ T \quad 1A' % sci(bY, 3), '1A'),
    P(2, 3, r'求 P 點的合磁場的大小及方向。', r'Find the magnitude and direction of the resultant field at P.',
      r'在 P 點，$B_X$ 向上，$B_Y$ 向下 \quad 1M\\合磁場 $=%s-%s=%s$ T，向上 \quad 1A' % (sci(bX, 3), sci(bY, 3), sci(bX - bY, 3)),
      r'At P, $B_X$ points upwards and $B_Y$ downwards \quad 1M\\Resultant $=%s-%s=%s$ T, upwards \quad 1A' % (sci(bX, 3), sci(bY, 3), sci(bX - bY, 3)), '1M+1A')],
   fig=wires('zh', [(0, 0, 'x', 'X', 'above'), (3.0, 0, 'o', 'Y', 'above')], pts=[(-1.0, 0, 'P', 'above')],
             dims=[('h', -1.0, 0, -0.8, '2.0 cm'), ('h', 0, 3.0, -0.8, '6.0 cm')], axis=(-1.6, 3.6, 0)))

# cs4 中：設計零點位置
I1, dd, x = 1.5, 15.0, 5.0
I2 = I1 * (dd - x) / x
xn = dd * I1 / (I2 - I1)
sq(2,
   r'兩條平行長直導線 A 和 B 相距 15 cm。A 載有 1.5 A 的電流。一名學生想調節 B 中的電流，使兩導線之間、離 A 5.0 cm 的一點 Z 的合磁場為零（如圖）。',
   r'Two long straight parallel wires A and B are 15 cm apart. A carries a current of 1.5 A. A student wants to adjust the current in B so that the resultant field is zero at point Z, which lies between the wires and 5.0 cm from A (see the figure).',
   [P(1, 2, r'B 的電流應與 A 的電流同向還是反向？解釋你的答案。', r'Should the current in B be in the same direction as or opposite to that in A? Explain your answer.',
      r'同向：兩導線之間的兩磁場要方向相反才能抵消 \quad 1',
      r'Same direction: between the wires the two fields must be opposite in order to cancel \quad 1', '1'),
    P(2, 3, r'求 B 中所需的電流。', r'Find the required current in B.',
      r'$\dfrac{1.5}{5.0}=\dfrac{I_B}{10}$ \quad 1M\\$I_B=%s$ A \quad 1A' % sf(I2, 2),
      r'$\dfrac{1.5}{5.0}=\dfrac{I_B}{10}$ \quad 1M\\$I_B=%s$ A \quad 1A' % sf(I2, 2), '1M+1A'),
    P(3, 4, r'若把 B 的電流反向（大小不變），合磁場為零的一點會在哪裏？列出計算。', r'If the current in B is reversed (magnitude unchanged), where will the point of zero resultant field be? Show your working.',
      r'零點在 A 的外側（遠離 B 的一邊），因 A 的電流較小 \quad 1\\$\dfrac{1.5}{x}=\dfrac{%s}{x+15}$ \quad 1M\\$x=%s$ cm，即在 A 外側離 A %s cm \quad 1A' % (sf(I2, 2), sf(xn, 2), sf(xn, 2)),
      r'The zero point is outside A (on the side away from B), since A carries the smaller current \quad 1\\$\dfrac{1.5}{x}=\dfrac{%s}{x+15}$ \quad 1M\\$x=%s$ cm, i.e. %s cm from A on the outside \quad 1A' % (sf(I2, 2), sf(xn, 2), sf(xn, 2)), '1+1M+1A')],
   fig=wires('zh', [(0, 0, 'o', 'A', 'above'), (4.5, 0, 'o', 'B', 'above')], pts=[(1.5, 0, 'Z', 'above')],
             dims=[('h', 0, 1.5, -0.8, '5.0 cm'), ('h', 0, 4.5, -1.6, '15 cm')], axis=(-0.6, 5.1, 0)))

# cs5 難：直角位置、分量
Xw, Yw, Pp = (0, 0, 5.0), (0.08, 0, 2.0), (0.08, 0.06)
bx, by = Bvec(Xw, Pp), Bvec(Yw, Pp)
res = vadd(bx, by)
ang = math.degrees(math.atan2(res[1], -res[0]))
assert by[0] < 0 and abs(by[1]) < 1e-18 and bx[0] < 0 and bx[1] > 0
sq(3,
   r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 8.0 cm。X 載有 5.0 A、Y 載有 2.0 A 的電流，兩者都是出紙。P 點在 Y 的正上方 6.0 cm（如圖）。' + MU_ZH,
   r'Two long straight parallel wires X and Y are perpendicular to the paper and 8.0 cm apart. X carries 5.0 A and Y carries 2.0 A, both out of the paper. Point P is 6.0 cm directly above Y (see the figure). ' + MU_EN,
   [P(2, 3, r'分別求 X 和 Y 在 P 點所產生的磁場的大小。', r'Find the magnitudes of the fields at P due to X and due to Y.',
      r'XP = 10 cm，$B_X=\dfrac{\mu_0(5.0)}{2\pi(0.10)}=%s$ T \quad 1A\\$B_Y=\dfrac{\mu_0(2.0)}{2\pi(0.06)}=%s$ T \quad 1A' % (sci(mag(bx), 3), sci(mag(by), 3)),
      r'XP = 10 cm, $B_X=\dfrac{\mu_0(5.0)}{2\pi(0.10)}=%s$ T \quad 1A\\$B_Y=\dfrac{\mu_0(2.0)}{2\pi(0.06)}=%s$ T \quad 1A' % (sci(mag(bx), 3), sci(mag(by), 3)), '2A'),
    P(2, 3, r'$B_X$ 與 XP 垂直。求 $B_X$ 的水平分量及豎直分量。', r'$B_X$ is perpendicular to XP. Find the horizontal and vertical components of $B_X$.',
      r'水平分量 $=%s\times\dfrac{6}{10}=%s$ T（向左） \quad 1A\\豎直分量 $=%s\times\dfrac{8}{10}=%s$ T（向上） \quad 1A' % (sci(mag(bx), 3), sci(-bx[0], 3), sci(mag(bx), 3), sci(bx[1], 3)),
      r'Horizontal component $=%s\times\dfrac{6}{10}=%s$ T (to the left) \quad 1A\\Vertical component $=%s\times\dfrac{8}{10}=%s$ T (upwards) \quad 1A' % (sci(mag(bx), 3), sci(-bx[0], 3), sci(mag(bx), 3), sci(bx[1], 3)), '2A'),
    P(2, 3, r'$B_Y$ 在 P 點指向左。求 P 點的合磁場的大小，以及它與水平方向所成的角。', r'$B_Y$ at P points to the left. Find the magnitude of the resultant field at P and the angle it makes with the horizontal.',
      r'水平：$%s+%s=%s$ T；豎直：$%s$ T \quad 1M\\$B=%s$ T，在水平向左之上 $%s^\circ$ \quad 1A' % (sci(-bx[0], 3), sci(-by[0], 3), sci(-res[0], 3), sci(res[1], 3), sci(mag(res), 3), sf(ang, 3)),
      r'Horizontal: $%s+%s=%s$ T; vertical: $%s$ T \quad 1M\\$B=%s$ T, at $%s^\circ$ above the horizontal (pointing left) \quad 1A' % (sci(-bx[0], 3), sci(-by[0], 3), sci(-res[0], 3), sci(res[1], 3), sci(mag(res), 3), sf(ang, 3)), '1M+1A')],
   fig=wires('zh', [(0, 0, 'o', 'X', 'below'), (3.2, 0, 'o', 'Y', 'below')], pts=[(3.2, 2.4, 'P', 'above')],
             dims=[('h', 0, 3.2, -1.1, '8.0 cm'), ('v', 4.0, 0, 2.4, '6.0 cm', 'right')],
             extra=r'\draw[gray,dashed] (0,0) -- (3.2,2.4) -- (3.2,0) -- cycle;'))

# cs6 難：架空電纜（反向電流）在地面的磁場
a, hh, I = 0.30, 5.0, 400.0
R = math.hypot(a, hh)
B1 = K * I / R
v = vadd(Bvec((-a, 0, I), (0, -hh)), Bvec((a, 0, -I), (0, -hh)))
assert abs(v[0]) < 1e-15 and abs(mag(v) - 2 * B1 * a / R) < 1e-15


def cs6fig(L):
    b = PIC
    b += r'\draw[gray,dashed] (-0.6,0) -- (0,-4.0) -- (0.6,0); \draw[gray,dashed] (0,0) -- (0,-4.0);'
    b += wsym(-0.6, 0, 'o') + wsym(0.6, 0, 'x')
    b += r'\node[left,inner sep=3pt] at (-0.8,0) {A}; \node[right,inner sep=3pt] at (0.8,0) {B};'
    b += dimh(-0.6, 0.6, 0.6, '0.60 m', 'above')
    b += r'\draw[line width=1.0pt] (-2.4,-4.0) -- (2.4,-4.0);'
    for i in range(12):
        b += r'\draw[gray] (%.2f,-4.0) -- ++(-0.25,-0.25);' % (-2.1 + i * 0.4)
    b += r'\fill (0,-4.0) circle (1.7pt); \node[above right,inner sep=3pt] at (0,-4.0) {P};'
    b += dimv(2.9, -4.0, 0, '5.0 m', 'right')
    b += r'\node[above right,inner sep=2pt,font=\footnotesize] at (-2.4,-4.0) {%s};' % ('地面' if L == 'zh' else 'ground')
    return b + END


sq(3,
   r'電車的兩條架空電纜 A 和 B 在同一水平上平行懸掛，相距 0.60 m，分別載有 400 A 大小相等、方向相反的穩定電流（A 出紙、B 入紙）。P 是地面上的一點，在兩電纜的中點正下方 5.0 m（如圖，圖不按比例）。' + MU_ZH,
   r'Two overhead cables A and B of a tram system hang parallel at the same level, 0.60 m apart. They carry steady currents of 400 A, equal in magnitude and opposite in direction (A out of the paper, B into the paper). P is a point on the ground 5.0 m directly below the mid-point of the cables (see the figure, not to scale). ' + MU_EN,
   [P(2, 3, r'求只由 A 在 P 點所產生的磁場的大小。', r'Find the magnitude of the field at P due to A alone.',
      r'AP $=\sqrt{0.30^2+5.0^2}=%s$ m \quad 1M\\$B_A=\dfrac{\mu_0(400)}{2\pi(%s)}=%s$ T \quad 1A' % (sf(R, 3), sf(R, 3), sci(B1, 3)),
      r'AP $=\sqrt{0.30^2+5.0^2}=%s$ m \quad 1M\\$B_A=\dfrac{\mu_0(400)}{2\pi(%s)}=%s$ T \quad 1A' % (sf(R, 3), sf(R, 3), sci(B1, 3)), '1M+1A'),
    P(2, 3, r'解釋為何 P 點的合磁場遠小於 $2B_A$。', r'Explain why the resultant field at P is much smaller than $2B_A$.',
      r'兩電流方向相反，A 和 B 在 P 點的磁場方向幾乎相反 \quad 1\\兩電纜的間距遠小於它們與 P 的距離，兩磁場大小相等、夾角接近 $180^\circ$，大部分互相抵消 \quad 1',
      r'The currents are opposite, so the fields of A and B at P are in nearly opposite directions \quad 1\\The separation of the cables is much smaller than their distance from P, so the two equal fields are nearly $180^\circ$ apart and largely cancel \quad 1', '2'),
    P(2, 3, r'求 P 點的合磁場的大小。', r'Find the magnitude of the resultant field at P.',
      r'兩磁場的水平分量抵消，豎直分量相加：$B=2B_A\times\dfrac{0.30}{%s}$ \quad 1M\\$=%s$ T \quad 1A' % (sf(R, 3), sci(mag(v), 3)),
      r'The horizontal components cancel and the vertical components add: $B=2B_A\times\dfrac{0.30}{%s}$ \quad 1M\\$=%s$ T \quad 1A' % (sf(R, 3), sci(mag(v), 3)), '1M+1A')],
   **figs(cs6fig))

# cs7 中：指南針偏轉，預測電流加倍
BE, h, th = 3.8e-5, 0.03, 35
Bw = BE * math.tan(math.radians(th))
I = Bw * h / K
th2 = math.degrees(math.atan(2 * math.tan(math.radians(th))))
sq(2,
   r'一名學生把一條長直導線水平放在一個指南針正上方 3.0 cm 處，以量度導線電流的磁場。該處地球磁場的水平分量為 $3.8\times10^{-5}$ T。（忽略地球磁場的豎直分量）' + MU_ZH,
   r'A student places a long straight wire horizontally 3.0 cm directly above a compass to study the magnetic field of the current in the wire. The horizontal component of the Earth’s magnetic field there is $3.8\times10^{-5}$ T. (Ignore the vertical component of the Earth’s field.) ' + MU_EN,
   [P(1, 2, r'通電前，導線應沿哪個方向放置？解釋你的答案。', r'Before switching on the current, in which direction should the wire be laid? Explain your answer.',
      r'沿南北方向，使電流的磁場（在指南針處為東西方向）與地磁場的水平分量垂直 \quad 1',
      r'Along the north–south direction, so that the field of the current at the compass (east–west) is perpendicular to the horizontal component of the Earth’s field \quad 1', '1'),
    P(3, 4, r'通電後，指南針由北偏轉了 $35^\circ$。求導線中的電流。', r'With the current on, the compass turns $35^\circ$ away from north. Find the current in the wire.',
      r'$\tan35^\circ=\dfrac{B_w}{3.8\times10^{-5}}$ \quad 1M\\$B_w=%s$ T \quad 1A\\$I=\dfrac{2\pi(0.03)B_w}{\mu_0}=%s$ A \quad 1A' % (sci(Bw, 3), sf(I, 3)),
      r'$\tan35^\circ=\dfrac{B_w}{3.8\times10^{-5}}$ \quad 1M\\$B_w=%s$ T \quad 1A\\$I=\dfrac{2\pi(0.03)B_w}{\mu_0}=%s$ A \quad 1A' % (sci(Bw, 3), sf(I, 3)), '1M+2A'),
    P(2, 3, r'該學生預測，若電流加倍，指南針會偏轉 $70^\circ$。這個預測是否正確？列出計算。', r'The student predicts that if the current is doubled, the compass will turn through $70^\circ$. Is the prediction correct? Show your working.',
      r'$B_w$ 加倍：$\tan\theta=2\tan35^\circ$ \quad 1M\\$\theta=%s^\circ$，不是 $70^\circ$，預測不正確 \quad 1A' % sf(th2, 3),
      r'$B_w$ doubles: $\tan\theta=2\tan35^\circ$ \quad 1M\\$\theta=%s^\circ$, not $70^\circ$, so the prediction is incorrect \quad 1A' % sf(th2, 3), '1M+1A')])

# cs8 中：三條導線
I = 2.0
ws = [(0, 0, I), (0.05, 0, -I), (0.10, 0, I)]
Pp = (0.025, 0)
bA, bB, bC = [Bvec(w_, Pp) for w_ in ws]
res = vadd(bA, bB, bC)
res2 = vadd(bA, bB, Bvec((0.10, 0, -I), Pp))
assert bA[1] > 0 and bB[1] > 0 and bC[1] < 0
sq(2,
   r'三條平行長直導線 A、B 和 C 垂直於紙面，排成一直線，相鄰兩導線相距 5.0 cm。每條導線載有 2.0 A 的電流，A 和 C 的電流出紙，B 的電流入紙。P 為 A 和 B 的中點（如圖）。' + MU_ZH,
   r'Three long straight parallel wires A, B and C are perpendicular to the paper and lie in a straight line, with adjacent wires 5.0 cm apart. Each carries a current of 2.0 A; the currents in A and C are out of the paper and that in B is into the paper. P is the mid-point of A and B (see the figure). ' + MU_EN,
   [P(2, 3, r'分別求 A、B 和 C 在 P 點所產生的磁場的大小。', r'Find the magnitudes of the fields at P due to A, B and C.',
      r'$B_A=B_B=\dfrac{\mu_0(2.0)}{2\pi(0.025)}=%s$ T \quad 1A\\$B_C=\dfrac{\mu_0(2.0)}{2\pi(0.075)}=%s$ T \quad 1A' % (sci(mag(bA), 3), sci(mag(bC), 3)),
      r'$B_A=B_B=\dfrac{\mu_0(2.0)}{2\pi(0.025)}=%s$ T \quad 1A\\$B_C=\dfrac{\mu_0(2.0)}{2\pi(0.075)}=%s$ T \quad 1A' % (sci(mag(bA), 3), sci(mag(bC), 3)), '2A'),
    P(2, 3, r'求 P 點的合磁場的大小及方向。', r'Find the magnitude and direction of the resultant field at P.',
      r'$B_A$、$B_B$ 向上，$B_C$ 向下 \quad 1M\\$B=2(%s)-%s=%s$ T，向上 \quad 1A' % (sci(mag(bA), 3), sci(mag(bC), 3), sci(mag(res), 3)),
      r'$B_A$ and $B_B$ point upwards, $B_C$ downwards \quad 1M\\$B=2(%s)-%s=%s$ T, upwards \quad 1A' % (sci(mag(bA), 3), sci(mag(bC), 3), sci(mag(res), 3)), '1M+1A'),
    P(1, 2, r'若把 C 的電流反向，求 P 點的合磁場的大小。', r'If the current in C is reversed, find the magnitude of the resultant field at P.',
      r'$B=2(%s)+%s=%s$ T \quad 1A' % (sci(mag(bA), 3), sci(mag(bC), 3), sci(mag(res2), 3)),
      r'$B=2(%s)+%s=%s$ T \quad 1A' % (sci(mag(bA), 3), sci(mag(bC), 3), sci(mag(res2), 3)), '1A')],
   fig=wires('zh', [(0, 0, 'o', 'A', 'above'), (2.0, 0, 'x', 'B', 'above'), (4.0, 0, 'o', 'C', 'above')], pts=[(1.0, 0, 'P', 'above')],
             dims=[('h', 0, 2.0, -0.8, '5.0 cm'), ('h', 2.0, 4.0, -0.8, '5.0 cm')], axis=(-0.6, 4.6, 0)))

# cs9 易：同向等電流中點為零，再改變一條電流
I1, I2 = 3.0, 6.0
Bm = K * (I2 - I1) / 0.04
v = vadd(Bvec((-0.04, 0, -I1), (0, 0)), Bvec((0.04, 0, -I2), (0, 0)))
assert v[1] > 0
sq(1,
   r'兩條平行長直導線 P 和 Q 垂直於紙面，相距 8.0 cm，各載有 3.0 A 入紙的電流。M 為 PQ 的中點（如圖）。' + MU_ZH,
   r'Two long straight parallel wires P and Q are perpendicular to the paper and 8.0 cm apart. Each carries a current of 3.0 A into the paper. M is the mid-point of PQ (see the figure). ' + MU_EN,
   [P(2, 3, r'解釋為何 M 點的合磁場為零。', r'Explain why the resultant field at M is zero.',
      r'M 與兩導線的距離相等，電流相等，兩磁場大小相等 \quad 1\\在 M 點，P 的磁場向下、Q 的磁場向上，方向相反，互相抵消 \quad 1',
      r'M is equidistant from the two wires carrying equal currents, so the two fields have equal magnitudes \quad 1\\At M the field of P points downwards and that of Q upwards; they are opposite and cancel \quad 1', '2'),
    P(2, 3, r'把 Q 中的電流增至 6.0 A（方向不變）。求 M 點的合磁場的大小。', r'The current in Q is increased to 6.0 A (same direction). Find the magnitude of the resultant field at M.',
      r'$B=\dfrac{\mu_0(6.0-3.0)}{2\pi(0.04)}$ \quad 1M\\$=%s$ T \quad 1A' % sci(Bm, 2),
      r'$B=\dfrac{\mu_0(6.0-3.0)}{2\pi(0.04)}$ \quad 1M\\$=%s$ T \quad 1A' % sci(Bm, 2), '1M+1A'),
    P(1, 2, r'承 (b)，說明 M 點的合磁場的方向。', r'For the situation in (b), state the direction of the resultant field at M.',
      r'向上（Q 的磁場較強） \quad 1', r'Upwards (the field of Q is stronger) \quad 1', '1')],
   fig=wires('zh', [(0, 0, 'x', 'P', 'above'), (3.2, 0, 'x', 'Q', 'above')], pts=[(1.6, 0, 'M', 'above')],
             dims=[('h', 0, 3.2, -0.8, '8.0 cm')], axis=(-0.6, 3.8, 0)))

# cs10 中：兩導線之間各點的磁場
I, dd = 2.5, 0.16
Bm = 2 * K * I / 0.08
B2 = K * I * (1 / 0.04 + 1 / 0.12)


def cs10fig(L):
    b = wires(L, [(0, 0, 'o', 'X', 'above'), (4.8, 0, 'x', 'Y', 'above')], pts=[(1.2, 0, 'S', 'above')],
              dims=[('h', 0, 4.8, -1.5, '16 cm'), ('h', 0, 1.2, -0.7, '4.0 cm')], axis=(-0.6, 5.4, 0))
    return b


sq(2,
   r'兩條平行長直導線 X 和 Y 垂直於紙面，相距 16 cm，各載有 2.5 A 的電流，X 的電流出紙、Y 的電流入紙。考慮 XY 連線上兩導線之間的各點（如圖，S 為其中一點）。' + MU_ZH,
   r'Two long straight parallel wires X and Y are perpendicular to the paper and 16 cm apart. Each carries a current of 2.5 A; the current in X is out of the paper and that in Y is into the paper. Consider points on line XY between the wires (see the figure; S is one of these points). ' + MU_EN,
   [P(2, 3, r'求兩導線之間的中點的合磁場的大小。', r'Find the magnitude of the resultant field at the mid-point between the wires.',
      r'兩磁場同向：$B=2\times\dfrac{\mu_0(2.5)}{2\pi(0.08)}$ \quad 1M\\$=%s$ T \quad 1A' % sci(Bm, 3),
      r'The two fields are in the same direction: $B=2\times\dfrac{\mu_0(2.5)}{2\pi(0.08)}$ \quad 1M\\$=%s$ T \quad 1A' % sci(Bm, 3), '1M+1A'),
    P(2, 3, r'求 S 點（離 X 4.0 cm）的合磁場的大小。', r'Find the magnitude of the resultant field at S (4.0 cm from X).',
      r'$B=\dfrac{\mu_0(2.5)}{2\pi}\left(\dfrac{1}{0.04}+\dfrac{1}{0.12}\right)$ \quad 1M\\$=%s$ T \quad 1A' % sci(B2, 3),
      r'$B=\dfrac{\mu_0(2.5)}{2\pi}\left(\dfrac{1}{0.04}+\dfrac{1}{0.12}\right)$ \quad 1M\\$=%s$ T \quad 1A' % sci(B2, 3), '1M+1A'),
    P(1, 2, r'解釋為何兩導線之間沒有一點的合磁場為零。', r'Explain why there is no point between the wires where the resultant field is zero.',
      r'電流方向相反，在兩導線之間兩磁場方向相同，互相加強，不會抵消 \quad 1',
      r'The currents are opposite, so between the wires the two fields are in the same direction and reinforce each other; they never cancel \quad 1', '1')],
   **figs(cs10fig))

# =====================================================================
# 兩導線的合磁場 S（7）
# =====================================================================
B = 2 * K * 5.0 / 0.10
s(1, 2, 3,
  r'兩條平行長直導線相距 20 cm，各載有 5.0 A 的電流，方向相反。求兩導線之間的中點的合磁場的大小。' + MU_ZH,
  r'Two long straight parallel wires 20 cm apart each carry a current of 5.0 A in opposite directions. Find the magnitude of the resultant field at the mid-point between the wires. ' + MU_EN,
  r'兩磁場同向：$B=2\times\dfrac{\mu_0(5.0)}{2\pi(0.10)}$ \quad 1M\\$=%s$ T \quad 1A' % sci(B, 2),
  r'The fields are in the same direction: $B=2\times\dfrac{\mu_0(5.0)}{2\pi(0.10)}$ \quad 1M\\$=%s$ T \quad 1A' % sci(B, 2))

r = K * 6.5 / 3.9e-5
s(1, 2, 3,
  r'一條豎直長直導線載有 6.5 A 的電流。該處地球磁場的水平分量為 $3.9\times10^{-5}$ T。求導線周圍合磁場（水平方向）為零的一點與導線的距離。' + MU_ZH,
  r'A vertical long straight wire carries a current of 6.5 A. The horizontal component of the Earth’s magnetic field there is $3.9\times10^{-5}$ T. Find the distance from the wire of the point near the wire where the resultant (horizontal) field is zero. ' + MU_EN,
  r'$3.9\times10^{-5}=\dfrac{\mu_0(6.5)}{2\pi r}$ \quad 1M\\$r=%s$ m $=%s$ cm \quad 1A' % (sf(r, 2), sf(r * 100, 2)),
  r'$3.9\times10^{-5}=\dfrac{\mu_0(6.5)}{2\pi r}$ \quad 1M\\$r=%s$ m $=%s$ cm \quad 1A' % (sf(r, 2), sf(r * 100, 2)))

B = K * 2.5 * (1 / 0.04 + 1 / 0.16)
s(2, 2, 3,
  r'兩條平行長直導線相距 12 cm，各載有 2.5 A 同方向的電流。P 點在兩導線的連線上、其中一條導線的外側 4.0 cm。求 P 點的合磁場的大小。' + MU_ZH,
  r'Two long straight parallel wires 12 cm apart each carry a current of 2.5 A in the same direction. Point P is on the line joining the wires, 4.0 cm outside one of the wires. Find the magnitude of the resultant field at P. ' + MU_EN,
  r'在外側，兩磁場同向 \quad 1M\\$B=\dfrac{\mu_0(2.5)}{2\pi}\left(\dfrac{1}{0.04}+\dfrac{1}{0.16}\right)=%s$ T \quad 1A' % sci(B, 3),
  r'Outside the pair, the two fields are in the same direction \quad 1M\\$B=\dfrac{\mu_0(2.5)}{2\pi}\left(\dfrac{1}{0.04}+\dfrac{1}{0.16}\right)=%s$ T \quad 1A' % sci(B, 3))

x = 10 * 1.0 / (3.0 - 1.0)
s(2, 3, 4,
  r'兩條平行長直導線 P 和 Q 相距 10 cm，分別載有 1.0 A 和 3.0 A 的電流，方向相反。在通過兩導線的直線上，求合磁場為零的位置。',
  r'Two long straight parallel wires P and Q are 10 cm apart and carry currents of 1.0 A and 3.0 A respectively, in opposite directions. On the line through both wires, find the position where the resultant field is zero.',
  r'零點在 P 的外側（電流較小的一邊） \quad 1\\$\dfrac{1.0}{x}=\dfrac{3.0}{x+10}$ \quad 1M\\$x=%s$ cm，即在 P 外側離 P %s cm \quad 1A' % (sf(x, 2), sf(x, 2)),
  r'The zero point is outside P (the side of the smaller current) \quad 1\\$\dfrac{1.0}{x}=\dfrac{3.0}{x+10}$ \quad 1M\\$x=%s$ cm, i.e. %s cm from P on the outside \quad 1A' % (sf(x, 2), sf(x, 2)))

I2 = 5.0 + 2.5e-5 * 0.04 / K
s(2, 2, 3,
  r'兩條平行長直導線相距 8.0 cm，載有同方向的電流。其中一條的電流為 5.0 A，另一條的電流較大。兩導線之間的中點的合磁場為 $2.5\times10^{-5}$ T。求較大的電流。' + MU_ZH,
  r'Two long straight parallel wires 8.0 cm apart carry currents in the same direction. One current is 5.0 A and the other is larger. The resultant field at the mid-point between the wires is $2.5\times10^{-5}$ T. Find the larger current. ' + MU_EN,
  r'$2.5\times10^{-5}=\dfrac{\mu_0(I-5.0)}{2\pi(0.04)}$ \quad 1M\\$I=%s$ A \quad 1A' % sf(I2, 2),
  r'$2.5\times10^{-5}=\dfrac{\mu_0(I-5.0)}{2\pi(0.04)}$ \quad 1M\\$I=%s$ A \quad 1A' % sf(I2, 2))

Bw = K * 3.5 / 0.020
th = math.degrees(math.atan(Bw / 3.7e-5))
s(2, 2, 3,
  r'一條沿南北方向的長直導線水平放在一個指南針正上方 2.0 cm 處，載有 3.5 A 的電流。地球磁場的水平分量為 $3.7\times10^{-5}$ T。求指南針偏離北方的角度。（忽略地球磁場的豎直分量）' + MU_ZH,
  r'A long straight wire lying north–south is placed horizontally 2.0 cm directly above a compass and carries a current of 3.5 A. The horizontal component of the Earth’s field is $3.7\times10^{-5}$ T. Find the angle through which the compass turns away from north. (Ignore the vertical component of the Earth’s field.) ' + MU_EN,
  r'$B_w=\dfrac{\mu_0(3.5)}{2\pi(0.020)}=%s$ T \quad 1M\\$\tan\theta=\dfrac{%s}{3.7\times10^{-5}}$，$\theta=%s^\circ$ \quad 1A' % (sci(Bw, 2), sci(Bw, 2), sf(th, 2)),
  r'$B_w=\dfrac{\mu_0(3.5)}{2\pi(0.020)}=%s$ T \quad 1M\\$\tan\theta=\dfrac{%s}{3.7\times10^{-5}}$, $\theta=%s^\circ$ \quad 1A' % (sci(Bw, 2), sci(Bw, 2), sf(th, 2)))

b1, b2 = K * 3.0 / 0.06, K * 4.0 / 0.08
s(3, 3, 4,
  r'兩條平行長直導線 X 和 Y 相距 10 cm，分別載有 3.0 A 和 4.0 A 的電流。P 點離 X 6.0 cm、離 Y 8.0 cm。求 P 點的合磁場的大小。' + MU_ZH,
  r'Two long straight parallel wires X and Y are 10 cm apart and carry currents of 3.0 A and 4.0 A respectively. Point P is 6.0 cm from X and 8.0 cm from Y. Find the magnitude of the resultant field at P. ' + MU_EN,
  r'$B_X=\dfrac{\mu_0(3.0)}{2\pi(0.06)}=%s$ T，$B_Y=\dfrac{\mu_0(4.0)}{2\pi(0.08)}=%s$ T \quad 1M\\$6^2+8^2=10^2$，XP 與 YP 垂直，所以兩磁場互相垂直 \quad 1M\\$B=\sqrt{B_X^2+B_Y^2}=%s$ T \quad 1A' % (sci(b1, 2), sci(b2, 2), sci(math.hypot(b1, b2), 3)),
  r'$B_X=\dfrac{\mu_0(3.0)}{2\pi(0.06)}=%s$ T, $B_Y=\dfrac{\mu_0(4.0)}{2\pi(0.08)}=%s$ T \quad 1M\\$6^2+8^2=10^2$, so XP is perpendicular to YP and the two fields are perpendicular \quad 1M\\$B=\sqrt{B_X^2+B_Y^2}=%s$ T \quad 1A' % (sci(b1, 2), sci(b2, 2), sci(math.hypot(b1, b2), 3)))

# =====================================================================
# 線圈與螺線管 MC（17）
# =====================================================================
T = 'coil'

# k1 易
N, l, I = 450, 0.30, 1.2
B = MU0 * N * I / l
mc(1,
   r'一個長螺線管長 0.30 m，共 450 匝，載有 1.2 A 的電流。螺線管內中央部分的磁場是多少？' + MU_ZH,
   r'A long solenoid of length 0.30 m has 450 turns and carries a current of 1.2 A. What is the magnetic field in the central region inside the solenoid? ' + MU_EN,
   BT(B, 2), [BT(MU0 * N * I, 2), BT(MU0 * N * I * l, 2), BT(MU0 * N * I / 30, 2)],
   r'$B=\dfrac{\mu_0NI}{l}=\dfrac{(4\pi\times10^{-7})(450)(1.2)}{0.30}=%s$ T。$%s$ T 是沒有除以 $l$；$%s$ T 是乘以 $l$；$%s$ T 是把 $l$ 寫成 30（cm 沒有換成 m）。' % (sci(B, 2), sci(MU0 * N * I, 2), sci(MU0 * N * I * l, 2), sci(MU0 * N * I / 30, 2)),
   r'$B=\dfrac{\mu_0NI}{l}=\dfrac{(4\pi\times10^{-7})(450)(1.2)}{0.30}=%s$ T. $%s$ T does not divide by $l$; $%s$ T multiplies by $l$; $%s$ T uses $l=30$ (cm not converted to m).' % (sci(B, 2), sci(MU0 * N * I, 2), sci(MU0 * N * I * l, 2), sci(MU0 * N * I / 30, 2)),
   sort=True)

# k2 易：圓形線圈中心的磁場方向
mc(1,
   r'一個圓形線圈放在紙面上，載有順時針方向的電流（如圖）。線圈中心 O 點的磁場方向是',
   r'A circular coil lies on the paper and carries a clockwise current (see the figure). The direction of the magnetic field at the centre O of the coil is',
   ('入紙', 'into the paper'), [('出紙', 'out of the paper'), ('向上', 'upwards'), ('向右', 'to the right')],
   r'用右手握拳定則：拇指沿線圈任何一段的電流方向，四指在線圈內側都指向紙內。或：由正面看，電流順時針的一面是 S 極，磁場由這一面進入，即入紙。選「出紙」是方向弄反；線圈中心的磁場與線圈平面垂直，不會向上或向右。',
   r'By the right-hand grip rule, with the thumb along the current in any part of the coil, the fingers point into the paper inside the coil. Alternatively, the face with a clockwise current is an S-pole, so the field enters this face: into the paper. ‘Out of the paper’ reverses the direction; the field at the centre is perpendicular to the plane of the coil, so it cannot be upwards or to the right.',
   **figs(coilface, cw=True))

# k3 易：哪項改變會令磁場減弱
mc(1,
   r'一個長螺線管載有穩定電流。以下哪一項改變會令螺線管內的磁場減弱？',
   r'A long solenoid carries a steady current. Which of the following changes will make the magnetic field inside the solenoid weaker?',
   ('把螺線管拉長至原來長度的兩倍（匝數及電流不變）', 'Stretching the solenoid to twice its length (turns and current unchanged)'),
   [('增大電流', 'Increasing the current'),
    ('在螺線管內插入軟鐵芯', 'Inserting a soft-iron core into the solenoid'),
    ('在同一長度上多繞一些匝數', 'Winding more turns on the same length')],
   r'$B=\mu_0\dfrac{N}{l}I$。拉長螺線管，每單位長度的匝數 $\dfrac{N}{l}$ 減半，$B$ 減半。增大電流或在同一長度多繞匝數都會增大 $B$；軟鐵芯會令磁場大大增強。',
   r'$B=\mu_0\dfrac{N}{l}I$. Stretching the solenoid halves the turns per unit length $\dfrac{N}{l}$, so $B$ halves. A larger current or more turns on the same length increases $B$; a soft-iron core greatly strengthens the field.')

# k4 易：哪項改動不能令電磁起重機更強
mc(1,
   r'一部電磁起重機以繞在軟鐵芯上的線圈作電磁鐵。以下哪一項改動不能令電磁鐵吸起更重的廢鐵？',
   r'An electromagnetic crane uses a coil wound on a soft-iron core as its electromagnet. Which of the following changes would NOT enable the electromagnet to lift heavier scrap iron?',
   ('把軟鐵芯換成大小相同的銅芯', 'Replacing the soft-iron core with a copper core of the same size'),
   [('增加線圈的匝數（電流不變）', 'Increasing the number of turns of the coil (current unchanged)'),
    ('改用電動勢較大的電源', 'Using a power supply of larger e.m.f.'),
    ('在線圈外面再繞一層線圈，兩層的電流方向相同', 'Winding a second layer over the coil, with the current in the same direction in both layers')],
   r'銅不是磁性物質，不會被磁化；換成銅芯後磁場只由線圈產生，比有軟鐵芯時弱得多。增加匝數、改用電動勢較大的電源（電流增大）、多繞一層同向的線圈都會令磁場增強。',
   r'Copper is non-magnetic and is not magnetised; with a copper core the field comes from the coil alone and is much weaker than with a soft-iron core. More turns, a larger e.m.f. (larger current) and an extra layer with the current in the same direction all strengthen the field.')

# k5 易：由電流方向判斷螺線管內的磁場方向
mc(1,
   r'圖示一個載電流的螺線管（線圈前面的部分以實線表示，後面的部分以虛線表示），箭咀表示線圈前面部分的電流方向。螺線管內的磁場方向是',
   r'The figure shows a current-carrying solenoid (the front part of the windings is drawn with solid lines and the back part with dashed lines). The arrows show the direction of the current in the front part of the windings. The direction of the magnetic field inside the solenoid is',
   ('由 X 指向 Y', 'from X to Y'), [('由 Y 指向 X', 'from Y to X'), ('出紙', 'out of the paper'), ('入紙', 'into the paper')],
   r'前面的電流向下。由 Y 端觀看，電流沿逆時針方向，所以 Y 端是 N 極，X 端是 S 極。螺線管內的磁場由 S 極指向 N 極，即由 X 指向 Y。選「由 Y 指向 X」是把管外的磁場方向（N 指向 S）用在管內；螺線管內的磁場沿軸，不是出紙或入紙。',
   r'The current at the front flows downwards. Viewed from end Y the current is anticlockwise, so Y is an N-pole and X an S-pole. Inside a solenoid the field points from the S-pole to the N-pole, i.e. from X to Y. ‘From Y to X’ applies the outside rule (N to S) to the inside; the field inside lies along the axis, not out of or into the paper.',
   fig=solenoid('zh', arrows='down'))

# k6 中：多步比例
mc(2,
   r'螺線管 P 有 $N$ 匝，長 $l$，載有電流 $I$，管內的磁場為 $B$。螺線管 Q 有 $3N$ 匝，長 $2l$，載有電流 $0.5I$。Q 內的磁場是',
   r'Solenoid P has $N$ turns and length $l$, and carries a current $I$; the field inside it is $B$. Solenoid Q has $3N$ turns and length $2l$, and carries a current $0.5I$. The field inside Q is',
   r'$0.75B$', [r'$3B$', r'$1.5B$', r'$0.5B$'],
   r'$B\propto\dfrac{NI}{l}$：$\dfrac{B_Q}{B}=\dfrac{3\times0.5}{2}=0.75$，所以 $B_Q=0.75B$。$3B$ 是只考慮匝數；$1.5B$ 是忘記電流的改變；$0.5B$ 是只考慮長度（或只考慮電流）。',
   r'$B\propto\dfrac{NI}{l}$: $\dfrac{B_Q}{B}=\dfrac{3\times0.5}{2}=0.75$, so $B_Q=0.75B$. $3B$ considers the turns only; $1.5B$ ignores the change in current; $0.5B$ considers the length (or the current) only.')

# k7 中：逆向求電流
B, N, l = 2.5e-3, 300, 0.12
I = B * l / (MU0 * N)
mc(2,
   r'一個長 0.12 m、共 300 匝的螺線管內要產生 2.5 mT 的磁場。所需的電流是多少？' + MU_ZH,
   r'A solenoid of length 0.12 m with 300 turns is to produce a magnetic field of 2.5 mT inside it. What current is needed? ' + MU_EN,
   '%s A' % sf(I, 2), ['%s A' % sf(B / (MU0 * N), 2), '%s A' % sf(B * 12 / (MU0 * N), 2), '%s A' % sf(2.5 * l / (MU0 * N), 2)],
   r'$I=\dfrac{Bl}{\mu_0N}=\dfrac{(2.5\times10^{-3})(0.12)}{(4\pi\times10^{-7})(300)}=%s$ A。%s A 是沒有乘以 $l$；%s A 是把 $l$ 寫成 12；%s A 是把 mT 當作 T。' % (sf(I, 2), sf(B / (MU0 * N), 2), sf(B * 12 / (MU0 * N), 2), sf(2.5 * l / (MU0 * N), 2)),
   r'$I=\dfrac{Bl}{\mu_0N}=\dfrac{(2.5\times10^{-3})(0.12)}{(4\pi\times10^{-7})(300)}=%s$ A. %s A does not multiply by $l$; %s A uses $l=12$; %s A treats mT as T.' % (sf(I, 2), sf(B / (MU0 * N), 2), sf(B * 12 / (MU0 * N), 2), sf(2.5 * l / (MU0 * N), 2)),
   sort=True)

# k8 中：設計所需匝數
B, l, I = 0.030, 0.50, 5.0
N = B * l / (MU0 * I)
mc(2,
   r'設計一個長 0.50 m 的螺線管，在電流為 5.0 A 時管內的磁場為 0.030 T。螺線管最少要有多少匝？' + MU_ZH,
   r'A solenoid of length 0.50 m is designed to give a field of 0.030 T inside when the current is 5.0 A. What is the minimum number of turns needed? ' + MU_EN,
   r'$%s$' % sci(N, 2), [r'$%s$' % sci(B / (MU0 * I), 2), r'$%s$' % sci(B / (MU0 * I) / l, 2), r'$%s$' % sci(B * l / (1e-7 * I), 2)],
   r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{(0.030)(0.50)}{(4\pi\times10^{-7})(5.0)}=%s$ 匝。$%s$ 是沒有乘以 $l$（只求得每米匝數）；$%s$ 是除以 $l$；$%s$ 是漏了 $4\pi$。' % (sf(N, 3), sci(B / (MU0 * I), 2), sci(B / (MU0 * I) / l, 2), sci(B * l / (1e-7 * I), 2)),
   r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{(0.030)(0.50)}{(4\pi\times10^{-7})(5.0)}=%s$ turns. $%s$ does not multiply by $l$ (it is the number of turns per metre); $%s$ divides by $l$; $%s$ omits $4\pi$.' % (sf(N, 3), sci(B / (MU0 * I), 2), sci(B / (MU0 * I) / l, 2), sci(B * l / (1e-7 * I), 2)),
   sort=True)

# k9 中：判斷題——切半、串接、加一層
c, w = sts('3', '1', '13', '23')
mc(2,
   r'一個長螺線管載有電流 $I$，管內的磁場為 $B$。以下哪些陳述是正確的？（電流維持為 $I$）\\(1) 把螺線管切成長度相等的兩半，其中一半內的磁場為 $\dfrac{B}{2}$。\\(2) 把兩個相同的螺線管首尾相接串聯，管內的磁場為 $2B$。\\(3) 在原來的線圈外面，於同一長度上再緊密地繞一層同樣匝數的線圈，使兩層的電流方向相同，管內的磁場為 $2B$。',
   r'A long solenoid carrying a current $I$ has a field $B$ inside. Which of the following statements is/are correct? (The current is kept at $I$.)\\(1) If the solenoid is cut into two halves of equal length, the field inside one half is $\dfrac{B}{2}$.\\(2) If two identical solenoids are joined end to end in series, the field inside is $2B$.\\(3) If a second layer with the same number of turns is wound tightly over the same length, with the current in the same direction in both layers, the field inside is $2B$.',
   c, w,
   r'$B=\mu_0nI$，只與每單位長度匝數 $n$ 及 $I$ 有關。(1) 錯誤：匝數及長度同時減半，$n$ 不變，磁場仍為 $B$。(2) 錯誤：總匝數及總長度同時加倍，$n$ 不變。(3) 正確：同一長度上匝數加倍，$n$ 加倍，磁場為 $2B$。',
   r'$B=\mu_0nI$ depends only on the turns per unit length $n$ and $I$. (1) Incorrect: the turns and the length are both halved, so $n$ is unchanged and the field is still $B$. (2) Incorrect: the total turns and total length both double, so $n$ is unchanged. (3) Correct: the number of turns on the same length doubles, so $n$ doubles and the field is $2B$.')

# k10 難：兩個同軸螺線管反向電流
n1, I1, n2, I2 = 1000, 2.0, 2000, 1.5
B = MU0 * (n2 * I2 - n1 * I1)
mc(3,
   r'一個長螺線管 P 每米有 1000 匝，載有 2.0 A 的電流。另一個較幼的長螺線管 Q 每米有 2000 匝，載有 1.5 A 的電流，放在 P 內並與 P 同軸。兩者的電流方向相反（由同一端觀看，一個順時針，一個逆時針）。Q 內中央部分的合磁場的大小是多少？' + MU_ZH,
   r'A long solenoid P has 1000 turns per metre and carries a current of 2.0 A. A narrower long solenoid Q with 2000 turns per metre carries 1.5 A and is placed inside P along the same axis. The currents circulate in opposite directions (viewed from the same end, one is clockwise and the other anticlockwise). What is the magnitude of the resultant field in the central region inside Q? ' + MU_EN,
   BT(B, 2), [BT(MU0 * (n2 * I2 + n1 * I1), 2), BT(MU0 * n1 * I1, 2), BT(MU0 * n2 * I2, 2)],
   r'Q 內同時有兩個螺線管的磁場，方向相反：$B=\mu_0(n_QI_Q-n_PI_P)=(4\pi\times10^{-7})(3000-2000)=%s$ T。$%s$ T 是把兩者相加；$%s$ T 只計 P；$%s$ T 只計 Q。' % (sci(B, 2), sci(MU0 * (n2 * I2 + n1 * I1), 2), sci(MU0 * n1 * I1, 2), sci(MU0 * n2 * I2, 2)),
   r'Inside Q there are the fields of both solenoids, in opposite directions: $B=\mu_0(n_QI_Q-n_PI_P)=(4\pi\times10^{-7})(3000-2000)=%s$ T. $%s$ T adds them; $%s$ T counts P only; $%s$ T counts Q only.' % (sci(B, 2), sci(MU0 * (n2 * I2 + n1 * I1), 2), sci(MU0 * n1 * I1, 2), sci(MU0 * n2 * I2, 2)),
   sort=True)

# k11 中：同一條導線重繞成較小的圓形線圈
c, w = sts('12', '1', '2', '123')
mc(2,
   r'一條絕緣導線繞成一個半徑為 $r$ 的圓形線圈，接到一個電池。把同一條導線全部重繞成半徑為 $\dfrac{r}{2}$ 的圓形線圈，再接到同一個電池。以下哪些陳述是正確的？\\(1) 線圈的匝數加倍。\\(2) 線圈中心的磁場增強。\\(3) 線圈中的電流改變。',
   r'An insulated wire is wound into a circular coil of radius $r$ and connected to a battery. The whole of the same wire is rewound into a circular coil of radius $\dfrac{r}{2}$ and connected to the same battery. Which of the following statements is/are correct?\\(1) The number of turns doubles.\\(2) The field at the centre of the coil becomes stronger.\\(3) The current in the coil changes.',
   c, w,
   r'(1) 正確：每匝的周長減半，同一長度的導線可繞兩倍匝數。(2) 正確：匝數增加而半徑減小，中心的磁場增強。(3) 錯誤：導線的長度及截面不變，電阻不變，接同一電池，電流不變。',
   r'(1) Correct: the circumference of each turn is halved, so the same length of wire gives twice as many turns. (2) Correct: more turns and a smaller radius both strengthen the field at the centre. (3) Incorrect: the length and cross-section of the wire are unchanged, so its resistance and hence the current from the same battery are unchanged.')

# k12 中：電磁繼電器判斷題
c, w = sts('1', '12', '13', '123')
mc(2,
   r'一個電磁繼電器的線圈繞在軟鐵芯上，連接到控制電路。控制電路的開關閉合時，鐵芯吸引一塊鐵片，令另一個電路的接點閉合，使一部大功率的電動機運作。以下哪些陳述是正確的？\\(1) 控制電路只需要很小的電流便可控制電動機電路。\\(2) 繼電器的鐵芯應用鋼造成，使接點保持閉合。\\(3) 若把控制電路的電池反接，繼電器便不能運作。',
   r'The coil of an electromagnetic relay is wound on a soft-iron core and connected to a control circuit. When the switch in the control circuit is closed, the core attracts an iron armature, which closes the contacts of another circuit and a high-power motor runs. Which of the following statements is/are correct?\\(1) Only a small current in the control circuit is needed to control the motor circuit.\\(2) The core should be made of steel so that the contacts stay closed.\\(3) If the battery in the control circuit is reversed, the relay will not work.',
   c, w,
   r'(1) 正確：這正是繼電器的用途。(2) 錯誤：鋼會保留磁性，開關斷開後鐵片不能放開，電動機無法停止。(3) 錯誤：電池反接只令鐵芯的磁極對調，鐵芯仍會吸引鐵片。',
   r'(1) Correct: this is the purpose of a relay. (2) Incorrect: steel would stay magnetised, so the armature would not be released when the switch is opened and the motor could not be stopped. (3) Incorrect: reversing the battery only swaps the poles of the core, which still attracts the iron armature.')

# k13 中：由電池判斷管外指南針
mc(2,
   r'一個螺線管連接到一個電池（如圖，線圈前面的部分以實線表示，後面的部分以虛線表示）。一個小指南針放在螺線管外、管的中部正上方（紙面上）的 P 點。（忽略地球磁場）指南針的 N 極指向',
   r'A solenoid is connected to a battery (see the figure; the front part of the windings is drawn with solid lines and the back part with dashed lines). A small compass is placed at point P outside the solenoid, just above its middle (in the plane of the paper). (Ignore the Earth’s magnetic field.) The N-pole of the compass points',
   ('向左（由 Y 端指向 X 端）', 'to the left (from the Y end towards the X end)'),
   [('向右（由 X 端指向 Y 端）', 'to the right (from the X end towards the Y end)'), ('向上（離開螺線管）', 'upwards (away from the solenoid)'), ('向下（指向螺線管）', 'downwards (towards the solenoid)')],
   r'電流由電池的正極（長板，右邊）流出，經 Y 端進入線圈，在線圈前面向下流。由 Y 端觀看，電流沿逆時針方向，Y 端是 N 極。管外的磁場線由 N 極（Y 端）出來，繞到 S 極（X 端），所以在螺線管中部外面的 P 點，磁場由 Y 指向 X，即向左，與管內的磁場方向相反。選「向右」是把管內的磁場方向（由 S 極指向 N 極）用在管外；在螺線管中部外面，磁場與軸平行，不會向上或向下。',
   r'Current leaves the positive terminal (the longer plate, on the right), enters the coil at end Y and flows downwards in the front windings. Viewed from end Y the current is anticlockwise, so Y is an N-pole. Outside, the field lines leave the N-pole (end Y) and loop round to the S-pole (end X), so at P beside the middle of the solenoid the field points from Y to X, i.e. to the left, opposite to the field inside. ‘To the right’ applies the inside direction (S to N) outside; beside the middle the field is parallel to the axis, not up or down.',
   **figs(lambda L: solenoid(L, ends=('X', 'Y'), battery='R', extra=r'\fill (%.3f,1.2) circle (1.7pt); \node[above,inner sep=3pt] at (%.3f,1.2) {P};' % (8 * 0.45 / 2, 8 * 0.45 / 2))))

# k14 中：連電阻的電路
Rs, N, l, V, R = 3.5, 900, 0.36, 7.5, 1.5
I = V / (Rs + R)
B = MU0 * N * I / l
mc(2,
   r'一個電阻為 3.5 $\Omega$ 的螺線管長 0.36 m，共 900 匝，與一個 1.5 $\Omega$ 的電阻器串聯，接到一個電動勢為 7.5 V、內阻可忽略的電池。螺線管內的磁場是多少？' + MU_ZH,
   r'A solenoid of resistance 3.5 $\Omega$, length 0.36 m and 900 turns is connected in series with a 1.5 $\Omega$ resistor to a battery of e.m.f. 7.5 V and negligible internal resistance. What is the magnetic field inside the solenoid? ' + MU_EN,
   BT(B, 2), [BT(MU0 * N * (V / Rs) / l, 2), BT(MU0 * N * (V / R) / l, 2), BT(MU0 * N * I * l, 2)],
   r'$I=\dfrac{7.5}{3.5+1.5}=%s$ A，$B=\dfrac{\mu_0NI}{l}=%s$ T。$%s$ T 是忘記電阻器（$I=2.1$ A）；$%s$ T 只用了電阻器的電阻（$I=5.0$ A）；$%s$ T 是乘以 $l$。' % (sf(I, 2), sci(B, 2), sci(MU0 * N * (V / Rs) / l, 2), sci(MU0 * N * (V / R) / l, 2), sci(MU0 * N * I * l, 2)),
   r'$I=\dfrac{7.5}{3.5+1.5}=%s$ A, $B=\dfrac{\mu_0NI}{l}=%s$ T. $%s$ T ignores the resistor ($I=2.1$ A); $%s$ T uses the resistor only ($I=5.0$ A); $%s$ T multiplies by $l$.' % (sf(I, 2), sci(B, 2), sci(MU0 * N * (V / Rs) / l, 2), sci(MU0 * N * (V / R) / l, 2), sci(MU0 * N * I * l, 2)),
   sort=True)

# k15 難：串聯與並聯（電池有內阻）
R, r, E = 4.0, 2.0, 6.0
Is = E / (2 * R + r)
Ip = E / (R / 2 + r) / 2
ratio = Ip / Is
assert abs(ratio - 1.25) < 1e-12
mc(3,
   r'兩個相同的螺線管 X 和 Y，每個電阻為 4.0 $\Omega$。把兩者串聯接到一個電動勢為 6.0 V、內阻為 2.0 $\Omega$ 的電池時，X 內的磁場為 $B$。若改為把兩者並聯接到同一電池，X 內的磁場變為',
   r'Two identical solenoids X and Y each have a resistance of 4.0 $\Omega$. When they are connected in series to a battery of e.m.f. 6.0 V and internal resistance 2.0 $\Omega$, the field inside X is $B$. If they are instead connected in parallel to the same battery, the field inside X becomes',
   r'$1.25B$', [r'$B$', r'$2B$', r'$2.5B$'],
   r'串聯：$I=\dfrac{6.0}{4.0+4.0+2.0}=%s$ A。並聯：總電流 $=\dfrac{6.0}{2.0+2.0}=%s$ A，每個螺線管 %s A。$B\propto I$，所以 $\dfrac{%s}{%s}B=1.25B$。$2B$ 是忽略了內阻；$2.5B$ 是用了並聯時的總電流；$B$ 是以為電流不變。' % (sf(Is, 2), sf(2 * Ip, 2), sf(Ip, 2), sf(Ip, 2), sf(Is, 2)),
   r'Series: $I=\dfrac{6.0}{4.0+4.0+2.0}=%s$ A. Parallel: total current $=\dfrac{6.0}{2.0+2.0}=%s$ A, so %s A in each solenoid. $B\propto I$, giving $\dfrac{%s}{%s}B=1.25B$. $2B$ ignores the internal resistance; $2.5B$ uses the total current in the parallel case; $B$ assumes the current is unchanged.' % (sf(Is, 2), sf(2 * Ip, 2), sf(Ip, 2), sf(Ip, 2), sf(Is, 2)))

# k16 難：緊密單層繞線，只知線徑
dw, I = 0.50e-3, 1.2
B = MU0 * I / dw
mc(3,
   r'一個長螺線管以直徑 0.50 mm 的絕緣導線緊密地單層繞成（相鄰各匝互相緊貼），載有 1.2 A 的電流。螺線管內的磁場是多少？' + MU_ZH,
   r'A long solenoid is closely wound in a single layer with insulated wire of diameter 0.50 mm (adjacent turns touching). It carries a current of 1.2 A. What is the magnetic field inside the solenoid? ' + MU_EN,
   BT(B, 2), [BT(MU0 * I / (dw / 2), 2), BT(MU0 * I / 5.0e-3, 2), BT(MU0 * I / 0.50, 2)],
   r'每匝佔 0.50 mm，每米匝數 $n=\dfrac{1}{0.50\times10^{-3}}=2000$ m$^{-1}$，$B=\mu_0nI=%s$ T，與螺線管的長度無關。$%s$ T 是用了半徑 0.25 mm；$%s$ T 是把 0.50 mm 當作 5.0 mm；$%s$ T 是把 0.50 mm 當作 0.50 m。' % (sci(B, 2), sci(MU0 * I / (dw / 2), 2), sci(MU0 * I / 5.0e-3, 2), sci(MU0 * I / 0.50, 2)),
   r'Each turn takes up 0.50 mm, so $n=\dfrac{1}{0.50\times10^{-3}}=2000$ m$^{-1}$ and $B=\mu_0nI=%s$ T, independent of the length of the solenoid. $%s$ T uses the radius 0.25 mm; $%s$ T takes 0.50 mm as 5.0 mm; $%s$ T takes 0.50 mm as 0.50 m.' % (sci(B, 2), sci(MU0 * I / (dw / 2), 2), sci(MU0 * I / 5.0e-3, 2), sci(MU0 * I / 0.50, 2)),
   sort=True)

# k17 難：同一條導線繞在較幼的管上
mc(3,
   r'一條長 20 m 的導線均勻地繞在一條膠管上，成為一個長 0.40 m 的螺線管，接到一個電源，管內的磁場為 $B$。把整條導線拆下，改為均勻地繞在一條半徑只有原來一半的膠管上，螺線管長度仍為 0.40 m，再接到同一電源。管內的磁場變為',
   r'A wire 20 m long is wound evenly on a plastic tube to form a solenoid 0.40 m long. When it is connected to a power supply the field inside is $B$. The whole wire is unwound and rewound evenly on a tube of half the radius, again forming a solenoid 0.40 m long, and connected to the same supply. The field inside becomes',
   r'$2B$', [r'$B$', r'$4B$', r'$\dfrac{B}{2}$'],
   r'每匝周長減半，匝數加倍；長度不變，所以 $\dfrac{N}{l}$ 加倍。導線相同，電阻不變，電流不變。$B=\mu_0\dfrac{N}{l}I$ 變為 $2B$。$B$ 是以為同一條導線磁場不變；$4B$ 是誤以為匝數與半徑平方成反比；$\dfrac{B}{2}$ 是把比例倒轉。',
   r'Each turn has half the circumference, so the number of turns doubles; the length is unchanged, so $\dfrac{N}{l}$ doubles. The wire is the same, so its resistance and the current are unchanged. $B=\mu_0\dfrac{N}{l}I$ becomes $2B$. $B$ assumes the same wire gives the same field; $4B$ wrongly takes the turns as inversely proportional to the radius squared; $\dfrac{B}{2}$ inverts the ratio.')

# =====================================================================
# 線圈與螺線管 SQ（10）
# =====================================================================

# ks1 易
N, l, I = 300, 0.15, 1.5
B = MU0 * N * I / l
sq(1,
   r'一個長 0.15 m、共 300 匝的螺線管連接到一個電池，電流為 1.5 A（如圖，線圈前面的部分以實線表示，後面的部分以虛線表示）。' + MU_ZH,
   r'A solenoid of length 0.15 m with 300 turns is connected to a battery and carries a current of 1.5 A (see the figure; the front part of the windings is drawn with solid lines and the back part with dashed lines). ' + MU_EN,
   [P(2, 3, r'X 端和 Y 端哪一端是 N 極？解釋你的答案。', r'Which end, X or Y, is the N-pole? Explain your answer.',
      r'電流由正極（長板，左邊）流出，經 X 端進入線圈，在前面向上流 \quad 1\\由 X 端觀看電流沿逆時針方向（或用右手握拳定則），X 端是 N 極 \quad 1',
      r'Current leaves the positive terminal (longer plate, on the left), enters at end X and flows upwards in the front windings \quad 1\\Viewed from X the current is anticlockwise (or by the right-hand grip rule), so X is the N-pole \quad 1', '2'),
    P(2, 3, r'求螺線管內的磁場。', r'Find the magnetic field inside the solenoid.',
      r'$B=\dfrac{\mu_0NI}{l}=\dfrac{(4\pi\times10^{-7})(300)(1.5)}{0.15}$ \quad 1M\\$=%s$ T \quad 1A' % sci(B, 3),
      r'$B=\dfrac{\mu_0NI}{l}=\dfrac{(4\pi\times10^{-7})(300)(1.5)}{0.15}$ \quad 1M\\$=%s$ T \quad 1A' % sci(B, 3), '1M+1A'),
    P(1, 2, r'若在螺線管內插入一條軟鐵芯，磁場會怎樣改變？', r'How does the magnetic field change if a soft-iron core is inserted into the solenoid?',
      r'磁場大大增強 \quad 1', r'The field becomes much stronger \quad 1', '1')],
   **figs(solenoid, battery='L'))

# ks2 易：電磁繼電器
sq(1,
   r'一部大功率電動機由電磁繼電器控制。繼電器的線圈繞在軟鐵芯上，接到一個有開關 S 的低電壓控制電路。鐵芯上方有一塊以樞軸支撐的鐵片，鐵片被吸下時，會令電動機電路的兩個接點接觸。',
   r'A high-power motor is controlled by an electromagnetic relay. The coil of the relay is wound on a soft-iron core and connected to a low-voltage control circuit with a switch S. Above the core there is a pivoted iron armature; when the armature is pulled down, two contacts in the motor circuit touch.',
   [P(2, 3, r'解釋閉合 S 後電動機為何會運作。', r'Explain why the motor runs when S is closed.',
      r'線圈有電流，鐵芯被磁化成電磁鐵 \quad 1\\電磁鐵吸下鐵片，接點接觸，電動機電路接通 \quad 1',
      r'A current flows in the coil and the core is magnetised, becoming an electromagnet \quad 1\\It pulls the armature down, the contacts touch and the motor circuit is completed \quad 1', '2'),
    P(1, 2, r'為何鐵芯要用軟鐵？', r'Why is the core made of soft iron?',
      r'斷開 S 後軟鐵即失去磁性，鐵片被放開，電動機停止 \quad 1',
      r'Soft iron loses its magnetism as soon as S is opened, so the armature is released and the motor stops \quad 1', '1'),
    P(1, 2, r'若把控制電路的電池反接，繼電器是否仍能運作？解釋你的答案。', r'If the battery in the control circuit is reversed, will the relay still work? Explain your answer.',
      r'能：鐵芯的磁極對調，但仍會吸引（未磁化的）鐵片 \quad 1',
      r'Yes: the poles of the core are swapped, but it still attracts the (unmagnetised) iron armature \quad 1', '1')])

# ks3 易：圓形線圈
sq(1,
   r'一個多匝的圓形線圈豎直放置，面向觀察者，載有逆時針方向的穩定電流（如圖）。O 為線圈的中心。',
   r'A circular coil of several turns stands vertically, facing the observer, and carries a steady anticlockwise current (see the figure). O is the centre of the coil.',
   [P(1, 2, r'O 點的磁場方向是出紙還是入紙？', r'Is the magnetic field at O out of or into the paper?',
      r'出紙 \quad 1', r'Out of the paper \quad 1', '1'),
    P(2, 3, r'電流不變，寫出兩個可以增強 O 點磁場的方法。', r'With the current unchanged, state two ways to strengthen the field at O.',
      r'增加匝數 \quad 1\\減小線圈的半徑 \quad 1', r'Increase the number of turns \quad 1\\Reduce the radius of the coil \quad 1', '1+1'),
    P(2, 3, r'由線圈的背面觀看，電流沿甚麼方向流動？這一面是甚麼磁極？', r'Viewed from the back of the coil, in which direction does the current flow? What pole is this face?',
      r'順時針 \quad 1\\S 極 \quad 1', r'Clockwise \quad 1\\An S-pole \quad 1', '1+1')],
   **figs(coilface, cw=False))

# ks4 中：設計螺線管
B1, l, Imax, dw = 3.0e-3, 0.30, 1.5, 0.50e-3
Nmin = B1 * l / (MU0 * Imax)
Nmax = l / dw
N10 = 2 * B1 * l / (MU0 * Imax)
sq(2,
   r'一名學生要用一條長 0.30 m 的膠管繞成螺線管，使管內的磁場為 3.0 mT。電源最多只能提供 1.5 A 的電流。' + MU_ZH,
   r'A student wants to wind a solenoid on a plastic tube 0.30 m long so that the field inside is 3.0 mT. The power supply can provide at most 1.5 A. ' + MU_EN,
   [P(2, 3, r'求所需的最少匝數。', r'Find the minimum number of turns needed.',
      r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{(3.0\times10^{-3})(0.30)}{(4\pi\times10^{-7})(1.5)}$ \quad 1M\\$=%s$，即最少 %d 匝 \quad 1A' % (sf(Nmin, 4), math.ceil(Nmin)),
      r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{(3.0\times10^{-3})(0.30)}{(4\pi\times10^{-7})(1.5)}$ \quad 1M\\$=%s$, i.e. at least %d turns \quad 1A' % (sf(Nmin, 4), math.ceil(Nmin)), '1M+1A'),
    P(2, 3, r'所用的絕緣導線直徑為 0.50 mm。若只緊密地繞一層，這個設計是否可行？列出計算。', r'The insulated wire has a diameter of 0.50 mm. If only one tightly wound layer is used, is the design possible? Show your working.',
      r'一層最多可繞 $\dfrac{0.30}{0.50\times10^{-3}}=%d$ 匝 \quad 1M\\%d 匝多於 %d 匝，可行 \quad 1A' % (round(Nmax), round(Nmax), math.ceil(Nmin)),
      r'One layer holds at most $\dfrac{0.30}{0.50\times10^{-3}}=%d$ turns \quad 1M\\%d turns is more than %d, so it is possible \quad 1A' % (round(Nmax), round(Nmax), math.ceil(Nmin)), '1M+1A'),
    P(2, 3, r'該學生後來要令磁場達到 6.0 mT（電源及膠管不變）。解釋為何只繞一層不能做到，並建議一個方法。', r'The student later wants a field of 6.0 mT (same supply and tube). Explain why one layer is not enough, and suggest a method.',
      r'需要 %d 匝，多於一層所能容納的 %d 匝 \quad 1\\在第一層外面再繞一層（電流方向相同），使每單位長度匝數增加 \quad 1' % (math.ceil(N10), round(Nmax)),
      r'It needs %d turns, more than the %d turns one layer can hold \quad 1\\Wind a second layer over the first (current in the same direction) to increase the turns per unit length \quad 1' % (math.ceil(N10), round(Nmax)), '2')])

# ks5 中：兩個螺線管的比較（數據表）
NP, lP, IP = 200, 0.10, 2.0
NQ, lQ = 600, 0.40
BP = MU0 * NP * IP / lP
IQ = IP * (NP / lP) / (NQ / lQ)
rat = (NP / lP) / (NQ / lQ)
sq(2,
   r'下表列出兩個長螺線管 P 和 Q 的資料。' + MU_ZH,
   r'The table gives data on two long solenoids P and Q. ' + MU_EN,
   [P(2, 3, r'求 P 內的磁場。', r'Find the field inside P.',
      r'$B_P=\dfrac{(4\pi\times10^{-7})(200)(2.0)}{0.10}$ \quad 1M\\$=%s$ T \quad 1A' % sci(BP, 3),
      r'$B_P=\dfrac{(4\pi\times10^{-7})(200)(2.0)}{0.10}$ \quad 1M\\$=%s$ T \quad 1A' % sci(BP, 3), '1M+1A'),
    P(2, 3, r'要使 Q 內的磁場與 P 內的相同，Q 的電流應是多少？', r'What current in Q would make the field inside Q the same as that inside P?',
      r'$n_P=2000$ m$^{-1}$，$n_Q=1500$ m$^{-1}$ \quad 1M\\$I_Q=\dfrac{2000\times2.0}{1500}=%s$ A \quad 1A' % sf(IQ, 3),
      r'$n_P=2000$ m$^{-1}$, $n_Q=1500$ m$^{-1}$ \quad 1M\\$I_Q=\dfrac{2000\times2.0}{1500}=%s$ A \quad 1A' % sf(IQ, 3), '1M+1A'),
    P(2, 3, r'把 P 和 Q 串聯接到同一電源。哪一個螺線管內的磁場較強？求 $\dfrac{B_P}{B_Q}$。', r'P and Q are connected in series to the same supply. Which solenoid has the stronger field inside? Find $\dfrac{B_P}{B_Q}$.',
      r'串聯電流相同，$B\propto n$，P 的磁場較強 \quad 1\\$\dfrac{B_P}{B_Q}=\dfrac{2000}{1500}=%s$ \quad 1A' % sf(rat, 3),
      r'In series the currents are equal and $B\propto n$, so P has the stronger field \quad 1\\$\dfrac{B_P}{B_Q}=\dfrac{2000}{1500}=%s$ \quad 1A' % sf(rat, 3), '1+1A')],
   fig_zh=tablev('zh', ['螺線管', '匝數', '長度 / m', '電流 / A'], [['P', '200', '0.10', '2.0'], ['Q', '600', '0.40', '?']], [2.0, 1.6, 2.0, 2.0]),
   fig_en=tablev('en', ['solenoid', 'turns', 'length / m', 'current / A'], [['P', '200', '0.10', '2.0'], ['Q', '600', '0.40', '?']], [2.0, 1.6, 2.2, 2.4]))

# ks6 難：同軸螺線管的抵消
n1, I1, n2 = 800 / 0.40, 0.60, 1500 / 0.30
B1 = MU0 * n1 * I1
I2 = n1 * I1 / n2
I2b = 2 * I2
Bb = MU0 * (n2 * I2b - n1 * I1)
sq(3,
   r'一個長 0.40 m、共 800 匝的長螺線管 P 載有 0.60 A 的電流。另一個長 0.30 m、共 1500 匝的較幼長螺線管 Q 放在 P 內中央，與 P 同軸。' + MU_ZH,
   r'A long solenoid P of length 0.40 m with 800 turns carries a current of 0.60 A. A narrower long solenoid Q of length 0.30 m with 1500 turns is placed at the centre inside P, on the same axis. ' + MU_EN,
   [P(1, 2, r'Q 未通電時，求 P 內中央的磁場。', r'With no current in Q, find the field at the centre inside P.',
      r'$B=\mu_0\dfrac{800}{0.40}(0.60)=%s$ T \quad 1A' % sci(B1, 3), r'$B=\mu_0\dfrac{800}{0.40}(0.60)=%s$ T \quad 1A' % sci(B1, 3), '1A'),
    P(3, 4, r'要使 Q 內中央的合磁場為零，Q 的電流應為多少？兩者的電流方向應相同還是相反？解釋你的答案。', r'For the resultant field at the centre inside Q to be zero, what current should Q carry? Should the currents in P and Q circulate in the same or opposite directions? Explain your answer.',
      r'$\mu_0n_QI_Q=\mu_0n_PI_P$：$I_Q=\dfrac{2000\times0.60}{5000}$ \quad 1M\\$=%s$ A \quad 1A\\方向相反，使 Q 的磁場與 P 的磁場方向相反而抵消 \quad 1' % sf(I2, 2),
      r'$\mu_0n_QI_Q=\mu_0n_PI_P$: $I_Q=\dfrac{2000\times0.60}{5000}$ \quad 1M\\$=%s$ A \quad 1A\\Opposite, so that the field of Q is opposite to that of P and cancels it \quad 1' % sf(I2, 2), '1M+1A+1'),
    P(2, 3, r'若 Q 的電流增至 (b) 中數值的兩倍（方向不變），求 Q 內中央的合磁場的大小，並說明其方向與 P 的磁場方向相同還是相反。', r'If the current in Q is increased to twice the value in (b) (same direction), find the magnitude of the resultant field at the centre inside Q, and state whether it is in the same direction as or opposite to the field of P.',
      r'$B=\mu_0(5000\times%s-2000\times0.60)=%s$ T \quad 1A\\與 P 的磁場方向相反 \quad 1' % (sf(I2b, 2), sci(Bb, 3)),
      r'$B=\mu_0(5000\times%s-2000\times0.60)=%s$ T \quad 1A\\Opposite to the field of P \quad 1' % (sf(I2b, 2), sci(Bb, 3)), '1A+1')])

# ks7 中：變阻器調節磁場
Rs, N, l, V = 6.0, 500, 0.25, 12.0
I1 = V / (Rs + 2.0)
B1 = MU0 * N * I1 / l
Ireq = 2.0e-3 * l / (MU0 * N)
Rh = V / Ireq - Rs
sq(2,
   r'一個長 0.25 m、共 500 匝的螺線管電阻為 6.0 $\Omega$，與一個變阻器串聯，接到一個電動勢為 12 V、內阻可忽略的電池。' + MU_ZH,
   r'A solenoid of length 0.25 m with 500 turns has a resistance of 6.0 $\Omega$. It is connected in series with a rheostat to a battery of e.m.f. 12 V and negligible internal resistance. ' + MU_EN,
   [P(2, 3, r'變阻器的電阻調至 2.0 $\Omega$。求螺線管內的磁場。', r'The rheostat is set to 2.0 $\Omega$. Find the field inside the solenoid.',
      r'$I=\dfrac{12}{6.0+2.0}=%s$ A \quad 1M\\$B=\dfrac{\mu_0(500)(%s)}{0.25}=%s$ T \quad 1A' % (sf(I1, 2), sf(I1, 2), sci(B1, 3)),
      r'$I=\dfrac{12}{6.0+2.0}=%s$ A \quad 1M\\$B=\dfrac{\mu_0(500)(%s)}{0.25}=%s$ T \quad 1A' % (sf(I1, 2), sf(I1, 2), sci(B1, 3)), '1M+1A'),
    P(3, 4, r'變阻器的電阻應調至多少，才可使螺線管內的磁場為 2.0 mT？', r'To what value should the rheostat be set so that the field inside the solenoid is 2.0 mT?',
      r'$I=\dfrac{(2.0\times10^{-3})(0.25)}{\mu_0(500)}=%s$ A \quad 1A\\總電阻 $=\dfrac{12}{%s}=%s$ $\Omega$ \quad 1M\\變阻器 $=%s-6.0=%s$ $\Omega$ \quad 1A' % (sf(Ireq, 3), sf(Ireq, 3), sf(V / Ireq, 3), sf(V / Ireq, 3), sf(Rh, 3)),
      r'$I=\dfrac{(2.0\times10^{-3})(0.25)}{\mu_0(500)}=%s$ A \quad 1A\\Total resistance $=\dfrac{12}{%s}=%s$ $\Omega$ \quad 1M\\Rheostat $=%s-6.0=%s$ $\Omega$ \quad 1A' % (sf(Ireq, 3), sf(Ireq, 3), sf(V / Ireq, 3), sf(V / Ireq, 3), sf(Rh, 3)), '1A+1M+1A'),
    P(1, 2, r'若增大變阻器的電阻，螺線管內的磁場會怎樣改變？', r'How does the field inside the solenoid change if the rheostat resistance is increased?',
      r'電流減小，磁場減弱 \quad 1', r'The current decreases, so the field becomes weaker \quad 1', '1')])

# ks8 中：預測管內磁場
B0 = 2.4
Bb = B0 * 2 / 1.5
sq(2,
   r'一個長螺線管載有穩定電流，管內中央的磁場為 2.4 mT。',
   r'A long solenoid carries a steady current. The magnetic field at the centre inside it is 2.4 mT.',
   [P(1, 2, r'在螺線管中央部分內、較近線圈的一點，磁場是多少？', r'What is the field at a point in the central region inside the solenoid but closer to the windings?',
      r'仍為 2.4 mT：螺線管內中央部分的磁場均勻 \quad 1',
      r'Still 2.4 mT: the field in the central region inside the solenoid is uniform \quad 1', '1'),
    P(2, 3, r'電流加倍，同時把螺線管拉長至原來的 1.5 倍（匝數不變）。預測管內中央的磁場。', r'The current is doubled and the solenoid is stretched to 1.5 times its length (turns unchanged). Predict the field at the centre inside.',
      r'$B\propto\dfrac{NI}{l}$：$B=2.4\times\dfrac{2}{1.5}$ \quad 1M\\$=%s$ mT \quad 1A' % sf(Bb, 2),
      r'$B\propto\dfrac{NI}{l}$: $B=2.4\times\dfrac{2}{1.5}$ \quad 1M\\$=%s$ mT \quad 1A' % sf(Bb, 2), '1M+1A'),
    P(2, 3, r'一名學生說：「把原來的螺線管切去一半，餘下一半通以原來的電流，管內的磁場會減半。」你是否同意？解釋你的答案。', r'A student says, ‘If half of the original solenoid is cut off and the remaining half carries the original current, the field inside will be halved.’ Do you agree? Explain your answer.',
      r'不同意 \quad 1\\匝數和長度同時減半，每單位長度匝數不變，磁場仍約為 2.4 mT \quad 1',
      r'No \quad 1\\The turns and the length are both halved, so the turns per unit length and the field (about 2.4 mT) are unchanged \quad 1', '2')])

# ks9 中：電磁鐵吸萬字夾的實驗
sq(2,
   r'一名學生把漆包線繞在一條軟鐵棒上製成電磁鐵，接到一個可調電源及一個安培計。他研究電磁鐵所能吸起的萬字夾數目與電流的關係。',
   r'A student winds enamelled wire on a soft-iron rod to make an electromagnet, which is connected to a variable power supply and an ammeter. He investigates how the number of paper clips the electromagnet can pick up depends on the current.',
   [P(2, 3, r'寫出這個實驗的自變量和因變量，並寫出一個要保持不變的量。', r'State the independent and dependent variables of this experiment, and one quantity that must be kept constant.',
      r'自變量：電流；因變量：吸起的萬字夾數目 \quad 1\\保持不變：線圈的匝數（或鐵芯、萬字夾的種類）\quad 1',
      r'Independent: the current; dependent: the number of clips picked up \quad 1\\Kept constant: the number of turns (or the core, or the type of clips) \quad 1', '2'),
    P(1, 2, r'解釋為何電流越大，吸起的萬字夾越多。', r'Explain why more clips are picked up when the current is larger.',
      r'電流越大，線圈的磁場越強，鐵芯磁化得越強 \quad 1',
      r'A larger current gives a stronger field in the coil, so the core is more strongly magnetised \quad 1', '1'),
    P(2, 3, r'該學生發現切斷電流後，仍有幾個萬字夾黏在鐵棒上。提出一個可能的原因及一個改善方法。', r'The student finds that a few clips stay on the rod after the current is switched off. Suggest a possible reason and an improvement.',
      r'鐵棒不是純軟鐵（例如含鋼），保留了磁性 \quad 1\\改用純軟鐵棒作鐵芯 \quad 1',
      r'The rod is not pure soft iron (e.g. it contains steel) and keeps some magnetism \quad 1\\Use a pure soft-iron rod as the core \quad 1', '2')])

# ks10 難：螺線管內的指南針偏轉
n, BE = 500, 3.8e-5
Bs = BE * math.tan(math.radians(60))
I = Bs / (MU0 * n)
th2 = math.degrees(math.atan(math.tan(math.radians(60)) / 2))
sq(3,
   r'一個每米 500 匝的長螺線管水平放置，一個小指南針放在管內中央。該處地球磁場的水平分量為 $3.8\times10^{-5}$ T，指向北。（忽略地球磁場的豎直分量）' + MU_ZH,
   r'A long solenoid with 500 turns per metre is placed horizontally, with a small compass at the centre inside it. The horizontal component of the Earth’s magnetic field there is $3.8\times10^{-5}$ T, pointing north. (Ignore the vertical component of the Earth’s field.) ' + MU_EN,
   [P(1, 2, r'通電前，螺線管的軸應沿哪個方向放置，才可令通電後指南針的偏轉角最易分析？解釋你的答案。', r'Before switching on, along which direction should the axis of the solenoid be placed so that the deflection of the compass is easiest to analyse? Explain your answer.',
      r'東西方向，使螺線管的磁場與地磁場的水平分量垂直 \quad 1',
      r'East–west, so that the field of the solenoid is perpendicular to the horizontal component of the Earth’s field \quad 1', '1'),
    P(3, 4, r'通電後，指南針由北偏轉了 $60^\circ$。求螺線管中的電流。', r'With the current on, the compass turns $60^\circ$ away from north. Find the current in the solenoid.',
      r'$\tan60^\circ=\dfrac{B_s}{3.8\times10^{-5}}$，$B_s=%s$ T \quad 1M+1A\\$I=\dfrac{B_s}{\mu_0n}=%s$ A \quad 1A' % (sci(Bs, 3), sf(I, 3)),
      r'$\tan60^\circ=\dfrac{B_s}{3.8\times10^{-5}}$, $B_s=%s$ T \quad 1M+1A\\$I=\dfrac{B_s}{\mu_0n}=%s$ A \quad 1A' % (sci(Bs, 3), sf(I, 3)), '1M+2A'),
    P(2, 3, r'若電流減半，預測指南針偏離北方的角度。', r'If the current is halved, predict the angle between the compass and north.',
      r'$\tan\theta=\dfrac{\tan60^\circ}{2}$ \quad 1M\\$\theta=%s^\circ$（不是 $30^\circ$） \quad 1A' % sf(th2, 3),
      r'$\tan\theta=\dfrac{\tan60^\circ}{2}$ \quad 1M\\$\theta=%s^\circ$ (not $30^\circ$) \quad 1A' % sf(th2, 3), '1M+1A')])

# =====================================================================
# 線圈與螺線管 S（7）
# =====================================================================
B = MU0 * 1200 * 0.50 / 0.60
s(1, 2, 3,
  r'一個長 0.60 m、共 1200 匝的螺線管載有 0.50 A 的電流。求管內的磁場。' + MU_ZH,
  r'A solenoid of length 0.60 m with 1200 turns carries a current of 0.50 A. Find the field inside it. ' + MU_EN,
  r'$B=\dfrac{\mu_0NI}{l}=\dfrac{(4\pi\times10^{-7})(1200)(0.50)}{0.60}$ \quad 1M\\$=%s$ T \quad 1A' % sci(B, 3),
  r'$B=\dfrac{\mu_0NI}{l}=\dfrac{(4\pi\times10^{-7})(1200)(0.50)}{0.60}$ \quad 1M\\$=%s$ T \quad 1A' % sci(B, 3))

n = 10e-3 / (MU0 * 4.0)
s(1, 2, 3,
  r'要以 4.0 A 的電流在一個長螺線管內產生 10 mT 的磁場，每米需要多少匝？' + MU_ZH,
  r'How many turns per metre does a long solenoid need to produce a field of 10 mT inside with a current of 4.0 A? ' + MU_EN,
  r'$n=\dfrac{B}{\mu_0I}=\dfrac{10\times10^{-3}}{(4\pi\times10^{-7})(4.0)}$ \quad 1M\\$=%s$ m$^{-1}$ \quad 1A' % sf(n, 3),
  r'$n=\dfrac{B}{\mu_0I}=\dfrac{10\times10^{-3}}{(4\pi\times10^{-7})(4.0)}$ \quad 1M\\$=%s$ m$^{-1}$ \quad 1A' % sf(n, 3))

n = 1 / 0.80e-3
I = 3.0e-3 / (MU0 * n)
s(2, 2, 3,
  r'一個長螺線管以直徑 0.80 mm 的絕緣導線緊密地單層繞成。要令管內的磁場為 3.0 mT，所需的電流是多少？' + MU_ZH,
  r'A long solenoid is tightly wound in a single layer with insulated wire of diameter 0.80 mm. What current is needed for a field of 3.0 mT inside? ' + MU_EN,
  r'$n=\dfrac{1}{0.80\times10^{-3}}=%d$ m$^{-1}$ \quad 1M\\$I=\dfrac{3.0\times10^{-3}}{(4\pi\times10^{-7})(%d)}=%s$ A \quad 1A' % (round(n), round(n), sf(I, 3)),
  r'$n=\dfrac{1}{0.80\times10^{-3}}=%d$ m$^{-1}$ \quad 1M\\$I=\dfrac{3.0\times10^{-3}}{(4\pi\times10^{-7})(%d)}=%s$ A \quad 1A' % (round(n), round(n), sf(I, 3)))

B2 = 4.0 * (3.0 / 2.0) / 1.6
s(2, 2, 3,
  r'一個長螺線管載有 2.0 A 的電流時，管內的磁場為 4.0 mT。把螺線管拉長至原來長度的 1.6 倍（匝數不變），並把電流增至 3.0 A。求管內新的磁場。',
  r'A long solenoid carrying 2.0 A has a field of 4.0 mT inside. It is stretched to 1.6 times its original length (turns unchanged) and the current is increased to 3.0 A. Find the new field inside.',
  r'$B\propto\dfrac{I}{l}$：$B=4.0\times\dfrac{3.0}{2.0}\times\dfrac{1}{1.6}$ \quad 1M\\$=%s$ mT \quad 1A' % sf(B2, 3),
  r'$B\propto\dfrac{I}{l}$: $B=4.0\times\dfrac{3.0}{2.0}\times\dfrac{1}{1.6}$ \quad 1M\\$=%s$ mT \quad 1A' % sf(B2, 3))

I = 9.0 / 3.0
B = MU0 * 250 * I / 0.10
s(2, 2, 3,
  r'一個長 0.10 m、共 250 匝的螺線管電阻為 3.0 $\Omega$，直接接到一個電動勢為 9.0 V、內阻可忽略的電池。求管內的磁場。' + MU_ZH,
  r'A solenoid of length 0.10 m with 250 turns has a resistance of 3.0 $\Omega$. It is connected directly to a battery of e.m.f. 9.0 V and negligible internal resistance. Find the field inside it. ' + MU_EN,
  r'$I=\dfrac{9.0}{3.0}=%s$ A \quad 1M\\$B=\dfrac{\mu_0(250)(%s)}{0.10}=%s$ T \quad 1A' % (sf(I, 2), sf(I, 2), sci(B, 3)),
  r'$I=\dfrac{9.0}{3.0}=%s$ A \quad 1M\\$B=\dfrac{\mu_0(250)(%s)}{0.10}=%s$ T \quad 1A' % (sf(I, 2), sf(I, 2), sci(B, 3)))

N = 2.4e-3 * 0.30 / (MU0 * 0.80)
s(2, 2, 3,
  r'一個長 0.30 m 的螺線管載有 0.80 A 的電流時，管內的磁場為 2.4 mT。求螺線管的匝數。' + MU_ZH,
  r'A solenoid 0.30 m long has a field of 2.4 mT inside when it carries 0.80 A. Find the number of turns. ' + MU_EN,
  r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{(2.4\times10^{-3})(0.30)}{(4\pi\times10^{-7})(0.80)}$ \quad 1M\\$=%s$，約 %d 匝 \quad 1A' % (sf(N, 3), round(N)),
  r'$N=\dfrac{Bl}{\mu_0I}=\dfrac{(2.4\times10^{-3})(0.30)}{(4\pi\times10^{-7})(0.80)}$ \quad 1M\\$=%s$, about %d turns \quad 1A' % (sf(N, 3), round(N)))

n2 = (5.0e-3 / MU0 - 1500 * 1.0) / 2.0
s(3, 3, 4,
  r'一個每米 1500 匝的長螺線管 P 載有 1.0 A 的電流。另一個較幼的長螺線管 Q 放在 P 內，與 P 同軸，載有 2.0 A 的電流，兩者的磁場方向相同。Q 內中央的合磁場為 5.0 mT。求 Q 每米的匝數。' + MU_ZH,
  r'A long solenoid P with 1500 turns per metre carries 1.0 A. A narrower long solenoid Q is placed inside P on the same axis and carries 2.0 A, with its field in the same direction as that of P. The resultant field at the centre inside Q is 5.0 mT. Find the number of turns per metre of Q. ' + MU_EN,
  r'$5.0\times10^{-3}=\mu_0(1500\times1.0+n_Q\times2.0)$ \quad 1M\\$1500+2.0n_Q=%s$ \quad 1M\\$n_Q=%s$ m$^{-1}$ \quad 1A' % (sf(5.0e-3 / MU0, 4), sf(n2, 3)),
  r'$5.0\times10^{-3}=\mu_0(1500\times1.0+n_Q\times2.0)$ \quad 1M\\$1500+2.0n_Q=%s$ \quad 1M\\$n_Q=%s$ m$^{-1}$ \quad 1A' % (sf(5.0e-3 / MU0, 4), sf(n2, 3)))

# =====================================================================
# 量度及研究磁場的實驗 MC（16）（只用指南針、磁針、鐵屑）
# =====================================================================
T = 'exp'


def wire_over(L, hlab='$h$'):
    """側視圖：長直導線沿南北方向水平放在指南針正上方。"""
    t = {'zh': ('長直導線', '指南針', '北', '南', '木桌'), 'en': ('long straight wire', 'compass', 'N', 'S', 'wooden bench')}[L]
    b = PIC
    b += r'\draw[line width=1.6pt] (-2.6,1.6) -- (2.6,1.6); \node[above,inner sep=3pt] at (0,1.6) {%s};' % t[0]
    b += midarrow(1.0, 1.6, 2.4, 1.6, 'line width=1.0pt') + r'\node[below,inner sep=3pt] at (1.7,1.6) {$I$};'
    b += r'\draw[line width=0.9pt,fill=white] (-0.55,0) rectangle (0.55,0.25); \node[right,inner sep=4pt] at (0.55,0.12) {%s};' % t[1]
    b += r'\draw[line width=1.0pt] (-3.0,0) -- (3.0,0);'
    for i in range(14):
        b += r'\draw[gray] (%.2f,0) -- ++(-0.25,-0.25);' % (-2.7 + i * 0.42)
    b += r'\node[below right,inner sep=3pt,font=\footnotesize] at (-3.0,-0.25) {%s};' % t[4]
    b += dimv(-1.2, 0.25, 1.6, hlab, 'left')
    b += r'\draw[-{Stealth[length=2.2mm]},line width=0.8pt] (1.9,0.75) -- (2.9,0.75) node[right,inner sep=2pt] {%s};' % t[2]
    return b + END


def sol_compass(L):
    """螺線管軸沿東西方向，指南針在管內中央（俯視）。"""
    t = {'zh': ('東', '北', '俯視圖'), 'en': ('E', 'N', 'top view')}[L]
    ext = north(4.6, 0.3, L) + r'\draw[-{Stealth[length=2.2mm]},line width=0.8pt] (4.2,-1.3) -- (5.1,-1.3) node[right,inner sep=2pt] {%s};' % t[0]
    ext += r'\node[left,inner sep=3pt,font=\footnotesize] at (-0.4,1.1) {%s};' % t[2]
    return solenoid(L, ends=None, comp=(1.8, 0, 90), extra=ext)


def card(L, pts=True):
    """俯視圖：豎直導線（電流向上）穿過水平卡紙，A、B、C、D 四點。"""
    b = PIC + r'\draw[line width=0.9pt] (-2.6,-2.0) rectangle (2.6,2.0);'
    b += wsym(0, 0, 'o')
    if pts:
        for (x, y, lab, pos) in ((0, 1.2, 'A', 'above'), (1.2, 0, 'B', 'right'), (0, -1.2, 'C', 'below'), (-1.2, 0, 'D', 'left')):
            b += r'\fill (%.2f,%.2f) circle (1.7pt); \node[%s,inner sep=3pt] at (%.2f,%.2f) {%s};' % (x, y, pos, x, y, lab)
    b += north(2.2, 0.6, L)
    b += r'\node[below right,inner sep=3pt,font=\footnotesize] at (-2.6,2.0) {%s};' % ('俯視圖' if L == 'zh' else 'top view')
    return b + END


# x1 易：鐵屑不能顯示的
mc(1,
   r'把鐵屑撒在一塊放在棒磁鐵上的卡紙上，輕敲卡紙，鐵屑排成一定的圖樣。這個圖樣不能顯示以下哪一項？',
   r'Iron filings are sprinkled on a card placed over a bar magnet and the card is tapped gently. The filings form a pattern. Which of the following can the pattern NOT show?',
   ('磁場的方向', 'the direction of the magnetic field'),
   [('磁場線的形狀', 'the shape of the field lines'), ('磁場較強的位置', 'where the field is stronger'), ('磁極的位置', 'the positions of the poles')],
   r'鐵屑被磁化成小磁針並沿磁場線排列，所以能顯示磁場線的形狀；鐵屑密集處磁場較強，兩極附近最密。但每粒鐵屑沒有固定的 N、S 極，不能顯示磁場方向，要用小磁針才可得知方向。',
   r'The filings become tiny magnets lined up along the field lines, so they show the shape of the lines; they crowd where the field is strong, most densely near the poles. But a filing has no fixed N and S ends, so the pattern cannot show the direction; a plotting compass is needed for that.')

# x2 易：磁針所指即磁場方向
mc(1,
   r'用小磁針（作圖指南針）描畫磁場線時，某一點的磁場方向是',
   r'When a plotting compass is used to trace field lines, the direction of the magnetic field at a point is',
   ('小磁針的 N 極所指的方向', 'the direction in which the N-pole of the compass points'),
   [('小磁針的 S 極所指的方向', 'the direction in which the S-pole of the compass points'),
    ('與小磁針垂直的方向', 'perpendicular to the compass needle'), ('地理北方', 'geographic north')],
   r'磁場方向的定義就是放在該點的小磁針 N 極所指的方向。S 極指向相反方向；磁場沿磁針方向而非垂直；只有在沒有其他磁場時磁針才指向北方。',
   r'The direction of a magnetic field is defined as the direction in which the N-pole of a small compass placed there points. The S-pole points the opposite way; the field is along the needle, not perpendicular to it; the needle points north only when there is no other field.')

# x3 易：鐵屑圖樣與電流方向
mc(1,
   r'一條豎直長直導線垂直穿過一塊水平卡紙，載有向上的大電流。在卡紙上撒上鐵屑並輕敲，鐵屑排成以導線為中心的同心圓。若把電流反向（大小不變）再輕敲卡紙，鐵屑的圖樣會',
   r'A vertical long straight wire passes through a horizontal card and carries a large upward current. When iron filings are sprinkled on the card and the card is tapped, the filings form concentric circles centred on the wire. If the current is reversed (same magnitude) and the card is tapped again, the pattern of the filings will',
   ('保持不變', 'remain the same'),
   [('變成由導線向外輻射的直線', 'become straight lines radiating out from the wire'),
    ('消失', 'disappear'),
    ('仍是同心圓，但變成越近導線越疏', 'still be concentric circles, but become sparser near the wire')],
   r'電流反向只令磁場方向反轉，磁場線的形狀和各處磁場的強弱都不變。鐵屑只顯示磁場線的形狀和疏密，不能顯示方向，所以圖樣不變；要用小磁針才可看到方向反轉。磁場方向與半徑垂直，不會變成輻射狀；磁場仍然存在，而且越近導線越強。',
   r'Reversing the current only reverses the direction of the field; the shape of the field lines and the field strength at each point are unchanged. Iron filings show only the shape and spacing of the lines, not their direction, so the pattern stays the same; a plotting compass is needed to see the reversal. The field is perpendicular to the radius, so it cannot become radial; the field still exists and is still stronger nearer the wire.')

# x4 易：誤差來源——引線
mc(1,
   r'一名學生把指南針放在一條沿南北方向的長直導線正下方，以指南針的偏轉研究導線的磁場。以下哪一項最可能令結果出現誤差？',
   r'A student places a compass directly below a long straight wire lying north–south and uses its deflection to study the field of the wire. Which of the following is most likely to cause an error in the results?',
   ('連接電源的引線在指南針附近經過', 'the connecting leads to the power supply passing close to the compass'),
   [('導線用銅製造', 'the wire being made of copper'), ('用膠尺量度距離', 'using a plastic ruler to measure distances'), ('實驗室的室溫', 'the room temperature of the laboratory')],
   r'引線也載有電流，會在指南針處產生額外的磁場，令偏轉角不只由該段導線的磁場決定，所以引線應遠離指南針。銅及膠不是磁性物質；室溫對指南針沒有明顯影響。',
   r'The leads also carry the current and produce an extra field at the compass, so the deflection is not due to the field of the wire alone; the leads should be kept away from the compass. Copper and plastic are non-magnetic; room temperature has no noticeable effect on the compass.')

# x5 易：指南針在導線旁同一高度
mc(1,
   r'一條沿南北方向的水平長直導線載有電流。一個水平放置的指南針放在導線的正東面附近，與導線在同一高度。（只考慮地球磁場的水平分量）通電後，指南針會',
   r'A horizontal long straight wire lying north–south carries a current. A horizontal compass is placed near the wire, due east of it and at the same height as the wire. (Consider only the horizontal component of the Earth’s field.) When the current is switched on, the compass will',
   ('不偏轉，因為導線在該處的磁場是豎直的', 'not turn, because the field of the wire there is vertical'),
   [('向東偏轉', 'turn towards the east'), ('向西偏轉', 'turn towards the west'), ('轉至指向導線', 'turn to point towards the wire')],
   r'在導線正東、同一高度的一點，導線的磁場與導線（南北方向）及半徑（東西方向）都垂直，即豎直方向。水平的指南針只受水平方向的磁場影響，所以仍指向北，不會偏轉。這就是實驗要把指南針放在導線正下方（或正上方）的原因：那裏導線的磁場才是水平的東西方向。導線的磁場不會沿半徑指向導線。',
   r'At a point due east of the wire and at the same height, the field of the wire is perpendicular to both the wire (north–south) and the radius (east–west), i.e. vertical. A horizontal compass responds only to horizontal fields, so it still points north and does not turn. This is why the compass is placed directly below (or above) the wire, where the wire’s field is horizontal and east–west. The field of the wire never points along the radius towards the wire.')

# x6 中：tanθ ∝ I
I1, th1, th2 = 2.5, 20, 50
t1, t2 = math.tan(math.radians(th1)), math.tan(math.radians(th2))
I2 = I1 * t2 / t1
Ilin = I1 * th2 / th1
Isin = I1 * math.sin(math.radians(th2)) / math.sin(math.radians(th1))
Iinv = I1 * t1 / t2
mc(2,
   r'一條沿南北方向的長直導線水平放在一個指南針正上方。電流為 2.5 A 時，指南針由北偏轉 $20^\circ$。要使指南針偏轉 $50^\circ$，電流應為多少？（導線位置不變）',
   r'A long straight wire lies north–south horizontally above a compass. With a current of 2.5 A the compass turns $20^\circ$ from north. What current is needed for a deflection of $50^\circ$? (The wire does not move.)',
   '%s A' % sf(I2, 2), ['%s A' % sf(Ilin, 2), '%s A' % sf(Isin, 2), '%s A' % sf(Iinv, 2)],
   r'$\tan\theta=\dfrac{B_w}{B_E}\propto I$：$I=2.5\times\dfrac{\tan50^\circ}{\tan20^\circ}=%s$ A。%s A 是誤以為 $\theta\propto I$；%s A 是用了 $\sin\theta$；%s A 是把比例倒轉。' % (sf(I2, 2), sf(Ilin, 2), sf(Isin, 2), sf(Iinv, 2)),
   r'$\tan\theta=\dfrac{B_w}{B_E}\propto I$: $I=2.5\times\dfrac{\tan50^\circ}{\tan20^\circ}=%s$ A. %s A wrongly assumes $\theta\propto I$; %s A uses $\sin\theta$; %s A inverts the ratio.' % (sf(I2, 2), sf(Ilin, 2), sf(Isin, 2), sf(Iinv, 2)),
   sort=True)

# x7 中：螺線管內指南針偏轉 45°，求地磁場
n, I = 400, 0.070
BE = MU0 * n * I
mc(2,
   r'一個每米 400 匝的長螺線管的軸沿東西方向水平放置，一個指南針放在管內中央（如圖為俯視圖，線圈上面的部分以實線表示，下面的部分以虛線表示）。螺線管的電流為 70 mA 時，指南針由北偏轉 $45^\circ$。該處地球磁場的水平分量是多少？' + MU_ZH,
   r'A long solenoid with 400 turns per metre lies horizontally with its axis east–west, and a compass is placed at the centre inside it (see the figure, a top view; the upper part of the windings is drawn with solid lines and the lower part with dashed lines). When the current is 70 mA, the compass turns $45^\circ$ from north. What is the horizontal component of the Earth’s field there? ' + MU_EN,
   BT(BE, 2), [BT(BE * math.sin(math.radians(45)), 2), BT(BE / math.cos(math.radians(45)), 2), BT(MU0 * n * 70, 2)],
   r'偏轉 $45^\circ$ 時 $\tan45^\circ=1$，$B_E=B_s=\mu_0nI=(4\pi\times10^{-7})(400)(0.070)=%s$ T。$%s$ T 是乘以 $\sin45^\circ$；$%s$ T 是除以 $\cos45^\circ$；$%s$ T 是沒有把 mA 換成 A。' % (sci(BE, 2), sci(BE * math.sin(math.radians(45)), 2), sci(BE / math.cos(math.radians(45)), 2), sci(MU0 * n * 70, 2)),
   r'At $45^\circ$, $\tan45^\circ=1$, so $B_E=B_s=\mu_0nI=(4\pi\times10^{-7})(400)(0.070)=%s$ T. $%s$ T multiplies by $\sin45^\circ$; $%s$ T divides by $\cos45^\circ$; $%s$ T does not convert mA to A.' % (sci(BE, 2), sci(BE * math.sin(math.radians(45)), 2), sci(BE / math.cos(math.radians(45)), 2), sci(MU0 * n * 70, 2)),
   sort=True, **figs(sol_compass))

# x8 中：tanθ–I 線圖的斜率求地磁場
slope, n = 12.5, 400
BE = MU0 * n / slope
mc(2,
   r'一個每米 400 匝的長螺線管的軸沿東西方向，指南針放在管內中央。一名學生繪畫指南針偏轉角的正切 $\tan\theta$ 對電流 $I$ 的線圖，得到一條經過原點、斜率為 12.5 A$^{-1}$ 的直線。該處地球磁場的水平分量是多少？' + MU_ZH,
   r'A long solenoid with 400 turns per metre has its axis east–west, with a compass at the centre inside. A student plots $\tan\theta$ of the deflection against the current $I$ and obtains a straight line through the origin with slope 12.5 A$^{-1}$. What is the horizontal component of the Earth’s field there? ' + MU_EN,
   BT(BE, 2), [BT(MU0 * n * slope, 2), BT(slope / (MU0 * n), 2), BT(MU0 / slope, 2)],
   r'$\tan\theta=\dfrac{\mu_0nI}{B_E}$，斜率 $=\dfrac{\mu_0n}{B_E}$：$B_E=\dfrac{(4\pi\times10^{-7})(400)}{12.5}=%s$ T。$%s$ T 是乘以斜率；$%s$ 是把式子倒轉；$%s$ T 是漏了 $n$。' % (sci(BE, 2), sci(MU0 * n * slope, 2), sci(slope / (MU0 * n), 2), sci(MU0 / slope, 2)),
   r'$\tan\theta=\dfrac{\mu_0nI}{B_E}$, so slope $=\dfrac{\mu_0n}{B_E}$: $B_E=\dfrac{(4\pi\times10^{-7})(400)}{12.5}=%s$ T. $%s$ T multiplies by the slope; $%s$ inverts the expression; $%s$ T omits $n$.' % (sci(BE, 2), sci(MU0 * n * slope, 2), sci(slope / (MU0 * n), 2), sci(MU0 / slope, 2)),
   sort=True)

# x9 中：誤差判斷題
c, w = sts('12', '1', '2', '123')
mc(2,
   r'在用指南針偏轉研究導線磁場的實驗中，以下哪些陳述是正確的？\\(1) 偏轉角接近 $0^\circ$ 或接近 $90^\circ$ 時，$\tan\theta$ 的百分誤差較大。\\(2) 把電流反向，取兩次偏轉角的平均值，可以減少因指南針刻度零點不準所引起的誤差。\\(3) 在鋼製實驗桌上做實驗不會影響結果，因為鋼桌不載電流。',
   r'In an experiment using compass deflection to study the field of a wire, which of the following statements is/are correct?\\(1) When the deflection is close to $0^\circ$ or close to $90^\circ$, the percentage error in $\tan\theta$ is larger.\\(2) Reversing the current and averaging the two deflections reduces the error due to an inaccurate zero on the compass scale.\\(3) Doing the experiment on a steel bench does not affect the results, because the bench carries no current.',
   c, w,
   r'(1) 正確：$\theta$ 很小時同一讀數誤差佔 $\theta$ 的百分比大；接近 $90^\circ$ 時 $\tan\theta$ 變化極快，一點讀數誤差會令 $\tan\theta$ 大變。所以偏轉角最好在 $45^\circ$ 左右。(2) 正確：零點誤差在兩邊一加一減，平均後抵消。(3) 錯誤：鋼會被磁化，改變指南針處的磁場。',
   r'(1) Correct: for small $\theta$ a given reading error is a large percentage of $\theta$; near $90^\circ$, $\tan\theta$ changes very rapidly, so a small reading error changes $\tan\theta$ greatly. Deflections near $45^\circ$ are best. (2) Correct: a zero error adds on one side and subtracts on the other, cancelling in the average. (3) Incorrect: steel is magnetised and changes the field at the compass.')

# x10 中：高度改變後的偏轉角
th1, r1, r2 = 60, 2.0, 6.0
th2 = math.degrees(math.atan(math.tan(math.radians(th1)) * r1 / r2))
mc(2,
   r'一條沿南北方向的長直導線在指南針正上方 2.0 cm 處，指南針由北偏轉 $60^\circ$。把導線升高至指南針正上方 6.0 cm 處（電流不變），指南針的偏轉角約為',
   r'A long straight wire lying north–south is 2.0 cm directly above a compass, which turns $60^\circ$ from north. The wire is raised to 6.0 cm above the compass (same current). The deflection is now about',
   r'$%s^\circ$' % sf(th2, 2), [r'$%s^\circ$' % sf(th1 / 3, 2), r'$%s^\circ$' % sf(math.degrees(math.atan(math.tan(math.radians(th1)) / 9)), 2), r'$45^\circ$'],
   r'$\tan\theta\propto B_w\propto\dfrac{1}{r}$：$\tan\theta=\dfrac{\tan60^\circ}{3}=%s$，$\theta=%s^\circ$。$20^\circ$ 是誤以為 $\theta\propto\dfrac{1}{r}$；$%s^\circ$ 是誤用 $B\propto\dfrac{1}{r^2}$；$45^\circ$ 是 $B_w=B_E$ 的情況。' % (sf(math.tan(math.radians(th2)), 3), sf(th2, 2), sf(math.degrees(math.atan(math.tan(math.radians(th1)) / 9)), 2)),
   r'$\tan\theta\propto B_w\propto\dfrac{1}{r}$: $\tan\theta=\dfrac{\tan60^\circ}{3}=%s$, $\theta=%s^\circ$. $20^\circ$ wrongly assumes $\theta\propto\dfrac{1}{r}$; $%s^\circ$ wrongly uses $B\propto\dfrac{1}{r^2}$; $45^\circ$ would mean $B_w=B_E$.' % (sf(math.tan(math.radians(th2)), 3), sf(th2, 2), sf(math.degrees(math.atan(math.tan(math.radians(th1)) / 9)), 2)),
   sort=True)

# x11 中：中性點求地磁場
I, r = 4.0, 0.022
BE = K * I / r
mc(2,
   r'一條豎直長直導線穿過水平卡紙，載有 4.0 A 的電流。一名學生用小磁針在卡紙上尋找中性點（小磁針不指向任何固定方向的一點），發現它在導線旁 2.2 cm 處。該處地球磁場的水平分量是多少？' + MU_ZH,
   r'A vertical long straight wire passes through a horizontal card and carries a current of 4.0 A. Using a plotting compass, a student finds the neutral point on the card (where the compass does not settle in any fixed direction) 2.2 cm from the wire. What is the horizontal component of the Earth’s field there? ' + MU_EN,
   BT(BE, 2), [BT(2 * BE, 2), BT(BE / 2, 2), BT(K * I / 2.2, 2)],
   r'在中性點，導線的磁場與地磁場水平分量大小相等、方向相反：$B_E=\dfrac{\mu_0(4.0)}{2\pi(0.022)}=%s$ T。$%s$ T 是誤用 $\dfrac{\mu_0I}{\pi r}$；$%s$ T 是誤用 $\dfrac{\mu_0I}{4\pi r}$；$%s$ T 是把 2.2 cm 當作 2.2 m。' % (sci(BE, 2), sci(2 * BE, 2), sci(BE / 2, 2), sci(K * I / 2.2, 2)),
   r'At the neutral point the field of the wire is equal and opposite to the horizontal component of the Earth’s field: $B_E=\dfrac{\mu_0(4.0)}{2\pi(0.022)}=%s$ T. $%s$ T wrongly uses $\dfrac{\mu_0I}{\pi r}$; $%s$ T wrongly uses $\dfrac{\mu_0I}{4\pi r}$; $%s$ T takes 2.2 cm as 2.2 m.' % (sci(BE, 2), sci(2 * BE, 2), sci(BE / 2, 2), sci(K * I / 2.2, 2)),
   sort=True)

# x12 中：螺線管外的磁場圖樣
mc(2,
   r'一名學生用小磁針在一個載電流的螺線管周圍逐點描畫磁場線（螺線管的磁場遠強於地磁場）。所得的管外磁場圖樣',
   r'A student uses a plotting compass to trace, point by point, the field lines around a current-carrying solenoid (the solenoid’s field is much stronger than the Earth’s). The field pattern outside the solenoid',
   ('與棒磁鐵的磁場圖樣相似', 'is similar to that of a bar magnet'),
   [('是以螺線管為中心的同心圓', 'consists of concentric circles centred on the solenoid'),
    ('是遍佈管外、互相平行的直線', 'consists of parallel straight lines everywhere outside'),
    ('不存在，因為磁場只在管內', 'does not exist, because the field is only inside')],
   r'螺線管的磁場圖樣與棒磁鐵相似：磁場線由一端（N 極）出來，繞到另一端（S 極）。同心圓是長直導線的圖樣；平行直線是管內中央的均勻磁場；管外仍有磁場，只是較弱。',
   r'A solenoid’s field resembles that of a bar magnet: lines leave one end (N-pole) and loop round to the other end (S-pole). Concentric circles belong to a long straight wire; parallel lines describe the uniform field inside; there is a (weaker) field outside.')

# x13 中：磁針要細小
mc(2,
   r'描畫磁場線所用的小磁針應盡量細小，主要原因是',
   r'The plotting compass used to trace field lines should be as small as possible, mainly because',
   ('細小的磁針可以準確顯示某一點的磁場方向', 'a small compass shows the field direction at a single point accurately'),
   [('細小的磁針不受地磁場影響', 'a small compass is not affected by the Earth’s field'),
    ('細小的磁針不會改變電流', 'a small compass does not change the current'),
    ('細小的磁針不會被磁化', 'a small compass does not become magnetised')],
   r'磁場方向逐點不同；大磁針跨越的範圍大，指向只代表一個區域的平均方向，描出的磁場線不準。磁針大小與是否受地磁場影響無關；磁針本身就是磁鐵；它不影響電路的電流。',
   r'The field direction varies from point to point; a large needle spans a region and only shows an average direction, so the traced lines are inaccurate. Size does not stop the Earth’s field acting; the needle is itself a magnet; it does not affect the current.')

# x14 難：逆向求地磁場
I, h, th = 3.0, 0.015, 50
Bw = K * I / h
BE = Bw / math.tan(math.radians(th))
mc(3,
   r'一條載有 3.0 A 電流的長直導線沿南北方向水平放在指南針正上方 1.5 cm 處（如圖），指南針由北偏轉 $50^\circ$。該處地球磁場的水平分量是多少？' + MU_ZH,
   r'A long straight wire carrying 3.0 A lies north–south horizontally 1.5 cm directly above a compass (see the figure), which turns $50^\circ$ from north. What is the horizontal component of the Earth’s field there? ' + MU_EN,
   BT(BE, 2), [BT(Bw * math.tan(math.radians(th)), 2), BT(Bw, 2), BT(Bw / math.sin(math.radians(th)), 2)],
   r'$B_w=\dfrac{\mu_0(3.0)}{2\pi(0.015)}=%s$ T；$\tan50^\circ=\dfrac{B_w}{B_E}$，$B_E=\dfrac{%s}{\tan50^\circ}=%s$ T。$%s$ T 是乘以 $\tan50^\circ$；$%s$ T 是導線的磁場；$%s$ T 是除以 $\sin50^\circ$。' % (sci(Bw, 2), sci(Bw, 2), sci(BE, 2), sci(Bw * math.tan(math.radians(th)), 2), sci(Bw, 2), sci(Bw / math.sin(math.radians(th)), 2)),
   r'$B_w=\dfrac{\mu_0(3.0)}{2\pi(0.015)}=%s$ T; $\tan50^\circ=\dfrac{B_w}{B_E}$, $B_E=\dfrac{%s}{\tan50^\circ}=%s$ T. $%s$ T multiplies by $\tan50^\circ$; $%s$ T is the field of the wire; $%s$ T divides by $\sin50^\circ$.' % (sci(Bw, 2), sci(Bw, 2), sci(BE, 2), sci(Bw * math.tan(math.radians(th)), 2), sci(Bw, 2), sci(Bw / math.sin(math.radians(th)), 2)),
   sort=True, **figs(wire_over, hlab='1.5 cm'))

# x15 難：tanθ–I 線圖判斷題
c, w = sts('12', '1', '13', '123')
mc(3,
   r'一條沿南北方向的長直導線水平放在指南針正上方距離 $r$ 處。一名學生改變電流 $I$，記下偏轉角 $\theta$。地球磁場的水平分量為 $B_E$。以下哪些陳述是正確的？\\(1) $\tan\theta$ 對 $I$ 的線圖是一條經過原點的直線。\\(2) 該線圖的斜率為 $\dfrac{\mu_0}{2\pi rB_E}$。\\(3) 若在地磁場水平分量較大的地方做同一實驗，斜率會較大。',
   r'A long straight wire lying north–south is a distance $r$ directly above a compass. A student varies the current $I$ and records the deflection $\theta$. The horizontal component of the Earth’s field is $B_E$. Which of the following statements is/are correct?\\(1) The graph of $\tan\theta$ against $I$ is a straight line through the origin.\\(2) The slope of this graph is $\dfrac{\mu_0}{2\pi rB_E}$.\\(3) If the same experiment is done where the horizontal component of the Earth’s field is larger, the slope is larger.',
   c, w,
   r'$\tan\theta=\dfrac{B_w}{B_E}=\dfrac{\mu_0I}{2\pi rB_E}$。(1) 正確：$\tan\theta\propto I$。(2) 正確。(3) 錯誤：$B_E$ 較大時斜率較小。',
   r'$\tan\theta=\dfrac{B_w}{B_E}=\dfrac{\mu_0I}{2\pi rB_E}$. (1) Correct: $\tan\theta\propto I$. (2) Correct. (3) Incorrect: a larger $B_E$ gives a smaller slope.')

# x16 難：電流反向取平均偏轉角
BE, n, a1, a2 = 4.0e-5, 600, 52, 48
avg = (a1 + a2) / 2
Ic = BE * math.tan(math.radians(avg)) / (MU0 * n)
f = lambda a: '%s mA' % sf(BE * a / (MU0 * n) * 1e3, 2)
mc(3,
   r'一個每米 600 匝的長螺線管的軸沿東西方向，指南針放在管內中央。通電後指南針向一邊偏轉 $52^\circ$；把電流反向（大小不變），指南針向另一邊偏轉 $48^\circ$。地球磁場的水平分量為 $4.0\times10^{-5}$ T。螺線管中的電流最可能是' + MU_ZH,
   r'A long solenoid with 600 turns per metre has its axis east–west, with a compass at the centre inside. With the current on, the compass turns $52^\circ$ to one side; with the current reversed (same magnitude) it turns $48^\circ$ to the other side. The horizontal component of the Earth’s field is $4.0\times10^{-5}$ T. The current in the solenoid is most likely ' + MU_EN,
   f(math.tan(math.radians(avg))), [f(math.tan(math.radians(a1))), f(math.tan(math.radians(a2))), f(math.sin(math.radians(avg)))],
   r'兩邊偏轉不等，是因為指南針的零點或螺線管的方向不準，取平均值 $50^\circ$：$I=\dfrac{B_E\tan50^\circ}{\mu_0n}=%s$。%s 及 %s 只用了其中一個讀數；%s 是用了 $\sin50^\circ$。' % (f(math.tan(math.radians(avg))), f(math.tan(math.radians(a1))), f(math.tan(math.radians(a2))), f(math.sin(math.radians(avg)))),
   r'The unequal deflections come from an inaccurate compass zero or solenoid alignment, so take the mean $50^\circ$: $I=\dfrac{B_E\tan50^\circ}{\mu_0n}=%s$. %s and %s use only one reading; %s uses $\sin50^\circ$.' % (f(math.tan(math.radians(avg))), f(math.tan(math.radians(a1))), f(math.tan(math.radians(a2))), f(math.sin(math.radians(avg)))),
   sort=True)

# =====================================================================
# 量度及研究磁場的實驗 SQ（10）
# =====================================================================

# y1 易：鐵屑及小磁針
va = Bvec((0, 0, 1), (0, 0.01))
assert va[0] < 0
sq(1,
   r'一條豎直長直導線垂直穿過一塊水平卡紙，載有向上的大電流。圖為俯視圖，A、B、C 和 D 是卡紙上與導線距離相等的四點。（忽略地球磁場）',
   r'A vertical long straight wire passes through a horizontal card and carries a large upward current. The figure is a top view; A, B, C and D are four points on the card at equal distances from the wire. (Ignore the Earth’s field.)',
   [P(1, 2, r'在卡紙上撒上鐵屑。描述鐵屑的圖樣。', r'Iron filings are sprinkled on the card. Describe the pattern of the filings.',
      r'以導線為中心的同心圓，越近導線越密 \quad 1', r'Concentric circles centred on the wire, denser near the wire \quad 1', '1'),
    P(1, 2, r'為何要輕敲卡紙？', r'Why is the card tapped gently?',
      r'減少鐵屑與卡紙之間的摩擦，讓鐵屑轉動至沿磁場排列 \quad 1', r'To reduce friction between the filings and the card so that they can turn and line up with the field \quad 1', '1'),
    P(2, 3, r'把一個小磁針放在 A 點。它的 N 極指向哪方？用 B 點的小磁針說明磁場方向的規律。', r'A plotting compass is placed at A. In which direction does its N-pole point? Use the compass at B to describe the pattern of the field direction.',
      r'由上俯視，向上電流的磁場為逆時針方向；在 A 點 N 極指向西（向左） \quad 1\\在 B 點 N 極指向北（向上），各點磁場沿圓周逆時針方向 \quad 1',
      r'Seen from above, the field of an upward current is anticlockwise; at A the N-pole points west (left) \quad 1\\At B it points north (up); the field is along the circles in the anticlockwise sense \quad 1', '2')],
   **figs(card))

# y2 易：tanθ 與 I
Is = [1.0, 2.0, 3.0, 4.0]
ths = [math.degrees(math.atan(0.30 * x)) for x in Is]
th6 = math.degrees(math.atan(1.5))
y2t = [sf(math.tan(math.radians(float('%.1f' % t))), 3) for t in ths]
sq(1,
   r'一條沿南北方向的長直導線水平放在指南針正上方。一名學生改變電流 $I$，記下指南針由北偏轉的角度 $\theta$，結果如下表。',
   r'A long straight wire lying north–south is placed horizontally above a compass. A student varies the current $I$ and records the angle $\theta$ through which the compass turns from north. The results are shown in the table.',
   [P(2, 3, r'計算各組的 $\tan\theta$，並說明 $\tan\theta$ 與 $I$ 的關係。', r'Calculate $\tan\theta$ for each set and state the relationship between $\tan\theta$ and $I$.',
      r'$\tan\theta$：%s（約為 0.30、0.60、0.90、1.2） \quad 1\\$\tan\theta\propto I$ \quad 1' % '、'.join(y2t), r'$\tan\theta$: %s (about 0.30, 0.60, 0.90, 1.2) \quad 1\\$\tan\theta\propto I$ \quad 1' % ', '.join(y2t), '2'),
    P(1, 2, r'預測電流為 5.0 A 時的偏轉角。', r'Predict the deflection when the current is 5.0 A.',
      r'$\tan\theta=1.50$，$\theta=%s^\circ$ \quad 1' % sf(th6, 3), r'$\tan\theta=1.50$, $\theta=%s^\circ$ \quad 1' % sf(th6, 3), '1'),
    P(1, 2, r'為何 $\theta$ 與 $I$ 不成正比？', r'Why is $\theta$ not proportional to $I$?',
      r'指南針指向合磁場的方向；導線的磁場與地磁場垂直，$\tan\theta=\dfrac{B_w}{B_E}$，所以是 $\tan\theta$（不是 $\theta$）與 $B_w$ 及 $I$ 成正比 \quad 1',
      r'The compass points along the resultant field; the wire’s field is perpendicular to the Earth’s, so $\tan\theta=\dfrac{B_w}{B_E}$: it is $\tan\theta$ (not $\theta$) that is proportional to $B_w$ and $I$ \quad 1', '1')],
   fig=tableh('zh', [(r'$I$ / A', ['%.1f' % x for x in Is]), (r'$\theta$ / $^\circ$', ['%.1f' % x for x in ths])], 1.6, 1.3))

# y3 易：用小磁針描畫磁場線
sq(1,
   r'一名學生要在一張放在螺線管上的白紙上，用小磁針描畫螺線管周圍的磁場線。',
   r'A student wants to trace the field lines around a solenoid on a sheet of paper placed over it, using a plotting compass.',
   [P(2, 3, r'描述怎樣用小磁針描畫一條磁場線。', r'Describe how to trace one field line with the plotting compass.',
      r'把小磁針放在螺線管一端附近，在磁針 N 極的一端點上一點 \quad 1\\把磁針移前，使其 S 極對準剛才的點，再在 N 極一端點上一點；重複，把各點連成平滑曲線並加箭咀 \quad 1',
      r'Place the compass near one end of the solenoid and mark a dot at the N-pole end of the needle \quad 1\\Move the compass so that its S-pole end is over the dot, mark the new N-pole position; repeat and join the dots with a smooth curve with arrows \quad 1', '2'),
    P(1, 2, r'在離螺線管較遠的某處，小磁針不指向任何固定方向。解釋原因。', r'At a place further from the solenoid, the compass does not settle in any fixed direction. Explain why.',
      r'該處螺線管的磁場與地磁場大小相等、方向相反，合磁場為零（中性點） \quad 1',
      r'There the solenoid’s field is equal and opposite to the Earth’s field, so the resultant is zero (a neutral point) \quad 1', '1'),
    P(1, 2, r'寫出一個預防措施。', r'State one precaution.',
      r'把鐵器及其他磁鐵移離實驗桌 \quad 1', r'Keep iron objects and other magnets away from the bench \quad 1', '1')])

# y4 中：螺線管內指南針，tanθ–I 數據
n = 800
BE0 = 3.6e-5
Is = [0.020, 0.035, 0.050, 0.065, 0.110]
ths = ['%.1f' % math.degrees(math.atan(MU0 * n * x / BE0)) for x in Is]
tans = [math.tan(math.radians(float(t))) for t in ths]
slope = sum(t / x for t, x in zip(tans, Is)) / len(Is)
BE = MU0 * n / slope
sq(2,
   r'一個每米 800 匝的長螺線管的軸沿東西方向，指南針放在管內中央。一名學生改變電流 $I$，記下指南針由北偏轉的角度 $\theta$，結果如下表。' + MU_ZH,
   r'A long solenoid with 800 turns per metre has its axis east–west, with a compass at the centre inside it. A student varies the current $I$ and records the deflection $\theta$ from north. The results are shown in the table. ' + MU_EN,
   [P(2, 3, r'計算各組的 $\dfrac{\tan\theta}{I}$，並由此說明管內磁場與電流的關係。', r'Calculate $\dfrac{\tan\theta}{I}$ for each set and hence state how the field inside depends on the current.',
      r'$\dfrac{\tan\theta}{I}$（A$^{-1}$）：%s \quad 1\\大致不變，$\tan\theta\propto I$，即管內磁場 $B_s\propto I$ \quad 1' % '、'.join(sf(t / x, 3) for t, x in zip(tans, Is)),
      r'$\dfrac{\tan\theta}{I}$ (A$^{-1}$): %s \quad 1\\Roughly constant, so $\tan\theta\propto I$, i.e. the field inside $B_s\propto I$ \quad 1' % ', '.join(sf(t / x, 3) for t, x in zip(tans, Is)), '2'),
    P(2, 3, r'用 $\dfrac{\tan\theta}{I}$ 的平均值求地球磁場的水平分量。', r'Use the mean value of $\dfrac{\tan\theta}{I}$ to find the horizontal component of the Earth’s field.',
      r'$\tan\theta=\dfrac{\mu_0nI}{B_E}$，平均值 $%s$ A$^{-1}=\dfrac{\mu_0n}{B_E}$ \quad 1M\\$B_E=%s$ T \quad 1A' % (sf(slope, 3), sci(BE, 3)),
      r'$\tan\theta=\dfrac{\mu_0nI}{B_E}$, mean $%s$ A$^{-1}=\dfrac{\mu_0n}{B_E}$ \quad 1M\\$B_E=%s$ T \quad 1A' % (sf(slope, 3), sci(BE, 3)), '1M+1A'),
    P(1, 2, r'哪一組數據最不可靠？解釋你的答案。', r'Which set of data is the least reliable? Explain your answer.',
      r'$I=0.110$ A：$\theta$ 接近 $90^\circ$，$\tan\theta$ 變化很快，一點讀數誤差會令 $\tan\theta$ 有很大誤差 \quad 1',
      r'$I=0.110$ A: $\theta$ is close to $90^\circ$, where $\tan\theta$ changes rapidly, so a small reading error gives a large error in $\tan\theta$ \quad 1', '1')],
   fig=tableh('zh', [(r'$I$ / mA', ['%d' % round(x * 1000) for x in Is]), (r'$\theta$ / $^\circ$', ths)], 1.6, 1.3))

# y5 中：設計實驗研究 B 與 r
sq(2,
   r'一名學生要用一個指南針、一條長直導線、一個直流電源、一個安培計、一個變阻器及一把米尺，研究長直導線的磁場 $B$ 與距離 $r$ 的關係（如圖）。',
   r'A student wants to investigate how the field $B$ of a long straight wire depends on the distance $r$, using a compass, a long straight wire, a d.c. supply, an ammeter, a rheostat and a metre rule (see the figure).',
   [P(3, 5, r'描述實驗步驟。', r'Describe the procedure.',
      r'通電前把導線沿南北方向水平放在指南針正上方，即與指南針的指針平行 \quad 1\\把導線放在高度 $r$（用米尺量度），通電並用變阻器調節電流至某定值，記下偏轉角 $\theta$ \quad 1\\改變 $r$，保持電流不變，重複量度 \quad 1',
      r'Before switching on, lay the wire horizontally north–south directly above the compass, parallel to the needle \quad 1\\Set the wire at height $r$ (measured with the metre rule), switch on, adjust the rheostat to a fixed current and record the deflection $\theta$ \quad 1\\Repeat for other values of $r$, keeping the current constant \quad 1', '3'),
    P(1, 2, r'應繪畫哪一個線圖？預期結果是甚麼？', r'Which graph should be plotted? What result is expected?',
      r'$\tan\theta$ 對 $\dfrac{1}{r}$，預期為經過原點的直線 \quad 1', r'$\tan\theta$ against $\dfrac{1}{r}$; a straight line through the origin is expected \quad 1', '1'),
    P(1, 2, r'寫出一個可以提高準確度的方法。', r'State one way to improve the accuracy.',
      r'把電流反向，取兩邊偏轉角的平均值（或選用使偏轉角約為 $45^\circ$ 的電流、移開附近的鐵器） \quad 1',
      r'Reverse the current and average the two deflections (or choose a current giving deflections near $45^\circ$, or remove nearby iron) \quad 1', '1')],
   **figs(wire_over, hlab='$r$'))

# y6 中：tanθ–1/r 線圖求電流
slope, BE = 2.0 / 100, 4.0e-5
I = slope * BE / K
sq(2,
   r'在研究長直導線磁場的實驗中，一名學生把導線沿南北方向放在指南針正上方不同的高度 $r$，電流保持不變，並繪畫 $\tan\theta$ 對 $\dfrac{1}{r}$ 的線圖（如下圖），$\theta$ 為指南針的偏轉角。地球磁場的水平分量為 $4.0\times10^{-5}$ T。' + MU_ZH,
   r'In an experiment on the field of a long straight wire, a student places the wire north–south at different heights $r$ directly above a compass, keeping the current constant, and plots $\tan\theta$ against $\dfrac{1}{r}$ (see the graph), where $\theta$ is the deflection. The horizontal component of the Earth’s field is $4.0\times10^{-5}$ T. ' + MU_EN,
   [P(1, 2, r'這個線圖怎樣支持 $B\propto\dfrac{1}{r}$？', r'How does the graph support $B\propto\dfrac{1}{r}$?',
      r'線圖是經過原點的直線，$\tan\theta\propto\dfrac{1}{r}$；而 $B=B_E\tan\theta$，所以 $B\propto\dfrac{1}{r}$ \quad 1',
      r'It is a straight line through the origin, so $\tan\theta\propto\dfrac{1}{r}$; since $B=B_E\tan\theta$, $B\propto\dfrac{1}{r}$ \quad 1', '1'),
    P(1, 2, r'求線圖的斜率。', r'Find the slope of the graph.',
      r'斜率 $=\dfrac{2.0}{100}=%s$ m \quad 1A' % sf(slope, 2), r'Slope $=\dfrac{2.0}{100}=%s$ m \quad 1A' % sf(slope, 2), '1A'),
    P(2, 3, r'求導線中的電流。', r'Find the current in the wire.',
      r'$\tan\theta=\dfrac{\mu_0I}{2\pi B_E}\cdot\dfrac{1}{r}$，斜率 $=\dfrac{\mu_0I}{2\pi B_E}$ \quad 1M\\$I=\dfrac{2\pi(4.0\times10^{-5})(0.020)}{4\pi\times10^{-7}}=%s$ A \quad 1A' % sf(I, 2),
      r'$\tan\theta=\dfrac{\mu_0I}{2\pi B_E}\cdot\dfrac{1}{r}$, slope $=\dfrac{\mu_0I}{2\pi B_E}$ \quad 1M\\$I=\dfrac{2\pi(4.0\times10^{-5})(0.020)}{4\pi\times10^{-7}}=%s$ A \quad 1A' % sf(I, 2), '1M+1A')],
   **figs(lambda L: graph(L, r'$\dfrac{1}{r}$ / m$^{-1}$', r'$\tan\theta$', 100, 2.0, 10, 10, 2, 2, line=((0, 0), (100, 2.0)),
                          pts=[(25, 0.51), (40, 0.79), (50, 1.01), (67, 1.33), (80, 1.61)], s=0.5)))

# y7 中：兩邊偏轉不等
BE, r, a1, a2 = 3.8e-5, 0.03, 41, 33
avg = (a1 + a2) / 2
Bw = BE * math.tan(math.radians(avg))
I = Bw * r / K
sq(2,
   r'一條長直導線沿南北方向水平放在指南針正上方 3.0 cm 處。通電後指南針向東偏轉 $41^\circ$；把電流反向（大小不變）後，指南針向西偏轉 $33^\circ$。地球磁場的水平分量為 $3.8\times10^{-5}$ T。' + MU_ZH,
   r'A long straight wire lies north–south horizontally 3.0 cm directly above a compass. With the current on, the compass turns $41^\circ$ towards the east; with the current reversed (same magnitude), it turns $33^\circ$ towards the west. The horizontal component of the Earth’s field is $3.8\times10^{-5}$ T. ' + MU_EN,
   [P(1, 2, r'理論上兩次偏轉角應相等。提出一個令兩者不等的原因。', r'In theory the two deflections should be equal. Suggest one reason why they are not.',
      r'導線沒有準確沿南北方向放置（或指南針刻度的零點不準、附近有鐵器） \quad 1',
      r'The wire is not exactly north–south (or the compass scale zero is inaccurate, or there is iron nearby) \quad 1', '1'),
    P(1, 2, r'應怎樣處理這兩個讀數？', r'How should the two readings be used?',
      r'取平均值 $%s^\circ$ \quad 1' % sf(avg, 2), r'Take the mean, $%s^\circ$ \quad 1' % sf(avg, 2), '1'),
    P(2, 3, r'求導線中的電流。', r'Find the current in the wire.',
      r'$B_w=B_E\tan%s^\circ=%s$ T \quad 1M\\$I=\dfrac{2\pi(0.03)B_w}{\mu_0}=%s$ A \quad 1A' % (sf(avg, 2), sci(Bw, 3), sf(I, 3)),
      r'$B_w=B_E\tan%s^\circ=%s$ T \quad 1M\\$I=\dfrac{2\pi(0.03)B_w}{\mu_0}=%s$ A \quad 1A' % (sf(avg, 2), sci(Bw, 3), sf(I, 3)), '1M+1A')])

# y8 中：中性點實驗
I, r = 7.0, 0.038
BE = K * I / r
vE = Bvec((0, 0, -I), (r, 0))
assert vE[1] < 0
sq(2,
   r'一條豎直長直導線穿過水平卡紙，載有 7.0 A 向下的電流。一名學生用小磁針在卡紙上尋找中性點（合磁場為零的點）。地球磁場的水平分量指向北。' + MU_ZH,
   r'A vertical long straight wire passes through a horizontal card and carries a downward current of 7.0 A. A student uses a plotting compass to look for the neutral point (where the resultant field is zero) on the card. The horizontal component of the Earth’s field points north. ' + MU_EN,
   [P(1, 2, r'中性點在導線的哪一方？解釋你的答案。', r'On which side of the wire is the neutral point? Explain your answer.',
      r'東面：由上俯視，向下電流的磁場為順時針方向，在導線東面指向南，與地磁場相反 \quad 1',
      r'East: seen from above, the field of a downward current is clockwise, pointing south on the east side of the wire, opposite to the Earth’s field \quad 1', '1'),
    P(2, 3, r'中性點與導線相距 3.8 cm。求地球磁場的水平分量。', r'The neutral point is 3.8 cm from the wire. Find the horizontal component of the Earth’s field.',
      r'$B_E=\dfrac{\mu_0I}{2\pi r}=\dfrac{(4\pi\times10^{-7})(7.0)}{2\pi(0.038)}$ \quad 1M\\$=%s$ T \quad 1A' % sci(BE, 2),
      r'$B_E=\dfrac{\mu_0I}{2\pi r}=\dfrac{(4\pi\times10^{-7})(7.0)}{2\pi(0.038)}$ \quad 1M\\$=%s$ T \quad 1A' % sci(BE, 2), '1M+1A'),
    P(1, 2, r'若電流增至 10 A，預測中性點與導線的距離。', r'If the current is increased to 10 A, predict the distance of the neutral point from the wire.',
      r'$r\propto I$：$3.8\times\dfrac{10}{7.0}=%s$ cm \quad 1' % sf(3.8 * 10 / 7.0, 2), r'$r\propto I$: $3.8\times\dfrac{10}{7.0}=%s$ cm \quad 1' % sf(3.8 * 10 / 7.0, 2), '1'),
    P(1, 2, r'為何把小磁針放在中性點時，它不指向任何固定方向？', r'Why does the plotting compass not settle in any fixed direction at the neutral point?',
      r'該處合磁場為零，磁針不受磁力矩作用而轉至某方向 \quad 1', r'The resultant field there is zero, so nothing turns the needle to a particular direction \quad 1', '1')])

# y9 難：設計實驗量度地磁場
slope, n = 8.0, 250
BE = MU0 * n / slope
sq(3,
   r'一名學生要用一個每米 250 匝的長螺線管、一個指南針、一個直流電源、一個毫安計及一個變阻器，量度實驗室內地球磁場的水平分量 $B_E$。' + MU_ZH,
   r'A student wants to measure the horizontal component $B_E$ of the Earth’s field in the laboratory using a long solenoid with 250 turns per metre, a compass, a d.c. supply, a milliammeter and a rheostat. ' + MU_EN,
   [P(3, 5, r'描述實驗步驟，並說明怎樣由結果求得 $B_E$。', r'Describe the procedure and explain how $B_E$ is obtained from the results.',
      r'把指南針放在管內中央，通電前轉動螺線管使其軸沿東西方向（與磁針垂直） \quad 1\\把螺線管與毫安計、變阻器及電源串聯，改變電流 $I$，記下偏轉角 $\theta$ \quad 1\\繪畫 $\tan\theta$ 對 $I$ 的線圖，斜率 $=\dfrac{\mu_0n}{B_E}$，$B_E=\dfrac{\mu_0n}{\text{斜率}}$ \quad 1',
      r'Place the compass at the centre inside; before switching on, turn the solenoid so that its axis is east–west (perpendicular to the needle) \quad 1\\Connect the solenoid in series with the milliammeter, rheostat and supply; vary $I$ and record the deflection $\theta$ \quad 1\\Plot $\tan\theta$ against $I$; slope $=\dfrac{\mu_0n}{B_E}$, so $B_E=\dfrac{\mu_0n}{\text{slope}}$ \quad 1', '3'),
    P(2, 3, r'若線圖的斜率為 8.0 A$^{-1}$，求 $B_E$。', r'If the slope of the graph is 8.0 A$^{-1}$, find $B_E$.',
      r'$B_E=\dfrac{(4\pi\times10^{-7})(250)}{8.0}$ \quad 1M\\$=%s$ T \quad 1A' % sci(BE, 3),
      r'$B_E=\dfrac{(4\pi\times10^{-7})(250)}{8.0}$ \quad 1M\\$=%s$ T \quad 1A' % sci(BE, 3), '1M+1A'),
    P(1, 2, r'為何電流不宜大至令偏轉角接近 $90^\circ$？', r'Why should the current not be so large that the deflection approaches $90^\circ$?',
      r'接近 $90^\circ$ 時 $\tan\theta$ 變化很快，偏轉角的讀數誤差會令 $\tan\theta$ 的誤差很大 \quad 1',
      r'Near $90^\circ$, $\tan\theta$ changes rapidly, so a small error in reading the angle gives a large error in $\tan\theta$ \quad 1', '1')])

# y10 難：不知道高度，升高導線兩次量度
I, dh = 2.0, 0.010
h = dh / (math.tan(math.radians(45)) / math.tan(math.radians(30)) - 1)
BE = K * I / h / math.tan(math.radians(45))
sq(3,
   r'一條載有 2.0 A 電流的長直導線沿南北方向水平放在指南針正上方，但其高度 $h$ 不易直接量度。指南針由北偏轉 $45^\circ$。把導線再升高 1.0 cm（電流不變）後，偏轉角變為 $30^\circ$。' + MU_ZH,
   r'A long straight wire carrying 2.0 A lies north–south horizontally directly above a compass, but its height $h$ is hard to measure directly. The compass turns $45^\circ$ from north. When the wire is raised by a further 1.0 cm (same current), the deflection becomes $30^\circ$. ' + MU_EN,
   [P(3, 4, r'求 $h$。', r'Find $h$.',
      r'$\tan\theta\propto\dfrac{1}{r}$：$\dfrac{\tan45^\circ}{\tan30^\circ}=\dfrac{h+1.0}{h}$ \quad 1M\\$\sqrt3\,h=h+1.0$ \quad 1M\\$h=%s$ cm \quad 1A' % sf(h * 100, 3),
      r'$\tan\theta\propto\dfrac{1}{r}$: $\dfrac{\tan45^\circ}{\tan30^\circ}=\dfrac{h+1.0}{h}$ \quad 1M\\$\sqrt3\,h=h+1.0$ \quad 1M\\$h=%s$ cm \quad 1A' % sf(h * 100, 3), '2M+1A'),
    P(2, 3, r'求地球磁場的水平分量。', r'Find the horizontal component of the Earth’s field.',
      r'偏轉 $45^\circ$ 時 $B_E=B_w=\dfrac{\mu_0(2.0)}{2\pi(%s)}$ \quad 1M\\$=%s$ T \quad 1A' % (sf(h, 3), sci(BE, 3)),
      r'At $45^\circ$, $B_E=B_w=\dfrac{\mu_0(2.0)}{2\pi(%s)}$ \quad 1M\\$=%s$ T \quad 1A' % (sf(h, 3), sci(BE, 3)), '1M+1A'),
    P(1, 2, r'寫出這個方法所需的一個假設。', r'State one assumption made in this method.',
      r'兩個位置的地磁場相同（附近沒有鐵器），而導線在指南針處的磁場可當作長直導線的磁場 \quad 1',
      r'The Earth’s field is the same at both positions (no iron nearby), and the wire’s field at the compass is that of a long straight wire \quad 1', '1')],
   **figs(wire_over, hlab='$h$'))

# =====================================================================
# 量度及研究磁場的實驗 S（6）
# =====================================================================
I = 3.5e-5 * 0.016 / K
s(1, 2, 3,
  r'一條沿南北方向的長直導線水平放在指南針正上方 1.6 cm 處。通電後指南針由北偏轉 $45^\circ$。地球磁場的水平分量為 $3.5\times10^{-5}$ T。求導線中的電流。' + MU_ZH,
  r'A long straight wire lying north–south is 1.6 cm directly above a compass. With the current on, the compass turns $45^\circ$ from north. The horizontal component of the Earth’s field is $3.5\times10^{-5}$ T. Find the current in the wire. ' + MU_EN,
  r'偏轉 $45^\circ$，$B_w=B_E=3.5\times10^{-5}$ T \quad 1M\\$I=\dfrac{2\pi(0.016)(3.5\times10^{-5})}{4\pi\times10^{-7}}=%s$ A \quad 1A' % sf(I, 2),
  r'At $45^\circ$, $B_w=B_E=3.5\times10^{-5}$ T \quad 1M\\$I=\dfrac{2\pi(0.016)(3.5\times10^{-5})}{4\pi\times10^{-7}}=%s$ A \quad 1A' % sf(I, 2))

Bs = MU0 * 800 * 0.050
th = math.degrees(math.atan(Bs / 4.5e-5))
s(1, 2, 3,
  r'一個每米 800 匝的長螺線管的軸沿東西方向，指南針放在管內中央，電流為 50 mA。地球磁場的水平分量為 $4.5\times10^{-5}$ T。求指南針由北偏轉的角度。' + MU_ZH,
  r'A long solenoid with 800 turns per metre has its axis east–west, with a compass at the centre inside, and carries 50 mA. The horizontal component of the Earth’s field is $4.5\times10^{-5}$ T. Find the angle through which the compass turns from north. ' + MU_EN,
  r'$B_s=(4\pi\times10^{-7})(800)(0.050)=%s$ T \quad 1M\\$\tan\theta=\dfrac{%s}{4.5\times10^{-5}}$，$\theta=%s^\circ$ \quad 1A' % (sci(Bs, 3), sci(Bs, 3), sf(th, 3)),
  r'$B_s=(4\pi\times10^{-7})(800)(0.050)=%s$ T \quad 1M\\$\tan\theta=\dfrac{%s}{4.5\times10^{-5}}$, $\theta=%s^\circ$ \quad 1A' % (sci(Bs, 3), sci(Bs, 3), sf(th, 3)))

BE = K / (0.010 * 0.50)
s(2, 2, 3,
  r'一條沿南北方向的長直導線水平放在指南針正上方 1.0 cm 處。$\tan\theta$ 對電流 $I$ 的線圖是一條經過原點、斜率為 0.50 A$^{-1}$ 的直線（$\theta$ 為偏轉角）。求地球磁場的水平分量。' + MU_ZH,
  r'A long straight wire lying north–south is 1.0 cm directly above a compass. The graph of $\tan\theta$ against the current $I$ is a straight line through the origin with slope 0.50 A$^{-1}$ ($\theta$ is the deflection). Find the horizontal component of the Earth’s field. ' + MU_EN,
  r'斜率 $=\dfrac{\mu_0}{2\pi rB_E}$ \quad 1M\\$B_E=\dfrac{4\pi\times10^{-7}}{2\pi(0.010)(0.50)}=%s$ T \quad 1A' % sci(BE, 2),
  r'Slope $=\dfrac{\mu_0}{2\pi rB_E}$ \quad 1M\\$B_E=\dfrac{4\pi\times10^{-7}}{2\pi(0.010)(0.50)}=%s$ T \quad 1A' % sci(BE, 2))

I2 = 1.5 * math.tan(math.radians(40)) / math.tan(math.radians(25))
s(2, 2, 3,
  r'電流為 1.5 A 時，放在一條長直導線正下方的指南針由北偏轉 $25^\circ$（導線沿南北方向）。要使偏轉角為 $40^\circ$，電流應為多少？（導線位置不變）',
  r'With a current of 1.5 A, a compass directly below a long straight wire (lying north–south) turns $25^\circ$ from north. What current gives a deflection of $40^\circ$? (The wire does not move.)',
  r'$\tan\theta\propto I$ \quad 1M\\$I=1.5\times\dfrac{\tan40^\circ}{\tan25^\circ}=%s$ A \quad 1A' % sf(I2, 3),
  r'$\tan\theta\propto I$ \quad 1M\\$I=1.5\times\dfrac{\tan40^\circ}{\tan25^\circ}=%s$ A \quad 1A' % sf(I2, 3))

BE = K * 6.0 / 0.034
s(2, 2, 3,
  r'一條載有 6.0 A 電流的豎直長直導線穿過水平卡紙。用小磁針找到中性點在導線旁 3.4 cm 處。求地球磁場的水平分量。' + MU_ZH,
  r'A vertical long straight wire carrying 6.0 A passes through a horizontal card. A plotting compass shows that the neutral point is 3.4 cm from the wire. Find the horizontal component of the Earth’s field. ' + MU_EN,
  r'在中性點 $B_E=\dfrac{\mu_0I}{2\pi r}$ \quad 1M\\$=\dfrac{(4\pi\times10^{-7})(6.0)}{2\pi(0.034)}=%s$ T \quad 1A' % sci(BE, 2),
  r'At the neutral point $B_E=\dfrac{\mu_0I}{2\pi r}$ \quad 1M\\$=\dfrac{(4\pi\times10^{-7})(6.0)}{2\pi(0.034)}=%s$ T \quad 1A' % sci(BE, 2))

r2 = 1.5 * math.tan(math.radians(55)) / math.tan(math.radians(35))
s(3, 2, 3,
  r'一條沿南北方向的長直導線在指南針正上方 1.5 cm 處時，指南針由北偏轉 $55^\circ$。電流不變，導線要升至指南針上方多高，偏轉角才是 $35^\circ$？',
  r'When a long straight wire lying north–south is 1.5 cm directly above a compass, the compass turns $55^\circ$ from north. With the same current, to what height above the compass must the wire be raised for a deflection of $35^\circ$?',
  r'$\tan\theta\propto\dfrac{1}{r}$：$r=1.5\times\dfrac{\tan55^\circ}{\tan35^\circ}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(r2, 2),
  r'$\tan\theta\propto\dfrac{1}{r}$: $r=1.5\times\dfrac{\tan55^\circ}{\tan35^\circ}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(r2, 2))


# ---------------- 自我檢查 ----------------
_finalize()


def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    want = {('combine', 'MC'): 17, ('combine', 'SQ'): 10, ('combine', 'S'): 7, ('coil', 'MC'): 17, ('coil', 'SQ'): 10, ('coil', 'S'): 7,
            ('exp', 'MC'): 16, ('exp', 'SQ'): 10, ('exp', 'S'): 6}
    got = Counter((q['topic'], q['kind']) for q in Q)
    assert got == want, got
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4 and 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    nsqfig = sum(1 for q in Q if q['kind'] == 'SQ' and (any(k in q for k in ('fig', 'fig_zh')) or any('fig' in p for p in q['parts'])))
    assert nsqfig >= 15, nsqfig
    d = Counter(q['diff'] for q in Q)
    assert abs(d[1] - 30) <= 3 and abs(d[2] - 50) <= 4 and abs(d[3] - 20) <= 3, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 2, a
    return d, a, nsqfig


_SC = _selfcheck()
if __name__ == '__main__':
    print(_SC)
