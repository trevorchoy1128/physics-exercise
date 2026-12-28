# D3 新題（批次 D3-b5）：V–I 圖求電動勢及內阻、電動勢與內阻
import math
import random
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {
    'vi': {'zh': 'V–I 圖求電動勢及內阻', 'en': 'V–I graph for a cell'},
    'emf': {'zh': '電動勢與內阻', 'en': 'E.m.f. and internal resistance'},
}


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


def O(x, n=2):
    return r'%s $\Omega$' % sf(x, n)


def Vv(x, n=2):
    return '%s V' % sf(x, n)


def Aa(x, n=2):
    return '%s A' % sf(x, n)


def Ww(x, n=2):
    return '%s W' % sf(x, n)


def pr(a, b, sep='，'):
    """兩個量並列（中英）。"""
    return (a + '，' + b, a + ', ' + b)


EPS = r'$\varepsilon$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'


def W(*pts):
    return r'\draw ' + ' -- '.join('(%g,%g)' % p for p in pts) + ';'


def dot(x, y):
    return r'\fill (%g,%g) circle (1.5pt);' % (x, y)


def el(x1, y1, x2, y2, kind, lab=None, below=False):
    k = {'R': 'R', 'L': 'lamp', 'S': 'nos', 'A': 'rmeter,t=A', 'V': 'rmeter,t=V', 'B': 'battery1', 'VR': 'vR'}[kind]
    if lab:
        k += ',%s={%s}' % ('l_' if below else 'l', lab)
    return r'\draw (%g,%g) to[%s] (%g,%g);' % (x1, y1, k, x2, y2)


def cellr(x1, y, le=r'$\varepsilon$', lr=r'$r$'):
    """電池（電動勢 le）連內阻 lr，外加虛線框。由 x1 起，長 2.9。"""
    b = el(x1, y, x1 + 1.3, y, 'B', le, below=True) + el(x1 + 1.3, y, x1 + 2.9, y, 'R', lr)
    b += r'\draw[dashed,gray] (%g,%g) rectangle (%g,%g);' % (x1 - 0.15, y - 1.0, x1 + 3.05, y + 0.8)
    return b


def c_exp(L, vm='cell', R0=None, rh='R', le=r'$\varepsilon$', lr=r'$r$'):
    """量度電動勢及內阻的電路：上面電池（虛線框內 ε、r）、下面安培計和可變電阻器、左面開關。
    vm='cell' 伏特計接電池兩端；'rheo' 只接可變電阻器；'rheoA' 接可變電阻器及安培計；'swap' 錶位置對調。R0：右邊加保護電阻器。"""
    y = 3.2
    b = PIC + W((0, y), (0.7, y)) + cellr(0.7, y, le, lr) + W((3.6, y), (5.6, y))
    top_m, bot_m = ('A', 'V') if vm == 'swap' else ('V', 'A')
    if vm in ('cell', 'swap'):
        b += W((0.35, y), (0.35, y + 1.3)) + el(0.35, y + 1.3, 3.95, y + 1.3, top_m) + W((3.95, y + 1.3), (3.95, y))
        b += dot(0.35, y) + dot(3.95, y)
    if R0:
        b += el(5.6, y, 5.6, 0, 'R', R0)
    else:
        b += W((5.6, y), (5.6, 0))
    b += el(5.6, 0, 3.7, 0, bot_m) + el(3.7, 0, 1.3, 0, 'VR', rh, below=True) + W((1.3, 0), (0, 0))
    b += el(0, 0, 0, y, 'S', 'S')
    if vm == 'rheo':
        b += W((3.55, 0), (3.55, -1.5)) + el(3.55, -1.5, 1.45, -1.5, 'V') + W((1.45, -1.5), (1.45, 0))
        b += dot(3.55, 0) + dot(1.45, 0)
    if vm == 'rheoA':
        b += W((5.6, 0), (5.6, -1.5)) + el(5.6, -1.5, 1.45, -1.5, 'V') + W((1.45, -1.5), (1.45, 0))
        b += dot(5.6, 0) + dot(1.45, 0)
    return b + END


def c_cellR(L, R='$R$', S=True, V=True, A=False, le=r'$\varepsilon$', lr=r'$r$', kind='R'):
    """電池（ε、r）在上，外電阻在下，開關在左，伏特計接電池兩端。"""
    y = 2.8
    b = PIC + W((0, y), (0.7, y)) + cellr(0.7, y, le, lr) + W((3.6, y), (4.6, y))
    if V:
        b += W((0.35, y), (0.35, y + 1.3)) + el(0.35, y + 1.3, 3.95, y + 1.3, 'V') + W((3.95, y + 1.3), (3.95, y))
        b += dot(0.35, y) + dot(3.95, y)
    if A:
        b += el(4.6, y, 4.6, 0, 'A')
    else:
        b += W((4.6, y), (4.6, 0))
    b += el(4.6, 0, 0, 0, kind, R, below=True)
    b += el(0, 0, 0, y, 'S', 'S') if S else W((0, 0), (0, y))
    return b + END


def c_par2(L, la='X', lb='Y', le=r'$\varepsilon$', lr=r'$r$', kind='L'):
    """電池（ε、r）接兩個並聯元件，伏特計接電池兩端。"""
    y = 3.2
    b = PIC + W((0, y), (0.7, y)) + cellr(0.7, y, le, lr) + W((3.6, y), (4.6, y))
    b += W((0.35, y), (0.35, y + 1.3)) + el(0.35, y + 1.3, 3.95, y + 1.3, 'V') + W((3.95, y + 1.3), (3.95, y))
    b += dot(0.35, y) + dot(3.95, y)
    b += W((4.6, y), (4.6, 0.5), (3.6, 0.5)) + W((0, y), (0, 0.5), (1.0, 0.5))
    b += W((1.0, 1.2), (1.0, -0.2)) + W((3.6, 1.2), (3.6, -0.2))
    b += el(1.0, 1.2, 3.6, 1.2, kind, la) + el(1.0, -0.2, 3.6, -0.2, kind, lb, below=True)
    b += dot(1.0, 0.5) + dot(3.6, 0.5)
    return b + END


def gr(x0, x1, xs, y0, y1, ys, xl, yl, lines=(), pts=(), labs=(), d=0.7, xf=None, yf=None, extra='', xevery=1, yevery=1):
    """方格線圖（正方形格）。lines：[(點列, 線型)]；pts：交叉點；labs：[(x, y, 文字, 位置)]（數據單位）。"""
    nx, ny = round((x1 - x0) / xs), round((y1 - y0) / ys)
    X = lambda v: (v - x0) / xs * d
    Y = lambda v: (v - y0) / ys * d
    Wd, H = nx * d, ny * d
    _nd = lambda st: len(('%g' % st).split('.')[1]) if '.' in ('%g' % st) else 0
    xf = xf or (lambda v, k=_nd(xs * xevery): '%.*f' % (k, v))
    yf = yf or (lambda v, k=_nd(ys * yevery): '%.*f' % (k, v))
    b = PIC + r'\draw[gray!25,very thin,step=%g] (0,0) grid (%g,%g);' % (d / 2, Wd, H)
    b += r'\draw[gray!60,thin,step=%g] (0,0) grid (%g,%g);' % (d, Wd, H)
    b += r'\draw[%s] (0,0) -- (%g,0) node[right] {%s};' % (AR, Wd + 0.45, xl)
    b += r'\draw[%s] (0,0) -- (0,%g) node[above] {%s};' % (AR, H + 0.45, yl)
    for i in range(0, nx + 1, xevery):
        if i == 0 and y0 == 0 and x0 == 0:
            continue
        b += r'\node[below,font=\footnotesize] at (%g,0) {%s};' % (i * d, xf(x0 + i * xs))
    for j in range(0, ny + 1, yevery):
        if j == 0 and y0 == 0 and x0 == 0:
            continue
        b += r'\node[left,font=\footnotesize] at (0,%g) {%s};' % (j * d, yf(y0 + j * ys))
    if x0 == 0 and y0 == 0:
        b += r'\node[below left,font=\footnotesize] at (0,0) {0};'
    for p, opt in lines:
        b += r'\draw[%s] ' % opt + ' -- '.join('(%.4f,%.4f)' % (X(a), Y(c)) for a, c in p) + ';'
    for a, c in pts:
        xx, yy = X(a), Y(c)
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (xx - 0.09, yy - 0.09, xx + 0.09, yy + 0.09, xx - 0.09, yy + 0.09, xx + 0.09, yy - 0.09)
    for a, c, t, pos in labs:
        b += r'\node[%s,fill=white,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (pos, X(a), Y(c), t)
    b += extra
    return b + END


XI, YV = r'$I$ / A', r'$V$ / V'
XmA = r'$I$ / mA'
TK = 'very thick'


def vline(eps, r, i_end):
    return ([(0, eps), (i_end, eps - r * i_end)], TK)


def table(rows, cw=1.3, hw=2.0):
    ncol = len(rows[0][1]) + 1
    rh = 0.62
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def tbl(rows, cw=1.3, hw=2.0):
    """rows：[((中, 英), [值...]), ...]"""
    return {'fig_zh': table([(r[0][0], r[1]) for r in rows], cw, hw),
            'fig_en': table([(r[0][1], r[1]) for r in rows], cw, hw)}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []
Q = []
_LET = list('ABCD' * 12 + 'AB')
random.Random(35).shuffle(_LET)
_LI = iter(_LET)


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = next(_LI)
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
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
    Q.append(d)


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)


VI, EM = 'vi', 'emf'
IDEAL_Z = '電錶都是理想的。'
IDEAL_E = 'The meters are ideal.'

# =====================================================================
# MC：V–I 圖（33 題）
# =====================================================================
EXPZ = r'一名學生用下圖的電路量度一個電池的電動勢 $\varepsilon$ 和內阻 $r$。'
EXPE = r'A student uses the circuit below to measure the e.m.f. $\varepsilon$ and internal resistance $r$ of a cell.'

# --- 易 ---
e, r = 1.6, 1.0
mc(VI, 1, r'下圖顯示一個電池的端電壓 $V$ 隨輸出電流 $I$ 的變化。這個電池的電動勢是多少？',
   r'The graph shows how the terminal voltage $V$ of a cell varies with the current $I$ it delivers. What is the e.m.f. of the cell?',
   Vv(e), [Vv(e - r * 1.0), Vv(1.0), Vv(2.0)],
   r'電動勢等於 $I=0$ 時的端電壓，即線在 $V$ 軸的截距 $=%s$ V。0.60 V 是 $I=1.0$ A 時的端電壓；1.0 V 是內阻的數值（%s $\Omega$）而非電動勢；2.0 V 只是 $V$ 軸的最大刻度。' % (sf(e, 2), sf(r, 2)),
   r'The e.m.f. equals the terminal voltage when $I=0$, i.e. the intercept on the $V$-axis $=%s$ V. 0.60 V is the terminal voltage at $I=1.0$ A; 1.0 V is the value of the internal resistance (%s $\Omega$), not the e.m.f.; 2.0 V is just the top of the $V$-axis.' % (sf(e, 2), sf(r, 2)),
   fig=gr(0, 1.0, 0.2, 0, 2.0, 0.4, XI, YV, [vline(e, r, 1.0)], d=0.9))

e, r = 4.5, 2.0
mc(VI, 1, r'下圖是一個電池組的 $V$–$I$ 線圖，其中 $V$ 是端電壓，$I$ 是輸出電流。電池組的內阻是多少？',
   r'The graph is the $V$–$I$ graph of a battery, where $V$ is the terminal voltage and $I$ is the current delivered. What is the internal resistance of the battery?',
   O(r), [O(4.5 / 1.5), O(1.5 / 1.5), O(1 / r)],
   r'$r=-$斜率 $=\dfrac{4.5-1.5}{1.5-0}=%s\ \Omega$。3.0 $\Omega$：以 $\dfrac{4.5}{1.5}$ 計（用了 $V$ 截距而不是 $V$ 的改變）；1.0 $\Omega$：以線末端的 $\dfrac{V}{I}$ 計，這是外電阻；0.50 $\Omega$：把 $\dfrac{\Delta I}{\Delta V}$ 當作內阻。' % sf(r, 2),
   r'$r=-$gradient $=\dfrac{4.5-1.5}{1.5-0}=%s\ \Omega$. 3.0 $\Omega$: used $\dfrac{4.5}{1.5}$ (the intercept instead of the change in $V$); 1.0 $\Omega$: $\dfrac{V}{I}$ at the end of the line, which is the external resistance; 0.50 $\Omega$: took $\dfrac{\Delta I}{\Delta V}$ as the internal resistance.' % sf(r, 2),
   fig=gr(0, 2.0, 0.25, 0, 5.0, 0.5, XI, YV, [vline(e, r, 1.5)], d=0.55, xevery=2))

mc(VI, 1, r'在電池的 $V$–$I$ 線圖中（$V$：端電壓；$I$：輸出電流），線在 $V$ 軸的截距代表甚麼？',
   r'In the $V$–$I$ graph of a cell ($V$: terminal voltage; $I$: current delivered), what does the intercept on the $V$-axis represent?',
   ('電池的電動勢', 'the e.m.f. of the cell'),
   [('電池的內阻', 'the internal resistance of the cell'),
    ('電池短路時的端電壓', 'the terminal voltage when the cell is short-circuited'),
    ('電池可輸出的最大電流', 'the maximum current the cell can deliver')],
   r'$V=\varepsilon-Ir$。當 $I=0$（沒有電流），$V=\varepsilon$，所以 $V$ 軸截距是電動勢。內阻是斜率的負值；短路時 $V=0$；最大（短路）電流是 $I$ 軸的截距。',
   r'$V=\varepsilon-Ir$. When $I=0$ (no current), $V=\varepsilon$, so the $V$-intercept is the e.m.f. The internal resistance is minus the gradient; when short-circuited $V=0$; the maximum (short-circuit) current is the $I$-intercept.')

mc(VI, 1, r'一個電池的電動勢為 $\varepsilon$，內阻為 $r$。把它的端電壓 $V$ 對輸出電流 $I$ 作圖，得一條直線。這條直線的斜率是多少？',
   r'A cell has e.m.f. $\varepsilon$ and internal resistance $r$. Its terminal voltage $V$ is plotted against the current $I$ it delivers, giving a straight line. What is the gradient of the line?',
   '$-r$', ['$r$', r'$-\dfrac{1}{r}$', r'$\varepsilon$'],
   r'$V=\varepsilon-Ir=-rI+\varepsilon$，與 $y=mx+c$ 比較，斜率 $m=-r$，截距 $c=\varepsilon$。$r$：忽略了端電壓隨電流增加而下降（斜率是負值）；$-\dfrac{1}{r}$：把軸對調了；$\varepsilon$：是截距不是斜率。',
   r'$V=\varepsilon-Ir=-rI+\varepsilon$. Comparing with $y=mx+c$: gradient $m=-r$, intercept $c=\varepsilon$. $r$: ignores that $V$ falls as $I$ rises (negative gradient); $-\dfrac{1}{r}$: axes swapped; $\varepsilon$: this is the intercept, not the gradient.')

mc(VI, 1, r'在量度電池的電動勢和內阻的實驗中，伏特計和安培計應怎樣連接？',
   r'In an experiment to measure the e.m.f. and internal resistance of a cell, how should the voltmeter and the ammeter be connected?',
   ('伏特計接在電池兩端；安培計與電池及可變電阻器串聯', 'Voltmeter across the terminals of the cell; ammeter in series with the cell and the variable resistor'),
   [('伏特計與電池串聯；安培計接在電池兩端', 'Voltmeter in series with the cell; ammeter across the terminals of the cell'),
    ('伏特計和安培計都與電池串聯', 'Both the voltmeter and the ammeter in series with the cell'),
    ('伏特計和安培計都接在可變電阻器兩端', 'Both the voltmeter and the ammeter across the variable resistor')],
   r'伏特計要量度端電壓，所以與電池並聯；安培計要量度通過電池的電流，所以串聯在電路中。伏特計電阻很大，串聯會令電流近乎零；安培計電阻很小，並聯會令電池近乎短路。',
   r'The voltmeter measures the terminal voltage, so it goes across (in parallel with) the cell; the ammeter measures the current through the cell, so it goes in series. A voltmeter in series (very high resistance) makes the current almost zero; an ammeter in parallel (very low resistance) almost short-circuits the cell.')

e, I1, V1 = 1.48, 0.40, 1.28
r = (e - V1) / I1
mc(VI, 1, r'一個電池接上理想伏特計、安培計、可變電阻器和開關。開關斷開時，接在電池兩端的伏特計讀數為 1.48 V；開關閉合後，安培計讀數為 0.40 A，伏特計讀數為 1.28 V。電池的內阻是多少？',
   r'A cell is connected to an ideal voltmeter, an ammeter, a variable resistor and a switch. With the switch open, the voltmeter across the cell reads 1.48 V. With the switch closed, the ammeter reads 0.40 A and the voltmeter reads 1.28 V. What is the internal resistance of the cell?',
   O(r), [O(V1 / I1), O(e / I1), O(I1 / (e - V1))],
   r'開關斷開時沒有電流，讀數即電動勢 $\varepsilon=1.48$ V。$r=\dfrac{\varepsilon-V}{I}=\dfrac{1.48-1.28}{0.40}=%s\ \Omega$。3.2 $\Omega$：$\dfrac{V}{I}$ 是可變電阻器的電阻；3.7 $\Omega$：$\dfrac{\varepsilon}{I}$ 是總電阻；2.0 $\Omega$：把式子倒轉了。' % sf(r, 2),
   r'With the switch open there is no current, so the reading is the e.m.f., $\varepsilon=1.48$ V. $r=\dfrac{\varepsilon-V}{I}=\dfrac{1.48-1.28}{0.40}=%s\ \Omega$. 3.2 $\Omega$: $\dfrac{V}{I}$ is the resistance of the variable resistor; 3.7 $\Omega$: $\dfrac{\varepsilon}{I}$ is the total resistance; 2.0 $\Omega$: the ratio inverted.' % sf(r, 2))

mc(VI, 1, EXPZ + '電路中可變電阻器 R 的作用是甚麼？',
   EXPE + ' What is the purpose of the variable resistor R in the circuit?',
   ('改變電路中的電流，以取得多組 $V$ 和 $I$ 的讀數', 'To change the current in the circuit so that several sets of $V$ and $I$ readings can be taken'),
   [('令電池的電動勢保持不變', 'To keep the e.m.f. of the cell constant'),
    ('減少電池的內阻', 'To reduce the internal resistance of the cell'),
    ('令伏特計的讀數保持不變', 'To keep the voltmeter reading constant')],
   r'調節可變電阻器可改變外電阻，從而改變電流 $I$ 和端電壓 $V$，取得多組讀數來畫 $V$–$I$ 線圖。可變電阻器不能改變電池本身的電動勢或內阻；端電壓會隨電流改變，並非保持不變。',
   r'Adjusting the variable resistor changes the external resistance and hence the current $I$ and terminal voltage $V$, giving several sets of readings for the $V$–$I$ graph. It cannot change the e.m.f. or internal resistance of the cell itself, and the terminal voltage changes with the current.',
   **figs(c_exp))

mc(VI, 1, EXPZ + r'電池的內阻不可略去，電錶都是理想的。若把可變電阻器 R 的電阻調小，安培計和伏特計的讀數會怎樣改變？',
   EXPE + r' The internal resistance of the cell is not negligible and the meters are ideal. If the resistance of the variable resistor R is reduced, how do the ammeter and voltmeter readings change?',
   ('安培計讀數增加，伏特計讀數減少', 'Ammeter reading increases, voltmeter reading decreases'),
   [('安培計讀數增加，伏特計讀數增加', 'Ammeter reading increases, voltmeter reading increases'),
    ('安培計讀數減少，伏特計讀數增加', 'Ammeter reading decreases, voltmeter reading increases'),
    ('安培計讀數增加，伏特計讀數不變', 'Ammeter reading increases, voltmeter reading unchanged')],
   r'總電阻 $R+r$ 減少，電流 $I=\dfrac{\varepsilon}{R+r}$ 增加。內阻上的電壓 $Ir$ 增加，所以端電壓 $V=\varepsilon-Ir$ 減少。「伏特計讀數不變」只在內阻可略去時才成立。',
   r'The total resistance $R+r$ decreases, so $I=\dfrac{\varepsilon}{R+r}$ increases. The p.d. across the internal resistance $Ir$ increases, so the terminal voltage $V=\varepsilon-Ir$ decreases. ‘Unchanged’ would only be true if the internal resistance were negligible.',
   **figs(c_exp))

mc(VI, 1, r'把電池的 $V$–$I$ 線圖（$V$：端電壓；$I$：輸出電流）延長至與 $I$ 軸相交。交點的 $I$ 值代表甚麼？',
   r'The $V$–$I$ graph of a cell ($V$: terminal voltage; $I$: current delivered) is extended to meet the $I$-axis. What does the value of $I$ at this point represent?',
   ('用一條電阻可略去不計的導線連接電池兩端時的電流', 'The current when the terminals are joined by a wire of negligible resistance'),
   [('電池沒有接上負載時的電流', 'The current when no load is connected to the cell'),
    ('電池的內阻', 'The internal resistance of the cell'),
    ('外電阻等於內阻時的電流', 'The current when the external resistance equals the internal resistance')],
   r'在 $I$ 軸上 $V=0$，即外電阻為零（短路），電流 $I=\dfrac{\varepsilon}{r}$。沒有負載時 $I=0$；內阻是斜率的大小；外電阻等於內阻時 $I=\dfrac{\varepsilon}{2r}$，只是短路電流的一半。',
   r'On the $I$-axis $V=0$, i.e. zero external resistance (short circuit), so $I=\dfrac{\varepsilon}{r}$. With no load $I=0$; the internal resistance is the magnitude of the gradient; when the external resistance equals $r$, $I=\dfrac{\varepsilon}{2r}$, only half the short-circuit current.')

e, r, I = 2.4, 1.5, 0.60
V = e - I * r
mc(VI, 1, r'下圖是一個電池的 $V$–$I$ 線圖。電池輸出 0.60 A 的電流時，它的端電壓是多少？',
   r'The graph is the $V$–$I$ graph of a cell. What is the terminal voltage of the cell when it delivers a current of 0.60 A?',
   Vv(V), [Vv(I * r), Vv(e), Vv(e + I * r)],
   r'由圖讀出 $\varepsilon=2.4$ V，$r=\dfrac{2.4}{1.6}=1.5\ \Omega$。$V=\varepsilon-Ir=2.4-0.60\times1.5=%s$ V（亦可直接在圖上讀出）。0.90 V 是內阻上的電壓 $Ir$；2.4 V 是電動勢；3.3 V：把 $Ir$ 加上而不是減去。' % sf(V, 2),
   r'From the graph $\varepsilon=2.4$ V and $r=\dfrac{2.4}{1.6}=1.5\ \Omega$. $V=\varepsilon-Ir=2.4-0.60\times1.5=%s$ V (it can also be read directly from the graph). 0.90 V is the p.d. $Ir$ across the internal resistance; 2.4 V is the e.m.f.; 3.3 V: $Ir$ added instead of subtracted.' % sf(V, 2),
   fig=gr(0, 1.6, 0.2, 0, 2.4, 0.3, XI, YV, [vline(e, r, 1.6)], d=0.7))

# --- 中 ---
I1, V1, I2, V2 = 0.25, 2.70, 0.75, 2.10
r = (V1 - V2) / (I2 - I1)
e = V1 + I1 * r
mc(VI, 2, r'一名學生量度一個電池組的端電壓 $V$ 和輸出電流 $I$，得出下表的兩組讀數。電池組的電動勢和內阻分別是多少？',
   r'A student measures the terminal voltage $V$ and current $I$ of a battery and obtains the two sets of readings in the table. What are the e.m.f. and the internal resistance of the battery?',
   pr(Vv(e), O(r)), [pr(Vv(V1, 3), O(r)), pr(Vv(e), O(1 / r)), pr(Vv(e), O((V1 - V2) / I1))],
   r'$r=\dfrac{\Delta V}{\Delta I}=\dfrac{2.70-2.10}{0.75-0.25}=%s\ \Omega$，$\varepsilon=V+Ir=2.70+0.25\times%s=%s$ V。2.70 V：誤把有電流時的端電壓當作電動勢；0.83 $\Omega$：把 $\dfrac{\Delta I}{\Delta V}$ 當作內阻；2.4 $\Omega$：以 $\Delta V$ 除以其中一個電流（而不是電流的改變）。' % (sf(r, 2), sf(r, 2), sf(e, 2)),
   r'$r=\dfrac{\Delta V}{\Delta I}=\dfrac{2.70-2.10}{0.75-0.25}=%s\ \Omega$, $\varepsilon=V+Ir=2.70+0.25\times%s=%s$ V. 2.70 V: the terminal voltage with a current flowing was taken as the e.m.f.; 0.83 $\Omega$: took $\dfrac{\Delta I}{\Delta V}$; 2.4 $\Omega$: divided $\Delta V$ by one current instead of the change in current.' % (sf(r, 2), sf(r, 2), sf(e, 2)),
   **tbl([(('$I$ / A', '$I$ / A'), ['0.25', '0.75']), (('$V$ / V', '$V$ / V'), ['2.70', '2.10'])]))

eX, rX, eY, rY = 3.0, 1.5, 2.0, 0.5
Ic = (eX - eY) / (rX - rY)
Vc = eX - Ic * rX
mc(VI, 2, r'下圖顯示兩個電池 X 和 Y 的 $V$–$I$ 線圖。以下哪些陳述是正確的？\\(1) X 的電動勢較 Y 的大。\\(2) X 的內阻較 Y 的小。\\(3) 當兩個電池都輸出 %s A 的電流時，它們的端電壓相同。' % sf(Ic, 2),
   r'The graph shows the $V$–$I$ graphs of two cells X and Y. Which of the following statements are correct?\\(1) The e.m.f. of X is larger than that of Y.\\(2) The internal resistance of X is smaller than that of Y.\\(3) When both cells deliver a current of %s A, their terminal voltages are the same.' % sf(Ic, 2),
   st('13'), [st('12'), st('23'), st('123')],
   r'(1) 正確：X 的 $V$ 截距 3.0 V 大於 Y 的 2.0 V。(2) 錯誤：X 的內阻 $=\dfrac{3.0}{2.0}=1.5\ \Omega$，Y 的內阻 $=\dfrac{2.0}{4.0}=0.50\ \Omega$，X 的線較陡，內阻較大。(3) 正確：兩線在 $I=%s$ A、$V=%s$ V 相交。' % (sf(Ic, 2), sf(Vc, 2)),
   r'(1) Correct: the $V$-intercept of X (3.0 V) is larger than that of Y (2.0 V). (2) Wrong: $r_X=\dfrac{3.0}{2.0}=1.5\ \Omega$, $r_Y=\dfrac{2.0}{4.0}=0.50\ \Omega$; the line of X is steeper, so X has the larger internal resistance. (3) Correct: the lines cross at $I=%s$ A, $V=%s$ V.' % (sf(Ic, 2), sf(Vc, 2)),
   fig=gr(0, 4.0, 0.5, 0, 3.0, 0.5, XI, YV, [vline(eX, rX, 2.0), vline(eY, rY, 4.0)],
          labs=[(1.9, 0.3, 'X', 'right'), (2.85, 0.68, 'Y', 'above right')], d=0.65))

mc(VI, 2, r'一名學生畫出一個電池的 $V$–$I$ 線圖。他再把兩個與它相同的電池串聯，畫出這個串聯組合的 $V$–$I$ 線圖。與單一電池的線圖比較，新線圖在 $V$ 軸的截距和斜率的大小會怎樣？',
   r'A student plots the $V$–$I$ graph of a cell. He then connects two such identical cells in series and plots the $V$–$I$ graph of the combination. Compared with the graph of a single cell, how are the intercept on the $V$-axis and the magnitude of the gradient of the new graph?',
   ('截距加倍，斜率的大小加倍', 'Intercept doubled, magnitude of gradient doubled'),
   [('截距加倍，斜率的大小不變', 'Intercept doubled, magnitude of gradient unchanged'),
    ('截距不變，斜率的大小減半', 'Intercept unchanged, magnitude of gradient halved'),
    ('截距加倍，斜率的大小減半', 'Intercept doubled, magnitude of gradient halved')],
   r'相同電池串聯時，電動勢和內阻都相加：$\varepsilon_{\text{總}}=2\varepsilon$，$r_{\text{總}}=2r$。截距（電動勢）和斜率的大小（內阻）都加倍。「截距不變、斜率減半」是兩個電池並聯的情況。',
   r'For identical cells in series, both e.m.f.s and internal resistances add: $\varepsilon_{\text{total}}=2\varepsilon$, $r_{\text{total}}=2r$. Both the intercept (e.m.f.) and the magnitude of the gradient (internal resistance) are doubled. ‘Intercept unchanged, gradient halved’ is the case of two cells in parallel.')

e, r = 1.5, 0.80
mc(VI, 2, r'兩個相同的電池，每個的電動勢為 1.5 V，內阻為 0.80 $\Omega$。把它們並聯後，畫出這組合的 $V$–$I$ 線圖。線圖在 $V$ 軸的截距和斜率的大小分別是多少？',
   r'Two identical cells, each of e.m.f. 1.5 V and internal resistance 0.80 $\Omega$, are connected in parallel and the $V$–$I$ graph of the combination is plotted. What are the intercept on the $V$-axis and the magnitude of the gradient of the graph?',
   pr(Vv(e), r'%s V A$^{-1}$' % sf(r / 2, 2)),
   [pr(Vv(2 * e), r'%s V A$^{-1}$' % sf(2 * r, 2)), pr(Vv(e), r'%s V A$^{-1}$' % sf(2 * r, 2)), pr(Vv(2 * e), r'%s V A$^{-1}$' % sf(r / 2, 2))],
   r'相同電池並聯：電動勢不變（1.5 V），內阻是兩個 0.80 $\Omega$ 並聯 $=%s\ \Omega$。所以截距 1.5 V，斜率的大小 %s V A$^{-1}$。3.0 V 和 1.6 V A$^{-1}$ 是串聯的情況；其餘兩個選項把串聯和並聯的規則混在一起。' % (sf(r / 2, 2), sf(r / 2, 2)),
   r'Identical cells in parallel: the e.m.f. is unchanged (1.5 V) and the internal resistance is two 0.80 $\Omega$ in parallel $=%s\ \Omega$. So the intercept is 1.5 V and the gradient magnitude is %s V A$^{-1}$. 3.0 V with 1.6 V A$^{-1}$ is the series case; the other two options mix the series and parallel rules.' % (sf(r / 2, 2), sf(r / 2, 2)))

e, r, I = 6.0, 2.0, 1.0
V = e - I * r
mc(VI, 2, r'下圖是一個電池組的 $V$–$I$ 線圖。電池組接上一個可變電阻器（電錶都是理想的）。調節可變電阻器至電流為 1.0 A。此時可變電阻器的電阻是多少？',
   r'The graph is the $V$–$I$ graph of a battery. The battery is connected to a variable resistor (the meters are ideal), which is adjusted until the current is 1.0 A. What is the resistance of the variable resistor at this moment?',
   O(V / I), [O(r), O(e / I), O(I / V)],
   r'由圖讀出 $I=1.0$ A 時 $V=%s$ V。可變電阻器兩端的電壓就是端電壓，所以 $R=\dfrac{V}{I}=\dfrac{%s}{1.0}=%s\ \Omega$。2.0 $\Omega$ 是內阻（斜率的大小）；6.0 $\Omega$：$\dfrac{\varepsilon}{I}$ 是總電阻 $R+r$；0.25 $\Omega$：把 $\dfrac{I}{V}$ 當電阻。' % (sf(V, 2), sf(V, 2), sf(V / I, 2)),
   r'From the graph, at $I=1.0$ A, $V=%s$ V. The p.d. across the variable resistor is the terminal voltage, so $R=\dfrac{V}{I}=\dfrac{%s}{1.0}=%s\ \Omega$. 2.0 $\Omega$ is the internal resistance (gradient magnitude); 6.0 $\Omega$: $\dfrac{\varepsilon}{I}$ is the total resistance $R+r$; 0.25 $\Omega$: used $\dfrac{I}{V}$.' % (sf(V, 2), sf(V, 2), sf(V / I, 2)),
   fig=gr(0, 3.0, 0.5, 0, 6.0, 1.0, XI, YV, [vline(e, r, 3.0)], d=0.7))

e, r, I = 3.0, 1.0, 2.0
V = e - I * r
mc(VI, 2, r'下圖是一個電池的 $V$–$I$ 線圖。電池輸出 2.0 A 的電流時，輸出至外電路的功率是多少？',
   r'The graph is the $V$–$I$ graph of a cell. When the cell delivers a current of 2.0 A, what is the power delivered to the external circuit?',
   Ww(V * I), [Ww(e * I), Ww(I * I * r), Ww(V / I)],
   r'由圖讀出 $I=2.0$ A 時 $V=%s$ V。輸出功率 $P=VI=%s\times2.0=%s$ W。6.0 W 是電池產生的總功率 $\varepsilon I$；4.0 W 是內阻消耗的功率 $I^2r$；0.50 W：以 $\dfrac{V}{I}$ 計。' % (sf(V, 2), sf(V, 2), sf(V * I, 2)),
   r'From the graph, at $I=2.0$ A, $V=%s$ V. Output power $P=VI=%s\times2.0=%s$ W. 6.0 W is the total power $\varepsilon I$ produced by the cell; 4.0 W is the power $I^2r$ wasted in the internal resistance; 0.50 W: used $\dfrac{V}{I}$.' % (sf(V, 2), sf(V, 2), sf(V * I, 2)),
   fig=gr(0, 3.0, 0.5, 0, 3.0, 0.5, XI, YV, [vline(e, r, 3.0)], d=0.7))

e, r, R = 3.0, 2.0, 4.0
I = e / (R + r)
mc(VI, 2, r'下圖是一個電池的 $V$–$I$ 線圖。若把這個電池接上一個 4.0 $\Omega$ 電阻器，電流是多少？',
   r'The graph is the $V$–$I$ graph of a cell. If the cell is connected to a 4.0 $\Omega$ resistor, what is the current?',
   Aa(I), [Aa(e / R), Aa(e / r), Aa(e / (R + 2 * r))],
   r'由圖：$\varepsilon=3.0$ V，$r=\dfrac{3.0}{1.5}=%s\ \Omega$。$I=\dfrac{\varepsilon}{R+r}=\dfrac{3.0}{4.0+2.0}=%s$ A。0.75 A：忽略了內阻；1.5 A：只用了內阻（短路電流）；0.38 A：把內阻計算了兩次。' % (sf(r, 2), sf(I, 2)),
   r'From the graph: $\varepsilon=3.0$ V, $r=\dfrac{3.0}{1.5}=%s\ \Omega$. $I=\dfrac{\varepsilon}{R+r}=\dfrac{3.0}{4.0+2.0}=%s$ A. 0.75 A: internal resistance ignored; 1.5 A: used only $r$ (short-circuit current); 0.38 A: $r$ counted twice.' % (sf(r, 2), sf(I, 2)),
   fig=gr(0, 2.0, 0.25, 0, 3.5, 0.5, XI, YV, [vline(e, r, 1.5)], d=0.6, xevery=2))

mc(VI, 2, r'一個舊電池的電動勢與新電池大致相同，但內阻較大。以下有關兩者 $V$–$I$ 線圖的陳述，哪些是正確的？\\(1) 兩線在 $V$ 軸的截距大致相同。\\(2) 舊電池的線較陡。\\(3) 舊電池的線在 $I$ 軸的截距較大。',
   r'An old cell has about the same e.m.f. as a new cell but a larger internal resistance. Which of the following statements about their $V$–$I$ graphs are correct?\\(1) The two lines have about the same intercept on the $V$-axis.\\(2) The line of the old cell is steeper.\\(3) The line of the old cell has a larger intercept on the $I$-axis.',
   st('12'), [st('1'), st('13'), st('123')],
   r'(1) 正確：$V$ 截距等於電動勢，兩者相同。(2) 正確：斜率的大小等於內阻，舊電池內阻較大，線較陡。(3) 錯誤：$I$ 軸截距 $=\dfrac{\varepsilon}{r}$，$r$ 較大，截距較小。',
   r'(1) Correct: the $V$-intercept equals the e.m.f., which is the same. (2) Correct: the gradient magnitude equals $r$, which is larger for the old cell, so its line is steeper. (3) Wrong: the $I$-intercept is $\dfrac{\varepsilon}{r}$, which is smaller when $r$ is larger.')

e0, r0 = 1.5, 0.5
lines = [vline(e0, r0, 3.0), ([(0, 1.5), (1.5, 0)], 'thick,dashed'), ([(0, 1.5), (4.0, 0)], 'thick,dashed'),
         ([(0, 1.0), (2.0, 0)], 'thick,dashed'), ([(0, 1.0), (1.0, 0)], 'thick,dashed')]
mc(VI, 2, r'下圖中的實線是一個電池的 $V$–$I$ 線圖，虛線 P、Q、R、S 是另外四個電池的線圖。若改用另一個電動勢相同但內阻較大的電池，它的線圖會是哪一條？',
   r'The solid line in the graph is the $V$–$I$ graph of a cell; the dashed lines P, Q, R and S are the graphs of four other cells. Which line would be the graph of a cell with the same e.m.f. but a larger internal resistance?',
   'P', ['Q', 'R', 'S'],
   r'電動勢相同 ⇒ $V$ 截距相同（1.5 V）；內阻較大 ⇒ 線較陡，$I$ 軸截距較小。P 符合。Q 截距相同但較平坦（內阻較小）；R 與實線平行（內阻相同、電動勢較小）；S 的內阻較大，但電動勢較小。',
   r'Same e.m.f. ⇒ same $V$-intercept (1.5 V); larger internal resistance ⇒ steeper line with a smaller $I$-intercept. P fits. Q has the same intercept but is less steep (smaller $r$); R is parallel to the solid line (same $r$, smaller e.m.f.); S has a larger $r$ but a smaller e.m.f.',
   fig=gr(0, 4.0, 0.5, 0, 2.0, 0.25, XI, YV, lines,
          labs=[(1.5, 0.02, 'P', 'above right'), (3.85, 0.02, 'Q', 'above right'), (2.0, 0.02, 'R', 'above right'), (1.0, 0.02, 'S', 'above right')], d=0.6, yevery=2))

mc(VI, 2, r'在量度電池電動勢和內阻的實驗中，每組讀數記錄後都應立即斷開開關。主要原因是甚麼？',
   r'In an experiment to measure the e.m.f. and internal resistance of a cell, the switch should be opened immediately after each set of readings is taken. What is the main reason?',
   ('避免電池持續輸出電流而變熱和耗電，令電動勢及內阻改變', 'To avoid the cell delivering current continuously, heating up and running down, which would change its e.m.f. and internal resistance'),
   [('避免伏特計被燒毀', 'To prevent the voltmeter from burning out'),
    ('令安培計的讀數較大', 'To make the ammeter reading larger'),
    ('令伏特計的讀數等於電動勢', 'To make the voltmeter reading equal to the e.m.f.')],
   r'電池長時間輸出電流會變熱及耗電，電動勢下降、內阻改變，令各組讀數不是在同一個 $\varepsilon$ 和 $r$ 下量得。伏特計並不會因此燒毀；斷開開關與安培計讀數大小無關；量度時伏特計讀的是端電壓。',
   r'If the cell delivers current for a long time it heats up and runs down; its e.m.f. falls and its internal resistance changes, so the readings would not all correspond to the same $\varepsilon$ and $r$. The voltmeter is not at risk; opening the switch does not affect the size of the ammeter readings; during a reading the voltmeter shows the terminal voltage.')

e, Iq, Vq = 3.0, 50e-3, 2.0
r = (e - Vq) / Iq
mc(VI, 2, r'下圖是一顆鈕扣電池的 $V$–$I$ 線圖。注意電流以 mA 為單位。電池的內阻是多少？',
   r'The graph is the $V$–$I$ graph of a button cell. Note that the current is in mA. What is the internal resistance of the cell?',
   O(r), [O((e - Vq) / 50, 2), O(e / Iq), O(Vq / Iq)],
   r'由圖讀出 $I=50$ mA 時 $V=2.0$ V。$r=\dfrac{3.0-2.0}{50\times10^{-3}}=%s\ \Omega$。0.020 $\Omega$：mA 沒有換算成 A；60 $\Omega$：$\dfrac{\varepsilon}{I}$ 是總電阻；40 $\Omega$：$\dfrac{V}{I}$ 是外電阻。' % sf(r, 2),
   r'From the graph, $V=2.0$ V at $I=50$ mA. $r=\dfrac{3.0-2.0}{50\times10^{-3}}=%s\ \Omega$. 0.020 $\Omega$: mA not converted to A; 60 $\Omega$: $\dfrac{\varepsilon}{I}$ is the total resistance; 40 $\Omega$: $\dfrac{V}{I}$ is the external resistance.' % sf(r, 2),
   fig=gr(0, 80, 10, 0, 3.5, 0.5, XmA, YV, [([(0, e), (80, e - r * 0.080)], TK)], d=0.6))

e, I1, V1 = 0.90, 0.50e-3, 0.60
r = (e - V1) / I1
mc(VI, 2, r'把一塊鋅片和一塊銅片插進檸檬，製成一個「檸檬電池」。沒有接上負載時，理想伏特計在電池兩端的讀數為 0.90 V；接上一個電阻器後，電流為 0.50 mA，伏特計讀數降至 0.60 V。檸檬電池的內阻是多少？',
   r'A ‘lemon cell’ is made by inserting a zinc strip and a copper strip into a lemon. With no load, an ideal voltmeter across it reads 0.90 V. When a resistor is connected, the current is 0.50 mA and the voltmeter reading falls to 0.60 V. What is the internal resistance of the lemon cell?',
   O(r), [O((e - V1) / 0.50), O(e / I1), O(V1 / I1)],
   r'$r=\dfrac{\varepsilon-V}{I}=\dfrac{0.90-0.60}{0.50\times10^{-3}}=%s\ \Omega$。0.60 $\Omega$：mA 沒有換算；1800 $\Omega$：$\dfrac{\varepsilon}{I}$ 是總電阻；1200 $\Omega$：$\dfrac{V}{I}$ 是外電阻器的電阻。' % sf(r, 2),
   r'$r=\dfrac{\varepsilon-V}{I}=\dfrac{0.90-0.60}{0.50\times10^{-3}}=%s\ \Omega$. 0.60 $\Omega$: mA not converted; 1800 $\Omega$: $\dfrac{\varepsilon}{I}$ is the total resistance; 1200 $\Omega$: $\dfrac{V}{I}$ is the resistance of the external resistor.' % sf(r, 2))

E4, R4, n = 6.0, 2.0, 4
mc(VI, 2, r'一個電池組由 4 個相同的電池串聯而成。它的 $V$–$I$ 線圖如下。每個電池的電動勢和內阻分別是多少？',
   r'A battery consists of 4 identical cells in series. Its $V$–$I$ graph is shown. What are the e.m.f. and internal resistance of each cell?',
   pr(Vv(E4 / n), O(R4 / n)), [pr(Vv(E4), O(R4)), pr(Vv(E4 / n), O(R4 * n)), pr(Vv(E4 / n), O(R4))],
   r'由圖：電池組 $\varepsilon=6.0$ V，$r=\dfrac{6.0}{3.0}=2.0\ \Omega$。串聯時電動勢和內阻都相加，每個電池 $\varepsilon=\dfrac{6.0}{4}=%s$ V，$r=\dfrac{2.0}{4}=%s\ \Omega$。6.0 V、2.0 $\Omega$ 是整個電池組的數值；8.0 $\Omega$：把內阻乘以 4；2.0 $\Omega$：以為串聯時內阻不變。' % (sf(E4 / n, 2), sf(R4 / n, 2)),
   r'From the graph: battery $\varepsilon=6.0$ V, $r=\dfrac{6.0}{3.0}=2.0\ \Omega$. In series both e.m.f.s and internal resistances add, so for each cell $\varepsilon=\dfrac{6.0}{4}=%s$ V and $r=\dfrac{2.0}{4}=%s\ \Omega$. 6.0 V, 2.0 $\Omega$ are for the whole battery; 8.0 $\Omega$: multiplied by 4; 2.0 $\Omega$: assumed $r$ unchanged in series.' % (sf(E4 / n, 2), sf(R4 / n, 2)),
   fig=gr(0, 3.0, 0.5, 0, 6.0, 1.0, XI, YV, [vline(E4, R4, 3.0)], d=0.7))

mc(VI, 2, EXPZ + r'電錶都是理想的。對於每一組讀數，伏特計讀數 $V$ 除以安培計讀數 $I$ 所得的 $\dfrac{V}{I}$ 代表甚麼？',
   EXPE + r' The meters are ideal. For each set of readings, what does $\dfrac{V}{I}$ (voltmeter reading divided by ammeter reading) represent?',
   ('當時可變電阻器 R 的電阻', 'The resistance of the variable resistor R at that moment'),
   [('電池的內阻', 'The internal resistance of the cell'),
    ('電路的總電阻', 'The total resistance of the circuit'),
    ('電池的電動勢', 'The e.m.f. of the cell')],
   r'伏特計讀的是端電壓，即外電路（可變電阻器）兩端的電壓，所以 $\dfrac{V}{I}$ 是可變電阻器的電阻。內阻要由 $\dfrac{\Delta V}{\Delta I}$（斜率）求得；總電阻是 $\dfrac{\varepsilon}{I}$；$\dfrac{V}{I}$ 的單位是 $\Omega$，不可能是電動勢。',
   r'The voltmeter reads the terminal voltage, which is the p.d. across the external circuit (the variable resistor), so $\dfrac{V}{I}$ is the resistance of the variable resistor. The internal resistance comes from $\dfrac{\Delta V}{\Delta I}$ (the gradient); the total resistance is $\dfrac{\varepsilon}{I}$; $\dfrac{V}{I}$ has the unit $\Omega$, so it cannot be an e.m.f.',
   **figs(c_exp))

e, k = 4.5, 1.5
mc(VI, 2, r'一個電池組的 $V$–$I$ 線圖在 $V$ 軸的截距為 4.5 V，斜率為 $-1.5$ V A$^{-1}$。若把線延長，它在 $I$ 軸的截距是多少？',
   r'The $V$–$I$ graph of a battery has an intercept of 4.5 V on the $V$-axis and a gradient of $-1.5$ V A$^{-1}$. If the line is extended, what is its intercept on the $I$-axis?',
   Aa(e / k), [Aa(e * k, 3), Aa(k / e), Aa(k)],
   r'$I$ 軸截距（短路電流）$=\dfrac{\varepsilon}{r}=\dfrac{4.5}{1.5}=%s$ A。6.75 A：把 $\varepsilon$ 和 $r$ 相乘；0.33 A：把比例倒轉；1.5 A：把斜率的數值當作電流。' % sf(e / k, 2),
   r'$I$-intercept (short-circuit current) $=\dfrac{\varepsilon}{r}=\dfrac{4.5}{1.5}=%s$ A. 6.75 A: multiplied $\varepsilon$ by $r$; 0.33 A: ratio inverted; 1.5 A: took the gradient value as the current.' % sf(e / k, 2))

mc(VI, 2, EXPZ + r'電錶都是理想的。學生調節可變電阻器 R，直至伏特計讀數剛好等於開關斷開時讀數的一半。此時 R 的電阻等於甚麼？',
   EXPE + r' The meters are ideal. The student adjusts R until the voltmeter reading is exactly half of the reading when the switch is open. What is the resistance of R at this moment?',
   ('電池的內阻 $r$', 'The internal resistance $r$ of the cell'),
   [('內阻的兩倍 $2r$', 'Twice the internal resistance, $2r$'),
    (r'內阻的一半 $\dfrac{r}{2}$', r'Half the internal resistance, $\dfrac{r}{2}$'),
    ('零', 'Zero')],
   r'開關斷開時讀數為 $\varepsilon$。$V=\dfrac{\varepsilon}{2}$ 時內阻上的電壓也是 $\dfrac{\varepsilon}{2}$。R 與 $r$ 串聯，電流相同，電壓相同 ⇒ 電阻相同：$R=r$。$R=0$ 時 $V=0$（短路）。',
   r'With the switch open the reading is $\varepsilon$. When $V=\dfrac{\varepsilon}{2}$, the p.d. across $r$ is also $\dfrac{\varepsilon}{2}$. R and $r$ are in series with the same current, so equal p.d.s mean equal resistances: $R=r$. $R=0$ would give $V=0$ (short circuit).',
   **figs(c_exp))

e, r, I = 1.5, 0.5, 1.2
mc(VI, 2, r'下圖是一個電池的 $V$–$I$ 線圖。電池輸出 1.2 A 的電流時，在電池內阻中每秒轉化為內能的能量是多少？',
   r'The graph is the $V$–$I$ graph of a cell. When the cell delivers a current of 1.2 A, how much energy is converted to internal energy in the internal resistance each second?',
   '%s J' % sf(I * I * r, 2), ['%s J' % sf(I * r, 2), '%s J' % sf((e - I * r) * I, 2), '%s J' % sf(e * I, 2)],
   r'由圖：$r=\dfrac{1.5}{3.0}=0.50\ \Omega$。內阻中的功率 $=I^2r=1.2^2\times0.50=%s$ W，即每秒 %s J。0.60 J：只計了 $Ir$（電壓）；1.1 J 是輸出至外電路的功率 $VI$；1.8 J 是電池的總功率 $\varepsilon I$。' % (sf(I * I * r, 2), sf(I * I * r, 2)),
   r'From the graph: $r=\dfrac{1.5}{3.0}=0.50\ \Omega$. Power in $r$ $=I^2r=1.2^2\times0.50=%s$ W, i.e. %s J each second. 0.60 J: only $Ir$ (a voltage) calculated; 1.1 J is the output power $VI$; 1.8 J is the total power $\varepsilon I$.' % (sf(I * I * r, 2), sf(I * I * r, 2)),
   fig=gr(0, 3.0, 0.5, 0, 2.0, 0.25, XI, YV, [vline(e, r, 3.0)], d=0.6, yevery=2))

# --- 難 ---
e, r = 1.50, 0.80
Iend = 0.50
Vend = e - r * Iend
Ifalse = (e - 1.0) / r
mc(VI, 3, r'下圖是一個電池的 $V$–$I$ 線圖。注意 $V$ 軸由 1.0 V 開始。電池的內阻是多少？',
   r'The graph is the $V$–$I$ graph of a cell. Note that the $V$-axis starts at 1.0 V. What is the internal resistance of the cell?',
   O(r), [O(e / Ifalse), O(Vend / Iend), O(e / Iend)],
   r'$r=\dfrac{\Delta V}{\Delta I}=\dfrac{1.50-%s}{0.50-0}=%s\ \Omega$。2.4 $\Omega$：把線與橫軸（$V=1.0$ V，不是 $V=0$）的交點 %s A 當作短路電流，以 $\dfrac{1.50}{%s}$ 計；2.2 $\Omega$：$\dfrac{V}{I}$ 是外電阻；3.0 $\Omega$：以 $\dfrac{\varepsilon}{I}$ 計。' % (sf(Vend, 2), sf(r, 2), sf(Ifalse, 3), sf(Ifalse, 3)),
   r'$r=\dfrac{\Delta V}{\Delta I}=\dfrac{1.50-%s}{0.50-0}=%s\ \Omega$. 2.4 $\Omega$: took the point where the line meets the horizontal axis (at $V=1.0$ V, not $V=0$), %s A, as the short-circuit current and used $\dfrac{1.50}{%s}$; 2.2 $\Omega$: $\dfrac{V}{I}$ is the external resistance; 3.0 $\Omega$: used $\dfrac{\varepsilon}{I}$.' % (sf(Vend, 2), sf(r, 2), sf(Ifalse, 3), sf(Ifalse, 3)),
   fig=gr(0, 0.7, 0.1, 1.0, 1.6, 0.1, XI, YV, [([(0, e), (Ifalse, 1.0)], TK)], d=0.8))

R0, k = 3.0, 3.6
r = k - R0
mc(VI, 3, r'一個電池的內阻很小。為了避免電流過大，一名學生把一個 3.0 $\Omega$ 的定值電阻器 $R_0$ 與電池串聯，並把伏特計接在「電池 + $R_0$」兩端，其餘電路與一般實驗相同。畫出伏特計讀數 $V$ 對電流 $I$ 的線圖，斜率為 $-3.6$ V A$^{-1}$。電池的內阻是多少？',
   r'A cell has a very small internal resistance. To avoid a large current, a student connects a fixed 3.0 $\Omega$ resistor $R_0$ in series with the cell and connects the voltmeter across ‘cell + $R_0$’; the rest of the circuit is as usual. The graph of the voltmeter reading $V$ against the current $I$ has a gradient of $-3.6$ V A$^{-1}$. What is the internal resistance of the cell?',
   O(r), [O(k), O(k + R0), O(1 / k, 2)],
   r'把電池和 $R_0$ 當作一個「電池」，它的內阻為 $r+R_0$，所以斜率的大小 $=r+R_0=3.6\ \Omega$，$r=3.6-3.0=%s\ \Omega$。3.6 $\Omega$：忘記減去 $R_0$；6.6 $\Omega$：把 $R_0$ 加上；0.28 $\Omega$：取了斜率的倒數。' % sf(r, 2),
   r'Treat the cell and $R_0$ as one ‘cell’ with internal resistance $r+R_0$. The gradient magnitude $=r+R_0=3.6\ \Omega$, so $r=3.6-3.0=%s\ \Omega$. 3.6 $\Omega$: forgot to subtract $R_0$; 6.6 $\Omega$: added $R_0$; 0.28 $\Omega$: the reciprocal of the gradient.' % sf(r, 2))

mc(VI, 3, r'在量度電池電動勢和內阻的實驗中，伏特計接在電池兩端，但伏特計的電阻並非無限大。以下哪些陳述是正確的？\\(1) 由 $V$–$I$ 線圖在 $V$ 軸的截距所得的「電動勢」略小於真實數值。\\(2) 開關斷開時，伏特計的讀數略小於電動勢。\\(3) 伏特計的電阻愈大，誤差愈小。',
   r'In an experiment to measure the e.m.f. and internal resistance of a cell, the voltmeter is connected across the cell but its resistance is not infinite. Which of the following statements are correct?\\(1) The ‘e.m.f.’ obtained from the $V$-intercept of the $V$–$I$ graph is slightly smaller than the true value.\\(2) With the switch open, the voltmeter reading is slightly less than the e.m.f.\\(3) The larger the resistance of the voltmeter, the smaller the error.',
   st('123'), [st('12'), st('13'), st('3')],
   r'伏特計電阻有限，即使開關斷開，仍有小電流經伏特計流過電池，內阻上有小量電壓，所以讀數略小於 $\varepsilon$（(2) 正確），由線圖得的截距也略小（(1) 正確）。伏特計電阻愈大，經它的電流愈小，誤差愈小（(3) 正確）。',
   r'With finite resistance a small current flows through the voltmeter and the cell even with the switch open, so there is a small p.d. across $r$ and the reading is slightly less than $\varepsilon$ ((2) correct); the intercept is also slightly low ((1) correct). The larger the voltmeter resistance, the smaller this current and the error ((3) correct).')

mc(VI, 3, r'一名學生量度電池的電動勢和內阻時，把伏特計接在可變電阻器和安培計的兩端（如下圖），而不是接在電池兩端。安培計的電阻為 $R_{\mathrm{A}}$，伏特計是理想的，開關的電阻可略去不計。以下哪些陳述是正確的？\\(1) 伏特計的讀數仍等於電池的端電壓。\\(2) 由 $V$–$I$ 線圖的斜率求得的內阻等於 $r+R_{\mathrm{A}}$。\\(3) 線圖在 $V$ 軸的截距仍等於 $\varepsilon$。',
   r'In measuring the e.m.f. and internal resistance of a cell, a student connects the voltmeter across the variable resistor and the ammeter (see the figure) instead of across the cell. The ammeter has resistance $R_{\mathrm{A}}$, the voltmeter is ideal and the switch has negligible resistance. Which of the following statements are correct?\\(1) The voltmeter reading still equals the terminal voltage of the cell.\\(2) The internal resistance found from the gradient of the $V$–$I$ graph equals $r+R_{\mathrm{A}}$.\\(3) The intercept of the graph on the $V$-axis still equals $\varepsilon$.',
   st('13'), [st('12'), st('23'), st('2')],
   r'安培計在伏特計所量的部分之內，而開關和導線的電阻可略去，所以伏特計兩端就是電池兩端：讀數仍是端電壓（(1) 正確），斜率的大小是 $r$，不是 $r+R_{\mathrm{A}}$（(2) 錯誤）。$I=0$ 時讀數為 $\varepsilon$（(3) 正確）。只有安培計在伏特計所量的部分之外時，斜率才是 $r+R_{\mathrm{A}}$。',
   r'The ammeter is inside the section measured by the voltmeter and the switch and wires have negligible resistance, so the voltmeter is effectively across the cell: it still reads the terminal voltage ((1) correct) and the gradient magnitude is $r$, not $r+R_{\mathrm{A}}$ ((2) wrong). At $I=0$ the reading is $\varepsilon$ ((3) correct). The gradient would be $r+R_{\mathrm{A}}$ only if the ammeter were outside the section measured by the voltmeter.',
   **figs(c_exp, vm='rheoA'))

e, r = 9.0, 1.5
R1, R2 = 3.0, 7.5
V1, V2 = e * R1 / (R1 + r), e * R2 / (R2 + r)
I1, I2 = V1 / R1, V2 / R2
mc(VI, 3, r'一個電池組接上一個電阻箱，理想伏特計接在電池組兩端（電路中沒有安培計）。電阻箱調至 3.0 $\Omega$ 時，伏特計讀數為 %s V；調至 7.5 $\Omega$ 時，讀數為 %s V。電池組的內阻是多少？' % (sf(V1, 2), sf(V2, 2)),
   r'A battery is connected to a resistance box, with an ideal voltmeter across the battery (there is no ammeter). With the box set to 3.0 $\Omega$ the voltmeter reads %s V; with 7.5 $\Omega$ it reads %s V. What is the internal resistance of the battery?' % (sf(V1, 2), sf(V2, 2)),
   O(r), [O((V2 - V1) / (R2 - R1), 2), O((I1 - I2) / (V2 - V1), 2), O(3.0)],
   r'$I_1=\dfrac{%s}{3.0}=%s$ A，$I_2=\dfrac{%s}{7.5}=%s$ A。$r=\dfrac{V_2-V_1}{I_1-I_2}=\dfrac{%s}{%s}=%s\ \Omega$（$\varepsilon=V_1+I_1r=%s$ V）。0.33 $\Omega$：以 $\dfrac{\Delta V}{\Delta R}$ 計；0.67 $\Omega$：把 $\dfrac{\Delta I}{\Delta V}$ 當作內阻；3.0 $\Omega$：把電阻箱的電阻當作內阻。' % (sf(V1, 2), sf(I1, 2), sf(V2, 2), sf(I2, 2), sf(V2 - V1, 2), sf(I1 - I2, 2), sf(r, 2), sf(e, 2)),
   r'$I_1=\dfrac{%s}{3.0}=%s$ A, $I_2=\dfrac{%s}{7.5}=%s$ A. $r=\dfrac{V_2-V_1}{I_1-I_2}=\dfrac{%s}{%s}=%s\ \Omega$ ($\varepsilon=V_1+I_1r=%s$ V). 0.33 $\Omega$: used $\dfrac{\Delta V}{\Delta R}$; 0.67 $\Omega$: took $\dfrac{\Delta I}{\Delta V}$; 3.0 $\Omega$: took the box resistance as $r$.' % (sf(V1, 2), sf(I1, 2), sf(V2, 2), sf(I2, 2), sf(V2 - V1, 2), sf(I1 - I2, 2), sf(r, 2), sf(e, 2)))

eX, rX, eY, rY = 6.0, 3.0, 4.0, 1.0
Ic = (eX - eY) / (rX - rY)
Vc = eX - Ic * rX
mc(VI, 3, r'下圖顯示電池 X 和 Y 的 $V$–$I$ 線圖。以下哪些陳述是正確的？\\(1) 把 X 和 Y 分別接上一個 %s $\Omega$ 電阻器，兩者的電流相同。\\(2) Y 的短路電流較 X 的大。\\(3) 當電流大於 %s A 時，X 的端電壓較 Y 的高。' % (sf(Vc / Ic, 2), sf(Ic, 2)),
   r'The graph shows the $V$–$I$ graphs of cells X and Y. Which of the following statements are correct?\\(1) If X and Y are each connected to a %s $\Omega$ resistor, the currents are the same.\\(2) The short-circuit current of Y is larger than that of X.\\(3) For currents larger than %s A, the terminal voltage of X is higher than that of Y.' % (sf(Vc / Ic, 2), sf(Ic, 2)),
   st('12'), [st('1'), st('23'), st('123')],
   r'兩線在 $I=%s$ A、$V=%s$ V 相交，此時外電阻 $=\dfrac{V}{I}=%s\ \Omega$ 相同，所以 (1) 正確。短路電流：X 為 $\dfrac{6.0}{3.0}=2.0$ A，Y 為 $\dfrac{4.0}{1.0}=4.0$ A，(2) 正確。交點右邊 X 的線較低，端電壓較小，(3) 錯誤。' % (sf(Ic, 2), sf(Vc, 2), sf(Vc / Ic, 2)),
   r'The lines cross at $I=%s$ A, $V=%s$ V, where the external resistance $\dfrac{V}{I}=%s\ \Omega$ is the same, so (1) is correct. Short-circuit currents: X $\dfrac{6.0}{3.0}=2.0$ A, Y $\dfrac{4.0}{1.0}=4.0$ A, so (2) is correct. To the right of the crossing point the line of X is lower, so (3) is wrong.' % (sf(Ic, 2), sf(Vc, 2), sf(Vc / Ic, 2)),
   fig=gr(0, 4.0, 0.5, 0, 6.0, 1.0, XI, YV, [vline(eX, rX, 2.0), vline(eY, rY, 4.0)],
          labs=[(1.9, 0.5, 'X', 'right'), (3.0, 1.0, 'Y', 'above right')], d=0.6))

# =====================================================================
# MC：電動勢與內阻（17 題）
# =====================================================================
# --- 易 ---
e, r, R = 4.5, 1.5, 7.5
I = e / (R + r)
mc(EM, 1, r'一個電動勢為 4.5 V、內阻為 1.5 $\Omega$ 的電池組接上一個 7.5 $\Omega$ 的電阻器。電路中的電流是多少？',
   r'A battery of e.m.f. 4.5 V and internal resistance 1.5 $\Omega$ is connected to a 7.5 $\Omega$ resistor. What is the current in the circuit?',
   Aa(I), [Aa(e / R), Aa(e / r), Aa(e / (R - r))],
   r'$I=\dfrac{\varepsilon}{R+r}=\dfrac{4.5}{7.5+1.5}=%s$ A。0.60 A：忽略內阻；3.0 A：只用了內阻；0.75 A：把內阻減去而不是加上。' % sf(I, 2),
   r'$I=\dfrac{\varepsilon}{R+r}=\dfrac{4.5}{7.5+1.5}=%s$ A. 0.60 A: internal resistance ignored; 3.0 A: used $r$ only; 0.75 A: subtracted $r$ instead of adding it.' % sf(I, 2))

e, r, R = 6.0, 0.80, 4.0
I = e / (R + r)
mc(EM, 1, r'一個電動勢為 6.0 V、內阻為 0.80 $\Omega$ 的電池接上一個 4.0 $\Omega$ 的電阻器，如圖所示。開關閉合後，理想伏特計的讀數是多少？',
   r'A cell of e.m.f. 6.0 V and internal resistance 0.80 $\Omega$ is connected to a 4.0 $\Omega$ resistor as shown. What is the reading of the ideal voltmeter after the switch is closed?',
   Vv(I * R), [Vv(e), Vv(I * r), Vv(e - e / R * r)],
   r'$I=\dfrac{6.0}{4.0+0.80}=%s$ A，伏特計讀數 $=$ 端電壓 $=IR=%s\times4.0=%s$ V。6.0 V 是開關斷開時的讀數；1.0 V 是內阻上的電壓；4.8 V：先用 $\dfrac{\varepsilon}{R}$ 計電流（忽略內阻）再減去 $Ir$。' % (sf(I, 3), sf(I, 3), sf(I * R, 2)),
   r'$I=\dfrac{6.0}{4.0+0.80}=%s$ A, reading $=$ terminal voltage $=IR=%s\times4.0=%s$ V. 6.0 V is the reading with the switch open; 1.0 V is the p.d. across $r$; 4.8 V: current found as $\dfrac{\varepsilon}{R}$ (ignoring $r$) before subtracting $Ir$.' % (sf(I, 3), sf(I, 3), sf(I * R, 2)),
   **figs(c_cellR, R=r'4.0 $\Omega$', le=r'6.0 V', lr=r'0.80 $\Omega$'))

mc(EM, 1, r'一個電池的電動勢為 1.5 V。這表示甚麼？',
   r'A cell has an e.m.f. of 1.5 V. What does this mean?',
   ('每庫倫電荷通過電池時，電池給予它 1.5 J 的電能', 'The cell gives 1.5 J of electrical energy to each coulomb of charge passing through it'),
   [('電池每秒輸出 1.5 J 的電能', 'The cell delivers 1.5 J of electrical energy each second'),
    ('不論電流多大，電池的端電壓都是 1.5 V', 'The terminal voltage of the cell is always 1.5 V, whatever the current'),
    ('電池可輸出 1.5 A 的最大電流', 'The cell can deliver a maximum current of 1.5 A')],
   r'電動勢是電池給予每單位電荷的電能：1.5 V = 1.5 J C$^{-1}$。「每秒 1.5 J」是功率；端電壓會隨電流增加而下降；最大電流取決於內阻（$\dfrac{\varepsilon}{r}$）。',
   r'E.m.f. is the electrical energy given by the cell to each unit of charge: 1.5 V = 1.5 J C$^{-1}$. ‘1.5 J per second’ is a power; the terminal voltage falls as the current rises; the maximum current depends on $r$ ($\dfrac{\varepsilon}{r}$).')

e, I, r = 4.5, 1.5, 0.60
mc(EM, 1, r'一個電動勢為 4.5 V、內阻為 0.60 $\Omega$ 的電池組輸出 1.5 A 的電流。它的端電壓是多少？',
   r'A battery of e.m.f. 4.5 V and internal resistance 0.60 $\Omega$ delivers a current of 1.5 A. What is its terminal voltage?',
   Vv(e - I * r), [Vv(I * r), Vv(e + I * r), Vv(e - I)],
   r'$V=\varepsilon-Ir=4.5-1.5\times0.60=%s$ V。%s V 是內阻上的電壓（「損失的電壓」）；%s V：把 $Ir$ 加上；%s V：減去了 $I$ 而不是 $Ir$。' % (sf(e - I * r, 2), sf(I * r, 2), sf(e + I * r, 2), sf(e - I, 2)),
   r'$V=\varepsilon-Ir=4.5-1.5\times0.60=%s$ V. %s V is the p.d. across $r$ (the ‘lost volts’); %s V: $Ir$ added; %s V: subtracted $I$ instead of $Ir$.' % (sf(e - I * r, 2), sf(I * r, 2), sf(e + I * r, 2), sf(e - I, 2)))

n, e1, r1 = 3, 1.5, 0.40
mc(EM, 1, r'三個相同的電池串聯，每個的電動勢為 1.5 V，內阻為 0.40 $\Omega$。這個電池組的總電動勢和總內阻分別是多少？',
   r'Three identical cells, each of e.m.f. 1.5 V and internal resistance 0.40 $\Omega$, are connected in series. What are the total e.m.f. and the total internal resistance of the battery?',
   pr(Vv(n * e1), O(n * r1)), [pr(Vv(n * e1), O(r1)), pr(Vv(e1), O(n * r1)), pr(Vv(e1), O(r1 / n))],
   r'串聯時電動勢和內阻都相加：$\varepsilon=3\times1.5=%s$ V，$r=3\times0.40=%s\ \Omega$。其他選項：漏了把內阻相加，或把並聯的規則（電動勢不變、內阻除以 3）用於串聯。' % (sf(n * e1, 2), sf(n * r1, 2)),
   r'In series both add: $\varepsilon=3\times1.5=%s$ V, $r=3\times0.40=%s\ \Omega$. The other options forget to add the internal resistances or use the parallel rule (same e.m.f., $r$ divided by 3).' % (sf(n * e1, 2), sf(n * r1, 2)))

# --- 中 ---
e1, r1, R = 1.5, 0.60, 2.7
I = e1 / (R + r1 / 2)
mc(EM, 2, r'兩個相同的電池並聯，每個的電動勢為 1.5 V，內阻為 0.60 $\Omega$。這組合接上一個 2.7 $\Omega$ 電阻器。通過電阻器的電流是多少？',
   r'Two identical cells, each of e.m.f. 1.5 V and internal resistance 0.60 $\Omega$, are connected in parallel. The combination is connected to a 2.7 $\Omega$ resistor. What is the current through the resistor?',
   Aa(I), [Aa(e1 / (R + r1)), Aa(2 * e1 / (R + r1 / 2)), Aa(2 * e1 / (R + 2 * r1))],
   r'並聯：$\varepsilon=1.5$ V，$r=\dfrac{0.60}{2}=0.30\ \Omega$。$I=\dfrac{1.5}{2.7+0.30}=%s$ A。0.45 A：內阻沒有減半；1.0 A：誤把電動勢加倍；0.77 A：把兩個電池當作串聯。' % sf(I, 2),
   r'In parallel: $\varepsilon=1.5$ V, $r=\dfrac{0.60}{2}=0.30\ \Omega$. $I=\dfrac{1.5}{2.7+0.30}=%s$ A. 0.45 A: $r$ not halved; 1.0 A: e.m.f. wrongly doubled; 0.77 A: cells treated as in series.' % sf(I, 2))

V0, V1, R = 12.0, 10.0, 10.0
I = V1 / R
r = (V0 - V1) / I
mc(EM, 2, r'在下圖的電路中，伏特計是理想的。開關 S 斷開時，伏特計讀數為 12.0 V；S 閉合後，讀數降至 10.0 V。外電阻 $R=10\ \Omega$。電池組的內阻是多少？',
   r'In the circuit shown, the voltmeter is ideal. With switch S open, the voltmeter reads 12.0 V; after S is closed, the reading falls to 10.0 V. The external resistance $R=10\ \Omega$. What is the internal resistance of the battery?',
   O(r), [O(V0 / R), O((V0 - V1) / R), O(R * V1 / V0, 2)],
   r'$\varepsilon=12.0$ V。S 閉合後 $I=\dfrac{V}{R}=\dfrac{10.0}{10}=1.0$ A，$r=\dfrac{\varepsilon-V}{I}=\dfrac{2.0}{1.0}=%s\ \Omega$。1.2 $\Omega$：$\dfrac{12.0}{10}$ 是電流數值；0.20 $\Omega$：把 $\Delta V$ 除以 $R$；8.3 $\Omega$：$R\times\dfrac{V}{\varepsilon}$ 沒有物理意義。' % sf(r, 2),
   r'$\varepsilon=12.0$ V. After closing S, $I=\dfrac{V}{R}=\dfrac{10.0}{10}=1.0$ A and $r=\dfrac{\varepsilon-V}{I}=\dfrac{2.0}{1.0}=%s\ \Omega$. 1.2 $\Omega$: $\dfrac{12.0}{10}$ is a current value; 0.20 $\Omega$: divided $\Delta V$ by $R$; 8.3 $\Omega$: $R\times\dfrac{V}{\varepsilon}$ has no physical meaning.' % sf(r, 2),
   **figs(c_cellR))

mc(EM, 2, r'一個電動勢為 $\varepsilon$、內阻為 $r$ 的電池輸出電流 $I$。以下哪些陳述是正確的？\\(1) 端電壓小於 $\varepsilon$。\\(2) 每庫倫電荷通過內阻時轉化為內能的能量等於 $Ir$。\\(3) 輸出的電流愈大，電池的電動勢愈大。',
   r'A cell of e.m.f. $\varepsilon$ and internal resistance $r$ delivers a current $I$. Which of the following statements are correct?\\(1) The terminal voltage is less than $\varepsilon$.\\(2) The energy converted to internal energy per coulomb of charge passing through the internal resistance is $Ir$.\\(3) The larger the current delivered, the larger the e.m.f. of the cell.',
   st('12'), [st('1'), st('2'), st('123')],
   r'(1) 正確：$V=\varepsilon-Ir<\varepsilon$。(2) 正確：內阻兩端的電壓 $Ir$ 即每庫倫轉化為內能的能量。(3) 錯誤：電動勢是電池的性質，不隨電流增加；電流增大只會令端電壓下降。',
   r'(1) Correct: $V=\varepsilon-Ir<\varepsilon$. (2) Correct: the p.d. $Ir$ across $r$ is the energy converted to internal energy per coulomb. (3) Wrong: the e.m.f. is a property of the cell and does not increase with the current; a larger current only makes the terminal voltage fall.')

e, r, I, t = 6.0, 2.5, 0.40, 60
mc(EM, 2, r'一個電動勢為 6.0 V、內阻為 2.5 $\Omega$ 的電池組輸出 0.40 A 的穩定電流。在 1.0 分鐘內，電池組內阻產生的熱是多少？',
   r'A battery of e.m.f. 6.0 V and internal resistance 2.5 $\Omega$ delivers a steady current of 0.40 A. How much heat is produced in its internal resistance in 1.0 minute?',
   '%s J' % sf(I * I * r * t, 2), ['%s J' % sf(e * I * t, 3), '%s J' % sf((e - I * r) * I * t, 3), '%s J' % sf(I * r * t, 2)],
   r'$E=I^2rt=0.40^2\times2.5\times60=%s$ J。144 J 是電池組供給的總能量 $\varepsilon It$；120 J 是供給外電路的能量 $VIt$；60 J：用了 $Irt$（漏了一個 $I$）。' % sf(I * I * r * t, 2),
   r'$E=I^2rt=0.40^2\times2.5\times60=%s$ J. 144 J is the total energy supplied $\varepsilon It$; 120 J is the energy delivered to the external circuit $VIt$; 60 J: used $Irt$ (one factor of $I$ missing).' % sf(I * I * r * t, 2))

e, r, R = 12.0, 1.0, 5.0
f = R / (R + r)
mc(EM, 2, r'一個電動勢為 12 V、內阻為 1.0 $\Omega$ 的電池組接上一個 5.0 $\Omega$ 的電阻器。電池組供給的電能中，有多少百分比轉移到電阻器？',
   r'A battery of e.m.f. 12 V and internal resistance 1.0 $\Omega$ is connected to a 5.0 $\Omega$ resistor. What percentage of the electrical energy supplied by the battery is transferred to the resistor?',
   '%s%%' % sf(100 * f, 2), ['%s%%' % sf(100 * (1 - f), 2), '%s%%' % sf(100 * r / R, 2), '100%'],
   r'電流相同，功率與電阻成正比：$\dfrac{I^2R}{I^2(R+r)}=\dfrac{R}{R+r}=\dfrac{5.0}{6.0}=%s\%%$。17%% 是內阻所佔的部分；20%%：以 $\dfrac{r}{R}$ 計；100%%：忽略了內阻。' % sf(100 * f, 2),
   r'The current is the same, so power is proportional to resistance: $\dfrac{I^2R}{I^2(R+r)}=\dfrac{R}{R+r}=\dfrac{5.0}{6.0}=%s\%%$. 17%% is the share of the internal resistance; 20%%: used $\dfrac{r}{R}$; 100%%: internal resistance ignored.' % sf(100 * f, 2))

e1, r1, R = 2.0, 0.5, 2.5
I = e1 / (R + 3 * r1)
mc(EM, 2, r'三個相同的電池串聯，每個的電動勢為 2.0 V，內阻為 0.50 $\Omega$，但其中一個電池接反了。這電池組接上一個 2.5 $\Omega$ 電阻器。電流是多少？',
   r'Three identical cells, each of e.m.f. 2.0 V and internal resistance 0.50 $\Omega$, are connected in series, but one of them is connected the wrong way round. The battery is connected to a 2.5 $\Omega$ resistor. What is the current?',
   Aa(I), [Aa(3 * e1 / (R + 3 * r1)), Aa(e1 / R), Aa(2 * e1 / (R + 2 * r1))],
   r'接反的電池抵消一個電池的電動勢：$\varepsilon=2.0+2.0-2.0=2.0$ V；內阻仍然相加：$r=3\times0.50=1.5\ \Omega$。$I=\dfrac{2.0}{2.5+1.5}=%s$ A。1.5 A：忽略了接反；0.80 A：忽略了內阻；1.1 A：把接反的電池當作移除（電動勢 4.0 V、內阻 1.0 $\Omega$）。' % sf(I, 2),
   r'The reversed cell cancels one e.m.f.: $\varepsilon=2.0+2.0-2.0=2.0$ V; the internal resistances still add: $r=3\times0.50=1.5\ \Omega$. $I=\dfrac{2.0}{2.5+1.5}=%s$ A. 1.5 A: reversal ignored; 0.80 A: internal resistance ignored; 1.1 A: treated the reversed cell as removed (4.0 V, 1.0 $\Omega$).' % sf(I, 2))

e, VL, IL = 3.0, 2.5, 0.30
r = (e - VL) / IL
mc(EM, 2, r'一個標示「2.5 V, 0.30 A」的燈泡直接接到一個電動勢為 3.0 V 的電池組，燈泡剛好正常發光。電池組的內阻是多少？',
   r'A lamp marked ‘2.5 V, 0.30 A’ is connected directly to a battery of e.m.f. 3.0 V and lights up exactly normally. What is the internal resistance of the battery?',
   O(r), [O(e / IL), O(VL / IL), O((e - VL) * IL, 2)],
   r'正常發光 ⇒ 端電壓 2.5 V、電流 0.30 A。$r=\dfrac{3.0-2.5}{0.30}=%s\ \Omega$。10 $\Omega$：$\dfrac{\varepsilon}{I}$ 是總電阻；8.3 $\Omega$ 是燈泡的電阻；0.15 $\Omega$：把電壓與電流相乘。' % sf(r, 2),
   r'Normal brightness ⇒ terminal voltage 2.5 V and current 0.30 A. $r=\dfrac{3.0-2.5}{0.30}=%s\ \Omega$. 10 $\Omega$: $\dfrac{\varepsilon}{I}$ is the total resistance; 8.3 $\Omega$ is the lamp’s resistance; 0.15 $\Omega$: multiplied p.d. by current.' % sf(r, 2))

mc(EM, 2, r'一個有內阻的電池接上一個電阻器 X。再把另一個電阻器 Y 與 X 並聯。以下哪些陳述是正確的？\\(1) 電池輸出的電流增加。\\(2) 電池的端電壓減少。\\(3) 通過 X 的電流不變。',
   r'A cell with internal resistance is connected to a resistor X. Another resistor Y is then connected in parallel with X. Which of the following statements are correct?\\(1) The current delivered by the cell increases.\\(2) The terminal voltage of the cell decreases.\\(3) The current through X is unchanged.',
   st('12'), [st('1'), st('13'), st('123')],
   r'外電阻減少 ⇒ 總電流 $I=\dfrac{\varepsilon}{R+r}$ 增加（(1) 正確）；$Ir$ 增加 ⇒ 端電壓下降（(2) 正確）；X 兩端的電壓就是端電壓，電壓下降，通過 X 的電流減少（(3) 錯誤）。若內阻可略去，(3) 才正確。',
   r'The external resistance falls ⇒ $I=\dfrac{\varepsilon}{R+r}$ increases ((1) correct); $Ir$ increases ⇒ the terminal voltage falls ((2) correct); the p.d. across X is the terminal voltage, which falls, so the current through X decreases ((3) wrong). (3) would be true only if $r$ were negligible.')

mc(EM, 2, r'一個電動勢為 $\varepsilon$、內阻為 $r$ 的電池接上一個電阻 $R$ 可調的外電阻。當 $R$ 變得非常大，以及 $R$ 趨近零時，端電壓分別趨近甚麼數值？',
   r'A cell of e.m.f. $\varepsilon$ and internal resistance $r$ is connected to an external resistance $R$ that can be varied. What does the terminal voltage approach when $R$ becomes very large and when $R$ approaches zero respectively?',
   (r'$R$ 很大時趨近 $\varepsilon$；$R\to0$ 時趨近 0', r'$\varepsilon$ when $R$ is very large; 0 when $R\to0$'),
   [(r'$R$ 很大時趨近 0；$R\to0$ 時趨近 $\varepsilon$', r'0 when $R$ is very large; $\varepsilon$ when $R\to0$'),
    (r'兩者都趨近 $\varepsilon$', r'$\varepsilon$ in both cases'),
    (r'$R$ 很大時趨近 $\varepsilon$；$R\to0$ 時趨近 $\dfrac{\varepsilon}{2}$', r'$\varepsilon$ when $R$ is very large; $\dfrac{\varepsilon}{2}$ when $R\to0$')],
   r'$V=\dfrac{R}{R+r}\varepsilon$。$R\gg r$ 時 $V\to\varepsilon$（電流很小，$Ir\to0$）；$R\to0$ 時 $V\to0$（短路，全部電動勢都落在內阻上）。$V=\dfrac{\varepsilon}{2}$ 只在 $R=r$ 時出現。',
   r'$V=\dfrac{R}{R+r}\varepsilon$. When $R\gg r$, $V\to\varepsilon$ (tiny current, $Ir\to0$); when $R\to0$, $V\to0$ (short circuit, the whole e.m.f. is across $r$). $V=\dfrac{\varepsilon}{2}$ happens only when $R=r$.')

# --- 難 ---
e, r, RL = 6.0, 1.0, 4.0
Vb = e * (RL / 2) / (RL / 2 + r)
Va = e * RL / (RL + r)
mc(EM, 3, r'兩盞相同的燈泡 X 和 Y 並聯，接到一個電動勢為 6.0 V、內阻為 1.0 $\Omega$ 的電池，理想伏特計接在電池兩端，如圖所示。每盞燈泡的電阻為 4.0 $\Omega$（假設不變）。若 Y 的燈絲燒斷，伏特計在燒斷前和燒斷後的讀數分別是多少？',
   r'Two identical lamps X and Y are connected in parallel to a cell of e.m.f. 6.0 V and internal resistance 1.0 $\Omega$, with an ideal voltmeter across the cell as shown. Each lamp has a resistance of 4.0 $\Omega$ (assumed constant). If the filament of Y breaks, what are the voltmeter readings before and after it breaks?',
   (r'%s V；%s V' % (sf(Vb, 2), sf(Va, 2)), r'%s V; %s V' % (sf(Vb, 2), sf(Va, 2))),
   [(r'6.0 V；6.0 V', r'6.0 V; 6.0 V'), (r'%s V；%s V' % (sf(Vb, 2), sf(Vb, 2)), r'%s V; %s V' % (sf(Vb, 2), sf(Vb, 2))),
    (r'%s V；%s V' % (sf(Va, 2), sf(Vb, 2)), r'%s V; %s V' % (sf(Va, 2), sf(Vb, 2)))],
   r'燒斷前：外電阻 $=2.0\ \Omega$，$V=\dfrac{2.0}{2.0+1.0}\times6.0=%s$ V。燒斷後：外電阻 $=4.0\ \Omega$，$V=\dfrac{4.0}{4.0+1.0}\times6.0=%s$ V。外電阻增加，電流減少，$Ir$ 減少，端電壓上升，X 變亮。6.0 V；6.0 V：忽略內阻；讀數不變：忽略了電流改變；最後一個選項把前後次序倒轉。' % (sf(Vb, 2), sf(Va, 2)),
   r'Before: external resistance $=2.0\ \Omega$, $V=\dfrac{2.0}{2.0+1.0}\times6.0=%s$ V. After: external resistance $=4.0\ \Omega$, $V=\dfrac{4.0}{4.0+1.0}\times6.0=%s$ V. The external resistance rises, the current falls, $Ir$ falls and the terminal voltage rises, so X becomes brighter. 6.0 V; 6.0 V: $r$ ignored; unchanged reading: change of current ignored; the last option has the order reversed.' % (sf(Vb, 2), sf(Va, 2)),
   **figs(c_par2, le=r'6.0 V', lr=r'1.0 $\Omega$'))

e, r, Is = 12.0, 0.020, 150
V = e - Is * r
mc(EM, 3, r'一個汽車電池的電動勢為 12.0 V，內阻為 0.020 $\Omega$。車頭燈亮着時，電池輸出的電流很小，可略去內阻的影響。啟動摩打開動時，電池額外輸出 150 A 的電流，端電壓下降。假設車頭燈的電阻不變，車頭燈的功率變為原來的多少？（車頭燈的電流與 150 A 相比可略去。）',
   r'A car battery has an e.m.f. of 12.0 V and an internal resistance of 0.020 $\Omega$. With only the headlights on, the current is small and the effect of the internal resistance can be ignored. When the starter motor operates, the battery delivers an extra 150 A and the terminal voltage drops. Assuming the resistance of the headlights is constant, what fraction of the original power do the headlights now have? (The headlight current is negligible compared with 150 A.)',
   '%s%%' % sf(100 * (V / e) ** 2, 2), ['%s%%' % sf(100 * V / e, 2), '%s%%' % sf(100 * (Is * r / e) ** 2, 2), '%s%%' % sf(100 * Is * r / e, 2)],
   r'端電壓 $V=12.0-150\times0.020=%s$ V。$P=\dfrac{V^2}{R}$，$R$ 不變 ⇒ $\dfrac{P_2}{P_1}=\left(\dfrac{%s}{12.0}\right)^2=%s\%%$。75%%：以為功率與電壓成正比；6.3%% 和 25%%：用了內阻上的電壓 3.0 V 而不是端電壓。' % (sf(V, 2), sf(V, 2), sf(100 * (V / e) ** 2, 2)),
   r'Terminal voltage $V=12.0-150\times0.020=%s$ V. $P=\dfrac{V^2}{R}$ with $R$ constant ⇒ $\dfrac{P_2}{P_1}=\left(\dfrac{%s}{12.0}\right)^2=%s\%%$. 75%%: assumed power proportional to voltage; 6.3%% and 25%%: used the p.d. across $r$ (3.0 V) instead of the terminal voltage.' % (sf(V, 2), sf(V, 2), sf(100 * (V / e) ** 2, 2)))

R1, I1, R2, I2 = 2.0, 2.0, 5.0, 1.0
r = (I2 * R2 - I1 * R1) / (I1 - I2)
e = I1 * (R1 + r)
mc(EM, 3, r'一個電池組接上一個 2.0 $\Omega$ 電阻器時，電流為 2.0 A；改接一個 5.0 $\Omega$ 電阻器時，電流為 1.0 A。電池組的電動勢和內阻分別是多少？',
   r'A battery delivers a current of 2.0 A to a 2.0 $\Omega$ resistor and 1.0 A to a 5.0 $\Omega$ resistor. What are the e.m.f. and internal resistance of the battery?',
   pr(Vv(e), O(r)), [pr(Vv(I1 * R1), O(0)), pr(Vv(I2 * R2), O(r)), pr(Vv(e), O(R2 - R1))],
   r'$\varepsilon=2.0(2.0+r)=1.0(5.0+r)$ ⇒ $4.0+2.0r=5.0+r$ ⇒ $r=%s\ \Omega$，$\varepsilon=%s$ V。4.0 V、0 $\Omega$：忽略內阻，以 $\varepsilon=IR$ 計；5.0 V：用了第二個情況的端電壓作電動勢；3.0 $\Omega$：把兩個外電阻的差當作內阻。' % (sf(r, 2), sf(e, 2)),
   r'$\varepsilon=2.0(2.0+r)=1.0(5.0+r)$ ⇒ $4.0+2.0r=5.0+r$ ⇒ $r=%s\ \Omega$, $\varepsilon=%s$ V. 4.0 V, 0 $\Omega$: ignored $r$ and used $\varepsilon=IR$; 5.0 V: the terminal voltage of the second case used as the e.m.f.; 3.0 $\Omega$: the difference of the external resistances taken as $r$.' % (sf(r, 2), sf(e, 2)))

# =====================================================================
# SQ：V–I 圖（20 題）
# =====================================================================
# SQ-v1 易：實驗電路
sq(VI, 1, EXPZ + r'電池的內阻不可略去，電錶都是理想的。',
   EXPE + r' The internal resistance of the cell is not negligible and the meters are ideal.',
   [P(1, 1, r'伏特計量度的是甚麼？', r'What does the voltmeter measure?',
      r'電池的端電壓（外電路兩端的電壓） \quad 1', r'The terminal voltage of the cell (p.d. across the external circuit) \quad 1', '1'),
    P(3, 3, r'把可變電阻器 R 的電阻調小。安培計和伏特計的讀數會怎樣改變？解釋伏特計讀數的改變。',
      r'The resistance of the variable resistor R is reduced. How do the ammeter and voltmeter readings change? Explain the change in the voltmeter reading.',
      r'安培計讀數增加 \quad 1\\伏特計讀數減少 \quad 1\\電流增加，內阻上的電壓 $Ir$ 增加，所以 $V=\varepsilon-Ir$ 減少 \quad 1',
      r'Ammeter reading increases \quad 1\\Voltmeter reading decreases \quad 1\\The current increases, so the p.d. $Ir$ across the internal resistance increases and $V=\varepsilon-Ir$ decreases \quad 1', '1+1+1'),
    P(2, 2, r'學生把多組讀數畫成 $V$ 對 $I$ 的線圖。說明他怎樣由線圖求得 $\varepsilon$ 和 $r$。',
      r'The student plots a graph of $V$ against $I$ using several sets of readings. State how he obtains $\varepsilon$ and $r$ from the graph.',
      r'$\varepsilon$ = 線在 $V$ 軸的截距 \quad 1\\$r$ = 線的斜率的負值（斜率的大小） \quad 1',
      r'$\varepsilon$ = intercept on the $V$-axis \quad 1\\$r$ = $-$(gradient), i.e. magnitude of the gradient \quad 1', '1+1')],
   **figs(c_exp))

# SQ-v2 易：讀線圖
e, r, R = 4.0, 2.5, 5.5
I = e / (R + r)
sq(VI, 1, r'下圖是一個電池組的 $V$–$I$ 線圖，其中 $V$ 是端電壓，$I$ 是輸出電流。',
   r'The graph is the $V$–$I$ graph of a battery, where $V$ is the terminal voltage and $I$ is the current delivered.',
   [P(1, 1, r'寫出電池組的電動勢。', r'Write down the e.m.f. of the battery.',
      r'$\varepsilon=4.0$ V \quad 1', r'$\varepsilon=4.0$ V \quad 1', '1'),
    P(2, 2, r'求電池組的內阻。', r'Find the internal resistance of the battery.',
      r'$r=-$斜率 $=\dfrac{4.0-0}{1.6-0}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2),
      r'$r=-$gradient $=\dfrac{4.0-0}{1.6-0}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2), '1M+1A'),
    P(2, 2, r'把電池組接上一個 5.5 $\Omega$ 電阻器。求電流。', r'The battery is connected to a 5.5 $\Omega$ resistor. Find the current.',
      r'$I=\dfrac{\varepsilon}{R+r}=\dfrac{4.0}{5.5+2.5}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I, 2),
      r'$I=\dfrac{\varepsilon}{R+r}=\dfrac{4.0}{5.5+2.5}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I, 2), '1M+1A')],
   fig=gr(0, 1.6, 0.2, 0, 4.0, 0.5, XI, YV, [vline(e, r, 1.6)], d=0.65))

# SQ-v3 中：反常讀數
e, r = 1.50, 0.75
Is = [0.20, 0.40, 0.60, 0.80, 1.00, 1.20]
Vs = [e - r * i for i in Is]
Vs[3] = 1.05
Rr = (e - r * 0.60) / 0.60
sq(VI, 2, r'一名學生量度一個電池的端電壓 $V$ 和電流 $I$，把六組讀數畫在下圖中，並畫出最佳擬合直線。',
   r'A student measures the terminal voltage $V$ and current $I$ of a cell. The six sets of readings are plotted below and a line of best fit is drawn.',
   [P(2, 2, r'哪一點是反常讀數？應怎樣處理這個讀數？', r'Which point is anomalous? What should be done with this reading?',
      r'$I=0.80$ A 的一點（$V=1.05$ V） \quad 1\\畫線時不理會該點／重新量度該組讀數 \quad 1',
      r'The point at $I=0.80$ A ($V=1.05$ V) \quad 1\\Ignore it when drawing the line / repeat that reading \quad 1', '1+1'),
    P(1, 1, r'寫出電池的電動勢。', r'Write down the e.m.f. of the cell.',
      r'$\varepsilon=1.50$ V（$V$ 軸截距） \quad 1', r'$\varepsilon=1.50$ V ($V$-intercept) \quad 1', '1'),
    P(2, 2, r'求電池的內阻。', r'Find the internal resistance of the cell.',
      r'$r=\dfrac{1.50-0.60}{1.20-0}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2),
      r'$r=\dfrac{1.50-0.60}{1.20-0}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2), '1M+1A'),
    P(2, 2, r'求電流為 0.60 A 時可變電阻器的電阻。（電錶都是理想的。）',
      r'Find the resistance of the variable resistor when the current is 0.60 A. (The meters are ideal.)',
      r'$V=1.50-0.60\times0.75=%s$ V \quad 1M\\$R=\dfrac{V}{I}=\dfrac{%s}{0.60}=%s\ \Omega$ \quad 1A' % (sf(e - 0.6 * r, 3), sf(e - 0.6 * r, 3), sf(Rr, 2)),
      r'$V=1.50-0.60\times0.75=%s$ V \quad 1M\\$R=\dfrac{V}{I}=\dfrac{%s}{0.60}=%s\ \Omega$ \quad 1A' % (sf(e - 0.6 * r, 3), sf(e - 0.6 * r, 3), sf(Rr, 2)), '1M+1A')],
   fig=gr(0, 1.4, 0.2, 0, 1.6, 0.2, XI, YV, [vline(e, r, 1.4)], pts=list(zip(Is, Vs)), d=0.7))

# SQ-v4 中：自己畫圖
Iv = [0.10, 0.20, 0.30, 0.40, 0.50]
Vv4 = [2.79, 2.55, 2.35, 2.11, 1.90]
mI = sum(Iv) / 5
mV = sum(Vv4) / 5
k4 = sum((x - mI) * (y - mV) for x, y in zip(Iv, Vv4)) / sum((x - mI) ** 2 for x in Iv)
c4 = mV - k4 * mI
blank = gr(0, 0.6, 0.1, 1.8, 3.2, 0.2, XI, YV, d=0.9)
sq(VI, 2, r'一名學生量度一個電池組的端電壓 $V$ 和電流 $I$，結果如下表。',
   r'A student measures the terminal voltage $V$ and current $I$ of a battery. The results are shown in the table.',
   [P(3, 0, r'在下面的方格紙上畫出 $V$ 對 $I$ 的線圖，並畫出最佳擬合直線。（注意 $V$ 軸由 1.8 V 開始。）',
      r'On the graph paper below, plot $V$ against $I$ and draw the line of best fit. (Note that the $V$-axis starts at 1.8 V.)',
      r'五點畫對 \quad 2（錯一點扣 1 分）\\直線並延長至 $V$ 軸 \quad 1',
      r'All five points plotted correctly \quad 2 (deduct 1 for each wrong point)\\Straight line extended to the $V$-axis \quad 1', '2+1', fig=blank),
    P(1, 1, r'由線圖求電池組的電動勢。', r'Use the graph to find the e.m.f. of the battery.',
      r'$\varepsilon\approx%s$ V（接受 2.97 V 至 3.03 V） \quad 1' % sf(c4, 2),
      r'$\varepsilon\approx%s$ V (accept 2.97 V to 3.03 V) \quad 1' % sf(c4, 2), '1'),
    P(2, 2, r'由線圖求電池組的內阻。', r'Use the graph to find the internal resistance of the battery.',
      r'用線上兩點（相距較遠）計算斜率 \quad 1M\\$r\approx%s\ \Omega$（接受 2.1 $\Omega$ 至 2.3 $\Omega$） \quad 1A' % sf(-k4, 2),
      r'Gradient from two widely separated points on the line \quad 1M\\$r\approx%s\ \Omega$ (accept 2.1 $\Omega$ to 2.3 $\Omega$) \quad 1A' % sf(-k4, 2), '1M+1A')],
   **tbl([(('$I$ / A', '$I$ / A'), ['%.2f' % x for x in Iv]), (('$V$ / V', '$V$ / V'), ['%.2f' % x for x in Vv4])], cw=1.1, hw=1.4))

# SQ-v6 中：兩個電池比較
eX, rX, eY, rY, R = 2.0, 1.0, 1.5, 0.25, 1.0
IX, IY = eX / (R + rX), eY / (R + rY)
sq(VI, 2, r'下圖顯示電池 X 和電池 Y 的 $V$–$I$ 線圖。',
   r'The graph shows the $V$–$I$ graphs of cell X and cell Y.',
   [P(2, 2, r'哪一個電池的電動勢較大？哪一個電池的內阻較大？從線圖說明。',
      r'Which cell has the larger e.m.f.? Which cell has the larger internal resistance? Explain using the graph.',
      r'X 的電動勢較大：X 在 $V$ 軸的截距（2.0 V）較大 \quad 1\\X 的內阻較大：X 的線較陡 \quad 1',
      r'X has the larger e.m.f.: its $V$-intercept (2.0 V) is larger \quad 1\\X has the larger internal resistance: its line is steeper \quad 1', '1+1'),
    P(3, 3, r'把 X 和 Y 分別接上一個 1.0 $\Omega$ 電阻器。求每次通過電阻器的電流。',
      r'X and Y are in turn connected to a 1.0 $\Omega$ resistor. Find the current through the resistor in each case.',
      r'$r_X=\dfrac{2.0}{2.0}=1.0\ \Omega$，$r_Y=\dfrac{1.5-0.75}{3.0}=0.25\ \Omega$ \quad 1M\\$I_X=\dfrac{2.0}{1.0+1.0}=%s$ A \quad 1A\\$I_Y=\dfrac{1.5}{1.0+0.25}=%s$ A \quad 1A' % (sf(IX, 2), sf(IY, 2)),
      r'$r_X=\dfrac{2.0}{2.0}=1.0\ \Omega$, $r_Y=\dfrac{1.5-0.75}{3.0}=0.25\ \Omega$ \quad 1M\\$I_X=\dfrac{2.0}{1.0+1.0}=%s$ A \quad 1A\\$I_Y=\dfrac{1.5}{1.0+0.25}=%s$ A \quad 1A' % (sf(IX, 2), sf(IY, 2)), '1M+1A+1A'),
    P(2, 2, r'哪一個電池供給 1.0 $\Omega$ 電阻器的功率較大？以計算支持你的答案。',
      r'Which cell delivers more power to the 1.0 $\Omega$ resistor? Support your answer with a calculation.',
      r'$P_X=I_X^2R=%s$ W，$P_Y=I_Y^2R=%s$ W \quad 1M\\Y 供給的功率較大（雖然它的電動勢較小） \quad 1A' % (sf(IX ** 2 * R, 2), sf(IY ** 2 * R, 3)),
      r'$P_X=I_X^2R=%s$ W, $P_Y=I_Y^2R=%s$ W \quad 1M\\Y delivers more power (even though its e.m.f. is smaller) \quad 1A' % (sf(IX ** 2 * R, 2), sf(IY ** 2 * R, 3)), '1M+1A')],
   fig=gr(0, 3.0, 0.5, 0, 2.0, 0.25, XI, YV, [vline(eX, rX, 2.0), vline(eY, rY, 3.0)],
          labs=[(0.9, 1.1, 'X', 'below left'), (2.5, 0.9, 'Y', 'above right')], d=0.6, yevery=2))

# SQ-v8 中：實驗步驟
sq(VI, 2, r'一名學生要用以下儀器量度一個乾電池的電動勢 $\varepsilon$ 和內阻 $r$：乾電池、伏特計、安培計、可變電阻器、開關及連接導線。',
   r'A student wants to measure the e.m.f. $\varepsilon$ and internal resistance $r$ of a dry cell using: the dry cell, a voltmeter, an ammeter, a variable resistor, a switch and connecting wires.',
   [P(4, 5, r'描述實驗步驟，包括要量度甚麼及怎樣處理數據。', r'Describe the procedure, including what should be measured and how the data are processed.',
      r'把電池、安培計、可變電阻器和開關串聯；伏特計接在電池兩端 \quad 1\\閉合開關，記錄安培計讀數 $I$ 和伏特計讀數 $V$ \quad 1\\調節可變電阻器，重複量度，取得最少五組讀數 \quad 1\\畫 $V$ 對 $I$ 的線圖：$V$ 軸截距 $=\varepsilon$，斜率 $=-r$ \quad 1',
      r'Connect the cell, ammeter, variable resistor and switch in series, with the voltmeter across the cell \quad 1\\Close the switch and record the ammeter reading $I$ and the voltmeter reading $V$ \quad 1\\Adjust the variable resistor and repeat to get at least five sets of readings \quad 1\\Plot $V$ against $I$: $V$-intercept $=\varepsilon$, gradient $=-r$ \quad 1', '1+1+1+1'),
    P(2, 2, r'寫出一項預防措施，並解釋其原因。', r'State one precaution and explain its reason.',
      r'每次讀數後立即斷開開關／不要讓電流太大 \quad 1\\避免電池變熱及耗電，令 $\varepsilon$ 和 $r$ 在實驗期間改變 \quad 1',
      r'Open the switch immediately after each reading / do not let the current be too large \quad 1\\To prevent the cell heating up and running down, which would change $\varepsilon$ and $r$ during the experiment \quad 1', '1+1')])

# SQ-v9 中：兩組讀數及預測
I1, V1, I2, V2 = 0.30, 2.55, 0.90, 1.65
r = (V1 - V2) / (I2 - I1)
e = V1 + I1 * r
Rn = 4.5
In = e / (Rn + r)
sq(VI, 2, r'一個電池組接上可變電阻器、理想安培計和理想伏特計（伏特計接在電池組兩端）。可變電阻器在兩個不同設定下的讀數如下表。',
   r'A battery is connected to a variable resistor, an ideal ammeter and an ideal voltmeter (across the battery). The readings at two settings of the variable resistor are shown in the table.',
   [P(3, 3, r'求電池組的內阻和電動勢。', r'Find the internal resistance and the e.m.f. of the battery.',
      r'$r=\dfrac{2.55-1.65}{0.90-0.30}$ \quad 1M\\$=%s\ \Omega$ \quad 1A\\$\varepsilon=2.55+0.30\times%s=%s$ V \quad 1A' % (sf(r, 2), sf(r, 2), sf(e, 2)),
      r'$r=\dfrac{2.55-1.65}{0.90-0.30}$ \quad 1M\\$=%s\ \Omega$ \quad 1A\\$\varepsilon=2.55+0.30\times%s=%s$ V \quad 1A' % (sf(r, 2), sf(r, 2), sf(e, 2)), '1M+1A+1A'),
    P(2, 2, r'把可變電阻器調至 4.5 $\Omega$。預測伏特計的讀數。', r'The variable resistor is set to 4.5 $\Omega$. Predict the voltmeter reading.',
      r'$I=\dfrac{%s}{4.5+%s}=%s$ A \quad 1M\\$V=IR=%s$ V \quad 1A' % (sf(e, 2), sf(r, 2), sf(In, 2), sf(In * Rn, 3)),
      r'$I=\dfrac{%s}{4.5+%s}=%s$ A \quad 1M\\$V=IR=%s$ V \quad 1A' % (sf(e, 2), sf(r, 2), sf(In, 2), sf(In * Rn, 3)), '1M+1A')],
   **tbl([(('設定', 'Setting'), ['1', '2']), (('$I$ / A', '$I$ / A'), ['0.30', '0.90']), (('$V$ / V', '$V$ / V'), ['2.55', '1.65'])]))

# SQ-v12 中：串聯電池組
E3, R3, n = 4.5, 1.2, 3
sq(VI, 2, r'一個電池組由三個相同的電池串聯而成。下圖是電池組的 $V$–$I$ 線圖。',
   r'A battery consists of three identical cells in series. The graph is the $V$–$I$ graph of the battery.',
   [P(3, 3, r'求電池組的電動勢和內阻。', r'Find the e.m.f. and internal resistance of the battery.',
      r'$\varepsilon=4.5$ V \quad 1A\\$r=\dfrac{4.5-1.5}{2.5}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(R3, 2),
      r'$\varepsilon=4.5$ V \quad 1A\\$r=\dfrac{4.5-1.5}{2.5}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(R3, 2), '1A+1M+1A'),
    P(2, 2, r'求每個電池的電動勢和內阻。', r'Find the e.m.f. and internal resistance of each cell.',
      r'$\varepsilon_1=\dfrac{4.5}{3}=%s$ V \quad 1\\$r_1=\dfrac{%s}{3}=%s\ \Omega$ \quad 1' % (sf(E3 / n, 2), sf(R3, 2), sf(R3 / n, 2)),
      r'$\varepsilon_1=\dfrac{4.5}{3}=%s$ V \quad 1\\$r_1=\dfrac{%s}{3}=%s\ \Omega$ \quad 1' % (sf(E3 / n, 2), sf(R3, 2), sf(R3 / n, 2)), '1+1'),
    P(2, 2, r'若把這三個電池改為並聯，它們的 $V$–$I$ 線圖在 $V$ 軸的截距和斜率的大小是多少？',
      r'If the three cells are connected in parallel instead, what are the intercept on the $V$-axis and the magnitude of the gradient of their $V$–$I$ graph?',
      r'截距 $=%s$ V \quad 1\\斜率的大小 $=\dfrac{%s}{3}=%s$ V A$^{-1}$ \quad 1' % (sf(E3 / n, 2), sf(R3 / n, 2), sf(R3 / n / n, 2)),
      r'Intercept $=%s$ V \quad 1\\Gradient magnitude $=\dfrac{%s}{3}=%s$ V A$^{-1}$ \quad 1' % (sf(E3 / n, 2), sf(R3 / n, 2), sf(R3 / n / n, 2)), '1+1')],
   fig=gr(0, 3.0, 0.5, 0, 5.0, 0.5, XI, YV, [vline(E3, R3, 2.5)], d=0.5, yevery=2))

# SQ-v13 中：輸出功率
e, r = 9.0, 3.0
sq(VI, 2, r'下圖是一個電池組的 $V$–$I$ 線圖。電池組接上一個可變電阻器（電錶都是理想的）。',
   r'The graph is the $V$–$I$ graph of a battery. The battery is connected to a variable resistor (the meters are ideal).',
   [P(2, 2, r'當電流為 1.0 A，求端電壓及可變電阻器的電阻。', r'When the current is 1.0 A, find the terminal voltage and the resistance of the variable resistor.',
      r'$V=6.0$ V（由圖讀出） \quad 1\\$R=\dfrac{6.0}{1.0}=6.0\ \Omega$ \quad 1',
      r'$V=6.0$ V (from the graph) \quad 1\\$R=\dfrac{6.0}{1.0}=6.0\ \Omega$ \quad 1', '1+1'),
    P(2, 2, r'求電流為 1.0 A 和 2.0 A 時，電池組輸出至可變電阻器的功率。', r'Find the power delivered to the variable resistor when the current is 1.0 A and when it is 2.0 A.',
      r'$P_1=6.0\times1.0=%s$ W \quad 1\\$P_2=3.0\times2.0=%s$ W \quad 1' % (sf(6.0, 2), sf(6.0, 2)),
      r'$P_1=6.0\times1.0=%s$ W \quad 1\\$P_2=3.0\times2.0=%s$ W \quad 1' % (sf(6.0, 2), sf(6.0, 2)), '1+1'),
    P(2, 3, r'電流加倍，但輸出功率不變。利用能量守恆解釋。', r'The current is doubled but the output power is unchanged. Explain using conservation of energy.',
      r'電池組的總功率 $\varepsilon I$ 由 9.0 W 增至 18 W \quad 1\\內阻消耗的功率 $I^2r$ 由 3.0 W 增至 12 W，增加的部分全部在內阻中轉化為內能 \quad 1',
      r'The total power $\varepsilon I$ of the battery rises from 9.0 W to 18 W \quad 1\\The power wasted in $r$, $I^2r$, rises from 3.0 W to 12 W, so all the extra power becomes internal energy in the battery \quad 1', '1+1')],
   fig=gr(0, 3.0, 0.5, 0, 9.0, 1.0, XI, YV, [vline(e, r, 3.0)], d=0.55))

# SQ-v16 中：新舊電池
eN, rN, eO, rO, RL = 1.6, 0.20, 1.5, 1.0, 2.0
VN, VO = eN * RL / (RL + rN), eO * RL / (RL + rO)
sq(VI, 2, r'下圖顯示一個新電池和一個舊電池的 $V$–$I$ 線圖。',
   r'The graph shows the $V$–$I$ graphs of a new cell and an old cell.',
   [P(2, 2, r'求兩個電池的內阻。', r'Find the internal resistances of the two cells.',
      r'新電池：$r=\dfrac{1.6-1.3}{1.5}=%s\ \Omega$ \quad 1\\舊電池：$r=\dfrac{1.5}{1.5}=%s\ \Omega$ \quad 1' % (sf(rN, 2), sf(rO, 2)),
      r'New cell: $r=\dfrac{1.6-1.3}{1.5}=%s\ \Omega$ \quad 1\\Old cell: $r=\dfrac{1.5}{1.5}=%s\ \Omega$ \quad 1' % (sf(rN, 2), sf(rO, 2)), '1+1'),
    P(3, 3, r'把兩個電池分別接上一個電阻為 2.0 $\Omega$ 的燈泡。求每次燈泡兩端的電壓，並指出燈泡用哪一個電池時較亮。',
      r'Each cell in turn is connected to a lamp of resistance 2.0 $\Omega$. Find the p.d. across the lamp in each case and state with which cell the lamp is brighter.',
      r'新電池：$V=\dfrac{2.0}{2.0+0.20}\times1.6=%s$ V \quad 1M\\舊電池：$V=\dfrac{2.0}{2.0+1.0}\times1.5=%s$ V \quad 1A\\用新電池時較亮 \quad 1' % (sf(VN, 3), sf(VO, 2)),
      r'New cell: $V=\dfrac{2.0}{2.0+0.20}\times1.6=%s$ V \quad 1M\\Old cell: $V=\dfrac{2.0}{2.0+1.0}\times1.5=%s$ V \quad 1A\\Brighter with the new cell \quad 1' % (sf(VN, 3), sf(VO, 2)), '1M+1A+1'),
    P(1, 2, r'兩個電池的電動勢相近，但燈泡的亮度差別很大。解釋原因。', r'The e.m.f.s of the two cells are similar, but the brightness of the lamp differs a lot. Explain why.',
      r'舊電池內阻大，電流較小，而且較大部分電動勢落在內阻上，燈泡兩端的電壓（端電壓）較低 \quad 1',
      r'The old cell has a large internal resistance, so the current is smaller and a larger part of the e.m.f. is across $r$; the p.d. across the lamp (terminal voltage) is lower \quad 1', '1')],
   **{'fig_zh': gr(0, 1.5, 0.25, 0, 1.8, 0.2, XI, YV, [vline(eN, rN, 1.5), vline(eO, rO, 1.5)],
                   labs=[(0.9, 1.52, '新電池', 'above'), (0.8, 0.7, '舊電池', 'below left')], d=0.55, xevery=2),
      'fig_en': gr(0, 1.5, 0.25, 0, 1.8, 0.2, XI, YV, [vline(eN, rN, 1.5), vline(eO, rO, 1.5)],
                   labs=[(0.9, 1.52, 'new cell', 'above'), (0.8, 0.7, 'old cell', 'below left')], d=0.55, xevery=2)})

# SQ-v17 中：鈕扣電池（mA）
e, r, Rl = 3.0, 25.0, 95.0
Il = e / (Rl + r)
sq(VI, 2, r'下圖是一顆鈕扣電池的 $V$–$I$ 線圖。注意電流以 mA 為單位。',
   r'The graph is the $V$–$I$ graph of a button cell. Note that the current is in mA.',
   [P(2, 2, r'求電池的內阻。', r'Find the internal resistance of the cell.',
      r'$r=\dfrac{3.0-1.0}{80\times10^{-3}}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2),
      r'$r=\dfrac{3.0-1.0}{80\times10^{-3}}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2), '1M+1A'),
    P(2, 2, r'某電子玩具需要 0.50 A 的電流。解釋為何這顆電池不適用於該玩具。', r'An electronic toy needs a current of 0.50 A. Explain why this cell is not suitable for the toy.',
      r'最大（短路）電流 $=\dfrac{\varepsilon}{r}=\dfrac{3.0}{25}=%s$ A \quad 1\\遠小於 0.50 A，內阻太大，不能提供所需電流 \quad 1' % sf(e / r, 2),
      r'Maximum (short-circuit) current $=\dfrac{\varepsilon}{r}=\dfrac{3.0}{25}=%s$ A \quad 1\\This is far less than 0.50 A; the internal resistance is too large to supply the current \quad 1' % sf(e / r, 2), '1+1'),
    P(2, 2, r'把電池接上一個 95 $\Omega$ 的電阻器。求電流（以 mA 表示）。', r'The cell is connected to a 95 $\Omega$ resistor. Find the current in mA.',
      r'$I=\dfrac{3.0}{95+25}$ \quad 1M\\$=%s$ mA \quad 1A' % sf(Il * 1000, 2),
      r'$I=\dfrac{3.0}{95+25}$ \quad 1M\\$=%s$ mA \quad 1A' % sf(Il * 1000, 2), '1M+1A')],
   fig=gr(0, 80, 10, 0, 3.0, 0.5, XmA, YV, [([(0, e), (80, e - r * 0.080)], TK)], d=0.6))

# SQ-v20 中：線圖彎曲
Ic = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
Vc = [1.45, 1.40, 1.35, 1.30, 1.25, 1.20, 1.11, 1.00, 0.86]
sq(VI, 2, r'一名學生量度一個電池的端電壓 $V$ 和電流 $I$，每組讀數之間沒有斷開開關，而且電流由小至大逐步增加。他把讀數畫在下圖中，發現電流較大時各點偏離直線。',
   r'A student measures the terminal voltage $V$ and the current $I$ of a cell. He does not open the switch between readings and increases the current step by step. He plots the readings below and finds that the points deviate from a straight line at larger currents.',
   [P(2, 3, r'提出一個原因，解釋為何電流較大時各點落在直線下方。', r'Suggest a reason why the points lie below the straight line at larger currents.',
      r'電池長時間輸出（較大的）電流，變熱／耗電 \quad 1\\電動勢下降或內阻增加，令端電壓比預期低 \quad 1',
      r'The cell has delivered (large) current for a long time, so it heats up / runs down \quad 1\\Its e.m.f. falls or its internal resistance increases, so the terminal voltage is lower than expected \quad 1', '1+1'),
    P(2, 2, r'提出兩項改善實驗的方法。', r'Suggest two ways to improve the experiment.',
      r'每次讀數後立即斷開開關 \quad 1\\只用較小的電流／讀數要快／串聯保護電阻器 \quad 1',
      r'Open the switch immediately after each reading \quad 1\\Use only small currents / take readings quickly / add a protective resistor in series \quad 1', '1+1'),
    P(1, 1, r'用線圖的直線部分估計電池的電動勢。', r'Use the straight part of the graph to estimate the e.m.f. of the cell.',
      r'$\varepsilon\approx1.50$ V \quad 1', r'$\varepsilon\approx1.50$ V \quad 1', '1')],
   fig=gr(0, 1.0, 0.1, 0, 1.6, 0.2, XI, YV, [([(0, 1.5), (0.65, 1.175)], 'thick,dashed')], pts=list(zip(Ic, Vc)), d=0.7))

# SQ-v11 易：開關斷開及閉合
e, R, V = 1.56, 4.0, 1.20
I = V / R
r = (e - V) / I
sq(VI, 1, r'在下圖的電路中，伏特計是理想的，外電阻 $R=4.0\ \Omega$。開關 S 斷開時，伏特計讀數為 1.56 V；S 閉合後，讀數為 1.20 V。',
   r'In the circuit shown, the voltmeter is ideal and the external resistance $R=4.0\ \Omega$. With switch S open the voltmeter reads 1.56 V; after S is closed it reads 1.20 V.',
   [P(2, 2, r'解釋為何 S 斷開時伏特計的讀數等於電池的電動勢。', r'Explain why the voltmeter reading with S open equals the e.m.f. of the cell.',
      r'理想伏特計不汲取電流，S 斷開時電路中沒有電流 \quad 1\\內阻上沒有電壓（$Ir=0$），所以 $V=\varepsilon$ \quad 1',
      r'An ideal voltmeter draws no current; with S open there is no current \quad 1\\There is no p.d. across $r$ ($Ir=0$), so $V=\varepsilon$ \quad 1', '1+1'),
    P(2, 2, r'求 S 閉合後的電流。', r'Find the current after S is closed.',
      r'$I=\dfrac{V}{R}=\dfrac{1.20}{4.0}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I, 2),
      r'$I=\dfrac{V}{R}=\dfrac{1.20}{4.0}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I, 2), '1M+1A'),
    P(2, 2, r'求電池的內阻。', r'Find the internal resistance of the cell.',
      r'$r=\dfrac{\varepsilon-V}{I}=\dfrac{1.56-1.20}{%s}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % (sf(I, 2), sf(r, 2)),
      r'$r=\dfrac{\varepsilon-V}{I}=\dfrac{1.56-1.20}{%s}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % (sf(I, 2), sf(r, 2)), '1M+1A')],
   **figs(c_cellR))

# SQ-v18 易：薯仔電池
e, I1, V1 = 0.80, 0.40e-3, 0.50
r = (e - V1) / I1
sq(VI, 1, r'把一塊鋅片和一塊銅片插進一個薯仔，製成「薯仔電池」。一名學生用理想電錶量度它的端電壓 $V$ 和電流 $I$，結果如下表。',
   r'A ‘potato cell’ is made by inserting a zinc strip and a copper strip into a potato. A student measures its terminal voltage $V$ and current $I$ with ideal meters. The results are shown in the table.',
   [P(2, 2, r'求薯仔電池的內阻。', r'Find the internal resistance of the potato cell.',
      r'$r=\dfrac{0.80-0.50}{0.40\times10^{-3}}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2),
      r'$r=\dfrac{0.80-0.50}{0.40\times10^{-3}}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2), '1M+1A'),
    P(2, 2, r'該學生把薯仔電池接上一個需要約 0.2 A 電流的小燈泡，燈泡不亮。以計算解釋。', r'The student connects the potato cell to a small lamp that needs about 0.2 A. The lamp does not light. Explain with a calculation.',
      r'最大電流 $=\dfrac{\varepsilon}{r}=\dfrac{0.80}{%s}=%s$ A（約 %s mA） \quad 1\\遠小於 0.2 A，因為內阻很大 \quad 1' % (sf(r, 2), sf(e / r, 2), sf(e / r * 1000, 2)),
      r'Maximum current $=\dfrac{\varepsilon}{r}=\dfrac{0.80}{%s}=%s$ A (about %s mA) \quad 1\\This is far less than 0.2 A because the internal resistance is very large \quad 1' % (sf(r, 2), sf(e / r, 2), sf(e / r * 1000, 2)), '1+1')],
   **tbl([(('', ''), [r'$I$ / mA', r'$V$ / V']), (('沒有負載', 'no load'), ['0', '0.80']), (('接上電阻器', 'with resistor'), ['0.40', '0.50'])], cw=1.5, hw=2.6))

# SQ-v15 易：表中數據
rows = [(0.50, 1.60), (1.00, 1.20), (1.50, 0.80)]
r = (rows[0][1] - rows[1][1]) / (rows[1][0] - rows[0][0])
sq(VI, 1, r'一個電池接上可變電阻器、理想安培計和理想伏特計（伏特計接在電池兩端）。下表是三組讀數。',
   r'A cell is connected to a variable resistor, an ideal ammeter and an ideal voltmeter (across the cell). Three sets of readings are shown in the table.',
   [P(1, 1, r'求第 1 組讀數時可變電阻器的電阻。', r'Find the resistance of the variable resistor for reading 1.',
      r'$R=\dfrac{1.60}{0.50}=%s\ \Omega$ \quad 1' % sf(1.6 / 0.5, 2), r'$R=\dfrac{1.60}{0.50}=%s\ \Omega$ \quad 1' % sf(1.6 / 0.5, 2), '1'),
    P(2, 2, r'求電池的內阻。', r'Find the internal resistance of the cell.',
      r'$r=\dfrac{1.60-1.20}{1.00-0.50}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2),
      r'$r=\dfrac{1.60-1.20}{1.00-0.50}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2), '1M+1A'),
    P(2, 2, r'求第 3 組讀數時電池輸出至可變電阻器的功率。', r'Find the power delivered to the variable resistor for reading 3.',
      r'$P=VI=0.80\times1.50$ \quad 1M\\$=%s$ W \quad 1A' % sf(0.8 * 1.5, 2), r'$P=VI=0.80\times1.50$ \quad 1M\\$=%s$ W \quad 1A' % sf(0.8 * 1.5, 2), '1M+1A')],
   **tbl([(('讀數', 'Reading'), ['1', '2', '3']), (('$I$ / A', '$I$ / A'), ['0.50', '1.00', '1.50']), (('$V$ / V', '$V$ / V'), ['1.60', '1.20', '0.80'])]))

# SQ-v21 易：電錶接錯
sq(VI, 1, r'一名學生要量度一個電池的電動勢和內阻，但把電路接成下圖所示。',
   r'A student wants to measure the e.m.f. and internal resistance of a cell but connects the circuit as shown.',
   [P(1, 1, r'指出電路的錯誤。', r'Point out the mistake in the circuit.',
      r'安培計和伏特計的位置對調了（安培計接在電池兩端，伏特計串聯在電路中） \quad 1',
      r'The ammeter and voltmeter are interchanged (the ammeter is across the cell and the voltmeter is in series) \quad 1', '1'),
    P(2, 2, r'電路接好後（不論開關是否閉合），安培計會怎樣？解釋你的答案。', r'Once the circuit is connected (whether or not the switch is closed), what happens to the ammeter? Explain your answer.',
      r'安培計電阻很小，接在電池兩端令電池近乎短路 \quad 1\\電流很大，安培計可能損壞（電池亦會很快耗電） \quad 1',
      r'The ammeter has very low resistance, so it almost short-circuits the cell \quad 1\\A very large current flows and the ammeter may be damaged (and the cell runs down quickly) \quad 1', '1+1'),
    P(1, 1, r'應怎樣改正？', r'How should it be corrected?',
      r'伏特計接在電池兩端，安培計與可變電阻器串聯 \quad 1', r'Connect the voltmeter across the cell and the ammeter in series with the variable resistor \quad 1', '1')],
   **figs(c_exp, vm='swap'))

# SQ-v7 難：假原點
e, r = 3.0, 1.6
Ifo = (e - 2.0) / r
Isc = e / r
sq(VI, 3, r'下圖是一個電池組的 $V$–$I$ 線圖。注意 $V$ 軸由 2.0 V 開始。',
   r'The graph is the $V$–$I$ graph of a battery. Note that the $V$-axis starts at 2.0 V.',
   [P(1, 1, r'寫出電池組的電動勢。', r'Write down the e.m.f. of the battery.',
      r'$\varepsilon=3.0$ V \quad 1', r'$\varepsilon=3.0$ V \quad 1', '1'),
    P(2, 2, r'求電池組的內阻。', r'Find the internal resistance of the battery.',
      r'$r=\dfrac{3.0-2.2}{0.50-0}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2),
      r'$r=\dfrac{3.0-2.2}{0.50-0}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2), '1M+1A'),
    P(3, 3, r'一名同學說：「線與橫軸相交於 %s A，所以電池組的短路電流是 %s A。」解釋他為何錯誤，並求正確的短路電流。' % (sf(Ifo, 3), sf(Ifo, 3)),
      r'A classmate says: ‘The line meets the horizontal axis at %s A, so the short-circuit current of the battery is %s A.’ Explain why he is wrong and find the correct short-circuit current.' % (sf(Ifo, 3), sf(Ifo, 3)),
      r'橫軸位於 $V=2.0$ V，不是 $V=0$；短路時端電壓為零 \quad 1\\$I=\dfrac{\varepsilon}{r}=\dfrac{3.0}{%s}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(r, 2), sf(Isc, 2)),
      r'The horizontal axis is at $V=2.0$ V, not $V=0$; at short circuit the terminal voltage is zero \quad 1\\$I=\dfrac{\varepsilon}{r}=\dfrac{3.0}{%s}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(r, 2), sf(Isc, 2)), '1+1M+1A')],
   fig=gr(0, 0.7, 0.1, 2.0, 3.2, 0.2, XI, YV, [([(0, e), (Ifo, 2.0)], TK)], d=0.8))

# SQ-v10 難：安培計在伏特計之外
RA, k = 0.50, 1.7
r = k - RA
sq(VI, 3, r'一名學生用下圖的電路量度電池的電動勢 $\varepsilon$ 和內阻 $r$。伏特計是理想的，只接在可變電阻器兩端；安培計的電阻 $R_{\mathrm{A}}=0.50\ \Omega$，開關和導線的電阻可略去。他把伏特計讀數 $V$ 對安培計讀數 $I$ 作圖，得一直線，斜率為 $-1.7$ V A$^{-1}$。',
   r'A student uses the circuit shown to measure the e.m.f. $\varepsilon$ and internal resistance $r$ of a cell. The voltmeter is ideal and is connected across the variable resistor only; the ammeter has resistance $R_{\mathrm{A}}=0.50\ \Omega$; the switch and wires have negligible resistance. He plots the voltmeter reading $V$ against the ammeter reading $I$ and gets a straight line of gradient $-1.7$ V A$^{-1}$.',
   [P(2, 2, r'解釋為何伏特計的讀數不等於電池的端電壓。', r'Explain why the voltmeter reading is not equal to the terminal voltage of the cell.',
      r'安培計在伏特計所量的部分之外 \quad 1\\端電壓 = 伏特計讀數 + 安培計兩端的電壓 $IR_{\mathrm{A}}$ \quad 1',
      r'The ammeter is outside the section measured by the voltmeter \quad 1\\Terminal voltage = voltmeter reading + p.d. $IR_{\mathrm{A}}$ across the ammeter \quad 1', '1+1'),
    P(3, 3, r'證明 $V=\varepsilon-I(r+R_{\mathrm{A}})$，並求 $r$。', r'Show that $V=\varepsilon-I(r+R_{\mathrm{A}})$ and hence find $r$.',
      r'$\varepsilon=V+IR_{\mathrm{A}}+Ir$ ⇒ $V=\varepsilon-I(r+R_{\mathrm{A}})$ \quad 1\\斜率的大小 $=r+R_{\mathrm{A}}=1.7$ \quad 1M\\$r=1.7-0.50=%s\ \Omega$ \quad 1A' % sf(r, 2),
      r'$\varepsilon=V+IR_{\mathrm{A}}+Ir$ ⇒ $V=\varepsilon-I(r+R_{\mathrm{A}})$ \quad 1\\Gradient magnitude $=r+R_{\mathrm{A}}=1.7$ \quad 1M\\$r=1.7-0.50=%s\ \Omega$ \quad 1A' % sf(r, 2), '1+1M+1A'),
    P(1, 1, r'由這線圖在 $V$ 軸的截距求得的電動勢是否準確？簡略解釋。', r'Is the e.m.f. obtained from the $V$-intercept of this graph accurate? Explain briefly.',
      r'準確：$I=0$ 時 $V=\varepsilon$（安培計上沒有電壓） \quad 1',
      r'Yes: when $I=0$, $V=\varepsilon$ (there is no p.d. across the ammeter) \quad 1', '1')],
   **figs(c_exp, vm='rheo'))

# SQ-v14 難：保護電阻器
e, r, R0 = 1.55, 0.40, 2.0
Imax = e / (r + R0)
sq(VI, 3, r'一名學生用下圖的電路量度一個電池的電動勢和內阻。電路中串聯了一個 2.0 $\Omega$ 的保護電阻器 $R_0$；伏特計接在電池兩端。他由 $V$–$I$ 線圖得到截距 1.55 V 及斜率 $-0.40$ V A$^{-1}$。電錶都是理想的。',
   r'A student uses the circuit shown to measure the e.m.f. and internal resistance of a cell. A protective resistor $R_0$ of 2.0 $\Omega$ is connected in series; the voltmeter is across the cell. From the $V$–$I$ graph he obtains an intercept of 1.55 V and a gradient of $-0.40$ V A$^{-1}$. The meters are ideal.',
   [P(1, 1, r'說明保護電阻器 $R_0$ 的作用。', r'State the purpose of the protective resistor $R_0$.',
      r'當可變電阻器調至零時限制電流，避免電池短路／電流過大 \quad 1',
      r'To limit the current when the variable resistor is set to zero, so that the cell is not short-circuited / the current is not too large \quad 1', '1'),
    P(1, 1, r'寫出電池的電動勢和內阻。', r'Write down the e.m.f. and internal resistance of the cell.',
      r'$\varepsilon=1.55$ V，$r=0.40\ \Omega$（兩者皆對才得分） \quad 1', r'$\varepsilon=1.55$ V, $r=0.40\ \Omega$ (both needed) \quad 1', '1'),
    P(2, 2, r'求實驗中可能出現的最大電流。', r'Find the largest current possible in the experiment.',
      r'$I_{\max}=\dfrac{1.55}{0.40+2.0}$ \quad 1M\\$=%s$ A \quad 1A' % sf(Imax, 2),
      r'$I_{\max}=\dfrac{1.55}{0.40+2.0}$ \quad 1M\\$=%s$ A \quad 1A' % sf(Imax, 2), '1M+1A'),
    P(2, 2, r'若伏特計改為接在「電池 + $R_0$」兩端，所得線圖的斜率是多少？解釋。', r'If the voltmeter is instead connected across ‘cell + $R_0$’, what would the gradient of the graph be? Explain.',
      r'電池和 $R_0$ 相當於一個內阻為 $r+R_0$ 的電池 \quad 1\\斜率 $=-(0.40+2.0)=-%s$ V A$^{-1}$ \quad 1' % sf(r + R0, 2),
      r'The cell and $R_0$ act as one cell of internal resistance $r+R_0$ \quad 1\\Gradient $=-(0.40+2.0)=-%s$ V A$^{-1}$ \quad 1' % sf(r + R0, 2), '1+1')],
   **figs(c_exp, R0=r'$R_0$'))

# SQ-v19 難：電阻箱及伏特計
e, r = 1.6, 0.4
R1, R2 = 1.6, 3.6
V1, V2 = e * R1 / (R1 + r), e * R2 / (R2 + r)
I1, I2 = V1 / R1, V2 / R2
R3 = 0.40
V3 = e * R3 / (R3 + r)
sq(VI, 3, r'一名學生只用一個理想伏特計和一個電阻箱量度電池的電動勢和內阻。伏特計接在電池兩端，電池接上電阻箱。結果如下表。',
   r'A student measures the e.m.f. and internal resistance of a cell using only an ideal voltmeter and a resistance box. The voltmeter is across the cell, which is connected to the box. The results are shown in the table.',
   [P(2, 2, r'求每次通過電阻箱的電流。', r'Find the current through the box in each case.',
      r'$I_1=\dfrac{%s}{%s}=%s$ A \quad 1\\$I_2=\dfrac{%s}{%s}=%s$ A \quad 1' % (sf(V1, 3), sf(R1, 2), sf(I1, 2), sf(V2, 3), sf(R2, 2), sf(I2, 2)),
      r'$I_1=\dfrac{%s}{%s}=%s$ A \quad 1\\$I_2=\dfrac{%s}{%s}=%s$ A \quad 1' % (sf(V1, 3), sf(R1, 2), sf(I1, 2), sf(V2, 3), sf(R2, 2), sf(I2, 2)), '1+1'),
    P(3, 3, r'求電池的內阻和電動勢。', r'Find the internal resistance and e.m.f. of the cell.',
      r'$r=\dfrac{V_2-V_1}{I_1-I_2}=\dfrac{%s}{%s}$ \quad 1M\\$=%s\ \Omega$ \quad 1A\\$\varepsilon=%s+%s\times%s=%s$ V \quad 1A' % (sf(V2 - V1, 2), sf(I1 - I2, 2), sf(r, 2), sf(V1, 3), sf(I1, 2), sf(r, 2), sf(e, 2)),
      r'$r=\dfrac{V_2-V_1}{I_1-I_2}=\dfrac{%s}{%s}$ \quad 1M\\$=%s\ \Omega$ \quad 1A\\$\varepsilon=%s+%s\times%s=%s$ V \quad 1A' % (sf(V2 - V1, 2), sf(I1 - I2, 2), sf(r, 2), sf(V1, 3), sf(I1, 2), sf(r, 2), sf(e, 2)), '1M+1A+1A'),
    P(1, 1, r'預測電阻箱調至 0.40 $\Omega$ 時伏特計的讀數。', r'Predict the voltmeter reading when the box is set to 0.40 $\Omega$.',
      r'$V=\dfrac{0.40}{0.40+%s}\times%s=%s$ V \quad 1' % (sf(r, 2), sf(e, 2), sf(V3, 2)),
      r'$V=\dfrac{0.40}{0.40+%s}\times%s=%s$ V \quad 1' % (sf(r, 2), sf(e, 2), sf(V3, 2)), '1')],
   **tbl([(('$R$ / $\\Omega$', '$R$ / $\\Omega$'), [sf(R1, 2), sf(R2, 2)]), (('$V$ / V', '$V$ / V'), [sf(V1, 3), sf(V2, 3)])]))

# =====================================================================
# SQ：電動勢與內阻（10 題）
# =====================================================================
e, r, R = 9.0, 1.5, 6.0
I = e / (R + r)
sq(EM, 1, r'一個電動勢為 9.0 V、內阻為 1.5 $\Omega$ 的電池組接上一個 6.0 $\Omega$ 電阻器和開關 S，理想伏特計接在電池組兩端，如圖所示。',
   r'A battery of e.m.f. 9.0 V and internal resistance 1.5 $\Omega$ is connected to a 6.0 $\Omega$ resistor and a switch S, with an ideal voltmeter across the battery, as shown.',
   [P(1, 1, r'S 斷開時，伏特計的讀數是多少？', r'What is the voltmeter reading when S is open?',
      r'9.0 V \quad 1', r'9.0 V \quad 1', '1'),
    P(2, 2, r'S 閉合後，求電路中的電流。', r'Find the current in the circuit after S is closed.',
      r'$I=\dfrac{9.0}{6.0+1.5}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I, 2), r'$I=\dfrac{9.0}{6.0+1.5}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I, 2), '1M+1A'),
    P(2, 2, r'S 閉合後，伏特計的讀數是多少？', r'What is the voltmeter reading after S is closed?',
      r'$V=\varepsilon-Ir=9.0-%s\times1.5$ \quad 1M\\$=%s$ V \quad 1A' % (sf(I, 2), sf(e - I * r, 2)),
      r'$V=\varepsilon-Ir=9.0-%s\times1.5$ \quad 1M\\$=%s$ V \quad 1A' % (sf(I, 2), sf(e - I * r, 2)), '1M+1A')],
   **figs(c_cellR, R=r'6.0 $\Omega$', le='9.0 V', lr=r'1.5 $\Omega$'))

n, e1, r1, RL = 4, 1.5, 0.25, 11.0
E, Rr = n * e1, n * r1
I = E / (RL + Rr)
sq(EM, 1, r'一支電筒用四個相同的電池串聯，每個電池的電動勢為 1.5 V，內阻為 0.25 $\Omega$。電筒燈泡的電阻為 11 $\Omega$。',
   r'A torch uses four identical cells in series, each of e.m.f. 1.5 V and internal resistance 0.25 $\Omega$. The resistance of the torch bulb is 11 $\Omega$.',
   [P(2, 2, r'求電池組的總電動勢和總內阻。', r'Find the total e.m.f. and the total internal resistance of the battery.',
      r'$\varepsilon=4\times1.5=%s$ V \quad 1\\$r=4\times0.25=%s\ \Omega$ \quad 1' % (sf(E, 2), sf(Rr, 2)),
      r'$\varepsilon=4\times1.5=%s$ V \quad 1\\$r=4\times0.25=%s\ \Omega$ \quad 1' % (sf(E, 2), sf(Rr, 2)), '1+1'),
    P(2, 2, r'求通過燈泡的電流。', r'Find the current through the bulb.',
      r'$I=\dfrac{%s}{11+%s}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(E, 2), sf(Rr, 2), sf(I, 2)),
      r'$I=\dfrac{%s}{11+%s}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(E, 2), sf(Rr, 2), sf(I, 2)), '1M+1A'),
    P(1, 1, r'求燈泡兩端的電壓。', r'Find the p.d. across the bulb.',
      r'$V=IR=%s\times11=%s$ V \quad 1' % (sf(I, 2), sf(I * RL, 2)), r'$V=IR=%s\times11=%s$ V \quad 1' % (sf(I, 2), sf(I * RL, 2)), '1')])

e, I1, V1, I2 = 5.0, 1.0, 4.8, 2.4
r = (e - V1) / I1
V2 = e - I2 * r
sq(EM, 1, r'一個流動電源的電動勢為 5.0 V。它輸出 1.0 A 的電流時，端電壓為 4.8 V。',
   r'A power bank has an e.m.f. of 5.0 V. When it delivers a current of 1.0 A, its terminal voltage is 4.8 V.',
   [P(2, 2, r'求流動電源的內阻。', r'Find the internal resistance of the power bank.',
      r'$r=\dfrac{5.0-4.8}{1.0}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2), r'$r=\dfrac{5.0-4.8}{1.0}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2), '1M+1A'),
    P(2, 2, r'在「快速充電」模式下，它輸出 2.4 A 的電流。求此時的端電壓。', r'In ‘fast-charging’ mode it delivers 2.4 A. Find the terminal voltage.',
      r'$V=5.0-2.4\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (sf(r, 2), sf(V2, 2)), r'$V=5.0-2.4\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (sf(r, 2), sf(V2, 2)), '1M+1A'),
    P(1, 2, r'解釋為何輸出電流較大時，端電壓較低。', r'Explain why the terminal voltage is lower when the current is larger.',
      r'電流愈大，內阻上的電壓 $Ir$ 愈大，所以 $V=\varepsilon-Ir$ 愈小 \quad 1',
      r'A larger current gives a larger p.d. $Ir$ across the internal resistance, so $V=\varepsilon-Ir$ is smaller \quad 1', '1')])

e1, r1, RL = 1.5, 0.90, 1.2
Ia = e1 / (RL + r1)
Ib = e1 / (RL + r1 / 2)
sq(EM, 2, r'一個電池的電動勢為 1.5 V，內阻為 0.90 $\Omega$。它接上一個電阻為 1.2 $\Omega$ 的小燈泡。',
   r'A cell has an e.m.f. of 1.5 V and an internal resistance of 0.90 $\Omega$. It is connected to a small lamp of resistance 1.2 $\Omega$.',
   [P(2, 2, r'求通過燈泡的電流。', r'Find the current through the lamp.',
      r'$I=\dfrac{1.5}{1.2+0.90}$ \quad 1M\\$=%s$ A \quad 1A' % sf(Ia, 2), r'$I=\dfrac{1.5}{1.2+0.90}$ \quad 1M\\$=%s$ A \quad 1A' % sf(Ia, 2), '1M+1A'),
    P(2, 2, r'把另一個相同的電池與原本的電池並聯，再接上同一個燈泡。求通過燈泡的電流。', r'An identical cell is connected in parallel with the first and the same lamp is connected. Find the current through the lamp.',
      r'$r=\dfrac{0.90}{2}=0.45\ \Omega$，$I=\dfrac{1.5}{1.2+0.45}$ \quad 1M\\$=%s$ A \quad 1A' % sf(Ib, 2),
      r'$r=\dfrac{0.90}{2}=0.45\ \Omega$, $I=\dfrac{1.5}{1.2+0.45}$ \quad 1M\\$=%s$ A \quad 1A' % sf(Ib, 2), '1M+1A'),
    P(2, 2, r'兩個電池並聯時電動勢沒有改變，但燈泡變亮了。解釋原因。', r'With the two cells in parallel the e.m.f. is unchanged, but the lamp is brighter. Explain why.',
      r'並聯後總內阻減半 \quad 1\\電流增加，內阻上的電壓減少，燈泡兩端的電壓（端電壓）及功率增加 \quad 1',
      r'The total internal resistance is halved \quad 1\\The current increases, the p.d. across $r$ falls, so the p.d. across the lamp (terminal voltage) and its power increase \quad 1', '1+1')])

e, r, R, t = 12.0, 0.5, 5.5, 300
I = e / (R + r)
sq(EM, 2, r'一個電動勢為 12 V、內阻為 0.50 $\Omega$ 的電池組接上一個 5.5 $\Omega$ 的電熱器。',
   r'A battery of e.m.f. 12 V and internal resistance 0.50 $\Omega$ is connected to a 5.5 $\Omega$ heater.',
   [P(1, 1, r'求電流。', r'Find the current.',
      r'$I=\dfrac{12}{5.5+0.50}=%s$ A \quad 1' % sf(I, 2), r'$I=\dfrac{12}{5.5+0.50}=%s$ A \quad 1' % sf(I, 2), '1'),
    P(2, 2, r'每庫倫電荷流過電路時，(i) 在電熱器和 (ii) 在內阻中轉化為內能的能量各是多少？', r'For each coulomb of charge flowing round the circuit, how much energy is converted to internal energy (i) in the heater and (ii) in the internal resistance?',
      r'(i) $IR=%s\times5.5=%s$ J \quad 1\\(ii) $Ir=%s\times0.50=%s$ J \quad 1' % (sf(I, 2), sf(I * R, 2), sf(I, 2), sf(I * r, 2)),
      r'(i) $IR=%s\times5.5=%s$ J \quad 1\\(ii) $Ir=%s\times0.50=%s$ J \quad 1' % (sf(I, 2), sf(I * R, 2), sf(I, 2), sf(I * r, 2)), '1+1'),
    P(2, 2, r'求在 5.0 分鐘內電池組內部產生的熱。', r'Find the heat produced inside the battery in 5.0 minutes.',
      r'$E=I^2rt=%s^2\times0.50\times300$ \quad 1M\\$=%s$ J \quad 1A' % (sf(I, 2), sf(I * I * r * t, 2)),
      r'$E=I^2rt=%s^2\times0.50\times300$ \quad 1M\\$=%s$ J \quad 1A' % (sf(I, 2), sf(I * I * r * t, 2)), '1M+1A'),
    P(1, 1, r'解釋為何電池組使用一段時間後會變暖。', r'Explain why the battery becomes warm after use.',
      r'電流流過內阻時，電能轉化為電池組的內能 \quad 1', r'When current flows through the internal resistance, electrical energy is converted to internal energy of the battery \quad 1', '1')])

e, r, Rx = 6.0, 2.0, 6.0
Va = e * Rx / (Rx + r)
Vb = e * (Rx / 2) / (Rx / 2 + r)
sq(EM, 2, r'一個電動勢為 6.0 V、內阻為 2.0 $\Omega$ 的電池組接上兩個 6.0 $\Omega$ 電阻器 X 和 Y，理想伏特計接在電池組兩端，如圖所示。（圖示 Y 接上後的電路。）起初 Y 尚未接上，電路中只有 X。',
   r'A battery of e.m.f. 6.0 V and internal resistance 2.0 $\Omega$ is connected to two 6.0 $\Omega$ resistors X and Y with an ideal voltmeter across the battery, as shown. (The figure shows the circuit after Y is connected.) At first Y is not yet connected and only X is in the circuit.',
   [P(2, 2, r'只有 X 時，求伏特計的讀數。', r'With only X connected, find the voltmeter reading.',
      r'$V=\dfrac{6.0}{6.0+2.0}\times6.0$ \quad 1M\\$=%s$ V \quad 1A' % sf(Va, 2), r'$V=\dfrac{6.0}{6.0+2.0}\times6.0$ \quad 1M\\$=%s$ V \quad 1A' % sf(Va, 2), '1M+1A'),
    P(2, 2, r'接上 Y（與 X 並聯）後，求伏特計的讀數。', r'After Y is connected (in parallel with X), find the voltmeter reading.',
      r'外電阻 $=3.0\ \Omega$，$V=\dfrac{3.0}{3.0+2.0}\times6.0$ \quad 1M\\$=%s$ V \quad 1A' % sf(Vb, 2),
      r'External resistance $=3.0\ \Omega$, $V=\dfrac{3.0}{3.0+2.0}\times6.0$ \quad 1M\\$=%s$ V \quad 1A' % sf(Vb, 2), '1M+1A'),
    P(2, 2, r'解釋為何接上 Y 後伏特計的讀數下降。', r'Explain why the voltmeter reading falls after Y is connected.',
      r'外電阻減少，總電流增加 \quad 1\\內阻上的電壓 $Ir$ 增加，端電壓 $\varepsilon-Ir$ 下降 \quad 1',
      r'The external resistance decreases, so the total current increases \quad 1\\The p.d. $Ir$ across the internal resistance increases, so the terminal voltage $\varepsilon-Ir$ falls \quad 1', '1+1')],
   **figs(c_par2, le='6.0 V', lr=r'2.0 $\Omega$', kind='R'))

e, r, Is = 12.6, 0.015, 200
V = e - Is * r
sq(EM, 2, r'一個汽車電池的電動勢為 12.6 V，內阻為 0.015 $\Omega$。啟動汽車時，啟動摩打從電池汲取 200 A 的電流。',
   r'A car battery has an e.m.f. of 12.6 V and an internal resistance of 0.015 $\Omega$. When the car is started, the starter motor draws a current of 200 A from the battery.',
   [P(2, 2, r'求此時電池的端電壓。', r'Find the terminal voltage of the battery at this moment.',
      r'$V=12.6-200\times0.015$ \quad 1M\\$=%s$ V \quad 1A' % sf(V, 2), r'$V=12.6-200\times0.015$ \quad 1M\\$=%s$ V \quad 1A' % sf(V, 2), '1M+1A'),
    P(2, 2, r'求此時電池內阻消耗的功率。', r'Find the power dissipated in the internal resistance at this moment.',
      r'$P=I^2r=200^2\times0.015$ \quad 1M\\$=%s$ W \quad 1A' % sf(Is * Is * r, 2), r'$P=I^2r=200^2\times0.015$ \quad 1M\\$=%s$ W \quad 1A' % sf(Is * Is * r, 2), '1M+1A'),
    P(2, 2, r'司機發現啟動摩打開動時，車頭燈會變暗。解釋原因。', r'The driver notices that the headlights dim when the starter motor operates. Explain why.',
      r'很大的電流令內阻上的電壓 $Ir$ 很大，端電壓下降 \quad 1\\車頭燈兩端的電壓是端電壓，電壓下降，功率減少 \quad 1',
      r'The very large current makes the p.d. $Ir$ across the internal resistance large, so the terminal voltage falls \quad 1\\The p.d. across the headlights is the terminal voltage, so their power decreases \quad 1', '1+1')])

VL, IL, e1, r1 = 6.0, 0.50, 1.5, 0.30
RL = VL / IL
I4 = 4 * e1 / (RL + 4 * r1)
nmin = math.ceil(IL * RL / (e1 - IL * r1))
I5 = nmin * e1 / (RL + nmin * r1)
sq(EM, 2, r'一盞燈泡標示「6.0 V, 0.50 A」。現有一些相同的電池，每個的電動勢為 1.5 V，內阻為 0.30 $\Omega$。假設燈泡的電阻不變。',
   r'A lamp is marked ‘6.0 V, 0.50 A’. Some identical cells are available, each of e.m.f. 1.5 V and internal resistance 0.30 $\Omega$. Assume the resistance of the lamp is constant.',
   [P(1, 1, r'求燈泡的電阻。', r'Find the resistance of the lamp.',
      r'$R=\dfrac{6.0}{0.50}=%s\ \Omega$ \quad 1' % sf(RL, 2), r'$R=\dfrac{6.0}{0.50}=%s\ \Omega$ \quad 1' % sf(RL, 2), '1'),
    P(3, 3, r'把四個電池串聯後接上燈泡。求電流，並判斷燈泡能否正常發光。', r'Four cells in series are connected to the lamp. Find the current and decide whether the lamp lights normally.',
      r'$\varepsilon=6.0$ V，$r=1.2\ \Omega$ \quad 1\\$I=\dfrac{6.0}{12+1.2}=%s$ A \quad 1\\小於 0.50 A，燈泡不能正常發光（較暗） \quad 1' % sf(I4, 2),
      r'$\varepsilon=6.0$ V, $r=1.2\ \Omega$ \quad 1\\$I=\dfrac{6.0}{12+1.2}=%s$ A \quad 1\\Less than 0.50 A, so the lamp is dimmer than normal \quad 1' % sf(I4, 2), '1+1+1'),
    P(2, 3, r'最少要把多少個電池串聯，電流才不少於 0.50 A？', r'What is the minimum number of cells in series so that the current is at least 0.50 A?',
      r'$\dfrac{1.5n}{12+0.30n}\ge0.50$ ⇒ $n\ge%s$ \quad 1M\\最少 %d 個（電流 $=%s$ A） \quad 1A' % (sf(IL * RL / (e1 - IL * r1), 3), nmin, sf(I5, 2)),
      r'$\dfrac{1.5n}{12+0.30n}\ge0.50$ ⇒ $n\ge%s$ \quad 1M\\At least %d cells (current $=%s$ A) \quad 1A' % (sf(IL * RL / (e1 - IL * r1), 3), nmin, sf(I5, 2)), '1M+1A')])

R1, I1, R2, I2 = 4.0, 0.75, 8.2, 0.40
r = (I2 * R2 - I1 * R1) / (I1 - I2)
e = I1 * (R1 + r)
sq(EM, 3, r'一個電池組先後接上兩個不同的電阻器，理想安培計的讀數如下表。',
   r'A battery is connected in turn to two different resistors. The readings of an ideal ammeter are shown in the table.',
   [P(2, 2, r'以電動勢 $\varepsilon$ 和內阻 $r$ 寫出兩條方程。', r'Write down two equations in terms of the e.m.f. $\varepsilon$ and internal resistance $r$.',
      r'$\varepsilon=0.75(4.0+r)$ \quad 1\\$\varepsilon=0.40(8.2+r)$ \quad 1', r'$\varepsilon=0.75(4.0+r)$ \quad 1\\$\varepsilon=0.40(8.2+r)$ \quad 1', '1+1'),
    P(2, 2, r'求 $\varepsilon$ 和 $r$。', r'Find $\varepsilon$ and $r$.',
      r'$3.0+0.75r=3.28+0.40r$ ⇒ $r=%s\ \Omega$ \quad 1A\\$\varepsilon=%s$ V \quad 1A' % (sf(r, 2), sf(e, 2)),
      r'$3.0+0.75r=3.28+0.40r$ ⇒ $r=%s\ \Omega$ \quad 1A\\$\varepsilon=%s$ V \quad 1A' % (sf(r, 2), sf(e, 2)), '1A+1A'),
    P(1, 1, r'求接上 8.2 $\Omega$ 電阻器時電池組的端電壓。', r'Find the terminal voltage when the 8.2 $\Omega$ resistor is connected.',
      r'$V=0.40\times8.2=%s$ V \quad 1' % sf(I2 * R2, 2), r'$V=0.40\times8.2=%s$ V \quad 1' % sf(I2 * R2, 2), '1'),
    P(1, 1, r'求電池組的短路電流。', r'Find the short-circuit current of the battery.',
      r'$I=\dfrac{\varepsilon}{r}=\dfrac{%s}{%s}=%s$ A \quad 1' % (sf(e, 2), sf(r, 2), sf(e / r, 2)),
      r'$I=\dfrac{\varepsilon}{r}=\dfrac{%s}{%s}=%s$ A \quad 1' % (sf(e, 2), sf(r, 2), sf(e / r, 2)), '1')],
   **tbl([(('$R$ / $\\Omega$', '$R$ / $\\Omega$'), ['4.0', '8.2']), (('$I$ / A', '$I$ / A'), ['0.75', '0.40'])]))

e1, r1, RL = 1.5, 0.20, 3.9
In = 3 * e1 / (RL + 3 * r1)
Ir_ = e1 / (RL + 3 * r1)
sq(EM, 3, r'一支電筒用三個相同的電池串聯，每個電池的電動勢為 1.5 V，內阻為 0.20 $\Omega$。燈泡的電阻為 3.9 $\Omega$（假設不變）。',
   r'A torch uses three identical cells in series, each of e.m.f. 1.5 V and internal resistance 0.20 $\Omega$. The bulb has a resistance of 3.9 $\Omega$ (assumed constant).',
   [P(2, 2, r'求電池正確放入時通過燈泡的電流。', r'Find the current through the bulb when the cells are inserted correctly.',
      r'$I=\dfrac{4.5}{3.9+0.60}$ \quad 1M\\$=%s$ A \quad 1A' % sf(In, 2), r'$I=\dfrac{4.5}{3.9+0.60}$ \quad 1M\\$=%s$ A \quad 1A' % sf(In, 2), '1M+1A'),
    P(2, 2, r'有人把其中一個電池放反了。求通過燈泡的電流。', r'Someone inserts one of the cells the wrong way round. Find the current through the bulb.',
      r'$\varepsilon=1.5+1.5-1.5=1.5$ V，$r$ 仍為 0.60 $\Omega$ \quad 1M\\$I=\dfrac{1.5}{3.9+0.60}=%s$ A \quad 1A' % sf(Ir_, 2),
      r'$\varepsilon=1.5+1.5-1.5=1.5$ V, $r$ is still 0.60 $\Omega$ \quad 1M\\$I=\dfrac{1.5}{3.9+0.60}=%s$ A \quad 1A' % sf(Ir_, 2), '1M+1A'),
    P(2, 2, r'電池放反後，燈泡的功率變為原來的幾分之幾？', r'With one cell reversed, what fraction of the original power does the bulb have?',
      r'$\dfrac{P_2}{P_1}=\left(\dfrac{I_2}{I_1}\right)^2=\left(\dfrac{1}{3}\right)^2$ \quad 1M\\$=\dfrac{1}{9}$ \quad 1A',
      r'$\dfrac{P_2}{P_1}=\left(\dfrac{I_2}{I_1}\right)^2=\left(\dfrac{1}{3}\right)^2$ \quad 1M\\$=\dfrac{1}{9}$ \quad 1A', '1M+1A')])

# =====================================================================
# S：V–I 圖（13 題）
# =====================================================================
e, I, V = 1.52, 0.32, 1.36
r = (e - V) / I
s(VI, 1, 2, 2, r'一個電池接上理想伏特計（接在電池兩端）、安培計、可變電阻器和開關。開關斷開時，伏特計讀數為 1.52 V；開關閉合後，安培計讀數為 0.32 A，伏特計讀數為 1.36 V。求電池的內阻。',
  r'A cell is connected to an ideal voltmeter (across the cell), an ammeter, a variable resistor and a switch. With the switch open the voltmeter reads 1.52 V; with the switch closed the ammeter reads 0.32 A and the voltmeter reads 1.36 V. Find the internal resistance of the cell.',
  r'$r=\dfrac{\varepsilon-V}{I}=\dfrac{1.52-1.36}{0.32}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2),
  r'$r=\dfrac{\varepsilon-V}{I}=\dfrac{1.52-1.36}{0.32}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2))

e, Isc = 9.0, 4.5
s(VI, 1, 2, 2, r'一個電池組的 $V$–$I$ 線圖在 $V$ 軸的截距為 9.0 V；把線延長，它在 $I$ 軸的截距為 4.5 A。求電池組的內阻。',
  r'The $V$–$I$ graph of a battery has an intercept of 9.0 V on the $V$-axis; when extended, it meets the $I$-axis at 4.5 A. Find the internal resistance of the battery.',
  r'$r=\dfrac{\varepsilon}{I_{\text{短路}}}=\dfrac{9.0}{4.5}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(e / Isc, 2),
  r'$r=\dfrac{\varepsilon}{I_{\text{short}}}=\dfrac{9.0}{4.5}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(e / Isc, 2))

e, r, V = 1.5, 0.75, 1.2
s(VI, 1, 2, 2, r'由 $V$–$I$ 線圖得知，一個電池的電動勢為 1.5 V，內阻為 0.75 $\Omega$。電池的端電壓為 1.2 V 時，它輸出的電流是多少？',
  r'From its $V$–$I$ graph, a cell has an e.m.f. of 1.5 V and an internal resistance of 0.75 $\Omega$. What current does it deliver when its terminal voltage is 1.2 V?',
  r'$I=\dfrac{\varepsilon-V}{r}=\dfrac{1.5-1.2}{0.75}$ \quad 1M\\$=%s$ A \quad 1A' % sf((e - V) / r, 2),
  r'$I=\dfrac{\varepsilon-V}{r}=\dfrac{1.5-1.2}{0.75}$ \quad 1M\\$=%s$ A \quad 1A' % sf((e - V) / r, 2))

e, r = 2.0, 1.25
s(VI, 1, 2, 2, r'下圖是一個電池的 $V$–$I$ 線圖。求電池的電動勢和內阻。',
  r'The graph is the $V$–$I$ graph of a cell. Find the e.m.f. and internal resistance of the cell.',
  r'$\varepsilon=2.0$ V \quad 1\\$r=\dfrac{2.0-1.0}{0.80}=%s\ \Omega$ \quad 1' % sf(r, 3),
  r'$\varepsilon=2.0$ V \quad 1\\$r=\dfrac{2.0-1.0}{0.80}=%s\ \Omega$ \quad 1' % sf(r, 3),
  fig=gr(0, 1.2, 0.2, 0, 2.5, 0.25, XI, YV, [vline(e, r, 1.2)], d=0.6, yevery=2))

I1, V1, I2, V2 = 0.20, 1.38, 0.50, 1.20
r = (V1 - V2) / (I2 - I1)
e = V1 + I1 * r
s(VI, 2, 3, 3, r'量度一個電池時，電流為 0.20 A 時端電壓為 1.38 V；電流為 0.50 A 時端電壓為 1.20 V。求電池的電動勢和內阻。',
  r'For a cell, the terminal voltage is 1.38 V when the current is 0.20 A and 1.20 V when the current is 0.50 A. Find the e.m.f. and internal resistance of the cell.',
  r'$r=\dfrac{1.38-1.20}{0.50-0.20}$ \quad 1M\\$=%s\ \Omega$ \quad 1A\\$\varepsilon=1.38+0.20\times%s=%s$ V \quad 1A' % (sf(r, 2), sf(r, 2), sf(e, 2)),
  r'$r=\dfrac{1.38-1.20}{0.50-0.20}$ \quad 1M\\$=%s\ \Omega$ \quad 1A\\$\varepsilon=1.38+0.20\times%s=%s$ V \quad 1A' % (sf(r, 2), sf(r, 2), sf(e, 2)))

e, V, I = 3.0, 2.4, 0.30
s(VI, 2, 3, 3, r'一個電動勢為 3.0 V 的電池組接上一個可變電阻器。理想安培計讀數為 0.30 A，接在電池組兩端的理想伏特計讀數為 2.4 V。求 (i) 可變電阻器的電阻；(ii) 電池組的內阻。',
  r'A battery of e.m.f. 3.0 V is connected to a variable resistor. An ideal ammeter reads 0.30 A and an ideal voltmeter across the battery reads 2.4 V. Find (i) the resistance of the variable resistor; (ii) the internal resistance of the battery.',
  r'(i) $R=\dfrac{2.4}{0.30}=%s\ \Omega$ \quad 1\\(ii) $r=\dfrac{3.0-2.4}{0.30}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % (sf(V / I, 2), sf((e - V) / I, 2)),
  r'(i) $R=\dfrac{2.4}{0.30}=%s\ \Omega$ \quad 1\\(ii) $r=\dfrac{3.0-2.4}{0.30}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % (sf(V / I, 2), sf((e - V) / I, 2)))

e, Iq, Vq = 3.0, 40e-3, 2.2
r = (e - Vq) / Iq
s(VI, 2, 2, 2, r'一顆鈕扣電池的 $V$–$I$ 線圖在 $V$ 軸的截距為 3.0 V。電流為 40 mA 時，端電壓為 2.2 V。求電池的內阻。',
  r'The $V$–$I$ graph of a button cell has a $V$-intercept of 3.0 V. When the current is 40 mA, the terminal voltage is 2.2 V. Find the internal resistance of the cell.',
  r'$r=\dfrac{3.0-2.2}{40\times10^{-3}}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2),
  r'$r=\dfrac{3.0-2.2}{40\times10^{-3}}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(r, 2))

E3, R3 = 4.5, 1.8
s(VI, 2, 2, 2, r'三個相同的電池串聯成電池組。電池組的 $V$–$I$ 線圖在 $V$ 軸的截距為 4.5 V，斜率為 $-1.8$ V A$^{-1}$。求每個電池的電動勢和內阻。',
  r'Three identical cells are connected in series to form a battery. The $V$–$I$ graph of the battery has a $V$-intercept of 4.5 V and a gradient of $-1.8$ V A$^{-1}$. Find the e.m.f. and internal resistance of each cell.',
  r'$\varepsilon_1=\dfrac{4.5}{3}=%s$ V \quad 1\\$r_1=\dfrac{1.8}{3}=%s\ \Omega$ \quad 1' % (sf(E3 / 3, 2), sf(R3 / 3, 2)),
  r'$\varepsilon_1=\dfrac{4.5}{3}=%s$ V \quad 1\\$r_1=\dfrac{1.8}{3}=%s\ \Omega$ \quad 1' % (sf(E3 / 3, 2), sf(R3 / 3, 2)))

e, r, I = 6.0, 1.5, 1.6
V = e - I * r
s(VI, 2, 2, 2, r'由 $V$–$I$ 線圖得知，一個電池組的電動勢為 6.0 V，內阻為 1.5 $\Omega$。求電池組輸出 1.6 A 電流時供給外電路的功率。',
  r'From its $V$–$I$ graph, a battery has an e.m.f. of 6.0 V and an internal resistance of 1.5 $\Omega$. Find the power delivered to the external circuit when the battery delivers 1.6 A.',
  r'$V=6.0-1.6\times1.5=%s$ V \quad 1M\\$P=VI=%s\times1.6=%s$ W \quad 1A' % (sf(V, 2), sf(V, 2), sf(V * I, 2)),
  r'$V=6.0-1.6\times1.5=%s$ V \quad 1M\\$P=VI=%s\times1.6=%s$ W \quad 1A' % (sf(V, 2), sf(V, 2), sf(V * I, 2)))

R1, V1, R2, V2 = 4.0, 2.0, 10.0, 2.5
I1, I2 = V1 / R1, V2 / R2
r = (V2 - V1) / (I1 - I2)
e = V1 + I1 * r
s(VI, 2, 3, 3, r'一個電池組接上一個電阻箱，理想伏特計接在電池組兩端。電阻箱調至 4.0 $\Omega$ 時，伏特計讀數為 2.0 V；調至 10.0 $\Omega$ 時，讀數為 2.5 V。求電池組的內阻和電動勢。',
  r'A battery is connected to a resistance box with an ideal voltmeter across the battery. With the box at 4.0 $\Omega$ the voltmeter reads 2.0 V; at 10.0 $\Omega$ it reads 2.5 V. Find the internal resistance and e.m.f. of the battery.',
  r'$I_1=\dfrac{2.0}{4.0}=%s$ A，$I_2=\dfrac{2.5}{10.0}=%s$ A \quad 1M\\$r=\dfrac{2.5-2.0}{%s-%s}=%s\ \Omega$ \quad 1A\\$\varepsilon=2.0+%s\times%s=%s$ V \quad 1A' % (sf(I1, 2), sf(I2, 2), sf(I1, 2), sf(I2, 2), sf(r, 2), sf(I1, 2), sf(r, 2), sf(e, 2)),
  r'$I_1=\dfrac{2.0}{4.0}=%s$ A, $I_2=\dfrac{2.5}{10.0}=%s$ A \quad 1M\\$r=\dfrac{2.5-2.0}{%s-%s}=%s\ \Omega$ \quad 1A\\$\varepsilon=2.0+%s\times%s=%s$ V \quad 1A' % (sf(I1, 2), sf(I2, 2), sf(I1, 2), sf(I2, 2), sf(r, 2), sf(I1, 2), sf(r, 2), sf(e, 2)))

e, r = 1.60, 0.40
s(VI, 2, 2, 2, r'下圖是一個電池的 $V$–$I$ 線圖，$V$ 軸由 1.0 V 開始。求電池的短路電流（即電池兩端以電阻可略去不計的導線連接時的電流）。',
  r'The graph is the $V$–$I$ graph of a cell; the $V$-axis starts at 1.0 V. Find the short-circuit current of the cell (the current when its terminals are joined by a wire of negligible resistance).',
  r'$\varepsilon=1.60$ V，$r=\dfrac{1.60-1.40}{0.50}=%s\ \Omega$ \quad 1M\\$I=\dfrac{\varepsilon}{r}=%s$ A \quad 1A' % (sf(r, 2), sf(e / r, 2)),
  r'$\varepsilon=1.60$ V, $r=\dfrac{1.60-1.40}{0.50}=%s\ \Omega$ \quad 1M\\$I=\dfrac{\varepsilon}{r}=%s$ A \quad 1A' % (sf(r, 2), sf(e / r, 2)),
  fig=gr(0, 1.0, 0.1, 1.0, 1.7, 0.1, XI, YV, [([(0, e), (1.0, e - r)], TK)], d=0.6, xevery=2))

R0, k, e = 3.0, 3.5, 1.5
s(VI, 3, 2, 2, r'一名學生把一個 3.0 $\Omega$ 的保護電阻器與電池串聯，並把伏特計接在「電池 + 保護電阻器」兩端。所得 $V$–$I$ 線圖在 $V$ 軸的截距為 1.5 V，斜率為 $-3.5$ V A$^{-1}$。求電池的電動勢和內阻。',
  r'A student connects a 3.0 $\Omega$ protective resistor in series with a cell and connects the voltmeter across ‘cell + protective resistor’. The $V$–$I$ graph obtained has a $V$-intercept of 1.5 V and a gradient of $-3.5$ V A$^{-1}$. Find the e.m.f. and internal resistance of the cell.',
  r'$\varepsilon=1.5$ V \quad 1\\$r+3.0=3.5$ ⇒ $r=%s\ \Omega$ \quad 1' % sf(k - R0, 2),
  r'$\varepsilon=1.5$ V \quad 1\\$r+3.0=3.5$ ⇒ $r=%s\ \Omega$ \quad 1' % sf(k - R0, 2))

RA, k = 0.20, 1.4
s(VI, 3, 2, 2, r'在量度電池內阻的實驗中，理想伏特計只接在可變電阻器兩端，而電阻為 0.20 $\Omega$ 的安培計在伏特計所量的部分之外（開關和導線的電阻可略去）。所得 $V$–$I$ 線圖的斜率為 $-1.4$ V A$^{-1}$。求電池的內阻。',
  r'In an experiment to measure the internal resistance of a cell, the ideal voltmeter is connected across the variable resistor only, and the ammeter of resistance 0.20 $\Omega$ is outside the section measured by the voltmeter (the switch and wires have negligible resistance). The gradient of the $V$–$I$ graph is $-1.4$ V A$^{-1}$. Find the internal resistance of the cell.',
  r'斜率的大小 $=r+R_{\mathrm{A}}$ \quad 1M\\$r=1.4-0.20=%s\ \Omega$ \quad 1A' % sf(k - RA, 2),
  r'Gradient magnitude $=r+R_{\mathrm{A}}$ \quad 1M\\$r=1.4-0.20=%s\ \Omega$ \quad 1A' % sf(k - RA, 2))

# =====================================================================
# S：電動勢與內阻（7 題）
# =====================================================================
e, r, R = 1.5, 0.50, 2.5
I = e / (R + r)
s(EM, 1, 2, 2, r'一個電動勢為 1.5 V、內阻為 0.50 $\Omega$ 的電池接上一個 2.5 $\Omega$ 的電阻器。求電流及電池的端電壓。',
  r'A cell of e.m.f. 1.5 V and internal resistance 0.50 $\Omega$ is connected to a 2.5 $\Omega$ resistor. Find the current and the terminal voltage of the cell.',
  r'$I=\dfrac{1.5}{2.5+0.50}=%s$ A \quad 1\\$V=IR=%s\times2.5=%s$ V \quad 1' % (sf(I, 2), sf(I, 2), sf(I * R, 2)),
  r'$I=\dfrac{1.5}{2.5+0.50}=%s$ A \quad 1\\$V=IR=%s\times2.5=%s$ V \quad 1' % (sf(I, 2), sf(I, 2), sf(I * R, 2)))

n, e1, r1, R = 2, 1.5, 0.30, 5.4
I = n * e1 / (R + n * r1)
s(EM, 1, 2, 2, r'兩個相同的電池串聯，每個的電動勢為 1.5 V，內阻為 0.30 $\Omega$。電池組接上一個 5.4 $\Omega$ 電阻器。求電流。',
  r'Two identical cells, each of e.m.f. 1.5 V and internal resistance 0.30 $\Omega$, are connected in series to a 5.4 $\Omega$ resistor. Find the current.',
  r'$\varepsilon=3.0$ V，$r=0.60\ \Omega$ \quad 1M\\$I=\dfrac{3.0}{5.4+0.60}=%s$ A \quad 1A' % sf(I, 2),
  r'$\varepsilon=3.0$ V, $r=0.60\ \Omega$ \quad 1M\\$I=\dfrac{3.0}{5.4+0.60}=%s$ A \quad 1A' % sf(I, 2))

e, r, I, t = 9.0, 1.2, 0.50, 120
s(EM, 2, 2, 2, r'一個電動勢為 9.0 V、內阻為 1.2 $\Omega$ 的電池組輸出 0.50 A 的穩定電流。求在 2.0 分鐘內電池組內阻產生的熱。',
  r'A battery of e.m.f. 9.0 V and internal resistance 1.2 $\Omega$ delivers a steady current of 0.50 A. Find the heat produced in the internal resistance in 2.0 minutes.',
  r'$E=I^2rt=0.50^2\times1.2\times120$ \quad 1M\\$=%s$ J \quad 1A' % sf(I * I * r * t, 2),
  r'$E=I^2rt=0.50^2\times1.2\times120$ \quad 1M\\$=%s$ J \quad 1A' % sf(I * I * r * t, 2))

e, VL, IL = 4.5, 3.8, 0.25
s(EM, 2, 2, 2, r'一盞標示「3.8 V, 0.25 A」的燈泡直接接到一個電動勢為 4.5 V 的電池組，燈泡剛好正常發光。求電池組的內阻。',
  r'A lamp marked ‘3.8 V, 0.25 A’ is connected directly to a battery of e.m.f. 4.5 V and lights up exactly normally. Find the internal resistance of the battery.',
  r'$r=\dfrac{\varepsilon-V}{I}=\dfrac{4.5-3.8}{0.25}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf((e - VL) / IL, 2),
  r'$r=\dfrac{\varepsilon-V}{I}=\dfrac{4.5-3.8}{0.25}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf((e - VL) / IL, 2))

e1, r1, n, R = 1.5, 1.2, 3, 2.6
I = e1 / (R + r1 / n)
s(EM, 2, 2, 2, r'三個相同的電池並聯，每個的電動勢為 1.5 V，內阻為 1.2 $\Omega$。這組合接上一個 2.6 $\Omega$ 電阻器。求電流。',
  r'Three identical cells, each of e.m.f. 1.5 V and internal resistance 1.2 $\Omega$, are connected in parallel. The combination is connected to a 2.6 $\Omega$ resistor. Find the current.',
  r'$\varepsilon=1.5$ V，$r=\dfrac{1.2}{3}=0.40\ \Omega$ \quad 1M\\$I=\dfrac{1.5}{2.6+0.40}=%s$ A \quad 1A' % sf(I, 2),
  r'$\varepsilon=1.5$ V, $r=\dfrac{1.2}{3}=0.40\ \Omega$ \quad 1M\\$I=\dfrac{1.5}{2.6+0.40}=%s$ A \quad 1A' % sf(I, 2))

e, I, V = 12.0, 3.0, 11.1
r = (e - V) / I
s(EM, 2, 2, 2, r'一個電動勢為 12.0 V 的電池組輸出 3.0 A 的電流時，端電壓為 11.1 V。求電池組的內阻，及此時內阻消耗的功率。',
  r'When a battery of e.m.f. 12.0 V delivers 3.0 A, its terminal voltage is 11.1 V. Find the internal resistance of the battery and the power dissipated in it at this moment.',
  r'$r=\dfrac{12.0-11.1}{3.0}=%s\ \Omega$ \quad 1\\$P=I^2r=3.0^2\times%s=%s$ W \quad 1' % (sf(r, 2), sf(r, 2), sf(I * I * r, 2)),
  r'$r=\dfrac{12.0-11.1}{3.0}=%s\ \Omega$ \quad 1\\$P=I^2r=3.0^2\times%s=%s$ W \quad 1' % (sf(r, 2), sf(r, 2), sf(I * I * r, 2)))

R1, I1, R2, I2 = 1.0, 1.2, 4.0, 0.40
r = (I2 * R2 - I1 * R1) / (I1 - I2)
e = I1 * (R1 + r)
s(EM, 3, 3, 3, r'一個電池組接上 1.0 $\Omega$ 電阻器時，電流為 1.2 A；接上 4.0 $\Omega$ 電阻器時，電流為 0.40 A。求電池組的電動勢和內阻。',
  r'A battery delivers 1.2 A to a 1.0 $\Omega$ resistor and 0.40 A to a 4.0 $\Omega$ resistor. Find the e.m.f. and internal resistance of the battery.',
  r'$\varepsilon=1.2(1.0+r)=0.40(4.0+r)$ \quad 1M\\$1.2+1.2r=1.6+0.40r$ ⇒ $r=%s\ \Omega$ \quad 1A\\$\varepsilon=%s$ V \quad 1A' % (sf(r, 2), sf(e, 2)),
  r'$\varepsilon=1.2(1.0+r)=0.40(4.0+r)$ \quad 1M\\$1.2+1.2r=1.6+0.40r$ ⇒ $r=%s\ \Omega$ \quad 1A\\$\varepsilon=%s$ V \quad 1A' % (sf(r, 2), sf(e, 2)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    assert kinds == Counter({('vi', 'MC'): 33, ('vi', 'SQ'): 20, ('vi', 'S'): 13,
                             ('emf', 'MC'): 17, ('emf', 'SQ'): 10, ('emf', 'S'): 7}), kinds
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh']
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    dc = Counter(q['diff'] for q in Q)
    assert abs(dc[1] - 30) <= 3 and abs(dc[2] - 50) <= 4 and abs(dc[3] - 20) <= 3, dc
    ac = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ac.values()) - min(ac.values()) <= 3, ac
    return dc, ac


_DC, _AC = _selfcheck()
if __name__ == '__main__':
    print(len(Q), dict(_DC), dict(_AC))
