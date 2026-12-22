# B3 新題（批次 B3-b4）：升降機與視重、牛頓第二定律
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math
import random

TOPICS = {'lift': {'zh': '升降機與視重', 'en': 'Lifts and apparent weight'},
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
random.Random(3404).shuffle(_LET)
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
T = 'lift'
VT = r'$v$ / m s$^{-1}$'
TS = r'$t$ / s'

# =====================================================================
#                           升降機  MC（33）
# =====================================================================

# L1 易：恆速上升
m, v = 58, 3.0
R = m * G
Q.append(mc(T, 1,
    r'一名 %d kg 的乘客站在升降機內的磅秤上。升降機以 $%.1f$ %s 的恆定速率向上移動。磅秤的讀數是多少？%s' % (m, v, MS, GZ),
    r'A passenger of mass %d kg stands on a scale in a lift. The lift moves upwards at a constant speed of $%.1f$ %s. What is the reading of the scale?%s' % (m, v, MS, GE),
    N(R), [N(m * (G + v)), N(m * v), N(m * (G - v))],
    r'恆速 $\Rightarrow a=0$，合力為零，$R=mg=%d\times9.81=%s$ N。把速率 $%.1f$ %s 當作加速度代入便會得出 %s 或 %s；%s 是 $mv$，沒有意義。' % (m, sf(R), v, MS, N(m * (G + v)), N(m * (G - v)), N(m * v)),
    r'Constant velocity $\Rightarrow a=0$, so the net force is zero and $R=mg=%d\times9.81=%s$ N. Treating the speed $%.1f$ %s as an acceleration gives %s or %s; %s is $mv$, which is meaningless here.' % (m, sf(R), v, MS, N(m * (G + v)), N(m * (G - v)), N(m * v)),
    **figs(lift, 'person', arrows=[(r'$%.1f$ %s' % (v, MS), 'up')])))

# L2 易：向下減速
Q.append(mc(T, 1,
    r'升降機正向下移動，而速率在減小。升降機加速度的方向，以及站在磅秤上的乘客的磅秤讀數與其重量比較，以下哪項正確？',
    r'A lift is moving downwards and its speed is decreasing. Which of the following correctly gives the direction of the acceleration of the lift and compares the scale reading of a passenger standing on a scale with his weight?',
    ('加速度向上；讀數大於重量', 'acceleration upwards; reading greater than weight'),
    [('加速度向下；讀數小於重量', 'acceleration downwards; reading less than weight'),
     ('加速度向下；讀數大於重量', 'acceleration downwards; reading greater than weight'),
     ('加速度向上；讀數小於重量', 'acceleration upwards; reading less than weight')],
    r'向下移動而減速，加速度與速度方向相反，即向上。取向上為正：$R-mg=ma>0$，所以 $R>mg$。以為加速度與運動方向相同便會選「向下」。',
    r'Moving down and slowing down, the acceleration is opposite to the velocity, i.e. upwards. Taking upwards as positive, $R-mg=ma>0$, so $R>mg$. Assuming the acceleration is along the motion leads to ``downwards’’.'))

# L3 中：讀數為零
Q.append(mc(T, 2,
    r'某時刻，升降機內磅秤上的乘客發現磅秤讀數為零。以下哪些可能是升降機在該時刻的運動？\\(1) 向上移動，速率以 $9.81$ %s 減小\\(2) 向下移動，速率以 $9.81$ %s 增加\\(3) 以恆定速率向下移動' % (A2, A2),
    r'At a certain instant, a passenger standing on a scale in a lift finds that the scale reading is zero. Which of the following could be the motion of the lift at that instant?\\(1) moving upwards with its speed decreasing at $9.81$ %s\\(2) moving downwards with its speed increasing at $9.81$ %s\\(3) moving downwards at a constant speed' % (A2, A2),
    st('12'), [st('2'), st('23'), st('123')],
    r'$R=0\Rightarrow mg=ma$，加速度向下而大小為 $g$。(1) 向上減速：加速度向下，大小 $g$ ✓；(2) 向下加速：加速度向下 $g$ ✓；(3) 恆速：$a=0$，$R=mg\neq0$ ✗。只選 (2) 的同學以為讀數為零必定是向下移動。',
    r'$R=0\Rightarrow mg=ma$, so the acceleration is downwards with magnitude $g$. (1) moving up and slowing: acceleration $g$ downwards ✓; (2) moving down and speeding up: acceleration $g$ downwards ✓; (3) constant speed: $a=0$, $R=mg\neq0$ ✗. Choosing (2) only wrongly assumes the lift must be moving downwards.'))

# L4 易：箱子在磅秤上加速上升
m, a = 12, 1.5
R = m * (G + a)
Q.append(mc(T, 1,
    r'一個 %d kg 的箱子放在升降機地板的磅秤上（磅秤以牛頓為單位）。升降機由靜止開始以 $%.1f$ %s 向上加速。磅秤的讀數是多少？%s' % (m, a, A2, GZ),
    r'A box of mass %d kg is placed on a scale (calibrated in newtons) on the floor of a lift. The lift starts from rest and accelerates upwards at $%.1f$ %s. What is the reading of the scale?%s' % (m, a, A2, GE),
    N(R), [N(m * (G - a)), N(m * G), N(m * a)],
    r'$R-mg=ma\Rightarrow R=m(g+a)=%d(9.81+%.1f)=%s$ N。%s 是把加速度方向弄錯；%s 只是重量；%s 只是 $ma$，漏了重量。' % (m, a, sf(R), N(m * (G - a)), N(m * G), N(m * a)),
    r'$R-mg=ma\Rightarrow R=m(g+a)=%d(9.81+%.1f)=%s$ N. %s uses the wrong direction of $a$; %s is just the weight; %s is just $ma$, leaving out the weight.' % (m, a, sf(R), N(m * (G - a)), N(m * G), N(m * a)),
    **figs(lift, 'box', inner='%d kg' % m, arrows=[(r'$%.1f$ %s' % (a, A2), 'up')])))

# L5 中：kg 磅秤，向上減速
m, a = 45, 1.8
R = m * (G - a)
rk = R / G
Q.append(mc(T, 2,
    r'一名 %d kg 的學生站在升降機內的浴室磅上，該磅以 kg 為刻度（顯示的數值 $=\dfrac{\text{作用於磅的力}}{9.81}$）。升降機向上移動，並以 $%.1f$ %s 減速。磅顯示的數值是多少？' % (m, a, A2),
    r'A student of mass %d kg stands on a bathroom scale in a lift. The scale is calibrated in kg (value shown $=\dfrac{\text{force on the scale}}{9.81}$). The lift moves upwards and decelerates at $%.1f$ %s. What value does the scale show?' % (m, a, A2),
    '%s kg' % sf(rk), ['%s kg' % sf(m * (G + a) / G), '%d.0 kg' % m, '%s kg' % sf(R)],
    r'向上減速，加速度向下：$R=m(g-a)=%d(9.81-%.1f)=%s$ N，顯示 $\dfrac{%s}{9.81}=%s$ kg。%s kg 是方向弄錯；%d.0 kg 是以為讀數必等於質量；%s kg 是忘記除以 9.81。' % (m, a, sf(R), sf(R), sf(rk), sf(m * (G + a) / G), m, sf(R)),
    r'Moving up and decelerating, the acceleration is downwards: $R=m(g-a)=%d(9.81-%.1f)=%s$ N, so the scale shows $\dfrac{%s}{9.81}=%s$ kg. %s kg uses the wrong direction; %d.0 kg assumes the reading always equals the mass; %s kg forgets to divide by 9.81.' % (m, a, sf(R), sf(R), sf(rk), sf(m * (G + a) / G), m, sf(R))))

# L6 中：彈簧秤掛魚求加速度
m, Rr = 0.80, 9.20
a = Rr / m - G
Q.append(mc(T, 2,
    r'一條 $0.80$ kg 的魚掛在升降機天花板下的彈簧秤上，彈簧秤的讀數為 $%.2f$ N。升降機的加速度是多少？%s' % (Rr, GZ),
    r'A fish of mass $0.80$ kg hangs from a spring balance fixed to the ceiling of a lift. The reading of the spring balance is $%.2f$ N. What is the acceleration of the lift?%s' % (Rr, GE),
    ('%s %s，向上' % (sf(a), A2), '%s %s upwards' % (sf(a), A2)),
    [('%s %s，向下' % (sf(a), A2), '%s %s downwards' % (sf(a), A2)),
     ('%s %s，向上' % (sf(Rr / m), A2), '%s %s upwards' % (sf(Rr / m), A2)),
     ('零（升降機以恆速移動）', 'zero (the lift moves at constant velocity)')],
    r'重量 $=0.80\times9.81=%s$ N $<%.2f$ N，合力向上。$a=\dfrac{%.2f-%s}{0.80}=%s$ %s，向上。%s %s 是 $\dfrac{T}{m}$，漏了重量。' % (sf(m * G), Rr, Rr, sf(m * G), sf(a), A2, sf(Rr / m), A2),
    r'Weight $=0.80\times9.81=%s$ N $<%.2f$ N, so the net force is upwards. $a=\dfrac{%.2f-%s}{0.80}=%s$ %s upwards. %s %s is $\dfrac{T}{m}$, which leaves out the weight.' % (sf(m * G), Rr, Rr, sf(m * G), sf(a), A2, sf(Rr / m), A2),
    **figs(lift, 'hang', inner='0.80 kg')))

# L7 中：v–t 圖，最後一段讀數
m = 70
a3 = -3.0 / 3
R = m * (G + a3)
Q.append(mc(T, 2,
    r'一部升降機由靜止開始向上移動，其速度–時間線圖如下（取向上為正）。一名 %d kg 的乘客站在升降機內的磅秤上。在 $t=8$ s 至 $t=11$ s 期間，磅秤的讀數是多少？%s' % (m, GZ),
    r'A lift starts from rest and moves upwards. Its velocity–time graph is shown below (upwards positive). A passenger of mass %d kg stands on a scale in the lift. What is the reading of the scale from $t=8$ s to $t=11$ s?%s' % (m, GE),
    N(R), [N(m * (G - a3)), N(m * G), N(m)],
    r'$t=8$ s 至 11 s：$a=\dfrac{0-3.0}{3}=-1.0$ %s（向下）。$R=m(g+a)=%d(9.81-1.0)=%s$ N。%s 是加速度方向弄錯；%s 是以為仍在恆速；%s 是把質量當作讀數。' % (A2, m, sf(R), N(m * (G - a3)), N(m * G), N(m)),
    r'From $t=8$ s to 11 s: $a=\dfrac{0-3.0}{3}=-1.0$ %s (downwards). $R=m(g+a)=%d(9.81-1.0)=%s$ N. %s uses the wrong direction of $a$; %s assumes constant velocity; %s confuses mass with the reading.' % (A2, m, sf(R), N(m * (G - a3)), N(m * G), N(m)),
    fig=graph(12, 1, 0, 4, 0.5, TS, VT, lines=[[(0, 0), (2, 3), (8, 3), (11, 0)]], kx=2, ky=2)))

# L8 中：向下為正的 v–t 圖，哪段讀數最大
Q.append(mc(T, 2,
    r'一部升降機由靜止開始向下移動，下圖顯示其速度–時間線圖（取向下為正）。站在升降機內磅秤上的乘客，在哪段時間內磅秤的讀數最大？',
    r'A lift starts from rest and moves downwards. Its velocity–time graph is shown below (downwards positive). During which time interval is the scale reading of a passenger standing on a scale in the lift the greatest?',
    ('$t=9$ s 至 $t=11$ s', 'from $t=9$ s to $t=11$ s'),
    [('$t=0$ 至 $t=3$ s', 'from $t=0$ to $t=3$ s'), ('$t=3$ s 至 $t=9$ s', 'from $t=3$ s to $t=9$ s'),
     ('三段時間的讀數相同', 'the reading is the same in all three intervals')],
    r'0–3 s：向下加速，加速度向下，$R<mg$；3–9 s：恆速，$R=mg$；9–11 s：向下減速，加速度向上，$R>mg$，讀數最大。選 0–3 s 是以為速率增加讀數便增加。',
    r'0–3 s: speeding up downwards, acceleration downwards, $R<mg$; 3–9 s: constant velocity, $R=mg$; 9–11 s: slowing down while moving down, acceleration upwards, $R>mg$, the greatest. Choosing 0–3 s wrongly links increasing speed with a larger reading.',
    fig=graph(12, 1, 0, 5, 0.5, TS, VT, lines=[[(0, 0), (3, 4.5), (9, 4.5), (11, 0)]], kx=2, ky=2)))

# L9 難：讀數–時間圖求最高速率
m = 60
r1, r2, r3 = 709, 589, 529
a1 = (r1 - r2) / m
vmax = a1 * 2
Q.append(mc(T, 3,
    r'一名 %d kg 的學生站在升降機內的磅秤上。升降機由靜止開始向上移動，最後停下。下圖顯示磅秤讀數 $R$ 隨時間 $t$ 的變化。升降機的最高速率是多少？' % m,
    r'A student of mass %d kg stands on a scale in a lift. The lift starts from rest, moves upwards and finally stops. The graph shows how the scale reading $R$ varies with time $t$. What is the maximum speed of the lift?' % m,
    '%s %s' % (sf(vmax, 2), MS), ['%s %s' % (sf(a1, 2), MS), '%s %s' % (sf(r1 / m * 2), MS), '%s %s' % (sf(4 * 1.0 / 4, 2), MS)],
    r'$mg=%d\times9.81=589$ N。0–2 s：$a=\dfrac{%d-589}{%d}=%s$ %s；最高速率在 $t=2$ s：$v=at=%s\times2=%s$ %s（2–6 s 讀數等於重量，恆速）。%s %s 只是加速度數值；%s %s 是用 $\dfrac{R}{m}$ 當加速度，漏了重量；%s %s 只是 6–10 s 減速度的數值。' % (m, r1, m, sf(a1, 2), A2, sf(a1, 2), sf(vmax, 2), MS, sf(a1, 2), MS, sf(r1 / m * 2), MS, sf(4 * 1.0 / 4, 2), MS),
    r'$mg=%d\times9.81=589$ N. 0–2 s: $a=\dfrac{%d-589}{%d}=%s$ %s; the maximum speed is at $t=2$ s: $v=at=%s\times2=%s$ %s (from 2 s to 6 s the reading equals the weight: constant velocity). %s %s is just the value of the acceleration; %s %s uses $\dfrac{R}{m}$ as the acceleration, leaving out the weight; %s %s is just the value of the deceleration from 6 s to 10 s.' % (m, r1, m, sf(a1, 2), A2, sf(a1, 2), sf(vmax, 2), MS, sf(a1, 2), MS, sf(r1 / m * 2), MS, sf(4 * 1.0 / 4, 2), MS),
    fig=graph(11, 1, 0, 800, 100, TS, r'$R$ / N', steps=[(0, 2, r1, '709 N'), (2, 6, r2, '589 N'), (6, 10, r3, '529 N')], kx=2, ky=2, c=0.5)))
assert abs(vmax - 4.0) < 1e-9 and abs((r2 - r3) / m * 4 - vmax) < 1e-9

# L10 中：鋼纜張力，向下加速
M, a = 850, 1.2
Tn = M * (G - a)
Q.append(mc(T, 2,
    r'一部升降機連乘客的總質量為 %d kg，正以 $%.1f$ %s 向下加速。鋼纜的張力是多少？%s' % (M, a, A2, GZ),
    r'A lift together with its passengers has a total mass of %d kg. It accelerates downwards at $%.1f$ %s. What is the tension in the cable?%s' % (M, a, A2, GE),
    N(Tn), [N(M * (G + a)), N(M * G), N(M * a)],
    r'取向下為正：$Mg-T=Ma\Rightarrow T=M(g-a)=%d(9.81-%.1f)=%s$ N。$%s$ N 是方向弄錯；$%s$ N 是重量；%s 只是 $Ma$。' % (M, a, sf(Tn), sci(M * (G + a)), sci(M * G), N(M * a)),
    r'Taking downwards as positive: $Mg-T=Ma\Rightarrow T=M(g-a)=%d(9.81-%.1f)=%s$ N. $%s$ N uses the wrong direction; $%s$ N is the weight; %s is just $Ma$.' % (M, a, sf(Tn), sci(M * (G + a)), sci(M * G), N(M * a))))

# L11 難：最大張力 → 最大加速度
Tm, M0, n, mp = 2.4e4, 1500, 8, 65
Mt = M0 + n * mp
amax = Tm / Mt - G
Q.append(mc(T, 3,
    r'一部 %d kg 的升降機的鋼纜最多能承受 $2.4\times10^{4}$ N 的張力。升降機載有 %d 名乘客，每人平均質量 %d kg。升降機向上加速時，最大加速度是多少？%s' % (M0, n, mp, GZ),
    r'The cable of a lift of mass %d kg can withstand a maximum tension of $2.4\times10^{4}$ N. The lift carries %d passengers of average mass %d kg. What is the maximum upward acceleration of the lift?%s' % (M0, n, mp, GE),
    '%s %s' % (sf(amax), A2), ['%s %s' % (sf(Tm / M0 - G), A2), '%s %s' % (sf(Tm / Mt), A2), '%s %s' % (sf(Tm / M0), A2)],
    r'總質量 $=%d+%d\times%d=%d$ kg。$T-Mg=Ma\Rightarrow a=\dfrac{2.4\times10^{4}}{%d}-9.81=%s$ %s。%s %s 漏了乘客質量；%s %s 及 %s %s 漏了重量。' % (M0, n, mp, Mt, Mt, sf(amax), A2, sf(Tm / M0 - G), A2, sf(Tm / Mt), A2, sf(Tm / M0), A2),
    r'Total mass $=%d+%d\times%d=%d$ kg. $T-Mg=Ma\Rightarrow a=\dfrac{2.4\times10^{4}}{%d}-9.81=%s$ %s. %s %s ignores the passengers; %s %s and %s %s leave out the weight.' % (M0, n, mp, Mt, Mt, sf(amax), A2, sf(Tm / M0 - G), A2, sf(Tm / Mt), A2, sf(Tm / M0), A2)))

# L12 中：向下加速判斷
Q.append(mc(T, 2,
    r'一名乘客站在升降機內的磅秤上。升降機向下移動，速率以 $1.5$ %s 增加。以下哪些陳述正確？\\(1) 升降機的加速度向下。\\(2) 磅秤的讀數小於乘客的重量。\\(3) 若升降機改為向上移動而速率以 $1.5$ %s 減小，磅秤的讀數不變。' % (A2, A2),
    r'A passenger stands on a scale in a lift. The lift moves downwards with its speed increasing at $1.5$ %s. Which of the following statements are correct?\\(1) The acceleration of the lift is downwards.\\(2) The scale reading is less than the weight of the passenger.\\(3) If the lift instead moves upwards with its speed decreasing at $1.5$ %s, the scale reading is the same.' % (A2, A2),
    st('123'), [st('12'), st('1'), st('13')],
    r'(1) 向下加速，加速度向下 ✓。(2) $R=m(g-1.5)<mg$ ✓。(3) 向上減速的加速度也是向下 $1.5$ %s，$R=m(g-1.5)$ 相同 ✓。讀數只取決於加速度，與速度方向無關。' % A2,
    r'(1) Speeding up downwards: acceleration downwards ✓. (2) $R=m(g-1.5)<mg$ ✓. (3) Moving up and slowing down also gives an acceleration of $1.5$ %s downwards, so $R=m(g-1.5)$ is the same ✓. The reading depends only on the acceleration, not on the direction of the velocity.' % A2))

# L13 中：哪個情況讀數最大
Q.append(mc(T, 2,
    r'一名乘客站在升降機內的磅秤上。在以下哪個情況下，磅秤的讀數最大？',
    r'A passenger stands on a scale in a lift. In which of the following situations is the scale reading the greatest?',
    ('升降機向下移動，速率以 $3.0$ %s 減小' % A2, 'The lift moves downwards with its speed decreasing at $3.0$ %s.' % A2),
    [('升降機以 $4.0$ %s 的恆定速率向上移動' % MS, 'The lift moves upwards at a constant speed of $4.0$ %s.' % MS),
     ('升降機向上移動，速率以 $2.0$ %s 增加' % A2, 'The lift moves upwards with its speed increasing at $2.0$ %s.' % A2),
     ('升降機向下移動，速率以 $2.0$ %s 增加' % A2, 'The lift moves downwards with its speed increasing at $2.0$ %s.' % A2)],
    r'$R=m(g+a)$，取向上為正。恆速：$a=0$；向上加速：$a=+2.0$；向下加速：$a=-2.0$；向下減速：$a=+3.0$ %s，最大。以為「向上移動」讀數便最大是常見錯誤。' % A2,
    r'$R=m(g+a)$ with upwards positive. Constant speed: $a=0$; speeding up upwards: $a=+2.0$; speeding up downwards: $a=-2.0$; slowing down downwards: $a=+3.0$ %s, the largest. Thinking that ``moving upwards’’ always gives the largest reading is a common mistake.' % A2))

# L14 易：重量不變
Q.append(mc(T, 1,
    r'升降機向上加速時，站在磅秤上的乘客覺得自己「變重」了。在這段時間內，乘客的重量（地球對他的引力）',
    r'When a lift accelerates upwards, a passenger standing on a scale feels ``heavier’’. During this time, the weight of the passenger (the gravitational pull of the Earth on him)',
    ('不變。', 'is unchanged.'),
    [('增加。', 'increases.'), ('減小。', 'decreases.'), ('變為零。', 'becomes zero.')],
    r'重量 $W=mg$，$m$ 和 $g$ 都沒有改變。改變的是磅秤對他的正向反作用力 $R=m(g+a)$，即「視重」。',
    r'Weight $W=mg$; neither $m$ nor $g$ changes. What changes is the normal reaction from the scale, $R=m(g+a)$, i.e. the ``apparent weight’’.'))

# L15 中：繩掛袋，向下減速
m, a = 2.0, 2.5
Tn = m * (G + a)
Q.append(mc(T, 2,
    r'一個 $2.0$ kg 的袋子以輕繩掛在升降機的天花板下。升降機向下移動，並以 $%.1f$ %s 減速。繩的張力是多少？%s' % (a, A2, GZ),
    r'A bag of mass $2.0$ kg hangs from the ceiling of a lift by a light string. The lift moves downwards and decelerates at $%.1f$ %s. What is the tension in the string?%s' % (a, A2, GE),
    N(Tn), [N(m * (G - a)), N(m * G), N(m * a)],
    r'向下減速，加速度向上：$T-mg=ma\Rightarrow T=2.0(9.81+%.1f)=%s$ N。%s 是以為「向下」便用 $g-a$；%s 是重量；%s 只是 $ma$。' % (a, sf(Tn), N(m * (G - a)), N(m * G), N(m * a)),
    r'Decelerating while moving down, the acceleration is upwards: $T-mg=ma\Rightarrow T=2.0(9.81+%.1f)=%s$ N. %s wrongly uses $g-a$ because the lift moves down; %s is the weight; %s is just $ma$.' % (a, sf(Tn), N(m * (G - a)), N(m * G), N(m * a))))

# L16 中：由讀數推運動
m, Rr = 55, 495
a = Rr / m - G
Q.append(mc(T, 2,
    r'一名 %d kg 的乘客站在升降機內的磅秤上，磅秤的讀數為 %d N。以下哪項可能是升降機的運動？%s' % (m, Rr, GZ),
    r'A passenger of mass %d kg stands on a scale in a lift. The scale reads %d N. Which of the following could be the motion of the lift?%s' % (m, Rr, GE),
    ('向上移動，速率以 $%s$ %s 減小' % (sf(-a), A2), 'moving upwards with its speed decreasing at $%s$ %s' % (sf(-a), A2)),
    [('向上移動，速率以 $%s$ %s 增加' % (sf(-a), A2), 'moving upwards with its speed increasing at $%s$ %s' % (sf(-a), A2)),
     ('向下移動，速率以 $%s$ %s 減小' % (sf(-a), A2), 'moving downwards with its speed decreasing at $%s$ %s' % (sf(-a), A2)),
     ('以恆定速率向下移動', 'moving downwards at a constant speed')],
    r'$mg=%d\times9.81=%s$ N $>%d$ N，合力向下。$a=\dfrac{%s-%d}{%d}=%s$ %s，向下。向上減速的加速度向下 ✓；向上加速和向下減速的加速度都向上 ✗；恆速時 $R=mg$ ✗。' % (m, sf(m * G), Rr, sf(m * G), Rr, m, sf(-a), A2),
    r'$mg=%d\times9.81=%s$ N $>%d$ N, so the net force is downwards. $a=\dfrac{%s-%d}{%d}=%s$ %s downwards. Moving up and slowing down has a downward acceleration ✓; speeding up upwards or slowing down downwards both have upward accelerations ✗; at constant speed $R=mg$ ✗.' % (m, sf(m * G), Rr, sf(m * G), Rr, m, sf(-a), A2)))

# L17 難：兩個讀數求加速度
R1, R2 = 714, 546
mm = (R1 + R2) / (2 * G)
a = (R1 - R2) / (2 * mm)
Q.append(mc(T, 3,
    r'一名乘客站在升降機內的磅秤上。升降機由靜止開始向上加速時，磅秤讀數為 %d N；升降機到達頂層前以相同大小的減速度減速時，讀數為 %d N。加速度的大小是多少？%s' % (R1, R2, GZ),
    r'A passenger stands on a scale in a lift. When the lift starts from rest and accelerates upwards, the scale reads %d N. When the lift decelerates with an acceleration of the same magnitude before reaching the top floor, the scale reads %d N. What is the magnitude of the acceleration?%s' % (R1, R2, GE),
    '%s %s' % (sf(a), A2), ['%s %s' % (sf(2 * a), A2), '%s %s' % (sf(R1 / mm), A2), '%s %s' % (sf(a / 2), A2)],
    r'$R_1=m(g+a)$，$R_2=m(g-a)$。相加：$m=\dfrac{%d+%d}{2\times9.81}=%s$ kg；相減：$a=\dfrac{%d-%d}{2\times%s}=%s$ %s。%s %s 是相減後忘記除以 2；%s %s 是 $\dfrac{R_1}{m}$，漏了重量。' % (R1, R2, sf(mm), R1, R2, sf(mm), sf(a), A2, sf(2 * a), A2, sf(R1 / mm), A2),
    r'$R_1=m(g+a)$, $R_2=m(g-a)$. Adding: $m=\dfrac{%d+%d}{2\times9.81}=%s$ kg; subtracting: $a=\dfrac{%d-%d}{2\times%s}=%s$ %s. %s %s forgets to divide by 2; %s %s is $\dfrac{R_1}{m}$, which leaves out the weight.' % (R1, R2, sf(mm), R1, R2, sf(mm), sf(a), A2, sf(2 * a), A2, sf(R1 / mm), A2)))

# L18 中：kg 磅秤讀數多於質量
m, rk = 48.0, 52.0
a = G * (rk / m - 1)
Q.append(mc(T, 2,
    r'一名 $48.0$ kg 的學生站在升降機內以 kg 為刻度的磅上（顯示的數值 $=\dfrac{\text{作用於磅的力}}{9.81}$）。某段時間內，磅顯示 $52.0$ kg。升降機在這段時間的加速度是多少？',
    r'A student of mass $48.0$ kg stands on a scale calibrated in kg in a lift (value shown $=\dfrac{\text{force on the scale}}{9.81}$). For some time the scale shows $52.0$ kg. What is the acceleration of the lift during this time?',
    ('%s %s，向上' % (sf(a), A2), '%s %s upwards' % (sf(a), A2)),
    [('%s %s，向下' % (sf(a), A2), '%s %s downwards' % (sf(a), A2)),
     ('%s %s，向上' % (sf(rk - m), A2), '%s %s upwards' % (sf(rk - m), A2)),
     ('%s %s，向上' % (sf(G * (rk - m) / rk), A2), '%s %s upwards' % (sf(G * (rk - m) / rk), A2))],
    r'$R=52.0\times9.81=%s$ N，$mg=48.0\times9.81=%s$ N。$a=\dfrac{%s-%s}{48.0}=%s$ %s，向上。$4.00$ 是直接用 kg 差當加速度；$%s$ 是錯除以 52.0。' % (sf(rk * G), sf(m * G), sf(rk * G), sf(m * G), sf(a), A2, sf(G * (rk - m) / rk)),
    r'$R=52.0\times9.81=%s$ N, $mg=48.0\times9.81=%s$ N. $a=\dfrac{%s-%s}{48.0}=%s$ %s upwards. $4.00$ wrongly takes the difference in kg as the acceleration; $%s$ divides by 52.0 by mistake.' % (sf(rk * G), sf(m * G), sf(rk * G), sf(m * G), sf(a), A2, sf(G * (rk - m) / rk))))

# L19 易：加速度 g/2 向下
Q.append(mc(T, 1,
    r'一個物體掛在升降機天花板下的彈簧秤上。升降機靜止時，彈簧秤的讀數為 20 N。升降機以 $\dfrac{g}{2}$ 的加速度向下加速時，彈簧秤的讀數是多少？',
    r'An object hangs from a spring balance fixed to the ceiling of a lift. When the lift is at rest, the spring balance reads 20 N. What is the reading when the lift accelerates downwards at $\dfrac{g}{2}$?',
    '10 N', ['20 N', '30 N', '0 N'],
    r'$mg=20$ N。$T=m\left(g-\dfrac{g}{2}\right)=\dfrac{mg}{2}=10$ N。30 N 是方向弄錯；0 N 只在自由下墜（加速度 $g$）時出現。',
    r'$mg=20$ N. $T=m\left(g-\dfrac{g}{2}\right)=\dfrac{mg}{2}=10$ N. 30 N uses the wrong direction; 0 N only occurs in free fall (acceleration $g$).'))

# L20 中：v–t 圖（向上為正，有正負）
Q.append(mc(T, 2,
    r'下圖顯示一部升降機的速度–時間線圖（取向上為正）。站在升降機內磅秤上的乘客，在以下哪些時段磅秤讀數小於其重量？\\(1) $t=6$ s 至 $t=8$ s\\(2) $t=8$ s 至 $t=10$ s\\(3) $t=10$ s 至 $t=12$ s',
    r'The graph shows the velocity–time graph of a lift (upwards positive). During which of the following intervals is the scale reading of a passenger standing on a scale in the lift less than his weight?\\(1) from $t=6$ s to $t=8$ s\\(2) from $t=8$ s to $t=10$ s\\(3) from $t=10$ s to $t=12$ s',
    st('13'), [st('1'), st('3'), st('123')],
    r'讀數小於重量 $\Leftrightarrow$ 加速度向下（斜率為負）。(1) 6–8 s：斜率 $-2$ %s ✓；(2) 8–10 s：靜止，$R=mg$ ✗；(3) 10–12 s：$v$ 由 0 變為 $-3$ %s，斜率負 ✓（向下加速）。只選 (1) 是忽略了速度為負的一段。' % (A2, MS),
    r'Reading less than weight $\Leftrightarrow$ downward acceleration (negative slope). (1) 6–8 s: slope $-2$ %s ✓; (2) 8–10 s: at rest, $R=mg$ ✗; (3) 10–12 s: $v$ goes from 0 to $-3$ %s, negative slope ✓ (speeding up downwards). Choosing (1) only overlooks the part with negative velocity.' % (A2, MS),
    fig=graph(14, 1, -4, 5, 1, TS, VT, lines=[[(0, 0), (2, 4), (6, 4), (8, 0), (10, 0), (12, -3), (14, -3)]], kx=2, ky=1, c=0.42)))

# L21 難：讀數 → 位移
m, Rr, t = 58, 640, 3.0
a = (Rr - m * G) / m
sd = 0.5 * a * t ** 2
Q.append(mc(T, 3,
    r'一名 %d kg 的乘客站在升降機內的磅秤上。升降機由靜止開始向上移動，首 $%.1f$ s 內磅秤的讀數保持在 %d N。升降機在這 $%.1f$ s 內上升了多少？%s' % (m, t, Rr, t, GZ),
    r'A passenger of mass %d kg stands on a scale in a lift. The lift starts from rest and moves upwards; during the first $%.1f$ s the scale reading stays at %d N. How far does the lift rise in these $%.1f$ s?%s' % (m, t, Rr, t, GE),
    '%s m' % sf(sd), ['%s m' % sf(a * t ** 2), '%s m' % sf(0.5 * Rr / m * t ** 2), '%s m' % sf(a * t)],
    r'$a=\dfrac{%d-%d\times9.81}{%d}=%s$ %s；$s=\dfrac{1}{2}at^2=\dfrac{1}{2}(%s)(%.1f)^2=%s$ m。%s m 漏了 $\dfrac{1}{2}$；%s m 是用 $\dfrac{R}{m}$ 作加速度；%s 只是 $at$（速度數值）。' % (Rr, m, m, sf(a), A2, sf(a), t, sf(sd), sf(a * t ** 2), sf(0.5 * Rr / m * t ** 2), sf(a * t)),
    r'$a=\dfrac{%d-%d\times9.81}{%d}=%s$ %s; $s=\dfrac{1}{2}at^2=\dfrac{1}{2}(%s)(%.1f)^2=%s$ m. %s m omits the $\dfrac{1}{2}$; %s m uses $\dfrac{R}{m}$ as the acceleration; %s is just $at$ (a speed value).' % (Rr, m, m, sf(a), A2, sf(a), t, sf(sd), sf(a * t ** 2), sf(0.5 * Rr / m * t ** 2), sf(a * t))))

# L23 易：方程
Q.append(mc(T, 1,
    r'質量為 $m$ 的乘客站在升降機內的磅秤上，升降機以加速度 $a$ 向上加速。$R$ 為磅秤對乘客的正向反作用力。以下哪條方程正確？',
    r'A passenger of mass $m$ stands on a scale in a lift which accelerates upwards with acceleration $a$. $R$ is the normal reaction of the scale on the passenger. Which equation is correct?',
    both('$R-mg=ma$'), [both('$mg-R=ma$'), both('$R=ma$'), both('$R+mg=ma$')],
    r'作用於乘客的力：$R$（向上）、$mg$（向下）。加速度向上，所以合力 $R-mg=ma$。$R=ma$ 漏了重量；$mg-R=ma$ 是加速度向下時的方程。',
    r'Forces on the passenger: $R$ (up) and $mg$ (down). The acceleration is upwards, so the net force $R-mg=ma$. $R=ma$ leaves out the weight; $mg-R=ma$ applies when the acceleration is downwards.'))

# L24 中：疊放箱子
mA, mB, a = 3.0, 5.0, 2.0
Rf = (mA + mB) * (G + a)
Q.append(mc(T, 2,
    r'如圖所示，$3.0$ kg 的箱子 A 疊放在 $5.0$ kg 的箱子 B 上，B 放在升降機的地板上。升降機以 $%.1f$ %s 向上加速。地板對 B 的力是多少？%s' % (a, A2, GZ),
    r'As shown, box A of mass $3.0$ kg is stacked on box B of mass $5.0$ kg, which rests on the floor of a lift. The lift accelerates upwards at $%.1f$ %s. What is the force exerted by the floor on B?%s' % (a, A2, GE),
    N(Rf), [N(mB * (G + a)), N((mA + mB) * G), N(mA * (G + a))],
    r'把 A 和 B 看成一個整體（$8.0$ kg）：$R-8.0g=8.0a\Rightarrow R=8.0(9.81+%.1f)=%s$ N。%s 漏了 A 的質量；%s 是靜止時的值；%s 是 B 對 A 的力。' % (a, sf(Rf), N(mB * (G + a)), N((mA + mB) * G), N(mA * (G + a))),
    r'Treat A and B as one system ($8.0$ kg): $R-8.0g=8.0a\Rightarrow R=8.0(9.81+%.1f)=%s$ N. %s ignores the mass of A; %s is the value at rest; %s is the force of B on A.' % (a, sf(Rf), N(mB * (G + a)), N((mA + mB) * G), N(mA * (G + a))),
    **figs(lift, 'stack', arrows=[(r'$%.1f$ %s' % (a, A2), 'up')])))

# L25 中：自由下墜中放開筆
Q.append(mc(T, 2,
    r'一部升降機的鋼纜斷了，升降機自由下墜（不計空氣阻力）。升降機內的乘客把手中的筆放開。在升降機撞到地面之前，相對於乘客，筆會',
    r'The cable of a lift breaks and the lift falls freely (neglect air resistance). A passenger in the lift releases a pen from his hand. Before the lift hits the ground, relative to the passenger, the pen will',
    ('留在原位，不會落向地板。', 'stay where it is and not fall to the floor.'),
    [('以加速度 $g$ 落向地板。', 'fall to the floor with acceleration $g$.'),
     ('向上飄向天花板。', 'drift up to the ceiling.'),
     ('以加速度 $\\dfrac{g}{2}$ 落向地板。', 'fall to the floor with acceleration $\\dfrac{g}{2}$.')],
    r'筆、乘客和升降機都只受重力，加速度同為 $g$（向下），三者的速度一樣，所以相對於乘客筆保持靜止。「以 $g$ 落下」是以地面為參考，而不是相對於乘客。',
    r'The pen, the passenger and the lift are all acted on by gravity only, so they all have the same acceleration $g$ downwards and the same velocity; relative to the passenger the pen stays at rest. ``Falls with $g$’’ is relative to the ground, not to the passenger.'))

# L26 難：讀數–時間圖（向下）判斷
m = 50
r1, r2, r3 = 430.5, 490.5, 550.5
a1 = (m * G - r1) / m
v2 = a1 * 2
Q.append(mc(T, 3,
    r'一名 %d kg 的乘客站在升降機內的磅秤上。升降機由靜止開始向下移動，下圖顯示磅秤讀數 $R$ 隨時間 $t$ 的變化。以下哪些陳述正確？%s\\(1) 首 2 s 內升降機加速度的大小為 $%s$ %s。\\(2) 升降機在 $t=2$ s 的速率為 $%s$ %s。\\(3) 最後一段讀數大於 $490.5$ N，因為升降機在該段向上移動。' % (m, GZ, sf(a1), A2, sf(v2), MS),
    r'A passenger of mass %d kg stands on a scale in a lift. The lift starts from rest and moves downwards. The graph shows how the scale reading $R$ varies with time $t$. Which of the following statements are correct?%s\\(1) The magnitude of the acceleration of the lift in the first 2 s is $%s$ %s.\\(2) The speed of the lift at $t=2$ s is $%s$ %s.\\(3) In the last stage the reading is greater than $490.5$ N because the lift moves upwards.' % (m, GE, sf(a1), A2, sf(v2), MS),
    st('12'), [st('1'), st('123'), st('23')],
    r'$mg=490.5$ N。(1) $a=\dfrac{490.5-430.5}{50}=%s$ %s ✓。(2) $v=at=%s\times2=%s$ %s ✓。(3) 最後一段 $a=\dfrac{550.5-490.5}{50}=%s$ %s 向上，升降機仍向下移動，只是在減速（2 s 後剛好停下）✗。' % (sf(a1), A2, sf(a1), sf(v2), MS, sf((r3 - m * G) / m), A2),
    r'$mg=490.5$ N. (1) $a=\dfrac{490.5-430.5}{50}=%s$ %s ✓. (2) $v=at=%s\times2=%s$ %s ✓. (3) In the last stage $a=\dfrac{550.5-490.5}{50}=%s$ %s upwards; the lift is still moving downwards but slowing down (it stops after 2 s) ✗.' % (sf(a1), A2, sf(a1), sf(v2), MS, sf((r3 - m * G) / m), A2),
    fig=graph(11, 1, 0, 600, 100, TS, r'$R$ / N', steps=[(0, 2, r1, '430.5 N', 'below right'), (2, 8, r2, '490.5 N'), (8, 10, r3, '550.5 N')], kx=2, ky=2, c=0.5)))

# L27 易：磅秤量度甚麼
Q.append(mc(T, 1,
    r'一名乘客站在升降機內的磅秤上。磅秤的讀數顯示的是以下哪個力的大小？',
    r'A passenger stands on a scale in a lift. The scale reading shows the magnitude of which of the following forces?',
    ('乘客壓在磅秤上的力', 'the force exerted by the passenger on the scale'),
    [('地球對乘客的引力', 'the gravitational pull of the Earth on the passenger'),
     ('作用於乘客的合力', 'the net force acting on the passenger'),
     ('鋼纜對升降機的張力', 'the tension of the cable on the lift')],
    r'磅秤量度的是壓在它上面的力，即乘客對磅秤的力；按牛頓第三定律，它與磅秤對乘客的正向反作用力 $R$ 大小相等。只有在 $a=0$ 時它才等於重量。',
    r'A scale measures the force pressing on it, i.e. the force of the passenger on the scale; by Newton’s third law this equals in magnitude the normal reaction $R$ of the scale on the passenger. It equals the weight only when $a=0$.'))

# L28 中：彈簧秤判斷
Q.append(mc(T, 2,
    r'一個重量為 $W$ 的物體掛在升降機天花板下的彈簧秤上，$T$ 為彈簧秤對物體的拉力。升降機向下移動，並在減速。以下哪些陳述正確？\\(1) $T>W$\\(2) 作用於物體的合力向上。\\(3) $T$ 和 $W$ 是一對作用力與反作用力。',
    r'An object of weight $W$ hangs from a spring balance fixed to the ceiling of a lift. $T$ is the pull of the spring balance on the object. The lift moves downwards and is slowing down. Which of the following statements are correct?\\(1) $T>W$\\(2) The net force on the object is upwards.\\(3) $T$ and $W$ form an action–reaction pair.',
    st('12'), [st('1'), st('123'), st('23')],
    r'向下減速，加速度向上，所以合力向上 (2) ✓，$T>W$ (1) ✓。(3) ✗：$T$ 和 $W$ 都作用在物體上，而且大小不等，不是第三定律的一對；$W$ 的反作用力是物體對地球的引力。',
    r'Slowing down while moving down means the acceleration is upwards, so the net force is upwards (2) ✓ and $T>W$ (1) ✓. (3) ✗: $T$ and $W$ both act on the object and are unequal, so they are not a third-law pair; the reaction to $W$ is the pull of the object on the Earth.'))

# L29 中：v–t 負速度
m = 75
a = -2.4 / 1.5
R = m * (G + a)
Q.append(mc(T, 2,
    r'下圖顯示一部升降機的速度–時間線圖（取向上為正）。一名 %d kg 的乘客站在升降機內的磅秤上。在 $t=0$ 至 $t=1.5$ s 期間，磅秤的讀數是多少？%s' % (m, GZ),
    r'The graph shows the velocity–time graph of a lift (upwards positive). A passenger of mass %d kg stands on a scale in the lift. What is the scale reading from $t=0$ to $t=1.5$ s?%s' % (m, GE),
    N(R), [N(m * (G - a)), N(m * G), N(-m * a)],
    r'斜率 $a=\dfrac{-2.4-0}{1.5}=-1.6$ %s（向下，升降機向下加速）。$R=m(g+a)=%d(9.81-1.6)=%s$ N。%s 是忽略了負號；%s 是重量；%s 只是 $ma$ 的大小。' % (A2, m, sf(R), N(m * (G - a)), N(m * G), N(-m * a)),
    r'Slope $a=\dfrac{-2.4-0}{1.5}=-1.6$ %s (downwards: the lift speeds up downwards). $R=m(g+a)=%d(9.81-1.6)=%s$ N. %s ignores the negative sign; %s is the weight; %s is just the magnitude of $ma$.' % (A2, m, sf(R), N(m * (G - a)), N(m * G), N(-m * a)),
    fig=graph(8, 0.5, -2.8, 0.8, 0.4, TS, VT, lines=[[(0, 0), (1.5, -2.4), (6, -2.4), (8, 0)]], kx=2, ky=2, c=0.45)))

# L30 難：由停車距離求讀數
m, u, d = 62, 4.0, 5.0
a = u ** 2 / (2 * d)
R = m * (G - a)
Q.append(mc(T, 3,
    r'一部升降機以 $%.1f$ %s 向上移動，然後均勻地減速，在上升 $%.1f$ m 後停下。一名 %d kg 的乘客站在升降機內的磅秤上。減速期間磅秤的讀數是多少？%s' % (u, MS, d, m, GZ),
    r'A lift moving upwards at $%.1f$ %s decelerates uniformly and stops after rising a further $%.1f$ m. A passenger of mass %d kg stands on a scale in the lift. What is the scale reading during the deceleration?%s' % (u, MS, d, m, GE),
    N(R), [N(m * (G + a)), N(m * (G - u ** 2 / d)), N(m * a)],
    r'$v^2=u^2+2as\Rightarrow 0=%.1f^2-2a(%.1f)$，$a=%s$ %s（向下）。$R=m(g-a)=%d(9.81-%s)=%s$ N。%s 是方向弄錯；%s 是漏了公式中的 2；%s 只是 $ma$。' % (u, d, sf(a), A2, m, sf(a), sf(R), N(m * (G + a)), N(m * (G - u ** 2 / d)), N(m * a)),
    r'$v^2=u^2+2as\Rightarrow 0=%.1f^2-2a(%.1f)$, $a=%s$ %s (downwards). $R=m(g-a)=%d(9.81-%s)=%s$ N. %s uses the wrong direction; %s forgets the 2 in the equation; %s is just $ma$.' % (u, d, sf(a), A2, m, sf(a), sf(R), N(m * (G + a)), N(m * (G - u ** 2 / d)), N(m * a))))

# L31 中：繩最多承受的張力
Tm, m = 40, 3.5
amax = Tm / m - G
Q.append(mc(T, 2,
    r'一個 $3.5$ kg 的物體經一個彈簧秤以一條繩掛在升降機的天花板下（彈簧秤及繩的質量可略去不計），繩最多能承受 40 N 的張力。升降機向上加速時，在繩不斷的情況下最大的加速度是多少？%s' % GZ,
    r'An object of mass $3.5$ kg hangs from the ceiling of a lift by a string through a spring balance (the masses of the spring balance and the string are negligible). The string can withstand a maximum tension of 40 N. When the lift accelerates upwards, what is the maximum acceleration without breaking the string?%s' % GE,
    '%s %s' % (sf(amax), A2), ['%s %s' % (sf(Tm / m), A2), '%s %s' % (sf(G - amax), A2), '%s %s' % (sf(Tm / m + G), A2)],
    r'$T-mg=ma\Rightarrow a=\dfrac{40}{3.5}-9.81=%s$ %s。%s %s 漏了重量；%s %s 是 $g-a$；%s %s 是重量的方向弄錯。' % (sf(amax), A2, sf(Tm / m), A2, sf(G - amax), A2, sf(Tm / m + G), A2),
    r'$T-mg=ma\Rightarrow a=\dfrac{40}{3.5}-9.81=%s$ %s. %s %s leaves out the weight; %s %s is $g-a$; %s %s takes the weight in the wrong direction.' % (sf(amax), A2, sf(Tm / m), A2, sf(G - amax), A2, sf(Tm / m + G), A2),
    **figs(lift, 'hang', inner='3.5 kg', arrows=[('$a$', 'up')])))

# L32 難：大加速度向下，kg 磅
m, a = 60, 7.5
R = m * (G - a)
Q.append(mc(T, 3,
    r'一部升降機的制動系統失靈，升降機以 $%.1f$ %s 向下加速。一名 %d kg 的乘客站在以 kg 為刻度的磅上（顯示的數值 $=\dfrac{\text{作用於磅的力}}{9.81}$）。磅顯示的數值是多少？' % (a, A2, m),
    r'The braking system of a lift fails and the lift accelerates downwards at $%.1f$ %s. A passenger of mass %d kg stands on a scale calibrated in kg (value shown $=\dfrac{\text{force on the scale}}{9.81}$). What value does the scale show?' % (a, A2, m),
    '%s kg' % sf(R / G), ['%s kg' % sf(m * a / G), '%d.0 kg' % m, '%s kg' % sf(m * (G + a) / G)],
    r'$R=m(g-a)=%d(9.81-%.1f)=%s$ N，顯示 $\dfrac{%s}{9.81}=%s$ kg。%s kg 是 $\dfrac{ma}{g}$；%s kg 是方向弄錯。' % (m, a, sf(R), sf(R), sf(R / G), sf(m * a / G), sf(m * (G + a) / G)),
    r'$R=m(g-a)=%d(9.81-%.1f)=%s$ N, so the scale shows $\dfrac{%s}{9.81}=%s$ kg. %s kg is $\dfrac{ma}{g}$; %s kg uses the wrong direction.' % (m, a, sf(R), sf(R), sf(R / G), sf(m * a / G), sf(m * (G + a) / G))))

# L33 易：恆速，kg 秤
Q.append(mc(T, 1,
    r'升降機靜止時，一袋麪粉放在電子秤上顯示 $3.20$ kg。其後升降機以 $2.0$ %s 的恆定速率向上移動。電子秤顯示的數值是多少？' % MS,
    r'When a lift is at rest, a bag of flour on an electronic balance shows $3.20$ kg. The lift then moves upwards at a constant speed of $2.0$ %s. What value does the balance show?' % MS,
    '3.20 kg', ['%s kg' % sf(3.2 * (G + 2.0) / G), '%s kg' % sf(3.2 * (G - 2.0) / G), '0 kg'],
    r'恆速 $\Rightarrow a=0$，正向反作用力等於重量，顯示的數值不變，仍是 3.20 kg。其他選項是把速率 $2.0$ %s 當作加速度。' % MS,
    r'Constant velocity $\Rightarrow a=0$, so the normal reaction equals the weight and the value shown is unchanged at 3.20 kg. The other options wrongly treat the speed $2.0$ %s as an acceleration.' % MS))

# L34 易：讀數大於重量 → 加速度方向
Q.append(mc(T, 1,
    r'站在升降機內磅秤上的乘客發現磅秤讀數大於他的重量。升降機加速度的方向是',
    r'A passenger standing on a scale in a lift finds that the scale reading is greater than his weight. The acceleration of the lift is',
    ('向上。', 'upwards.'), [('向下。', 'downwards.'), ('零。', 'zero.'), ('一定與升降機速度方向相同。', 'always in the same direction as the velocity of the lift.')],
    r'$R>mg$，合力 $R-mg$ 向上，所以加速度向上。升降機可以是向上加速，也可以是向下減速，所以加速度不一定與速度同向。',
    r'$R>mg$, so the net force $R-mg$ is upwards and the acceleration is upwards. The lift may be speeding up upwards or slowing down downwards, so the acceleration need not be along the velocity.'))

# =====================================================================
#                         升降機  SQ（20）
# =====================================================================

# SQ1 易
m, a = 62, 1.2
Q.append(sq(T, 1,
    r'一名 %d kg 的乘客站在升降機內的磅秤上（磅秤以牛頓為單位）。%s' % (m, GZ),
    r'A passenger of mass %d kg stands on a scale (calibrated in newtons) in a lift.%s' % (m, GE),
    [P(1, 1, r'升降機靜止時，磅秤的讀數是多少？', r'What is the scale reading when the lift is at rest?',
       r'$R=mg=%d\times9.81=%s$ N \quad 1A' % (m, sf(m * G)), r'$R=mg=%d\times9.81=%s$ N \quad 1A' % (m, sf(m * G)), '1A'),
     P(2, 2, r'升降機由靜止開始以 $%.1f$ %s 向上加速。求磅秤的讀數。' % (a, A2), r'The lift starts from rest and accelerates upwards at $%.1f$ %s. Find the scale reading.' % (a, A2),
       r'$R-mg=ma$ \quad 1M\\$R=%d(9.81+%.1f)=%s$ N \quad 1A' % (m, a, sf(m * (G + a))), r'$R-mg=ma$ \quad 1M\\$R=%d(9.81+%.1f)=%s$ N \quad 1A' % (m, a, sf(m * (G + a))), '1M+1A'),
     P(1, 2, r'解釋為何乘客在 (b) 的情況下覺得自己「變重」。', r'Explain why the passenger feels ``heavier’’ in (b).',
       r'磅秤對他的正向反作用力大於他的重量（他感受到的是正向反作用力）。 \quad 1', r'The normal reaction from the scale on him is greater than his weight (what he feels is the normal reaction). \quad 1', '1')],
    **figs(lift, 'person', arrows=[(r'$%.1f$ %s' % (a, A2), 'up')])))

# SQ2 中：v–t 圖三段
m = 68
a1, a3 = 2.4 / 3, -2.4 / 4
h = 0.5 * 3 * 2.4 + 7 * 2.4 + 0.5 * 4 * 2.4
Q.append(sq(T, 2,
    r'一部升降機由地面由靜止開始向上移動，其速度–時間線圖如下（取向上為正）。一名 %d kg 的乘客站在升降機內的磅秤上。%s' % (m, GZ),
    r'A lift starts from rest at the ground floor and moves upwards. Its velocity–time graph is shown below (upwards positive). A passenger of mass %d kg stands on a scale in the lift.%s' % (m, GE),
    [P(2, 2, r'求升降機在 $t=0$ 至 3 s 及 $t=10$ s 至 14 s 的加速度。', r'Find the acceleration of the lift from $t=0$ to 3 s and from $t=10$ s to 14 s.',
       r'$a_1=\dfrac{2.4}{3}=%s$ %s \quad 1A\\$a_3=\dfrac{0-2.4}{4}=%s$ %s（即向下 $%s$ %s） \quad 1A' % (sf(a1, 2), A2, sf(a3, 2), A2, sf(-a3, 2), A2),
       r'$a_1=\dfrac{2.4}{3}=%s$ %s \quad 1A\\$a_3=\dfrac{0-2.4}{4}=%s$ %s (i.e. $%s$ %s downwards) \quad 1A' % (sf(a1, 2), A2, sf(a3, 2), A2, sf(-a3, 2), A2), '1A+1A'),
     P(3, 3, r'求三段時間內磅秤的讀數。', r'Find the scale reading in each of the three stages.',
       r'0–3 s：$R=%d(9.81+%s)=%s$ N \quad 1A\\3–10 s：$R=mg=%s$ N \quad 1A\\10–14 s：$R=%d(9.81-%s)=%s$ N \quad 1A' % (m, sf(a1, 2), sf(m * (G + a1)), sf(m * G), m, sf(-a3, 2), sf(m * (G + a3))),
       r'0–3 s: $R=%d(9.81+%s)=%s$ N \quad 1A\\3–10 s: $R=mg=%s$ N \quad 1A\\10–14 s: $R=%d(9.81-%s)=%s$ N \quad 1A' % (m, sf(a1, 2), sf(m * (G + a1)), sf(m * G), m, sf(-a3, 2), sf(m * (G + a3))), '3A'),
     P(2, 2, r'求升降機在 14 s 內上升的高度。', r'Find the height risen by the lift in the 14 s.',
       r'高度 = 線下面積 $=\dfrac{1}{2}(3)(2.4)+7(2.4)+\dfrac{1}{2}(4)(2.4)$ \quad 1M\\$=%s$ m \quad 1A' % sf(h), r'Height = area under graph $=\dfrac{1}{2}(3)(2.4)+7(2.4)+\dfrac{1}{2}(4)(2.4)$ \quad 1M\\$=%s$ m \quad 1A' % sf(h), '1M+1A')],
    fig=graph(15, 1, 0, 3.2, 0.4, TS, VT, lines=[[(0, 0), (3, 2.4), (10, 2.4), (14, 0)]], kx=2, ky=2, c=0.42)))

# SQ3 中：讀數–時間圖（向下）
m = 40
r1, r2, r3 = 332.4, 392.4, 432.4
a1 = (m * G - r1) / m
a3 = (r3 - m * G) / m
v = a1 * 2
t3 = v / a3
dist = 0.5 * 2 * v + 6 * v + 0.5 * t3 * v
assert abs(t3 - 3) < 1e-9
Q.append(sq(T, 2,
    r'一名 %d kg 的學生站在升降機內的磅秤上。升降機由靜止開始向下移動，最後停下。下圖顯示磅秤讀數 $R$ 隨時間 $t$ 的變化。%s' % (m, GZ),
    r'A student of mass %d kg stands on a scale in a lift. The lift starts from rest, moves downwards and finally stops. The graph shows how the scale reading $R$ varies with time $t$.%s' % (m, GE),
    [P(2, 2, r'求升降機在 $t=0$ 至 2 s 的加速度。', r'Find the acceleration of the lift from $t=0$ to 2 s.',
       r'$mg-R=ma$：$%s-%s=%d\,a$ \quad 1M\\$a=%s$ %s，向下 \quad 1A' % (sf(m * G, 4), sf(r1, 4), m, sf(a1, 2), A2), r'$mg-R=ma$: $%s-%s=%d\,a$ \quad 1M\\$a=%s$ %s downwards \quad 1A' % (sf(m * G, 4), sf(r1, 4), m, sf(a1, 2), A2), '1M+1A'),
     P(1, 1, r'升降機的最高速率是多少？', r'What is the maximum speed of the lift?',
       r'$v=at=%s\times2=%s$ %s \quad 1A' % (sf(a1, 2), sf(v, 2), MS), r'$v=at=%s\times2=%s$ %s \quad 1A' % (sf(a1, 2), sf(v, 2), MS), '1A'),
     P(1, 2, r'解釋為何在 $t=8$ s 至 11 s 期間讀數大於學生的重量。', r'Explain why the reading is greater than the weight of the student from $t=8$ s to 11 s.',
       r'升降機向下移動而減速，加速度向上，所以合力向上，$R>mg$。 \quad 1', r'The lift moves downwards and slows down, so the acceleration (and net force) is upwards, giving $R>mg$. \quad 1', '1'),
     P(2, 2, r'求升降機在這 11 s 內移動的總距離。', r'Find the total distance moved by the lift in the 11 s.',
       r'$s=\dfrac{1}{2}(2)(%s)+6(%s)+\dfrac{1}{2}(3)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(v, 2), sf(v, 2), sf(v, 2), sf(dist)), r'$s=\dfrac{1}{2}(2)(%s)+6(%s)+\dfrac{1}{2}(3)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(v, 2), sf(v, 2), sf(v, 2), sf(dist)), '1M+1A')],
    fig=graph(12, 1, 0, 500, 50, TS, r'$R$ / N', steps=[(0, 2, r1, '332.4 N', 'below right'), (2, 8, r2, '392.4 N'), (8, 11, r3, '432.4 N')], kx=2, ky=2, c=0.4)))

# SQ4 易：彈簧秤讀數表
m = 1.50
accs = [0, 2.0, -1.0]
rd = [sf(m * (G + x), 4) for x in accs]
Q.append(sq(T, 1,
    r'一個 $1.50$ kg 的砝碼掛在升降機天花板下的彈簧秤上。下表記錄了升降機在三個階段中彈簧秤的讀數。%s' % GZ,
    r'A mass of $1.50$ kg hangs from a spring balance fixed to the ceiling of a lift. The table shows the readings of the spring balance in three stages of the motion of the lift.%s' % GE,
    [P(1, 1, r'在哪一個階段，升降機可能以恆速移動？', r'In which stage could the lift be moving at constant velocity?',
       r'階段 I（讀數等於重量 $1.50\times9.81=%s$ N） \quad 1A' % sf(m * G, 4), r'Stage I (reading equals the weight $1.50\times9.81=%s$ N) \quad 1A' % sf(m * G, 4), '1A'),
     P(2, 2, r'求升降機在階段 II 的加速度。', r'Find the acceleration of the lift in stage II.',
       r'$T-mg=ma$：$%s-%s=1.50a$ \quad 1M\\$a=%s$ %s，向上 \quad 1A' % (rd[1], sf(m * G, 4), sf((float(rd[1]) - m * G) / m, 2), A2), r'$T-mg=ma$: $%s-%s=1.50a$ \quad 1M\\$a=%s$ %s upwards \quad 1A' % (rd[1], sf(m * G, 4), sf((float(rd[1]) - m * G) / m, 2), A2), '1M+1A'),
     P(2, 2, r'描述升降機在階段 III 兩種可能的運動。', r'Describe two possible motions of the lift in stage III.',
       r'讀數小於重量，加速度向下： \\向上移動而減速 \quad 1\\向下移動而加速 \quad 1', r'The reading is less than the weight, so the acceleration is downwards:\\moving upwards and slowing down \quad 1\\moving downwards and speeding up \quad 1', '1+1')],
    **tfig([('階段', ['I', 'II', 'III']), ('彈簧秤讀數 / N', rd)], [('Stage', ['I', 'II', 'III']), ('reading / N', rd)])))

# SQ5 難：鋼纜最大張力
M0, Tm, a, mp = 1200, 2.0e4, 1.0, 70
T1 = M0 * (G + a)
Mmax = Tm / (G + a)
npass = math.floor((Mmax - M0) / mp)
Q.append(sq(T, 3,
    r'一部空載時質量為 %d kg 的升降機由鋼纜拉動，鋼纜最多能承受 $2.0\times10^{4}$ N 的張力。升降機啟動向上時的加速度為 $%.1f$ %s。%s' % (M0, a, A2, GZ),
    r'A lift of mass %d kg when empty is pulled by a cable which can withstand a maximum tension of $2.0\times10^{4}$ N. When the lift starts moving upwards its acceleration is $%.1f$ %s.%s' % (M0, a, A2, GE),
    [P(2, 2, r'求空載升降機啟動向上時鋼纜的張力。', r'Find the tension in the cable when the empty lift starts moving upwards.',
       r'$T-Mg=Ma$ \quad 1M\\$T=%d(9.81+%.1f)=%s$ N \quad 1A' % (M0, a, sci(T1)), r'$T-Mg=Ma$ \quad 1M\\$T=%d(9.81+%.1f)=%s$ N \quad 1A' % (M0, a, sci(T1)), '1M+1A'),
     P(3, 3, r'每名乘客的平均質量為 %d kg。升降機最多可載多少名乘客？' % mp, r'The average mass of a passenger is %d kg. What is the maximum number of passengers the lift can carry?' % mp,
       r'最大總質量 $=\dfrac{2.0\times10^{4}}{9.81+%.1f}=%s$ kg \quad 1M\\乘客總質量 $\le%s-%d=%s$ kg \quad 1M\\$\dfrac{%s}{%d}=%s$，最多 %d 人 \quad 1A' % (a, sf(Mmax, 4), sf(Mmax, 4), M0, sf(Mmax - M0), sf(Mmax - M0), mp, sf((Mmax - M0) / mp), npass),
       r'Maximum total mass $=\dfrac{2.0\times10^{4}}{9.81+%.1f}=%s$ kg \quad 1M\\Mass of passengers $\le%s-%d=%s$ kg \quad 1M\\$\dfrac{%s}{%d}=%s$, so at most %d passengers \quad 1A' % (a, sf(Mmax, 4), sf(Mmax, 4), M0, sf(Mmax - M0), sf(Mmax - M0), mp, sf((Mmax - M0) / mp), npass), '1M+1M+1A'),
     P(1, 2, r'除了向上加速外，升降機在哪種運動時鋼纜張力也會大於總重量？', r'Apart from accelerating upwards, in which other motion is the tension greater than the total weight?',
       r'向下移動而減速（加速度向上）。 \quad 1', r'Moving downwards and slowing down (acceleration upwards). \quad 1', '1')]))

# SQ6 中：kg 磅
m, a = 56, 0.9
R = m * (G - a)
a2 = G * (61 / m - 1)
Q.append(sq(T, 2,
    r'一名 %d kg 的學生站在升降機內的浴室磅上。浴室磅以 kg 為刻度：顯示的數值 $=\dfrac{\text{作用於磅的力}}{9.81}$。' % m,
    r'A student of mass %d kg stands on a bathroom scale in a lift. The scale is calibrated in kg: value shown $=\dfrac{\text{force on the scale}}{9.81}$.' % m,
    [P(3, 3, r'升降機以 $%.1f$ %s 向下加速。求浴室磅顯示的數值。' % (a, A2), r'The lift accelerates downwards at $%.1f$ %s. Find the value shown by the scale.' % (a, A2),
       r'$mg-R=ma$ \quad 1M\\$R=%d(9.81-%.1f)=%s$ N \quad 1A\\顯示 $\dfrac{%s}{9.81}=%s$ kg \quad 1A' % (m, a, sf(R), sf(R), sf(R / G)),
       r'$mg-R=ma$ \quad 1M\\$R=%d(9.81-%.1f)=%s$ N \quad 1A\\Value shown $=\dfrac{%s}{9.81}=%s$ kg \quad 1A' % (m, a, sf(R), sf(R), sf(R / G)), '1M+2A'),
     P(1, 2, r'解釋為何浴室磅在升降機加速時不能正確顯示學生的質量。', r'Explain why the scale does not show the mass of the student correctly when the lift accelerates.',
       r'浴室磅量度的是壓在它上面的力；加速時這個力不等於重量 $mg$，但磅仍除以 9.81。 \quad 1', r'The scale measures the force on it; when accelerating this force is not equal to the weight $mg$, but the scale still divides by 9.81. \quad 1', '1'),
     P(2, 2, r'某段時間內浴室磅顯示 61 kg。求升降機加速度的大小及方向。', r'At another time the scale shows 61 kg. Find the magnitude and direction of the acceleration of the lift.',
       r'$61\times9.81-%d\times9.81=%d\,a$ \quad 1M\\$a=%s$ %s，向上 \quad 1A' % (m, m, sf(a2), A2), r'$61\times9.81-%d\times9.81=%d\,a$ \quad 1M\\$a=%s$ %s upwards \quad 1A' % (m, m, sf(a2), A2), '1M+1A')],
    **figs(lift, 'person', arrows=[(r'$%.1f$ %s' % (a, A2), 'down')])))

# SQ7 中：鋼纜斷 / 緊急制動
m = 70
R2 = m * (G + 2 * G)
Q.append(sq(T, 2,
    r'一名 %d kg 的乘客站在升降機內的磅秤上。升降機的鋼纜突然斷了，升降機自由下墜（不計空氣阻力）。%s' % (m, GZ),
    r'A passenger of mass %d kg stands on a scale in a lift. The cable of the lift suddenly breaks and the lift falls freely (neglect air resistance).%s' % (m, GE),
    [P(2, 2, r'自由下墜期間磅秤的讀數是多少？解釋你的答案。', r'What is the scale reading during the free fall? Explain your answer.',
       r'0 \quad 1A\\乘客的加速度為 $g$，$mg-R=mg$，所以 $R=0$。 \quad 1', r'0 \quad 1A\\The passenger accelerates at $g$: $mg-R=mg$, so $R=0$. \quad 1', '1A+1'),
     P(1, 1, r'乘客在自由下墜期間放開手中的鎖匙。相對於升降機，鎖匙的加速度是多少？', r'During the free fall the passenger releases a key. What is the acceleration of the key relative to the lift?',
       r'零（鎖匙和升降機的加速度都是 $g$）。 \quad 1A', r'Zero (both the key and the lift accelerate at $g$). \quad 1A', '1A'),
     P(3, 3, r'其後緊急制動器啟動，令向下移動的升降機以 $2g$ 的大小減速。求這段時間磅秤的讀數，並把它表示為乘客重量的倍數。', r'Then the emergency brake acts and the lift, still moving downwards, decelerates at $2g$. Find the scale reading during this time and express it as a multiple of the weight of the passenger.',
       r'加速度向上 $2g$：$R-mg=m(2g)$ \quad 1M\\$R=3mg=3(%d)(9.81)=%s$ N \quad 1A\\即重量的 3 倍 \quad 1A' % (m, sf(R2)), r'Acceleration $2g$ upwards: $R-mg=m(2g)$ \quad 1M\\$R=3mg=3(%d)(9.81)=%s$ N \quad 1A\\i.e. 3 times the weight \quad 1A' % (m, sf(R2)), '1M+2A')]))

# SQ8 難：力感應器數據
m = 1.00
f1, f2, f3 = 11.31, 9.81, 8.81
a1, a3 = f1 - f2, f2 - f3
v = a1 * 2
t3 = v / a3
H = 0.5 * 2 * v + 10 * v + 0.5 * t3 * v
assert abs(t3 - 3) < 1e-9
Q.append(sq(T, 3,
    r'一名學生把 $1.00$ kg 的砝碼掛在力感應器下，再把力感應器固定在升降機的天花板上，用數據記錄器記錄拉力 $F$。升降機由地下靜止開始向上移動，最後在某一層停下。下圖顯示 $F$ 隨時間 $t$ 的變化。%s' % GZ,
    r'A student hangs a $1.00$ kg mass from a force sensor fixed to the ceiling of a lift and uses a data-logger to record the pull $F$. The lift starts from rest at the ground floor, moves upwards and finally stops at a certain floor. The graph shows how $F$ varies with time $t$.%s' % GE,
    [P(2, 2, r'求升降機在首 2 s 的加速度。', r'Find the acceleration of the lift in the first 2 s.',
       r'$F-mg=ma$：$11.31-9.81=1.00a$ \quad 1M\\$a=%s$ %s（向上） \quad 1A' % (sf(a1, 2), A2), r'$F-mg=ma$: $11.31-9.81=1.00a$ \quad 1M\\$a=%s$ %s (upwards) \quad 1A' % (sf(a1, 2), A2), '1M+1A'),
     P(1, 2, r'在 $t=2$ s 至 12 s 期間 $F=9.81$ N。一名同學說這表示升降機在這段時間靜止。你是否同意？解釋。', r'From $t=2$ s to 12 s, $F=9.81$ N. A classmate says that this shows the lift is at rest during this time. Do you agree? Explain.',
       r'不同意。$F=mg$ 只表示加速度為零，升降機以恆速 $%s$ %s 上升。 \quad 1' % (sf(v, 2), MS), r'No. $F=mg$ only shows zero acceleration; the lift moves up at a constant speed of $%s$ %s. \quad 1' % (sf(v, 2), MS), '1'),
     P(3, 3, r'求升降機上升的總高度。', r'Find the total height risen by the lift.',
       r'最高速率 $v=%s\times2=%s$ %s；最後一段 $a=9.81-8.81=1.0$ %s，需時 $\dfrac{%s}{1.0}=%s$ s \quad 1M\\$h=\dfrac{1}{2}(2)(%s)+10(%s)+\dfrac{1}{2}(%s)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(a1, 2), sf(v, 2), MS, A2, sf(v, 2), sf(t3, 2), sf(v, 2), sf(v, 2), sf(t3, 2), sf(v, 2), sf(H)),
       r'Maximum speed $v=%s\times2=%s$ %s; last stage $a=9.81-8.81=1.0$ %s, taking $\dfrac{%s}{1.0}=%s$ s \quad 1M\\$h=\dfrac{1}{2}(2)(%s)+10(%s)+\dfrac{1}{2}(%s)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(a1, 2), sf(v, 2), MS, A2, sf(v, 2), sf(t3, 2), sf(v, 2), sf(v, 2), sf(t3, 2), sf(v, 2), sf(H)), '2M+1A')],
    fig=graph(16, 1, 0, 12, 1, TS, r'$F$ / N', steps=[(0, 2, f1, '11.31 N', 'below right'), (2, 12, f2, '9.81 N'), (12, 15, f3, '8.81 N')], kx=2, ky=2, c=0.4)))

# SQ9 易：疊放箱子
mA, mB, a = 4.0, 6.0, 1.5
Q.append(sq(T, 1,
    r'如圖所示，$4.0$ kg 的箱子 A 疊放在 $6.0$ kg 的箱子 B 上，B 放在升降機的地板上。%s' % GZ,
    r'As shown, box A of mass $4.0$ kg is stacked on box B of mass $6.0$ kg, which rests on the floor of a lift.%s' % GE,
    [P(1, 1, r'升降機靜止時，B 對 A 的力是多少？', r'What is the force exerted by B on A when the lift is at rest?',
       r'$4.0\times9.81=%s$ N \quad 1A' % sf(mA * G), r'$4.0\times9.81=%s$ N \quad 1A' % sf(mA * G), '1A'),
     P(2, 2, r'升降機以 $%.1f$ %s 向上加速。求 B 對 A 的力。' % (a, A2), r'The lift accelerates upwards at $%.1f$ %s. Find the force exerted by B on A.' % (a, A2),
       r'$R_A-m_Ag=m_Aa$ \quad 1M\\$R_A=4.0(9.81+%.1f)=%s$ N \quad 1A' % (a, sf(mA * (G + a))), r'$R_A-m_Ag=m_Aa$ \quad 1M\\$R_A=4.0(9.81+%.1f)=%s$ N \quad 1A' % (a, sf(mA * (G + a))), '1M+1A'),
     P(2, 2, r'求此時地板對 B 的力。', r'Find the force exerted by the floor on B at this time.',
       r'$R-(10.0)g=(10.0)a$ \quad 1M\\$R=10.0(9.81+%.1f)=%s$ N \quad 1A' % (a, sf((mA + mB) * (G + a))), r'$R-(10.0)g=(10.0)a$ \quad 1M\\$R=10.0(9.81+%.1f)=%s$ N \quad 1A' % (a, sf((mA + mB) * (G + a))), '1M+1A')],
    **figs(lift, 'stack')))

# SQ10 中：速度數據表（向下為正）
m = 64
ts = [0, 1, 2, 3, 4, 5, 6, 7]
vs = [0, 0.8, 1.6, 2.4, 2.4, 2.4, 1.2, 0]
a1, a3 = 0.8, -1.2
Q.append(sq(T, 2,
    r'一部升降機由靜止開始向下移動。下表列出升降機在不同時刻的速率。升降機在 $t=0$ 至 3 s 及 $t=5$ s 至 7 s 均作勻加速運動。一名 %d kg 的乘客站在升降機內的磅秤上。%s' % (m, GZ),
    r'A lift starts from rest and moves downwards. The table shows the speed of the lift at different times. The lift has uniform acceleration from $t=0$ to 3 s and from $t=5$ s to 7 s. A passenger of mass %d kg stands on a scale in the lift.%s' % (m, GE),
    [P(1, 1, r'求升降機在 $t=0$ 至 3 s 的加速度。', r'Find the acceleration of the lift from $t=0$ to 3 s.',
       r'$a=\dfrac{2.4}{3}=0.80$ %s，向下 \quad 1A' % A2, r'$a=\dfrac{2.4}{3}=0.80$ %s downwards \quad 1A' % A2, '1A'),
     P(2, 2, r'求 $t=0$ 至 3 s 期間磅秤的讀數。', r'Find the scale reading from $t=0$ to 3 s.',
       r'$mg-R=ma$ \quad 1M\\$R=%d(9.81-0.80)=%s$ N \quad 1A' % (m, sf(m * (G - a1))), r'$mg-R=ma$ \quad 1M\\$R=%d(9.81-0.80)=%s$ N \quad 1A' % (m, sf(m * (G - a1))), '1M+1A'),
     P(2, 2, r'求 $t=5$ s 至 7 s 期間磅秤的讀數。', r'Find the scale reading from $t=5$ s to 7 s.',
       r'$a=\dfrac{0-2.4}{2}=1.2$ %s，向上 \quad 1M\\$R=%d(9.81+1.2)=%s$ N \quad 1A' % (A2, m, sf(m * (G - a3))), r'$a=\dfrac{0-2.4}{2}=1.2$ %s upwards \quad 1M\\$R=%d(9.81+1.2)=%s$ N \quad 1A' % (A2, m, sf(m * (G - a3))), '1M+1A')],
    **tfig([('$t$ / s', [str(x) for x in ts]), ('速率 / m s$^{-1}$', ['%g' % x for x in vs])],
           [('$t$ / s', [str(x) for x in ts]), ('speed / m s$^{-1}$', ['%g' % x for x in vs])], cw=0.95, hw=3.0)))

# SQ11 中：袋帶斷
m, Tb = 7.5, 85
a1, a2 = 1.2, 2.0
T1, T2 = m * (G + a1), m * (G + a2)
amax = Tb / m - G
Q.append(sq(T, 2,
    r'一個 $7.5$ kg 的購物袋以帶子掛在升降機牆上的掛鈎上（帶子豎直）。帶子最多能承受 %d N 的張力。%s' % (Tb, GZ),
    r'A shopping bag of mass $7.5$ kg hangs by its strap from a hook on the wall of a lift (the strap is vertical). The strap can withstand a maximum tension of %d N.%s' % (Tb, GE),
    [P(1, 1, r'升降機靜止時帶子的張力是多少？', r'What is the tension in the strap when the lift is at rest?',
       r'$7.5\times9.81=%s$ N \quad 1A' % sf(m * G), r'$7.5\times9.81=%s$ N \quad 1A' % sf(m * G), '1A'),
     P(3, 3, r'升降機先以 $%.1f$ %s 向上加速；其後在另一段行程中，升降機向下移動，並以 $%.1f$ %s 減速，停在地下。求兩段時間內帶子的張力，並指出帶子會在哪一段斷開。' % (a1, A2, a2, A2),
       r'The lift first accelerates upwards at $%.1f$ %s. Later it moves downwards and decelerates at $%.1f$ %s to stop at the ground floor. Find the tension in the strap in each stage and state in which stage the strap breaks.' % (a1, A2, a2, A2),
       r'向上加速：$T=7.5(9.81+%.1f)=%s$ N \quad 1A\\向下減速（加速度向上）：$T=7.5(9.81+%.1f)=%s$ N \quad 1A\\$%s$ N $>%d$ N，帶子在向下減速時斷開 \quad 1A' % (a1, sf(T1), a2, sf(T2), sf(T2), Tb),
       r'Accelerating up: $T=7.5(9.81+%.1f)=%s$ N \quad 1A\\Decelerating while moving down (acceleration up): $T=7.5(9.81+%.1f)=%s$ N \quad 1A\\$%s$ N $>%d$ N, so the strap breaks while decelerating downwards \quad 1A' % (a1, sf(T1), a2, sf(T2), sf(T2), Tb), '3A'),
     P(2, 2, r'帶子不斷的情況下，升降機向上加速度的最大值是多少？', r'What is the maximum upward acceleration of the lift without breaking the strap?',
       r'$%d-7.5g=7.5a$ \quad 1M\\$a=%s$ %s \quad 1A' % (Tb, sf(amax), A2), r'$%d-7.5g=7.5a$ \quad 1M\\$a=%s$ %s \quad 1A' % (Tb, sf(amax), A2), '1M+1A')]))
assert T1 < Tb < T2

# SQ12 難：兩讀數求質量和加速度
R1, R2 = 742, 578
mm = (R1 + R2) / (2 * G)
a = (R1 - R2) / (2 * mm)
Q.append(sq(T, 3,
    r'一名乘客站在升降機內的磅秤上。升降機由地下由靜止開始向上加速時，磅秤讀數為 %d N；升降機到達頂層前以相同大小的減速度減速時，讀數為 %d N。%s' % (R1, R2, GZ),
    r'A passenger stands on a scale in a lift. When the lift starts from rest at the ground floor and accelerates upwards, the scale reads %d N. When the lift decelerates with an acceleration of the same magnitude before reaching the top floor, the scale reads %d N.%s' % (R1, R2, GE),
    [P(1, 2, r'解釋為何第二個讀數較小。', r'Explain why the second reading is smaller.',
       r'減速時加速度向下，$R=m(g-a)<mg$；加速時 $R=m(g+a)>mg$。 \quad 1', r'When decelerating the acceleration is downwards, so $R=m(g-a)<mg$; when accelerating $R=m(g+a)>mg$. \quad 1', '1'),
     P(2, 2, r'求乘客的質量。', r'Find the mass of the passenger.',
       r'$%d+%d=2mg$ \quad 1M\\$m=%s$ kg \quad 1A' % (R1, R2, sf(mm)), r'$%d+%d=2mg$ \quad 1M\\$m=%s$ kg \quad 1A' % (R1, R2, sf(mm)), '1M+1A'),
     P(2, 2, r'求加速度的大小。', r'Find the magnitude of the acceleration.',
       r'$%d-%d=2ma$ \quad 1M\\$a=\dfrac{%d}{2\times%s}=%s$ %s \quad 1A' % (R1, R2, R1 - R2, sf(mm), sf(a), A2), r'$%d-%d=2ma$ \quad 1M\\$a=\dfrac{%d}{2\times%s}=%s$ %s \quad 1A' % (R1, R2, R1 - R2, sf(mm), sf(a), A2), '1M+1A'),
     P(1, 1, r'若升降機由頂層由靜止開始以相同大小的加速度向下加速，磅秤讀數是多少？', r'If the lift starts from rest at the top floor and accelerates downwards with an acceleration of the same magnitude, what is the scale reading?',
       r'%d N（加速度同樣向下，大小相同） \quad 1A' % R2, r'%d N (the acceleration is again downwards with the same magnitude) \quad 1A' % R2, '1A')]))

# SQ13 中：礦井升降籠
M, a1, a3, mm = 2500, 0.8, 1.0, 75
Ta, Td = M * (G - a1), M * (G + a3)
Q.append(sq(T, 2,
    r'礦場的升降籠連礦工的總質量為 %d kg，以鋼纜把它由地面降到礦井底。升降籠由靜止開始以 $%.1f$ %s 向下加速，然後以恆速下降，最後以 $%.1f$ %s 減速至停下。%s' % (M, a1, A2, a3, A2, GZ),
    r'A mine cage together with the miners has a total mass of %d kg. It is lowered by a cable from the surface to the bottom of a mine shaft. The cage starts from rest and accelerates downwards at $%.1f$ %s, then descends at constant speed, and finally decelerates at $%.1f$ %s to rest.%s' % (M, a1, A2, a3, A2, GE),
    [P(2, 2, r'求升降籠向下加速時鋼纜的張力。', r'Find the tension in the cable while the cage accelerates downwards.',
       r'$Mg-T=Ma$ \quad 1M\\$T=%d(9.81-%.1f)=%s$ N \quad 1A' % (M, a1, sci(Ta)), r'$Mg-T=Ma$ \quad 1M\\$T=%d(9.81-%.1f)=%s$ N \quad 1A' % (M, a1, sci(Ta)), '1M+1A'),
     P(2, 2, r'求升降籠減速時鋼纜的張力。', r'Find the tension in the cable while the cage decelerates.',
       r'加速度向上：$T-Mg=Ma$ \quad 1M\\$T=%d(9.81+%.1f)=%s$ N \quad 1A' % (M, a3, sci(Td)), r'Acceleration upwards: $T-Mg=Ma$ \quad 1M\\$T=%d(9.81+%.1f)=%s$ N \quad 1A' % (M, a3, sci(Td)), '1M+1A'),
     P(2, 2, r'一名 %d kg 的礦工站在籠內。求減速時籠底對他的正向反作用力。' % mm, r'A miner of mass %d kg stands in the cage. Find the normal reaction of the floor of the cage on him during the deceleration.' % mm,
       r'$R-mg=ma$ \quad 1M\\$R=%d(9.81+%.1f)=%s$ N \quad 1A' % (mm, a3, sf(mm * (G + a3))), r'$R-mg=ma$ \quad 1M\\$R=%d(9.81+%.1f)=%s$ N \quad 1A' % (mm, a3, sf(mm * (G + a3))), '1M+1A')]))

# SQ14 易：彈簧秤稱蘋果
m, a = 2.40, 1.5
Q.append(sq(T, 1,
    r'一名水果小販在升降機內用掛在天花板下的彈簧秤稱一袋 $2.40$ kg 的蘋果。%s' % GZ,
    r'A fruit seller weighs a $2.40$ kg bag of apples in a lift using a spring balance hung from the ceiling.%s' % GE,
    [P(1, 1, r'升降機靜止時，彈簧秤的讀數是多少？', r'What is the reading of the spring balance when the lift is at rest?',
       r'$2.40\times9.81=%s$ N \quad 1A' % sf(m * G), r'$2.40\times9.81=%s$ N \quad 1A' % sf(m * G), '1A'),
     P(2, 2, r'升降機向上移動，並以 $%.1f$ %s 減速。求彈簧秤的讀數。' % (a, A2), r'The lift moves upwards and decelerates at $%.1f$ %s. Find the reading of the spring balance.' % (a, A2),
       r'加速度向下：$mg-T=ma$ \quad 1M\\$T=2.40(9.81-%.1f)=%s$ N \quad 1A' % (a, sf(m * (G - a))), r'Acceleration downwards: $mg-T=ma$ \quad 1M\\$T=2.40(9.81-%.1f)=%s$ N \quad 1A' % (a, sf(m * (G - a))), '1M+1A'),
     P(1, 2, r'小販說蘋果在 (b) 的情況下「質量變少了」。評論他的說法。', r'The seller says that the apples ``have less mass’’ in (b). Comment on his statement.',
       r'不正確。質量（及重量）不變，只是彈簧秤對袋的拉力減小了。 \quad 1', r'Incorrect. The mass (and weight) is unchanged; only the pull of the spring balance on the bag is smaller. \quad 1', '1')],
    **figs(lift, 'hang', inner='2.40 kg')))

# SQ15 中：由 v–t 圖畫讀數–時間圖
m = 50
a1, a3 = 3.6 / 2, -3.6 / 3
R1, R2, R3 = m * (G + a1), m * G, m * (G + a3)
Q.append(sq(T, 2,
    r'下圖顯示一部升降機由靜止開始向上移動的速度–時間線圖（取向上為正）。一名 %d kg 的乘客站在升降機內的磅秤上。%s' % (m, GZ),
    r'The graph shows the velocity–time graph of a lift which starts from rest and moves upwards (upwards positive). A passenger of mass %d kg stands on a scale in the lift.%s' % (m, GE),
    [P(3, 4, r'求 $t=0$ 至 2 s、2 s 至 7 s 及 7 s 至 10 s 三段時間內磅秤的讀數。', r'Find the scale reading from $t=0$ to 2 s, from 2 s to 7 s and from 7 s to 10 s.',
       r'0–2 s：$a=1.8$ %s，$R=%d(9.81+1.8)=%s$ N \quad 1A\\2–7 s：$R=mg=%s$ N \quad 1A\\7–10 s：$a=-1.2$ %s，$R=%d(9.81-1.2)=%s$ N \quad 1A' % (A2, m, sf(R1, 4), sf(R2, 4), A2, m, sf(R3, 4)),
       r'0–2 s: $a=1.8$ %s, $R=%d(9.81+1.8)=%s$ N \quad 1A\\2–7 s: $R=mg=%s$ N \quad 1A\\7–10 s: $a=-1.2$ %s, $R=%d(9.81-1.2)=%s$ N \quad 1A' % (A2, m, sf(R1, 4), sf(R2, 4), A2, m, sf(R3, 4)), '3A'),
     P(2, 3, r'在 $t=0$ 至 10 s 期間，繪畫磅秤讀數 $R$ 隨時間 $t$ 變化的線圖，並標示各段的數值。', r'Sketch a graph showing how the scale reading $R$ varies with time $t$ from $t=0$ to 10 s, labelling the value of each stage.',
       r'三段水平線：0–2 s 為 %s N，2–7 s 為 %s N，7–10 s 為 %s N \quad 1\\數值及時間正確標示 \quad 1' % (sf(R1, 4), sf(R2, 4), sf(R3, 4)),
       r'Three horizontal lines: %s N for 0–2 s, %s N for 2–7 s, %s N for 7–10 s \quad 1\\Values and times correctly labelled \quad 1' % (sf(R1, 4), sf(R2, 4), sf(R3, 4)), '1+1')],
    fig=graph(11, 1, 0, 4.0, 0.4, TS, VT, lines=[[(0, 0), (2, 3.6), (7, 3.6), (10, 0)]], kx=2, ky=3, c=0.42)))

# SQ16 中：兩物體串掛
mP, mQ, a = 2.0, 3.0, 1.2
TY, TX = mQ * (G + a), (mP + mQ) * (G + a)
Q.append(sq(T, 2,
    r'如圖所示，$2.0$ kg 的物體 P 以繩 X 掛在升降機的天花板下，$3.0$ kg 的物體 Q 再以繩 Y 掛在 P 下。升降機以 $%.1f$ %s 向上加速。繩的質量可略去不計。%s' % (a, A2, GZ),
    r'As shown, object P of mass $2.0$ kg hangs from the ceiling of a lift by string X, and object Q of mass $3.0$ kg hangs below P by string Y. The lift accelerates upwards at $%.1f$ %s. The strings are light.%s' % (a, A2, GE),
    [P(2, 2, r'求繩 Y 的張力。', r'Find the tension in string Y.',
       r'對 Q：$T_Y-3.0g=3.0a$ \quad 1M\\$T_Y=3.0(9.81+%.1f)=%s$ N \quad 1A' % (a, sf(TY)), r'For Q: $T_Y-3.0g=3.0a$ \quad 1M\\$T_Y=3.0(9.81+%.1f)=%s$ N \quad 1A' % (a, sf(TY)), '1M+1A'),
     P(2, 2, r'求繩 X 的張力。', r'Find the tension in string X.',
       r'對 P 和 Q 整體：$T_X-5.0g=5.0a$ \quad 1M\\$T_X=5.0(9.81+%.1f)=%s$ N \quad 1A' % (a, sf(TX)), r'For P and Q together: $T_X-5.0g=5.0a$ \quad 1M\\$T_X=5.0(9.81+%.1f)=%s$ N \quad 1A' % (a, sf(TX)), '1M+1A'),
     P(1, 2, r'兩條繩能承受的最大張力相同。若升降機的加速度不斷增加，哪一條繩會先斷？解釋。', r'The two strings can withstand the same maximum tension. If the acceleration of the lift keeps increasing, which string breaks first? Explain.',
       r'X，因為 X 要承托 P 和 Q 兩者，張力總是較大。 \quad 1', r'X, because X supports both P and Q, so its tension is always larger. \quad 1', '1')],
    **figs(lift, 'hang2', arrows=[(r'$%.1f$ %s' % (a, A2), 'up')])))

# SQ17 難：舒適度設計
amax_up = 0.20 * G
amax_dn = 0.15 * G
vt = 5.0
Q.append(sq(T, 3,
    r'一部升降機的設計要求是：乘客感受到的正向反作用力不可大於其重量的 $1.20$ 倍，也不可小於其重量的 $0.85$ 倍。升降機在大廈內上升時的最高速率為 $5.0$ %s。%s' % (MS, GZ),
    r'A lift is designed so that the normal reaction on a passenger is never more than $1.20$ times, nor less than $0.85$ times, his weight. The maximum speed of the lift when going up the building is $5.0$ %s.%s' % (MS, GE),
    [P(2, 2, r'求升降機由靜止開始向上加速時加速度的最大值。', r'Find the maximum acceleration when the lift starts from rest and accelerates upwards.',
       r'$1.20mg-mg=ma$ \quad 1M\\$a=0.20g=%s$ %s \quad 1A' % (sf(amax_up), A2), r'$1.20mg-mg=ma$ \quad 1M\\$a=0.20g=%s$ %s \quad 1A' % (sf(amax_up), A2), '1M+1A'),
     P(2, 2, r'求升降機在上升途中減速停下時減速度的最大值。', r'Find the maximum deceleration when the lift slows down to stop on its way up.',
       r'加速度向下：$mg-0.85mg=ma$ \quad 1M\\$a=0.15g=%s$ %s \quad 1A' % (sf(amax_dn), A2), r'Acceleration downwards: $mg-0.85mg=ma$ \quad 1M\\$a=0.15g=%s$ %s \quad 1A' % (sf(amax_dn), A2), '1M+1A'),
     P(2, 3, r'求升降機由靜止加速至最高速率，以及由最高速率減速至停下所需的最短時間。', r'Find the shortest time for the lift to speed up from rest to its maximum speed, and to slow down from its maximum speed to rest.',
       r'加速：$\dfrac{5.0}{%s}=%s$ s \quad 1A\\減速：$\dfrac{5.0}{%s}=%s$ s \quad 1A' % (sf(amax_up), sf(vt / amax_up), sf(amax_dn), sf(vt / amax_dn)),
       r'Speeding up: $\dfrac{5.0}{%s}=%s$ s \quad 1A\\Slowing down: $\dfrac{5.0}{%s}=%s$ s \quad 1A' % (sf(amax_up), sf(vt / amax_up), sf(amax_dn), sf(vt / amax_dn)), '2A')]))

# SQ18 中：升降機與乘客的張力
M0, mp, Tn = 900, 60, 1.05e4
a = Tn / (M0 + mp) - G
Q.append(sq(T, 2,
    r'一部 %d kg 的升降機載着一名 %d kg 的乘客，乘客站在磅秤上（磅秤的質量可略去不計）。某時刻鋼纜的張力為 $1.05\times10^{4}$ N。%s' % (M0, mp, GZ),
    r'A lift of mass %d kg carries a passenger of mass %d kg standing on a scale (the mass of the scale is negligible). At a certain instant the tension in the cable is $1.05\times10^{4}$ N.%s' % (M0, mp, GE),
    [P(2, 2, r'求升降機在該時刻的加速度。', r'Find the acceleration of the lift at that instant.',
       r'$T-(M+m)g=(M+m)a$ \quad 1M\\$a=\dfrac{1.05\times10^{4}}{%d}-9.81=%s$ %s，向上 \quad 1A' % (M0 + mp, sf(a), A2), r'$T-(M+m)g=(M+m)a$ \quad 1M\\$a=\dfrac{1.05\times10^{4}}{%d}-9.81=%s$ %s upwards \quad 1A' % (M0 + mp, sf(a), A2), '1M+1A'),
     P(2, 2, r'求磅秤的讀數。', r'Find the scale reading.',
       r'$R=m(g+a)$ \quad 1M\\$=%d(9.81+%s)=%s$ N \quad 1A' % (mp, sf(a), sf(mp * (G + a))), r'$R=m(g+a)$ \quad 1M\\$=%d(9.81+%s)=%s$ N \quad 1A' % (mp, sf(a), sf(mp * (G + a))), '1M+1A'),
     P(1, 2, r'根據以上資料，能否判斷升降機正向上還是向下移動？解釋。', r'From the information above, can you tell whether the lift is moving upwards or downwards? Explain.',
       r'不能。加速度向上，升降機可以是向上加速或向下減速。 \quad 1', r'No. The acceleration is upwards, so the lift may be speeding up upwards or slowing down downwards. \quad 1', '1')]))

# SQ19 易：kg 磅讀數表
m = 40.0
Q.append(sq(T, 1,
    r'一名 $40.0$ kg 的小童站在升降機內以 kg 為刻度的浴室磅上（顯示的數值 $=\dfrac{\text{作用於磅的力}}{9.81}$）。下表列出在三段時間 X、Y、Z 中浴室磅顯示的數值。%s' % GZ,
    r'A child of mass $40.0$ kg stands on a bathroom scale calibrated in kg in a lift (value shown $=\dfrac{\text{force on the scale}}{9.81}$). The table shows the values shown by the scale during three time intervals X, Y and Z.%s' % GE,
    [P(2, 2, r'指出在 X、Y、Z 三段時間升降機加速度的方向（或指出加速度為零）。', r'State the direction of the acceleration of the lift (or state that it is zero) in X, Y and Z.',
       r'X：零；Y：向上；Z：向下 \quad 2（全對 2 分，對兩項 1 分）', r'X: zero; Y: upwards; Z: downwards \quad 2 (all correct 2, two correct 1)', '2'),
     P(2, 2, r'求 Y 期間升降機加速度的大小。', r'Find the magnitude of the acceleration of the lift during Y.',
       r'$44.0\times9.81-40.0\times9.81=40.0a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(G * 4 / 40), A2), r'$44.0\times9.81-40.0\times9.81=40.0a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(G * 4 / 40), A2), '1M+1A'),
     P(1, 1, r'寫出 Z 期間升降機一種可能的運動。', r'Write down one possible motion of the lift during Z.',
       r'向上移動而減速／向下移動而加速（任一） \quad 1', r'Moving upwards and slowing down / moving downwards and speeding up (either) \quad 1', '1')],
    **tfig([('時段', ['X', 'Y', 'Z']), ('顯示的數值 / kg', ['40.0', '44.0', '36.0'])],
           [('interval', ['X', 'Y', 'Z']), ('value shown / kg', ['40.0', '44.0', '36.0'])], cw=1.3, hw=3.2)))

# SQ20 易：落到地下前減速
m, u, t = 75, 3.5, 2.8
a = u / t
Q.append(sq(T, 1,
    r'一部升降機以 $%.1f$ %s 向下移動，接近地下時均勻地減速，在 $%.1f$ s 內停下。一名 %d kg 的乘客站在升降機內的磅秤上。%s' % (u, MS, t, m, GZ),
    r'A lift moving downwards at $%.1f$ %s slows down uniformly as it approaches the ground floor and stops in $%.1f$ s. A passenger of mass %d kg stands on a scale in the lift.%s' % (u, MS, t, m, GE),
    [P(1, 1, r'求升降機加速度的大小及方向。', r'Find the magnitude and direction of the acceleration of the lift.',
       r'$a=\dfrac{%.1f}{%.1f}=%s$ %s，向上 \quad 1A' % (u, t, sf(a), A2), r'$a=\dfrac{%.1f}{%.1f}=%s$ %s upwards \quad 1A' % (u, t, sf(a), A2), '1A'),
     P(2, 2, r'求減速期間磅秤的讀數。', r'Find the scale reading during the deceleration.',
       r'$R-mg=ma$ \quad 1M\\$R=%d(9.81+%s)=%s$ N \quad 1A' % (m, sf(a), sf(m * (G + a))), r'$R-mg=ma$ \quad 1M\\$R=%d(9.81+%s)=%s$ N \quad 1A' % (m, sf(a), sf(m * (G + a))), '1M+1A'),
     P(2, 2, r'求升降機在減速期間移動的距離。', r'Find the distance moved by the lift during the deceleration.',
       r'$s=\dfrac{u+v}{2}t=\dfrac{%.1f+0}{2}(%.1f)$ \quad 1M\\$=%s$ m \quad 1A' % (u, t, sf(u * t / 2)), r'$s=\dfrac{u+v}{2}t=\dfrac{%.1f+0}{2}(%.1f)$ \quad 1M\\$=%s$ m \quad 1A' % (u, t, sf(u * t / 2)), '1M+1A')],
    **figs(lift, 'person', arrows=[(r'$v$', 'down')])))

# =====================================================================
#                          升降機  S（13）
# =====================================================================


def S2(diff, marks, lines, zh, en, az, ae, **kw):
    Q.append(s(T, diff, marks, lines, zh, en, az, ae, **kw))


m, a = 48, 0.90
S2(1, 2, 3, r'一名 %d kg 的學生站在升降機內的磅秤上。升降機以 $%.2f$ %s 向上加速。求磅秤的讀數。%s' % (m, a, A2, GZ),
   r'A student of mass %d kg stands on a scale in a lift which accelerates upwards at $%.2f$ %s. Find the scale reading.%s' % (m, a, A2, GE),
   r'$R-mg=ma$ \quad 1M\\$R=%d(9.81+%.2f)=%s$ N \quad 1A' % (m, a, sf(m * (G + a))),
   r'$R-mg=ma$ \quad 1M\\$R=%d(9.81+%.2f)=%s$ N \quad 1A' % (m, a, sf(m * (G + a))))

M, a = 1100, 1.4
S2(2, 2, 3, r'一部總質量為 %d kg 的升降機向上移動，並以 $%.1f$ %s 減速。求鋼纜的張力。%s' % (M, a, A2, GZ),
   r'A lift of total mass %d kg moves upwards and decelerates at $%.1f$ %s. Find the tension in the cable.%s' % (M, a, A2, GE),
   r'加速度向下：$Mg-T=Ma$ \quad 1M\\$T=%d(9.81-%.1f)=%s$ N \quad 1A' % (M, a, sf(M * (G - a))),
   r'Acceleration downwards: $Mg-T=Ma$ \quad 1M\\$T=%d(9.81-%.1f)=%s$ N \quad 1A' % (M, a, sf(M * (G - a))))

m, a = 70, 1.1
R = m * (G - a)
S2(2, 3, 3, r'一名 %d kg 的乘客站在升降機內以 kg 為刻度的磅上（顯示的數值 $=\dfrac{\text{作用於磅的力}}{9.81}$）。升降機以 $%.1f$ %s 向下加速。求磅顯示的數值。' % (m, a, A2),
   r'A passenger of mass %d kg stands on a scale calibrated in kg in a lift (value shown $=\dfrac{\text{force on the scale}}{9.81}$). The lift accelerates downwards at $%.1f$ %s. Find the value shown by the scale.' % (m, a, A2),
   r'$mg-R=ma$ \quad 1M\\$R=%d(9.81-%.1f)=%s$ N \quad 1A\\顯示 $\dfrac{%s}{9.81}=%s$ kg \quad 1A' % (m, a, sf(R), sf(R), sf(R / G)),
   r'$mg-R=ma$ \quad 1M\\$R=%d(9.81-%.1f)=%s$ N \quad 1A\\Value shown $=\dfrac{%s}{9.81}=%s$ kg \quad 1A' % (m, a, sf(R), sf(R), sf(R / G)))

m, Rr = 1.6, 14.2
a = Rr / m - G
S2(1, 2, 3, r'一個 $1.6$ kg 的物體掛在升降機天花板下的彈簧秤上，彈簧秤的讀數為 $%.1f$ N。求升降機加速度的大小及方向。%s' % (Rr, GZ),
   r'An object of mass $1.6$ kg hangs from a spring balance fixed to the ceiling of a lift. The reading is $%.1f$ N. Find the magnitude and direction of the acceleration of the lift.%s' % (Rr, GE),
   r'$mg-T=ma$：$1.6(9.81)-%.1f=1.6a$ \quad 1M\\$a=%s$ %s，向下 \quad 1A' % (Rr, sf(-a), A2),
   r'$mg-T=ma$: $1.6(9.81)-%.1f=1.6a$ \quad 1M\\$a=%s$ %s downwards \quad 1A' % (Rr, sf(-a), A2))

m, u, t = 52, 5.0, 2.5
a = u / t
S2(2, 3, 3, r'一部升降機以 $%.1f$ %s 向下移動，然後均勻地減速，在 $%.1f$ s 內停下。求站在磅秤上的 %d kg 乘客在減速期間的磅秤讀數。%s' % (u, MS, t, m, GZ),
   r'A lift moving downwards at $%.1f$ %s decelerates uniformly and stops in $%.1f$ s. Find the scale reading of a passenger of mass %d kg standing on a scale during the deceleration.%s' % (u, MS, t, m, GE),
   r'$a=\dfrac{%.1f}{%.1f}=%s$ %s，向上 \quad 1A\\$R-mg=ma$ \quad 1M\\$R=%d(9.81+%s)=%s$ N \quad 1A' % (u, t, sf(a, 2), A2, m, sf(a, 2), sf(m * (G + a))),
   r'$a=\dfrac{%.1f}{%.1f}=%s$ %s upwards \quad 1A\\$R-mg=ma$ \quad 1M\\$R=%d(9.81+%s)=%s$ N \quad 1A' % (u, t, sf(a, 2), A2, m, sf(a, 2), sf(m * (G + a))))

S2(1, 2, 3, r'一個 $3.0$ kg 的箱子放在升降機地板的磅秤上。升降機的鋼纜斷了，升降機以 $9.81$ %s 向下加速。求磅秤的讀數，並解釋。' % A2,
   r'A box of mass $3.0$ kg rests on a scale on the floor of a lift. The cable breaks and the lift accelerates downwards at $9.81$ %s. Find the scale reading and explain.' % A2,
   r'$mg-R=ma$，$a=g$ \quad 1M\\$R=3.0(9.81-9.81)=0$ \quad 1A',
   r'$mg-R=ma$ with $a=g$ \quad 1M\\$R=3.0(9.81-9.81)=0$ \quad 1A')

m, u, d = 80, 3.0, 4.5
a = u ** 2 / (2 * d)
S2(3, 3, 4, r'一部升降機以 $%.1f$ %s 向下移動，然後均勻地減速，再下降 $%.1f$ m 後停下。求站在磅秤上的 %d kg 乘客在減速期間的磅秤讀數。%s' % (u, MS, d, m, GZ),
   r'A lift moving downwards at $%.1f$ %s decelerates uniformly and stops after descending a further $%.1f$ m. Find the scale reading of a passenger of mass %d kg standing on a scale during the deceleration.%s' % (u, MS, d, m, GE),
   r'$0=%.1f^2-2a(%.1f)\Rightarrow a=%s$ %s（向上） \quad 1M+1A\\$R=%d(9.81+%s)=%s$ N \quad 1A' % (u, d, sf(a, 2), A2, m, sf(a, 2), sf(m * (G + a))),
   r'$0=%.1f^2-2a(%.1f)\Rightarrow a=%s$ %s (upwards) \quad 1M+1A\\$R=%d(9.81+%s)=%s$ N \quad 1A' % (u, d, sf(a, 2), A2, m, sf(a, 2), sf(m * (G + a))))

Rr, a = 820, 1.5
S2(2, 2, 3, r'升降機以 $%.1f$ %s 向上加速時，一名乘客站在磅秤上的讀數為 %d N。求乘客的質量。%s' % (a, A2, Rr, GZ),
   r'When a lift accelerates upwards at $%.1f$ %s, the scale reading of a passenger standing on it is %d N. Find the mass of the passenger.%s' % (a, A2, Rr, GE),
   r'$R=m(g+a)$ \quad 1M\\$m=\dfrac{%d}{9.81+%.1f}=%s$ kg \quad 1A' % (Rr, a, sf(Rr / (G + a))),
   r'$R=m(g+a)$ \quad 1M\\$m=\dfrac{%d}{9.81+%.1f}=%s$ kg \quad 1A' % (Rr, a, sf(Rr / (G + a))))

Tm, m = 25, 2.0
S2(1, 2, 3, r'一個 $2.0$ kg 的燈飾以一條最多能承受 %d N 張力的繩掛在升降機的天花板下。求升降機向上加速度的最大值。%s' % (Tm, GZ),
   r'A decoration of mass $2.0$ kg hangs from the ceiling of a lift by a cord that can withstand a maximum tension of %d N. Find the maximum upward acceleration of the lift.%s' % (Tm, GE),
   r'$T-mg=ma$ \quad 1M\\$a=\dfrac{%d}{2.0}-9.81=%s$ %s \quad 1A' % (Tm, sf(Tm / m - G), A2),
   r'$T-mg=ma$ \quad 1M\\$a=\dfrac{%d}{2.0}-9.81=%s$ %s \quad 1A' % (Tm, sf(Tm / m - G), A2))

m, v, d = 65, 2.0, 2.5
a = v ** 2 / (2 * d)
S2(3, 3, 4, r'一部升降機由靜止開始均勻地向上加速，上升 $%.1f$ m 時速率達到 $%.1f$ %s。求站在磅秤上的 %d kg 乘客在這段時間的磅秤讀數。%s' % (d, v, MS, m, GZ),
   r'A lift starts from rest and accelerates uniformly upwards. Its speed is $%.1f$ %s after rising $%.1f$ m. Find the scale reading of a passenger of mass %d kg standing on a scale during this time.%s' % (v, MS, d, m, GE),
   r'$%.1f^2=0+2a(%.1f)\Rightarrow a=%s$ %s \quad 1M+1A\\$R=%d(9.81+%s)=%s$ N \quad 1A' % (v, d, sf(a, 2), A2, m, sf(a, 2), sf(m * (G + a))),
   r'$%.1f^2=0+2a(%.1f)\Rightarrow a=%s$ %s \quad 1M+1A\\$R=%d(9.81+%s)=%s$ N \quad 1A' % (v, d, sf(a, 2), A2, m, sf(a, 2), sf(m * (G + a))))

m, a = 54, 0.6
S2(2, 2, 3, r'一名 %d kg 的乘客站在升降機的地板上。升降機向上移動，並以 $%.1f$ %s 減速。求乘客的腳對地板的力的大小及方向。%s' % (m, a, A2, GZ),
   r'A passenger of mass %d kg stands on the floor of a lift. The lift moves upwards and decelerates at $%.1f$ %s. Find the magnitude and direction of the force exerted by the passenger’s feet on the floor.%s' % (m, a, A2, GE),
   r'地板對乘客：$R=%d(9.81-%.1f)=%s$ N \quad 1M\\按牛頓第三定律，腳對地板的力為 %s N，向下 \quad 1A' % (m, a, sf(m * (G - a)), sf(m * (G - a))),
   r'Floor on passenger: $R=%d(9.81-%.1f)=%s$ N \quad 1M\\By Newton’s third law, the force of the feet on the floor is %s N downwards \quad 1A' % (m, a, sf(m * (G - a)), sf(m * (G - a))))

m, Rr = 15, 132
a = Rr / m - G
S2(2, 2, 3, r'一個 15 kg 的箱子放在升降機的地板上，地板對箱子的正向反作用力為 %d N。求升降機加速度的大小及方向。%s' % (Rr, GZ),
   r'A box of mass 15 kg rests on the floor of a lift. The normal reaction of the floor on the box is %d N. Find the magnitude and direction of the acceleration of the lift.%s' % (Rr, GE),
   r'$mg-R=ma$：$15(9.81)-%d=15a$ \quad 1M\\$a=%s$ %s，向下 \quad 1A' % (Rr, sf(-a), A2),
   r'$mg-R=ma$: $15(9.81)-%d=15a$ \quad 1M\\$a=%s$ %s downwards \quad 1A' % (Rr, sf(-a), A2))

M0, n, mp, a = 750, 4, 60, 0.6
Mt = M0 + n * mp
S2(2, 3, 3, r'一部 %d kg 的升降機載着 %d 名乘客（每人 %d kg），以 $%.1f$ %s 向上加速。求鋼纜的張力。%s' % (M0, n, mp, a, A2, GZ),
   r'A lift of mass %d kg carries %d passengers (%d kg each) and accelerates upwards at $%.1f$ %s. Find the tension in the cable.%s' % (M0, n, mp, a, A2, GE),
   r'總質量 $=%d+%d\times%d=%d$ kg \quad 1A\\$T-Mg=Ma$ \quad 1M\\$T=%d(9.81+%.1f)=%s$ N \quad 1A' % (M0, n, mp, Mt, Mt, a, sci(Mt * (G + a))),
   r'Total mass $=%d+%d\times%d=%d$ kg \quad 1A\\$T-Mg=Ma$ \quad 1M\\$T=%d(9.81+%.1f)=%s$ N \quad 1A' % (M0, n, mp, Mt, Mt, a, sci(Mt * (G + a))))

# =====================================================================
#                       牛頓第二定律  MC（17）
# =====================================================================
T = 'n2'

Q.append(mc(T, 1,
    r'一個 $2.0$ kg 的物體放在光滑水平面上，受到向右 12 N 及向左 4.0 N 的水平力。物體的加速度是多少？',
    r'An object of mass $2.0$ kg on a smooth horizontal surface is acted on by a horizontal force of 12 N to the right and one of 4.0 N to the left. What is the acceleration of the object?',
    ('$4.0$ %s，向右' % A2, '$4.0$ %s to the right' % A2),
    [('$8.0$ %s，向右' % A2, '$8.0$ %s to the right' % A2), ('$6.0$ %s，向右' % A2, '$6.0$ %s to the right' % A2), ('$2.0$ %s，向左' % A2, '$2.0$ %s to the left' % A2)],
    r'合力 $=12-4.0=8.0$ N（向右），$a=\dfrac{8.0}{2.0}=4.0$ %s。$8.0$ 是把力相加後除以 2；$6.0$ 只用了 12 N 一個力。' % A2,
    r'Net force $=12-4.0=8.0$ N (to the right), $a=\dfrac{8.0}{2.0}=4.0$ %s. $8.0$ adds the forces and divides by 2; $6.0$ uses only the 12 N force.' % A2))

Q.append(mc(T, 1,
    r'以下哪個單位等於 1 N？',
    r'Which of the following units is equivalent to 1 N?',
    both('1 kg m s$^{-2}$'), [both('1 kg m s$^{-1}$'), both('1 kg m$^{2}$ s$^{-2}$'), both('1 kg s$^{-2}$')],
    r'$F=ma$，所以 N $=$ kg $\times$ m s$^{-2}$。其他選項的指數與 kg $\times$ m s$^{-2}$ 不符（例如 kg m s$^{-1}$ 是 s 的指數錯了）。',
    r'$F=ma$, so N $=$ kg $\times$ m s$^{-2}$. The other options have the wrong powers (e.g. kg m s$^{-1}$ has the wrong power of s).'))

M, Fd, Fr = 1200, 3000, 840
Q.append(mc(T, 1,
    r'一部 %d kg 的汽車在水平路面上行駛，引擎產生的推動力為 %d N，阻力為 %d N。汽車的加速度是多少？' % (M, Fd, Fr),
    r'A car of mass %d kg travels on a level road. The driving force is %d N and the resistive force is %d N. What is the acceleration of the car?' % (M, Fd, Fr),
    '%s %s' % (sf((Fd - Fr) / M), A2), ['%s %s' % (sf(Fd / M), A2), '%s %s' % (sf(Fr / M), A2), '%s %s' % (sf((Fd + Fr) / M), A2)],
    r'$a=\dfrac{%d-%d}{%d}=%s$ %s。%s 只用推動力；%s 只用阻力；%s 把兩個力相加。' % (Fd, Fr, M, sf((Fd - Fr) / M), A2, sf(Fd / M), sf(Fr / M), sf((Fd + Fr) / M)),
    r'$a=\dfrac{%d-%d}{%d}=%s$ %s. %s uses the driving force only; %s uses the resistance only; %s adds the two forces.' % (Fd, Fr, M, sf((Fd - Fr) / M), A2, sf(Fd / M), sf(Fr / M), sf((Fd + Fr) / M))))

Q.append(mc(T, 3,
    r'一個水平合力 $F$ 作用於物體 X 時，X 的加速度為 $3.0$ %s；同一合力作用於物體 Y 時，Y 的加速度為 $2.0$ %s。若把 X 和 Y 綁在一起，並施以同一合力 $F$，加速度是多少？' % (A2, A2),
    r'A horizontal net force $F$ gives object X an acceleration of $3.0$ %s and gives object Y an acceleration of $2.0$ %s. If X and Y are tied together and the same net force $F$ acts on them, what is the acceleration?' % (A2, A2),
    '1.2 %s' % A2, ['5.0 %s' % A2, '2.5 %s' % A2, '1.0 %s' % A2],
    r'$m_X=\dfrac{F}{3.0}$，$m_Y=\dfrac{F}{2.0}$。$a=\dfrac{F}{F/3.0+F/2.0}=\dfrac{1}{1/3+1/2}=1.2$ %s。5.0 是把加速度相加；2.5 是取平均；1.0 是相減。' % A2,
    r'$m_X=\dfrac{F}{3.0}$, $m_Y=\dfrac{F}{2.0}$. $a=\dfrac{F}{F/3.0+F/2.0}=\dfrac{1}{1/3+1/2}=1.2$ %s. 5.0 adds the accelerations; 2.5 averages them; 1.0 subtracts them.' % A2))

# N5 圖：a–F
mt = 0.80
Q.append(mc(T, 2,
    r'一名學生用一架小車研究加速度 $a$ 與合力 $F$ 的關係，小車的質量保持不變。下圖是他得到的 $a$–$F$ 線圖。小車的質量是多少？',
    r'A student uses a trolley to study how the acceleration $a$ depends on the net force $F$, keeping the mass of the trolley constant. The graph shows his $a$–$F$ graph. What is the mass of the trolley?',
    '0.80 kg', ['1.25 kg', '0.40 kg', '1.60 kg'],
    r'斜率 $=\dfrac{a}{F}=\dfrac{2.5}{2.0}=1.25$ kg$^{-1}=\dfrac{1}{m}$，所以 $m=\dfrac{1}{1.25}=0.80$ kg。1.25 kg 是直接把斜率當作質量；0.40 kg、1.60 kg 是讀錯數據點。',
    r'Slope $=\dfrac{a}{F}=\dfrac{2.5}{2.0}=1.25$ kg$^{-1}=\dfrac{1}{m}$, so $m=\dfrac{1}{1.25}=0.80$ kg. 1.25 kg takes the slope itself as the mass; 0.40 kg and 1.60 kg come from misreading the points.',
    fig=graph(2.5, 0.25, 0, 3, 0.25, r'$F$ / N', r'$a$ / m s$^{-2}$', lines=[[(0, 0), (2.0, 2.0 / mt)]], kx=2, ky=2, c=0.5)))

Q.append(mc(T, 1,
    r'一個合力作用於一架小車。若合力不變，而小車的質量增加至原來的 2 倍，小車的加速度會',
    r'A net force acts on a trolley. If the net force stays the same but the mass of the trolley is doubled, the acceleration of the trolley will',
    ('減至原來的一半。', 'be halved.'), [('增至原來的 2 倍。', 'be doubled.'), ('不變。', 'be unchanged.'), ('減至原來的四分之一。', 'become one quarter.')],
    r'$a=\dfrac{F}{m}$，$F$ 不變而 $m$ 加倍，$a$ 減半。',
    r'$a=\dfrac{F}{m}$; with $F$ fixed and $m$ doubled, $a$ is halved.'))

Ft, Mr = 2.0e5, 1.5e4
ar = (Ft - Mr * G) / Mr
Q.append(mc(T, 2,
    r'一枚 $1.5\times10^{4}$ kg 的火箭由發射台豎直升空，引擎的推力為 $2.0\times10^{5}$ N。不計空氣阻力，火箭剛升空時的加速度是多少？%s' % GZ,
    r'A rocket of mass $1.5\times10^{4}$ kg lifts off vertically. The thrust of its engines is $2.0\times10^{5}$ N. Neglecting air resistance, what is the acceleration of the rocket just after lift-off?%s' % GE,
    '%s %s' % (sf(ar), A2), ['%s %s' % (sf(Ft / Mr), A2), '%s %s' % (sf(Ft / Mr + G), A2), '%s %s' % (sf(G), A2)],
    r'合力 $=2.0\times10^{5}-1.5\times10^{4}\times9.81=%s$ N；$a=\dfrac{%s}{1.5\times10^{4}}=%s$ %s。%s 漏了重量；%s 是把重量加上去。' % (sci(Ft - Mr * G), sci(Ft - Mr * G), sf(ar), A2, sf(Ft / Mr), sf(Ft / Mr + G)),
    r'Net force $=2.0\times10^{5}-1.5\times10^{4}\times9.81=%s$ N; $a=\dfrac{%s}{1.5\times10^{4}}=%s$ %s. %s leaves out the weight; %s adds the weight instead of subtracting it.' % (sci(Ft - Mr * G), sci(Ft - Mr * G), sf(ar), A2, sf(Ft / Mr), sf(Ft / Mr + G))))

# N8 兩方塊互推
Q.append(mc(T, 3,
    r'如圖所示，方塊 P（$3.0$ kg）和方塊 Q（$5.0$ kg）並排放在光滑水平面上。一個 24 N 的水平力推着 P，使兩者一起加速。P 對 Q 的力是多少？',
    r'As shown, block P ($3.0$ kg) and block Q ($5.0$ kg) are placed side by side on a smooth horizontal surface. A horizontal force of 24 N pushes P so that both accelerate together. What is the force exerted by P on Q?',
    '15 N', ['9.0 N', '24 N', '8.0 N'],
    r'$a=\dfrac{24}{3.0+5.0}=3.0$ %s。對 Q：$F_{PQ}=5.0\times3.0=15$ N。9.0 N 是用 P 的質量；24 N 是以為推力會整個傳到 Q；8.0 N 是把力平均分配。' % A2,
    r'$a=\dfrac{24}{3.0+5.0}=3.0$ %s. For Q: $F_{PQ}=5.0\times3.0=15$ N. 9.0 N uses the mass of P; 24 N assumes the whole push is passed on to Q; 8.0 N splits the force equally.' % A2,
    **figs(blocks, ['P\\,(3.0 kg)', 'Q\\,(5.0 kg)'], [1.8, 2.3], force='24 N')))

Q.append(mc(T, 2,
    r'一名學生用小車在跑道上進行實驗，驗證「質量不變時，加速度與合力成正比」。以下哪些做法／陳述正確？\\(1) 把跑道稍為傾斜，使小車被輕推後以恆速沿跑道下滑，以補償摩擦力。\\(2) 每次增加拉力時，也要增加小車的質量。\\(3) 若 $a$ 與 $F$ 成正比，$a$–$F$ 線圖是一條穿過原點的直線。',
    r'A student uses a trolley on a runway to verify that ``for a fixed mass, the acceleration is directly proportional to the net force’’. Which of the following practices/statements are correct?\\(1) Tilt the runway slightly so that the trolley runs down at constant velocity after a gentle push, to compensate for friction.\\(2) Each time the pulling force is increased, the mass of the trolley should also be increased.\\(3) If $a$ is directly proportional to $F$, the $a$–$F$ graph is a straight line through the origin.',
    st('13'), [st('1'), st('123'), st('23')],
    r'(1) ✓ 補償摩擦，使拉力等於合力。(2) ✗ 實驗要控制質量不變。(3) ✓ 正比關係的線圖是穿過原點的直線。',
    r'(1) ✓ compensates for friction so the pull equals the net force. (2) ✗ the mass must be kept constant. (3) ✓ direct proportion gives a straight line through the origin.'))

# N10 v–t 車
Mc = 900
Q.append(mc(T, 2,
    r'下圖顯示一部 %d kg 汽車在直路上的速度–時間線圖。在 $t=0$ 至 4 s 期間，作用於汽車的合力是多少？' % Mc,
    r'The graph shows the velocity–time graph of a car of mass %d kg on a straight road. What is the net force on the car from $t=0$ to 4 s?' % Mc,
    r'$2.70\times10^{3}$ N', [r'$1.08\times10^{4}$ N', r'$1.80\times10^{3}$ N', '225 N'],
    r'$a=\dfrac{12}{4}=3.0$ %s，$F=ma=%d\times3.0=2.70\times10^{3}$ N。$1.08\times10^{4}$ N 是 $mv$；$1.80\times10^{3}$ N 是 10–16 s 一段的合力大小；225 N 是 $\dfrac{m}{4}$。' % (A2, Mc),
    r'$a=\dfrac{12}{4}=3.0$ %s, $F=ma=%d\times3.0=2.70\times10^{3}$ N. $1.08\times10^{4}$ N is $mv$; $1.80\times10^{3}$ N is the magnitude of the net force from 10 s to 16 s; 225 N is $\dfrac{m}{4}$.' % (A2, Mc),
    fig=graph(17, 1, 0, 14, 1, TS, VT, lines=[[(0, 0), (4, 12), (10, 12), (16, 0)]], kx=2, ky=2, c=0.36)))
ok(Mc * 3.0, 2700); ok(Mc * 12 / 6, 1800)

mcr, Tc = 40, 450
ac = Tc / mcr - G
Q.append(mc(T, 2,
    r'起重機以鋼纜豎直吊起一個 %d kg 的箱子，鋼纜的張力為 %d N。箱子的加速度是多少？%s' % (mcr, Tc, GZ),
    r'A crane lifts a crate of mass %d kg vertically with a cable. The tension in the cable is %d N. What is the acceleration of the crate?%s' % (mcr, Tc, GE),
    ('%s %s，向上' % (sf(ac), A2), '%s %s upwards' % (sf(ac), A2)),
    [('%s %s，向上' % (sf(Tc / mcr), A2), '%s %s upwards' % (sf(Tc / mcr), A2)),
     ('%s %s，向下' % (sf(ac), A2), '%s %s downwards' % (sf(ac), A2)),
     ('零', 'zero')],
    r'重量 $=%d\times9.81=%s$ N $<%d$ N。$a=\dfrac{%d-%s}{%d}=%s$ %s，向上。%s 漏了重量。' % (mcr, sf(mcr * G), Tc, Tc, sf(mcr * G), mcr, sf(ac), A2, sf(Tc / mcr)),
    r'Weight $=%d\times9.81=%s$ N $<%d$ N. $a=\dfrac{%d-%s}{%d}=%s$ %s upwards. %s leaves out the weight.' % (mcr, sf(mcr * G), Tc, Tc, sf(mcr * G), mcr, sf(ac), A2, sf(Tc / mcr))))

F1, a1_, F2, a2_ = 600, 0.50, 900, 1.10
mb = (F2 - F1) / (a2_ - a1_)
fb = F1 - mb * a1_
Q.append(mc(T, 3,
    r'工人用水平力推一個在水平地面上的木箱，木箱受到恆定的摩擦力。推力為 %d N 時，木箱的加速度為 $%.2f$ %s；推力為 %d N 時，加速度為 $%.2f$ %s。摩擦力是多少？' % (F1, a1_, A2, F2, a2_, A2),
    r'A worker pushes a wooden crate on level ground with a horizontal force. The crate experiences a constant friction. With a push of %d N, the acceleration is $%.2f$ %s; with a push of %d N, the acceleration is $%.2f$ %s. What is the friction?' % (F1, a1_, A2, F2, a2_, A2),
    '%s N' % sf(fb), ['%s N' % sf(mb * a1_), '%s N' % sf(F2 - F1), '%d N' % F1],
    r'$%d-f=0.50m$，$%d-f=1.10m$。相減：$300=0.60m\Rightarrow m=%s$ kg；$f=%d-%s\times0.50=%s$ N。%s N 是 $ma$（合力）；300 N 是兩推力之差；%d N 是以為摩擦力等於推力。' % (F1, F2, sf(mb), F1, sf(mb), sf(fb), sf(mb * a1_), F1),
    r'$%d-f=0.50m$ and $%d-f=1.10m$. Subtracting: $300=0.60m\Rightarrow m=%s$ kg; $f=%d-%s\times0.50=%s$ N. %s N is $ma$ (the net force); 300 N is the difference of the pushes; %d N assumes friction equals the push.' % (F1, F2, sf(mb), F1, sf(mb), sf(fb), sf(mb * a1_), F1)))

Q.append(mc(T, 1,
    r'一部汽車向前行駛，司機剎車使汽車減速。在減速期間，作用於汽車的合力及汽車加速度的方向是',
    r'A car is moving forwards and the driver applies the brakes so that the car slows down. While slowing down, the directions of the net force on the car and of its acceleration are',
    ('合力向後；加速度向後', 'net force backwards; acceleration backwards'),
    [('合力向前；加速度向後', 'net force forwards; acceleration backwards'),
     ('合力向後；加速度向前', 'net force backwards; acceleration forwards'),
     ('合力為零；加速度向後', 'net force zero; acceleration backwards')],
    r'$F=ma$：合力與加速度方向必定相同。減速時加速度與速度方向相反（向後），所以合力也向後。',
    r'$F=ma$: the net force and acceleration are always in the same direction. When slowing down the acceleration is opposite to the velocity (backwards), so the net force is also backwards.'))

Q.append(mc(T, 2,
    r'一部 1000 kg 的汽車以拖桿拖着一架 400 kg 的拖車，在水平路面上以 $1.5$ %s 加速。不計摩擦力及空氣阻力，拖桿對拖車的力是多少？' % A2,
    r'A car of mass 1000 kg tows a trailer of mass 400 kg with a tow bar and accelerates at $1.5$ %s on a level road. Neglecting friction and air resistance, what is the force exerted by the tow bar on the trailer?' % A2,
    '600 N', [r'$1.50\times10^{3}$ N', r'$2.10\times10^{3}$ N', '900 N'],
    r'對拖車：$F=400\times1.5=600$ N。$1.50\times10^{3}$ N 是用汽車質量；$2.10\times10^{3}$ N 是整體所需的推動力；900 N 是用兩者質量之差。',
    r'For the trailer: $F=400\times1.5=600$ N. $1.50\times10^{3}$ N uses the car’s mass; $2.10\times10^{3}$ N is the driving force needed for the whole system; 900 N uses the difference in masses.'))


def two_lines(L):
    b = graph(4, 0.5, 0, 4, 0.5, r'$F$ / N', r'$a$ / m s$^{-2}$', lines=[[(0, 0), (2.4, 3.6)], [(0, 0), (4, 2.0)]], kx=20, ky=20, c=0.5)
    b = b.replace(END, r'\node[left] at (%.3f,%.3f) {X}; \node[above] at (%.3f,%.3f) {Y};' % (2.4 / 0.5 * 0.5, 3.6 / 0.5 * 0.5, 3.6, 2.0) + END)
    return b


Q.append(mc(T, 1,
    r'下圖顯示兩架小車 X 和 Y 的加速度 $a$ 隨合力 $F$ 變化的線圖。以下哪項正確？',
    r'The graph shows how the accelerations $a$ of two trolleys X and Y vary with the net force $F$. Which of the following is correct?',
    ('X 的質量較 Y 小。', 'X has a smaller mass than Y.'),
    [('X 的質量較 Y 大。', 'X has a larger mass than Y.'), ('X 和 Y 的質量相同。', 'X and Y have the same mass.'), ('不能從線圖比較兩者的質量。', 'The masses cannot be compared from the graph.')],
    r'$a=\dfrac{F}{m}$，斜率 $=\dfrac{1}{m}$。X 的線較斜，$\dfrac{1}{m}$ 較大，所以 X 的質量較小。以為「斜率大即質量大」是常見錯誤。',
    r'$a=\dfrac{F}{m}$, so the slope is $\dfrac{1}{m}$. X has the steeper line, i.e. larger $\dfrac{1}{m}$, so X has the smaller mass. Thinking ``steeper means more massive’’ is a common mistake.',
    fig=two_lines('zh')))

mbx, Fp, fr, tt = 25, 120, 70, 4.0
ab = (Fp - fr) / mbx
Q.append(mc(T, 2,
    r'一個 %d kg 的箱子原本靜止在水平地面上。一個 %d N 的水平力推着它，摩擦力為 %d N。4.0 s 後箱子移動了多少距離？' % (mbx, Fp, fr),
    r'A box of mass %d kg is initially at rest on level ground. A horizontal force of %d N pushes it and the friction is %d N. How far has the box moved after 4.0 s?' % (mbx, Fp, fr),
    '%s m' % sf(0.5 * ab * tt ** 2), ['%s m' % sf(0.5 * Fp / mbx * tt ** 2), '%s m' % sf(ab * tt ** 2), '%s m' % sf(ab * tt)],
    r'$a=\dfrac{%d-%d}{%d}=%s$ %s；$s=\dfrac{1}{2}at^2=\dfrac{1}{2}(%s)(4.0)^2=%s$ m。%s m 漏了摩擦力；%s m 漏了 $\dfrac{1}{2}$；%s 是 $at$。' % (Fp, fr, mbx, sf(ab), A2, sf(ab), sf(0.5 * ab * tt ** 2), sf(0.5 * Fp / mbx * tt ** 2), sf(ab * tt ** 2), sf(ab * tt)),
    r'$a=\dfrac{%d-%d}{%d}=%s$ %s; $s=\dfrac{1}{2}at^2=\dfrac{1}{2}(%s)(4.0)^2=%s$ m. %s m ignores friction; %s m omits the $\dfrac{1}{2}$; %s is $at$.' % (Fp, fr, mbx, sf(ab), A2, sf(ab), sf(0.5 * ab * tt ** 2), sf(0.5 * Fp / mbx * tt ** 2), sf(ab * tt ** 2), sf(ab * tt))))

mball, fa = 0.20, 0.50
ad = (mball * G + fa) / mball
Q.append(mc(T, 3,
    r'一個 $0.20$ kg 的球被豎直向上拋出。球上升時受到 $0.50$ N 的空氣阻力。球上升時減速度的大小是多少？%s' % GZ,
    r'A ball of mass $0.20$ kg is thrown vertically upwards. While rising it experiences an air resistance of $0.50$ N. What is the magnitude of its deceleration while rising?%s' % GE,
    '%s %s' % (sf(ad), A2), ['%s %s' % (sf((mball * G - fa) / mball), A2), '%s %s' % (sf(G), A2), '%s %s' % (sf(fa / mball), A2)],
    r'上升時重量和空氣阻力都向下：$a=\dfrac{0.20\times9.81+0.50}{0.20}=%s$ %s。%s 是把空氣阻力的方向弄錯（以為向上）；9.81 忽略了空氣阻力；2.50 漏了重量。' % (sf(ad), A2, sf((mball * G - fa) / mball)),
    r'While rising, both the weight and the air resistance act downwards: $a=\dfrac{0.20\times9.81+0.50}{0.20}=%s$ %s. %s takes the air resistance as upwards; 9.81 ignores air resistance; 2.50 leaves out the weight.' % (sf(ad), A2, sf((mball * G - fa) / mball))))

# =====================================================================
#                       牛頓第二定律  SQ（10）
# =====================================================================

Fs = [0.20, 0.40, 0.60, 0.80, 1.00]
As = [(F - 0.10) / 0.50 for F in Fs]
Q.append(sq(T, 2,
    r'一名學生用細繩以不同的拉力 $F$ 拉動一架放在水平跑道上的小車（跑道沒有傾斜），並量度小車的加速度 $a$。小車的質量保持不變。結果如下表。',
    r'A student pulls a trolley on a horizontal runway (not tilted) with a string using different forces $F$, and measures the acceleration $a$ of the trolley. The mass of the trolley is kept constant. The results are shown in the table.',
    [P(2, 2, r'這些數據是否顯示 $a$ 與 $F$ 成正比？解釋。', r'Do the data show that $a$ is directly proportional to $F$? Explain.',
       r'不是 \quad 1\\例如 $F$ 由 0.20 N 加倍至 0.40 N，$a$ 由 0.20 增至 0.60 %s，並非加倍（$a$–$F$ 線不穿過原點）。 \quad 1' % A2,
       r'No \quad 1\\e.g. when $F$ doubles from 0.20 N to 0.40 N, $a$ rises from 0.20 to 0.60 %s, not doubled (the $a$–$F$ line does not pass through the origin). \quad 1' % A2, '1+1'),
     P(2, 2, r'利用表中數據求小車的質量。', r'Use the data to find the mass of the trolley.',
       r'$m=\dfrac{\Delta F}{\Delta a}=\dfrac{1.00-0.20}{1.80-0.20}$ \quad 1M\\$=0.50$ kg \quad 1A', r'$m=\dfrac{\Delta F}{\Delta a}=\dfrac{1.00-0.20}{1.80-0.20}$ \quad 1M\\$=0.50$ kg \quad 1A', '1M+1A'),
     P(1, 2, r'求作用於小車的摩擦力。', r'Find the friction acting on the trolley.',
       r'$0.20-f=0.50\times0.20\Rightarrow f=0.10$ N \quad 1A', r'$0.20-f=0.50\times0.20\Rightarrow f=0.10$ N \quad 1A', '1A'),
     P(1, 2, r'建議如何改良實驗，使 $a$–$F$ 線圖穿過原點。', r'Suggest how to improve the experiment so that the $a$–$F$ graph passes through the origin.',
       r'把跑道稍為傾斜，直至小車被輕推後以恆速下滑（補償摩擦）。 \quad 1', r'Tilt the runway slightly until the trolley runs down at constant velocity after a gentle push (friction-compensated). \quad 1', '1')],
    **tfig([('$F$ / N', ['%.2f' % x for x in Fs]), ('$a$ / m s$^{-2}$', ['%.2f' % x for x in As])],
           [('$F$ / N', ['%.2f' % x for x in Fs]), ('$a$ / m s$^{-2}$', ['%.2f' % x for x in As])], cw=1.2, hw=2.4)))

Mb, Fe, Fw = 600, 2400, 900
ab = (Fe - Fw) / Mb
Q.append(sq(T, 1,
    r'一艘 %d kg 的快艇由靜止開始在平靜的水面上沿直線加速。引擎的推動力為 %d N，水的阻力為 %d N（假設不變）。' % (Mb, Fe, Fw),
    r'A speedboat of mass %d kg starts from rest and accelerates in a straight line on calm water. The driving force of the engine is %d N and the water resistance is %d N (assumed constant).' % (Mb, Fe, Fw),
    [P(1, 1, r'求作用於快艇的合力。', r'Find the net force on the speedboat.', r'$%d-%d=%d$ N \quad 1A' % (Fe, Fw, Fe - Fw), r'$%d-%d=%d$ N \quad 1A' % (Fe, Fw, Fe - Fw), '1A'),
     P(1, 1, r'求快艇的加速度。', r'Find the acceleration of the speedboat.', r'$a=\dfrac{%d}{%d}=%s$ %s \quad 1A' % (Fe - Fw, Mb, sf(ab), A2), r'$a=\dfrac{%d}{%d}=%s$ %s \quad 1A' % (Fe - Fw, Mb, sf(ab), A2), '1A'),
     P(2, 2, r'求快艇的速率達到 10 %s 所需的時間。' % MS, r'Find the time for the speedboat to reach a speed of 10 %s.' % MS,
       r'$v=u+at$：$10=0+%s t$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(ab), sf(10 / ab)), r'$v=u+at$: $10=0+%s t$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(ab), sf(10 / ab)), '1M+1A'),
     P(1, 2, r'一名同學計算加速度時寫 $a=\dfrac{%d}{%d}=%s$ %s。指出他的錯誤。' % (Fe, Mb, sf(Fe / Mb), A2), r'A classmate writes $a=\dfrac{%d}{%d}=%s$ %s. Point out his mistake.' % (Fe, Mb, sf(Fe / Mb), A2),
       r'他只用了推動力，$F=ma$ 中的 $F$ 應是合力（要減去阻力）。 \quad 1', r'He used only the driving force; $F$ in $F=ma$ must be the net force (subtract the resistance). \quad 1', '1')]))

mc_ = 80
Q.append(sq(T, 2,
    r'一名單車手連單車的總質量為 %d kg。下圖顯示他在直路上的速度–時間線圖。' % mc_,
    r'A cyclist and his bicycle have a total mass of %d kg. The graph shows his velocity–time graph on a straight road.' % mc_,
    [P(2, 2, r'求 $t=0$ 至 5 s 期間作用於單車手（連單車）的合力。', r'Find the net force on the cyclist (with bicycle) from $t=0$ to 5 s.',
       r'$a=\dfrac{6.0}{5}=1.2$ %s \quad 1M\\$F=%d\times1.2=96$ N \quad 1A' % (A2, mc_), r'$a=\dfrac{6.0}{5}=1.2$ %s \quad 1M\\$F=%d\times1.2=96$ N \quad 1A' % (A2, mc_), '1M+1A'),
     P(2, 2, r'在 $t=5$ s 至 15 s 期間，單車手踏單車產生的推動力為 30 N。求這段時間的阻力，並解釋。', r'From $t=5$ s to 15 s, the driving force produced by the cyclist is 30 N. Find the resistive force during this time and explain.',
       r'30 N \quad 1A\\速度不變，$a=0$，合力為零，所以阻力等於推動力。 \quad 1', r'30 N \quad 1A\\The velocity is constant, $a=0$, so the net force is zero and the resistance equals the driving force. \quad 1', '1A+1'),
     P(2, 2, r'在 $t=15$ s 後，他停止踏單車並剎車。求這段時間作用於他的總阻力。', r'After $t=15$ s he stops pedalling and brakes. Find the total resistive force on him during this time.',
       r'$a=\dfrac{0-6.0}{3}=-2.0$ %s \quad 1M\\總阻力 $=%d\times2.0=160$ N \quad 1A' % (A2, mc_), r'$a=\dfrac{0-6.0}{3}=-2.0$ %s \quad 1M\\Total resistive force $=%d\times2.0=160$ N \quad 1A' % (A2, mc_), '1M+1A')],
    fig=graph(19, 1, 0, 7, 1, TS, VT, lines=[[(0, 0), (5, 6), (15, 6), (18, 0)]], kx=2, ky=2, c=0.36)))

mX, mY, F = 2.0, 3.0, 15
aa = F / (mX + mY)
Q.append(sq(T, 3,
    r'如圖所示，方塊 X（$2.0$ kg）和方塊 Y（$3.0$ kg）以一條輕繩連接，放在光滑水平面上。一個 15 N 的水平力向右拉 Y。',
    r'As shown, block X ($2.0$ kg) and block Y ($3.0$ kg) are connected by a light string on a smooth horizontal surface. A horizontal force of 15 N pulls Y to the right.',
    [P(1, 1, r'求兩方塊的加速度。', r'Find the acceleration of the blocks.', r'$a=\dfrac{15}{2.0+3.0}=3.0$ %s \quad 1A' % A2, r'$a=\dfrac{15}{2.0+3.0}=3.0$ %s \quad 1A' % A2, '1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.', r'對 X：$T=m_Xa$ \quad 1M\\$T=2.0\times3.0=6.0$ N \quad 1A', r'For X: $T=m_Xa$ \quad 1M\\$T=2.0\times3.0=6.0$ N \quad 1A', '1M+1A'),
     P(3, 3, r'若改為以 15 N 的力向左拉 X，求繩的張力，並解釋為何與 (b) 的答案不同。', r'If instead a force of 15 N pulls X to the left, find the tension in the string and explain why it differs from (b).',
       r'加速度仍為 $3.0$ %s \quad 1M\\對 Y：$T=3.0\times3.0=9.0$ N \quad 1A\\繩現在要令質量較大的 Y 加速，所需的力較大。 \quad 1' % A2,
       r'The acceleration is still $3.0$ %s \quad 1M\\For Y: $T=3.0\times3.0=9.0$ N \quad 1A\\The string now has to accelerate the heavier block Y, which needs a larger force. \quad 1' % A2, '1M+1A+1')],
    **figs(blocks, ['X\\,(2.0 kg)', 'Y\\,(3.0 kg)'], [1.8, 2.1], force='15 N', string=True, fside='right')))

ml = 300
aI, aIII = 0.8, 0.5
TI, TII, TIII = ml * (G + aI), ml * G, ml * (G - aIII)
Q.append(sq(T, 2,
    r'起重機以鋼纜把一個 %d kg 的貨物由地面豎直吊起。貨物由靜止開始，經過三個階段後停下。下表列出各階段鋼纜的張力及所需時間（階段 III 結束時貨物剛好停下）。%s' % (ml, GZ),
    r'A crane lifts a load of mass %d kg vertically from the ground with a cable. The load starts from rest and stops after three stages. The table shows the tension in the cable and the duration of each stage (the load just stops at the end of stage III).%s' % (ml, GE),
    [P(3, 3, r'求階段 I 及階段 III 貨物的加速度（包括方向）。', r'Find the acceleration (including direction) of the load in stage I and in stage III.',
       r'I：$a=\dfrac{%s-%s}{%d}$ \quad 1M\\$=%s$ %s，向上 \quad 1A\\III：$a=\dfrac{%s-%s}{%d}=%s$ %s，向下 \quad 1A' % (sf(TI, 4), sf(TII, 4), ml, sf(aI, 2), A2, sf(TII, 4), sf(TIII, 4), ml, sf(aIII, 2), A2),
       r'I: $a=\dfrac{%s-%s}{%d}$ \quad 1M\\$=%s$ %s upwards \quad 1A\\III: $a=\dfrac{%s-%s}{%d}=%s$ %s downwards \quad 1A' % (sf(TI, 4), sf(TII, 4), ml, sf(aI, 2), A2, sf(TII, 4), sf(TIII, 4), ml, sf(aIII, 2), A2), '1M+2A'),
     P(1, 1, r'求貨物的最高速率。', r'Find the maximum speed of the load.', r'$v=%s\times4.0=%s$ %s \quad 1A' % (sf(aI, 2), sf(aI * 4, 2), MS), r'$v=%s\times4.0=%s$ %s \quad 1A' % (sf(aI, 2), sf(aI * 4, 2), MS), '1A'),
     P(1, 1, r'求表中階段 III 的時間 $t_3$。', r'Find the duration $t_3$ of stage III in the table.', r'$t_3=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sf(aI * 4, 2), sf(aIII, 2), sf(aI * 4 / aIII, 2)), r'$t_3=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sf(aI * 4, 2), sf(aIII, 2), sf(aI * 4 / aIII, 2)), '1A')],
    **tfig([('階段', ['I', 'II', 'III']), ('張力 / N', [sf(TI, 4), sf(TII, 4), sf(TIII, 4)]), ('時間 / s', ['4.0', '10.0', '$t_3$'])],
           [('stage', ['I', 'II', 'III']), ('tension / N', [sf(TI, 4), sf(TII, 4), sf(TIII, 4)]), ('duration / s', ['4.0', '10.0', '$t_3$'])], cw=1.6, hw=2.6)))

ms_ = [0.50, 1.00, 1.50, 2.00]
F0 = 1.5
as_ = [F0 / x for x in ms_]
Q.append(sq(T, 1,
    r'一名學生用恆定的合力拉動一架小車，並在車上加砝碼以改變總質量 $m$，量度加速度 $a$。結果如下表。',
    r'A student pulls a trolley with a constant net force, adding masses to change the total mass $m$, and measures the acceleration $a$. The results are shown in the table.',
    [P(2, 2, r'利用數據說明 $a$ 與 $m$ 成反比。', r'Use the data to show that $a$ is inversely proportional to $m$.',
       r'計算 $m\times a$：$0.50\times3.0=1.00\times1.5=1.50\times1.0=2.00\times0.75=1.5$ \quad 1M\\乘積不變，所以 $a\propto\dfrac{1}{m}$ \quad 1', r'Calculate $m\times a$: $0.50\times3.0=1.00\times1.5=1.50\times1.0=2.00\times0.75=1.5$ \quad 1M\\The product is constant, so $a\propto\dfrac{1}{m}$ \quad 1', '1M+1'),
     P(1, 1, r'合力是多少？', r'What is the net force?', r'$F=ma=1.5$ N \quad 1A', r'$F=ma=1.5$ N \quad 1A', '1A'),
     P(1, 1, r'預測總質量為 $2.50$ kg 時的加速度。', r'Predict the acceleration when the total mass is $2.50$ kg.', r'$a=\dfrac{1.5}{2.50}=0.60$ %s \quad 1A' % A2, r'$a=\dfrac{1.5}{2.50}=0.60$ %s \quad 1A' % A2, '1A'),
     P(1, 1, r'應繪畫哪兩個量的線圖，才可得出一條穿過原點的直線？', r'Which two quantities should be plotted to give a straight line through the origin?',
       r'$a$ 對 $\dfrac{1}{m}$ \quad 1', r'$a$ against $\dfrac{1}{m}$ \quad 1', '1')],
    **tfig([('$m$ / kg', ['%.2f' % x for x in ms_]), ('$a$ / m s$^{-2}$', [sf(x, 2) for x in as_])],
           [('$m$ / kg', ['%.2f' % x for x in ms_]), ('$a$ / m s$^{-2}$', [sf(x, 2) for x in as_])], cw=1.2, hw=2.4)))

mbx, Fp, fr, tp = 30, 150, 90, 3.0
a1 = (Fp - fr) / mbx
v1 = a1 * tp
a2 = fr / mbx
s1 = 0.5 * a1 * tp ** 2
s2 = v1 ** 2 / (2 * a2)
Q.append(sq(T, 3,
    r'一個 %d kg 的木箱原本靜止在水平地面上。工人以 %d N 的水平力推它 $%.1f$ s 後放手。木箱受到 %d N 的恆定摩擦力。' % (mbx, Fp, tp, fr),
    r'A wooden crate of mass %d kg is initially at rest on level ground. A worker pushes it with a horizontal force of %d N for $%.1f$ s and then lets go. The crate experiences a constant friction of %d N.' % (mbx, Fp, tp, fr),
    [P(1, 1, r'求推動期間木箱的加速度。', r'Find the acceleration of the crate while it is being pushed.', r'$a=\dfrac{%d-%d}{%d}=%s$ %s \quad 1A' % (Fp, fr, mbx, sf(a1, 2), A2), r'$a=\dfrac{%d-%d}{%d}=%s$ %s \quad 1A' % (Fp, fr, mbx, sf(a1, 2), A2), '1A'),
     P(1, 1, r'求工人放手時木箱的速率。', r'Find the speed of the crate when the worker lets go.', r'$v=%s\times%.1f=%s$ %s \quad 1A' % (sf(a1, 2), tp, sf(v1, 2), MS), r'$v=%s\times%.1f=%s$ %s \quad 1A' % (sf(a1, 2), tp, sf(v1, 2), MS), '1A'),
     P(1, 1, r'放手後木箱減速度的大小是多少？', r'What is the magnitude of the deceleration after the worker lets go?', r'$a=\dfrac{%d}{%d}=%s$ %s \quad 1A' % (fr, mbx, sf(a2, 2), A2), r'$a=\dfrac{%d}{%d}=%s$ %s \quad 1A' % (fr, mbx, sf(a2, 2), A2), '1A'),
     P(2, 3, r'求木箱由開始至停下移動的總距離。', r'Find the total distance moved by the crate from the start until it stops.',
       r'推動期間：$\dfrac{1}{2}(%s)(%.1f)^2=%s$ m；放手後：$\dfrac{%s^2}{2(%s)}=%s$ m \quad 1M\\總距離 $=%s$ m \quad 1A' % (sf(a1, 2), tp, sf(s1, 2), sf(v1, 2), sf(a2, 2), sf(s2, 2), sf(s1 + s2, 2)),
       r'While pushed: $\dfrac{1}{2}(%s)(%.1f)^2=%s$ m; after letting go: $\dfrac{%s^2}{2(%s)}=%s$ m \quad 1M\\Total distance $=%s$ m \quad 1A' % (sf(a1, 2), tp, sf(s1, 2), sf(v1, 2), sf(a2, 2), sf(s2, 2), sf(s1 + s2, 2)), '1M+1A')]))

mt_, Fpull, fr = 2.5, 8.0, 3.0
Q.append(sq(T, 1,
    r'一架 $2.5$ kg 的小車放在水平桌面上，以 $8.0$ N 的水平力拉動，小車受到 $3.0$ N 的摩擦力。',
    r'A trolley of mass $2.5$ kg on a horizontal bench is pulled by a horizontal force of $8.0$ N. The friction on the trolley is $3.0$ N.',
    [P(1, 1, r'求作用於小車的合力。', r'Find the net force on the trolley.', r'$8.0-3.0=5.0$ N \quad 1A', r'$8.0-3.0=5.0$ N \quad 1A', '1A'),
     P(1, 1, r'求小車的加速度。', r'Find the acceleration of the trolley.', r'$a=\dfrac{5.0}{2.5}=2.0$ %s \quad 1A' % A2, r'$a=\dfrac{5.0}{2.5}=2.0$ %s \quad 1A' % A2, '1A'),
     P(1, 2, r'一名同學答 $a=\dfrac{8.0}{2.5}=3.2$ %s。解釋他錯在哪裏。' % A2, r'A classmate answers $a=\dfrac{8.0}{2.5}=3.2$ %s. Explain his mistake.' % A2,
       r'他沒有減去摩擦力；$F=ma$ 中的 $F$ 是合力。 \quad 1', r'He did not subtract the friction; $F$ in $F=ma$ is the net force. \quad 1', '1'),
     P(1, 1, r'若要小車以恆速移動，拉力應是多少？', r'What pulling force is needed for the trolley to move at constant velocity?', r'$3.0$ N（等於摩擦力） \quad 1A', r'$3.0$ N (equal to the friction) \quad 1A', '1A')]))

mL, mC, at = 5.0e4, 2.0e4, 0.50
Q.append(sq(T, 2,
    r'如圖所示，一部 $5.0\times10^{4}$ kg 的機車拉着兩卡車卡，每卡質量為 $2.0\times10^{4}$ kg，在水平路軌上以 $0.50$ %s 加速。不計摩擦力及空氣阻力。P 和 Q 是兩個連接器。' % A2,
    r'As shown, a locomotive of mass $5.0\times10^{4}$ kg pulls two carriages, each of mass $2.0\times10^{4}$ kg, along a level track with an acceleration of $0.50$ %s. Neglect friction and air resistance. P and Q are the two couplings.' % A2,
    [P(2, 2, r'求令整列火車加速所需的推動力。', r'Find the driving force needed to accelerate the whole train.',
       r'$F=(5.0+2.0+2.0)\times10^{4}\times0.50$ \quad 1M\\$=4.5\times10^{4}$ N \quad 1A', r'$F=(5.0+2.0+2.0)\times10^{4}\times0.50$ \quad 1M\\$=4.5\times10^{4}$ N \quad 1A', '1M+1A'),
     P(2, 2, r'求連接器 P 的拉力。', r'Find the pull in coupling P.',
       r'P 要令兩卡車卡加速：$F_P=4.0\times10^{4}\times0.50$ \quad 1M\\$=2.0\times10^{4}$ N \quad 1A', r'P accelerates both carriages: $F_P=4.0\times10^{4}\times0.50$ \quad 1M\\$=2.0\times10^{4}$ N \quad 1A', '1M+1A'),
     P(1, 1, r'求連接器 Q 的拉力。', r'Find the pull in coupling Q.', r'$F_Q=2.0\times10^{4}\times0.50=1.0\times10^{4}$ N \quad 1A', r'$F_Q=2.0\times10^{4}\times0.50=1.0\times10^{4}$ N \quad 1A', '1A')],
    **figs(train)))

m1, m2 = 1.20, 0.30
ap = m2 * G / (m1 + m2)
Tp = m1 * ap
Q.append(sq(T, 2,
    r'如圖所示，一架 $1.20$ kg 的小車放在光滑水平桌面上，以輕繩繞過光滑滑輪連接一個 $0.30$ kg 的砝碼。由靜止釋放後，小車和砝碼一起加速。%s' % GZ,
    r'As shown, a trolley of mass $1.20$ kg on a smooth horizontal table is connected by a light string over a smooth pulley to a hanging mass of $0.30$ kg. When released from rest, the trolley and the mass accelerate together.%s' % GE,
    [P(2, 2, r'求系統的加速度。', r'Find the acceleration of the system.',
       r'合力 $=0.30\times9.81$，總質量 $=1.50$ kg \quad 1M\\$a=\dfrac{0.30\times9.81}{1.50}=%s$ %s \quad 1A' % (sf(ap), A2), r'Net force $=0.30\times9.81$, total mass $=1.50$ kg \quad 1M\\$a=\dfrac{0.30\times9.81}{1.50}=%s$ %s \quad 1A' % (sf(ap), A2), '1M+1A'),
     P(2, 2, r'求繩的張力。', r'Find the tension in the string.', r'對小車：$T=1.20a$ \quad 1M\\$T=1.20\times%s=%s$ N \quad 1A' % (sf(ap), sf(Tp)), r'For the trolley: $T=1.20a$ \quad 1M\\$T=1.20\times%s=%s$ N \quad 1A' % (sf(ap), sf(Tp)), '1M+1A'),
     P(1, 2, r'解釋為何繩的張力小於砝碼的重量。', r'Explain why the tension is less than the weight of the hanging mass.',
       r'砝碼向下加速，作用於它的合力向下，所以 $T<mg$。 \quad 1', r'The hanging mass accelerates downwards, so the net force on it is downwards and $T<mg$. \quad 1', '1')],
    **figs(pulley, '1.20 kg', '0.30 kg')))

# =====================================================================
#                       牛頓第二定律  S（7）
# =====================================================================


def S3(diff, marks, lines, zh, en, az, ae, **kw):
    Q.append(s(T, diff, marks, lines, zh, en, az, ae, **kw))


S3(1, 2, 2, r'一個 $0.60$ kg 的足球受到 $4.5$ N 的合力。求足球的加速度。', r'A football of mass $0.60$ kg is acted on by a net force of $4.5$ N. Find its acceleration.',
   r'$a=\dfrac{F}{m}=\dfrac{4.5}{0.60}$ \quad 1M\\$=7.5$ %s \quad 1A' % A2, r'$a=\dfrac{F}{m}=\dfrac{4.5}{0.60}$ \quad 1M\\$=7.5$ %s \quad 1A' % A2)
S3(1, 2, 3, r'一部 1500 kg 的汽車在 $8.0$ s 內由靜止均勻加速至 20 %s。求作用於汽車的合力。' % MS, r'A car of mass 1500 kg accelerates uniformly from rest to 20 %s in $8.0$ s. Find the net force on the car.' % MS,
   r'$a=\dfrac{20}{8.0}=2.5$ %s \quad 1M\\$F=1500\times2.5=3.75\times10^{3}$ N \quad 1A' % A2, r'$a=\dfrac{20}{8.0}=2.5$ %s \quad 1M\\$F=1500\times2.5=3.75\times10^{3}$ N \quad 1A' % A2)
S3(2, 2, 3, r'一部 800 kg 的汽車在水平路面上行駛，引擎的推動力為 2000 N，汽車的加速度為 $1.5$ %s。求作用於汽車的阻力。' % A2, r'A car of mass 800 kg travels on a level road with a driving force of 2000 N and an acceleration of $1.5$ %s. Find the resistive force on the car.' % A2,
   r'$2000-f=800\times1.5$ \quad 1M\\$f=800$ N \quad 1A', r'$2000-f=800\times1.5$ \quad 1M\\$f=800$ N \quad 1A')
S3(1, 2, 3, r'一個放在光滑水平面上的方塊受到向東 18 N 及向西 $6.0$ N 的水平力，加速度為 $3.0$ %s。求方塊的質量。' % A2, r'A block on a smooth horizontal surface is acted on by a horizontal force of 18 N east and one of $6.0$ N west. Its acceleration is $3.0$ %s. Find the mass of the block.' % A2,
   r'合力 $=18-6.0=12$ N \quad 1M\\$m=\dfrac{12}{3.0}=4.0$ kg \quad 1A', r'Net force $=18-6.0=12$ N \quad 1M\\$m=\dfrac{12}{3.0}=4.0$ kg \quad 1A')
S3(2, 2, 3, r'一名學生以 50 N 的水平力推一個 12 kg 的箱子，箱子在水平地面上受到 26 N 的摩擦力。求箱子的加速度。', r'A student pushes a 12 kg box on level ground with a horizontal force of 50 N. The friction on the box is 26 N. Find the acceleration of the box.',
   r'$a=\dfrac{50-26}{12}$ \quad 1M\\$=2.0$ %s \quad 1A' % A2, r'$a=\dfrac{50-26}{12}$ \quad 1M\\$=2.0$ %s \quad 1A' % A2)
S3(2, 2, 3, r'一條繩把一個 25 kg 的木箱豎直向上拉，木箱以 $0.50$ %s 向上加速。求繩的張力。%s' % (A2, GZ), r'A rope pulls a 25 kg crate vertically upwards so that it accelerates upwards at $0.50$ %s. Find the tension in the rope.%s' % (A2, GE),
   r'$T-mg=ma$ \quad 1M\\$T=25(9.81+0.50)=%s$ N \quad 1A' % sf(25 * (G + 0.5)), r'$T-mg=ma$ \quad 1M\\$T=25(9.81+0.50)=%s$ N \quad 1A' % sf(25 * (G + 0.5)))
F, fP, fQ, mP, mQ = 40, 3.0, 9.0, 2.0, 6.0
aa = (F - fP - fQ) / (mP + mQ)
FPQ = fQ + mQ * aa
S3(3, 3, 4, r'方塊 P（$2.0$ kg）和方塊 Q（$6.0$ kg）並排放在水平地面上，40 N 的水平力推着 P，使兩者一起加速。P 和 Q 受到的摩擦力分別為 $3.0$ N 和 $9.0$ N。求 P 對 Q 的力。',
   r'Block P ($2.0$ kg) and block Q ($6.0$ kg) are placed side by side on level ground. A horizontal force of 40 N pushes P so that both accelerate together. The frictions on P and Q are $3.0$ N and $9.0$ N respectively. Find the force exerted by P on Q.',
   r'整體：$a=\dfrac{40-3.0-9.0}{8.0}=%s$ %s \quad 1M+1A\\對 Q：$F-9.0=6.0\times%s\Rightarrow F=%s$ N \quad 1A' % (sf(aa, 2), A2, sf(aa, 2), sf(FPQ, 2)),
   r'Whole system: $a=\dfrac{40-3.0-9.0}{8.0}=%s$ %s \quad 1M+1A\\For Q: $F-9.0=6.0\times%s\Rightarrow F=%s$ N \quad 1A' % (sf(aa, 2), A2, sf(aa, 2), sf(FPQ, 2)),
   **figs(blocks, ['P', 'Q'], [1.4, 2.2], force='40 N', smooth=False))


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
    assert cnt == Counter({('lift', 'MC'): 33, ('lift', 'SQ'): 20, ('lift', 'S'): 13,
                           ('n2', 'MC'): 17, ('n2', 'SQ'): 10, ('n2', 'S'): 7}), cnt
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    d = Counter(q['diff'] for q in Q)
    assert len(Q) == 100 and 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    return d, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_STATS = _selfcheck()

if __name__ == '__main__':
    print(_STATS)
    print('fig:', sum(1 for q in Q if 'fig' in q or 'fig_zh' in q))
