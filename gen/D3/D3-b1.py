# D3 新題（批次 D3-b1）：電路分析（三步：總電阻 → 總電流 → 各部分電壓及電流；分壓、分流）
import math
import random
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次圖全為電路圖）

TOPICS = {'analysis': {'zh': '電路分析', 'en': 'Circuit analysis'}}
T = 'analysis'


# ---------------- 數字格式 ----------------
def sf(x, n=2):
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


def par(*r):
    return 1 / sum(1 / x for x in r)


def om(s):
    """電阻標籤：om('4.0') → $4.0\\,\\Omega$"""
    return r'$%s\,\Omega$' % s


def O(x, n=2):
    return r'%s\,\Omega' % sf(x, n)


# ---------------- 電路圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line width=0.6pt]'
END = r'\end{tikzpicture}'


def _bp(kind, lab, below=False):
    k = {'R': 'R', 'L': 'lamp', 'VR': 'vR', 'S': 'nos', 'A': 'rmeter,t=A', 'V': 'rmeter,t=V'}[kind]
    if lab:
        k += ',%s={%s}' % ('l_' if below else 'l', lab)
    return k


def seg(x1, y1, x2, y2, e, below=False):
    if e is None or e[0] == 'W':
        return r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, x2, y2)
    return r'\draw (%.3f,%.3f) to[%s] (%.3f,%.3f);' % (x1, y1, _bp(e[0], e[1] if len(e) > 1 else None, below), x2, y2)


def dot(x, y):
    return r'\fill (%.3f,%.3f) circle (1.5pt);' % (x, y)


def circ(blocks, cell='', top=(), left=None, right=None, vm=(), gap=1.6, ew=2.0, extra=''):
    """標準電路圖：電池在頂線（長板為正極，在左），外電路沿底線由左至右排列 blocks。
    block：元件 (kind, 標籤)，kind = R 電阻器、L 燈泡、VR 可變電阻器、S 開關、A 安培計、V 伏特計；
           ('par', [支路, ...]) 並聯組合，支路為元件列，可夾 ('pt', 名, 位置) 標示接點；
           ('pt', 名, 位置) 底線上的接點。
    vm：('b', i, j, 標籤) 伏特計跨第 i 至 j 個元件 block（畫在下面）；('p', X, Y, 標籤) 兩接點之間。"""
    s = ''
    x = 0.0
    pts = {}
    info = []
    ymax, ymin = 0.0, 0.0
    m = 0.45
    for b in blocks:
        if b[0] == 'par':
            brs = b[1]
            nb = len(brs)
            ne = max(sum(1 for e in br if e[0] != 'pt') for br in brs)
            Lb = ne * ew
            w = Lb + 2 * m
            ys = [(nb - 1) / 2 * gap - k * gap for k in range(nb)]
            for k, br in enumerate(brs):
                y = ys[k]
                n = sum(1 for e in br if e[0] != 'pt')
                L = Lb / n
                cx = x + m
                s += seg(x, y, cx, y, None)
                for e in br:
                    if e[0] == 'pt':
                        pts[e[1]] = (cx, y)
                        s += dot(cx, y) + r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (e[2] if len(e) > 2 else 'above', cx, y, e[1])
                        continue
                    s += seg(cx, y, cx + L, y, e, below=(k == nb - 1 and nb > 1 and e[0] not in 'AV'))
                    cx += L
                s += seg(cx, y, x + w, y, None)
            s += seg(x, ys[0], x, ys[-1], None) + seg(x + w, ys[0], x + w, ys[-1], None)
            s += dot(x, 0) + dot(x + w, 0)
            info.append((x, x + w, ys[-1], 'par'))
            ymax, ymin = max(ymax, ys[0]), min(ymin, ys[-1])
            x += w
        elif b[0] == 'pt':
            pts[b[1]] = (x, 0)
            s += dot(x, 0) + r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (b[2] if len(b) > 2 else 'below', x, 0, b[1])
        else:
            s += seg(x, 0, x + ew, 0, b)
            info.append((x, x + ew, 0, 'one'))
            x += ew
    Wd = x
    H = max(ymax + 1.3, 1.9)
    items = [('C', cell)] + list(top)
    L = Wd / len(items)
    cx = 0
    for e in items:
        if e[0] == 'C':
            s += r'\draw (%.3f,%.3f) to[battery1] (%.3f,%.3f);' % (cx, H, cx + L, H)
            if e[1]:
                s += r'\node[above,inner sep=4pt,align=center] at (%.3f,%.3f) {%s};' % (cx + L / 2, H + 0.15, e[1])
        else:
            s += seg(cx, H, cx + L, H, e)
        cx += L
    s += seg(0, H, 0, 0, left, below=True) + seg(Wd, H, Wd, 0, right)
    lev = ymin - 1.3
    for v in vm:
        if v[0] == 'b':
            i, j, lab = v[1], v[2], v[3]
            a, bb = info[i], info[j]
            xa = a[0] if a[3] == 'par' else a[0] + 0.25
            xb = bb[1] if bb[3] == 'par' else bb[1] - 0.25
            ya = a[2] if a[3] == 'par' else 0
            yb = bb[2] if bb[3] == 'par' else 0
            s += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (xa, ya, xa, lev) + seg(xa, lev, xb, lev, ('V', lab), below=True)
            s += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (xb, lev, xb, yb) + dot(xa, ya) + dot(xb, yb)
            lev -= 1.1
        elif v[0] == 'p':
            (x1, y1), (x2, y2) = pts[v[1]], pts[v[2]]
            s += seg(x1, y1, x2, y2, ('V', v[3]))
    return PIC + s + extra + END


def R_(s):
    return ('R', om(s))


# ---------------- 題目 helper ----------------
CHECK = []
Q = []
_rng = random.Random(3103)
_LET = list('ABCD' * 13)[:50]
_rng.shuffle(_LET)
_LI = iter(_LET)

NEG = '電池的內阻可略去不計'
NEGE = 'The internal resistance of the cell is negligible'


def mc(diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = next(_LI)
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


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)


def U(x, unit, n=2):
    return '%s %s' % (sf(x, n), unit)


def UO(x, n=2):
    return r'$%s\,\Omega$' % sf(x, n)


# =====================================================================
# MC（50 題）：易 15、中 25、難 10
# =====================================================================

# ---------- 易 ----------
# E1：串聯 + 並聯，求電池電流
E, r1, r2, r3 = 9.0, 2.0, 6.0, 12.0
Rp = par(r2, r3); Rt = r1 + Rp; I = E / Rt
mc(1, r'在圖示的電路中，9.0 V 電池的內阻可略去不計。電池輸出的電流是多少？',
   r'In the circuit shown, the internal resistance of the 9.0 V cell is negligible. What is the current delivered by the cell?',
   U(I, 'A'), [U(E / (r1 + r2 + r3), 'A'), U(E / Rp, 'A'), U(E / r1, 'A')],
   r'並聯部分：$\dfrac{1}{R_\mathrm{p}}=\dfrac{1}{6.0}+\dfrac{1}{12}$，$R_\mathrm{p}=%s$；總電阻 $=2.0+4.0=%s$；$I=\dfrac{9.0}{6.0}=%s$ A。%s A 是把三個電阻器當作串聯；%s A 漏了 $2.0\,\Omega$；%s A 只計 $2.0\,\Omega$。' % (O(Rp), O(Rt), sf(I), sf(E / (r1 + r2 + r3)), sf(E / Rp), sf(E / r1)),
   r'Parallel part: $\dfrac{1}{R_\mathrm{p}}=\dfrac{1}{6.0}+\dfrac{1}{12}$, $R_\mathrm{p}=%s$; total resistance $=2.0+4.0=%s$; $I=\dfrac{9.0}{6.0}=%s$ A. %s A treats all three resistors as in series; %s A omits the $2.0\,\Omega$ resistor; %s A uses the $2.0\,\Omega$ resistor only.' % (O(Rp), O(Rt), sf(I), sf(E / (r1 + r2 + r3)), sf(E / Rp), sf(E / r1)),
   fig=circ([R_('2.0'), ('par', [[R_('6.0')], [R_('12')]])], cell='9.0 V'))

# E2：兩電阻並聯，主線安培計
E, a, b = 6.0, 3.0, 6.0
I = E / a + E / b
mc(1, r'在圖示的電路中，6.0 V 電池的內阻可略去不計，安培計是理想的。安培計的讀數是多少？',
   r'In the circuit shown, the internal resistance of the 6.0 V cell is negligible and the ammeter is ideal. What is the ammeter reading?',
   U(I, 'A'), [U(E / (a + b), 'A'), U(E / a, 'A'), U(E / b, 'A')],
   r'兩個電阻器兩端的電壓都是 6.0 V：$I=\dfrac{6.0}{3.0}+\dfrac{6.0}{6.0}=2.0+1.0=%s$ A。%s A 是把兩個電阻器當作串聯；%s A 和 %s A 只是其中一條支路的電流。' % (sf(I), sf(E / (a + b)), sf(E / a), sf(E / b)),
   r'The voltage across each resistor is 6.0 V: $I=\dfrac{6.0}{3.0}+\dfrac{6.0}{6.0}=2.0+1.0=%s$ A. %s A treats the resistors as in series; %s A and %s A are the currents in one branch only.' % (sf(I), sf(E / (a + b)), sf(E / a), sf(E / b)),
   fig=circ([('par', [[R_('3.0')], [R_('6.0')]])], cell='6.0 V', left=('A', None)))

# E3：三個電阻串聯，求中間電阻的電壓
E, a, b, c = 24.0, 2.0, 4.0, 6.0
I = E / (a + b + c)
mc(1, r'在圖示的電路中，24 V 電池的內阻可略去不計，伏特計是理想的。伏特計的讀數是多少？',
   r'In the circuit shown, the internal resistance of the 24 V cell is negligible and the voltmeter is ideal. What is the voltmeter reading?',
   U(I * b, 'V'), [U(E * a / (a + b + c), 'V'), U(E * c / (a + b + c), 'V'), U(E * (a + c) / (a + b + c), 'V')],
   r'$I=\dfrac{24}{2.0+4.0+6.0}=2.0$ A，伏特計讀數 $=IR=2.0\times4.0=%s$ V。%s V 是 $2.0\,\Omega$ 電阻器的電壓；%s V 是 $6.0\,\Omega$ 電阻器的電壓；%s V 是另外兩個電阻器的電壓。' % (sf(I * b), sf(E * a / 12), sf(E * c / 12), sf(E * (a + c) / 12)),
   r'$I=\dfrac{24}{2.0+4.0+6.0}=2.0$ A, so the reading $=IR=2.0\times4.0=%s$ V. %s V is the voltage across the $2.0\,\Omega$ resistor; %s V is the voltage across the $6.0\,\Omega$ resistor; %s V is the voltage across the other two resistors.' % (sf(I * b), sf(E * a / 12), sf(E * c / 12), sf(E * (a + c) / 12)),
   fig=circ([R_('2.0'), R_('4.0'), R_('6.0')], cell='24 V', vm=[('b', 1, 1, None)]))

# E4：等效電阻
mc(1, r'圖示的電阻器網絡中，X 和 Y 之間的等效電阻是多少？',
   r'What is the equivalent resistance between X and Y of the resistor network shown?',
   UO(10 + par(20, 20)), [UO(50), UO(par(10, 20, 20)), UO(30)],
   r'兩個 $20\,\Omega$ 並聯：$\dfrac{20}{2}=10\,\Omega$；再與 $10\,\Omega$ 串聯：$10+10=20\,\Omega$。$50\,\Omega$ 是全部相加；$5.0\,\Omega$ 是把三個都當作並聯；$30\,\Omega$ 是只計一個 $20\,\Omega$。',
   r'The two $20\,\Omega$ resistors in parallel give $\dfrac{20}{2}=10\,\Omega$; in series with $10\,\Omega$: $10+10=20\,\Omega$. $50\,\Omega$ adds all three; $5.0\,\Omega$ treats all three as in parallel; $30\,\Omega$ counts only one $20\,\Omega$ resistor.',
   fig=PIC + r'\draw (0,0) node[left]{X} to[short,o-] (0.4,0) to[R,l=$10\,\Omega$] (2.4,0) -- (2.85,0);\draw (2.85,0.8) -- (2.85,-0.8);'
   r'\draw (2.85,0.8) to[R,l=$20\,\Omega$] (4.85,0.8) -- (4.85,-0.8);\draw (2.85,-0.8) to[R,l_=$20\,\Omega$] (4.85,-0.8);'
   r'\draw (4.85,0) to[short,-o] (5.35,0) node[right]{Y};\fill (2.85,0) circle (1.5pt) (4.85,0) circle (1.5pt);' + END)

# E5：分流
It, a, b = 5.0, 2.0, 8.0
I8 = It * a / (a + b)
mc(1, r'一個 $2.0\,\Omega$ 電阻器和一個 $8.0\,\Omega$ 電阻器並聯。流入這個並聯組合的總電流是 5.0 A。流過 $8.0\,\Omega$ 電阻器的電流是多少？',
   r'A $2.0\,\Omega$ resistor and an $8.0\,\Omega$ resistor are connected in parallel. The total current entering the combination is 5.0 A. What is the current in the $8.0\,\Omega$ resistor?',
   U(I8, 'A'), [U(It - I8, 'A'), U(It / 2, 'A'), U(It / b, 'A')],
   r'並聯電阻器兩端電壓相同：$V=5.0\times\dfrac{2.0\times8.0}{2.0+8.0}=8.0$ V，$I=\dfrac{8.0}{8.0}=%s$ A（電流與電阻成反比，$8.0\,\Omega$ 只分得 $\dfrac{2.0}{10}$）。4.0 A 是流過 $2.0\,\Omega$ 的電流（比例倒轉）；2.5 A 是平分；0.63 A 是把總電流除以 $8.0\,\Omega$。' % sf(I8),
   r'Parallel resistors have the same voltage: $V=5.0\times\dfrac{2.0\times8.0}{2.0+8.0}=8.0$ V, $I=\dfrac{8.0}{8.0}=%s$ A (current is inversely proportional to resistance, so the $8.0\,\Omega$ resistor takes $\dfrac{2.0}{10}$ of it). 4.0 A is the current in the $2.0\,\Omega$ resistor (ratio reversed); 2.5 A shares the current equally; 0.63 A divides the total current by $8.0\,\Omega$.' % sf(I8))

# E6：串聯判斷題
mc(1, r'電阻器 $R_1$ 和 $R_2$ 串聯，接到一個內阻可略去不計的電池，其中 $R_1$ 的電阻大於 $R_2$。以下哪些陳述是正確的？\par (1) 流過 $R_1$ 的電流等於流過 $R_2$ 的電流。\par (2) $R_1$ 兩端的電勢差大於 $R_2$ 兩端的電勢差。\par (3) $R_1$ 和 $R_2$ 兩端的電勢差之和大於電池的電壓。',
   r'Resistors $R_1$ and $R_2$ are connected in series to a cell of negligible internal resistance. The resistance of $R_1$ is greater than that of $R_2$. Which of the following statements are correct?\par (1) The current in $R_1$ equals the current in $R_2$.\par (2) The p.d. across $R_1$ is greater than the p.d. across $R_2$.\par (3) The sum of the p.d.s across $R_1$ and $R_2$ is greater than the voltage of the cell.',
   st('12'), [st('1'), st('3'), st('123')],
   r'(1) 正確：串聯電路只有一條路徑，電流處處相同。(2) 正確：$V=IR$，$I$ 相同，電阻較大的電勢差較大。(3) 錯誤：兩個電勢差之和等於電池的電壓。',
   r'(1) Correct: a series circuit has only one path, so the current is the same everywhere. (2) Correct: $V=IR$ with the same $I$, so the larger resistance has the larger p.d. (3) Incorrect: the p.d.s add up to the voltage of the cell.')

# E7：並聯燈泡的電壓
mc(1, r'兩個電阻分別為 $3.0\,\Omega$ 和 $6.0\,\Omega$ 的燈泡 X 和 Y 並聯，接到一個 4.5 V、內阻可略去不計的電池，如圖所示。伏特計是理想的。伏特計的讀數是多少？',
   r'Two lamps X and Y of resistances $3.0\,\Omega$ and $6.0\,\Omega$ are connected in parallel to a 4.5 V cell of negligible internal resistance, as shown. The voltmeter is ideal. What is the voltmeter reading?',
   '4.5 V', ['3.0 V', '1.5 V', '2.3 V'],
   r'並聯元件兩端的電勢差相同，都等於電池的電壓，所以 Y 兩端的電壓是 4.5 V。3.0 V 和 1.5 V 是誤把兩個燈泡當作串聯而按電阻比分壓；2.3 V 是把電壓平分（$4.5\div2$）。',
   r'Components in parallel have the same p.d., equal to the voltage of the cell, so the voltage across Y is 4.5 V. 3.0 V and 1.5 V treat the lamps as in series and share the voltage in the ratio of resistances; 2.3 V shares the voltage equally ($4.5\div2$).',
   fig=circ([('par', [[('L', 'X')], [('L', 'Y')]])], cell='4.5 V', vm=[('b', 0, 0, None)]))

# E8：分壓
E, a, b = 8.0, 3.0, 9.0
mc(1, r'一個 $3.0\,\Omega$ 電阻器和一個 $9.0\,\Omega$ 電阻器串聯，接到一個 8.0 V、內阻可略去不計的電池。$9.0\,\Omega$ 電阻器兩端的電勢差是多少？',
   r'A $3.0\,\Omega$ resistor and a $9.0\,\Omega$ resistor are connected in series to an 8.0 V cell of negligible internal resistance. What is the p.d. across the $9.0\,\Omega$ resistor?',
   U(E * b / (a + b), 'V'), [U(E * a / (a + b), 'V'), U(E / 2, 'V'), U(E, 'V')],
   r'串聯電阻器按電阻比分壓：$V=\dfrac{9.0}{3.0+9.0}\times8.0=%s$ V。2.0 V 是 $3.0\,\Omega$ 電阻器的電壓；4.0 V 是平分；8.0 V 是把兩者當作並聯。' % sf(E * b / (a + b)),
   r'Series resistors share the voltage in the ratio of their resistances: $V=\dfrac{9.0}{3.0+9.0}\times8.0=%s$ V. 2.0 V is the p.d. across the $3.0\,\Omega$ resistor; 4.0 V shares the voltage equally; 8.0 V treats them as in parallel.' % sf(E * b / (a + b)))

# E9：支路安培計讀數 → 主線
I6 = 0.40
V = I6 * 6.0
It = I6 + V / 12.0
mc(1, r'在圖示的電路中，電池的內阻可略去不計，電錶都是理想的。安培計 A$_1$ 的讀數是 0.40 A。安培計 A 的讀數是多少？',
   r'In the circuit shown, the internal resistance of the cell is negligible and the meters are ideal. The reading of ammeter A$_1$ is 0.40 A. What is the reading of ammeter A?',
   U(It, 'A'), [U(V / 12, 'A'), U(2 * I6, 'A'), U(I6, 'A')],
   r'$6.0\,\Omega$ 支路的電壓 $=0.40\times6.0=2.4$ V，並聯支路電壓相同，流過 $12\,\Omega$ 的電流 $=\dfrac{2.4}{12}=0.20$ A；A 的讀數 $=0.40+0.20=%s$ A。0.20 A 只是 $12\,\Omega$ 支路的電流；0.80 A 誤以為兩支路電流相同。' % sf(It),
   r'Voltage across the $6.0\,\Omega$ branch $=0.40\times6.0=2.4$ V. Parallel branches have the same voltage, so the current in the $12\,\Omega$ resistor $=\dfrac{2.4}{12}=0.20$ A. Reading of A $=0.40+0.20=%s$ A. 0.20 A is the current in the $12\,\Omega$ branch only; 0.80 A assumes the two branch currents are equal.' % sf(It),
   fig=circ([('par', [[R_('6.0'), ('A', r'A$_1$')], [R_('12')]])], left=('A', 'A')))

# E10：三個相同電阻器
mc(1, r'三個相同的電阻器，每個電阻為 $R$，連接如圖。P 和 Q 之間的等效電阻是多少？',
   r'Three identical resistors, each of resistance $R$, are connected as shown. What is the equivalent resistance between P and Q?',
   r'$\dfrac{3R}{2}$', [r'$3R$', r'$\dfrac{R}{3}$', r'$\dfrac{2R}{3}$'],
   r'兩個 $R$ 並聯得 $\dfrac{R}{2}$，再與 $R$ 串聯：$R+\dfrac{R}{2}=\dfrac{3R}{2}$。$3R$ 是全部串聯；$\dfrac{R}{3}$ 是全部並聯；$\dfrac{2R}{3}$ 是把 $2R$ 與 $R$ 並聯。',
   r'Two $R$ in parallel give $\dfrac{R}{2}$; in series with $R$: $R+\dfrac{R}{2}=\dfrac{3R}{2}$. $3R$ is all in series; $\dfrac{R}{3}$ is all in parallel; $\dfrac{2R}{3}$ is $2R$ in parallel with $R$.',
   fig=PIC + r'\draw (0,0) node[left]{P} to[short,o-] (0.4,0) to[R,l=$R$] (2.4,0) -- (2.85,0);\draw (2.85,0.8) -- (2.85,-0.8);'
   r'\draw (2.85,0.8) to[R,l=$R$] (4.85,0.8) -- (4.85,-0.8);\draw (2.85,-0.8) to[R,l_=$R$] (4.85,-0.8);'
   r'\draw (4.85,0) to[short,-o] (5.35,0) node[right]{Q};\fill (2.85,0) circle (1.5pt) (4.85,0) circle (1.5pt);' + END)

# E11：三個相同電阻器並聯
E, R = 12.0, 8.0
mc(1, r'三個 $8.0\,\Omega$ 電阻器並聯，接到一個 12 V、內阻可略去不計的電池。電池輸出的電流是多少？',
   r'Three $8.0\,\Omega$ resistors are connected in parallel to a 12 V cell of negligible internal resistance. What is the current delivered by the cell?',
   U(3 * E / R, 'A'), [U(E / (3 * R), 'A'), U(E / R, 'A'), '4.0 A'],
   r'每個電阻器兩端都是 12 V，電流 $=\dfrac{12}{8.0}=1.5$ A；總電流 $=3\times1.5=%s$ A（或 $R_\mathrm{p}=\dfrac{8.0}{3}\,\Omega$，$I=\dfrac{12}{8.0/3}$）。0.50 A 是當作串聯；1.5 A 只是一個電阻器的電流；4.0 A 是誤把電壓除以電阻器的數目。' % sf(3 * E / R),
   r'Each resistor has 12 V across it, so its current $=\dfrac{12}{8.0}=1.5$ A; total current $=3\times1.5=%s$ A (or $R_\mathrm{p}=\dfrac{8.0}{3}\,\Omega$, $I=\dfrac{12}{8.0/3}$). 0.50 A treats them as in series; 1.5 A is the current in one resistor only; 4.0 A wrongly divides the voltage by the number of resistors.' % sf(3 * E / R))

# E12：並聯部分兩端的電壓
E, r1, r2 = 6.0, 1.0, 4.0
Rp = par(r2, r2); I = E / (r1 + Rp)
mc(1, r'在圖示的電路中，6.0 V 電池的內阻可略去不計，伏特計是理想的。伏特計的讀數是多少？',
   r'In the circuit shown, the internal resistance of the 6.0 V cell is negligible and the voltmeter is ideal. What is the voltmeter reading?',
   U(I * Rp, 'V'), [U(I * r1, 'V'), U(E, 'V'), U(E / 2, 'V')],
   r'並聯部分 $R_\mathrm{p}=\dfrac{4.0}{2}=2.0\,\Omega$，總電阻 $=3.0\,\Omega$，$I=2.0$ A；伏特計讀數 $=2.0\times2.0=%s$ V（或按 $2.0:1.0$ 分壓）。2.0 V 是 $1.0\,\Omega$ 電阻器的電壓；6.0 V 是電池的電壓；3.0 V 是平分。' % sf(I * Rp),
   r'Parallel part $R_\mathrm{p}=\dfrac{4.0}{2}=2.0\,\Omega$, total resistance $=3.0\,\Omega$, $I=2.0$ A; reading $=2.0\times2.0=%s$ V (or share in the ratio $2.0:1.0$). 2.0 V is across the $1.0\,\Omega$ resistor; 6.0 V is the cell voltage; 3.0 V shares the voltage equally.' % sf(I * Rp),
   fig=circ([R_('1.0'), ('par', [[R_('4.0')], [R_('4.0')]])], cell='6.0 V', vm=[('b', 1, 1, None)]))

# E13：串聯求未知電阻
E, I, R1 = 9.0, 0.50, 10.0
mc(1, r'一個 $10\,\Omega$ 電阻器與電阻器 $R$ 串聯，接到一個 9.0 V、內阻可略去不計的電池。電路中的電流是 0.50 A。$R$ 的電阻是多少？',
   r'A $10\,\Omega$ resistor and a resistor $R$ are connected in series to a 9.0 V cell of negligible internal resistance. The current in the circuit is 0.50 A. What is the resistance of $R$?',
   UO(E / I - R1), [UO(E / I), UO(E / I + R1), UO(4.5)],
   r'總電阻 $=\dfrac{9.0}{0.50}=18\,\Omega$，$R=18-10=%s$。$18\,\Omega$ 是總電阻；$28\,\Omega$ 是把 $10\,\Omega$ 加上而非減去；$4.5\,\Omega$ 是誤把電壓乘以電流（$9.0\times0.50$）。' % O(E / I - R1),
   r'Total resistance $=\dfrac{9.0}{0.50}=18\,\Omega$, so $R=18-10=%s$. $18\,\Omega$ is the total resistance; $28\,\Omega$ adds $10\,\Omega$ instead of subtracting; $4.5\,\Omega$ wrongly multiplies the voltage by the current ($9.0\times0.50$).' % O(E / I - R1))

# E14：加電阻器的效果（概念）
mc(1, r'一個電阻器 X 接到一個內阻可略去不計的電池。以下哪一項改動會令電池輸出的電流增加？',
   r'A resistor X is connected to a cell of negligible internal resistance. Which of the following changes would increase the current delivered by the cell?',
   ('把另一個電阻器與 X 並聯', 'Connecting another resistor in parallel with X'),
   [('把另一個電阻器與 X 串聯', 'Connecting another resistor in series with X'),
    ('把 X 換成一個電阻較大的電阻器', 'Replacing X by a resistor of larger resistance'),
    ('把 X 換成兩個與 X 相同、互相串聯的電阻器', 'Replacing X by two resistors identical to X connected in series')],
   r'並聯多一個電阻器會令總電阻減少（多了一條電流路徑），而電池電壓不變，所以電流增加。串聯電阻器、換成電阻較大的電阻器或兩個相同電阻器串聯，總電阻都增加，電流減少。',
   r'Adding a resistor in parallel decreases the total resistance (an extra path for current) while the cell voltage is unchanged, so the current increases. Adding a resistor in series, using a larger resistance, or using two identical resistors in series all increase the total resistance and decrease the current.')

# E15：節點電流
mc(1, r'在圖示的電路中，電池的內阻可略去不計，安培計都是理想的。A 的讀數是 1.2 A，A$_1$ 的讀數是 0.45 A。A$_2$ 的讀數是多少？',
   r'In the circuit shown, the internal resistance of the cell is negligible and all ammeters are ideal. The reading of A is 1.2 A and the reading of A$_1$ is 0.45 A. What is the reading of A$_2$?',
   '0.75 A', ['1.65 A', '0.45 A', '0.60 A'],
   r'流入節點的電流等於流出的電流：$1.2=0.45+I_2$，$I_2=0.75$ A。1.65 A 是把兩個讀數相加；0.45 A 誤以為兩支路電流相同；0.60 A 是把總電流平分。',
   r'The current entering a junction equals the current leaving it: $1.2=0.45+I_2$, so $I_2=0.75$ A. 1.65 A adds the two readings; 0.45 A assumes equal branch currents; 0.60 A shares the total current equally.',
   fig=circ([('par', [[('R', '$R_1$'), ('A', r'A$_1$')], [('R', '$R_2$'), ('A', r'A$_2$')]])], left=('A', 'A')))

# ---------- 中 ----------
# M1：流過並聯支路中某電阻器的電流
E, r1, a, b = 12.0, 6.0, 6.0, 3.0
Rp = par(a, b); I = E / (r1 + Rp); Vp = I * Rp
mc(2, r'在圖示的電路中，12 V 電池的內阻可略去不計。流過 $3.0\,\Omega$ 電阻器的電流是多少？',
   r'In the circuit shown, the internal resistance of the 12 V cell is negligible. What is the current in the $3.0\,\Omega$ resistor?',
   U(Vp / b, 'A'), [U(Vp / a, 'A'), U(I, 'A'), U(E / b, 'A')],
   r'$R_\mathrm{p}=\dfrac{6.0\times3.0}{6.0+3.0}=2.0\,\Omega$，總電阻 $=8.0\,\Omega$，$I=\dfrac{12}{8.0}=1.5$ A；並聯部分電壓 $=1.5\times2.0=3.0$ V，流過 $3.0\,\Omega$ 的電流 $=\dfrac{3.0}{3.0}=%s$ A。0.50 A 是流過並聯 $6.0\,\Omega$ 的電流；1.5 A 是總電流；4.0 A 誤把 12 V 全加在 $3.0\,\Omega$ 上。' % sf(Vp / b),
   r'$R_\mathrm{p}=\dfrac{6.0\times3.0}{6.0+3.0}=2.0\,\Omega$, total resistance $=8.0\,\Omega$, $I=\dfrac{12}{8.0}=1.5$ A; voltage across the parallel part $=1.5\times2.0=3.0$ V, so current in $3.0\,\Omega$ $=\dfrac{3.0}{3.0}=%s$ A. 0.50 A is the current in the parallel $6.0\,\Omega$ resistor; 1.5 A is the total current; 4.0 A wrongly puts the whole 12 V across $3.0\,\Omega$.' % sf(Vp / b),
   fig=circ([R_('6.0'), ('par', [[R_('6.0')], [R_('3.0')]])], cell='12 V'))

# M2：(R1+R2) ∥ R3
E = 12.0
mc(2, r'在圖示的電路中，12 V 電池的內阻可略去不計，伏特計是理想的。伏特計的讀數是多少？',
   r'In the circuit shown, the internal resistance of the 12 V cell is negligible and the voltmeter is ideal. What is the voltmeter reading?',
   U(E * 8 / 12, 'V'), [U(E * 4 / 12, 'V'), U(E, 'V'), U(E * 8 / 18, 'V', 2)],
   r'上支路兩端的電壓等於電池電壓 12 V（與 $6.0\,\Omega$ 並聯）。上支路中 $4.0\,\Omega$ 與 $8.0\,\Omega$ 串聯分壓：$V=\dfrac{8.0}{4.0+8.0}\times12=%s$ V。4.0 V 是 $4.0\,\Omega$ 的電壓；12 V 是整條支路的電壓；5.3 V 誤把 $6.0\,\Omega$ 也當作串聯。' % sf(E * 8 / 12),
   r'The upper branch is in parallel with the $6.0\,\Omega$ resistor, so it has the full 12 V across it. In this branch $4.0\,\Omega$ and $8.0\,\Omega$ share the voltage: $V=\dfrac{8.0}{4.0+8.0}\times12=%s$ V. 4.0 V is across $4.0\,\Omega$; 12 V is across the whole branch; 5.3 V wrongly includes $6.0\,\Omega$ in series.' % sf(E * 8 / 12),
   fig=PIC + r'\draw (0,3.1) to[battery1] (5.8,3.1);\node[above,inner sep=4pt] at (2.9,3.25) {12 V};'
   r'\draw (0,3.1) -- (0,0.8) -- (0.6,0.8);\draw (5.8,3.1) -- (5.8,0.8) -- (5.2,0.8);\draw (0.6,1.6) -- (0.6,0);\draw (5.2,1.6) -- (5.2,0);'
   r'\draw (0.6,1.6) to[R,l_=$4.0\,\Omega$] (2.9,1.6) to[R,l_=$8.0\,\Omega$] (5.2,1.6);\draw (0.6,0) to[R,l_=$6.0\,\Omega$] (5.2,0);'
   r'\fill (0.6,0.8) circle (1.5pt) (5.2,0.8) circle (1.5pt) (2.9,1.6) circle (1.5pt) (5.0,1.6) circle (1.5pt);'
   r'\draw (2.9,1.6) -- (2.9,2.35) to[rmeter,t=V] (5.0,2.35) -- (5.0,1.6);' + END)

# M3：由主線電流求串聯電阻
E, I = 12.0, 2.0
Rp = par(6, 3)
mc(2, r'在圖示的電路中，12 V 電池的內阻可略去不計，安培計是理想的。安培計的讀數是 2.0 A。$R$ 的電阻是多少？',
   r'In the circuit shown, the internal resistance of the 12 V cell is negligible and the ammeter is ideal. The ammeter reading is 2.0 A. What is the resistance of $R$?',
   UO(E / I - Rp), [UO(E / I), UO(E / I - 4.5), UO(E / I / 2)],
   r'總電阻 $=\dfrac{12}{2.0}=6.0\,\Omega$，並聯部分 $=\dfrac{6.0\times3.0}{9.0}=2.0\,\Omega$，所以 $R=6.0-2.0=%s$。$6.0\,\Omega$ 是總電阻；$1.5\,\Omega$ 誤把並聯部分當作 $4.5\,\Omega$（取平均）；$3.0\,\Omega$ 是把總電阻平分。' % O(E / I - Rp),
   r'Total resistance $=\dfrac{12}{2.0}=6.0\,\Omega$; parallel part $=\dfrac{6.0\times3.0}{9.0}=2.0\,\Omega$, so $R=6.0-2.0=%s$. $6.0\,\Omega$ is the total resistance; $1.5\,\Omega$ takes the parallel part as the average $4.5\,\Omega$; $3.0\,\Omega$ halves the total resistance.' % O(E / I - Rp),
   fig=circ([('R', '$R$'), ('par', [[R_('6.0')], [R_('3.0')]])], cell='12 V', left=('A', None)))

# M4：由並聯部分電壓求電池電壓
Vp, Rs = 3.0, 5.0
I = Vp / 3.0
mc(2, r'在圖示的電路中，電池的內阻可略去不計，伏特計是理想的。伏特計的讀數是 3.0 V。電池的電壓 $V$ 是多少？',
   r'In the circuit shown, the internal resistance of the cell is negligible and the voltmeter is ideal. The voltmeter reading is 3.0 V. What is the voltage $V$ of the cell?',
   U(Vp + I * Rs, 'V'), [U(Vp + 0.5 * Rs, 'V'), U(Vp, 'V'), U(Vp + 2 * Rs, 'V')],
   r'並聯部分 $=\dfrac{6.0}{2}=3.0\,\Omega$，電流 $I=\dfrac{3.0}{3.0}=1.0$ A；$5.0\,\Omega$ 兩端電壓 $=5.0$ V；$V=3.0+5.0=%s$ V。5.5 V 誤用一條支路的電流 0.50 A；3.0 V 漏了 $5.0\,\Omega$；13 V 誤把電流當作 2.0 A。' % sf(Vp + I * Rs),
   r'Parallel part $=\dfrac{6.0}{2}=3.0\,\Omega$, so $I=\dfrac{3.0}{3.0}=1.0$ A; p.d. across $5.0\,\Omega$ $=5.0$ V; $V=3.0+5.0=%s$ V. 5.5 V uses the current in one branch (0.50 A); 3.0 V omits the $5.0\,\Omega$ resistor; 13 V takes the current as 2.0 A.' % sf(Vp + I * Rs),
   fig=circ([R_('5.0'), ('par', [[R_('6.0')], [R_('6.0')]])], cell='$V$', vm=[('b', 1, 1, None)]))

# M5：開關斷開及閉合時的電流
E, R = 9.0, 6.0
Io, Ic = E / (2 * R), E / (R + R / 2)
mc(2, r'在圖示的電路中，三個電阻器都是 $6.0\,\Omega$，9.0 V 電池的內阻可略去不計，安培計是理想的。以下哪一組是開關 S 斷開及閉合時安培計的讀數？',
   r'In the circuit shown, all three resistors are $6.0\,\Omega$. The internal resistance of the 9.0 V cell is negligible and the ammeter is ideal. Which of the following gives the ammeter readings when switch S is open and when it is closed?',
   ('斷開：%s A；閉合：%s A' % (sf(Io), sf(Ic)), 'Open: %s A; closed: %s A' % (sf(Io), sf(Ic))),
   [('斷開：%s A；閉合：%s A' % (sf(Ic), sf(Io)), 'Open: %s A; closed: %s A' % (sf(Ic), sf(Io))),
    ('斷開：%s A；閉合：%s A' % (sf(Io), sf(E / R)), 'Open: %s A; closed: %s A' % (sf(Io), sf(E / R))),
    ('斷開：%s A；閉合：%s A' % (sf(E / R / 3, 2), sf(Io)), 'Open: %s A; closed: %s A' % (sf(E / R / 3, 2), sf(Io)))],
   r'S 斷開：兩個 $6.0\,\Omega$ 串聯，$I=\dfrac{9.0}{12}=%s$ A。S 閉合：並聯部分 $3.0\,\Omega$，總電阻 $9.0\,\Omega$，$I=%s$ A。閉合 S 多了一條路徑，總電阻減少，電流增加。1.5 A 是漏了串聯的 $6.0\,\Omega$。' % (sf(Io), sf(Ic)),
   r'S open: two $6.0\,\Omega$ in series, $I=\dfrac{9.0}{12}=%s$ A. S closed: parallel part $3.0\,\Omega$, total $9.0\,\Omega$, $I=%s$ A. Closing S adds a path, so the total resistance falls and the current rises. 1.5 A omits the series $6.0\,\Omega$ resistor.' % (sf(Io), sf(Ic)),
   fig=circ([R_('6.0'), ('par', [[R_('6.0')], [R_('6.0'), ('S', 'S')]])], cell='9.0 V', left=('A', None)))

# M6：判斷題（R2 = 2R3）
mc(2, r'在圖示的電路中，電池的內阻可略去不計，$R_2$ 的電阻是 $R_3$ 的兩倍。以下哪些陳述是正確的？\par (1) 流過 $R_1$ 的電流等於流過 $R_2$ 和 $R_3$ 的電流之和。\par (2) $R_2$ 兩端的電勢差是 $R_3$ 兩端的兩倍。\par (3) 流過 $R_3$ 的電流是流過 $R_2$ 的兩倍。',
   r'In the circuit shown, the internal resistance of the cell is negligible and the resistance of $R_2$ is twice that of $R_3$. Which of the following statements are correct?\par (1) The current in $R_1$ equals the sum of the currents in $R_2$ and $R_3$.\par (2) The p.d. across $R_2$ is twice that across $R_3$.\par (3) The current in $R_3$ is twice that in $R_2$.',
   st('13'), [st('12'), st('23'), st('123')],
   r'(1) 正確：全部電流流過 $R_1$ 後在節點分開。(2) 錯誤：$R_2$ 和 $R_3$ 並聯，兩端電勢差相同。(3) 正確：電壓相同，$I=\dfrac{V}{R}$，電阻一半則電流加倍。',
   r'(1) Correct: all the current passes through $R_1$ and then divides at the junction. (2) Incorrect: $R_2$ and $R_3$ are in parallel and have the same p.d. (3) Correct: with the same voltage, $I=\dfrac{V}{R}$, so half the resistance gives twice the current.',
   fig=circ([('R', '$R_1$'), ('par', [[('R', '$R_2$')], [('R', '$R_3$')]])]))

# M7：XY 之間的電壓（電橋）
E = 12.0
V1 = E * 4 / 12; V3 = E * 6 / 12
mc(2, r'在圖示的電路中，12 V 電池的內阻可略去不計，伏特計是理想的。伏特計的讀數是多少？',
   r'In the circuit shown, the internal resistance of the 12 V cell is negligible and the voltmeter is ideal. What is the voltmeter reading?',
   U(V3 - V1, 'V'), ['0 V', U(V1 + V3, 'V'), U(V1, 'V')],
   r'兩條支路兩端都是 12 V。上支路：$4.0\,\Omega$ 兩端 $=\dfrac{4.0}{12}\times12=4.0$ V；下支路：$6.0\,\Omega$ 兩端 $=\dfrac{6.0}{12}\times12=6.0$ V。伏特計讀數 $=6.0-4.0=%s$ V。0 V 誤以為兩點的情況相同；10 V 把兩個電壓相加；4.0 V 只是一個電阻器的電壓。' % sf(V3 - V1),
   r'Each branch has 12 V across it. Upper branch: p.d. across $4.0\,\Omega$ $=\dfrac{4.0}{12}\times12=4.0$ V; lower branch: p.d. across $6.0\,\Omega$ $=\dfrac{6.0}{12}\times12=6.0$ V. Reading $=6.0-4.0=%s$ V. 0 V wrongly assumes X and Y are equivalent; 10 V adds the two p.d.s; 4.0 V is the p.d. across one resistor only.' % sf(V3 - V1),
   fig=circ([('par', [[R_('4.0'), ('pt', 'X'), R_('8.0')], [R_('6.0'), ('pt', 'Y', 'below'), R_('6.0')]])], cell='12 V', gap=2.0, vm=[('p', 'X', 'Y', None)]))

# M8：支路電阻器的功率
E, r1, a, b = 12.0, 2.0, 3.0, 6.0
Rp = par(a, b); I = E / (r1 + Rp); Vp = I * Rp
mc(2, r'在圖示的電路中，12 V 電池的內阻可略去不計。$3.0\,\Omega$ 電阻器消耗的功率是多少？',
   r'In the circuit shown, the internal resistance of the 12 V cell is negligible. What is the power dissipated in the $3.0\,\Omega$ resistor?',
   U(Vp ** 2 / a, 'W'), [U(I ** 2 * a, 'W'), U(Vp ** 2 / b, 'W'), U(E ** 2 / a, 'W')],
   r'$R_\mathrm{p}=2.0\,\Omega$，總電阻 $4.0\,\Omega$，$I=3.0$ A，並聯部分電壓 $=6.0$ V；$P=\dfrac{V^2}{R}=\dfrac{6.0^2}{3.0}=%s$ W。27 W 誤用總電流 $I^2R=3.0^2\times3.0$；6.0 W 是 $6.0\,\Omega$ 的功率；48 W 誤用 12 V。' % sf(Vp ** 2 / a),
   r'$R_\mathrm{p}=2.0\,\Omega$, total $4.0\,\Omega$, $I=3.0$ A, voltage across the parallel part $=6.0$ V; $P=\dfrac{V^2}{R}=\dfrac{6.0^2}{3.0}=%s$ W. 27 W uses the total current, $I^2R=3.0^2\times3.0$; 6.0 W is the power in $6.0\,\Omega$; 48 W uses 12 V.' % sf(Vp ** 2 / a),
   fig=circ([R_('2.0'), ('par', [[R_('3.0')], [R_('6.0')]])], cell='12 V'))

# M9：相同燈泡的功率比
mc(2, r'三個相同的燈泡 X、Y 和 Z 接到一個內阻可略去不計的電池，如圖所示。假設燈泡的電阻不變。X 的功率與 Y 的功率之比是多少？',
   r'Three identical lamps X, Y and Z are connected to a cell of negligible internal resistance as shown. Assume the resistance of the lamps is constant. What is the ratio of the power of X to the power of Y?',
   '4 : 1', ['2 : 1', '1 : 2', '1 : 1'],
   r'流過 X 的電流 $I$ 在 Y 和 Z 之間平分，$I_Y=\dfrac{I}{2}$。$P=I^2R$，所以 $P_X:P_Y=I^2:\left(\dfrac{I}{2}\right)^2=4:1$。2 : 1 是只比較電流；1 : 2 把比例倒轉；1 : 1 誤以為相同燈泡功率相同。',
   r'The current $I$ in X divides equally between Y and Z, so $I_Y=\dfrac{I}{2}$. $P=I^2R$, so $P_X:P_Y=I^2:\left(\dfrac{I}{2}\right)^2=4:1$. 2 : 1 compares only the currents; 1 : 2 reverses the ratio; 1 : 1 assumes identical lamps always have the same power.',
   fig=circ([('L', 'X'), ('par', [[('L', 'Y')], [('L', 'Z')]])]))

# M10：兩組並聯串聯
E = 6.0
Rt = par(2, 2) + par(3, 6); I = E / Rt; V2 = I * par(3, 6)
mc(2, r'在圖示的電路中，6.0 V 電池的內阻可略去不計。流過 $6.0\,\Omega$ 電阻器的電流是多少？',
   r'In the circuit shown, the internal resistance of the 6.0 V cell is negligible. What is the current in the $6.0\,\Omega$ resistor?',
   U(V2 / 6, 'A'), [U(I / 2, 'A'), U(V2 / 3, 'A'), U(I, 'A')],
   r'左組 $=1.0\,\Omega$，右組 $=\dfrac{3.0\times6.0}{9.0}=2.0\,\Omega$，總電阻 $3.0\,\Omega$，$I=2.0$ A；右組電壓 $=2.0\times2.0=4.0$ V，流過 $6.0\,\Omega$ 的電流 $=\dfrac{4.0}{6.0}=%s$ A。1.0 A 把電流平分；1.3 A 是流過 $3.0\,\Omega$ 的電流；2.0 A 是總電流。' % sf(V2 / 6),
   r'Left group $=1.0\,\Omega$, right group $=\dfrac{3.0\times6.0}{9.0}=2.0\,\Omega$, total $3.0\,\Omega$, $I=2.0$ A; voltage across the right group $=2.0\times2.0=4.0$ V, so the current in $6.0\,\Omega$ $=\dfrac{4.0}{6.0}=%s$ A. 1.0 A shares the current equally; 1.3 A is the current in $3.0\,\Omega$; 2.0 A is the total current.' % sf(V2 / 6),
   fig=circ([('par', [[R_('2.0')], [R_('2.0')]]), ('par', [[R_('3.0')], [R_('6.0')]])], cell='6.0 V'))

# M11：並聯求未知電阻
E, I = 6.0, 3.0
IR = I - E / 3.0
mc(2, r'在圖示的電路中，6.0 V 電池的內阻可略去不計，安培計是理想的。安培計的讀數是 3.0 A。$R$ 的電阻是多少？',
   r'In the circuit shown, the internal resistance of the 6.0 V cell is negligible and the ammeter is ideal. The ammeter reading is 3.0 A. What is the resistance of $R$?',
   UO(E / IR), [UO(E / I), UO(3.0), UO(1 / 6.0)],
   r'流過 $3.0\,\Omega$ 的電流 $=\dfrac{6.0}{3.0}=2.0$ A，流過 $R$ 的電流 $=3.0-2.0=1.0$ A，$R=\dfrac{6.0}{1.0}=%s$。$2.0\,\Omega$ 是總電阻；$3.0\,\Omega$ 誤以為兩支路電流相同；$0.17\,\Omega$ 是由 $\dfrac{1}{R}=\dfrac{1}{2.0}-\dfrac{1}{3.0}=\dfrac{1}{6.0}$ 後忘記取倒數。' % O(E / IR),
   r'Current in $3.0\,\Omega$ $=\dfrac{6.0}{3.0}=2.0$ A, current in $R$ $=3.0-2.0=1.0$ A, $R=\dfrac{6.0}{1.0}=%s$. $2.0\,\Omega$ is the total resistance; $3.0\,\Omega$ assumes equal branch currents; $0.17\,\Omega$ forgets to take the reciprocal of $\dfrac{1}{R}=\dfrac{1}{2.0}-\dfrac{1}{3.0}=\dfrac{1}{6.0}$.' % O(E / IR),
   fig=circ([('par', [[R_('3.0')], [('R', '$R$')]])], cell='6.0 V', left=('A', None)))

# M12：可變電阻器調節定值電阻器的電壓範圍
E, R, Rmax = 12.0, 10.0, 50.0
Vmin = E * R / (R + Rmax)
mc(2, r'在圖示的電路中，12 V 電池的內阻可略去不計，伏特計是理想的。可變電阻器的電阻可由 0 調至 $50\,\Omega$。伏特計讀數的範圍是多少？',
   r'In the circuit shown, the internal resistance of the 12 V cell is negligible and the voltmeter is ideal. The resistance of the variable resistor can be adjusted from 0 to $50\,\Omega$. What is the range of the voltmeter reading?',
   ('%s V 至 12 V' % sf(Vmin), '%s V to 12 V' % sf(Vmin)),
   [('0 V 至 12 V', '0 V to 12 V'), ('%s V 至 12 V' % sf(E * Rmax / (R + Rmax)), '%s V to 12 V' % sf(E * Rmax / (R + Rmax))),
    ('%s V 至 12 V' % sf(E * R / Rmax, 2), '%s V to 12 V' % sf(E * R / Rmax, 2))],
   r'可變電阻器為 0 時，$10\,\Omega$ 兩端是 12 V；為 $50\,\Omega$ 時，$V=\dfrac{10}{10+50}\times12=%s$ V。電壓不能降至 0，因為可變電阻器的電阻有上限。10 V 是可變電阻器兩端的電壓；2.4 V 誤用 $\dfrac{10}{50}$。' % sf(Vmin),
   r'With the variable resistor at 0, the $10\,\Omega$ resistor has 12 V across it; at $50\,\Omega$, $V=\dfrac{10}{10+50}\times12=%s$ V. The reading cannot fall to 0 because the variable resistor has a maximum resistance. 10 V is the voltage across the variable resistor; 2.4 V wrongly uses $\dfrac{10}{50}$.' % sf(Vmin),
   fig=circ([R_('10'), ('VR', None)], cell='12 V', vm=[('b', 0, 0, None)]))

# M13：在串聯電阻器旁並聯一個電阻器
E = 6.0
Rp = par(6, 3); V1n = E * 6 / (6 + Rp)
mc(2, r'兩個 $6.0\,\Omega$ 電阻器 X 和 Y 串聯，接到一個 6.0 V、內阻可略去不計的電池。現把一個 $3.0\,\Omega$ 電阻器與 Y 並聯。X 兩端的電勢差變為多少？',
   r'Two $6.0\,\Omega$ resistors X and Y are connected in series to a 6.0 V cell of negligible internal resistance. A $3.0\,\Omega$ resistor is then connected in parallel with Y. What is the new p.d. across X?',
   U(V1n, 'V'), [U(3.0, 'V'), U(E - V1n, 'V'), U(E * 6 / 9, 'V')],
   r'Y 與 $3.0\,\Omega$ 並聯得 $2.0\,\Omega$；X 與它串聯分壓：$V_X=\dfrac{6.0}{6.0+2.0}\times6.0=%s$ V（原本是 3.0 V，增加了）。1.5 V 是並聯部分的電壓；4.0 V 誤把 Y 換成 $3.0\,\Omega$（忘記 Y 仍在電路中）。' % sf(V1n),
   r'Y in parallel with $3.0\,\Omega$ gives $2.0\,\Omega$; X in series with it shares the voltage: $V_X=\dfrac{6.0}{6.0+2.0}\times6.0=%s$ V (it rises from 3.0 V). 1.5 V is the voltage across the parallel part; 4.0 V wrongly replaces Y by the $3.0\,\Omega$ resistor (forgetting that Y is still there).' % sf(V1n))

# M15：由支路電流求電池電壓
I20 = 0.30
Vp = I20 * 20; I = I20 + Vp / 30; E = Vp + I * 8
mc(2, r'在圖示的電路中，電池的內阻可略去不計，安培計是理想的。安培計的讀數是 0.30 A。電池的電壓 $V$ 是多少？',
   r'In the circuit shown, the internal resistance of the cell is negligible and the ammeter is ideal. The ammeter reading is 0.30 A. What is the voltage $V$ of the cell?',
   U(E, 'V'), [U(Vp, 'V'), U(Vp + I20 * 8, 'V'), U(0.5 * (20 + 30 + 8), 'V')],
   r'並聯部分電壓 $=0.30\times20=6.0$ V，流過 $30\,\Omega$ 的電流 $=0.20$ A，總電流 $=0.50$ A；$8.0\,\Omega$ 兩端 $=4.0$ V；$V=6.0+4.0=%s$ V。6.0 V 漏了 $8.0\,\Omega$；8.4 V 誤用支路電流 0.30 A 計 $8.0\,\Omega$ 的電壓；29 V 把所有電阻器當作串聯。' % sf(E),
   r'Voltage across the parallel part $=0.30\times20=6.0$ V, current in $30\,\Omega$ $=0.20$ A, total current $=0.50$ A; p.d. across $8.0\,\Omega$ $=4.0$ V; $V=6.0+4.0=%s$ V. 6.0 V omits $8.0\,\Omega$; 8.4 V uses the branch current 0.30 A for the $8.0\,\Omega$ resistor; 29 V treats all resistors as in series.' % sf(E),
   fig=circ([R_('8.0'), ('par', [[R_('20'), ('A', None)], [R_('30')]])], cell='$V$'))

# M17：有內阻的電池
E, r, R = 6.0, 1.0, 2.0
I = E / (r + par(R, R))
mc(2, r'一個電動勢為 6.0 V、內阻為 $1.0\,\Omega$ 的電池接到兩個並聯的 $2.0\,\Omega$ 電阻器。流過每個 $2.0\,\Omega$ 電阻器的電流是多少？',
   r'A cell of e.m.f. 6.0 V and internal resistance $1.0\,\Omega$ is connected to two $2.0\,\Omega$ resistors in parallel. What is the current in each $2.0\,\Omega$ resistor?',
   U(I / 2, 'A'), [U(I, 'A'), U(E / (r + 2 * R), 'A'), U(E / par(R, R), 'A')],
   r'外電阻 $=\dfrac{2.0}{2}=1.0\,\Omega$，總電阻（包括內阻）$=2.0\,\Omega$，$I=\dfrac{6.0}{2.0}=3.0$ A，每個電阻器分得 %s A。3.0 A 是總電流（或忽略內阻時每個電阻器的電流）；1.2 A 把兩個電阻器當作串聯；%s A 是忽略內阻時的總電流。' % (sf(I / 2), sf(E / par(R, R))),
   r'External resistance $=\dfrac{2.0}{2}=1.0\,\Omega$, total (including internal resistance) $=2.0\,\Omega$, $I=\dfrac{6.0}{2.0}=3.0$ A, so each resistor carries %s A. 3.0 A is the total current (or the current in each resistor if $r$ is ignored); 1.2 A treats the resistors as in series; %s A is the total current if the internal resistance is ignored.' % (sf(I / 2), sf(E / par(R, R))))

# M18：判斷題（4 Ω 串聯 6 Ω ∥ 12 Ω）
mc(2, r'在圖示的電路中，電池的內阻可略去不計。以下哪些陳述是正確的？\par (1) X 兩端的電勢差等於 Y 兩端的電勢差。\par (2) 流過 Y 的電流是流過 Z 的兩倍。\par (3) 在三個電阻器之中，X 消耗的功率最大。',
   r'In the circuit shown, the internal resistance of the cell is negligible. Which of the following statements are correct?\par (1) The p.d. across X equals the p.d. across Y.\par (2) The current in Y is twice that in Z.\par (3) Among the three resistors, X dissipates the greatest power.',
   st('123'), [st('12'), st('23'), st('3')],
   r'Y 和 Z 並聯：$\dfrac{6.0\times12}{18}=4.0\,\Omega$，等於 X 的電阻，所以兩部分平分電壓，(1) 正確。Y 和 Z 電壓相同，電阻比 1 : 2，電流比 2 : 1，(2) 正確。設總電流 $I$：$P_X=4.0I^2$；$I_Y=\dfrac{2I}{3}$，$P_Y=6.0\times\dfrac{4I^2}{9}\approx2.7I^2$；$P_Z=12\times\dfrac{I^2}{9}\approx1.3I^2$，(3) 正確。',
   r'Y and Z in parallel: $\dfrac{6.0\times12}{18}=4.0\,\Omega$, equal to X, so the two parts share the voltage equally: (1) is correct. Y and Z have the same voltage and resistances in the ratio 1 : 2, so currents are 2 : 1: (2) is correct. With total current $I$: $P_X=4.0I^2$; $I_Y=\dfrac{2I}{3}$, $P_Y=6.0\times\dfrac{4I^2}{9}\approx2.7I^2$; $P_Z=12\times\dfrac{I^2}{9}\approx1.3I^2$: (3) is correct.',
   fig=circ([('R', r'X, $4.0\,\Omega$'), ('par', [[('R', r'Y, $6.0\,\Omega$')], [('R', r'Z, $12\,\Omega$')]])]))

# M19：燈泡正常發亮，求並聯電阻器
E, Rs = 12.0, 4.0
VL, IL = 6.0, 0.50
I = (E - VL) / Rs; IR = I - IL
mc(2, r'在圖示的電路中，燈泡 L 標有「6.0 V，0.50 A」，12 V 電池的內阻可略去不計。L 正常發亮。電阻器 $R$ 的電阻是多少？',
   r'In the circuit shown, lamp L is marked ‘6.0 V, 0.50 A’ and the internal resistance of the 12 V cell is negligible. L works normally. What is the resistance of resistor $R$?',
   UO(VL / IR), [UO(VL / IL), UO(VL / I), UO(VL / IR / 2)],
   r'L 正常發亮，並聯部分電壓 $=6.0$ V，所以 $4.0\,\Omega$ 兩端 $=12-6.0=6.0$ V，總電流 $=\dfrac{6.0}{4.0}=1.5$ A；流過 $R$ 的電流 $=1.5-0.50=1.0$ A，$R=\dfrac{6.0}{1.0}=%s$。$12\,\Omega$ 是燈泡的電阻；$4.0\,\Omega$ 誤用總電流 1.5 A；$3.0\,\Omega$ 把電壓再平分。' % O(VL / IR),
   r'L works normally, so the parallel part has 6.0 V across it and the $4.0\,\Omega$ resistor has $12-6.0=6.0$ V; total current $=\dfrac{6.0}{4.0}=1.5$ A; current in $R$ $=1.5-0.50=1.0$ A, $R=\dfrac{6.0}{1.0}=%s$. $12\,\Omega$ is the resistance of the lamp; $4.0\,\Omega$ uses the total current 1.5 A; $3.0\,\Omega$ halves the voltage again.' % O(VL / IR),
   fig=circ([R_('4.0'), ('par', [[('L', 'L')], [('R', '$R$')]])], cell='12 V'))

# M20：符號題：電流比
mc(2, r'在圖示的電路中，三個電阻器相同，電池的內阻可略去不計，安培計都是理想的。A$_1$ 的讀數是 $I$。A 的讀數是多少？',
   r'In the circuit shown, the three resistors are identical, the internal resistance of the cell is negligible and the ammeters are ideal. The reading of A$_1$ is $I$. What is the reading of A?',
   r'$3I$', [r'$\dfrac{3}{2}I$', r'$2I$', r'$\dfrac{1}{2}I$'],
   r'上支路電阻 $2R$，下支路電阻 $R$，兩支路電壓相同，所以下支路電流是上支路的兩倍，即 $2I$。A 的讀數 $=I+2I=3I$。$\dfrac{3}{2}I$ 把比例倒轉（下支路當作 $\dfrac{I}{2}$）；$2I$ 誤以為兩支路電流相同。',
   r'The upper branch has resistance $2R$ and the lower branch $R$. They have the same voltage, so the lower branch carries twice the current, $2I$. Reading of A $=I+2I=3I$. $\dfrac{3}{2}I$ reverses the ratio (lower branch taken as $\dfrac{I}{2}$); $2I$ assumes equal branch currents.',
   fig=circ([('par', [[('R', '$R$'), ('R', '$R$'), ('A', r'A$_1$')], [('R', '$R$')]])], left=('A', 'A'), ew=1.8))

# M21：(6+6) ∥ 4，再串聯 1 Ω
E = 8.0
Rp = par(12, 4); I = E / (Rp + 1); Vp = I * Rp
mc(2, r'在圖示的電路中，8.0 V 電池的內阻可略去不計。流過 $4.0\,\Omega$ 電阻器的電流是多少？',
   r'In the circuit shown, the internal resistance of the 8.0 V cell is negligible. What is the current in the $4.0\,\Omega$ resistor?',
   U(Vp / 4, 'A'), [U(Vp / 12, 'A'), U(I, 'A'), U(I / 2, 'A')],
   r'上支路 $6.0+6.0=12\,\Omega$，與 $4.0\,\Omega$ 並聯得 $3.0\,\Omega$；總電阻 $4.0\,\Omega$，$I=2.0$ A；並聯部分電壓 $=6.0$ V，流過 $4.0\,\Omega$ 的電流 $=\dfrac{6.0}{4.0}=%s$ A。0.50 A 是上支路的電流；2.0 A 是總電流；1.0 A 把總電流平分。' % sf(Vp / 4),
   r'Upper branch $6.0+6.0=12\,\Omega$, in parallel with $4.0\,\Omega$ gives $3.0\,\Omega$; total $4.0\,\Omega$, $I=2.0$ A; voltage across the parallel part $=6.0$ V, so the current in $4.0\,\Omega$ $=\dfrac{6.0}{4.0}=%s$ A. 0.50 A is the current in the upper branch; 2.0 A is the total current; 1.0 A halves the total current.' % sf(Vp / 4),
   fig=circ([R_('1.0'), ('par', [[R_('6.0'), R_('6.0')], [R_('4.0')]])], cell='8.0 V'))

# M22：開關把電阻器短路
E, a, b = 9.0, 3.0, 6.0
mc(2, r'在圖示的電路中，9.0 V 電池的內阻可略去不計，伏特計是理想的。以下哪一組是開關 S 斷開及閉合時伏特計的讀數？',
   r'In the circuit shown, the internal resistance of the 9.0 V cell is negligible and the voltmeter is ideal. Which of the following gives the voltmeter readings when switch S is open and when it is closed?',
   ('斷開：3.0 V；閉合：9.0 V', 'Open: 3.0 V; closed: 9.0 V'),
   [('斷開：6.0 V；閉合：0 V', 'Open: 6.0 V; closed: 0 V'), ('斷開：3.0 V；閉合：0 V', 'Open: 3.0 V; closed: 0 V'),
    ('斷開：6.0 V；閉合：9.0 V', 'Open: 6.0 V; closed: 9.0 V')],
   r'S 斷開：$3.0\,\Omega$ 和 $6.0\,\Omega$ 串聯，$3.0\,\Omega$ 分得 $\dfrac{3.0}{9.0}\times9.0=3.0$ V。S 閉合：電流經 S（電阻可略）繞過 $6.0\,\Omega$，$6.0\,\Omega$ 被短路，$3.0\,\Omega$ 兩端是全部 9.0 V。6.0 V 是 $6.0\,\Omega$ 的電壓；0 V 是閉合後 $6.0\,\Omega$ 的電壓。',
   r'S open: $3.0\,\Omega$ and $6.0\,\Omega$ in series, so $3.0\,\Omega$ has $\dfrac{3.0}{9.0}\times9.0=3.0$ V. S closed: the current flows through S (negligible resistance) and bypasses $6.0\,\Omega$, which is short-circuited, so $3.0\,\Omega$ has the full 9.0 V. 6.0 V is the p.d. across $6.0\,\Omega$; 0 V is the p.d. across $6.0\,\Omega$ after closing S.',
   fig=circ([R_('3.0'), ('par', [[('S', 'S')], [R_('6.0')]])], cell='9.0 V', vm=[('b', 0, 0, None)]))

# M23：兩個相同燈泡串聯的功率
Vr, Pr = 12.0, 6.0
Rl = Vr ** 2 / Pr; Pe = (Vr / (2 * Rl)) ** 2 * Rl
mc(2, r'兩個相同的燈泡，每個都標有「12 V，6.0 W」，串聯後接到一個 12 V、內阻可略去不計的電池。假設燈泡的電阻不變。每個燈泡的功率是多少？',
   r'Two identical lamps, each marked ‘12 V, 6.0 W’, are connected in series to a 12 V cell of negligible internal resistance. Assume the resistance of the lamps is constant. What is the power of each lamp?',
   U(Pe, 'W'), [U(Pr / 2, 'W'), U(Pr, 'W'), U(Pr * 2, 'W')],
   r'$R=\dfrac{V^2}{P}=\dfrac{12^2}{6.0}=24\,\Omega$；串聯時 $I=\dfrac{12}{48}=0.25$ A，$P=I^2R=0.25^2\times24=%s$ W。每個燈泡只有一半電壓，$P\propto V^2$，功率是額定的 $\dfrac{1}{4}$。3.0 W 誤以為功率與電壓成正比；6.0 W 是額定功率；12 W 是兩個燈泡的額定總功率。' % sf(Pe),
   r'$R=\dfrac{V^2}{P}=\dfrac{12^2}{6.0}=24\,\Omega$; in series $I=\dfrac{12}{48}=0.25$ A, $P=I^2R=0.25^2\times24=%s$ W. Each lamp has half the voltage and $P\propto V^2$, so the power is $\dfrac{1}{4}$ of the rated value. 3.0 W assumes power is proportional to voltage; 6.0 W is the rated power; 12 W is the total rated power of the two lamps.' % sf(Pe))

# M24：三個並聯電阻器，由一支路電流求總電流
I2 = 1.5
V = I2 * 2.0; It = V / 2 + V / 3 + V / 6
mc(2, r'電阻分別為 $2.0\,\Omega$、$3.0\,\Omega$ 和 $6.0\,\Omega$ 的三個電阻器並聯，接到一個內阻可略去不計的電池。流過 $2.0\,\Omega$ 電阻器的電流是 1.5 A。電池輸出的電流是多少？',
   r'Three resistors of resistances $2.0\,\Omega$, $3.0\,\Omega$ and $6.0\,\Omega$ are connected in parallel to a cell of negligible internal resistance. The current in the $2.0\,\Omega$ resistor is 1.5 A. What is the current delivered by the cell?',
   U(It, 'A'), [U(3 * I2, 'A'), U(V / 11, 'A'), U(V / 3 + V / 6, 'A')],
   r'電池電壓 $=1.5\times2.0=3.0$ V；各支路電流 1.5 A、1.0 A、0.50 A；總電流 $=%s$ A（或 $R_\mathrm{p}=1.0\,\Omega$）。4.5 A 誤以為各支路電流相同；0.27 A 把電阻器當作串聯；1.5 A 漏了 $2.0\,\Omega$ 支路。' % sf(It),
   r'Cell voltage $=1.5\times2.0=3.0$ V; branch currents 1.5 A, 1.0 A, 0.50 A; total $=%s$ A (or $R_\mathrm{p}=1.0\,\Omega$). 4.5 A assumes equal branch currents; 0.27 A treats the resistors as in series; 1.5 A omits the $2.0\,\Omega$ branch.' % sf(It))

# M25：三個 kΩ 電阻器串聯分壓
E = 12.0
mc(2, r'在圖示的電路中，12 V 電池的內阻可略去不計，伏特計是理想的。伏特計的讀數是多少？',
   r'In the circuit shown, the internal resistance of the 12 V cell is negligible and the voltmeter is ideal. What is the voltmeter reading?',
   U(E * 5 / 6, 'V'), [U(E * 2 / 6, 'V'), U(E * 3 / 6, 'V'), U(E * 1 / 6, 'V')],
   r'串聯電阻器按電阻比分壓。伏特計跨 $2.0\,\mathrm{k}\Omega$ 和 $3.0\,\mathrm{k}\Omega$：$V=\dfrac{2.0+3.0}{1.0+2.0+3.0}\times12=%s$ V。4.0 V 和 6.0 V 只計其中一個電阻器；2.0 V 是 $1.0\,\mathrm{k}\Omega$ 的電壓。' % sf(E * 5 / 6),
   r'Series resistors share the voltage in the ratio of their resistances. The voltmeter is across $2.0\,\mathrm{k}\Omega$ and $3.0\,\mathrm{k}\Omega$: $V=\dfrac{2.0+3.0}{1.0+2.0+3.0}\times12=%s$ V. 4.0 V and 6.0 V count only one of the two resistors; 2.0 V is across $1.0\,\mathrm{k}\Omega$.' % sf(E * 5 / 6),
   fig=circ([('R', r'$1.0\,\mathrm{k}\Omega$'), ('R', r'$2.0\,\mathrm{k}\Omega$'), ('R', r'$3.0\,\mathrm{k}\Omega$')], cell='12 V', vm=[('b', 1, 2, None)]))

# M26：符號題：R 串聯 (R ∥ 2R)
mc(2, r'在圖示的電路中，電池的電壓為 $V$，內阻可略去不計。流過電阻 $2R$ 的電流是多少？',
   r'In the circuit shown, the voltage of the cell is $V$ and its internal resistance is negligible. What is the current in the resistor of resistance $2R$?',
   r'$\dfrac{V}{5R}$', [r'$\dfrac{2V}{5R}$', r'$\dfrac{3V}{5R}$', r'$\dfrac{V}{3R}$'],
   r'並聯部分 $=\dfrac{R\times2R}{3R}=\dfrac{2R}{3}$，總電阻 $=\dfrac{5R}{3}$，總電流 $=\dfrac{3V}{5R}$；並聯部分電壓 $=\dfrac{3V}{5R}\times\dfrac{2R}{3}=\dfrac{2V}{5}$；流過 $2R$ 的電流 $=\dfrac{2V/5}{2R}=\dfrac{V}{5R}$。$\dfrac{2V}{5R}$ 是流過並聯 $R$ 的電流；$\dfrac{3V}{5R}$ 是總電流；$\dfrac{V}{3R}$ 誤把全部電壓 $V$ 加在串聯的 $R$ 和 $2R$ 上。',
   r'Parallel part $=\dfrac{R\times2R}{3R}=\dfrac{2R}{3}$, total $=\dfrac{5R}{3}$, total current $=\dfrac{3V}{5R}$; voltage across the parallel part $=\dfrac{3V}{5R}\times\dfrac{2R}{3}=\dfrac{2V}{5}$; current in $2R$ $=\dfrac{2V/5}{2R}=\dfrac{V}{5R}$. $\dfrac{2V}{5R}$ is the current in the parallel $R$; $\dfrac{3V}{5R}$ is the total current; $\dfrac{V}{3R}$ wrongly puts the full $V$ across $R$ and $2R$ in series.',
   fig=circ([('R', '$R$'), ('par', [[('R', '$R$')], [('R', '$2R$')]])], cell='$V$'))

# M27：並聯一個電阻器後的電流
E = 6.0
I0 = E / 8; In = E / (2 + par(6, 3))
mc(2, r'一個 $2.0\,\Omega$ 電阻器和一個 $6.0\,\Omega$ 電阻器串聯，接到一個 6.0 V、內阻可略去不計的電池。現把一個 $3.0\,\Omega$ 電阻器與 $6.0\,\Omega$ 電阻器並聯。電池輸出的電流變為多少？',
   r'A $2.0\,\Omega$ resistor and a $6.0\,\Omega$ resistor are connected in series to a 6.0 V cell of negligible internal resistance. A $3.0\,\Omega$ resistor is then connected in parallel with the $6.0\,\Omega$ resistor. What is the new current delivered by the cell?',
   U(In, 'A'), [U(E / par(6, 3), 'A'), U(E / 11, 'A'), U(E / 5, 'A')],
   r'$6.0\,\Omega$ 與 $3.0\,\Omega$ 並聯得 $2.0\,\Omega$，總電阻 $=4.0\,\Omega$，$I=\dfrac{6.0}{4.0}=%s$ A（原本 0.75 A）。3.0 A 漏了 $2.0\,\Omega$；0.55 A 把三個電阻器當作串聯；1.2 A 是 $2.0\,\Omega$ 與 $3.0\,\Omega$ 串聯的結果。' % sf(In),
   r'$6.0\,\Omega$ and $3.0\,\Omega$ in parallel give $2.0\,\Omega$; total $=4.0\,\Omega$, $I=\dfrac{6.0}{4.0}=%s$ A (originally 0.75 A). 3.0 A omits $2.0\,\Omega$; 0.55 A treats all three as in series; 1.2 A puts $2.0\,\Omega$ and $3.0\,\Omega$ in series.' % sf(In))

# ---------- 難 ----------
# H1：開關閉合後電流加倍，求 R
E, r1, r2 = 12.0, 4.0, 6.0
Io = E / (r1 + r2); Ic = 2 * Io
Rp = E / Ic - r1; Rx = 1 / (1 / Rp - 1 / r2)
mc(3, r'在圖示的電路中，12 V 電池的內阻可略去不計，安培計是理想的。閉合開關 S 後，安培計的讀數變為原來的兩倍。$R$ 的電阻是多少？',
   r'In the circuit shown, the internal resistance of the 12 V cell is negligible and the ammeter is ideal. When switch S is closed, the ammeter reading becomes twice its original value. What is the resistance of $R$?',
   UO(Rx), [UO(Rp), UO(r2), UO(E / Ic)],
   r'S 斷開：$I=\dfrac{12}{4.0+6.0}=1.2$ A。S 閉合：$I=2.4$ A，總電阻 $=\dfrac{12}{2.4}=5.0\,\Omega$，並聯部分 $=1.0\,\Omega$；$\dfrac{1}{R}=\dfrac{1}{1.0}-\dfrac{1}{6.0}$，$R=%s$。$1.0\,\Omega$ 是並聯部分的等效電阻；$6.0\,\Omega$ 誤以為加入相同電阻器便可令電流加倍；$5.0\,\Omega$ 是總電阻。' % O(Rx),
   r'S open: $I=\dfrac{12}{4.0+6.0}=1.2$ A. S closed: $I=2.4$ A, total resistance $=\dfrac{12}{2.4}=5.0\,\Omega$, parallel part $=1.0\,\Omega$; $\dfrac{1}{R}=\dfrac{1}{1.0}-\dfrac{1}{6.0}$, $R=%s$. $1.0\,\Omega$ is the equivalent resistance of the parallel part; $6.0\,\Omega$ assumes an identical resistor doubles the current; $5.0\,\Omega$ is the total resistance.' % O(Rx),
   fig=circ([R_('4.0'), ('par', [[R_('6.0')], [('R', '$R$'), ('S', 'S')]])], cell='12 V', left=('A', None)))

# H2：電橋伏特計讀數為零
mc(3, r'在圖示的電路中，電池的內阻可略去不計，伏特計是理想的。調節可變電阻器 $R$ 至某值時，伏特計的讀數為零。此時 $R$ 的電阻是多少？',
   r'In the circuit shown, the internal resistance of the cell is negligible and the voltmeter is ideal. When the variable resistor $R$ is adjusted to a certain value, the voltmeter reading is zero. What is the resistance of $R$ then?',
   UO(12), [UO(3.0), UO(6.0), UO(10)],
   r'讀數為零時，兩條支路按相同比例分壓：$\dfrac{4.0}{4.0+8.0}=\dfrac{6.0}{6.0+R}$，即 $\dfrac{4.0}{8.0}=\dfrac{6.0}{R}$，$R=12\,\Omega$。$3.0\,\Omega$ 把比例倒轉；$6.0\,\Omega$ 誤以為要與同一支路的電阻器相等；$10\,\Omega$ 誤以為兩條支路的電阻差要相同（$8.0-4.0=R-6.0$）。',
   r'For a zero reading, both branches share the voltage in the same ratio: $\dfrac{4.0}{4.0+8.0}=\dfrac{6.0}{6.0+R}$, i.e. $\dfrac{4.0}{8.0}=\dfrac{6.0}{R}$, $R=12\,\Omega$. $3.0\,\Omega$ reverses the ratio; $6.0\,\Omega$ assumes it must equal the other resistor in its branch; $10\,\Omega$ wrongly makes the differences equal ($8.0-4.0=R-6.0$).',
   fig=circ([('par', [[R_('4.0'), ('pt', 'X'), R_('8.0')], [R_('6.0'), ('pt', 'Y', 'below'), ('VR', '$R$')]])], gap=2.0, vm=[('p', 'X', 'Y', None)]))

# H3：開關短路串聯電阻器，電流增加倍數
mc(3, r'在圖示的電路中，三個電阻器相同，電池的內阻可略去不計。閉合開關 S 後，電池輸出的電流變為原來的多少倍？',
   r'In the circuit shown, the three resistors are identical and the internal resistance of the cell is negligible. When switch S is closed, the current delivered by the cell becomes how many times its original value?',
   '3', ['1.5', '2', '4'],
   r'S 斷開：總電阻 $=R+\dfrac{R}{2}=\dfrac{3R}{2}$。S 閉合：左邊的 $R$ 被短路，總電阻 $=\dfrac{R}{2}$。電流與總電阻成反比：$\dfrac{3R/2}{R/2}=3$ 倍。2 倍誤以為閉合後總電阻是 $\dfrac{3R}{4}$；1.5 倍誤以為閉合後總電阻是 $R$；4 倍把並聯部分當作 $\dfrac{R}{4}$ 後再計錯。',
   r'S open: total $=R+\dfrac{R}{2}=\dfrac{3R}{2}$. S closed: the left $R$ is short-circuited, total $=\dfrac{R}{2}$. Current is inversely proportional to total resistance: $\dfrac{3R/2}{R/2}=3$ times. 2 times takes the new total as $\dfrac{3R}{4}$; 1.5 times takes the new total as $R$; 4 times mistakes the parallel part for $\dfrac{R}{4}$.',
   fig=circ([('par', [[('R', '$R$')], [('S', 'S')]]), ('par', [[('R', '$R$')], [('R', '$R$')]])]))

# H4：由支路安培計求內阻
E, a, b, I12 = 6.0, 4.0, 12.0, 0.40
Vp = I12 * b; I = Vp / a + I12; r = (E - Vp) / I
mc(3, r'在圖示的電路中，電池的電動勢為 6.0 V，內阻為 $r$，安培計是理想的。安培計的讀數是 0.40 A。$r$ 是多少？',
   r'In the circuit shown, the cell has e.m.f. 6.0 V and internal resistance $r$. The ammeter is ideal and its reading is 0.40 A. What is $r$?',
   UO(r), [UO((E - Vp) / I12), UO((E - Vp) / (Vp / a)), UO(E / I)],
   r'並聯部分電壓 $=0.40\times12=4.8$ V，流過 $4.0\,\Omega$ 的電流 $=1.2$ A，總電流 $=1.6$ A；內阻兩端的電壓 $=6.0-4.8=1.2$ V，$r=\dfrac{1.2}{1.6}=%s$。$3.0\,\Omega$ 誤用支路電流 0.40 A；$1.0\,\Omega$ 誤用 $4.0\,\Omega$ 支路的電流；$3.8\,\Omega$ 是總電阻（漏減外電阻）。' % O(r),
   r'Voltage across the parallel part $=0.40\times12=4.8$ V, current in $4.0\,\Omega$ $=1.2$ A, total current $=1.6$ A; voltage across $r$ $=6.0-4.8=1.2$ V, $r=\dfrac{1.2}{1.6}=%s$. $3.0\,\Omega$ uses the branch current 0.40 A; $1.0\,\Omega$ uses the current in the $4.0\,\Omega$ branch; $3.8\,\Omega$ is the total resistance (external resistance not subtracted).' % O(r),
   fig=circ([('par', [[R_('4.0')], [R_('12'), ('A', None)]])], cell=r'6.0 V, $r$'))

# H5：電阻器的最大電流 → 最大電壓
mc(3, r'三個相同的電阻器，每個電阻為 $10\,\Omega$，可安全通過的最大電流是 1.0 A。把它們接成圖示的組合，再接到一個電壓可調的直流電源。在不損壞任何電阻器的情況下，電源電壓最大可以是多少？',
   r'Three identical resistors, each of resistance $10\,\Omega$, can safely carry a maximum current of 1.0 A. They are connected as shown to a d.c. supply of adjustable voltage. What is the maximum supply voltage without damaging any resistor?',
   '15 V', ['30 V', '10 V', '20 V'],
   r'流過左邊電阻器的電流最大（是總電流），它最先達到 1.0 A。此時總電流 1.0 A，總電阻 $=10+5.0=15\,\Omega$，電壓 $=1.0\times15=15$ V（並聯的兩個電阻器各只有 0.50 A）。30 V 誤以為每個並聯電阻器可通過 1.0 A（總電流 2.0 A）；10 V 只計一個電阻器；20 V 把並聯部分當作 $10\,\Omega$。',
   r'The left resistor carries the total current, so it reaches 1.0 A first. Then the total current is 1.0 A and the total resistance is $10+5.0=15\,\Omega$, so the voltage $=1.0\times15=15$ V (each parallel resistor carries only 0.50 A). 30 V lets each parallel resistor carry 1.0 A (total 2.0 A); 10 V counts one resistor only; 20 V takes the parallel part as $10\,\Omega$.',
   fig=PIC + r'\draw (0,0) node[left]{P} to[short,o-] (0.4,0) to[R,l=$10\,\Omega$] (2.4,0) -- (2.85,0);\draw (2.85,0.8) -- (2.85,-0.8);'
   r'\draw (2.85,0.8) to[R,l=$10\,\Omega$] (4.85,0.8) -- (4.85,-0.8);\draw (2.85,-0.8) to[R,l_=$10\,\Omega$] (4.85,-0.8);'
   r'\draw (4.85,0) to[short,-o] (5.35,0) node[right]{Q};\fill (2.85,0) circle (1.5pt) (4.85,0) circle (1.5pt);' + END)

# H6：燈泡與並聯電阻器、串聯電阻器
E, Rs = 9.0, 10.0
VL, IL = 3.0, 0.30
I = (E - VL) / Rs; Rp = VL / (I - IL)
mc(3, r'在圖示的電路中，燈泡 L 標有「3.0 V，0.30 A」，9.0 V 電池的內阻可略去不計。L 正常發亮。$R$ 的電阻是多少？',
   r'In the circuit shown, lamp L is marked ‘3.0 V, 0.30 A’ and the internal resistance of the 9.0 V cell is negligible. L works normally. What is the resistance of $R$?',
   UO(Rp), [UO((E - VL) / IL), UO(VL / I), UO(E / IL)],
   r'$10\,\Omega$ 兩端 $=9.0-3.0=6.0$ V，總電流 $=0.60$ A；流過 $R$ 的電流 $=0.60-0.30=0.30$ A，$R=\dfrac{3.0}{0.30}=%s$。$20\,\Omega$ 誤以為只有燈泡電流流過 $10\,\Omega$ 而求出「串聯電阻」；$5.0\,\Omega$ 用總電流；$30\,\Omega$ 把 9.0 V 除以燈泡電流。' % O(Rp),
   r'P.d. across $10\,\Omega$ $=9.0-3.0=6.0$ V, total current $=0.60$ A; current in $R$ $=0.60-0.30=0.30$ A, $R=\dfrac{3.0}{0.30}=%s$. $20\,\Omega$ wrongly uses the lamp current with 6.0 V; $5.0\,\Omega$ uses the total current; $30\,\Omega$ divides 9.0 V by the lamp current.' % O(Rp),
   fig=circ([R_('10'), ('par', [[('L', 'L')], [('R', '$R$')]])], cell='9.0 V'))

# H9：五個電阻器的網絡
E = 12.0
Rp = par(2 + 4, 3); I = E / (6 + Rp); Vp = I * Rp; I24 = Vp / 6
mc(3, r'在圖示的電路中，12 V 電池的內阻可略去不計，伏特計是理想的。伏特計的讀數是多少？',
   r'In the circuit shown, the internal resistance of the 12 V cell is negligible and the voltmeter is ideal. What is the voltmeter reading?',
   U(I24 * 4, 'V'), [U(Vp, 'V'), U(I * 4, 'V'), U(I24 * 2, 'V')],
   r'上支路 $2.0+4.0=6.0\,\Omega$，與 $3.0\,\Omega$ 並聯得 $2.0\,\Omega$；總電阻 $8.0\,\Omega$，$I=1.5$ A；並聯部分電壓 $3.0$ V；上支路電流 $=\dfrac{3.0}{6.0}=0.50$ A；伏特計讀數 $=0.50\times4.0=%s$ V。3.0 V 是整條上支路的電壓；6.0 V 誤用總電流；1.0 V 是 $2.0\,\Omega$ 的電壓。' % sf(I24 * 4),
   r'Upper branch $2.0+4.0=6.0\,\Omega$, in parallel with $3.0\,\Omega$ gives $2.0\,\Omega$; total $8.0\,\Omega$, $I=1.5$ A; voltage across the parallel part $3.0$ V; current in the upper branch $=\dfrac{3.0}{6.0}=0.50$ A; reading $=0.50\times4.0=%s$ V. 3.0 V is across the whole upper branch; 6.0 V uses the total current; 1.0 V is across $2.0\,\Omega$.' % sf(I24 * 4),
   fig=PIC + r'\draw (0,3.2) to[battery1] (7.0,3.2);\node[above,inner sep=4pt] at (3.5,3.35) {12 V};'
   r'\draw (0,3.2) -- (0,0.8) to[R,l=$6.0\,\Omega$] (2.4,0.8) -- (2.85,0.8);\draw (7.0,3.2) -- (7.0,0.8) -- (6.55,0.8);'
   r'\draw (2.85,1.6) -- (2.85,0);\draw (6.55,1.6) -- (6.55,0);'
   r'\draw (2.85,1.6) to[R,l_=$2.0\,\Omega$] (4.7,1.6) to[R,l_=$4.0\,\Omega$] (6.55,1.6);\draw (2.85,0) to[R,l_=$3.0\,\Omega$] (6.55,0);'
   r'\fill (2.85,0.8) circle (1.5pt) (6.55,0.8) circle (1.5pt) (4.7,1.6) circle (1.5pt) (6.35,1.6) circle (1.5pt);'
   r'\draw (4.7,1.6) -- (4.7,2.35) to[rmeter,t=V] (6.35,2.35) -- (6.35,1.6);' + END)

# H10：符號題：功率比
mc(3, r'在圖示的電路中，燈泡 L 和兩個電阻器的電阻都是 $R$，電池的內阻可略去不計。假設 L 的電阻不變。閉合開關 S 後，L 的功率變為原來的多少倍？',
   r'In the circuit shown, lamp L and the two resistors all have resistance $R$, and the internal resistance of the cell is negligible. Assume the resistance of L is constant. When switch S is closed, the power of L becomes how many times its original value?',
   r'$\dfrac{4}{9}$', [r'$\dfrac{1}{2}$', r'$\dfrac{2}{3}$', r'$\dfrac{1}{4}$'],
   r'S 斷開：L 與 $R$ 串聯，L 兩端 $=\dfrac{V}{2}$。S 閉合：L 與另一個 $R$ 並聯得 $\dfrac{R}{2}$，L 兩端 $=\dfrac{R/2}{R+R/2}V=\dfrac{V}{3}$。$P=\dfrac{V^2}{R}$，比值 $=\left(\dfrac{1/3}{1/2}\right)^2=\dfrac{4}{9}$。$\dfrac{2}{3}$ 只是電壓比，沒有平方；$\dfrac{1}{2}$ 誤以為電流平分便功率減半；$\dfrac{1}{4}$ 把電流減半後平方。',
   r'S open: L in series with $R$, so L has $\dfrac{V}{2}$. S closed: L in parallel with the other $R$ gives $\dfrac{R}{2}$, so L has $\dfrac{R/2}{R+R/2}V=\dfrac{V}{3}$. $P=\dfrac{V^2}{R}$, ratio $=\left(\dfrac{1/3}{1/2}\right)^2=\dfrac{4}{9}$. $\dfrac{2}{3}$ is the voltage ratio without squaring; $\dfrac{1}{2}$ assumes the power halves when the current divides; $\dfrac{1}{4}$ halves the current and squares it.',
   fig=circ([('R', '$R$'), ('par', [[('L', 'L')], [('R', '$R$'), ('S', 'S')]])]))

# H11：閉合開關後 X 兩端的電壓已知，求 R
E, r1, r2, V1 = 12.0, 6.0, 6.0, 9.0
I = V1 / r1; Rp = (E - V1) / I; Rx = 1 / (1 / Rp - 1 / r2)
mc(3, r'在圖示的電路中，12 V 電池的內阻可略去不計，伏特計是理想的。開關 S 斷開時伏特計的讀數是 6.0 V；閉合 S 後讀數變為 9.0 V。$R$ 的電阻是多少？',
   r'In the circuit shown, the internal resistance of the 12 V cell is negligible and the voltmeter is ideal. The voltmeter reading is 6.0 V when switch S is open and 9.0 V when S is closed. What is the resistance of $R$?',
   UO(Rx), [UO(Rp), UO(r2), UO(1 / (1 / Rp - 1 / r2) / 2)],
   r'閉合後 $6.0\,\Omega$（左）兩端 9.0 V，電流 $=1.5$ A；並聯部分電壓 $=3.0$ V，並聯電阻 $=\dfrac{3.0}{1.5}=2.0\,\Omega$；$\dfrac{1}{R}=\dfrac{1}{2.0}-\dfrac{1}{6.0}$，$R=%s$。$2.0\,\Omega$ 是並聯部分的電阻；$6.0\,\Omega$ 誤以為與另一電阻器相同；$1.5\,\Omega$ 是計算後再除以 2 的錯誤。' % O(Rx),
   r'After closing S, the left $6.0\,\Omega$ has 9.0 V, so the current is 1.5 A; the parallel part has 3.0 V, so its resistance $=\dfrac{3.0}{1.5}=2.0\,\Omega$; $\dfrac{1}{R}=\dfrac{1}{2.0}-\dfrac{1}{6.0}$, $R=%s$. $2.0\,\Omega$ is the resistance of the parallel part; $6.0\,\Omega$ assumes it equals the other resistor; $1.5\,\Omega$ halves the answer wrongly.' % O(Rx),
   fig=circ([R_('6.0'), ('par', [[R_('6.0')], [('R', '$R$'), ('S', 'S')]])], cell='12 V', vm=[('b', 0, 0, None)]))

# H12：哪個電阻器的功率最大
E, r1, a, b = 12.0, 2.0, 4.0, 12.0
Rp = par(a, b); I = E / (r1 + Rp); Vp = I * Rp
P1, P2, P3 = I ** 2 * r1, Vp ** 2 / a, Vp ** 2 / b
assert P2 > P1 > P3
mc(3, r'在圖示的電路中，電池的電壓為 12 V，內阻可略去不計。哪一個電阻器消耗的功率最大？',
   r'In the circuit shown, the cell has a voltage of 12 V and negligible internal resistance. Which resistor dissipates the greatest power?',
   ('Y', 'Y'), [('X', 'X'), ('Z', 'Z'), ('X 和 Y 相同', 'X and Y (equal)')],
   r'電池電壓 12 V（其實不論電池電壓是多少，結果都相同）：並聯部分 $=3.0\,\Omega$，總電阻 $5.0\,\Omega$，$I=2.4$ A。$P_X=2.4^2\times2.0=%s$ W；並聯部分電壓 $=7.2$ V，$P_Y=\dfrac{7.2^2}{4.0}=%s$ W，$P_Z=\dfrac{7.2^2}{12}=%s$ W。X 雖然通過最大電流，但電阻小；Y 的電壓大而電阻不太大，所以功率最大。' % (sf(P1, 3), sf(P2, 3), sf(P3, 3)),
   r'The cell voltage is 12 V (in fact the result is the same for any cell voltage): parallel part $=3.0\,\Omega$, total $5.0\,\Omega$, $I=2.4$ A. $P_X=2.4^2\times2.0=%s$ W; voltage across the parallel part $=7.2$ V, $P_Y=\dfrac{7.2^2}{4.0}=%s$ W, $P_Z=\dfrac{7.2^2}{12}=%s$ W. X carries the largest current but has a small resistance; Y has a large voltage and a moderate resistance, so it has the greatest power.' % (sf(P1, 3), sf(P2, 3), sf(P3, 3)),
   fig=circ([('R', r'X, $2.0\,\Omega$'), ('par', [[('R', r'Y, $4.0\,\Omega$')], [('R', r'Z, $12\,\Omega$')]])]))

# =====================================================================
# SQ（30 題）：易 9、中 15、難 6
# =====================================================================

# SQ1（易）
E, r1, a, b = 6.0, 2.0, 3.0, 6.0
Rp = par(a, b); I = E / (r1 + Rp); Vp = I * Rp
sq(1, r'圖 1 所示的電路中，6.0 V 電池的內阻可略去不計。',
   r'In the circuit shown in Figure 1, the internal resistance of the 6.0 V cell is negligible.',
   [P(1, 2, r'求 $3.0\,\Omega$ 和 $6.0\,\Omega$ 並聯部分的等效電阻。', r'Find the equivalent resistance of the parallel combination of $3.0\,\Omega$ and $6.0\,\Omega$.',
      r'$R_\mathrm{p}=\dfrac{3.0\times6.0}{3.0+6.0}=%s$ \quad 1A' % O(Rp), r'$R_\mathrm{p}=\dfrac{3.0\times6.0}{3.0+6.0}=%s$ \quad 1A' % O(Rp), '1A'),
    P(2, 3, r'求電池輸出的電流。', r'Find the current delivered by the cell.',
      r'總電阻 $=2.0+2.0=4.0\,\Omega$ \quad 1M\\$I=\dfrac{6.0}{4.0}=%s$ A \quad 1A' % sf(I), r'Total resistance $=2.0+2.0=4.0\,\Omega$ \quad 1M\\$I=\dfrac{6.0}{4.0}=%s$ A \quad 1A' % sf(I), '1M+1A'),
    P(2, 3, r'求流過 $3.0\,\Omega$ 電阻器的電流。', r'Find the current in the $3.0\,\Omega$ resistor.',
      r'並聯部分電壓 $=1.5\times2.0=3.0$ V \quad 1M\\$I=\dfrac{3.0}{3.0}=%s$ A \quad 1A' % sf(Vp / a), r'Voltage across the parallel part $=1.5\times2.0=3.0$ V \quad 1M\\$I=\dfrac{3.0}{3.0}=%s$ A \quad 1A' % sf(Vp / a), '1M+1A')],
   fig=circ([R_('2.0'), ('par', [[R_('3.0')], [R_('6.0')]])], cell='6.0 V'), cap_zh='圖 1', cap_en='Figure 1')

# SQ2（易）三個並聯
E = 12.0
I4, I6, I12 = E / 4, E / 6, E / 12
It = I4 + I6 + I12
sq(1, r'圖 1 中，電阻分別為 $4.0\,\Omega$、$6.0\,\Omega$ 和 $12\,\Omega$ 的三個電阻器並聯，接到一個 12 V、內阻可略去不計的電池。安培計是理想的。',
   r'In Figure 1, three resistors of resistances $4.0\,\Omega$, $6.0\,\Omega$ and $12\,\Omega$ are connected in parallel to a 12 V cell of negligible internal resistance. The ammeter is ideal.',
   [P(2, 3, r'求流過每個電阻器的電流。', r'Find the current in each resistor.',
      r'每個電阻器兩端都是 12 V \quad 1M\\$I_4=%s$ A，$I_6=%s$ A，$I_{12}=%s$ A \quad 1A' % (sf(I4), sf(I6), sf(I12)),
      r'Each resistor has 12 V across it \quad 1M\\$I_4=%s$ A, $I_6=%s$ A, $I_{12}=%s$ A \quad 1A' % (sf(I4), sf(I6), sf(I12)), '1M+1A'),
    P(1, 2, r'寫出安培計的讀數。', r'Write down the ammeter reading.',
      r'$3.0+2.0+1.0=%s$ A \quad 1A' % sf(It), r'$3.0+2.0+1.0=%s$ A \quad 1A' % sf(It), '1A'),
    P(1, 2, r'利用 (b) 的答案，求三個電阻器的等效電阻。', r'Using the answer to (b), find the equivalent resistance of the three resistors.',
      r'$R=\dfrac{12}{6.0}=%s$ \quad 1A' % O(E / It), r'$R=\dfrac{12}{6.0}=%s$ \quad 1A' % O(E / It), '1A')],
   fig=circ([('par', [[R_('4.0')], [R_('6.0')], [R_('12')]])], cell='12 V', left=('A', None)), cap_zh='圖 1', cap_en='Figure 1')

# SQ3（易）燈泡與電阻器串聯
E, RL, R = 6.0, 8.0, 4.0
I = E / (RL + R)
VL2 = E * RL / (RL + RL)
sq(1, r'圖 1 中，燈泡 L 與一個 $4.0\,\Omega$ 電阻器串聯，接到一個 6.0 V、內阻可略去不計的電池。L 的電阻是 $8.0\,\Omega$，可假設不變。伏特計是理想的。',
   r'In Figure 1, lamp L is connected in series with a $4.0\,\Omega$ resistor to a 6.0 V cell of negligible internal resistance. The resistance of L is $8.0\,\Omega$ and may be assumed constant. The voltmeter is ideal.',
   [P(2, 3, r'求電路中的電流。', r'Find the current in the circuit.',
      r'$I=\dfrac{6.0}{8.0+4.0}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), r'$I=\dfrac{6.0}{8.0+4.0}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), '1M+1A'),
    P(1, 2, r'求伏特計的讀數。', r'Find the voltmeter reading.',
      r'$V=0.50\times8.0=%s$ V \quad 1A' % sf(I * RL), r'$V=0.50\times8.0=%s$ V \quad 1A' % sf(I * RL), '1A'),
    P(2, 3, r'把 $4.0\,\Omega$ 電阻器換成一個 $8.0\,\Omega$ 電阻器。伏特計的讀數會增加、減少還是不變？試加以解釋。',
      r'The $4.0\,\Omega$ resistor is replaced by an $8.0\,\Omega$ resistor. Will the voltmeter reading increase, decrease or remain unchanged? Explain.',
      r'減少 \quad 1A\\總電阻增加，電流減少（或：L 分得的電壓比例由 $\dfrac{8}{12}$ 降至 $\dfrac{8}{16}$，讀數變為 %s V）\quad 1' % sf(VL2),
      r'Decrease \quad 1A\\The total resistance increases and the current decreases (or: the share of voltage across L falls from $\dfrac{8}{12}$ to $\dfrac{8}{16}$, reading becomes %s V) \quad 1' % sf(VL2), '1A+1')],
   fig=circ([('L', 'L'), R_('4.0')], cell='6.0 V', vm=[('b', 0, 0, None)]), cap_zh='圖 1', cap_en='Figure 1')

# SQ4（易）車尾燈並聯
E, RL = 12.0, 12.0
sq(1, r'一輛汽車的兩盞尾燈 X 和 Y 並聯，接到 12 V 的汽車電池，如圖 1 所示。每盞尾燈的電阻是 $12\,\Omega$，可假設不變。電池的內阻可略去不計。',
   r'The two rear lamps X and Y of a car are connected in parallel to the 12 V car battery, as shown in Figure 1. Each lamp has a resistance of $12\,\Omega$, which may be assumed constant. The internal resistance of the battery is negligible.',
   [P(1, 2, r'求流過每盞尾燈的電流。', r'Find the current in each lamp.',
      r'$I=\dfrac{12}{12}=%s$ A \quad 1A' % sf(E / RL), r'$I=\dfrac{12}{12}=%s$ A \quad 1A' % sf(E / RL), '1A'),
    P(1, 2, r'求電池輸出的總電流。', r'Find the total current delivered by the battery.',
      r'$1.0+1.0=%s$ A \quad 1A' % sf(2 * E / RL), r'$1.0+1.0=%s$ A \quad 1A' % sf(2 * E / RL), '1A'),
    P(2, 3, r'若把兩盞尾燈改為串聯，每盞燈兩端的電壓是多少？由此解釋為何尾燈要並聯。',
      r'If the two lamps were connected in series instead, what would the voltage across each lamp be? Hence explain why the lamps are connected in parallel.',
      r'每盞燈只有 6.0 V \quad 1A\\並聯時每盞燈都得到 12 V（正常亮度），而且一盞燈燒壞時另一盞仍然亮著 \quad 1',
      r'Each lamp would have 6.0 V only \quad 1A\\In parallel each lamp gets the full 12 V (normal brightness), and if one lamp fails the other still lights \quad 1', '1A+1')],
   fig=circ([('par', [[('L', 'X')], [('L', 'Y')]])], cell='12 V'), cap_zh='圖 1', cap_en='Figure 1')

# SQ5（易）由安培計讀數求未知電阻及電壓
It, I1 = 1.5, 1.0
Vp = I1 * 6.0; IR = It - I1; Rx = Vp / IR; E = Vp + It * 2.0
sq(1, r'圖 1 所示的電路中，電池的內阻可略去不計，安培計都是理想的。A 的讀數是 1.5 A，A$_1$ 的讀數是 1.0 A。',
   r'In the circuit shown in Figure 1, the internal resistance of the cell is negligible and the ammeters are ideal. The reading of A is 1.5 A and the reading of A$_1$ is 1.0 A.',
   [P(1, 2, r'求 $6.0\,\Omega$ 電阻器兩端的電勢差。', r'Find the p.d. across the $6.0\,\Omega$ resistor.',
      r'$V=1.0\times6.0=%s$ V \quad 1A' % sf(Vp), r'$V=1.0\times6.0=%s$ V \quad 1A' % sf(Vp), '1A'),
    P(2, 3, r'求 $R$ 的電阻。', r'Find the resistance of $R$.',
      r'流過 $R$ 的電流 $=1.5-1.0=0.50$ A \quad 1M\\$R=\dfrac{6.0}{0.50}=%s$ \quad 1A' % O(Rx), r'Current in $R$ $=1.5-1.0=0.50$ A \quad 1M\\$R=\dfrac{6.0}{0.50}=%s$ \quad 1A' % O(Rx), '1M+1A'),
    P(2, 3, r'求電池的電壓 $V$。', r'Find the voltage $V$ of the cell.',
      r'$2.0\,\Omega$ 兩端 $=1.5\times2.0=3.0$ V \quad 1M\\$V=6.0+3.0=%s$ V \quad 1A' % sf(E), r'P.d. across $2.0\,\Omega$ $=1.5\times2.0=3.0$ V \quad 1M\\$V=6.0+3.0=%s$ V \quad 1A' % sf(E), '1M+1A')],
   fig=circ([R_('2.0'), ('par', [[R_('6.0'), ('A', r'A$_1$')], [('R', '$R$')]])], cell='$V$', left=('A', 'A')), cap_zh='圖 1', cap_en='Figure 1')

# SQ6（易）三個相同電阻器串聯
E, R = 9.0, 4.0
sq(1, r'三個 $4.0\,\Omega$ 電阻器串聯，接到一個 9.0 V、內阻可略去不計的電池，如圖 1 所示。',
   r'Three $4.0\,\Omega$ resistors are connected in series to a 9.0 V cell of negligible internal resistance, as shown in Figure 1.',
   [P(2, 3, r'求電路中的電流。', r'Find the current in the circuit.',
      r'總電阻 $=3\times4.0=12\,\Omega$ \quad 1M\\$I=\dfrac{9.0}{12}=%s$ A \quad 1A' % sf(E / 12), r'Total resistance $=3\times4.0=12\,\Omega$ \quad 1M\\$I=\dfrac{9.0}{12}=%s$ A \quad 1A' % sf(E / 12), '1M+1A'),
    P(1, 2, r'求每個電阻器兩端的電勢差。', r'Find the p.d. across each resistor.',
      r'$V=0.75\times4.0=%s$ V \quad 1A' % sf(E / 3), r'$V=0.75\times4.0=%s$ V \quad 1A' % sf(E / 3), '1A'),
    P(2, 2, r'再把第四個相同的電阻器串聯到電路中。預測每個電阻器兩端的電勢差，並加以解釋。',
      r'A fourth identical resistor is added in series. Predict the p.d. across each resistor and explain.',
      r'$\dfrac{9.0}{4}=%s$ V（減少）\quad 1A\\相同的電阻器串聯平分電池的電壓，個數增加，每個分得的電壓減少 \quad 1' % sf(E / 4, 3),
      r'$\dfrac{9.0}{4}=%s$ V (decreases) \quad 1A\\Identical resistors in series share the cell voltage equally; with more resistors each gets less \quad 1' % sf(E / 4, 3), '1A+1')],
   fig=circ([R_('4.0'), R_('4.0'), R_('4.0')], cell='9.0 V'), cap_zh='圖 1', cap_en='Figure 1')

# SQ7（易）串聯分壓比
E, a, b = 10.0, 10.0, 15.0
I = E / (a + b)
sq(1, r'一個 $10\,\Omega$ 電阻器和一個 $15\,\Omega$ 電阻器串聯，接到一個 10 V、內阻可略去不計的電池。',
   r'A $10\,\Omega$ resistor and a $15\,\Omega$ resistor are connected in series to a 10 V cell of negligible internal resistance.',
   [P(2, 3, r'求電路中的電流。', r'Find the current in the circuit.',
      r'$I=\dfrac{10}{10+15}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), r'$I=\dfrac{10}{10+15}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), '1M+1A'),
    P(2, 3, r'求兩個電阻器兩端的電勢差，並證明它們的比等於電阻之比。', r'Find the p.d. across each resistor and show that their ratio equals the ratio of the resistances.',
      r'$V_{10}=%s$ V，$V_{15}=%s$ V \quad 1A\\$\dfrac{4.0}{6.0}=\dfrac{2}{3}=\dfrac{10}{15}$ \quad 1' % (sf(I * a), sf(I * b)),
      r'$V_{10}=%s$ V, $V_{15}=%s$ V \quad 1A\\$\dfrac{4.0}{6.0}=\dfrac{2}{3}=\dfrac{10}{15}$ \quad 1' % (sf(I * a), sf(I * b)), '1A+1'),
    P(1, 2, r'解釋為何串聯電阻器兩端的電勢差與電阻成正比。', r'Explain why the p.d. across resistors in series is proportional to their resistance.',
      r'串聯電阻器的電流相同，由 $V=IR$，$V\propto R$ \quad 1', r'Resistors in series carry the same current, so by $V=IR$, $V\propto R$ \quad 1', '1')])

# SQ8（易）兩段發熱線
E, R = 12.0, 24.0
sq(1, r'一部電暖爐有兩段相同的發熱線，每段電阻為 $24\,\Omega$。利用開關可以把兩段發熱線串聯或並聯，接到一個 12 V、內阻可略去不計的電源。假設發熱線的電阻不變。',
   r'An electric heater has two identical heating elements, each of resistance $24\,\Omega$. Using switches, the two elements can be connected in series or in parallel to a 12 V supply of negligible internal resistance. Assume the resistance of the elements is constant.',
   [P(2, 3, r'求兩段發熱線串聯時電源輸出的電流。', r'Find the current from the supply when the elements are in series.',
      r'$R=48\,\Omega$ \quad 1M\\$I=\dfrac{12}{48}=%s$ A \quad 1A' % sf(E / 48), r'$R=48\,\Omega$ \quad 1M\\$I=\dfrac{12}{48}=%s$ A \quad 1A' % sf(E / 48), '1M+1A'),
    P(2, 3, r'求兩段發熱線並聯時電源輸出的電流。', r'Find the current from the supply when the elements are in parallel.',
      r'$R=12\,\Omega$ \quad 1M\\$I=\dfrac{12}{12}=%s$ A \quad 1A' % sf(E / 12), r'$R=12\,\Omega$ \quad 1M\\$I=\dfrac{12}{12}=%s$ A \quad 1A' % sf(E / 12), '1M+1A'),
    P(1, 2, r'哪一種接法產生熱量的速率較大？', r'Which arrangement produces heat at a greater rate?',
      r'並聯（電壓相同而電流較大，$P=VI$ 較大）\quad 1A', r'Parallel (same voltage but larger current, so $P=VI$ is larger) \quad 1A', '1A')])

# SQ9（易）由電錶讀數求電阻
E, V1, Vp, I = 9.0, 4.0, 5.0, 0.50
R1 = V1 / I; Rp = Vp / I; Rx = 1 / (1 / Rp - 1 / 20)
sq(1, r'圖 1 所示的電路中，9.0 V 電池的內阻可略去不計，電錶都是理想的。V$_1$ 的讀數是 4.0 V，V$_2$ 的讀數是 5.0 V，安培計的讀數是 0.50 A。',
   r'In the circuit shown in Figure 1, the internal resistance of the 9.0 V cell is negligible and the meters are ideal. The reading of V$_1$ is 4.0 V, the reading of V$_2$ is 5.0 V and the ammeter reading is 0.50 A.',
   [P(1, 2, r'求 $R_1$ 的電阻。', r'Find the resistance of $R_1$.',
      r'$R_1=\dfrac{4.0}{0.50}=%s$ \quad 1A' % O(R1), r'$R_1=\dfrac{4.0}{0.50}=%s$ \quad 1A' % O(R1), '1A'),
    P(1, 2, r'求並聯部分的等效電阻。', r'Find the equivalent resistance of the parallel part.',
      r'$\dfrac{5.0}{0.50}=%s$ \quad 1A' % O(Rp), r'$\dfrac{5.0}{0.50}=%s$ \quad 1A' % O(Rp), '1A'),
    P(2, 3, r'求 $R_2$ 的電阻。', r'Find the resistance of $R_2$.',
      r'$\dfrac{1}{10}=\dfrac{1}{20}+\dfrac{1}{R_2}$ \quad 1M\\$R_2=%s$ \quad 1A' % O(Rx), r'$\dfrac{1}{10}=\dfrac{1}{20}+\dfrac{1}{R_2}$ \quad 1M\\$R_2=%s$ \quad 1A' % O(Rx), '1M+1A')],
   fig=circ([('R', '$R_1$'), ('par', [[R_('20')], [('R', '$R_2$')]])], cell='9.0 V', left=('A', None), vm=[('b', 0, 0, r'V$_1$'), ('b', 1, 1, r'V$_2$')]),
   cap_zh='圖 1', cap_en='Figure 1')

# SQ10（中）電橋
E = 12.0
It, Ib = E / 12, E / 12
V3, V6 = It * 3, Ib * 6
sq(2, r'圖 1 所示的電路中，12 V 電池的內阻可略去不計，伏特計是理想的。',
   r'In the circuit shown in Figure 1, the internal resistance of the 12 V cell is negligible and the voltmeter is ideal.',
   [P(2, 3, r'求流過上、下兩條支路的電流。', r'Find the current in each of the upper and lower branches.',
      r'每條支路兩端都是 12 V，電阻都是 $12\,\Omega$ \quad 1M\\兩條支路的電流都是 %s A \quad 1A' % sf(It),
      r'Each branch has 12 V across it and a resistance of $12\,\Omega$ \quad 1M\\Each branch current is %s A \quad 1A' % sf(It), '1M+1A'),
    P(2, 3, r'求 $3.0\,\Omega$ 電阻器兩端的電勢差，以及下支路左邊的 $6.0\,\Omega$ 電阻器兩端的電勢差。',
      r'Find the p.d. across the $3.0\,\Omega$ resistor and the p.d. across the left $6.0\,\Omega$ resistor in the lower branch.',
      r'$V_3=1.0\times3.0=%s$ V \quad 1A\\$V_6=1.0\times6.0=%s$ V \quad 1A' % (sf(V3), sf(V6)), r'$V_3=1.0\times3.0=%s$ V \quad 1A\\$V_6=1.0\times6.0=%s$ V \quad 1A' % (sf(V3), sf(V6)), '2A'),
    P(1, 2, r'求伏特計的讀數。', r'Find the voltmeter reading.',
      r'$6.0-3.0=%s$ V \quad 1A' % sf(V6 - V3), r'$6.0-3.0=%s$ V \quad 1A' % sf(V6 - V3), '1A'),
    P(2, 3, r'若要令伏特計的讀數變為零，應把 $9.0\,\Omega$ 電阻器換成多大的電阻器？',
      r'What resistor should replace the $9.0\,\Omega$ resistor so that the voltmeter reading becomes zero?',
      r'需要 $\dfrac{3.0}{R}=\dfrac{6.0}{6.0}$（兩支路分壓比例相同）\quad 1M\\$R=%s$ \quad 1A' % O(3.0),
      r'Need $\dfrac{3.0}{R}=\dfrac{6.0}{6.0}$ (same voltage ratio in both branches) \quad 1M\\$R=%s$ \quad 1A' % O(3.0), '1M+1A')],
   fig=circ([('par', [[R_('3.0'), ('pt', 'X'), R_('9.0')], [R_('6.0'), ('pt', 'Y', 'below'), R_('6.0')]])], cell='12 V', gap=2.0, vm=[('p', 'X', 'Y', None)]),
   cap_zh='圖 1', cap_en='Figure 1')

# SQ11（中）開關並聯電阻器
E, r1, r2, r3 = 9.0, 3.0, 6.0, 6.0
Io = E / (r1 + r2); V2o = Io * r2
Rt = r1 + par(r2, r3); Ic = E / Rt; V2c = Ic * par(r2, r3)
sq(2, r'圖 1 所示的電路中，9.0 V 電池的內阻可略去不計。開關 S 起初斷開。',
   r'In the circuit shown in Figure 1, the internal resistance of the 9.0 V cell is negligible. Switch S is initially open.',
   [P(2, 3, r'求電池輸出的電流及 $R_2$ 兩端的電勢差。', r'Find the current delivered by the cell and the p.d. across $R_2$.',
      r'$I=\dfrac{9.0}{3.0+6.0}=%s$ A \quad 1A\\$V_2=1.0\times6.0=%s$ V \quad 1A' % (sf(Io), sf(V2o)),
      r'$I=\dfrac{9.0}{3.0+6.0}=%s$ A \quad 1A\\$V_2=1.0\times6.0=%s$ V \quad 1A' % (sf(Io), sf(V2o)), '2A'),
    P(2, 3, r'現閉合 S。求電路的總電阻及電池輸出的電流。', r'S is now closed. Find the total resistance of the circuit and the current delivered by the cell.',
      r'$R=3.0+\dfrac{6.0}{2}=%s$ \quad 1A\\$I=\dfrac{9.0}{6.0}=%s$ A \quad 1A' % (O(Rt), sf(Ic)),
      r'$R=3.0+\dfrac{6.0}{2}=%s$ \quad 1A\\$I=\dfrac{9.0}{6.0}=%s$ A \quad 1A' % (O(Rt), sf(Ic)), '2A'),
    P(2, 3, r'求閉合 S 後 $R_2$ 兩端的電勢差，並解釋為何它比 (a) 的答案小。', r'Find the p.d. across $R_2$ after S is closed, and explain why it is smaller than the answer to (a).',
      r'$V_2=1.5\times3.0=%s$ V \quad 1A\\並聯部分的電阻減少（$6.0\,\Omega$ 降至 $3.0\,\Omega$），按比例分得的電壓減少（$R_1$ 分得的電壓增加）\quad 1' % sf(V2c),
      r'$V_2=1.5\times3.0=%s$ V \quad 1A\\The resistance of the parallel part falls (from $6.0\,\Omega$ to $3.0\,\Omega$), so it takes a smaller share of the voltage ($R_1$ takes more) \quad 1' % sf(V2c), '1A+1')],
   fig=circ([('R', r'$R_1=3.0\,\Omega$'), ('par', [[('R', r'$R_2=6.0\,\Omega$')], [('R', r'$R_3=6.0\,\Omega$'), ('S', 'S')]])], cell='9.0 V', ew=2.2),
   cap_zh='圖 1', cap_en='Figure 1')

# SQ12（中）燈泡加串聯電阻器
E, VL, IL = 9.0, 6.0, 0.50
RL = VL / IL; Rs = (E - VL) / IL
I2 = E / (Rs + RL / 2); V2 = I2 * RL / 2
sq(2, r'一個標有「6.0 V，0.50 A」的燈泡要接到一個 9.0 V、內阻可略去不計的電池上。為了令燈泡正常發亮，把一個電阻器 $R$ 與燈泡串聯。假設燈泡的電阻不變。',
   r'A lamp marked ‘6.0 V, 0.50 A’ is to be connected to a 9.0 V cell of negligible internal resistance. To make the lamp work normally, a resistor $R$ is connected in series with it. Assume the resistance of the lamp is constant.',
   [P(1, 2, r'求燈泡的電阻。', r'Find the resistance of the lamp.',
      r'$\dfrac{6.0}{0.50}=%s$ \quad 1A' % O(RL), r'$\dfrac{6.0}{0.50}=%s$ \quad 1A' % O(RL), '1A'),
    P(2, 3, r'求 $R$ 所需的電阻。', r'Find the required resistance of $R$.',
      r'$R$ 兩端 $=9.0-6.0=3.0$ V \quad 1M\\$R=\dfrac{3.0}{0.50}=%s$ \quad 1A' % O(Rs), r'P.d. across $R$ $=9.0-6.0=3.0$ V \quad 1M\\$R=\dfrac{3.0}{0.50}=%s$ \quad 1A' % O(Rs), '1M+1A'),
    P(3, 4, r'現把第二個相同的燈泡與第一個燈泡並聯（$R$ 不變）。透過計算，判斷兩個燈泡能否正常發亮。',
      r'A second identical lamp is now connected in parallel with the first lamp ($R$ unchanged). By calculation, decide whether the two lamps can work normally.',
      r'兩燈並聯 $=6.0\,\Omega$，總電阻 $=12\,\Omega$ \quad 1M\\燈泡兩端電壓 $=\dfrac{6.0}{12}\times9.0=%s$ V \quad 1A\\低於 6.0 V，兩個燈泡都比正常暗 \quad 1' % sf(V2),
      r'Two lamps in parallel $=6.0\,\Omega$, total resistance $=12\,\Omega$ \quad 1M\\Voltage across the lamps $=\dfrac{6.0}{12}\times9.0=%s$ V \quad 1A\\This is below 6.0 V, so both lamps are dimmer than normal \quad 1' % sf(V2), '1M+1A+1')],
   fig=circ([('L', 'L'), ('R', '$R$')], cell='9.0 V'), cap_zh='圖 1', cap_en='Figure 1')

# SQ13（中）可變電阻器
E, R, Rmax = 12.0, 6.0, 18.0
Imax, Imin = E / R, E / (R + Rmax)
sq(2, r'圖 1 中，一個 $6.0\,\Omega$ 電阻器與一個可變電阻器串聯，接到一個 12 V、內阻可略去不計的電池。可變電阻器的電阻可由 0 調至 $18\,\Omega$。電錶都是理想的。',
   r'In Figure 1, a $6.0\,\Omega$ resistor is connected in series with a variable resistor to a 12 V cell of negligible internal resistance. The resistance of the variable resistor can be adjusted from 0 to $18\,\Omega$. The meters are ideal.',
   [P(2, 3, r'求安培計讀數的最大值和最小值。', r'Find the maximum and minimum ammeter readings.',
      r'最大 $=\dfrac{12}{6.0}=%s$ A \quad 1A\\最小 $=\dfrac{12}{6.0+18}=%s$ A \quad 1A' % (sf(Imax), sf(Imin)),
      r'Maximum $=\dfrac{12}{6.0}=%s$ A \quad 1A\\Minimum $=\dfrac{12}{6.0+18}=%s$ A \quad 1A' % (sf(Imax), sf(Imin)), '2A'),
    P(2, 3, r'求伏特計讀數的範圍。', r'Find the range of the voltmeter reading.',
      r'最小 $=0.50\times6.0=%s$ V \quad 1M\\範圍：%s V 至 12 V \quad 1A' % (sf(Imin * R), sf(Imin * R)),
      r'Minimum $=0.50\times6.0=%s$ V \quad 1M\\Range: %s V to 12 V \quad 1A' % (sf(Imin * R), sf(Imin * R)), '1M+1A'),
    P(1, 2, r'解釋為何在這個電路中，伏特計的讀數不能調至零。', r'Explain why the voltmeter reading cannot be adjusted to zero in this circuit.',
      r'可變電阻器的電阻有上限，電流不能降至零，所以 $6.0\,\Omega$ 兩端總有電壓 \quad 1',
      r'The variable resistor has a maximum resistance, so the current cannot fall to zero and there is always a p.d. across $6.0\,\Omega$ \quad 1', '1')],
   fig=circ([R_('6.0'), ('VR', None)], cell='12 V', left=('A', None), vm=[('b', 0, 0, None)]), cap_zh='圖 1', cap_en='Figure 1')

# SQ14（中）有內阻
E, r = 4.5, 0.50
Rext = 2.0 + par(4, 4); I = E / (Rext + r)
sq(2, r'圖 1 所示的電路中，電池的電動勢為 4.5 V，內阻為 $0.50\,\Omega$。',
   r'In the circuit shown in Figure 1, the cell has e.m.f. 4.5 V and internal resistance $0.50\,\Omega$.',
   [P(1, 2, r'求外電路的總電阻。', r'Find the total resistance of the external circuit.',
      r'$2.0+\dfrac{4.0}{2}=%s$ \quad 1A' % O(Rext), r'$2.0+\dfrac{4.0}{2}=%s$ \quad 1A' % O(Rext), '1A'),
    P(2, 3, r'求電池輸出的電流。', r'Find the current delivered by the cell.',
      r'$I=\dfrac{4.5}{4.0+0.50}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), r'$I=\dfrac{4.5}{4.0+0.50}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), '1M+1A'),
    P(1, 2, r'求流過每個 $4.0\,\Omega$ 電阻器的電流。', r'Find the current in each $4.0\,\Omega$ resistor.',
      r'$\dfrac{1.0}{2}=%s$ A \quad 1A' % sf(I / 2), r'$\dfrac{1.0}{2}=%s$ A \quad 1A' % sf(I / 2), '1A'),
    P(1, 2, r'求電池的端電壓。', r'Find the terminal voltage of the cell.',
      r'$V=1.0\times4.0=%s$ V（或 $4.5-1.0\times0.50$）\quad 1A' % sf(I * Rext), r'$V=1.0\times4.0=%s$ V (or $4.5-1.0\times0.50$) \quad 1A' % sf(I * Rext), '1A')],
   fig=circ([R_('2.0'), ('par', [[R_('4.0')], [R_('4.0')]])], cell=r'4.5 V, $0.50\,\Omega$'), cap_zh='圖 1', cap_en='Figure 1')

# SQ15（中）五個電阻器
E = 12.0
Rp = par(2 + 4, 3); Rt = 6 + Rp; I = E / Rt; Vp = I * Rp; Iu = Vp / 6
sq(2, r'圖 1 所示的電路中，12 V 電池的內阻可略去不計。',
   r'In the circuit shown in Figure 1, the internal resistance of the 12 V cell is negligible.',
   [P(2, 3, r'求電路的總電阻。', r'Find the total resistance of the circuit.',
      r'並聯部分 $=\dfrac{6.0\times3.0}{6.0+3.0}=2.0\,\Omega$ \quad 1M\\總電阻 $=6.0+2.0=%s$ \quad 1A' % O(Rt),
      r'Parallel part $=\dfrac{6.0\times3.0}{6.0+3.0}=2.0\,\Omega$ \quad 1M\\Total $=6.0+2.0=%s$ \quad 1A' % O(Rt), '1M+1A'),
    P(1, 2, r'求電池輸出的電流。', r'Find the current delivered by the cell.',
      r'$I=\dfrac{12}{8.0}=%s$ A \quad 1A' % sf(I), r'$I=\dfrac{12}{8.0}=%s$ A \quad 1A' % sf(I), '1A'),
    P(2, 3, r'求流過 $4.0\,\Omega$ 電阻器的電流。', r'Find the current in the $4.0\,\Omega$ resistor.',
      r'並聯部分電壓 $=1.5\times2.0=3.0$ V \quad 1M\\$I=\dfrac{3.0}{2.0+4.0}=%s$ A \quad 1A' % sf(Iu),
      r'Voltage across the parallel part $=1.5\times2.0=3.0$ V \quad 1M\\$I=\dfrac{3.0}{2.0+4.0}=%s$ A \quad 1A' % sf(Iu), '1M+1A'),
    P(1, 2, r'求 $4.0\,\Omega$ 電阻器兩端的電勢差。', r'Find the p.d. across the $4.0\,\Omega$ resistor.',
      r'$0.50\times4.0=%s$ V \quad 1A' % sf(Iu * 4), r'$0.50\times4.0=%s$ V \quad 1A' % sf(Iu * 4), '1A')],
   fig=circ([R_('6.0'), ('par', [[R_('2.0'), R_('4.0')], [R_('3.0')]])], cell='12 V'), cap_zh='圖 1', cap_en='Figure 1')

# SQ16（中）由伏特計讀數求 R
E, VR = 12.0, 4.0
Rp = par(6, 12); Vp = E - VR; I = Vp / Rp; Rx = VR / I
sq(2, r'圖 1 所示的電路中，12 V 電池的內阻可略去不計，伏特計是理想的。伏特計的讀數是 4.0 V。',
   r'In the circuit shown in Figure 1, the internal resistance of the 12 V cell is negligible and the voltmeter is ideal. The voltmeter reading is 4.0 V.',
   [P(1, 2, r'求並聯部分兩端的電勢差。', r'Find the p.d. across the parallel part.',
      r'$12-4.0=%s$ V \quad 1A' % sf(Vp), r'$12-4.0=%s$ V \quad 1A' % sf(Vp), '1A'),
    P(2, 3, r'求電池輸出的電流。', r'Find the current delivered by the cell.',
      r'並聯部分 $=\dfrac{6.0\times12}{18}=4.0\,\Omega$ \quad 1M\\$I=\dfrac{8.0}{4.0}=%s$ A \quad 1A' % sf(I),
      r'Parallel part $=\dfrac{6.0\times12}{18}=4.0\,\Omega$ \quad 1M\\$I=\dfrac{8.0}{4.0}=%s$ A \quad 1A' % sf(I), '1M+1A'),
    P(1, 2, r'求 $R$ 的電阻。', r'Find the resistance of $R$.',
      r'$R=\dfrac{4.0}{2.0}=%s$ \quad 1A' % O(Rx), r'$R=\dfrac{4.0}{2.0}=%s$ \quad 1A' % O(Rx), '1A'),
    P(1, 2, r'求 $12\,\Omega$ 電阻器消耗的功率。', r'Find the power dissipated in the $12\,\Omega$ resistor.',
      r'$P=\dfrac{8.0^2}{12}=%s$ W \quad 1A' % sf(Vp ** 2 / 12), r'$P=\dfrac{8.0^2}{12}=%s$ W \quad 1A' % sf(Vp ** 2 / 12), '1A')],
   fig=circ([('R', '$R$'), ('par', [[R_('6.0')], [R_('12')]])], cell='12 V', vm=[('b', 0, 0, None)]), cap_zh='圖 1', cap_en='Figure 1')

# SQ17（中）三個相同燈泡
E, RL = 9.0, 6.0
Rt = RL + RL / 2; I = E / Rt
sq(2, r'圖 1 中，三個相同的燈泡 X、Y 和 Z 接到一個 9.0 V、內阻可略去不計的電池。每個燈泡的電阻是 $6.0\,\Omega$，可假設不變。',
   r'In Figure 1, three identical lamps X, Y and Z are connected to a 9.0 V cell of negligible internal resistance. Each lamp has a resistance of $6.0\,\Omega$, which may be assumed constant.',
   [P(2, 3, r'求流過 X 和流過 Y 的電流。', r'Find the currents in X and in Y.',
      r'總電阻 $=6.0+3.0=9.0\,\Omega$，$I_X=%s$ A \quad 1A\\$I_Y=\dfrac{1.0}{2}=%s$ A \quad 1A' % (sf(I), sf(I / 2)),
      r'Total resistance $=6.0+3.0=9.0\,\Omega$, $I_X=%s$ A \quad 1A\\$I_Y=\dfrac{1.0}{2}=%s$ A \quad 1A' % (sf(I), sf(I / 2)), '2A'),
    P(1, 2, r'求 X 和 Y 兩端的電勢差。', r'Find the p.d.s across X and across Y.',
      r'$V_X=%s$ V，$V_Y=%s$ V \quad 1A' % (sf(I * RL), sf(I / 2 * RL)), r'$V_X=%s$ V, $V_Y=%s$ V \quad 1A' % (sf(I * RL), sf(I / 2 * RL)), '1A'),
    P(2, 3, r'哪一個燈泡最亮？試加以解釋。', r'Which lamp is the brightest? Explain.',
      r'X \quad 1A\\X 的電流及電壓都是 Y（或 Z）的兩倍，功率 $P=VI$ 是四倍 \quad 1',
      r'X \quad 1A\\X has twice the current and twice the voltage of Y (or Z), so its power $P=VI$ is four times as large \quad 1', '1A+1')],
   fig=circ([('L', 'X'), ('par', [[('L', 'Y')], [('L', 'Z')]])], cell='9.0 V'), cap_zh='圖 1', cap_en='Figure 1')

# SQ18（中）由電錶讀數逆推電阻
E, It, I3 = 6.0, 1.5, 0.50
Vp = I3 * 6.0; I2 = It - I3; R2 = Vp / I2; R1 = (E - Vp) / It
sq(2, r'圖 1 所示的電路中，6.0 V 電池的內阻可略去不計，安培計都是理想的。A 的讀數是 1.5 A，A$_1$ 的讀數是 0.50 A。',
   r'In the circuit shown in Figure 1, the internal resistance of the 6.0 V cell is negligible and the ammeters are ideal. The reading of A is 1.5 A and the reading of A$_1$ is 0.50 A.',
   [P(1, 2, r'求 $6.0\,\Omega$ 電阻器兩端的電勢差。', r'Find the p.d. across the $6.0\,\Omega$ resistor.',
      r'$0.50\times6.0=%s$ V \quad 1A' % sf(Vp), r'$0.50\times6.0=%s$ V \quad 1A' % sf(Vp), '1A'),
    P(2, 3, r'求 $R_2$ 的電阻。', r'Find the resistance of $R_2$.',
      r'$I_2=1.5-0.50=1.0$ A \quad 1M\\$R_2=\dfrac{3.0}{1.0}=%s$ \quad 1A' % O(R2), r'$I_2=1.5-0.50=1.0$ A \quad 1M\\$R_2=\dfrac{3.0}{1.0}=%s$ \quad 1A' % O(R2), '1M+1A'),
    P(2, 3, r'求 $R_1$ 的電阻。', r'Find the resistance of $R_1$.',
      r'$R_1$ 兩端 $=6.0-3.0=3.0$ V \quad 1M\\$R_1=\dfrac{3.0}{1.5}=%s$ \quad 1A' % O(R1), r'P.d. across $R_1$ $=6.0-3.0=3.0$ V \quad 1M\\$R_1=\dfrac{3.0}{1.5}=%s$ \quad 1A' % O(R1), '1M+1A')],
   fig=circ([('R', '$R_1$'), ('par', [[('R', '$R_2$')], [R_('6.0'), ('A', r'A$_1$')]])], cell='6.0 V', left=('A', 'A')), cap_zh='圖 1', cap_en='Figure 1')

# SQ19（中）設計電阻組合（無圖）
E = 4.5
sq(2, r'一名學生有三個相同的電阻器，每個電阻為 $6.0\,\Omega$。',
   r'A student has three identical resistors, each of resistance $6.0\,\Omega$.',
   [P(2, 3, r'描述怎樣把三個電阻器全部連接起來，得到 $4.0\,\Omega$ 的等效電阻，並以計算支持。',
      r'Describe how to connect all three resistors to give an equivalent resistance of $4.0\,\Omega$. Support your answer with a calculation.',
      r'兩個串聯（$12\,\Omega$），再與第三個並聯 \quad 1\\$\dfrac{12\times6.0}{12+6.0}=4.0\,\Omega$ \quad 1',
      r'Two in series ($12\,\Omega$), then in parallel with the third \quad 1\\$\dfrac{12\times6.0}{12+6.0}=4.0\,\Omega$ \quad 1', '1+1'),
    P(2, 3, r'描述怎樣把三個電阻器全部連接起來，得到 $9.0\,\Omega$ 的等效電阻，並以計算支持。',
      r'Describe how to connect all three resistors to give an equivalent resistance of $9.0\,\Omega$. Support your answer with a calculation.',
      r'兩個並聯（$3.0\,\Omega$），再與第三個串聯 \quad 1\\$3.0+6.0=9.0\,\Omega$ \quad 1',
      r'Two in parallel ($3.0\,\Omega$), then in series with the third \quad 1\\$3.0+6.0=9.0\,\Omega$ \quad 1', '1+1'),
    P(2, 3, r'把 (b) 的組合接到一個 4.5 V、內阻可略去不計的電池。求流過每個電阻器的電流。',
      r'The combination in (b) is connected to a 4.5 V cell of negligible internal resistance. Find the current in each resistor.',
      r'總電流 $=\dfrac{4.5}{9.0}=%s$ A（流過串聯的電阻器）\quad 1A\\並聯的兩個電阻器各 %s A \quad 1A' % (sf(E / 9), sf(E / 18)),
      r'Total current $=\dfrac{4.5}{9.0}=%s$ A (in the series resistor) \quad 1A\\Each of the two parallel resistors carries %s A \quad 1A' % (sf(E / 9), sf(E / 18)), '2A')])

# SQ20（中）座椅發熱的三個檔位
E, X, Y = 12.0, 3.0, 6.0
Is, Ix, Ip = E / (X + Y), E / X, E / par(X, Y)
sq(2, r'一張汽車座椅的發熱裝置有兩個發熱元件 X（$3.0\,\Omega$）和 Y（$6.0\,\Omega$），接到 12 V、內阻可略去不計的汽車電池。旋鈕有三個檔位：「低」— X 和 Y 串聯；「中」— 只有 X；「高」— X 和 Y 並聯。假設元件的電阻不變。',
   r'The heating unit of a car seat has two heating elements X ($3.0\,\Omega$) and Y ($6.0\,\Omega$) connected to the 12 V car battery of negligible internal resistance. A knob has three settings: ‘low’ — X and Y in series; ‘medium’ — X only; ‘high’ — X and Y in parallel. Assume the resistance of the elements is constant.',
   [P(3, 4, r'求在每個檔位時電池輸出的電流。', r'Find the current delivered by the battery at each setting.',
      r'低：$\dfrac{12}{9.0}=%s$ A \quad 1A\\中：$\dfrac{12}{3.0}=%s$ A \quad 1A\\高：$\dfrac{12}{2.0}=%s$ A \quad 1A' % (sf(Is), sf(Ix), sf(Ip)),
      r'Low: $\dfrac{12}{9.0}=%s$ A \quad 1A\\Medium: $\dfrac{12}{3.0}=%s$ A \quad 1A\\High: $\dfrac{12}{2.0}=%s$ A \quad 1A' % (sf(Is), sf(Ix), sf(Ip)), '3A'),
    P(2, 3, r'解釋為何「高」檔產生熱量的速率最大。', r'Explain why the ‘high’ setting produces heat at the greatest rate.',
      r'電池電壓不變，並聯時總電阻最小 \quad 1\\電流最大，總功率 $P=VI$ 最大 \quad 1',
      r'The battery voltage is fixed and the total resistance is smallest in parallel \quad 1\\So the current and hence the total power $P=VI$ are greatest \quad 1', '1+1')])

# SQ21（中）串聯分壓鏈及接上負載
E, R = 12.0, 2.0
VAC = E * 2 / 4; VBE = E * 3 / 4
Rbc = par(R, 4.0); Vbc = E * Rbc / (3 * R + Rbc)
sq(2, r'圖 1 中，四個 $2.0\,\mathrm{k}\Omega$ 電阻器串聯，接到一個 12 V、內阻可略去不計的電池。A、B、C、D 和 E 是電路中的點。',
   r'In Figure 1, four $2.0\,\mathrm{k}\Omega$ resistors are connected in series to a 12 V cell of negligible internal resistance. A, B, C, D and E are points in the circuit.',
   [P(1, 2, r'求 A 和 C 之間的電勢差。', r'Find the p.d. between A and C.',
      r'$\dfrac{2}{4}\times12=%s$ V \quad 1A' % sf(VAC), r'$\dfrac{2}{4}\times12=%s$ V \quad 1A' % sf(VAC), '1A'),
    P(1, 2, r'把一個理想的伏特計接在 B 和 E 之間。寫出它的讀數。', r'An ideal voltmeter is connected between B and E. Write down its reading.',
      r'$\dfrac{3}{4}\times12=%s$ V \quad 1A' % sf(VBE), r'$\dfrac{3}{4}\times12=%s$ V \quad 1A' % sf(VBE), '1A'),
    P(3, 4, r'移走伏特計後，把一個 $4.0\,\mathrm{k}\Omega$ 電阻器接在 B 和 C 之間。求 B 和 C 之間新的電勢差。',
      r'The voltmeter is removed and a $4.0\,\mathrm{k}\Omega$ resistor is connected between B and C. Find the new p.d. between B and C.',
      r'BC 之間 $=\dfrac{2.0\times4.0}{2.0+4.0}=%s\,\mathrm{k}\Omega$ \quad 1M\\總電阻 $=6.0+1.33=7.33\,\mathrm{k}\Omega$ \quad 1M\\$V_{BC}=\dfrac{1.33}{7.33}\times12=%s$ V \quad 1A' % (sf(Rbc, 3), sf(Vbc)),
      r'Between B and C: $\dfrac{2.0\times4.0}{2.0+4.0}=%s\,\mathrm{k}\Omega$ \quad 1M\\Total $=6.0+1.33=7.33\,\mathrm{k}\Omega$ \quad 1M\\$V_{BC}=\dfrac{1.33}{7.33}\times12=%s$ V \quad 1A' % (sf(Rbc, 3), sf(Vbc)), '1M+1M+1A')],
   fig=circ([('pt', 'A'), ('R', r'$2.0\,\mathrm{k}\Omega$'), ('pt', 'B'), ('R', r'$2.0\,\mathrm{k}\Omega$'), ('pt', 'C'), ('R', r'$2.0\,\mathrm{k}\Omega$'), ('pt', 'D'), ('R', r'$2.0\,\mathrm{k}\Omega$'), ('pt', 'E')], cell='12 V', ew=2.2),
   cap_zh='圖 1', cap_en='Figure 1')

# SQ22（中）分流比
It = 3.0
V = It * par(2, 3, 6)
sq(2, r'電阻分別為 $2.0\,\Omega$、$3.0\,\Omega$ 和 $6.0\,\Omega$ 的三個電阻器並聯，如圖 1 所示。流入 P 點的總電流是 3.0 A。',
   r'Three resistors of resistances $2.0\,\Omega$, $3.0\,\Omega$ and $6.0\,\Omega$ are connected in parallel as shown in Figure 1. The total current entering point P is 3.0 A.',
   [P(2, 3, r'求三個電阻器中電流的比。', r'Find the ratio of the currents in the three resistors.',
      r'電壓相同，$I\propto\dfrac{1}{R}$ \quad 1M\\$I_2:I_3:I_6=\dfrac{1}{2}:\dfrac{1}{3}:\dfrac{1}{6}=3:2:1$ \quad 1A',
      r'Same voltage, so $I\propto\dfrac{1}{R}$ \quad 1M\\$I_2:I_3:I_6=\dfrac{1}{2}:\dfrac{1}{3}:\dfrac{1}{6}=3:2:1$ \quad 1A', '1M+1A'),
    P(2, 3, r'求流過每個電阻器的電流。', r'Find the current in each resistor.',
      r'$I_2=\dfrac{3}{6}\times3.0=%s$ A \quad 1A\\$I_3=%s$ A，$I_6=%s$ A \quad 1A' % (sf(V / 2), sf(V / 3), sf(V / 6)),
      r'$I_2=\dfrac{3}{6}\times3.0=%s$ A \quad 1A\\$I_3=%s$ A, $I_6=%s$ A \quad 1A' % (sf(V / 2), sf(V / 3), sf(V / 6)), '2A'),
    P(1, 2, r'求 P 和 Q 之間的電勢差。', r'Find the p.d. between P and Q.',
      r'$V=1.5\times2.0=%s$ V \quad 1A' % sf(V), r'$V=1.5\times2.0=%s$ V \quad 1A' % sf(V), '1A')],
   fig=PIC + r'\draw (-0.6,0) node[left]{P} to[short,o-] (0,0);\draw (0,1.4) -- (0,-1.4);\draw (4,1.4) -- (4,-1.4);'
   r'\draw (0,1.4) to[R,l=$2.0\,\Omega$] (4,1.4);\draw (0,0) to[R,l=$3.0\,\Omega$] (4,0);\draw (0,-1.4) to[R,l_=$6.0\,\Omega$] (4,-1.4);'
   r'\draw (4,0) to[short,-o] (4.6,0) node[right]{Q};\fill (0,0) circle (1.5pt) (4,0) circle (1.5pt);'
   r'\draw[-{Stealth[length=2.2mm]}] (-1.25,0.35) -- (-0.55,0.35) node[midway,above]{3.0 A};' + END,
   cap_zh='圖 1', cap_en='Figure 1')

# SQ23（中）內阻與開關
E, r, R = 6.0, 1.0, 5.0
Io = E / (R + r); Ic = E / (R / 2 + r)
sq(2, r'圖 1 中，一個電動勢為 6.0 V、內阻為 $1.0\,\Omega$ 的電池接到兩個 $5.0\,\Omega$ 電阻器 $R_1$ 和 $R_2$。開關 S 起初斷開。',
   r'In Figure 1, a cell of e.m.f. 6.0 V and internal resistance $1.0\,\Omega$ is connected to two $5.0\,\Omega$ resistors $R_1$ and $R_2$. Switch S is initially open.',
   [P(1, 2, r'求電池輸出的電流。', r'Find the current delivered by the cell.',
      r'$I=\dfrac{6.0}{5.0+1.0}=%s$ A \quad 1A' % sf(Io), r'$I=\dfrac{6.0}{5.0+1.0}=%s$ A \quad 1A' % sf(Io), '1A'),
    P(2, 3, r'現閉合 S。求電池輸出的電流。', r'S is now closed. Find the current delivered by the cell.',
      r'外電阻 $=2.5\,\Omega$ \quad 1M\\$I=\dfrac{6.0}{2.5+1.0}=%s$ A \quad 1A' % sf(Ic, 3), r'External resistance $=2.5\,\Omega$ \quad 1M\\$I=\dfrac{6.0}{2.5+1.0}=%s$ A \quad 1A' % sf(Ic, 3), '1M+1A'),
    P(3, 4, r'求 S 斷開和閉合時 $R_1$ 兩端的電勢差，並解釋為何閉合 S 後它會下降。', r'Find the p.d. across $R_1$ when S is open and when S is closed, and explain why it falls when S is closed.',
      r'斷開：$1.0\times5.0=%s$ V \quad 1A\\閉合：$%s\times2.5=%s$ V \quad 1A\\閉合後電流增加，內阻兩端的電壓（$Ir$）增加，所以外電路分得的電壓減少 \quad 1' % (sf(Io * R), sf(Ic, 3), sf(Ic * R / 2, 3)),
      r'Open: $1.0\times5.0=%s$ V \quad 1A\\Closed: $%s\times2.5=%s$ V \quad 1A\\The current increases, so the voltage across the internal resistance ($Ir$) increases and less is left for the external circuit \quad 1' % (sf(Io * R), sf(Ic, 3), sf(Ic * R / 2, 3)), '2A+1')],
   fig=circ([('par', [[('R', '$R_1$')], [('R', '$R_2$'), ('S', 'S')]])], cell=r'6.0 V, $1.0\,\Omega$'), cap_zh='圖 1', cap_en='Figure 1')

# SQ24（中）儀錶板燈與調光電阻器
E, RL, R = 12.0, 24.0, 12.0
I0 = E / RL
Rt = R + RL / 2; I = E / Rt; VL = I * RL / 2
sq(2, r'圖 1 所示為一輛汽車儀錶板燈的電路。兩個相同的燈泡 L$_1$ 和 L$_2$ 並聯，再與一個調光用的可變電阻器 $R$ 串聯，接到 12 V、內阻可略去不計的汽車電池。每個燈泡的電阻是 $24\,\Omega$，可假設不變。',
   r'Figure 1 shows the circuit of the dashboard lamps of a car. Two identical lamps L$_1$ and L$_2$ are connected in parallel and then in series with a dimming variable resistor $R$ to the 12 V car battery of negligible internal resistance. Each lamp has a resistance of $24\,\Omega$, which may be assumed constant.',
   [P(1, 2, r'$R$ 調至 0 時，求流過每個燈泡的電流。', r'When $R$ is set to 0, find the current in each lamp.',
      r'$\dfrac{12}{24}=%s$ A \quad 1A' % sf(I0), r'$\dfrac{12}{24}=%s$ A \quad 1A' % sf(I0), '1A'),
    P(3, 4, r'$R$ 調至 $12\,\Omega$ 時，求電池輸出的電流及燈泡兩端的電勢差。', r'When $R$ is set to $12\,\Omega$, find the current delivered by the battery and the p.d. across the lamps.',
      r'總電阻 $=12+12=24\,\Omega$ \quad 1M\\$I=\dfrac{12}{24}=%s$ A \quad 1A\\$V=0.50\times12=%s$ V \quad 1A' % (sf(I), sf(VL)),
      r'Total resistance $=12+12=24\,\Omega$ \quad 1M\\$I=\dfrac{12}{24}=%s$ A \quad 1A\\$V=0.50\times12=%s$ V \quad 1A' % (sf(I), sf(VL)), '1M+2A'),
    P(1, 2, r'解釋為何增加 $R$ 的電阻會令燈泡變暗。', r'Explain why increasing the resistance of $R$ makes the lamps dimmer.',
      r'總電阻增加，電流減少（$R$ 分得較多電壓），燈泡兩端的電壓及電流減少，功率減少 \quad 1',
      r'The total resistance increases and the current falls ($R$ takes a larger share of the voltage), so the voltage across and current in the lamps fall and their power decreases \quad 1', '1')],
   fig=circ([('VR', '$R$'), ('par', [[('L', r'L$_1$')], [('L', r'L$_2$')]])], cell='12 V'), cap_zh='圖 1', cap_en='Figure 1')

# SQ25（難）由功率逆推
E, r1, P6 = 12.0, 2.0, 6.0
Vp = math.sqrt(P6 * 6); I = (E - Vp) / r1; IR = I - Vp / 6; Rx = Vp / IR
sq(3, r'圖 1 所示的電路中，12 V 電池的內阻可略去不計。$6.0\,\Omega$ 電阻器消耗的功率是 6.0 W。',
   r'In the circuit shown in Figure 1, the internal resistance of the 12 V cell is negligible. The power dissipated in the $6.0\,\Omega$ resistor is 6.0 W.',
   [P(1, 2, r'求 $6.0\,\Omega$ 電阻器兩端的電勢差。', r'Find the p.d. across the $6.0\,\Omega$ resistor.',
      r'$V=\sqrt{PR}=\sqrt{6.0\times6.0}=%s$ V \quad 1A' % sf(Vp), r'$V=\sqrt{PR}=\sqrt{6.0\times6.0}=%s$ V \quad 1A' % sf(Vp), '1A'),
    P(2, 3, r'求電池輸出的電流。', r'Find the current delivered by the cell.',
      r'$2.0\,\Omega$ 兩端 $=12-6.0=6.0$ V \quad 1M\\$I=\dfrac{6.0}{2.0}=%s$ A \quad 1A' % sf(I), r'P.d. across $2.0\,\Omega$ $=12-6.0=6.0$ V \quad 1M\\$I=\dfrac{6.0}{2.0}=%s$ A \quad 1A' % sf(I), '1M+1A'),
    P(2, 3, r'求 $R$ 的電阻。', r'Find the resistance of $R$.',
      r'$I_R=3.0-\dfrac{6.0}{6.0}=2.0$ A \quad 1M\\$R=\dfrac{6.0}{2.0}=%s$ \quad 1A' % O(Rx), r'$I_R=3.0-\dfrac{6.0}{6.0}=2.0$ A \quad 1M\\$R=\dfrac{6.0}{2.0}=%s$ \quad 1A' % O(Rx), '1M+1A'),
    P(1, 2, r'求電池輸出的總功率。', r'Find the total power output of the cell.',
      r'$P=12\times3.0=%s$ W \quad 1A' % sf(E * I), r'$P=12\times3.0=%s$ W \quad 1A' % sf(E * I), '1A')],
   fig=circ([R_('2.0'), ('par', [[('R', '$R$')], [R_('6.0')]])], cell='12 V'), cap_zh='圖 1', cap_en='Figure 1')

# SQ26（難）開關短路串聯電阻器
E, R = 12.0, 4.0
Io = E / (R + R / 2); V2o = Io * R / 2
Ic = E / (R / 2); I2c = E / R
sq(3, r'圖 1 中，三個 $4.0\,\Omega$ 電阻器 $R_1$、$R_2$ 和 $R_3$ 接到一個 12 V、內阻可略去不計的電池。開關 S 接在 $R_1$ 的兩端，起初斷開。',
   r'In Figure 1, three $4.0\,\Omega$ resistors $R_1$, $R_2$ and $R_3$ are connected to a 12 V cell of negligible internal resistance. Switch S is connected across $R_1$ and is initially open.',
   [P(2, 3, r'求電池輸出的電流及流過 $R_2$ 的電流。', r'Find the current delivered by the cell and the current in $R_2$.',
      r'總電阻 $=4.0+2.0=6.0\,\Omega$，$I=%s$ A \quad 1A\\$I_2=\dfrac{2.0}{2}=%s$ A \quad 1A' % (sf(Io), sf(Io / 2)),
      r'Total resistance $=4.0+2.0=6.0\,\Omega$, $I=%s$ A \quad 1A\\$I_2=\dfrac{2.0}{2}=%s$ A \quad 1A' % (sf(Io), sf(Io / 2)), '2A'),
    P(2, 3, r'現閉合 S。求電池輸出的電流及流過 $R_2$ 的電流。', r'S is now closed. Find the current delivered by the cell and the current in $R_2$.',
      r'$R_1$ 被短路，總電阻 $=2.0\,\Omega$，$I=%s$ A \quad 1A\\$I_2=\dfrac{12}{4.0}=%s$ A \quad 1A' % (sf(Ic), sf(I2c)),
      r'$R_1$ is short-circuited; total resistance $=2.0\,\Omega$, $I=%s$ A \quad 1A\\$I_2=\dfrac{12}{4.0}=%s$ A \quad 1A' % (sf(Ic), sf(I2c)), '2A'),
    P(2, 3, r'解釋為何閉合 S 後流過 $R_2$ 的電流增加。', r'Explain why the current in $R_2$ increases when S is closed.',
      r'S 的電阻可略，電流經 S 繞過 $R_1$，$R_1$ 兩端的電壓變為零 \quad 1\\$R_2$ 兩端的電壓由 %s V 增至 12 V，所以電流增加 \quad 1' % sf(V2o),
      r'S has negligible resistance, so the current bypasses $R_1$ and the p.d. across $R_1$ becomes zero \quad 1\\The p.d. across $R_2$ rises from %s V to 12 V, so its current increases \quad 1' % sf(V2o), '1+1')],
   fig=circ([('par', [[('R', '$R_1$')], [('S', 'S')]]), ('par', [[('R', '$R_2$')], [('R', '$R_3$')]])], cell='12 V'), cap_zh='圖 1', cap_en='Figure 1')

# SQ27（難）燈泡並聯電阻器再串聯電阻器
E, VL, IL, R2 = 9.0, 3.0, 0.25, 24.0
RL = VL / IL; I2 = VL / R2; It = IL + I2; R1 = (E - VL) / It; Rs = (E - VL) / IL
sq(3, r'一個標有「3.0 V，0.25 A」的燈泡 L 與一個 $24\,\Omega$ 電阻器 $R_2$ 並聯，再與電阻器 $R_1$ 串聯，接到一個 9.0 V、內阻可略去不計的電池，如圖 1 所示。L 正常發亮。',
   r'A lamp L marked ‘3.0 V, 0.25 A’ is connected in parallel with a $24\,\Omega$ resistor $R_2$, and then in series with a resistor $R_1$ to a 9.0 V cell of negligible internal resistance, as shown in Figure 1. L works normally.',
   [P(1, 2, r'求流過 $R_2$ 的電流。', r'Find the current in $R_2$.',
      r'$I_2=\dfrac{3.0}{24}=%s$ A \quad 1A' % sf(I2, 3), r'$I_2=\dfrac{3.0}{24}=%s$ A \quad 1A' % sf(I2, 3), '1A'),
    P(3, 4, r'求 $R_1$ 的電阻。', r'Find the resistance of $R_1$.',
      r'總電流 $=0.25+0.125=0.375$ A \quad 1M\\$R_1$ 兩端 $=9.0-3.0=6.0$ V \quad 1M\\$R_1=\dfrac{6.0}{0.375}=%s$ \quad 1A' % O(R1),
      r'Total current $=0.25+0.125=0.375$ A \quad 1M\\P.d. across $R_1$ $=9.0-3.0=6.0$ V \quad 1M\\$R_1=\dfrac{6.0}{0.375}=%s$ \quad 1A' % O(R1), '2M+1A'),
    P(2, 3, r'另一個設計只用一個與 L 串聯的電阻器。求所需電阻，並指出圖 1 的設計的一個缺點。',
      r'Another design uses only one resistor in series with L. Find the resistance needed, and state one disadvantage of the design in Figure 1.',
      r'$R=\dfrac{6.0}{0.25}=%s$ \quad 1A\\圖 1 的設計電池輸出的電流較大（0.375 A 對 0.25 A），浪費較多電能，電池較快耗盡 \quad 1' % O(Rs),
      r'$R=\dfrac{6.0}{0.25}=%s$ \quad 1A\\The design in Figure 1 draws a larger current from the cell (0.375 A vs 0.25 A), wasting more energy so the cell runs down faster \quad 1' % O(Rs), '1A+1')],
   fig=circ([('R', '$R_1$'), ('par', [[('L', 'L')], [('R', r'$R_2=24\,\Omega$')]])], cell='9.0 V', ew=2.2), cap_zh='圖 1', cap_en='Figure 1')

# SQ28（難）符號題
sq(3, r'圖 1 中，電阻分別為 $R$、$R$ 和 $2R$ 的三個電阻器 X、Y 和 Z 接到一個電壓為 $V$、內阻可略去不計的電池。',
   r'In Figure 1, three resistors X, Y and Z of resistances $R$, $R$ and $2R$ are connected to a cell of voltage $V$ and negligible internal resistance.',
   [P(2, 3, r'以 $R$ 表示電路的總電阻。', r'Express the total resistance of the circuit in terms of $R$.',
      r'Y 和 Z 並聯 $=\dfrac{R\times2R}{3R}=\dfrac{2R}{3}$ \quad 1M\\總電阻 $=R+\dfrac{2R}{3}=\dfrac{5R}{3}$ \quad 1A',
      r'Y and Z in parallel $=\dfrac{R\times2R}{3R}=\dfrac{2R}{3}$ \quad 1M\\Total $=R+\dfrac{2R}{3}=\dfrac{5R}{3}$ \quad 1A', '1M+1A'),
    P(2, 3, r'以 $V$ 和 $R$ 表示流過 Y 的電流。', r'Express the current in Y in terms of $V$ and $R$.',
      r'並聯部分電壓 $=\dfrac{2R/3}{5R/3}V=\dfrac{2V}{5}$ \quad 1M\\$I_Y=\dfrac{2V}{5R}$ \quad 1A',
      r'Voltage across the parallel part $=\dfrac{2R/3}{5R/3}V=\dfrac{2V}{5}$ \quad 1M\\$I_Y=\dfrac{2V}{5R}$ \quad 1A', '1M+1A'),
    P(2, 3, r'求 X 消耗的功率與 Y 消耗的功率之比。', r'Find the ratio of the power dissipated in X to that in Y.',
      r'$V_X=\dfrac{3V}{5}$，$V_Y=\dfrac{2V}{5}$，兩者電阻相同 \quad 1M\\$P_X:P_Y=V_X^2:V_Y^2=9:4$ \quad 1A',
      r'$V_X=\dfrac{3V}{5}$, $V_Y=\dfrac{2V}{5}$, same resistance \quad 1M\\$P_X:P_Y=V_X^2:V_Y^2=9:4$ \quad 1A', '1M+1A')],
   fig=circ([('R', r'X, $R$'), ('par', [[('R', r'Y, $R$')], [('R', r'Z, $2R$')]])], cell='$V$'), cap_zh='圖 1', cap_en='Figure 1')

# SQ29（難）兩次讀數求兩個未知電阻
E, I1, I2 = 12.0, 0.80, 1.2
Rt1, Rt2 = E / I1, E / I2
# R1 + R2 = 15；R1 + 10R2/(10+R2) = 10 → R2^2 - 5R2 - 50 = 0
R2 = (5 + math.sqrt(25 + 200)) / 2; R1 = Rt1 - R2
assert abs(R1 + par(10, R2) - Rt2) < 1e-9
V2n = I2 * par(10, R2)
sq(3, r'在圖 1 的電路中，電阻器 $R_1$ 和 $R_2$ 串聯，接到一個 12 V、內阻可略去不計的電池。安培計是理想的，讀數是 0.80 A。其後把一個 $10\,\Omega$ 電阻器與 $R_2$ 並聯，安培計的讀數變為 1.2 A。',
   r'In the circuit in Figure 1, resistors $R_1$ and $R_2$ are connected in series to a 12 V cell of negligible internal resistance. The ammeter is ideal and reads 0.80 A. A $10\,\Omega$ resistor is then connected in parallel with $R_2$ and the ammeter reading becomes 1.2 A.',
   [P(2, 3, r'求兩種情況下電路的總電阻。', r'Find the total resistance of the circuit in each case.',
      r'起初：$\dfrac{12}{0.80}=%s$ \quad 1A\\接上 $10\,\Omega$ 後：$\dfrac{12}{1.2}=%s$ \quad 1A' % (O(Rt1), O(Rt2)),
      r'Initially: $\dfrac{12}{0.80}=%s$ \quad 1A\\With $10\,\Omega$ added: $\dfrac{12}{1.2}=%s$ \quad 1A' % (O(Rt1), O(Rt2)), '2A'),
    P(3, 5, r'證明 $R_2=10\,\Omega$，並求 $R_1$。', r'Show that $R_2=10\,\Omega$ and find $R_1$.',
      r'$R_1+R_2=15$，$R_1+\dfrac{10R_2}{10+R_2}=10$ \quad 1M\\相減：$R_2-\dfrac{10R_2}{10+R_2}=5$，即 $\dfrac{R_2^2}{10+R_2}=5$；代入 $R_2=10$：$\dfrac{100}{20}=5$，符合 \quad 1M\\$R_1=15-10=%s$ \quad 1A' % O(R1),
      r'$R_1+R_2=15$ and $R_1+\dfrac{10R_2}{10+R_2}=10$ \quad 1M\\Subtracting: $R_2-\dfrac{10R_2}{10+R_2}=5$, i.e. $\dfrac{R_2^2}{10+R_2}=5$; with $R_2=10$: $\dfrac{100}{20}=5$, which is satisfied \quad 1M\\$R_1=15-10=%s$ \quad 1A' % O(R1), '2M+1A'),
    P(1, 2, r'求接上 $10\,\Omega$ 電阻器後 $R_2$ 兩端的電勢差。', r'Find the p.d. across $R_2$ after the $10\,\Omega$ resistor is added.',
      r'$1.2\times5.0=%s$ V \quad 1A' % sf(V2n), r'$1.2\times5.0=%s$ V \quad 1A' % sf(V2n), '1A')],
   fig=circ([('R', '$R_1$'), ('R', '$R_2$')], cell='12 V', left=('A', None)), cap_zh='圖 1', cap_en='Figure 1')

# SQ30（難）兩個串聯燈泡與一個並聯燈泡
E, RL = 6.0, 12.0
Ix = E / (2 * RL); Iz = E / RL
sq(3, r'圖 1 中，三個相同的燈泡 X、Y 和 Z 接到一個 6.0 V、內阻可略去不計的電池：X 和 Y 串聯後與 Z 並聯。每個燈泡的電阻是 $12\,\Omega$，可假設不變。',
   r'In Figure 1, three identical lamps X, Y and Z are connected to a 6.0 V cell of negligible internal resistance: X and Y are in series and the pair is in parallel with Z. Each lamp has a resistance of $12\,\Omega$, which may be assumed constant.',
   [P(2, 3, r'求流過 X 和流過 Z 的電流。', r'Find the currents in X and in Z.',
      r'$I_X=\dfrac{6.0}{24}=%s$ A \quad 1A\\$I_Z=\dfrac{6.0}{12}=%s$ A \quad 1A' % (sf(Ix), sf(Iz)),
      r'$I_X=\dfrac{6.0}{24}=%s$ A \quad 1A\\$I_Z=\dfrac{6.0}{12}=%s$ A \quad 1A' % (sf(Ix), sf(Iz)), '2A'),
    P(2, 3, r'求 X 和 Z 的功率。', r'Find the powers of X and Z.',
      r'$P_X=0.25^2\times12=%s$ W \quad 1A\\$P_Z=0.50^2\times12=%s$ W \quad 1A' % (sf(Ix ** 2 * RL), sf(Iz ** 2 * RL)),
      r'$P_X=0.25^2\times12=%s$ W \quad 1A\\$P_Z=0.50^2\times12=%s$ W \quad 1A' % (sf(Ix ** 2 * RL), sf(Iz ** 2 * RL)), '2A'),
    P(2, 3, r'把 Z 從燈座上拆下。X 的亮度會怎樣改變？試加以解釋。', r'Z is removed from its holder. How does the brightness of X change? Explain.',
      r'不變 \quad 1A\\電池內阻可略，XY 支路兩端的電壓仍是 6.0 V，流過 X 的電流不變 \quad 1',
      r'Unchanged \quad 1A\\The cell has negligible internal resistance, so the XY branch still has 6.0 V across it and the current in X is unchanged \quad 1', '1A+1')],
   fig=circ([('par', [[('L', 'X'), ('L', 'Y')], [('L', 'Z')]])], cell='6.0 V'), cap_zh='圖 1', cap_en='Figure 1')

# =====================================================================
# S 短計算（20 題）：易 6、中 10、難 4
# =====================================================================
def ss(diff, marks, lines, zh, en, az, ae, **kw):
    s(diff, marks, lines, zh, en, az, ae, **kw)


# S1
E = 6.0; Rp = par(8, 12)
ss(1, 2, 3, r'一個 $8.0\,\Omega$ 電阻器和一個 $12\,\Omega$ 電阻器並聯，接到一個 6.0 V、內阻可略去不計的電池。求電池輸出的電流。',
   r'An $8.0\,\Omega$ resistor and a $12\,\Omega$ resistor are connected in parallel to a 6.0 V cell of negligible internal resistance. Find the current delivered by the cell.',
   r'$I=\dfrac{6.0}{8.0}+\dfrac{6.0}{12}$ \quad 1M\\$=%s$ A \quad 1A' % sf(E / Rp, 3), r'$I=\dfrac{6.0}{8.0}+\dfrac{6.0}{12}$ \quad 1M\\$=%s$ A \quad 1A' % sf(E / Rp, 3))
# S2
ss(1, 2, 3, r'一個 $5.0\,\Omega$ 電阻器和一個 $15\,\Omega$ 電阻器串聯，接到一個 10 V、內阻可略去不計的電池。求 $15\,\Omega$ 電阻器兩端的電勢差。',
   r'A $5.0\,\Omega$ resistor and a $15\,\Omega$ resistor are connected in series to a 10 V cell of negligible internal resistance. Find the p.d. across the $15\,\Omega$ resistor.',
   r'$V=\dfrac{15}{5.0+15}\times10$ \quad 1M\\$=%s$ V \quad 1A' % sf(10 * 15 / 20), r'$V=\dfrac{15}{5.0+15}\times10$ \quad 1M\\$=%s$ V \quad 1A' % sf(10 * 15 / 20))
# S3
I20 = 0.60; V = I20 * 20
ss(1, 2, 3, r'一個 $20\,\Omega$ 電阻器和一個 $30\,\Omega$ 電阻器並聯。流過 $20\,\Omega$ 電阻器的電流是 0.60 A。求流過 $30\,\Omega$ 電阻器的電流。',
   r'A $20\,\Omega$ resistor and a $30\,\Omega$ resistor are connected in parallel. The current in the $20\,\Omega$ resistor is 0.60 A. Find the current in the $30\,\Omega$ resistor.',
   r'$V=0.60\times20=12$ V \quad 1M\\$I=\dfrac{12}{30}=%s$ A \quad 1A' % sf(V / 30), r'$V=0.60\times20=12$ V \quad 1M\\$I=\dfrac{12}{30}=%s$ A \quad 1A' % sf(V / 30))
# S4
ss(1, 2, 3, r'三個 $9.0\,\Omega$ 電阻器並聯，接到一個 4.5 V、內阻可略去不計的電池。求電池輸出的電流。',
   r'Three $9.0\,\Omega$ resistors are connected in parallel to a 4.5 V cell of negligible internal resistance. Find the current delivered by the cell.',
   r'$R=\dfrac{9.0}{3}=3.0\,\Omega$ \quad 1M\\$I=\dfrac{4.5}{3.0}=%s$ A \quad 1A' % sf(4.5 / 3), r'$R=\dfrac{9.0}{3}=3.0\,\Omega$ \quad 1M\\$I=\dfrac{4.5}{3.0}=%s$ A \quad 1A' % sf(4.5 / 3))
# S5
ss(1, 2, 3, r'一個燈泡與一個 $4.0\,\Omega$ 電阻器串聯，接到一個 12 V、內阻可略去不計的電池。燈泡兩端的電勢差是 8.0 V。求電路中的電流。',
   r'A lamp is connected in series with a $4.0\,\Omega$ resistor to a 12 V cell of negligible internal resistance. The p.d. across the lamp is 8.0 V. Find the current in the circuit.',
   r'電阻器兩端 $=12-8.0=4.0$ V \quad 1M\\$I=\dfrac{4.0}{4.0}=%s$ A \quad 1A' % sf(1.0), r'P.d. across the resistor $=12-8.0=4.0$ V \quad 1M\\$I=\dfrac{4.0}{4.0}=%s$ A \quad 1A' % sf(1.0))
# S6
ss(1, 2, 3, r'一個電阻器 $R$ 與一個 $6.0\,\Omega$ 電阻器串聯，接到一個 9.0 V、內阻可略去不計的電池。電路中的電流是 0.50 A。求 $R$。',
   r'A resistor $R$ is connected in series with a $6.0\,\Omega$ resistor to a 9.0 V cell of negligible internal resistance. The current in the circuit is 0.50 A. Find $R$.',
   r'總電阻 $=\dfrac{9.0}{0.50}=18\,\Omega$ \quad 1M\\$R=18-6.0=%s$ \quad 1A' % O(12), r'Total resistance $=\dfrac{9.0}{0.50}=18\,\Omega$ \quad 1M\\$R=18-6.0=%s$ \quad 1A' % O(12))

# S7（中）
E = 5.0; Rp = par(10, 15); I = E / (4 + Rp); Vp = I * Rp
ss(2, 3, 4, r'一個 $4.0\,\Omega$ 電阻器與一個由 $10\,\Omega$ 和 $15\,\Omega$ 電阻器組成的並聯組合串聯，接到一個 5.0 V、內阻可略去不計的電池。求流過 $10\,\Omega$ 電阻器的電流。',
   r'A $4.0\,\Omega$ resistor is connected in series with a parallel combination of $10\,\Omega$ and $15\,\Omega$ resistors to a 5.0 V cell of negligible internal resistance. Find the current in the $10\,\Omega$ resistor.',
   r'$R_\mathrm{p}=\dfrac{10\times15}{25}=6.0\,\Omega$，總電阻 $=10\,\Omega$ \quad 1M\\$I=0.50$ A，並聯部分電壓 $=3.0$ V \quad 1M\\$I_{10}=\dfrac{3.0}{10}=%s$ A \quad 1A' % sf(Vp / 10),
   r'$R_\mathrm{p}=\dfrac{10\times15}{25}=6.0\,\Omega$, total $=10\,\Omega$ \quad 1M\\$I=0.50$ A, voltage across the parallel part $=3.0$ V \quad 1M\\$I_{10}=\dfrac{3.0}{10}=%s$ A \quad 1A' % sf(Vp / 10))
# S8
E = 6.0; Rp = par(3, 6); Vp = E * Rp / (2 + Rp)
ss(2, 2, 3, r'在圖示的電路中，6.0 V 電池的內阻可略去不計。求 $3.0\,\Omega$ 電阻器兩端的電勢差。',
   r'In the circuit shown, the internal resistance of the 6.0 V cell is negligible. Find the p.d. across the $3.0\,\Omega$ resistor.',
   r'並聯部分 $=2.0\,\Omega$ \quad 1M\\$V=\dfrac{2.0}{2.0+2.0}\times6.0=%s$ V \quad 1A' % sf(Vp), r'Parallel part $=2.0\,\Omega$ \quad 1M\\$V=\dfrac{2.0}{2.0+2.0}\times6.0=%s$ V \quad 1A' % sf(Vp),
   fig=circ([R_('2.0'), ('par', [[R_('3.0')], [R_('6.0')]])], cell='6.0 V'))
# S9
It = 2.4
ss(2, 2, 3, r'一個 $4.0\,\Omega$ 電阻器和一個 $12\,\Omega$ 電阻器並聯，總電流 2.4 A 流入這個組合。求流過 $12\,\Omega$ 電阻器的電流。',
   r'A $4.0\,\Omega$ resistor and a $12\,\Omega$ resistor are connected in parallel. A total current of 2.4 A enters the combination. Find the current in the $12\,\Omega$ resistor.',
   r'$V=2.4\times\dfrac{4.0\times12}{16}=7.2$ V \quad 1M\\$I=\dfrac{7.2}{12}=%s$ A \quad 1A' % sf(It * 3 / 12), r'$V=2.4\times\dfrac{4.0\times12}{16}=7.2$ V \quad 1M\\$I=\dfrac{7.2}{12}=%s$ A \quad 1A' % sf(It * 3 / 12))
# S10
VL, PL, E = 6.0, 3.0, 9.0
IL = PL / VL
ss(2, 3, 4, r'一個標有「6.0 V，3.0 W」的燈泡與一個電阻器 $R$ 串聯，接到一個 9.0 V、內阻可略去不計的電池。燈泡正常發亮。求 $R$。',
   r'A lamp marked ‘6.0 V, 3.0 W’ is connected in series with a resistor $R$ to a 9.0 V cell of negligible internal resistance. The lamp works normally. Find $R$.',
   r'$I=\dfrac{P}{V}=\dfrac{3.0}{6.0}=0.50$ A \quad 1M\\$R$ 兩端 $=9.0-6.0=3.0$ V \quad 1M\\$R=\dfrac{3.0}{0.50}=%s$ \quad 1A' % O((E - VL) / IL),
   r'$I=\dfrac{P}{V}=\dfrac{3.0}{6.0}=0.50$ A \quad 1M\\P.d. across $R$ $=9.0-6.0=3.0$ V \quad 1M\\$R=\dfrac{3.0}{0.50}=%s$ \quad 1A' % O((E - VL) / IL))
# S11
ss(2, 2, 3, r'三個相同的電阻器連接如下：兩個並聯，再與第三個串聯。這個組合的等效電阻是 $12\,\Omega$。求每個電阻器的電阻。',
   r'Three identical resistors are connected as follows: two in parallel, and the pair in series with the third. The equivalent resistance of the combination is $12\,\Omega$. Find the resistance of each resistor.',
   r'$R+\dfrac{R}{2}=12$ \quad 1M\\$R=%s$ \quad 1A' % O(12 / 1.5), r'$R+\dfrac{R}{2}=12$ \quad 1M\\$R=%s$ \quad 1A' % O(12 / 1.5))
# S12
Rx = 1 / (1 / 2.4 - 1 / 4.0)
ss(2, 2, 3, r'兩個電阻器並聯時的等效電阻是 $2.4\,\Omega$。其中一個電阻器的電阻是 $4.0\,\Omega$。求另一個電阻器的電阻。',
   r'The equivalent resistance of two resistors in parallel is $2.4\,\Omega$. One of them has a resistance of $4.0\,\Omega$. Find the resistance of the other.',
   r'$\dfrac{1}{2.4}=\dfrac{1}{4.0}+\dfrac{1}{R}$ \quad 1M\\$R=%s$ \quad 1A' % O(Rx), r'$\dfrac{1}{2.4}=\dfrac{1}{4.0}+\dfrac{1}{R}$ \quad 1M\\$R=%s$ \quad 1A' % O(Rx))
# S13
E, r = 9.0, 0.50
ss(2, 2, 3, r'一個電動勢為 9.0 V、內阻為 $0.50\,\Omega$ 的電池接到兩個並聯的 $4.0\,\Omega$ 電阻器。求電池輸出的電流。',
   r'A cell of e.m.f. 9.0 V and internal resistance $0.50\,\Omega$ is connected to two $4.0\,\Omega$ resistors in parallel. Find the current delivered by the cell.',
   r'總電阻 $=2.0+0.50=2.5\,\Omega$ \quad 1M\\$I=\dfrac{9.0}{2.5}=%s$ A \quad 1A' % sf(E / 2.5), r'Total resistance $=2.0+0.50=2.5\,\Omega$ \quad 1M\\$I=\dfrac{9.0}{2.5}=%s$ A \quad 1A' % sf(E / 2.5))
# S14
E, V6 = 10.0, 4.0
I = V6 / 6
ss(2, 2, 3, r'一個 $6.0\,\Omega$ 電阻器與電阻器 $R$ 串聯，接到一個 10 V、內阻可略去不計的電池。$6.0\,\Omega$ 電阻器兩端的電勢差是 4.0 V。求 $R$。',
   r'A $6.0\,\Omega$ resistor is connected in series with a resistor $R$ to a 10 V cell of negligible internal resistance. The p.d. across the $6.0\,\Omega$ resistor is 4.0 V. Find $R$.',
   r'$R$ 兩端 $=6.0$ V，電壓比 $=$ 電阻比 \quad 1M\\$R=6.0\times\dfrac{6.0}{4.0}=%s$ \quad 1A' % O((E - V6) / I),
   r'P.d. across $R$ $=6.0$ V; ratio of p.d.s $=$ ratio of resistances \quad 1M\\$R=6.0\times\dfrac{6.0}{4.0}=%s$ \quad 1A' % O((E - V6) / I))
# S15
ss(2, 2, 3, r'電阻分別為 $2.0\,\Omega$、$3.0\,\Omega$ 和 $R$ 的三個電阻器串聯，接到一個 12 V、內阻可略去不計的電池。電路中的電流是 1.5 A。求 $R$。',
   r'Three resistors of resistances $2.0\,\Omega$, $3.0\,\Omega$ and $R$ are connected in series to a 12 V cell of negligible internal resistance. The current in the circuit is 1.5 A. Find $R$.',
   r'總電阻 $=\dfrac{12}{1.5}=8.0\,\Omega$ \quad 1M\\$R=8.0-5.0=%s$ \quad 1A' % O(3.0), r'Total resistance $=\dfrac{12}{1.5}=8.0\,\Omega$ \quad 1M\\$R=8.0-5.0=%s$ \quad 1A' % O(3.0))
# S16
E = 12.0; Rp = par(6, 3); I = E / (4 + Rp); Vp = I * Rp
ss(2, 3, 4, r'在圖示的電路中，12 V 電池的內阻可略去不計。求 $6.0\,\Omega$ 電阻器消耗的功率。',
   r'In the circuit shown, the internal resistance of the 12 V cell is negligible. Find the power dissipated in the $6.0\,\Omega$ resistor.',
   r'並聯部分 $=2.0\,\Omega$，總電阻 $=6.0\,\Omega$，$I=2.0$ A \quad 1M\\並聯部分電壓 $=4.0$ V \quad 1M\\$P=\dfrac{4.0^2}{6.0}=%s$ W \quad 1A' % sf(Vp ** 2 / 6),
   r'Parallel part $=2.0\,\Omega$, total $=6.0\,\Omega$, $I=2.0$ A \quad 1M\\Voltage across the parallel part $=4.0$ V \quad 1M\\$P=\dfrac{4.0^2}{6.0}=%s$ W \quad 1A' % sf(Vp ** 2 / 6),
   fig=circ([R_('4.0'), ('par', [[R_('6.0')], [R_('3.0')]])], cell='12 V'))

# S17（難）電橋
E = 10.0
Vx = E * 2 / 5; Vy = E * 3 / 5
ss(3, 3, 4, r'在圖示的電路中，10 V 電池的內阻可略去不計，伏特計是理想的。求伏特計的讀數。',
   r'In the circuit shown, the internal resistance of the 10 V cell is negligible and the voltmeter is ideal. Find the voltmeter reading.',
   r'上支路 $2.0\,\Omega$ 兩端 $=\dfrac{2.0}{5.0}\times10=4.0$ V \quad 1M\\下支路 $3.0\,\Omega$ 兩端 $=\dfrac{3.0}{5.0}\times10=6.0$ V \quad 1M\\讀數 $=6.0-4.0=%s$ V \quad 1A' % sf(Vy - Vx),
   r'Upper $2.0\,\Omega$: $\dfrac{2.0}{5.0}\times10=4.0$ V \quad 1M\\Lower $3.0\,\Omega$: $\dfrac{3.0}{5.0}\times10=6.0$ V \quad 1M\\Reading $=6.0-4.0=%s$ V \quad 1A' % sf(Vy - Vx),
   fig=circ([('par', [[R_('2.0'), ('pt', 'X'), R_('3.0')], [R_('3.0'), ('pt', 'Y', 'below'), R_('2.0')]])], cell='10 V', gap=2.0, vm=[('p', 'X', 'Y', None)]))
# S18
E, Rs, I = 6.0, 4.0, 1.0
Rp = E / I - Rs; Rx = 1 / (1 / Rp - 1 / 12)
ss(3, 3, 4, r'一個 $4.0\,\Omega$ 電阻器與一個由 $12\,\Omega$ 電阻器和電阻器 $R$ 組成的並聯組合串聯，接到一個 6.0 V、內阻可略去不計的電池。電池輸出的電流是 1.0 A。求 $R$。',
   r'A $4.0\,\Omega$ resistor is connected in series with a parallel combination of a $12\,\Omega$ resistor and a resistor $R$ to a 6.0 V cell of negligible internal resistance. The current delivered by the cell is 1.0 A. Find $R$.',
   r'總電阻 $=6.0\,\Omega$，並聯部分 $=2.0\,\Omega$ \quad 1M\\$\dfrac{1}{2.0}=\dfrac{1}{12}+\dfrac{1}{R}$ \quad 1M\\$R=%s$ \quad 1A' % O(Rx),
   r'Total $=6.0\,\Omega$, parallel part $=2.0\,\Omega$ \quad 1M\\$\dfrac{1}{2.0}=\dfrac{1}{12}+\dfrac{1}{R}$ \quad 1M\\$R=%s$ \quad 1A' % O(Rx))
# S19
E, R1, VR = 12.0, 6.0, 3.0
I = (E - VR) / R1; R = VR / I; Vn = E * 2 * R / (R1 + 2 * R)
ss(3, 3, 4, r'一個 $6.0\,\Omega$ 電阻器與一個可變電阻器串聯，接到一個 12 V、內阻可略去不計的電池。可變電阻器兩端的電勢差是 3.0 V。若把可變電阻器的電阻加倍，它兩端的電勢差變為多少？',
   r'A $6.0\,\Omega$ resistor is connected in series with a variable resistor to a 12 V cell of negligible internal resistance. The p.d. across the variable resistor is 3.0 V. If the resistance of the variable resistor is doubled, what does the p.d. across it become?',
   r'$I=\dfrac{12-3.0}{6.0}=1.5$ A，$R=\dfrac{3.0}{1.5}=2.0\,\Omega$ \quad 1M\\加倍後 $R=4.0\,\Omega$ \quad 1M\\$V=\dfrac{4.0}{6.0+4.0}\times12=%s$ V \quad 1A' % sf(Vn),
   r'$I=\dfrac{12-3.0}{6.0}=1.5$ A, $R=\dfrac{3.0}{1.5}=2.0\,\Omega$ \quad 1M\\Doubled: $R=4.0\,\Omega$ \quad 1M\\$V=\dfrac{4.0}{6.0+4.0}\times12=%s$ V \quad 1A' % sf(Vn))
# S20
I1, I2, R = 1.0, 1.5, 4.0
r = (I2 * R / 2 - I1 * R) / (I1 - I2); E = I1 * (R + r)
assert abs(E - I2 * (R / 2 + r)) < 1e-9
ss(3, 3, 4, r'一個電池接到一個 $4.0\,\Omega$ 電阻器時，電流是 1.0 A；把另一個 $4.0\,\Omega$ 電阻器與它並聯後，電池輸出的電流變為 1.5 A。求電池的電動勢和內阻。',
   r'When a cell is connected to a $4.0\,\Omega$ resistor, the current is 1.0 A. When another $4.0\,\Omega$ resistor is connected in parallel with it, the current delivered by the cell becomes 1.5 A. Find the e.m.f. and the internal resistance of the cell.',
   r'$\varepsilon=1.0(4.0+r)$，$\varepsilon=1.5(2.0+r)$ \quad 1M\\$4.0+r=3.0+1.5r$，$r=%s$ \quad 1A\\$\varepsilon=%s$ V \quad 1A' % (O(r), sf(E)),
   r'$\varepsilon=1.0(4.0+r)$, $\varepsilon=1.5(2.0+r)$ \quad 1M\\$4.0+r=3.0+1.5r$, $r=%s$ \quad 1A\\$\varepsilon=%s$ V \quad 1A' % (O(r), sf(E)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    assert kinds == Counter({('analysis', 'MC'): 50, ('analysis', 'SQ'): 30, ('analysis', 'S'): 20}), kinds
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh']
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    dc = Counter(q['diff'] for q in Q)
    assert abs(dc[1] - 30) <= 3 and abs(dc[2] - 50) <= 4 and abs(dc[3] - 20) <= 3, dc
    ac = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ac.values()) - min(ac.values()) <= 3, ac
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    assert sqf >= 15, sqf
    return dc, ac


_DC, _AC = _selfcheck()
if __name__ == '__main__':
    print(len(Q), dict(_DC), dict(_AC))
