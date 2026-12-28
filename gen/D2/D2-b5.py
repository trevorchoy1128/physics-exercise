# D2 新題：串聯與並聯電阻（批次 D2-b5）——以電阻網絡簡化、判斷串並聯及短路線為主
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import numpy as np

TOPICS = {'network': {'zh': '串聯與並聯電阻', 'en': 'Series and parallel resistors'}}
T = 'network'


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


def g(x, n=3):
    """整數照寫，否則取 n 位有效數字。"""
    if abs(x - round(x)) < 1e-9 and abs(x) < 1e4:
        return str(int(round(x)))
    return sf(x, n)


def oh(x, n=3):
    return r'%s $\Omega$' % g(x, n)


def par(*r):
    return 1 / sum(1 / x for x in r)


def req(edges, a, b):
    """節點分析求 a、b 之間的等效電阻；edges = [(u, v, R)]，R = 0 代表導線。"""
    p = {}

    def f(x):
        p.setdefault(x, x)
        while p[x] != x:
            x = p[x]
        return x
    for u, v, r in edges:
        f(u); f(v)
        if r == 0:
            p[f(u)] = f(v)
    A, B = f(a), f(b)
    if A == B:
        return 0.0
    nodes = sorted({f(u) for u, v, r in edges} | {f(v) for u, v, r in edges})
    ix = {k: i for i, k in enumerate(nodes)}
    n = len(nodes)
    G = np.zeros((n, n))
    for u, v, r in edges:
        if r == 0:
            continue
        i, j = ix[f(u)], ix[f(v)]
        if i == j:
            continue
        G[i, i] += 1 / r; G[j, j] += 1 / r; G[i, j] -= 1 / r; G[j, i] -= 1 / r
    I = np.zeros(n); I[ix[A]] = 1
    keep = [k for k in range(n) if k != ix[B]]
    V = np.linalg.lstsq(G[np.ix_(keep, keep)], I[keep], rcond=None)[0]
    return float(V[keep.index(ix[A])])


def close(a, b):
    assert abs(a - b) < 1e-9 * max(1, abs(b)), (a, b)


# ---------------- 電路圖（circuitikz 元件，畫在 tikzpicture 內） ----------------
PIC = r'\begin{tikzpicture}[x=1.45cm,y=1.45cm,font=\small,>={Stealth[length=2.2mm]}]'
END = r'\end{tikzpicture}'
KIND = {'R': 'R', 'L': 'lamp', 'S': 'nos', 'A': 'rmeter,t=A', 'V': 'rmeter,t=V', 'B': 'battery1', 'VR': 'vR'}


def O(v):
    return r'$%s\,\Omega$' % v


def E(x1, y1, x2, y2, lab='', k='R', below=False):
    s = KIND[k]
    if lab:
        s += ',%s={%s}' % ('l_' if below else 'l', lab)
    return r'\draw (%g,%g) to[%s] (%g,%g);' % (x1, y1, s, x2, y2)


def W(*pts):
    return r'\draw ' + ' -- '.join('(%g,%g)' % p for p in pts) + ';'


def D(*pts):
    return ''.join(r'\fill (%g,%g) circle (1.6pt);' % p for p in pts)


def Tm(x, y, lab, side='left'):
    return r'\draw (%g,%g) node[ocirc]{}; \node[%s] at (%g,%g) {%s};' % (x, y, side, x, y, lab)


def N(x, y, lab, pos='above'):
    return r'\node[%s] at (%g,%g) {%s};' % (pos, x, y, lab)


def item(lb):
    """lb：電阻標籤字串、None（導線）或 (種類, 標籤)。"""
    if lb is None:
        return None
    if isinstance(lb, tuple):
        return lb
    return ('R', lb)


def branch(x1, x2, y, labs, below=False):
    n = len(labs); w = (x2 - x1) / n; s = ''
    for i, lb in enumerate(labs):
        a, b = x1 + i * w, x1 + (i + 1) * w
        it = item(lb)
        if it is None:
            s += W((a, y), (b, y))
        else:
            s += E(a, y, b, y, it[1], it[0], below)
    return s


def PAR(x1, x2, y, top, bot, dy=0.6, mid=None):
    s = W((x1, y + dy), (x1, y - dy)) + W((x2, y + dy), (x2, y - dy))
    s += branch(x1, x2, y + dy, top) + branch(x1, x2, y - dy, bot, below=True)
    if mid is not None:
        s += branch(x1, x2, y, mid)
    return s + D((x1, y), (x2, y))


def XY(body, xa, xb, y=0, X='X', Y='Y', x0=0, x1=None):
    """端鈕 X 在 (x0,y)，Y 在 (x1,y)，分別以導線接到 xa、xb。"""
    x1 = xb + 0.45 if x1 is None else x1
    return PIC + Tm(x0, y, X) + W((x0, y), (xa, y)) + body + W((xb, y), (x1, y)) + Tm(x1, y, Y, 'right') + END


def LOOP(body, xa, xb, blab, yb=-1.5, y=0):
    """body 由 (xa,y) 到 (xb,y)；電池接在下方回路。"""
    return PIC + body + W((xb, y), (xb + 0.4, y), (xb + 0.4, yb)) + E(xb + 0.4, yb, xa - 0.4, yb, blab, 'B', False) + \
        W((xa - 0.4, yb), (xa - 0.4, y), (xa, y)) + END


def short(x1, x2, y, h=0.7, lab=None):
    s = W((x1, y), (x1, y + h), (x2, y + h), (x2, y)) + D((x1, y), (x2, y))
    return s


def over(x1, x2, y, k, h=1.2, lab=''):
    return W((x1, y), (x1, y + h)) + E(x1, y + h, x2, y + h, lab, k) + W((x2, y + h), (x2, y)) + D((x1, y), (x2, y))


# ---------------- 題目 helper ----------------
CHECK = []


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


NB = ('電池的內電阻可忽略不計', 'the internal resistance of the battery is negligible')
Q = []

# =====================================================================
# MC 易（15）
# =====================================================================
# MC1 兩個電阻器並聯
r = par(8, 24); close(r, 6)
Q.append(mc(1,
    r'求圖中 X、Y 之間的等效電阻。',
    r'Find the equivalent resistance between X and Y in the figure.',
    oh(r), [oh(32), oh(16), oh(1 / 8 + 1 / 24)], 'B',
    r'兩個電阻器並聯：$\dfrac{1}{R}=\dfrac{1}{8}+\dfrac{1}{24}=\dfrac{1}{6}$，$R=6\ \Omega$。32 $\Omega$：誤當串聯；16 $\Omega$：取了平均值；0.167 $\Omega$：求出 $\dfrac{1}{R}$ 後忘記取倒數。',
    r'The two resistors are in parallel: $\dfrac{1}{R}=\dfrac{1}{8}+\dfrac{1}{24}=\dfrac{1}{6}$, $R=6\ \Omega$. 32 $\Omega$: treated as series; 16 $\Omega$: the average; 0.167 $\Omega$: the value of $\dfrac{1}{R}$, the reciprocal was not taken.',
    fig=XY(PAR(0.5, 2.5, 0, [O(8)], [O(24)]), 0.5, 2.5)))

# MC2 三個電阻器串聯（kΩ）
rs = 2.2 + 4.7 + 10; rp = par(2.2, 4.7, 10)
Q.append(mc(1,
    r'三個電阻分別為 2.2 k$\Omega$、4.7 k$\Omega$ 和 10 k$\Omega$ 的電阻器串聯。它們的等效電阻是多少？',
    r'Three resistors of resistances 2.2 k$\Omega$, 4.7 k$\Omega$ and 10 k$\Omega$ are connected in series. What is their equivalent resistance?',
    sf(rs, 3) + r' k$\Omega$', [sf(rp, 3) + r' k$\Omega$', sf(rs / 3, 3) + r' k$\Omega$', sf(rs, 3) + r' $\Omega$'], 'D',
    r'串聯：$R=2.2+4.7+10=%s$ k$\Omega$。%s k$\Omega$ 是並聯的等效電阻；%s k$\Omega$ 是平均值；%s $\Omega$ 漏了詞頭 k。' % (sf(rs, 3), sf(rp, 3), sf(rs / 3, 3), sf(rs, 3)),
    r'Series: $R=2.2+4.7+10=%s$ k$\Omega$. %s k$\Omega$ is the parallel value; %s k$\Omega$ is the average; %s $\Omega$ drops the prefix k.' % (sf(rs, 3), sf(rp, 3), sf(rs / 3, 3), sf(rs, 3))))

# MC3 串聯 + 並聯
r = 10 + par(15, 30); close(r, 20)
Q.append(mc(1,
    r'求圖中 X、Y 之間的等效電阻。',
    r'Find the equivalent resistance between X and Y in the figure.',
    oh(r), [oh(55), oh(par(10, 15, 30)), oh(par(10 + 15, 30))], 'C',
    r'15 $\Omega$ 與 30 $\Omega$ 並聯：$\dfrac{15\times30}{15+30}=10\ \Omega$；再與 10 $\Omega$ 串聯：$R=20\ \Omega$。55 $\Omega$：全部當串聯；5 $\Omega$：全部當並聯；13.6 $\Omega$：誤把 10 $\Omega$ 與 15 $\Omega$ 串聯後再與 30 $\Omega$ 並聯。',
    r'15 $\Omega$ and 30 $\Omega$ in parallel: $\dfrac{15\times30}{15+30}=10\ \Omega$; in series with 10 $\Omega$: $R=20\ \Omega$. 55 $\Omega$: all in series; 5 $\Omega$: all in parallel; 13.6 $\Omega$: 10 $\Omega$ wrongly put in series with 15 $\Omega$ and then in parallel with 30 $\Omega$.',
    fig=XY(E(0.4, 0, 1.7, 0, O(10)) + PAR(1.7, 3.5, 0, [O(15)], [O(30)]), 0.4, 3.5)))

# MC4 五個相同電阻器並聯
Q.append(mc(1,
    r'五個相同的電阻器，每個電阻為 20 $\Omega$，全部並聯。它們的等效電阻是多少？',
    r'Five identical resistors, each of resistance 20 $\Omega$, are all connected in parallel. What is their equivalent resistance?',
    oh(20 / 5), [oh(100), oh(20), oh(0.25)], 'A',
    r'$n$ 個相同電阻器並聯：$R=\dfrac{20}{5}=4\ \Omega$。100 $\Omega$：誤當串聯；20 $\Omega$：以為並聯後電阻不變；0.25 $\Omega$：$\dfrac{1}{R}=\dfrac{5}{20}$ 後忘記取倒數。',
    r'For $n$ identical resistors in parallel: $R=\dfrac{20}{5}=4\ \Omega$. 100 $\Omega$: series; 20 $\Omega$: thinking the resistance is unchanged; 0.25 $\Omega$: the value of $\dfrac{1}{R}=\dfrac{5}{20}$ without taking the reciprocal.'))

# MC5 怎樣令等效電阻增加
Q.append(mc(1,
    r'X、Y 之間有一個電阻器網絡。以下哪項改動會令 X、Y 之間的等效電阻增加？',
    r'There is a resistor network between X and Y. Which of the following changes will increase the equivalent resistance between X and Y?',
    ('把另一個電阻器與整個網絡串聯', 'connecting another resistor in series with the whole network'),
    [('把另一個電阻器與整個網絡並聯', 'connecting another resistor in parallel with the whole network'),
     ('用一條導線接在網絡中其中一個電阻器的兩端', 'connecting a wire across one of the resistors in the network'),
     ('把網絡中其中一個電阻器換成電阻較小的電阻器', 'replacing one of the resistors with one of smaller resistance')], 'A',
    r'串聯會把電阻相加，等效電阻必定增加。並聯另一個電阻器會令等效電阻減少；導線接在電阻器兩端會令該電阻器被短路，等效電阻減少；換上較小的電阻器亦令等效電阻減少。',
    r'Resistances in series add, so the equivalent resistance must increase. Adding a resistor in parallel decreases it; a wire across a resistor short-circuits that resistor, decreasing it; a smaller resistor also decreases it.'))

# MC6 判斷哪兩個並聯
Q.append(mc(1,
    r'圖示為 X、Y 之間的電阻器網絡。以下哪項陳述正確？',
    r'The figure shows a resistor network between X and Y. Which of the following statements is correct?',
    (r'$R_2$ 與 $R_3$ 並聯。', r'$R_2$ and $R_3$ are in parallel.'),
    [(r'$R_1$ 與 $R_4$ 並聯。', r'$R_1$ and $R_4$ are in parallel.'),
     (r'$R_1$ 與 $R_2$ 串聯。', r'$R_1$ and $R_2$ are in series.'),
     (r'$R_3$ 與 $R_4$ 並聯。', r'$R_3$ and $R_4$ are in parallel.')], 'C',
    r'$R_2$ 與 $R_3$ 的兩端分別接到同一對節點 P、Q，所以並聯。$R_1$ 是與整個 $R_2$、$R_3$ 並聯組合串聯，而不是只與 $R_2$ 串聯（流經 $R_1$ 的電流在 P 點分流）；$R_1$ 與 $R_4$ 串聯而非並聯；$R_3$ 與 $R_4$ 沒有共同的兩個節點。',
    r'Both ends of $R_2$ and $R_3$ are joined to the same pair of nodes P and Q, so they are in parallel. $R_1$ is in series with the whole combination of $R_2$ and $R_3$, not with $R_2$ alone (the current from $R_1$ splits at P); $R_1$ and $R_4$ are in series, not parallel; $R_3$ and $R_4$ do not share both nodes.',
    fig=XY(E(0.4, 0, 1.6, 0, '$R_1$') + PAR(1.6, 3.2, 0, ['$R_2$'], ['$R_3$']) + E(3.2, 0, 4.4, 0, '$R_4$') +
           N(1.6, 0, 'P', 'below left') + N(3.2, 0, 'Q', 'below right'), 0.4, 4.4)))

# MC7 導線短路串聯中的一個電阻器
Q.append(mc(1,
    r'圖中三個電阻器串聯，一條電阻可忽略不計的導線接在 10 $\Omega$ 電阻器的兩端。求 X、Y 之間的等效電阻。',
    r'In the figure, three resistors are in series and a wire of negligible resistance is connected across the 10 $\Omega$ resistor. Find the equivalent resistance between X and Y.',
    oh(20), [oh(30), oh(15), oh(10)], 'D',
    r'10 $\Omega$ 電阻器被導線短路，電流全部經導線流過，所以 $R=5+15=20\ \Omega$。30 $\Omega$：忽略導線；15 $\Omega$：以為被短路的是 15 $\Omega$；10 $\Omega$：以為只剩下被導線接着的電阻器。',
    r'The 10 $\Omega$ resistor is short-circuited by the wire, so all the current flows through the wire: $R=5+15=20\ \Omega$. 30 $\Omega$: ignoring the wire; 15 $\Omega$: thinking the 15 $\Omega$ resistor is shorted; 10 $\Omega$: thinking only the bridged resistor remains.',
    fig=XY(E(0.4, 0, 1.6, 0, O(5)) + E(1.6, 0, 2.8, 0, O(10), below=True) + E(2.8, 0, 4.0, 0, O(15)) + short(1.6, 2.8, 0, 0.6), 0.4, 4.0)))

# MC8 由串聯求並聯
Q.append(mc(1,
    r'兩個相同的電阻器串聯時，等效電阻為 18 $\Omega$。若把它們改為並聯，等效電阻是多少？',
    r'Two identical resistors in series have an equivalent resistance of 18 $\Omega$. If they are connected in parallel instead, what is the equivalent resistance?',
    oh(4.5), [oh(9), oh(36), oh(18)], 'B',
    r'每個電阻器 $R=\dfrac{18}{2}=9\ \Omega$；並聯：$\dfrac{9}{2}=4.5\ \Omega$。9 $\Omega$：只求出每個電阻器的電阻；36 $\Omega$：把 18 $\Omega$ 再乘 2；18 $\Omega$：以為串聯並聯一樣。',
    r'Each resistor: $R=\dfrac{18}{2}=9\ \Omega$; in parallel: $\dfrac{9}{2}=4.5\ \Omega$. 9 $\Omega$: only the value of one resistor; 36 $\Omega$: 18 $\Omega$ doubled; 18 $\Omega$: thinking series and parallel give the same value.'))

# MC9 串聯的陳述
Q.append(mc(1,
    r'兩個電阻不同的電阻器串聯後接到電池，電池的內電阻可忽略不計。以下哪些陳述正確？\\(1) 流經兩個電阻器的電流相同。\\(2) 等效電阻比任何一個電阻器的電阻大。\\(3) 電阻較大的電阻器兩端的電壓較小。',
    r'Two resistors of different resistances are connected in series to a battery of negligible internal resistance. Which of the following statements are correct?\\(1) The currents through the two resistors are the same.\\(2) The equivalent resistance is larger than the resistance of either resistor.\\(3) The voltage across the resistor of larger resistance is smaller.',
    st('12'), [st('1'), st('23'), st('123')], 'C',
    r'(1) 正確：串聯電路只有一條電流路徑。(2) 正確：$R=R_1+R_2$ 大於任何一個。(3) 錯誤：電流相同，由 $V=IR$，電阻較大的電阻器兩端電壓較大。',
    r'(1) Correct: there is only one current path in a series circuit. (2) Correct: $R=R_1+R_2$ is larger than either. (3) Incorrect: the current is the same, so by $V=IR$ the larger resistor has the larger voltage.'))

# MC10
r = par(12, 12) + 6; close(r, 12)
Q.append(mc(1,
    r'求圖中 X、Y 之間的等效電阻。',
    r'Find the equivalent resistance between X and Y in the figure.',
    oh(r), [oh(30), oh(par(12, 12, 6)), oh(par(12, 12 + 6))], 'A',
    r'兩個 12 $\Omega$ 並聯：$\dfrac{12}{2}=6\ \Omega$；與 6 $\Omega$ 串聯：$R=12\ \Omega$。30 $\Omega$：全部串聯；3 $\Omega$：全部並聯；7.2 $\Omega$：誤把 6 $\Omega$ 與其中一個 12 $\Omega$ 串聯。',
    r'The two 12 $\Omega$ in parallel: $\dfrac{12}{2}=6\ \Omega$; in series with 6 $\Omega$: $R=12\ \Omega$. 30 $\Omega$: all in series; 3 $\Omega$: all in parallel; 7.2 $\Omega$: 6 $\Omega$ wrongly put in series with one 12 $\Omega$.',
    fig=XY(PAR(0.4, 2.2, 0, [O(12)], [O(12)]) + E(2.2, 0, 3.5, 0, O(6)), 0.4, 3.5)))

# MC11 串聯一個電阻器得指定等效電阻
r = 10 - par(6, 3); close(r, 8)
Q.append(mc(1,
    r'一個 6 $\Omega$ 電阻器與一個 3 $\Omega$ 電阻器並聯。要令總等效電阻為 10 $\Omega$，應把多大的電阻器與這個並聯組合串聯？',
    r'A 6 $\Omega$ resistor and a 3 $\Omega$ resistor are connected in parallel. What resistor should be connected in series with this parallel combination so that the total equivalent resistance is 10 $\Omega$?',
    oh(r), [oh(1), oh(12), oh(10 - 4.5)], 'D',
    r'並聯組合：$\dfrac{6\times3}{6+3}=2\ \Omega$；所需電阻 $=10-2=8\ \Omega$。1 $\Omega$：把 6 $\Omega$ 和 3 $\Omega$ 當串聯（$10-9$）；12 $\Omega$：把 2 $\Omega$ 加上去而不是減去；5.5 $\Omega$：用了 6 和 3 的平均值。',
    r'Parallel combination: $\dfrac{6\times3}{6+3}=2\ \Omega$; required resistor $=10-2=8\ \Omega$. 1 $\Omega$: 6 $\Omega$ and 3 $\Omega$ treated as series ($10-9$); 12 $\Omega$: 2 $\Omega$ added instead of subtracted; 5.5 $\Omega$: the average of 6 and 3 was used.'))

# MC12 n 個 60 Ω 並聯
Q.append(mc(1,
    r'把若干個 60 $\Omega$ 的相同電阻器全部並聯，等效電阻為 15 $\Omega$。共用了多少個電阻器？',
    r'A number of identical 60 $\Omega$ resistors are all connected in parallel, giving an equivalent resistance of 15 $\Omega$. How many resistors are used?',
    '4', ['2', '3', '45'], 'C',
    r'$\dfrac{60}{n}=15$，$n=4$。45：把 $60-15$ 當成數目；2、3：猜測或用 $\sqrt{4}$ 等錯誤關係。',
    r'$\dfrac{60}{n}=15$, $n=4$. 45: taking $60-15$ as the number; 2 or 3: guesses or a wrong relation such as $\sqrt{4}$.'))

# MC13 三個電阻器全部接在兩條導軌之間
r = par(6, 12, 12); close(r, 3)
F13 = (PIC + Tm(0, 0.8, 'X') + W((0, 0.8), (3.6, 0.8)) + W((0.8, -0.8), (4.4, -0.8)) + Tm(4.4, -0.8, 'Y', 'right') +
       E(0.8, 0.8, 0.8, -0.8, O(6)) + E(2.2, 0.8, 2.2, -0.8, O(12)) + E(3.6, 0.8, 3.6, -0.8, O(12)) +
       D((0.8, 0.8), (2.2, 0.8), (2.2, -0.8), (3.6, -0.8)) + END)
Q.append(mc(1,
    r'求圖中 X、Y 之間的等效電阻。',
    r'Find the equivalent resistance between X and Y in the figure.',
    oh(r), [oh(30), oh(6), oh(12 + par(6, 12))], 'B',
    r'三個電阻器的上端都接到 X 的導線，下端都接到 Y 的導線，所以三者並聯：$\dfrac{1}{R}=\dfrac{1}{6}+\dfrac{1}{12}+\dfrac{1}{12}$，$R=3\ \Omega$。30 $\Omega$：以為排成一行便是串聯；6 $\Omega$：只計兩個 12 $\Omega$ 並聯；16 $\Omega$：誤把右邊的 12 $\Omega$ 當成串聯。',
    r'The upper ends of all three resistors are on the wire from X and the lower ends on the wire to Y, so all three are in parallel: $\dfrac{1}{R}=\dfrac{1}{6}+\dfrac{1}{12}+\dfrac{1}{12}$, $R=3\ \Omega$. 30 $\Omega$: thinking resistors drawn in a row are in series; 6 $\Omega$: only the two 12 $\Omega$; 16 $\Omega$: the right-hand 12 $\Omega$ wrongly taken as in series.',
    fig=F13))
close(req([('X', 'Y', 6), ('X', 'Y', 12), ('X', 'Y', 12)], 'X', 'Y'), 3)

# MC14 導線直接接通 X、Y
Q.append(mc(1,
    r'圖中一條電阻可忽略不計的導線把 X 和 Y 直接連接。求 X、Y 之間的等效電阻。',
    r'In the figure, a wire of negligible resistance connects X and Y directly. Find the equivalent resistance between X and Y.',
    oh(0), [oh(12), oh(par(4, 8)), oh(4)], 'A',
    r'導線與 4 $\Omega$、8 $\Omega$ 串聯組合並聯，電流全部經導線流過，X、Y 之間的等效電阻為 0。12 $\Omega$：忽略導線；2.67 $\Omega$：誤把 4 $\Omega$ 與 8 $\Omega$ 當並聯；4 $\Omega$：只取較小的電阻器。',
    r'The wire is in parallel with the series combination of 4 $\Omega$ and 8 $\Omega$; all the current goes through the wire, so the equivalent resistance is 0. 12 $\Omega$: ignoring the wire; 2.67 $\Omega$: 4 $\Omega$ and 8 $\Omega$ treated as parallel; 4 $\Omega$: only the smaller resistor.',
    fig=XY(PAR(0.4, 3.0, 0, [O(4), O(8)], [None]), 0.4, 3.0)))

# MC15 kΩ 並聯
r = par(2.0, 3.0)
Q.append(mc(1,
    r'一個 2.0 k$\Omega$ 電阻器與一個 3.0 k$\Omega$ 電阻器並聯。等效電阻是多少？',
    r'A 2.0 k$\Omega$ resistor and a 3.0 k$\Omega$ resistor are connected in parallel. What is the equivalent resistance?',
    sf(r, 2) + r' k$\Omega$', [sf(5.0, 2) + r' k$\Omega$', sf(2.5, 2) + r' k$\Omega$', sf(1 / 2 + 1 / 3, 2) + r' k$\Omega$'], 'D',
    r'$R=\dfrac{2.0\times3.0}{2.0+3.0}=1.2$ k$\Omega$（比 2.0 k$\Omega$ 小）。5.0 k$\Omega$：串聯；2.5 k$\Omega$：平均值；0.83 k$\Omega$：$\dfrac{1}{2}+\dfrac{1}{3}$ 後忘記取倒數。',
    r'$R=\dfrac{2.0\times3.0}{2.0+3.0}=1.2$ k$\Omega$ (smaller than 2.0 k$\Omega$). 5.0 k$\Omega$: series; 2.5 k$\Omega$: the average; 0.83 k$\Omega$: $\dfrac{1}{2}+\dfrac{1}{3}$ without taking the reciprocal.'))

# =====================================================================
# MC 中（25）
# =====================================================================
# MC16 一條支路有兩個串聯電阻器
r = 4 + par(6, 2 + 4); close(r, 7)
Q.append(mc(2,
    r'求圖中 X、Y 之間的等效電阻。',
    r'Find the equivalent resistance between X and Y in the figure.',
    oh(r), [oh(16), oh(4 + par(6, 2) + 4), oh(par(6, 6))], 'B',
    r'下支路 2 $\Omega$ 與 4 $\Omega$ 串聯 $=6\ \Omega$，與上支路 6 $\Omega$ 並聯 $=3\ \Omega$，再與 4 $\Omega$ 串聯：$R=7\ \Omega$。16 $\Omega$：全部串聯；9.5 $\Omega$：誤把 6 $\Omega$ 只與 2 $\Omega$ 並聯；3 $\Omega$：漏了左邊的 4 $\Omega$。',
    r'Lower branch: 2 $\Omega$ + 4 $\Omega$ $=6\ \Omega$; in parallel with the upper 6 $\Omega$: $3\ \Omega$; in series with the 4 $\Omega$ on the left: $R=7\ \Omega$. 16 $\Omega$: all in series; 9.5 $\Omega$: 6 $\Omega$ wrongly put in parallel with 2 $\Omega$ only; 3 $\Omega$: the left 4 $\Omega$ omitted.',
    fig=XY(E(0.4, 0, 1.6, 0, O(4)) + PAR(1.6, 4.2, 0, [O(6)], [O(2), O(4)]), 0.4, 4.2)))

# MC17 導線短路整個並聯組合
r = 3 + 5
Q.append(mc(2,
    r'圖中一條電阻可忽略不計的導線接在 P、Q 兩點之間。求 X、Y 之間的等效電阻。',
    r'In the figure, a wire of negligible resistance is connected between points P and Q. Find the equivalent resistance between X and Y.',
    oh(r), [oh(3 + par(6, 12) + 5), oh(par(6, 12)), oh(0)], 'A',
    r'導線與 6 $\Omega$、12 $\Omega$ 的並聯組合並聯，令整個組合被短路，所以 $R=3+5=8\ \Omega$。12 $\Omega$：忽略導線（$3+4+5$）；4 $\Omega$：只計並聯組合；0：以為導線令整個網絡短路，但導線只接在 P、Q 之間。',
    r'The wire is in parallel with the combination of 6 $\Omega$ and 12 $\Omega$ and short-circuits the whole combination, so $R=3+5=8\ \Omega$. 12 $\Omega$: ignoring the wire ($3+4+5$); 4 $\Omega$: only the parallel combination; 0: thinking the whole network is shorted, but the wire is only between P and Q.',
    fig=XY(E(0.4, 0, 1.6, 0, O(3)) + PAR(1.6, 3.4, 0, [O(6)], [O(12)]) + short(1.6, 3.4, 0, 1.15) + E(3.4, 0, 4.6, 0, O(5)) +
           N(1.6, 0, 'P', 'below left') + N(3.4, 0, 'Q', 'below right'), 0.4, 4.6)))

# MC18 開關 S 斷開及閉合
r1 = 10 + 30; r2 = 10 + par(30, 15)
Q.append(mc(2,
    r'圖中 S 是一個開關。當 S 斷開及閉合時，X、Y 之間的等效電阻分別是多少？',
    r'S in the figure is a switch. What are the equivalent resistances between X and Y when S is open and when S is closed?',
    (r'S 斷開：%s；S 閉合：%s' % (oh(r1), oh(r2)), r'S open: %s; S closed: %s' % (oh(r1), oh(r2))),
    [(r'S 斷開：%s；S 閉合：%s' % (oh(r1), oh(10)), r'S open: %s; S closed: %s' % (oh(r1), oh(10))),
     (r'S 斷開：%s；S 閉合：%s' % (oh(55), oh(r2)), r'S open: %s; S closed: %s' % (oh(55), oh(r2))),
     (r'S 斷開：%s；S 閉合：%s' % (oh(r2), oh(r1)), r'S open: %s; S closed: %s' % (oh(r2), oh(r1)))], 'C',
    r'S 斷開時，15 $\Omega$ 的支路沒有電流：$R=10+30=40\ \Omega$。S 閉合時，15 $\Omega$ 與 30 $\Omega$ 並聯 $=10\ \Omega$：$R=10+10=20\ \Omega$。10 $\Omega$：以為閉合 S 會令並聯部分短路；55 $\Omega$：S 斷開時仍計入 15 $\Omega$；最後一項把兩者對調。',
    r'With S open, no current flows in the 15 $\Omega$ branch: $R=10+30=40\ \Omega$. With S closed, 15 $\Omega$ and 30 $\Omega$ are in parallel $=10\ \Omega$: $R=10+10=20\ \Omega$. 10 $\Omega$: thinking closing S shorts the parallel part; 55 $\Omega$: counting the 15 $\Omega$ when S is open; the last option swaps the two.',
    fig=XY(E(0.4, 0, 1.6, 0, O(10)) + PAR(1.6, 4.0, 0, [O(30)], [('S', 'S'), O(15)]), 0.4, 4.0)))

# MC19 三個相同電阻器不可能的組合
Q.append(mc(2,
    r'有三個相同的電阻器，每個電阻為 $R$。若三個電阻器都要用上，以下哪個等效電阻是不可能得到的？',
    r'There are three identical resistors, each of resistance $R$. If all three resistors must be used, which of the following equivalent resistances can NOT be obtained?',
    '$2R$', [r'$\dfrac{2R}{3}$', r'$\dfrac{3R}{2}$', r'$\dfrac{R}{3}$'], 'D',
    r'三個都用上的組合：全串聯 $3R$；全並聯 $\dfrac{R}{3}$；兩個並聯後與第三個串聯 $R+\dfrac{R}{2}=\dfrac{3R}{2}$；兩個串聯後與第三個並聯 $\dfrac{2R\times R}{3R}=\dfrac{2R}{3}$。$2R$ 只可以用兩個電阻器串聯得到，不符合「三個都用上」。',
    r'Combinations using all three: all in series $3R$; all in parallel $\dfrac{R}{3}$; two in parallel then in series with the third $R+\dfrac{R}{2}=\dfrac{3R}{2}$; two in series then in parallel with the third $\dfrac{2R\times R}{3R}=\dfrac{2R}{3}$. $2R$ needs only two resistors in series, so it cannot be made using all three.'))

# MC20 變阻器的範圍
rmin = par(12 + 0, 24); rmax = par(12 + 36, 24); close(rmin, 8); close(rmax, 16)
Q.append(mc(2,
    r'圖中變阻器的電阻可由 0 調節至 36 $\Omega$。X、Y 之間的等效電阻的變化範圍是多少？',
    r'The resistance of the rheostat in the figure can be adjusted from 0 to 36 $\Omega$. What is the range of the equivalent resistance between X and Y?',
    (r'%s 至 %s' % (oh(rmin), oh(rmax)), r'%s to %s' % (oh(rmin), oh(rmax))),
    [(r'0 至 %s' % oh(rmax), r'0 to %s' % oh(rmax)),
     (r'%s 至 %s' % (oh(rmin), oh(24)), r'%s to %s' % (oh(rmin), oh(24))),
     (r'%s 至 %s' % (oh(12), oh(48)), r'%s to %s' % (oh(12), oh(48)))], 'A',
    r'上支路 $=12+R_\text{變}$，與 24 $\Omega$ 並聯。$R_\text{變}=0$：$\dfrac{12\times24}{36}=8\ \Omega$；$R_\text{變}=36\ \Omega$：$\dfrac{48\times24}{72}=16\ \Omega$。0：以為變阻器調至 0 便會短路整個網絡；24 $\Omega$：以為最大值等於 24 $\Omega$；12 至 48 $\Omega$：只計上支路，漏了並聯的 24 $\Omega$。',
    r'Upper branch $=12+R_\text{rh}$, in parallel with 24 $\Omega$. $R_\text{rh}=0$: $\dfrac{12\times24}{36}=8\ \Omega$; $R_\text{rh}=36\ \Omega$: $\dfrac{48\times24}{72}=16\ \Omega$. 0: thinking a rheostat at 0 shorts the whole network; 24 $\Omega$: taking 24 $\Omega$ as the maximum; 12 to 48 $\Omega$: the upper branch only, ignoring the 24 $\Omega$ in parallel.',
    fig=XY(PAR(0.4, 3.2, 0, [O(12), ('VR', '')], [O(24)]), 0.4, 3.2)))

# MC21 六邊形電阻線
Rh = 24; seg_ = Rh / 6
r = par(2 * seg_, 4 * seg_)
hexf = PIC
pts = [(1.1 * math.cos(math.radians(90 + 60 * i)), 1.1 * math.sin(math.radians(90 + 60 * i))) for i in range(6)]
hexf += r'\draw[line width=0.9pt] ' + ' -- '.join('(%.3f,%.3f)' % p for p in pts) + ' -- cycle;'
for i, p in enumerate(pts):
    ang = 90 + 60 * i
    hexf += D(p) + r'\node at (%.3f,%.3f) {%s};' % (1.4 * math.cos(math.radians(ang)), 1.4 * math.sin(math.radians(ang)), 'ABCDEF'[i])
hexf += END
Q.append(mc(2,
    r'一條電阻為 24 $\Omega$ 的均勻電阻線屈成一個正六邊形 ABCDEF，如圖所示。求 A、C 兩點之間的等效電阻。',
    r'A uniform resistance wire of resistance 24 $\Omega$ is bent into a regular hexagon ABCDEF, as shown. Find the equivalent resistance between A and C.',
    oh(r), [oh(8), oh(6), oh(16)], 'B',
    r'每邊 $\dfrac{24}{6}=4\ \Omega$。A 至 C 有兩條路徑：A–B–C（$8\ \Omega$）及 A–F–E–D–C（$16\ \Omega$），兩者並聯：$\dfrac{8\times16}{24}=5.33\ \Omega$。8 $\Omega$ 或 16 $\Omega$：只計一條路徑；6 $\Omega$：相對頂點（如 A、D）之間的電阻。',
    r'Each side $=\dfrac{24}{6}=4\ \Omega$. There are two paths from A to C: A–B–C ($8\ \Omega$) and A–F–E–D–C ($16\ \Omega$), in parallel: $\dfrac{8\times16}{24}=5.33\ \Omega$. 8 $\Omega$ or 16 $\Omega$: one path only; 6 $\Omega$: the value between opposite vertices such as A and D.',
    fig=hexf))
close(req([(i, (i + 1) % 6, 4) for i in range(6)], 0, 2), r)

# MC22 導線由中點接到 Y 一端
r = par(4, 6); close(req([('X', 'M', 4), ('M', 'Y', 4), ('X', 'Y', 6), ('M', 'Y', 0)], 'X', 'Y'), r)
Q.append(mc(2,
    r'圖中一條電阻可忽略不計的導線把 M 點連接到網絡的右端。求 X、Y 之間的等效電阻。',
    r'In the figure, a wire of negligible resistance connects point M to the right-hand end of the network. Find the equivalent resistance between X and Y.',
    oh(r), [oh(par(8, 6)), oh(4), oh(14)], 'D',
    r'導線把右邊的 4 $\Omega$ 短路，剩下左邊的 4 $\Omega$ 與 6 $\Omega$ 並聯：$\dfrac{4\times6}{10}=2.4\ \Omega$。3.43 $\Omega$：忽略導線；4 $\Omega$：以為 6 $\Omega$ 亦被短路；14 $\Omega$：全部串聯。',
    r'The wire short-circuits the right-hand 4 $\Omega$; the left 4 $\Omega$ is then in parallel with 6 $\Omega$: $\dfrac{4\times6}{10}=2.4\ \Omega$. 3.43 $\Omega$: ignoring the wire; 4 $\Omega$: thinking the 6 $\Omega$ is also shorted; 14 $\Omega$: all in series.',
    fig=XY(PAR(0.4, 3.6, 0, [O(4), O(4)], [O(6)]) + W((2.0, 0.6), (2.0, 1.2), (3.6, 1.2), (3.6, 0.6)) + D((2.0, 0.6), (3.6, 0.6)) +
           N(2.0, 0.6, 'M', 'below'), 0.4, 3.6)))

# MC23 中間導線令電阻器兩兩並聯
Q.append(mc(2,
    r'圖中一條電阻可忽略不計的導線把 P 點和 Q 點連接。以下哪些陳述正確？\\(1) $R_1$ 與 $R_2$ 串聯。\\(2) $R_1$ 與 $R_3$ 並聯。\\(3) $R_2$ 與 $R_4$ 並聯。',
    r'In the figure, a wire of negligible resistance connects points P and Q. Which of the following statements are correct?\\(1) $R_1$ and $R_2$ are in series.\\(2) $R_1$ and $R_3$ are in parallel.\\(3) $R_2$ and $R_4$ are in parallel.',
    st('23'), [st('1'), st('12'), st('123')], 'C',
    r'導線令 P、Q 成為同一個節點。$R_1$ 和 $R_3$ 都接在 X 端與 P(Q) 之間，所以並聯；$R_2$ 和 $R_4$ 都接在 P(Q) 與 Y 端之間，所以並聯。(1) 錯誤：流經 $R_1$ 的電流在 P 點可以經導線分流，$R_1$ 與 $R_2$ 的電流不一定相同，並非串聯。',
    r'The wire makes P and Q the same node. $R_1$ and $R_3$ are both between the X end and P(Q), so they are in parallel; $R_2$ and $R_4$ are both between P(Q) and the Y end, so they are in parallel. (1) is incorrect: the current in $R_1$ can divide at P through the wire, so $R_1$ and $R_2$ need not carry the same current and are not in series.',
    fig=XY(PAR(0.4, 3.6, 0, ['$R_1$', '$R_2$'], ['$R_3$', '$R_4$']) + W((2.0, 0.6), (2.0, -0.6)) + D((2.0, 0.6), (2.0, -0.6)) +
           N(2.0, 0.62, 'P', 'above') + N(2.0, -0.62, 'Q', 'below'), 0.4, 3.6)))

# MC24 並聯分流
Itot = 1.2; I20 = Itot * 30 / 50
Q.append(mc(2,
    r'一個 20 $\Omega$ 電阻器與一個 30 $\Omega$ 電阻器並聯，流入這個組合的總電流為 1.2 A。流經 20 $\Omega$ 電阻器的電流是多少？',
    r'A 20 $\Omega$ resistor and a 30 $\Omega$ resistor are connected in parallel. The total current entering the combination is 1.2 A. What is the current through the 20 $\Omega$ resistor?',
    sf(I20, 2) + ' A', [sf(Itot - I20, 2) + ' A', sf(Itot / 2, 2) + ' A', sf(Itot, 2) + ' A'], 'A',
    r'等效電阻 $=\dfrac{20\times30}{50}=12\ \Omega$，兩端電壓 $=1.2\times12=14.4$ V，$I_{20}=\dfrac{14.4}{20}=0.72$ A。0.48 A 是流經 30 $\Omega$ 的電流（電阻較大，電流較小）；0.60 A：以為電流平分；1.2 A：以為每條支路的電流都等於總電流。',
    r'Equivalent resistance $=\dfrac{20\times30}{50}=12\ \Omega$, voltage $=1.2\times12=14.4$ V, $I_{20}=\dfrac{14.4}{20}=0.72$ A. 0.48 A is the current in the 30 $\Omega$ (larger resistance, smaller current); 0.60 A: assuming equal sharing; 1.2 A: thinking each branch carries the total current.'))

# MC25 (R + R∥R) ∥ R
r = par(1 + par(1, 1), 1); close(r, 0.6)
F25 = (PIC + Tm(0, 0, 'X') + W((0, 0), (0.4, 0)) + W((0.4, 0.8), (0.4, -0.7)) + W((4.2, 0.8), (4.2, -0.7)) +
       E(0.4, 0.8, 1.8, 0.8, '$R$') + PAR(1.8, 3.4, 0.8, ['$R$'], ['$R$'], dy=0.45) + W((3.4, 0.8), (4.2, 0.8)) +
       E(0.4, -0.7, 4.2, -0.7, '$R$', below=True) + D((0.4, 0), (4.2, 0)) + W((4.2, 0), (4.6, 0)) + Tm(4.6, 0, 'Y', 'right') + END)
Q.append(mc(2,
    r'圖中每個電阻器的電阻均為 $R$。求 X、Y 之間的等效電阻。',
    r'Each resistor in the figure has resistance $R$. Find the equivalent resistance between X and Y.',
    r'$\dfrac{3R}{5}$', [r'$\dfrac{5R}{2}$', r'$\dfrac{3R}{2}$', r'$\dfrac{R}{4}$'], 'B',
    r'上支路：$R+\dfrac{R}{2}=\dfrac{3R}{2}$；與下支路 $R$ 並聯：$\dfrac{\frac{3R}{2}\times R}{\frac{3R}{2}+R}=\dfrac{3R}{5}$。$\dfrac{5R}{2}$：全部串聯成一條路徑；$\dfrac{3R}{2}$：漏了下支路；$\dfrac{R}{4}$：全部並聯。',
    r'Upper branch: $R+\dfrac{R}{2}=\dfrac{3R}{2}$; in parallel with the lower $R$: $\dfrac{\frac{3R}{2}\times R}{\frac{3R}{2}+R}=\dfrac{3R}{5}$. $\dfrac{5R}{2}$: everything in one series path; $\dfrac{3R}{2}$: the lower branch omitted; $\dfrac{R}{4}$: all in parallel.',
    fig=F25))

# MC26 求未知電阻 R
Rx = 6; close(4 + par(Rx, 6), 7)
Q.append(mc(2,
    r'圖中 X、Y 之間的等效電阻為 7 $\Omega$。求 $R$。',
    r'The equivalent resistance between X and Y in the figure is 7 $\Omega$. Find $R$.',
    oh(Rx), [oh(3), oh(2), oh(12)], 'D',
    r'並聯部分 $=7-4=3\ \Omega$；$\dfrac{1}{3}=\dfrac{1}{R}+\dfrac{1}{6}$，$R=6\ \Omega$。3 $\Omega$：把並聯部分的電阻當作 $R$；2 $\Omega$：用 $\dfrac{1}{R}=\dfrac{1}{3}+\dfrac{1}{6}$（應相減）；12 $\Omega$：用 $R=3+3+6$ 等錯誤相加。',
    r'Parallel part $=7-4=3\ \Omega$; $\dfrac{1}{3}=\dfrac{1}{R}+\dfrac{1}{6}$, $R=6\ \Omega$. 3 $\Omega$: taking the parallel value as $R$; 2 $\Omega$: using $\dfrac{1}{R}=\dfrac{1}{3}+\dfrac{1}{6}$ (should subtract); 12 $\Omega$: wrongly adding $3+3+6$.',
    fig=XY(E(0.4, 0, 1.6, 0, O(4)) + PAR(1.6, 3.2, 0, ['$R$'], [O(6)]), 0.4, 3.2)))

# MC27 電池電流
Rt = 4 + par(10, 15); I = 9.0 / Rt; close(Rt, 10)
Q.append(mc(2,
    r'圖示電路中，%s。流經電池的電流是多少？' % NB[0],
    r'In the circuit shown, %s. What is the current through the battery?' % NB[1],
    sf(I, 2) + ' A', [sf(9 / 29, 2) + ' A', sf(9 / 6, 2) + ' A', sf(9 / 4, 2) + ' A'], 'C',
    r'$R=4+\dfrac{10\times15}{25}=4+6=10\ \Omega$，$I=\dfrac{9.0}{10}=0.90$ A。0.31 A：全部當串聯（29 $\Omega$）；1.5 A：只用並聯部分；2.3 A：只用 4 $\Omega$。',
    r'$R=4+\dfrac{10\times15}{25}=4+6=10\ \Omega$, $I=\dfrac{9.0}{10}=0.90$ A. 0.31 A: all in series (29 $\Omega$); 1.5 A: the parallel part only; 2.3 A: the 4 $\Omega$ only.',
    fig=LOOP(E(0, 0, 1.3, 0, O(4)) + PAR(1.3, 3.1, 0, [O(10)], [O(15)]), 0, 3.1, '9.0 V', yb=-1.65)))

# MC28 支路中的安培計
Rt = 8 + par(6, 12); I = 6.0 / Rt; Vp = I * par(6, 12); IA = Vp / 6
Q.append(mc(2,
    r'圖示電路中，%s，安培計是理想的。安培計的讀數是多少？' % NB[0],
    r'In the circuit shown, %s and the ammeter is ideal. What is the reading of the ammeter?' % NB[1],
    sf(IA, 2) + ' A', [sf(I, 2) + ' A', sf(6 / 6, 2) + ' A', sf(Vp / 12, 2) + ' A'], 'B',
    r'$R=8+\dfrac{6\times12}{18}=12\ \Omega$，$I=\dfrac{6.0}{12}=0.50$ A；並聯部分兩端電壓 $=0.50\times4=2.0$ V，$I_A=\dfrac{2.0}{6}=0.33$ A。0.50 A 是總電流；1.0 A：以為 6 $\Omega$ 兩端有 6.0 V；0.17 A 是流經 12 $\Omega$ 的電流。',
    r'$R=8+\dfrac{6\times12}{18}=12\ \Omega$, $I=\dfrac{6.0}{12}=0.50$ A; voltage across the parallel part $=0.50\times4=2.0$ V, $I_A=\dfrac{2.0}{6}=0.33$ A. 0.50 A is the total current; 1.0 A: assuming 6.0 V across the 6 $\Omega$; 0.17 A is the current in the 12 $\Omega$.',
    fig=LOOP(E(0, 0, 1.3, 0, O(8)) + PAR(1.3, 3.7, 0, [O(6), ('A', '')], [O(12)]), 0, 3.7, '6.0 V', yb=-1.65)))

# MC29 伏特計接在並聯組合兩端
Rt = 6 + par(8, 24); I = 12 / Rt; Vv = I * par(8, 24)
Q.append(mc(2,
    r'圖示電路中，%s，伏特計是理想的。伏特計的讀數是多少？' % NB[0],
    r'In the circuit shown, %s and the voltmeter is ideal. What is the reading of the voltmeter?' % NB[1],
    sf(Vv, 2) + ' V', [sf(12, 2) + ' V', sf(12 * 8 / 38, 2) + ' V', sf(12 * 6 / 38, 2) + ' V'], 'A',
    r'並聯部分 $=\dfrac{8\times24}{32}=6\ \Omega$，與 6 $\Omega$ 串聯，電壓平分：$V=12\times\dfrac{6}{12}=6.0$ V。12 V：以為伏特計讀數等於電池電壓；2.5 V 和 1.9 V：誤把 8 $\Omega$、24 $\Omega$、6 $\Omega$ 全部串聯（38 $\Omega$）後計算其中一個的電壓。',
    r'Parallel part $=\dfrac{8\times24}{32}=6\ \Omega$, in series with 6 $\Omega$, so the voltage is shared equally: $V=12\times\dfrac{6}{12}=6.0$ V. 12 V: taking the reading as the battery voltage; 2.5 V and 1.9 V: all three resistors wrongly put in series (38 $\Omega$).',
    fig=LOOP(E(0, 0, 1.3, 0, O(6)) + PAR(1.3, 3.1, 0, [O(8)], [O(24)]) + over(1.3, 3.1, 0, 'V', 1.25), 0, 3.1, '12 V', yb=-1.65)))

# MC31 導線意外接在 L1 兩端
Q.append(mc(2,
    r'三個相同的燈泡 L$_1$、L$_2$、L$_3$ 接到電池，%s。假設燈泡的電阻不變。一條電阻可忽略不計的導線意外地接在 L$_1$ 的兩端，如圖所示。流經 L$_2$ 的電流會怎樣改變？' % NB[0],
    r'Three identical lamps L$_1$, L$_2$ and L$_3$ are connected to a battery; %s. Assume the resistances of the lamps are constant. A wire of negligible resistance is accidentally connected across L$_1$, as shown. How does the current through L$_2$ change?' % NB[1],
    ('變為原來的 3 倍', 'becomes 3 times the original'),
    [('變為原來的 2 倍', 'becomes 2 times the original'), ('變為原來的 1.5 倍', 'becomes 1.5 times the original'),
     ('保持不變', 'remains unchanged')], 'D',
    r'設每個燈泡電阻為 $R$，電池電壓為 $V$。接導線前：總電阻 $R+\dfrac{R}{2}=\dfrac{3R}{2}$，總電流 $\dfrac{2V}{3R}$，流經 L$_2$ 的電流 $\dfrac{V}{3R}$。L$_1$ 被短路後：L$_2$、L$_3$ 兩端電壓為 $V$，流經 L$_2$ 的電流 $\dfrac{V}{R}$，是原來的 3 倍。2 倍：誤以為 L$_2$ 原本分得 $\dfrac{V}{2}$；1.5 倍：只比較總電阻 $\dfrac{3R}{2}$ 與 $R$；保持不變：以為短路只影響 L$_1$。',
    r'Let each lamp have resistance $R$ and the battery voltage be $V$. Before: total resistance $R+\dfrac{R}{2}=\dfrac{3R}{2}$, total current $\dfrac{2V}{3R}$, current in L$_2$ $=\dfrac{V}{3R}$. After L$_1$ is shorted: voltage across L$_2$ and L$_3$ is $V$, current in L$_2$ $=\dfrac{V}{R}$, i.e. 3 times. 2 times: thinking L$_2$ had $\dfrac{V}{2}$ before; 1.5 times: comparing only the total resistances; unchanged: thinking the short affects L$_1$ only.',
    fig=LOOP(E(0, 0, 1.3, 0, 'L$_1$', 'L', below=True) + short(0, 1.3, 0, 0.7) + PAR(1.3, 3.1, 0, [('L', 'L$_2$')], [('L', 'L$_3$')]), 0, 3.1, '', yb=-1.65)))

# MC32 四個 8 Ω 電阻器組成 8 Ω
Q.append(mc(2,
    r'有四個相同的 8 $\Omega$ 電阻器。以下哪種接法的等效電阻為 8 $\Omega$？',
    r'There are four identical 8 $\Omega$ resistors. Which of the following arrangements has an equivalent resistance of 8 $\Omega$?',
    ('先把兩個串聯，另外兩個亦串聯，再把兩組並聯', 'two in series, the other two in series, and the two pairs connected in parallel'),
    [('四個全部並聯', 'all four in parallel'),
     ('三個並聯後再與第四個串聯', 'three in parallel, then in series with the fourth'),
     ('三個串聯後再與第四個並聯', 'three in series, then in parallel with the fourth')], 'A',
    r'兩組各 $8+8=16\ \Omega$，並聯 $=\dfrac{16}{2}=8\ \Omega$。四個並聯 $=2\ \Omega$；三個並聯再串聯一個 $=\dfrac{8}{3}+8=10.7\ \Omega$；三個串聯再並聯一個 $=\dfrac{24\times8}{32}=6\ \Omega$。',
    r'Each pair $=8+8=16\ \Omega$; in parallel $=\dfrac{16}{2}=8\ \Omega$. All four in parallel $=2\ \Omega$; three in parallel plus one in series $=\dfrac{8}{3}+8=10.7\ \Omega$; three in series in parallel with one $=\dfrac{24\times8}{32}=6\ \Omega$.'))

# MC34 電阻器兩端接在同一條導線上
Q.append(mc(2,
    r'求圖中 X、Y 之間的等效電阻。',
    r'Find the equivalent resistance between X and Y in the figure.',
    oh(9), [oh(par(9, 4)), oh(13), oh(6 + par(3, 4))], 'B',
    r'4 $\Omega$ 電阻器的兩端都接在 6 $\Omega$ 與 3 $\Omega$ 之間的同一段導線上，兩端之間沒有電壓，所以沒有電流流經它，可以略去：$R=6+3=9\ \Omega$。2.77 $\Omega$：誤把 4 $\Omega$ 與整個串聯組合並聯；13 $\Omega$：全部串聯；7.71 $\Omega$：誤把 4 $\Omega$ 與 3 $\Omega$ 並聯。',
    r'Both ends of the 4 $\Omega$ resistor are on the same piece of wire between the 6 $\Omega$ and the 3 $\Omega$, so there is no voltage across it and no current through it; it can be ignored: $R=6+3=9\ \Omega$. 2.77 $\Omega$: 4 $\Omega$ wrongly in parallel with the whole series combination; 13 $\Omega$: all in series; 7.71 $\Omega$: 4 $\Omega$ wrongly in parallel with 3 $\Omega$.',
    fig=XY(E(0.4, 0, 1.6, 0, O(6)) + W((1.6, 0), (3.6, 0)) + over(2.0, 3.2, 0, 'R', 0.7, O(4)) + E(3.6, 0, 4.8, 0, O(3)), 0.4, 4.8)))
close(req([('X', 'P', 6), ('P', 'P', 4), ('P', 'Y', 3)], 'X', 'Y'), 9)

# MC36 多並聯一個電阻器
Q.append(mc(2,
    r'兩個電阻器並聯後接到一個電池，%s。現把第三個電阻器與它們並聯。以下哪些陳述正確？\\(1) 流經原來兩個電阻器的電流保持不變。\\(2) 流經電池的電流增加。\\(3) 電路的等效電阻減少。' % NB[0],
    r'Two resistors are connected in parallel to a battery; %s. A third resistor is now connected in parallel with them. Which of the following statements are correct?\\(1) The currents through the original two resistors remain unchanged.\\(2) The current through the battery increases.\\(3) The equivalent resistance of the circuit decreases.' % NB[1],
    st('123'), [st('3'), st('23'), st('13')], 'D',
    r'(1) 正確：每個並聯電阻器兩端的電壓仍等於電池電壓，電流 $\dfrac{V}{R}$ 不變。(2) 正確：多了一條支路，總電流 = 各支路電流之和，所以增加。(3) 正確：並聯多一個電阻器，等效電阻減少。',
    r'(1) Correct: the voltage across each parallel resistor is still the battery voltage, so $\dfrac{V}{R}$ is unchanged. (2) Correct: there is an extra branch and the total current is the sum of the branch currents. (3) Correct: adding a resistor in parallel decreases the equivalent resistance.'))

# MC39 安培計接在電阻器兩端
Q.append(mc(2,
    r'圖示電路中，%s。一個理想安培計接在 4 $\Omega$ 電阻器的兩端。安培計的讀數是多少？' % NB[0],
    r'In the circuit shown, %s. An ideal ammeter is connected across the 4 $\Omega$ resistor. What is the reading of the ammeter?' % NB[1],
    '3.0 A', ['1.0 A', '0', '1.5 A'], 'C',
    r'理想安培計的電阻可忽略不計，接在 4 $\Omega$ 兩端便令它短路，電流全部經安培計流過：$I=\dfrac{6.0}{2}=3.0$ A。1.0 A：以為電流仍經 2 $\Omega$ 與 4 $\Omega$ 串聯（$\dfrac{6.0}{6}$）；0：以為安培計不在主電路中便沒有電流；1.5 A：用 $\dfrac{6.0}{4}$。',
    r'An ideal ammeter has negligible resistance, so connecting it across the 4 $\Omega$ short-circuits that resistor and all the current goes through the ammeter: $I=\dfrac{6.0}{2}=3.0$ A. 1.0 A: still using 2 $\Omega$ + 4 $\Omega$ ($\dfrac{6.0}{6}$); 0: thinking no current flows because the ammeter is not in the main loop; 1.5 A: using $\dfrac{6.0}{4}$.',
    fig=LOOP(E(0, 0, 1.3, 0, O(2)) + E(1.3, 0, 2.6, 0, O(4), below=True) + over(1.3, 2.6, 0, 'A', 0.8), 0, 2.6, '6.0 V', yb=-1.3)))

# MC40 剪成三段再並聯
Q.append(mc(2,
    r'一條電阻為 36 $\Omega$ 的均勻電阻線剪成長度相等的三段，再把三段並排，兩端分別扭在一起，即三段並聯。新組合的電阻是多少？',
    r'A uniform resistance wire of resistance 36 $\Omega$ is cut into three pieces of equal length. The three pieces are placed side by side with their ends twisted together, i.e. connected in parallel. What is the resistance of the new combination?',
    oh(4), [oh(12), oh(36), oh(108)], 'A',
    r'每段 $\dfrac{36}{3}=12\ \Omega$；三段並聯：$\dfrac{12}{3}=4\ \Omega$。12 $\Omega$：只計一段；36 $\Omega$：以為電阻不變；108 $\Omega$：誤用 $3\times36$。',
    r'Each piece $=\dfrac{36}{3}=12\ \Omega$; three in parallel: $\dfrac{12}{3}=4\ \Omega$. 12 $\Omega$: one piece only; 36 $\Omega$: thinking the resistance is unchanged; 108 $\Omega$: using $3\times36$.'))

# MC41 支路電流比
Q.append(mc(2,
    r'圖中 X、Y 接到一個電池。流經 6 $\Omega$ 電阻器的電流與流經 4 $\Omega$ 電阻器的電流之比是多少？',
    r'X and Y in the figure are connected to a battery. What is the ratio of the current through the 6 $\Omega$ resistor to the current through the 4 $\Omega$ resistor?',
    '2 : 1', ['1 : 2', '2 : 3', '3 : 2'], 'A',
    r'兩條支路兩端電壓相同。下支路 $4+8=12\ \Omega$，電流與支路電阻成反比：$I_6:I_4=12:6=2:1$。1 : 2：比例倒轉；2 : 3 或 3 : 2：只用 4 $\Omega$ 與 6 $\Omega$ 比較，漏了 8 $\Omega$。',
    r'The two branches have the same voltage. Lower branch $=4+8=12\ \Omega$; current is inversely proportional to branch resistance: $I_6:I_4=12:6=2:1$. 1 : 2: ratio inverted; 2 : 3 or 3 : 2: comparing 4 $\Omega$ with 6 $\Omega$ only, omitting the 8 $\Omega$.',
    fig=XY(PAR(0.4, 3.0, 0, [O(6)], [O(4), O(8)]), 0.4, 3.0)))

# MC43 串聯電阻器與並聯電阻器的電壓比
Q.append(mc(2,
    r'圖中三個電阻器 $R_1$、$R_2$、$R_3$ 的電阻相同，%s。$R_1$ 兩端的電壓與 $R_2$ 兩端的電壓之比是多少？' % NB[0],
    r'The three resistors $R_1$, $R_2$ and $R_3$ in the figure have the same resistance; %s. What is the ratio of the voltage across $R_1$ to the voltage across $R_2$?' % NB[1],
    '2 : 1', ['1 : 1', '1 : 2', '3 : 1'], 'B',
    r'$R_2$、$R_3$ 並聯 $=\dfrac{R}{2}$，與 $R_1$ 串聯，電流相同，電壓與電阻成正比：$V_1:V_2=R:\dfrac{R}{2}=2:1$。1 : 1：以為電阻相同電壓便相同；1 : 2：比例倒轉；3 : 1：以為 $R_1$ 的電壓是總電壓。',
    r'$R_2$ and $R_3$ in parallel $=\dfrac{R}{2}$, in series with $R_1$; same current, so voltage is proportional to resistance: $V_1:V_2=R:\dfrac{R}{2}=2:1$. 1 : 1: thinking equal resistors have equal voltages; 1 : 2: inverted; 3 : 1: taking $V_1$ as the total voltage.',
    fig=LOOP(E(0, 0, 1.3, 0, '$R_1$') + PAR(1.3, 2.9, 0, ['$R_2$'], ['$R_3$']), 0, 2.9, '', yb=-1.65)))

# MC M-a 懸空的電阻器沒有電流
Fma = (PIC + Tm(0, 0, 'X') + E(0, 0, 1.6, 0, O(6)) + E(1.6, 0, 3.2, 0, O(3)) + Tm(3.2, 0, 'Y', 'right') +
       E(1.6, 0, 1.6, -1.4, O(2)) + Tm(1.6, -1.4, 'Z', 'below') + D((1.6, 0)) + N(1.6, 0, 'O', 'above') + END)
Q.append(mc(2,
    r'圖中三個電阻器接到 O 點，X、Y、Z 是三個端鈕。求 X、Y 之間的等效電阻。',
    r'In the figure, three resistors are joined at point O. X, Y and Z are three terminals. Find the equivalent resistance between X and Y.',
    oh(9), [oh(11), oh(6 + par(3, 2)), oh(par(6, 3))], 'C',
    r'Z 端沒有接到任何東西，2 $\Omega$ 電阻器沒有電流，可以略去。X 至 Y 只有 6 $\Omega$ 與 3 $\Omega$ 串聯：$R=9\ \Omega$。11 $\Omega$：把 2 $\Omega$ 也加上；7.2 $\Omega$：誤把 2 $\Omega$ 與 3 $\Omega$ 並聯；2 $\Omega$：誤當 6 $\Omega$ 與 3 $\Omega$ 並聯。',
    r'Terminal Z is not connected to anything, so no current flows in the 2 $\Omega$ resistor and it can be ignored. Between X and Y there are only 6 $\Omega$ and 3 $\Omega$ in series: $R=9\ \Omega$. 11 $\Omega$: adding the 2 $\Omega$ as well; 7.2 $\Omega$: 2 $\Omega$ wrongly in parallel with 3 $\Omega$; 2 $\Omega$: 6 $\Omega$ and 3 $\Omega$ wrongly in parallel.',
    fig=Fma))

# MC M-b 閉合開關後電池電流
I1 = 6.0 / (4 + 6); I2 = 6.0 / (4 + par(6, 12))
Q.append(mc(2,
    r'圖示電路中，%s。開關 S 起初斷開。S 閉合前及閉合後，流經電池的電流分別是多少？' % NB[0],
    r'In the circuit shown, %s. The switch S is initially open. What are the currents through the battery before and after S is closed?' % NB[1],
    (r'閉合前：%s A；閉合後：%s A' % (sf(I1, 2), sf(I2, 2)), r'before: %s A; after: %s A' % (sf(I1, 2), sf(I2, 2))),
    [(r'閉合前：%s A；閉合後：%s A' % (sf(I1, 2), sf(6 / 22, 2)), r'before: %s A; after: %s A' % (sf(I1, 2), sf(6 / 22, 2))),
     (r'閉合前：%s A；閉合後：%s A' % (sf(I2, 2), sf(I1, 2)), r'before: %s A; after: %s A' % (sf(I2, 2), sf(I1, 2))),
     (r'閉合前：%s A；閉合後：%s A' % (sf(I1, 2), sf(6 / 4, 2)), r'before: %s A; after: %s A' % (sf(I1, 2), sf(6 / 4, 2)))], 'D',
    r'閉合前：$R=4+6=10\ \Omega$，$I=0.60$ A。閉合後：6 $\Omega$ 與 12 $\Omega$ 並聯 $=4\ \Omega$，$R=8\ \Omega$，$I=\dfrac{6.0}{8}=0.75$ A。0.27 A：閉合後誤把 12 $\Omega$ 串聯（22 $\Omega$）；1.5 A：以為閉合 S 令並聯部分短路；另一項把兩者對調。',
    r'Before: $R=4+6=10\ \Omega$, $I=0.60$ A. After: 6 $\Omega$ and 12 $\Omega$ in parallel $=4\ \Omega$, $R=8\ \Omega$, $I=\dfrac{6.0}{8}=0.75$ A. 0.27 A: 12 $\Omega$ wrongly in series (22 $\Omega$); 1.5 A: thinking closing S shorts the parallel part; the other option swaps the two.',
    fig=LOOP(E(0, 0, 1.3, 0, O(4)) + PAR(1.3, 3.7, 0, [O(6)], [('S', 'S'), O(12)]), 0, 3.7, '6.0 V', yb=-1.65)))

# MC M-c 移去一個並聯電阻器
Q.append(mc(2,
    r'四個相同的電阻器並聯後接到一個電池，%s。流經電池的電流為 2.0 A。若移去其中一個電阻器，流經電池的電流變為多少？' % NB[0],
    r'Four identical resistors are connected in parallel to a battery; %s. The current through the battery is 2.0 A. If one of the resistors is removed, what does the current through the battery become?' % NB[1],
    '1.5 A', ['2.0 A', '2.7 A', '0.50 A'], 'A',
    r'每個電阻器兩端的電壓都等於電池電壓，各分得 $\dfrac{2.0}{4}=0.50$ A。移去一個後，其餘三個的電流不變：$3\times0.50=1.5$ A。2.0 A：以為總電流不變；2.7 A：誤用 $2.0\times\dfrac{4}{3}$；0.50 A 是一個電阻器的電流。',
    r'Each resistor has the battery voltage across it and carries $\dfrac{2.0}{4}=0.50$ A. After one is removed, the other three still carry 0.50 A each: $3\times0.50=1.5$ A. 2.0 A: thinking the total current is unchanged; 2.7 A: using $2.0\times\dfrac{4}{3}$; 0.50 A is the current in one resistor.'))

# =====================================================================
# MC 難（10）
# =====================================================================
# MC30 平衡：連接中點的開關
R0 = 10
ro = req([('X', 'M', R0), ('M', 'Y', R0), ('X', 'N', R0), ('N', 'Y', R0)], 'X', 'Y')
rc = req([('X', 'M', R0), ('M', 'Y', R0), ('X', 'N', R0), ('N', 'Y', R0), ('M', 'N', 0)], 'X', 'Y')
close(ro, 10); close(rc, 10)
Q.append(mc(3,
    r'圖中四個電阻器的電阻均為 10 $\Omega$，開關 S 接在 M、N 兩點之間。閉合 S 後，X、Y 之間的等效電阻會怎樣改變？',
    r'In the figure, each of the four resistors has resistance 10 $\Omega$, and the switch S is connected between points M and N. How does the equivalent resistance between X and Y change after S is closed?',
    ('保持不變（10 $\\Omega$）', 'remains unchanged (10 $\\Omega$)'),
    [('由 10 $\\Omega$ 減至 5 $\\Omega$', 'decreases from 10 $\\Omega$ to 5 $\\Omega$'),
     ('由 10 $\\Omega$ 增至 20 $\\Omega$', 'increases from 10 $\\Omega$ to 20 $\\Omega$'),
     ('由 20 $\\Omega$ 減至 10 $\\Omega$', 'decreases from 20 $\\Omega$ to 10 $\\Omega$')], 'C',
    r'S 斷開：兩條 20 $\Omega$ 支路並聯 $=10\ \Omega$。S 閉合：左邊兩個 10 $\Omega$ 並聯 $=5\ \Omega$，右邊亦 $=5\ \Omega$，串聯 $=10\ \Omega$。兩條支路完全相同，X 與 M 之間的電壓等於 X 與 N 之間的電壓（都是 X、Y 之間電壓的一半），所以 M、N 之間沒有電壓，閉合 S 後沒有電流流經 S，等效電阻不變。其他選項：以為閉合 S 必定令電阻減少，或計錯斷開時的電阻（20 $\Omega$）。',
    r'S open: two 20 $\Omega$ branches in parallel $=10\ \Omega$. S closed: the two left 10 $\Omega$ in parallel $=5\ \Omega$, the two right also $5\ \Omega$, in series $=10\ \Omega$. The two branches are identical, so the voltage between X and M equals that between X and N (each is half of the voltage between X and Y). There is no voltage between M and N, so no current flows through S and the equivalent resistance is unchanged. Other options: assuming closing S must reduce the resistance, or taking the open value as 20 $\Omega$.',
    fig=XY(PAR(0.4, 3.6, 0, [O(10), O(10)], [O(10), O(10)]) + E(2.0, 0.6, 2.0, -0.6, 'S', 'S') + D((2.0, 0.6), (2.0, -0.6)) +
           N(2.0, 0.62, 'M', 'above') + N(2.0, -0.62, 'N', 'below'), 0.4, 3.6)))

# MC35 交叉導線令三個電阻器並聯
R0 = 9
r = req([('X', 'A', R0), ('A', 'B', R0), ('B', 'Y', R0), ('X', 'B', 0), ('A', 'Y', 0)], 'X', 'Y'); close(r, 3)
F35 = (PIC + Tm(0, 0, 'X') + W((0, 0), (0.4, 0)) + E(0.4, 0, 1.7, 0, O(9)) + E(1.7, 0, 3.0, 0, O(9)) + E(3.0, 0, 4.3, 0, O(9)) +
       W((4.3, 0), (4.7, 0)) + Tm(4.7, 0, 'Y', 'right') +
       W((0.4, 0), (0.4, 0.75), (3.0, 0.75), (3.0, 0)) + W((1.7, 0), (1.7, -0.75), (4.3, -0.75), (4.3, 0)) +
       D((0.4, 0), (1.7, 0), (3.0, 0), (4.3, 0)) + N(1.7, 0, 'A', 'above left') + N(3.0, 0, 'B', 'below right') + END)
Q.append(mc(3,
    r'圖中三個 9 $\Omega$ 電阻器排成一行，並用兩條電阻可忽略不計的導線分別把 X 端連接到 B 點，及把 A 點連接到 Y 端。求 X、Y 之間的等效電阻。',
    r'In the figure, three 9 $\Omega$ resistors are drawn in a row. Two wires of negligible resistance connect the X end to point B, and point A to the Y end. Find the equivalent resistance between X and Y.',
    oh(3), [oh(27), oh(9), oh(4.5)], 'B',
    r'導線令 X 端與 B 同一節點，A 與 Y 端同一節點。左邊電阻器接在 X、A（即 X、Y）之間，中間的接在 A、B（即 Y、X）之間，右邊的接在 B、Y（即 X、Y）之間，三者都接在 X、Y 之間，所以並聯：$R=\dfrac{9}{3}=3\ \Omega$。27 $\Omega$：以為排成一行便是串聯；9 $\Omega$：以為兩個被短路只剩一個；4.5 $\Omega$：以為只有兩個並聯。',
    r'The wires make the X end and B one node, and A and the Y end one node. The left resistor is between X and A (i.e. X and Y), the middle one between A and B (i.e. Y and X), and the right one between B and Y (i.e. X and Y). All three are between X and Y, so they are in parallel: $R=\dfrac{9}{3}=3\ \Omega$. 27 $\Omega$: thinking a row means series; 9 $\Omega$: thinking two are shorted; 4.5 $\Omega$: only two in parallel.',
    fig=F35))

# MC37 三級梯形網絡
R0 = 8
edges = [('X', 'P1', R0), ('P1', 'P2', R0), ('P2', 'P3', R0), ('P1', 'Y', R0), ('P2', 'Y', R0), ('P3', 'Y', R0)]
r = req(edges, 'X', 'Y'); close(r, 13)
F37 = (PIC + Tm(0, 0.9, 'X') + E(0, 0.9, 1.5, 0.9, O(8)) + E(1.5, 0.9, 3.0, 0.9, O(8)) + E(3.0, 0.9, 4.5, 0.9, O(8)) +
       E(1.5, 0.9, 1.5, -0.9, O(8)) + E(3.0, 0.9, 3.0, -0.9, O(8)) + E(4.5, 0.9, 4.5, -0.9, O(8)) +
       W((0, -0.9), (4.5, -0.9)) + Tm(0, -0.9, 'Y') + D((1.5, 0.9), (3.0, 0.9), (1.5, -0.9), (3.0, -0.9)) + END)
Q.append(mc(3,
    r'圖中六個電阻器的電阻均為 8 $\Omega$。求 X、Y 之間的等效電阻。',
    r'In the figure, each of the six resistors has resistance 8 $\Omega$. Find the equivalent resistance between X and Y.',
    oh(r), [oh(48), oh(8 + par(8, 16)), oh(par(8, 8, 8) + 8)], 'D',
    r'由最右端開始簡化：右邊兩個串聯 $=16\ \Omega$；與中間的直立電阻器並聯 $=\dfrac{8\times16}{24}=\dfrac{16}{3}\ \Omega$；加 8 $\Omega$ $=\dfrac{40}{3}\ \Omega$；與左邊直立電阻器並聯 $=\dfrac{8\times40/3}{8+40/3}=5\ \Omega$；再加 8 $\Omega$：$R=13\ \Omega$。48 $\Omega$：全部串聯；13.3 $\Omega$：少計了一級；10.7 $\Omega$：誤把三個直立電阻器當並聯。',
    r'Simplify from the right-hand end: the two on the right in series $=16\ \Omega$; in parallel with the middle vertical resistor $=\dfrac{8\times16}{24}=\dfrac{16}{3}\ \Omega$; plus 8 $\Omega$ $=\dfrac{40}{3}\ \Omega$; in parallel with the left vertical resistor $=\dfrac{8\times40/3}{8+40/3}=5\ \Omega$; plus 8 $\Omega$: $R=13\ \Omega$. 48 $\Omega$: all in series; 13.3 $\Omega$: one stage too few; 10.7 $\Omega$: the three vertical resistors wrongly taken as parallel.',
    fig=F37))

# MC38 平衡電橋
edges = [('X', 'M', 2), ('M', 'Y', 4), ('X', 'N', 3), ('N', 'Y', 6), ('M', 'N', 5)]
r = req(edges, 'X', 'Y'); close(r, par(6, 9))
Q.append(mc(3,
    r'求圖中 X、Y 之間的等效電阻。',
    r'Find the equivalent resistance between X and Y in the figure.',
    oh(r), [oh(20), oh(2 + 5 + 6), oh(par(2 + 4, 3 + 6, 5))], 'C',
    r'$\dfrac{2}{4}=\dfrac{3}{6}$，所以 2 $\Omega$ 兩端的電壓等於 3 $\Omega$ 兩端的電壓（都是 X、Y 之間電壓的 $\dfrac{1}{3}$），5 $\Omega$ 兩端沒有電壓，沒有電流流經它，可以略去。$R=\dfrac{6\times9}{15}=3.6\ \Omega$。20 $\Omega$：全部串聯；13 $\Omega$：只計 X–M–N–Y 一條路徑；2.09 $\Omega$：誤把 5 $\Omega$ 當作第三條並聯支路（$6\ \Omega$、$9\ \Omega$、$5\ \Omega$ 並聯）。',
    r'$\dfrac{2}{4}=\dfrac{3}{6}$, so the voltage across 2 $\Omega$ equals that across 3 $\Omega$ (each is $\dfrac{1}{3}$ of the voltage between X and Y). There is no voltage across the 5 $\Omega$ and no current through it, so it can be ignored. $R=\dfrac{6\times9}{15}=3.6\ \Omega$. 20 $\Omega$: all in series; 13 $\Omega$: only the path X–M–N–Y; 2.09 $\Omega$: the 5 $\Omega$ wrongly taken as a third parallel branch (6 $\Omega$, 9 $\Omega$ and 5 $\Omega$ in parallel).',
    fig=XY(PAR(0.4, 3.6, 0, [O(2), O(4)], [O(3), O(6)]) + E(2.0, 0.6, 2.0, -0.6, O(5)) + D((2.0, 0.6), (2.0, -0.6)) +
           N(2.0, 0.62, 'M', 'above') + N(2.0, -0.62, 'N', 'below'), 0.4, 3.6)))

# MC44 正方形加對角線
R0 = 4
sqe = [('A', 'B', R0), ('B', 'C', R0), ('C', 'D', R0), ('D', 'A', R0), ('A', 'C', R0)]
rAC = req(sqe, 'A', 'C'); rBD = req(sqe, 'B', 'D'); close(rAC, 2); close(rBD, 4)
Fsq = (PIC + E(0, 2, 2, 2, '') + E(2, 2, 2, 0, '') + E(2, 0, 0, 0, '') + E(0, 0, 0, 2, '') + E(0, 2, 2, 0, '') +
       D((0, 2), (2, 2), (2, 0), (0, 0)) + N(0, 2, 'A', 'above left') + N(2, 2, 'B', 'above right') +
       N(2, 0, 'C', 'below right') + N(0, 0, 'D', 'below left') + END)
Q.append(mc(3,
    r'五個電阻均為 4 $\Omega$ 的電阻器連接成正方形 ABCD 及對角線 AC，如圖所示。A、C 之間的等效電阻與 B、D 之間的等效電阻分別是多少？',
    r'Five resistors, each of resistance 4 $\Omega$, are connected to form a square ABCD with a diagonal AC, as shown. What are the equivalent resistance between A and C and that between B and D?',
    (r'A、C：%s；B、D：%s' % (oh(rAC), oh(rBD)), r'A, C: %s; B, D: %s' % (oh(rAC), oh(rBD))),
    [(r'A、C：%s；B、D：%s' % (oh(rBD), oh(rAC)), r'A, C: %s; B, D: %s' % (oh(rBD), oh(rAC))),
     (r'A、C：%s；B、D：%s' % (oh(rAC), oh(rAC)), r'A, C: %s; B, D: %s' % (oh(rAC), oh(rAC))),
     (r'A、C：%s；B、D：%s' % (oh(rAC), oh(8 / 3)), r'A, C: %s; B, D: %s' % (oh(rAC), oh(8 / 3)))], 'B',
    r'A、C 之間：A–B–C（8 $\Omega$）、A–D–C（8 $\Omega$）及 AC（4 $\Omega$）三條路徑並聯：$\dfrac{1}{R}=\dfrac{1}{8}+\dfrac{1}{8}+\dfrac{1}{4}$，$R=2\ \Omega$。B、D 之間：由對稱，B–A–D 與 B–C–D 兩條路徑完全相同，B 與 A 之間的電壓等於 B 與 C 之間的電壓（都是 B、D 之間電壓的一半），所以 A、C 之間沒有電壓，AC 沒有電流，可略去：B–A–D 與 B–C–D 兩條 8 $\Omega$ 路徑並聯 $=4\ \Omega$。2.67 $\Omega$：以為 B、D 之間也有三條並聯路徑。',
    r'Between A and C: paths A–B–C (8 $\Omega$), A–D–C (8 $\Omega$) and AC (4 $\Omega$) in parallel: $\dfrac{1}{R}=\dfrac{1}{8}+\dfrac{1}{8}+\dfrac{1}{4}$, $R=2\ \Omega$. Between B and D: by symmetry the paths B–A–D and B–C–D are identical, so the voltage between B and A equals that between B and C (each is half of the voltage between B and D). There is no voltage between A and C, so no current flows in AC and it can be ignored: two 8 $\Omega$ paths B–A–D and B–C–D in parallel $=4\ \Omega$. 2.67 $\Omega$: assuming three parallel paths between B and D as well.',
    fig=Fsq))

# MC H-a 安培計接在兩條支路的中點之間
V0 = 12.0
Rt = par(2, 4) + par(4, 2); I = V0 / Rt
Vl = I * par(2, 4)
I_top_left = Vl / 2; I_top_right = (V0 - Vl) / 4
IA = I_top_left - I_top_right
Q.append(mc(3,
    r'圖示電路中，%s，安培計是理想的，連接 M 點與 N 點。安培計的讀數是多少？' % NB[0],
    r'In the circuit shown, %s. The ideal ammeter connects point M to point N. What is the reading of the ammeter?' % NB[1],
    sf(IA, 2) + ' A', ['0', sf(I, 2) + ' A', sf(I_top_left, 2) + ' A'], 'D',
    r'安培計令 M、N 成為同一節點：左邊 2 $\Omega$ 與 4 $\Omega$ 並聯 $=\dfrac{4}{3}\ \Omega$，右邊 4 $\Omega$ 與 2 $\Omega$ 並聯 $=\dfrac{4}{3}\ \Omega$，總電阻 $=\dfrac{8}{3}\ \Omega$，$I=\dfrac{12}{8/3}=4.5$ A。左右兩部分各分得 6.0 V。流經左上 2 $\Omega$ 的電流 $=\dfrac{6.0}{2}=3.0$ A，流經右上 4 $\Omega$ 的電流 $=\dfrac{6.0}{4}=1.5$ A，電池正極在右方，電流由右向左流過網絡：經右上 4 $\Omega$ 流入 M 的電流為 1.5 A，經左上 2 $\Omega$ 流出 M 的電流為 3.0 A，差額 $3.0-1.5=1.5$ A 經安培計由 N 流向 M。0：以為電路對稱（但兩支路的電阻次序相反）；4.5 A 是總電流；3.0 A 是流經左上 2 $\Omega$ 的電流。',
    r'The ammeter makes M and N one node: on the left, 2 $\Omega$ and 4 $\Omega$ in parallel $=\dfrac{4}{3}\ \Omega$; on the right, 4 $\Omega$ and 2 $\Omega$ in parallel $=\dfrac{4}{3}\ \Omega$; total $=\dfrac{8}{3}\ \Omega$, $I=\dfrac{12}{8/3}=4.5$ A. Each half has 6.0 V. Current in the upper-left 2 $\Omega$ $=\dfrac{6.0}{2}=3.0$ A, in the upper-right 4 $\Omega$ $=\dfrac{6.0}{4}=1.5$ A; The positive terminal of the battery is on the right, so current flows through the network from right to left: 1.5 A enters M through the upper-right 4 $\Omega$ and 3.0 A leaves M through the upper-left 2 $\Omega$, so the difference $3.0-1.5=1.5$ A flows from N to M through the ammeter. 0: assuming symmetry (but the order of the resistors in the two branches is reversed); 4.5 A is the total current; 3.0 A is the current in the upper-left 2 $\Omega$.',
    fig=LOOP(PAR(0, 3.2, 0, [O(2), O(4)], [O(4), O(2)]) + E(1.6, 0.6, 1.6, -0.6, '', 'A') + D((1.6, 0.6), (1.6, -0.6)) +
             N(1.6, 0.62, 'M', 'above') + N(1.6, -0.62, 'N', 'below'), 0, 3.2, '12 V', yb=-1.7)))
assert abs(IA - 1.5) < 1e-9

# MC H-b 等效電阻等於 R
Rx = 6; close(3 + par(6, Rx), Rx)
Q.append(mc(3,
    r'圖中 X、Y 之間的等效電阻剛好等於電阻器 $R$ 的電阻。求 $R$。',
    r'In the figure, the equivalent resistance between X and Y is exactly equal to the resistance of resistor $R$. Find $R$.',
    oh(Rx), [oh(3), oh(9), oh(4.5)], 'C',
    r'$3+\dfrac{6R}{6+R}=R$，$3(6+R)+6R=R(6+R)$，$R^2-3R-18=0$，$(R-6)(R+3)=0$，$R=6\ \Omega$（負值不合）。驗算：$3+\dfrac{6\times6}{12}=6\ \Omega$。3 $\Omega$：$3+2=5\neq3$；9 $\Omega$：$3+3.6=6.6\neq9$；4.5 $\Omega$：$3+2.57=5.57\neq4.5$。',
    r'$3+\dfrac{6R}{6+R}=R$, $3(6+R)+6R=R(6+R)$, $R^2-3R-18=0$, $(R-6)(R+3)=0$, $R=6\ \Omega$ (the negative root is rejected). Check: $3+\dfrac{6\times6}{12}=6\ \Omega$. 3 $\Omega$: $3+2=5\neq3$; 9 $\Omega$: $3+3.6=6.6\neq9$; 4.5 $\Omega$: $3+2.57=5.57\neq4.5$.',
    fig=XY(E(0.4, 0, 1.6, 0, O(3)) + PAR(1.6, 3.2, 0, [O(6)], ['$R$']), 0.4, 3.2)))
for w_ in (3, 9, 4.5):
    assert abs(3 + par(6, w_) - w_) > 0.1

# MC H-c 判斷改動後的等效電阻
r0 = 4 + par(12, 6); r1 = 4 + 6; r2 = 4
Q.append(mc(3,
    r'考慮圖示的電阻器網絡。以下哪些陳述正確？\\(1) X、Y 之間的等效電阻為 8 $\Omega$。\\(2) 若移去 12 $\Omega$ 電阻器，等效電阻變為 10 $\Omega$。\\(3) 若用一條電阻可忽略不計的導線接在 6 $\Omega$ 電阻器的兩端，等效電阻變為 16 $\Omega$。',
    r'Consider the resistor network shown. Which of the following statements are correct?\\(1) The equivalent resistance between X and Y is 8 $\Omega$.\\(2) If the 12 $\Omega$ resistor is removed, the equivalent resistance becomes 10 $\Omega$.\\(3) If a wire of negligible resistance is connected across the 6 $\Omega$ resistor, the equivalent resistance becomes 16 $\Omega$.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 正確：$4+\dfrac{12\times6}{18}=8\ \Omega$。(2) 正確：只剩 $4+6=10\ \Omega$。(3) 錯誤：導線接在 6 $\Omega$ 兩端，同時接在 12 $\Omega$ 兩端（兩者並聯），整個並聯組合被短路，等效電阻變為 4 $\Omega$；16 $\Omega$ 是誤以為只剩 $4+12$。',
    r'(1) Correct: $4+\dfrac{12\times6}{18}=8\ \Omega$. (2) Correct: only $4+6=10\ \Omega$ remains. (3) Incorrect: a wire across the 6 $\Omega$ is also across the 12 $\Omega$ (they are in parallel), so the whole parallel combination is shorted and the equivalent resistance becomes 4 $\Omega$; 16 $\Omega$ wrongly assumes $4+12$ remains.',
    fig=XY(E(0.4, 0, 1.6, 0, O(4)) + PAR(1.6, 3.2, 0, [O(12)], [O(6)]), 0.4, 3.2)))
close(r0, 8)

# MC H-d 由串聯及並聯電流求兩個電阻
V0 = 12.0; Is, Ip = 0.40, 2.5
Ssum = V0 / Is; Rpar = V0 / Ip; prod = Ssum * Rpar
R1 = (Ssum + math.sqrt(Ssum ** 2 - 4 * prod)) / 2; R2 = Ssum - R1
close(R1, 24); close(R2, 6)
Q.append(mc(3,
    r'兩個電阻器 $R_1$、$R_2$ 先串聯後接到一個 12 V 電池，電流為 0.40 A；改為並聯後接到同一電池，流經電池的電流為 2.5 A。%s。$R_1$ 和 $R_2$ 的電阻分別是多少？' % NB[0],
    r'Two resistors $R_1$ and $R_2$ are first connected in series to a 12 V battery and the current is 0.40 A. When they are connected in parallel to the same battery, the current through the battery is 2.5 A. %s. What are the resistances of $R_1$ and $R_2$?' % (NB[1][0].upper() + NB[1][1:]),
    ('24 $\\Omega$ 和 6 $\\Omega$', '24 $\\Omega$ and 6 $\\Omega$'),
    [('15 $\\Omega$ 和 15 $\\Omega$', '15 $\\Omega$ and 15 $\\Omega$'), ('20 $\\Omega$ 和 10 $\\Omega$', '20 $\\Omega$ and 10 $\\Omega$'),
     ('25 $\\Omega$ 和 4.8 $\\Omega$', '25 $\\Omega$ and 4.8 $\\Omega$')], 'D',
    r'串聯：$R_1+R_2=\dfrac{12}{0.40}=30\ \Omega$；並聯：$\dfrac{R_1R_2}{R_1+R_2}=\dfrac{12}{2.5}=4.8\ \Omega$，所以 $R_1R_2=4.8\times30=144$。$R_1$、$R_2$ 是 $x^2-30x+144=0$ 的根：24 $\Omega$ 和 6 $\Omega$。15、15：並聯值 7.5 $\Omega$；20、10：並聯值 6.67 $\Omega$；25、4.8：把並聯值當作其中一個電阻。',
    r'Series: $R_1+R_2=\dfrac{12}{0.40}=30\ \Omega$; parallel: $\dfrac{R_1R_2}{R_1+R_2}=\dfrac{12}{2.5}=4.8\ \Omega$, so $R_1R_2=4.8\times30=144$. $R_1$ and $R_2$ are the roots of $x^2-30x+144=0$: 24 $\Omega$ and 6 $\Omega$. 15 and 15: parallel value 7.5 $\Omega$; 20 and 10: parallel value 6.67 $\Omega$; 25 and 4.8: taking the parallel value as one resistance.'))

# MC H-e 兩個開關
rS1 = 6; rS2 = par(6, 3) + 12; rboth = par(6, 3)
eb = lambda s1, s2: req([('X', 'P', 6), ('P', 'Y', 12)] + ([('P', 'Y', 0)] if s1 else []) + ([('X', 'P', 3)] if s2 else []), 'X', 'Y')
close(eb(1, 0), rS1); close(eb(0, 1), rS2); close(eb(1, 1), rboth)
Fhe = (PIC + Tm(0, 0, 'X') + W((0, 0), (0.4, 0)) + E(0.4, 0, 2.4, 0, O(6), below=True) + E(2.4, 0, 4.4, 0, O(12)) + W((4.4, 0), (4.8, 0)) +
       Tm(4.8, 0, 'Y', 'right') + D((0.4, 0), (2.4, 0), (4.4, 0)) + N(2.4, 0, 'P', 'below left') +
       W((0.4, 0), (0.4, 0.75)) + E(0.4, 0.75, 1.3, 0.75, 'S$_2$', 'S') + E(1.3, 0.75, 2.4, 0.75, O(3)) + W((2.4, 0.75), (2.4, 0)) +
       W((2.4, 0), (2.4, -0.75)) + E(2.4, -0.75, 4.4, -0.75, 'S$_1$', 'S', below=True) + W((4.4, -0.75), (4.4, 0)) + END)
Q.append(mc(3,
    r'圖中 S$_1$ 和 S$_2$ 是開關。以下哪些陳述正確？\\(1) 只閉合 S$_1$ 時，X、Y 之間的等效電阻為 6 $\Omega$。\\(2) 只閉合 S$_2$ 時，X、Y 之間的等效電阻為 14 $\Omega$。\\(3) S$_1$ 和 S$_2$ 都閉合時，X、Y 之間的等效電阻為 0。',
    r'S$_1$ and S$_2$ in the figure are switches. Which of the following statements are correct?\\(1) When only S$_1$ is closed, the equivalent resistance between X and Y is 6 $\Omega$.\\(2) When only S$_2$ is closed, the equivalent resistance between X and Y is 14 $\Omega$.\\(3) When both S$_1$ and S$_2$ are closed, the equivalent resistance between X and Y is 0.',
    st('12'), [st('2'), st('13'), st('123')], 'C',
    r'(1) 正確：S$_1$ 令 12 $\Omega$ 短路，只剩 6 $\Omega$。(2) 正確：S$_2$ 令 3 $\Omega$ 與 6 $\Omega$ 並聯 $=2\ \Omega$，$R=2+12=14\ \Omega$。(3) 錯誤：S$_2$ 的支路有 3 $\Omega$ 電阻器，不是短路線；兩個都閉合時 $R=2\ \Omega$。',
    r'(1) Correct: S$_1$ shorts the 12 $\Omega$, leaving 6 $\Omega$. (2) Correct: S$_2$ puts 3 $\Omega$ in parallel with 6 $\Omega$ $=2\ \Omega$, $R=2+12=14\ \Omega$. (3) Incorrect: the S$_2$ branch contains a 3 $\Omega$ resistor, so it is not a short circuit; with both closed $R=2\ \Omega$.',
    fig=Fhe))

# =====================================================================
# SQ（30）：易 9、中 15、難 6
# =====================================================================
def table(rows, cw=2.0, hw=2.6, rh=0.6):
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = r'\begin{tikzpicture}[font=\small]' + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for i in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-i * rh, Wd, -i * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for i, (h, vals) in enumerate(rows):
        y = -(i + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


# ---------- SQ 易 ----------
# SQ1
Rt = 8 + par(12, 24); I = 12 / Rt; close(Rt, 16)
Q.append(sq(1,
    r'圖示為 X、Y 之間的電阻器網絡。',
    r'The figure shows a resistor network between X and Y.',
    [P(1, 1, r'哪兩個電阻器並聯？', r'Which two resistors are in parallel?',
       r'12 $\Omega$ 和 24 $\Omega$', r'12 $\Omega$ and 24 $\Omega$', '1A'),
     P(2, 2, r'求 X、Y 之間的等效電阻。', r'Find the equivalent resistance between X and Y.',
       r'並聯部分 $=\dfrac{12\times24}{12+24}=8\ \Omega$ \quad 1M\\$R=8+8=16\ \Omega$ \quad 1A',
       r'Parallel part $=\dfrac{12\times24}{12+24}=8\ \Omega$ \quad 1M\\$R=8+8=16\ \Omega$ \quad 1A', '1M+1A'),
     P(2, 2, r'把 X、Y 接到一個 12 V 電池（內電阻可忽略不計）。求流經 8 $\Omega$ 電阻器的電流。',
       r'X and Y are connected to a 12 V battery of negligible internal resistance. Find the current through the 8 $\Omega$ resistor.',
       r'8 $\Omega$ 與並聯組合串聯，流經它的電流等於總電流 \quad 1M\\$I=\dfrac{12}{16}=%s$ A \quad 1A' % sf(I, 2),
       r'The 8 $\Omega$ is in series with the combination, so it carries the total current \quad 1M\\$I=\dfrac{12}{16}=%s$ A \quad 1A' % sf(I, 2), '1M+1A')],
    fig=XY(E(0.4, 0, 1.6, 0, O(8)) + PAR(1.6, 3.2, 0, [O(12)], [O(24)]), 0.4, 3.2)))

# SQ2
rs = 4 + 6 + 12; rp = par(4, 6, 12); close(rp, 2)
Q.append(sq(1,
    r'有三個電阻器，電阻分別為 4 $\Omega$、6 $\Omega$ 和 12 $\Omega$。',
    r'There are three resistors of resistances 4 $\Omega$, 6 $\Omega$ and 12 $\Omega$.',
    [P(1, 1, r'求三者全部串聯時的等效電阻。', r'Find the equivalent resistance when all three are connected in series.',
       r'$R=4+6+12=22\ \Omega$ \quad 1A', r'$R=4+6+12=22\ \Omega$ \quad 1A', '1A'),
     P(2, 2, r'求三者全部並聯時的等效電阻。', r'Find the equivalent resistance when all three are connected in parallel.',
       r'$\dfrac{1}{R}=\dfrac{1}{4}+\dfrac{1}{6}+\dfrac{1}{12}=\dfrac{6}{12}$ \quad 1M\\$R=2\ \Omega$ \quad 1A',
       r'$\dfrac{1}{R}=\dfrac{1}{4}+\dfrac{1}{6}+\dfrac{1}{12}=\dfrac{6}{12}$ \quad 1M\\$R=2\ \Omega$ \quad 1A', '1M+1A'),
     P(2, 3, r'解釋為何 (b) 的等效電阻比 4 $\Omega$ 還要小。', r'Explain why the equivalent resistance in (b) is smaller than 4 $\Omega$.',
       r'在相同電壓下，每加一條並聯支路便多一條電流路徑，總電流大於只有 4 $\Omega$ 時的電流 \quad 1\\由 $R=\dfrac{V}{I}$，總電流較大即等效電阻較小（比最小的電阻還要小） \quad 1',
       r'For the same voltage, each extra parallel branch gives an extra current path, so the total current is larger than with the 4 $\Omega$ alone \quad 1\\Since $R=\dfrac{V}{I}$, a larger total current means a smaller equivalent resistance (smaller than the smallest resistor) \quad 1', '1+1')]))

# SQ3
I3 = 6.0 / 3; I6 = 6.0 / 6
Q.append(sq(1,
    r'在圖示電路中，一個 3 $\Omega$ 電阻器與一個 6 $\Omega$ 電阻器並聯後接到一個 6.0 V 電池，%s。' % NB[0],
    r'In the circuit shown, a 3 $\Omega$ resistor and a 6 $\Omega$ resistor are connected in parallel to a 6.0 V battery; %s.' % NB[1],
    [P(1, 1, r'求兩個電阻器的等效電阻。', r'Find the equivalent resistance of the two resistors.',
       r'$R=\dfrac{3\times6}{3+6}=2\ \Omega$ \quad 1A', r'$R=\dfrac{3\times6}{3+6}=2\ \Omega$ \quad 1A', '1A'),
     P(1, 1, r'求流經電池的電流。', r'Find the current through the battery.',
       r'$I=\dfrac{6.0}{2}=3.0$ A \quad 1A', r'$I=\dfrac{6.0}{2}=3.0$ A \quad 1A', '1A'),
     P(2, 2, r'求流經 3 $\Omega$ 電阻器的電流，並以此驗證 (b) 的答案。', r'Find the current through the 3 $\Omega$ resistor and use it to check the answer to (b).',
       r'並聯時每個電阻器兩端的電壓都是 6.0 V：$I_3=\dfrac{6.0}{3}=2.0$ A \quad 1A\\$I_6=\dfrac{6.0}{6}=1.0$ A，$2.0+1.0=3.0$ A，與 (b) 相同 \quad 1',
       r'In parallel, each resistor has 6.0 V across it: $I_3=\dfrac{6.0}{3}=2.0$ A \quad 1A\\$I_6=\dfrac{6.0}{6}=1.0$ A, $2.0+1.0=3.0$ A, the same as (b) \quad 1', '1A+1')],
    fig=LOOP(PAR(0, 1.8, 0, [O(3)], [O(6)]), 0, 1.8, '6.0 V', yb=-1.65)))

# SQ4 燈泡網絡
Q.append(sq(1,
    r'圖示電路中，三個燈泡 L$_1$、L$_2$、L$_3$ 接到一個電池，三個燈泡都亮起。',
    r'In the circuit shown, three lamps L$_1$, L$_2$ and L$_3$ are connected to a battery, and all three lamps light up.',
    [P(1, 1, r'哪一個燈泡有流經電池的全部電流通過？', r'Which lamp carries all the current that flows through the battery?',
       r'L$_1$ \quad 1A', r'L$_1$ \quad 1A', '1A'),
     P(2, 2, r'若 L$_3$ 的燈絲燒斷，L$_1$ 和 L$_2$ 是否仍然亮起？解釋你的答案。', r'If the filament of L$_3$ breaks, do L$_1$ and L$_2$ still light up? Explain your answer.',
       r'仍然亮起 \quad 1\\L$_2$ 與 L$_3$ 並聯，L$_3$ 斷路後，電流仍可經 L$_1$ 和 L$_2$ 形成完整的通路 \quad 1',
       r'Yes, they still light \quad 1\\L$_2$ is in parallel with L$_3$; after L$_3$ breaks, there is still a complete path through L$_1$ and L$_2$ \quad 1', '1+1'),
     P(1, 2, r'若改為 L$_1$ 的燈絲燒斷，哪些燈泡會亮起？', r'If instead the filament of L$_1$ breaks, which lamps light up?',
       r'沒有燈泡亮起，因為 L$_1$ 與其餘部分串聯，電路斷開 \quad 1', r'None, because L$_1$ is in series with the rest of the circuit, so the circuit is broken \quad 1', '1')],
    fig=LOOP(E(0, 0, 1.3, 0, 'L$_1$', 'L') + PAR(1.3, 3.1, 0, [('L', 'L$_2$')], [('L', 'L$_3$')]), 0, 3.1, '', yb=-1.65)))

# SQ5 開關短路 6 Ω
Q.append(sq(1,
    r'圖示電路中，3 $\Omega$ 和 6 $\Omega$ 電阻器串聯後接到一個 9.0 V 電池，%s。開關 S 接在 6 $\Omega$ 電阻器的兩端。' % NB[0],
    r'In the circuit shown, a 3 $\Omega$ resistor and a 6 $\Omega$ resistor are connected in series to a 9.0 V battery; %s. A switch S is connected across the 6 $\Omega$ resistor.' % NB[1],
    [P(2, 2, r'求 S 斷開時流經電池的電流。', r'Find the current through the battery when S is open.',
       r'$R=3+6=9\ \Omega$ \quad 1M\\$I=\dfrac{9.0}{9}=1.0$ A \quad 1A', r'$R=3+6=9\ \Omega$ \quad 1M\\$I=\dfrac{9.0}{9}=1.0$ A \quad 1A', '1M+1A'),
     P(2, 2, r'求 S 閉合時流經電池的電流。', r'Find the current through the battery when S is closed.',
       r'6 $\Omega$ 被短路，$R=3\ \Omega$ \quad 1M\\$I=\dfrac{9.0}{3}=3.0$ A \quad 1A', r'The 6 $\Omega$ is shorted, $R=3\ \Omega$ \quad 1M\\$I=\dfrac{9.0}{3}=3.0$ A \quad 1A', '1M+1A'),
     P(1, 2, r'解釋為何 S 閉合時沒有電流流經 6 $\Omega$ 電阻器。', r'Explain why no current flows through the 6 $\Omega$ resistor when S is closed.',
       r'閉合的 S 電阻可忽略不計，6 $\Omega$ 兩端的電壓為零（電流全部經 S 流過） \quad 1',
       r'The closed switch has negligible resistance, so the voltage across the 6 $\Omega$ is zero (all the current goes through S) \quad 1', '1')],
    fig=LOOP(E(0, 0, 1.3, 0, O(3)) + E(1.3, 0, 2.8, 0, O(6), below=True) + over(1.3, 2.8, 0, 'S', 0.8, 'S'), 0, 2.8, '9.0 V', yb=-1.3)))

# SQ6 數據表
data = [('$R_1$', 3.0, 0.30), ('$R_2$', 3.0, 0.20), ('series', 3.0, 0.12), ('parallel', 3.0, 0.50)]
R1, R2 = 3.0 / 0.30, 3.0 / 0.20; Rs_, Rp_ = 3.0 / 0.12, 3.0 / 0.50
close(Rs_, R1 + R2); close(Rp_, par(R1, R2))
tz = table([('接法', ['電壓 / V', '電流 / A']), ('只有 $R_1$', ['3.0', '0.30']), ('只有 $R_2$', ['3.0', '0.20']),
            ('$R_1$、$R_2$ 串聯', ['3.0', '0.12']), ('$R_1$、$R_2$ 並聯', ['3.0', '0.50'])])
te = table([('Connection', ['Voltage / V', 'Current / A']), ('$R_1$ only', ['3.0', '0.30']), ('$R_2$ only', ['3.0', '0.20']),
            ('$R_1$, $R_2$ in series', ['3.0', '0.12']), ('$R_1$, $R_2$ in parallel', ['3.0', '0.50'])], hw=3.4)
Q.append(sq(1,
    r'一名學生用伏特計和安培計量度兩個電阻器 $R_1$、$R_2$ 以不同方式連接時的電壓和電流，結果如下表。',
    r'A student uses a voltmeter and an ammeter to measure the voltage and current for two resistors $R_1$ and $R_2$ connected in different ways. The results are shown in the table.',
    [P(2, 2, r'由表中數據求 $R_1$ 和 $R_2$。', r'Use the data to find $R_1$ and $R_2$.',
       r'$R_1=\dfrac{3.0}{0.30}=10\ \Omega$ \quad 1A\\$R_2=\dfrac{3.0}{0.20}=15\ \Omega$ \quad 1A', r'$R_1=\dfrac{3.0}{0.30}=10\ \Omega$ \quad 1A\\$R_2=\dfrac{3.0}{0.20}=15\ \Omega$ \quad 1A', '1A+1A'),
     P(1, 2, r'證明串聯的數據符合 $R=R_1+R_2$。', r'Show that the series data agree with $R=R_1+R_2$.',
       r'$R=\dfrac{3.0}{0.12}=25\ \Omega=10+15$ \quad 1', r'$R=\dfrac{3.0}{0.12}=25\ \Omega=10+15$ \quad 1', '1'),
     P(2, 2, r'證明並聯的數據符合 $\dfrac{1}{R}=\dfrac{1}{R_1}+\dfrac{1}{R_2}$。', r'Show that the parallel data agree with $\dfrac{1}{R}=\dfrac{1}{R_1}+\dfrac{1}{R_2}$.',
       r'量度值 $R=\dfrac{3.0}{0.50}=6.0\ \Omega$ \quad 1\\由公式：$\dfrac{10\times15}{10+15}=6.0\ \Omega$，兩者相同 \quad 1',
       r'Measured $R=\dfrac{3.0}{0.50}=6.0\ \Omega$ \quad 1\\From the formula: $\dfrac{10\times15}{10+15}=6.0\ \Omega$, the same \quad 1', '1+1')],
    fig_zh=tz, fig_en=te))

# SQ7 三個 10 Ω 的組合
Q.append(sq(1,
    r'一名學生有三個相同的 10 $\Omega$ 電阻器。每次三個電阻器都要用上。描述怎樣連接三個電阻器，以得到以下的等效電阻。',
    r'A student has three identical 10 $\Omega$ resistors. All three resistors must be used each time. Describe how to connect them to obtain each of the following equivalent resistances.',
    [P(1, 1, r'30 $\Omega$', r'30 $\Omega$', r'三個全部串聯 \quad 1', r'All three in series \quad 1', '1'),
     P(1, 1, r'3.33 $\Omega$', r'3.33 $\Omega$', r'三個全部並聯（$\dfrac{10}{3}$） \quad 1', r'All three in parallel ($\dfrac{10}{3}$) \quad 1', '1'),
     P(1, 2, r'15 $\Omega$', r'15 $\Omega$', r'兩個並聯（5 $\Omega$）後再與第三個串聯 \quad 1', r'Two in parallel (5 $\Omega$), then in series with the third \quad 1', '1'),
     P(1, 2, r'6.67 $\Omega$', r'6.67 $\Omega$', r'兩個串聯（20 $\Omega$）後再與第三個並聯：$\dfrac{20\times10}{30}=6.67\ \Omega$ \quad 1',
       r'Two in series (20 $\Omega$), then in parallel with the third: $\dfrac{20\times10}{30}=6.67\ \Omega$ \quad 1', '1')]))

# SQ8 三個安培計
F8 = (PIC + W((0, 0), (0.6, 0)) + E(0.6, 0, 1.6, 0, '', 'A') + N(1.1, -0.3, 'A$_3$', 'below') + W((1.6, 0), (2.0, 0)) +
      W((2.0, 0.7), (2.0, -0.7)) + W((4.8, 0.7), (4.8, -0.7)) +
      E(2.0, 0.7, 3.4, 0.7, '$R_1=12\\,\\Omega$') + E(3.4, 0.7, 4.8, 0.7, '', 'A') + N(4.1, 1.0, 'A$_1$', 'above') +
      E(2.0, -0.7, 3.4, -0.7, '$R_2=6\\,\\Omega$', below=True) + E(3.4, -0.7, 4.8, -0.7, '', 'A') + N(4.1, -1.0, 'A$_2$', 'below') +
      D((2.0, 0), (4.8, 0)) + W((4.8, 0), (5.2, 0), (5.2, -1.85)) + E(5.2, -1.85, 0, -1.85, '6.0 V', 'B') + W((0, -1.85), (0, 0)) + END)
Q.append(sq(1,
    r'圖示電路中，$R_1$ 和 $R_2$ 並聯後接到一個 6.0 V 電池，%s。三個安培計 A$_1$、A$_2$、A$_3$ 都是理想的。' % NB[0],
    r'In the circuit shown, $R_1$ and $R_2$ are connected in parallel to a 6.0 V battery; %s. The three ammeters A$_1$, A$_2$ and A$_3$ are ideal.' % NB[1],
    [P(1, 1, r'求 A$_1$ 的讀數。', r'Find the reading of A$_1$.', r'$\dfrac{6.0}{12}=0.50$ A \quad 1A', r'$\dfrac{6.0}{12}=0.50$ A \quad 1A', '1A'),
     P(1, 1, r'求 A$_2$ 的讀數。', r'Find the reading of A$_2$.', r'$\dfrac{6.0}{6}=1.0$ A \quad 1A', r'$\dfrac{6.0}{6}=1.0$ A \quad 1A', '1A'),
     P(1, 1, r'求 A$_3$ 的讀數。', r'Find the reading of A$_3$.', r'$0.50+1.0=1.5$ A \quad 1A', r'$0.50+1.0=1.5$ A \quad 1A', '1A'),
     P(1, 2, r'由 A$_3$ 的讀數求兩個電阻器的等效電阻。', r'Use the reading of A$_3$ to find the equivalent resistance of the two resistors.',
       r'$R=\dfrac{6.0}{1.5}=4.0\ \Omega$ \quad 1A', r'$R=\dfrac{6.0}{1.5}=4.0\ \Omega$ \quad 1A', '1A')],
    fig=F8))

# SQ9 實驗：量度盒內網絡的等效電阻
Q.append(sq(1,
    r'一個密封的盒子內有一個電阻器網絡，盒外只有兩個端鈕 X 和 Y。實驗室提供電池、變阻器、安培計、伏特計及連接導線。',
    r'A sealed box contains a resistor network, with only two terminals X and Y outside. A battery, a rheostat, an ammeter, a voltmeter and connecting wires are provided.',
    [P(2, 3, r'描述怎樣連接儀器，以量度 X、Y 之間的電壓及流經網絡的電流。', r'Describe how to connect the apparatus to measure the voltage between X and Y and the current through the network.',
       r'電池、變阻器、安培計與 X、Y 串聯 \quad 1\\伏特計並聯在 X、Y 兩端 \quad 1', r'Battery, rheostat and ammeter in series with X and Y \quad 1\\Voltmeter connected in parallel across X and Y \quad 1', '1+1'),
     P(2, 3, r'描述怎樣由多組讀數求出 X、Y 之間的等效電阻。', r'Describe how to find the equivalent resistance between X and Y from several sets of readings.',
       r'調節變阻器，記錄多組伏特計及安培計讀數 \quad 1\\以 $R=\dfrac{V}{I}$ 計算每組的電阻再取平均值（或繪畫 $V$–$I$ 線圖，斜率即等效電阻） \quad 1',
       r'Adjust the rheostat and record several sets of voltmeter and ammeter readings \quad 1\\Calculate $R=\dfrac{V}{I}$ for each set and take the average (or plot $V$ against $I$; the slope is the equivalent resistance) \quad 1', '1+1')]))

# ---------- SQ 中 ----------
# SQ10 梯形
edges = [('X', 'P', 2), ('P', 'Y', 6), ('P', 'Q', 1), ('Q', 'Y', 2)]
Rt = req(edges, 'X', 'Y'); close(Rt, 4)
I = 12 / Rt; VP = I * par(6, 3); I6 = VP / 6; IQ = VP / 3; VQ = IQ * 2
F10 = (PIC + W((-0.4, 0.9), (0, 0.9)) + E(0, 0.9, 1.5, 0.9, O(2)) + E(1.5, 0.9, 3.0, 0.9, O(1)) +
       E(1.5, 0.9, 1.5, -0.9, O(6)) + E(3.0, 0.9, 3.0, -0.9, O(2)) + W((3.0, -0.9), (-0.4, -0.9)) +
       D((1.5, 0.9), (1.5, -0.9)) + N(1.5, 0.9, 'P', 'above') + N(3.0, 0.9, 'Q', 'above') +
       W((-0.4, 0.9), (-0.4, 0.35)) + E(-0.4, 0.35, -0.4, -0.35, '12 V', 'B') + W((-0.4, -0.35), (-0.4, -0.9)) + END)
Q.append(sq(2,
    r'圖示電路中，一個 12 V 電池（內電阻可忽略不計）接到一個電阻器網絡。',
    r'In the circuit shown, a 12 V battery of negligible internal resistance is connected to a resistor network.',
    [P(2, 3, r'求網絡的等效電阻。', r'Find the equivalent resistance of the network.',
       r'1 $\Omega$ 與 2 $\Omega$ 串聯 $=3\ \Omega$；與 6 $\Omega$ 並聯 $=2\ \Omega$ \quad 1M\\$R=2+2=4\ \Omega$ \quad 1A',
       r'1 $\Omega$ + 2 $\Omega$ $=3\ \Omega$; in parallel with 6 $\Omega$: $2\ \Omega$ \quad 1M\\$R=2+2=4\ \Omega$ \quad 1A', '1M+1A'),
     P(1, 1, r'求流經電池的電流。', r'Find the current through the battery.', r'$I=\dfrac{12}{4}=3.0$ A \quad 1A', r'$I=\dfrac{12}{4}=3.0$ A \quad 1A', '1A'),
     P(2, 3, r'求流經 6 $\Omega$ 電阻器的電流。', r'Find the current through the 6 $\Omega$ resistor.',
       r'P 與電池負極之間的電壓 $=3.0\times2=6.0$ V \quad 1M\\$I_6=\dfrac{6.0}{6}=1.0$ A \quad 1A',
       r'Voltage between P and the negative terminal $=3.0\times2=6.0$ V \quad 1M\\$I_6=\dfrac{6.0}{6}=1.0$ A \quad 1A', '1M+1A'),
     P(1, 2, r'求連接 Q 的 2 $\Omega$ 電阻器兩端的電壓。', r'Find the voltage across the 2 $\Omega$ resistor connected at Q.',
       r'流經 Q 支路的電流 $=3.0-1.0=2.0$ A，$V=2.0\times2=4.0$ V \quad 1A', r'Current in the Q branch $=3.0-1.0=2.0$ A, $V=2.0\times2=4.0$ V \quad 1A', '1A')],
    fig=F10))
assert abs(I6 - 1.0) < 1e-9 and abs(VQ - 4.0) < 1e-9

# SQ11 變阻器並聯
rmin = 5; rmax = 5 + par(10, 30); Imax = 6 / rmin; Imin = 6 / rmax
Q.append(sq(2,
    r'圖示電路中，電池的電壓為 6.0 V，內電阻可忽略不計。變阻器的電阻可由 0 調節至 30 $\Omega$。',
    r'In the circuit shown, the battery has a voltage of 6.0 V and negligible internal resistance. The resistance of the rheostat can be adjusted from 0 to 30 $\Omega$.',
    [P(2, 2, r'當變阻器的電阻調至 0 時，求電路的等效電阻，並解釋你的答案。', r'When the rheostat is set to 0, find the equivalent resistance of the circuit and explain your answer.',
       r'變阻器電阻為 0 時，10 $\Omega$ 被它短路 \quad 1\\$R=5\ \Omega$ \quad 1A', r'With the rheostat at 0, the 10 $\Omega$ is short-circuited by it \quad 1\\$R=5\ \Omega$ \quad 1A', '1+1A'),
     P(2, 2, r'當變阻器的電阻調至 30 $\Omega$ 時，求電路的等效電阻。', r'When the rheostat is set to 30 $\Omega$, find the equivalent resistance of the circuit.',
       r'並聯部分 $=\dfrac{10\times30}{40}=7.5\ \Omega$ \quad 1M\\$R=5+7.5=12.5\ \Omega$ \quad 1A', r'Parallel part $=\dfrac{10\times30}{40}=7.5\ \Omega$ \quad 1M\\$R=5+7.5=12.5\ \Omega$ \quad 1A', '1M+1A'),
     P(2, 2, r'求流經電池的電流的變化範圍。', r'Find the range of the current through the battery.',
       r'最大：$\dfrac{6.0}{5}=1.2$ A；最小：$\dfrac{6.0}{12.5}=%s$ A \quad 1M\\範圍：%s A 至 1.2 A \quad 1A' % (sf(Imin, 2), sf(Imin, 2)),
       r'Maximum: $\dfrac{6.0}{5}=1.2$ A; minimum: $\dfrac{6.0}{12.5}=%s$ A \quad 1M\\Range: %s A to 1.2 A \quad 1A' % (sf(Imin, 2), sf(Imin, 2)), '1M+1A')],
    fig=LOOP(E(0, 0, 1.3, 0, O(5)) + PAR(1.3, 3.1, 0, [O(10)], [('VR', '')]), 0, 3.1, '6.0 V', yb=-1.65)))

# SQ12 圓環電阻線
Rr = 20; a1 = Rr / 5; r_ = par(a1, Rr - a1); close(r_, 3.2)
Fring = (PIC + r'\draw[line width=0.9pt] (0,0) circle (1.1);' + D((-1.1, 0)) + N(-1.1, 0, 'P', 'left') +
         D((1.1 * math.cos(math.radians(108)), 1.1 * math.sin(math.radians(108)))) +
         N(1.1 * math.cos(math.radians(108)), 1.1 * math.sin(math.radians(108)), 'Q', 'above') +
         r'\draw[dashed] (0,0) -- (-1.1,0) (0,0) -- (%.3f,%.3f);' % (1.1 * math.cos(math.radians(108)), 1.1 * math.sin(math.radians(108))) +
         r'\draw (-0.35,0) arc[start angle=180,end angle=108,radius=0.35]; \node at (-0.48,0.33) {\footnotesize $72^\circ$};' + D((0, 0)) + N(0, 0, 'O', 'below') + END)
Q.append(sq(2,
    r'一條電阻為 20 $\Omega$ 的均勻電阻線屈成一個圓環，圓心為 O。P 和 Q 是環上的兩點，$\angle$POQ $=72^\circ$，如圖所示。',
    r'A uniform resistance wire of resistance 20 $\Omega$ is bent into a circular ring with centre O. P and Q are two points on the ring with $\angle$POQ $=72^\circ$, as shown.',
    [P(2, 3, r'求 P、Q 之間的等效電阻。', r'Find the equivalent resistance between P and Q.',
       r'短弧佔 $\dfrac{72}{360}=\dfrac{1}{5}$：4 $\Omega$；長弧：16 $\Omega$ \quad 1M\\兩段並聯：$\dfrac{4\times16}{20}=3.2\ \Omega$ \quad 1A',
       r'Minor arc is $\dfrac{72}{360}=\dfrac{1}{5}$: 4 $\Omega$; major arc: 16 $\Omega$ \quad 1M\\In parallel: $\dfrac{4\times16}{20}=3.2\ \Omega$ \quad 1A', '1M+1A'),
     P(2, 3, r'若把 Q 沿環移動，Q 應在甚麼位置，P、Q 之間的等效電阻才會最大？求這個最大值。', r'If Q is moved along the ring, where should Q be for the equivalent resistance between P and Q to be maximum? Find this maximum value.',
       r'Q 與 P 在直徑的兩端（$\angle$POQ $=180^\circ$） \quad 1\\兩段各 10 $\Omega$，並聯 $=5\ \Omega$ \quad 1A',
       r'Q at the opposite end of the diameter through P ($\angle$POQ $=180^\circ$) \quad 1\\Each half is 10 $\Omega$, in parallel $=5\ \Omega$ \quad 1A', '1+1A'),
     P(1, 2, r'當 Q 移近 P 時，P、Q 之間的等效電阻怎樣改變？', r'How does the equivalent resistance between P and Q change as Q moves closer to P?',
       r'減少（短弧的電阻趨近零，等效電阻趨近零） \quad 1', r'It decreases (the minor-arc resistance tends to zero, so the equivalent resistance tends to zero) \quad 1', '1')],
    fig=Fring))

# SQ13 導線意外跨接兩個電阻器
I1 = 12 / 60; I2 = 12 / 10
F13s = LOOP(E(0, 0, 1.3, 0, O(10)) + E(1.3, 0, 2.6, 0, O(20), below=True) + E(2.6, 0, 3.9, 0, O(30), below=True) +
            r'\draw[dashed] (1.3,0) -- (1.3,0.7) -- (3.9,0.7) -- (3.9,0);' + D((1.3, 0), (3.9, 0)) + N(1.3, 0, 'A', 'below left') + N(3.9, 0, 'B', 'below right'), 0, 3.9, '12 V', yb=-1.65)
Q.append(sq(2,
    r'10 $\Omega$、20 $\Omega$ 和 30 $\Omega$ 三個電阻器串聯後接到一個 12 V 電池，%s。' % NB[0],
    r'Resistors of 10 $\Omega$, 20 $\Omega$ and 30 $\Omega$ are connected in series to a 12 V battery; %s.' % NB[1],
    [P(1, 2, r'求流經電池的電流。', r'Find the current through the battery.', r'$I=\dfrac{12}{10+20+30}=0.20$ A \quad 1A', r'$I=\dfrac{12}{10+20+30}=0.20$ A \quad 1A', '1A'),
     P(2, 2, r'一名學生意外地用一條電阻可忽略不計的導線把 A 點連接到 B 點，如圖中虛線所示。求流經電池的新電流。',
       r'A student accidentally connects point A to point B with a wire of negligible resistance, as shown by the dashed line in the figure. Find the new current through the battery.',
       r'20 $\Omega$ 和 30 $\Omega$ 被短路，$R=10\ \Omega$ \quad 1M\\$I=\dfrac{12}{10}=1.2$ A \quad 1A', r'The 20 $\Omega$ and 30 $\Omega$ are shorted, $R=10\ \Omega$ \quad 1M\\$I=\dfrac{12}{10}=1.2$ A \quad 1A', '1M+1A'),
     P(2, 2, r'接上導線後，20 $\Omega$ 電阻器兩端的電壓是多少？解釋你的答案。', r'After the wire is connected, what is the voltage across the 20 $\Omega$ resistor? Explain your answer.',
       r'0 \quad 1A\\A、B 之間的導線電阻可忽略不計，A、B 之間的電壓為零，所以 20 $\Omega$ 和 30 $\Omega$ 都沒有電流 \quad 1',
       r'0 \quad 1A\\The wire between A and B has negligible resistance, so the voltage between A and B is zero and no current flows in the 20 $\Omega$ or 30 $\Omega$ \quad 1', '1A+1')],
    fig=F13s))

# SQ14 燈泡與兩個開關
Q.append(sq(2,
    r'圖示電路中，三個相同的燈泡 L$_1$、L$_2$、L$_3$ 及兩個開關 S$_1$、S$_2$ 接到一個 6.0 V 電池，%s。每個燈泡可視為 6.0 $\Omega$ 的電阻器。' % NB[0],
    r'In the circuit shown, three identical lamps L$_1$, L$_2$, L$_3$ and two switches S$_1$, S$_2$ are connected to a 6.0 V battery; %s. Each lamp can be regarded as a 6.0 $\Omega$ resistor.' % NB[1],
    [P(1, 1, r'S$_1$ 和 S$_2$ 都斷開時，哪些燈泡亮起？', r'When both S$_1$ and S$_2$ are open, which lamps light up?',
       r'L$_1$ 和 L$_2$ \quad 1A', r'L$_1$ and L$_2$ \quad 1A', '1A'),
     P(1, 1, r'只閉合 S$_1$ 時，哪些燈泡亮起？', r'When only S$_1$ is closed, which lamps light up?',
       r'L$_1$、L$_2$ 和 L$_3$ \quad 1A', r'L$_1$, L$_2$ and L$_3$ \quad 1A', '1A'),
     P(2, 2, r'再閉合 S$_2$（即兩個開關都閉合），L$_1$ 會怎樣？解釋你的答案。', r'S$_2$ is now also closed (both switches closed). What happens to L$_1$? Explain your answer.',
       r'L$_1$ 熄滅 \quad 1\\S$_2$ 電阻可忽略不計，令 L$_1$ 短路，L$_1$ 兩端沒有電壓，電流全部經 S$_2$ 流過 \quad 1',
       r'L$_1$ goes out \quad 1\\S$_2$ has negligible resistance and short-circuits L$_1$; there is no voltage across L$_1$ and all the current flows through S$_2$ \quad 1', '1+1'),
     P(2, 2, r'求兩個開關都閉合時流經電池的電流。', r'Find the current through the battery when both switches are closed.',
       r'L$_2$、L$_3$ 並聯 $=\dfrac{6.0}{2}=3.0\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{3.0}=2.0$ A \quad 1A',
       r'L$_2$ and L$_3$ in parallel $=\dfrac{6.0}{2}=3.0\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{3.0}=2.0$ A \quad 1A', '1M+1A')],
    fig=LOOP(E(0, 0, 1.3, 0, 'L$_1$', 'L', below=True) + over(0, 1.3, 0, 'S', 0.8, 'S$_2$') +
             PAR(1.3, 3.7, 0, [('L', 'L$_2$')], [('S', 'S$_1$'), ('L', 'L$_3$')]), 0, 3.7, '6.0 V', yb=-1.65)))

# SQ15 三段式電暖爐
Rlo = 55 + 110; Ilo = 220 / Rlo; Rhi = par(55, 110); Ihi = 220 / Rhi
Q.append(sq(2,
    r'一個電暖爐有兩條發熱線，電阻分別為 55 $\Omega$ 和 110 $\Omega$，接到 220 V 的電源。轉動控制掣可以令兩條發熱線串聯，或只用其中一條，或兩條並聯。',
    r'An electric heater has two heating wires of resistances 55 $\Omega$ and 110 $\Omega$, connected to a 220 V supply. By turning a control knob, the two wires can be connected in series, or one wire can be used alone, or the two can be connected in parallel.',
    [P(2, 2, r'兩條發熱線串聯時，求流經電暖爐的電流。', r'Find the current through the heater when the two wires are in series.',
       r'$R=55+110=165\ \Omega$ \quad 1M\\$I=\dfrac{220}{165}=%s$ A \quad 1A' % sf(Ilo, 3), r'$R=55+110=165\ \Omega$ \quad 1M\\$I=\dfrac{220}{165}=%s$ A \quad 1A' % sf(Ilo, 3), '1M+1A'),
     P(2, 2, r'兩條發熱線並聯時，求等效電阻及流經電暖爐的電流。', r'Find the equivalent resistance and the current through the heater when the two wires are in parallel.',
       r'$R=\dfrac{55\times110}{165}=%s\ \Omega$ \quad 1A\\$I=\dfrac{220}{%s}=%s$ A（或 $\dfrac{220}{55}+\dfrac{220}{110}=4.0+2.0$） \quad 1A' % (sf(Rhi, 3), sf(Rhi, 3), sf(Ihi, 2)),
       r'$R=\dfrac{55\times110}{165}=%s\ \Omega$ \quad 1A\\$I=\dfrac{220}{%s}=%s$ A (or $\dfrac{220}{55}+\dfrac{220}{110}=4.0+2.0$) \quad 1A' % (sf(Rhi, 3), sf(Rhi, 3), sf(Ihi, 2)), '1A+1A'),
     P(1, 2, r'解釋為何三種接法中，並聯時流經電暖爐的電流最大。', r'Explain why, of the three connections, the current through the heater is largest when the wires are in parallel.',
       r'並聯時等效電阻最小（比任何一條發熱線的電阻還要小），電壓相同下電流最大 \quad 1',
       r'In parallel the equivalent resistance is the smallest (less than either wire), so for the same voltage the current is largest \quad 1', '1')]))

# SQ16 求未知電阻 R
Rt = 12 / 0.50; Rp = Rt - 8; Rx = 1 / (1 / Rp - 1 / 20); V20 = 0.50 * Rp; IR = V20 / Rx
close(Rx, 80)
Q.append(sq(2,
    r'圖示電路中，電池的電壓為 12 V，內電阻可忽略不計。理想安培計的讀數為 0.50 A。',
    r'In the circuit shown, the battery has a voltage of 12 V and negligible internal resistance. The reading of the ideal ammeter is 0.50 A.',
    [P(1, 1, r'求電路的等效電阻。', r'Find the equivalent resistance of the circuit.', r'$\dfrac{12}{0.50}=24\ \Omega$ \quad 1A', r'$\dfrac{12}{0.50}=24\ \Omega$ \quad 1A', '1A'),
     P(2, 3, r'求 $R$。', r'Find $R$.',
       r'並聯部分 $=24-8=16\ \Omega$ \quad 1M\\$\dfrac{1}{R}=\dfrac{1}{16}-\dfrac{1}{20}$，$R=80\ \Omega$ \quad 1A',
       r'Parallel part $=24-8=16\ \Omega$ \quad 1M\\$\dfrac{1}{R}=\dfrac{1}{16}-\dfrac{1}{20}$, $R=80\ \Omega$ \quad 1A', '1M+1A'),
     P(2, 2, r'求 20 $\Omega$ 電阻器兩端的電壓及流經 $R$ 的電流。', r'Find the voltage across the 20 $\Omega$ resistor and the current through $R$.',
       r'$V=0.50\times16=8.0$ V \quad 1A\\$I_R=\dfrac{8.0}{80}=0.10$ A \quad 1A', r'$V=0.50\times16=8.0$ V \quad 1A\\$I_R=\dfrac{8.0}{80}=0.10$ A \quad 1A', '1A+1A')],
    fig=LOOP(E(0, 0, 1.1, 0, '', 'A') + E(1.1, 0, 2.4, 0, O(8)) + PAR(2.4, 4.0, 0, ['$R$'], [O(20)]), 0, 4.0, '12 V', yb=-1.65)))
assert abs(IR - 0.10) < 1e-9

# SQ17 數據表：n 個相同電阻器並聯
ns = [1, 2, 3, 4]; Is_ = [0.25, 0.50, 0.75, 1.00]
Rs17 = [3.0 / i for i in Is_]
tz = table([('並聯電阻器數目 $n$', ['1', '2', '3', '4']), ('電池電流 $I$ / A', ['0.25', '0.50', '0.75', '1.00'])], cw=1.3, hw=3.6)
te = table([('number of resistors $n$', ['1', '2', '3', '4']), ('battery current $I$ / A', ['0.25', '0.50', '0.75', '1.00'])], cw=1.3, hw=4.0)
Q.append(sq(2,
    r'一名學生把 $n$ 個相同的電阻器並聯後接到一個 3.0 V 電池（內電阻可忽略不計），並記錄流經電池的電流 $I$，結果如下表。',
    r'A student connects $n$ identical resistors in parallel to a 3.0 V battery of negligible internal resistance and records the current $I$ through the battery. The results are shown in the table.',
    [P(2, 2, r'求 $n=1$ 及 $n=4$ 時的等效電阻。', r'Find the equivalent resistance when $n=1$ and when $n=4$.',
       r'$n=1$：$\dfrac{3.0}{0.25}=12\ \Omega$ \quad 1A\\$n=4$：$\dfrac{3.0}{1.00}=3.0\ \Omega$ \quad 1A',
       r'$n=1$: $\dfrac{3.0}{0.25}=12\ \Omega$ \quad 1A\\$n=4$: $\dfrac{3.0}{1.00}=3.0\ \Omega$ \quad 1A', '1A+1A'),
     P(1, 2, r'寫出等效電阻與 $n$ 的關係。', r'State the relation between the equivalent resistance and $n$.',
       r'等效電阻 $=\dfrac{12}{n}$（與 $n$ 成反比） \quad 1', r'Equivalent resistance $=\dfrac{12}{n}$ (inversely proportional to $n$) \quad 1', '1'),
     P(1, 1, r'預測 $n=6$ 時流經電池的電流。', r'Predict the current through the battery when $n=6$.',
       r'$I=\dfrac{3.0}{12/6}=1.5$ A \quad 1A', r'$I=\dfrac{3.0}{12/6}=1.5$ A \quad 1A', '1A'),
     P(1, 2, r'解釋為何流經電池的電流與 $n$ 成正比。', r'Explain why the current through the battery is directly proportional to $n$.',
       r'每個電阻器兩端的電壓都是 3.0 V，各有 0.25 A 電流；總電流是各支路電流之和 $=0.25n$ \quad 1',
       r'Each resistor has 3.0 V across it and carries 0.25 A; the total current is the sum of the branch currents $=0.25n$ \quad 1', '1')],
    fig_zh=tz, fig_en=te))
for n_, i_ in zip(ns, Is_):
    close(3.0 / i_, 12 / n_)

# SQ18 誤把安培計當伏特計
Vv = 4.5 * 10 / 15; IA = 4.5 / 5
Q.append(sq(2,
    r'一個 5 $\Omega$ 電阻器和一個 10 $\Omega$ 電阻器串聯後接到一個 4.5 V 電池，%s。一名學生想量度 10 $\Omega$ 電阻器兩端的電壓。' % NB[0],
    r'A 5 $\Omega$ resistor and a 10 $\Omega$ resistor are connected in series to a 4.5 V battery; %s. A student wants to measure the voltage across the 10 $\Omega$ resistor.' % NB[1],
    [P(2, 2, r'若把理想伏特計接在 10 $\Omega$ 電阻器的兩端，讀數是多少？', r'If an ideal voltmeter is connected across the 10 $\Omega$ resistor, what is its reading?',
       r'$I=\dfrac{4.5}{15}=0.30$ A \quad 1M\\$V=0.30\times10=3.0$ V \quad 1A', r'$I=\dfrac{4.5}{15}=0.30$ A \quad 1M\\$V=0.30\times10=3.0$ V \quad 1A', '1M+1A'),
     P(2, 2, r'該學生錯誤地把一個理想安培計接在 10 $\Omega$ 電阻器的兩端，如圖所示。求安培計的讀數。',
       r'The student wrongly connects an ideal ammeter across the 10 $\Omega$ resistor, as shown. Find the reading of the ammeter.',
       r'理想安培計電阻可忽略不計，令 10 $\Omega$ 短路，$R=5\ \Omega$ \quad 1M\\$I=\dfrac{4.5}{5}=0.90$ A \quad 1A',
       r'The ideal ammeter has negligible resistance and shorts the 10 $\Omega$, $R=5\ \Omega$ \quad 1M\\$I=\dfrac{4.5}{5}=0.90$ A \quad 1A', '1M+1A'),
     P(1, 2, r'在 (b) 的情況下，流經 10 $\Omega$ 電阻器的電流是多少？', r'In the situation of (b), what is the current through the 10 $\Omega$ resistor?',
       r'0（10 $\Omega$ 兩端的電壓為零） \quad 1A', r'0 (the voltage across the 10 $\Omega$ is zero) \quad 1A', '1A')],
    zh_after=r'（圖為 (b) 的接法）', en_after=r'(The figure shows the connection in (b).)',
    fig=LOOP(E(0, 0, 1.3, 0, O(5)) + E(1.3, 0, 2.8, 0, O(10), below=True) + over(1.3, 2.8, 0, 'A', 0.8), 0, 2.8, '4.5 V', yb=-1.3)))

# SQ19 燈泡斷路
I0 = 6 / (4 + 2); I2 = I0 / 2; I1 = 6 / 8; V2a = I0 * 2; V2b = I1 * 4
Q.append(sq(2,
    r'圖示電路中，三個相同的燈泡 L$_1$、L$_2$、L$_3$ 接到一個 6.0 V 電池，%s。每個燈泡可視為 4.0 $\Omega$ 的電阻器。' % NB[0],
    r'In the circuit shown, three identical lamps L$_1$, L$_2$ and L$_3$ are connected to a 6.0 V battery; %s. Each lamp can be regarded as a 4.0 $\Omega$ resistor.' % NB[1],
    [P(2, 2, r'求流經電池的電流。', r'Find the current through the battery.',
       r'$R=4.0+\dfrac{4.0}{2}=6.0\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{6.0}=1.0$ A \quad 1A', r'$R=4.0+\dfrac{4.0}{2}=6.0\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{6.0}=1.0$ A \quad 1A', '1M+1A'),
     P(1, 1, r'求 L$_2$ 兩端的電壓。', r'Find the voltage across L$_2$.', r'$V=1.0\times2.0=2.0$ V \quad 1A', r'$V=1.0\times2.0=2.0$ V \quad 1A', '1A'),
     P(2, 2, r'L$_3$ 的燈絲燒斷。求流經 L$_1$ 的電流及 L$_2$ 兩端的電壓。', r'The filament of L$_3$ breaks. Find the current through L$_1$ and the voltage across L$_2$.',
       r'$I=\dfrac{6.0}{4.0+4.0}=0.75$ A \quad 1A\\$V_2=0.75\times4.0=3.0$ V \quad 1A', r'$I=\dfrac{6.0}{4.0+4.0}=0.75$ A \quad 1A\\$V_2=0.75\times4.0=3.0$ V \quad 1A', '1A+1A'),
     P(1, 2, r'解釋為何 L$_3$ 燒斷後 L$_2$ 兩端的電壓增加。', r'Explain why the voltage across L$_2$ increases after L$_3$ breaks.',
       r'L$_2$ 部分的電阻由 2.0 $\Omega$ 增至 4.0 $\Omega$，在串聯電路中分得的電壓比例增加（L$_1$ 的電流及電壓減少） \quad 1',
       r'The resistance of the L$_2$ part rises from 2.0 $\Omega$ to 4.0 $\Omega$, so it takes a larger share of the voltage in the series circuit (the current and voltage of L$_1$ decrease) \quad 1', '1')],
    fig=LOOP(E(0, 0, 1.3, 0, 'L$_1$', 'L') + PAR(1.3, 3.1, 0, [('L', 'L$_2$')], [('L', 'L$_3$')]), 0, 3.1, '6.0 V', yb=-1.65)))
assert abs(V2a - 2.0) < 1e-9 and abs(V2b - 3.0) < 1e-9

# SQ20 四個 12 Ω 的組合
close(12 + par(12, 12, 12), 16); close(par(12, 36), 9); close(24 + 6, 30)
Q.append(sq(2,
    r'一名學生有四個相同的 12 $\Omega$ 電阻器，每次四個都要用上。',
    r'A student has four identical 12 $\Omega$ resistors, and all four must be used each time.',
    [P(2, 2, r'求可得到的最大及最小等效電阻。', r'Find the maximum and minimum equivalent resistances that can be obtained.',
       r'最大：全部串聯 $=48\ \Omega$ \quad 1A\\最小：全部並聯 $=\dfrac{12}{4}=3\ \Omega$ \quad 1A', r'Maximum: all in series $=48\ \Omega$ \quad 1A\\Minimum: all in parallel $=\dfrac{12}{4}=3\ \Omega$ \quad 1A', '1A+1A'),
     P(2, 2, r'描述怎樣連接以得到 16 $\Omega$，並以計算支持。', r'Describe how to connect them to obtain 16 $\Omega$, and support your answer with a calculation.',
       r'三個並聯後再與第四個串聯 \quad 1\\$\dfrac{12}{3}+12=16\ \Omega$ \quad 1', r'Three in parallel, then in series with the fourth \quad 1\\$\dfrac{12}{3}+12=16\ \Omega$ \quad 1', '1+1'),
     P(2, 2, r'描述怎樣連接以得到 9 $\Omega$，並以計算支持。', r'Describe how to connect them to obtain 9 $\Omega$, and support your answer with a calculation.',
       r'三個串聯後再與第四個並聯 \quad 1\\$\dfrac{36\times12}{36+12}=9\ \Omega$ \quad 1', r'Three in series, then in parallel with the fourth \quad 1\\$\dfrac{36\times12}{36+12}=9\ \Omega$ \quad 1', '1+1')]))

# SQ21 各部分的電壓
Rt = 2 + par(3, 6) + 4; I = 12 / Rt; V1 = I * 2; Vp = I * 2; V4 = I * 4; I6 = Vp / 6
close(Rt, 8)
Q.append(sq(2,
    r'圖示電路中，電池的電壓為 12 V，內電阻可忽略不計。',
    r'In the circuit shown, the battery has a voltage of 12 V and negligible internal resistance.',
    [P(2, 2, r'求電路的等效電阻及流經電池的電流。', r'Find the equivalent resistance of the circuit and the current through the battery.',
       r'$R=2+\dfrac{3\times6}{9}+4=8\ \Omega$ \quad 1A\\$I=\dfrac{12}{8}=1.5$ A \quad 1A', r'$R=2+\dfrac{3\times6}{9}+4=8\ \Omega$ \quad 1A\\$I=\dfrac{12}{8}=1.5$ A \quad 1A', '1A+1A'),
     P(2, 2, r'求 2 $\Omega$ 電阻器、並聯組合及 4 $\Omega$ 電阻器兩端的電壓，並驗證三者之和等於電池電壓。',
       r'Find the voltages across the 2 $\Omega$ resistor, the parallel combination and the 4 $\Omega$ resistor, and check that they add up to the battery voltage.',
       r'$V_2=1.5\times2=3.0$ V，$V_\text{並}=1.5\times2=3.0$ V，$V_4=1.5\times4=6.0$ V \quad 1A\\$3.0+3.0+6.0=12$ V \quad 1',
       r'$V_2=1.5\times2=3.0$ V, $V_\text{par}=1.5\times2=3.0$ V, $V_4=1.5\times4=6.0$ V \quad 1A\\$3.0+3.0+6.0=12$ V \quad 1', '1A+1'),
     P(1, 1, r'求流經 6 $\Omega$ 電阻器的電流。', r'Find the current through the 6 $\Omega$ resistor.', r'$I_6=\dfrac{3.0}{6}=0.50$ A \quad 1A', r'$I_6=\dfrac{3.0}{6}=0.50$ A \quad 1A', '1A')],
    fig=LOOP(E(0, 0, 1.3, 0, O(2)) + PAR(1.3, 3.1, 0, [O(3)], [O(6)]) + E(3.1, 0, 4.4, 0, O(4)), 0, 4.4, '12 V', yb=-1.65)))

# SQ22 三端星形網絡
FT = (PIC + Tm(0, 0, 'X') + E(0, 0, 1.6, 0, O(4)) + E(1.6, 0, 3.2, 0, O(6)) + Tm(3.2, 0, 'Y', 'right') +
      E(1.6, 0, 1.6, -1.4, O(12)) + Tm(1.6, -1.4, 'Z', 'below') + D((1.6, 0)) + N(1.6, 0, 'O', 'above') + END)
Q.append(sq(2,
    r'圖中三個電阻器接到 O 點，X、Y、Z 是三個端鈕。',
    r'In the figure, three resistors are joined at point O. X, Y and Z are three terminals.',
    [P(2, 2, r'求 X、Y 之間的等效電阻，並解釋為何 12 $\Omega$ 電阻器不影響答案。', r'Find the equivalent resistance between X and Y, and explain why the 12 $\Omega$ resistor does not affect the answer.',
       r'$R_\text{XY}=4+6=10\ \Omega$ \quad 1A\\Z 端沒有接通，12 $\Omega$ 沒有電流 \quad 1', r'$R_\text{XY}=4+6=10\ \Omega$ \quad 1A\\Terminal Z is not connected, so no current flows in the 12 $\Omega$ \quad 1', '1A+1'),
     P(1, 1, r'求 Y、Z 之間的等效電阻。', r'Find the equivalent resistance between Y and Z.', r'$R_\text{YZ}=6+12=18\ \Omega$ \quad 1A', r'$R_\text{YZ}=6+12=18\ \Omega$ \quad 1A', '1A'),
     P(2, 3, r'現用一條電阻可忽略不計的導線把 Y 和 Z 連接。求 X 與 Y 之間的等效電阻。', r'Y and Z are now connected by a wire of negligible resistance. Find the equivalent resistance between X and Y.',
       r'6 $\Omega$ 與 12 $\Omega$ 都接在 O 與 Y(Z) 之間，並聯 $=4\ \Omega$ \quad 1M\\$R=4+4=8\ \Omega$ \quad 1A',
       r'6 $\Omega$ and 12 $\Omega$ are both between O and Y(Z), in parallel $=4\ \Omega$ \quad 1M\\$R=4+4=8\ \Omega$ \quad 1A', '1M+1A')],
    fig=FT))
close(req([('X', 'O', 4), ('O', 'Y', 6), ('O', 'Z', 12), ('Y', 'Z', 0)], 'X', 'Y'), 8)

# SQ23 正方形加對角導線
R0 = 6
ed = [('A', 'B', R0), ('B', 'C', R0), ('C', 'D', R0), ('D', 'A', R0)]
rAC_w = req(ed + [('B', 'D', 0)], 'A', 'C'); rAC = req(ed, 'A', 'C'); rAB_w = req(ed + [('B', 'D', 0)], 'A', 'B')
close(rAC_w, 6); close(rAC, 6); close(rAB_w, 3)
Fsq2 = (PIC + E(0, 2, 2, 2, O(6)) + E(2, 2, 2, 0, O(6)) + E(2, 0, 0, 0, O(6)) + E(0, 0, 0, 2, O(6)) +
        W((2, 2), (0, 0)) + D((0, 2), (2, 2), (2, 0), (0, 0)) + N(0, 2, 'A', 'above left') + N(2, 2, 'B', 'above right') +
        N(2, 0, 'C', 'below right') + N(0, 0, 'D', 'below left') + END)
Q.append(sq(2,
    r'四個 6 $\Omega$ 電阻器連接成正方形 ABCD，一條電阻可忽略不計的導線連接 B 和 D，如圖所示。',
    r'Four 6 $\Omega$ resistors are connected to form a square ABCD, and a wire of negligible resistance connects B and D, as shown.',
    [P(2, 3, r'求 A、C 之間的等效電阻。', r'Find the equivalent resistance between A and C.',
       r'B、D 成為同一節點：AB 與 AD 並聯 $=3\ \Omega$，BC 與 DC 並聯 $=3\ \Omega$ \quad 1M\\$R_\text{AC}=3+3=6\ \Omega$ \quad 1A',
       r'B and D become one node: AB and AD in parallel $=3\ \Omega$, BC and DC in parallel $=3\ \Omega$ \quad 1M\\$R_\text{AC}=3+3=6\ \Omega$ \quad 1A', '1M+1A'),
     P(2, 3, r'若移去 BD 導線，A、C 之間的等效電阻會否改變？解釋你的答案。', r'If the wire BD is removed, will the equivalent resistance between A and C change? Explain your answer.',
       r'不會改變（兩條 12 $\Omega$ 路徑並聯，仍為 6 $\Omega$） \quad 1\\電路對稱，A 與 B 之間的電壓等於 A 與 D 之間的電壓，B、D 之間沒有電壓，導線 BD 本來就沒有電流 \quad 1',
       r'No change (two 12 $\Omega$ paths in parallel, still 6 $\Omega$) \quad 1\\By symmetry the voltage between A and B equals that between A and D, so there is no voltage between B and D and no current flowed in the wire BD anyway \quad 1', '1+1'),
     P(2, 3, r'保留 BD 導線，求 A、B 之間的等效電阻。', r'With the wire BD in place, find the equivalent resistance between A and B.',
       r'AB 與 AD 都接在 A 與 B(D) 之間，並聯 $=3\ \Omega$；BC、DC 兩端都接在 B(D)，C 點只連接 B(D)，沒有電流 \quad 1M\\$R_\text{AB}=3\ \Omega$ \quad 1A',
       r'AB and AD are both between A and B(D), in parallel $=3\ \Omega$; BC and DC both end at B(D), so C connects only to B(D) and carries no current \quad 1M\\$R_\text{AB}=3\ \Omega$ \quad 1A', '1M+1A')],
    fig=Fsq2))

# SQ25 開關令並聯支路接通
I_o = 12 / 12; Rc = 6 + par(6, 6); I_c = 12 / Rc; V6 = I_c * 6
Q.append(sq(2,
    r'圖示電路中，三個電阻器的電阻均為 6.0 $\Omega$，電池的電壓為 12 V，內電阻可忽略不計，安培計是理想的。',
    r'In the circuit shown, each of the three resistors has resistance 6.0 $\Omega$. The battery has a voltage of 12 V and negligible internal resistance, and the ammeter is ideal.',
    [P(2, 2, r'S 斷開時，求電路的等效電阻及安培計的讀數。', r'When S is open, find the equivalent resistance of the circuit and the reading of the ammeter.',
       r'$R=6.0+6.0=12\ \Omega$ \quad 1A\\$I=\dfrac{12}{12}=1.0$ A \quad 1A', r'$R=6.0+6.0=12\ \Omega$ \quad 1A\\$I=\dfrac{12}{12}=1.0$ A \quad 1A', '1A+1A'),
     P(2, 2, r'S 閉合時，求電路的等效電阻及安培計的讀數。', r'When S is closed, find the equivalent resistance of the circuit and the reading of the ammeter.',
       r'$R=6.0+\dfrac{6.0}{2}=9.0\ \Omega$ \quad 1A\\$I=\dfrac{12}{9.0}=%s$ A \quad 1A' % sf(I_c, 3), r'$R=6.0+\dfrac{6.0}{2}=9.0\ \Omega$ \quad 1A\\$I=\dfrac{12}{9.0}=%s$ A \quad 1A' % sf(I_c, 3), '1A+1A'),
     P(2, 2, r'S 閉合後，左邊 6.0 $\Omega$ 電阻器兩端的電壓是多少？解釋為何它比 S 斷開時大。', r'After S is closed, what is the voltage across the left-hand 6.0 $\Omega$ resistor? Explain why it is larger than when S is open.',
       r'$V=%s\times6.0=8.0$ V（斷開時為 6.0 V） \quad 1A\\閉合 S 後並聯部分的電阻減少，總電流增加，流經左邊電阻器的電流增加 \quad 1' % sf(I_c, 3),
       r'$V=%s\times6.0=8.0$ V (6.0 V when S is open) \quad 1A\\Closing S reduces the resistance of the parallel part, so the total current, which flows through the left-hand resistor, increases \quad 1' % sf(I_c, 3), '1A+1')],
    fig=LOOP(E(0, 0, 1.1, 0, '', 'A') + E(1.1, 0, 2.4, 0, O('6.0')) + PAR(2.4, 4.6, 0, [O('6.0')], [('S', 'S'), O('6.0')]), 0, 4.6, '12 V', yb=-1.65)))
assert abs(V6 - 8.0) < 1e-9

# ---------- SQ 難 ----------
# SQ24 黑盒內的星形網絡
RAB, RBC, RAC = 6, 10, 8
RA = (RAB + RAC - RBC) / 2; RB = RAB - RA; RC = RAC - RA
close(RA, 2); close(RB, 4); close(RC, 6)
Rq = RB + par(RA, RC)
Fbox = (r'\begin{tikzpicture}[x=1.45cm,y=1.45cm,font=\small]' + r'\draw[thick,fill=gray!12] (0,0) rectangle (3,1.8);' +
        W((0, 1.2), (-0.5, 1.2)) + Tm(-0.5, 1.2, 'A') + W((3, 1.2), (3.5, 1.2)) + Tm(3.5, 1.2, 'B', 'right') +
        W((1.5, 0), (1.5, -0.5)) + Tm(1.5, -0.5, 'C', 'below') + END)
Q.append(sq(3,
    r'一個黑盒有三個端鈕 A、B、C。盒內有三個電阻器，各有一端接到盒內同一點 O，另一端分別接到 A、B、C。一名學生用萬用電錶量得端鈕之間的電阻：A、B 之間 6 $\Omega$；B、C 之間 10 $\Omega$；A、C 之間 8 $\Omega$。',
    r'A black box has three terminals A, B and C. Inside the box are three resistors; one end of each is joined to the same point O inside the box, and the other ends are connected to A, B and C respectively. A student uses a multimeter to measure the resistances between terminals: 6 $\Omega$ between A and B; 10 $\Omega$ between B and C; 8 $\Omega$ between A and C.',
    [P(1, 2, r'設接到 A、B、C 的電阻器的電阻分別為 $R_A$、$R_B$、$R_C$。解釋為何 A、B 之間的電阻等於 $R_A+R_B$。',
       r'Let the resistances of the resistors connected to A, B and C be $R_A$, $R_B$ and $R_C$. Explain why the resistance between A and B equals $R_A+R_B$.',
       r'量度 A、B 時 C 端沒有接通，$R_C$ 沒有電流，$R_A$ 與 $R_B$ 經 O 串聯 \quad 1',
       r'When measuring between A and B, terminal C is not connected, so no current flows in $R_C$; $R_A$ and $R_B$ are in series through O \quad 1', '1'),
     P(3, 4, r'求 $R_A$、$R_B$ 和 $R_C$。', r'Find $R_A$, $R_B$ and $R_C$.',
       r'$R_A+R_B=6$，$R_B+R_C=10$，$R_A+R_C=8$ \quad 1M\\三式相加：$R_A+R_B+R_C=12$ \quad 1M\\$R_A=2\ \Omega$，$R_B=4\ \Omega$，$R_C=6\ \Omega$ \quad 1A',
       r'$R_A+R_B=6$, $R_B+R_C=10$, $R_A+R_C=8$ \quad 1M\\Adding: $R_A+R_B+R_C=12$ \quad 1M\\$R_A=2\ \Omega$, $R_B=4\ \Omega$, $R_C=6\ \Omega$ \quad 1A', '1M+1M+1A'),
     P(2, 3, r'用一條電阻可忽略不計的導線把 A 和 C 連接。求 B 與 A 之間的電阻。', r'A and C are connected by a wire of negligible resistance. Find the resistance between B and A.',
       r'$R_A$ 與 $R_C$ 都接在 O 與 A(C) 之間，並聯 $=\dfrac{2\times6}{8}=1.5\ \Omega$ \quad 1M\\$R=4+1.5=5.5\ \Omega$ \quad 1A',
       r'$R_A$ and $R_C$ are both between O and A(C), in parallel $=\dfrac{2\times6}{8}=1.5\ \Omega$ \quad 1M\\$R=4+1.5=5.5\ \Omega$ \quad 1A', '1M+1A')],
    fig=Fbox))
close(Rq, 5.5)

# SQ26 平衡電橋
ed = [('X', 'M', 3), ('M', 'Y', 6), ('X', 'N', 4), ('N', 'Y', 8), ('M', 'N', 10)]
r = req(ed, 'X', 'Y'); close(r, par(9, 12))
Q.append(sq(3,
    r'圖示的電阻器網絡接到一個 9.0 V 電池（內電阻可忽略不計，圖中沒有畫出），X 接電池正極，Y 接負極。',
    r'The resistor network shown is connected to a 9.0 V battery of negligible internal resistance (not shown), with X connected to the positive terminal and Y to the negative terminal.',
    [P(2, 3, r'假設沒有電流流經 10 $\Omega$ 電阻器，求 3 $\Omega$ 電阻器兩端的電壓及 4 $\Omega$ 電阻器兩端的電壓。',
       r'Assuming no current flows through the 10 $\Omega$ resistor, find the voltage across the 3 $\Omega$ resistor and that across the 4 $\Omega$ resistor.',
       r'上支路 $I=\dfrac{9.0}{9}=1.0$ A，$V_3=3.0$ V \quad 1A\\下支路 $I=\dfrac{9.0}{12}=0.75$ A，$V_4=3.0$ V \quad 1A',
       r'Upper branch $I=\dfrac{9.0}{9}=1.0$ A, $V_3=3.0$ V \quad 1A\\Lower branch $I=\dfrac{9.0}{12}=0.75$ A, $V_4=3.0$ V \quad 1A', '1A+1A'),
     P(1, 2, r'由此解釋為何 10 $\Omega$ 電阻器確實沒有電流。', r'Hence explain why there is indeed no current in the 10 $\Omega$ resistor.',
       r'X 與 M 之間的電壓（3 $\Omega$ 兩端）和 X 與 N 之間的電壓（4 $\Omega$ 兩端）都是 3.0 V，所以 M、N 之間（即 10 $\Omega$ 兩端）沒有電壓，沒有電流 \quad 1',
       r'The voltage between X and M (across 3 $\Omega$) and that between X and N (across 4 $\Omega$) are both 3.0 V, so there is no voltage between M and N (across the 10 $\Omega$) and no current \quad 1', '1'),
     P(2, 2, r'求 X、Y 之間的等效電阻。', r'Find the equivalent resistance between X and Y.',
       r'略去 10 $\Omega$：9 $\Omega$ 與 12 $\Omega$ 並聯 \quad 1M\\$R=\dfrac{9\times12}{21}=%s\ \Omega$ \quad 1A' % sf(r, 3),
       r'Ignoring the 10 $\Omega$: 9 $\Omega$ and 12 $\Omega$ in parallel \quad 1M\\$R=\dfrac{9\times12}{21}=%s\ \Omega$ \quad 1A' % sf(r, 3), '1M+1A'),
     P(1, 2, r'若把 10 $\Omega$ 電阻器換成一條電阻可忽略不計的導線，等效電阻會否改變？', r'If the 10 $\Omega$ resistor is replaced by a wire of negligible resistance, will the equivalent resistance change?',
       r'不會，因 M、N 之間沒有電壓，導線亦沒有電流 \quad 1', r'No, since there is no voltage between M and N, the wire also carries no current \quad 1', '1')],
    fig=XY(PAR(0.4, 3.6, 0, [O(3), O(6)], [O(4), O(8)]) + E(2.0, 0.6, 2.0, -0.6, O(10)) + D((2.0, 0.6), (2.0, -0.6)) +
           N(2.0, 0.62, 'M', 'above') + N(2.0, -0.62, 'N', 'below'), 0.4, 3.6)))
close(req([('X', 'M', 3), ('M', 'Y', 6), ('X', 'N', 4), ('N', 'Y', 8), ('M', 'N', 0)], 'X', 'Y'), r)

# SQ27 兩級梯形網絡
ed = [('X', 'P', 3), ('P', 'Y', 6), ('P', 'Q', 3), ('Q', 'Y', 3)]
Rt = req(ed, 'X', 'Y'); close(Rt, 6)
I = 12 / Rt; VP = I * 3; IQ = VP / 6; VQ = IQ * 3
F27 = (PIC + W((-0.4, 0.9), (0, 0.9)) + E(0, 0.9, 1.5, 0.9, O(3)) + E(1.5, 0.9, 3.0, 0.9, O(3)) +
       E(1.5, 0.9, 1.5, -0.9, O(6)) + E(3.0, 0.9, 3.0, -0.9, O(3)) + W((3.0, -0.9), (-0.4, -0.9)) +
       D((1.5, 0.9), (1.5, -0.9)) + N(1.5, 0.9, 'P', 'above') + N(3.0, 0.9, 'Q', 'above') +
       W((-0.4, 0.9), (-0.4, 0.35)) + E(-0.4, 0.35, -0.4, -0.35, '12 V', 'B') + W((-0.4, -0.35), (-0.4, -0.9)) + END)
Q.append(sq(3,
    r'圖示電路中，電池的電壓為 12 V，內電阻可忽略不計。',
    r'In the circuit shown, the battery has a voltage of 12 V and negligible internal resistance.',
    [P(2, 3, r'求電路的等效電阻。', r'Find the equivalent resistance of the circuit.',
       r'P 右邊：$3+3=6\ \Omega$，與 6 $\Omega$ 並聯 $=3\ \Omega$ \quad 1M\\$R=3+3=6\ \Omega$ \quad 1A',
       r'To the right of P: $3+3=6\ \Omega$, in parallel with 6 $\Omega$ $=3\ \Omega$ \quad 1M\\$R=3+3=6\ \Omega$ \quad 1A', '1M+1A'),
     P(1, 1, r'求流經電池的電流。', r'Find the current through the battery.', r'$I=\dfrac{12}{6}=2.0$ A \quad 1A', r'$I=\dfrac{12}{6}=2.0$ A \quad 1A', '1A'),
     P(3, 4, r'求流經連接 Q 的直立 3 $\Omega$ 電阻器的電流及其兩端的電壓。', r'Find the current through the vertical 3 $\Omega$ resistor at Q and the voltage across it.',
       r'P 點以右部分兩端的電壓 $=2.0\times3=6.0$ V \quad 1M\\流經 P–Q 支路的電流 $=\dfrac{6.0}{6}=1.0$ A \quad 1A\\$V=1.0\times3=3.0$ V \quad 1A',
       r'Voltage across the part to the right of P $=2.0\times3=6.0$ V \quad 1M\\Current in the P–Q path $=\dfrac{6.0}{6}=1.0$ A \quad 1A\\$V=1.0\times3=3.0$ V \quad 1A', '1M+1A+1A')],
    fig=F27))
assert abs(IQ - 1.0) < 1e-9 and abs(VQ - 3.0) < 1e-9

# SQ28 導線短路串聯中的電阻器
F28 = (PIC + Tm(0, 0, 'X') + W((0, 0), (0.4, 0)) + E(0.4, 0, 1.7, 0, '$R_1$', below=True) + E(1.7, 0, 3.0, 0, '$R_2$', below=True) +
       E(3.0, 0, 4.3, 0, '$R_3$', below=True) + W((4.3, 0), (4.7, 0)) + Tm(4.7, 0, 'Y', 'right') +
       D((1.7, 0), (3.0, 0)) + N(1.7, 0.05, 'A', 'above') + N(3.0, 0.05, 'B', 'above') + END)
r_a = req([('X', 'A', 6), ('A', 'B', 12), ('B', 'Y', 4), ('X', 'B', 0)], 'X', 'Y')
r_b = req([('X', 'A', 6), ('A', 'B', 12), ('B', 'Y', 4), ('A', 'Y', 0)], 'X', 'Y')
r_c = req([('X', 'A', 6), ('A', 'B', 12), ('B', 'Y', 4), ('X', 'B', 0), ('A', 'Y', 0)], 'X', 'Y')
close(r_a, 4); close(r_b, 6); close(r_c, 2)
Q.append(sq(3,
    r'圖中 $R_1=6\ \Omega$、$R_2=12\ \Omega$、$R_3=4\ \Omega$ 串聯在 X、Y 之間，A、B 是它們之間的接點。',
    r'In the figure, $R_1=6\ \Omega$, $R_2=12\ \Omega$ and $R_3=4\ \Omega$ are connected in series between X and Y. A and B are the junctions between them.',
    [P(2, 2, r'用一條電阻可忽略不計的導線把 X 端連接到 B 點。哪些電阻器被短路？求 X、Y 之間的等效電阻。',
       r'A wire of negligible resistance connects the X end to point B. Which resistors are short-circuited? Find the equivalent resistance between X and Y.',
       r'$R_1$ 和 $R_2$ \quad 1A\\$R=4\ \Omega$ \quad 1A', r'$R_1$ and $R_2$ \quad 1A\\$R=4\ \Omega$ \quad 1A', '1A+1A'),
     P(1, 2, r'移去 (a) 的導線，改用導線把 A 點連接到 Y 端。求 X、Y 之間的等效電阻。', r'The wire in (a) is removed, and a wire now connects point A to the Y end. Find the equivalent resistance between X and Y.',
       r'$R_2$、$R_3$ 被短路，$R=6\ \Omega$ \quad 1A', r'$R_2$ and $R_3$ are shorted, $R=6\ \Omega$ \quad 1A', '1A'),
     P(3, 4, r'若同時接上 (a) 和 (b) 的兩條導線，求 X、Y 之間的等效電阻。', r'If both wires in (a) and (b) are connected at the same time, find the equivalent resistance between X and Y.',
       r'X 與 B 同一節點，A 與 Y 同一節點 \quad 1\\$R_1$（X–A）、$R_2$（A–B）、$R_3$（B–Y）都接在 X、Y 之間，三者並聯 \quad 1M\\$\dfrac{1}{R}=\dfrac{1}{6}+\dfrac{1}{12}+\dfrac{1}{4}$，$R=2\ \Omega$ \quad 1A',
       r'X and B are one node; A and Y are one node \quad 1\\$R_1$ (X–A), $R_2$ (A–B) and $R_3$ (B–Y) are all between X and Y, so all three are in parallel \quad 1M\\$\dfrac{1}{R}=\dfrac{1}{6}+\dfrac{1}{12}+\dfrac{1}{4}$, $R=2\ \Omega$ \quad 1A', '1+1M+1A')],
    fig=F28))

# SQ29 安培計接在不平衡支路的中點之間
V0 = 9.0
Rt = par(3, 6) + par(6, 6); I = V0 / Rt; Vl = I * par(3, 6); I3 = Vl / 3; I6r = (V0 - Vl) / 6; IA = I3 - I6r
close(Rt, 5); assert abs(IA - 0.3) < 1e-9
Q.append(sq(3,
    r'圖示電路中，電池的電壓為 9.0 V，內電阻可忽略不計。理想安培計連接 M 點和 N 點。',
    r'In the circuit shown, the battery has a voltage of 9.0 V and negligible internal resistance. An ideal ammeter connects points M and N.',
    [P(2, 3, r'求電路的等效電阻。', r'Find the equivalent resistance of the circuit.',
       r'安培計令 M、N 同一節點：左邊 $3\parallel6=2\ \Omega$，右邊 $6\parallel6=3\ \Omega$ \quad 1M\\$R=2+3=5\ \Omega$ \quad 1A',
       r'The ammeter makes M and N one node: left $3\parallel6=2\ \Omega$, right $6\parallel6=3\ \Omega$ \quad 1M\\$R=2+3=5\ \Omega$ \quad 1A', '1M+1A'),
     P(1, 1, r'求流經電池的電流。', r'Find the current through the battery.', r'$I=\dfrac{9.0}{5}=1.8$ A \quad 1A', r'$I=\dfrac{9.0}{5}=1.8$ A \quad 1A', '1A'),
     P(3, 4, r'求安培計的讀數，並指出電流經安培計是由 M 流向 N 還是由 N 流向 M。', r'Find the reading of the ammeter, and state whether the current in the ammeter flows from M to N or from N to M.',
       r'左邊兩端電壓 $=1.8\times2=3.6$ V，右邊 $=1.8\times3=5.4$ V \quad 1M\\流經左上 3 $\Omega$：$\dfrac{3.6}{3}=1.2$ A；流經右上 6 $\Omega$：$\dfrac{5.4}{6}=0.90$ A \quad 1M\\電池正極在右方，電流由右向左流過網絡：流入 M 的電流 0.90 A，流出 M 的電流 1.2 A，安培計讀數 $=1.2-0.90=0.30$ A，由 N 流向 M \quad 1A',
       r'Voltage across the left part $=1.8\times2=3.6$ V, right part $=1.8\times3=5.4$ V \quad 1M\\Upper-left 3 $\Omega$: $\dfrac{3.6}{3}=1.2$ A; upper-right 6 $\Omega$: $\dfrac{5.4}{6}=0.90$ A \quad 1M\\The positive terminal of the battery is on the right, so current flows through the network from right to left: 0.90 A enters M and 1.2 A leaves M, so the ammeter reading $=1.2-0.90=0.30$ A, from N to M \quad 1A', '1M+1M+1A')],
    fig=LOOP(PAR(0, 3.2, 0, [O(3), O(6)], [O(6), O(6)]) + E(1.6, 0.6, 1.6, -0.6, '', 'A') + D((1.6, 0.6), (1.6, -0.6)) +
             N(1.6, 0.62, 'M', 'above') + N(1.6, -0.62, 'N', 'below'), 0, 3.2, '9.0 V', yb=-1.7)))

# SQ30 用最少的 10 Ω 電阻器組成 7.5 Ω
two = sorted({20, 5}); three = sorted({30, 10 / 3, 15, 20 / 3})
close(par(10, 30), 7.5)
Q.append(sq(3,
    r'一名技術員需要一個 7.5 $\Omega$ 的等效電阻，但只有多個相同的 10 $\Omega$ 電阻器。',
    r'A technician needs an equivalent resistance of 7.5 $\Omega$ but only has a number of identical 10 $\Omega$ resistors.',
    [P(2, 3, r'證明只用兩個或三個 10 $\Omega$ 電阻器（全部用上）不能得到 7.5 $\Omega$。', r'Show that 7.5 $\Omega$ cannot be obtained using two or three 10 $\Omega$ resistors (all used).',
       r'兩個：20 $\Omega$ 或 5 $\Omega$ \quad 1\\三個：30 $\Omega$、3.33 $\Omega$、15 $\Omega$ 或 6.67 $\Omega$，都不是 7.5 $\Omega$ \quad 1',
       r'Two: 20 $\Omega$ or 5 $\Omega$ \quad 1\\Three: 30 $\Omega$, 3.33 $\Omega$, 15 $\Omega$ or 6.67 $\Omega$, none is 7.5 $\Omega$ \quad 1', '1+1'),
     P(2, 3, r'描述怎樣用四個 10 $\Omega$ 電阻器得到 7.5 $\Omega$，並以計算支持。', r'Describe how to obtain 7.5 $\Omega$ using four 10 $\Omega$ resistors, and support your answer with a calculation.',
       r'三個串聯（30 $\Omega$）後再與第四個並聯 \quad 1\\$\dfrac{30\times10}{30+10}=7.5\ \Omega$ \quad 1', r'Three in series (30 $\Omega$), then in parallel with the fourth \quad 1\\$\dfrac{30\times10}{30+10}=7.5\ \Omega$ \quad 1', '1+1'),
     P(2, 3, r'把 (b) 的組合接到一個 6.0 V 電池（內電阻可忽略不計）。求流經每個電阻器的電流。', r'The combination in (b) is connected to a 6.0 V battery of negligible internal resistance. Find the current through each resistor.',
       r'單獨的 10 $\Omega$：$\dfrac{6.0}{10}=0.60$ A \quad 1A\\串聯支路的三個：$\dfrac{6.0}{30}=0.20$ A \quad 1A',
       r'The single 10 $\Omega$: $\dfrac{6.0}{10}=0.60$ A \quad 1A\\Each of the three in series: $\dfrac{6.0}{30}=0.20$ A \quad 1A', '1A+1A')]))
for v in two + three:
    assert abs(v - 7.5) > 0.1

# =====================================================================
# S 短計算（20）：易 6、中 10、難 4
# =====================================================================
# S1
I = 10 / (20 + 30)
Q.append(s(1, 2, 2,
    r'一個 20 $\Omega$ 電阻器與一個 30 $\Omega$ 電阻器串聯後接到一個 10 V 電池，%s。求流經電池的電流。' % NB[0],
    r'A 20 $\Omega$ resistor and a 30 $\Omega$ resistor are connected in series to a 10 V battery; %s. Find the current through the battery.' % NB[1],
    r'$R=20+30=50\ \Omega$ \quad 1M\\$I=\dfrac{10}{50}=%s$ A \quad 1A' % sf(I, 2), r'$R=20+30=50\ \Omega$ \quad 1M\\$I=\dfrac{10}{50}=%s$ A \quad 1A' % sf(I, 2)))

# S2
r = par(15, 10)
Q.append(s(1, 2, 2,
    r'一個 15 $\Omega$ 電阻器與一個 10 $\Omega$ 電阻器並聯。求它們的等效電阻。',
    r'A 15 $\Omega$ resistor and a 10 $\Omega$ resistor are connected in parallel. Find their equivalent resistance.',
    r'$\dfrac{1}{R}=\dfrac{1}{15}+\dfrac{1}{10}$ \quad 1M\\$R=%s\ \Omega$ \quad 1A' % g(r), r'$\dfrac{1}{R}=\dfrac{1}{15}+\dfrac{1}{10}$ \quad 1M\\$R=%s\ \Omega$ \quad 1A' % g(r)))
close(r, 6)

# S3
Q.append(s(1, 2, 2,
    r'三個 9.0 $\Omega$ 的相同電阻器並聯後接到一個 6.0 V 電池，%s。求流經電池的電流。' % NB[0],
    r'Three identical 9.0 $\Omega$ resistors are connected in parallel to a 6.0 V battery; %s. Find the current through the battery.' % NB[1],
    r'$R=\dfrac{9.0}{3}=3.0\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{3.0}=2.0$ A \quad 1A', r'$R=\dfrac{9.0}{3}=3.0\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{3.0}=2.0$ A \quad 1A'))

# S4
Rx = 1 / (1 / 6 - 1 / 8); close(Rx, 24)
Q.append(s(1, 2, 2,
    r'一個電阻器 $R$ 與一個 8.0 $\Omega$ 電阻器並聯，等效電阻為 6.0 $\Omega$。求 $R$。',
    r'A resistor $R$ is connected in parallel with an 8.0 $\Omega$ resistor, giving an equivalent resistance of 6.0 $\Omega$. Find $R$.',
    r'$\dfrac{1}{6.0}=\dfrac{1}{R}+\dfrac{1}{8.0}$ \quad 1M\\$R=24\ \Omega$ \quad 1A', r'$\dfrac{1}{6.0}=\dfrac{1}{R}+\dfrac{1}{8.0}$ \quad 1M\\$R=24\ \Omega$ \quad 1A'))

# S5
I = 6.0 / 18
Q.append(s(1, 2, 2,
    r'一個 12 $\Omega$ 電阻器與一個 18 $\Omega$ 電阻器串聯後接到一個 6.0 V 電池，%s。一條電阻可忽略不計的導線接在 12 $\Omega$ 電阻器的兩端。求流經電池的電流。' % NB[0],
    r'A 12 $\Omega$ resistor and an 18 $\Omega$ resistor are connected in series to a 6.0 V battery; %s. A wire of negligible resistance is connected across the 12 $\Omega$ resistor. Find the current through the battery.' % NB[1],
    r'12 $\Omega$ 被短路，$R=18\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{18}=%s$ A \quad 1A' % sf(I, 2), r'The 12 $\Omega$ is shorted, $R=18\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{18}=%s$ A \quad 1A' % sf(I, 2)))

# S6
Q.append(s(1, 2, 2,
    r'一串裝飾燈有 6 個相同的燈泡，每個燈泡可視為 30 $\Omega$ 的電阻器，全部並聯。求整串燈泡的等效電阻。若其中一個燈泡燒斷，等效電阻變為多少？',
    r'A set of decorative lights has 6 identical lamps, each of which can be regarded as a 30 $\Omega$ resistor, all connected in parallel. Find the equivalent resistance of the set. If one lamp burns out, what does the equivalent resistance become?',
    r'$R=\dfrac{30}{6}=5.0\ \Omega$ \quad 1A\\$R^\prime=\dfrac{30}{5}=6.0\ \Omega$ \quad 1A', r'$R=\dfrac{30}{6}=5.0\ \Omega$ \quad 1A\\$R^\prime=\dfrac{30}{5}=6.0\ \Omega$ \quad 1A'))

# S7
Rt = 2 + par(5, 20); I = 6.0 / Rt; Vp = I * par(5, 20); I5 = Vp / 5
Q.append(s(2, 3, 3,
    r'一個 2.0 $\Omega$ 電阻器與一個由 5.0 $\Omega$ 及 20 $\Omega$ 電阻器組成的並聯組合串聯，接到一個 6.0 V 電池，%s。求流經電池的電流及流經 5.0 $\Omega$ 電阻器的電流。' % NB[0],
    r'A 2.0 $\Omega$ resistor is connected in series with a parallel combination of a 5.0 $\Omega$ and a 20 $\Omega$ resistor, and connected to a 6.0 V battery; %s. Find the current through the battery and the current through the 5.0 $\Omega$ resistor.' % NB[1],
    r'$R=2.0+\dfrac{5.0\times20}{25}=%s\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{%s}=%s$ A \quad 1A\\並聯部分電壓 $=%s\times4.0=%s$ V，$I_5=\dfrac{%s}{5.0}=%s$ A \quad 1A' % (sf(Rt, 2), sf(Rt, 2), sf(I, 2), sf(I, 2), sf(Vp, 2), sf(Vp, 2), sf(I5, 2)),
    r'$R=2.0+\dfrac{5.0\times20}{25}=%s\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{%s}=%s$ A \quad 1A\\Voltage across the parallel part $=%s\times4.0=%s$ V, $I_5=\dfrac{%s}{5.0}=%s$ A \quad 1A' % (sf(Rt, 2), sf(Rt, 2), sf(I, 2), sf(I, 2), sf(Vp, 2), sf(Vp, 2), sf(I5, 2))))
assert abs(I5 - 0.8) < 1e-9 and abs(Rt - 6) < 1e-9

# S8
Q.append(s(2, 3, 3,
    r'一個 12 $\Omega$ 電阻器與一個 4.0 $\Omega$ 電阻器並聯後接到一個電池，%s。流經 12 $\Omega$ 電阻器的電流為 0.50 A。求流經電池的電流。' % NB[0],
    r'A 12 $\Omega$ resistor and a 4.0 $\Omega$ resistor are connected in parallel to a battery; %s. The current through the 12 $\Omega$ resistor is 0.50 A. Find the current through the battery.' % NB[1],
    r'$V=0.50\times12=6.0$ V \quad 1M\\$I_4=\dfrac{6.0}{4.0}=1.5$ A \quad 1M\\$I=0.50+1.5=2.0$ A \quad 1A', r'$V=0.50\times12=6.0$ V \quad 1M\\$I_4=\dfrac{6.0}{4.0}=1.5$ A \quad 1M\\$I=0.50+1.5=2.0$ A \quad 1A'))

# S9
n_ = int(round(math.sqrt(72 / 2))); R_ = 72 / n_; close(R_ / n_, 2)
Q.append(s(2, 3, 3,
    r'$n$ 個相同的電阻器全部串聯時，等效電阻為 72 $\Omega$；全部並聯時，等效電阻為 2.0 $\Omega$。求 $n$ 及每個電阻器的電阻。',
    r'When $n$ identical resistors are all connected in series, the equivalent resistance is 72 $\Omega$; when they are all connected in parallel, it is 2.0 $\Omega$. Find $n$ and the resistance of each resistor.',
    r'$nR=72$，$\dfrac{R}{n}=2.0$ \quad 1M\\$n^2=\dfrac{72}{2.0}=36$，$n=6$ \quad 1A\\$R=\dfrac{72}{6}=12\ \Omega$ \quad 1A',
    r'$nR=72$, $\dfrac{R}{n}=2.0$ \quad 1M\\$n^2=\dfrac{72}{2.0}=36$, $n=6$ \quad 1A\\$R=\dfrac{72}{6}=12\ \Omega$ \quad 1A'))

# S10
Q.append(s(2, 2, 2,
    r'一條電阻為 30 $\Omega$ 的均勻電阻線剪成長度相等的五段，再把五段並聯。求新組合的電阻。',
    r'A uniform resistance wire of resistance 30 $\Omega$ is cut into five pieces of equal length, which are then connected in parallel. Find the resistance of the new combination.',
    r'每段 $\dfrac{30}{5}=6.0\ \Omega$ \quad 1M\\並聯：$\dfrac{6.0}{5}=1.2\ \Omega$ \quad 1A', r'Each piece $=\dfrac{30}{5}=6.0\ \Omega$ \quad 1M\\In parallel: $\dfrac{6.0}{5}=1.2\ \Omega$ \quad 1A'))

# S11
r = par(3, 9); close(r, 2.25)
Q.append(s(2, 2, 2,
    r'一條電阻為 12 $\Omega$ 的均勻電阻線屈成一個正方形。求正方形兩個相鄰角之間的等效電阻。',
    r'A uniform resistance wire of resistance 12 $\Omega$ is bent into a square. Find the equivalent resistance between two adjacent corners of the square.',
    r'兩條路徑：一邊 3.0 $\Omega$ 及三邊 9.0 $\Omega$，並聯 \quad 1M\\$R=\dfrac{3.0\times9.0}{12}=%s\ \Omega$ \quad 1A' % sf(r, 3),
    r'Two paths: one side 3.0 $\Omega$ and three sides 9.0 $\Omega$, in parallel \quad 1M\\$R=\dfrac{3.0\times9.0}{12}=%s\ \Omega$ \quad 1A' % sf(r, 3)))

# S12
Ia = 6.0 / 10; Ib = 6.0 / par(10, 15)
Q.append(s(2, 3, 3,
    r'一個 10 $\Omega$ 電阻器與一個 15 $\Omega$ 電阻器並聯後接到一個 6.0 V 電池，%s。開關 S 與 15 $\Omega$ 電阻器串聯。求 S 斷開時及閉合時流經電池的電流。' % NB[0],
    r'A 10 $\Omega$ resistor and a 15 $\Omega$ resistor are connected in parallel to a 6.0 V battery; %s. A switch S is in series with the 15 $\Omega$ resistor. Find the current through the battery when S is open and when S is closed.' % NB[1],
    r'S 斷開：$I=\dfrac{6.0}{10}=0.60$ A \quad 1A\\S 閉合：$R=\dfrac{10\times15}{25}=6.0\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{6.0}=1.0$ A \quad 1A',
    r'S open: $I=\dfrac{6.0}{10}=0.60$ A \quad 1A\\S closed: $R=\dfrac{10\times15}{25}=6.0\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{6.0}=1.0$ A \quad 1A'))
close(Ib, 1.0)

# S13
Q.append(s(2, 2, 3,
    r'一個 60 $\Omega$ 電阻器接到一個電池，%s。要令流經電池的電流變為原來的兩倍，應把多大的電阻器與 60 $\Omega$ 電阻器並聯？' % NB[0],
    r'A 60 $\Omega$ resistor is connected to a battery; %s. What resistor should be connected in parallel with the 60 $\Omega$ resistor so that the current through the battery is doubled?' % NB[1],
    r'電壓不變，電流加倍，等效電阻須減半為 30 $\Omega$ \quad 1M\\$\dfrac{1}{30}=\dfrac{1}{60}+\dfrac{1}{R}$，$R=60\ \Omega$ \quad 1A',
    r'With the same voltage, doubling the current requires halving the equivalent resistance to 30 $\Omega$ \quad 1M\\$\dfrac{1}{30}=\dfrac{1}{60}+\dfrac{1}{R}$, $R=60\ \Omega$ \quad 1A'))

# S14
rmax = par(50, 25)
Q.append(s(2, 2, 2,
    r'一個變阻器的電阻可由 0 調節至 50 $\Omega$，它與一個 25 $\Omega$ 電阻器並聯。求這個組合的等效電阻的最大值及最小值。',
    r'A rheostat whose resistance can be adjusted from 0 to 50 $\Omega$ is connected in parallel with a 25 $\Omega$ resistor. Find the maximum and minimum equivalent resistance of this combination.',
    r'最大（變阻器 50 $\Omega$）：$\dfrac{50\times25}{75}=%s\ \Omega$ \quad 1A\\最小（變阻器 0，25 $\Omega$ 被短路）：0 \quad 1A' % sf(rmax, 3),
    r'Maximum (rheostat 50 $\Omega$): $\dfrac{50\times25}{75}=%s\ \Omega$ \quad 1A\\Minimum (rheostat 0, the 25 $\Omega$ is shorted): 0 \quad 1A' % sf(rmax, 3)))

# S15
Rt = 3 + par(6, 6); I = 6 / Rt
Q.append(s(2, 3, 3,
    r'兩個相同的燈泡並聯後再與一個 3.0 $\Omega$ 電阻器串聯，接到一個 6.0 V 電池，%s。每個燈泡可視為 6.0 $\Omega$ 的電阻器。求流經每個燈泡的電流。' % NB[0],
    r'Two identical lamps are connected in parallel, and then in series with a 3.0 $\Omega$ resistor, to a 6.0 V battery; %s. Each lamp can be regarded as a 6.0 $\Omega$ resistor. Find the current through each lamp.' % NB[1],
    r'$R=3.0+\dfrac{6.0}{2}=6.0\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{6.0}=1.0$ A \quad 1A\\每個燈泡：$\dfrac{1.0}{2}=0.50$ A \quad 1A',
    r'$R=3.0+\dfrac{6.0}{2}=6.0\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{6.0}=1.0$ A \quad 1A\\Each lamp: $\dfrac{1.0}{2}=0.50$ A \quad 1A'))

# S16
r = 2 + par(3, 4 + 2); close(r, 4)
Q.append(s(2, 2, 3,
    r'X、Y 之間的網絡由以下部分組成：一個 2.0 $\Omega$ 電阻器與一個並聯組合串聯；並聯組合的一條支路是 3.0 $\Omega$ 電阻器，另一條支路是 4.0 $\Omega$ 與 2.0 $\Omega$ 電阻器串聯。求 X、Y 之間的等效電阻。',
    r'The network between X and Y consists of a 2.0 $\Omega$ resistor in series with a parallel combination. One branch of the combination is a 3.0 $\Omega$ resistor and the other branch is a 4.0 $\Omega$ resistor in series with a 2.0 $\Omega$ resistor. Find the equivalent resistance between X and Y.',
    r'並聯組合：$\dfrac{3.0\times6.0}{3.0+6.0}=2.0\ \Omega$ \quad 1M\\$R=2.0+2.0=4.0\ \Omega$ \quad 1A',
    r'Parallel combination: $\dfrac{3.0\times6.0}{3.0+6.0}=2.0\ \Omega$ \quad 1M\\$R=2.0+2.0=4.0\ \Omega$ \quad 1A'))

# S17 難
Rx = 12 - 4; close(par(Rx + 4, 12), 6)
Q.append(s(3, 3, 3,
    r'一個電阻器 $R$ 與一個 4.0 $\Omega$ 電阻器串聯，這個組合再與一個 12 $\Omega$ 電阻器並聯，總等效電阻為 6.0 $\Omega$。求 $R$。',
    r'A resistor $R$ is connected in series with a 4.0 $\Omega$ resistor, and this combination is connected in parallel with a 12 $\Omega$ resistor. The total equivalent resistance is 6.0 $\Omega$. Find $R$.',
    r'$\dfrac{1}{6.0}=\dfrac{1}{R+4.0}+\dfrac{1}{12}$ \quad 1M\\$R+4.0=12\ \Omega$ \quad 1M\\$R=8.0\ \Omega$ \quad 1A',
    r'$\dfrac{1}{6.0}=\dfrac{1}{R+4.0}+\dfrac{1}{12}$ \quad 1M\\$R+4.0=12\ \Omega$ \quad 1M\\$R=8.0\ \Omega$ \quad 1A'))

# S18 難
combos = {'2+3∥6': 2 + par(3, 6), '3+2∥6': 3 + par(2, 6), '6+2∥3': 6 + par(2, 3), '(2+3)∥6': par(5, 6), '(2+6)∥3': par(8, 3), '(3+6)∥2': par(9, 2)}
assert [k for k, v in combos.items() if abs(v - 4) < 1e-9] == ['2+3∥6']
Q.append(s(3, 3, 3,
    r'有三個電阻器，電阻分別為 2.0 $\Omega$、3.0 $\Omega$ 和 6.0 $\Omega$。三個都要用上，怎樣連接才可得到 4.0 $\Omega$ 的等效電阻？以計算支持你的答案。',
    r'There are three resistors of resistances 2.0 $\Omega$, 3.0 $\Omega$ and 6.0 $\Omega$. All three must be used. How should they be connected to give an equivalent resistance of 4.0 $\Omega$? Support your answer with a calculation.',
    r'把 3.0 $\Omega$ 與 6.0 $\Omega$ 並聯，再與 2.0 $\Omega$ 串聯 \quad 1\\並聯部分 $=\dfrac{3.0\times6.0}{9.0}=2.0\ \Omega$ \quad 1M\\$R=2.0+2.0=4.0\ \Omega$ \quad 1A',
    r'Connect 3.0 $\Omega$ and 6.0 $\Omega$ in parallel, then in series with 2.0 $\Omega$ \quad 1\\Parallel part $=\dfrac{3.0\times6.0}{9.0}=2.0\ \Omega$ \quad 1M\\$R=2.0+2.0=4.0\ \Omega$ \quad 1A'))

# S19 難
Q.append(s(3, 3, 3,
    r'四個相同的電阻器串聯後接到一個電池，%s，流經電池的電流為 $I$。若把它們改為兩兩串聯成兩組，再把兩組並聯，接到同一電池，流經電池的電流變為多少（以 $I$ 表示）？' % NB[0],
    r'Four identical resistors are connected in series to a battery; %s. The current through the battery is $I$. If they are rearranged into two pairs in series, with the two pairs connected in parallel, and connected to the same battery, what does the current through the battery become (in terms of $I$)?' % NB[1],
    r'原本 $R_\text{總}=4R$，$I=\dfrac{V}{4R}$ \quad 1M\\新接法：$\dfrac{2R}{2}=R$ \quad 1M\\新電流 $=\dfrac{V}{R}=4I$ \quad 1A',
    r'Originally $R_\text{total}=4R$, $I=\dfrac{V}{4R}$ \quad 1M\\New arrangement: $\dfrac{2R}{2}=R$ \quad 1M\\New current $=\dfrac{V}{R}=4I$ \quad 1A'))

# S20 難
k = (4.25 + math.sqrt(4.25 ** 2 - 4)) / 2; close(k, 4); close((k + 1) ** 2 / k, 6.25)
Q.append(s(3, 3, 4,
    r'兩個電阻器 $R_1$ 和 $R_2$（$R_1>R_2$）串聯時的等效電阻是它們並聯時的等效電阻的 6.25 倍。求 $R_1:R_2$。',
    r'The equivalent resistance of two resistors $R_1$ and $R_2$ ($R_1>R_2$) in series is 6.25 times their equivalent resistance in parallel. Find $R_1:R_2$.',
    r'$\dfrac{R_1+R_2}{R_1R_2/(R_1+R_2)}=\dfrac{(R_1+R_2)^2}{R_1R_2}=6.25$ \quad 1M\\設 $R_1=kR_2$：$(k+1)^2=6.25k$，$k^2-4.25k+1=0$ \quad 1M\\$k=4$（另一根 0.25 不合，因 $R_1>R_2$），$R_1:R_2=4:1$ \quad 1A',
    r'$\dfrac{R_1+R_2}{R_1R_2/(R_1+R_2)}=\dfrac{(R_1+R_2)^2}{R_1R_2}=6.25$ \quad 1M\\Let $R_1=kR_2$: $(k+1)^2=6.25k$, $k^2-4.25k+1=0$ \quad 1M\\$k=4$ (the other root 0.25 is rejected since $R_1>R_2$), $R_1:R_2=4:1$ \quad 1A'))


# =====================================================================
# 自我檢查
# =====================================================================
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    for q in Q:
        if q['kind'] == 'MC':
            for key in ('opts', 'opts_zh', 'opts_en'):
                if key in q:
                    assert len(set(q[key])) == 4, q[key]
        if q['kind'] == 'SQ':
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8 and 2 <= len(q['parts']) <= 4, q['zh']
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        txt = q['zh'] + q['en']
        assert '上題' not in txt
    dif = Counter(q['diff'] for q in Q)
    assert abs(dif[1] - 30) <= 3 and abs(dif[2] - 50) <= 4 and abs(dif[3] - 20) <= 3, dif
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 3, ans
    return kinds, dif, ans


_RES = _selfcheck()
if __name__ == '__main__':
    print(_RES)
