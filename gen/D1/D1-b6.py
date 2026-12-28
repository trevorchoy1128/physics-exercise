# D1 新題（批次 D1-b6）：電場強度、庫侖定律
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import random

TOPICS = {'efield': {'zh': '電場強度', 'en': 'Electric field strength'},
          'coul': {'zh': '庫侖定律', 'en': "Coulomb’s law"}}
T = 'efield'

EPS = 8.85e-12
K = 1 / (4 * math.pi * EPS)
E0 = 1.60e-19
ME, MP = 9.11e-31, 1.67e-27
G, g = 6.67e-11, 9.81


def Ef(Q, r):
    return K * Q / r ** 2


def Ff(q1, q2, r):
    return K * q1 * q2 / r ** 2


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    from decimal import Decimal, ROUND_HALF_UP
    if x == 0:
        return '0'
    neg = x < 0
    x = abs(float('%.12g' % x))
    e = math.floor(math.log10(x))
    d = n - 1 - e
    v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    if v >= Decimal(10) ** (e + 1):
        d -= 1
        v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return ('-' if neg else '') + '%.*f' % (max(d, 0), v)


def sci(x, n=3):
    neg = x < 0
    x = abs(x)
    e = math.floor(math.log10(x))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return ('-' if neg else '') + r'%s\times10^{%d}' % (m, e)


def vm(x, n=3):
    """數值的數學式（不含 $）：0.01–10000 用普通寫法，否則科學記數。"""
    if x != 0 and (abs(x) < 0.01 or abs(x) >= 1e4):
        return sci(x, n)
    return sf(x, n)


def V(x, n=3, unit=''):
    return ('$%s$ %s' % (vm(x, n), unit)).strip()


NC = r'N C$^{-1}$'
EPS_ZH = r'（$\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$）'
EPS_EN = r' ($\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$)'
EZ = r'電子電荷 $=-1.60\times10^{-19}$ C'
EE = r'electronic charge $=-1.60\times10^{-19}$ C'
FE = r'$E=\dfrac{Q}{4\pi\varepsilon_0 r^2}$'
FC = r'$F=\dfrac{Q_1Q_2}{4\pi\varepsilon_0 r^2}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.25) (%.3f,%.3f) -- ++(0,0.25);' % (x1, y - 0.12, x2, y - 0.12))


def dimv(x, y1, y2, lab, pos='right'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x, y1, x, y2, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(-0.25,0) (%.3f,%.3f) -- ++(-0.25,0);' % (x + 0.12, y1, x + 0.12, y2))


def chg(x, y, s, top=None, bot=None, r=0.24):
    b = r'\draw[thick,fill=white] (%.3f,%.3f) circle (%.2f); \node at (%.3f,%.3f) {$%s$};' % (x, y, r, x, y, '+' if s > 0 else '-')
    if top:
        b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, y + r, top)
    if bot:
        b += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, y - r, bot)
    return b


def dot(x, y, top=None, bot=None):
    b = r'\fill (%.3f,%.3f) circle (1.8pt);' % (x, y)
    if top:
        b += r'\node[above,inner sep=4pt] at (%.3f,%.3f) {%s};' % (x, y, top)
    if bot:
        b += r'\node[below,inner sep=4pt] at (%.3f,%.3f) {%s};' % (x, y, bot)
    return b


def fline(items, dims=(), note=None):
    """直線上的電荷及點。items: ('c', x, sign, 上標籤, 下標籤) 或 ('p', x, 上, 下)。dims: (x1, x2, 文字, 層)。"""
    xs = [it[1] for it in items]
    b = PIC + r'\draw[dashed,gray] (%.2f,0) -- (%.2f,0);' % (min(xs) - 0.7, max(xs) + 0.7)
    for it in items:
        if it[0] == 'c':
            b += chg(it[1], 0, it[2], it[3], it[4])
        else:
            b += dot(it[1], 0, it[2], it[3])
    for x1, x2, lab, lev in dims:
        b += dimh(x1, x2, -0.95 - 0.65 * lev, lab)
    if note == 'x':
        b += r'\draw[-{Stealth[length=2mm]}] (%.2f,0) -- (%.2f,0) node[right] {$x$};' % (max(xs) + 0.7, max(xs) + 1.6)
    elif note:
        b += r'\node[right,font=\footnotesize] at (%.2f,0.9) {%s};' % (max(xs) + 0.3, note)
    return b + END


def fradial(sign, qlab, pts, dims=()):
    """孤立點電荷及其電場線；pts: [(x, 標籤)] 在右方的線上。"""
    b = PIC
    R = 1.35
    for k in range(8):
        a = math.radians(45 * k)
        x1, y1, x2, y2 = 0.32 * math.cos(a), 0.32 * math.sin(a), R * math.cos(a), R * math.sin(a)
        if k == 0:
            x2 = max(p[0] for p in pts) + 0.8
            if sign > 0:
                b += ray(x1, 0, 1.3, 0, 'semithick') + r'\draw[semithick] (1.3,0) -- (%.2f,0);' % x2
            else:
                b += ray(1.3, 0, x1, 0, 'semithick') + r'\draw[semithick] (1.3,0) -- (%.2f,0);' % x2
            continue
        b += ray(x1, y1, x2, y2, 'semithick') if sign > 0 else ray(x2, y2, x1, y1, 'semithick')
    b += chg(0, 0, sign)
    b += r'\node[left,inner sep=2pt] at (-1.4,0) {%s};' % qlab
    for x, lab in pts:
        b += dot(x, 0, lab)
    for x1, x2, lab, lev in dims:
        b += dimh(x1, x2, -1.6 - 0.65 * lev, lab)
    return b + END


def fgraph(X, Y, xt, yt, curve, marks, xl, yl, sc=0.7, minor=0.5):
    """方格線圖（方格為正方形）。X, Y：格數；xt, yt：刻度文字（由 0 起，每格一個）。curve：tikz 座標點。"""
    b = r'\begin{tikzpicture}[font=\small,line cap=round,scale=%.2f]' % sc
    b += r'\draw[gray!30,step=%.2f] (0,0) grid (%d,%d);' % (minor, X, Y)
    b += r'\draw[gray!70,step=1] (0,0) grid (%d,%d);' % (X, Y)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.2f,0) node[right] {%s};' % (X + 0.6, xl)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.2f) node[above] {%s};' % (Y + 0.6, yl)
    for i, t in enumerate(xt):
        if t != '' and i > 0:
            b += r'\node[below,font=\scriptsize] at (%d,0) {%s};' % (i, t)
    for j, t in enumerate(yt):
        if t != '' and j > 0:
            b += r'\node[left,font=\footnotesize] at (0,%d) {%s};' % (j, t)
    b += r'\node[below left,font=\footnotesize] at (0,0) {0};'
    b += r'\draw[very thick] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % p for p in curve)
    for x, y in marks:
        b += r'\draw[dashed] (%.3f,0) -- (%.3f,%.3f) -- (0,%.3f); \fill (%.3f,%.3f) circle (2.2pt);' % (x, x, y, y, x, y)
    return b + END


def frt(qa, qb, la, lb, sa=1, sb=1):
    """直角排列：A 在 P 正上方，B 在 P 右方。"""
    b = PIC + r'\draw[dashed] (0,2.7) -- (0,0) -- (3.6,0);'
    b += r'\draw (0.3,0) -- (0.3,0.3) -- (0,0.3);'
    b += chg(0, 2.7, sa) + r'\node[left,inner sep=6pt] at (-0.1,2.7) {A}; \node[right,inner sep=6pt] at (0.1,2.7) {%s};' % qa
    b += chg(3.6, 0, sb) + r'\node[right,inner sep=6pt] at (3.75,0) {B}; \node[above,inner sep=4pt] at (3.6,0.25) {%s};' % qb
    b += dot(0, 0) + r'\node[below left,inner sep=3pt] at (0,0) {P};'
    b += dimv(-1.2, 0, 2.7, la, 'left')
    b += dimh(0, 3.6, -0.75, lb)
    return b + END


def fiso(q, lab_ab, lab_mp):
    b = PIC + r'\draw[dashed] (-3.2,0) -- (0,2.4) -- (3.2,0); \draw[dashed,gray] (-3.2,0) -- (3.2,0); \draw[dashed,gray] (0,0) -- (0,2.4);'
    b += r'\draw (0,0.28) -- (0.28,0.28) -- (0.28,0);'
    b += chg(-3.2, 0, 1, None, q) + r'\node[left,inner sep=6pt] at (-3.3,0) {A};'
    b += chg(3.2, 0, 1, None, q) + r'\node[right,inner sep=6pt] at (3.3,0) {B};'
    b += dot(0, 0) + r'\node[below left,inner sep=3pt] at (0,0) {M};'
    b += dot(0, 2.4, 'P')
    b += dimh(-3.2, 3.2, -1.25, lab_ab)
    b += r'\draw[gray] (0.1,2.4) -- (4.55,2.4) (3.95,0) -- (4.55,0);' + dimv(4.4, 0, 2.4, lab_mp)
    return b + END


HL = {'zh': {'E': '電場', 'th': '絕緣線', 'stand': '絕緣支架', 'tube': '絕緣管', 'O': '球心 O', 'g': '地面'},
      'en': {'E': 'field', 'th': 'insulating thread', 'stand': 'insulating stand', 'tube': 'insulating tube',
             'O': 'centre O', 'g': 'ground'}}


def hatch(x1, x2, y, h=0.2):
    b = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y, x2, y)
    x = x1
    while x < x2 - 0.05:
        b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, min(x + h, x2), y + h)
        x += 0.2
    return b


def fhang(L, th, elab, alab=None):
    t = HL[L]
    Ln = 3.0
    a = math.radians(th)
    bx, by = Ln * math.sin(a), -Ln * math.cos(a)
    b = PIC + hatch(-1.6, 2.8, 0)
    b += r'\draw[dashed,gray] (0,0) -- (0,-3.1);'
    b += r'\draw (0,0) -- (%.3f,%.3f);' % (bx, by)
    b += r'\draw (0,-1.0) arc[start angle=-90,end angle=%.1f,radius=1.0]; \node[left,inner sep=2pt] at (-0.02,-0.95) {$%s$};' % (
        -90 + th, alab or ('%d^\\circ' % th))
    b += r'\draw[fill=gray!45] (%.3f,%.3f) circle (0.2);' % (bx, by)
    for y in (-1.6, -2.3, -3.7):
        b += ray(-1.6, y, 2.8, y, 'semithick,gray')
    b += r'\node[right] at (2.85,-2.3) {%s %s};' % (t['E'], elab)
    return b + END


def fdrop(L, up, elab, lab):
    t = HL[L]
    b = PIC
    for x in (0, 1.0, 2.0, 3.0, 4.0):
        b += ray(x, 0, x, 3.0, 'semithick,gray') if up else ray(x, 3.0, x, 0, 'semithick,gray')
    b += r'\draw[fill=gray!45] (2.5,1.5) circle (0.14); \node[right,inner sep=4pt] at (2.55,1.5) {%s};' % lab
    b += r'\node[right] at (4.2,1.5) {%s %s};' % (t['E'], elab)
    return b + END


def fsphere(L, s, Rlab, plab, pd, pdlab, x0=0):
    t = HL[L]
    b = PIC + r'\draw[thick,fill=gray!8] (0,0) circle (1.0);'
    for k in (0, 1, 2, 4, 5, 6, 7):
        a = math.radians(45 * k)
        b += r'\node[font=\footnotesize] at (%.3f,%.3f) {$%s$};' % (0.72 * math.cos(a), 0.72 * math.sin(a), '+' if s > 0 else '-')
    b += r'\fill (0,0) circle (1.5pt); \node[below,inner sep=2pt] at (0,0) {O};'
    b += r'\draw (0,0) -- (-0.707,0.707); \node[above left,inner sep=1pt] at (-0.707,0.707) {%s};' % Rlab
    b += r'\draw[dashed,gray] (1.0,0) -- (%.2f,0);' % pd
    b += dot(pd, 0, plab)
    b += dimh(x0, pd, -1.35, pdlab)
    return b + END


def fside(L, th, dlab):
    t = HL[L]
    Ln = 3.0
    a = math.radians(th)
    xb, yb = 2.4, -3.0
    px, py = xb - Ln * math.sin(a), yb + Ln * math.cos(a)
    b = PIC + hatch(0.6, 3.4, py)
    b += r'\draw[dashed,gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py, px, py - 3.1)
    b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py, xb, yb)
    b += r'\draw (%.3f,%.3f) arc[start angle=-90,end angle=%.1f,radius=1.6]; \node[inner sep=0pt] at (%.3f,%.3f) {$%d^\circ$};' % (
        px, py - 1.6, -90 + th, px + 2.05 * math.sin(a / 2), py - 2.05 * math.cos(a / 2), th)
    b += r'\draw[thick] (0,-3.2) -- (0,-4.4); \draw[thick] (-0.5,-4.4) -- (0.5,-4.4);'
    b += r'\draw[fill=gray!45] (0,-3.0) circle (0.2); \node[left,inner sep=5pt] at (-0.1,-3.0) {A};'
    b += r'\draw[fill=gray!45] (%.3f,%.3f) circle (0.2); \node[right,inner sep=5pt] at (%.3f,%.3f) {B};' % (xb, yb, xb + 0.1, yb)
    b += r'\node[left,font=\footnotesize] at (-0.1,-3.9) {%s};' % t['stand']
    b += dimh(0, xb, -4.85, dlab)
    return b + END


def ftube(L, qlo, qhi, rlab):
    t = HL[L]
    b = PIC + r'\draw[thick] (-0.35,4.2) -- (-0.35,0) -- (0.35,0) -- (0.35,4.2);'
    b += r'\draw[thick] (-1.2,0) -- (1.2,0);' + ''.join(r'\draw (%.2f,0) -- (%.2f,-0.2);' % (x / 10, x / 10 - 0.2) for x in range(-10, 13, 2))
    b += r'\draw[fill=gray!45] (0,0.28) circle (0.26); \draw[fill=gray!45] (0,2.6) circle (0.26);'
    b += r'\node[left,inner sep=8pt] at (-0.35,0.28) {%s}; \node[left,inner sep=8pt] at (-0.35,2.6) {%s};' % (qlo, qhi)
    b += dimv(0.9, 0.28, 2.6, rlab)
    b += r'\draw[gray] (0.3,0.28) -- (0.78,0.28) (0.3,2.6) -- (0.78,2.6);'
    b += r'\node[right,font=\footnotesize] at (0.4,3.8) {%s};' % t['tube']
    return b + END


def table(rows, cw=1.45, hw=2.4, rh=0.62):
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- helpers ----------------
CHECK = []
_LET = list('ABCD' * 13)[:50]
random.Random(61).shuffle(_LET)


def mc(diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = _LET.pop()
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


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# 電場強度 MC（33）
# =====================================================================
T = 'efield'

# M1
q, F = 4.0e-9, 2.4e-4
E = F / q
Q.append(mc(1,
    r'一個 $+4.0$ nC 的細小電荷放在 P 點，所受的電力為 $2.4\times10^{-4}$ N。P 點的電場強度是多少？（1 nC $=10^{-9}$ C）',
    r'A small charge of $+4.0$ nC placed at point P experiences an electric force of $2.4\times10^{-4}$ N. What is the electric field strength at P? (1 nC $=10^{-9}$ C)',
    V(E, 2, NC), [V(F / 4.0e-6, 2, NC), V(q / F, 2, NC), V(F * q, 2, NC)],
    r'$E=\dfrac{F}{q}=\dfrac{2.4\times10^{-4}}{4.0\times10^{-9}}=%s$ N C$^{-1}$。得 60 N C$^{-1}$ 是把 nC 當作 $10^{-6}$ C；其餘兩個錯誤答案分別是計算 $\dfrac{q}{F}$ 及 $Fq$。' % vm(E, 2),
    r'$E=\dfrac{F}{q}=\dfrac{2.4\times10^{-4}}{4.0\times10^{-9}}=%s$ N C$^{-1}$. 60 N C$^{-1}$ comes from taking nC as $10^{-6}$ C; the other wrong answers come from $\dfrac{q}{F}$ and $Fq$.' % vm(E, 2)))
assert sf(F / 4.0e-6, 2) == '60'

# M2（改：避免與 D1-b3 同題；改為垂直向下的電場）
E = 7.5e3
F = E0 * E
Q.append(mc(1,
    r'某點的電場強度為 $7.5\times10^{3}$ N C$^{-1}$，方向垂直向下。一粒電子放在該點，它所受的電力是多少？（%s）' % EZ,
    r'The electric field strength at a point is $7.5\times10^{3}$ N C$^{-1}$, pointing vertically downwards. An electron is placed at the point. What is the electric force on it? (%s)' % EE,
    ('%s，垂直向上' % V(F, 2, 'N'), '%s, vertically upwards' % V(F, 2, 'N')),
    [('%s，垂直向下' % V(F, 2, 'N'), '%s, vertically downwards' % V(F, 2, 'N')),
     ('%s，垂直向上' % V(E / E0, 2, 'N'), '%s, vertically upwards' % V(E / E0, 2, 'N')),
     ('%s，垂直向下' % V(E / E0, 2, 'N'), '%s, vertically downwards' % V(E / E0, 2, 'N'))],
    r'$F=qE=(1.60\times10^{-19})(7.5\times10^{3})=%s$ N。電子帶負電，所受的力與電場方向相反，即垂直向上。$%s$ N 是誤用 $\dfrac{E}{q}$。' % (vm(F, 2), vm(E / E0, 2)),
    r'$F=qE=(1.60\times10^{-19})(7.5\times10^{3})=%s$ N. The electron is negative, so the force is opposite to the field, i.e. vertically upwards. $%s$ N comes from wrongly using $\dfrac{E}{q}$.' % (vm(F, 2), vm(E / E0, 2))))

# M3
Q.append(mc(2,
    r'電場強度的單位 N C$^{-1}$ 可以用國際單位制的基本單位寫成以下哪一項？',
    r'The unit of electric field strength, N C$^{-1}$, can be written in SI base units as which of the following?',
    r'kg m s$^{-2}$ C$^{-1}$', [r'kg m s$^{-1}$ C$^{-1}$', r'kg m s$^{-2}$ C', r'kg m$^{2}$ s$^{-2}$ C$^{-1}$'],
    r'1 N $=1$ kg m s$^{-2}$，所以 N C$^{-1}$ $=$ kg m s$^{-2}$ C$^{-1}$。kg m s$^{-1}$ 是動量的單位；kg m$^2$ s$^{-2}$ 是能量的單位；C 不應在分子。',
    r'1 N $=1$ kg m s$^{-2}$, so N C$^{-1}$ $=$ kg m s$^{-2}$ C$^{-1}$. kg m s$^{-1}$ is the unit of momentum; kg m$^2$ s$^{-2}$ is the unit of energy; C should not be in the numerator.'))

# M4
Q.append(mc(1,
    r'一個帶電金屬球固定在絕緣支架上。把一個細小的測試電荷 $+q$ 放在附近的 P 點時，量得 P 點的電場強度為 $E$。若改用 $+3q$ 的測試電荷，P 點的電場強度是多少？（測試電荷不會影響金屬球上的電荷分佈。）',
    r'A charged metal sphere is fixed on an insulating stand. When a small test charge $+q$ is placed at a nearby point P, the electric field strength at P is found to be $E$. If a test charge of $+3q$ is used instead, what is the electric field strength at P? (The test charges do not affect the charge distribution on the sphere.)',
    '$E$', [r'$3E$', r'$\dfrac{E}{3}$', r'$9E$'],
    r'電場強度由產生電場的電荷及位置決定，與測試電荷無關。測試電荷變為 $3q$ 時，所受的力變為 3 倍，但 $E=\dfrac{F}{q}$ 不變。',
    r'The field strength depends only on the source charge and the position, not on the test charge. With $3q$ the force triples, but $E=\dfrac{F}{q}$ is unchanged.'))

# M5
Q.append(mc(1,
    r'與孤立點電荷相距 $r$ 的一點的電場強度為 $E$。與該點電荷相距 $3r$ 的一點的電場強度是多少？',
    r'The electric field strength at a distance $r$ from an isolated point charge is $E$. What is the electric field strength at a distance $3r$ from the charge?',
    r'$\dfrac{E}{9}$', [r'$\dfrac{E}{3}$', r'$\dfrac{E}{\sqrt{3}}$', r'$\dfrac{E}{6}$'],
    r'$E\propto\dfrac{1}{r^2}$，距離變為 3 倍，電場強度變為 $\dfrac{1}{3^2}=\dfrac{1}{9}$。$\dfrac{E}{3}$ 是忘了把 $r$ 平方。',
    r'$E\propto\dfrac{1}{r^2}$; tripling the distance gives $\dfrac{1}{3^2}=\dfrac{1}{9}$ of the field. $\dfrac{E}{3}$ forgets to square $r$.'))

# M6
Q.append(mc(1,
    r'一個孤立的負點電荷 $-Q$ 固定在 O 點，P 點在 O 的正東方，如圖所示。P 點的電場方向是怎樣的？',
    r'An isolated negative point charge $-Q$ is fixed at O. Point P is due east of O, as shown. What is the direction of the electric field at P?',
    ('向西（指向 O）', 'west (towards O)'),
    [('向東（離開 O）', 'east (away from O)'), ('向北', 'north'), ('沒有方向，因為 P 點沒有電荷', 'no direction, because there is no charge at P')],
    r'電場方向是正測試電荷所受力的方向。正電荷被 $-Q$ 吸引，所以 P 點的電場指向 O，即向西。P 點沒有電荷仍然有電場。',
    r'The field direction is the direction of the force on a positive test charge. A positive charge is attracted by $-Q$, so the field at P points towards O, i.e. west. A field exists at P even without a charge there.',
    fig=fline([('c', 0, -1, r'$-Q$', 'O'), ('p', 3.2, 'P', None)],
              note=r'W $\leftarrow$ \quad $\rightarrow$ E')))

# M7
Qc, r = 6.0e-9, 0.15
E = Ef(Qc, r)
Q.append(mc(2,
    r'求與一個 $+6.0$ nC 的孤立點電荷相距 15 cm 的一點的電場強度。' + EPS_ZH,
    r'Find the electric field strength at a point 15 cm from an isolated point charge of $+6.0$ nC.' + EPS_EN,
    V(E, 3, NC), [V(K * Qc / r, 3, NC), V(K * Qc / 15 ** 2, 3, NC), V(Qc / (EPS * r ** 2), 3, NC)],
    r'$E=\dfrac{Q}{4\pi\varepsilon_0r^2}=\dfrac{6.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.15)^2}=%s$ N C$^{-1}$。%s N C$^{-1}$：$r$ 未平方；%s N C$^{-1}$：15 cm 未換算成 m；$%s$ N C$^{-1}$：漏了 $4\pi$。' % (
        vm(E), vm(K * Qc / r), vm(K * Qc / 225), vm(Qc / (EPS * r ** 2))),
    r'$E=\dfrac{Q}{4\pi\varepsilon_0r^2}=\dfrac{6.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.15)^2}=%s$ N C$^{-1}$. %s N C$^{-1}$: $r$ not squared; %s N C$^{-1}$: 15 cm not converted to m; $%s$ N C$^{-1}$: $4\pi$ omitted.' % (
        vm(E), vm(K * Qc / r), vm(K * Qc / 225), vm(Qc / (EPS * r ** 2)))))

# M8
E, r = 1.8e3, 0.40
Qc = E * r ** 2 / K
Qw = E * r / K
Q.append(mc(2,
    r'P 點與一個孤立點電荷 $X$ 相距 0.40 m。P 點的電場強度為 $1.8\times10^{3}$ N C$^{-1}$，方向背離 $X$。$X$ 的電荷是多少？' + EPS_ZH,
    r'Point P is 0.40 m from an isolated point charge $X$. The electric field strength at P is $1.8\times10^{3}$ N C$^{-1}$, pointing away from $X$. What is the charge of $X$?' + EPS_EN,
    ('正，%s nC' % sf(Qc * 1e9, 2), 'positive, %s nC' % sf(Qc * 1e9, 2)),
    [('負，%s nC' % sf(Qc * 1e9, 2), 'negative, %s nC' % sf(Qc * 1e9, 2)),
     ('正，%s nC' % sf(Qw * 1e9, 2), 'positive, %s nC' % sf(Qw * 1e9, 2)),
     ('負，%s nC' % sf(Qw * 1e9, 2), 'negative, %s nC' % sf(Qw * 1e9, 2))],
    r'電場背離 $X$，所以 $X$ 帶正電。$Q=4\pi\varepsilon_0r^2E=4\pi(8.85\times10^{-12})(0.40)^2(1.8\times10^{3})=%s$ C $\approx%s$ nC。%s nC 是 $r$ 未平方。' % (
        sci(Qc), sf(Qc * 1e9, 2), sf(Qw * 1e9, 2)),
    r'The field points away from $X$, so $X$ is positive. $Q=4\pi\varepsilon_0r^2E=4\pi(8.85\times10^{-12})(0.40)^2(1.8\times10^{3})=%s$ C $\approx%s$ nC. %s nC: $r$ not squared.' % (
        sci(Qc), sf(Qc * 1e9, 2), sf(Qw * 1e9, 2))))

# M9
Qc, E = 2.0e-6, 5.0e5
r = math.sqrt(K * Qc / E)
Q.append(mc(2,
    r'一個 $+2.0$ $\mu$C 的孤立點電荷周圍，在距離電荷多遠的位置電場強度為 $5.0\times10^{5}$ N C$^{-1}$？（1 $\mu$C $=10^{-6}$ C）' + EPS_ZH,
    r'At what distance from an isolated point charge of $+2.0$ $\mu$C is the electric field strength $5.0\times10^{5}$ N C$^{-1}$? (1 $\mu$C $=10^{-6}$ C)' + EPS_EN,
    V(r, 2, 'm'), [V(r ** 2, 2, 'm'), V(math.sqrt(K * 2.0e-9 / E), 2, 'm'), V(math.sqrt(E / (K * Qc)), 2, 'm')],
    r'$r=\sqrt{\dfrac{Q}{4\pi\varepsilon_0E}}=\sqrt{\dfrac{2.0\times10^{-6}}{4\pi(8.85\times10^{-12})(5.0\times10^{5})}}=%s$ m。%s m 是忘了開方；$%s$ m 是把 $\mu$C 當作 $10^{-9}$ C；%s m 是把分子分母倒轉。' % (
        sf(r, 2), sf(r ** 2, 2), vm(math.sqrt(K * 2.0e-9 / E), 2), sf(math.sqrt(E / (K * Qc)), 2)),
    r'$r=\sqrt{\dfrac{Q}{4\pi\varepsilon_0E}}=\sqrt{\dfrac{2.0\times10^{-6}}{4\pi(8.85\times10^{-12})(5.0\times10^{5})}}=%s$ m. %s m: square root not taken; $%s$ m: $\mu$C taken as $10^{-9}$ C; %s m: fraction inverted.' % (
        sf(r, 2), sf(r ** 2, 2), vm(math.sqrt(K * 2.0e-9 / E), 2), sf(math.sqrt(E / (K * Qc)), 2))))

# M10
Q.append(mc(1,
    r'P 和 R 兩點在一個孤立點電荷 O 的同一側，與 O 分別相距 2.0 cm 和 6.0 cm，如圖所示。P 點與 R 點的電場強度之比 $E_P:E_R$ 是多少？',
    r'Points P and R are on the same side of an isolated point charge O, at 2.0 cm and 6.0 cm from O respectively, as shown. What is the ratio of the field strengths $E_P:E_R$?',
    '9 : 1', ['3 : 1', '1 : 3', '1 : 9'],
    r'$E\propto\dfrac{1}{r^2}$：$\dfrac{E_P}{E_R}=\left(\dfrac{6.0}{2.0}\right)^2=9$。3 : 1 是忘了平方；1 : 3 及 1 : 9 是把比例倒轉。',
    r'$E\propto\dfrac{1}{r^2}$: $\dfrac{E_P}{E_R}=\left(\dfrac{6.0}{2.0}\right)^2=9$. 3 : 1 forgets to square; 1 : 3 and 1 : 9 invert the ratio.',
    fig=fline([('c', 0, 1, None, 'O'), ('p', 1.2, 'P', None), ('p', 3.6, 'R', None)],
              [(0, 1.2, '2.0 cm', 0), (0, 3.6, '6.0 cm', 1)])))

# M11
d = 0.80
x = d / (1 + 3)
Q.append(mc(2,
    r'點電荷 $+Q$ 和 $+9Q$ 分別固定在 X 和 Y，兩者相距 0.80 m，如圖所示。在 XY 之間，電場強度為零的一點與 X 相距多遠？',
    r'Point charges $+Q$ and $+9Q$ are fixed at X and Y respectively, 0.80 m apart, as shown. Between X and Y, how far from X is the point where the electric field strength is zero?',
    '0.20 m', ['0.080 m', '0.60 m', '0.40 m'],
    r'設該點與 X 相距 $x$：$\dfrac{Q}{x^2}=\dfrac{9Q}{(0.80-x)^2}$，$0.80-x=3x$，$x=0.20$ m。0.080 m 是用了 $\dfrac{x}{0.80-x}=\dfrac{1}{9}$（忘了開方）；0.60 m 是與 Y 的距離；0.40 m 是中點，只適用於兩電荷相等的情況。',
    r'Let the point be $x$ from X: $\dfrac{Q}{x^2}=\dfrac{9Q}{(0.80-x)^2}$, so $0.80-x=3x$ and $x=0.20$ m. 0.080 m uses $\dfrac{x}{0.80-x}=\dfrac{1}{9}$ (square root not taken); 0.60 m is the distance from Y; 0.40 m is the midpoint, which applies only to equal charges.',
    fig=fline([('c', 0, 1, r'$+Q$', 'X'), ('c', 4.8, 1, r'$+9Q$', 'Y')], [(0, 4.8, '0.80 m', 0)])))
assert abs(x - 0.20) < 1e-12

# M12（改：避免與 D1-b3、D1-b4 的「等量異號電荷連線中點」重複；改為連線上非中點的一點）
Qc, d, x12 = 4.0e-9, 0.30, 0.10
E1, E2 = Ef(Qc, x12), Ef(Qc, d - x12)
Q.append(mc(2,
    r'點電荷 $+4.0$ nC 和 $-4.0$ nC 分別固定在 A 和 B，AB $=0.30$ m。P 點在 AB 上，與 A 相距 0.10 m。求 P 點的電場強度的量值。' + EPS_ZH,
    r'Point charges of $+4.0$ nC and $-4.0$ nC are fixed at A and B respectively, with AB $=0.30$ m. Point P lies on AB, 0.10 m from A. Find the magnitude of the electric field strength at P.' + EPS_EN,
    V(E1 + E2, 3, NC), [V(E1 - E2, 3, NC), V(E1, 3, NC), V(Ef(Qc, 1) * (1 / x12 + 1 / (d - x12)), 3, NC)],
    r'$E_A=\dfrac{4.0\times10^{-9}}{4\pi\varepsilon_0(0.10)^2}=%s$ N C$^{-1}$，$E_B=\dfrac{4.0\times10^{-9}}{4\pi\varepsilon_0(0.20)^2}=%s$ N C$^{-1}$。$E_A$ 背離 A，$E_B$ 指向 B，兩者同向，所以 $E=E_A+E_B=%s$ N C$^{-1}$。$%s$ N C$^{-1}$ 是誤以為兩者方向相反；$%s$ N C$^{-1}$ 只計 A 的電荷；%s N C$^{-1}$ 是距離沒有平方。' % (
        vm(E1), sf(E2), vm(E1 + E2), vm(E1 - E2), vm(E1), sf(Ef(Qc, 1) * (1 / x12 + 1 / (d - x12)))),
    r'$E_A=\dfrac{4.0\times10^{-9}}{4\pi\varepsilon_0(0.10)^2}=%s$ N C$^{-1}$, $E_B=\dfrac{4.0\times10^{-9}}{4\pi\varepsilon_0(0.20)^2}=%s$ N C$^{-1}$. $E_A$ points away from A and $E_B$ points towards B, so they are in the same direction: $E=E_A+E_B=%s$ N C$^{-1}$. $%s$ N C$^{-1}$ wrongly takes the two fields as opposite; $%s$ N C$^{-1}$ counts the charge at A only; %s N C$^{-1}$ does not square the distances.' % (
        vm(E1), sf(E2), vm(E1 + E2), vm(E1 - E2), vm(E1), sf(Ef(Qc, 1) * (1 / x12 + 1 / (d - x12))))))

# M13
EA, EB = Ef(2.0e-9, 0.10), Ef(5.0e-9, 0.10)
Q.append(mc(2,
    r'點電荷 $+2.0$ nC 和 $+5.0$ nC 分別固定在 A 和 B，AB $=0.20$ m。AB 中點 M 的合電場的量值和方向是甚麼？' + EPS_ZH,
    r'Point charges of $+2.0$ nC and $+5.0$ nC are fixed at A and B respectively, with AB $=0.20$ m. What are the magnitude and direction of the resultant electric field at the midpoint M of AB?' + EPS_EN,
    ('%s，指向 A' % V(EB - EA, 3, NC), '%s, towards A' % V(EB - EA, 3, NC)),
    [('%s，指向 B' % V(EB - EA, 3, NC), '%s, towards B' % V(EB - EA, 3, NC)),
     ('%s，指向 A' % V(EB + EA, 3, NC), '%s, towards A' % V(EB + EA, 3, NC)),
     ('%s，指向 B' % V(EB + EA, 3, NC), '%s, towards B' % V(EB + EA, 3, NC))],
    r'$E_A=\dfrac{2.0\times10^{-9}}{4\pi\varepsilon_0(0.10)^2}=%s$ N C$^{-1}$（指向 B），$E_B=%s$ N C$^{-1}$（指向 A）。兩者方向相反，合電場 $=%s$ N C$^{-1}$，指向 A。把兩者相加會得 $%s$ N C$^{-1}$。' % (
        vm(EA), vm(EB), vm(EB - EA), vm(EB + EA)),
    r'$E_A=\dfrac{2.0\times10^{-9}}{4\pi\varepsilon_0(0.10)^2}=%s$ N C$^{-1}$ (towards B), $E_B=%s$ N C$^{-1}$ (towards A). They are opposite, so the resultant is $%s$ N C$^{-1}$ towards A. Adding them gives $%s$ N C$^{-1}$.' % (
        vm(EA), vm(EB), vm(EB - EA), vm(EB + EA))))

# M14 線圖
A_ = 4.0e3 * 0.10 ** 2
cur = [(r / 0.05, Ef(1, 1) * 0 + A_ / r ** 2 / 2.0e3) for r in [0.05 + 0.005 * i for i in range(41)]]
E6 = A_ / 0.60 ** 2
Q.append(mc(2,
    r'下圖顯示一個孤立正點電荷所產生的電場強度 $E$ 隨與電荷的距離 $r$ 的變化。該點電荷在 $r=0.60$ m 處的電場強度是多少？',
    r'The graph shows how the electric field strength $E$ due to an isolated positive point charge varies with the distance $r$ from the charge. What is the field strength at $r=0.60$ m?',
    V(E6, 3, NC), [V(4.0e3 * 0.10 / 0.60, 3, NC), V(4.0e3 * (0.10 / 0.60) ** 3, 3, NC), V(4.0e3 * 36, 3, NC)],
    r'由線圖，$r=0.10$ m 時 $E=4.0\times10^{3}$ N C$^{-1}$。$E\propto\dfrac{1}{r^2}$：$E=4.0\times10^{3}\times\left(\dfrac{0.10}{0.60}\right)^2=%s$ N C$^{-1}$。%s N C$^{-1}$ 是用了 $E\propto\dfrac{1}{r}$；%s N C$^{-1}$ 是用了立方；$%s$ N C$^{-1}$ 是把比例倒轉。' % (
        sf(E6), sf(4.0e3 / 6), sf(4.0e3 / 216), vm(4.0e3 * 36)),
    r'From the graph, $E=4.0\times10^{3}$ N C$^{-1}$ at $r=0.10$ m. $E\propto\dfrac{1}{r^2}$: $E=4.0\times10^{3}\times\left(\dfrac{0.10}{0.60}\right)^2=%s$ N C$^{-1}$. %s N C$^{-1}$ uses $E\propto\dfrac{1}{r}$; %s N C$^{-1}$ uses a cube; $%s$ N C$^{-1}$ inverts the ratio.' % (
        sf(E6), sf(4.0e3 / 6), sf(4.0e3 / 216), vm(4.0e3 * 36)),
    fig=fgraph(5, 8, ['0', '0.05', '0.10', '0.15', '0.20', '0.25'], [str(2 * j) for j in range(9)], cur, [(2, 2)],
               r'$r$ / m', r'$E$ / $10^{3}$ N C$^{-1}$', sc=0.72)))

# M15（改：避免與 D1-b5 SQ10 同數據；選項單位一致）
E = 4.5e3
a = E0 * E / ME
t15 = 1.0e-9
s15 = 0.5 * a * t15 ** 2
Q.append(mc(2,
    r'一粒電子在一個電場強度為 $4.5\times10^{3}$ N C$^{-1}$ 的均勻電場中由靜止釋放。電子在首 1.0 ns 內移動了多遠？（不計重力；1 ns $=10^{-9}$ s；電子電荷 $=-1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）',
    r'An electron is released from rest in a uniform electric field of field strength $4.5\times10^{3}$ N C$^{-1}$. How far does it travel in the first 1.0 ns? (Neglect gravity; 1 ns $=10^{-9}$ s; electronic charge $=-1.60\times10^{-19}$ C; mass of electron $=9.11\times10^{-31}$ kg)',
    V(s15, 3, 'm'), [V(2 * s15, 3, 'm'), V(0.5 * E0 * E / MP * t15 ** 2, 3, 'm'), V(0.5 * a * (1.0e-6) ** 2, 3, 'm')],
    r'$a=\dfrac{eE}{m}=\dfrac{(1.60\times10^{-19})(4.5\times10^{3})}{9.11\times10^{-31}}=%s$ m s$^{-2}$；$s=\dfrac{1}{2}at^2=\dfrac{1}{2}(%s)(1.0\times10^{-9})^2=%s$ m。$%s$ m 是漏了 $\dfrac{1}{2}$；$%s$ m 是用了質子的質量；%s m 是把 ns 當作 $\mu$s。' % (
        sci(a), sci(a), sci(s15), sci(2 * s15), sci(0.5 * E0 * E / MP * t15 ** 2), sf(0.5 * a * 1e-12)),
    r'$a=\dfrac{eE}{m}=\dfrac{(1.60\times10^{-19})(4.5\times10^{3})}{9.11\times10^{-31}}=%s$ m s$^{-2}$; $s=\dfrac{1}{2}at^2=\dfrac{1}{2}(%s)(1.0\times10^{-9})^2=%s$ m. $%s$ m omits the $\dfrac{1}{2}$; $%s$ m uses the proton mass; %s m takes ns as $\mu$s.' % (
        sci(a), sci(a), sci(s15), sci(2 * s15), sci(0.5 * E0 * E / MP * t15 ** 2), sf(0.5 * a * 1e-12))))

# M16（改：避免與 D1-b5 的 α 粒子題重複；改為帶多餘電子的塵粒）
E, n16 = 4.0e3, 25
q16 = n16 * E0
F = q16 * E
Q.append(mc(1,
    r'一粒塵粒帶有 25 粒多餘的電子，在一個電場強度為 $4.0\times10^{3}$ N C$^{-1}$ 的均勻電場中。塵粒所受電力的量值是多少？（$e=1.60\times10^{-19}$ C）',
    r'A dust particle carrying 25 excess electrons is in a uniform electric field of field strength $4.0\times10^{3}$ N C$^{-1}$. What is the magnitude of the electric force on it? ($e=1.60\times10^{-19}$ C)',
    V(F, 2, 'N'), [V(E0 * E, 2, 'N'), V(E / q16, 2, 'N'), V(q16 / E, 2, 'N')],
    r'$q=25e=25(1.60\times10^{-19})=%s$ C；$F=qE=(%s)(4.0\times10^{3})=%s$ N。$%s$ N 是忘了乘以電子數目；$%s$ N 是誤用 $\dfrac{E}{q}$；$%s$ N 是誤用 $\dfrac{q}{E}$。' % (
        sci(q16, 2), sci(q16, 2), sci(F, 2), sci(E0 * E, 2), sci(E / q16, 2), sci(q16 / E, 2)),
    r'$q=25e=25(1.60\times10^{-19})=%s$ C; $F=qE=(%s)(4.0\times10^{3})=%s$ N. $%s$ N forgets to multiply by the number of electrons; $%s$ N wrongly uses $\dfrac{E}{q}$; $%s$ N wrongly uses $\dfrac{q}{E}$.' % (
        sci(q16, 2), sci(q16, 2), sci(F, 2), sci(E0 * E, 2), sci(E / q16, 2), sci(q16 / E, 2))))

# M17
Q.append(mc(2,
    r'以下哪些有關電場強度的陳述是正確的？\\(1) 某點的電場強度等於放在該點的單位正電荷所受的電力。\\(2) 電場的方向是負電荷在該點所受電力的方向。\\(3) 某點的電場強度的量值取決於放在該點的測試電荷的大小。',
    r'Which of the following statements about electric field strength is/are correct?\\(1) The field strength at a point equals the electric force on a unit positive charge placed there.\\(2) The direction of the field is the direction of the force on a negative charge at that point.\\(3) The magnitude of the field strength at a point depends on the size of the test charge placed there.',
    st('1'), [st('12'), st('13'), st('123')],
    r'(1) 正確，這是電場強度的定義 $E=\dfrac{F}{q}$。(2) 錯：電場方向是正電荷所受力的方向，負電荷所受的力與電場相反。(3) 錯：測試電荷改變時 $F$ 按比例改變，$E$ 不變。',
    r'(1) is correct: it is the definition $E=\dfrac{F}{q}$. (2) is wrong: the field direction is that of the force on a positive charge; a negative charge feels a force opposite to the field. (3) is wrong: $F$ changes in proportion to $q$, so $E$ is unchanged.'))

# M18
m, q = 2.0e-12, 4.0e-17
E = m * g / q
Ew = m / q
Q.append(mc(2,
    r'一粒質量為 $2.0\times10^{-12}$ kg 的塵粒帶 $-4.0\times10^{-17}$ C 的電荷，在一個垂直的均勻電場中保持靜止。電場的量值和方向是甚麼？（$g=9.81$ m s$^{-2}$）',
    r'A dust particle of mass $2.0\times10^{-12}$ kg carries a charge of $-4.0\times10^{-17}$ C. It stays at rest in a vertical uniform electric field. What are the magnitude and direction of the field? ($g=9.81$ m s$^{-2}$)',
    ('%s，向下' % V(E, 2, NC), '%s, downwards' % V(E, 2, NC)),
    [('%s，向上' % V(E, 2, NC), '%s, upwards' % V(E, 2, NC)),
     ('%s，向下' % V(Ew, 2, NC), '%s, downwards' % V(Ew, 2, NC)),
     ('%s，向上' % V(Ew, 2, NC), '%s, upwards' % V(Ew, 2, NC))],
    r'電力須向上以平衡重量：$qE=mg$，$E=\dfrac{(2.0\times10^{-12})(9.81)}{4.0\times10^{-17}}=%s$ N C$^{-1}$。塵粒帶負電，所受的力與電場相反，所以電場向下。$%s$ N C$^{-1}$ 是漏了 $g$。' % (sci(E, 2), sci(Ew, 2)),
    r'The electric force must be upwards to balance the weight: $qE=mg$, $E=\dfrac{(2.0\times10^{-12})(9.81)}{4.0\times10^{-17}}=%s$ N C$^{-1}$. The particle is negative, so the force is opposite to the field: the field is downwards. $%s$ N C$^{-1}$ omits $g$.' % (sci(E, 2), sci(Ew, 2))))

# M19
Q.append(mc(2,
    r'點電荷 X 的電荷為 $Q$，與它相距 $r$ 的 P 點的電場強度為 $E$。另一個點電荷 Y 的電荷為 $3Q$。與 Y 相距 $2r$ 的 R 點的電場強度是多少？',
    r'Point charge X has charge $Q$. The field strength at P, a distance $r$ from X, is $E$. Another point charge Y has charge $3Q$. What is the field strength at R, a distance $2r$ from Y?',
    r'$\dfrac{3E}{4}$', [r'$\dfrac{3E}{2}$', r'$12E$', r'$\dfrac{4E}{3}$'],
    r'$E\propto\dfrac{Q}{r^2}$：$E_R=E\times\dfrac{3}{2^2}=\dfrac{3E}{4}$。$\dfrac{3E}{2}$ 是忘了平方；$12E$ 是把距離的比例乘了上去；$\dfrac{4E}{3}$ 是把比例倒轉。',
    r'$E\propto\dfrac{Q}{r^2}$: $E_R=E\times\dfrac{3}{2^2}=\dfrac{3E}{4}$. $\dfrac{3E}{2}$ forgets to square; $12E$ multiplies by the distance factor; $\dfrac{4E}{3}$ inverts the ratio.'))

# M20
q, m, E = 50e-9, 1.5e-3, 1.2e5
F = q * E
W = m * g
th = math.degrees(math.atan(F / W))
Q.append(mc(2,
    r'一個質量為 1.5 g、帶 $+50$ nC 電荷的細小球體用絕緣線吊起，放在一個水平的均勻電場中，電場強度為 $1.2\times10^{5}$ N C$^{-1}$。球體靜止時，絕緣線與垂直線的夾角 $\theta$ 是多少？（1 nC $=10^{-9}$ C；$g=9.81$ m s$^{-2}$）',
    r'A small ball of mass 1.5 g carrying a charge of $+50$ nC hangs from an insulating thread in a horizontal uniform electric field of field strength $1.2\times10^{5}$ N C$^{-1}$. When the ball is at rest, what is the angle $\theta$ between the thread and the vertical? (1 nC $=10^{-9}$ C; $g=9.81$ m s$^{-2}$)',
    r'$%s^\circ$' % sf(th, 2), [r'$%s^\circ$' % sf(math.degrees(math.asin(F / W)), 2), r'$%s^\circ$' % sf(90 - th, 2),
                               r'$%s^\circ$' % sf(math.degrees(math.acos(F / W)), 2)],
    r'電力 $F=qE=(50\times10^{-9})(1.2\times10^{5})=%s$ N，重量 $mg=%s$ N。$\tan\theta=\dfrac{F}{mg}=%s$，$\theta=%s^\circ$。其餘錯誤答案是誤用 $\sin$、$\cos$，或把 $\dfrac{mg}{F}$ 當作 $\tan\theta$。' % (
        vm(F, 2), vm(W), sf(F / W), sf(th, 2)),
    r'Electric force $F=qE=(50\times10^{-9})(1.2\times10^{5})=%s$ N; weight $mg=%s$ N. $\tan\theta=\dfrac{F}{mg}=%s$, so $\theta=%s^\circ$. The wrong answers come from using $\sin$ or $\cos$, or from taking $\dfrac{mg}{F}$ as $\tan\theta$.' % (
        vm(F, 2), vm(W), sf(F / W), sf(th, 2)),
    **figs(fhang, 22, r'$1.2\times10^{5}$ N C$^{-1}$', r'\theta')))

# M21（改：避免與 D1-b4 S 題 +1.0 nC／−4.0 nC 重複；改用 +9.0 nC 及 −4.0 nC）
qa21, qb21, d21 = 9.0, 4.0, 0.10
x21 = d21 * math.sqrt(qa21) / (math.sqrt(qa21) - math.sqrt(qb21))       # 外側零點
xin = d21 * math.sqrt(qa21) / (math.sqrt(qa21) + math.sqrt(qb21))       # 兩者之間符合比例的點
xns = d21 * qa21 / (qa21 - qb21)                                        # 忘了開方
assert abs(qa21 / x21 ** 2 - qb21 / (x21 - d21) ** 2) < 1e-9
Q.append(mc(3,
    r'點電荷 $+9.0$ nC 固定在 $x=0$，點電荷 $-4.0$ nC 固定在 $x=0.10$ m，如圖所示。在 $x$ 軸上（無限遠處除外），電場強度為零的位置在哪裏？',
    r'A point charge of $+9.0$ nC is fixed at $x=0$ and a point charge of $-4.0$ nC is fixed at $x=0.10$ m, as shown. Where on the $x$-axis (apart from infinity) is the electric field strength zero?',
    r'$x=%s$ m' % sf(x21, 2), [r'$x=%s$ m' % sf(xin, 2), r'$x=%s$ m' % sf(xns, 2), r'$x=-%s$ m' % sf(x21, 2)],
    r'兩電荷之間，兩個電場都指向 $-4.0$ nC，不能抵消；在 $+9.0$ nC 左方，較大的電荷又較近，也不能抵消。零點必在 $-4.0$ nC 右方：$\dfrac{9.0}{x^2}=\dfrac{4.0}{(x-0.10)^2}$，$\dfrac{x}{x-0.10}=\dfrac{3}{2}$，$x=%s$ m。$x=%s$ m 是兩電荷之間符合距離比例的點，但該處兩電場同向；$x=%s$ m 是忘了開方；$x=-%s$ m 是把零點放錯在 $+9.0$ nC 的一方。' % (
        sf(x21, 2), sf(xin, 2), sf(xns, 2), sf(x21, 2)),
    r'Between the charges both fields point towards the $-4.0$ nC charge and cannot cancel; to the left of $+9.0$ nC the larger charge is also nearer, so no cancellation either. The zero point is to the right of $-4.0$ nC: $\dfrac{9.0}{x^2}=\dfrac{4.0}{(x-0.10)^2}$, $\dfrac{x}{x-0.10}=\dfrac{3}{2}$, $x=%s$ m. $x=%s$ m satisfies the distance ratio between the charges, but there the two fields are in the same direction; $x=%s$ m forgets the square root; $x=-%s$ m wrongly puts the zero point on the side of the $+9.0$ nC charge.' % (
        sf(x21, 2), sf(xin, 2), sf(xns, 2), sf(x21, 2)),
    fig=fline([('c', 0, 1, r'$+9.0$ nC', r'$x=0$'), ('c', 2.4, -1, r'$-4.0$ nC', r'$x=0.10$ m')], note='x')))

# M22
EA, EB = Ef(2.0e-9, 0.030), Ef(2.0e-9, 0.040)
R = math.hypot(EA, EB)
Q.append(mc(3,
    r'兩個 $+2.0$ nC 的點電荷分別固定在 A 和 B。A 在 P 點正上方 3.0 cm，B 在 P 點右方 4.0 cm，如圖所示。P 點的合電場強度的量值是多少？' + EPS_ZH,
    r'Two point charges, each of $+2.0$ nC, are fixed at A and B. A is 3.0 cm directly above point P and B is 4.0 cm to the right of P, as shown. What is the magnitude of the resultant electric field strength at P?' + EPS_EN,
    V(R, 3, NC), [V(EA + EB, 3, NC), V(EA - EB, 3, NC), V(Ef(4.0e-9, 0.050), 3, NC)],
    r'$E_A=\dfrac{2.0\times10^{-9}}{4\pi\varepsilon_0(0.030)^2}=%s$ N C$^{-1}$（向下），$E_B=%s$ N C$^{-1}$（向左）。兩者互相垂直：$E=\sqrt{E_A^2+E_B^2}=%s$ N C$^{-1}$。直接相加或相減都不對；$%s$ N C$^{-1}$ 是誤把 4.0 nC 放在 5.0 cm 外計算。' % (
        vm(EA), vm(EB), vm(R), vm(Ef(4.0e-9, 0.050))),
    r'$E_A=\dfrac{2.0\times10^{-9}}{4\pi\varepsilon_0(0.030)^2}=%s$ N C$^{-1}$ (downwards), $E_B=%s$ N C$^{-1}$ (to the left). They are perpendicular: $E=\sqrt{E_A^2+E_B^2}=%s$ N C$^{-1}$. Simply adding or subtracting is wrong; $%s$ N C$^{-1}$ wrongly treats 4.0 nC at 5.0 cm.' % (
        vm(EA), vm(EB), vm(R), vm(Ef(4.0e-9, 0.050))),
    fig=frt(r'$+2.0$ nC', r'$+2.0$ nC', '3.0 cm', '4.0 cm')))

# M23
Q.append(mc(2,
    r'與點電荷 $Q$ 相距 $r$ 的一點的電場強度為 $E$。若電荷變為 $2Q$，並考慮與它相距 $\dfrac{r}{2}$ 的一點，該點的電場強度是多少？',
    r'The field strength at a distance $r$ from a point charge $Q$ is $E$. If the charge becomes $2Q$, what is the field strength at a point a distance $\dfrac{r}{2}$ from it?',
    r'$8E$', [r'$4E$', r'$E$', r'$16E$'],
    r'$E\propto\dfrac{Q}{r^2}$：$2\times\dfrac{1}{(1/2)^2}=2\times4=8$，所以是 $8E$。$4E$ 是忘了平方或忘了電荷加倍；$E$ 是誤以為兩個改變抵消。',
    r'$E\propto\dfrac{Q}{r^2}$: $2\times\dfrac{1}{(1/2)^2}=2\times4=8$, so $8E$. $4E$ forgets either the square or the doubled charge; $E$ wrongly assumes the changes cancel.'))

# M24
Q.append(mc(1,
    r'P 點的電場強度為 $E$，方向向東。把一個 $-2q$ 的點電荷放在 P，它所受的電力是多少？',
    r'The electric field strength at P is $E$, pointing east. A point charge $-2q$ is placed at P. What is the electric force on it?',
    (r'$2qE$，向西', r'$2qE$, west'),
    [(r'$2qE$，向東', r'$2qE$, east'), (r'$\dfrac{E}{2q}$，向西', r'$\dfrac{E}{2q}$, west'), (r'$\dfrac{qE}{2}$，向西', r'$\dfrac{qE}{2}$, west')],
    r'$F=qE$，量值 $=2qE$。負電荷所受的力與電場方向相反，所以向西。',
    r'$F=qE$, magnitude $2qE$. A negative charge feels a force opposite to the field, so the force is west.'))

# M25
Q.append(mc(2,
    r'一名學生量度一個孤立點電荷周圍不同距離 $r$ 處的電場強度 $E$。他應該以哪一對物理量作圖，才會得到一條穿過原點的直線？',
    r'A student measures the electric field strength $E$ at different distances $r$ from an isolated point charge. Which pair of quantities should be plotted to give a straight line through the origin?',
    (r'$E$ 對 $\dfrac{1}{r^2}$', r'$E$ against $\dfrac{1}{r^2}$'),
    [(r'$E$ 對 $r$', r'$E$ against $r$'), (r'$E$ 對 $\dfrac{1}{r}$', r'$E$ against $\dfrac{1}{r}$'), (r'$E$ 對 $r^2$', r'$E$ against $r^2$')],
    r'$E=\dfrac{Q}{4\pi\varepsilon_0}\cdot\dfrac{1}{r^2}$，$E$ 與 $\dfrac{1}{r^2}$ 成正比，所以 $E$ 對 $\dfrac{1}{r^2}$ 的線圖是穿過原點的直線，斜率為 $\dfrac{Q}{4\pi\varepsilon_0}$。其餘各對都是曲線。',
    r'$E=\dfrac{Q}{4\pi\varepsilon_0}\cdot\dfrac{1}{r^2}$, so $E$ is directly proportional to $\dfrac{1}{r^2}$: the graph of $E$ against $\dfrac{1}{r^2}$ is a straight line through the origin with slope $\dfrac{Q}{4\pi\varepsilon_0}$. The other pairs give curves.'))

# M26
E, q = 4.0e4, 3.0e-6
Q.append(mc(1,
    r'某區域內有一個均勻電場，電場強度為 $4.0\times10^{4}$ N C$^{-1}$。一個 $+3.0$ $\mu$C 的細小電荷在該區域內所受的電力是多少？（1 $\mu$C $=10^{-6}$ C）',
    r'A region has a uniform electric field of field strength $4.0\times10^{4}$ N C$^{-1}$. What is the electric force on a small charge of $+3.0$ $\mu$C in the region? (1 $\mu$C $=10^{-6}$ C)',
    V(q * E, 2, 'N'), [V(3.0e-9 * E, 2, 'N'), V(E / q, 2, 'N'), V(q / E, 2, 'N')],
    r'$F=qE=(3.0\times10^{-6})(4.0\times10^{4})=0.12$ N。$1.2\times10^{-4}$ N 是把 $\mu$C 當作 $10^{-9}$ C；另外兩個是誤用 $\dfrac{E}{q}$ 或 $\dfrac{q}{E}$。',
    r'$F=qE=(3.0\times10^{-6})(4.0\times10^{4})=0.12$ N. $1.2\times10^{-4}$ N takes $\mu$C as $10^{-9}$ C; the other two wrongly use $\dfrac{E}{q}$ or $\dfrac{q}{E}$.'))
assert sf(q * E, 2) == '0.12'

# M27
E, t = 500, 2.0e-9
a = E0 * E / ME
v = a * t
Q.append(mc(2,
    r'一粒電子在電場強度為 500 N C$^{-1}$ 的均勻電場中由靜止開始運動。2.0 ns 後它的速率是多少？（不計重力；1 ns $=10^{-9}$ s；電子電荷 $=-1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）',
    r'An electron starts from rest in a uniform electric field of field strength 500 N C$^{-1}$. What is its speed after 2.0 ns? (Neglect gravity; 1 ns $=10^{-9}$ s; electronic charge $=-1.60\times10^{-19}$ C; mass of electron $=9.11\times10^{-31}$ kg)',
    V(v, 3, r'm s$^{-1}$'), [V(E0 * E / MP * t, 3, r'm s$^{-1}$'), V(a * 2.0e-6, 3, r'm s$^{-1}$'), V(v / 2, 3, r'm s$^{-1}$')],
    r'$a=\dfrac{eE}{m}=\dfrac{(1.60\times10^{-19})(500)}{9.11\times10^{-31}}=%s$ m s$^{-2}$；$v=at=(%s)(2.0\times10^{-9})=%s$ m s$^{-1}$。%s m s$^{-1}$ 是用了質子質量；$%s$ m s$^{-1}$ 是把 ns 當作 $\mu$s；$%s$ m s$^{-1}$ 是誤用 $v=\dfrac{1}{2}at$。' % (
        sci(a), sci(a), sci(v), sf(E0 * E / MP * t), sci(a * 2.0e-6), sci(v / 2)),
    r'$a=\dfrac{eE}{m}=\dfrac{(1.60\times10^{-19})(500)}{9.11\times10^{-31}}=%s$ m s$^{-2}$; $v=at=(%s)(2.0\times10^{-9})=%s$ m s$^{-1}$. %s m s$^{-1}$ uses the proton mass; $%s$ m s$^{-1}$ takes ns as $\mu$s; $%s$ m s$^{-1}$ wrongly uses $v=\dfrac{1}{2}at$.' % (
        sci(a), sci(a), sci(v), sf(E0 * E / MP * t), sci(a * 2.0e-6), sci(v / 2))))

# M28（改：避免與 D1-b3 S 題同數據）
F = 7.2e-15
E = F / E0
Q.append(mc(2,
    r'一粒電子在 P 點所受的電力為 $7.2\times10^{-15}$ N，方向向南。P 點的電場強度是多少？（%s）' % EZ,
    r'An electron at point P experiences an electric force of $7.2\times10^{-15}$ N towards the south. What is the electric field strength at P? (%s)' % EE,
    ('%s，向北' % V(E, 2, NC), '%s, north' % V(E, 2, NC)),
    [('%s，向南' % V(E, 2, NC), '%s, south' % V(E, 2, NC)),
     ('%s，向北' % V(F * E0, 2, NC), '%s, north' % V(F * E0, 2, NC)),
     ('%s，向南' % V(F * E0, 2, NC), '%s, south' % V(F * E0, 2, NC))],
    r'$E=\dfrac{F}{q}=\dfrac{7.2\times10^{-15}}{1.60\times10^{-19}}=%s$ N C$^{-1}$。電子所受的力與電場方向相反，所以電場向北。$%s$ 是誤把 $F$ 乘以 $q$。' % (sci(E, 2), sci(F * E0, 2)),
    r'$E=\dfrac{F}{q}=\dfrac{7.2\times10^{-15}}{1.60\times10^{-19}}=%s$ N C$^{-1}$. The force on an electron is opposite to the field, so the field points north. $%s$ wrongly multiplies $F$ by $q$.' % (sci(E, 2), sci(F * E0, 2))))

# M29
EA, EB = Ef(3.0e-9, 0.30), Ef(3.0e-9, 0.10)
Q.append(mc(2,
    r'兩個 $+3.0$ nC 的點電荷分別固定在 A 和 B，AB $=0.20$ m。P 點在 AB 的延線上，在 B 的外側與 B 相距 0.10 m，如圖所示。P 點的電場強度是多少？' + EPS_ZH,
    r'Two point charges, each of $+3.0$ nC, are fixed at A and B, with AB $=0.20$ m. Point P lies on AB produced, beyond B and 0.10 m from B, as shown. What is the electric field strength at P?' + EPS_EN,
    V(EA + EB, 3, NC), [V(EB - EA, 3, NC), V(EB, 3, NC), V(Ef(3.0e-9, 0.20) + EB, 3, NC)],
    r'$E_A=\dfrac{3.0\times10^{-9}}{4\pi\varepsilon_0(0.30)^2}=%s$ N C$^{-1}$，$E_B=\dfrac{3.0\times10^{-9}}{4\pi\varepsilon_0(0.10)^2}=%s$ N C$^{-1}$，兩者都背離電荷，在 P 點同向，所以 $E=%s$ N C$^{-1}$。相減、只計 B、或把 A 至 P 的距離當作 0.20 m 都會得出錯誤答案。' % (
        sf(EA), vm(EB), vm(EA + EB)),
    r'$E_A=\dfrac{3.0\times10^{-9}}{4\pi\varepsilon_0(0.30)^2}=%s$ N C$^{-1}$, $E_B=\dfrac{3.0\times10^{-9}}{4\pi\varepsilon_0(0.10)^2}=%s$ N C$^{-1}$. Both point away from the charges, i.e. in the same direction at P, so $E=%s$ N C$^{-1}$. Subtracting, using B only, or taking AP as 0.20 m gives wrong answers.' % (
        sf(EA), vm(EB), vm(EA + EB)),
    fig=fline([('c', 0, 1, r'$+3.0$ nC', 'A'), ('c', 3.0, 1, r'$+3.0$ nC', 'B'), ('p', 4.5, 'P', None)],
              [(0, 3.0, '0.20 m', 0), (3.0, 4.5, '0.10 m', 0)])))

# M30
Q.append(mc(2,
    r'以下哪些陳述是正確的？\\(1) 兩個相同的 $+Q$ 點電荷連線的中點，電場強度為零。\\(2) $+Q$ 和 $-Q$ 兩個點電荷連線的中點，電場指向 $-Q$。\\(3) $+Q$ 和 $-Q$ 兩個點電荷之間的連線上有一點的電場強度為零。',
    r'Which of the following statements is/are correct?\\(1) At the midpoint of the line joining two identical point charges $+Q$, the field strength is zero.\\(2) At the midpoint of the line joining point charges $+Q$ and $-Q$, the field points towards $-Q$.\\(3) There is a point on the line between point charges $+Q$ and $-Q$ where the field strength is zero.',
    st('12'), [st('1'), st('23'), st('123')],
    r'(1) 正確：兩個電場大小相等、方向相反。(2) 正確：$+Q$ 的電場背離 $+Q$（即指向 $-Q$），$-Q$ 的電場指向 $-Q$，兩者同向。(3) 錯：兩電荷之間各點的兩個電場都指向 $-Q$，不能抵消。',
    r'(1) is correct: the two fields are equal and opposite. (2) is correct: the field of $+Q$ points away from $+Q$ (towards $-Q$) and the field of $-Q$ points towards $-Q$, so they add. (3) is wrong: between the charges both fields point towards $-Q$ and cannot cancel.'))

# M31
EP, EQ_, dd = 9.0e4, 4.0e4, 0.10
rp = dd / (math.sqrt(EP / EQ_) - 1)
Q.append(mc(3,
    r'P 和 R 兩點在一個孤立點電荷的同一條電場線上，R 比 P 離電荷遠 0.10 m。P 點的電場強度為 $9.0\times10^{4}$ N C$^{-1}$，R 點的為 $4.0\times10^{4}$ N C$^{-1}$。P 點與點電荷相距多遠？',
    r'Points P and R lie on the same field line of an isolated point charge, with R 0.10 m farther from the charge than P. The field strength at P is $9.0\times10^{4}$ N C$^{-1}$ and at R is $4.0\times10^{4}$ N C$^{-1}$. How far is P from the point charge?',
    V(rp, 2, 'm'), [V(dd / (EP / EQ_ - 1), 2, 'm'), V(rp + dd, 2, 'm'), V(dd, 2, 'm')],
    r'$\dfrac{E_P}{E_R}=\left(\dfrac{r+0.10}{r}\right)^2=\dfrac{9}{4}$，$\dfrac{r+0.10}{r}=\dfrac{3}{2}$，$r=0.20$ m。0.080 m 是忘了開方；0.30 m 是 R 與電荷的距離。',
    r'$\dfrac{E_P}{E_R}=\left(\dfrac{r+0.10}{r}\right)^2=\dfrac{9}{4}$, so $\dfrac{r+0.10}{r}=\dfrac{3}{2}$ and $r=0.20$ m. 0.080 m forgets the square root; 0.30 m is the distance of R from the charge.'))
assert sf(dd / (EP / EQ_ - 1), 2) == '0.080'

# M32
m, q, E = 4.0e-14, 6.4e-18, 1.0e5
Fe = q * E
W = m * g
a = (Fe - W) / m
Q.append(mc(3,
    r'一顆質量為 $4.0\times10^{-14}$ kg、帶 $-6.4\times10^{-18}$ C 電荷的油滴，在一個電場強度為 $1.0\times10^{5}$ N C$^{-1}$、方向垂直向下的均勻電場中。油滴的加速度是多少？（$g=9.81$ m s$^{-2}$；不計空氣阻力）',
    r'An oil drop of mass $4.0\times10^{-14}$ kg carries a charge of $-6.4\times10^{-18}$ C. It is in a uniform electric field of field strength $1.0\times10^{5}$ N C$^{-1}$ pointing vertically downwards. What is the acceleration of the oil drop? ($g=9.81$ m s$^{-2}$; neglect air resistance)',
    ('%s，向上' % V(a, 2, r'm s$^{-2}$'), '%s, upwards' % V(a, 2, r'm s$^{-2}$')),
    [('%s，向下' % V(a, 2, r'm s$^{-2}$'), '%s, downwards' % V(a, 2, r'm s$^{-2}$')),
     ('%s，向上' % V(Fe / m, 2, r'm s$^{-2}$'), '%s, upwards' % V(Fe / m, 2, r'm s$^{-2}$')),
     ('%s，向下' % V((Fe + W) / m, 2, r'm s$^{-2}$'), '%s, downwards' % V((Fe + W) / m, 2, r'm s$^{-2}$'))],
    r'油滴帶負電，電力向上：$F=qE=%s$ N；重量 $mg=%s$ N。合力 $=%s$ N，向上；$a=\dfrac{%s}{4.0\times10^{-14}}=%s$ m s$^{-2}$，向上。%s m s$^{-2}$ 是忘了重量；%s m s$^{-2}$ 是把電力方向弄錯。' % (
        sci(Fe, 2), sci(W, 3), sci(Fe - W, 3), sci(Fe - W, 3), sf(a, 2), sf(Fe / m, 2), sf((Fe + W) / m, 2)),
    r'The drop is negative, so the electric force is upwards: $F=qE=%s$ N; weight $mg=%s$ N. Net force $=%s$ N upwards; $a=\dfrac{%s}{4.0\times10^{-14}}=%s$ m s$^{-2}$ upwards. %s m s$^{-2}$ ignores the weight; %s m s$^{-2}$ has the electric force in the wrong direction.' % (
        sci(Fe, 2), sci(W, 3), sci(Fe - W, 3), sci(Fe - W, 3), sf(a, 2), sf(Fe / m, 2), sf((Fe + W) / m, 2))))

# M33
E1 = 5.0e3
E2 = E1 / 4
F = 2.0e-9 * E2
Q.append(mc(2,
    r'與孤立點電荷 $X$ 相距 0.30 m 的一點的電場強度為 $5.0\times10^{3}$ N C$^{-1}$。把一個 $+2.0$ nC 的細小電荷放在與 $X$ 相距 0.60 m 的位置，它所受的電力是多少？（1 nC $=10^{-9}$ C）',
    r'The electric field strength at a point 0.30 m from an isolated point charge $X$ is $5.0\times10^{3}$ N C$^{-1}$. A small charge of $+2.0$ nC is placed 0.60 m from $X$. What is the electric force on it? (1 nC $=10^{-9}$ C)',
    V(F, 2, 'N'), [V(2 * F, 2, 'N'), V(4 * F, 2, 'N'), V(F * 1e9, 2, 'N')],
    r'0.60 m 處 $E=5.0\times10^{3}\times\left(\dfrac{0.30}{0.60}\right)^2=%s$ N C$^{-1}$；$F=qE=(2.0\times10^{-9})(%s)=%s$ N。$%s$ N 是用了 $E\propto\dfrac{1}{r}$；$%s$ N 是沒有考慮距離改變；%s N 是沒有把 nC 換算成 C。' % (
        sf(E2), sf(E2), sci(F, 2), sci(2 * F, 2), sci(4 * F, 2), sf(F * 1e9, 2)),
    r'At 0.60 m, $E=5.0\times10^{3}\times\left(\dfrac{0.30}{0.60}\right)^2=%s$ N C$^{-1}$; $F=qE=(2.0\times10^{-9})(%s)=%s$ N. $%s$ N uses $E\propto\dfrac{1}{r}$; $%s$ N ignores the change in distance; %s N does not convert nC to C.' % (
        sf(E2), sf(E2), sci(F, 2), sci(2 * F, 2), sci(4 * F, 2), sf(F * 1e9, 2))))

# =====================================================================
# 庫侖定律 MC（17）
# =====================================================================
T = 'coul'

# C1
F = Ff(4.0e-9, 6.0e-9, 0.12)
Q.append(mc(1,
    r'兩個細小帶電球體分別帶 $+4.0$ nC 和 $+6.0$ nC，兩者中心相距 0.12 m。兩球可視為點電荷。它們之間的靜電力的量值是多少？' + EPS_ZH,
    r'Two small charged spheres carry $+4.0$ nC and $+6.0$ nC, with centres 0.12 m apart. They can be treated as point charges. What is the magnitude of the electrostatic force between them?' + EPS_EN,
    V(F, 2, 'N'), [V(F * 0.12, 2, 'N'), V(F * 1e6, 2, 'N'), V(F * 4 * math.pi, 2, 'N')],
    r'$F=\dfrac{Q_1Q_2}{4\pi\varepsilon_0r^2}=\dfrac{(4.0\times10^{-9})(6.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.12)^2}=%s$ N。$%s$ N：$r$ 未平方；%s N：把 nC 當作 $\mu$C；$%s$ N：漏了 $4\pi$。' % (
        sci(F, 2), sci(F * 0.12, 2), sf(F * 1e6, 2), sci(F * 4 * math.pi, 2)),
    r'$F=\dfrac{Q_1Q_2}{4\pi\varepsilon_0r^2}=\dfrac{(4.0\times10^{-9})(6.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.12)^2}=%s$ N. $%s$ N: $r$ not squared; %s N: nC taken as $\mu$C; $%s$ N: $4\pi$ omitted.' % (
        sci(F, 2), sci(F * 0.12, 2), sf(F * 1e6, 2), sci(F * 4 * math.pi, 2))))
assert sci(F * 0.12, 2) != sci(F, 2)

# C2
F = Ff(2.0e-6, 3.0e-6, 0.50)
Q.append(mc(1,
    r'點電荷 $+2.0$ $\mu$C 和 $-3.0$ $\mu$C 相距 50 cm。它們之間的靜電力是怎樣的？（1 $\mu$C $=10^{-6}$ C）' + EPS_ZH,
    r'Point charges of $+2.0$ $\mu$C and $-3.0$ $\mu$C are 50 cm apart. What is the electrostatic force between them? (1 $\mu$C $=10^{-6}$ C)' + EPS_EN,
    ('%s，互相吸引' % V(F, 2, 'N'), '%s, attractive' % V(F, 2, 'N')),
    [('%s，互相排斥' % V(F, 2, 'N'), '%s, repulsive' % V(F, 2, 'N')),
     ('%s，互相吸引' % V(F * 0.25 / 2500, 2, 'N'), '%s, attractive' % V(F * 0.25 / 2500, 2, 'N')),
     ('%s，互相吸引' % V(F * 0.5, 2, 'N'), '%s, attractive' % V(F * 0.5, 2, 'N'))],
    r'$F=\dfrac{(2.0\times10^{-6})(3.0\times10^{-6})}{4\pi(8.85\times10^{-12})(0.50)^2}=%s$ N；異性電荷互相吸引。$%s$ N 是 50 cm 未換算成 m；%s N 是 $r$ 未平方。' % (
        sf(F, 2), sci(F * 0.25 / 2500, 2), sf(F * 0.5, 2)),
    r'$F=\dfrac{(2.0\times10^{-6})(3.0\times10^{-6})}{4\pi(8.85\times10^{-12})(0.50)^2}=%s$ N; unlike charges attract. $%s$ N: 50 cm not converted to m; %s N: $r$ not squared.' % (
        sf(F, 2), sci(F * 0.25 / 2500, 2), sf(F * 0.5, 2))))

# C3
Q.append(mc(1,
    r'兩個點電荷相距 $r$ 時，彼此之間的靜電力為 $F$。若兩個電荷的電荷量都加倍，而距離變為 $3r$，靜電力變為多少？',
    r'Two point charges a distance $r$ apart exert an electrostatic force $F$ on each other. If both charges are doubled and the separation becomes $3r$, what is the new force?',
    r'$\dfrac{4F}{9}$', [r'$\dfrac{4F}{3}$', r'$\dfrac{2F}{9}$', r'$\dfrac{9F}{4}$'],
    r'$F\propto\dfrac{Q_1Q_2}{r^2}$：$\dfrac{2\times2}{3^2}=\dfrac{4}{9}$。$\dfrac{4F}{3}$ 是 $r$ 未平方；$\dfrac{2F}{9}$ 是只把一個電荷加倍；$\dfrac{9F}{4}$ 是把比例倒轉。',
    r'$F\propto\dfrac{Q_1Q_2}{r^2}$: $\dfrac{2\times2}{3^2}=\dfrac{4}{9}$. $\dfrac{4F}{3}$: $r$ not squared; $\dfrac{2F}{9}$: only one charge doubled; $\dfrac{9F}{4}$: ratio inverted.'))

# C4
Q.append(mc(1,
    r'兩個點電荷之間的靜電力為 $F$。以下哪一項改變會令靜電力變為 $4F$？',
    r'The electrostatic force between two point charges is $F$. Which of the following changes would make the force $4F$?',
    ('把兩者的距離減半', 'halving the separation'),
    [('把兩者的距離加倍', 'doubling the separation'), ('把其中一個電荷加倍', 'doubling one of the charges'), ('把兩個電荷都減半', 'halving both charges')],
    r'$F\propto\dfrac{1}{r^2}$，距離減半，力變為 4 倍。距離加倍得 $\dfrac{F}{4}$；一個電荷加倍得 $2F$；兩個電荷都減半得 $\dfrac{F}{4}$。',
    r'$F\propto\dfrac{1}{r^2}$, so halving $r$ makes the force 4 times. Doubling $r$ gives $\dfrac{F}{4}$; doubling one charge gives $2F$; halving both charges gives $\dfrac{F}{4}$.'))

# C5（改：避免與 D1-b2 同數據；改為異號電荷互相吸引）
F = 1.8
q1c5, q2c5 = 3.0e-6, 6.0e-6
r = math.sqrt(K * q1c5 * q2c5 / F)
rnc = math.sqrt(K * q1c5 * q2c5 * 1e-6 / F)
r4p = math.sqrt(q1c5 * q2c5 / (EPS * F))
Q.append(mc(2,
    r'點電荷 $+3.0$ $\mu$C 和 $-6.0$ $\mu$C 互相吸引的力為 1.8 N。兩者相距多遠？（1 $\mu$C $=10^{-6}$ C）' + EPS_ZH,
    r'Point charges of $+3.0$ $\mu$C and $-6.0$ $\mu$C attract each other with a force of 1.8 N. How far apart are they? (1 $\mu$C $=10^{-6}$ C)' + EPS_EN,
    V(r, 2, 'm'), [V(r ** 2, 2, 'm'), V(rnc, 2, 'm'), V(r4p, 2, 'm')],
    r'$r=\sqrt{\dfrac{Q_1Q_2}{4\pi\varepsilon_0F}}=\sqrt{\dfrac{(3.0\times10^{-6})(6.0\times10^{-6})}{4\pi(8.85\times10^{-12})(1.8)}}=%s$ m（計算時只用電荷的量值）。%s m 是忘了開方；$%s$ m 是把 $\mu$C 當作 nC；%s m 是漏了 $4\pi$。' % (
        sf(r, 2), sf(r ** 2, 2), vm(rnc, 2), sf(r4p, 2)),
    r'$r=\sqrt{\dfrac{Q_1Q_2}{4\pi\varepsilon_0F}}=\sqrt{\dfrac{(3.0\times10^{-6})(6.0\times10^{-6})}{4\pi(8.85\times10^{-12})(1.8)}}=%s$ m (using the magnitudes of the charges only). %s m: square root not taken; $%s$ m: $\mu$C taken as nC; %s m: $4\pi$ omitted.' % (
        sf(r, 2), sf(r ** 2, 2), vm(rnc, 2), sf(r4p, 2))))

# C6（改：「沒有開方」的選項單位是 C$^2$，換成漏了 $4\pi$）
F, r = 2.5e-5, 0.30
qq = math.sqrt(F * r ** 2 / K)
Q.append(mc(2,
    r'兩個帶等量同性電荷的細小球體相距 0.30 m，互相排斥的力為 $2.5\times10^{-5}$ N。每個球體的電荷量是多少？' + EPS_ZH,
    r'Two small spheres carrying equal like charges are 0.30 m apart and repel each other with a force of $2.5\times10^{-5}$ N. What is the magnitude of the charge on each sphere?' + EPS_EN,
    V(qq, 2, 'C'), [V(math.sqrt(EPS * r ** 2 * F), 2, 'C'), V(math.sqrt(F * r / K), 2, 'C'), V(qq / 2, 2, 'C')],
    r'$F=\dfrac{q^2}{4\pi\varepsilon_0r^2}$，$q=\sqrt{4\pi\varepsilon_0r^2F}=\sqrt{4\pi(8.85\times10^{-12})(0.30)^2(2.5\times10^{-5})}=%s$ C。$%s$ C 是漏了 $4\pi$；$%s$ C 是 $r$ 未平方；$%s$ C 是誤以為求得的是兩球的總電荷而再除以 2。' % (
        sci(qq, 2), sci(math.sqrt(EPS * r ** 2 * F), 2), sci(math.sqrt(F * r / K), 2), sci(qq / 2, 2)),
    r'$F=\dfrac{q^2}{4\pi\varepsilon_0r^2}$, so $q=\sqrt{4\pi\varepsilon_0r^2F}=\sqrt{4\pi(8.85\times10^{-12})(0.30)^2(2.5\times10^{-5})}=%s$ C. $%s$ C: $4\pi$ omitted; $%s$ C: $r$ not squared; $%s$ C: wrongly treats the result as the total charge of both spheres and halves it.' % (
        sci(qq, 2), sci(math.sqrt(EPS * r ** 2 * F), 2), sci(math.sqrt(F * r / K), 2), sci(qq / 2, 2))))

# C7
Q.append(mc(3,
    r'兩個相同的細小金屬球分別帶 $+5q$ 和 $-q$，相距 $r$ 時互相吸引的力為 $F$。兩球互相接觸後分開，並放在相距 $\dfrac{r}{2}$ 的位置。它們之間的力是怎樣的？',
    r'Two identical small metal spheres carry $+5q$ and $-q$. When they are a distance $r$ apart, they attract each other with a force $F$. The spheres are made to touch, then separated and placed $\dfrac{r}{2}$ apart. What is the force between them now?',
    (r'$\dfrac{16F}{5}$，互相排斥', r'$\dfrac{16F}{5}$, repulsive'),
    [(r'$\dfrac{16F}{5}$，互相吸引', r'$\dfrac{16F}{5}$, attractive'), (r'$\dfrac{4F}{5}$，互相排斥', r'$\dfrac{4F}{5}$, repulsive'),
     (r'$\dfrac{8F}{5}$，互相排斥', r'$\dfrac{8F}{5}$, repulsive')],
    r'接觸後總電荷 $+4q$ 平分，每球 $+2q$，同性相斥。$F\propto\dfrac{Q_1Q_2}{r^2}$：$\dfrac{F^{\prime}}{F}=\dfrac{(2q)(2q)}{(5q)(q)}\times\dfrac{r^2}{(r/2)^2}=\dfrac{4}{5}\times4=\dfrac{16}{5}$。$\dfrac{4F}{5}$ 是忘了距離改變；$\dfrac{8F}{5}$ 是 $r$ 未平方。',
    r'After contact the total charge $+4q$ is shared equally: $+2q$ each, so they repel. $F\propto\dfrac{Q_1Q_2}{r^2}$: $\dfrac{F^{\prime}}{F}=\dfrac{(2q)(2q)}{(5q)(q)}\times\dfrac{r^2}{(r/2)^2}=\dfrac{4}{5}\times4=\dfrac{16}{5}$. $\dfrac{4F}{5}$ ignores the change in distance; $\dfrac{8F}{5}$ does not square $r$.'))

# C8（改：避免與 D1-b2 質子題重複；改為兩粒 α 粒子）
MA = 6.64e-27
qal = 2 * E0
ratio = K * qal ** 2 / (G * MA ** 2)
Q.append(mc(2,
    r'兩粒 $\alpha$ 粒子之間的靜電力與萬有引力之比是多少？（$\alpha$ 粒子的電荷 $=+3.20\times10^{-19}$ C；$\alpha$ 粒子的質量 $=6.64\times10^{-27}$ kg；$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$；$\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$）',
    r'What is the ratio of the electrostatic force to the gravitational force between two $\alpha$ particles? (charge of $\alpha$ particle $=+3.20\times10^{-19}$ C; mass of $\alpha$ particle $=6.64\times10^{-27}$ kg; $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$; $\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$)',
    V(ratio, 3), [V(1 / ratio, 3), V(K * qal ** 2 / (G * MA), 3), V(K * qal / (G * MA), 3)],
    r'$\dfrac{F_e}{F_g}=\dfrac{q^2/(4\pi\varepsilon_0r^2)}{Gm^2/r^2}=\dfrac{q^2}{4\pi\varepsilon_0Gm^2}=\dfrac{(3.20\times10^{-19})^2}{4\pi(8.85\times10^{-12})(6.67\times10^{-11})(6.64\times10^{-27})^2}=%s$，與距離無關。$%s$ 是比例倒轉；$%s$ 是質量忘了平方；$%s$ 是電荷和質量都忘了平方。' % (
        sci(ratio), sci(1 / ratio), sci(K * qal ** 2 / (G * MA)), sci(K * qal / (G * MA))),
    r'$\dfrac{F_e}{F_g}=\dfrac{q^2/(4\pi\varepsilon_0r^2)}{Gm^2/r^2}=\dfrac{q^2}{4\pi\varepsilon_0Gm^2}=\dfrac{(3.20\times10^{-19})^2}{4\pi(8.85\times10^{-12})(6.67\times10^{-11})(6.64\times10^{-27})^2}=%s$, independent of distance. $%s$: ratio inverted; $%s$: mass not squared; $%s$: neither the charge nor the mass is squared.' % (
        sci(ratio), sci(1 / ratio), sci(K * qal ** 2 / (G * MA)), sci(K * qal / (G * MA)))))

# C9（改：避免與 D1-b2 原子核內兩粒質子題重複；改為食鹽晶體中的離子）
r = 2.8e-10
F = K * E0 ** 2 / r ** 2
Q.append(mc(2,
    r'在食鹽晶體中，一粒鈉離子（電荷 $+1.60\times10^{-19}$ C）與相鄰的一粒氯離子（電荷 $-1.60\times10^{-19}$ C）相距 $2.8\times10^{-10}$ m。兩者可視為點電荷。它們之間的靜電力的量值是多少？' + EPS_ZH,
    r'In a crystal of common salt, a sodium ion (charge $+1.60\times10^{-19}$ C) and a neighbouring chloride ion (charge $-1.60\times10^{-19}$ C) are $2.8\times10^{-10}$ m apart. They can be treated as point charges. What is the magnitude of the electrostatic force between them?' + EPS_EN,
    V(F, 2, 'N'), [V(F * r, 2, 'N'), V(F * 4 * math.pi, 2, 'N'), V(F / E0, 2, 'N')],
    r'$F=\dfrac{(1.60\times10^{-19})^2}{4\pi(8.85\times10^{-12})(2.8\times10^{-10})^2}=%s$ N。$%s$ N：$r$ 未平方；$%s$ N：漏了 $4\pi$；$%s$ N：電荷未平方。' % (
        sci(F, 2), sci(F * r, 2), sci(F * 4 * math.pi, 2), sci(F / E0, 2)),
    r'$F=\dfrac{(1.60\times10^{-19})^2}{4\pi(8.85\times10^{-12})(2.8\times10^{-10})^2}=%s$ N. $%s$ N: $r$ not squared; $%s$ N: $4\pi$ omitted; $%s$ N: charge not squared.' % (
        sci(F, 2), sci(F * r, 2), sci(F * 4 * math.pi, 2), sci(F / E0, 2))))

# C10
Q.append(mc(1,
    r'以下哪些有關兩個點電荷之間的靜電力的陳述是正確的？\\(1) 靜電力可以是吸力，也可以是斥力。\\(2) 靜電力沿兩個電荷的連線作用。\\(3) 兩者的距離增至 10 倍時，靜電力變為原來的 $\dfrac{1}{100}$。',
    r'Which of the following statements about the electrostatic force between two point charges is/are correct?\\(1) The force can be attractive or repulsive.\\(2) The force acts along the line joining the two charges.\\(3) When the separation is increased to 10 times, the force becomes $\dfrac{1}{100}$ of the original.',
    st('123'), [st('12'), st('13'), st('23')],
    r'(1) 異性相吸、同性相斥。(2) 庫侖力沿兩電荷的連線。(3) $F\propto\dfrac{1}{r^2}$，$\dfrac{1}{10^2}=\dfrac{1}{100}$。三項都正確。',
    r'(1) Unlike charges attract and like charges repel. (2) The Coulomb force acts along the line joining the charges. (3) $F\propto\dfrac{1}{r^2}$, $\dfrac{1}{10^2}=\dfrac{1}{100}$. All three are correct.'))

# C11 線圖（改：避免與 D1-b2 同題；改為已知一球電荷，求另一球電荷；選項單位一致）
grad = 4.0e-4 / 400
qA11 = 5.0e-9
qq = grad / (K * qA11)
Q.append(mc(3,
    r'細小球體 A 帶 $+5.0$ nC，細小球體 B 帶同號的未知電荷 $q$，兩者可視為點電荷。一名學生改變兩者的距離 $r$，量度它們之間的靜電力 $F$，並繪畫 $F$ 對 $\dfrac{1}{r^2}$ 的線圖，如下所示。$q$ 的量值是多少？（1 nC $=10^{-9}$ C）' + EPS_ZH,
    r'Small sphere A carries $+5.0$ nC and small sphere B carries an unknown charge $q$ of the same sign. Both can be treated as point charges. A student varies their separation $r$, measures the electrostatic force $F$ between them and plots $F$ against $\dfrac{1}{r^2}$, as shown. What is the magnitude of $q$? (1 nC $=10^{-9}$ C)' + EPS_EN,
    V(qq, 2, 'C'), [V(grad / qA11, 2, 'C'), V(grad / K * qA11, 2, 'C'), V(math.sqrt(grad / K), 2, 'C')],
    r'斜率 $=\dfrac{4.0\times10^{-4}}{400}=1.0\times10^{-6}$ N m$^2$ $=\dfrac{(5.0\times10^{-9})q}{4\pi\varepsilon_0}$。$q=\dfrac{4\pi(8.85\times10^{-12})(1.0\times10^{-6})}{5.0\times10^{-9}}=%s$ C。$%s$ C 是漏了 $4\pi\varepsilon_0$；$%s$ C 是把除以 $5.0\times10^{-9}$ 誤作乘以；$%s$ C 是誤以為兩球的電荷相等而開方。' % (
        sci(qq, 2), vm(grad / qA11, 2), sci(grad / K * qA11, 2), sci(math.sqrt(grad / K), 2)),
    r'Slope $=\dfrac{4.0\times10^{-4}}{400}=1.0\times10^{-6}$ N m$^2$ $=\dfrac{(5.0\times10^{-9})q}{4\pi\varepsilon_0}$. $q=\dfrac{4\pi(8.85\times10^{-12})(1.0\times10^{-6})}{5.0\times10^{-9}}=%s$ C. $%s$ C: $4\pi\varepsilon_0$ omitted; $%s$ C: multiplies by $5.0\times10^{-9}$ instead of dividing; $%s$ C: wrongly assumes the two charges are equal and takes a square root.' % (
        sci(qq, 2), vm(grad / qA11, 2), sci(grad / K * qA11, 2), sci(math.sqrt(grad / K), 2)),
    fig=fgraph(5, 5, ['0', '100', '200', '300', '400', '500'], [str(j) for j in range(6)], [(0, 0), (5, 5)], [(4, 4)],
               r'$\dfrac{1}{r^2}$ / m$^{-2}$', r'$F$ / $10^{-4}$ N', sc=0.8)))

# C12
Q.append(mc(2,
    r'帶電小球 A 放在絕緣支架上，支架放在電子秤上。另一個帶同性電荷的小球 B 固定在 A 的正上方，兩球中心相距 4.0 cm 時，電子秤的讀數比 B 不在時增加了 0.36 g。把 B 移到兩球中心相距 2.0 cm 的位置，電子秤的讀數比 B 不在時增加多少？（兩球可視為點電荷。）',
    r'A charged small ball A is on an insulating stand placed on an electronic balance. Another small ball B with a like charge is fixed directly above A. When the centres are 4.0 cm apart, the balance reading is 0.36 g more than when B is absent. B is moved so that the centres are 2.0 cm apart. By how much is the reading now greater than when B is absent? (The balls can be treated as point charges.)',
    '1.44 g', ['0.72 g', '0.090 g', '0.18 g'],
    r'讀數的增加與 A 所受的斥力成正比。$F\propto\dfrac{1}{r^2}$，距離減半，力變為 4 倍：$0.36\times4=1.44$ g。0.72 g 是 $r$ 未平方；0.090 g 和 0.18 g 是把比例倒轉。',
    r'The increase in reading is proportional to the repulsive force on A. $F\propto\dfrac{1}{r^2}$: halving the distance makes the force 4 times, $0.36\times4=1.44$ g. 0.72 g: $r$ not squared; 0.090 g and 0.18 g: ratio inverted.'))

# C13（改：避免與 D1-b2 同題；改為以 kg、m、s 和 C 表示 $\varepsilon_0$ 的單位）
Q.append(mc(2,
    r'庫侖定律寫成 $F=\dfrac{Q_1Q_2}{4\pi\varepsilon_0r^2}$。以 kg、m、s 和 C 表示，$\varepsilon_0$ 的單位是甚麼？',
    r'Coulomb’s law is written as $F=\dfrac{Q_1Q_2}{4\pi\varepsilon_0r^2}$. Expressed in terms of kg, m, s and C, what is the unit of $\varepsilon_0$?',
    r'C$^2$ kg$^{-1}$ m$^{-3}$ s$^{2}$', [r'kg m$^{3}$ s$^{-2}$ C$^{-2}$', r'C$^2$ kg$^{-1}$ m$^{-1}$ s$^{2}$', r'C$^2$ kg$^{-1}$ m$^{-3}$ s$^{-2}$'],
    r'$\varepsilon_0=\dfrac{Q_1Q_2}{4\pi Fr^2}$，單位 $=\dfrac{\text{C}^2}{\text{N m}^2}$。1 N $=1$ kg m s$^{-2}$，所以單位 $=\dfrac{\text{C}^2}{(\text{kg m s}^{-2})\text{ m}^2}=$ C$^2$ kg$^{-1}$ m$^{-3}$ s$^{2}$。kg m$^3$ s$^{-2}$ C$^{-2}$ 是 $\dfrac{1}{4\pi\varepsilon_0}$ 的單位；C$^2$ kg$^{-1}$ m$^{-1}$ s$^{2}$ 是漏了 $r^2$ 的 m$^2$；C$^2$ kg$^{-1}$ m$^{-3}$ s$^{-2}$ 是 s 的次方正負號錯誤。',
    r'$\varepsilon_0=\dfrac{Q_1Q_2}{4\pi Fr^2}$, unit $=\dfrac{\text{C}^2}{\text{N m}^2}$. 1 N $=1$ kg m s$^{-2}$, so the unit is $\dfrac{\text{C}^2}{(\text{kg m s}^{-2})\text{ m}^2}=$ C$^2$ kg$^{-1}$ m$^{-3}$ s$^{2}$. kg m$^3$ s$^{-2}$ C$^{-2}$ is the unit of $\dfrac{1}{4\pi\varepsilon_0}$; C$^2$ kg$^{-1}$ m$^{-1}$ s$^{2}$ leaves out the m$^2$ from $r^2$; C$^2$ kg$^{-1}$ m$^{-3}$ s$^{-2}$ has the wrong sign for the power of s.'))

# C14
F = Ff(3.0e-9, 8.0e-9, 0.040)
Q.append(mc(1,
    r'兩粒小珠分別帶 $+3.0$ nC 和 $-8.0$ nC，相距 4.0 cm。兩者可視為點電荷。它們之間的靜電力的量值是多少？' + EPS_ZH,
    r'Two small beads carry $+3.0$ nC and $-8.0$ nC and are 4.0 cm apart. They can be treated as point charges. What is the magnitude of the electrostatic force between them?' + EPS_EN,
    V(F, 2, 'N'), [V(F * 0.04 ** 2 / 16, 2, 'N'), V(F * 0.04, 2, 'N'), V(F * 4 * math.pi, 2, 'N')],
    r'$F=\dfrac{(3.0\times10^{-9})(8.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.040)^2}=%s$ N。$%s$ N：4.0 cm 未換算成 m；$%s$ N：$r$ 未平方；$%s$ N：漏了 $4\pi$。' % (
        sci(F, 2), sci(F * 0.04 ** 2 / 16, 2), sci(F * 0.04, 2), sci(F * 4 * math.pi, 2)),
    r'$F=\dfrac{(3.0\times10^{-9})(8.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.040)^2}=%s$ N. $%s$ N: 4.0 cm not converted to m; $%s$ N: $r$ not squared; $%s$ N: $4\pi$ omitted.' % (
        sci(F, 2), sci(F * 0.04 ** 2 / 16, 2), sci(F * 0.04, 2), sci(F * 4 * math.pi, 2))))

# C15
Q.append(mc(3,
    r'兩個點電荷相距 $r$ 時，彼此之間的靜電力為 $8.0\times10^{-4}$ N。把兩者的距離增加 0.10 m 後，靜電力變為 $2.0\times10^{-4}$ N。$r$ 是多少？',
    r'Two point charges a distance $r$ apart exert a force of $8.0\times10^{-4}$ N on each other. When the separation is increased by 0.10 m, the force becomes $2.0\times10^{-4}$ N. What is $r$?',
    '0.10 m', ['0.033 m', '0.20 m', '0.30 m'],
    r'力變為 $\dfrac{1}{4}$，距離變為 2 倍：$r+0.10=2r$，$r=0.10$ m。0.033 m 是誤用 $r+0.10=4r$（忘了開方）；0.20 m 是新的距離。',
    r'The force becomes $\dfrac{1}{4}$, so the separation doubles: $r+0.10=2r$, $r=0.10$ m. 0.033 m wrongly uses $r+0.10=4r$ (no square root); 0.20 m is the new separation.'))

# C16
Q.append(mc(2,
    r'兩個細小球體共帶 $+12$ nC 的電荷，兩者都帶正電，並固定在相距不變的位置。以下哪一種電荷分配會令兩者之間的靜電力最大？',
    r'Two small spheres carry a total charge of $+12$ nC, both positive, and are fixed a constant distance apart. Which of the following distributions of charge gives the largest electrostatic force between them?',
    ('6 nC 和 6 nC', '6 nC and 6 nC'), [('4 nC 和 8 nC', '4 nC and 8 nC'), ('2 nC 和 10 nC', '2 nC and 10 nC'), ('1 nC 和 11 nC', '1 nC and 11 nC')],
    r'$F\propto Q_1Q_2$。乘積分別為 $6\times6=36$、$4\times8=32$、$2\times10=20$、$1\times11=11$，兩者相等時乘積最大。',
    r'$F\propto Q_1Q_2$. The products are $6\times6=36$, $4\times8=32$, $2\times10=20$ and $1\times11=11$; the product is largest when the charges are equal.'))

# C17
qa = -2.5e10 * E0
F = Ff(abs(qa), 6.0e-9, 0.20)
Q.append(mc(2,
    r'一個不帶電的細小金屬球獲得 $2.5\times10^{10}$ 粒電子。它與另一個帶 $+6.0$ nC 的細小球體相距 0.20 m。兩者之間的靜電力是怎樣的？（%s）' % EZ + EPS_ZH,
    r'An uncharged small metal ball gains $2.5\times10^{10}$ electrons. It is 0.20 m from another small ball carrying $+6.0$ nC. What is the electrostatic force between them? (%s)' % EE + EPS_EN,
    ('%s，互相吸引' % V(F, 2, 'N'), '%s, attractive' % V(F, 2, 'N')),
    [('%s，互相排斥' % V(F, 2, 'N'), '%s, repulsive' % V(F, 2, 'N')),
     ('%s，互相吸引' % V(F * 0.20, 2, 'N'), '%s, attractive' % V(F * 0.20, 2, 'N')),
     ('%s，互相排斥' % V(F * 0.20, 2, 'N'), '%s, repulsive' % V(F * 0.20, 2, 'N'))],
    r'金屬球的電荷 $=(2.5\times10^{10})(-1.60\times10^{-19})=-4.0\times10^{-9}$ C。$F=\dfrac{(4.0\times10^{-9})(6.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.20)^2}=%s$ N，異性相吸。$%s$ N 是 $r$ 未平方。' % (
        sci(F, 2), sci(F * 0.20, 2)),
    r'Charge on the ball $=(2.5\times10^{10})(-1.60\times10^{-19})=-4.0\times10^{-9}$ C. $F=\dfrac{(4.0\times10^{-9})(6.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.20)^2}=%s$ N, attractive (unlike charges). $%s$ N: $r$ not squared.' % (
        sci(F, 2), sci(F * 0.20, 2))))

# =====================================================================
# 電場強度 SQ（20）
# =====================================================================
T = 'efield'

# E1
Qc = 12e-9
EP = Ef(Qc, 0.20)
ER = Ef(Qc, 0.40)
Fe = E0 * EP
Q.append(sq(1,
    r'下圖顯示一個 $+12$ nC 的孤立點電荷 O 周圍的電場線。P 和 R 兩點與 O 分別相距 0.20 m 和 0.40 m。' + EPS_ZH,
    r'The figure shows the electric field lines around an isolated point charge O of $+12$ nC. Points P and R are 0.20 m and 0.40 m from O respectively.' + EPS_EN,
    [P(2, 3, r'求 P 點的電場強度，並說明其方向。', r'Find the electric field strength at P and state its direction.',
       r'$E_P=\dfrac{12\times10^{-9}}{4\pi(8.85\times10^{-12})(0.20)^2}$ \quad 1M\\$=%s$ N C$^{-1}$，方向背離 O \quad 1A' % vm(EP),
       r'$E_P=\dfrac{12\times10^{-9}}{4\pi(8.85\times10^{-12})(0.20)^2}$ \quad 1M\\$=%s$ N C$^{-1}$, directed away from O \quad 1A' % vm(EP), '1M+1A'),
     P(2, 3, r'不用再代入 $E=\dfrac{Q}{4\pi\varepsilon_0r^2}$，求 R 點的電場強度。', r'Without substituting into $E=\dfrac{Q}{4\pi\varepsilon_0r^2}$ again, find the field strength at R.',
       r'$E\propto\dfrac{1}{r^2}$，距離加倍，$E$ 變為 $\dfrac{1}{4}$ \quad 1M\\$E_R=%s$ N C$^{-1}$ \quad 1A' % sf(ER),
       r'$E\propto\dfrac{1}{r^2}$; doubling the distance gives $\dfrac{1}{4}$ of $E$ \quad 1M\\$E_R=%s$ N C$^{-1}$ \quad 1A' % sf(ER), '1M+1A'),
     P(2, 3, r'一粒電子放在 P 點。求它所受電力的量值，並說明其方向。（%s）' % EZ, r'An electron is placed at P. Find the magnitude of the electric force on it and state its direction. (%s)' % EE,
       r'$F=eE=(1.60\times10^{-19})(%s)=%s$ N \quad 1A\\方向指向 O（與電場相反） \quad 1A' % (vm(EP), sci(Fe)),
       r'$F=eE=(1.60\times10^{-19})(%s)=%s$ N \quad 1A\\Directed towards O (opposite to the field) \quad 1A' % (vm(EP), sci(Fe)), '1A+1A')],
    fig=fradial(1, r'$+12$ nC', [(2.0, 'P'), (4.0, 'R')], [(0, 2.0, '0.20 m', 0), (0, 4.0, '0.40 m', 1)])))

# E2 數據表
qt, Qs = 2.0e-9, 25e-9
rs = [0.10, 0.15, 0.20, 0.30]
Fs = [qt * Ef(Qs, r) for r in rs]
Fd = [sf(F * 1e5, 3) for F in Fs]
Eval = [float(x) * 1e-5 / qt for x in Fd]
Er2 = [e * r ** 2 for e, r in zip(Eval, rs)]
Qfound = Er2[0] / K
Q.append(sq(2,
    r'一名學生把一個帶 $+2.0$ nC 的細小球體放在與一個帶電金屬球的球心相距 $r$ 的位置，並量度細小球體所受的電力 $F$。帶電金屬球可視為位於球心的點電荷，而細小球體不會影響金屬球上的電荷分佈。結果如下表所示。' + EPS_ZH,
    r'A student places a small ball carrying $+2.0$ nC at a distance $r$ from the centre of a charged metal sphere and measures the electric force $F$ on the small ball. The charged sphere can be treated as a point charge at its centre, and the small ball does not affect the charge distribution on the sphere. The results are shown in the table.' + EPS_EN,
    [P(2, 3, r'求 $r=0.10$ m 及 $r=0.20$ m 處的電場強度。', r'Find the electric field strength at $r=0.10$ m and at $r=0.20$ m.',
       r'$E=\dfrac{F}{q}=\dfrac{%s\times10^{-5}}{2.0\times10^{-9}}=%s$ N C$^{-1}$ \quad 1A\\$r=0.20$ m：$E=%s$ N C$^{-1}$ \quad 1A' % (Fd[0], vm(Eval[0]), vm(Eval[2])),
       r'$E=\dfrac{F}{q}=\dfrac{%s\times10^{-5}}{2.0\times10^{-9}}=%s$ N C$^{-1}$ \quad 1A\\At $r=0.20$ m: $E=%s$ N C$^{-1}$ \quad 1A' % (Fd[0], vm(Eval[0]), vm(Eval[2])), '1A+1A'),
     P(2, 4, r'利用表中的數據，說明電場強度 $E$ 與 $r^2$ 成反比。', r'Using the data in the table, show that the field strength $E$ is inversely proportional to $r^2$.',
       r'計算各組的 $Er^2$（或 $Fr^2$） \quad 1M\\$Er^2$ 都約為 %s N m$^2$ C$^{-1}$，是常數，所以 $E\propto\dfrac{1}{r^2}$ \quad 1A' % sf(Er2[0]),
       r'Calculate $Er^2$ (or $Fr^2$) for each set \quad 1M\\$Er^2$ is about %s N m$^2$ C$^{-1}$ for all, a constant, so $E\propto\dfrac{1}{r^2}$ \quad 1A' % sf(Er2[0]), '1M+1A'),
     P(2, 3, r'求金屬球上的電荷。', r'Find the charge on the metal sphere.',
       r'$Q=4\pi\varepsilon_0Er^2=4\pi(8.85\times10^{-12})(%s)$ \quad 1M\\$=%s$ C（約 %s nC） \quad 1A' % (sf(Er2[0]), sci(Qfound), sf(Qfound * 1e9, 2)),
       r'$Q=4\pi\varepsilon_0Er^2=4\pi(8.85\times10^{-12})(%s)$ \quad 1M\\$=%s$ C (about %s nC) \quad 1A' % (sf(Er2[0]), sci(Qfound), sf(Qfound * 1e9, 2)), '1M+1A')],
    fig=table([(r'$r$ / m', ['0.10', '0.15', '0.20', '0.30']), (r'$F$ / $10^{-5}$ N', Fd)])))

# E3
Qc, d = 5.0e-9, 0.40
E1 = Ef(Qc, 0.20)
EPm = 2 * E1
EBR, EAR = Ef(Qc, 0.20), Ef(Qc, 0.60)
ERn = EBR - EAR
Q.append(sq(2,
    r'點電荷 $+5.0$ nC 和 $-5.0$ nC 分別固定在 A 和 B，AB $=0.40$ m。M 是 AB 的中點，R 在 AB 的延線上，在 B 的外側與 B 相距 0.20 m，如圖所示。' + EPS_ZH,
    r'Point charges of $+5.0$ nC and $-5.0$ nC are fixed at A and B respectively, with AB $=0.40$ m. M is the midpoint of AB and R lies on AB produced, beyond B and 0.20 m from B, as shown.' + EPS_EN,
    [P(3, 4, r'求 M 點的電場強度的量值和方向。', r'Find the magnitude and direction of the electric field strength at M.',
       r'每個電荷：$E=\dfrac{5.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.20)^2}=%s$ N C$^{-1}$ \quad 1M\\兩者同向（都指向 B），$E_M=%s$ N C$^{-1}$ \quad 1A\\方向由 A 指向 B \quad 1A' % (sf(E1), vm(EPm)),
       r'Each charge: $E=\dfrac{5.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.20)^2}=%s$ N C$^{-1}$ \quad 1M\\Both in the same direction (towards B): $E_M=%s$ N C$^{-1}$ \quad 1A\\Direction: from A towards B \quad 1A' % (sf(E1), vm(EPm)), '1M+1A+1A'),
     P(3, 4, r'求 R 點的電場強度的量值和方向。', r'Find the magnitude and direction of the electric field strength at R.',
       r'$E_B=%s$ N C$^{-1}$（指向 B），$E_A=\dfrac{5.0\times10^{-9}}{4\pi\varepsilon_0(0.60)^2}=%s$ N C$^{-1}$（背離 A） \quad 1M\\$E_R=%s-%s=%s$ N C$^{-1}$ \quad 1A\\方向指向 B（向左） \quad 1A' % (sf(EBR), sf(EAR), sf(EBR), sf(EAR), sf(ERn)),
       r'$E_B=%s$ N C$^{-1}$ (towards B), $E_A=\dfrac{5.0\times10^{-9}}{4\pi\varepsilon_0(0.60)^2}=%s$ N C$^{-1}$ (away from A) \quad 1M\\$E_R=%s-%s=%s$ N C$^{-1}$ \quad 1A\\Directed towards B (to the left) \quad 1A' % (sf(EBR), sf(EAR), sf(EBR), sf(EAR), sf(ERn)), '1M+1A+1A'),
     P(2, 3, r'解釋為何在 A 與 B 之間沒有電場強度為零的點。', r'Explain why there is no point between A and B where the field strength is zero.',
       r'在 A、B 之間，$+5.0$ nC 的電場背離 A（指向 B），$-5.0$ nC 的電場指向 B \quad 1\\兩個電場同向，只會相加，不能抵消 \quad 1',
       r'Between A and B, the field of $+5.0$ nC points away from A (towards B) and the field of $-5.0$ nC points towards B \quad 1\\The two fields are in the same direction, so they add and cannot cancel \quad 1', '1+1')],
    fig=fline([('c', 0, 1, r'$+5.0$ nC', 'A'), ('p', 2.4, 'M', None), ('c', 4.8, -1, r'$-5.0$ nC', 'B'), ('p', 7.2, 'R', None)],
              [(0, 4.8, '0.40 m', 0), (4.8, 7.2, '0.20 m', 0)])))

# E4
d = 0.60
xN = d / 3
EA, EB = Ef(2.0e-9, 0.30), Ef(8.0e-9, 0.30)
Q.append(sq(2,
    r'點電荷 $+2.0$ nC 和 $+8.0$ nC 分別固定在 A 和 B，AB $=0.60$ m，如圖所示。' + EPS_ZH,
    r'Point charges of $+2.0$ nC and $+8.0$ nC are fixed at A and B respectively, with AB $=0.60$ m, as shown.' + EPS_EN,
    [P(3, 4, r'在 AB 之間有一點 N 的電場強度為零。求 N 與 A 的距離。', r'At a point N between A and B, the field strength is zero. Find the distance of N from A.',
       r'$\dfrac{2.0}{x^2}=\dfrac{8.0}{(0.60-x)^2}$ \quad 1M\\$\dfrac{0.60-x}{x}=2$ \quad 1M\\$x=0.20$ m \quad 1A',
       r'$\dfrac{2.0}{x^2}=\dfrac{8.0}{(0.60-x)^2}$ \quad 1M\\$\dfrac{0.60-x}{x}=2$ \quad 1M\\$x=0.20$ m \quad 1A', '1M+1M+1A'),
     P(3, 4, r'求 AB 中點 M 的電場強度的量值和方向。', r'Find the magnitude and direction of the field strength at the midpoint M of AB.',
       r'$E_A=\dfrac{2.0\times10^{-9}}{4\pi\varepsilon_0(0.30)^2}=%s$ N C$^{-1}$（指向 B），$E_B=%s$ N C$^{-1}$（指向 A） \quad 1M\\$E_M=%s$ N C$^{-1}$ \quad 1A\\方向指向 A \quad 1A' % (sf(EA), sf(EB), sf(EB - EA)),
       r'$E_A=\dfrac{2.0\times10^{-9}}{4\pi\varepsilon_0(0.30)^2}=%s$ N C$^{-1}$ (towards B), $E_B=%s$ N C$^{-1}$ (towards A) \quad 1M\\$E_M=%s$ N C$^{-1}$ \quad 1A\\Directed towards A \quad 1A' % (sf(EA), sf(EB), sf(EB - EA)), '1M+1A+1A'),
     P(2, 3, r'把一個細小的正電荷由 N 稍為移向 B，然後由靜止釋放。它最初會向哪個方向移動？解釋你的答案。', r'A small positive charge is moved from N slightly towards B and released from rest. In which direction will it start to move? Explain your answer.',
       r'該點較接近 B，$+8.0$ nC 的電場較 $+2.0$ nC 的大，合電場指向 A \quad 1\\正電荷沿電場方向受力，所以移向 A（返回 N） \quad 1',
       r'The point is nearer B, so the field of $+8.0$ nC exceeds that of $+2.0$ nC; the resultant field points towards A \quad 1\\The positive charge is pushed along the field, i.e. towards A (back towards N) \quad 1', '1+1')],
    fig=fline([('c', 0, 1, r'$+2.0$ nC', 'A'), ('c', 6.0, 1, r'$+8.0$ nC', 'B')], [(0, 6.0, '0.60 m', 0)])))
assert abs(xN - 0.20) < 1e-12

# E5
m, q, E = 2.5e-11, 8.0e-15, 2.0e4
Fe, W = q * E, m * g
a = (W - Fe) / m
E_need = W / q
Q.append(sq(2,
    r'一粒質量為 $2.5\times10^{-11}$ kg 的花粉帶 $+8.0\times10^{-15}$ C 的電荷，在一個電場強度為 $2.0\times10^{4}$ N C$^{-1}$、方向垂直向上的均勻電場中，如圖所示。（$g=9.81$ m s$^{-2}$；不計空氣阻力）',
    r'A pollen grain of mass $2.5\times10^{-11}$ kg carries a charge of $+8.0\times10^{-15}$ C. It is in a uniform electric field of field strength $2.0\times10^{4}$ N C$^{-1}$ directed vertically upwards, as shown. ($g=9.81$ m s$^{-2}$; neglect air resistance)',
    [P(2, 2, r'求花粉所受的電力。', r'Find the electric force on the pollen grain.',
       r'$F=qE=(8.0\times10^{-15})(2.0\times10^{4})$ \quad 1M\\$=%s$ N，向上 \quad 1A' % sci(Fe, 2),
       r'$F=qE=(8.0\times10^{-15})(2.0\times10^{4})$ \quad 1M\\$=%s$ N, upwards \quad 1A' % sci(Fe, 2), '1M+1A'),
     P(1, 2, r'求花粉的重量。', r'Find the weight of the pollen grain.',
       r'$W=mg=%s$ N \quad 1A' % sci(W), r'$W=mg=%s$ N \quad 1A' % sci(W), '1A'),
     P(2, 3, r'求花粉的加速度的量值和方向。', r'Find the magnitude and direction of the acceleration of the pollen grain.',
       r'$a=\dfrac{W-F}{m}=\dfrac{%s-%s}{2.5\times10^{-11}}$ \quad 1M\\$=%s$ m s$^{-2}$，向下 \quad 1A' % (sci(W), sci(Fe, 2), sf(a, 2)),
       r'$a=\dfrac{W-F}{m}=\dfrac{%s-%s}{2.5\times10^{-11}}$ \quad 1M\\$=%s$ m s$^{-2}$, downwards \quad 1A' % (sci(W), sci(Fe, 2), sf(a, 2)), '1M+1A'),
     P(2, 3, r'電場強度要調至多少，花粉才能保持靜止？', r'To what value must the field strength be adjusted for the pollen grain to remain at rest?',
       r'$qE=mg$ \quad 1M\\$E=\dfrac{%s}{8.0\times10^{-15}}=%s$ N C$^{-1}$（向上） \quad 1A' % (sci(W), sci(E_need)),
       r'$qE=mg$ \quad 1M\\$E=\dfrac{%s}{8.0\times10^{-15}}=%s$ N C$^{-1}$ (upwards) \quad 1A' % (sci(W), sci(E_need)), '1M+1A')],
    **figs(fdrop, True, r'$2.0\times10^{4}$ N C$^{-1}$', '')))

# E6
E, sdist = 1.2e4, 0.050
F = E0 * E
a = F / ME
v = math.sqrt(2 * a * sdist)
W = ME * g
Q.append(sq(2,
    r'一粒電子在一個電場強度為 $1.2\times10^{4}$ N C$^{-1}$ 的均勻電場中由靜止釋放，沿電場線移動了 5.0 cm。（%s；電子質量 $=9.11\times10^{-31}$ kg；$g=9.81$ m s$^{-2}$）' % EZ,
    r'An electron is released from rest in a uniform electric field of field strength $1.2\times10^{4}$ N C$^{-1}$ and moves 5.0 cm along a field line. (%s; mass of electron $=9.11\times10^{-31}$ kg; $g=9.81$ m s$^{-2}$)' % EE,
    [P(2, 2, r'求電子所受電力的量值，並說明電子相對於電場的移動方向。', r'Find the magnitude of the electric force on the electron and state its direction of motion relative to the field.',
       r'$F=eE=%s$ N \quad 1A\\電子沿與電場相反的方向移動 \quad 1A' % sci(F),
       r'$F=eE=%s$ N \quad 1A\\The electron moves in the direction opposite to the field \quad 1A' % sci(F), '1A+1A'),
     P(2, 2, r'求電子的加速度。', r'Find the acceleration of the electron.',
       r'$a=\dfrac{F}{m}=\dfrac{%s}{9.11\times10^{-31}}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % (sci(F), sci(a)),
       r'$a=\dfrac{F}{m}=\dfrac{%s}{9.11\times10^{-31}}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % (sci(F), sci(a)), '1M+1A'),
     P(2, 3, r'求電子移動 5.0 cm 後的速率。', r'Find the speed of the electron after moving 5.0 cm.',
       r'$v^2=u^2+2as=0+2(%s)(0.050)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sci(a), sci(v)),
       r'$v^2=u^2+2as=0+2(%s)(0.050)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sci(a), sci(v)), '1M+1A'),
     P(1, 2, r'計算電子的重量，並藉此解釋為何上述計算可以不計重力。', r'Calculate the weight of the electron and hence explain why gravity can be neglected in the above calculations.',
       r'$W=mg=%s$ N，遠小於電力 $%s$ N，所以可以不計 \quad 1' % (sci(W), sci(F)),
       r'$W=mg=%s$ N, far smaller than the electric force $%s$ N, so it can be neglected \quad 1' % (sci(W), sci(F)), '1')]))

# E7 線圖（改：避免與 D1-b4 的 E–r 線圖題重複；改為 E 對 1/r^2 的線圖）
A_ = 16.0e3 / 400            # 斜率 = Q/(4πε0)，單位 N m^2 C^-1
Qg = A_ / K
E50 = A_ / 0.50 ** 2
E25 = 2 * A_ / 0.25 ** 2
Q.append(sq(2,
    r'一名學生量度一個孤立正點電荷在不同距離 $r$ 處的電場強度 $E$，然後繪畫 $E$ 對 $\dfrac{1}{r^2}$ 的線圖，如下所示。' + EPS_ZH,
    r'A student measures the electric field strength $E$ at different distances $r$ from an isolated positive point charge, and plots $E$ against $\dfrac{1}{r^2}$, as shown.' + EPS_EN,
    [P(2, 3, r'說明線圖如何顯示 $E$ 與 $r^2$ 成反比。', r'Explain how the graph shows that $E$ is inversely proportional to $r^2$.',
       r'線圖是一條直線 \quad 1\\而且穿過原點，所以 $E\propto\dfrac{1}{r^2}$ \quad 1',
       r'The graph is a straight line \quad 1\\passing through the origin, so $E\propto\dfrac{1}{r^2}$ \quad 1', '1+1'),
     P(2, 3, r'求線圖的斜率，並由此求該點電荷的電荷量。', r'Find the slope of the graph and hence the charge of the point charge.',
       r'斜率 $=\dfrac{1.6\times10^{4}}{400}=%s$ N m$^2$ C$^{-1}$ $=\dfrac{Q}{4\pi\varepsilon_0}$ \quad 1M\\$Q=4\pi(8.85\times10^{-12})(%s)=%s$ C \quad 1A' % (sf(A_, 2), sf(A_, 2), sci(Qg)),
       r'Slope $=\dfrac{1.6\times10^{4}}{400}=%s$ N m$^2$ C$^{-1}$ $=\dfrac{Q}{4\pi\varepsilon_0}$ \quad 1M\\$Q=4\pi(8.85\times10^{-12})(%s)=%s$ C \quad 1A' % (sf(A_, 2), sf(A_, 2), sci(Qg)), '1M+1A'),
     P(2, 2, r'求 $r=0.50$ m 處的電場強度。', r'Find the field strength at $r=0.50$ m.',
       r'$E=%s\times\dfrac{1}{0.50^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % (sf(A_, 2), sf(E50)),
       r'$E=%s\times\dfrac{1}{0.50^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % (sf(A_, 2), sf(E50)), '1M+1A'),
     P(1, 2, r'若把點電荷換成電荷量為原來 2 倍的正點電荷，$r=0.25$ m 處的電場強度是多少？', r'If the point charge is replaced by a positive point charge of twice the charge, what is the field strength at $r=0.25$ m?',
       r'$E=2\times%s\times\dfrac{1}{0.25^2}=%s$ N C$^{-1}$ \quad 1A' % (sf(A_, 2), vm(E25)), r'$E=2\times%s\times\dfrac{1}{0.25^2}=%s$ N C$^{-1}$ \quad 1A' % (sf(A_, 2), vm(E25)), '1A')],
    fig=fgraph(5, 5, ['0', '100', '200', '300', '400', '500'], [str(4 * j) for j in range(6)], [(0, 0), (5, 5)], [(4, 4)],
               r'$\dfrac{1}{r^2}$ / m$^{-2}$', r'$E$ / $10^{3}$ N C$^{-1}$', sc=0.8)))

# E8
m, th, E = 0.50e-3, 12, 2.5e4
F = m * g * math.tan(math.radians(th))
qv = F / E
Q.append(sq(2,
    r'一個質量為 0.50 g 的帶電細小球體用絕緣線吊起，放在一個水平向右的均勻電場中，電場強度為 $2.5\times10^{4}$ N C$^{-1}$。球體靜止時，絕緣線向右偏離垂直線 $12^\circ$，如圖所示。（$g=9.81$ m s$^{-2}$）',
    r'A small charged ball of mass 0.50 g hangs from an insulating thread in a uniform electric field of field strength $2.5\times10^{4}$ N C$^{-1}$ directed horizontally to the right. At rest, the thread makes an angle of $12^\circ$ to the right of the vertical, as shown. ($g=9.81$ m s$^{-2}$)',
    [P(1, 2, r'球體帶正電還是負電？解釋你的答案。', r'Is the ball positively or negatively charged? Explain your answer.',
       r'正電；球體向右偏，所受電力與電場同向 \quad 1', r'Positive; the ball is deflected to the right, so the electric force is along the field \quad 1', '1'),
     P(2, 3, r'求球體所受的電力。', r'Find the electric force on the ball.',
       r'$F=mg\tan12^\circ=(0.50\times10^{-3})(9.81)\tan12^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sci(F),
       r'$F=mg\tan12^\circ=(0.50\times10^{-3})(9.81)\tan12^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sci(F), '1M+1A'),
     P(2, 2, r'求球體的電荷量。', r'Find the charge on the ball.',
       r'$q=\dfrac{F}{E}=\dfrac{%s}{2.5\times10^{4}}$ \quad 1M\\$=%s$ C \quad 1A' % (sci(F), sci(qv)),
       r'$q=\dfrac{F}{E}=\dfrac{%s}{2.5\times10^{4}}$ \quad 1M\\$=%s$ C \quad 1A' % (sci(F), sci(qv)), '1M+1A'),
     P(1, 2, r'若電場方向反轉而大小不變，球體最後會怎樣？', r'If the field is reversed in direction with the same magnitude, what will the final position of the ball be?',
       r'球體靜止時絕緣線向左偏離垂直線 $12^\circ$ \quad 1', r'At rest, the thread makes $12^\circ$ to the left of the vertical \quad 1', '1')],
    **figs(fhang, 12, r'$2.5\times10^{4}$ N C$^{-1}$')))

# E9
EA, EB = Ef(4.0e-9, 0.30), Ef(3.0e-9, 0.40)
R = math.hypot(EA, EB)
ang = math.degrees(math.atan(EA / EB))
Fp = E0 * R
Q.append(sq(3,
    r'點電荷 $+4.0$ nC 固定在 A，點電荷 $-3.0$ nC 固定在 B。A 在 P 點正上方 0.30 m，B 在 P 點右方 0.40 m，如圖所示。' + EPS_ZH,
    r'A point charge of $+4.0$ nC is fixed at A and a point charge of $-3.0$ nC is fixed at B. A is 0.30 m directly above point P and B is 0.40 m to the right of P, as shown.' + EPS_EN,
    [P(3, 4, r'分別求 A 和 B 的電荷在 P 點產生的電場強度，並說明各自的方向。', r'Find the field strength at P due to the charge at A and that due to the charge at B, and state the direction of each.',
       r'$E_A=\dfrac{4.0\times10^{-9}}{4\pi\varepsilon_0(0.30)^2}=%s$ N C$^{-1}$，垂直向下 \quad 1A\\$E_B=\dfrac{3.0\times10^{-9}}{4\pi\varepsilon_0(0.40)^2}=%s$ N C$^{-1}$，向右（指向 B） \quad 1A\\兩個方向都正確 \quad 1' % (sf(EA), sf(EB)),
       r'$E_A=\dfrac{4.0\times10^{-9}}{4\pi\varepsilon_0(0.30)^2}=%s$ N C$^{-1}$, vertically downwards \quad 1A\\$E_B=\dfrac{3.0\times10^{-9}}{4\pi\varepsilon_0(0.40)^2}=%s$ N C$^{-1}$, to the right (towards B) \quad 1A\\Both directions correct \quad 1' % (sf(EA), sf(EB)), '1A+1A+1'),
     P(2, 3, r'求 P 點的合電場強度的量值。', r'Find the magnitude of the resultant field strength at P.',
       r'$E=\sqrt{E_A^2+E_B^2}=\sqrt{%s^2+%s^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % (sf(EA), sf(EB), sf(R)),
       r'$E=\sqrt{E_A^2+E_B^2}=\sqrt{%s^2+%s^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % (sf(EA), sf(EB), sf(R)), '1M+1A'),
     P(1, 2, r'求合電場與 PB 之間的夾角。', r'Find the angle between the resultant field and PB.',
       r'$\tan\theta=\dfrac{%s}{%s}$，$\theta=%s^\circ$（在 PB 下方） \quad 1A' % (sf(EA), sf(EB), sf(ang)),
       r'$\tan\theta=\dfrac{%s}{%s}$, $\theta=%s^\circ$ (below PB) \quad 1A' % (sf(EA), sf(EB), sf(ang)), '1A'),
     P(1, 2, r'一粒質子放在 P 點。求它所受電力的量值。（質子電荷 $=+1.60\times10^{-19}$ C）', r'A proton is placed at P. Find the magnitude of the electric force on it. (charge of proton $=+1.60\times10^{-19}$ C)',
       r'$F=eE=%s$ N \quad 1A' % sci(Fp), r'$F=eE=%s$ N \quad 1A' % sci(Fp), '1A')],
    fig=frt(r'$+4.0$ nC', r'$-3.0$ nC', '0.30 m', '0.40 m', 1, -1)))

# E10（改：避免與 D1-b4 同數據；改用負的測試電荷）
q, F = 5.0e-9, 6.0e-5
E = F / q
F2 = 2.0e-9 * E
Qsrc = E * 0.25 ** 2 / K
Q.append(sq(1,
    r'一個 $-5.0$ nC 的測試電荷放在 P 點時，所受的電力為 $6.0\times10^{-5}$ N，方向向東。' + EPS_ZH,
    r'A test charge of $-5.0$ nC placed at point P experiences an electric force of $6.0\times10^{-5}$ N towards the east.' + EPS_EN,
    [P(2, 2, r'求 P 點的電場強度及其方向。', r'Find the electric field strength at P and its direction.',
       r'$E=\dfrac{F}{q}=\dfrac{6.0\times10^{-5}}{5.0\times10^{-9}}$ \quad 1M\\$=%s$ N C$^{-1}$，向西（與負電荷所受的力相反） \quad 1A' % vm(E, 2),
       r'$E=\dfrac{F}{q}=\dfrac{6.0\times10^{-5}}{5.0\times10^{-9}}$ \quad 1M\\$=%s$ N C$^{-1}$, west (opposite to the force on the negative charge) \quad 1A' % vm(E, 2), '1M+1A'),
     P(2, 2, r'把測試電荷換成 $+2.0$ nC 的電荷。求它在 P 點所受的電力。', r'The test charge is replaced by a charge of $+2.0$ nC. Find the electric force on it at P.',
       r'$F=qE=(2.0\times10^{-9})(%s)=%s$ N \quad 1A\\向西 \quad 1A' % (vm(E, 2), sci(F2, 2)),
       r'$F=qE=(2.0\times10^{-9})(%s)=%s$ N \quad 1A\\West \quad 1A' % (vm(E, 2), sci(F2, 2)), '1A+1A'),
     P(1, 2, r'解釋為何改用不同的測試電荷時，P 點的電場強度不變。', r'Explain why the field strength at P is unchanged when a different test charge is used.',
       r'電場強度只取決於產生電場的電荷及 P 點的位置；測試電荷改變時，$F$ 與 $q$ 成正比改變，$\dfrac{F}{q}$ 不變 \quad 1',
       r'The field strength depends only on the source charges and the position of P; $F$ changes in proportion to $q$, so $\dfrac{F}{q}$ is unchanged \quad 1', '1'),
     P(2, 3, r'已知電場由 P 點以西 0.25 m 的一個點電荷產生。求該點電荷的電荷量及正負。', r'The field is produced by a point charge 0.25 m west of P. Find the magnitude and sign of this charge.',
       r'$|Q|=4\pi\varepsilon_0Er^2=4\pi(8.85\times10^{-12})(%s)(0.25)^2=%s$ C \quad 1A\\P 點的電場向西，即指向該電荷，所以它帶負電 \quad 1A' % (vm(E, 2), sci(Qsrc, 2)),
       r'$|Q|=4\pi\varepsilon_0Er^2=4\pi(8.85\times10^{-12})(%s)(0.25)^2=%s$ C \quad 1A\\The field at P points west, i.e. towards the charge, so it is negative \quad 1A' % (vm(E, 2), sci(Qsrc, 2)), '1A+1A')]))

# E11
E = 100
F = E0 * E
W = ME * g
qd = 1.5e-15 * g / E
Q.append(sq(1,
    r'在晴朗天氣下，地面附近的大氣中有一個約 100 N C$^{-1}$ 的電場，方向垂直向下。（%s；電子質量 $=9.11\times10^{-31}$ kg；$g=9.81$ m s$^{-2}$）' % EZ,
    r'In fine weather, there is an electric field of about 100 N C$^{-1}$ in the atmosphere near the ground, directed vertically downwards. (%s; mass of electron $=9.11\times10^{-31}$ kg; $g=9.81$ m s$^{-2}$)' % EE,
    [P(2, 2, r'求一粒自由電子所受的電力的量值和方向。', r'Find the magnitude and direction of the electric force on a free electron.',
       r'$F=eE=(1.60\times10^{-19})(100)=%s$ N \quad 1A\\垂直向上 \quad 1A' % sci(F, 2),
       r'$F=eE=(1.60\times10^{-19})(100)=%s$ N \quad 1A\\Vertically upwards \quad 1A' % sci(F, 2), '1A+1A'),
     P(2, 2, r'求電子的重量，並與 (a) 的答案比較。', r'Find the weight of the electron and compare it with the answer to (a).',
       r'$W=mg=%s$ N \quad 1A\\電力約為重量的 $%s$ 倍，遠大於重量 \quad 1' % (sci(W), sci(F / W, 2)),
       r'$W=mg=%s$ N \quad 1A\\The electric force is about $%s$ times the weight, far greater \quad 1' % (sci(W), sci(F / W, 2)), '1A+1'),
     P(2, 3, r'一粒質量為 $1.5\times10^{-15}$ kg 的塵粒在這電場中浮着不動。求它的電荷量，並說明它帶正電還是負電。', r'A dust particle of mass $1.5\times10^{-15}$ kg floats at rest in this field. Find its charge and state whether it is positive or negative.',
       r'$q=\dfrac{mg}{E}=\dfrac{(1.5\times10^{-15})(9.81)}{100}=%s$ C \quad 1A\\電力須向上，與電場相反，所以帶負電 \quad 1A' % sci(qd),
       r'$q=\dfrac{mg}{E}=\dfrac{(1.5\times10^{-15})(9.81)}{100}=%s$ C \quad 1A\\The force must be upwards, opposite to the field, so it is negative \quad 1A' % sci(qd), '1A+1A')]))

# E12
R0 = 0.15
Qd = 2.0e-6
E50 = Ef(Qd, 0.50)
Es = Ef(Qd, R0)
Qmax = 3.0e6 * R0 ** 2 / K
Q.append(sq(3,
    r'范德格拉夫起電機的金屬圓頂可視為一個半徑 0.15 m 的球體。圓頂外的電場與一個位於球心 O、電荷量相同的點電荷的電場相同。空氣中的電場強度達到 $3.0\times10^{6}$ N C$^{-1}$ 時，空氣會被擊穿而產生火花。圖中 P 點與 O 相距 0.50 m。' + EPS_ZH,
    r'The metal dome of a Van de Graaff generator can be treated as a sphere of radius 0.15 m. Outside the dome, the field is the same as that of a point charge of the same charge at the centre O. Air breaks down and sparks occur when the field strength in air reaches $3.0\times10^{6}$ N C$^{-1}$. Point P in the figure is 0.50 m from O.' + EPS_EN,
    [P(2, 2, r'圓頂帶 $+2.0$ $\mu$C 的電荷。求 P 點的電場強度。', r'The dome carries a charge of $+2.0$ $\mu$C. Find the field strength at P.',
       r'$E=\dfrac{2.0\times10^{-6}}{4\pi(8.85\times10^{-12})(0.50)^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sci(E50),
       r'$E=\dfrac{2.0\times10^{-6}}{4\pi(8.85\times10^{-12})(0.50)^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sci(E50), '1M+1A'),
     P(1, 2, r'求圓頂表面的電場強度。', r'Find the field strength at the surface of the dome.',
       r'$E=\dfrac{2.0\times10^{-6}}{4\pi\varepsilon_0(0.15)^2}=%s$ N C$^{-1}$ \quad 1A' % sci(Es),
       r'$E=\dfrac{2.0\times10^{-6}}{4\pi\varepsilon_0(0.15)^2}=%s$ N C$^{-1}$ \quad 1A' % sci(Es), '1A'),
     P(2, 3, r'求圓頂最多可以帶多少電荷而不產生火花。', r'Find the maximum charge the dome can hold without sparking.',
       r'$3.0\times10^{6}=\dfrac{Q}{4\pi\varepsilon_0(0.15)^2}$ \quad 1M\\$Q=%s$ C \quad 1A' % sci(Qmax),
       r'$3.0\times10^{6}=\dfrac{Q}{4\pi\varepsilon_0(0.15)^2}$ \quad 1M\\$Q=%s$ C \quad 1A' % sci(Qmax), '1M+1A'),
     P(2, 3, r'解釋為何圓頂越大，可以帶的電荷越多。', r'Explain why a larger dome can hold more charge.',
       r'表面的電場強度 $E=\dfrac{Q}{4\pi\varepsilon_0R^2}$，對同一 $Q$，$R$ 越大，表面的 $E$ 越小 \quad 1\\所以要更大的 $Q$ 表面電場才達到 $3.0\times10^{6}$ N C$^{-1}$（最大電荷 $\propto R^2$） \quad 1',
       r'The surface field is $E=\dfrac{Q}{4\pi\varepsilon_0R^2}$; for the same $Q$, a larger $R$ gives a smaller surface field \quad 1\\So a larger $Q$ is needed before the surface field reaches $3.0\times10^{6}$ N C$^{-1}$ (maximum charge $\propto R^2$) \quad 1', '1+1')],
    **figs(fsphere, 1, '0.15 m', 'P', 3.6, '0.50 m')))

# E13（改：避免與 D1-b2 同數據；改為受激態的較大軌道）
r = 2.1e-10
E = Ef(E0, r)
F = E0 * E
v = math.sqrt(F * r / ME)
Q.append(sq(3,
    r'在氫原子的一個簡單模型中，處於受激態的電子以質子為中心作勻速圓周運動，軌道半徑為 $2.1\times10^{-10}$ m。（質子電荷 $=+1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg；$\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$）',
    r'In a simple model of the hydrogen atom, an electron in an excited state moves in uniform circular motion about the proton with orbit radius $2.1\times10^{-10}$ m. (charge of proton $=+1.60\times10^{-19}$ C; mass of electron $=9.11\times10^{-31}$ kg; $\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$)',
    [P(2, 3, r'求質子在電子位置所產生的電場強度。', r'Find the field strength due to the proton at the position of the electron.',
       r'$E=\dfrac{1.60\times10^{-19}}{4\pi(8.85\times10^{-12})(2.1\times10^{-10})^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sci(E),
       r'$E=\dfrac{1.60\times10^{-19}}{4\pi(8.85\times10^{-12})(2.1\times10^{-10})^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sci(E), '1M+1A'),
     P(1, 2, r'求電子所受電力的量值，並說明其方向。', r'Find the magnitude of the electric force on the electron and state its direction.',
       r'$F=eE=%s$ N，指向質子 \quad 1A' % sci(F), r'$F=eE=%s$ N, towards the proton \quad 1A' % sci(F), '1A'),
     P(3, 4, r'電力提供電子作圓周運動所需的向心力。求電子的速率。', r'The electric force provides the centripetal force for the electron. Find the speed of the electron.',
       r'$F=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{\dfrac{Fr}{m}}=\sqrt{\dfrac{(%s)(2.1\times10^{-10})}{9.11\times10^{-31}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sci(F), sci(v)),
       r'$F=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{\dfrac{Fr}{m}}=\sqrt{\dfrac{(%s)(2.1\times10^{-10})}{9.11\times10^{-31}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sci(F), sci(v)), '1M+1M+1A')]))

# E14
EP = 7.2e4
ER, ES = EP / 4, EP / 16
Fs = E0 * ES
Q.append(sq(1,
    r'點電荷固定在 O。P、R 和 S 三點與 O 在同一直線上，與 O 分別相距 0.050 m、0.10 m 和 0.20 m，如圖所示。P 點的電場強度為 $7.2\times10^{4}$ N C$^{-1}$，方向背離 O。',
    r'A point charge is fixed at O. Points P, R and S lie on a straight line through O, at 0.050 m, 0.10 m and 0.20 m from O respectively, as shown. The field strength at P is $7.2\times10^{4}$ N C$^{-1}$, directed away from O.',
    [P(2, 3, r'求 R 和 S 兩點的電場強度。', r'Find the field strengths at R and at S.',
       r'$E\propto\dfrac{1}{r^2}$：$E_R=\dfrac{7.2\times10^{4}}{4}=%s$ N C$^{-1}$ \quad 1A\\$E_S=\dfrac{7.2\times10^{4}}{16}=%s$ N C$^{-1}$ \quad 1A' % (vm(ER, 2), vm(ES, 2)),
       r'$E\propto\dfrac{1}{r^2}$: $E_R=\dfrac{7.2\times10^{4}}{4}=%s$ N C$^{-1}$ \quad 1A\\$E_S=\dfrac{7.2\times10^{4}}{16}=%s$ N C$^{-1}$ \quad 1A' % (vm(ER, 2), vm(ES, 2)), '1A+1A'),
     P(1, 1, r'O 處的點電荷帶正電還是負電？', r'Is the point charge at O positive or negative?',
       r'正電（電場背離 O） \quad 1A', r'Positive (the field points away from O) \quad 1A', '1A'),
     P(2, 2, r'一粒質子放在 S 點。求它所受電力的量值和方向。（質子電荷 $=+1.60\times10^{-19}$ C）', r'A proton is placed at S. Find the magnitude and direction of the electric force on it. (charge of proton $=+1.60\times10^{-19}$ C)',
       r'$F=eE=(1.60\times10^{-19})(%s)=%s$ N \quad 1A\\背離 O \quad 1A' % (vm(ES, 2), sci(Fs, 2)),
       r'$F=eE=(1.60\times10^{-19})(%s)=%s$ N \quad 1A\\Away from O \quad 1A' % (vm(ES, 2), sci(Fs, 2)), '1A+1A')],
    fig=fline([('c', 0, 1, None, 'O'), ('p', 1.2, 'P', None), ('p', 2.4, 'R', None), ('p', 4.8, 'S', None)],
              [(0, 1.2, '0.050 m', 0), (0, 2.4, '0.10 m', 1), (0, 4.8, '0.20 m', 2)])))

# E15
E = 3.0e4
m = 4.89e-15
qv = m * g / E
n = qv / E0
Q.append(sq(2,
    r'一粒質量為 $4.89\times10^{-15}$ kg 的塑膠微粒在一個電場強度為 $3.0\times10^{4}$ N C$^{-1}$、方向垂直向下的均勻電場中保持靜止，如圖所示。（$g=9.81$ m s$^{-2}$；%s；不計空氣浮力）' % EZ,
    r'A plastic microsphere of mass $4.89\times10^{-15}$ kg stays at rest in a uniform electric field of field strength $3.0\times10^{4}$ N C$^{-1}$ directed vertically downwards, as shown. ($g=9.81$ m s$^{-2}$; %s; neglect the upthrust of air)' % EE,
    [P(2, 2, r'微粒所受電力的方向是怎樣的？微粒帶正電還是負電？', r'What is the direction of the electric force on the microsphere? Is the microsphere positively or negatively charged?',
       r'電力向上（與重量平衡） \quad 1A\\電力與電場相反，所以帶負電 \quad 1A', r'The electric force is upwards (balancing the weight) \quad 1A\\The force is opposite to the field, so it is negative \quad 1A', '1A+1A'),
     P(2, 3, r'求微粒的電荷量。', r'Find the magnitude of the charge on the microsphere.',
       r'$qE=mg$，$q=\dfrac{(4.89\times10^{-15})(9.81)}{3.0\times10^{4}}$ \quad 1M\\$=%s$ C \quad 1A' % sci(qv),
       r'$qE=mg$, $q=\dfrac{(4.89\times10^{-15})(9.81)}{3.0\times10^{4}}$ \quad 1M\\$=%s$ C \quad 1A' % sci(qv), '1M+1A'),
     P(1, 2, r'微粒上有多少粒多餘的電子？', r'How many excess electrons are there on the microsphere?',
       r'$n=\dfrac{%s}{1.60\times10^{-19}}=%d$ \quad 1A' % (sci(qv), round(n)), r'$n=\dfrac{%s}{1.60\times10^{-19}}=%d$ \quad 1A' % (sci(qv), round(n)), '1A'),
     P(2, 3, r'若電場強度突然加倍（方向不變），求微粒最初的加速度。', r'If the field strength is suddenly doubled (same direction), find the initial acceleration of the microsphere.',
       r'電力 $=2mg$（向上），合力 $=2mg-mg=mg$ \quad 1M\\$a=g=9.81$ m s$^{-2}$，向上 \quad 1A',
       r'Electric force $=2mg$ (upwards), net force $=2mg-mg=mg$ \quad 1M\\$a=g=9.81$ m s$^{-2}$, upwards \quad 1A', '1M+1A')],
    **figs(fdrop, False, r'$3.0\times10^{4}$ N C$^{-1}$', '')))
assert abs(n - 10) < 0.02

# E16
Qc = 5.0e-9
AP = math.hypot(0.40, 0.30)
E1 = Ef(Qc, AP)
Er = 2 * E1 * 0.30 / AP
Q.append(sq(3,
    r'兩個 $+5.0$ nC 的點電荷分別固定在 A 和 B，AB $=0.80$ m。M 是 AB 的中點。P 點在 AB 的垂直平分線上，MP $=0.30$ m，如圖所示。' + EPS_ZH,
    r'Two point charges, each of $+5.0$ nC, are fixed at A and B, with AB $=0.80$ m. M is the midpoint of AB. Point P lies on the perpendicular bisector of AB with MP $=0.30$ m, as shown.' + EPS_EN,
    [P(1, 1, r'求 AP 的長度。', r'Find the length of AP.',
       r'$\text{AP}=\sqrt{0.40^2+0.30^2}=0.50$ m \quad 1A', r'$\text{AP}=\sqrt{0.40^2+0.30^2}=0.50$ m \quad 1A', '1A'),
     P(2, 2, r'求 A 的電荷單獨在 P 點產生的電場強度。', r'Find the field strength at P due to the charge at A alone.',
       r'$E=\dfrac{5.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.50)^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sf(E1),
       r'$E=\dfrac{5.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.50)^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sf(E1), '1M+1A'),
     P(3, 4, r'求 P 點的合電場強度的量值和方向。', r'Find the magnitude and direction of the resultant field strength at P.',
       r'兩個電場平行於 AB 的分量互相抵消 \quad 1M\\$E=2E_A\cos\theta=2(%s)\left(\dfrac{0.30}{0.50}\right)=%s$ N C$^{-1}$ \quad 1A\\方向沿 MP，背離 M \quad 1A' % (sf(E1), sf(Er)),
       r'The components parallel to AB cancel \quad 1M\\$E=2E_A\cos\theta=2(%s)\left(\dfrac{0.30}{0.50}\right)=%s$ N C$^{-1}$ \quad 1A\\Directed along MP, away from M \quad 1A' % (sf(E1), sf(Er)), '1M+1A+1A'),
     P(1, 1, r'M 點的電場強度是多少？', r'What is the field strength at M?',
       r'0（兩個電場大小相等、方向相反） \quad 1A', r'0 (the two fields are equal and opposite) \quad 1A', '1A')],
    fig=fiso(r'$+5.0$ nC', '0.80 m', '0.30 m')))

# E17 數據表
E = 2.4e4
qs = [1.0, 2.0, 3.0, 4.0]
Fq = ['%.1f' % (E * x * 1e-9 * 1e5) for x in qs]
Qsrc = E * 0.25 ** 2 / K
Q.append(sq(1,
    r'一名學生把不同的細小正電荷 $q$ 逐一放在 P 點，量度每個電荷所受的電力 $F$。這些電荷都非常小，不會影響產生電場的電荷。結果如下表所示。' + EPS_ZH,
    r'A student places different small positive charges $q$ at point P, one at a time, and measures the electric force $F$ on each. The charges are so small that they do not affect the charges producing the field. The results are shown in the table.' + EPS_EN,
    [P(2, 2, r'求 P 點的電場強度。', r'Find the electric field strength at P.',
       r'$E=\dfrac{F}{q}=\dfrac{2.4\times10^{-5}}{1.0\times10^{-9}}$ \quad 1M\\$=2.4\times10^{4}$ N C$^{-1}$ \quad 1A',
       r'$E=\dfrac{F}{q}=\dfrac{2.4\times10^{-5}}{1.0\times10^{-9}}$ \quad 1M\\$=2.4\times10^{4}$ N C$^{-1}$ \quad 1A', '1M+1A'),
     P(2, 3, r'若以 $F$ 對 $q$ 作圖，會得出怎樣的線圖？解釋你的答案。', r'If $F$ is plotted against $q$, what kind of graph will be obtained? Explain your answer.',
       r'一條穿過原點的直線 \quad 1\\$F=qE$，而 P 點的 $E$ 不變，所以 $F\propto q$（斜率 $=E$） \quad 1',
       r'A straight line through the origin \quad 1\\$F=qE$ and $E$ at P is constant, so $F\propto q$ (slope $=E$) \quad 1', '1+1'),
     P(2, 3, r'電場由一個與 P 點相距 0.25 m 的點電荷產生。求該點電荷的電荷量的量值。', r'The field is produced by a point charge 0.25 m from P. Find the magnitude of this point charge.',
       r'$Q=4\pi\varepsilon_0Er^2=4\pi(8.85\times10^{-12})(2.4\times10^{4})(0.25)^2$ \quad 1M\\$=%s$ C \quad 1A' % sci(Qsrc),
       r'$Q=4\pi\varepsilon_0Er^2=4\pi(8.85\times10^{-12})(2.4\times10^{4})(0.25)^2$ \quad 1M\\$=%s$ C \quad 1A' % sci(Qsrc), '1M+1A')],
    fig=table([(r'$q$ / nC', ['1.0', '2.0', '3.0', '4.0']), (r'$F$ / $10^{-5}$ N', Fq)])))

# E18
Qc, R0 = 20e-9, 0.050
Es = Ef(Qc, R0)
EY = Ef(Qc, 0.20)
Ewr = Ef(Qc, 0.15)
Q.append(sq(2,
    r'一個半徑 5.0 cm 的金屬球帶 $-20$ nC 的電荷，固定在絕緣支架上（圖中沒有畫出）。球外的電場與一個位於球心 O 的 $-20$ nC 點電荷的電場相同。Y 點在球外，與球的表面相距 15 cm，如圖所示。' + EPS_ZH,
    r'A metal sphere of radius 5.0 cm carries a charge of $-20$ nC and is fixed on an insulating stand (not shown). Outside the sphere, the field is the same as that of a point charge of $-20$ nC at the centre O. Point Y is outside the sphere, 15 cm from its surface, as shown.' + EPS_EN,
    [P(2, 3, r'求球的表面的電場強度，並說明其方向。', r'Find the field strength at the surface of the sphere and state its direction.',
       r'$E=\dfrac{20\times10^{-9}}{4\pi(8.85\times10^{-12})(0.050)^2}=%s$ N C$^{-1}$ \quad 1A\\指向球心 \quad 1A' % sci(Es),
       r'$E=\dfrac{20\times10^{-9}}{4\pi(8.85\times10^{-12})(0.050)^2}=%s$ N C$^{-1}$ \quad 1A\\Towards the centre \quad 1A' % sci(Es), '1A+1A'),
     P(2, 3, r'求 Y 點的電場強度。', r'Find the field strength at Y.',
       r'Y 與 O 相距 $5.0+15=20$ cm $=0.20$ m \quad 1M\\$E=\dfrac{20\times10^{-9}}{4\pi\varepsilon_0(0.20)^2}=%s$ N C$^{-1}$ \quad 1A' % sci(EY),
       r'Y is $5.0+15=20$ cm $=0.20$ m from O \quad 1M\\$E=\dfrac{20\times10^{-9}}{4\pi\varepsilon_0(0.20)^2}=%s$ N C$^{-1}$ \quad 1A' % sci(EY), '1M+1A'),
     P(1, 2, r'一名學生在 (b) 中用 $r=0.15$ m 計算，得出 $%s$ N C$^{-1}$。指出他的錯誤。' % sci(Ewr), r'A student used $r=0.15$ m in (b) and obtained $%s$ N C$^{-1}$. Point out his mistake.' % sci(Ewr),
       r'$r$ 應是與球心（等效點電荷位置）的距離，不是與球面的距離 \quad 1', r'$r$ should be the distance from the centre (the position of the equivalent point charge), not from the surface \quad 1', '1')],
    **figs(fsphere, -1, '5.0 cm', 'Y', 4.0, '15 cm', x0=1.0)))

# E19
E, u = 2.0e5, 3.0e6
a = E0 * E / MP
dist = u ** 2 / (2 * a)
Q.append(sq(3,
    r'一粒質子以 $3.0\times10^{6}$ m s$^{-1}$ 的速率進入一個均勻電場，電場強度為 $2.0\times10^{5}$ N C$^{-1}$，方向與質子的運動方向相反。（質子電荷 $=+1.60\times10^{-19}$ C；質子質量 $=1.67\times10^{-27}$ kg；不計重力）',
    r'A proton enters a uniform electric field with a speed of $3.0\times10^{6}$ m s$^{-1}$. The field strength is $2.0\times10^{5}$ N C$^{-1}$, directed opposite to the motion of the proton. (charge of proton $=+1.60\times10^{-19}$ C; mass of proton $=1.67\times10^{-27}$ kg; neglect gravity)',
    [P(2, 3, r'求質子的減速度。', r'Find the deceleration of the proton.',
       r'$a=\dfrac{eE}{m}=\dfrac{(1.60\times10^{-19})(2.0\times10^{5})}{1.67\times10^{-27}}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sci(a),
       r'$a=\dfrac{eE}{m}=\dfrac{(1.60\times10^{-19})(2.0\times10^{5})}{1.67\times10^{-27}}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sci(a), '1M+1A'),
     P(2, 3, r'求質子在瞬時靜止前在電場中移動的距離。', r'Find the distance the proton travels in the field before it comes momentarily to rest.',
       r'$0=u^2-2as$，$s=\dfrac{(3.0\times10^{6})^2}{2(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (sci(a), sf(dist)),
       r'$0=u^2-2as$, $s=\dfrac{(3.0\times10^{6})^2}{2(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (sci(a), sf(dist)), '1M+1A'),
     P(1, 2, r'描述質子瞬時靜止後的運動。', r'Describe the motion of the proton after it is momentarily at rest.',
       r'質子沿電場方向（向後）加速，循原路離開電場 \quad 1', r'The proton accelerates along the field (backwards) and leaves the field the way it came \quad 1', '1'),
     P(2, 3, r'若改為一粒電子以相同速度進入同一電場，電子會否瞬時靜止？解釋你的答案。', r'If an electron enters the same field with the same velocity instead, will it come momentarily to rest? Explain your answer.',
       r'不會 \quad 1\\電子帶負電，所受的力與電場相反，即與它的運動方向相同，所以電子會一直加速 \quad 1',
       r'No \quad 1\\The electron is negative, so the force on it is opposite to the field, i.e. along its motion; it keeps speeding up \quad 1', '1+1')]))

# E20
E = 6.0e3
mi = 3.82e-26
F = E0 * E
ae, ai = F / ME, F / mi
Q.append(sq(2,
    r'一粒電子和一粒鈉離子（電荷 $+1.60\times10^{-19}$ C，質量 $3.82\times10^{-26}$ kg）先後在一個均勻電場的同一點由靜止釋放。電場強度為 $6.0\times10^{3}$ N C$^{-1}$，方向向東。（%s；電子質量 $=9.11\times10^{-31}$ kg；不計重力）' % EZ,
    r'An electron and a sodium ion (charge $+1.60\times10^{-19}$ C, mass $3.82\times10^{-26}$ kg) are released from rest, one after the other, at the same point in a uniform electric field. The field strength is $6.0\times10^{3}$ N C$^{-1}$, directed east. (%s; mass of electron $=9.11\times10^{-31}$ kg; neglect gravity)' % EE,
    [P(2, 2, r'求每粒粒子所受電力的量值，並說明各自的方向。', r'Find the magnitude of the electric force on each particle and state the direction of each.',
       r'兩者都是 $F=eE=%s$ N \quad 1A\\電子向西，鈉離子向東 \quad 1A' % sci(F, 2),
       r'For both, $F=eE=%s$ N \quad 1A\\Electron: west; sodium ion: east \quad 1A' % sci(F, 2), '1A+1A'),
     P(2, 3, r'求兩粒粒子的加速度的量值。', r'Find the magnitudes of the accelerations of the two particles.',
       r'電子：$a=\dfrac{%s}{9.11\times10^{-31}}=%s$ m s$^{-2}$ \quad 1A\\鈉離子：$a=\dfrac{%s}{3.82\times10^{-26}}=%s$ m s$^{-2}$ \quad 1A' % (sci(F, 2), sci(ae), sci(F, 2), sci(ai)),
       r'Electron: $a=\dfrac{%s}{9.11\times10^{-31}}=%s$ m s$^{-2}$ \quad 1A\\Sodium ion: $a=\dfrac{%s}{3.82\times10^{-26}}=%s$ m s$^{-2}$ \quad 1A' % (sci(F, 2), sci(ae), sci(F, 2), sci(ai)), '1A+1A'),
     P(1, 2, r'兩者所受的力大小相同，解釋為何它們的加速度相差很大。', r'The forces on the two particles are equal in magnitude. Explain why their accelerations differ greatly.',
       r'$a=\dfrac{F}{m}$，鈉離子的質量約為電子的 $%s$ 倍，所以加速度小得多 \quad 1' % sci(mi / ME, 2),
       r'$a=\dfrac{F}{m}$; the sodium ion is about $%s$ times as massive as the electron, so its acceleration is much smaller \quad 1' % sci(mi / ME, 2), '1')]))

# =====================================================================
# 庫侖定律 SQ（10）
# =====================================================================
T = 'coul'

# q1 數據表（改：避免與 D1-b2 的 Fr^2 數據表題重複；改用比例法，並求距離）
q1, q2 = 6.0e-9, 2.0e-9
rs = [0.030, 0.060, 0.090, 0.12]
Fs = [Ff(q1, q2, r) for r in rs]
Fd = [sf(F * 1e5, 3) for F in Fs]
F0 = float(Fd[0]) * 1e-5
qY = F0 * rs[0] ** 2 / (K * q1)
Ft = 4.8e-4
rt = rs[0] * math.sqrt(F0 / Ft)
Q.append(sq(2,
    r'小珠 X 帶 $+6.0$ nC，小珠 Y 的電荷未知，兩者互相吸引，可視為點電荷。一名學生改變兩者的距離 $r$，並量度它們之間的靜電力 $F$。結果如下表所示。' + EPS_ZH,
    r'Bead X carries $+6.0$ nC and the charge on bead Y is unknown. The beads attract each other and can be treated as point charges. A student varies their separation $r$ and measures the electrostatic force $F$ between them. The results are shown in the table.' + EPS_EN,
    [P(2, 4, r'利用表中數據，說明 $r$ 變為 2 倍及 3 倍時 $F$ 怎樣改變，並藉此說明 $F\propto\dfrac{1}{r^2}$。', r'Use the data to state how $F$ changes when $r$ becomes 2 times and 3 times, and hence show that $F\propto\dfrac{1}{r^2}$.',
       r'$r$ 由 0.030 m 變為 0.060 m（2 倍），$F$ 由 $%s\times10^{-5}$ N 變為 $%s\times10^{-5}$ N，即 $\dfrac{1}{4}$；$r$ 變為 0.090 m（3 倍），$F$ 變為 $%s\times10^{-5}$ N，即 $\dfrac{1}{9}$ \quad 1A\\$r$ 變為 $n$ 倍時 $F$ 變為 $\dfrac{1}{n^2}$，所以 $F\propto\dfrac{1}{r^2}$ \quad 1' % (Fd[0], Fd[1], Fd[2]),
       r'When $r$ changes from 0.030 m to 0.060 m (2 times), $F$ changes from $%s\times10^{-5}$ N to $%s\times10^{-5}$ N, i.e. $\dfrac{1}{4}$; when $r$ becomes 0.090 m (3 times), $F$ becomes $%s\times10^{-5}$ N, i.e. $\dfrac{1}{9}$ \quad 1A\\When $r$ becomes $n$ times, $F$ becomes $\dfrac{1}{n^2}$, so $F\propto\dfrac{1}{r^2}$ \quad 1' % (Fd[0], Fd[1], Fd[2]), '1A+1'),
     P(2, 3, r'求小珠 Y 的電荷量的量值。', r'Find the magnitude of the charge on bead Y.',
       r'$|Q_Y|=\dfrac{4\pi\varepsilon_0Fr^2}{Q_X}=\dfrac{4\pi(8.85\times10^{-12})(%s)(0.030)^2}{6.0\times10^{-9}}$ \quad 1M\\$=%s$ C \quad 1A' % (sci(F0), sci(qY)),
       r'$|Q_Y|=\dfrac{4\pi\varepsilon_0Fr^2}{Q_X}=\dfrac{4\pi(8.85\times10^{-12})(%s)(0.030)^2}{6.0\times10^{-9}}$ \quad 1M\\$=%s$ C \quad 1A' % (sci(F0), sci(qY)), '1M+1A'),
     P(1, 2, r'小珠 Y 帶正電還是負電？解釋你的答案。', r'Is bead Y positively or negatively charged? Explain your answer.',
       r'負電，因為兩者互相吸引，Y 與 X（正電）異號 \quad 1',
       r'Negative, because the beads attract, so Y has the opposite sign to X (positive) \quad 1', '1'),
     P(2, 3, r'兩者相距多遠時，它們之間的靜電力為 $4.8\times10^{-4}$ N？', r'At what separation is the electrostatic force between them $4.8\times10^{-4}$ N?',
       r'$Fr^2$ 不變：$(4.8\times10^{-4})r^2=(%s)(0.030)^2$ \quad 1M\\$r=%s$ m \quad 1A' % (sci(F0), sf(rt, 2)),
       r'$Fr^2$ is constant: $(4.8\times10^{-4})r^2=(%s)(0.030)^2$ \quad 1M\\$r=%s$ m \quad 1A' % (sci(F0), sf(rt, 2)), '1M+1A')],
    fig=table([(r'$r$ / m', ['0.030', '0.060', '0.090', '0.12']), (r'$F$ / $10^{-5}$ N', Fd)])))

# q2
r = 1.0e-10
Fe = Ff(E0, E0, r)
Fg = G * ME * MP / r ** 2
Q.append(sq(2,
    r'一粒電子與一粒質子相距 $1.0\times10^{-10}$ m。（$e=1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg；質子質量 $=1.67\times10^{-27}$ kg；$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$）' + EPS_ZH,
    r'An electron and a proton are $1.0\times10^{-10}$ m apart. ($e=1.60\times10^{-19}$ C; mass of electron $=9.11\times10^{-31}$ kg; mass of proton $=1.67\times10^{-27}$ kg; $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$)' + EPS_EN,
    [P(2, 3, r'求兩者之間的靜電力。', r'Find the electrostatic force between them.',
       r'$F_e=\dfrac{(1.60\times10^{-19})^2}{4\pi(8.85\times10^{-12})(1.0\times10^{-10})^2}$ \quad 1M\\$=%s$ N（吸力） \quad 1A' % sci(Fe),
       r'$F_e=\dfrac{(1.60\times10^{-19})^2}{4\pi(8.85\times10^{-12})(1.0\times10^{-10})^2}$ \quad 1M\\$=%s$ N (attractive) \quad 1A' % sci(Fe), '1M+1A'),
     P(2, 3, r'求兩者之間的萬有引力。', r'Find the gravitational force between them.',
       r'$F_g=\dfrac{Gm_em_p}{r^2}=\dfrac{(6.67\times10^{-11})(9.11\times10^{-31})(1.67\times10^{-27})}{(1.0\times10^{-10})^2}$ \quad 1M\\$=%s$ N \quad 1A' % sci(Fg),
       r'$F_g=\dfrac{Gm_em_p}{r^2}=\dfrac{(6.67\times10^{-11})(9.11\times10^{-31})(1.67\times10^{-27})}{(1.0\times10^{-10})^2}$ \quad 1M\\$=%s$ N \quad 1A' % sci(Fg), '1M+1A'),
     P(1, 2, r'求 $\dfrac{F_e}{F_g}$。若兩者的距離改變，這個比值會否改變？', r'Find $\dfrac{F_e}{F_g}$. Would this ratio change if the separation changed?',
       r'$\dfrac{F_e}{F_g}=%s$；不會，因為兩種力都與 $r^2$ 成反比 \quad 1' % sci(Fe / Fg),
       r'$\dfrac{F_e}{F_g}=%s$; no, because both forces are inversely proportional to $r^2$ \quad 1' % sci(Fe / Fg), '1'),
     P(2, 3, r'靜電力遠比萬有引力強，解釋為何行星的運動卻主要由萬有引力決定。', r'The electrostatic force is far stronger than the gravitational force. Explain why the motion of planets is nevertheless governed mainly by gravity.',
       r'行星及恆星的正、負電荷差不多相等，整體接近不帶電，靜電力很小 \quad 1\\萬有引力只會互相吸引，而且天體的質量極大，所以萬有引力佔主導 \quad 1',
       r'Planets and stars have almost equal amounts of positive and negative charge and are nearly neutral overall, so the electrostatic forces are small \quad 1\\Gravity is always attractive and the masses are enormous, so gravity dominates \quad 1', '1+1')]))

# q3
F0 = Ff(9.0e-9, 3.0e-9, 0.15)
F1 = Ff(3.0e-9, 3.0e-9, 0.15)
Q.append(sq(2,
    r'兩個相同的細小金屬球 X 和 Y 各置於絕緣支架上，分別帶 $+9.0$ nC 和 $-3.0$ nC 的電荷，兩球中心相距 0.15 m，如圖所示。兩球可視為點電荷。' + EPS_ZH,
    r'Two identical small metal spheres X and Y, each on an insulating stand, carry charges of $+9.0$ nC and $-3.0$ nC respectively. Their centres are 0.15 m apart, as shown. The spheres can be treated as point charges.' + EPS_EN,
    [P(2, 3, r'求兩球之間的靜電力的量值，並說明它是吸力還是斥力。', r'Find the magnitude of the electrostatic force between the spheres and state whether it is attractive or repulsive.',
       r'$F=\dfrac{(9.0\times10^{-9})(3.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.15)^2}=%s$ N \quad 1A\\吸力 \quad 1A' % sci(F0),
       r'$F=\dfrac{(9.0\times10^{-9})(3.0\times10^{-9})}{4\pi(8.85\times10^{-12})(0.15)^2}=%s$ N \quad 1A\\Attractive \quad 1A' % sci(F0), '1A+1A'),
     P(1, 2, r'把兩球移至互相接觸，然後放回原位。每個球現在帶多少電荷？', r'The spheres are brought into contact and then returned to their original positions. What is the charge on each sphere now?',
       r'$\dfrac{9.0+(-3.0)}{2}=+3.0$ nC \quad 1A', r'$\dfrac{9.0+(-3.0)}{2}=+3.0$ nC \quad 1A', '1A'),
     P(2, 3, r'求兩球現在之間的靜電力，並說明它是吸力還是斥力。', r'Find the electrostatic force between the spheres now and state whether it is attractive or repulsive.',
       r'$F=\dfrac{(3.0\times10^{-9})^2}{4\pi\varepsilon_0(0.15)^2}=%s$ N \quad 1A\\斥力 \quad 1A' % sci(F1),
       r'$F=\dfrac{(3.0\times10^{-9})^2}{4\pi\varepsilon_0(0.15)^2}=%s$ N \quad 1A\\Repulsive \quad 1A' % sci(F1), '1A+1A'),
     P(2, 3, r'以電子的移動解釋兩球接觸時發生的事。', r'Explain, in terms of the movement of electrons, what happens when the spheres are in contact.',
       r'電子由 Y 流向 X \quad 1\\直至兩球的電荷相同；總電荷守恆（$+6.0$ nC） \quad 1',
       r'Electrons flow from Y to X \quad 1\\until both spheres have the same charge; the total charge ($+6.0$ nC) is conserved \quad 1', '1+1')],
    fig=fline([('c', 0, 1, r'$+9.0$ nC', 'X'), ('c', 3.6, -1, r'$-3.0$ nC', 'Y')], [(0, 3.6, '0.15 m', 0)])))

# q4
m, th, r = 0.80e-3, 15, 0.060
F = m * g * math.tan(math.radians(th))
qv = math.sqrt(F * r ** 2 / K)
Q.append(sq(3,
    r'帶電小球 A 固定在絕緣支架上。質量為 0.80 g 的帶電小球 B 用絕緣線吊起，被 A 排斥。B 靜止時與 A 在同一水平高度，絕緣線與垂直線成 $15^\circ$，兩球中心相距 6.0 cm，如圖所示。兩球帶等量的電荷，可視為點電荷。（$g=9.81$ m s$^{-2}$）' + EPS_ZH,
    r'A charged small ball A is fixed on an insulating stand. A charged small ball B of mass 0.80 g hangs from an insulating thread and is repelled by A. At rest, B is at the same level as A, the thread makes $15^\circ$ with the vertical, and the centres are 6.0 cm apart, as shown. The balls carry equal charges and can be treated as point charges. ($g=9.81$ m s$^{-2}$)' + EPS_EN,
    [P(1, 2, r'寫出作用於 B 的三個力。', r'Name the three forces acting on B.',
       r'重量（向下）、絕緣線的張力、A 施於 B 的水平靜電力 \quad 1', r'Weight (downwards), tension in the thread, horizontal electrostatic force from A \quad 1', '1'),
     P(2, 3, r'求 B 所受的靜電力。', r'Find the electrostatic force on B.',
       r'$F=mg\tan15^\circ=(0.80\times10^{-3})(9.81)\tan15^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sci(F),
       r'$F=mg\tan15^\circ=(0.80\times10^{-3})(9.81)\tan15^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sci(F), '1M+1A'),
     P(2, 3, r'求每個球的電荷量。', r'Find the charge on each ball.',
       r'$F=\dfrac{q^2}{4\pi\varepsilon_0r^2}$，$q=\sqrt{4\pi(8.85\times10^{-12})(0.060)^2(%s)}$ \quad 1M\\$=%s$ C \quad 1A' % (sci(F), sci(qv)),
       r'$F=\dfrac{q^2}{4\pi\varepsilon_0r^2}$, $q=\sqrt{4\pi(8.85\times10^{-12})(0.060)^2(%s)}$ \quad 1M\\$=%s$ C \quad 1A' % (sci(F), sci(qv)), '1M+1A'),
     P(1, 2, r'若把 A 稍為移近 B（保持在同一水平高度），絕緣線與垂直線的夾角會怎樣改變？', r'If A is moved slightly towards B (at the same level), how will the angle between the thread and the vertical change?',
       r'增大（距離減小，斥力增大） \quad 1', r'It increases (smaller distance, larger repulsion) \quad 1', '1')],
    **figs(fside, 15, '6.0 cm')))

# q5
Q.append(sq(1,
    r'兩個帶電細小球體相距 0.15 m 時，彼此之間的靜電力為 $2.7\times10^{-3}$ N。兩球可視為點電荷。',
    r'Two small charged spheres 0.15 m apart exert an electrostatic force of $2.7\times10^{-3}$ N on each other. They can be treated as point charges.',
    [P(2, 2, r'兩球的電荷不變。求兩者相距 0.45 m 時的靜電力。', r'With the charges unchanged, find the force when they are 0.45 m apart.',
       r'距離變為 3 倍，力變為 $\dfrac{1}{9}$ \quad 1M\\$F=%s$ N \quad 1A' % sci(2.7e-3 / 9, 2),
       r'The distance is tripled, so the force becomes $\dfrac{1}{9}$ \quad 1M\\$F=%s$ N \quad 1A' % sci(2.7e-3 / 9, 2), '1M+1A'),
     P(2, 2, r'兩球的電荷不變。兩者相距多遠時，靜電力為 $1.08\times10^{-2}$ N？', r'With the charges unchanged, at what separation is the force $1.08\times10^{-2}$ N?',
       r'力變為 4 倍，距離變為 $\dfrac{1}{2}$ \quad 1M\\$r=%s$ m \quad 1A' % sf(0.15 / 2, 2),
       r'The force is 4 times, so the distance is halved \quad 1M\\$r=%s$ m \quad 1A' % sf(0.15 / 2, 2), '1M+1A'),
     P(1, 2, r'兩球仍相距 0.15 m。若其中一球的電荷加倍，另一球的電荷減半，靜電力是多少？', r'The spheres are again 0.15 m apart. If the charge on one sphere is doubled and that on the other is halved, what is the force?',
       r'$Q_1Q_2$ 不變，所以 $F=2.7\times10^{-3}$ N \quad 1A', r'$Q_1Q_2$ is unchanged, so $F=2.7\times10^{-3}$ N \quad 1A', '1A')]))
assert abs(1.08e-2 / 2.7e-3 - 4) < 1e-9

# q6
Qn, qa, r, ma = 47 * E0, 2 * E0, 3.0e-14, 6.64e-27
F = Ff(Qn, qa, r)
a = F / ma
Q.append(sq(3,
    r'一粒 $\alpha$ 粒子（電荷 $+2e$，質量 $6.64\times10^{-27}$ kg）射向一個銀原子核（電荷 $+47e$）。在某一刻，兩者相距 $3.0\times10^{-14}$ m。（$e=1.60\times10^{-19}$ C；$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$）' + EPS_ZH,
    r'An $\alpha$ particle (charge $+2e$, mass $6.64\times10^{-27}$ kg) is fired towards a silver nucleus (charge $+47e$). At a certain instant they are $3.0\times10^{-14}$ m apart. ($e=1.60\times10^{-19}$ C; $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$)' + EPS_EN,
    [P(2, 3, r'求 $\alpha$ 粒子在這一刻所受的靜電力。', r'Find the electrostatic force on the $\alpha$ particle at this instant.',
       r'$F=\dfrac{(47\times1.60\times10^{-19})(2\times1.60\times10^{-19})}{4\pi(8.85\times10^{-12})(3.0\times10^{-14})^2}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F),
       r'$F=\dfrac{(47\times1.60\times10^{-19})(2\times1.60\times10^{-19})}{4\pi(8.85\times10^{-12})(3.0\times10^{-14})^2}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F), '1M+1A'),
     P(2, 2, r'求 $\alpha$ 粒子在這一刻的加速度的量值。', r'Find the magnitude of the acceleration of the $\alpha$ particle at this instant.',
       r'$a=\dfrac{F}{m}=\dfrac{%s}{6.64\times10^{-27}}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % (sf(F), sci(a)),
       r'$a=\dfrac{F}{m}=\dfrac{%s}{6.64\times10^{-27}}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % (sf(F), sci(a)), '1M+1A'),
     P(1, 2, r'兩者相距多遠時，$\alpha$ 粒子所受的靜電力是 (a) 答案的 $\dfrac{1}{4}$？', r'At what separation is the electrostatic force on the $\alpha$ particle $\dfrac{1}{4}$ of the answer to (a)?',
       r'$r=2\times3.0\times10^{-14}=6.0\times10^{-14}$ m \quad 1A', r'$r=2\times3.0\times10^{-14}=6.0\times10^{-14}$ m \quad 1A', '1A'),
     P(1, 2, r'解釋為何計算 $\alpha$ 粒子的運動時，可以不計兩者之間的萬有引力。', r'Explain why the gravitational force between them can be neglected when calculating the motion of the $\alpha$ particle.',
       r'兩者的質量極小，萬有引力比靜電力小得多（小很多個數量級） \quad 1', r'Their masses are tiny, so the gravitational force is many orders of magnitude smaller than the electrostatic force \quad 1', '1')]))

# q7
ME_, MM_, d = 5.97e24, 7.35e22, 3.84e8
Fg = G * ME_ * MM_ / d ** 2
Qe = math.sqrt(G * ME_ * MM_ / K)
Q.append(sq(3,
    r'設想地球和月球都帶相同的正電荷 $Q$，令兩者之間的靜電斥力剛好抵消萬有引力。（地球質量 $=5.97\times10^{24}$ kg；月球質量 $=7.35\times10^{22}$ kg；地球與月球中心相距 $3.84\times10^{8}$ m；$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$；%s）' % EZ + EPS_ZH,
    r'Imagine that the Earth and the Moon both carry the same positive charge $Q$, so that the electrostatic repulsion between them exactly cancels the gravitational attraction. (mass of Earth $=5.97\times10^{24}$ kg; mass of Moon $=7.35\times10^{22}$ kg; distance between centres of Earth and Moon $=3.84\times10^{8}$ m; $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$; %s)' % EE + EPS_EN,
    [P(2, 3, r'求地球與月球之間的萬有引力。', r'Find the gravitational force between the Earth and the Moon.',
       r'$F_g=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(7.35\times10^{22})}{(3.84\times10^{8})^2}$ \quad 1M\\$=%s$ N \quad 1A' % sci(Fg),
       r'$F_g=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(7.35\times10^{22})}{(3.84\times10^{8})^2}$ \quad 1M\\$=%s$ N \quad 1A' % sci(Fg), '1M+1A'),
     P(2, 3, r'求 $Q$。', r'Find $Q$.',
       r'$\dfrac{Q^2}{4\pi\varepsilon_0d^2}=%s$ \quad 1M\\$Q=%s$ C \quad 1A' % (sci(Fg), sci(Qe)),
       r'$\dfrac{Q^2}{4\pi\varepsilon_0d^2}=%s$ \quad 1M\\$Q=%s$ C \quad 1A' % (sci(Fg), sci(Qe)), '1M+1A'),
     P(1, 2, r'解釋為何不論地球與月球相距多遠，所需的 $Q$ 都相同。', r'Explain why the required $Q$ is the same whatever the Earth–Moon distance.',
       r'靜電力和萬有引力都與距離的平方成反比，$d^2$ 在等式兩邊消去 \quad 1', r'Both forces are inversely proportional to the square of the distance, so $d^2$ cancels on both sides \quad 1', '1'),
     P(1, 2, r'若 $Q$ 由失去電子而產生，地球要失去多少粒電子？', r'If $Q$ is produced by the loss of electrons, how many electrons must the Earth lose?',
       r'$n=\dfrac{%s}{1.60\times10^{-19}}=%s$ \quad 1A' % (sci(Qe), sci(Qe / E0)), r'$n=\dfrac{%s}{1.60\times10^{-19}}=%s$ \quad 1A' % (sci(Qe), sci(Qe / E0)), '1A')]))

# q8
F1 = Ff(4.0e-9, 4.0e-9, 0.10)
F2 = Ff(4.0e-9, 2.0e-9, 0.10)
Q.append(sq(1,
    r'三個相同的細小金屬球 X、Y 和 Z 各置於絕緣支架上。X 帶 $+8.0$ nC，Y 和 Z 都不帶電。先把 X 與 Y 接觸後分開，然後把 X 和 Y 放在中心相距 0.10 m 的位置，如圖所示。各球可視為點電荷。' + EPS_ZH,
    r'Three identical small metal spheres X, Y and Z are each on an insulating stand. X carries $+8.0$ nC while Y and Z are uncharged. X is first touched with Y and separated, and then X and Y are placed with their centres 0.10 m apart, as shown. The spheres can be treated as point charges.' + EPS_EN,
    [P(1, 1, r'X 和 Y 現在各帶多少電荷？', r'What is the charge on each of X and Y now?',
       r'各帶 $+4.0$ nC \quad 1A', r'$+4.0$ nC each \quad 1A', '1A'),
     P(2, 3, r'求 X 和 Y 之間的靜電力，並說明它是吸力還是斥力。', r'Find the electrostatic force between X and Y and state whether it is attractive or repulsive.',
       r'$F=\dfrac{(4.0\times10^{-9})^2}{4\pi(8.85\times10^{-12})(0.10)^2}=%s$ N \quad 1A\\斥力 \quad 1A' % sci(F1),
       r'$F=\dfrac{(4.0\times10^{-9})^2}{4\pi(8.85\times10^{-12})(0.10)^2}=%s$ N \quad 1A\\Repulsive \quad 1A' % sci(F1), '1A+1A'),
     P(2, 3, r'然後把 Y 與 Z 接觸後分開，再把 Y 放回原位。求 X 和 Y 之間新的靜電力。', r'Y is then touched with Z, separated, and returned to its position. Find the new electrostatic force between X and Y.',
       r'Y 現在帶 $+2.0$ nC \quad 1M\\$F=\dfrac{(4.0\times10^{-9})(2.0\times10^{-9})}{4\pi\varepsilon_0(0.10)^2}=%s$ N \quad 1A' % sci(F2),
       r'Y now carries $+2.0$ nC \quad 1M\\$F=\dfrac{(4.0\times10^{-9})(2.0\times10^{-9})}{4\pi\varepsilon_0(0.10)^2}=%s$ N \quad 1A' % sci(F2), '1M+1A')],
    fig=fline([('c', 0, 1, r'$+4.0$ nC', 'X'), ('c', 3.6, 1, r'$+4.0$ nC', 'Y')], [(0, 3.6, '0.10 m', 0)])))

# q9
qlo, qhi, m = 40e-9, 25e-9, 0.50e-3
W = m * g
r = math.sqrt(K * qlo * qhi / W)
Q.append(sq(3,
    r'一枝垂直、光滑的絕緣管內有兩粒帶電小珠。帶 $+40$ nC 的小珠固定在管底；帶 $+25$ nC、質量為 0.50 g 的小珠浮在它的正上方，保持靜止，如圖所示。兩粒小珠可視為點電荷。（$g=9.81$ m s$^{-2}$）' + EPS_ZH,
    r'Two charged beads are inside a vertical, smooth insulating tube. A bead carrying $+40$ nC is fixed at the bottom of the tube; a bead carrying $+25$ nC with mass 0.50 g floats at rest directly above it, as shown. The beads can be treated as point charges. ($g=9.81$ m s$^{-2}$)' + EPS_EN,
    [P(1, 2, r'寫出作用於上方小珠的兩個力，以及它們的關係。', r'Name the two forces acting on the upper bead and state their relationship.',
       r'向下的重量與向上的靜電斥力，兩者大小相等 \quad 1', r'Its weight (downwards) and the electrostatic repulsion (upwards), equal in magnitude \quad 1', '1'),
     P(3, 4, r'求兩粒小珠中心之間的距離 $r$。', r'Find the distance $r$ between the centres of the two beads.',
       r'$\dfrac{Q_1Q_2}{4\pi\varepsilon_0r^2}=mg$ \quad 1M\\$r=\sqrt{\dfrac{(40\times10^{-9})(25\times10^{-9})}{4\pi(8.85\times10^{-12})(0.50\times10^{-3})(9.81)}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(r),
       r'$\dfrac{Q_1Q_2}{4\pi\varepsilon_0r^2}=mg$ \quad 1M\\$r=\sqrt{\dfrac{(40\times10^{-9})(25\times10^{-9})}{4\pi(8.85\times10^{-12})(0.50\times10^{-3})(9.81)}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(r), '1M+1M+1A'),
     P(2, 3, r'若上方小珠的電荷加倍（質量不變），它重新靜止時與下方小珠相距多遠？', r'If the charge on the upper bead is doubled (mass unchanged), how far from the lower bead will it be when it comes to rest again?',
       r'$r^2\propto Q_1Q_2$，$r$ 變為 $\sqrt{2}$ 倍 \quad 1M\\$r=\sqrt{2}\times%s=%s$ m \quad 1A' % (sf(r), sf(math.sqrt(2) * r)),
       r'$r^2\propto Q_1Q_2$, so $r$ becomes $\sqrt{2}$ times \quad 1M\\$r=\sqrt{2}\times%s=%s$ m \quad 1A' % (sf(r), sf(math.sqrt(2) * r)), '1M+1A')],
    **figs(ftube, r'$+40$ nC', r'$+25$ nC', r'$r$')))

# q10（改：避免與 D1-b2 同數據）
Fc = Ff(2.0e-6, 8.0e-6, 0.40)
Fw = K * 16 / 40
Q.append(sq(2,
    r'點電荷 $+2.0$ $\mu$C 和 $+8.0$ $\mu$C 相距 40 cm。一名學生這樣計算兩者之間的靜電力：\\$F=\dfrac{(2.0)(8.0)}{4\pi(8.85\times10^{-12})(40)}=%s$ N' % sci(Fw) + EPS_ZH,
    r'Point charges of $+2.0$ $\mu$C and $+8.0$ $\mu$C are 40 cm apart. A student calculates the electrostatic force between them as follows:\\$F=\dfrac{(2.0)(8.0)}{4\pi(8.85\times10^{-12})(40)}=%s$ N' % sci(Fw) + EPS_EN,
    [P(2, 3, r'指出學生計算中的兩個錯誤。', r'Point out two mistakes in the student’s calculation.',
       r'電荷未由 $\mu$C 換算成 C；距離未由 cm 換算成 m \quad 1\\距離未平方 \quad 1\\（任答兩項，每項 1 分）',
       r'The charges were not converted from $\mu$C to C; the distance was not converted from cm to m \quad 1\\The distance was not squared \quad 1\\(Any two, 1 mark each)', '1+1'),
     P(2, 3, r'求正確的靜電力。', r'Find the correct electrostatic force.',
       r'$F=\dfrac{(2.0\times10^{-6})(8.0\times10^{-6})}{4\pi(8.85\times10^{-12})(0.40)^2}$ \quad 1M\\$=%s$ N \quad 1A' % sf(Fc),
       r'$F=\dfrac{(2.0\times10^{-6})(8.0\times10^{-6})}{4\pi(8.85\times10^{-12})(0.40)^2}$ \quad 1M\\$=%s$ N \quad 1A' % sf(Fc), '1M+1A'),
     P(1, 2, r'不用計算，說明為何學生的答案明顯不合理。', r'Without calculation, explain why the student’s answer is obviously unreasonable.',
       r'約 $10^{9}$ N 的力相當於幾千萬噸物體的重量，兩粒細小電荷之間不可能有這麼大的力 \quad 1',
       r'A force of about $10^{9}$ N equals the weight of tens of millions of tonnes; two small charges cannot exert such a huge force \quad 1', '1')]))

# =====================================================================
# 電場強度 S（13）
# =====================================================================
T = 'efield'

Q.append(s(1, 2, 2,
    r'一個 $+6.0$ $\mu$C 的細小電荷在某點所受的電力為 0.30 N。求該點的電場強度。（1 $\mu$C $=10^{-6}$ C）',
    r'A small charge of $+6.0$ $\mu$C experiences an electric force of 0.30 N at a point. Find the electric field strength at the point. (1 $\mu$C $=10^{-6}$ C)',
    r'$E=\dfrac{F}{q}=\dfrac{0.30}{6.0\times10^{-6}}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sci(0.30 / 6.0e-6, 2),
    r'$E=\dfrac{F}{q}=\dfrac{0.30}{6.0\times10^{-6}}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sci(0.30 / 6.0e-6, 2)))

F = E0 * 8.0e3
Q.append(s(1, 2, 2,
    r'某區域的電場強度為 $8.0\times10^{3}$ N C$^{-1}$，方向向下。求一粒電子在該區域所受電力的量值和方向。（%s）' % EZ,
    r'The electric field strength in a region is $8.0\times10^{3}$ N C$^{-1}$, directed downwards. Find the magnitude and direction of the electric force on an electron in the region. (%s)' % EE,
    r'$F=eE=(1.60\times10^{-19})(8.0\times10^{3})=%s$ N \quad 1A\\向上（與電場相反） \quad 1A' % sci(F),
    r'$F=eE=(1.60\times10^{-19})(8.0\times10^{3})=%s$ N \quad 1A\\Upwards (opposite to the field) \quad 1A' % sci(F)))

E = Ef(3.6e-9, 0.12)
Q.append(s(1, 2, 2,
    r'求與一個 $+3.6$ nC 的孤立點電荷相距 0.12 m 的一點的電場強度。' + EPS_ZH,
    r'Find the electric field strength at a point 0.12 m from an isolated point charge of $+3.6$ nC.' + EPS_EN,
    r'$E=\dfrac{3.6\times10^{-9}}{4\pi(8.85\times10^{-12})(0.12)^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % vm(E),
    r'$E=\dfrac{3.6\times10^{-9}}{4\pi(8.85\times10^{-12})(0.12)^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % vm(E)))

E2 = 2.0e3 * (0.50 / 0.20) ** 2
Q.append(s(1, 2, 2,
    r'與一個孤立點電荷相距 0.50 m 的一點的電場強度為 $2.0\times10^{3}$ N C$^{-1}$。求與該點電荷相距 0.20 m 的一點的電場強度。',
    r'The field strength at a point 0.50 m from an isolated point charge is $2.0\times10^{3}$ N C$^{-1}$. Find the field strength at a point 0.20 m from the charge.',
    r'$E\propto\dfrac{1}{r^2}$：$E=2.0\times10^{3}\times\left(\dfrac{0.50}{0.20}\right)^2$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sci(E2),
    r'$E\propto\dfrac{1}{r^2}$: $E=2.0\times10^{3}\times\left(\dfrac{0.50}{0.20}\right)^2$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sci(E2)))

Qc = 4.0e4 * 0.030 ** 2 / K
Q.append(s(2, 3, 3,
    r'與孤立點電荷 $Y$ 相距 3.0 cm 的一點的電場強度為 $4.0\times10^{4}$ N C$^{-1}$，方向指向 $Y$。求 $Y$ 的電荷（包括正負）。' + EPS_ZH,
    r'The field strength at a point 3.0 cm from an isolated point charge $Y$ is $4.0\times10^{4}$ N C$^{-1}$, directed towards $Y$. Find the charge of $Y$, including its sign.' + EPS_EN,
    r'$Q=4\pi\varepsilon_0r^2E=4\pi(8.85\times10^{-12})(0.030)^2(4.0\times10^{4})$ \quad 1M\\$=%s$ C \quad 1A\\電場指向 $Y$，所以 $Y$ 帶負電：$Q=-%s$ C \quad 1A' % (sci(Qc, 2), sci(Qc, 2)),
    r'$Q=4\pi\varepsilon_0r^2E=4\pi(8.85\times10^{-12})(0.030)^2(4.0\times10^{4})$ \quad 1M\\$=%s$ C \quad 1A\\The field points towards $Y$, so $Y$ is negative: $Q=-%s$ C \quad 1A' % (sci(Qc, 2), sci(Qc, 2))))

r = math.sqrt(K * 1.5e-9 / 600)
Q.append(s(2, 2, 3,
    r'在一個 $+1.5$ nC 的孤立點電荷周圍，電場強度為 600 N C$^{-1}$ 的點與電荷相距多遠？' + EPS_ZH,
    r'Around an isolated point charge of $+1.5$ nC, how far from the charge is the field strength 600 N C$^{-1}$?' + EPS_EN,
    r'$r=\sqrt{\dfrac{1.5\times10^{-9}}{4\pi(8.85\times10^{-12})(600)}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(r),
    r'$r=\sqrt{\dfrac{1.5\times10^{-9}}{4\pi(8.85\times10^{-12})(600)}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(r)))

x = 1.2 / 4
Q.append(s(2, 3, 3,
    r'點電荷 $+2.0$ nC 和 $+18$ nC 相距 1.2 m。在兩者的連線上，電場強度為零的點與 $+2.0$ nC 相距多遠？',
    r'Point charges of $+2.0$ nC and $+18$ nC are 1.2 m apart. On the line joining them, how far from the $+2.0$ nC charge is the point where the field strength is zero?',
    r'$\dfrac{2.0}{x^2}=\dfrac{18}{(1.2-x)^2}$ \quad 1M\\$1.2-x=3x$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x, 2),
    r'$\dfrac{2.0}{x^2}=\dfrac{18}{(1.2-x)^2}$ \quad 1M\\$1.2-x=3x$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x, 2)))
assert abs(2.0 / x ** 2 - 18 / (1.2 - x) ** 2) < 1e-9

E1, E2 = Ef(4.0e-9, 0.10), Ef(2.0e-9, 0.10)
Q.append(s(2, 3, 3,
    r'點電荷 $+4.0$ nC 和 $-2.0$ nC 相距 0.20 m。求兩者連線中點的電場強度的量值和方向。' + EPS_ZH,
    r'Point charges of $+4.0$ nC and $-2.0$ nC are 0.20 m apart. Find the magnitude and direction of the field strength at the midpoint of the line joining them.' + EPS_EN,
    r'$E_1=\dfrac{4.0\times10^{-9}}{4\pi\varepsilon_0(0.10)^2}=%s$ N C$^{-1}$，$E_2=%s$ N C$^{-1}$ \quad 1M\\兩者都指向 $-2.0$ nC，$E=%s$ N C$^{-1}$ \quad 1A\\方向指向 $-2.0$ nC \quad 1A' % (sf(E1), sf(E2), sf(E1 + E2)),
    r'$E_1=\dfrac{4.0\times10^{-9}}{4\pi\varepsilon_0(0.10)^2}=%s$ N C$^{-1}$, $E_2=%s$ N C$^{-1}$ \quad 1M\\Both point towards $-2.0$ nC: $E=%s$ N C$^{-1}$ \quad 1A\\Directed towards the $-2.0$ nC charge \quad 1A' % (sf(E1), sf(E2), sf(E1 + E2))))

a = E0 * 3.0e3 / MP
Q.append(s(2, 2, 3,
    r'一粒質子在電場強度為 $3.0\times10^{3}$ N C$^{-1}$ 的均勻電場中。求它的加速度的量值。（質子電荷 $=+1.60\times10^{-19}$ C；質子質量 $=1.67\times10^{-27}$ kg；不計重力）',
    r'A proton is in a uniform electric field of field strength $3.0\times10^{3}$ N C$^{-1}$. Find the magnitude of its acceleration. (charge of proton $=+1.60\times10^{-19}$ C; mass of proton $=1.67\times10^{-27}$ kg; neglect gravity)',
    r'$F=eE=(1.60\times10^{-19})(3.0\times10^{3})=4.8\times10^{-16}$ N \quad 1M\\$a=\dfrac{F}{m}=%s$ m s$^{-2}$ \quad 1A' % sci(a),
    r'$F=eE=(1.60\times10^{-19})(3.0\times10^{3})=4.8\times10^{-16}$ N \quad 1M\\$a=\dfrac{F}{m}=%s$ m s$^{-2}$ \quad 1A' % sci(a)))

qv = 2.4e-14 / 5.0e4
nn = qv / E0
Q.append(s(2, 2, 3,
    r'一顆帶負電的油滴在電場強度為 $5.0\times10^{4}$ N C$^{-1}$ 的電場中，所受的電力為 $2.4\times10^{-14}$ N。油滴上有多少粒多餘的電子？（%s）' % EZ,
    r'A negatively charged oil drop in an electric field of field strength $5.0\times10^{4}$ N C$^{-1}$ experiences an electric force of $2.4\times10^{-14}$ N. How many excess electrons are on the drop? (%s)' % EE,
    r'$q=\dfrac{F}{E}=\dfrac{2.4\times10^{-14}}{5.0\times10^{4}}=%s$ C \quad 1M\\$n=\dfrac{%s}{1.60\times10^{-19}}=%d$ \quad 1A' % (sci(qv, 2), sci(qv, 2), round(nn)),
    r'$q=\dfrac{F}{E}=\dfrac{2.4\times10^{-14}}{5.0\times10^{4}}=%s$ C \quad 1M\\$n=\dfrac{%s}{1.60\times10^{-19}}=%d$ \quad 1A' % (sci(qv, 2), sci(qv, 2), round(nn))))
assert abs(nn - 3) < 1e-9

m, q, th = 2.0e-3, 80e-9, 20
E = m * g * math.tan(math.radians(th)) / q
Q.append(s(3, 3, 4,
    r'一個質量為 2.0 g、帶 $+80$ nC 電荷的細小球體用絕緣線吊起，放在一個水平的均勻電場中。球體靜止時，絕緣線與垂直線成 $20^\circ$。求電場強度。（$g=9.81$ m s$^{-2}$）',
    r'A small ball of mass 2.0 g carrying $+80$ nC hangs from an insulating thread in a horizontal uniform electric field. At rest, the thread makes $20^\circ$ with the vertical. Find the electric field strength. ($g=9.81$ m s$^{-2}$)',
    r'$\tan20^\circ=\dfrac{qE}{mg}$ \quad 1M\\$E=\dfrac{(2.0\times10^{-3})(9.81)\tan20^\circ}{80\times10^{-9}}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sci(E),
    r'$\tan20^\circ=\dfrac{qE}{mg}$ \quad 1M\\$E=\dfrac{(2.0\times10^{-3})(9.81)\tan20^\circ}{80\times10^{-9}}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % sci(E)))

q2 = 5.0e3 * 0.20 ** 2 / K
Q.append(s(3, 3, 4,
    r'一個點電荷固定在 O，P 點在 O 以東 0.30 m，P 點的電場強度為 $5.0\times10^{3}$ N C$^{-1}$，方向向東。現在要在 P 點以東 0.20 m 的 R 點放一個點電荷，令 P 點的合電場強度變為零。求該電荷的電荷量及正負。' + EPS_ZH,
    r'A point charge is fixed at O. Point P is 0.30 m east of O, and the field strength at P is $5.0\times10^{3}$ N C$^{-1}$ towards the east. A point charge is to be placed at R, 0.20 m east of P, so that the resultant field strength at P becomes zero. Find the magnitude and sign of this charge.' + EPS_EN,
    r'R 的電荷須在 P 點產生 $5.0\times10^{3}$ N C$^{-1}$、向西的電場 \quad 1M\\向西即背離 R，所以帶正電 \quad 1A\\$Q=4\pi\varepsilon_0(0.20)^2(5.0\times10^{3})=%s$ C \quad 1A' % sci(q2, 2),
    r'The charge at R must produce $5.0\times10^{3}$ N C$^{-1}$ towards the west at P \quad 1M\\West is away from R, so the charge is positive \quad 1A\\$Q=4\pi\varepsilon_0(0.20)^2(5.0\times10^{3})=%s$ C \quad 1A' % sci(q2, 2)))

E1 = Ef(6.0e-9, 0.20)
Q.append(s(3, 3, 4,
    r'兩個 $+6.0$ nC 的點電荷分別固定在 A 和 B。PA $=$ PB $=0.20$ m，而且 PA 垂直於 PB。求 P 點的合電場強度的量值。' + EPS_ZH,
    r'Two point charges, each of $+6.0$ nC, are fixed at A and B. PA $=$ PB $=0.20$ m and PA is perpendicular to PB. Find the magnitude of the resultant field strength at P.' + EPS_EN,
    r'每個電荷：$E=\dfrac{6.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.20)^2}=%s$ N C$^{-1}$ \quad 1M\\兩個電場互相垂直：$E_{\text{合}}=\sqrt{2}\,E$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % (sf(E1), vm(math.sqrt(2) * E1)),
    r'Each charge: $E=\dfrac{6.0\times10^{-9}}{4\pi(8.85\times10^{-12})(0.20)^2}=%s$ N C$^{-1}$ \quad 1M\\The fields are perpendicular: $E_{\text{net}}=\sqrt{2}\,E$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % (sf(E1), vm(math.sqrt(2) * E1))))

# =====================================================================
# 庫侖定律 S（7）
# =====================================================================
T = 'coul'

F = Ff(5.0e-9, 5.0e-9, 0.10)
Q.append(s(1, 2, 2,
    r'兩個各帶 $+5.0$ nC 的點電荷相距 0.10 m。求它們之間的靜電力。' + EPS_ZH,
    r'Two point charges, each of $+5.0$ nC, are 0.10 m apart. Find the electrostatic force between them.' + EPS_EN,
    r'$F=\dfrac{(5.0\times10^{-9})^2}{4\pi(8.85\times10^{-12})(0.10)^2}$ \quad 1M\\$=%s$ N（斥力） \quad 1A' % sci(F),
    r'$F=\dfrac{(5.0\times10^{-9})^2}{4\pi(8.85\times10^{-12})(0.10)^2}$ \quad 1M\\$=%s$ N (repulsive) \quad 1A' % sci(F)))

F = Ff(1.2e-6, 0.80e-6, 0.30)
Q.append(s(1, 2, 3,
    r'點電荷 $+1.2$ $\mu$C 和 $-0.80$ $\mu$C 相距 30 cm。求它們之間的靜電力的量值，並說明它是吸力還是斥力。（1 $\mu$C $=10^{-6}$ C）' + EPS_ZH,
    r'Point charges of $+1.2$ $\mu$C and $-0.80$ $\mu$C are 30 cm apart. Find the magnitude of the electrostatic force between them and state whether it is attractive or repulsive. (1 $\mu$C $=10^{-6}$ C)' + EPS_EN,
    r'$F=\dfrac{(1.2\times10^{-6})(0.80\times10^{-6})}{4\pi(8.85\times10^{-12})(0.30)^2}=%s$ N \quad 1A\\吸力 \quad 1A' % sf(F),
    r'$F=\dfrac{(1.2\times10^{-6})(0.80\times10^{-6})}{4\pi(8.85\times10^{-12})(0.30)^2}=%s$ N \quad 1A\\Attractive \quad 1A' % sf(F)))

F2 = 2.4e-3 * 4 / 3
Q.append(s(1, 2, 2,
    r'兩個點電荷之間的靜電力為 $2.4\times10^{-3}$ N。若兩者的距離減半，而其中一個電荷變為原來的 $\dfrac{1}{3}$，靜電力變為多少？',
    r'The electrostatic force between two point charges is $2.4\times10^{-3}$ N. If their separation is halved and one of the charges becomes $\dfrac{1}{3}$ of its original value, what is the new force?',
    r'$F^{\prime}=2.4\times10^{-3}\times\dfrac{1}{3}\times4$ \quad 1M\\$=%s$ N \quad 1A' % sci(F2, 2),
    r'$F^{\prime}=2.4\times10^{-3}\times\dfrac{1}{3}\times4$ \quad 1M\\$=%s$ N \quad 1A' % sci(F2, 2)))

qb = -5.0e11 * E0
F = Ff(qb, qb, 0.50)
Q.append(s(1, 3, 3,
    r'兩個相同的氣球各自獲得 $5.0\times10^{11}$ 粒電子，兩者中心相距 0.50 m。把氣球視為點電荷，求它們之間的靜電力。（%s）' % EZ + EPS_ZH,
    r'Two identical balloons each gain $5.0\times10^{11}$ electrons. Their centres are 0.50 m apart. Treating the balloons as point charges, find the electrostatic force between them. (%s)' % EE + EPS_EN,
    r'每個氣球的電荷 $=(5.0\times10^{11})(-1.60\times10^{-19})=%s$ C \quad 1A\\$F=\dfrac{(%s)^2}{4\pi(8.85\times10^{-12})(0.50)^2}$ \quad 1M\\$=%s$ N（斥力） \quad 1A' % (sci(qb, 2), sci(-qb, 2), sci(F)),
    r'Charge on each balloon $=(5.0\times10^{11})(-1.60\times10^{-19})=%s$ C \quad 1A\\$F=\dfrac{(%s)^2}{4\pi(8.85\times10^{-12})(0.50)^2}$ \quad 1M\\$=%s$ N (repulsive) \quad 1A' % (sci(qb, 2), sci(-qb, 2), sci(F))))

r = math.sqrt(K * (2.0e-6) ** 2 / 0.10)
Q.append(s(2, 2, 3,
    r'兩個各帶 $+2.0$ $\mu$C 的點電荷之間的靜電力為 0.10 N。求兩者的距離。（1 $\mu$C $=10^{-6}$ C）' + EPS_ZH,
    r'The electrostatic force between two point charges, each of $+2.0$ $\mu$C, is 0.10 N. Find their separation. (1 $\mu$C $=10^{-6}$ C)' + EPS_EN,
    r'$r=\sqrt{\dfrac{(2.0\times10^{-6})^2}{4\pi(8.85\times10^{-12})(0.10)}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(r),
    r'$r=\sqrt{\dfrac{(2.0\times10^{-6})^2}{4\pi(8.85\times10^{-12})(0.10)}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(r)))

qv = math.sqrt(1.8e-2 * 0.050 ** 2 / K)
Q.append(s(2, 2, 3,
    r'兩個帶等量電荷的細小球體中心相距 5.0 cm，互相排斥的力為 $1.8\times10^{-2}$ N。求每個球體的電荷量。（球體可視為點電荷）' + EPS_ZH,
    r'Two small spheres with equal charges have centres 5.0 cm apart and repel each other with a force of $1.8\times10^{-2}$ N. Find the charge on each sphere. (The spheres can be treated as point charges.)' + EPS_EN,
    r'$q=\sqrt{4\pi\varepsilon_0r^2F}=\sqrt{4\pi(8.85\times10^{-12})(0.050)^2(1.8\times10^{-2})}$ \quad 1M\\$=%s$ C \quad 1A' % sci(qv),
    r'$q=\sqrt{4\pi\varepsilon_0r^2F}=\sqrt{4\pi(8.85\times10^{-12})(0.050)^2(1.8\times10^{-2})}$ \quad 1M\\$=%s$ C \quad 1A' % sci(qv)))

qv = math.sqrt(4.0e-6 * 0.15 ** 2 / K)
nn = qv / E0
Q.append(s(3, 3, 4,
    r'兩個細小金屬球帶等量的負電荷，中心相距 0.15 m，互相排斥的力為 $4.0\times10^{-6}$ N。每個球上有多少粒多餘的電子？（%s）' % EZ + EPS_ZH,
    r'Two small metal spheres carry equal negative charges. Their centres are 0.15 m apart and they repel each other with a force of $4.0\times10^{-6}$ N. How many excess electrons are on each sphere? (%s)' % EE + EPS_EN,
    r'$q=\sqrt{4\pi(8.85\times10^{-12})(0.15)^2(4.0\times10^{-6})}$ \quad 1M\\$=%s$ C \quad 1A\\$n=\dfrac{%s}{1.60\times10^{-19}}=%s$ \quad 1A' % (sci(qv), sci(qv), sci(nn)),
    r'$q=\sqrt{4\pi(8.85\times10^{-12})(0.15)^2(4.0\times10^{-6})}$ \quad 1M\\$=%s$ C \quad 1A\\$n=\dfrac{%s}{1.60\times10^{-19}}=%s$ \quad 1A' % (sci(qv), sci(qv), sci(nn))))


# ---------------- 自我檢查 ----------------
def _selfcheck(verbose=False):
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    assert kinds == Counter({('efield', 'MC'): 33, ('efield', 'SQ'): 20, ('efield', 'S'): 13,
                             ('coul', 'MC'): 17, ('coul', 'SQ'): 10, ('coul', 'S'): 7}), kinds
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        txt = repr(q)
        for bad in ('上題', '以上皆', 'previous question'):
            assert bad not in txt
    dist = Counter(q['diff'] for q in Q)
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert abs(dist[1] - 30) <= 3 and abs(dist[2] - 50) <= 4 and abs(dist[3] - 20) <= 3, dist
    assert max(ans.values()) - min(ans.values()) <= 3, ans
    if verbose:
        print('diff', sorted(dist.items()), 'ans', sorted(ans.items()),
              'figs', sum(1 for q in Q if 'fig' in q or 'fig_zh' in q))


_selfcheck(__name__ == '__main__')
