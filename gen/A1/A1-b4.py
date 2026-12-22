# A1 新題（批次 A1-b4）：兩支溫度計互換及非線性（conv）、測溫性質線圖（graph）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from figlib import thermometer

TOPICS = {
    'conv': {'zh': '兩支溫度計互換及非線性', 'en': 'Comparing two thermometers'},
    'graph': {'zh': '測溫性質線圖', 'en': 'Graphs of thermometric property'},
}


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    """x 取 n 位有效數字（保留尾 0）。"""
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


def fx(x, d=1):
    """固定小數位（負數用 $-$）。"""
    s = '%.*f' % (d, x + 0.0)
    if s.startswith('-'):
        s = '$-$' + s[1:]
    return s


def C(x, d=1):
    return fx(x, d) + ' °C'


def lin(p, p0, p100):
    """線性比例法：由測溫性質 p 求溫度讀數。"""
    return (p - p0) / (p100 - p0) * 100


def interp(x, xs, ys):
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        if min(a, b) <= x <= max(a, b):
            return ys[i] + (x - a) / (b - a) * (ys[i + 1] - ys[i])
    raise ValueError(x)


PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


# ---------------- 表格（block 圖） ----------------
def tab(rows, first_w=None):
    """rows: [[格, 格, ...], ...]，第一列為標題列。"""
    n = len(rows[0])
    spec = '|' + '|'.join(['c'] * n) + '|'
    s = r'{\renewcommand{\arraystretch}{1.35}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


def tabs(rows_zh, rows_en):
    return {'fig_zh': tab(rows_zh), 'fig_en': tab(rows_en)}


# ---------------- 線圖（方格為正方形） ----------------
class G:
    def __init__(self, x0, x1, dx, y0, y1, dy, xlab, ylab, u=0.85, minor=5, xbreak=False, ybreak=False):
        self.x0, self.x1, self.dx, self.y0, self.y1, self.dy = x0, x1, dx, y0, y1, dy
        self.u, self.minor = u, minor
        self.W = (x1 - x0) / dx * u
        self.H = (y1 - y0) / dy * u
        self.xlab, self.ylab = xlab, ylab
        self.xbreak, self.ybreak = xbreak, ybreak
        self.items = []

    def X(self, x):
        return (x - self.x0) / self.dx * self.u

    def Y(self, y):
        return (y - self.y0) / self.dy * self.u

    def P(self, x, y):
        return '(%.3f,%.3f)' % (self.X(x), self.Y(y))

    def line(self, pts, opt='line width=0.9pt'):
        self.items.append(r'\draw[%s] ' % opt + ' -- '.join(self.P(*p) for p in pts) + ';')
        return self

    def curve(self, f, xa, xb, opt='line width=0.9pt', n=60):
        pts = [(xa + (xb - xa) * i / n, f(xa + (xb - xa) * i / n)) for i in range(n + 1)]
        self.items.append(r'\draw[%s] plot[smooth] coordinates {' % opt + ' '.join(self.P(*p) for p in pts) + '};')
        return self

    def dots(self, pts):
        for x, y in pts:
            X, Y = self.X(x), self.Y(y)
            self.items.append(r'\draw[line width=0.7pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
                X - 0.08, Y - 0.08, X + 0.08, Y + 0.08, X - 0.08, Y + 0.08, X + 0.08, Y - 0.08))
        return self

    def lab(self, x, y, text, anchor='west'):
        self.items.append(r'\node[anchor=%s,inner sep=2pt,fill=white,fill opacity=0.85,text opacity=1] at %s {%s};' % (anchor, self.P(x, y), text))
        return self

    def guide(self, x, y):
        """由坐標軸到點 (x,y) 的虛線。"""
        self.items.append(r'\draw[dashed,line width=0.5pt] (%.3f,0) -- %s -- (0,%.3f);' % (self.X(x), self.P(x, y), self.Y(y)))
        return self

    def raw(self, s):
        self.items.append(s)
        return self

    def tikz(self):
        W, H, u, m = self.W, self.H, self.u, self.minor
        b = PIC
        b += r'\draw[black!18,line width=0.2pt,step=%.4f] (0,0) grid (%.3f,%.3f);' % (u / m, W, H)
        b += r'\draw[black!45,line width=0.35pt,step=%.4f] (0,0) grid (%.3f,%.3f);' % (u, W, H)
        b += r'\draw[line width=0.7pt,-{Stealth[length=2.2mm]}] (0,0) -- (%.3f,0);' % (W + 0.45)
        b += r'\draw[line width=0.7pt,-{Stealth[length=2.2mm]}] (0,0) -- (0,%.3f);' % (H + 0.45)
        nx = int(round((self.x1 - self.x0) / self.dx))
        ny = int(round((self.y1 - self.y0) / self.dy))
        for i in range(nx + 1):
            v = self.x0 + i * self.dx
            b += r'\node[anchor=north,font=\footnotesize,inner sep=1.5pt] at (%.3f,-0.08) {%s};' % (i * u, self.fmt(v, self.dx))
        for j in range(ny + 1):
            v = self.y0 + j * self.dy
            b += r'\node[anchor=east,font=\footnotesize,inner sep=1.5pt] at (-0.08,%.3f) {%s};' % (j * u, self.fmt(v, self.dy))
        if self.ybreak:
            b += r'\fill[white] (-0.1,0.36) rectangle (0.1,0.5); \draw[line width=0.6pt] (-0.12,0.33) -- (0.12,0.39) (-0.12,0.47) -- (0.12,0.53);'
        if self.xbreak:
            b += r'\fill[white] (0.36,-0.1) rectangle (0.5,0.1); \draw[line width=0.6pt] (0.33,-0.12) -- (0.39,0.12) (0.47,-0.12) -- (0.53,0.12);'
        b += r'\node[anchor=west,font=\small] at (%.3f,0) {%s};' % (W + 0.5, self.xlab)
        b += r'\node[anchor=south,font=\small] at (0,%.3f) {%s};' % (H + 0.5, self.ylab)
        b += ''.join(self.items)
        return b + END

    @staticmethod
    def fmt(v, step):
        if abs(step - round(step)) < 1e-9:
            s = '%d' % round(v)
        else:
            dec = max(0, -math.floor(math.log10(step) + 1e-9)) if step < 1 else 1
            s = '%.*f' % (dec, v)
        return s.replace('-', '$-$') if s.startswith('-') else s


TH = r'$\theta$ / °C'


def beaker(L, labs, levels, extra_zh='', extra_en=''):
    """一杯水中放兩（或三）支玻璃液體溫度計及攪拌器。"""
    zh = L == 'zh'
    b = PIC
    b += r'\fill[black!8] (0.05,0.05) rectangle (3.35,2.3);'
    b += r'\draw[line width=0.9pt] (0,3.0) -- (0,0) -- (3.4,0) -- (3.4,3.0);'
    b += r'\draw[line width=0.5pt] (0.05,2.3) -- (3.35,2.3);'
    xs = [0.9, 2.0, 2.7][:len(labs)] if len(labs) == 3 else [1.0, 2.3]
    for x, lab, lv in zip(xs, labs, levels):
        b += thermometer(x, 0.55, length=3.4, level=lv)
        b += r'\node[above,inner sep=2pt] at (%.2f,3.95) {%s};' % (x, lab)
    b += r'\draw[line width=0.8pt] (3.05,0.35) -- (3.05,3.6) (2.85,0.35) -- (3.25,0.35);'
    b += r'\node[right,inner sep=2pt,font=\footnotesize] at (3.4,3.3) {%s};' % ('攪拌器' if zh else 'stirrer')
    b += r'\node[right,inner sep=2pt,font=\footnotesize] at (3.4,1.4) {%s};' % ('水' if zh else 'water')
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
CUR = ['conv']


def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': CUR[0], 'zh': zh, 'en': en, 'answer': letter,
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


def mco(diff, zh, en, opts, letter, correct, why_zh, why_en, **kw):
    """opts 已按 A–D 次序排好；correct 是正確選項（用作自我檢查）。"""
    i = 'ABCD'.index(letter)
    wrong = opts[:i] + opts[i + 1:]
    assert opts[i] == correct, (opts, correct)
    return mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw)


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': CUR[0], 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': CUR[0], 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def same(fig):
    return {'fig': fig}


Q = []

# =====================================================================
# 課題 conv：兩支溫度計互換及非線性
# =====================================================================
CUR[0] = 'conv'

# ---- conv MC1 易：判斷題，兩支溫度計在哪些溫度必定讀數相同
Q.append(mc(1,
    r'溫度計 X 以水銀柱長度為測溫性質，溫度計 Y 以金屬線的電阻為測溫性質。兩者都在冰點及汽點定標，並用線性比例法刻度。以下哪些陳述必定正確？\par (1) 兩支溫度計放在熔化中的純冰時讀數相同。\par (2) 兩支溫度計放在標準大氣壓下沸水上方的蒸汽中時讀數相同。\par (3) 兩支溫度計放在同一杯 50 °C 的水中時讀數相同。',
    r'Thermometer X uses the length of a mercury column as its thermometric property, and thermometer Y uses the resistance of a metal wire. Both are calibrated at the ice point and the steam point and are graduated by linear proportion. Which of the following statements must be correct?\par (1) The two thermometers give the same reading in pure melting ice.\par (2) The two thermometers give the same reading in the steam above boiling water at standard atmospheric pressure.\par (3) The two thermometers give the same reading in the same beaker of water at 50 °C.',
    st('12'), [st('1'), st('23'), st('123')], 'B',
    r'兩支溫度計都以冰點（0 °C）及汽點（100 °C）定標，所以在這兩個固定點讀數必定相同，(1)、(2) 正確。兩種測溫性質隨溫度的變化方式不一定相同（不一定互成正比），所以在兩固定點之間的溫度，讀數可以不同，(3) 不一定正確。C、D：誤以為定標後所有溫度的讀數都一樣；A：漏了上固定點。',
    r'Both thermometers are calibrated at the ice point (0 °C) and the steam point (100 °C), so their readings must agree at these two fixed points: (1) and (2) are correct. The two thermometric properties need not vary with temperature in the same way, so between the fixed points the readings can differ: (3) is not necessarily correct. C, D: wrongly assume that calibration makes the readings agree at all temperatures; A: misses the upper fixed point.'))

# ---- conv MC2 易：X 刻度轉攝氏
x0, x100, xr = 20, 220, 70
th = lin(xr, x0, x100)
Q.append(mc(1,
    r'一支溫度計刻上了 X 刻度，刻度均勻。它在冰點讀 %d X，在汽點讀 %d X。把它放進一杯水中，讀數為 %d X。水的溫度是多少？' % (x0, x100, xr),
    r'A thermometer has a uniform X scale. It reads %d X at the ice point and %d X at the steam point. When it is put into a beaker of water, it reads %d X. What is the temperature of the water?' % (x0, x100, xr),
    C(th), [C(xr / (x100 - x0) * 100), C(xr / x100 * 100), C(xr - x0)], 'A',
    r'$\theta=\dfrac{%d-%d}{%d-%d}\times100\ \text{°C}=%s$。B：忘記減去冰點讀數 %d X；C：把汽點讀數 %d X 當作 100 °C 所對應的間距；D：以為每 1 X 等於 1 °C。' % (xr, x0, x100, x0, C(th), x0, x100),
    r'$\theta=\dfrac{%d-%d}{%d-%d}\times100\ \text{°C}=%s$. B: forgets to subtract the ice-point reading %d X; C: takes %d X as the interval for 100 °C; D: assumes 1 X equals 1 °C.' % (xr, x0, x100, x0, C(th), x0, x100)))
assert abs(th - 25) < 1e-9

# ---- conv MC3 易：攝氏轉 Y 刻度
y0, y100, t = -10, 140, 60
yv = y0 + t / 100 * (y100 - y0)
Q.append(mc(1,
    r'一支溫度計刻上了 Y 刻度，刻度均勻。它在冰點讀 $-$10 Y，在汽點讀 140 Y。當溫度為 %d °C 時，它的讀數是多少？' % t,
    r'A thermometer has a uniform Y scale. It reads $-$10 Y at the ice point and 140 Y at the steam point. What is its reading when the temperature is %d °C?' % t,
    '%d Y' % yv, ['%d Y' % (t / 100 * (y100 - y0)), '%d Y' % (t / 100 * y100 - 10), '%d Y' % (t / 100 * y100)], 'D',
    r'由冰點至汽點共 $140-(-10)=150$ Y，所以 $Y=-10+\dfrac{%d}{100}\times150=%d$ Y。A：忘記加上冰點讀數 $-$10 Y；B：把間距當作 140 Y；C：把間距當作 140 Y 且沒有加冰點讀數。' % (t, yv),
    r'From the ice point to the steam point there are $140-(-10)=150$ Y, so $Y=-10+\dfrac{%d}{100}\times150=%d$ Y. A: forgets to add the ice-point reading $-$10 Y; B: takes the interval as 140 Y; C: takes the interval as 140 Y and does not add the ice-point reading.' % (t, yv)))
assert yv == 80

# ---- conv MC4 易：刻錯的溫度計
a0, a100, r = 4, 96, 30
th = lin(r, a0, a100)
Q.append(mc(1,
    r'一支溫度計的刻度均勻，但刻得不準：它放在熔化中的純冰時讀 %d °C，放在標準大氣壓下沸水上方的蒸汽中時讀 %d °C。它放在某房間中讀 %d °C。房間的真實溫度是多少？' % (a0, a100, r),
    r'A thermometer has a uniform scale but it is wrongly marked: it reads %d °C in pure melting ice and %d °C in the steam above boiling water at standard atmospheric pressure. In a room it reads %d °C. What is the actual temperature of the room?' % (a0, a100, r),
    C(th), [C(r), C(r / (a100 - a0) * 100), C(r - a0)], 'C',
    r'真實溫度 $=\dfrac{%d-%d}{%d-%d}\times100\ \text{°C}=%s$。A：直接相信讀數；B：沒有減去冰點讀數；D：只減去 %d °C，沒有按 %d 格對應 100 °C 修正。' % (r, a0, a100, a0, C(th), a0, a100 - a0),
    r'Actual temperature $=\dfrac{%d-%d}{%d-%d}\times100\ \text{°C}=%s$. A: trusts the reading; B: does not subtract the ice-point reading; D: only subtracts %d °C without correcting for %d divisions corresponding to 100 °C.' % (r, a0, a100, a0, C(th), a0, a100 - a0)))

# ---- conv MC5 易：讀數不同的原因
Q.append(mc(1,
    r'一支水銀溫度計 P 和一個金屬電阻溫度計 Q 都已在冰點及汽點正確定標。把兩者放進同一杯經充分攪拌的溫水中，到達熱平衡後，P 讀 40.0 °C，Q 讀 41.6 °C。以下哪一項最能解釋兩者讀數不同？',
    r'A mercury thermometer P and a metal resistance thermometer Q have both been correctly calibrated at the ice point and the steam point. They are put into the same well-stirred beaker of warm water. After thermal equilibrium is reached, P reads 40.0 °C and Q reads 41.6 °C. Which of the following best explains why the readings are different?',
    ('水銀柱長度與金屬電阻隨溫度改變的方式不同', 'The length of the mercury column and the resistance of the metal vary with temperature in different ways.'),
    [('Q 的靈敏度比 P 高', 'Q is more sensitive than P.'),
     ('Q 的量程比 P 大', 'Q has a larger range than P.'),
     ('P 的熱容量比 Q 大', 'P has a larger heat capacity than Q.')], 'A',
    r'兩支溫度計都已到達熱平衡，量度的是同一溫度。它們只在兩個固定點被迫讀數相同；在中間溫度，兩種測溫性質隨溫度的變化並不互成正比，用線性比例法刻度便會得出不同讀數。靈敏度、量程只影響每度的長度或可量度的範圍，不會令讀數不同；熱容量只影響到達熱平衡所需的時間。',
    r'Both thermometers are in thermal equilibrium and measure the same temperature. They are only forced to agree at the two fixed points; between them the two thermometric properties do not vary in proportion to each other, so linear graduation gives different readings. Sensitivity and range only affect the length per degree or the measurable range, not the reading; heat capacity only affects the time taken to reach thermal equilibrium.'))

# ---- conv MC6 易：熱電偶讀數
e100, e50 = 4.00, 2.20
r = e50 / e100 * 100
Q.append(mc(1,
    r'一個熱電偶的冷接點保持在 0 °C，熱接點在冰點及汽點時的電動勢分別為 0 mV 及 %.2f mV，並按線性比例刻度。把熱接點放進一杯水中，一支定容氣體溫度計量得水溫為 50.0 °C，而熱電偶的電動勢為 %.2f mV。熱電偶溫度計的讀數是多少？' % (e100, e50),
    r'The cold junction of a thermocouple is kept at 0 °C. The e.m.f. is 0 mV with the hot junction at the ice point and %.2f mV at the steam point, and the thermocouple is graduated by linear proportion. The hot junction is put into a beaker of water whose temperature is 50.0 °C as measured by a constant-volume gas thermometer. The e.m.f. is %.2f mV. What is the reading of the thermocouple thermometer?' % (e100, e50),
    C(r), [C(50), C(100 - r), C(e50 / (e100 / 2) * 100)], 'B',
    r'熱電偶讀數 $=\dfrac{%.2f-0}{%.2f-0}\times100\ \text{°C}=%s$，比氣體溫度計高 5.0 °C，因為電動勢不是隨溫度線性改變。A：以為兩支溫度計的讀數必定相同；C：$100-55.0$；D：誤把 %.2f mV 當作 100 °C 的電動勢。' % (e50, e100, C(r), e100 / 2),
    r'Thermocouple reading $=\dfrac{%.2f-0}{%.2f-0}\times100\ \text{°C}=%s$, 5.0 °C higher than the gas thermometer because the e.m.f. does not vary linearly with temperature. A: assumes the two thermometers must agree; C: $100-55.0$; D: takes %.2f mV as the e.m.f. at 100 °C.' % (e50, e100, C(r), e100 / 2)))

# ---- conv MC7 易：B 對 A 讀數為過原點、斜率 1 的直線
Q.append(mc(1,
    r'溫度計 A 和 B 都在冰點及汽點定標。把兩者放在 0 °C 至 100 °C 之間多個不同溫度的水中，並把 B 的讀數對 A 的讀數作圖，得到一條通過原點、斜率為 1 的直線。由此可知',
    r'Thermometers A and B are both calibrated at the ice point and the steam point. They are placed together in water at many different temperatures between 0 °C and 100 °C, and the reading of B is plotted against the reading of A. A straight line through the origin with slope 1 is obtained. It can be deduced that',
    ('在 0 °C 至 100 °C 之間，兩支溫度計的讀數都相同。', 'the two thermometers give the same reading at all temperatures between 0 °C and 100 °C.'),
    [('兩支溫度計只在 0 °C 及 100 °C 讀數相同。', 'the two thermometers agree only at 0 °C and 100 °C.'),
     ('B 比 A 靈敏。', 'B is more sensitive than A.'),
     ('兩支溫度計的讀數都等於真實溫度。', 'the readings of both thermometers equal the actual temperature.')], 'C',
    r'斜率為 1 且通過原點，即 B 的讀數 = A 的讀數，所以兩者在整個範圍內一致。A：只有線圖彎曲時才只在固定點一致；B：此線圖只比較讀數，與每度液柱長度（靈敏度）無關；D：兩支溫度計可能以同一種方式偏離真實溫度（例如用同一種液體），一致不代表準確。',
    r'Slope 1 through the origin means reading of B = reading of A, so they agree over the whole range. A: this would be true only if the graph were curved; B: the graph compares readings only and says nothing about the length per degree (sensitivity); D: both may deviate from the actual temperature in the same way (e.g. same liquid), so agreement does not mean accuracy.'))

# ---- conv MC8 易：X、Y 兩個任意刻度互換
Q.append(mc(1,
    r'溫度計甲刻有 X 刻度，在冰點讀 10 X，在汽點讀 90 X；溫度計乙刻有 Y 刻度，在冰點讀 $-$20 Y，在汽點讀 180 Y。兩支溫度計的刻度都均勻，並以同一種測溫性質製造。當甲讀 50 X 時，乙的讀數是多少？',
    r'Thermometer I has an X scale which reads 10 X at the ice point and 90 X at the steam point. Thermometer II has a Y scale which reads $-$20 Y at the ice point and 180 Y at the steam point. Both scales are uniform and both thermometers use the same thermometric property. When thermometer I reads 50 X, what is the reading of thermometer II?',
    '80 Y', ['50 Y', '100 Y', '105 Y'], 'A',
    r'$\theta=\dfrac{50-10}{90-10}\times100\ \text{°C}=50\ \text{°C}$，$Y=-20+0.50\times200=80$ Y。B：以為兩個刻度的數值相同；C：把 50 °C 乘 2，忘記加 $-$20 Y；D：$\dfrac{50}{80}\times200-20$，忘記先減去 10 X。',
    r'$\theta=\dfrac{50-10}{90-10}\times100\ \text{°C}=50\ \text{°C}$, $Y=-20+0.50\times200=80$ Y. B: assumes the two scales have the same number; C: doubles 50 °C but forgets the $-$20 Y; D: $\dfrac{50}{80}\times200-20$, forgetting to subtract 10 X first.'))

# ---- conv MC9 中：液柱數據表
ths = [0, 25, 50, 75, 100]; Ls = [3.0, 5.6, 8.4, 11.5, 15.0]
r = lin(8.4, 3.0, 15.0)
Q.append(mc(2,
    r'下表列出一支液柱溫度計的液柱長度 $L$，溫度 $\theta$ 由一支定容氣體溫度計量得。若這支液柱溫度計以冰點及汽點定標並按線性比例刻度，當氣體溫度計讀 50 °C 時，液柱溫度計的讀數是多少？',
    r'The table shows the column length $L$ of a liquid-in-glass thermometer. The temperature $\theta$ is measured by a constant-volume gas thermometer. The liquid-in-glass thermometer is calibrated at the ice point and the steam point and graduated by linear proportion. When the gas thermometer reads 50 °C, what is the reading of the liquid-in-glass thermometer?',
    C(r), [C(50), C(8.4 / 15.0 * 100), C(8.4 / 12.0 * 100)], 'D',
    r'$L_0=3.0$ cm，$L_{100}=15.0$ cm，讀數 $=\dfrac{8.4-3.0}{15.0-3.0}\times100\ \text{°C}=%s$。液體在較高溫度膨脹得較快，所以讀數偏低。A：以為讀數必定與氣體溫度計相同；B：用 $L/L_{100}$；C：分子沒有減 $L_0$。' % C(r),
    r'$L_0=3.0$ cm, $L_{100}=15.0$ cm, reading $=\dfrac{8.4-3.0}{15.0-3.0}\times100\ \text{°C}=%s$. The liquid expands faster at higher temperatures, so the reading is low. A: assumes it must agree with the gas thermometer; B: uses $L/L_{100}$; C: does not subtract $L_0$ in the numerator.' % C(r),
    **tabs([[r'$\theta$（氣體溫度計）/ °C'] + ['%d' % v for v in ths], [r'$L$ / cm'] + ['%.1f' % v for v in Ls]],
           [[r'$\theta$ (gas thermometer) / °C'] + ['%d' % v for v in ths], [r'$L$ / cm'] + ['%.1f' % v for v in Ls]])))
assert abs(r - 45) < 1e-9

# ---- conv MC10 中：鉑電阻溫度計
R = [100.0, 119.4, 138.4]
r = lin(R[1], R[0], R[2])
Q.append(mc(2,
    r'一個鉑電阻溫度計以冰點及汽點定標，並按線性比例刻度。下表列出它在不同溫度（由氣體溫度計量得）的電阻。當氣體溫度計讀 50.0 °C 時，鉑電阻溫度計的讀數是多少？',
    r'A platinum resistance thermometer is calibrated at the ice point and the steam point and graduated by linear proportion. The table shows its resistance at different temperatures measured by a gas thermometer. When the gas thermometer reads 50.0 °C, what is the reading of the platinum resistance thermometer?',
    C(r), [C(50), C(100 - r), C(R[1] / R[2] * 100)], 'B',
    r'讀數 $=\dfrac{%.1f-%.1f}{%.1f-%.1f}\times100\ \text{°C}=%s$，略高於 50.0 °C。A：以為兩者必定相同；C：$100-%s$；D：用 $R/R_{100}$，沒有減 $R_0$。' % (R[1], R[0], R[2], R[0], C(r), fx(r)),
    r'Reading $=\dfrac{%.1f-%.1f}{%.1f-%.1f}\times100\ \text{°C}=%s$, slightly higher than 50.0 °C. A: assumes they must agree; C: $100-%s$; D: uses $R/R_{100}$ without subtracting $R_0$.' % (R[1], R[0], R[2], R[0], C(r), fx(r)),
    **tabs([[r'$\theta$（氣體溫度計）/ °C', '0', '50.0', '100'], [r'$R$ / $\Omega$'] + ['%.1f' % v for v in R]],
           [[r'$\theta$ (gas thermometer) / °C', '0', '50.0', '100'], [r'$R$ / $\Omega$'] + ['%.1f' % v for v in R]])))

# ---- conv MC11 中：熱敏電阻（電阻隨溫度下降）
R0, R100, R50 = 6.00, 0.40, 1.80
r = lin(R50, R0, R100)
Q.append(mc(2,
    r'一個熱敏電阻的電阻隨溫度上升而下降。它在冰點的電阻為 %.2f k$\Omega$，在汽點為 %.2f k$\Omega$，並以這兩點按線性比例刻度成溫度計。在真實溫度 50 °C 時，它的電阻為 %.2f k$\Omega$。此時熱敏電阻溫度計的讀數是多少？' % (R0, R100, R50),
    r'The resistance of a thermistor decreases as temperature rises. Its resistance is %.2f k$\Omega$ at the ice point and %.2f k$\Omega$ at the steam point, and it is made into a thermometer graduated by linear proportion using these two points. At an actual temperature of 50 °C, its resistance is %.2f k$\Omega$. What is the reading of the thermistor thermometer at this moment?' % (R0, R100, R50),
    C(r), [C((R50 - R100) / (R0 - R100) * 100), C(R50 / R0 * 100), C(R50 / (R0 - R100) * 100)], 'A',
    r'讀數 $=\dfrac{R-R_0}{R_{100}-R_0}\times100=\dfrac{%.2f-%.2f}{%.2f-%.2f}\times100\ \text{°C}=%s$。B：由汽點量起，等於 $100-%s$；C：用 $R/R_0$；D：沒有減 $R_0$。' % (R50, R0, R100, R0, C(r), fx(r)),
    r'Reading $=\dfrac{R-R_0}{R_{100}-R_0}\times100=\dfrac{%.2f-%.2f}{%.2f-%.2f}\times100\ \text{°C}=%s$. B: measured from the steam point, i.e. $100-%s$; C: uses $R/R_0$; D: does not subtract $R_0$.' % (R50, R0, R100, R0, C(r), fx(r))))
assert abs(r - 75) < 1e-9

# ---- conv MC12 中：刻錯溫度計在哪一溫度讀數正確
a0, a100 = 2, 97
k = (a100 - a0) / 100
tc = a0 / (1 - k)
Q.append(mc(2,
    r'一支刻度均勻的溫度計在熔化中的純冰中讀 %d °C，在標準大氣壓下沸水上方的蒸汽中讀 %d °C。在哪一個真實溫度，這支溫度計的讀數正確？' % (a0, a100),
    r'A thermometer with a uniform scale reads %d °C in pure melting ice and %d °C in the steam above boiling water at standard atmospheric pressure. At what actual temperature is its reading correct?' % (a0, a100),
    C(tc), [C(50), C(tc - a0), ('沒有這樣的溫度', 'There is no such temperature.')], 'C',
    r'讀數 $r=%d+0.95\theta$。令 $r=\theta$：$%d=0.05\theta$，$\theta=%s$。A：以為在中點必定正確；B：把答案再減去冰點的 %d °C 誤差；D：讀數線與「讀數 = 溫度」線斜率不同，必定相交一次。' % (a0, a0, C(tc), a0),
    r'Reading $r=%d+0.95\theta$. Setting $r=\theta$: $%d=0.05\theta$, $\theta=%s$. A: assumes it must be correct at the midpoint; B: subtracts the ice-point error of %d °C again from the answer; D: the two lines have different slopes so they must cross once.' % (a0, a0, C(tc), a0),
))
CHECK[-1] = (Q[-1]['opts_zh'], C(tc), 'C')
assert abs(tc - 40) < 1e-9

# ---- conv MC13 中：X 數值等於攝氏數值
Q.append(mc(2,
    r'一支溫度計的 X 刻度均勻，在冰點讀 20 X，在汽點讀 220 X。在哪一個溫度，X 刻度的讀數與攝氏溫度的數值相同？',
    r'A thermometer has a uniform X scale which reads 20 X at the ice point and 220 X at the steam point. At what temperature is the reading on the X scale numerically equal to the Celsius temperature?',
    '$-$20 °C', ['20 °C', '$-$10 °C', ('沒有這樣的溫度', 'There is no such temperature.')], 'D',
    r'$X=20+2\theta$。令 $X=\theta$：$20+2\theta=\theta$，$\theta=-20$ °C。B：符號錯；C：$-20\div2$；A… 選項 A 是 20 °C 的符號錯誤。兩條線斜率不同，必定有一個交點，所以「沒有」不對。',
    r'$X=20+2\theta$. Setting $X=\theta$: $20+2\theta=\theta$, $\theta=-20$ °C. A: sign error; B: $-20\div2$; C: the two lines have different slopes, so they must cross.',
))
# 選項次序：A 20、B −10、C 沒有、D −20
Q[-1]['opts_zh'] = ['20 °C', '$-$10 °C', '沒有這樣的溫度', '$-$20 °C']
Q[-1]['opts_en'] = ['20 °C', '$-$10 °C', 'There is no such temperature.', '$-$20 °C']
Q[-1]['why_zh'] = r'$X=20+2\theta$。令 $X=\theta$：$20+2\theta=\theta$，$\theta=-20$ °C。A：符號錯；B：把 $-20$ 再除以 2；C：兩條直線斜率不同（2 和 1），必定有一個交點。'
Q[-1]['why_en'] = r'$X=20+2\theta$. Setting $X=\theta$: $20+2\theta=\theta$, $\theta=-20$ °C. A: sign error; B: divides $-20$ by 2 again; C: the two lines have different slopes (2 and 1), so they must cross.'
CHECK[-2] = (Q[-1]['opts_zh'], '$-$20 °C', 'D'); CHECK[-1] = (Q[-1]['opts_en'], '$-$20 °C', 'D')

# ---- conv MC14 中：兩支溫度計讀數表，差距最大處
M = [0, 20.0, 40.0, 60.0, 80.0, 100]; N = [0, 18.0, 35.5, 55.0, 76.5, 100]
dif = [m - n for m, n in zip(M, N)]
imax = max(range(len(M)), key=lambda i: dif[i])
Q.append(mc(2,
    r'把溫度計 M 和 N 一同放進一個水浴中，改變水浴的溫度，記錄兩者的讀數如下表。兩支溫度計都已在冰點及汽點定標。當 M 的讀數為多少時，兩支溫度計讀數的差距最大？',
    r'Thermometers M and N are placed together in a water bath. The temperature of the bath is changed and the readings of both are recorded in the table. Both thermometers have been calibrated at the ice point and the steam point. At which reading of M is the difference between the readings of the two thermometers greatest?',
    C(M[imax]), [C(20), C(40), C(80)], 'C',
    r'差距 $M-N$ 依次為 %s °C，在 M 讀 %s 時最大（%s °C）。其他選項只看讀數本身，沒有逐一相減比較。' % ('、'.join(fx(d) for d in dif[1:-1]), C(M[imax]), fx(dif[imax])),
    r'The differences $M-N$ are %s °C respectively, greatest when M reads %s (%s °C). The other options do not subtract the readings one by one.' % (', '.join(fx(d) for d in dif[1:-1]), C(M[imax]), fx(dif[imax])),
    **tabs([['M 的讀數 / °C'] + ['%g' % v if v in (0, 100) else '%.1f' % v for v in M], ['N 的讀數 / °C'] + ['%g' % v if v in (0, 100) else '%.1f' % v for v in N]],
           [['Reading of M / °C'] + ['%g' % v if v in (0, 100) else '%.1f' % v for v in M], ['Reading of N / °C'] + ['%g' % v if v in (0, 100) else '%.1f' % v for v in N]])))
# 選項次序 20、40、60、80
Q[-1]['opts'] = [C(20), C(40), C(60), C(80)]
CHECK[-1] = (Q[-1]['opts'], C(60), 'C')
assert M[imax] == 60

# ---- conv MC15 中：液體在高溫膨脹較快 → 讀數偏低
Q.append(mc(2,
    r'某液體在較高溫度時膨脹得較快，所以液柱長度 $L$ 對真實溫度 $\theta$ 的線圖是一條向上彎的曲線。用這種液體製成的溫度計以冰點及汽點定標，並按線性比例刻度。當真實溫度為 50 °C 時，這支溫度計的讀數',
    r'A liquid expands faster at higher temperatures, so the graph of column length $L$ against actual temperature $\theta$ is a curve that bends upwards. A thermometer made with this liquid is calibrated at the ice point and the steam point and graduated by linear proportion. When the actual temperature is 50 °C, the reading of this thermometer is',
    ('低於 50 °C。', 'lower than 50 °C.'),
    [('高於 50 °C。', 'higher than 50 °C.'), ('等於 50 °C。', 'equal to 50 °C.'), ('視乎 $L_0$ 的大小而定。', 'dependent on the value of $L_0$.')], 'A',
    r'向上彎的曲線在兩固定點之間位於連接 $(0, L_0)$、$(100, L_{100})$ 的直線下面，所以 50 °C 時的 $L$ 小於 $\dfrac{L_0+L_{100}}{2}$，按比例計得的讀數低於 50 °C。B：把曲線方向弄反；C：只有線性測溫性質才正確；D：偏差由曲線的形狀決定，與 $L_0$ 的數值無關。',
    r'A curve bending upwards lies below the straight line joining $(0, L_0)$ and $(100, L_{100})$ between the fixed points, so at 50 °C, $L$ is less than $\dfrac{L_0+L_{100}}{2}$ and the proportional reading is below 50 °C. B: reverses the curvature; C: only true for a linear property; D: the deviation depends on the shape of the curve, not on the value of $L_0$.'))

# ---- conv MC16 中：判斷題，非線性溫度計
Q.append(mc(2,
    r'一個熱敏電阻溫度計以冰點及汽點定標，並按線性比例刻度，但它的電阻並不隨溫度線性改變。以下哪些陳述正確？\par (1) 它在冰點及汽點的讀數正確。\par (2) 在 0 °C 至 100 °C 之間，它的讀數可能與氣體溫度計的讀數不同。\par (3) 改用電阻較大的熱敏電阻便可以消除這個差別。',
    r'A thermistor thermometer is calibrated at the ice point and the steam point and graduated by linear proportion, but its resistance does not vary linearly with temperature. Which of the following statements are correct?\par (1) Its readings at the ice point and the steam point are correct.\par (2) Between 0 °C and 100 °C, its reading may differ from that of a gas thermometer.\par (3) The difference can be removed by using a thermistor of larger resistance.',
    st('12'), [st('2'), st('3'), st('123')], 'C',
    r'(1)：兩個固定點正是定標點，讀數必定正確。(2)：電阻與溫度不成線性關係，在中間溫度用比例法會產生偏差。(3)：電阻大小不改變曲線的形狀，偏差仍然存在；要準確，須用定標曲線換算。',
    r'(1): the two fixed points are the calibration points, so the readings there must be correct. (2): resistance is not linear with temperature, so proportional graduation gives errors in between. (3): a larger resistance does not change the shape of the curve, so the error remains; a calibration curve is needed.'))
Q[-1]['opts_zh'] = [st('2')[0], st('3')[0], st('12')[0], st('123')[0]]
Q[-1]['opts_en'] = [st('2')[1], st('3')[1], st('12')[1], st('123')[1]]
CHECK[-2] = (Q[-1]['opts_zh'], st('12')[0], 'C'); CHECK[-1] = (Q[-1]['opts_en'], st('12')[1], 'C')

# ---- conv MC17 中：熱電偶外推
th3 = [0, 100, 200]; e3 = [0.0, 4.40, 9.60]
r = e3[2] / e3[1] * 100
Q.append(mc(2,
    r'一個熱電偶的冷接點保持在 0 °C。下表列出熱接點在不同溫度（由氣體溫度計量得）時的電動勢 $\varepsilon$。若只用冰點及汽點把熱電偶按線性比例刻度，熱接點在 200 °C 的爐中時，熱電偶溫度計的讀數是多少？',
    r'The cold junction of a thermocouple is kept at 0 °C. The table shows the e.m.f. $\varepsilon$ with the hot junction at different temperatures measured by a gas thermometer. If the thermocouple is graduated by linear proportion using only the ice point and the steam point, what is the reading of the thermocouple thermometer when the hot junction is in a furnace at 200 °C?',
    C(r, 0), [C(200, 0), C(200 - (r - 200), 0), C(e3[2] / 4.00 * 100, 0)], 'D',
    r'讀數 $=\dfrac{%.2f}{%.2f}\times100\ \text{°C}=%s$，比真實溫度高，因為電動勢在高溫時增加得較快。A：以為外推仍然準確；B：把偏差的方向弄反；C：把汽點的電動勢錯當 4.00 mV。' % (e3[2], e3[1], C(r, 0)),
    r'Reading $=\dfrac{%.2f}{%.2f}\times100\ \text{°C}=%s$, higher than the actual temperature because the e.m.f. rises faster at high temperatures. A: assumes the extrapolation is still accurate; B: reverses the direction of the error; C: wrongly takes the steam-point e.m.f. as 4.00 mV.' % (e3[2], e3[1], C(r, 0)),
    **tabs([[r'$\theta$（氣體溫度計）/ °C', '0', '100', '200'], [r'$\varepsilon$ / mV', '0', '4.40', '9.60']],
           [[r'$\theta$ (gas thermometer) / °C', '0', '100', '200'], [r'$\varepsilon$ / mV', '0', '4.40', '9.60']])))
assert round(r) == 218

# ---- conv MC18 中：同一液體、不同靈敏度
Q.append(mc(2,
    r'兩支酒精溫度計 P 和 Q 用同一種酒精製造，都在冰點及汽點定標。P 的毛細管較窄，每 1 °C 液柱上升 0.30 cm；Q 每 1 °C 液柱上升 0.20 cm。把兩者放在同一杯水中，P 讀 37.0 °C。Q 的讀數是多少？',
    r'Two alcohol thermometers P and Q are made with the same alcohol and are both calibrated at the ice point and the steam point. P has a narrower capillary tube and its column rises 0.30 cm per 1 °C, while that of Q rises 0.20 cm per 1 °C. Both are placed in the same beaker of water and P reads 37.0 °C. What is the reading of Q?',
    '37.0 °C', [C(37 * 0.2 / 0.3), C(37 * 0.3 / 0.2), C(37 - 0.1 * 37)], 'B',
    r'兩支溫度計用同一種液體，液柱長度隨溫度改變的方式相同，只是每度的長度不同（靈敏度不同）；它們在兩個固定點讀數相同，所以在中間溫度讀數也相同。A、C：誤把靈敏度比例套在讀數上；D：無根據的修正。',
    r'The two thermometers use the same liquid, so their columns vary with temperature in the same way; only the length per degree (sensitivity) is different. They agree at the two fixed points and therefore also between them. A, C: wrongly apply the sensitivity ratio to the reading; D: an unjustified correction.'))
Q[-1]['opts'] = [C(37 * 0.2 / 0.3), '37.0 °C', C(37 * 0.3 / 0.2), C(37 - 0.1 * 37)]
CHECK[-1] = (Q[-1]['opts'], '37.0 °C', 'B')

# ---- conv MC19 中：熱敏電阻數據表
thT = [0, 20, 40, 60, 80, 100]; RT = [6.00, 3.60, 2.30, 1.40, 0.80, 0.40]
r = lin(2.30, 6.00, 0.40)
Q.append(mc(2,
    r'下表列出一個熱敏電阻在不同溫度（由氣體溫度計量得）的電阻。這熱敏電阻以冰點及汽點按線性比例刻度成溫度計。把它放進某液體中，電阻為 2.30 k$\Omega$。熱敏電阻溫度計的讀數是多少？',
    r'The table shows the resistance of a thermistor at different temperatures measured by a gas thermometer. The thermistor is made into a thermometer graduated by linear proportion using the ice point and the steam point. When it is put into a liquid, its resistance is 2.30 k$\Omega$. What is the reading of the thermistor thermometer?',
    C(r), [C(40), C(100 - r), C(2.30 / 6.00 * 100)], 'A',
    r'讀數 $=\dfrac{2.30-6.00}{0.40-6.00}\times100\ \text{°C}=%s$。表中顯示真實溫度其實是 40 °C（B），熱敏電阻溫度計讀數偏高很多。C：$100-%s$；D：用 $R/R_0$。' % (C(r), fx(r)),
    r'Reading $=\dfrac{2.30-6.00}{0.40-6.00}\times100\ \text{°C}=%s$. The table shows the actual temperature is 40 °C (B), so the thermistor thermometer reads much too high. C: $100-%s$; D: uses $R/R_0$.' % (C(r), fx(r)),
    **tabs([[r'$\theta$ / °C'] + ['%d' % v for v in thT], [r'$R$ / k$\Omega$'] + ['%.2f' % v for v in RT]],
           [[r'$\theta$ / °C'] + ['%d' % v for v in thT], [r'$R$ / k$\Omega$'] + ['%.2f' % v for v in RT]])))

# ---- conv MC20 中：刻錯溫度計的讀數
a0, a100, t = 3, 95, 75
rr = a0 + (a100 - a0) / 100 * t
Q.append(mc(2,
    r'一支刻度均勻的溫度計在冰點讀 %d °C，在汽點讀 %d °C。當真實溫度為 %d °C 時，它的讀數是多少？' % (a0, a100, t),
    r'A thermometer with a uniform scale reads %d °C at the ice point and %d °C at the steam point. What is its reading when the actual temperature is %d °C?' % (a0, a100, t),
    C(rr), [C(t), C(t + a0), C((a100 - a0) / 100 * t)], 'B',
    r'由冰點至汽點共 %d 格對應 100 °C，所以讀數 $=%d+\dfrac{%d}{100}\times%d=%s$。A：直接當作準確；C：只加上 %d °C 的零點誤差；D：忘記加冰點讀數。' % (a100 - a0, a0, a100 - a0, t, C(rr), a0),
    r'There are %d divisions from the ice point to the steam point for 100 °C, so reading $=%d+\dfrac{%d}{100}\times%d=%s$. A: assumes it is accurate; C: only adds the zero error of %d °C; D: forgets the ice-point reading.' % (a100 - a0, a0, a100 - a0, t, C(rr), a0)))
Q[-1]['opts'] = [C(t), C(rr), C(t + a0), C((a100 - a0) / 100 * t)]
CHECK[-1] = (Q[-1]['opts'], C(rr), 'B')

# ---- conv MC21 難：由兩個非固定點推算汽點讀數
k = (85 - 28) / (75 - 25); c0 = 28 - k * 25
r100 = c0 + k * 100
Q.append(mco(3,
    r'一支刻度均勻但刻得不準的溫度計，在真實溫度 25 °C 時讀 28 °C，在真實溫度 75 °C 時讀 85 °C。把它放在標準大氣壓下沸水上方的蒸汽中，讀數是多少？',
    r'A thermometer has a uniform scale but is wrongly marked. It reads 28 °C at an actual temperature of 25 °C and 85 °C at an actual temperature of 75 °C. What does it read in the steam above boiling water at standard atmospheric pressure?',
    [C(110), C(k * 100), C(103), C(r100)], 'D', C(r100),
    r'每 1 °C 讀數改變 $\dfrac{85-28}{75-25}=%.2f$，讀數 $r=%.2f\theta%s$。在 100 °C，$r=%s$。A：$85+25$，以為每度一格；B：$%.2f\times100$，忘記零點的 $-0.5$；C：以為零點誤差是 $28-25=3$ °C 而每度一格。' % (k, k, '-0.5', C(r100), k),
    r'The reading changes by $\dfrac{85-28}{75-25}=%.2f$ per 1 °C, so $r=%.2f\theta-0.5$. At 100 °C, $r=%s$. A: $85+25$, assuming one division per degree; B: $%.2f\times100$, forgetting the $-0.5$ at zero; C: takes the zero error as $28-25=3$ °C with one division per degree.' % (k, k, C(r100), k)))
assert abs(c0 + 0.5) < 1e-9 and abs(r100 - 113.5) < 1e-9

# ---- conv MC22 難：液柱溫度計讀數反求真實溫度（內插）
thL = [0, 20, 40, 60, 80, 100]; LL = [2.0, 3.8, 5.8, 8.0, 10.4, 13.0]
Lr = 2.0 + 0.60 * (13.0 - 2.0)
tt = interp(Lr, LL, thL)
Q.append(mco(3,
    r'下表列出一支液柱溫度計的液柱長度 $L$ 與真實溫度 $\theta$（由氣體溫度計量得）的關係。這支溫度計以冰點及汽點按線性比例刻度。當它讀 60.0 °C 時，真實溫度最接近多少？（假設在表中相鄰兩點之間 $L$ 隨 $\theta$ 線性改變。）',
    r'The table shows the column length $L$ of a liquid-in-glass thermometer and the actual temperature $\theta$ measured by a gas thermometer. The thermometer is graduated by linear proportion using the ice point and the steam point. When it reads 60.0 °C, what is the actual temperature closest to? (Assume that $L$ varies linearly with $\theta$ between neighbouring points in the table.)',
    [C(60), C(55), C(tt), C(Lr / 13.0 * 100)], 'C', C(tt),
    r'讀 60.0 °C 時 $L=2.0+0.600\times(13.0-2.0)=%.1f$ cm，介乎 60 °C（8.0 cm）與 80 °C（10.4 cm）之間：$\theta=60+\dfrac{%.1f-8.0}{10.4-8.0}\times20=%s$。A：以為讀數準確；B：把偏差方向弄反；D：$\dfrac{%.1f}{13.0}\times100$。' % (Lr, Lr, C(tt), Lr),
    r'At a reading of 60.0 °C, $L=2.0+0.600\times(13.0-2.0)=%.1f$ cm, between 60 °C (8.0 cm) and 80 °C (10.4 cm): $\theta=60+\dfrac{%.1f-8.0}{10.4-8.0}\times20=%s$. A: assumes the reading is accurate; B: reverses the direction of the error; D: $\dfrac{%.1f}{13.0}\times100$.' % (Lr, Lr, C(tt), Lr),
    **tabs([[r'$\theta$ / °C'] + ['%d' % v for v in thL], [r'$L$ / cm'] + ['%.1f' % v for v in LL]],
           [[r'$\theta$ / °C'] + ['%d' % v for v in thL], [r'$L$ / cm'] + ['%.1f' % v for v in LL]])))
assert abs(tt - 65) < 1e-9

# ---- conv MC23 難：兩支非線性溫度計的讀數差
rX = lin(9.2, 4.0, 16.0); rY = lin(61.0, 50.0, 70.0)
d = rY - rX
Q.append(mco(3,
    r'溫度計 X 以液柱長度 $L$ 為測溫性質，溫度計 Y 以電阻 $R$ 為測溫性質，兩者都以冰點及汽點按線性比例刻度。下表列出在三個真實溫度時的 $L$ 和 $R$。把兩支溫度計放進同一杯真實溫度為 50 °C 的水中，Y 的讀數比 X 的讀數高多少？',
    r'Thermometer X uses the column length $L$ and thermometer Y uses the resistance $R$ as thermometric property. Both are graduated by linear proportion using the ice point and the steam point. The table shows $L$ and $R$ at three actual temperatures. Both thermometers are put into the same beaker of water at an actual temperature of 50 °C. By how much is the reading of Y higher than that of X?',
    [C(abs(rX - 50) - abs(rY - 50)), C(abs(rY - 50)), C(abs(rX - 50)), C(d)], 'D', C(d),
    r'X：$\dfrac{9.2-4.0}{16.0-4.0}\times100=%s$；Y：$\dfrac{61.0-50.0}{70.0-50.0}\times100=%s$。差 $=%s$。A：把兩個偏差相減（以為兩者同方向偏離）；B、C：只計算了一支溫度計與 50 °C 的偏差。' % (C(rX), C(rY), C(d)),
    r'X: $\dfrac{9.2-4.0}{16.0-4.0}\times100=%s$; Y: $\dfrac{61.0-50.0}{70.0-50.0}\times100=%s$. Difference $=%s$. A: subtracts the two deviations (as if both deviate in the same direction); B, C: only the deviation of one thermometer from 50 °C.' % (C(rX), C(rY), C(d)),
    **tabs([[r'真實溫度 / °C', '0', '50', '100'], [r'X：$L$ / cm', '4.0', '9.2', '16.0'], [r'Y：$R$ / $\Omega$', '50.0', '61.0', '70.0']],
           [[r'Actual temperature / °C', '0', '50', '100'], [r'X: $L$ / cm', '4.0', '9.2', '16.0'], [r'Y: $R$ / $\Omega$', '50.0', '61.0', '70.0']])))

# ---- conv MC24 難：由對照表反求
Mv = [0, 25, 50, 75, 100]; Nv = [0, 21.0, 44.0, 70.0, 100]
mm = interp(50, Nv, Mv)
Q.append(mco(3,
    r'溫度計 M 和 N 都在冰點及汽點定標。把它們一同放在不同溫度的水浴中，讀數如下表。當 N 讀 50.0 °C 時，M 的讀數最接近多少？（假設在表中相鄰兩點之間兩者的讀數成線性關係。）',
    r'Thermometers M and N are both calibrated at the ice point and the steam point. They are placed together in a water bath at different temperatures and their readings are shown in the table. When N reads 50.0 °C, what is the reading of M closest to? (Assume a linear relation between the two readings between neighbouring points in the table.)',
    [C(50), C(mm), C(44), C(56)], 'B', C(mm),
    r'N 讀 50.0 °C 介乎 44.0 °C（M = 50 °C）與 70.0 °C（M = 75 °C）之間：$M=50+\dfrac{50.0-44.0}{70.0-44.0}\times25=%s$。A：以為讀數相同；C：把表中 M = 50 °C 時 N 的讀數當作答案；D：以為差距固定為 6 °C。' % C(mm),
    r'N = 50.0 °C lies between 44.0 °C (M = 50 °C) and 70.0 °C (M = 75 °C): $M=50+\dfrac{50.0-44.0}{70.0-44.0}\times25=%s$. A: assumes equal readings; C: takes the reading of N at M = 50 °C; D: assumes a constant difference of 6 °C.' % C(mm),
    **tabs([['M 的讀數 / °C', '0', '25.0', '50.0', '75.0', '100'], ['N 的讀數 / °C', '0', '21.0', '44.0', '70.0', '100']],
           [['Reading of M / °C', '0', '25.0', '50.0', '75.0', '100'], ['Reading of N / °C', '0', '21.0', '44.0', '70.0', '100']])))

# ---- conv MC25 難：Z 刻度讀數變化 → 溫度變化（K）
dZ = 104 - 50
dT = dZ * 100 / (212 - 32)
Q.append(mco(3,
    r'一支溫度計的 Z 刻度均勻，在冰點讀 32 Z，在汽點讀 212 Z。一杯水的溫度上升時，讀數由 50 Z 升至 104 Z。水的溫度上升了多少 K？',
    r'A thermometer has a uniform Z scale which reads 32 Z at the ice point and 212 Z at the steam point. When the temperature of a beaker of water rises, the reading increases from 50 Z to 104 Z. By how many kelvins has the temperature of the water risen?',
    ['%s K' % fx(dT, 0), '%s K' % fx(dT + 273, 0), '%d K' % dZ, '%s K' % fx((dZ - 32) / 1.8, 1)], 'A', '%s K' % fx(dT, 0),
    r'180 Z 對應 100 °C，所以 $\Delta\theta=54\times\dfrac{100}{180}=30$ °C。溫度差在攝氏及開爾文溫標數值相同，所以上升 30 K。B：溫度差也加 273；C：以為每 Z 等於 1 K；D：多減了一次 32 Z。',
    r'180 Z corresponds to 100 °C, so $\Delta\theta=54\times\dfrac{100}{180}=30$ °C. A temperature difference has the same value in °C and K, so the rise is 30 K. B: adds 273 to a temperature difference; C: assumes 1 Z = 1 K; D: subtracts 32 Z unnecessarily.'))

# ---------------- conv SQ ----------------
# SQ1 易：燒杯圖
Q.append(sq(1,
    r'一支水銀溫度計 P 和一支酒精溫度計 Q 都已在冰點及汽點定標，並按線性比例刻度。把兩者放進同一杯水中，如圖所示，不斷攪拌，到達熱平衡後，P 讀 40.0 °C，Q 讀 38.6 °C。',
    r'A mercury thermometer P and an alcohol thermometer Q have both been calibrated at the ice point and the steam point and graduated by linear proportion. They are put into the same beaker of water as shown and the water is stirred continuously. After thermal equilibrium is reached, P reads 40.0 °C and Q reads 38.6 °C.',
    [P(1, 1, r'若把 P 和 Q 一同放進熔化中的純冰，Q 的讀數是多少？', r'If P and Q are put together into pure melting ice, what is the reading of Q?',
       r'0 °C（冰點是定標點）', r'0 °C (the ice point is a calibration point)', '1A'),
     P(2, 3, r'兩支溫度計都已正確定標，為何在這杯水中的讀數不同？', r'Both thermometers are correctly calibrated. Why are their readings in this beaker of water different?',
       r'兩支溫度計只保證在兩個固定點讀數相同（1）；水銀和酒精的膨脹隨溫度改變的方式不同（不互成正比），所以在中間溫度用比例法刻度會得出不同讀數（1）。',
       r'The two thermometers only must agree at the two fixed points (1); mercury and alcohol do not expand with temperature in the same way (not in proportion to each other), so linear graduation gives different readings at intermediate temperatures (1).', '1+1'),
     P(1, 2, r'為何實驗時要不斷攪拌水？', r'Why is the water stirred continuously during the experiment?',
       r'使水的溫度均勻，確保兩支溫度計量度同一溫度（1）。', r'To make the water temperature uniform so that both thermometers measure the same temperature (1).', '1')],
    fig_zh=beaker('zh', ['P', 'Q'], [0.52, 0.48]), fig_en=beaker('en', ['P', 'Q'], [0.52, 0.48])))

# SQ2 易：X 刻度
x0, x100 = 30, 180
xa = x0 + 0.40 * (x100 - x0)
tb = lin(111, x0, x100)
Q.append(sq(1,
    r'一支溫度計刻上了均勻的 X 刻度。它在冰點讀 %d X，在汽點讀 %d X。' % (x0, x100),
    r'A thermometer has a uniform X scale. It reads %d X at the ice point and %d X at the steam point.' % (x0, x100),
    [P(2, 2, r'當溫度為 40 °C 時，它的讀數是多少？', r'What is its reading when the temperature is 40 °C?',
       r'$X=%d+\dfrac{40}{100}\times(%d-%d)$（1M）$=%d$ X（1A）' % (x0, x100, x0, xa), r'$X=%d+\dfrac{40}{100}\times(%d-%d)$ (1M) $=%d$ X (1A)' % (x0, x100, x0, xa), '1M+1A'),
     P(2, 2, r'當它讀 111 X 時，溫度是多少？', r'What is the temperature when it reads 111 X?',
       r'$\theta=\dfrac{111-%d}{%d-%d}\times100$（1M）$=%s$（1A）' % (x0, x100, x0, C(tb, 0)), r'$\theta=\dfrac{111-%d}{%d-%d}\times100$ (1M) $=%s$ (1A)' % (x0, x100, x0, C(tb, 0)), '1M+1A'),
     P(1, 1, r'讀數上升 15 X 相當於溫度上升多少 °C？', r'A rise of 15 X in the reading corresponds to a rise of how many °C in temperature?',
       r'$15\times\dfrac{100}{150}=10$ °C（1A）', r'$15\times\dfrac{100}{150}=10$ °C (1A)', '1A')]))
assert xa == 90 and abs(tb - 54) < 1e-9

# SQ3 易：刻錯的溫度計
a0, a100, rd3, ta3 = -4, 106, 51, 20
t1 = lin(rd3, a0, a100); r2 = a0 + (a100 - a0) / 100 * ta3
Q.append(sq(1,
    r'一支溫度計的刻度均勻但刻得不準：它放在熔化中的純冰時讀 %s °C，放在標準大氣壓下沸水上方的蒸汽中時讀 %d °C。' % (fx(a0, 0), a100),
    r'A thermometer has a uniform scale but is wrongly marked: it reads %s °C in pure melting ice and %d °C in the steam above boiling water at standard atmospheric pressure.' % (fx(a0, 0), a100),
    [P(2, 2, r'當它讀 %d °C 時，真實溫度是多少？' % rd3, r'What is the actual temperature when it reads %d °C?' % rd3,
       r'$\theta=\dfrac{%d-(%d)}{%d-(%d)}\times100$（1M）$=%s$（1A）' % (rd3, a0, a100, a0, C(t1)), r'$\theta=\dfrac{%d-(%d)}{%d-(%d)}\times100$ (1M) $=%s$ (1A)' % (rd3, a0, a100, a0, C(t1)), '1M+1A'),
     P(2, 2, r'當真實溫度為 %d °C 時，它的讀數是多少？' % ta3, r'What is its reading when the actual temperature is %d °C?' % ta3,
       r'讀數 $=%d+\dfrac{%d}{100}\times%d$（1M）$=%s$（1A）' % (a0, a100 - a0, ta3, C(r2)), r'Reading $=%d+\dfrac{%d}{100}\times%d$ (1M) $=%s$ (1A)' % (a0, a100 - a0, ta3, C(r2)), '1M+1A')]))
assert abs(t1 - 50) < 1e-9 and abs(r2 - 18) < 1e-9

# SQ4 易：兩支溫度計讀數表
Mv = [0, 25.0, 50.0, 75.0, 100]; Nv = [0, 27.5, 53.0, 77.0, 100]
Q.append(sq(1,
    r'溫度計 M（水銀溫度計）和 N（電阻溫度計）都已在冰點及汽點定標。把兩者一同放進水浴中，在不同溫度記錄讀數如下。',
    r'Thermometer M (a mercury thermometer) and thermometer N (a resistance thermometer) have both been calibrated at the ice point and the steam point. They are placed together in a water bath and their readings at different temperatures are recorded below.',
    [P(2, 2, r'在哪兩個溫度兩者的讀數必定相同？解釋你的答案。', r'At which two temperatures must the two readings be the same? Explain your answer.',
       r'0 °C 及 100 °C（1）；這兩點是兩支溫度計的定標點（固定點）（1）。', r'0 °C and 100 °C (1); these are the calibration points (fixed points) of both thermometers (1).', '1+1'),
     P(1, 1, r'當 M 讀 50.0 °C 時，N 的讀數比 M 高多少？', r'When M reads 50.0 °C, by how much is the reading of N higher than that of M?',
       r'$53.0-50.0=3.0$ °C（1A）', r'$53.0-50.0=3.0$ °C (1A)', '1A'),
     P(2, 3, r'一名學生說：「N 的讀數與 M 不同，所以 N 一定壞了。」評論這說法。', r'A student says, "The readings of N differ from those of M, so N must be faulty." Comment on this statement.',
       r'不正確（1）。兩支溫度計用不同的測溫性質，它們隨溫度改變的方式不同，所以在固定點之間讀數可以不同，並不代表 N 壞了；要判斷哪一支較接近真實溫度，須與標準溫度計（例如氣體溫度計）比較（1）。',
       r'Not correct (1). The two thermometers use different thermometric properties which vary with temperature in different ways, so their readings can differ between the fixed points; this does not mean N is faulty. To judge which is closer to the actual temperature, they must be compared with a standard thermometer (e.g. a gas thermometer) (1).', '1+1')],
    **tabs([['M 的讀數 / °C', '0', '25.0', '50.0', '75.0', '100'], ['N 的讀數 / °C', '0', '27.5', '53.0', '77.0', '100']],
           [['Reading of M / °C', '0', '25.0', '50.0', '75.0', '100'], ['Reading of N / °C', '0', '27.5', '53.0', '77.0', '100']])))

# SQ5 中：液柱 vs 氣體溫度計
thL = [0, 20, 40, 60, 80, 100]; LL = [2.5, 4.7, 7.0, 9.4, 11.9, 14.5]
r40 = lin(7.0, 2.5, 14.5)
Q.append(sq(2,
    r'一名學生把一支未刻度的液柱溫度計與一支定容氣體溫度計一同放進水浴中，量得液柱長度 $L$ 與氣體溫度計讀數 $\theta$ 如下。之後他以冰點及汽點按線性比例為液柱溫度計刻度。',
    r'A student places an unmarked liquid-in-glass thermometer together with a constant-volume gas thermometer in a water bath. The column length $L$ and the reading $\theta$ of the gas thermometer are shown below. He then graduates the liquid-in-glass thermometer by linear proportion using the ice point and the steam point.',
    [P(1, 1, r'寫出 $L_0$ 和 $L_{100}$。', r'Write down $L_0$ and $L_{100}$.',
       r'$L_0=2.5$ cm，$L_{100}=14.5$ cm（1A）', r'$L_0=2.5$ cm, $L_{100}=14.5$ cm (1A)', '1A'),
     P(2, 2, r'當氣體溫度計讀 40 °C 時，液柱溫度計的讀數是多少？', r'When the gas thermometer reads 40 °C, what is the reading of the liquid-in-glass thermometer?',
       r'$\dfrac{7.0-2.5}{14.5-2.5}\times100$（1M）$=%s$（1A）' % C(r40), r'$\dfrac{7.0-2.5}{14.5-2.5}\times100$ (1M) $=%s$ (1A)' % C(r40), '1M+1A'),
     P(2, 3, r'參考表中數據，解釋為何在 0 °C 與 100 °C 之間液柱溫度計的讀數偏低。', r'With reference to the data, explain why the reading of the liquid-in-glass thermometer is low between 0 °C and 100 °C.',
       r'每升高 20 °C，$L$ 的增加由 2.2 cm 逐漸增至 2.6 cm，液體在較高溫度膨脹得較快（1）；所以在中間溫度 $L$ 比按比例的值小，計得的讀數偏低（1）。',
       r'For every 20 °C rise, the increase in $L$ grows from 2.2 cm to 2.6 cm: the liquid expands faster at higher temperatures (1); so at intermediate temperatures $L$ is smaller than the proportional value and the reading is low (1).', '1+1')],
    **tabs([[r'$\theta$ / °C'] + ['%d' % v for v in thL], [r'$L$ / cm'] + ['%.1f' % v for v in LL]],
           [[r'$\theta$ / °C'] + ['%d' % v for v in thL], [r'$L$ / cm'] + ['%.1f' % v for v in LL]])))
assert abs(r40 - 37.5) < 1e-9

# SQ6 中：熱敏電阻數據表
thR = [0, 25, 50, 75, 100]; RR = [8.00, 3.20, 1.40, 0.70, 0.40]
r25 = lin(3.20, 8.00, 0.40)
R50 = 8.00 + 0.5 * (0.40 - 8.00)
t50 = interp(R50, RR, thR)
Q.append(sq(2,
    r'下表列出一個熱敏電阻在不同溫度（由氣體溫度計量得）的電阻 $R$。一名學生以冰點及汽點按線性比例，把這熱敏電阻刻度成溫度計。',
    r'The table shows the resistance $R$ of a thermistor at different temperatures measured by a gas thermometer. A student graduates the thermistor as a thermometer by linear proportion using the ice point and the steam point.',
    [P(2, 2, r'當真實溫度為 25 °C 時，熱敏電阻溫度計的讀數是多少？', r'What is the reading of the thermistor thermometer when the actual temperature is 25 °C?',
       r'$\dfrac{3.20-8.00}{0.40-8.00}\times100$（1M）$=%s$（1A）' % C(r25), r'$\dfrac{3.20-8.00}{0.40-8.00}\times100$ (1M) $=%s$ (1A)' % C(r25), '1M+1A'),
     P(2, 3, r'當熱敏電阻溫度計讀 50 °C 時，真實溫度約是多少？（假設在表中相鄰兩點之間 $R$ 隨溫度線性改變。）', r'When the thermistor thermometer reads 50 °C, what is the actual temperature approximately? (Assume $R$ varies linearly with temperature between neighbouring points in the table.)',
       r'$R=8.00-0.5\times7.60=%.2f$ k$\Omega$（1M），介乎 0 °C 與 25 °C 之間：$\theta=\dfrac{8.00-%.2f}{8.00-3.20}\times25=%s$（1A）' % (R50, R50, C(t50)),
       r'$R=8.00-0.5\times7.60=%.2f$ k$\Omega$ (1M), between 0 °C and 25 °C: $\theta=\dfrac{8.00-%.2f}{8.00-3.20}\times25=%s$ (1A)' % (R50, R50, C(t50)), '1M+1A'),
     P(2, 3, r'這熱敏電阻很靈敏，但不適合按線性比例刻度。解釋原因，並建議如何用它準確量度溫度。', r'The thermistor is very sensitive but is not suitable for linear graduation. Explain why, and suggest how it can be used to measure temperature accurately.',
       r'$R$ 不隨溫度線性改變（相同溫度變化下，$R$ 的改變在低溫時大得多），按比例刻度會有很大誤差（1）；應以氣體溫度計（標準溫度計）定出 $R$–$\theta$ 定標曲線，再由曲線讀出溫度（1）。',
       r'$R$ does not vary linearly with temperature (the change in $R$ is much larger at low temperatures), so linear graduation gives large errors (1); a calibration curve of $R$ against $\theta$ should be obtained using a gas (standard) thermometer and the temperature read from the curve (1).', '1+1')],
    **tabs([[r'$\theta$ / °C'] + ['%d' % v for v in thR], [r'$R$ / k$\Omega$'] + ['%.2f' % v for v in RR]],
           [[r'$\theta$ / °C'] + ['%d' % v for v in thR], [r'$R$ / k$\Omega$'] + ['%.2f' % v for v in RR]])))

# SQ7 中：銅線與鎳線
Cu = [20.0, 24.3, 28.6]; Ni = [20.0, 25.6, 32.4]
rNi = lin(Ni[1], Ni[0], Ni[2]); rCu = lin(Cu[1], Cu[0], Cu[2])
Q.append(sq(2,
    r'兩卷金屬線，一卷是銅，一卷是鎳。下表列出它們在三個真實溫度時的電阻。兩卷金屬線都以冰點及汽點按線性比例刻度成電阻溫度計。',
    r'There are two coils of metal wire, one of copper and one of nickel. The table shows their resistances at three actual temperatures. Each coil is made into a resistance thermometer graduated by linear proportion using the ice point and the steam point.',
    [P(2, 2, r'當真實溫度為 50 °C 時，鎳線溫度計的讀數是多少？', r'What is the reading of the nickel thermometer when the actual temperature is 50 °C?',
       r'$\dfrac{25.6-20.0}{32.4-20.0}\times100$（1M）$=%s$（1A）' % C(rNi), r'$\dfrac{25.6-20.0}{32.4-20.0}\times100$ (1M) $=%s$ (1A)' % C(rNi), '1M+1A'),
     P(1, 1, r'當真實溫度為 50 °C 時，銅線溫度計的讀數是多少？', r'What is the reading of the copper thermometer when the actual temperature is 50 °C?',
       r'$\dfrac{24.3-20.0}{28.6-20.0}\times100=%s$（1A）' % C(rCu), r'$\dfrac{24.3-20.0}{28.6-20.0}\times100=%s$ (1A)' % C(rCu), '1A'),
     P(2, 3, r'哪一卷金屬線的讀數較接近真實溫度？哪一卷較靈敏？各給一個理由。', r'Which coil gives readings closer to the actual temperature? Which coil is more sensitive? Give a reason for each.',
       r'銅：電阻隨溫度線性改變，中間溫度讀數準確（1）；鎳：每 1 °C 電阻改變較大（0 °C 至 100 °C 改變 12.4 $\Omega$，大於銅的 8.6 $\Omega$），較靈敏（1）。',
       r'Copper: its resistance varies linearly with temperature, so the readings in between are accurate (1); nickel: its resistance changes more per 1 °C (12.4 $\Omega$ from 0 °C to 100 °C, compared with 8.6 $\Omega$ for copper), so it is more sensitive (1).', '1+1')],
    **tabs([['真實溫度 / °C', '0', '50', '100'], [r'銅線的電阻 / $\Omega$'] + ['%.1f' % v for v in Cu], [r'鎳線的電阻 / $\Omega$'] + ['%.1f' % v for v in Ni]],
           [['Actual temperature / °C', '0', '50', '100'], [r'Resistance of copper / $\Omega$'] + ['%.1f' % v for v in Cu], [r'Resistance of nickel / $\Omega$'] + ['%.1f' % v for v in Ni]])))
assert abs(rCu - 50) < 1e-9

# SQ8 中：B 對氣體溫度計的讀數線圖
kB = 0.0024
fB = lambda t: t + kB * t * (100 - t)
tB40 = 0
lo, hi = 0.0, 100.0
for _ in range(60):
    mid = (lo + hi) / 2
    if fB(mid) < 40: lo = mid
    else: hi = mid
tB40 = (lo + hi) / 2
g = G(0, 100, 20, 0, 100, 20, r'$\theta$（氣體溫度計）/ °C', r'B 的讀數 / °C', u=1.0)
g.curve(fB, 0, 100).line([(0, 0), (100, 100)], 'dashed,line width=0.6pt').lab(60, fB(60) + 4, 'B', 'south east')
g_en = G(0, 100, 20, 0, 100, 20, r'$\theta$ (gas thermometer) / °C', r'reading of B / °C', u=1.0)
g_en.items = g.items
Q.append(sq(2,
    r'溫度計 B 以冰點及汽點按線性比例刻度。把它與一支氣體溫度計一同放在不同溫度的水中，B 的讀數對氣體溫度計讀數 $\theta$ 的線圖如圖所示（實線）。虛線表示「讀數 = $\theta$」。',
    r'Thermometer B is graduated by linear proportion using the ice point and the steam point. It is placed together with a gas thermometer in water at different temperatures. The graph of the reading of B against the reading $\theta$ of the gas thermometer is shown (solid line). The dashed line represents "reading = $\theta$".',
    [P(1, 1, r'當氣體溫度計讀 50 °C 時，B 的讀數是多少？', r'What is the reading of B when the gas thermometer reads 50 °C?',
       r'%s（1A）' % C(fB(50), 0), r'%s (1A)' % C(fB(50), 0), '1A'),
     P(2, 2, r'當 B 讀 40 °C 時，真實溫度約是多少？在圖上顯示你的方法。', r'When B reads 40 °C, what is the actual temperature approximately? Show your method on the graph.',
       r'由縱軸 40 °C 橫畫至曲線，再向下讀橫軸（1）；約 %s（接受 %d–%d °C）（1A）' % (C(tB40, 0), round(tB40) - 1, round(tB40) + 1),
       r'Draw across from 40 °C on the vertical axis to the curve, then down to the horizontal axis (1); about %s (accept %d–%d °C) (1A)' % (C(tB40, 0), round(tB40) - 1, round(tB40) + 1), '1+1A'),
     P(1, 1, r'在哪兩個溫度 B 的讀數等於 $\theta$？', r'At which two temperatures does the reading of B equal $\theta$?',
       r'0 °C 及 100 °C（1A）', r'0 °C and 100 °C (1A)', '1A'),
     P(2, 2, r'B 所用的測溫性質是否隨真實溫度線性改變？解釋你的答案。', r'Does the thermometric property used by B vary linearly with actual temperature? Explain your answer.',
       r'否（1）。若測溫性質隨溫度線性改變，B 的讀數會在所有溫度都等於 $\theta$，線圖會與虛線重疊；但實線在兩固定點之間偏離虛線（1）。',
       r'No (1). If the property varied linearly with temperature, the reading of B would equal $\theta$ at all temperatures and the graph would lie on the dashed line; but the solid line deviates from it between the fixed points (1).', '1+1')],
    fig_zh=g.tikz(), fig_en=g_en.tikz()))
assert abs(fB(50) - 56) < 1e-9

# SQ9 中：熱電偶外推
th4 = [0, 100, 200, 300]; e4 = [0, 4.10, 8.60, 13.5]
r300 = e4[3] / e4[1] * 100
Q.append(sq(2,
    r'一個熱電偶的冷接點保持在 0 °C。下表列出熱接點在不同溫度（由標準溫度計量得）時的電動勢 $\varepsilon$。一名技術員只用冰點及汽點的數據，按線性比例把熱電偶刻度成溫度計，並用它量度一個焗爐的溫度。',
    r'The cold junction of a thermocouple is kept at 0 °C. The table shows the e.m.f. $\varepsilon$ with the hot junction at different temperatures measured by a standard thermometer. A technician uses only the ice-point and steam-point data to graduate the thermocouple by linear proportion, and uses it to measure the temperature of an oven.',
    [P(2, 2, r'焗爐的真實溫度為 300 °C。熱電偶溫度計的讀數是多少？', r'The actual temperature of the oven is 300 °C. What is the reading of the thermocouple thermometer?',
       r'$\dfrac{13.5}{4.10}\times100$（1M）$=%s$（1A）' % C(r300, 0), r'$\dfrac{13.5}{4.10}\times100$ (1M) $=%s$ (1A)' % C(r300, 0), '1M+1A'),
     P(1, 1, r'讀數偏高還是偏低？相差多少？', r'Is the reading too high or too low? By how much?',
       r'偏高 %s（1A）' % C(r300 - 300, 0), r'Too high by %s (1A)' % C(r300 - 300, 0), '1A'),
     P(2, 3, r'建議技術員應如何改善，以準確量度焗爐的溫度。', r'Suggest how the technician should improve the method so as to measure the oven temperature accurately.',
       r'用表中各點（以標準溫度計量得）畫出 $\varepsilon$–$\theta$ 定標曲線（1），量得電動勢後由曲線讀出溫度，而不是用冰點、汽點的比例外推（1）。',
       r'Plot a calibration curve of $\varepsilon$ against $\theta$ using all the data in the table (measured with the standard thermometer) (1), then read the temperature from the curve for the measured e.m.f., instead of extrapolating proportionally from the ice and steam points (1).', '1+1')],
    **tabs([[r'$\theta$ / °C', '0', '100', '200', '300'], [r'$\varepsilon$ / mV', '0', '4.10', '8.60', '13.5']],
           [[r'$\theta$ / °C', '0', '100', '200', '300'], [r'$\varepsilon$ / mV', '0', '4.10', '8.60', '13.5']])))

# SQ10 中：P、Q 兩個任意刻度
Q.append(sq(2,
    r'溫度計甲有均勻的 P 刻度，在冰點讀 40 P，在汽點讀 240 P。溫度計乙有均勻的 Q 刻度，在冰點讀 $-$20 Q，在汽點讀 80 Q。兩支溫度計用同一種測溫性質。',
    r'Thermometer I has a uniform P scale which reads 40 P at the ice point and 240 P at the steam point. Thermometer II has a uniform Q scale which reads $-$20 Q at the ice point and 80 Q at the steam point. Both thermometers use the same thermometric property.',
    [P(1, 1, r'甲讀 140 P。溫度是多少？', r'Thermometer I reads 140 P. What is the temperature?',
       r'$\dfrac{140-40}{200}\times100=50$ °C（1A）', r'$\dfrac{140-40}{200}\times100=50$ °C (1A)', '1A'),
     P(2, 2, r'在這溫度，乙的讀數是多少？', r'What is the reading of thermometer II at this temperature?',
       r'$Q=-20+\dfrac{50}{100}\times100$（1M）$=30$ Q（1A）', r'$Q=-20+\dfrac{50}{100}\times100$ (1M) $=30$ Q (1A)', '1M+1A'),
     P(2, 3, r'在哪一個溫度，兩支溫度計的讀數數值相同？', r'At what temperature do the two thermometers show the same numerical reading?',
       r'$40+2\theta=-20+\theta$（1M），$\theta=-60$ °C（1A）（此時兩者都讀 $-$80）', r'$40+2\theta=-20+\theta$ (1M), $\theta=-60$ °C (1A) (both then read $-$80)', '1M+1A')]))

# SQ11 中：刻錯溫度計，何時讀數正確
a0, a100 = 1.0, 97.0
kk = (a100 - a0) / 100
t49 = lin(49.0, a0, a100); tcor = a0 / (1 - kk)
Q.append(sq(2,
    r'一支溫度計的刻度均勻但刻得不準：在冰點讀 1.0 °C，在汽點讀 97.0 °C。',
    r'A thermometer has a uniform scale but is wrongly marked: it reads 1.0 °C at the ice point and 97.0 °C at the steam point.',
    [P(2, 2, r'當它讀 49.0 °C 時，真實溫度是多少？', r'What is the actual temperature when it reads 49.0 °C?',
       r'$\dfrac{49.0-1.0}{97.0-1.0}\times100$（1M）$=%s$（1A）' % C(t49), r'$\dfrac{49.0-1.0}{97.0-1.0}\times100$ (1M) $=%s$ (1A)' % C(t49), '1M+1A'),
     P(2, 3, r'在哪一個真實溫度，它的讀數正確？', r'At what actual temperature is its reading correct?',
       r'讀數 $=1.0+0.96\theta=\theta$（1M），$\theta=%s$（1A）' % C(tcor), r'Reading $=1.0+0.96\theta=\theta$ (1M), $\theta=%s$ (1A)' % C(tcor), '1M+1A'),
     P(1, 1, r'在高於 (b) 的溫度時，它的讀數偏高還是偏低？', r'At temperatures above that in (b), is its reading too high or too low?',
       r'偏低（每度只有 0.96 格）（1A）', r'Too low (only 0.96 division per degree) (1A)', '1A')]))
assert abs(tcor - 25) < 1e-9

# SQ12 中：水銀溫度計與電阻溫度計對照
Hg = [0, 20, 40, 60, 80, 100]; RH = [50.0, 54.4, 58.6, 62.6, 66.4, 70.0]
r60 = lin(62.6, 50.0, 70.0)
R50 = 60.0
h50 = interp(R50, RH, Hg)
Q.append(sq(2,
    r'一名學生把一支水銀溫度計和一個電阻溫度計的感溫線圈一同放進水浴中，記錄水銀溫度計的讀數及線圈的電阻 $R$ 如下。電阻溫度計以冰點及汽點按線性比例刻度。',
    r'A student places a mercury thermometer and the sensing coil of a resistance thermometer together in a water bath. The readings of the mercury thermometer and the resistance $R$ of the coil are recorded below. The resistance thermometer is graduated by linear proportion using the ice point and the steam point.',
    [P(2, 2, r'當水銀溫度計讀 60 °C 時，電阻溫度計的讀數是多少？', r'What is the reading of the resistance thermometer when the mercury thermometer reads 60 °C?',
       r'$\dfrac{62.6-50.0}{70.0-50.0}\times100$（1M）$=%s$（1A）' % C(r60), r'$\dfrac{62.6-50.0}{70.0-50.0}\times100$ (1M) $=%s$ (1A)' % C(r60), '1M+1A'),
     P(2, 3, r'當電阻溫度計讀 50.0 °C 時，水銀溫度計的讀數約是多少？（假設在表中相鄰兩點之間兩者成線性關係。）', r'When the resistance thermometer reads 50.0 °C, what is the reading of the mercury thermometer approximately? (Assume a linear relation between neighbouring points in the table.)',
       r'$R=60.0$ $\Omega$（1M），介乎 40 °C 與 60 °C 之間：$40+\dfrac{60.0-58.6}{62.6-58.6}\times20=%s$（1A）' % C(h50),
       r'$R=60.0$ $\Omega$ (1M), between 40 °C and 60 °C: $40+\dfrac{60.0-58.6}{62.6-58.6}\times20=%s$ (1A)' % C(h50), '1M+1A'),
     P(1, 2, r'能否由這些數據斷定哪一支溫度計較準確？簡單解釋。', r'Can you decide from these data which thermometer is more accurate? Explain briefly.',
       r'不能；須與標準溫度計（例如定容氣體溫度計）比較才可判斷（1）。', r'No; they must be compared with a standard thermometer (e.g. a constant-volume gas thermometer) (1).', '1')],
    **tabs([['水銀溫度計讀數 / °C'] + ['%d' % v for v in Hg], [r'$R$ / $\Omega$'] + ['%.1f' % v for v in RH]],
           [['Mercury thermometer reading / °C'] + ['%d' % v for v in Hg], [r'$R$ / $\Omega$'] + ['%.1f' % v for v in RH]])))
assert abs(h50 - 47) < 1e-9

# SQ13 難：液柱溫度計誤差分析
thL = [0, 20, 40, 60, 80, 100]; LL = [3.0, 4.6, 6.4, 8.4, 10.6, 13.0]
rd = [lin(L, 3.0, 13.0) for L in LL]
err = [r_ - t_ for r_, t_ in zip(rd, thL)]
L30 = 3.0 + 0.30 * 10.0
t30 = interp(L30, LL, thL)
Q.append(sq(3,
    r'下表列出一支液柱溫度計的液柱長度 $L$ 與真實溫度 $\theta$（由氣體溫度計量得）的關係。這支溫度計以冰點及汽點按線性比例刻度。',
    r'The table shows the column length $L$ of a liquid-in-glass thermometer and the actual temperature $\theta$ measured by a gas thermometer. The thermometer is graduated by linear proportion using the ice point and the steam point.',
    [P(2, 3, r'計算真實溫度為 20 °C、40 °C、60 °C 及 80 °C 時這支溫度計的讀數。', r'Calculate the readings of this thermometer at actual temperatures of 20 °C, 40 °C, 60 °C and 80 °C.',
       r'讀數 $=\dfrac{L-3.0}{10.0}\times100$（1M）；依次為 %s（1A）' % '、'.join(C(v, 0) for v in rd[1:5]),
       r'Reading $=\dfrac{L-3.0}{10.0}\times100$ (1M); %s respectively (1A)' % ', '.join(C(v, 0) for v in rd[1:5]), '1M+1A'),
     P(1, 1, r'在表中哪些溫度，讀數的誤差最大？', r'At which temperatures in the table is the error in the reading greatest?',
       r'40 °C 及 60 °C（讀數都偏低 6 °C）（1A）', r'40 °C and 60 °C (both read 6 °C too low) (1A)', '1A'),
     P(3, 3, r'當這支溫度計讀 30.0 °C 時，真實溫度約是多少？（假設在表中相鄰兩點之間 $L$ 隨 $\theta$ 線性改變。）', r'When this thermometer reads 30.0 °C, what is the actual temperature approximately? (Assume $L$ varies linearly with $\theta$ between neighbouring points in the table.)',
       r'$L=3.0+0.300\times10.0=%.1f$ cm（1M）；介乎 20 °C（4.6 cm）與 40 °C（6.4 cm）之間（1M）；$\theta=20+\dfrac{%.1f-4.6}{6.4-4.6}\times20=%s$（1A）' % (L30, L30, C(t30)),
       r'$L=3.0+0.300\times10.0=%.1f$ cm (1M); between 20 °C (4.6 cm) and 40 °C (6.4 cm) (1M); $\theta=20+\dfrac{%.1f-4.6}{6.4-4.6}\times20=%s$ (1A)' % (L30, L30, C(t30)), '1M+1M+1A')],
    **tabs([[r'$\theta$ / °C'] + ['%d' % v for v in thL], [r'$L$ / cm'] + ['%.1f' % v for v in LL]],
           [[r'$\theta$ / °C'] + ['%d' % v for v in thL], [r'$L$ / cm'] + ['%.1f' % v for v in LL]])))
assert [round(e) for e in err] == [0, -4, -6, -6, -4, 0]

# SQ14 難：電阻隨溫度的二次關係
R0, A, Bq = 25.0, 3.9e-3, -6.0e-7
Rf = lambda t: R0 * (1 + A * t + Bq * t * t)
R100, R50, R400 = Rf(100), Rf(50), Rf(400)
r50 = lin(R50, R0, R100); r400 = lin(R400, R0, R100)
Q.append(sq(3,
    r'一個鉑電阻溫度計的電阻 $R$ 與真實溫度 $\theta$（單位為 °C）的關係為 \par\centerline{$R=25.0\,(1+3.9\times10^{-3}\,\theta-6.0\times10^{-7}\,\theta^{2})$ $\Omega$。}\par 這溫度計以冰點及汽點按線性比例刻度。',
    r'The resistance $R$ of a platinum resistance thermometer is related to the actual temperature $\theta$ (in °C) by \par\centerline{$R=25.0\,(1+3.9\times10^{-3}\,\theta-6.0\times10^{-7}\,\theta^{2})$ $\Omega$.}\par The thermometer is graduated by linear proportion using the ice point and the steam point.',
    [P(1, 1, r'求 $R_{100}$。', r'Find $R_{100}$.',
       r'$R_{100}=%s$ $\Omega$（1A）' % sf(R100, 3), r'$R_{100}=%s$ $\Omega$ (1A)' % sf(R100, 3), '1A'),
     P(3, 3, r'求真實溫度為 50 °C 時溫度計的讀數。', r'Find the reading of the thermometer when the actual temperature is 50 °C.',
       r'$R_{50}=%s$ $\Omega$（1M）；讀數 $=\dfrac{%s-25.0}{%s-25.0}\times100$（1M）$=%s$（1A）' % (sf(R50, 4), sf(R50, 4), sf(R100, 3), C(r50)),
       r'$R_{50}=%s$ $\Omega$ (1M); reading $=\dfrac{%s-25.0}{%s-25.0}\times100$ (1M) $=%s$ (1A)' % (sf(R50, 4), sf(R50, 4), sf(R100, 3), C(r50)), '1M+1M+1A'),
     P(2, 3, r'用這溫度計量度 400 °C 的物體。求讀數，並說明在高溫時用比例法外推的問題。', r'The thermometer is used to measure an object at 400 °C. Find the reading, and state the problem of extrapolating proportionally at high temperatures.',
       r'$R_{400}=%s$ $\Omega$，讀數 $=%s$（1A）；比真實溫度低約 %s，偏差遠大於在 50 °C 時的偏差，外推誤差隨溫度增大（1）。' % (sf(R400, 3), C(r400, 0), C(400 - r400, 0)),
       r'$R_{400}=%s$ $\Omega$, reading $=%s$ (1A); about %s below the actual temperature, a much larger error than at 50 °C: the error of extrapolation grows with temperature (1).' % (sf(R400, 3), C(r400, 0), C(400 - r400, 0)), '1A+1')]))

# SQ15 難：以兩個非固定點校正溫度計 B
kb = (80.0 - 12.0) / (70.0 - 10.0); cb = 12.0 - kb * 10.0
a50 = (50.0 - cb) / kb
Q.append(sq(3,
    r'溫度計 B 的刻度均勻但未經準確定標。把它與一支準確的溫度計 A 一同放進兩杯水中：在第一杯水，A 讀 10.0 °C，B 讀 12.0 °C；在第二杯水，A 讀 70.0 °C，B 讀 80.0 °C。',
    r'Thermometer B has a uniform scale but has not been accurately calibrated. It is placed together with an accurate thermometer A into two beakers of water: in the first beaker A reads 10.0 °C and B reads 12.0 °C; in the second beaker A reads 70.0 °C and B reads 80.0 °C.',
    [P(2, 3, r'求 B 在熔化中的純冰中的讀數。', r'Find the reading of B in pure melting ice.',
       r'每 1 °C B 的讀數改變 $\dfrac{80.0-12.0}{70.0-10.0}=%.3f$（1M）；$12.0-%.3f\times10.0=%s$（1A）' % (kb, kb, C(cb, 2)),
       r'The reading of B changes by $\dfrac{80.0-12.0}{70.0-10.0}=%.3f$ per 1 °C (1M); $12.0-%.3f\times10.0=%s$ (1A)' % (kb, kb, C(cb, 2)), '1M+1A'),
     P(2, 3, r'當 B 讀 50.0 °C 時，A 的讀數是多少？', r'When B reads 50.0 °C, what is the reading of A?',
       r'$\theta=\dfrac{50.0-%s}{%.3f}$（1M）$=%s$（1A）' % (fx(cb, 2), kb, C(a50)), r'$\theta=\dfrac{50.0-%s}{%.3f}$ (1M) $=%s$ (1A)' % (fx(cb, 2), kb, C(a50)), '1M+1A'),
     P(1, 2, r'寫出你在 (a) 和 (b) 所作的一個假設。', r'State one assumption you have made in (a) and (b).',
       r'B 的測溫性質（讀數）與 A 的讀數成線性關係（或：B 的刻度均勻且讀數隨溫度線性改變）（1）。', r'The reading (thermometric property) of B varies linearly with the reading of A (or: the scale of B is uniform and its reading varies linearly with temperature) (1).', '1')]))

# ---------------- conv S（短計算） ----------------
# S1 易
t1 = lin(61, 25, 145)
Q.append(s(1, 2, 3,
    r'一支溫度計的 X 刻度均勻，在冰點讀 25 X，在汽點讀 145 X。當它讀 61 X 時，溫度是多少？',
    r'A thermometer has a uniform X scale which reads 25 X at the ice point and 145 X at the steam point. What is the temperature when it reads 61 X?',
    r'$\theta=\dfrac{61-25}{145-25}\times100$（1M）$=%s$（1A）' % C(t1), r'$\theta=\dfrac{61-25}{145-25}\times100$ (1M) $=%s$ (1A)' % C(t1)))
# S2 易
y35 = -40 + 0.35 * 200
Q.append(s(1, 2, 3,
    r'一支溫度計的 Y 刻度均勻，在冰點讀 $-$40 Y，在汽點讀 160 Y。當溫度為 35 °C 時，它的讀數是多少？',
    r'A thermometer has a uniform Y scale which reads $-$40 Y at the ice point and 160 Y at the steam point. What is its reading when the temperature is 35 °C?',
    r'$Y=-40+\dfrac{35}{100}\times200$（1M）$=%d$ Y（1A）' % y35, r'$Y=-40+\dfrac{35}{100}\times200$ (1M) $=%d$ Y (1A)' % y35))
# S3 易
t3 = lin(70, 1, 99)
Q.append(s(1, 2, 3,
    r'一支刻度均勻的溫度計在熔化中的純冰中讀 1 °C，在標準大氣壓下沸水上方的蒸汽中讀 99 °C。當它讀 70 °C 時，真實溫度是多少？',
    r'A thermometer with a uniform scale reads 1 °C in pure melting ice and 99 °C in the steam above boiling water at standard atmospheric pressure. What is the actual temperature when it reads 70 °C?',
    r'$\theta=\dfrac{70-1}{99-1}\times100$（1M）$=%s$（1A）' % C(t3), r'$\theta=\dfrac{70-1}{99-1}\times100$ (1M) $=%s$ (1A)' % C(t3)))
# S4 中
r4 = lin(33.6, 30.0, 41.5)
Q.append(s(2, 3, 4,
    r'一個電阻溫度計在冰點及汽點的電阻分別為 30.0 $\Omega$ 及 41.5 $\Omega$，並按線性比例刻度。在真實溫度 30 °C（由氣體溫度計量得）時，它的電阻為 33.6 $\Omega$。求電阻溫度計的讀數，並指出它比真實溫度高或低多少。',
    r'A resistance thermometer has resistances of 30.0 $\Omega$ at the ice point and 41.5 $\Omega$ at the steam point, and is graduated by linear proportion. At an actual temperature of 30 °C (measured by a gas thermometer), its resistance is 33.6 $\Omega$. Find the reading of the resistance thermometer and state how much higher or lower it is than the actual temperature.',
    r'讀數 $=\dfrac{33.6-30.0}{41.5-30.0}\times100$（1M）$=%s$（1A）；比真實溫度高 %s（1A）' % (C(r4), C(r4 - 30)),
    r'Reading $=\dfrac{33.6-30.0}{41.5-30.0}\times100$ (1M) $=%s$ (1A); %s higher than the actual temperature (1A)' % (C(r4), C(r4 - 30))))
# S5 中
k5 = (101.0 + 1.5) / 100; t5 = 1.5 / (k5 - 1)
Q.append(s(2, 3, 4,
    r'一支刻度均勻的溫度計在冰點讀 $-$1.5 °C，在汽點讀 101.0 °C。在哪一個真實溫度，它的讀數正確？',
    r'A thermometer with a uniform scale reads $-$1.5 °C at the ice point and 101.0 °C at the steam point. At what actual temperature is its reading correct?',
    r'讀數 $r=-1.5+\dfrac{102.5}{100}\theta$（1M）；令 $r=\theta$：$0.025\theta=1.5$（1M），$\theta=%s$（1A）' % C(t5),
    r'Reading $r=-1.5+\dfrac{102.5}{100}\theta$ (1M); setting $r=\theta$: $0.025\theta=1.5$ (1M), $\theta=%s$ (1A)' % C(t5)))
assert abs(t5 - 60) < 1e-9
# S6 中
t6 = lin(47, 15, 95); y6 = -10 + t6 / 100 * 250
Q.append(s(2, 3, 4,
    r'溫度計甲的 X 刻度在冰點讀 15 X、在汽點讀 95 X；溫度計乙的 Y 刻度在冰點讀 $-$10 Y、在汽點讀 240 Y。兩者刻度均勻並用同一種測溫性質。當甲讀 47 X 時，乙的讀數是多少？',
    r'The X scale of thermometer I reads 15 X at the ice point and 95 X at the steam point; the Y scale of thermometer II reads $-$10 Y at the ice point and 240 Y at the steam point. Both scales are uniform and both thermometers use the same thermometric property. When thermometer I reads 47 X, what is the reading of thermometer II?',
    r'$\theta=\dfrac{47-15}{95-15}\times100=%s$（1M+1A）；$Y=-10+\dfrac{%d}{100}\times250=%d$ Y（1A）' % (C(t6, 0), t6, y6),
    r'$\theta=\dfrac{47-15}{95-15}\times100=%s$ (1M+1A); $Y=-10+\dfrac{%d}{100}\times250=%d$ Y (1A)' % (C(t6, 0), t6, y6)))
assert t6 == 40 and y6 == 90
# S7 中
r7 = 6.60 / 4.25 * 100
Q.append(s(2, 2, 3,
    r'一個熱電偶（冷接點保持在 0 °C）在冰點及汽點的電動勢分別為 0 mV 及 4.25 mV，並按線性比例刻度。熱接點在真實溫度 150 °C 時電動勢為 6.60 mV。求熱電偶溫度計的讀數。',
    r'A thermocouple (cold junction kept at 0 °C) has e.m.f.s of 0 mV at the ice point and 4.25 mV at the steam point, and is graduated by linear proportion. With the hot junction at an actual temperature of 150 °C, the e.m.f. is 6.60 mV. Find the reading of the thermocouple thermometer.',
    r'讀數 $=\dfrac{6.60}{4.25}\times100$（1M）$=%s$（1A）（比真實溫度高約 5 °C）' % C(r7, 0),
    r'Reading $=\dfrac{6.60}{4.25}\times100$ (1M) $=%s$ (1A) (about 5 °C above the actual temperature)' % C(r7, 0)))
# S8 中
dT8 = 18 * 100 / (260 - 20)
Q.append(s(2, 2, 3,
    r'一支溫度計的 X 刻度均勻，在冰點讀 20 X，在汽點讀 260 X。一杯水冷卻時，讀數下降了 18 X。水的溫度下降了多少 K？',
    r'A thermometer has a uniform X scale which reads 20 X at the ice point and 260 X at the steam point. When a beaker of water cools, the reading falls by 18 X. By how many kelvins does the temperature of the water fall?',
    r'$\Delta\theta=18\times\dfrac{100}{240}$（1M）$=7.5$ °C，即下降 7.5 K（溫度差在兩溫標數值相同）（1A）',
    r'$\Delta\theta=18\times\dfrac{100}{240}$ (1M) $=7.5$ °C, i.e. a fall of 7.5 K (a temperature difference has the same value on both scales) (1A)'))
assert abs(dT8 - 7.5) < 1e-9
# S9 難
L25 = 4.0 + 0.25 * (14.0 - 4.0)
t9 = interp(L25, [4.0, 5.6, 7.4], [0, 20, 40])
Q.append(s(3, 3, 4,
    r'一支液柱溫度計的 $L_0=4.0$ cm，$L_{100}=14.0$ cm，並按線性比例刻度。用氣體溫度計量得：真實溫度 20 °C 時 $L=5.6$ cm，40 °C 時 $L=7.4$ cm。當這支溫度計讀 25.0 °C 時，真實溫度約是多少？（假設在 20 °C 與 40 °C 之間 $L$ 隨溫度線性改變。）',
    r'A liquid-in-glass thermometer has $L_0=4.0$ cm and $L_{100}=14.0$ cm and is graduated by linear proportion. Using a gas thermometer it is found that $L=5.6$ cm at an actual temperature of 20 °C and $L=7.4$ cm at 40 °C. When this thermometer reads 25.0 °C, what is the actual temperature approximately? (Assume $L$ varies linearly with temperature between 20 °C and 40 °C.)',
    r'$L=4.0+0.250\times10.0=%.1f$ cm（1M）；$\theta=20+\dfrac{%.1f-5.6}{7.4-5.6}\times20$（1M）$=%s$（1A）' % (L25, L25, C(t9)),
    r'$L=4.0+0.250\times10.0=%.1f$ cm (1M); $\theta=20+\dfrac{%.1f-5.6}{7.4-5.6}\times20$ (1M) $=%s$ (1A)' % (L25, L25, C(t9))))
assert abs(t9 - 30) < 1e-9
# S10 難
k10 = (84.0 - 22.5) / 60; c10 = 22.5 - k10 * 20
Q.append(s(3, 3, 4,
    r'一支刻度均勻的溫度計 B，在真實溫度 20 °C 時讀 22.5 °C，在真實溫度 80 °C 時讀 84.0 °C。把 B 放進熔化中的純冰中，它的讀數是多少？',
    r'A thermometer B with a uniform scale reads 22.5 °C at an actual temperature of 20 °C and 84.0 °C at an actual temperature of 80 °C. What does B read in pure melting ice?',
    r'每 1 °C 讀數改變 $\dfrac{84.0-22.5}{80-20}=%.3f$（1M）；讀數 $=22.5-%.3f\times20$（1M）$=%s$（1A）' % (k10, k10, C(c10)),
    r'The reading changes by $\dfrac{84.0-22.5}{80-20}=%.3f$ per 1 °C (1M); reading $=22.5-%.3f\times20$ (1M) $=%s$ (1A)' % (k10, k10, C(c10))))
assert abs(c10 - 2.0) < 1e-9

# =====================================================================
# 課題 graph：測溫性質線圖
# =====================================================================
CUR[0] = 'graph'
LCM, ROHM, RKOHM, EMV = r'$L$ / cm', r'$R$ / $\Omega$', r'$R$ / k$\Omega$', r'$\varepsilon$ / mV'


def F(g):
    return {'fig': g.tikz()}


def F2(make):
    """make(L) 回傳 G；中英圖分開。"""
    return {'fig_zh': make('zh').tikz(), 'fig_en': make('en').tikz()}


# ---- graph MC1 易：由直線讀溫度
f1 = lambda t: 3.0 + 0.15 * t
g = G(0, 100, 20, 0, 20, 4, TH, LCM, u=1.0, minor=4).line([(0, 3.0), (100, 18.0)])
Q.append(mco(1,
    r'圖示一支液柱溫度計的液柱長度 $L$ 與溫度 $\theta$ 的關係線圖。當 $L=9.0$ cm 時，溫度是多少？',
    r'The graph shows the relation between the column length $L$ of a liquid-in-glass thermometer and the temperature $\theta$. What is the temperature when $L=9.0$ cm?',
    [C(60, 0), C(40, 0), C(50, 0), C(9.0 / 18.0 * 100 - 0, 0) if False else '33 °C'], 'B', C(40, 0),
    r'由線圖，$L=9.0$ cm 對應 40 °C；或 $\theta=\dfrac{9.0-3.0}{18.0-3.0}\times100=40$ °C。A：$\dfrac{9.0}{18.0-3.0}\times100$，分子沒有減 $L_0$；C：$\dfrac{9.0}{18.0}\times100$；D：$\dfrac{9.0-3.0}{18.0}\times100$。',
    r'From the graph, $L=9.0$ cm corresponds to 40 °C; or $\theta=\dfrac{9.0-3.0}{18.0-3.0}\times100=40$ °C. A: $\dfrac{9.0}{18.0-3.0}\times100$, $L_0$ not subtracted in the numerator; C: $\dfrac{9.0}{18.0}\times100$; D: $\dfrac{9.0-3.0}{18.0}\times100$.', **F(g)))

# ---- graph MC2 易：斜率
g = G(0, 100, 20, 36, 60, 4, TH, ROHM, u=1.0, minor=4, ybreak=True).line([(0, 40), (100, 56)])
Q.append(mco(1,
    r'圖示一個金屬電阻溫度計的電阻 $R$ 與溫度 $\theta$ 的關係線圖。溫度每上升 1 °C，電阻增加多少？',
    r'The graph shows the relation between the resistance $R$ of a metal resistance thermometer and the temperature $\theta$. By how much does the resistance increase for each 1 °C rise in temperature?',
    [r'0.56 $\Omega$', r'0.40 $\Omega$', r'6.25 $\Omega$', r'0.16 $\Omega$'], 'D', r'0.16 $\Omega$',
    r'斜率 $=\dfrac{56-40}{100-0}=0.16$ $\Omega$ °C$^{-1}$。注意縱軸由 36 $\Omega$ 開始。A：$56\div100$，沒有減 $R_0$；B：$40\div100$；C：把比例倒轉，$100\div16$。',
    r'Slope $=\dfrac{56-40}{100-0}=0.16$ $\Omega$ °C$^{-1}$. Note that the vertical axis starts at 36 $\Omega$. A: $56\div100$, $R_0$ not subtracted; B: $40\div100$; C: inverts the ratio, $100\div16$.', **F(g)))


# ---- graph MC3 易：哪一個性質最適合作測溫性質
def mk3(L):
    g = G(0, 100, 20, 0, 10, 2, TH, r'$X$', u=1.0, minor=4)
    g.curve(lambda t: 1.0 + 0.0008 * (t - 50) ** 2 if True else 0, 0, 100)  # P：先降後升
    g.line([(0, 2.0), (100, 9.0)])  # R：線性、變化明顯
    g.line([(0, 4.6), (100, 5.2)])  # S：幾乎不變
    g.curve(lambda t: 6.0 + 2.0 * (1 - math.exp(-t / 12.0)), 0, 100)  # Q：很快便不再改變
    g.lab(100, 3.0, 'P', 'west').lab(100, 7.95, 'Q', 'west').lab(100, 9.0, 'R', 'west').lab(100, 5.2, 'S', 'west')
    return g


Q.append(mco(1,
    r'圖示四個物理量 P、Q、R、S 隨溫度 $\theta$ 改變的情況。哪一個最適合用作 0 °C 至 100 °C 溫度計的測溫性質？',
    r'The graph shows how four physical quantities P, Q, R and S vary with temperature $\theta$. Which one is the most suitable as the thermometric property of a thermometer for 0 °C to 100 °C?',
    ['P', 'Q', 'R', 'S'], 'C', 'R',
    r'好的測溫性質要在整個範圍內隨溫度連續、單調及明顯地改變。R 一直穩定上升且變化大。P 先降後升，同一數值對應兩個溫度；Q 在約 40 °C 以上幾乎不變；S 的變化太小，不靈敏。',
    r'A good thermometric property must vary continuously, monotonically and appreciably with temperature over the whole range. R rises steadily with a large change. P falls and then rises, so one value corresponds to two temperatures; Q hardly changes above about 40 °C; S changes too little to be sensitive.', **F2(mk3)))

# ---- graph MC4 易：熱敏電阻曲線讀溫度
bth = math.log(8.0 / 3.0) / 40
fT = lambda t: 8.0 * math.exp(-bth * t)
g = G(0, 100, 20, 0, 8, 2, TH, RKOHM, u=1.0, minor=4).curve(fT, 0, 100)
Q.append(mco(1,
    r'圖示一個熱敏電阻的電阻 $R$ 隨溫度 $\theta$ 改變的曲線。當 $R=3.0$ k$\Omega$ 時，溫度是多少？',
    r'The graph shows how the resistance $R$ of a thermistor varies with temperature $\theta$. What is the temperature when $R=3.0$ k$\Omega$?',
    [C(20, 0), C(30, 0), C(40, 0), C((8 - 3) / 8 * 100, 1)], 'C', C(40, 0),
    r'由 $R=3.0$ k$\Omega$ 橫畫至曲線，再向下讀得 40 °C。D：誤以為 $R$ 隨溫度線性改變，用 $\dfrac{8.0-3.0}{8.0}\times100$；A、B：讀錯格（每小格為 5 °C）。',
    r'Drawing across from $R=3.0$ k$\Omega$ to the curve and down gives 40 °C. D: wrongly assumes $R$ varies linearly and uses $\dfrac{8.0-3.0}{8.0}\times100$; A, B: misread the grid (each small square is 5 °C).', **F(g)))
assert abs(fT(40) - 3.0) < 1e-9

# ---- graph MC5 易：兩線比較靈敏度
g = G(0, 100, 20, 0, 24, 4, TH, LCM, u=1.0, minor=4).line([(0, 2), (100, 12)]).line([(0, 4), (100, 24)])
g.lab(100, 12, 'P', 'west').lab(100, 24, 'Q', 'west')
Q.append(mco(1,
    r'圖示兩支液柱溫度計 P 和 Q 的液柱長度 $L$ 與溫度 $\theta$ 的關係線圖。以下哪一項正確？',
    r'The graph shows the relation between column length $L$ and temperature $\theta$ for two liquid-in-glass thermometers P and Q. Which of the following is correct?',
    [('P 比 Q 靈敏，因為 P 的 $L_0$ 較小。', 'P is more sensitive than Q because $L_0$ of P is smaller.'),
     ('兩者一樣靈敏，因為兩條線都是直線。', 'They are equally sensitive because both graphs are straight lines.'),
     ('在 50 °C 時 P 的讀數比 Q 低。', 'At 50 °C the reading of P is lower than that of Q.'),
     ('Q 比 P 靈敏，因為每 1 °C 的液柱長度改變較大。', 'Q is more sensitive than P because its column length changes more per 1 °C.')], 'D',
    ('Q 比 P 靈敏，因為每 1 °C 的液柱長度改變較大。', 'Q is more sensitive than P because its column length changes more per 1 °C.'),
    r'靈敏度看斜率：Q 每 1 °C 改變 0.20 cm，P 只有 0.10 cm。A：$L_0$ 與靈敏度無關；B：直線只表示線性，不表示斜率相同；C：兩者都是線性並已定標，50 °C 時都讀 50 °C。',
    r'Sensitivity depends on the slope: Q changes by 0.20 cm per 1 °C, P only 0.10 cm. A: $L_0$ is unrelated to sensitivity; B: straight lines show linearity, not equal slopes; C: both are linear and calibrated, so both read 50 °C at 50 °C.', **F(g)))

# ---- graph MC6 易：由線圖讀電阻（縱軸不由零開始）
g = G(0, 100, 20, 18, 32, 2, TH, ROHM, u=1.0, minor=4, ybreak=True).line([(0, 20), (100, 30)])
Q.append(mco(1,
    r'圖示一個電阻溫度計的電阻 $R$ 與溫度 $\theta$ 的關係線圖。在 70 °C 時，電阻是多少？',
    r'The graph shows the relation between the resistance $R$ of a resistance thermometer and the temperature $\theta$. What is the resistance at 70 °C?',
    [r'27.0 $\Omega$', r'7.0 $\Omega$', r'21.0 $\Omega$', r'26.0 $\Omega$'], 'A', r'27.0 $\Omega$',
    r'由 70 °C 向上畫至直線，再橫讀得 27.0 $\Omega$（或 $R=20+0.10\times70=27.0$ $\Omega$）。B：只計算了增加量 $0.10\times70$；C：$0.70\times30$，以為 $R$ 與 $\theta$ 成正比；D：讀錯縱軸的小格（每小格 0.5 $\Omega$）。',
    r'Going up from 70 °C to the line and across gives 27.0 $\Omega$ (or $R=20+0.10\times70=27.0$ $\Omega$). B: only the increase $0.10\times70$; C: $0.70\times30$, assuming $R$ is proportional to $\theta$; D: misreads the small squares on the vertical axis (0.5 $\Omega$ each).', **F(g)))

# ---- graph MC7 易：每 10 °C 的液柱上升
g = G(0, 100, 20, 0, 20, 4, TH, LCM, u=1.0, minor=4).line([(0, 2.0), (100, 17.0)])
Q.append(mco(1,
    r'圖示一支液柱溫度計的 $L$–$\theta$ 線圖。溫度每上升 10 °C，液柱上升多少？',
    r'The graph shows the $L$–$\theta$ graph of a liquid-in-glass thermometer. By how much does the column rise for every 10 °C rise in temperature?',
    ['1.7 cm', '0.15 cm', '1.5 cm', '1.9 cm'], 'C', '1.5 cm',
    r'$\dfrac{17.0-2.0}{100}\times10=1.5$ cm。A：$\dfrac{17.0}{100}\times10$，沒有減 $L_0$；B：只計算了每 1 °C 的上升；D：$\dfrac{17.0+2.0}{10}$，把 $L_0$ 加錯。',
    r'$\dfrac{17.0-2.0}{100}\times10=1.5$ cm. A: $\dfrac{17.0}{100}\times10$, $L_0$ not subtracted; B: the rise per 1 °C only; D: $\dfrac{17.0+2.0}{10}$, $L_0$ wrongly added.', **F(g)))

# ---- graph MC8 易：橫軸以 K 為單位
g = G(273, 373, 20, 0, 16, 4, r'$T$ / K', LCM, u=1.0, minor=4, xbreak=True).line([(273, 4.0), (373, 14.0)])
Q.append(mco(1,
    r'圖示一支液柱溫度計的液柱長度 $L$ 與絕對溫度 $T$ 的關係線圖。當 $L=10.0$ cm 時，溫度是多少 °C？',
    r'The graph shows the relation between the column length $L$ of a liquid-in-glass thermometer and the absolute temperature $T$. What is the temperature in °C when $L=10.0$ cm?',
    ['333 °C', '60 °C', '40 °C', '100 °C'], 'B', '60 °C',
    r'由 $L=10.0$ cm 讀得 $T=333$ K，$\theta=333-273=60$ °C。A：沒有留意橫軸單位是 K；C：由 373 K 倒數 40；D：$\dfrac{10.0}{10.0}\times100$，把 $L_{100}-L_0$ 誤當作 $L$。',
    r'From $L=10.0$ cm, $T=333$ K, so $\theta=333-273=60$ °C. A: ignores that the horizontal axis is in K; C: counts 40 back from 373 K; D: $\dfrac{10.0}{10.0}\times100$, mistaking $L_{100}-L_0$ for $L$.', **F(g)))

# ---- graph MC9 中：向上彎曲線 → 讀數
f9 = lambda t: 4.0 + 0.08 * t + 0.0004 * t * t
r9 = lin(f9(50), 4.0, 16.0)
g = G(0, 100, 20, 0, 16, 4, TH, LCM, u=1.0, minor=4).curve(f9, 0, 100).line([(0, 4.0), (100, 16.0)], 'dashed,line width=0.6pt')
Q.append(mco(2,
    r'圖示某液體溫度計的液柱長度 $L$ 隨真實溫度 $\theta$ 改變的曲線（實線），虛線連接冰點及汽點兩點。這溫度計以冰點及汽點按線性比例刻度。當真實溫度為 50 °C 時，它的讀數是多少？',
    r'The graph shows how the column length $L$ of a liquid thermometer varies with the actual temperature $\theta$ (solid curve). The dashed line joins the ice-point and steam-point values. The thermometer is graduated by linear proportion using the ice point and the steam point. What is its reading when the actual temperature is 50 °C?',
    [C(50), C(100 - r9), C(r9), C(f9(50) / 16.0 * 100)], 'C', C(r9),
    r'由曲線讀得 50 °C 時 $L=%.1f$ cm，讀數 $=\dfrac{%.1f-4.0}{16.0-4.0}\times100=%s$。A：以為曲線上的點讀數準確；B：$100-%s$；D：$\dfrac{%.1f}{16.0}\times100$。' % (f9(50), f9(50), C(r9), fx(r9), f9(50)),
    r'From the curve, $L=%.1f$ cm at 50 °C, so reading $=\dfrac{%.1f-4.0}{16.0-4.0}\times100=%s$. A: assumes the reading is accurate; B: $100-%s$; D: $\dfrac{%.1f}{16.0}\times100$.' % (f9(50), f9(50), C(r9), fx(r9), f9(50)), **F(g)))
assert abs(f9(50) - 9.0) < 1e-9 and abs(f9(100) - 16) < 1e-9

# ---- graph MC10 中：向下彎曲線
f10 = lambda t: 50 + 0.28 * t - 0.0008 * t * t
r10 = lin(f10(50), 50, 70)
g = G(0, 100, 20, 46, 70, 4, TH, ROHM, u=1.0, minor=4, ybreak=True).curve(f10, 0, 100).line([(0, 50), (100, 70)], 'dashed,line width=0.6pt')
Q.append(mco(2,
    r'圖示一個電阻溫度計的電阻 $R$ 隨真實溫度 $\theta$ 改變的曲線（實線）。虛線連接冰點及汽點兩點。這溫度計以這兩點按線性比例刻度。當真實溫度為 50 °C 時，它的讀數是多少？',
    r'The graph shows how the resistance $R$ of a resistance thermometer varies with the actual temperature $\theta$ (solid curve). The dashed line joins the ice-point and steam-point values. The thermometer is graduated by linear proportion using these two points. What is its reading when the actual temperature is 50 °C?',
    [C(r10), C(50), C(f10(50)), C(f10(50) / 70 * 100)], 'A', C(r10),
    r'由曲線讀得 $R=%.0f$ $\Omega$，讀數 $=\dfrac{%.0f-50}{70-50}\times100=%s$，偏高。B：以為讀數準確；C：把電阻值當作溫度；D：$\dfrac{%.0f}{70}\times100$。' % (f10(50), f10(50), C(r10), f10(50)),
    r'From the curve, $R=%.0f$ $\Omega$, so reading $=\dfrac{%.0f-50}{70-50}\times100=%s$, which is too high. B: assumes it is accurate; C: takes the resistance value as the temperature; D: $\dfrac{%.0f}{70}\times100$.' % (f10(50), f10(50), C(r10), f10(50)), **F(g)))
assert abs(f10(50) - 62) < 1e-9 and abs(f10(100) - 70) < 1e-9


# ---- graph MC11 中：B 讀數對 A 讀數曲線
def mkAB(L, f, lab=True):
    xl = r'A 的讀數 / °C' if L == 'zh' else r'reading of A / °C'
    yl = r'B 的讀數 / °C' if L == 'zh' else r'reading of B / °C'
    g = G(0, 100, 20, 0, 100, 20, xl, yl, u=1.0, minor=4).curve(f, 0, 100).line([(0, 0), (100, 100)], 'dashed,line width=0.6pt')
    return g


f11 = lambda a: a - 0.002 * a * (100 - a)
Q.append(mco(2,
    r'溫度計 A 和 B 都以冰點及汽點定標。把兩者一同放在不同溫度的水中，B 的讀數對 A 的讀數的線圖如圖中實線所示（虛線為「B 的讀數 = A 的讀數」）。當 A 讀 50 °C 時，B 的讀數是多少？',
    r'Thermometers A and B are both calibrated at the ice point and the steam point. They are placed together in water at different temperatures. The graph of the reading of B against the reading of A is shown as the solid curve (the dashed line represents "reading of B = reading of A"). When A reads 50 °C, what is the reading of B?',
    [C(50, 0), C(55, 0), C(40, 0), C(f11(50), 0)], 'D', C(f11(50), 0),
    r'由 A = 50 °C 向上至曲線，再橫讀得 B = 45 °C。A：讀了虛線；B：把偏差方向弄反；C：讀錯格（每小格 5 °C）。',
    r'Going up from A = 50 °C to the curve and across gives B = 45 °C. A: reads the dashed line; B: reverses the deviation; C: misreads the grid (5 °C per small square).', **F2(lambda L: mkAB(L, f11))))
assert abs(f11(50) - 45) < 1e-9

# ---- graph MC12 中：判斷題，熱敏電阻曲線（讀圖比較變化、找區間、反比判斷）
fR12 = lambda t: 0.4 + 7.6 * math.exp(-t / 22.0)
g = G(0, 100, 20, 0, 8, 2, TH, RKOHM, u=1.0, minor=4).curve(fR12, 0, 100)
R0_, R20_, R40_, R60_, R80_ = [fR12(t) for t in (0, 20, 40, 60, 80)]
d1_, d2_ = R0_ - R20_, R60_ - R80_
assert d1_ > d2_ and R40_ < 2.0 < R20_
Q.append(mco(2,
    r'圖示一個熱敏電阻的電阻 $R$ 隨溫度 $\theta$ 改變的曲線。以下哪些陳述正確？\par (1) 溫度由 0 °C 升至 20 °C 時 $R$ 的減少，比由 60 °C 升至 80 °C 時 $R$ 的減少大。\par (2) 當 $R=2.0$ k$\Omega$ 時，溫度介乎 20 °C 與 40 °C 之間。\par (3) $R$ 與 $\theta$ 成反比。',
    r'The graph shows how the resistance $R$ of a thermistor varies with temperature $\theta$. Which of the following statements are correct?\par (1) The decrease in $R$ when the temperature rises from 0 °C to 20 °C is greater than that when it rises from 60 °C to 80 °C.\par (2) When $R=2.0$ k$\Omega$, the temperature is between 20 °C and 40 °C.\par (3) $R$ is inversely proportional to $\theta$.',
    [st('1'), st('12'), st('23'), st('123')], 'B', st('12'),
    r'(1)：由圖，0 °C 至 20 °C 時 $R$ 約由 %s k$\Omega$ 降至 %s k$\Omega$（減少約 %s k$\Omega$），60 °C 至 80 °C 時只減少約 %s k$\Omega$，正確。(2)：20 °C 時 $R\approx%s$ k$\Omega$，40 °C 時 $R\approx%s$ k$\Omega$，2.0 k$\Omega$ 在兩者之間，正確。(3)：若 $R\propto\dfrac{1}{\theta}$，0 °C 時 $R$ 應趨向無限大，但圖中 0 °C 時 $R=%s$ k$\Omega$，所以兩者不成反比，錯誤。' % (sf(R0_, 2), sf(R20_, 2), sf(d1_, 2), sf(d2_, 1), sf(R20_, 2), sf(R40_, 2), sf(R0_, 2)),
    r'(1): from the graph, $R$ falls from about %s k$\Omega$ to %s k$\Omega$ between 0 °C and 20 °C (a decrease of about %s k$\Omega$), but only by about %s k$\Omega$ between 60 °C and 80 °C: correct. (2): $R\approx%s$ k$\Omega$ at 20 °C and $R\approx%s$ k$\Omega$ at 40 °C, so 2.0 k$\Omega$ lies in between: correct. (3): if $R\propto\dfrac{1}{\theta}$, $R$ would tend to infinity at 0 °C, but the graph gives $R=%s$ k$\Omega$ at 0 °C, so they are not inversely proportional: wrong.' % (sf(R0_, 2), sf(R20_, 2), sf(d1_, 2), sf(d2_, 1), sf(R20_, 2), sf(R40_, 2), sf(R0_, 2)), **F(g)))

# ---- graph MC13 中：只有 20–80 °C 的直線，外推 L0
g = G(20, 80, 10, 4, 16, 2, TH, LCM, u=1.0, minor=5, xbreak=True, ybreak=True).line([(20, 6.0), (80, 15.0)])
Q.append(mco(2,
    r'圖只畫出某液柱溫度計在 20 °C 至 80 °C 之間的 $L$–$\theta$ 線圖。注意兩條軸都不是由零開始。若關係保持線性，$L_0$ 是多少？',
    r'The graph shows the $L$–$\theta$ graph of a liquid-in-glass thermometer between 20 °C and 80 °C only. Note that neither axis starts from zero. If the relation remains linear, what is $L_0$?',
    ['6.0 cm', '4.0 cm', '3.0 cm', '0 cm'], 'C', '3.0 cm',
    r'斜率 $=\dfrac{15.0-6.0}{80-20}=0.15$ cm °C$^{-1}$，$L_0=6.0-0.15\times20=3.0$ cm。A：把橫軸起點 20 °C 的讀數當作 $L_0$；B：把縱軸起點當作 $L_0$；D：誤把截距當作零。',
    r'Slope $=\dfrac{15.0-6.0}{80-20}=0.15$ cm °C$^{-1}$, $L_0=6.0-0.15\times20=3.0$ cm. A: takes the value at the start of the horizontal axis (20 °C) as $L_0$; B: takes the start of the vertical axis as $L_0$; D: wrongly takes the intercept as zero.', **F(g)))

# ---- graph MC14 中：兩線，由 P 的長度求 Q 的長度
g = G(0, 100, 20, 0, 24, 4, TH, LCM, u=1.0, minor=4).line([(0, 2), (100, 12)]).line([(0, 4), (100, 24)])
g.lab(100, 12, 'P', 'west').lab(100, 24, 'Q', 'west')
Q.append(mco(2,
    r'圖示兩支液柱溫度計 P 和 Q 的 $L$–$\theta$ 線圖。把兩者放進同一杯水中，P 的液柱長 7.0 cm。Q 的液柱長多少？',
    r'The graph shows the $L$–$\theta$ graphs of two liquid-in-glass thermometers P and Q. Both are put into the same beaker of water and the column of P is 7.0 cm long. How long is the column of Q?',
    ['9.0 cm', '14.0 cm', '17.0 cm', '7.0 cm'], 'B', '14.0 cm',
    r'P：$L=7.0$ cm 對應 50 °C；Q 在 50 °C 時 $L=4+0.20\times50=14.0$ cm。A：只加上兩者 $L_0$ 之差；C：$7.0+10$；D：以為長度相同。',
    r'P: $L=7.0$ cm corresponds to 50 °C; for Q at 50 °C, $L=4+0.20\times50=14.0$ cm. A: only adds the difference in $L_0$; C: $7.0+10$; D: assumes equal lengths.', **F(g)))

# ---- graph MC15 中：找異常數據點
pts = [(0, 3.0), (20, 5.4), (40, 7.8), (60, 9.0), (80, 12.6), (100, 15.0)]
g = G(0, 100, 20, 0, 16, 4, TH, LCM, u=1.0, minor=4).line([(0, 3.0), (100, 15.0)]).dots(pts)
Q.append(mco(2,
    r'一名學生量度液柱長度 $L$ 及溫度 $\theta$，把數據畫在圖上（×），並畫出最佳擬合直線。哪一個溫度的數據點最可能是異常的？',
    r'A student measures the column length $L$ and temperature $\theta$, plots the data (×) and draws the best-fit straight line. The data point at which temperature is most likely to be anomalous?',
    [C(20, 0), C(40, 0), C(60, 0), C(80, 0)], 'C', C(60, 0),
    r'直線在 60 °C 時 $L=3.0+0.12\times60=10.2$ cm，但數據點只有 9.0 cm，明顯偏離直線；其他點都在直線上。',
    r'The line gives $L=3.0+0.12\times60=10.2$ cm at 60 °C, but the data point is only 9.0 cm, clearly off the line; the other points lie on the line.', **F(g)))

# ---- graph MC16 中：熱電偶曲線外推
f16 = lambda t: 0.045 * t + 5e-5 * t * t
r16 = f16(300) / f16(100) * 100
g = G(0, 300, 50, 0, 20, 4, TH, EMV, u=0.9, minor=5).curve(f16, 0, 300)
Q.append(mco(2,
    r'圖示一個熱電偶（冷接點保持在 0 °C）的電動勢 $\varepsilon$ 隨熱接點溫度 $\theta$ 改變的曲線。若只用 0 °C 及 100 °C 的電動勢按線性比例刻度，熱接點在 300 °C 時熱電偶溫度計的讀數是多少？',
    r'The graph shows how the e.m.f. $\varepsilon$ of a thermocouple (cold junction kept at 0 °C) varies with the temperature $\theta$ of the hot junction. If it is graduated by linear proportion using only the e.m.f.s at 0 °C and 100 °C, what is the reading of the thermocouple thermometer when the hot junction is at 300 °C?',
    [C(r16, 0), C(300, 0), C(240, 0), C(f16(300) / 20 * 300, 0)], 'A', C(r16, 0),
    r'由圖：$\varepsilon_{100}=%.1f$ mV，$\varepsilon_{300}=%.1f$ mV；讀數 $=\dfrac{%.1f}{%.1f}\times100=%s$。B：以為外推準確；C：把偏差方向弄反；D：$\dfrac{%.1f}{20}\times300$，用了縱軸最大值。' % (f16(100), f16(300), f16(300), f16(100), C(r16, 0), f16(300)),
    r'From the graph: $\varepsilon_{100}=%.1f$ mV, $\varepsilon_{300}=%.1f$ mV; reading $=\dfrac{%.1f}{%.1f}\times100=%s$. B: assumes the extrapolation is accurate; C: reverses the error; D: $\dfrac{%.1f}{20}\times300$, using the top of the vertical axis.' % (f16(100), f16(300), f16(300), f16(100), C(r16, 0), f16(300)), **F(g)))
assert abs(f16(100) - 5) < 1e-9 and abs(f16(300) - 18) < 1e-9

# ---- graph MC17 中：外推求 R100
g = G(0, 60, 10, 95, 125, 5, TH, ROHM, u=1.0, minor=5, ybreak=True).line([(0, 100), (60, 124)])
Q.append(mco(2,
    r'圖只畫出某電阻溫度計在 0 °C 至 60 °C 之間的 $R$–$\theta$ 線圖。若關係保持線性，$R_{100}$ 是多少？',
    r'The graph shows the $R$–$\theta$ graph of a resistance thermometer between 0 °C and 60 °C only. If the relation remains linear, what is $R_{100}$?',
    [r'124 $\Omega$', r'125 $\Omega$', r'207 $\Omega$', r'140 $\Omega$'], 'D', r'140 $\Omega$',
    r'斜率 $=\dfrac{124-100}{60}=0.40$ $\Omega$ °C$^{-1}$，$R_{100}=100+0.40\times100=140$ $\Omega$。A：只讀了圖上最後一點；B：讀了縱軸最大值；C：$124\times\dfrac{100}{60}$，以為 $R$ 與 $\theta$ 成正比。',
    r'Slope $=\dfrac{124-100}{60}=0.40$ $\Omega$ °C$^{-1}$, $R_{100}=100+0.40\times100=140$ $\Omega$. A: reads only the last point on the graph; B: reads the top of the vertical axis; C: $124\times\dfrac{100}{60}$, assuming $R$ is proportional to $\theta$.', **F(g)))

# ---- graph MC18 中：L 是 L0 的兩倍
g = G(0, 100, 20, 0, 20, 4, TH, LCM, u=1.0, minor=4).line([(0, 4.0), (100, 20.0)])
Q.append(mco(2,
    r'圖示一支液柱溫度計的 $L$–$\theta$ 線圖。在甚麼溫度時，液柱長度是冰點時的兩倍？',
    r'The graph shows the $L$–$\theta$ graph of a liquid-in-glass thermometer. At what temperature is the column length twice its length at the ice point?',
    [C(50, 0), C(25, 0), C(40, 0), C(200, 0)], 'B', C(25, 0),
    r'$L_0=4.0$ cm，所以 $L=8.0$ cm，由圖讀得 25 °C（$\dfrac{8.0-4.0}{20.0-4.0}\times100=25$ °C）。A：以為溫度加倍；C：$\dfrac{8.0}{20.0}\times100$；D：把 $\theta$ 也加倍成「兩倍的 100 °C」。',
    r'$L_0=4.0$ cm, so $L=8.0$ cm, which reads 25 °C on the graph ($\dfrac{8.0-4.0}{20.0-4.0}\times100=25$ °C). A: assumes the temperature doubles; C: $\dfrac{8.0}{20.0}\times100$; D: doubles 100 °C.', **F(g)))

# ---- graph MC19 中：學生忘記減截距
g = G(0, 100, 20, 0, 16, 4, TH, LCM, u=1.0, minor=4).line([(0, 5.0), (100, 15.0)])
Q.append(mco(2,
    r'圖示一支液柱溫度計的 $L$–$\theta$ 線圖。一名學生用 $\theta=\dfrac{L}{L_{100}}\times100\ \text{°C}$ 計算 $L=9.0$ cm 時的溫度。他的答案比正確答案大多少？',
    r'The graph shows the $L$–$\theta$ graph of a liquid-in-glass thermometer. A student uses $\theta=\dfrac{L}{L_{100}}\times100\ \text{°C}$ to calculate the temperature when $L=9.0$ cm. By how much is his answer larger than the correct answer?',
    [C(20, 0), C(40, 0), C(60, 0), C(10, 0)], 'A', C(20, 0),
    r'學生：$\dfrac{9.0}{15.0}\times100=60$ °C；正確：$\dfrac{9.0-5.0}{15.0-5.0}\times100=40$ °C（亦可由圖直接讀出）。相差 20 °C。B：正確答案本身；C：學生的答案；D：$60\div6$ 之類的錯誤。',
    r'Student: $\dfrac{9.0}{15.0}\times100=60$ °C; correct: $\dfrac{9.0-5.0}{15.0-5.0}\times100=40$ °C (which can also be read from the graph). Difference 20 °C. B: the correct answer itself; C: the student\'s answer; D: an arithmetic slip.', **F(g)))
Q[-1]['why_en'] = Q[-1]['why_en'].replace("the student\\'s answer", "the answer of the student").replace("D: an arithmetic slip.", "D: half of the difference.")
Q[-1]['why_zh'] = Q[-1]['why_zh'].replace('D：$60\\div6$ 之類的錯誤。', 'D：只取了差的一半。')

# ---- graph MC20 中：兩線交點
g = G(0, 100, 20, 0, 20, 4, TH, LCM, u=1.0, minor=4).line([(0, 2), (100, 18)]).line([(0, 6), (100, 14)])
g.lab(100, 18, 'X', 'west').lab(100, 14, 'Y', 'west')
Q.append(mco(2,
    r'圖示兩支液柱溫度計 X 和 Y 的 $L$–$\theta$ 線圖。在甚麼溫度時，兩支溫度計的液柱長度相同？',
    r'The graph shows the $L$–$\theta$ graphs of two liquid-in-glass thermometers X and Y. At what temperature are the column lengths of the two thermometers equal?',
    [C(25, 0), C(50, 0), C(10, 0), C(75, 0)], 'B', C(50, 0),
    r'兩直線相交於 50 °C（$2+0.16\theta=6+0.08\theta$，$\theta=50$ °C），此時 $L=10$ cm。C：把交點的 $L$ 值當作溫度；A、D：讀錯格。',
    r'The lines cross at 50 °C ($2+0.16\theta=6+0.08\theta$, $\theta=50$ °C), where $L=10$ cm. C: takes the $L$ value at the crossing as the temperature; A, D: misread the grid.', **F(g)))

# ---- graph MC21 難：讀數 50 °C 時的真實溫度
f21 = lambda t: 2.0 + 0.06 * t + 0.0004 * t * t
Lm = (f21(0) + f21(100)) / 2
t21 = (-0.06 + math.sqrt(0.06 ** 2 + 4 * 0.0004 * (Lm - 2.0))) / (2 * 0.0004)
g = G(0, 100, 20, 0, 12, 2, TH, LCM, u=1.0, minor=4).curve(f21, 0, 100)
Q.append(mco(3,
    r'圖示一支液體溫度計的液柱長度 $L$ 隨真實溫度 $\theta$ 改變的曲線。這溫度計以冰點及汽點按線性比例刻度。當它讀 50 °C 時，真實溫度最接近多少？',
    r'The graph shows how the column length $L$ of a liquid thermometer varies with the actual temperature $\theta$. The thermometer is graduated by linear proportion using the ice point and the steam point. When it reads 50 °C, what is the actual temperature closest to?',
    [C(40, 0), C(50, 0), C(45, 0), C(60, 0)], 'D', C(60, 0),
    r'讀 50 °C 即 $L=\dfrac{%.1f+%.1f}{2}=%.1f$ cm。由 $L=%.1f$ cm 橫畫至曲線，向下讀得約 60 °C（計算值 %s）。A：把偏差方向弄反；B：以為讀數準確；C：讀錯格。' % (f21(0), f21(100), Lm, Lm, C(t21)),
    r'A reading of 50 °C means $L=\dfrac{%.1f+%.1f}{2}=%.1f$ cm. Drawing across from $L=%.1f$ cm to the curve and down gives about 60 °C (calculated %s). A: reverses the error; B: assumes the reading is accurate; C: misreads the grid.' % (f21(0), f21(100), Lm, Lm, C(t21)), **F(g)))
assert abs(t21 - 60) < 1


# ---- graph MC22 難：X 刻度讀數線，與攝氏數值相同的溫度
def mk22(L):
    yl = r'X 刻度讀數 / X' if L == 'zh' else r'reading on X scale / X'
    return G(0, 100, 20, -40, 140, 20, TH, yl, u=0.8, minor=4).line([(0, -20), (100, 130)])


Q.append(mco(3,
    r'一支溫度計刻有均勻的 X 刻度。圖示它的 X 刻度讀數與溫度 $\theta$ 的關係。在甚麼溫度時，X 刻度的讀數與攝氏溫度的數值相同？',
    r'A thermometer has a uniform X scale. The graph shows the relation between its reading on the X scale and the temperature $\theta$. At what temperature is the reading on the X scale numerically equal to the Celsius temperature?',
    [C(-20, 0), C(13.3), C(40, 0), C(-40, 0)], 'C', C(40, 0),
    r'由圖，$X=-20+1.5\theta$。令 $X=\theta$：$0.5\theta=20$，$\theta=40$ °C（此時兩者都是 40）。A：把截距當作答案；B：$20\div1.5$；D：符號錯誤，$-20\div0.5$。',
    r'From the graph, $X=-20+1.5\theta$. Setting $X=\theta$: $0.5\theta=20$, $\theta=40$ °C (both then equal 40). A: takes the intercept as the answer; B: $20\div1.5$; D: sign error, $-20\div0.5$.', **F2(mk22)))

# ---- graph MC23 難：哪一溫度誤差最大
g = G(0, 100, 20, 46, 70, 4, TH, ROHM, u=1.0, minor=4, ybreak=True).curve(f10, 0, 100).line([(0, 50), (100, 70)], 'dashed,line width=0.6pt')
err23 = {t: lin(f10(t), 50, 70) - t for t in (25, 50, 75)}
Q.append(mco(3,
    r'圖示一個電阻溫度計的 $R$–$\theta$ 曲線（實線）及連接兩固定點的直線（虛線）。這溫度計以冰點及汽點按線性比例刻度。在以下哪一個真實溫度，它的讀數誤差最大？',
    r'The graph shows the $R$–$\theta$ curve of a resistance thermometer (solid) and the straight line joining the two fixed points (dashed). The thermometer is graduated by linear proportion using the ice point and the steam point. At which of the following actual temperatures is the error in its reading greatest?',
    [C(25, 0), C(50, 0), C(75, 0), ('三者誤差相同', 'The errors are the same at all three.')], 'B', C(50, 0),
    r'讀數誤差與曲線和虛線之間的鉛垂距離成正比。兩線在 50 °C 相距最遠（相差 2 $\Omega$，即讀數高 %s °C）；25 °C 及 75 °C 時只相差 1.5 $\Omega$（讀數高 %s °C）。' % (fx(err23[50]), fx(err23[25])),
    r'The error in the reading is proportional to the vertical gap between the curve and the dashed line. The gap is largest at 50 °C (2 $\Omega$, reading %s °C too high); at 25 °C and 75 °C the gap is only 1.5 $\Omega$ (reading %s °C too high).' % (fx(err23[50]), fx(err23[25])), **F(g)))
assert abs(err23[25] - err23[75]) < 1e-9 and abs(f10(25) - (50 + 5 + 1.5)) < 1e-9

# ---- graph MC24 難：兩軸都不由零開始，求 R100 − R0
g = G(20, 80, 10, 12, 18, 1, TH, ROHM, u=0.9, minor=5, xbreak=True, ybreak=True).line([(20, 12.4), (80, 17.2)])
Q.append(mco(3,
    r'圖只畫出某電阻溫度計在 20 °C 至 80 °C 之間的 $R$–$\theta$ 直線。兩條軸都不由零開始。若關係保持線性，$R_{100}-R_0$ 是多少？',
    r'The graph shows the straight $R$–$\theta$ line of a resistance thermometer between 20 °C and 80 °C only. Neither axis starts from zero. If the relation remains linear, what is $R_{100}-R_0$?',
    [r'4.8 $\Omega$', r'8.0 $\Omega$', r'6.0 $\Omega$', r'18.8 $\Omega$'], 'B', r'8.0 $\Omega$',
    r'斜率 $=\dfrac{17.2-12.4}{80-20}=0.080$ $\Omega$ °C$^{-1}$，所以 100 °C 的溫度差對應 $0.080\times100=8.0$ $\Omega$。A：只取了圖中兩端的差（60 °C 的變化）；C：縱軸由 12 至 18 的範圍；D：$R_{100}$ 本身。',
    r'Slope $=\dfrac{17.2-12.4}{80-20}=0.080$ $\Omega$ °C$^{-1}$, so 100 °C corresponds to $0.080\times100=8.0$ $\Omega$. A: only the change over the graph (60 °C); C: the range of the vertical axis, 12 to 18; D: $R_{100}$ itself.', **F(g)))

# ---- graph MC25 難：由 B 的讀數反求 A 的讀數
k25 = 5 / (25 * 75)
f25 = lambda a: a + k25 * a * (100 - a)
Q.append(mco(3,
    r'溫度計 A 和 B 都以冰點及汽點定標。圖中實線為 B 的讀數對 A 的讀數的線圖，虛線為「B 的讀數 = A 的讀數」。當 B 讀 30 °C 時，A 的讀數是多少？',
    r'Thermometers A and B are both calibrated at the ice point and the steam point. The solid curve shows the reading of B against the reading of A, and the dashed line represents "reading of B = reading of A". When B reads 30 °C, what is the reading of A?',
    [C(30, 0), C(35, 0), C(f25(30), 1), C(25, 0)], 'D', C(25, 0),
    r'由縱軸 30 °C 橫畫至曲線，再向下讀得 A = 25 °C。A：讀了虛線；B：把偏差方向弄反（加 5 °C）；C：由 A = 30 °C 讀 B 的值，把兩軸倒轉。',
    r'Drawing across from 30 °C on the vertical axis to the curve and then down gives A = 25 °C. A: reads the dashed line; B: reverses the deviation (adds 5 °C); C: reads B at A = 30 °C, interchanging the axes.', **F2(lambda L: mkAB(L, f25))))
assert abs(f25(25) - 30) < 1e-9

# ---------------- graph SQ ----------------
# GS1 易
g = G(0, 100, 20, 0, 20, 5, TH, LCM, u=1.0, minor=5).line([(0, 1.0), (100, 16.0)])
Q.append(sq(1,
    r'圖示一支液柱溫度計的液柱長度 $L$ 與溫度 $\theta$ 的關係線圖。',
    r'The graph shows the relation between the column length $L$ of a liquid-in-glass thermometer and the temperature $\theta$.',
    [P(1, 1, r'由線圖寫出 $L_0$ 和 $L_{100}$。', r'Write down $L_0$ and $L_{100}$ from the graph.',
       r'$L_0=1.0$ cm，$L_{100}=16.0$ cm（1A）', r'$L_0=1.0$ cm, $L_{100}=16.0$ cm (1A)', '1A'),
     P(1, 1, r'由線圖讀出 $L=10.0$ cm 時的溫度。', r'Read from the graph the temperature when $L=10.0$ cm.',
       r'60 °C（1A）', r'60 °C (1A)', '1A'),
     P(2, 2, r'用計算驗證你在 (b) 的答案。', r'Verify your answer to (b) by calculation.',
       r'$\theta=\dfrac{10.0-1.0}{16.0-1.0}\times100$（1M）$=60$ °C（1A）', r'$\theta=\dfrac{10.0-1.0}{16.0-1.0}\times100$ (1M) $=60$ °C (1A)', '1M+1A')], **F(g)))

# GS2 易
g = G(0, 100, 20, 8, 16, 2, TH, ROHM, u=1.0, minor=4, ybreak=True).line([(0, 10.0), (100, 14.0)])
Q.append(sq(1,
    r'圖示一個鉑電阻溫度計的電阻 $R$ 與溫度 $\theta$ 的關係線圖。注意縱軸不由零開始。',
    r'The graph shows the relation between the resistance $R$ of a platinum resistance thermometer and the temperature $\theta$. Note that the vertical axis does not start from zero.',
    [P(1, 1, r'寫出溫度計在冰點的電阻。', r'Write down the resistance of the thermometer at the ice point.',
       r'10.0 $\Omega$（1A）', r'10.0 $\Omega$ (1A)', '1A'),
     P(2, 2, r'溫度每上升 1 °C，電阻增加多少？', r'By how much does the resistance increase for each 1 °C rise in temperature?',
       r'$\dfrac{14.0-10.0}{100}$（1M）$=0.040$ $\Omega$（1A）', r'$\dfrac{14.0-10.0}{100}$ (1M) $=0.040$ $\Omega$ (1A)', '1M+1A'),
     P(1, 1, r'由線圖讀出 75 °C 時的電阻。', r'Read from the graph the resistance at 75 °C.',
       r'13.0 $\Omega$（1A）', r'13.0 $\Omega$ (1A)', '1A')], **F(g)))

# GS3 易：異常數據
pts = [(10, 5.0), (30, 7.0), (50, 10.6), (70, 11.0), (90, 13.0)]
g = G(0, 100, 20, 0, 16, 4, TH, LCM, u=1.0, minor=4).line([(0, 4.0), (100, 14.0)]).dots(pts)
Q.append(sq(1,
    r'一名學生把一支未刻度的液柱溫度計與一支標準溫度計一同放在不同溫度的水中，量度液柱長度 $L$，把數據畫在圖上（×），並畫出最佳擬合直線。',
    r'A student places an unmarked liquid-in-glass thermometer together with a standard thermometer in water at different temperatures, measures the column length $L$, plots the data (×) on the graph and draws the best-fit straight line.',
    [P(1, 1, r'哪一個溫度的數據點是異常的？', r'The data point at which temperature is anomalous?',
       r'50 °C（1A）', r'50 °C (1A)', '1A'),
     P(1, 2, r'提出一個可能導致這個異常數據的原因。', r'Suggest one possible cause of this anomalous data point.',
       r'例如：讀數時液柱仍在上升／未到達熱平衡；水未攪拌均勻；讀數時有視差（任何一項）（1）', r'e.g. the column was still rising / thermal equilibrium not reached; the water was not stirred; parallax error in reading (any one) (1)', '1'),
     P(2, 2, r'由直線求 $L_0$ 和 $L_{100}$。', r'Find $L_0$ and $L_{100}$ from the line.',
       r'$L_0=4.0$ cm（1A）；$L_{100}=14.0$ cm（1A）', r'$L_0=4.0$ cm (1A); $L_{100}=14.0$ cm (1A)', '1A+1A')], **F(g)))

# GS4 易：兩條線
g = G(0, 100, 20, 0, 20, 4, TH, LCM, u=1.0, minor=4).line([(0, 3), (100, 13)]).line([(0, 2), (100, 20)])
g.lab(100, 13, 'P', 'west').lab(100, 20, 'Q', 'west')
LP30, LQ30 = 3 + 0.10 * 30, 2 + 0.18 * 30
Q.append(sq(1,
    r'圖示兩支液柱溫度計 P 和 Q 的 $L$–$\theta$ 線圖。',
    r'The graph shows the $L$–$\theta$ graphs of two liquid-in-glass thermometers P and Q.',
    [P(2, 2, r'哪一支溫度計較靈敏？解釋你的答案。', r'Which thermometer is more sensitive? Explain your answer.',
       r'Q（1）；Q 的線較陡，每 1 °C 的液柱長度改變較大（0.18 cm，P 只有 0.10 cm）（1）。', r'Q (1); the line of Q is steeper, so its column length changes more per 1 °C (0.18 cm, compared with 0.10 cm for P) (1).', '1+1'),
     P(2, 2, r'兩支溫度計放在 30 °C 的水中。求兩者液柱長度之差。', r'Both thermometers are placed in water at 30 °C. Find the difference between their column lengths.',
       r'$L_P=3+0.10\times30=%.1f$ cm，$L_Q=2+0.18\times30=%.1f$ cm（1M）；差 $=%.1f$ cm（1A）' % (LP30, LQ30, LQ30 - LP30),
       r'$L_P=3+0.10\times30=%.1f$ cm, $L_Q=2+0.18\times30=%.1f$ cm (1M); difference $=%.1f$ cm (1A)' % (LP30, LQ30, LQ30 - LP30), '1M+1A')], **F(g)))

# GS5 中：向上彎曲線
f5 = lambda t: 4.0 + 0.06 * t + 0.0006 * t * t
r5 = lin(f5(50), 4.0, 16.0)
t5 = (-0.06 + math.sqrt(0.06 ** 2 + 4 * 0.0006 * 6.0)) / (2 * 0.0006)
g = G(0, 100, 20, 0, 16, 2, TH, LCM, u=0.8, minor=4).curve(f5, 0, 100).line([(0, 4.0), (100, 16.0)], 'dashed,line width=0.6pt')
Q.append(sq(2,
    r'圖示一支液體溫度計的液柱長度 $L$ 隨真實溫度 $\theta$ 改變的曲線（實線），虛線連接冰點及汽點兩點。這支溫度計以冰點及汽點按線性比例刻度。',
    r'The graph shows how the column length $L$ of a liquid thermometer varies with the actual temperature $\theta$ (solid curve). The dashed line joins the ice-point and steam-point values. The thermometer is graduated by linear proportion using the ice point and the steam point.',
    [P(1, 1, r'寫出 $L_0$ 和 $L_{100}$。', r'Write down $L_0$ and $L_{100}$.',
       r'$L_0=4.0$ cm，$L_{100}=16.0$ cm（1A）', r'$L_0=4.0$ cm, $L_{100}=16.0$ cm (1A)', '1A'),
     P(2, 2, r'當真實溫度為 50 °C 時，溫度計的讀數是多少？', r'What is the reading of the thermometer when the actual temperature is 50 °C?',
       r'由圖 $L=%.1f$ cm；讀數 $=\dfrac{%.1f-4.0}{12.0}\times100$（1M）$=%s$（1A）' % (f5(50), f5(50), C(r5)),
       r'From the graph $L=%.1f$ cm; reading $=\dfrac{%.1f-4.0}{12.0}\times100$ (1M) $=%s$ (1A)' % (f5(50), f5(50), C(r5)), '1M+1A'),
     P(2, 2, r'當溫度計讀 50 °C 時，用線圖求真實溫度。', r'When the thermometer reads 50 °C, use the graph to find the actual temperature.',
       r'讀 50 °C 即 $L=10.0$ cm（1M）；由曲線讀得約 %s（接受 60–64 °C）（1A）' % C(t5, 0), r'A reading of 50 °C means $L=10.0$ cm (1M); from the curve, about %s (accept 60–64 °C) (1A)' % C(t5, 0), '1M+1A'),
     P(1, 2, r'用線圖解釋為何在 0 °C 與 100 °C 之間這溫度計的讀數偏低。', r'Use the graph to explain why the reading of this thermometer is low between 0 °C and 100 °C.',
       r'曲線在兩固定點之間位於虛線下面，同一溫度的 $L$ 比按比例的值小，所以讀數偏低（1）。', r'Between the fixed points the curve lies below the dashed line, so $L$ is smaller than the proportional value at the same temperature and the reading is low (1).', '1')], **F(g)))
assert abs(f5(50) - 8.5) < 1e-9 and abs(f5(100) - 16) < 1e-9

# GS6 中：熱敏電阻（每 20 °C 減半）
f6 = lambda t: 6.0 * 0.5 ** (t / 20)
r6 = lin(f6(40), 6.0, f6(100))
g = G(0, 100, 20, 0, 6, 1, TH, RKOHM, u=1.0, minor=4).curve(f6, 0, 100)
Q.append(sq(2,
    r'圖示一個熱敏電阻的電阻 $R$ 隨溫度 $\theta$ 改變的曲線。',
    r'The graph shows how the resistance $R$ of a thermistor varies with temperature $\theta$.',
    [P(1, 2, r'溫度每上升 20 °C，$R$ 怎樣改變？', r'How does $R$ change for every 20 °C rise in temperature?',
       r'減半（例如 6.0 → 3.0 → 1.5 k$\Omega$）（1）', r'It is halved (e.g. 6.0 → 3.0 → 1.5 k$\Omega$) (1)', '1'),
     P(2, 2, r'若以 0 °C 及 100 °C 的電阻按線性比例刻度，在真實溫度 40 °C 時讀數是多少？（$R_{100}$ 取 0.19 k$\Omega$。）', r'If it is graduated by linear proportion using the resistances at 0 °C and 100 °C, what is the reading at an actual temperature of 40 °C? (Take $R_{100}$ as 0.19 k$\Omega$.)',
       r'$R_{40}=1.5$ k$\Omega$；讀數 $=\dfrac{1.5-6.0}{0.19-6.0}\times100$（1M）$=%s$（1A）' % C(lin(1.5, 6.0, 0.19), 0),
       r'$R_{40}=1.5$ k$\Omega$; reading $=\dfrac{1.5-6.0}{0.19-6.0}\times100$ (1M) $=%s$ (1A)' % C(lin(1.5, 6.0, 0.19), 0), '1M+1A'),
     P(2, 3, r'解釋為何不應以線性比例為這熱敏電阻刻度，並建議應如何用它量度溫度。', r'Explain why this thermistor should not be graduated by linear proportion, and suggest how it should be used to measure temperature.',
       r'$R$ 與 $\theta$ 不成線性關係，比例法在中間溫度誤差很大（1）；應直接用這條定標曲線（或對照表），由量得的 $R$ 讀出溫度（1）。', r'$R$ is not linear with $\theta$, so proportional graduation gives large errors in between (1); the calibration curve (or a table) should be used to read the temperature from the measured $R$ (1).', '1+1')], **F(g)))

# GS7 中：假原點直線
pts = [(30, 8.0), (40, 9.0), (50, 10.0), (60, 11.0), (70, 12.0)]
g = G(30, 70, 10, 7, 13, 1, TH, LCM, u=1.0, minor=5, xbreak=True, ybreak=True).line([(30, 8.0), (70, 12.0)]).dots(pts)
Q.append(sq(2,
    r'一名學生只在 30 °C 至 70 °C 之間量度一支液柱溫度計的液柱長度 $L$，結果畫成右圖。兩條軸都不由零開始。假設 $L$ 隨溫度線性改變。',
    r'A student measures the column length $L$ of a liquid-in-glass thermometer only between 30 °C and 70 °C and plots the results as shown. Neither axis starts from zero. Assume $L$ varies linearly with temperature.',
    [P(2, 2, r'求直線的斜率。', r'Find the slope of the line.',
       r'$\dfrac{12.0-8.0}{70-30}$（1M）$=0.10$ cm °C$^{-1}$（1A）', r'$\dfrac{12.0-8.0}{70-30}$ (1M) $=0.10$ cm °C$^{-1}$ (1A)', '1M+1A'),
     P(2, 2, r'求 $L_0$。', r'Find $L_0$.',
       r'$L_0=8.0-0.10\times30$（1M）$=5.0$ cm（1A）', r'$L_0=8.0-0.10\times30$ (1M) $=5.0$ cm (1A)', '1M+1A'),
     P(2, 2, r'當 $L=13.5$ cm 時，溫度是多少？', r'What is the temperature when $L=13.5$ cm?',
       r'$\theta=\dfrac{13.5-5.0}{0.10}$（1M）$=85$ °C（1A）', r'$\theta=\dfrac{13.5-5.0}{0.10}$ (1M) $=85$ °C (1A)', '1M+1A')], **F(g)))
Q[-1]['zh'] = Q[-1]['zh'].replace('右圖', '下圖')

# GS8 中：熱電偶曲線
f8 = lambda t: 0.035 * t + 5e-5 * t * t
g = G(0, 300, 50, 0, 16, 2, TH, EMV, u=0.9, minor=5).curve(f8, 0, 300)
Q.append(sq(2,
    r'圖示一個熱電偶（冷接點保持在 0 °C）的電動勢 $\varepsilon$ 隨熱接點的真實溫度 $\theta$ 改變的曲線。一名技術員只用 0 °C 及 100 °C 的電動勢，按線性比例把它刻度成溫度計。',
    r'The graph shows how the e.m.f. $\varepsilon$ of a thermocouple (cold junction kept at 0 °C) varies with the actual temperature $\theta$ of the hot junction. A technician graduates it as a thermometer by linear proportion using only the e.m.f.s at 0 °C and 100 °C.',
    [P(1, 1, r'由圖寫出 $\varepsilon_{100}$。', r'Write down $\varepsilon_{100}$ from the graph.',
       r'4.0 mV（1A）', r'4.0 mV (1A)', '1A'),
     P(2, 2, r'熱接點在 300 °C 時，熱電偶溫度計的讀數是多少？', r'What is the reading of the thermocouple thermometer when the hot junction is at 300 °C?',
       r'$\varepsilon_{300}=15.0$ mV；$\dfrac{15.0}{4.0}\times100$（1M）$=375$ °C（1A）', r'$\varepsilon_{300}=15.0$ mV; $\dfrac{15.0}{4.0}\times100$ (1M) $=375$ °C (1A)', '1M+1A'),
     P(2, 2, r'當熱電偶溫度計讀 225 °C 時，真實溫度是多少？', r'When the thermocouple thermometer reads 225 °C, what is the actual temperature?',
       r'$\varepsilon=2.25\times4.0=9.0$ mV（1M）；由曲線讀得 200 °C（1A）', r'$\varepsilon=2.25\times4.0=9.0$ mV (1M); from the curve, 200 °C (1A)', '1M+1A')], **F(g)))
assert abs(f8(100) - 4) < 1e-9 and abs(f8(300) - 15) < 1e-9 and abs(f8(200) - 9) < 1e-9

# GS9 中：橫軸為 K
g = G(273, 373, 20, 0, 20, 4, r'$T$ / K', LCM, u=1.0, minor=4, xbreak=True).line([(273, 3.0), (373, 18.0)])
Q.append(sq(2,
    r'圖示一支液柱溫度計的液柱長度 $L$ 與絕對溫度 $T$ 的關係線圖。',
    r'The graph shows the relation between the column length $L$ of a liquid-in-glass thermometer and the absolute temperature $T$.',
    [P(1, 1, r'寫出溫度計在冰點時的液柱長度。', r'Write down the column length of the thermometer at the ice point.',
       r'3.0 cm（冰點為 273 K）（1A）', r'3.0 cm (the ice point is 273 K) (1A)', '1A'),
     P(2, 2, r'當 $L=12.0$ cm 時，溫度是多少 °C？', r'What is the temperature in °C when $L=12.0$ cm?',
       r'$T=333$ K（1M）；$\theta=333-273=60$ °C（1A）', r'$T=333$ K (1M); $\theta=333-273=60$ °C (1A)', '1M+1A'),
     P(2, 2, r'一名學生說：「若把橫軸改為以 °C 為單位，直線的斜率會改變。」這說法是否正確？解釋你的答案。', r'A student says, "If the horizontal axis is changed to °C, the slope of the line will change." Is this correct? Explain your answer.',
       r'不正確（1）。1 K 的溫度差等於 1 °C 的溫度差，橫軸只是平移，斜率仍為 0.15 cm 每 K（每 °C）（1）。', r'Not correct (1). A temperature difference of 1 K equals 1 °C, so the axis is only shifted and the slope stays 0.15 cm per K (per °C) (1).', '1+1')], **F(g)))

# GS10 中：B 對 A 曲線作校正
f10b = lambda a: a - 0.004 * a * (100 - a)
a60 = (-0.6 + math.sqrt(0.36 + 4 * 0.004 * 60)) / (2 * 0.004)
Q.append(sq(2,
    r'溫度計 A 是一支定容氣體溫度計（作標準溫度計），溫度計 B 以冰點及汽點按線性比例刻度。把兩者一同放在不同溫度的水中，B 的讀數對 A 的讀數的線圖如圖中實線所示（虛線為「B 的讀數 = A 的讀數」）。',
    r'Thermometer A is a constant-volume gas thermometer (used as the standard). Thermometer B is graduated by linear proportion using the ice point and the steam point. They are placed together in water at different temperatures. The graph of the reading of B against the reading of A is shown as the solid curve (the dashed line represents "reading of B = reading of A").',
    [P(1, 1, r'當 A 讀 50 °C 時，B 的讀數是多少？', r'What is the reading of B when A reads 50 °C?',
       r'40 °C（1A）', r'40 °C (1A)', '1A'),
     P(2, 2, r'當 B 讀 60 °C 時，真實溫度約是多少？', r'When B reads 60 °C, what is the actual temperature approximately?',
       r'由縱軸 60 °C 橫畫至曲線再向下讀（1）；約 %s（接受 67–71 °C）（1A）' % C(a60, 0), r'Draw across from 60 °C on the vertical axis to the curve, then read down (1); about %s (accept 67–71 °C) (1A)' % C(a60, 0), '1+1A'),
     P(1, 1, r'在 0 °C 與 100 °C 之間，B 的讀數偏高還是偏低？', r'Between 0 °C and 100 °C, is the reading of B too high or too low?',
       r'偏低（1A）', r'Too low (1A)', '1A'),
     P(2, 3, r'建議如何仍可用 B 準確量度溫度。', r'Suggest how B can still be used to measure temperature accurately.',
       r'用這條線圖作校正曲線（1）：量得 B 的讀數後，由縱軸橫畫至曲線，再讀出橫軸對應的真實溫度（1）。', r'Use this graph as a correction (calibration) curve (1): for a measured reading of B, draw across from the vertical axis to the curve and read the actual temperature on the horizontal axis (1).', '1+1')],
    **F2(lambda L: mkAB(L, f10b))))
assert abs(f10b(50) - 40) < 1e-9

# GS11 中：定容氣體溫度計 p–θ 線
g = G(0, 100, 20, 76, 116, 8, TH, r'$p$ / kPa', u=1.0, minor=4, ybreak=True).line([(0, 82.0), (100, 112.0)])
Q.append(sq(2,
    r'圖示一個定容氣體溫度計內氣體的壓強 $p$ 與溫度 $\theta$ 的關係線圖。',
    r'The graph shows the relation between the pressure $p$ of the gas in a constant-volume gas thermometer and the temperature $\theta$.',
    [P(1, 1, r'寫出 $p_0$ 和 $p_{100}$。', r'Write down $p_0$ and $p_{100}$.',
       r'$p_0=82.0$ kPa，$p_{100}=112.0$ kPa（1A）', r'$p_0=82.0$ kPa, $p_{100}=112.0$ kPa (1A)', '1A'),
     P(1, 1, r'溫度每上升 1 °C，壓強增加多少？', r'By how much does the pressure increase for each 1 °C rise in temperature?',
       r'$\dfrac{112.0-82.0}{100}=0.30$ kPa（1A）', r'$\dfrac{112.0-82.0}{100}=0.30$ kPa (1A)', '1A'),
     P(2, 2, r'當 $p=97.0$ kPa 時，溫度是多少？', r'What is the temperature when $p=97.0$ kPa?',
       r'$\theta=\dfrac{97.0-82.0}{112.0-82.0}\times100$（1M）$=50$ °C（1A）', r'$\theta=\dfrac{97.0-82.0}{112.0-82.0}\times100$ (1M) $=50$ °C (1A)', '1M+1A')], **F(g)))

# GS12 中：較長的線圈
g = G(0, 100, 20, 18, 30, 2, TH, ROHM, u=1.0, minor=4, ybreak=True).line([(0, 20), (100, 28)])
Q.append(sq(2,
    r'圖示一卷金屬線的電阻 $R$ 與溫度 $\theta$ 的關係線圖。這卷金屬線以冰點及汽點按線性比例刻度成電阻溫度計。',
    r'The graph shows the relation between the resistance $R$ of a coil of metal wire and the temperature $\theta$. The coil is made into a resistance thermometer graduated by linear proportion using the ice point and the steam point.',
    [P(2, 2, r'當 $R=24.0$ $\Omega$ 時，溫度是多少？', r'What is the temperature when $R=24.0$ $\Omega$?',
       r'$\dfrac{24.0-20.0}{28.0-20.0}\times100$（1M）$=50$ °C（1A）', r'$\dfrac{24.0-20.0}{28.0-20.0}\times100$ (1M) $=50$ °C (1A)', '1M+1A'),
     P(1, 1, r'另一卷用同一種金屬線造成，但長度是這卷的兩倍。寫出它在冰點及汽點的電阻。', r'Another coil is made of the same wire but is twice as long. Write down its resistances at the ice point and the steam point.',
       r'40 $\Omega$ 及 56 $\Omega$（1A）', r'40 $\Omega$ and 56 $\Omega$ (1A)', '1A'),
     P(2, 2, r'較長的線圈作溫度計時，靈敏度及在 50 °C 時的讀數與原來的線圈比較有何不同？', r'When the longer coil is used as a thermometer, how do its sensitivity and its reading at 50 °C compare with those of the original coil?',
       r'每 1 °C 的電阻改變加倍（0.16 $\Omega$），較靈敏（1）；兩者的 $R$ 都隨溫度線性改變，在 50 °C 時讀數同樣是 50 °C（1）。', r'The change in resistance per 1 °C is doubled (0.16 $\Omega$), so it is more sensitive (1); $R$ of both varies linearly with temperature, so both read 50 °C at 50 °C (1).', '1+1')], **F(g)))

# GS13 難：向下彎曲線，誤差最大處
f13 = lambda t: 2.0 + 0.16 * t - 0.0004 * t * t
r13 = lin(f13(50), 2.0, 14.0)
t13 = (0.16 - math.sqrt(0.16 ** 2 - 4 * 0.0004 * 3.0)) / (2 * 0.0004)
g = G(0, 100, 20, 0, 16, 2, TH, LCM, u=0.8, minor=4).curve(f13, 0, 100).line([(0, 2.0), (100, 14.0)], 'dashed,line width=0.6pt')
Q.append(sq(3,
    r'圖示一支液體溫度計的液柱長度 $L$ 隨真實溫度 $\theta$ 改變的曲線（實線），虛線連接冰點及汽點兩點。這溫度計以冰點及汽點按線性比例刻度。',
    r'The graph shows how the column length $L$ of a liquid thermometer varies with the actual temperature $\theta$ (solid curve). The dashed line joins the ice-point and steam-point values. The thermometer is graduated by linear proportion using the ice point and the steam point.',
    [P(2, 2, r'求真實溫度為 50 °C 時溫度計的讀數。', r'Find the reading of the thermometer when the actual temperature is 50 °C.',
       r'由圖 $L=%.1f$ cm；讀數 $=\dfrac{%.1f-2.0}{14.0-2.0}\times100$（1M）$=%s$（1A）' % (f13(50), f13(50), C(r13)),
       r'From the graph $L=%.1f$ cm; reading $=\dfrac{%.1f-2.0}{14.0-2.0}\times100$ (1M) $=%s$ (1A)' % (f13(50), f13(50), C(r13)), '1M+1A'),
     P(2, 3, r'不用計算，由線圖判斷在 0 °C 至 100 °C 之間哪一個溫度的讀數誤差最大，並解釋。', r'Without calculation, use the graph to decide at which temperature between 0 °C and 100 °C the error in the reading is greatest. Explain.',
       r'約 50 °C（1）；讀數誤差取決於曲線與虛線之間的鉛垂距離，這距離在約 50 °C 時最大（1）。', r'About 50 °C (1); the error depends on the vertical gap between the curve and the dashed line, which is greatest at about 50 °C (1).', '1+1'),
     P(3, 3, r'當溫度計讀 25 °C 時，用線圖求真實溫度。', r'When the thermometer reads 25 °C, use the graph to find the actual temperature.',
       r'讀 25 °C 即 $L=2.0+0.25\times12.0$（1M）$=5.0$ cm（1A）；由曲線讀得約 %s（接受 18–22 °C）（1A）' % C(t13, 0),
       r'A reading of 25 °C means $L=2.0+0.25\times12.0$ (1M) $=5.0$ cm (1A); from the curve, about %s (accept 18–22 °C) (1A)' % C(t13, 0), '1M+1A+1A')], **F(g)))
assert abs(f13(50) - 9) < 1e-9 and abs(f13(100) - 14) < 1e-9


# GS14 難：X、Y 兩支溫度計讀數對真實溫度
fX = lambda t: t - 0.002 * t * (100 - t)
fY = lambda t: t + 0.004 * t * (100 - t)
tX40 = (-0.8 + math.sqrt(0.64 + 4 * 0.002 * 40)) / (2 * 0.002)
yv = fY(tX40)


def mk14(L):
    xl = r'真實溫度 $\theta$ / °C' if L == 'zh' else r'actual temperature $\theta$ / °C'
    yl = r'讀數 / °C' if L == 'zh' else r'reading / °C'
    g = G(0, 100, 20, 0, 100, 20, xl, yl, u=1.0, minor=4).curve(fX, 0, 100).curve(fY, 0, 100)
    g.line([(0, 0), (100, 100)], 'dashed,line width=0.6pt')
    g.lab(62, fY(62), 'Y', 'south east').lab(70, fX(70), 'X', 'north west')
    return g


Q.append(sq(3,
    r'溫度計 X 和 Y 用不同的測溫性質，兩者都以冰點及汽點按線性比例刻度。圖示兩者的讀數隨真實溫度 $\theta$ 改變的情況（虛線為「讀數 = $\theta$」）。',
    r'Thermometers X and Y use different thermometric properties, and both are graduated by linear proportion using the ice point and the steam point. The graph shows how their readings vary with the actual temperature $\theta$ (the dashed line represents "reading = $\theta$").',
    [P(2, 2, r'在真實溫度 50 °C 時，X 和 Y 的讀數各是多少？', r'What are the readings of X and Y at an actual temperature of 50 °C?',
       r'X：45 °C（1A）；Y：60 °C（1A）', r'X: 45 °C (1A); Y: 60 °C (1A)', '1A+1A'),
     P(3, 3, r'把兩支溫度計放進同一杯水中，X 讀 40 °C。Y 的讀數約是多少？在圖上顯示你的方法。', r'Both thermometers are put into the same beaker of water and X reads 40 °C. What is the reading of Y approximately? Show your method on the graph.',
       r'由縱軸 40 °C 橫畫至 X 的曲線，向下讀得真實溫度約 %s（1M+1A）；再向上至 Y 的曲線，橫讀得約 %s（接受 53–57 °C）（1A）' % (C(tX40, 0), C(yv, 0)),
       r'Draw across from 40 °C to the curve of X and down: actual temperature about %s (1M+1A); then up to the curve of Y and across: about %s (accept 53–57 °C) (1A)' % (C(tX40, 0), C(yv, 0)), '1M+1A+1A'),
     P(1, 2, r'哪一支溫度計所用的測溫性質較接近隨溫度線性改變？', r'Which thermometer uses a thermometric property that is closer to varying linearly with temperature?',
       r'X（它的曲線較接近虛線，偏差較小）（1）', r'X (its curve is closer to the dashed line, with a smaller deviation) (1)', '1')],
    **F2(mk14)))
assert abs(fX(50) - 45) < 1e-9 and abs(fY(50) - 60) < 1e-9


# GS15 難：刻錯溫度計讀數對真實溫度
def mk15(L):
    xl = r'真實溫度 $\theta$ / °C' if L == 'zh' else r'actual temperature $\theta$ / °C'
    yl = r'讀數 $r$ / °C' if L == 'zh' else r'reading $r$ / °C'
    return G(0, 100, 20, 0, 100, 20, xl, yl, u=1.0, minor=4).line([(0, 10), (100, 90)])


Q.append(sq(3,
    r'一支刻度均勻的溫度計刻得不準。圖示它的讀數 $r$ 與真實溫度 $\theta$ 的關係。',
    r'A thermometer with a uniform scale is wrongly marked. The graph shows the relation between its reading $r$ and the actual temperature $\theta$.',
    [P(1, 1, r'寫出它在冰點及汽點的讀數。', r'Write down its readings at the ice point and the steam point.',
       r'10 °C 及 90 °C（1A）', r'10 °C and 90 °C (1A)', '1A'),
     P(2, 3, r'在哪一個真實溫度，它的讀數正確？', r'At what actual temperature is its reading correct?',
       r'$r=10+0.80\theta=\theta$（或在圖上畫 $r=\theta$ 的直線找交點）（1M）；$\theta=50$ °C（1A）', r'$r=10+0.80\theta=\theta$ (or draw the line $r=\theta$ on the graph and find the intersection) (1M); $\theta=50$ °C (1A)', '1M+1A'),
     P(2, 2, r'當它讀 58 °C 時，真實溫度是多少？', r'What is the actual temperature when it reads 58 °C?',
       r'$\theta=\dfrac{58-10}{0.80}$（1M）$=60$ °C（1A）', r'$\theta=\dfrac{58-10}{0.80}$ (1M) $=60$ °C (1A)', '1M+1A'),
     P(1, 2, r'在高於 (b) 的溫度時，它的讀數偏高還是偏低？解釋。', r'At temperatures above that in (b), is its reading too high or too low? Explain.',
       r'偏低：直線斜率 0.80 小於 1，高於 50 °C 時線位於 $r=\theta$ 下面（1）。', r'Too low: the slope 0.80 is less than 1, so above 50 °C the line lies below $r=\theta$ (1).', '1')],
    **F2(mk15)))

# ---------------- graph S（短計算） ----------------
Q.append(s(1, 2, 3,
    r'某液柱溫度計的 $L$–$\theta$ 線圖是一條通過 (0 °C, 2.5 cm) 和 (100 °C, 17.5 cm) 的直線。當 $L=8.5$ cm 時，溫度是多少？',
    r'The $L$–$\theta$ graph of a liquid-in-glass thermometer is a straight line passing through (0 °C, 2.5 cm) and (100 °C, 17.5 cm). What is the temperature when $L=8.5$ cm?',
    r'$\theta=\dfrac{8.5-2.5}{17.5-2.5}\times100$（1M）$=40$ °C（1A）', r'$\theta=\dfrac{8.5-2.5}{17.5-2.5}\times100$ (1M) $=40$ °C (1A)'))

g = G(0, 100, 20, 28, 42, 2, TH, ROHM, u=1.0, minor=4, ybreak=True).line([(0, 30), (100, 40)])
Q.append(s(1, 2, 3,
    r'圖示一個電阻溫度計的 $R$–$\theta$ 線圖。由線圖求 (i) 25 °C 時的電阻；(ii) 電阻為 36.0 $\Omega$ 時的溫度。',
    r'The graph shows the $R$–$\theta$ graph of a resistance thermometer. Use the graph to find (i) the resistance at 25 °C; (ii) the temperature when the resistance is 36.0 $\Omega$.',
    r'(i) 32.5 $\Omega$（1A）；(ii) 60 °C（1A）', r'(i) 32.5 $\Omega$ (1A); (ii) 60 °C (1A)', **F(g)))

Q.append(s(1, 2, 3,
    r'某電阻溫度計的 $R$–$\theta$ 線圖是一條直線，0 °C 時 $R=12.0$ $\Omega$，100 °C 時 $R=16.8$ $\Omega$。溫度上升 25 °C 時，電阻增加多少？',
    r'The $R$–$\theta$ graph of a resistance thermometer is a straight line, with $R=12.0$ $\Omega$ at 0 °C and $R=16.8$ $\Omega$ at 100 °C. By how much does the resistance increase when the temperature rises by 25 °C?',
    r'斜率 $=\dfrac{16.8-12.0}{100}=0.048$ $\Omega$ °C$^{-1}$（1M）；$0.048\times25=1.2$ $\Omega$（1A）', r'Slope $=\dfrac{16.8-12.0}{100}=0.048$ $\Omega$ °C$^{-1}$ (1M); $0.048\times25=1.2$ $\Omega$ (1A)'))

L0s4 = 6.2 - (12.2 - 6.2) / 50 * 20
Q.append(s(2, 2, 3,
    r'一名學生只在 20 °C 至 70 °C 之間畫出某液柱溫度計的 $L$–$\theta$ 直線，線通過 (20 °C, 6.2 cm) 和 (70 °C, 12.2 cm)。求 $L_0$。',
    r'A student draws the straight $L$–$\theta$ line of a liquid-in-glass thermometer only between 20 °C and 70 °C. The line passes through (20 °C, 6.2 cm) and (70 °C, 12.2 cm). Find $L_0$.',
    r'斜率 $=\dfrac{12.2-6.2}{70-20}=0.12$ cm °C$^{-1}$（1M）；$L_0=6.2-0.12\times20=%.1f$ cm（1A）' % L0s4,
    r'Slope $=\dfrac{12.2-6.2}{70-20}=0.12$ cm °C$^{-1}$ (1M); $L_0=6.2-0.12\times20=%.1f$ cm (1A)' % L0s4))
assert abs(L0s4 - 3.8) < 1e-9

fS5 = lambda t: 2.0 + 0.10 * t + 0.0004 * t * t
rS5 = lin(fS5(50), 2.0, 16.0)
g = G(0, 100, 20, 0, 16, 4, TH, LCM, u=1.0, minor=4).curve(fS5, 0, 100)
Q.append(s(2, 3, 4,
    r'圖示某液體溫度計的液柱長度 $L$ 隨真實溫度 $\theta$ 改變的曲線。這溫度計以冰點及汽點按線性比例刻度。求真實溫度為 50 °C 時溫度計的讀數。',
    r'The graph shows how the column length $L$ of a liquid thermometer varies with the actual temperature $\theta$. The thermometer is graduated by linear proportion using the ice point and the steam point. Find the reading of the thermometer when the actual temperature is 50 °C.',
    r'由圖 $L_0=2.0$ cm，$L_{100}=16.0$ cm，$L_{50}=8.0$ cm（1A）；讀數 $=\dfrac{8.0-2.0}{16.0-2.0}\times100$（1M）$=%s$（1A）' % C(rS5),
    r'From the graph $L_0=2.0$ cm, $L_{100}=16.0$ cm, $L_{50}=8.0$ cm (1A); reading $=\dfrac{8.0-2.0}{16.0-2.0}\times100$ (1M) $=%s$ (1A)' % C(rS5), **F(g)))
assert abs(fS5(50) - 8) < 1e-9 and abs(fS5(100) - 16) < 1e-9

L100s6 = 6.0 + (15.0 - 6.0) / 60 * 90
Q.append(s(2, 2, 3,
    r'某液柱溫度計的液柱長度 $L$ 對絕對溫度 $T$ 的線圖是一條直線：$T=283$ K 時 $L=6.0$ cm，$T=343$ K 時 $L=15.0$ cm。求 $L_{100}$。',
    r'The graph of column length $L$ against absolute temperature $T$ of a liquid-in-glass thermometer is a straight line: $L=6.0$ cm at $T=283$ K and $L=15.0$ cm at $T=343$ K. Find $L_{100}$.',
    r'斜率 $=\dfrac{15.0-6.0}{343-283}=0.15$ cm K$^{-1}$（1M）；100 °C 即 373 K：$L_{100}=6.0+0.15\times(373-283)=%.1f$ cm（1A）' % L100s6,
    r'Slope $=\dfrac{15.0-6.0}{343-283}=0.15$ cm K$^{-1}$ (1M); 100 °C is 373 K: $L_{100}=6.0+0.15\times(373-283)=%.1f$ cm (1A)' % L100s6))

fS7 = lambda t: 4.0 * 0.5 ** (t / 25)
rS7 = lin(fS7(50), 4.0, fS7(100))
g = G(0, 100, 20, 0, 4, 1, TH, RKOHM, u=1.0, minor=4).curve(fS7, 0, 100)
Q.append(s(2, 3, 4,
    r'圖示一個熱敏電阻的 $R$–$\theta$ 曲線。若以 0 °C 及 100 °C 的電阻按線性比例刻度，求真實溫度為 50 °C 時的讀數。',
    r'The graph shows the $R$–$\theta$ curve of a thermistor. If it is graduated by linear proportion using the resistances at 0 °C and 100 °C, find the reading when the actual temperature is 50 °C.',
    r'由圖 $R_0=4.0$ k$\Omega$，$R_{100}=0.25$ k$\Omega$，$R_{50}=1.0$ k$\Omega$（1A）；讀數 $=\dfrac{1.0-4.0}{0.25-4.0}\times100$（1M）$=%s$（1A）' % C(rS7),
    r'From the graph $R_0=4.0$ k$\Omega$, $R_{100}=0.25$ k$\Omega$, $R_{50}=1.0$ k$\Omega$ (1A); reading $=\dfrac{1.0-4.0}{0.25-4.0}\times100$ (1M) $=%s$ (1A)' % C(rS7), **F(g)))
assert abs(rS7 - 80) < 1e-9

tS8 = lin(90.0, 76.0, 103.8)
Q.append(s(2, 2, 3,
    r'一個定容氣體溫度計的 $p$–$\theta$ 線圖是一條直線，0 °C 時 $p=76.0$ kPa，100 °C 時 $p=103.8$ kPa。當 $p=90.0$ kPa 時，溫度是多少？',
    r'The $p$–$\theta$ graph of a constant-volume gas thermometer is a straight line, with $p=76.0$ kPa at 0 °C and $p=103.8$ kPa at 100 °C. What is the temperature when $p=90.0$ kPa?',
    r'$\theta=\dfrac{90.0-76.0}{103.8-76.0}\times100$（1M）$=%s$（1A）' % C(tS8), r'$\theta=\dfrac{90.0-76.0}{103.8-76.0}\times100$ (1M) $=%s$ (1A)' % C(tS8)))

fS9 = lambda t: 3.0 + 0.15 * t - 0.0003 * t * t
tS9 = (0.15 - math.sqrt(0.15 ** 2 - 4 * 0.0003 * 9.0)) / (2 * 0.0003)
g = G(0, 100, 20, 0, 16, 2, TH, LCM, u=0.8, minor=4).curve(fS9, 0, 100)
Q.append(s(3, 3, 4,
    r'圖示某液體溫度計的液柱長度 $L$ 隨真實溫度 $\theta$ 改變的曲線。這溫度計以冰點及汽點按線性比例刻度。當它讀 75 °C 時，用線圖求真實溫度。',
    r'The graph shows how the column length $L$ of a liquid thermometer varies with the actual temperature $\theta$. The thermometer is graduated by linear proportion using the ice point and the steam point. When it reads 75 °C, use the graph to find the actual temperature.',
    r'$L_0=3.0$ cm，$L_{100}=15.0$ cm（1A）；讀 75 °C 即 $L=3.0+0.75\times12.0=12.0$ cm（1M）；由曲線讀得約 %s（接受 68–72 °C）（1A）' % C(tS9, 0),
    r'$L_0=3.0$ cm, $L_{100}=15.0$ cm (1A); a reading of 75 °C means $L=3.0+0.75\times12.0=12.0$ cm (1M); from the curve, about %s (accept 68–72 °C) (1A)' % C(tS9, 0), **F(g)))
assert abs(fS9(100) - 15) < 1e-9

Q.append(s(3, 3, 4,
    r'兩支液柱溫度計 P 和 Q 的 $L$–$\theta$ 線圖都是直線：P 通過 (0 °C, 2.0 cm) 和 (100 °C, 17.0 cm)；Q 通過 (0 °C, 5.0 cm) 和 (100 °C, 14.0 cm)。在甚麼溫度兩者的液柱長度相同？此時液柱長多少？',
    r'The $L$–$\theta$ graphs of two liquid-in-glass thermometers P and Q are straight lines: P passes through (0 °C, 2.0 cm) and (100 °C, 17.0 cm); Q passes through (0 °C, 5.0 cm) and (100 °C, 14.0 cm). At what temperature are their column lengths equal, and what is the length then?',
    r'$L_P=2.0+0.15\theta$，$L_Q=5.0+0.09\theta$（1M）；$0.06\theta=3.0$，$\theta=50$ °C（1A）；$L=2.0+0.15\times50=9.5$ cm（1A）',
    r'$L_P=2.0+0.15\theta$, $L_Q=5.0+0.09\theta$ (1M); $0.06\theta=3.0$, $\theta=50$ °C (1A); $L=2.0+0.15\times50=9.5$ cm (1A)'))


# =====================================================================
# 後處理：數學模式內的「°C」移到 $ 外
# =====================================================================
import re as _re


def _fix(x):
    if isinstance(x, str):
        return _re.sub(r'(\d) °C\$', r'\1$ °C', x)
    if isinstance(x, list):
        return [_fix(v) for v in x]
    if isinstance(x, dict):
        return {k: (_fix(v) if not k.startswith('fig') else v) for k, v in x.items()}
    return x


Q = [_fix(q) for q in Q]
CHECK = [(_fix(o), _fix(c), l) for o, c, l in CHECK]


def _selfcheck():
    from collections import Counter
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
            assert 2 <= m <= 8 and 2 <= len(q['parts']) <= 4, (m, q['zh'][:30])
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('conv', 'MC'): 25, ('conv', 'SQ'): 15, ('conv', 'S'): 10,
                           ('graph', 'MC'): 25, ('graph', 'SQ'): 15, ('graph', 'S'): 10}), cnt
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert min(a.values()) >= 10, a
    return d, a


_SC = _selfcheck()
