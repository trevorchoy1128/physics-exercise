# D4 新題（批次 D4-b1）：電能與電費
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'cost': {'zh': '電能與電費', 'en': 'Electrical energy and cost'}}
T = 'cost'
KWH = 3.6e6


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
    s = sf(x, n)
    v = float(s)
    e = math.floor(math.log10(abs(v)))
    m = Decimal(s) / (Decimal(10) ** e)
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def money(x, dp=2):
    return str(Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP))


def F(_t, **k):
    for a, b in k.items():
        _t = _t.replace('@' + a + '@', str(b))
    assert '@' not in _t, _t
    return _t


PRICE_ZH = r'每 kW h 電能的電費為 \$@p@。'
PRICE_EN = r'Electrical energy costs \$@p@ per kW h.'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def tr(L, x):
    return x[0] if isinstance(x, tuple) and L == 'zh' else (x[1] if isinstance(x, tuple) else x)


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def meter(L, rows, unit=True):
    """千瓦小時計讀數。rows: [((中標籤, 英標籤), '038214'), ...]；最後一位（灰底）為十分之一 kW h。"""
    w, h, gap = 0.6, 0.75, 1.25
    b = PIC
    for r, (lab, dg) in enumerate(rows):
        y = -r * gap
        b += r'\node[left] at (-0.25,%.2f) {%s};' % (y + h / 2, tr(L, lab))
        for i, c in enumerate(dg):
            fill = 'gray!35' if i == len(dg) - 1 else 'white'
            b += r'\draw[thick,fill=%s] (%.2f,%.2f) rectangle (%.2f,%.2f); \node[font=\large\sffamily] at (%.2f,%.2f) {%s};' % (
                fill, i * w, y, (i + 1) * w, y + h, (i + 0.5) * w, y + h / 2, c)
        if unit:
            b += r'\node[right] at (%.2f,%.2f) {kW h};' % (len(dg) * w + 0.15, y + h / 2)
    return b + END


def tbl(L, rows, widths, rh=0.62, head=True):
    """表格。rows: 每行為一列，cell 可為 str 或 (中, 英)。"""
    W = sum(widths)
    H = rh * len(rows)
    b = PIC + r'\draw[thick] (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw%s (0,%.2f) -- (%.2f,%.2f);' % ('[thick]' if (r == 1 and head) else '', -r * rh, W, -r * rh)
    x = 0
    for c in widths[:-1]:
        x += c
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, row in enumerate(rows):
        x = 0
        for c, cell in enumerate(row):
            txt = tr(L, cell)
            b += r'\node[align=center,font=\small] at (%.2f,%.2f) {%s};' % (x + widths[c] / 2, -(r + 0.5) * rh, txt)
            x += widths[c]
    return b + END


def axes(L, nx, ny, g, xt, yt, xlab, ylab, xe=1, ye=1):
    """方格紙坐標軸（正方形格，邊長 g cm）。xt(i)、yt(j)：第 i、j 格線的刻度文字。"""
    b = PIC + r'\draw[gray!45,very thin] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (g, nx * g, ny * g)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (nx * g + 0.5, tr(L, xlab))
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (ny * g + 0.5, tr(L, ylab))
    for i in range(0, nx + 1, xe):
        b += r'\draw (%.3f,0) -- (%.3f,-0.08) node[below,font=\footnotesize] {%s};' % (i * g, i * g, xt(i))
    for j in range(ye, ny + 1, ye):
        b += r'\draw (0,%.3f) -- (-0.08,%.3f) node[left,font=\footnotesize] {%s};' % (j * g, j * g, yt(j))
    return b


def ptgraph(L, segs, xmax, xstep, ymax, ystep, xlab, ylab, g=0.4, xe=1, ye=1, notes=None):
    """功率–時間階梯圖。segs: [(t0, t1, P)]，單位與軸相同。"""
    nx, ny = int(round(xmax / xstep)), int(round(ymax / ystep))
    fx = lambda t: t / xstep * g
    fy = lambda p: p / ystep * g
    b = axes(L, nx, ny, g, lambda i: sf(i * xstep, 3).rstrip('0').rstrip('.') if '.' in sf(i * xstep, 3) else sf(i * xstep, 3),
             lambda j: ('%g' % (j * ystep)), xlab, ylab, xe, ye)
    prev = 0
    path = []
    for (t0, t1, p) in segs:
        path.append('(%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f)' % (fx(t0), fy(prev), fx(t0), fy(p), fx(t1), fy(p)))
        prev = p
    path.append('(%.3f,%.3f)' % (fx(segs[-1][1]), 0))
    b += r'\draw[line width=1.3pt] %s;' % ' -- '.join(path)
    for (x, y, txt) in (notes or []):
        b += r'\node[font=\footnotesize,fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % (fx(x), fy(y), tr(L, txt))
    return b + END


def etgraph(L, lines, xmax, xstep, ymax, ystep, xlab, ylab, g=0.5, xe=1, ye=1):
    """能量–時間直線圖。lines: [(t_end, E_end, 標籤)]，由原點出發。"""
    nx, ny = int(round(xmax / xstep)), int(round(ymax / ystep))
    b = axes(L, nx, ny, g, lambda i: '%g' % (i * xstep), lambda j: '%g' % (j * ystep), xlab, ylab, xe, ye)
    for (t, e, lab) in lines:
        X, Y = t / xstep * g, e / ystep * g
        b += r'\draw[line width=1.2pt] (0,0) -- (%.3f,%.3f) node[above right,inner sep=1pt] {%s};' % (X, Y, lab)
    return b + END


def plate(L, lines, title=None):
    """電器銘牌。"""
    n = len(lines)
    H = 0.55 * n + 0.4
    b = PIC + r'\draw[thick,rounded corners=3pt] (0,0) rectangle (4.6,%.2f);' % (-H)
    b += r'\draw[rounded corners=2pt] (0.1,-0.1) rectangle (4.5,%.2f);' % (-H + 0.1)
    for i, ln in enumerate(lines):
        b += r'\node at (2.3,%.2f) {%s};' % (-0.45 - 0.55 * i, tr(L, ln))
    if title:
        b += r'\node[above] at (2.3,0.05) {%s};' % tr(L, title)
    return b + END


def res(x1, x2, y, lab=None, pos='above'):
    """水平電阻（長方形），x1→x2。"""
    m = (x1 + x2) / 2
    s = r'\draw (%.2f,%.2f) -- (%.2f,%.2f); \draw[fill=white] (%.2f,%.2f) rectangle (%.2f,%.2f); \draw (%.2f,%.2f) -- (%.2f,%.2f);' % (
        x1, y, m - 0.5, y, m - 0.5, y - 0.18, m + 0.5, y + 0.18, m + 0.5, y, x2, y)
    if lab:
        s += r'\node[%s,inner sep=4pt] at (%.2f,%.2f) {%s};' % (pos, m, y + (0.18 if pos == 'above' else -0.18), lab)
    return s


def switch_h(x1, x2, y, lab=None, pos='above'):
    """水平開關（斷開）。"""
    m = (x1 + x2) / 2
    s = r'\draw (%.2f,%.2f) -- (%.2f,%.2f); \draw (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, m - 0.35, y, m + 0.35, y, x2, y)
    s += r'\fill (%.2f,%.2f) circle (1.5pt) (%.2f,%.2f) circle (1.5pt); \draw (%.2f,%.2f) -- (%.2f,%.2f);' % (
        m - 0.35, y, m + 0.35, y, m - 0.35, y, m + 0.3, y + 0.35)
    if lab:
        s += r'\node[%s,inner sep=3pt] at (%.2f,%.2f) {%s};' % (pos, m, y + (0.35 if pos == 'above' else 0), lab)
    return s


# ---------------- helpers ----------------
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


def D(x):
    return r'\$' + x


Q = []

# =====================================================================
# MC（易 15、中 25、難 10）
# =====================================================================

# MC1 易：kW h → J
E = 2.5 * KWH
Q.append(mc(1,
    r'一件電器消耗了 2.5 kW h 電能。這相等於多少焦耳？',
    r'An appliance consumes 2.5 kW h of electrical energy. How many joules is this?',
    '$%s$ J' % sci(E, 2), ['$%s$ J' % sci(2.5 * 3600, 2), '$%s$ J' % sci(2.5e3, 2), '$%s$ J' % sci(2.5 * 60e3, 2)], 'C',
    F(r'1 kW h $=1000\text{ W}\times3600\text{ s}=3.6\times10^{6}$ J，所以 2.5 kW h $=@E@$ J。A 漏乘 1000（只把 h 轉為 s）；B 漏乘 3600（只把 kW 轉為 W）；D 把 1 h 當作 60 s。', E=sci(E, 2)),
    F(r'1 kW h $=1000\text{ W}\times3600\text{ s}=3.6\times10^{6}$ J, so 2.5 kW h $=@E@$ J. A omits the factor 1000 (only h changed to s); B omits the factor 3600 (only kW changed to W); D takes 1 h as 60 s.', E=sci(E, 2))))

# MC2 易：kW h 與哪個單位量度同一物理量
Q.append(mc(1,
    r'千瓦小時 (kW h) 與以下哪一個單位量度同一個物理量？',
    r'The kilowatt-hour (kW h) measures the same physical quantity as which of the following units?',
    'J', ['W', 'A s', r'J s$^{-1}$'], 'D',
    r'kW h 是功率 (kW) 乘以時間 (h)，即能量的單位，與焦耳 (J) 相同。W 和 J s$^{-1}$ 是功率的單位；A s 是電荷的單位。',
    r'kW h is power (kW) multiplied by time (h), so it is a unit of energy, like the joule (J). W and J s$^{-1}$ are units of power; A s is a unit of charge.'))

# MC3 易：1500 W 電熱水壺 8 分鐘
E = 1.5 * 8 / 60
Q.append(mc(1,
    r'一個 1500 W 的電熱水壺運作了 8 分鐘。它消耗了多少電能？',
    r'A 1500 W electric kettle operates for 8 minutes. How much electrical energy does it consume?',
    sf(E, 3) + ' kW h', [sf(1.5 * 8, 3) + ' kW h', sf(1500 * 8 / 60, 3) + ' kW h', sf(1500 * 8 * 60 / 1000, 3) + ' kW h'], 'B',
    F(r'$E=Pt=1.5\text{ kW}\times\dfrac{8}{60}\text{ h}=@E@$ kW h。A 分鐘未轉為小時；C 功率未轉為 kW；D 把 $1500\times480$ J 的 kJ 數值誤當作 kW h。', E=sf(E, 3)),
    F(r'$E=Pt=1.5\text{ kW}\times\dfrac{8}{60}\text{ h}=@E@$ kW h. A: minutes not changed to hours; C: power not changed to kW; D: the value of $1500\times480$ J in kJ wrongly taken as kW h.', E=sf(E, 3))))

# MC4 易：60 W 燈 2 h（J）
E = 60 * 2 * 3600
Q.append(mc(1,
    r'一盞 60 W 的燈亮了 2 小時。它消耗了多少電能？',
    r'A 60 W lamp is switched on for 2 hours. How much electrical energy does it consume?',
    '$%s$ J' % sci(E, 3), ['120 J', '7200 J', '$%s$ J' % sci(60 * 3600, 3)], 'A',
    F(r'$E=Pt=60\times(2\times3600)=@E@$ J。B 時間仍用小時；C 時間用了分鐘 (120 min)；D 只計算了 1 小時。', E=sci(E, 3)),
    F(r'$E=Pt=60\times(2\times3600)=@E@$ J. B: time left in hours; C: time in minutes (120 min); D: only 1 hour counted.', E=sci(E, 3))))

# MC5 易：電暖爐 2.2 kW 3 h
p = 1.3
c = 2.2 * 3 * p
Q.append(mc(1,
    F(r'一部 2.2 kW 的電暖爐連續運作 3 小時。' + PRICE_ZH + '所需電費是多少？', p='1.3'),
    F(r'A 2.2 kW electric heater operates for 3 hours. ' + PRICE_EN + ' What is the cost?', p='1.3'),
    D(money(c)), [D(money(2.2 * p)), D(money(2.2 * 3)), D(money(2200 * 3 * p, 0))], 'D',
    F(r'$E=2.2\times3=6.6$ kW h；電費 $=6.6\times1.3=$ \$@c@。A 漏了時間；B 只計算了電能，未乘電費率；C 功率未轉為 kW。', c=money(c)),
    F(r'$E=2.2\times3=6.6$ kW h; cost $=6.6\times1.3=$ \$@c@. A omits the time; B is the energy only, not multiplied by the rate; C: power not changed to kW.', c=money(c))))

# MC6 中：哪一項電能最少
ea, eb, ec, ed = 1.8 * 20 / 60, 0.12 * 4.5, 0.009 * 48, 0.45 * 1.5
assert ec < min(ea, eb, ed) and len({ea, eb, ec, ed}) == 4
Q.append(mc(2,
    r'以下哪一項消耗的電能最少？',
    r'Which of the following consumes the least electrical energy?',
    ('一盞 9 W 的 LED 燈連續亮了 2 日', 'A 9 W LED lamp left on continuously for 2 days'),
    [('一個 1.8 kW 的電熱水壺運作 20 分鐘', 'A 1.8 kW kettle operating for 20 minutes'),
     ('一部 120 W 的電視機開了 4.5 小時', 'A 120 W television switched on for 4.5 hours'),
     ('一部 450 W 的電腦運作 1.5 小時', 'A 450 W computer operating for 1.5 hours')], 'C',
    F(r'電熱水壺：$1.8\times\dfrac{20}{60}=@a@$ kW h；電視機：$0.12\times4.5=@b@$ kW h；LED 燈：$0.009\times48=@c@$ kW h；電腦：$0.45\times1.5=@d@$ kW h。LED 燈最少。功率最小的電器不一定消耗最少電能，還要看使用時間。',
      a=sf(ea), b=sf(eb), c=sf(ec), d=sf(ed)),
    F(r'Kettle: $1.8\times\dfrac{20}{60}=@a@$ kW h; television: $0.12\times4.5=@b@$ kW h; LED lamp: $0.009\times48=@c@$ kW h; computer: $0.45\times1.5=@d@$ kW h. The LED lamp is the least. The appliance of the smallest power does not always use the least energy; the time of use also matters.',
      a=sf(ea), b=sf(eb), c=sf(ec), d=sf(ed))))

# MC7 易：千瓦小時計讀數差
r1, r2 = 3821.4, 3856.9
E = r2 - r1
Q.append(mc(1,
    r'下圖顯示一個住宅單位的千瓦小時計在某星期一和下一個星期一的讀數。灰底數字是小數點後第一位。這一星期內該住戶消耗了多少電能？',
    r'The figure shows the readings of the kilowatt-hour meter of a flat on a Monday and on the following Monday. The digit on the grey background is the first decimal place. How much electrical energy was consumed by the household in this week?',
    sf(E, 3) + ' kW h', [sf(E * 10, 3) + ' kW h', sf(E / 10, 3) + ' kW h', sf(r1 + r2, 5) + ' kW h'], 'B',
    F(r'電能 $=3856.9-3821.4=@E@$ kW h。A 忽略了小數點；C 把灰底數字當作小數點後第二位；D 把兩個讀數相加。', E=sf(E, 3)),
    F(r'Energy $=3856.9-3821.4=@E@$ kW h. A ignores the decimal point; C treats the grey digit as the second decimal place; D adds the two readings.', E=sf(E, 3)),
    **figs(meter, [(('星期一', 'Monday'), '038214'), (('下一個星期一', 'Following Monday'), '038569')])))

# MC8 易：由電費求電費率
c = 546 / 420
Q.append(mc(1,
    r'某住戶一個月內消耗了 420 kW h 電能，電費為 \$546。每 kW h 電能的電費是多少？',
    r'A household consumes 420 kW h of electrical energy in a month and the electricity bill is \$546. What is the cost of 1 kW h of electrical energy?',
    D(money(c)), [D(money(420 / 546)), D(money(c * 10)), D(money(c * 30))], 'A',
    r'電費率 $=\dfrac{546}{420}=$ \$1.30（每 kW h）。B 把除式倒轉；C 小數點錯位；D 錯把答案再乘 30 日。',
    r'Rate $=\dfrac{546}{420}=$ \$1.30 per kW h. B inverts the division; C misplaces the decimal point; D wrongly multiplies by 30 days.'))

# MC9 易：影響電費的因素
Q.append(mc(1,
    r'每 kW h 電能的電費固定。以下哪些因素會影響使用一件電器的電費？\\(1) 電器的功率\\(2) 使用電器的時間\\(3) 電器的工作電壓（電器的功率保持不變）',
    r'The cost of 1 kW h of electrical energy is fixed. Which of the following affect the cost of using an appliance?\\(1) the power of the appliance\\(2) the time for which the appliance is used\\(3) the working voltage of the appliance (with the power of the appliance unchanged)',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'電費 $=Pt\times$ 電費率，只由功率和時間決定。若功率不變，改變工作電壓不會改變消耗的電能，所以 (3) 不正確。',
    r'Cost $=Pt\times$ rate, which depends only on the power and the time. If the power is unchanged, a different working voltage does not change the energy consumed, so (3) is incorrect.'))

# MC10 易：銘牌 220 V 1000 W 30 min
Q.append(mc(1,
    r'一部吸塵機標有「220 V，1000 W」，以額定功率運作了 30 分鐘。它消耗了多少電能？',
    r'A vacuum cleaner is marked ‘220 V, 1000 W’. It operates at its rated power for 30 minutes. How much electrical energy does it consume?',
    '0.500 kW h', ['30.0 kW h', '500 kW h', r'$1.80\times10^{6}$ kW h'], 'C',
    r'$E=1.0\text{ kW}\times0.5\text{ h}=0.500$ kW h。A 時間用了分鐘；B 功率用了 W；D 把以焦耳計的數值 ($1000\times1800$ J) 誤當作 kW h。',
    r'$E=1.0\text{ kW}\times0.5\text{ h}=0.500$ kW h. A: time in minutes; B: power in W; D: the value in joules ($1000\times1800$ J) wrongly taken as kW h.'))

# MC11 易：充電器一年
E = 5 * 2 * 365 / 1000
Q.append(mc(1,
    r'一個 5 W 的手機充電器每日使用 2 小時。它在一年（365 日）內消耗多少電能？',
    r'A 5 W mobile phone charger is used for 2 hours every day. How much electrical energy does it consume in a year (365 days)?',
    sf(E, 3) + ' kW h', [sf(E * 1000, 3) + ' kW h', '0.0100 kW h', '10.0 kW h'], 'D',
    F(r'$E=0.005\times2\times365=@E@$ kW h。A 功率未轉為 kW；B 只計算了一日；C 只計算了一日，而且功率未轉為 kW。', E=sf(E, 3)),
    F(r'$E=0.005\times2\times365=@E@$ kW h. A: power not changed to kW; B: one day only; C: one day only and power not changed to kW.', E=sf(E, 3))))

# MC12 易：哪個組合為 1 kW h
Q.append(mc(1,
    r'以下哪一項消耗的電能等於 1 kW h？',
    r'Which of the following consumes exactly 1 kW h of electrical energy?',
    ('一部 250 W 的電器運作 4 小時', 'A 250 W appliance operating for 4 hours'),
    [('一部 250 W 的電器運作 15 分鐘', 'A 250 W appliance operating for 15 minutes'),
     ('一部 4 kW 的電器運作 4 小時', 'A 4 kW appliance operating for 4 hours'),
     ('一部 100 W 的電器運作 1 小時', 'A 100 W appliance operating for 1 hour')], 'A',
    r'$0.25\text{ kW}\times4\text{ h}=1$ kW h。B：$0.25\times0.25=0.0625$ kW h；C：$4\times4=16$ kW h；D：$0.1\times1=0.1$ kW h。',
    r'$0.25\text{ kW}\times4\text{ h}=1$ kW h. B: $0.25\times0.25=0.0625$ kW h; C: $4\times4=16$ kW h; D: $0.1\times1=0.1$ kW h.'))

# MC13 易：1 kW h 可用多久
t = 1 / 2.5 * 60
Q.append(mc(1,
    r'一部 2.5 kW 的電暖爐消耗 1 kW h 電能需時多久？',
    r'How long does a 2.5 kW electric heater take to consume 1 kW h of electrical energy?',
    (sf(t, 2) + ' 分鐘', sf(t, 2) + ' minutes'),
    [('0.40 分鐘', '0.40 minutes'), ('2.5 小時', '2.5 hours'), ('40 分鐘', '40 minutes')], 'C',
    F(r'$t=\dfrac{E}{P}=\dfrac{1}{2.5}=0.40$ h $=@t@$ 分鐘。A 把 0.40 h 誤當作 0.40 分鐘；B 把 $P$ 和 $E$ 的位置倒轉；D 把 0.40 h 誤讀作 40 分鐘。', t=sf(t, 2)),
    F(r'$t=\dfrac{E}{P}=\dfrac{1}{2.5}=0.40$ h $=@t@$ minutes. A takes 0.40 h as 0.40 minutes; B inverts $P$ and $E$; D wrongly reads 0.40 h as 40 minutes.', t=sf(t, 2))))

# MC14 易：電磁爐 MJ
E = 2.0e3 * 45 * 60
Q.append(mc(1,
    r'一個 2.0 kW 的電磁爐運作了 45 分鐘。它消耗了多少電能？',
    r'A 2.0 kW induction cooker operates for 45 minutes. How much electrical energy does it consume?',
    sf(E / 1e6, 2) + ' MJ', ['0.090 MJ', '1.5 MJ', '5400 MJ'], 'B',
    F(r'$E=Pt=2000\times(45\times60)=@E@$ J $=@M@$ MJ。A 時間未轉為秒；C 是以 kW h 計的數值 (1.5 kW h)；D 把 kJ 誤當作 MJ。', E=sci(E, 2), M=sf(E / 1e6, 2)),
    F(r'$E=Pt=2000\times(45\times60)=@E@$ J $=@M@$ MJ. A: time not changed to seconds; C is the value in kW h (1.5 kW h); D takes kJ as MJ.', E=sci(E, 2), M=sf(E / 1e6, 2))))

# MC15 易：魚缸加熱器 30 日
p = 1.25
E = 0.075 * 24 * 30
c = E * p
Q.append(mc(1,
    F(r'一個 75 W 的魚缸加熱器連續運作 30 日。' + PRICE_ZH + '所需電費是多少？', p='1.25'),
    F(r'A 75 W aquarium heater operates continuously for 30 days. ' + PRICE_EN + ' What is the cost?', p='1.25'),
    D(money(c)), [D(money(c / 30)), D(money(E)), D(money(c * 1000, 0))], 'D',
    F(r'$E=0.075\times24\times30=@E@$ kW h；電費 $=@E@\times1.25=$ \$@c@。A 只計算了一日；B 未乘電費率；C 功率未轉為 kW。', E=sf(E, 2), c=money(c)),
    F(r'$E=0.075\times24\times30=@E@$ kW h; cost $=@E@\times1.25=$ \$@c@. A: one day only; B: not multiplied by the rate; C: power not changed to kW.', E=sf(E, 2), c=money(c))))

# MC16 易：倍數
Q.append(mc(1,
    r'一部 2.0 kW 的電暖爐和一部 100 W 的電視機各使用 1 小時。電暖爐消耗的電能是電視機的多少倍？',
    r'A 2.0 kW electric heater and a 100 W television are each used for 1 hour. How many times the energy consumed by the television is the energy consumed by the heater?',
    '20', ['0.05', '2', '200'], 'A',
    r'時間相同，電能與功率成正比：$\dfrac{2000}{100}=20$。B 比例倒轉；C、D 單位換算錯誤（誤把 2.0 kW 當作 200 W 或 20 000 W）。',
    r'For the same time, energy is proportional to power: $\dfrac{2000}{100}=20$. B inverts the ratio; C and D convert units wrongly (2.0 kW taken as 200 W or 20 000 W).'))

# MC17 中：表格多電器 30 日
p = 1.25
day = 0.15 * 24 + 0.12 * 4 + 0.70 * 0.5
c = day * 30 * p
c_nof = (0.12 * 4 + 0.70 * 0.5) * 30 * p
TBL17 = [[('電器', 'Appliance'), ('功率', 'Power'), ('每日使用時間', 'Time used per day')],
         [('雪櫃', 'Refrigerator'), '150 W', ('24 小時', '24 hours')],
         [('電視機', 'Television'), '120 W', ('4 小時', '4 hours')],
         [('電飯煲', 'Rice cooker'), '700 W', ('30 分鐘', '30 minutes')]]
Q.append(mc(2,
    F(r'下表列出一個家庭三件電器的功率及每日使用時間。' + PRICE_ZH + '這三件電器在 30 日內的電費合共是多少？', p='1.25'),
    F(r'The table shows the power and daily time of use of three appliances in a home. ' + PRICE_EN + ' What is the total cost of using these three appliances for 30 days?', p='1.25'),
    D(money(c)), [D(money(day * p)), D(money(c_nof)), D(money(day * 30))], 'B',
    F(r'每日電能 $=0.15\times24+0.12\times4+0.70\times0.5=@d@$ kW h；30 日電費 $=@d@\times30\times1.25=$ \$@c@。A 只計算了一日；C 漏了雪櫃（雪櫃全日開着，耗電最多）；D 未乘電費率。', d=sf(day, 3), c=money(c)),
    F(r'Daily energy $=0.15\times24+0.12\times4+0.70\times0.5=@d@$ kW h; cost for 30 days $=@d@\times30\times1.25=$ \$@c@. A: one day only; C omits the refrigerator (it is on all day and uses the most energy); D: not multiplied by the rate.', d=sf(day, 3), c=money(c)),
    **figs(tbl, TBL17, [2.4, 1.6, 3.0])))

# MC18 中：千瓦小時計月讀數 + 電費
r1, r2, p = 12456.3, 12839.8, 1.15
E = r2 - r1
c = E * p
Q.append(mc(2,
    F(r'下圖顯示某住宅單位的千瓦小時計在 3 月 1 日及 4 月 1 日的讀數，灰底數字是小數點後第一位。' + PRICE_ZH + '這個月的電費是多少？', p='1.15'),
    F(r'The figure shows the readings of the kilowatt-hour meter of a flat on 1 March and 1 April. The digit on the grey background is the first decimal place. ' + PRICE_EN + ' What is the electricity cost for this month?', p='1.15'),
    D(money(c)), [D(money(E * 10 * p)), D(money(E / p)), D(money(E))], 'C',
    F(r'電能 $=12839.8-12456.3=@E@$ kW h；電費 $=@E@\times1.15=$ \$@c@。A 忽略了小數點（用了 3835）；B 把電能除以電費率；D 未乘電費率。', E=sf(E, 4), c=money(c)),
    F(r'Energy $=12839.8-12456.3=@E@$ kW h; cost $=@E@\times1.15=$ \$@c@. A ignores the decimal point (uses 3835); B divides the energy by the rate; D is not multiplied by the rate.', E=sf(E, 4), c=money(c)),
    **figs(meter, [(('3 月 1 日', '1 March'), '124563'), (('4 月 1 日', '1 April'), '128398')])))

# MC19 中：恆溫焗爐 P–t 圖
E = 2.4 * 24 / 60
Q.append(mc(2,
    r'一個焗爐裝有恆溫器。下圖顯示焗爐在開啟後首 40 分鐘內取用的功率 $P$ 怎樣隨時間 $t$ 改變。焗爐在這 40 分鐘內消耗了多少電能？',
    r'An oven has a thermostat. The figure shows how the power $P$ taken by the oven varies with time $t$ in the first 40 minutes after it is switched on. How much electrical energy does the oven consume in these 40 minutes?',
    sf(E, 2) + ' kW h', ['1.6 kW h', sf(2.4 * 16 / 60, 2) + ' kW h', '58 kW h'], 'A',
    F(r'焗爐在每 10 分鐘內開 6 分鐘，40 分鐘內共開 24 分鐘。$E=2.4\times\dfrac{24}{60}=@E@$ kW h（即圖下面積）。B 把整 40 分鐘都當作開啟；C 誤用了關掉的時間 (16 分鐘)；D 時間未轉為小時 ($2.4\times24$)。', E=sf(E, 2)),
    F(r'The oven is on for 6 minutes in every 10 minutes, i.e. 24 minutes in 40 minutes. $E=2.4\times\dfrac{24}{60}=@E@$ kW h (the area under the graph). B takes the oven as on for all 40 minutes; C uses the off time (16 minutes); D: time not changed to hours ($2.4\times24$).', E=sf(E, 2)),
    **figs(ptgraph, [(0, 6, 2.4), (6, 10, 0), (10, 16, 2.4), (16, 20, 0), (20, 26, 2.4), (26, 30, 0), (30, 36, 2.4), (36, 40, 0)],
           40, 2, 3.0, 0.2, ('$t$ / 分鐘', '$t$ / min'), ('$P$ / kW', '$P$ / kW'), g=0.32, xe=5, ye=5)))

# MC20 中：待機
p = 1.3
E = 1.5 * 20 * 365 / 1000
c = E * p
Q.append(mc(2,
    F(r'一部電視機用遙控器關掉後仍處於待機狀態，待機功率為 1.5 W。電視機每日待機 20 小時。' + PRICE_ZH + '一年（365 日）的待機電費是多少？', p='1.3'),
    F(r'A television switched off by its remote control stays on standby. Its standby power is 1.5 W and it is on standby for 20 hours a day. ' + PRICE_EN + ' What is the standby cost for a year (365 days)?', p='1.3'),
    D(money(c)), [D(money(c / 365)), D(money(1.5 * 24 * 365 / 1000 * p)), D(money(c * 1000, 0))], 'D',
    F(r'$E=0.0015\times20\times365=@E@$ kW h；電費 $=@E@\times1.3=$ \$@c@。A 只計算了一日；B 用了 24 小時；C 功率未轉為 kW。', E=sf(E, 4), c=money(c)),
    F(r'$E=0.0015\times20\times365=@E@$ kW h; cost $=@E@\times1.3=$ \$@c@. A: one day only; B uses 24 hours; C: power not changed to kW.', E=sf(E, 4), c=money(c))))

# MC21 中：兩個電熱水壺（判斷題）
Q.append(mc(2,
    r'電熱水壺 X 的功率為 1.8 kW，電熱水壺 Y 的功率為 2.4 kW。兩者分別把質量相同、初溫相同的水加熱至沸騰。假設沒有熱量散失。以下哪些陳述正確？\\(1) Y 所需的時間較短。\\(2) 使用 Y 的電費較高。\\(3) X 和 Y 消耗的電能相同。',
    r'Electric kettle X has a power of 1.8 kW and electric kettle Y has a power of 2.4 kW. Each heats water of the same mass and the same initial temperature to boiling. Assume no heat is lost. Which of the following statements are correct?\\(1) Y takes a shorter time.\\(2) The cost of using Y is higher.\\(3) X and Y consume the same amount of electrical energy.',
    st('13'), [st('1'), st('23'), st('123')], 'B',
    r'兩者需要供給水的熱量相同，沒有熱量散失時消耗的電能相同，電費也相同，所以 (2) 錯、(3) 對。$t=\dfrac{E}{P}$，Y 的功率較大，所需時間較短，(1) 對。',
    r'The same amount of heat must be given to the water. With no heat loss, the energy consumed is the same, so the cost is also the same: (2) is wrong and (3) is correct. Since $t=\dfrac{E}{P}$, Y has a larger power and takes a shorter time, so (1) is correct.'))

# MC22 中：冷氣機壓縮機 70% 時間
p = 1.4
E = 1.2 * 8 * 0.7 * 31
c = E * p
Q.append(mc(2,
    F(r'一部冷氣機的壓縮機運作時功率為 1.2 kW。冷氣機每晚開 8 小時，由於有恆溫器，壓縮機只在其中 70% 的時間運作（其他部分的耗電可忽略）。' + PRICE_ZH + '冷氣機在 31 晚內的電費是多少？', p='1.4'),
    F(r'The compressor of an air-conditioner takes 1.2 kW when it runs. The air-conditioner is switched on for 8 hours every night. Because of its thermostat, the compressor runs for only 70% of this time (other power used is negligible). ' + PRICE_EN + ' What is the cost for 31 nights?', p='1.4'),
    D(money(c)), [D(money(1.2 * 8 * 31 * p)), D(money(c / 31)), D(money(1.2 * 8 * 0.3 * 31 * p))], 'C',
    F(r'$E=1.2\times(8\times0.70)\times31=@E@$ kW h；電費 $=@E@\times1.4=$ \$@c@。A 忽略了 70%；B 只計算了一晚；D 用了 30%。', E=sf(E, 5), c=money(c)),
    F(r'$E=1.2\times(8\times0.70)\times31=@E@$ kW h; cost $=@E@\times1.4=$ \$@c@. A ignores the 70%; B: one night only; D uses 30%.', E=sf(E, 5), c=money(c))))

# MC23 中：電動車每月
p = 1.35
E = 0.15 * 40 * 30
c = E * p
Q.append(mc(2,
    F(r'一部電動車每行駛 1 km 消耗 0.15 kW h 電能。車主每日駕駛 40 km。' + PRICE_ZH + '車主每 30 日的充電電費是多少？（假設充電時沒有能量損失）', p='1.35'),
    F(r'An electric car consumes 0.15 kW h of electrical energy for every 1 km travelled. The owner drives 40 km every day. ' + PRICE_EN + ' What is the charging cost for every 30 days? (Assume no energy is lost during charging.)', p='1.35'),
    D(money(c)), [D(money(c / 30)), D(money(E)), D(money(40 * 30 * p, 0))], 'A',
    F(r'$E=0.15\times40\times30=@E@$ kW h；電費 $=@E@\times1.35=$ \$@c@。B 只計算了一日；C 未乘電費率；D 漏乘每 km 的耗電量。', E=sf(E, 3), c=money(c)),
    F(r'$E=0.15\times40\times30=@E@$ kW h; cost $=@E@\times1.35=$ \$@c@. B: one day only; C: not multiplied by the rate; D omits the energy used per km.', E=sf(E, 3), c=money(c))))

# MC24 中：由電費求功率
p = 1.2
Pw = 90 / p / (2.5 * 30)
Q.append(mc(2,
    F(r'一件電器每日使用 2.5 小時，30 日的電費為 \$90。' + PRICE_ZH + '電器的功率是多少？', p='1.2'),
    F(r'An appliance is used for 2.5 hours every day. The cost for 30 days is \$90. ' + PRICE_EN + ' What is the power of the appliance?', p='1.2'),
    sf(Pw, 3) + ' kW', [sf(90 / p / 2.5, 3) + ' kW', sf(90 / 75, 3) + ' kW', sf(90 * p / 75, 3) + ' kW'], 'D',
    F(r'電能 $=\dfrac{90}{1.2}=75$ kW h；$P=\dfrac{75}{2.5\times30}=@P@$ kW。A 漏了 30 日；B 漏了電費率；C 把電費乘以電費率。', P=sf(Pw, 3)),
    F(r'Energy $=\dfrac{90}{1.2}=75$ kW h; $P=\dfrac{75}{2.5\times30}=@P@$ kW. A omits the 30 days; B omits the rate; C multiplies the cost by the rate.', P=sf(Pw, 3))))

# MC25 中：J → 電費
p = 1.25
E = 7.2e6 / KWH
c = E * p
Q.append(mc(2,
    F(r'一部電熱器消耗了 $7.2\times10^{6}$ J 電能。' + PRICE_ZH + '所需電費是多少？', p='1.25'),
    F(r'An electric heater consumes $7.2\times10^{6}$ J of electrical energy. ' + PRICE_EN + ' What is the cost?', p='1.25'),
    D(money(c)), [D(money(7.2 * p)), D(money(7.2e6 / 3600 * p, 0)), D(money(E / p))], 'B',
    F(r'$E=\dfrac{7.2\times10^{6}}{3.6\times10^{6}}=@E@$ kW h；電費 $=@E@\times1.25=$ \$@c@。A 把 MJ 當作 kW h；C 只除以 3600（得 W h）；D 把電能除以電費率。', E=sf(E, 2), c=money(c)),
    F(r'$E=\dfrac{7.2\times10^{6}}{3.6\times10^{6}}=@E@$ kW h; cost $=@E@\times1.25=$ \$@c@. A takes MJ as kW h; C divides by 3600 only (giving W h); D divides the energy by the rate.', E=sf(E, 2), c=money(c))))

# MC26 中：P = VI
p = 1.3
Pw = 220 * 4.5
c = Pw / 1000 * 2 * p
Q.append(mc(2,
    F(r'一件電器接到 220 V 的電源時，電流為 4.5 A。電器使用了 2 小時。' + PRICE_ZH + '所需電費是多少？', p='1.3'),
    F(r'When an appliance is connected to a 220 V supply, the current is 4.5 A. The appliance is used for 2 hours. ' + PRICE_EN + ' What is the cost?', p='1.3'),
    D(money(c)), [D(money(4.5 * 2 * p)), D(money(c / 2)), D(money(Pw * 2 * p, 0))], 'D',
    F(r'$P=VI=220\times4.5=@P@$ W；$E=0.99\times2=1.98$ kW h；電費 $=1.98\times1.3=$ \$@c@。A 把電流當作功率；B 只計算了 1 小時；C 功率未轉為 kW。', P=sf(Pw, 3), c=money(c)),
    F(r'$P=VI=220\times4.5=@P@$ W; $E=0.99\times2=1.98$ kW h; cost $=1.98\times1.3=$ \$@c@. A takes the current as the power; B: 1 hour only; C: power not changed to kW.', P=sf(Pw, 3), c=money(c))))

# MC27 中：P = V^2/R
p = 1.4
Pw = 220 ** 2 / 48.4
c = Pw / 1000 * 1.5 * p
I = 220 / 48.4
Q.append(mc(2,
    F(r'一個電阻為 48.4 $\Omega$ 的發熱元件接到 220 V 的電源，使用了 1.5 小時。' + PRICE_ZH + '所需電費是多少？', p='1.4'),
    F(r'A heating element of resistance 48.4 $\Omega$ is connected to a 220 V supply and used for 1.5 hours. ' + PRICE_EN + ' What is the cost?', p='1.4'),
    D(money(c)), [D(money(Pw / 1000 * p)), D(money(I * 1.5 * p)), D(money(220 * 48.4 / 1000 * 1.5 * p))], 'A',
    F(r'$P=\dfrac{V^2}{R}=\dfrac{220^2}{48.4}=@P@$ W；$E=1.0\times1.5=1.5$ kW h；電費 $=1.5\times1.4=$ \$@c@。B 漏了時間；C 把電流 $\dfrac{220}{48.4}=@I@$ A 當作功率（kW）；D 誤用 $P=VR$。', P=sf(Pw, 4), c=money(c), I=sf(I, 3)),
    F(r'$P=\dfrac{V^2}{R}=\dfrac{220^2}{48.4}=@P@$ W; $E=1.0\times1.5=1.5$ kW h; cost $=1.5\times1.4=$ \$@c@. B omits the time; C takes the current $\dfrac{220}{48.4}=@I@$ A as the power in kW; D wrongly uses $P=VR$.', P=sf(Pw, 4), c=money(c), I=sf(I, 3))))

# MC28 中：煲水 mcΔT → 電費
p = 1.3
Ej = 1.5 * 4200 * 80
E = Ej / KWH
c = E * p
Q.append(mc(2,
    F(r'一個電熱水壺把 1.5 kg 的水由 20 °C 加熱至 100 °C。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$。假設沒有熱量散失。' + PRICE_ZH + '所需電費是多少？', p='1.3'),
    F(r'An electric kettle heats 1.5 kg of water from 20 °C to 100 °C. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$. Assume no heat is lost. ' + PRICE_EN + ' What is the cost?', p='1.3'),
    D(sf(c, 3)), [D(sf(Ej / 1000 * p, 3)), D(sf(E, 3)), D(sf(E / p, 3))], 'A',
    F(r'$E=mc\Delta T=1.5\times4200\times80=@J@$ J $=\dfrac{@J@}{3.6\times10^{6}}=@E@$ kW h；電費 $=@E@\times1.3=$ \$@c@。B 把 kJ 當作 kW h；C 未乘電費率；D 把電能除以電費率。', J=sci(Ej, 3), E=sf(E, 3), c=sf(c, 3)),
    F(r'$E=mc\Delta T=1.5\times4200\times80=@J@$ J $=\dfrac{@J@}{3.6\times10^{6}}=@E@$ kW h; cost $=@E@\times1.3=$ \$@c@. B takes kJ as kW h; C: not multiplied by the rate; D divides the energy by the rate.', J=sci(Ej, 3), E=sf(E, 3), c=sf(c, 3))))

# MC29 中：分時電價（洗衣機）
pk, op = 1.6, 0.9
save = 0.8 * 20 * (pk - op)
Q.append(mc(2,
    r'某電力公司實行分時收費：日間每 kW h 電能的電費為 \$1.6，夜間為 \$0.9。一部洗衣機每洗一次衣服消耗 0.8 kW h 電能。一個家庭每星期洗衣 5 次，全部由日間改在夜間洗。4 個星期可節省多少電費？',
    r'A power company uses time-of-use charging: electrical energy costs \$1.6 per kW h in the daytime and \$0.9 per kW h at night. A washing machine consumes 0.8 kW h of electrical energy for each wash. A family does 5 washes a week and moves all of them from the daytime to the night. How much is saved in 4 weeks?',
    D(money(save)), [D(money(0.8 * (pk - op))), D(money(0.8 * 20 * op)), D(money(0.8 * 20 * pk))], 'C',
    F(r'4 個星期共洗 20 次，電能 $=0.8\times20=16$ kW h；節省 $=16\times(1.6-0.9)=$ \$@s@。A 只計算了一次；B 是夜間的電費；D 是日間的電費。', s=money(save)),
    F(r'20 washes in 4 weeks, energy $=0.8\times20=16$ kW h; saving $=16\times(1.6-0.9)=$ \$@s@. A: one wash only; B is the night-time cost; D is the daytime cost.', s=money(save))))

# MC30 中：分段收費
E = 520
c = 400 * 1.10 + (E - 400) * 1.45
Q.append(mc(2,
    r'某地的電費分段收費：每月首 400 kW h 電能每 kW h \$1.10，超過 400 kW h 的部分每 kW h \$1.45。一個家庭某月用了 520 kW h 電能。這個月的電費是多少？',
    r'In a place, electricity is charged in blocks: the first 400 kW h each month costs \$1.10 per kW h, and any energy beyond 400 kW h costs \$1.45 per kW h. A family uses 520 kW h in a month. What is the bill for this month?',
    D(money(c)), [D(money(E * 1.45)), D(money(E * 1.10)), D(money(400 * 1.10 + E * 1.45))], 'B',
    F(r'電費 $=400\times1.10+(520-400)\times1.45=440+174=$ \$@c@。A 全部用較高收費率；C 全部用較低收費率；D 第二段誤用了全部 520 kW h。', c=money(c)),
    F(r'Bill $=400\times1.10+(520-400)\times1.45=440+174=$ \$@c@. A uses the higher rate for all; C uses the lower rate for all; D uses all 520 kW h in the second block.', c=money(c))))

# MC31 中：電能比
Q.append(mc(2,
    r'電器 X 的功率為 2.0 kW，使用了 30 分鐘；電器 Y 的功率為 500 W，使用了 3 小時。X 與 Y 消耗的電能之比是多少？',
    r'Appliance X of power 2.0 kW is used for 30 minutes. Appliance Y of power 500 W is used for 3 hours. What is the ratio of the energy consumed by X to that consumed by Y?',
    '2 : 3', ['4 : 1', '3 : 2', '1 : 6'], 'D',
    r'$E_X=2.0\times0.5=1.0$ kW h，$E_Y=0.5\times3=1.5$ kW h，比 $=1.0:1.5=2:3$。A 只比較了功率；B 比例倒轉；C 只比較了時間。',
    r'$E_X=2.0\times0.5=1.0$ kW h, $E_Y=0.5\times3=1.5$ kW h, ratio $=1.0:1.5=2:3$. A compares the powers only; B inverts the ratio; C compares the times only.'))

# MC32 中：由千瓦小時計求功率
dE = 4513.3 - 4512.7
Pw = dE / 0.25
Q.append(mc(2,
    r'一個家庭只開着一部電暖爐，其他電器全部關掉。下圖顯示千瓦小時計在晚上 8:00 和 8:15 的讀數，灰底數字是小數點後第一位。電暖爐的功率是多少？',
    r'In a home, only an electric heater is switched on and all other appliances are off. The figure shows the readings of the kilowatt-hour meter at 8:00 pm and 8:15 pm. The digit on the grey background is the first decimal place. What is the power of the heater?',
    sf(Pw, 2) + ' kW', [sf(dE * 0.25, 2) + ' kW', sf(dE * 15, 2) + ' kW', sf(dE / 15, 2) + ' kW'], 'C',
    F(r'15 分鐘內消耗 $4513.3-4512.7=0.6$ kW h；$P=\dfrac{0.6}{0.25}=@P@$ kW。A 把電能乘以時間；B 時間未轉為小時，而且乘了時間；D 時間未轉為小時。', P=sf(Pw, 2)),
    F(r'Energy used in 15 minutes $=4513.3-4512.7=0.6$ kW h; $P=\dfrac{0.6}{0.25}=@P@$ kW. A multiplies the energy by the time; B multiplies by the time in minutes; D: time not changed to hours.', P=sf(Pw, 2)),
    **figs(meter, [(('晚上 8:00', '8:00 pm'), '045127'), (('晚上 8:15', '8:15 pm'), '045133')])))

# MC33 中：流動充電器 mA h
E = 3.7 * 10 / 1000
Q.append(mc(2,
    r'一個流動充電器的電壓為 3.7 V，容量為 10 000 mA h（即充滿電時可輸出的電荷等於 10 000 mA 的電流流動 1 小時的電荷）。充滿電時它儲存了多少電能？',
    r'A power bank has a voltage of 3.7 V and a capacity of 10 000 mA h (i.e. when fully charged it can deliver the charge carried by a current of 10 000 mA flowing for 1 hour). How much electrical energy does it store when fully charged?',
    sf(E, 3) + ' kW h', [sf(E * 1000, 3) + ' kW h', '$%s$ kW h' % sci(E * KWH, 3), '0.0100 kW h'], 'A',
    F(r'$Q=10\text{ A}\times1\text{ h}$，$E=QV=3.7\times10=37$ W h $=@E@$ kW h（$=@J@$ J）。B 把 W h 當作 kW h；C 是以焦耳計的數值；D 漏乘電壓。', E=sf(E, 3), J=sci(E * KWH, 3)),
    F(r'$Q=10\text{ A}\times1\text{ h}$, $E=QV=3.7\times10=37$ W h $=@E@$ kW h ($=@J@$ J). B takes W h as kW h; C is the value in joules; D omits the voltage.', E=sf(E, 3), J=sci(E * KWH, 3))))

# MC34 中：微波爐與焗爐
p = 1.3
co = 2.0 * 20 / 60 * p
cm = 0.9 * 4 / 60 * p
Q.append(mc(2,
    F(r'翻熱一盒飯，可以用 900 W 的微波爐加熱 4 分鐘，或用 2.0 kW 的焗爐加熱 20 分鐘。' + PRICE_ZH + '每次改用微波爐可節省多少電費？', p='1.3'),
    F(r'A box of rice can be reheated with a 900 W microwave oven for 4 minutes, or with a 2.0 kW oven for 20 minutes. ' + PRICE_EN + ' How much is saved each time by using the microwave oven instead?', p='1.3'),
    D(money(co - cm)), [D(money(cm)), D(money(co)), D(money(co + cm))], 'B',
    F(r'焗爐：$2.0\times\dfrac{20}{60}\times1.3=$ \$@o@；微波爐：$0.9\times\dfrac{4}{60}\times1.3=$ \$@m@；節省 \$@s@。A 是微波爐的電費；C 是焗爐的電費；D 把兩者相加。', o=money(co, 3), m=money(cm, 3), s=money(co - cm)),
    F(r'Oven: $2.0\times\dfrac{20}{60}\times1.3=$ \$@o@; microwave: $0.9\times\dfrac{4}{60}\times1.3=$ \$@m@; saving \$@s@. A is the cost of the microwave oven; C is the cost of the oven; D adds the two.', o=money(co, 3), m=money(cm, 3), s=money(co - cm))))

# MC35 中：即熱式熱水爐一次淋浴
p = 1.25
E = 6.6 * 12 / 60
Q.append(mc(2,
    F(r'一部 6.6 kW 的即熱式電熱水爐供一次淋浴使用 12 分鐘。' + PRICE_ZH + '一次淋浴的電費是多少？', p='1.25'),
    F(r'A 6.6 kW instantaneous electric water heater is used for 12 minutes for one shower. ' + PRICE_EN + ' What is the cost of one shower?', p='1.25'),
    D(money(E * p)), [D(money(6.6 * 12 * p)), D(money(6.6 * p)), D(money(E / p))], 'C',
    F(r'$E=6.6\times\dfrac{12}{60}=@E@$ kW h；電費 $=@E@\times1.25=$ \$@c@。A 時間未轉為小時；B 當作用了 1 小時；D 把電能除以電費率。', E=sf(E, 3), c=money(E * p)),
    F(r'$E=6.6\times\dfrac{12}{60}=@E@$ kW h; cost $=@E@\times1.25=$ \$@c@. A: time not changed to hours; B takes the time as 1 hour; D divides the energy by the rate.', E=sf(E, 3), c=money(E * p))))

# MC36 中：千瓦小時計判斷題
Q.append(mc(2,
    r'以下有關住宅單位的千瓦小時計的陳述，哪些正確？\\(1) 家中正在使用的電器總功率越大，讀數增加得越快。\\(2) 一段時間內讀數的增加，等於這段時間內家中消耗的電能。\\(3) 若家中所有電器都關掉，讀數會變回零。',
    r'Which of the following statements about the kilowatt-hour meter of a flat are correct?\\(1) The larger the total power of the appliances in use, the faster the reading increases.\\(2) The increase in the reading over a period equals the electrical energy consumed in the home in that period.\\(3) If all appliances in the home are switched off, the reading returns to zero.',
    st('12'), [st('1'), st('2'), st('123')], 'D',
    r'讀數是累積的電能 (kW h)：增加的速率等於總功率，所以 (1) 正確；一段時間內讀數的增加就是消耗的電能，(2) 正確。關掉電器後讀數只會停止增加，不會歸零，(3) 錯。',
    r'The reading is the accumulated energy (kW h). It increases at a rate equal to the total power, so (1) is correct; the increase over a period is the energy consumed, so (2) is correct. When all appliances are off, the reading simply stops increasing; it does not return to zero, so (3) is wrong.'))

# MC37 中：\$1 可用多久
p = 1.25
t = 1 / p / 0.04
Q.append(mc(2,
    F(r'' + PRICE_ZH + r'\$1 的電費可供一部 40 W 的電風扇運作多久？', p='1.25'),
    F(r'' + PRICE_EN + r' For how long can a 40 W electric fan operate for an electricity cost of \$1?', p='1.25'),
    (sf(t, 3) + ' 小時', sf(t, 3) + ' hours'),
    [(sf(p / 0.04, 3) + ' 小時', sf(p / 0.04, 3) + ' hours'), ('0.0200 小時', '0.0200 hours'), ('25.0 小時', '25.0 hours')], 'B',
    F(r'\$1 可買 $\dfrac{1}{1.25}=0.80$ kW h；$t=\dfrac{0.80}{0.040}=@t@$ 小時。A 把電費率乘了上去 ($\dfrac{1.25}{0.040}$)；C 功率未轉為 kW；D 漏了電費率。', t=sf(t, 3)),
    F(r'\$1 buys $\dfrac{1}{1.25}=0.80$ kW h; $t=\dfrac{0.80}{0.040}=@t@$ hours. A uses $\dfrac{1.25}{0.040}$ (rate multiplied instead of divided); C: power not changed to kW; D omits the rate.', t=sf(t, 3))))

# MC38 中：E–t 圖求功率
Q.append(mc(2,
    r'下圖顯示兩件電器 P 和 Q 消耗的電能 $E$ 怎樣隨時間 $t$ 改變。P 的功率是多少？',
    r'The figure shows how the electrical energy $E$ consumed by two appliances P and Q varies with time $t$. What is the power of P?',
    '0.50 kW', ['2.0 kW', '8.0 kW', '0.25 kW'], 'C',
    r'功率 = 線的斜率：$P=\dfrac{2.0}{4.0}=0.50$ kW。A 把 $t$ 除以 $E$；B 把 $E$ 乘以 $t$；D 是 Q 的功率 ($\dfrac{1.25}{5.0}$)。',
    r'Power = slope of the line: $P=\dfrac{2.0}{4.0}=0.50$ kW. A divides $t$ by $E$; B multiplies $E$ by $t$; D is the power of Q ($\dfrac{1.25}{5.0}$).',
    **figs(etgraph, [(4.0, 2.0, 'P'), (5.0, 1.25, 'Q')], 6, 0.5, 2.5, 0.25, ('$t$ / h', '$t$ / h'), ('$E$ / kW h', '$E$ / kW h'), g=0.45, xe=2, ye=2)))

# MC39 中：兩件電器同時用
p = 1.4
E = (2.2 + 0.9) * 5 / 60
Q.append(mc(2,
    F(r'一個 2.2 kW 的電熱水壺和一個 0.90 kW 的多士爐同時使用了 5 分鐘。' + PRICE_ZH + '所需電費是多少？', p='1.4'),
    F(r'A 2.2 kW electric kettle and a 0.90 kW toaster are used at the same time for 5 minutes. ' + PRICE_EN + ' What is the cost?', p='1.4'),
    D(money(E * p)), [D(money(3.1 * p)), D(money(3.1 * 5 * p)), D(money(2.2 * 5 / 60 * p))], 'A',
    F(r'總功率 $=2.2+0.90=3.1$ kW；$E=3.1\times\dfrac{5}{60}=@E@$ kW h；電費 $=@E@\times1.4=$ \$@c@。B 當作用了 1 小時；C 時間未轉為小時；D 漏了多士爐。', E=sf(E, 3), c=money(E * p)),
    F(r'Total power $=2.2+0.90=3.1$ kW; $E=3.1\times\dfrac{5}{60}=@E@$ kW h; cost $=@E@\times1.4=$ \$@c@. B takes the time as 1 hour; C: time not changed to hours; D omits the toaster.', E=sf(E, 3), c=money(E * p))))

# MC40 中：表格中哪件電器每日耗電最多
TBL40 = [[('電器', 'Appliance'), ('功率', 'Power'), ('每日使用時間', 'Time used per day')],
         [('電熱水爐', 'Water heater'), '3.0 kW', ('30 分鐘', '30 minutes')],
         [('電腦', 'Computer'), '150 W', ('6 小時', '6 hours')],
         [('四盞 LED 燈', 'Four LED lamps'), ('每盞 10 W', '10 W each'), ('8 小時', '8 hours')],
         [('雪櫃', 'Refrigerator'), '120 W', ('24 小時', '24 hours')]]
e = [3.0 * 0.5, 0.15 * 6, 0.04 * 8, 0.12 * 24]
assert max(e) == e[3]
Q.append(mc(2,
    r'下表列出一個家庭四件電器的資料。哪一件電器每日的電費最高？',
    r'The table gives data of four appliances in a home. Which appliance has the highest daily cost?',
    ('雪櫃', 'The refrigerator'), [('電熱水爐', 'The water heater'), ('電腦', 'The computer'), ('四盞 LED 燈', 'The four LED lamps')], 'D',
    F(r'每日電能：電熱水爐 $3.0\times0.5=@a@$ kW h；電腦 $0.15\times6=@b@$ kW h；LED 燈 $4\times0.010\times8=@c@$ kW h；雪櫃 $0.12\times24=@d@$ kW h。雪櫃功率不大，但全日運作，耗電最多。A 只看功率。', a=sf(e[0], 2), b=sf(e[1], 2), c=sf(e[2], 2), d=sf(e[3], 3)),
    F(r'Daily energy: water heater $3.0\times0.5=@a@$ kW h; computer $0.15\times6=@b@$ kW h; LED lamps $4\times0.010\times8=@c@$ kW h; refrigerator $0.12\times24=@d@$ kW h. The refrigerator has a small power but runs all day, so it uses the most energy. A looks at the power only.', a=sf(e[0], 2), b=sf(e[1], 2), c=sf(e[2], 2), d=sf(e[3], 3)),
    **figs(tbl, TBL40, [2.8, 2.0, 3.0])))

# ---------------- 難 ----------------
# MC41 難：升降機
p, g9 = 1.2, 9.81
Ej = 800 * g9 * 30
Ein = Ej / 0.40
c = Ein / KWH * 200 * p
Q.append(mc(3,
    F(r'一部升降機連乘客的總質量為 800 kg，每次把乘客升高 30 m。升降機摩打的效率為 40%。升降機每日上升 200 次（下降時的耗電可忽略）。' + PRICE_ZH + '每日上升所需的電費是多少？（取 $g=9.81$ m s$^{-2}$）', p='1.2'),
    F(r'A lift with passengers has a total mass of 800 kg and raises the passengers by 30 m on each trip. The efficiency of the lift motor is 40%. The lift goes up 200 times a day (energy used going down is negligible). ' + PRICE_EN + ' What is the daily cost of the upward trips? (Take $g=9.81$ m s$^{-2}$.)', p='1.2'),
    D(money(c)), [D(money(Ein / KWH * p)), D(money(Ej / KWH * 200 * p)), D(money(Ein * 200 / 1e6 * p))], 'C',
    F(r'每次所增加的勢能 $=mgh=800\times9.81\times30=@J@$ J；輸入電能 $=\dfrac{@J@}{0.40}=@I@$ J $=@k@$ kW h。每日電費 $=@k@\times200\times1.2=$ \$@c@。A 只計算了一次；B 忽略了效率；D 把 J 除以 $10^{6}$ 當作 kW h。', J=sci(Ej, 4), I=sci(Ein, 4), k=sf(Ein / KWH, 4), c=money(c)),
    F(r'Gain in p.e. per trip $=mgh=800\times9.81\times30=@J@$ J; electrical energy input $=\dfrac{@J@}{0.40}=@I@$ J $=@k@$ kW h. Daily cost $=@k@\times200\times1.2=$ \$@c@. A: one trip only; B ignores the efficiency; D divides J by $10^{6}$ and takes it as kW h.', J=sci(Ej, 4), I=sci(Ein, 4), k=sf(Ein / KWH, 4), c=money(c))))

# MC42 難：電熱水壺效率
p = 1.3
Ej = 1.2 * 4200 * 75
Ein = Ej / 0.80
c = Ein / KWH * p
Q.append(mc(3,
    F(r'一個電熱水壺把 1.2 kg 的水由 25 °C 加熱至 100 °C，效率為 80%。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$。' + PRICE_ZH + '所需電費是多少？', p='1.3'),
    F(r'An electric kettle heats 1.2 kg of water from 25 °C to 100 °C with an efficiency of 80%. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$. ' + PRICE_EN + ' What is the cost?', p='1.3'),
    D(sf(c, 3)), [D(sf(Ej / KWH * p, 3)), D(sf(Ej * 0.8 / KWH * p, 3)), D(sf(Ein / 1000 * p, 3))], 'B',
    F(r'水吸收的熱 $=1.2\times4200\times75=@J@$ J；輸入電能 $=\dfrac{@J@}{0.80}=@I@$ J $=@k@$ kW h；電費 $=@k@\times1.3=$ \$@c@。A 忽略了效率；C 把熱量乘以 0.80 而不是除以 0.80；D 把 kJ 當作 kW h。', J=sci(Ej, 3), I=sci(Ein, 4), k=sf(Ein / KWH, 4), c=sf(c, 3)),
    F(r'Heat absorbed by water $=1.2\times4200\times75=@J@$ J; electrical energy input $=\dfrac{@J@}{0.80}=@I@$ J $=@k@$ kW h; cost $=@k@\times1.3=$ \$@c@. A ignores the efficiency; C multiplies by 0.80 instead of dividing; D takes kJ as kW h.', J=sci(Ej, 3), I=sci(Ein, 4), k=sf(Ein / KWH, 4), c=sf(c, 3))))

# MC43 難：LED 回本期
p = 1.3
days = 36 / ((0.060 - 0.009) * 5 * p)
Q.append(mc(3,
    F(r'一盞 60 W 的燈泡每日亮 5 小時。把它換成一盞亮度相若的 9 W LED 燈，LED 燈售價 \$36。' + PRICE_ZH + '節省的電費需要多少日才可抵銷 LED 燈的售價？', p='1.3'),
    F(r'A 60 W light bulb is switched on for 5 hours every day. It is replaced by a 9 W LED lamp of similar brightness, which costs \$36. ' + PRICE_EN + ' How many days does it take for the saving in electricity cost to cover the price of the LED lamp?', p='1.3'),
    (sf(days, 3) + ' 日', sf(days, 3) + ' days'),
    [(sf(36 / (0.06 * 5 * p), 3) + ' 日', sf(36 / (0.06 * 5 * p), 3) + ' days'),
     (sf(36 / (0.051 * p), 3) + ' 日', sf(36 / (0.051 * p), 3) + ' days'),
     (sf(36 / (0.051 * 5), 3) + ' 日', sf(36 / (0.051 * 5), 3) + ' days')], 'D',
    F(r'每日節省電能 $=(0.060-0.009)\times5=0.255$ kW h，節省電費 $=0.255\times1.3=$ \$0.3315；日數 $=\dfrac{36}{0.3315}=@d@$ 日。A 未減去 LED 燈本身的耗電；B 漏了每日 5 小時；C 漏了電費率。', d=sf(days, 3)),
    F(r'Energy saved per day $=(0.060-0.009)\times5=0.255$ kW h, saving $=0.255\times1.3=$ \$0.3315; number of days $=\dfrac{36}{0.3315}=@d@$ days. A does not subtract the energy used by the LED lamp; B omits the 5 hours per day; C omits the rate.', d=sf(days, 3))))

# MC44 難：電熱水爐恆溫器
p = 1.3
E = 175.5 / p
tmin = E / 30 / 3.0 * 60
Q.append(mc(3,
    F(r'一部 3.0 kW 的電熱水爐裝有恆溫器，發熱元件只在部分時間開啟。電熱水爐 30 日的電費為 \$175.50。' + PRICE_ZH + '平均每日發熱元件開啟多少分鐘？', p='1.3'),
    F(r'A 3.0 kW electric water heater has a thermostat, so its heating element is on for only part of the time. The cost of the water heater for 30 days is \$175.50. ' + PRICE_EN + ' On average, for how many minutes a day is the heating element on?', p='1.3'),
    (sf(tmin, 2) + ' 分鐘', sf(tmin, 2) + ' minutes'),
    [(sf(E / 3.0 * 60, 4) + ' 分鐘', sf(E / 3.0 * 60, 4) + ' minutes'),
     (sf(175.5 / 30 / 3.0 * 60, 3) + ' 分鐘', sf(175.5 / 30 / 3.0 * 60, 3) + ' minutes'),
     (sf(175.5 * p / 30 / 3.0 * 60, 3) + ' 分鐘', sf(175.5 * p / 30 / 3.0 * 60, 3) + ' minutes')], 'A',
    F(r'30 日電能 $=\dfrac{175.50}{1.3}=135$ kW h；每日 $=4.5$ kW h；每日開啟時間 $=\dfrac{4.5}{3.0}=1.5$ h $=@t@$ 分鐘。B 未除以 30 日；C 漏了電費率；D 把電費乘以電費率。', t=sf(tmin, 2)),
    F(r'Energy in 30 days $=\dfrac{175.50}{1.3}=135$ kW h; per day $=4.5$ kW h; time on per day $=\dfrac{4.5}{3.0}=1.5$ h $=@t@$ minutes. B is not divided by 30 days; C omits the rate; D multiplies the cost by the rate.', t=sf(tmin, 2))))

# MC45 難：兩個元件串聯 / 並聯
p = 1.2
Rr = 40.0
Ppar = 2 * 220 ** 2 / Rr
Pser = 220 ** 2 / (2 * Rr)
dc = (Ppar - Pser) / 1000 * 2 * p
Q.append(mc(3,
    F(r'一部電暖爐有兩個相同的發熱元件，每個電阻為 40 $\Omega$。在「高」檔，兩個元件並聯接到 220 V 電源；在「低」檔，兩個元件串聯接到 220 V 電源。' + PRICE_ZH + '使用「高」檔 2 小時比使用「低」檔 2 小時多付多少電費？', p='1.2'),
    F(r'An electric heater has two identical heating elements, each of resistance 40 $\Omega$. On the ‘high’ setting, the two elements are connected in parallel to a 220 V supply; on the ‘low’ setting, they are connected in series to the 220 V supply. ' + PRICE_EN + ' How much more does it cost to use the ‘high’ setting for 2 hours than the ‘low’ setting for 2 hours?', p='1.2'),
    D(money(dc)), [D(money(Pser / 1000 * 2 * p)), D(money(Ppar / 1000 * 2 * p)), D(money(dc / 2))], 'C',
    F(r'並聯：$R=20\ \Omega$，$P=\dfrac{220^2}{20}=@a@$ W；串聯：$R=80\ \Omega$，$P=\dfrac{220^2}{80}=@b@$ W。多付 $=(2.42-0.605)\times2\times1.2=$ \$@c@。A 是「低」檔的電費；B 是「高」檔的電費；D 只計算了 1 小時。', a=sf(Ppar, 4), b=sf(Pser, 3), c=money(dc)),
    F(r'Parallel: $R=20\ \Omega$, $P=\dfrac{220^2}{20}=@a@$ W; series: $R=80\ \Omega$, $P=\dfrac{220^2}{80}=@b@$ W. Extra cost $=(2.42-0.605)\times2\times1.2=$ \$@c@. A is the cost of the ‘low’ setting; B is the cost of the ‘high’ setting; D: 1 hour only.', a=sf(Ppar, 4), b=sf(Pser, 3), c=money(dc))))

# MC46 難：由千瓦小時計推算電熱水壺使用時間
dE = 5637.0 - 5631.8
tk = (dE - 1.5 * 2 - 0.3 * 2) / 2.2 * 60
Q.append(mc(3,
    r'一個家庭在晚上 7:00 至 9:00 期間，冷氣機 (1.5 kW) 一直開着，雪櫃的平均功率為 0.30 kW，此外只用過一個 2.2 kW 的電熱水壺。下圖顯示千瓦小時計在晚上 7:00 和 9:00 的讀數（灰底數字是小數點後第一位）。電熱水壺共使用了多少分鐘？',
    r'In a home between 7:00 pm and 9:00 pm, an air-conditioner (1.5 kW) is on all the time and the refrigerator has an average power of 0.30 kW; apart from these, only a 2.2 kW electric kettle is used. The figure shows the readings of the kilowatt-hour meter at 7:00 pm and 9:00 pm (the digit on the grey background is the first decimal place). For how many minutes in total is the kettle used?',
    (sf(tk, 3) + ' 分鐘', sf(tk, 3) + ' minutes'),
    [(sf((dE - 3.0) / 2.2 * 60, 3) + ' 分鐘', sf((dE - 3.0) / 2.2 * 60, 3) + ' minutes'),
     (sf(dE / 2.2 * 60, 3) + ' 分鐘', sf(dE / 2.2 * 60, 3) + ' minutes'),
     (sf((dE - 0.6) / 2.2 * 60, 3) + ' 分鐘', sf((dE - 0.6) / 2.2 * 60, 3) + ' minutes')], 'B',
    F(r'總電能 $=5637.0-5631.8=5.2$ kW h；冷氣機 $1.5\times2=3.0$ kW h，雪櫃 $0.30\times2=0.60$ kW h；電熱水壺 $=5.2-3.0-0.60=1.6$ kW h；$t=\dfrac{1.6}{2.2}$ h $=@t@$ 分鐘。A 漏了雪櫃；C 把全部電能都當作電熱水壺所用；D 漏了冷氣機。', t=sf(tk, 3)),
    F(r'Total energy $=5637.0-5631.8=5.2$ kW h; air-conditioner $1.5\times2=3.0$ kW h, refrigerator $0.30\times2=0.60$ kW h; kettle $=5.2-3.0-0.60=1.6$ kW h; $t=\dfrac{1.6}{2.2}$ h $=@t@$ minutes. A omits the refrigerator; C takes all the energy as used by the kettle; D omits the air-conditioner.', t=sf(tk, 3)),
    **figs(meter, [(('晚上 7:00', '7:00 pm'), '056318'), (('晚上 9:00', '9:00 pm'), '056370')])))

# MC47 難：電動車與汽油車
ev = 0.16 * 1000 * 1.4
pet = 1000 / 12 * 22
Q.append(mc(3,
    r'一部電動車每行駛 1 km 消耗 0.16 kW h 電能，每 kW h 電能的電費為 \$1.4。一部汽油車每公升汽油可行駛 12 km，汽油每公升 \$22。行駛 1000 km，使用電動車比汽油車可節省多少燃料費？（假設充電時沒有能量損失）',
    r'An electric car uses 0.16 kW h of electrical energy per km, and electrical energy costs \$1.4 per kW h. A petrol car travels 12 km on each litre of petrol, and petrol costs \$22 per litre. For a journey of 1000 km, how much is saved on fuel cost by using the electric car instead of the petrol car? (Assume no energy is lost during charging.)',
    D(money(pet - ev, 0)), [D(money(pet, 0)), D(money(ev, 0)), D(money(pet + ev, 0))], 'D',
    F(r'電動車：$0.16\times1000\times1.4=$ \$@e@；汽油車：$\dfrac{1000}{12}\times22=$ \$@p@；節省 $\approx$ \$@s@。A 是汽油車的燃料費；B 是電動車的電費；C 把兩者相加。', e=money(ev, 0), p=money(pet, 0), s=money(pet - ev, 0)),
    F(r'Electric car: $0.16\times1000\times1.4=$ \$@e@; petrol car: $\dfrac{1000}{12}\times22=$ \$@p@; saving $\approx$ \$@s@. A is the fuel cost of the petrol car; B is the electricity cost of the electric car; C adds the two.', e=money(ev, 0), p=money(pet, 0), s=money(pet - ev, 0))))

# MC48 難：分段收費反求用電量
bill = 582
E = 300 + (bill - 300 * 1.10) / 1.40
Q.append(mc(3,
    r'某地的電費分段收費：每月首 300 kW h 電能每 kW h \$1.10，超過 300 kW h 的部分每 kW h \$1.40。一個家庭某月的電費為 \$582。這個家庭在這個月消耗了多少電能？',
    r'In a place, electricity is charged in blocks: the first 300 kW h each month costs \$1.10 per kW h, and any energy beyond 300 kW h costs \$1.40 per kW h. A family’s bill for a month is \$582. How much electrical energy did the family consume in this month?',
    sf(E, 3) + ' kW h', [sf(bill / 1.10, 3) + ' kW h', sf(bill / 1.40, 3) + ' kW h', sf(E - 300, 3) + ' kW h'], 'C',
    F(r'首 300 kW h 的電費 $=300\times1.10=$ \$330；餘下 \$252 屬第二段：$\dfrac{252}{1.40}=180$ kW h；總電能 $=300+180=@E@$ kW h。A 全部用較低收費率；B 全部用較高收費率；D 漏了首 300 kW h。', E=sf(E, 3)),
    F(r'Cost of the first 300 kW h $=300\times1.10=$ \$330; the remaining \$252 is in the second block: $\dfrac{252}{1.40}=180$ kW h; total energy $=300+180=@E@$ kW h. A uses the lower rate for all; B uses the higher rate for all; D leaves out the first 300 kW h.', E=sf(E, 3))))

# MC49 難：兩盞燈串聯
p = 1.3
R1, R2 = 220 ** 2 / 100, 220 ** 2 / 25
Ps = 220 ** 2 / (R1 + R2)
c = Ps / 1000 * 10 * p
Q.append(mc(3,
    F(r'兩盞燈泡分別標有「220 V，100 W」和「220 V，25 W」。把它們串聯後接到 220 V 電源，亮了 10 小時。假設燈泡的電阻不變。' + PRICE_ZH + '所需電費是多少？', p='1.3'),
    F(r'Two light bulbs are marked ‘220 V, 100 W’ and ‘220 V, 25 W’ respectively. They are connected in series to a 220 V supply and lit for 10 hours. Assume the resistances of the bulbs are constant. ' + PRICE_EN + ' What is the cost?', p='1.3'),
    D(money(c)), [D(money(0.125 * 10 * p)), D(money(0.025 * 10 * p)), D(money(0.1 * 10 * p))], 'A',
    F(r'$R_1=\dfrac{220^2}{100}=@a@\ \Omega$，$R_2=\dfrac{220^2}{25}=@b@\ \Omega$；串聯總功率 $=\dfrac{220^2}{@a@+@b@}=@P@$ W；電費 $=0.020\times10\times1.3=$ \$@c@。B 把兩個額定功率相加；C、D 只用了其中一盞燈的額定功率。串聯時每盞燈的電壓都小於 220 V，不會以額定功率運作。', a=sf(R1, 3), b=sf(R2, 4), P=sf(Ps, 2), c=money(c)),
    F(r'$R_1=\dfrac{220^2}{100}=@a@\ \Omega$, $R_2=\dfrac{220^2}{25}=@b@\ \Omega$; total power in series $=\dfrac{220^2}{@a@+@b@}=@P@$ W; cost $=0.020\times10\times1.3=$ \$@c@. B adds the two rated powers; C and D use the rated power of one bulb only. In series each bulb has less than 220 V across it, so neither works at its rated power.', a=sf(R1, 3), b=sf(R2, 4), P=sf(Ps, 2), c=money(c))))

# MC50 難：電動車分時充電
pk, op = 1.6, 0.9
Ek, Pc = 36, 7.0
Epk = Pc * 2
c = Epk * pk + (Ek - Epk) * op
Q.append(mc(3,
    r'一部電動車需要充入 36 kW h 電能，家用充電器以 7.0 kW 的固定功率充電。電力公司在晚上 11:00 前每 kW h 收費 \$1.6，晚上 11:00 至翌日早上 7:00 每 kW h 收費 \$0.9。車主在晚上 9:00 開始充電，直至充滿。所需電費是多少？（假設充電時沒有能量損失）',
    r'An electric car needs 36 kW h of electrical energy. A home charger charges it at a constant power of 7.0 kW. The power company charges \$1.6 per kW h before 11:00 pm and \$0.9 per kW h from 11:00 pm to 7:00 am the next morning. The owner starts charging at 9:00 pm and charges until full. What is the cost? (Assume no energy is lost during charging.)',
    D(money(c)), [D(money(Ek * pk)), D(money(Ek * op)), D(money(Epk * op + (Ek - Epk) * pk))], 'B',
    F(r'充電時間 $=\dfrac{36}{7.0}\approx5.1$ h，在早上 7:00 前完成。晚上 9:00 至 11:00：$7.0\times2=14$ kW h，電費 $14\times1.6=$ \$22.40；其餘 $36-14=22$ kW h，電費 $22\times0.9=$ \$19.80；總電費 \$@c@。A 全部用日間收費率；C 全部用夜間收費率；D 把兩個收費率調轉。', c=money(c)),
    F(r'Charging time $=\dfrac{36}{7.0}\approx5.1$ h, finishing before 7:00 am. From 9:00 pm to 11:00 pm: $7.0\times2=14$ kW h, cost $14\times1.6=$ \$22.40; the remaining $36-14=22$ kW h costs $22\times0.9=$ \$19.80; total \$@c@. A uses the higher rate for all; C uses the lower rate for all; D swaps the two rates.', c=money(c))))

# =====================================================================
# SQ（易 9、中 15、難 6）
# =====================================================================

# SQ1 易：電熱水壺銘牌
p = 1.3
I = 1800 / 220
Ed = 1.8 * 5 / 60 * 4
c = Ed * 30 * p
Q.append(sq(1,
    r'下圖所示為一個電熱水壺的銘牌。電熱水壺每次使用 5 分鐘，每日使用 4 次。每 kW h 電能的電費為 \$1.3。',
    r'The figure shows the rating plate of an electric kettle. The kettle is used for 5 minutes each time and 4 times a day. Electrical energy costs \$1.3 per kW h.',
    [P(2, 2, r'求電熱水壺正常運作時的電流。', r'Find the current in the kettle when it works normally.',
       F(r'$I=\dfrac{P}{V}=\dfrac{1800}{220}$ \quad 1M\\$=@I@$ A \quad 1A', I=sf(I, 3)),
       F(r'$I=\dfrac{P}{V}=\dfrac{1800}{220}$ \quad 1M\\$=@I@$ A \quad 1A', I=sf(I, 3)), '1M+1A'),
     P(2, 2, r'求電熱水壺每日消耗的電能，以 kW h 表示。', r'Find the electrical energy consumed by the kettle each day, in kW h.',
       F(r'$E=1.8\times\dfrac{5}{60}\times4$ \quad 1M\\$=@E@$ kW h \quad 1A', E=sf(Ed, 2)),
       F(r'$E=1.8\times\dfrac{5}{60}\times4$ \quad 1M\\$=@E@$ kW h \quad 1A', E=sf(Ed, 2)), '1M+1A'),
     P(2, 2, r'求使用電熱水壺 30 日的電費。', r'Find the cost of using the kettle for 30 days.',
       F(r'電費 $=0.60\times30\times1.3$ \quad 1M\\$=$ \$@c@ \quad 1A', c=money(c)),
       F(r'Cost $=0.60\times30\times1.3$ \quad 1M\\$=$ \$@c@ \quad 1A', c=money(c)), '1M+1A')],
    **figs(plate, [('電熱水壺', 'Electric kettle'), r'220 V $\sim$ 50 Hz', '1800 W'])))

# SQ2 易：千瓦小時計
p = 1.22
E = 24105.9 - 23708.5
Q.append(sq(1,
    r'下圖顯示某住宅單位的千瓦小時計在 5 月 1 日和 6 月 1 日的讀數。灰底數字是小數點後第一位。每 kW h 電能的電費為 \$1.22。',
    r'The figure shows the readings of the kilowatt-hour meter of a flat on 1 May and 1 June. The digit on the grey background is the first decimal place. Electrical energy costs \$1.22 per kW h.',
    [P(1, 1, r'求這個月內消耗的電能，以 kW h 表示。', r'Find the electrical energy consumed in this month, in kW h.',
       F(r'$24105.9-23708.5=@E@$ kW h \quad 1A', E=sf(E, 4)), F(r'$24105.9-23708.5=@E@$ kW h \quad 1A', E=sf(E, 4)), '1A'),
     P(2, 2, r'把 (a) 的答案換算為焦耳。', r'Convert the answer to (a) into joules.',
       F(r'$@E@\times3.6\times10^{6}$ \quad 1M\\$=@J@$ J \quad 1A', E=sf(E, 4), J=sci(E * KWH, 3)),
       F(r'$@E@\times3.6\times10^{6}$ \quad 1M\\$=@J@$ J \quad 1A', E=sf(E, 4), J=sci(E * KWH, 3)), '1M+1A'),
     P(2, 2, r'求這個月的電費。', r'Find the electricity cost for this month.',
       F(r'電費 $=@E@\times1.22$ \quad 1M\\$=$ \$@c@ \quad 1A', E=sf(E, 4), c=money(E * p)),
       F(r'Cost $=@E@\times1.22$ \quad 1M\\$=$ \$@c@ \quad 1A', E=sf(E, 4), c=money(E * p)), '1M+1A')],
    **figs(meter, [(('5 月 1 日', '1 May'), '237085'), (('6 月 1 日', '1 June'), '241059')])))

# SQ3 易：表格
p = 1.2
ef, el, et = 0.05 * 8, 3 * 0.012 * 6, 0.09 * 5
tot = ef + el + et
TBL3 = [[('電器', 'Appliance'), ('功率', 'Power'), ('每日使用時間', 'Time used per day')],
        [('電風扇', 'Electric fan'), '50 W', ('8 小時', '8 hours')],
        [('三盞燈', 'Three lamps'), ('每盞 12 W', '12 W each'), ('6 小時', '6 hours')],
        [('電視機', 'Television'), '90 W', ('5 小時', '5 hours')]]
Q.append(sq(1,
    r'下表列出一個房間內三件電器的資料。每 kW h 電能的電費為 \$1.2。',
    r'The table gives data of three appliances in a room. Electrical energy costs \$1.2 per kW h.',
    [P(1, 1, r'求電風扇每日消耗的電能，以 kW h 表示。', r'Find the electrical energy consumed by the electric fan each day, in kW h.',
       F(r'$0.050\times8=@a@$ kW h \quad 1A', a=sf(ef, 2)), F(r'$0.050\times8=@a@$ kW h \quad 1A', a=sf(ef, 2)), '1A'),
     P(2, 2, r'求三件電器每日合共消耗的電能。', r'Find the total electrical energy consumed by the three appliances each day.',
       F(r'$0.40+3\times0.012\times6+0.090\times5$ \quad 1M\\$=@t@$ kW h \quad 1A', t=sf(tot, 4)),
       F(r'$0.40+3\times0.012\times6+0.090\times5$ \quad 1M\\$=@t@$ kW h \quad 1A', t=sf(tot, 4)), '1M+1A'),
     P(2, 2, r'求使用這三件電器 30 日的電費。', r'Find the cost of using the three appliances for 30 days.',
       F(r'電費 $=@t@\times30\times1.2$ \quad 1M\\$=$ \$@c@ \quad 1A', t=sf(tot, 4), c=money(tot * 30 * p)),
       F(r'Cost $=@t@\times30\times1.2$ \quad 1M\\$=$ \$@c@ \quad 1A', t=sf(tot, 4), c=money(tot * 30 * p)), '1M+1A')],
    **figs(tbl, TBL3, [2.4, 1.8, 3.0])))

# SQ4 中：洗衣機 P–t 圖
p = 1.3
eh, ew, es = 2.0 * 15 / 60, 0.3 * 40 / 60, 0.6 * 10 / 60
ew_tot = eh + ew + es
Q.append(sq(2,
    r'下圖顯示一部洗衣機在一次洗衣程序中取用的功率 $P$ 怎樣隨時間 $t$ 改變。程序分為三個階段：把水加熱、洗滌和脫水。每 kW h 電能的電費為 \$1.3。',
    r'The figure shows how the power $P$ taken by a washing machine varies with time $t$ during one washing programme. The programme has three stages: heating the water, washing and spinning. Electrical energy costs \$1.3 per kW h.',
    [P(2, 2, r'求加熱階段消耗的電能，以 kW h 表示。', r'Find the electrical energy consumed in the heating stage, in kW h.',
       F(r'$E=2.0\times\dfrac{15}{60}$ \quad 1M\\$=@a@$ kW h \quad 1A', a=sf(eh, 2)),
       F(r'$E=2.0\times\dfrac{15}{60}$ \quad 1M\\$=@a@$ kW h \quad 1A', a=sf(eh, 2)), '1M+1A'),
     P(2, 2, r'求一次洗衣程序消耗的總電能。', r'Find the total electrical energy consumed in one washing programme.',
       F(r'$0.50+0.30\times\dfrac{40}{60}+0.60\times\dfrac{10}{60}$ \quad 1M\\$=@t@$ kW h \quad 1A', t=sf(ew_tot, 2)),
       F(r'$0.50+0.30\times\dfrac{40}{60}+0.60\times\dfrac{10}{60}$ \quad 1M\\$=@t@$ kW h \quad 1A', t=sf(ew_tot, 2)), '1M+1A'),
     P(1, 1, r'這個家庭每月用這程序洗衣 12 次。求每月的電費。', r'The family uses this programme 12 times a month. Find the monthly cost.',
       F(r'$0.80\times12\times1.3=$ \$@c@ \quad 1A', c=money(ew_tot * 12 * p)), F(r'$0.80\times12\times1.3=$ \$@c@ \quad 1A', c=money(ew_tot * 12 * p)), '1A'),
     P(2, 2, r'建議一個可以減少洗衣電費的方法，並以圖中數據解釋。', r'Suggest one way to reduce the cost of washing and explain using the data in the graph.',
       r'用冷水洗衣（不加熱水）\quad 1\\加熱階段消耗 0.50 kW h，佔總電能的大部分（超過一半），省去這階段可大幅減少電費 \quad 1',
       r'Wash with cold water (no heating of water) \quad 1\\The heating stage uses 0.50 kW h, which is most (over half) of the total energy, so skipping it greatly reduces the cost \quad 1', '1+1')],
    **figs(ptgraph, [(0, 15, 2.0), (15, 55, 0.3), (55, 65, 0.6)], 70, 5, 2.5, 0.25,
           ('$t$ / 分鐘', '$t$ / min'), ('$P$ / kW', '$P$ / kW'), g=0.4, xe=2, ye=2,
           notes=[(7.5, 2.25, ('加熱', 'heating')), (35, 0.55, ('洗滌', 'washing')), (60, 0.85, ('脫水', 'spin'))])))

# SQ5 中：慳電膽與 LED 燈泡
p = 1.3
H = 25000
n_cfl = math.ceil(H / 8000)
c_cfl = n_cfl * 25 + 0.014 * H * p
c_led = 60 + 0.009 * H * p
TBL5 = [[('燈泡', 'Lamp'), ('功率', 'Power'), ('壽命', 'Lifetime'), ('售價', 'Price')],
        [('慳電膽', 'CFL'), '14 W', ('8000 小時', '8000 h'), r'\$25'],
        [('LED 燈泡', 'LED lamp'), '9 W', ('25 000 小時', '25 000 h'), r'\$60']]
Q.append(sq(2,
    r'下表比較兩種亮度相若的燈泡。每 kW h 電能的電費為 \$1.3。考慮燈泡共使用 25 000 小時。',
    r'The table compares two types of lamps of similar brightness. (CFL: compact fluorescent lamp.) Electrical energy costs \$1.3 per kW h. Consider a total time of use of 25 000 hours.',
    [P(2, 2, r'求 LED 燈泡在 25 000 小時內消耗的電能，以 kW h 表示。', r'Find the electrical energy consumed by the LED lamp in 25 000 hours, in kW h.',
       r'$E=0.009\times25\,000$ \quad 1M\\$=225$ kW h \quad 1A', r'$E=0.009\times25\,000$ \quad 1M\\$=225$ kW h \quad 1A', '1M+1A'),
     P(3, 4, r'分別求使用兩種燈泡 25 000 小時的總支出（燈泡售價加電費）。', r'Find the total expense (price of lamps plus electricity cost) of using each type of lamp for 25 000 hours.',
       F(r'慳電膽：需要 $\dfrac{25\,000}{8000}=3.125$，即要買 @n@ 個 \quad 1M\\總支出 $=@n@\times25+0.014\times25\,000\times1.3=$ \$@a@ \quad 1A\\LED：$60+225\times1.3=$ \$@b@ \quad 1A', n=n_cfl, a=money(c_cfl), b=money(c_led)),
       F(r'CFL: $\dfrac{25\,000}{8000}=3.125$, so @n@ lamps must be bought \quad 1M\\Total $=@n@\times25+0.014\times25\,000\times1.3=$ \$@a@ \quad 1A\\LED: $60+225\times1.3=$ \$@b@ \quad 1A', n=n_cfl, a=money(c_cfl), b=money(c_led)), '1M+1A+1A'),
     P(1, 2, r'雖然 LED 燈泡售價較高，試解釋為何選用 LED 燈泡較化算。', r'Although the LED lamp is more expensive, explain why choosing it is more economical.',
       r'LED 燈泡功率較低（電費較少）而且壽命較長（不用多次更換），所以 25 000 小時的總支出較少。\quad 1',
       r'The LED lamp has a lower power (less electricity cost) and a longer lifetime (fewer replacements), so the total expense over 25 000 hours is less. \quad 1', '1')],
    **figs(tbl, TBL5, [2.2, 1.4, 2.2, 1.4])))

# SQ6 中：待機耗電
p = 1.3
sb = [(('電視機', 'Television'), 1.2, 20), (('機頂盒', 'Set-top box'), 8.0, 22), (('微波爐（時鐘顯示）', 'Microwave oven (clock)'), 2.5, 23.5), (('遊戲機', 'Game console'), 10.0, 21)]
Ed = sum(w * h for _, w, h in sb) / 1000
TBL6 = [[('電器', 'Appliance'), ('待機功率', 'Standby power'), ('每日待機時間', 'Standby time per day')]] + \
       [[n, '%s W' % sf(w, 2), ('%s 小時' % ('%g' % h), '%g h' % h)] for n, w, h in sb]
Q.append(sq(2,
    r'很多電器關掉後仍處於待機狀態，繼續消耗電能。下表列出某家庭四件電器的待機資料。每 kW h 電能的電費為 \$1.3。',
    r'Many appliances stay on standby after being switched off and keep consuming electrical energy. The table gives standby data of four appliances in a home. Electrical energy costs \$1.3 per kW h.',
    [P(2, 3, r'求四件電器每日待機合共消耗的電能，以 kW h 表示。', r'Find the total electrical energy consumed per day by the four appliances on standby, in kW h.',
       F(r'$\dfrac{1.2\times20+8.0\times22+2.5\times23.5+10\times21}{1000}$ \quad 1M\\$=@E@$ kW h \quad 1A', E=sf(Ed, 3)),
       F(r'$\dfrac{1.2\times20+8.0\times22+2.5\times23.5+10\times21}{1000}$ \quad 1M\\$=@E@$ kW h \quad 1A', E=sf(Ed, 3)), '1M+1A'),
     P(2, 2, r'求一年（365 日）的待機電費。', r'Find the standby cost for a year (365 days).',
       F(r'$@E@\times365\times1.3$ \quad 1M\\$=$ \$@c@ \quad 1A', E=sf(Ed, 5), c=money(Ed * 365 * p)),
       F(r'$@E@\times365\times1.3$ \quad 1M\\$=$ \$@c@ \quad 1A', E=sf(Ed, 5), c=money(Ed * 365 * p)), '1M+1A'),
     P(1, 2, r'建議一個減少待機耗電的方法，並指出哪兩件電器最值得這樣做。', r'Suggest one way to reduce the standby energy consumption, and state which two appliances it is most worth doing for.',
       r'不用時在插座關掉電源（或拔掉插頭）；遊戲機和機頂盒的待機耗電最多。\quad 1',
       r'Switch off at the socket (or unplug) when not in use; the game console and the set-top box use the most standby energy. \quad 1', '1')],
    **figs(tbl, TBL6, [3.6, 2.8, 3.4])))

# SQ7 中：分段收費
c1 = 350 * 1.05
c2 = 400 * 1.05 + 600 * 1.30 + 200 * 1.60
TBL7 = [[('每月用電量', 'Monthly consumption'), ('每 kW h 的電費', 'Cost per kW h')],
        [('首 400 kW h', 'First 400 kW h'), r'\$1.05'],
        [('其後 600 kW h', 'Next 600 kW h'), r'\$1.30'],
        [('超過 1000 kW h 的部分', 'Beyond 1000 kW h'), r'\$1.60']]
Q.append(sq(2,
    r'某電力公司以下表的分段方式收取電費。每個收費率只適用於該段內的電能。',
    r'A power company charges electricity in blocks as shown in the table. Each rate applies only to the energy within its block.',
    [P(1, 1, r'某家庭一個月用了 350 kW h 電能。求電費。', r'A family uses 350 kW h in a month. Find the bill.',
       F(r'$350\times1.05=$ \$@a@ \quad 1A', a=money(c1)), F(r'$350\times1.05=$ \$@a@ \quad 1A', a=money(c1)), '1A'),
     P(2, 3, r'另一家庭一個月用了 1200 kW h 電能。求電費。', r'Another family uses 1200 kW h in a month. Find the bill.',
       F(r'$400\times1.05+600\times1.30+200\times1.60$ \quad 1M\\$=$ \$@b@ \quad 1A', b=money(c2)),
       F(r'$400\times1.05+600\times1.30+200\times1.60$ \quad 1M\\$=$ \$@b@ \quad 1A', b=money(c2)), '1M+1A'),
     P(2, 2, r'求 (b) 中家庭每 kW h 的平均電費，並解釋這種收費方式如何鼓勵市民節約能源。', r'Find the average cost per kW h for the family in (b), and explain how this way of charging encourages people to save energy.',
       F(r'平均 $=\dfrac{@b@}{1200}=$ \$@m@ \quad 1A\\用電越多，額外用電的收費率越高（平均電費亦越高），所以減少用電可以大幅節省電費。\quad 1', b=money(c2), m=money(c2 / 1200, 2)),
       F(r'Average $=\dfrac{@b@}{1200}=$ \$@m@ \quad 1A\\The more energy used, the higher the rate for the extra energy (and the higher the average cost), so using less energy saves a lot of money. \quad 1', b=money(c2), m=money(c2 / 1200, 2)), '1A+1')],
    **figs(tbl, TBL7, [4.0, 2.6])))

# SQ8 難：電熱水壺效率
p = 1.3
Ein = 2200 * 180
Ew = 1.0 * 4200 * 78
eff = Ew / Ein
Q.append(sq(3,
    r'一名學生用一個標有「220 V，2200 W」的電熱水壺把 1.0 kg 的水由 22 °C 加熱至 100 °C，需時 3.0 分鐘。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$。每 kW h 電能的電費為 \$1.3。',
    r'A student uses an electric kettle marked ‘220 V, 2200 W’ to heat 1.0 kg of water from 22 °C to 100 °C. It takes 3.0 minutes. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$. Electrical energy costs \$1.3 per kW h.',
    [P(2, 2, r'求電熱水壺在 3.0 分鐘內消耗的電能。', r'Find the electrical energy consumed by the kettle in 3.0 minutes.',
       F(r'$E=Pt=2200\times(3.0\times60)$ \quad 1M\\$=@E@$ J \quad 1A', E=sci(Ein, 3)),
       F(r'$E=Pt=2200\times(3.0\times60)$ \quad 1M\\$=@E@$ J \quad 1A', E=sci(Ein, 3)), '1M+1A'),
     P(2, 2, r'求水吸收的熱量。', r'Find the heat absorbed by the water.',
       F(r'$Q=mc\Delta T=1.0\times4200\times(100-22)$ \quad 1M\\$=@Q@$ J \quad 1A', Q=sci(Ew, 3)),
       F(r'$Q=mc\Delta T=1.0\times4200\times(100-22)$ \quad 1M\\$=@Q@$ J \quad 1A', Q=sci(Ew, 3)), '1M+1A'),
     P(2, 2, r'求電熱水壺的效率，並提出一個原因解釋為何效率少於 100%。', r'Find the efficiency of the kettle and give one reason why it is less than 100%.',
       F(r'效率 $=\dfrac{@Q@}{@E@}\times100\%=@e@\%$ \quad 1A\\部分熱量用來加熱水壺本身，或散失到周圍的空氣中。\quad 1', Q=sci(Ew, 3), E=sci(Ein, 3), e=sf(eff * 100, 3)),
       F(r'Efficiency $=\dfrac{@Q@}{@E@}\times100\%=@e@\%$ \quad 1A\\Some heat is used to heat the kettle itself or is lost to the surrounding air. \quad 1', Q=sci(Ew, 3), E=sci(Ein, 3), e=sf(eff * 100, 3)), '1A+1'),
     P(2, 2, r'求每次這樣煲水的電費。', r'Find the cost of each such boiling.',
       F(r'$E=\dfrac{@E@}{3.6\times10^{6}}=@k@$ kW h \quad 1M\\電費 $=@k@\times1.3=$ \$@c@ \quad 1A', E=sci(Ein, 3), k=sf(Ein / KWH, 2), c=sf(Ein / KWH * p, 3)),
       F(r'$E=\dfrac{@E@}{3.6\times10^{6}}=@k@$ kW h \quad 1M\\Cost $=@k@\times1.3=$ \$@c@ \quad 1A', E=sci(Ein, 3), k=sf(Ein / KWH, 2), c=sf(Ein / KWH * p, 3)), '1M+1A')]))

# SQ9 中：定頻與變頻冷氣機
p = 1.4
ex = 1.5 * 8 * 0.6
ey = 0.65 * 8
Q.append(sq(2,
    r'冷氣機 X 是定頻冷氣機，壓縮機運作時功率為 1.5 kW，由於恆溫器的作用，壓縮機只在 60% 的時間運作。冷氣機 Y 是變頻冷氣機，壓縮機一直運作，平均功率為 0.65 kW。兩部冷氣機的製冷效果相同，每晚都開 8 小時。每 kW h 電能的電費為 \$1.4。',
    r'Air-conditioner X is a fixed-speed type. Its compressor takes 1.5 kW when running and, because of the thermostat, runs for only 60% of the time. Air-conditioner Y is an inverter type. Its compressor runs all the time with an average power of 0.65 kW. Both give the same cooling and are each switched on for 8 hours every night. Electrical energy costs \$1.4 per kW h.',
    [P(2, 2, r'求 X 每晚消耗的電能。', r'Find the electrical energy consumed by X each night.',
       F(r'$E_X=1.5\times(8\times0.60)$ \quad 1M\\$=@a@$ kW h \quad 1A', a=sf(ex, 2)),
       F(r'$E_X=1.5\times(8\times0.60)$ \quad 1M\\$=@a@$ kW h \quad 1A', a=sf(ex, 2)), '1M+1A'),
     P(1, 1, r'求 Y 每晚消耗的電能。', r'Find the electrical energy consumed by Y each night.',
       F(r'$E_Y=0.65\times8=@b@$ kW h \quad 1A', b=sf(ey, 2)), F(r'$E_Y=0.65\times8=@b@$ kW h \quad 1A', b=sf(ey, 2)), '1A'),
     P(2, 2, r'一個夏季共有 120 晚使用冷氣機。用 Y 代替 X，一個夏季可節省多少電費？', r'The air-conditioner is used on 120 nights in a summer. How much is saved in a summer by using Y instead of X?',
       F(r'節省 $=(7.2-5.2)\times120\times1.4$ \quad 1M\\$=$ \$@s@ \quad 1A', s=money((ex - ey) * 120 * p)),
       F(r'Saving $=(7.2-5.2)\times120\times1.4$ \quad 1M\\$=$ \$@s@ \quad 1A', s=money((ex - ey) * 120 * p)), '1M+1A')]))

# SQ10 中：電動車家用充電與快速充電
Eb = 60 * (0.80 - 0.20)
th = Eb / 7.2
tf = Eb / 50 * 60
ch, cf = Eb * 1.3, Eb * 4.5
Q.append(sq(2,
    r'一部電動車的電池充滿時儲存 60 kW h 電能。車主把電池由 20% 充至 80%。家用充電器的功率為 7.2 kW，每 kW h 電費 \$1.3；公眾快速充電器的功率為 50 kW，每 kW h 收費 \$4.5。假設充電時沒有能量損失，充電功率保持不變。',
    r'The battery of an electric car stores 60 kW h of electrical energy when full. The owner charges the battery from 20% to 80%. A home charger has a power of 7.2 kW and electricity costs \$1.3 per kW h; a public fast charger has a power of 50 kW and charges \$4.5 per kW h. Assume no energy is lost and the charging power is constant.',
    [P(1, 1, r'求需要充入的電能。', r'Find the electrical energy that must be supplied.',
       F(r'$60\times(0.80-0.20)=@E@$ kW h \quad 1A', E=sf(Eb, 2)), F(r'$60\times(0.80-0.20)=@E@$ kW h \quad 1A', E=sf(Eb, 2)), '1A'),
     P(2, 2, r'分別求用兩種充電器所需的時間。', r'Find the time needed with each charger.',
       F(r'家用：$\dfrac{36}{7.2}=@a@$ h \quad 1A\\快速：$\dfrac{36}{50}=0.72$ h $=@b@$ 分鐘 \quad 1A', a=sf(th, 2), b=sf(tf, 3)),
       F(r'Home: $\dfrac{36}{7.2}=@a@$ h \quad 1A\\Fast: $\dfrac{36}{50}=0.72$ h $=@b@$ min \quad 1A', a=sf(th, 2), b=sf(tf, 3)), '1A+1A'),
     P(2, 2, r'用快速充電器比用家用充電器多付多少？', r'How much more does it cost to use the fast charger than the home charger?',
       F(r'$36\times4.5-36\times1.3$ \quad 1M\\$=$ \$@d@ \quad 1A', d=money(cf - ch)),
       F(r'$36\times4.5-36\times1.3$ \quad 1M\\$=$ \$@d@ \quad 1A', d=money(cf - ch)), '1M+1A')]))

# SQ11 易：兩檔電暖爐
p = 1.25
En = 2.0 * 1 + 1.0 * 3
Q.append(sq(1,
    r'下圖所示為一部電暖爐的銘牌。電暖爐有「低」和「高」兩檔。某人每晚先用「高」檔 1 小時，再用「低」檔 3 小時。每 kW h 電能的電費為 \$1.25。',
    r'The figure shows the rating plate of an electric heater, which has a ‘low’ and a ‘high’ setting. Every night, a person uses the ‘high’ setting for 1 hour and then the ‘low’ setting for 3 hours. Electrical energy costs \$1.25 per kW h.',
    [P(2, 2, r'求電暖爐每晚消耗的電能。', r'Find the electrical energy consumed by the heater each night.',
       F(r'$E=2.0\times1+1.0\times3$ \quad 1M\\$=@E@$ kW h \quad 1A', E=sf(En, 2)),
       F(r'$E=2.0\times1+1.0\times3$ \quad 1M\\$=@E@$ kW h \quad 1A', E=sf(En, 2)), '1M+1A'),
     P(1, 1, r'求使用電暖爐 20 晚的電費。', r'Find the cost of using the heater for 20 nights.',
       F(r'$5.0\times20\times1.25=$ \$@c@ \quad 1A', c=money(En * 20 * p)), F(r'$5.0\times20\times1.25=$ \$@c@ \quad 1A', c=money(En * 20 * p)), '1A'),
     P(2, 2, r'若改為每晚用「高」檔 4 小時，每晚多付多少電費？', r'If the ‘high’ setting is used for 4 hours every night instead, how much more does it cost each night?',
       F(r'$2.0\times4=8.0$ kW h；多用 $8.0-5.0=3.0$ kW h \quad 1M\\多付 $3.0\times1.25=$ \$@c@ \quad 1A', c=money(3.0 * p)),
       F(r'$2.0\times4=8.0$ kW h; extra $8.0-5.0=3.0$ kW h \quad 1M\\Extra cost $3.0\times1.25=$ \$@c@ \quad 1A', c=money(3.0 * p)), '1M+1A')],
    **figs(plate, [('電暖爐', 'Electric heater'), r'220 V $\sim$ 50 Hz', ('低：1000 W', 'Low: 1000 W'), ('高：2000 W', 'High: 2000 W')])))

# SQ12 中：電飯煲 P–t 圖
p = 1.3
ec, ek = 0.7 * 0.5, 0.05 * 3
Q.append(sq(2,
    r'下圖顯示一個電飯煲由開始煮飯起計取用的功率 $P$ 怎樣隨時間 $t$ 改變。飯煮好後，電飯煲自動轉為保溫，直至 $t=210$ 分鐘時被關掉。每 kW h 電能的電費為 \$1.3。',
    r'The figure shows how the power $P$ taken by a rice cooker varies with time $t$ from the start of cooking. After the rice is cooked, the cooker switches automatically to ‘keep warm’ until it is switched off at $t=210$ min. Electrical energy costs \$1.3 per kW h.',
    [P(2, 2, r'求煮飯階段消耗的電能，以 kW h 表示。', r'Find the electrical energy consumed in the cooking stage, in kW h.',
       F(r'$E=0.70\times\dfrac{30}{60}$ \quad 1M\\$=@a@$ kW h \quad 1A', a=sf(ec, 2)),
       F(r'$E=0.70\times\dfrac{30}{60}$ \quad 1M\\$=@a@$ kW h \quad 1A', a=sf(ec, 2)), '1M+1A'),
     P(1, 1, r'求保溫階段消耗的電能。', r'Find the electrical energy consumed in the keep-warm stage.',
       F(r'$0.050\times3=@b@$ kW h \quad 1A', b=sf(ek, 2)), F(r'$0.050\times3=@b@$ kW h \quad 1A', b=sf(ek, 2)), '1A'),
     P(2, 2, r'電飯煲每日這樣使用一次。求 30 日的電費。', r'The rice cooker is used like this once a day. Find the cost for 30 days.',
       F(r'$(0.35+0.15)\times30\times1.3$ \quad 1M\\$=$ \$@c@ \quad 1A', c=money((ec + ek) * 30 * p)),
       F(r'$(0.35+0.15)\times30\times1.3$ \quad 1M\\$=$ \$@c@ \quad 1A', c=money((ec + ek) * 30 * p)), '1M+1A')],
    **figs(ptgraph, [(0, 30, 700), (30, 210, 50)], 240, 15, 800, 50, ('$t$ / 分鐘', '$t$ / min'), ('$P$ / W', '$P$ / W'), g=0.3, xe=4, ye=4)))

# SQ13 難：焗爐電路（開關短路一個元件）
p = 1.3
R1, R2 = 24.2, 72.6
Ph = 220 ** 2 / R1
Pl = 220 ** 2 / (R1 + R2)
Em = Ph / 1000 * 10 / 60 + Pl / 1000 * 40 / 60


def oven(L):
    b = PIC
    b += r'\draw (0,2) -- (0.4,2);' + res(0.4, 2.6, 2, '$R_1$', 'above') + res(2.8, 5.0, 2, '$R_2$', 'below')
    b += r'\draw (2.6,2) -- (2.8,2) (5.0,2) -- (5.8,2) -- (5.8,0) -- (0,0);'
    b += r'\draw (2.8,2) -- (2.8,3.0);' + switch_h(2.8, 5.0, 3.0, 'S', 'above') + r'\draw (5.0,3.0) -- (5.0,2);'
    b += r'\fill (2.8,2) circle (1.6pt) (5.0,2) circle (1.6pt);'
    b += r'\draw[fill=white] (0,2) circle (2.2pt) (0,0) circle (2.2pt);'
    b += r'\node[left,align=center] at (-0.15,1.0) {220 V\\a.c.};'
    return b + END


Q.append(sq(3,
    r'下圖顯示一個小焗爐的電路。兩個發熱元件的電阻分別為 $R_1=24.2\ \Omega$ 和 $R_2=72.6\ \Omega$，接到 220 V 的交流電源。開關 S 閉合時，$R_2$ 被短路。每 kW h 電能的電費為 \$1.3。',
    r'The figure shows the circuit of a small oven. The two heating elements have resistances $R_1=24.2\ \Omega$ and $R_2=72.6\ \Omega$ and are connected to a 220 V a.c. supply. When switch S is closed, $R_2$ is short-circuited. Electrical energy costs \$1.3 per kW h.',
    [P(2, 2, r'求 S 閉合時焗爐的功率。', r'Find the power of the oven when S is closed.',
       F(r'只有 $R_1$：$P=\dfrac{220^2}{24.2}$ \quad 1M\\$=@a@$ W \quad 1A', a=sf(Ph, 4)),
       F(r'Only $R_1$: $P=\dfrac{220^2}{24.2}$ \quad 1M\\$=@a@$ W \quad 1A', a=sf(Ph, 4)), '1M+1A'),
     P(2, 2, r'求 S 斷開時焗爐的功率。', r'Find the power of the oven when S is open.',
       F(r'$R_1$ 與 $R_2$ 串聯：$P=\dfrac{220^2}{24.2+72.6}$ \quad 1M\\$=@b@$ W \quad 1A', b=sf(Pl, 3)),
       F(r'$R_1$ and $R_2$ in series: $P=\dfrac{220^2}{24.2+72.6}$ \quad 1M\\$=@b@$ W \quad 1A', b=sf(Pl, 3)), '1M+1A'),
     P(2, 2, r'焗一個蛋糕時，先閉合 S 10 分鐘，再斷開 S 40 分鐘。求所需電費。', r'To bake a cake, S is closed for 10 minutes and then opened for 40 minutes. Find the cost.',
       F(r'$E=2.0\times\dfrac{10}{60}+0.50\times\dfrac{40}{60}=@E@$ kW h \quad 1M\\電費 $=@E@\times1.3=$ \$@c@ \quad 1A', E=sf(Em, 3), c=sf(Em * p, 3)),
       F(r'$E=2.0\times\dfrac{10}{60}+0.50\times\dfrac{40}{60}=@E@$ kW h \quad 1M\\Cost $=@E@\times1.3=$ \$@c@ \quad 1A', E=sf(Em, 3), c=sf(Em * p, 3)), '1M+1A'),
     P(1, 2, r'解釋為何閉合 S 會令焗爐的功率增加。', r'Explain why closing S increases the power of the oven.',
       r'閉合 S 後電路的總電阻減小，而電源電壓不變，由 $P=\dfrac{V^2}{R}$ 可知功率增加。\quad 1',
       r'Closing S reduces the total resistance while the supply voltage is unchanged, so by $P=\dfrac{V^2}{R}$ the power increases. \quad 1', '1')],
    fig=oven('zh')))

# SQ14 中：一星期的千瓦小時計讀數
p = 1.25
rd = [15230.6, 15242.1, 15255.0, 15266.2, 15281.9, 15297.5, 15310.0, 15321.8]
diffs = [rd[i + 1] - rd[i] for i in range(7)]
imax = diffs.index(max(diffs))
assert imax == 3
avg = (rd[-1] - rd[0]) / 7
days = [('星期一', 'Monday'), ('星期二', 'Tuesday'), ('星期三', 'Wednesday'), ('星期四', 'Thursday'), ('星期五', 'Friday'),
        ('星期六', 'Saturday'), ('星期日', 'Sunday'), ('下一個星期一', 'Following Monday')]
TBL14 = [[('時間（上午 8:00）', 'Time (8:00 am)'), ('讀數 / kW h', 'Reading / kW h')]] + \
        [[d, '%.1f' % r] for d, r in zip(days, rd)]
Q.append(sq(2,
    r'一名學生在一星期內每日上午 8:00 記錄家中千瓦小時計的讀數，結果如下表。每 kW h 電能的電費為 \$1.25。',
    r'A student records the reading of the kilowatt-hour meter at home at 8:00 am every day for a week. The results are shown in the table. Electrical energy costs \$1.25 per kW h.',
    [P(1, 2, r'在哪一段 24 小時內（由某日上午 8:00 至翌日上午 8:00）家中消耗的電能最多？寫出該段時間消耗的電能。', r'In which 24-hour period (from 8:00 am on one day to 8:00 am the next day) is the energy consumed the greatest? State the energy consumed in that period.',
       F(r'星期四上午 8:00 至星期五上午 8:00，$15281.9-15266.2=@m@$ kW h \quad 1A', m=sf(diffs[3], 3)),
       F(r'From 8:00 am Thursday to 8:00 am Friday, $15281.9-15266.2=@m@$ kW h \quad 1A', m=sf(diffs[3], 3)), '1A'),
     P(2, 2, r'求這一星期內平均每日消耗的電能。', r'Find the average energy consumed per day in this week.',
       F(r'$\dfrac{15321.8-15230.6}{7}=\dfrac{91.2}{7}$ \quad 1M\\$=@a@$ kW h \quad 1A', a=sf(avg, 3)),
       F(r'$\dfrac{15321.8-15230.6}{7}=\dfrac{91.2}{7}$ \quad 1M\\$=@a@$ kW h \quad 1A', a=sf(avg, 3)), '1M+1A'),
     P(2, 2, r'以 (b) 的結果估算 30 日的電費。', r'Using the result of (b), estimate the electricity cost for 30 days.',
       F(r'$@a@\times30\times1.25$ \quad 1M\\$\approx$ \$@c@ \quad 1A', a=sf(avg, 4), c=money(avg * 30 * p)),
       F(r'$@a@\times30\times1.25$ \quad 1M\\$\approx$ \$@c@ \quad 1A', a=sf(avg, 4), c=money(avg * 30 * p)), '1M+1A')],
    **figs(tbl, TBL14, [3.8, 2.8], rh=0.55)))

# SQ15 易：風筒
p = 1.3
I = 1200 / 220
Ej = 1200 * 600
Q.append(sq(1,
    r'一個風筒標有「220 V，1.2 kW」，每日使用 10 分鐘。每 kW h 電能的電費為 \$1.3。',
    r'A hair dryer is marked ‘220 V, 1.2 kW’ and is used for 10 minutes every day. Electrical energy costs \$1.3 per kW h.',
    [P(2, 2, r'求風筒正常運作時的電流。', r'Find the current in the hair dryer when it works normally.',
       F(r'$I=\dfrac{1200}{220}$ \quad 1M\\$=@I@$ A \quad 1A', I=sf(I, 3)), F(r'$I=\dfrac{1200}{220}$ \quad 1M\\$=@I@$ A \quad 1A', I=sf(I, 3)), '1M+1A'),
     P(1, 1, r'求風筒每日消耗的電能，以焦耳表示。', r'Find the electrical energy consumed by the hair dryer each day, in joules.',
       F(r'$1200\times(10\times60)=@E@$ J \quad 1A', E=sci(Ej, 2)), F(r'$1200\times(10\times60)=@E@$ J \quad 1A', E=sci(Ej, 2)), '1A'),
     P(2, 2, r'求使用風筒一年（365 日）的電費。', r'Find the cost of using the hair dryer for a year (365 days).',
       F(r'每日 $1.2\times\dfrac{10}{60}=0.20$ kW h \quad 1M\\電費 $=0.20\times365\times1.3=$ \$@c@ \quad 1A', c=money(0.2 * 365 * p)),
       F(r'Per day $1.2\times\dfrac{10}{60}=0.20$ kW h \quad 1M\\Cost $=0.20\times365\times1.3=$ \$@c@ \quad 1A', c=money(0.2 * 365 * p)), '1M+1A')]))

# SQ16 中：電費單
r1, r2 = 35812, 36297
E = r2 - r1
rate = 1.08 + 0.34
bill = E * rate
TBL16 = [[('項目', 'Item'), ('資料', 'Data')],
         [('上次讀數（3 月 1 日）', 'Previous reading (1 March)'), '35 812 kW h'],
         [('今次讀數（5 月 1 日）', 'Present reading (1 May)'), '36 297 kW h'],
         [('基本電費', 'Basic charge'), (r'每 kW h \$1.08', r'\$1.08 per kW h')],
         [('燃料調整費', 'Fuel cost adjustment'), (r'每 kW h \$0.34', r'\$0.34 per kW h')]]
Q.append(sq(2,
    r'下表是一張住宅電費單的部分資料。這張電費單計算 61 日的用電量。',
    r'The table shows part of the data on a household electricity bill. The bill covers a period of 61 days.',
    [P(1, 1, r'求這段期間消耗的電能。', r'Find the electrical energy consumed in this period.',
       F(r'$36\,297-35\,812=@E@$ kW h \quad 1A', E=E), F(r'$36\,297-35\,812=@E@$ kW h \quad 1A', E=E), '1A'),
     P(2, 2, r'求這張電費單的總額。', r'Find the total amount of the bill.',
       F(r'每 kW h $1.08+0.34=$ \$1.42 \quad 1M\\總額 $=@E@\times1.42=$ \$@b@ \quad 1A', E=E, b=money(bill)),
       F(r'Per kW h $1.08+0.34=$ \$1.42 \quad 1M\\Total $=@E@\times1.42=$ \$@b@ \quad 1A', E=E, b=money(bill)), '1M+1A'),
     P(1, 1, r'求這段期間平均每日消耗的電能。', r'Find the average energy consumed per day in this period.',
       F(r'$\dfrac{@E@}{61}=@a@$ kW h \quad 1A', E=E, a=sf(E / 61, 3)), F(r'$\dfrac{@E@}{61}=@a@$ kW h \quad 1A', E=E, a=sf(E / 61, 3)), '1A'),
     P(2, 2, r'若這個家庭在這 61 日內每日少開一部 1.5 kW 的冷氣機 1 小時，可節省多少電費？', r'If the family had used a 1.5 kW air-conditioner for 1 hour less every day in these 61 days, how much would have been saved?',
       F(r'$1.5\times1\times61=91.5$ kW h \quad 1M\\節省 $91.5\times1.42=$ \$@s@ \quad 1A', s=money(91.5 * rate)),
       F(r'$1.5\times1\times61=91.5$ kW h \quad 1M\\Saving $91.5\times1.42=$ \$@s@ \quad 1A', s=money(91.5 * rate)), '1M+1A')],
    **figs(tbl, TBL16, [4.4, 3.2])))

# SQ17 難：分時收費
pk, op = 1.55, 0.85
Ed = 3.0 * 2 + 1.2 + 20
TBL17b = [[('時段', 'Period'), ('每 kW h 的電費', 'Cost per kW h')],
          [('上午 7:00 至晚上 11:00', '7:00 am to 11:00 pm'), r'\$1.55'],
          [('晚上 11:00 至翌日上午 7:00', '11:00 pm to 7:00 am'), r'\$0.85']]
Q.append(sq(3,
    r'某電力公司按下表實行分時收費。一個家庭每日使用：一部 3.0 kW 的電熱水爐 2 小時、一部洗碗碟機一次（每次消耗 1.2 kW h），以及為電動車充入 20 kW h 電能。',
    r'A power company uses time-of-use charging as shown in the table. Each day a family uses: a 3.0 kW water heater for 2 hours, a dishwasher once (1.2 kW h each time), and 20 kW h of electrical energy to charge an electric car.',
    [P(2, 2, r'若以上全部在日間（上午 7:00 至晚上 11:00）使用，求每日的電費。', r'If all of the above are used in the daytime (7:00 am to 11:00 pm), find the daily cost.',
       F(r'$E=3.0\times2+1.2+20=@E@$ kW h \quad 1M\\電費 $=@E@\times1.55=$ \$@c@ \quad 1A', E=sf(Ed, 3), c=money(Ed * pk)),
       F(r'$E=3.0\times2+1.2+20=@E@$ kW h \quad 1M\\Cost $=@E@\times1.55=$ \$@c@ \quad 1A', E=sf(Ed, 3), c=money(Ed * pk)), '1M+1A'),
     P(2, 2, r'若全部改在晚上 11:00 後使用，30 日可節省多少電費？', r'If all of them are moved to after 11:00 pm, how much is saved in 30 days?',
       F(r'節省 $=27.2\times(1.55-0.85)\times30$ \quad 1M\\$=$ \$@s@ \quad 1A', s=money(Ed * (pk - op) * 30)),
       F(r'Saving $=27.2\times(1.55-0.85)\times30$ \quad 1M\\$=$ \$@s@ \quad 1A', s=money(Ed * (pk - op) * 30)), '1M+1A'),
     P(2, 3, r'電力公司為何把深夜的收費定得較低？指出一個好處。', r'Why does the power company set a lower rate late at night? State one advantage.',
       r'深夜用電需求較低，發電廠有多餘的發電能力 \quad 1\\低收費鼓勵用戶把用電移到深夜，減少日間的用電高峰，電力公司毋須為應付短暫的日間高峰而增建發電設施（發電較平穩、有效率）\quad 1',
       r'Demand for electricity is low late at night, so power stations have spare capacity \quad 1\\The lower rate encourages users to shift their use to the night, reducing the daytime peak demand, so the company need not build extra generating capacity just to meet a short peak (generation is steadier and more efficient) \quad 1', '1+1')],
    **figs(tbl, TBL17b, [4.6, 2.8])))

# SQ18 中：辦公室電腦
p = 1.3
Ey = 40 * 0.12 * 14 * 250
Es = 40 * 0.003 * 14 * 250
Q.append(sq(2,
    r'一個辦公室有 40 部電腦，每部開着時的功率為 120 W。員工下班後沒有關掉電腦，每個工作日晚上電腦多開了 14 小時。一年有 250 個工作日。每 kW h 電能的電費為 \$1.3。發電廠每產生 1 kW h 電能會排放 0.7 kg 二氧化碳。',
    r'An office has 40 computers, each taking 120 W when on. The staff do not switch them off after work, so the computers stay on for an extra 14 hours every working night. There are 250 working days a year. Electrical energy costs \$1.3 per kW h. A power station emits 0.7 kg of carbon dioxide for every 1 kW h of electrical energy generated.',
    [P(2, 2, r'求一年內這樣浪費的電能。', r'Find the electrical energy wasted in this way in a year.',
       F(r'$E=40\times0.12\times14\times250$ \quad 1M\\$=@E@$ kW h \quad 1A', E='16\\,800'),
       F(r'$E=40\times0.12\times14\times250$ \quad 1M\\$=@E@$ kW h \quad 1A', E='16\\,800'), '1M+1A'),
     P(1, 1, r'求一年浪費的電費。', r'Find the cost wasted in a year.',
       F(r'$16\,800\times1.3=$ \$@c@ \quad 1A', c='21\\,840'), F(r'$16\,800\times1.3=$ \$@c@ \quad 1A', c='21\\,840'), '1A'),
     P(1, 1, r'求發電廠因此多排放的二氧化碳質量。', r'Find the extra mass of carbon dioxide emitted by the power station as a result.',
       F(r'$16\,800\times0.7=@m@$ kg \quad 1A', m='11\\,760'), F(r'$16\,800\times0.7=@m@$ kg \quad 1A', m='11\\,760'), '1A'),
     P(2, 2, r'若下班後把電腦設定為「睡眠模式」，每部的功率降至 3.0 W。一年可節省多少電費？', r'If the computers are set to ‘sleep mode’ after work, the power of each falls to 3.0 W. How much is saved in a year?',
       F(r'節省 $=40\times(0.12-0.0030)\times14\times250\times1.3$ \quad 1M\\$=$ \$@s@ \quad 1A', s=money((Ey - Es) * p, 0)),
       F(r'Saving $=40\times(0.12-0.0030)\times14\times250\times1.3$ \quad 1M\\$=$ \$@s@ \quad 1A', s=money((Ey - Es) * p, 0)), '1M+1A')]))
assert abs(Ey - 16800) < 1e-6 and abs(Ey * p - 21840) < 1e-6

# SQ19 易：電風扇三檔
p = 1.2
Ed = 0.06 * 2 + 0.045 * 3 + 0.03 * 5
TBL19 = [[('風速', 'Speed'), ('功率', 'Power'), ('每日使用時間', 'Time used per day')],
         [('高', 'High'), '60 W', ('2 小時', '2 hours')],
         [('中', 'Medium'), '45 W', ('3 小時', '3 hours')],
         [('低', 'Low'), '30 W', ('5 小時', '5 hours')]]
Q.append(sq(1,
    r'下表列出一部電風扇三個風速的功率及某家庭每日使用的時間。每 kW h 電能的電費為 \$1.2。',
    r'The table shows the power of an electric fan at its three speeds and the time for which a family uses each speed per day. Electrical energy costs \$1.2 per kW h.',
    [P(2, 2, r'求電風扇每日消耗的電能。', r'Find the electrical energy consumed by the fan each day.',
       F(r'$0.060\times2+0.045\times3+0.030\times5$ \quad 1M\\$=@E@$ kW h \quad 1A', E=sf(Ed, 3)),
       F(r'$0.060\times2+0.045\times3+0.030\times5$ \quad 1M\\$=@E@$ kW h \quad 1A', E=sf(Ed, 3)), '1M+1A'),
     P(1, 1, r'求夏季 90 日的電費。', r'Find the cost for 90 days in summer.',
       F(r'$0.405\times90\times1.2=$ \$@c@ \quad 1A', c=money(Ed * 90 * p)), F(r'$0.405\times90\times1.2=$ \$@c@ \quad 1A', c=money(Ed * 90 * p)), '1A'),
     P(1, 2, r'若這 10 小時全部用「高」速，每日多付多少電費？', r'If the ‘high’ speed is used for all 10 hours, how much more is paid each day?',
       F(r'$(0.060\times10-0.405)\times1.2=$ \$@c@ \quad 1A', c=money((0.6 - Ed) * p)), F(r'$(0.060\times10-0.405)\times1.2=$ \$@c@ \quad 1A', c=money((0.6 - Ed) * p)), '1A')],
    **figs(tbl, TBL19, [1.8, 1.6, 3.0])))

# SQ20 中：太陽能板
Ey = 8.5 * 365
inc = Ey * 3.0
yrs = 90000 / inc
Q.append(sq(2,
    r'一個家庭在天台安裝太陽能發電系統，費用為 \$90 000。系統平均每日產生 8.5 kW h 電能，全部以每 kW h \$3.0 的價錢售予電力公司。',
    r'A family installs a solar power system on its roof at a cost of \$90 000. The system produces 8.5 kW h of electrical energy per day on average, and all of it is sold to the power company at \$3.0 per kW h.',
    [P(1, 1, r'求系統一年（365 日）產生的電能。', r'Find the electrical energy produced by the system in a year (365 days).',
       F(r'$8.5\times365=@E@$ kW h \quad 1A', E=sf(Ey, 5)), F(r'$8.5\times365=@E@$ kW h \quad 1A', E=sf(Ey, 5)), '1A'),
     P(2, 2, r'需要多少年，賣電的收入才足以抵銷安裝費用？', r'How many years does it take for the income from selling the energy to cover the installation cost?',
       F(r'每年收入 $=@E@\times3.0=$ \$@i@ \quad 1M\\年數 $=\dfrac{90\,000}{@i@}=@y@$ 年 \quad 1A', E=sf(Ey, 5), i=money(inc), y=sf(yrs, 3)),
       F(r'Income per year $=@E@\times3.0=$ \$@i@ \quad 1M\\Years $=\dfrac{90\,000}{@i@}=@y@$ years \quad 1A', E=sf(Ey, 5), i=money(inc), y=sf(yrs, 3)), '1M+1A'),
     P(2, 2, r'求系統在一日內的平均輸出功率。', r'Find the average output power of the system over a day.',
       F(r'$P=\dfrac{8.5\text{ kW h}}{24\text{ h}}$ \quad 1M\\$=@P@$ kW \quad 1A', P=sf(8.5 / 24, 3)),
       F(r'$P=\dfrac{8.5\text{ kW h}}{24\text{ h}}$ \quad 1M\\$=@P@$ kW \quad 1A', P=sf(8.5 / 24, 3)), '1M+1A'),
     P(1, 2, r'實際上，系統的輸出功率在一日內並不固定。提出一個原因。', r'In practice, the output power of the system is not constant during a day. Give one reason.',
       r'晚上沒有陽光（或陰天、太陽角度改變令照到板上的光的強度改變）。\quad 1',
       r'There is no sunlight at night (or cloudy weather / the changing angle of the Sun changes the intensity of light on the panels). \quad 1', '1')]))

# SQ21 難：電熱水爐 P–t 圖（保溫）
p = 1.3
E4 = 3.0 * 80 / 60
loss = E4 / 4
save = loss * 24 * 30 * 0.40 * p
Q.append(sq(3,
    r'一部電熱水爐裝有恆溫器，水箱內的水已加熱至設定溫度，其後沒有人用熱水。下圖顯示發熱元件在 4 小時內取用的功率 $P$ 怎樣隨時間 $t$ 改變。每 kW h 電能的電費為 \$1.3。',
    r'An electric water heater has a thermostat. The water in its tank has been heated to the set temperature and no hot water is used afterwards. The figure shows how the power $P$ taken by the heating element varies with time $t$ over 4 hours. Electrical energy costs \$1.3 per kW h.',
    [P(1, 2, r'解釋為何沒有人用熱水，發熱元件仍會間歇地開啟。', r'Explain why the heating element still switches on from time to time although no hot water is used.',
       r'水箱的熱水不斷把熱散失到周圍，水溫下降至某溫度時，恆溫器便開啟發熱元件，把水加熱回設定溫度。\quad 1',
       r'The hot water keeps losing heat to the surroundings. When the water temperature falls to a certain value, the thermostat switches on the element to heat the water back to the set temperature. \quad 1', '1'),
     P(2, 2, r'求發熱元件在這 4 小時內消耗的電能。', r'Find the electrical energy consumed by the element in these 4 hours.',
       F(r'開啟時間 $=4\times20=80$ 分鐘 \quad 1M\\$E=3.0\times\dfrac{80}{60}=@E@$ kW h \quad 1A', E=sf(E4, 2)),
       F(r'Time on $=4\times20=80$ min \quad 1M\\$E=3.0\times\dfrac{80}{60}=@E@$ kW h \quad 1A', E=sf(E4, 2)), '1M+1A'),
     P(1, 1, r'水溫大致保持不變。求水箱散失熱量的平均速率。', r'The water temperature stays roughly constant. Find the average rate of heat loss from the tank.',
       F(r'$\dfrac{4.0\text{ kW h}}{4\text{ h}}=@L@$ kW \quad 1A', L=sf(loss, 2)), F(r'$\dfrac{4.0\text{ kW h}}{4\text{ h}}=@L@$ kW \quad 1A', L=sf(loss, 2)), '1A'),
     P(2, 3, r'電熱水爐全日保溫。加上隔熱層後，散熱速率減少 40%。30 日可節省多少電費？', r'The heater keeps the water hot all day. After an insulating jacket is added, the rate of heat loss falls by 40%. How much is saved in 30 days?',
       F(r'節省電能 $=1.0\times0.40\times24\times30=288$ kW h \quad 1M\\節省 $=288\times1.3=$ \$@s@ \quad 1A', s=money(save)),
       F(r'Energy saved $=1.0\times0.40\times24\times30=288$ kW h \quad 1M\\Saving $=288\times1.3=$ \$@s@ \quad 1A', s=money(save)), '1M+1A')],
    **figs(ptgraph, [(0, 20, 3.0), (20, 60, 0), (60, 80, 3.0), (80, 120, 0), (120, 140, 3.0), (140, 180, 0), (180, 200, 3.0), (200, 240, 0)],
           240, 10, 4.0, 0.5, ('$t$ / 分鐘', '$t$ / min'), ('$P$ / kW', '$P$ / kW'), g=0.25, xe=6, ye=2)))

# SQ22 中：電磁爐與電熱板
p = 1.3
ei, eh = 0.34 / 0.85, 0.34 / 0.55
Q.append(sq(2,
    r'煮一鍋湯需要給食物 0.34 kW h 的能量。電磁爐的效率為 85%，電熱板的效率為 55%。每 kW h 電能的電費為 \$1.3。',
    r'Cooking a pot of soup requires 0.34 kW h of energy to be given to the food. An induction cooker has an efficiency of 85% and an electric hotplate has an efficiency of 55%. Electrical energy costs \$1.3 per kW h.',
    [P(2, 2, r'分別求用兩種爐具煮這鍋湯消耗的電能。', r'Find the electrical energy consumed by each cooker to cook the soup.',
       F(r'電磁爐：$\dfrac{0.34}{0.85}=@a@$ kW h \quad 1A\\電熱板：$\dfrac{0.34}{0.55}=@b@$ kW h \quad 1A', a=sf(ei, 2), b=sf(eh, 3)),
       F(r'Induction cooker: $\dfrac{0.34}{0.85}=@a@$ kW h \quad 1A\\Hotplate: $\dfrac{0.34}{0.55}=@b@$ kW h \quad 1A', a=sf(ei, 2), b=sf(eh, 3)), '1A+1A'),
     P(2, 2, r'一年煮湯 300 次。用電磁爐代替電熱板，一年可節省多少電費？', r'Soup is cooked 300 times a year. How much is saved in a year by using the induction cooker instead of the hotplate?',
       F(r'$(@b@-0.40)\times300\times1.3$ \quad 1M\\$=$ \$@s@ \quad 1A', b=sf(eh, 4), s=money((eh - ei) * 300 * p)),
       F(r'$(@b@-0.40)\times300\times1.3$ \quad 1M\\$=$ \$@s@ \quad 1A', b=sf(eh, 4), s=money((eh - ei) * 300 * p)), '1M+1A'),
     P(1, 2, r'用電熱板時，沒有給食物的能量主要到了哪裏？', r'When the hotplate is used, where does most of the energy not given to the food go?',
       r'以熱的形式散失到周圍空氣中（及用來加熱電熱板本身）。\quad 1',
       r'It is lost as heat to the surrounding air (and used to heat the hotplate itself). \quad 1', '1')]))

# SQ23 中：抽濕機
p = 1.2
Ed = 0.28 * 10 * 0.75
c120 = Ed * 120 * p
extra = 0.28 * 10 * 0.15 * 120 * p
Q.append(sq(2,
    r'一部抽濕機的壓縮機運作時功率為 280 W。抽濕機裝有濕度控制器，濕度足夠低時壓縮機便停止。在潮濕季節，抽濕機每日開 10 小時，壓縮機在其中 75% 的時間運作（其他部分的耗電可忽略）。每 kW h 電能的電費為 \$1.2。',
    r'The compressor of a dehumidifier takes 280 W when running. The dehumidifier has a humidity control which stops the compressor when the humidity is low enough. In the humid season, the dehumidifier is switched on for 10 hours a day and the compressor runs for 75% of this time (other power used is negligible). Electrical energy costs \$1.2 per kW h.',
    [P(2, 2, r'求抽濕機每日消耗的電能。', r'Find the electrical energy consumed by the dehumidifier each day.',
       F(r'$E=0.28\times(10\times0.75)$ \quad 1M\\$=@E@$ kW h \quad 1A', E=sf(Ed, 2)),
       F(r'$E=0.28\times(10\times0.75)$ \quad 1M\\$=@E@$ kW h \quad 1A', E=sf(Ed, 2)), '1M+1A'),
     P(1, 1, r'潮濕季節共 120 日。求這段期間的電費。', r'The humid season lasts 120 days. Find the cost for this period.',
       F(r'$2.1\times120\times1.2=$ \$@c@ \quad 1A', c=money(c120)), F(r'$2.1\times120\times1.2=$ \$@c@ \quad 1A', c=money(c120)), '1A'),
     P(2, 2, r'若把濕度控制器設定得更低，壓縮機的運作時間增至 90%。這 120 日要多付多少電費？', r'If the humidity control is set to a lower value, the compressor runs for 90% of the time. How much more is paid over the 120 days?',
       F(r'多用電能 $=0.28\times10\times(0.90-0.75)\times120$ \quad 1M\\多付 \$@x@ \quad 1A', x=money(extra)),
       F(r'Extra energy $=0.28\times10\times(0.90-0.75)\times120$ \quad 1M\\Extra cost \$@x@ \quad 1A', x=money(extra)), '1M+1A')]))

# SQ24 易：能源標籤
p = 1.3
dE = 485 - 310
dc = dE * p
yrs = 1200 / dc
TBL24 = [[('型號', 'Model'), ('能源效益級別', 'Energy grade'), ('每年耗電量', 'Energy used per year'), ('售價', 'Price')],
         ['P', ('1 級', 'Grade 1'), '310 kW h', r'\$6800'],
         ['Q', ('3 級', 'Grade 3'), '485 kW h', r'\$5600']]
Q.append(sq(1,
    r'下表列出兩款容量相同的雪櫃的能源標籤資料及售價。每 kW h 電能的電費為 \$1.3。',
    r'The table shows the energy label data and the prices of two refrigerators of the same capacity. Electrical energy costs \$1.3 per kW h.',
    [P(2, 2, r'求兩款雪櫃一年的電費之差。', r'Find the difference in the yearly electricity cost of the two refrigerators.',
       F(r'$(485-310)\times1.3$ \quad 1M\\$=$ \$@d@ \quad 1A', d=money(dc)), F(r'$(485-310)\times1.3$ \quad 1M\\$=$ \$@d@ \quad 1A', d=money(dc)), '1M+1A'),
     P(1, 1, r'P 比 Q 貴 \$1200。選購 P 需要多少年，節省的電費才足以抵銷較高的售價？', r'P costs \$1200 more than Q. How many years does it take for the saving in electricity cost to cover the higher price of P?',
       F(r'$\dfrac{1200}{@d@}=@y@$ 年 \quad 1A', d=money(dc), y=sf(yrs, 3)), F(r'$\dfrac{1200}{@d@}=@y@$ years \quad 1A', d=money(dc), y=sf(yrs, 3)), '1A'),
     P(2, 2, r'求雪櫃 P 的平均功率，以 W 表示。', r'Find the average power of refrigerator P, in W.',
       F(r'$P=\dfrac{310\text{ kW h}}{365\times24\text{ h}}$ \quad 1M\\$=@P@$ kW $=@W@$ W \quad 1A', P=sf(310 / 8760, 3), W=sf(310 / 8760 * 1000, 3)),
       F(r'$P=\dfrac{310\text{ kW h}}{365\times24\text{ h}}$ \quad 1M\\$=@P@$ kW $=@W@$ W \quad 1A', P=sf(310 / 8760, 3), W=sf(310 / 8760 * 1000, 3)), '1M+1A')],
    **figs(tbl, TBL24, [1.4, 2.6, 3.4, 1.6])))

# SQ25 中：拖板
p = 1.3
Pt = 2.0 + 1.0 + 0.6
I = Pt * 1000 / 220
E = Pt * 15 / 60
Q.append(sq(2,
    r'一個電熱水壺 (2.0 kW)、一部微波爐 (1.0 kW) 和一個電飯煲 (0.60 kW) 插在同一個拖板上，接到 220 V 市電，同時使用了 15 分鐘。每 kW h 電能的電費為 \$1.3。',
    r'An electric kettle (2.0 kW), a microwave oven (1.0 kW) and a rice cooker (0.60 kW) are plugged into the same extension board connected to the 220 V mains, and are used at the same time for 15 minutes. Electrical energy costs \$1.3 per kW h.',
    [P(2, 2, r'求流經拖板電線的總電流。', r'Find the total current in the cable of the extension board.',
       F(r'$I=\dfrac{3600}{220}$ \quad 1M\\$=@I@$ A \quad 1A', I=sf(I, 3)), F(r'$I=\dfrac{3600}{220}$ \quad 1M\\$=@I@$ A \quad 1A', I=sf(I, 3)), '1M+1A'),
     P(1, 1, r'求三件電器在這 15 分鐘內消耗的總電能。', r'Find the total electrical energy consumed by the three appliances in these 15 minutes.',
       F(r'$3.6\times\dfrac{15}{60}=@E@$ kW h \quad 1A', E=sf(E, 2)), F(r'$3.6\times\dfrac{15}{60}=@E@$ kW h \quad 1A', E=sf(E, 2)), '1A'),
     P(1, 1, r'若每日都這樣使用，求 30 日的電費。', r'If they are used like this every day, find the cost for 30 days.',
       F(r'$0.90\times30\times1.3=$ \$@c@ \quad 1A', c=money(E * 30 * p)), F(r'$0.90\times30\times1.3=$ \$@c@ \quad 1A', c=money(E * 30 * p)), '1A'),
     P(1, 2, r'拖板的插頭裝有 13 A 保險絲。指出這樣使用拖板會出現甚麼情況。', r'The plug of the extension board has a 13 A fuse. State what would happen when the board is used like this.',
       F(r'總電流 @I@ A 大於 13 A，保險絲會熔斷（若沒有保險絲，電線會過熱，可能引致火警）。\quad 1', I=sf(I, 3)),
       F(r'The total current @I@ A is larger than 13 A, so the fuse blows (without the fuse, the cable would overheat and might cause a fire). \quad 1', I=sf(I, 3)), '1')]))

# SQ26 難：升降機
p = 1.2
m = 600 + 8 * 60
Ej = m * 9.81 * 45
Pout = Ej / 30
Ein = Ej / 0.50 / KWH
Q.append(sq(3,
    r'一部升降機的質量為 600 kg，每次載 8 名乘客（每人平均 60 kg），在 30 s 內以勻速上升 45 m。假設升降機沒有平衡重。摩打的效率為 50%。每 kW h 電能的電費為 \$1.2。（取 $g=9.81$ m s$^{-2}$）',
    r'A lift of mass 600 kg carries 8 passengers (60 kg each on average) up 45 m at constant speed in 30 s. Assume the lift has no counterweight. The efficiency of the motor is 50%. Electrical energy costs \$1.2 per kW h. (Take $g=9.81$ m s$^{-2}$.)',
    [P(2, 2, r'求每次上升時升降機及乘客增加的重力勢能。', r'Find the gain in gravitational potential energy of the lift and passengers in each upward trip.',
       F(r'$E_p=mgh=(600+8\times60)\times9.81\times45$ \quad 1M\\$=@E@$ J \quad 1A', E=sci(Ej, 3)),
       F(r'$E_p=mgh=(600+8\times60)\times9.81\times45$ \quad 1M\\$=@E@$ J \quad 1A', E=sci(Ej, 3)), '1M+1A'),
     P(1, 1, r'求摩打的輸出功率。', r'Find the output power of the motor.',
       F(r'$P=\dfrac{@E@}{30}=@P@$ W \quad 1A', E=sci(Ej, 3), P=sci(Pout, 3)), F(r'$P=\dfrac{@E@}{30}=@P@$ W \quad 1A', E=sci(Ej, 3), P=sci(Pout, 3)), '1A'),
     P(2, 2, r'求每次上升時摩打消耗的電能，以 kW h 表示。', r'Find the electrical energy consumed by the motor in each upward trip, in kW h.',
       F(r'輸入電能 $=\dfrac{@E@}{0.50}=@I@$ J \quad 1M\\$=@k@$ kW h \quad 1A', E=sci(Ej, 3), I=sci(Ej / 0.5, 3), k=sf(Ein, 3)),
       F(r'Energy input $=\dfrac{@E@}{0.50}=@I@$ J \quad 1M\\$=@k@$ kW h \quad 1A', E=sci(Ej, 3), I=sci(Ej / 0.5, 3), k=sf(Ein, 3)), '1M+1A'),
     P(2, 2, r'升降機每日這樣上升 150 次。求每日上升所需的電費。', r'The lift makes 150 such upward trips a day. Find the daily cost of the upward trips.',
       F(r'$@k@\times150\times1.2$ \quad 1M\\$=$ \$@c@ \quad 1A', k=sf(Ein, 4), c=money(Ein * 150 * p)),
       F(r'$@k@\times150\times1.2$ \quad 1M\\$=$ \$@c@ \quad 1A', k=sf(Ein, 4), c=money(Ein * 150 * p)), '1M+1A')]))

# SQ27 易：魚缸
p = 1.25
eh, ep, el = 0.1 * 24 * 0.4, 0.008 * 24, 0.015 * 10
tot = eh + ep + el
TBL27 = [[('裝置', 'Device'), ('功率', 'Power'), ('每日運作時間', 'Operating time per day')],
         [('加熱器', 'Heater'), '100 W', (r'24 小時中的 40\%', r'40\% of 24 hours')],
         [('過濾泵', 'Filter pump'), '8 W', ('24 小時', '24 hours')],
         [('照明燈', 'Light'), '15 W', ('10 小時', '10 hours')]]
Q.append(sq(1,
    r'下表列出一個魚缸三件電器裝置的資料。每 kW h 電能的電費為 \$1.25。',
    r'The table gives data of three electrical devices of an aquarium. Electrical energy costs \$1.25 per kW h.',
    [P(2, 3, r'求三件裝置每日合共消耗的電能。', r'Find the total electrical energy consumed by the three devices each day.',
       F(r'$0.10\times(24\times0.40)+0.008\times24+0.015\times10$ \quad 1M\\$=0.96+0.192+0.15=@t@$ kW h \quad 1A', t=sf(tot, 4)),
       F(r'$0.10\times(24\times0.40)+0.008\times24+0.015\times10$ \quad 1M\\$=0.96+0.192+0.15=@t@$ kW h \quad 1A', t=sf(tot, 4)), '1M+1A'),
     P(2, 2, r'求 30 日的電費。', r'Find the cost for 30 days.',
       F(r'$@t@\times30\times1.25$ \quad 1M\\$=$ \$@c@ \quad 1A', t=sf(tot, 4), c=money(tot * 30 * p)),
       F(r'$@t@\times30\times1.25$ \quad 1M\\$=$ \$@c@ \quad 1A', t=sf(tot, 4), c=money(tot * 30 * p)), '1M+1A'),
     P(1, 1, r'哪一件裝置消耗的電能最多？', r'Which device consumes the most energy?',
       r'加熱器 (0.96 kW h) \quad 1', r'The heater (0.96 kW h) \quad 1', '1')],
    **figs(tbl, TBL27, [2.2, 1.4, 3.8])))

# SQ28 難：由千瓦小時計推算焗爐功率
dE = 7218.9 - 7214.6
known = 0.2 * 2 + 0.15 * 2 + 2.2 * 0.25
Pov = (dE - known) / 1.5
Q.append(sq(3,
    r'晚上 6:00 至 8:00 期間，一個家庭的燈 (共 0.20 kW) 及電視機 (0.15 kW) 一直開着；電熱水壺 (2.2 kW) 用了 15 分鐘；焗爐用了 1.5 小時；其他電器全部關掉。下圖顯示千瓦小時計在晚上 6:00 和 8:00 的讀數（灰底數字是小數點後第一位）。',
    r'Between 6:00 pm and 8:00 pm in a home, the lamps (0.20 kW in total) and the television (0.15 kW) are on all the time; the electric kettle (2.2 kW) is used for 15 minutes; the oven is used for 1.5 hours; all other appliances are off. The figure shows the readings of the kilowatt-hour meter at 6:00 pm and 8:00 pm (the digit on the grey background is the first decimal place).',
    [P(1, 1, r'求這兩小時內家中消耗的總電能。', r'Find the total energy consumed in the home in these two hours.',
       F(r'$7218.9-7214.6=@E@$ kW h \quad 1A', E=sf(dE, 2)), F(r'$7218.9-7214.6=@E@$ kW h \quad 1A', E=sf(dE, 2)), '1A'),
     P(2, 2, r'求燈、電視機和電熱水壺合共消耗的電能。', r'Find the total energy consumed by the lamps, the television and the kettle.',
       F(r'$0.20\times2+0.15\times2+2.2\times\dfrac{15}{60}$ \quad 1M\\$=@k@$ kW h \quad 1A', k=sf(known, 3)),
       F(r'$0.20\times2+0.15\times2+2.2\times\dfrac{15}{60}$ \quad 1M\\$=@k@$ kW h \quad 1A', k=sf(known, 3)), '1M+1A'),
     P(2, 2, r'求焗爐的平均功率。', r'Find the average power of the oven.',
       F(r'$P=\dfrac{4.3-1.25}{1.5}$ \quad 1M\\$=@P@$ kW \quad 1A', P=sf(Pov, 3)), F(r'$P=\dfrac{4.3-1.25}{1.5}$ \quad 1M\\$=@P@$ kW \quad 1A', P=sf(Pov, 3)), '1M+1A'),
     P(1, 2, r'焗爐裝有恆溫器。焗爐的額定功率會比 (c) 的答案大、小還是相同？解釋你的答案。', r'The oven has a thermostat. Would the rated power of the oven be larger than, smaller than or equal to the answer to (c)? Explain your answer.',
       r'較大。恆溫器令發熱元件只在部分時間開啟，(c) 求得的是 1.5 小時內的平均功率，所以額定功率較大。\quad 1',
       r'Larger. The thermostat switches the element on for only part of the time, and (c) gives the average power over 1.5 hours, so the rated power is larger. \quad 1', '1')],
    **figs(meter, [(('晚上 6:00', '6:00 pm'), '072146'), (('晚上 8:00', '8:00 pm'), '072189')])))

# SQ29 中：聖誕燈飾
p = 1.3
Pw = 220 * 0.30
c = Pw / 1000 * 6 * 35 * p
s_led = (Pw - 6.0) / 1000 * 6 * 35 * p
Q.append(sq(2,
    r'一串聖誕燈飾由 40 盞相同的小燈泡串聯而成，接到 220 V 市電時電流為 0.30 A。燈飾每晚亮 6 小時，共 35 晚。每 kW h 電能的電費為 \$1.3。',
    r'A string of Christmas lights consists of 40 identical small lamps connected in series. When connected to the 220 V mains, the current is 0.30 A. The lights are on for 6 hours every night for 35 nights. Electrical energy costs \$1.3 per kW h.',
    [P(1, 1, r'求每盞小燈泡兩端的電壓。', r'Find the voltage across each small lamp.',
       r'$\dfrac{220}{40}=5.5$ V \quad 1A', r'$\dfrac{220}{40}=5.5$ V \quad 1A', '1A'),
     P(2, 2, r'求整串燈飾的功率。', r'Find the power of the whole string of lights.',
       F(r'$P=VI=220\times0.30$ \quad 1M\\$=@P@$ W \quad 1A', P=sf(Pw, 2)), F(r'$P=VI=220\times0.30$ \quad 1M\\$=@P@$ W \quad 1A', P=sf(Pw, 2)), '1M+1A'),
     P(2, 2, r'求這 35 晚的電費。', r'Find the cost for the 35 nights.',
       F(r'$E=0.066\times6\times35=@E@$ kW h \quad 1M\\電費 $=@E@\times1.3=$ \$@c@ \quad 1A', E=sf(Pw / 1000 * 210, 4), c=money(c)),
       F(r'$E=0.066\times6\times35=@E@$ kW h \quad 1M\\Cost $=@E@\times1.3=$ \$@c@ \quad 1A', E=sf(Pw / 1000 * 210, 4), c=money(c)), '1M+1A'),
     P(1, 1, r'若改用總功率為 6.0 W 的 LED 燈飾，這 35 晚可節省多少電費？', r'If an LED string of total power 6.0 W is used instead, how much is saved over the 35 nights?',
       F(r'$(0.066-0.0060)\times210\times1.3=$ \$@s@ \quad 1A', s=money(s_led)), F(r'$(0.066-0.0060)\times210\times1.3=$ \$@s@ \quad 1A', s=money(s_led)), '1A')]))

# SQ30 易：kW h 與 J
Ej = 800 * 180
Q.append(sq(1,
    r'一部 800 W 的微波爐運作了 3 分鐘。',
    r'An 800 W microwave oven operates for 3 minutes.',
    [P(2, 2, r'求微波爐消耗的電能，以焦耳表示。', r'Find the electrical energy consumed by the microwave oven, in joules.',
       F(r'$E=800\times(3\times60)$ \quad 1M\\$=@E@$ J \quad 1A', E=sci(Ej, 3)), F(r'$E=800\times(3\times60)$ \quad 1M\\$=@E@$ J \quad 1A', E=sci(Ej, 3)), '1M+1A'),
     P(1, 1, r'把 (a) 的答案換算為 kW h。', r'Convert the answer to (a) into kW h.',
       F(r'$\dfrac{@E@}{3.6\times10^{6}}=@k@$ kW h \quad 1A', E=sci(Ej, 3), k=sf(Ej / KWH, 2)), F(r'$\dfrac{@E@}{3.6\times10^{6}}=@k@$ kW h \quad 1A', E=sci(Ej, 3), k=sf(Ej / KWH, 2)), '1A'),
     P(2, 3, r'一名學生說：「kW h 是功率的單位，因為它包含 kW。」指出這個說法錯在哪裏，並加以解釋。', r'A student says, ‘kW h is a unit of power because it contains kW.’ State what is wrong with this statement and explain.',
       r'kW h 是能量的單位，不是功率的單位。\quad 1\\它是功率 (kW) 乘以時間 (h)，即 1 kW 的電器運作 1 小時所消耗的能量（$3.6\times10^{6}$ J）。\quad 1',
       r'kW h is a unit of energy, not power. \quad 1\\It is power (kW) multiplied by time (h), i.e. the energy consumed by a 1 kW appliance in 1 hour ($3.6\times10^{6}$ J). \quad 1', '1+1')]))

# =====================================================================
# S 短計算（易 6、中 10、難 4）
# =====================================================================
E = 900 * 180
Q.append(s(1, 2, 3,
    r'一個 900 W 的多士爐運作了 3 分鐘。求它消耗的電能，以焦耳表示。',
    r'A 900 W toaster operates for 3 minutes. Find the electrical energy it consumes, in joules.',
    F(r'$E=Pt=900\times(3\times60)$ \quad 1M\\$=@E@$ J \quad 1A', E=sci(E, 3)),
    F(r'$E=Pt=900\times(3\times60)$ \quad 1M\\$=@E@$ J \quad 1A', E=sci(E, 3))))

Q.append(s(1, 3, 3,
    r'一件電器消耗了 2.4 kW h 電能。每 kW h 電能的電費為 \$1.35。把這電能換算為 MJ，並求所需電費。',
    r'An appliance consumes 2.4 kW h of electrical energy. Electrical energy costs \$1.35 per kW h. Convert this energy into MJ and find the cost.',
    F(r'$2.4\times3.6\times10^{6}$ \quad 1M\\$=@J@$ J $=@M@$ MJ \quad 1A\\電費 $=2.4\times1.35=$ \$@c@ \quad 1A', J=sci(2.4 * KWH, 3), M=sf(2.4 * 3.6, 3), c=money(2.4 * 1.35)),
    F(r'$2.4\times3.6\times10^{6}$ \quad 1M\\$=@J@$ J $=@M@$ MJ \quad 1A\\Cost $=2.4\times1.35=$ \$@c@ \quad 1A', J=sci(2.4 * KWH, 3), M=sf(2.4 * 3.6, 3), c=money(2.4 * 1.35))))

E = 0.012 * 24 * 30
Q.append(s(1, 2, 3,
    r'一部 12 W 的機頂盒連續運作 30 日。每 kW h 電能的電費為 \$1.2。求所需電費。',
    r'A 12 W set-top box operates continuously for 30 days. Electrical energy costs \$1.2 per kW h. Find the cost.',
    F(r'$E=0.012\times24\times30=@E@$ kW h \quad 1M\\電費 $=@E@\times1.2=$ \$@c@ \quad 1A', E=sf(E, 3), c=money(E * 1.2)),
    F(r'$E=0.012\times24\times30=@E@$ kW h \quad 1M\\Cost $=@E@\times1.2=$ \$@c@ \quad 1A', E=sf(E, 3), c=money(E * 1.2))))

E = 8603.7 - 8451.2
Q.append(s(1, 2, 3,
    r'某住宅單位的千瓦小時計讀數在一個月內由 08451.2 kW h 增至 08603.7 kW h。每 kW h 電能的電費為 \$1.18。求這個月的電費。',
    r'The reading of the kilowatt-hour meter of a flat increases from 08451.2 kW h to 08603.7 kW h in a month. Electrical energy costs \$1.18 per kW h. Find the electricity cost for this month.',
    F(r'$E=8603.7-8451.2=@E@$ kW h \quad 1M\\電費 $=@E@\times1.18=$ \$@c@ \quad 1A', E=sf(E, 4), c=money(E * 1.18)),
    F(r'$E=8603.7-8451.2=@E@$ kW h \quad 1M\\Cost $=@E@\times1.18=$ \$@c@ \quad 1A', E=sf(E, 4), c=money(E * 1.18))))

Q.append(s(1, 2, 3,
    r'每 kW h 電能的電費為 \$1.25。\$10 的電費可供一部 2.0 kW 的電暖爐運作多少小時？',
    r'Electrical energy costs \$1.25 per kW h. For how many hours can a 2.0 kW electric heater operate for an electricity cost of \$10?',
    r'$E=\dfrac{10}{1.25}=8.0$ kW h \quad 1M\\$t=\dfrac{8.0}{2.0}=4.0$ h \quad 1A',
    r'$E=\dfrac{10}{1.25}=8.0$ kW h \quad 1M\\$t=\dfrac{8.0}{2.0}=4.0$ h \quad 1A'))

Pw = 0.45 / (18 / 60)
Q.append(s(1, 2, 3,
    r'一件電器在 18 分鐘內消耗了 0.45 kW h 電能。求電器的功率。',
    r'An appliance consumes 0.45 kW h of electrical energy in 18 minutes. Find the power of the appliance.',
    F(r'$P=\dfrac{E}{t}=\dfrac{0.45}{18/60}$ \quad 1M\\$=@P@$ kW \quad 1A', P=sf(Pw, 2)),
    F(r'$P=\dfrac{E}{t}=\dfrac{0.45}{18/60}$ \quad 1M\\$=@P@$ kW \quad 1A', P=sf(Pw, 2))))

# 中
E = 2.0 * 4 / 60 * 3 * 30
Q.append(s(2, 2, 3,
    r'一個 2.0 kW 的電熱水壺每日煲水 3 次，每次 4 分鐘。每 kW h 電能的電費為 \$1.35。求 30 日的電費。',
    r'A 2.0 kW electric kettle boils water 3 times a day, 4 minutes each time. Electrical energy costs \$1.35 per kW h. Find the cost for 30 days.',
    F(r'$E=2.0\times\dfrac{4}{60}\times3\times30=@E@$ kW h \quad 1M\\電費 $=@E@\times1.35=$ \$@c@ \quad 1A', E=sf(E, 2), c=money(E * 1.35)),
    F(r'$E=2.0\times\dfrac{4}{60}\times3\times30=@E@$ kW h \quad 1M\\Cost $=@E@\times1.35=$ \$@c@ \quad 1A', E=sf(E, 2), c=money(E * 1.35))))

Pw = 220 * 6.8
E = Pw / 1000 * 3 * 30
Q.append(s(2, 3, 4,
    r'一部電器接到 220 V 市電時的電流為 6.8 A，每日使用 3 小時。每 kW h 電能的電費為 \$1.3。求 30 日的電費。',
    r'An appliance takes a current of 6.8 A from the 220 V mains and is used for 3 hours a day. Electrical energy costs \$1.3 per kW h. Find the cost for 30 days.',
    F(r'$P=VI=220\times6.8=@P@$ W \quad 1A\\$E=1.496\times3\times30=@E@$ kW h \quad 1M\\電費 $=@E@\times1.3=$ \$@c@ \quad 1A', P=sf(Pw, 4), E=sf(E, 5), c=money(E * 1.3)),
    F(r'$P=VI=220\times6.8=@P@$ W \quad 1A\\$E=1.496\times3\times30=@E@$ kW h \quad 1M\\Cost $=@E@\times1.3=$ \$@c@ \quad 1A', P=sf(Pw, 4), E=sf(E, 5), c=money(E * 1.3))))

Pw = 220 ** 2 / 30.25
E = Pw * 40 * 60
Q.append(s(2, 2, 3,
    r'一個電阻為 30.25 $\Omega$ 的發熱元件接到 220 V 電源，運作了 40 分鐘。求它消耗的電能，以 kW h 表示。',
    r'A heating element of resistance 30.25 $\Omega$ is connected to a 220 V supply and operates for 40 minutes. Find the electrical energy it consumes, in kW h.',
    F(r'$P=\dfrac{220^2}{30.25}=@P@$ W \quad 1M\\$E=1.6\times\dfrac{40}{60}=@E@$ kW h \quad 1A', P=sf(Pw, 4), E=sf(E / KWH, 3)),
    F(r'$P=\dfrac{220^2}{30.25}=@P@$ W \quad 1M\\$E=1.6\times\dfrac{40}{60}=@E@$ kW h \quad 1A', P=sf(Pw, 4), E=sf(E / KWH, 3))))

c = 200 * 0.95 + 300 * 1.20 + 140 * 1.55
Q.append(s(2, 3, 4,
    r'某地的電費分段收費：每月首 200 kW h 每 kW h \$0.95，其後 300 kW h 每 kW h \$1.20，超過 500 kW h 的部分每 kW h \$1.55。一個家庭某月用了 640 kW h 電能。求這個月的電費。',
    r'In a place, electricity is charged in blocks: the first 200 kW h each month at \$0.95 per kW h, the next 300 kW h at \$1.20 per kW h, and any energy beyond 500 kW h at \$1.55 per kW h. A family uses 640 kW h in a month. Find the bill for this month.',
    F(r'$200\times0.95+300\times1.20$ \quad 1M\\$+(640-500)\times1.55$ \quad 1M\\$=$ \$@c@ \quad 1A', c=money(c)),
    F(r'$200\times0.95+300\times1.20$ \quad 1M\\$+(640-500)\times1.55$ \quad 1M\\$=$ \$@c@ \quad 1A', c=money(c))))

E = 20 * (0.036 - 0.018) * 10 * 300
Q.append(s(2, 2, 3,
    r'一間課室把 20 枝 36 W 的光管換成 20 枝亮度相若的 18 W LED 光管。光管每日開 10 小時，一年開 300 日。每 kW h 電能的電費為 \$1.3。求一年可節省的電費。',
    r'A classroom replaces 20 fluorescent tubes of 36 W each with 20 LED tubes of 18 W each of similar brightness. The tubes are on for 10 hours a day and 300 days a year. Electrical energy costs \$1.3 per kW h. Find the saving in a year.',
    F(r'節省電能 $=20\times(0.036-0.018)\times10\times300=@E@$ kW h \quad 1M\\節省 $=@E@\times1.3=$ \$@c@ \quad 1A', E=sf(E, 4), c=money(E * 1.3, 0)),
    F(r'Energy saved $=20\times(0.036-0.018)\times10\times300=@E@$ kW h \quad 1M\\Saving $=@E@\times1.3=$ \$@c@ \quad 1A', E=sf(E, 4), c=money(E * 1.3, 0))))

Ej = 0.8 * 4200 * 85
Q.append(s(2, 3, 4,
    r'把 0.80 kg 的水由 15 °C 加熱至 100 °C。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$。假設沒有熱量散失，每 kW h 電能的電費為 \$1.3。求所需電費。',
    r'0.80 kg of water is heated from 15 °C to 100 °C. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$. Assume no heat is lost. Electrical energy costs \$1.3 per kW h. Find the cost.',
    F(r'$E=mc\Delta T=0.80\times4200\times85=@J@$ J \quad 1M\\$=\dfrac{@J@}{3.6\times10^{6}}=@k@$ kW h \quad 1M\\電費 $=@k@\times1.3=$ \$@c@ \quad 1A', J=sci(Ej, 4), k=sf(Ej / KWH, 3), c=sf(Ej / KWH * 1.3, 3)),
    F(r'$E=mc\Delta T=0.80\times4200\times85=@J@$ J \quad 1M\\$=\dfrac{@J@}{3.6\times10^{6}}=@k@$ kW h \quad 1M\\Cost $=@k@\times1.3=$ \$@c@ \quad 1A', J=sci(Ej, 4), k=sf(Ej / KWH, 3), c=sf(Ej / KWH * 1.3, 3))))

sv = 1.4 * 30 * (1.50 - 0.88)
Q.append(s(2, 2, 3,
    r'一部洗碗碟機每日運作一次，每次消耗 1.4 kW h 電能。日間每 kW h 電費為 \$1.50，深夜為 \$0.88。把洗碗碟機改在深夜運作，30 日可節省多少電費？',
    r'A dishwasher runs once a day and consumes 1.4 kW h each time. Electrical energy costs \$1.50 per kW h in the daytime and \$0.88 per kW h late at night. How much is saved in 30 days by running the dishwasher late at night?',
    F(r'節省 $=1.4\times30\times(1.50-0.88)$ \quad 1M\\$=$ \$@c@ \quad 1A', c=money(sv)),
    F(r'Saving $=1.4\times30\times(1.50-0.88)$ \quad 1M\\$=$ \$@c@ \quad 1A', c=money(sv))))

ck = 0.18 * 1.4
Q.append(s(2, 2, 3,
    r'一部電動車每行駛 1 km 消耗 0.18 kW h 電能，每 kW h 電能的電費為 \$1.4。求每 km 的電費，以及行駛 25 km 的電費。（假設充電時沒有能量損失）',
    r'An electric car uses 0.18 kW h of electrical energy per km, and electrical energy costs \$1.4 per kW h. Find the cost per km and the cost of a 25 km journey. (Assume no energy is lost during charging.)',
    F(r'每 km：$0.18\times1.4=$ \$@a@ \quad 1A\\25 km：$0.252\times25=$ \$@b@ \quad 1A', a=money(ck, 3), b=money(ck * 25)),
    F(r'Per km: $0.18\times1.4=$ \$@a@ \quad 1A\\25 km: $0.252\times25=$ \$@b@ \quad 1A', a=money(ck, 3), b=money(ck * 25))))

E = (2 + 5 + 9) * 20 * 365 / 1000
Q.append(s(2, 2, 3,
    r'三件電器的待機功率分別為 2 W、5 W 和 9 W，每日都待機 20 小時。每 kW h 電能的電費為 \$1.3。求一年（365 日）的待機電費。',
    r'Three appliances have standby powers of 2 W, 5 W and 9 W, and each is on standby for 20 hours a day. Electrical energy costs \$1.3 per kW h. Find the standby cost for a year (365 days).',
    F(r'$E=\dfrac{(2+5+9)\times20\times365}{1000}=@E@$ kW h \quad 1M\\電費 $=@E@\times1.3=$ \$@c@ \quad 1A', E=sf(E, 4), c=money(E * 1.3)),
    F(r'$E=\dfrac{(2+5+9)\times20\times365}{1000}=@E@$ kW h \quad 1M\\Cost $=@E@\times1.3=$ \$@c@ \quad 1A', E=sf(E, 4), c=money(E * 1.3))))

E = 2.0 * 5 * 30
Q.append(s(2, 2, 3,
    r'一部 2.0 kW 的冷氣機每日開 5 小時，30 日的電費為 \$414。求每 kW h 電能的電費。',
    r'A 2.0 kW air-conditioner is used for 5 hours a day. The cost for 30 days is \$414. Find the cost of 1 kW h of electrical energy.',
    F(r'$E=2.0\times5\times30=@E@$ kW h \quad 1M\\電費率 $=\dfrac{414}{@E@}=$ \$@r@（每 kW h） \quad 1A', E=sf(E, 3), r=money(414 / E)),
    F(r'$E=2.0\times5\times30=@E@$ kW h \quad 1M\\Rate $=\dfrac{414}{@E@}=$ \$@r@ per kW h \quad 1A', E=sf(E, 3), r=money(414 / E))))

# 難
Ew = 1.8 * 4200 * 80
Ein = Ew / 0.85
tt = Ein / 2400
Q.append(s(3, 3, 4,
    r'一個 2.4 kW 的電熱水壺把 1.8 kg 的水由 20 °C 加熱至 100 °C，效率為 85%。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$。每 kW h 電能的電費為 \$1.3。求所需時間及電費。',
    r'A 2.4 kW electric kettle heats 1.8 kg of water from 20 °C to 100 °C with an efficiency of 85%. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$. Electrical energy costs \$1.3 per kW h. Find the time taken and the cost.',
    F(r'輸入電能 $=\dfrac{1.8\times4200\times80}{0.85}=@E@$ J \quad 1M\\$t=\dfrac{@E@}{2400}=@t@$ s \quad 1A\\電費 $=\dfrac{@E@}{3.6\times10^{6}}\times1.3=$ \$@c@ \quad 1A', E=sci(Ein, 3), t=sf(tt, 3), c=sf(Ein / KWH * 1.3, 3)),
    F(r'Energy input $=\dfrac{1.8\times4200\times80}{0.85}=@E@$ J \quad 1M\\$t=\dfrac{@E@}{2400}=@t@$ s \quad 1A\\Cost $=\dfrac{@E@}{3.6\times10^{6}}\times1.3=$ \$@c@ \quad 1A', E=sci(Ein, 3), t=sf(tt, 3), c=sf(Ein / KWH * 1.3, 3))))

dE = 0.9 / 0.55 - 0.9 / 0.85
days = 1500 / (dE * 1.3)
Q.append(s(3, 3, 4,
    r'一個家庭每日煮食需要給食物 0.90 kW h 的能量。他們以 \$1500 購買一個效率為 85% 的電磁爐，代替效率為 55% 的電熱板。每 kW h 電能的電費為 \$1.3。節省的電費需要多少日才可抵銷電磁爐的售價？',
    r'A family needs to give 0.90 kW h of energy to food each day for cooking. They buy an induction cooker of efficiency 85% for \$1500 to replace a hotplate of efficiency 55%. Electrical energy costs \$1.3 per kW h. How many days does it take for the saving in electricity cost to cover the price of the induction cooker?',
    F(r'每日節省電能 $=\dfrac{0.90}{0.55}-\dfrac{0.90}{0.85}=@d@$ kW h \quad 1M\\每日節省 $=@d@\times1.3=$ \$@m@ \quad 1M\\日數 $=\dfrac{1500}{@m@}\approx@n@$ 日 \quad 1A', d=sf(dE, 4), m=money(dE * 1.3, 4), n=sf(days, 3)),
    F(r'Energy saved per day $=\dfrac{0.90}{0.55}-\dfrac{0.90}{0.85}=@d@$ kW h \quad 1M\\Saving per day $=@d@\times1.3=$ \$@m@ \quad 1M\\Days $=\dfrac{1500}{@m@}\approx@n@$ days \quad 1A', d=sf(dE, 4), m=money(dE * 1.3, 4), n=sf(days, 3))))

tk = (1.9 - 1.6 * 0.5 - 0.2 * 0.5) / 2.4 * 60
Q.append(s(3, 3, 4,
    r'在 30 分鐘內，一個家庭的千瓦小時計讀數增加了 1.9 kW h。期間冷氣機 (1.6 kW) 和燈 (共 0.20 kW) 一直開着，此外只用過一個 2.4 kW 的電熱水壺。求電熱水壺使用了多少分鐘。',
    r'In 30 minutes, the reading of the kilowatt-hour meter of a home increases by 1.9 kW h. During this time, the air-conditioner (1.6 kW) and the lamps (0.20 kW in total) are on all the time; apart from these, only a 2.4 kW electric kettle is used. Find for how many minutes the kettle is used.',
    F(r'冷氣機及燈：$(1.6+0.20)\times0.5=0.90$ kW h \quad 1M\\電熱水壺：$1.9-0.90=1.0$ kW h \quad 1M\\$t=\dfrac{1.0}{2.4}$ h $=@t@$ 分鐘 \quad 1A', t=sf(tk, 2)),
    F(r'Air-conditioner and lamps: $(1.6+0.20)\times0.5=0.90$ kW h \quad 1M\\Kettle: $1.9-0.90=1.0$ kW h \quad 1M\\$t=\dfrac{1.0}{2.4}$ h $=@t@$ min \quad 1A', t=sf(tk, 2))))

Ppar = 2 * 220 ** 2 / 60.5
Pser = 220 ** 2 / 121
Q.append(s(3, 3, 4,
    r'一部電暖爐有兩個相同的發熱元件，每個電阻為 60.5 $\Omega$，可以串聯或並聯接到 220 V 電源。求兩種接法的功率，以及以並聯方式使用 3 小時的電費。每 kW h 電能的電費為 \$1.3。',
    r'An electric heater has two identical heating elements, each of resistance 60.5 $\Omega$, which can be connected in series or in parallel to a 220 V supply. Find the power for each connection and the cost of using the parallel connection for 3 hours. Electrical energy costs \$1.3 per kW h.',
    F(r'串聯：$\dfrac{220^2}{121}=@s@$ W \quad 1A\\並聯：$\dfrac{220^2}{30.25}=@p@$ W \quad 1A\\電費 $=1.6\times3\times1.3=$ \$@c@ \quad 1A', s=sf(Pser, 3), p=sf(Ppar, 4), c=money(Ppar / 1000 * 3 * 1.3)),
    F(r'Series: $\dfrac{220^2}{121}=@s@$ W \quad 1A\\Parallel: $\dfrac{220^2}{30.25}=@p@$ W \quad 1A\\Cost $=1.6\times3\times1.3=$ \$@c@ \quad 1A', s=sf(Pser, 3), p=sf(Ppar, 4), c=money(Ppar / 1000 * 3 * 1.3))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    k = Counter(q['kind'] for q in Q)
    assert k == Counter({'MC': 50, 'SQ': 30, 'S': 20}), k
    for kind in ('MC', 'SQ', 'S'):
        d = Counter(q['diff'] for q in Q if q['kind'] == kind)
        n = k[kind]
        assert abs(d[1] / n - 0.3) <= 0.05 and abs(d[2] / n - 0.5) <= 0.05 and abs(d[3] / n - 0.2) <= 0.05, (kind, d)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        txt = repr(q)
        assert '上題' not in txt and '<br>' not in txt
    nfig = sum(1 for q in Q if q['kind'] == 'SQ' and ('fig' in q or 'fig_zh' in q))
    assert nfig >= 15, nfig


_selfcheck()
