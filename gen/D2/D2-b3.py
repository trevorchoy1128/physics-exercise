# D2 新題（批次 D2-b3）：I–V 特性曲線（iv）及 電阻與歐姆定律（ohm）
# focus：以 I–V 圖讀數、燈絲及二極管特性的解釋為主（圖像題）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {
    'iv': {'zh': 'I–V 特性曲線', 'en': 'I–V characteristics'},
    'ohm': {'zh': '電阻與歐姆定律', 'en': 'Resistance and Ohm’s law'},
}
T = 'iv'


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
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


OM = r'$\Omega$'


def ohm(x, n=2):
    return sf(x, n) + r' $\Omega$'


# ---------------- 曲線 ----------------
def bulb_model(p1, p2, p3):
    """平滑燈絲曲線 I = A(1 - e^{-V/B}) + C V，準確經過三點。"""
    def fit(B):
        (v1, i1), (v2, i2) = p1, p2
        a1, a2 = 1 - math.exp(-v1 / B), 1 - math.exp(-v2 / B)
        det = a1 * v2 - a2 * v1
        A = (i1 * v2 - i2 * v1) / det
        C = (a1 * i2 - a2 * i1) / det
        return lambda v: math.copysign(A * (1 - math.exp(-abs(v) / B)) + C * abs(v), v)
    lo, hi = 0.2, 20.0
    g = lambda B: fit(B)(p3[0]) - p3[1]
    for _ in range(200):
        mid = (lo + hi) / 2
        if g(lo) * g(mid) <= 0:
            hi = mid
        else:
            lo = mid
    f = fit((lo + hi) / 2)
    for v, i in (p1, p2, p3):
        assert abs(f(v) - i) < 1e-6
    return f


# 燈泡 A：0–6 V，0–0.5 A；讀數 (1, 0.20)、(2, 0.30)、(3, 0.36)、(4, 0.40)
bulbA = bulb_model((1, 0.20), (4, 0.40), (2, 0.30))
IA = {1: 0.20, 2: 0.30, 3: 0.36, 4: 0.40}
assert abs(bulbA(3) - 0.36) < 0.002
# 燈泡 B：0–12 V，0–0.30 A；讀數 (2, 0.10)、(4, 0.16)、(6, 0.20)、(10, 0.25)
bulbB = bulb_model((4, 0.16), (10, 0.25), (6, 0.20))
IB = {2: 0.10, 4: 0.16, 6: 0.20, 10: 0.25, 12: 0.27}
assert abs(bulbB(2) - 0.10) < 0.002 and abs(bulbB(12) - 0.27) < 0.003
# 燈泡 C：I_C(V) = I_A(V/2)，0–12 V
bulbC = lambda v: bulbA(v / 2)
# 二極管：經過 (0.70 V, 10 mA)、(0.75 V, 20 mA)、(0.80 V, 40 mA)
VT = 0.1 / math.log(4)
I0 = 10 / math.exp(0.70 / VT)
diode = lambda v: I0 * (math.exp(v / VT) - 1) if v > 0 else 0.0  # mA
for _v, _i in ((0.70, 10), (0.75, 20), (0.80, 40)):
    assert abs(diode(_v) - _i) < 2e-3


def samp(f, a, b, n=80, ymax=None):
    pts = []
    for k in range(n + 1):
        x = a + (b - a) * k / n
        y = f(x)
        if ymax is not None and y > ymax:
            # 二分找出 y = ymax 的位置後停止
            lo, hi = pts[-1][0] if pts else a, x
            for _ in range(40):
                mid = (lo + hi) / 2
                if f(mid) > ymax:
                    hi = mid
                else:
                    lo = mid
            pts.append((lo, ymax))
            break
        pts.append((x, y))
    return pts


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.2mm]}]'
END = r'\end{tikzpicture}'


def fmtn(v, dec):
    if abs(v) < 1e-12:
        return '0'
    s = '%.*f' % (dec, v)
    if s.startswith('-'):
        s = '$-$' + s[1:]
    return s


def graph(xr, dx, yr, dy, xlab, ylab, curves=(), cell=0.75, minor=2, xdec=0, ydec=1, xevery=1, yevery=1,
          extra='', pts=(), body_only=False):
    """方格座標圖（方格為正方形）。xr=(x0,x1)、yr=(y0,y1) 數據範圍；dx、dy 主格大小。
    curves: [(數據點列表, 樣式, 標籤, (標籤x, 標籤y), anchor)]；pts: [(x, y, 標籤, anchor)] 標記點。"""
    nx0, nx1 = round(xr[0] / dx), round(xr[1] / dx)
    ny0, ny1 = round(yr[0] / dy), round(yr[1] / dy)
    X = lambda v: v / dx * cell
    Y = lambda v: v / dy * cell
    xa, xb, ya, yb = nx0 * cell, nx1 * cell, ny0 * cell, ny1 * cell
    t = '' if body_only else PIC
    c = cell / minor
    for i in range(nx0 * minor, nx1 * minor + 1):
        t += r'\draw[gray!%d,very thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (60 if i % minor == 0 else 25, i * c, ya, i * c, yb)
    for j in range(ny0 * minor, ny1 * minor + 1):
        t += r'\draw[gray!%d,very thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (60 if j % minor == 0 else 25, xa, j * c, xb, j * c)
    t += r'\draw[->,thick] (%.3f,0) -- (%.3f,0) node[right] {%s};' % (xa, xb + 0.4, xlab)
    t += r'\draw[->,thick] (0,%.3f) -- (0,%.3f) node[above] {%s};' % (ya, yb + 0.4, ylab)
    lx = ya if ya < 0 else 0       # x 刻度標籤的位置（有負 I 時放在方格下面）
    ly = xa if xa < 0 else 0       # y 刻度標籤的位置（有負 V 時放在方格左面）
    for i in range(nx0, nx1 + 1):
        if (i != 0 or lx != 0 or ly != 0) and i % xevery == 0:
            t += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {\footnotesize %s};' % (i * cell, lx, fmtn(i * dx, xdec))
    for j in range(ny0, ny1 + 1):
        if (j != 0 or ly != 0 or lx != 0) and j % yevery == 0:
            t += r'\node[left,inner sep=2pt] at (%.3f,%.3f) {\footnotesize %s};' % (ly, j * cell, fmtn(j * dy, ydec))
    if lx == 0 and ly == 0:
        t += r'\node[below left,inner sep=2pt] at (0,0) {\footnotesize 0};'
    t += r'\begin{scope}\clip (%.3f,%.3f) rectangle (%.3f,%.3f);' % (xa, ya, xb, yb)
    labs = ''
    for cv in curves:
        P, style, lab, lp, anc = (list(cv) + [None] * 5)[:5]
        t += r'\draw[%s] %s;' % (style or 'thick', ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in P))
        if lab:
            labs += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (anc or 'right', X(lp[0]), Y(lp[1]), lab)
    t += r'\end{scope}' + labs
    for x, y, lab, anc in pts:
        t += r'\fill (%.3f,%.3f) circle (1.6pt); \node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X(x), Y(y), anc, X(x), Y(y), lab)
    t += extra
    return t if body_only else t + END


IAX = r'$I$ / A'
ImAX = r'$I$ / mA'
VAX = r'$V$ / V'


def g_bulbA(extra_curves=(), **k):
    cv = [(samp(bulbA, 0, 6), 'thick')] + list(extra_curves)
    return graph((0, 6), 1, (0, 0.5), 0.1, VAX, IAX, cv, cell=0.9, minor=5, xdec=0, ydec=1, **k)


def g_bulbB(extra_curves=(), **k):
    cv = [(samp(bulbB, 0, 12), 'thick')] + list(extra_curves)
    return graph((0, 12), 2, (0, 0.30), 0.05, VAX, IAX, cv, cell=0.8, minor=5, xdec=0, ydec=2, **k)


def g_diode(neg=False, **k):
    x0 = -0.5 if neg else 0
    P = [(x0, 0)] if neg else []
    P += samp(diode, 0, 1.0, 200, ymax=50)
    if neg:
        k.setdefault('xevery', 2)
    return graph((x0, 1.0), 0.1, (0, 50), 10, VAX, ImAX, [(P, 'thick')], cell=0.6, minor=2, xdec=1, ydec=0, **k)


def line(R, v1, unit=1.0):
    """電阻 R 的 I–V 直線（I 單位：A 時 unit=1，mA 時 unit=1000）。"""
    return [(0, 0), (v1, v1 / R * unit)]


# 細圖（示意圖，無刻度）
SK = {
    'lin': lambda x: 0.8 * x,
    'bulb': lambda x: math.copysign(0.95 * (1 - math.exp(-2.2 * abs(x))) / (1 - math.exp(-2.2)), x),
    'diode': lambda x: 0 if x < 0.45 else min(1.2, 0.05 * (math.exp((x - 0.45) * 9) - 1)),
    'diode_rev': lambda x: 0 if x > -0.45 else -min(1.2, 0.05 * (math.exp((-x - 0.45) * 9) - 1)),
    'concave_up': lambda x: math.copysign(0.95 * abs(x) ** 2.2, x),
}


def sketch(fs, labels, xl='$V$', yl='$I$', neg=True, gap=3.1, extra=None):
    """一排細圖：fs 為函數列表，labels 為各圖下方標籤。"""
    t = PIC
    for k, (f, lab) in enumerate(zip(fs, labels)):
        ox = k * gap
        x0 = -1.1 if neg else 0
        y0 = -1.1 if neg else 0
        t += r'\draw[->] (%.2f,0) -- (%.2f,0) node[right,inner sep=1pt] {%s};' % (ox + x0, ox + 1.2, xl)
        t += r'\draw[->] (%.2f,%.2f) -- (%.2f,1.25) node[above,inner sep=1pt] {%s};' % (ox, y0, ox, yl)
        t += r'\node[below left,inner sep=1pt] at (%.2f,0) {\scriptsize 0};' % ox
        a = -1.0 if neg else 0.0
        P = []
        for i in range(161):
            x = a + (1.0 - a) * i / 160
            y = f(x)
            if abs(y) <= 1.15:
                P.append((x, y))
        t += r'\draw[thick] %s;' % ' -- '.join('(%.3f,%.3f)' % (ox + x, y) for x, y in P)
        t += r'\node at (%.2f,%.2f) {%s};' % (ox + 0.05, (y0 if neg else 0) - 0.45, lab)
    if extra:
        t += extra
    return t + END


def table(rows, hw=1.6, cw=1.2, rh=0.6):
    """rows: [(標題, [值...]), ...] 畫成表格。"""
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


def figs2(zh, en):
    return {'fig_zh': zh, 'fig_en': en}


# ---------------- 電路圖（circuitikz，HKDSE 符號） ----------------
def CK(body, scale=1.0):
    return r'\begin{tikzpicture}[font=\small,scale=%g,transform shape=false]' % scale + body + END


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


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# iv  MC（33 題）
# =====================================================================
T = 'iv'
FIG_A = {'cap_zh': '', 'cap_en': ''}


def dI(f, v, h=1e-4):
    return (f(v + h) - f(v - h)) / (2 * h)


# MC1 易：燈泡 B 在 6.0 V 時的電阻
R6 = 6 / IB[6]
tan6 = 1 / dI(bulbB, 6)
Q.append(mc(1,
    r'下圖顯示一個燈絲燈泡的 $I$–$V$ 線圖。燈泡兩端的電壓為 6.0 V 時，它的電阻是多少？',
    r'The figure shows the $I$–$V$ graph of a filament lamp. What is the resistance of the lamp when the voltage across it is 6.0 V?',
    ohm(R6), [ohm(6 * IB[6]), ohm(tan6), ohm(IB[6] / 6)], 'D',
    r'由線圖讀得 6.0 V 時 $I=%s$ A，$R=\dfrac{V}{I}=\dfrac{6.0}{%s}=%s\ \Omega$。A：把 $V$ 和 $I$ 相乘；B：用了切線斜率的倒數；C：計算了 $\dfrac{I}{V}$。' % (sf(IB[6], 2), sf(IB[6], 2), sf(R6, 2)),
    r'From the graph, $I=%s$ A at 6.0 V, so $R=\dfrac{V}{I}=\dfrac{6.0}{%s}=%s\ \Omega$. A: $V$ multiplied by $I$; B: reciprocal of the gradient of the tangent used; C: $\dfrac{I}{V}$ calculated.' % (sf(IB[6], 2), sf(IB[6], 2), sf(R6, 2)),
    fig=g_bulbB(pts=[(6, IB[6], '', 'above')])))
assert sf(tan6, 2) not in (sf(R6, 2),)

# MC2 易：哪個是二極管
fs = [SK['lin'], SK['bulb'], SK['diode_rev'], SK['diode']]
Q.append(mc(1,
    r'下列哪一個 $I$–$V$ 線圖最能表示一個二極管的特性？（$V$ 為正時，二極管處於正向偏壓。）',
    r'Which of the $I$–$V$ graphs below best shows the characteristics of a diode? (The diode is forward-biased when $V$ is positive.)',
    'D', ['A', 'B', 'C'], 'D',
    r'二極管在反向偏壓（$V<0$）時幾乎沒有電流；正向偏壓時，電壓超過約 0.6 V 後電流才迅速增加，所以是 D。A 是歐姆導體（定值電阻器）；B 是燈絲燈泡；C 的導電方向相反。',
    r'A diode passes almost no current when reverse-biased ($V<0$). When forward-biased, the current rises rapidly only after the voltage exceeds about 0.6 V, so the answer is D. A is an ohmic conductor (fixed resistor); B is a filament lamp; C conducts in the wrong direction.',
    fig=sketch(fs, ['A', 'B', 'C', 'D'])))

# MC3 易：電阻器線圖（mA）
Rr = 6.0 / 0.040
Q.append(mc(1,
    r'下圖顯示一個電阻器的 $I$–$V$ 線圖，電流以 mA 為單位。求電阻器的電阻。',
    r'The figure shows the $I$–$V$ graph of a resistor, with the current in mA. Find the resistance of the resistor.',
    ohm(Rr), [ohm(6.0 / 40), ohm(40 / 6.0), sf(Rr, 3) + r' k$\Omega$'], 'A',
    r'線上一點 (6.0 V, 40 mA)：$R=\dfrac{6.0}{40\times10^{-3}}=%s\ \Omega$。B：忘記把 mA 化為 A；C：計算了 $\dfrac{I}{V}$；D：單位換算錯誤。' % sf(Rr, 3),
    r'Point (6.0 V, 40 mA) on the line: $R=\dfrac{6.0}{40\times10^{-3}}=%s\ \Omega$. B: mA not converted to A; C: $\dfrac{I}{V}$ calculated; D: wrong unit conversion.' % sf(Rr, 3),
    fig=graph((0, 6), 1, (0, 50), 10, VAX, ImAX, [(line(Rr, 6, 1000), 'thick')], cell=0.7, minor=2, xdec=0, ydec=0)))

# MC4 易：二極管反向
Q.append(mc(1,
    r'一個二極管、一個燈泡和一個電池串聯，燈泡正常發亮。若把電池的兩極反轉，會有甚麼結果？',
    r'A diode, a lamp and a battery are connected in series and the lamp lights up normally. What happens if the terminals of the battery are reversed?',
    ('燈泡不亮，因為二極管處於反向偏壓，電阻非常大', 'The lamp does not light because the diode is reverse-biased and its resistance is very large'),
    [('燈泡同樣亮，因為電流的大小不變', 'The lamp is equally bright because the size of the current is unchanged'),
     ('燈泡較暗，因為電流要通過二極管兩次', 'The lamp is dimmer because the current has to pass through the diode twice'),
     ('燈泡較亮，因為二極管的電阻變為零', 'The lamp is brighter because the resistance of the diode becomes zero')], 'A',
    r'二極管只讓電流單向通過。電池反轉後二極管處於反向偏壓，電阻極大，電路中幾乎沒有電流，燈泡不亮。',
    r'A diode allows current to flow in one direction only. With the battery reversed, the diode is reverse-biased and has a very large resistance, so there is almost no current and the lamp does not light.'))

# MC5 易：燈絲電阻增加的原因
Q.append(mc(1,
    r'燈絲燈泡兩端的電壓增加時，燈絲的電阻增加。下列哪一項是主要原因？',
    r'When the voltage across a filament lamp increases, the resistance of the filament increases. Which of the following is the main reason?',
    ('燈絲的溫度上升，金屬離子振動加劇，自由電子與離子碰撞更頻繁', 'The temperature of the filament rises; the metal ions vibrate more vigorously and the free electrons collide with them more often'),
    [('燈絲內的自由電子數目隨電壓增加而減少', 'The number of free electrons in the filament decreases as the voltage increases'),
     ('較大的電壓令電子走得較快，所以電阻較大', 'A larger voltage makes the electrons move faster, so the resistance is larger'),
     ('燈絲受熱伸長，長度增加是電阻增加的主要原因', 'The filament expands when heated, and the increase in length is the main reason for the larger resistance')], 'B',
    r'電流增加令燈絲溫度上升，金屬離子振動加劇，阻礙自由電子流動，電阻增加。熱膨脹令長度增加的效應很小，不是主要原因。',
    r'A larger current raises the filament temperature. The metal ions vibrate more vigorously and obstruct the flow of free electrons more, so the resistance increases. The effect of thermal expansion on the length is very small.'))

# MC6 易：V–I 線圖（V 為縱軸）
Rv = 30.0
Q.append(mc(1,
    r'下圖顯示一個電阻器的 $V$–$I$ 線圖（$V$ 為縱軸）。求電阻器的電阻。',
    r'The figure shows the $V$–$I$ graph of a resistor ($V$ on the vertical axis). Find the resistance of the resistor.',
    ohm(Rv), [ohm(1 / Rv), ohm(3.0), ohm(300)], 'C',
    r'線上一點 (0.20 A, 6.0 V)：$R=\dfrac{V}{I}=\dfrac{6.0}{0.20}=%s\ \Omega$。在 $V$–$I$ 線圖中，斜率等於電阻。A：當作 $I$–$V$ 線圖，計算了 $\dfrac{I}{V}$；B、D：讀錯刻度（相差 10 倍）。' % sf(Rv, 2),
    r'Point (0.20 A, 6.0 V) on the line: $R=\dfrac{V}{I}=\dfrac{6.0}{0.20}=%s\ \Omega$. In a $V$–$I$ graph the gradient equals the resistance. A: treated as an $I$–$V$ graph and $\dfrac{I}{V}$ calculated; B, D: scale misread by a factor of 10.' % sf(Rv, 2),
    fig=graph((0, 0.25), 0.05, (0, 8), 2, IAX, VAX, [([(0, 0), (0.25, 7.5)], 'thick')], cell=1.0, minor=5, xdec=2, ydec=0)))

# MC7 易：二極管 0.70 V 時的電阻
Rd7 = 0.70 / 0.010
Q.append(mc(1,
    r'下圖顯示一個二極管在正向偏壓時的 $I$–$V$ 線圖。二極管兩端的電壓為 0.70 V 時，它的電阻是多少？',
    r'The figure shows the $I$–$V$ graph of a diode when it is forward-biased. What is the resistance of the diode when the voltage across it is 0.70 V?',
    ohm(Rd7), [ohm(0.070), ohm(0.010 / 0.70), ohm(700)], 'D',
    r'讀得 0.70 V 時 $I=10$ mA，$R=\dfrac{0.70}{10\times10^{-3}}=%s\ \Omega$。A：沒有把 mA 化為 A；B：計算了 $\dfrac{I}{V}$；C：把 10 mA 當作 1 mA。' % sf(Rd7, 2),
    r'At 0.70 V, $I=10$ mA, so $R=\dfrac{0.70}{10\times10^{-3}}=%s\ \Omega$. A: mA not converted to A; B: $\dfrac{I}{V}$ calculated; C: 10 mA read as 1 mA.' % sf(Rd7, 2),
    fig=g_diode()))

# MC8 易：數據表找缺失的電流
Rt = 1.5 / 0.12
Imiss = 4.5 / Rt
Q.append(mc(1,
    r'一名學生量度一個定值電阻器兩端的電壓 $V$ 及流經它的電流 $I$，結果如下表所示。表中缺少了一個讀數。該讀數應是多少？',
    r'A student measures the voltage $V$ across a fixed resistor and the current $I$ through it. The results are shown in the table, with one reading missing. What should the missing reading be?',
    sf(Imiss, 2) + ' A', ['0.30 A', '0.40 A', '0.42 A'], 'A',
    r'定值電阻器的 $I\propto V$：$R=\dfrac{1.5}{0.12}=%s\ \Omega$，$I=\dfrac{4.5}{%s}=%s$ A。B、C、D 都不符合 $I$ 與 $V$ 成正比。' % (sf(Rt, 3), sf(Rt, 3), sf(Imiss, 2)),
    r'For a fixed resistor $I\propto V$: $R=\dfrac{1.5}{0.12}=%s\ \Omega$, $I=\dfrac{4.5}{%s}=%s$ A. B, C and D do not give $I$ proportional to $V$.' % (sf(Rt, 3), sf(Rt, 3), sf(Imiss, 2)),
    fig=table([('$V$ / V', ['1.5', '3.0', '4.5', '6.0']), ('$I$ / A', ['0.12', '0.24', '?', '0.48'])])))
# MC9 易：二極管符號與電流方向
Q.append(mc(1,
    r'下圖顯示一個二極管的電路符號，它的兩端為 X 和 Y。下列哪一項正確？',
    r'The figure shows the circuit symbol of a diode with terminals X and Y. Which of the following is correct?',
    ('把 X 接到電池正極一方、Y 接到負極一方時，才有明顯的電流由 X 經二極管流向 Y', 'A significant current flows through the diode from X to Y only when X is connected to the positive side of the battery and Y to the negative side'),
    [('把 Y 接到電池正極一方、X 接到負極一方時，才有明顯的電流由 Y 經二極管流向 X', 'A significant current flows through the diode from Y to X only when Y is connected to the positive side of the battery and X to the negative side'),
     ('無論怎樣接駁，電流都可以同樣容易地通過', 'Current can pass equally easily whichever way it is connected'),
     ('電子只可以由 X 經二極管流向 Y', 'Electrons can flow through the diode only from X to Y')], 'C',
    r'二極管符號的三角形指向（傳統）電流可以通過的方向，即由 X 至 Y；X 接電池正極一方時二極管處於正向偏壓。電子流方向與傳統電流相反，所以 D 錯。',
    r'The triangle in the diode symbol points in the direction in which (conventional) current can pass, i.e. from X to Y; the diode is forward-biased when X is connected to the positive side of the battery. Electrons flow opposite to the conventional current, so D is wrong.',
    fig=PIC + r'\draw[thick] (0,0) to[D*] (2.4,0); \fill (0,0) circle (1.6pt) node[left] {X}; \fill (2.4,0) circle (1.6pt) node[right] {Y};' + END))

# MC10 易：燈泡電壓加倍
Q.append(mc(1,
    r'一個燈絲燈泡兩端的電壓由 3.0 V 增至 6.0 V。流經燈泡的電流會怎樣改變？',
    r'The voltage across a filament lamp is increased from 3.0 V to 6.0 V. How does the current through the lamp change?',
    ('增加，但少於原來的兩倍', 'It increases, but to less than twice the original value'),
    [('增至原來的兩倍', 'It increases to twice the original value'),
     ('增加至多於原來的兩倍', 'It increases to more than twice the original value'),
     ('保持不變', 'It remains unchanged')], 'A',
    r'電壓增加時燈絲溫度上升，電阻增加，所以 $I=\dfrac{V}{R}$ 增加不足兩倍。B 只適用於歐姆導體。',
    r'As the voltage increases, the filament gets hotter and its resistance increases, so $I=\dfrac{V}{R}$ increases by less than a factor of two. B applies only to an ohmic conductor.'))

# MC11 中：燈泡 A 由 1.0 V 至 4.0 V 電阻增加
r1, r4 = 1 / IA[1], 4 / IA[4]
dR = r4 - r1
wrong_slope = (4 - 1) / (IA[4] - IA[1])
Q.append(mc(2,
    r'下圖顯示一個燈絲燈泡的 $I$–$V$ 線圖。燈泡兩端的電壓由 1.0 V 增至 4.0 V 時，它的電阻增加了多少？',
    r'The figure shows the $I$–$V$ graph of a filament lamp. By how much does the resistance of the lamp increase when the voltage across it increases from 1.0 V to 4.0 V?',
    ohm(dR), [ohm(wrong_slope), ohm(r4), r'0 $\Omega$'], 'B',
    r'1.0 V 時 $R=\dfrac{1.0}{0.20}=%s\ \Omega$；4.0 V 時 $R=\dfrac{4.0}{0.40}=%s\ \Omega$；增加 $%s\ \Omega$。A：計算了 $\dfrac{\Delta V}{\Delta I}=\dfrac{3.0}{0.20}$；C：只計算了 4.0 V 時的電阻；D：誤以為電阻不變。' % (sf(r1, 2), sf(r4, 2), sf(dR, 2)),
    r'At 1.0 V, $R=\dfrac{1.0}{0.20}=%s\ \Omega$; at 4.0 V, $R=\dfrac{4.0}{0.40}=%s\ \Omega$; increase $=%s\ \Omega$. A: $\dfrac{\Delta V}{\Delta I}=\dfrac{3.0}{0.20}$ calculated; C: only the resistance at 4.0 V found; D: resistance wrongly taken as constant.' % (sf(r1, 2), sf(r4, 2), sf(dR, 2)),
    fig=g_bulbA()))

# MC12 中：三個元件 X、Y、Z 的線圖
Q.append(mc(2,
    r'下圖顯示三個元件 X、Y 和 Z 的 $I$–$V$ 線圖。下列哪些陳述是正確的？\\(1) Y 的電阻隨電壓增加而增加。\\(2) X 的 $I$–$V$ 線的斜率等於 X 的電阻。\\(3) $V$ 為負值時，Z 的電阻非常大。',
    r'The figure shows the $I$–$V$ graphs of three components X, Y and Z. Which of the following statements are correct?\\(1) The resistance of Y increases as the voltage increases.\\(2) The gradient of the $I$–$V$ line of X equals the resistance of X.\\(3) The resistance of Z is very large when $V$ is negative.',
    st('13'), [st('1'), st('12'), st('123')], 'C',
    r'(1) 對：Y 的曲線愈來愈平，$\dfrac{V}{I}$ 增加。(2) 錯：$I$–$V$ 線的斜率是 $\dfrac{I}{V}=\dfrac{1}{R}$。(3) 對：Z 是二極管，反向偏壓時幾乎沒有電流。',
    r'(1) Correct: the curve of Y becomes flatter, so $\dfrac{V}{I}$ increases. (2) Wrong: the gradient of an $I$–$V$ line is $\dfrac{I}{V}=\dfrac{1}{R}$. (3) Correct: Z is a diode and passes almost no current when reverse-biased.',
    fig=sketch([SK['lin'], SK['bulb'], SK['diode']], ['X', 'Y', 'Z'])))

# MC13 中：燈泡 B 何時電阻為 25 Ω
Q.append(mc(2,
    r'下圖顯示一個燈絲燈泡的 $I$–$V$ 線圖。燈泡兩端的電壓為多少時，它的電阻為 25 $\Omega$？',
    r'The figure shows the $I$–$V$ graph of a filament lamp. At what voltage across the lamp is its resistance 25 $\Omega$?',
    '4.0 V', ['2.0 V', '6.0 V', '10 V'], 'B',
    r'由線圖逐點計算 $\dfrac{V}{I}$：2.0 V 時 $\dfrac{2.0}{0.10}=20\ \Omega$；4.0 V 時 $\dfrac{4.0}{0.16}=%s\ \Omega$；6.0 V 時 $\dfrac{6.0}{0.20}=30\ \Omega$；10 V 時 $\dfrac{10}{0.25}=40\ \Omega$。所以是 4.0 V。' % sf(4 / 0.16, 2),
    r'Calculate $\dfrac{V}{I}$ from the graph: at 2.0 V, $\dfrac{2.0}{0.10}=20\ \Omega$; at 4.0 V, $\dfrac{4.0}{0.16}=%s\ \Omega$; at 6.0 V, $\dfrac{6.0}{0.20}=30\ \Omega$; at 10 V, $\dfrac{10}{0.25}=40\ \Omega$. Hence 4.0 V.' % sf(4 / 0.16, 2),
    fig=g_bulbB()))
assert abs(4 / 0.16 - 25) < 1e-9

# MC14 中：電壓由 2.0 V 增至 4.0 V 電阻的百分率增加
r2, r4 = 2 / IA[2], 4 / IA[4]
pc = (r4 - r2) / r2 * 100
Q.append(mc(2,
    r'下圖顯示一個燈絲燈泡的 $I$–$V$ 線圖。燈泡兩端的電壓由 2.0 V 增至 4.0 V 時，它的電阻增加了百分之幾？',
    r'The figure shows the $I$–$V$ graph of a filament lamp. By what percentage does the resistance of the lamp increase when the voltage across it increases from 2.0 V to 4.0 V?',
    sf(pc, 2) + r'\%', ['100\\%', sf((r4 - r2) / r4 * 100, 2) + r'\%', '0\\%'], 'A',
    r'$R_{2.0}=\dfrac{2.0}{0.30}=%s\ \Omega$，$R_{4.0}=\dfrac{4.0}{0.40}=%s\ \Omega$，增加 $\dfrac{%s-%s}{%s}\times100\%%=%s\%%$。B：誤以為電壓加倍電阻也加倍；C：除以新的電阻；D：誤以為電阻不變。' % (sf(r2, 3), sf(r4, 3), sf(r4, 3), sf(r2, 3), sf(r2, 3), sf(pc, 2)),
    r'$R_{2.0}=\dfrac{2.0}{0.30}=%s\ \Omega$, $R_{4.0}=\dfrac{4.0}{0.40}=%s\ \Omega$; increase $=\dfrac{%s-%s}{%s}\times100\%%=%s\%%$. B: assumed the resistance doubles when the voltage doubles; C: divided by the new resistance; D: resistance taken as constant.' % (sf(r2, 3), sf(r4, 3), sf(r4, 3), sf(r2, 3), sf(r2, 3), sf(pc, 2)),
    fig=g_bulbA()))

# MC15 中：兩個相同燈泡並聯接 2.0 V
Itot = 2 * IA[2]
Q.append(mc(2,
    r'兩個相同的燈絲燈泡並聯後接到 2.0 V 的電源（內電阻可忽略不計）。每個燈泡的 $I$–$V$ 線圖如下所示。流經電源的總電流是多少？',
    r'Two identical filament lamps are connected in parallel to a 2.0 V supply of negligible internal resistance. The $I$–$V$ graph of each lamp is shown below. What is the total current through the supply?',
    sf(Itot, 2) + ' A', [sf(IA[2], 2) + ' A', sf(IA[1], 2) + ' A', sf(IA[4], 2) + ' A'], 'D',
    r'並聯時每個燈泡兩端的電壓都是 2.0 V，各自的電流為 0.30 A，總電流 $=2\times0.30=%s$ A。A：只計一個燈泡；B：誤當作串聯，每個燈泡分得 1.0 V，電流為 0.20 A；C：讀取 4.0 V（串聯時的總電壓）的電流。' % sf(Itot, 2),
    r'In parallel, each lamp has 2.0 V across it and takes 0.30 A, so the total current $=2\times0.30=%s$ A. A: only one lamp counted; B: treated as a series circuit, each lamp getting 1.0 V and the current being 0.20 A; C: read the current at 4.0 V.' % sf(Itot, 2),
    fig=g_bulbA()))

# MC16 中：二極管——切線斜率倒數 vs V/I
Rtrue = 0.80 / 0.040
Rtan = 1 / (dI(diode, 0.80) / 1000)
Q.append(mc(2,
    r'下圖顯示一個二極管在正向偏壓時的 $I$–$V$ 線圖。一名學生用曲線在 0.80 V 處的切線斜率的倒數來求二極管在 0.80 V 時的電阻。二極管在 0.80 V 時的電阻實際上是多少？',
    r'The figure shows the $I$–$V$ graph of a diode when it is forward-biased. A student uses the reciprocal of the gradient of the tangent to the curve at 0.80 V to find the resistance of the diode at 0.80 V. What is the actual resistance of the diode at 0.80 V?',
    ohm(Rtrue), [ohm(Rtan), ohm(0.040 / 0.80), ohm(0.80 / 40)], 'B',
    r'電阻是 $\dfrac{V}{I}$，不是切線斜率的倒數。0.80 V 時 $I=40$ mA，$R=\dfrac{0.80}{0.040}=%s\ \Omega$。A：切線斜率的倒數（約 %s $\Omega$）；C：計算了 $\dfrac{I}{V}$；D：沒有把 mA 化為 A。' % (sf(Rtrue, 2), sf(Rtan, 2)),
    r'Resistance is $\dfrac{V}{I}$, not the reciprocal of the gradient of the tangent. At 0.80 V, $I=40$ mA, so $R=\dfrac{0.80}{0.040}=%s\ \Omega$. A: reciprocal of the tangent gradient (about %s $\Omega$); C: $\dfrac{I}{V}$ calculated; D: mA not converted to A.' % (sf(Rtrue, 2), sf(Rtan, 2)),
    fig=g_diode(pts=[(0.80, 40, '', 'left')])))

# MC17 中：二極管與電阻器串聯，求 R
Vd, I17, E17 = 0.70, 0.010, 5.0
R17 = (E17 - Vd) / I17
Q.append(mc(2,
    r'一個二極管與一個電阻器 $R$ 串聯，接到 5.0 V 電池（內電阻可忽略不計），二極管處於正向偏壓。電路中的電流為 10 mA。二極管的 $I$–$V$ 線圖如下所示。求 $R$。',
    r'A diode is connected in series with a resistor $R$ to a 5.0 V battery of negligible internal resistance. The diode is forward-biased and the current in the circuit is 10 mA. The $I$–$V$ graph of the diode is shown below. Find $R$.',
    ohm(R17), [ohm(E17 / I17), ohm(Vd / I17), ohm((E17 + Vd) / I17)], 'C',
    r'由線圖，10 mA 時二極管兩端電壓為 0.70 V，所以 $R$ 兩端電壓 $=5.0-0.70=4.3$ V，$R=\dfrac{4.3}{0.010}=%s\ \Omega$。A：忽略了二極管兩端的電壓；B：求出的是二極管的電阻；D：把兩個電壓相加。' % sf(R17, 2),
    r'From the graph, the diode voltage is 0.70 V at 10 mA, so the voltage across $R$ is $5.0-0.70=4.3$ V and $R=\dfrac{4.3}{0.010}=%s\ \Omega$. A: voltage across the diode ignored; B: this is the resistance of the diode; D: the two voltages added.' % sf(R17, 2),
    fig=g_diode()))

# MC18 中：二極管反向串聯電阻器
Q.append(mc(2,
    r'一個二極管與一個 1.0 k$\Omega$ 電阻器串聯，接到 5.0 V 電池（內電阻可忽略不計），二極管處於反向偏壓。下列哪些陳述是正確的？\\(1) 電路中的電流幾乎為零。\\(2) 電阻器兩端的電壓幾乎為零。\\(3) 二極管兩端的電壓約為 5.0 V。',
    r'A diode is connected in series with a 1.0 k$\Omega$ resistor to a 5.0 V battery of negligible internal resistance. The diode is reverse-biased. Which of the following statements are correct?\\(1) The current in the circuit is almost zero.\\(2) The voltage across the resistor is almost zero.\\(3) The voltage across the diode is about 5.0 V.',
    st('123'), [st('1'), st('12'), st('13')], 'D',
    r'反向偏壓的二極管電阻極大，電流幾乎為零 (1)。電阻器兩端電壓 $=IR\approx0$ (2)。電池的電壓幾乎全部落在二極管兩端，約 5.0 V (3)。',
    r'A reverse-biased diode has a very large resistance, so the current is almost zero (1). The voltage across the resistor $=IR\approx0$ (2). Almost all the battery voltage is across the diode, about 5.0 V (3).'))

# MC19 中：V–I 線圖上的燈泡（V 為縱軸）
inv = lambda i: next(v for v in [x / 1000 for x in range(0, 6001)] if bulbA(v) >= i)
VI_pts = [(bulbA(v), v) for v in [x * 0.05 for x in range(0, 121)]]
Pi, Qi = IA[1], IA[4]
Q.append(mc(2,
    r'下圖顯示一個燈絲燈泡的 $V$–$I$ 線圖（$V$ 為縱軸），P 和 Q 是線上的兩點。下列哪一項正確？',
    r'The figure shows the $V$–$I$ graph of a filament lamp ($V$ on the vertical axis). P and Q are two points on the curve. Which of the following is correct?',
    ('燈泡在 Q 的電阻較大，因為 OQ 的斜率比 OP 的大', 'The resistance of the lamp is larger at Q because the gradient of OQ is larger than that of OP'),
    [('燈泡在 Q 的電阻較小，因為 Q 的電流較大', 'The resistance of the lamp is smaller at Q because the current at Q is larger'),
     ('燈泡在任何一點的電阻都等於曲線在該點的切線斜率', 'The resistance of the lamp at any point equals the gradient of the tangent to the curve at that point'),
     ('燈泡在 P 和 Q 的電阻相同，因為燈泡是同一個', 'The resistance of the lamp is the same at P and Q because it is the same lamp')], 'A',
    r'在 $V$–$I$ 線圖中，$R=\dfrac{V}{I}$ 等於由原點至該點連線的斜率。P：$R=\dfrac{1.0}{0.20}=5.0\ \Omega$；Q：$R=\dfrac{4.0}{0.40}=10\ \Omega$。OQ 較斜，所以 Q 的電阻較大。C：電阻不是切線斜率。',
    r'In a $V$–$I$ graph, $R=\dfrac{V}{I}$ equals the gradient of the line joining the origin to the point. P: $R=\dfrac{1.0}{0.20}=5.0\ \Omega$; Q: $R=\dfrac{4.0}{0.40}=10\ \Omega$. OQ is steeper, so the resistance is larger at Q. C: resistance is not the gradient of the tangent.',
    fig=graph((0, 0.5), 0.1, (0, 6), 1, IAX, VAX, [(VI_pts, 'thick'), ([(0, 0), (Pi, 1)], 'dashed'), ([(0, 0), (Qi, 4)], 'dashed')],
              cell=0.8, minor=5, xdec=1, ydec=0, pts=[(Pi, 1, 'P', 'below right'), (Qi, 4, 'Q', 'below right')])))

# MC20 中：完整燈泡線圖，求 −4.0 V 時的電阻
fullA = samp(bulbA, -6, 6, 160)
R20 = 4.0 / 0.40
Q.append(mc(2,
    r'下圖顯示一個燈絲燈泡的完整 $I$–$V$ 線圖（包括電壓為負值的部分）。燈泡兩端的電壓為 $-4.0$ V 時，它的電阻是多少？',
    r'The figure shows the complete $I$–$V$ graph of a filament lamp, including negative voltages. What is the resistance of the lamp when the voltage across it is $-4.0$ V?',
    ohm(R20), [r'$-10\ \Omega$', ohm(0.40 / 4.0), ohm(1.6)], 'B',
    r'$-4.0$ V 時 $I=-0.40$ A，$R=\dfrac{V}{I}=\dfrac{-4.0}{-0.40}=%s\ \Omega$。電阻不會是負數，所以 A 錯；線圖對原點對稱，燈泡的電阻只取決於電壓的大小。C：計算了 $\dfrac{I}{V}$；D：把 $V$ 和 $I$ 相乘。' % sf(R20, 2),
    r'At $-4.0$ V, $I=-0.40$ A, so $R=\dfrac{V}{I}=\dfrac{-4.0}{-0.40}=%s\ \Omega$. Resistance cannot be negative, so A is wrong; the graph is symmetrical about the origin and the resistance depends only on the size of the voltage. C: $\dfrac{I}{V}$ calculated; D: $V$ multiplied by $I$.' % sf(R20, 2),
    fig=graph((-6, 6), 1, (-0.5, 0.5), 0.1, VAX, IAX, [(fullA, 'thick')], cell=0.5, minor=2, xdec=0, ydec=1, xevery=2)))

# MC21 中：二極管在 0.30 V 正向電壓
Q.append(mc(2,
    r'一個二極管處於正向偏壓，兩端的電壓為 0.30 V。下列哪些陳述是正確的？\\(1) 流經二極管的電流幾乎為零。\\(2) 二極管的電阻非常大。\\(3) 二極管的電阻與它在 0.80 V 正向偏壓時相同。',
    r'A diode is forward-biased with a voltage of 0.30 V across it. Which of the following statements are correct?\\(1) The current through the diode is almost zero.\\(2) The resistance of the diode is very large.\\(3) The resistance of the diode is the same as when it is forward-biased at 0.80 V.',
    st('12'), [st('1'), st('23'), st('123')], 'B',
    r'正向電壓未達約 0.6 V 前，二極管幾乎不導電，所以電流幾乎為零、電阻非常大。電壓超過約 0.6 V 後電流急升，電阻大減，所以 (3) 錯。',
    r'Below about 0.6 V in forward bias, a diode hardly conducts, so the current is almost zero and the resistance is very large. Above about 0.6 V the current rises sharply and the resistance drops greatly, so (3) is wrong.'))

# MC22 中：燈泡 B，電流 0.25 A 時的電阻
R22 = 10 / IB[10]
Q.append(mc(2,
    r'下圖顯示一個燈絲燈泡的 $I$–$V$ 線圖。流經燈泡的電流為 0.25 A 時，燈泡的電阻是多少？',
    r'The figure shows the $I$–$V$ graph of a filament lamp. What is the resistance of the lamp when the current through it is 0.25 A?',
    ohm(R22), [ohm(12 / 0.25), ohm(0.25 / 10), ohm(2.5)], 'D',
    r'由線圖，$I=0.25$ A 時 $V=10$ V，$R=\dfrac{10}{0.25}=%s\ \Omega$。A：用了線圖的最大電壓 12 V；B：計算了 $\dfrac{I}{V}$；C：把 $V$ 和 $I$ 相乘。' % sf(R22, 2),
    r'From the graph, $V=10$ V when $I=0.25$ A, so $R=\dfrac{10}{0.25}=%s\ \Omega$. A: the maximum voltage 12 V on the graph used; B: $\dfrac{I}{V}$ calculated; C: $V$ multiplied by $I$.' % sf(R22, 2),
    fig=g_bulbB()))

# MC23 中：兩個相同燈泡串聯接 12 V
Q.append(mc(2,
    r'兩個相同的燈絲燈泡串聯後接到 12 V 電源（內電阻可忽略不計）。每個燈泡的 $I$–$V$ 線圖如下所示。電路中的電流是多少？',
    r'Two identical filament lamps are connected in series to a 12 V supply of negligible internal resistance. The $I$–$V$ graph of each lamp is shown below. What is the current in the circuit?',
    '0.20 A', ['0.27 A', '0.14 A', '0.10 A'], 'A',
    r'兩燈相同而且串聯，各分得 6.0 V，由線圖 6.0 V 時 $I=0.20$ A。B：讀取 12 V 時的電流；C：把 12 V 時的電流 0.27 A 減半（誤以為燈泡電阻不變）；D：讀取 2.0 V 時的電流。',
    r'The two identical lamps in series each get 6.0 V; from the graph $I=0.20$ A at 6.0 V. B: current read at 12 V; C: the current at 12 V (0.27 A) halved, assuming a constant resistance; D: current read at 2.0 V.',
    fig=g_bulbB()))

# MC24 中：兩電阻器串聯後的 I–V 線
Q.append(mc(2,
    r'下圖顯示兩個電阻器 P 和 Q 的 $I$–$V$ 線圖。把 P 和 Q 串聯，再量度該組合的 $I$–$V$ 關係。該組合的 $I$–$V$ 線在哪裏？',
    r'The figure shows the $I$–$V$ graphs of two resistors P and Q. P and Q are connected in series and the $I$–$V$ relationship of the combination is measured. Where does the $I$–$V$ line of the combination lie?',
    ('在 P 和 Q 兩條線下方（比兩者都平）', 'Below the lines of both P and Q (less steep than both)'),
    [('在 P 和 Q 兩條線上方（比兩者都斜）', 'Above the lines of both P and Q (steeper than both)'),
     ('在 P 和 Q 兩條線之間', 'Between the lines of P and Q'),
     ('與 P 的線重疊', 'On the line of P')], 'C',
    r'由線圖，$R_P=\dfrac{4.0}{0.40}=10\ \Omega$，$R_Q=\dfrac{6.0}{0.20}=30\ \Omega$。串聯電阻 $=40\ \Omega$，比兩者都大；$I$–$V$ 線斜率 $=\dfrac{1}{R}$ 最小，所以線最平，在兩線下方。A 是並聯組合的情況。',
    r'From the graph, $R_P=\dfrac{4.0}{0.40}=10\ \Omega$ and $R_Q=\dfrac{6.0}{0.20}=30\ \Omega$. In series the resistance is $40\ \Omega$, larger than both; the gradient $\dfrac{1}{R}$ is the smallest, so the line is the least steep and lies below both. A is the case for a parallel combination.',
    fig=graph((0, 6), 1, (0, 0.6), 0.1, VAX, IAX, [(line(10, 6), 'thick', 'P', (4.6, 0.46), 'left'), (line(30, 6), 'thick', 'Q', (5.6, 0.187), 'below')], cell=0.75, minor=2, xdec=0, ydec=1)))
# ---------- 電路圖 helper ----------
CT = r'\ctikzset{bipoles/length=0.85cm}'


def exp_circ(ox, kind, lab):
    """量度燈泡 I–V 的電路。kind: ok / swap / vrheo / vseries"""
    W, H = 3.6, 1.8
    t = r'\draw (%.2f,%.2f) to[battery1] (%.2f,%.2f) -- (%.2f,%.2f) to[vR] (%.2f,%.2f) -- (%.2f,%.2f);' % (
        ox, H, ox + 1.2, H, ox + 1.6, H, ox + 2.8, H, ox + W, H)
    if kind == 'vrheo':
        t += r'\draw (%.2f,%.2f) -- (%.2f,%.2f) to[rmeter,t=V] (%.2f,%.2f) -- (%.2f,%.2f);' % (ox + 1.6, H, ox + 1.6, H + 0.9, ox + 2.8, H + 0.9, ox + 2.8, H)
        t += r'\fill (%.2f,%.2f) circle (1.4pt) (%.2f,%.2f) circle (1.4pt);' % (ox + 1.6, H, ox + 2.8, H)
    # 右邊直線
    if kind == 'vseries':
        t += r'\draw (%.2f,%.2f) to[rmeter,t=V] (%.2f,0);' % (ox + W, H, ox + W)
    else:
        t += r'\draw (%.2f,%.2f) -- (%.2f,0);' % (ox + W, H, ox + W)
    # 底線：燈 + 電錶
    m2 = 'rmeter,t=V' if kind == 'swap' else 'rmeter,t=A'
    t += r'\draw (%.2f,0) to[%s] (%.2f,0) -- (%.2f,0) to[lamp] (%.2f,0) -- (%.2f,0) -- (%.2f,%.2f);' % (
        ox + W, m2, ox + 2.2, ox + 1.9, ox + 0.3, ox, ox, H)
    # 跨燈泡的電錶
    if kind in ('ok', 'swap'):
        m3 = 'rmeter,t=A' if kind == 'swap' else 'rmeter,t=V'
        t += r'\draw (%.2f,0) -- (%.2f,-0.9) to[%s] (%.2f,-0.9) -- (%.2f,0);' % (ox + 1.9, ox + 1.9, m3, ox + 0.3, ox + 0.3)
        t += r'\fill (%.2f,0) circle (1.4pt) (%.2f,0) circle (1.4pt);' % (ox + 1.9, ox + 0.3)
    t += r'\node at (%.2f,-1.6) {%s};' % (ox + W / 2, lab)
    return t


def exp_fig(order):
    t = PIC + CT
    for k, kind in enumerate(order):
        x = (k % 2) * 4.6
        y = -(k // 2) * 5.0
        t += r'\begin{scope}[shift={(0,%.2f)}]' % y + exp_circ(x, kind, 'ABCD'[k]) + r'\end{scope}'
    return t + END


# MC25 中：量度燈泡 I–V 的正確電路
Q.append(mc(2,
    r'一名學生想量度一個燈泡在不同電壓下的電流，以繪畫它的 $I$–$V$ 線圖。下列哪一個電路正確？',
    r'A student wants to measure the current through a lamp at different voltages in order to plot its $I$–$V$ graph. Which of the following circuits is correct?',
    'B', ['A', 'C', 'D'], 'B',
    r'安培計應與燈泡串聯，伏特計應與燈泡並聯，所以是 B。A：兩個電錶的位置調轉；C：伏特計量度的是變阻器兩端的電壓；D：伏特計與燈泡串聯，電阻極大，電路幾乎沒有電流。',
    r'The ammeter should be in series with the lamp and the voltmeter in parallel with the lamp, so the answer is B. A: the two meters are interchanged; C: the voltmeter measures the voltage across the rheostat; D: the voltmeter is in series with the lamp, and its very large resistance allows almost no current.',
    fig=exp_fig(['swap', 'ok', 'vrheo', 'vseries'])))

# MC26 中：如何得到負電壓部分
Q.append(mc(2,
    r'一名學生已量得一個燈泡在正電壓下的 $I$–$V$ 數據。要得到電壓為負值時的數據，他應該怎樣做？',
    r'A student has obtained the $I$–$V$ data of a lamp for positive voltages. How should he obtain the data for negative voltages?',
    ('把電源的兩極反轉接駁，再重複量度', 'Reverse the connections to the terminals of the power supply and repeat the measurements'),
    [('只把安培計的兩端反轉接駁', 'Reverse the connections to the ammeter only'),
     ('把安培計和伏特計的位置互換', 'Interchange the positions of the ammeter and the voltmeter'),
     ('把變阻器的電阻調至最大', 'Set the rheostat to its maximum resistance')], 'C',
    r'反轉電源令燈泡兩端的電壓和流經它的電流都反向，記錄為負值。A 只令安培計指針反向偏轉，燈泡的電壓方向沒有改變；B 的接法錯誤；D 只改變電流的大小。',
    r'Reversing the supply reverses both the voltage across the lamp and the current through it, which are recorded as negative values. A only makes the ammeter pointer deflect the wrong way; B gives a wrong circuit; D only changes the size of the current.'))

# MC27 難：燈泡與 10 Ω 串聯接 5.0 V
E27, R27 = 5.0, 10.0
I27 = 0.30
assert abs(2.0 + I27 * R27 - E27) < 1e-9 and abs(bulbA(2.0) - I27) < 1e-6
Q.append(mc(3,
    r'一個燈絲燈泡與一個 10 $\Omega$ 電阻器串聯，接到 5.0 V 電源（內電阻可忽略不計）。燈泡的 $I$–$V$ 線圖如下所示。電路中的電流是多少？',
    r'A filament lamp is connected in series with a 10 $\Omega$ resistor to a 5.0 V supply of negligible internal resistance. The $I$–$V$ graph of the lamp is shown below. What is the current in the circuit?',
    '0.30 A', ['0.50 A', '0.40 A', '0.20 A'], 'D',
    r'串聯時電流相同，而且 $V_\text{燈}+IR=5.0$ V。試 $I=0.30$ A：燈泡 2.0 V，電阻器 $0.30\times10=3.0$ V，合共 5.0 V，符合。A：忽略燈泡（$\dfrac{5.0}{10}$）；B：兩者 $I$–$V$ 線的交點（該處各自 4.0 V，合共 8.0 V）；C：只讀了 1.0 V 時的電流。',
    r'In series the current is the same and $V_\text{lamp}+IR=5.0$ V. Try $I=0.30$ A: lamp 2.0 V, resistor $0.30\times10=3.0$ V, total 5.0 V, which fits. A: lamp ignored ($\dfrac{5.0}{10}$); B: intersection of the two $I$–$V$ lines (each 4.0 V there, total 8.0 V); C: current read at 1.0 V only.',
    fig=g_bulbA()))

# MC28 難：燈泡與 20 Ω 並聯，總電流 0.60 A
for v in (2, 3, 4):
    pass
tot = {v: IA[v] + v / 20 for v in (2, 3, 4)}
assert abs(tot[4] - 0.60) < 1e-9 and abs(tot[2] - 0.60) > 0.1 and abs(tot[3] - 0.60) > 0.05
Q.append(mc(3,
    r'一個燈絲燈泡與一個 20 $\Omega$ 電阻器並聯，接到一個可變電源。燈泡的 $I$–$V$ 線圖如下所示。當流經電源的總電流為 0.60 A 時，電源的電壓是多少？',
    r'A filament lamp is connected in parallel with a 20 $\Omega$ resistor to a variable supply. The $I$–$V$ graph of the lamp is shown below. When the total current through the supply is 0.60 A, what is the voltage of the supply?',
    '4.0 V', ['2.0 V', '3.0 V', '6.0 V'], 'C',
    r'並聯時兩者電壓相同，$I_\text{燈}+\dfrac{V}{20}=0.60$ A。4.0 V 時：$0.40+0.20=0.60$ A，符合。2.0 V 時只有 $0.30+0.10=0.40$ A；3.0 V 時 $0.36+0.15=0.51$ A；D：誤用 $0.60\times10$ 等錯誤方法。',
    r'In parallel both have the same voltage, so $I_\text{lamp}+\dfrac{V}{20}=0.60$ A. At 4.0 V: $0.40+0.20=0.60$ A, which fits. At 2.0 V the total is only $0.30+0.10=0.40$ A; at 3.0 V it is $0.36+0.15=0.51$ A; D comes from wrong methods such as $0.60\times10$.',
    fig=g_bulbA()))


def diode_net(rev_batt=False):
    """電池 + L3 在上方；兩條並聯支路：D1 + L1、D2（反向）+ L2。"""
    t = PIC + CT
    a, b = ('(2.4,3)', '(0.6,3)') if rev_batt else ('(0.6,3)', '(2.4,3)')
    t += r'\draw (0,3) -- (0.6,3); \draw %s to[battery1] %s; \draw (2.4,3) -- (2.8,3) to[lamp,l=L$_3$] (4.4,3) -- (5,3) -- (5,0) -- (0,0) -- (0,3);' % (a, b)
    t += r'\draw (0,1.5) -- (0.5,1.5) to[D*,l=D$_1$] (2.1,1.5) -- (2.9,1.5) to[lamp,l=L$_1$] (4.5,1.5) -- (5,1.5);'
    t += r'\draw (2.1,0) to[D*,l_=D$_2$] (0.5,0); \draw (2.9,0) to[lamp,l_=L$_2$] (4.5,0);'
    t += r'\fill (0,1.5) circle (1.6pt) (5,1.5) circle (1.6pt);'
    return t + END


# MC29 難：二極管網絡，哪些燈泡亮
Q.append(mc(3,
    r'下圖所示的電路中，D$_1$ 和 D$_2$ 是二極管，L$_1$、L$_2$ 和 L$_3$ 是相同的燈泡（電池符號中較長的線為正極）。哪些燈泡會亮？',
    r'In the circuit shown, D$_1$ and D$_2$ are diodes, and L$_1$, L$_2$ and L$_3$ are identical lamps. (The longer line of the cell symbol is the positive terminal.) Which lamps light up?',
    ('只有 L$_1$ 和 L$_3$', 'L$_1$ and L$_3$ only'),
    [('只有 L$_2$ 和 L$_3$', 'L$_2$ and L$_3$ only'), ('只有 L$_3$', 'L$_3$ only'), ('L$_1$、L$_2$ 和 L$_3$', 'L$_1$, L$_2$ and L$_3$')], 'A',
    r'電池正極在左面，電流經左邊導線流到兩條支路，在支路中由左向右流。D$_1$ 的三角形指向右，處於正向偏壓，L$_1$ 亮；D$_2$ 指向左，處於反向偏壓，L$_2$ 不亮。電流經右邊導線流經 L$_3$ 返回電池，L$_3$ 也亮。B：弄錯電池的正負極；C：誤以為兩個二極管都阻止電流；D：忽略了二極管的單向導電性。',
    r'The positive terminal is on the left, so current flows down the left wire and from left to right in the two branches. D$_1$ points to the right and is forward-biased, so L$_1$ lights; D$_2$ points to the left and is reverse-biased, so L$_2$ stays off. The current returns through L$_3$, so L$_3$ also lights. B: polarity of the cell reversed; C: assumed both diodes block the current; D: the one-way conduction of diodes ignored.',
    fig=diode_net()))

# MC30 難：燈絲燈泡的弦與切線
Q.append(mc(3,
    r'一個燈絲燈泡兩端的電壓由零逐漸增加。下列哪些有關其 $I$–$V$ 線圖的陳述是正確的？\\(1) 線上各點的 $\dfrac{V}{I}$ 值逐漸增加。\\(2) 曲線的斜率逐漸減小。\\(3) 線上任何一點的電阻等於曲線在該點的切線斜率的倒數。',
    r'The voltage across a filament lamp is gradually increased from zero. Which of the following statements about its $I$–$V$ graph are correct?\\(1) The value of $\dfrac{V}{I}$ at points on the curve gradually increases.\\(2) The gradient of the curve gradually decreases.\\(3) The resistance at any point on the curve equals the reciprocal of the gradient of the tangent at that point.',
    st('12'), [st('1'), st('2'), st('123')], 'D',
    r'(1) 對：$\dfrac{V}{I}$ 即電阻，隨溫度上升而增加。(2) 對：曲線彎向 $V$ 軸，愈來愈平。(3) 錯：電阻是 $\dfrac{V}{I}$，即由原點至該點連線斜率的倒數，不是切線斜率的倒數（曲線不是穿過原點的直線，兩者不相等）。',
    r'(1) Correct: $\dfrac{V}{I}$ is the resistance, which increases as the temperature rises. (2) Correct: the curve bends towards the $V$-axis and becomes flatter. (3) Wrong: resistance is $\dfrac{V}{I}$, the reciprocal of the gradient of the line from the origin to the point, not of the tangent (they differ because the curve is not a straight line through the origin).'))

# MC31 難：兩個不同燈泡串聯，求電阻比
cA = samp(bulbA, 0, 6)
cC = samp(bulbC, 0, 6)
assert abs(bulbC(4) - 0.30) < 1e-6 and abs(bulbA(2) - 0.30) < 1e-6
Q.append(mc(3,
    r'下圖顯示兩個燈絲燈泡 X 和 Y 的 $I$–$V$ 線圖。把 X 和 Y 串聯後接到 6.0 V 電源（內電阻可忽略不計）。此時 X 與 Y 的電阻之比 $R_X:R_Y$ 是多少？',
    r'The figure shows the $I$–$V$ graphs of two filament lamps X and Y. X and Y are connected in series to a 6.0 V supply of negligible internal resistance. What is the ratio of their resistances $R_X:R_Y$?',
    '1 : 2', ['2 : 1', '1 : 1', '3 : 4'], 'B',
    r'串聯時電流相同，兩者電壓之和為 6.0 V。由線圖，$I=0.30$ A 時 $V_X=2.0$ V、$V_Y=4.0$ V，合共 6.0 V。$R_X:R_Y=\dfrac{2.0}{0.30}:\dfrac{4.0}{0.30}=1:2$。A：比例調轉；C：誤以為串聯的兩個燈泡電阻相等；D：比較了兩者各自在 6.0 V 時的電阻（約 13 $\Omega$ 和 17 $\Omega$）。',
    r'In series the current is the same and the voltages add up to 6.0 V. From the graph, at $I=0.30$ A, $V_X=2.0$ V and $V_Y=4.0$ V, total 6.0 V. $R_X:R_Y=\dfrac{2.0}{0.30}:\dfrac{4.0}{0.30}=1:2$. A: ratio inverted; C: assumed the two lamps in series have equal resistances; D: compared the resistances of each lamp at 6.0 V (about 13 $\Omega$ and 17 $\Omega$).',
    fig=graph((0, 6), 1, (0, 0.5), 0.1, VAX, IAX, [(cA, 'thick', 'X', (5.0, bulbA(5.0)), 'above left'), (cC, 'thick', 'Y', (5.4, bulbC(5.4)), 'below right')], cell=0.9, minor=5, xdec=0, ydec=1)))
rx6, ry6 = 6 / bulbA(6), 6 / bulbC(6)
assert sf(rx6 / ry6, 1) != '0.5'

# MC32 難：二極管何時電阻為 20 Ω
Q.append(mc(3,
    r'下圖顯示一個二極管在正向偏壓時的 $I$–$V$ 線圖。二極管兩端的電壓為多少時，它的電阻為 20 $\Omega$？',
    r'The figure shows the $I$–$V$ graph of a diode when it is forward-biased. At what voltage across the diode is its resistance 20 $\Omega$?',
    '0.80 V', ['0.60 V', '0.70 V', '0.75 V'], 'D',
    r'逐點計算 $\dfrac{V}{I}$：0.70 V 時 $\dfrac{0.70}{0.010}=70\ \Omega$；0.75 V 時 $\dfrac{0.75}{0.020}=37.5\ \Omega$；0.80 V 時 $\dfrac{0.80}{0.040}=20\ \Omega$。0.60 V 時電流很小（約 2.5 mA），電阻約 240 $\Omega$。所以答案是 0.80 V。',
    r'Calculate $\dfrac{V}{I}$ point by point: at 0.70 V, $\dfrac{0.70}{0.010}=70\ \Omega$; at 0.75 V, $\dfrac{0.75}{0.020}=37.5\ \Omega$; at 0.80 V, $\dfrac{0.80}{0.040}=20\ \Omega$. At 0.60 V the current is small (about 2.5 mA), giving about 240 $\Omega$. Hence 0.80 V.',
    fig=g_diode()))
assert abs(diode(0.60) - 2.5) < 0.01

# MC33 難：燈泡與未知電阻器串聯
E33, I33 = 6.0, 0.40
R33 = (E33 - 4.0) / I33
Q.append(mc(3,
    r'一個燈絲燈泡與一個電阻器 $R$ 串聯，接到 6.0 V 電源（內電阻可忽略不計）。安培計的讀數為 0.40 A。燈泡的 $I$–$V$ 線圖如下所示。求 $R$。',
    r'A filament lamp is connected in series with a resistor $R$ to a 6.0 V supply of negligible internal resistance. The ammeter reading is 0.40 A. The $I$–$V$ graph of the lamp is shown below. Find $R$.',
    ohm(R33), [ohm(E33 / I33), ohm(4.0 / I33), ohm(E33 / I33 + 4.0 / I33)], 'A',
    r'由線圖，0.40 A 時燈泡兩端電壓為 4.0 V，$R$ 兩端電壓 $=6.0-4.0=2.0$ V，$R=\dfrac{2.0}{0.40}=%s\ \Omega$。B：求出的是整個電路的電阻；C：燈泡的電阻；D：把電路電阻與燈泡電阻相加。' % sf(R33, 2),
    r'From the graph, the lamp voltage is 4.0 V at 0.40 A, so the voltage across $R$ is $6.0-4.0=2.0$ V and $R=\dfrac{2.0}{0.40}=%s\ \Omega$. B: resistance of the whole circuit; C: resistance of the lamp; D: circuit resistance plus lamp resistance.' % sf(R33, 2),
    fig=g_bulbA()))
# =====================================================================
# iv  SQ（20 題）
# =====================================================================
T = 'iv'

# SQ1 易：燈泡 B
Q.append(sq(1,
    r'下圖顯示一個燈絲燈泡的 $I$–$V$ 線圖。',
    r'The figure shows the $I$–$V$ graph of a filament lamp.',
    [P(2, 2, r'求燈泡兩端電壓為 6.0 V 時的電阻。', r'Find the resistance of the lamp when the voltage across it is 6.0 V.',
       r'$I=0.20$ A（由線圖）；$R=\dfrac{6.0}{0.20}$ \quad 1M\\$=30\ \Omega$ \quad 1A',
       r'$I=0.20$ A (from graph); $R=\dfrac{6.0}{0.20}$ \quad 1M\\$=30\ \Omega$ \quad 1A', '1M+1A'),
     P(1, 1, r'流經燈泡的電流為 0.16 A 時，燈泡兩端的電壓是多少？', r'What is the voltage across the lamp when the current through it is 0.16 A?',
       r'4.0 V \quad 1A', r'4.0 V \quad 1A', '1A'),
     P(2, 3, r'這燈泡是否歐姆導體？試用 (a) 和 (b) 的數據解釋你的答案。', r'Is the lamp an ohmic conductor? Explain your answer using the data in (a) and (b).',
       r'4.0 V 時 $R=\dfrac{4.0}{0.16}=25\ \Omega$，與 6.0 V 時的 30 $\Omega$ 不同 \quad 1\\電阻隨電壓改變（$I$ 與 $V$ 不成正比），所以不是歐姆導體 \quad 1',
       r'At 4.0 V, $R=\dfrac{4.0}{0.16}=25\ \Omega$, different from 30 $\Omega$ at 6.0 V \quad 1\\The resistance changes with voltage ($I$ not proportional to $V$), so it is not an ohmic conductor \quad 1', '1+1')],
    fig=g_bulbB()))

# SQ2 中：量度燈泡 I–V 的實驗
V2 = [0.5, 1.0, 2.0, 3.0, 4.0, 5.0]
I2 = [0.10, 0.18, 0.28, 0.34, 0.38, 0.42]
R2a, R2b = 1.0 / 0.18, 5.0 / 0.42
Q.append(sq(2,
    r'一名學生用下圖所示的電路量度一個燈泡在不同電壓下的電流，結果如下表所示。',
    r'A student uses the circuit shown to measure the current through a lamp at different voltages. The results are shown in the table.',
    [P(1, 2, r'說明變阻器在實驗中的作用。', r'State the function of the rheostat in the experiment.',
       r'改變電路中的電流（從而改變燈泡兩端的電壓），以取得多組讀數 \quad 1',
       r'To vary the current in the circuit (and hence the voltage across the lamp) so that several sets of readings can be taken \quad 1', '1'),
     P(2, 3, r'求燈泡兩端電壓為 1.0 V 和 5.0 V 時的電阻。', r'Find the resistance of the lamp when the voltage across it is 1.0 V and 5.0 V.',
       r'1.0 V：$R=\dfrac{1.0}{0.18}=%s\ \Omega$ \quad 1A\\5.0 V：$R=\dfrac{5.0}{0.42}=%s\ \Omega$ \quad 1A' % (sf(R2a, 2), sf(R2b, 2)),
       r'1.0 V: $R=\dfrac{1.0}{0.18}=%s\ \Omega$ \quad 1A\\5.0 V: $R=\dfrac{5.0}{0.42}=%s\ \Omega$ \quad 1A' % (sf(R2a, 2), sf(R2b, 2)), '1A+1A'),
     P(2, 3, r'描述並解釋燈泡的電阻如何隨電壓改變。', r'Describe and explain how the resistance of the lamp changes with the voltage.',
       r'電壓增加時電阻增加 \quad 1\\電流增加令燈絲溫度上升，金屬離子振動加劇，自由電子與離子碰撞更頻繁 \quad 1',
       r'The resistance increases as the voltage increases \quad 1\\A larger current raises the filament temperature; the metal ions vibrate more and the free electrons collide with them more often \quad 1', '1+1'),
     P(1, 2, r'每次調校變阻器後，該學生都等待數秒才記錄讀數。提出一個原因。', r'After each adjustment of the rheostat, the student waits a few seconds before recording the readings. Suggest a reason.',
       r'讓燈絲的溫度（從而電阻）達到穩定，讀數才穩定 \quad 1',
       r'To allow the filament temperature (and hence its resistance) to become steady so that the readings are steady \quad 1', '1')],
    fig=PIC + CT + exp_circ(0, 'ok', '') + r'\begin{scope}[shift={(0,-2.0)}]' +
        table([('$V$ / V', [sf(v, 2) for v in V2]), ('$I$ / A', ['%.2f' % i for i in I2])], hw=1.2, cw=1.0)[len(PIC):-len(END)] + r'\end{scope}' + END))

# SQ3 中：二極管線圖
Rd75 = 0.75 / 0.020
Q.append(sq(2,
    r'下圖顯示一個二極管在正向偏壓時的 $I$–$V$ 線圖。',
    r'The figure shows the $I$–$V$ graph of a diode when it is forward-biased.',
    [P(2, 2, r'求二極管兩端電壓為 0.75 V 時的電阻。', r'Find the resistance of the diode when the voltage across it is 0.75 V.',
       r'$I=20$ mA；$R=\dfrac{0.75}{20\times10^{-3}}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(Rd75, 3),
       r'$I=20$ mA; $R=\dfrac{0.75}{20\times10^{-3}}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(Rd75, 3), '1M+1A'),
     P(2, 3, r'描述二極管的電阻在 0 至 0.8 V 之間如何改變。', r'Describe how the resistance of the diode changes between 0 and 0.8 V.',
       r'電壓低於約 0.5 V 時電流幾乎為零，電阻非常大 \quad 1\\超過約 0.6 V 後電流急升，電阻迅速減小 \quad 1',
       r'Below about 0.5 V the current is almost zero, so the resistance is very large \quad 1\\Above about 0.6 V the current rises sharply and the resistance decreases rapidly \quad 1', '1+1'),
     P(2, 3, r'把二極管反轉接駁，使它兩端有 0.75 V 的反向電壓。流經它的電流大約是多少？解釋你的答案。', r'The diode is reversed so that there is a reverse voltage of 0.75 V across it. What is the approximate current through it? Explain your answer.',
       r'電流約為零 \quad 1\\二極管處於反向偏壓，電阻極大，只容許電流單向通過 \quad 1',
       r'The current is about zero \quad 1\\The diode is reverse-biased and has a very large resistance; it allows current in one direction only \quad 1', '1+1')],
    fig=g_diode()))

# SQ4 中：二極管與電阻器串聯
E4, I4, Vd4 = 4.8, 0.040, 0.80
R4 = (E4 - Vd4) / I4
Q.append(sq(2,
    r'一個二極管與一個電阻器 $R$ 串聯，接到 4.8 V 電池（內電阻可忽略不計），二極管處於正向偏壓。電路中的電流為 40 mA。二極管的 $I$–$V$ 線圖如下所示。',
    r'A diode is connected in series with a resistor $R$ to a 4.8 V battery of negligible internal resistance. The diode is forward-biased and the current in the circuit is 40 mA. The $I$–$V$ graph of the diode is shown below.',
    [P(1, 1, r'由線圖求二極管兩端的電壓。', r'Use the graph to find the voltage across the diode.',
       r'0.80 V \quad 1A', r'0.80 V \quad 1A', '1A'),
     P(2, 2, r'求 $R$。', r'Find $R$.',
       r'$V_R=4.8-0.80=4.0$ V \quad 1M\\$R=\dfrac{4.0}{0.040}=%s\ \Omega$ \quad 1A' % sf(R4, 3),
       r'$V_R=4.8-0.80=4.0$ V \quad 1M\\$R=\dfrac{4.0}{0.040}=%s\ \Omega$ \quad 1A' % sf(R4, 3), '1M+1A'),
     P(2, 3, r'把電池的兩極反轉。寫出電路中的電流及 $R$ 兩端的電壓，並解釋。', r'The battery terminals are reversed. State the current in the circuit and the voltage across $R$, and explain.',
       r'電流約為零，$R$ 兩端電壓約為零 \quad 1\\二極管處於反向偏壓，電阻極大；$V_R=IR\approx0$，電池電壓全落在二極管兩端 \quad 1',
       r'The current is about zero and the voltage across $R$ is about zero \quad 1\\The diode is reverse-biased with a very large resistance; $V_R=IR\approx0$ and the whole battery voltage is across the diode \quad 1', '1+1')],
    fig=g_diode()))

# SQ5 難：燈泡 B 與 20 Ω 串聯接 10 V
assert abs(bulbB(6) - 0.20) < 1e-6 and abs(6 + 0.20 * 20 - 10) < 1e-9
Q.append(sq(3,
    r'一個燈絲燈泡與一個 20 $\Omega$ 電阻器串聯，接到 10 V 電源（內電阻可忽略不計）。燈泡的 $I$–$V$ 線圖如下所示。',
    r'A filament lamp is connected in series with a 20 $\Omega$ resistor to a 10 V supply of negligible internal resistance. The $I$–$V$ graph of the lamp is shown below.',
    [P(1, 2, r'說明為何不能用 $I=\dfrac{10}{20}$ 計算電路中的電流。', r'Explain why the current in the circuit cannot be calculated by $I=\dfrac{10}{20}$.',
       r'燈泡與電阻器串聯，電源的電壓由兩者分擔（燈泡也有電阻），所以電阻器兩端的電壓少於 10 V \quad 1',
       r'The lamp and the resistor are in series and share the supply voltage (the lamp also has resistance), so the voltage across the resistor is less than 10 V \quad 1', '1'),
     P(2, 3, r'證明電路中的電流為 0.20 A。', r'Show that the current in the circuit is 0.20 A.',
       r'$I=0.20$ A 時，燈泡兩端電壓 $=6.0$ V（由線圖）\quad 1M\\電阻器兩端電壓 $=0.20\times20=4.0$ V；$6.0+4.0=10$ V，等於電源電壓 \quad 1',
       r'At $I=0.20$ A, the lamp voltage $=6.0$ V (from graph) \quad 1M\\Resistor voltage $=0.20\times20=4.0$ V; $6.0+4.0=10$ V, equal to the supply voltage \quad 1', '1M+1'),
     P(1, 1, r'求此時燈泡的電阻。', r'Find the resistance of the lamp at this moment.',
       r'$R=\dfrac{6.0}{0.20}=30\ \Omega$ \quad 1A', r'$R=\dfrac{6.0}{0.20}=30\ \Omega$ \quad 1A', '1A'),
     P(2, 3, r'把電阻器換成另一個相同的燈泡，並把電源電壓改為 12 V。求電路中的電流，並解釋。', r'The resistor is replaced by another identical lamp and the supply voltage is changed to 12 V. Find the current in the circuit and explain.',
       r'兩個相同的燈泡串聯，各分得 6.0 V \quad 1\\由線圖，電流 $=0.20$ A（與原來相同）\quad 1A',
       r'Two identical lamps in series each get 6.0 V \quad 1\\From the graph, current $=0.20$ A (same as before) \quad 1A', '1+1A')],
    fig=g_bulbB()))

# SQ6 易：電阻器數據表
V6 = [1.0, 2.0, 3.0, 4.0, 5.0]
I6 = [0.04, 0.08, 0.12, 0.16, 0.20]
R6r = 5.0 / 0.20
I6p = 7.0 / R6r
Q.append(sq(1,
    r'一名學生量度一段定溫下的鎳鉻合金線兩端的電壓 $V$ 及流經它的電流 $I$，結果如下表所示。',
    r'A student measures the voltage $V$ across a nichrome wire kept at constant temperature and the current $I$ through it. The results are shown in the table.',
    [P(1, 2, r'描述這段金屬線的 $I$–$V$ 線圖的形狀。', r'Describe the shape of the $I$–$V$ graph of the wire.',
       r'一條穿過原點的直線 \quad 1', r'A straight line passing through the origin \quad 1', '1'),
     P(2, 2, r'求金屬線的電阻。', r'Find the resistance of the wire.',
       r'$R=\dfrac{V}{I}=\dfrac{5.0}{0.20}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(R6r, 2),
       r'$R=\dfrac{V}{I}=\dfrac{5.0}{0.20}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(R6r, 2), '1M+1A'),
     P(1, 1, r'預測金屬線兩端電壓為 7.0 V 時的電流（溫度不變）。', r'Predict the current when the voltage across the wire is 7.0 V (temperature unchanged).',
       r'$I=\dfrac{7.0}{%s}=%s$ A \quad 1A' % (sf(R6r, 2), sf(I6p, 2)), r'$I=\dfrac{7.0}{%s}=%s$ A \quad 1A' % (sf(R6r, 2), sf(I6p, 2)), '1A')],
    fig=table([('$V$ / V', [sf(v, 2) for v in V6]), ('$I$ / A', ['%.2f' % i for i in I6])])))

# SQ7 中：金屬線在兩個溫度下
Q.append(sq(2,
    r'下圖顯示同一段金屬線在兩個不同溫度 $T_1$ 和 $T_2$ 下的 $I$–$V$ 線圖。',
    r'The figure shows the $I$–$V$ graphs of the same metal wire at two different temperatures $T_1$ and $T_2$.',
    [P(2, 2, r'求金屬線在 $T_1$ 和 $T_2$ 時的電阻。', r'Find the resistance of the wire at $T_1$ and at $T_2$.',
       r'$T_1$：$R=\dfrac{4.0}{0.80}=5.0\ \Omega$ \quad 1A\\$T_2$：$R=\dfrac{4.0}{0.50}=8.0\ \Omega$ \quad 1A',
       r'$T_1$: $R=\dfrac{4.0}{0.80}=5.0\ \Omega$ \quad 1A\\$T_2$: $R=\dfrac{4.0}{0.50}=8.0\ \Omega$ \quad 1A', '1A+1A'),
     P(2, 3, r'$T_1$ 和 $T_2$ 哪一個溫度較高？解釋你的答案。', r'Which temperature, $T_1$ or $T_2$, is higher? Explain your answer.',
       r'$T_2$ 較高 \quad 1\\金屬溫度愈高，離子振動愈劇烈，對自由電子的阻礙愈大，電阻愈大；$T_2$ 時電阻較大 \quad 1',
       r'$T_2$ is higher \quad 1\\The higher the temperature of a metal, the more vigorously its ions vibrate and the more they obstruct the free electrons, so the larger the resistance; the resistance is larger at $T_2$ \quad 1', '1+1'),
     P(1, 2, r'在每一個溫度下，$I$–$V$ 線都是穿過原點的直線。這顯示甚麼？', r'At each temperature, the $I$–$V$ line is a straight line through the origin. What does this show?',
       r'溫度不變時，金屬線的電流與電壓成正比（電阻不變），遵守歐姆定律 \quad 1',
       r'At constant temperature the current is proportional to the voltage (constant resistance), so the wire obeys Ohm’s law \quad 1', '1')],
    fig=graph((0, 5), 1, (0, 1.0), 0.2, VAX, IAX, [(line(5, 5), 'thick', '$T_1$', (5.0, 1.0), 'right'), (line(8, 5), 'thick', '$T_2$', (5.0, 0.625), 'right')], cell=0.8, minor=2, xdec=0, ydec=1,
              pts=[(4, 0.80, '', 'left'), (4, 0.50, '', 'left')])))

# SQ8 中：燈泡完整線圖
Q.append(sq(2,
    r'下圖顯示一個燈絲燈泡的完整 $I$–$V$ 線圖。',
    r'The figure shows the complete $I$–$V$ graph of a filament lamp.',
    [P(2, 3, r'解釋為何線圖對原點對稱。', r'Explain why the graph is symmetrical about the origin.',
       r'反轉電壓只改變電流的方向 \quad 1\\燈絲的電阻只取決於它的溫度，即電流的大小，與電流方向無關 \quad 1',
       r'Reversing the voltage only reverses the direction of the current \quad 1\\The filament resistance depends only on its temperature, i.e. on the size of the current, not on its direction \quad 1', '1+1'),
     P(2, 2, r'求燈泡兩端電壓為 $-2.0$ V 時的電阻。', r'Find the resistance of the lamp when the voltage across it is $-2.0$ V.',
       r'$I=-0.30$ A；$R=\dfrac{-2.0}{-0.30}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(2 / 0.3, 2),
       r'$I=-0.30$ A; $R=\dfrac{-2.0}{-0.30}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(2 / 0.3, 2), '1M+1A'),
     P(1, 2, r'若把燈泡換成二極管，電壓為負值部分的線圖會有甚麼不同？', r'If the lamp is replaced by a diode, how would the graph for negative voltages be different?',
       r'電流幾乎為零（線圖沿 $V$ 軸），不再對原點對稱 \quad 1',
       r'The current would be almost zero (the graph lies along the $V$-axis), so it is no longer symmetrical about the origin \quad 1', '1')],
    fig=graph((-6, 6), 1, (-0.5, 0.5), 0.1, VAX, IAX, [(samp(bulbA, -6, 6, 160), 'thick')], cell=0.5, minor=2, xdec=0, ydec=1, xevery=2)))

# SQ9 難：燈泡 X、Y
assert abs(bulbA(1) - 0.20) < 1e-6 and abs(bulbC(2) - 0.20) < 1e-6
Q.append(sq(3,
    r'下圖顯示兩個燈絲燈泡 X 和 Y 的 $I$–$V$ 線圖。',
    r'The figure shows the $I$–$V$ graphs of two filament lamps X and Y.',
    [P(2, 2, r'把 X 和 Y 並聯，接到 4.0 V 電源（內電阻可忽略不計）。求流經電源的總電流。', r'X and Y are connected in parallel to a 4.0 V supply of negligible internal resistance. Find the total current through the supply.',
       r'$I_X=0.40$ A，$I_Y=0.30$ A \quad 1M\\總電流 $=0.70$ A \quad 1A', r'$I_X=0.40$ A, $I_Y=0.30$ A \quad 1M\\Total current $=0.70$ A \quad 1A', '1M+1A'),
     P(2, 2, r'求 (a) 中 X 和 Y 的電阻。', r'Find the resistances of X and Y in (a).',
       r'$R_X=\dfrac{4.0}{0.40}=10\ \Omega$ \quad 1A\\$R_Y=\dfrac{4.0}{0.30}=%s\ \Omega$ \quad 1A' % sf(4 / 0.3, 3),
       r'$R_X=\dfrac{4.0}{0.40}=10\ \Omega$ \quad 1A\\$R_Y=\dfrac{4.0}{0.30}=%s\ \Omega$ \quad 1A' % sf(4 / 0.3, 3), '1A+1A'),
     P(2, 3, r'把 X 和 Y 改為串聯，接到另一個電源，電路中的電流為 0.20 A。求這電源的電壓，並解釋你的方法。', r'X and Y are instead connected in series to another supply, and the current in the circuit is 0.20 A. Find the voltage of this supply and explain your method.',
       r'串聯時兩者電流同為 0.20 A，由線圖 $V_X=1.0$ V、$V_Y=2.0$ V \quad 1\\電源電壓 $=1.0+2.0=3.0$ V \quad 1A',
       r'In series both carry 0.20 A; from the graph $V_X=1.0$ V and $V_Y=2.0$ V \quad 1\\Supply voltage $=1.0+2.0=3.0$ V \quad 1A', '1+1A')],
    fig=graph((0, 6), 1, (0, 0.5), 0.1, VAX, IAX, [(samp(bulbA, 0, 6), 'thick', 'X', (5.0, bulbA(5.0)), 'above left'), (samp(bulbC, 0, 6), 'thick', 'Y', (5.4, bulbC(5.4)), 'below right')], cell=0.9, minor=5, xdec=0, ydec=1)))


def diode_lamp(ox, fwd, lab):
    t = r'\draw (%.2f,1.8) to[battery1] (%.2f,1.8) -- (%.2f,1.8) -- (%.2f,0);' % (ox + 0.6, ox + 1.6, ox + 3.0, ox + 3.0)
    t += r'\draw (%.2f,1.8) -- (%.2f,1.8) -- (%.2f,0) -- (%.2f,0);' % (ox + 0.6, ox, ox, ox + 0.2)
    if fwd:
        t += r'\draw (%.2f,0) to[D*] (%.2f,0);' % (ox + 0.2, ox + 1.4)
    else:
        t += r'\draw (%.2f,0) to[D*] (%.2f,0);' % (ox + 1.4, ox + 0.2)
    t += r'\draw (%.2f,0) -- (%.2f,0) to[lamp] (%.2f,0) -- (%.2f,0);' % (ox + 1.4, ox + 1.6, ox + 2.8, ox + 3.0)
    t += r'\node at (%.2f,-0.8) {%s};' % (ox + 1.5, lab)
    return t


# SQ10 易：哪個燈泡亮
Q.append(sq(1,
    r'下圖顯示兩個電路 P 和 Q，各由一個電池、一個二極管和一個燈泡組成（電池符號中較長的線為正極）。兩個電路只有二極管的接駁方向不同。',
    r'The figure shows two circuits P and Q, each consisting of a cell, a diode and a lamp. (The longer line of the cell symbol is the positive terminal.) The two circuits differ only in the direction in which the diode is connected.',
    [P(1, 1, r'哪一個電路的燈泡會亮？', r'In which circuit does the lamp light up?',
       r'P \quad 1A', r'P \quad 1A', '1A'),
     P(2, 3, r'解釋你在 (a) 的答案。', r'Explain your answer to (a).',
       r'電流由電池正極流出，在 P 中二極管處於正向偏壓，電阻小，有電流通過 \quad 1\\在 Q 中二極管處於反向偏壓，電阻極大，幾乎沒有電流 \quad 1',
       r'Current leaves the positive terminal; in P the diode is forward-biased with a small resistance, so current flows \quad 1\\In Q the diode is reverse-biased with a very large resistance, so there is almost no current \quad 1', '1+1'),
     P(1, 2, r'提出二極管的一個用途。', r'Suggest one use of a diode.',
       r'例如：保護電器，防止電池接反時有電流通過（或其他合理用途）\quad 1',
       r'e.g. protecting an appliance from current flowing when the batteries are inserted the wrong way round (or other reasonable use) \quad 1', '1')],
    fig=PIC + CT + diode_lamp(0, True, 'P') + diode_lamp(4.2, False, 'Q') + END))

# SQ11 中：切線的誤用
tan_s = 0.20 / 12
Q.append(sq(2,
    r'下圖顯示一個燈絲燈泡的 $I$–$V$ 線圖，虛線是曲線在 6.0 V 處的切線。一名學生說：「燈泡在 6.0 V 時的電阻等於這條切線的斜率的倒數。」',
    r'The figure shows the $I$–$V$ graph of a filament lamp. The dashed line is the tangent to the curve at 6.0 V. A student says, ‘The resistance of the lamp at 6.0 V equals the reciprocal of the gradient of this tangent.’',
    [P(2, 2, r'求切線的斜率的倒數。', r'Find the reciprocal of the gradient of the tangent.',
       r'斜率 $=\dfrac{0.30-0.10}{12-0}=%s$ A V$^{-1}$ \quad 1M\\倒數 $=%s\ \Omega$ \quad 1A' % (sf(tan_s, 3), sf(1 / tan_s, 2)),
       r'Gradient $=\dfrac{0.30-0.10}{12-0}=%s$ A V$^{-1}$ \quad 1M\\Reciprocal $=%s\ \Omega$ \quad 1A' % (sf(tan_s, 3), sf(1 / tan_s, 2)), '1M+1A'),
     P(2, 2, r'求燈泡在 6.0 V 時的實際電阻。', r'Find the actual resistance of the lamp at 6.0 V.',
       r'$I=0.20$ A；$R=\dfrac{6.0}{0.20}$ \quad 1M\\$=30\ \Omega$ \quad 1A', r'$I=0.20$ A; $R=\dfrac{6.0}{0.20}$ \quad 1M\\$=30\ \Omega$ \quad 1A', '1M+1A'),
     P(1, 2, r'解釋該學生的說法為何錯誤。', r'Explain why the student’s statement is wrong.',
       r'電阻定義為 $\dfrac{V}{I}$（由原點至該點連線斜率的倒數）；燈泡的曲線不是穿過原點的直線，切線斜率不等於 $\dfrac{I}{V}$ \quad 1',
       r'Resistance is defined as $\dfrac{V}{I}$ (reciprocal of the gradient of the line from the origin to the point); the curve is not a straight line through the origin, so the tangent gradient does not equal $\dfrac{I}{V}$ \quad 1', '1')],
    fig=g_bulbB([([(0, 0.20 - 6 * (bulbB(6.0001) - bulbB(5.9999)) / 0.0002), (12, 0.20 + 6 * (bulbB(6.0001) - bulbB(5.9999)) / 0.0002)], 'dashed')],
                pts=[(6, 0.20, '', 'above')])))
_ts = (bulbB(6.0001) - bulbB(5.9999)) / 0.0002
assert abs(0.20 - 6 * _ts - 0.10) < 0.002 and abs(0.20 + 6 * _ts - 0.30) < 0.002

# SQ12 易：電阻器線圖（mA）
R12 = 5.0 / 0.020
Q.append(sq(1,
    r'下圖顯示一個電阻器的 $I$–$V$ 線圖。',
    r'The figure shows the $I$–$V$ graph of a resistor.',
    [P(2, 2, r'求電阻器的電阻。', r'Find the resistance of the resistor.',
       r'$R=\dfrac{5.0}{20\times10^{-3}}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(R12, 3), r'$R=\dfrac{5.0}{20\times10^{-3}}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(R12, 3), '1M+1A'),
     P(1, 1, r'求電阻器兩端電壓為 7.5 V 時的電流。', r'Find the current when the voltage across the resistor is 7.5 V.',
       r'$I=\dfrac{7.5}{%s}=0.030$ A（30 mA）\quad 1A' % sf(R12, 3), r'$I=\dfrac{7.5}{%s}=0.030$ A (30 mA) \quad 1A' % sf(R12, 3), '1A'),
     P(2, 2, r'在同一座標上繪畫一個 500 $\Omega$ 電阻器的 $I$–$V$ 線圖，它會經過哪一點？它與原來的線比較，是較斜還是較平？', r'If the $I$–$V$ graph of a 500 $\Omega$ resistor is drawn on the same axes, which point would it pass through? Is it steeper or less steep than the original line?',
       r'經過 (5.0 V, 10 mA)（或 (8.0 V, 16 mA) 等）\quad 1\\較平（斜率 $=\dfrac{1}{R}$ 較小）\quad 1',
       r'It passes through (5.0 V, 10 mA) (or (8.0 V, 16 mA), etc.) \quad 1\\Less steep (gradient $=\dfrac{1}{R}$ is smaller) \quad 1', '1+1')],
    fig=graph((0, 8), 1, (0, 40), 5, VAX, ImAX, [(line(R12, 8, 1000), 'thick')], cell=0.6, minor=2, xdec=0, ydec=0)))
assert abs(7.5 / R12 - 0.030) < 1e-12
# SQ13 中：發光二極管（LED）
VT_L = 0.1 / math.log(2)
led = lambda v: 10 * math.exp((v - 1.9) / VT_L) if v > 0 else 0.0
assert abs(led(2.0) - 20) < 1e-9
E13, I13 = 5.0, 0.020
R13 = (E13 - 2.0) / I13
Q.append(sq(2,
    r'下圖顯示一個發光二極管（LED）在正向偏壓時的 $I$–$V$ 線圖。LED 正常發光時的電流為 20 mA。',
    r'The figure shows the $I$–$V$ graph of a light-emitting diode (LED) when it is forward-biased. The LED works normally with a current of 20 mA.',
    [P(1, 1, r'LED 正常發光時兩端的電壓是多少？', r'What is the voltage across the LED when it works normally?',
       r'2.0 V \quad 1A', r'2.0 V \quad 1A', '1A'),
     P(2, 2, r'LED 與一個電阻器 $R$ 串聯，接到 5.0 V 電池（內電阻可忽略不計），LED 正常發光。求 $R$。', r'The LED is connected in series with a resistor $R$ to a 5.0 V battery of negligible internal resistance, and the LED works normally. Find $R$.',
       r'$V_R=5.0-2.0=3.0$ V \quad 1M\\$R=\dfrac{3.0}{0.020}=%s\ \Omega$ \quad 1A' % sf(R13, 3),
       r'$V_R=5.0-2.0=3.0$ V \quad 1M\\$R=\dfrac{3.0}{0.020}=%s\ \Omega$ \quad 1A' % sf(R13, 3), '1M+1A'),
     P(2, 3, r'利用線圖，解釋為何不應把 LED 直接接到 5.0 V 電池而不串聯電阻器。', r'Using the graph, explain why the LED should not be connected directly to the 5.0 V battery without a series resistor.',
       r'電壓超過約 1.8 V 後，電壓稍為增加，電流便急升 \quad 1\\LED 兩端會有 5.0 V，電流極大，LED 會損壞 \quad 1',
       r'Above about 1.8 V, a small increase in voltage causes a sharp rise in current \quad 1\\With 5.0 V across the LED the current would be very large and the LED would be damaged \quad 1', '1+1')],
    fig=graph((0, 2.5), 0.5, (0, 40), 10, VAX, ImAX, [(samp(led, 0, 2.5, 200, ymax=40), 'thick')], cell=1.0, minor=5, xdec=1, ydec=0)))

# SQ14 難：二極管與 50 Ω 串聯，可變電源
Ea = 0.75 + 0.020 * 50
Eb = 0.80 + 0.040 * 50
Q.append(sq(3,
    r'一個二極管與一個 50 $\Omega$ 電阻器串聯，接到一個可變直流電源（內電阻可忽略不計），二極管處於正向偏壓。二極管的 $I$–$V$ 線圖如下所示。',
    r'A diode is connected in series with a 50 $\Omega$ resistor to a variable d.c. supply of negligible internal resistance. The diode is forward-biased. The $I$–$V$ graph of the diode is shown below.',
    [P(2, 3, r'證明電源電壓為 %s V 時，電路中的電流為 20 mA。' % sf(Ea, 3), r'Show that the current in the circuit is 20 mA when the supply voltage is %s V.' % sf(Ea, 3),
       r'20 mA 時二極管兩端電壓 $=0.75$ V（由線圖）\quad 1M\\電阻器兩端電壓 $=0.020\times50=1.0$ V；$0.75+1.0=%s$ V \quad 1' % sf(Ea, 3),
       r'At 20 mA the diode voltage $=0.75$ V (from graph) \quad 1M\\Resistor voltage $=0.020\times50=1.0$ V; $0.75+1.0=%s$ V \quad 1' % sf(Ea, 3), '1M+1'),
     P(1, 2, r'電源電壓增至 %s V。證明電流變為 40 mA。' % sf(Eb, 3), r'The supply voltage is increased to %s V. Show that the current becomes 40 mA.' % sf(Eb, 3),
       r'40 mA 時：$0.80+0.040\times50=0.80+2.0=%s$ V \quad 1' % sf(Eb, 3), r'At 40 mA: $0.80+0.040\times50=0.80+2.0=%s$ V \quad 1' % sf(Eb, 3), '1'),
     P(2, 2, r'求二極管在 (a) 和 (b) 兩種情況下的電阻。', r'Find the resistance of the diode in (a) and in (b).',
       r'(a)：$\dfrac{0.75}{0.020}=%s\ \Omega$ \quad 1A\\(b)：$\dfrac{0.80}{0.040}=%s\ \Omega$ \quad 1A' % (sf(0.75 / 0.020, 3), sf(0.80 / 0.040, 2)),
       r'(a): $\dfrac{0.75}{0.020}=%s\ \Omega$ \quad 1A\\(b): $\dfrac{0.80}{0.040}=%s\ \Omega$ \quad 1A' % (sf(0.75 / 0.020, 3), sf(0.80 / 0.040, 2)), '1A+1A'),
     P(1, 2, r'電源電壓只增至原來的 %s 倍，電流卻增至兩倍。解釋原因。' % sf(Eb / Ea, 2), r'The supply voltage increases by a factor of only %s, but the current doubles. Explain why.' % sf(Eb / Ea, 2),
       r'二極管的電阻隨電流增加而減小（二極管兩端電壓幾乎不變），電路的總電阻減小 \quad 1',
       r'The resistance of the diode decreases as the current increases (the diode voltage hardly changes), so the total resistance of the circuit decreases \quad 1', '1')],
    fig=g_diode()))
assert sf(Eb / Ea, 2) == '1.6'

# SQ15 中：燈泡數據表，推算冷燈絲電阻
V15 = [0.5, 1.0, 2.0, 4.0, 6.0]
I15 = [0.15, 0.25, 0.36, 0.50, 0.60]
R15 = [v / i for v, i in zip(V15, I15)]
Q.append(sq(2,
    r'一名學生量度一個燈泡在不同電壓下的電流，結果如下表所示。',
    r'A student measures the current through a lamp at different voltages. The results are shown in the table.',
    [P(2, 2, r'求燈泡在 0.5 V 和 6.0 V 時的電阻。', r'Find the resistance of the lamp at 0.5 V and at 6.0 V.',
       r'0.5 V：$\dfrac{0.5}{0.15}=%s\ \Omega$ \quad 1A\\6.0 V：$\dfrac{6.0}{0.60}=%s\ \Omega$ \quad 1A' % (sf(R15[0], 2), sf(R15[4], 2)),
       r'0.5 V: $\dfrac{0.5}{0.15}=%s\ \Omega$ \quad 1A\\6.0 V: $\dfrac{6.0}{0.60}=%s\ \Omega$ \quad 1A' % (sf(R15[0], 2), sf(R15[4], 2)), '1A+1A'),
     P(1, 2, r'描述燈泡的電阻如何隨電壓改變。', r'Describe how the resistance of the lamp changes with the voltage.',
       r'電壓增加時電阻增加（由約 %s $\Omega$ 增至 %s $\Omega$）\quad 1' % (sf(R15[0], 2), sf(R15[4], 2)), r'The resistance increases as the voltage increases (from about %s $\Omega$ to %s $\Omega$) \quad 1' % (sf(R15[0], 2), sf(R15[4], 2)), '1'),
     P(2, 3, r'該學生用萬用電錶的電阻檔（只令很小的電流流經燈絲）量度燈泡未接電源時的電阻。預測讀數會比 (a) 中 0.5 V 時的電阻大還是小，並解釋。', r'The student uses the resistance range of a multimeter (which passes only a very small current) to measure the resistance of the lamp when it is not connected to a supply. Predict whether the reading would be larger or smaller than the resistance at 0.5 V in (a), and explain.',
       r'較小 \quad 1\\電流極小，燈絲處於室溫，溫度比 0.5 V 時低，所以電阻較小 \quad 1',
       r'Smaller \quad 1\\The current is tiny, so the filament is at room temperature, lower than at 0.5 V, and its resistance is smaller \quad 1', '1+1')],
    fig=table([('$V$ / V', [sf(v, 2) if v < 1 else '%.1f' % v for v in V15]), ('$I$ / A', ['%.2f' % i for i in I15])])))

# SQ16 易：兩個電阻器 A、B
Q.append(sq(1,
    r'下圖顯示兩個電阻器 A 和 B 的 $I$–$V$ 線圖。',
    r'The figure shows the $I$–$V$ graphs of two resistors A and B.',
    [P(2, 2, r'求 A 和 B 的電阻。', r'Find the resistances of A and B.',
       r'$R_A=\dfrac{8.0}{0.40}=20\ \Omega$ \quad 1A\\$R_B=\dfrac{8.0}{0.20}=40\ \Omega$ \quad 1A',
       r'$R_A=\dfrac{8.0}{0.40}=20\ \Omega$ \quad 1A\\$R_B=\dfrac{8.0}{0.20}=40\ \Omega$ \quad 1A', '1A+1A'),
     P(1, 1, r'要令 0.15 A 的電流流經 B，B 兩端的電壓應是多少？', r'What voltage across B is needed for a current of 0.15 A through it?',
       r'$V=0.15\times40=6.0$ V \quad 1A', r'$V=0.15\times40=6.0$ V \quad 1A', '1A'),
     P(1, 2, r'在 $I$–$V$ 線圖中，電阻較大的電阻器的線是較斜還是較平？', r'In an $I$–$V$ graph, is the line of the resistor with the larger resistance steeper or less steep?',
       r'較平（斜率 $=\dfrac{1}{R}$）\quad 1', r'Less steep (gradient $=\dfrac{1}{R}$) \quad 1', '1')],
    fig=graph((0, 8), 1, (0, 0.4), 0.05, VAX, IAX, [(line(20, 8), 'thick', 'A', (6.4, 0.32), 'above left'), (line(40, 8), 'thick', 'B', (7.0, 0.175), 'below right')], cell=0.6, minor=2, xdec=0, ydec=2)))

# SQ17 中：燈泡 A 的 V–I 線圖
VI_A = [(bulbA(v), v) for v in [x * 0.05 for x in range(0, 121)]]
Q.append(sq(2,
    r'下圖顯示一個燈絲燈泡的 $V$–$I$ 線圖（$V$ 為縱軸）。',
    r'The figure shows the $V$–$I$ graph of a filament lamp ($V$ on the vertical axis).',
    [P(2, 2, r'求流經燈泡的電流為 0.30 A 時燈泡的電阻。', r'Find the resistance of the lamp when the current through it is 0.30 A.',
       r'$V=2.0$ V；$R=\dfrac{2.0}{0.30}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(2 / 0.3, 2), r'$V=2.0$ V; $R=\dfrac{2.0}{0.30}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(2 / 0.3, 2), '1M+1A'),
     P(1, 1, r'求電流為 0.40 A 時燈泡的電阻。', r'Find the resistance of the lamp when the current is 0.40 A.',
       r'$R=\dfrac{4.0}{0.40}=10\ \Omega$ \quad 1A', r'$R=\dfrac{4.0}{0.40}=10\ \Omega$ \quad 1A', '1A'),
     P(1, 2, r'不用計算，怎樣由 $V$–$I$ 線圖看出燈泡的電阻隨電流增加而增加？', r'Without calculation, how can you tell from the $V$–$I$ graph that the resistance increases with the current?',
       r'由原點至線上各點的連線愈來愈斜（$\dfrac{V}{I}$ 增加）\quad 1', r'The line joining the origin to points on the curve becomes steeper ($\dfrac{V}{I}$ increases) \quad 1', '1'),
     P(2, 3, r'解釋燈泡的電阻為何隨電流增加而增加。', r'Explain why the resistance of the lamp increases with the current.',
       r'電流增加，燈絲溫度上升 \quad 1\\金屬離子振動加劇，與自由電子碰撞更頻繁，電阻增加 \quad 1',
       r'A larger current raises the filament temperature \quad 1\\The metal ions vibrate more vigorously and collide with free electrons more often, so the resistance increases \quad 1', '1+1')],
    fig=graph((0, 0.5), 0.1, (0, 6), 1, IAX, VAX, [(VI_A, 'thick')], cell=0.8, minor=5, xdec=1, ydec=0)))

# SQ18 難：未知元件 X 的數據
V18 = ['$-$2.0', '$-$1.0', '0', '0.50', '0.60', '0.70', '0.80']
I18 = ['0', '0', '0', '0.6', '2.5', '10', '40']
for v, i in ((0.5, 0.6), (0.6, 2.5), (0.7, 10), (0.8, 40)):
    assert abs(diode(v) - i) < 0.03
Q.append(sq(3,
    r'一名學生量度元件 X 兩端的電壓 $V$ 及流經它的電流 $I$，結果如下表所示。',
    r'A student measures the voltage $V$ across a component X and the current $I$ through it. The results are shown in the table.',
    [P(2, 3, r'X 最可能是甚麼元件？用表中的數據解釋。', r'What is X most likely to be? Explain using the data in the table.',
       r'二極管 \quad 1\\電壓為負值時沒有電流（只容許單向導電）；正向電壓超過約 0.6 V 後電流急升 \quad 1',
       r'A diode \quad 1\\There is no current for negative voltages (one-way conduction); above about 0.6 V in the forward direction the current rises sharply \quad 1', '1+1'),
     P(2, 2, r'求 X 在 0.70 V 和 0.80 V 時的電阻。', r'Find the resistance of X at 0.70 V and at 0.80 V.',
       r'0.70 V：$\dfrac{0.70}{10\times10^{-3}}=70\ \Omega$ \quad 1A\\0.80 V：$\dfrac{0.80}{40\times10^{-3}}=20\ \Omega$ \quad 1A',
       r'0.70 V: $\dfrac{0.70}{10\times10^{-3}}=70\ \Omega$ \quad 1A\\0.80 V: $\dfrac{0.80}{40\times10^{-3}}=20\ \Omega$ \quad 1A', '1A+1A'),
     P(1, 2, r'該學生說：「X 的電阻是 20 $\Omega$。」評論這說法。', r'The student says, ‘The resistance of X is 20 $\Omega$.’ Comment on this statement.',
       r'不正確：X 的電阻不是定值，隨電壓（及方向）改變；20 $\Omega$ 只是 0.80 V 時的值 \quad 1',
       r'Not correct: the resistance of X is not constant but changes with the voltage (and its direction); 20 $\Omega$ is only the value at 0.80 V \quad 1', '1'),
     P(1, 2, r'把 X 與一個燈泡串聯接到電池，燈泡不亮。提出一個可能的原因（假設各元件都沒有損壞）。', r'X is connected in series with a lamp to a cell, and the lamp does not light up. Suggest a possible reason, assuming that no component is faulty.',
       r'X 被反向接駁（處於反向偏壓），或電池電壓太小，不足以令 X 導電 \quad 1',
       r'X is connected the wrong way round (reverse-biased), or the cell voltage is too small to make X conduct \quad 1', '1')],
    fig=table([('$V$ / V', V18), ('$I$ / mA', I18)], hw=1.4, cw=0.95)))

# SQ19 易：二極管完整線圖
Q.append(sq(1,
    r'下圖顯示一個二極管的 $I$–$V$ 線圖（$V$ 為正值時二極管處於正向偏壓）。',
    r'The figure shows the $I$–$V$ graph of a diode. (The diode is forward-biased when $V$ is positive.)',
    [P(1, 1, r'二極管兩端電壓為 0.75 V 時的電流是多少？', r'What is the current when the voltage across the diode is 0.75 V?',
       r'20 mA \quad 1A', r'20 mA \quad 1A', '1A'),
     P(2, 2, r'求二極管在 0.70 V 時的電阻。', r'Find the resistance of the diode at 0.70 V.',
       r'$R=\dfrac{0.70}{10\times10^{-3}}$ \quad 1M\\$=70\ \Omega$ \quad 1A', r'$R=\dfrac{0.70}{10\times10^{-3}}$ \quad 1M\\$=70\ \Omega$ \quad 1A', '1M+1A'),
     P(1, 2, r'二極管兩端電壓為 $-0.40$ V 時的電流是多少？二極管此時的電阻大約是怎樣的？', r'What is the current when the voltage across the diode is $-0.40$ V? What can be said about the resistance of the diode then?',
       r'電流為零，電阻非常大 \quad 1', r'The current is zero and the resistance is very large \quad 1', '1')],
    fig=g_diode(neg=True)))


def diode_exp():
    t = PIC + CT
    t += r'\draw (0,2.0) to[battery1] (1.2,2.0) -- (1.8,2.0) to[vR] (3.4,2.0) -- (4.6,2.0) -- (4.6,0);'
    t += r'\draw (4.6,0) to[rmeter,t={\scriptsize mA}] (3.6,0) -- (3.2,0) to[D*] (2.0,0) -- (1.6,0) to[R,l_=$R$] (0.2,0) -- (0,0) -- (0,2.0);'
    t += r'\draw (3.2,0) -- (3.2,-1.0) to[rmeter,t=V] (2.0,-1.0) -- (2.0,0); \fill (3.2,0) circle (1.4pt) (2.0,0) circle (1.4pt);'
    return t + END


# SQ20 中：量度二極管特性的實驗
Q.append(sq(2,
    r'一名學生用下圖所示的電路研究一個二極管的 $I$–$V$ 特性。電路中的 $R$ 是一個保護電阻器（電池符號中較長的線為正極）。',
    r'A student uses the circuit shown to investigate the $I$–$V$ characteristics of a diode. $R$ is a protective resistor. (The longer line of the cell symbol is the positive terminal.)',
    [P(1, 2, r'說明電阻器 $R$ 的作用。', r'State the function of the resistor $R$.',
       r'限制電路中的電流，防止二極管導電時電流過大而損壞 \quad 1', r'To limit the current, preventing a very large current from damaging the diode when it conducts \quad 1', '1'),
     P(1, 2, r'為何用毫安計而不用一般的安培計？', r'Why is a milliammeter used instead of an ordinary ammeter?',
       r'電流只有數十毫安或以下，用毫安計讀數較準確 \quad 1', r'The currents are only tens of milliamperes or less, so a milliammeter gives more accurate readings \quad 1', '1'),
     P(1, 2, r'按圖中的接法，二極管處於正向偏壓還是反向偏壓？', r'As connected in the figure, is the diode forward-biased or reverse-biased?',
       r'反向偏壓（電流由電池正極經 $R$ 由左向右流向二極管，與三角形的指向（向左）相反）\quad 1', r'Reverse-biased (current from the positive terminal passes through $R$ and reaches the diode from the left, opposite to the direction in which the triangle points (to the left)) \quad 1', '1'),
     P(1, 2, r'在 (c) 的接法下，毫安計的讀數是多少？要取得正向偏壓的讀數，應怎樣做？', r'With the connection in (c), what is the milliammeter reading? What should be done to obtain readings for forward bias?',
       r'讀數約為零；把二極管（或電池）的接駁反轉 \quad 1', r'The reading is about zero; reverse the connections of the diode (or the cell) \quad 1', '1')],
    fig=diode_exp()))
# =====================================================================
# iv  S（13 題）
# =====================================================================
T = 'iv'

# S1 易
Rs1 = 2.5 / 0.20
Q.append(s(1, 2, 3,
    r'一個小燈泡兩端的電壓為 2.5 V 時，流經它的電流為 0.20 A。求燈泡此時的電阻。',
    r'When the voltage across a small lamp is 2.5 V, the current through it is 0.20 A. Find the resistance of the lamp at this moment.',
    r'$R=\dfrac{V}{I}=\dfrac{2.5}{0.20}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(Rs1, 3),
    r'$R=\dfrac{V}{I}=\dfrac{2.5}{0.20}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(Rs1, 3)))

# S2 易
Rs2 = 0.72 / 0.018
Q.append(s(1, 2, 3,
    r'一個處於正向偏壓的二極管兩端的電壓為 0.72 V，流經它的電流為 18 mA。求二極管此時的電阻。',
    r'A forward-biased diode has a voltage of 0.72 V across it and a current of 18 mA through it. Find the resistance of the diode at this moment.',
    r'$R=\dfrac{0.72}{18\times10^{-3}}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(Rs2, 2),
    r'$R=\dfrac{0.72}{18\times10^{-3}}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(Rs2, 2)))

# S3 易
Rs3 = 5.0 / 2.0e-6
Q.append(s(1, 2, 3,
    r'一個二極管處於反向偏壓，兩端的電壓為 5.0 V，流經它的電流只有 2.0 $\mu$A。求二極管此時的電阻。',
    r'A diode is reverse-biased with 5.0 V across it, and the current through it is only 2.0 $\mu$A. Find the resistance of the diode at this moment.',
    r'$R=\dfrac{5.0}{2.0\times10^{-6}}$ \quad 1M\\$=%s\ \Omega$（2.5 M$\Omega$）\quad 1A' % sci(Rs3, 2),
    r'$R=\dfrac{5.0}{2.0\times10^{-6}}$ \quad 1M\\$=%s\ \Omega$ (2.5 M$\Omega$) \quad 1A' % sci(Rs3, 2)))

# S4 易
Rs4 = 12 / 0.25 / 2
Q.append(s(1, 2, 3,
    r'兩個相同的燈泡串聯後接到 12 V 電源（內電阻可忽略不計），電路中的電流為 0.25 A。求每個燈泡此時的電阻。',
    r'Two identical lamps are connected in series to a 12 V supply of negligible internal resistance. The current in the circuit is 0.25 A. Find the resistance of each lamp at this moment.',
    r'每個燈泡兩端的電壓 $=\dfrac{12}{2}=6.0$ V \quad 1M\\$R=\dfrac{6.0}{0.25}=%s\ \Omega$ \quad 1A' % sf(Rs4, 2),
    r'Voltage across each lamp $=\dfrac{12}{2}=6.0$ V \quad 1M\\$R=\dfrac{6.0}{0.25}=%s\ \Omega$ \quad 1A' % sf(Rs4, 2)))

# S5 中：燈泡兩個電壓下的電阻差
ra, rb = 1.5 / 0.25, 6.0 / 0.50
Q.append(s(2, 2, 3,
    r'一個燈絲燈泡兩端的電壓為 1.5 V 時，電流為 0.25 A；電壓為 6.0 V 時，電流為 0.50 A。燈泡的電阻增加了多少？',
    r'The current through a filament lamp is 0.25 A when the voltage across it is 1.5 V, and 0.50 A when the voltage is 6.0 V. By how much does the resistance of the lamp increase?',
    r'$R_1=\dfrac{1.5}{0.25}=%s\ \Omega$，$R_2=\dfrac{6.0}{0.50}=%s\ \Omega$ \quad 1M\\增加 $%s\ \Omega$ \quad 1A' % (sf(ra, 2), sf(rb, 2), sf(rb - ra, 2)),
    r'$R_1=\dfrac{1.5}{0.25}=%s\ \Omega$, $R_2=\dfrac{6.0}{0.50}=%s\ \Omega$ \quad 1M\\Increase $=%s\ \Omega$ \quad 1A' % (sf(ra, 2), sf(rb, 2), sf(rb - ra, 2))))

# S6 中：LED 串聯電阻器
Rs6 = (9.0 - 2.1) / 0.015
Q.append(s(2, 2, 3,
    r'一個 LED 正常發光時兩端的電壓為 2.1 V，電流為 15 mA。把它與一個電阻器串聯，接到 9.0 V 電池（內電阻可忽略不計），LED 正常發光。求電阻器的電阻。',
    r'An LED works normally with a voltage of 2.1 V across it and a current of 15 mA. It is connected in series with a resistor to a 9.0 V battery of negligible internal resistance and works normally. Find the resistance of the resistor.',
    r'電阻器兩端電壓 $=9.0-2.1=6.9$ V \quad 1M\\$R=\dfrac{6.9}{0.015}=%s\ \Omega$ \quad 1A' % sf(Rs6, 3),
    r'Voltage across resistor $=9.0-2.1=6.9$ V \quad 1M\\$R=\dfrac{6.9}{0.015}=%s\ \Omega$ \quad 1A' % sf(Rs6, 3)))

# S7 中：二極管串聯 220 Ω
Is7 = (5.0 - 0.70) / 220
Q.append(s(2, 2, 3,
    r'一個二極管與一個 220 $\Omega$ 電阻器串聯，接到 5.0 V 電池（內電阻可忽略不計），二極管處於正向偏壓。已知二極管導電時兩端的電壓為 0.70 V。求電路中的電流。',
    r'A diode is connected in series with a 220 $\Omega$ resistor to a 5.0 V battery of negligible internal resistance. The diode is forward-biased, and the voltage across it is 0.70 V when it conducts. Find the current in the circuit.',
    r'電阻器兩端電壓 $=5.0-0.70=4.3$ V \quad 1M\\$I=\dfrac{4.3}{220}=%s$ A（約 %s mA）\quad 1A' % (sf(Is7, 2), sf(Is7 * 1000, 2)),
    r'Voltage across resistor $=5.0-0.70=4.3$ V \quad 1M\\$I=\dfrac{4.3}{220}=%s$ A (about %s mA) \quad 1A' % (sf(Is7, 2), sf(Is7 * 1000, 2))))

# S8 中：燈泡與 8.0 Ω 串聯
Vs8 = 9.0 - 0.50 * 8.0
Rs8 = Vs8 / 0.50
Q.append(s(2, 2, 3,
    r'一個燈泡與一個 8.0 $\Omega$ 電阻器串聯，接到 9.0 V 電源（內電阻可忽略不計），電路中的電流為 0.50 A。求燈泡此時的電阻。',
    r'A lamp is connected in series with an 8.0 $\Omega$ resistor to a 9.0 V supply of negligible internal resistance. The current in the circuit is 0.50 A. Find the resistance of the lamp at this moment.',
    r'燈泡兩端電壓 $=9.0-0.50\times8.0=%s$ V \quad 1M\\$R=\dfrac{%s}{0.50}=%s\ \Omega$ \quad 1A' % (sf(Vs8, 2), sf(Vs8, 2), sf(Rs8, 2)),
    r'Voltage across lamp $=9.0-0.50\times8.0=%s$ V \quad 1M\\$R=\dfrac{%s}{0.50}=%s\ \Omega$ \quad 1A' % (sf(Vs8, 2), sf(Vs8, 2), sf(Rs8, 2))))

# S9 中：燈泡與電阻器並聯
Ir9 = 0.56 - 0.36
Rs9 = 4.0 / Ir9
Q.append(s(2, 2, 3,
    r'一個燈泡與一個電阻器並聯，接到 4.0 V 電源（內電阻可忽略不計）。流經燈泡的電流為 0.36 A，流經電源的總電流為 0.56 A。求電阻器的電阻。',
    r'A lamp and a resistor are connected in parallel to a 4.0 V supply of negligible internal resistance. The current through the lamp is 0.36 A and the total current through the supply is 0.56 A. Find the resistance of the resistor.',
    r'流經電阻器的電流 $=0.56-0.36=%s$ A \quad 1M\\$R=\dfrac{4.0}{%s}=%s\ \Omega$ \quad 1A' % (sf(Ir9, 2), sf(Ir9, 2), sf(Rs9, 2)),
    r'Current through resistor $=0.56-0.36=%s$ A \quad 1M\\$R=\dfrac{4.0}{%s}=%s\ \Omega$ \quad 1A' % (sf(Ir9, 2), sf(Ir9, 2), sf(Rs9, 2))))

# S10 中：二極管兩個電壓下的電阻比
r10a, r10b = 0.65 / 0.004, 0.78 / 0.030
Q.append(s(2, 2, 3,
    r'一個處於正向偏壓的二極管，電壓為 0.65 V 時電流為 4.0 mA，電壓為 0.78 V 時電流為 30 mA。求二極管在 0.65 V 時的電阻與在 0.78 V 時的電阻之比。',
    r'For a forward-biased diode, the current is 4.0 mA at 0.65 V and 30 mA at 0.78 V. Find the ratio of the resistance of the diode at 0.65 V to that at 0.78 V.',
    r'$R_{0.65}=\dfrac{0.65}{4.0\times10^{-3}}=%s\ \Omega$，$R_{0.78}=\dfrac{0.78}{30\times10^{-3}}=%s\ \Omega$ \quad 1M\\比 $=%s$ \quad 1A' % (sf(r10a, 3), sf(r10b, 2), sf(r10a / r10b, 3)),
    r'$R_{0.65}=\dfrac{0.65}{4.0\times10^{-3}}=%s\ \Omega$, $R_{0.78}=\dfrac{0.78}{30\times10^{-3}}=%s\ \Omega$ \quad 1M\\Ratio $=%s$ \quad 1A' % (sf(r10a, 3), sf(r10b, 2), sf(r10a / r10b, 3))))

# S11 難：開燈一刻的電流
Rhot = 12 / 0.30
Rcold = Rhot / 10
I0s = 12 / Rcold
Q.append(s(3, 3, 4,
    r'一個燈泡在 12 V 下正常發亮時的電流為 0.30 A。燈絲在室溫時的電阻只有正常發亮時的十分之一。把燈泡接到 12 V 電源（內電阻可忽略不計），求接通電源一瞬間的電流，並說明為何燈泡最容易在這一刻燒斷。',
    r'A lamp takes 0.30 A when working normally at 12 V. The resistance of the filament at room temperature is only one-tenth of its value when the lamp is working normally. The lamp is connected to a 12 V supply of negligible internal resistance. Find the current at the instant the supply is switched on, and state why the lamp is most likely to blow at that moment.',
    r'正常發亮時 $R=\dfrac{12}{0.30}=%s\ \Omega$；室溫時 $R=%s\ \Omega$ \quad 1M\\$I=\dfrac{12}{%s}=%s$ A \quad 1A\\接通一刻燈絲仍冷，電阻小，電流很大（約為正常值的 10 倍）\quad 1' % (sf(Rhot, 2), sf(Rcold, 2), sf(Rcold, 2), sf(I0s, 2)),
    r'Working normally, $R=\dfrac{12}{0.30}=%s\ \Omega$; at room temperature $R=%s\ \Omega$ \quad 1M\\$I=\dfrac{12}{%s}=%s$ A \quad 1A\\At switch-on the filament is still cold with a small resistance, so the current is very large (about 10 times the normal value) \quad 1' % (sf(Rhot, 2), sf(Rcold, 2), sf(Rcold, 2), sf(I0s, 2))))

# S12 難：電阻增加 25%
R12a = 3.0 / 0.24
R12b = R12a * 1.25
I12b = 6.0 / R12b
Q.append(s(3, 3, 4,
    r'一個燈絲燈泡兩端的電壓為 3.0 V 時，電流為 0.24 A。電壓增至 6.0 V 時，燈泡的電阻增加了 25\%。求 6.0 V 時的電流，並說明為何電流不是增至原來的兩倍。',
    r'When the voltage across a filament lamp is 3.0 V, the current is 0.24 A. When the voltage is increased to 6.0 V, the resistance of the lamp increases by 25\%. Find the current at 6.0 V, and state why the current does not double.',
    r'$R_{3.0}=\dfrac{3.0}{0.24}=%s\ \Omega$，$R_{6.0}=1.25\times%s=%s\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{%s}=%s$ A \quad 1A\\燈絲溫度上升令電阻增加，所以電流增加不足兩倍 \quad 1' % (sf(R12a, 3), sf(R12a, 3), sf(R12b, 3), sf(R12b, 3), sf(I12b, 2)),
    r'$R_{3.0}=\dfrac{3.0}{0.24}=%s\ \Omega$, $R_{6.0}=1.25\times%s=%s\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{%s}=%s$ A \quad 1A\\The filament gets hotter and its resistance increases, so the current less than doubles \quad 1' % (sf(R12a, 3), sf(R12a, 3), sf(R12b, 3), sf(R12b, 3), sf(I12b, 2))))

# S13 難：兩個不同燈泡串聯
Vx, Vy = 2.4, 9.0 - 2.4
Q.append(s(3, 3, 4,
    r'燈泡 X 和燈泡 Y 串聯後接到 9.0 V 電源（內電阻可忽略不計），電路中的電流為 0.30 A。此時 X 兩端的電壓為 2.4 V。求 X 和 Y 此時的電阻。若把 X 和 Y 改為並聯接到 2.4 V 電源，流經 X 的電流是多少？',
    r'Lamps X and Y are connected in series to a 9.0 V supply of negligible internal resistance, and the current in the circuit is 0.30 A. The voltage across X is then 2.4 V. Find the resistances of X and Y at this moment. If X and Y are instead connected in parallel to a 2.4 V supply, what is the current through X?',
    r'$R_X=\dfrac{2.4}{0.30}=%s\ \Omega$ \quad 1A\\$V_Y=9.0-2.4=%s$ V，$R_Y=\dfrac{%s}{0.30}=%s\ \Omega$ \quad 1A\\X 兩端電壓仍是 2.4 V，所以電流仍是 0.30 A \quad 1A' % (sf(Vx / 0.3, 2), sf(Vy, 2), sf(Vy, 2), sf(Vy / 0.3, 2)),
    r'$R_X=\dfrac{2.4}{0.30}=%s\ \Omega$ \quad 1A\\$V_Y=9.0-2.4=%s$ V, $R_Y=\dfrac{%s}{0.30}=%s\ \Omega$ \quad 1A\\The voltage across X is still 2.4 V, so its current is still 0.30 A \quad 1A' % (sf(Vx / 0.3, 2), sf(Vy, 2), sf(Vy, 2), sf(Vy / 0.3, 2))))
# =====================================================================
# ohm  MC（17 題）
# =====================================================================
T = 'ohm'


def rv_circ(swap=False, labR='$R$'):
    """電池、安培計、電阻器 R、跨接 R 的伏特計。swap=True：兩電錶位置互換。"""
    mA, mV = ('rmeter,t=V', 'rmeter,t=A') if swap else ('rmeter,t=A', 'rmeter,t=V')
    t = PIC + CT
    t += r'\draw (0.8,1.8) to[battery1] (2.0,1.8) -- (3.2,1.8) -- (3.2,0) to[%s] (2.2,0) -- (2.0,0) to[R,l_=%s] (0.6,0) -- (0,0) -- (0,1.8) -- (0.8,1.8);' % (mA, labR)
    t += r'\draw (2.0,0) -- (2.0,-1.0) to[%s] (0.6,-1.0) -- (0.6,0); \fill (2.0,0) circle (1.4pt) (0.6,0) circle (1.4pt);' % mV
    return t + END


# O1 易
Ro1 = 4.5 / 0.030
Q.append(mc(1,
    r'一個電阻器兩端的電壓為 4.5 V 時，流經它的電流為 30 mA。求電阻器的電阻。',
    r'When the voltage across a resistor is 4.5 V, the current through it is 30 mA. Find the resistance of the resistor.',
    ohm(Ro1), [ohm(4.5 / 30), ohm(0.030 / 4.5), ohm(4.5 * 30)], 'C',
    r'$R=\dfrac{V}{I}=\dfrac{4.5}{30\times10^{-3}}=%s\ \Omega$。A：沒有把 mA 化為 A；B：計算了 $\dfrac{I}{V}$；D：把 $V$ 和 $I$ 相乘。' % sf(Ro1, 3),
    r'$R=\dfrac{V}{I}=\dfrac{4.5}{30\times10^{-3}}=%s\ \Omega$. A: mA not converted to A; B: $\dfrac{I}{V}$ calculated; D: $V$ multiplied by $I$.' % sf(Ro1, 3)))

# O2 易
Q.append(mc(1,
    r'一個歐姆導體兩端的電壓加倍（溫度不變）。下列哪些陳述是正確的？\\(1) 流經導體的電流加倍。\\(2) 導體的電阻加倍。\\(3) $\dfrac{V}{I}$ 的值不變。',
    r'The voltage across an ohmic conductor is doubled (temperature unchanged). Which of the following statements are correct?\\(1) The current through the conductor doubles.\\(2) The resistance of the conductor doubles.\\(3) The value of $\dfrac{V}{I}$ is unchanged.',
    st('13'), [st('1'), st('12'), st('123')], 'B',
    r'歐姆導體的 $I\propto V$，電壓加倍時電流也加倍，$\dfrac{V}{I}$（即電阻）不變。電阻由導體本身決定，不會因電壓加倍而加倍，所以 (2) 錯。',
    r'For an ohmic conductor $I\propto V$: doubling the voltage doubles the current and $\dfrac{V}{I}$ (the resistance) is unchanged. The resistance is a property of the conductor and does not double with the voltage, so (2) is wrong.'))

# O3 易
Q.append(mc(1,
    r'歐姆定律指出，流經一個金屬導體的電流與它兩端的電壓成正比。這定律在甚麼條件下成立？',
    r'Ohm’s law states that the current through a metallic conductor is directly proportional to the voltage across it. Under what condition does the law hold?',
    ('導體的溫度（及其他物理狀況）保持不變', 'The temperature (and other physical conditions) of the conductor remains constant'),
    [('電壓必須小於 1 V', 'The voltage must be less than 1 V'),
     ('導體必須以銅製成', 'The conductor must be made of copper'),
     ('電流必須由正極流向負極', 'The current must flow from the positive terminal to the negative terminal')], 'C',
    r'歐姆定律要求導體的溫度等物理狀況不變。燈絲溫度隨電流大增，所以燈泡不遵守歐姆定律。其他選項都不是歐姆定律的條件。',
    r'Ohm’s law requires the temperature and other physical conditions of the conductor to stay constant. A filament gets much hotter as the current increases, so a lamp does not obey Ohm’s law. The other options are not conditions of the law.'))

# O4 易
Vo4 = 2.2e3 * 1.5e-3
Q.append(mc(1,
    r'一個 2.2 k$\Omega$ 電阻器中的電流為 1.5 mA。求電阻器兩端的電壓。',
    r'The current in a 2.2 k$\Omega$ resistor is 1.5 mA. Find the voltage across the resistor.',
    sf(Vo4, 2) + ' V', ['3300 V', sf(1.5e-3 / 2.2e3 * 1e6, 2) + r' $\mu$V', sf(1.5 / 2.2, 2) + ' V'], 'B',
    r'$V=IR=(1.5\times10^{-3})(2.2\times10^{3})=%s$ V。A：沒有把 mA 化為 A；C：計算了 $\dfrac{I}{R}$；D：計算了 $\dfrac{1.5}{2.2}$。' % sf(Vo4, 2),
    r'$V=IR=(1.5\times10^{-3})(2.2\times10^{3})=%s$ V. A: mA not converted to A; C: $\dfrac{I}{R}$ calculated; D: $\dfrac{1.5}{2.2}$ calculated.' % sf(Vo4, 2)))

# O5 易
Q.append(mc(1,
    r'下列哪一個單位與歐姆（$\Omega$）相同？',
    r'Which of the following units is the same as the ohm ($\Omega$)?',
    r'V A$^{-1}$', [r'A V$^{-1}$', r'V A', r'C s$^{-1}$'], 'A',
    r'$R=\dfrac{V}{I}$，所以 1 $\Omega$ = 1 V A$^{-1}$。C s$^{-1}$ 是電流的單位（安培）。',
    r'$R=\dfrac{V}{I}$, so 1 $\Omega$ = 1 V A$^{-1}$. C s$^{-1}$ is the unit of current (ampere).'))

# O6 中：找出異常讀數
Q.append(mc(2,
    r'一名學生量度一個定值電阻器兩端的電壓 $V$ 及流經它的電流 $I$，結果如下表所示。其中一組讀數記錄錯誤。是哪一組？',
    r'A student measures the voltage $V$ across a fixed resistor and the current $I$ through it. The results are shown in the table. One set of readings has been recorded wrongly. Which one?',
    '$V=3.0$ V', ['$V=1.0$ V', '$V=2.0$ V', '$V=5.0$ V'], 'C',
    r'其他各組的 $\dfrac{V}{I}$ 都是 20 $\Omega$，只有 $\dfrac{3.0}{0.18}=%s\ \Omega$ 不同；正確的電流應為 0.15 A。' % sf(3.0 / 0.18, 3),
    r'All the other sets give $\dfrac{V}{I}=20\ \Omega$; only $\dfrac{3.0}{0.18}=%s\ \Omega$ is different. The correct current should be 0.15 A.' % sf(3.0 / 0.18, 3),
    fig=table([('$V$ / V', ['1.0', '2.0', '3.0', '4.0', '5.0']), ('$I$ / A', ['0.05', '0.10', '0.18', '0.20', '0.25'])])))

# O7 中
Io7 = 0.20 * (3.0 + 4.5) / 3.0
Q.append(mc(2,
    r'一個歐姆導體兩端的電壓為 3.0 V 時，電流為 0.20 A。若把電壓增加 4.5 V（溫度不變），電流會變為多少？',
    r'When the voltage across an ohmic conductor is 3.0 V, the current is 0.20 A. If the voltage is increased by 4.5 V (temperature unchanged), what will the current become?',
    sf(Io7, 2) + ' A', ['0.30 A', '0.70 A', '0.20 A'], 'B',
    r'$R=\dfrac{3.0}{0.20}=15\ \Omega$，新電壓 $=3.0+4.5=7.5$ V，$I=\dfrac{7.5}{15}=%s$ A。A：以 4.5 V 作為新電壓；C：把 0.20 A 加上 $\dfrac{7.5}{15}$；D：誤以為電流不變。' % sf(Io7, 2),
    r'$R=\dfrac{3.0}{0.20}=15\ \Omega$; new voltage $=3.0+4.5=7.5$ V, so $I=\dfrac{7.5}{15}=%s$ A. A: 4.5 V taken as the new voltage; C: 0.20 A added to $\dfrac{7.5}{15}$; D: current wrongly taken as unchanged.' % sf(Io7, 2)))

# O8 中
Ro8 = 2.0 / 0.050
Q.append(mc(2,
    r'一個歐姆導體兩端的電壓增加 2.0 V 時，流經它的電流增加 50 mA。求導體的電阻。',
    r'When the voltage across an ohmic conductor increases by 2.0 V, the current through it increases by 50 mA. Find the resistance of the conductor.',
    ohm(Ro8), [ohm(0.050 / 2.0), ohm(2.0 / 50), ohm(Ro8 * 10)], 'D',
    r'歐姆導體的 $I$–$V$ 線是穿過原點的直線，所以 $R=\dfrac{\Delta V}{\Delta I}=\dfrac{2.0}{0.050}=%s\ \Omega$。A：計算了 $\dfrac{\Delta I}{\Delta V}$；B：沒有把 mA 化為 A；C：換算錯誤。' % sf(Ro8, 2),
    r'The $I$–$V$ graph of an ohmic conductor is a straight line through the origin, so $R=\dfrac{\Delta V}{\Delta I}=\dfrac{2.0}{0.050}=%s\ \Omega$. A: $\dfrac{\Delta I}{\Delta V}$ calculated; B: mA not converted to A; C: conversion error.' % sf(Ro8, 2)))

# O9 中：電路圖讀數
Q.append(mc(2,
    r'下圖所示的電路中，安培計的讀數為 0.25 A，伏特計的讀數為 5.0 V。兩個電錶都是理想的。求 $R$。',
    r'In the circuit shown, the ammeter reads 0.25 A and the voltmeter reads 5.0 V. Both meters are ideal. Find $R$.',
    ohm(20), [ohm(0.05), ohm(1.25), ohm(200)], 'C',
    r'伏特計量度 $R$ 兩端的電壓，安培計量度流經 $R$ 的電流：$R=\dfrac{5.0}{0.25}=20\ \Omega$。A：計算了 $\dfrac{I}{V}$；B：把 $V$ 和 $I$ 相乘；D：計算錯誤。',
    r'The voltmeter measures the voltage across $R$ and the ammeter measures the current through $R$: $R=\dfrac{5.0}{0.25}=20\ \Omega$. A: $\dfrac{I}{V}$ calculated; B: $V$ multiplied by $I$; D: calculation error.',
    fig=rv_circ()))

# O10 中
Q.append(mc(2,
    r'把同一電壓分別加在電阻器 X 和電阻器 Y 兩端，流經 X 的電流是流經 Y 的電流的 3 倍。求 $R_X:R_Y$。',
    r'The same voltage is applied across resistor X and across resistor Y in turn. The current through X is 3 times that through Y. Find $R_X:R_Y$.',
    '1 : 3', ['3 : 1', '1 : 9', '9 : 1'], 'A',
    r'電壓相同時 $R=\dfrac{V}{I}\propto\dfrac{1}{I}$，所以 $R_X:R_Y=1:3$。B：以為電阻與電流成正比；C、D：錯誤地把比例平方。',
    r'For the same voltage, $R=\dfrac{V}{I}\propto\dfrac{1}{I}$, so $R_X:R_Y=1:3$. B: resistance taken as proportional to current; C, D: ratio wrongly squared.'))

# O11 中：兩電錶互換
Q.append(mc(2,
    r'下圖所示的電路中，一名學生把安培計和伏特計的位置互換了。電池的電壓為 6.0 V，內電阻可忽略不計。兩個電錶的讀數最可能是怎樣的？',
    r'In the circuit shown, a student has interchanged the positions of the ammeter and the voltmeter. The battery has a voltage of 6.0 V and negligible internal resistance. What are the readings of the two meters most likely to be?',
    ('安培計約為零，伏特計約為 6.0 V', 'Ammeter about zero, voltmeter about 6.0 V'),
    [('安培計讀數很大，伏特計約為零', 'Ammeter very large, voltmeter about zero'),
     ('安培計約為零，伏特計約為零', 'Ammeter about zero, voltmeter about zero'),
     ('兩個電錶的讀數與互換前相同', 'Both readings are the same as before the interchange')], 'B',
    r'伏特計與電池串聯，電阻極大，電路中幾乎沒有電流，所以安培計約為零。由於幾乎沒有電流，$R$ 和安培計兩端的電壓都約為零，電池的電壓幾乎全落在伏特計兩端，讀數約為 6.0 V。',
    r'The voltmeter is now in series with the battery. Its resistance is very large, so there is almost no current and the ammeter reads about zero. With almost no current, the voltages across $R$ and the ammeter are about zero, so almost all the battery voltage is across the voltmeter, which reads about 6.0 V.',
    fig=rv_circ(swap=True)))

# O12 中：R–V 線圖
fsR = [lambda x: 0.8 * x, lambda x: 0.55, lambda x: 0.95 - 0.7 * x, lambda x: 0.1 + 0.85 * x ** 2]
fsR = [fsR[0], fsR[2], fsR[3], fsR[1]]
Q.append(mc(2,
    r'下列哪一個線圖最能表示一個歐姆導體的電阻 $R$ 如何隨它兩端的電壓 $V$ 改變（溫度不變）？',
    r'Which of the following graphs best shows how the resistance $R$ of an ohmic conductor varies with the voltage $V$ across it (temperature unchanged)?',
    'D', ['A', 'B', 'C'], 'D',
    r'歐姆導體的電阻不隨電壓改變，$R$–$V$ 線圖是一條水平線，所以是 D。A 表示 $R\propto V$，是「$R=\dfrac{V}{I}$ 所以 $R$ 與 $V$ 成正比」的錯誤想法；C 類似燈絲燈泡的情況。',
    r'The resistance of an ohmic conductor does not change with the voltage, so the $R$–$V$ graph is a horizontal line: D. A shows $R\propto V$, the misconception that ‘$R=\dfrac{V}{I}$ so $R$ is proportional to $V$’; C is similar to a filament lamp.',
    fig=sketch(fsR, ['A', 'B', 'C', 'D'], xl='$V$', yl='$R$', neg=False, gap=2.4)))

# O13 難：安培計零點誤差
Ro13 = 6.0 / 0.30
Q.append(mc(3,
    r'一個安培計在沒有電流通過時的讀數為 0.02 A。用它和一個準確的伏特計量度一個電阻器，伏特計的讀數為 6.0 V，安培計的讀數為 0.32 A。電阻器的實際電阻是多少？',
    r'An ammeter reads 0.02 A when no current passes through it. It is used with an accurate voltmeter to measure a resistor. The voltmeter reads 6.0 V and the ammeter reads 0.32 A. What is the actual resistance of the resistor?',
    ohm(Ro13), [ohm(6.0 / 0.32), ohm(6.0 / 0.34), ohm(6.0 / 0.02)], 'C',
    r'安培計有 $+0.02$ A 的零點誤差，實際電流 $=0.32-0.02=0.30$ A，$R=\dfrac{6.0}{0.30}=%s\ \Omega$。A：沒有修正零點誤差；B：把誤差加上去；D：只用了零點讀數。' % sf(Ro13, 2),
    r'The ammeter has a zero error of $+0.02$ A, so the actual current $=0.32-0.02=0.30$ A and $R=\dfrac{6.0}{0.30}=%s\ \Omega$. A: zero error not corrected; B: error added instead of subtracted; D: only the zero reading used.' % sf(Ro13, 2)))

# O14 中
Io14 = 9.0 / (12 / 0.40)
Q.append(mc(2,
    r'一個電阻器接到 12 V 電源時，流經它的電流為 0.40 A。若把電源電壓減至 9.0 V（溫度不變），電流會變為多少？',
    r'When a resistor is connected to a 12 V supply, the current through it is 0.40 A. If the supply voltage is reduced to 9.0 V (temperature unchanged), what will the current become?',
    sf(Io14, 2) + ' A', ['0.40 A', sf(0.40 * 12 / 9, 2) + ' A', '0.10 A'], 'B',
    r'$R=\dfrac{12}{0.40}=30\ \Omega$，$I=\dfrac{9.0}{30}=%s$ A（或 $I\propto V$：$0.40\times\dfrac{9.0}{12}$）。A：誤以為電流不變；C：比例倒轉；D：以為電流減少 $\dfrac{3.0}{30}$ 後剩 0.10 A。' % sf(Io14, 2),
    r'$R=\dfrac{12}{0.40}=30\ \Omega$, $I=\dfrac{9.0}{30}=%s$ A (or $I\propto V$: $0.40\times\dfrac{9.0}{12}$). A: current wrongly taken as unchanged; C: ratio inverted; D: took the decrease $\dfrac{3.0}{30}$ as the new current.' % sf(Io14, 2)))
# O15 難
Rx15, Ry15 = 6.0 / 0.30, 9.0 / 0.30
V15t = 0.20 * (Rx15 + Ry15)
Q.append(mc(3,
    r'電阻器 X 兩端的電壓為 6.0 V 時，電流為 0.30 A；電阻器 Y 在電流為 0.30 A 時，兩端的電壓為 9.0 V。兩者都是歐姆導體。把 X 和 Y 串聯，令 0.20 A 的電流流經它們，所需的總電壓是多少？',
    r'Resistor X carries 0.30 A when the voltage across it is 6.0 V; resistor Y has 9.0 V across it when it carries 0.30 A. Both are ohmic conductors. X and Y are connected in series and a current of 0.20 A flows through them. What total voltage is needed?',
    sf(V15t, 2) + ' V', ['15 V', '6.0 V', '4.0 V'], 'C',
    r'$R_X=\dfrac{6.0}{0.30}=20\ \Omega$，$R_Y=\dfrac{9.0}{0.30}=30\ \Omega$。串聯：$V=0.20\times(20+30)=%s$ V。A：直接把 6.0 V 和 9.0 V 相加（那是 0.30 A 時的電壓）；B：只計算了 Y；D：只計算了 X。' % sf(V15t, 2),
    r'$R_X=\dfrac{6.0}{0.30}=20\ \Omega$, $R_Y=\dfrac{9.0}{0.30}=30\ \Omega$. In series: $V=0.20\times(20+30)=%s$ V. A: 6.0 V and 9.0 V simply added (those are the voltages at 0.30 A); B: Y only; D: X only.' % sf(V15t, 2)))

# O16 中：R ∝ V 的錯誤想法
Q.append(mc(2,
    r'一名學生說：「由 $R=\dfrac{V}{I}$ 可知，一個定值電阻器的電阻與它兩端的電壓成正比。」下列哪一項是對這說法最恰當的評論？',
    r'A student says, ‘From $R=\dfrac{V}{I}$, the resistance of a fixed resistor is directly proportional to the voltage across it.’ Which of the following is the most appropriate comment on this statement?',
    (r'不正確。電壓增加時電流按比例增加，$\dfrac{V}{I}$ 保持不變', r'Incorrect. When the voltage increases, the current increases in proportion, so $\dfrac{V}{I}$ stays constant'),
    [('正確，因為公式中 $R$ 與 $V$ 成正比', 'Correct, because $R$ is proportional to $V$ in the formula'),
     ('不正確，電阻應與電壓成反比', 'Incorrect; the resistance should be inversely proportional to the voltage'),
     ('只在電流不變時才正確，而電流一定不變', 'Correct only when the current is constant, and the current is always constant')], 'A',
    r'$R=\dfrac{V}{I}$ 是電阻的定義。對定值電阻器而言，$V$ 加倍時 $I$ 也加倍，所以 $R$ 不變。電阻由導體的物料、尺寸和溫度決定，不由所加的電壓決定。',
    r'$R=\dfrac{V}{I}$ defines resistance. For a fixed resistor, when $V$ doubles $I$ also doubles, so $R$ is unchanged. Resistance is determined by the material, dimensions and temperature of the conductor, not by the applied voltage.'))

# O17 難：電壓增加 3.0 V，電流增加 25%
V17 = 3.0 / 0.25
Q.append(mc(3,
    r'一個歐姆導體兩端的電壓增加 3.0 V 後，流經它的電流增加了 25\%。原來的電壓是多少？',
    r'After the voltage across an ohmic conductor is increased by 3.0 V, the current through it increases by 25\%. What was the original voltage?',
    sf(V17, 2) + ' V', ['0.75 V', '3.0 V', '15 V'], 'D',
    r'$I\propto V$，電流增加 25\%% 即電壓也增加 25\%%：$0.25V=3.0$，$V=%s$ V。A：計算了 $0.25\times3.0$；B：誤把增加量當作原來的電壓；C：求出的是新的電壓。' % sf(V17, 2),
    r'$I\propto V$, so a 25\%% increase in current means a 25\%% increase in voltage: $0.25V=3.0$, $V=%s$ V. A: $0.25\times3.0$ calculated; B: the increase taken as the original voltage; C: this is the new voltage.' % sf(V17, 2)))

# =====================================================================
# ohm  SQ（10 題）
# =====================================================================

# OQ1 易：電路量度
Q.append(sq(1,
    r'下圖所示的電路中，電池的電壓為 6.0 V，內電阻可忽略不計。兩個電錶都是理想的。安培計的讀數為 0.12 A，伏特計的讀數為 3.6 V。',
    r'In the circuit shown, the battery has a voltage of 6.0 V and negligible internal resistance. Both meters are ideal. The ammeter reads 0.12 A and the voltmeter reads 3.6 V.',
    [P(2, 2, r'求電阻器 $R$ 的電阻。', r'Find the resistance of the resistor $R$.',
       r'$R=\dfrac{3.6}{0.12}$ \quad 1M\\$=30\ \Omega$ \quad 1A', r'$R=\dfrac{3.6}{0.12}$ \quad 1M\\$=30\ \Omega$ \quad 1A', '1M+1A'),
     P(1, 1, r'調校變阻器後，伏特計的讀數變為 4.5 V。安培計的讀數是多少？', r'After the rheostat is adjusted, the voltmeter reads 4.5 V. What is the ammeter reading?',
       r'$I=\dfrac{4.5}{30}=0.15$ A \quad 1A', r'$I=\dfrac{4.5}{30}=0.15$ A \quad 1A', '1A'),
     P(1, 2, r'求 (a) 中變阻器兩端的電壓。', r'Find the voltage across the rheostat in (a).',
       r'$6.0-3.6=2.4$ V \quad 1A', r'$6.0-3.6=2.4$ V \quad 1A', '1A')],
    fig=PIC + CT + r'\draw (0.6,1.8) to[battery1] (1.6,1.8) -- (2.0,1.8) to[vR] (3.4,1.8) -- (3.8,1.8) -- (3.8,0) to[rmeter,t=A] (2.6,0) -- (2.3,0) to[R,l_=$R$] (0.8,0) -- (0,0) -- (0,1.8) -- (0.6,1.8);'
        r'\draw (2.3,0) -- (2.3,-1.0) to[rmeter,t=V] (0.8,-1.0) -- (0.8,0); \fill (2.3,0) circle (1.4pt) (0.8,0) circle (1.4pt);' + END))
assert abs(3.6 / 0.12 - 30) < 1e-9 and abs(4.5 / 30 - 0.15) < 1e-12

# OQ2 中：金屬線數據
V2o = [0.6, 1.2, 1.8, 2.4, 3.0]
I2o = [0.20, 0.40, 0.60, 0.70, 1.00]
Q.append(sq(2,
    r'一名學生量度一段金屬線兩端的電壓 $V$ 及流經它的電流 $I$，結果如下表所示。實驗期間金屬線的溫度保持不變。',
    r'A student measures the voltage $V$ across a metal wire and the current $I$ through it. The results are shown in the table. The temperature of the wire is kept constant during the experiment.',
    [P(2, 3, r'計算每組數據的 $\dfrac{V}{I}$，從而找出一個很可能記錄錯誤的讀數。', r'Calculate $\dfrac{V}{I}$ for each set of data, and hence identify a reading which is likely to have been recorded wrongly.',
       r'$\dfrac{V}{I}=3.0,\ 3.0,\ 3.0,\ %s,\ 3.0\ \Omega$ \quad 1\\$V=2.4$ V 的電流（0.70 A）錯誤，應約為 0.80 A \quad 1' % sf(2.4 / 0.7, 2),
       r'$\dfrac{V}{I}=3.0,\ 3.0,\ 3.0,\ %s,\ 3.0\ \Omega$ \quad 1\\The current at $V=2.4$ V (0.70 A) is wrong; it should be about 0.80 A \quad 1' % sf(2.4 / 0.7, 2), '1+1'),
     P(2, 2, r'這段金屬線是否遵守歐姆定律？解釋你的答案。', r'Does the wire obey Ohm’s law? Explain your answer.',
       r'是 \quad 1\\（除錯誤讀數外）$\dfrac{V}{I}$ 不變，即在溫度不變下 $I\propto V$ \quad 1',
       r'Yes \quad 1\\(Apart from the wrong reading) $\dfrac{V}{I}$ is constant, i.e. $I\propto V$ at constant temperature \quad 1', '1+1'),
     P(1, 1, r'預測金屬線兩端電壓為 4.5 V 時的電流。', r'Predict the current when the voltage across the wire is 4.5 V.',
       r'$I=\dfrac{4.5}{3.0}=1.5$ A \quad 1A', r'$I=\dfrac{4.5}{3.0}=1.5$ A \quad 1A', '1A')],
    fig=table([('$V$ / V', ['%.1f' % v for v in V2o]), ('$I$ / A', ['%.2f' % i for i in I2o])])))

# OQ3 中：驗證歐姆定律的實驗步驟
Q.append(sq(2,
    r'一名學生要用一段鎳鉻合金線、電池、開關、變阻器、安培計、伏特計及連接導線驗證歐姆定律。',
    r'A student wants to verify Ohm’s law using a nichrome wire, a battery, a switch, a rheostat, an ammeter, a voltmeter and connecting wires.',
    [P(2, 3, r'說明安培計和伏特計應怎樣連接。', r'State how the ammeter and the voltmeter should be connected.',
       r'安培計與金屬線串聯 \quad 1\\伏特計與金屬線並聯（接在金屬線兩端）\quad 1',
       r'The ammeter in series with the wire \quad 1\\The voltmeter in parallel with the wire (across its ends) \quad 1', '1+1'),
     P(2, 4, r'描述該學生應怎樣取得數據及處理數據，以驗證歐姆定律。', r'Describe how the student should obtain and process the data to verify Ohm’s law.',
       r'調校變阻器，記錄多組（至少五組）$V$ 和 $I$ 的讀數 \quad 1\\繪畫 $I$–$V$ 線圖；若是一條穿過原點的直線（或 $\dfrac{V}{I}$ 不變），即驗證了歐姆定律 \quad 1',
       r'Adjust the rheostat and record several (at least five) sets of $V$ and $I$ \quad 1\\Plot an $I$–$V$ graph; a straight line through the origin (or constant $\dfrac{V}{I}$) verifies Ohm’s law \quad 1', '1+1'),
     P(1, 2, r'為何每次讀取讀數後應立即斷開開關？', r'Why should the switch be opened immediately after each set of readings is taken?',
       r'避免電流令金屬線發熱、溫度上升（令電阻改變）\quad 1', r'To prevent the current from heating the wire and raising its temperature (which would change its resistance) \quad 1', '1')]))

# OQ4 易：4.7 kΩ 電阻器
I4o = 9.0 / 4.7e3
Q.append(sq(1,
    r'一個電阻器上標有「4.7 k$\Omega$」。把它接到 9.0 V 電池（內電阻可忽略不計）。',
    r'A resistor is marked ‘4.7 k$\Omega$’. It is connected to a 9.0 V battery of negligible internal resistance.',
    [P(2, 2, r'求流經電阻器的電流，答案以 mA 為單位。', r'Find the current through the resistor in mA.',
       r'$I=\dfrac{9.0}{4.7\times10^{3}}$ \quad 1M\\$=%s$ mA \quad 1A' % sf(I4o * 1000, 2), r'$I=\dfrac{9.0}{4.7\times10^{3}}$ \quad 1M\\$=%s$ mA \quad 1A' % sf(I4o * 1000, 2), '1M+1A'),
     P(1, 1, r'要令電流變為 1.0 mA，電阻器兩端的電壓應是多少？', r'What voltage across the resistor would give a current of 1.0 mA?',
       r'$V=(1.0\times10^{-3})(4.7\times10^{3})=4.7$ V \quad 1A', r'$V=(1.0\times10^{-3})(4.7\times10^{3})=4.7$ V \quad 1A', '1A')]))

# OQ5 中：電阻器 P、Q
Rp5, Rq5 = 6.0 / 0.50, 6.0 / 0.20
Q.append(sq(2,
    r'把 6.0 V 的電壓分別加在電阻器 P 和電阻器 Q 兩端，流經 P 和 Q 的電流分別為 0.50 A 和 0.20 A。兩者都是歐姆導體。',
    r'A voltage of 6.0 V is applied across resistor P and across resistor Q in turn. The currents through P and Q are 0.50 A and 0.20 A respectively. Both are ohmic conductors.',
    [P(2, 2, r'求 P 和 Q 的電阻。', r'Find the resistances of P and Q.',
       r'$R_P=\dfrac{6.0}{0.50}=%s\ \Omega$ \quad 1A\\$R_Q=\dfrac{6.0}{0.20}=%s\ \Omega$ \quad 1A' % (sf(Rp5, 2), sf(Rq5, 2)),
       r'$R_P=\dfrac{6.0}{0.50}=%s\ \Omega$ \quad 1A\\$R_Q=\dfrac{6.0}{0.20}=%s\ \Omega$ \quad 1A' % (sf(Rp5, 2), sf(Rq5, 2)), '1A+1A'),
     P(1, 1, r'流經 Q 的電流為 0.50 A 時，Q 兩端的電壓是多少？', r'What is the voltage across Q when the current through it is 0.50 A?',
       r'$V=0.50\times%s=%s$ V \quad 1A' % (sf(Rq5, 2), sf(0.5 * Rq5, 2)), r'$V=0.50\times%s=%s$ V \quad 1A' % (sf(Rq5, 2), sf(0.5 * Rq5, 2)), '1A'),
     P(2, 2, r'在同一座標上繪畫 P 和 Q 的 $I$–$V$ 線圖時，哪一條線較斜？解釋你的答案。', r'If the $I$–$V$ graphs of P and Q are drawn on the same axes, which line is steeper? Explain your answer.',
       r'P 的線較斜 \quad 1\\$I$–$V$ 線的斜率 $=\dfrac{1}{R}$，P 的電阻較小 \quad 1', r'The line of P is steeper \quad 1\\The gradient of an $I$–$V$ line is $\dfrac{1}{R}$ and P has the smaller resistance \quad 1', '1+1')]))

# OQ6 難：伏特計零點誤差
V6o = [1.1, 2.1, 3.1, 4.1]
I6o = [0.05, 0.10, 0.15, 0.20]
Q.append(sq(3,
    r'一名學生量度一個定值電阻器的 $V$ 和 $I$，結果如下表所示。他發現伏特計在沒有接入電路時的讀數為 0.1 V。',
    r'A student measures $V$ and $I$ for a fixed resistor. The results are shown in the table. He finds that the voltmeter reads 0.1 V when it is not connected to any circuit.',
    [P(1, 2, r'若直接用表中數據繪畫 $V$–$I$ 線圖（$V$ 為縱軸），線圖有甚麼特徵？', r'If a $V$–$I$ graph ($V$ on the vertical axis) is plotted directly from the data, what feature would the graph have?',
       r'是一條直線，但不穿過原點（在 $V$ 軸上有 0.1 V 的截距）\quad 1', r'A straight line that does not pass through the origin (intercept of 0.1 V on the $V$-axis) \quad 1', '1'),
     P(2, 3, r'求電阻器的實際電阻。', r'Find the actual resistance of the resistor.',
       r'修正後 $V=1.0,\ 2.0,\ 3.0,\ 4.0$ V \quad 1M\\$R=\dfrac{4.0}{0.20}=20\ \Omega$（或用斜率 $\dfrac{4.1-1.1}{0.20-0.05}$）\quad 1A',
       r'Corrected $V=1.0,\ 2.0,\ 3.0,\ 4.0$ V \quad 1M\\$R=\dfrac{4.0}{0.20}=20\ \Omega$ (or from the gradient $\dfrac{4.1-1.1}{0.20-0.05}$) \quad 1A', '1M+1A'),
     P(2, 2, r'另一名學生直接用 $\dfrac{4.1}{0.20}$ 計算電阻。求他的答案的百分誤差。', r'Another student calculates the resistance directly as $\dfrac{4.1}{0.20}$. Find the percentage error in his answer.',
       r'$\dfrac{4.1}{0.20}=%s\ \Omega$ \quad 1M\\百分誤差 $=\dfrac{%s-20}{20}\times100\%%=%s\%%$ \quad 1A' % (sf(4.1 / 0.2, 3), sf(4.1 / 0.2, 3), sf((4.1 / 0.2 - 20) / 20 * 100, 2)),
       r'$\dfrac{4.1}{0.20}=%s\ \Omega$ \quad 1M\\Percentage error $=\dfrac{%s-20}{20}\times100\%%=%s\%%$ \quad 1A' % (sf(4.1 / 0.2, 3), sf(4.1 / 0.2, 3), sf((4.1 / 0.2 - 20) / 20 * 100, 2)), '1M+1A')],
    fig=table([('$V$ / V', ['%.1f' % v for v in V6o]), ('$I$ / A', ['%.2f' % i for i in I6o])])))
assert abs((4.1 - 1.1) / (0.20 - 0.05) - 20) < 1e-9

# OQ7 中：V–I 線圖與錯誤想法
Q.append(sq(2,
    r'下圖顯示一個電阻器的 $V$–$I$ 線圖（$V$ 為縱軸）。一名學生說：「線上的電壓愈大，電阻器的電阻便愈大。」',
    r'The figure shows the $V$–$I$ graph of a resistor ($V$ on the vertical axis). A student says, ‘The larger the voltage on the line, the larger the resistance of the resistor.’',
    [P(2, 2, r'求電阻器兩端電壓為 2.0 V 和 8.0 V 時的電阻。', r'Find the resistance of the resistor when the voltage across it is 2.0 V and 8.0 V.',
       r'2.0 V：$\dfrac{2.0}{0.050}=40\ \Omega$ \quad 1A\\8.0 V：$\dfrac{8.0}{0.20}=40\ \Omega$ \quad 1A', r'2.0 V: $\dfrac{2.0}{0.050}=40\ \Omega$ \quad 1A\\8.0 V: $\dfrac{8.0}{0.20}=40\ \Omega$ \quad 1A', '1A+1A'),
     P(2, 3, r'評論該學生的說法。', r'Comment on the student’s statement.',
       r'說法錯誤；電壓增加時電流按比例增加 \quad 1\\$\dfrac{V}{I}$ 不變（線圖是穿過原點的直線），電阻不變 \quad 1',
       r'The statement is wrong; when the voltage increases the current increases in proportion \quad 1\\$\dfrac{V}{I}$ is constant (the graph is a straight line through the origin), so the resistance is unchanged \quad 1', '1+1')],
    fig=graph((0, 0.25), 0.05, (0, 10), 2, IAX, VAX, [([(0, 0), (0.25, 10)], 'thick')], cell=0.9, minor=5, xdec=2, ydec=0,
              pts=[(0.05, 2.0, '', 'left'), (0.20, 8.0, '', 'left')])))

# OQ8 易：歐姆定律
Q.append(sq(1,
    r'歐姆定律描述金屬導體中電流與電壓的關係。',
    r'Ohm’s law describes the relationship between the current and the voltage for a metallic conductor.',
    [P(2, 2, r'寫出歐姆定律，並說明它成立的條件。', r'State Ohm’s law and the condition under which it holds.',
       r'流經金屬導體的電流與它兩端的電壓成正比 \quad 1\\條件：溫度（及其他物理狀況）不變 \quad 1',
       r'The current through a metallic conductor is directly proportional to the voltage across it \quad 1\\Condition: temperature (and other physical conditions) constant \quad 1', '1+1'),
     P(2, 2, r'一個歐姆導體兩端的電壓為 1.5 V 時，電流為 0.060 A。求它的電阻，以及電壓為 4.0 V 時的電流。', r'An ohmic conductor carries 0.060 A when the voltage across it is 1.5 V. Find its resistance and the current when the voltage is 4.0 V.',
       r'$R=\dfrac{1.5}{0.060}=25\ \Omega$ \quad 1A\\$I=\dfrac{4.0}{25}=0.16$ A \quad 1A', r'$R=\dfrac{1.5}{0.060}=25\ \Omega$ \quad 1A\\$I=\dfrac{4.0}{25}=0.16$ A \quad 1A', '1A+1A')]))
assert abs(1.5 / 0.060 - 25) < 1e-9

# OQ9 中：大電流時金屬線發熱
Q.append(sq(2,
    r'一名學生量度一段幼銅線的 $I$–$V$ 數據。電流較小時，$I$–$V$ 線是穿過原點的直線；電流很大時，線圖開始彎向 $V$ 軸。',
    r'A student obtains $I$–$V$ data for a thin copper wire. At small currents the $I$–$V$ graph is a straight line through the origin; at very large currents the graph starts to bend towards the $V$-axis.',
    [P(1, 2, r'電流較小時，銅線的電阻怎樣隨電壓改變？', r'At small currents, how does the resistance of the wire change with the voltage?',
       r'電阻不變 \quad 1', r'The resistance is constant \quad 1', '1'),
     P(2, 3, r'解釋為何電流很大時線圖彎向 $V$ 軸。', r'Explain why the graph bends towards the $V$-axis at very large currents.',
       r'大電流令銅線發熱，溫度上升 \quad 1\\電阻增加，電壓增加時電流增加較少 \quad 1', r'The large current heats the wire and its temperature rises \quad 1\\Its resistance increases, so the current increases less as the voltage increases \quad 1', '1+1'),
     P(1, 2, r'提出一個方法，令銅線在大電流時仍大致遵守歐姆定律。', r'Suggest a way to make the wire still roughly obey Ohm’s law at large currents.',
       r'把銅線浸在水中（或其他方法）令它保持溫度不變；或每次讀數後立即斷開電路 \quad 1', r'Keep its temperature constant, e.g. by immersing the wire in water; or switch off immediately after each reading \quad 1', '1')]))

# OQ10 難：R 與 10 Ω 串聯
E10, VR10, Rf = 6.0, 4.0, 10.0
I10 = (E10 - VR10) / Rf
R10 = VR10 / I10
E10b = 9.0
VR10b = E10b * R10 / (R10 + Rf)
Q.append(sq(3,
    r'一個未知電阻器 $R$ 與一個 10 $\Omega$ 電阻器串聯，接到 6.0 V 電池（內電阻可忽略不計）。一個理想伏特計接在 $R$ 兩端，讀數為 4.0 V。兩個電阻器都是歐姆導體。',
    r'An unknown resistor $R$ is connected in series with a 10 $\Omega$ resistor to a 6.0 V battery of negligible internal resistance. An ideal voltmeter connected across $R$ reads 4.0 V. Both resistors are ohmic conductors.',
    [P(2, 2, r'求電路中的電流。', r'Find the current in the circuit.',
       r'10 $\Omega$ 電阻器兩端電壓 $=6.0-4.0=2.0$ V \quad 1M\\$I=\dfrac{2.0}{10}=%s$ A \quad 1A' % sf(I10, 2), r'Voltage across the 10 $\Omega$ resistor $=6.0-4.0=2.0$ V \quad 1M\\$I=\dfrac{2.0}{10}=%s$ A \quad 1A' % sf(I10, 2), '1M+1A'),
     P(1, 1, r'求 $R$。', r'Find $R$.',
       r'$R=\dfrac{4.0}{%s}=%s\ \Omega$ \quad 1A' % (sf(I10, 2), sf(R10, 2)), r'$R=\dfrac{4.0}{%s}=%s\ \Omega$ \quad 1A' % (sf(I10, 2), sf(R10, 2)), '1A'),
     P(2, 3, r'把電池換成 9.0 V 電池（內電阻可忽略不計）。求伏特計的新讀數。', r'The battery is replaced by a 9.0 V battery of negligible internal resistance. Find the new voltmeter reading.',
       r'$I=\dfrac{9.0}{%s+10}=%s$ A \quad 1M\\$V=%s\times%s=%s$ V \quad 1A' % (sf(R10, 2), sf(E10b / (R10 + Rf), 2), sf(E10b / (R10 + Rf), 2), sf(R10, 2), sf(VR10b, 2)),
       r'$I=\dfrac{9.0}{%s+10}=%s$ A \quad 1M\\$V=%s\times%s=%s$ V \quad 1A' % (sf(R10, 2), sf(E10b / (R10 + Rf), 2), sf(E10b / (R10 + Rf), 2), sf(R10, 2), sf(VR10b, 2)), '1M+1A')],
    fig=PIC + CT + r'\draw (0.8,1.6) to[battery1] (2.0,1.6) -- (3.4,1.6) -- (3.4,0) to[R,l_=10 $\Omega$] (1.9,0) -- (1.6,0) to[R,l_=$R$] (0.2,0) -- (0,0) -- (0,1.6) -- (0.8,1.6);'
        r'\draw (1.6,0) -- (1.6,-1.0) to[rmeter,t=V] (0.2,-1.0) -- (0.2,0); \fill (1.6,0) circle (1.4pt) (0.2,0) circle (1.4pt);' + END))
# =====================================================================
# ohm  S（7 題）
# =====================================================================

# OS1 易
Is1 = 12 / 480
Q.append(s(1, 2, 3,
    r'一個電熱元件的電阻為 480 $\Omega$，接到 12 V 電源（內電阻可忽略不計）。求流經元件的電流。',
    r'A heating element of resistance 480 $\Omega$ is connected to a 12 V supply of negligible internal resistance. Find the current through the element.',
    r'$I=\dfrac{V}{R}=\dfrac{12}{480}$ \quad 1M\\$=%s$ A \quad 1A' % sf(Is1, 2),
    r'$I=\dfrac{V}{R}=\dfrac{12}{480}$ \quad 1M\\$=%s$ A \quad 1A' % sf(Is1, 2)))

# OS2 易
Vs2 = 0.35 * 18
Q.append(s(1, 2, 3,
    r'0.35 A 的電流流經一個 18 $\Omega$ 電阻器。求電阻器兩端的電壓。',
    r'A current of 0.35 A flows through an 18 $\Omega$ resistor. Find the voltage across the resistor.',
    r'$V=IR=0.35\times18$ \quad 1M\\$=%s$ V \quad 1A' % sf(Vs2, 2),
    r'$V=IR=0.35\times18$ \quad 1M\\$=%s$ V \quad 1A' % sf(Vs2, 2)))

# OS3 中
Rs3o = 4.5 / 0.15
Vs3o = 0.40 * Rs3o
Q.append(s(2, 2, 3,
    r'一個歐姆導體兩端的電壓為 4.5 V 時，電流為 0.15 A。要令電流增至 0.40 A，所需的電壓是多少？',
    r'An ohmic conductor carries 0.15 A when the voltage across it is 4.5 V. What voltage is needed to increase the current to 0.40 A?',
    r'$R=\dfrac{4.5}{0.15}=%s\ \Omega$ \quad 1M\\$V=0.40\times%s=%s$ V \quad 1A' % (sf(Rs3o, 2), sf(Rs3o, 2), sf(Vs3o, 2)),
    r'$R=\dfrac{4.5}{0.15}=%s\ \Omega$ \quad 1M\\$V=0.40\times%s=%s$ V \quad 1A' % (sf(Rs3o, 2), sf(Rs3o, 2), sf(Vs3o, 2))))

# OS4 中
Rs4o = 1.2 / 0.080
Q.append(s(2, 2, 3,
    r'一個歐姆導體兩端的電壓由 3.0 V 增至 4.2 V 時，流經它的電流增加了 80 mA。求它的電阻。',
    r'When the voltage across an ohmic conductor increases from 3.0 V to 4.2 V, the current through it increases by 80 mA. Find its resistance.',
    r'$R=\dfrac{\Delta V}{\Delta I}=\dfrac{4.2-3.0}{80\times10^{-3}}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(Rs4o, 2),
    r'$R=\dfrac{\Delta V}{\Delta I}=\dfrac{4.2-3.0}{80\times10^{-3}}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(Rs4o, 2)))

# OS5 中
Rs5o = 1.5 / 0.2
Q.append(s(2, 2, 3,
    r'一個安培計在沒有電流通過時的讀數為 $-0.04$ A。用它量度一個電阻器，電阻器兩端的電壓為 1.5 V 時，安培計的讀數為 0.16 A。求電阻器的電阻。',
    r'An ammeter reads $-0.04$ A when no current passes through it. It is used to measure a resistor: when the voltage across the resistor is 1.5 V, the ammeter reads 0.16 A. Find the resistance of the resistor.',
    r'實際電流 $=0.16-(-0.04)=0.20$ A \quad 1M\\$R=\dfrac{1.5}{0.20}=%s\ \Omega$ \quad 1A' % sf(Rs5o, 2),
    r'Actual current $=0.16-(-0.04)=0.20$ A \quad 1M\\$R=\dfrac{1.5}{0.20}=%s\ \Omega$ \quad 1A' % sf(Rs5o, 2)))

# OS6 中
Ry6 = 3 * 15.0
Q.append(s(2, 2, 3,
    r'電阻器 X 的電阻為 15 $\Omega$。把相同的電壓分別加在 X 和電阻器 Y 兩端時，流經 X 的電流是流經 Y 的 3 倍。求 Y 的電阻。',
    r'Resistor X has a resistance of 15 $\Omega$. When the same voltage is applied across X and across resistor Y in turn, the current through X is 3 times that through Y. Find the resistance of Y.',
    r'電壓相同，$R\propto\dfrac{1}{I}$ \quad 1M\\$R_Y=3\times15=%s\ \Omega$ \quad 1A' % sf(Ry6, 2),
    r'For the same voltage, $R\propto\dfrac{1}{I}$ \quad 1M\\$R_Y=3\times15=%s\ \Omega$ \quad 1A' % sf(Ry6, 2)))

# OS7 難
# 電壓增加 2.0 V 時電流由 I 增至 1.4I；求原來電壓及 R（已知原來電流 0.25 A）
V7 = 2.0 / 0.4
R7 = V7 / 0.25
Q.append(s(3, 3, 4,
    r'一個歐姆導體原來的電流為 0.25 A。把它兩端的電壓增加 2.0 V 後，電流增加了 40\%。求原來的電壓及導體的電阻。',
    r'The current through an ohmic conductor is originally 0.25 A. After the voltage across it is increased by 2.0 V, the current increases by 40\%. Find the original voltage and the resistance of the conductor.',
    r'$I\propto V$：電壓也增加 40\%%，$0.40V=2.0$ \quad 1M\\$V=%s$ V \quad 1A\\$R=\dfrac{%s}{0.25}=%s\ \Omega$ \quad 1A' % (sf(V7, 2), sf(V7, 2), sf(R7, 2)),
    r'$I\propto V$, so the voltage also increases by 40\%%: $0.40V=2.0$ \quad 1M\\$V=%s$ V \quad 1A\\$R=\dfrac{%s}{0.25}=%s\ \Omega$ \quad 1A' % (sf(V7, 2), sf(V7, 2), sf(R7, 2))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            assert q['answer'] in 'ABCD'
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8, (tot, q['zh'][:30])
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en', 'why_zh', 'why_en', 'ans_zh', 'ans_en'):
            if k in q:
                assert '上題' not in q[k] and 'previous question' not in q[k]
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('iv', 'MC'): 33, ('iv', 'SQ'): 20, ('iv', 'S'): 13,
                           ('ohm', 'MC'): 17, ('ohm', 'SQ'): 10, ('ohm', 'S'): 7}), cnt
    dif = Counter(q['diff'] for q in Q)
    n = len(Q)
    assert n == 100
    assert 25 <= dif[1] <= 35 and 45 <= dif[2] <= 55 and 15 <= dif[3] <= 25, dif
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(10 <= ans[c] <= 15 for c in 'ABCD'), ans
    if __name__ == '__main__':
        print('Q', n, 'diff', dict(sorted(dif.items())), 'MC 答案', dict(sorted(ans.items())),
              '有圖', sum(1 for q in Q if any(k in q for k in ('fig', 'fig_zh')) or any('fig' in p for p in q.get('parts', []))))


_selfcheck()
