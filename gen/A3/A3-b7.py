# A3 新題（批次 A3-b7）：電熱器加熱、混合與熱平衡、溫度–時間線圖（綜合題及難題）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random

TOPICS = {'heater': {'zh': '電熱器加熱', 'en': 'Heating by an electric heater'},
          'mix': {'zh': '混合與熱平衡', 'en': 'Mixing and thermal equilibrium'},
          'graph': {'zh': '溫度–時間線圖', 'en': 'Temperature–time graphs'}}
T = 'heater'
CW = 4200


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
    """科學記數 a\\times10^{b}（不含 $）。"""
    from decimal import Decimal, ROUND_HALF_UP
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    q = Decimal(1).scaleb(-(n - 1))
    m = (Decimal(repr(x)).scaleb(-e)).quantize(q, rounding=ROUND_HALF_UP)
    if abs(m) >= 10:
        e += 1
        m = (Decimal(repr(x)).scaleb(-e)).quantize(q, rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (str(m), e)


def ns(x, n=3):
    """數值文字：0.01 ≤ |x| < 10^4 用普通寫法，否則用科學記數（含 $）。"""
    if x != 0 and (abs(x) >= 1e4 or abs(x) < 0.01):
        return '$' + sci(x, n) + '$'
    return sf(x, n)


def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


CU = r'J kg$^{-1}$ °C$^{-1}$'
CUK = r'J kg$^{-1}$ K$^{-1}$'
HU = r'J °C$^{-1}$'
HUK = r'J K$^{-1}$'
WATER = r'（水的比熱容量 = 4200 J kg$^{-1}$ °C$^{-1}$）'
WATER_E = r'(Specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$)'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def table(rows, hw=2.6, cw=1.6, rh=0.62):
    """rows: [(標題, [值...]), ...] 畫成表格。"""
    ncol = len(rows[0][1]) + 1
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


def ttable(zh_rows, en_rows, **k):
    return {'fig_zh': table(zh_rows, **k), 'fig_en': table(en_rows, **k)}


def graph(xmax, xmaj, ymax, ymaj, xlab, ylab, curves, u=1.0, minor=5, labels=()):
    """方格線圖：兩軸每主刻度同為 u cm（正方形方格），每主格分 minor 小格。"""
    nx, ny = round(xmax / xmaj), round(ymax / ymaj)
    X = lambda v: v / xmaj * u
    Y = lambda v: v / ymaj * u
    b = PIC
    s = u / minor
    b += r'\draw[gray!35,line width=0.2pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (s, nx * u, ny * u)
    b += r'\draw[gray!70,line width=0.35pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (u, nx * u, ny * u)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (nx * u + 0.5, xlab)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (ny * u + 0.5, ylab)
    for i in range(1, nx + 1):
        b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below] {%s};' % (i * u, g(i * xmaj))
    for j in range(1, ny + 1):
        b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left] {%s};' % (j * u, g(j * ymaj))
    b += r'\node[below left] at (0,0) {0};'
    for pts, opt in curves:
        b += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts))
    for x, y, t, pos in labels:
        b += r'\node[%s,fill=white,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), t)
    return b + END


# ---------------- MC helper ----------------
CHECK = []
CNT = {c: 0 for c in 'ABCD'}
_rnd = random.Random(77)


def _pick():
    m = min(CNT.values())
    return _rnd.choice([k for k in 'ABCD' if CNT[k] == m])


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    """correct / wrong 可以是字串或 (中, 英)。why 內 @1 @2 @3 換成三個錯誤選項的字母。"""
    letter = letter or _pick()
    CNT[letter] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    wl = [c for c in 'ABCD' if c != letter]
    for i, c in enumerate(wl):
        why_zh = why_zh.replace('@%d' % (i + 1), c)
        why_en = why_en.replace('@%d' % (i + 1), c)
    why_zh = why_zh.replace('@0', letter)
    why_en = why_en.replace('@0', letter)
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


def mcfix(diff, zh, en, opts, letter, why_zh, why_en, **kw):
    """選項次序固定（例如物體 P、Q、R、S）。"""
    CNT[letter] += 1
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
    else:
        d['opts'] = list(opts)
    d.update(kw)
    return d


ST = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
      '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
      '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
_ORD = ['1', '2', '3', '12', '13', '23', '123']


def mcs(diff, zh, en, cor, wrong, why_zh, why_en, **kw):
    keys = sorted([cor] + list(wrong), key=_ORD.index)
    letter = 'ABCD'[keys.index(cor)]
    CNT[letter] += 1
    opts = [ST[k] for k in keys]
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en,
         'opts_zh': [o[0] for o in opts], 'opts_en': [o[1] for o in opts]}
    CHECK.append((d['opts_zh'], ST[cor][0], letter))
    CHECK.append((d['opts_en'], ST[cor][1], letter))
    d.update(kw)
    return d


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


def J(x, n=3):
    return ns(x, n) + ' J'


NUM = []   # (計出的值, 期望值) 供自我檢查


def chk(a, b, tol=1e-6):
    NUM.append((a, b, tol))



# ---------------- 本批圖件 ----------------
def gfig(*a, **k):
    """線圖（中英相同）。"""
    return {'fig': graph(*a, **k)}


def smooth(f, x0, x1, n=40):
    return [(x0 + (x1 - x0) * i / n, f(x0 + (x1 - x0) * i / n)) for i in range(n + 1)]


def _beaker(x, y, w, h, lev, fill='gray!15'):
    s = r'\fill[%s] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x, y, x + w, y + lev)
    s += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + h, x, y, x + w, y, x + w, y + h)
    s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + lev, x + w, y + lev)
    return s


def fig_cup(L, rating=None, liquid=None, lid=True, jm=False):
    """發泡膠杯 + 浸沒式電熱器 + 溫度計（+ 蓋）。"""
    W = {'zh': ('發泡膠杯', '電熱器', '溫度計', '蓋', '至電源', '焦耳計'),
         'en': ('polystyrene cup', 'heater', 'thermometer', 'lid', 'to supply', 'joulemeter')}[L]
    lq = liquid[0 if L == 'zh' else 1] if liquid else ('水' if L == 'zh' else 'water')
    b = PIC + _beaker(0, 0, 2.6, 2.6, 1.9)
    if lid:
        b += r'\draw[line width=0.8pt,fill=white] (-0.15,2.6) rectangle (2.75,2.8);'
        b += r'\node[right,inner sep=2pt] at (2.8,2.7) {%s};' % W[3]
    b += r'\draw[line width=0.7pt,fill=white] (0.55,0.35) rectangle (0.85,3.3);'
    b += r'\draw (0.62,3.3) -- (0.62,3.75) (0.78,3.3) -- (0.78,3.75);'
    hl = W[1] + (('（%s）' if L == 'zh' else ' (%s)') % rating if rating else '')
    b += r'\draw[gray] (0.55,3.0) -- (-0.5,3.0) node[left,black,inner sep=1pt] {%s};' % hl
    if jm:
        b += r'\draw[line width=0.7pt,fill=white] (-0.3,3.75) rectangle (1.7,4.45); \node at (0.7,4.1) {%s};' % W[5]
    else:
        b += r'\node[above,inner sep=1pt] at (0.7,3.75) {%s};' % W[4]
    b += thermometer(1.8, 0.45, 3.0, 0.4)
    b += r'\draw[gray] (1.88,3.1) -- (3.2,3.4) node[right,black,inner sep=1pt] {%s};' % W[2]
    b += r'\node at (1.25,0.9) {%s};' % lq
    b += r'\node[below,inner sep=3pt] at (1.3,0) {%s};' % W[0]
    return b + END


def fig_flow(L, P, tin, tout, rate):
    """流水式熱水器：水流經電熱元件。"""
    W = {'zh': ('冷水進入', '熱水流出', '電熱元件', '流率'), 'en': ('cold water in', 'hot water out', 'heating element', 'flow rate')}[L]
    b = PIC
    b += r'\fill[gray!12] (0,0) rectangle (6,0.8); \draw[line width=0.9pt] (0,0) -- (6,0) (0,0.8) -- (6,0.8);'
    zz = ' -- '.join('(%.3f,%.3f)' % (1.8 + i * 0.2, 0.2 if i % 2 else 0.6) for i in range(13))
    b += r'\draw[line width=0.8pt] (1.8,1.4) -- (1.8,0.4) -- %s -- (4.2,1.4);' % zz.replace('(1.800,0.600) -- ', '', 1)
    b += r'\node[above,inner sep=2pt] at (3.0,1.4) {%s（%s）};' % (W[2], P) if L == 'zh' else r'\node[above,inner sep=2pt] at (3.0,1.4) {%s (%s)};' % (W[2], P)
    b += r'\draw[-{Stealth[length=2.4mm]},thick] (-1.2,0.4) -- (-0.1,0.4);'
    b += r'\draw[-{Stealth[length=2.4mm]},thick] (6.1,0.4) -- (7.2,0.4);'
    b += r'\node[below,align=center,inner sep=3pt] at (-0.6,0.0) {%s\\%s};' % (W[0], tin)
    b += r'\node[below,align=center,inner sep=3pt] at (6.6,0.0) {%s\\%s};' % (W[1], tout)
    if rate:
        b += r'\node[above,inner sep=2pt] at (-0.95,0.45) {%s};' % rate
    return b + END


def fig_mix(L, A, B, after=None):
    """兩個燒杯（各有溫度計）倒在一起。A、B = (標籤, 質量, 溫度)。after = 標籤（第三個燒杯）。"""
    b = PIC
    xs = [0, 3.2]
    for x, (lab, m, t) in zip(xs, (A, B)):
        b += _beaker(x, 0, 2.0, 2.2, 1.4)
        b += thermometer(x + 1.35, 0.4, 2.4, max(0.05, min(0.95, t / 100)))
        b += r'\node at (%.2f,0.75) {%s};' % (x + 0.6, lab)
        b += r'\node[below,align=center,inner sep=3pt] at (%.2f,0) {%s\\%s °C};' % (x + 1.0, m, t)
    if after:
        b += r'\draw[-{Stealth[length=2.6mm]},line width=1.2pt] (5.5,1.2) -- (6.5,1.2);'
        b += _beaker(6.8, 0, 2.2, 2.6, 2.0)
        b += thermometer(8.3, 0.4, 2.8, 0.4)
        b += r'\node[below,align=center,inner sep=3pt] at (7.9,0) {%s};' % after
    return b + END


def fig_block(L, rating, mass, lag=True, name=None):
    """包有隔熱物料的金屬塊 + 電熱器 + 溫度計。"""
    W = {'zh': ('金屬塊', '電熱器', '隔熱物料', '至電源'), 'en': ('metal block', 'heater', 'insulation', 'to supply')}[L]
    if name:
        W = (name[0 if L == 'zh' else 1],) + W[1:]
    b = PIC
    if lag:
        b += r'\fill[gray!40] (-0.3,-0.3) rectangle (3.3,2.3);'
    b += r'\draw[line width=0.8pt,fill=gray!12] (0,0) rectangle (3,2);'
    b += r'\node at (1.5,0.35) {%s（%s）};' % (W[0], mass) if L == 'zh' else r'\node at (1.5,0.35) {%s (%s)};' % (W[0], mass)
    b += r'\draw[line width=0.7pt,fill=white] (0.6,0.8) rectangle (0.9,2.9);'
    b += r'\draw (0.67,2.9) -- (0.67,3.3) (0.83,2.9) -- (0.83,3.3); \node[above,inner sep=1pt] at (0.75,3.3) {%s};' % W[3]
    b += r'\draw[gray] (0.6,2.6) -- (-0.6,2.75) node[left,black,inner sep=1pt] {%s（%s）};' % (W[1], rating) if L == 'zh' else r'\draw[gray] (0.6,2.6) -- (-0.6,2.75) node[left,black,inner sep=1pt] {%s (%s)};' % (W[1], rating)
    b += thermometer(2.2, 1.0, 2.4, 0.3)
    if lag:
        b += r'\draw[gray] (3.3,1.0) -- (3.9,1.0) node[right,black,inner sep=1pt] {%s};' % W[2]
    return b + END


def pct(x, n=3):
    return sf(x * 100, n) + r'\%'


Q = []
WE = WATER_E

# =====================================================================
# 課題 heater：電熱器加熱  (MC 17, SQ 10, S 7)
# =====================================================================
T = 'heater'

# H1
E, t = 81e3, 3.0 * 60
Pw = E / t
chk(Pw, 450)
Q.append(mc(1,
    r'一個電熱器在 3.0 分鐘內供給 81 kJ 的能量。電熱器的功率是多少？',
    r'An electric heater supplies 81 kJ of energy in 3.0 minutes. What is the power of the heater?',
    '%s W' % g(Pw), ['$%s$ W' % sci(81e3 / 3, 3), '%s W' % sf(81 / 180, 2), '%s W' % g(81 / 3)],
    r'$P=\dfrac{E}{t}=\dfrac{81\times10^{3}}{3.0\times60}=%s$ W。@1：沒有把分鐘換成秒；@2：沒有把 kJ 換成 J；@3：kJ 和分鐘都沒有換算。' % g(Pw),
    r'$P=\dfrac{E}{t}=\dfrac{81\times10^{3}}{3.0\times60}=%s$ W. @1: minutes not converted to seconds; @2: kJ not converted to J; @3: neither kJ nor minutes converted.' % g(Pw)))

# H2
t2 = 2.0 * 25 / 10
Q.append(mc(1,
    r'一個電熱器用 2.0 分鐘把一杯水的溫度提高 10 °C。若用同一電熱器加熱同一杯水，要把溫度提高 25 °C 需時多久？假設沒有熱散失。',
    r'An electric heater takes 2.0 minutes to raise the temperature of a cup of water by 10 °C. Using the same heater and the same cup of water, how long does it take to raise the temperature by 25 °C? Assume no heat loss.',
    '%s min' % sf(t2, 2), ['%s min' % sf(2.0 * 10 / 25, 2), '%s min' % sf(2.0 + 25 / 10, 2), '%s min' % sf(25 / 10 / 2.0, 2)],
    r'$Pt=mc\Delta T$，$P$、$m$、$c$ 不變，所以 $t\propto\Delta T$：$t=2.0\times\dfrac{25}{10}=%s$ min。@1：把比例倒轉；@2：把比值加上原來的時間；@3：把比值除以 2.0。' % sf(t2, 2),
    r'$Pt=mc\Delta T$ with $P$, $m$ and $c$ unchanged, so $t\propto\Delta T$: $t=2.0\times\dfrac{25}{10}=%s$ min. @1: ratio inverted; @2: the ratio is added to the original time; @3: the ratio is divided by 2.0.' % sf(t2, 2)))

# H3
Q.append(mcs(1,
    r'一名學生用電熱器把一杯水由室溫加熱至 60 °C。下列哪些改變可以縮短所需的時間？\\(1) 改用功率較大的電熱器\\(2) 減少杯中水的質量\\(3) 在杯口加上蓋',
    r'A student uses an electric heater to heat a cup of water from room temperature to 60 °C. Which of the following changes can shorten the time needed?\\(1) using a heater of higher power\\(2) reducing the mass of water in the cup\\(3) covering the cup with a lid',
    '123', ['12', '13', '2'],
    r'$t=\dfrac{mc\Delta T}{P}$：(1) $P$ 增大，$t$ 減少；(2) $m$ 減少，$t$ 減少；(3) 加蓋減少熱散失（蒸發及對流），水吸收能量較快，$t$ 也減少。三項都正確。',
    r'$t=\dfrac{mc\Delta T}{P}$: (1) larger $P$ gives smaller $t$; (2) smaller $m$ gives smaller $t$; (3) a lid reduces heat loss (evaporation and convection), so the water gains energy faster and $t$ decreases. All three are correct.'))

# H4
eff = 54e3 / (1200 * 60)
chk(eff, 0.75)
Q.append(mc(1,
    r'一個 1200 W 的電熱器開啟 60 s，期間水吸收了 54 kJ 的能量。電熱器加熱水的效率是多少？',
    r'A 1200 W heater is switched on for 60 s, during which the water absorbs 54 kJ of energy. What is the efficiency of the heater in heating the water?',
    pct(eff, 2), [pct(1200 * 60 / 54e3 - 1, 2), pct(54e3 / 1200 / 60 / 60, 2), pct(54 / 1200 * 100 / 100 * 1, 2)],
    r'效率 $=\dfrac{\text{有用能量}}{\text{總能量}}=\dfrac{54\times10^{3}}{1200\times60}=%s$。@1：把總能量除以有用能量再減 1；@2：多除了一次 60；@3：沒有把 kJ 換成 J，也沒有乘時間。' % pct(eff, 2),
    r'Efficiency $=\dfrac{\text{useful energy}}{\text{total energy}}=\dfrac{54\times10^{3}}{1200\times60}=%s$. @1: total divided by useful, minus 1; @2: divided by 60 once more; @3: kJ not converted to J and time not included.' % pct(eff, 2)))

# H5
Q.append(mc(2,
    r'一個電熱器加熱質量為 $m$、比熱容量為 $c$ 的液體 X，時間 $t$ 內溫度上升 $\Delta T$。用同一電熱器加熱質量為 $2m$、比熱容量為 $\dfrac{c}{2}$ 的液體 Y，時間同為 $t$。Y 的溫度上升多少？假設沒有熱散失。',
    r'An electric heater heats liquid X of mass $m$ and specific heat capacity $c$; in time $t$ its temperature rises by $\Delta T$. The same heater heats liquid Y of mass $2m$ and specific heat capacity $\dfrac{c}{2}$ for the same time $t$. What is the temperature rise of Y? Assume no heat loss.',
    r'$\Delta T$', [r'$\dfrac{\Delta T}{4}$', r'$2\Delta T$', r'$4\Delta T$'],
    r'$\Delta T=\dfrac{Pt}{mc}$，Y 的 $mc=2m\times\dfrac{c}{2}=mc$，與 X 相同，所以溫度上升也是 $\Delta T$。@1：把 $m$ 和 $c$ 的改變都當作令 $\Delta T$ 減少；@2：只考慮 $c$ 減半；@3：把兩個因數 2 相乘。',
    r'$\Delta T=\dfrac{Pt}{mc}$. For Y, $mc=2m\times\dfrac{c}{2}=mc$, the same as X, so the temperature rise is also $\Delta T$. @1: both changes are taken as decreasing $\Delta T$; @2: only the halving of $c$ is considered; @3: the two factors of 2 are multiplied.'))

# H6
Pf, rate, tin = 7000, 0.050, 18
tout = tin + Pf / (rate * CW)
Q.append(mc(2,
    r'圖示一個流水式熱水器。水以 0.050 kg s$^{-1}$ 的穩定流率流經 7.0 kW 的電熱元件，進入時的溫度為 18 °C。假設電熱元件的能量全部被水吸收，水流出時的溫度是多少？',
    r'The figure shows an instantaneous water heater. Water flows steadily at 0.050 kg s$^{-1}$ past a 7.0 kW heating element, entering at 18 °C. Assuming all the energy from the element is absorbed by the water, what is the temperature of the water leaving the heater?',
    '%s °C' % sf(tout), ['%s °C' % sf(tout - tin), '%s °C' % sf(tin + Pf / 60 / (rate * CW)), '%s °C' % sf(tin + Pf * 0.050 / CW)],
    r'每秒流過 0.050 kg 水，每秒吸收 7000 J：$\Delta T=\dfrac{7000}{0.050\times4200}=%s$ °C，出水溫度 $=18+%s=%s$ °C。@1：忘記加上入水溫度；@2：把 7.0 kW 當作每分鐘供給 7000 J（多除 60）；@3：把流率乘而不是除。' % (sf(tout - tin), sf(tout - tin), sf(tout)),
    r'Each second 0.050 kg of water absorbs 7000 J: $\Delta T=\dfrac{7000}{0.050\times4200}=%s$ °C, so the outlet temperature $=18+%s=%s$ °C. @1: the inlet temperature is not added; @2: 7.0 kW is taken as 7000 J per minute (divided by 60); @3: multiplied by the flow rate instead of dividing.' % (sf(tout - tin), sf(tout - tin), sf(tout)),
    fig_zh=fig_flow('zh', '7.0 kW', '18 °C', '? °C', '0.050 kg s$^{-1}$'), fig_en=fig_flow('en', '7.0 kW', '18 °C', '? °C', '0.050 kg s$^{-1}$')))

# H7
Ew = 0.50 * CW * 40
Ea = 0.30 * 900 * 40
t7 = (Ew + Ea) / 600
Q.append(mc(2,
    r'一個 0.30 kg 的鋁煲（比熱容量 = 900 J kg$^{-1}$ °C$^{-1}$）盛有 0.50 kg 的水，放在 600 W 的電熱板上加熱。假設電熱板的能量全部傳給煲和水，要令煲和水的溫度同時上升 40 °C 需時多久？' + WATER,
    r'A 0.30 kg aluminium pot (specific heat capacity $=900$ J kg$^{-1}$ °C$^{-1}$) containing 0.50 kg of water is heated on a 600 W hot plate. Assuming all the energy from the hot plate goes to the pot and water, how long does it take to raise the temperature of both by 40 °C? ' + WE,
    '%s s' % sf(t7), ['%s s' % sf(Ew / 600), '%s s' % sf(Ea / 600), '%s s' % sf(t7 / 60)],
    r'$Pt=(m_wc_w+m_ac_a)\Delta T$：$600t=(0.50\times4200+0.30\times900)\times40=%s$ J，$t=%s$ s。@1：漏了鋁煲吸收的能量；@2：只計鋁煲；@3：多除了 60。' % (g(Ew + Ea), sf(t7)),
    r'$Pt=(m_wc_w+m_ac_a)\Delta T$: $600t=(0.50\times4200+0.30\times900)\times40=%s$ J, so $t=%s$ s. @1: the energy absorbed by the pot is left out; @2: only the pot is counted; @3: divided by 60 once more.' % (g(Ew + Ea), sf(t7))))

# H8
c8 = (250 - 50) / (0.40 * 0.20)
chk(c8, 2500)
Q.append(mc(2,
    r'一個 250 W 的電熱器加熱 0.40 kg 的油，油溫以 0.20 °C s$^{-1}$ 的穩定速率上升。期間油以 50 W 的速率散熱到周圍。油的比熱容量是多少？',
    r'A 250 W heater heats 0.40 kg of oil and the temperature rises steadily at 0.20 °C s$^{-1}$. Meanwhile, the oil loses heat to the surroundings at 50 W. What is the specific heat capacity of the oil?',
    '%s ' % g(c8) + CU, ['%s ' % g(250 / 0.08) + CU, '%s ' % g(300 / 0.08) + CU, '%s ' % sf(200 / (0.40 * 0.20 * 60)) + CU],
    r'油吸收能量的速率 $=250-50=200$ W $=mc\dfrac{\Delta T}{t}$，$c=\dfrac{200}{0.40\times0.20}=%s$ J kg$^{-1}$ °C$^{-1}$。@1：忽略熱散失；@2：把散熱率加上去；@3：把升溫率當作每分鐘 0.20 °C 處理（多除 60）。' % g(c8),
    r'Rate of energy gain by the oil $=250-50=200$ W $=mc\dfrac{\Delta T}{t}$, so $c=\dfrac{200}{0.40\times0.20}=%s$ J kg$^{-1}$ °C$^{-1}$. @1: heat loss ignored; @2: the loss is added; @3: divided by 60 as if the rate were per minute.' % g(c8)))

# H9
Eu = 1.2 * CW * 80
P9 = Eu / (4.2 * 60) / 0.8
chk(P9, 2000)
Q.append(mc(3,
    r'一個效率為 80\% 的電熱水壺用 4.2 分鐘把 1.2 kg 的水由 20 °C 加熱至 100 °C。電熱水壺的額定功率是多少？' + WATER,
    r'An electric kettle of efficiency 80\% takes 4.2 minutes to heat 1.2 kg of water from 20 °C to 100 °C. What is the power rating of the kettle? ' + WE,
    '%s W' % g(P9), ['%s W' % g(P9 * 0.8), '%s W' % g(P9 * 0.64), '$%s$ W' % sci(P9 * 60, 3)],
    r'有用能量 $=1.2\times4200\times80=%s$ J，有用功率 $=\dfrac{%s}{4.2\times60}=%s$ W，額定功率 $=\dfrac{%s}{0.80}=%s$ W。@1：沒有計效率（這只是有用功率）；@2：把效率乘而不是除；@3：用了分鐘而沒有換成秒。' % (g(Eu), g(Eu), g(P9 * 0.8), g(P9 * 0.8), g(P9)),
    r'Useful energy $=1.2\times4200\times80=%s$ J, useful power $=\dfrac{%s}{4.2\times60}=%s$ W, power rating $=\dfrac{%s}{0.80}=%s$ W. @1: efficiency ignored (this is only the useful power); @2: multiplied by the efficiency instead of dividing; @3: minutes not converted to seconds.' % (g(Eu), g(Eu), g(P9 * 0.8), g(P9 * 0.8), g(P9))))

# H10
Q.append(mc(2,
    r'電熱器 X 加熱質量為 $m$ 的水，時間 $t$ 內水溫上升 $\Delta T$。電熱器 Y 的功率是 X 的一半，用來加熱質量為 $\dfrac{m}{2}$ 的水，時間同為 $t$。假設沒有熱散失，Y 加熱的水溫上升多少？',
    r'Heater X heats water of mass $m$ and the temperature rises by $\Delta T$ in time $t$. Heater Y has half the power of X and heats water of mass $\dfrac{m}{2}$ for the same time $t$. Assuming no heat loss, what is the temperature rise of the water heated by Y?',
    r'$\Delta T$', [r'$\dfrac{\Delta T}{4}$', r'$\dfrac{\Delta T}{2}$', r'$4\Delta T$'],
    r'$\Delta T=\dfrac{Pt}{mc}$：$P$ 減半、$m$ 也減半，比值 $\dfrac{P}{m}$ 不變，所以仍是 $\Delta T$。@1：把兩個減半都當作令 $\Delta T$ 減少；@2：只考慮功率減半；@3：把 $m$ 減半當作令 $\Delta T$ 變為 4 倍。',
    r'$\Delta T=\dfrac{Pt}{mc}$: both $P$ and $m$ are halved, so $\dfrac{P}{m}$ is unchanged and the rise is still $\Delta T$. @1: both halvings are taken as reducing $\Delta T$; @2: only the halving of power is considered; @3: halving $m$ is wrongly taken to give 4 times $\Delta T$.'))

# H11
Q.append(mc(3,
    r'電熱器 X 的功率為 $P$，用來加熱質量為 $m$ 的水；電熱器 Y 的功率為 $2P$，用來加熱質量為 $3m$ 的水。兩杯水的初溫相同，均加熱至相同的末溫。假設沒有熱散失，X 與 Y 所需時間之比 $t_X:t_Y$ 是多少？',
    r'Heater X of power $P$ heats water of mass $m$; heater Y of power $2P$ heats water of mass $3m$. Both start at the same temperature and are heated to the same final temperature. Assuming no heat loss, what is the ratio of times $t_X:t_Y$?',
    '2 : 3', ['3 : 2', '1 : 6', '6 : 1'],
    r'$t=\dfrac{mc\Delta T}{P}$：$t_X\propto\dfrac{m}{P}$，$t_Y\propto\dfrac{3m}{2P}$，$t_X:t_Y=1:\dfrac{3}{2}=2:3$。@1：比例倒轉；@2：把 $P$ 與 $m$ 都當作正比相乘；@3：把 @2 的比例倒轉。',
    r'$t=\dfrac{mc\Delta T}{P}$: $t_X\propto\dfrac{m}{P}$ and $t_Y\propto\dfrac{3m}{2P}$, so $t_X:t_Y=1:\dfrac{3}{2}=2:3$. @1: ratio inverted; @2: $P$ and $m$ both treated as directly proportional; @3: the ratio in @2 inverted.'))

# H12
r12 = 50 / (1.5 * CW) * 60
Q.append(mc(3,
    r'一個電熱水壺盛有 1.5 kg 的水。在「保溫」模式下，壺內 50 W 的電熱器保持開啟，水溫一直穩定在 70 °C。若此時把電熱器關掉，水溫最初下降的速率約是多少？' + WATER,
    r'An electric kettle contains 1.5 kg of water. In "keep warm" mode, a 50 W heater stays on and the water temperature stays steady at 70 °C. If the heater is now switched off, what is the initial rate of fall of the water temperature? ' + WE,
    '%s °C min$^{-1}$' % sf(r12, 2), ['0 °C min$^{-1}$', '%s °C min$^{-1}$' % sf(r12 / 60, 2), '%s °C min$^{-1}$' % sf(50 * 60 / (1.5 * 4.2), 3)],
    r'水溫穩定，表示散熱率等於電熱器的功率 50 W。關掉電熱器後，水最初仍以 50 W 散熱：$\dfrac{\Delta T}{t}=\dfrac{50}{1.5\times4200}=%s$ °C s$^{-1}=%s$ °C min$^{-1}$。@1：以為溫度不變表示沒有散熱；@2：得出每秒的值卻當作每分鐘；@3：把比熱容量寫成 4.2。' % (sf(r12 / 60, 3), sf(r12, 2)),
    r'A steady temperature means the rate of heat loss equals the heater power, 50 W. Just after switching off, the water still loses heat at 50 W: $\dfrac{\Delta T}{t}=\dfrac{50}{1.5\times4200}=%s$ °C s$^{-1}=%s$ °C min$^{-1}$. @1: a steady temperature is wrongly taken to mean no heat loss; @2: the per-second value is quoted per minute; @3: the specific heat capacity is taken as 4.2.' % (sf(r12 / 60, 3), sf(r12, 2))))

# H13
Q.append(mc(1,
    r'把一杯湯加熱需要 36 kJ 的能量。用一個 300 W 的電熱器加熱，需時多久？假設沒有熱散失。',
    r'Heating a bowl of soup needs 36 kJ of energy. How long does a 300 W heater take? Assume no heat loss.',
    '2.0 min', ['120 min', '0.12 min', '0.0020 min'],
    r'$t=\dfrac{E}{P}=\dfrac{36\times10^{3}}{300}=120$ s $=2.0$ min。@1：把 120 s 誤當作 120 min；@2：沒有把 kJ 換成 J；@3：沒有換 kJ，又多除了 60。',
    r'$t=\dfrac{E}{P}=\dfrac{36\times10^{3}}{300}=120$ s $=2.0$ min. @1: 120 s is mistaken for 120 min; @2: kJ not converted to J; @3: kJ not converted and divided by 60 again.'))

# H14
Q.append(mcs(2,
    r'下列哪些做法可以提高電熱水壺加熱水的效率？\\(1) 在壺身外加一層隔熱物料\\(2) 加熱時蓋上壺蓋\\(3) 把電熱元件安裝在壺的頂部而不是底部',
    r'Which of the following can increase the efficiency of an electric kettle in heating water?\\(1) adding a layer of insulating material outside the kettle\\(2) closing the lid during heating\\(3) placing the heating element at the top of the kettle instead of the bottom',
    '12', ['1', '13', '123'],
    r'(1) 隔熱物料減少經壺身散失的熱；(2) 壺蓋減少蒸發及對流造成的熱散失，兩者都令較多電能傳給水。(3) 電熱元件放在頂部時，熱水留在上層，對流難以把熱帶到下層的水，而且元件附近的水較快變熱、散熱較多，不能提高效率。',
    r'(1) Insulation reduces heat loss through the kettle wall; (2) the lid reduces heat loss by evaporation and convection, so more electrical energy goes to the water. (3) With the element at the top, hot water stays at the top and convection cannot carry heat down to the lower water; the water near the element gets hot quickly and loses more heat, so efficiency is not improved.'))

# H15
Pn = 2.0 * CW * 60 / (8 * 60)
Lr = 1200 - Pn
t15 = 2.0 * CW * 60 / (600 - Lr) / 60
chk(Lr, 150)
Q.append(mc(3,
    r'一個 1.2 kW 的電熱器用 8.0 分鐘把 2.0 kg 的水由 25 °C 加熱至 85 °C。若改用 600 W 的電熱器把同一份水由 25 °C 加熱至 85 °C，需時多久？假設兩次加熱時水散熱的平均速率相同。' + WATER,
    r'A 1.2 kW heater takes 8.0 minutes to heat 2.0 kg of water from 25 °C to 85 °C. If a 600 W heater is used instead to heat the same water from 25 °C to 85 °C, how long does it take? Assume the average rate of heat loss is the same in both cases. ' + WE,
    '%s min' % sf(t15), ['16.0 min', '14.0 min', '%s min' % sf(2.0 * CW * 60 / (600 + Lr) / 60)],
    r'水吸收能量 $=2.0\times4200\times60=%s$ J，第一次的淨功率 $=\dfrac{%s}{480}=%s$ W，散熱率 $=1200-%s=%s$ W。第二次淨功率 $=600-%s=%s$ W，$t=\dfrac{%s}{%s}=%s$ s $=%s$ min。@1：以為功率減半時間便加倍；@2：忽略散熱；@3：把散熱率加到功率上。' % (g(2.0 * CW * 60), g(2.0 * CW * 60), g(Pn), g(Pn), g(Lr), g(Lr), g(600 - Lr), g(2.0 * CW * 60), g(600 - Lr), g(t15 * 60), sf(t15)),
    r'Energy absorbed by water $=2.0\times4200\times60=%s$ J; net power in the first case $=\dfrac{%s}{480}=%s$ W, so the loss rate $=1200-%s=%s$ W. Net power in the second case $=600-%s=%s$ W, $t=\dfrac{%s}{%s}=%s$ s $=%s$ min. @1: assumes halving the power doubles the time; @2: heat loss ignored; @3: the loss rate is added to the power.' % (g(2.0 * CW * 60), g(2.0 * CW * 60), g(Pn), g(Pn), g(Lr), g(Lr), g(600 - Lr), g(2.0 * CW * 60), g(600 - Lr), g(t15 * 60), sf(t15))))

# H16
E16 = 1000 * 120 + 500 * 240
T16 = 20 + E16 / (1.5 * CW)
Q.append(mc(2,
    r'把 1.5 kg、20 °C 的水放在電熱板上。電熱板先以 1.0 kW 加熱 2.0 分鐘，再調低至 500 W 加熱 4.0 分鐘。假設沒有熱散失，水的末溫是多少？' + WATER,
    r'1.5 kg of water at 20 °C is placed on a hot plate. The hot plate heats at 1.0 kW for 2.0 minutes and then at 500 W for 4.0 minutes. Assuming no heat loss, what is the final temperature of the water? ' + WE,
    '%s °C' % sf(T16), ['%s °C' % sf(T16 - 20), '%s °C' % sf(20 + 1000 * 360 / (1.5 * CW)), '%s °C' % sf(20 + 500 * 360 / (1.5 * CW))],
    r'總能量 $=1000\times120+500\times240=%s$ J，$\Delta T=\dfrac{%s}{1.5\times4200}=%s$ °C，末溫 $=%s$ °C。@1：忘記加初溫；@2：整整 6 分鐘都用 1.0 kW 計；@3：整整 6 分鐘都用 500 W 計。' % (sci(E16, 2), sci(E16, 2), sf(T16 - 20), sf(T16)),
    r'Total energy $=1000\times120+500\times240=%s$ J, $\Delta T=\dfrac{%s}{1.5\times4200}=%s$ °C, final temperature $=%s$ °C. @1: initial temperature not added; @2: 1.0 kW used for all 6 minutes; @3: 500 W used for all 6 minutes.' % (sci(E16, 2), sci(E16, 2), sf(T16 - 20), sf(T16))))

# H17
E17 = 0.25 * 3900 * 35
Pu = E17 / 90
Pt17 = Pu / 0.70
Q.append(mc(2,
    r'一部暖奶器要在 90 s 內把 0.25 kg 的奶（比熱容量 = 3900 J kg$^{-1}$ °C$^{-1}$）由 5 °C 加熱至 40 °C。暖奶器的效率為 70\%。暖奶器的功率最少要多大？',
    r'A milk warmer must heat 0.25 kg of milk (specific heat capacity $=3900$ J kg$^{-1}$ °C$^{-1}$) from 5 °C to 40 °C in 90 s. The efficiency of the warmer is 70\%. What is the minimum power of the warmer?',
    '%s W' % sf(Pt17), ['%s W' % sf(Pu), '%s W' % sf(Pu * 0.7), '%s W' % sf(Pt17 / 60)],
    r'有用能量 $=0.25\times3900\times35=%s$ J，有用功率 $=\dfrac{%s}{90}=%s$ W，所需功率 $=\dfrac{%s}{0.70}=%s$ W。@1：沒有計效率；@2：把效率乘而不是除；@3：把 90 s 當作 90 min。' % (g(E17), g(E17), sf(Pu), sf(Pu), sf(Pt17)),
    r'Useful energy $=0.25\times3900\times35=%s$ J, useful power $=\dfrac{%s}{90}=%s$ W, required power $=\dfrac{%s}{0.70}=%s$ W. @1: efficiency ignored; @2: multiplied by the efficiency instead of dividing; @3: 90 s is taken as 90 min.' % (g(E17), g(E17), sf(Pu), sf(Pu), sf(Pt17))))

# ---------------- heater SQ ----------------
E1 = 2200 * 180
T1 = 25 + 0.9 * E1 / (1.5 * CW)
Q.append(sq(1,
    r'圖示一個電熱水壺的銘牌。壺內盛有 1.5 kg、25 °C 的水。' + WATER,
    r'The figure shows the rating plate of an electric kettle. The kettle contains 1.5 kg of water at 25 °C. ' + WE,
    [P(2, 3, r'電熱水壺在正常操作下開啟 3.0 分鐘，求它消耗的電能。', r'The kettle works normally for 3.0 minutes. Find the electrical energy it uses.',
       r'$E=Pt=2200\times3.0\times60$ \quad 1M\\$=%s$ J \quad 1A' % sci(E1), r'$E=Pt=2200\times3.0\times60$ \quad 1M\\$=%s$ J \quad 1A' % sci(E1), '1M+1A'),
     P(3, 4, r'若電熱水壺的效率為 90\%，求 3.0 分鐘後水的溫度。', r'If the efficiency of the kettle is 90\%, find the water temperature after 3.0 minutes.',
       r'水吸收的能量 $=0.90\times%s=%s$ J \quad 1M\\$\Delta T=\dfrac{%s}{1.5\times4200}=%s$ °C \quad 1M\\末溫 $=25+%s=%s$ °C \quad 1A' % (sci(E1), sci(0.9 * E1), sci(0.9 * E1), sf(T1 - 25), sf(T1 - 25), sf(T1)),
       r'Energy absorbed by water $=0.90\times%s=%s$ J \quad 1M\\$\Delta T=\dfrac{%s}{1.5\times4200}=%s$ °C \quad 1M\\Final temperature $=25+%s=%s$ °C \quad 1A' % (sci(E1), sci(0.9 * E1), sci(0.9 * E1), sf(T1 - 25), sf(T1 - 25), sf(T1)), '1M+1M+1A'),
     P(1, 2, r'電熱水壺的效率不是 100\%。寫出一個原因。', r'The efficiency of the kettle is not 100\%. State one reason.',
       r'部分能量用來加熱壺身／部分能量散失到周圍空氣（或水蒸發帶走能量）。 \quad 1', r'Some energy is used to heat the kettle body / some energy is lost to the surrounding air (or carried away by evaporation). \quad 1', '1')],
    **ttable([('額定電壓', ['220 V']), ('額定功率', ['2200 W']), ('容量', ['1.7 L'])],
             [('rated voltage', ['220 V']), ('rated power', ['2200 W']), ('capacity', ['1.7 L'])], hw=2.8, cw=2.0)))

T2o = 16 + 9000 / (0.12 * CW)
r2 = 9000 / (CW * 30)
Q.append(sq(2,
    r'圖示一個 9.0 kW 的流水式電熱水器。冷水以 0.12 kg s$^{-1}$ 的穩定流率流經電熱元件，入水溫度為 16 °C。假設電熱元件的能量全部被水吸收。' + WATER,
    r'The figure shows a 9.0 kW instantaneous electric water heater. Cold water flows steadily past the heating element at 0.12 kg s$^{-1}$, entering at 16 °C. Assume all the energy from the element is absorbed by the water. ' + WE,
    [P(2, 3, r'求出水溫度。', r'Find the outlet water temperature.',
       r'$P=\dfrac{m}{t}c\Delta T$：$9000=0.12\times4200\times\Delta T$，$\Delta T=%s$ °C \quad 1M\\出水溫度 $=16+%s=%s$ °C \quad 1A' % (sf(T2o - 16), sf(T2o - 16), sf(T2o)),
       r'$P=\dfrac{m}{t}c\Delta T$: $9000=0.12\times4200\times\Delta T$, $\Delta T=%s$ °C \quad 1M\\Outlet temperature $=16+%s=%s$ °C \quad 1A' % (sf(T2o - 16), sf(T2o - 16), sf(T2o)), '1M+1A'),
     P(2, 3, r'冬天時入水溫度降至 10 °C。要得到 40 °C 的出水，水的流率最大是多少？', r'In winter the inlet temperature falls to 10 °C. What is the maximum flow rate for the outlet water to be at 40 °C?',
       r'$9000=\dfrac{m}{t}\times4200\times(40-10)$ \quad 1M\\$\dfrac{m}{t}=%s$ kg s$^{-1}$ \quad 1A' % sf(r2), r'$9000=\dfrac{m}{t}\times4200\times(40-10)$ \quad 1M\\$\dfrac{m}{t}=%s$ kg s$^{-1}$ \quad 1A' % sf(r2), '1M+1A'),
     P(1, 2, r'解釋為何把水流調小，出水會較熱。', r'Explain why the outlet water becomes hotter when the flow is turned down.',
       r'每秒供給的能量不變，但每秒流過的水質量較少，所以每 kg 水吸收較多能量，溫度升幅較大。 \quad 1', r'The energy supplied per second is unchanged but a smaller mass of water passes each second, so each kg of water gains more energy and its temperature rise is larger. \quad 1', '1')],
    fig_zh=fig_flow('zh', '9.0 kW', '16 °C', '', '0.12 kg s$^{-1}$'), fig_en=fig_flow('en', '9.0 kW', '16 °C', '', '0.12 kg s$^{-1}$')))

t3 = 60 * CW * 1.0 / 40
Q.append(sq(3,
    r'一個魚缸盛有 60 kg 的水。缸內一個 100 W 的電熱器由恆溫器控制，使水溫保持在 26 °C。觀察所得，長時間來看電熱器平均只有 40\% 的時間開啟。' + WATER,
    r'A fish tank contains 60 kg of water. A 100 W heater controlled by a thermostat keeps the water at 26 °C. Over a long period, the heater is found to be switched on for only 40\% of the time on average. ' + WE,
    [P(2, 3, r'求水散熱到周圍的平均速率，並解釋你的答案。', r'Find the average rate of heat loss from the water to the surroundings. Explain your answer.',
       r'水溫保持不變，所以平均散熱率 = 電熱器平均供熱率 \quad 1\\$=0.40\times100=40$ W \quad 1A', r'The water temperature stays constant, so the average rate of heat loss = average rate of heat supply \quad 1\\$=0.40\times100=40$ W \quad 1A', '1+1A'),
     P(2, 3, r'某晚電熱器損壞。假設水仍以 (a) 的速率散熱，估算水溫下降 1.0 °C 所需的時間（以分鐘為單位）。', r'One night the heater breaks down. Assuming the water still loses heat at the rate in (a), estimate the time for the water temperature to fall by 1.0 °C, in minutes.',
       r'$t=\dfrac{mc\Delta T}{P}=\dfrac{60\times4200\times1.0}{40}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (g(t3), g(t3 / 60)), r'$t=\dfrac{mc\Delta T}{P}=\dfrac{60\times4200\times1.0}{40}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (g(t3), g(t3 / 60)), '1M+1A'),
     P(2, 3, r'實際上，水溫由 26 °C 再下降 1.0 °C 所需的時間會比 (b) 的估算長還是短？解釋你的答案。', r'In practice, will the time for the water to cool by a further 1.0 °C be longer or shorter than the estimate in (b)? Explain your answer.',
       r'較長。 \quad 1\\水溫下降後與周圍的溫差變小，散熱率減少，所以降溫較慢。 \quad 1', r'Longer. \quad 1\\As the water cools, the temperature difference with the surroundings decreases, so the rate of heat loss decreases and cooling is slower. \quad 1', '1+1')]))

tt = [0, 1, 2, 3, 4]
th = [round(18.0 + 0.85 * 650 * 60 / (1.8 * CW) * x, 1) for x in tt]
rate4 = (th[-1] - th[0]) / 240
Pa = 1.8 * CW * rate4
Q.append(sq(2,
    r'一個 650 W 的電熱器加熱 1.8 kg 的水，學生每分鐘記錄一次水溫，結果如下表。' + WATER,
    r'A 650 W heater heats 1.8 kg of water. A student records the water temperature every minute, as shown in the table. ' + WE,
    [P(2, 3, r'求水溫上升的速率，以 °C s$^{-1}$ 為單位。', r'Find the rate of rise of water temperature in °C s$^{-1}$.',
       r'速率 $=\dfrac{%s-%s}{4\times60}$ \quad 1M\\$=%s$ °C s$^{-1}$ \quad 1A' % (th[-1], th[0], sf(rate4)), r'Rate $=\dfrac{%s-%s}{4\times60}$ \quad 1M\\$=%s$ °C s$^{-1}$ \quad 1A' % (th[-1], th[0], sf(rate4)), '1M+1A'),
     P(2, 3, r'求水吸收能量的速率。', r'Find the rate at which the water absorbs energy.',
       r'$\dfrac{Q}{t}=mc\dfrac{\Delta T}{t}=1.8\times4200\times%s$ \quad 1M\\$=%s$ W \quad 1A' % (sf(rate4), sf(Pa)), r'$\dfrac{Q}{t}=mc\dfrac{\Delta T}{t}=1.8\times4200\times%s$ \quad 1M\\$=%s$ W \quad 1A' % (sf(rate4), sf(Pa)), '1M+1A'),
     P(2, 2, r'求電熱器加熱水的效率。', r'Find the efficiency of the heater in heating the water.',
       r'效率 $=\dfrac{%s}{650}$ \quad 1M\\$=%s$ \quad 1A' % (sf(Pa), pct(Pa / 650)), r'Efficiency $=\dfrac{%s}{650}$ \quad 1M\\$=%s$ \quad 1A' % (sf(Pa), pct(Pa / 650)), '1M+1A'),
     P(1, 2, r'提出一個改善實驗的方法，使水吸收能量的速率更接近 650 W。', r'Suggest one way to improve the set-up so that the rate of energy absorption by the water is closer to 650 W.',
       r'用隔熱物料包着容器／加蓋／把電熱器完全浸沒在水中（任何一項）。 \quad 1', r'Wrap the container with insulating material / cover it with a lid / immerse the heater completely in the water (any one). \quad 1', '1')],
    **ttable([('時間 / min', [str(x) for x in tt]), ('水溫 / °C', ['%.1f' % x for x in th])],
             [('time / min', [str(x) for x in tt]), ('temperature / °C', ['%.1f' % x for x in th])], hw=3.2, cw=1.3)))

Tm = (2.75 * 90 + 0.25 * 20) / 3.0
t5 = 3.0 * CW * (90 - Tm) / (0.9 * 600)
Q.append(sq(3,
    r'一部飲水機的熱水缸盛有 3.0 kg、90 °C 的熱水。每倒出一杯 0.25 kg 的熱水，便有 0.25 kg、20 °C 的冷水流入缸內，並與缸內的熱水完全混合。缸內有一個 600 W、效率為 90\% 的電熱器。忽略熱水缸本身吸收的能量。' + WATER,
    r'The hot-water tank of a water dispenser holds 3.0 kg of water at 90 °C. Each time a 0.25 kg cup of hot water is drawn, 0.25 kg of cold water at 20 °C flows into the tank and mixes completely with the water there. The tank has a 600 W heater of efficiency 90\%. Ignore the energy absorbed by the tank itself. ' + WE,
    [P(2, 3, r'倒出一杯熱水後，求缸內水的溫度。', r'After one cup is drawn, find the temperature of the water in the tank.',
       r'$2.75\times4200\times(90-T)=0.25\times4200\times(T-20)$ \quad 1M\\$T=%s$ °C \quad 1A' % sf(Tm), r'$2.75\times4200\times(90-T)=0.25\times4200\times(T-20)$ \quad 1M\\$T=%s$ °C \quad 1A' % sf(Tm), '1M+1A'),
     P(3, 4, r'求電熱器把缸內的水重新加熱至 90 °C 所需的時間。', r'Find the time for the heater to reheat the water in the tank to 90 °C.',
       r'所需能量 $=3.0\times4200\times(90-%s)=%s$ J \quad 1M\\$0.90\times600\times t=%s$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(Tm), sf(3.0 * CW * (90 - Tm)), sf(3.0 * CW * (90 - Tm)), sf(t5)),
       r'Energy needed $=3.0\times4200\times(90-%s)=%s$ J \quad 1M\\$0.90\times600\times t=%s$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(Tm), sf(3.0 * CW * (90 - Tm)), sf(3.0 * CW * (90 - Tm)), sf(t5)), '1M+1M+1A'),
     P(2, 3, r'若一次過倒出兩杯熱水（共 0.50 kg，同樣以 20 °C 冷水補充），重新加熱所需的時間是否變為兩倍？解釋你的答案。', r'If two cups (0.50 kg in total) are drawn at once and replaced by cold water at 20 °C in the same way, is the reheating time doubled? Explain your answer.',
       r'是。 \quad 1\\重新加熱所需的能量等於把補充的冷水由 20 °C 加熱至 90 °C 的能量（$0.25\times4200\times70$ 對比 $0.50\times4200\times70$），與補充水的質量成正比，所以時間變為兩倍。 \quad 1',
       r'Yes. \quad 1\\The energy needed equals the energy to heat the added cold water from 20 °C to 90 °C ($0.25\times4200\times70$ versus $0.50\times4200\times70$), which is proportional to the mass added, so the time doubles. \quad 1', '1+1')]))
chk(3.0 * CW * (90 - Tm), 0.25 * CW * 70)

EA = 1.5 * CW * 82
Q.append(sq(2,
    r'下表列出兩個電熱水壺的資料。每個電熱水壺都用來把 1.5 kg 的水由 18 °C 加熱至 100 °C。' + WATER,
    r'The table gives data for two electric kettles. Each kettle is used to heat 1.5 kg of water from 18 °C to 100 °C. ' + WE,
    [P(2, 3, r'求每個電熱水壺把能量傳給水的速率。', r'Find the rate at which each kettle transfers energy to the water.',
       r'A：$0.90\times1800=%s$ W \quad 1A\\B：$0.75\times2400=%s$ W \quad 1A' % (g(1620), g(1800)), r'A: $0.90\times1800=%s$ W \quad 1A\\B: $0.75\times2400=%s$ W \quad 1A' % (g(1620), g(1800)), '1A+1A'),
     P(2, 3, r'哪個電熱水壺把水煮沸所需的時間較短？以計算支持你的答案。', r'Which kettle takes a shorter time to boil the water? Support your answer with calculation.',
       r'水需要 $1.5\times4200\times82=%s$ J；A：$t=%s$ s，B：$t=%s$ s \quad 1M\\B 較快。 \quad 1A' % (sci(EA), sf(EA / 1620), sf(EA / 1800)), r'Water needs $1.5\times4200\times82=%s$ J; A: $t=%s$ s, B: $t=%s$ s \quad 1M\\B is faster. \quad 1A' % (sci(EA), sf(EA / 1620), sf(EA / 1800)), '1M+1A'),
     P(2, 3, r'哪個電熱水壺把水煮沸所消耗的電能較少？以計算支持你的答案。', r'Which kettle uses less electrical energy to boil the water? Support your answer with calculation.',
       r'A：$\dfrac{%s}{0.90}=%s$ J；B：$\dfrac{%s}{0.75}=%s$ J \quad 1M\\A 消耗較少電能。 \quad 1A' % (sci(EA), sci(EA / 0.9), sci(EA), sci(EA / 0.75)), r'A: $\dfrac{%s}{0.90}=%s$ J; B: $\dfrac{%s}{0.75}=%s$ J \quad 1M\\A uses less electrical energy. \quad 1A' % (sci(EA), sci(EA / 0.9), sci(EA), sci(EA / 0.75)), '1M+1A')],
    **ttable([('電熱水壺', ['A', 'B']), ('功率', ['1800 W', '2400 W']), ('效率', [r'90\%', r'75\%'])],
             [('kettle', ['A', 'B']), ('power', ['1800 W', '2400 W']), ('efficiency', [r'90\%', r'75\%'])], hw=2.4, cw=1.8)))

Em, Eb, Ewb = 0.15 * 3900 * 30, 0.12 * 840 * 30, 0.20 * CW * 30
Et = Em + Eb + Ewb
Q.append(sq(2,
    r'一個暖奶器的水槽盛有 0.20 kg 的水。把一個盛有 0.15 kg 奶的玻璃奶樽（玻璃質量 0.12 kg）放入水中，然後用 300 W 的電熱器加熱，直至水、奶樽和奶的溫度都由 8 °C 升至 38 °C。（奶的比熱容量 = 3900 J kg$^{-1}$ °C$^{-1}$；玻璃的比熱容量 = 840 J kg$^{-1}$ °C$^{-1}$；水的比熱容量 = 4200 J kg$^{-1}$ °C$^{-1}$）假設沒有熱散失到周圍。',
    r'The water bath of a bottle warmer holds 0.20 kg of water. A glass bottle (glass mass 0.12 kg) containing 0.15 kg of milk is placed in the water, which is then heated by a 300 W heater until the water, bottle and milk all rise from 8 °C to 38 °C. (Specific heat capacities: milk $=3900$, glass $=840$, water $=4200$ J kg$^{-1}$ °C$^{-1}$.) Assume no heat loss to the surroundings.',
    [P(3, 4, r'求所需的總能量。', r'Find the total energy needed.',
       r'奶：$0.15\times3900\times30=%s$ J；玻璃：$0.12\times840\times30=%s$ J；水：$0.20\times4200\times30=%s$ J \quad 2M\\總能量 $=%s$ J \quad 1A' % (g(Em), g(Eb), g(Ewb), sci(Et)),
       r'Milk: $0.15\times3900\times30=%s$ J; glass: $0.12\times840\times30=%s$ J; water: $0.20\times4200\times30=%s$ J \quad 2M\\Total $=%s$ J \quad 1A' % (g(Em), g(Eb), g(Ewb), sci(Et)), '2M+1A'),
     P(2, 3, r'求所需的時間。', r'Find the time needed.', r'$t=\dfrac{%s}{300}$ \quad 1M\\$=%s$ s \quad 1A' % (sci(Et), sf(Et / 300)), r'$t=\dfrac{%s}{300}$ \quad 1M\\$=%s$ s \quad 1A' % (sci(Et), sf(Et / 300)), '1M+1A'),
     P(2, 2, r'電熱器供給的能量中，有多少百分比傳給了奶？', r'What percentage of the energy supplied by the heater goes to the milk?',
       r'$\dfrac{%s}{%s}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % (g(Em), sci(Et), pct(Em / Et)), r'$\dfrac{%s}{%s}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % (g(Em), sci(Et), pct(Em / Et)), '1M+1A')]))

C8 = 2000 * 92 / 80 - 0.5 * CW
t8 = (C8 + 1.5 * CW) * 80 / 2000
chk(C8, 200)
chk((C8 + 1.0 * CW) * 80 / 2000, 176)
Q.append(sq(3,
    r'一名學生用一個 2000 W 的電熱水壺把不同質量的水由 20 °C 加熱至 100 °C，記錄所需時間如下表。假設沒有熱散失到周圍，但壺身會吸收能量。' + WATER,
    r'A student uses a 2000 W electric kettle to heat different masses of water from 20 °C to 100 °C and records the times in the table. Assume no heat is lost to the surroundings, but the kettle body absorbs energy. ' + WE,
    [P(2, 3, r'求兩次加熱中電熱水壺供給的能量。', r'Find the energy supplied by the kettle in each case.',
       r'0.50 kg：$2000\times92=%s$ J \quad 1A\\1.00 kg：$2000\times176=%s$ J \quad 1A' % (sci(184000), sci(352000)), r'0.50 kg: $2000\times92=%s$ J \quad 1A\\1.00 kg: $2000\times176=%s$ J \quad 1A' % (sci(184000), sci(352000)), '1A+1A'),
     P(2, 3, r'利用 0.50 kg 的數據，求壺身的熱容量。', r'Using the data for 0.50 kg, find the heat capacity of the kettle body.',
       r'$%s=(C+0.50\times4200)\times80$ \quad 1M\\$C=%s$ J °C$^{-1}$ \quad 1A' % (sci(184000), g(C8)), r'$%s=(C+0.50\times4200)\times80$ \quad 1M\\$C=%s$ J °C$^{-1}$ \quad 1A' % (sci(184000), g(C8)), '1M+1A'),
     P(2, 3, r'預測把 1.50 kg 的水由 20 °C 加熱至 100 °C 所需的時間。', r'Predict the time needed to heat 1.50 kg of water from 20 °C to 100 °C.',
       r'$2000t=(%s+1.50\times4200)\times80$ \quad 1M\\$t=%s$ s \quad 1A' % (g(C8), g(t8)), r'$2000t=(%s+1.50\times4200)\times80$ \quad 1M\\$t=%s$ s \quad 1A' % (g(C8), g(t8)), '1M+1A'),
     P(1, 2, r'解釋為何加熱較多水時，用來加熱壺身的能量所佔的百分比較小。', r'Explain why the percentage of energy used to heat the kettle body is smaller when more water is heated.',
       r'壺身吸收的能量 $C\Delta T$ 固定，而總能量隨水的質量增加，所以所佔百分比較小。 \quad 1', r'The energy absorbed by the body, $C\Delta T$, is fixed while the total energy increases with the mass of water, so its percentage is smaller. \quad 1', '1')],
    **ttable([('水的質量 / kg', ['0.50', '1.00']), ('所需時間 / s', ['92', '176'])],
             [('mass of water / kg', ['0.50', '1.00']), ('time taken / s', ['92', '176'])], hw=3.4, cw=1.6)))

E9 = 40 * 360
dT9 = E9 / (1.5 * 385)
Q.append(sq(1,
    r'圖示一塊 1.5 kg 的銅塊，外面包有隔熱物料。一個 40 W 的電熱器插入銅塊中，開啟了 6.0 分鐘。（銅的比熱容量 = 385 J kg$^{-1}$ °C$^{-1}$）',
    r'The figure shows a 1.5 kg copper block wrapped in insulation. A 40 W heater inserted in the block is switched on for 6.0 minutes. (Specific heat capacity of copper $=385$ J kg$^{-1}$ °C$^{-1}$)',
    [P(2, 3, r'求電熱器供給的能量。', r'Find the energy supplied by the heater.', r'$E=Pt=40\times6.0\times60$ \quad 1M\\$=%s$ J \quad 1A' % g(E9), r'$E=Pt=40\times6.0\times60$ \quad 1M\\$=%s$ J \quad 1A' % g(E9), '1M+1A'),
     P(2, 3, r'假設沒有熱散失，求銅塊的溫度上升。', r'Assuming no heat loss, find the temperature rise of the block.', r'$\Delta T=\dfrac{%s}{1.5\times385}$ \quad 1M\\$=%s$ °C \quad 1A' % (g(E9), sf(dT9)), r'$\Delta T=\dfrac{%s}{1.5\times385}$ \quad 1M\\$=%s$ °C \quad 1A' % (g(E9), sf(dT9)), '1M+1A'),
     P(1, 2, r'為甚麼要用隔熱物料包着銅塊？', r'Why is the block wrapped in insulation?', r'減少銅塊散失到周圍的熱。 \quad 1', r'To reduce heat loss from the block to the surroundings. \quad 1', '1')],
    fig_zh=fig_block('zh', '40 W', '1.5 kg', name=('銅塊', 'copper')), fig_en=fig_block('en', '40 W', '1.5 kg', name=('銅塊', 'copper'))))

E10 = 80 * CW * 42
Q.append(sq(1,
    r'一個儲水式電熱水爐的功率為 3.0 kW，用來把 80 kg 的水由 18 °C 加熱至 60 °C。' + WATER,
    r'A storage electric water heater of power 3.0 kW heats 80 kg of water from 18 °C to 60 °C. ' + WE,
    [P(2, 3, r'求水吸收的能量。', r'Find the energy absorbed by the water.', r'$Q=80\times4200\times(60-18)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E10), r'$Q=80\times4200\times(60-18)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E10), '1M+1A'),
     P(2, 3, r'假設沒有熱散失，求所需的時間，以小時為單位。', r'Assuming no heat loss, find the time needed in hours.', r'$t=\dfrac{%s}{3000}=%s$ s \quad 1M\\$=%s$ h \quad 1A' % (sci(E10), g(E10 / 3000), sf(E10 / 3000 / 3600)), r'$t=\dfrac{%s}{3000}=%s$ s \quad 1M\\$=%s$ h \quad 1A' % (sci(E10), g(E10 / 3000), sf(E10 / 3000 / 3600)), '1M+1A'),
     P(2, 2, r'實際上部分能量散失到周圍，電熱水爐的效率只有 90\%。求它把水加熱至 60 °C 實際消耗的電能。', r'In practice some energy is lost to the surroundings and the efficiency of the heater is only 90\%. Find the electrical energy actually used to heat the water to 60 °C.', r'$E=\dfrac{%s}{0.90}$ \quad 1M\\$=%s$ J \quad 1A' % (sci(E10), sci(E10 / 0.9)), r'$E=\dfrac{%s}{0.90}$ \quad 1M\\$=%s$ J \quad 1A' % (sci(E10), sci(E10 / 0.9)), '1M+1A')]))

# ---------------- heater S ----------------
d1 = 1500 * 300 / (3.0 * CW)
Q.append(s(1, 2, 3, r'一個 1.5 kW 的浸沒式電熱器放入 3.0 kg 的水中，開啟 5.0 分鐘。假設沒有熱散失，求水的溫度上升。' + WATER,
    r'A 1.5 kW immersion heater is placed in 3.0 kg of water and switched on for 5.0 minutes. Assuming no heat loss, find the temperature rise of the water. ' + WE,
    r'$1500\times5.0\times60=3.0\times4200\times\Delta T$ \quad 1M\\$\Delta T=%s$ °C \quad 1A' % sf(d1), r'$1500\times5.0\times60=3.0\times4200\times\Delta T$ \quad 1M\\$\Delta T=%s$ °C \quad 1A' % sf(d1)))

P2 = 0.60 * 2000 * 50 / 120 / 0.80
chk(P2, 625)
Q.append(s(2, 3, 4, r'一個效率為 80\% 的電熱器要在 2.0 分鐘內把 0.60 kg 的油（比熱容量 = 2000 J kg$^{-1}$ °C$^{-1}$）的溫度提高 50 °C。求電熱器所需的功率。',
    r'A heater of efficiency 80\% must raise the temperature of 0.60 kg of oil (specific heat capacity $=2000$ J kg$^{-1}$ °C$^{-1}$) by 50 °C in 2.0 minutes. Find the power of the heater needed.',
    r'有用能量 $=0.60\times2000\times50=%s$ J \quad 1M\\$0.80\times P\times120=%s$ \quad 1M\\$P=%s$ W \quad 1A' % (g(60000), g(60000), g(P2)),
    r'Useful energy $=0.60\times2000\times50=%s$ J \quad 1M\\$0.80\times P\times120=%s$ \quad 1M\\$P=%s$ W \quad 1A' % (g(60000), g(60000), g(P2))))

r3 = (400 - 60) / (0.50 * 2500) * 60
Q.append(s(2, 2, 3, r'一個 400 W 的電熱器加熱 0.50 kg 的液體（比熱容量 = 2500 J kg$^{-1}$ °C$^{-1}$），期間液體以 60 W 的速率散熱。求液體溫度上升的速率，以 °C min$^{-1}$ 為單位。',
    r'A 400 W heater heats 0.50 kg of a liquid (specific heat capacity $=2500$ J kg$^{-1}$ °C$^{-1}$) while the liquid loses heat at 60 W. Find the rate of rise of the liquid temperature in °C min$^{-1}$.',
    r'$\dfrac{\Delta T}{t}=\dfrac{400-60}{0.50\times2500}=%s$ °C s$^{-1}$ \quad 1M\\$=%s$ °C min$^{-1}$ \quad 1A' % (sf(r3 / 60), sf(r3)),
    r'$\dfrac{\Delta T}{t}=\dfrac{400-60}{0.50\times2500}=%s$ °C s$^{-1}$ \quad 1M\\$=%s$ °C min$^{-1}$ \quad 1A' % (sf(r3 / 60), sf(r3))))

r4 = 4500 / (CW * 25)
Q.append(s(2, 2, 3, r'一個 4.5 kW 的流水式電熱器使流經的水溫度上升 25 °C。假設電熱器的能量全部被水吸收，求水的流率（kg s$^{-1}$）。' + WATER,
    r'A 4.5 kW instantaneous heater raises the temperature of the water flowing through it by 25 °C. Assuming all the energy is absorbed by the water, find the flow rate of the water in kg s$^{-1}$. ' + WE,
    r'$4500=\dfrac{m}{t}\times4200\times25$ \quad 1M\\$\dfrac{m}{t}=%s$ kg s$^{-1}$ \quad 1A' % sf(r4), r'$4500=\dfrac{m}{t}\times4200\times25$ \quad 1M\\$\dfrac{m}{t}=%s$ kg s$^{-1}$ \quad 1A' % sf(r4)))

d5 = 12 * (4200 / 2100) * (0.30 / 0.45) * (3.0 / 2.0)
chk(d5, 24)
Q.append(s(3, 3, 4, r'一個電熱器用 2.0 分鐘把 0.30 kg 的水的溫度提高 12 °C。用同一電熱器加熱 0.45 kg 的某液體（比熱容量 = 2100 J kg$^{-1}$ °C$^{-1}$）3.0 分鐘，液體的溫度上升多少？假設沒有熱散失。' + WATER,
    r'A heater takes 2.0 minutes to raise the temperature of 0.30 kg of water by 12 °C. The same heater heats 0.45 kg of a liquid (specific heat capacity $=2100$ J kg$^{-1}$ °C$^{-1}$) for 3.0 minutes. What is the temperature rise of the liquid? Assume no heat loss. ' + WE,
    r'$P=\dfrac{0.30\times4200\times12}{120}=126$ W \quad 1M\\$126\times180=0.45\times2100\times\Delta T$ \quad 1M\\$\Delta T=%s$ °C \quad 1A' % g(d5),
    r'$P=\dfrac{0.30\times4200\times12}{120}=126$ W \quad 1M\\$126\times180=0.45\times2100\times\Delta T$ \quad 1M\\$\Delta T=%s$ °C \quad 1A' % g(d5)))
chk(0.30 * CW * 12 / 120, 126)

Q.append(s(1, 2, 2, r'一個 2.0 kW 的電暖爐開啟了 6.0 分鐘。求它消耗的電能，以 kJ 為單位。', r'A 2.0 kW electric heater is switched on for 6.0 minutes. Find the electrical energy used, in kJ.',
    r'$E=2000\times6.0\times60$ \quad 1M\\$=720$ kJ \quad 1A', r'$E=2000\times6.0\times60$ \quad 1M\\$=720$ kJ \quad 1A'))

e7 = 1.5 * CW * 75 / (2400 * 240)
Q.append(s(2, 3, 3, r'一個 2.4 kW 的電熱水壺用 4.0 分鐘把 1.5 kg 的水由 25 °C 加熱至 100 °C。求電熱水壺的效率。' + WATER,
    r'A 2.4 kW electric kettle takes 4.0 minutes to heat 1.5 kg of water from 25 °C to 100 °C. Find the efficiency of the kettle. ' + WE,
    r'有用能量 $=1.5\times4200\times75=%s$ J \quad 1M\\總能量 $=2400\times240=%s$ J \quad 1M\\效率 $=%s$ \quad 1A' % (sci(472500), sci(576000), pct(e7)),
    r'Useful energy $=1.5\times4200\times75=%s$ J \quad 1M\\Total energy $=2400\times240=%s$ J \quad 1M\\Efficiency $=%s$ \quad 1A' % (sci(472500), sci(576000), pct(e7))))

# =====================================================================
# 課題 mix：混合與熱平衡  (MC 17, SQ 10, S 7)
# =====================================================================
T = 'mix'


def tmix(*items):
    """items: (熱容量 mc, 初溫) …，回傳末溫。"""
    return sum(C * t for C, t in items) / sum(C for C, t in items)


# M1
T1m = tmix((0.25 * CW, 85), (0.50 * CW, 13))
chk(T1m, 37)
Q.append(mc(1,
    r'把 0.25 kg、85 °C 的熱水倒入 0.50 kg、13 °C 的冷水中。假設沒有熱散失，混合後的水溫是多少？',
    r'0.25 kg of hot water at 85 °C is poured into 0.50 kg of cold water at 13 °C. Assuming no heat loss, what is the temperature after mixing?',
    '%s °C' % g(T1m), ['%s °C' % g((85 + 13) / 2), '%s °C' % g(tmix((0.50, 85), (0.25, 13))), '%s °C' % g(T1m - 13)],
    r'$0.25\times4200\times(85-T)=0.50\times4200\times(T-13)$，$T=37$ °C。@1：直接把兩個溫度平均；@2：把兩份水的質量對調；@3：得出溫度變化而非末溫。',
    r'$0.25\times4200\times(85-T)=0.50\times4200\times(T-13)$, $T=37$ °C. @1: the two temperatures are simply averaged; @2: the masses are swapped; @3: the temperature change is given instead of the final temperature.'))

# M2
Q.append(mc(1,
    r'一名學生把一塊熱銅塊放入一杯冷水中，並一邊攪拌一邊用溫度計量度水溫。假設沒有熱散失到周圍。他怎樣知道銅塊與水已達至熱平衡？',
    r'A student puts a hot copper block into a cup of cold water, stirs the water and measures its temperature with a thermometer. Assume no heat loss to the surroundings. How can he tell that the block and the water have reached thermal equilibrium?',
    ('水溫不再上升，保持穩定。', 'The water temperature stops rising and stays steady.'),
    [('水溫升至銅塊的初溫。', 'The water temperature rises to the initial temperature of the block.'),
     ('水溫升至銅塊與水兩者初溫的平均值。', 'The water temperature reaches the average of the initial temperatures of the block and the water.'),
     ('水的內能等於銅塊的內能。', 'The internal energy of the water equals that of the block.')],
    r'熱平衡時銅塊與水的溫度相同，再沒有淨能量傳遞，所以水溫不再改變。@1：銅塊放熱時自己的溫度也下降，末溫低於它的初溫；@2：只有兩者熱容量相同時末溫才是平均值；@3：熱平衡看溫度而不是內能，內能與質量及物料有關，不一定相同。',
    r'At thermal equilibrium the block and the water are at the same temperature and there is no net energy transfer, so the water temperature no longer changes. @1: the block also cools as it gives out energy, so the final temperature is below its initial temperature; @2: the final temperature is the average only if the two heat capacities are equal; @3: equilibrium depends on temperature, not internal energy, which depends on mass and material and need not be equal.'))

# M3
Q.append(mc(2,
    r'把質量相同的鋁塊（比熱容量 = 900 J kg$^{-1}$ °C$^{-1}$）和銅塊（比熱容量 = 385 J kg$^{-1}$ °C$^{-1}$）在沸水中加熱至 100 °C，然後分別放入兩杯相同、初溫為 20 °C 的水中。假設沒有熱散失，下列哪一項正確？',
    r'An aluminium block (specific heat capacity $=900$ J kg$^{-1}$ °C$^{-1}$) and a copper block (specific heat capacity $=385$ J kg$^{-1}$ °C$^{-1}$) of equal mass are heated to 100 °C in boiling water and then placed separately into two identical cups of water at 20 °C. Assuming no heat loss, which of the following is correct?',
    ('放入鋁塊的水，末溫較高。', 'The water with the aluminium block reaches a higher final temperature.'),
    [('放入銅塊的水，末溫較高。', 'The water with the copper block reaches a higher final temperature.'),
     ('兩杯水的末溫相同，因為兩塊金屬的初溫相同。', 'Both cups reach the same final temperature because the blocks have the same initial temperature.'),
     ('鋁塊的溫度下降較多。', 'The temperature of the aluminium block falls more.')],
    r'鋁的比熱容量較大，每下降 1 °C 放出的能量較多，所以水的末溫較高；鋁塊溫度下降 $100-T$ 較少。@1：把比熱容量大小的作用倒轉；@2：忽略了比熱容量；@3：鋁塊的末溫較高，溫度下降較少。',
    r'Aluminium has the larger specific heat capacity, so it releases more energy per °C fall and the water reaches a higher final temperature; the aluminium falls by a smaller amount $100-T$. @1: the effect of specific heat capacity is reversed; @2: specific heat capacity is ignored; @3: the aluminium has the higher final temperature, so it falls less.'))

# M4
c4 = 0.20 * CW * 6 / (0.15 * 69)
Q.append(mc(2,
    r'把一塊 0.15 kg、95 °C 的金屬放入 0.20 kg、20 °C 的水中，最終溫度為 26 °C。假設沒有熱散失，金屬的比熱容量是多少？' + WATER,
    r'A 0.15 kg metal block at 95 °C is placed in 0.20 kg of water at 20 °C. The final temperature is 26 °C. Assuming no heat loss, what is the specific heat capacity of the metal? ' + WE,
    '%s ' % sf(c4) + CU, ['%s ' % sf(0.20 * CW * 6 / (0.15 * 95)) + CU, '%s ' % sf(0.20 * CW * 6 / (0.15 * 75)) + CU, '%s ' % sf(0.20 * CW * 69 / (0.15 * 6)) + CU],
    r'$m_mc_m(95-26)=0.20\times4200\times(26-20)$，$c_m=\dfrac{5040}{0.15\times69}=%s$ J kg$^{-1}$ °C$^{-1}$。@1：金屬的溫度變化誤用初溫 95 °C；@2：金屬的溫度變化誤用 $95-20$；@3：把兩個溫度變化對調。' % sf(c4),
    r'$m_mc_m(95-26)=0.20\times4200\times(26-20)$, $c_m=\dfrac{5040}{0.15\times69}=%s$ J kg$^{-1}$ °C$^{-1}$. @1: the initial temperature 95 °C is used as the temperature change of the metal; @2: $95-20$ is used; @3: the two temperature changes are swapped.' % sf(c4)))

# M5
Cc = 0.10 * 385 + 0.20 * CW
T5 = tmix((Cc, 18), (0.10 * CW, 80))
T5b = tmix((0.20 * CW, 18), (0.10 * CW, 80))
T5c = tmix((0.20 * CW, 18), (0.10 * CW + 0.10 * 385, 80))
Q.append(mc(2,
    r'一個 0.10 kg 的銅製量熱器（比熱容量 = 385 J kg$^{-1}$ °C$^{-1}$）盛有 0.20 kg、18 °C 的水。把 0.10 kg、80 °C 的熱水倒入量熱器中。假設沒有熱散失到周圍，最終溫度是多少？' + WATER,
    r'A 0.10 kg copper calorimeter (specific heat capacity $=385$ J kg$^{-1}$ °C$^{-1}$) contains 0.20 kg of water at 18 °C. 0.10 kg of hot water at 80 °C is poured in. Assuming no heat loss to the surroundings, what is the final temperature? ' + WE,
    '%s °C' % sf(T5), ['%s °C' % sf(T5b), '%s °C' % sf(T5c), '49.0 °C'],
    r'熱水放出的能量 = 冷水及量熱器吸收的能量：$0.10\times4200(80-T)=(0.10\times385+0.20\times4200)(T-18)$，$T=%s$ °C。@1：漏了量熱器；@2：把量熱器當作與熱水同溫；@3：直接把 18 °C 和 80 °C 平均。' % sf(T5),
    r'Energy lost by hot water = energy gained by cold water and calorimeter: $0.10\times4200(80-T)=(0.10\times385+0.20\times4200)(T-18)$, $T=%s$ °C. @1: the calorimeter is left out; @2: the calorimeter is treated as starting at the hot-water temperature; @3: 18 °C and 80 °C are simply averaged.' % sf(T5)))

# M6
m6 = 3.0 * 20 / 55
Q.append(mc(2,
    r'一個水桶盛有 3.0 kg、15 °C 的水。要加入多少 90 °C 的熱水，才能使混合後的水溫為 35 °C？假設沒有熱散失。',
    r'A bucket contains 3.0 kg of water at 15 °C. What mass of hot water at 90 °C must be added so that the mixture is at 35 °C? Assume no heat loss.',
    '%s kg' % sf(m6), ['%s kg' % sf(3.0 * 20 / 90), '%s kg' % sf(3.0 * 55 / 20), '%s kg' % sf(3.0 * 20 / 35)],
    r'$m\times(90-35)=3.0\times(35-15)$，$m=\dfrac{60}{55}=%s$ kg。@1：熱水的溫度變化誤用 90 °C；@2：把兩個溫度變化對調；@3：熱水的溫度變化誤用末溫 35 °C。' % sf(m6),
    r'$m\times(90-35)=3.0\times(35-15)$, $m=\dfrac{60}{55}=%s$ kg. @1: 90 °C is used as the change for the hot water; @2: the two temperature changes are swapped; @3: the final temperature 35 °C is used as the change for the hot water.' % sf(m6)))

# M7
T7 = tmix((0.1, 12), (0.3, 36), (0.2, 81))
chk(T7, 47)
Q.append(mc(2,
    r'把三份水混合：0.10 kg、12 °C；0.30 kg、36 °C；0.20 kg、81 °C。假設沒有熱散失，混合後的溫度是多少？',
    r'Three samples of water are mixed: 0.10 kg at 12 °C, 0.30 kg at 36 °C and 0.20 kg at 81 °C. Assuming no heat loss, what is the temperature of the mixture?',
    '%s °C' % g(T7), ['%s °C' % g((12 + 36 + 81) / 3), '%s °C' % g(tmix((0.3, 36), (0.2, 81))), '%s °C' % g(tmix((0.1, 12), (0.2, 81)))],
    r'能量守恆：$T=\dfrac{0.10\times12+0.30\times36+0.20\times81}{0.60}=47$ °C（$c$ 相同，可約去）。@1：直接把三個溫度平均；@2：漏了 0.10 kg 的水；@3：漏了 0.30 kg 的水。',
    r'Energy conservation: $T=\dfrac{0.10\times12+0.30\times36+0.20\times81}{0.60}=47$ °C ($c$ is the same and cancels). @1: the three temperatures are simply averaged; @2: the 0.10 kg sample is left out; @3: the 0.30 kg sample is left out.'))

# M8
T8 = tmix((2 * 1, 80), (1 * 3, 20))
chk(T8, 44)
Q.append(mc(3,
    r'液體 X 的質量為 $2m$、比熱容量為 $c$、溫度為 80 °C；液體 Y 的質量為 $m$、比熱容量為 $3c$、溫度為 20 °C。把 X 和 Y 混合（兩者不起化學作用）。假設沒有熱散失，最終溫度是多少？',
    r'Liquid X has mass $2m$, specific heat capacity $c$ and temperature 80 °C; liquid Y has mass $m$, specific heat capacity $3c$ and temperature 20 °C. X and Y are mixed (no chemical reaction). Assuming no heat loss, what is the final temperature?',
    '%s °C' % g(T8), ['50 °C', '%s °C' % g(tmix((2, 80), (1, 20))), '%s °C' % g(tmix((1, 80), (3, 20)))],
    r'X 的 $mc=2mc$，Y 的 $mc=3mc$：$2mc(80-T)=3mc(T-20)$，$T=44$ °C。@1：直接平均；@2：只考慮質量；@3：只考慮比熱容量。',
    r'X has $mc=2mc$ and Y has $mc=3mc$: $2mc(80-T)=3mc(T-20)$, $T=44$ °C. @1: simple average; @2: only mass considered; @3: only specific heat capacity considered.'))

# M9
# 金屬 100 °C 放入 20 °C 水，水溫升 5 °C → C_w = 15 C_m
T9 = tmix((2, 100), (15, 20))
Q.append(mc(3,
    r'把一個 100 °C 的金屬球放入一杯 20 °C 的水中，達至熱平衡時水溫上升了 5.0 °C。若改用兩個同樣的 100 °C 金屬球一起放入另一杯相同的 20 °C 水中，水溫會上升多少？假設沒有熱散失。',
    r'A metal ball at 100 °C is placed in a cup of water at 20 °C. At thermal equilibrium the water temperature has risen by 5.0 °C. If two identical balls at 100 °C are placed together into another identical cup of water at 20 °C, by how much will the water temperature rise? Assume no heat loss.',
    '%s °C' % sf(T9 - 20, 2), ['10 °C', '5.0 °C', '2.5 °C'],
    r'第一次：$C_m(100-25)=C_w(5.0)$，所以 $C_w=15C_m$。第二次：$2C_m(100-T)=15C_m(T-20)$，$T=%s$ °C，升幅 $=%s$ °C。升幅少於 10 °C，因為末溫較高，每個金屬球的溫度下降較少，放出的能量少於第一次的兩倍。@1：以為升幅與金屬球數目成正比；@2：以為升幅不變；@3：把比例倒轉。' % (sf(T9, 3), sf(T9 - 20, 2)),
    r'First case: $C_m(100-25)=C_w(5.0)$, so $C_w=15C_m$. Second case: $2C_m(100-T)=15C_m(T-20)$, $T=%s$ °C, a rise of $%s$ °C. The rise is less than 10 °C because the final temperature is higher, so each ball cools through a smaller range and the energy released is less than twice that in the first case. @1: assumes the rise is proportional to the number of balls; @2: assumes the rise is unchanged; @3: ratio inverted.' % (sf(T9, 3), sf(T9 - 20, 2))))

# M10
th10 = 32 + 2.0 * CW * 12 / (0.50 * 450)
chk(th10, 480)
Q.append(mc(2,
    r'一名鐵匠把一塊 0.50 kg 的熾熱鐵塊（比熱容量 = 450 J kg$^{-1}$ °C$^{-1}$）放入 2.0 kg、20 °C 的水中，最終溫度為 32 °C。假設沒有熱散失，也沒有水蒸發，鐵塊的初溫是多少？' + WATER,
    r'A blacksmith drops a 0.50 kg red-hot iron block (specific heat capacity $=450$ J kg$^{-1}$ °C$^{-1}$) into 2.0 kg of water at 20 °C. The final temperature is 32 °C. Assuming no heat loss and no evaporation, what was the initial temperature of the iron? ' + WE,
    '%s °C' % g(th10), ['%s °C' % g(th10 - 32), '%s °C' % g(th10 - 12), '%s °C' % g(32 + 0.50 * CW * 12 / (2.0 * 450))],
    r'$0.50\times450\times(\theta-32)=2.0\times4200\times12$，$\theta-32=448$，$\theta=480$ °C。@1：忘記加上末溫；@2：加上了水的初溫 20 °C 而不是末溫；@3：把兩者的質量對調。',
    r'$0.50\times450\times(\theta-32)=2.0\times4200\times12$, $\theta-32=448$, $\theta=480$ °C. @1: the final temperature is not added; @2: the initial water temperature 20 °C is added instead of the final temperature; @3: the masses are swapped.'))

# M11
Q.append(mc(2,
    r'一名學生用混合法量度一種金屬的比熱容量：把 100 °C 的金屬塊迅速移入一杯冷水中並攪拌。他在水溫仍在上升時便記下溫度計的讀數，並把它當作最終溫度。其他讀數都準確，也沒有熱散失。所得的比熱容量會怎樣？',
    r'A student measures the specific heat capacity of a metal by the method of mixtures: a block at 100 °C is quickly transferred into a cup of cold water, which is then stirred. He records the thermometer reading while the water temperature is still rising and takes it as the final temperature. All other readings are accurate and there is no heat loss. How is the result affected?',
    ('偏小，因為計算所用的水溫升幅偏小，而金屬塊的溫度下降偏大。', 'Too small, because the rise in water temperature used is too small and the fall in temperature of the block is too large.'),
    [('偏大，因為計算所用的水溫升幅偏小。', 'Too large, because the rise in water temperature used is too small.'),
     ('偏大，因為記下的最終溫度偏低。', 'Too large, because the recorded final temperature is too low.'),
     ('不受影響，因為金屬塊放出的總能量不變。', 'Not affected, because the total energy given out by the block is unchanged.')],
    r'$c_m=\dfrac{m_wc_w(T-T_0)}{m_m(100-T)}$。記下的 $T$ 低於真正的最終溫度：分子 $(T-T_0)$ 偏小、分母 $(100-T)$ 偏大，所以 $c_m$ 偏小。@1、@2：方向錯；@3：計算用的是溫度讀數，$T$ 讀錯，結果便受影響。',
    r'$c_m=\dfrac{m_wc_w(T-T_0)}{m_m(100-T)}$. The recorded $T$ is lower than the true final temperature: the numerator $(T-T_0)$ is too small and the denominator $(100-T)$ is too large, so $c_m$ is too small. @1, @2: wrong direction; @3: the calculation uses the temperature readings, so a wrong $T$ affects the result.'))

# M12
Q.append(mc(1,
    r'把一塊熱金屬放入 0.35 kg、18 °C 的水中，水溫升至 27 °C。假設沒有熱散失，金屬放出了多少能量？' + WATER,
    r'A hot metal block is placed in 0.35 kg of water at 18 °C and the water temperature rises to 27 °C. Assuming no heat loss, how much energy does the metal release? ' + WE,
    '%s J' % g(0.35 * CW * 9), ['%s J' % g(0.35 * CW * 27), '%s J' % g(0.35 * CW * 18), '%s J' % sf(0.35 * 4.2 * 9, 3)],
    r'金屬放出的能量 = 水吸收的能量 $=0.35\times4200\times(27-18)=13\,230$ J。@1：溫度變化誤用末溫；@2：溫度變化誤用初溫；@3：比熱容量誤用 4.2。',
    r'Energy released by metal = energy absorbed by water $=0.35\times4200\times(27-18)=13\,230$ J. @1: the final temperature is used as the change; @2: the initial temperature is used as the change; @3: the specific heat capacity is taken as 4.2.'))

# M13
T13 = tmix((150, 20), (0.30 * CW, 95))
T13b = tmix((0.150 * CW, 20), (0.30 * CW, 95))
Q.append(mc(2,
    r'一個保溫杯的熱容量為 150 J °C$^{-1}$，初溫為 20 °C。把 0.30 kg、95 °C 的熱水倒入杯中。假設沒有熱散失到周圍，熱平衡時的溫度是多少？' + WATER,
    r'A vacuum mug has a heat capacity of 150 J °C$^{-1}$ and is initially at 20 °C. 0.30 kg of hot water at 95 °C is poured in. Assuming no heat loss to the surroundings, what is the temperature at thermal equilibrium? ' + WE,
    '%s °C' % sf(T13), ['95.0 °C', '57.5 °C', '%s °C' % sf(T13b)],
    r'$0.30\times4200\times(95-T)=150\times(T-20)$，$T=%s$ °C。@1：忽略保溫杯吸收的能量；@2：直接平均兩個溫度；@3：把熱容量 150 J °C$^{-1}$ 當作 0.150 kg 的水。' % sf(T13),
    r'$0.30\times4200\times(95-T)=150\times(T-20)$, $T=%s$ °C. @1: the energy absorbed by the mug is ignored; @2: the two temperatures are simply averaged; @3: the heat capacity 150 J °C$^{-1}$ is treated as 0.150 kg of water.' % sf(T13)))

# M14
Q.append(mc(1,
    r'把一枚 200 °C 的鐵釘放入一大缸 30 °C 的水中。缸中的水的內能遠多於鐵釘的內能。能量會怎樣傳遞？',
    r'An iron nail at 200 °C is dropped into a large tank of water at 30 °C. The water has far more internal energy than the nail. How is energy transferred?',
    ('由鐵釘傳到水，因為鐵釘的溫度較高。', 'From the nail to the water, because the nail is at a higher temperature.'),
    [('由水傳到鐵釘，因為水的內能較多。', 'From the water to the nail, because the water has more internal energy.'),
     ('不會傳遞，因為兩者的內能差太大。', 'No transfer, because the difference in internal energy is too large.'),
     ('由水傳到鐵釘，因為水的比熱容量較大。', 'From the water to the nail, because water has a larger specific heat capacity.')],
    r'熱（能量）總是由溫度較高的物體傳到溫度較低的物體，與誰的內能較多無關。@1、@3：混淆了內能／比熱容量與溫度；@2：只要有溫差便會傳熱。',
    r'Heat always flows from the object at higher temperature to the one at lower temperature, regardless of which has more internal energy. @1, @3: internal energy / specific heat capacity confused with temperature; @2: heat flows whenever there is a temperature difference.'))

# M15
Q.append(mcs(2,
    r'把熱液體 X 與冷液體 Y 混合（兩者不起化學作用），直至達到熱平衡。假設沒有熱散失，以下哪些敍述正確？\\(1) X 失去的能量等於 Y 得到的能量。\\(2) 最終溫度較接近熱容量（$mc$）較大的液體的初溫。\\(3) X 的溫度下降等於 Y 的溫度上升。',
    r'Hot liquid X and cold liquid Y are mixed (no chemical reaction) until thermal equilibrium is reached. Assuming no heat loss, which of the following statements are correct?\\(1) The energy lost by X equals the energy gained by Y.\\(2) The final temperature is closer to the initial temperature of the liquid with the larger heat capacity ($mc$).\\(3) The temperature fall of X equals the temperature rise of Y.',
    '12', ['1', '13', '123'],
    r'(1) 能量守恆，正確。(2) $m_Xc_X\Delta T_X=m_Yc_Y\Delta T_Y$，熱容量較大的一方溫度變化較小，所以末溫較接近它的初溫，正確。(3) 只有當兩者熱容量相同時才成立，錯。',
    r'(1) Energy conservation: correct. (2) $m_Xc_X\Delta T_X=m_Yc_Y\Delta T_Y$, so the liquid with larger heat capacity changes less and the final temperature is closer to its initial value: correct. (3) True only if the heat capacities are equal: wrong.'))

# M16
T16m = tmix((0.25 * CW, 85), (0.050 * 3900, 5))
T16b = tmix((0.25 * CW, 85), (0.050 * CW, 5))
Q.append(mc(2,
    r'在 0.25 kg、85 °C 的茶（比熱容量當作 4200 J kg$^{-1}$ °C$^{-1}$）中加入 0.050 kg、5 °C 的凍奶（比熱容量 = 3900 J kg$^{-1}$ °C$^{-1}$）。假設沒有熱散失，奶茶的溫度是多少？',
    r'0.050 kg of cold milk at 5 °C (specific heat capacity $=3900$ J kg$^{-1}$ °C$^{-1}$) is added to 0.25 kg of tea at 85 °C (specific heat capacity taken as 4200 J kg$^{-1}$ °C$^{-1}$). Assuming no heat loss, what is the temperature of the milk tea?',
    '%s °C' % sf(T16m), ['%s °C' % sf(T16b), '45.0 °C', '%s °C' % sf(85 - T16m)],
    r'$0.25\times4200\times(85-T)=0.050\times3900\times(T-5)$，$T=%s$ °C。@1：把奶的比熱容量當作 4200；@2：直接平均；@3：得出茶的溫度下降而非末溫。' % sf(T16m),
    r'$0.25\times4200\times(85-T)=0.050\times3900\times(T-5)$, $T=%s$ °C. @1: the milk is given $c=4200$; @2: simple average; @3: the temperature fall of the tea is given instead.' % sf(T16m)))

# M17
Cb, Cw1 = 0.20 * 400, 0.10 * CW
T17a = tmix((Cb, 100), (Cw1, 20))
T17b = tmix((Cb, T17a), (Cw1, 20))
T17c = tmix((Cb, 100), (2 * Cw1, 20))
Q.append(mc(3,
    r'把一個 0.20 kg、100 °C 的金屬球（比熱容量 = 400 J kg$^{-1}$ °C$^{-1}$）放入杯 P 中 0.10 kg、20 °C 的水裏，達到熱平衡後，立即把球移入杯 Q 中另外 0.10 kg、20 °C 的水裏。假設沒有熱散失，杯 Q 中的水最終溫度是多少？' + WATER,
    r'A 0.20 kg metal ball (specific heat capacity $=400$ J kg$^{-1}$ °C$^{-1}$) at 100 °C is placed in 0.10 kg of water at 20 °C in cup P. After thermal equilibrium, the ball is immediately moved into another 0.10 kg of water at 20 °C in cup Q. Assuming no heat loss, what is the final temperature of the water in cup Q? ' + WE,
    '%s °C' % sf(T17b), ['%s °C' % sf(T17a), '%s °C' % sf((T17a + 20) / 2), '%s °C' % sf(T17c)],
    r'杯 P：$80(100-T_1)=420(T_1-20)$，$T_1=%s$ °C。杯 Q：$80(%s-T_2)=420(T_2-20)$，$T_2=%s$ °C。@1：只計了杯 P；@2：把 $T_1$ 與 20 °C 直接平均；@3：把兩杯水當作同時與球混合。' % (sf(T17a), sf(T17a), sf(T17b)),
    r'Cup P: $80(100-T_1)=420(T_1-20)$, $T_1=%s$ °C. Cup Q: $80(%s-T_2)=420(T_2-20)$, $T_2=%s$ °C. @1: only cup P is considered; @2: $T_1$ and 20 °C are simply averaged; @3: both cups of water are treated as mixing with the ball at once.' % (sf(T17a), sf(T17a), sf(T17b))))

# ---------------- mix SQ ----------------
Tf1 = tmix((0.40, 75), (0.60, 20))
chk(Tf1, 42)
Q.append(sq(1,
    r'圖示燒杯 A 盛有 0.40 kg、75 °C 的熱水，燒杯 B 盛有 0.60 kg、20 °C 的冷水。把兩杯水倒在一起並攪勻。' + WATER,
    r'In the figure, beaker A contains 0.40 kg of hot water at 75 °C and beaker B contains 0.60 kg of cold water at 20 °C. The two are poured together and stirred. ' + WE,
    [P(2, 3, r'假設沒有熱散失，求混合後的溫度。', r'Assuming no heat loss, find the temperature after mixing.',
       r'$0.40\times4200\times(75-T)=0.60\times4200\times(T-20)$ \quad 1M\\$T=%s$ °C \quad 1A' % g(Tf1), r'$0.40\times4200\times(75-T)=0.60\times4200\times(T-20)$ \quad 1M\\$T=%s$ °C \quad 1A' % g(Tf1), '1M+1A'),
     P(2, 3, r'求熱水放出的能量。', r'Find the energy given out by the hot water.', r'$Q=0.40\times4200\times(75-%s)$ \quad 1M\\$=%s$ J \quad 1A' % (g(Tf1), g(0.40 * CW * (75 - Tf1))), r'$Q=0.40\times4200\times(75-%s)$ \quad 1M\\$=%s$ J \quad 1A' % (g(Tf1), g(0.40 * CW * (75 - Tf1))), '1M+1A'),
     P(1, 2, r'實際量得的溫度比 (a) 的答案低。寫出一個原因。', r'The measured temperature is lower than the answer to (a). State one reason.',
       r'有熱散失到周圍／燒杯吸收了部分能量。 \quad 1', r'Heat is lost to the surroundings / the beaker absorbs some energy. \quad 1', '1')],
    fig_zh=fig_mix('zh', ('A', '0.40 kg', 75), ('B', '0.60 kg', 20)), fig_en=fig_mix('en', ('A', '0.40 kg', 75), ('B', '0.60 kg', 20))))

Eg2 = 0.150 * CW * (27.5 - 19.0)
c2 = Eg2 / (0.200 * (100 - 27.5))
Q.append(sq(2,
    r'一名學生用混合法量度一種金屬的比熱容量。他把金屬塊放在沸水中一段時間，然後迅速移入發泡膠杯的冷水中，攪拌至溫度不再上升。數據如下表。' + WATER,
    r'A student measures the specific heat capacity of a metal by the method of mixtures. The block is kept in boiling water for some time and then quickly transferred into cold water in a polystyrene cup, which is stirred until the temperature stops rising. The data are shown in the table. ' + WE,
    [P(2, 3, r'求水吸收的能量。', r'Find the energy absorbed by the water.', r'$Q=0.150\times4200\times(27.5-19.0)$ \quad 1M\\$=%s$ J \quad 1A' % g(Eg2), r'$Q=0.150\times4200\times(27.5-19.0)$ \quad 1M\\$=%s$ J \quad 1A' % g(Eg2), '1M+1A'),
     P(2, 3, r'求金屬的比熱容量。', r'Find the specific heat capacity of the metal.', r'$0.200\times c\times(100-27.5)=%s$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % (g(Eg2), sf(c2)), r'$0.200\times c\times(100-27.5)=%s$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % (g(Eg2), sf(c2)), '1M+1A'),
     P(1, 2, r'為甚麼要迅速移動金屬塊？', r'Why should the block be transferred quickly?', r'減少金屬塊在空氣中散失的熱。 \quad 1', r'To reduce the heat lost by the block to the air. \quad 1', '1'),
     P(2, 3, r'若移動時金屬塊帶了一些沸水進入杯中，所得的比熱容量會偏大還是偏小？解釋你的答案。', r'If some boiling water is carried into the cup with the block, will the value obtained be too large or too small? Explain your answer.',
       r'偏大。 \quad 1\\帶入的沸水也放出能量，令水溫升幅較大，計算時全部當作金屬放出，所以 $c$ 偏大。 \quad 1', r'Too large. \quad 1\\The boiling water carried over also gives out energy, so the water temperature rises more; all of it is attributed to the metal, so $c$ is too large. \quad 1', '1+1')],
    **ttable([('金屬塊的質量', ['0.200 kg']), ('沸水的溫度', ['100 °C']), ('杯中水的質量', ['0.150 kg']), ('水的初溫', ['19.0 °C']), ('最終溫度', ['27.5 °C'])],
             [('mass of block', ['0.200 kg']), ('temperature of boiling water', ['100 °C']), ('mass of water in cup', ['0.150 kg']), ('initial water temperature', ['19.0 °C']), ('final temperature', ['27.5 °C'])], hw=4.8, cw=2.0)))

mh = 110 * 23 / 55
Q.append(sq(2,
    r'一名市民放水洗澡。熱水龍頭的水溫為 70 °C，冷水龍頭的水溫為 15 °C，她想浴缸內的水溫為 38 °C。假設沒有熱散失。',
    r'A resident is running a bath. Water from the hot tap is at 70 °C and from the cold tap at 15 °C. She wants the bath water to be at 38 °C. Assume no heat loss.',
    [P(2, 3, r'證明所需熱水與冷水的質量比為 23 : 32。', r'Show that the ratio of the mass of hot water to cold water needed is 23 : 32.',
       r'$m_h c(70-38)=m_c c(38-15)$ \quad 1M\\$32m_h=23m_c$，$m_h:m_c=23:32$ \quad 1', r'$m_h c(70-38)=m_c c(38-15)$ \quad 1M\\$32m_h=23m_c$, so $m_h:m_c=23:32$ \quad 1', '1M+1'),
     P(2, 3, r'浴缸共盛 110 kg 的水。求所需熱水的質量。', r'The bath holds 110 kg of water in total. Find the mass of hot water needed.',
       r'$m_h=110\times\dfrac{23}{23+32}$ \quad 1M\\$=%s$ kg \quad 1A' % g(mh), r'$m_h=110\times\dfrac{23}{23+32}$ \quad 1M\\$=%s$ kg \quad 1A' % g(mh), '1M+1A'),
     P(2, 3, r'熱水龍頭的流率為 0.20 kg s$^{-1}$。熱水龍頭要開多久？', r'The hot tap delivers 0.20 kg s$^{-1}$. For how long must the hot tap be on?',
       r'$t=\dfrac{%s}{0.20}$ \quad 1M\\$=%s$ s \quad 1A' % (g(mh), g(mh / 0.20)), r'$t=\dfrac{%s}{0.20}$ \quad 1M\\$=%s$ s \quad 1A' % (g(mh), g(mh / 0.20)), '1M+1A')]))

Tq = tmix((5.0 * 500, 600), (20 * 2000, 30))
mo = 8.0 * 500 * (600 - 80) / (2000 * 50)
Q.append(sq(3,
    r'工廠把一件 5.0 kg、600 °C 的合金鑄件（比熱容量 = 500 J kg$^{-1}$ °C$^{-1}$）放入 20 kg、30 °C 的油（比熱容量 = 2000 J kg$^{-1}$ °C$^{-1}$）中冷卻。為安全起見，油溫不可超過 80 °C。假設沒有熱散失，也沒有油蒸發。',
    r'In a factory, a 5.0 kg alloy casting (specific heat capacity $=500$ J kg$^{-1}$ °C$^{-1}$) at 600 °C is cooled by placing it in 20 kg of oil (specific heat capacity $=2000$ J kg$^{-1}$ °C$^{-1}$) at 30 °C. For safety, the oil temperature must not exceed 80 °C. Assume no heat loss and no evaporation of oil.',
    [P(2, 3, r'求鑄件與油的最終溫度。', r'Find the final temperature of the casting and the oil.',
       r'$5.0\times500\times(600-T)=20\times2000\times(T-30)$ \quad 1M\\$T=%s$ °C \quad 1A' % sf(Tq), r'$5.0\times500\times(600-T)=20\times2000\times(T-30)$ \quad 1M\\$T=%s$ °C \quad 1A' % sf(Tq), '1M+1A'),
     P(1, 2, r'這樣做是否安全？', r'Is this safe?', r'安全，因為 %s °C 低於 80 °C。 \quad 1' % sf(Tq), r'Yes, since %s °C is below 80 °C. \quad 1' % sf(Tq), '1'),
     P(3, 4, r'若鑄件的質量改為 8.0 kg（其他不變），最少要用多少 kg 的油，才可確保油溫不超過 80 °C？', r'If the casting has a mass of 8.0 kg instead (all else unchanged), what is the minimum mass of oil needed so that the oil does not exceed 80 °C?',
       r'取最終溫度 80 °C：$8.0\times500\times(600-80)=m\times2000\times(80-30)$ \quad 1M+1M\\$m=%s$ kg \quad 1A' % sf(mo), r'Take the final temperature as 80 °C: $8.0\times500\times(600-80)=m\times2000\times(80-30)$ \quad 1M+1M\\$m=%s$ kg \quad 1A' % sf(mo), '2M+1A')]))

# 量熱器
Ccal = (0.20 * CW * (60 - 37) - 0.20 * CW * (37 - 18)) / (37 - 18)
cL = (0.20 * CW * (60 - 40) - Ccal * (40 - 18)) / (0.20 * (40 - 18))
Q.append(sq(3,
    r'一名學生先用實驗 1 求一個量熱器的熱容量 $C$，再用實驗 2 求液體 L 的比熱容量。兩次實驗開始時量熱器的溫度都等於冷液體的溫度。數據如下表。假設沒有熱散失到周圍。' + WATER,
    r'A student first uses Experiment 1 to find the heat capacity $C$ of a calorimeter, and then Experiment 2 to find the specific heat capacity of liquid L. In both experiments the calorimeter starts at the temperature of the cold liquid. The data are given in the table. Assume no heat loss to the surroundings. ' + WE,
    [P(3, 4, r'利用實驗 1 的數據，求 $C$。', r'Using the data of Experiment 1, find $C$.',
       r'熱水放出：$0.20\times4200\times(60.0-37.0)=%s$ J \quad 1M\\冷水吸收：$0.20\times4200\times(37.0-18.0)=%s$ J \quad 1M\\$C=\dfrac{%s-%s}{19.0}=%s$ J °C$^{-1}$ \quad 1A' % (g(0.2 * CW * 23), g(0.2 * CW * 19), g(0.2 * CW * 23), g(0.2 * CW * 19), sf(Ccal)),
       r'Hot water loses: $0.20\times4200\times(60.0-37.0)=%s$ J \quad 1M\\Cold water gains: $0.20\times4200\times(37.0-18.0)=%s$ J \quad 1M\\$C=\dfrac{%s-%s}{19.0}=%s$ J °C$^{-1}$ \quad 1A' % (g(0.2 * CW * 23), g(0.2 * CW * 19), g(0.2 * CW * 23), g(0.2 * CW * 19), sf(Ccal)), '1M+1M+1A'),
     P(3, 4, r'利用實驗 2 的數據，求液體 L 的比熱容量。', r'Using the data of Experiment 2, find the specific heat capacity of liquid L.',
       r'熱水放出：$0.20\times4200\times(60.0-40.0)=%s$ J \quad 1M\\$%s=(0.20c+%s)\times(40.0-18.0)$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % (g(0.2 * CW * 20), g(0.2 * CW * 20), sf(Ccal), sf(cL)),
       r'Hot water loses: $0.20\times4200\times(60.0-40.0)=%s$ J \quad 1M\\$%s=(0.20c+%s)\times(40.0-18.0)$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % (g(0.2 * CW * 20), g(0.2 * CW * 20), sf(Ccal), sf(cL)), '1M+1M+1A')],
    **ttable([('', ['實驗 1', '實驗 2']), ('冷液體', ['0.20 kg 水', '0.20 kg 液體 L']), ('冷液體初溫', ['18.0 °C', '18.0 °C']), ('加入的熱水', ['0.20 kg，60.0 °C', '0.20 kg，60.0 °C']), ('最終溫度', ['37.0 °C', '40.0 °C'])],
             [('', ['Expt 1', 'Expt 2']), ('cold liquid', ['0.20 kg water', '0.20 kg liquid L']), ('initial temp. of cold liquid', ['18.0 °C', '18.0 °C']), ('hot water added', ['0.20 kg, 60.0 °C', '0.20 kg, 60.0 °C']), ('final temperature', ['37.0 °C', '40.0 °C'])], hw=4.6, cw=3.2)))

# 兩杯水經金屬壁傳熱的線圖
mo6 = 0.30 * (80 - 44) / (44 - 20)
hot = smooth(lambda t: 44 + 36 * math.exp(-t / 2.2), 0, 10)
cold = smooth(lambda t: 44 - 24 * math.exp(-t / 2.2), 0, 10)


def g_mix(L):
    lab = {'zh': ('罐內熱水', '燒杯內冷水'), 'en': ('hot water in can', 'cold water in beaker')}[L]
    return graph(10, 1, 90, 10, '$t$ / min', r'$\theta$ / °C', [(hot, 'thick'), (cold, 'thick')], u=0.55, minor=2,
                 labels=[(3.0, 68, lab[0], 'right'), (3.0, 26, lab[1], 'right')])


Q.append(sq(2,
    r'把一個盛有 0.30 kg 熱水的薄銅罐放入一個盛有冷水的燒杯中（兩份水沒有混合），整個裝置用隔熱物料包着。圖示兩份水的溫度 $\theta$ 隨時間 $t$ 的變化。忽略銅罐和燒杯吸收的能量，並假設沒有熱散失到周圍。' + WATER,
    r'A thin copper can containing 0.30 kg of hot water is placed in a beaker of cold water (the two do not mix), and the whole set-up is insulated. The graph shows how the temperature $\theta$ of each body of water varies with time $t$. Ignore the energy absorbed by the can and the beaker, and assume no heat loss to the surroundings. ' + WE,
    [P(1, 2, r'由線圖讀出兩份水的最終溫度。', r'From the graph, read the final temperature of the water.', r'44 °C \quad 1A', r'44 °C \quad 1A', '1A'),
     P(2, 3, r'求熱水在整個過程中放出的能量。', r'Find the energy given out by the hot water during the whole process.', r'$Q=0.30\times4200\times(80-44)$ \quad 1M\\$=%s$ J \quad 1A' % g(0.30 * CW * 36), r'$Q=0.30\times4200\times(80-44)$ \quad 1M\\$=%s$ J \quad 1A' % g(0.30 * CW * 36), '1M+1A'),
     P(2, 3, r'求燒杯內冷水的質量。', r'Find the mass of cold water in the beaker.', r'$m\times4200\times(44-20)=%s$ \quad 1M\\$m=%s$ kg \quad 1A' % (g(0.30 * CW * 36), sf(mo6, 2)), r'$m\times4200\times(44-20)=%s$ \quad 1M\\$m=%s$ kg \quad 1A' % (g(0.30 * CW * 36), sf(mo6, 2)), '1M+1A'),
     P(1, 2, r'解釋為何兩條曲線愈來愈平。', r'Explain why both curves become flatter with time.', r'兩份水的溫差愈來愈小，傳熱的速率愈來愈小。 \quad 1', r'The temperature difference between the two bodies of water decreases, so the rate of heat transfer decreases. \quad 1', '1')],
    fig_zh=g_mix('zh'), fig_en=g_mix('en')))

Tp = tmix((2.0 * CW, 100), (0.50 * 1800, 20))
Ep = 0.50 * 1800 * 80
tp = Ep / (0.60 * 1800)
chk(2.0 * CW * (100 - Tp) + 0.5 * 1800 * (100 - Tp), Ep)
Q.append(sq(2,
    r'把 0.50 kg、20 °C 的意粉（比熱容量 = 1800 J kg$^{-1}$ °C$^{-1}$）放入一煲 2.0 kg、100 °C 的沸水中。忽略煲吸收的能量。' + WATER,
    r'0.50 kg of pasta at 20 °C (specific heat capacity $=1800$ J kg$^{-1}$ °C$^{-1}$) is put into a pot of 2.0 kg of boiling water at 100 °C. Ignore the energy absorbed by the pot. ' + WE,
    [P(2, 3, r'假設沒有熱散失，且放入意粉時爐火已關掉，求意粉與水的共同溫度。', r'Assuming no heat loss and that the stove is off when the pasta is added, find the common temperature of the pasta and water.',
       r'$2.0\times4200\times(100-T)=0.50\times1800\times(T-20)$ \quad 1M\\$T=%s$ °C \quad 1A' % sf(Tp), r'$2.0\times4200\times(100-T)=0.50\times1800\times(T-20)$ \quad 1M\\$T=%s$ °C \quad 1A' % sf(Tp), '1M+1A'),
     P(3, 4, r'然後開啟一個 1.8 kW 的電磁爐，它把 60\% 的電能傳給水和意粉。求水再次沸騰所需的時間。', r'A 1.8 kW induction cooker is then switched on, transferring 60\% of its electrical energy to the water and pasta. Find the time for the water to boil again.',
       r'所需能量 $=(2.0\times4200+0.50\times1800)\times(100-%s)=%s$ J（即 $0.50\times1800\times80$） \quad 1M\\$0.60\times1800\times t=%s$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(Tp), g(Ep), g(Ep), sf(tp)),
       r'Energy needed $=(2.0\times4200+0.50\times1800)\times(100-%s)=%s$ J (i.e. $0.50\times1800\times80$) \quad 1M\\$0.60\times1800\times t=%s$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(Tp), g(Ep), g(Ep), sf(tp)), '1M+1M+1A')]))

TI = 50
TII = tmix((0.20 * 385, 80), (0.20 * CW, 20))
Q.append(sq(2,
    r'下表列出兩個混合實驗。實驗 I 把 80 °C 的熱水倒入冷水中；實驗 II 把 80 °C 的銅粒放入冷水中。假設沒有熱散失。（銅的比熱容量 = 385 J kg$^{-1}$ °C$^{-1}$；水的比熱容量 = 4200 J kg$^{-1}$ °C$^{-1}$）',
    r'The table describes two mixing experiments. In Experiment I, hot water at 80 °C is poured into cold water; in Experiment II, copper pellets at 80 °C are put into cold water. Assume no heat loss. (Specific heat capacity: copper $=385$, water $=4200$ J kg$^{-1}$ °C$^{-1}$)',
    [P(1, 2, r'寫出實驗 I 的最終溫度。', r'Write down the final temperature in Experiment I.', r'50 °C \quad 1A', r'50 °C \quad 1A', '1A'),
     P(2, 3, r'求實驗 II 的最終溫度。', r'Find the final temperature in Experiment II.', r'$0.20\times385\times(80-T)=0.20\times4200\times(T-20)$ \quad 1M\\$T=%s$ °C \quad 1A' % sf(TII), r'$0.20\times385\times(80-T)=0.20\times4200\times(T-20)$ \quad 1M\\$T=%s$ °C \quad 1A' % sf(TII), '1M+1A'),
     P(2, 3, r'解釋為何實驗 II 的最終溫度比實驗 I 低得多。', r'Explain why the final temperature in Experiment II is much lower than in Experiment I.',
       r'銅的比熱容量比水小得多，銅粒的熱容量遠小於冷水。 \quad 1\\銅粒每下降 1 °C 放出的能量很少，只能令水溫輕微上升，所以末溫接近冷水的初溫。 \quad 1', r'Copper has a much smaller specific heat capacity than water, so the pellets have a much smaller heat capacity than the cold water. \quad 1\\The pellets release little energy per °C fall, which raises the water temperature only slightly, so the final temperature stays close to that of the cold water. \quad 1', '1+1')],
    **ttable([('', ['實驗 I', '實驗 II']), ('熱的物體', ['0.20 kg 水，80 °C', '0.20 kg 銅粒，80 °C']), ('冷水', ['0.20 kg，20 °C', '0.20 kg，20 °C'])],
             [('', ['Expt I', 'Expt II']), ('hot object', ['0.20 kg water, 80 °C', '0.20 kg copper, 80 °C']), ('cold water', ['0.20 kg, 20 °C', '0.20 kg, 20 °C'])], hw=2.6, cw=4.0)))

Eg9 = (0.20 * CW + 0.10 * 900) * 16
th9 = 36 + Eg9 / (0.050 * 385)
Q.append(sq(3,
    r'為估算本生燈火焰的溫度，一名學生把一塊 0.050 kg 的銅塊（比熱容量 = 385 J kg$^{-1}$ °C$^{-1}$）放在火焰中加熱一段長時間，然後迅速放入一個盛有 0.20 kg、20 °C 水的 0.10 kg 鋁罐（比熱容量 = 900 J kg$^{-1}$ °C$^{-1}$）中，最終溫度為 36 °C。' + WATER,
    r'To estimate the temperature of a Bunsen flame, a student heats a 0.050 kg copper block (specific heat capacity $=385$ J kg$^{-1}$ °C$^{-1}$) in the flame for a long time and then quickly drops it into a 0.10 kg aluminium can (specific heat capacity $=900$ J kg$^{-1}$ °C$^{-1}$) containing 0.20 kg of water at 20 °C. The final temperature is 36 °C. ' + WE,
    [P(2, 3, r'求水和鋁罐吸收的總能量。', r'Find the total energy absorbed by the water and the can.',
       r'$(0.20\times4200+0.10\times900)\times(36-20)$ \quad 1M\\$=%s$ J \quad 1A' % g(Eg9), r'$(0.20\times4200+0.10\times900)\times(36-20)$ \quad 1M\\$=%s$ J \quad 1A' % g(Eg9), '1M+1A'),
     P(2, 3, r'估算火焰的溫度。', r'Estimate the temperature of the flame.',
       r'$0.050\times385\times(\theta-36)=%s$ \quad 1M\\$\theta=%s$ °C \quad 1A' % (g(Eg9), sf(th9)), r'$0.050\times385\times(\theta-36)=%s$ \quad 1M\\$\theta=%s$ °C \quad 1A' % (g(Eg9), sf(th9)), '1M+1A'),
     P(2, 3, r'火焰的實際溫度比 (b) 的估算高還是低？解釋你的答案。', r'Is the actual flame temperature higher or lower than the estimate in (b)? Explain your answer.',
       r'較高。 \quad 1\\銅塊移動時已散失一些熱（鋁罐和水亦向周圍散熱），水和罐吸收的能量較少，所以估算偏低。 \quad 1', r'Higher. \quad 1\\The copper loses some heat during the transfer (and the can and water lose heat to the surroundings), so less energy is absorbed and the estimate is too low. \quad 1', '1+1')]))

T10m = tmix((2.0, 80), (3.0, 20))
Q.append(sq(1,
    r'把 2.0 kg、80 °C 的水與 3.0 kg、20 °C 的水混合。假設沒有熱散失。' + WATER,
    r'2.0 kg of water at 80 °C is mixed with 3.0 kg of water at 20 °C. Assume no heat loss. ' + WE,
    [P(2, 3, r'求混合後的溫度。', r'Find the temperature after mixing.', r'$2.0\times4200\times(80-T)=3.0\times4200\times(T-20)$ \quad 1M\\$T=%s$ °C \quad 1A' % g(T10m), r'$2.0\times4200\times(80-T)=3.0\times4200\times(T-20)$ \quad 1M\\$T=%s$ °C \quad 1A' % g(T10m), '1M+1A'),
     P(2, 3, r'求由熱水傳給冷水的能量。', r'Find the energy transferred from the hot water to the cold water.', r'$Q=3.0\times4200\times(%s-20)$ \quad 1M\\$=%s$ J \quad 1A' % (g(T10m), sci(3.0 * CW * (T10m - 20))), r'$Q=3.0\times4200\times(%s-20)$ \quad 1M\\$=%s$ J \quad 1A' % (g(T10m), sci(3.0 * CW * (T10m - 20))), '1M+1A')]))

# ---------------- mix S ----------------
s1 = tmix((0.50, 60), (0.25, 15))
Q.append(s(1, 2, 3, r'把 0.50 kg、60 °C 的水與 0.25 kg、15 °C 的水混合。假設沒有熱散失，求混合後的溫度。', r'0.50 kg of water at 60 °C is mixed with 0.25 kg of water at 15 °C. Assuming no heat loss, find the temperature after mixing.',
    r'$0.50(60-T)=0.25(T-15)$ \quad 1M\\$T=%s$ °C \quad 1A' % g(s1), r'$0.50(60-T)=0.25(T-15)$ \quad 1M\\$T=%s$ °C \quad 1A' % g(s1)))

s2 = 0.40 * 30 / 50
Q.append(s(2, 2, 3, r'要在 0.40 kg、90 °C 的熱水中加入多少 10 °C 的冷水，才能使混合後的溫度為 60 °C？假設沒有熱散失。', r'What mass of cold water at 10 °C must be added to 0.40 kg of hot water at 90 °C to give a mixture at 60 °C? Assume no heat loss.',
    r'$0.40\times(90-60)=m\times(60-10)$ \quad 1M\\$m=%s$ kg \quad 1A' % g(s2), r'$0.40\times(90-60)=m\times(60-10)$ \quad 1M\\$m=%s$ kg \quad 1A' % g(s2)))

s3 = 0.50 * CW * 6 / (0.30 * 72)
Q.append(s(2, 2, 3, r'把一塊 0.30 kg、100 °C 的金屬放入 0.50 kg、22 °C 的水中，最終溫度為 28 °C。假設沒有熱散失，求金屬的比熱容量。' + WATER,
    r'A 0.30 kg metal block at 100 °C is placed in 0.50 kg of water at 22 °C, giving a final temperature of 28 °C. Assuming no heat loss, find the specific heat capacity of the metal. ' + WE,
    r'$0.30\times c\times(100-28)=0.50\times4200\times(28-22)$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % sf(s3), r'$0.30\times c\times(100-28)=0.50\times4200\times(28-22)$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % sf(s3)))

s4 = tmix((0.08 * 900 + 0.15 * CW, 20), (0.05 * 385, 150))
Q.append(s(3, 3, 4, r'一個 0.080 kg 的鋁杯（比熱容量 = 900 J kg$^{-1}$ °C$^{-1}$）盛有 0.15 kg、20 °C 的水。把一塊 0.050 kg、150 °C 的銅塊（比熱容量 = 385 J kg$^{-1}$ °C$^{-1}$）放入杯中。假設沒有熱散失到周圍，求最終溫度。' + WATER,
    r'A 0.080 kg aluminium cup (specific heat capacity $=900$ J kg$^{-1}$ °C$^{-1}$) contains 0.15 kg of water at 20 °C. A 0.050 kg copper block (specific heat capacity $=385$ J kg$^{-1}$ °C$^{-1}$) at 150 °C is placed in the cup. Assuming no heat loss to the surroundings, find the final temperature. ' + WE,
    r'銅放出 = 水及杯吸收：$0.050\times385\times(150-T)=(0.15\times4200+0.080\times900)(T-20)$ \quad 1M+1M\\$T=%s$ °C \quad 1A' % sf(s4),
    r'Energy lost by copper = energy gained by water and cup: $0.050\times385\times(150-T)=(0.15\times4200+0.080\times900)(T-20)$ \quad 1M+1M\\$T=%s$ °C \quad 1A' % sf(s4)))

s5 = 0.10 * CW * 35 / (0.20 * 25)
Q.append(s(2, 2, 3, r'把 0.10 kg、75 °C 的水倒入 0.20 kg、15 °C 的液體 Y 中，攪勻後溫度為 40 °C。假設沒有熱散失，且兩者不起化學作用，求 Y 的比熱容量。' + WATER,
    r'0.10 kg of water at 75 °C is poured into 0.20 kg of liquid Y at 15 °C. After stirring, the temperature is 40 °C. Assuming no heat loss and no chemical reaction, find the specific heat capacity of Y. ' + WE,
    r'$0.10\times4200\times(75-40)=0.20\times c\times(40-15)$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(s5), r'$0.10\times4200\times(75-40)=0.20\times c\times(40-15)$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(s5)))

Q.append(s(1, 2, 3, r'把 0.60 kg、80 °C 的熱水與冷水混合後，熱水的溫度降至 50 °C。求熱水放出的能量。' + WATER,
    r'0.60 kg of hot water at 80 °C is mixed with cold water and its temperature falls to 50 °C. Find the energy given out by the hot water. ' + WE,
    r'$Q=0.60\times4200\times(80-50)$ \quad 1M\\$=%s$ J \quad 1A' % g(0.6 * CW * 30), r'$Q=0.60\times4200\times(80-50)$ \quad 1M\\$=%s$ J \quad 1A' % g(0.6 * CW * 30)))

s7 = 30 + 0.80 * 12 / 0.20
chk(s7, 78)
Q.append(s(2, 2, 3, r'把 0.20 kg 的熱水加入 0.80 kg、18 °C 的冷水中，混合後溫度為 30 °C。假設沒有熱散失，求熱水的初溫。', r'0.20 kg of hot water is added to 0.80 kg of cold water at 18 °C, and the mixture is at 30 °C. Assuming no heat loss, find the initial temperature of the hot water.',
    r'$0.20\times(\theta-30)=0.80\times(30-18)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % g(s7), r'$0.20\times(\theta-30)=0.80\times(30-18)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % g(s7)))

# =====================================================================
# 課題 graph：溫度–時間線圖  (MC 16, SQ 10, S 6)
# =====================================================================
T = 'graph'
TS, TM, TH = '$t$ / s', '$t$ / min', r'$\theta$ / °C'


def g2(L, xmax, xmaj, ymax, ymaj, xl, curves, labs, u=0.6, minor=2):
    """中英標籤不同的線圖。labs: [(x, y, 中, 英, pos)]"""
    lab = [(x, y, z if L == 'zh' else e, p) for x, y, z, e, p in labs]
    return graph(xmax, xmaj, ymax, ymaj, xl, TH, curves, u=u, minor=minor, labels=lab)


def gz(*a, **k):
    return {'fig_zh': g2('zh', *a, **k), 'fig_en': g2('en', *a, **k)}


# G1
Q.append(mc(1,
    r'一個電熱器加熱一杯液體，液體溫度 $\theta$ 隨時間 $t$ 的變化如圖所示。液體溫度上升的速率是多少？',
    r'An electric heater heats a cup of liquid. The graph shows how the liquid temperature $\theta$ varies with time $t$. What is the rate of rise of the liquid temperature?',
    '0.10 °C s$^{-1}$', ['0.15 °C s$^{-1}$', '0.050 °C s$^{-1}$', '10 °C s$^{-1}$'],
    r'斜率 $=\dfrac{60-20}{400-0}=0.10$ °C s$^{-1}$。@1：用了末溫 60 °C 除以 400 s，沒有減去初溫；@2：讀錯溫度變化為 20 °C；@3：把斜率倒轉。',
    r'Slope $=\dfrac{60-20}{400-0}=0.10$ °C s$^{-1}$. @1: 60 °C divided by 400 s without subtracting the initial temperature; @2: the temperature change is misread as 20 °C; @3: the slope is inverted.',
    **gfig(500, 100, 70, 10, TS, TH, [([(0, 20), (500, 70)], 'thick')], u=0.8, minor=2)))

# G2
Q.append(mc(1,
    r'用一個功率固定的電熱器加熱一杯水，水的 $\theta$–$t$ 線在溫度較高時逐漸變平。最主要的原因是',
    r'A cup of water is heated by a heater of constant power. The $\theta$–$t$ graph of the water becomes flatter at higher temperatures. The main reason is that',
    ('水溫愈高，水散熱到周圍的速率愈大。', 'the higher the water temperature, the faster the water loses heat to the surroundings.'),
    [('水溫愈高，水的比熱容量愈大。', 'the higher the water temperature, the larger its specific heat capacity.'),
     ('水溫愈高，電熱器的功率愈小。', 'the higher the water temperature, the smaller the heater power.'),
     ('水溫愈高，水的質量愈大。', 'the higher the water temperature, the larger the mass of water.')],
    r'$\dfrac{\Delta\theta}{\Delta t}=\dfrac{P-\text{散熱率}}{mc}$。水與周圍的溫差愈大，散熱率愈大，淨功率減少，曲線變平。@1：在中學程度可當作 $c$ 不變；@2：電熱器功率固定；@3：質量不會增加（蒸發只會令它減少）。',
    r'$\dfrac{\Delta\theta}{\Delta t}=\dfrac{P-\text{rate of loss}}{mc}$. As the temperature difference with the surroundings grows, the loss rate increases, the net power falls and the curve flattens. @1: $c$ is taken as constant; @2: the heater power is constant; @3: the mass does not increase (evaporation only reduces it).'))

# G3
Q.append(mc(2,
    r'用兩個相同的電熱器分別加熱質量相同的液體 X 和 Y，兩者的 $\theta$–$t$ 線如圖所示。假設沒有熱散失，X 與 Y 的比熱容量之比 $c_X:c_Y$ 是多少？',
    r'Two identical heaters heat equal masses of liquids X and Y. Their $\theta$–$t$ graphs are shown. Assuming no heat loss, what is the ratio of specific heat capacities $c_X:c_Y$?',
    '1 : 2', ['2 : 1', '1 : 4', '1 : 1'],
    r'X 的斜率 $=\dfrac{60}{6}=10$ °C min$^{-1}$，Y 的斜率 $=\dfrac{30}{6}=5$ °C min$^{-1}$。斜率 $=\dfrac{P}{mc}$，$P$、$m$ 相同，$c\propto\dfrac{1}{\text{斜率}}$，所以 $c_X:c_Y=5:10=1:2$。@1：以為 $c$ 與斜率成正比；@2：把比例平方；@3：以為初溫相同便 $c$ 相同。',
    r'Slope of X $=\dfrac{60}{6}=10$ °C min$^{-1}$, slope of Y $=\dfrac{30}{6}=5$ °C min$^{-1}$. Slope $=\dfrac{P}{mc}$ with $P$ and $m$ the same, so $c\propto\dfrac{1}{\text{slope}}$ and $c_X:c_Y=5:10=1:2$. @1: assumes $c$ proportional to the slope; @2: ratio squared; @3: same initial temperature taken to mean same $c$.',
    **gz(6, 1, 90, 10, TM, [([(0, 20), (6, 80)], 'thick'), ([(0, 20), (6, 50)], 'thick')], [(6, 80, 'X', 'X', 'right'), (6, 50, 'Y', 'Y', 'right')], u=0.55)))

# G4
c4g = 150 / (0.30 * 0.25)
chk(c4g, 2000)
Q.append(mc(2,
    r'一個 150 W 的電熱器加熱 0.30 kg 的某液體，液體的 $\theta$–$t$ 線如圖所示。假設沒有熱散失，液體的比熱容量是多少？',
    r'A 150 W heater heats 0.30 kg of a liquid. The $\theta$–$t$ graph of the liquid is shown. Assuming no heat loss, what is the specific heat capacity of the liquid?',
    '%s ' % g(c4g) + CU, ['%s ' % sf(150 * 160 / (0.30 * 58)) + CU, '%s ' % sf(150 / (0.30 * 15)) + CU, '$%s$ ' % sci(0.30 * 0.25 / 150, 2) + CU],
    r'斜率 $=\dfrac{58-18}{160}=0.25$ °C s$^{-1}$，$c=\dfrac{P}{m\times\text{斜率}}=\dfrac{150}{0.30\times0.25}=2000$ J kg$^{-1}$ °C$^{-1}$。@1：溫度變化誤用末溫 58 °C；@2：把斜率當作 15 °C min$^{-1}$ 而沒有換成每秒；@3：把式子倒轉。',
    r'Slope $=\dfrac{58-18}{160}=0.25$ °C s$^{-1}$, $c=\dfrac{P}{m\times\text{slope}}=\dfrac{150}{0.30\times0.25}=2000$ J kg$^{-1}$ °C$^{-1}$. @1: 58 °C is used as the temperature change; @2: the slope is used as 15 °C min$^{-1}$ without converting to per second; @3: formula inverted.',
    **gfig(160, 40, 60, 10, TS, TH, [([(0, 18), (160, 58)], 'thick')], u=0.8, minor=4)))

# G5
Pg5 = 0.50 * CW * (3.0 + 0.6) / 60
Q.append(mc(3,
    r'一個電熱器加熱 0.50 kg 的水 10 分鐘後關掉，水的 $\theta$–$t$ 線如圖所示。假設水溫在 50 °C 附近時，水散熱的速率在電熱器關掉前後相同。電熱器的功率是多少？' + WATER,
    r'A heater heats 0.50 kg of water for 10 minutes and is then switched off. The $\theta$–$t$ graph of the water is shown. Assume that near 50 °C the rate of heat loss is the same just before and just after the heater is switched off. What is the power of the heater? ' + WE,
    '%s W' % g(Pg5), ['%s W' % g(0.50 * CW * 3.0 / 60), '%s W' % g(0.50 * CW * 0.6 / 60), '%s W' % g(0.50 * CW * 2.4 / 60)],
    r'加熱時斜率 $=3.0$ °C min$^{-1}$，冷卻時斜率 $=-0.6$ °C min$^{-1}$。散熱率 $=0.50\times4200\times\dfrac{0.6}{60}=21$ W；水吸收能量的速率 $=0.50\times4200\times\dfrac{3.0}{60}=105$ W。$P=105+21=126$ W。@1：忽略熱散失；@2：只得出散熱率；@3：把散熱率減去而不是加上。',
    r'Heating slope $=3.0$ °C min$^{-1}$, cooling slope $=-0.6$ °C min$^{-1}$. Loss rate $=0.50\times4200\times\dfrac{0.6}{60}=21$ W; rate of energy gain $=0.50\times4200\times\dfrac{3.0}{60}=105$ W. $P=105+21=126$ W. @1: heat loss ignored; @2: only the loss rate is found; @3: the loss rate is subtracted instead of added.',
    **gfig(20, 2, 60, 10, TM, TH, [([(0, 20), (10, 50), (20, 44)], 'thick')], u=0.55, minor=2)))
chk(Pg5, 126)

# G6
Q.append(mc(1,
    r'一個電熱器加熱一杯水，得出一條直線的 $\theta$–$t$ 線。假設沒有熱散失，下列哪一項改變會令線的斜率加倍？',
    r'An electric heater heats a cup of water, giving a straight-line $\theta$–$t$ graph. Assuming no heat loss, which change would double the slope?',
    ('把電熱器的功率加倍', 'doubling the heater power'),
    [('把水的質量加倍', 'doubling the mass of water'), ('把加熱時間加倍', 'doubling the heating time'), ('把水的初溫加倍', 'doubling the initial water temperature')],
    r'斜率 $=\dfrac{P}{mc}$，只有 $P$ 加倍會令斜率加倍。@1：質量加倍令斜率減半；@2、@3：加熱時間和初溫都不影響斜率。',
    r'Slope $=\dfrac{P}{mc}$, so only doubling $P$ doubles the slope. @1: doubling the mass halves the slope; @2, @3: heating time and initial temperature do not affect the slope.'))

# G7
Q.append(mc(1,
    r'一杯水被加熱，首 4 分鐘的 $\theta$–$t$ 線如圖所示。若水溫繼續以相同速率上升，在 $t=8$ min 時水溫是多少？',
    r'A cup of water is heated. The $\theta$–$t$ graph for the first 4 minutes is shown. If the temperature continues to rise at the same rate, what is the water temperature at $t=8$ min?',
    '41 °C', ['66 °C', '33 °C', '16 °C'],
    r'斜率 $=\dfrac{33-25}{4}=2.0$ °C min$^{-1}$，$\theta=25+2.0\times8=41$ °C。@1：把 33 °C 加倍；@2：讀了 4 min 時的溫度；@3：只計溫度升幅，忘記加初溫。',
    r'Slope $=\dfrac{33-25}{4}=2.0$ °C min$^{-1}$, $\theta=25+2.0\times8=41$ °C. @1: 33 °C is doubled; @2: the reading at 4 min is taken; @3: only the rise is found, the initial temperature is not added.',
    **gfig(4, 1, 40, 5, TM, TH, [([(0, 25), (4, 33)], 'thick')], u=0.7, minor=5)))

# G8
Q.append(mc(2,
    r'一個電熱器加熱 0.50 kg 的水，$\theta$–$t$ 線的斜率為 4.0 °C min$^{-1}$。用同一電熱器加熱 0.25 kg 的水，$\theta$–$t$ 線的斜率是多少？假設沒有熱散失。',
    r'A heater heats 0.50 kg of water and the slope of the $\theta$–$t$ graph is 4.0 °C min$^{-1}$. The same heater heats 0.25 kg of water. What is the slope of the new graph? Assume no heat loss.',
    '8.0 °C min$^{-1}$', ['2.0 °C min$^{-1}$', '4.0 °C min$^{-1}$', '16 °C min$^{-1}$'],
    r'斜率 $=\dfrac{P}{mc}\propto\dfrac{1}{m}$，質量減半，斜率加倍：$8.0$ °C min$^{-1}$。@1：以為斜率與質量成正比；@2：以為斜率只與電熱器有關；@3：把比例平方。',
    r'Slope $=\dfrac{P}{mc}\propto\dfrac{1}{m}$; halving the mass doubles the slope: $8.0$ °C min$^{-1}$. @1: slope taken as proportional to mass; @2: slope taken to depend only on the heater; @3: ratio squared.'))

# G9 曲線 + 切線
cur9 = smooth(lambda t: 20 + 50 * (1 - math.exp(-t / 5)), 0, 10)
cg9 = 60 / (0.20 * (10 / 60))
avg9 = (cur9[-1][1] - 20) / 10
Q.append(mc(3,
    r'一個 60 W 的電熱器加熱 0.20 kg 的液體，液體最初處於室溫 20 °C。圖中曲線是液體的 $\theta$–$t$ 線，虛線是曲線在 $t=0$ 的切線。液體的比熱容量最接近以下哪一個值？',
    r'A 60 W heater heats 0.20 kg of a liquid which is initially at room temperature, 20 °C. The curve is the $\theta$–$t$ graph of the liquid and the dashed line is the tangent to the curve at $t=0$. Which is closest to the specific heat capacity of the liquid?',
    '%s ' % g(cg9) + CU, ['%s ' % sf(60 / (0.20 * avg9 / 60), 3) + CU, '%s ' % sf(60 / (0.20 * 10), 3) + CU, '%s ' % g(cg9 / 2) + CU],
    r'在 $t=0$ 時液體與周圍同溫，沒有熱散失，所以要用切線的斜率：$\dfrac{60-20}{4}=10$ °C min$^{-1}=\dfrac{1}{6}$ °C s$^{-1}$。$c=\dfrac{60}{0.20\times\frac{1}{6}}=1800$ J kg$^{-1}$ °C$^{-1}$。@1：用了首 10 min 的平均斜率（已受熱散失影響）；@2：斜率沒有由每分鐘換成每秒；@3：讀錯切線的時間為 2 min 時升至 60 °C。',
    r'At $t=0$ the liquid is at room temperature, so there is no heat loss and the tangent slope must be used: $\dfrac{60-20}{4}=10$ °C min$^{-1}=\dfrac{1}{6}$ °C s$^{-1}$. $c=\dfrac{60}{0.20\times\frac{1}{6}}=1800$ J kg$^{-1}$ °C$^{-1}$. @1: the average slope over 10 min is used (affected by heat loss); @2: the slope is not converted from per minute to per second; @3: the tangent is misread as reaching 60 °C at 2 min.',
    **gfig(10, 1, 70, 10, TM, TH, [(cur9, 'thick'), ([(0, 20), (5, 70)], 'dashed')], u=0.55, minor=2)))
chk(cg9, 1800)

# G10
Q.append(mc(2,
    r'電熱器 A（200 W）和電熱器 B 分別加熱質量相同的水，兩者的 $\theta$–$t$ 線如圖所示。假設沒有熱散失，B 的功率是多少？',
    r'Heater A (200 W) and heater B heat equal masses of water separately. Their $\theta$–$t$ graphs are shown. Assuming no heat loss, what is the power of B?',
    '300 W', ['133 W', '450 W', '200 W'],
    r'A 的斜率 $=\dfrac{36}{6}=6$ °C min$^{-1}$，B 的斜率 $=\dfrac{54}{6}=9$ °C min$^{-1}$。$P\propto$ 斜率，$P_B=200\times\dfrac{9}{6}=300$ W。@1：比例倒轉；@2：把比例平方；@3：以為相同質量便相同功率。',
    r'Slope of A $=\dfrac{36}{6}=6$ °C min$^{-1}$, slope of B $=\dfrac{54}{6}=9$ °C min$^{-1}$. $P\propto$ slope, so $P_B=200\times\dfrac{9}{6}=300$ W. @1: ratio inverted; @2: ratio squared; @3: equal masses taken to mean equal power.',
    **gz(6, 1, 80, 10, TM, [([(0, 18), (6, 54)], 'thick'), ([(0, 18), (6, 72)], 'thick')], [(6, 54, 'A', 'A', 'right'), (6, 72, 'B', 'B', 'right')], u=0.55)))

# G11 冷卻曲線 + 切線
k11 = 8
B11 = 100 * math.exp(0.5)
cool = smooth(lambda t: 20 + B11 * math.exp(-t / k11), 0, 20)
t120 = 4.0
sl = -(120 - 20) / k11  # °C/min，在 t = 4 min（θ = 120 °C）
Lr11 = 0.80 * 2000 * (-sl) / 60
Q.append(mc(2,
    r'一鍋 0.80 kg 的熱油（比熱容量 = 2000 J kg$^{-1}$ °C$^{-1}$）放在空氣中冷卻，圖示油的 $\theta$–$t$ 線及曲線在 $\theta=120$ °C 處的切線（虛線）。油溫為 120 °C 時，油散熱的速率約是多少？',
    r'A pot of 0.80 kg of hot oil (specific heat capacity $=2000$ J kg$^{-1}$ °C$^{-1}$) cools in air. The graph shows the $\theta$–$t$ curve of the oil and the tangent (dashed) at $\theta=120$ °C. What is the approximate rate of heat loss of the oil at 120 °C?',
    '%s W' % sf(Lr11, 3), ['%s W' % sf(Lr11 * 60, 2), '%s W' % sf(Lr11 / 60, 3), '%s W' % sf(0.80 * 2000 * 120 / (t120 * 60), 2)],
    r'切線斜率 $\approx-%s$ °C min$^{-1}$，散熱率 $=mc\left|\dfrac{\Delta\theta}{\Delta t}\right|=0.80\times2000\times\dfrac{%s}{60}\approx%s$ W。@1：斜率沒有換成每秒；@2：多除了一次 60；@3：用 120 °C 除以時間，而不是用切線斜率。' % (sf(-sl, 3), sf(-sl, 3), sf(Lr11, 3)),
    r'Tangent slope $\approx-%s$ °C min$^{-1}$, loss rate $=mc\left|\dfrac{\Delta\theta}{\Delta t}\right|=0.80\times2000\times\dfrac{%s}{60}\approx%s$ W. @1: the slope is not converted to per second; @2: divided by 60 again; @3: 120 °C divided by the time instead of using the tangent slope.' % (sf(-sl, 3), sf(-sl, 3), sf(Lr11, 3)),
    **gfig(20, 2, 200, 20, TM, TH, [(cool, 'thick'), ([(0, 120 - sl * t120), (t120 + 100 / (-sl), 20)], 'dashed')], u=0.45, minor=2)))

# G12
Q.append(mcs(3,
    r'一個 50 W 的電熱器插入一塊金屬塊中，金屬塊最初處於室溫。金屬塊的溫度先上升，最後穩定在 70 °C。以下哪些敍述正確？\\(1) 金屬塊溫度穩定在 70 °C 時，它散熱的速率等於 50 W。\\(2) 開始加熱時，金屬塊溫度上升的速率最大。\\(3) 若用隔熱物料包着金屬塊，最後穩定的溫度會高於 70 °C。',
    r'A 50 W heater is inserted in a metal block initially at room temperature. The temperature of the block rises and finally becomes steady at 70 °C. Which of the following statements are correct?\\(1) When steady at 70 °C, the block loses heat at a rate of 50 W.\\(2) The rate of rise of temperature is greatest at the start of heating.\\(3) If the block were wrapped in insulation, the final steady temperature would be higher than 70 °C.',
    '123', ['1', '12', '23'],
    r'(1) 溫度不變，淨功率為零，散熱率 = 50 W，正確。(2) 開始時與周圍同溫，幾乎沒有散熱，淨功率最大，斜率最大，正確。(3) 隔熱後在同一溫度下散熱較慢，要升至更高溫度散熱率才達 50 W，正確。',
    r'(1) Constant temperature means zero net power, so the loss rate is 50 W: correct. (2) At the start the block is at room temperature with almost no heat loss, so the net power and slope are greatest: correct. (3) With insulation the loss rate at a given temperature is smaller, so a higher temperature is needed for the loss rate to reach 50 W: correct.'))

# G13
Q.append(mc(1,
    r'一個功率為 $P$ 的電熱器加熱質量為 $m$、比熱容量為 $c$ 的液體。假設沒有熱散失，液體 $\theta$–$t$ 線的斜率等於',
    r'A heater of power $P$ heats a liquid of mass $m$ and specific heat capacity $c$. Assuming no heat loss, the slope of the $\theta$–$t$ graph of the liquid equals',
    r'$\dfrac{P}{mc}$', [r'$\dfrac{mc}{P}$', r'$Pmc$', r'$\dfrac{P}{m}$'],
    r'$Pt=mc\Delta\theta$，所以 $\dfrac{\Delta\theta}{t}=\dfrac{P}{mc}$。@1：倒轉；@2：全部相乘；@3：漏了 $c$。',
    r'$Pt=mc\Delta\theta$, so $\dfrac{\Delta\theta}{t}=\dfrac{P}{mc}$. @1: inverted; @2: all multiplied; @3: $c$ left out.'))

# G14
Q.append(mc(2,
    r'一個可調功率的電熱器加熱一杯水。電熱器最初以 500 W 操作，在 $t=4$ min 時調低了功率，水的 $\theta$–$t$ 線如圖所示。假設沒有熱散失，調低後的功率是多少？',
    r'An adjustable heater heats a cup of water. It works at 500 W at first and its power is turned down at $t=4$ min. The $\theta$–$t$ graph of the water is shown. Assuming no heat loss, what is the power after it is turned down?',
    '200 W', ['1250 W', '500 W', '%s W' % g(500 * 12 / 20)],
    r'首 4 min 斜率 $=\dfrac{40-20}{4}=5.0$ °C min$^{-1}$，之後斜率 $=\dfrac{52-40}{6}=2.0$ °C min$^{-1}$。$P\propto$ 斜率，$P_2=500\times\dfrac{2.0}{5.0}=200$ W。@1：比例倒轉；@2：以為後段仍是直線便功率不變；@3：比較了溫度升幅而沒有除以時間。',
    r'Slope for the first 4 min $=\dfrac{40-20}{4}=5.0$ °C min$^{-1}$; afterwards $=\dfrac{52-40}{6}=2.0$ °C min$^{-1}$. $P\propto$ slope, so $P_2=500\times\dfrac{2.0}{5.0}=200$ W. @1: ratio inverted; @2: assumes the power is unchanged since the later part is still a straight line; @3: temperature rises compared without dividing by time.',
    **gfig(10, 1, 60, 10, TM, TH, [([(0, 20), (4, 40), (10, 52)], 'thick')], u=0.55, minor=2)))

# G15
m15 = 0.75 * 800 / (CW * 1.2 / 60)
Q.append(mc(2,
    r'一個 800 W、效率為 75\% 的電熱器加熱一缸水，水的 $\theta$–$t$ 線如圖所示。缸內水的質量是多少？' + WATER,
    r'An 800 W heater of efficiency 75\% heats a tank of water. The $\theta$–$t$ graph of the water is shown. What is the mass of water in the tank? ' + WE,
    '%s kg' % sf(m15), ['%s kg' % sf(800 / (CW * 0.02)), '%s kg' % sf(800 / 0.75 / (CW * 0.02)), '%s kg' % sf(600 / (CW * 1.2))],
    r'斜率 $=\dfrac{27-15}{10}=1.2$ °C min$^{-1}=0.020$ °C s$^{-1}$。有用功率 $=0.75\times800=600$ W $=m\times4200\times0.020$，$m=%s$ kg。@1：忽略效率；@2：把效率除而不是乘；@3：斜率沒有換成每秒。' % sf(m15),
    r'Slope $=\dfrac{27-15}{10}=1.2$ °C min$^{-1}=0.020$ °C s$^{-1}$. Useful power $=0.75\times800=600$ W $=m\times4200\times0.020$, so $m=%s$ kg. @1: efficiency ignored; @2: divided by the efficiency instead of multiplying; @3: slope not converted to per second.' % sf(m15),
    **gfig(10, 1, 30, 5, TM, TH, [([(0, 15), (10, 27)], 'thick')], u=0.55, minor=5)))

# G16
Q.append(mc(1,
    r'圖示一杯水被加熱時的 $\theta$–$t$ 線。水溫由 30 °C 升至 50 °C 需時多久？',
    r'The graph shows the $\theta$–$t$ graph of a cup of water being heated. How long does it take for the water temperature to rise from 30 °C to 50 °C?',
    '5.0 min', ['8.0 min', '3.0 min', '4.0 min'],
    r'由線圖，30 °C 時 $t=3.0$ min，50 °C 時 $t=8.0$ min，所需時間 $=8.0-3.0=5.0$ min。@1：只讀了 50 °C 的時間；@2：只讀了 30 °C 的時間；@3：誤把斜率 4.0 °C min$^{-1}$ 當作時間。',
    r'From the graph, $t=3.0$ min at 30 °C and $t=8.0$ min at 50 °C, so the time is $8.0-3.0=5.0$ min. @1: only the time at 50 °C is read; @2: only the time at 30 °C is read; @3: the slope 4.0 °C min$^{-1}$ is mistaken for the time.',
    **gfig(10, 1, 60, 5, TM, TH, [([(0, 18), (10, 58)], 'thick')], u=0.55, minor=1)))

# ---------------- graph SQ ----------------
r1 = 36 / 360
Pa1 = 0.40 * CW * r1
Q.append(sq(1,
    r'一個電熱器加熱 0.40 kg 的水，水的 $\theta$–$t$ 線如圖所示。假設沒有熱散失。' + WATER,
    r'An electric heater heats 0.40 kg of water. The $\theta$–$t$ graph of the water is shown. Assume no heat loss. ' + WE,
    [P(2, 3, r'求水溫上升的速率，以 °C s$^{-1}$ 為單位。', r'Find the rate of rise of water temperature in °C s$^{-1}$.', r'斜率 $=\dfrac{56-20}{6\times60}$ \quad 1M\\$=%s$ °C s$^{-1}$ \quad 1A' % sf(r1, 2), r'Slope $=\dfrac{56-20}{6\times60}$ \quad 1M\\$=%s$ °C s$^{-1}$ \quad 1A' % sf(r1, 2), '1M+1A'),
     P(2, 3, r'求電熱器的功率。', r'Find the power of the heater.', r'$P=mc\dfrac{\Delta\theta}{t}=0.40\times4200\times%s$ \quad 1M\\$=%s$ W \quad 1A' % (sf(r1, 2), g(Pa1)), r'$P=mc\dfrac{\Delta\theta}{t}=0.40\times4200\times%s$ \quad 1M\\$=%s$ W \quad 1A' % (sf(r1, 2), g(Pa1)), '1M+1A'),
     P(1, 2, r'若水溫繼續以相同速率上升，求 $t=8.0$ min 時的水溫。', r'If the temperature continues to rise at the same rate, find the water temperature at $t=8.0$ min.', r'$20+6.0\times8.0=68$ °C \quad 1A', r'$20+6.0\times8.0=68$ °C \quad 1A', '1A')],
    **gfig(6, 1, 60, 10, TM, TH, [([(0, 20), (6, 56)], 'thick')], u=0.6, minor=2)))

Pw2 = 0.50 * CW * 4 / 60
co2 = 4200 * 4 / 8.4
Q.append(sq(2,
    r'用兩個相同的電熱器分別加熱 0.50 kg 的水和 0.50 kg 的油，兩者初溫相同，$\theta$–$t$ 線如圖所示。假設沒有熱散失。' + WATER,
    r'Two identical heaters heat 0.50 kg of water and 0.50 kg of oil separately, from the same initial temperature. Their $\theta$–$t$ graphs are shown. Assume no heat loss. ' + WE,
    [P(2, 3, r'利用水的線，求每個電熱器的功率。', r'Using the graph for water, find the power of each heater.', r'水的斜率 $=\dfrac{40-20}{5}=4.0$ °C min$^{-1}$ \quad 1M\\$P=0.50\times4200\times\dfrac{4.0}{60}=%s$ W \quad 1A' % g(Pw2), r'Slope for water $=\dfrac{40-20}{5}=4.0$ °C min$^{-1}$ \quad 1M\\$P=0.50\times4200\times\dfrac{4.0}{60}=%s$ W \quad 1A' % g(Pw2), '1M+1A'),
     P(2, 3, r'求油的比熱容量。', r'Find the specific heat capacity of the oil.', r'油的斜率 $=\dfrac{62-20}{5}=8.4$ °C min$^{-1}$ \quad 1M\\$c_{\text{油}}=4200\times\dfrac{4.0}{8.4}=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(co2), r'Slope for oil $=\dfrac{62-20}{5}=8.4$ °C min$^{-1}$ \quad 1M\\$c_{\text{oil}}=4200\times\dfrac{4.0}{8.4}=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(co2), '1M+1A'),
     P(2, 3, r'汽車引擎的冷卻系統應該用水還是用這種油作冷卻劑？解釋你的答案。', r'Should water or this oil be used as the coolant in a car engine cooling system? Explain your answer.',
       r'水。 \quad 1\\水的比熱容量較大，同質量的水吸收相同能量時溫度升幅較小（可帶走較多能量）。 \quad 1', r'Water. \quad 1\\Water has the larger specific heat capacity, so for the same mass it absorbs more energy for a given temperature rise. \quad 1', '1+1')],
    **gz(5, 1, 70, 10, TM, [([(0, 20), (5, 40)], 'thick'), ([(0, 20), (5, 62)], 'thick')], [(5, 40, '水', 'water', 'right'), (5, 62, '油', 'oil', 'right')], u=0.6)))
chk(co2, 2000)

cur3 = smooth(lambda t: 20 + 60 * (1 - math.exp(-t / 6)), 0, 12)
P3 = 0.30 * CW * 10 / 60
L3 = P3 - 0.30 * CW * 5.0 / 60
Q.append(sq(3,
    r'一個電熱器加熱 0.30 kg 的水，水最初處於室溫 20 °C。圖中曲線是水的 $\theta$–$t$ 線，虛線是曲線在 $t=0$ 的切線。' + WATER,
    r'A heater heats 0.30 kg of water, initially at room temperature 20 °C. The curve is the $\theta$–$t$ graph of the water and the dashed line is the tangent to the curve at $t=0$. ' + WE,
    [P(2, 3, r'解釋為何曲線愈來愈平。', r'Explain why the curve becomes flatter.', r'水溫愈高，與周圍的溫差愈大，散熱率愈大。 \quad 1\\水吸收能量的淨速率減少，升溫速率減少。 \quad 1', r'As the water gets hotter, the temperature difference with the surroundings increases, so the rate of heat loss increases. \quad 1\\The net rate of energy gain decreases, so the rate of rise decreases. \quad 1', '1+1'),
     P(3, 4, r'利用切線，求電熱器的功率。說明為何要用 $t=0$ 時的切線。', r'Using the tangent, find the power of the heater. State why the tangent at $t=0$ is used.',
       r'$t=0$ 時水與周圍同溫，沒有熱散失。 \quad 1\\切線斜率 $=\dfrac{70-20}{5}=10$ °C min$^{-1}$ \quad 1M\\$P=0.30\times4200\times\dfrac{10}{60}=%s$ W \quad 1A' % g(P3),
       r'At $t=0$ the water is at room temperature, so there is no heat loss. \quad 1\\Tangent slope $=\dfrac{70-20}{5}=10$ °C min$^{-1}$ \quad 1M\\$P=0.30\times4200\times\dfrac{10}{60}=%s$ W \quad 1A' % g(P3), '1+1M+1A'),
     P(2, 3, r'當水溫為 50 °C 時，曲線的斜率為 5.0 °C min$^{-1}$。求此時水散熱的速率。', r'When the water is at 50 °C, the slope of the curve is 5.0 °C min$^{-1}$. Find the rate of heat loss at this moment.',
       r'吸收能量的速率 $=0.30\times4200\times\dfrac{5.0}{60}=%s$ W \quad 1M\\散熱率 $=%s-%s=%s$ W \quad 1A' % (g(P3 - L3), g(P3), g(P3 - L3), g(L3)),
       r'Rate of energy gain $=0.30\times4200\times\dfrac{5.0}{60}=%s$ W \quad 1M\\Rate of loss $=%s-%s=%s$ W \quad 1A' % (g(P3 - L3), g(P3), g(P3 - L3), g(L3)), '1M+1A')],
    **gfig(12, 1, 90, 10, TM, TH, [(cur3, 'thick'), ([(0, 20), (6, 80)], 'dashed')], u=0.5, minor=2)))
chk(10 * math.exp(-(-6 * math.log(0.5)) / 6), 5.0)

k4 = 10 / math.log(175 / 50)
cool4 = smooth(lambda t: 25 + 175 * math.exp(-t / k4), 0, 20)
E4 = 2.0 * 450 * (200 - 75)
Q.append(sq(2,
    r'一塊 2.0 kg、200 °C 的熱鋼塊（比熱容量 = 450 J kg$^{-1}$ °C$^{-1}$）放在空氣中冷卻，圖示鋼塊的 $\theta$–$t$ 線。',
    r'A 2.0 kg hot steel block (specific heat capacity $=450$ J kg$^{-1}$ °C$^{-1}$) at 200 °C cools in air. The graph shows the $\theta$–$t$ graph of the block.',
    [P(1, 2, r'由線圖讀出 $t=10$ min 時鋼塊的溫度。', r'From the graph, read the temperature of the block at $t=10$ min.', r'75 °C \quad 1A', r'75 °C \quad 1A', '1A'),
     P(2, 3, r'求首 10 分鐘內鋼塊放出的能量。', r'Find the energy given out by the block in the first 10 minutes.', r'$Q=2.0\times450\times(200-75)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E4), r'$Q=2.0\times450\times(200-75)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E4), '1M+1A'),
     P(2, 3, r'求首 10 分鐘內鋼塊散熱的平均速率。', r'Find the average rate of heat loss in the first 10 minutes.', r'$\dfrac{%s}{600}$ \quad 1M\\$=%s$ W \quad 1A' % (sci(E4), sf(E4 / 600)), r'$\dfrac{%s}{600}$ \quad 1M\\$=%s$ W \quad 1A' % (sci(E4), sf(E4 / 600)), '1M+1A'),
     P(1, 2, r'鋼塊最後的溫度約是多少？解釋你的答案。', r'What is the approximate final temperature of the block? Explain your answer.', r'約 25 °C（室溫）；鋼塊與周圍同溫時便不再有淨熱傳遞。 \quad 1', r'About 25 °C (room temperature); there is no net heat transfer once the block is at the temperature of the surroundings. \quad 1', '1')],
    **gfig(20, 2, 200, 20, TM, TH, [(cool4, 'thick')], u=0.45, minor=2)))

Q.append(sq(1,
    r'用電熱水壺加熱一壺水，首 3 分鐘的 $\theta$–$t$ 線如圖所示。',
    r'A kettle of water is heated. The $\theta$–$t$ graph for the first 3 minutes is shown.',
    [P(1, 2, r'求水溫上升的速率，以 °C min$^{-1}$ 為單位。', r'Find the rate of rise of water temperature in °C min$^{-1}$.', r'$\dfrac{56-20}{3}=12$ °C min$^{-1}$ \quad 1A', r'$\dfrac{56-20}{3}=12$ °C min$^{-1}$ \quad 1A', '1A'),
     P(2, 3, r'假設水溫繼續以相同速率上升，估算水溫由開始加熱至 100 °C 所需的時間。', r'Assuming the temperature keeps rising at the same rate, estimate the time from the start for the water to reach 100 °C.',
       r'$20+12t=100$ \quad 1M\\$t=%s$ min \quad 1A' % sf(80 / 12), r'$20+12t=100$ \quad 1M\\$t=%s$ min \quad 1A' % sf(80 / 12), '1M+1A'),
     P(1, 2, r'實際所需的時間會比 (b) 的估算長。解釋原因。', r'The actual time is longer than the estimate in (b). Explain why.', r'水溫愈高散熱愈快，升溫速率減少。 \quad 1', r'The hotter the water, the faster it loses heat, so the rate of rise decreases. \quad 1', '1')],
    **gfig(3, 1, 60, 10, TM, TH, [([(0, 20), (3, 56)], 'thick')], u=0.7, minor=2)))

P6a = 0.80 * CW * 6 / 60
P6b = 0.80 * CW * 2.5 / 60
Q.append(sq(2,
    r'一個可調功率的電熱器加熱 0.80 kg 的水。在 $t=4$ min 時，電熱器的功率被調低。圖示水的 $\theta$–$t$ 線。假設沒有熱散失。' + WATER,
    r'An adjustable heater heats 0.80 kg of water. At $t=4$ min the power is turned down. The graph shows the $\theta$–$t$ graph of the water. Assume no heat loss. ' + WE,
    [P(2, 3, r'求首 4 分鐘電熱器的功率。', r'Find the power of the heater in the first 4 minutes.', r'斜率 $=\dfrac{44-20}{4}=6.0$ °C min$^{-1}$ \quad 1M\\$P_1=0.80\times4200\times\dfrac{6.0}{60}=%s$ W \quad 1A' % g(P6a), r'Slope $=\dfrac{44-20}{4}=6.0$ °C min$^{-1}$ \quad 1M\\$P_1=0.80\times4200\times\dfrac{6.0}{60}=%s$ W \quad 1A' % g(P6a), '1M+1A'),
     P(2, 3, r'求調低後的功率。', r'Find the power after it is turned down.', r'斜率 $=\dfrac{59-44}{6}=2.5$ °C min$^{-1}$ \quad 1M\\$P_2=0.80\times4200\times\dfrac{2.5}{60}=%s$ W \quad 1A' % g(P6b), r'Slope $=\dfrac{59-44}{6}=2.5$ °C min$^{-1}$ \quad 1M\\$P_2=0.80\times4200\times\dfrac{2.5}{60}=%s$ W \quad 1A' % g(P6b), '1M+1A'),
     P(2, 3, r'若一直不調低功率，水溫升至 59 °C 需時多久？', r'If the power had not been turned down, how long would the water take to reach 59 °C?', r'$t=\dfrac{59-20}{6.0}$ \quad 1M\\$=%s$ min \quad 1A' % sf(39 / 6, 2), r'$t=\dfrac{59-20}{6.0}$ \quad 1M\\$=%s$ min \quad 1A' % sf(39 / 6, 2), '1M+1A')],
    **gfig(10, 1, 70, 10, TM, TH, [([(0, 20), (4, 44), (10, 59)], 'thick')], u=0.55, minor=2)))

m7 = 300 / (CW * 0.050)
Q.append(sq(1,
    r'一個 300 W 的電熱器加熱一杯水，水的 $\theta$–$t$ 線如圖所示。假設沒有熱散失。' + WATER,
    r'A 300 W heater heats a cup of water. The $\theta$–$t$ graph of the water is shown. Assume no heat loss. ' + WE,
    [P(2, 3, r'求線的斜率。', r'Find the slope of the graph.', r'斜率 $=\dfrac{45-15}{600}$ \quad 1M\\$=0.050$ °C s$^{-1}$ \quad 1A', r'Slope $=\dfrac{45-15}{600}$ \quad 1M\\$=0.050$ °C s$^{-1}$ \quad 1A', '1M+1A'),
     P(2, 3, r'求杯中水的質量。', r'Find the mass of water in the cup.', r'$300=m\times4200\times0.050$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m7), r'$300=m\times4200\times0.050$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m7), '1M+1A')],
    **gfig(600, 100, 50, 5, TS, TH, [([(0, 15), (600, 45)], 'thick')], u=0.8, minor=2)))

Q.append(sq(2,
    r'一名學生用電熱器加熱 0.20 kg 的水，得出圖中的 $\theta$–$t$ 線。之後他逐一改變以下條件重做實驗（每次只改變一項，其他與原來相同）。',
    r'A student heats 0.20 kg of water with a heater and obtains the $\theta$–$t$ graph shown. He then repeats the experiment, changing one condition at a time (all else as before).',
    [P(2, 3, r'把水的質量增至 0.40 kg。描述新的 $\theta$–$t$ 線與原來的線有何不同，並解釋。', r'The mass of water is increased to 0.40 kg. Describe how the new $\theta$–$t$ graph differs from the original and explain.',
       r'起點相同，但斜率約為原來的一半。 \quad 1\\斜率 $=\dfrac{P}{mc}$，$m$ 加倍，斜率減半。 \quad 1', r'Same starting point but the slope is about half of the original. \quad 1\\Slope $=\dfrac{P}{mc}$; doubling $m$ halves the slope. \quad 1', '1+1'),
     P(2, 3, r'在杯外包上隔熱物料並加蓋。描述新的線在較高溫度時有何不同，並解釋。', r'The cup is insulated and covered with a lid. Describe how the new graph differs at higher temperatures and explain.',
       r'線在較高溫度時較不平（較接近直線），溫度較高。 \quad 1\\散熱率較小，水吸收能量的淨速率較大。 \quad 1', r'The graph is less flattened (closer to a straight line) at higher temperatures and reaches higher temperatures. \quad 1\\The rate of heat loss is smaller, so the net rate of energy gain is larger. \quad 1', '1+1'),
     P(1, 2, r'改用 0.20 kg 比熱容量較小的液體。新的線的起始斜率較大還是較小？', r'0.20 kg of a liquid of smaller specific heat capacity is used. Is the initial slope of the new graph larger or smaller?', r'較大。 \quad 1', r'Larger. \quad 1', '1')],
    **gfig(10, 1, 70, 10, TM, TH, [(smooth(lambda t: 20 + 45 * (1 - math.exp(-t / 6)), 0, 10), 'thick')], u=0.5, minor=2)))

mcb = 20 / ((2.2 - 1.2) / 60)
Lb = 40 - mcb * 1.2 / 60
Q.append(sq(3,
    r'一名學生把電熱器插入一塊 1.5 kg 的金屬塊中，先用 40 W 加熱，記錄 $\theta$–$t$ 線 P；待金屬塊冷卻回室溫後，改用 60 W 加熱，記錄 $\theta$–$t$ 線 Q（見圖）。假設兩次實驗中金屬塊散熱的平均速率 $L$ 相同。',
    r'A student inserts a heater in a 1.5 kg metal block. First the block is heated at 40 W, giving $\theta$–$t$ graph P; after the block has cooled back to room temperature, it is heated at 60 W, giving graph Q (see figure). Assume the average rate of heat loss $L$ is the same in both experiments.',
    [P(2, 3, r'求線 P 和線 Q 的斜率，以 °C s$^{-1}$ 為單位。', r'Find the slopes of P and Q in °C s$^{-1}$.', r'P：$\dfrac{32-20}{600}=0.020$ °C s$^{-1}$ \quad 1A\\Q：$\dfrac{42-20}{600}=%s$ °C s$^{-1}$ \quad 1A' % sf(22 / 600, 3), r'P: $\dfrac{32-20}{600}=0.020$ °C s$^{-1}$ \quad 1A\\Q: $\dfrac{42-20}{600}=%s$ °C s$^{-1}$ \quad 1A' % sf(22 / 600, 3), '1A+1A'),
     P(3, 4, r'寫出兩次實驗的能量方程，並證明金屬塊的熱容量為 1200 J °C$^{-1}$。', r'Write down the energy equations for the two experiments and show that the heat capacity of the block is 1200 J °C$^{-1}$.',
       r'$40-L=C\times0.020$ \quad 1M\\$60-L=C\times%s$ \quad 1M\\相減：$20=C\times(%s-0.020)$，$C=%s$ J °C$^{-1}$ \quad 1' % (sf(22 / 600, 3), sf(22 / 600, 3), g(mcb)),
       r'$40-L=C\times0.020$ \quad 1M\\$60-L=C\times%s$ \quad 1M\\Subtracting: $20=C\times(%s-0.020)$, $C=%s$ J °C$^{-1}$ \quad 1' % (sf(22 / 600, 3), sf(22 / 600, 3), g(mcb)), '1M+1M+1'),
     P(1, 2, r'求金屬的比熱容量。', r'Find the specific heat capacity of the metal.', r'$c=\dfrac{1200}{1.5}=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(mcb / 1.5), r'$c=\dfrac{1200}{1.5}=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(mcb / 1.5), '1A'),
     P(1, 2, r'求 $L$。', r'Find $L$.', r'$L=40-1200\times0.020=%s$ W \quad 1A' % g(Lb), r'$L=40-1200\times0.020=%s$ W \quad 1A' % g(Lb), '1A')],
    **gz(10, 1, 50, 5, TM, [([(0, 20), (10, 32)], 'thick'), ([(0, 20), (10, 42)], 'thick')], [(10, 32, 'P', 'P', 'right'), (10, 42, 'Q', 'Q', 'right')], u=0.55, minor=5)))
chk(mcb, 1200)
chk(Lb, 16)

Es = 150 * CW * 15
Ps = Es / (3 * 3600)
Q.append(sq(2,
    r'一部太陽能熱水器的水缸盛有 150 kg 的水。圖示某天由上午 9:00（$t=0$）起，缸內水溫 $\theta$ 隨時間 $t$ 的變化。集熱板的面積為 2.0 m$^{2}$，在上午 9:00 至中午 12:00 期間，每 1 m$^{2}$ 集熱板平均每秒接收 800 J 的太陽能。' + WATER,
    r'The tank of a solar water heater holds 150 kg of water. The graph shows how the water temperature $\theta$ varies with time $t$ on a certain day, starting from 9:00 a.m. ($t=0$). The collector panel has an area of 2.0 m$^{2}$, and from 9:00 a.m. to 12:00 noon each 1 m$^{2}$ of panel receives on average 800 J of solar energy per second. ' + WE,
    [P(2, 3, r'求上午 9:00 至中午 12:00 期間水吸收的能量。', r'Find the energy absorbed by the water from 9:00 a.m. to 12:00 noon.', r'$Q=150\times4200\times(39-24)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Es), r'$Q=150\times4200\times(39-24)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Es), '1M+1A'),
     P(2, 3, r'求水吸收能量的平均功率。', r'Find the average power absorbed by the water.', r'$P=\dfrac{%s}{3\times3600}$ \quad 1M\\$=%s$ W \quad 1A' % (sci(Es), g(Ps)), r'$P=\dfrac{%s}{3\times3600}$ \quad 1M\\$=%s$ W \quad 1A' % (sci(Es), g(Ps)), '1M+1A'),
     P(2, 3, r'求這段時間太陽能熱水器的效率。', r'Find the efficiency of the solar water heater during this period.', r'接收功率 $=800\times2.0=1600$ W \quad 1M\\效率 $=\dfrac{%s}{1600}=%s$ \quad 1A' % (g(Ps), pct(Ps / 1600)), r'Power received $=800\times2.0=1600$ W \quad 1M\\Efficiency $=\dfrac{%s}{1600}=%s$ \quad 1A' % (g(Ps), pct(Ps / 1600)), '1M+1A')],
    **gfig(6, 1, 50, 5, '$t$ / h', TH, [([(0, 24), (3, 39), (4, 41.5), (5, 43), (6, 43.5)], 'thick')], u=0.6, minor=5)))

# ---------------- graph S ----------------
Q.append(s(1, 2, 3, r'某液體的 $\theta$–$t$ 線是一條直線，通過 ($t=0$, $\theta=18$ °C) 和 ($t=240$ s, $\theta=42$ °C) 兩點。求液體溫度上升的速率。', r'The $\theta$–$t$ graph of a liquid is a straight line through ($t=0$, $\theta=18$ °C) and ($t=240$ s, $\theta=42$ °C). Find the rate of rise of the liquid temperature.',
    r'速率 $=\dfrac{42-18}{240}$ \quad 1M\\$=0.10$ °C s$^{-1}$ \quad 1A', r'Rate $=\dfrac{42-18}{240}$ \quad 1M\\$=0.10$ °C s$^{-1}$ \quad 1A'))

Q.append(s(1, 2, 3, r'一個電熱器加熱 0.40 kg 的水，水的 $\theta$–$t$ 線斜率為 0.15 °C s$^{-1}$。假設沒有熱散失，求電熱器的功率。' + WATER,
    r'A heater heats 0.40 kg of water and the slope of the $\theta$–$t$ graph is 0.15 °C s$^{-1}$. Assuming no heat loss, find the power of the heater. ' + WE,
    r'$P=mc\times\text{斜率}=0.40\times4200\times0.15$ \quad 1M\\$=%s$ W \quad 1A' % g(0.4 * CW * 0.15), r'$P=mc\times\text{slope}=0.40\times4200\times0.15$ \quad 1M\\$=%s$ W \quad 1A' % g(0.4 * CW * 0.15)))

cA = 4200 * 0.12 / 0.30
Q.append(s(2, 2, 3, r'用兩個相同的電熱器分別加熱質量相同的水和液體 A。水的 $\theta$–$t$ 線斜率為 0.12 °C s$^{-1}$，液體 A 的斜率為 0.30 °C s$^{-1}$。假設沒有熱散失，求 A 的比熱容量。' + WATER,
    r'Two identical heaters heat equal masses of water and liquid A. The slope of the $\theta$–$t$ graph is 0.12 °C s$^{-1}$ for water and 0.30 °C s$^{-1}$ for A. Assuming no heat loss, find the specific heat capacity of A. ' + WE,
    r'$c\propto\dfrac{1}{\text{斜率}}$：$c_A=4200\times\dfrac{0.12}{0.30}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(cA), r'$c\propto\dfrac{1}{\text{slope}}$: $c_A=4200\times\dfrac{0.12}{0.30}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(cA)))

Lw = 1.2 * CW * 0.80 / 60
Q.append(s(2, 2, 3, r'一壺 1.2 kg 的熱水在空氣中冷卻。某時刻水的 $\theta$–$t$ 線的斜率為 $-0.80$ °C min$^{-1}$。求此時水散熱的速率。' + WATER,
    r'A kettle of 1.2 kg of hot water cools in air. At a certain moment the slope of its $\theta$–$t$ graph is $-0.80$ °C min$^{-1}$. Find the rate of heat loss at that moment. ' + WE,
    r'$\dfrac{Q}{t}=1.2\times4200\times\dfrac{0.80}{60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Lw), r'$\dfrac{Q}{t}=1.2\times4200\times\dfrac{0.80}{60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Lw)))

Q.append(s(1, 2, 3, r'某液體被加熱時，溫度 $\theta$（°C）與時間 $t$（s）的關係為 $\theta=20+0.050t$。液體溫度何時達到 65 °C？', r'When a liquid is heated, its temperature $\theta$ (°C) and time $t$ (s) are related by $\theta=20+0.050t$. When does the liquid reach 65 °C?',
    r'$65=20+0.050t$ \quad 1M\\$t=900$ s \quad 1A', r'$65=20+0.050t$ \quad 1M\\$t=900$ s \quad 1A'))

C6s = 120 / 0.024
L6s = 120 - C6s * 0.020
Q.append(s(2, 3, 4, r'一個 120 W 的電熱器加熱一杯液體。杯加了蓋並包上隔熱物料時，$\theta$–$t$ 線的斜率為 0.024 °C s$^{-1}$（假設此時沒有熱散失）；拿走蓋和隔熱物料後，在相同溫度範圍內斜率為 0.020 °C s$^{-1}$。求拿走蓋和隔熱物料後液體散熱的速率。',
    r'A 120 W heater heats a cup of liquid. With a lid and insulation, the slope of the $\theta$–$t$ graph is 0.024 °C s$^{-1}$ (assume no heat loss in this case); without them, the slope over the same temperature range is 0.020 °C s$^{-1}$. Find the rate of heat loss without the lid and insulation.',
    r'熱容量 $mc=\dfrac{120}{0.024}=%s$ J °C$^{-1}$ \quad 1M\\吸收能量的速率 $=%s\times0.020=%s$ W \quad 1M\\散熱率 $=120-%s=%s$ W \quad 1A' % (g(C6s), g(C6s), g(C6s * 0.02), g(C6s * 0.02), g(L6s)),
    r'Heat capacity $mc=\dfrac{120}{0.024}=%s$ J °C$^{-1}$ \quad 1M\\Rate of energy gain $=%s\times0.020=%s$ W \quad 1M\\Rate of loss $=120-%s=%s$ W \quad 1A' % (g(C6s), g(C6s), g(C6s * 0.02), g(C6s * 0.02), g(L6s))))


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('heater', 'MC'): 17, ('heater', 'SQ'): 10, ('heater', 'S'): 7,
                           ('mix', 'MC'): 17, ('mix', 'SQ'): 10, ('mix', 'S'): 7,
                           ('graph', 'MC'): 16, ('graph', 'SQ'): 10, ('graph', 'S'): 6}), cnt
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            assert '@' not in q['why_zh'] + q['why_en'], i
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    for a, b, tol in NUM:
        assert abs(a - b) <= tol * max(1, abs(b)), (a, b)
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = Counter(q['topic'] for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs, sq_with_fig=dict(sqf))


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
