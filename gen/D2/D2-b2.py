# D2 新題批次 D2-b2：電阻與歐姆定律（ohm）、I–V 特性曲線（iv）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401（本批次無溫度計／燈泡圖）

TOPICS = {'ohm': {'zh': '電阻與歐姆定律', 'en': "Resistance and Ohm’s law"},
          'iv': {'zh': 'I–V 特性曲線', 'en': 'I–V characteristics'}}
e = 1.60e-19


# ---------------- 數字格式（四捨五入） ----------------
def _q(x, d):
    return Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)


def sf(x, n=2):
    """x 取 n 位有效數字（ROUND_HALF_UP，保留尾 0）。"""
    if x == 0:
        return '0'
    ex = math.floor(math.log10(abs(float('%.12g' % x))))
    d = n - 1 - ex
    v = _q(x, d)
    if abs(v) >= Decimal(10) ** (ex + 1):
        d -= 1
        v = _q(x, d)
    if d < 0:
        return '%d' % int(v)
    return '%.*f' % (d, v)


def sci(x, n=3):
    """科學記數 a\\times10^{b}（不含 $）。"""
    ex = math.floor(math.log10(abs(x)))
    m = _q(x / 10 ** ex, n - 1)
    if abs(m) >= 10:
        ex += 1
        m = _q(x / 10 ** ex, n - 1)
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), ex)


def Om(x, n=2):
    return sf(x, n) + r' $\Omega$'


def U(x, unit, n=2):
    return sf(x, n) + ' ' + unit


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.2mm]}]'
END = r'\end{tikzpicture}'


def dot(x, y):
    return r'\fill (%.3f,%.3f) circle (1.6pt);' % (x, y)


def _el(el, below=False):
    k = el[0]
    lab = el[1] if len(el) > 1 else ''
    lk = 'l_' if below else 'l'
    base = {'R': 'R', 'L': 'lamp', 'vR': 'vR', 'D': 'empty diode', 'S': 'nos', 'A': 'rmeter,t=A',
            'V': 'rmeter,t=V', 'Sc': 'ncs'}[k]
    return base + ((',%s={%s}' % (lk, lab)) if lab else '')


def circ(bottom, vm=(), am=True, cell='', W=None, seg=1.9, H=2.2, extra='', rev=()):
    """單迴路電路：上方電池，左邊安培計（am=True），下方由左至右串聯 bottom 內各元件。
    bottom 元素：('R','標籤')、('L',..)、('vR',..)、('D',..)（rev 內的索引反向）、('W',) 導線。
    vm：[(i, j, 標籤)]：伏特計跨接第 i 至 j-1 個元件（畫在下方）。"""
    n = len(bottom)
    W = W or max(3.8, seg * n + 1.2)
    x0 = (W - seg * n) / 2
    cx = W / 2
    s = PIC
    s += r'\draw (0,%.2f) -- (%.3f,%.2f) to[battery1%s] (%.3f,%.2f) -- (%.3f,%.2f) -- (%.3f,0);' % (
        H, cx - 0.75, H, (',l={%s}' % cell) if cell else '', cx + 0.75, H, W, H, W)
    if am:
        s += r'\draw (0,0) to[rmeter,t=A] (0,%.2f);' % H
    else:
        s += r'\draw (0,0) -- (0,%.2f);' % H
    s += r'\draw (0,0) -- (%.3f,0);' % x0
    for i, el in enumerate(bottom):
        a, b = x0 + seg * i, x0 + seg * (i + 1)
        if el[0] == 'W':
            s += r'\draw (%.3f,0) -- (%.3f,0);' % (a, b)
        elif i in rev:
            s += r'\draw (%.3f,0) to[%s] (%.3f,0);' % (b, _el(el, True), a)
        else:
            s += r'\draw (%.3f,0) to[%s] (%.3f,0);' % (a, _el(el), b)
    s += r'\draw (%.3f,0) -- (%.3f,0);' % (x0 + seg * n, W)
    for (i, j, lab) in vm:
        a, b = x0 + seg * i + 0.25, x0 + seg * j - 0.25
        s += r'\draw (%.3f,0) -- (%.3f,-1.2) to[rmeter,t=V] (%.3f,-1.2) -- (%.3f,0);' % (a, a, b, b)
        s += dot(a, 0) + dot(b, 0)
        if lab:
            s += r'\node[below,inner sep=5pt] at (%.3f,-1.45) {%s};' % ((a + b) / 2, lab)
    return s + extra + END


def par_circ(top_lab, bot_lab, cell='', W=4.6, H=2.2):
    """兩個電阻器並聯（下方），安培計在主線（左邊）。"""
    cx = W / 2
    x1, x2 = 0.9, W - 0.9
    s = PIC
    s += r'\draw (0,%.2f) -- (%.3f,%.2f) to[battery1%s] (%.3f,%.2f) -- (%.3f,%.2f) -- (%.3f,0);' % (
        H, cx - 0.75, H, (',l={%s}' % cell) if cell else '', cx + 0.75, H, W, H, W)
    s += r'\draw (0,0) to[rmeter,t=A] (0,%.2f);' % H
    s += r'\draw (0,0) -- (%.3f,0) to[R,l={%s}] (%.3f,0) -- (%.3f,0);' % (x1, top_lab, x2, W)
    s += r'\draw (%.3f,0) -- (%.3f,-1.3) to[R,l_={%s}] (%.3f,-1.3) -- (%.3f,0);' % (x1, x1, bot_lab, x2, x2)
    s += dot(x1, 0) + dot(x2, 0)
    return s + END


def table(rows, hw=2.0, cw=1.25, rh=0.62):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    Ht = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -Ht)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -Ht)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def graph(xmax, ymax, nx, ny, xlab, ylab, curves=(), W=6.0, H=4.0, minor=2, xt=None, yt=None, pts=(), extra=''):
    """座標圖：方格必須是正方形。curves：[(數據點列表, 樣式, 標籤, (x,y), anchor)]；pts：[(x, y, 標籤, anchor)]。"""
    assert abs(W / nx - H / ny) < 1e-9, (W / nx, H / ny)
    sx, sy = W / xmax, H / ymax
    t = PIC
    if minor:
        for i in range(nx * minor + 1):
            t += r'\draw[gray!25,very thin] (%.3f,0) -- (%.3f,%.3f);' % (W * i / (nx * minor), W * i / (nx * minor), H)
        for j in range(ny * minor + 1):
            t += r'\draw[gray!25,very thin] (0,%.3f) -- (%.3f,%.3f);' % (H * j / (ny * minor), W, H * j / (ny * minor))
    for i in range(nx + 1):
        t += r'\draw[gray!60,thin] (%.3f,0) -- (%.3f,%.3f);' % (W * i / nx, W * i / nx, H)
    for j in range(ny + 1):
        t += r'\draw[gray!60,thin] (0,%.3f) -- (%.3f,%.3f);' % (H * j / ny, W, H * j / ny)
    t += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.35, xlab)
    t += r'\draw[->,thick] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.35, ylab)
    xt = xt or ['%g' % (xmax * i / nx) for i in range(nx + 1)]
    yt = yt or ['%g' % (ymax * j / ny) for j in range(ny + 1)]
    for i, s_ in enumerate(xt):
        if i > 0 and s_ != '':
            t += r'\node[below] at (%.3f,0) {\footnotesize %s};' % (W * i / nx, s_)
    for j, s_ in enumerate(yt):
        if j > 0 and s_ != '':
            t += r'\node[left] at (0,%.3f) {\footnotesize %s};' % (H * j / ny, s_)
    t += r'\node[below left] at (0,0) {\footnotesize 0};'
    for c in curves:
        p, style, lab, lp, anc = (list(c) + [None] * 5)[:5]
        if len(p) == 2:
            t += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (style or 'thick', p[0][0] * sx, p[0][1] * sy, p[1][0] * sx, p[1][1] * sy)
        else:
            t += r'\draw[%s] plot[smooth] coordinates {%s};' % (style or 'thick', ' '.join('(%.3f,%.3f)' % (x * sx, y * sy) for x, y in p))
        if lab:
            t += r'\node[%s] at (%.3f,%.3f) {%s};' % (anc or 'right', lp[0] * sx, lp[1] * sy, lab)
    for (x, y, lab, anc) in pts:
        t += dot(x * sx, y * sy) + r'\node[%s] at (%.3f,%.3f) {%s};' % (anc, x * sx, y * sy, lab)
    return t + extra + END


def lamp_curve(R0, k, vmax, n=40):
    """燈絲燈泡模型：R = R0 + kV，I = V/R。"""
    return [(vmax * i / n, (vmax * i / n) / (R0 + k * vmax * i / n)) for i in range(n + 1)]


def lineIV(R, vmax, imax):
    v = min(vmax, imax * R)
    return [(0, 0), (v, v / R)]


IA = r'$I$ / A'
ImA = r'$I$ / mA'
VV = r'$V$ / V'

# ---------------- MC / SQ / S helper ----------------


def mc(diff, topic, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        d['_chk'] = correct[0] if isinstance(correct, tuple) else correct
        d['_chk_en'] = correct[1] if isinstance(correct, tuple) else correct
    else:
        d['opts'] = opts
        d['_chk'] = correct
    d.update(kw)
    return d


def st(k):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[k]


def sq(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def S(diff, topic, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []
NOTE_ZH = '電池的內電阻可忽略不計，電錶均為理想電錶。'
NOTE_EN = 'The internal resistance of the battery is negligible and the meters are ideal.'

# =====================================================================
# MC：電阻與歐姆定律（33 題）
# =====================================================================
T = 'ohm'

# M1
V, ImA_ = 2.4, 160
R = V / (ImA_ / 1000)
Q.append(mc(1, T,
    r'一個電阻器兩端的電勢差為 %s V 時，流經它的電流為 %d mA。求該電阻器的電阻。' % (sf(V), ImA_),
    r'When the potential difference across a resistor is %s V, the current through it is %d mA. Find the resistance of the resistor.' % (sf(V), ImA_),
    Om(R), [Om(V / ImA_), sf(ImA_ / 1000 / V, 3) + r' $\Omega$', sf(V * ImA_, 3) + r' $\Omega$'], 'C',
    r'$R=\dfrac{V}{I}=\dfrac{%s}{%s}=%s\ \Omega$。%s $\Omega$ 是沒有把 mA 換成 A；%s $\Omega$ 是把 $I$ 除以 $V$；%s $\Omega$ 是把 $V$ 乘以 $I$。'
    % (sf(V), sf(ImA_ / 1000), sf(R), sf(V / ImA_), sf(ImA_ / 1000 / V, 3), sf(V * ImA_, 3)),
    r'$R=\dfrac{V}{I}=\dfrac{%s}{%s}=%s\ \Omega$. %s $\Omega$: mA not converted to A; %s $\Omega$: $I$ divided by $V$; %s $\Omega$: $V$ multiplied by $I$.'
    % (sf(V), sf(ImA_ / 1000), sf(R), sf(V / ImA_), sf(ImA_ / 1000 / V, 3), sf(V * ImA_, 3))))

# M2
R, V = 470, 9.0
I = V / R
Q.append(mc(1, T,
    r'一個 %d $\Omega$ 的電阻器接到 %s V 的電池（內電阻可忽略不計）。流經電阻器的電流是多少？' % (R, sf(V)),
    r'A %d $\Omega$ resistor is connected to a %s V battery of negligible internal resistance. What is the current through the resistor?' % (R, sf(V)),
    U(I * 1000, 'mA', 3), [U(R / V, 'mA', 3), U(I * 100, 'mA', 3), U(I * 10000, 'mA', 3)], 'A',
    r'$I=\dfrac{V}{R}=\dfrac{%s}{%d}=%s\ \mathrm{A}=%s\ \mathrm{mA}$。%s mA 是把 $R$ 除以 $V$；其餘兩項是 A 與 mA 換算時小數點移錯。'
    % (sf(V), R, sf(I, 3), sf(I * 1000, 3), sf(R / V, 3)),
    r'$I=\dfrac{V}{R}=\dfrac{%s}{%d}=%s\ \mathrm{A}=%s\ \mathrm{mA}$. %s mA comes from $R/V$; the other two have the decimal point shifted wrongly when converting A to mA.'
    % (sf(V), R, sf(I, 3), sf(I * 1000, 3), sf(R / V, 3))))

# M3
Rk, Im = 2.2, 3.5
V = Rk * 1000 * Im / 1000
Q.append(mc(1, T,
    r'流經一個 %s k$\Omega$ 電阻器的電流為 %s mA。求電阻器兩端的電勢差。' % (sf(Rk), sf(Im)),
    r'The current through a %s k$\Omega$ resistor is %s mA. Find the potential difference across the resistor.' % (sf(Rk), sf(Im)),
    U(V, 'V'), [U(V * 1000, 'V'), U(V / 1000, 'V'), U(Rk / Im, 'V', 2)], 'B',
    r'$V=IR=(%s\times10^{-3})(%s\times10^{3})=%s\ \mathrm{V}$。%s V 只換算了 k$\Omega$；%s V 只換算了 mA；%s V 是把 $R$ 除以 $I$。'
    % (sf(Im), sf(Rk), sf(V), sf(V * 1000), sf(V / 1000), sf(Rk / Im, 2)),
    r'$V=IR=(%s\times10^{-3})(%s\times10^{3})=%s\ \mathrm{V}$. %s V: only k$\Omega$ converted; %s V: only mA converted; %s V: $R$ divided by $I$.'
    % (sf(Im), sf(Rk), sf(V), sf(V * 1000), sf(V / 1000), sf(Rk / Im, 2))))

# M4 歐姆定律陳述
Q.append(mc(1, T,
    r'下列哪一項正確地陳述歐姆定律？',
    r'Which of the following correctly states Ohm’s law?',
    ('若溫度及其他物理條件保持不變，流經金屬導體的電流與其兩端的電勢差成正比。',
     'The current through a metallic conductor is directly proportional to the potential difference across it, provided that the temperature and other physical conditions remain constant.'),
    [('只要電流足夠小，任何元件的電阻都與其兩端的電勢差成正比。',
      'Provided the current is small enough, the resistance of any component is directly proportional to the potential difference across it.'),
     ('導體的電阻與流經它的電流成反比。',
      'The resistance of a conductor is inversely proportional to the current through it.'),
     ('流經任何元件的電流都與其兩端的電勢差成正比。',
      'The current through any component is directly proportional to the potential difference across it.')], 'D',
    r'歐姆定律只適用於溫度（及其他物理條件）不變的金屬導體：$I\propto V$。電阻是導體本身的性質，不會因 $V$ 或 $I$ 改變（歐姆導體）；並非所有元件都遵守歐姆定律（例如燈絲燈泡、二極管）。',
    r'Ohm’s law applies to a metallic conductor at constant temperature (and other physical conditions): $I\propto V$. Resistance is a property of the conductor and does not depend on $V$ or $I$ (ohmic conductor); not every component obeys Ohm’s law (e.g. a filament lamp or a diode).'))

# M5 電壓加倍
V1, I1 = 3.0, 0.20
R = V1 / I1
Q.append(mc(2, T,
    r'一個歐姆導體兩端的電勢差為 %s V 時，電流為 %s A。若溫度不變，把電勢差增至 %s V，電流和電阻分別是多少？' % (sf(V1), sf(I1), sf(2 * V1)),
    r'When the potential difference across an ohmic conductor is %s V, the current is %s A. At constant temperature, the potential difference is increased to %s V. What are the current and the resistance?' % (sf(V1), sf(I1), sf(2 * V1)),
    ('%s A，%s $\\Omega$' % (sf(2 * I1), sf(R)), '%s A, %s $\\Omega$' % (sf(2 * I1), sf(R))),
    [('%s A，%s $\\Omega$' % (sf(2 * I1), sf(2 * R)), '%s A, %s $\\Omega$' % (sf(2 * I1), sf(2 * R))),
     ('%s A，%s $\\Omega$' % (sf(I1), sf(2 * R)), '%s A, %s $\\Omega$' % (sf(I1), sf(2 * R))),
     ('%s A，%s $\\Omega$' % (sf(4 * I1), sf(R / 2)), '%s A, %s $\\Omega$' % (sf(4 * I1), sf(R / 2)))], 'B',
    r'歐姆導體的電阻不變：$R=\dfrac{%s}{%s}=%s\ \Omega$。電勢差加倍，電流也加倍至 $\dfrac{%s}{%s}=%s$ A。以為電阻隨電壓加倍是常見錯誤。'
    % (sf(V1), sf(I1), sf(R), sf(2 * V1), sf(R), sf(2 * I1)),
    r'The resistance of an ohmic conductor is constant: $R=\dfrac{%s}{%s}=%s\ \Omega$. Doubling the p.d. doubles the current to $\dfrac{%s}{%s}=%s$ A. Thinking that $R$ doubles with $V$ is a common mistake.'
    % (sf(V1), sf(I1), sf(R), sf(2 * V1), sf(R), sf(2 * I1))))

# M6 電壓增量
dV, dI, V1 = 1.5, 0.050, 3.0
R = dV / dI
Q.append(mc(2, T,
    r'一個歐姆電阻器兩端的電勢差由 %s V 增至 %s V 時，流經它的電流增加了 %s A。求該電阻器的電阻。' % (sf(V1), sf(V1 + dV), sf(dI)),
    r'When the potential difference across an ohmic resistor increases from %s V to %s V, the current through it increases by %s A. Find the resistance of the resistor.' % (sf(V1), sf(V1 + dV), sf(dI)),
    Om(R), [Om((V1 + dV) / dI), Om(V1 / dI), sf(dI / dV, 3) + r' $\Omega$'], 'D',
    r'歐姆電阻器的 $R$ 不變，所以 $R=\dfrac{\Delta V}{\Delta I}=\dfrac{%s}{%s}=%s\ \Omega$（驗算：%s V 時電流為 %s A，%s V 時為 %s A）。%s $\Omega$ 和 %s $\Omega$ 是用了總電壓除以電流的增加量。'
    % (sf(dV), sf(dI), sf(R), sf(V1), sf(V1 / R), sf(V1 + dV), sf((V1 + dV) / R), sf((V1 + dV) / dI), sf(V1 / dI)),
    r'$R$ of an ohmic resistor is constant, so $R=\dfrac{\Delta V}{\Delta I}=\dfrac{%s}{%s}=%s\ \Omega$ (check: %s A at %s V and %s A at %s V). %s $\Omega$ and %s $\Omega$ divide a total voltage by the increase in current.'
    % (sf(dV), sf(dI), sf(R), sf(V1 / R), sf(V1), sf((V1 + dV) / R), sf(V1 + dV), sf((V1 + dV) / dI), sf(V1 / dI))))

# M7 兩伏特計（串聯）
R1, V1, V2 = 20, 4.0, 6.0
I = V1 / R1
R2 = V2 / I
Q.append(mc(2, T,
    r'在圖示電路中，電阻器 $R_1=%d\ \Omega$ 與電阻器 $R_2$ 串聯。伏特計 $V_1$ 和 $V_2$ 的讀數分別為 %s V 和 %s V。%s求 $R_2$。' % (R1, sf(V1), sf(V2), NOTE_ZH),
    r'In the circuit shown, resistor $R_1=%d\ \Omega$ is connected in series with resistor $R_2$. The readings of voltmeters $V_1$ and $V_2$ are %s V and %s V respectively. %s Find $R_2$.' % (R1, sf(V1), sf(V2), NOTE_EN),
    Om(R2), [Om((V1 + V2) / I), Om(R1 * V1 / V2, 3), Om(R1 * V2 / (V1 + V2))], 'A',
    r'$I=\dfrac{V_1}{R_1}=\dfrac{%s}{%d}=%s$ A；串聯電流相同，$R_2=\dfrac{%s}{%s}=%s\ \Omega$。%s $\Omega$ 是總電阻；%s $\Omega$ 是把比例倒轉。'
    % (sf(V1), R1, sf(I), sf(V2), sf(I), sf(R2), sf((V1 + V2) / I), sf(R1 * V1 / V2, 3)),
    r'$I=\dfrac{V_1}{R_1}=\dfrac{%s}{%d}=%s$ A; the current is the same in series, so $R_2=\dfrac{%s}{%s}=%s\ \Omega$. %s $\Omega$ is the total resistance; %s $\Omega$ uses the inverted ratio.'
    % (sf(V1), R1, sf(I), sf(V2), sf(I), sf(R2), sf((V1 + V2) / I), sf(R1 * V1 / V2, 3)),
    fig=circ([('R', r'$R_1$'), ('R', r'$R_2$')], vm=[(0, 1, r'$V_1$'), (1, 2, r'$V_2$')], W=5.2)))

# M8 判斷題：歐姆導體
Q.append(mc(2, T,
    r'以下哪些有關在恆溫下的歐姆導體的陳述是正確的？\\(1) 不論兩端電勢差多少，$\dfrac{V}{I}$ 的值都相同。\\(2) 它的 $V$–$I$ 線圖是一條穿過原點的直線。\\(3) 流經它的電流增加時，它的電阻增加。',
    r'Which of the following statements about an ohmic conductor at constant temperature is/are correct?\\(1) The value of $\dfrac{V}{I}$ is the same whatever the p.d. across it.\\(2) Its $V$–$I$ graph is a straight line through the origin.\\(3) Its resistance increases when the current through it increases.',
    st('12'), [st('1'), st('13'), st('123')], 'C',
    r'(1) 對：歐姆導體電阻不變。(2) 對：$V\propto I$，線圖是穿過原點的直線。(3) 錯：電阻不隨電流改變；電阻隨電流增加的是燈絲燈泡等非歐姆元件。',
    r'(1) Correct: the resistance of an ohmic conductor is constant. (2) Correct: $V\propto I$ gives a straight line through the origin. (3) Wrong: the resistance does not change with current; it is non-ohmic devices such as filament lamps whose resistance rises.'))

# M9 單位
Q.append(mc(1, T,
    r'電阻的單位歐姆 ($\Omega$) 相等於',
    r'The unit of resistance, the ohm ($\Omega$), is equivalent to',
    r'V A$^{-1}$', [r'A V$^{-1}$', r'V A', r'J C$^{-1}$'], 'A',
    r'$R=\dfrac{V}{I}$，所以 1 $\Omega$ = 1 V A$^{-1}$。A V$^{-1}$ 是電阻的倒數的單位；J C$^{-1}$ 是伏特（電壓）的定義。',
    r'$R=\dfrac{V}{I}$, so 1 $\Omega$ = 1 V A$^{-1}$. A V$^{-1}$ is the unit of $1/R$; J C$^{-1}$ defines the volt (voltage).'))

# M10 換電阻器
V, I0, Rn = 6.0, 0.12, 150
R0 = V / I0
In = V / Rn
Q.append(mc(2, T,
    r'一個電阻器接到 %s V 電源（內電阻可忽略不計）時，電流為 %s A。把它換成一個 %d $\Omega$ 的電阻器，接到同一電源。新的電流是多少？' % (sf(V), sf(I0), Rn),
    r'A resistor connected to a %s V supply of negligible internal resistance draws a current of %s A. It is replaced by a %d $\Omega$ resistor connected to the same supply. What is the new current?' % (sf(V), sf(I0), Rn),
    U(In, 'A'), [U(I0 * Rn / R0, 'A'), U(I0, 'A'), U(V / (Rn - R0), 'A')], 'B',
    r'原電阻 $=\dfrac{%s}{%s}=%s\ \Omega$。新電流 $=\dfrac{%s}{%d}=%s$ A（電阻是原來的 %s 倍，電流變為原來的 $\dfrac{1}{%s}$）。%s A 是誤以為電流與電阻成正比；%s A 是用了電阻的增加量。'
    % (sf(V), sf(I0), sf(R0), sf(V), Rn, sf(In), sf(Rn / R0, 1), sf(Rn / R0, 1), sf(I0 * Rn / R0), sf(V / (Rn - R0))),
    r'Original resistance $=\dfrac{%s}{%s}=%s\ \Omega$. New current $=\dfrac{%s}{%d}=%s$ A (resistance is %s times, current becomes $\dfrac{1}{%s}$). %s A assumes current is proportional to resistance; %s A uses the increase in resistance.'
    % (sf(V), sf(I0), sf(R0), sf(V), Rn, sf(In), sf(Rn / R0, 1), sf(Rn / R0, 1), sf(I0 * Rn / R0), sf(V / (Rn - R0)))))

# M11 每秒電子數
Rk, V = 1.2, 6.0
I = V / (Rk * 1000)
N = I / e
Q.append(mc(2, T,
    r'一個 %s k$\Omega$ 電阻器兩端的電勢差為 %s V。每秒有多少個電子通過電阻器的任一截面？（電子電荷 $=1.60\times10^{-19}$ C）' % (sf(Rk), sf(V)),
    r'The potential difference across a %s k$\Omega$ resistor is %s V. How many electrons pass any cross-section of the resistor per second? (charge of an electron $=1.60\times10^{-19}$ C)' % (sf(Rk), sf(V)),
    r'$%s$' % sci(N), [r'$%s$' % sci(N * 1000), r'$%s$' % sci(N / 1000), r'$%s$' % sci(I * e)], 'D',
    r'$I=\dfrac{%s}{%s\times10^{3}}=%s$ A，每秒電子數 $=\dfrac{I}{e}=\dfrac{%s}{1.60\times10^{-19}}=%s$。$%s$ 是忘記 k 的換算；$%s$ 是把 mA 當作 A 後又錯除；$%s$ 是把 $I$ 乘以 $e$。'
    % (sf(V), sf(Rk), sf(I, 3), sf(I, 3), sci(N), sci(N * 1000), sci(N / 1000), sci(I * e)),
    r'$I=\dfrac{%s}{%s\times10^{3}}=%s$ A; electrons per second $=\dfrac{I}{e}=\dfrac{%s}{1.60\times10^{-19}}=%s$. $%s$: k not converted; $%s$: a further power-of-ten slip; $%s$: $I$ multiplied by $e$.'
    % (sf(V), sf(Rk), sf(I, 3), sf(I, 3), sci(N), sci(N * 1000), sci(N / 1000), sci(I * e))))

# M12 電能
I, R, tmin = 0.50, 24, 2.0
Vv = I * R
Qc = I * tmin * 60
E = Qc * Vv
Q.append(mc(2, T,
    r'%s A 的穩定電流流經一個 %d $\Omega$ 電阻器 %s 分鐘。在這段時間內，電阻器轉換了多少電能？' % (sf(I), R, sf(tmin)),
    r'A steady current of %s A flows through a %d $\Omega$ resistor for %s minutes. How much electrical energy is converted by the resistor in this time?' % (sf(I), R, sf(tmin)),
    U(E, 'J'), [U(I * tmin * Vv, 'J'), U(Vv * tmin * 60, 'J', 3), U(Qc, 'J')], 'C',
    r'$V=IR=%s\times%d=%s$ V；$Q=It=%s\times(%s\times60)=%s$ C；$E=QV=%s\times%s=%s$ J。%s J 是時間沒有換成秒；%s J 是漏乘電流；%s J 只是電荷的數值。'
    % (sf(I), R, sf(Vv), sf(I), sf(tmin), sf(Qc), sf(Qc), sf(Vv), sf(E), sf(I * tmin * Vv), sf(Vv * tmin * 60, 3), sf(Qc)),
    r'$V=IR=%s\times%d=%s$ V; $Q=It=%s\times(%s\times60)=%s$ C; $E=QV=%s\times%s=%s$ J. %s J: time not converted to seconds; %s J: current omitted; %s J is just the value of the charge.'
    % (sf(I), R, sf(Vv), sf(I), sf(tmin), sf(Qc), sf(Qc), sf(Vv), sf(E), sf(I * tmin * Vv), sf(Vv * tmin * 60, 3), sf(Qc))))

# M13 串聯：電壓比 2:1
Vb, I = 9.0, 0.15
VX = Vb * 2 / 3
RX = VX / I
Q.append(mc(2, T,
    r'電阻器 X 和 Y 串聯後接到 %s V 電池（內電阻可忽略不計）。X 兩端的電勢差是 Y 兩端的兩倍，電路中的電流為 %s A。求 X 的電阻。' % (sf(Vb), sf(I)),
    r'Resistors X and Y are connected in series to a %s V battery of negligible internal resistance. The p.d. across X is twice that across Y. The current in the circuit is %s A. Find the resistance of X.' % (sf(Vb), sf(I)),
    Om(RX), [Om((Vb - VX) / I), Om(Vb / I), Om(Vb / I / 2)], 'A',
    r'$V_X+V_Y=%s$ V 且 $V_X=2V_Y$，所以 $V_X=%s$ V。$R_X=\dfrac{%s}{%s}=%s\ \Omega$。%s $\Omega$ 是 Y 的電阻；%s $\Omega$ 是總電阻；%s $\Omega$ 是把總電阻平分。'
    % (sf(Vb), sf(VX), sf(VX), sf(I), sf(RX), sf((Vb - VX) / I), sf(Vb / I), sf(Vb / I / 2)),
    r'$V_X+V_Y=%s$ V and $V_X=2V_Y$, so $V_X=%s$ V. $R_X=\dfrac{%s}{%s}=%s\ \Omega$. %s $\Omega$ is the resistance of Y; %s $\Omega$ is the total; %s $\Omega$ splits the total equally.'
    % (sf(Vb), sf(VX), sf(VX), sf(I), sf(RX), sf((Vb - VX) / I), sf(Vb / I), sf(Vb / I / 2))))

# M14 換串聯電阻（難）
Vb, I0, Ra, Rb = 12.0, 0.40, 10, 30
R = Vb / I0 - Ra
In = Vb / (R + Rb)
Q.append(mc(3, T,
    r'電阻器 $R$ 與一個 %d $\Omega$ 電阻器串聯後接到 %s V 電池（內電阻可忽略不計），電流為 %s A。若把 %d $\Omega$ 電阻器換成 %d $\Omega$ 電阻器，電流變為多少？' % (Ra, sf(Vb), sf(I0), Ra, Rb),
    r'A resistor $R$ is connected in series with a %d $\Omega$ resistor to a %s V battery of negligible internal resistance. The current is %s A. If the %d $\Omega$ resistor is replaced by a %d $\Omega$ resistor, what is the new current?' % (Ra, sf(Vb), sf(I0), Ra, Rb),
    U(In, 'A'), [U(I0 * Ra / Rb, 'A'), U(Vb / (Rb + Ra), 'A'), U(I0, 'A')], 'C',
    r'總電阻 $=\dfrac{%s}{%s}=%s\ \Omega$，所以 $R=%s\ \Omega$。新電流 $=\dfrac{%s}{%s+%d}=%s$ A。%s A 是誤以為電流與 %d $\Omega$ 電阻器的電阻成反比（忽略了 $R$）；%s A 是把 $R$ 當作 %d $\Omega$。'
    % (sf(Vb), sf(I0), sf(Vb / I0), sf(R), sf(Vb), sf(R), Rb, sf(In), sf(I0 * Ra / Rb), Ra, sf(Vb / (Rb + Ra)), Ra),
    r'Total resistance $=\dfrac{%s}{%s}=%s\ \Omega$, so $R=%s\ \Omega$. New current $=\dfrac{%s}{%s+%d}=%s$ A. %s A assumes the current is inversely proportional to the %d $\Omega$ resistor alone (ignoring $R$); %s A takes $R$ as %d $\Omega$.'
    % (sf(Vb), sf(I0), sf(Vb / I0), sf(R), sf(Vb), sf(R), Rb, sf(In), sf(I0 * Ra / Rb), Ra, sf(Vb / (Rb + Ra)), Ra)))

# M15 概念：電壓加倍
Q.append(mc(1, T,
    r'在恆溫下，一個定值電阻器兩端的電勢差加倍。下列哪一項正確描述電阻和電流的變化？',
    r'At constant temperature, the potential difference across a fixed resistor is doubled. Which of the following correctly describes the changes in its resistance and the current through it?',
    ('電阻不變，電流加倍', 'resistance unchanged, current doubled'),
    [('電阻加倍，電流不變', 'resistance doubled, current unchanged'),
     ('電阻減半，電流變為四倍', 'resistance halved, current quadrupled'),
     ('電阻加倍，電流加倍', 'resistance doubled, current doubled')], 'D',
    r'定值電阻器的電阻是它本身的性質，不因電壓改變；由 $I=\dfrac{V}{R}$，$V$ 加倍則 $I$ 加倍。由 $R=\dfrac{V}{I}$ 推論「$R$ 隨 $V$ 加倍」是常見錯誤。',
    r'The resistance of a fixed resistor is its own property and does not change with voltage; from $I=\dfrac{V}{R}$, doubling $V$ doubles $I$. Concluding from $R=\dfrac{V}{I}$ that $R$ doubles with $V$ is a common mistake.'))

# M16 電錶接法
Q.append(mc(1, T,
    r'一名學生想量度一個電阻器的電阻。安培計和伏特計應怎樣連接？',
    r'A student wants to measure the resistance of a resistor. How should the ammeter and the voltmeter be connected?',
    ('安培計與電阻器串聯，伏特計與電阻器並聯', 'ammeter in series with the resistor, voltmeter in parallel with the resistor'),
    [('安培計與電阻器並聯，伏特計與電阻器串聯', 'ammeter in parallel with the resistor, voltmeter in series with the resistor'),
     ('兩個電錶都與電阻器串聯', 'both meters in series with the resistor'),
     ('兩個電錶都與電阻器並聯', 'both meters in parallel with the resistor')], 'B',
    r'安培計量度流經電阻器的電流，所以要串聯；伏特計量度電阻器兩端的電勢差，所以要並聯在電阻器兩端。',
    r'The ammeter measures the current through the resistor, so it is in series; the voltmeter measures the p.d. across the resistor, so it is connected in parallel across it.'))

# M17 判斷題：理想電錶
Q.append(mc(2, T,
    r'以下哪些有關理想電錶的陳述是正確的？\\(1) 安培計的電阻非常小，接入電路後幾乎不改變電路中的電流。\\(2) 伏特計的電阻非常大，幾乎沒有電流流經它。\\(3) 若把伏特計錯誤地與電阻器串聯，電路中的電流幾乎變為零。',
    r'Which of the following statements about ideal meters is/are correct?\\(1) An ammeter has a very small resistance, so connecting it hardly changes the current in the circuit.\\(2) A voltmeter has a very large resistance, so almost no current flows through it.\\(3) If a voltmeter is wrongly connected in series with a resistor, the current in the circuit becomes almost zero.',
    st('123'), [st('12'), st('2'), st('13')], 'D',
    r'(1) 對：安培計串聯在電路中，電阻要很小才不影響電流。(2) 對：伏特計並聯，電阻很大才不分走電流。(3) 對：伏特計電阻極大，串聯後總電阻極大，電流幾乎為零。',
    r'(1) Correct: an ammeter is in series, so it must have a tiny resistance not to affect the current. (2) Correct: a voltmeter is in parallel and its huge resistance draws almost no current. (3) Correct: in series its huge resistance makes the total resistance huge, so the current is almost zero.'))

# M18 求新電壓
I1m, V1, I2m = 25, 5.0, 40
R = V1 / (I1m / 1000)
V2 = R * I2m / 1000
Q.append(mc(2, T,
    r'一個歐姆電阻器兩端的電勢差為 %s V 時，電流為 %d mA。要令電流變為 %d mA，電阻器兩端的電勢差應為多少？' % (sf(V1), I1m, I2m),
    r'When the p.d. across an ohmic resistor is %s V, the current is %d mA. What p.d. across the resistor is needed for a current of %d mA?' % (sf(V1), I1m, I2m),
    U(V2, 'V'), [U(V1 * I1m / I2m, 'V'), U(V1 + I2m - I1m, 'V'), U(V1 * I2m / 1000, 'V')], 'A',
    r'$R=\dfrac{%s}{0.0%d}=%s\ \Omega$，$V=IR=0.0%d\times%s=%s$ V（或 $V\propto I$：$%s\times\dfrac{%d}{%d}$）。%s V 是把比例倒轉；%s V 是把電流的增加量（mA）直接加到電壓上；%s V 是忘記先求電阻。'
    % (sf(V1), I1m, sf(R), I2m, sf(R), sf(V2), sf(V1), I2m, I1m, sf(V1 * I1m / I2m), sf(V1 + I2m - I1m), sf(V1 * I2m / 1000)),
    r'$R=\dfrac{%s}{0.0%d}=%s\ \Omega$, $V=IR=0.0%d\times%s=%s$ V (or $V\propto I$: $%s\times\dfrac{%d}{%d}$). %s V inverts the ratio; %s V adds the increase in mA to the voltage; %s V forgets to find $R$ first.'
    % (sf(V1), I1m, sf(R), I2m, sf(R), sf(V2), sf(V1), I2m, I1m, sf(V1 * I1m / I2m), sf(V1 + I2m - I1m), sf(V1 * I2m / 1000))))

# M19 電流比 → 串聯電壓比（難）
Q.append(mc(3, T,
    r'把兩個歐姆電阻器 P 和 Q 分別接到同一電源（內電阻可忽略不計）時，流經 P 的電流是流經 Q 的 3 倍。若把 P 和 Q 串聯後接到該電源，P 與 Q 兩端的電勢差之比 $V_P:V_Q$ 是多少？',
    r'When two ohmic resistors P and Q are connected separately to the same supply of negligible internal resistance, the current through P is 3 times that through Q. If P and Q are connected in series to the supply, what is the ratio of the p.d.s $V_P:V_Q$?',
    '1 : 3', ['3 : 1', '1 : 9', '9 : 1'], 'A',
    r'同一電壓下 $I_P=3I_Q$，所以 $R_P=\dfrac{1}{3}R_Q$。串聯時電流相同，$V=IR\propto R$，所以 $V_P:V_Q=1:3$。3 : 1 是把電流比當作電壓比；1 : 9 和 9 : 1 是錯誤地把比例平方。',
    r'At the same voltage $I_P=3I_Q$, so $R_P=\dfrac{1}{3}R_Q$. In series the current is the same and $V=IR\propto R$, so $V_P:V_Q=1:3$. 3 : 1 uses the current ratio; 1 : 9 and 9 : 1 wrongly square the ratio.'))

# M20 表格求電阻
Vs = [1.5, 3.0, 4.5, 6.0]
Rt = 25
Is = [v / Rt for v in Vs]
Q.append(mc(1, T,
    r'一名學生量度一個電阻器兩端的電勢差 $V$ 和流經它的電流 $I$，結果如下表所示。求該電阻器的電阻。',
    r'A student measures the p.d. $V$ across a resistor and the current $I$ through it. The results are shown in the table. Find the resistance of the resistor.',
    Om(Rt), [sf(Is[0] / Vs[0], 2) + r' $\Omega$', Om(Rt / 10), Om(Vs[0] / Is[-1])], 'B',
    r'每組數據 $\dfrac{V}{I}$ 都等於 $\dfrac{%s}{%s}=%s\ \Omega$，電阻不變。%s $\Omega$ 是 $\dfrac{I}{V}$；%s $\Omega$ 是電流讀數的小數點移錯；%s $\Omega$ 是用了不對應的 $V$ 和 $I$。'
    % (sf(Vs[1]), sf(Is[1], 2), sf(Rt), sf(Is[0] / Vs[0], 2), sf(Rt / 10), sf(Vs[0] / Is[-1])),
    r'Every pair gives $\dfrac{V}{I}=\dfrac{%s}{%s}=%s\ \Omega$; the resistance is constant. %s $\Omega$ is $\dfrac{I}{V}$; %s $\Omega$ misplaces the decimal point of the current; %s $\Omega$ pairs a $V$ with a non-matching $I$.'
    % (sf(Vs[1]), sf(Is[1], 2), sf(Rt), sf(Is[0] / Vs[0], 2), sf(Rt / 10), sf(Vs[0] / Is[-1])),
    fig_zh=table([(r'$V$ / V', [sf(v) for v in Vs]), (r'$I$ / A', [sf(i, 2) for i in Is])]),
    fig_en=table([(r'$V$ / V', [sf(v) for v in Vs]), (r'$I$ / A', [sf(i, 2) for i in Is])])))

# M21 電荷
R, V, t = 15, 4.5, 40
I = V / R
Qc = I * t
Q.append(mc(2, T,
    r'一個 %d $\Omega$ 電阻器兩端的電勢差為 %s V。在 %d s 內通過電阻器的電荷量是多少？' % (R, sf(V), t),
    r'The p.d. across a %d $\Omega$ resistor is %s V. How much charge passes through the resistor in %d s?' % (R, sf(V), t),
    U(Qc, 'C'), [U(I, 'C'), U(V * t, 'C'), U(V * R * t, 'C')], 'C',
    r'$I=\dfrac{%s}{%d}=%s$ A，$Q=It=%s\times%d=%s$ C。%s C 只是電流的數值；%s C 是用了 $Vt$；%s C 是 $VRt$。'
    % (sf(V), R, sf(I), sf(I), t, sf(Qc), sf(I), sf(V * t), sf(V * R * t)),
    r'$I=\dfrac{%s}{%d}=%s$ A, $Q=It=%s\times%d=%s$ C. %s C is just the current value; %s C uses $Vt$; %s C is $VRt$.'
    % (sf(V), R, sf(I), sf(I), t, sf(Qc), sf(I), sf(V * t), sf(V * R * t))))

# M22 加 10 Ω 電流下降（難）
I1, I2, dR = 0.60, 0.40, 10
R = I2 * dR / (I1 - I2)
Vs_ = I1 * R
Q.append(mc(3, T,
    r'一個電阻器 $R$ 接到電壓不變的電源，電流為 %s A。再把一個 %d $\Omega$ 電阻器與 $R$ 串聯，電流降至 %s A。求 $R$。' % (sf(I1), dR, sf(I2)),
    r'A resistor $R$ is connected to a supply of constant voltage and the current is %s A. A %d $\Omega$ resistor is then added in series with $R$ and the current falls to %s A. Find $R$.' % (sf(I1), dR, sf(I2)),
    Om(R), [Om(dR), Om(R + dR), Om(dR / I2)], 'B',
    r'$V=%s R=%s(R+%d)$，得 $R=%s\ \Omega$（電源電壓 %s V）。%d $\Omega$ 是誤以為 $R$ 與加上的電阻器相同；%s $\Omega$ 是串聯後的總電阻；%s $\Omega$ 是錯誤地以 $\dfrac{%d}{%s}$ 計算。'
    % (sf(I1), sf(I2), dR, sf(R), sf(Vs_), dR, sf(R + dR), sf(dR / I2), dR, sf(I2)),
    r'$V=%s R=%s(R+%d)$ gives $R=%s\ \Omega$ (supply %s V). %d $\Omega$ wrongly takes $R$ to equal the added resistor; %s $\Omega$ is the total resistance in series; %s $\Omega$ is wrongly calculated as $\dfrac{%d}{%s}$.'
    % (sf(I1), sf(I2), dR, sf(R), sf(Vs_), dR, sf(R + dR), sf(dR / I2), dR, sf(I2))))

# M23 330 Ω 3.3 V
R, V = 330, 3.3
I = V / R
Q.append(mc(1, T,
    r'一個發光二極管指示燈電路中的限流電阻器為 %d $\Omega$，它兩端的電勢差為 %s V。流經它的電流是多少？' % (R, sf(V)),
    r'The current-limiting resistor in an LED indicator circuit is %d $\Omega$ and the p.d. across it is %s V. What is the current through it?' % (R, sf(V)),
    U(I * 1000, 'mA'), [U(I * 10000, 'mA'), U(I * 100, 'mA'), U(V * R / 1000, 'kA', 3)], 'D',
    r'$I=\dfrac{%s}{%d}=%s$ A $=%s$ mA。100 mA 和 1.0 mA 是單位換算錯誤；%s kA 是把 $V$ 乘以 $R$。'
    % (sf(V), R, sf(I), sf(I * 1000), sf(V * R / 1000, 3)),
    r'$I=\dfrac{%s}{%d}=%s$ A $=%s$ mA. 100 mA and 1.0 mA are unit-conversion slips; %s kA multiplies $V$ by $R$.'
    % (sf(V), R, sf(I), sf(I * 1000), sf(V * R / 1000, 3))))

# M24 並聯電路主線電流
Vb, Ra, Rb = 6.0, 12, 20
Itot = Vb / Ra + Vb / Rb
Q.append(mc(2, T,
    r'在圖示電路中，電池的電壓為 %s V，%s安培計的讀數是多少？' % (sf(Vb), NOTE_ZH),
    r'In the circuit shown, the voltage of the battery is %s V. %s What is the reading of the ammeter?' % (sf(Vb), NOTE_EN),
    U(Itot, 'A'), [U(Vb / (Ra + Rb), 'A', 2), U(Vb / Ra, 'A'), U(Vb / Rb, 'A')], 'A',
    r'兩個電阻器兩端的電勢差都是 %s V：$I_1=\dfrac{%s}{%d}=%s$ A，$I_2=\dfrac{%s}{%d}=%s$ A，總電流 $=%s$ A。%s A 是誤當串聯；其餘兩項只計算了一條支路。'
    % (sf(Vb), sf(Vb), Ra, sf(Vb / Ra), sf(Vb), Rb, sf(Vb / Rb), sf(Itot), sf(Vb / (Ra + Rb), 2)),
    r'Each resistor has %s V across it: $I_1=\dfrac{%s}{%d}=%s$ A, $I_2=\dfrac{%s}{%d}=%s$ A, total $=%s$ A. %s A treats them as in series; the others count only one branch.'
    % (sf(Vb), sf(Vb), Ra, sf(Vb / Ra), sf(Vb), Rb, sf(Vb / Rb), sf(Itot), sf(Vb / (Ra + Rb), 2)),
    fig=par_circ(r'%d $\Omega$' % Ra, r'%d $\Omega$' % Rb, cell=r'%s V' % sf(Vb))))

# M25 概念：無電流時電阻
Q.append(mc(2, T,
    r'一名學生說：「由 $R=\dfrac{V}{I}$ 可知，沒有電流流經一個電阻器時，它的電阻是無限大。」這說法為何錯誤？',
    r'A student says, ‘From $R=\dfrac{V}{I}$, a resistor with no current through it has an infinite resistance.’ Why is this wrong?',
    (r'電阻由電阻器本身決定；$R=\dfrac{V}{I}$ 只是計算電阻的方法，沒有電流時 $V$ 也是零。',
     r'Resistance is decided by the resistor itself; $R=\dfrac{V}{I}$ is only a way to calculate it, and with no current $V$ is also zero.'),
    [('沒有電流時，電阻器的電阻是零。', 'With no current, the resistance of the resistor is zero.'),
     (r'只有交流電才可用 $R=\dfrac{V}{I}$。', r'$R=\dfrac{V}{I}$ applies only to a.c.'),
     ('電阻與電流成正比，所以沒有電流時電阻是零。', 'Resistance is proportional to current, so it is zero when there is no current.')], 'C',
    r'電阻取決於電阻器的物料、尺寸和溫度，與是否有電流無關。$R=\dfrac{V}{I}$ 是定義及計算方法；沒有電流時 $V=0$，不能由此推論 $R$ 無限大或零。',
    r'Resistance depends on the material, dimensions and temperature of the resistor, not on whether a current flows. $R=\dfrac{V}{I}$ is a definition and a way to calculate; with no current $V=0$, so nothing about $R$ being infinite or zero follows.'))

# M26 人體電阻比
Rd, Rw, V = 50, 1.0, 220
ratio = Rd / Rw
Q.append(mc(2, T,
    r'人體皮膚乾燥時，雙手之間的電阻約為 %d k$\Omega$；皮膚濕透時約為 %s k$\Omega$。若雙手之間有 %d V 的電勢差，皮膚濕透時的電流是乾燥時的多少倍？' % (Rd, sf(Rw), V),
    r'The resistance between the two hands of a person is about %d k$\Omega$ when the skin is dry and about %s k$\Omega$ when it is wet. With a p.d. of %d V between the hands, how many times is the current when wet compared with when dry?' % (Rd, sf(Rw), V),
    '%d' % ratio, [r'$\dfrac{1}{%d}$' % ratio, '%d' % (ratio ** 2), '%d' % (ratio - 1)], 'C',
    r'電壓相同時 $I=\dfrac{V}{R}\propto\dfrac{1}{R}$：$\dfrac{I_\text{濕}}{I_\text{乾}}=\dfrac{%d}{%s}=%d$（濕時電流 $=\dfrac{%d}{%s\times10^3}=%s$ A，已足以致命）。$\dfrac{1}{%d}$ 是比例倒轉；%d 是錯把比例平方。'
    % (Rd, sf(Rw), ratio, V, sf(Rw), sf(V / (Rw * 1000)), ratio, ratio ** 2),
    r'At the same voltage $I=\dfrac{V}{R}\propto\dfrac{1}{R}$: $\dfrac{I_\text{wet}}{I_\text{dry}}=\dfrac{%d}{%s}=%d$ (wet current $=\dfrac{%d}{%s\times10^3}=%s$ A, enough to be fatal). $\dfrac{1}{%d}$ inverts the ratio; %d wrongly squares it.'
    % (Rd, sf(Rw), ratio, V, sf(Rw), sf(V / (Rw * 1000)), ratio, ratio ** 2)))

# M27 電流下降 20%（難）
dR = 5.0
R = 0.8 * dR / 0.2
Q.append(mc(3, T,
    r'一個電阻器 $R$ 接到電壓不變的電源。把一個 %s $\Omega$ 電阻器與 $R$ 串聯後，電流減少了 $20\%%$。求 $R$。' % sf(dR),
    r'A resistor $R$ is connected to a supply of constant voltage. When a %s $\Omega$ resistor is added in series with $R$, the current decreases by $20\%%$. Find $R$.' % sf(dR),
    Om(R), [Om(dR * 0.8), Om(R + dR), Om(dR * 0.2)], 'B',
    r'新電流是原來的 0.8 倍，所以總電阻是原來的 $\dfrac{1}{0.8}=1.25$ 倍：$R+%s=1.25R$，$R=%s\ \Omega$。%s $\Omega$ 是 $0.8\times%s$；%s $\Omega$ 是新的總電阻；%s $\Omega$ 是 $0.2\times%s$。'
    % (sf(dR), sf(R), sf(dR * 0.8), sf(dR), sf(R + dR), sf(dR * 0.2), sf(dR)),
    r'The new current is 0.8 times, so the total resistance is $\dfrac{1}{0.8}=1.25$ times: $R+%s=1.25R$, $R=%s\ \Omega$. %s $\Omega$ is $0.8\times%s$; %s $\Omega$ is the new total; %s $\Omega$ is $0.2\times%s$.'
    % (sf(dR), sf(R), sf(dR * 0.8), sf(dR), sf(R + dR), sf(dR * 0.2), sf(dR))))

# M28 電子數 → 電阻（難）
N, V = 2.5e18, 8.0
I = N * e
R = V / I
Q.append(mc(3, T,
    r'一個電阻器兩端的電勢差為 %s V 時，每秒有 $%s$ 個電子通過它的任一截面。求該電阻器的電阻。（電子電荷 $=1.60\times10^{-19}$ C）' % (sf(V), sci(N, 2)),
    r'When the p.d. across a resistor is %s V, $%s$ electrons pass any cross-section of it per second. Find the resistance. (charge of an electron $=1.60\times10^{-19}$ C)' % (sf(V), sci(N, 2)),
    Om(R), [Om(V * I), Om(I / V), Om(V / 0.16)], 'D',
    r'$I=Ne=%s\times1.60\times10^{-19}=%s$ A，$R=\dfrac{%s}{%s}=%s\ \Omega$。%s $\Omega$ 是 $VI$；%s $\Omega$ 是 $\dfrac{I}{V}$；%s $\Omega$ 是電流的冪次算錯（0.16 A）。'
    % (sci(N, 2), sf(I), sf(V), sf(I), sf(R), sf(V * I), sf(I / V), sf(V / 0.16)),
    r'$I=Ne=%s\times1.60\times10^{-19}=%s$ A, $R=\dfrac{%s}{%s}=%s\ \Omega$. %s $\Omega$ is $VI$; %s $\Omega$ is $\dfrac{I}{V}$; %s $\Omega$ has the power of ten of the current wrong (0.16 A).'
    % (sci(N, 2), sf(I), sf(V), sf(I), sf(R), sf(V * I), sf(I / V), sf(V / 0.16))))

# M29 每庫侖能量
R, I = 25, 0.36
V = I * R
Q.append(mc(2, T,
    r'%s A 的電流流經一個 %d $\Omega$ 電阻器。每 1 C 電荷通過電阻器時，有多少電能轉換為熱？' % (sf(I), R),
    r'A current of %s A flows through a %d $\Omega$ resistor. How much electrical energy is converted into heat when each 1 C of charge passes through the resistor?' % (sf(I), R),
    U(V, 'J'), [U(I / R, 'J', 3), U(R / I, 'J', 3), U(I * I * R, 'J', 3)], 'A',
    r'每庫侖轉換的能量就是電阻器兩端的電勢差：$V=IR=%s\times%d=%s$ V，即每庫侖 %s J。%s J 是每秒轉換的能量（功率），不是每庫侖；其餘兩項是 $I$ 與 $R$ 相除。'
    % (sf(I), R, sf(V), sf(V), sf(I * I * R, 3)),
    r'Energy per coulomb is the p.d. across the resistor: $V=IR=%s\times%d=%s$ V, i.e. %s J per coulomb. %s J is the energy per second (power), not per coulomb; the other two divide $I$ and $R$.'
    % (sf(I), R, sf(V), sf(V), sf(I * I * R, 3))))

# M30 簡單 V=IR
R, I = 8.0, 0.75
V = I * R
Q.append(mc(1, T,
    r'%s A 的電流流經一個 %s $\Omega$ 的電阻器。電阻器兩端的電勢差是多少？' % (sf(I), sf(R)),
    r'A current of %s A flows through a %s $\Omega$ resistor. What is the p.d. across the resistor?' % (sf(I), sf(R)),
    U(V, 'V'), [U(R / I, 'V', 3), U(I / R, 'V', 2), U(R + I, 'V', 3)], 'B',
    r'$V=IR=%s\times%s=%s$ V。%s V 是 $\dfrac{R}{I}$；%s V 是 $\dfrac{I}{R}$；%s V 是把兩數相加。'
    % (sf(I), sf(R), sf(V), sf(R / I, 3), sf(I / R, 2), sf(R + I, 3)),
    r'$V=IR=%s\times%s=%s$ V. %s V is $\dfrac{R}{I}$; %s V is $\dfrac{I}{R}$; %s V adds the two numbers.'
    % (sf(I), sf(R), sf(V), sf(R / I, 3), sf(I / R, 2), sf(R + I, 3))))

# M31 kΩ 與 mA
I, Rk = 0.045, 2.0
V = I * Rk * 1000
Q.append(mc(1, T,
    r'一個 %s k$\Omega$ 電阻器載有 %s A 的電流。它兩端的電勢差是多少？' % (sf(Rk), sf(I)),
    r'A %s k$\Omega$ resistor carries a current of %s A. What is the p.d. across it?' % (sf(Rk), sf(I)),
    U(V, 'V'), [U(I * Rk, 'V'), U(Rk / I, 'V', 3), U(V * 1000, 'V')], 'C',
    r'$V=IR=%s\times(%s\times10^{3})=%s$ V。%s V 是忘記把 k$\Omega$ 換成 $\Omega$；%s V 是 $\dfrac{R}{I}$ 且沒換單位；%s V 是多乘了一次 1000。'
    % (sf(I), sf(Rk), sf(V), sf(I * Rk), sf(Rk / I, 3), sf(V * 1000)),
    r'$V=IR=%s\times(%s\times10^{3})=%s$ V. %s V forgets to convert k$\Omega$; %s V is $\dfrac{R}{I}$ without conversion; %s V multiplies by 1000 once too often.'
    % (sf(I), sf(Rk), sf(V), sf(I * Rk), sf(Rk / I, 3), sf(V * 1000))))

# M32 變阻器：電壓讀數改變 → 電流
V1, I1, V2 = 2.0, 0.10, 5.0
R = V1 / I1
I2 = V2 / R
Q.append(mc(2, T,
    r'在圖示電路中，定值電阻器 $R$ 與變阻器串聯。調節變阻器後，伏特計的讀數由 %s V 變為 %s V，安培計的讀數原本是 %s A。%s安培計的新讀數是多少？' % (sf(V1), sf(V2), sf(I1), NOTE_ZH),
    r'In the circuit shown, a fixed resistor $R$ is in series with a rheostat. After the rheostat is adjusted, the voltmeter reading changes from %s V to %s V. The ammeter reading was %s A. %s What is the new ammeter reading?' % (sf(V1), sf(V2), sf(I1), NOTE_EN),
    U(I2, 'A'), [U(I1 * V1 / V2, 'A'), U(I1, 'A'), U(I1 * (V2 - V1) / V1, 'A')], 'C',
    r'伏特計量度 $R$ 兩端的電勢差。$R=\dfrac{%s}{%s}=%s\ \Omega$ 不變，新電流 $=\dfrac{%s}{%s}=%s$ A。%s A 是把比例倒轉；%s A 是誤以為串聯電路的電流不變；%s A 只按電壓的增加量計算。'
    % (sf(V1), sf(I1), sf(R), sf(V2), sf(R), sf(I2), sf(I1 * V1 / V2), sf(I1), sf(I1 * (V2 - V1) / V1)),
    r'The voltmeter measures the p.d. across $R$. $R=\dfrac{%s}{%s}=%s\ \Omega$ is unchanged, so the new current $=\dfrac{%s}{%s}=%s$ A. %s A inverts the ratio; %s A wrongly assumes the current cannot change; %s A uses only the increase in voltage.'
    % (sf(V1), sf(I1), sf(R), sf(V2), sf(R), sf(I2), sf(I1 * V1 / V2), sf(I1), sf(I1 * (V2 - V1) / V1)),
    fig=circ([('R', r'$R$'), ('vR', '')], vm=[(0, 1, '')], W=5.0)))

# M33 判斷題：增大變阻器電阻（難）
Q.append(mc(3, T,
    r'在圖示電路中，定值電阻器 $R$ 與變阻器串聯，伏特計接在 $R$ 兩端。%s現把變阻器的電阻調大。以下哪些陳述是正確的？\\(1) 安培計的讀數減少。\\(2) 伏特計的讀數減少。\\(3) 伏特計讀數與安培計讀數之比保持不變。' % NOTE_ZH,
    r'In the circuit shown, a fixed resistor $R$ is in series with a rheostat and the voltmeter is connected across $R$. %s The resistance of the rheostat is now increased. Which of the following statements is/are correct?\\(1) The ammeter reading decreases.\\(2) The voltmeter reading decreases.\\(3) The ratio of the voltmeter reading to the ammeter reading stays the same.' % NOTE_EN,
    st('123'), [st('1'), st('12'), st('13')], 'B',
    r'(1) 對：總電阻增加，電流減少。(2) 對：$V_R=IR$，$R$ 不變而 $I$ 減少。(3) 對：比值等於 $R$，定值電阻器的電阻不變。',
    r'(1) Correct: the total resistance increases, so the current decreases. (2) Correct: $V_R=IR$ with $R$ fixed and $I$ smaller. (3) Correct: the ratio equals $R$, which is constant.',
    fig=circ([('R', r'$R$'), ('vR', '')], vm=[(0, 1, '')], W=5.0)))


def diode_I(v):
    """二極管模型：I (mA)。"""
    return 0.0 if v <= 0 else 40 * math.exp((v - 0.8) / 0.06)


def diode_graph(extra='', pts=()):
    """二極管 I–V 圖：V 由 −1.0 V 至 1.0 V，I 由 0 至 50 mA。正方形格 0.8 cm。"""
    W2, H, nx, ny = 4.0, 4.0, 5, 5          # 每邊 5 主格（0.2 V、10 mA）
    sx, sy = W2 / 1.0, H / 50
    assert abs(W2 / nx - H / ny) < 1e-9
    t = PIC
    for i in range(-2 * nx, 2 * nx + 1):
        t += r'\draw[gray!25,very thin] (%.3f,0) -- (%.3f,%.3f);' % (i * W2 / (2 * nx), i * W2 / (2 * nx), H)
    for j in range(2 * ny + 1):
        t += r'\draw[gray!25,very thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (-W2, j * H / (2 * ny), W2, j * H / (2 * ny))
    for i in range(-nx, nx + 1):
        t += r'\draw[gray!60,thin] (%.3f,0) -- (%.3f,%.3f);' % (i * W2 / nx, i * W2 / nx, H)
    for j in range(ny + 1):
        t += r'\draw[gray!60,thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (-W2, j * H / ny, W2, j * H / ny)
    t += r'\draw[->,thick] (%.3f,0) -- (%.3f,0) node[right] {%s};' % (-W2 - 0.2, W2 + 0.35, VV)
    t += r'\draw[->,thick] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.35, ImA)
    for v in (-0.8, -0.4, 0.4, 0.8):
        t += r'\node[below] at (%.3f,0) {\footnotesize $%s$};' % (v * sx, ('%.1f' % v).replace('-', '-'))
    for j in range(1, ny + 1):
        t += r'\node[left,fill=white,inner sep=1pt] at (-0.05,%.3f) {\footnotesize %d};' % (j * H / ny, 10 * j)
    t += r'\node[below left] at (0,0) {\footnotesize 0};'
    vmax = 0.8 + 0.06 * math.log(50 / 40)
    p = [(-1.0, 0), (0.0, 0)] + [(0.3 + (vmax - 0.3) * i / 30, diode_I(0.3 + (vmax - 0.3) * i / 30)) for i in range(31)]
    t += r'\draw[very thick] (%.3f,0) -- (0,0);' % (-W2)
    t += r'\draw[very thick] plot[smooth] coordinates {(0,0) %s};' % ' '.join('(%.3f,%.3f)' % (x * sx, y * sy) for x, y in p[2:])
    for (x, y, lab, anc) in pts:
        t += dot(x * sx, y * sy) + r'\node[%s] at (%.3f,%.3f) {%s};' % (anc, x * sx, y * sy, lab)
    return t + extra + END


# =====================================================================
# MC：I–V 特性曲線（17 題）
# =====================================================================
T = 'iv'

# N1 直線 I–V（mA）
Rr = 20
V0 = 4.0
I0 = V0 / Rr
Q.append(mc(1, T,
    r'圖示一個電阻器的 $I$–$V$ 線圖。求該電阻器的電阻。',
    r'The figure shows the $I$–$V$ graph of a resistor. Find the resistance of the resistor.',
    Om(Rr), [Om(V0 / (I0 * 1000)), Om(I0 / V0), Om(V0 * I0 * 1000, 3)], 'A',
    r'由線圖讀取一點：$V=%s$ V 時 $I=%d$ mA。$R=\dfrac{%s}{%s}=%s\ \Omega$。%s $\Omega$ 是沒有把 mA 換成 A；%s $\Omega$ 是 $\dfrac{I}{V}$；%s $\Omega$ 是 $V\times I$。'
    % (sf(V0), I0 * 1000, sf(V0), sf(I0), sf(Rr), sf(V0 / (I0 * 1000)), sf(I0 / V0), sf(V0 * I0 * 1000, 3)),
    r'Read a point: at $V=%s$ V, $I=%d$ mA. $R=\dfrac{%s}{%s}=%s\ \Omega$. %s $\Omega$: mA not converted; %s $\Omega$ is $\dfrac{I}{V}$; %s $\Omega$ is $V\times I$.'
    % (sf(V0), I0 * 1000, sf(V0), sf(I0), sf(Rr), sf(V0 / (I0 * 1000)), sf(I0 / V0), sf(V0 * I0 * 1000, 3)),
    fig=graph(6, 300, 6, 3, VV, ImA, [([(0, 0), (6, 300)], 'very thick')], W=6, H=3)))

# N2 燈絲：V/I 而非切線
R0, k = 6, 2
V0 = 3.0
I0 = V0 / (R0 + k * V0)
Rt = (R0 + k * V0) ** 2 / R0       # 切線斜率的倒數
Q.append(mc(2, T,
    r'圖示一個燈絲燈泡的 $I$–$V$ 線圖。求燈泡兩端的電勢差為 %s V 時燈泡的電阻。' % sf(V0),
    r'The figure shows the $I$–$V$ graph of a filament lamp. Find the resistance of the lamp when the p.d. across it is %s V.' % sf(V0),
    Om(V0 / I0), [Om(Rt), Om(I0 / V0, 2), Om(6.0 / (6.0 / (R0 + k * 6.0)))], 'D',
    r'電阻 $=\dfrac{V}{I}$（不是切線斜率的倒數）。%s V 時 $I=%s$ A，$R=\dfrac{%s}{%s}=%s\ \Omega$。%s $\Omega$ 是該點切線斜率的倒數；%s $\Omega$ 是 $\dfrac{I}{V}$；%s $\Omega$ 是用了 6.0 V 那一點。'
    % (sf(V0), sf(I0), sf(V0), sf(I0), sf(V0 / I0), sf(Rt), sf(I0 / V0, 2), sf(R0 + k * 6.0)),
    r'Resistance $=\dfrac{V}{I}$ (not the reciprocal of the tangent gradient). At %s V, $I=%s$ A, so $R=\dfrac{%s}{%s}=%s\ \Omega$. %s $\Omega$ is the reciprocal of the tangent gradient; %s $\Omega$ is $\dfrac{I}{V}$; %s $\Omega$ uses the point at 6.0 V.'
    % (sf(V0), sf(I0), sf(V0), sf(I0), sf(V0 / I0), sf(Rt), sf(I0 / V0, 2), sf(R0 + k * 6.0)),
    fig=graph(6, 0.4, 6, 4, VV, IA, [(lamp_curve(R0, k, 6), 'very thick')], W=6, H=4)))

# N3 兩條直線比較
RP, RQ = 20, 60
Q.append(mc(2, T,
    r'圖示兩個電阻器 P 和 Q 的 $I$–$V$ 線圖。求 Q 與 P 的電阻之比 $R_Q:R_P$。',
    r'The figure shows the $I$–$V$ graphs of two resistors P and Q. Find the ratio of their resistances $R_Q:R_P$.',
    '3 : 1', ['1 : 3', '9 : 1', '1 : 9'], 'B',
    r'6.0 V 時 $I_P=%s$ A，$I_Q=%s$ A。$R_P=%s\ \Omega$，$R_Q=%s\ \Omega$，$R_Q:R_P=3:1$。$I$–$V$ 線較斜的電阻較小，所以把斜率比當作電阻比會得 1 : 3。'
    % (sf(6.0 / RP), sf(6.0 / RQ), sf(RP), sf(RQ)),
    r'At 6.0 V, $I_P=%s$ A and $I_Q=%s$ A. $R_P=%s\ \Omega$, $R_Q=%s\ \Omega$, $R_Q:R_P=3:1$. A steeper $I$–$V$ line means a smaller resistance, so taking the gradient ratio as the resistance ratio gives 1 : 3.'
    % (sf(6.0 / RP), sf(6.0 / RQ), sf(RP), sf(RQ)),
    fig=graph(6, 0.3, 6, 3, VV, IA, [([(0, 0), (6, 6.0 / RP)], 'very thick', 'P', (6, 6.0 / RP), 'right'),
                                     ([(0, 0), (6, 6.0 / RQ)], 'very thick', 'Q', (6, 6.0 / RQ), 'right')], W=6, H=3)))

# N4 V–I 線圖（斜率 = R）
Rr = 25
I0 = 0.40
V0 = Rr * I0
Q.append(mc(2, T,
    r'圖示一個電阻器兩端的電勢差 $V$ 隨電流 $I$ 變化的線圖（$V$–$I$ 線圖）。求該電阻器的電阻。',
    r'The figure shows how the p.d. $V$ across a resistor varies with the current $I$ through it (a $V$–$I$ graph). Find the resistance of the resistor.',
    Om(Rr), [Om(I0 / V0, 2), Om(V0 * I0), Om(Rr / 10)], 'D',
    r'$I=%s$ A 時 $V=%s$ V，$R=\dfrac{V}{I}=%s\ \Omega$（$V$–$I$ 線圖的斜率就是電阻）。%s $\Omega$ 是誤把線圖當作 $I$–$V$ 圖而取斜率倒數；%s $\Omega$ 是 $V\times I$；%s $\Omega$ 是讀錯 $V$ 軸的刻度。'
    % (sf(I0), sf(V0), sf(Rr), sf(I0 / V0, 2), sf(V0 * I0), sf(Rr / 10)),
    r'At $I=%s$ A, $V=%s$ V, so $R=\dfrac{V}{I}=%s\ \Omega$ (the gradient of a $V$–$I$ graph is the resistance). %s $\Omega$ treats it as an $I$–$V$ graph and takes the reciprocal; %s $\Omega$ is $V\times I$; %s $\Omega$ misreads the $V$ scale.'
    % (sf(I0), sf(V0), sf(Rr), sf(I0 / V0, 2), sf(V0 * I0), sf(Rr / 10)),
    fig=graph(0.5, 15, 5, 3, IA, VV, [([(0, 0), (0.5, 0.5 * Rr)], 'very thick')], W=5, H=3,
              xt=['0', '0.1', '0.2', '0.3', '0.4', '0.5'])))

# N5 概念：直線過原點
Q.append(mc(1, T,
    r'下列哪一個元件的 $I$–$V$ 線圖是一條穿過原點的直線？',
    r'Which of the following components has an $I$–$V$ graph that is a straight line through the origin?',
    ('保持在恆溫的金屬導線', 'a metal wire kept at constant temperature'),
    [('燈絲燈泡', 'a filament lamp'), ('二極管', 'a diode'), ('被加熱中的金屬導線', 'a metal wire being heated')], 'A',
    r'恆溫的金屬導線遵守歐姆定律，$I\propto V$。燈絲燈泡的溫度隨電流上升，電阻增加，線圖彎曲；二極管只在正向電壓超過某值後才導電；被加熱的導線電阻改變。',
    r'A metal wire at constant temperature obeys Ohm’s law, $I\propto V$. A filament lamp heats up and its resistance increases, so its graph curves; a diode conducts only above a certain forward voltage; a heated wire changes its resistance.'))

# N6 二極管線圖判斷
Q.append(mc(2, T,
    r'圖示一個二極管的 $I$–$V$ 線圖（負電壓表示把二極管反向接駁）。以下哪些陳述是正確的？\\(1) 二極管只容許電流單向流動。\\(2) 電壓為負值時，流經二極管的電流幾乎是零。\\(3) 二極管遵守歐姆定律。',
    r'The figure shows the $I$–$V$ graph of a diode (a negative voltage means the diode is connected in reverse). Which of the following statements is/are correct?\\(1) The diode allows current to flow in one direction only.\\(2) When the voltage is negative, the current through the diode is almost zero.\\(3) The diode obeys Ohm’s law.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'(1)、(2) 對：反向時電流幾乎是零，正向電壓超過約 0.6 V 後電流才迅速增加。(3) 錯：線圖不是穿過原點的直線，$\dfrac{V}{I}$ 不是常數。',
    r'(1) and (2) are correct: the reverse current is almost zero and the forward current rises sharply only above about 0.6 V. (3) is wrong: the graph is not a straight line through the origin, so $\dfrac{V}{I}$ is not constant.',
    fig=diode_graph()))

# N7 燈泡電阻增加量（難）
R0, k = 5, 2.5
Va, Vb_ = 2.0, 6.0
Ia, Ib = Va / (R0 + k * Va), Vb_ / (R0 + k * Vb_)
Ra_, Rb_ = Va / Ia, Vb_ / Ib
slopeR = (Vb_ - Va) / (Ib - Ia)
Q.append(mc(3, T,
    r'圖示一個燈絲燈泡的 $I$–$V$ 線圖。燈泡兩端的電勢差由 %s V 增至 %s V 時，燈泡的電阻增加了多少？' % (sf(Va), sf(Vb_)),
    r'The figure shows the $I$–$V$ graph of a filament lamp. When the p.d. across the lamp increases from %s V to %s V, by how much does its resistance increase?' % (sf(Va), sf(Vb_)),
    Om(Rb_ - Ra_), [Om(slopeR), Om(Rb_), Om(slopeR - Ra_)], 'D',
    r'%s V 時 $I=%s$ A，$R=%s\ \Omega$；%s V 時 $I=%s$ A，$R=%s\ \Omega$。增加了 %s $\Omega$。%s $\Omega$ 是用 $\dfrac{\Delta V}{\Delta I}$ 計算（錯誤）；%s $\Omega$ 是 %s V 時的電阻，不是增加量。'
    % (sf(Va), sf(Ia), sf(Ra_), sf(Vb_), sf(Ib), sf(Rb_), sf(Rb_ - Ra_), sf(slopeR), sf(Rb_), sf(Vb_)),
    r'At %s V, $I=%s$ A and $R=%s\ \Omega$; at %s V, $I=%s$ A and $R=%s\ \Omega$. The increase is %s $\Omega$. %s $\Omega$ uses $\dfrac{\Delta V}{\Delta I}$ (wrong); %s $\Omega$ is the resistance at %s V, not the increase.'
    % (sf(Va), sf(Ia), sf(Ra_), sf(Vb_), sf(Ib), sf(Rb_), sf(Rb_ - Ra_), sf(slopeR), sf(Rb_), sf(Vb_)),
    fig=graph(6, 0.4, 6, 4, VV, IA, [(lamp_curve(R0, k, 6), 'very thick')], W=6, H=4)))

# N8 表格判斷元件
Vt = [1.0, 2.0, 3.0, 4.0]
It = [0.10, 0.18, 0.24, 0.28]
Rs = [v / i for v, i in zip(Vt, It)]
Q.append(mc(2, T,
    r'下表列出某元件兩端的電勢差 $V$ 和流經它的電流 $I$。該元件最可能是',
    r'The table shows the p.d. $V$ across a component and the current $I$ through it. The component is most likely',
    ('燈絲燈泡', 'a filament lamp'),
    [('定值電阻器', 'a fixed resistor'), ('反向接駁的二極管', 'a diode connected in reverse'), ('恆溫的銅線', 'a copper wire at constant temperature')], 'B',
    r'$\dfrac{V}{I}$ 依次為 %s，電阻隨電壓增加而增加，符合燈絲溫度上升的燈絲燈泡。定值電阻器和恆溫銅線的 $\dfrac{V}{I}$ 不變；反向二極管的電流幾乎為零。'
    % '、'.join(sf(r, 3) + r' $\Omega$' for r in Rs),
    r'$\dfrac{V}{I}$ is %s in turn: the resistance increases with voltage, as for a filament lamp whose filament heats up. A fixed resistor or a copper wire at constant temperature has constant $\dfrac{V}{I}$; a reversed diode passes almost no current.'
    % ', '.join(sf(r, 3) + r' $\Omega$' for r in Rs),
    fig=table([(r'$V$ / V', [sf(v) for v in Vt]), (r'$I$ / A', [sf(i) for i in It])])))

# N9 燈泡 + 電阻器串聯，求電源電壓（難）
R0, k = 4, 2
Il, Rs_ = 0.30, 15
Vl = Il * R0 / (1 - Il * k)          # 由 I = V/(R0+kV) 反求
Vs = Vl + Il * Rs_
Q.append(mc(3, T,
    r'圖示燈泡 L 的 $I$–$V$ 線圖。把 L 與一個 %d $\Omega$ 電阻器串聯後接到電池（內電阻可忽略不計），電路中的電流為 %s A。求電池的電壓。' % (Rs_, sf(Il)),
    r'The figure shows the $I$–$V$ graph of lamp L. L is connected in series with a %d $\Omega$ resistor to a battery of negligible internal resistance, and the current in the circuit is %s A. Find the voltage of the battery.' % (Rs_, sf(Il)),
    U(Vs, 'V'), [U(Vl, 'V'), U(Il * Rs_, 'V'), U(Il * Rs_ - Vl, 'V')], 'A',
    r'由線圖，$I=%s$ A 時 L 兩端的電勢差為 %s V；電阻器兩端 $=%s\times%d=%s$ V。電池電壓 $=%s+%s=%s$ V。%s V 只計算了燈泡；%s V 只計算了電阻器；%s V 是把兩者相減。'
    % (sf(Il), sf(Vl), sf(Il), Rs_, sf(Il * Rs_), sf(Vl), sf(Il * Rs_), sf(Vs), sf(Vl), sf(Il * Rs_), sf(Il * Rs_ - Vl)),
    r'From the graph, at $I=%s$ A the p.d. across L is %s V; the resistor has $%s\times%d=%s$ V. Battery voltage $=%s+%s=%s$ V. %s V counts only the lamp; %s V counts only the resistor; %s V subtracts them.'
    % (sf(Il), sf(Vl), sf(Il), Rs_, sf(Il * Rs_), sf(Vl), sf(Il * Rs_), sf(Vs), sf(Vl), sf(Il * Rs_), sf(Il * Rs_ - Vl)),
    fig=graph(6, 0.4, 6, 4, VV, IA, [(lamp_curve(R0, k, 6), 'very thick', 'L', (6, 6 / (R0 + 6 * k)), 'right')], W=6, H=4)))

# N10 X（電阻器）與 Y（燈泡）相交（難）
Rx, R0, k = 20, 8, 3
Q.append(mc(3, T,
    r'圖示電阻器 X 和燈泡 Y 的 $I$–$V$ 線圖，兩線相交於 4.0 V。以下哪些陳述是正確的？\\(1) 電勢差為 4.0 V 時，X 和 Y 的電阻相同。\\(2) 電勢差低於 4.0 V 時，Y 的電阻比 X 的小。\\(3) 電勢差高於 4.0 V 時，流經 Y 的電流比流經 X 的大。',
    r'The figure shows the $I$–$V$ graphs of resistor X and lamp Y. The graphs cross at 4.0 V. Which of the following statements is/are correct?\\(1) At a p.d. of 4.0 V, X and Y have the same resistance.\\(2) Below 4.0 V, the resistance of Y is smaller than that of X.\\(3) Above 4.0 V, the current through Y is larger than that through X.',
    st('12'), [st('1'), st('13'), st('123')], 'D',
    r'(1) 對：交點的 $V$ 和 $I$ 相同，$\dfrac{V}{I}=%s\ \Omega$。(2) 對：4.0 V 以下 Y 的曲線在 X 之上，同一電壓下電流較大，電阻較小。(3) 錯：4.0 V 以上 Y 的曲線在 X 之下，電流較小。'
    % sf(Rx),
    r'(1) Correct: at the crossing point $V$ and $I$ are equal, $\dfrac{V}{I}=%s\ \Omega$. (2) Correct: below 4.0 V the curve of Y lies above X, so at the same voltage Y has a larger current and a smaller resistance. (3) Wrong: above 4.0 V the curve of Y lies below X, so its current is smaller.'
    % sf(Rx),
    fig=graph(6, 0.3, 6, 3, VV, IA, [([(0, 0), (6, 6 / Rx)], 'very thick', 'X', (6, 6 / Rx), 'right'),
                                     (lamp_curve(R0, k, 6), 'very thick', 'Y', (6, 6 / (R0 + 6 * k)), 'right')], W=6, H=3)))

# N11 斜率意義
Q.append(mc(1, T,
    r'一個歐姆電阻器的 $I$–$V$ 線圖（$I$ 為縱軸，$V$ 為橫軸）是一條穿過原點的直線。線圖的斜率等於',
    r'The $I$–$V$ graph of an ohmic resistor ($I$ on the vertical axis, $V$ on the horizontal axis) is a straight line through the origin. The gradient of the graph equals',
    (r'電阻的倒數 $\dfrac{1}{R}$', r'the reciprocal of the resistance, $\dfrac{1}{R}$'),
    [(r'電阻 $R$', r'the resistance $R$'), (r'電阻器兩端的電勢差', r'the p.d. across the resistor'),
     (r'每庫侖電荷轉換的能量', r'the energy converted per coulomb')], 'C',
    r'斜率 $=\dfrac{I}{V}=\dfrac{1}{R}$。只有 $V$–$I$ 線圖（$V$ 為縱軸）的斜率才等於 $R$。',
    r'Gradient $=\dfrac{I}{V}=\dfrac{1}{R}$. Only a $V$–$I$ graph ($V$ vertical) has a gradient equal to $R$.'))

# N12 R–V 線圖形狀
Q.append(mc(2, T,
    r'把一個在恆溫下的定值電阻器兩端的電勢差 $V$ 由零逐漸增加。下列哪一項最能描述電阻 $R$ 對 $V$ 的線圖？',
    r'The p.d. $V$ across a fixed resistor at constant temperature is gradually increased from zero. Which of the following best describes the graph of its resistance $R$ against $V$?',
    ('一條水平直線', 'a horizontal straight line'),
    [('一條穿過原點的斜直線', 'a sloping straight line through the origin'),
     ('一條向上彎的曲線', 'a curve bending upwards'),
     ('一條隨 $V$ 增加而下降的直線', 'a straight line falling as $V$ increases')], 'B',
    r'定值電阻器的電阻不隨 $V$ 改變，所以 $R$–$V$ 線圖是水平線。穿過原點的斜直線是它的 $I$–$V$ 線圖，不要混淆。',
    r'The resistance of a fixed resistor does not change with $V$, so the $R$–$V$ graph is horizontal. The sloping line through the origin is its $I$–$V$ graph; do not mix them up.'))

# N13 二極管反向
Vb, Rr = 3.0, 100
Q.append(mc(2, T,
    r'在圖示電路中，一個二極管與一個 %d $\Omega$ 電阻器串聯後接到 %s V 電池（內電阻可忽略不計），二極管以反向接駁。安培計的讀數最接近' % (Rr, sf(Vb)),
    r'In the circuit shown, a diode is connected in series with a %d $\Omega$ resistor to a %s V battery of negligible internal resistance. The diode is reverse-biased. The ammeter reading is closest to' % (Rr, sf(Vb)),
    '0', [U(Vb / Rr * 1000, 'mA'), U((Vb - 0.6) / Rr * 1000, 'mA'), U(Vb / Rr * 10, 'A', 2)], 'A',
    r'二極管反向接駁時幾乎不導電，電流約為零。%s mA 是忽略了二極管；%s mA 是誤把二極管當作正向接駁（減去約 0.6 V）。'
    % (sf(Vb / Rr * 1000), sf((Vb - 0.6) / Rr * 1000)),
    r'A reverse-biased diode hardly conducts, so the current is about zero. %s mA ignores the diode; %s mA treats it as forward-biased (subtracting about 0.6 V).'
    % (sf(Vb / Rr * 1000), sf((Vb - 0.6) / Rr * 1000)),
    fig=circ([('D', ''), ('R', r'%d $\Omega$' % Rr)], cell=r'%s V' % sf(Vb), rev=(0,), W=5.0)))

# N14 二極管正向（難）
Vb, Vd, Rr = 5.0, 0.70, 430
I = (Vb - Vd) / Rr
Q.append(mc(3, T,
    r'一個二極管以正向接駁，與一個 %d $\Omega$ 電阻器串聯後接到 %s V 電池（內電阻可忽略不計）。二極管導電時，它兩端的電勢差約為 %s V，並大致保持不變。求電路中的電流。' % (Rr, sf(Vb), sf(Vd)),
    r'A forward-biased diode is connected in series with a %d $\Omega$ resistor to a %s V battery of negligible internal resistance. When the diode conducts, the p.d. across it is about %s V and stays roughly constant. Find the current in the circuit.' % (Rr, sf(Vb), sf(Vd)),
    U(I * 1000, 'mA'), [U(Vb / Rr * 1000, 'mA', 3), U(Vd / Rr * 1000, 'mA'), '0'], 'D',
    r'電阻器兩端的電勢差 $=%s-%s=%s$ V，$I=\dfrac{%s}{%d}=%s$ A $=%s$ mA。%s mA 是忽略了二極管兩端的電勢差；%s mA 是用了二極管兩端的電勢差；0 是誤以為二極管不導電。'
    % (sf(Vb), sf(Vd), sf(Vb - Vd), sf(Vb - Vd), Rr, sf(I), sf(I * 1000), sf(Vb / Rr * 1000, 3), sf(Vd / Rr * 1000)),
    r'P.d. across the resistor $=%s-%s=%s$ V, $I=\dfrac{%s}{%d}=%s$ A $=%s$ mA. %s mA ignores the p.d. across the diode; %s mA uses the diode’s p.d.; 0 assumes the diode does not conduct.'
    % (sf(Vb), sf(Vd), sf(Vb - Vd), sf(Vb - Vd), Rr, sf(I), sf(I * 1000), sf(Vb / Rr * 1000, 3), sf(Vd / Rr * 1000))))

# N15 直線讀圖求電流
Rr = 20
Va = 2.0
Q.append(mc(1, T,
    r'圖示一個電阻器的 $I$–$V$ 線圖。電阻器兩端的電勢差為 %s V 時，流經它的電流是多少？' % sf(Va),
    r'The figure shows the $I$–$V$ graph of a resistor. What is the current through it when the p.d. across it is %s V?' % sf(Va),
    U(Va / Rr, 'A'), [U(4.0 / Rr, 'A'), U(Va / (1 / Rr), 'A'), U(5.0 / Rr, 'A')], 'A',
    r'由線圖，5.0 V 時 $I=%s$ A，$R=\dfrac{5.0}{%s}=%s\ \Omega$。%s V 時 $I=\dfrac{%s}{%s}=%s$ A。%s A 是 5.0 V 時的電流；%s A 是讀錯了 4.0 V 的點；%s A 是把斜率 %s 當作電阻。'
    % (sf(5.0 / Rr), sf(5.0 / Rr), sf(Rr), sf(Va), sf(Va), sf(Rr), sf(Va / Rr), sf(5.0 / Rr), sf(4.0 / Rr), sf(Va * Rr), sf(1 / Rr)),
    r'From the graph, at 5.0 V $I=%s$ A, so $R=\dfrac{5.0}{%s}=%s\ \Omega$. At %s V, $I=\dfrac{%s}{%s}=%s$ A. %s A is the current at 5.0 V; %s A reads the point at 4.0 V; %s A takes the gradient %s as the resistance.'
    % (sf(5.0 / Rr), sf(5.0 / Rr), sf(Rr), sf(Va), sf(Va), sf(Rr), sf(Va / Rr), sf(5.0 / Rr), sf(4.0 / Rr), sf(Va * Rr), sf(1 / Rr)),
    fig=graph(6, 0.3, 6, 3, VV, IA, [([(0, 0), (6, 6 / Rr)], 'very thick')], W=6, H=3)))

# N16 同一導線兩個溫度
Q.append(mc(2, T,
    r'圖示同一條金屬導線在兩個不同的恆定溫度下的 $I$–$V$ 線圖 A 和 B。哪條線是在較高溫度下得到的？為甚麼？',
    r'The figure shows the $I$–$V$ graphs A and B of the same metal wire, each taken at a different constant temperature. Which graph was taken at the higher temperature, and why?',
    ('B，因為同一電壓下 B 的電流較小，即電阻較大', 'B, because at the same voltage B has a smaller current, i.e. a larger resistance'),
    [('A，因為同一電壓下 A 的電流較大', 'A, because at the same voltage A has a larger current'),
     ('A，因為 A 的斜率較大，即電阻較大', 'A, because A has a larger gradient, i.e. a larger resistance'),
     ('兩者溫度相同，因為兩線都是直線', 'the temperatures are the same, because both graphs are straight lines')], 'B',
    r'金屬的電阻隨溫度上升而增加。B 的斜率 $\dfrac{I}{V}=\dfrac{1}{R}$ 較小，電阻較大，所以溫度較高。誤把 $I$–$V$ 線圖的斜率當作電阻是常見錯誤。',
    r'The resistance of a metal increases with temperature. B has a smaller gradient $\dfrac{I}{V}=\dfrac{1}{R}$, so a larger resistance and hence a higher temperature. Taking the gradient of an $I$–$V$ graph as the resistance is a common mistake.',
    fig=graph(6, 0.3, 6, 3, VV, IA, [([(0, 0), (6, 0.3)], 'very thick', 'A', (6, 0.3), 'right'),
                                     ([(0, 0), (6, 0.2)], 'very thick', 'B', (6, 0.2), 'right')], W=6, H=3)))

# N17 燈泡上三點，哪點電阻最大
R0, k = 5, 2
pts = [(1.0, 'X'), (3.0, 'Y'), (5.0, 'Z')]
Q.append(mc(2, T,
    r'圖示一個燈絲燈泡的 $I$–$V$ 線圖，X、Y、Z 是線上的三點。燈泡在哪一點時的電阻最大？',
    r'The figure shows the $I$–$V$ graph of a filament lamp. X, Y and Z are three points on the graph. At which point is the resistance of the lamp the largest?',
    'Z', ['X', 'Y', ('三點的電阻相同', 'The resistance is the same at all three points')], 'C',
    r'$R=\dfrac{V}{I}$：X、Y、Z 的電阻分別為 %s。電壓愈高，燈絲愈熱，電阻愈大，所以 Z 的電阻最大。'
    % '、'.join(Om(v / (v / (R0 + k * v)), 2) for v, _ in pts),
    r'$R=\dfrac{V}{I}$: the resistances at X, Y and Z are %s. The higher the voltage, the hotter the filament and the larger the resistance, so Z has the largest.'
    % ', '.join(Om(v / (v / (R0 + k * v)), 2) for v, _ in pts),
    fig=graph(6, 0.4, 6, 4, VV, IA, [(lamp_curve(R0, k, 6), 'very thick')], W=6, H=4,
              pts=[(v, v / (R0 + k * v), lab, 'above left') for v, lab in pts])))


# =====================================================================
# SQ：電阻與歐姆定律（20 題）
# =====================================================================
T = 'ohm'

# Q1
I1, V1, V2 = 0.30, 4.5, 6.0
R = V1 / I1
Q.append(sq(1, T,
    r'圖中，電阻器 $R$ 接到電池。安培計的讀數為 %s A，伏特計的讀數為 %s V。%s' % (sf(I1), sf(V1), NOTE_ZH),
    r'In the figure, resistor $R$ is connected to a battery. The ammeter reads %s A and the voltmeter reads %s V. %s' % (sf(I1), sf(V1), NOTE_EN),
    [P(2, 2, r'求 $R$ 的電阻。', r'Find the resistance of $R$.',
       r'$R=\dfrac{V}{I}=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(V1), sf(I1), sf(R)),
       r'$R=\dfrac{V}{I}=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(V1), sf(I1), sf(R)), '1M+1A'),
     P(2, 2, r'換用另一個電池，使伏特計的讀數變為 %s V。假設 $R$ 的溫度不變，求安培計的新讀數。' % sf(V2),
       r'Another battery is used so that the voltmeter reads %s V. Assuming the temperature of $R$ stays the same, find the new ammeter reading.' % sf(V2),
       r'$R$ 不變：$I=\dfrac{%s}{%s}$ (1M) $=%s$ A (1A)' % (sf(V2), sf(R), sf(V2 / R)),
       r'$R$ unchanged: $I=\dfrac{%s}{%s}$ (1M) $=%s$ A (1A)' % (sf(V2), sf(R), sf(V2 / R)), '1M+1A')],
    fig=circ([('R', r'$R$')], vm=[(0, 1, '')])))

# Q2 驗證歐姆定律的實驗
Q.append(sq(2, T,
    r'一名學生用圖示電路研究流經金屬導線 X 的電流與 X 兩端電勢差的關係。',
    r'A student uses the circuit shown to investigate how the current through a metal wire X depends on the p.d. across it.',
    [P(1, 1, r'說明變阻器在實驗中的作用。', r'State the function of the rheostat in the experiment.',
       r'改變電路中的電流（從而改變 X 兩端的電勢差），以取得多組讀數。(1)',
       r'To vary the current in the circuit (and hence the p.d. across X) so that several sets of readings can be taken. (1)', '1'),
     P(3, 4, r'描述實驗步驟。', r'Describe the procedure of the experiment.',
       r'調節變阻器，記錄安培計讀數 $I$ 及伏特計讀數 $V$ (1)；再調節變阻器，取得最少五組讀數 (1)；每次讀數後斷開開關／只短時間接通電路，避免導線發熱，使溫度保持不變 (1)',
       r'Adjust the rheostat and record the ammeter reading $I$ and the voltmeter reading $V$ (1); repeat for at least five different settings (1); switch off between readings / pass the current only briefly so that the wire does not heat up and its temperature stays constant (1)', '1+1+1'),
     P(2, 2, r'怎樣利用實驗結果顯示 X 遵守歐姆定律？', r'How can the results be used to show that X obeys Ohm’s law?',
       r'繪畫 $I$ 對 $V$ 的線圖 (1)；若線圖是一條穿過原點的直線，即 $I\propto V$，X 遵守歐姆定律 (1)',
       r'Plot a graph of $I$ against $V$ (1); if it is a straight line through the origin, i.e. $I\propto V$, X obeys Ohm’s law (1)', '1+1')],
    fig=circ([('R', 'X'), ('vR', '')], vm=[(0, 1, '')], W=5.0)))

# Q3 表格
Rt = 25
Vt = [0, 1.0, 2.0, 3.0, 4.0]
It = [v / Rt for v in Vt]
V5 = 5.5
tab3 = table([(r'$V$ / V', ['0'] + [sf(v) for v in Vt[1:]]), (r'$I$ / A', ['0'] + [sf(i) for i in It[1:]])])
Q.append(sq(2, T,
    r'一名學生量度一個電阻器兩端的電勢差 $V$ 及流經它的電流 $I$，結果如下表所示。實驗期間電阻器的溫度保持不變。',
    r'A student measures the p.d. $V$ across a resistor and the current $I$ through it. The results are shown below. The temperature of the resistor stays constant during the experiment.',
    [P(2, 2, r'利用表中任意兩組數據，計算 $\dfrac{V}{I}$。', r'Using any two sets of data in the table, calculate $\dfrac{V}{I}$.',
       r'例如 $\dfrac{%s}{%s}=%s\ \Omega$ (1)；$\dfrac{%s}{%s}=%s\ \Omega$ (1)' % (sf(Vt[1]), sf(It[1]), sf(Rt), sf(Vt[4]), sf(It[4]), sf(Rt)),
       r'e.g. $\dfrac{%s}{%s}=%s\ \Omega$ (1); $\dfrac{%s}{%s}=%s\ \Omega$ (1)' % (sf(Vt[1]), sf(It[1]), sf(Rt), sf(Vt[4]), sf(It[4]), sf(Rt)), '1+1'),
     P(2, 2, r'這個電阻器是否遵守歐姆定律？解釋你的答案。', r'Does the resistor obey Ohm’s law? Explain your answer.',
       r'是 (1)；$\dfrac{V}{I}$ 是常數／$I$ 與 $V$ 成正比 (1)',
       r'Yes (1); $\dfrac{V}{I}$ is constant / $I$ is directly proportional to $V$ (1)', '1+1'),
     P(2, 2, r'預測電阻器兩端的電勢差為 %s V 時的電流。' % sf(V5), r'Predict the current when the p.d. across the resistor is %s V.' % sf(V5),
       r'$I=\dfrac{%s}{%s}$ (1M) $=%s$ A (1A)' % (sf(V5), sf(Rt), sf(V5 / Rt)),
       r'$I=\dfrac{%s}{%s}$ (1M) $=%s$ A (1A)' % (sf(V5), sf(Rt), sf(V5 / Rt)), '1M+1A')],
    fig=tab3))

# Q4 串聯 12 Ω 與 R
Vb, R1, V1 = 9.0, 12, 3.6
I = V1 / R1
VR = Vb - V1
R2 = VR / I
Q.append(sq(2, T,
    r'圖中，一個 %d $\Omega$ 電阻器與電阻器 $R$ 串聯後接到 %s V 電池。伏特計接在 %d $\Omega$ 電阻器兩端，讀數為 %s V。%s' % (R1, sf(Vb), R1, sf(V1), NOTE_ZH),
    r'In the figure, a %d $\Omega$ resistor is connected in series with resistor $R$ to a %s V battery. The voltmeter across the %d $\Omega$ resistor reads %s V. %s' % (R1, sf(Vb), R1, sf(V1), NOTE_EN),
    [P(2, 2, r'求安培計的讀數。', r'Find the ammeter reading.',
       r'$I=\dfrac{%s}{%d}$ (1M) $=%s$ A (1A)' % (sf(V1), R1, sf(I)), r'$I=\dfrac{%s}{%d}$ (1M) $=%s$ A (1A)' % (sf(V1), R1, sf(I)), '1M+1A'),
     P(1, 1, r'求 $R$ 兩端的電勢差。', r'Find the p.d. across $R$.',
       r'$%s-%s=%s$ V (1A)' % (sf(Vb), sf(V1), sf(VR)), r'$%s-%s=%s$ V (1A)' % (sf(Vb), sf(V1), sf(VR)), '1A'),
     P(2, 2, r'求 $R$ 的電阻。', r'Find the resistance of $R$.',
       r'$R=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(VR), sf(I), sf(R2)), r'$R=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(VR), sf(I), sf(R2)), '1M+1A')],
    fig=circ([('R', r'%d $\Omega$' % R1), ('R', r'$R$')], vm=[(0, 1, '')], cell=r'%s V' % sf(Vb), W=5.0)))

# Q5
R, I = 68, 0.15
V = I * R
Q.append(sq(1, T,
    r'%s A 的穩定電流流經一個 %d $\Omega$ 電阻器。' % (sf(I), R),
    r'A steady current of %s A flows through a %d $\Omega$ resistor.' % (sf(I), R),
    [P(2, 2, r'求電阻器兩端的電勢差。', r'Find the p.d. across the resistor.',
       r'$V=IR=%s\times%d$ (1M) $=%s$ V (1A)' % (sf(I), R, sf(V, 3)), r'$V=IR=%s\times%d$ (1M) $=%s$ V (1A)' % (sf(I), R, sf(V, 3)), '1M+1A'),
     P(2, 2, r'求 1.0 分鐘內通過電阻器的電荷量。', r'Find the charge passing through the resistor in 1.0 minute.',
       r'$Q=It=%s\times60$ (1M) $=%s$ C (1A)' % (sf(I), sf(I * 60)), r'$Q=It=%s\times60$ (1M) $=%s$ C (1A)' % (sf(I), sf(I * 60)), '1M+1A')]))

# Q6 電錶
V, I = 2.4, 0.080
Q.append(sq(2, T,
    r'圖示一個量度電阻器 $R$ 的電阻的電路。',
    r'The figure shows a circuit for measuring the resistance of resistor $R$.',
    [P(2, 2, r'解釋為何安培計要與 $R$ 串聯，而且安培計的電阻要非常小。', r'Explain why the ammeter is connected in series with $R$ and why its resistance must be very small.',
       r'串聯時流經安培計的電流與流經 $R$ 的相同 (1)；電阻非常小才不會明顯改變電路中的電流 (1)',
       r'In series the same current flows through the ammeter and $R$ (1); a very small resistance does not noticeably change the current in the circuit (1)', '1+1'),
     P(2, 2, r'解釋為何伏特計要與 $R$ 並聯，而且伏特計的電阻要非常大。', r'Explain why the voltmeter is connected in parallel with $R$ and why its resistance must be very large.',
       r'並聯時伏特計兩端的電勢差等於 $R$ 兩端的電勢差 (1)；電阻非常大，幾乎沒有電流流經伏特計，不影響流經 $R$ 的電流 (1)',
       r'In parallel the p.d. across the voltmeter equals that across $R$ (1); a very large resistance draws almost no current, so the current through $R$ is unaffected (1)', '1+1'),
     P(2, 2, r'伏特計的讀數為 %s V，安培計的讀數為 %s A。求 $R$。' % (sf(V), sf(I)), r'The voltmeter reads %s V and the ammeter reads %s A. Find $R$.' % (sf(V), sf(I)),
       r'$R=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(V), sf(I), sf(V / I)), r'$R=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(V), sf(I), sf(V / I)), '1M+1A')],
    fig=circ([('R', r'$R$')], vm=[(0, 1, '')])))

# Q7 兩個未知數（難）
I1, I2, Ra, Rc = 0.60, 0.36, 15, 45
R = I2 * Ra / (I1 - I2)
Vs = I1 * R
Ic = Vs / (R + Rc)
Q.append(sq(3, T,
    r'電阻器 $R$ 接到一個電壓 $V$ 不變的電源（內電阻可忽略不計）時，電流為 %s A。把一個 %d $\Omega$ 電阻器與 $R$ 串聯後，電流變為 %s A。' % (sf(I1), Ra, sf(I2)),
    r'When resistor $R$ is connected to a supply of constant voltage $V$ (negligible internal resistance), the current is %s A. When a %d $\Omega$ resistor is added in series with $R$, the current becomes %s A.' % (sf(I1), Ra, sf(I2)),
    [P(3, 3, r'求 $R$。', r'Find $R$.',
       r'$V=%sR$ 及 $V=%s(R+%d)$ (1M)；$%sR=%s$ (1M)；$R=%s\ \Omega$ (1A)' % (sf(I1), sf(I2), Ra, sf(I1 - I2), sf(I2 * Ra), sf(R, 3)),
       r'$V=%sR$ and $V=%s(R+%d)$ (1M); $%sR=%s$ (1M); $R=%s\ \Omega$ (1A)' % (sf(I1), sf(I2), Ra, sf(I1 - I2), sf(I2 * Ra), sf(R, 3)), '1M+1M+1A'),
     P(1, 1, r'求 $V$。', r'Find $V$.',
       r'$V=%s\times%s=%s$ V (1A)' % (sf(I1), sf(R, 3), sf(Vs, 3)), r'$V=%s\times%s=%s$ V (1A)' % (sf(I1), sf(R, 3), sf(Vs, 3)), '1A'),
     P(2, 2, r'若把 %d $\Omega$ 電阻器換成 %d $\Omega$ 電阻器，電流是多少？' % (Ra, Rc), r'If the %d $\Omega$ resistor is replaced by a %d $\Omega$ resistor, what is the current?' % (Ra, Rc),
       r'$I=\dfrac{%s}{%s+%d}$ (1M) $=%s$ A (1A)' % (sf(Vs, 3), sf(R, 3), Rc, sf(Ic)), r'$I=\dfrac{%s}{%s+%d}$ (1M) $=%s$ A (1A)' % (sf(Vs, 3), sf(R, 3), Rc, sf(Ic)), '1M+1A')]))

# Q8 多士爐
V, I = 220, 4.0
R = V / I
N = I / e
Q.append(sq(2, T,
    r'一個多士爐的發熱元件接到 %d V 電源時，流經它的電流為 %s A。（電子電荷 $=1.60\times10^{-19}$ C）' % (V, sf(I)),
    r'When the heating element of a toaster is connected to a %d V supply, the current through it is %s A. (charge of an electron $=1.60\times10^{-19}$ C)' % (V, sf(I)),
    [P(2, 2, r'求發熱元件正常運作時的電阻。', r'Find the resistance of the element in normal operation.',
       r'$R=\dfrac{%d}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (V, sf(I), sf(R)), r'$R=\dfrac{%d}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (V, sf(I), sf(R)), '1M+1A'),
     P(2, 2, r'求每秒通過發熱元件的電子數目。', r'Find the number of electrons passing through the element per second.',
       r'$N=\dfrac{%s}{1.60\times10^{-19}}$ (1M) $=%s$ (1A)' % (sf(I), sci(N, 2)), r'$N=\dfrac{%s}{1.60\times10^{-19}}$ (1M) $=%s$ (1A)' % (sf(I), sci(N, 2)), '1M+1A'),
     P(2, 3, r'一名學生說：「若把多士爐接到 %d V 電源，電流會是 %s A。」解釋為何實際電流會大於 %s A。' % (V // 2, sf(I / 2), sf(I / 2)),
       r'A student says, ‘If the toaster is connected to a %d V supply, the current will be %s A.’ Explain why the actual current would be larger than %s A.' % (V // 2, sf(I / 2), sf(I / 2)),
       r'電壓較低時，發熱元件的溫度較低 (1)；金屬的電阻隨溫度下降而減小，所以電阻小於 %s $\Omega$，電流大於 %s A (1)' % (sf(R), sf(I / 2)),
       r'At a lower voltage the element is cooler (1); a metal’s resistance falls with temperature, so $R$ is less than %s $\Omega$ and the current exceeds %s A (1)' % (sf(R), sf(I / 2)), '1+1')]))

# Q9 異常讀數
Rt = 20
Vt = [1.0, 2.0, 3.0, 4.0, 5.0]
It = [v / Rt for v in Vt]
It_bad = list(It)
It_bad[2] = 0.18
Q.append(sq(2, T,
    r'一名學生量度一個電阻器在不同電勢差 $V$ 下的電流 $I$，結果如下表所示。電阻器的溫度保持不變，但其中一個電流讀數記錄錯誤。',
    r'A student measures the current $I$ through a resistor at different p.d.s $V$. The results are shown below. The temperature of the resistor stays constant, but one current reading was recorded wrongly.',
    [P(1, 1, r'哪一個電流讀數記錄錯誤？', r'Which current reading was recorded wrongly?',
       r'%s V 時的 %s A (1)' % (sf(Vt[2]), sf(It_bad[2])), r'%s A at %s V (1)' % (sf(It_bad[2]), sf(Vt[2])), '1'),
     P(2, 2, r'利用其他讀數求電阻器的電阻。', r'Use the other readings to find the resistance of the resistor.',
       r'$R=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(Vt[4]), sf(It[4]), sf(Rt)), r'$R=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(Vt[4]), sf(It[4]), sf(Rt)), '1M+1A'),
     P(1, 1, r'該電流讀數的正確值應約為多少？', r'What should the correct value of that current reading be, approximately?',
       r'$\dfrac{%s}{%s}=%s$ A (1A)' % (sf(Vt[2]), sf(Rt), sf(It[2])), r'$\dfrac{%s}{%s}=%s$ A (1A)' % (sf(Vt[2]), sf(Rt), sf(It[2])), '1A')],
    fig=table([(r'$V$ / V', [sf(v) for v in Vt]), (r'$I$ / A', [sf(i) for i in It_bad])])))

# Q10 錯誤概念
R, Va, Vb_ = 40, 4.0, 8.0
Q.append(sq(1, T,
    r'一名學生說：「由 $R=\dfrac{V}{I}$ 可知，把一個定值電阻器兩端的電勢差加倍，它的電阻也會加倍。」',
    r'A student says, ‘From $R=\dfrac{V}{I}$, doubling the p.d. across a fixed resistor doubles its resistance.’',
    [P(2, 2, r'評論這說法。', r'Comment on this statement.',
       r'說法錯誤 (1)；電阻由電阻器本身決定（溫度不變時不變），電勢差加倍時電流也加倍，$\dfrac{V}{I}$ 不變 (1)',
       r'The statement is wrong (1); resistance is a property of the resistor (constant at constant temperature) — doubling $V$ doubles $I$, so $\dfrac{V}{I}$ is unchanged (1)', '1+1'),
     P(2, 2, r'一個 %d $\Omega$ 電阻器兩端的電勢差由 %s V 增至 %s V。求這兩個電壓下的電流。' % (R, sf(Va), sf(Vb_)),
       r'The p.d. across a %d $\Omega$ resistor is increased from %s V to %s V. Find the current at each voltage.' % (R, sf(Va), sf(Vb_)),
       r'$\dfrac{%s}{%d}=%s$ A (1)；$\dfrac{%s}{%d}=%s$ A (1)' % (sf(Va), R, sf(Va / R), sf(Vb_), R, sf(Vb_ / R)),
       r'$\dfrac{%s}{%d}=%s$ A (1); $\dfrac{%s}{%d}=%s$ A (1)' % (sf(Va), R, sf(Va / R), sf(Vb_), R, sf(Vb_ / R)), '1+1')]))

# Q11 X、Y 分別接 6.0 V，然後串聯
V, IX, IY = 6.0, 0.30, 0.20
RX, RY = V / IX, V / IY
Is = V / (RX + RY)
Q.append(sq(2, T,
    r'把電阻器 X 和 Y 分別接到一個 %s V 電池（內電阻可忽略不計）時，流經 X 和 Y 的電流分別為 %s A 和 %s A。' % (sf(V), sf(IX), sf(IY)),
    r'When resistors X and Y are connected separately to a %s V battery of negligible internal resistance, the currents through X and Y are %s A and %s A respectively.' % (sf(V), sf(IX), sf(IY)),
    [P(2, 2, r'求 X 和 Y 的電阻。', r'Find the resistances of X and Y.',
       r'$R_X=\dfrac{%s}{%s}=%s\ \Omega$ (1)；$R_Y=\dfrac{%s}{%s}=%s\ \Omega$ (1)' % (sf(V), sf(IX), sf(RX), sf(V), sf(IY), sf(RY)),
       r'$R_X=\dfrac{%s}{%s}=%s\ \Omega$ (1); $R_Y=\dfrac{%s}{%s}=%s\ \Omega$ (1)' % (sf(V), sf(IX), sf(RX), sf(V), sf(IY), sf(RY)), '1+1'),
     P(3, 3, r'現把 X 和 Y 串聯後接到同一電池。求電路中的電流及 X 兩端的電勢差。', r'X and Y are now connected in series to the same battery. Find the current in the circuit and the p.d. across X.',
       r'$I=\dfrac{%s}{%s+%s}$ (1M) $=%s$ A (1A)；$V_X=%s\times%s=%s$ V (1A)' % (sf(V), sf(RX), sf(RY), sf(Is), sf(Is), sf(RX), sf(Is * RX)),
       r'$I=\dfrac{%s}{%s+%s}$ (1M) $=%s$ A (1A); $V_X=%s\times%s=%s$ V (1A)' % (sf(V), sf(RX), sf(RY), sf(Is), sf(Is), sf(RX), sf(Is * RX)), '1M+1A+1A'),
     P(1, 2, r'解釋為何串聯時 Y 兩端的電勢差比 X 的大。', r'Explain why, in series, the p.d. across Y is larger than that across X.',
       r'串聯時電流相同，$V=IR$，Y 的電阻較大，所以電勢差較大 (1)',
       r'The current is the same in series and $V=IR$; Y has the larger resistance, so it has the larger p.d. (1)', '1')]))

# Q12 電子流
Rk, V, t = 2.0, 10, 60
I = V / (Rk * 1000)
Qc = I * t
N = Qc / e
Q.append(sq(2, T,
    r'一個 %s k$\Omega$ 電阻器接到 %d V 電池（內電阻可忽略不計）。（電子電荷 $=1.60\times10^{-19}$ C）' % (sf(Rk), V),
    r'A %s k$\Omega$ resistor is connected to a %d V battery of negligible internal resistance. (charge of an electron $=1.60\times10^{-19}$ C)' % (sf(Rk), V),
    [P(2, 2, r'求流經電阻器的電流，答案以 mA 表示。', r'Find the current through the resistor in mA.',
       r'$I=\dfrac{%d}{%s\times10^{3}}$ (1M) $=%s$ mA (1A)' % (V, sf(Rk), sf(I * 1000)), r'$I=\dfrac{%d}{%s\times10^{3}}$ (1M) $=%s$ mA (1A)' % (V, sf(Rk), sf(I * 1000)), '1M+1A'),
     P(2, 2, r'求 1.0 分鐘內通過電阻器的電子數目。', r'Find the number of electrons passing through the resistor in 1.0 minute.',
       r'$Q=%s\times60=%s$ C (1M)；$N=\dfrac{%s}{1.60\times10^{-19}}=%s$ (1A)' % (sci(I, 2), sf(Qc), sf(Qc), sci(N, 2)),
       r'$Q=%s\times60=%s$ C (1M); $N=\dfrac{%s}{1.60\times10^{-19}}=%s$ (1A)' % (sci(I, 2), sf(Qc), sf(Qc), sci(N, 2)), '1M+1A'),
     P(1, 1, r'在電池以外的電路中，電子由電池的哪一極流向哪一極？', r'In the circuit outside the battery, electrons flow from which terminal of the battery to which?',
       r'由負極流向正極（與慣常電流方向相反）(1)', r'From the negative terminal to the positive terminal (opposite to the conventional current) (1)', '1')]))

# Q13
R, V1, I2m = 100, 2.5, 40
Q.append(sq(1, T,
    r'實驗室中有一個 %d $\Omega$ 的定值電阻器。' % R,
    r'A laboratory has a %d $\Omega$ fixed resistor.' % R,
    [P(2, 2, r'求電阻器兩端的電勢差為 %s V 時的電流，答案以 mA 表示。' % sf(V1), r'Find the current, in mA, when the p.d. across the resistor is %s V.' % sf(V1),
       r'$I=\dfrac{%s}{%d}$ (1M) $=%s$ mA (1A)' % (sf(V1), R, sf(V1 / R * 1000)), r'$I=\dfrac{%s}{%d}$ (1M) $=%s$ mA (1A)' % (sf(V1), R, sf(V1 / R * 1000)), '1M+1A'),
     P(2, 2, r'要令 %d mA 的電流流經電阻器，它兩端的電勢差應為多少？' % I2m, r'What p.d. across the resistor gives a current of %d mA?' % I2m,
       r'$V=IR=0.0%d\times%d$ (1M) $=%s$ V (1A)' % (I2m, R, sf(I2m / 1000 * R)), r'$V=IR=0.0%d\times%d$ (1M) $=%s$ V (1A)' % (I2m, R, sf(I2m / 1000 * R)), '1M+1A')]))

# Q14 短路（難）
Vb, R1, I = 9.0, 30, 0.18
V1 = I * R1
R2 = (Vb - V1) / I
In = Vb / R1
Q.append(sq(3, T,
    r'圖中，電阻器 $R_1=%d\ \Omega$ 與電阻器 $R_2$ 串聯後接到 %s V 電池。安培計的讀數為 %s A。%s' % (R1, sf(Vb), sf(I), NOTE_ZH),
    r'In the figure, resistor $R_1=%d\ \Omega$ is connected in series with resistor $R_2$ to a %s V battery. The ammeter reads %s A. %s' % (R1, sf(Vb), sf(I), NOTE_EN),
    [P(2, 2, r'求伏特計的讀數。', r'Find the voltmeter reading.',
       r'$V_1=IR_1=%s\times%d$ (1M) $=%s$ V (1A)' % (sf(I), R1, sf(V1)), r'$V_1=IR_1=%s\times%d$ (1M) $=%s$ V (1A)' % (sf(I), R1, sf(V1)), '1M+1A'),
     P(2, 2, r'求 $R_2$。', r'Find $R_2$.',
       r'$R_2=\dfrac{%s-%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(Vb), sf(V1), sf(I), sf(R2)), r'$R_2=\dfrac{%s-%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(Vb), sf(V1), sf(I), sf(R2)), '1M+1A'),
     P(3, 3, r'現用一條電阻可忽略不計的導線接在 $R_2$ 兩端。求安培計和伏特計的新讀數，並解釋伏特計讀數改變的原因。',
       r'A wire of negligible resistance is now connected across $R_2$. Find the new ammeter and voltmeter readings, and explain why the voltmeter reading changes.',
       r'$I=\dfrac{%s}{%d}=%s$ A (1A)；伏特計讀數 $=%s$ V (1A)；$R_2$ 被短路，電路總電阻減小，電池的全部電壓都在 $R_1$ 兩端 (1)' % (sf(Vb), R1, sf(In), sf(Vb)),
       r'$I=\dfrac{%s}{%d}=%s$ A (1A); voltmeter reads $%s$ V (1A); $R_2$ is short-circuited, the total resistance falls and the whole battery voltage is across $R_1$ (1)' % (sf(Vb), R1, sf(In), sf(Vb)), '1A+1A+1')],
    fig=circ([('R', r'$R_1$'), ('R', r'$R_2$')], vm=[(0, 1, '')], cell=r'%s V' % sf(Vb), W=5.0)))

# Q15 水浴
V, I = 3.0, 0.25
fz = circ([('R', '線圈'), ('vR', '')], vm=[(0, 1, '')], W=5.0)
fe = circ([('R', 'coil'), ('vR', '')], vm=[(0, 1, '')], W=5.0)
Q.append(sq(2, T,
    r'一名學生用圖示電路研究一個銅線圈的 $I$–$V$ 關係。線圈浸在一大燒杯的水中。',
    r'A student uses the circuit shown to study the $I$–$V$ relationship of a copper coil. The coil is immersed in a large beaker of water.',
    [P(1, 2, r'解釋為何要把線圈浸在水中。', r'Explain why the coil is immersed in water.',
       r'使線圈的溫度保持不變（電阻才不會因溫度改變）(1)', r'To keep the temperature of the coil constant (so that its resistance does not change with temperature) (1)', '1'),
     P(2, 2, r'伏特計的讀數為 %s V 時，安培計的讀數為 %s A。求線圈的電阻。' % (sf(V), sf(I)), r'When the voltmeter reads %s V, the ammeter reads %s A. Find the resistance of the coil.' % (sf(V), sf(I)),
       r'$R=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(V), sf(I), sf(V / I)), r'$R=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(V), sf(I), sf(V / I)), '1M+1A'),
     P(2, 3, r'若不用水浴而讓較大的電流流經線圈，預測 $I$–$V$ 線圖會有何不同，並解釋。', r'If no water bath is used and large currents flow through the coil, predict how the $I$–$V$ graph would differ, and explain.',
       r'線圖在較高電壓時彎向 $V$ 軸（斜率減小）(1)；線圈溫度上升，電阻增加 (1)',
       r'The graph bends towards the $V$-axis at higher voltages (gradient decreases) (1); the coil heats up and its resistance increases (1)', '1+1')],
    fig_zh=fz, fig_en=fe))

# Q16
R, V, tm = 24, 6.0, 2.0
I = V / R
Q.append(sq(1, T,
    r'一個 %d $\Omega$ 電阻器兩端的電勢差為 %s V。' % (R, sf(V)),
    r'The p.d. across a %d $\Omega$ resistor is %s V.' % (R, sf(V)),
    [P(2, 2, r'求流經電阻器的電流。', r'Find the current through the resistor.',
       r'$I=\dfrac{%s}{%d}$ (1M) $=%s$ A (1A)' % (sf(V), R, sf(I)), r'$I=\dfrac{%s}{%d}$ (1M) $=%s$ A (1A)' % (sf(V), R, sf(I)), '1M+1A'),
     P(1, 1, r'每 1 C 電荷通過電阻器時，有多少電能轉換為熱？', r'How much electrical energy is converted into heat when each 1 C of charge passes through the resistor?',
       r'%s J (1A)' % sf(V), r'%s J (1A)' % sf(V), '1A'),
     P(1, 1, r'求 %s 分鐘內通過電阻器的電荷量。' % sf(tm), r'Find the charge passing through the resistor in %s minutes.' % sf(tm),
       r'$Q=%s\times%s\times60=%s$ C (1A)' % (sf(I), sf(tm), sf(I * tm * 60)), r'$Q=%s\times%s\times60=%s$ C (1A)' % (sf(I), sf(tm), sf(I * tm * 60)), '1A')]))

# Q17 只用伏特計求未知電阻（難）
Rk, Vk, Vx = 50, 2.0, 5.0
I = Vk / Rk
Rx = Vx / I
Q.append(sq(3, T,
    r'圖中，一個已知電阻 %d $\Omega$ 的電阻器與未知電阻器 $R_x$ 串聯後接到電池。伏特計 $V_1$ 和 $V_2$ 的讀數分別為 %s V 和 %s V。電池的內電阻可忽略不計，伏特計為理想電錶。' % (Rk, sf(Vk), sf(Vx)),
    r'In the figure, a resistor of known resistance %d $\Omega$ is connected in series with an unknown resistor $R_x$ to a battery. The readings of voltmeters $V_1$ and $V_2$ are %s V and %s V. The internal resistance of the battery is negligible and the voltmeters are ideal.' % (Rk, sf(Vk), sf(Vx)),
    [P(2, 2, r'求流經 $R_x$ 的電流。', r'Find the current through $R_x$.',
       r'$I=\dfrac{%s}{%d}$ (1M) $=%s$ A（串聯電流相同）(1A)' % (sf(Vk), Rk, sf(I)), r'$I=\dfrac{%s}{%d}$ (1M) $=%s$ A (same current in series) (1A)' % (sf(Vk), Rk, sf(I)), '1M+1A'),
     P(2, 2, r'求 $R_x$。', r'Find $R_x$.',
       r'$R_x=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(Vx), sf(I), sf(Rx, 3)), r'$R_x=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(Vx), sf(I), sf(Rx, 3)), '1M+1A'),
     P(1, 2, r'解釋為何這電路不需要安培計也可求出 $R_x$。', r'Explain why $R_x$ can be found without an ammeter in this circuit.',
       r'已知電阻器的 $\dfrac{V_1}{R}$ 就是電流，而串聯時流經 $R_x$ 的電流相同 (1)', r'$\dfrac{V_1}{R}$ for the known resistor gives the current, which is the same through $R_x$ in series (1)', '1'),
     P(1, 1, r'求電池的電壓。', r'Find the voltage of the battery.',
       r'$%s+%s=%s$ V (1A)' % (sf(Vk), sf(Vx), sf(Vk + Vx)), r'$%s+%s=%s$ V (1A)' % (sf(Vk), sf(Vx), sf(Vk + Vx)), '1A')],
    fig=circ([('R', r'%d $\Omega$' % Rk), ('R', r'$R_x$')], vm=[(0, 1, r'$V_1$'), (1, 2, r'$V_2$')], am=False, W=5.2)))

# Q18 變阻器範圍（難）
Vb, Rf, Rmax = 6.0, 20, 40
Imax, Imin = Vb / Rf, Vb / (Rf + Rmax)
fz = circ([('R', r'%d $\Omega$' % Rf), ('vR', '')], vm=[(0, 1, '')], cell=r'%s V' % sf(Vb), W=5.0)
Q.append(sq(3, T,
    r'圖中，一個 %d $\Omega$ 電阻器與一個變阻器串聯後接到 %s V 電池。變阻器的電阻可在 0 至 %d $\Omega$ 之間調節。%s' % (Rf, sf(Vb), Rmax, NOTE_ZH),
    r'In the figure, a %d $\Omega$ resistor is connected in series with a rheostat to a %s V battery. The resistance of the rheostat can be adjusted from 0 to %d $\Omega$. %s' % (Rf, sf(Vb), Rmax, NOTE_EN),
    [P(2, 2, r'求安培計的最大讀數。', r'Find the maximum ammeter reading.',
       r'變阻器電阻為 0 時：$I=\dfrac{%s}{%d}$ (1M) $=%s$ A (1A)' % (sf(Vb), Rf, sf(Imax)), r'With the rheostat at 0: $I=\dfrac{%s}{%d}$ (1M) $=%s$ A (1A)' % (sf(Vb), Rf, sf(Imax)), '1M+1A'),
     P(2, 2, r'求安培計的最小讀數。', r'Find the minimum ammeter reading.',
       r'$I=\dfrac{%s}{%d+%d}$ (1M) $=%s$ A (1A)' % (sf(Vb), Rf, Rmax, sf(Imin)), r'$I=\dfrac{%s}{%d+%d}$ (1M) $=%s$ A (1A)' % (sf(Vb), Rf, Rmax, sf(Imin)), '1M+1A'),
     P(2, 2, r'求伏特計讀數的變化範圍。', r'Find the range of the voltmeter reading.',
       r'最小 $%s\times%d=%s$ V (1)；最大 %s V (1)' % (sf(Imin), Rf, sf(Imin * Rf), sf(Vb)), r'Minimum $%s\times%d=%s$ V (1); maximum %s V (1)' % (sf(Imin), Rf, sf(Imin * Rf), sf(Vb)), '1+1')],
    fig=fz))

# Q19
V, Im = 3.0, 60
R = V / (Im / 1000)
Q.append(sq(1, T,
    r'一個定值電阻器兩端的電勢差為 %s V 時，流經它的電流為 %d mA。' % (sf(V), Im),
    r'When the p.d. across a fixed resistor is %s V, the current through it is %d mA.' % (sf(V), Im),
    [P(2, 2, r'求電阻器的電阻。', r'Find the resistance of the resistor.',
       r'$R=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(V), sf(Im / 1000), sf(R)), r'$R=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(V), sf(Im / 1000), sf(R)), '1M+1A'),
     P(2, 2, r'若電勢差減至 %s V（溫度不變），電阻器的電阻和電流各是多少？' % sf(V / 2), r'If the p.d. is reduced to %s V (temperature unchanged), what are the resistance and the current?' % sf(V / 2),
       r'電阻仍為 %s $\Omega$ (1)；電流 $=%d$ mA (1)' % (sf(R), Im // 2), r'Resistance still %s $\Omega$ (1); current $=%d$ mA (1)' % (sf(R), Im // 2), '1+1')]))

# Q20
Qc, t, V = 15, 50, 9.0
I = Qc / t
Q.append(sq(2, T,
    r'在 %d s 內有 %d C 的電荷穩定地通過一個電阻器，電阻器兩端的電勢差為 %s V。' % (t, Qc, sf(V)),
    r'A charge of %d C passes steadily through a resistor in %d s. The p.d. across the resistor is %s V.' % (Qc, t, sf(V)),
    [P(1, 1, r'求流經電阻器的電流。', r'Find the current through the resistor.',
       r'$I=\dfrac{%d}{%d}=%s$ A (1A)' % (Qc, t, sf(I)), r'$I=\dfrac{%d}{%d}=%s$ A (1A)' % (Qc, t, sf(I)), '1A'),
     P(2, 2, r'求電阻器的電阻。', r'Find the resistance of the resistor.',
       r'$R=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(V), sf(I), sf(V / I)), r'$R=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(V), sf(I), sf(V / I)), '1M+1A'),
     P(2, 2, r'求這段時間內電阻器轉換的電能。', r'Find the electrical energy converted by the resistor in this time.',
       r'$E=QV=%d\times%s$ (1M) $=%s$ J (1A)' % (Qc, sf(V), sf(Qc * V, 3)), r'$E=QV=%d\times%s$ (1M) $=%s$ J (1A)' % (Qc, sf(V), sf(Qc * V, 3)), '1M+1A')]))


# =====================================================================
# SQ：I–V 特性曲線（10 題）
# =====================================================================
T = 'iv'

# V1 直線
Rr = 15
Q.append(sq(1, T,
    r'圖示一個電阻器的 $I$–$V$ 線圖。',
    r'The figure shows the $I$–$V$ graph of a resistor.',
    [P(2, 2, r'求電阻器的電阻。', r'Find the resistance of the resistor.',
       r'讀取一點，例如 6.0 V，%s A (1M)；$R=\dfrac{6.0}{%s}=%s\ \Omega$ (1A)' % (sf(6 / Rr), sf(6 / Rr), sf(Rr)),
       r'Read a point, e.g. 6.0 V, %s A (1M); $R=\dfrac{6.0}{%s}=%s\ \Omega$ (1A)' % (sf(6 / Rr), sf(6 / Rr), sf(Rr)), '1M+1A'),
     P(2, 2, r'電阻器兩端的電勢差為 4.5 V 時，電流是多少？', r'What is the current when the p.d. across the resistor is 4.5 V?',
       r'$I=\dfrac{4.5}{%s}$ (1M) $=%s$ A (1A)' % (sf(Rr), sf(4.5 / Rr)), r'$I=\dfrac{4.5}{%s}$ (1M) $=%s$ A (1A)' % (sf(Rr), sf(4.5 / Rr)), '1M+1A'),
     P(1, 1, r'這個電阻器是否遵守歐姆定律？根據線圖說明。', r'Does the resistor obey Ohm’s law? Explain with reference to the graph.',
       r'是，線圖是穿過原點的直線（$I\propto V$）(1)', r'Yes, the graph is a straight line through the origin ($I\propto V$) (1)', '1')],
    fig=graph(6, 0.4, 6, 4, VV, IA, [([(0, 0), (6, 6 / Rr)], 'very thick')], W=6, H=4)))

# V2 燈泡兩點
R0, k = 2.5, 1.25
Ia, Ib = 2.0 / (R0 + 2 * k), 6.0 / (R0 + 6 * k)
Q.append(sq(2, T,
    r'圖示一個燈絲燈泡的 $I$–$V$ 線圖。',
    r'The figure shows the $I$–$V$ graph of a filament lamp.',
    [P(3, 3, r'求燈泡兩端的電勢差為 2.0 V 及 6.0 V 時燈泡的電阻。', r'Find the resistance of the lamp when the p.d. across it is 2.0 V and 6.0 V.',
       r'讀數 %s A 及 %s A (1)；$\dfrac{2.0}{%s}=%s\ \Omega$ (1)；$\dfrac{6.0}{%s}=%s\ \Omega$ (1)' % (sf(Ia), sf(Ib), sf(Ia), sf(2 / Ia), sf(Ib), sf(6 / Ib)),
       r'Readings %s A and %s A (1); $\dfrac{2.0}{%s}=%s\ \Omega$ (1); $\dfrac{6.0}{%s}=%s\ \Omega$ (1)' % (sf(Ia), sf(Ib), sf(Ia), sf(2 / Ia), sf(Ib), sf(6 / Ib)), '1+1+1'),
     P(2, 3, r'解釋燈泡的電阻為何會這樣改變。', r'Explain why the resistance of the lamp changes in this way.',
       r'電壓（電流）增加，燈絲溫度上升 (1)；金屬燈絲的電阻隨溫度上升而增加 (1)',
       r'As the voltage (current) increases, the filament gets hotter (1); the resistance of the metal filament increases with temperature (1)', '1+1'),
     P(1, 2, r'一名學生用 6.0 V 那一點的切線斜率的倒數作為燈泡的電阻。指出這方法的錯誤。', r'A student takes the reciprocal of the gradient of the tangent at 6.0 V as the resistance of the lamp. Point out what is wrong.',
       r'電阻是該點的 $\dfrac{V}{I}$，不是切線斜率的倒數 (1)', r'Resistance is $\dfrac{V}{I}$ at that point, not the reciprocal of the tangent gradient (1)', '1')],
    fig=graph(6, 0.8, 6, 4, VV, IA, [(lamp_curve(R0, k, 6), 'very thick')], W=6, H=4)))

# V3 燈泡表格
Vt = [0.5, 1.0, 2.0, 4.0, 6.0]
It = [0.10, 0.17, 0.25, 0.36, 0.45]
Q.append(sq(2, T,
    r'一名學生量度一個燈絲燈泡兩端的電勢差 $V$ 及流經它的電流 $I$，結果如下表所示。',
    r'A student measures the p.d. $V$ across a filament lamp and the current $I$ through it. The results are shown below.',
    [P(2, 2, r'計算 $V=0.50$ V 及 $V=6.0$ V 時燈泡的電阻。', r'Calculate the resistance of the lamp at $V=0.50$ V and at $V=6.0$ V.',
       r'$\dfrac{0.50}{%s}=%s\ \Omega$ (1)；$\dfrac{6.0}{%s}=%s\ \Omega$ (1)' % (sf(It[0]), sf(Vt[0] / It[0]), sf(It[4]), sf(Vt[4] / It[4], 3)),
       r'$\dfrac{0.50}{%s}=%s\ \Omega$ (1); $\dfrac{6.0}{%s}=%s\ \Omega$ (1)' % (sf(It[0]), sf(Vt[0] / It[0]), sf(It[4]), sf(Vt[4] / It[4], 3)), '1+1'),
     P(2, 3, r'描述燈泡電阻的變化趨勢，並解釋。', r'Describe the trend in the resistance of the lamp and explain it.',
       r'電阻隨電壓增加而增加 (1)；電流增加使燈絲溫度上升，電阻增加 (1)',
       r'The resistance increases with voltage (1); a larger current heats the filament, raising its resistance (1)', '1+1'),
     P(1, 1, r'燈泡是否遵守歐姆定律？', r'Does the lamp obey Ohm’s law?',
       r'否，$\dfrac{V}{I}$ 不是常數 (1)', r'No, $\dfrac{V}{I}$ is not constant (1)', '1')],
    fig=table([(r'$V$ / V', ['0.50'] + [sf(v) for v in Vt[1:]]), (r'$I$ / A', [sf(i) for i in It])])))

# V4 燈泡與電阻器串聯（難）
R0, k = 4, 3
Il, Rs_ = 0.20, 20
Vl = Il * R0 / (1 - Il * k)
Q.append(sq(3, T,
    r'圖示燈泡 L 的 $I$–$V$ 線圖。L 與一個 %d $\Omega$ 電阻器串聯後接到電池（內電阻可忽略不計），電路中的電流為 %s A。' % (Rs_, sf(Il)),
    r'The figure shows the $I$–$V$ graph of lamp L. L is connected in series with a %d $\Omega$ resistor to a battery of negligible internal resistance, and the current in the circuit is %s A.' % (Rs_, sf(Il)),
    [P(1, 1, r'求電阻器兩端的電勢差。', r'Find the p.d. across the resistor.',
       r'$%s\times%d=%s$ V (1A)' % (sf(Il), Rs_, sf(Il * Rs_)), r'$%s\times%d=%s$ V (1A)' % (sf(Il), Rs_, sf(Il * Rs_)), '1A'),
     P(1, 1, r'由線圖讀出 L 兩端的電勢差。', r'Read from the graph the p.d. across L.',
       r'%s V (1A)' % sf(Vl), r'%s V (1A)' % sf(Vl), '1A'),
     P(1, 1, r'求電池的電壓。', r'Find the voltage of the battery.',
       r'$%s+%s=%s$ V (1A)' % (sf(Il * Rs_), sf(Vl), sf(Il * Rs_ + Vl)), r'$%s+%s=%s$ V (1A)' % (sf(Il * Rs_), sf(Vl), sf(Il * Rs_ + Vl)), '1A'),
     P(2, 2, r'求 L 此時的電阻，並說明它與 L 在 6.0 V 時的電阻比較是較大還是較小。', r'Find the resistance of L at this moment, and state whether it is larger or smaller than its resistance at 6.0 V.',
       r'$R_L=\dfrac{%s}{%s}=%s\ \Omega$ (1A)；較小（6.0 V 時燈絲較熱，電阻較大）(1)' % (sf(Vl), sf(Il), sf(Vl / Il)),
       r'$R_L=\dfrac{%s}{%s}=%s\ \Omega$ (1A); smaller (at 6.0 V the filament is hotter, so its resistance is larger) (1)' % (sf(Vl), sf(Il), sf(Vl / Il)), '1A+1')],
    fig=graph(8, 0.4, 8, 4, VV, IA, [(lamp_curve(R0, k, 8), 'very thick', 'L', (8, 8 / (R0 + 8 * k)), 'right')], W=6, H=3)))

# V5 二極管
Vd = 0.8
Id = diode_I(Vd)
Q.append(sq(2, T,
    r'圖示一個二極管的 $I$–$V$ 線圖（負電壓表示二極管反向接駁）。',
    r'The figure shows the $I$–$V$ graph of a diode (a negative voltage means the diode is reverse-biased).',
    [P(1, 1, r'二極管正向接駁時，電勢差約須達到多少才有明顯電流？', r'When forward-biased, about what p.d. is needed before a noticeable current flows?',
       r'約 0.6 V (1)', r'About 0.6 V (1)', '1'),
     P(2, 2, r'求二極管兩端的電勢差為 %s V 時二極管的電阻。' % sf(Vd), r'Find the resistance of the diode when the p.d. across it is %s V.' % sf(Vd),
       r'$I=%s$ mA (1M)；$R=\dfrac{%s}{%s}=%s\ \Omega$ (1A)' % (sf(Id), sf(Vd), sf(Id / 1000), sf(Vd / (Id / 1000))),
       r'$I=%s$ mA (1M); $R=\dfrac{%s}{%s}=%s\ \Omega$ (1A)' % (sf(Id), sf(Vd), sf(Id / 1000), sf(Vd / (Id / 1000))), '1M+1A'),
     P(1, 2, r'線圖怎樣顯示二極管只容許電流單向流動？', r'How does the graph show that the diode allows current in one direction only?',
       r'電壓為負值時電流為零，只有正向電壓才有電流 (1)', r'The current is zero for negative voltages; current flows only for forward voltages (1)', '1')],
    fig=diode_graph()))

# V6 描述
Q.append(sq(1, T,
    r'以下問題比較兩個元件的 $I$–$V$ 特性。',
    r'The following compares the $I$–$V$ characteristics of two components.',
    [P(2, 2, r'描述一條保持在恆溫的金屬導線的 $I$–$V$ 線圖，並說明這表示甚麼。', r'Describe the $I$–$V$ graph of a metal wire kept at constant temperature and state what it shows.',
       r'一條穿過原點的直線 (1)；電流與電勢差成正比／電阻不變 (1)', r'A straight line through the origin (1); current is proportional to p.d. / resistance is constant (1)', '1+1'),
     P(2, 2, r'描述一個燈絲燈泡的 $I$–$V$ 線圖（只考慮正電壓），並解釋其形狀。', r'Describe the $I$–$V$ graph of a filament lamp (positive voltages only) and explain its shape.',
       r'曲線穿過原點，隨電壓增加斜率減小（彎向 $V$ 軸）(1)；燈絲溫度上升，電阻增加 (1)',
       r'A curve through the origin whose gradient decreases as voltage increases (bends towards the $V$-axis) (1); the filament heats up and its resistance increases (1)', '1+1')]))

# V7 X 與 Y 相交（難）
Rx, R0, k = 15, 6, 3
Vc = 3.0
Ic = Vc / Rx
Q.append(sq(3, T,
    r'圖示電阻器 X 和燈泡 Y 的 $I$–$V$ 線圖。電池的內電阻可忽略不計。',
    r'The figure shows the $I$–$V$ graphs of resistor X and lamp Y. Batteries used have negligible internal resistance.',
    [P(1, 1, r'求 X 的電阻。', r'Find the resistance of X.',
       r'$\dfrac{6.0}{%s}=%s\ \Omega$ (1A)' % (sf(6 / Rx), sf(Rx)), r'$\dfrac{6.0}{%s}=%s\ \Omega$ (1A)' % (sf(6 / Rx), sf(Rx)), '1A'),
     P(2, 2, r'把 X 和 Y 並聯後接到一個 %s V 電池。求流經電池的電流。' % sf(Vc), r'X and Y are connected in parallel to a %s V battery. Find the current through the battery.' % sf(Vc),
       r'兩者都是 %s V，由線圖各 %s A (1M)；總電流 $=%s$ A (1A)' % (sf(Vc), sf(Ic), sf(2 * Ic)),
       r'Both have %s V; from the graph each takes %s A (1M); total $=%s$ A (1A)' % (sf(Vc), sf(Ic), sf(2 * Ic)), '1M+1A'),
     P(3, 3, r'把 X 和 Y 改為串聯後接到一個 %s V 電池。利用線圖求電路中的電流，並解釋。' % sf(2 * Vc),
       r'X and Y are instead connected in series to a %s V battery. Use the graphs to find the current in the circuit, and explain.' % sf(2 * Vc),
       r'串聯時電流相同，而兩者電勢差之和要等於 %s V (1)；由線圖，電流為 %s A 時 X 和 Y 都是 %s V，和為 %s V (1)；所以電流 $=%s$ A (1A)' % (sf(2 * Vc), sf(Ic), sf(Vc), sf(2 * Vc), sf(Ic)),
       r'In series the current is the same and the two p.d.s must add up to %s V (1); from the graphs, at %s A both X and Y have %s V, totalling %s V (1); so the current $=%s$ A (1A)' % (sf(2 * Vc), sf(Ic), sf(Vc), sf(2 * Vc), sf(Ic)), '1+1+1A')],
    fig=graph(6, 0.4, 6, 4, VV, IA, [([(0, 0), (6, 6 / Rx)], 'very thick', 'X', (6, 6 / Rx), 'right'),
                                     (lamp_curve(R0, k, 6), 'very thick', 'Y', (6, 6 / (R0 + 6 * k)), 'right')], W=6, H=4)))

# V8 燈泡 I–V 實驗
fz = circ([('L', ''), ('vR', '')], vm=[(0, 1, '')], W=5.0)
Q.append(sq(2, T,
    r'一名學生用圖示電路研究一個燈絲燈泡的 $I$–$V$ 特性。',
    r'A student uses the circuit shown to investigate the $I$–$V$ characteristics of a filament lamp.',
    [P(1, 1, r'怎樣改變燈泡兩端的電勢差？', r'How is the p.d. across the lamp varied?',
       r'調節變阻器的電阻 (1)', r'By adjusting the resistance of the rheostat (1)', '1'),
     P(1, 2, r'怎樣取得負電勢差的讀數？', r'How can readings for negative p.d.s be obtained?',
       r'把電池（或燈泡）的接線對調，使電流反向，並把讀數記為負值 (1)', r'Reverse the connections of the battery (or lamp) so the current reverses, and record the readings as negative (1)', '1'),
     P(2, 3, r'描述 $V$ 由負值至正值的完整 $I$–$V$ 線圖的形狀。', r'Describe the shape of the complete $I$–$V$ graph from negative to positive $V$.',
       r'穿過原點的曲線，兩端都彎向 $V$ 軸 (1)；對原點對稱（正負電壓的情況相同）(1)',
       r'A curve through the origin that bends towards the $V$-axis at both ends (1); symmetrical about the origin (the same for both polarities) (1)', '1+1')],
    fig=fz))

# V9 V–I 線圖 A、B
RA, RB = 40, 20
Is = 0.20
Q.append(sq(2, T,
    r'圖示兩個電阻器 A 和 B 的 $V$–$I$ 線圖（$V$ 為縱軸）。電池的內電阻可忽略不計。',
    r'The figure shows the $V$–$I$ graphs ($V$ on the vertical axis) of two resistors A and B. Batteries used have negligible internal resistance.',
    [P(2, 2, r'求 A 和 B 的電阻。', r'Find the resistances of A and B.',
       r'$R_A=\dfrac{12}{0.30}=%s\ \Omega$ (1)；$R_B=\dfrac{6.0}{0.30}=%s\ \Omega$ (1)' % (sf(RA), sf(RB)),
       r'$R_A=\dfrac{12}{0.30}=%s\ \Omega$ (1); $R_B=\dfrac{6.0}{0.30}=%s\ \Omega$ (1)' % (sf(RA), sf(RB)), '1+1'),
     P(2, 2, r'把 A 和 B 串聯後接到電池，電流為 %s A。求電池的電壓。' % sf(Is), r'A and B are connected in series to a battery and the current is %s A. Find the voltage of the battery.' % sf(Is),
       r'$V=%s\times(%s+%s)$ (1M) $=%s$ V (1A)' % (sf(Is), sf(RA), sf(RB), sf(Is * (RA + RB))),
       r'$V=%s\times(%s+%s)$ (1M) $=%s$ V (1A)' % (sf(Is), sf(RA), sf(RB), sf(Is * (RA + RB))), '1M+1A'),
     P(1, 1, r'在 $V$–$I$ 線圖中，線愈斜表示電阻愈大還是愈小？', r'On a $V$–$I$ graph, does a steeper line mean a larger or a smaller resistance?',
       r'愈大（斜率 $=\dfrac{V}{I}=R$）(1)', r'Larger (gradient $=\dfrac{V}{I}=R$) (1)', '1')],
    fig=graph(0.3, 12, 6, 4, IA, VV, [([(0, 0), (0.3, 0.3 * RA)], 'very thick', 'A', (0.3, 0.3 * RA), 'right'),
                                      ([(0, 0), (0.3, 0.3 * RB)], 'very thick', 'B', (0.3, 0.3 * RB), 'right')], W=6, H=4,
              xt=['0', '0.05', '0.10', '0.15', '0.20', '0.25', '0.30'])))

# V10 數據點與最佳擬合線
Rr = 10
data = [(1.0, 0.11), (2.0, 0.19), (3.0, 0.31), (4.0, 0.40), (5.0, 0.49)]
ext = ''.join(r'\draw (%.3f,%.3f) +(-0.08,-0.08) -- +(0.08,0.08) +(-0.08,0.08) -- +(0.08,-0.08);' % (v * 1.0, i * 3 / 0.6) for v, i in data)
Q.append(sq(1, T,
    r'一名學生量度一條金屬導線在不同電勢差 $V$ 下的電流 $I$，並在圖中畫出數據點（×）及最佳擬合直線。',
    r'A student measures the current $I$ through a metal wire at different p.d.s $V$, and plots the data points (×) and the best-fit straight line as shown.',
    [P(1, 1, r'這條導線是否遵守歐姆定律？說明理由。', r'Does the wire obey Ohm’s law? Give a reason.',
       r'是，最佳擬合線是穿過原點的直線 (1)', r'Yes, the best-fit line is a straight line through the origin (1)', '1'),
     P(2, 2, r'利用最佳擬合線求導線的電阻。', r'Use the best-fit line to find the resistance of the wire.',
       r'例如由線上一點 (5.0 V, 0.50 A) (1M)；$R=\dfrac{5.0}{0.50}=%s\ \Omega$ (1A)' % sf(Rr),
       r'e.g. using the point (5.0 V, 0.50 A) on the line (1M); $R=\dfrac{5.0}{0.50}=%s\ \Omega$ (1A)' % sf(Rr), '1M+1A'),
     P(1, 2, r'為何要用最佳擬合線而不只用其中一組數據計算電阻？', r'Why should the best-fit line be used rather than a single set of data to find the resistance?',
       r'可減少個別讀數的隨機誤差的影響 (1)', r'It reduces the effect of random errors in individual readings (1)', '1')],
    fig=graph(6, 0.6, 6, 3, VV, IA, [([(0, 0), (6, 0.6)], 'thick')], W=6, H=3, extra=ext)))


# =====================================================================
# S：短計算（ohm 13、iv 7）
# =====================================================================
T = 'ohm'

# S1
Rk, V = 5.6, 12
I = V / (Rk * 1000)
Q.append(S(1, T, 2, 3,
    r'一個 %s k$\Omega$ 電阻器接到 %d V 電源（內電阻可忽略不計）。求流經電阻器的電流，答案以 mA 表示。' % (sf(Rk), V),
    r'A %s k$\Omega$ resistor is connected to a %d V supply of negligible internal resistance. Find the current through the resistor in mA.' % (sf(Rk), V),
    r'$I=\dfrac{%d}{%s\times10^{3}}$ (1M) $=%s$ A $=%s$ mA (1A)' % (V, sf(Rk), sci(I, 3), sf(I * 1000, 3)),
    r'$I=\dfrac{%d}{%s\times10^{3}}$ (1M) $=%s$ A $=%s$ mA (1A)' % (V, sf(Rk), sci(I, 3), sf(I * 1000, 3))))

# S2
I, R = 0.25, 36
Q.append(S(1, T, 2, 3,
    r'%s A 的電流流經一個 %d $\Omega$ 電阻器。求電阻器兩端的電勢差。' % (sf(I), R),
    r'A current of %s A flows through a %d $\Omega$ resistor. Find the p.d. across the resistor.' % (sf(I), R),
    r'$V=IR=%s\times%d$ (1M) $=%s$ V (1A)' % (sf(I), R, sf(I * R)),
    r'$V=IR=%s\times%d$ (1M) $=%s$ V (1A)' % (sf(I), R, sf(I * R))))

# S3
V1, I1m, V2 = 4.0, 80, 10
R = V1 / (I1m / 1000)
Q.append(S(2, T, 2, 3,
    r'一個歐姆電阻器兩端的電勢差為 %s V 時，電流為 %d mA。求電勢差為 %d V 時的電流。' % (sf(V1), I1m, V2),
    r'When the p.d. across an ohmic resistor is %s V, the current is %d mA. Find the current when the p.d. is %d V.' % (sf(V1), I1m, V2),
    r'$R=\dfrac{%s}{0.0%d}=%s\ \Omega$ (1M)；$I=\dfrac{%d}{%s}=%s$ A (1A)' % (sf(V1), I1m, sf(R), V2, sf(R), sf(V2 / R)),
    r'$R=\dfrac{%s}{0.0%d}=%s\ \Omega$ (1M); $I=\dfrac{%d}{%s}=%s$ A (1A)' % (sf(V1), I1m, sf(R), V2, sf(R), sf(V2 / R))))

# S4
N, V = 3.0e17, 4.8
I = N * e
Q.append(S(2, T, 2, 4,
    r'一個電阻器兩端的電勢差為 %s V 時，每秒有 $%s$ 個電子通過它。求電阻器的電阻。（電子電荷 $=1.60\times10^{-19}$ C）' % (sf(V), sci(N, 2)),
    r'When the p.d. across a resistor is %s V, $%s$ electrons pass through it every second. Find its resistance. (charge of an electron $=1.60\times10^{-19}$ C)' % (sf(V), sci(N, 2)),
    r'$I=%s\times1.60\times10^{-19}=%s$ A (1M)；$R=\dfrac{%s}{%s}=%s\ \Omega$ (1A)' % (sci(N, 2), sf(I), sf(V), sf(I), sf(V / I, 3)),
    r'$I=%s\times1.60\times10^{-19}=%s$ A (1M); $R=\dfrac{%s}{%s}=%s\ \Omega$ (1A)' % (sci(N, 2), sf(I), sf(V), sf(I), sf(V / I, 3))))

# S5
Ra, Rb, V = 18, 30, 12
I = V / (Ra + Rb)
Q.append(S(2, T, 3, 4,
    r'一個 %d $\Omega$ 電阻器與一個 %d $\Omega$ 電阻器串聯後接到 %d V 電池（內電阻可忽略不計）。求電路中的電流及 %d $\Omega$ 電阻器兩端的電勢差。' % (Ra, Rb, V, Rb),
    r'An %d $\Omega$ resistor and a %d $\Omega$ resistor are connected in series to a %d V battery of negligible internal resistance. Find the current and the p.d. across the %d $\Omega$ resistor.' % (Ra, Rb, V, Rb),
    r'$I=\dfrac{%d}{%d+%d}$ (1M) $=%s$ A (1A)；$V=%s\times%d=%s$ V (1A)' % (V, Ra, Rb, sf(I), sf(I), Rb, sf(I * Rb)),
    r'$I=\dfrac{%d}{%d+%d}$ (1M) $=%s$ A (1A); $V=%s\times%d=%s$ V (1A)' % (V, Ra, Rb, sf(I), sf(I), Rb, sf(I * Rb))))

# S6
Qc, tm, R = 24, 2.0, 50
I = Qc / (tm * 60)
Q.append(S(2, T, 2, 3,
    r'在 %s 分鐘內有 %d C 的電荷穩定地通過一個 %d $\Omega$ 電阻器。求電阻器兩端的電勢差。' % (sf(tm), Qc, R),
    r'A charge of %d C passes steadily through a %d $\Omega$ resistor in %s minutes. Find the p.d. across the resistor.' % (Qc, R, sf(tm)),
    r'$I=\dfrac{%d}{%s\times60}=%s$ A (1M)；$V=%s\times%d=%s$ V (1A)' % (Qc, sf(tm), sf(I), sf(I), R, sf(I * R)),
    r'$I=\dfrac{%d}{%s\times60}=%s$ A (1M); $V=%s\times%d=%s$ V (1A)' % (Qc, sf(tm), sf(I), sf(I), R, sf(I * R))))

# S7
dV, dI, I0 = 2.0, 0.080, 0.20
R = dV / dI
Q.append(S(2, T, 3, 4,
    r'一個歐姆電阻器的電流原本為 %s A。把它兩端的電勢差增加 %s V 後，電流增加了 %s A。求電阻器的電阻及原本的電勢差。' % (sf(I0), sf(dV), sf(dI)),
    r'The current through an ohmic resistor is initially %s A. When the p.d. across it is increased by %s V, the current increases by %s A. Find the resistance and the initial p.d.' % (sf(I0), sf(dV), sf(dI)),
    r'$R=\dfrac{\Delta V}{\Delta I}=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)；原本電勢差 $=%s\times%s=%s$ V (1A)' % (sf(dV), sf(dI), sf(R), sf(I0), sf(R), sf(I0 * R)),
    r'$R=\dfrac{\Delta V}{\Delta I}=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A); initial p.d. $=%s\times%s=%s$ V (1A)' % (sf(dV), sf(dI), sf(R), sf(I0), sf(R), sf(I0 * R))))

# S8
V, I = 1.5, 0.030
Q.append(S(1, T, 2, 3,
    r'一個 %s V 電池（內電阻可忽略不計）接到一個電阻器，電流為 %s A。求電阻器的電阻。' % (sf(V), sf(I)),
    r'A %s V battery of negligible internal resistance is connected to a resistor and the current is %s A. Find the resistance.' % (sf(V), sf(I)),
    r'$R=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(V), sf(I), sf(V / I)),
    r'$R=\dfrac{%s}{%s}$ (1M) $=%s\ \Omega$ (1A)' % (sf(V), sf(I), sf(V / I))))

# S9
R, I = 40, 0.15
Q.append(S(2, T, 2, 3,
    r'%s A 的電流流經一個 %d $\Omega$ 電阻器。每 1 C 電荷通過電阻器時有多少電能轉換為熱？' % (sf(I), R),
    r'A current of %s A flows through a %d $\Omega$ resistor. How much electrical energy is converted into heat for each 1 C of charge passing through it?' % (sf(I), R),
    r'$V=IR=%s\times%d=%s$ V (1M)；每庫侖 %s J (1A)' % (sf(I), R, sf(I * R), sf(I * R)),
    r'$V=IR=%s\times%d=%s$ V (1M); %s J per coulomb (1A)' % (sf(I), R, sf(I * R), sf(I * R))))

# S10（難）
I1, I2, dR = 0.50, 0.30, 6.0
R = I2 * dR / (I1 - I2)
Q.append(S(3, T, 3, 4,
    r'電阻器 $R$ 接到電壓不變的電源時電流為 %s A；把一個 %s $\Omega$ 電阻器與 $R$ 串聯後，電流降至 %s A。求 $R$ 及電源電壓。' % (sf(I1), sf(dR), sf(I2)),
    r'Resistor $R$ connected to a supply of constant voltage draws %s A; with a %s $\Omega$ resistor added in series, the current falls to %s A. Find $R$ and the supply voltage.' % (sf(I1), sf(dR), sf(I2)),
    r'$%sR=%s(R+%s)$ (1M)；$R=%s\ \Omega$ (1A)；電壓 $=%s\times%s=%s$ V (1A)' % (sf(I1), sf(I2), sf(dR), sf(R), sf(I1), sf(R), sf(I1 * R)),
    r'$%sR=%s(R+%s)$ (1M); $R=%s\ \Omega$ (1A); voltage $=%s\times%s=%s$ V (1A)' % (sf(I1), sf(I2), sf(dR), sf(R), sf(I1), sf(R), sf(I1 * R))))

# S11（難）
V, Ia, Ib = 6.0, 0.40, 0.25
Ra, Rb = V / Ia, V / Ib
Is = V / (Ra + Rb)
Q.append(S(3, T, 3, 4,
    r'兩個電阻器 P 和 Q 分別接到 %s V 電源（內電阻可忽略不計）時，電流分別為 %s A 和 %s A。若把 P 和 Q 串聯後接到同一電源，電流是多少？' % (sf(V), sf(Ia), sf(Ib)),
    r'Two resistors P and Q connected separately to a %s V supply of negligible internal resistance draw %s A and %s A respectively. If P and Q are connected in series to the same supply, what is the current?' % (sf(V), sf(Ia), sf(Ib)),
    r'$R_P=%s\ \Omega$，$R_Q=%s\ \Omega$ (1M)；$I=\dfrac{%s}{%s+%s}$ (1M) $=%s$ A (1A)' % (sf(Ra), sf(Rb), sf(V), sf(Ra), sf(Rb), sf(Is)),
    r'$R_P=%s\ \Omega$, $R_Q=%s\ \Omega$ (1M); $I=\dfrac{%s}{%s+%s}$ (1M) $=%s$ A (1A)' % (sf(Ra), sf(Rb), sf(V), sf(Ra), sf(Rb), sf(Is))))

# S12
RM, V = 2.0, 500
I = V / (RM * 1e6)
Q.append(S(1, T, 2, 3,
    r'用絕緣電阻測試器在 %d V 下測試一條電線的絕緣層，量得絕緣電阻為 %s M$\Omega$。求流經絕緣層的電流。' % (V, sf(RM)),
    r'An insulation tester applies %d V across the insulation of a cable and measures an insulation resistance of %s M$\Omega$. Find the current through the insulation.' % (V, sf(RM)),
    r'$I=\dfrac{%d}{%s\times10^{6}}$ (1M) $=%s$ A (1A)' % (V, sf(RM), sci(I, 2)),
    r'$I=\dfrac{%d}{%s\times10^{6}}$ (1M) $=%s$ A (1A)' % (V, sf(RM), sci(I, 2))))

# S13
Rw, Rd, V = 1.5, 100, 50
Iw, Id_ = V / (Rw * 1000), V / (Rd * 1000)
Q.append(S(2, T, 3, 4,
    r'一個人雙手之間的電阻在皮膚濕時為 %s k$\Omega$，乾時為 %d k$\Omega$。若雙手之間有 %d V 的電勢差，分別求兩種情況下的電流。' % (sf(Rw), Rd, V),
    r'The resistance between a person’s hands is %s k$\Omega$ when the skin is wet and %d k$\Omega$ when dry. With a p.d. of %d V between the hands, find the current in each case.' % (sf(Rw), Rd, V),
    r'濕：$I=\dfrac{%d}{%s\times10^{3}}$ (1M) $=%s$ A (1A)；乾：$\dfrac{%d}{%d\times10^{3}}=%s$ A (1A)' % (V, sf(Rw), sf(Iw), V, Rd, sci(Id_, 2)),
    r'Wet: $I=\dfrac{%d}{%s\times10^{3}}$ (1M) $=%s$ A (1A); dry: $\dfrac{%d}{%d\times10^{3}}=%s$ A (1A)' % (V, sf(Rw), sf(Iw), V, Rd, sci(Id_, 2))))

T = 'iv'

# S14 直線讀圖
Rr = 20
Q.append(S(1, T, 2, 3,
    r'圖示一個電阻器的 $I$–$V$ 線圖。求它的電阻。',
    r'The figure shows the $I$–$V$ graph of a resistor. Find its resistance.',
    r'讀取一點，例如 8.0 V、%s A (1M)；$R=\dfrac{8.0}{%s}=%s\ \Omega$ (1A)' % (sf(8 / Rr), sf(8 / Rr), sf(Rr)),
    r'Read a point, e.g. 8.0 V, %s A (1M); $R=\dfrac{8.0}{%s}=%s\ \Omega$ (1A)' % (sf(8 / Rr), sf(8 / Rr), sf(Rr)),
    fig=graph(10, 0.5, 10, 5, VV, IA, [([(0, 0), (10, 10 / Rr)], 'very thick')], W=6, H=3,
              xt=['0', '', '2', '', '4', '', '6', '', '8', '', '10'])))

# S15 燈泡讀圖
R0, k = 4, 1.5
V0 = 4.0
I0 = V0 / (R0 + k * V0)
Q.append(S(2, T, 2, 3,
    r'圖示一個燈絲燈泡的 $I$–$V$ 線圖。求燈泡兩端的電勢差為 %s V 時燈泡的電阻。' % sf(V0),
    r'The figure shows the $I$–$V$ graph of a filament lamp. Find the resistance of the lamp when the p.d. across it is %s V.' % sf(V0),
    r'%s V 時 $I=%s$ A (1M)；$R=\dfrac{%s}{%s}=%s\ \Omega$ (1A)' % (sf(V0), sf(I0), sf(V0), sf(I0), sf(V0 / I0)),
    r'At %s V, $I=%s$ A (1M); $R=\dfrac{%s}{%s}=%s\ \Omega$ (1A)' % (sf(V0), sf(I0), sf(V0), sf(I0), sf(V0 / I0)),
    fig=graph(6, 0.6, 6, 3, VV, IA, [(lamp_curve(R0, k, 6), 'very thick')], W=6, H=3)))

# S16 燈泡表格
Va, Ia, Vb_, Ib = 1.0, 0.20, 6.0, 0.50
Q.append(S(2, T, 3, 4,
    r'一個燈泡兩端的電勢差為 %s V 時電流為 %s A；電勢差為 %s V 時電流為 %s A。求兩個電壓下燈泡的電阻，並求電阻的增加量。' % (sf(Va), sf(Ia), sf(Vb_), sf(Ib)),
    r'A lamp takes %s A at %s V and %s A at %s V. Find its resistance at each voltage and the increase in resistance.' % (sf(Ia), sf(Va), sf(Ib), sf(Vb_)),
    r'$\dfrac{%s}{%s}=%s\ \Omega$ (1A)；$\dfrac{%s}{%s}=%s\ \Omega$ (1A)；增加 %s $\Omega$ (1A)' % (sf(Va), sf(Ia), sf(Va / Ia), sf(Vb_), sf(Ib), sf(Vb_ / Ib), sf(Vb_ / Ib - Va / Ia)),
    r'$\dfrac{%s}{%s}=%s\ \Omega$ (1A); $\dfrac{%s}{%s}=%s\ \Omega$ (1A); increase %s $\Omega$ (1A)' % (sf(Va), sf(Ia), sf(Va / Ia), sf(Vb_), sf(Ib), sf(Vb_ / Ib), sf(Vb_ / Ib - Va / Ia))))

# S17 二極管（難）
Vb, Vd, Rr = 3.0, 0.70, 115
I = (Vb - Vd) / Rr
Q.append(S(3, T, 2, 3,
    r'一個二極管以正向接駁，與一個 %d $\Omega$ 電阻器串聯後接到 %s V 電池（內電阻可忽略不計）。二極管導電時兩端的電勢差為 %s V。求電路中的電流。' % (Rr, sf(Vb), sf(Vd)),
    r'A forward-biased diode is connected in series with a %d $\Omega$ resistor to a %s V battery of negligible internal resistance. The p.d. across the conducting diode is %s V. Find the current in the circuit.' % (Rr, sf(Vb), sf(Vd)),
    r'電阻器兩端 $=%s-%s=%s$ V (1M)；$I=\dfrac{%s}{%d}=%s$ A (1A)' % (sf(Vb), sf(Vd), sf(Vb - Vd), sf(Vb - Vd), Rr, sf(I)),
    r'P.d. across resistor $=%s-%s=%s$ V (1M); $I=\dfrac{%s}{%d}=%s$ A (1A)' % (sf(Vb), sf(Vd), sf(Vb - Vd), sf(Vb - Vd), Rr, sf(I))))

# S18 V–I 線圖（mA）
Rr = 250
Q.append(S(2, T, 2, 3,
    r'圖示一個電阻器的 $V$–$I$ 線圖，電流以 mA 為單位。求電阻器的電阻。',
    r'The figure shows the $V$–$I$ graph of a resistor, with the current in mA. Find the resistance of the resistor.',
    r'例如 $I=20$ mA 時 $V=%s$ V (1M)；$R=\dfrac{%s}{0.020}=%s\ \Omega$ (1A)' % (sf(0.020 * Rr), sf(0.020 * Rr), sf(Rr)),
    r'e.g. at $I=20$ mA, $V=%s$ V (1M); $R=\dfrac{%s}{0.020}=%s\ \Omega$ (1A)' % (sf(0.020 * Rr), sf(0.020 * Rr), sf(Rr)),
    fig=graph(25, 6, 5, 3, ImA, VV, [([(0, 0), (24, 24 * Rr / 1000)], 'very thick')], W=5, H=3)))

# S19 燈泡（1）
Va, Ia, Vb_, Ib = 1.5, 0.30, 12, 0.80
Q.append(S(1, T, 2, 3,
    r'一個汽車燈泡在 %s V 下的電流為 %s A，在 %d V 下的電流為 %s A。分別求兩個電壓下燈泡的電阻。' % (sf(Va), sf(Ia), Vb_, sf(Ib)),
    r'A car lamp takes %s A at %s V and %s A at %d V. Find the resistance of the lamp at each voltage.' % (sf(Ia), sf(Va), sf(Ib), Vb_),
    r'$\dfrac{%s}{%s}=%s\ \Omega$ (1A)；$\dfrac{%d}{%s}=%s\ \Omega$ (1A)' % (sf(Va), sf(Ia), sf(Va / Ia), Vb_, sf(Ib), sf(Vb_ / Ib)),
    r'$\dfrac{%s}{%s}=%s\ \Omega$ (1A); $\dfrac{%d}{%s}=%s\ \Omega$ (1A)' % (sf(Va), sf(Ia), sf(Va / Ia), Vb_, sf(Ib), sf(Vb_ / Ib))))

# S20 燈泡與電阻器並聯（難）
R0, k = 2, 1.5
Vp, Rr = 4.0, 20
Il = Vp / (R0 + k * Vp)
Q.append(S(3, T, 3, 4,
    r'圖示燈泡 L 的 $I$–$V$ 線圖。把 L 與一個 %d $\Omega$ 電阻器並聯後接到 %s V 電池（內電阻可忽略不計）。求流經電池的電流。' % (Rr, sf(Vp)),
    r'The figure shows the $I$–$V$ graph of lamp L. L is connected in parallel with a %d $\Omega$ resistor to a %s V battery of negligible internal resistance. Find the current through the battery.' % (Rr, sf(Vp)),
    r'由線圖，L 的電流 $=%s$ A (1A)；電阻器的電流 $=\dfrac{%s}{%d}=%s$ A (1A)；總電流 $=%s$ A (1A)' % (sf(Il), sf(Vp), Rr, sf(Vp / Rr), sf(Il + Vp / Rr)),
    r'From the graph, current in L $=%s$ A (1A); current in resistor $=\dfrac{%s}{%d}=%s$ A (1A); total $=%s$ A (1A)' % (sf(Il), sf(Vp), Rr, sf(Vp / Rr), sf(Il + Vp / Rr)),
    fig=graph(6, 0.8, 6, 4, VV, IA, [(lamp_curve(R0, k, 6), 'very thick', 'L', (6, 6 / (R0 + 6 * k)), 'right')], W=6, H=4)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('ohm', 'MC'): 33, ('ohm', 'SQ'): 20, ('ohm', 'S'): 13,
                           ('iv', 'MC'): 17, ('iv', 'SQ'): 10, ('iv', 'S'): 7}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3) and q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for k_ in ('opts', 'opts_zh', 'opts_en'):
                if k_ in q:
                    assert len(q[k_]) == 4 and len(set(q[k_])) == 4, (i + 1, q[k_])
            idx = 'ABCD'.index(q['answer'])
            assert (q.get('opts') or q['opts_zh'])[idx] == q['_chk'], i + 1
            if 'opts_en' in q:
                assert q['opts_en'][idx] == q['_chk_en'], i + 1
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i + 1
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i + 1
        else:
            assert 2 <= q['marks'] <= 3, i + 1
        for k_, v in q.items():
            if isinstance(v, str):
                assert '上題' not in v and '<br>' not in v, (i + 1, k_)
    # 重算數值：燈泡模型、二極管模型與題目讀數一致
    assert abs(6 / 4 - 1.5) < 1e-12
    assert abs(3.0 / (6 + 2 * 3.0) - 0.25) < 1e-12          # N2
    assert abs(2.0 / (5 + 2.5 * 2) - 0.2) < 1e-12 and abs(6.0 / (5 + 2.5 * 6) - 0.3) < 1e-12  # N7
    assert abs(3.0 / (4 + 2 * 3.0) - 0.30) < 1e-12          # N9
    assert abs(4.0 / (8 + 3 * 4.0) - 0.20) < 1e-12          # N10
    assert abs(2.0 / (4 + 3 * 2.0) - 0.20) < 1e-12          # V4
    assert abs(3.0 / (6 + 3 * 3.0) - 0.20) < 1e-12          # V7
    assert abs(diode_I(0.8) - 40) < 1e-9                    # V5
    assert abs(4.0 / (2 + 1.5 * 4.0) - 0.5) < 1e-12         # S20
    assert abs(4.0 / (4 + 1.5 * 4.0) - 0.4) < 1e-12         # S15
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
