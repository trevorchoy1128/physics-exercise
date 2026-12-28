# D2 新題 批次 D2-b7：電阻率、I–V 特性曲線、電功率（綜合題及難題：實驗數據分析及逆向推算）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {
    'rho': {'zh': '電阻率', 'en': 'Resistivity'},
    'iv': {'zh': 'I–V 特性曲線', 'en': 'I–V characteristics'},
    'power': {'zh': '電功率', 'en': 'Electrical power'},
}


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
    """科學記數 a\\times10^{b}（不含 $）。"""
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(float('%.12g' % (x / 10 ** e)))).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if abs(m) >= 10:
        e += 1
        m = Decimal(repr(float('%.12g' % (x / 10 ** e)))).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


def num(x, n=3):
    """一般數值：太大或太小用科學記數（含 $）。"""
    if x != 0 and (abs(x) >= 1e4 or abs(x) < 1e-2):
        return '$%s$' % sci(x, n)
    return sf(x, n)


OM = r'$\Omega$'
OMM = r'$\Omega$ m'


# ---------------- MC／SQ／S helper ----------------
CHECK = []
CNT = {L: 0 for L in 'ABCD'}
CANON = ['1', '2', '3', '12', '13', '23', '123']


def _pick():
    return min('ABCD', key=lambda L: (CNT[L], (('ABCD'.index(L) - len(CHECK)) % 4)))


def mc(tp, diff, zh, en, correct, wrong, why_zh, why_en, keys=None, **kw):
    """keys：四個選項（正確在先）的數值，用來由小至大排列；沒有 keys 時自動選答案位置。"""
    items = [correct] + list(wrong)
    assert len(items) == 4
    if keys:
        order = sorted(range(4), key=lambda i: keys[i])
    else:
        L = _pick()
        rest = [1, 2, 3]
        order = rest[:]
        order.insert('ABCD'.index(L), 0)
    opts = [items[i] for i in order]
    letter = 'ABCD'[order.index(0)]
    CNT[letter] += 1
    d = {'kind': 'MC', 'diff': diff, 'topic': tp, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        c = correct
        CHECK.append((d['opts_zh'], c[0] if isinstance(c, tuple) else c, letter))
        CHECK.append((d['opts_en'], c[1] if isinstance(c, tuple) else c, letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, correct, letter))
    d.update(kw)
    return d


STM = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
       '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
       '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}


def mcs(tp, diff, zh, en, ans, wrong, why_zh, why_en, **kw):
    codes = [ans] + list(wrong)
    return mc(tp, diff, zh, en, STM[ans], [STM[c] for c in wrong], why_zh, why_en,
              keys=[CANON.index(c) for c in codes], **kw)


def sq(tp, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': tp, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def S(tp, diff, marks, lines, zh, en, az, ae, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': tp, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': az, 'ans_en': ae}
    d.update(kw)
    return d


# ---------------- 圖 ----------------
def C(body, k=1.3):
    return (r'\begin{circuitikz}[x=%gcm,y=%gcm,font=\small,>={Stealth[length=2.2mm]}]' % (k, k)
            + body + r'\end{circuitikz}')


def dot(x, y):
    return r'\fill (%g,%g) circle (1.6pt);' % (x, y)


def table(rows, hw=2.6, cw=1.3, rh=0.6):
    """rows: [(標題, [值...]), ...]：橫向數據表。"""
    ncol = len(rows[0][1])
    W = hw + ncol * cw
    H = rh * len(rows)
    b = r'\begin{tikzpicture}[font=\small]\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for c in range(ncol):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + r'\end{tikzpicture}'


def graph(xmax, ymax, nx, ny, mx, my, u, xlab, ylab, curves=(), xt=None, yt=None, extra='', xmin=0, marks=()):
    """方格線圖：x 軸 nx 大格、每大格 mx 小格；y 軸 ny 大格、每大格 my 小格；每小格 u cm（正方形）。
    curves: [(點列表(數據單位), 樣式, 標籤, 標籤位置(數據單位), anchor)]"""
    W, H = nx * mx * u, ny * my * u
    sx, sy = W / (xmax - xmin), H / ymax
    X = lambda x: (x - xmin) * sx
    t = r'\begin{tikzpicture}[font=\small,>={Stealth[length=2.2mm]}]'
    for i in range(nx * mx + 1):
        t += r'\draw[gray!25,very thin] (%.3f,0) -- (%.3f,%.3f);' % (i * u, i * u, H)
    for j in range(ny * my + 1):
        t += r'\draw[gray!25,very thin] (0,%.3f) -- (%.3f,%.3f);' % (j * u, W, j * u)
    for i in range(nx + 1):
        t += r'\draw[gray!60,thin] (%.3f,0) -- (%.3f,%.3f);' % (i * mx * u, i * mx * u, H)
    for j in range(ny + 1):
        t += r'\draw[gray!60,thin] (0,%.3f) -- (%.3f,%.3f);' % (j * my * u, W, j * my * u)
    x0 = X(0)
    t += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.35, xlab)
    t += r'\draw[->,thick] (%.3f,0) -- (%.3f,%.3f) node[above] {%s};' % (x0, x0, H + 0.35, ylab)
    if xt is None:
        xt = ['%g' % (xmin + (xmax - xmin) * i / nx) for i in range(nx + 1)]
    if yt is None:
        yt = ['%g' % (ymax * j / ny) for j in range(ny + 1)]
    for i, s_ in enumerate(xt):
        if s_ != '' and not (xmin == 0 and i == 0):
            t += r'\node[below] at (%.3f,0) {\footnotesize %s};' % (i * mx * u, s_)
    for j, s_ in enumerate(yt):
        if s_ != '' and j > 0:
            t += r'\node[left] at (%.3f,%.3f) {\footnotesize %s};' % (x0, j * my * u, s_)
    t += r'\node[below left] at (%.3f,0) {\footnotesize 0};' % x0
    for c in curves:
        pts, style, lab, lp, anc = (list(c) + [None] * 5)[:5]
        if len(pts) == 2:
            t += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (style or 'thick', X(pts[0][0]), pts[0][1] * sy, X(pts[1][0]), pts[1][1] * sy)
        else:
            t += r'\draw[%s] plot[smooth,tension=0.5] coordinates {%s};' % (
                style or 'thick', ' '.join('(%.3f,%.3f)' % (X(x), y * sy) for x, y in pts))
        if lab:
            t += r'\node[%s] at (%.3f,%.3f) {%s};' % (anc or 'right', X(lp[0]), lp[1] * sy, lab)
    for (mx_, my_) in marks:
        t += r'\fill (%.3f,%.3f) circle (1.6pt);' % (X(mx_), my_ * sy)
    t += extra
    return t + r'\end{tikzpicture}'


def F(fz, fe=None):
    return {'fig_zh': fz, 'fig_en': fe if fe is not None else fz}


Q = []

# =====================================================================
# 電阻率 rho
# =====================================================================
T = 'rho'

# ---------- MC ----------
# R1 易：由 l、d 求 R
rh, l, d = 4.9e-7, 0.80, 0.40e-3
A = math.pi * (d / 2) ** 2
R = rh * l / A
Q.append(mc(T, 1,
    r'一條康銅線長 0.80 m，直徑為 0.40 mm。康銅的電阻率為 $4.9\times10^{-7}$ $\Omega$ m。這條康銅線的電阻是多少？',
    r'A constantan wire is 0.80 m long and has a diameter of 0.40 mm. The resistivity of constantan is $4.9\times10^{-7}$ $\Omega$ m. What is the resistance of the wire?',
    sf(R) + ' ' + OM, [sf(R / 4) + ' ' + OM, sf(R * math.pi) + ' ' + OM, num(R / 100) + ' ' + OM],
    r'$A=\pi r^2=\pi(0.20\times10^{-3})^2=%s$ m$^2$，$R=\dfrac{\rho l}{A}=\dfrac{(4.9\times10^{-7})(0.80)}{%s}=%s$ $\Omega$。%s $\Omega$：把直徑當作半徑；%s $\Omega$：漏了 $\pi$；%s $\Omega$：把 0.40 mm 誤換算成 $4.0\times10^{-3}$ m。' % (sci(A), sci(A), sf(R), sf(R / 4), sf(R * math.pi), num(R / 100)),
    r'$A=\pi r^2=\pi(0.20\times10^{-3})^2=%s$ m$^2$, $R=\dfrac{\rho l}{A}=\dfrac{(4.9\times10^{-7})(0.80)}{%s}=%s$ $\Omega$. %s $\Omega$: diameter used as radius; %s $\Omega$: $\pi$ omitted; %s $\Omega$: 0.40 mm wrongly converted to $4.0\times10^{-3}$ m.' % (sci(A), sci(A), sf(R), sf(R / 4), sf(R * math.pi), num(R / 100)),
    keys=[R, R / 4, R * math.pi, R / 100]))

# R2 易：由 R、l、A 求 ρ（A 以 mm² 給出）
R, l, Amm = 3.4, 2.5, 0.25
rh = R * Amm * 1e-6 / l
Q.append(mc(T, 1,
    r'一條長 2.5 m 的金屬線截面積為 0.25 mm$^2$，電阻為 3.4 $\Omega$。這種金屬的電阻率是多少？',
    r'A metal wire 2.5 m long has a cross-sectional area of 0.25 mm$^2$ and a resistance of 3.4 $\Omega$. What is the resistivity of the metal?',
    r'$%s$ $\Omega$ m' % sci(rh, 2), [r'$%s$ $\Omega$ m' % sci(rh * 1e3, 2), r'$%s$ $\Omega$ m' % sci(rh * 1e-3, 2), r'$%s$ $\Omega$ m' % sci(R * l / (Amm * 1e-6), 2)],
    r'1 mm$^2=10^{-6}$ m$^2$。$\rho=\dfrac{RA}{l}=\dfrac{(3.4)(0.25\times10^{-6})}{2.5}=%s$ $\Omega$ m。$%s$：把 mm$^2$ 當作 $10^{-3}$ m$^2$；$%s$：把 mm$^2$ 當作 $10^{-9}$ m$^2$；$%s$：把公式寫成 $\rho=\dfrac{Rl}{A}$。' % (sci(rh, 2), sci(rh * 1e3, 2), sci(rh * 1e-3, 2), sci(R * l / (Amm * 1e-6), 2)),
    r'1 mm$^2=10^{-6}$ m$^2$. $\rho=\dfrac{RA}{l}=\dfrac{(3.4)(0.25\times10^{-6})}{2.5}=%s$ $\Omega$ m. $%s$: mm$^2$ taken as $10^{-3}$ m$^2$; $%s$: mm$^2$ taken as $10^{-9}$ m$^2$; $%s$: formula used as $\rho=\dfrac{Rl}{A}$.' % (sci(rh, 2), sci(rh * 1e3, 2), sci(rh * 1e-3, 2), sci(R * l / (Amm * 1e-6), 2)),
    keys=[rh, rh * 1e3, rh * 1e-3, R * l / (Amm * 1e-6)]))

# R3 易：實驗中為何用小電流
Q.append(mc(T, 1,
    r'在量度一條金屬線電阻率的實驗中，學生只讓很小的電流通過金屬線，而且每次讀數後立即斷開開關。這樣做的主要目的是甚麼？',
    r'In an experiment to measure the resistivity of a metal wire, a student lets only a small current flow through the wire and opens the switch immediately after each reading. What is the main purpose of this?',
    ('避免金屬線温度上升，令電阻率保持不變', 'To prevent the temperature of the wire from rising, so that its resistivity stays constant'),
    [('令伏特計的讀數較大，較易讀取', 'To make the voltmeter reading larger and easier to read'),
     ('令金屬線的截面積保持不變', 'To keep the cross-sectional area of the wire unchanged'),
     ('減少通過金屬線的電荷，令電阻減小', 'To reduce the charge passing through the wire so that its resistance decreases')],
    r'電流令金屬線發熱，温度上升時金屬的電阻率增大，量得的電阻便會偏大。用小電流並盡快斷開電路可令温度大致不變。電流小反而令伏特計讀數較小；截面積不會因電流而改變；電阻不取決於通過的電荷量。',
    r'A current heats the wire. When its temperature rises, the resistivity of the metal increases and the measured resistance becomes too large. A small current and switching off quickly keep the temperature nearly constant. A small current actually gives a smaller voltmeter reading; the area does not change with current; resistance does not depend on the charge passed.'))

# R4 易：R–l 線圖斜率求 ρ
Aw = 2.0e-7
grad = 4.0 / 0.80
rh = grad * Aw
g4 = graph(1.0, 5.0, 5, 5, 4, 2, 0.25, r'$l$ / m', r'$R$ / $\Omega$', [([(0, 0), (1.0, 5.0)], 'thick')],
           xt=['0', '0.2', '0.4', '0.6', '0.8', '1.0'], marks=[(0.8, 4.0)])
Q.append(mc(T, 1,
    r'一名學生用鱷魚夾改變一條均勻合金線接入電路的長度 $l$，並量度每段的電阻 $R$，結果如下圖所示。合金線的截面積為 $2.0\times10^{-7}$ m$^2$。合金的電阻率是多少？',
    r'A student uses a crocodile clip to vary the length $l$ of a uniform alloy wire connected in a circuit and measures the resistance $R$ of each length. The results are shown in the graph. The cross-sectional area of the wire is $2.0\times10^{-7}$ m$^2$. What is the resistivity of the alloy?',
    r'$%s$ $\Omega$ m' % sci(rh, 2), [r'$%s$ $\Omega$ m' % sci(Aw / grad, 2), r'$%s$ $\Omega$ m' % sci(4.0 * Aw, 2), r'$%s$ $\Omega$ m' % sci(grad * Aw * 1e-2, 2)],
    r'斜率 $=\dfrac{R}{l}=\dfrac{4.0}{0.80}=%s$ $\Omega$ m$^{-1}=\dfrac{\rho}{A}$，所以 $\rho=(%s)(2.0\times10^{-7})=%s$ $\Omega$ m。$%s$：用了 $\dfrac{A}{\text{斜率}}$；$%s$：直接用 $R=4.0$ $\Omega$ 乘 $A$，漏了除以 $l$；$%s$：誤把 $l$ 當作以 cm 計。' % (sf(grad, 2), sf(grad, 2), sci(rh, 2), sci(Aw / grad, 2), sci(4.0 * Aw, 2), sci(grad * Aw * 1e-2, 2)),
    r'Gradient $=\dfrac{R}{l}=\dfrac{4.0}{0.80}=%s$ $\Omega$ m$^{-1}=\dfrac{\rho}{A}$, so $\rho=(%s)(2.0\times10^{-7})=%s$ $\Omega$ m. $%s$: used $\dfrac{A}{\text{gradient}}$; $%s$: $R=4.0$ $\Omega$ multiplied by $A$ without dividing by $l$; $%s$: $l$ wrongly taken in cm.' % (sf(grad, 2), sf(grad, 2), sci(rh, 2), sci(Aw / grad, 2), sci(4.0 * Aw, 2), sci(grad * Aw * 1e-2, 2)),
    keys=[rh, Aw / grad, 4.0 * Aw, grad * Aw * 1e-2], fig=g4))

# R5 易：電阻率概念判斷
Q.append(mcs(T, 1,
    r'以下哪些有關電阻率的陳述是正確的？\\(1) 把一條金屬線剪去一半，餘下部分的電阻率不變。\\(2) 電阻率的單位是 $\Omega$ m$^{-1}$。\\(3) 兩條以相同物料製成、長度相同的導線，較粗的一條電阻較小。',
    r'Which of the following statements about resistivity are correct?\\(1) When half of a metal wire is cut off, the resistivity of the remaining part is unchanged.\\(2) The unit of resistivity is $\Omega$ m$^{-1}$.\\(3) For two wires made of the same material and of the same length, the thicker one has a smaller resistance.',
    '13', ['1', '23', '123'],
    r'電阻率只取決於物料（及温度），與導線的長度和粗幼無關，所以 (1) 對。由 $\rho=\dfrac{RA}{l}$，單位為 $\Omega\,\text{m}^2/\text{m}=\Omega$ m，不是 $\Omega$ m$^{-1}$，(2) 錯。$R=\dfrac{\rho l}{A}$：$\rho$、$l$ 相同時，較粗（$A$ 較大）的導線電阻較小，(3) 對（但兩者的電阻率相同）。',
    r'Resistivity depends only on the material (and temperature), not on the length or thickness of the wire, so (1) is correct. From $\rho=\dfrac{RA}{l}$, the unit is $\Omega\,\text{m}^2/\text{m}=\Omega$ m, not $\Omega$ m$^{-1}$, so (2) is wrong. $R=\dfrac{\rho l}{A}$: with the same $\rho$ and $l$, the thicker wire (larger $A$) has a smaller resistance, so (3) is correct (though both have the same resistivity).'))

# R6 中：R–l 線圖不經原點
g6 = graph(1.0, 8.0, 5, 4, 4, 4, 0.2, r'$l$ / m', r'$R$ / $\Omega$', [([(0, 0.5), (1.0, 7.5)], 'thick')],
           xt=['0', '0.2', '0.4', '0.6', '0.8', '1.0'])
Q.append(mcs(T, 2,
    r'一名學生量度一條均勻電阻線上不同長度 $l$ 的電阻 $R$，並繪畫下圖的 $R$–$l$ 線圖。以下哪些推論是正確的？\\(1) 線圖不經過原點，可能是因為連接導線及鱷魚夾也有電阻。\\(2) 電阻線的 $\dfrac{\rho}{A}$ 等於線圖的斜率，即 7.0 $\Omega$ m$^{-1}$。\\(3) 長 0.50 m 的一段電阻線本身的電阻為 4.0 $\Omega$。',
    r'A student measures the resistance $R$ of different lengths $l$ of a uniform resistance wire and plots the $R$–$l$ graph shown. Which of the following deductions are correct?\\(1) The graph does not pass through the origin, possibly because the connecting wires and crocodile clips also have resistance.\\(2) $\dfrac{\rho}{A}$ of the resistance wire equals the gradient of the graph, i.e. 7.0 $\Omega$ m$^{-1}$.\\(3) The resistance of a 0.50 m length of the resistance wire itself is 4.0 $\Omega$.',
    '12', ['13', '23', '123'],
    r'(1) 對：$l=0$ 時仍有 0.5 $\Omega$，是接線及接觸點的電阻。(2) 對：斜率 $=\dfrac{7.5-0.5}{1.0}=7.0$ $\Omega$ m$^{-1}$；截距只令線圖平移，不影響斜率。(3) 錯：4.0 $\Omega$ 是線圖上的讀數，包括了 0.5 $\Omega$ 的接線電阻；電阻線本身只有 $7.0\times0.50=3.5$ $\Omega$。',
    r'(1) Correct: 0.5 $\Omega$ remains when $l=0$, which is the resistance of the leads and contacts. (2) Correct: gradient $=\dfrac{7.5-0.5}{1.0}=7.0$ $\Omega$ m$^{-1}$; the intercept only shifts the line and does not change the gradient. (3) Wrong: 4.0 $\Omega$ read from the graph includes the 0.5 $\Omega$ of the leads; the wire itself has only $7.0\times0.50=3.5$ $\Omega$.',
    fig=g6))

# R7 中：螺旋測微計讀數 + 每米電阻 → ρ
d, Rpm = 0.32e-3, 13.6
A = math.pi * (d / 2) ** 2
rh = Rpm * A
Q.append(mc(T, 2,
    r'一名學生用螺旋測微計量得一條鎳鉻線的直徑為 0.32 mm，又量得這條鎳鉻線每米的電阻為 13.6 $\Omega$。鎳鉻的電阻率是多少？',
    r'A student uses a micrometer screw gauge and finds that the diameter of a nichrome wire is 0.32 mm. The resistance per metre of the wire is 13.6 $\Omega$. What is the resistivity of nichrome?',
    r'$%s$ $\Omega$ m' % sci(rh), [r'$%s$ $\Omega$ m' % sci(rh * 4), r'$%s$ $\Omega$ m' % sci(Rpm * math.pi * d / 2), r'$%s$ $\Omega$ m' % sci(rh / math.pi)],
    r'$A=\pi\left(\dfrac{0.32\times10^{-3}}{2}\right)^2=%s$ m$^2$，$\rho=\dfrac{R}{l}\times A=13.6\times%s=%s$ $\Omega$ m。$%s$：把直徑當作半徑；$%s$：截面積寫成 $\pi r$，漏了平方；$%s$：漏了 $\pi$。' % (sci(A), sci(A), sci(rh), sci(rh * 4), sci(Rpm * math.pi * d / 2), sci(rh / math.pi)),
    r'$A=\pi\left(\dfrac{0.32\times10^{-3}}{2}\right)^2=%s$ m$^2$, $\rho=\dfrac{R}{l}\times A=13.6\times%s=%s$ $\Omega$ m. $%s$: diameter used as radius; $%s$: area written as $\pi r$ (square omitted); $%s$: $\pi$ omitted.' % (sci(A), sci(A), sci(rh), sci(rh * 4), sci(Rpm * math.pi * d / 2), sci(rh / math.pi)),
    keys=[rh, rh * 4, Rpm * math.pi * d / 2, rh / math.pi]))

# R8 中：由質量求長度（逆向）
m, dens, d, rh = 3.6e-3, 8.4e3, 0.20e-3, 1.1e-6
A = math.pi * (d / 2) ** 2
V = m / dens
l = V / A
R = rh * l / A
Q.append(mc(T, 2,
    r'一卷鎳鉻線的質量為 3.6 g，直徑為 0.20 mm。鎳鉻的密度為 8400 kg m$^{-3}$，電阻率為 $1.1\times10^{-6}$ $\Omega$ m。整卷鎳鉻線的電阻是多少？',
    r'A reel of nichrome wire has a mass of 3.6 g and a diameter of 0.20 mm. The density of nichrome is 8400 kg m$^{-3}$ and its resistivity is $1.1\times10^{-6}$ $\Omega$ m. What is the resistance of the whole reel of wire?',
    sf(R) + ' ' + OM, [sf(R / 16) + ' ' + OM, sf(R / 4) + ' ' + OM, num(R * 1000) + ' ' + OM],
    r'體積 $V=\dfrac{m}{\text{密度}}=\dfrac{3.6\times10^{-3}}{8400}=%s$ m$^3$；$A=\pi(0.10\times10^{-3})^2=%s$ m$^2$；$l=\dfrac{V}{A}=%s$ m；$R=\dfrac{\rho l}{A}=%s$ $\Omega$。%s $\Omega$：計 $A$ 時把直徑當半徑（$A$ 大 4 倍，$l$ 小 4 倍）；%s $\Omega$：只在最後一步用錯 $A$；%s $\Omega$：質量沒有由 g 換算成 kg。' % (sci(V), sci(A), sf(l), sf(R), sf(R / 16), sf(R / 4), num(R * 1000)),
    r'Volume $V=\dfrac{m}{\text{density}}=\dfrac{3.6\times10^{-3}}{8400}=%s$ m$^3$; $A=\pi(0.10\times10^{-3})^2=%s$ m$^2$; $l=\dfrac{V}{A}=%s$ m; $R=\dfrac{\rho l}{A}=%s$ $\Omega$. %s $\Omega$: diameter used as radius when finding $A$ ($A$ 4 times too large, $l$ 4 times too small); %s $\Omega$: wrong $A$ used only in the last step; %s $\Omega$: mass not converted from g to kg.' % (sci(V), sci(A), sf(l), sf(R), sf(R / 16), sf(R / 4), num(R * 1000)),
    keys=[R, R / 16, R / 4, R * 1000]))

# R9 中：相同質量、長度比 2:1
Q.append(mc(T, 2,
    r'兩條金屬線 X 和 Y 以相同物料製成，質量相同。X 的長度是 Y 的兩倍。X 的電阻與 Y 的電阻之比是多少？',
    r'Two metal wires X and Y are made of the same material and have the same mass. The length of X is twice that of Y. What is the ratio of the resistance of X to that of Y?',
    '4 : 1', ['2 : 1', '8 : 1', '1 : 1'],
    r'質量及物料相同即體積 $V=lA$ 相同，X 的截面積是 Y 的 $\dfrac{1}{2}$。$R=\dfrac{\rho l}{A}\propto\dfrac{l}{A}$：$\dfrac{R_X}{R_Y}=2\times2=4$。2 : 1：忽略了截面積的改變；8 : 1：誤以為截面積變為 $\dfrac{1}{4}$；1 : 1：誤以為質量相同電阻便相同。',
    r'Same mass and material means the same volume $V=lA$, so the area of X is $\dfrac{1}{2}$ that of Y. $R=\dfrac{\rho l}{A}\propto\dfrac{l}{A}$: $\dfrac{R_X}{R_Y}=2\times2=4$. 2 : 1: change in area ignored; 8 : 1: area wrongly taken as $\dfrac{1}{4}$; 1 : 1: same mass wrongly taken to give the same resistance.',
    keys=[4, 2, 8, 1]))

# R10 中：直徑以平均值；學生把直徑當半徑 → ρ 偏大幾倍
Q.append(mc(T, 2,
    r'一名學生做實驗量度一種合金的電阻率。他正確量得電阻線的長度、直徑和電阻，但計算截面積時誤把直徑當作半徑代入 $A=\pi r^2$。他求得的電阻率與正確值相比是怎樣的？',
    r'A student carries out an experiment to measure the resistivity of an alloy. He correctly measures the length, diameter and resistance of the wire, but when calculating the cross-sectional area, he wrongly substitutes the diameter as the radius into $A=\pi r^2$. How does the resistivity he obtains compare with the correct value?',
    ('是正確值的 4 倍', '4 times the correct value'),
    [('是正確值的 2 倍', '2 times the correct value'), ('是正確值的 $\\dfrac{1}{4}$', '$\\dfrac{1}{4}$ of the correct value'), ('是正確值的 $\\dfrac{1}{2}$', '$\\dfrac{1}{2}$ of the correct value')],
    r'用直徑代替半徑，求得的面積是正確值的 $2^2=4$ 倍。$\rho=\dfrac{RA}{l}\propto A$，所以求得的電阻率也是正確值的 4 倍。2 倍：忘記面積與半徑的平方成正比；$\dfrac{1}{4}$ 或 $\dfrac{1}{2}$：誤以為 $\rho$ 與 $A$ 成反比。',
    r'Using the diameter instead of the radius gives an area $2^2=4$ times the correct value. Since $\rho=\dfrac{RA}{l}\propto A$, the resistivity obtained is also 4 times the correct value. 2 times: forgetting that area is proportional to the square of the radius; $\dfrac{1}{4}$ or $\dfrac{1}{2}$: wrongly taking $\rho$ as inversely proportional to $A$.',
    keys=[4, 2, 0.25, 0.5]))

# R11 中：R–1/A 斜率
lw = 0.60
g11 = graph(40, 25, 4, 5, 5, 5, 0.2, r'$\dfrac{1}{A}$ / $10^{6}$ m$^{-2}$', r'$R$ / $\Omega$',
            [([(0, 0), (40, 24)], 'thick')], marks=[(30, 18)])
slope = 18 / 30e6
rh = slope / lw
Q.append(mc(T, 2,
    r'一名學生把多條長度同為 0.60 m、但截面積 $A$ 不同的鎳鉻線逐一接入電路，量度它們的電阻 $R$，並繪畫 $R$ 對 $\dfrac{1}{A}$ 的線圖，如圖所示。鎳鉻的電阻率是多少？',
    r'A student connects several nichrome wires, each 0.60 m long but with different cross-sectional areas $A$, into a circuit one at a time and measures their resistances $R$. A graph of $R$ against $\dfrac{1}{A}$ is plotted as shown. What is the resistivity of nichrome?',
    r'$%s$ $\Omega$ m' % sci(rh, 2), [r'$%s$ $\Omega$ m' % sci(slope, 2), r'$%s$ $\Omega$ m' % sci(slope * lw, 2), num(rh * 1e6, 2) + r' $\Omega$ m'],
    r'$R=\rho l\cdot\dfrac{1}{A}$，斜率 $=\rho l=\dfrac{18}{30\times10^{6}}=%s$ $\Omega$ m$^2$。$\rho=\dfrac{\text{斜率}}{l}=\dfrac{%s}{0.60}=%s$ $\Omega$ m。$%s$：以斜率作答，沒有除以 $l$；$%s$：把斜率乘以 $l$；%s $\Omega$ m：讀 $\dfrac{1}{A}$ 時漏了 $10^{6}$。' % (sci(slope, 2), sci(slope, 2), sci(rh, 2), sci(slope, 2), sci(slope * lw, 2), num(rh * 1e6, 2)),
    r'$R=\rho l\cdot\dfrac{1}{A}$, gradient $=\rho l=\dfrac{18}{30\times10^{6}}=%s$ $\Omega$ m$^2$. $\rho=\dfrac{\text{gradient}}{l}=\dfrac{%s}{0.60}=%s$ $\Omega$ m. $%s$: gradient given as the answer without dividing by $l$; $%s$: gradient multiplied by $l$; %s $\Omega$ m: factor $10^{6}$ of $\dfrac{1}{A}$ omitted.' % (sci(slope, 2), sci(slope, 2), sci(rh, 2), sci(slope, 2), sci(slope * lw, 2), num(rh * 1e6, 2)),
    keys=[rh, slope, slope * lw, rh * 1e6], fig=g11))

# R12 中：電錶讀數 → ρ
Vv, Ia, l, d = 1.35, 0.30, 0.75, 0.28e-3
R = Vv / Ia
A = math.pi * (d / 2) ** 2
rh = R * A / l
c12z = C(r'\draw (5,0) to[battery1] (2,0) -- (0,0) -- (0,2) to[rmeter,t=A] (2,2);'
         r'\draw[line width=1.2pt] (2,2) -- (5,2); \fill (2,2) circle (2pt); \fill (5,2) circle (2pt);'
         r'\node[above] at (2,2.05) {X}; \node[above] at (5,2.05) {Y};'
         r'\draw (5,2) -- (5,0);'
         r'\draw (2,2) -- (2,3.1) to[rmeter,t=V] (5,3.1) -- (5,2);', 1.1)
Q.append(mc(T, 2,
    r'圖示電路用來量度一條合金線 XY 的電阻率。XY 長 0.75 m，直徑為 0.28 mm。安培計和伏特計的讀數分別為 0.30 A 和 1.35 V。合金的電阻率是多少？',
    r'The circuit shown is used to measure the resistivity of an alloy wire XY. XY is 0.75 m long and has a diameter of 0.28 mm. The readings of the ammeter and the voltmeter are 0.30 A and 1.35 V respectively. What is the resistivity of the alloy?',
    r'$%s$ $\Omega$ m' % sci(rh), [r'$%s$ $\Omega$ m' % sci(rh * 4), r'$%s$ $\Omega$ m' % sci(Ia / Vv * A / l), r'$%s$ $\Omega$ m' % sci(Vv * Ia * A / l)],
    r'$R=\dfrac{V}{I}=\dfrac{1.35}{0.30}=%s$ $\Omega$；$A=\pi(0.14\times10^{-3})^2=%s$ m$^2$；$\rho=\dfrac{RA}{l}=%s$ $\Omega$ m。$%s$：把直徑當作半徑；$%s$：把電阻算成 $\dfrac{I}{V}$；$%s$：把電阻算成 $VI$。' % (sf(R), sci(A), sci(rh), sci(rh * 4), sci(Ia / Vv * A / l), sci(Vv * Ia * A / l)),
    r'$R=\dfrac{V}{I}=\dfrac{1.35}{0.30}=%s$ $\Omega$; $A=\pi(0.14\times10^{-3})^2=%s$ m$^2$; $\rho=\dfrac{RA}{l}=%s$ $\Omega$ m. $%s$: diameter used as radius; $%s$: resistance calculated as $\dfrac{I}{V}$; $%s$: resistance calculated as $VI$.' % (sf(R), sci(A), sci(rh), sci(rh * 4), sci(Ia / Vv * A / l), sci(Vv * Ia * A / l)),
    keys=[rh, rh * 4, Ia / Vv * A / l, Vv * Ia * A / l], fig=c12z))

# R13 中：表中哪條線電阻最小
wires = {'P': (3.0, 0.50), 'Q': (1.0, 0.20), 'R': (2.0, 0.40), 'S': (0.5, 0.10)}
Rr = {k: l / d ** 2 for k, (l, d) in wires.items()}
best = min(Rr, key=Rr.get)
assert best == 'P'
t13z = table([('導線', ['P', 'Q', 'R', 'S']), ('長度 / m', ['3.0', '1.0', '2.0', '0.5']), ('直徑 / mm', ['0.50', '0.20', '0.40', '0.10'])], hw=2.2, cw=1.2)
t13e = table([('wire', ['P', 'Q', 'R', 'S']), ('length / m', ['3.0', '1.0', '2.0', '0.5']), ('diameter / mm', ['0.50', '0.20', '0.40', '0.10'])], hw=2.6, cw=1.2)
Q.append(mc(T, 2,
    r'下表列出四條以相同物料製成的導線的長度和直徑。哪一條導線的電阻最小？',
    r'The table shows the lengths and diameters of four wires made of the same material. Which wire has the smallest resistance?',
    'P', ['Q', 'R', 'S'],
    r'$R\propto\dfrac{l}{d^2}$。P：$\dfrac{3.0}{0.50^2}=%s$；Q：$%s$；R：$%s$；S：$%s$（單位相同，可直接比較）。P 最小。只看長度會誤選 S；若誤用 $R\propto\dfrac{l}{d}$，會得出 Q、R、S 相同而 P 最大。' % (sf(Rr['P']), sf(Rr['Q']), sf(Rr['R']), sf(Rr['S'])),
    r'$R\propto\dfrac{l}{d^2}$. P: $\dfrac{3.0}{0.50^2}=%s$; Q: $%s$; R: $%s$; S: $%s$ (same units, so they can be compared directly). P is the smallest. Looking only at the length wrongly gives S; wrongly using $R\propto\dfrac{l}{d}$ makes Q, R and S equal and P the largest.' % (sf(Rr['P']), sf(Rr['Q']), sf(Rr['R']), sf(Rr['S'])),
    keys=[1, 2, 3, 4], fig_zh=t13z, fig_en=t13e))

# R14 中：兩線 R–l 線圖斜率比 → 直徑比
g14 = graph(1.0, 12, 5, 6, 4, 2, 0.25, r'$l$ / m', r'$R$ / $\Omega$',
            [([(0, 0), (1.0, 12)], 'thick', 'P', (0.62, 7.6), 'left'), ([(0, 0), (1.0, 3)], 'thick', 'Q', (0.95, 2.9), 'above')],
            xt=['0', '0.2', '0.4', '0.6', '0.8', '1.0'])
Q.append(mc(T, 2,
    r'下圖顯示兩條以相同物料製成的均勻金屬線 P 和 Q 的電阻 $R$ 隨長度 $l$ 的變化。P 的直徑與 Q 的直徑之比是多少？',
    r'The graph shows how the resistance $R$ varies with length $l$ for two uniform metal wires P and Q made of the same material. What is the ratio of the diameter of P to that of Q?',
    '1 : 2', ['1 : 4', '2 : 1', '4 : 1'],
    r'斜率 $=\dfrac{\rho}{A}$：P 的斜率是 12 $\Omega$ m$^{-1}$，Q 的是 3 $\Omega$ m$^{-1}$，所以 $A_P:A_Q=1:4$，$d_P:d_Q=1:2$。1 : 4 是截面積之比；2 : 1、4 : 1：誤以為斜率較大的導線較粗。',
    r'Gradient $=\dfrac{\rho}{A}$: P has 12 $\Omega$ m$^{-1}$ and Q has 3 $\Omega$ m$^{-1}$, so $A_P:A_Q=1:4$ and $d_P:d_Q=1:2$. 1 : 4 is the ratio of areas; 2 : 1 and 4 : 1: the steeper line wrongly taken as the thicker wire.',
    keys=[0.5, 0.25, 2, 4], fig=g14))

# R15 難：拉長令直徑變為 80%
f = (1 / 0.80) ** 4
Q.append(mc(T, 3,
    r'一條均勻金屬線的電阻為 $R$。把它均勻地拉長，直至直徑減少至原來的 80\%。假設體積和電阻率不變，金屬線的新電阻是多少？',
    r'A uniform metal wire has a resistance $R$. It is stretched uniformly until its diameter decreases to 80\% of the original. Assuming the volume and resistivity are unchanged, what is the new resistance of the wire?',
    sf(f) + '$R$', [sf(1 / 0.8 ** 2) + '$R$', sf(1 / 0.8 ** 3) + '$R$', sf(1 / 0.8) + '$R$'],
    r'$A\propto d^2$：新 $A=0.80^2A_0=0.64A_0$。體積不變：$l=\dfrac{l_0}{0.64}$。$R\propto\dfrac{l}{A}$：$\dfrac{R^{\prime}}{R}=\dfrac{1}{0.64}\times\dfrac{1}{0.64}=%s$。%s$R$：忽略了長度的增加；%s$R$、%s$R$：比例次方錯誤。' % (sf(f), sf(1 / 0.8 ** 2), sf(1 / 0.8 ** 3), sf(1 / 0.8)),
    r'$A\propto d^2$: new $A=0.80^2A_0=0.64A_0$. Constant volume: $l=\dfrac{l_0}{0.64}$. $R\propto\dfrac{l}{A}$: $\dfrac{R^{\prime}}{R}=\dfrac{1}{0.64}\times\dfrac{1}{0.64}=%s$. %s$R$: increase in length ignored; %s$R$, %s$R$: wrong powers in the ratio.' % (sf(f), sf(1 / 0.8 ** 2), sf(1 / 0.8 ** 3), sf(1 / 0.8)),
    keys=[f, 1 / 0.8 ** 2, 1 / 0.8 ** 3, 1 / 0.8]))

# R16 難：空心銅管
ro, ri, l, rh = 3.0e-3, 2.0e-3, 2.0, 1.7e-8
A = math.pi * (ro ** 2 - ri ** 2)
R = rh * l / A
Q.append(mc(T, 3,
    r'一條長 2.0 m 的空心銅管，外直徑為 6.0 mm，內直徑為 4.0 mm。銅的電阻率為 $1.7\times10^{-8}$ $\Omega$ m。電流沿銅管的長度方向流過，銅管的電阻是多少？',
    r'A hollow copper tube 2.0 m long has an outer diameter of 6.0 mm and an inner diameter of 4.0 mm. The resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m. A current flows along the length of the tube. What is the resistance of the tube?',
    r'$%s$ $\Omega$' % sci(R), [r'$%s$ $\Omega$' % sci(rh * l / (math.pi * (ro - ri) ** 2)), r'$%s$ $\Omega$' % sci(rh * l / (math.pi * ro ** 2)), r'$%s$ $\Omega$' % sci(rh * l / (math.pi * (6e-3 ** 2 - 4e-3 ** 2)))],
    r'電流只經銅的部分流過，截面積是圓環：$A=\pi(r_o^2-r_i^2)=\pi[(3.0\times10^{-3})^2-(2.0\times10^{-3})^2]=%s$ m$^2$，$R=\dfrac{\rho l}{A}=%s$ $\Omega$。$%s$：用了 $\pi(r_o-r_i)^2$；$%s$：當作實心銅棒；$%s$：把直徑當作半徑。' % (sci(A), sci(R), sci(rh * l / (math.pi * (ro - ri) ** 2)), sci(rh * l / (math.pi * ro ** 2)), sci(rh * l / (math.pi * (6e-3 ** 2 - 4e-3 ** 2)))),
    r'The current flows only through the copper, whose cross-section is a ring: $A=\pi(r_o^2-r_i^2)=\pi[(3.0\times10^{-3})^2-(2.0\times10^{-3})^2]=%s$ m$^2$, $R=\dfrac{\rho l}{A}=%s$ $\Omega$. $%s$: $\pi(r_o-r_i)^2$ used; $%s$: treated as a solid rod; $%s$: diameters used as radii.' % (sci(A), sci(R), sci(rh * l / (math.pi * (ro - ri) ** 2)), sci(rh * l / (math.pi * ro ** 2)), sci(rh * l / (math.pi * (6e-3 ** 2 - 4e-3 ** 2)))),
    keys=[R, rh * l / (math.pi * (ro - ri) ** 2), rh * l / (math.pi * ro ** 2), rh * l / (math.pi * (6e-3 ** 2 - 4e-3 ** 2))]))

# R17 難：串聯兩線電壓比 → 直徑比
ratio = math.sqrt(2 / 3)
c17 = C(r'\draw (0,0) to[R,l={X}] (2.4,0) to[R,l={Y}] (4.4,0) -- (4.4,-1.4) to[battery1] (0,-1.4) -- (0,0);'
        r'\draw (0,0) -- (0,0.9) to[rmeter,t=V] (2.4,0.9) -- (2.4,0); \fill (0,0) circle (1.6pt); \fill (2.4,0) circle (1.6pt);', 1.1)
Q.append(mc(T, 3,
    r'兩條以相同物料製成的金屬線 X 和 Y 串聯後接到電池，如圖所示。X 的長度是 Y 的兩倍。伏特計顯示 X 兩端的電壓是 Y 兩端電壓的 3 倍。X 的直徑與 Y 的直徑之比是多少？',
    r'Two metal wires X and Y made of the same material are connected in series to a battery as shown. The length of X is twice that of Y. The voltmeter shows that the voltage across X is 3 times that across Y. What is the ratio of the diameter of X to that of Y?',
    sf(ratio) + ' : 1', [sf(2 / 3) + ' : 1', sf(math.sqrt(3 / 2)) + ' : 1', '1.50 : 1'],
    r'串聯時電流相同，$V\propto R$，所以 $R_X=3R_Y$。$R\propto\dfrac{l}{d^2}$：$3=2\times\left(\dfrac{d_Y}{d_X}\right)^2$，$\dfrac{d_X}{d_Y}=\sqrt{\dfrac{2}{3}}=%s$。%s : 1 是截面積之比；%s : 1：比例倒轉；1.50 : 1：忽略了平方關係，並把比例倒轉。' % (sf(ratio), sf(2 / 3), sf(math.sqrt(3 / 2))),
    r'In series the current is the same, so $V\propto R$ and $R_X=3R_Y$. $R\propto\dfrac{l}{d^2}$: $3=2\times\left(\dfrac{d_Y}{d_X}\right)^2$, $\dfrac{d_X}{d_Y}=\sqrt{\dfrac{2}{3}}=%s$. %s : 1 is the ratio of areas; %s : 1: ratio inverted; 1.50 : 1: square relation ignored and ratio inverted.' % (sf(ratio), sf(2 / 3), sf(math.sqrt(3 / 2))),
    keys=[ratio, 2 / 3, math.sqrt(1.5), 1.5], fig=c17))

# ---------- SQ ----------
def rig(L):
    lab = {'zh': ('合金線', '米尺'), 'en': ('alloy wire', 'metre rule')}[L]
    b = r'\draw[line width=1.3pt] (0,0) -- (5,0); \fill (0,0) circle (1.8pt); \fill (5,0) circle (1.8pt);'
    b += r'\node[above left] at (0,0) {X}; \node[above right] at (5,0) {Y}; \node[above] at (4.0,0) {%s};' % lab[0]
    b += r'\draw[fill=gray!12] (0,-0.5) rectangle (5,-0.15);'
    for i in range(11):
        b += r'\draw (%g,-0.15) -- (%g,-0.3);' % (0.5 * i, 0.5 * i)
    b += r'\node[right,font=\footnotesize] at (5.05,-0.33) {%s};' % lab[1]
    b += r'\fill (3,0) circle (1.8pt); \node[above right,inner sep=2pt] at (3,0) {C};'
    b += r'\draw (3,0) -- (3,1.5) -- (6.6,1.5) -- (6.6,-1.6);'
    b += r'\draw (0,0) -- (0,0.8) to[rmeter,t=V] (3,0.8); \fill (3,0.8) circle (1.6pt);'
    b += r'\draw (6.6,-1.6) to[rmeter,t=A] (4.6,-1.6) to[vR] (2.4,-1.6) to[battery1] (0.6,-1.6) -- (-0.9,-1.6) -- (-0.9,0) -- (0,0);'
    return C(b, 1.05)


ls_ = [0.20, 0.40, 0.60, 0.80]
Vs = [0.42, 0.85, 1.26, 1.69]
I0, d = 0.30, 0.25e-3
Rs = [v / I0 for v in Vs]
k = [r / l for r, l in zip(Rs, ls_)]
kav = sum(k) / 4
A = math.pi * (d / 2) ** 2
rh = kav * A
tz = table([('$l$ / m', ['0.20', '0.40', '0.60', '0.80']), ('$V$ / V', ['0.42', '0.85', '1.26', '1.69'])], hw=1.6, cw=1.3)
Q.append(sq(T, 2,
    r'一名學生用下圖的裝置量度一種合金的電阻率。合金線 XY 沿米尺拉直，鱷魚夾 C 可夾在合金線上不同位置，X 與 C 之間的長度為 $l$。每次改變 $l$ 後，學生調校變阻器，令安培計的讀數保持為 0.30 A，然後記錄伏特計的讀數 $V$。合金線的直徑為 0.25 mm。結果如下表：',
    r'A student uses the set-up shown to measure the resistivity of an alloy. An alloy wire XY is stretched along a metre rule, and a crocodile clip C can be attached at different points on the wire. The length between X and C is $l$. Each time $l$ is changed, the student adjusts the rheostat so that the ammeter reading stays at 0.30 A and then records the voltmeter reading $V$. The diameter of the wire is 0.25 mm. The results are shown in the table:',
    [P(1, 1, r'求 $l=0.60$ m 時 XC 段的電阻。', r'Find the resistance of section XC when $l=0.60$ m.',
       r'$R=\dfrac{V}{I}=\dfrac{1.26}{0.30}=%s$ $\Omega$ \quad 1A' % sf(Rs[2], 2),
       r'$R=\dfrac{V}{I}=\dfrac{1.26}{0.30}=%s$ $\Omega$ \quad 1A' % sf(Rs[2], 2), '1A'),
     P(2, 3, r'利用表中數據，說明 XC 段的電阻與 $l$ 成正比。', r'Using the data in the table, show that the resistance of XC is directly proportional to $l$.',
       r'各組的 $R$：%s $\Omega$ \quad 1M\\$\dfrac{R}{l}$ 分別為 %s $\Omega$ m$^{-1}$，大致不變，所以 $R\propto l$ \quad 1A' % ('、'.join(sf(r, 3) for r in Rs), '、'.join(sf(x, 3) for x in k)),
       r'$R$ for each set: %s $\Omega$ \quad 1M\\$\dfrac{R}{l}$ = %s $\Omega$ m$^{-1}$, nearly constant, so $R\propto l$ \quad 1A' % (', '.join(sf(r, 3) for r in Rs), ', '.join(sf(x, 3) for x in k)), '1M+1A'),
     P(2, 3, r'求合金的電阻率。', r'Find the resistivity of the alloy.',
       r'$\dfrac{R}{l}$ 平均值 $=%s$ $\Omega$ m$^{-1}$，$A=\pi(0.125\times10^{-3})^2=%s$ m$^2$ \quad 1M\\$\rho=\dfrac{R}{l}\times A=%s$ $\Omega$ m \quad 1A' % (sf(kav), sci(A), sci(rh)),
       r'Mean $\dfrac{R}{l}=%s$ $\Omega$ m$^{-1}$, $A=\pi(0.125\times10^{-3})^2=%s$ m$^2$ \quad 1M\\$\rho=\dfrac{R}{l}\times A=%s$ $\Omega$ m \quad 1A' % (sf(kav), sci(A), sci(rh)), '1M+1A'),
     P(1, 2, r'為何學生要令電流保持在較小的數值？', r'Why does the student keep the current at a small value?',
       r'避免合金線温度上升（電阻率改變），令量得的電阻準確。 \quad 1',
       r'To prevent the temperature of the wire from rising (which changes the resistivity), so that the measured resistance is accurate. \quad 1', '1')],
    fig_zh=rig('zh'), fig_en=rig('en'), zh_after=r'\par' , en_after=r'\par'))
Q[-1]['parts'][0]['fig'] = tz
del Q[-1]['zh_after'], Q[-1]['en_after']

# SQ2 中：螺旋測微計多次量度
ds = [0.36, 0.38, 0.37, 0.36, 0.38]
dav = sum(ds) / 5
l, R = 1.20, 5.20
A = math.pi * (dav / 2 * 1e-3) ** 2
rh = R * A / l
l2 = 2.0 / R * l
t2z = table([('位置', ['1', '2', '3', '4', '5']), ('$d$ / mm', ['%.2f' % x for x in ds])], hw=1.6, cw=1.1)
t2e = table([('position', ['1', '2', '3', '4', '5']), ('$d$ / mm', ['%.2f' % x for x in ds])], hw=1.8, cw=1.1)
Q.append(sq(T, 2,
    r'一名學生用螺旋測微計在一條康銅線上五個不同位置量度直徑 $d$，每個位置都在兩個互相垂直的方向量度後取平均值，結果如下表。他又量得長 1.20 m 的一段康銅線的電阻為 5.20 $\Omega$。',
    r'A student uses a micrometer screw gauge to measure the diameter $d$ of a constantan wire at five different positions. At each position, he measures in two perpendicular directions and takes the average. The results are shown in the table. He also finds that a 1.20 m length of the wire has a resistance of 5.20 $\Omega$.',
    [P(1, 1, r'求康銅線直徑的平均值。', r'Find the mean diameter of the wire.',
       r'$\bar d=\dfrac{0.36+0.38+0.37+0.36+0.38}{5}=%s$ mm \quad 1A' % sf(dav, 3),
       r'$\bar d=\dfrac{0.36+0.38+0.37+0.36+0.38}{5}=%s$ mm \quad 1A' % sf(dav, 3), '1A'),
     P(1, 2, r'為何要在不同位置及不同方向量度直徑？', r'Why is the diameter measured at different positions and in different directions?',
       r'導線各處的粗幼可能不均勻，截面也未必是正圓形；取平均值可減少誤差。 \quad 1',
       r'The wire may not be uniform along its length and its cross-section may not be perfectly circular; taking an average reduces the error. \quad 1', '1'),
     P(2, 3, r'求康銅的電阻率。', r'Find the resistivity of constantan.',
       r'$A=\pi\left(\dfrac{%s\times10^{-3}}{2}\right)^2=%s$ m$^2$ \quad 1M\\$\rho=\dfrac{RA}{l}=\dfrac{(5.20)(%s)}{1.20}=%s$ $\Omega$ m \quad 1A' % (sf(dav, 3), sci(A), sci(A), sci(rh)),
       r'$A=\pi\left(\dfrac{%s\times10^{-3}}{2}\right)^2=%s$ m$^2$ \quad 1M\\$\rho=\dfrac{RA}{l}=\dfrac{(5.20)(%s)}{1.20}=%s$ $\Omega$ m \quad 1A' % (sf(dav, 3), sci(A), sci(A), sci(rh)), '1M+1A'),
     P(1, 2, r'要從這條康銅線剪出一段電阻為 2.0 $\Omega$ 的導線，應剪多長？', r'What length of this wire should be cut to obtain a resistance of 2.0 $\Omega$?',
       r'$l=1.20\times\dfrac{2.0}{5.20}=%s$ m \quad 1A' % sf(l2, 3),
       r'$l=1.20\times\dfrac{2.0}{5.20}=%s$ m \quad 1A' % sf(l2, 3), '1A')],
    fig_zh=t2z, fig_en=t2e))

# SQ3 難：R 對 1/d² 線圖
lw = 0.50
slope = 14.0 / 20  # Ω per mm^-2
rh = slope * math.pi / (4 * lw * 1e6)
R30 = slope * (1 / 0.30 ** 2)
g3 = graph(25, 20, 5, 4, 5, 5, 0.2, r'$\dfrac{1}{d^2}$ / mm$^{-2}$', r'$R$ / $\Omega$', [([(0, 0), (25, 17.5)], 'thick')], marks=[(20, 14)])
Q.append(sq(T, 3,
    r'一名學生把多條長度同為 0.50 m、直徑 $d$ 不同的鎳鉻線逐一接入電路，量度它們的電阻 $R$。他繪畫 $R$ 對 $\dfrac{1}{d^2}$ 的線圖，如下圖所示。',
    r'A student connects several nichrome wires, each 0.50 m long but with different diameters $d$, into a circuit one at a time and measures their resistances $R$. He plots a graph of $R$ against $\dfrac{1}{d^2}$ as shown.',
    [P(1, 2, r'以 $\rho$、$l$ 和 $d$ 寫出 $R$ 的表達式，並解釋為何線圖是一條穿過原點的直線。', r'Write an expression for $R$ in terms of $\rho$, $l$ and $d$, and explain why the graph is a straight line through the origin.',
       r'$R=\dfrac{\rho l}{\pi(d/2)^2}=\dfrac{4\rho l}{\pi}\cdot\dfrac{1}{d^2}$；$\rho$、$l$ 不變，所以 $R\propto\dfrac{1}{d^2}$。 \quad 1',
       r'$R=\dfrac{\rho l}{\pi(d/2)^2}=\dfrac{4\rho l}{\pi}\cdot\dfrac{1}{d^2}$; $\rho$ and $l$ are constant, so $R\propto\dfrac{1}{d^2}$. \quad 1', '1'),
     P(2, 3, r'由線圖求鎳鉻的電阻率。', r'Find the resistivity of nichrome from the graph.',
       r'斜率 $=\dfrac{14}{20}=0.70$ $\Omega$ mm$^2=0.70\times10^{-6}$ $\Omega$ m$^2$ \quad 1M\\$\rho=\dfrac{\pi\times\text{斜率}}{4l}=\dfrac{\pi(0.70\times10^{-6})}{4(0.50)}=%s$ $\Omega$ m \quad 1A' % sci(rh),
       r'Gradient $=\dfrac{14}{20}=0.70$ $\Omega$ mm$^2=0.70\times10^{-6}$ $\Omega$ m$^2$ \quad 1M\\$\rho=\dfrac{\pi\times\text{gradient}}{4l}=\dfrac{\pi(0.70\times10^{-6})}{4(0.50)}=%s$ $\Omega$ m \quad 1A' % sci(rh), '1M+1A'),
     P(1, 2, r'預測一條長 0.50 m、直徑 0.30 mm 的鎳鉻線的電阻。', r'Predict the resistance of a nichrome wire 0.50 m long with a diameter of 0.30 mm.',
       r'$\dfrac{1}{d^2}=\dfrac{1}{0.30^2}=%s$ mm$^{-2}$，$R=0.70\times%s=%s$ $\Omega$ \quad 1A' % (sf(1 / 0.09, 3), sf(1 / 0.09, 3), sf(R30, 3)),
       r'$\dfrac{1}{d^2}=\dfrac{1}{0.30^2}=%s$ mm$^{-2}$, $R=0.70\times%s=%s$ $\Omega$ \quad 1A' % (sf(1 / 0.09, 3), sf(1 / 0.09, 3), sf(R30, 3)), '1A'),
     P(2, 3, r'後來發現每條鎳鉻線接入電路的長度其實只有 0.48 m，但學生計算時用了 0.50 m。他求得的電阻率比真實值大還是小？試加以解釋。', r'It is later found that the length of each wire connected in the circuit was actually only 0.48 m, but the student used 0.50 m in the calculation. Is his value of resistivity larger or smaller than the true value? Explain.',
       r'$\rho=\dfrac{\pi\times\text{斜率}}{4l}$，斜率是實驗量得的，不受影響 \quad 1\\真實 $l$ 較小，真實 $\rho$ 較大，所以他求得的值偏小。 \quad 1',
       r'$\rho=\dfrac{\pi\times\text{gradient}}{4l}$; the gradient comes from the measurements and is not affected \quad 1\\The true $l$ is smaller, so the true $\rho$ is larger; his value is smaller than the true value. \quad 1', '1+1')],
    fig=g3))

# SQ4 易：扁平發熱帶
w, t, rh = 1.5e-3, 0.10e-3, 1.1e-6
A = w * t
R6 = rh * 0.60 / A
l11 = 11 * A / rh
Q.append(sq(T, 1,
    r'電暖爐的發熱元件用一條扁平的鎳鉻帶製成。鎳鉻帶的截面是長方形，闊 1.5 mm，厚 0.10 mm。鎳鉻的電阻率為 $1.1\times10^{-6}$ $\Omega$ m。',
    r'The heating element of a heater is made of a flat nichrome strip. The cross-section of the strip is a rectangle 1.5 mm wide and 0.10 mm thick. The resistivity of nichrome is $1.1\times10^{-6}$ $\Omega$ m.',
    [P(1, 1, r'求鎳鉻帶的截面積（以 m$^2$ 為單位）。', r'Find the cross-sectional area of the strip in m$^2$.',
       r'$A=(1.5\times10^{-3})(0.10\times10^{-3})=%s$ m$^2$ \quad 1A' % sci(A, 2),
       r'$A=(1.5\times10^{-3})(0.10\times10^{-3})=%s$ m$^2$ \quad 1A' % sci(A, 2), '1A'),
     P(2, 2, r'求長 0.60 m 的鎳鉻帶的電阻。', r'Find the resistance of a 0.60 m length of the strip.',
       r'$R=\dfrac{\rho l}{A}=\dfrac{(1.1\times10^{-6})(0.60)}{%s}$ \quad 1M\\$=%s$ $\Omega$ \quad 1A' % (sci(A, 2), sf(R6, 2)),
       r'$R=\dfrac{\rho l}{A}=\dfrac{(1.1\times10^{-6})(0.60)}{%s}$ \quad 1M\\$=%s$ $\Omega$ \quad 1A' % (sci(A, 2), sf(R6, 2)), '1M+1A'),
     P(1, 2, r'發熱元件的電阻須為 11 $\Omega$。需要多長的鎳鉻帶？', r'The heating element must have a resistance of 11 $\Omega$. What length of strip is needed?',
       r'$l=\dfrac{RA}{\rho}=\dfrac{(11)(%s)}{1.1\times10^{-6}}=%s$ m \quad 1A' % (sci(A, 2), sf(l11, 2)),
       r'$l=\dfrac{RA}{\rho}=\dfrac{(11)(%s)}{1.1\times10^{-6}}=%s$ m \quad 1A' % (sci(A, 2), sf(l11, 2)), '1A')]))

# SQ5 中：鉛筆線
rh, l, w, R = 4.0e-5, 0.080, 5.0e-3, 1600
t = rh * l / (R * w)
R2 = R * (0.040 / l) * (w / 10e-3)
def pencil(L):
    lab = {'zh': ('紙', '石墨線', '萬用電錶'), 'en': ('paper', 'graphite line', 'multimeter')}[L]
    b = r'\begin{tikzpicture}[font=\small,>={Stealth[length=2mm]}]'
    b += r'\draw (-0.6,-1.0) rectangle (7.4,1.3); \node[above left] at (7.4,-1.0) {%s};' % lab[0]
    b += r'\fill[gray!70] (0,0) rectangle (6,0.5); \node[above] at (3,0.5) {%s};' % lab[1]
    b += r'\draw[<->] (0,-0.35) -- (6,-0.35) node[midway,below] {8.0 cm};'
    b += r'\draw[<->] (6.3,0) -- (6.3,0.5); \node[right] at (6.3,0.25) {5.0 mm};'
    b += r'\draw[thick] (0.15,0.25) -- (2.2,2.2); \draw[thick] (5.85,0.25) -- (3.8,2.2);'
    b += r'\draw[thick,fill=white] (1.9,2.2) rectangle (4.1,2.9); \node at (3,2.55) {%s};' % lab[2]
    return b + r'\end{tikzpicture}'
Q.append(sq(T, 2,
    r'一名學生用鉛筆在紙上畫了一條均勻的長方形石墨線，長 8.0 cm，闊 5.0 mm。用萬用電錶量得石墨線兩端之間的電阻為 1.6 k$\Omega$。假設石墨線的電阻率為 $4.0\times10^{-5}$ $\Omega$ m。',
    r'A student uses a pencil to draw a uniform rectangular graphite line on paper, 8.0 cm long and 5.0 mm wide. A multimeter shows that the resistance between the two ends of the line is 1.6 k$\Omega$. Assume that the resistivity of the graphite line is $4.0\times10^{-5}$ $\Omega$ m.',
    [P(2, 3, r'求石墨線的厚度。', r'Find the thickness of the graphite line.',
       r'$R=\dfrac{\rho l}{wt}$，$t=\dfrac{\rho l}{Rw}=\dfrac{(4.0\times10^{-5})(0.080)}{(1600)(5.0\times10^{-3})}$ \quad 1M\\$=%s$ m \quad 1A' % sci(t, 2),
       r'$R=\dfrac{\rho l}{wt}$, $t=\dfrac{\rho l}{Rw}=\dfrac{(4.0\times10^{-5})(0.080)}{(1600)(5.0\times10^{-3})}$ \quad 1M\\$=%s$ m \quad 1A' % sci(t, 2), '1M+1A'),
     P(2, 2, r'學生用同一枝鉛筆畫另一條厚度相同、長 4.0 cm、闊 10 mm 的石墨線。預測它的電阻。', r'The student uses the same pencil to draw another line of the same thickness, 4.0 cm long and 10 mm wide. Predict its resistance.',
       r'$R\propto\dfrac{l}{w}$：$R^{\prime}=1600\times\dfrac{4.0}{8.0}\times\dfrac{5.0}{10}$ \quad 1M\\$=%s$ $\Omega$ \quad 1A' % sf(R2, 2),
       r'$R\propto\dfrac{l}{w}$: $R^{\prime}=1600\times\dfrac{4.0}{8.0}\times\dfrac{5.0}{10}$ \quad 1M\\$=%s$ $\Omega$ \quad 1A' % sf(R2, 2), '1M+1A'),
     P(1, 2, r'學生用鉛筆在第一條石墨線上再塗多一層。石墨線的電阻會怎樣改變？試加以解釋。', r'The student shades over the first line again with the pencil. How does the resistance of the line change? Explain.',
       r'電阻減小：石墨層較厚，截面積增大，而 $R\propto\dfrac{1}{A}$。 \quad 1',
       r'The resistance decreases: the graphite layer is thicker, so the cross-sectional area increases, and $R\propto\dfrac{1}{A}$. \quad 1', '1')],
    fig_zh=pencil('zh'), fig_en=pencil('en')))

# SQ6 難：剪開、扭合、熔化重鑄
R0 = 24.0
Q.append(sq(T, 3,
    r'一條均勻金屬線的電阻為 24 $\Omega$。假設在以下各情況中，金屬的電阻率不變。',
    r'A uniform metal wire has a resistance of 24 $\Omega$. Assume that the resistivity of the metal is unchanged in each of the following cases.',
    [P(1, 1, r'把金屬線剪成長度相等的 3 段。求每段的電阻。', r'The wire is cut into 3 pieces of equal length. Find the resistance of each piece.',
       r'$R\propto l$：$\dfrac{24}{3}=8.0$ $\Omega$ \quad 1A', r'$R\propto l$: $\dfrac{24}{3}=8.0$ $\Omega$ \quad 1A', '1A'),
     P(2, 2, r'把這 3 段並排扭在一起，兩端對齊，成為一條較粗的導線。求它的電阻。', r'The 3 pieces are twisted together side by side with their ends aligned, forming a thicker conductor. Find its resistance.',
       r'長度為原來的 $\dfrac{1}{3}$，截面積為一段的 3 倍（相當於 3 段並聯） \quad 1M\\$R=\dfrac{8.0}{3}=%s$ $\Omega$ \quad 1A' % sf(8 / 3, 3),
       r'Length is $\dfrac{1}{3}$ of the original and the area is 3 times that of one piece (equivalent to 3 pieces in parallel) \quad 1M\\$R=\dfrac{8.0}{3}=%s$ $\Omega$ \quad 1A' % sf(8 / 3, 3), '1M+1A'),
     P(3, 3, r'另一條相同的原金屬線（24 $\Omega$）被熔化，重新鑄成一條直徑為原來一半的均勻金屬線。求新金屬線的電阻，並解釋為何電阻的增加遠多於 2 倍。', r'Another identical original wire (24 $\Omega$) is melted and recast into a uniform wire whose diameter is half the original. Find the resistance of the new wire and explain why the resistance increases by much more than 2 times.',
       r'直徑減半：$A$ 變為 $\dfrac{1}{4}$；體積不變，$l$ 變為 4 倍 \quad 1M\\$R=24\times4\times4=384$ $\Omega$ \quad 1A\\長度增加和截面積減小都令電阻增大，兩者效果相乘。 \quad 1',
       r'Diameter halved: $A$ becomes $\dfrac{1}{4}$; constant volume, so $l$ becomes 4 times \quad 1M\\$R=24\times4\times4=384$ $\Omega$ \quad 1A\\Both the increase in length and the decrease in area increase the resistance, and their effects multiply. \quad 1', '1M+1A+1')]))

# SQ7 中：三種物料比較
mats = [('P', '銅', 'copper', 1.7e-8, 5.0, 0.50), ('Q', '鎳鉻', 'nichrome', 1.1e-6, 0.50, 0.50), ('R', '康銅', 'constantan', 4.9e-7, 1.0, 0.25)]
Rm = {m[0]: m[3] * m[4] / (math.pi * (m[5] * 1e-3 / 2) ** 2) for m in mats}
t7z = table([('導線', ['P', 'Q', 'R']), ('物料', ['銅', '鎳鉻', '康銅']), (r'$\rho$ / $\Omega$ m', [r'$1.7\times10^{-8}$', r'$1.1\times10^{-6}$', r'$4.9\times10^{-7}$']),
             ('長度 / m', ['5.0', '0.50', '1.0']), ('直徑 / mm', ['0.50', '0.50', '0.25'])], hw=2.2, cw=2.0)
t7e = table([('wire', ['P', 'Q', 'R']), ('material', ['copper', 'nichrome', 'constantan']), (r'$\rho$ / $\Omega$ m', [r'$1.7\times10^{-8}$', r'$1.1\times10^{-6}$', r'$4.9\times10^{-7}$']),
             ('length / m', ['5.0', '0.50', '1.0']), ('diameter / mm', ['0.50', '0.50', '0.25'])], hw=2.6, cw=2.0)
Q.append(sq(T, 2,
    r'下表列出三條導線 P、Q、R 的資料。',
    r'The table gives information about three wires P, Q and R.',
    [P(3, 4, r'計算每條導線的電阻。', r'Calculate the resistance of each wire.',
       r'$A_P=A_Q=\pi(0.25\times10^{-3})^2=%s$ m$^2$，$A_R=%s$ m$^2$ \quad 1M\\$R_P=%s$ $\Omega$，$R_Q=%s$ $\Omega$ \quad 1A\\$R_R=%s$ $\Omega$ \quad 1A' % (sci(math.pi * 0.25e-3 ** 2), sci(math.pi * 0.125e-3 ** 2), sf(Rm['P']), sf(Rm['Q']), sf(Rm['R'])),
       r'$A_P=A_Q=\pi(0.25\times10^{-3})^2=%s$ m$^2$, $A_R=%s$ m$^2$ \quad 1M\\$R_P=%s$ $\Omega$, $R_Q=%s$ $\Omega$ \quad 1A\\$R_R=%s$ $\Omega$ \quad 1A' % (sci(math.pi * 0.25e-3 ** 2), sci(math.pi * 0.125e-3 ** 2), sf(Rm['P']), sf(Rm['Q']), sf(Rm['R'])), '1M+1A+1A'),
     P(1, 2, r'P 雖然最長，電阻卻最小。試解釋。', r'P is the longest, yet its resistance is the smallest. Explain.',
       r'銅的電阻率比另外兩種物料小得多（約小 30–65 倍），足以抵消長度較長的影響。 \quad 1',
       r'The resistivity of copper is much smaller than that of the other two materials (about 30–65 times smaller), which outweighs the effect of the greater length. \quad 1', '1'),
     P(1, 2, r'把 Q 和 R 串聯後接到電池。哪條導線兩端的電壓較大？', r'Q and R are connected in series to a battery. Across which wire is the voltage larger?',
       r'R：串聯時電流相同，$V=IR$，R 的電阻較大。 \quad 1', r'R: in series the current is the same and $V=IR$; R has the larger resistance. \quad 1', '1')],
    fig_zh=t7z, fig_en=t7e))
assert Rm['P'] < Rm['Q'] < Rm['R']

# SQ8 易：銅匯流排
rc, ra, L_, w, t = 1.7e-8, 2.8e-8, 3.0, 20e-3, 5.0e-3
A = w * t
R = rc * L_ / A
Aa = ra * L_ / R
ta = Aa / w
def bar(L):
    b = r'\begin{tikzpicture}[font=\small,>={Stealth[length=2mm]}]'
    b += r'\draw[fill=gray!15] (0,0) -- (6,0) -- (6,0.35) -- (0,0.35) -- cycle;'
    b += r'\draw[fill=gray!30] (6,0) -- (6.6,0.5) -- (6.6,0.85) -- (6,0.35) -- cycle;'
    b += r'\draw[fill=gray!5] (0,0.35) -- (6,0.35) -- (6.6,0.85) -- (0.6,0.85) -- cycle;'
    b += r'\draw[<->] (0,-0.3) -- (6,-0.3) node[midway,below] {3.0 m};'
    b += r'\draw[<->] (6.15,-0.1) -- (6.75,0.4) node[midway,right] {20 mm};'
    b += r'\draw[<->] (6.95,0.5) -- (6.95,0.85) node[midway,right] {5.0 mm};'
    return b + r'\end{tikzpicture}'
Q.append(sq(T, 1,
    r'配電箱內用一條長方體銅匯流排輸送大電流。匯流排長 3.0 m，截面闊 20 mm、厚 5.0 mm（圖不按比例）。電流沿匯流排的長度方向流動。銅的電阻率為 $1.7\times10^{-8}$ $\Omega$ m，鋁的電阻率為 $2.8\times10^{-8}$ $\Omega$ m。',
    r'A rectangular copper bus bar carries a large current in a distribution board. The bar is 3.0 m long and its cross-section is 20 mm wide and 5.0 mm thick (not to scale). The current flows along the length of the bar. The resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m and that of aluminium is $2.8\times10^{-8}$ $\Omega$ m.',
    [P(2, 2, r'求銅匯流排的電阻。', r'Find the resistance of the copper bus bar.',
       r'$A=(20\times10^{-3})(5.0\times10^{-3})=%s$ m$^2$ \quad 1M\\$R=\dfrac{\rho l}{A}=%s$ $\Omega$ \quad 1A' % (sci(A, 2), sci(R, 2)),
       r'$A=(20\times10^{-3})(5.0\times10^{-3})=%s$ m$^2$ \quad 1M\\$R=\dfrac{\rho l}{A}=%s$ $\Omega$ \quad 1A' % (sci(A, 2), sci(R, 2)), '1M+1A'),
     P(2, 2, r'若改用長度和闊度相同的鋁匯流排，而電阻要與銅匯流排相同，鋁匯流排要多厚？', r'If an aluminium bar of the same length and width is used instead, with the same resistance as the copper bar, how thick must it be?',
       r'$R$、$l$ 相同，$A\propto\rho$：$A_{\text{鋁}}=%s\times\dfrac{2.8}{1.7}=%s$ m$^2$ \quad 1M\\厚度 $=\dfrac{%s}{20\times10^{-3}}=%s$ mm \quad 1A' % (sci(A, 2), sci(Aa), sci(Aa), sf(ta * 1e3, 3)),
       r'Same $R$ and $l$, $A\propto\rho$: $A_{\text{Al}}=%s\times\dfrac{2.8}{1.7}=%s$ m$^2$ \quad 1M\\Thickness $=\dfrac{%s}{20\times10^{-3}}=%s$ mm \quad 1A' % (sci(A, 2), sci(Aa), sci(Aa), sf(ta * 1e3, 3)), '1M+1A')],
    fig_zh=bar('zh'), fig_en=bar('en')))

# SQ9 難：拉伸感應器
l0, R0 = 0.20, 800
R25 = R0 * (0.25 / l0) ** 2
l1 = l0 * math.sqrt(1000 / R0)
Q.append(sq(T, 3,
    r'一條幼橡膠管內注滿導電液體，兩端封上金屬電極，用作拉伸感應器。未拉伸時，管內液柱長 0.20 m，電阻為 800 $\Omega$。拉伸橡膠管時，液柱變長變幼，但液體的體積和電阻率保持不變，液柱維持均勻。',
    r'A thin rubber tube is filled with a conducting liquid and sealed with metal electrodes at both ends. It is used as a stretch sensor. When unstretched, the liquid column is 0.20 m long and has a resistance of 800 $\Omega$. When the tube is stretched, the column becomes longer and thinner, but the volume and resistivity of the liquid stay constant and the column remains uniform.',
    [P(2, 3, r'證明液柱的電阻 $R$ 與它的長度 $l$ 的平方成正比。', r'Show that the resistance $R$ of the liquid column is directly proportional to the square of its length $l$.',
       r'體積 $V=lA$ 不變，$A=\dfrac{V}{l}$ \quad 1M\\$R=\dfrac{\rho l}{A}=\dfrac{\rho l^2}{V}\propto l^2$ \quad 1',
       r'Volume $V=lA$ is constant, so $A=\dfrac{V}{l}$ \quad 1M\\$R=\dfrac{\rho l}{A}=\dfrac{\rho l^2}{V}\propto l^2$ \quad 1', '1M+1'),
     P(1, 1, r'求液柱長 0.25 m 時的電阻。', r'Find the resistance when the column is 0.25 m long.',
       r'$R=800\times\left(\dfrac{0.25}{0.20}\right)^2=%s$ $\Omega$ \quad 1A' % sf(R25, 3),
       r'$R=800\times\left(\dfrac{0.25}{0.20}\right)^2=%s$ $\Omega$ \quad 1A' % sf(R25, 3), '1A'),
     P(2, 2, r'感應器的電阻讀數為 1000 $\Omega$。求橡膠管被拉長了多少。', r'The sensor reads 1000 $\Omega$. Find the extension of the tube.',
       r'$l=0.20\sqrt{\dfrac{1000}{800}}=%s$ m \quad 1M\\伸長 $=%s$ m（%s cm） \quad 1A' % (sf(l1, 3), sf(l1 - l0, 3), sf((l1 - l0) * 100, 3)),
       r'$l=0.20\sqrt{\dfrac{1000}{800}}=%s$ m \quad 1M\\Extension $=%s$ m (%s cm) \quad 1A' % (sf(l1, 3), sf(l1 - l0, 3), sf((l1 - l0) * 100, 3)), '1M+1A'),
     P(1, 2, r'一名學生認為液柱長 0.25 m 時，電阻應為 $800\times\dfrac{0.25}{0.20}=1000$ $\Omega$。指出他的錯誤。', r'A student claims that when the column is 0.25 m long, its resistance should be $800\times\dfrac{0.25}{0.20}=1000$ $\Omega$. Point out his mistake.',
       r'他忽略了液柱拉長時截面積同時減小（$A\propto\dfrac{1}{l}$），電阻因此再增大。 \quad 1',
       r'He ignores that the cross-sectional area decreases as the column lengthens ($A\propto\dfrac{1}{l}$), which increases the resistance further. \quad 1', '1')]))

# SQ10 中：R–l 線圖有截距
d = 0.32e-3
A = math.pi * (d / 2) ** 2
gr = (14.5 - 0.5) / 1.0
rh = gr * A
g10 = graph(1.0, 16, 5, 8, 5, 4, 0.16, r'$l$ / m', r'$R$ / $\Omega$', [([(0, 0.5), (1.0, 14.5)], 'thick')],
            xt=['0', '0.2', '0.4', '0.6', '0.8', '1.0'], yt=['0', '2', '4', '6', '8', '10', '12', '14', '16'])
Q.append(sq(T, 2,
    r'一名學生量度一條直徑為 0.32 mm 的均勻合金線上不同長度 $l$ 的電阻 $R$（包括連接導線及鱷魚夾），並繪畫下圖的 $R$–$l$ 線圖。',
    r'A student measures the resistance $R$ (including the connecting leads and crocodile clips) of different lengths $l$ of a uniform alloy wire of diameter 0.32 mm, and plots the $R$–$l$ graph shown.',
    [P(1, 2, r'線圖不經過原點。試提出一個原因。', r'The graph does not pass through the origin. Suggest a reason.',
       r'連接導線及鱷魚夾與合金線之間的接觸點也有電阻（約 0.5 $\Omega$）。 \quad 1',
       r'The connecting leads and the contacts between the clips and the wire also have resistance (about 0.5 $\Omega$). \quad 1', '1'),
     P(1, 1, r'求線圖的斜率。', r'Find the gradient of the graph.',
       r'斜率 $=\dfrac{14.5-0.5}{1.0-0}=%s$ $\Omega$ m$^{-1}$ \quad 1A' % sf(gr, 3), r'Gradient $=\dfrac{14.5-0.5}{1.0-0}=%s$ $\Omega$ m$^{-1}$ \quad 1A' % sf(gr, 3), '1A'),
     P(2, 3, r'求合金的電阻率。', r'Find the resistivity of the alloy.',
       r'斜率 $=\dfrac{\rho}{A}$，$A=\pi(0.16\times10^{-3})^2=%s$ m$^2$ \quad 1M\\$\rho=%s\times%s=%s$ $\Omega$ m \quad 1A' % (sci(A), sf(gr, 3), sci(A), sci(rh)),
       r'Gradient $=\dfrac{\rho}{A}$, $A=\pi(0.16\times10^{-3})^2=%s$ m$^2$ \quad 1M\\$\rho=%s\times%s=%s$ $\Omega$ m \quad 1A' % (sci(A), sf(gr, 3), sci(A), sci(rh)), '1M+1A'),
     P(2, 2, r'學生改用同一合金、直徑為 0.64 mm 的合金線重做實驗，接線不變。描述新線圖與原線圖有何不同。', r'The student repeats the experiment with a wire of the same alloy of diameter 0.64 mm, using the same leads. Describe how the new graph differs from the original one.',
       r'截距不變（仍約 0.5 $\Omega$） \quad 1\\截面積為 4 倍，斜率變為原來的 $\dfrac{1}{4}$（%s $\Omega$ m$^{-1}$） \quad 1' % sf(gr / 4, 2),
       r'Same intercept (still about 0.5 $\Omega$) \quad 1\\Area is 4 times, so the gradient becomes $\dfrac{1}{4}$ of the original (%s $\Omega$ m$^{-1}$) \quad 1' % sf(gr / 4, 2), '1+1')],
    fig=g10))

# ---------- S ----------
rh, l, Amm = 2.8e-8, 50, 2.5
R = rh * l / (Amm * 1e-6)
Q.append(S(T, 1, 2, 3,
    r'一條長 50 m 的鋁線截面積為 2.5 mm$^2$。鋁的電阻率為 $2.8\times10^{-8}$ $\Omega$ m。求鋁線的電阻。',
    r'An aluminium wire 50 m long has a cross-sectional area of 2.5 mm$^2$. The resistivity of aluminium is $2.8\times10^{-8}$ $\Omega$ m. Find the resistance of the wire.',
    r'$A=2.5\times10^{-6}$ m$^2$ \quad 1M\\$R=\dfrac{\rho l}{A}=\dfrac{(2.8\times10^{-8})(50)}{2.5\times10^{-6}}=%s$ $\Omega$ \quad 1A' % sf(R, 2),
    r'$A=2.5\times10^{-6}$ m$^2$ \quad 1M\\$R=\dfrac{\rho l}{A}=\dfrac{(2.8\times10^{-8})(50)}{2.5\times10^{-6}}=%s$ $\Omega$ \quad 1A' % sf(R, 2)))

R, l, d = 6.0, 1.2, 0.30e-3
A = math.pi * (d / 2) ** 2
rh = R * A / l
Q.append(S(T, 1, 2, 3,
    r'一條長 1.2 m、直徑 0.30 mm 的合金線電阻為 6.0 $\Omega$。求合金的電阻率。',
    r'An alloy wire 1.2 m long with a diameter of 0.30 mm has a resistance of 6.0 $\Omega$. Find the resistivity of the alloy.',
    r'$A=\pi(0.15\times10^{-3})^2=%s$ m$^2$ \quad 1M\\$\rho=\dfrac{RA}{l}=%s$ $\Omega$ m \quad 1A' % (sci(A), sci(rh)),
    r'$A=\pi(0.15\times10^{-3})^2=%s$ m$^2$ \quad 1M\\$\rho=\dfrac{RA}{l}=%s$ $\Omega$ m \quad 1A' % (sci(A), sci(rh))))

rh, A, R = 4.9e-7, 1.0e-7, 15
l = R * A / rh
Q.append(S(T, 1, 2, 3,
    r'要用截面積為 $1.0\times10^{-7}$ m$^2$ 的康銅線製造一個 15 $\Omega$ 的電阻器。康銅的電阻率為 $4.9\times10^{-7}$ $\Omega$ m。需要多長的康銅線？',
    r'A 15 $\Omega$ resistor is to be made from constantan wire of cross-sectional area $1.0\times10^{-7}$ m$^2$. The resistivity of constantan is $4.9\times10^{-7}$ $\Omega$ m. What length of wire is needed?',
    r'$l=\dfrac{RA}{\rho}=\dfrac{(15)(1.0\times10^{-7})}{4.9\times10^{-7}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(l, 3),
    r'$l=\dfrac{RA}{\rho}=\dfrac{(15)(1.0\times10^{-7})}{4.9\times10^{-7}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(l, 3)))

Q.append(S(T, 2, 2, 3,
    r'導線 X 和 Y 以相同物料製成。Y 的長度是 X 的 3 倍，直徑是 X 的一半。X 的電阻為 2.0 $\Omega$。求 Y 的電阻。',
    r'Wires X and Y are made of the same material. Y is 3 times as long as X and has half the diameter of X. The resistance of X is 2.0 $\Omega$. Find the resistance of Y.',
    r'$R\propto\dfrac{l}{d^2}$：$\dfrac{R_Y}{R_X}=3\times2^2=12$ \quad 1M\\$R_Y=24$ $\Omega$ \quad 1A',
    r'$R\propto\dfrac{l}{d^2}$: $\dfrac{R_Y}{R_X}=3\times2^2=12$ \quad 1M\\$R_Y=24$ $\Omega$ \quad 1A'))

m, dens, R, rh = 17.8e-3, 8900, 0.68, 1.7e-8
V = m / dens
l = math.sqrt(R * V / rh)
Q.append(S(T, 3, 3, 4,
    r'一卷銅線的質量為 17.8 g，整卷銅線兩端之間的電阻為 0.68 $\Omega$。銅的密度為 8900 kg m$^{-3}$，電阻率為 $1.7\times10^{-8}$ $\Omega$ m。求銅線的長度。',
    r'A reel of copper wire has a mass of 17.8 g, and the resistance between the two ends of the whole wire is 0.68 $\Omega$. The density of copper is 8900 kg m$^{-3}$ and its resistivity is $1.7\times10^{-8}$ $\Omega$ m. Find the length of the wire.',
    r'$V=\dfrac{17.8\times10^{-3}}{8900}=%s$ m$^3$ \quad 1M\\$R=\dfrac{\rho l}{A}=\dfrac{\rho l^2}{V}$，$l=\sqrt{\dfrac{RV}{\rho}}$ \quad 1M\\$l=%s$ m \quad 1A' % (sci(V, 2), sf(l, 3)),
    r'$V=\dfrac{17.8\times10^{-3}}{8900}=%s$ m$^3$ \quad 1M\\$R=\dfrac{\rho l}{A}=\dfrac{\rho l^2}{V}$, $l=\sqrt{\dfrac{RV}{\rho}}$ \quad 1M\\$l=%s$ m \quad 1A' % (sci(V, 2), sf(l, 3))))

gr, rh = 5.6, 1.1e-6
A = rh / gr
d = 2 * math.sqrt(A / math.pi)
Q.append(S(T, 2, 3, 4,
    r'在量度電阻率的實驗中，一條鎳鉻線的 $R$–$l$ 線圖是一條穿過原點的直線，斜率為 5.6 $\Omega$ m$^{-1}$。鎳鉻的電阻率為 $1.1\times10^{-6}$ $\Omega$ m。求鎳鉻線的直徑。',
    r'In a resistivity experiment, the $R$–$l$ graph of a nichrome wire is a straight line through the origin with a gradient of 5.6 $\Omega$ m$^{-1}$. The resistivity of nichrome is $1.1\times10^{-6}$ $\Omega$ m. Find the diameter of the wire.',
    r'斜率 $=\dfrac{\rho}{A}$，$A=\dfrac{1.1\times10^{-6}}{5.6}=%s$ m$^2$ \quad 1M\\$d=2\sqrt{\dfrac{A}{\pi}}$ \quad 1M\\$=%s$ m（%s mm） \quad 1A' % (sci(A), sci(d), sf(d * 1e3, 3)),
    r'Gradient $=\dfrac{\rho}{A}$, $A=\dfrac{1.1\times10^{-6}}{5.6}=%s$ m$^2$ \quad 1M\\$d=2\sqrt{\dfrac{A}{\pi}}$ \quad 1M\\$=%s$ m (%s mm) \quad 1A' % (sci(A), sci(d), sf(d * 1e3, 3))))

Q.append(S(T, 2, 2, 3,
    r'一條電阻為 10 $\Omega$ 的均勻金屬線被均勻地拉長至原來長度的 1.5 倍。假設體積和電阻率不變，求新的電阻。',
    r'A uniform metal wire of resistance 10 $\Omega$ is stretched uniformly to 1.5 times its original length. Assuming the volume and resistivity are unchanged, find the new resistance.',
    r'$l$ 變為 1.5 倍，$A$ 變為 $\dfrac{1}{1.5}$ 倍，$R\propto\dfrac{l}{A}$ \quad 1M\\$R=10\times1.5^2=%s$ $\Omega$ \quad 1A' % sf(22.5, 3),
    r'$l$ becomes 1.5 times and $A$ becomes $\dfrac{1}{1.5}$ times; $R\propto\dfrac{l}{A}$ \quad 1M\\$R=10\times1.5^2=%s$ $\Omega$ \quad 1A' % sf(22.5, 3)))

# =====================================================================
# I–V 特性曲線 iv
# =====================================================================
T = 'iv'
LA = [(0, 0), (1, 0.20), (2, 0.34), (3, 0.44), (4, 0.52), (5, 0.58), (6, 0.62)]   # 燈泡 A：V/V, I/A
LAd = dict(LA)


def gLA(extra_curves=(), marks=()):
    return graph(7, 0.7, 7, 7, 5, 5, 0.16, r'$V$ / V', r'$I$ / A', [([(0, 0), (0.5, 0.11)] + LA[1:], 'thick')] + list(extra_curves),
                 yt=['0', '0.1', '0.2', '0.3', '0.4', '0.5', '0.6', '0.7'], marks=marks)


LB = [(0, 0), (2, 0.50), (4, 0.80), (6, 1.00), (8, 1.15), (10, 1.25), (12, 1.35)]   # 燈泡 B
LBd = dict(LB)
LE = [(0, 0), (1, 0.15), (2, 0.26), (3, 0.34), (4, 0.40), (5, 0.445), (6, 0.48)]   # 燈泡 E（另一個燈泡）
LEd = dict(LE)


def gLE():
    return graph(7, 0.5, 7, 5, 5, 5, 0.16, r'$V$ / V', r'$I$ / A', [([(0, 0), (0.5, 0.08)] + LE[1:], 'thick')],
                 yt=['0', '0.1', '0.2', '0.3', '0.4', '0.5'])
LED = [(1.6, 0), (1.7, 1), (1.8, 4), (1.9, 10), (2.0, 20), (2.05, 28)]
DI = [(0.5, 0), (0.6, 2), (0.65, 5), (0.7, 12), (0.75, 20), (0.8, 30)]


def lampckt(meter=('A', 'V')):
    b = (r'\draw (5,0) to[battery1] (3,0) -- (0,0) -- (0,2) to[vR] (2,2) to[rmeter,t=%s] (3.6,2) -- (5,2) to[lamp] (5,0);' % meter[0]
         + r'\draw (5,2) -- (6.4,2) to[rmeter,t=%s] (6.4,0) -- (5,0);' % meter[1] + dot(5, 2) + dot(5, 0))
    return C(b, 1.0)


# ---------- MC ----------
# I1 易：電阻器 I–V 線圖（mA）
g1 = graph(8, 30, 4, 3, 5, 5, 0.2, r'$V$ / V', r'$I$ / mA', [([(0, 0), (7.5, 30)], 'thick')], marks=[(6, 24)])
Q.append(mc(T, 1,
    r'下圖顯示一個電阻器的 $I$–$V$ 線圖。電阻器的電阻是多少？',
    r'The graph shows the $I$–$V$ graph of a resistor. What is the resistance of the resistor?',
    '250 ' + OM, ['0.25 ' + OM, '4.0 ' + OM, '2500 ' + OM],
    r'$R=\dfrac{V}{I}=\dfrac{6.0}{24\times10^{-3}}=250$ $\Omega$。0.25 $\Omega$：把 24 mA 當作 24 A；4.0 $\Omega$：計算了 $\dfrac{I}{V}$（以 mA 計）；2500 $\Omega$：把 24 mA 換算成 $2.4\times10^{-3}$ A。',
    r'$R=\dfrac{V}{I}=\dfrac{6.0}{24\times10^{-3}}=250$ $\Omega$. 0.25 $\Omega$: 24 mA taken as 24 A; 4.0 $\Omega$: $\dfrac{I}{V}$ calculated (in mA); 2500 $\Omega$: 24 mA converted to $2.4\times10^{-3}$ A.',
    keys=[250, 0.25, 4, 2500], fig=g1))

# I2 易：電錶接法
Q.append(mc(T, 1,
    r'一名學生要找出一個燈泡的 $I$–$V$ 特性。安培計和伏特計應怎樣連接？',
    r'A student wants to find the $I$–$V$ characteristic of a lamp. How should the ammeter and the voltmeter be connected?',
    ('安培計與燈泡串聯，伏特計與燈泡並聯', 'Ammeter in series with the lamp, voltmeter in parallel with the lamp'),
    [('安培計與燈泡並聯，伏特計與燈泡串聯', 'Ammeter in parallel with the lamp, voltmeter in series with the lamp'),
     ('安培計和伏特計都與燈泡串聯', 'Both the ammeter and the voltmeter in series with the lamp'),
     ('安培計和伏特計都與燈泡並聯', 'Both the ammeter and the voltmeter in parallel with the lamp')],
    r'安培計量度通過燈泡的電流，必須與燈泡串聯；伏特計量度燈泡兩端的電壓，必須與燈泡並聯。伏特計的電阻很大，串聯會令電路幾乎沒有電流；安培計的電阻很小，並聯會令燈泡被短路。',
    r'The ammeter measures the current through the lamp, so it must be in series; the voltmeter measures the voltage across the lamp, so it must be in parallel. A voltmeter has a very large resistance, so in series it would stop almost all current; an ammeter has a very small resistance, so in parallel it would short-circuit the lamp.'))

# I3 易：二極管
Q.append(mcs(T, 1,
    r'以下哪些有關二極管的陳述是正確的？\\(1) 電流只能較容易地沿一個方向通過二極管。\\(2) 二極管在反向偏壓時的電阻非常小。\\(3) 二極管是歐姆導體。',
    r'Which of the following statements about a diode are correct?\\(1) Current can pass through a diode easily in one direction only.\\(2) A diode has a very small resistance when it is reverse-biased.\\(3) A diode is an ohmic conductor.',
    '1', ['12', '13', '123'],
    r'二極管在正向偏壓（超過約 0.6 V）時才有明顯電流，所以 (1) 對；反向偏壓時幾乎沒有電流，即電阻非常大，所以 (2) 錯。它的 $I$–$V$ 線圖不是穿過原點的直線，電阻隨電壓改變，不是歐姆導體，(3) 錯。',
    r'A diode conducts noticeably only when forward-biased (above about 0.6 V), so (1) is correct; when reverse-biased there is almost no current, i.e. its resistance is very large, so (2) is wrong. Its $I$–$V$ graph is not a straight line through the origin and its resistance changes with voltage, so it is not ohmic; (3) is wrong.'))

# I4 中：燈泡 A 在 5.0 V 的電阻（不是切線）
R5 = 5 / LAd[5]
Rt = (6 - 4) / (LAd[6] - LAd[4])
Q.append(mc(T, 2,
    r'下圖顯示一個燈絲燈泡的 $I$–$V$ 線圖。燈泡兩端的電壓為 5.0 V 時，它的電阻是多少？',
    r'The graph shows the $I$–$V$ graph of a filament lamp. What is the resistance of the lamp when the voltage across it is 5.0 V?',
    sf(R5) + ' ' + OM, [sf(LAd[5] / 5, 2) + ' ' + OM, sf(5 / LAd[6]) + ' ' + OM, sf(Rt, 2) + ' ' + OM],
    r'電阻 $=\dfrac{V}{I}=\dfrac{5.0}{%s}=%s$ $\Omega$（用該點的 $V$ 和 $I$，不是切線斜率）。%s $\Omega$：用了曲線在 5.0 V 附近的斜率倒數 $\dfrac{\Delta V}{\Delta I}=\dfrac{6.0-4.0}{%s-%s}$；%s $\Omega$：計算了 $\dfrac{I}{V}$；%s $\Omega$：讀錯了電流（用了 6.0 V 時的 %s A）。' % ('%.2f' % LAd[5], sf(R5), sf(Rt, 2), '%.2f' % LAd[6], '%.2f' % LAd[4], sf(LAd[5] / 5, 2), sf(5 / LAd[6]), '%.2f' % LAd[6]),
    r'Resistance $=\dfrac{V}{I}=\dfrac{5.0}{%s}=%s$ $\Omega$ (use $V$ and $I$ at that point, not the gradient of the tangent). %s $\Omega$: reciprocal of the gradient of the curve near 5.0 V, $\dfrac{\Delta V}{\Delta I}=\dfrac{6.0-4.0}{%s-%s}$, used; %s $\Omega$: $\dfrac{I}{V}$ calculated; %s $\Omega$: current misread (the value %s A at 6.0 V used).' % ('%.2f' % LAd[5], sf(R5), sf(Rt, 2), '%.2f' % LAd[6], '%.2f' % LAd[4], sf(LAd[5] / 5, 2), sf(5 / LAd[6]), '%.2f' % LAd[6]),
    keys=[R5, LAd[5] / 5, 5 / LAd[6], Rt], fig=gLA()))

# I5 中：電壓由 2.0 V 增至 6.0 V，電阻增加多少
R2, R6 = 2 / LEd[2], 6 / LEd[6]
ch = (6 - 2) / (LEd[6] - LEd[2])
Q.append(mc(T, 2,
    r'下圖顯示一個燈絲燈泡的 $I$–$V$ 線圖。燈泡兩端的電壓由 2.0 V 增至 6.0 V 時，它的電阻增加了多少？',
    r'The graph shows the $I$–$V$ graph of a filament lamp. By how much does the resistance of the lamp increase when the voltage across it increases from 2.0 V to 6.0 V?',
    sf(R6 - R2) + ' ' + OM, ['0 ' + OM, sf(R6) + ' ' + OM, sf(ch) + ' ' + OM],
    r'2.0 V 時 $R=\dfrac{2.0}{%s}=%s$ $\Omega$；6.0 V 時 $R=\dfrac{6.0}{%s}=%s$ $\Omega$；增加 $%s$ $\Omega$。0 $\Omega$：誤當作歐姆導體；%s $\Omega$：只計算了 6.0 V 時的電阻；%s $\Omega$：計算了 $\dfrac{\Delta V}{\Delta I}$，那不是電阻的改變。' % ('%.2f' % LEd[2], sf(R2), '%.2f' % LEd[6], sf(R6), sf(R6 - R2), sf(R6), sf(ch)),
    r'At 2.0 V, $R=\dfrac{2.0}{%s}=%s$ $\Omega$; at 6.0 V, $R=\dfrac{6.0}{%s}=%s$ $\Omega$; the increase is $%s$ $\Omega$. 0 $\Omega$: lamp wrongly treated as ohmic; %s $\Omega$: only the resistance at 6.0 V found; %s $\Omega$: $\dfrac{\Delta V}{\Delta I}$ calculated, which is not the change in resistance.' % ('%.2f' % LEd[2], sf(R2), '%.2f' % LEd[6], sf(R6), sf(R6 - R2), sf(R6), sf(ch)),
    keys=[R6 - R2, 0, R6, ch], fig=gLE()))

# I6 中：V–I 線圖（V 在縱軸）判斷
LC = [(0, 0), (0.1, 0.4), (0.2, 1.2), (0.3, 2.7), (0.4, 4.8)]
g6 = graph(0.5, 6, 5, 6, 5, 5, 0.16, r'$I$ / A', r'$V$ / V', [(LC, 'thick')], xt=['0', '0.1', '0.2', '0.3', '0.4', '0.5'])
Q.append(mcs(T, 2,
    r'下圖顯示一個燈絲燈泡兩端的電壓 $V$ 隨電流 $I$ 的變化。以下哪些陳述是正確的？\\(1) 電流為 0.30 A 時，燈泡的電阻是 9.0 $\Omega$。\\(2) 線圖上某點的切線斜率等於燈泡在該點的電阻。\\(3) 燈泡的電阻隨電流增加而增加。',
    r'The graph shows how the voltage $V$ across a filament lamp varies with the current $I$. Which of the following statements are correct?\\(1) When the current is 0.30 A, the resistance of the lamp is 9.0 $\Omega$.\\(2) The gradient of the tangent at a point on the graph equals the resistance of the lamp at that point.\\(3) The resistance of the lamp increases as the current increases.',
    '13', ['1', '2', '12'],
    r'(1) 對：$R=\dfrac{V}{I}=\dfrac{2.7}{0.30}=9.0$ $\Omega$。(2) 錯：電阻是該點的 $\dfrac{V}{I}$，即該點與原點連線的斜率，不是切線斜率。(3) 對：$\dfrac{V}{I}$ 由 0.1 A 時的 4.0 $\Omega$ 增至 0.4 A 時的 12 $\Omega$。',
    r'(1) Correct: $R=\dfrac{V}{I}=\dfrac{2.7}{0.30}=9.0$ $\Omega$. (2) Wrong: resistance is $\dfrac{V}{I}$ at the point, i.e. the gradient of the line joining the point to the origin, not the gradient of the tangent. (3) Correct: $\dfrac{V}{I}$ rises from 4.0 $\Omega$ at 0.1 A to 12 $\Omega$ at 0.4 A.',
    fig=g6))

# I7 中：燈泡 + 25 Ω 串聯於 6.0 V
assert abs(LAd[1] * 25 + 1 - 6) < 1e-12
naive = 6 / (6 / LAd[6] + 25)
Q.append(mc(T, 2,
    r'下圖顯示一個燈絲燈泡的 $I$–$V$ 線圖。把燈泡與一個 25 $\Omega$ 的電阻器串聯，接到一個 6.0 V 的電源（內電阻可忽略不計）。通過燈泡的電流是多少？',
    r'The graph shows the $I$–$V$ graph of a filament lamp. The lamp is connected in series with a 25 $\Omega$ resistor to a 6.0 V supply of negligible internal resistance. What is the current through the lamp?',
    '0.20 A', [sf(naive, 2) + ' A', '0.24 A', '0.62 A'],
    r'串聯時電流相同，且 $V_\text{燈}+V_R=6.0$ V。試 $I=0.20$ A：$V_\text{燈}=1.0$ V（由線圖），$V_R=0.20\times25=5.0$ V，總和 6.0 V，符合。%s A：用了燈泡在 6.0 V 時的電阻 %s $\Omega$，但燈泡實際上不是在 6.0 V 下工作；0.24 A：忽略了燈泡；0.62 A：忽略了電阻器。' % (sf(naive, 2), sf(6 / LAd[6], 3)),
    r'In series the current is the same and $V_\text{lamp}+V_R=6.0$ V. Try $I=0.20$ A: $V_\text{lamp}=1.0$ V (from the graph), $V_R=0.20\times25=5.0$ V, total 6.0 V, which fits. %s A: the lamp resistance at 6.0 V (%s $\Omega$) was used, but the lamp is not working at 6.0 V; 0.24 A: lamp ignored; 0.62 A: resistor ignored.' % (sf(naive, 2), sf(6 / LAd[6], 3)),
    keys=[0.20, naive, 0.24, 0.62], fig=gLA()))

# I8 中：燈泡 E ∥ 15 Ω 於 3.0 V
naive8 = 3 / (3 / LEd[3] + 15)
tot8 = LEd[3] + 0.20
Q.append(mc(T, 2,
    r'下圖顯示一個燈絲燈泡的 $I$–$V$ 線圖。把燈泡與一個 15 $\Omega$ 的電阻器並聯，接到一個 3.0 V 的電源（內電阻可忽略不計）。由電源流出的總電流是多少？',
    r'The graph shows the $I$–$V$ graph of a filament lamp. The lamp is connected in parallel with a 15 $\Omega$ resistor to a 3.0 V supply of negligible internal resistance. What is the total current drawn from the supply?',
    '%.2f A' % tot8, [sf(naive8, 2) + ' A', '0.20 A', '%.2f A' % LEd[3]],
    r'並聯時兩者電壓都是 3.0 V。由線圖 $I_\text{燈}=%.2f$ A；$I_R=\dfrac{3.0}{15}=0.20$ A；總電流 $=%.2f$ A。%s A：誤把兩者當作串聯；0.20 A、%.2f A：只計算了其中一條支路。' % (LEd[3], tot8, sf(naive8, 2), LEd[3]),
    r'In parallel both have 3.0 V across them. From the graph $I_\text{lamp}=%.2f$ A; $I_R=\dfrac{3.0}{15}=0.20$ A; total current $=%.2f$ A. %s A: treated as a series connection; 0.20 A, %.2f A: only one branch counted.' % (LEd[3], tot8, sf(naive8, 2), LEd[3]),
    keys=[tot8, naive8, 0.20, LEd[3]], fig=gLE()))

# I9 中：二極管線圖求電阻
gD = graph(1.0, 30, 5, 3, 4, 5, 0.25, r'$V$ / V', r'$I$ / mA', [([(0, 0), (0.5, 0)], 'thick'), (DI, 'thick')],
           xt=['0', '0.2', '0.4', '0.6', '0.8', '1.0'])
Rd9 = 0.80 / 30e-3
Rtan = (0.80 - 0.75) / ((30 - 20) * 1e-3)
Q.append(mc(T, 2,
    r'下圖顯示一個二極管在正向偏壓時的 $I$–$V$ 線圖。二極管兩端的電壓為 0.80 V 時，它的電阻是多少？',
    r'The graph shows the $I$–$V$ graph of a forward-biased diode. What is the resistance of the diode when the voltage across it is 0.80 V?',
    sf(Rd9) + ' ' + OM, [sf(Rd9 / 1000) + ' ' + OM, sf(Rtan, 2) + ' ' + OM, sf(0.80 / 20e-3) + ' ' + OM],
    r'0.80 V 時 $I=30$ mA，$R=\dfrac{0.80}{30\times10^{-3}}=%s$ $\Omega$。%s $\Omega$：電流沒有由 mA 換算成 A；%s $\Omega$：用了曲線在 0.75 V 至 0.80 V 之間的斜率倒數 $\dfrac{\Delta V}{\Delta I}$；%s $\Omega$：讀錯電流為 20 mA（那是 0.75 V 時的電流）。' % (sf(Rd9), sf(Rd9 / 1000), sf(Rtan, 2), sf(0.80 / 20e-3)),
    r'At 0.80 V, $I=30$ mA, so $R=\dfrac{0.80}{30\times10^{-3}}=%s$ $\Omega$. %s $\Omega$: current not converted from mA to A; %s $\Omega$: reciprocal of the gradient of the curve between 0.75 V and 0.80 V, $\dfrac{\Delta V}{\Delta I}$, used; %s $\Omega$: current misread as 20 mA (the current at 0.75 V).' % (sf(Rd9), sf(Rd9 / 1000), sf(Rtan, 2), sf(0.80 / 20e-3)),
    keys=[Rd9, Rd9 / 1000, Rtan, 0.80 / 20e-3], fig=gD))

# I10 中：串聯／並聯組合的 I–V 線
g10 = graph(6, 0.6, 6, 3, 2, 4, 0.25, r'$V$ / V', r'$I$ / A', [([(0, 0), (4, 0.6)], 'thick', 'P', (3.6, 0.55), 'left'), ([(0, 0), (6, 0.3)], 'thick', 'Q', (5.4, 0.3), 'above')],
            yt=['0', '0.2', '0.4', '0.6'])
Q.append(mcs(T, 2,
    r'下圖顯示兩個電阻器 P 和 Q 的 $I$–$V$ 線圖。以下哪些陳述是正確的？\\(1) P 和 Q 串聯時，組合的 $I$–$V$ 線比 P 和 Q 的線都平。\\(2) P 和 Q 並聯時，組合的 $I$–$V$ 線比 P 和 Q 的線都陡。\\(3) P 和 Q 串聯時，組合的 $I$–$V$ 線位於 P 和 Q 的線之間。',
    r'The graph shows the $I$–$V$ graphs of two resistors P and Q. Which of the following statements are correct?\\(1) When P and Q are in series, the $I$–$V$ line of the combination is less steep than both lines of P and Q.\\(2) When P and Q are in parallel, the $I$–$V$ line of the combination is steeper than both lines of P and Q.\\(3) When P and Q are in series, the $I$–$V$ line of the combination lies between the lines of P and Q.',
    '12', ['1', '13', '23'],
    r'$I$–$V$ 線的斜率 $=\dfrac{1}{R}$。由線圖 $R_P=\dfrac{4}{0.6}=%s$ $\Omega$，$R_Q=20$ $\Omega$。串聯：$R=%s$ $\Omega$，比兩者都大，線較平，(1) 對、(3) 錯。並聯：$R=%s$ $\Omega$，比兩者都小，線較陡，(2) 對。' % (sf(4 / 0.6), sf(4 / 0.6 + 20), sf(1 / (0.15 + 0.05))),
    r'The gradient of an $I$–$V$ line is $\dfrac{1}{R}$. From the graph $R_P=\dfrac{4}{0.6}=%s$ $\Omega$ and $R_Q=20$ $\Omega$. Series: $R=%s$ $\Omega$, larger than both, so the line is less steep; (1) correct, (3) wrong. Parallel: $R=%s$ $\Omega$, smaller than both, so the line is steeper; (2) correct.' % (sf(4 / 0.6), sf(4 / 0.6 + 20), sf(1 / (0.15 + 0.05))),
    fig=g10))

# I11 易：歐姆導體比例
Q.append(mc(T, 1,
    r'一個歐姆導體兩端的電壓為 2.0 V 時，通過它的電流為 0.16 A。若電壓增至 5.0 V（温度不變），電流是多少？',
    r'When the voltage across an ohmic conductor is 2.0 V, the current through it is 0.16 A. If the voltage is increased to 5.0 V (temperature unchanged), what is the current?',
    '0.40 A', ['0.064 A', '0.16 A', '0.80 A'],
    r'歐姆導體 $R=\dfrac{2.0}{0.16}=12.5$ $\Omega$ 不變，$I=\dfrac{5.0}{12.5}=0.40$ A。0.064 A：比例倒轉；0.16 A：誤以為電流不變；0.80 A：把 0.16 乘以 5.0。',
    r'For an ohmic conductor $R=\dfrac{2.0}{0.16}=12.5$ $\Omega$ stays constant, so $I=\dfrac{5.0}{12.5}=0.40$ A. 0.064 A: ratio inverted; 0.16 A: current wrongly taken as unchanged; 0.80 A: 0.16 multiplied by 5.0.',
    keys=[0.40, 0.064, 0.16, 0.80]))

# I12 難：電壓變 3 倍，電阻增 60%
fI = 3 / 1.6
Q.append(mc(T, 3,
    r'一個燈絲燈泡兩端的電壓增至原來的 3 倍後，燈泡的電阻增加了 60\%。通過燈泡的電流變為原來的多少倍？',
    r'When the voltage across a filament lamp is increased to 3 times its original value, the resistance of the lamp increases by 60\%. How many times the original value does the current through the lamp become?',
    sf(fI), ['1.60', '3.00', '4.80'],
    r'$I=\dfrac{V}{R}$：$\dfrac{I^{\prime}}{I}=\dfrac{3}{1.6}=%s$。3.00：忽略了電阻的改變（當作歐姆導體）；4.80：把電壓和電阻的倍數相乘；1.60：只考慮電阻的改變。' % sf(fI),
    r'$I=\dfrac{V}{R}$: $\dfrac{I^{\prime}}{I}=\dfrac{3}{1.6}=%s$. 3.00: change in resistance ignored (treated as ohmic); 4.80: factors of voltage and resistance multiplied; 1.60: only the change in resistance considered.' % sf(fI),
    keys=[fI, 1.6, 3.0, 4.8]))

# I13 易：令金屬線 I–V 線變陡
Q.append(mc(T, 1,
    r'一條金屬線在温度不變時的 $I$–$V$ 線圖是一條穿過原點的直線。改用以下哪一條同一物料的金屬線，線圖會變得較陡？',
    r'The $I$–$V$ graph of a metal wire at constant temperature is a straight line through the origin. Which of the following wires of the same material would give a steeper graph?',
    ('長度相同、較粗的金屬線', 'A thicker wire of the same length'),
    [('長度相同、較幼的金屬線', 'A thinner wire of the same length'),
     ('粗幼相同、較長的金屬線', 'A longer wire of the same thickness'),
     ('同一條金屬線，但加大它兩端的電壓', 'The same wire, but with a larger voltage across it')],
    r'$I$–$V$ 線的斜率 $=\dfrac{1}{R}$，要較陡便要電阻較小。$R=\dfrac{\rho l}{A}$：較粗（$A$ 較大）的金屬線電阻較小。較幼或較長的金屬線電阻較大，線較平；加大電壓只是沿同一直線移動，斜率不變。',
    r'The gradient of the $I$–$V$ line is $\dfrac{1}{R}$, so a steeper line needs a smaller resistance. $R=\dfrac{\rho l}{A}$: a thicker wire (larger $A$) has a smaller resistance. A thinner or longer wire has a larger resistance and a less steep line; a larger voltage only moves along the same line without changing the gradient.'))

# I14 中：找出異常讀數
t14z = table([('$V$ / V', ['1.5', '3.0', '4.5', '6.0', '7.5']), ('$I$ / A', ['0.10', '0.20', '0.36', '0.40', '0.50'])], hw=1.6, cw=1.1)
assert abs(1.5 / 0.10 - 15) < 1e-9 and abs(7.5 / 0.50 - 15) < 1e-9
Q.append(mc(T, 2,
    r'一名學生量度一個定值電阻器兩端的電壓 $V$ 及通過它的電流 $I$，結果如下表。哪一組讀數最可能有錯誤？',
    r'A student measures the voltage $V$ across a fixed resistor and the current $I$ through it. The results are shown in the table. Which set of readings is most likely to be wrong?',
    ('$V=4.5$ V 的一組', 'the set with $V=4.5$ V'),
    [('$V=1.5$ V 的一組', 'the set with $V=1.5$ V'), ('$V=6.0$ V 的一組', 'the set with $V=6.0$ V'), ('$V=7.5$ V 的一組', 'the set with $V=7.5$ V')],
    r'定值電阻器的 $\dfrac{V}{I}$ 應不變。各組 $\dfrac{V}{I}$：15、15、%s、15、15 $\Omega$。只有 $V=4.5$ V 的一組不符（應為 0.30 A）。' % sf(4.5 / 0.36),
    r'For a fixed resistor $\dfrac{V}{I}$ should be constant. The values of $\dfrac{V}{I}$ are 15, 15, %s, 15, 15 $\Omega$. Only the set with $V=4.5$ V does not fit (it should be 0.30 A).' % sf(4.5 / 0.36),
    keys=[4.5, 1.5, 6.0, 7.5], fig=t14z))

# I15 難：二極管 + 100 Ω
Id = (3.0 - 0.70) / 100
c15 = C(r'\draw (0,0) to[D*] (2.2,0) to[R,l={100 $\Omega$}] (4.6,0) -- (4.6,-1.5) to[battery1,l_={3.0 V}] (0,-1.5) -- (0,0);', 1.1)
Q.append(mcs(T, 3,
    r'一個二極管與一個 100 $\Omega$ 的電阻器串聯，接到一個 3.0 V 的電池（內電阻可忽略不計），二極管處於正向偏壓，如圖所示。二極管導電時，它兩端的電壓約為 0.70 V。以下哪些陳述是正確的？\\(1) 電路中的電流約為 23 mA。\\(2) 若把電阻器換成 50 $\Omega$，二極管兩端的電壓約增至 1.4 V。\\(3) 電阻器消耗的功率約為 69 mW。',
    r'A diode is connected in series with a 100 $\Omega$ resistor to a 3.0 V battery of negligible internal resistance, with the diode forward-biased as shown. When the diode conducts, the voltage across it is about 0.70 V. Which of the following statements are correct?\\(1) The current in the circuit is about 23 mA.\\(2) If the resistor is replaced by a 50 $\Omega$ one, the voltage across the diode increases to about 1.4 V.\\(3) The power dissipated in the resistor is about 69 mW.',
    '1', ['12', '13', '123'],
    r'(1) 對：$V_R=3.0-0.70=2.3$ V，$I=\dfrac{2.3}{100}=%s$ A $=%s$ mA。(2) 錯：二極管導電時兩端電壓大致保持約 0.70 V，換電阻器只改變電流（約 46 mA），電阻器兩端仍約 2.3 V。(3) 錯：$P_R=V_RI=2.3\times%s=%s$ W，約 %s mW；69 mW 是誤用了電池的 3.0 V 計算。' % (sf(Id, 2), sf(Id * 1e3, 2), sf(Id, 2), sf(2.3 * Id, 3), sf(2.3 * Id * 1e3, 2)),
    r'(1) Correct: $V_R=3.0-0.70=2.3$ V, $I=\dfrac{2.3}{100}=%s$ A $=%s$ mA. (2) Wrong: when the diode conducts, the voltage across it stays at about 0.70 V; changing the resistor only changes the current (to about 46 mA), and the resistor still has about 2.3 V across it. (3) Wrong: $P_R=V_RI=2.3\times%s=%s$ W, about %s mW; 69 mW comes from wrongly using the 3.0 V of the battery.' % (sf(Id, 2), sf(Id * 1e3, 2), sf(Id, 2), sf(2.3 * Id, 3), sf(2.3 * Id * 1e3, 2)),
    fig=c15))

# I16 易：電錶接錯
Q.append(mc(T, 1,
    r'一名學生做燈泡的 $I$–$V$ 實驗時接錯了電錶：伏特計與燈泡串聯，安培計與燈泡並聯。電錶可視為理想電錶。合上開關後，會觀察到甚麼？',
    r'In an $I$–$V$ experiment on a lamp, a student connects the meters wrongly: the voltmeter is in series with the lamp and the ammeter is in parallel with the lamp. The meters can be taken as ideal. What would be observed when the switch is closed?',
    ('燈泡不亮，伏特計的讀數約等於電源電壓，安培計的讀數約為零', 'The lamp does not light; the voltmeter reads about the supply voltage and the ammeter reads about zero'),
    [('燈泡正常發亮，兩個電錶的讀數都正常', 'The lamp lights normally and both meters give normal readings'),
     ('燈泡不亮，伏特計的讀數為零，安培計的讀數很大', 'The lamp does not light; the voltmeter reads zero and the ammeter reads a large value'),
     ('燈泡很亮，安培計的讀數很大', 'The lamp is very bright and the ammeter reads a large value')],
    r'伏特計的電阻極大，與電路串聯後電路幾乎沒有電流，燈泡不亮，安培計讀數約為零。電流極小，其他元件兩端的電壓近乎零，電源電壓幾乎全部落在伏特計兩端。',
    r'The voltmeter has a very large resistance, so in series it allows almost no current: the lamp does not light and the ammeter reads about zero. With almost no current, the voltage across the other components is nearly zero, so almost all the supply voltage is across the voltmeter.'))

# I17 中：燈泡與電阻器線圖相交
Rr = 3 / LAd[3]
g17 = gLA(extra_curves=[([(0, 0), (4.6, 4.6 / Rr)], 'thick,dashed', 'Z', (4.6, 4.6 / Rr), 'right')])
i1r = 1 / Rr
assert i1r < LAd[1] and 4.6 / Rr < 0.7
Q.append(mcs(T, 2,
    r'下圖中，實線是一個燈絲燈泡的 $I$–$V$ 線圖，虛線 Z 是一個定值電阻器的 $I$–$V$ 線圖。兩線在 3.0 V 處相交。以下哪些陳述是正確的？\\(1) 3.0 V 時，燈泡和電阻器消耗的功率相同。\\(2) 把燈泡和電阻器串聯，接到一個電源（內電阻可忽略不計），若電路中的電流為 %.2f A，電源電壓是 6.0 V。\\(3) 1.0 V 時，燈泡的電阻比電阻器的大。' % LAd[3],
    r'In the graph, the solid curve is the $I$–$V$ graph of a filament lamp and the dashed line Z is that of a fixed resistor. They intersect at 3.0 V. Which of the following statements are correct?\\(1) At 3.0 V, the lamp and the resistor dissipate the same power.\\(2) When the lamp and the resistor are connected in series to a supply of negligible internal resistance and the current is %.2f A, the supply voltage is 6.0 V.\\(3) At 1.0 V, the resistance of the lamp is larger than that of the resistor.' % LAd[3],
    '12', ['13', '23', '123'],
    r'(1) 對：相交點的 $V$、$I$ 相同，$P=VI=3.0\times%.2f=%s$ W 相同。(2) 對：串聯時電流相同；電流為 %.2f A 時，由線圖兩者兩端的電壓都是 3.0 V，總和 6.0 V。(3) 錯：1.0 V 時燈泡電流 %.2f A，電阻 $\dfrac{1.0}{%.2f}=%s$ $\Omega$；電阻器的電阻 $\dfrac{3.0}{%.2f}=%s$ $\Omega$，燈泡的電阻較小。' % (LAd[3], sf(3 * LAd[3]), LAd[3], LAd[1], LAd[1], sf(1 / LAd[1]), LAd[3], sf(Rr)),
    r'(1) Correct: at the intersection $V$ and $I$ are the same, so $P=VI=3.0\times%.2f=%s$ W is the same. (2) Correct: in series the current is the same; at %.2f A the graph shows 3.0 V across each, giving 6.0 V in total. (3) Wrong: at 1.0 V the lamp current is %.2f A, so its resistance is $\dfrac{1.0}{%.2f}=%s$ $\Omega$, while the resistor’s is $\dfrac{3.0}{%.2f}=%s$ $\Omega$; the lamp’s resistance is smaller.' % (LAd[3], sf(3 * LAd[3]), LAd[3], LAd[1], LAd[1], sf(1 / LAd[1]), LAd[3], sf(Rr)),
    fig=g17))

# ---------- SQ ----------
# IS1 中：燈泡 I–V 實驗電路及數據
Vb = [2, 4, 6, 8, 10]
Ib = [LBd[v] for v in Vb]
t1 = table([('$V$ / V', ['%.1f' % v for v in Vb]), ('$I$ / A', ['%.2f' % i for i in Ib])], hw=1.6, cw=1.15)
Q.append(sq(T, 2,
    r'一名學生用下圖的電路研究一個燈絲燈泡的 $I$–$V$ 特性。X 和 Y 是兩個電錶。他調校變阻器以改變燈泡兩端的電壓 $V$，並記錄通過燈泡的電流 $I$。',
    r'A student uses the circuit shown to study the $I$–$V$ characteristic of a filament lamp. X and Y are two meters. He adjusts the rheostat to change the voltage $V$ across the lamp and records the current $I$ through the lamp.',
    [P(1, 1, r'指出 X 和 Y 分別是甚麼電錶。', r'State what kinds of meters X and Y are.',
       r'X：安培計；Y：伏特計 \quad 1', r'X: ammeter; Y: voltmeter \quad 1', '1'),
     P(2, 3, r'學生的結果如下表。求燈泡兩端電壓為 2.0 V 及 10.0 V 時的電阻。', r'The results are shown in the table. Find the resistance of the lamp when the voltage across it is 2.0 V and 10.0 V.',
       r'2.0 V：$R=\dfrac{2.0}{0.50}=%s$ $\Omega$ \quad 1A\\10.0 V：$R=\dfrac{10.0}{1.25}=%s$ $\Omega$ \quad 1A' % (sf(2 / 0.5, 2), sf(10 / 1.25, 2)),
       r'2.0 V: $R=\dfrac{2.0}{0.50}=%s$ $\Omega$ \quad 1A\\10.0 V: $R=\dfrac{10.0}{1.25}=%s$ $\Omega$ \quad 1A' % (sf(2 / 0.5, 2), sf(10 / 1.25, 2)), '1A+1A', fig=t1),
     P(2, 3, r'解釋為何燈泡的電阻隨電壓增加而改變。', r'Explain why the resistance of the lamp changes as the voltage increases.',
       r'電壓增加，電流增加，燈絲温度上升 \quad 1\\燈絲的金屬原子振動得更劇烈，對自由電子的阻礙增加，電阻增大 \quad 1',
       r'As the voltage increases, the current increases and the filament gets hotter \quad 1\\The metal atoms vibrate more vigorously and hinder the free electrons more, so the resistance increases \quad 1', '1+1'),
     P(1, 2, r'學生想取得 $V$ 為負值時的讀數。他應怎樣做？', r'The student wants to take readings for negative values of $V$. What should he do?',
       r'把電池（電源）兩極的接線對調，令電流反向通過燈泡。 \quad 1', r'Reverse the connections to the battery (supply) so that the current flows through the lamp in the opposite direction. \quad 1', '1')],
    fig=lampckt(('X', 'Y'))))

# IS2 難：燈泡 A + 10 Ω 串聯（逆向求電源電壓）
Q.append(sq(T, 3,
    r'下圖顯示一個燈絲燈泡的 $I$–$V$ 線圖。把燈泡與一個 10 $\Omega$ 的定值電阻器及一個安培計串聯，接到一個可調校電壓的直流電源（內電阻可忽略不計）。',
    r'The graph shows the $I$–$V$ graph of a filament lamp. The lamp is connected in series with a 10 $\Omega$ fixed resistor and an ammeter to a variable d.c. supply of negligible internal resistance.',
    [P(2, 3, r'安培計的讀數為 0.44 A。求電源電壓。', r'The ammeter reads 0.44 A. Find the supply voltage.',
       r'由線圖，$I=0.44$ A 時 $V_\text{燈}=3.0$ V；$V_R=0.44\times10=4.4$ V \quad 1M\\電源電壓 $=3.0+4.4=7.4$ V \quad 1A',
       r'From the graph, $V_\text{lamp}=3.0$ V when $I=0.44$ A; $V_R=0.44\times10=4.4$ V \quad 1M\\Supply voltage $=3.0+4.4=7.4$ V \quad 1A', '1M+1A'),
     P(2, 3, r'電源電壓調至 9.2 V。求電路中的電流。', r'The supply voltage is set to 9.2 V. Find the current in the circuit.',
       r'須 $V_\text{燈}+10I=9.2$ V；試 $I=0.52$ A：$V_\text{燈}=4.0$ V，$10I=5.2$ V \quad 1M\\$I=0.52$ A \quad 1A',
       r'We need $V_\text{lamp}+10I=9.2$ V; try $I=0.52$ A: $V_\text{lamp}=4.0$ V, $10I=5.2$ V \quad 1M\\$I=0.52$ A \quad 1A', '1M+1A'),
     P(1, 2, r'一名學生用燈泡在 6.0 V 時的電阻計算 (b) 部的電流。解釋為何這樣做不正確。', r'A student uses the resistance of the lamp at 6.0 V to calculate the current in (b). Explain why this is not correct.',
       r'燈泡的電阻隨電壓（温度）改變；在 (b) 中燈泡兩端只有 4.0 V，電阻與 6.0 V 時不同。 \quad 1',
       r'The resistance of the lamp changes with voltage (temperature); in (b) the lamp has only 4.0 V across it, so its resistance differs from that at 6.0 V. \quad 1', '1')],
    fig=gLA()))
assert abs(3 + LAd[3] * 10 - 7.4) < 1e-9 and abs(4 + LAd[4] * 10 - 9.2) < 1e-9

# IS3 中：發光二極管
gL = graph(2.4, 30, 6, 3, 4, 5, 0.2, r'$V$ / V', r'$I$ / mA', [([(0, 0), (1.6, 0)], 'thick'), (LED, 'thick')],
           xt=['0', '0.4', '0.8', '1.2', '1.6', '2.0', '2.4'])
Rs3 = (6.0 - 1.9) / 0.010
Q.append(sq(T, 2,
    r'下圖顯示一個發光二極管（LED）在正向偏壓時的 $I$–$V$ 線圖。',
    r'The graph shows the $I$–$V$ graph of a forward-biased light-emitting diode (LED).',
    [P(1, 1, r'LED 兩端的電壓最少約要多大，才有明顯的電流通過？', r'At least about what voltage across the LED is needed before there is a noticeable current?',
       r'約 1.6 V（1.6–1.7 V 均可） \quad 1A', r'About 1.6 V (1.6–1.7 V accepted) \quad 1A', '1A'),
     P(2, 2, r'求 LED 兩端電壓為 2.0 V 時的電阻。', r'Find the resistance of the LED when the voltage across it is 2.0 V.',
       r'由線圖 $I=20$ mA \quad 1M\\$R=\dfrac{2.0}{0.020}=100$ $\Omega$ \quad 1A', r'From the graph $I=20$ mA \quad 1M\\$R=\dfrac{2.0}{0.020}=100$ $\Omega$ \quad 1A', '1M+1A'),
     P(2, 3, r'把 LED 與一個電阻器 $R$ 串聯，接到一個 6.0 V 的電池（內電阻可忽略不計），使 LED 的電流為 10 mA。利用線圖求 $R$。', r'The LED is connected in series with a resistor $R$ to a 6.0 V battery of negligible internal resistance, so that the current in the LED is 10 mA. Use the graph to find $R$.',
       r'由線圖 10 mA 時 $V_\text{LED}=1.9$ V，$V_R=6.0-1.9=4.1$ V \quad 1M\\$R=\dfrac{4.1}{0.010}=%s$ $\Omega$ \quad 1A' % sf(Rs3, 3), r'From the graph $V_\text{LED}=1.9$ V at 10 mA, so $V_R=6.0-1.9=4.1$ V \quad 1M\\$R=\dfrac{4.1}{0.010}=%s$ $\Omega$ \quad 1A' % sf(Rs3, 3), '1M+1A'),
     P(1, 2, r'把 (c) 部電路中的 LED 反轉接駁。解釋為何 LED 不會亮。', r'The LED in the circuit of (c) is reversed. Explain why the LED does not light.',
       r'LED 處於反向偏壓，電阻極大，幾乎沒有電流通過。 \quad 1', r'The LED is reverse-biased; its resistance is very large, so almost no current flows. \quad 1', '1')],
    fig=gL))

# IS4 易：歐姆電阻器數據
V4 = [1.5, 3.0, 4.5, 6.0]
I4 = [0.10, 0.20, 0.30, 0.40]
t4 = table([('$V$ / V', ['%.1f' % v for v in V4]), ('$I$ / A', ['%.2f' % i for i in I4])], hw=1.6, cw=1.15)
Q.append(sq(T, 1,
    r'一名學生量度一個電阻器兩端的電壓 $V$ 和通過它的電流 $I$，結果如下表。實驗期間電阻器的温度保持不變。',
    r'A student measures the voltage $V$ across a resistor and the current $I$ through it. The results are shown in the table. The temperature of the resistor stays constant during the experiment.',
    [P(2, 2, r'利用表中數據，說明這個電阻器是歐姆導體。', r'Using the data in the table, show that the resistor is an ohmic conductor.',
       r'各組 $\dfrac{V}{I}=15$ $\Omega$ \quad 1M\\$\dfrac{V}{I}$ 不變，即 $I\propto V$，所以是歐姆導體 \quad 1A',
       r'For each set $\dfrac{V}{I}=15$ $\Omega$ \quad 1M\\$\dfrac{V}{I}$ is constant, i.e. $I\propto V$, so it is ohmic \quad 1A', '1M+1A'),
     P(1, 1, r'預測電壓為 9.0 V 時的電流。', r'Predict the current when the voltage is 9.0 V.',
       r'$I=\dfrac{9.0}{15}=0.60$ A \quad 1A', r'$I=\dfrac{9.0}{15}=0.60$ A \quad 1A', '1A'),
     P(1, 2, r'電阻器的 $I$–$V$ 線圖是怎樣的？它的斜率代表甚麼？', r'What does the $I$–$V$ graph of the resistor look like? What does its gradient represent?',
       r'一條穿過原點的直線；斜率 $=\dfrac{1}{R}$。 \quad 1', r'A straight line through the origin; gradient $=\dfrac{1}{R}$. \quad 1', '1')],
    fig=t4))
assert all(abs(v / i - 15) < 1e-9 for v, i in zip(V4, I4))

# IS5 難：燈泡 B 與 6 Ω 電阻器
gB = graph(12, 1.6, 6, 8, 4, 4, 0.15, r'$V$ / V', r'$I$ / A', [([(0, 0), (1, 0.27), (2, 0.50), (3, 0.66), (4, 0.80), (5, 0.91), (6, 1.00), (8, 1.15), (10, 1.25), (12, 1.35)], 'thick', 'X', (12, 1.35), 'right'), ([(0, 0), (9.6, 1.6)], 'thick,dashed', 'Y', (9.6, 1.6), 'right')],
           yt=['0', '0.2', '0.4', '0.6', '0.8', '1.0', '1.2', '1.4', '1.6'])
Ipar = LBd[4] + 4 / 6
Vser = 4 + 0.80 * 6
Q.append(sq(T, 3,
    r'下圖顯示一個燈絲燈泡 X 及一個定值電阻器 Y 的 $I$–$V$ 線圖。電源的內電阻均可忽略不計。',
    r'The graph shows the $I$–$V$ graphs of a filament lamp X and a fixed resistor Y. The internal resistance of each supply is negligible.',
    [P(2, 2, r'在甚麼電壓下 X 和 Y 的電阻相同？求這個電阻值。', r'At what voltage do X and Y have the same resistance? Find this resistance.',
       r'兩線相交於 6.0 V、1.00 A \quad 1A\\$R=\dfrac{6.0}{1.00}=6.0$ $\Omega$ \quad 1A', r'The lines intersect at 6.0 V, 1.00 A \quad 1A\\$R=\dfrac{6.0}{1.00}=6.0$ $\Omega$ \quad 1A', '1A+1A'),
     P(2, 2, r'把 X 和 Y 並聯，接到一個 4.0 V 的電源。求由電源流出的總電流。', r'X and Y are connected in parallel to a 4.0 V supply. Find the total current drawn from the supply.',
       r'$I_X=0.80$ A（由線圖），$I_Y=\dfrac{4.0}{6.0}=%s$ A \quad 1M\\總電流 $=%s$ A \quad 1A' % (sf(4 / 6, 3), sf(Ipar, 3)),
       r'$I_X=0.80$ A (from the graph), $I_Y=\dfrac{4.0}{6.0}=%s$ A \quad 1M\\Total current $=%s$ A \quad 1A' % (sf(4 / 6, 3), sf(Ipar, 3)), '1M+1A'),
     P(2, 3, r'把 X 和 Y 串聯，接到另一個電源，電路中的電流為 0.80 A。求電源電壓。', r'X and Y are connected in series to another supply, and the current in the circuit is 0.80 A. Find the supply voltage.',
       r'由線圖 $I=0.80$ A 時 $V_X=4.0$ V，$V_Y=0.80\times6.0=4.8$ V \quad 1M\\電源電壓 $=%s$ V \quad 1A' % sf(Vser, 2),
       r'From the graph, $V_X=4.0$ V and $V_Y=0.80\times6.0=4.8$ V when $I=0.80$ A \quad 1M\\Supply voltage $=%s$ V \quad 1A' % sf(Vser, 2), '1M+1A'),
     P(1, 2, r'在 (c) 部中，X 的電阻比 Y 的大還是小？', r'In (c), is the resistance of X larger or smaller than that of Y?',
       r'較小：$R_X=\dfrac{4.0}{0.80}=5.0$ $\Omega<6.0$ $\Omega$ \quad 1', r'Smaller: $R_X=\dfrac{4.0}{0.80}=5.0$ $\Omega<6.0$ $\Omega$ \quad 1', '1')],
    fig=gB))

# IS6 中：V–I 線圖（燈泡 D）
LD = [(0, 0), (0.2, 0.5), (0.4, 1.2), (0.8, 3.2), (1.2, 6.0), (1.6, 9.6)]
gDd = graph(2.0, 12, 5, 6, 4, 5, 0.16, r'$I$ / A', r'$V$ / V', [(LD, 'thick')], xt=['0', '0.4', '0.8', '1.2', '1.6', '2.0'])
tan12 = (9.6 - 3.2) / 0.8
Q.append(sq(T, 2,
    r'下圖顯示一個燈絲燈泡兩端的電壓 $V$ 隨通過它的電流 $I$ 的變化。',
    r'The graph shows how the voltage $V$ across a filament lamp varies with the current $I$ through it.',
    [P(2, 2, r'求電流為 0.40 A 及 1.20 A 時燈泡的電阻。', r'Find the resistance of the lamp when the current is 0.40 A and 1.20 A.',
       r'0.40 A：$R=\dfrac{1.2}{0.40}=3.0$ $\Omega$ \quad 1A\\1.20 A：$R=\dfrac{6.0}{1.20}=5.0$ $\Omega$ \quad 1A', r'0.40 A: $R=\dfrac{1.2}{0.40}=3.0$ $\Omega$ \quad 1A\\1.20 A: $R=\dfrac{6.0}{1.20}=5.0$ $\Omega$ \quad 1A', '1A+1A'),
     P(2, 3, r'一名學生在 1.20 A 處畫切線，量得切線斜率約為 %s V A$^{-1}$，於是說燈泡在 1.20 A 時的電阻是 %s $\Omega$。指出他的錯誤，並說明線圖上甚麼量代表電阻。' % (sf(tan12, 2), sf(tan12, 2)), r'A student draws a tangent at 1.20 A and finds its gradient to be about %s V A$^{-1}$. He states that the resistance of the lamp at 1.20 A is %s $\Omega$. Point out his mistake and state what quantity on the graph represents the resistance.' % (sf(tan12, 2), sf(tan12, 2)),
       r'電阻 $=\dfrac{V}{I}$，不是切線斜率 \quad 1\\電阻等於該點與原點連線的斜率 \quad 1', r'Resistance $=\dfrac{V}{I}$, not the gradient of the tangent \quad 1\\It equals the gradient of the line joining the point to the origin \quad 1', '1+1'),
     P(1, 2, r'由線圖判斷燈泡的電阻隨電流怎樣改變。', r'From the graph, deduce how the resistance of the lamp changes with current.',
       r'電阻隨電流增加而增加（例如 $\dfrac{V}{I}$ 由 0.40 A 時的 3.0 $\Omega$ 增至 1.60 A 時的 6.0 $\Omega$）。 \quad 1', r'The resistance increases as the current increases (e.g. $\dfrac{V}{I}$ rises from 3.0 $\Omega$ at 0.40 A to 6.0 $\Omega$ at 1.60 A). \quad 1', '1')],
    fig=gDd))

# IS7 中：描述實驗步驟
Q.append(sq(T, 2,
    r'一名學生要找出一個額定值為 6.0 V 的燈絲燈泡的 $I$–$V$ 特性曲線（包括電壓的正值和負值）。他可使用一個 6.0 V 電池、一個變阻器、一個安培計、一個伏特計、一個開關及連接導線。',
    r'A student wants to obtain the $I$–$V$ characteristic curve (for both positive and negative voltages) of a filament lamp rated at 6.0 V. He may use a 6.0 V battery, a rheostat, an ammeter, a voltmeter, a switch and connecting wires.',
    [P(3, 5, r'描述實驗步驟。', r'Describe the procedure of the experiment.',
       r'把電池、開關、變阻器、安培計和燈泡串聯，伏特計與燈泡並聯 \quad 1\\調校變阻器，記錄多組伏特計和安培計的讀數，繪畫 $I$ 對 $V$ 的線圖 \quad 1\\把電池兩極的接線對調，重複步驟，以取得負值的讀數 \quad 1',
       r'Connect the battery, switch, rheostat, ammeter and lamp in series, with the voltmeter in parallel with the lamp \quad 1\\Adjust the rheostat and record several sets of voltmeter and ammeter readings; plot $I$ against $V$ \quad 1\\Reverse the connections to the battery and repeat to obtain readings for negative values \quad 1', '1+1+1'),
     P(1, 2, r'實驗時應注意甚麼，以免損壞燈泡？', r'What precaution should be taken to avoid damaging the lamp?',
       r'燈泡兩端的電壓不可超過 6.0 V（額定電壓）。 \quad 1', r'The voltage across the lamp must not exceed 6.0 V (its rated voltage). \quad 1', '1'),
     P(1, 2, r'每次調校變阻器後，為何要稍等片刻才記錄讀數？', r'Why should the student wait a moment after each adjustment of the rheostat before taking readings?',
       r'讓燈絲的温度（因而電阻）穩定下來，讀數才穩定。 \quad 1', r'To let the temperature (and hence the resistance) of the filament become steady, so that the readings are steady. \quad 1', '1')]))

# IS8 難：開燈瞬間電流
V8 = [0.5, 2.0, 6.0, 12.0]
I8 = [0.15, LBd[2], LBd[6], LBd[12]]
R05, R12 = 0.5 / 0.15, 12 / LBd[12]
I0 = 12 / R05
t8 = table([('$V$ / V', ['0.5', '2.0', '6.0', '12.0']), ('$I$ / A', ['%.2f' % i for i in I8])], hw=1.6, cw=1.2)
Q.append(sq(T, 3,
    r'一個額定值為 12 V 的燈絲燈泡在不同電壓下的電流如下表。電壓為 0.5 V 時，燈絲幾乎仍在室温。',
    r'The table shows the current through a filament lamp rated at 12 V at different voltages. At 0.5 V, the filament is still nearly at room temperature.',
    [P(2, 2, r'求燈泡在 0.5 V 及 12.0 V 時的電阻。', r'Find the resistance of the lamp at 0.5 V and at 12.0 V.',
       r'0.5 V：$R=\dfrac{0.5}{0.15}=%s$ $\Omega$ \quad 1A\\12.0 V：$R=\dfrac{12.0}{1.35}=%s$ $\Omega$ \quad 1A' % (sf(R05), sf(R12)),
       r'0.5 V: $R=\dfrac{0.5}{0.15}=%s$ $\Omega$ \quad 1A\\12.0 V: $R=\dfrac{12.0}{1.35}=%s$ $\Omega$ \quad 1A' % (sf(R05), sf(R12)), '1A+1A'),
     P(2, 2, r'把燈泡直接接到 12 V 電源。估計開關合上一瞬間通過燈泡的電流。', r'The lamp is connected directly to a 12 V supply. Estimate the current through the lamp at the instant the switch is closed.',
       r'開關合上瞬間燈絲仍是冷的，電阻約 %s $\Omega$ \quad 1M\\$I\approx\dfrac{12}{%s}=%s$ A \quad 1A' % (sf(R05), sf(R05), sf(I0, 2)),
       r'At the instant of switching on, the filament is still cold, with resistance about %s $\Omega$ \quad 1M\\$I\approx\dfrac{12}{%s}=%s$ A \quad 1A' % (sf(R05), sf(R05), sf(I0, 2)), '1M+1A'),
     P(2, 3, r'解釋為何燈泡發亮後，電流會減小至 1.35 A 並保持穩定。', r'Explain why the current falls to 1.35 A and then stays steady after the lamp lights up.',
       r'電流令燈絲温度上升，電阻增大，電流因而減小 \quad 1\\當燈絲產生熱的速率等於散失熱的速率時，温度及電阻不再改變，電流穩定 \quad 1',
       r'The current heats the filament, its resistance increases and so the current decreases \quad 1\\When the rate of heat production equals the rate of heat loss, the temperature and resistance stop changing, so the current becomes steady \quad 1', '1+1')],
    fig=t8))

# IS9 中：由 R–V 數據求電流並預測
V9 = [1.0, 2.0, 4.0, 6.0]
R9 = [5.0, 6.25, 8.0, 10.0]
I9 = [v / r for v, r in zip(V9, R9)]
t9 = table([('$V$ / V', ['1.0', '2.0', '4.0', '6.0']), ('$R$ / $\\Omega$', ['5.00', '6.25', '8.00', '10.0'])], hw=1.6, cw=1.2)
Q.append(sq(T, 2,
    r'下表列出一個燈絲燈泡在不同電壓 $V$ 下的電阻 $R$。',
    r'The table lists the resistance $R$ of a filament lamp at different voltages $V$.',
    [P(2, 2, r'求每個電壓下通過燈泡的電流。', r'Find the current through the lamp at each voltage.',
       r'$I=\dfrac{V}{R}$ \quad 1M\\%s A \quad 1A' % '、'.join(sf(i, 2) for i in I9), r'$I=\dfrac{V}{R}$ \quad 1M\\%s A \quad 1A' % ', '.join(sf(i, 2) for i in I9), '1M+1A'),
     P(1, 2, r'這個燈泡是不是歐姆導體？試加以解釋。', r'Is this lamp an ohmic conductor? Explain.',
       r'不是：電阻隨電壓改變（電流與電壓不成正比）。 \quad 1', r'No: its resistance changes with voltage (the current is not proportional to the voltage). \quad 1', '1'),
     P(2, 3, r'一名學生假設燈泡在 8.0 V 時的電阻仍是 10.0 $\Omega$，預測電流為 0.80 A。實際的電流會比 0.80 A 大還是小？試加以解釋。', r'A student assumes that the resistance of the lamp at 8.0 V is still 10.0 $\Omega$ and predicts a current of 0.80 A. Would the actual current be larger or smaller than 0.80 A? Explain.',
       r'較小 \quad 1\\電壓增加時燈絲更熱，電阻會大於 10.0 $\Omega$，所以 $I=\dfrac{8.0}{R}<0.80$ A \quad 1',
       r'Smaller \quad 1\\At a higher voltage the filament is hotter and its resistance is more than 10.0 $\Omega$, so $I=\dfrac{8.0}{R}<0.80$ A \quad 1', '1+1')],
    fig=t9))

# IS10 難：二極管 + 150 Ω（逆向）
Vr = 0.022 * 150
Vd = 4.0 - Vr
Rd = Vd / 0.022
I10 = (6.0 - Vd) / 150
Rd2 = Vd / I10
assert abs(Vd - 0.70) < 1e-9
c10 = C(r'\draw (0,0) to[D*] (2.2,0) to[R,l={150 $\Omega$}] (4.6,0) -- (4.6,-1.5) to[rmeter,t=A] (3,-1.5) to[battery1,l_={4.0 V}] (1,-1.5) -- (0,-1.5) -- (0,0);', 1.1)
Q.append(sq(T, 3,
    r'圖示電路中，一個處於正向偏壓的二極管與一個 150 $\Omega$ 的電阻器及一個安培計串聯，接到一個 4.0 V 的電池（內電阻可忽略不計）。安培計的讀數為 22 mA。',
    r'In the circuit shown, a forward-biased diode is connected in series with a 150 $\Omega$ resistor and an ammeter to a 4.0 V battery of negligible internal resistance. The ammeter reads 22 mA.',
    [P(2, 2, r'求二極管兩端的電壓。', r'Find the voltage across the diode.',
       r'$V_R=(0.022)(150)=%s$ V \quad 1M\\$V_D=4.0-%s=%s$ V \quad 1A' % (sf(Vr, 2), sf(Vr, 2), sf(Vd, 2)),
       r'$V_R=(0.022)(150)=%s$ V \quad 1M\\$V_D=4.0-%s=%s$ V \quad 1A' % (sf(Vr, 2), sf(Vr, 2), sf(Vd, 2)), '1M+1A'),
     P(1, 1, r'求此時二極管的電阻。', r'Find the resistance of the diode at this moment.',
       r'$R_D=\dfrac{%s}{0.022}=%s$ $\Omega$ \quad 1A' % (sf(Vd, 2), sf(Rd)), r'$R_D=\dfrac{%s}{0.022}=%s$ $\Omega$ \quad 1A' % (sf(Vd, 2), sf(Rd)), '1A'),
     P(2, 3, r'把電池換成 6.0 V 的電池。假設二極管兩端的電壓保持為 %s V，求新的電流及二極管的電阻，並由此說明二極管不是歐姆導體。' % sf(Vd, 2), r'The battery is replaced by a 6.0 V battery. Assuming the voltage across the diode stays at %s V, find the new current and the resistance of the diode, and hence explain why the diode is not an ohmic conductor.' % sf(Vd, 2),
       r'$I=\dfrac{6.0-%s}{150}=%s$ A，$R_D=\dfrac{%s}{%s}=%s$ $\Omega$ \quad 1A\\電阻隨電流改變（電壓幾乎不變而電流增加），所以不是歐姆導體 \quad 1' % (sf(Vd, 2), sf(I10, 3), sf(Vd, 2), sf(I10, 3), sf(Rd2, 3)),
       r'$I=\dfrac{6.0-%s}{150}=%s$ A, $R_D=\dfrac{%s}{%s}=%s$ $\Omega$ \quad 1A\\The resistance changes with current (the current increases while the voltage hardly changes), so it is not ohmic \quad 1' % (sf(Vd, 2), sf(I10, 3), sf(Vd, 2), sf(I10, 3), sf(Rd2, 3)), '1A+1'),
     P(1, 2, r'在 4.0 V 的原電路中把二極管反轉接駁。安培計的讀數及電阻器兩端的電壓約為多少？', r'In the original 4.0 V circuit, the diode is reversed. What are the approximate ammeter reading and the voltage across the resistor?',
       r'兩者都約為零（二極管反向偏壓，幾乎沒有電流）。 \quad 1', r'Both are about zero (the diode is reverse-biased, so there is almost no current). \quad 1', '1')],
    fig=c10))

# ---------- S ----------
Q.append(S(T, 1, 2, 2,
    r'在一個 $I$–$V$ 實驗中，一個電阻器兩端的電壓為 2.4 V 時，安培計的讀數為 150 mA。求電阻器的電阻。',
    r'In an $I$–$V$ experiment, the ammeter reads 150 mA when the voltage across a resistor is 2.4 V. Find the resistance of the resistor.',
    r'$I=0.150$ A \quad 1M\\$R=\dfrac{2.4}{0.150}=16$ $\Omega$ \quad 1A', r'$I=0.150$ A \quad 1M\\$R=\dfrac{2.4}{0.150}=16$ $\Omega$ \quad 1A'))

Q.append(S(T, 1, 2, 3,
    r'一個燈絲燈泡兩端的電壓為 1.2 V 時，電流為 0.15 A；電壓為 9.0 V 時，電流為 0.36 A。分別求燈泡在這兩個電壓下的電阻。',
    r'When the voltage across a filament lamp is 1.2 V, the current is 0.15 A; when the voltage is 9.0 V, the current is 0.36 A. Find the resistance of the lamp at each of these voltages.',
    r'1.2 V：$R=\dfrac{1.2}{0.15}=%s$ $\Omega$ \quad 1A\\9.0 V：$R=\dfrac{9.0}{0.36}=%s$ $\Omega$ \quad 1A' % (sf(1.2 / 0.15, 2), sf(9.0 / 0.36, 2)),
    r'1.2 V: $R=\dfrac{1.2}{0.15}=%s$ $\Omega$ \quad 1A\\9.0 V: $R=\dfrac{9.0}{0.36}=%s$ $\Omega$ \quad 1A' % (sf(1.2 / 0.15, 2), sf(9.0 / 0.36, 2))))

Q.append(S(T, 1, 2, 2,
    r'一個歐姆導體兩端的電壓為 1.5 V 時，電流為 60 mA。求電壓為 4.5 V 時的電流（温度不變）。',
    r'When the voltage across an ohmic conductor is 1.5 V, the current is 60 mA. Find the current when the voltage is 4.5 V (temperature unchanged).',
    r'$I\propto V$ \quad 1M\\$I=60\times\dfrac{4.5}{1.5}=180$ mA \quad 1A', r'$I\propto V$ \quad 1M\\$I=60\times\dfrac{4.5}{1.5}=180$ mA \quad 1A'))

r1, r2 = 2.0 / 0.25, 9.0 / 0.60
Q.append(S(T, 2, 3, 3,
    r'一個燈絲燈泡兩端的電壓為 2.0 V 時，電流為 0.25 A；電壓為 9.0 V 時，電流為 0.60 A。求燈泡電阻增加的百分率。',
    r'When the voltage across a filament lamp is 2.0 V, the current is 0.25 A; when the voltage is 9.0 V, the current is 0.60 A. Find the percentage increase in the resistance of the lamp.',
    r'$R_1=\dfrac{2.0}{0.25}=%s$ $\Omega$，$R_2=\dfrac{9.0}{0.60}=%s$ $\Omega$ \quad 1M\\增加 $=\dfrac{%s-%s}{%s}\times100\%%$ \quad 1M\\$=%s\%%$ \quad 1A' % (sf(r1, 2), sf(r2, 2), sf(r2, 2), sf(r1, 2), sf(r1, 2), sf((r2 - r1) / r1 * 100, 3)),
    r'$R_1=\dfrac{2.0}{0.25}=%s$ $\Omega$, $R_2=\dfrac{9.0}{0.60}=%s$ $\Omega$ \quad 1M\\Increase $=\dfrac{%s-%s}{%s}\times100\%%$ \quad 1M\\$=%s\%%$ \quad 1A' % (sf(r1, 2), sf(r2, 2), sf(r2, 2), sf(r1, 2), sf(r1, 2), sf((r2 - r1) / r1 * 100, 3))))

Rl = (4.5 - 1.8) / 0.012
Q.append(S(T, 2, 2, 3,
    r'一個紅色發光二極管在電流為 12 mA 時，兩端的電壓為 1.8 V。要把它與一個電阻器串聯，接到一個 4.5 V 電池（內電阻可忽略不計），使電流為 12 mA。求電阻器的電阻。',
    r'A red light-emitting diode has a voltage of 1.8 V across it when the current is 12 mA. It is to be connected in series with a resistor to a 4.5 V battery of negligible internal resistance so that the current is 12 mA. Find the resistance of the resistor.',
    r'$V_R=4.5-1.8=2.7$ V \quad 1M\\$R=\dfrac{2.7}{0.012}=%s$ $\Omega$ \quad 1A' % sf(Rl, 3),
    r'$V_R=4.5-1.8=2.7$ V \quad 1M\\$R=\dfrac{2.7}{0.012}=%s$ $\Omega$ \quad 1A' % sf(Rl, 3)))

Q.append(S(T, 2, 2, 3,
    r'一個燈絲燈泡的 $I$–$V$ 線圖上，點 (8.0 V, 0.50 A) 的切線斜率為 0.025 A V$^{-1}$。一名學生由此說燈泡在 8.0 V 時的電阻是 40 $\Omega$。求燈泡在 8.0 V 時的正確電阻，並指出學生的錯誤。',
    r'On the $I$–$V$ graph of a filament lamp, the tangent at the point (8.0 V, 0.50 A) has a gradient of 0.025 A V$^{-1}$. A student therefore claims that the resistance of the lamp at 8.0 V is 40 $\Omega$. Find the correct resistance at 8.0 V and point out the student’s mistake.',
    r'$R=\dfrac{V}{I}=\dfrac{8.0}{0.50}=16$ $\Omega$ \quad 1A\\電阻是該點的 $\dfrac{V}{I}$，不是切線斜率的倒數 \quad 1',
    r'$R=\dfrac{V}{I}=\dfrac{8.0}{0.50}=16$ $\Omega$ \quad 1A\\Resistance is $\dfrac{V}{I}$ at the point, not the reciprocal of the gradient of the tangent \quad 1'))

IR6 = 0.70 - 6.0 / 15
Rx = 6.0 / IR6
I3 = 3.0 / 10 + 3.0 / Rx
Q.append(S(T, 3, 3, 4,
    r'一個燈絲燈泡在 3.0 V 時的電阻為 10 $\Omega$，在 6.0 V 時的電阻為 15 $\Omega$。把燈泡與一個定值電阻器 $R$ 並聯，接到一個 6.0 V 電源（內電阻可忽略不計），總電流為 0.70 A。若把電源電壓改為 3.0 V，總電流是多少？',
    r'A filament lamp has a resistance of 10 $\Omega$ at 3.0 V and 15 $\Omega$ at 6.0 V. The lamp is connected in parallel with a fixed resistor $R$ to a 6.0 V supply of negligible internal resistance, and the total current is 0.70 A. If the supply voltage is changed to 3.0 V, what is the total current?',
    r'6.0 V：$I_\text{燈}=\dfrac{6.0}{15}=0.40$ A，$I_R=0.30$ A，$R=\dfrac{6.0}{0.30}=%s$ $\Omega$ \quad 1M\\3.0 V：$I_\text{燈}=\dfrac{3.0}{10}=0.30$ A，$I_R=\dfrac{3.0}{%s}=%s$ A \quad 1M\\總電流 $=%s$ A \quad 1A' % (sf(Rx, 2), sf(Rx, 2), sf(3 / Rx, 2), sf(I3, 2)),
    r'At 6.0 V: $I_\text{lamp}=\dfrac{6.0}{15}=0.40$ A, $I_R=0.30$ A, $R=\dfrac{6.0}{0.30}=%s$ $\Omega$ \quad 1M\\At 3.0 V: $I_\text{lamp}=\dfrac{3.0}{10}=0.30$ A, $I_R=\dfrac{3.0}{%s}=%s$ A \quad 1M\\Total current $=%s$ A \quad 1A' % (sf(Rx, 2), sf(Rx, 2), sf(3 / Rx, 2), sf(I3, 2))))

# =====================================================================
# 電功率 power
# =====================================================================
T = 'power'

# ---------- MC ----------
# P1 易：USB 風扇能量
Q.append(mc(T, 1,
    r'一把 USB 風扇在 5.0 V 下運作，電流為 0.40 A。風扇運作 10 分鐘消耗多少電能？',
    r'A USB fan operates at 5.0 V and draws a current of 0.40 A. How much electrical energy does it consume in 10 minutes?',
    '1200 J', ['20 J', '7500 J', '72000 J'],
    r'$P=VI=5.0\times0.40=2.0$ W；$E=Pt=2.0\times(10\times60)=1200$ J。20 J：時間沒有由分鐘換算成秒；7500 J：用了 $\dfrac{V}{I}$ 當作功率；72000 J：把 10 分鐘當作 10 小時。',
    r'$P=VI=5.0\times0.40=2.0$ W; $E=Pt=2.0\times(10\times60)=1200$ J. 20 J: time not converted from minutes to seconds; 7500 J: $\dfrac{V}{I}$ used as power; 72000 J: 10 minutes taken as 10 hours.',
    keys=[1200, 20, 7500, 72000]))

# P2 易：P = I²R
Q.append(mc(T, 1,
    r'一個 5.0 $\Omega$ 的電阻器中有 2.0 A 的電流通過。電阻器消耗的功率是多少？',
    r'A current of 2.0 A flows through a 5.0 $\Omega$ resistor. What is the power dissipated in the resistor?',
    '20 W', ['0.80 W', '2.5 W', '10 W'],
    r'$P=I^2R=(2.0)^2(5.0)=20$ W。10 W：用了 $IR$（那是電壓）；0.80 W：用了 $\dfrac{I^2}{R}$；2.5 W：用了 $\dfrac{R}{I}$。',
    r'$P=I^2R=(2.0)^2(5.0)=20$ W. 10 W: $IR$ used (that is the voltage); 0.80 W: $\dfrac{I^2}{R}$ used; 2.5 W: $\dfrac{R}{I}$ used.',
    keys=[20, 0.8, 2.5, 10]))

# P3 易：由額定值求電阻
Q.append(mc(T, 1,
    r'一部電暖爐的額定值為「220 V，1210 W」。電暖爐正常運作時，發熱元件的電阻是多少？',
    r'A heater is rated “220 V, 1210 W”. What is the resistance of its heating element when it operates normally?',
    '40 ' + OM, [sf(1210 / 220 ** 2, 2) + ' ' + OM, sf(220 / 1210, 2) + ' ' + OM, sf(1210 / 220, 2) + ' ' + OM],
    r'$R=\dfrac{V^2}{P}=\dfrac{220^2}{1210}=40$ $\Omega$。%s $\Omega$：計算了 $\dfrac{P}{V}$（那是電流 %s A）；%s $\Omega$：計算了 $\dfrac{V}{P}$；%s $\Omega$：計算了 $\dfrac{P}{V^2}$。' % (sf(1210 / 220, 2), sf(1210 / 220, 2), sf(220 / 1210, 2), sf(1210 / 220 ** 2, 2)),
    r'$R=\dfrac{V^2}{P}=\dfrac{220^2}{1210}=40$ $\Omega$. %s $\Omega$: $\dfrac{P}{V}$ calculated (that is the current, %s A); %s $\Omega$: $\dfrac{V}{P}$ calculated; %s $\Omega$: $\dfrac{P}{V^2}$ calculated.' % (sf(1210 / 220, 2), sf(1210 / 220, 2), sf(220 / 1210, 2), sf(1210 / 220 ** 2, 2)),
    keys=[40, 1210 / 220 ** 2, 220 / 1210, 1210 / 220]))

# P4 易：低於額定電壓
P4 = 60 * (18 / 24) ** 2
Q.append(mc(T, 1,
    r'一個額定值為「24 V，60 W」的燈泡接到 18 V 的電源。假設燈泡的電阻不變，燈泡的功率是多少？',
    r'A lamp rated “24 V, 60 W” is connected to an 18 V supply. Assuming the resistance of the lamp is unchanged, what is the power of the lamp?',
    sf(P4) + ' W', ['45.0 W', '60.0 W', '80.0 W'],
    r'$R=\dfrac{24^2}{60}=9.6$ $\Omega$，$P=\dfrac{18^2}{9.6}=%s$ W（或 $P\propto V^2$：$60\times\left(\dfrac{18}{24}\right)^2$）。45.0 W：誤以為 $P\propto V$；60.0 W：誤以為功率不變；80.0 W：誤以為 $P\propto V$，並把比例倒轉。' % sf(P4),
    r'$R=\dfrac{24^2}{60}=9.6$ $\Omega$, $P=\dfrac{18^2}{9.6}=%s$ W (or $P\propto V^2$: $60\times\left(\dfrac{18}{24}\right)^2$). 45.0 W: $P\propto V$ wrongly assumed; 60.0 W: power wrongly taken as unchanged; 80.0 W: $P\propto V$ wrongly assumed and the ratio inverted.' % sf(P4),
    keys=[P4, 45, 60, 80]))

# P5 易：單位判斷
Q.append(mcs(T, 1,
    r'以下哪些陳述是正確的？\\(1) 燈泡的亮度取決於它消耗的功率。\\(2) 1 W $=1$ J s$^{-1}$。\\(3) 1 W $=1$ A$^2$ $\Omega$。',
    r'Which of the following statements are correct?\\(1) The brightness of a lamp depends on the power it consumes.\\(2) 1 W $=1$ J s$^{-1}$.\\(3) 1 W $=1$ A$^2$ $\Omega$.',
    '123', ['12', '13', '23'],
    r'(1) 對：功率愈大，每秒轉換成光和熱的能量愈多。(2) 對：功率是能量轉換的速率，1 W 即每秒 1 J。(3) 對：由 $P=I^2R$，1 W $=1$ A$^2$ $\Omega$（注意不是 A $\Omega$，A $\Omega$ 是電壓的單位 V）。',
    r'(1) Correct: the larger the power, the more energy is converted into light and heat per second. (2) Correct: power is the rate of energy conversion, so 1 W is 1 J per second. (3) Correct: from $P=I^2R$, 1 W $=1$ A$^2$ $\Omega$ (note: not A $\Omega$, which is the unit of voltage, V).'))

# P6 中：燈泡 A 線圖求 4.0 V 時的功率
P6 = 4 * LEd[4]
Pw6 = 4 ** 2 / (6 / LEd[6])
Q.append(mc(T, 2,
    r'下圖顯示一個燈絲燈泡的 $I$–$V$ 線圖。燈泡兩端的電壓為 4.0 V 時，它的功率是多少？',
    r'The graph shows the $I$–$V$ graph of a filament lamp. What is the power of the lamp when the voltage across it is 4.0 V?',
    sf(P6) + ' W', [sf(Pw6) + ' W', sf(4 * LEd[6]) + ' W', sf(P6 / 2) + ' W'],
    r'由線圖 4.0 V 時 $I=%.2f$ A，$P=VI=4.0\times%.2f=%s$ W。%s W：用了燈泡在 6.0 V 時的電阻計 $\dfrac{V^2}{R}$；%s W：讀錯了電流（用了 6.0 V 時的電流）；%s W：多除了 2。' % (LEd[4], LEd[4], sf(P6), sf(Pw6), sf(4 * LEd[6]), sf(P6 / 2)),
    r'From the graph $I=%.2f$ A at 4.0 V, so $P=VI=4.0\times%.2f=%s$ W. %s W: the resistance at 6.0 V used in $\dfrac{V^2}{R}$; %s W: current misread (the current at 6.0 V used); %s W: wrongly divided by 2.' % (LEd[4], LEd[4], sf(P6), sf(Pw6), sf(4 * LEd[6]), sf(P6 / 2)),
    keys=[P6, Pw6, 4 * LEd[6], P6 / 2], fig=gLE()))

# P7 中：功率比
r7 = 6 * LEd[6] / (2 * LEd[2])
Q.append(mc(T, 2,
    r'下圖顯示一個燈絲燈泡的 $I$–$V$ 線圖。燈泡兩端的電壓由 2.0 V 增至 6.0 V，燈泡的功率變為原來的多少倍？',
    r'The graph shows the $I$–$V$ graph of a filament lamp. The voltage across the lamp is increased from 2.0 V to 6.0 V. How many times the original value does the power of the lamp become?',
    sf(r7), ['%s' % sf(LEd[6] / LEd[2]), '3.00', '9.00'],
    r'$P=VI$：$\dfrac{P_6}{P_2}=\dfrac{6.0\times%.2f}{2.0\times%.2f}=%s$。9.00：誤以為電阻不變（$P\propto V^2$）；3.00：只考慮電壓的比；%s：只考慮電流的比。燈絲變熱，電阻增大，所以倍數小於 9。' % (LEd[6], LEd[2], sf(r7), sf(LEd[6] / LEd[2])),
    r'$P=VI$: $\dfrac{P_6}{P_2}=\dfrac{6.0\times%.2f}{2.0\times%.2f}=%s$. 9.00: resistance wrongly taken as constant ($P\propto V^2$); 3.00: only the voltage ratio used; %s: only the current ratio used. The filament gets hotter and its resistance increases, so the factor is less than 9.' % (LEd[6], LEd[2], sf(r7), sf(LEd[6] / LEd[2])),
    keys=[r7, LEd[6] / LEd[2], 3, 9], fig=gLE()))

# P8 中：粗幼不同的發熱線並聯
Q.append(mc(T, 2,
    r'兩條以相同物料製成、長度相同的發熱線 X 和 Y 並聯，接到同一電源。Y 的直徑是 X 的兩倍。X 的功率與 Y 的功率之比是多少？',
    r'Two heating wires X and Y made of the same material and of the same length are connected in parallel to the same supply. The diameter of Y is twice that of X. What is the ratio of the power of X to that of Y?',
    '1 : 4', ['1 : 2', '2 : 1', '4 : 1'],
    r'$R\propto\dfrac{1}{d^2}$，所以 $R_X=4R_Y$。並聯時電壓相同，$P=\dfrac{V^2}{R}\propto\dfrac{1}{R}$：$P_X:P_Y=1:4$。4 : 1：誤用 $P=I^2R$ 而以為電流相同；1 : 2、2 : 1：誤以為 $R\propto\dfrac{1}{d}$。',
    r'$R\propto\dfrac{1}{d^2}$, so $R_X=4R_Y$. In parallel the voltage is the same and $P=\dfrac{V^2}{R}\propto\dfrac{1}{R}$: $P_X:P_Y=1:4$. 4 : 1: $P=I^2R$ wrongly used with equal currents assumed; 1 : 2, 2 : 1: $R\propto\dfrac{1}{d}$ wrongly assumed.',
    keys=[0.25, 0.5, 2, 4]))

# P9 中：由額定功率及電流求電阻
Q.append(mc(T, 2,
    r'一個電阻器的額定功率為 0.25 W。當通過它的電流為 50 mA 時，它剛好以額定功率運作。電阻器的電阻是多少？',
    r'A resistor has a power rating of 0.25 W. It operates exactly at its rated power when the current through it is 50 mA. What is the resistance of the resistor?',
    '100 ' + OM, ['0.20 ' + OM, '5.0 ' + OM, r'$1.0\times10^{4}$ ' + OM],
    r'$R=\dfrac{P}{I^2}=\dfrac{0.25}{(0.050)^2}=100$ $\Omega$。5.0 $\Omega$：用了 $\dfrac{P}{I}$；0.20 $\Omega$：用了 $\dfrac{I}{P}$；$1.0\times10^{4}$ $\Omega$：把 50 mA 誤換算成 0.0050 A。',
    r'$R=\dfrac{P}{I^2}=\dfrac{0.25}{(0.050)^2}=100$ $\Omega$. 5.0 $\Omega$: $\dfrac{P}{I}$ used; 0.20 $\Omega$: $\dfrac{I}{P}$ used; $1.0\times10^{4}$ $\Omega$: 50 mA wrongly converted to 0.0050 A.',
    keys=[100, 0.2, 5, 1e4]))

# P10 難：兩燈串聯的最大電源電壓
Ra, Rb = 6 ** 2 / 12, 6 ** 2 / 3
Ia, Ib = 12 / 6, 3 / 6
Vmax = Ib * (Ra + Rb)
Q.append(mc(T, 3,
    r'燈泡 X 標有「6.0 V，12 W」，燈泡 Y 標有「6.0 V，3.0 W」。把它們串聯後接到一個可調校電壓的電源。假設燈泡的電阻不變，在不超過任何一個燈泡的額定值的情況下，電源電壓最大可以是多少？',
    r'Lamp X is marked “6.0 V, 12 W” and lamp Y is marked “6.0 V, 3.0 W”. They are connected in series to a variable-voltage supply. Assuming the resistances of the lamps are unchanged, what is the maximum supply voltage without exceeding the rating of either lamp?',
    sf(Vmax, 2) + ' V', ['6.0 V', '12 V', '30 V'],
    r'$R_X=\dfrac{6.0^2}{12}=%s$ $\Omega$，$R_Y=\dfrac{6.0^2}{3.0}=%s$ $\Omega$；額定電流 $I_X=%s$ A，$I_Y=%s$ A。串聯時電流相同，最大只可為 %s A：$V=%s\times(%s+%s)=%s$ V。12 V：誤以為兩燈都可在 6.0 V 下運作；30 V：用了 X 的額定電流 2.0 A；6.0 V：只考慮了一個燈泡。' % (sf(Ra, 2), sf(Rb, 2), sf(Ia, 2), sf(Ib, 2), sf(Ib, 2), sf(Ib, 2), sf(Ra, 2), sf(Rb, 2), sf(Vmax, 2)),
    r'$R_X=\dfrac{6.0^2}{12}=%s$ $\Omega$, $R_Y=\dfrac{6.0^2}{3.0}=%s$ $\Omega$; rated currents $I_X=%s$ A, $I_Y=%s$ A. In series the current is the same, so it can be at most %s A: $V=%s\times(%s+%s)=%s$ V. 12 V: both lamps wrongly assumed to work at 6.0 V; 30 V: rated current of X (2.0 A) used; 6.0 V: only one lamp considered.' % (sf(Ra, 2), sf(Rb, 2), sf(Ia, 2), sf(Ib, 2), sf(Ib, 2), sf(Ib, 2), sf(Ra, 2), sf(Rb, 2), sf(Vmax, 2)),
    keys=[Vmax, 6, 12, 30]))
assert abs(Vmax - 7.5) < 1e-9 and abs(Ia * (Ra + Rb) - 30) < 1e-9

# P11 中：比例 P ∝ V²
Q.append(mc(T, 2,
    r'一個定值電阻器兩端的電壓為 4.0 V 時，消耗的功率為 2.0 W。電壓增至 6.0 V 時，它消耗的功率是多少？',
    r'A fixed resistor dissipates 2.0 W when the voltage across it is 4.0 V. What power does it dissipate when the voltage is increased to 6.0 V?',
    '4.5 W', ['1.3 W', '2.0 W', '3.0 W'],
    r'$R$ 不變，$P\propto V^2$：$P=2.0\times\left(\dfrac{6.0}{4.0}\right)^2=4.5$ W。3.0 W：誤以為 $P\propto V$；2.0 W：誤以為功率不變；1.3 W：比例倒轉。',
    r'$R$ is constant, so $P\propto V^2$: $P=2.0\times\left(\dfrac{6.0}{4.0}\right)^2=4.5$ W. 3.0 W: $P\propto V$ wrongly assumed; 2.0 W: power wrongly taken as unchanged; 1.3 W: ratio inverted.',
    keys=[4.5, 1.33, 2, 3]))

# P12 中：燈泡 + 變阻器
Il = 0.75 / 2.5
Vrh = 4.5 - 2.5
Prh = Il * Vrh
Rl12 = 2.5 / Il
Q.append(mc(T, 2,
    r'一個標有「2.5 V，0.75 W」的燈泡與一個變阻器串聯，接到一個 4.5 V 的電池（內電阻可忽略不計）。調校變阻器至燈泡正常發亮。此時變阻器消耗的功率是多少？',
    r'A lamp marked “2.5 V, 0.75 W” is connected in series with a rheostat to a 4.5 V battery of negligible internal resistance. The rheostat is adjusted until the lamp lights normally. What is the power dissipated in the rheostat at this moment?',
    sf(Prh, 2) + ' W', [sf(Vrh ** 2 / Rl12, 2) + ' W', '0.75 W', sf(4.5 * Il, 2) + ' W'],
    r'燈泡正常發亮：$I=\dfrac{0.75}{2.5}=0.30$ A；變阻器兩端 $V=4.5-2.5=2.0$ V；$P=VI=2.0\times0.30=%s$ W。%s W：用了燈泡的電阻計 $\dfrac{V^2}{R}$；0.75 W：誤以為與燈泡相同；%s W：計算了整個電路的總功率。' % (sf(Prh, 2), sf(Vrh ** 2 / Rl12, 2), sf(4.5 * Il, 2)),
    r'The lamp lights normally: $I=\dfrac{0.75}{2.5}=0.30$ A; voltage across the rheostat $=4.5-2.5=2.0$ V; $P=VI=2.0\times0.30=%s$ W. %s W: the lamp’s resistance used in $\dfrac{V^2}{R}$; 0.75 W: taken as the same as the lamp; %s W: total power of the circuit calculated.' % (sf(Prh, 2), sf(Vrh ** 2 / Rl12, 2), sf(4.5 * Il, 2)),
    keys=[Prh, Vrh ** 2 / Rl12, 0.75, 4.5 * Il]))

# P13 難：網絡功率判斷
Rp = 1 / (1 / 8 + 1 / 24)
It = 24 / (6 + Rp)
Vp = It * Rp
P4o, P6o, P12o = It ** 2 * 6, Vp ** 2 / 8, Vp ** 2 / 24
c13 = C(r'\draw (0,0) to[R,l={6 $\Omega$}] (1.8,0); \draw (1.8,0.6) -- (1.8,-0.6); \draw (3.8,0.6) -- (3.8,-0.6);'
        r'\draw (1.8,0.6) to[R,l={8 $\Omega$}] (3.8,0.6); \draw (1.8,-0.6) to[R,l_={24 $\Omega$}] (3.8,-0.6);' + dot(1.8, 0) + dot(3.8, 0) +
        r'\draw (3.8,0) -- (4.4,0) -- (4.4,-1.6) to[battery1,l={24 V}] (0,-1.6) -- (0,0);', 1.2)
assert P4o > P6o > P12o and abs(P6o - 3 * P12o) < 1e-9 and abs(24 * It - 48) < 1e-9
Q.append(mcs(T, 3,
    r'圖示電路中，電池的電壓為 24 V，內電阻可忽略不計。以下哪些陳述是正確的？\\(1) 電路消耗的總功率是 96 W。\\(2) 6 $\Omega$ 電阻器消耗的功率最大。\\(3) 8 $\Omega$ 電阻器消耗的功率是 24 $\Omega$ 電阻器的三倍。',
    r'In the circuit shown, the battery has a voltage of 24 V and negligible internal resistance. Which of the following statements are correct?\\(1) The total power dissipated in the circuit is 96 W.\\(2) The 6 $\Omega$ resistor dissipates the greatest power.\\(3) The power dissipated in the 8 $\Omega$ resistor is three times that in the 24 $\Omega$ resistor.',
    '23', ['1', '2', '3'],
    r'並聯部分 $R=\dfrac{8\times24}{8+24}=%s$ $\Omega$，總電阻 %s $\Omega$，$I=%s$ A。$P_6=I^2R=%s$ W；並聯部分電壓 %s V，$P_8=\dfrac{%s^2}{8}=%s$ W，$P_{24}=%s$ W。(2)、(3) 對；總功率 $=24\times%s=%s$ W，(1) 錯（96 W 是誤用 $\dfrac{V^2}{R}$ 時只計算了 6 $\Omega$）。' % (sf(Rp, 2), sf(6 + Rp, 2), sf(It, 2), sf(P4o, 2), sf(Vp, 2), sf(Vp, 2), sf(P6o, 2), sf(P12o, 2), sf(It, 2), sf(24 * It, 2)),
    r'Parallel part $R=\dfrac{8\times24}{8+24}=%s$ $\Omega$, total resistance %s $\Omega$, $I=%s$ A. $P_6=I^2R=%s$ W; voltage across the parallel part %s V, $P_8=\dfrac{%s^2}{8}=%s$ W, $P_{24}=%s$ W. (2) and (3) are correct; total power $=24\times%s=%s$ W, so (1) is wrong (96 W comes from wrongly using $\dfrac{V^2}{R}$ with only the 6 $\Omega$).' % (sf(Rp, 2), sf(6 + Rp, 2), sf(It, 2), sf(P4o, 2), sf(Vp, 2), sf(Vp, 2), sf(P6o, 2), sf(P12o, 2), sf(It, 2), sf(24 * It, 2)),
    fig=c13))

# P14 中：P–I² 線圖斜率 = R
g14p = graph(0.40, 5.0, 4, 5, 5, 4, 0.2, r'$I^2$ / A$^2$', r'$P$ / W', [([(0, 0), (0.40, 4.8)], 'thick')], marks=[(0.25, 3.0)],
             xt=['0', '0.10', '0.20', '0.30', '0.40'])
Q.append(mc(T, 2,
    r'一名學生改變通過一個電阻器的電流 $I$，並量度它消耗的功率 $P$，然後繪畫 $P$ 對 $I^2$ 的線圖，如圖所示。電阻器的電阻是多少？',
    r'A student varies the current $I$ through a resistor and measures the power $P$ dissipated. A graph of $P$ against $I^2$ is plotted as shown. What is the resistance of the resistor?',
    '12 ' + OM, ['0.083 ' + OM, '0.75 ' + OM, '48 ' + OM],
    r'$P=I^2R$，斜率 $=R=\dfrac{3.0}{0.25}=12$ $\Omega$。0.083 $\Omega$：取了斜率的倒數；0.75 $\Omega$：把 $P$ 乘以 $I^2$；48 $\Omega$：誤把橫軸當作 $I$，再以 $\dfrac{3.0}{0.25^2}$ 計算。',
    r'$P=I^2R$, so gradient $=R=\dfrac{3.0}{0.25}=12$ $\Omega$. 0.083 $\Omega$: reciprocal of the gradient taken; 0.75 $\Omega$: $P$ multiplied by $I^2$; 48 $\Omega$: horizontal axis wrongly taken as $I$, giving $\dfrac{3.0}{0.25^2}$.',
    keys=[12, 0.083, 0.75, 48], fig=g14p))

# P15 難：鎳鉻發熱線功率
rh, l, d, V = 1.1e-6, 2.0, 0.40e-3, 12
A = math.pi * (d / 2) ** 2
R = rh * l / A
P15 = V ** 2 / R
Q.append(mc(T, 3,
    r'一個電熱器的發熱線用長 2.0 m、直徑 0.40 mm 的鎳鉻線製成，接到 12 V 的電源（內電阻可忽略不計）。鎳鉻的電阻率為 $1.1\times10^{-6}$ $\Omega$ m。假設電阻率不變，發熱線的功率是多少？',
    r'The heating wire of a heater is made of nichrome wire 2.0 m long and 0.40 mm in diameter. It is connected to a 12 V supply of negligible internal resistance. The resistivity of nichrome is $1.1\times10^{-6}$ $\Omega$ m. Assuming the resistivity is constant, what is the power of the heating wire?',
    sf(P15) + ' W', [sf(P15 * 4) + ' W', sf(P15 / math.pi) + ' W', sf(V / R) + ' W'],
    r'$A=\pi(0.20\times10^{-3})^2=%s$ m$^2$，$R=\dfrac{\rho l}{A}=%s$ $\Omega$，$P=\dfrac{V^2}{R}=\dfrac{12^2}{%s}=%s$ W。%s W：把直徑當作半徑（$R$ 小了 4 倍）；%s W：計算截面積時漏了 $\pi$；%s W：計算了 $\dfrac{V}{R}$（那是電流）。' % (sci(A), sf(R), sf(R), sf(P15), sf(P15 * 4), sf(P15 / math.pi), sf(V / R)),
    r'$A=\pi(0.20\times10^{-3})^2=%s$ m$^2$, $R=\dfrac{\rho l}{A}=%s$ $\Omega$, $P=\dfrac{V^2}{R}=\dfrac{12^2}{%s}=%s$ W. %s W: diameter used as radius ($R$ 4 times too small); %s W: $\pi$ omitted when finding the area; %s W: $\dfrac{V}{R}$ calculated (that is the current).' % (sci(A), sf(R), sf(R), sf(P15), sf(P15 * 4), sf(P15 / math.pi), sf(V / R)),
    keys=[P15, P15 * 4, P15 / math.pi, V / R]))

# P16 易：兩燈串聯與並聯
Q.append(mc(T, 1,
    r'兩個相同的燈泡先串聯，後並聯，每次都接到同一個電池（內電阻可忽略不計）。假設燈泡的電阻不變，串聯時每個燈泡的功率與並聯時每個燈泡的功率之比是多少？',
    r'Two identical lamps are first connected in series and then in parallel, each time to the same battery of negligible internal resistance. Assuming the resistance of each lamp is constant, what is the ratio of the power of each lamp in series to that in parallel?',
    '1 : 4', ['4 : 1', '1 : 2', '2 : 1'],
    r'串聯時每個燈泡兩端電壓為 $\dfrac{V}{2}$，$P=\dfrac{(V/2)^2}{R}=\dfrac{V^2}{4R}$；並聯時每個燈泡兩端電壓為 $V$，$P=\dfrac{V^2}{R}$。比為 1 : 4。1 : 2：誤以為 $P\propto V$；4 : 1、2 : 1：比例倒轉。',
    r'In series each lamp has $\dfrac{V}{2}$ across it, so $P=\dfrac{(V/2)^2}{R}=\dfrac{V^2}{4R}$; in parallel each has $V$, so $P=\dfrac{V^2}{R}$. The ratio is 1 : 4. 1 : 2: $P\propto V$ wrongly assumed; 4 : 1, 2 : 1: ratio inverted.',
    keys=[0.25, 4, 0.5, 2]))

# ---------- SQ ----------
# PS1 中：燈泡功率數據
V1 = [2.0, 4.0, 6.0, 8.0]
I1 = [0.25, 0.40, 0.50, 0.58]
P1 = [v * i for v, i in zip(V1, I1)]
t1p = table([('$V$ / V', ['%.1f' % v for v in V1]), ('$I$ / A', ['%.2f' % i for i in I1])], hw=1.6, cw=1.2)
Pc = P1[0] * (8 / 2) ** 2
Q.append(sq(T, 2,
    r'一名學生量度一個額定值為 8.0 V 的燈絲燈泡在不同電壓 $V$ 下的電流 $I$，結果如下表。',
    r'A student measures the current $I$ through a filament lamp rated at 8.0 V at different voltages $V$. The results are shown in the table.',
    [P(2, 2, r'計算燈泡在每個電壓下的功率。', r'Calculate the power of the lamp at each voltage.',
       r'$P=VI$ \quad 1M\\%s W \quad 1A' % '、'.join(sf(p, 3) for p in P1), r'$P=VI$ \quad 1M\\%s W \quad 1A' % ', '.join(sf(p, 3) for p in P1), '1M+1A'),
     P(1, 2, r'學生以為 $P\propto V^2$。若這是正確的，由 2.0 V 的數據預測 8.0 V 時的功率，並與實際值比較。', r'The student thinks that $P\propto V^2$. If this were correct, predict the power at 8.0 V from the data at 2.0 V, and compare it with the actual value.',
       r'預測 $P=%s\times\left(\dfrac{8.0}{2.0}\right)^2=%s$ W，比實際的 %s W 大得多。 \quad 1' % (sf(P1[0], 2), sf(Pc, 2), sf(P1[3], 3)),
       r'Predicted $P=%s\times\left(\dfrac{8.0}{2.0}\right)^2=%s$ W, much larger than the actual %s W. \quad 1' % (sf(P1[0], 2), sf(Pc, 2), sf(P1[3], 3)), '1'),
     P(2, 3, r'解釋為何 $P\propto V^2$ 不適用於這個燈泡。', r'Explain why $P\propto V^2$ does not apply to this lamp.',
       r'$P=\dfrac{V^2}{R}$ 只在 $R$ 不變時才有 $P\propto V^2$ \quad 1\\電壓增加時燈絲温度上升，電阻增大，所以功率增加得較少 \quad 1',
       r'$P=\dfrac{V^2}{R}$ gives $P\propto V^2$ only if $R$ is constant \quad 1\\As the voltage increases, the filament gets hotter and its resistance increases, so the power increases less \quad 1', '1+1'),
     P(1, 1, r'求燈泡正常發亮時的電阻。', r'Find the resistance of the lamp when it lights normally.',
       r'$R=\dfrac{8.0}{0.58}=%s$ $\Omega$ \quad 1A' % sf(8 / 0.58), r'$R=\dfrac{8.0}{0.58}=%s$ $\Omega$ \quad 1A' % sf(8 / 0.58), '1A')],
    fig=t1p))

# PS2 難：電熱手套
V, Pw, rh, d = 7.4, 5.0, 1.1e-6, 0.20e-3
R = V ** 2 / Pw
A = math.pi * (d / 2) ** 2
l = R * A / rh
Q.append(sq(T, 3,
    r'一隻電熱手套的發熱線由一個 7.4 V 的電池組供電（內電阻可忽略不計）。設計要求發熱線的功率為 5.0 W。發熱線用直徑 0.20 mm 的鎳鉻線製成，鎳鉻的電阻率為 $1.1\times10^{-6}$ $\Omega$ m。',
    r'The heating wire of an electric glove is powered by a 7.4 V battery pack of negligible internal resistance. The heating wire is designed to have a power of 5.0 W. It is made of nichrome wire of diameter 0.20 mm. The resistivity of nichrome is $1.1\times10^{-6}$ $\Omega$ m.',
    [P(2, 2, r'求發熱線所需的電阻。', r'Find the required resistance of the heating wire.',
       r'$P=\dfrac{V^2}{R}$ \quad 1M\\$R=\dfrac{7.4^2}{5.0}=%s$ $\Omega$ \quad 1A' % sf(R), r'$P=\dfrac{V^2}{R}$ \quad 1M\\$R=\dfrac{7.4^2}{5.0}=%s$ $\Omega$ \quad 1A' % sf(R), '1M+1A'),
     P(2, 3, r'求所需鎳鉻線的長度。', r'Find the length of nichrome wire required.',
       r'$A=\pi(0.10\times10^{-3})^2=%s$ m$^2$ \quad 1M\\$l=\dfrac{RA}{\rho}=%s$ m \quad 1A' % (sci(A), sf(l)), r'$A=\pi(0.10\times10^{-3})^2=%s$ m$^2$ \quad 1M\\$l=\dfrac{RA}{\rho}=%s$ m \quad 1A' % (sci(A), sf(l)), '1M+1A'),
     P(1, 1, r'求通過發熱線的電流。', r'Find the current through the heating wire.',
       r'$I=\dfrac{P}{V}=\dfrac{5.0}{7.4}=%s$ A \quad 1A' % sf(Pw / V), r'$I=\dfrac{P}{V}=\dfrac{5.0}{7.4}=%s$ A \quad 1A' % sf(Pw / V), '1A'),
     P(1, 2, r'若工人錯誤地只用了一半長度的鎳鉻線，發熱線的功率會是多少？', r'If a worker wrongly uses only half the length of nichrome wire, what would the power of the heating wire be?',
       r'$R$ 減半，$P=\dfrac{V^2}{R}$ 加倍，即 10 W。 \quad 1', r'$R$ is halved, so $P=\dfrac{V^2}{R}$ doubles to 10 W. \quad 1', '1')]))

# PS3 中：燈泡 A + 5.0 Ω 串聯於 5.2 V
assert abs(3 + LAd[3] * 5 - 5.2) < 1e-9
Pl, Pr = 3 * LAd[3], LAd[3] ** 2 * 5
Q.append(sq(T, 2,
    r'下圖顯示一個額定值為 6.0 V 的燈絲燈泡的 $I$–$V$ 線圖。',
    r'The graph shows the $I$–$V$ graph of a filament lamp rated at 6.0 V.',
    [P(1, 1, r'求燈泡的額定功率。', r'Find the power rating of the lamp.',
       r'$P=6.0\times%.2f=%s$ W \quad 1A' % (LAd[6], sf(6 * LAd[6])), r'$P=6.0\times%.2f=%s$ W \quad 1A' % (LAd[6], sf(6 * LAd[6])), '1A'),
     P(1, 2, r'把燈泡與一個 5.0 $\Omega$ 的電阻器串聯，接到一個 5.2 V 的電源（內電阻可忽略不計）。證明電路中的電流是 0.44 A。', r'The lamp is connected in series with a 5.0 $\Omega$ resistor to a 5.2 V supply of negligible internal resistance. Show that the current in the circuit is 0.44 A.',
       r'$I=0.44$ A 時，$V_\text{燈}=3.0$ V（由線圖），$V_R=0.44\times5.0=2.2$ V，總和 5.2 V。 \quad 1',
       r'When $I=0.44$ A, $V_\text{lamp}=3.0$ V (from the graph) and $V_R=0.44\times5.0=2.2$ V, total 5.2 V. \quad 1', '1'),
     P(2, 2, r'求 (b) 部中燈泡及電阻器各自消耗的功率。', r'Find the power dissipated in the lamp and in the resistor in (b).',
       r'$P_\text{燈}=3.0\times0.44=%s$ W \quad 1A\\$P_R=0.44^2\times5.0=%s$ W \quad 1A' % (sf(Pl), sf(Pr)),
       r'$P_\text{lamp}=3.0\times0.44=%s$ W \quad 1A\\$P_R=0.44^2\times5.0=%s$ W \quad 1A' % (sf(Pl), sf(Pr)), '1A+1A'),
     P(1, 2, r'(b) 部中燈泡的功率是否等於額定功率的一半？試加以解釋。', r'In (b), is the power of the lamp equal to half its power rating? Explain.',
       r'不是：%s W 只是額定功率的 %s\%%；燈泡兩端只有 3.0 V，電流也較小。 \quad 1' % (sf(Pl), sf(Pl / (6 * LAd[6]) * 100, 2)),
       r'No: %s W is only %s\%% of the rating; the lamp has only 3.0 V across it and the current is also smaller. \quad 1' % (sf(Pl), sf(Pl / (6 * LAd[6]) * 100, 2)), '1')],
    fig=gLA()))

# PS4 易：電烙鐵
Ir, Rr4, E5, P20 = 60 / 24, 24 ** 2 / 60, 60 * 300, 20 ** 2 / (24 ** 2 / 60)
Q.append(sq(T, 1,
    r'一枝電烙鐵的額定值為「24 V，60 W」。',
    r'A soldering iron is rated “24 V, 60 W”.',
    [P(1, 1, r'求電烙鐵正常運作時的電流。', r'Find the current when the soldering iron operates normally.',
       r'$I=\dfrac{P}{V}=\dfrac{60}{24}=%s$ A \quad 1A' % sf(Ir, 2), r'$I=\dfrac{P}{V}=\dfrac{60}{24}=%s$ A \quad 1A' % sf(Ir, 2), '1A'),
     P(1, 1, r'求它的電阻。', r'Find its resistance.',
       r'$R=\dfrac{V^2}{P}=\dfrac{24^2}{60}=%s$ $\Omega$ \quad 1A' % sf(Rr4, 2), r'$R=\dfrac{V^2}{P}=\dfrac{24^2}{60}=%s$ $\Omega$ \quad 1A' % sf(Rr4, 2), '1A'),
     P(1, 1, r'求它正常運作 5.0 分鐘所消耗的電能。', r'Find the electrical energy consumed in 5.0 minutes of normal operation.',
       r'$E=Pt=60\times300=%s$ J \quad 1A' % sf(E5, 2), r'$E=Pt=60\times300=%s$ J \quad 1A' % sf(E5, 2), '1A'),
     P(1, 2, r'若把它接到 20 V 的電源，假設電阻不變，求它的功率。', r'If it is connected to a 20 V supply, find its power, assuming its resistance is unchanged.',
       r'$P=\dfrac{20^2}{%s}=%s$ W \quad 1A' % (sf(Rr4, 2), sf(P20)), r'$P=\dfrac{20^2}{%s}=%s$ W \quad 1A' % (sf(Rr4, 2), sf(P20)), '1A')]))

# PS5 中：玩具車電動機
V5, I5, Rc = 6.0, 0.80, 1.5
Pin, Ph = V5 * I5, I5 ** 2 * Rc
Q.append(sq(T, 2,
    r'一部玩具車的電動機接到 6.0 V 的電池（內電阻可忽略不計）。電動機運轉時，通過它的電流為 0.80 A。電動機線圈的電阻為 1.5 $\Omega$。',
    r'The motor of a toy car is connected to a 6.0 V battery of negligible internal resistance. When the motor is running, the current through it is 0.80 A. The resistance of the motor coil is 1.5 $\Omega$.',
    [P(1, 1, r'求電動機的輸入功率。', r'Find the input power of the motor.',
       r'$P=VI=6.0\times0.80=%s$ W \quad 1A' % sf(Pin, 2), r'$P=VI=6.0\times0.80=%s$ W \quad 1A' % sf(Pin, 2), '1A'),
     P(1, 1, r'求線圈因電阻而產生熱的功率。', r'Find the rate at which heat is produced in the coil due to its resistance.',
       r'$P=I^2R=0.80^2\times1.5=%s$ W \quad 1A' % sf(Ph, 2), r'$P=I^2R=0.80^2\times1.5=%s$ W \quad 1A' % sf(Ph, 2), '1A'),
     P(1, 1, r'假設其餘能量全部轉換成動能，求電動機的機械輸出功率。', r'Assuming the rest of the energy is all converted into kinetic energy, find the mechanical output power of the motor.',
       r'$%s-%s=%s$ W \quad 1A' % (sf(Pin, 2), sf(Ph, 2), sf(Pin - Ph, 3)), r'$%s-%s=%s$ W \quad 1A' % (sf(Pin, 2), sf(Ph, 2), sf(Pin - Ph, 3)), '1A'),
     P(2, 3, r'一名學生用 $P=\dfrac{V^2}{R}=\dfrac{6.0^2}{1.5}$ 計算輸入功率，得出 24 W。解釋為何這個答案不正確。', r'A student calculates the input power as $P=\dfrac{V^2}{R}=\dfrac{6.0^2}{1.5}=24$ W. Explain why this answer is not correct.',
       r'電動機不是單純的電阻器，大部分電能轉換成動能，而不是全部變成熱 \quad 1\\所以 $I\neq\dfrac{V}{R}$（實際電流 0.80 A 遠小於 4.0 A），$\dfrac{V^2}{R}$ 不適用 \quad 1',
       r'The motor is not a simple resistor; most of the electrical energy is converted into kinetic energy rather than all into heat \quad 1\\So $I\neq\dfrac{V}{R}$ (the actual current 0.80 A is much less than 4.0 A) and $\dfrac{V^2}{R}$ does not apply \quad 1', '1+1')]))

# PS6 難：開關短路其中一個燈泡
Rl6, V6 = 12, 6.0
Pa = (V6 / (2 * Rl6)) ** 2 * Rl6
Pb = V6 ** 2 / Rl6
c6 = C(r'\draw (0,0) to[lamp,l={L$_1$}] (2,0) to[lamp,l={L$_2$}] (4,0) -- (4,-1.6) to[battery1,l_={6.0 V}] (0,-1.6) -- (0,0);'
       r'\draw (2,0) -- (2,1.0) to[nos,l={S}] (4,1.0) -- (4,0);' + dot(2, 0) + dot(4, 0), 1.2)
Q.append(sq(T, 3,
    r'圖示電路中，兩個相同的燈泡 L$_1$ 和 L$_2$ 串聯，接到一個 6.0 V 的電池（內電阻可忽略不計）。開關 S 與 L$_2$ 並聯。每個燈泡的電阻為 12 $\Omega$（在 (a)、(b) 部中假設不變）。',
    r'In the circuit shown, two identical lamps L$_1$ and L$_2$ are connected in series to a 6.0 V battery of negligible internal resistance. Switch S is connected in parallel with L$_2$. Each lamp has a resistance of 12 $\Omega$ (assumed constant in (a) and (b)).',
    [P(2, 2, r'S 斷開時，求每個燈泡的功率。', r'With S open, find the power of each lamp.',
       r'$I=\dfrac{6.0}{24}=0.25$ A \quad 1M\\$P=0.25^2\times12=%s$ W \quad 1A' % sf(Pa, 2), r'$I=\dfrac{6.0}{24}=0.25$ A \quad 1M\\$P=0.25^2\times12=%s$ W \quad 1A' % sf(Pa, 2), '1M+1A'),
     P(2, 2, r'S 閉合後，L$_1$ 和 L$_2$ 的功率各是多少？', r'After S is closed, what are the powers of L$_1$ and L$_2$?',
       r'L$_2$ 被短路，功率為 0 \quad 1\\L$_1$：$P=\dfrac{6.0^2}{12}=%s$ W（是原來的 4 倍） \quad 1' % sf(Pb, 2), r'L$_2$ is short-circuited, so its power is 0 \quad 1\\L$_1$: $P=\dfrac{6.0^2}{12}=%s$ W (4 times the original) \quad 1' % sf(Pb, 2), '1+1'),
     P(2, 3, r'實際上，S 閉合後 L$_1$ 的功率增加不足 4 倍。試加以解釋。', r'In practice, the power of L$_1$ increases by less than 4 times after S is closed. Explain.',
       r'S 閉合後 L$_1$ 兩端電壓及電流增加，燈絲温度上升 \quad 1\\電阻增大至大於 12 $\Omega$，所以 $P=\dfrac{V^2}{R}$ 小於 %s W \quad 1' % sf(Pb, 2),
       r'After S is closed, the voltage across and current through L$_1$ increase, so the filament gets hotter \quad 1\\Its resistance rises above 12 $\Omega$, so $P=\dfrac{V^2}{R}$ is less than %s W \quad 1' % sf(Pb, 2), '1+1')],
    fig=c6))

# PS7 中：P–V² 線圖
g7 = graph(50, 6, 5, 6, 5, 5, 0.12, r'$V^2$ / V$^2$', r'$P$ / W', [([(0, 0), (48, 6.0)], 'thick')], marks=[(40, 5.0)])
R7 = 40 / 5.0
Q.append(sq(T, 2,
    r'一名學生改變一個電阻器兩端的電壓 $V$，並量度它消耗的功率 $P$，然後繪畫 $P$ 對 $V^2$ 的線圖，如圖所示。',
    r'A student varies the voltage $V$ across a resistor and measures the power $P$ dissipated. A graph of $P$ against $V^2$ is plotted as shown.',
    [P(2, 2, r'由線圖求電阻器的電阻。', r'Find the resistance of the resistor from the graph.',
       r'$P=\dfrac{V^2}{R}$，斜率 $=\dfrac{1}{R}=\dfrac{5.0}{40}=0.125$ $\Omega^{-1}$ \quad 1M\\$R=%s$ $\Omega$ \quad 1A' % sf(R7, 2),
       r'$P=\dfrac{V^2}{R}$, gradient $=\dfrac{1}{R}=\dfrac{5.0}{40}=0.125$ $\Omega^{-1}$ \quad 1M\\$R=%s$ $\Omega$ \quad 1A' % sf(R7, 2), '1M+1A'),
     P(1, 1, r'預測電壓為 10 V 時電阻器的功率（假設電阻不變）。', r'Predict the power of the resistor when the voltage is 10 V (assuming the resistance is unchanged).',
       r'$P=\dfrac{10^2}{8.0}=12.5$ W \quad 1A', r'$P=\dfrac{10^2}{8.0}=12.5$ W \quad 1A', '1A'),
     P(2, 3, r'若改用一個燈絲燈泡做同一實驗，$P$ 對 $V^2$ 的線圖會是怎樣的？試加以解釋。', r'If a filament lamp is used instead in the same experiment, what would the graph of $P$ against $V^2$ look like? Explain.',
       r'一條穿過原點、斜率逐漸減小（向橫軸彎曲）的曲線 \quad 1\\斜率 $=\dfrac{1}{R}$，電壓增加時燈絲電阻增大，斜率減小 \quad 1',
       r'A curve through the origin whose gradient gradually decreases (bending towards the horizontal axis) \quad 1\\Gradient $=\dfrac{1}{R}$; as the voltage increases the filament resistance increases, so the gradient decreases \quad 1', '1+1')],
    fig=g7))

# PS8 易：小燈泡
Ib8, Rb8 = 0.60 / 3.0, 3.0 ** 2 / 0.60
Q.append(sq(T, 1,
    r'一個小燈泡的額定值為「3.0 V，0.60 W」。燈泡正常發亮 2.0 分鐘。',
    r'A small lamp is rated “3.0 V, 0.60 W”. It lights normally for 2.0 minutes.',
    [P(1, 1, r'求通過燈泡的電流。', r'Find the current through the lamp.',
       r'$I=\dfrac{0.60}{3.0}=%s$ A \quad 1A' % sf(Ib8, 2), r'$I=\dfrac{0.60}{3.0}=%s$ A \quad 1A' % sf(Ib8, 2), '1A'),
     P(1, 1, r'求燈泡正常發亮時的電阻。', r'Find the resistance of the lamp when it lights normally.',
       r'$R=\dfrac{V}{I}=\dfrac{3.0}{0.20}=%s$ $\Omega$ \quad 1A' % sf(Rb8, 2), r'$R=\dfrac{V}{I}=\dfrac{3.0}{0.20}=%s$ $\Omega$ \quad 1A' % sf(Rb8, 2), '1A'),
     P(1, 1, r'求燈泡在 2.0 分鐘內消耗的電能。', r'Find the electrical energy consumed by the lamp in 2.0 minutes.',
       r'$E=Pt=0.60\times120=%s$ J \quad 1A' % sf(0.6 * 120, 2), r'$E=Pt=0.60\times120=%s$ J \quad 1A' % sf(0.6 * 120, 2), '1A'),
     P(1, 1, r'求在 2.0 分鐘內通過燈泡的電荷量。', r'Find the charge passing through the lamp in 2.0 minutes.',
       r'$Q=It=0.20\times120=%s$ C \quad 1A' % sf(0.2 * 120, 2), r'$Q=It=0.20\times120=%s$ C \quad 1A' % sf(0.2 * 120, 2), '1A')]))

# PS9 難：同一條發熱線的兩種接法
Rw, Vs = 48, 24
PA = Vs ** 2 / Rw
RB = (Rw / 2) / 2
PB = Vs ** 2 / RB
Ih = Vs / (Rw / 2)
Q.append(sq(T, 3,
    r'一條均勻發熱線的總電阻為 48 $\Omega$，每段發熱線可承受的最大電流為 1.5 A。設計者考慮兩種接法，都接到 24 V 的電源（內電阻可忽略不計）：\\設計 A：把整條發熱線接到電源。\\設計 B：把發熱線剪成長度相等的兩半，再把兩半並聯後接到電源。\\假設發熱線的電阻率不變。',
    r'A uniform heating wire has a total resistance of 48 $\Omega$. Each piece of the wire can carry a maximum current of 1.5 A. A designer considers two arrangements, both connected to a 24 V supply of negligible internal resistance:\\Design A: the whole wire is connected to the supply.\\Design B: the wire is cut into two halves of equal length, which are then connected in parallel to the supply.\\Assume the resistivity of the wire is constant.',
    [P(1, 1, r'求設計 A 的功率。', r'Find the power of design A.',
       r'$P_A=\dfrac{24^2}{48}=%s$ W \quad 1A' % sf(PA, 2), r'$P_A=\dfrac{24^2}{48}=%s$ W \quad 1A' % sf(PA, 2), '1A'),
     P(2, 2, r'求設計 B 的總電阻及總功率。', r'Find the total resistance and total power of design B.',
       r'每半 24 $\Omega$，並聯 $R_B=12$ $\Omega$ \quad 1A\\$P_B=\dfrac{24^2}{12}=%s$ W \quad 1A' % sf(PB, 2), r'Each half is 24 $\Omega$; in parallel $R_B=12$ $\Omega$ \quad 1A\\$P_B=\dfrac{24^2}{12}=%s$ W \quad 1A' % sf(PB, 2), '1A+1A'),
     P(2, 2, r'判斷設計 B 是否安全。', r'Determine whether design B is safe.',
       r'每半的電流 $=\dfrac{24}{24}=%s$ A \quad 1M\\小於 1.5 A，所以安全 \quad 1A' % sf(Ih, 2), r'Current in each half $=\dfrac{24}{24}=%s$ A \quad 1M\\Less than 1.5 A, so it is safe \quad 1A' % sf(Ih, 2), '1M+1A'),
     P(1, 2, r'若把兩半串聯後接到電源，功率是多少？這與設計 A 有甚麼關係？', r'If the two halves are connected in series to the supply, what is the power? How is this related to design A?',
       r'總電阻仍是 48 $\Omega$，功率 %s W，與設計 A 相同。 \quad 1' % sf(PA, 2), r'The total resistance is still 48 $\Omega$, so the power is %s W, the same as design A. \quad 1' % sf(PA, 2), '1')]))

# PS10 中：網絡中各電阻器的功率
Rp10 = 1 / (1 / 4 + 1 / 12)
It10 = 18 / (3 + Rp10)
Vp10 = It10 * Rp10
P2_, P3_, P6_ = It10 ** 2 * 3, Vp10 ** 2 / 4, Vp10 ** 2 / 12
g_ = lambda x: '%g' % round(x, 6)
c10p = C(r'\draw (0,0) to[R,l={$R_1=3\,\Omega$}] (2,0); \draw (2,0.6) -- (2,-0.6); \draw (4.2,0.6) -- (4.2,-0.6);'
         r'\draw (2,0.6) to[R,l={$R_2=4\,\Omega$}] (4.2,0.6); \draw (2,-0.6) to[R,l_={$R_3=12\,\Omega$}] (4.2,-0.6);' + dot(2, 0) + dot(4.2, 0) +
         r'\draw (4.2,0) -- (4.8,0) -- (4.8,-1.7) to[battery1,l={18 V}] (0,-1.7) -- (0,0);', 1.2)
Q.append(sq(T, 2,
    r'圖示電路中，電池的電壓為 18 V，內電阻可忽略不計。',
    r'In the circuit shown, the battery voltage is 18 V and its internal resistance is negligible.',
    [P(2, 2, r'求電路的總電阻及通過電池的電流。', r'Find the total resistance of the circuit and the current through the battery.',
       r'$R=3+\dfrac{4\times12}{4+12}=%s$ $\Omega$ \quad 1A\\$I=\dfrac{18}{%s}=%s$ A \quad 1A' % (sf(3 + Rp10, 2), sf(3 + Rp10, 2), sf(It10, 2)),
       r'$R=3+\dfrac{4\times12}{4+12}=%s$ $\Omega$ \quad 1A\\$I=\dfrac{18}{%s}=%s$ A \quad 1A' % (sf(3 + Rp10, 2), sf(3 + Rp10, 2), sf(It10, 2)), '1A+1A'),
     P(3, 3, r'求每個電阻器消耗的功率。', r'Find the power dissipated in each resistor.',
       r'$P_1=I^2R_1=%s$ W \quad 1A\\並聯部分電壓 $=%s$ V，$P_2=\dfrac{%s^2}{4}=%s$ W \quad 1A\\$P_3=\dfrac{%s^2}{12}=%s$ W \quad 1A' % (g_(P2_), sf(Vp10, 2), sf(Vp10, 2), g_(P3_), sf(Vp10, 2), g_(P6_)),
       r'$P_1=I^2R_1=%s$ W \quad 1A\\Voltage across the parallel part $=%s$ V, $P_2=\dfrac{%s^2}{4}=%s$ W \quad 1A\\$P_3=\dfrac{%s^2}{12}=%s$ W \quad 1A' % (g_(P2_), sf(Vp10, 2), sf(Vp10, 2), g_(P3_), sf(Vp10, 2), g_(P6_)), '1A+1A+1A'),
     P(1, 1, r'驗證三個電阻器的功率總和等於電池輸出的功率。', r'Verify that the sum of the powers of the three resistors equals the power output of the battery.',
       r'$%s+%s+%s=%s$ W $=18\times%s$ W \quad 1' % (g_(P2_), g_(P3_), g_(P6_), g_(P2_ + P3_ + P6_), sf(It10, 2)),
       r'$%s+%s+%s=%s$ W $=18\times%s$ W \quad 1' % (g_(P2_), g_(P3_), g_(P6_), g_(P2_ + P3_ + P6_), sf(It10, 2)), '1')],
    fig=c10p))
assert abs(P2_ + P3_ + P6_ - 18 * It10) < 1e-9 and abs(It10 - 3) < 1e-12

# ---------- S ----------
Q.append(S(T, 1, 2, 3,
    r'一個手機充電器輸出 5.0 V 的電壓及 2.0 A 的電流。求充電器的輸出功率及 30 分鐘內輸出的電能。',
    r'A phone charger has an output voltage of 5.0 V and an output current of 2.0 A. Find its output power and the electrical energy delivered in 30 minutes.',
    r'$P=VI=10$ W \quad 1A\\$E=Pt=10\times1800=%s$ J \quad 1A' % sf(18000, 2), r'$P=VI=10$ W \quad 1A\\$E=Pt=10\times1800=%s$ J \quad 1A' % sf(18000, 2)))

Q.append(S(T, 1, 2, 3,
    r'一盞 LED 燈的額定值為「220 V，11 W」。求它正常運作時的電流及等效電阻。',
    r'An LED lamp is rated “220 V, 11 W”. Find the current and its equivalent resistance when it operates normally.',
    r'$I=\dfrac{11}{220}=0.050$ A \quad 1A\\$R=\dfrac{220}{0.050}=%s$ $\Omega$ \quad 1A' % sf(4400, 2), r'$I=\dfrac{11}{220}=0.050$ A \quad 1A\\$R=\dfrac{220}{0.050}=%s$ $\Omega$ \quad 1A' % sf(4400, 2)))

Im = math.sqrt(0.50 / 330)
Q.append(S(T, 2, 2, 3,
    r'一個電阻器標有「330 $\Omega$，0.50 W」，0.50 W 是它可以消耗的最大功率。求可以通過它的最大電流。',
    r'A resistor is marked “330 $\Omega$, 0.50 W”, where 0.50 W is the maximum power it can dissipate. Find the maximum current that can pass through it.',
    r'$P=I^2R$，$I=\sqrt{\dfrac{0.50}{330}}$ \quad 1M\\$=%s$ A（%s mA） \quad 1A' % (sf(Im), sf(Im * 1e3)), r'$P=I^2R$, $I=\sqrt{\dfrac{0.50}{330}}$ \quad 1M\\$=%s$ A (%s mA) \quad 1A' % (sf(Im), sf(Im * 1e3))))

Pa4, Pb4 = 4.0 * 0.35, 6.0 * 0.43
Q.append(S(T, 2, 2, 3,
    r'一個燈絲燈泡兩端的電壓為 4.0 V 時，電流為 0.35 A；電壓為 6.0 V 時，電流為 0.43 A。燈泡的功率增加了多少？',
    r'When the voltage across a filament lamp is 4.0 V, the current is 0.35 A; when the voltage is 6.0 V, the current is 0.43 A. By how much does the power of the lamp increase?',
    r'$P_1=4.0\times0.35=%s$ W，$P_2=6.0\times0.43=%s$ W \quad 1M\\增加 $%s$ W \quad 1A' % (sf(Pa4, 2), sf(Pb4, 3), sf(Pb4 - Pa4, 3)),
    r'$P_1=4.0\times0.35=%s$ W, $P_2=6.0\times0.43=%s$ W \quad 1M\\Increase $=%s$ W \quad 1A' % (sf(Pa4, 2), sf(Pb4, 3), sf(Pb4 - Pa4, 3))))

P200 = 960 * (216 / 240) ** 2
Q.append(S(T, 2, 2, 3,
    r'一部熱水爐在 240 V 下的功率為 960 W。若電源電壓下降至 216 V，假設發熱元件的電阻不變，熱水爐的功率是多少？',
    r'A water heater has a power of 960 W at 240 V. If the supply voltage drops to 216 V, what is the power of the water heater, assuming the resistance of the heating element is unchanged?',
    r'$P\propto V^2$：$P=960\times\left(\dfrac{216}{240}\right)^2$ \quad 1M\\$=%s$ W \quad 1A' % sf(P200), r'$P\propto V^2$: $P=960\times\left(\dfrac{216}{240}\right)^2$ \quad 1M\\$=%s$ W \quad 1A' % sf(P200)))

Q.append(S(T, 2, 2, 3,
    r'一個 6.0 $\Omega$ 及一個 30 $\Omega$ 的電阻器並聯，接到一個 9.0 V 的電池（內電阻可忽略不計）。求兩個電阻器消耗的總功率。',
    r'A 6.0 $\Omega$ resistor and a 30 $\Omega$ resistor are connected in parallel to a 9.0 V battery of negligible internal resistance. Find the total power dissipated in the two resistors.',
    r'$P=\dfrac{9.0^2}{6.0}+\dfrac{9.0^2}{30}=13.5+2.7$ \quad 1M\\$=16.2$ W \quad 1A', r'$P=\dfrac{9.0^2}{6.0}+\dfrac{9.0^2}{30}=13.5+2.7$ \quad 1M\\$=16.2$ W \quad 1A'))
assert abs(81 / 6 + 81 / 30 - 16.2) < 1e-9


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8 and 2 <= len(q['parts']) <= 4, (q['zh'][:30], m)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    alloc = {'rho': {'MC': 17, 'SQ': 10, 'S': 7}, 'iv': {'MC': 17, 'SQ': 10, 'S': 7}, 'power': {'MC': 16, 'SQ': 10, 'S': 6}}
    for tp, a in alloc.items():
        for k, n in a.items():
            got = sum(1 for q in Q if q['topic'] == tp and q['kind'] == k)
            assert got == n, (tp, k, got, n)
    assert len(Q) == 100
    dd = [sum(1 for q in Q if q['diff'] == i) for i in (1, 2, 3)]
    assert 25 <= dd[0] <= 35 and 45 <= dd[1] <= 55 and 15 <= dd[2] <= 25, dd
    return dd


_DD = _selfcheck()

if __name__ == '__main__':
    print('diff', _DD, 'answers', {L: sum(1 for q in Q if q.get('answer') == L) for L in 'ABCD'},
          'figs', sum(1 for q in Q if any(k in q for k in ('fig', 'fig_zh')) or any('fig' in p for p in q.get('parts', []))))
