# D1 新題：多個電荷的合力、電場強度（批次 D1-b3）
# 重點：多電荷合力及合電場的向量計算
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {
    'multi': {'zh': '多個電荷的合力', 'en': 'Net force from several charges'},
    'efield': {'zh': '電場強度', 'en': 'Electric field strength'},
}

EPS0 = 8.85e-12
K = 1 / (4 * math.pi * EPS0)
EZ = r'（$\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$）'
EE = r'($\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$)'
EZe = r'（$\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$；電子電荷 $=-1.60\times10^{-19}$ C）'
EEe = r'($\varepsilon_0=8.85\times10^{-12}$ C$^2$ N$^{-1}$ m$^{-2}$; charge of an electron $=-1.60\times10^{-19}$ C)'
FC = r'$F=\dfrac{Q_1Q_2}{4\pi\varepsilon_0 r^2}$'
EC = r'$E=\dfrac{Q}{4\pi\varepsilon_0 r^2}$'


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    """x 取 n 位有效數字（四捨五入，保留尾 0）。"""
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
    """a\\times10^{b}（不含 $），四捨五入。"""
    e = math.floor(math.log10(abs(float('%.12g' % x))))
    m = sf(x / 10 ** e, n)
    if abs(float(m)) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def v(x, n=3):
    """一般數值：0.01–9999 用普通寫法，否則科學記數（不含 $）。"""
    if x == 0:
        return '0'
    if 0.01 <= abs(x) < 1e4:
        return sf(x, n)
    return sci(x, n)


def mu(x):
    return r'%s\times10^{-6}' % x


def nc(x):
    return r'%s\times10^{-9}' % x


def cf(a, b, r):
    return r'\dfrac{(%s)(%s)}{4\pi\varepsilon_0(%s)^2}' % (a, b, r)


def ef(a, r):
    return r'\dfrac{%s}{4\pi\varepsilon_0(%s)^2}' % (a, r)


def coul(q1, q2, r):
    return K * abs(q1 * q2) / r ** 2


def efs(q, r):
    return K * abs(q) / r ** 2


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.2mm]}]'
END = r'\end{tikzpicture}'


def chg(x, y, s, top=None, bot=None, tpos='above', bpos='below', r=0.2):
    """點電荷：白底黑圈，圈內 + 或 −。"""
    t = r'\draw[thick,fill=white] (%.3f,%.3f) circle (%.2f);' % (x, y, r)
    if s == '+':
        t += r'\draw[thick] (%.3f,%.3f) -- ++(%.3f,0) (%.3f,%.3f) -- ++(0,%.3f);' % (x - r * 0.55, y, r * 1.1, x, y - r * 0.55, r * 1.1)
    elif s == '-':
        t += r'\draw[thick] (%.3f,%.3f) -- ++(%.3f,0);' % (x - r * 0.55, y, r * 1.1)
    if top:
        t += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (tpos, x, y + (r if tpos == 'above' else 0), top)
    if bot:
        t += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (bpos, x, y - (r if bpos == 'below' else 0), bot)
    return t


def pnt(x, y, lab=None, pos='above'):
    t = r'\fill (%.3f,%.3f) circle (1.8pt);' % (x, y)
    if lab:
        t += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
    return t


def ln(x1, y1, x2, y2, opt='thin'):
    return r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, x2, y2)


def dh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]},thin] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt,fill=white] {%s};' % (x1, y, x2, y, pos, lab)
            + r'\draw[gray,thin] (%.3f,%.3f) -- ++(0,0.24) (%.3f,%.3f) -- ++(0,0.24);' % (x1, y - 0.12, x2, y - 0.12))


def dv(x, y1, y2, lab, pos='right'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]},thin] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt,fill=white] {%s};' % (x, y1, x, y2, pos, lab)
            + r'\draw[gray,thin] (%.3f,%.3f) -- ++(0.24,0) (%.3f,%.3f) -- ++(0.24,0);' % (x - 0.12, y1, x - 0.12, y2))


def dl(x1, y1, x2, y2, lab, pos):
    """斜向尺寸線（標於線旁）。"""
    return r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]},thin] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt,fill=white] {%s};' % (x1, y1, x2, y2, pos, lab)


def grid(x0, y0, nx, ny, s):
    return r'\draw[gray!55,thin,shift={(%.3f,%.3f)}] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (x0, y0, s, nx * s, ny * s)


def rangle(x, y, dx, dy, s=0.4):
    """直角記號：角頂 (x,y)，兩邊方向 (dx,0) 與 (0,dy)。"""
    return r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x + dx * s, y, x + dx * s, y + dy * s, x, y + dy * s)


def pic(*parts):
    return PIC + ''.join(parts) + END


def axis(x1, x2, y=0):
    return r'\draw[->,thin] (%.3f,%.3f) -- (%.3f,%.3f) node[right] {$x$};' % (x1, y, x2, y)


# ---------------- 題目 helper ----------------
CHECK = []
_LET = list('ABCD' * 13)[:50]
import random as _r
_r.Random(31).shuffle(_LET)
_li = [0]


def _rep(s, let, pos):
    others = [c for c in 'ABCD' if c != let]
    s = s.replace('@C', let)
    for i in range(3):
        s = s.replace('@%d' % i, others[i])
    return s


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = _LET[_li[0]]
    _li[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': _rep(why_zh, letter, pos), 'why_en': _rep(why_en, letter, pos)}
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


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def fig(f):
    return {'fig': f}


M, E = 'multi', 'efield'
Q = []

# =====================================================================
# MC：多個電荷的合力（33 題）
# =====================================================================

# M1 易：同一直線，符號
Q.append(mc(M, 1,
    r'點電荷 $+Q$ 和 $+Q$ 分別固定在 A 和 B，另一點電荷 $+q$ 放在 A、B 之間的 C 點，三者在同一直線上，如下圖所示。A 處電荷施於 $+q$ 的力的大小為 $F$。$+q$ 所受的合力是多少？',
    r'Point charges $+Q$ and $+Q$ are fixed at A and B. Another point charge $+q$ is placed at C between A and B, all on the same straight line, as shown. The magnitude of the force on $+q$ due to the charge at A is $F$. What is the resultant force on $+q$?',
    (r'$\frac{3}{4}F$，向右', r'$\frac{3}{4}F$, to the right'),
    [(r'$\frac{5}{4}F$，向右', r'$\frac{5}{4}F$, to the right'),
     (r'$\frac{1}{2}F$，向右', r'$\frac{1}{2}F$, to the right'),
     (r'$\frac{3}{4}F$，向左', r'$\frac{3}{4}F$, to the left')],
    r'A 推 $+q$ 向右，大小 $F$；B 與 $+q$ 相距 $2d$，推 $+q$ 向左，大小 $\dfrac{F}{2^2}=\dfrac{F}{4}$。合力 $=F-\dfrac{F}{4}=\dfrac{3}{4}F$，向右。@0：把兩力相加；@1：$r$ 未平方（$\dfrac{F}{2}$）；@2：方向錯誤。',
    r'A repels $+q$ to the right with force $F$; B is $2d$ from $+q$ and repels it to the left with $\dfrac{F}{2^2}=\dfrac{F}{4}$. Resultant $=F-\dfrac{F}{4}=\dfrac{3}{4}F$ to the right. @0: the two forces added; @1: $r$ not squared ($\dfrac{F}{2}$); @2: wrong direction.',
    **fig(pic(ln(0, 0, 6, 0, 'gray'), chg(0, 0, '+', 'A', '$+Q$'), chg(2, 0, '+', 'C', '$+q$'), chg(6, 0, '+', 'B', '$+Q$'),
              dh(0, 2, -0.9, '$d$'), dh(2, 6, -0.9, '$2d$')))))

# M2 易：直角，兩力相等
Q.append(mc(M, 1,
    r'點電荷 $-q$ 放在 P 點。兩個 $+Q$ 點電荷分別固定在 P 的正上方和正右方，與 P 的距離都是 $d$，如下圖所示。每個 $+Q$ 施於 $-q$ 的力的大小都是 $F$。$-q$ 所受的合力是多少？',
    r'A point charge $-q$ is placed at P. Two point charges $+Q$ are fixed directly above P and directly to the right of P, each at a distance $d$ from P, as shown. The magnitude of the force on $-q$ due to each $+Q$ is $F$. What is the resultant force on $-q$?',
    (r'$\sqrt{2}F$，指向右上方', r'$\sqrt{2}F$, towards the upper right'),
    [(r'$\sqrt{2}F$，指向左下方', r'$\sqrt{2}F$, towards the lower left'),
     (r'$2F$，指向右上方', r'$2F$, towards the upper right'),
     (r'$F$，指向右上方', r'$F$, towards the upper right')],
    r'異性相吸：$-q$ 受向上的力 $F$ 及向右的力 $F$，兩力互相垂直，合力 $=\sqrt{F^2+F^2}=\sqrt{2}F$，與水平成 $45^\circ$，指向右上方。@0：當成排斥力；@1：把兩力直接相加；@2：誤以為合力等於其中一力。',
    r'Unlike charges attract: $-q$ is pulled upwards by $F$ and to the right by $F$. The two forces are perpendicular, so the resultant $=\sqrt{F^2+F^2}=\sqrt{2}F$ at $45^\circ$, towards the upper right. @0: forces taken as repulsive; @1: forces simply added; @2: resultant taken as equal to one force.',
    **fig(pic(ln(0, 0, 0, 2.2, 'gray'), ln(0, 0, 2.2, 0, 'gray'), rangle(0, 0, 1, 1),
              chg(0, 0, '-', None, '$-q$', bpos='below'), r'\node[left,inner sep=4pt] at (-0.2,0) {P};',
              chg(0, 2.2, '+', '$+Q$'), chg(2.2, 0, '+', None, '$+Q$'),
              dv(-1.0, 0, 2.2, '$d$', 'left'), dh(0, 2.2, -0.95, '$d$')))))

# M3 易：中點，等量同號
q1, q3 = 3.0e-6, 2.0e-6
f1 = coul(q1, q3, 0.10)
Q.append(mc(M, 1,
    r'兩個 $+3.0\ \mu$C 點電荷 A 和 B 相距 0.20 m。一個 $-2.0\ \mu$C 點電荷 C 放在 AB 的中點。C 所受的合力的大小是多少？' + EZ,
    r'Two point charges A and B, each $+3.0\ \mu$C, are 0.20 m apart. A point charge C of $-2.0\ \mu$C is placed at the midpoint of AB. What is the magnitude of the resultant force on C? ' + EE,
    '0', ['%s N' % v(f1), '%s N' % v(2 * f1), '%s N' % v(coul(q1, q3, 0.20))],
    r'A 和 B 對 C 的吸力大小相等（都是 $%s$ N）而方向相反，所以合力為零。@0：只計一個電荷的力；@1：把兩力相加；@2：用 0.20 m 作距離，只計一力。' % v(f1),
    r'A and B attract C with forces of equal magnitude ($%s$ N each) in opposite directions, so the resultant is zero. @0: force due to one charge only; @1: the two forces added; @2: 0.20 m used as the distance for one force.' % v(f1)))

# M4 易：+Q 與 −Q 之間
Q.append(mc(M, 1,
    r'點電荷 $+Q$ 固定在 X，點電荷 $-Q$ 固定在 Y。一個正電荷 $+q$ 放在 XY 的中點。若 X 處電荷施於 $+q$ 的力的大小為 $F$，$+q$ 所受的合力是多少？',
    r'A point charge $+Q$ is fixed at X and a point charge $-Q$ is fixed at Y. A positive charge $+q$ is placed at the midpoint of XY. If the magnitude of the force on $+q$ due to the charge at X is $F$, what is the resultant force on $+q$?',
    (r'$2F$，指向 Y', r'$2F$, towards Y'),
    [('0', '0'), (r'$2F$，指向 X', r'$2F$, towards X'), (r'$F$，指向 Y', r'$F$, towards Y')],
    r'X 的 $+Q$ 排斥 $+q$（指向 Y）；Y 的 $-Q$ 吸引 $+q$（也指向 Y）。兩力大小都是 $F$ 且同向，合力 $=2F$，指向 Y。@0：誤以為兩力抵消；@1：方向錯誤；@2：只計一力。',
    r'$+Q$ at X repels $+q$ (towards Y); $-Q$ at Y attracts $+q$ (also towards Y). Both forces have magnitude $F$ in the same direction, so the resultant is $2F$ towards Y. @0: forces wrongly taken to cancel; @1: wrong direction; @2: only one force counted.'))

# M5 中：同一直線，數值，求端點電荷的力
qa, qb, qc = 4.0e-9, -2.0e-9, 1.0e-9
fa, fb = coul(qa, qc, 0.060), coul(qb, qc, 0.030)
net = fb - fa
Q.append(mc(M, 2,
    r'三個點電荷 A（$+4.0$ nC）、B（$-2.0$ nC）和 C（$+1.0$ nC）固定在一條直線上，如下圖所示。C 所受的合力是多少？' + EZ,
    r'Three point charges A ($+4.0$ nC), B ($-2.0$ nC) and C ($+1.0$ nC) are fixed on a straight line, as shown. What is the resultant force on C? ' + EE,
    (r'$%s$ N，向左' % sci(net), r'$%s$ N, to the left' % sci(net)),
    [(r'$%s$ N，向左' % sci(fa + fb), r'$%s$ N, to the left' % sci(fa + fb)),
     (r'$%s$ N，向右' % sci(net), r'$%s$ N, to the right' % sci(net)),
     (r'$%s$ N，向左' % sci(net * 1e-4), r'$%s$ N, to the left' % sci(net * 1e-4))],
    r'A 推 C 向右：$F_A=%s=%s$ N；B 吸 C 向左：$F_B=%s=%s$ N。合力 $=%s-%s=%s$ N，向左。@0：兩力相加；@1：方向錯誤（$F_B$ 較大，合力向左）；@2：距離用 cm 代入。' % (
        cf(nc('4.0'), nc('1.0'), '0.060'), sci(fa), cf(nc('2.0'), nc('1.0'), '0.030'), sci(fb), sci(fb), sci(fa), sci(net)),
    r'A repels C to the right: $F_A=%s=%s$ N; B attracts C to the left: $F_B=%s=%s$ N. Resultant $=%s-%s=%s$ N to the left. @0: forces added; @1: wrong direction ($F_B$ is larger, so the resultant is to the left); @2: distances substituted in cm.' % (
        cf(nc('4.0'), nc('1.0'), '0.060'), sci(fa), cf(nc('2.0'), nc('1.0'), '0.030'), sci(fb), sci(fb), sci(fa), sci(net)),
    **fig(pic(ln(0, 0, 6, 0, 'gray'), chg(0, 0, '+', 'A', '$+4.0$ nC'), chg(3, 0, '-', 'B', '$-2.0$ nC'), chg(6, 0, '+', 'C', '$+1.0$ nC'),
              dh(0, 3, -1.0, '3.0 cm'), dh(3, 6, -1.0, '3.0 cm')))))

# M6 中：直角，數值合力大小
fx, fy = coul(5.0e-6, 2.0e-6, 0.30), coul(4.0e-6, 2.0e-6, 0.40)
fr = math.hypot(fx, fy)
fx1, fy1 = K * 1e-11 / 0.30, K * 8e-12 / 0.40
Q.append(mc(M, 2,
    r'點電荷 P（$+2.0\ \mu$C）的正上方 0.30 m 處有點電荷 X（$+5.0\ \mu$C），正右方 0.40 m 處有點電荷 Y（$-4.0\ \mu$C），如下圖所示。P 所受的合力的大小是多少？' + EZ,
    r'A point charge X ($+5.0\ \mu$C) is 0.30 m directly above a point charge P ($+2.0\ \mu$C), and a point charge Y ($-4.0\ \mu$C) is 0.40 m directly to the right of P, as shown. What is the magnitude of the resultant force on P? ' + EE,
    '%s N' % sf(fr), ['%s N' % sf(fx + fy), '%s N' % sf(fx - fy), '%s N' % sf(math.hypot(fx1, fy1))],
    r'$F_X=%s=%s$ N（向下）；$F_Y=%s=%s$ N（向右）。兩力垂直：$F=\sqrt{%s^2+%s^2}=%s$ N。@0：把兩力直接相加；@1：把兩力相減；@2：$r$ 未平方。' % (
        cf(mu('5.0'), mu('2.0'), '0.30'), sf(fx), cf(mu('4.0'), mu('2.0'), '0.40'), sf(fy), sf(fx), sf(fy), sf(fr)),
    r'$F_X=%s=%s$ N (downwards); $F_Y=%s=%s$ N (to the right). The forces are perpendicular: $F=\sqrt{%s^2+%s^2}=%s$ N. @0: forces simply added; @1: forces subtracted; @2: $r$ not squared.' % (
        cf(mu('5.0'), mu('2.0'), '0.30'), sf(fx), cf(mu('4.0'), mu('2.0'), '0.40'), sf(fy), sf(fx), sf(fy), sf(fr)),
    **fig(pic(ln(0, 0, 0, 1.8, 'gray'), ln(0, 0, 2.4, 0, 'gray'), rangle(0, 0, 1, 1),
              chg(0, 0, '+', None, r'P ($+2.0\ \mu$C)'), chg(0, 1.8, '+', r'X ($+5.0\ \mu$C)'), chg(2.4, 0, '-', None, r'Y ($-4.0\ \mu$C)'),
              dv(-0.5, 0, 1.8, '0.30 m', 'left'), dh(0, 2.4, 0.55, '0.40 m', 'above')))))
assert sf(fr) == '1.10'

# M7 中：直角，求方向
fa, fb = coul(3.0e-9, 3.0e-9, 0.040), coul(2.0e-9, 3.0e-9, 0.020)
ang = math.degrees(math.atan2(fb, fa))
Q.append(mc(M, 2,
    r'點電荷 P 帶 $-3.0$ nC。點電荷 A（$+3.0$ nC）在 P 的正左方 4.0 cm，點電荷 B（$-2.0$ nC）在 P 的正下方 2.0 cm，如下圖所示。下列哪一項最能描述 P 所受合力的方向？',
    r'A point charge P carries $-3.0$ nC. Point charge A ($+3.0$ nC) is 4.0 cm directly to the left of P and point charge B ($-2.0$ nC) is 2.0 cm directly below P, as shown. Which of the following best describes the direction of the resultant force on P?',
    (r'指向左上方，與水平成 $%s^\circ$' % sf(ang), r'towards the upper left, at $%s^\circ$ to the horizontal' % sf(ang)),
    [(r'指向左上方，與水平成 $%s^\circ$' % sf(90 - ang), r'towards the upper left, at $%s^\circ$ to the horizontal' % sf(90 - ang)),
     (r'指向右上方，與水平成 $%s^\circ$' % sf(ang), r'towards the upper right, at $%s^\circ$ to the horizontal' % sf(ang)),
     (r'指向左下方，與水平成 $%s^\circ$' % sf(ang), r'towards the lower left, at $%s^\circ$ to the horizontal' % sf(ang))],
    r'A 吸 P 向左：$F_A\propto\dfrac{3.0\times3.0}{4.0^2}$；B 推 P 向上：$F_B\propto\dfrac{2.0\times3.0}{2.0^2}$。$\tan\theta=\dfrac{F_B}{F_A}=%s$，$\theta=%s^\circ$（與水平），指向左上方。@0：把角度與鉛垂線混淆；@1：把 A 的吸力當成斥力；@2：把 B 的斥力當成吸力。' % (sf(fb / fa), sf(ang)),
    r'A attracts P to the left: $F_A\propto\dfrac{3.0\times3.0}{4.0^2}$; B repels P upwards: $F_B\propto\dfrac{2.0\times3.0}{2.0^2}$. $\tan\theta=\dfrac{F_B}{F_A}=%s$, $\theta=%s^\circ$ to the horizontal, towards the upper left. @0: angle measured from the vertical; @1: attraction by A taken as repulsion; @2: repulsion by B taken as attraction.' % (sf(fb / fa), sf(ang)),
    **fig(pic(ln(-2.8, 0, 0, 0, 'gray'), ln(0, 0, 0, -1.4, 'gray'), rangle(0, 0, -1, -1),
              chg(0, 0, '-', r'P ($-3.0$ nC)', tpos='above'), chg(-2.8, 0, '+', r'A ($+3.0$ nC)'), chg(0, -1.4, '-', None, r'B ($-2.0$ nC)'),
              dh(-2.8, 0, -0.6, '4.0 cm'), dv(0.55, -1.4, 0, '2.0 cm', 'right')))))

# M8 中：等邊三角形
Q.append(mc(M, 2,
    r'兩個 $+Q$ 點電荷固定在一個等邊三角形的頂點 A 和 B，一個 $+q$ 點電荷放在第三個頂點 C。每個 $+Q$ 施於 $+q$ 的力的大小都是 $F$。$+q$ 所受合力的大小是多少？',
    r'Two point charges $+Q$ are fixed at vertices A and B of an equilateral triangle, and a point charge $+q$ is placed at the third vertex C. The magnitude of the force on $+q$ due to each $+Q$ is $F$. What is the magnitude of the resultant force on $+q$?',
    r'$\sqrt{3}F$', [r'$2F$', r'$F$', r'$\sqrt{2}F$'],
    r'兩力夾角為 $60^\circ$，各與 AB 的中垂線成 $30^\circ$。沿中垂線的分量相加：$2F\cos30^\circ=\sqrt{3}F$；平行 AB 的分量互相抵消。@0：把兩力直接相加；@1：誤以為兩力夾角為 $120^\circ$；@2：誤當兩力互相垂直。',
    r'The two forces are $60^\circ$ apart, each at $30^\circ$ to the perpendicular bisector of AB. Components along the bisector add: $2F\cos30^\circ=\sqrt{3}F$; components parallel to AB cancel. @0: forces simply added; @1: angle between the forces wrongly taken as $120^\circ$; @2: forces wrongly taken as perpendicular.'))

# M9 中：兩同號電荷之間合力為零的位置
Q.append(mc(M, 2,
    r'點電荷 $+Q$ 和 $+25Q$ 固定在相距 0.60 m 的兩點。一個細小的帶電珠子放在兩者連線上，所受合力為零。珠子與 $+Q$ 的距離是多少？',
    r'Point charges $+Q$ and $+25Q$ are fixed 0.60 m apart. A small charged bead placed on the line joining them experiences zero resultant force. How far is the bead from $+Q$?',
    '0.10 m', ['0.024 m', '0.50 m', '0.12 m'],
    r'設珠子與 $+Q$ 相距 $x$：$\dfrac{Q}{x^2}=\dfrac{25Q}{(0.60-x)^2}$，$\dfrac{0.60-x}{x}=5$，$x=0.10$ m。@0：用 $\dfrac{0.60}{25}$（漏了開方）；@1：這是與 $+25Q$ 的距離；@2：用 $\dfrac{0.60}{5}$（把 0.60 m 分成 5 份而不是 6 份）。',
    r'Let the bead be $x$ from $+Q$: $\dfrac{Q}{x^2}=\dfrac{25Q}{(0.60-x)^2}$, $\dfrac{0.60-x}{x}=5$, $x=0.10$ m. @0: $\dfrac{0.60}{25}$ (square root omitted); @1: that is the distance from $+25Q$; @2: $\dfrac{0.60}{5}$ (0.60 m divided into 5 parts instead of 6).'))

# M10 中：異號電荷，合力為零在外側
Q.append(mc(M, 2,
    r'點電荷 $+Q$ 固定在 $x=0$，點電荷 $-2.25Q$ 固定在 $x=0.15$ m。一個帶正電的細小粒子放在 $x$ 軸上某點時所受合力為零。該點在哪裏？',
    r'A point charge $+Q$ is fixed at $x=0$ and a point charge $-2.25Q$ is fixed at $x=0.15$ m. A small positively charged particle placed at a certain point on the $x$-axis experiences zero resultant force. Where is this point?',
    r'$x=-0.30$ m', [r'$x=0.060$ m', r'$x=0.45$ m', r'$x=-0.12$ m'],
    r'異號電荷之間兩力同向，不可能抵消；合力為零的點在電荷量較小的 $+Q$ 外側。設與 $+Q$ 相距 $s$：$\dfrac{Q}{s^2}=\dfrac{2.25Q}{(s+0.15)^2}$，$\dfrac{s+0.15}{s}=1.5$，$s=0.30$ m，即 $x=-0.30$ m。@0：誤把兩電荷當作同號，在兩者之間找點；@1：放在電荷量較大的一邊；@2：漏了開方（用 2.25 代替 1.5）。',
    r'Between unlike charges the two forces point the same way and cannot cancel; the point lies outside, beyond the smaller charge $+Q$. Let it be $s$ from $+Q$: $\dfrac{Q}{s^2}=\dfrac{2.25Q}{(s+0.15)^2}$, $\dfrac{s+0.15}{s}=1.5$, $s=0.30$ m, i.e. $x=-0.30$ m. @0: charges treated as like charges, point taken between them; @1: point placed beyond the larger charge; @2: square root omitted (2.25 used instead of 1.5).'))

# M11 難：合力為零的點，判斷
Q.append(mc(M, 3,
    r'點電荷 $+Q$ 固定在 $x=0$，點電荷 $+4Q$ 固定在 $x=3d$。一個點電荷 $q$ 放在 $x=d$。下列哪些陳述正確？\\(1) 不論 $q$ 是正或負，$q$ 所受的合力都是零。\\(2) 不論 $q$ 的電荷量多大，$q$ 所受的合力都是零。\\(3) 放上 $q$ 後，在 $x=0$ 的 $+Q$ 所受的合力也是零。',
    r'A point charge $+Q$ is fixed at $x=0$ and a point charge $+4Q$ is fixed at $x=3d$. A point charge $q$ is placed at $x=d$. Which of the following statements are correct?\\(1) The resultant force on $q$ is zero whether $q$ is positive or negative.\\(2) The resultant force on $q$ is zero whatever the magnitude of $q$.\\(3) After $q$ is placed, the resultant force on the $+Q$ at $x=0$ is also zero.',
    st('12'), [st('1'), st('2'), st('123')],
    r'在 $x=d$：$\dfrac{kQq}{d^2}=\dfrac{k(4Q)q}{(2d)^2}$，兩力大小相等、方向相反。兩邊都含 $q$，所以 (1)、(2) 正確。(3) 錯：$+Q$ 受 $+4Q$ 向左的斥力，也受 $q$ 的力，一般不會剛好抵消（例如 $q$ 為正時兩力都向左）。',
    r'At $x=d$: $\dfrac{kQq}{d^2}=\dfrac{k(4Q)q}{(2d)^2}$, so the two forces are equal and opposite. $q$ appears on both sides, so (1) and (2) are correct. (3) is wrong: $+Q$ is repelled to the left by $+4Q$ and also acted on by $q$; these do not cancel in general (e.g. if $q$ is positive both forces are to the left).'))

# M12 易：疊加原理判斷
Q.append(mc(M, 1,
    r'一個點電荷 P 附近有兩個固定點電荷 A 和 B。下列哪些陳述正確？\\(1) A 施於 P 的力不會因為 B 的存在而改變。\\(2) P 所受合力的大小一定等於 A 和 B 各自施力的大小之和。\\(3) 若 A 和 B 施於 P 的力互相垂直，合力大小為 $\sqrt{F_A^2+F_B^2}$。',
    r'A point charge P is near two fixed point charges A and B. Which of the following statements are correct?\\(1) The force on P due to A is not changed by the presence of B.\\(2) The magnitude of the resultant force on P must equal the sum of the magnitudes of the forces due to A and B.\\(3) If the forces on P due to A and B are perpendicular, the magnitude of the resultant force is $\sqrt{F_A^2+F_B^2}$.',
    st('13'), [st('12'), st('3'), st('123')],
    r'(1) 正確：每對電荷之間的力只由它們的電荷量及距離決定。(2) 錯：力是向量，要按方向相加，只有兩力同向時才等於大小之和。(3) 正確：互相垂直的兩力用畢氏定理求合力。',
    r'(1) Correct: the force between each pair of charges depends only on their charges and separation. (2) Wrong: forces are vectors and must be added with direction; the magnitudes add only when the forces are in the same direction. (3) Correct: perpendicular forces combine by Pythagoras’ theorem.'))

# M13 難：正方形
Q.append(mc(M, 3,
    r'四個點電荷固定在正方形 ABCD 的四角：A、C 和 D 各帶 $+Q$，B 帶 $-Q$，如下圖所示。相鄰兩角的兩個電荷之間的力的大小為 $F$。D 處電荷所受合力的大小是多少？',
    r'Four point charges are fixed at the corners of a square ABCD: A, C and D each carry $+Q$ and B carries $-Q$, as shown. The magnitude of the force between two charges at adjacent corners is $F$. What is the magnitude of the resultant force on the charge at D?',
    r'$(\sqrt{2}-\tfrac{1}{2})F$', [r'$(\sqrt{2}+\tfrac{1}{2})F$', r'$\tfrac{3}{2}F$', r'$\sqrt{2}F$'],
    r'A 和 C 推 D，各 $F$ 且互相垂直，合力 $\sqrt{2}F$，沿對角線背離 B；B 與 D 的距離是邊長的 $\sqrt{2}$ 倍，B 吸 D 指向 B，大小 $\dfrac{F}{2}$。兩者方向相反，合力 $=\sqrt{2}F-\dfrac{F}{2}=(\sqrt{2}-\tfrac{1}{2})F$。@0：把 B 的吸力當成斥力；@1：把 A、C 兩力直接相加（$2F-\tfrac{1}{2}F$）；@2：漏了 B 的力。',
    r'A and C repel D with $F$ each, at right angles: resultant $\sqrt{2}F$ along the diagonal away from B. The distance BD is $\sqrt{2}$ times the side, and B attracts D towards B with $\dfrac{F}{2}$. The two are opposite, so resultant $=\sqrt{2}F-\dfrac{F}{2}=(\sqrt{2}-\tfrac{1}{2})F$. @0: the attraction by B taken as repulsion; @1: forces from A and C simply added ($2F-\tfrac{1}{2}F$); @2: the force due to B omitted.',
    **fig(pic(r'\draw[gray] (0,0) rectangle (2.4,2.4); \draw[gray,dashed] (0,0) -- (2.4,2.4);',
              chg(0, 2.4, '+', None, None), r'\node[above left,inner sep=2pt,fill=white] at (-0.15,2.6) {A ($+Q$)};',
              chg(2.4, 2.4, '-'), r'\node[above right,inner sep=2pt,fill=white] at (2.55,2.6) {B ($-Q$)};',
              chg(2.4, 0, '+'), r'\node[below right,inner sep=2pt,fill=white] at (2.55,-0.2) {C ($+Q$)};',
              chg(0, 0, '+'), r'\node[below left,inner sep=2pt,fill=white] at (-0.15,-0.2) {D ($+Q$)};'))))

# M14 中：反求電荷
qa = 9.0
qb = qa * (0.08 / 0.12) ** 2
Q.append(mc(M, 2,
    r'點電荷 A（$+9.0$ nC）固定在 $x=0$，點電荷 B 固定在 $x=20$ cm。一個帶負電的粒子放在 $x=12$ cm 時所受合力為零。B 的電荷是多少？',
    r'Point charge A ($+9.0$ nC) is fixed at $x=0$ and point charge B is fixed at $x=20$ cm. A negatively charged particle placed at $x=12$ cm experiences zero resultant force. What is the charge of B?',
    r'$+%s$ nC' % sf(qb, 2), [r'$+%s$ nC' % sf(qa * 8 / 12, 2), r'$-%s$ nC' % sf(qb, 2), r'$+%s$ nC' % sf(qa * (12 / 8) ** 2, 2)],
    r'粒子在 A、B 之間，兩力要方向相反，所以 B 與 A 同號。$\dfrac{9.0}{0.12^2}=\dfrac{Q_B}{0.08^2}$，$Q_B=9.0\times\left(\dfrac{8}{12}\right)^2=%s$ nC。@0：距離未平方；@1：符號錯誤；@2：比例倒轉。' % sf(qb, 2),
    r'The particle is between A and B, so the two forces must be opposite and B has the same sign as A. $\dfrac{9.0}{0.12^2}=\dfrac{Q_B}{0.08^2}$, $Q_B=9.0\times\left(\dfrac{8}{12}\right)^2=%s$ nC. @0: distances not squared; @1: wrong sign; @2: ratio inverted.' % sf(qb, 2)))

# M15 中：+Q −2Q +Q，間距不等（改：避免與 D1-b2 的等間距題重複）
Q.append(mc(M, 2,
    r'三個點電荷 $+Q$、$-2Q$ 和 $+Q$ 分別固定在一條直線上的 X、Y 和 Z，XY $=2d$，YZ $=d$。設 $F=\dfrac{Q^2}{4\pi\varepsilon_0 d^2}$。Z 處電荷所受的合力是多少？',
    r'Three point charges $+Q$, $-2Q$ and $+Q$ are fixed at X, Y and Z on a straight line, with XY $=2d$ and YZ $=d$. Let $F=\dfrac{Q^2}{4\pi\varepsilon_0 d^2}$. What is the resultant force on the charge at Z?',
    (r'$\frac{17}{9}F$，指向 Y', r'$\frac{17}{9}F$, towards Y'),
    [(r'$\frac{19}{9}F$，指向 Y', r'$\frac{19}{9}F$, towards Y'),
     (r'$\frac{17}{9}F$，背離 Y', r'$\frac{17}{9}F$, away from Y'),
     (r'$\frac{5}{3}F$，指向 Y', r'$\frac{5}{3}F$, towards Y')],
    r'Y 吸 Z：$\dfrac{2Q^2}{4\pi\varepsilon_0 d^2}=2F$，指向 Y；X 推 Z，XZ $=3d$：$\dfrac{Q^2}{4\pi\varepsilon_0(3d)^2}=\dfrac{F}{9}$，背離 Y。合力 $=2F-\dfrac{F}{9}=\dfrac{17}{9}F$，指向 Y。@0：兩力相加；@1：方向錯誤；@2：X 的距離未平方（$\dfrac{F}{3}$）。',
    r'Y attracts Z: $\dfrac{2Q^2}{4\pi\varepsilon_0 d^2}=2F$ towards Y; X repels Z, with XZ $=3d$: $\dfrac{Q^2}{4\pi\varepsilon_0(3d)^2}=\dfrac{F}{9}$ away from Y. Resultant $=2F-\dfrac{F}{9}=\dfrac{17}{9}F$ towards Y. @0: forces added; @1: wrong direction; @2: distance of X not squared ($\dfrac{F}{3}$).'))
from fractions import Fraction as _Fr
assert 2 - _Fr(1, 9) == _Fr(17, 9) and 2 + _Fr(1, 9) == _Fr(19, 9) and 2 - _Fr(1, 3) == _Fr(5, 3)

# M16 難：直角三角形銳角頂點，分量
fa = coul(4.0e-6, 1.0e-6, 0.40)
fb = coul(4.0e-6, 1.0e-6, 0.50)
nx, ny = fa - fb * 0.8, fb * 0.6
fr = math.hypot(nx, ny)
Q.append(mc(M, 3,
    r'點電荷 A（$+4.0\ \mu$C）固定在原點 O，點電荷 B（$-4.0\ \mu$C）固定在 O 的正上方 0.30 m。點電荷 P（$+1.0\ \mu$C）在 O 的正右方 0.40 m，如下圖所示。P 所受合力的大小是多少？' + EZ,
    r'Point charge A ($+4.0\ \mu$C) is fixed at the origin O and point charge B ($-4.0\ \mu$C) is fixed 0.30 m directly above O. Point charge P ($+1.0\ \mu$C) is 0.40 m directly to the right of O, as shown. What is the magnitude of the resultant force on P? ' + EE,
    '%s N' % sf(fr), ['%s N' % sf(math.hypot(fa, fb)), '%s N' % sf(fa - fb), '%s N' % sf(fa + fb)],
    r'$F_A=%s=%s$ N，向右；BP $=0.50$ m，$F_B=%s=%s$ N，指向 B。$F_B$ 的分量：向左 $%s\times0.8=%s$ N，向上 $%s\times0.6=%s$ N。合力分量：$%s$ N（向右）、$%s$ N（向上），$F=%s$ N。@0：誤當兩力互相垂直；@1：兩力直接相減；@2：兩力直接相加。' % (
        cf(mu('4.0'), mu('1.0'), '0.40'), sf(fa), cf(mu('4.0'), mu('1.0'), '0.50'), sf(fb), sf(fb), sf(fb * 0.8), sf(fb), sf(fb * 0.6), sf(nx), sf(ny), sf(fr)),
    r'$F_A=%s=%s$ N to the right; BP $=0.50$ m, $F_B=%s=%s$ N towards B. Components of $F_B$: $%s\times0.8=%s$ N to the left and $%s\times0.6=%s$ N upwards. Resultant components: $%s$ N (right) and $%s$ N (up), $F=%s$ N. @0: forces wrongly taken as perpendicular; @1: magnitudes subtracted; @2: magnitudes added.' % (
        cf(mu('4.0'), mu('1.0'), '0.40'), sf(fa), cf(mu('4.0'), mu('1.0'), '0.50'), sf(fb), sf(fb), sf(fb * 0.8), sf(fb), sf(fb * 0.6), sf(nx), sf(ny), sf(fr)),
    **fig(pic(ln(0, 0, 3.2, 0, 'gray'), ln(0, 0, 0, 2.4, 'gray'), ln(0, 2.4, 3.2, 0, 'gray,dashed'), rangle(0, 0, 1, 1),
              chg(0, 0, '+', None, r'A ($+4.0\ \mu$C)'), r'\node[left,inner sep=4pt] at (-0.2,0) {O};',
              chg(0, 2.4, '-', r'B ($-4.0\ \mu$C)'), chg(3.2, 0, '+', None, r'P ($+1.0\ \mu$C)'),
              dv(-1.0, 0, 2.4, '0.30 m', 'left'), dh(0, 3.2, -1.1, '0.40 m')))))
assert abs(fr - 0.1396) < 0.002

# M17 難：分量（兩正電荷，一在正下方）
fb = coul(2.0e-6, 1.0e-6, 0.40)
fa = coul(2.0e-6, 1.0e-6, 0.50)
nx, ny = fa * 0.6, fb + fa * 0.8
fr = math.hypot(nx, ny)
Q.append(mc(M, 3,
    r'點電荷 A 和 B 各帶 $+2.0\ \mu$C，固定在相距 0.30 m 的兩點。點電荷 P（$+1.0\ \mu$C）在 B 的正上方 0.40 m，如下圖所示。P 所受合力的大小是多少？' + EZ,
    r'Point charges A and B, each $+2.0\ \mu$C, are fixed 0.30 m apart. Point charge P ($+1.0\ \mu$C) is 0.40 m directly above B, as shown. What is the magnitude of the resultant force on P? ' + EE,
    '%s N' % sf(fr), ['%s N' % sf(fa + fb), '%s N' % sf(math.hypot(fa, fb)), '%s N' % sf(fb - fa)],
    r'$F_B=%s=%s$ N，向上；AP $=0.50$ m，$F_A=%s=%s$ N，沿 AP 方向（水平分量 $\times0.6$，鉛垂分量 $\times0.8$）。合力分量：水平 $%s$ N，鉛垂 $%s+%s=%s$ N；$F=%s$ N。@0：兩力直接相加；@1：誤當兩力互相垂直；@2：兩力直接相減。' % (
        cf(mu('2.0'), mu('1.0'), '0.40'), sf(fb), cf(mu('2.0'), mu('1.0'), '0.50'), sf(fa), sf(nx), sf(fb), sf(fa * 0.8), sf(ny), sf(fr)),
    r'$F_B=%s=%s$ N upwards; AP $=0.50$ m, $F_A=%s=%s$ N along AP (horizontal component $\times0.6$, vertical component $\times0.8$). Resultant components: horizontal $%s$ N, vertical $%s+%s=%s$ N; $F=%s$ N. @0: magnitudes added; @1: forces wrongly taken as perpendicular; @2: magnitudes subtracted.' % (
        cf(mu('2.0'), mu('1.0'), '0.40'), sf(fb), cf(mu('2.0'), mu('1.0'), '0.50'), sf(fa), sf(nx), sf(fb), sf(fa * 0.8), sf(ny), sf(fr)),
    **fig(pic(ln(0, 0, 1.8, 0, 'gray'), ln(1.8, 0, 1.8, 2.4, 'gray'), ln(0, 0, 1.8, 2.4, 'gray,dashed'), rangle(1.8, 0, -1, 1),
              chg(0, 0, '+', None, r'A ($+2.0\ \mu$C)', bpos='below'), chg(1.8, 0, '+'), r'\node[below right,inner sep=2pt,fill=white] at (1.9,-0.1) {B ($+2.0\ \mu$C)};',
              chg(1.8, 2.4, '+', r'P ($+1.0\ \mu$C)'),
              dh(0, 1.8, -1.0, '0.30 m'), dv(2.35, 0, 2.4, '0.40 m', 'right')))))

# M18 易：改變測試電荷
Q.append(mc(M, 1,
    r'幾個固定點電荷附近有一點 P。把點電荷 $+q$ 放在 P 時，它所受的合力為 $F$，向東。若改把點電荷 $-2q$ 放在 P，它所受的合力是多少？',
    r'P is a point near several fixed point charges. When a point charge $+q$ is placed at P, the resultant force on it is $F$ towards the east. If a point charge $-2q$ is placed at P instead, what is the resultant force on it?',
    (r'$2F$，向西', r'$2F$, towards the west'),
    [(r'$2F$，向東', r'$2F$, towards the east'), (r'$F$，向西', r'$F$, towards the west'), (r'$\frac{F}{2}$，向西', r'$\frac{F}{2}$, towards the west')],
    r'每一個固定電荷施於 P 處電荷的力都與該電荷成正比，所以合力也與它成正比：電荷量加倍，合力加倍；符號相反，方向相反。合力 $=2F$，向西。@0：漏了方向反轉；@1：漏了電荷量加倍；@2：比例倒轉。',
    r'Each force on the charge at P is proportional to that charge, so the resultant is too: doubling the charge doubles the force and reversing the sign reverses the direction. Resultant $=2F$ towards the west. @0: reversal of direction missed; @1: doubling missed; @2: ratio inverted.'))

# M19 易：已知兩垂直力
Q.append(mc(M, 1,
    r'點電荷 C 受兩個點電荷施力：A 施於 C 的力為 6.0 N，向右；B 施於 C 的力為 2.5 N，向上。C 所受合力的大小是多少？',
    r'Point charge C is acted on by two point charges: the force on C due to A is 6.0 N to the right and the force due to B is 2.5 N upwards. What is the magnitude of the resultant force on C?',
    '%s N' % sf(math.hypot(6.0, 2.5), 2), ['%s N' % sf(8.5, 2), '%s N' % sf(3.5, 2), '%s N' % sf(math.sqrt(6.0 ** 2 - 2.5 ** 2), 2)],
    r'兩力互相垂直：$F=\sqrt{6.0^2+2.5^2}=%s$ N。@0：直接相加；@1：直接相減；@2：用 $\sqrt{6.0^2-2.5^2}$。' % sf(math.hypot(6.0, 2.5), 2),
    r'The forces are perpendicular: $F=\sqrt{6.0^2+2.5^2}=%s$ N. @0: added; @1: subtracted; @2: $\sqrt{6.0^2-2.5^2}$ used.' % sf(math.hypot(6.0, 2.5), 2)))

# M20 易：同一直線，改變其中一個電荷
Q.append(mc(M, 1,
    r'點電荷 C 位於點電荷 A 和 B 之間，三者在同一直線上。A 施於 C 的力為 $5.0\times10^{-3}$ N，向右；B 施於 C 的力為 $3.0\times10^{-3}$ N，向左。若把 B 的電荷量加倍（符號不變），而各電荷位置不變，C 所受的合力是多少？',
    r'Point charge C is between point charges A and B on a straight line. The force on C due to A is $5.0\times10^{-3}$ N to the right and the force due to B is $3.0\times10^{-3}$ N to the left. If the charge of B is doubled (sign unchanged) and all positions are unchanged, what is the resultant force on C?',
    (r'$1.0\times10^{-3}$ N，向左', r'$1.0\times10^{-3}$ N, to the left'),
    [(r'$1.0\times10^{-3}$ N，向右', r'$1.0\times10^{-3}$ N, to the right'),
     (r'$4.0\times10^{-3}$ N，向右', r'$4.0\times10^{-3}$ N, to the right'),
     (r'$2.0\times10^{-3}$ N，向左', r'$2.0\times10^{-3}$ N, to the left')],
    r'B 的力與 B 的電荷量成正比：變為 $6.0\times10^{-3}$ N，向左；A 的力不變。合力 $=6.0-5.0=1.0\times10^{-3}$ N，向左。@0：方向錯誤；@1：把整個合力（原本 $2.0\times10^{-3}$ N）加倍；@2：用了原本合力的大小（$2.0\times10^{-3}$ N），只把方向反轉。',
    r'The force due to B is proportional to B’s charge: it becomes $6.0\times10^{-3}$ N to the left; the force due to A is unchanged. Resultant $=6.0-5.0=1.0\times10^{-3}$ N to the left. @0: wrong direction; @1: the original resultant ($2.0\times10^{-3}$ N) doubled; @2: the original resultant ($2.0\times10^{-3}$ N) with only its direction reversed.'))

# M21 易：方格，方向
Q.append(mc(M, 1,
    r'下圖中，方格每格大小相同。點電荷 $+Q$ 和 $-Q$ 固定在圖示位置，一個正電荷 $+q$ 放在 P。$+q$ 所受合力的方向是哪一個？',
    r'In the figure, all squares of the grid are of the same size. Point charges $+Q$ and $-Q$ are fixed at the positions shown, and a positive charge $+q$ is placed at P. What is the direction of the resultant force on $+q$?',
    ('指向右下方，與水平成 $45^\\circ$', 'towards the lower right, at $45^\\circ$ to the horizontal'),
    [('指向右上方，與水平成 $45^\\circ$', 'towards the upper right, at $45^\\circ$ to the horizontal'),
     ('指向左下方，與水平成 $45^\\circ$', 'towards the lower left, at $45^\\circ$ to the horizontal'),
     ('指向左上方，與水平成 $45^\\circ$', 'towards the upper left, at $45^\\circ$ to the horizontal')],
    r'$+Q$ 在 P 正上方 2 格，推 $+q$ 向下；$-Q$ 在 P 正右方 2 格，吸 $+q$ 向右。兩者電荷量及距離相同，兩力大小相等，合力指向右下方，與水平成 $45^\circ$。@0：$+Q$ 的斥力當成吸力；@1：$-Q$ 的吸力當成斥力；@2：兩力方向都弄反。',
    r'$+Q$ is 2 squares directly above P and repels $+q$ downwards; $-Q$ is 2 squares directly to the right and attracts $+q$ to the right. Equal charges and distances give equal forces, so the resultant is towards the lower right at $45^\circ$. @0: repulsion by $+Q$ taken as attraction; @1: attraction by $-Q$ taken as repulsion; @2: both directions reversed.',
    **fig(pic(grid(-1.4, -1.4, 6, 5, 0.7), chg(0, 0, '+', None, None, r=0.17), r'\node[below left,inner sep=2pt,fill=white] at (-0.1,-0.1) {P ($+q$)};',
              chg(0, 1.4, '+', None, None, r=0.17), r'\node[above left,inner sep=2pt,fill=white] at (-0.1,1.5) {$+Q$};',
              chg(1.4, 0, '-', None, None, r=0.17), r'\node[below right,inner sep=2pt,fill=white] at (1.5,-0.1) {$-Q$};'))))

# M22 中：方格，數值
fa, fb = coul(4.0e-9, 1.0e-9, 0.020), coul(9.0e-9, 1.0e-9, 0.030)
fr = math.hypot(fa, fb)
fr1 = math.hypot(K * 4e-18 / 0.02, K * 9e-18 / 0.03)
Q.append(mc(M, 2,
    r'下圖中，方格每小格邊長 1.0 cm。點電荷 A（$+4.0$ nC）和 B（$-9.0$ nC）固定在圖示位置，點電荷 P（$+1.0$ nC）放在圖示位置。P 所受合力的大小是多少？' + EZ,
    r'In the figure, each small square of the grid has sides of 1.0 cm. Point charges A ($+4.0$ nC) and B ($-9.0$ nC) are fixed at the positions shown, and point charge P ($+1.0$ nC) is placed as shown. What is the magnitude of the resultant force on P? ' + EE,
    r'$%s$ N' % sci(fr), [r'$%s$ N' % sci(fa + fb), r'$%s$ N' % sci(fa), r'$%s$ N' % sci(fr1)],
    r'A 在 P 正上方 2.0 cm：$F_A=%s=%s$ N（向下）；B 在 P 正左方 3.0 cm：$F_B=%s=%s$ N（向左）。$F=\sqrt{F_A^2+F_B^2}=%s$ N。@0：兩力直接相加；@1：只計一力；@2：$r$ 未平方。' % (
        cf(nc('4.0'), nc('1.0'), '0.020'), sci(fa), cf(nc('9.0'), nc('1.0'), '0.030'), sci(fb), sci(fr)),
    r'A is 2.0 cm directly above P: $F_A=%s=%s$ N (down); B is 3.0 cm directly to the left: $F_B=%s=%s$ N (left). $F=\sqrt{F_A^2+F_B^2}=%s$ N. @0: forces added; @1: one force only; @2: $r$ not squared.' % (
        cf(nc('4.0'), nc('1.0'), '0.020'), sci(fa), cf(nc('9.0'), nc('1.0'), '0.030'), sci(fb), sci(fr)),
    **fig(pic(grid(-3.0, -0.6, 6, 4, 0.75), chg(0.75, 0.15, '+', None, None, r=0.17), r'\node[below right,inner sep=2pt,fill=white] at (0.85,0.05) {P};',
              chg(0.75, 1.65, '+', None, None, r=0.17), r'\node[above right,inner sep=2pt,fill=white] at (0.85,1.75) {A};',
              chg(-1.5, 0.15, '-', None, None, r=0.17), r'\node[below left,inner sep=2pt,fill=white] at (-1.6,0.05) {B};'))))
assert abs(fa - fb) < 1e-12

# M23 中：同一直線，中間的正電荷
fa, fb = coul(5.0e-6, 2.0e-6, 0.25), coul(3.0e-6, 2.0e-6, 0.15)
net = fb - fa
Q.append(mc(M, 2,
    r'點電荷 A（$-5.0\ \mu$C）、C（$+2.0\ \mu$C）和 B（$-3.0\ \mu$C）分別固定在 $x$ 軸上 $x=0$、$x=0.25$ m 和 $x=0.40$ m。C 所受的合力是多少？' + EZ,
    r'Point charges A ($-5.0\ \mu$C), C ($+2.0\ \mu$C) and B ($-3.0\ \mu$C) are fixed on the $x$-axis at $x=0$, $x=0.25$ m and $x=0.40$ m respectively. What is the resultant force on C? ' + EE,
    (r'%s N，沿 $+x$ 方向' % sf(net), r'%s N, in the $+x$ direction' % sf(net)),
    [(r'%s N，沿 $+x$ 方向' % sf(fa + fb), r'%s N, in the $+x$ direction' % sf(fa + fb)),
     (r'%s N，沿 $-x$ 方向' % sf(net), r'%s N, in the $-x$ direction' % sf(net)),
     ('0', '0')],
    r'A 吸 C 向 $-x$：$F_A=%s=%s$ N；B 吸 C 向 $+x$：$F_B=%s=%s$ N。合力 $=%s-%s=%s$ N，沿 $+x$。@0：兩力相加；@1：方向錯誤；@2：$r$ 未平方時兩力剛好相等，誤得零。' % (
        cf(mu('5.0'), mu('2.0'), '0.25'), sf(fa), cf(mu('3.0'), mu('2.0'), '0.15'), sf(fb), sf(fb), sf(fa), sf(net)),
    r'A attracts C in the $-x$ direction: $F_A=%s=%s$ N; B attracts C in the $+x$ direction: $F_B=%s=%s$ N. Resultant $=%s-%s=%s$ N in the $+x$ direction. @0: forces added; @1: wrong direction; @2: with $r$ not squared the two forces happen to be equal, giving zero.' % (
        cf(mu('5.0'), mu('2.0'), '0.25'), sf(fa), cf(mu('3.0'), mu('2.0'), '0.15'), sf(fb), sf(fb), sf(fa), sf(net))))
assert abs(5 / 0.25 - 3 / 0.15) < 1e-9

# M24 難：反求外側電荷
qb = -5.0 * (0.20 / 0.30) ** 2
Q.append(mc(M, 3,
    r'點電荷 A（$+5.0\ \mu$C）固定在 $x=0$，點電荷 B 固定在 $x=0.10$ m。一個點電荷 C 放在 $x=0.30$ m 時所受合力為零。B 的電荷是多少？',
    r'Point charge A ($+5.0\ \mu$C) is fixed at $x=0$ and point charge B is fixed at $x=0.10$ m. A point charge C placed at $x=0.30$ m experiences zero resultant force. What is the charge of B?',
    r'$%s\ \mu$C' % sf(qb), [r'$+%s\ \mu$C' % sf(-qb), r'$-%s\ \mu$C' % sf(5.0 * (0.10 / 0.30) ** 2), r'$-%s\ \mu$C' % sf(5.0 * 0.20 / 0.30)],
    r'C 在 A、B 同一側，兩力要方向相反，所以 B 與 A 異號。AC $=0.30$ m，BC $=0.20$ m：$\dfrac{5.0}{0.30^2}=\dfrac{|Q_B|}{0.20^2}$，$|Q_B|=%s\ \mu$C，即 $Q_B=%s\ \mu$C。@0：符號錯誤；@1：BC 誤用 0.10 m；@2：距離未平方。' % (sf(-qb), sf(qb)),
    r'C is on the same side of both A and B, so the two forces must be opposite and B has the opposite sign to A. AC $=0.30$ m, BC $=0.20$ m: $\dfrac{5.0}{0.30^2}=\dfrac{|Q_B|}{0.20^2}$, $|Q_B|=%s\ \mu$C, so $Q_B=%s\ \mu$C. @0: wrong sign; @1: BC wrongly taken as 0.10 m; @2: distances not squared.' % (sf(-qb), sf(qb))))

# M25 中：偏離中點
Q.append(mc(M, 2,
    r'兩個 $+Q$ 點電荷固定在一根光滑水平絕緣棒的兩端。一顆帶正電的小珠子穿在棒上，起初放在棒的中點。若把珠子稍為推向右方然後放手，放手瞬間珠子所受的合力是怎樣的？',
    r'Two point charges $+Q$ are fixed at the two ends of a smooth horizontal insulating rod. A small positively charged bead threaded on the rod is initially at the midpoint. If the bead is pushed slightly to the right and released, what is the resultant force on the bead at the moment of release?',
    ('向左，指向中點', 'to the left, towards the midpoint'),
    [('向右，背離中點', 'to the right, away from the midpoint'), ('零', 'zero'), ('垂直於棒', 'perpendicular to the rod')],
    r'珠子向右移後較接近右邊的電荷，右邊電荷的斥力（向左）大於左邊電荷的斥力（向右），合力向左，指向中點。@0：方向弄反；@1：只在中點合力才為零；@2：兩電荷與珠子在同一直線上，力都沿棒的方向。',
    r'After moving right the bead is nearer the right-hand charge, so the repulsion from it (to the left) exceeds the repulsion from the left-hand charge (to the right). The resultant is to the left, towards the midpoint. @0: direction reversed; @1: the force is zero only at the midpoint; @2: all charges are on the rod, so the forces are along the rod.'))

# M26 易：等邊三角形中心
Q.append(mc(M, 1,
    r'三個相同的 $+Q$ 點電荷固定在一個等邊三角形的三個頂點。一個點電荷 $+q$ 放在三角形的中心。每個 $+Q$ 施於 $+q$ 的力的大小都是 $F$。$+q$ 所受合力的大小是多少？',
    r'Three identical point charges $+Q$ are fixed at the vertices of an equilateral triangle. A point charge $+q$ is placed at the centre of the triangle. The magnitude of the force on $+q$ due to each $+Q$ is $F$. What is the magnitude of the resultant force on $+q$?',
    '0', [r'$3F$', r'$\sqrt{3}F$', r'$F$'],
    r'三力大小相等，兩兩相隔 $120^\circ$，向量和為零。@0：把三力直接相加；@1：只把其中兩力合成；@2：誤以為有一力未被抵消。',
    r'The three forces are equal in magnitude and $120^\circ$ apart, so their vector sum is zero. @0: forces simply added; @1: only two of the forces combined; @2: one force wrongly taken as unbalanced.'))

# M27 難：三電荷系統判斷
Q.append(mc(M, 3,
    r'三個點電荷 X、Y 和 Z 固定在一條直線上，電荷量各不相同。下列哪些陳述正確？\\(1) X、Y 和 Z 三者所受合力的向量和為零。\\(2) 電荷量最大的電荷所受的合力一定最大。\\(3) 若把 Y 移走，X 與 Z 之間的力不變。',
    r'Three point charges X, Y and Z of different charges are fixed on a straight line. Which of the following statements are correct?\\(1) The vector sum of the resultant forces on X, Y and Z is zero.\\(2) The charge of the largest magnitude must experience the largest resultant force.\\(3) If Y is removed, the force between X and Z is unchanged.',
    st('13'), [st('1'), st('12'), st('123')],
    r'(1) 正確：每對電荷之間的力大小相等、方向相反（牛頓第三定律），全部相加為零。(2) 錯：合力還取決於距離及各力的方向，可能互相抵消。(3) 正確：X 與 Z 之間的力只由它們的電荷量及距離決定。',
    r'(1) Correct: the forces between each pair are equal and opposite (Newton’s third law), so the total is zero. (2) Wrong: the resultant also depends on distances and directions; forces may cancel. (3) Correct: the force between X and Z depends only on their charges and separation.'))

# M28 中：等腰，中垂線，同號
f1 = coul(3.0e-6, 1.0e-6, 0.50)
fr = 2 * f1 * 0.8
Q.append(mc(M, 2,
    r'兩個 $+3.0\ \mu$C 點電荷 A 和 B 固定在相距 0.60 m 的兩點。點電荷 P（$+1.0\ \mu$C）在 AB 的中垂線上，與 AB 的中點 M 相距 0.40 m，如下圖所示。P 所受的合力是多少？' + EZ,
    r'Two point charges A and B, each $+3.0\ \mu$C, are fixed 0.60 m apart. Point charge P ($+1.0\ \mu$C) is on the perpendicular bisector of AB, 0.40 m from the midpoint M of AB, as shown. What is the resultant force on P? ' + EE,
    (r'%s N，沿 MP 方向（背離 M）' % sf(fr), r'%s N, along MP (away from M)' % sf(fr)),
    [(r'%s N，沿 MP 方向（背離 M）' % sf(2 * f1), r'%s N, along MP (away from M)' % sf(2 * f1)),
     (r'%s N，沿 MP 方向（背離 M）' % sf(2 * f1 * 0.6), r'%s N, along MP (away from M)' % sf(2 * f1 * 0.6)),
     ('0', '0')],
    r'AP = BP $=\sqrt{0.30^2+0.40^2}=0.50$ m，每力 $F=%s=%s$ N。平行 AB 的分量抵消，沿 MP 的分量相加：$2F\times\dfrac{0.40}{0.50}=%s$ N。@0：兩力直接相加；@1：用了 $\dfrac{0.30}{0.50}$（取錯分量）；@2：誤以為兩力完全抵消。' % (cf(mu('3.0'), mu('1.0'), '0.50'), sf(f1), sf(fr)),
    r'AP = BP $=\sqrt{0.30^2+0.40^2}=0.50$ m, each force $F=%s=%s$ N. Components parallel to AB cancel and those along MP add: $2F\times\dfrac{0.40}{0.50}=%s$ N. @0: forces simply added; @1: $\dfrac{0.30}{0.50}$ used (wrong component); @2: forces wrongly taken to cancel completely.' % (cf(mu('3.0'), mu('1.0'), '0.50'), sf(f1), sf(fr)),
    **fig(pic(ln(-1.8, 0, 1.8, 0, 'gray'), ln(0, 0, 0, 2.4, 'gray,dashed'), ln(-1.8, 0, 0, 2.4, 'gray'), ln(1.8, 0, 0, 2.4, 'gray'), rangle(0, 0, 1, 1),
              chg(-1.8, 0, '+', None, 'A'), chg(1.8, 0, '+', None, 'B'), pnt(0, 0), r'\node[below,inner sep=3pt] at (0,0) {M};',
              chg(0, 2.4, '+', 'P'), dh(-1.8, 1.8, -1.0, '0.60 m'), dv(2.3, 0, 2.4, '0.40 m', 'right')))))

# M29 中：等腰，中垂線，異號
f1 = coul(5.0e-9, 2.0e-9, 0.050)
fr = 2 * f1 * 0.8
Q.append(mc(M, 2,
    r'點電荷 A（$+5.0$ nC）和 B（$-5.0$ nC）固定在相距 8.0 cm 的兩點。點電荷 P（$+2.0$ nC）在 AB 的中垂線上，與 AB 相距 3.0 cm，如下圖所示。P 所受的合力是多少？' + EZ,
    r'Point charges A ($+5.0$ nC) and B ($-5.0$ nC) are fixed 8.0 cm apart. Point charge P ($+2.0$ nC) is on the perpendicular bisector of AB, 3.0 cm from AB, as shown. What is the resultant force on P? ' + EE,
    (r'$%s$ N，平行於 AB，由 A 指向 B 的方向' % sci(fr), r'$%s$ N, parallel to AB, in the direction from A to B' % sci(fr)),
    [(r'$%s$ N，平行於 AB，由 B 指向 A 的方向' % sci(fr), r'$%s$ N, parallel to AB, in the direction from B to A' % sci(fr)),
     (r'$%s$ N，平行於 AB，由 A 指向 B 的方向' % sci(2 * f1 * 0.6), r'$%s$ N, parallel to AB, in the direction from A to B' % sci(2 * f1 * 0.6)),
     (r'$%s$ N，垂直於 AB，背離 AB' % sci(2 * f1 * 0.6), r'$%s$ N, perpendicular to AB, away from AB' % sci(2 * f1 * 0.6))],
    r'AP = BP $=5.0$ cm，每力 $F=%s=%s$ N。A 推 P（背離 A），B 吸 P（指向 B）：垂直 AB 的分量抵消，平行 AB 的分量都由 A 指向 B：$2F\times\dfrac{4.0}{5.0}=%s$ N。@0：方向錯誤；@1：取錯分量（$\times\dfrac{3.0}{5.0}$）；@2：當作兩個同號電荷處理。' % (cf(nc('5.0'), nc('2.0'), '0.050'), sci(f1), sci(fr)),
    r'AP = BP $=5.0$ cm, each force $F=%s=%s$ N. A repels P (away from A) and B attracts P (towards B): the components perpendicular to AB cancel and those parallel to AB both point from A to B: $2F\times\dfrac{4.0}{5.0}=%s$ N. @0: wrong direction; @1: wrong component ($\times\dfrac{3.0}{5.0}$); @2: treated as two like charges.' % (cf(nc('5.0'), nc('2.0'), '0.050'), sci(f1), sci(fr)),
    **fig(pic(ln(-2.4, 0, 2.4, 0, 'gray'), ln(0, 0, 0, 1.8, 'gray,dashed'), ln(-2.4, 0, 0, 1.8, 'gray'), ln(2.4, 0, 0, 1.8, 'gray'), rangle(0, 0, 1, 1),
              chg(-2.4, 0, '+', None, r'A ($+5.0$ nC)'), chg(2.4, 0, '-', None, r'B ($-5.0$ nC)'),
              chg(0, 1.8, '+', r'P ($+2.0$ nC)'), dh(-2.4, 2.4, -1.0, '8.0 cm'), ln(0.25, 1.8, 3.2, 1.8, 'gray!60,thin'), ln(2.65, 0, 3.2, 0, 'gray!60,thin'), dv(3.05, 0, 1.8, '3.0 cm', 'right')))))

# M30 易：已知兩垂直力求方向
ang = math.degrees(math.atan2(0.40, 0.30))
Q.append(mc(M, 1,
    r'點電荷 P 受兩個點電荷施力：A 施於 P 的力為 0.30 N，向右；B 施於 P 的力為 0.40 N，向上。P 所受合力的方向與水平（向右）所成的角是多少？',
    r'Point charge P is acted on by two point charges: the force due to A is 0.30 N to the right and the force due to B is 0.40 N upwards. What angle does the resultant force on P make with the horizontal (to the right)?',
    ('$%s^\\circ$ 向上' % sf(ang), '$%s^\\circ$ above' % sf(ang)), [('$%s^\\circ$ 向上' % sf(90 - ang), '$%s^\\circ$ above' % sf(90 - ang)), ('$%s^\\circ$ 向下' % sf(ang), '$%s^\\circ$ below' % sf(ang)), ('$45^\\circ$ 向上', '$45^\\circ$ above')],
    r'$\tan\theta=\dfrac{0.40}{0.30}$，$\theta=%s^\circ$，合力指向右上方（大小 0.50 N）。@0：用了 $\tan\theta=\dfrac{0.30}{0.40}$；@1：方向錯誤；@2：誤以為兩力相等。' % sf(ang),
    r'$\tan\theta=\dfrac{0.40}{0.30}$, $\theta=%s^\circ$, towards the upper right (magnitude 0.50 N). @0: $\tan\theta=\dfrac{0.30}{0.40}$ used; @1: wrong direction; @2: forces wrongly taken as equal.' % sf(ang)))

# M31 中：正方形中心，判斷
Q.append(mc(M, 2,
    r'四個電荷量相同的點電荷固定在正方形 ABCD 的四角（A、B、C、D 依次排列），一個點電荷 $q$ 放在正方形的中心 O。在下列哪些排列中，$q$ 所受的合力為零？\\(1) A、B、C、D 都帶正電。\\(2) A 和 B 帶正電，C 和 D 帶負電。\\(3) A 和 C 帶正電，B 和 D 帶負電。',
    r'Four point charges of equal magnitude are fixed at the corners of a square ABCD (A, B, C, D in order), and a point charge $q$ is placed at the centre O. For which of the following arrangements is the resultant force on $q$ zero?\\(1) A, B, C and D are all positive.\\(2) A and B are positive; C and D are negative.\\(3) A and C are positive; B and D are negative.',
    st('13'), [st('1'), st('23'), st('123')],
    r'對角的兩個電荷（A 與 C、B 與 D）與 O 等距，若同號，它們施於 $q$ 的力大小相等、方向相反而抵消。(1)、(3) 中對角電荷都同號，合力為零。(2) 中 A 與 C 異號，兩力同向，不能抵消。',
    r'Charges at opposite corners (A and C, B and D) are equidistant from O; if they have the same sign, their forces on $q$ are equal and opposite and cancel. In (1) and (3) opposite corners have the same sign, so the resultant is zero. In (2) A and C have opposite signs, their forces point the same way and do not cancel.'))

# M32 難：改變電荷及測試電荷
Q.append(mc(M, 3,
    r'點電荷 $+q$ 放在 P 點時，固定點電荷 A 施於它的力為 3.0 N，向右；固定點電荷 B 施於它的力為 1.0 N，向左。若把 B 的電荷改為原來的 $-3$ 倍，並把 P 處的電荷換成 $-q$，P 處電荷所受的合力是多少？',
    r'When a point charge $+q$ is placed at P, the force on it due to fixed point charge A is 3.0 N to the right and that due to fixed point charge B is 1.0 N to the left. If the charge of B is changed to $-3$ times its original value and the charge at P is replaced by $-q$, what is the resultant force on the charge at P?',
    (r'6.0 N，向左', r'6.0 N, to the left'),
    [('0', '0'), (r'6.0 N，向右', r'6.0 N, to the right'), (r'2.0 N，向左', r'2.0 N, to the left')],
    r'力 $\propto Q_\text{源}q$。A 的力：$q$ 變號，力反向，3.0 N 向左。B 的力：$(-3Q_B)(-q)=3Q_Bq$，大小變 3 倍、方向不變，3.0 N 向左。合力 $=6.0$ N，向左。@0：漏了 B 的兩次變號互相抵消；@1：方向錯誤；@2：只考慮 $q$ 變號。',
    r'Force $\propto Q_\text{source}q$. Force due to A: $q$ changes sign, so it reverses: 3.0 N to the left. Force due to B: $(-3Q_B)(-q)=3Q_Bq$, three times as large, same direction: 3.0 N to the left. Resultant $=6.0$ N to the left. @0: the two sign changes for B not combined correctly; @1: wrong direction; @2: only the change of $q$ considered.'))

# M33 中：單位換算
f1 = coul(2.0e-6, 1.5e-6, 0.15)
fr = math.sqrt(2) * f1
Q.append(mc(M, 2,
    r'點電荷 P（$+1.5\ \mu$C）位於一個正方形的一角，兩個 $+2.0\ \mu$C 點電荷固定在與 P 相鄰的兩角，正方形邊長 15 cm。P 所受合力的大小是多少？' + EZ,
    r'Point charge P ($+1.5\ \mu$C) is at one corner of a square of side 15 cm, and two point charges of $+2.0\ \mu$C are fixed at the two corners adjacent to P. What is the magnitude of the resultant force on P? ' + EE,
    '%s N' % sf(fr), ['%s N' % sf(2 * f1), r'$%s$ N' % sci(fr * 1e-4), r'$%s$ N' % sci(fr * 1e12)],
    r'每力 $F=%s=%s$ N，兩力互相垂直，合力 $=\sqrt{2}F=%s$ N。@0：兩力直接相加；@1：距離用 15 代入（cm 未換成 m）；@2：$\mu$C 未換成 C。' % (cf(mu('2.0'), mu('1.5'), '0.15'), sf(f1), sf(fr)),
    r'Each force $F=%s=%s$ N; the forces are perpendicular, so the resultant $=\sqrt{2}F=%s$ N. @0: forces simply added; @1: distance substituted as 15 (cm not converted to m); @2: $\mu$C not converted to C.' % (cf(mu('2.0'), mu('1.5'), '0.15'), sf(f1), sf(fr))))

# =====================================================================
# MC：電場強度（17 題）
# =====================================================================

# E1 易：E = F/q，負電荷
Q.append(mc(E, 1,
    r'一個 $-3.0\ \mu$C 的點電荷放在電場中的 P 點，所受電力為 0.45 N，向左。P 點的電場強度是多少？',
    r'A point charge of $-3.0\ \mu$C placed at point P in an electric field experiences an electric force of 0.45 N to the left. What is the electric field strength at P?',
    (r'$1.5\times10^{5}$ N C$^{-1}$，向右', r'$1.5\times10^{5}$ N C$^{-1}$, to the right'),
    [(r'$1.5\times10^{5}$ N C$^{-1}$，向左', r'$1.5\times10^{5}$ N C$^{-1}$, to the left'),
     (r'$1.35\times10^{-6}$ N C$^{-1}$，向右', r'$1.35\times10^{-6}$ N C$^{-1}$, to the right'),
     (r'0.15 N C$^{-1}$，向右', r'0.15 N C$^{-1}$, to the right')],
    r'$E=\dfrac{F}{q}=\dfrac{0.45}{3.0\times10^{-6}}=1.5\times10^{5}$ N C$^{-1}$。負電荷所受電力與電場方向相反，所以電場向右。@0：漏了負電荷受力與 $E$ 反向；@1：用了 $F\times q$；@2：$\mu$C 未換成 C。',
    r'$E=\dfrac{F}{q}=\dfrac{0.45}{3.0\times10^{-6}}=1.5\times10^{5}$ N C$^{-1}$. A negative charge is pushed opposite to the field, so the field is to the right. @0: direction reversal for a negative charge missed; @1: $F\times q$ used; @2: $\mu$C not converted to C.'))

# E2 易：點電荷電場
e = efs(8.0e-9, 0.30)
Q.append(mc(E, 1,
    r'一個 $+8.0$ nC 的孤立點電荷在與它相距 30 cm 的一點產生的電場強度是多少？' + EZ,
    r'What is the electric field strength at a point 30 cm from an isolated point charge of $+8.0$ nC? ' + EE,
    r'%s N C$^{-1}$' % sf(e), [r'%s N C$^{-1}$' % sf(K * 8e-9 / 0.30), r'%s N C$^{-1}$' % sf(K * 8e-9 / 900), r'$%s$ N C$^{-1}$' % sci(e * 1e9)],
    r'$E=%s=%s$ N C$^{-1}$。@0：$r$ 未平方；@1：距離用 30 代入（cm 未換成 m）；@2：nC 未換成 C。' % (ef(nc('8.0'), '0.30'), sf(e)),
    r'$E=%s=%s$ N C$^{-1}$. @0: $r$ not squared; @1: distance substituted as 30 (cm not converted); @2: nC not converted to C.' % (ef(nc('8.0'), '0.30'), sf(e))))

# E3 易：兩負電荷中點
Q.append(mc(E, 1,
    r'兩個相同的 $-Q$ 點電荷固定在相距 $d$ 的兩點。一粒電子放在兩者連線的中點。下列哪一項正確描述中點的電場強度 $E$ 及電子所受的電力 $F$？',
    r'Two identical point charges $-Q$ are fixed a distance $d$ apart. An electron is placed at the midpoint of the line joining them. Which of the following correctly describes the electric field strength $E$ at the midpoint and the electric force $F$ on the electron?',
    (r'$E=0$，$F=0$', r'$E=0$, $F=0$'),
    [(r'$E=0$，$F\neq0$', r'$E=0$, $F\neq0$'), (r'$E\neq0$，$F=0$', r'$E\neq0$, $F=0$'), (r'$E\neq0$，$F\neq0$', r'$E\neq0$, $F\neq0$')],
    r'兩電荷在中點產生的電場大小相等、方向相反（都指向各自的電荷），合電場為零；$F=qE=0$。@0、@1：$F=qE$，$E$ 與 $F$ 必定同時為零或同時不為零；@2：誤以為兩電場同向。',
    r'The two fields at the midpoint are equal in magnitude and opposite in direction (each points towards its charge), so the net field is zero and $F=qE=0$. @0, @1: since $F=qE$, $E$ and $F$ are either both zero or both non-zero; @2: the two fields wrongly taken to be in the same direction.'))

# E4 易：+Q −Q 中點數值
e1 = efs(3.0e-9, 0.10)
Q.append(mc(E, 1,
    r'點電荷 $+3.0$ nC 和 $-3.0$ nC 固定在相距 0.20 m 的兩點。兩者連線中點的合電場是多少？' + EZ,
    r'Point charges of $+3.0$ nC and $-3.0$ nC are fixed 0.20 m apart. What is the net electric field at the midpoint of the line joining them? ' + EE,
    (r'$%s$ N C$^{-1}$，指向 $-3.0$ nC' % sci(2 * e1), r'$%s$ N C$^{-1}$, towards the $-3.0$ nC charge' % sci(2 * e1)),
    [('0', '0'), (r'$%s$ N C$^{-1}$，指向 $+3.0$ nC' % sci(2 * e1), r'$%s$ N C$^{-1}$, towards the $+3.0$ nC charge' % sci(2 * e1)),
     (r'$%s$ N C$^{-1}$，指向 $-3.0$ nC' % sci(2 * efs(3.0e-9, 0.20)), r'$%s$ N C$^{-1}$, towards the $-3.0$ nC charge' % sci(2 * efs(3.0e-9, 0.20)))],
    r'每個電荷在中點（相距 0.10 m）產生 $E=%s=%s$ N C$^{-1}$。$+3.0$ nC 的電場背離它，$-3.0$ nC 的電場指向它，兩者都指向 $-3.0$ nC，合電場 $=2E=%s$ N C$^{-1}$。@0：誤以為抵消；@1：方向錯誤；@2：距離用了 0.20 m。' % (ef(nc('3.0'), '0.10'), sf(e1), sci(2 * e1)),
    r'Each charge produces $E=%s=%s$ N C$^{-1}$ at the midpoint (0.10 m away). The field of $+3.0$ nC points away from it and that of $-3.0$ nC points towards it, so both point towards $-3.0$ nC: net field $=2E=%s$ N C$^{-1}$. @0: fields wrongly taken to cancel; @1: wrong direction; @2: 0.20 m used as the distance.' % (ef(nc('3.0'), '0.10'), sf(e1), sci(2 * e1))))

# E5 中：同一直線外側
ea, eb = efs(4.0e-9, 0.30), efs(1.0e-9, 0.20)
net = ea - eb
Q.append(mc(E, 2,
    r'點電荷 A（$+4.0$ nC）固定在 $x=0$，點電荷 B（$-1.0$ nC）固定在 $x=0.10$ m。P 點在 $x=0.30$ m，如下圖所示。P 點的合電場是多少？' + EZ,
    r'Point charge A ($+4.0$ nC) is fixed at $x=0$ and point charge B ($-1.0$ nC) is fixed at $x=0.10$ m. Point P is at $x=0.30$ m, as shown. What is the net electric field at P? ' + EE,
    (r'%s N C$^{-1}$，沿 $+x$ 方向' % sf(net), r'%s N C$^{-1}$, in the $+x$ direction' % sf(net)),
    [(r'%s N C$^{-1}$，沿 $+x$ 方向' % sf(ea + eb), r'%s N C$^{-1}$, in the $+x$ direction' % sf(ea + eb)),
     (r'%s N C$^{-1}$，沿 $-x$ 方向' % sf(net), r'%s N C$^{-1}$, in the $-x$ direction' % sf(net)),
     (r'%s N C$^{-1}$，沿 $+x$ 方向' % sf(K * 4e-9 / 0.3 - K * 1e-9 / 0.2), r'%s N C$^{-1}$, in the $+x$ direction' % sf(K * 4e-9 / 0.3 - K * 1e-9 / 0.2))],
    r'$E_A=%s=%s$ N C$^{-1}$（$+x$，背離 A）；$E_B=%s=%s$ N C$^{-1}$（$-x$，指向 B）。合電場 $=%s-%s=%s$ N C$^{-1}$，沿 $+x$。@0：兩者相加；@1：方向錯誤；@2：$r$ 未平方。' % (
        ef(nc('4.0'), '0.30'), sf(ea), ef(nc('1.0'), '0.20'), sf(eb), sf(ea), sf(eb), sf(net)),
    r'$E_A=%s=%s$ N C$^{-1}$ ($+x$, away from A); $E_B=%s=%s$ N C$^{-1}$ ($-x$, towards B). Net field $=%s-%s=%s$ N C$^{-1}$ in the $+x$ direction. @0: fields added; @1: wrong direction; @2: $r$ not squared.' % (
        ef(nc('4.0'), '0.30'), sf(ea), ef(nc('1.0'), '0.20'), sf(eb), sf(ea), sf(eb), sf(net)),
    **fig(pic(axis(-0.8, 7.0), chg(0, 0, '+', 'A', '$x=0$'), chg(2, 0, '-', 'B', '$x=0.10$ m'), pnt(6, 0, 'P'), r'\node[below,inner sep=5pt] at (6,0) {$x=0.30$ m};'))))

# E6 中：直角合電場
ea, eb = efs(6.0e-9, 0.20), efs(2.0e-9, 0.10)
er = math.hypot(ea, eb)
Q.append(mc(E, 2,
    r'點電荷 A（$-6.0$ nC）在 P 點正下方 0.20 m，點電荷 B（$+2.0$ nC）在 P 點正右方 0.10 m，如下圖所示。P 點合電場的大小是多少？' + EZ,
    r'Point charge A ($-6.0$ nC) is 0.20 m directly below point P and point charge B ($+2.0$ nC) is 0.10 m directly to the right of P, as shown. What is the magnitude of the net electric field at P? ' + EE,
    r'$%s$ N C$^{-1}$' % sci(er), [r'$%s$ N C$^{-1}$' % sci(ea + eb), r'%s N C$^{-1}$' % sf(eb - ea), r'%s N C$^{-1}$' % sf(math.hypot(K * 6e-9 / 0.2, K * 2e-9 / 0.1))],
    r'$E_A=%s=%s$ N C$^{-1}$（向下，指向 A）；$E_B=%s=%s$ N C$^{-1}$（向左，背離 B）。兩者垂直：$E=\sqrt{E_A^2+E_B^2}=%s$ N C$^{-1}$。@0：直接相加；@1：直接相減；@2：$r$ 未平方。' % (
        ef(nc('6.0'), '0.20'), sf(ea), ef(nc('2.0'), '0.10'), sf(eb), sci(er)),
    r'$E_A=%s=%s$ N C$^{-1}$ (down, towards A); $E_B=%s=%s$ N C$^{-1}$ (left, away from B). They are perpendicular: $E=\sqrt{E_A^2+E_B^2}=%s$ N C$^{-1}$. @0: added; @1: subtracted; @2: $r$ not squared.' % (
        ef(nc('6.0'), '0.20'), sf(ea), ef(nc('2.0'), '0.10'), sf(eb), sci(er)),
    **fig(pic(ln(0, 0, 0, -2.4, 'gray'), ln(0, 0, 1.2, 0, 'gray'), rangle(0, 0, 1, -1), pnt(0, 0, 'P', 'above left'),
              chg(0, -2.4, '-', None, r'A ($-6.0$ nC)'), chg(1.2, 0, '+', r'B ($+2.0$ nC)'),
              dv(-0.5, -2.4, 0, '0.20 m', 'left'), dh(0, 1.2, -0.55, '0.10 m')))))

# E7 中：等邊三角形，兩負電荷
Q.append(mc(E, 2,
    r'兩個 $-Q$ 點電荷固定在一個等邊三角形的頂點 A 和 B，C 是第三個頂點，M 是 AB 的中點。每個電荷單獨在 C 產生的電場強度為 $E$。C 點的合電場是怎樣的？',
    r'Two point charges $-Q$ are fixed at vertices A and B of an equilateral triangle. C is the third vertex and M is the midpoint of AB. The electric field strength at C due to each charge alone is $E$. What is the net electric field at C?',
    (r'$\sqrt{3}E$，由 C 指向 M', r'$\sqrt{3}E$, from C towards M'),
    [(r'$\sqrt{3}E$，由 M 指向 C 的方向', r'$\sqrt{3}E$, in the direction from M to C'),
     (r'$2E$，由 C 指向 M', r'$2E$, from C towards M'),
     (r'$E$，平行於 AB', r'$E$, parallel to AB')],
    r'兩電場分別指向 A 和 B（負電荷），各與 CM 成 $30^\circ$。平行 AB 的分量抵消，沿 CM 的分量相加：$2E\cos30^\circ=\sqrt{3}E$，由 C 指向 M。@0：當成正電荷；@1：直接相加；@2：這是一正一負電荷時的結果。',
    r'The two fields point towards A and B (negative charges), each at $30^\circ$ to CM. Components parallel to AB cancel; those along CM add: $2E\cos30^\circ=\sqrt{3}E$, from C towards M. @0: treated as positive charges; @1: simply added; @2: that is the result for one positive and one negative charge.'))

# E8 中：正方形中心
Q.append(mc(E, 2,
    r'四個電荷量相同的點電荷固定在正方形 ABCD 的四角：A 和 B 帶正電，C 和 D 帶負電，如下圖所示。O 為正方形的中心。每個電荷單獨在 O 產生的電場強度為 $E$。O 點合電場的大小是多少？',
    r'Four point charges of equal magnitude are fixed at the corners of a square ABCD: A and B are positive, C and D are negative, as shown. O is the centre of the square. The electric field strength at O due to each charge alone is $E$. What is the magnitude of the net electric field at O?',
    r'$2\sqrt{2}E$', [r'$4E$', r'$2E$', '0'],
    r'A（$+$）與 C（$-$）在 O 的電場都由 A 指向 C，合為 $2E$；B（$+$）與 D（$-$）的電場都由 B 指向 D，合為 $2E$。兩個 $2E$ 沿兩條對角線，互相垂直：$\sqrt{(2E)^2+(2E)^2}=2\sqrt{2}E$，指向 CD 邊的中點。@0：四個直接相加；@1：只計一條對角線；@2：誤以為全部抵消。',
    r'The fields of A ($+$) and C ($-$) at O both point from A to C: $2E$; those of B ($+$) and D ($-$) both point from B to D: $2E$. The two $2E$ fields lie along the diagonals, at right angles: $\sqrt{(2E)^2+(2E)^2}=2\sqrt{2}E$, towards the midpoint of side CD. @0: all four simply added; @1: only one diagonal counted; @2: fields wrongly taken to cancel.',
    **fig(pic(r'\draw[gray] (0,0) rectangle (2.4,2.4); \draw[gray,dashed] (0,0) -- (2.4,2.4) (0,2.4) -- (2.4,0);', pnt(1.2, 1.2), r'\node[right,inner sep=5pt] at (1.2,1.2) {O};',
              chg(0, 2.4, '+'), r'\node[above left,inner sep=2pt,fill=white] at (-0.15,2.6) {A};',
              chg(2.4, 2.4, '+'), r'\node[above right,inner sep=2pt,fill=white] at (2.55,2.6) {B};',
              chg(2.4, 0, '-'), r'\node[below right,inner sep=2pt,fill=white] at (2.55,-0.2) {C};',
              chg(0, 0, '-'), r'\node[below left,inner sep=2pt,fill=white] at (-0.15,-0.2) {D};'))))

# E9 中：電子在合電場中受力
Q.append(mc(E, 2,
    r'幾個固定點電荷在 P 點產生的合電場為 $3.0\times10^{4}$ N C$^{-1}$，向東。一粒電子放在 P 點時所受的電力是多少？（電子電荷 $=-1.60\times10^{-19}$ C）',
    r'The net electric field at point P due to several fixed point charges is $3.0\times10^{4}$ N C$^{-1}$ towards the east. What is the electric force on an electron placed at P? (Charge of an electron $=-1.60\times10^{-19}$ C)',
    (r'$4.8\times10^{-15}$ N，向西', r'$4.8\times10^{-15}$ N, towards the west'),
    [(r'$4.8\times10^{-15}$ N，向東', r'$4.8\times10^{-15}$ N, towards the east'),
     (r'$1.9\times10^{23}$ N，向西', r'$1.9\times10^{23}$ N, towards the west'),
     (r'$5.3\times10^{-24}$ N，向西', r'$5.3\times10^{-24}$ N, towards the west')],
    r'$F=qE=(1.60\times10^{-19})(3.0\times10^{4})=4.8\times10^{-15}$ N。電子帶負電，受力與 $E$ 相反，向西。@0：方向錯誤；@1：用了 $\dfrac{E}{q}$；@2：用了 $\dfrac{q}{E}$。',
    r'$F=qE=(1.60\times10^{-19})(3.0\times10^{4})=4.8\times10^{-15}$ N. The electron is negative, so the force is opposite to $E$: towards the west. @0: wrong direction; @1: $\dfrac{E}{q}$ used; @2: $\dfrac{q}{E}$ used.'))

# E10 難：由合電場反求電荷
ea = efs(2.0e-9, 0.10)
qb = -4.0e-9
eb = efs(qb, 0.20)
en = ea + eb
en_s = float(sci(en, 3).split('\\')[0]) * 1e3
eb2 = en_s - ea
qmag = eb2 * 0.04 / K
Q.append(mc(E, 3,
    r'點電荷 A（$+2.0$ nC）在 P 點左方 0.10 m，點電荷 B 在 P 點右方 0.20 m，A、P、B 在同一直線上。P 點的合電場為 $%s$ N C$^{-1}$，向右。B 的電荷是多少？' % sci(en) + EZ,
    r'Point charge A ($+2.0$ nC) is 0.10 m to the left of point P and point charge B is 0.20 m to the right of P, with A, P and B on a straight line. The net electric field at P is $%s$ N C$^{-1}$ to the right. What is the charge of B? ' % sci(en) + EE,
    '$-%s$ nC' % sf(qmag * 1e9, 2), ['$+%s$ nC' % sf(qmag * 1e9, 2), '$-%s$ nC' % sf(eb2 * 0.20 / K * 1e9, 2), '$-%s$ nC' % sf(en_s * 0.04 / K * 1e9, 2)],
    r'$E_A=%s=%s$ N C$^{-1}$，向右（背離 A）。B 產生的電場 $=%s-%s=%s$ N C$^{-1}$，向右，即在 P 點指向 B，所以 B 帶負電。$|Q_B|=E_B(4\pi\varepsilon_0)(0.20)^2=%s$ C。@0：符號錯誤；@1：$r$ 未平方；@2：用了合電場而不是 $E_B$。' % (
        ef(nc('2.0'), '0.10'), sf(ea), sci(en), sf(ea), sf(eb2), sci(qmag, 2)),
    r'$E_A=%s=%s$ N C$^{-1}$ to the right (away from A). Field due to B $=%s-%s=%s$ N C$^{-1}$ to the right, i.e. towards B at P, so B is negative. $|Q_B|=E_B(4\pi\varepsilon_0)(0.20)^2=%s$ C. @0: wrong sign; @1: $r$ not squared; @2: the net field used instead of $E_B$.' % (
        ef(nc('2.0'), '0.10'), sf(ea), sci(en), sf(ea), sf(eb2), sci(qmag, 2))))
assert sf(qmag * 1e9, 2) == '4.0'

# E11 難：直角，大小及方向
ea, eb = efs(3.0e-9, 0.30), efs(4.0e-9, 0.20)
er = math.hypot(ea, eb)
ang = math.degrees(math.atan2(eb, ea))
Q.append(mc(E, 3,
    r'點電荷 A（$+3.0$ nC）在 P 點正左方 0.30 m，點電荷 B（$+4.0$ nC）在 P 點正下方 0.20 m。下列哪一項正確描述 P 點的合電場？' + EZ,
    r'Point charge A ($+3.0$ nC) is 0.30 m directly to the left of point P and point charge B ($+4.0$ nC) is 0.20 m directly below P. Which of the following correctly describes the net electric field at P? ' + EE,
    (r'%s N C$^{-1}$，指向右上方，與水平成 $%s^\circ$' % (sf(er), sf(ang)), r'%s N C$^{-1}$, towards the upper right, at $%s^\circ$ to the horizontal' % (sf(er), sf(ang))),
    [(r'%s N C$^{-1}$，指向右上方，與水平成 $%s^\circ$' % (sf(er), sf(90 - ang)), r'%s N C$^{-1}$, towards the upper right, at $%s^\circ$ to the horizontal' % (sf(er), sf(90 - ang))),
     (r'%s N C$^{-1}$，指向右上方，與水平成 $%s^\circ$' % (sf(ea + eb), sf(ang)), r'%s N C$^{-1}$, towards the upper right, at $%s^\circ$ to the horizontal' % (sf(ea + eb), sf(ang))),
     (r'%s N C$^{-1}$，指向左下方，與水平成 $%s^\circ$' % (sf(er), sf(ang)), r'%s N C$^{-1}$, towards the lower left, at $%s^\circ$ to the horizontal' % (sf(er), sf(ang)))],
    r'$E_A=%s=%s$ N C$^{-1}$（向右）；$E_B=%s=%s$ N C$^{-1}$（向上）。$E=\sqrt{E_A^2+E_B^2}=%s$ N C$^{-1}$；$\tan\theta=\dfrac{E_B}{E_A}$，$\theta=%s^\circ$。@0：角度與鉛垂線混淆；@1：大小直接相加；@2：方向弄反（正電荷的電場背離電荷）。' % (
        ef(nc('3.0'), '0.30'), sf(ea), ef(nc('4.0'), '0.20'), sf(eb), sf(er), sf(ang)),
    r'$E_A=%s=%s$ N C$^{-1}$ (right); $E_B=%s=%s$ N C$^{-1}$ (up). $E=\sqrt{E_A^2+E_B^2}=%s$ N C$^{-1}$; $\tan\theta=\dfrac{E_B}{E_A}$, $\theta=%s^\circ$. @0: angle measured from the vertical; @1: magnitudes added; @2: direction reversed (the field of a positive charge points away from it).' % (
        ef(nc('3.0'), '0.30'), sf(ea), ef(nc('4.0'), '0.20'), sf(eb), sf(er), sf(ang))))

# E12 易：負電荷附近，判斷
Q.append(mc(E, 1,
    r'P 點在一個孤立的點電荷 $-Q$ 附近。下列哪些陳述正確？\\(1) P 點的電場指向 $-Q$。\\(2) 放在 P 的正電荷受力指向 $-Q$。\\(3) 放在 P 的電子受力指向 $-Q$。',
    r'Point P is near an isolated point charge $-Q$. Which of the following statements are correct?\\(1) The electric field at P points towards $-Q$.\\(2) A positive charge placed at P experiences a force towards $-Q$.\\(3) An electron placed at P experiences a force towards $-Q$.',
    st('12'), [st('1'), st('13'), st('123')],
    r'電場方向定義為正電荷受力的方向。正電荷被 $-Q$ 吸引，所以 (1)、(2) 正確。(3) 錯：電子與 $-Q$ 同號，互相排斥，受力背離 $-Q$。',
    r'The field direction is defined as the direction of the force on a positive charge. A positive charge is attracted by $-Q$, so (1) and (2) are correct. (3) is wrong: the electron and $-Q$ are like charges and repel, so the force is away from $-Q$.'))

# E13 中：兩同號電荷在同一直線，不同距離
Q.append(mc(E, 2,
    r'點電荷 $+Q$ 在 P 點左方，相距 $r$，它在 P 點產生的電場強度為 $E$。另一個 $+Q$ 點電荷放在 P 點右方，與 P 相距 $2r$，三者在同一直線上。P 點的合電場是多少？',
    r'A point charge $+Q$ is a distance $r$ to the left of point P and produces an electric field of strength $E$ at P. Another point charge $+Q$ is placed a distance $2r$ to the right of P, all three on a straight line. What is the net electric field at P?',
    (r'$\frac{3}{4}E$，向右', r'$\frac{3}{4}E$, to the right'),
    [(r'$\frac{5}{4}E$，向右', r'$\frac{5}{4}E$, to the right'),
     (r'$\frac{1}{2}E$，向右', r'$\frac{1}{2}E$, to the right'),
     (r'$\frac{3}{4}E$，向左', r'$\frac{3}{4}E$, to the left')],
    r'左邊電荷的電場背離它，向右，大小 $E$；右邊電荷距離 $2r$，電場向左，大小 $\dfrac{E}{4}$。合電場 $=\dfrac{3}{4}E$，向右。@0：兩者相加；@1：$r$ 未平方；@2：方向錯誤。',
    r'The field of the left charge points away from it, to the right, magnitude $E$; the right charge is $2r$ away and gives $\dfrac{E}{4}$ to the left. Net field $=\dfrac{3}{4}E$ to the right. @0: added; @1: $r$ not squared; @2: wrong direction.'))

# E14 中：正方形少一個電荷
Q.append(mc(E, 2,
    r'四個相同的 $+Q$ 點電荷原本固定在正方形 ABCD 的四角，O 為正方形的中心。每個電荷單獨在 O 產生的電場強度為 $E$。現把 A 處的電荷移走，O 點的合電場是怎樣的？',
    r'Four identical point charges $+Q$ are originally fixed at the corners of a square ABCD, and O is the centre of the square. The electric field strength at O due to each charge alone is $E$. The charge at A is now removed. What is the net electric field at O?',
    (r'$E$，由 O 指向 A', r'$E$, from O towards A'),
    [(r'$E$，由 A 指向 O 的方向', r'$E$, in the direction from A to O'),
     (r'$3E$，由 O 指向 A', r'$3E$, from O towards A'),
     ('0', '0')],
    r'B 與 D 的電場互相抵消；只剩 C 的電場，背離 C，即沿 CA 方向由 O 指向 A，大小 $E$。（也可想成：四個電荷時合電場為零，移走 A 等於加上一個 $-Q$ 的電場，指向 A。）@0：方向弄反；@1：把三個電場直接相加；@2：誤以為仍然對稱。',
    r'The fields of B and D cancel; only the field of C remains, pointing away from C, i.e. from O towards A, magnitude $E$. (Alternatively: with four charges the net field is zero, so removing A is like adding the field of $-Q$ at A, which points towards A.) @0: direction reversed; @1: three fields simply added; @2: the arrangement wrongly taken as still symmetrical.'))

# E15 難：三電荷同一直線，外側一點
e1, e2, e3 = efs(2.0e-9, 0.60), efs(6.0e-9, 0.40), efs(2.0e-9, 0.20)
net = e2 - e1 - e3
r1, r2, r3 = K * 2e-9 / 0.6, K * 6e-9 / 0.4, K * 2e-9 / 0.2
Q.append(mc(E, 3,
    r'三個點電荷固定在 $x$ 軸上：$-2.0$ nC 在 $x=0$，$+6.0$ nC 在 $x=0.20$ m，$-2.0$ nC 在 $x=0.40$ m，如下圖所示。P 點在 $x=0.60$ m。P 點的合電場是多少？' + EZ,
    r'Three point charges are fixed on the $x$-axis: $-2.0$ nC at $x=0$, $+6.0$ nC at $x=0.20$ m and $-2.0$ nC at $x=0.40$ m, as shown. Point P is at $x=0.60$ m. What is the net electric field at P? ' + EE,
    (r'%s N C$^{-1}$，沿 $-x$ 方向' % sf(-net), r'%s N C$^{-1}$, in the $-x$ direction' % sf(-net)),
    [(r'%s N C$^{-1}$，沿 $+x$ 方向' % sf(-net), r'%s N C$^{-1}$, in the $+x$ direction' % sf(-net)),
     (r'%s N C$^{-1}$，沿 $+x$ 方向' % sf(e1 + e2 + e3), r'%s N C$^{-1}$, in the $+x$ direction' % sf(e1 + e2 + e3)),
     (r'%s N C$^{-1}$，沿 $+x$ 方向' % sf(r2 - r1 - r3), r'%s N C$^{-1}$, in the $+x$ direction' % sf(r2 - r1 - r3))],
    r'取 $+x$ 為正：$x=0$ 的 $-2.0$ nC：$-%s$；$+6.0$ nC：$+%s$；$x=0.40$ m 的 $-2.0$ nC：$-%s$（單位 N C$^{-1}$）。合電場 $=%s$ N C$^{-1}$，即 %s N C$^{-1}$ 沿 $-x$。@0：方向錯誤；@1：把大小全部相加；@2：$r$ 未平方。' % (
        sf(e1), sf(e2), sf(e3), sf(net), sf(-net)),
    r'Taking $+x$ as positive: $-2.0$ nC at $x=0$: $-%s$; $+6.0$ nC: $+%s$; $-2.0$ nC at $x=0.40$ m: $-%s$ (in N C$^{-1}$). Net field $=%s$ N C$^{-1}$, i.e. %s N C$^{-1}$ in the $-x$ direction. @0: wrong direction; @1: all magnitudes added; @2: $r$ not squared.' % (
        sf(e1), sf(e2), sf(e3), sf(net), sf(-net)),
    **fig(pic(axis(-0.6, 7.0), chg(0, 0, '-', '$-2.0$ nC', '$0$'), chg(2, 0, '+', '$+6.0$ nC', '0.20 m'), chg(4, 0, '-', '$-2.0$ nC', '0.40 m'),
              pnt(6, 0, 'P'), r'\node[below,inner sep=5pt] at (6,0) {0.60 m};'))))
assert net < 0

# E16 中：電子與質子在同一點
Q.append(mc(E, 2,
    r'一粒電子和一粒質子先後放在某電場中的同一點 P。下列哪些陳述正確？\\(1) 兩者所受電力的大小相同。\\(2) 兩者所受電力的方向相反。\\(3) 兩者因電力而產生的加速度大小相同。',
    r'An electron and a proton are placed in turn at the same point P in an electric field. Which of the following statements are correct?\\(1) The electric forces on them have the same magnitude.\\(2) The electric forces on them are in opposite directions.\\(3) The accelerations due to the electric forces have the same magnitude.',
    st('12'), [st('1'), st('2'), st('123')],
    r'$F=qE$：兩者電荷量大小相同而符號相反，所以 (1)、(2) 正確。(3) 錯：$a=\dfrac{F}{m}$，電子質量遠小於質子，電子的加速度大得多。',
    r'$F=qE$: their charges are equal in magnitude and opposite in sign, so (1) and (2) are correct. (3) is wrong: $a=\dfrac{F}{m}$ and the electron’s mass is much smaller, so its acceleration is much larger.'))

# E17 中：由兩力求電場
Q.append(mc(E, 2,
    r'一個 $+2.0$ nC 的點電荷放在 P 點。點電荷 A 施於它的力為 $4.0\times10^{-4}$ N，向東；點電荷 B 施於它的力為 $3.0\times10^{-4}$ N，向北。A 和 B 在 P 點產生的合電場強度是多少？',
    r'A point charge of $+2.0$ nC is placed at point P. The force on it due to point charge A is $4.0\times10^{-4}$ N towards the east and that due to point charge B is $3.0\times10^{-4}$ N towards the north. What is the strength of the net electric field at P due to A and B?',
    r'$2.5\times10^{5}$ N C$^{-1}$', [r'$3.5\times10^{5}$ N C$^{-1}$', r'$1.0\times10^{-12}$ N C$^{-1}$', r'$5.0\times10^{-4}$ N C$^{-1}$'],
    r'合力 $=\sqrt{(4.0\times10^{-4})^2+(3.0\times10^{-4})^2}=5.0\times10^{-4}$ N；$E=\dfrac{F}{q}=\dfrac{5.0\times10^{-4}}{2.0\times10^{-9}}=2.5\times10^{5}$ N C$^{-1}$。@0：兩力直接相加；@1：用了 $F\times q$；@2：漏了除以 $q$（把合力當作電場強度）。',
    r'Resultant force $=\sqrt{(4.0\times10^{-4})^2+(3.0\times10^{-4})^2}=5.0\times10^{-4}$ N; $E=\dfrac{F}{q}=\dfrac{5.0\times10^{-4}}{2.0\times10^{-9}}=2.5\times10^{5}$ N C$^{-1}$. @0: forces simply added; @1: $F\times q$ used; @2: not divided by $q$ (force taken as field strength).'))

# =====================================================================
# SQ：多個電荷的合力（20 題）
# =====================================================================

# SQ1 易
fa, fb = coul(2.0e-6, 1.0e-6, 0.50), coul(3.0e-6, 1.0e-6, 0.20)
Q.append(sq(M, 1,
    r'三個點電荷 A（$+2.0\ \mu$C）、B（$+3.0\ \mu$C）和 C（$-1.0\ \mu$C）固定在一條直線上，如下圖所示。' + EZ,
    r'Three point charges A ($+2.0\ \mu$C), B ($+3.0\ \mu$C) and C ($-1.0\ \mu$C) are fixed on a straight line, as shown. ' + EE,
    [P(2, 3, r'求 A 施於 C 的力的大小，並說明其方向。', r'Find the magnitude of the force on C due to A and state its direction.',
       r'$F_A=%s$ \quad 1M\\$=%s$ N，向左（指向 A） \quad 1A' % (cf(mu('2.0'), mu('1.0'), '0.50'), sf(fa)),
       r'$F_A=%s$ \quad 1M\\$=%s$ N, to the left (towards A) \quad 1A' % (cf(mu('2.0'), mu('1.0'), '0.50'), sf(fa)), '1M+1A'),
     P(1, 2, r'求 B 施於 C 的力的大小。', r'Find the magnitude of the force on C due to B.',
       r'$F_B=%s=%s$ N（向左） \quad 1A' % (cf(mu('3.0'), mu('1.0'), '0.20'), sf(fb)),
       r'$F_B=%s=%s$ N (to the left) \quad 1A' % (cf(mu('3.0'), mu('1.0'), '0.20'), sf(fb)), '1A'),
     P(2, 3, r'求 C 所受的合力。', r'Find the resultant force on C.',
       r'兩力都向左，合力 $=%s+%s$ \quad 1M\\$=%s$ N，向左 \quad 1A' % (sf(fa), sf(fb), sf(fa + fb)),
       r'Both forces are to the left: resultant $=%s+%s$ \quad 1M\\$=%s$ N to the left \quad 1A' % (sf(fa), sf(fb), sf(fa + fb)), '1M+1A')],
    **fig(pic(ln(0, 0, 5, 0, 'gray'), chg(0, 0, '+', 'A', r'$+2.0\ \mu$C'), chg(3, 0, '+', 'B', r'$+3.0\ \mu$C'), chg(5, 0, '-', 'C', r'$-1.0\ \mu$C'),
              dh(0, 3, -1.0, '0.30 m'), dh(3, 5, -1.0, '0.20 m')))))

# SQ2 易
fa, fb = coul(4.0e-6, 1.0e-6, 0.20), coul(3.0e-6, 1.0e-6, 0.30)
fr = math.hypot(fa, fb)
Q.append(sq(M, 1,
    r'點電荷 P（$+1.0\ \mu$C）的正上方 0.20 m 處有點電荷 A（$+4.0\ \mu$C），正右方 0.30 m 處有點電荷 B（$-3.0\ \mu$C），如下圖所示。' + EZ,
    r'A point charge A ($+4.0\ \mu$C) is 0.20 m directly above a point charge P ($+1.0\ \mu$C), and a point charge B ($-3.0\ \mu$C) is 0.30 m directly to the right of P, as shown. ' + EE,
    [P(2, 2, r'說明 A 和 B 各自施於 P 的力的方向。', r'State the direction of the force on P due to each of A and B.',
       r'A 施於 P 的力：向下（同性相斥） \quad 1A\\B 施於 P 的力：向右（異性相吸） \quad 1A',
       r'Force due to A: downwards (like charges repel) \quad 1A\\Force due to B: to the right (unlike charges attract) \quad 1A', '1A+1A'),
     P(2, 3, r'求這兩個力的大小。', r'Find the magnitudes of these two forces.',
       r'$F_A=%s=%s$ N \quad 1A\\$F_B=%s=%s$ N \quad 1A' % (cf(mu('4.0'), mu('1.0'), '0.20'), sf(fa), cf(mu('3.0'), mu('1.0'), '0.30'), sf(fb)),
       r'$F_A=%s=%s$ N \quad 1A\\$F_B=%s=%s$ N \quad 1A' % (cf(mu('4.0'), mu('1.0'), '0.20'), sf(fa), cf(mu('3.0'), mu('1.0'), '0.30'), sf(fb)), '1A+1A'),
     P(2, 3, r'求 P 所受合力的大小。', r'Find the magnitude of the resultant force on P.',
       r'$F=\sqrt{%s^2+%s^2}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(fa), sf(fb), sf(fr)),
       r'$F=\sqrt{%s^2+%s^2}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(fa), sf(fb), sf(fr)), '1M+1A')],
    **fig(pic(ln(0, 0, 0, 1.6, 'gray'), ln(0, 0, 2.4, 0, 'gray'), rangle(0, 0, 1, 1),
              chg(0, 0, '+', None, r'P ($+1.0\ \mu$C)'), chg(0, 1.6, '+', r'A ($+4.0\ \mu$C)'), chg(2.4, 0, '-', None, r'B ($-3.0\ \mu$C)'),
              dv(-0.5, 0, 1.6, '0.20 m', 'left'), dh(0, 2.4, 0.5, '0.30 m', 'above')))))

# SQ3 中：平衡位置
Q.append(sq(M, 2,
    r'點電荷 $+1.0\ \mu$C 固定在 $x=0$，點電荷 $+4.0\ \mu$C 固定在 $x=0.90$ m。一顆帶電的小珠子穿在一根沿 $x$ 軸放置的光滑絕緣棒上，可沿棒自由滑動。',
    r'A point charge of $+1.0\ \mu$C is fixed at $x=0$ and a point charge of $+4.0\ \mu$C is fixed at $x=0.90$ m. A small charged bead is threaded on a smooth insulating rod along the $x$-axis and can slide freely along it.',
    [P(2, 3, r'解釋為何珠子只可能在兩個固定電荷之間的某點保持靜止。', r'Explain why the bead can stay at rest only at a point between the two fixed charges.',
       r'在兩電荷之間，兩力方向相反，可以互相抵消 \quad 1\\在兩電荷外側，兩力方向相同，合力不可能為零 \quad 1',
       r'Between the charges the two forces are in opposite directions and can cancel \quad 1\\Outside the charges the two forces are in the same direction, so the resultant cannot be zero \quad 1', '1+1'),
     P(2, 3, r'求該點的位置。', r'Find the position of this point.',
       r'$\dfrac{1.0}{x^2}=\dfrac{4.0}{(0.90-x)^2}$ \quad 1M\\$0.90-x=2x$，$x=0.30$ m \quad 1A',
       r'$\dfrac{1.0}{x^2}=\dfrac{4.0}{(0.90-x)^2}$ \quad 1M\\$0.90-x=2x$, $x=0.30$ m \quad 1A', '1M+1A'),
     P(2, 3, r'一名學生說：「若珠子帶負電，平衡位置會改變。」你是否同意？解釋你的答案。', r'A student says, ‘If the bead is negatively charged, the equilibrium position will change.’ Do you agree? Explain your answer.',
       r'不同意 \quad 1\\兩力都與珠子的電荷成正比，改變珠子的電荷（大小或正負）只會令兩力同時按比例改變或同時反向，在 $x=0.30$ m 仍互相抵消 \quad 1',
       r'Disagree \quad 1\\Both forces are proportional to the bead’s charge; changing its magnitude or sign scales or reverses both forces together, so they still cancel at $x=0.30$ m \quad 1', '1+1')]))

# SQ4 中：正方形三角
F1 = coul(4.0e-9, 1.0e-9, 0.050)
F2 = coul(2.0e-9, 1.0e-9, 0.050 * math.sqrt(2))
fac = math.sqrt(2) * F1
net = fac - F2
Q.append(sq(M, 2,
    r'點電荷固定在邊長 5.0 cm 的正方形 ABCD 的三個角：A（$+4.0$ nC）、B（$-2.0$ nC）、C（$+4.0$ nC）。一個 $+1.0$ nC 的點電荷放在第四個角 D，如下圖所示。' + EZ,
    r'Point charges are fixed at three corners of a square ABCD of side 5.0 cm: A ($+4.0$ nC), B ($-2.0$ nC) and C ($+4.0$ nC). A point charge of $+1.0$ nC is placed at the fourth corner D, as shown. ' + EE,
    [P(2, 3, r'求 A 施於 D 處電荷的力的大小。', r'Find the magnitude of the force on the charge at D due to A.',
       r'$F_A=%s$ \quad 1M\\$=%s$ N \quad 1A' % (cf(nc('4.0'), nc('1.0'), '0.050'), sci(F1)),
       r'$F_A=%s$ \quad 1M\\$=%s$ N \quad 1A' % (cf(nc('4.0'), nc('1.0'), '0.050'), sci(F1)), '1M+1A'),
     P(2, 3, r'求 A 和 C 施於 D 處電荷的力的合力，並說明其方向。', r'Find the resultant of the forces on the charge at D due to A and C, and state its direction.',
       r'$F_C=F_A$，兩力互相垂直：合力 $=\sqrt{2}F_A=%s$ N \quad 1A\\方向沿對角線 BD，背離 B \quad 1A' % sci(fac),
       r'$F_C=F_A$ and the two forces are perpendicular: resultant $=\sqrt{2}F_A=%s$ N \quad 1A\\Direction: along the diagonal BD, away from B \quad 1A' % sci(fac), '1A+1A'),
     P(3, 4, r'求 D 處電荷所受的合力。', r'Find the resultant force on the charge at D.',
       r'BD $=\sqrt{2}\times0.050$ m，$F_B=%s=%s$ N，指向 B \quad 1M+1A\\合力 $=%s-%s=%s$ N，沿 BD 背離 B \quad 1A' % (cf(nc('2.0'), nc('1.0'), r'\sqrt{2}\times0.050'), sci(F2), sci(fac), sci(F2), sci(net)),
       r'BD $=\sqrt{2}\times0.050$ m, $F_B=%s=%s$ N towards B \quad 1M+1A\\Resultant $=%s-%s=%s$ N along BD away from B \quad 1A' % (cf(nc('2.0'), nc('1.0'), r'\sqrt{2}\times0.050'), sci(F2), sci(fac), sci(F2), sci(net)), '1M+1A+1A')],
    **fig(pic(r'\draw[gray] (0,0) rectangle (2.4,2.4); \draw[gray,dashed] (0,0) -- (2.4,2.4);',
              chg(0, 2.4, '+'), r'\node[above left,inner sep=2pt,fill=white] at (-0.15,2.6) {A ($+4.0$ nC)};',
              chg(2.4, 2.4, '-'), r'\node[above right,inner sep=2pt,fill=white] at (2.55,2.6) {B ($-2.0$ nC)};',
              chg(2.4, 0, '+'), r'\node[below right,inner sep=2pt,fill=white] at (2.55,-0.2) {C ($+4.0$ nC)};',
              chg(0, 0, '+'), r'\node[below left,inner sep=2pt,fill=white] at (-0.15,-0.2) {D ($+1.0$ nC)};',
              dh(0, 2.4, -0.85, '5.0 cm')))))

# SQ5 難：等邊三角形
F1 = coul(2.0e-6, 2.0e-6, 0.20)
Q.append(sq(M, 3,
    r'三個點電荷固定在邊長 0.20 m 的等邊三角形 ABC 的三個頂點：A 和 B 各帶 $+2.0\ \mu$C，C 帶 $-2.0\ \mu$C，如下圖所示。M 為 AB 的中點。' + EZ,
    r'Three point charges are fixed at the vertices of an equilateral triangle ABC of side 0.20 m: A and B each carry $+2.0\ \mu$C and C carries $-2.0\ \mu$C, as shown. M is the midpoint of AB. ' + EE,
    [P(3, 4, r'求 C 處電荷所受的合力的大小及方向。', r'Find the magnitude and direction of the resultant force on the charge at C.',
       r'每對電荷之間的力 $F=%s=%s$ N \quad 1M\\平行 AB 的分量抵消，合力 $=2F\cos30^\circ=%s$ N \quad 1A\\方向由 C 指向 M \quad 1A' % (cf(mu('2.0'), mu('2.0'), '0.20'), sf(F1), sf(math.sqrt(3) * F1)),
       r'Force between each pair $F=%s=%s$ N \quad 1M\\Components parallel to AB cancel: resultant $=2F\cos30^\circ=%s$ N \quad 1A\\Direction: from C towards M \quad 1A' % (cf(mu('2.0'), mu('2.0'), '0.20'), sf(F1), sf(math.sqrt(3) * F1)), '1M+1A+1A'),
     P(3, 4, r'求 A 處電荷所受的合力的大小及方向。', r'Find the magnitude and direction of the resultant force on the charge at A.',
       r'B 推 A，沿 BA 方向（背離 B），大小 $F$；C 吸 A，沿 AC 方向，大小 $F$ \quad 1M\\兩力夾角 $120^\circ$，合力大小 $=F=%s$ N \quad 1A\\方向平行於 BC，由 B 指向 C 的方向 \quad 1A' % sf(F1),
       r'B repels A along BA (away from B) with $F$; C attracts A along AC with $F$ \quad 1M\\The forces are $120^\circ$ apart, so the resultant $=F=%s$ N \quad 1A\\Direction: parallel to BC, in the direction from B to C \quad 1A' % sf(F1), '1M+1A+1A'),
     P(2, 3, r'不用計算，說明三個電荷所受合力的向量和是多少，並解釋。', r'Without calculation, state the vector sum of the resultant forces on the three charges and explain.',
       r'零 \quad 1\\每對電荷之間的力大小相等、方向相反（牛頓第三定律），全部相加時兩兩抵消 \quad 1',
       r'Zero \quad 1\\The forces between each pair are equal and opposite (Newton’s third law), so they cancel in pairs when all are added \quad 1', '1+1')],
    **fig(pic(r'\draw[gray] (0,0) -- (2.8,0) -- (1.4,2.425) -- cycle; \draw[gray,dashed] (1.4,0) -- (1.4,2.425);',
              chg(0, 0, '+', None, r'A ($+2.0\ \mu$C)'), chg(2.8, 0, '+', None, r'B ($+2.0\ \mu$C)'), chg(1.4, 2.425, '-', r'C ($-2.0\ \mu$C)'),
              pnt(1.4, 0), r'\node[below,inner sep=3pt] at (1.4,0) {M};'))))

# SQ6 難：方格，分量
fa = coul(3.0e-9, 2.0e-9, 0.030)
fb = coul(5.0e-9, 2.0e-9, 0.050)
nx, ny = fb * 0.8, -fa + fb * 0.6
fr = math.hypot(nx, ny)
ang = math.degrees(math.atan2(-ny, nx))
Q.append(sq(M, 3,
    r'下圖中，方格每小格邊長 1.0 cm。點電荷 A（$+3.0$ nC）和 B（$-5.0$ nC）固定在圖示位置，點電荷 P（$+2.0$ nC）放在圖示位置。' + EZ,
    r'In the figure, each small square of the grid has sides of 1.0 cm. Point charges A ($+3.0$ nC) and B ($-5.0$ nC) are fixed at the positions shown, and point charge P ($+2.0$ nC) is placed as shown. ' + EE,
    [P(1, 2, r'求 P 與 B 的距離。', r'Find the distance between P and B.',
       r'PB $=\sqrt{4.0^2+3.0^2}=5.0$ cm \quad 1A', r'PB $=\sqrt{4.0^2+3.0^2}=5.0$ cm \quad 1A', '1A'),
     P(2, 3, r'求 A 和 B 各自施於 P 的力的大小。', r'Find the magnitudes of the forces on P due to A and due to B.',
       r'$F_A=%s=%s$ N（向下） \quad 1A\\$F_B=%s=%s$ N（指向 B） \quad 1A' % (cf(nc('3.0'), nc('2.0'), '0.030'), sci(fa), cf(nc('5.0'), nc('2.0'), '0.050'), sci(fb)),
       r'$F_A=%s=%s$ N (downwards) \quad 1A\\$F_B=%s=%s$ N (towards B) \quad 1A' % (cf(nc('3.0'), nc('2.0'), '0.030'), sci(fa), cf(nc('5.0'), nc('2.0'), '0.050'), sci(fb)), '1A+1A'),
     P(3, 5, r'求 P 所受合力的大小。', r'Find the magnitude of the resultant force on P.',
       r'$F_B$ 的分量：向右 $F_B\times\dfrac{4}{5}=%s$ N，向上 $F_B\times\dfrac{3}{5}=%s$ N \quad 1M\\合力分量：向右 $%s$ N，向下 $%s-%s=%s$ N \quad 1M\\$F=%s$ N \quad 1A' % (
           sci(nx), sci(fb * 0.6), sci(nx), sci(fa), sci(fb * 0.6), sci(-ny), sci(fr)),
       r'Components of $F_B$: $F_B\times\dfrac{4}{5}=%s$ N to the right and $F_B\times\dfrac{3}{5}=%s$ N upwards \quad 1M\\Resultant components: $%s$ N to the right, $%s-%s=%s$ N downwards \quad 1M\\$F=%s$ N \quad 1A' % (
           sci(nx), sci(fb * 0.6), sci(nx), sci(fa), sci(fb * 0.6), sci(-ny), sci(fr)), '1M+1M+1A'),
     P(1, 2, r'求合力與水平所成的角。', r'Find the angle between the resultant force and the horizontal.',
       r'$\tan\theta=\dfrac{%s}{%s}$，$\theta=%s^\circ$（指向右下方） \quad 1A' % (sci(-ny), sci(nx), sf(ang)),
       r'$\tan\theta=\dfrac{%s}{%s}$, $\theta=%s^\circ$ (towards the lower right) \quad 1A' % (sci(-ny), sci(nx), sf(ang)), '1A')],
    **fig(pic(grid(-0.75, -0.75, 6, 5, 0.75), chg(0, 0, '+', None, None, r=0.17), r'\node[below left,inner sep=2pt,fill=white] at (-0.1,-0.1) {P};',
              chg(0, 2.25, '+', None, None, r=0.17), r'\node[above left,inner sep=2pt,fill=white] at (-0.1,2.35) {A};',
              chg(3.0, 2.25, '-', None, None, r=0.17), r'\node[above right,inner sep=2pt,fill=white] at (3.1,2.35) {B};'))))

# SQ7 易：符號
Q.append(sq(M, 1,
    r'點電荷 $+Q$ 固定在 A，點電荷 $+4Q$ 固定在 B，AB $=3d$。一個點電荷 $+q$ 放在 AB 上的 C 點，AC $=d$，如下圖所示。設 $F_0=\dfrac{Qq}{4\pi\varepsilon_0 d^2}$。',
    r'A point charge $+Q$ is fixed at A and a point charge $+4Q$ is fixed at B, with AB $=3d$. A point charge $+q$ is placed at C on AB with AC $=d$, as shown. Let $F_0=\dfrac{Qq}{4\pi\varepsilon_0 d^2}$.',
    [P(2, 3, r'證明 $+q$ 在 C 點所受的合力為零。', r'Show that the resultant force on $+q$ at C is zero.',
       r'A 施力 $=F_0$，向右 \quad 1\\B 施力 $=\dfrac{4Qq}{4\pi\varepsilon_0(2d)^2}=F_0$，向左，兩力抵消 \quad 1',
       r'Force due to A $=F_0$ to the right \quad 1\\Force due to B $=\dfrac{4Qq}{4\pi\varepsilon_0(2d)^2}=F_0$ to the left, so they cancel \quad 1', '1+1'),
     P(3, 4, r'把 $+q$ 移到 AB 的中點。以 $F_0$ 表示 $+q$ 所受的合力，並說明其方向。', r'$+q$ is moved to the midpoint of AB. Express the resultant force on $+q$ in terms of $F_0$ and state its direction.',
       r'與 A、B 各相距 $1.5d$：A 施力 $=\dfrac{F_0}{2.25}$（向右），B 施力 $=\dfrac{4F_0}{2.25}$（向左） \quad 1M\\合力 $=\dfrac{3F_0}{2.25}=\dfrac{4}{3}F_0$ \quad 1A\\向左（指向 A） \quad 1A',
       r'Each is $1.5d$ away: force due to A $=\dfrac{F_0}{2.25}$ (right), due to B $=\dfrac{4F_0}{2.25}$ (left) \quad 1M\\Resultant $=\dfrac{3F_0}{2.25}=\dfrac{4}{3}F_0$ \quad 1A\\To the left (towards A) \quad 1A', '1M+1A+1A')],
    **fig(pic(ln(0, 0, 6, 0, 'gray'), chg(0, 0, '+', 'A', '$+Q$'), chg(2, 0, '+', 'C', '$+q$'), chg(6, 0, '+', 'B', '$+4Q$'),
              dh(0, 2, -0.9, '$d$'), dh(2, 6, -0.9, '$2d$')))))

# SQ8 中
fa, fb = coul(6.0e-9, 2.0e-9, 0.040), coul(3.0e-9, 2.0e-9, 0.030)
Q.append(sq(M, 2,
    r'點電荷 A（$+6.0$ nC）、C（$+2.0$ nC）和 B（$+3.0$ nC）分別固定在 $x$ 軸上 $x=0$、$x=4.0$ cm 和 $x=7.0$ cm。' + EZ,
    r'Point charges A ($+6.0$ nC), C ($+2.0$ nC) and B ($+3.0$ nC) are fixed on the $x$-axis at $x=0$, $x=4.0$ cm and $x=7.0$ cm respectively. ' + EE,
    [P(2, 3, r'求 A 和 B 各自施於 C 的力的大小及方向。', r'Find the magnitude and direction of the force on C due to each of A and B.',
       r'$F_A=%s=%s$ N，沿 $+x$ \quad 1A\\$F_B=%s=%s$ N，沿 $-x$ \quad 1A' % (cf(nc('6.0'), nc('2.0'), '0.040'), sci(fa), cf(nc('3.0'), nc('2.0'), '0.030'), sci(fb)),
       r'$F_A=%s=%s$ N in the $+x$ direction \quad 1A\\$F_B=%s=%s$ N in the $-x$ direction \quad 1A' % (cf(nc('6.0'), nc('2.0'), '0.040'), sci(fa), cf(nc('3.0'), nc('2.0'), '0.030'), sci(fb)), '1A+1A'),
     P(2, 2, r'求 C 所受的合力。', r'Find the resultant force on C.',
       r'合力 $=%s-%s$ \quad 1M\\$=%s$ N，沿 $+x$ \quad 1A' % (sci(fa), sci(fb), sci(fa - fb)),
       r'Resultant $=%s-%s$ \quad 1M\\$=%s$ N in the $+x$ direction \quad 1A' % (sci(fa), sci(fb), sci(fa - fb)), '1M+1A'),
     P(2, 3, r'若把 B 換成一個 $-3.0$ nC 的點電荷（位置不變），C 所受的合力會變成多少？解釋為何合力比 (b) 的大得多。', r'If B is replaced by a point charge of $-3.0$ nC at the same position, what will the resultant force on C become? Explain why it is much larger than that in (b).',
       r'合力 $=%s+%s=%s$ N，沿 $+x$ \quad 1A\\B 改為吸引 C，兩力同向（都沿 $+x$），所以要相加而不是相減 \quad 1' % (sci(fa), sci(fb), sci(fa + fb)),
       r'Resultant $=%s+%s=%s$ N in the $+x$ direction \quad 1A\\B now attracts C, so both forces are in the same direction ($+x$) and add instead of subtracting \quad 1' % (sci(fa), sci(fb), sci(fa + fb)), '1A+1')]))

# SQ9 難：三電荷都平衡
Q.append(sq(M, 3,
    r'點電荷 A（$+1.0\ \mu$C）固定在 $x=0$，點電荷 B（$-4.0\ \mu$C）固定在 $x=0.20$ m。',
    r'Point charge A ($+1.0\ \mu$C) is fixed at $x=0$ and point charge B ($-4.0\ \mu$C) is fixed at $x=0.20$ m.',
    [P(3, 4, r'第三個點電荷 C 放在 $x$ 軸上某點時所受的合力為零。求該點的位置。', r'A third point charge C placed at a certain point on the $x$-axis experiences zero resultant force. Find the position of this point.',
       r'A、B 異號，該點在兩者外側，靠近電荷量較小的 A \quad 1\\設與 A 相距 $s$：$\dfrac{1.0}{s^2}=\dfrac{4.0}{(s+0.20)^2}$ \quad 1M\\$s+0.20=2s$，$s=0.20$ m，即 $x=-0.20$ m \quad 1A',
       r'A and B have opposite signs, so the point is outside them, nearer to the smaller charge A \quad 1\\Let it be $s$ from A: $\dfrac{1.0}{s^2}=\dfrac{4.0}{(s+0.20)^2}$ \quad 1M\\$s+0.20=2s$, $s=0.20$ m, i.e. $x=-0.20$ m \quad 1A', '1+1M+1A'),
     P(2, 3, r'C 放在 (a) 所求的位置。若 A 所受的合力也是零，求 C 的電荷。', r'C is placed at the position found in (a). If the resultant force on A is also zero, find the charge of C.',
       r'B 吸 A 向 $+x$，所以 C 要吸 A 向 $-x$，C 帶負電；$\dfrac{(4.0)(1.0)}{0.20^2}=\dfrac{|Q_C|(1.0)}{0.20^2}$ \quad 1M\\$Q_C=-4.0\ \mu$C \quad 1A',
       r'B attracts A in the $+x$ direction, so C must attract A in the $-x$ direction: C is negative; $\dfrac{(4.0)(1.0)}{0.20^2}=\dfrac{|Q_C|(1.0)}{0.20^2}$ \quad 1M\\$Q_C=-4.0\ \mu$C \quad 1A', '1M+1A'),
     P(2, 3, r'證明此時 B 所受的合力也是零。', r'Show that the resultant force on B is then also zero.',
       r'A 吸 B 向 $-x$：$\propto\dfrac{(1.0)(4.0)}{0.20^2}=100$；C 推 B 向 $+x$：$\propto\dfrac{(4.0)(4.0)}{0.40^2}=100$ \quad 1\\兩力大小相等、方向相反，合力為零 \quad 1',
       r'A attracts B in the $-x$ direction: $\propto\dfrac{(1.0)(4.0)}{0.20^2}=100$; C repels B in the $+x$ direction: $\propto\dfrac{(4.0)(4.0)}{0.40^2}=100$ \quad 1\\Equal and opposite, so the resultant is zero \quad 1', '1+1')]))

# SQ10 中：直角，大小及方向
fa, fb = coul(5.0e-9, 2.0e-9, 0.030), coul(5.0e-9, 2.0e-9, 0.040)
fr = math.hypot(fa, fb)
ang = math.degrees(math.atan2(fb, fa))
Q.append(sq(M, 2,
    r'點電荷 P 帶 $-2.0$ nC。點電荷 A（$+5.0$ nC）在 P 的正左方 3.0 cm，點電荷 B（$-5.0$ nC）在 P 的正上方 4.0 cm，如下圖所示。' + EZ,
    r'Point charge P carries $-2.0$ nC. Point charge A ($+5.0$ nC) is 3.0 cm directly to the left of P and point charge B ($-5.0$ nC) is 4.0 cm directly above P, as shown. ' + EE,
    [P(2, 3, r'求 A 施於 P 的力的大小，並說明其方向。', r'Find the magnitude of the force on P due to A and state its direction.',
       r'$F_A=%s=%s$ N \quad 1A\\向左（指向 A） \quad 1A' % (cf(nc('5.0'), nc('2.0'), '0.030'), sci(fa)),
       r'$F_A=%s=%s$ N \quad 1A\\To the left (towards A) \quad 1A' % (cf(nc('5.0'), nc('2.0'), '0.030'), sci(fa)), '1A+1A'),
     P(2, 3, r'求 B 施於 P 的力的大小，並說明其方向。', r'Find the magnitude of the force on P due to B and state its direction.',
       r'$F_B=%s=%s$ N \quad 1A\\向下（同性相斥，背離 B） \quad 1A' % (cf(nc('5.0'), nc('2.0'), '0.040'), sci(fb)),
       r'$F_B=%s=%s$ N \quad 1A\\Downwards (like charges repel, away from B) \quad 1A' % (cf(nc('5.0'), nc('2.0'), '0.040'), sci(fb)), '1A+1A'),
     P(3, 4, r'求 P 所受合力的大小及方向。', r'Find the magnitude and direction of the resultant force on P.',
       r'$F=\sqrt{F_A^2+F_B^2}$ \quad 1M\\$=%s$ N \quad 1A\\$\tan\theta=\dfrac{F_B}{F_A}$，指向左下方，與水平成 $%s^\circ$ \quad 1A' % (sci(fr), sf(ang)),
       r'$F=\sqrt{F_A^2+F_B^2}$ \quad 1M\\$=%s$ N \quad 1A\\$\tan\theta=\dfrac{F_B}{F_A}$: towards the lower left at $%s^\circ$ to the horizontal \quad 1A' % (sci(fr), sf(ang)), '1M+1A+1A')],
    **fig(pic(ln(-2.4, 0, 0, 0, 'gray'), ln(0, 0, 0, 3.2, 'gray'), rangle(0, 0, -1, 1),
              chg(0, 0, '-', None, r'P ($-2.0$ nC)'), chg(-2.4, 0, '+', None, r'A ($+5.0$ nC)'), chg(0, 3.2, '-', r'B ($-5.0$ nC)'),
              dh(-2.4, 0, 0.55, '3.0 cm', 'above'), dv(0.55, 0, 3.2, '4.0 cm', 'right')))))

# SQ11 易：已知兩力
fr = math.hypot(0.24, 0.10)
ang = math.degrees(math.atan2(0.10, 0.24))
Q.append(sq(M, 1,
    r'點電荷 X 附近有兩個固定點電荷 A 和 B。A 施於 X 的力為 0.24 N，向東；B 施於 X 的力為 0.10 N，向北。',
    r'Two fixed point charges A and B are near a point charge X. The force on X due to A is 0.24 N towards the east and that due to B is 0.10 N towards the north.',
    [P(2, 3, r'求 X 所受合力的大小。', r'Find the magnitude of the resultant force on X.',
       r'$F=\sqrt{0.24^2+0.10^2}$ \quad 1M\\$=%s$ N \quad 1A' % sf(fr, 2), r'$F=\sqrt{0.24^2+0.10^2}$ \quad 1M\\$=%s$ N \quad 1A' % sf(fr, 2), '1M+1A'),
     P(1, 2, r'求合力的方向。', r'Find the direction of the resultant force.',
       r'$\tan\theta=\dfrac{0.10}{0.24}$，向東偏北 $%s^\circ$ \quad 1A' % sf(ang), r'$\tan\theta=\dfrac{0.10}{0.24}$: $%s^\circ$ north of east \quad 1A' % sf(ang), '1A'),
     P(2, 2, r'若把 B 換成一個電荷量相同但符號相反的點電荷（位置不變），X 所受合力的大小及方向會怎樣？', r'If B is replaced by a point charge of the same magnitude but opposite sign at the same position, what will be the magnitude and direction of the resultant force on X?',
       r'B 的力反向，變為 0.10 N 向南；合力大小不變（%s N） \quad 1\\方向變為向東偏南 $%s^\circ$ \quad 1' % (sf(fr, 2), sf(ang)),
       r'The force due to B reverses to 0.10 N towards the south; the magnitude of the resultant is unchanged (%s N) \quad 1\\Direction becomes $%s^\circ$ south of east \quad 1' % (sf(fr, 2), sf(ang)), '1+1')]))

# SQ12 中：中垂線
f1 = coul(6.0e-9, 1.0e-9, 0.13)
fr = 2 * f1 * 5 / 13
Q.append(sq(M, 2,
    r'兩個 $+6.0$ nC 點電荷 A 和 B 固定在 $x$ 軸上 $x=-0.12$ m 和 $x=+0.12$ m。O 為原點。一個 $+1.0$ nC 的點電荷可放在 $y$ 軸上不同位置，如下圖所示。' + EZ,
    r'Two point charges A and B, each $+6.0$ nC, are fixed on the $x$-axis at $x=-0.12$ m and $x=+0.12$ m. O is the origin. A point charge of $+1.0$ nC can be placed at different positions on the $y$-axis, as shown. ' + EE,
    [P(2, 2, r'把 $+1.0$ nC 的電荷放在 O。它所受的合力是多少？解釋你的答案。', r'The $+1.0$ nC charge is placed at O. What is the resultant force on it? Explain your answer.',
       r'零 \quad 1\\A、B 與 O 等距，電荷相同，兩力大小相等、方向相反 \quad 1',
       r'Zero \quad 1\\A and B are equidistant from O with equal charges, so the two forces are equal and opposite \quad 1', '1+1'),
     P(2, 3, r'把該電荷改放在 P 點（$y=0.050$ m）。求 A 施於它的力的大小。', r'The charge is now placed at P ($y=0.050$ m). Find the magnitude of the force on it due to A.',
       r'AP $=\sqrt{0.12^2+0.050^2}=0.13$ m \quad 1A\\$F_A=%s=%s$ N \quad 1A' % (cf(nc('6.0'), nc('1.0'), '0.13'), sci(f1)),
       r'AP $=\sqrt{0.12^2+0.050^2}=0.13$ m \quad 1A\\$F_A=%s=%s$ N \quad 1A' % (cf(nc('6.0'), nc('1.0'), '0.13'), sci(f1)), '1A+1A'),
     P(2, 3, r'求電荷在 P 點所受的合力。', r'Find the resultant force on the charge at P.',
       r'合力 $=2F_A\times\dfrac{0.050}{0.13}$ \quad 1M\\$=%s$ N，沿 $+y$ 方向 \quad 1A' % sci(fr),
       r'Resultant $=2F_A\times\dfrac{0.050}{0.13}$ \quad 1M\\$=%s$ N in the $+y$ direction \quad 1A' % sci(fr), '1M+1A'),
     P(1, 2, r'解釋為何在 P 點的合力沿 $y$ 軸方向。', r'Explain why the resultant force at P is along the $y$-axis.',
       r'由對稱，A、B 施力的 $x$ 分量大小相等、方向相反而抵消，只剩 $y$ 分量 \quad 1',
       r'By symmetry, the $x$-components of the forces due to A and B are equal and opposite and cancel, leaving only $y$-components \quad 1', '1')],
    **fig(pic(r'\draw[->,thin] (-3.4,0) -- (3.6,0) node[right] {$x$}; \draw[->,thin] (0,-0.4) -- (0,2.4) node[above] {$y$};',
              ln(-2.88, 0, 0, 1.2, 'gray,dashed'), ln(2.88, 0, 0, 1.2, 'gray,dashed'),
              chg(-2.88, 0, '+', None, 'A'), chg(2.88, 0, '+', None, 'B'), r'\node[below left,inner sep=2pt,fill=white] at (0,0) {O};',
              pnt(0, 1.2), r'\node[right,inner sep=4pt] at (0,1.25) {P};',
              dh(-2.88, 0, -1.0, '0.12 m'), dh(0, 2.88, -1.0, '0.12 m'), dv(-0.4, 0, 1.2, '0.050 m', 'left')))))

# SQ13 難
f1, f2 = coul(8.0e-9, 1.0e-9, 0.15), coul(2.0e-9, 1.0e-9, 0.05)
Q.append(sq(M, 3,
    r'點電荷 $+8.0$ nC 固定在 $x=0$，點電荷 $-2.0$ nC 固定在 $x=0.10$ m。' + EZ,
    r'A point charge of $+8.0$ nC is fixed at $x=0$ and a point charge of $-2.0$ nC is fixed at $x=0.10$ m. ' + EE,
    [P(3, 4, r'求一個 $+1.0$ nC 的點電荷在 $x=0.15$ m 時所受的合力。', r'Find the resultant force on a point charge of $+1.0$ nC at $x=0.15$ m.',
       r'$+8.0$ nC 施力：$%s=%s$ N，沿 $+x$ \quad 1M\\$-2.0$ nC 施力：$%s=%s$ N，沿 $-x$ \quad 1A\\合力 $=%s$ N，沿 $-x$ \quad 1A' % (
           cf(nc('8.0'), nc('1.0'), '0.15'), sci(f1), cf(nc('2.0'), nc('1.0'), '0.050'), sci(f2), sci(f2 - f1)),
       r'Force due to $+8.0$ nC: $%s=%s$ N in the $+x$ direction \quad 1M\\Force due to $-2.0$ nC: $%s=%s$ N in the $-x$ direction \quad 1A\\Resultant $=%s$ N in the $-x$ direction \quad 1A' % (
           cf(nc('8.0'), nc('1.0'), '0.15'), sci(f1), cf(nc('2.0'), nc('1.0'), '0.050'), sci(f2), sci(f2 - f1)), '1M+1A+1A'),
     P(2, 3, r'求 $x$ 軸上（無限遠除外）$+1.0$ nC 的電荷所受合力為零的位置。', r'Find the position on the $x$-axis (other than infinity) where the resultant force on the $+1.0$ nC charge is zero.',
       r'該點在 $-2.0$ nC 的外側，設與它相距 $s$：$\dfrac{8.0}{(s+0.10)^2}=\dfrac{2.0}{s^2}$ \quad 1M\\$s+0.10=2s$，$s=0.10$ m，即 $x=0.20$ m \quad 1A',
       r'The point is beyond the $-2.0$ nC charge; let it be $s$ from it: $\dfrac{8.0}{(s+0.10)^2}=\dfrac{2.0}{s^2}$ \quad 1M\\$s+0.10=2s$, $s=0.10$ m, i.e. $x=0.20$ m \quad 1A', '1M+1A'),
     P(2, 3, r'說明 $+1.0$ nC 的電荷在 $x=0.30$ m 時所受合力的方向，並解釋。', r'State the direction of the resultant force on the $+1.0$ nC charge at $x=0.30$ m and explain.',
       r'沿 $+x$ 方向 \quad 1\\越過 $x=0.20$ m 後，與兩電荷的距離比例趨近 1，電荷量較大的 $+8.0$ nC 的斥力較大（$\dfrac{8.0}{0.30^2}>\dfrac{2.0}{0.20^2}$） \quad 1',
       r'In the $+x$ direction \quad 1\\Beyond $x=0.20$ m the ratio of the distances approaches 1, so the repulsion by the larger charge $+8.0$ nC dominates ($\dfrac{8.0}{0.30^2}>\dfrac{2.0}{0.20^2}$) \quad 1', '1+1')]))

# SQ14 中
fa, fb = coul(2.0e-6, 1.0e-6, 0.10), coul(2.0e-6, 1.0e-6, 0.20)
Q.append(sq(M, 2,
    r'點電荷 A（$+2.0\ \mu$C）固定在 $x=0$，點電荷 B（$+2.0\ \mu$C）固定在 $x=0.30$ m。一個 $+1.0\ \mu$C 的點電荷 C 放在 $x=0.10$ m。' + EZ,
    r'Point charge A ($+2.0\ \mu$C) is fixed at $x=0$ and point charge B ($+2.0\ \mu$C) is fixed at $x=0.30$ m. A point charge C of $+1.0\ \mu$C is placed at $x=0.10$ m. ' + EE,
    [P(3, 4, r'求 C 所受的合力。', r'Find the resultant force on C.',
       r'$F_A=%s=%s$ N，沿 $+x$ \quad 1M\\$F_B=%s=%s$ N，沿 $-x$ \quad 1A\\合力 $=%s$ N，沿 $+x$ \quad 1A' % (cf(mu('2.0'), mu('1.0'), '0.10'), sf(fa), cf(mu('2.0'), mu('1.0'), '0.20'), sf(fb), sf(fa - fb)),
       r'$F_A=%s=%s$ N in the $+x$ direction \quad 1M\\$F_B=%s=%s$ N in the $-x$ direction \quad 1A\\Resultant $=%s$ N in the $+x$ direction \quad 1A' % (cf(mu('2.0'), mu('1.0'), '0.10'), sf(fa), cf(mu('2.0'), mu('1.0'), '0.20'), sf(fb), sf(fa - fb)), '1M+1A+1A'),
     P(2, 2, r'預測把 C 移到 $x=0.15$ m 時它所受的合力，並解釋。', r'Predict the resultant force on C when it is moved to $x=0.15$ m, and explain.',
       r'零 \quad 1\\$x=0.15$ m 是 AB 的中點，A、B 電荷相同，兩力大小相等、方向相反 \quad 1',
       r'Zero \quad 1\\$x=0.15$ m is the midpoint of AB; A and B have equal charges, so the forces are equal and opposite \quad 1', '1+1'),
     P(2, 3, r'C 放回 $x=0.10$ m。把 B 換成另一個點電荷（位置不變），令 C 所受的合力為零。求該點電荷的電荷。', r'C is returned to $x=0.10$ m. B is replaced by another point charge at the same position so that the resultant force on C is zero. Find the charge of this point charge.',
       r'$\dfrac{2.0}{0.10^2}=\dfrac{Q_B}{0.20^2}$ \quad 1M\\$Q_B=+8.0\ \mu$C \quad 1A',
       r'$\dfrac{2.0}{0.10^2}=\dfrac{Q_B}{0.20^2}$ \quad 1M\\$Q_B=+8.0\ \mu$C \quad 1A', '1M+1A')]))

# SQ15 易：方格符號
Q.append(sq(M, 1,
    r'下圖中，方格每小格邊長為 $s$。點電荷 A（$+Q$）和 B（$+4Q$）固定在圖示位置，點電荷 $+q$ 放在 P。',
    r'In the figure, each small square of the grid has sides of length $s$. Point charges A ($+Q$) and B ($+4Q$) are fixed at the positions shown, and a point charge $+q$ is placed at P.',
    [P(2, 3, r'證明 A 和 B 施於 $+q$ 的力大小相等。', r'Show that the forces on $+q$ due to A and B have equal magnitudes.',
       r'$F_A=\dfrac{Qq}{4\pi\varepsilon_0(2s)^2}=\dfrac{Qq}{16\pi\varepsilon_0 s^2}$ \quad 1\\$F_B=\dfrac{4Qq}{4\pi\varepsilon_0(4s)^2}=\dfrac{Qq}{16\pi\varepsilon_0 s^2}=F_A$ \quad 1',
       r'$F_A=\dfrac{Qq}{4\pi\varepsilon_0(2s)^2}=\dfrac{Qq}{16\pi\varepsilon_0 s^2}$ \quad 1\\$F_B=\dfrac{4Qq}{4\pi\varepsilon_0(4s)^2}=\dfrac{Qq}{16\pi\varepsilon_0 s^2}=F_A$ \quad 1', '1+1'),
     P(1, 2, r'說明 $+q$ 所受合力的方向。', r'State the direction of the resultant force on $+q$.',
       r'指向左下方，與水平成 $45^\circ$ \quad 1', r'Towards the lower left, at $45^\circ$ to the horizontal \quad 1', '1'),
     P(1, 2, r'以 $F_A$ 表示 $+q$ 所受合力的大小。', r'Express the magnitude of the resultant force on $+q$ in terms of $F_A$.',
       r'$\sqrt{2}F_A$ \quad 1A', r'$\sqrt{2}F_A$ \quad 1A', '1A')],
    **fig(pic(grid(-0.7, -0.7, 6, 4, 0.7), chg(0, 0, '+', None, None, r=0.17), r'\node[below left,inner sep=2pt,fill=white] at (-0.1,-0.1) {P};',
              chg(0, 1.4, '+', None, None, r=0.17), r'\node[above left,inner sep=2pt,fill=white] at (-0.1,1.5) {A ($+Q$)};',
              chg(2.8, 0, '+', None, None, r=0.17), r'\node[below right,inner sep=2pt,fill=white] at (2.9,-0.1) {B ($+4Q$)};',
              r'\draw[{Stealth[length=1.4mm]}-{Stealth[length=1.4mm]},thin] (3.8,1.4) -- (3.8,2.1) node[midway,right,inner sep=2pt,fill=white] {$s$};'))))

# SQ16 中：電子天秤實驗
g = 9.81
fy, fz = 1.20e-3 * g, 0.50e-3 * g
tbl_zh = (r'\begin{tikzpicture}[font=\small]\draw (0,0) rectangle (8.6,-1.95); \draw (0,-0.65) -- (8.6,-0.65) (0,-1.3) -- (8.6,-1.3) (5.4,0) -- (5.4,-1.95);'
          r'\node at (2.7,-0.325) {放置情況}; \node at (7.0,-0.325) {讀數的改變};'
          r'\node at (2.7,-0.975) {只有 Y（在 X 正上方 4.0 cm）}; \node at (7.0,-0.975) {增加 1.20 g};'
          r'\node at (2.7,-1.625) {只有 Z（在 X 正上方 6.0 cm）}; \node at (7.0,-1.625) {減少 0.50 g};\end{tikzpicture}')
tbl_en = (r'\begin{tikzpicture}[font=\small]\draw (0,0) rectangle (9.4,-1.95); \draw (0,-0.65) -- (9.4,-0.65) (0,-1.3) -- (9.4,-1.3) (6.4,0) -- (6.4,-1.95);'
          r'\node at (3.2,-0.325) {Arrangement}; \node at (7.9,-0.325) {Change in reading};'
          r'\node at (3.2,-0.975) {Y only (4.0 cm directly above X)}; \node at (7.9,-0.975) {increases by 1.20 g};'
          r'\node at (3.2,-1.625) {Z only (6.0 cm directly above X)}; \node at (7.9,-1.625) {decreases by 0.50 g};\end{tikzpicture}')
Q.append(sq(M, 2,
    r'帶正電的小金屬球 X 固定在一個絕緣支架上，放在電子天秤上，天秤讀數先調為零。用絕緣柄分別把帶電小球 Y 和 Z 拿到 X 的正上方，記錄天秤讀數的改變，結果如下表所示。（$g=9.81$ m s$^{-2}$）',
    r'A small positively charged metal sphere X is fixed on an insulating stand placed on an electronic balance, and the balance is set to read zero. Charged spheres Y and Z are held directly above X in turn using insulating handles, and the changes in the balance reading are recorded as shown in the table. ($g=9.81$ m s$^{-2}$)',
    [P(2, 3, r'Y 帶正電還是負電？解釋為何 Y 在 X 上方時天秤讀數增加。', r'Is Y positively or negatively charged? Explain why the balance reading increases when Y is above X.',
       r'正電 \quad 1\\Y 推 X 向下（同性相斥），X 及支架壓天秤的力增加，所以讀數增加 \quad 1',
       r'Positive \quad 1\\Y repels X downwards (like charges repel), so X and the stand press harder on the balance and the reading increases \quad 1', '1+1'),
     P(2, 3, r'求 Y 和 Z 各自施於 X 的電力的大小。', r'Find the magnitude of the electric force on X due to each of Y and Z.',
       r'$F_Y=(1.20\times10^{-3})(9.81)=%s$ N \quad 1A\\$F_Z=(0.50\times10^{-3})(9.81)=%s$ N \quad 1A' % (sci(fy), sci(fz)),
       r'$F_Y=(1.20\times10^{-3})(9.81)=%s$ N \quad 1A\\$F_Z=(0.50\times10^{-3})(9.81)=%s$ N \quad 1A' % (sci(fy), sci(fz)), '1A+1A'),
     P(2, 3, r'現把 Y 和 Z 同時放在各自原來的位置（電荷不變），即 Y 在 X 正上方 4.0 cm、Z 在 X 正上方 6.0 cm（Z 在 Y 正上方 2.0 cm，三球在同一鉛垂線上）。預測天秤讀數的改變，並解釋。', r'Y and Z are now held at their original positions at the same time (charges unchanged), i.e. Y 4.0 cm and Z 6.0 cm directly above X (Z is 2.0 cm directly above Y, and the three spheres are on the same vertical line). Predict the change in the balance reading and explain.',
       r'讀數增加 $1.20-0.50=0.70$ g \quad 1\\每對電荷之間的力不受第三個電荷影響，X 所受的合力是兩力的向量和（向下 $F_Y$、向上 $F_Z$） \quad 1',
       r'The reading increases by $1.20-0.50=0.70$ g \quad 1\\The force between each pair is not affected by the third charge; the resultant force on X is the vector sum of the two forces ($F_Y$ down, $F_Z$ up) \quad 1', '1+1')],
    fig_zh=tbl_zh, fig_en=tbl_en))

# SQ17 易：兩種排列
fig17 = pic(r'\node at (-1.2,0) {(i)};', ln(0, 0, 4, 0, 'gray'), chg(0, 0, '+', '$+Q$'), chg(2, 0, '+', '$+q$'), chg(4, 0, '+', '$+Q$'),
            dh(0, 2, -0.6, '$d$'), dh(2, 4, -0.6, '$d$'),
            r'\node at (-1.2,-2.0) {(ii)};', ln(0, -2.0, 4, -2.0, 'gray'), chg(0, -2.0, '+', '$+Q$'), chg(2, -2.0, '+', '$+q$'), chg(4, -2.0, '-', '$-Q$'),
            dh(0, 2, -2.6, '$d$'), dh(2, 4, -2.6, '$d$'))
Q.append(sq(M, 1,
    r'下圖顯示三個點電荷在同一直線上的兩種排列 (i) 和 (ii)。在兩種排列中，$+q$ 都在兩個電荷的中間。設 $F=\dfrac{Qq}{4\pi\varepsilon_0 d^2}$。',
    r'The figure shows two arrangements (i) and (ii) of three point charges on a straight line. In both, $+q$ is midway between the other two charges. Let $F=\dfrac{Qq}{4\pi\varepsilon_0 d^2}$.',
    [P(2, 3, r'求排列 (i) 中 $+q$ 所受的合力，並解釋。', r'Find the resultant force on $+q$ in arrangement (i) and explain.',
       r'零 \quad 1\\兩個 $+Q$ 推 $+q$ 的力大小都是 $F$，方向相反 \quad 1',
       r'Zero \quad 1\\The two $+Q$ charges repel $+q$ with forces of magnitude $F$ in opposite directions \quad 1', '1+1'),
     P(2, 3, r'以 $F$ 表示排列 (ii) 中 $+q$ 所受合力的大小，並說明其方向。', r'Express the magnitude of the resultant force on $+q$ in arrangement (ii) in terms of $F$ and state its direction.',
       r'$+Q$ 推 $+q$ 向右，$-Q$ 吸 $+q$ 向右，合力 $=2F$ \quad 1A\\向右（指向 $-Q$） \quad 1A',
       r'$+Q$ repels $+q$ to the right and $-Q$ attracts it to the right: resultant $=2F$ \quad 1A\\To the right (towards $-Q$) \quad 1A', '1A+1A')],
    fig=fig17))

# SQ18 難：分量
fb = coul(3.0e-6, 2.0e-6, 0.30)
fa = coul(3.0e-6, 2.0e-6, 0.50)
nx, ny = fa * 0.8, fa * 0.6 - fb
fr = math.hypot(nx, ny)
ang = math.degrees(math.atan2(-ny, nx))
Q.append(sq(M, 3,
    r'點電荷 A（$+3.0\ \mu$C）和 B（$-3.0\ \mu$C）固定在相距 0.40 m 的兩點。點電荷 C（$+2.0\ \mu$C）固定在 B 的正上方 0.30 m，如下圖所示。' + EZ,
    r'Point charges A ($+3.0\ \mu$C) and B ($-3.0\ \mu$C) are fixed 0.40 m apart. Point charge C ($+2.0\ \mu$C) is fixed 0.30 m directly above B, as shown. ' + EE,
    [P(2, 3, r'求 B 施於 C 的力的大小，並說明其方向。', r'Find the magnitude of the force on C due to B and state its direction.',
       r'$F_B=%s=%s$ N \quad 1A\\向下（指向 B） \quad 1A' % (cf(mu('3.0'), mu('2.0'), '0.30'), sf(fb)),
       r'$F_B=%s=%s$ N \quad 1A\\Downwards (towards B) \quad 1A' % (cf(mu('3.0'), mu('2.0'), '0.30'), sf(fb)), '1A+1A'),
     P(2, 3, r'求 A 施於 C 的力的大小。', r'Find the magnitude of the force on C due to A.',
       r'AC $=0.50$ m \quad 1A\\$F_A=%s=%s$ N（沿 AC 方向，背離 A） \quad 1A' % (cf(mu('3.0'), mu('2.0'), '0.50'), sf(fa)),
       r'AC $=0.50$ m \quad 1A\\$F_A=%s=%s$ N (along AC, away from A) \quad 1A' % (cf(mu('3.0'), mu('2.0'), '0.50'), sf(fa)), '1A+1A'),
     P(2, 4, r'求 C 所受合力的大小。', r'Find the magnitude of the resultant force on C.',
       r'水平分量 $=%s\times0.8=%s$ N（向右）；鉛垂分量 $=%s\times0.6-%s=%s$ N（即向下 %s N） \quad 1M\\$F=\sqrt{%s^2+%s^2}=%s$ N \quad 1A' % (sf(fa), sf(nx), sf(fa), sf(fb), sf(ny), sf(-ny), sf(nx), sf(-ny), sf(fr)),
       r'Horizontal component $=%s\times0.8=%s$ N (right); vertical component $=%s\times0.6-%s=%s$ N (i.e. %s N downwards) \quad 1M\\$F=\sqrt{%s^2+%s^2}=%s$ N \quad 1A' % (sf(fa), sf(nx), sf(fa), sf(fb), sf(ny), sf(-ny), sf(nx), sf(-ny), sf(fr)), '1M+1A'),
     P(1, 2, r'求合力與水平所成的角。', r'Find the angle between the resultant force and the horizontal.',
       r'$\tan\theta=\dfrac{%s}{%s}$，$\theta=%s^\circ$，指向右下方 \quad 1A' % (sf(-ny), sf(nx), sf(ang)),
       r'$\tan\theta=\dfrac{%s}{%s}$, $\theta=%s^\circ$, towards the lower right \quad 1A' % (sf(-ny), sf(nx), sf(ang)), '1A')],
    **fig(pic(ln(0, 0, 3.2, 0, 'gray'), ln(3.2, 0, 3.2, 2.4, 'gray'), ln(0, 0, 3.2, 2.4, 'gray,dashed'), rangle(3.2, 0, -1, 1),
              chg(0, 0, '+', None, r'A ($+3.0\ \mu$C)'), chg(3.2, 0, '-'), r'\node[below right,inner sep=2pt,fill=white] at (3.3,-0.1) {B ($-3.0\ \mu$C)};',
              chg(3.2, 2.4, '+', r'C ($+2.0\ \mu$C)'),
              dh(0, 3.2, -1.0, '0.40 m'), dv(3.75, 0, 2.4, '0.30 m', 'right')))))

# SQ19 中：定性
fig19 = pic(ln(-1.0, 0, 5.8, 0, 'gray'), r'\draw[gray,dashed] (2.4,-0.3) -- (2.4,2.4);',
            chg(0, 0, '+', 'A', '$+Q$'), chg(4.8, 0, '+', 'B', '$+Q$'),
            pnt(1.2, 0), r'\node[below,inner sep=4pt] at (1.2,0) {R};', pnt(2.4, 0), r'\node[below,inner sep=4pt] at (2.4,0) {M};',
            pnt(5.6, 0), r'\node[below,inner sep=4pt] at (5.6,0) {S};', pnt(2.4, 1.8), r'\node[right,inner sep=4pt] at (2.4,1.8) {T};')
Q.append(sq(M, 2,
    r'兩個 $+Q$ 點電荷固定在 A 和 B。M 是 AB 的中點，R 在 A 與 M 之間，S 在 AB 延線上 B 的外側，T 在 AB 的中垂線上，如下圖所示。一個細小的正電荷 $+q$ 可放在不同的點上。',
    r'Two point charges $+Q$ are fixed at A and B. M is the midpoint of AB, R is between A and M, S is on AB produced beyond B, and T is on the perpendicular bisector of AB, as shown. A small positive charge $+q$ can be placed at different points.',
    [P(2, 3, r'說明 $+q$ 在 R 點所受合力的方向，並解釋。', r'State the direction of the resultant force on $+q$ at R and explain.',
       r'指向 B（向右） \quad 1\\R 較接近 A，A 的斥力（向右）大於 B 的斥力（向左） \quad 1',
       r'Towards B (to the right) \quad 1\\R is nearer to A, so the repulsion by A (to the right) is larger than that by B (to the left) \quad 1', '1+1'),
     P(2, 3, r'說明 $+q$ 在 S 點所受合力的方向，並解釋。', r'State the direction of the resultant force on $+q$ at S and explain.',
       r'向右（背離 B） \quad 1\\A 和 B 都在 S 的左方，兩個斥力都向右 \quad 1',
       r'To the right (away from B) \quad 1\\A and B are both to the left of S, so both repulsive forces are to the right \quad 1', '1+1'),
     P(2, 3, r'說明 $+q$ 在 T 點所受合力的方向，並解釋。', r'State the direction of the resultant force on $+q$ at T and explain.',
       r'沿中垂線，背離 M（向上） \quad 1\\兩力大小相等，平行 AB 的分量抵消，垂直 AB 的分量都向上 \quad 1',
       r'Along the perpendicular bisector, away from M (upwards) \quad 1\\The two forces are equal; their components parallel to AB cancel and those perpendicular to AB are both upwards \quad 1', '1+1')],
    fig=fig19))

# SQ20 中：三電荷各自的合力
fab, fac, fbc = coul(2.0e-9, 3.0e-9, 0.030), coul(2.0e-9, 1.0e-9, 0.050), coul(3.0e-9, 1.0e-9, 0.020)
nA, nB, nC = fab - fac, fbc - fab, fac - fbc
assert abs(nA + nB + nC) < 1e-18
Q.append(sq(M, 2,
    r'三個點電荷 A（$+2.0$ nC）、B（$-3.0$ nC）和 C（$+1.0$ nC）固定在一條直線上，如下圖所示。取向右為正。' + EZ,
    r'Three point charges A ($+2.0$ nC), B ($-3.0$ nC) and C ($+1.0$ nC) are fixed on a straight line, as shown. Take the direction to the right as positive. ' + EE,
    [P(2, 3, r'求 A 所受的合力。', r'Find the resultant force on A.',
       r'B 吸 A：$%s=%s$ N（$+$）；C 推 A：$%s=%s$ N（$-$） \quad 1M\\合力 $=%s$ N（向右） \quad 1A' % (cf(nc('2.0'), nc('3.0'), '0.030'), sci(fab), cf(nc('2.0'), nc('1.0'), '0.050'), sci(fac), sci(nA)),
       r'B attracts A: $%s=%s$ N ($+$); C repels A: $%s=%s$ N ($-$) \quad 1M\\Resultant $=%s$ N (to the right) \quad 1A' % (cf(nc('2.0'), nc('3.0'), '0.030'), sci(fab), cf(nc('2.0'), nc('1.0'), '0.050'), sci(fac), sci(nA)), '1M+1A'),
     P(2, 3, r'求 B 所受的合力。', r'Find the resultant force on B.',
       r'A 吸 B：$-%s$ N；C 吸 B：$%s=+%s$ N \quad 1M\\合力 $=%s$ N（向右） \quad 1A' % (sci(fab), cf(nc('3.0'), nc('1.0'), '0.020'), sci(fbc), sci(nB)),
       r'A attracts B: $-%s$ N; C attracts B: $%s=+%s$ N \quad 1M\\Resultant $=%s$ N (to the right) \quad 1A' % (sci(fab), cf(nc('3.0'), nc('1.0'), '0.020'), sci(fbc), sci(nB)), '1M+1A'),
     P(2, 3, r'求 C 所受的合力。', r'Find the resultant force on C.',
       r'A 推 C：$+%s$ N；B 吸 C：$-%s$ N \quad 1M\\合力 $=%s$ N（向左） \quad 1A' % (sci(fac), sci(fbc), sci(-nC)),
       r'A repels C: $+%s$ N; B attracts C: $-%s$ N \quad 1M\\Resultant $=%s$ N (to the left) \quad 1A' % (sci(fac), sci(fbc), sci(-nC)), '1M+1A'),
     P(2, 2, r'證明三個合力的總和為零，並用牛頓第三定律解釋。', r'Show that the sum of the three resultant forces is zero, and explain using Newton’s third law.',
       r'總和 $=(%s-%s)+(%s-%s)+(%s-%s)=0$（每個力各以正、負號出現一次；若用捨入後的合力相加，結果 $\approx0$） \quad 1\\每對電荷互相施加大小相等、方向相反的力，總和時兩兩抵消 \quad 1' % (sci(fab), sci(fac), sci(fbc), sci(fab), sci(fac), sci(fbc)),
       r'Sum $=(%s-%s)+(%s-%s)+(%s-%s)=0$ (each force appears once with each sign; adding the rounded resultants gives $\approx0$) \quad 1\\Each pair of charges exerts equal and opposite forces on each other, so they cancel in pairs in the sum \quad 1' % (sci(fab), sci(fac), sci(fbc), sci(fab), sci(fac), sci(fbc)), '1+1')],
    **fig(pic(ln(0, 0, 5, 0, 'gray'), chg(0, 0, '+', 'A', '$+2.0$ nC'), chg(3, 0, '-', 'B', '$-3.0$ nC'), chg(5, 0, '+', 'C', '$+1.0$ nC'),
              dh(0, 3, -1.0, '3.0 cm'), dh(3, 5, -1.0, '2.0 cm')))))

# =====================================================================
# SQ：電場強度（10 題）
# =====================================================================

# ESQ1 易：E = F/q
Q.append(sq(E, 1,
    r'一個 $-4.0$ nC 的點電荷放在電場中的 P 點，所受電力為 $2.0\times10^{-4}$ N，向上。',
    r'A point charge of $-4.0$ nC placed at point P in an electric field experiences an electric force of $2.0\times10^{-4}$ N upwards.',
    [P(2, 3, r'求 P 點電場強度的大小及方向。', r'Find the magnitude and direction of the electric field strength at P.',
       r'$E=\dfrac{F}{q}=\dfrac{2.0\times10^{-4}}{4.0\times10^{-9}}=5.0\times10^{4}$ N C$^{-1}$ \quad 1A\\向下（負電荷受力與電場相反） \quad 1A',
       r'$E=\dfrac{F}{q}=\dfrac{2.0\times10^{-4}}{4.0\times10^{-9}}=5.0\times10^{4}$ N C$^{-1}$ \quad 1A\\Downwards (a negative charge is pushed opposite to the field) \quad 1A', '1A+1A'),
     P(2, 3, r'把 $-4.0$ nC 的電荷移走，改放一個 $+6.0$ nC 的點電荷在 P。求它所受的電力。', r'The $-4.0$ nC charge is removed and a point charge of $+6.0$ nC is placed at P. Find the electric force on it.',
       r'$F=qE=(6.0\times10^{-9})(5.0\times10^{4})$ \quad 1M\\$=3.0\times10^{-4}$ N，向下 \quad 1A',
       r'$F=qE=(6.0\times10^{-9})(5.0\times10^{4})$ \quad 1M\\$=3.0\times10^{-4}$ N downwards \quad 1A', '1M+1A'),
     P(1, 2, r'解釋為何 P 點的電場強度不受放在 P 的電荷影響。', r'Explain why the electric field strength at P does not depend on the charge placed at P.',
       r'電場由周圍的源電荷產生；放在 P 的電荷所受的力與其電荷量成正比，$\dfrac{F}{q}$ 不變 \quad 1',
       r'The field is produced by the surrounding source charges; the force on the charge at P is proportional to its charge, so $\dfrac{F}{q}$ is unchanged \quad 1', '1')]))

# ESQ2 易：點電荷
e1 = efs(6.0e-9, 0.30)
Q.append(sq(E, 1,
    r'一個 $+6.0$ nC 的孤立點電荷 Q 固定在 O 點。' + EZ,
    r'An isolated point charge Q of $+6.0$ nC is fixed at point O. ' + EE,
    [P(2, 3, r'求與 O 相距 0.30 m 的 P 點的電場強度。', r'Find the electric field strength at point P, 0.30 m from O.',
       r'$E=%s$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % (ef(nc('6.0'), '0.30'), sf(e1)),
       r'$E=%s$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A' % (ef(nc('6.0'), '0.30'), sf(e1)), '1M+1A'),
     P(1, 2, r'說明 P 點電場的方向。', r'State the direction of the electric field at P.',
       r'沿 OP，背離 O \quad 1', r'Along OP, away from O \quad 1', '1'),
     P(2, 2, r'在 OP 延線上，哪一點的電場強度是 P 點的 $\dfrac{1}{4}$？', r'At which point on OP produced is the electric field strength $\dfrac{1}{4}$ of that at P?',
       r'$E\propto\dfrac{1}{r^2}$，$r$ 要加倍 \quad 1M\\與 O 相距 0.60 m \quad 1A',
       r'$E\propto\dfrac{1}{r^2}$, so $r$ must be doubled \quad 1M\\At 0.60 m from O \quad 1A', '1M+1A')]))

# ESQ3 中：兩電荷同一直線
ea, eb = efs(5.0e-9, 0.08), efs(3.0e-9, 0.08)
em = ea + eb
ea2, eb2 = efs(5.0e-9, 0.24), efs(3.0e-9, 0.08)
eo = eb2 - ea2
Q.append(sq(E, 2,
    r'點電荷 A（$+5.0$ nC）固定在 $x=0$，點電荷 B（$-3.0$ nC）固定在 $x=0.16$ m。M 是 AB 的中點，N 在 $x=0.24$ m，如下圖所示。' + EZe,
    r'Point charge A ($+5.0$ nC) is fixed at $x=0$ and point charge B ($-3.0$ nC) is fixed at $x=0.16$ m. M is the midpoint of AB and N is at $x=0.24$ m, as shown. ' + EEe,
    [P(3, 4, r'求 M 點的合電場。', r'Find the net electric field at M.',
       r'$E_A=%s=%s$ N C$^{-1}$，$E_B=%s=%s$ N C$^{-1}$ \quad 1M\\兩者都沿 $+x$（背離 A、指向 B） \quad 1\\$E_M=%s$ N C$^{-1}$，沿 $+x$ \quad 1A' % (ef(nc('5.0'), '0.080'), sci(ea), ef(nc('3.0'), '0.080'), sci(eb), sci(em)),
       r'$E_A=%s=%s$ N C$^{-1}$, $E_B=%s=%s$ N C$^{-1}$ \quad 1M\\Both are in the $+x$ direction (away from A, towards B) \quad 1\\$E_M=%s$ N C$^{-1}$ in the $+x$ direction \quad 1A' % (ef(nc('5.0'), '0.080'), sci(ea), ef(nc('3.0'), '0.080'), sci(eb), sci(em)), '1M+1+1A'),
     P(2, 3, r'求 N 點的合電場。', r'Find the net electric field at N.',
       r'$E_A=%s$ N C$^{-1}$（$+x$），$E_B=%s$ N C$^{-1}$（$-x$） \quad 1M\\$E_N=%s$ N C$^{-1}$，沿 $-x$ \quad 1A' % (sf(ea2), sci(eb2), sci(eo)),
       r'$E_A=%s$ N C$^{-1}$ ($+x$), $E_B=%s$ N C$^{-1}$ ($-x$) \quad 1M\\$E_N=%s$ N C$^{-1}$ in the $-x$ direction \quad 1A' % (sf(ea2), sci(eb2), sci(eo)), '1M+1A'),
     P(2, 3, r'一粒電子放在 M 點。求它所受的電力的大小及方向。', r'An electron is placed at M. Find the magnitude and direction of the electric force on it.',
       r'$F=eE=(1.60\times10^{-19})(%s)=%s$ N \quad 1A\\沿 $-x$（指向 A） \quad 1A' % (sci(em), sci(1.6e-19 * em)),
       r'$F=eE=(1.60\times10^{-19})(%s)=%s$ N \quad 1A\\In the $-x$ direction (towards A) \quad 1A' % (sci(em), sci(1.6e-19 * em)), '1A+1A')],
    **fig(pic(axis(-0.6, 6.6), chg(0, 0, '+', 'A', '$x=0$'), pnt(2, 0, 'M'), chg(4, 0, '-', 'B', '0.16 m'), pnt(6, 0, 'N'), r'\node[below,inner sep=5pt] at (6,0) {0.24 m};'))))

# ESQ4 中：直角
ea, eb = efs(3.0e-9, 0.15), efs(4.0e-9, 0.20)
er = math.hypot(ea, eb)
ang = math.degrees(math.atan2(eb, ea))
Q.append(sq(E, 2,
    r'點電荷 A（$+3.0$ nC）在 P 點正左方 0.15 m，點電荷 B（$-4.0$ nC）在 P 點正上方 0.20 m，如下圖所示。' + EZ,
    r'Point charge A ($+3.0$ nC) is 0.15 m directly to the left of point P and point charge B ($-4.0$ nC) is 0.20 m directly above P, as shown. ' + EE,
    [P(2, 3, r'求 A 和 B 各自在 P 點產生的電場強度，並說明方向。', r'Find the electric field strength at P due to each of A and B, and state the directions.',
       r'$E_A=%s=%s$ N C$^{-1}$，向右 \quad 1A\\$E_B=%s=%s$ N C$^{-1}$，向上（指向 B） \quad 1A' % (ef(nc('3.0'), '0.15'), sf(ea), ef(nc('4.0'), '0.20'), sf(eb)),
       r'$E_A=%s=%s$ N C$^{-1}$ to the right \quad 1A\\$E_B=%s=%s$ N C$^{-1}$ upwards (towards B) \quad 1A' % (ef(nc('3.0'), '0.15'), sf(ea), ef(nc('4.0'), '0.20'), sf(eb)), '1A+1A'),
     P(3, 4, r'求 P 點合電場的大小及方向。', r'Find the magnitude and direction of the net electric field at P.',
       r'$E=\sqrt{E_A^2+E_B^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A\\$\tan\theta=\dfrac{E_B}{E_A}$：指向右上方，與水平成 $%s^\circ$ \quad 1A' % (sf(er), sf(ang)),
       r'$E=\sqrt{E_A^2+E_B^2}$ \quad 1M\\$=%s$ N C$^{-1}$ \quad 1A\\$\tan\theta=\dfrac{E_B}{E_A}$: towards the upper right at $%s^\circ$ to the horizontal \quad 1A' % (sf(er), sf(ang)), '1M+1A+1A'),
     P(2, 2, r'一個 $-2.0$ nC 的點電荷放在 P。求它所受電力的大小，並說明方向。', r'A point charge of $-2.0$ nC is placed at P. Find the magnitude of the electric force on it and state its direction.',
       r'$F=qE=(2.0\times10^{-9})(%s)=%s$ N \quad 1A\\與合電場相反：指向左下方，與水平成 $%s^\circ$ \quad 1A' % (sf(er), sci(2e-9 * er), sf(ang)),
       r'$F=qE=(2.0\times10^{-9})(%s)=%s$ N \quad 1A\\Opposite to the net field: towards the lower left at $%s^\circ$ to the horizontal \quad 1A' % (sf(er), sci(2e-9 * er), sf(ang)), '1A+1A')],
    **fig(pic(ln(-2.25, 0, 0, 0, 'gray'), ln(0, 0, 0, 3.0, 'gray'), rangle(0, 0, -1, 1), pnt(0, 0), r'\node[below right,inner sep=3pt] at (0,0) {P};',
              chg(-2.25, 0, '+', None, r'A ($+3.0$ nC)'), chg(0, 3.0, '-', r'B ($-4.0$ nC)'),
              dh(-2.25, 0, -0.95, '0.15 m'), dv(0.5, 0, 3.0, '0.20 m', 'right')))))

# ESQ5 中：正方形中心
e1 = efs(2.0e-9, 0.20 / math.sqrt(2))
Q.append(sq(E, 2,
    r'四個點電荷固定在邊長 0.20 m 的正方形 ABCD 的四角：A、B 和 D 各帶 $+2.0$ nC，C 帶 $-2.0$ nC，如下圖所示。O 為正方形的中心。' + EZe,
    r'Four point charges are fixed at the corners of a square ABCD of side 0.20 m: A, B and D each carry $+2.0$ nC and C carries $-2.0$ nC, as shown. O is the centre of the square. ' + EEe,
    [P(2, 2, r'解釋為何 B 和 D 在 O 點產生的電場互相抵消。', r'Explain why the electric fields at O due to B and D cancel each other.',
       r'B 和 D 電荷相同，與 O 等距，電場大小相等 \quad 1\\兩者在 O 的電場都背離各自的電荷，沿對角線 BD 方向相反 \quad 1',
       r'B and D have equal charges and are equidistant from O, so their fields are equal in magnitude \quad 1\\Both fields point away from their charges, in opposite directions along the diagonal BD \quad 1', '1+1'),
     P(3, 4, r'求 O 點的合電場。', r'Find the net electric field at O.',
       r'AO $=\dfrac{0.20}{\sqrt{2}}$ m，每個電荷在 O 的電場 $E=\dfrac{2.0\times10^{-9}}{4\pi\varepsilon_0(0.20/\sqrt{2})^2}=%s$ N C$^{-1}$ \quad 1M\\A 與 C 的電場都由 A 指向 C \quad 1\\$E_O=2E=%s$ N C$^{-1}$，由 O 指向 C \quad 1A' % (sf(e1), sf(2 * e1)),
       r'AO $=\dfrac{0.20}{\sqrt{2}}$ m; the field of each charge at O is $E=\dfrac{2.0\times10^{-9}}{4\pi\varepsilon_0(0.20/\sqrt{2})^2}=%s$ N C$^{-1}$ \quad 1M\\The fields of A and C both point from A towards C \quad 1\\$E_O=2E=%s$ N C$^{-1}$, from O towards C \quad 1A' % (sf(e1), sf(2 * e1)), '1M+1+1A'),
     P(2, 2, r'一粒電子放在 O。求它所受的電力，並說明方向。', r'An electron is placed at O. Find the electric force on it and state its direction.',
       r'$F=(1.60\times10^{-19})(%s)=%s$ N \quad 1A\\由 O 指向 A \quad 1A' % (sf(2 * e1), sci(1.6e-19 * 2 * e1)),
       r'$F=(1.60\times10^{-19})(%s)=%s$ N \quad 1A\\From O towards A \quad 1A' % (sf(2 * e1), sci(1.6e-19 * 2 * e1)), '1A+1A')],
    **fig(pic(r'\draw[gray] (0,0) rectangle (2.4,2.4); \draw[gray,dashed] (0,0) -- (2.4,2.4) (0,2.4) -- (2.4,0);', pnt(1.2, 1.2), r'\node[right,inner sep=5pt] at (1.2,1.2) {O};',
              chg(0, 2.4, '+'), r'\node[above left,inner sep=2pt,fill=white] at (-0.15,2.6) {A ($+2.0$ nC)};',
              chg(2.4, 2.4, '+'), r'\node[above right,inner sep=2pt,fill=white] at (2.55,2.6) {B ($+2.0$ nC)};',
              chg(2.4, 0, '-'), r'\node[below right,inner sep=2pt,fill=white] at (2.55,-0.2) {C ($-2.0$ nC)};',
              chg(0, 0, '+'), r'\node[below left,inner sep=2pt,fill=white] at (-0.15,-0.2) {D ($+2.0$ nC)};',
              dh(0, 2.4, -0.85, '0.20 m')))))

# ESQ6 中：等量異號電荷的中垂線
e1 = efs(4.0e-9, 0.050)
ep = 2 * e1 * 0.6
eo = 2 * efs(4.0e-9, 0.030)
Q.append(sq(E, 2,
    r'點電荷 A（$+4.0$ nC）和 B（$-4.0$ nC）固定在相距 6.0 cm 的兩點。O 是 AB 的中點，P 在 AB 的中垂線上，OP $=4.0$ cm，如下圖所示。' + EZ,
    r'Point charges A ($+4.0$ nC) and B ($-4.0$ nC) are fixed 6.0 cm apart. O is the midpoint of AB and P is on the perpendicular bisector of AB with OP $=4.0$ cm, as shown. ' + EE,
    [P(2, 3, r'求 A 在 P 點產生的電場強度。', r'Find the electric field strength at P due to A.',
       r'AP $=\sqrt{3.0^2+4.0^2}=5.0$ cm \quad 1A\\$E_A=%s=%s$ N C$^{-1}$ \quad 1A' % (ef(nc('4.0'), '0.050'), sci(e1)),
       r'AP $=\sqrt{3.0^2+4.0^2}=5.0$ cm \quad 1A\\$E_A=%s=%s$ N C$^{-1}$ \quad 1A' % (ef(nc('4.0'), '0.050'), sci(e1)), '1A+1A'),
     P(3, 4, r'求 P 點合電場的大小及方向。', r'Find the magnitude and direction of the net electric field at P.',
       r'$E_A$ 背離 A，$E_B$ 指向 B，大小相等；垂直 AB 的分量抵消 \quad 1\\$E_P=2E_A\times\dfrac{3.0}{5.0}$ \quad 1M\\$=%s$ N C$^{-1}$，平行於 AB，由 A 指向 B 的方向 \quad 1A' % sci(ep),
       r'$E_A$ points away from A and $E_B$ towards B, with equal magnitudes; components perpendicular to AB cancel \quad 1\\$E_P=2E_A\times\dfrac{3.0}{5.0}$ \quad 1M\\$=%s$ N C$^{-1}$, parallel to AB, in the direction from A to B \quad 1A' % sci(ep), '1+1M+1A'),
     P(2, 3, r'一名學生說 O 點的電場比 P 點的強。通過計算，判斷該學生是否正確。', r'A student says that the electric field at O is stronger than that at P. By calculation, determine whether the student is correct.',
       r'$E_O=2\times%s=%s$ N C$^{-1}$ \quad 1A\\$E_O>E_P$，該學生正確 \quad 1' % (ef(nc('4.0'), '0.030'), sci(eo)),
       r'$E_O=2\times%s=%s$ N C$^{-1}$ \quad 1A\\$E_O>E_P$, so the student is correct \quad 1' % (ef(nc('4.0'), '0.030'), sci(eo)), '1A+1')],
    **fig(pic(ln(-1.8, 0, 1.8, 0, 'gray'), r'\draw[gray,dashed] (0,-0.4) -- (0,2.4);', ln(-1.8, 0, 0, 2.4, 'gray'), ln(1.8, 0, 0, 2.4, 'gray'), rangle(0, 0, 1, 1),
              chg(-1.8, 0, '+', None, r'A ($+4.0$ nC)'), chg(1.8, 0, '-', None, r'B ($-4.0$ nC)'), pnt(0, 0), r'\node[below left,inner sep=3pt] at (0,0) {O};',
              pnt(0, 2.4), r'\node[above,inner sep=4pt] at (0,2.4) {P};', dh(-1.8, 1.8, -1.05, '6.0 cm'), dv(2.4, 0, 2.4, '4.0 cm', 'right')))))

# ESQ7 難：由合電場方向反求電荷
ea, ec = efs(2.0e-9, 0.10), efs(3.0e-9, 0.30)
qb = ea * 0.20 ** 2 / K
Q.append(sq(E, 3,
    r'點電荷 A（$+2.0$ nC）在 P 點正上方 0.10 m，點電荷 C（$+3.0$ nC）在 P 點正左方 0.30 m，另一點電荷 B 在 P 點正下方 0.20 m，如下圖所示。已知 P 點的合電場是水平的。' + EZ,
    r'Point charge A ($+2.0$ nC) is 0.10 m directly above point P, point charge C ($+3.0$ nC) is 0.30 m directly to the left of P, and another point charge B is 0.20 m directly below P, as shown. The net electric field at P is known to be horizontal. ' + EE,
    [P(2, 3, r'求 A 和 C 各自在 P 點產生的電場強度，並說明方向。', r'Find the electric field strength at P due to each of A and C, and state the directions.',
       r'$E_A=%s=%s$ N C$^{-1}$，向下 \quad 1A\\$E_C=%s=%s$ N C$^{-1}$，向右 \quad 1A' % (ef(nc('2.0'), '0.10'), sf(ea), ef(nc('3.0'), '0.30'), sf(ec)),
       r'$E_A=%s=%s$ N C$^{-1}$ downwards \quad 1A\\$E_C=%s=%s$ N C$^{-1}$ to the right \quad 1A' % (ef(nc('2.0'), '0.10'), sf(ea), ef(nc('3.0'), '0.30'), sf(ec)), '1A+1A'),
     P(3, 4, r'求 B 的電荷（包括正負號）。', r'Find the charge of B (including its sign).',
       r'B 在 P 的電場要向上，大小 $=E_A=%s$ N C$^{-1}$ \quad 1\\向上即背離 B，所以 B 帶正電 \quad 1\\$Q_B=E_A(4\pi\varepsilon_0)(0.20)^2=%s$ C（$+%s$ nC） \quad 1A' % (sf(ea), sci(qb, 2), sf(qb * 1e9, 2)),
       r'The field of B at P must be upwards with magnitude $=E_A=%s$ N C$^{-1}$ \quad 1\\Upwards means away from B, so B is positive \quad 1\\$Q_B=E_A(4\pi\varepsilon_0)(0.20)^2=%s$ C ($+%s$ nC) \quad 1A' % (sf(ea), sci(qb, 2), sf(qb * 1e9, 2)), '1+1+1A'),
     P(1, 2, r'寫出 P 點合電場的大小及方向。', r'Write down the magnitude and direction of the net electric field at P.',
       r'%s N C$^{-1}$，向右 \quad 1A' % sf(ec), r'%s N C$^{-1}$ to the right \quad 1A' % sf(ec), '1A')],
    **fig(pic(ln(-2.7, 0, 0, 0, 'gray'), ln(0, 0.9, 0, -1.8, 'gray'), pnt(0, 0), r'\node[above left,inner sep=3pt] at (0,0) {P};',
              chg(0, 0.9, '+', r'A ($+2.0$ nC)'), chg(-2.7, 0, '+', None, r'C ($+3.0$ nC)'), chg(0, -1.8, '0'), r'\node[left,inner sep=6pt] at (0,-1.8) {B};',
              dv(0.6, 0, 0.9, '0.10 m', 'right'), dv(0.6, -1.8, 0, '0.20 m', 'right'), dh(-2.7, 0, -1.0, '0.30 m')))))
assert sf(qb * 1e9, 2) == '8.0'

# ESQ8 中：兩同號電荷之間不同位置
e1 = efs(2.0e-9, 0.10) - efs(2.0e-9, 0.30)
Q.append(sq(E, 2,
    r'兩個 $+2.0$ nC 點電荷分別固定在 $x=0$ 和 $x=0.40$ m。' + EZ,
    r'Two point charges of $+2.0$ nC are fixed at $x=0$ and $x=0.40$ m. ' + EE,
    [P(3, 4, r'求 $x=0.10$ m 處的合電場。', r'Find the net electric field at $x=0.10$ m.',
       r'左邊電荷：$%s=%s$ N C$^{-1}$（$+x$） \quad 1M\\右邊電荷：$%s=%s$ N C$^{-1}$（$-x$） \quad 1A\\合電場 $=%s$ N C$^{-1}$，沿 $+x$ \quad 1A' % (
           ef(nc('2.0'), '0.10'), sf(efs(2e-9, 0.10)), ef(nc('2.0'), '0.30'), sf(efs(2e-9, 0.30)), sf(e1)),
       r'Left charge: $%s=%s$ N C$^{-1}$ ($+x$) \quad 1M\\Right charge: $%s=%s$ N C$^{-1}$ ($-x$) \quad 1A\\Net field $=%s$ N C$^{-1}$ in the $+x$ direction \quad 1A' % (
           ef(nc('2.0'), '0.10'), sf(efs(2e-9, 0.10)), ef(nc('2.0'), '0.30'), sf(efs(2e-9, 0.30)), sf(e1)), '1M+1A+1A'),
     P(1, 2, r'寫出 $x=0.20$ m 處的合電場。', r'Write down the net electric field at $x=0.20$ m.',
       r'零（兩電場大小相等、方向相反） \quad 1', r'Zero (the two fields are equal and opposite) \quad 1', '1'),
     P(2, 2, r'不用再計算，寫出 $x=0.30$ m 處合電場的大小及方向，並解釋。', r'Without further calculation, write down the magnitude and direction of the net field at $x=0.30$ m and explain.',
       r'%s N C$^{-1}$，沿 $-x$ \quad 1\\$x=0.30$ m 與 $x=0.10$ m 對中點對稱，大小相同而方向相反 \quad 1' % sf(e1),
       r'%s N C$^{-1}$ in the $-x$ direction \quad 1\\$x=0.30$ m and $x=0.10$ m are symmetrical about the midpoint, so the magnitude is the same and the direction is reversed \quad 1' % sf(e1), '1+1')]))

# ESQ9 難：中垂線，塵粒
e1 = efs(8.0e-9, 0.15)
ep = 2 * e1 * 0.8
qd = 3.2e-15
Q.append(sq(E, 3,
    r'兩個 $+8.0$ nC 點電荷 A 和 B 固定在相距 0.18 m 的兩點。P 點在 AB 的中垂線上，與 AB 的中點 M 相距 0.12 m，如下圖所示。' + EZ,
    r'Two point charges A and B, each $+8.0$ nC, are fixed 0.18 m apart. Point P is on the perpendicular bisector of AB, 0.12 m from the midpoint M of AB, as shown. ' + EE,
    [P(2, 3, r'求 A 在 P 點產生的電場強度。', r'Find the electric field strength at P due to A.',
       r'AP $=\sqrt{0.090^2+0.12^2}=0.15$ m \quad 1A\\$E_A=%s=%s$ N C$^{-1}$ \quad 1A' % (ef(nc('8.0'), '0.15'), sf(e1)),
       r'AP $=\sqrt{0.090^2+0.12^2}=0.15$ m \quad 1A\\$E_A=%s=%s$ N C$^{-1}$ \quad 1A' % (ef(nc('8.0'), '0.15'), sf(e1)), '1A+1A'),
     P(1, 2, r'解釋為何 P 點的合電場沿 MP 方向。', r'Explain why the net electric field at P is along MP.',
       r'由對稱，兩電場平行 AB 的分量大小相等、方向相反而抵消 \quad 1',
       r'By symmetry, the components of the two fields parallel to AB are equal and opposite and cancel \quad 1', '1'),
     P(2, 3, r'求 P 點合電場的大小。', r'Find the magnitude of the net electric field at P.',
       r'$E_P=2E_A\times\dfrac{0.12}{0.15}$ \quad 1M\\$=%s$ N C$^{-1}$（背離 M） \quad 1A' % sci(ep),
       r'$E_P=2E_A\times\dfrac{0.12}{0.15}$ \quad 1M\\$=%s$ N C$^{-1}$ (away from M) \quad 1A' % sci(ep), '1M+1A'),
     P(2, 2, r'一粒帶 $-3.2\times10^{-15}$ C 的塵粒在 P 點。求它所受的電力的大小，並說明方向。', r'A dust particle carrying $-3.2\times10^{-15}$ C is at P. Find the magnitude of the electric force on it and state its direction.',
       r'$F=qE=(3.2\times10^{-15})(%s)=%s$ N \quad 1A\\沿 PM，指向 M \quad 1A' % (sci(ep), sci(qd * ep)),
       r'$F=qE=(3.2\times10^{-15})(%s)=%s$ N \quad 1A\\Along PM, towards M \quad 1A' % (sci(ep), sci(qd * ep)), '1A+1A')],
    **fig(pic(ln(-1.8, 0, 1.8, 0, 'gray'), r'\draw[gray,dashed] (0,-0.3) -- (0,2.4);', ln(-1.8, 0, 0, 2.4, 'gray'), ln(1.8, 0, 0, 2.4, 'gray'), rangle(0, 0, 1, 1),
              chg(-1.8, 0, '+', None, 'A'), chg(1.8, 0, '+', None, 'B'), pnt(0, 0), r'\node[below,inner sep=3pt] at (0,0) {M};',
              pnt(0, 2.4), r'\node[above,inner sep=4pt] at (0,2.4) {P};', dh(-1.8, 1.8, -1.0, '0.18 m'), dv(2.4, 0, 2.4, '0.12 m', 'right')))))

# ESQ10 中：反求電荷及抵消
qo = 4.5e3 * 0.20 ** 2 / K
qx = qo * (0.30 / 0.20) ** 2
Q.append(sq(E, 2,
    r'一個點電荷 Q 固定在 $x=0$。在 $x=0.20$ m 的 P 點，電場強度為 $4.5\times10^{3}$ N C$^{-1}$，指向 $x=0$。' + EZ,
    r'A point charge Q is fixed at $x=0$. At point P at $x=0.20$ m, the electric field strength is $4.5\times10^{3}$ N C$^{-1}$, pointing towards $x=0$. ' + EE,
    [P(3, 3, r'求 Q 的電荷（包括正負號）。', r'Find the charge of Q (including its sign).',
       r'電場指向 Q，所以 Q 帶負電 \quad 1\\$|Q|=E(4\pi\varepsilon_0)r^2=(4.5\times10^{3})(4\pi\varepsilon_0)(0.20)^2$ \quad 1M\\$Q=-%s$ C \quad 1A' % sci(qo, 2),
       r'The field points towards Q, so Q is negative \quad 1\\$|Q|=E(4\pi\varepsilon_0)r^2=(4.5\times10^{3})(4\pi\varepsilon_0)(0.20)^2$ \quad 1M\\$Q=-%s$ C \quad 1A' % sci(qo, 2), '1+1M+1A'),
     P(3, 4, r'把另一個點電荷 X 固定在 $x=0.50$ m，使 P 點的合電場變為零。求 X 的電荷（包括正負號）。', r'Another point charge X is fixed at $x=0.50$ m so that the net electric field at P becomes zero. Find the charge of X (including its sign).',
       r'X 在 P 的電場要沿 $+x$，即指向 X，所以 X 帶負電 \quad 1\\$\dfrac{|Q_X|}{0.30^2}=\dfrac{|Q|}{0.20^2}$ \quad 1M\\$Q_X=-%s$ C \quad 1A' % sci(qx, 2),
       r'The field of X at P must be in the $+x$ direction, i.e. towards X, so X is negative \quad 1\\$\dfrac{|Q_X|}{0.30^2}=\dfrac{|Q|}{0.20^2}$ \quad 1M\\$Q_X=-%s$ C \quad 1A' % sci(qx, 2), '1+1M+1A')]))
assert sci(qo, 2) == r'2.0\times10^{-8}'

# =====================================================================
# S：多個電荷的合力（13 題）
# =====================================================================

# S1 易
f1 = coul(2.0e-6, 1.0e-6, 0.20)
Q.append(s(M, 1, 2, 3,
    r'點電荷 A（$+2.0\ \mu$C）和 B（$-2.0\ \mu$C）相距 0.40 m。一個 $+1.0\ \mu$C 的點電荷放在 AB 的中點。求它所受的合力。' + EZ,
    r'Point charges A ($+2.0\ \mu$C) and B ($-2.0\ \mu$C) are 0.40 m apart. A point charge of $+1.0\ \mu$C is placed at the midpoint of AB. Find the resultant force on it. ' + EE,
    r'每力 $=%s=%s$ N，兩力都指向 B \quad 1M\\合力 $=%s$ N，指向 B \quad 1A' % (cf(mu('2.0'), mu('1.0'), '0.20'), sf(f1), sf(2 * f1)),
    r'Each force $=%s=%s$ N, both towards B \quad 1M\\Resultant $=%s$ N towards B \quad 1A' % (cf(mu('2.0'), mu('1.0'), '0.20'), sf(f1), sf(2 * f1))))

# S2 易
fr = math.hypot(0.12, 0.05)
ang = math.degrees(math.atan2(0.05, 0.12))
Q.append(s(M, 1, 3, 3,
    r'點電荷 P 受兩個點電荷施力：一力為 0.12 N，向東；另一力為 0.050 N，向南。求 P 所受合力的大小及方向。',
    r'Point charge P is acted on by two point charges: one force is 0.12 N towards the east and the other is 0.050 N towards the south. Find the magnitude and direction of the resultant force on P.',
    r'$F=\sqrt{0.12^2+0.050^2}$ \quad 1M\\$=%s$ N \quad 1A\\$\tan\theta=\dfrac{0.050}{0.12}$，向東偏南 $%s^\circ$ \quad 1A' % (sf(fr, 2), sf(ang)),
    r'$F=\sqrt{0.12^2+0.050^2}$ \quad 1M\\$=%s$ N \quad 1A\\$\tan\theta=\dfrac{0.050}{0.12}$: $%s^\circ$ south of east \quad 1A' % (sf(fr, 2), sf(ang))))

# S3 易
f1 = coul(3.0e-6, 0.50e-6, 0.30)
Q.append(s(M, 1, 2, 3,
    r'正方形邊長 0.30 m。一個 $+0.50\ \mu$C 的點電荷放在正方形的一角，兩個 $+3.0\ \mu$C 的點電荷固定在與它相鄰的兩角。求 $+0.50\ \mu$C 電荷所受合力的大小。' + EZ,
    r'A square has sides of 0.30 m. A point charge of $+0.50\ \mu$C is placed at one corner, and two point charges of $+3.0\ \mu$C are fixed at the two adjacent corners. Find the magnitude of the resultant force on the $+0.50\ \mu$C charge. ' + EE,
    r'每力 $F=%s=%s$ N \quad 1M\\兩力垂直，合力 $=\sqrt{2}F=%s$ N \quad 1A' % (cf(mu('3.0'), mu('0.50'), '0.30'), sf(f1), sf(math.sqrt(2) * f1)),
    r'Each force $F=%s=%s$ N \quad 1M\\The forces are perpendicular: resultant $=\sqrt{2}F=%s$ N \quad 1A' % (cf(mu('3.0'), mu('0.50'), '0.30'), sf(f1), sf(math.sqrt(2) * f1))))

# S4 易
Q.append(s(M, 1, 2, 3,
    r'點電荷 $+4.0$ nC 和 $+1.0$ nC 固定在相距 0.45 m 的兩點。在兩者連線上，一個帶電粒子在哪一點所受的合力為零？',
    r'Point charges of $+4.0$ nC and $+1.0$ nC are fixed 0.45 m apart. At which point on the line joining them does a charged particle experience zero resultant force?',
    r'設與 $+4.0$ nC 相距 $x$：$\dfrac{4.0}{x^2}=\dfrac{1.0}{(0.45-x)^2}$ \quad 1M\\$x=2(0.45-x)$，$x=0.30$ m（與 $+4.0$ nC 相距 0.30 m） \quad 1A',
    r'Let it be $x$ from $+4.0$ nC: $\dfrac{4.0}{x^2}=\dfrac{1.0}{(0.45-x)^2}$ \quad 1M\\$x=2(0.45-x)$, $x=0.30$ m (0.30 m from the $+4.0$ nC charge) \quad 1A'))

# S5 易
fa, fb = coul(6.0e-9, 2.0e-9, 0.10), coul(6.0e-9, 2.0e-9, 0.20)
Q.append(s(M, 1, 2, 3,
    r'兩個 $+6.0$ nC 點電荷分別固定在 $x=0$ 和 $x=0.30$ m。一個 $+2.0$ nC 點電荷放在 $x=0.10$ m。求它所受的合力。' + EZ,
    r'Two point charges of $+6.0$ nC are fixed at $x=0$ and $x=0.30$ m. A point charge of $+2.0$ nC is placed at $x=0.10$ m. Find the resultant force on it. ' + EE,
    r'$%s-%s$ \quad 1M\\$=%s$ N，沿 $+x$ \quad 1A' % (cf(nc('6.0'), nc('2.0'), '0.10'), cf(nc('6.0'), nc('2.0'), '0.20'), sci(fa - fb)),
    r'$%s-%s$ \quad 1M\\$=%s$ N in the $+x$ direction \quad 1A' % (cf(nc('6.0'), nc('2.0'), '0.10'), cf(nc('6.0'), nc('2.0'), '0.20'), sci(fa - fb))))

# S6 中
fa, fb = coul(2.0e-6, 1.0e-6, 0.10), coul(2.0e-6, 1.0e-6, 0.20)
Q.append(s(M, 2, 3, 4,
    r'點電荷 P（$-1.0\ \mu$C）的正下方 0.10 m 處有點電荷 A（$+2.0\ \mu$C），正左方 0.20 m 處有點電荷 B（$+2.0\ \mu$C）。求 P 所受合力的大小。' + EZ,
    r'A point charge A ($+2.0\ \mu$C) is 0.10 m directly below a point charge P ($-1.0\ \mu$C), and a point charge B ($+2.0\ \mu$C) is 0.20 m directly to the left of P. Find the magnitude of the resultant force on P. ' + EE,
    r'$F_A=%s=%s$ N（向下） \quad 1M\\$F_B=%s=%s$ N（向左） \quad 1A\\$F=\sqrt{F_A^2+F_B^2}=%s$ N \quad 1A' % (cf(mu('2.0'), mu('1.0'), '0.10'), sf(fa), cf(mu('2.0'), mu('1.0'), '0.20'), sf(fb), sf(math.hypot(fa, fb))),
    r'$F_A=%s=%s$ N (down) \quad 1M\\$F_B=%s=%s$ N (left) \quad 1A\\$F=\sqrt{F_A^2+F_B^2}=%s$ N \quad 1A' % (cf(mu('2.0'), mu('1.0'), '0.10'), sf(fa), cf(mu('2.0'), mu('1.0'), '0.20'), sf(fb), sf(math.hypot(fa, fb)))))

# S7 中：方格
fa, fb = coul(9.0e-9, 1.0e-9, 0.030), coul(8.0e-9, 1.0e-9, 0.040)
Q.append(s(M, 2, 3, 4,
    r'下圖中，方格每小格邊長 1.0 cm。點電荷 A（$+9.0$ nC）和 B（$+8.0$ nC）固定在圖示位置，一個 $+1.0$ nC 的點電荷放在 P。求它所受合力的大小。' + EZ,
    r'In the figure, each small square of the grid has sides of 1.0 cm. Point charges A ($+9.0$ nC) and B ($+8.0$ nC) are fixed at the positions shown, and a point charge of $+1.0$ nC is placed at P. Find the magnitude of the resultant force on it. ' + EE,
    r'$F_A=%s=%s$ N（向左） \quad 1M\\$F_B=%s=%s$ N（向下） \quad 1A\\$F=\sqrt{F_A^2+F_B^2}=%s$ N \quad 1A' % (cf(nc('9.0'), nc('1.0'), '0.030'), sci(fa), cf(nc('8.0'), nc('1.0'), '0.040'), sci(fb), sci(math.hypot(fa, fb))),
    r'$F_A=%s=%s$ N (left) \quad 1M\\$F_B=%s=%s$ N (down) \quad 1A\\$F=\sqrt{F_A^2+F_B^2}=%s$ N \quad 1A' % (cf(nc('9.0'), nc('1.0'), '0.030'), sci(fa), cf(nc('8.0'), nc('1.0'), '0.040'), sci(fb), sci(math.hypot(fa, fb))),
    **fig(pic(grid(-0.7, -0.7, 5, 6, 0.7), chg(0, 0, '+', None, None, r=0.17), r'\node[below left,inner sep=2pt,fill=white] at (-0.1,-0.1) {P};',
              chg(2.1, 0, '+', None, None, r=0.17), r'\node[below right,inner sep=2pt,fill=white] at (2.2,-0.1) {A};',
              chg(0, 2.8, '+', None, None, r=0.17), r'\node[above right,inner sep=2pt,fill=white] at (0.1,2.9) {B};'))))

# S8 中：反求
qb = 8.0 * (0.06 / 0.12) ** 2
Q.append(s(M, 2, 2, 3,
    r'點電荷 A（$+8.0$ nC）固定在 $x=0$，點電荷 B 固定在 $x=0.18$ m。一個帶正電的粒子放在 $x=0.12$ m 時所受的合力為零。求 B 的電荷。',
    r'Point charge A ($+8.0$ nC) is fixed at $x=0$ and point charge B is fixed at $x=0.18$ m. A positively charged particle placed at $x=0.12$ m experiences zero resultant force. Find the charge of B.',
    r'粒子在兩者之間，B 要與 A 同號：$\dfrac{8.0}{0.12^2}=\dfrac{Q_B}{0.060^2}$ \quad 1M\\$Q_B=+%s$ nC \quad 1A' % sf(qb, 2),
    r'The particle is between them, so B has the same sign as A: $\dfrac{8.0}{0.12^2}=\dfrac{Q_B}{0.060^2}$ \quad 1M\\$Q_B=+%s$ nC \quad 1A' % sf(qb, 2)))

# S9 中：外側
Q.append(s(M, 2, 2, 3,
    r'點電荷 $+4.0\ \mu$C 固定在 $x=0$，點電荷 $-1.0\ \mu$C 固定在 $x=0.25$ m。求 $x$ 軸上（無限遠除外）一個點電荷所受合力為零的位置。',
    r'A point charge of $+4.0\ \mu$C is fixed at $x=0$ and a point charge of $-1.0\ \mu$C is fixed at $x=0.25$ m. Find the position on the $x$-axis (other than infinity) where a point charge experiences zero resultant force.',
    r'該點在 $-1.0\ \mu$C 外側，設與它相距 $s$：$\dfrac{4.0}{(s+0.25)^2}=\dfrac{1.0}{s^2}$ \quad 1M\\$s+0.25=2s$，$s=0.25$ m，即 $x=0.50$ m \quad 1A',
    r'The point is beyond the $-1.0\ \mu$C charge; let it be $s$ from it: $\dfrac{4.0}{(s+0.25)^2}=\dfrac{1.0}{s^2}$ \quad 1M\\$s+0.25=2s$, $s=0.25$ m, i.e. $x=0.50$ m \quad 1A'))

# S10 中：中垂線，兩負電荷
f1 = coul(2.0e-9, 1.0e-9, 0.13)
fr = 2 * f1 * 12 / 13
Q.append(s(M, 2, 3, 4,
    r'兩個 $-2.0$ nC 點電荷 A 和 B 相距 0.10 m。一個 $+1.0$ nC 點電荷 P 在 AB 的中垂線上，與 AB 相距 0.12 m。求 P 所受合力的大小及方向。' + EZ,
    r'Two point charges A and B, each $-2.0$ nC, are 0.10 m apart. A point charge P of $+1.0$ nC is on the perpendicular bisector of AB, 0.12 m from AB. Find the magnitude and direction of the resultant force on P. ' + EE,
    r'AP $=\sqrt{0.050^2+0.12^2}=0.13$ m，每力 $F=%s=%s$ N \quad 1M\\合力 $=2F\times\dfrac{0.12}{0.13}=%s$ N \quad 1A\\沿中垂線指向 AB \quad 1A' % (cf(nc('2.0'), nc('1.0'), '0.13'), sci(f1), sci(fr)),
    r'AP $=\sqrt{0.050^2+0.12^2}=0.13$ m, each force $F=%s=%s$ N \quad 1M\\Resultant $=2F\times\dfrac{0.12}{0.13}=%s$ N \quad 1A\\Along the perpendicular bisector towards AB \quad 1A' % (cf(nc('2.0'), nc('1.0'), '0.13'), sci(f1), sci(fr))))

# S11 中：等邊三角形
f1 = coul(3.0e-9, 1.0e-9, 0.10)
Q.append(s(M, 2, 2, 3,
    r'兩個 $+3.0$ nC 點電荷固定在邊長 0.10 m 的等邊三角形的兩個頂點，一個 $+1.0$ nC 點電荷放在第三個頂點。求 $+1.0$ nC 電荷所受合力的大小。' + EZ,
    r'Two point charges of $+3.0$ nC are fixed at two vertices of an equilateral triangle of side 0.10 m, and a point charge of $+1.0$ nC is placed at the third vertex. Find the magnitude of the resultant force on the $+1.0$ nC charge. ' + EE,
    r'每力 $F=%s=%s$ N \quad 1M\\合力 $=2F\cos30^\circ=%s$ N \quad 1A' % (cf(nc('3.0'), nc('1.0'), '0.10'), sci(f1), sci(math.sqrt(3) * f1)),
    r'Each force $F=%s=%s$ N \quad 1M\\Resultant $=2F\cos30^\circ=%s$ N \quad 1A' % (cf(nc('3.0'), nc('1.0'), '0.10'), sci(f1), sci(math.sqrt(3) * f1))))

# S12 難：正方形
f1 = coul(3.0e-6, 3.0e-6, 0.25)
fr = (math.sqrt(2) + 0.5) * f1
Q.append(s(M, 3, 3, 4,
    r'正方形 ABCD 的邊長為 0.25 m。A、B 和 C 各固定一個 $+3.0\ \mu$C 的點電荷，D 有一個 $-3.0\ \mu$C 的點電荷（B 與 D 為對角）。求 D 處電荷所受合力的大小。' + EZ,
    r'A square ABCD has sides of 0.25 m. A point charge of $+3.0\ \mu$C is fixed at each of A, B and C, and a point charge of $-3.0\ \mu$C is at D (B and D are diagonally opposite). Find the magnitude of the resultant force on the charge at D. ' + EE,
    r'相鄰角的力 $F=%s=%s$ N；A、C 吸 D，合力 $\sqrt{2}F$，沿 DB 指向 B \quad 1M\\B 吸 D：$\dfrac{F}{2}$，也指向 B \quad 1M\\合力 $=(\sqrt{2}+0.5)F=%s$ N \quad 1A' % (cf(mu('3.0'), mu('3.0'), '0.25'), sf(f1), sf(fr)),
    r'Force between adjacent corners $F=%s=%s$ N; A and C attract D: resultant $\sqrt{2}F$ along DB towards B \quad 1M\\B attracts D with $\dfrac{F}{2}$, also towards B \quad 1M\\Resultant $=(\sqrt{2}+0.5)F=%s$ N \quad 1A' % (cf(mu('3.0'), mu('3.0'), '0.25'), sf(f1), sf(fr))))

# S13 難：分量
fb = coul(5.0e-9, 1.0e-9, 0.060)
fa = coul(5.0e-9, 1.0e-9, 0.10)
nx, ny = fa * 0.8, fa * 0.6 - fb
fr = math.hypot(nx, ny)
Q.append(s(M, 3, 3, 5,
    r'點電荷 A（$+5.0$ nC）固定在原點，點電荷 B（$-5.0$ nC）固定在 $(0.080\text{ m},0)$。一個 $+1.0$ nC 點電荷 P 在 B 的正上方 0.060 m，如下圖所示。求 P 所受合力的大小。' + EZ,
    r'Point charge A ($+5.0$ nC) is fixed at the origin and point charge B ($-5.0$ nC) is fixed at $(0.080\text{ m},0)$. A point charge P of $+1.0$ nC is 0.060 m directly above B, as shown. Find the magnitude of the resultant force on P. ' + EE,
    r'$F_B=%s=%s$ N（向下）；AP $=0.10$ m，$F_A=%s=%s$ N（沿 AP） \quad 1M\\分量：水平 $%s$ N；鉛垂 $%s-%s=%s$ N \quad 1M\\$F=%s$ N \quad 1A' % (
        cf(nc('5.0'), nc('1.0'), '0.060'), sci(fb), cf(nc('5.0'), nc('1.0'), '0.10'), sci(fa), sci(nx), sci(fa * 0.6), sci(fb), sci(ny), sci(fr)),
    r'$F_B=%s=%s$ N (down); AP $=0.10$ m, $F_A=%s=%s$ N (along AP) \quad 1M\\Components: horizontal $%s$ N; vertical $%s-%s=%s$ N \quad 1M\\$F=%s$ N \quad 1A' % (
        cf(nc('5.0'), nc('1.0'), '0.060'), sci(fb), cf(nc('5.0'), nc('1.0'), '0.10'), sci(fa), sci(nx), sci(fa * 0.6), sci(fb), sci(ny), sci(fr)),
    **fig(pic(ln(0, 0, 3.2, 0, 'gray'), ln(3.2, 0, 3.2, 2.4, 'gray'), ln(0, 0, 3.2, 2.4, 'gray,dashed'), rangle(3.2, 0, -1, 1),
              chg(0, 0, '+', None, r'A ($+5.0$ nC)'), chg(3.2, 0, '-'), r'\node[below right,inner sep=2pt,fill=white] at (3.3,-0.1) {B ($-5.0$ nC)};',
              chg(3.2, 2.4, '+', r'P ($+1.0$ nC)'), dh(0, 3.2, -1.0, '0.080 m'), dv(3.75, 0, 2.4, '0.060 m', 'right')))))

# =====================================================================
# S：電場強度（7 題）
# =====================================================================

# ES1 易
Q.append(s(E, 1, 2, 3,
    r'一粒電子在某電場中的一點所受的電力為 $4.0\times10^{-15}$ N，向西。求該點的電場強度。（電子電荷 $=-1.60\times10^{-19}$ C）',
    r'An electron at a point in an electric field experiences an electric force of $4.0\times10^{-15}$ N towards the west. Find the electric field strength at that point. (Charge of an electron $=-1.60\times10^{-19}$ C)',
    r'$E=\dfrac{F}{q}=\dfrac{4.0\times10^{-15}}{1.60\times10^{-19}}=2.5\times10^{4}$ N C$^{-1}$ \quad 1A\\向東（與電子受力相反） \quad 1A',
    r'$E=\dfrac{F}{q}=\dfrac{4.0\times10^{-15}}{1.60\times10^{-19}}=2.5\times10^{4}$ N C$^{-1}$ \quad 1A\\Towards the east (opposite to the force on the electron) \quad 1A'))

# ES2 易
e1 = efs(5.0e-9, 0.15)
Q.append(s(E, 1, 2, 3,
    r'求一個 $-5.0$ nC 的孤立點電荷在與它相距 0.15 m 的一點產生的電場強度，並說明方向。' + EZ,
    r'Find the electric field strength at a point 0.15 m from an isolated point charge of $-5.0$ nC, and state its direction. ' + EE,
    r'$E=%s=%s$ N C$^{-1}$ \quad 1A\\指向該點電荷 \quad 1A' % (ef(nc('5.0'), '0.15'), sf(e1)),
    r'$E=%s=%s$ N C$^{-1}$ \quad 1A\\Towards the point charge \quad 1A' % (ef(nc('5.0'), '0.15'), sf(e1))))

# ES3 中
em = efs(6.0e-9, 0.10) - efs(2.0e-9, 0.10)
Q.append(s(E, 2, 2, 3,
    r'點電荷 $+6.0$ nC 和 $+2.0$ nC 固定在相距 0.20 m 的兩點。求兩者連線中點的合電場。' + EZ,
    r'Point charges of $+6.0$ nC and $+2.0$ nC are fixed 0.20 m apart. Find the net electric field at the midpoint of the line joining them. ' + EE,
    r'兩電場方向相反：$E=\dfrac{(6.0-2.0)\times10^{-9}}{4\pi\varepsilon_0(0.10)^2}$ \quad 1M\\$=%s$ N C$^{-1}$，指向 $+2.0$ nC \quad 1A' % sci(em),
    r'The two fields are opposite: $E=\dfrac{(6.0-2.0)\times10^{-9}}{4\pi\varepsilon_0(0.10)^2}$ \quad 1M\\$=%s$ N C$^{-1}$ towards the $+2.0$ nC charge \quad 1A' % sci(em)))

# ES4 中
e1 = efs(1.0e-9, 0.10)
Q.append(s(E, 2, 3, 4,
    r'點電荷 A（$+1.0$ nC）在 P 點正左方 0.10 m，點電荷 B（$+1.0$ nC）在 P 點正下方 0.10 m。求 P 點合電場的大小及方向。' + EZ,
    r'Point charge A ($+1.0$ nC) is 0.10 m directly to the left of point P and point charge B ($+1.0$ nC) is 0.10 m directly below P. Find the magnitude and direction of the net electric field at P. ' + EE,
    r'每個電荷產生 $E=%s=%s$ N C$^{-1}$（A：向右；B：向上） \quad 1M\\$E_P=\sqrt{2}E=%s$ N C$^{-1}$ \quad 1A\\指向右上方，與水平成 $45^\circ$ \quad 1A' % (ef(nc('1.0'), '0.10'), sf(e1), sci(math.sqrt(2) * e1)),
    r'Each charge gives $E=%s=%s$ N C$^{-1}$ (A: to the right; B: upwards) \quad 1M\\$E_P=\sqrt{2}E=%s$ N C$^{-1}$ \quad 1A\\Towards the upper right at $45^\circ$ to the horizontal \quad 1A' % (ef(nc('1.0'), '0.10'), sf(e1), sci(math.sqrt(2) * e1))))

# ES5 中
ea, eb = efs(3.0e-9, 0.20), efs(1.0e-9, 0.10)
Q.append(s(E, 2, 2, 3,
    r'點電荷 $-3.0$ nC 固定在 $x=0$，點電荷 $+1.0$ nC 固定在 $x=0.10$ m。求 $x=0.20$ m 處的合電場。' + EZ,
    r'A point charge of $-3.0$ nC is fixed at $x=0$ and a point charge of $+1.0$ nC is fixed at $x=0.10$ m. Find the net electric field at $x=0.20$ m. ' + EE,
    r'$-3.0$ nC：$%s=%s$（$-x$）；$+1.0$ nC：$%s=%s$（$+x$） \quad 1M\\$E=%s$ N C$^{-1}$，沿 $+x$ \quad 1A' % (ef(nc('3.0'), '0.20'), sf(ea), ef(nc('1.0'), '0.10'), sf(eb), sf(eb - ea)),
    r'$-3.0$ nC: $%s=%s$ ($-x$); $+1.0$ nC: $%s=%s$ ($+x$) \quad 1M\\$E=%s$ N C$^{-1}$ in the $+x$ direction \quad 1A' % (ef(nc('3.0'), '0.20'), sf(ea), ef(nc('1.0'), '0.10'), sf(eb), sf(eb - ea))))

# ES6 中
Q.append(s(E, 2, 3, 3,
    r'點電荷 A 在 P 點產生的電場為 $3.0\times10^{4}$ N C$^{-1}$，向東；點電荷 B 在 P 點產生的電場為 $4.0\times10^{4}$ N C$^{-1}$，向北。求一個 $-2.0$ nC 的點電荷在 P 點所受電力的大小，並說明方向。',
    r'Point charge A produces an electric field of $3.0\times10^{4}$ N C$^{-1}$ towards the east at point P, and point charge B produces $4.0\times10^{4}$ N C$^{-1}$ towards the north at P. Find the magnitude of the electric force on a point charge of $-2.0$ nC at P and state its direction.',
    r'$E=\sqrt{3.0^2+4.0^2}\times10^{4}=5.0\times10^{4}$ N C$^{-1}$ \quad 1M\\$F=qE=(2.0\times10^{-9})(5.0\times10^{4})=1.0\times10^{-4}$ N \quad 1A\\方向與合電場相反：指向西南方，與正西成 $53.1^\circ$ 向南 \quad 1A',
    r'$E=\sqrt{3.0^2+4.0^2}\times10^{4}=5.0\times10^{4}$ N C$^{-1}$ \quad 1M\\$F=qE=(2.0\times10^{-9})(5.0\times10^{4})=1.0\times10^{-4}$ N \quad 1A\\Opposite to the net field: towards the south-west, at $53.1^\circ$ south of west \quad 1A'))

# ES7 難：反求第三個電荷
e0 = efs(4.0e-9, 0.30) + efs(4.0e-9, 0.10)
qc = e0 * 0.10 ** 2 / K
Q.append(s(E, 3, 3, 4,
    r'兩個 $+4.0$ nC 點電荷分別固定在 $x=0$ 和 $x=0.20$ m。現把第三個點電荷 C 固定在 $x=0.40$ m，使 $x=0.30$ m 處的合電場為零。求 C 的電荷。' + EZ,
    r'Two point charges of $+4.0$ nC are fixed at $x=0$ and $x=0.20$ m. A third point charge C is fixed at $x=0.40$ m so that the net electric field at $x=0.30$ m is zero. Find the charge of C. ' + EE,
    r'兩電荷在 $x=0.30$ m 的電場：$%s+%s=%s$ N C$^{-1}$，沿 $+x$ \quad 1M\\C 的電場要沿 $-x$（背離 C），所以 C 帶正電 \quad 1\\$Q_C=%s\times(4\pi\varepsilon_0)(0.10)^2=%s$ C \quad 1A' % (
        ef(nc('4.0'), '0.30'), ef(nc('4.0'), '0.10'), sf(e0), sf(e0), sci(qc)),
    r'Field of the two charges at $x=0.30$ m: $%s+%s=%s$ N C$^{-1}$ in the $+x$ direction \quad 1M\\The field of C must be in the $-x$ direction (away from C), so C is positive \quad 1\\$Q_C=%s\times(4\pi\varepsilon_0)(0.10)^2=%s$ C \quad 1A' % (
        ef(nc('4.0'), '0.30'), ef(nc('4.0'), '0.10'), sf(e0), sf(e0), sci(qc))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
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
            assert 2 <= len(q['parts']) <= 4 and 2 <= tot <= 8, (q['zh'][:30], tot)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    cnt = {}
    for q in Q:
        k = (q['topic'], q['kind'])
        cnt[k] = cnt.get(k, 0) + 1
    assert cnt == {('multi', 'MC'): 33, ('efield', 'MC'): 17, ('multi', 'SQ'): 20, ('efield', 'SQ'): 10,
                   ('multi', 'S'): 13, ('efield', 'S'): 7}, cnt
    d = [sum(1 for q in Q if q['diff'] == i) for i in (1, 2, 3)]
    assert len(Q) == 100 and 25 <= d[0] <= 35 and 45 <= d[1] <= 55 and 15 <= d[2] <= 25, d
    return cnt, d


_selfcheck()

if __name__ == '__main__':
    print(_selfcheck())
    from collections import Counter
    print(Counter(q['answer'] for q in Q if q['kind'] == 'MC'))
    print('figs', sum(1 for q in Q if 'fig' in q or 'fig_zh' in q))
