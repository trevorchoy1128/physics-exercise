# A3 新題（批次 A3-b1）：熱容量、比熱容量（Q = mcΔT 基本代入，著重單位換算）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random

TOPICS = {'hc': {'zh': '熱容量', 'en': 'Heat capacity'},
          'shc': {'zh': '比熱容量', 'en': 'Specific heat capacity'}}
T = 'hc'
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
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, n - 1) >= 10:
        e += 1
        m = x / 10 ** e
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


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


def display(x, y, txt, lab, w=2.0):
    """數字顯示錶（焦耳計／天平）。"""
    s = r'\draw[line width=0.7pt,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x, y, x + w, y + 0.9)
    s += r'\draw[fill=gray!12] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x + 0.15, y + 0.3, x + w - 0.15, y + 0.75)
    s += r'\node[font=\small\ttfamily] at (%.3f,%.3f) {%s};' % (x + w / 2, y + 0.525, txt)
    s += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x + w / 2, y, lab)
    return s


def therm_read(x, y, temp, lab, tmin=0, tmax=100):
    """溫度計（液柱按讀數）+ 下方標籤及讀數。"""
    lev = (temp - tmin) / (tmax - tmin)
    s = thermometer(x, y, 2.6, lev)
    s += r'\node[below,align=center,inner sep=2pt] at (%.3f,%.3f) {%s\\%s °C};' % (x, y - 0.2, lab, temp)
    return s


def fig_two_therm(L, t1, t2, tmin=0, tmax=100):
    lab = {'zh': ('加熱前', '加熱後'), 'en': ('before heating', 'after heating')}[L]
    b = PIC + therm_read(0, 0, t1, lab[0], tmin, tmax) + therm_read(3.0, 0, t2, lab[1], tmin, tmax)
    return b + END


def fig_joule_block(L, j1, j2, t1, t2):
    """金屬塊 + 電熱器 + 焦耳計讀數及溫度計讀數（前／後）。"""
    W = {'zh': ('金屬塊', '電熱器', '焦耳計（開始）', '焦耳計（完結）', '開始', '完結', '至電源'),
         'en': ('metal block', 'heater', 'joulemeter (start)', 'joulemeter (end)', 'start', 'end', 'to supply')}[L]
    b = PIC
    b += r'\draw[line width=0.8pt,fill=gray!20] (0,0) rectangle (2.4,1.8);'
    b += r'\node at (1.2,0.25) {%s};' % W[0]
    b += r'\draw[fill=white] (0.45,0.6) rectangle (0.75,2.3);'
    b += r'\node[left,inner sep=2pt] at (0.42,2.15) {%s};' % W[1]
    b += r'\draw (0.52,2.3) -- (0.52,2.7) (0.68,2.3) -- (0.68,2.7);'
    b += r'\node[above,inner sep=1pt] at (0.6,2.7) {%s};' % W[6]
    b += thermometer(1.7, 0.75, 2.2, 0.5)
    b += display(3.2, 1.3, j1 + ' kJ', W[2], 2.2) + display(5.9, 1.3, j2 + ' kJ', W[3], 2.2)
    b += r'\node[align=center] at (4.3,0.15) {%s\\%s °C};' % (W[4], t1)
    b += r'\node[align=center] at (7.0,0.15) {%s\\%s °C};' % (W[5], t2)
    return b + END


def fig_balance(L, reading):
    W = {'zh': ('水', '電子天平', '（已扣除燒杯質量）'), 'en': ('water', 'electronic balance', '(beaker mass already zeroed)')}[L]
    b = PIC
    b += r'\draw[line width=0.8pt,fill=white] (-0.4,0) -- (3.4,0) -- (3.2,0.9) -- (-0.2,0.9) -- cycle;'
    b += r'\draw[fill=gray!12] (0.6,0.2) rectangle (2.4,0.7); \node[font=\small\ttfamily] at (1.5,0.45) {%s g};' % reading
    b += r'\draw[line width=0.8pt] (0.0,0.9) rectangle (3.0,1.0);'
    b += r'\fill[gray!15] (0.5,1.0) rectangle (2.5,2.2);'
    b += r'\draw[line width=0.8pt] (0.5,2.8) -- (0.5,1.0) -- (2.5,1.0) -- (2.5,2.8);'
    b += r'\draw[line width=0.4pt] (0.5,2.2) -- (2.5,2.2);'
    b += r'\node at (1.5,1.6) {%s};' % W[0]
    b += r'\node[below,align=center,inner sep=2pt] at (1.5,0) {%s\\%s};' % (W[1], W[2])
    return b + END


def fig_two_blocks(L, a, bb):
    """兩塊金屬塊（各附溫度計）及標籤。a、bb = (名, 質量, 比熱容量)。"""
    b = PIC
    for i, (nm, m, c) in enumerate((a, bb)):
        x = i * 4.0
        b += r'\draw[line width=0.8pt,fill=gray!20] (%.2f,0) rectangle (%.2f,1.4);' % (x, x + 2.6)
        b += thermometer(x + 1.9, 0.5, 2.0, 0.3)
        b += r'\node at (%.2f,0.75) {%s};' % (x + 0.85, nm)
        b += r'\node[below,align=center,inner sep=3pt] at (%.2f,0) {%s\\%s};' % (x + 1.3, m, c)
    return b + END


# ---------------- MC helper ----------------
CHECK = []
CNT = {c: 0 for c in 'ABCD'}
_rnd = random.Random(31)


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


Q = []

# =====================================================================
# 課題 hc：熱容量  (MC 17, SQ 10, S 7)
# =====================================================================
T = 'hc'

# ---- MC ----
Q.append(mc(1,
    r'下列哪一項是熱容量的單位？',
    r'Which of the following is a unit of heat capacity?',
    'J K$^{-1}$', ['J kg$^{-1}$ K$^{-1}$', 'J kg$^{-1}$', 'W °C$^{-1}$'],
    r'熱容量 $C=\dfrac{Q}{\Delta T}$，單位是 J K$^{-1}$（或 J °C$^{-1}$）。@1 是比熱容量的單位；@2 漏了溫度；@3 的 W 是功率單位，不是能量。',
    r'Heat capacity $C=\dfrac{Q}{\Delta T}$, so its unit is J K$^{-1}$ (or J °C$^{-1}$). @1 is the unit of specific heat capacity; @2 has no temperature; @3 uses W, a unit of power, not energy.'))

C, t1, t2 = 1350, 25, 205
E = C * (t2 - t1)
Q.append(mc(1,
    r'一個鑄鐵鑊的熱容量為 1350 J °C$^{-1}$。把它由 25 °C 加熱至 205 °C，它吸收了多少能量？',
    r'A cast-iron wok has a heat capacity of 1350 J °C$^{-1}$. How much energy does it absorb when heated from 25 °C to 205 °C?',
    J(E), [J(C * t2), J(C / (t2 - t1)), '%s J' % sf(E / 1000, 3)],
    r'$Q=C\Delta T=1350\times(205-25)=%s$ J。@1：誤用末溫 205 °C 作溫度變化；@2：把 $C$ 除以 $\Delta T$；@3：把以 kJ 計的數值寫成 J。' % sci(E),
    r'$Q=C\Delta T=1350\times(205-25)=%s$ J. @1: the final temperature 205 °C is used as the temperature change; @2: $C$ is divided by $\Delta T$; @3: the value in kJ is written as J.' % sci(E)))

E, dT = 9.6e3, 12
C = E / dT
Q.append(mc(1,
    r'一塊石頭吸收了 9.6 kJ 的能量後，溫度上升了 12 K。石頭的熱容量是多少？',
    r'A stone absorbs 9.6 kJ of energy and its temperature rises by 12 K. What is the heat capacity of the stone?',
    '%s J K$^{-1}$' % g(C), ['0.8 J K$^{-1}$', '$%s$ J K$^{-1}$' % sci(E * dT), '$%s$ J K$^{-1}$' % sci(dT / E)],
    r'$C=\dfrac{Q}{\Delta T}=\dfrac{9.6\times10^{3}}{12}=800$ J K$^{-1}$。@1：沒有把 kJ 換成 J；@2：把 $Q$ 乘 $\Delta T$；@3：把式子倒轉。',
    r'$C=\dfrac{Q}{\Delta T}=\dfrac{9.6\times10^{3}}{12}=800$ J K$^{-1}$. @1: kJ not converted to J; @2: $Q$ multiplied by $\Delta T$; @3: the formula is inverted.'))

Q.append(mc(1,
    r'一件物體的熱容量是指',
    r'The heat capacity of an object is',
    ('使整件物體的溫度上升 1 °C 所需的能量。', 'the energy needed to raise the temperature of the whole object by 1 °C.'),
    [('使 1 kg 該物體的溫度上升 1 °C 所需的能量。', 'the energy needed to raise the temperature of 1 kg of the object by 1 °C.'),
     ('物體在某溫度時所含的總能量。', 'the total energy contained in the object at a certain temperature.'),
     ('物體每秒吸收的能量。', 'the energy absorbed by the object per second.')],
    r'熱容量 $C=\dfrac{Q}{\Delta T}$，是使「整件物體」溫度上升 1 °C（或 1 K）所需的能量。@1 是比熱容量的定義；@2 混淆了熱容量與內能；@3 是功率的概念。',
    r'Heat capacity $C=\dfrac{Q}{\Delta T}$ is the energy needed to raise the temperature of the whole object by 1 °C (or 1 K). @1 is the definition of specific heat capacity; @2 confuses heat capacity with internal energy; @3 describes power.'))

C, t1, t2 = 320, 85, 60
E = C * (t1 - t2)
Q.append(mc(1,
    r'一個保溫壺（連壺內的熱水）的熱容量為 320 J °C$^{-1}$。它的溫度由 85 °C 下降至 60 °C，放出了多少能量？',
    r'A vacuum flask (together with the hot water inside) has a heat capacity of 320 J °C$^{-1}$. Its temperature falls from 85 °C to 60 °C. How much energy is released?',
    '%d J' % E, [J(C * t2), J(C * t1), '%s J' % sf(C / (t1 - t2), 3)],
    r'$Q=C\Delta T=320\times(85-60)=8000$ J。@1：只用末溫 60 °C；@2：只用初溫 85 °C；@3：把 $C$ 除以 $\Delta T$。',
    r'$Q=C\Delta T=320\times(85-60)=8000$ J. @1: only the final temperature 60 °C is used; @2: only the initial temperature 85 °C is used; @3: $C$ is divided by $\Delta T$.'))

m, c = 0.80, 385
C = m * c
Q.append(mc(1,
    r'一塊銅的質量為 800 g，銅的比熱容量為 385 J kg$^{-1}$ °C$^{-1}$。這塊銅的熱容量是多少？',
    r'A copper block has a mass of 800 g. The specific heat capacity of copper is 385 J kg$^{-1}$ °C$^{-1}$. What is the heat capacity of the block?',
    '%s J °C$^{-1}$' % g(C), ['$%s$ J °C$^{-1}$' % sci(800 * c), '%s J °C$^{-1}$' % sf(c / m, 3), '$%s$ J °C$^{-1}$' % sci(m / c)],
    r'$C=mc=0.80\times385=%s$ J °C$^{-1}$。@1：沒有把 800 g 換成 0.80 kg；@2：把 $c$ 除以 $m$；@3：把 $m$ 除以 $c$。' % g(C),
    r'$C=mc=0.80\times385=%s$ J °C$^{-1}$. @1: 800 g not converted to 0.80 kg; @2: $c$ divided by $m$; @3: $m$ divided by $c$.' % g(C)))

C, E = 45e3, 2.7e6
dT = E / C
Q.append(mc(2,
    r'一部汽車引擎（連冷卻液）的熱容量為 45 kJ °C$^{-1}$。若它吸收了 2.7 MJ 的能量，溫度上升多少？假設沒有熱散失。',
    r'A car engine (together with its coolant) has a heat capacity of 45 kJ °C$^{-1}$. If it absorbs 2.7 MJ of energy, what is its temperature rise? Assume no heat loss.',
    '%s °C' % g(dT), ['0.060 °C', '$%s$ °C' % sci(E / 45), '%s °C' % sf(C / E * 1e3, 3)],
    r'$\Delta T=\dfrac{Q}{C}=\dfrac{2.7\times10^{6}}{45\times10^{3}}=60$ °C。@1：把 2.7 MJ 寫成 $2.7\times10^{3}$ J（MJ 當作 kJ）；@2：沒有把 kJ °C$^{-1}$ 換成 J °C$^{-1}$；@3：把 $C$ 除以 $Q$（並以 kJ 及 MJ 代入）。',
    r'$\Delta T=\dfrac{Q}{C}=\dfrac{2.7\times10^{6}}{45\times10^{3}}=60$ °C. @1: 2.7 MJ is taken as $2.7\times10^{3}$ J (MJ treated as kJ); @2: kJ °C$^{-1}$ not converted to J °C$^{-1}$; @3: $C$ divided by $Q$ (using kJ and MJ).'))

Q.append(mc(2,
    r'物體 P 和 Q 由同一種物料造成，P 的質量是 Q 的 2 倍。P 與 Q 的熱容量之比 $C_P : C_Q$ 是多少？',
    r'Objects P and Q are made of the same material. The mass of P is twice that of Q. What is the ratio of their heat capacities $C_P : C_Q$?',
    '2 : 1', ['1 : 2', '1 : 1', '4 : 1'],
    r'$C=mc$，$c$ 相同，故 $C\propto m$，$C_P:C_Q=2:1$。@1：比例倒轉；@2：混淆了熱容量與比熱容量（比熱容量才與質量無關）；@3：誤以為 $C\propto m^2$。',
    r'$C=mc$ with the same $c$, so $C\propto m$ and $C_P:C_Q=2:1$. @1: ratio inverted; @2: heat capacity is confused with specific heat capacity (only the latter is independent of mass); @3: $C\propto m^2$ wrongly assumed.'))

# Q–ΔT 線圖
GX = [((0, 0), (20, 12)), ((0, 0), (25, 6))]
def fig_QdT(L):
    xl = {'zh': r'$\Delta T$ / °C', 'en': r'$\Delta T$ / °C'}[L]
    return graph(25, 5, 12, 2, xl, r'$Q$ / kJ', [(list(GX[0]), 'thick'), (list(GX[1]), 'thick')], u=1.0,
                 labels=[(16, 9.6, 'X', 'above left'), (22.5, 5.4, 'Y', 'below right')])
CX, CY = 12e3 / 20, 6e3 / 25
Q.append(mc(2,
    r'圖中顯示兩件物體 X 和 Y 所吸收的能量 $Q$ 與其溫度變化 $\Delta T$ 的關係。物體 Y 的熱容量是多少？',
    r'The graph shows the energy $Q$ absorbed by two objects X and Y against their temperature change $\Delta T$. What is the heat capacity of object Y?',
    '%s J °C$^{-1}$' % g(CY), ['0.24 J °C$^{-1}$', '$%s$ J °C$^{-1}$' % sci(25 / 6e3), '%s J °C$^{-1}$' % g(CX)],
    r'熱容量 = 線的斜率：$C_Y=\dfrac{6\times10^{3}}{25}=240$ J °C$^{-1}$。@1：沒有把 kJ 換成 J；@2：把斜率倒轉（$\Delta T/Q$）；@3：讀了 X 的線（$\dfrac{12\times10^3}{20}=600$ J °C$^{-1}$）。',
    r'Heat capacity = slope of the line: $C_Y=\dfrac{6\times10^{3}}{25}=240$ J °C$^{-1}$. @1: kJ not converted to J; @2: slope inverted ($\Delta T/Q$); @3: line X is read instead ($\dfrac{12\times10^3}{20}=600$ J °C$^{-1}$).',
    fig_zh=fig_QdT('zh'), fig_en=fig_QdT('en')))

E = 4.8e3
dX, dY = E / CX, E / CY
Q.append(mc(2,
    r'圖中顯示兩件物體 X 和 Y 所吸收的能量 $Q$ 與其溫度變化 $\Delta T$ 的關係。若 X 和 Y 各吸收 4.8 kJ 的能量，兩者的溫度上升相差多少？',
    r'The graph shows the energy $Q$ absorbed by two objects X and Y against their temperature change $\Delta T$. If X and Y each absorb 4.8 kJ of energy, what is the difference between their temperature rises?',
    '%s °C' % g(dY - dX), ['%s °C' % g(dY), '%s °C' % g(dX), '%s °C' % g(dX + dY)],
    r'由圖 $C_X=600$ J °C$^{-1}$、$C_Y=240$ J °C$^{-1}$。$\Delta T_X=\dfrac{4800}{600}=%s$ °C，$\Delta T_Y=\dfrac{4800}{240}=%s$ °C，相差 %s °C。@1 只是 Y 的升幅；@2 只是 X 的升幅；@3 把兩者相加。' % (g(dX), g(dY), g(dY - dX)),
    r'From the graph, $C_X=600$ J °C$^{-1}$ and $C_Y=240$ J °C$^{-1}$. $\Delta T_X=\dfrac{4800}{600}=%s$ °C and $\Delta T_Y=\dfrac{4800}{240}=%s$ °C; difference $=%s$ °C. @1 is the rise of Y only; @2 is the rise of X only; @3 adds the two.' % (g(dX), g(dY), g(dY - dX)),
    fig_zh=fig_QdT('zh'), fig_en=fig_QdT('en')))

Q.append(mcs(2,
    r'下列有關熱容量的敍述，哪些正確？\\(1) 由同一種物料造成的物體，質量愈大，熱容量愈大。\\(2) 兩件熱容量相同的物體吸收相同的能量，溫度上升相同。\\(3) 加熱後，熱容量較大的物體的溫度一定較高。',
    r'Which of the following statements about heat capacity is/are correct?\\(1) For objects made of the same material, the larger the mass, the larger the heat capacity.\\(2) Two objects of the same heat capacity absorbing the same energy have the same temperature rise.\\(3) After heating, the object with the larger heat capacity must be at a higher temperature.',
    '12', ['1', '2', '123'],
    r'(1) 正確：$C=mc$。(2) 正確：$\Delta T=\dfrac{Q}{C}$。(3) 錯誤：熱容量較大，吸收同樣能量時升溫反而較少，而且末溫還與初溫有關。',
    r'(1) Correct: $C=mc$. (2) Correct: $\Delta T=\dfrac{Q}{C}$. (3) Incorrect: a larger heat capacity gives a smaller temperature rise for the same energy, and the final temperature also depends on the initial temperature.'))

V = 1.5
C = V * CW
Q.append(mc(2,
    r'一個水壺盛有 1.5 L 的水。這些水的熱容量是多少？（1 L 水的質量 = 1 kg；水的比熱容量 = 4200 J kg$^{-1}$ °C$^{-1}$）',
    r'A kettle contains 1.5 L of water. What is the heat capacity of this water? (Mass of 1 L of water $=1$ kg; specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$)',
    '%s J °C$^{-1}$' % g(C), ['$%s$ J °C$^{-1}$' % sci(1500 * CW), '%s J °C$^{-1}$' % g(CW / V), '4200 J °C$^{-1}$'],
    r'$m=1.5$ kg，$C=mc=1.5\times4200=6300$ J °C$^{-1}$。@1：把 1.5 L 當作 1500 kg（用了 g 的數值）；@2：把 $c$ 除以 $m$；@3：把比熱容量當作熱容量。',
    r'$m=1.5$ kg, $C=mc=1.5\times4200=6300$ J °C$^{-1}$. @1: 1.5 L taken as 1500 kg (the value in g used); @2: $c$ divided by $m$; @3: specific heat capacity taken as heat capacity.'))

Cp, mw, t1, t2 = 450, 2.0, 20, 100
E = (Cp + mw * CW) * (t2 - t1)
Q.append(mc(2,
    r'一個熱容量為 450 J °C$^{-1}$ 的鋁煲盛有 2.0 kg 的水，兩者初溫都是 20 °C。要把煲和水一同加熱至 100 °C，需要多少能量？假設沒有熱散失。' + WATER,
    r'An aluminium pot of heat capacity 450 J °C$^{-1}$ contains 2.0 kg of water, both initially at 20 °C. How much energy is needed to heat the pot and the water together to 100 °C? Assume no heat loss. ' + WATER_E,
    J(E), [J(mw * CW * 80), J(Cp * 80), J((Cp + mw * CW) * 100)],
    r'$Q=(C_\text{煲}+mc)\Delta T=(450+2.0\times4200)(80)=%s$ J。@1：漏了煲；@2：只計煲；@3：用 100 °C 作溫度變化。' % sci(E),
    r'$Q=(C_\text{pot}+mc)\Delta T=(450+2.0\times4200)(80)=%s$ J. @1: the pot is omitted; @2: only the pot is counted; @3: 100 °C is used as the temperature change.' % sci(E)))

E, T1, T2 = 3.6e3, 293, 303
C = E / (T2 - T1)
Q.append(mc(2,
    r'一件物體吸收 3.6 kJ 的能量後，溫度由 293 K 升至 303 K。物體的熱容量是多少？',
    r'An object absorbs 3.6 kJ of energy and its temperature rises from 293 K to 303 K. What is the heat capacity of the object?',
    '%s J K$^{-1}$' % g(C), ['0.36 J K$^{-1}$', '%s J K$^{-1}$' % sf(E / T1, 3), '%s J K$^{-1}$' % sf(E / T2, 3)],
    r'$\Delta T=303-293=10$ K，$C=\dfrac{3600}{10}=360$ J K$^{-1}$。@1：沒有把 kJ 換成 J；@2：用初溫 293 K 作溫度變化；@3：用末溫 303 K 作溫度變化。',
    r'$\Delta T=303-293=10$ K, $C=\dfrac{3600}{10}=360$ J K$^{-1}$. @1: kJ not converted to J; @2: the initial temperature 293 K used as the change; @3: the final temperature 303 K used as the change.'))

# 難：能量比 2:3，熱容量比 4:1
Q.append(mc(3,
    r'物體 X 和 Y 的熱容量之比 $C_X:C_Y=4:1$。X 和 Y 所吸收的能量之比為 $2:3$。假設沒有熱散失，X 與 Y 的溫度上升之比 $\Delta T_X:\Delta T_Y$ 是多少？',
    r'The heat capacities of objects X and Y are in the ratio $C_X:C_Y=4:1$. The energies absorbed by X and Y are in the ratio $2:3$. Assuming no heat loss, what is the ratio of their temperature rises $\Delta T_X:\Delta T_Y$?',
    '1 : 6', ['6 : 1', '8 : 3', '2 : 3'],
    r'$\Delta T=\dfrac{Q}{C}$：$\Delta T_X:\Delta T_Y=\dfrac{2}{4}:\dfrac{3}{1}=1:6$。@1：比例倒轉；@2：把 $Q$ 乘 $C$；@3：忽略了熱容量的不同。',
    r'$\Delta T=\dfrac{Q}{C}$: $\Delta T_X:\Delta T_Y=\dfrac{2}{4}:\dfrac{3}{1}=1:6$. @1: ratio inverted; @2: $Q$ multiplied by $C$; @3: the difference in heat capacity is ignored.'))

E, mw = 3.6e5, 1.0
Ct = E / 80
Cp = Ct - mw * CW
chk(Cp, 300)
Q.append(mc(3,
    r'一個煲盛有 1.0 kg 的水。供給 $3.6\times10^{5}$ J 的能量後，煲和水的溫度一同由 20 °C 升至 100 °C。假設沒有熱散失，煲的熱容量是多少？' + WATER,
    r'A pot contains 1.0 kg of water. After $3.6\times10^{5}$ J of energy is supplied, the temperature of the pot and the water rises together from 20 °C to 100 °C. Assuming no heat loss, what is the heat capacity of the pot? ' + WATER_E,
    '%s J °C$^{-1}$' % g(Cp), ['%s J °C$^{-1}$' % g(Ct), '%s J °C$^{-1}$' % g(E / 100 - CW), '%s J °C$^{-1}$' % g(Ct - CW / 1000)],
    r'總熱容量 $=\dfrac{3.6\times10^{5}}{80}=4500$ J °C$^{-1}$，水的熱容量 $=1.0\times4200=4200$ J °C$^{-1}$，煲的熱容量 $=4500-4200=300$ J °C$^{-1}$。@1：沒有減去水的熱容量；@2：用 100 °C 作溫度變化；@3：水的質量當作 1.0 g。',
    r'Total heat capacity $=\dfrac{3.6\times10^{5}}{80}=4500$ J °C$^{-1}$; heat capacity of water $=1.0\times4200=4200$ J °C$^{-1}$; pot $=4500-4200=300$ J °C$^{-1}$. @1: the water is not subtracted; @2: 100 °C used as the temperature change; @3: the water mass taken as 1.0 g.'))

# 難：兩次讀數求初溫
E1, th1, E2, th2 = 2.0e3, 24.0, 5.0e3, 30.0
C = (E2 - E1) / (th2 - th1)
t0 = th1 - E1 / C
chk(t0, 20.0)
Cw = E2 / th2
t0w = th1 - E1 / Cw
Q.append(mc(3,
    r'一名學生加熱一件物體。當物體共吸收了 2.0 kJ 的能量時，它的溫度是 24.0 °C；當共吸收了 5.0 kJ 時，溫度是 30.0 °C。假設沒有熱散失，物體的初溫是多少？',
    r'A student heats an object. When the object has absorbed a total of 2.0 kJ of energy, its temperature is 24.0 °C; when it has absorbed a total of 5.0 kJ, its temperature is 30.0 °C. Assuming no heat loss, what was the initial temperature of the object?',
    '%.1f °C' % t0, ['%.1f °C' % (th1 - (th2 - th1)), '%.1f °C' % t0w, '0 °C'],
    r'$C=\dfrac{(5.0-2.0)\times10^{3}}{30.0-24.0}=500$ J °C$^{-1}$；首 2.0 kJ 令溫度上升 $\dfrac{2000}{500}=4.0$ °C，初溫 $=24.0-4.0=20.0$ °C。@1：以為首 2.0 kJ 也令溫度上升 6.0 °C；@2：誤以為物體由 0 °C 開始，用 $C=\dfrac{5000}{30.0}$；@3：以為未加熱時溫度為 0 °C。',
    r'$C=\dfrac{(5.0-2.0)\times10^{3}}{30.0-24.0}=500$ J °C$^{-1}$; the first 2.0 kJ raises the temperature by $\dfrac{2000}{500}=4.0$ °C, so the initial temperature $=24.0-4.0=20.0$ °C. @1: assumes the first 2.0 kJ also gives a 6.0 °C rise; @2: wrongly takes the start as 0 °C and uses $C=\dfrac{5000}{30.0}$; @3: assumes the unheated temperature is 0 °C.'))

# ---- SQ ----
C, t1, t2, t3 = 1.8e3, 16, 31, 19
Q.append(sq(1,
    r'花園內一塊花崗岩石凳的熱容量為 1.8 kJ °C$^{-1}$。日間陽光照射，石凳的溫度由 16 °C 升至 31 °C。',
    r'A granite bench in a garden has a heat capacity of 1.8 kJ °C$^{-1}$. In the daytime, sunlight raises its temperature from 16 °C to 31 °C.',
    [P(2, 2, r'求石凳吸收的能量。', r'Find the energy absorbed by the bench.',
       r'$Q=C\Delta T=(1.8\times10^{3})(31-16)$ \quad 1M\\$=%s$ J \quad 1A' % sci(C * 15),
       r'$Q=C\Delta T=(1.8\times10^{3})(31-16)$ \quad 1M\\$=%s$ J \quad 1A' % sci(C * 15), '1M+1A'),
     P(2, 2, r'晚上石凳冷卻至 19 °C。求它在晚上放出的能量，答案以 kJ 表示。', r'At night the bench cools to 19 °C. Find the energy it releases at night, in kJ.',
       r'$Q=(1.8\times10^{3})(31-19)=%s$ J \quad 1M\\$=%s$ kJ \quad 1A' % (sci(C * 12), sf(C * 12 / 1e3, 3)),
       r'$Q=(1.8\times10^{3})(31-19)=%s$ J \quad 1M\\$=%s$ kJ \quad 1A' % (sci(C * 12), sf(C * 12 / 1e3, 3)), '1M+1A')]))

CA, CB, CC = 600, 1700, 380
E = 7.6e3
Q.append(sq(1,
    r'下表列出三件物體的熱容量。',
    r'The table shows the heat capacities of three objects.',
    [P(1, 1, r'哪件物體使溫度上升 1 °C 所需的能量最少？', r'Which object needs the least energy to raise its temperature by 1 °C?',
       r'銅煎鍋 \quad 1', r'The copper frying pan \quad 1', '1'),
     P(2, 2, r'求使磚頭的溫度上升 10 °C 所需的能量。', r'Find the energy needed to raise the temperature of the brick by 10 °C.',
       r'$Q=1700\times10$ \quad 1M\\$=%s$ J \quad 1A' % sci(CB * 10, 2),
       r'$Q=1700\times10$ \quad 1M\\$=%s$ J \quad 1A' % sci(CB * 10, 2), '1M+1A'),
     P(2, 2, r'三件物體各吸收 7.6 kJ 的能量，求銅煎鍋的溫度上升。假設沒有熱散失。', r'Each object absorbs 7.6 kJ of energy. Find the temperature rise of the copper frying pan. Assume no heat loss.',
       r'$\Delta T=\dfrac{7.6\times10^{3}}{380}$ \quad 1M\\$=%s$ °C \quad 1A' % g(E / CC),
       r'$\Delta T=\dfrac{7.6\times10^{3}}{380}$ \quad 1M\\$=%s$ °C \quad 1A' % g(E / CC), '1M+1A')],
    **ttable([('物體', ['水壺外殼', '磚頭', '銅煎鍋']), ('熱容量 / J °C$^{-1}$', ['600', '1700', '380'])],
             [('object', ['kettle body', 'brick', 'copper pan']), ('heat capacity / J °C$^{-1}$', ['600', '1700', '380'])],
             hw=3.4, cw=2.2)))

# 金屬球 Q–ΔT 線圖
def fig_sphere(L):
    return graph(20, 4, 8, 2, r'$\Delta T$ / °C', r'$Q$ / kJ', [([(0, 0), (20, 7.6)], 'thick')], u=0.9)
Cs = 7.6e3 / 20
Q.append(sq(2,
    r'一名學生量度一個金屬球吸收的能量 $Q$ 及其溫度上升 $\Delta T$，所得結果如下圖。金屬球的質量為 0.50 kg。假設沒有熱散失。',
    r'A student measures the energy $Q$ absorbed by a metal sphere and its temperature rise $\Delta T$. The results are shown in the graph. The mass of the sphere is 0.50 kg. Assume no heat loss.',
    [P(2, 2, r'由線圖求金屬球的熱容量。', r'Use the graph to find the heat capacity of the sphere.',
       r'斜率 $=\dfrac{7.6\times10^{3}}{20}$ \quad 1M\\$C=%s$ J °C$^{-1}$ \quad 1A' % g(Cs),
       r'Slope $=\dfrac{7.6\times10^{3}}{20}$ \quad 1M\\$C=%s$ J °C$^{-1}$ \quad 1A' % g(Cs), '1M+1A'),
     P(2, 2, r'求該金屬的比熱容量。', r'Find the specific heat capacity of the metal.',
       r'$c=\dfrac{C}{m}=\dfrac{%s}{0.50}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % (g(Cs), g(Cs / 0.5)),
       r'$c=\dfrac{C}{m}=\dfrac{%s}{0.50}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % (g(Cs), g(Cs / 0.5)), '1M+1A'),
     P(1, 2, r'若改用一個由同一種金屬造成、質量為 1.0 kg 的球，所得的線與原來的線有何不同？', r'If a sphere of the same metal with mass 1.0 kg is used instead, how would its line differ from the original one?',
       r'線仍是穿過原點的直線，但斜率是原來的 2 倍（較陡）。 \quad 1', r'It is still a straight line through the origin, but its slope is doubled (steeper). \quad 1', '1')],
    fig=fig_sphere('zh')))

j1, j2, tt1, tt2 = 12.40, 21.04, 21.5, 37.5
Eb = (j2 - j1) * 1e3
Cb = Eb / (tt2 - tt1)
Q.append(sq(2,
    r'一名學生用電熱器加熱一塊金屬塊。下圖顯示開始及完結時焦耳計的讀數及金屬塊的溫度。',
    r'A student heats a metal block with a heater. The figure shows the joulemeter readings and the temperatures of the block at the start and at the end.',
    [P(1, 1, r'求電熱器供給的能量。', r'Find the energy supplied by the heater.',
       r'$E=21.04-12.40=%s$ kJ $=%s$ J \quad 1A' % ('%.2f' % (j2 - j1), g(Eb)),
       r'$E=21.04-12.40=%s$ kJ $=%s$ J \quad 1A' % ('%.2f' % (j2 - j1), g(Eb)), '1A'),
     P(2, 2, r'假設沒有熱散失，求金屬塊的熱容量。', r'Assuming no heat loss, find the heat capacity of the block.',
       r'$C=\dfrac{%s}{37.5-21.5}$ \quad 1M\\$=%s$ J °C$^{-1}$ \quad 1A' % (g(Eb), g(Cb)),
       r'$C=\dfrac{%s}{37.5-21.5}$ \quad 1M\\$=%s$ J °C$^{-1}$ \quad 1A' % (g(Eb), g(Cb)), '1M+1A'),
     P(2, 3, r'實際上金屬塊有熱散失到四周。(b) 的答案比真實的熱容量偏大還是偏小？解釋你的答案。', r'In fact the block loses heat to the surroundings. Is the answer to (b) larger or smaller than the true heat capacity? Explain.',
       r'偏大。 \quad 1\\供給的能量有部分散失，金屬塊實際吸收的能量少於 $E$，計算時卻用了 $E$。 \quad 1',
       r'Larger. \quad 1\\Part of the energy supplied is lost, so the block actually absorbs less than $E$, but $E$ is used in the calculation. \quad 1', '1+1')],
    fig_zh=fig_joule_block('zh', '12.40', '21.04', tt1, tt2), fig_en=fig_joule_block('en', '12.40', '21.04', tt1, tt2)))

V, rho, c = 6.0, 1.05, 3800
m = V * rho
Cc = m * c
E = 1.2e6
Q.append(sq(2,
    r'一部汽車的冷卻系統內有 6.0 L 的冷卻液。冷卻液的密度為 1.05 kg L$^{-1}$，比熱容量為 3800 J kg$^{-1}$ °C$^{-1}$。',
    r'The cooling system of a car contains 6.0 L of coolant. The density of the coolant is 1.05 kg L$^{-1}$ and its specific heat capacity is 3800 J kg$^{-1}$ °C$^{-1}$.',
    [P(2, 2, r'求冷卻液的熱容量。', r'Find the heat capacity of the coolant.',
       r'$m=6.0\times1.05=%s$ kg \quad 1M\\$C=mc=%s\times3800=%s$ J °C$^{-1}$ \quad 1A' % (g(m), g(m), sci(Cc)),
       r'$m=6.0\times1.05=%s$ kg \quad 1M\\$C=mc=%s\times3800=%s$ J °C$^{-1}$ \quad 1A' % (g(m), g(m), sci(Cc)), '1M+1A'),
     P(2, 2, r'冷卻液從引擎吸收了 1.2 MJ 的能量。求冷卻液的溫度上升。假設沒有熱散失。', r'The coolant absorbs 1.2 MJ of energy from the engine. Find the temperature rise of the coolant. Assume no heat loss.',
       r'$\Delta T=\dfrac{1.2\times10^{6}}{%s}$ \quad 1M\\$=%s$ °C \quad 1A' % (sci(Cc), sf(E / Cc, 3)),
       r'$\Delta T=\dfrac{1.2\times10^{6}}{%s}$ \quad 1M\\$=%s$ °C \quad 1A' % (sci(Cc), sf(E / Cc, 3)), '1M+1A')]))

Es = [0, 1.5, 3.0, 4.5]
ts = [20.0, 23.0, 26.0, 29.0]
C6 = 1.5e3 / 3.0
Q.append(sq(2,
    r'一名學生加熱一件物體，記錄所供給的總能量及物體的溫度如下。假設沒有熱散失。',
    r'A student heats an object and records the total energy supplied and the temperature of the object as follows. Assume no heat loss.',
    [P(1, 1, r'每供給 1 kJ 的能量，物體的溫度上升多少？', r'By how much does the temperature of the object rise for every 1 kJ of energy supplied?',
       r'$\dfrac{3.0}{1.5}=2.0$ °C \quad 1A', r'$\dfrac{3.0}{1.5}=2.0$ °C \quad 1A', '1A'),
     P(2, 2, r'求物體的熱容量，答案以 J K$^{-1}$ 表示。', r'Find the heat capacity of the object in J K$^{-1}$.',
       r'$C=\dfrac{1.5\times10^{3}}{3.0}$ \quad 1M\\$=%s$ J K$^{-1}$ \quad 1A' % g(C6),
       r'$C=\dfrac{1.5\times10^{3}}{3.0}$ \quad 1M\\$=%s$ J K$^{-1}$ \quad 1A' % g(C6), '1M+1A'),
     P(2, 2, r'預測共供給 7.5 kJ 時物體的溫度。', r'Predict the temperature of the object when a total of 7.5 kJ has been supplied.',
       r'$\Delta T=\dfrac{7500}{%s}=%s$ °C \quad 1M\\$\theta=20.0+%s=%s$ °C \quad 1A' % (g(C6), g(7500 / C6), g(7500 / C6), '%.1f' % (20 + 7500 / C6)),
       r'$\Delta T=\dfrac{7500}{%s}=%s$ °C \quad 1M\\$\theta=20.0+%s=%s$ °C \quad 1A' % (g(C6), g(7500 / C6), g(7500 / C6), '%.1f' % (20 + 7500 / C6)), '1M+1A')],
    **ttable([('總能量 / kJ', [g(x) if x == 0 else '%.1f' % x for x in Es]), ('溫度 / °C', ['%.1f' % x for x in ts])],
             [('total energy / kJ', [g(x) if x == 0 else '%.1f' % x for x in Es]), ('temperature / °C', ['%.1f' % x for x in ts])],
             hw=3.0, cw=1.4)))

Cp1, Cm1 = 40, 360
Q.append(sq(2,
    r'一個紙杯的熱容量為 40 J °C$^{-1}$，一個陶瓷杯的熱容量為 360 J °C$^{-1}$。兩個杯的初溫都是 20 °C。',
    r'A paper cup has a heat capacity of 40 J °C$^{-1}$ and a ceramic mug has a heat capacity of 360 J °C$^{-1}$. Both are initially at 20 °C.',
    [P(2, 3, r'分別求使兩個杯的溫度升至 70 °C 所需的能量。', r'Find the energy needed to raise the temperature of each cup to 70 °C.',
       r'紙杯：$40\times50=%d$ J \quad 1A\\陶瓷杯：$360\times50=%s$ J \quad 1A' % (Cp1 * 50, sci(Cm1 * 50)),
       r'Paper cup: $40\times50=%d$ J \quad 1A\\Ceramic mug: $360\times50=%s$ J \quad 1A' % (Cp1 * 50, sci(Cm1 * 50)), '1A+1A'),
     P(2, 3, r'把相同份量的熱茶分別倒入兩個杯中。解釋為何倒入陶瓷杯的茶，溫度在開始時下降得較多。', r'Equal amounts of hot tea are poured into the two cups. Explain why the tea poured into the ceramic mug drops more in temperature at first.',
       r'陶瓷杯的熱容量較大，升溫至與茶相同溫度需要吸收較多能量。 \quad 1\\這些能量來自茶，故茶放出較多能量，溫度下降較多。 \quad 1',
       r'The ceramic mug has a larger heat capacity, so it needs to absorb more energy to warm up to the temperature of the tea. \quad 1\\This energy comes from the tea, so the tea loses more energy and its temperature drops more. \quad 1', '1+1')]))

E8, mo, co, t1, t2 = 1.62e5, 0.50, 2000, 25, 145
Eo = mo * co * (t2 - t1)
Cpan = (E8 - Eo) / (t2 - t1)
chk(Cpan, 350)
E8b = (Cpan / 2 + mo * co) * (t2 - t1)
Q.append(sq(3,
    r'一個鐵鑊盛有 0.50 kg 的食油，兩者初溫都是 25 °C。供給 $1.62\times10^{5}$ J 的能量後，鐵鑊和食油的溫度一同升至 145 °C。食油的比熱容量為 2000 J kg$^{-1}$ °C$^{-1}$。假設沒有熱散失。',
    r'An iron wok contains 0.50 kg of cooking oil, both initially at 25 °C. After $1.62\times10^{5}$ J of energy is supplied, the temperature of the wok and the oil rises together to 145 °C. The specific heat capacity of the oil is 2000 J kg$^{-1}$ °C$^{-1}$. Assume no heat loss.',
    [P(2, 2, r'求食油吸收的能量。', r'Find the energy absorbed by the oil.',
       r'$Q=0.50\times2000\times(145-25)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Eo),
       r'$Q=0.50\times2000\times(145-25)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Eo), '1M+1A'),
     P(2, 2, r'求鐵鑊的熱容量。', r'Find the heat capacity of the wok.',
       r'鑊吸收 $1.62\times10^{5}-%s=%s$ J \quad 1M\\$C=\dfrac{%s}{120}=%s$ J °C$^{-1}$ \quad 1A' % (sci(Eo), sci(E8 - Eo), sci(E8 - Eo), g(Cpan)),
       r'The wok absorbs $1.62\times10^{5}-%s=%s$ J \quad 1M\\$C=\dfrac{%s}{120}=%s$ J °C$^{-1}$ \quad 1A' % (sci(Eo), sci(E8 - Eo), sci(E8 - Eo), g(Cpan)), '1M+1A'),
     P(2, 2, r'若改用一個熱容量只有原來一半的鑊，以相同份量的食油重複，所需的能量是多少？', r'If a wok with only half the heat capacity is used with the same amount of oil, how much energy is needed?',
       r'$Q=(%s+%s)\times120$ \quad 1M\\$=%s$ J \quad 1A' % (g(Cpan / 2), g(mo * co), sci(E8b)),
       r'$Q=(%s+%s)\times120$ \quad 1M\\$=%s$ J \quad 1A' % (g(Cpan / 2), g(mo * co), sci(E8b)), '1M+1A')]))

# θ–Q 線圖：P 由 20 °C、Q 由 30 °C 開始
def fig_thQ(L):
    lab = {'zh': ('物體 P', '物體 Q'), 'en': ('object P', 'object Q')}[L]
    return graph(12, 2, 60, 10, r'$Q$ / kJ', r'$\theta$ / °C',
                 [([(0, 20), (12, 60)], 'thick'), ([(0, 30), (12, 50)], 'thick,dashed')], u=0.9,
                 labels=[(12, 60, lab[0], 'right'), (12, 50, lab[1], 'right')])
CP9 = 12e3 / 40
CQ9 = 12e3 / 20
Ex = (30 - 20) / (1 / CP9 - 1 / CQ9)
thx = 20 + Ex / CP9
chk(Ex, 6000); chk(thx, 40)
Q.append(sq(3,
    r'兩件物體 P 和 Q 分別被加熱。下圖顯示它們的溫度 $\theta$ 與所吸收的能量 $Q$ 的關係。假設沒有熱散失。',
    r'Two objects P and Q are heated separately. The graph shows their temperatures $\theta$ against the energy $Q$ absorbed. Assume no heat loss.',
    [P(2, 2, r'哪件物體的熱容量較大？解釋你的答案。', r'Which object has the larger heat capacity? Explain.',
       r'物體 Q。 \quad 1\\吸收相同能量時，Q 的溫度上升較少（線較平）。 \quad 1',
       r'Object Q. \quad 1\\For the same energy absorbed, Q has a smaller temperature rise (its line is less steep). \quad 1', '1+1'),
     P(2, 3, r'分別求 P 和 Q 的熱容量。', r'Find the heat capacities of P and Q.',
       r'$C_P=\dfrac{12\times10^{3}}{60-20}=%s$ J °C$^{-1}$ \quad 1A\\$C_Q=\dfrac{12\times10^{3}}{50-30}=%s$ J °C$^{-1}$ \quad 1A' % (g(CP9), g(CQ9)),
       r'$C_P=\dfrac{12\times10^{3}}{60-20}=%s$ J °C$^{-1}$ \quad 1A\\$C_Q=\dfrac{12\times10^{3}}{50-30}=%s$ J °C$^{-1}$ \quad 1A' % (g(CP9), g(CQ9)), '1A+1A'),
     P(2, 3, r'兩件物體各吸收多少能量時溫度相同？該溫度是多少？', r'When each object has absorbed how much energy will their temperatures be equal? What is that temperature?',
       r'$20+\dfrac{Q}{300}=30+\dfrac{Q}{600}$ \quad 1M\\$Q=%s$ J（%s kJ），$\theta=%s$ °C \quad 1A' % (g(Ex), g(Ex / 1e3), g(thx)),
       r'$20+\dfrac{Q}{300}=30+\dfrac{Q}{600}$ \quad 1M\\$Q=%s$ J (%s kJ), $\theta=%s$ °C \quad 1A' % (g(Ex), g(Ex / 1e3), g(thx)), '1M+1A')],
    fig_zh=fig_thQ('zh'), fig_en=fig_thQ('en')))

Ct, Cf = 900, 9
Q.append(sq(3,
    r'一個鋼製焗盤（熱容量 900 J °C$^{-1}$）和一張鋁箔（熱容量 9 J °C$^{-1}$）同時從 200 °C 的焗爐取出，在空氣中冷卻至 40 °C。',
    r'A steel baking tray (heat capacity 900 J °C$^{-1}$) and a sheet of aluminium foil (heat capacity 9 J °C$^{-1}$) are taken out of an oven at 200 °C at the same time and cool in air to 40 °C.',
    [P(2, 3, r'分別求焗盤和鋁箔在冷卻時放出的能量。', r'Find the energy released by the tray and by the foil as they cool.',
       r'焗盤：$900\times160=%s$ J \quad 1A\\鋁箔：$9\times160=%s$ J \quad 1A' % (sci(Ct * 160), g(Cf * 160)),
       r'Tray: $900\times160=%s$ J \quad 1A\\Foil: $9\times160=%s$ J \quad 1A' % (sci(Ct * 160), g(Cf * 160)), '1A+1A'),
     P(2, 3, r'剛取出時，用手觸摸鋁箔不太會灼傷，但觸摸焗盤會嚴重灼傷。用熱容量解釋。', r'Just after being taken out, touching the foil hardly burns the hand, but touching the tray causes a serious burn. Explain in terms of heat capacity.',
       r'鋁箔熱容量很小，把少量能量傳給手後溫度便急降，手吸收的能量很少。 \quad 1\\焗盤熱容量大，放出大量能量後溫度仍然很高，可持續把大量能量傳給手。 \quad 1',
       r'The foil has a very small heat capacity; after giving a little energy to the hand its temperature drops sharply, so the hand absorbs little energy. \quad 1\\The tray has a large heat capacity; it stays hot even after releasing much energy, so it keeps transferring a large amount of energy to the hand. \quad 1', '1+1')]))

# ---- S ----
Q.append(s(1, 2, 3,
    r'一塊磚頭的熱容量為 1.7 kJ °C$^{-1}$。它的溫度上升了 8.0 °C，求它吸收的能量。',
    r'A brick has a heat capacity of 1.7 kJ °C$^{-1}$. Its temperature rises by 8.0 °C. Find the energy it absorbs.',
    r'$Q=C\Delta T=(1.7\times10^{3})(8.0)$ \quad 1M\\$=%s$ J \quad 1A' % sci(1700 * 8.0),
    r'$Q=C\Delta T=(1.7\times10^{3})(8.0)$ \quad 1M\\$=%s$ J \quad 1A' % sci(1700 * 8.0)))

Q.append(s(1, 2, 3,
    r'一個玻璃杯吸收了 540 J 的能量後，溫度上升了 4.5 °C。求玻璃杯的熱容量。',
    r'A glass absorbs 540 J of energy and its temperature rises by 4.5 °C. Find the heat capacity of the glass.',
    r'$C=\dfrac{Q}{\Delta T}=\dfrac{540}{4.5}$ \quad 1M\\$=%s$ J °C$^{-1}$ \quad 1A' % g(540 / 4.5),
    r'$C=\dfrac{Q}{\Delta T}=\dfrac{540}{4.5}$ \quad 1M\\$=%s$ J °C$^{-1}$ \quad 1A' % g(540 / 4.5)))

Q.append(s(1, 2, 3,
    r'一個釣魚用的鉛墜質量為 250 g，鉛的比熱容量為 130 J kg$^{-1}$ °C$^{-1}$。求鉛墜的熱容量。',
    r'A lead fishing sinker has a mass of 250 g. The specific heat capacity of lead is 130 J kg$^{-1}$ °C$^{-1}$. Find the heat capacity of the sinker.',
    r'$m=0.250$ kg \quad 1M\\$C=mc=0.250\times130=%s$ J °C$^{-1}$ \quad 1A' % g(0.25 * 130),
    r'$m=0.250$ kg \quad 1M\\$C=mc=0.250\times130=%s$ J °C$^{-1}$ \quad 1A' % g(0.25 * 130)))

Cf = 45 * CW
Q.append(s(2, 3, 4,
    r'一個魚缸盛有 45 L 的水（1 L 水的質量 = 1 kg）。求 (a) 水的熱容量；(b) 使水溫上升 2.0 °C 所需的能量。' + WATER,
    r'A fish tank contains 45 L of water (mass of 1 L of water $=1$ kg). Find (a) the heat capacity of the water; (b) the energy needed to raise the water temperature by 2.0 °C. ' + WATER_E,
    r'(a) $C=45\times4200$ \quad 1M\\$=%s$ J °C$^{-1}$ \quad 1A\\(b) $Q=%s\times2.0=%s$ J \quad 1A' % (sci(Cf), sci(Cf), sci(Cf * 2)),
    r'(a) $C=45\times4200$ \quad 1M\\$=%s$ J °C$^{-1}$ \quad 1A\\(b) $Q=%s\times2.0=%s$ J \quad 1A' % (sci(Cf), sci(Cf), sci(Cf * 2))))

Q.append(s(2, 2, 3,
    r'一件熱容量為 850 J K$^{-1}$ 的物體初溫為 18 °C。它吸收了 25.5 kJ 的能量，求它的末溫。假設沒有熱散失。',
    r'An object of heat capacity 850 J K$^{-1}$ is initially at 18 °C. It absorbs 25.5 kJ of energy. Find its final temperature. Assume no heat loss.',
    r'$\Delta T=\dfrac{25.5\times10^{3}}{850}=%s$ K（即 %s °C） \quad 1M\\末溫 $=18+%s=%s$ °C \quad 1A' % (g(25500 / 850), g(25500 / 850), g(25500 / 850), g(18 + 25500 / 850)),
    r'$\Delta T=\dfrac{25.5\times10^{3}}{850}=%s$ K (i.e. %s °C) \quad 1M\\Final temperature $=18+%s=%s$ °C \quad 1A' % (g(25500 / 850), g(25500 / 850), g(25500 / 850), g(18 + 25500 / 850))))

Q.append(s(2, 2, 3,
    r'一個電水壺外殼的熱容量為 480 J K$^{-1}$。關掉電源後，外殼的溫度由 369 K 下降至 299 K。求外殼放出的能量。',
    r'The body of an electric kettle has a heat capacity of 480 J K$^{-1}$. After it is switched off, the temperature of the body falls from 369 K to 299 K. Find the energy released by the body.',
    r'$\Delta T=369-299=70$ K \quad 1M\\$Q=480\times70=%s$ J \quad 1A' % sci(480 * 70),
    r'$\Delta T=369-299=70$ K \quad 1M\\$Q=480\times70=%s$ J \quad 1A' % sci(480 * 70)))

C7 = 6.0e3 / (27 - 15)
E7 = C7 * (60 - 27)
Q.append(s(3, 3, 4,
    r'一件物體初溫為 15 °C。供給 6.0 kJ 的能量後，溫度升至 27 °C。還需要再供給多少能量，才可使它的溫度升至 60 °C？假設沒有熱散失。',
    r'An object is initially at 15 °C. After 6.0 kJ of energy is supplied, its temperature rises to 27 °C. How much more energy is needed to raise its temperature to 60 °C? Assume no heat loss.',
    r'$C=\dfrac{6.0\times10^{3}}{27-15}=%s$ J °C$^{-1}$ \quad 1M\\$Q=%s\times(60-27)$ \quad 1M\\$=%s$ J \quad 1A' % (g(C7), g(C7), sci(E7)),
    r'$C=\dfrac{6.0\times10^{3}}{27-15}=%s$ J °C$^{-1}$ \quad 1M\\$Q=%s\times(60-27)$ \quad 1M\\$=%s$ J \quad 1A' % (g(C7), g(C7), sci(E7))))

# =====================================================================
# 課題 shc：比熱容量  (MC 33, SQ 20, S 13)
# =====================================================================
T = 'shc'

# ---- MC 易 ----
m, c, t1, t2 = 0.40, 1970, 20, 45
E = m * c * (t2 - t1)
Q.append(mc(1,
    r'把 0.40 kg 的橄欖油由 20 °C 加熱至 45 °C。橄欖油的比熱容量為 1970 J kg$^{-1}$ °C$^{-1}$。橄欖油吸收了多少能量？',
    r'0.40 kg of olive oil is heated from 20 °C to 45 °C. The specific heat capacity of olive oil is 1970 J kg$^{-1}$ °C$^{-1}$. How much energy does the oil absorb?',
    J(E), [J(m * c * t2), J(m * c * t1), J(400 * c * 25)],
    r'$Q=mc\Delta T=0.40\times1970\times(45-20)=%s$ J。@1：用末溫 45 °C 代替溫度變化；@2：用初溫 20 °C 代替溫度變化；@3：沒有把質量換成 kg（代入 400）。' % sci(E),
    r'$Q=mc\Delta T=0.40\times1970\times(45-20)=%s$ J. @1: the final temperature 45 °C used instead of the change; @2: the initial temperature 20 °C used instead of the change; @3: mass not converted to kg (400 used).' % sci(E)))

Q.append(mc(1,
    r'1 J g$^{-1}$ °C$^{-1}$ 等於',
    r'1 J g$^{-1}$ °C$^{-1}$ is equal to',
    '1000 J kg$^{-1}$ °C$^{-1}$', ['0.001 J kg$^{-1}$ °C$^{-1}$', '1 J kg$^{-1}$ °C$^{-1}$', '$1\\times10^{6}$ J kg$^{-1}$ °C$^{-1}$'],
    r'1 kg = 1000 g。每 g 需要 1 J，每 kg 便需要 1000 J，故 1 J g$^{-1}$ °C$^{-1}$ = 1000 J kg$^{-1}$ °C$^{-1}$。@1：換算方向相反；@2：以為不用換算；@3：多乘了 1000。',
    r'1 kg = 1000 g. If each gram needs 1 J, each kilogram needs 1000 J, so 1 J g$^{-1}$ °C$^{-1}$ = 1000 J kg$^{-1}$ °C$^{-1}$. @1: conversion in the wrong direction; @2: assumes no conversion is needed; @3: multiplied by an extra factor of 1000.'))

E, m, dT = 2.34e3, 0.120, 5.0
c = E / (m * dT)
chk(c, 3900)
Q.append(mc(1,
    r'2.34 kJ 的能量使 120 g 的牛奶溫度上升 5.0 °C。假設沒有熱散失，牛奶的比熱容量是多少？',
    r'2.34 kJ of energy raises the temperature of 120 g of milk by 5.0 °C. Assuming no heat loss, what is the specific heat capacity of milk?',
    '%s ' % g(c) + CU, ['3.9 ' + CU, '$%s$ ' % sci(E / m) + CU, '%s ' % g(E * m * dT) + CU],
    r'$c=\dfrac{Q}{m\Delta T}=\dfrac{2340}{0.120\times5.0}=3900$ J kg$^{-1}$ °C$^{-1}$。@1：沒有把 kJ 換成 J（或沒有把 g 換成 kg）；@2：漏了 $\Delta T$；@3：把三個數相乘。',
    r'$c=\dfrac{Q}{m\Delta T}=\dfrac{2340}{0.120\times5.0}=3900$ J kg$^{-1}$ °C$^{-1}$. @1: kJ not converted to J (or g not converted to kg); @2: $\Delta T$ omitted; @3: the three numbers are multiplied.'))

Q.append(mc(1,
    r'一杯水的溫度上升了 15 °C。以開爾文表示，溫度上升了多少？',
    r'The temperature of a cup of water rises by 15 °C. What is this rise in kelvins?',
    '15 K', ['288 K', '258 K', '0.055 K'],
    r'溫度「變化」在兩個溫標中數值相同：上升 15 °C 即上升 15 K。@1：誤加 273；@2：誤減 273（$273-15$）；@3：把 15 除以 273。',
    r'A temperature change has the same value on both scales: a rise of 15 °C is a rise of 15 K. @1: 273 wrongly added; @2: $273-15$ wrongly taken; @3: 15 divided by 273.'))

E, m, c = 48e3, 2.0, 800
dT = E / (m * c)
Q.append(mc(1,
    r'2.0 kg 的沙吸收了 48 kJ 的能量。沙的比熱容量為 800 J kg$^{-1}$ °C$^{-1}$。假設沒有熱散失，沙的溫度上升多少？',
    r'2.0 kg of sand absorbs 48 kJ of energy. The specific heat capacity of sand is 800 J kg$^{-1}$ °C$^{-1}$. Assuming no heat loss, what is the temperature rise of the sand?',
    '%s °C' % g(dT), ['0.030 °C', '%s °C' % g(E / c), '%s °C' % g(E / (2 * m * c))],
    r'$\Delta T=\dfrac{Q}{mc}=\dfrac{48\times10^{3}}{2.0\times800}=30$ °C。@1：沒有把 kJ 換成 J；@2：漏了質量；@3：多除了一次 2.0。',
    r'$\Delta T=\dfrac{Q}{mc}=\dfrac{48\times10^{3}}{2.0\times800}=30$ °C. @1: kJ not converted to J; @2: mass omitted; @3: divided by 2.0 twice.'))

E, dT = 63e3, 15
m = E / (CW * dT)
Q.append(mc(1,
    r'63 kJ 的能量使一些水的溫度上升 15 °C。假設沒有熱散失，水的質量是多少？' + WATER,
    r'63 kJ of energy raises the temperature of some water by 15 °C. Assuming no heat loss, what is the mass of the water? ' + WATER_E,
    '%s kg' % sf(m, 2), ['$1.0\\times10^{-3}$ kg', '%s kg' % g(E / CW), '%s kg' % sf(E / (CW * (dT + 273)), 2)],
    r'$m=\dfrac{Q}{c\Delta T}=\dfrac{63\times10^{3}}{4200\times15}=1.0$ kg。@1：沒有把 kJ 換成 J；@2：漏了 $\Delta T$；@3：把溫度變化誤加 273 換成 288 K。',
    r'$m=\dfrac{Q}{c\Delta T}=\dfrac{63\times10^{3}}{4200\times15}=1.0$ kg. @1: kJ not converted to J; @2: $\Delta T$ omitted; @3: the temperature change wrongly converted to 288 K by adding 273.'))

m, E, t1 = 1.0, 126e3, 18
dT = E / (m * CW)
Q.append(mc(1,
    r'1.0 kg、18 °C 的水吸收了 126 kJ 的能量。假設沒有熱散失，水的末溫是多少？' + WATER,
    r'1.0 kg of water at 18 °C absorbs 126 kJ of energy. Assuming no heat loss, what is the final temperature of the water? ' + WATER_E,
    '%s °C' % g(t1 + dT), ['%s °C' % g(dT), '%s °C' % g(dT - t1), '%s °C' % g(t1 + 126 / CW)],
    r'$\Delta T=\dfrac{126\times10^{3}}{1.0\times4200}=30$ °C，末溫 $=18+30=48$ °C。@1：把溫度變化當作末溫；@2：把初溫減去；@3：沒有把 kJ 換成 J（$\Delta T=0.03$ °C）。',
    r'$\Delta T=\dfrac{126\times10^{3}}{1.0\times4200}=30$ °C, final temperature $=18+30=48$ °C. @1: the temperature change taken as the final temperature; @2: the initial temperature subtracted; @3: kJ not converted to J ($\Delta T=0.03$ °C).'))

Q.append(mc(1,
    r'某物質的比熱容量為 900 J kg$^{-1}$ °C$^{-1}$。這表示',
    r'The specific heat capacity of a substance is 900 J kg$^{-1}$ °C$^{-1}$. This means that',
    ('要使 1 kg 該物質的溫度上升 1 °C，需要 900 J 的能量。', '900 J of energy is needed to raise the temperature of 1 kg of the substance by 1 °C.'),
    [('要使任何質量的該物質溫度上升 1 °C，都需要 900 J 的能量。', '900 J of energy is needed to raise the temperature of any mass of the substance by 1 °C.'),
     ('1 kg 該物質在 1 °C 時含有 900 J 的能量。', '1 kg of the substance contains 900 J of energy at 1 °C.'),
     ('900 J 的能量可使該物質的溫度上升 1 °C 每秒。', '900 J of energy raises the temperature of the substance by 1 °C every second.')],
    r'比熱容量是使 1 kg 物質溫度上升 1 °C 所需的能量。@1 漏了「1 kg」，那是熱容量的概念且與質量有關；@2 混淆了能量的轉移與物體所含的能量；@3 把比熱容量與時間扯上關係。',
    r'Specific heat capacity is the energy needed to raise the temperature of 1 kg of a substance by 1 °C. @1 drops the "1 kg" (that would be heat capacity, which depends on mass); @2 confuses energy transferred with energy contained; @3 wrongly involves time.'))

m, c, dT = 5.0, 880, 10
E = m * c * dT
Q.append(mc(1,
    r'5.0 kg 的混凝土（比熱容量 = 880 J kg$^{-1}$ °C$^{-1}$）的溫度上升了 10 K。它吸收了多少能量？',
    r'The temperature of 5.0 kg of concrete (specific heat capacity $=880$ J kg$^{-1}$ °C$^{-1}$) rises by 10 K. How much energy does it absorb?',
    '%s kJ' % g(E / 1e3), ['$%s$ kJ' % sci(E, 2), '%s kJ' % sf(m * c * 283 / 1e3, 3), '0.044 kJ'],
    r'$Q=5.0\times880\times10=44\,000$ J $=44$ kJ（1 K 的變化 = 1 °C 的變化）。@1：數值以 J 計卻寫成 kJ；@2：把 10 K 誤當作 $10+273=283$；@3：把 J 換成 kJ 時除以 $10^{6}$。',
    r'$Q=5.0\times880\times10=44\,000$ J $=44$ kJ (a change of 1 K equals a change of 1 °C). @1: the value in J written as kJ; @2: 10 K wrongly taken as $10+273=283$; @3: divided by $10^{6}$ when converting J to kJ.'))

Q.append(mc(1,
    r'要使 1 L 的水溫度上升 1 K，需要多少能量？（1 L 水的質量 = 1 kg；水的比熱容量 = 4200 J kg$^{-1}$ °C$^{-1}$）',
    r'How much energy is needed to raise the temperature of 1 L of water by 1 K? (Mass of 1 L of water $=1$ kg; specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$)',
    '4200 J', ['4.2 J', '$1.15\\times10^{6}$ J', '$4.2\\times10^{6}$ J'],
    r'$Q=1\times4200\times1=4200$ J（1 K 的溫度變化 = 1 °C）。@1：把 1 L 當作 1 g；@2：把 1 K 誤當作 274 °C 的變化（$4200\times274$）；@3：把 1 L 當作 1000 kg。',
    r'$Q=1\times4200\times1=4200$ J (a change of 1 K equals 1 °C). @1: 1 L taken as 1 g; @2: 1 K wrongly treated as a change of 274 °C ($4200\times274$); @3: 1 L taken as 1000 kg.'))

# ---- MC 中 ----
V, rho, c, t1, t2 = 250, 0.79, 2400, 20, 35
m = V * rho / 1000
E = m * c * (t2 - t1)
Q.append(mc(2,
    r'把 250 cm$^{3}$ 的酒精由 20 °C 加熱至 35 °C。酒精的密度為 0.79 g cm$^{-3}$，比熱容量為 2400 J kg$^{-1}$ °C$^{-1}$。酒精吸收了多少能量？',
    r'250 cm$^{3}$ of alcohol is heated from 20 °C to 35 °C. The density of alcohol is 0.79 g cm$^{-3}$ and its specific heat capacity is 2400 J kg$^{-1}$ °C$^{-1}$. How much energy does the alcohol absorb?',
    J(E), [J(0.25 * c * 15), J(m * 1000 * c * 15), J(m * c * t2)],
    r'$m=250\times0.79=197.5$ g $=0.1975$ kg；$Q=0.1975\times2400\times15=%s$ J。@1：把 250 cm$^3$ 當作 0.25 kg（漏了密度）；@2：質量沒有換成 kg；@3：用末溫 35 °C 代替溫度變化。' % sci(E),
    r'$m=250\times0.79=197.5$ g $=0.1975$ kg; $Q=0.1975\times2400\times15=%s$ J. @1: 250 cm$^3$ taken as 0.25 kg (density ignored); @2: mass not converted to kg; @3: the final temperature 35 °C used instead of the change.' % sci(E)))

objs = [('P', 2.0, 450, '鐵', 'iron'), ('Q', 0.50, 4200, '水', 'water'), ('R', 1.2, 900, '鋁', 'aluminium'), ('S', 3.0, 670, '玻璃', 'glass')]
prod = [m * c for _, m, c, _, _ in objs]
best = 'PQRS'[prod.index(max(prod))]
chk('PQRS'.index(best), 1)
Q.append(mcfix(2,
    r'下列四件物體的溫度要上升相同的度數。哪一件需要最多能量？',
    r'The temperatures of the following four objects are to be raised by the same amount. Which one needs the most energy?',
    [('%s 的%s（比熱容量 %d J kg$^{-1}$ °C$^{-1}$）' % (g(m) + ' kg', zn, c), '%s kg of %s (specific heat capacity %d J kg$^{-1}$ °C$^{-1}$)' % (g(m), en, c)) for _, m, c, zn, en in objs],
    'B',
    r'所需能量 $\propto mc$：A $=900$，B $=2100$，C $=1080$，D $=2010$（J °C$^{-1}$）。B 最大。D 的質量最大，但 $mc$ 仍稍小於 B；不能只看質量或只看比熱容量。',
    r'Energy needed $\propto mc$: A $=900$, B $=2100$, C $=1080$, D $=2010$ (J °C$^{-1}$). B is the largest. D has the largest mass, but its $mc$ is still slightly smaller than B; neither mass alone nor specific heat capacity alone decides.'))

Q.append(mc(2,
    r'X 的質量是 Y 的 2 倍，X 的比熱容量是 Y 的 3 倍。X 和 Y 吸收相同的能量，假設沒有熱散失。X 與 Y 的溫度上升之比 $\Delta T_X:\Delta T_Y$ 是多少？',
    r'The mass of X is twice that of Y and the specific heat capacity of X is 3 times that of Y. X and Y absorb the same amount of energy. Assuming no heat loss, what is the ratio of their temperature rises $\Delta T_X:\Delta T_Y$?',
    '1 : 6', ['6 : 1', '2 : 3', '3 : 2'],
    r'$\Delta T=\dfrac{Q}{mc}$：$\Delta T_X:\Delta T_Y=\dfrac{1}{2\times3}:\dfrac{1}{1\times1}=1:6$。@1：比例倒轉（$\Delta T$ 與 $mc$ 成反比）；@2：用了 $m$ 比 $c$；@3：用了 $c$ 比 $m$。',
    r'$\Delta T=\dfrac{Q}{mc}$: $\Delta T_X:\Delta T_Y=\dfrac{1}{2\times3}:\dfrac{1}{1\times1}=1:6$. @1: ratio inverted ($\Delta T$ is inversely proportional to $mc$); @2: ratio of $m$ to $c$ used; @3: ratio of $c$ to $m$ used.'))

E, V = 0.84e6, 200
dT = E / (V * CW)
Q.append(mc(2,
    r'一個按摩浴池盛有 200 L 的水，並吸收了 0.84 MJ 的能量。假設沒有熱散失，水溫上升多少？（1 L 水的質量 = 1 kg）' + WATER,
    r'A spa pool contains 200 L of water and absorbs 0.84 MJ of energy. Assuming no heat loss, what is the rise in water temperature? (Mass of 1 L of water $=1$ kg) ' + WATER_E,
    '%s °C' % sf(dT, 2), ['$1.0\\times10^{-3}$ °C', '%s °C' % g(E / (0.2 * CW)), '%s °C' % sf(E / CW, 3)],
    r'$\Delta T=\dfrac{0.84\times10^{6}}{200\times4200}=1.0$ °C。@1：把 MJ 當作 kJ；@2：把 200 L 當作 0.2 kg；@3：漏了質量。',
    r'$\Delta T=\dfrac{0.84\times10^{6}}{200\times4200}=1.0$ °C. @1: MJ treated as kJ; @2: 200 L taken as 0.2 kg; @3: mass omitted.'))

E, m, t1, t2 = 9.0e3, 0.50, 20, 40
c = E / (m * (t2 - t1))
chk(c, 900)
Q.append(mcfix(2,
    r'一塊 0.50 kg、20 °C 的金屬塊吸收了 9.0 kJ 的能量後，溫度升至 40 °C。假設沒有熱散失。根據下列數據，金屬塊最可能是由哪種金屬造成？',
    r'A 0.50 kg metal block at 20 °C absorbs 9.0 kJ of energy and its temperature rises to 40 °C. Assume no heat loss. From the data below, the block is most likely made of',
    [('鉛（130 ' + CU + '）', 'lead (130 ' + CU + ')'), ('銅（385 ' + CU + '）', 'copper (385 ' + CU + ')'),
     ('鐵（450 ' + CU + '）', 'iron (450 ' + CU + ')'), ('鋁（900 ' + CU + '）', 'aluminium (900 ' + CU + ')')],
    'D',
    r'$c=\dfrac{9.0\times10^{3}}{0.50\times(40-20)}=900$ J kg$^{-1}$ °C$^{-1}$，即鋁。若誤用末溫 40 °C 作 $\Delta T$，會得 450（鐵，C）。',
    r'$c=\dfrac{9.0\times10^{3}}{0.50\times(40-20)}=900$ J kg$^{-1}$ °C$^{-1}$, i.e. aluminium. Using the final temperature 40 °C as $\Delta T$ would wrongly give 450 (iron, C).'))

Q.append(mcs(2,
    r'下列有關比熱容量的敍述，哪些正確？\\(1) 一塊鐵切去一半後，餘下部分的比熱容量減半。\\(2) 比熱容量的數值與所用的單位有關，例如 4200 J kg$^{-1}$ °C$^{-1}$ = 4.2 J g$^{-1}$ °C$^{-1}$。\\(3) 把物體的質量加倍、溫度升幅減半，所需能量不變。',
    r'Which of the following statements about specific heat capacity is/are correct?\\(1) When half of an iron block is cut away, the specific heat capacity of the remaining part is halved.\\(2) The numerical value of specific heat capacity depends on the units used, e.g. 4200 J kg$^{-1}$ °C$^{-1}$ = 4.2 J g$^{-1}$ °C$^{-1}$.\\(3) If the mass of an object is doubled and its temperature rise is halved, the energy needed is unchanged.',
    '23', ['1', '12', '123'],
    r'(1) 錯誤：比熱容量是物料的性質，與質量無關（減半的是熱容量）。(2) 正確：1 kg = 1000 g。(3) 正確：$Q=mc\Delta T$，$2m\times\dfrac{\Delta T}{2}=m\Delta T$。',
    r'(1) Incorrect: specific heat capacity is a property of the material and does not depend on mass (it is the heat capacity that is halved). (2) Correct: 1 kg = 1000 g. (3) Correct: $Q=mc\Delta T$ and $2m\times\dfrac{\Delta T}{2}=m\Delta T$.'))

co, dw = 2100, 6
do = dw * CW / co
Q.append(mc(2,
    r'把相同的能量分別供給質量相同的水和某種油（比熱容量 = 2100 J kg$^{-1}$ °C$^{-1}$）。水的溫度上升 6 °C。假設沒有熱散失，油的溫度上升多少？' + WATER,
    r'The same amount of energy is supplied separately to equal masses of water and an oil (specific heat capacity $=2100$ J kg$^{-1}$ °C$^{-1}$). The temperature of the water rises by 6 °C. Assuming no heat loss, what is the temperature rise of the oil? ' + WATER_E,
    '%s °C' % g(do), ['%s °C' % g(dw * co / CW), '6 °C', '%s °C' % g(do * 2)],
    r'$Q$、$m$ 相同，$\Delta T\propto\dfrac{1}{c}$：$\Delta T_\text{油}=6\times\dfrac{4200}{2100}=12$ °C。@1：比例倒轉；@2：以為升幅相同；@3：多乘了 2。',
    r'With the same $Q$ and $m$, $\Delta T\propto\dfrac{1}{c}$: $\Delta T_\text{oil}=6\times\dfrac{4200}{2100}=12$ °C. @1: ratio inverted; @2: assumes equal rises; @3: an extra factor of 2.'))

m, c, T1, T2 = 600, 0.385, 300, 340
E = m * c * (T2 - T1)
Q.append(mc(2,
    r'銅的比熱容量為 0.385 J g$^{-1}$ K$^{-1}$。把 600 g 的銅由 300 K 加熱至 340 K，需要多少能量？',
    r'The specific heat capacity of copper is 0.385 J g$^{-1}$ K$^{-1}$. How much energy is needed to heat 600 g of copper from 300 K to 340 K?',
    J(E), [J(0.6 * c * 40), J(m * c * T2), J(m * 385 * 40)],
    r'單位已是 J g$^{-1}$ K$^{-1}$，質量用 g：$Q=600\times0.385\times40=%s$ J。@1：把質量換成 kg，但比熱容量沒有換；@2：用末溫 340 K 代替溫度變化；@3：把比熱容量換成 385 J kg$^{-1}$ K$^{-1}$，質量卻仍用 g。' % g(E),
    r'The unit is already J g$^{-1}$ K$^{-1}$, so use mass in g: $Q=600\times0.385\times40=%s$ J. @1: mass converted to kg but the specific heat capacity not converted; @2: the final temperature 340 K used instead of the change; @3: specific heat capacity converted to 385 J kg$^{-1}$ K$^{-1}$ while mass is still in g.' % g(E)))

m, c, E, t2 = 1.5, 450, 54e3, 25
t1 = t2 + E / (m * c)
Q.append(mc(2,
    r'一塊 1.5 kg 的熱鐵（比熱容量 = 450 J kg$^{-1}$ °C$^{-1}$）冷卻至 25 °C，期間放出 54 kJ 的能量。鐵的初溫是多少？',
    r'A 1.5 kg piece of hot iron (specific heat capacity $=450$ J kg$^{-1}$ °C$^{-1}$) cools to 25 °C, releasing 54 kJ of energy. What was the initial temperature of the iron?',
    '%s °C' % g(t1), ['%s °C' % g(t1 - t2), '%s °C' % g(t2 - (t1 - t2)), '%s °C' % sf(t2 + 54 / (m * c), 4)],
    r'$\Delta T=\dfrac{54\times10^{3}}{1.5\times450}=80$ °C；冷卻時溫度下降，初溫 $=25+80=105$ °C。@1：把溫度變化當作初溫；@2：誤把 80 °C 從 25 °C 減去；@3：沒有把 kJ 換成 J。',
    r'$\Delta T=\dfrac{54\times10^{3}}{1.5\times450}=80$ °C; the temperature falls on cooling, so initial temperature $=25+80=105$ °C. @1: the change taken as the initial temperature; @2: 80 °C wrongly subtracted from 25 °C; @3: kJ not converted to J.'))

# Q–m 線圖（ΔT = 10 °C）
def fig_Qm(L):
    return graph(0.5, 0.1, 12, 2, r'$m$ / kg', r'$Q$ / kJ', [([(0, 0), (0.5, 12)], 'thick')], u=1.0)
c20 = 12e3 / (0.5 * 10)
Q.append(mc(2,
    r'一名學生把不同質量 $m$ 的某液體各加熱，使其溫度上升 10 °C，並記錄所需的能量 $Q$，結果如圖。假設沒有熱散失。液體的比熱容量是多少？',
    r'A student heats different masses $m$ of a liquid, each by a temperature rise of 10 °C, and records the energy $Q$ needed. The results are shown in the graph. Assuming no heat loss, what is the specific heat capacity of the liquid?',
    '%s ' % g(c20) + CU, ['2.4 ' + CU, '$%s$ ' % sci(12e3 / 0.5, 2) + CU, '$%s$ ' % sci(0.5 * 10 / 12e3, 3) + CU],
    r'斜率 $=\dfrac{Q}{m}=\dfrac{12\times10^{3}}{0.5}=2.4\times10^{4}$ J kg$^{-1}$ $=c\Delta T$，$c=\dfrac{2.4\times10^{4}}{10}=2400$ J kg$^{-1}$ °C$^{-1}$。@1：沒有把 kJ 換成 J；@2：漏除 $\Delta T$；@3：把式子倒轉。',
    r'Slope $=\dfrac{Q}{m}=\dfrac{12\times10^{3}}{0.5}=2.4\times10^{4}$ J kg$^{-1}$ $=c\Delta T$, so $c=\dfrac{2.4\times10^{4}}{10}=2400$ J kg$^{-1}$ °C$^{-1}$. @1: kJ not converted to J; @2: not divided by $\Delta T$; @3: formula inverted.',
    fig=fig_Qm('zh')))

m, c, t1, t2 = 0.200, 3400, 5, 100
E = m * c * (t2 - t1)
Q.append(mc(2,
    r'把一個 200 g、剛從雪櫃取出（5 °C）的薯仔放入沸水中，直至薯仔的溫度達到 100 °C。薯仔的比熱容量為 3400 J kg$^{-1}$ °C$^{-1}$。薯仔吸收了多少能量？',
    r'A 200 g potato just taken out of a refrigerator (5 °C) is put into boiling water until its temperature reaches 100 °C. The specific heat capacity of the potato is 3400 J kg$^{-1}$ °C$^{-1}$. How much energy does the potato absorb?',
    J(E), [J(m * c * t2), J(m * c * (t2 + t1)), J(200 * c * 95)],
    r'$Q=0.200\times3400\times(100-5)=%s$ J。@1：用 100 °C 作溫度變化；@2：把兩個溫度相加；@3：沒有把 g 換成 kg。' % sci(E),
    r'$Q=0.200\times3400\times(100-5)=%s$ J. @1: 100 °C used as the change; @2: the two temperatures added; @3: g not converted to kg.' % sci(E)))

E, c, dT = 1.2e6, 900, 25
m = E / (c * dT)
Q.append(mc(2,
    r'一塊鋁板（比熱容量 = 900 J kg$^{-1}$ °C$^{-1}$）吸收了 1.2 MJ 的能量後，溫度上升了 25 °C。假設沒有熱散失，鋁板的質量是多少？',
    r'An aluminium plate (specific heat capacity $=900$ J kg$^{-1}$ °C$^{-1}$) absorbs 1.2 MJ of energy and its temperature rises by 25 °C. Assuming no heat loss, what is the mass of the plate?',
    '%s kg' % sf(m, 3), ['%s kg' % sf(1.2e3 / (c * dT), 3), '$%s$ kg' % sci(E / c), '$%s$ kg' % sci(m * 1000)],
    r'$m=\dfrac{Q}{c\Delta T}=\dfrac{1.2\times10^{6}}{900\times25}=%s$ kg。@1：把 MJ 當作 kJ；@2：漏了 $\Delta T$；@3：多乘了 1000（把 g 的數值當作 kg）。' % sf(m, 3),
    r'$m=\dfrac{Q}{c\Delta T}=\dfrac{1.2\times10^{6}}{900\times25}=%s$ kg. @1: MJ treated as kJ; @2: $\Delta T$ omitted; @3: multiplied by an extra 1000 (the value in g taken as kg).' % sf(m, 3)))

cands = [(4.2, 1000), (2.0, 2000), (9.0, 450), (0.5, 8000)]
Cs = [a * b for a, b in cands]
chk(Cs.index(4200), 0)
Q.append(mc(2,
    r'下列哪一件物體的熱容量與 1.0 kg 的水相同？' + WATER,
    r'Which of the following objects has the same heat capacity as 1.0 kg of water? ' + WATER_E,
    ('4.2 kg、比熱容量為 1000 ' + CU + ' 的物料', '4.2 kg of a material of specific heat capacity 1000 ' + CU),
    [('2.0 kg、比熱容量為 2000 ' + CU + ' 的油', '2.0 kg of an oil of specific heat capacity 2000 ' + CU),
     ('9.0 kg、比熱容量為 450 ' + CU + ' 的鐵', '9.0 kg of iron of specific heat capacity 450 ' + CU),
     ('0.5 kg、比熱容量為 8000 ' + CU + ' 的物料', '0.5 kg of a material of specific heat capacity 8000 ' + CU)],
    r'1.0 kg 水的熱容量 $=4200$ J °C$^{-1}$。$mc$：@0 $=4.2\times1000=4200$；@1 $=4000$；@2 $=4050$；@3 $=4000$。只有 @0 相同。',
    r'Heat capacity of 1.0 kg of water $=4200$ J °C$^{-1}$. $mc$: @0 $=4.2\times1000=4200$; @1 $=4000$; @2 $=4050$; @3 $=4000$. Only @0 matches.'))

m, c, t1, t2 = 1.8, 3800, 22, 100
E = m * c * (t2 - t1)
Q.append(mc(2,
    r'電飯煲內有 1.8 kg 的米和水，混合物的平均比熱容量為 3800 J kg$^{-1}$ °C$^{-1}$。把混合物由 22 °C 加熱至 100 °C，混合物需吸收多少能量？',
    r'A rice cooker contains 1.8 kg of rice and water. The average specific heat capacity of the mixture is 3800 J kg$^{-1}$ °C$^{-1}$. How much energy must the mixture absorb to be heated from 22 °C to 100 °C?',
    J(E), [J(m * c * t2), J(m * c * t1), '%s J' % sf(E / 1e3, 3)],
    r'$Q=1.8\times3800\times(100-22)=%s$ J。@1：用 100 °C 作溫度變化；@2：用 22 °C 作溫度變化；@3：把以 kJ 計的數值寫成 J。' % sci(E),
    r'$Q=1.8\times3800\times(100-22)=%s$ J. @1: 100 °C used as the change; @2: 22 °C used as the change; @3: the value in kJ written as J.' % sci(E)))

Q.append(mcs(2,
    r'水的比熱容量是 4200 J kg$^{-1}$ °C$^{-1}$。下列哪些也是水的比熱容量的正確寫法？\\(1) 4.2 J g$^{-1}$ °C$^{-1}$\\(2) 4200 J kg$^{-1}$ K$^{-1}$\\(3) 4.2 kJ kg$^{-1}$ °C$^{-1}$',
    r'The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$. Which of the following are also correct ways of writing it?\\(1) 4.2 J g$^{-1}$ °C$^{-1}$\\(2) 4200 J kg$^{-1}$ K$^{-1}$\\(3) 4.2 kJ kg$^{-1}$ °C$^{-1}$',
    '123', ['1', '12', '13'],
    r'(1) 正確：每 g 需 $4200\div1000=4.2$ J。(2) 正確：1 K 的變化等於 1 °C 的變化。(3) 正確：4200 J = 4.2 kJ。',
    r'(1) Correct: each gram needs $4200\div1000=4.2$ J. (2) Correct: a change of 1 K equals a change of 1 °C. (3) Correct: 4200 J = 4.2 kJ.'))

V, t1, t2 = 30, 15, 40
E = V * CW * (t2 - t1)
Q.append(mc(2,
    r'一次淋浴用了 30 L 的水，熱水爐把水由 15 °C 加熱至 40 °C。水吸收了多少能量？（1 L 水的質量 = 1 kg）' + WATER,
    r'A shower uses 30 L of water, which a water heater warms from 15 °C to 40 °C. How much energy does the water absorb? (Mass of 1 L of water $=1$ kg) ' + WATER_E,
    '%s MJ' % sf(E / 1e6, 3), ['%s MJ' % sf(V * CW * t2 / 1e6, 3), '%s MJ' % g(E / 1e3), '%s MJ' % sf(0.030 * CW * 25 / 1e6, 3)],
    r'$Q=30\times4200\times(40-15)=%s$ J $=%s$ MJ。@1：用 40 °C 作溫度變化；@2：只除以 $10^{3}$（得出 kJ 的數值）；@3：把 30 L 當作 0.030 kg。' % (sci(E), sf(E / 1e6, 3)),
    r'$Q=30\times4200\times(40-15)=%s$ J $=%s$ MJ. @1: 40 °C used as the change; @2: divided by $10^{3}$ only (the value in kJ); @3: 30 L taken as 0.030 kg.' % (sci(E), sf(E / 1e6, 3))))

m, c, t1, t2 = 0.050, 900, 20, 70
E = m * c * (t2 - t1)
Q.append(mc(2,
    r'把一隻 50 g、20 °C 的鋁匙放入熱湯中，鋁匙的溫度升至 70 °C。鋁的比熱容量為 900 J kg$^{-1}$ °C$^{-1}$。鋁匙吸收了多少能量？',
    r'A 50 g aluminium spoon at 20 °C is put into hot soup and its temperature rises to 70 °C. The specific heat capacity of aluminium is 900 J kg$^{-1}$ °C$^{-1}$. How much energy does the spoon absorb?',
    J(E), [J(50 * c * 50), J(m * c * t2), J(m * c * (t2 + t1))],
    r'$Q=0.050\times900\times(70-20)=%s$ J。@1：沒有把 g 換成 kg；@2：用 70 °C 作溫度變化；@3：把兩個溫度相加。' % g(E),
    r'$Q=0.050\times900\times(70-20)=%s$ J. @1: g not converted to kg; @2: 70 °C used as the change; @3: the two temperatures added.' % g(E)))

# ---- MC 難 ----
m, E1, t0 = 2.0, 4.2e5, 20
t1 = t0 + E1 / (m * CW)
E2 = m * CW * (100 - t1)
chk(t1, 70)
Q.append(mc(3,
    r'2.0 kg、20 °C 的水吸收了 $4.2\times10^{5}$ J 的能量。要再使水溫升至 100 °C，還需要多少能量？假設沒有熱散失。' + WATER,
    r'2.0 kg of water at 20 °C absorbs $4.2\times10^{5}$ J of energy. How much more energy is needed to raise the water temperature to 100 °C? Assume no heat loss. ' + WATER_E,
    J(E2), [J(m * CW * 80), J(m * CW * 80 - E1 / 2), J(m * CW * 50)],
    r'首 $4.2\times10^{5}$ J 令水溫上升 $\dfrac{4.2\times10^{5}}{2.0\times4200}=50$ °C，水溫升至 70 °C。還需 $2.0\times4200\times(100-70)=%s$ J。@1：由 20 °C 重新計算全程所需能量；@2：錯把已供給的能量減半才扣除；@3：把已上升的 50 °C 當作尚需的升幅。' % sci(E2),
    r'The first $4.2\times10^{5}$ J raises the temperature by $\dfrac{4.2\times10^{5}}{2.0\times4200}=50$ °C, to 70 °C. A further $2.0\times4200\times(100-70)=%s$ J is needed. @1: the whole heating from 20 °C is recalculated; @2: half of the energy already supplied is wrongly subtracted; @3: the 50 °C already gained is taken as the rise still needed.' % sci(E2)))

mA, cA, mC, cC, E = 0.30, 900, 0.10, 385, 6.17e3
dT = E / (mA * cA + mC * cC)
Q.append(mc(3,
    r'一件炊具由 0.30 kg 的鋁（比熱容量 900 J kg$^{-1}$ °C$^{-1}$）及 0.10 kg 的銅（比熱容量 385 J kg$^{-1}$ °C$^{-1}$）造成，兩部分溫度始終相同。炊具吸收了 6.17 kJ 的能量。假設沒有熱散失，炊具的溫度上升多少？',
    r'A cooking utensil is made of 0.30 kg of aluminium (specific heat capacity 900 J kg$^{-1}$ °C$^{-1}$) and 0.10 kg of copper (specific heat capacity 385 J kg$^{-1}$ °C$^{-1}$). The two parts are always at the same temperature. The utensil absorbs 6.17 kJ of energy. Assuming no heat loss, what is its temperature rise?',
    '%s °C' % sf(dT, 3), ['%s °C' % sf(E / (0.40 * 900), 3), '%s °C' % sf(E / (0.40 * (900 + 385) / 2), 3), '%s °C' % sf(E / (mA * cA) + E / (mC * cC), 3)],
    r'總熱容量 $=0.30\times900+0.10\times385=308.5$ J °C$^{-1}$，$\Delta T=\dfrac{6170}{308.5}=%s$ °C。@1：把整件當作 0.40 kg 的鋁；@2：用兩個比熱容量的簡單平均值；@3：分別把全部能量給鋁和銅再相加。' % sf(dT, 3),
    r'Total heat capacity $=0.30\times900+0.10\times385=308.5$ J °C$^{-1}$, $\Delta T=\dfrac{6170}{308.5}=%s$ °C. @1: the whole utensil treated as 0.40 kg of aluminium; @2: a simple average of the two specific heat capacities used; @3: all the energy given to each metal separately and the rises added.' % sf(dT, 3)))

# ΔT–Q 線圖，兩個質量
def fig_dTQ(L):
    return graph(10, 2, 20, 4, r'$Q$ / kJ', r'$\Delta T$ / °C', [([(0, 0), (10, 20)], 'thick'), ([(0, 0), (10, 8)], 'thick')],
                 u=0.9, labels=[(7, 14, 'X', 'above left'), (9, 7.2, 'Y', 'below right')])
cl = 10e3 / (0.20 * 20)
mY = 10e3 / (cl * 8)
chk(cl, 2500); chk(mY, 0.5)
Q.append(mc(3,
    r'同一種液體的兩個樣本 X 和 Y 分別被加熱。圖中顯示兩者的溫度上升 $\Delta T$ 與吸收的能量 $Q$ 的關係。X 的質量為 0.20 kg。假設沒有熱散失，Y 的質量是多少？',
    r'Two samples X and Y of the same liquid are heated separately. The graph shows their temperature rise $\Delta T$ against the energy $Q$ absorbed. The mass of X is 0.20 kg. Assuming no heat loss, what is the mass of Y?',
    '%s kg' % sf(mY, 2), ['%s kg' % sf(0.2 * 8 / 20, 2), '0.20 kg', '%s kg' % sf(0.2 * (20 - 8) / 8, 2)],
    r'由 X：$c=\dfrac{10\times10^{3}}{0.20\times20}=2500$ J kg$^{-1}$ °C$^{-1}$。由 Y：$m=\dfrac{10\times10^{3}}{2500\times8}=0.50$ kg（或 $m\propto\dfrac{1}{\text{斜率}}$：$0.20\times\dfrac{20}{8}$）。@1：比例倒轉；@2：以為同一液體質量便相同；@3：用了兩者 $\Delta T$ 之差。',
    r'From X: $c=\dfrac{10\times10^{3}}{0.20\times20}=2500$ J kg$^{-1}$ °C$^{-1}$. From Y: $m=\dfrac{10\times10^{3}}{2500\times8}=0.50$ kg (or $m\propto\dfrac{1}{\text{slope}}$: $0.20\times\dfrac{20}{8}$). @1: ratio inverted; @2: assumes the same liquid means the same mass; @3: the difference in $\Delta T$ used.',
    fig=fig_dTQ('zh')))

Q.append(mcs(3,
    r'物體 X 和 Y 的質量相同，X 的比熱容量大於 Y 的。下列哪些敍述必定正確？假設沒有熱散失。\\(1) 吸收相同的能量時，X 的溫度上升較 Y 的少。\\(2) 要由相同的初溫升至相同的末溫，X 需要較多能量。\\(3) 吸收相同的能量後，X 的末溫較 Y 的低。',
    r'Objects X and Y have the same mass, and the specific heat capacity of X is greater than that of Y. Which of the following statements must be correct? Assume no heat loss.\\(1) When they absorb the same energy, the temperature rise of X is smaller than that of Y.\\(2) To be heated from the same initial temperature to the same final temperature, X needs more energy.\\(3) After absorbing the same energy, the final temperature of X is lower than that of Y.',
    '12', ['1', '2', '123'],
    r'(1) 正確：$\Delta T=\dfrac{Q}{mc}$，$c$ 大則 $\Delta T$ 小。(2) 正確：$Q=mc\Delta T$，$\Delta T$ 相同時 $c$ 大需要較多能量。(3) 不一定：末溫還取決於初溫，若 X 的初溫較高，末溫可以較高。',
    r'(1) Correct: $\Delta T=\dfrac{Q}{mc}$, a larger $c$ gives a smaller $\Delta T$. (2) Correct: $Q=mc\Delta T$; with the same $\Delta T$ a larger $c$ needs more energy. (3) Not necessarily: the final temperature also depends on the initial temperature; if X starts hotter, it may end hotter.'))

dT0 = 12
dT1 = dT0 * 2 / 1.5
Q.append(mc(3,
    r'供給能量 $E$ 給某液體，液體的溫度上升 12 °C。若液體的質量增加 50\%，而供給的能量變為 $2E$，溫度會上升多少？假設沒有熱散失。',
    r'When energy $E$ is supplied to a liquid, its temperature rises by 12 °C. If the mass of the liquid is increased by 50\% and the energy supplied becomes $2E$, what will the temperature rise be? Assume no heat loss.',
    '%s °C' % g(dT1), ['%s °C' % g(dT0 * 2 * 1.5), '%s °C' % g(dT0 * 2 / 0.5), '%s °C' % g(dT0 * 2 * 0.5)],
    r'$\Delta T\propto\dfrac{Q}{m}$：$\Delta T=12\times\dfrac{2}{1.5}=16$ °C。@1：把質量的倍數乘上去；@2：誤以為質量變為 0.5 倍；@3：把「增加 50\%」當作「乘 0.5」再相乘。',
    r'$\Delta T\propto\dfrac{Q}{m}$: $\Delta T=12\times\dfrac{2}{1.5}=16$ °C. @1: multiplied by the mass factor; @2: the mass wrongly taken as 0.5 times; @3: "increased by 50\%" taken as "multiplied by 0.5" and multiplied.'))

m, t1, t2, E = 0.750, 80.0, 36.0, 12.7e3
c = E / (m * (t1 - t2))
Q.append(mc(3,
    r'一塊 750 g 的金屬由 80.0 °C 冷卻至 36.0 °C，放出了 12.7 kJ 的能量。這塊金屬的比熱容量最接近下列哪個數值？',
    r'A 750 g piece of metal cools from 80.0 °C to 36.0 °C, releasing 12.7 kJ of energy. Which of the following is closest to the specific heat capacity of the metal?',
    '%s ' % sf(c, 3) + CU, ['%s ' % sf(E / (m * t1), 3) + CU, '%s ' % sf(E / (m * t2), 3) + CU, '%s ' % sf(E / (750 * 44), 3) + CU],
    r'$c=\dfrac{12.7\times10^{3}}{0.750\times(80.0-36.0)}=%s$ J kg$^{-1}$ °C$^{-1}$。@1：用 80.0 °C 作溫度變化；@2：用 36.0 °C 作溫度變化；@3：沒有把 g 換成 kg。' % sf(c, 3),
    r'$c=\dfrac{12.7\times10^{3}}{0.750\times(80.0-36.0)}=%s$ J kg$^{-1}$ °C$^{-1}$. @1: 80.0 °C used as the change; @2: 36.0 °C used as the change; @3: g not converted to kg.' % sf(c, 3)))

# ---- SQ（shc）----
mg, t1, t2 = 350.0, 18, 63
E = mg / 1000 * CW * (t2 - t1)
Q.append(sq(1,
    r'一名學生把一燒杯水放在電子天平上（天平已扣除燒杯的質量），讀數如下圖。他把水由 18 °C 加熱至 63 °C。' + WATER,
    r'A student puts a beaker of water on an electronic balance (the mass of the beaker has been zeroed). The reading is shown below. He heats the water from 18 °C to 63 °C. ' + WATER_E,
    [P(1, 1, r'以 kg 表示水的質量。', r'State the mass of the water in kg.', r'0.350 kg \quad 1A', r'0.350 kg \quad 1A', '1A'),
     P(2, 2, r'求水吸收的能量。假設沒有熱散失。', r'Find the energy absorbed by the water. Assume no heat loss.',
       r'$Q=0.350\times4200\times(63-18)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E),
       r'$Q=0.350\times4200\times(63-18)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E), '1M+1A')],
    fig_zh=fig_balance('zh', '350.0'), fig_en=fig_balance('en', '350.0')))

ma, ca = 0.80, 900
Ea = ma * ca * (180 - 25)
Q.append(sq(1,
    r'下表列出四種物質的比熱容量。',
    r'The table shows the specific heat capacities of four substances.',
    [P(1, 1, r'使 1 kg 的哪一種物質溫度上升 1 °C 所需的能量最少？', r'For which substance is the least energy needed to raise the temperature of 1 kg by 1 °C?',
       r'銅 \quad 1', r'Copper \quad 1', '1'),
     P(2, 2, r'一個 0.80 kg 的鋁焗盤放入焗爐，由 25 °C 加熱至 180 °C。求焗盤吸收的能量。', r'A 0.80 kg aluminium baking tray is heated in an oven from 25 °C to 180 °C. Find the energy absorbed by the tray.',
       r'$Q=0.80\times900\times(180-25)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ea),
       r'$Q=0.80\times900\times(180-25)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ea), '1M+1A')],
    **ttable([('物質', ['水', '食油', '鋁', '銅']), ('比熱容量 / ' + CU, ['4200', '2000', '900', '380'])],
             [('substance', ['water', 'cooking oil', 'aluminium', 'copper']), ('s.h.c. / ' + CU, ['4200', '2000', '900', '380'])],
             hw=4.4, cw=2.1)))

V, t1, t2 = 18, 20, 95
E = V * CW * (t2 - t1)
chk(E, 5.67e6)
Q.append(sq(1,
    r'一部辦公室飲水機的熱水缸盛有 18 L 的水，飲水機把水由 20 °C 加熱至 95 °C。（1 L 水的質量 = 1 kg）' + WATER,
    r'The hot-water tank of an office water dispenser holds 18 L of water, which the dispenser heats from 20 °C to 95 °C. (Mass of 1 L of water $=1$ kg) ' + WATER_E,
    [P(1, 1, r'寫出水的質量。', r'Write down the mass of the water.', r'18 kg \quad 1A', r'18 kg \quad 1A', '1A'),
     P(2, 2, r'求水吸收的能量，答案以 MJ 表示。', r'Find the energy absorbed by the water in MJ.',
       r'$Q=18\times4200\times75=%s$ J \quad 1M\\$=%s$ MJ \quad 1A' % (sci(E), sf(E / 1e6, 3)),
       r'$Q=18\times4200\times75=%s$ J \quad 1M\\$=%s$ MJ \quad 1A' % (sci(E), sf(E / 1e6, 3)), '1M+1A')]))

m, c, t1, t2 = 0.60, 450, 120, 30
E = m * c * (t1 - t2)
Q.append(sq(1,
    r'0.60 kg 的鐵釘（比熱容量 = 450 J kg$^{-1}$ °C$^{-1}$）由 120 °C 冷卻至 30 °C。',
    r'0.60 kg of iron nails (specific heat capacity $=450$ J kg$^{-1}$ °C$^{-1}$) cool from 120 °C to 30 °C.',
    [P(1, 1, r'求鐵釘的溫度變化。', r'Find the temperature change of the nails.', r'$120-30=90$ °C \quad 1A', r'$120-30=90$ °C \quad 1A', '1A'),
     P(2, 2, r'求鐵釘放出的能量，答案以 kJ 表示。', r'Find the energy released by the nails in kJ.',
       r'$Q=0.60\times450\times90=%s$ J \quad 1M\\$=%s$ kJ \quad 1A' % (sci(E), sf(E / 1e3, 3)),
       r'$Q=0.60\times450\times90=%s$ J \quad 1M\\$=%s$ kJ \quad 1A' % (sci(E), sf(E / 1e3, 3)), '1M+1A')]))

m, E, t1, t2 = 0.25, 6.0e3, 21.0, 33.0
c = E / (m * (t2 - t1))
Q.append(sq(1,
    r'一名學生把 6.0 kJ 的能量供給 0.25 kg 的石蠟油。下圖顯示加熱前後溫度計的讀數。假設沒有熱散失。',
    r'A student supplies 6.0 kJ of energy to 0.25 kg of paraffin oil. The figure shows the thermometer readings before and after heating. Assume no heat loss.',
    [P(1, 1, r'求石蠟油的溫度上升。', r'Find the temperature rise of the paraffin oil.', r'$33.0-21.0=12.0$ °C \quad 1A', r'$33.0-21.0=12.0$ °C \quad 1A', '1A'),
     P(2, 2, r'求石蠟油的比熱容量。', r'Find the specific heat capacity of the paraffin oil.',
       r'$c=\dfrac{6.0\times10^{3}}{0.25\times12.0}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(c),
       r'$c=\dfrac{6.0\times10^{3}}{0.25\times12.0}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(c), '1M+1A')],
    fig_zh=fig_two_therm('zh', 21.0, 33.0, 0, 50),
    fig_en=fig_two_therm('en', 21.0, 33.0, 0, 50)))

ms = [100, 200, 300, 400]
Es = [2.4, 4.8, 7.2, 9.6]
c6 = 2.4e3 / (0.100 * 10)
E6 = 0.250 * c6 * 15
Q.append(sq(2,
    r'一名學生量度使不同質量的某液體溫度上升 10 °C 所需的能量，結果如下表。假設沒有熱散失。',
    r'A student measures the energy needed to raise the temperature of different masses of a liquid by 10 °C. The results are shown in the table. Assume no heat loss.',
    [P(1, 2, r'所需能量與液體質量有何關係？', r'What is the relationship between the energy needed and the mass of the liquid?',
       r'所需能量與質量成正比。 \quad 1', r'The energy needed is directly proportional to the mass. \quad 1', '1'),
     P(2, 2, r'求液體的比熱容量。', r'Find the specific heat capacity of the liquid.',
       r'$c=\dfrac{2.4\times10^{3}}{0.100\times10}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(c6),
       r'$c=\dfrac{2.4\times10^{3}}{0.100\times10}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(c6), '1M+1A'),
     P(2, 2, r'預測使 250 g 的同一液體溫度上升 15 °C 所需的能量。', r'Predict the energy needed to raise the temperature of 250 g of the same liquid by 15 °C.',
       r'$Q=0.250\times%s\times15$ \quad 1M\\$=%s$ J \quad 1A' % (g(c6), sci(E6)),
       r'$Q=0.250\times%s\times15$ \quad 1M\\$=%s$ J \quad 1A' % (g(c6), sci(E6)), '1M+1A')],
    **ttable([('質量 / g', [str(x) for x in ms]), ('能量 / kJ', ['%.1f' % x for x in Es])],
             [('mass / g', [str(x) for x in ms]), ('energy / kJ', ['%.1f' % x for x in Es])], hw=2.6, cw=1.4)))

V, E, t0 = 150, 2.52e7, 18
dT = E / (V * CW)
Q.append(sq(2,
    r'一個太陽能熱水器的水缸盛有 150 L 的水。在一個晴天，缸內的水共吸收了 $2.52\times10^{7}$ J 的能量。（1 L 水的質量 = 1 kg）' + WATER,
    r'The tank of a solar water heater holds 150 L of water. On a sunny day, the water in the tank absorbs a total of $2.52\times10^{7}$ J of energy. (Mass of 1 L of water $=1$ kg) ' + WATER_E,
    [P(2, 2, r'假設沒有熱散失，求水溫的上升。', r'Assuming no heat loss, find the rise in water temperature.',
       r'$\Delta T=\dfrac{2.52\times10^{7}}{150\times4200}$ \quad 1M\\$=%s$ °C \quad 1A' % g(dT),
       r'$\Delta T=\dfrac{2.52\times10^{7}}{150\times4200}$ \quad 1M\\$=%s$ °C \quad 1A' % g(dT), '1M+1A'),
     P(1, 1, r'早上的水溫是 18 °C，求傍晚的水溫。', r'The water temperature is 18 °C in the morning. Find the water temperature in the evening.',
       r'$18+%s=%s$ °C \quad 1A' % (g(dT), g(t0 + dT)), r'$18+%s=%s$ °C \quad 1A' % (g(dT), g(t0 + dT)), '1A'),
     P(1, 2, r'實際上傍晚的水溫低於 (b) 的答案。提出一個原因。', r'In fact the evening water temperature is lower than the answer to (b). Suggest one reason.',
       r'水缸有熱散失到四周空氣（或吸收的能量有部分用來加熱水缸本身）。 \quad 1',
       r'The tank loses heat to the surrounding air (or part of the energy absorbed heats the tank itself). \quad 1', '1')]))

mA8 = 0.40
def fig_dTQ2(L):
    lab = {'zh': ('液體 A', '液體 B'), 'en': ('liquid A', 'liquid B')}[L]
    return graph(8, 2, 20, 5, r'$Q$ / kJ', r'$\Delta T$ / °C', [([(0, 0), (8, 20)], 'thick'), ([(0, 0), (8, 8)], 'thick')],
                 u=0.9, labels=[(5.6, 14, lab[0], 'above left'), (7.2, 7.2, lab[1], 'below right')])
cA8 = 8e3 / (mA8 * 20)
cB8 = 8e3 / (mA8 * 8)
EB8 = mA8 * cB8 * 30
Q.append(sq(2,
    r'兩種液體 A 和 B 各 0.40 kg，分別被加熱。下圖顯示它們的溫度上升 $\Delta T$ 與吸收的能量 $Q$ 的關係。假設沒有熱散失。',
    r'0.40 kg each of two liquids A and B are heated separately. The graph shows their temperature rise $\Delta T$ against the energy $Q$ absorbed. Assume no heat loss.',
    [P(2, 2, r'哪種液體的比熱容量較大？解釋你的答案。', r'Which liquid has the larger specific heat capacity? Explain.',
       r'液體 B。 \quad 1\\質量相同、吸收相同能量時，B 的溫度上升較少。 \quad 1',
       r'Liquid B. \quad 1\\For the same mass and the same energy absorbed, B has a smaller temperature rise. \quad 1', '1+1'),
     P(2, 2, r'求液體 A 的比熱容量。', r'Find the specific heat capacity of liquid A.',
       r'$c_A=\dfrac{8\times10^{3}}{0.40\times20}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(cA8),
       r'$c_A=\dfrac{8\times10^{3}}{0.40\times20}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(cA8), '1M+1A'),
     P(2, 2, r'求使 0.40 kg 的液體 B 溫度上升 30 °C 所需的能量。', r'Find the energy needed to raise the temperature of 0.40 kg of liquid B by 30 °C.',
       r'$c_B=\dfrac{8\times10^{3}}{0.40\times8}=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1M\\$Q=0.40\times%s\times30=%s$ J \quad 1A' % (g(cB8), g(cB8), sci(EB8)),
       r'$c_B=\dfrac{8\times10^{3}}{0.40\times8}=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1M\\$Q=0.40\times%s\times30=%s$ J \quad 1A' % (g(cB8), g(cB8), sci(EB8)), '1M+1A')],
    fig_zh=fig_dTQ2('zh'), fig_en=fig_dTQ2('en')))

m = 1.2
Ecu = m * 385 * 80
Eal = m * 900 * 80
Q.append(sq(2,
    r'一個銅鍋和一個鋁鍋的質量都是 1.2 kg。銅和鋁的比熱容量分別為 385 J kg$^{-1}$ °C$^{-1}$ 和 900 J kg$^{-1}$ °C$^{-1}$。兩個鍋都由 20 °C 加熱至 100 °C。',
    r'A copper pan and an aluminium pan each have a mass of 1.2 kg. The specific heat capacities of copper and aluminium are 385 J kg$^{-1}$ °C$^{-1}$ and 900 J kg$^{-1}$ °C$^{-1}$ respectively. Both pans are heated from 20 °C to 100 °C.',
    [P(2, 3, r'分別求兩個鍋吸收的能量。', r'Find the energy absorbed by each pan.',
       r'銅鍋：$1.2\times385\times80=%s$ J \quad 1A\\鋁鍋：$1.2\times900\times80=%s$ J \quad 1A' % (sci(Ecu), sci(Eal)),
       r'Copper pan: $1.2\times385\times80=%s$ J \quad 1A\\Aluminium pan: $1.2\times900\times80=%s$ J \quad 1A' % (sci(Ecu), sci(Eal)), '1A+1A'),
     P(2, 2, r'把兩個鍋放在相同的爐頭上加熱（每秒供給相同的能量）。哪個鍋較快達到 100 °C？解釋你的答案。', r'The two pans are heated on identical burners (supplying the same energy per second). Which pan reaches 100 °C first? Explain.',
       r'銅鍋。 \quad 1\\銅鍋升溫至 100 °C 所需的能量較少，以相同速率供給能量，所需時間較短。 \quad 1',
       r'The copper pan. \quad 1\\It needs less energy to reach 100 °C, so with energy supplied at the same rate it takes less time. \quad 1', '1+1')]))

m, c, E = 4.0, 460, 4.6e5
dT = E / (m * c)
Q.append(sq(2,
    r'一輛汽車沿長斜坡向下行駛時持續煞車，其中一個煞車碟吸收了 $4.6\times10^{5}$ J 的能量。煞車碟用鋼造成，質量為 4.0 kg，鋼的比熱容量為 460 J kg$^{-1}$ °C$^{-1}$。假設煞車碟沒有熱散失。',
    r'A car brakes continuously while travelling down a long slope, and one of its brake discs absorbs $4.6\times10^{5}$ J of energy. The disc is made of steel with a mass of 4.0 kg; the specific heat capacity of steel is 460 J kg$^{-1}$ °C$^{-1}$. Assume the disc has no heat loss.',
    [P(2, 2, r'求煞車碟的溫度上升。', r'Find the temperature rise of the brake disc.',
       r'$\Delta T=\dfrac{4.6\times10^{5}}{4.0\times460}$ \quad 1M\\$=%s$ °C \quad 1A' % g(dT),
       r'$\Delta T=\dfrac{4.6\times10^{5}}{4.0\times460}$ \quad 1M\\$=%s$ °C \quad 1A' % g(dT), '1M+1A'),
     P(2, 2, r'解釋為何煞車碟要有較大的質量。', r'Explain why the brake disc should have a large mass.',
       r'質量大則熱容量 $mc$ 大， \quad 1\\吸收相同能量時溫度上升較少，煞車碟不會過熱。 \quad 1',
       r'A larger mass gives a larger heat capacity $mc$, \quad 1\\so for the same energy absorbed the temperature rise is smaller and the disc does not overheat. \quad 1', '1+1')]))

m, t1, t2, E = 400, 20.5, 33.0, 21.0e3
c = E / (m / 1000 * (t2 - t1))
Q.append(sq(2,
    r'一名學生加熱某液體，記錄的數據如下表。假設沒有熱散失。',
    r'A student heats a liquid and records the data in the table. Assume no heat loss.',
    [P(3, 3, r'求液體的比熱容量。', r'Find the specific heat capacity of the liquid.',
       r'$m=0.400$ kg，$\Delta T=33.0-20.5=12.5$ °C \quad 1M\\$c=\dfrac{21.0\times10^{3}}{0.400\times12.5}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(c),
       r'$m=0.400$ kg, $\Delta T=33.0-20.5=12.5$ °C \quad 1M\\$c=\dfrac{21.0\times10^{3}}{0.400\times12.5}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(c), '2M+1A'),
     P(1, 2, r'另一名學生直接把表中數字代入 $c=\dfrac{Q}{m\Delta T}$，得出 $c=0.00420$。指出他的錯誤。', r'Another student substitutes the numbers in the table directly into $c=\dfrac{Q}{m\Delta T}$ and gets $c=0.00420$. Point out his mistake.',
       r'他沒有把 kJ 換成 J，也沒有把 g 換成 kg（單位不一致）。 \quad 1',
       r'He did not convert kJ to J or g to kg (inconsistent units). \quad 1', '1')],
    **ttable([('液體質量', ['400 g']), ('初溫', ['20.5 °C']), ('末溫', ['33.0 °C']), ('供給的能量', ['21.0 kJ'])],
             [('mass of liquid', ['400 g']), ('initial temperature', ['20.5 °C']), ('final temperature', ['33.0 °C']), ('energy supplied', ['21.0 kJ'])],
             hw=3.6, cw=1.8)))
chk(21.0 / (400 * 12.5), 0.0042)

m, c, d1, E2 = 60, 3500, 1.5, 4.2e5
Q.append(sq(2,
    r'人體的平均比熱容量約為 3500 J kg$^{-1}$ °C$^{-1}$。一個人的質量為 60 kg。',
    r'The average specific heat capacity of the human body is about 3500 J kg$^{-1}$ °C$^{-1}$. A person has a mass of 60 kg.',
    [P(2, 2, r'發燒時，此人的體溫上升了 1.5 °C。求身體吸收的能量。', r'During a fever, the body temperature of the person rises by 1.5 °C. Find the energy absorbed by the body.',
       r'$Q=60\times3500\times1.5$ \quad 1M\\$=%s$ J \quad 1A' % sci(m * c * d1),
       r'$Q=60\times3500\times1.5$ \quad 1M\\$=%s$ J \quad 1A' % sci(m * c * d1), '1M+1A'),
     P(2, 2, r'此人跑步時，身體額外產生了 $4.2\times10^{5}$ J 的熱。若這些熱全部留在體內，體溫會上升多少？', r'While running, the body produces an extra $4.2\times10^{5}$ J of heat. If all this heat stays in the body, by how much would the body temperature rise?',
       r'$\Delta T=\dfrac{4.2\times10^{5}}{60\times3500}$ \quad 1M\\$=%s$ °C \quad 1A' % sf(E2 / (m * c), 2),
       r'$\Delta T=\dfrac{4.2\times10^{5}}{60\times3500}$ \quad 1M\\$=%s$ °C \quad 1A' % sf(E2 / (m * c), 2), '1M+1A')]))

E13 = 18e3
dA, dB = E13 / (2.0 * 385), E13 / (1.0 * 900)
Q.append(sq(2,
    r'下圖顯示兩塊初溫相同的金屬塊 A 和 B。兩塊金屬塊各吸收 18 kJ 的能量。假設沒有熱散失。',
    r'The figure shows two metal blocks A and B at the same initial temperature. Each block absorbs 18 kJ of energy. Assume no heat loss.',
    [P(2, 3, r'分別求 A 和 B 的溫度上升。', r'Find the temperature rise of A and of B.',
       r'A：$\Delta T=\dfrac{18\times10^{3}}{2.0\times385}=%s$ °C \quad 1A\\B：$\Delta T=\dfrac{18\times10^{3}}{1.0\times900}=%s$ °C \quad 1A' % (sf(dA, 3), g(dB)),
       r'A: $\Delta T=\dfrac{18\times10^{3}}{2.0\times385}=%s$ °C \quad 1A\\B: $\Delta T=\dfrac{18\times10^{3}}{1.0\times900}=%s$ °C \quad 1A' % (sf(dA, 3), g(dB)), '1A+1A'),
     P(1, 1, r'加熱後哪一塊的溫度較高？', r'Which block is hotter after heating?', r'A \quad 1', r'A \quad 1', '1'),
     P(1, 2, r'哪一塊的熱容量較大？試加以說明。', r'Which block has the larger heat capacity? Explain briefly.',
       r'B（$1.0\times900=900$ J °C$^{-1}$ > $2.0\times385=770$ J °C$^{-1}$）。 \quad 1',
       r'B ($1.0\times900=900$ J °C$^{-1}$ > $2.0\times385=770$ J °C$^{-1}$). \quad 1', '1')],
    fig_zh=fig_two_blocks('zh', ('A', '銅 2.0 kg', '385 ' + CU), ('B', '鋁 1.0 kg', '900 ' + CU)),
    fig_en=fig_two_blocks('en', ('A', 'copper 2.0 kg', '385 ' + CU), ('B', 'aluminium 1.0 kg', '900 ' + CU))))

m, c, t1, t2 = 0.50, 2900, 25, 60
Ew = m * c * (t2 - t1)
Q.append(sq(2,
    r'一名學生製作蠟燭，把 0.50 kg 的蠟由 25 °C 加熱至 60 °C。蠟的比熱容量為 2900 J kg$^{-1}$ °C$^{-1}$。',
    r'A student makes candles and heats 0.50 kg of wax from 25 °C to 60 °C. The specific heat capacity of wax is 2900 J kg$^{-1}$ °C$^{-1}$.',
    [P(2, 2, r'求蠟吸收的能量。', r'Find the energy absorbed by the wax.',
       r'$Q=0.50\times2900\times(60-25)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ew),
       r'$Q=0.50\times2900\times(60-25)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ew), '1M+1A'),
     P(2, 2, r'若爐頭供給的能量只有 $\dfrac{3}{4}$ 被蠟吸收，爐頭共供給了多少能量？', r'If only $\dfrac{3}{4}$ of the energy supplied by the stove is absorbed by the wax, how much energy does the stove supply?',
       r'$E=\dfrac{%s}{3/4}$ \quad 1M\\$=%s$ J \quad 1A' % (sci(Ew), sci(Ew * 4 / 3)),
       r'$E=\dfrac{%s}{3/4}$ \quad 1M\\$=%s$ J \quad 1A' % (sci(Ew), sci(Ew * 4 / 3)), '1M+1A')]))

V, rho, c, t1, t2 = 0.25, 1.03, 3.9e3, 28, 4
m = V * rho
E = m * c * (t1 - t2)
Q.append(sq(2,
    r'把 0.25 L 的牛奶放入雪櫃，牛奶由 28 °C 冷卻至 4 °C。牛奶的密度為 1.03 kg L$^{-1}$，比熱容量為 3.9 kJ kg$^{-1}$ K$^{-1}$。',
    r'0.25 L of milk is put into a refrigerator and cools from 28 °C to 4 °C. The density of milk is 1.03 kg L$^{-1}$ and its specific heat capacity is 3.9 kJ kg$^{-1}$ K$^{-1}$.',
    [P(1, 1, r'求牛奶的質量。', r'Find the mass of the milk.', r'$m=0.25\times1.03=%s$ kg \quad 1A' % sf(m, 3), r'$m=0.25\times1.03=%s$ kg \quad 1A' % sf(m, 3), '1A'),
     P(2, 2, r'求雪櫃從牛奶取走的能量，答案以 J 表示。', r'Find the energy removed from the milk by the refrigerator, in J.',
       r'$Q=%s\times(3.9\times10^{3})\times(28-4)$ \quad 1M\\$=%s$ J \quad 1A' % (sf(m, 3), sci(E)),
       r'$Q=%s\times(3.9\times10^{3})\times(28-4)$ \quad 1M\\$=%s$ J \quad 1A' % (sf(m, 3), sci(E)), '1M+1A')]))

# 難
def fig_thQ2(L):
    lab = {'zh': ('X（0.30 kg）', 'Y（0.60 kg）'), 'en': ('X (0.30 kg)', 'Y (0.60 kg)')}[L]
    return graph(18, 3, 60, 10, r'$Q$ / kJ', r'$\theta$ / °C', [([(0, 20), (18, 50)], 'thick'), ([(0, 30), (18, 45)], 'thick,dashed')],
                 u=0.9, labels=[(18, 50.5, lab[0], 'right'), (18, 44.5, lab[1], 'right')])
cX = 18e3 / (0.30 * 30)
cY = 18e3 / (0.60 * 15)
chk(cX, 2000); chk(cY, 2000)
EX = 0.30 * cX * 40
EY = 0.60 * cY * 30
Q.append(sq(3,
    r'液體 X（質量 0.30 kg）和液體 Y（質量 0.60 kg）分別被加熱。下圖顯示它們的溫度 $\theta$ 與吸收的能量 $Q$ 的關係。假設沒有熱散失。',
    r'Liquid X (mass 0.30 kg) and liquid Y (mass 0.60 kg) are heated separately. The graph shows their temperature $\theta$ against the energy $Q$ absorbed. Assume no heat loss.',
    [P(2, 2, r'求 X 的比熱容量。', r'Find the specific heat capacity of X.',
       r'$c_X=\dfrac{18\times10^{3}}{0.30\times(50-20)}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(cX),
       r'$c_X=\dfrac{18\times10^{3}}{0.30\times(50-20)}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(cX), '1M+1A'),
     P(2, 2, r'求 Y 的比熱容量。', r'Find the specific heat capacity of Y.',
       r'$c_Y=\dfrac{18\times10^{3}}{0.60\times(45-30)}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(cY),
       r'$c_Y=\dfrac{18\times10^{3}}{0.60\times(45-30)}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(cY), '1M+1A'),
     P(2, 3, r'一名學生說：「Y 的線較平，所以 Y 的比熱容量較大。」評論這說法，並求兩種液體分別升至 60 °C 所需的總能量。', r'A student says, "The line of Y is less steep, so Y has a larger specific heat capacity." Comment on this, and find the total energy needed for each liquid to reach 60 °C.',
       r'說法錯誤：線的斜率取決於熱容量 $mc$，Y 較平只因質量較大，兩者比熱容量相同。 \quad 1\\X：$0.30\times2000\times40=%s$ J；Y：$0.60\times2000\times30=%s$ J \quad 1A' % (sci(EX), sci(EY)),
       r'The claim is wrong: the slope depends on the heat capacity $mc$; Y is less steep only because its mass is larger, and both have the same specific heat capacity. \quad 1\\X: $0.30\times2000\times40=%s$ J; Y: $0.60\times2000\times30=%s$ J \quad 1A' % (sci(EX), sci(EY)), '1+1A')],
    fig_zh=fig_thQ2('zh'), fig_en=fig_thQ2('en')))

mw, dw, mL, dL = 0.50, 8.0, 0.80, 12.5
cL = mw * CW * dw / (mL * dL)
chk(cL, 1680)
Q.append(sq(3,
    r'相同份量的能量令 0.50 kg 的水溫度上升 8.0 °C，又令 0.80 kg 的液體 L 溫度上升 12.5 °C。假設沒有熱散失。' + WATER,
    r'The same amount of energy raises the temperature of 0.50 kg of water by 8.0 °C, and that of 0.80 kg of liquid L by 12.5 °C. Assume no heat loss. ' + WATER_E,
    [P(3, 3, r'求液體 L 的比熱容量。', r'Find the specific heat capacity of liquid L.',
       r'$Q=0.50\times4200\times8.0=%s$ J \quad 1M\\$c_L=\dfrac{%s}{0.80\times12.5}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % (sci(mw * CW * dw, 3), sci(mw * CW * dw, 3), g(cL)),
       r'$Q=0.50\times4200\times8.0=%s$ J \quad 1M\\$c_L=\dfrac{%s}{0.80\times12.5}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % (sci(mw * CW * dw, 3), sci(mw * CW * dw, 3), g(cL)), '2M+1A'),
     P(2, 2, r'用 1 kg 的水和 1 kg 的液體 L 吸收相同的能量，哪一種的溫度上升較少？解釋你的答案。', r'If 1 kg of water and 1 kg of liquid L absorb the same energy, which has the smaller temperature rise? Explain.',
       r'水。 \quad 1\\質量及能量相同時 $\Delta T\propto\dfrac{1}{c}$，水的比熱容量較大。 \quad 1',
       r'Water. \quad 1\\With the same mass and energy, $\Delta T\propto\dfrac{1}{c}$, and water has the larger specific heat capacity. \quad 1', '1+1')]))

Q.append(sq(3,
    r'2.0 kg 的某物質吸收了 36 kJ 的能量後，溫度上升了 20 °C。假設沒有熱散失。',
    r'2.0 kg of a substance absorbs 36 kJ of energy and its temperature rises by 20 °C. Assume no heat loss.',
    [P(2, 2, r'求該物質的比熱容量。', r'Find the specific heat capacity of the substance.',
       r'$c=\dfrac{36\times10^{3}}{2.0\times20}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(36e3 / 40),
       r'$c=\dfrac{36\times10^{3}}{2.0\times20}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(36e3 / 40), '1M+1A'),
     P(2, 2, r'一名學生說：「若改用 4.0 kg 的同一物質，比熱容量會加倍。」這說法是否正確？解釋你的答案。', r'A student says, "If 4.0 kg of the same substance is used instead, its specific heat capacity will be doubled." Is this correct? Explain.',
       r'不正確。 \quad 1\\比熱容量是物質的性質，與質量無關；加倍的是熱容量。 \quad 1',
       r'No. \quad 1\\Specific heat capacity is a property of the substance and does not depend on mass; it is the heat capacity that doubles. \quad 1', '1+1'),
     P(2, 2, r'4.0 kg 的同一物質吸收 36 kJ 的能量，溫度上升多少？', r'4.0 kg of the same substance absorbs 36 kJ of energy. What is its temperature rise?',
       r'$\Delta T=\dfrac{36\times10^{3}}{4.0\times900}$ \quad 1M\\$=%s$ °C \quad 1A' % g(36e3 / 3600),
       r'$\Delta T=\dfrac{36\times10^{3}}{4.0\times900}$ \quad 1M\\$=%s$ °C \quad 1A' % g(36e3 / 3600), '1M+1A')]))

mk, ck, mw = 0.60, 900, 1.5
Ek, Ew = mk * ck * 80, mw * CW * 80
Et = Ek + Ew
pk = Ek / Et * 100
Q.append(sq(3,
    r'一個鋁製水壺盛有水，數據如下表。水壺和水一同由 20 °C 加熱至 100 °C。假設沒有熱散失到四周。' + WATER,
    r'An aluminium kettle contains water. The data are shown in the table. The kettle and the water are heated together from 20 °C to 100 °C. Assume no heat is lost to the surroundings. ' + WATER_E,
    [P(3, 3, r'求所需的總能量。', r'Find the total energy needed.',
       r'水壺：$0.60\times900\times80=%s$ J \quad 1M\\水：$1.5\times4200\times80=%s$ J \quad 1M\\總能量 $=%s$ J \quad 1A' % (sci(Ek), sci(Ew), sci(Et)),
       r'Kettle: $0.60\times900\times80=%s$ J \quad 1M\\Water: $1.5\times4200\times80=%s$ J \quad 1M\\Total $=%s$ J \quad 1A' % (sci(Ek), sci(Ew), sci(Et)), '2M+1A'),
     P(2, 2, r'總能量中有多少百分比用來加熱水壺本身？', r'What percentage of the total energy is used to heat the kettle itself?',
       r'$\dfrac{%s}{%s}\times100\%%$ \quad 1M\\$=%s\%%$ \quad 1A' % (sci(Ek), sci(Et), sf(pk, 3)),
       r'$\dfrac{%s}{%s}\times100\%%$ \quad 1M\\$=%s\%%$ \quad 1A' % (sci(Ek), sci(Et), sf(pk, 3)), '1M+1A')],
    **ttable([('水壺的質量', ['0.60 kg']), ('鋁的比熱容量', ['900 ' + CU]), ('水的質量', ['1.5 kg'])],
             [('mass of kettle', ['0.60 kg']), ('s.h.c. of aluminium', ['900 ' + CU]), ('mass of water', ['1.5 kg'])],
             hw=3.6, cw=3.6)))

mb, mg, cg = 1.2, 1.5, 3000
Eb, Eg = mb * CW * 30, mg * cg * 30
mg2 = Eb / (cg * 30)
Q.append(sq(3,
    r'下表比較一個暖水袋和一個保暖凝膠包。兩者都由 65 °C 冷卻至 35 °C。',
    r'The table compares a hot-water bottle and a warming gel pack. Both cool from 65 °C to 35 °C.',
    [P(2, 3, r'分別求兩者放出的能量。', r'Find the energy released by each.',
       r'暖水袋：$1.2\times4200\times30=%s$ J \quad 1A\\凝膠包：$1.5\times3000\times30=%s$ J \quad 1A' % (sci(Eb), sci(Eg)),
       r'Hot-water bottle: $1.2\times4200\times30=%s$ J \quad 1A\\Gel pack: $1.5\times3000\times30=%s$ J \quad 1A' % (sci(Eb), sci(Eg)), '1A+1A'),
     P(1, 1, r'哪一個可以放出較多能量？', r'Which one can release more energy?', r'暖水袋 \quad 1', r'The hot-water bottle \quad 1', '1'),
     P(2, 2, r'凝膠包的質量要多大，才可放出與暖水袋相同的能量？', r'What mass of gel would be needed to release the same energy as the hot-water bottle?',
       r'$m=\dfrac{%s}{3000\times30}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(Eb), sf(mg2, 3)),
       r'$m=\dfrac{%s}{3000\times30}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(Eb), sf(mg2, 3)), '1M+1A')],
    **ttable([('', ['暖水袋', '凝膠包']), ('內容物質量', ['1.2 kg 水', '1.5 kg 凝膠']), ('比熱容量 / ' + CU, ['4200', '3000'])],
             [('', ['hot-water bottle', 'gel pack']), ('mass of contents', ['1.2 kg water', '1.5 kg gel']), ('s.h.c. / ' + CU, ['4200', '3000'])],
             hw=4.4, cw=2.8)))

# ---- S（shc）----
def S2(diff, marks, zh, en, step_zh, step_en, lines=3):
    Q.append(s(diff, marks, lines, zh, en, step_zh, step_en))

E = 0.75 * CW * 25
S2(1, 2, r'0.75 kg 的水由 20 °C 加熱至 45 °C，求水吸收的能量。' + WATER,
   r'0.75 kg of water is heated from 20 °C to 45 °C. Find the energy absorbed by the water. ' + WATER_E,
   r'$Q=0.75\times4200\times(45-20)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E),
   r'$Q=0.75\times4200\times(45-20)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E))

S2(1, 2, r'一塊 3.0 kg 的混凝土磚吸收了 52.8 kJ 的能量後，溫度上升了 20 °C。求混凝土的比熱容量。',
   r'A 3.0 kg concrete brick absorbs 52.8 kJ of energy and its temperature rises by 20 °C. Find the specific heat capacity of concrete.',
   r'$c=\dfrac{52.8\times10^{3}}{3.0\times20}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(52.8e3 / 60),
   r'$c=\dfrac{52.8\times10^{3}}{3.0\times20}$ \quad 1M\\$=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(52.8e3 / 60))

E = 0.500 * 385 * 70
S2(1, 2, r'一個 500 g 的銅鍋（比熱容量 = 385 J kg$^{-1}$ °C$^{-1}$）由 95 °C 冷卻至 25 °C，求它放出的能量。',
   r'A 500 g copper pot (specific heat capacity $=385$ J kg$^{-1}$ °C$^{-1}$) cools from 95 °C to 25 °C. Find the energy it releases.',
   r'$Q=0.500\times385\times(95-25)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E),
   r'$Q=0.500\times385\times(95-25)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E))

S2(1, 2, r'把 8.4 kJ 的能量供給 400 g 的水。假設沒有熱散失，求水溫的上升。' + WATER,
   r'8.4 kJ of energy is supplied to 400 g of water. Assuming no heat loss, find the rise in water temperature. ' + WATER_E,
   r'$\Delta T=\dfrac{8.4\times10^{3}}{0.400\times4200}$ \quad 1M\\$=%s$ °C \quad 1A' % sf(8.4e3 / (0.4 * CW), 2),
   r'$\Delta T=\dfrac{8.4\times10^{3}}{0.400\times4200}$ \quad 1M\\$=%s$ °C \quad 1A' % sf(8.4e3 / (0.4 * CW), 2))

S2(1, 2, r'600 g 的某液體（比熱容量 = 2500 J kg$^{-1}$ °C$^{-1}$）吸收了 30 kJ 的能量。假設沒有熱散失，求液體的溫度上升。',
   r'600 g of a liquid (specific heat capacity $=2500$ J kg$^{-1}$ °C$^{-1}$) absorbs 30 kJ of energy. Assuming no heat loss, find the temperature rise of the liquid.',
   r'$\Delta T=\dfrac{30\times10^{3}}{0.600\times2500}$ \quad 1M\\$=%s$ °C \quad 1A' % g(30e3 / 1500),
   r'$\Delta T=\dfrac{30\times10^{3}}{0.600\times2500}$ \quad 1M\\$=%s$ °C \quad 1A' % g(30e3 / 1500))

dT = 0.252e6 / (1.5 * CW)
S2(2, 2, r'1.5 L、22 °C 的水吸收了 0.252 MJ 的能量。假設沒有熱散失，求水的末溫。（1 L 水的質量 = 1 kg）' + WATER,
   r'1.5 L of water at 22 °C absorbs 0.252 MJ of energy. Assuming no heat loss, find the final temperature of the water. (Mass of 1 L of water $=1$ kg) ' + WATER_E,
   r'$\Delta T=\dfrac{0.252\times10^{6}}{1.5\times4200}=%s$ °C \quad 1M\\末溫 $=22+%s=%s$ °C \quad 1A' % (g(dT), g(dT), g(22 + dT)),
   r'$\Delta T=\dfrac{0.252\times10^{6}}{1.5\times4200}=%s$ °C \quad 1M\\Final temperature $=22+%s=%s$ °C \quad 1A' % (g(dT), g(dT), g(22 + dT)))

S2(2, 2, r'2.6 kJ 的能量使一些鉛（比熱容量 = 130 J kg$^{-1}$ °C$^{-1}$）的溫度上升 40 °C。假設沒有熱散失，求鉛的質量，答案以 g 表示。',
   r'2.6 kJ of energy raises the temperature of some lead (specific heat capacity $=130$ J kg$^{-1}$ °C$^{-1}$) by 40 °C. Assuming no heat loss, find the mass of the lead in g.',
   r'$m=\dfrac{2.6\times10^{3}}{130\times40}=%s$ kg \quad 1M\\$=%s$ g \quad 1A' % (g(2.6e3 / 5200), g(2.6e3 / 5200 * 1000)),
   r'$m=\dfrac{2.6\times10^{3}}{130\times40}=%s$ kg \quad 1M\\$=%s$ g \quad 1A' % (g(2.6e3 / 5200), g(2.6e3 / 5200 * 1000)))

m8 = 250 * 0.92 / 1000
E8 = m8 * 2000 * 150
S2(2, 3, r'把 250 cm$^{3}$ 的食油由 25 °C 加熱至 175 °C。食油的密度為 0.92 g cm$^{-3}$，比熱容量為 2000 J kg$^{-1}$ °C$^{-1}$。求食油吸收的能量。',
   r'250 cm$^{3}$ of cooking oil is heated from 25 °C to 175 °C. The density of the oil is 0.92 g cm$^{-3}$ and its specific heat capacity is 2000 J kg$^{-1}$ °C$^{-1}$. Find the energy absorbed by the oil.',
   r'$m=250\times0.92=230$ g $=0.230$ kg \quad 1M\\$Q=0.230\times2000\times(175-25)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E8),
   r'$m=250\times0.92=230$ g $=0.230$ kg \quad 1M\\$Q=0.230\times2000\times(175-25)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E8), lines=4)

c9 = 3.36e3 / (0.120 * 14)
S2(2, 3, r'120 g 的某液體吸收了 3.36 kJ 的能量後，溫度上升了 14 K。求液體的比熱容量，答案分別以 J kg$^{-1}$ K$^{-1}$ 及 J g$^{-1}$ K$^{-1}$ 表示。',
   r'120 g of a liquid absorbs 3.36 kJ of energy and its temperature rises by 14 K. Find the specific heat capacity of the liquid in J kg$^{-1}$ K$^{-1}$ and in J g$^{-1}$ K$^{-1}$.',
   r'$c=\dfrac{3.36\times10^{3}}{0.120\times14}$ \quad 1M\\$=%s$ J kg$^{-1}$ K$^{-1}$ \quad 1A\\$=%s$ J g$^{-1}$ K$^{-1}$ \quad 1A' % (g(c9), sf(c9 / 1000, 2)),
   r'$c=\dfrac{3.36\times10^{3}}{0.120\times14}$ \quad 1M\\$=%s$ J kg$^{-1}$ K$^{-1}$ \quad 1A\\$=%s$ J g$^{-1}$ K$^{-1}$ \quad 1A' % (g(c9), sf(c9 / 1000, 2)), lines=4)

t10 = 25 + 9.2e3 / (0.20 * 460)
S2(2, 2, r'一個 0.20 kg 的鋼球（比熱容量 = 460 J kg$^{-1}$ °C$^{-1}$）冷卻至 25 °C，期間放出 9.2 kJ 的能量。求鋼球的初溫。',
   r'A 0.20 kg steel ball (specific heat capacity $=460$ J kg$^{-1}$ °C$^{-1}$) cools to 25 °C, releasing 9.2 kJ of energy. Find the initial temperature of the ball.',
   r'$\Delta T=\dfrac{9.2\times10^{3}}{0.20\times460}=%s$ °C \quad 1M\\初溫 $=25+%s=%s$ °C \quad 1A' % (g(t10 - 25), g(t10 - 25), g(t10)),
   r'$\Delta T=\dfrac{9.2\times10^{3}}{0.20\times460}=%s$ °C \quad 1M\\Initial temperature $=25+%s=%s$ °C \quad 1A' % (g(t10 - 25), g(t10 - 25), g(t10)))

dp = 4.0 * CW / 2200
S2(2, 2, r'把相同的能量分別供給質量相同的水和石蠟（比熱容量 = 2200 J kg$^{-1}$ °C$^{-1}$）。水的溫度上升 4.0 °C，求石蠟的溫度上升。假設沒有熱散失。' + WATER,
   r'The same energy is supplied separately to equal masses of water and paraffin wax (specific heat capacity $=2200$ J kg$^{-1}$ °C$^{-1}$). The temperature of the water rises by 4.0 °C. Find the temperature rise of the paraffin wax. Assume no heat loss. ' + WATER_E,
   r'$\Delta T\propto\dfrac{1}{c}$：$\Delta T=4.0\times\dfrac{4200}{2200}$ \quad 1M\\$=%s$ °C \quad 1A' % sf(dp, 3),
   r'$\Delta T\propto\dfrac{1}{c}$: $\Delta T=4.0\times\dfrac{4200}{2200}$ \quad 1M\\$=%s$ °C \quad 1A' % sf(dp, 3))

E12 = (1.0 * 900 + 2.0 * CW) * 80
S2(3, 3, r'一個 1.0 kg 的鋁煲（比熱容量 = 900 J kg$^{-1}$ °C$^{-1}$）盛有 2.0 kg 的水，兩者初溫都是 20 °C。求把煲和水一同加熱至 100 °C 所需的能量。假設沒有熱散失。' + WATER,
   r'A 1.0 kg aluminium pot (specific heat capacity $=900$ J kg$^{-1}$ °C$^{-1}$) contains 2.0 kg of water, both initially at 20 °C. Find the energy needed to heat the pot and the water together to 100 °C. Assume no heat loss. ' + WATER_E,
   r'煲：$1.0\times900\times80=%s$ J \quad 1M\\水：$2.0\times4200\times80=%s$ J \quad 1M\\總能量 $=%s$ J \quad 1A' % (sci(72000, 2), sci(672000), sci(E12)),
   r'Pot: $1.0\times900\times80=%s$ J \quad 1M\\Water: $2.0\times4200\times80=%s$ J \quad 1M\\Total $=%s$ J \quad 1A' % (sci(72000, 2), sci(672000), sci(E12)), lines=4)

d13 = 6 * 2.5 / 1.5
S2(3, 3, r'供給能量 $E$ 給 0.40 kg 的某液體，溫度上升 6.0 °C。若把 $2.5E$ 的能量供給 0.60 kg 的同一液體，溫度上升多少？假設沒有熱散失。',
   r'When energy $E$ is supplied to 0.40 kg of a liquid, its temperature rises by 6.0 °C. If energy $2.5E$ is supplied to 0.60 kg of the same liquid, what is the temperature rise? Assume no heat loss.',
   r'$\Delta T\propto\dfrac{Q}{m}$ \quad 1M\\$\Delta T=6.0\times2.5\times\dfrac{0.40}{0.60}$ \quad 1M\\$=%s$ °C \quad 1A' % sf(d13, 2),
   r'$\Delta T\propto\dfrac{Q}{m}$ \quad 1M\\$\Delta T=6.0\times2.5\times\dfrac{0.40}{0.60}$ \quad 1M\\$=%s$ °C \quad 1A' % sf(d13, 2), lines=4)


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('hc', 'MC'): 17, ('hc', 'SQ'): 10, ('hc', 'S'): 7,
                           ('shc', 'MC'): 33, ('shc', 'SQ'): 20, ('shc', 'S'): 13}), cnt
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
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
