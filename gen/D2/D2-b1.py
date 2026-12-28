# D2 新題（批次 D2-b1）：電流與電荷、電壓與能量
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb

TOPICS = {
    'current': {'zh': '電流與電荷', 'en': 'Current and charge'},
    'voltage': {'zh': '電壓與能量', 'en': 'Voltage and energy'},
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


def sci(x, n=3):
    """科學記數 a\\times10^{b}（不含 $），尾數用四捨五入。"""
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def S(x, n=2):
    return '$' + sci(x, n) + '$'


EC = 1.60e-19
EZ = r'（電子電荷的量值 $e=1.60\times10^{-19}$ C）'
EN = r'(Magnitude of the charge of an electron $e=1.60\times10^{-19}$ C)'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'


def W(*pts):
    return r'\draw ' + ' -- '.join('(%g,%g)' % p for p in pts) + ';'


def dot(x, y):
    return r'\fill (%g,%g) circle (1.5pt);' % (x, y)


def el(x1, y1, x2, y2, kind, lab=None, below=False):
    k = {'R': 'R', 'L': 'lamp', 'S': 'nos', 'A': 'rmeter,t=A', 'V': 'rmeter,t=V', 'B': 'battery1'}[kind]
    if lab:
        k += ',%s={%s}' % ('l_' if below else 'l', lab)
    return r'\draw (%g,%g) to[%s] (%g,%g);' % (x1, y1, k, x2, y2)


def plus_minus(x1, x2, y):
    """battery1 由 x1 畫到 x2：長板（正極）在 x1 一邊。"""
    m = (x1 + x2) / 2
    return r'\node at (%g,%g) {$+$}; \node at (%g,%g) {$-$};' % (m - 0.45, y + 0.42, m + 0.45, y + 0.42)


LAB = {
    'zh': {'e': '電子移動方向', 'sol': '溶液', 'pos': '正離子', 'neg': '負離子', 'water': '水',
           'heater': '浸沒式電熱器', 'thermo': '溫度計', 'supply': '12 V 直流電源', 'elec': '電極',
           'X': 'X', 'Y': 'Y'},
    'en': {'e': 'direction of electron motion', 'sol': 'solution', 'pos': 'positive ions', 'neg': 'negative ions',
           'water': 'water', 'heater': 'immersion heater', 'thermo': 'thermometer', 'supply': '12 V d.c. supply',
           'elec': 'electrode', 'X': 'X', 'Y': 'Y'},
}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def c_series2A(L):
    """電池、開關在上；A1 在左、A2 在右；L1、L2 在下。"""
    b = PIC + el(0, 2.6, 2.6, 2.6, 'B') + plus_minus(0, 2.6, 2.6) + el(2.6, 2.6, 5, 2.6, 'S', 'S')
    b += el(0, 2.6, 0, 0, 'A', r'A$_1$', below=True) + el(5, 2.6, 5, 0, 'A', r'A$_2$')
    b += el(0, 0, 2.5, 0, 'L', r'L$_1$', below=True) + el(2.5, 0, 5, 0, 'L', r'L$_2$', below=True)
    return b + END


def c_par(L, main='A', b1=r'A$_1$', b2=None, l1=r'L$_1$', l2=r'L$_2$', kind='L'):
    """主線安培計在左；兩條並聯支路。"""
    b = PIC + el(0, 3.0, 6, 3.0, 'B') + plus_minus(0, 6, 3.0)
    if main:
        b += el(0, 3.0, 0, 1.0, 'A', main, below=True)
    else:
        b += W((0, 3.0), (0, 1.0))
    b += W((0, 1.0), (1.2, 1.0)) + W((1.2, 1.7), (1.2, 0.3)) + W((4.8, 1.7), (4.8, 0.3)) + W((4.8, 1.0), (6, 1.0), (6, 3.0))
    b += el(1.2, 1.7, 3.0, 1.7, kind, l1)
    b += (el(3.0, 1.7, 4.8, 1.7, 'A', b1) if b1 else W((3.0, 1.7), (4.8, 1.7)))
    b += el(1.2, 0.3, 3.0, 0.3, kind, l2, below=True)
    b += (el(3.0, 0.3, 4.8, 0.3, 'A', b2, below=True) if b2 else W((3.0, 0.3), (4.8, 0.3)))
    b += dot(1.2, 1.0) + dot(4.8, 1.0)
    return b + END


def c_par3(L, labs=('X', 'Y', 'Z')):
    """三條並聯支路（電阻器 X、Y、Z），主線安培計。"""
    b = PIC + el(0, 3.6, 6, 3.6, 'B') + plus_minus(0, 6, 3.6)
    b += el(0, 3.6, 0, 1.2, 'A', 'A', below=True)
    b += W((0, 1.2), (1.4, 1.2)) + W((1.4, 2.4), (1.4, 0)) + W((4.6, 2.4), (4.6, 0)) + W((4.6, 1.2), (6, 1.2), (6, 3.6))
    for y, lab in zip((2.4, 1.2, 0), labs):
        b += el(1.4, y, 4.6, y, 'R', lab)
    b += dot(1.4, 1.2) + dot(4.6, 1.2)
    return b + END


def c_simple(L, meter=True, pm=True, PQ=False):
    """電池（上）、開關、燈（下）、安培計（右）。"""
    b = PIC + el(0, 2.4, 2.4, 2.4, 'B') + el(2.4, 2.4, 4.6, 2.4, 'S', 'S')
    if pm:
        b += plus_minus(0, 2.4, 2.4)
    b += (el(4.6, 2.4, 4.6, 0, 'A', 'A') if meter else W((4.6, 2.4), (4.6, 0)))
    b += W((0, 2.4), (0, 0)) + el(4.6, 0, 0, 0, 'L', 'L')
    if PQ:
        b += dot(0, 1.2) + r'\node[left] at (0,1.2) {P};' + dot(3.7, 0) + r'\node[below] at (3.7,0) {Q};'
    return b + END


def c_series_V(L, labs=(r'L', r'R'), kinds=('L', 'R'), vm=r'V$_1$'):
    """電池在上；下面元件 1、元件 2 串聯；伏特計跨元件 1。"""
    b = PIC + el(0, 2.4, 5.6, 2.4, 'B') + plus_minus(0, 5.6, 2.4)
    b += W((0, 2.4), (0, 0)) + W((5.6, 2.4), (5.6, 0))
    b += el(0, 0, 2.8, 0, kinds[0], labs[0]) + el(2.8, 0, 5.6, 0, kinds[1], labs[1])
    b += W((0.25, 0), (0.25, -1.1)) + el(0.25, -1.1, 2.55, -1.1, 'V', vm, below=True) + W((2.55, -1.1), (2.55, 0))
    b += dot(0.25, 0) + dot(2.55, 0)
    return b + END


def c_mixed(L):
    """L1、L2 並聯（L1 支路有 A1），再與 L3 串聯；主線 A；伏特計跨 L3。"""
    b = PIC + el(0, 3.0, 7, 3.0, 'B') + plus_minus(0, 7, 3.0)
    b += el(0, 3.0, 0, 1.0, 'A', 'A', below=True)
    b += W((0, 1.0), (0.9, 1.0)) + W((0.9, 1.7), (0.9, 0.3)) + W((3.9, 1.7), (3.9, 0.3))
    b += el(0.9, 1.7, 2.4, 1.7, 'L', r'L$_1$') + el(2.4, 1.7, 3.9, 1.7, 'A', r'A$_1$')
    b += el(0.9, 0.3, 3.9, 0.3, 'L', r'L$_2$', below=True)
    b += el(3.9, 1.0, 7, 1.0, 'L', r'L$_3$') + W((7, 1.0), (7, 3.0))
    b += W((4.4, 1.0), (4.4, -0.4)) + el(4.4, -0.4, 6.6, -0.4, 'V', 'V', below=True) + W((6.6, -0.4), (6.6, 1.0))
    b += dot(0.9, 1.0) + dot(3.9, 1.0) + dot(4.4, 1.0) + dot(6.6, 1.0)
    return b + END


def graph(L, xmax, xstep, ymax, ystep, xl, yl, segs, d=0.9, xf=None, yf=None, extra='', yticks=True):
    """方格線圖（正方形格）。segs：每項為點列 [(x, y), ...]（數據單位）。"""
    nx, ny = round(xmax / xstep), round(ymax / ystep)
    Wd, H = nx * d, ny * d
    sx, sy = d / xstep, d / ystep
    xf = xf or (lambda v: ('%g' % v))
    yf = yf or (lambda v: ('%g' % v))
    b = PIC + r'\draw[gray!30,very thin,step=%g] (0,0) grid (%g,%g);' % (d / 2, Wd, H)
    b += r'\draw[gray!65,thin,step=%g] (0,0) grid (%g,%g);' % (d, Wd, H)
    b += r'\draw[%s] (0,0) -- (%g,0) node[right] {%s};' % (AR, Wd + 0.45, xl)
    b += r'\draw[%s] (0,0) -- (0,%g) node[above] {%s};' % (AR, H + 0.45, yl)
    for i in range(nx + 1):
        b += r'\node[below,font=\footnotesize] at (%g,0) {%s};' % (i * d, xf(i * xstep))
    if yticks:
        for j in range(1, ny + 1):
            b += r'\node[left,font=\footnotesize] at (0,%g) {%s};' % (j * d, yf(j * ystep))
    for pts in segs:
        b += r'\draw[very thick] ' + ' -- '.join('(%.4f,%.4f)' % (x * sx, y * sy) for x, y in pts) + ';'
    b += extra.replace('SX', '%g' % sx).replace('SY', '%g' % sy) if extra else ''
    return b + END


def table(L, rows, cw=1.3, hw=2.0):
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
    return {'fig_zh': table('zh', [(r[0][0], r[1]) for r in rows], cw, hw),
            'fig_en': table('en', [(r[0][1], r[1]) for r in rows], cw, hw)}


def electron(x, y):
    return r'\draw[fill=white] (%g,%g) circle (0.13); \node[font=\scriptsize] at (%g,%g) {$-$};' % (x, y, x, y + 0.01)


def ion(x, y, s):
    return r'\draw[fill=white] (%g,%g) circle (0.15); \node[font=\scriptsize] at (%g,%g) {$%s$};' % (x, y, x, y + 0.01, s)


def wirefig(L, left=True):
    """一段金屬導線，內有自由電子；虛線截面 S；箭咀表示電子移動方向。"""
    b = PIC + r'\draw[fill=gray!10] (0,0) rectangle (7,1.0); \draw[fill=gray!25] (7,0.5) ellipse (0.18 and 0.5);'
    b += r'\draw (0,0.5) ellipse (0.18 and 0.5);'
    for x, y in [(0.8, 0.3), (1.6, 0.7), (2.4, 0.35), (3.0, 0.72), (4.2, 0.3), (4.9, 0.68), (5.7, 0.32), (6.4, 0.7)]:
        b += electron(x, y)
    b += r'\draw[dashed,thick] (3.6,-0.35) -- (3.6,1.35); \node[below] at (3.6,-0.35) {S};'
    if left:
        b += r'\draw[thick,%s] (5.0,1.55) -- (2.2,1.55);' % AR
    else:
        b += r'\draw[thick,%s] (2.2,1.55) -- (5.0,1.55);' % AR
    b += r'\node[above] at (3.6,1.6) {%s};' % LAB[L]['e']
    return b + END


def tubefig(L, npos=True):
    """電解質溶液管：正離子向右、負離子向左；截面 X。"""
    t = LAB[L]
    b = PIC + r'\draw[fill=gray!10] (0,0) rectangle (7.4,1.6); \node[above left] at (7.4,1.6) {%s};' % t['sol']
    for x, y in [(0.8, 1.15), (2.3, 1.2), (4.9, 1.15), (6.3, 1.2)]:
        b += ion(x, y, '+') + r'\draw[thick,%s] (%g,%g) -- (%g,%g);' % (AR, x + 0.2, y, x + 0.85, y)
    for x, y in [(1.5, 0.45), (3.0, 0.4), (5.6, 0.45), (6.9, 0.4)]:
        b += ion(x, y, '-') + r'\draw[thick,%s] (%g,%g) -- (%g,%g);' % (AR, x - 0.2, y, x - 0.85, y)
    b += r'\draw[dashed,thick] (3.9,-0.3) -- (3.9,1.9); \node[below] at (3.9,-0.3) {X};'
    b += r'\node[right,font=\footnotesize] at (7.5,1.2) {%s}; \node[right,font=\footnotesize] at (7.5,0.4) {%s};' % (t['pos'], t['neg'])
    return b + END


def beakerfig(L):
    """電解：燒杯、兩電極 X（接正極）、Y（接負極），上方電池及安培計。"""
    t = LAB[L]
    b = PIC + r'\fill[gray!12] (0,0) rectangle (4.4,2.3); \draw[thick] (0,3.0) -- (0,0) -- (4.4,0) -- (4.4,3.0);'
    b += r'\draw[fill=gray!45] (0.85,0.5) rectangle (1.15,3.3); \draw[fill=gray!45] (3.25,0.5) rectangle (3.55,3.3);'
    b += r'\node[left] at (0.85,2.85) {X}; \node[right] at (3.55,2.85) {Y};'
    b += W((1.0, 3.3), (1.0, 4.4)) + el(1.0, 4.4, 2.2, 4.4, 'B') + plus_minus(1.0, 2.2, 4.4) + el(2.2, 4.4, 3.4, 4.4, 'A', None) + W((3.4, 4.4), (3.4, 3.3))
    b += r'\node[above] at (2.8,4.62) {A};' if False else ''
    b += ion(1.9, 1.6, '+') + r'\draw[thick,%s] (2.1,1.6) -- (2.8,1.6);' % AR
    b += ion(2.6, 0.8, '-') + r'\draw[thick,%s] (2.4,0.8) -- (1.7,0.8);' % AR
    b += r'\node[below] at (2.2,0) {%s};' % t['sol']
    return b + END


def junctionfig(L, Iin, Ix, Ylab):
    b = PIC + r'\fill (2.5,1.0) circle (2pt); \node[below] at (2.5,0.92) {P};'
    b += W((0, 1.0), (2.5, 1.0)) + W((2.5, 1.0), (4.6, 2.1)) + W((2.5, 1.0), (4.6, -0.1))
    b += r'\draw[thick,%s] (0.8,1.0) -- (1.6,1.0); \node[above] at (1.2,1.05) {%s};' % (AR, Iin)
    b += r'\draw[thick,%s] (3.2,1.37) -- (3.9,1.73); \node[above left] at (3.6,1.55) {%s};' % (AR, Ix)
    b += r'\draw[thick,%s] (3.2,0.63) -- (3.9,0.27); \node[below left] at (3.55,0.4) {%s};' % (AR, Ylab)
    b += r'\node[right] at (4.6,2.1) {X}; \node[right] at (4.6,-0.1) {Y};'
    return b + END


def heaterfig(L):
    t = LAB[L]
    b = PIC + r'\fill[gray!12] (0,0) rectangle (3.4,2.4); \draw[thick] (0,3.0) -- (0,0) -- (3.4,0) -- (3.4,3.0);'
    zz = ' -- '.join('(%.2f,%.2f)' % (0.6 + i * 0.2, 0.45 + (0.25 if i % 2 else 0)) for i in range(9))
    b += r'\draw[very thick] (0.6,3.6) -- (0.6,0.45) -- ' + zz + r' -- (2.2,3.6);'
    b += thermometer(2.85, 0.55, length=3.0, level=0.35)
    b += r'\node[left] at (0,1.2) {%s};' % t['water']
    b += r'\draw (0.6,3.1) -- (-0.4,3.5) node[left] {%s};' % t['heater']
    b += r'\draw (2.95,3.0) -- (4.0,3.4) node[right] {%s};' % t['thermo']
    b += r'\draw (0.6,3.6) -- (0.6,4.2); \draw (2.2,3.6) -- (2.2,4.2); \draw[thick] (-0.1,4.2) rectangle (2.9,4.9);'
    b += r'\fill (0.6,4.2) circle (1.5pt) (2.2,4.2) circle (1.5pt); \node at (1.4,4.55) {%s};' % t['supply']
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
Q = []


def mc(topic, diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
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


def same(z):
    """中英相同的評分文字。"""
    return z


C, V = 'current', 'voltage'

# =====================================================================
# MC：電流與電荷（33 題）
# =====================================================================
# --- 易 ---
I, t = 0.25, 4.0 * 60
q = I * t
mc(C, 1, r'0.25 A 的穩定電流流經一個電動玩具的摩打 4.0 分鐘。在這段時間內，通過摩打的電荷是多少？',
   r'A steady current of 0.25 A flows through the motor of an electric toy for 4.0 minutes. How much charge passes through the motor in this time?',
   sf(q, 2) + ' C', [sf(I * 4.0, 2) + ' C', sf(4.0 / I, 2) + ' C', sf(t / I, 2) + ' C'], 'A',
   r'$Q=It=0.25\times(4.0\times60)=%s$ C。B：時間沒有換算成秒；C：以 $t/I$ 計（時間以分鐘計）；D：以 $t/I$ 計。' % sf(q, 2),
   r'$Q=It=0.25\times(4.0\times60)=%s$ C. B: time not converted to seconds; C: used $t/I$ with $t$ in minutes; D: used $t/I$.' % sf(q, 2))

q, t = 36.0, 1.5 * 60
mc(C, 1, r'在 1.5 分鐘內，有 36 C 的電荷穩定地通過一個電熱器的發熱元件。流經發熱元件的電流是多少？',
   r'In 1.5 minutes, 36 C of charge passes steadily through the heating element of a heater. What is the current in the heating element?',
   sf(q / t, 2) + ' A', [sf(q / 1.5, 2) + ' A', sf(q * 1.5, 2) + ' A', sf(t / q, 2) + ' A'], 'B',
   r'$I=\dfrac{Q}{t}=\dfrac{36}{1.5\times60}=%s$ A。A：時間沒有換算成秒；C：把 $Q$ 乘以 $t$；D：把 $t$ 除以 $Q$。' % sf(q / t, 2),
   r'$I=\dfrac{Q}{t}=\dfrac{36}{1.5\times60}=%s$ A. A: time not converted to seconds; C: multiplied $Q$ by $t$; D: divided $t$ by $Q$.' % sf(q / t, 2))

q = 8.0
N = q / EC
mc(C, 1, r'有 8.0 C 的電荷通過一條導線的某一截面。有多少粒電子通過該截面？' + EZ,
   r'A charge of 8.0 C passes a cross-section of a wire. How many electrons pass the cross-section? ' + EN,
   S(N), [S(q * EC), S(EC / q), S(N / 10)], 'C',
   r'$N=\dfrac{Q}{e}=\dfrac{8.0}{1.60\times10^{-19}}=%s$。A：把 $Q$ 乘以 $e$；B：把 $e$ 除以 $Q$；D：指數計錯。' % sci(N, 2),
   r'$N=\dfrac{Q}{e}=\dfrac{8.0}{1.60\times10^{-19}}=%s$. A: multiplied $Q$ by $e$; B: divided $e$ by $Q$; D: wrong power of ten.' % sci(N, 2))

mc(C, 1, r'一個電池接到一個燈泡。在電池以外的電路中，下列哪一項正確描述慣常電流的方向和電子的流動方向？',
   r'A cell is connected to a light bulb. In the circuit outside the cell, which of the following correctly describes the direction of the conventional current and the direction of flow of electrons?',
   ('慣常電流由正極經燈泡流向負極；電子由負極經燈泡流向正極', 'Conventional current: from the positive terminal through the bulb to the negative terminal; electrons: from the negative terminal through the bulb to the positive terminal'),
   [('慣常電流和電子都由正極經燈泡流向負極', 'Both the conventional current and the electrons go from the positive terminal through the bulb to the negative terminal'),
    ('慣常電流由負極經燈泡流向正極；電子由正極經燈泡流向負極', 'Conventional current: from the negative terminal through the bulb to the positive terminal; electrons: from the positive terminal through the bulb to the negative terminal'),
    ('慣常電流和電子都由負極經燈泡流向正極', 'Both the conventional current and the electrons go from the negative terminal through the bulb to the positive terminal')], 'D',
   r'在外電路中，慣常電流由電池正極流向負極。電子帶負電，流動方向與慣常電流相反，即由負極流向正極。',
   r'In the external circuit, conventional current flows from the positive terminal to the negative terminal. Electrons are negatively charged and move in the opposite direction, i.e. from the negative to the positive terminal.')

mc(C, 1, r'下列哪一項等於 1 A？', r'Which of the following is equal to 1 A?',
   r'1 C s$^{-1}$', [r'1 C s', r'1 J C$^{-1}$', r'1 J s$^{-1}$'], 'A',
   r'$I=\dfrac{Q}{t}$，所以 1 A = 1 C s$^{-1}$。B：把 $Q$ 和 $t$ 相乘；C：是伏特（V）的單位；D：是瓦特（W）的單位。',
   r'$I=\dfrac{Q}{t}$, so 1 A = 1 C s$^{-1}$. B: $Q$ and $t$ multiplied; C: this is the volt (V); D: this is the watt (W).')

I, t = 150e-3, 30
mc(C, 1, r'一個 LED 燈泡的電流為 150 mA。在 30 s 內，有多少電荷通過燈泡？',
   r'The current in an LED bulb is 150 mA. How much charge passes through the bulb in 30 s?',
   sf(I * t, 2) + ' C', [sf(150 * t, 2) + ' C', sf(150 / t, 2) + ' C', sf(t / 150, 2) + ' C'], 'B',
   r'$Q=It=(150\times10^{-3})(30)=%s$ C。A：mA 沒有換算成 A；C、D：把電流與時間相除。' % sf(I * t, 2),
   r'$Q=It=(150\times10^{-3})(30)=%s$ C. A: mA not converted to A; C, D: divided current and time instead of multiplying.' % sf(I * t, 2))

I, q = 0.60, 90.0
mc(C, 1, r'一個燈泡的電流為 0.60 A。要有 90 C 的電荷通過燈泡，需時多久？',
   r'The current in a lamp is 0.60 A. How long does it take for 90 C of charge to pass through the lamp?',
   sf(q / I, 3) + ' s', [sf(q * I, 2) + ' s', sf(q / I / 60, 2) + ' s', S(I / q)[:-1] + '$ s'], 'C',
   r'$t=\dfrac{Q}{I}=\dfrac{90}{0.60}=%s$ s。A：把 $Q$ 乘以 $I$；B：答案 2.5 是以分鐘計，卻寫成秒；D：把 $I$ 除以 $Q$。' % sf(q / I, 3),
   r'$t=\dfrac{Q}{I}=\dfrac{90}{0.60}=%s$ s. A: multiplied $Q$ by $I$; B: 2.5 is the time in minutes, not seconds; D: divided $I$ by $Q$.' % sf(q / I, 3))

mc(C, 1, r'在下圖的電路中，兩個燈泡 L$_1$ 和 L$_2$ 串聯接到電池。開關 S 閉合後，安培計 A$_1$ 的讀數為 0.30 A。安培計 A$_2$ 的讀數是多少？',
   r'In the circuit shown, two lamps L$_1$ and L$_2$ are connected in series to a cell. After switch S is closed, ammeter A$_1$ reads 0.30 A. What is the reading of ammeter A$_2$?',
   '0.30 A', ['0.15 A', '0.60 A', '0 A'], 'D',
   r'串聯電路只有一條路徑，電荷不會在燈泡中被消耗，所以電路中各點的電流相同，A$_2$ 的讀數也是 0.30 A。A：誤以為每個燈泡「用掉」一半電流；B：誤把電流相加；C：誤以為電流在燈泡中用盡。',
   r'A series circuit has only one path and charge is not used up in the lamps, so the current is the same at every point: A$_2$ also reads 0.30 A. A: wrongly thinks each lamp uses up half the current; B: wrongly adds the currents; C: wrongly thinks the current is used up in the lamps.',
   **figs(c_series2A))

mc(C, 1, r'下列哪些有關電流的敘述是正確的？\\(1) 電流是電荷流動的速率。\\(2) 金屬導線中的電流是由自由電子的移動形成的。\\(3) 在電池以外的電路中，電子由電池的正極流向負極。',
   r'Which of the following statements about electric current are correct?\\(1) Current is the rate of flow of charge.\\(2) The current in a metal wire is due to the movement of free electrons.\\(3) In the circuit outside a cell, electrons flow from the positive terminal to the negative terminal of the cell.',
   st('12'), [st('1'), st('13'), st('123')], 'B',
   r'(1) 正確：$I=\dfrac{Q}{t}$。(2) 正確：金屬中的電荷載體是自由電子。(3) 錯誤：電子帶負電，在外電路中由負極流向正極（與慣常電流方向相反）。',
   r'(1) Correct: $I=\dfrac{Q}{t}$. (2) Correct: the charge carriers in a metal are free electrons. (3) Wrong: electrons are negative and flow from the negative to the positive terminal in the external circuit (opposite to the conventional current).')

N = 2.5e20
mc(C, 1, r'在某段時間內，有 $2.5\times10^{20}$ 粒電子通過一個電熱水壺的發熱元件。這些電子所帶電荷的總量值是多少？' + EZ,
   r'In a certain time, $2.5\times10^{20}$ electrons pass through the heating element of an electric kettle. What is the total magnitude of the charge carried by these electrons? ' + EN,
   sf(N * EC, 2) + ' C', [sf(N * EC / 10, 2) + ' C', S(N / EC)[:-1] + '$ C', S(EC / N)[:-1] + '$ C'], 'A',
   r'$Q=Ne=(2.5\times10^{20})(1.60\times10^{-19})=%s$ C。B：指數計錯；C：把 $N$ 除以 $e$；D：把 $e$ 除以 $N$。' % sf(N * EC, 2),
   r'$Q=Ne=(2.5\times10^{20})(1.60\times10^{-19})=%s$ C. B: wrong power of ten; C: divided $N$ by $e$; D: divided $e$ by $N$.' % sf(N * EC, 2))

# --- 中 ---
I = 2.4e-3
n = I / EC
mc(C, 2, r'一部計數機的電路中電流為 2.4 mA。每秒有多少粒電子通過電路的某一截面？' + EZ,
   r'The current in the circuit of a calculator is 2.4 mA. How many electrons pass a cross-section of the circuit per second? ' + EN,
   S(n), [S(2.4 / EC), S(I * EC), S(n / 1000)], 'C',
   r'每秒通過的電荷 $=2.4\times10^{-3}$ C，$N=\dfrac{2.4\times10^{-3}}{1.60\times10^{-19}}=%s$。A：mA 沒有換算成 A；B：把電流乘以 $e$；D：把 mA 換算錯（乘以 $10^{-6}$）。' % sci(n, 2),
   r'Charge per second $=2.4\times10^{-3}$ C, $N=\dfrac{2.4\times10^{-3}}{1.60\times10^{-19}}=%s$. A: mA not converted to A; B: multiplied the current by $e$; D: wrong conversion of mA ($\times10^{-6}$).' % sci(n, 2))

q2 = 0.5 * 30 * 0.6 + 20 * 0.6
mc(C, 2, r'下圖顯示流經一個電器的電流 $I$ 隨時間 $t$ 的變化。在 $t=0$ 至 $t=50$ s 內，通過電器的電荷是多少？',
   r'The graph shows how the current $I$ in an appliance varies with time $t$. How much charge passes through the appliance from $t=0$ to $t=50$ s?',
   sf(q2, 2) + ' C', [sf(0.6 * 50, 2) + ' C', sf(0.3 * 50, 2) + ' C', sf(0.6 * 20, 2) + ' C'], 'D',
   r'電荷 = $I$–$t$ 線圖下的面積 $=\dfrac{1}{2}(30)(0.60)+(20)(0.60)=9+12=%s$ C。A：以 0.60 A 乘以整段 50 s；B：以平均 0.30 A 乘以 50 s；C：只計算了電流不變的部分。' % sf(q2, 2),
   r'Charge = area under the $I$–$t$ graph $=\dfrac{1}{2}(30)(0.60)+(20)(0.60)=9+12=%s$ C. A: 0.60 A times the whole 50 s; B: 0.30 A times 50 s; C: only the constant-current part counted.' % sf(q2, 2),
   **figs(graph, 60, 10, 0.8, 0.2, r'$t$ / s', r'$I$ / A', [[(0, 0), (30, 0.6), (50, 0.6), (50, 0)]], yf=lambda v: '%.1f' % v))

mc(C, 2, r'一個盛有電解質溶液的電解槽接到電池。在 5.0 s 內，正離子把 3.0 C 的電荷帶往陰極，同時負離子把 2.0 C 的電荷帶往陽極。溶液中的電流是多少？',
   r'An electrolytic cell containing an electrolyte solution is connected to a battery. In 5.0 s, positive ions carry 3.0 C of charge towards the cathode while negative ions carry 2.0 C of charge towards the anode. What is the current in the solution?',
   '1.0 A', ['0.20 A', '0.60 A', '25 A'], 'A',
   r'正電荷向一方移動與負電荷向相反方向移動，產生的電流方向相同，所以電流 $=\dfrac{3.0+2.0}{5.0}=1.0$ A。B：把兩者相減；C：只計正離子；D：把電荷乘以時間。',
   r'Positive charge moving one way and negative charge moving the opposite way give current in the same direction, so $I=\dfrac{3.0+2.0}{5.0}=1.0$ A. B: subtracted the two charges; C: counted only the positive ions; D: multiplied charge by time.')

n = 3.0e15
I = n * EC
mc(C, 2, r'在一支電子管中，每秒有 $3.0\times10^{15}$ 粒電子打在螢光屏上。電子束的電流是多少？' + EZ,
   r'In an electron tube, $3.0\times10^{15}$ electrons hit the fluorescent screen every second. What is the current of the electron beam? ' + EN,
   sf(I * 1e3, 2) + ' mA', [sf(I * 1e5, 2) + ' mA', sf(I * 1e4, 2) + ' mA', sf(I * 1e2, 2) + " mA"], 'B',
   r'$I=\dfrac{Ne}{t}=(3.0\times10^{15})(1.60\times10^{-19})=4.8\times10^{-4}$ A $=%s$ mA。A、C、D：換算 mA 時計錯 10 的冪。' % sf(I * 1e3, 2),
   r'$I=\dfrac{Ne}{t}=(3.0\times10^{15})(1.60\times10^{-19})=4.8\times10^{-4}$ A $=%s$ mA. A, C, D: wrong power of ten when converting to mA.' % sf(I * 1e3, 2))

N, t = 2.0e19, 4.0
I = N * EC / t
mc(C, 2, r'下圖顯示一段金屬導線，箭咀表示導線中電子的移動方向。在 4.0 s 內，有 $2.0\times10^{19}$ 粒電子通過截面 S。導線中慣常電流的方向和量值是甚麼？' + EZ,
   r'The figure shows part of a metal wire. The arrow shows the direction of motion of the electrons in the wire. In 4.0 s, $2.0\times10^{19}$ electrons pass the cross-section S. What are the direction and magnitude of the conventional current in the wire? ' + EN,
   ('向右，%s A' % sf(I, 2), 'to the right, %s A' % sf(I, 2)),
   [('向左，%s A' % sf(I, 2), 'to the left, %s A' % sf(I, 2)), ('向左，%s A' % sf(I * t, 2), 'to the left, %s A' % sf(I * t, 2)),
    ('向右，%s A' % sf(I * t, 2), 'to the right, %s A' % sf(I * t, 2))], 'C',
   r'$Q=Ne=(2.0\times10^{19})(1.60\times10^{-19})=3.2$ C，$I=\dfrac{3.2}{4.0}=%s$ A。電子向左移動，慣常電流方向與電子相反，所以向右。B、D：沒有除以時間；A、B：方向錯。' % sf(I, 2),
   r'$Q=Ne=(2.0\times10^{19})(1.60\times10^{-19})=3.2$ C, $I=\dfrac{3.2}{4.0}=%s$ A. Electrons move to the left, so the conventional current is to the right. B, D: not divided by time; A, B: wrong direction.' % sf(I, 2),
   **figs(wirefig, left=True))

Iin, Ix = 1.2, 0.45
mc(C, 2, r'下圖顯示電路中的一個接點 P。1.2 A 的電流流入 P，其中 0.45 A 流入支路 X，其餘流入支路 Y。在 10 s 內，有多少電荷通過支路 Y？',
   r'The figure shows a junction P in a circuit. A current of 1.2 A flows into P; 0.45 A of it goes into branch X and the rest goes into branch Y. How much charge passes through branch Y in 10 s?',
   sf((Iin - Ix) * 10, 2) + ' C', [sf((Iin + Ix) * 10, 3) + ' C', sf(Ix * 10, 2) + ' C', sf(Iin * 10, 2) + ' C'], 'A',
   r'電荷守恆：流入 P 的電流等於流出的電流，$I_Y=1.2-0.45=0.75$ A；$Q=I_Yt=0.75\times10=%s$ C。B：把電流相加；C：用了支路 X 的電流；D：用了總電流。' % sf((Iin - Ix) * 10, 2),
   r'Charge is conserved: current into P equals current out, so $I_Y=1.2-0.45=0.75$ A; $Q=I_Yt=0.75\times10=%s$ C. B: added the currents; C: used the current in branch X; D: used the total current.' % sf((Iin - Ix) * 10, 2),
   fig_zh=junctionfig('zh', '1.2 A', '0.45 A', '?'), fig_en=junctionfig('en', '1.2 A', '0.45 A', '?'))

q, I = 9.0e3, 1.5
mc(C, 2, r'一個充電器以 1.5 A 的穩定電流為一部平板電腦充電。要輸送 9.0 kC 的電荷，需時多久？',
   r'A charger charges a tablet computer with a steady current of 1.5 A. How long does it take to deliver 9.0 kC of charge?',
   sf(q / I / 60, 3) + ' min', [sf(q / I, 2) + ' min', sf(9.0 * 1.5, 3) + ' min', sf(9.0 / I / 60, 2) + ' min'], 'D',
   r'$t=\dfrac{Q}{I}=\dfrac{9.0\times10^{3}}{1.5}=6000$ s $=%s$ min。A：6000 是以秒計的時間；B：把 $Q$ 乘以 $I$；C：kC 沒有換算成 C。' % sf(q / I / 60, 3),
   r'$t=\dfrac{Q}{I}=\dfrac{9.0\times10^{3}}{1.5}=6000$ s $=%s$ min. A: 6000 is the time in seconds; B: multiplied $Q$ by $I$; C: kC not converted to C.' % sf(q / I / 60, 3))

I, t = 160, 1.5
N = I * t / EC
mc(C, 2, r'汽車啟動時，起動摩打從汽車電池取用 160 A 的電流，為時 1.5 s。在這段時間內，有多少粒電子通過起動摩打？' + EZ,
   r'When a car is started, the starter motor draws a current of 160 A from the car battery for 1.5 s. How many electrons pass through the starter motor in this time? ' + EN,
   S(N), [S(I / EC), S(I * t * EC), S(I / t / EC)], 'B',
   r'$Q=It=160\times1.5=240$ C，$N=\dfrac{240}{1.60\times10^{-19}}=%s$。A：沒有乘以時間；C：把 $Q$ 乘以 $e$；D：把電流除以時間。' % sci(N, 2),
   r'$Q=It=160\times1.5=240$ C, $N=\dfrac{240}{1.60\times10^{-19}}=%s$. A: not multiplied by time; C: multiplied $Q$ by $e$; D: divided the current by time.' % sci(N, 2))

mc(C, 2, r'一名學生描述一個由電池、開關和兩個燈泡串聯而成的電路。下列哪些敘述是正確的？\\(1) 電路中各點的電流相同。\\(2) 電子通過第一個燈泡時有部分被消耗，所以流經第二個燈泡的電流較小。\\(3) 在金屬導線中，自由電子向電池的正極漂移。',
   r'A student describes a circuit consisting of a cell, a switch and two lamps in series. Which of the following statements are correct?\\(1) The current is the same at every point in the circuit.\\(2) Some electrons are used up in the first lamp, so the current in the second lamp is smaller.\\(3) In the metal wires, free electrons drift towards the positive terminal of the cell.',
   st('13'), [st('1'), st('12'), st('23')], 'C',
   r'(1) 正確：串聯電路只有一條路徑。(2) 錯誤：電荷守恆，電子不會被消耗，被轉換的是能量。(3) 正確：電子帶負電，受正極吸引。',
   r'(1) Correct: a series circuit has only one path. (2) Wrong: charge is conserved; electrons are not used up — energy is converted. (3) Correct: electrons are negative and are attracted towards the positive terminal.')

mc(C, 2, r'導線 X 在時間 $t$ 內有電荷 $Q$ 通過；導線 Y 在時間 $2t$ 內有電荷 $\dfrac{Q}{3}$ 通過。X 與 Y 的電流之比 $I_X:I_Y$ 是多少？',
   r'A charge $Q$ passes through wire X in time $t$; a charge $\dfrac{Q}{3}$ passes through wire Y in time $2t$. What is the ratio of the currents $I_X:I_Y$?',
   '6 : 1', ['3 : 2', '3 : 1', '2 : 3'], 'A',
   r'$I_X=\dfrac{Q}{t}$，$I_Y=\dfrac{Q/3}{2t}=\dfrac{Q}{6t}$，所以 $I_X:I_Y=6:1$。B：把時間比倒轉；C：只比較電荷；D：把比倒轉並計錯時間。',
   r'$I_X=\dfrac{Q}{t}$, $I_Y=\dfrac{Q/3}{2t}=\dfrac{Q}{6t}$, so $I_X:I_Y=6:1$. B: time ratio inverted; C: compared only the charges; D: ratio inverted with the wrong time factor.')

It, I1 = 0.90, 0.35
n2 = (It - I1) / EC
mc(C, 2, r'在下圖的電路中，燈泡 L$_1$ 和 L$_2$ 並聯。安培計 A 的讀數為 0.90 A，A$_1$ 的讀數為 0.35 A。每秒有多少粒電子流經 L$_2$？' + EZ,
   r'In the circuit shown, lamps L$_1$ and L$_2$ are in parallel. Ammeter A reads 0.90 A and A$_1$ reads 0.35 A. How many electrons flow through L$_2$ per second? ' + EN,
   S(n2), [S(I1 / EC), S(It / EC), S((It - I1) * EC)], 'D',
   r'$I_2=0.90-0.35=0.55$ A，每秒電子數 $=\dfrac{0.55}{1.60\times10^{-19}}=%s$。A：用了 L$_1$ 的電流；B：用了總電流；C：把電流乘以 $e$。' % sci(n2, 2),
   r'$I_2=0.90-0.35=0.55$ A; electrons per second $=\dfrac{0.55}{1.60\times10^{-19}}=%s$. A: used the current in L$_1$; B: used the total current; C: multiplied the current by $e$.' % sci(n2, 2),
   **figs(c_par))

q12 = 0.5 * 0.080 * 50
mc(C, 2, r'下圖顯示一個感應器在開動後的電流 $I$ 隨時間 $t$ 的變化。在 $t=0$ 至 $t=50$ s 內，有多少電荷通過感應器？',
   r'The graph shows how the current $I$ in a sensor varies with time $t$ after it is switched on. How much charge passes through the sensor from $t=0$ to $t=50$ s?',
   sf(q12, 2) + ' C', [sf(2 * q12, 2) + ' C', sf(q12 * 1000, 2) + ' C', sf(q12 / 2, 2) + ' C'], 'B',
   r'面積 $=\dfrac{1}{2}(50)(80\times10^{-3})=%s$ C。A：當作電流一直是 80 mA（漏了 $\dfrac{1}{2}$）；C：mA 沒有換算；D：多乘了一次 $\dfrac{1}{2}$。' % sf(q12, 2),
   r'Area $=\dfrac{1}{2}(50)(80\times10^{-3})=%s$ C. A: treated the current as 80 mA throughout (missing $\dfrac{1}{2}$); C: mA not converted; D: an extra factor of $\dfrac{1}{2}$.' % sf(q12, 2),
   **figs(graph, 60, 10, 100, 20, r'$t$ / s', r'$I$ / mA', [[(0, 80), (50, 0)]]))

mc(C, 2, r'下列哪一個不可能是一個物體所帶電荷的量值？' + EZ,
   r'Which of the following CANNOT be the magnitude of the charge carried by an object? ' + EN,
   r'$2.4\times10^{-19}$ C', [r'$8.0\times10^{-19}$ C', r'$4.8\times10^{-19}$ C', r'$3.2\times10^{-18}$ C'], 'C',
   r'物體的電荷必定是 $e$ 的整數倍。$\dfrac{2.4\times10^{-19}}{1.60\times10^{-19}}=1.5$，不是整數；A、B、D 分別是 $5e$、$3e$、$20e$。',
   r'The charge on an object must be a whole-number multiple of $e$. $\dfrac{2.4\times10^{-19}}{1.60\times10^{-19}}=1.5$, not a whole number; A, B and D are $5e$, $3e$ and $20e$.')

I = 2.0e-6
q = I * 86400
mc(C, 2, r'一個石英鐘的電流為 2.0 $\mu$A。一天內有多少電荷通過石英鐘的電路？',
   r'The current in a quartz clock is 2.0 $\mu$A. How much charge passes through the circuit of the clock in one day?',
   sf(q, 2) + ' C', [S(I * 24)[:-1] + '$ C', S(I * 1440)[:-1] + '$ C', S(2.0 * 86400)[:-1] + '$ C'], 'D',
   r'$Q=It=(2.0\times10^{-6})(24\times3600)=%s$ C。A：時間以小時計；B：時間以分鐘計；C：$\mu$A 沒有換算。' % sf(q, 2),
   r'$Q=It=(2.0\times10^{-6})(24\times3600)=%s$ C. A: time in hours; B: time in minutes; C: $\mu$A not converted.' % sf(q, 2))

N, I = 1.0e20, 5.0
q = N * EC
mc(C, 2, r'一個電熱器的電流為 5.0 A。要有 $1.0\times10^{20}$ 粒電子流經電熱器，需時多久？' + EZ,
   r'The current in a heater is 5.0 A. How long does it take for $1.0\times10^{20}$ electrons to flow through the heater? ' + EN,
   sf(q / I, 2) + ' s', [sf(q * I, 2) + ' s', sf(I / q, 2) + ' s', S(N / I)[:-1] + '$ s'], 'A',
   r'$Q=Ne=16$ C，$t=\dfrac{Q}{I}=\dfrac{16}{5.0}=%s$ s。B：把 $Q$ 乘以 $I$；C：把 $I$ 除以 $Q$；D：直接以電子數目除以電流。' % sf(q / I, 2),
   r'$Q=Ne=16$ C, $t=\dfrac{Q}{I}=\dfrac{16}{5.0}=%s$ s. B: multiplied $Q$ by $I$; C: divided $I$ by $Q$; D: divided the number of electrons directly by the current.' % sf(q / I, 2))

mc(C, 2, r'導線中自由電子的平均移動速率很慢，但開關一閉合，遠處的燈泡幾乎立刻亮起。下列哪一項是最合適的解釋？',
   r'Free electrons move along a wire very slowly on average, yet a distant lamp lights up almost immediately when the switch is closed. Which of the following is the best explanation?',
   ('開關閉合後，整個電路中的自由電子幾乎同時開始移動', 'When the switch is closed, the free electrons throughout the whole circuit start moving almost at the same time'),
   [('導線中的電子以接近光速移動', 'The electrons in the wire move at nearly the speed of light'),
    ('電子由電池瞬間跳到燈泡', 'Electrons jump from the cell to the lamp instantly'),
    ('燈泡內儲存了電流，開關閉合時便釋放出來', 'Current is stored in the lamp and is released when the switch is closed')], 'B',
   r'導線各處本來已有大量自由電子。開關閉合後，整個電路的電子幾乎同時開始漂移，燈絲內的電子亦立刻移動，所以燈泡立即亮起；並不需要電子由電池走到燈泡。',
   r'The wires are already full of free electrons. When the switch is closed, electrons throughout the circuit start drifting almost at once, including those in the filament, so the lamp lights immediately; electrons do not need to travel from the cell to the lamp.')

# --- 難 ---
Ip, tp, f = 50e-3, 2.0e-3, 100
Iav = Ip * tp * f
mc(C, 3, r'一部儀器每秒發出 100 個電流脈衝。每個脈衝的電流為 50 mA，維持 2.0 ms，脈衝之間沒有電流。儀器的平均電流是多少？',
   r'An instrument produces 100 current pulses every second. Each pulse has a current of 50 mA and lasts 2.0 ms, with no current between pulses. What is the average current of the instrument?',
   sf(Iav * 1e3, 2) + ' mA', ['50 mA', sf(Ip * tp * 1e3, 2) + ' mA', sf(Ip * f, 2) + ' A'], 'C',
   r'每個脈衝的電荷 $=(50\times10^{-3})(2.0\times10^{-3})=1.0\times10^{-4}$ C；每秒電荷 $=100\times1.0\times10^{-4}=1.0\times10^{-2}$ C，平均電流 $=%s$ mA。A：脈衝的電流不是平均電流；B：只計一個脈衝的電荷；D：把脈衝電流乘以脈衝數目。' % sf(Iav * 1e3, 2),
   r'Charge per pulse $=(50\times10^{-3})(2.0\times10^{-3})=1.0\times10^{-4}$ C; charge per second $=100\times1.0\times10^{-4}=1.0\times10^{-2}$ C, so the average current is %s mA. A: the pulse current is not the average; B: only one pulse counted; D: pulse current multiplied by the number of pulses.' % sf(Iav * 1e3, 2))

qt = 3.6
I0 = qt / 6
mc(C, 3, r'下圖顯示流經一個電器的電流 $I$ 隨時間 $t$ 的變化。電流在 $t=0$ 至 2 s 內由零均勻增加至 $I_0$，維持不變 4 s，然後在 2 s 內均勻減少至零。在這 8 s 內共有 3.6 C 的電荷通過電器。$I_0$ 是多少？',
   r'The graph shows how the current $I$ in an appliance varies with time $t$. The current increases uniformly from zero to $I_0$ from $t=0$ to 2 s, stays constant for 4 s and then decreases uniformly to zero in 2 s. A total charge of 3.6 C passes through the appliance in these 8 s. What is $I_0$?',
   sf(I0, 2) + ' A', [sf(qt / 8, 2) + ' A', sf(qt / 4, 2) + ' A', sf(qt / 12, 2) + ' A'], 'D',
   r'面積 $=\dfrac{1}{2}(2)I_0+4I_0+\dfrac{1}{2}(2)I_0=6I_0=3.6$，$I_0=%s$ A。A：以 $8I_0$ 計（當作長方形）；B：只計中間 4 s；C：計錯三角形面積。' % sf(I0, 2),
   r'Area $=\dfrac{1}{2}(2)I_0+4I_0+\dfrac{1}{2}(2)I_0=6I_0=3.6$, $I_0=%s$ A. A: used $8I_0$ (rectangle); B: counted only the middle 4 s; C: triangle areas wrong.' % sf(I0, 2),
   **figs(graph, 10, 1, 4, 1, r'$t$ / s', r'$I$', [[(0, 0), (2, 3), (6, 3), (8, 0)]], d=0.6, yticks=False,
          extra=r'\draw[dashed] (0,1.8) -- (1.2,1.8); \node[left] at (0,1.8) {$I_0$};'))

N, t = 1.5e19, 2.0
I = 2 * N * EC / t
mc(C, 3, r'下圖顯示一條盛有食鹽溶液的管。在 2.0 s 內，有 $1.5\times10^{19}$ 個帶電荷 $+e$ 的鈉離子向右通過截面 X，同時有 $1.5\times10^{19}$ 個帶電荷 $-e$ 的氯離子向左通過截面 X。通過 X 的電流的方向和量值是甚麼？' + EZ,
   r'The figure shows a tube containing salt solution. In 2.0 s, $1.5\times10^{19}$ sodium ions, each of charge $+e$, pass the cross-section X to the right, while $1.5\times10^{19}$ chloride ions, each of charge $-e$, pass X to the left. What are the direction and magnitude of the current through X? ' + EN,
   ('向右，%s A' % sf(I, 2), 'to the right, %s A' % sf(I, 2)),
   [('零（兩種離子的效果互相抵消）', 'zero (the effects of the two kinds of ions cancel)'), ('向右，%s A' % sf(I / 2, 2), 'to the right, %s A' % sf(I / 2, 2)),
    ('向左，%s A' % sf(I, 2), 'to the left, %s A' % sf(I, 2))], 'A',
   r'負電荷向左移動等同正電荷向右移動，兩者的電流都向右，所以 $I=\dfrac{2(1.5\times10^{19})(1.60\times10^{-19})}{2.0}=%s$ A，向右。B：誤以為互相抵消；C：只計一種離子；D：方向錯。' % sf(I, 2),
   r'Negative charge moving left is equivalent to positive charge moving right, so both give a current to the right: $I=\dfrac{2(1.5\times10^{19})(1.60\times10^{-19})}{2.0}=%s$ A, to the right. B: wrongly thinks they cancel; C: only one kind of ion counted; D: wrong direction.' % sf(I, 2),
   **figs(tubefig))

mc(C, 3, r'導線 P 的電流為 $I$，在時間 $t$ 內有 $N$ 粒電子通過它。導線 Q 的電流為 $2.5I$。要有 $4N$ 粒電子通過 Q，需時多久？',
   r'Wire P carries a current $I$, and $N$ electrons pass through it in time $t$. Wire Q carries a current $2.5I$. How long does it take for $4N$ electrons to pass through Q?',
   '$1.6t$', ['$10t$', '$0.625t$', '$0.4t$'], 'B',
   r'$Ne=It$。對 Q：$4Ne=(2.5I)t^{\prime}$，所以 $t^{\prime}=\dfrac{4It}{2.5I}=1.6t$。A：把 4 和 2.5 相乘；C：把比倒轉；D：只計 $\dfrac{1}{2.5}$，漏了 4 倍電子。',
   r'$Ne=It$. For Q: $4Ne=(2.5I)t^{\prime}$, so $t^{\prime}=\dfrac{4It}{2.5I}=1.6t$. A: multiplied 4 by 2.5; C: ratio inverted; D: used $\dfrac{1}{2.5}$ only, missing the factor 4.')

mc(C, 3, r'下列哪些敘述是正確的？\\(1) 一束向右移動的電子束，其慣常電流的方向向左。\\(2) 電流可以在真空中存在。\\(3) 必須有金屬導線才可以有電流。',
   r'Which of the following statements are correct?\\(1) For a beam of electrons moving to the right, the conventional current is to the left.\\(2) A current can exist in a vacuum.\\(3) A current can exist only in metal wires.',
   st('12'), [st('1'), st('2'), st('123')], 'D',
   r'(1) 正確：電子帶負電，慣常電流與電子移動方向相反。(2) 正確：例如電子管中的電子束，任何電荷的流動都是電流。(3) 錯誤：電解質溶液中的離子、真空中的電子束都可形成電流。',
   r'(1) Correct: electrons are negative, so the conventional current is opposite to their motion. (2) Correct: e.g. the electron beam in an electron tube — any flow of charge is a current. (3) Wrong: ions in electrolytes and electron beams in a vacuum also form currents.')

q1 = 2.0 * 30 * 60
t2 = (9000 - q1) / 0.50
mc(C, 3, r'一個充電器先以 2.0 A 的電流為電池充電 30 分鐘，然後改以 0.50 A 的電流繼續充電，直至共輸送了 9000 C 的電荷。以 0.50 A 充電的時間是多久？',
   r'A charger first charges a battery with a current of 2.0 A for 30 minutes, and then continues with a current of 0.50 A until a total of 9000 C of charge has been delivered. For how long is the battery charged at 0.50 A?',
   sf(t2 / 60, 3) + ' min', [sf(t2 / 60 + 30, 3) + ' min', sf(9000 / 0.5 / 60, 3) + ' min', sf((9000 - q1) / 2.0 / 60, 2) + ' min'], 'C',
   r'首 30 分鐘：$Q_1=2.0\times1800=3600$ C；餘下 $9000-3600=5400$ C，$t_2=\dfrac{5400}{0.50}=10\,800$ s $=%s$ min。A：答案是總充電時間；B：漏了第一階段的電荷；D：用了 2.0 A 計第二階段。' % sf(t2 / 60, 3),
   r'First 30 min: $Q_1=2.0\times1800=3600$ C; remaining $9000-3600=5400$ C, $t_2=\dfrac{5400}{0.50}=10\,800$ s $=%s$ min. A: this is the total charging time; B: charge of the first stage ignored; D: used 2.0 A for the second stage.' % sf(t2 / 60, 3))

Nx = 1.8e20
Ix = Nx * EC / 60
It = 3 * Ix
mc(C, 3, r'一個電池為兩條並聯支路 X 和 Y 供電。在 1 分鐘內，有 $1.8\times10^{20}$ 粒電子流經支路 X；支路 Y 的電流是支路 X 的兩倍。流經電池的電流是多少？' + EZ,
   r'A battery supplies two parallel branches X and Y. In 1 minute, $1.8\times10^{20}$ electrons flow through branch X; the current in branch Y is twice that in branch X. What is the current through the battery? ' + EN,
   sf(It, 3) + ' A', [sf(2 * Ix, 2) + ' A', sf(1.5 * Ix, 2) + ' A', sf(3 * Nx * EC, 2) + ' A'], 'A',
   r'$I_X=\dfrac{(1.8\times10^{20})(1.60\times10^{-19})}{60}=%s$ A，$I_Y=%s$ A，總電流 $=I_X+I_Y=%s$ A。B：只計支路 Y；C：計錯倍數；D：沒有除以 60 s。' % (sf(Ix, 2), sf(2 * Ix, 2), sf(It, 3)),
   r'$I_X=\dfrac{(1.8\times10^{20})(1.60\times10^{-19})}{60}=%s$ A, $I_Y=%s$ A, total current $=I_X+I_Y=%s$ A. B: branch Y only; C: wrong multiple; D: not divided by 60 s.' % (sf(Ix, 2), sf(2 * Ix, 2), sf(It, 3)))

# =====================================================================
# MC：電壓與能量（17 題）
# =====================================================================
# --- 易 ---
q, v = 15, 6.0
mc(V, 1, r'一個電阻器兩端的電勢差為 6.0 V。當 15 C 的電荷通過電阻器時，有多少電能轉換成其他形式的能量？',
   r'The potential difference across a resistor is 6.0 V. How much electrical energy is converted into other forms when 15 C of charge passes through the resistor?',
   sf(q * v, 2) + ' J', [sf(q / v, 2) + ' J', sf(v / q, 2) + ' J', sf(q + v, 2) + ' J'], 'A',
   r'$E=QV=15\times6.0=%s$ J。B、C：把 $Q$ 和 $V$ 相除；D：把兩者相加。' % sf(q * v, 2),
   r'$E=QV=15\times6.0=%s$ J. B, C: divided $Q$ and $V$; D: added them.' % sf(q * v, 2))

E, q = 240, 20
mc(V, 1, r'當 20 C 的電荷通過一個燈泡時，有 240 J 的電能轉換成光能和內能。燈泡兩端的電勢差是多少？',
   r'When 20 C of charge passes through a lamp, 240 J of electrical energy is converted into light energy and internal energy. What is the potential difference across the lamp?',
   sf(E / q, 2) + ' V', [sf(E * q, 2) + ' V', sf(q / E, 2) + ' V', sf(E + q, 2) + ' V'], 'C',
   r'$V=\dfrac{E}{Q}=\dfrac{240}{20}=%s$ V。A：把 $E$ 乘以 $Q$；B：把 $Q$ 除以 $E$；D：把兩者相加。' % sf(E / q, 2),
   r'$V=\dfrac{E}{Q}=\dfrac{240}{20}=%s$ V. A: multiplied $E$ by $Q$; B: divided $Q$ by $E$; D: added them.' % sf(E / q, 2))

mc(V, 1, r'下列哪一項等於 1 V？', r'Which of the following is equal to 1 V?',
   r'1 J C$^{-1}$', [r'1 C J$^{-1}$', r'1 J s$^{-1}$', r'1 C s$^{-1}$'], 'B',
   r'$V=\dfrac{E}{Q}$，所以 1 V = 1 J C$^{-1}$。A：倒轉了；C：是瓦特；D：是安培。',
   r'$V=\dfrac{E}{Q}$, so 1 V = 1 J C$^{-1}$. A: inverted; C: the watt; D: the ampere.')

mc(V, 1, r'一個電池組的電壓為 9.0 V。這表示', r'A battery has a voltage of 9.0 V. This means that',
   ('電池組給予每 1 C 通過它的電荷 9.0 J 的電能', 'the battery gives 9.0 J of electrical energy to each 1 C of charge passing through it'),
   [('電池組每秒輸出 9.0 J 的能量', 'the battery delivers 9.0 J of energy every second'),
    ('電池組每秒輸出 9.0 C 的電荷', 'the battery delivers 9.0 C of charge every second'),
    ('電池組給予每粒通過它的電子 9.0 J 的能量', 'the battery gives 9.0 J of energy to each electron passing through it')], 'D',
   r'電源的電壓是電源給予每單位電荷的電能：9.0 V = 9.0 J C$^{-1}$。A：是功率；B：是電流；C：每粒電子只得到 $9.0e=1.44\times10^{-18}$ J。',
   r'The voltage of a source is the electrical energy it gives per unit charge: 9.0 V = 9.0 J C$^{-1}$. A: that is power; B: that is current; C: each electron gains only $9.0e=1.44\times10^{-18}$ J.')

E, v = 45, 1.5
mc(V, 1, r'一個 1.5 V 的電池為一部遙控器提供了 45 J 的電能。有多少電荷通過了電池？',
   r'A 1.5 V cell supplies 45 J of electrical energy to a remote control. How much charge has passed through the cell?',
   sf(E / v, 2) + ' C', [sf(E * v, 2) + ' C', sf(v / E, 2) + ' C', sf(E + v, 2) + ' C'], 'B',
   r'$Q=\dfrac{E}{V}=\dfrac{45}{1.5}=%s$ C。A：把 $E$ 乘以 $V$；C：把 $V$ 除以 $E$；D：把兩者相加。' % sf(E / v, 2),
   r'$Q=\dfrac{E}{V}=\dfrac{45}{1.5}=%s$ C. A: multiplied $E$ by $V$; C: divided $V$ by $E$; D: added them.' % sf(E / v, 2))

# --- 中 ---
v, I, t = 12, 2.5, 3.0 * 60
E = v * I * t
mc(V, 2, r'一個車頭燈兩端的電勢差為 12 V，流經它的電流為 2.5 A。在 3.0 分鐘內，車頭燈轉換了多少電能？',
   r'The potential difference across a car headlamp is 12 V and the current in it is 2.5 A. How much electrical energy does the headlamp convert in 3.0 minutes?',
   sf(E, 2) + ' J', [sf(v * I * 3.0, 2) + ' J', S(E * 60)[:-1] + '$ J', sf(v / I * 3.0, 2) + ' J'], 'D',
   r'$Q=It=2.5\times180=450$ C，$E=QV=450\times12=%s$ J。A：時間沒有換算成秒；B：時間換算了兩次；C：把 $V$ 除以 $I$，再乘以以分鐘計的時間。' % sf(E, 2),
   r'$Q=It=2.5\times180=450$ C, $E=QV=450\times12=%s$ J. A: time not converted to seconds; B: time converted twice; C: divided $V$ by $I$ and multiplied by the time in minutes.' % sf(E, 2))

v = 6.0
mc(V, 2, r'一粒電子通過一個 6.0 V 的電池組（由負極到正極）。電池組給予這粒電子多少能量？' + EZ,
   r'An electron passes through a 6.0 V battery (from the negative to the positive terminal). How much energy does the battery give to this electron? ' + EN,
   S(v * EC) + ' J', [S(v / EC) + ' J', S(EC / v) + ' J', '6.0 J'], 'A',
   r'$E=QV=(1.60\times10^{-19})(6.0)=%s$ J。B：把 $V$ 除以 $e$；C：把 $e$ 除以 $V$；D：6.0 J 是每 1 C 電荷得到的能量。' % sci(v * EC, 2),
   r'$E=QV=(1.60\times10^{-19})(6.0)=%s$ J. B: divided $V$ by $e$; C: divided $e$ by $V$; D: 6.0 J is the energy given to each 1 C of charge.' % sci(v * EC, 2))

mc(V, 2, r'下列哪些敘述是正確的？\\(1) 電源的電壓是電源把其他形式的能量轉換成電能時，每單位電荷所得的能量。\\(2) 燈泡兩端的電勢差是每單位電荷通過燈泡時，轉換成其他形式能量的電能。\\(3) 電源電壓和電勢差的單位都是 J s$^{-1}$。',
   r'Which of the following statements are correct?\\(1) The voltage of a source is the energy converted from other forms into electrical energy per unit charge by the source.\\(2) The potential difference across a lamp is the electrical energy converted into other forms per unit charge passing through the lamp.\\(3) The unit of both the voltage of a source and potential difference is J s$^{-1}$.',
   st('12'), [st('1'), st('2'), st('123')], 'C',
   r'(1)、(2) 正確，分別是電源電壓和電勢差的定義。(3) 錯誤：兩者的單位都是 J C$^{-1}$（即 V），J s$^{-1}$ 是功率的單位。',
   r'(1) and (2) are correct: they are the definitions of the voltage of a source and of p.d. (3) Wrong: both are in J C$^{-1}$ (i.e. V); J s$^{-1}$ is the unit of power.')

I = 0.50
slope = 120 / 40
mc(V, 2, r'0.50 A 的穩定電流流經一個元件。下圖顯示元件轉換的電能 $E$ 隨時間 $t$ 的變化。元件兩端的電勢差是多少？',
   r'A steady current of 0.50 A flows through a component. The graph shows how the electrical energy $E$ converted by the component varies with time $t$. What is the potential difference across the component?',
   sf(slope / I, 2) + ' V', [sf(slope, 2) + ' V', sf(slope * I, 2) + ' V', sf(120 / I, 2) + ' V'], 'B',
   r'在 40 s 內 $E=120$ J，$Q=It=0.50\times40=20$ C，$V=\dfrac{E}{Q}=\dfrac{120}{20}=%s$ V。A：把斜率（每秒的能量）當作電勢差；C：把斜率乘以電流；D：漏了時間。' % sf(slope / I, 2),
   r'In 40 s, $E=120$ J and $Q=It=0.50\times40=20$ C, so $V=\dfrac{E}{Q}=\dfrac{120}{20}=%s$ V. A: took the slope (energy per second) as the p.d.; C: multiplied the slope by the current; D: time left out.' % sf(slope / I, 2),
   **figs(graph, 50, 10, 150, 30, r'$t$ / s', r'$E$ / J', [[(0, 0), (50, 150)]]))

vb, v1, q = 9.0, 3.5, 4.0
E2 = (vb - v1) * q
mc(V, 2, r'在下圖的電路中，燈泡 L$_1$ 和 L$_2$ 串聯接到電池組，電池組兩端的電勢差保持在 9.0 V。伏特計 V$_1$ 的讀數為 3.5 V。當 4.0 C 的電荷通過電路時，L$_2$ 轉換了多少電能？（連接導線所轉換的能量可略去不計。）',
   r'In the circuit shown, lamps L$_1$ and L$_2$ are connected in series to a battery. The p.d. across the battery stays at 9.0 V. Voltmeter V$_1$ reads 3.5 V. When 4.0 C of charge passes round the circuit, how much electrical energy is converted by L$_2$? (Energy converted in the connecting wires is negligible.)',
   sf(E2, 2) + ' J', [sf(v1 * q, 2) + ' J', sf(vb * q, 2) + ' J', sf((vb - v1) / q, 2) + ' J'], 'A',
   r'串聯時 $V_2=9.0-3.5=5.5$ V；$E=QV_2=4.0\times5.5=%s$ J。B：用了 L$_1$ 的電勢差；C：用了電池組的電勢差；D：把 $V$ 除以 $Q$。' % sf(E2, 2),
   r'In series, $V_2=9.0-3.5=5.5$ V; $E=QV_2=4.0\times5.5=%s$ J. B: used the p.d. across L$_1$; C: used the battery p.d.; D: divided $V$ by $Q$.' % sf(E2, 2),
   **figs(c_series_V, labs=(r'L$_1$', r'L$_2$'), kinds=('L', 'L')))

N, E = 3.0e20, 144
q = N * EC
mc(V, 2, r'當 $3.0\times10^{20}$ 粒電子通過一個燈泡時，有 144 J 的電能轉換成其他形式的能量。燈泡兩端的電勢差是多少？' + EZ,
   r'When $3.0\times10^{20}$ electrons pass through a lamp, 144 J of electrical energy is converted into other forms. What is the potential difference across the lamp? ' + EN,
   sf(E / q, 2) + ' V', [S(E * q)[:-1] + '$ V', sf(q / E, 2) + ' V', S(E / N)[:-1] + '$ V'], 'D',
   r'$Q=Ne=(3.0\times10^{20})(1.60\times10^{-19})=48$ C，$V=\dfrac{144}{48}=%s$ V。A：把 $E$ 乘以 $Q$；B：把 $Q$ 除以 $E$；C：以電子數目代替電荷。' % sf(E / q, 2),
   r'$Q=Ne=(3.0\times10^{20})(1.60\times10^{-19})=48$ C, $V=\dfrac{144}{48}=%s$ V. A: multiplied $E$ by $Q$; B: divided $Q$ by $E$; C: used the number of electrons instead of the charge.' % sf(E / q, 2))

v, E, I = 12, 3.6e5, 5.0
t = E / v / I
mc(V, 2, r'一個 12 V 的汽車電池以 5.0 A 的穩定電流為一部露營用冷藏箱供電，共提供了 $3.6\times10^{5}$ J 的電能。供電時間是多久？',
   r'A 12 V car battery supplies a camping cooler with a steady current of 5.0 A and delivers $3.6\times10^{5}$ J of electrical energy in total. For how long does it supply the cooler?',
   sf(t / 60, 3) + ' min', [sf(E / I / 60, 3) + ' min', sf(t, 2) + ' min', sf(t / 3600, 2) + ' min'], 'C',
   r'$Q=\dfrac{E}{V}=\dfrac{3.6\times10^{5}}{12}=3.0\times10^{4}$ C，$t=\dfrac{Q}{I}=6000$ s $=%s$ min。A：漏了電壓；B：6000 是以秒計；D：把秒換算成小時卻寫 min。' % sf(t / 60, 3),
   r'$Q=\dfrac{E}{V}=\dfrac{3.6\times10^{5}}{12}=3.0\times10^{4}$ C, $t=\dfrac{Q}{I}=6000$ s $=%s$ min. A: voltage left out; B: 6000 is in seconds; D: converted to hours but labelled min.' % sf(t / 60, 3))

mc(V, 2, r'電池 X 的電壓為 1.5 V，電池組 Y 的電壓為 9.0 V。兩者各自為不同的電器提供相同的電能。通過 X 的電荷與通過 Y 的電荷之比是多少？',
   r'Cell X has a voltage of 1.5 V and battery Y has a voltage of 9.0 V. Each supplies the same amount of electrical energy to a different appliance. What is the ratio of the charge passing through X to that passing through Y?',
   '6 : 1', ['1 : 6', '1 : 1', '36 : 1'], 'B',
   r'$Q=\dfrac{E}{V}$，$E$ 相同時 $Q\propto\dfrac{1}{V}$：$Q_X:Q_Y=\dfrac{1}{1.5}:\dfrac{1}{9.0}=6:1$。A：以為 $Q\propto V$；C：以為電荷相同；D：把比平方。',
   r'$Q=\dfrac{E}{V}$; for the same $E$, $Q\propto\dfrac{1}{V}$: $Q_X:Q_Y=\dfrac{1}{1.5}:\dfrac{1}{9.0}=6:1$. A: assumed $Q\propto V$; C: assumed equal charge; D: ratio squared.')

mc(V, 2, r'一個電池組、一個開關和一個燈泡串聯。下列哪些敘述是正確的？\\(1) 開關斷開時，接在電池組兩端的伏特計的讀數等於電池組的電壓。\\(2) 開關閉合時，接在一段連接導線兩端的伏特計的讀數約為零。\\(3) 開關斷開時，接在開關兩端的伏特計的讀數為零。',
   r'A battery, a switch and a lamp are connected in series. Which of the following statements are correct?\\(1) When the switch is open, a voltmeter connected across the battery reads the voltage of the battery.\\(2) When the switch is closed, a voltmeter connected across a piece of connecting wire reads about zero.\\(3) When the switch is open, a voltmeter connected across the switch reads zero.',
   st('12'), [st('2'), st('23'), st('123')], 'A',
   r'(1) 正確：伏特計量度電池組給予每庫侖電荷的能量。(2) 正確：電荷通過連接導線時幾乎沒有電能被轉換。(3) 錯誤：開關斷開時，伏特計經燈泡接到電池組兩極，讀數等於電池組的電壓。',
   r'(1) Correct: the voltmeter measures the energy given per coulomb by the battery. (2) Correct: almost no electrical energy is converted when charge passes through a connecting wire. (3) Wrong: with the switch open the voltmeter is connected to the battery terminals through the lamp, so it reads the voltage of the battery')

# --- 難 ---
v, I, m, c, dT = 220, 5.0, 1.2, 4200, 80
t = m * c * dT / (v * I)
mc(V, 3, r'一個電熱水壺的發熱元件兩端的電勢差為 220 V，電流為 5.0 A。用它把 1.2 kg 的水由 20 °C 加熱至 100 °C。假設所有電能都用來加熱水，所需時間是多少？（水的比熱容 $=4200$ J kg$^{-1}$ °C$^{-1}$）',
   r'The p.d. across the heating element of an electric kettle is 220 V and the current is 5.0 A. It is used to heat 1.2 kg of water from 20 °C to 100 °C. Assuming all the electrical energy is used to heat the water, how long does it take? (Specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$)',
   sf(t, 3) + ' s', [sf(m * c * 100 / (v * I), 3) + ' s', sf(m * c * dT / v, 3) + ' s', sf(m * 4.2 * dT / (v * I), 3) + ' s'], 'B',
   r'$E=mc\Delta T=1.2\times4200\times80=403\,200$ J；每秒通過 5.0 C，每秒能量 $=5.0\times220=1100$ J；$t=\dfrac{403\,200}{1100}=%s$ s。A：溫度變化用了 100 °C；C：漏了電流；D：比熱容單位用錯（kJ）。' % sf(t, 3),
   r'$E=mc\Delta T=1.2\times4200\times80=403\,200$ J; 5.0 C passes each second, so energy per second $=5.0\times220=1100$ J; $t=\dfrac{403\,200}{1100}=%s$ s. A: used a temperature change of 100 °C; C: current left out; D: wrong unit of specific heat capacity (kJ).' % sf(t, 3))

n, vb, vl = 2.0e19, 6.0, 4.5
Er = n * EC * 60 * (vb - vl)
mc(V, 3, r'一個電壓為 6.0 V（內電阻可略去不計）的電池組、一個燈泡和一個電阻器串聯。燈泡兩端的電勢差為 4.5 V，每秒有 $2.0\times10^{19}$ 粒電子通過電池組。在 1 分鐘內，電阻器轉換了多少電能？' + EZ,
   r'A battery of voltage 6.0 V (negligible internal resistance), a lamp and a resistor are connected in series. The p.d. across the lamp is 4.5 V and $2.0\times10^{19}$ electrons pass through the battery every second. How much electrical energy is converted by the resistor in 1 minute? ' + EN,
   sf(Er, 3) + ' J', [sf(n * EC * 60 * vl, 3) + ' J', sf(n * EC * 60 * vb, 3) + ' J', sf(n * EC * (vb - vl), 2) + ' J'], 'D',
   r'每秒電荷 $=(2.0\times10^{19})(1.60\times10^{-19})=3.2$ C，1 分鐘 $Q=192$ C；電阻器兩端 $V=6.0-4.5=1.5$ V；$E=QV=192\times1.5=%s$ J。A：用了燈泡的電勢差；B：用了電池組的電壓；C：只計 1 s。' % sf(Er, 3),
   r'Charge per second $=(2.0\times10^{19})(1.60\times10^{-19})=3.2$ C, so $Q=192$ C in 1 minute; p.d. across the resistor $=6.0-4.5=1.5$ V; $E=QV=192\times1.5=%s$ J. A: used the lamp p.d.; B: used the battery voltage; C: only 1 s counted.' % sf(Er, 3))

v, I = 2000, 0.50e-3
mc(V, 3, r'在一支電子管中，電子經 2000 V 的電壓加速，然後打在螢光屏上。電子束的電流為 0.50 mA。每秒有多少能量由電子帶到螢光屏？（假設電子起初靜止。）' + EZ,
   r'In an electron tube, electrons are accelerated through a voltage of 2000 V and then hit the fluorescent screen. The beam current is 0.50 mA. How much energy is carried to the screen by the electrons every second? (Assume the electrons start from rest.) ' + EN,
   sf(v * I, 2) + ' J', [S(v * EC)[:-1] + '$ J', sf(v * 0.50, 2) + ' J', S(v / I)[:-1] + '$ J'], 'C',
   r'每秒電荷 $Q=0.50\times10^{-3}$ C，每庫侖得到 2000 J：每秒能量 $=QV=(0.50\times10^{-3})(2000)=%s$ J。A：只是一粒電子的能量；B：mA 沒有換算；D：把 $V$ 除以 $I$。' % sf(v * I, 2),
   r'Charge per second $Q=0.50\times10^{-3}$ C, each coulomb gains 2000 J: energy per second $=QV=(0.50\times10^{-3})(2000)=%s$ J. A: energy of one electron only; B: mA not converted; D: divided $V$ by $I$.' % sf(v * I, 2))

# =====================================================================
# SQ：電流與電荷（20 題）
# =====================================================================
# SQ-C1 易：簡單電路
I, t = 0.20, 5.0 * 60
q = I * t
N = q / EC
sq(C, 1, r'下圖所示的電路中，一個電池、開關 S、燈泡 L 和安培計 A 串聯。開關閉合後，安培計的讀數為 0.20 A。' + EZ,
   r'In the circuit shown, a cell, switch S, lamp L and ammeter A are connected in series. After the switch is closed, the ammeter reads 0.20 A. ' + EN,
   [P(2, 2, r'寫出燈泡 L 中慣常電流的方向和電子的流動方向（以「向左」或「向右」表示）。',
      r'State the direction of the conventional current and the direction of electron flow in lamp L (answer ‘to the left’ or ‘to the right’).',
      r'慣常電流：由正極經外電路流向負極，在 L 中向右 \quad 1\\電子：在 L 中向左 \quad 1',
      r'Conventional current: from the positive terminal round the external circuit, to the right in L \quad 1\\Electrons: to the left in L \quad 1', '1+1'),
    P(2, 2, r'求在 5.0 分鐘內通過燈泡的電荷。', r'Find the charge passing through the lamp in 5.0 minutes.',
      r'$Q=It=0.20\times(5.0\times60)$ \quad 1M\\$=%s$ C \quad 1A' % sf(q, 2),
      r'$Q=It=0.20\times(5.0\times60)$ \quad 1M\\$=%s$ C \quad 1A' % sf(q, 2), '1M+1A'),
    P(2, 2, r'求在這段時間內通過燈泡的電子數目。', r'Find the number of electrons passing through the lamp in this time.',
      r'$N=\dfrac{Q}{e}=\dfrac{%s}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % (sf(q, 2), sci(N, 2)),
      r'$N=\dfrac{Q}{e}=\dfrac{%s}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % (sf(q, 2), sci(N, 2)), '1M+1A')],
   **figs(c_simple))

# SQ-C2 易：導線中的電子
n = 4.5e18
I = n * EC
sq(C, 1, r'下圖顯示一段載有穩定電流的金屬導線，箭咀表示自由電子的移動方向。每秒有 $4.5\times10^{18}$ 粒電子通過截面 S。' + EZ,
   r'The figure shows part of a metal wire carrying a steady current. The arrow shows the direction of motion of the free electrons. $4.5\times10^{18}$ electrons pass the cross-section S every second. ' + EN,
   [P(1, 1, r'導線中慣常電流的方向是向左還是向右？', r'Is the conventional current in the wire to the left or to the right?',
      r'向左（與電子移動方向相反） \quad 1', r'To the left (opposite to the motion of the electrons) \quad 1', '1'),
    P(2, 2, r'求導線中的電流。', r'Find the current in the wire.',
      r'$I=\dfrac{Ne}{t}=(4.5\times10^{18})(1.60\times10^{-19})$ \quad 1M\\$=%s$ A \quad 1A' % sf(I, 2),
      r'$I=\dfrac{Ne}{t}=(4.5\times10^{18})(1.60\times10^{-19})$ \quad 1M\\$=%s$ A \quad 1A' % sf(I, 2), '1M+1A'),
    P(1, 2, r'求在 2.0 分鐘內通過 S 的電荷。', r'Find the charge passing S in 2.0 minutes.',
      r'$Q=It=%s\times120=%s$ C \quad 1A' % (sf(I, 2), sf(I * 120, 3)),
      r'$Q=It=%s\times120=%s$ C \quad 1A' % (sf(I, 2), sf(I * 120, 3)), '1A')],
   **figs(wirefig, left=False))

# SQ-C3 易：電荷–時間數據表
ts = [0, 10, 20, 30, 40]
qs = [0, 6.0, 12.0, 18.0, 24.0]
I = 0.60
sq(C, 1, r'一名學生用儀器量度流經一個電器的電荷 $Q$ 隨時間 $t$ 的變化，結果如下表。' + EZ,
   r'A student uses an instrument to measure how the charge $Q$ that has passed through an appliance varies with time $t$. The results are shown in the table. ' + EN,
   [P(2, 2, r'利用表中數據，說明電流保持不變，並求電流。', r'Use the data in the table to show that the current is constant, and find the current.',
      r'每 10 s 通過的電荷都是 6.0 C（$Q\propto t$） \quad 1\\$I=\dfrac{Q}{t}=\dfrac{6.0}{10}=%s$ A \quad 1A' % sf(I, 2),
      r'The charge passing in every 10 s is 6.0 C ($Q\propto t$) \quad 1\\$I=\dfrac{Q}{t}=\dfrac{6.0}{10}=%s$ A \quad 1A' % sf(I, 2), '1+1A'),
    P(1, 2, r'預測在 $t=75$ s 時已通過的電荷。', r'Predict the charge that has passed at $t=75$ s.',
      r'$Q=0.60\times75=%s$ C \quad 1A' % sf(0.6 * 75, 2), r'$Q=0.60\times75=%s$ C \quad 1A' % sf(0.6 * 75, 2), '1A'),
    P(2, 2, r'求每 10 s 通過電器的電子數目。', r'Find the number of electrons passing through the appliance every 10 s.',
      r'$N=\dfrac{6.0}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % sci(6.0 / EC, 3),
      r'$N=\dfrac{6.0}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % sci(6.0 / EC, 3), '1M+1A')],
   **tbl([((r'$t$ / s', r'$t$ / s'), ['%d' % x for x in ts]), ((r'$Q$ / C', r'$Q$ / C'), ['%.1f' % x if x else '0' for x in qs])]))

# SQ-C4 易：玩具車
I, t = 0.35, 12 * 60
q = I * t
sq(C, 1, r'一部電動玩具車的摩打由電池供電，摩打的電流為 0.35 A。玩具車連續行駛了 12 分鐘。' + EZ,
   r'The motor of an electric toy car is powered by batteries. The current in the motor is 0.35 A. The toy car runs continuously for 12 minutes. ' + EN,
   [P(2, 2, r'求在這段時間內通過摩打的電荷。', r'Find the charge passing through the motor in this time.',
      r'$Q=It=0.35\times(12\times60)$ \quad 1M\\$=%s$ C \quad 1A' % sf(q, 3),
      r'$Q=It=0.35\times(12\times60)$ \quad 1M\\$=%s$ C \quad 1A' % sf(q, 3), '1M+1A'),
    P(1, 2, r'流入摩打的電流與流出摩打的電流是否相同？解釋你的答案。', r'Is the current flowing into the motor the same as the current flowing out of it? Explain your answer.',
      r'相同；電荷守恆，電荷不會在摩打中被消耗 \quad 1', r'Yes; charge is conserved and is not used up in the motor \quad 1', '1'),
    P(2, 2, r'求在這段時間內通過摩打的電子數目。', r'Find the number of electrons passing through the motor in this time.',
      r'$N=\dfrac{%s}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % (sf(q, 3), sci(q / EC, 3)),
      r'$N=\dfrac{%s}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % (sf(q, 3), sci(q / EC, 3)), '1M+1A')])

# SQ-C5 易：串聯電路兩個安培計
I, t = 0.25, 40
sq(C, 1, r'在下圖的電路中，燈泡 L$_1$ 和 L$_2$ 串聯。開關 S 閉合後，安培計 A$_1$ 的讀數為 0.25 A。',
   r'In the circuit shown, lamps L$_1$ and L$_2$ are in series. After switch S is closed, ammeter A$_1$ reads 0.25 A.',
   [P(2, 2, r'寫出安培計 A$_2$ 的讀數，並解釋你的答案。', r'State the reading of ammeter A$_2$ and explain your answer.',
      r'0.25 A \quad 1\\串聯電路只有一條路徑，各點的電流相同 \quad 1', r'0.25 A \quad 1\\A series circuit has only one path, so the current is the same everywhere \quad 1', '1+1'),
    P(1, 2, r'求在 40 s 內通過 L$_2$ 的電荷。', r'Find the charge passing through L$_2$ in 40 s.',
      r'$Q=0.25\times40=%s$ C \quad 1A' % sf(I * t, 2), r'$Q=0.25\times40=%s$ C \quad 1A' % sf(I * t, 2), '1A'),
    P(2, 3, r'一名學生說：「電流流經 L$_1$ 時會被 L$_1$ 用去一部分，所以 L$_2$ 一定比 L$_1$ 暗。」指出這說法的錯誤。',
      r'A student says, ‘Part of the current is used up by L$_1$ when it flows through L$_1$, so L$_2$ must be dimmer than L$_1$.’ Point out what is wrong with this statement.',
      r'電流（電荷）不會被燈泡用去，L$_1$ 和 L$_2$ 的電流相同 \quad 1\\燈泡轉換的是電荷所帶的電能，不是電荷本身 \quad 1',
      r'Current (charge) is not used up by a lamp; L$_1$ and L$_2$ carry the same current \quad 1\\What a lamp converts is the electrical energy carried by the charges, not the charges themselves \quad 1', '1+1')],
   **figs(c_series2A))

# SQ-C6 易：微安
I, t = 45e-6, 3600
q = I * t
sq(C, 1, r'一個煙霧感應器的電路中的電流為 45 $\mu$A。' + EZ,
   r'The current in the circuit of a smoke detector is 45 $\mu$A. ' + EN,
   [P(2, 2, r'求在 1 小時內通過電路的電荷。', r'Find the charge passing through the circuit in 1 hour.',
      r'$Q=It=(45\times10^{-6})(3600)$ \quad 1M\\$=%s$ C \quad 1A' % sf(q, 3),
      r'$Q=It=(45\times10^{-6})(3600)$ \quad 1M\\$=%s$ C \quad 1A' % sf(q, 3), '1M+1A'),
    P(1, 2, r'求每秒通過電路的電子數目。', r'Find the number of electrons passing through the circuit per second.',
      r'$N=\dfrac{45\times10^{-6}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(I / EC, 3),
      r'$N=\dfrac{45\times10^{-6}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(I / EC, 3), '1A'),
    P(2, 2, r'需時多少小時才有 1.0 C 的電荷通過電路？', r'How many hours does it take for 1.0 C of charge to pass through the circuit?',
      r'$t=\dfrac{1.0}{45\times10^{-6}}=%s$ s \quad 1M\\$=%s$ h \quad 1A' % (sci(1 / I, 3), sf(1 / I / 3600, 3)),
      r'$t=\dfrac{1.0}{45\times10^{-6}}=%s$ s \quad 1M\\$=%s$ h \quad 1A' % (sci(1 / I, 3), sf(1 / I / 3600, 3)), '1M+1A')])

# SQ-C7 中：I–t 線圖（長方形＋三角形）
q1 = 0.30 * 20
q2 = 0.5 * 20 * 0.30
qt = q1 + q2
sq(C, 2, r'下圖顯示流經一個電器的電流 $I$ 隨時間 $t$ 的變化。' + EZ,
   r'The graph shows how the current $I$ in an appliance varies with time $t$. ' + EN,
   [P(1, 2, r'求在首 20 s 內通過電器的電荷。', r'Find the charge passing through the appliance in the first 20 s.',
      r'$Q_1=0.30\times20=%s$ C \quad 1A' % sf(q1, 2), r'$Q_1=0.30\times20=%s$ C \quad 1A' % sf(q1, 2), '1A'),
    P(2, 2, r'求在 $t=0$ 至 $t=40$ s 內通過電器的總電荷。', r'Find the total charge passing through the appliance from $t=0$ to $t=40$ s.',
      r'$Q_2=\dfrac{1}{2}(20)(0.30)=%s$ C（線圖下的面積） \quad 1M\\總電荷 $=%s$ C \quad 1A' % (sf(q2, 2), sf(qt, 2)),
      r'$Q_2=\dfrac{1}{2}(20)(0.30)=%s$ C (area under the graph) \quad 1M\\Total charge $=%s$ C \quad 1A' % (sf(q2, 2), sf(qt, 2)), '1M+1A'),
    P(1, 2, r'求在這 40 s 內的平均電流。', r'Find the average current in these 40 s.',
      r'$I_\text{平均}=\dfrac{%s}{40}=%s$ A \quad 1A' % (sf(qt, 2), sf(qt / 40, 3)),
      r'$I_\text{av}=\dfrac{%s}{40}=%s$ A \quad 1A' % (sf(qt, 2), sf(qt / 40, 3)), '1A'),
    P(2, 2, r'求在這 40 s 內通過電器的電子數目。', r'Find the number of electrons passing through the appliance in these 40 s.',
      r'$N=\dfrac{%s}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % (sf(qt, 2), sci(qt / EC, 3)),
      r'$N=\dfrac{%s}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % (sf(qt, 2), sci(qt / EC, 3)), '1M+1A')],
   **figs(graph, 50, 10, 0.4, 0.1, r'$t$ / s', r'$I$ / A', [[(0, 0.3), (20, 0.3), (40, 0)]], yf=lambda v: '%.1f' % v))

# SQ-C8 中：電解
I, t = 0.60, 50
q = I * t
sq(C, 2, r'下圖顯示一個電解實驗。兩塊電極 X 和 Y 浸在硫酸銅溶液中，並經安培計接到電池。安培計的讀數為 0.60 A。' + EZ,
   r'The figure shows an electrolysis experiment. Two electrodes X and Y are dipped in copper(II) sulphate solution and connected to a battery through an ammeter. The ammeter reads 0.60 A. ' + EN,
   [P(2, 2, r'溶液中的電流由甚麼形成？連接導線中的電流又由甚麼形成？', r'What forms the current in the solution? What forms the current in the connecting wires?',
      r'溶液：正離子和負離子向相反方向移動 \quad 1\\導線：自由電子的移動 \quad 1',
      r'Solution: positive and negative ions moving in opposite directions \quad 1\\Wires: movement of free electrons \quad 1', '1+1'),
    P(1, 1, r'溶液中的正離子向哪一塊電極移動？', r'Towards which electrode do the positive ions in the solution move?',
      r'Y（接到電池負極的電極） \quad 1', r'Y (the electrode connected to the negative terminal) \quad 1', '1'),
    P(2, 2, r'求在 50 s 內通過安培計的電荷及電子數目。', r'Find the charge and the number of electrons passing through the ammeter in 50 s.',
      r'$Q=0.60\times50=%s$ C \quad 1A\\$N=\dfrac{30}{1.60\times10^{-19}}=%s$ \quad 1A' % (sf(q, 2), sci(q / EC, 3)),
      r'$Q=0.60\times50=%s$ C \quad 1A\\$N=\dfrac{30}{1.60\times10^{-19}}=%s$ \quad 1A' % (sf(q, 2), sci(q / EC, 3)), '1A+1A')],
   **figs(beakerfig))

# SQ-C9 中：並聯電路
It, I1 = 1.5, 0.60
I2 = It - I1
sq(C, 2, r'在下圖的電路中，燈泡 L$_1$ 和 L$_2$ 並聯。安培計 A 的讀數為 1.5 A，A$_1$ 的讀數為 0.60 A。' + EZ,
   r'In the circuit shown, lamps L$_1$ and L$_2$ are in parallel. Ammeter A reads 1.5 A and A$_1$ reads 0.60 A. ' + EN,
   [P(2, 2, r'求安培計 A$_2$ 的讀數，並說明所用的原理。', r'Find the reading of ammeter A$_2$ and state the principle used.',
      r'電荷守恆：流入接點的電流等於流出的電流 \quad 1\\$I_2=1.5-0.60=%s$ A \quad 1A' % sf(I2, 2),
      r'Charge is conserved: current into a junction equals current out \quad 1\\$I_2=1.5-0.60=%s$ A \quad 1A' % sf(I2, 2), '1+1A'),
    P(2, 2, r'求在 2.0 分鐘內通過 L$_2$ 的電荷。', r'Find the charge passing through L$_2$ in 2.0 minutes.',
      r'$Q=0.90\times(2.0\times60)$ \quad 1M\\$=%s$ C \quad 1A' % sf(I2 * 120, 3),
      r'$Q=0.90\times(2.0\times60)$ \quad 1M\\$=%s$ C \quad 1A' % sf(I2 * 120, 3), '1M+1A'),
    P(1, 2, r'在相同時間內，流經電池的電子數目是流經 L$_1$ 的多少倍？', r'In the same time, how many times as many electrons flow through the battery as through L$_1$?',
      r'$\dfrac{1.5}{0.60}=%s$ 倍 \quad 1A' % sf(It / I1, 2), r'$\dfrac{1.5}{0.60}=%s$ times \quad 1A' % sf(It / I1, 2), '1A')],
   **figs(c_par, b2=r'A$_2$'))

# SQ-C10 中：電子束
n = 2.5e14
I = n * EC
sq(C, 2, r'在一支真空電子管中，電子由左向右射向螢光屏，每秒有 $2.5\times10^{14}$ 粒電子打在螢光屏上。' + EZ,
   r'In a vacuum electron tube, electrons travel from left to right towards a fluorescent screen. $2.5\times10^{14}$ electrons hit the screen every second. ' + EN,
   [P(2, 2, r'求電子束的電流，答案以 $\mu$A 表示。', r'Find the current of the electron beam in $\mu$A.',
      r'$I=(2.5\times10^{14})(1.60\times10^{-19})=%s$ A \quad 1M\\$=%s$ $\mu$A \quad 1A' % (sci(I, 2), sf(I * 1e6, 2)),
      r'$I=(2.5\times10^{14})(1.60\times10^{-19})=%s$ A \quad 1M\\$=%s$ $\mu$A \quad 1A' % (sci(I, 2), sf(I * 1e6, 2)), '1M+1A'),
    P(1, 1, r'電子束中慣常電流的方向是甚麼？', r'What is the direction of the conventional current in the beam?',
      r'由右向左（與電子移動方向相反） \quad 1', r'From right to left (opposite to the motion of the electrons) \quad 1', '1'),
    P(1, 2, r'求在 10 分鐘內到達螢光屏的電荷。', r'Find the charge reaching the screen in 10 minutes.',
      r'$Q=It=(%s)(600)=%s$ C \quad 1A' % (sci(I, 2), sci(I * 600, 2)),
      r'$Q=It=(%s)(600)=%s$ C \quad 1A' % (sci(I, 2), sci(I * 600, 2)), '1A'),
    P(1, 2, r'一名學生說：「電子管內沒有導線，所以沒有電流。」這說法是否正確？解釋你的答案。', r'A student says, ‘There is no wire inside the tube, so there is no current.’ Is this correct? Explain your answer.',
      r'不正確；電流是電荷的流動，真空中移動的電子束亦構成電流 \quad 1',
      r'No; a current is a flow of charge, and a beam of moving electrons in a vacuum is a current \quad 1', '1')])

# SQ-C11 中：數據表比較三個電器
data = [('X', 0.80, 15), ('Y', 0.45, 25), ('Z', 2.0, 5.5)]
qq = {k: I * m * 60 for k, I, m in data}
sq(C, 2, r'下表列出三個電器 X、Y、Z 的電流及使用時間。' + EZ,
   r'The table shows the current in each of three appliances X, Y and Z and the time for which each is used. ' + EN,
   [P(3, 3, r'求通過每個電器的電荷。', r'Find the charge passing through each appliance.',
      r'$Q_X=0.80\times900=%s$ C \quad 1A\\$Q_Y=0.45\times1500=%s$ C \quad 1A\\$Q_Z=2.0\times330=%s$ C \quad 1A' % (sf(qq['X'], 3), sf(qq['Y'], 3), sf(qq['Z'], 3)),
      r'$Q_X=0.80\times900=%s$ C \quad 1A\\$Q_Y=0.45\times1500=%s$ C \quad 1A\\$Q_Z=2.0\times330=%s$ C \quad 1A' % (sf(qq['X'], 3), sf(qq['Y'], 3), sf(qq['Z'], 3)), '1A+1A+1A'),
    P(1, 1, r'哪一個電器有最多電荷通過？', r'Through which appliance does the most charge pass?',
      r'X \quad 1', r'X \quad 1', '1'),
    P(2, 2, r'求通過 Z 的電子數目。', r'Find the number of electrons passing through Z.',
      r'$N=\dfrac{660}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % sci(qq['Z'] / EC, 2),
      r'$N=\dfrac{660}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % sci(qq['Z'] / EC, 2), '1M+1A')],
   fig_zh=table('zh', [('電器', ['X', 'Y', 'Z']), ('電流', ['0.80 A', '450 mA', '2.0 A']), ('時間', ['15 min', '25 min', '5.5 min'])], cw=1.6, hw=1.6),
   fig_en=table('en', [('Appliance', ['X', 'Y', 'Z']), ('Current', ['0.80 A', '450 mA', '2.0 A']), ('Time', ['15 min', '25 min', '5.5 min'])], cw=1.6, hw=2.0))
assert qq['X'] > qq['Y'] > qq['Z']

# SQ-C12 中：兩階段充電
q = 3.0 * 1200 + 1.0 * 2400
Iav = q / 3600
sq(C, 2, r'一部手機以「快速充電」模式充電：首 20 分鐘的電流為 3.0 A，其後 40 分鐘的電流為 1.0 A。',
   r'A mobile phone is charged in ‘fast-charging’ mode: the current is 3.0 A for the first 20 minutes and 1.0 A for the next 40 minutes.',
   [P(2, 3, r'求這 60 分鐘內輸送的總電荷。', r'Find the total charge delivered in these 60 minutes.',
      r'$Q=3.0\times1200+1.0\times2400$ \quad 1M\\$=%s$ C \quad 1A' % sf(q, 2),
      r'$Q=3.0\times1200+1.0\times2400$ \quad 1M\\$=%s$ C \quad 1A' % sf(q, 2), '1M+1A'),
    P(1, 2, r'求這 60 分鐘內的平均電流。', r'Find the average current over these 60 minutes.',
      r'$I_\text{平均}=\dfrac{6000}{3600}=%s$ A \quad 1A' % sf(Iav, 3), r'$I_\text{av}=\dfrac{6000}{3600}=%s$ A \quad 1A' % sf(Iav, 3), '1A'),
    P(1, 2, r'一名學生認為平均電流是 $\dfrac{3.0+1.0}{2}=2.0$ A。解釋為何這是錯的。', r'A student thinks that the average current is $\dfrac{3.0+1.0}{2}=2.0$ A. Explain why this is wrong.',
      r'兩個電流維持的時間不同（1.0 A 維持較久），平均電流應以總電荷除以總時間計算 \quad 1',
      r'The two currents last for different times (1.0 A lasts longer), so the average must be total charge divided by total time \quad 1', '1')])

# SQ-C13 中：金屬球收集電子
I, t = 5.0e-9, 20
q = I * t
sq(C, 2, r'一個放在真空中的絕緣金屬球被一束電子射中，電子全部留在球上。電子束的電流為 5.0 nA，射了 20 s。' + EZ,
   r'An insulated metal sphere in a vacuum is hit by a beam of electrons, all of which stay on the sphere. The beam current is 5.0 nA and the beam is on for 20 s. ' + EN,
   [P(2, 2, r'求金屬球所得電荷的量值。', r'Find the magnitude of the charge gained by the sphere.',
      r'$Q=It=(5.0\times10^{-9})(20)$ \quad 1M\\$=%s$ C \quad 1A' % sci(q, 2),
      r'$Q=It=(5.0\times10^{-9})(20)$ \quad 1M\\$=%s$ C \quad 1A' % sci(q, 2), '1M+1A'),
    P(1, 2, r'求射到球上的電子數目。', r'Find the number of electrons that hit the sphere.',
      r'$N=\dfrac{%s}{1.60\times10^{-19}}=%s$ \quad 1A' % (sci(q, 2), sci(q / EC, 3)),
      r'$N=\dfrac{%s}{1.60\times10^{-19}}=%s$ \quad 1A' % (sci(q, 2), sci(q / EC, 3)), '1A'),
    P(1, 1, r'金屬球帶正電還是負電？', r'Is the sphere positively or negatively charged?',
      r'負電 \quad 1', r'Negatively \quad 1', '1')])

# SQ-C14 中：階梯 I–t 線圖
q1, q2 = 0.20 * 10, 0.50 * 15
qt = q1 + q2
t4 = 10 + (4.0 - q1) / 0.50
sq(C, 2, r'下圖顯示流經一部攪拌機的電流 $I$ 隨時間 $t$ 的變化。',
   r'The graph shows how the current $I$ in a blender varies with time $t$.',
   [P(2, 2, r'求在 $t=0$ 至 $t=30$ s 內通過攪拌機的總電荷。', r'Find the total charge passing through the blender from $t=0$ to $t=30$ s.',
      r'$Q=0.20\times10+0.50\times15$ \quad 1M\\$=%s$ C \quad 1A' % sf(qt, 2),
      r'$Q=0.20\times10+0.50\times15$ \quad 1M\\$=%s$ C \quad 1A' % sf(qt, 2), '1M+1A'),
    P(2, 2, r'在甚麼時刻共有 4.0 C 的電荷通過了攪拌機？', r'At what time has a total of 4.0 C of charge passed through the blender?',
      r'首 10 s 只有 2.0 C；其餘 2.0 C 需時 $\dfrac{2.0}{0.50}=4.0$ s \quad 1M\\$t=%s$ s \quad 1A' % sf(t4, 2),
      r'Only 2.0 C passes in the first 10 s; the remaining 2.0 C takes $\dfrac{2.0}{0.50}=4.0$ s \quad 1M\\$t=%s$ s \quad 1A' % sf(t4, 2), '1M+1A'),
    P(1, 2, r'求在這 30 s 內的平均電流。', r'Find the average current over these 30 s.',
      r'$\dfrac{9.5}{30}=%s$ A \quad 1A' % sf(qt / 30, 2), r'$\dfrac{9.5}{30}=%s$ A \quad 1A' % sf(qt / 30, 2), '1A')],
   **figs(graph, 30, 5, 0.6, 0.1, r'$t$ / s', r'$I$ / A', [[(0, 0.2), (10, 0.2), (10, 0.5), (25, 0.5), (25, 0), (30, 0)]], yf=lambda v: '%.1f' % v))

# SQ-C15 中：P、Q 兩點
N, t = 3.0e19, 12
I = N * EC / t
sq(C, 2, r'在下圖的電路中，P 和 Q 是導線上的兩點。開關 S 閉合後，在 12 s 內有 $3.0\times10^{19}$ 粒電子通過 P。' + EZ,
   r'In the circuit shown, P and Q are two points on the wires. After switch S is closed, $3.0\times10^{19}$ electrons pass P in 12 s. ' + EN,
   [P(1, 1, r'在 P 點，電子是向上還是向下移動？', r'At P, do the electrons move upwards or downwards?',
      r'向上（電子在外電路由負極流向正極，即在 P 點向上流回正極） \quad 1',
      r'Upwards (electrons flow from the negative terminal round the external circuit back to the positive terminal, i.e. upwards at P) \quad 1', '1'),
    P(2, 2, r'求安培計的讀數。', r'Find the reading of the ammeter.',
      r'$I=\dfrac{(3.0\times10^{19})(1.60\times10^{-19})}{12}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I, 2),
      r'$I=\dfrac{(3.0\times10^{19})(1.60\times10^{-19})}{12}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I, 2), '1M+1A'),
    P(2, 2, r'在 12 s 內，有多少粒電子通過 Q？解釋你的答案。', r'How many electrons pass Q in 12 s? Explain your answer.',
      r'$3.0\times10^{19}$ \quad 1\\串聯電路中各點的電流相同（電荷守恆） \quad 1',
      r'$3.0\times10^{19}$ \quad 1\\The current is the same at every point in a series circuit (charge is conserved) \quad 1', '1+1')],
   **figs(c_simple, PQ=True))

# SQ-C16 中：學生錯誤
I, tm = 2.0, 3.0
sq(C, 2, r'一名學生計算 2.0 A 的電流在 3.0 分鐘內通過的電荷，寫道：「$Q=It=2.0\times3.0=6.0$ C」。' + EZ,
   r'A student calculates the charge passing in 3.0 minutes when the current is 2.0 A, and writes: ‘$Q=It=2.0\times3.0=6.0$ C’. ' + EN,
   [P(2, 2, r'指出學生的錯誤，並求正確的電荷。', r"Point out the student’s mistake and find the correct charge.",
      r'時間沒有換算成秒 \quad 1\\$Q=2.0\times180=%s$ C \quad 1A' % sf(I * 180, 2),
      r'The time was not converted to seconds \quad 1\\$Q=2.0\times180=%s$ C \quad 1A' % sf(I * 180, 2), '1+1A'),
    P(1, 2, r'學生的答案是正確答案的幾分之幾？', r"What fraction of the correct answer is the student’s answer?",
      r'$\dfrac{6.0}{360}=\dfrac{1}{60}$ \quad 1A', r'$\dfrac{6.0}{360}=\dfrac{1}{60}$ \quad 1A', '1A'),
    P(2, 2, r'求在這段時間內通過的電子數目。', r'Find the number of electrons passing in this time.',
      r'$N=\dfrac{360}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % sci(360 / EC, 3),
      r'$N=\dfrac{360}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % sci(360 / EC, 3), '1M+1A')])

# SQ-C17 難：電圍欄脈衝
Ip, tp, T = 4.0, 3.0e-3, 1.2
qp = Ip * tp
Iav = qp / T
sq(C, 3, r'一個農場的電圍欄每 1.2 s 發出一個電流脈衝。每個脈衝維持 3.0 ms，脈衝期間的電流為 4.0 A，脈衝之間沒有電流。' + EZ,
   r'An electric fence on a farm produces one current pulse every 1.2 s. Each pulse lasts 3.0 ms with a current of 4.0 A, and there is no current between pulses. ' + EN,
   [P(2, 2, r'求每個脈衝輸送的電荷。', r'Find the charge delivered by each pulse.',
      r'$Q=It=4.0\times(3.0\times10^{-3})$ \quad 1M\\$=%s$ C \quad 1A' % sci(qp, 2),
      r'$Q=It=4.0\times(3.0\times10^{-3})$ \quad 1M\\$=%s$ C \quad 1A' % sci(qp, 2), '1M+1A'),
    P(1, 2, r'求每個脈衝中的電子數目。', r'Find the number of electrons in each pulse.',
      r'$N=\dfrac{%s}{1.60\times10^{-19}}=%s$ \quad 1A' % (sci(qp, 2), sci(qp / EC, 2)),
      r'$N=\dfrac{%s}{1.60\times10^{-19}}=%s$ \quad 1A' % (sci(qp, 2), sci(qp / EC, 2)), '1A'),
    P(2, 2, r'求電圍欄的平均電流。', r'Find the average current of the fence.',
      r'每 1.2 s 輸送 $%s$ C \quad 1M\\$I_\text{平均}=\dfrac{%s}{1.2}=%s$ A（%s mA） \quad 1A' % (sci(qp, 2), sci(qp, 2), sci(Iav, 2), sf(Iav * 1e3, 2)),
      r'$%s$ C is delivered every 1.2 s \quad 1M\\$I_\text{av}=\dfrac{%s}{1.2}=%s$ A (%s mA) \quad 1A' % (sci(qp, 2), sci(qp, 2), sci(Iav, 2), sf(Iav * 1e3, 2)), '1M+1A'),
    P(1, 2, r'解釋為何平均電流遠小於脈衝期間的電流。', r'Explain why the average current is much smaller than the current during a pulse.',
      r'每個脈衝只維持極短時間（3.0 ms），在 1.2 s 內其餘時間都沒有電流 \quad 1',
      r'Each pulse lasts only a very short time (3.0 ms); for the rest of each 1.2 s there is no current \quad 1', '1')])

# SQ-C18 難：由電荷求時間 T
q1 = 0.5 * 4 * 0.8
T = 4 + (12 - q1) / 0.8
sq(C, 3, r'一部電動工具開動後，電流 $I$ 在首 4.0 s 內由零均勻增加至 0.80 A，然後維持在 0.80 A，直至在時刻 $T$ 關掉工具，如下圖所示（不按比例）。由開動至關掉，共有 12 C 的電荷通過工具。',
   r'After a power tool is switched on, its current $I$ increases uniformly from zero to 0.80 A in the first 4.0 s, then stays at 0.80 A until the tool is switched off at time $T$, as shown in the graph (not to scale). A total of 12 C of charge passes through the tool from switching on to switching off.',
   [P(1, 2, r'求在首 4.0 s 內通過工具的電荷。', r'Find the charge passing through the tool in the first 4.0 s.',
      r'$\dfrac{1}{2}(4.0)(0.80)=%s$ C \quad 1A' % sf(q1, 2), r'$\dfrac{1}{2}(4.0)(0.80)=%s$ C \quad 1A' % sf(q1, 2), '1A'),
    P(2, 3, r'求 $T$。', r'Find $T$.',
      r'$0.80(T-4.0)=12-1.6$ \quad 1M\\$T=%s$ s \quad 1A' % sf(T, 3),
      r'$0.80(T-4.0)=12-1.6$ \quad 1M\\$T=%s$ s \quad 1A' % sf(T, 3), '1M+1A'),
    P(1, 2, r'求由開動至關掉期間的平均電流。', r'Find the average current from switching on to switching off.',
      r'$\dfrac{12}{%s}=%s$ A \quad 1A' % (sf(T, 3), sf(12 / T, 3)), r'$\dfrac{12}{%s}=%s$ A \quad 1A' % (sf(T, 3), sf(12 / T, 3)), '1A'),
    P(1, 2, r'若工具一開動電流便立即是 0.80 A，要輸送同樣的 12 C 電荷，工具需運作多久？', r'If the current were 0.80 A immediately after switching on, how long would the tool need to run to deliver the same 12 C?',
      r'$\dfrac{12}{0.80}=%s$ s \quad 1A' % sf(12 / 0.8, 2), r'$\dfrac{12}{0.80}=%s$ s \quad 1A' % sf(12 / 0.8, 2), '1A')],
   fig_zh=PIC + r'\draw[%s] (0,0) -- (6.2,0) node[right] {$t$ / s}; \draw[%s] (0,0) -- (0,2.6) node[above] {$I$ / A};' % (AR, AR)
   + r'\draw[very thick] (0,0) -- (1.6,1.8) -- (5.0,1.8) -- (5.0,0); \draw[dashed] (0,1.8) -- (1.6,1.8) (1.6,0) -- (1.6,1.8);'
   + r'\node[left] at (0,1.8) {0.80}; \node[below] at (1.6,0) {4.0}; \node[below] at (5.0,0) {$T$}; \node[below left] at (0,0) {0};' + END,
   fig_en=PIC + r'\draw[%s] (0,0) -- (6.2,0) node[right] {$t$ / s}; \draw[%s] (0,0) -- (0,2.6) node[above] {$I$ / A};' % (AR, AR)
   + r'\draw[very thick] (0,0) -- (1.6,1.8) -- (5.0,1.8) -- (5.0,0); \draw[dashed] (0,1.8) -- (1.6,1.8) (1.6,0) -- (1.6,1.8);'
   + r'\node[left] at (0,1.8) {0.80}; \node[below] at (1.6,0) {4.0}; \node[below] at (5.0,0) {$T$}; \node[below left] at (0,0) {0};' + END)
assert abs(T - 17) < 1e-9

# SQ-C19 難：溶液中的離子
N, t = 2.5e18, 4.0
qe = N * EC
I = 2 * qe / t
sq(C, 3, r'下圖顯示一條盛有電解質溶液的管。在 4.0 s 內，有 $2.5\times10^{18}$ 個正離子（每個帶電荷 $+e$）向右通過截面 X，同時有 $2.5\times10^{18}$ 個負離子（每個帶電荷 $-e$）向左通過截面 X。' + EZ,
   r'The figure shows a tube containing an electrolyte solution. In 4.0 s, $2.5\times10^{18}$ positive ions (each of charge $+e$) pass the cross-section X to the right, while $2.5\times10^{18}$ negative ions (each of charge $-e$) pass X to the left. ' + EN,
   [P(1, 2, r'求在 4.0 s 內正離子帶過 X 的電荷。', r'Find the charge carried across X by the positive ions in 4.0 s.',
      r'$Q_+=(2.5\times10^{18})(1.60\times10^{-19})=%s$ C \quad 1A' % sf(qe, 2),
      r'$Q_+=(2.5\times10^{18})(1.60\times10^{-19})=%s$ C \quad 1A' % sf(qe, 2), '1A'),
    P(3, 3, r'求通過 X 的電流的量值和方向。', r'Find the magnitude and direction of the current through X.',
      r'負離子向左移動等同正電荷向右移動 \quad 1\\$I=\dfrac{0.40+0.40}{4.0}=%s$ A \quad 1A\\方向向右 \quad 1' % sf(I, 2),
      r'Negative ions moving left are equivalent to positive charge moving right \quad 1\\$I=\dfrac{0.40+0.40}{4.0}=%s$ A \quad 1A\\To the right \quad 1' % sf(I, 2), '1+1A+1'),
    P(1, 2, r'一名學生說：「兩種離子向相反方向移動，電流互相抵消，所以電流為零。」解釋為何這說法是錯的。',
      r'A student says, ‘The two kinds of ions move in opposite directions, so their currents cancel and the current is zero.’ Explain why this is wrong.',
      r'兩種離子帶相反電荷又向相反方向移動，所產生的電流方向相同，應相加而不是抵消 \quad 1',
      r'The ions have opposite charges and move in opposite directions, so the currents they produce are in the same direction and add up instead of cancelling \quad 1', '1')],
   **figs(tubefig))

# SQ-C20 難：三條支路
qx, tx = 9.0, 30
Ix = qx / tx
Iy = 0.20
Iz = 3.0e19 * EC / 20
It = Ix + Iy + Iz
sq(C, 3, r'在下圖的電路中，三個電阻器 X、Y、Z 並聯接到電池組。在 30 s 內有 9.0 C 的電荷通過 X；Y 的電流為 0.20 A；在 20 s 內有 $3.0\times10^{19}$ 粒電子通過 Z。' + EZ,
   r'In the circuit shown, three resistors X, Y and Z are connected in parallel to a battery. 9.0 C of charge passes through X in 30 s; the current in Y is 0.20 A; $3.0\times10^{19}$ electrons pass through Z in 20 s. ' + EN,
   [P(2, 3, r'求 X 和 Z 的電流。', r'Find the currents in X and Z.',
      r'$I_X=\dfrac{9.0}{30}=%s$ A \quad 1A\\$I_Z=\dfrac{(3.0\times10^{19})(1.60\times10^{-19})}{20}=%s$ A \quad 1A' % (sf(Ix, 2), sf(Iz, 2)),
      r'$I_X=\dfrac{9.0}{30}=%s$ A \quad 1A\\$I_Z=\dfrac{(3.0\times10^{19})(1.60\times10^{-19})}{20}=%s$ A \quad 1A' % (sf(Ix, 2), sf(Iz, 2)), '1A+1A'),
    P(1, 2, r'求安培計 A 的讀數。', r'Find the reading of ammeter A.',
      r'$I=0.30+0.20+0.24=%s$ A \quad 1A' % sf(It, 2), r'$I=0.30+0.20+0.24=%s$ A \quad 1A' % sf(It, 2), '1A'),
    P(2, 2, r'需時多久才有 100 C 的電荷流經電池組？', r'How long does it take for 100 C of charge to flow through the battery?',
      r'$t=\dfrac{100}{%s}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(It, 2), sf(100 / It, 3)),
      r'$t=\dfrac{100}{%s}$ \quad 1M\\$=%s$ s \quad 1A' % (sf(It, 2), sf(100 / It, 3)), '1M+1A')],
   **figs(c_par3))

# =====================================================================
# SQ：電壓與能量（10 題）
# =====================================================================
# SQ-V1 易：電筒
v, q = 3.0, 120
sq(V, 1, r'下圖顯示一支電筒的電路。電池組的電壓為 3.0 V。' + EZ,
   r'The figure shows the circuit of a torch. The voltage of the battery is 3.0 V. ' + EN,
   [P(1, 2, r'電池組的電壓為 3.0 V，這是甚麼意思？', r'What is meant by "the voltage of the battery is 3.0 V"?',
      r'電池組給予每 1 C 通過它的電荷 3.0 J 的電能 \quad 1', r'The battery gives 3.0 J of electrical energy to each 1 C of charge passing through it \quad 1', '1'),
    P(2, 2, r'在使用期間，有 120 C 的電荷通過電池組。求電池組提供的電能。', r'While the torch is in use, 120 C of charge passes through the battery. Find the electrical energy supplied by the battery.',
      r'$E=QV=120\times3.0$ \quad 1M\\$=%s$ J \quad 1A' % sf(q * v, 2), r'$E=QV=120\times3.0$ \quad 1M\\$=%s$ J \quad 1A' % sf(q * v, 2), '1M+1A'),
    P(1, 2, r'求電池組給予每粒電子的能量。', r'Find the energy given by the battery to each electron.',
      r'$E=eV=(1.60\times10^{-19})(3.0)=%s$ J \quad 1A' % sci(EC * v, 2), r'$E=eV=(1.60\times10^{-19})(3.0)=%s$ J \quad 1A' % sci(EC * v, 2), '1A')],
   **figs(c_simple, meter=False))

# SQ-V2 易：能量–電荷表
qs = [0, 5.0, 10.0, 15.0, 20.0]
v = 9.0
Es = [x * v for x in qs]
sq(V, 1, r'一名學生量度一個元件在不同電荷通過後所轉換的電能 $E$，結果如下表。',
   r'A student measures the electrical energy $E$ converted by a component after different amounts of charge $Q$ have passed through it. The results are shown in the table.',
   [P(2, 2, r'求元件兩端的電勢差。', r'Find the potential difference across the component.',
      r'$V=\dfrac{E}{Q}=\dfrac{45}{5.0}$ \quad 1M\\$=%s$ V \quad 1A' % sf(v, 2), r'$V=\dfrac{E}{Q}=\dfrac{45}{5.0}$ \quad 1M\\$=%s$ V \quad 1A' % sf(v, 2), '1M+1A'),
    P(1, 2, r'當 32 C 的電荷通過元件時，元件轉換了多少電能？', r'How much electrical energy is converted when 32 C of charge passes through the component?',
      r'$E=32\times9.0=%s$ J \quad 1A' % sf(32 * v, 3), r'$E=32\times9.0=%s$ J \quad 1A' % sf(32 * v, 3), '1A'),
    P(1, 2, r'若以 $E$ 為縱軸、$Q$ 為橫軸作圖，線圖的斜率代表甚麼？', r'If $E$ is plotted against $Q$, what does the slope of the graph represent?',
      r'元件兩端的電勢差 \quad 1', r'The potential difference across the component \quad 1', '1')],
   **tbl([((r'$Q$ / C', r'$Q$ / C'), ['%.1f' % x if x else '0' for x in qs]), ((r'$E$ / J', r'$E$ / J'), ['%g' % x for x in Es])]))

# SQ-V3 易：電熨斗
v, I, t = 220, 4.5, 10 * 60
q = I * t
sq(V, 1, r'一個電熨斗接到 220 V 的電源，流經它的電流為 4.5 A。電熨斗使用了 10 分鐘。',
   r'An electric iron is connected to a 220 V supply and the current in it is 4.5 A. The iron is used for 10 minutes.',
   [P(2, 2, r'求在 10 分鐘內通過電熨斗的電荷。', r'Find the charge passing through the iron in 10 minutes.',
      r'$Q=It=4.5\times600$ \quad 1M\\$=%s$ C \quad 1A' % sf(q, 3), r'$Q=It=4.5\times600$ \quad 1M\\$=%s$ C \quad 1A' % sf(q, 3), '1M+1A'),
    P(2, 2, r'求電熨斗在這段時間內轉換的電能。', r'Find the electrical energy converted by the iron in this time.',
      r'$E=QV=2700\times220$ \quad 1M\\$=%s$ J \quad 1A' % sci(q * v, 3), r'$E=QV=2700\times220$ \quad 1M\\$=%s$ J \quad 1A' % sci(q * v, 3), '1M+1A'),
    P(1, 1, r'電熨斗主要把電能轉換成哪一種能量？', r'Into which form of energy does the iron mainly convert electrical energy?',
      r'內能（熱） \quad 1', r'Internal energy (heat) \quad 1', '1')])

# SQ-V4 中：串聯 L、R 及伏特計
vb, vl, I, t = 9.0, 6.0, 0.30, 120
sq(V, 2, r'在下圖的電路中，燈泡 L 和電阻器 R 串聯接到電池組。電池組兩端的電勢差保持在 9.0 V，伏特計 V$_1$ 的讀數為 6.0 V，電路中的電流為 0.30 A。（連接導線所轉換的能量可略去不計。）',
   r'In the circuit shown, lamp L and resistor R are connected in series to a battery. The p.d. across the battery stays at 9.0 V, voltmeter V$_1$ reads 6.0 V and the current in the circuit is 0.30 A. (Energy converted in the connecting wires is negligible.)',
   [P(1, 2, r'求 R 兩端的電勢差。', r'Find the p.d. across R.',
      r'$V_R=9.0-6.0=%s$ V \quad 1A' % sf(vb - vl, 2), r'$V_R=9.0-6.0=%s$ V \quad 1A' % sf(vb - vl, 2), '1A'),
    P(2, 3, r'1 C 電荷繞電路一周時，L 和 R 各轉換多少電能？由此說明能量守恆。', r'When 1 C of charge goes once round the circuit, how much electrical energy is converted by L and by R? Hence explain how energy is conserved.',
      r'L：6.0 J；R：3.0 J \quad 1\\兩者之和 9.0 J 等於電池組給予每庫侖電荷的能量 \quad 1',
      r'L: 6.0 J; R: 3.0 J \quad 1\\Their sum, 9.0 J, equals the energy given to each coulomb by the battery \quad 1', '1+1'),
    P(2, 3, r'求在 2.0 分鐘內 L 轉換的電能。', r'Find the electrical energy converted by L in 2.0 minutes.',
      r'$Q=0.30\times120=36$ C \quad 1M\\$E=36\times6.0=%s$ J \quad 1A' % sf(I * t * vl, 3),
      r'$Q=0.30\times120=36$ C \quad 1M\\$E=36\times6.0=%s$ J \quad 1A' % sf(I * t * vl, 3), '1M+1A')],
   **figs(c_series_V))

# SQ-V5 中：摩打提起重物（結合 B6）
v, I, t, m, h, g = 6.0, 0.50, 8.0, 0.40, 4.0, 9.81
Ee = v * I * t
Ep = m * g * h
eff = Ep / Ee * 100
sq(V, 2, r'一個玩具起重機的摩打兩端的電勢差為 6.0 V，電流為 0.50 A。摩打在 8.0 s 內把 0.40 kg 的重物勻速提升 4.0 m。（$g=9.81$ m s$^{-2}$）',
   r'The p.d. across the motor of a toy crane is 6.0 V and the current is 0.50 A. In 8.0 s the motor lifts a 0.40 kg load at constant speed through 4.0 m. ($g=9.81$ m s$^{-2}$)',
   [P(1, 2, r'求在 8.0 s 內通過摩打的電荷。', r'Find the charge passing through the motor in 8.0 s.',
      r'$Q=0.50\times8.0=%s$ C \quad 1A' % sf(I * t, 2), r'$Q=0.50\times8.0=%s$ C \quad 1A' % sf(I * t, 2), '1A'),
    P(1, 2, r'求摩打在這段時間內所取用的電能。', r'Find the electrical energy taken by the motor in this time.',
      r'$E=QV=4.0\times6.0=%s$ J \quad 1A' % sf(Ee, 2), r'$E=QV=4.0\times6.0=%s$ J \quad 1A' % sf(Ee, 2), '1A'),
    P(2, 3, r'求重物增加的引力勢能及摩打的效率。', r'Find the gain in gravitational potential energy of the load and the efficiency of the motor.',
      r'$E_P=mgh=0.40\times9.81\times4.0=%s$ J \quad 1A\\效率 $=\dfrac{%s}{24}\times100\%%=%s\%%$ \quad 1A' % (sf(Ep, 3), sf(Ep, 3), sf(eff, 3)),
      r'$E_P=mgh=0.40\times9.81\times4.0=%s$ J \quad 1A\\Efficiency $=\dfrac{%s}{24}\times100\%%=%s\%%$ \quad 1A' % (sf(Ep, 3), sf(Ep, 3), sf(eff, 3)), '1A+1A'),
    P(1, 2, r'摩打所取用的電能中，其餘的能量到了哪裏？', r'Where does the rest of the electrical energy taken by the motor go?',
      r'轉換成內能（摩打線圈發熱）及聲能等 \quad 1', r'Converted into internal energy (heating of the motor coil), sound, etc. \quad 1', '1')])

# SQ-V6 中：E–Q 線圖
vx, vy = 240 / 20, 90 / 20
sq(V, 2, r'電荷分別通過兩個元件 X 和 Y。下圖顯示每個元件轉換的電能 $E$ 隨通過它的電荷 $Q$ 的變化。' + EZ,
   r'Charge passes through each of two components X and Y. The graph shows how the electrical energy $E$ converted by each component varies with the charge $Q$ that has passed through it. ' + EN,
   [P(2, 2, r'求 X 和 Y 兩端的電勢差。', r'Find the p.d. across X and across Y.',
      r'$V_X=\dfrac{240}{20}=%s$ V \quad 1A\\$V_Y=\dfrac{90}{20}=%s$ V \quad 1A' % (sf(vx, 2), sf(vy, 2)),
      r'$V_X=\dfrac{240}{20}=%s$ V \quad 1A\\$V_Y=\dfrac{90}{20}=%s$ V \quad 1A' % (sf(vx, 2), sf(vy, 2)), '1A+1A'),
    P(2, 2, r'把 X 和 Y 串聯接到一個電池組，連接導線所轉換的能量可略去不計。電池組兩端的電勢差是多少？解釋你的答案。',
      r'X and Y are connected in series to a battery, and the energy converted in the connecting wires is negligible. What is the p.d. across the battery? Explain your answer.',
      r'每 1 C 電荷在 X、Y 共轉換 $12+4.5$ J，即電池組給予每庫侖的能量 \quad 1\\$V=%s$ V \quad 1A' % sf(vx + vy, 3),
      r'Each 1 C of charge converts $12+4.5$ J in X and Y together, which equals the energy given per coulomb by the battery \quad 1\\$V=%s$ V \quad 1A' % sf(vx + vy, 3), '1+1A'),
    P(1, 2, r'求一粒電子通過 Y 時轉換的電能。', r'Find the electrical energy converted when one electron passes through Y.',
      r'$E=eV_Y=(1.60\times10^{-19})(4.5)=%s$ J \quad 1A' % sci(EC * vy, 2),
      r'$E=eV_Y=(1.60\times10^{-19})(4.5)=%s$ J \quad 1A' % sci(EC * vy, 2), '1A')],
   **figs(graph, 25, 5, 300, 60, r'$Q$ / C', r'$E$ / J', [[(0, 0), (25, 300)], [(0, 0), (25, 112.5)]],
          extra=r'\node[above left] at (3.5,3.6) {X}; \node[below right] at (3.6,1.3) {Y};', d=0.9))

# SQ-V7 中：電動車電池
v, q, th, ekm = 360, 2.0e5, 2.0, 5.4e5
E = v * q
sq(V, 2, r'一部電動車的電池組在充滿電後，可以在 360 V 的電壓下輸出 $2.0\times10^{5}$ C 的電荷。',
   r'When fully charged, the battery pack of an electric car can deliver $2.0\times10^{5}$ C of charge at a voltage of 360 V.',
   [P(2, 2, r'求電池組可以輸出的電能。', r'Find the electrical energy the battery pack can deliver.',
      r'$E=QV=(2.0\times10^{5})(360)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E, 2),
      r'$E=QV=(2.0\times10^{5})(360)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E, 2), '1M+1A'),
    P(2, 2, r'若電池組的電荷在 2.0 小時內穩定地用完，求平均電流。', r'If the charge is used up steadily in 2.0 hours, find the average current.',
      r'$I=\dfrac{2.0\times10^{5}}{2.0\times3600}$ \quad 1M\\$=%s$ A \quad 1A' % sf(q / (th * 3600), 3),
      r'$I=\dfrac{2.0\times10^{5}}{2.0\times3600}$ \quad 1M\\$=%s$ A \quad 1A' % sf(q / (th * 3600), 3), '1M+1A'),
    P(1, 2, r'電動車每行駛 1 km 需要 $5.4\times10^{5}$ J 的電能。估計電動車充滿電後可行駛的距離。', r'The car needs $5.4\times10^{5}$ J of electrical energy for every 1 km travelled. Estimate the distance the car can travel on a full charge.',
      r'$\dfrac{%s}{5.4\times10^{5}}=%s$ km \quad 1A' % (sci(E, 2), sf(E / ekm, 3)),
      r'$\dfrac{%s}{5.4\times10^{5}}=%s$ km \quad 1A' % (sci(E, 2), sf(E / ekm, 3)), '1A')])

# SQ-V8 中：浸沒式電熱器加熱水（結合 A3）
v, I, t, m, c = 12, 4.0, 5.0 * 60, 0.50, 4200
q = I * t
E = q * v
dT = E / (m * c)
sq(V, 2, r'下圖顯示一個浸沒式電熱器放在盛有 0.50 kg 水的燒杯中。電熱器兩端的電勢差為 12 V，電流為 4.0 A，加熱了 5.0 分鐘。（水的比熱容 $=4200$ J kg$^{-1}$ °C$^{-1}$）',
   r'The figure shows an immersion heater placed in a beaker containing 0.50 kg of water. The p.d. across the heater is 12 V, the current is 4.0 A and it heats the water for 5.0 minutes. (Specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$)',
   [P(1, 2, r'求通過電熱器的電荷。', r'Find the charge passing through the heater.',
      r'$Q=4.0\times300=%s$ C \quad 1A' % sf(q, 3), r'$Q=4.0\times300=%s$ C \quad 1A' % sf(q, 3), '1A'),
    P(1, 2, r'求電熱器轉換的電能。', r'Find the electrical energy converted by the heater.',
      r'$E=QV=1200\times12=%s$ J \quad 1A' % sf(E, 3), r'$E=QV=1200\times12=%s$ J \quad 1A' % sf(E, 3), '1A'),
    P(2, 3, r'假設所有電能都被水吸收，求水溫的上升。', r'Assuming all the electrical energy is absorbed by the water, find the rise in temperature of the water.',
      r'$\Delta T=\dfrac{E}{mc}=\dfrac{14\,400}{0.50\times4200}$ \quad 1M\\$=%s$ °C \quad 1A' % sf(dT, 3),
      r'$\Delta T=\dfrac{E}{mc}=\dfrac{14\,400}{0.50\times4200}$ \quad 1M\\$=%s$ °C \quad 1A' % sf(dT, 3), '1M+1A'),
    P(1, 2, r'實際量得的溫度上升比 (c) 的答案小。寫出一個原因。', r'The measured temperature rise is smaller than the answer to (c). Give one reason.',
      r'有熱散失到周圍環境／燒杯和電熱器本身也吸收了熱 \quad 1', r'Heat is lost to the surroundings / the beaker and the heater also absorb heat \quad 1', '1')],
   **figs(heaterfig))

# SQ-V9 難：電子槍
v, I = 1500, 0.20e-3
Ee = EC * v
n = I / EC
sq(V, 3, r'在一支真空電子管中，電子由靜止開始，經 1500 V 的電壓加速後打在螢光屏上。電子束的電流為 0.20 mA。' + EZ,
   r'In a vacuum electron tube, electrons start from rest, are accelerated through a voltage of 1500 V and then hit a fluorescent screen. The beam current is 0.20 mA. ' + EN,
   [P(1, 2, r'求每粒電子所得的能量。', r'Find the energy gained by each electron.',
      r'$E=eV=(1.60\times10^{-19})(1500)=%s$ J \quad 1A' % sci(Ee, 2), r'$E=eV=(1.60\times10^{-19})(1500)=%s$ J \quad 1A' % sci(Ee, 2), '1A'),
    P(1, 2, r'求每秒打在螢光屏上的電子數目。', r'Find the number of electrons hitting the screen per second.',
      r'$N=\dfrac{0.20\times10^{-3}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(n, 3), r'$N=\dfrac{0.20\times10^{-3}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(n, 3), '1A'),
    P(2, 2, r'求每秒由電子帶到螢光屏的能量。', r'Find the energy carried to the screen by the electrons per second.',
      r'每秒能量 $=N\times eV$ 或 $QV=(0.20\times10^{-3})(1500)$ \quad 1M\\$=%s$ J \quad 1A' % sf(I * v, 2),
      r'Energy per second $=N\times eV$ or $QV=(0.20\times10^{-3})(1500)$ \quad 1M\\$=%s$ J \quad 1A' % sf(I * v, 2), '1M+1A'),
    P(2, 3, r'若加速電壓增至 3000 V，而電子束的電流不變，(c) 的答案會怎樣改變？解釋你的答案。', r'If the accelerating voltage is increased to 3000 V while the beam current stays the same, how will the answer to (c) change? Explain your answer.',
      r'變為兩倍（%s J） \quad 1\\每秒到達的電子數目不變，但每粒電子得到的能量加倍 \quad 1' % sf(I * 3000, 2),
      r'It doubles (%s J) \quad 1\\The number of electrons arriving per second is unchanged, but each electron gains twice the energy \quad 1' % sf(I * 3000, 2), '1+1')])

# SQ-V10 難：混合電路
emf, v3, It, I1 = 12.0, 8.0, 0.60, 0.25
v1 = emf - v3
I2 = It - I1
sq(V, 3, r'在下圖的電路中，電池組的電壓為 12 V，內電阻可略去不計。燈泡 L$_1$ 和 L$_2$ 並聯，再與燈泡 L$_3$ 串聯。伏特計 V 的讀數為 8.0 V，安培計 A 的讀數為 0.60 A，A$_1$ 的讀數為 0.25 A。（連接導線所轉換的能量可略去不計。）',
   r'In the circuit shown, the battery has a voltage of 12 V and negligible internal resistance. Lamps L$_1$ and L$_2$ are in parallel, and the combination is in series with lamp L$_3$. Voltmeter V reads 8.0 V, ammeter A reads 0.60 A and A$_1$ reads 0.25 A. (Energy converted in the connecting wires is negligible.)',
   [P(1, 2, r'求 L$_1$ 兩端的電勢差。', r'Find the p.d. across L$_1$.',
      r'$V_1=12-8.0=%s$ V \quad 1A' % sf(v1, 2), r'$V_1=12-8.0=%s$ V \quad 1A' % sf(v1, 2), '1A'),
    P(2, 3, r'求在 1 分鐘內 L$_2$ 轉換的電能。', r'Find the electrical energy converted by L$_2$ in 1 minute.',
      r'$I_2=0.60-0.25=0.35$ A，$Q=0.35\times60=21$ C \quad 1M\\$E=21\times4.0=%s$ J \quad 1A' % sf(I2 * 60 * v1, 2),
      r'$I_2=0.60-0.25=0.35$ A, $Q=0.35\times60=21$ C \quad 1M\\$E=21\times4.0=%s$ J \quad 1A' % sf(I2 * 60 * v1, 2), '1M+1A'),
    P(3, 4, r'求在 1 分鐘內電池組提供的電能，並證明它等於三個燈泡所轉換的電能之和。', r'Find the electrical energy supplied by the battery in 1 minute, and show that it equals the total energy converted by the three lamps.',
      r'電池組：$E=(0.60\times60)(12)=%s$ J \quad 1A\\L$_1$：$(0.25\times60)(4.0)=%s$ J；L$_3$：$(0.60\times60)(8.0)=%s$ J \quad 1A\\$%s+%s+%s=%s$ J，與電池組提供的相同 \quad 1' % (
          sf(It * 60 * emf, 3), sf(I1 * 60 * v1, 2), sf(It * 60 * v3, 3), sf(I1 * 60 * v1, 2), sf(I2 * 60 * v1, 2), sf(It * 60 * v3, 3), sf(It * 60 * emf, 3)),
      r'Battery: $E=(0.60\times60)(12)=%s$ J \quad 1A\\L$_1$: $(0.25\times60)(4.0)=%s$ J; L$_3$: $(0.60\times60)(8.0)=%s$ J \quad 1A\\$%s+%s+%s=%s$ J, the same as that supplied by the battery \quad 1' % (
          sf(It * 60 * emf, 3), sf(I1 * 60 * v1, 2), sf(It * 60 * v3, 3), sf(I1 * 60 * v1, 2), sf(I2 * 60 * v1, 2), sf(It * 60 * v3, 3), sf(It * 60 * emf, 3)), '1A+1A+1')],
   **figs(c_mixed))
assert abs(I1 * 60 * v1 + I2 * 60 * v1 + It * 60 * v3 - It * 60 * emf) < 1e-9

# =====================================================================
# S 短計算：電流與電荷（13 題）
# =====================================================================
I, t = 0.45, 8.0 * 60
s(C, 1, 2, 3, r'0.45 A 的穩定電流流經一部風扇 8.0 分鐘。求通過風扇的電荷。',
  r'A steady current of 0.45 A flows through a fan for 8.0 minutes. Find the charge passing through the fan.',
  r'$Q=It=0.45\times(8.0\times60)$ \quad 1M\\$=%s$ C \quad 1A' % sf(I * t, 3),
  r'$Q=It=0.45\times(8.0\times60)$ \quad 1M\\$=%s$ C \quad 1A' % sf(I * t, 3))

s(C, 1, 2, 3, r'在 25 s 內，有 75 C 的電荷穩定地通過一個電暖爐。求電暖爐的電流。',
  r'In 25 s, 75 C of charge passes steadily through an electric heater. Find the current in the heater.',
  r'$I=\dfrac{Q}{t}=\dfrac{75}{25}$ \quad 1M\\$=%s$ A \quad 1A' % sf(75 / 25, 2),
  r'$I=\dfrac{Q}{t}=\dfrac{75}{25}$ \quad 1M\\$=%s$ A \quad 1A' % sf(75 / 25, 2))

s(C, 1, 2, 3, r'一條導線中有 2.4 C 的電荷通過某一截面。求通過該截面的電子數目。' + EZ,
  r'A charge of 2.4 C passes a cross-section of a wire. Find the number of electrons passing the cross-section. ' + EN,
  r'$N=\dfrac{Q}{e}=\dfrac{2.4}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % sci(2.4 / EC, 2),
  r'$N=\dfrac{Q}{e}=\dfrac{2.4}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % sci(2.4 / EC, 2))

N, t = 6.0e18, 2.0
s(C, 1, 2, 3, r'在 2.0 s 內，有 $6.0\times10^{18}$ 粒電子通過一個燈泡的燈絲。求燈泡的電流。' + EZ,
  r'In 2.0 s, $6.0\times10^{18}$ electrons pass through the filament of a lamp. Find the current in the lamp. ' + EN,
  r'$Q=Ne=(6.0\times10^{18})(1.60\times10^{-19})=0.96$ C \quad 1M\\$I=\dfrac{0.96}{2.0}=%s$ A \quad 1A' % sf(N * EC / t, 2),
  r'$Q=Ne=(6.0\times10^{18})(1.60\times10^{-19})=0.96$ C \quad 1M\\$I=\dfrac{0.96}{2.0}=%s$ A \quad 1A' % sf(N * EC / t, 2))

N, I = 1.0e21, 0.250
q = N * EC
s(C, 2, 2, 3, r'一個電器的電流為 250 mA。要有 $1.0\times10^{21}$ 粒電子流經電器，需時多久？' + EZ,
  r'The current in an appliance is 250 mA. How long does it take for $1.0\times10^{21}$ electrons to flow through the appliance? ' + EN,
  r'$Q=Ne=160$ C \quad 1M\\$t=\dfrac{160}{0.250}=%s$ s \quad 1A' % sf(q / I, 3),
  r'$Q=Ne=160$ C \quad 1M\\$t=\dfrac{160}{0.250}=%s$ s \quad 1A' % sf(q / I, 3))

q6 = 0.5 * 16 * 0.50
s(C, 2, 2, 3, r'下圖顯示流經一個電器的電流 $I$ 隨時間 $t$ 的變化。求在這 16 s 內通過電器的電荷。',
  r'The graph shows how the current $I$ in an appliance varies with time $t$. Find the charge passing through the appliance in these 16 s.',
  r'電荷 = 線圖下的面積 $=\dfrac{1}{2}(16)(0.50)$ \quad 1M\\$=%s$ C \quad 1A' % sf(q6, 2),
  r'Charge = area under the graph $=\dfrac{1}{2}(16)(0.50)$ \quad 1M\\$=%s$ C \quad 1A' % sf(q6, 2),
  **figs(graph, 18, 2, 0.6, 0.1, r'$t$ / s', r'$I$ / A', [[(0, 0), (6, 0.5), (16, 0)]], d=0.6, yf=lambda v: '%.1f' % v))

Iin, I1 = 2.0, 0.80
n = (Iin - I1) / EC
s(C, 2, 2, 3, r'2.0 A 的電流流入電路中的一個接點，再分成兩條支路。其中一條支路的電流為 0.80 A。求每秒流經另一條支路的電子數目。' + EZ,
  r'A current of 2.0 A flows into a junction in a circuit and divides into two branches. The current in one branch is 0.80 A. Find the number of electrons flowing through the other branch per second. ' + EN,
  r'$I_2=2.0-0.80=1.2$ A \quad 1M\\$N=\dfrac{1.2}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(n, 2),
  r'$I_2=2.0-0.80=1.2$ A \quad 1M\\$N=\dfrac{1.2}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(n, 2))

I, t = 15e-6, 60
s(C, 2, 2, 3, r'一束電子射向一塊金屬靶，電子束的電流為 15 $\mu$A。求在 1 分鐘內射到靶上的電子數目。' + EZ,
  r'A beam of electrons is directed at a metal target. The beam current is 15 $\mu$A. Find the number of electrons hitting the target in 1 minute. ' + EN,
  r'$Q=(15\times10^{-6})(60)=9.0\times10^{-4}$ C \quad 1M\\$N=\dfrac{9.0\times10^{-4}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(I * t / EC, 3),
  r'$Q=(15\times10^{-6})(60)=9.0\times10^{-4}$ C \quad 1M\\$N=\dfrac{9.0\times10^{-4}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(I * t / EC, 3))

I = 1.5e-6
q = I * 365 * 86400
s(C, 2, 2, 3, r'一隻電子手錶的電流為 1.5 $\mu$A。求一年（365 日）內通過手錶電路的電荷。',
  r'The current in an electronic watch is 1.5 $\mu$A. Find the charge passing through the circuit of the watch in one year (365 days).',
  r'$t=365\times24\times3600=3.1536\times10^{7}$ s \quad 1M\\$Q=(1.5\times10^{-6})(3.1536\times10^{7})=%s$ C \quad 1A' % sf(q, 3),
  r'$t=365\times24\times3600=3.1536\times10^{7}$ s \quad 1M\\$Q=(1.5\times10^{-6})(3.1536\times10^{7})=%s$ C \quad 1A' % sf(q, 3))

s(C, 2, 2, 3, r'在 0.50 s 內，電解質溶液中有正離子把 1.2 C 的電荷帶往一個方向，同時有負離子把 0.80 C 的電荷帶往相反方向，通過同一截面。求溶液中的電流。',
  r'In 0.50 s, positive ions in an electrolyte solution carry 1.2 C of charge in one direction across a cross-section, while negative ions carry 0.80 C across the same cross-section in the opposite direction. Find the current in the solution.',
  r'兩種離子產生的電流方向相同，電荷相加：$Q=1.2+0.80=2.0$ C \quad 1M\\$I=\dfrac{2.0}{0.50}=%s$ A \quad 1A' % sf(2.0 / 0.5, 2),
  r'The currents due to the two kinds of ions are in the same direction, so the charges add: $Q=1.2+0.80=2.0$ C \quad 1M\\$I=\dfrac{2.0}{0.50}=%s$ A \quad 1A' % sf(2.0 / 0.5, 2))

f, qs_ = 40, 25e-6
s(C, 3, 3, 4, r'一部火花產生器每秒產生 40 次火花，每次火花帶過 25 $\mu$C 的電荷。求火花產生器的平均電流，以及每次火花中的電子數目。' + EZ,
  r'A spark generator produces 40 sparks per second, and each spark carries 25 $\mu$C of charge. Find the average current of the spark generator and the number of electrons in each spark. ' + EN,
  r'每秒電荷 $=40\times25\times10^{-6}=1.0\times10^{-3}$ C \quad 1M\\平均電流 $=%s$ mA \quad 1A\\$N=\dfrac{25\times10^{-6}}{1.60\times10^{-19}}=%s$ \quad 1A' % (sf(f * qs_ * 1e3, 2), sci(qs_ / EC, 3)),
  r'Charge per second $=40\times25\times10^{-6}=1.0\times10^{-3}$ C \quad 1M\\Average current $=%s$ mA \quad 1A\\$N=\dfrac{25\times10^{-6}}{1.60\times10^{-19}}=%s$ \quad 1A' % (sf(f * qs_ * 1e3, 2), sci(qs_ / EC, 3)))

t1 = (300 - 0.2 * 900) / 0.4
s(C, 3, 3, 4, r'一部充電器先以 0.60 A 的電流充電一段時間 $t_1$，然後改以 0.20 A 繼續充電。整個過程共 15 分鐘，輸送了 300 C 的電荷。求 $t_1$。',
  r'A charger first charges with a current of 0.60 A for a time $t_1$, and then continues at 0.20 A. The whole process takes 15 minutes and delivers 300 C of charge. Find $t_1$.',
  r'$0.60t_1+0.20(900-t_1)=300$ \quad 1M+1M\\$t_1=%s$ s（%s 分鐘） \quad 1A' % (sf(t1, 3), sf(t1 / 60, 2)),
  r'$0.60t_1+0.20(900-t_1)=300$ \quad 1M+1M\\$t_1=%s$ s (%s minutes) \quad 1A' % (sf(t1, 3), sf(t1 / 60, 2)))
assert abs(t1 - 300) < 1e-9

d = 1.5e19 * EC
IA = (5.6 - d) / 2
IB = IA + d
s(C, 3, 3, 4, r'兩條導線 A 和 B 的電流匯合後流入同一條導線，該導線的電流為 5.6 A。每秒流經 B 的電子比流經 A 的多 $1.5\times10^{19}$ 粒。求 A 和 B 的電流。' + EZ,
  r'The currents in two wires A and B join and flow into a single wire, which carries 5.6 A. Every second, $1.5\times10^{19}$ more electrons flow through B than through A. Find the currents in A and B. ' + EN,
  r'$I_B-I_A=(1.5\times10^{19})(1.60\times10^{-19})=2.4$ A \quad 1M\\$I_A+I_B=5.6$ A \quad 1M\\$I_A=%s$ A，$I_B=%s$ A \quad 1A' % (sf(IA, 2), sf(IB, 2)),
  r'$I_B-I_A=(1.5\times10^{19})(1.60\times10^{-19})=2.4$ A \quad 1M\\$I_A+I_B=5.6$ A \quad 1M\\$I_A=%s$ A, $I_B=%s$ A \quad 1A' % (sf(IA, 2), sf(IB, 2)))

# =====================================================================
# S 短計算：電壓與能量（7 題）
# =====================================================================
s(V, 1, 2, 3, r'一個電壓為 3.0 V 的電池組使 50 C 的電荷流經電路。求電池組提供的電能。',
  r'A battery of voltage 3.0 V drives 50 C of charge round a circuit. Find the electrical energy supplied by the battery.',
  r'$E=QV=50\times3.0$ \quad 1M\\$=%s$ J \quad 1A' % sf(150, 3), r'$E=QV=50\times3.0$ \quad 1M\\$=%s$ J \quad 1A' % sf(150, 3))

s(V, 1, 2, 3, r'當 150 C 的電荷通過一個電阻器時，有 1800 J 的電能轉換成內能。求電阻器兩端的電勢差。',
  r'When 150 C of charge passes through a resistor, 1800 J of electrical energy is converted into internal energy. Find the p.d. across the resistor.',
  r'$V=\dfrac{E}{Q}=\dfrac{1800}{150}$ \quad 1M\\$=%s$ V \quad 1A' % sf(1800 / 150, 2), r'$V=\dfrac{E}{Q}=\dfrac{1800}{150}$ \quad 1M\\$=%s$ V \quad 1A' % sf(1800 / 150, 2))

v, I, t = 6.0, 0.40, 5.0 * 60
s(V, 2, 2, 3, r'一個燈泡兩端的電勢差為 6.0 V，電流為 0.40 A。求燈泡在 5.0 分鐘內轉換的電能。',
  r'The p.d. across a lamp is 6.0 V and the current in it is 0.40 A. Find the electrical energy converted by the lamp in 5.0 minutes.',
  r'$Q=0.40\times300=120$ C \quad 1M\\$E=QV=120\times6.0=%s$ J \quad 1A' % sf(v * I * t, 3),
  r'$Q=0.40\times300=120$ C \quad 1M\\$E=QV=120\times6.0=%s$ J \quad 1A' % sf(v * I * t, 3))

N, v = 4.0e20, 9.0
s(V, 2, 2, 3, r'一個電壓為 9.0 V 的電池組推動 $4.0\times10^{20}$ 粒電子流經電路。求電池組給予這些電子的總能量。' + EZ,
  r'A battery of voltage 9.0 V drives $4.0\times10^{20}$ electrons round a circuit. Find the total energy given to these electrons by the battery. ' + EN,
  r'$Q=Ne=(4.0\times10^{20})(1.60\times10^{-19})=64$ C \quad 1M\\$E=QV=64\times9.0=%s$ J \quad 1A' % sf(N * EC * v, 3),
  r'$Q=Ne=(4.0\times10^{20})(1.60\times10^{-19})=64$ C \quad 1M\\$E=QV=64\times9.0=%s$ J \quad 1A' % sf(N * EC * v, 3))

E, v, I = 3600, 24, 2.5
s(V, 2, 3, 4, r'一部 24 V 的電動割草機需要 3600 J 的電能。若電流為 2.5 A，需時多久才可提供這些電能？',
  r'A 24 V electric lawn mower needs 3600 J of electrical energy. If the current is 2.5 A, how long does it take to supply this energy?',
  r'$Q=\dfrac{E}{V}=\dfrac{3600}{24}=150$ C \quad 1M\\$t=\dfrac{Q}{I}=\dfrac{150}{2.5}$ \quad 1M\\$=%s$ s \quad 1A' % sf(E / v / I, 2),
  r'$Q=\dfrac{E}{V}=\dfrac{3600}{24}=150$ C \quad 1M\\$t=\dfrac{Q}{I}=\dfrac{150}{2.5}$ \quad 1M\\$=%s$ s \quad 1A' % sf(E / v / I, 2))

vb, v1, q = 12, 7.5, 30
s(V, 2, 2, 3, r'兩個燈泡 L$_1$ 和 L$_2$ 串聯接到電池組，電池組兩端的電勢差為 12 V，L$_1$ 兩端的電勢差為 7.5 V。當 30 C 的電荷流經電路時，求 L$_2$ 轉換的電能。（連接導線所轉換的能量可略去不計。）',
  r'Two lamps L$_1$ and L$_2$ are connected in series to a battery. The p.d. across the battery is 12 V and the p.d. across L$_1$ is 7.5 V. When 30 C of charge flows round the circuit, find the electrical energy converted by L$_2$. (Energy converted in the connecting wires is negligible.)',
  r'$V_2=12-7.5=4.5$ V \quad 1M\\$E=30\times4.5=%s$ J \quad 1A' % sf(q * (vb - v1), 3),
  r'$V_2=12-7.5=4.5$ V \quad 1M\\$E=30\times4.5=%s$ J \quad 1A' % sf(q * (vb - v1), 3))

v, m, c, dT, t = 24, 0.20, 4200, 15, 300
E = m * c * dT
I = E / v / t
s(V, 3, 3, 4, r'一個 24 V 的電熱器在 5.0 分鐘內把 0.20 kg 的水加熱，水溫上升 15 °C。假設所有電能都被水吸收，求電熱器的電流。（水的比熱容 $=4200$ J kg$^{-1}$ °C$^{-1}$）',
  r'A 24 V heater heats 0.20 kg of water in 5.0 minutes and the temperature of the water rises by 15 °C. Assuming all the electrical energy is absorbed by the water, find the current in the heater. (Specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$)',
  r'$E=mc\Delta T=0.20\times4200\times15=12\,600$ J \quad 1M\\$Q=\dfrac{E}{V}=\dfrac{12\,600}{24}=525$ C \quad 1M\\$I=\dfrac{525}{300}=%s$ A \quad 1A' % sf(I, 3),
  r'$E=mc\Delta T=0.20\times4200\times15=12\,600$ J \quad 1M\\$Q=\dfrac{E}{V}=\dfrac{12\,600}{24}=525$ C \quad 1M\\$I=\dfrac{525}{300}=%s$ A \quad 1A' % sf(I, 3))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    assert kinds == Counter({('current', 'MC'): 33, ('current', 'SQ'): 20, ('current', 'S'): 13,
                             ('voltage', 'MC'): 17, ('voltage', 'SQ'): 10, ('voltage', 'S'): 7}), kinds
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4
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
