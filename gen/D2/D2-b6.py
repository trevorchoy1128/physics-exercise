# D2 新題：電功率／串聯與並聯電阻（批次 D2-b6）
# focus：以電功率、選公式及燈泡亮度比較為主。
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {
    'power': {'zh': '電功率', 'en': 'Electrical power'},
    'network': {'zh': '串聯與並聯電阻', 'en': 'Series and parallel resistors'},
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
    """科學記數：a\\times10^{b}（不含 $），四捨五入。"""
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(float('%.12g' % (x / 10 ** e)))).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if abs(m) >= 10:
        e += 1
        m = Decimal(repr(float('%.12g' % (x / 10 ** e)))).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (str(m), e)


def fm(s, **k):
    """以 <<名>> 代入數值，避免 LaTeX 大括號與 format 衝突。"""
    for a, b in k.items():
        s = s.replace('<<' + a + '>>', str(b))
    assert '<<' not in s, s
    return s


OM = r'$\Omega$'


# ---------------- 題目建構 ----------------
CHECK = []


def mcn(diff, topic, zh, en, cor, wrong, unit, why_zh, why_en, n=3, fmt=None, **kw):
    """數值選項：由小至大排列，答案字母自動找出。"""
    f = fmt or (lambda v: sf(v, n))
    vals = [cor] + list(wrong)
    vals.sort()
    opts = [f(v) + ((' ' + unit) if unit else '') for v in vals]
    cs = f(cor) + ((' ' + unit) if unit else '')
    let = 'ABCD'[opts.index(cs)]
    CHECK.append((opts, cs, let))
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'opts': opts, 'answer': let,
         'why_zh': why_zh, 'why_en': why_en}
    d.update(kw)
    return d


def mct(diff, topic, zh, en, opts_zh, opts_en, ans, why_zh, why_en, **kw):
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': ans,
         'why_zh': why_zh, 'why_en': why_en}
    if opts_en is None:
        d['opts'] = opts_zh
    else:
        d['opts_zh'] = opts_zh
        d['opts_en'] = opts_en
    d.update(kw)
    return d


def sq(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, topic, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


# ---------------- 電路圖（circuitikz，HKDSE 符號） ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def ohm(v):
    return r'$%s\,\Omega$' % v


def el(kind, a, b, lab=None, side='l'):
    k = {'R': 'R', 'L': 'lamp', 'B': 'battery1', 'A': 'rmeter,t=A', 'V': 'rmeter,t=V', 'S': 'nos'}[kind]
    opt = k + ((',%s={%s}' % (side, lab)) if lab else '')
    return r'\draw (%g,%g) to[%s] (%g,%g);' % (a[0], a[1], opt, b[0], b[1])


def W(*p):
    return r'\draw ' + ' -- '.join('(%g,%g)' % q for q in p) + ';'


def dots(*p):
    return ''.join(r'\fill (%g,%g) circle (1.5pt);' % q for q in p)


def term(p, lab, pos='left'):
    return r'\draw[fill=white] (%g,%g) circle (2pt); \node[%s] at (%g,%g) {%s};' % (p[0], p[1], pos, p[0], p[1], lab)


def lab(p, t, pos='above'):
    return r'\node[%s] at (%g,%g) {%s};' % (pos, p[0], p[1], t)


def C(*body):
    return PIC + ''.join(body) + END


def bat_bottom(x1, x2, y, label=None):
    """底部電池（左至右）。"""
    return el('B', (x1, y), (x2, y), label, 'l_')


def loop(x1, x2, y0, y1, top, label=None):
    """矩形迴路：底部電池，左右導線，頂部由 top 字串負責 (x1,y1)→(x2,y1)。"""
    xm = (x1 + x2) / 2
    return (W((x1, y1), (x1, y0), (xm - 0.6, y0)) + el('B', (xm - 0.6, y0), (xm + 0.6, y0), label, 'l_') +
            W((xm + 0.6, y0), (x2, y0), (x2, y1)) + top)


def par2(x1, x2, y, dy, top, bot):
    """(x1,y)–(x2,y) 之間兩條並聯支路；top/bot = (kind, label) 或字串（自訂）。"""
    t = W((x1, y + dy), (x1, y - dy)) + W((x2, y + dy), (x2, y - dy))
    for yy, e, side in ((y + dy, top, 'l'), (y - dy, bot, 'l_')):
        if isinstance(e, str):
            t += e
        else:
            t += el(e[0], (x1, yy), (x2, yy), e[1], side)
    return t + dots((x1, y), (x2, y))


# ---------------- 線圖 ----------------
def grid_axes(nx, ny, cell, xlab, ylab, xt, yt, xstep=1, ystep=1):
    """正方形方格：nx×ny 格，每格 cell cm；xt/yt 為每 xstep/ystep 格的刻度文字（由 0 起）。"""
    Wd, Ht = nx * cell, ny * cell
    t = r'\draw[gray!45,very thin,step=%gcm] (0,0) grid (%g,%g);' % (cell, Wd, Ht)
    t += r'\draw[->] (0,0) -- (%g,0) node[right] {%s};' % (Wd + 0.4, xlab)
    t += r'\draw[->] (0,0) -- (0,%g) node[above] {%s};' % (Ht + 0.4, ylab)
    for i, s_ in enumerate(xt):
        x = i * xstep * cell
        if i == 0:
            continue
        t += r'\draw (%g,0) -- (%g,-0.08); \node[below,font=\footnotesize] at (%g,-0.05) {%s};' % (x, x, x, s_)
    for j, s_ in enumerate(yt):
        y = j * ystep * cell
        if j == 0:
            continue
        t += r'\draw (0,%g) -- (-0.08,%g); \node[left,font=\footnotesize] at (-0.05,%g) {%s};' % (y, y, y, s_)
    t += r'\node[below left,font=\footnotesize] at (0,0) {0};'
    return t


Q = []

# =====================================================================
# 電功率 MC（33）：易 10、中 16、難 7
# =====================================================================
TP = 'power'

def f_series2(a, b, batt, ka='R', kb='R'):
    return C(loop(0, 5, 0, 2, el(ka, (0, 2), (2.5, 2), a) + el(kb, (2.5, 2), (5, 2), b), batt))


# ---- 易 ----
V, I = 24, 1.25
Q.append(mcn(1, TP,
    fm(r'一枝電烙鐵接到 <<V>> V 的電源時，流經它的電流為 <<I>> A。電烙鐵的功率是多少？', V=V, I=I),
    fm(r'A soldering iron draws a current of <<I>> A when connected to a <<V>> V supply. What is the power of the soldering iron?', V=V, I=I),
    V * I, [V / I, I * I * V, V * V], 'W',
    fm(r'$P=VI=<<V>>\times<<I>>=<<P>>$ W。19.2 W 是誤用 $V/I$（那是電阻）；37.5 W 是誤用 $I^2V$；576 W 是誤把 $V^2$ 當作功率。', V=V, I=I, P=sf(V * I)),
    fm(r'$P=VI=<<V>>\times<<I>>=<<P>>$ W. 19.2 W comes from $V/I$ (that is the resistance); 37.5 W from the wrong formula $I^2V$; 576 W from taking $V^2$ as the power.', V=V, I=I, P=sf(V * I))))

V, Pw = 220, 40
Q.append(mcn(1, TP,
    fm(r'一枝熱熔膠槍標有「<<V>> V，<<P>> W」。熱熔膠槍正常運作時，流經它的電流是多少？', V=V, P=Pw),
    fm(r'A hot glue gun is rated “<<V>> V, <<P>> W”. What is the current through it when it works normally?', V=V, P=Pw),
    Pw / V, [math.sqrt(Pw / V), V / Pw, V * Pw], 'A',
    fm(r'$I=\dfrac{P}{V}=\dfrac{<<P>>}{<<V>>}=<<I>>$ A。5.50 A 是把公式倒轉（$V/P$）；0.426 A 是誤用 $P=I^2V$；8800 A 是把 $P$ 和 $V$ 相乘。', V=V, P=Pw, I=sf(Pw / V)),
    fm(r'$I=\dfrac{P}{V}=\dfrac{<<P>>}{<<V>>}=<<I>>$ A. 5.50 A inverts the formula ($V/P$); 0.426 A uses the wrong formula $P=I^2V$; 8800 A multiplies $P$ by $V$.', V=V, P=Pw, I=sf(Pw / V))))

R, I = 47, 0.30
Q.append(mcn(1, TP,
    fm(r'電路板上一個 <<R>> <<O>> 的電阻器載有 <<I>> A 的電流。電阻器消耗的功率是多少？', R=R, I=sf(I, 2), O=OM),
    fm(r'A <<R>> <<O>> resistor on a circuit board carries a current of <<I>> A. What is the power dissipated in the resistor?', R=R, I=sf(I, 2), O=OM),
    I * I * R, [I * I / R, I * R, R / I], 'W',
    fm(r'$P=I^2R=<<I>>^2\times<<R>>=<<P>>$ W。14.1 W 是漏了平方（$IR$ 其實是電阻器兩端的電壓）；157 W 是 $R/I$；0.00191 W 是 $I^2/R$。', I=sf(I, 2), R=R, P=sf(I * I * R)),
    fm(r'$P=I^2R=<<I>>^2\times<<R>>=<<P>>$ W. 14.1 W forgets to square the current ($IR$ is actually the voltage across the resistor); 157 W is $R/I$; 0.00191 W is $I^2/R$.', I=sf(I, 2), R=R, P=sf(I * I * R))))

Q.append(mct(1, TP,
    r'下列哪一個單位與功率的單位瓦特 (W) 相同？',
    r'Which of the following units is equivalent to the watt (W), the unit of power?',
    ['J s', r'A $\Omega$', 'V A', r'V A$^{-1}$'], None, 'C',
    r'$P=VI$，所以 1 W = 1 V A。J s 是能量乘時間（應為 J s$^{-1}$）；A $\Omega$ 即 V（電壓的單位）；V A$^{-1}$ 即 $\Omega$（電阻的單位）。',
    r'$P=VI$, so 1 W = 1 V A. J s is energy multiplied by time (it should be J s$^{-1}$); A $\Omega$ is the volt (unit of voltage); V A$^{-1}$ is the ohm (unit of resistance).'))

Pw, tm = 60, 5.0
E = Pw * tm * 60
big = lambda v: ('$' + sci(v) + '$') if v >= 1e4 else sf(v)
Q.append(mcn(1, TP,
    fm(r'一個 <<P>> W 的魚缸電熱器連續開動 <<t>> 分鐘。電熱器在這段時間內放出多少能量？', P=Pw, t=sf(tm, 2)),
    fm(r'A <<P>> W aquarium heater is switched on for <<t>> minutes. How much energy does it give out in this time?', P=Pw, t=sf(tm, 2)),
    E, [Pw / tm, Pw * tm, Pw * tm * 3600], 'J',
    fm(r'$E=Pt=<<P>>\times(<<t>>\times60)=<<E>>$ J。300 J 是忘記把分鐘化為秒；12.0 J 是誤用 $P/t$；$1.08\times10^{6}$ J 是把每分鐘當作 3600 s。', P=Pw, t=sf(tm, 2), E=sci(E)),
    fm(r'$E=Pt=<<P>>\times(<<t>>\times60)=<<E>>$ J. 300 J forgets to change minutes into seconds; 12.0 J uses $P/t$; $1.08\times10^{6}$ J takes 3600 s per minute.', P=Pw, t=sf(tm, 2), E=sci(E)),
    fmt=big))

V, R = 12, 9.6
Q.append(mcn(1, TP,
    fm(r'一個杯墊式暖杯器的發熱元件電阻為 <<R>> <<O>>，接到 <<V>> V 的電源。發熱元件的功率是多少？', R=R, V=V, O=OM),
    fm(r'The heating element of a mug warmer has a resistance of <<R>> <<O>> and is connected to a <<V>> V supply. What is the power of the heating element?', R=R, V=V, O=OM),
    V * V / R, [V / R, R / V, V * R], 'W',
    fm(r'$P=\dfrac{V^2}{R}=\dfrac{<<V>>^2}{<<R>>}=<<P>>$ W。1.25 W 其實是電流 $V/R$（單位應為 A）；0.800 W 是 $R/V$；115 W 是 $VR$。', V=V, R=R, P=sf(V * V / R)),
    fm(r'$P=\dfrac{V^2}{R}=\dfrac{<<V>>^2}{<<R>>}=<<P>>$ W. 1.25 W is really the current $V/R$ (in A); 0.800 W is $R/V$; 115 W is $VR$.', V=V, R=R, P=sf(V * V / R))))

Q.append(mct(1, TP,
    r'一個燈絲燈泡接到電路中。燈泡的亮度取決於下列哪一項？',
    r'A filament lamp is connected in a circuit. The brightness of the lamp depends on which of the following?',
    ['燈泡上所標的額定電壓', '燈泡的電阻', '在一段時間內流經燈泡的電荷量', '燈泡實際消耗的功率'],
    ['the voltage rating marked on the lamp', 'the resistance of the lamp', 'the amount of charge passing through the lamp in a period of time',
     'the power actually consumed by the lamp'], 'D',
    r'燈泡每秒把多少電能轉為光能和熱能，決定它有多亮，即它實際消耗的功率。額定電壓只是設計值，燈泡未必在該電壓下運作；單看電阻或電荷量都不能決定功率（例如電阻大的燈泡在串聯時較亮，在並聯時卻較暗）。',
    r'The brightness depends on how much electrical energy the lamp converts into light and heat per second, i.e. the power it actually consumes. The voltage rating is only a design value and the lamp may not be working at that voltage; resistance or charge alone does not fix the power (e.g. a lamp of larger resistance is brighter in series but dimmer in parallel).'))

Q.append(mct(1, TP,
    r'燈泡 X 接到一個電池組上，正常發亮。現把一個與 X 相同的燈泡 Y 與 X 並聯，接到同一個電池組（內電阻可忽略不計）。X 的亮度有甚麼改變？',
    r'A lamp X is connected to a battery and lights normally. An identical lamp Y is now connected in parallel with X across the same battery (internal resistance negligible). How does the brightness of X change?',
    ['不變', '變暗，亮度減至原來的一半', '變暗，亮度減至原來的四分之一', '變亮'],
    ['unchanged', 'dimmer, half the original brightness', 'dimmer, a quarter of the original brightness', 'brighter'], 'A',
    r'並聯時 X 兩端的電壓仍等於電池組電壓，$P=\dfrac{V^2}{R}$ 不變，所以 X 的亮度不變；改變的只是電池組輸出的總電流（加倍）。把 Y 誤當作與 X 串聯，便會選「變暗」。',
    r'In parallel, the voltage across X is still the battery voltage, so $P=\dfrac{V^2}{R}$ is unchanged and X is as bright as before; only the total current from the battery changes (it doubles). Treating Y as if it were in series with X gives the wrong answer “dimmer”.'))

V, Pw = 5.0, 2.5
Q.append(mcn(1, TP,
    fm(r'一部 USB 小風扇標有「<<V>> V，<<P>> W」。風扇正常運作時，從 USB 插口取用的電流是多少？', V=sf(V, 2), P=sf(Pw, 2)),
    fm(r'A small USB fan is rated “<<V>> V, <<P>> W”. What current does the fan draw from the USB port when it works normally?', V=sf(V, 2), P=sf(Pw, 2)),
    Pw / V, [math.sqrt(Pw / V), V / Pw, V * Pw], 'A',
    fm(r'$I=\dfrac{P}{V}=\dfrac{<<P>>}{<<V>>}=0.500$ A。2.00 A 是 $V/P$；12.5 A 是 $VP$；0.707 A 是誤用 $P=I^2V$。', V=sf(V, 2), P=sf(Pw, 2)),
    fm(r'$I=\dfrac{P}{V}=\dfrac{<<P>>}{<<V>>}=0.500$ A. 2.00 A is $V/P$; 12.5 A is $VP$; 0.707 A uses the wrong formula $P=I^2V$.', V=sf(V, 2), P=sf(Pw, 2))))

V, Pw = 220, 1100
Q.append(mcn(1, TP,
    fm(r'一個電水煲標有「<<V>> V，<<P>> W」。電水煲正常運作時，發熱元件的電阻是多少？', V=V, P=Pw),
    fm(r'An electric kettle is rated “<<V>> V, <<P>> W”. What is the resistance of its heating element when it works normally?', V=V, P=Pw),
    V * V / Pw, [V / Pw, Pw / V, Pw / (Pw / V)], OM,
    fm(r'$R=\dfrac{V^2}{P}=\dfrac{<<V>>^2}{<<P>>}=44.0$ $\Omega$。5.00 $\Omega$ 其實是電流 $P/V$（單位應為 A）；0.200 $\Omega$ 是 $V/P$；220 $\Omega$ 是先求得 $I=5.00$ A 後誤用 $R=P/I$。', V=V, P=Pw),
    fm(r'$R=\dfrac{V^2}{P}=\dfrac{<<V>>^2}{<<P>>}=44.0$ $\Omega$. 5.00 $\Omega$ is really the current $P/V$ (in A); 0.200 $\Omega$ is $V/P$; 220 $\Omega$ comes from finding $I=5.00$ A and then wrongly using $R=P/I$.', V=V, P=Pw)))

# ---- 中 ----
Q.append(mct(2, TP,
    r'一個暖菜板的發熱元件接到一個可調電源。電源電壓為 $V$ 時，發熱元件的功率為 $P$。若把電源電壓調高至 $3V$，發熱元件的功率變為多少？假設發熱元件的電阻保持不變。',
    r'The heating element of a food warming plate is connected to an adjustable supply. When the supply voltage is $V$, the power of the element is $P$. The supply voltage is raised to $3V$. What is the new power of the element? Assume its resistance stays constant.',
    [r'$\dfrac{P}{9}$', r'$3P$', r'$6P$', r'$9P$'], None, 'D',
    r'電阻不變，用 $P=\dfrac{V^2}{R}$：電壓變為 3 倍，功率變為 $3^2=9$ 倍，即 $9P$。$3P$ 是以為功率與電壓成正比（忘記電流也同時增至 3 倍）；$\dfrac{P}{9}$ 是把關係倒轉。',
    r'With $R$ constant, use $P=\dfrac{V^2}{R}$: the voltage becomes 3 times, so the power becomes $3^2=9$ times, i.e. $9P$. $3P$ assumes power is proportional to voltage (forgetting that the current also triples); $\dfrac{P}{9}$ inverts the relation.'))

Q.append(mct(2, TP,
    r'流經一個定值電阻器的電流增加了 20\%。電阻器消耗的功率增加了百分之幾？',
    r'The current through a fixed resistor increases by 20\%. By what percentage does the power dissipated in the resistor increase?',
    ['20%', '40%', '44%', '120%'], None, 'C',
    r'$P=I^2R$，$R$ 不變。新功率 $=(1.2)^2P=1.44P$，即增加 44\%。20\% 是以為 $P\propto I$；40\% 是把 20\% 乘 2 而沒有真正平方；120\% 是把新電流的百分比當作增幅。',
    r'$P=I^2R$ with $R$ constant. New power $=(1.2)^2P=1.44P$, an increase of 44\%. 20\% assumes $P\propto I$; 40\% doubles 20\% instead of squaring 1.2; 120\% mistakes the new current percentage for the increase.'))

Q.append(mct(2, TP,
    r'三個電阻器的電阻分別為 2 $\Omega$、4 $\Omega$ 和 8 $\Omega$。先把它們串聯後接到一個電源，然後改為把它們並聯後接到同一個電源（內電阻可忽略不計）。在每種接法中，哪個電阻器消耗的功率最大？',
    r'Three resistors of resistances 2 $\Omega$, 4 $\Omega$ and 8 $\Omega$ are first connected in series to a power supply, and then connected in parallel to the same supply (internal resistance negligible). In each arrangement, which resistor dissipates the greatest power?',
    [r'串聯時：8 $\Omega$；並聯時：2 $\Omega$', r'串聯時：8 $\Omega$；並聯時：8 $\Omega$', r'串聯時：2 $\Omega$；並聯時：2 $\Omega$', r'串聯時：2 $\Omega$；並聯時：8 $\Omega$'],
    [r'series: 8 $\Omega$; parallel: 2 $\Omega$', r'series: 8 $\Omega$; parallel: 8 $\Omega$', r'series: 2 $\Omega$; parallel: 2 $\Omega$', r'series: 2 $\Omega$; parallel: 8 $\Omega$'], 'A',
    r'串聯時各電阻器的電流相同，用 $P=I^2R$：電阻最大的 8 $\Omega$ 功率最大。並聯時各電阻器兩端的電壓相同，用 $P=\dfrac{V^2}{R}$：電阻最小的 2 $\Omega$ 功率最大。只用一條公式判斷兩種接法，便會選 B 或 C。',
    r'In series the current is the same in each resistor, so use $P=I^2R$: the largest resistance, 8 $\Omega$, has the greatest power. In parallel the voltage is the same across each, so use $P=\dfrac{V^2}{R}$: the smallest resistance, 2 $\Omega$, has the greatest power. Using only one formula for both arrangements leads to B or C.'))

Vr, Pr, I = 9.0, 2.7, 0.20
R = Vr * Vr / Pr
Q.append(mcn(2, TP,
    fm(r'一個燈泡標有「<<V>> V，<<P>> W」。把它接到另一電路後，量得流經燈泡的電流為 <<I>> A。假設燈泡的電阻保持不變，燈泡此時的功率是多少？', V=sf(Vr, 2), P=sf(Pr, 2), I=sf(I, 2)),
    fm(r'A lamp is rated “<<V>> V, <<P>> W”. It is connected in another circuit and the current through it is found to be <<I>> A. Assuming the resistance of the lamp stays constant, what is the power of the lamp now?', V=sf(Vr, 2), P=sf(Pr, 2), I=sf(I, 2)),
    I * I * R, [Vr * I, Pr * I, I * R], 'W',
    fm(r'$R=\dfrac{V^2}{P}=\dfrac{<<V>>^2}{<<P>>}=<<R>>$ $\Omega$，$P=I^2R=<<I>>^2\times<<R>>=1.20$ W。1.80 W 是誤以為燈泡兩端仍是 9.0 V；0.540 W 是把額定功率乘電流；6.00 W 是 $IR$（其實是電壓）。', V=sf(Vr, 2), P=sf(Pr, 2), R=sf(R), I=sf(I, 2)),
    fm(r'$R=\dfrac{V^2}{P}=\dfrac{<<V>>^2}{<<P>>}=<<R>>$ $\Omega$, $P=I^2R=<<I>>^2\times<<R>>=1.20$ W. 1.80 W wrongly assumes the voltage is still 9.0 V; 0.540 W multiplies the rated power by the current; 6.00 W is $IR$ (actually a voltage).', V=sf(Vr, 2), P=sf(Pr, 2), R=sf(R), I=sf(I, 2))))

f16 = C(loop(0, 6.4, 0, 2.6,
    el('L', (0, 2.6), (2.2, 2.6), 'W') + W((2.2, 2.6), (2.6, 2.6)) +
    par2(2.6, 6.4, 2.6, 0.8, ('L', 'X'), el('L', (2.6, 1.8), (4.5, 1.8), 'Y', 'l_') + el('L', (4.5, 1.8), (6.4, 1.8), 'Z', 'l_'))))
Q.append(mct(2, TP,
    r'四個相同的燈泡 W、X、Y 和 Z 如圖所示接到一個電池組，四個燈泡都亮着。假設各燈泡的電阻相同並保持不變。下列哪一項正確表示燈泡由最亮至最暗的次序？',
    r'Four identical lamps W, X, Y and Z are connected to a battery as shown, and all of them light up. Assume that the lamps have the same constant resistance. Which of the following correctly shows the order of the lamps from the brightest to the dimmest?',
    ['W > X > Y = Z', 'X > W > Y = Z', 'W > Y = Z > X', 'W = X > Y = Z'], None, 'A', fig=f16,
    why_zh=r'設每個燈泡電阻為 $R$。X 支路電阻為 $R$，Y–Z 支路為 $2R$，兩支路的電壓相同，所以 $I_X=2I_Y$。W 的電流是兩支路之和 $I_W=I_X+I_Y=3I_Y$。由 $P=I^2R$（電阻相同），電流越大越亮：W > X > Y = Z。選 D 是誤以為 W 和 X 的電流相同。',
    why_en=r'Let each lamp have resistance $R$. Branch X has resistance $R$ and branch Y–Z has $2R$; the voltage across both branches is the same, so $I_X=2I_Y$. The current in W is the sum of the branch currents, $I_W=I_X+I_Y=3I_Y$. By $P=I^2R$ (same $R$), the larger the current, the brighter: W > X > Y = Z. D wrongly assumes W and X carry the same current.'))

R1, R2, V = 3.0, 6.0, 18
I = V / (R1 + R2)
Q.append(mcn(2, TP,
    fm(r'一個 <<a>> <<O>> 的電阻器和一個 <<b>> <<O>> 的電阻器串聯後，接到一個 <<V>> V 的電源（內電阻可忽略不計），如圖所示。<<b>> <<O>> 電阻器消耗的功率是多少？', a=sf(R1, 2), b=sf(R2, 2), V=V, O=OM),
    fm(r'A <<a>> <<O>> resistor and a <<b>> <<O>> resistor are connected in series to an <<V>> V supply (internal resistance negligible), as shown. What is the power dissipated in the <<b>> <<O>> resistor?', a=sf(R1, 2), b=sf(R2, 2), V=V, O=OM),
    I * I * R2, [V * V / R2, I * I * R1, V * I], 'W',
    fm(r'$I=\dfrac{18}{3.0+6.0}=2.0$ A，$P=I^2R=2.0^2\times6.0=24.0$ W。54.0 W 是誤把整個 18 V 當作 6.0 $\Omega$ 兩端的電壓（$V^2/R$ 中的 $V$ 必須是該電阻器兩端的電壓）；12.0 W 是 3.0 $\Omega$ 電阻器的功率；36.0 W 是電路的總功率。'),
    fm(r'$I=\dfrac{18}{3.0+6.0}=2.0$ A, $P=I^2R=2.0^2\times6.0=24.0$ W. 54.0 W wrongly takes the whole 18 V as the voltage across the 6.0 $\Omega$ resistor (the $V$ in $V^2/R$ must be the voltage across that resistor); 12.0 W is the power of the 3.0 $\Omega$ resistor; 36.0 W is the total power.'),
    fig=f_series2(ohm('3.0'), ohm('6.0'), '18 V')))

Q.append(mct(2, TP,
    r'考慮以下有關電功率的敘述：\par (1) 兩個電阻器串聯時，電阻較大的一個消耗較多功率。\par (2) 兩條材料和長度相同的發熱線接到同一個電源時，較粗的一條功率較大。\par (3) 一個標有「220 V，2000 W」的電暖爐的電阻比一個標有「220 V，1000 W」的電暖爐大。\par 哪些敘述是正確的？',
    r'Consider the following statements about electrical power:\par (1) When two resistors are connected in series, the one with the larger resistance dissipates more power.\par (2) When two heating wires of the same material and length are connected to the same supply, the thicker one has a greater power.\par (3) A heater rated “220 V, 2000 W” has a larger resistance than a heater rated “220 V, 1000 W”.\par Which of the statements are correct?',
    ['只有 (1)', '只有 (3)', '只有 (1) 和 (2)', '只有 (2) 和 (3)'], ['(1) only', '(3) only', '(1) and (2) only', '(2) and (3) only'], 'C',
    r'(1) 對：串聯電流相同，$P=I^2R$。(2) 對：較粗即截面積較大，電阻較小；電壓相同時 $P=\dfrac{V^2}{R}$ 較大。(3) 錯：$R=\dfrac{V^2}{P}$，額定電壓相同時，功率較大的電阻較小（2000 W 的為 24.2 $\Omega$，1000 W 的為 48.4 $\Omega$）。',
    r'(1) Correct: same current in series, $P=I^2R$. (2) Correct: thicker means larger cross-sectional area and smaller resistance; with the same voltage, $P=\dfrac{V^2}{R}$ is larger. (3) Wrong: $R=\dfrac{V^2}{P}$, so for the same rated voltage the higher power heater has the smaller resistance (24.2 $\Omega$ for 2000 W, 48.4 $\Omega$ for 1000 W).'))

Pw, m, T1, T2, c = 2000, 1.5, 20, 100, 4200
E = m * c * (T2 - T1)
Q.append(mcn(2, TP,
    fm(r'一個 2.0 kW 的電水煲盛有 <<m>> kg 的水，水温為 <<a>> °C。估算把水加熱至 <<b>> °C 所需的最短時間。水的比熱容量為 4200 J kg$^{-1}$ °C$^{-1}$，假設發熱元件放出的能量全部轉移到水。', m=sf(m, 2), a=T1, b=T2),
    fm(r'A 2.0 kW electric kettle holds <<m>> kg of water at <<a>> °C. Estimate the minimum time needed to heat the water to <<b>> °C. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$. Assume all the energy given out by the heating element goes to the water.', m=sf(m, 2), a=T1, b=T2),
    E / Pw, [m * c * T2 / Pw, E / Pw / 60, E / Pw / 1000], 's',
    fm(r'$E=mc\Delta T=<<m>>\times4200\times(<<b>>-<<a>>)=<<E>>$ J，$t=\dfrac{E}{P}=\dfrac{<<E>>}{2000}=252$ s。315 s 是把温度變化當作 100 °C；4.20 s 是把以分鐘為單位的答案 4.20 min 誤當作秒；0.252 s 是忘記 2.0 kW = 2000 W。', m=sf(m, 2), a=T1, b=T2, E=sci(E)),
    fm(r'$E=mc\Delta T=<<m>>\times4200\times(<<b>>-<<a>>)=<<E>>$ J, $t=\dfrac{E}{P}=\dfrac{<<E>>}{2000}=252$ s. 315 s takes the temperature change as 100 °C; 4.20 s is the answer in minutes (4.20 min) mistaken for seconds; 0.252 s forgets that 2.0 kW = 2000 W.', m=sf(m, 2), a=T1, b=T2, E=sci(E))))

Pw, V, tm = 3.0, 6.0, 2.0
I = Pw / V
Q.append(mcn(2, TP,
    r'一個燈泡接到 6.0 V 的電源時，功率為 3.0 W。在 2.0 分鐘內，有多少電荷流經燈泡？',
    r'A lamp has a power of 3.0 W when connected to a 6.0 V supply. How much charge passes through the lamp in 2.0 minutes?',
    I * tm * 60, [I * tm, Pw * tm * 60, V / Pw * tm * 60], 'C',
    r'$I=\dfrac{P}{V}=\dfrac{3.0}{6.0}=0.50$ A，$Q=It=0.50\times120=60.0$ C。1.00 C 是忘記把分鐘化為秒；360 C 是 $Pt$（那是能量，單位為 J）；240 C 是誤用 $I=V/P=2.0$ A。',
    r'$I=\dfrac{P}{V}=\dfrac{3.0}{6.0}=0.50$ A, $Q=It=0.50\times120=60.0$ C. 1.00 C forgets to convert minutes into seconds; 360 C is $Pt$ (that is energy, in J); 240 C uses the wrong current $I=V/P=2.0$ A.'))

I, Eq = 0.80, 15
Q.append(mcn(2, TP,
    fm(r'流經一個電器的電流為 <<I>> A。每庫侖電荷流經電器時，有 <<E>> J 的電能轉為其他形式的能量。電器的功率是多少？', I=sf(I, 2), E=Eq),
    fm(r'The current through an appliance is <<I>> A. For each coulomb of charge passing through the appliance, <<E>> J of electrical energy is converted into other forms. What is the power of the appliance?', I=sf(I, 2), E=Eq),
    Eq * I, [I / Eq, Eq, Eq / I], 'W',
    fm(r'每庫侖轉移的能量即電器兩端的電壓：$V=15$ V。$P=VI=15\times0.80=12.0$ W。15.0 W 是把「每庫侖的能量」誤當作「每秒的能量」；18.8 W 是 $V/I$；0.0533 W 是 $I/V$。'),
    fm(r'The energy transferred per coulomb is the voltage across the appliance: $V=15$ V. $P=VI=15\times0.80=12.0$ W. 15.0 W confuses “energy per coulomb” with “energy per second”; 18.8 W is $V/I$; 0.0533 W is $I/V$.')))

Q.append(mct(3, TP,
    r'一條均勻的發熱線接到電壓恆定的電源，功率為 $P$。現把它換成另一條材料相同、長度為原來 2 倍、直徑也為原來 2 倍的發熱線，接到同一電源。新發熱線的功率是多少？假設電阻率保持不變。',
    r'A uniform heating wire is connected to a supply of constant voltage and its power is $P$. It is replaced by another wire of the same material whose length is twice the original and whose diameter is also twice the original. The new wire is connected to the same supply. What is its power? Assume the resistivity stays constant.',
    [r'$\dfrac{P}{2}$', r'$P$', r'$2P$', r'$4P$'], None, 'C',
    r'直徑加倍，截面積變為 4 倍。$R=\dfrac{\rho l}{A}$：新電阻 $=\dfrac{2}{4}R=\dfrac{R}{2}$。電壓相同，$P=\dfrac{V^2}{R}$，功率變為 $2P$。選 $P$ 是把直徑加倍當作截面積加倍；選 $\dfrac{P}{2}$ 是用了 $P=I^2R$ 而忽略電流也改變了。',
    r'Doubling the diameter makes the cross-sectional area 4 times. $R=\dfrac{\rho l}{A}$: new resistance $=\dfrac{2}{4}R=\dfrac{R}{2}$. With the same voltage, $P=\dfrac{V^2}{R}$ becomes $2P$. Choosing $P$ treats doubling the diameter as doubling the area; choosing $\dfrac{P}{2}$ uses $P=I^2R$ while ignoring that the current also changes.'))


def mini(ox, tag, curve):
    t = r'\begin{scope}[shift={(%g,0)}]' % ox
    t += r'\draw[->] (0,0) -- (2.1,0) node[below] {$I$}; \draw[->] (0,0) -- (0,2.1) node[left] {$P$};'
    t += r'\node[below left,font=\footnotesize] at (0,0) {0};'
    t += r'\draw[thick] ' + curve + ';'
    t += r'\node at (1.0,-0.65) {%s};' % tag
    return t + r'\end{scope}'


f26 = PIC + (mini(0, 'A', '(0,0) -- (1.8,1.8)') +
             mini(3.0, 'B', '(0,0) .. controls (0.5,1.3) and (1.0,1.6) .. (1.85,1.75)') +
             mini(6.0, 'C', '(0.25,1.85) .. controls (0.45,0.6) and (0.9,0.35) .. (1.9,0.25)') +
             mini(9.0, 'D', '(0,0) parabola (1.7,1.85)')) + END
Q.append(mct(2, TP,
    r'下列哪一幅線圖最能表示一個歐姆導體（電阻保持不變）消耗的功率 $P$ 隨流經它的電流 $I$ 的變化？',
    r'Which of the following graphs best shows how the power $P$ dissipated in an ohmic conductor (constant resistance) varies with the current $I$ through it?',
    ['A', 'B', 'C', 'D'], None, 'D', fig=f26,
    why_zh=r'$P=I^2R$，$R$ 不變，$P$ 與 $I^2$ 成正比，所以 $P$–$I$ 線圖是一條通過原點、向上彎（斜率越來越大）的拋物線，即 D。A 是 $P\propto I$（忘記平方）；B 的斜率越來越小；C 表示 $P$ 隨 $I$ 增加而減少。',
    why_en=r'$P=I^2R$ with $R$ constant, so $P$ is directly proportional to $I^2$. The $P$–$I$ graph is a parabola through the origin curving upwards (increasing slope), i.e. D. A shows $P\propto I$ (forgetting the square); B has a decreasing slope; C shows $P$ decreasing as $I$ increases.'))

Q.append(mct(2, TP,
    r'兩個相同的燈泡 A 和 B 的電阻同為 $R$。A 單獨接到一個 6 V 的電池組；B 則與一個電阻同為 $R$ 的定值電阻器串聯，接到另一個相同的 6 V 電池組。兩個電池組的內電阻均可忽略不計。假設燈泡的電阻保持不變。A 的功率與 B 的功率之比是多少？',
    r'Two identical lamps A and B each have resistance $R$. A alone is connected to a 6 V battery; B is connected in series with a fixed resistor, also of resistance $R$, to another identical 6 V battery. The internal resistances of both batteries are negligible. Assume the lamp resistances stay constant. What is the ratio of the power of A to the power of B?',
    ['1 : 2', '2 : 1', '1 : 4', '4 : 1'], None, 'D',
    r'A 兩端的電壓為 6 V；B 與相同電阻串聯，只分得 3 V。$P=\dfrac{V^2}{R}$，$P_A:P_B=6^2:3^2=4:1$。2 : 1 是以為功率與電壓成正比；1 : 2 和 1 : 4 是把比倒轉。',
    r'The voltage across A is 6 V; B, in series with an equal resistance, gets only 3 V. $P=\dfrac{V^2}{R}$, so $P_A:P_B=6^2:3^2=4:1$. 2 : 1 assumes power is proportional to voltage; 1 : 2 and 1 : 4 invert the ratio.'))

V, P1, P2 = 220, 800, 1200
R1, R2 = V * V / P1, V * V / P2
Q.append(mcn(2, TP,
    r'兩個電暖爐分別標有「220 V，800 W」和「220 V，1200 W」，把它們並聯後接到 220 V 的電源。電源供應的總電流是多少？假設發熱元件的電阻保持不變。',
    r'Two heaters are rated “220 V, 800 W” and “220 V, 1200 W” respectively. They are connected in parallel to a 220 V supply. What is the total current drawn from the supply? Assume the resistances of the heating elements stay constant.',
    (P1 + P2) / V, [P1 / V, P2 / V, V / (R1 + R2)], 'A',
    r'並聯時每個電暖爐兩端均為 220 V，都在額定功率下運作，總功率 = 800 + 1200 = 2000 W。$I=\dfrac{P}{V}=\dfrac{2000}{220}=9.09$ A。3.64 A 和 5.45 A 只是其中一個電暖爐的電流；2.18 A 是把兩者當作串聯。',
    r'In parallel each heater has 220 V across it and works at its rated power, so the total power = 800 + 1200 = 2000 W. $I=\dfrac{P}{V}=\dfrac{2000}{220}=9.09$ A. 3.64 A and 5.45 A are the currents of only one heater; 2.18 A treats the heaters as being in series.'))

f31 = C(loop(0, 6.4, 0, 2.6,
    el('L', (0, 2.6), (2.2, 2.6), 'X') + W((2.2, 2.6), (2.6, 2.6)) +
    par2(2.6, 6.4, 2.6, 0.8, ('L', 'Y'), el('S', (2.6, 1.8), (4.5, 1.8), 'S', 'l_') + el('L', (4.5, 1.8), (6.4, 1.8), 'Z', 'l_'))))
Q.append(mct(3, TP,
    r'三個相同的燈泡 X、Y、Z 和開關 S 如圖所示接到一個電池組（內電阻可忽略不計）。最初 S 斷開，X 和 Y 都亮着。現把 S 閉合，X 和 Y 的亮度有甚麼改變？',
    r'Three identical lamps X, Y, Z and a switch S are connected to a battery (internal resistance negligible) as shown. Initially S is open and X and Y are both lit. S is now closed. How does the brightness of X and of Y change?',
    ['X 不變，Y 變暗', 'X 和 Y 都變亮', 'X 變亮，Y 變暗', 'X 變暗，Y 變亮'],
    ['X unchanged, Y dimmer', 'X and Y both brighter', 'X brighter, Y dimmer', 'X dimmer, Y brighter'], 'C', fig=f31,
    why_zh=r'S 閉合後 Z 與 Y 並聯，該部分的電阻由 $R$ 減至 $\dfrac{R}{2}$，總電阻減少，流經 X 的電流增加，X 變亮。X 分得的電壓增加，所以並聯部分（Y）兩端的電壓減少，由 $P=\dfrac{V^2}{R}$，Y 變暗。選 A 是誤以為 X 的電流不受影響。',
    why_en=r'When S closes, Z is in parallel with Y and that part’s resistance drops from $R$ to $\dfrac{R}{2}$. The total resistance decreases, so the current through X increases and X becomes brighter. X now takes a larger share of the voltage, so the voltage across the parallel part (Y) decreases; by $P=\dfrac{V^2}{R}$, Y becomes dimmer. A wrongly assumes the current in X is unaffected.'))

f32 = C(loop(0, 5.6, 0, 2.4,
    par2(0, 5.6, 2.4, 0.8, ('L', 'X'), el('L', (0, 1.6), (2.8, 1.6), 'Y', 'l_') + el('L', (2.8, 1.6), (5.6, 1.6), 'Z', 'l_'))))
Q.append(mct(2, TP,
    r'三個燈泡 X、Y 和 Z 如圖所示接到一個電池組（內電阻可忽略不計），三個燈泡都亮着。Y 的燈絲突然燒斷。X 和 Z 會有甚麼變化？',
    r'Three lamps X, Y and Z are connected to a battery (internal resistance negligible) as shown, and all three are lit. The filament of Y suddenly breaks. What happens to X and Z?',
    ['X 變亮，Z 熄滅', 'X 亮度不變，Z 變亮', 'X 熄滅，Z 亮度不變', 'X 亮度不變，Z 熄滅'],
    ['X becomes brighter, Z goes out', 'X stays the same, Z becomes brighter', 'X goes out, Z stays the same', 'X stays the same, Z goes out'], 'D', fig=f32,
    why_zh=r'Y 燒斷後，Y–Z 支路斷開，沒有電流流經 Z，Z 熄滅。X 直接接在電池組兩端，電壓仍等於電池組電壓，$P=\dfrac{V^2}{R}$ 不變，亮度不變。選 A 是誤以為原本流經 Y–Z 的電流會轉往 X 令 X 變亮。',
    why_en=r'When Y breaks, the Y–Z branch is open, so no current flows through Z and Z goes out. X is connected directly across the battery, so its voltage is still the battery voltage; $P=\dfrac{V^2}{R}$ is unchanged and so is its brightness. A wrongly assumes the current formerly in Y–Z is diverted into X.'))

# ---- 難 ----
Q.append(mct(3, TP,
    r'燈泡 X 標有「12 V，36 W」，燈泡 Y 標有「12 V，12 W」。把兩個燈泡串聯後接到一個 24 V 的電源（內電阻可忽略不計）。假設燈泡的電阻保持不變。考慮以下敘述：\par (1) 流經 X 的電流等於流經 Y 的電流。\par (2) Y 比 X 亮。\par (3) Y 消耗的功率超過它的額定功率。\par 哪些敘述是正確的？',
    r'Lamp X is rated “12 V, 36 W” and lamp Y is rated “12 V, 12 W”. The two lamps are connected in series to a 24 V supply (internal resistance negligible). Assume the lamp resistances stay constant. Consider the following statements:\par (1) The current through X equals the current through Y.\par (2) Y is brighter than X.\par (3) The power dissipated in Y exceeds its rated power.\par Which of the statements are correct?',
    ['只有 (1)', '只有 (1) 和 (2)', '只有 (2) 和 (3)', '(1)、(2) 和 (3)'], ['(1) only', '(1) and (2) only', '(2) and (3) only', '(1), (2) and (3)'], 'D',
    r'$R_X=\dfrac{12^2}{36}=4$ $\Omega$，$R_Y=\dfrac{12^2}{12}=12$ $\Omega$。串聯電流相同（(1) 對），$I=\dfrac{24}{16}=1.5$ A。$P_X=1.5^2\times4=9$ W，$P_Y=1.5^2\times12=27$ W，Y 較亮（(2) 對），且 27 W 大於 12 W（(3) 對，Y 可能燒壞）。以為電源是 24 V = 12 V + 12 V 所以兩燈都正常，便會漏選 (3)。',
    r'$R_X=\dfrac{12^2}{36}=4$ $\Omega$, $R_Y=\dfrac{12^2}{12}=12$ $\Omega$. In series the current is the same ((1) correct): $I=\dfrac{24}{16}=1.5$ A. $P_X=1.5^2\times4=9$ W and $P_Y=1.5^2\times12=27$ W, so Y is brighter ((2) correct), and 27 W exceeds 12 W ((3) correct, Y may burn out). Thinking 24 V = 12 V + 12 V so both lamps work normally leads to missing (3).'))

RPq, RQq = 12 ** 2 / 24, 6 ** 2 / 6
Vmq = 6.0
Ptq = Vmq ** 2 / RPq + Vmq ** 2 / RQq
assert abs(Ptq - 12) < 1e-9
Q.append(mcn(3, TP,
    r'燈泡 P 標有「12 V，24 W」，燈泡 Q 標有「6 V，6 W」。把兩個燈泡並聯後接到一個可調電源（內電阻可忽略不計），然後逐漸調高電源電壓。假設燈泡的電阻保持不變。在兩個燈泡的功率都不超過各自的額定功率的情況下，兩個燈泡消耗的總功率最大是多少？',
    r'Lamp P is rated “12 V, 24 W” and lamp Q is rated “6 V, 6 W”. The two lamps are connected in parallel to an adjustable supply (internal resistance negligible), and the supply voltage is gradually increased. Assume the lamp resistances stay constant. Without either lamp exceeding its rated power, what is the maximum total power dissipated in the two lamps?',
    Ptq, [Vmq ** 2 / (RPq + RQq), 24 / 2 + 6, 24 + 6], 'W',
    r'$R_P=\dfrac{12^2}{24}=6$ $\Omega$，$R_Q=\dfrac{6^2}{6}=6$ $\Omega$。並聯時兩燈兩端的電壓相同，Q 最多只可承受 6 V，所以電源電壓最大為 6.0 V。此時 Q 的功率為 6 W，P 的功率為 $\dfrac{6.0^2}{6}=6$ W（只是額定功率的四分之一），總功率 $=12.0$ W。30.0 W 是把兩燈的額定功率相加（電源須調至 12 V，Q 會燒壞）；18.0 W 是以為電壓減半時 P 的功率也減半（$12+6$），忘記 $P\propto V^2$；3.00 W 是誤把兩燈當作串聯，用 $\dfrac{6.0^2}{6+6}$。',
    r'$R_P=\dfrac{12^2}{24}=6$ $\Omega$ and $R_Q=\dfrac{6^2}{6}=6$ $\Omega$. In parallel both lamps have the same voltage, and Q can take at most 6 V, so the maximum supply voltage is 6.0 V. Then Q dissipates 6 W and P dissipates $\dfrac{6.0^2}{6}=6$ W (only a quarter of its rating), so the total power $=12.0$ W. 30.0 W adds the two ratings (the supply would have to be 12 V and Q would burn out); 18.0 W assumes halving the voltage halves P’s power ($12+6$), forgetting $P\propto V^2$; 3.00 W wrongly treats the lamps as in series, using $\dfrac{6.0^2}{6+6}$.'))

g = 0.040
Q.append(mcn(3, TP,
    r'一名學生把一個定值電阻器接到可調電源，量度電阻器在不同電壓 $V$ 下消耗的功率 $P$，然後繪畫 $P$ 對 $V^2$ 的線圖，得到一條通過原點的直線，斜率為 0.040 W V$^{-2}$。電阻器的電阻是多少？',
    r'A student connects a fixed resistor to an adjustable supply and measures the power $P$ dissipated in it at different voltages $V$. A graph of $P$ against $V^2$ is a straight line through the origin with slope 0.040 W V$^{-2}$. What is the resistance of the resistor?',
    1 / g, [g, math.sqrt(g), math.sqrt(1 / g)], OM,
    r'$P=\dfrac{V^2}{R}=\dfrac{1}{R}V^2$，所以斜率 $=\dfrac{1}{R}$，$R=\dfrac{1}{0.040}=25.0$ $\Omega$。0.0400 $\Omega$ 是把斜率直接當作電阻；5.00 $\Omega$ 和 0.200 $\Omega$ 是不必要地開了平方根。',
    r'$P=\dfrac{V^2}{R}=\dfrac{1}{R}V^2$, so the slope $=\dfrac{1}{R}$ and $R=\dfrac{1}{0.040}=25.0$ $\Omega$. 0.0400 $\Omega$ takes the slope itself as the resistance; 5.00 $\Omega$ and 0.200 $\Omega$ take unnecessary square roots.'))

V, Pa, Pb = 220, 500, 2000
Ra, Rb = V * V / Pa, V * V / Pb
I = V / (Ra + Rb)
Q.append(mcn(3, TP,
    r'兩個電熱器 X 和 Y 分別標有「220 V，500 W」和「220 V，2000 W」。把它們串聯後接到 220 V 的電源。假設發熱元件的電阻保持不變。X 消耗的功率是多少？',
    r'Two heaters X and Y are rated “220 V, 500 W” and “220 V, 2000 W” respectively. They are connected in series to a 220 V supply. Assume the resistances of the heating elements stay constant. What is the power dissipated in X?',
    I * I * Ra, [I * I * Rb, V * V / (Ra + Rb), Pa], 'W', n=3,
    why_zh=fm(r'$R_X=\dfrac{220^2}{500}=96.8$ $\Omega$，$R_Y=\dfrac{220^2}{2000}=24.2$ $\Omega$。$I=\dfrac{220}{96.8+24.2}=<<I>>$ A，$P_X=I^2R_X=<<P>>$ W。80.0 W 是 Y 的功率；400 W 是兩者的總功率；500 W 是以為 X 仍在額定功率下運作。注意串聯時額定功率較小（電阻較大）的 X 反而消耗較多功率。', I=sf(I), P=sf(I * I * Ra)),
    why_en=fm(r'$R_X=\dfrac{220^2}{500}=96.8$ $\Omega$, $R_Y=\dfrac{220^2}{2000}=24.2$ $\Omega$. $I=\dfrac{220}{96.8+24.2}=<<I>>$ A, $P_X=I^2R_X=<<P>>$ W. 80.0 W is the power of Y; 400 W is the total power; 500 W assumes X still works at its rated power. Note that in series the lower-rated heater X (larger resistance) actually dissipates more power.', I=sf(I), P=sf(I * I * Ra))))

Ra, Rb, Pm = 10, 40, 4.0
Ia, Ib = math.sqrt(Pm / Ra), math.sqrt(Pm / Rb)
Q.append(mcn(3, TP,
    r'電阻器 X（10 $\Omega$）和電阻器 Y（40 $\Omega$）可承受的最大功率都是 4.0 W。把它們串聯後接到一個可調電源。在不超過任何一個電阻器的最大功率的情況下，電源電壓最大可以是多少？',
    r'Resistor X (10 $\Omega$) and resistor Y (40 $\Omega$) can each withstand a maximum power of 4.0 W. They are connected in series to an adjustable supply. Without exceeding the maximum power of either resistor, what is the maximum possible supply voltage?',
    Ib * (Ra + Rb), [math.sqrt(Pm * Rb), math.sqrt(Pm * Ra) + math.sqrt(Pm * Rb), Ia * (Ra + Rb)], 'V',
    fm(r'最大電流：X 為 $\sqrt{\dfrac{4.0}{10}}=0.632$ A，Y 為 $\sqrt{\dfrac{4.0}{40}}=0.316$ A。串聯電流相同，取較小的 0.316 A。$V=0.316\times(10+40)=<<V>>$ V（此時 X 只消耗 1.0 W）。31.6 V 是用了 X 的最大電流，Y 會超出額定值；19.0 V 是把兩者的最大電壓相加；12.6 V 只是 Y 兩端可承受的最大電壓。', V=sf(Ib * 50)),
    fm(r'Maximum currents: X, $\sqrt{\dfrac{4.0}{10}}=0.632$ A; Y, $\sqrt{\dfrac{4.0}{40}}=0.316$ A. The series current is common, so take the smaller value, 0.316 A. $V=0.316\times(10+40)=<<V>>$ V (X then dissipates only 1.0 W). 31.6 V uses X’s maximum current, which overloads Y; 19.0 V adds the two maximum voltages; 12.6 V is only the maximum voltage across Y.', V=sf(Ib * 50))))

VR = 9.0
Il = 3.0 / 6.0
f35 = C(loop(0, 5.4, 0, 2.2, el('L', (0, 2.2), (2.7, 2.2), '6.0 V, 3.0 W') +
                 r'\draw (2.7,2.2) to[vR,l={%s}] (5.4,2.2);' % '變阻器', '9.0 V'))
f35e = C(loop(0, 5.4, 0, 2.2, el('L', (0, 2.2), (2.7, 2.2), '6.0 V, 3.0 W') +
                  r'\draw (2.7,2.2) to[vR,l={%s}] (5.4,2.2);' % 'rheostat', '9.0 V'))
Q.append(mcn(2, TP,
    r'一個標有「6.0 V，3.0 W」的燈泡與一個變阻器串聯，接到一個 9.0 V 的電池組（內電阻可忽略不計），如圖所示。調節變阻器，直至燈泡正常發亮。此時變阻器消耗的功率是多少？',
    r'A lamp rated “6.0 V, 3.0 W” is connected in series with a rheostat to a 9.0 V battery (internal resistance negligible), as shown. The rheostat is adjusted until the lamp lights normally. What is the power dissipated in the rheostat now?',
    3.0 * Il, [3.0, VR * Il, VR ** 2 / 12], 'W',
    r'燈泡正常發亮：$I=\dfrac{3.0}{6.0}=0.50$ A，燈泡兩端 6.0 V，所以變阻器兩端 $9.0-6.0=3.0$ V。$P=VI=3.0\times0.50=1.50$ W。4.50 W 是整個電路的功率；3.00 W 是燈泡的功率；6.75 W 是把 9.0 V 和燈泡電阻 12 $\Omega$ 代入 $V^2/R$。',
    r'For normal brightness, $I=\dfrac{3.0}{6.0}=0.50$ A and the lamp has 6.0 V across it, so the rheostat has $9.0-6.0=3.0$ V. $P=VI=3.0\times0.50=1.50$ W. 4.50 W is the total power; 3.00 W is the lamp’s power; 6.75 W substitutes 9.0 V and the lamp resistance 12 $\Omega$ into $V^2/R$.',
    fig_zh=f35, fig_en=f35e))

Q.append(mct(3, TP,
    r'兩個燈泡 X 和 Y 串聯後接到一個電池組，X 比 Y 亮。考慮以下敘述：\par (1) X 的電阻必定比 Y 的大。\par (2) X 兩端的電壓必定比 Y 兩端的大。\par (3) 若把 X 和 Y 改為並聯後接到同一個電池組（內電阻可忽略不計），X 仍會比 Y 亮。\par 哪些敘述是正確的？假設燈泡的電阻保持不變。',
    r'Two lamps X and Y are connected in series to a battery, and X is brighter than Y. Consider the following statements:\par (1) The resistance of X must be greater than that of Y.\par (2) The voltage across X must be greater than that across Y.\par (3) If X and Y are instead connected in parallel to the same battery (internal resistance negligible), X will still be brighter than Y.\par Which of the statements are correct? Assume the lamp resistances stay constant.',
    ['只有 (1)', '只有 (2)', '只有 (2) 和 (3)', '只有 (1) 和 (2)'], ['(1) only', '(2) only', '(2) and (3) only', '(1) and (2) only'], 'D',
    r'串聯電流相同，$P=I^2R$，X 較亮即 $R_X>R_Y$（(1) 對）；$V=IR$，所以 $V_X>V_Y$（(2) 對）。並聯時電壓相同，$P=\dfrac{V^2}{R}$，電阻較小的 Y 功率較大，Y 較亮（(3) 錯）。',
    r'In series the current is the same; by $P=I^2R$, X brighter means $R_X>R_Y$ ((1) correct). $V=IR$, so $V_X>V_Y$ ((2) correct). In parallel the voltage is the same; by $P=\dfrac{V^2}{R}$ the smaller resistance Y has the greater power, so Y is brighter ((3) wrong).'))

# =====================================================================
# 串聯與並聯電阻 MC（17）：易 5、中 9、難 3
# =====================================================================
TN = 'network'


def par(*r):
    return 1 / sum(1 / x for x in r)


# ---- 易 ----
Q.append(mcn(1, TN,
    r'把一個 20 $\Omega$ 的電阻器和一個 30 $\Omega$ 的電阻器並聯。組合的等效電阻是多少？',
    r'A 20 $\Omega$ resistor and a 30 $\Omega$ resistor are connected in parallel. What is the equivalent resistance of the combination?',
    par(20, 30), [50, 25, 1 / par(20, 30)], OM,
    r'$\dfrac{1}{R}=\dfrac{1}{20}+\dfrac{1}{30}=\dfrac{5}{60}$，$R=12.0$ $\Omega$。50.0 $\Omega$ 是串聯的等效電阻；25.0 $\Omega$ 是兩者的平均值；0.0833 $\Omega$ 是忘記把 $\dfrac{1}{R}$ 取倒數。並聯的等效電阻必定小於其中最小的電阻（20 $\Omega$）。',
    r'$\dfrac{1}{R}=\dfrac{1}{20}+\dfrac{1}{30}=\dfrac{5}{60}$, $R=12.0$ $\Omega$. 50.0 $\Omega$ is the series value; 25.0 $\Omega$ is the average; 0.0833 $\Omega$ forgets to take the reciprocal of $\dfrac{1}{R}$. A parallel combination is always smaller than its smallest resistance (20 $\Omega$).'))

Q.append(mct(1, TN,
    r'一個電阻網絡接在兩點之間。現再把一個電阻器與整個網絡並聯。兩點之間的等效電阻有甚麼改變？',
    r'A resistor network is connected between two points. Another resistor is now connected in parallel with the whole network. How does the equivalent resistance between the two points change?',
    ['減少', '增加', '不變', '視乎新電阻器的電阻是否大於原有網絡的電阻'],
    ['It decreases.', 'It increases.', 'It stays the same.', 'It depends on whether the new resistance is larger than that of the original network.'], 'A',
    r'並聯多一條支路，電流多了一條通路，$\dfrac{1}{R}$ 增加一項正數 $\dfrac{1}{R_{\text{新}}}$，所以等效電阻必定減少，不論新電阻器的電阻大小。即使新電阻器的電阻很大，等效電阻仍會稍為減少，所以 D 錯。',
    r'Adding a parallel branch gives the current an extra path: $\dfrac{1}{R}$ gains a positive term $\dfrac{1}{R_{\text{new}}}$, so the equivalent resistance always decreases, whatever the new resistance is. Even a very large resistor in parallel still lowers the total slightly, so D is wrong.'))

Q.append(mcn(1, TN,
    r'四個相同的電阻器，每個的電阻為 36 $\Omega$，全部並聯。組合的等效電阻是多少？',
    r'Four identical resistors, each of resistance 36 $\Omega$, are all connected in parallel. What is the equivalent resistance of the combination?',
    36 / 4, [144, 36, 4 / 36], OM,
    r'$n$ 個相同電阻 $R$ 並聯：$R_{\text{總}}=\dfrac{R}{n}=\dfrac{36}{4}=9.00$ $\Omega$。144 $\Omega$ 是串聯；36.0 $\Omega$ 是以為並聯不改變電阻；0.111 $\Omega$ 是 $\dfrac{1}{R_{\text{總}}}$ 的值，忘記取倒數。',
    r'For $n$ identical resistors $R$ in parallel, $R_{\text{total}}=\dfrac{R}{n}=\dfrac{36}{4}=9.00$ $\Omega$. 144 $\Omega$ is the series value; 36.0 $\Omega$ assumes parallel connection does not change the resistance; 0.111 $\Omega$ is the value of $\dfrac{1}{R_{\text{total}}}$, without taking the reciprocal.'))

Q.append(mct(1, TN,
    r'兩個電阻不同的燈泡串聯後接到一個電池組，兩個燈泡都亮着。下列哪一項必定正確？',
    r'Two lamps of different resistances are connected in series to a battery, and both lamps light up. Which of the following must be correct?',
    ['流經兩個燈泡的電流相同。', '兩個燈泡兩端的電壓相同。', '電阻較小的燈泡較亮。', '電路的總電阻小於任何一個燈泡的電阻。'],
    ['The currents through the two lamps are the same.', 'The voltages across the two lamps are the same.', 'The lamp of smaller resistance is brighter.',
     'The total resistance of the circuit is smaller than the resistance of either lamp.'], 'A',
    r'串聯電路只有一條通路，流經各元件的電流相同。電壓按電阻分配，電阻不同則電壓不同（B 錯）；$P=I^2R$，電阻較大的較亮（C 錯）；串聯總電阻大於任何一個電阻（D 錯，那是並聯的特性）。',
    r'A series circuit has only one path, so the same current flows through every component. The voltage divides in proportion to resistance, so different resistances give different voltages (B wrong); $P=I^2R$, so the larger resistance is brighter (C wrong); the series total is larger than either resistance (D wrong; that is a property of parallel connection).'))

f_n5 = C(term((-0.5, 0), 'X'), W((-0.5, 0), (0, 0)), el('R', (0, 0), (2.2, 0), ohm(5), 'l_'), el('R', (2.2, 0), (4.4, 0), ohm(20), 'l_'),
         W((4.4, 0), (4.9, 0)), term((4.9, 0), 'Y', 'right'), W((0, 0), (0, 0.9), (2.2, 0.9), (2.2, 0)), dots((0, 0), (2.2, 0)))
Q.append(mct(1, TN,
    r'一個 5 $\Omega$ 和一個 20 $\Omega$ 的電阻器串聯在 X 和 Y 之間，一條電阻可忽略不計的導線接在 5 $\Omega$ 電阻器的兩端，如圖所示。X 和 Y 之間的等效電阻是多少？',
    r'A 5 $\Omega$ resistor and a 20 $\Omega$ resistor are connected in series between X and Y. A wire of negligible resistance is connected across the 5 $\Omega$ resistor, as shown. What is the equivalent resistance between X and Y?',
    [r'4 $\Omega$', r'5 $\Omega$', r'20 $\Omega$', r'25 $\Omega$'], None, 'C', fig=f_n5,
    why_zh=r'導線把 5 $\Omega$ 電阻器短路：電流全部經電阻為零的導線流過，5 $\Omega$ 電阻器沒有電流，等於不存在。$R_{XY}=20$ $\Omega$。25 $\Omega$ 是忽略了導線；4 $\Omega$ 是誤把兩個電阻器當作並聯；5 $\Omega$ 是以為被短路的是 20 $\Omega$ 電阻器。',
    why_en=r'The wire short-circuits the 5 $\Omega$ resistor: all the current takes the zero-resistance wire and no current flows in the 5 $\Omega$ resistor, as if it were not there. $R_{XY}=20$ $\Omega$. 25 $\Omega$ ignores the wire; 4 $\Omega$ wrongly treats the two resistors as parallel; 5 $\Omega$ assumes the 20 $\Omega$ resistor is the one shorted.'))

# ---- 中 ----
f_n6 = C(term((-0.5, 0), 'X'), W((-0.5, 0), (0, 0)), el('R', (0, 0), (2.2, 0), ohm(6)), W((2.2, 0), (2.6, 0)),
         par2(2.6, 5.0, 0, 0.75, ('R', ohm(12)), ('R', ohm(4))), W((5.0, 0), (5.5, 0)), term((5.5, 0), 'Y', 'right'))
Q.append(mcn(2, TN,
    r'求圖中 X 和 Y 之間的等效電阻。',
    r'Find the equivalent resistance between X and Y in the figure.',
    6 + par(12, 4), [22, par(6, 12, 4), par(6, 16)], OM,
    r'12 $\Omega$ 與 4 $\Omega$ 並聯：$\dfrac{12\times4}{12+4}=3$ $\Omega$，再與 6 $\Omega$ 串聯：$6+3=9.00$ $\Omega$。22.0 $\Omega$ 是把三個都當作串聯；2.00 $\Omega$ 是把三個都當作並聯；4.36 $\Omega$ 是把 12 $\Omega$ 和 4 $\Omega$ 誤當作串聯再與 6 $\Omega$ 並聯。',
    r'12 $\Omega$ and 4 $\Omega$ in parallel: $\dfrac{12\times4}{12+4}=3$ $\Omega$; in series with 6 $\Omega$: $6+3=9.00$ $\Omega$. 22.0 $\Omega$ treats all three as series; 2.00 $\Omega$ treats all three as parallel; 4.36 $\Omega$ wrongly puts 12 $\Omega$ and 4 $\Omega$ in series and then in parallel with 6 $\Omega$.',
    fig=f_n6))

f_n7 = C(loop(0, 5.2, 0, 2.4,
    par2(0, 5.2, 2.4, 0.8, el('R', (0, 3.2), (2.6, 3.2), ohm(2)) + el('R', (2.6, 3.2), (5.2, 3.2), ohm(4)),
         el('R', (0, 1.6), (2.6, 1.6), ohm(3), 'l_') + el('R', (2.6, 1.6), (5.2, 1.6), ohm(3), 'l_')), '9.0 V'))
Q.append(mcn(2, TN,
    r'四個電阻器如圖所示接到一個 9.0 V 的電池組（內電阻可忽略不計）。流經電池組的電流是多少？',
    r'Four resistors are connected to a 9.0 V battery (internal resistance negligible) as shown. What is the current through the battery?',
    9 / par(6, 6), [9 / 12, 9 / 6, 9 / 4], 'A',
    r'上支路 $2+4=6$ $\Omega$，下支路 $3+3=6$ $\Omega$，兩支路並聯：$\dfrac{6}{2}=3$ $\Omega$。$I=\dfrac{9.0}{3}=3.00$ A。0.750 A 是把四個電阻器都當作串聯；1.50 A 只是一條支路的電流；2.25 A 是只用了 4 $\Omega$ 計算。',
    r'Upper branch $2+4=6$ $\Omega$, lower branch $3+3=6$ $\Omega$; the two branches in parallel give $\dfrac{6}{2}=3$ $\Omega$. $I=\dfrac{9.0}{3}=3.00$ A. 0.750 A treats all four as series; 1.50 A is the current in one branch only; 2.25 A uses only the 4 $\Omega$ resistor.',
    fig=f_n7))

f_n8 = C(el('R', (0, 0), (3.2, 0), ohm(3), 'l_'), el('R', (3.2, 0), (1.6, 2.77), ohm(6), 'l_'), el('R', (1.6, 2.77), (0, 0), ohm(9), 'l_'),
         W((0, 0), (-0.6, 0)), term((-0.6, 0), 'P'), W((3.2, 0), (3.8, 0)), term((3.8, 0), 'Q', 'right'), dots((0, 0), (3.2, 0)))
Q.append(mcn(2, TN,
    r'三個電阻器連成三角形，如圖所示。P 和 Q 之間的等效電阻是多少？',
    r'Three resistors are connected to form a triangle, as shown. What is the equivalent resistance between P and Q?',
    par(3, 15), [18, 3, par(3, 6, 9)], OM,
    r'由 P 到 Q 有兩條路徑：直接經 3 $\Omega$，或經 9 $\Omega$ 和 6 $\Omega$（串聯 15 $\Omega$）。兩者並聯：$\dfrac{3\times15}{3+15}=2.50$ $\Omega$。18.0 $\Omega$ 是把三個都當作串聯；3.00 $\Omega$ 是忽略了另一條路徑；1.64 $\Omega$ 是把三個都當作並聯。',
    r'There are two paths from P to Q: directly through 3 $\Omega$, or through 9 $\Omega$ and 6 $\Omega$ (15 $\Omega$ in series). In parallel: $\dfrac{3\times15}{3+15}=2.50$ $\Omega$. 18.0 $\Omega$ treats all three as series; 3.00 $\Omega$ ignores the other path; 1.64 $\Omega$ treats all three as parallel.',
    fig=f_n8))

f_n9 = C(loop(0, 5.4, 0, 2.4, el('R', (0, 2.4), (2.2, 2.4), ohm(2)) + W((2.2, 2.4), (2.8, 2.4)) +
              par2(2.8, 5.4, 2.4, 0.75, ('R', ohm(3)), ('R', ohm(6))), '12 V'))
Q.append(mcn(2, TN,
    r'三個電阻器如圖所示接到一個 12 V 的電池組（內電阻可忽略不計）。6 $\Omega$ 電阻器消耗的功率是多少？',
    r'Three resistors are connected to a 12 V battery (internal resistance negligible) as shown. What is the power dissipated in the 6 $\Omega$ resistor?',
    6.0 ** 2 / 6, [6.0 ** 2 / 3, 144 / 6, 9 * 6], 'W',
    r'並聯部分：$\dfrac{3\times6}{3+6}=2$ $\Omega$，總電阻 $2+2=4$ $\Omega$，$I=\dfrac{12}{4}=3$ A，並聯部分兩端電壓 $=3\times2=6$ V。$P=\dfrac{V^2}{R}=\dfrac{6^2}{6}=6.00$ W。12.0 W 是 3 $\Omega$ 電阻器的功率；24.0 W 是誤把 12 V 全部當作 6 $\Omega$ 兩端的電壓；54.0 W 是把總電流 3 A 當作流經 6 $\Omega$ 的電流。',
    r'Parallel part: $\dfrac{3\times6}{3+6}=2$ $\Omega$; total $2+2=4$ $\Omega$; $I=\dfrac{12}{4}=3$ A; voltage across the parallel part $=3\times2=6$ V. $P=\dfrac{V^2}{R}=\dfrac{6^2}{6}=6.00$ W. 12.0 W is the power of the 3 $\Omega$ resistor; 24.0 W wrongly puts the whole 12 V across the 6 $\Omega$ resistor; 54.0 W uses the total current 3 A as the current in the 6 $\Omega$ resistor.',
    fig=f_n9))

Q.append(mct(2, TN,
    r'一名學生有三個 20 $\Omega$ 的電阻器，要把三個全部用上，得出 30 $\Omega$ 的等效電阻。他應怎樣連接？',
    r'A student has three 20 $\Omega$ resistors and wants to use all three to obtain an equivalent resistance of 30 $\Omega$. How should he connect them?',
    ['三個串聯', '三個並聯', '兩個串聯後，再與第三個並聯', '兩個並聯後，再與第三個串聯'],
    ['all three in series', 'all three in parallel', 'two in series, then in parallel with the third', 'two in parallel, then in series with the third'], 'D',
    r'三個串聯：60 $\Omega$；三個並聯：$\dfrac{20}{3}=6.67$ $\Omega$；兩個串聯（40 $\Omega$）再與 20 $\Omega$ 並聯：$\dfrac{40\times20}{60}=13.3$ $\Omega$；兩個並聯（10 $\Omega$）再與 20 $\Omega$ 串聯：$10+20=30$ $\Omega$。',
    r'All in series: 60 $\Omega$; all in parallel: $\dfrac{20}{3}=6.67$ $\Omega$; two in series (40 $\Omega$) in parallel with 20 $\Omega$: $\dfrac{40\times20}{60}=13.3$ $\Omega$; two in parallel (10 $\Omega$) in series with 20 $\Omega$: $10+20=30$ $\Omega$.'))

Q.append(mcn(2, TN,
    r'一個電阻為 $R$ 的電阻器與一個 30 $\Omega$ 的電阻器並聯，等效電阻為 12 $\Omega$。求 $R$。',
    r'A resistor of resistance $R$ is connected in parallel with a 30 $\Omega$ resistor. The equivalent resistance is 12 $\Omega$. Find $R$.',
    1 / (1 / 12 - 1 / 30), [30 - 12, 30 + 12, 1 / 12 - 1 / 30], OM,
    r'$\dfrac{1}{R}=\dfrac{1}{12}-\dfrac{1}{30}=\dfrac{1}{20}$，$R=20.0$ $\Omega$。18.0 $\Omega$ 是把並聯當作串聯相減；42.0 $\Omega$ 是相加；0.0500 $\Omega$ 是忘記取倒數。',
    r'$\dfrac{1}{R}=\dfrac{1}{12}-\dfrac{1}{30}=\dfrac{1}{20}$, $R=20.0$ $\Omega$. 18.0 $\Omega$ subtracts as if in series; 42.0 $\Omega$ adds them; 0.0500 $\Omega$ forgets to take the reciprocal.'))

f_n12 = C(loop(0, 5.2, 0, 2.0,
    el('R', (0, 2.0), (2.6, 2.0), '', 'l') + el('R', (2.6, 2.0), (5.2, 2.0), '', 'l') +
    lab((1.3, 1.65), r'$R_1=4\,\Omega$', 'below') + lab((3.9, 1.65), r'$R_2=8\,\Omega$', 'below') +
    W((0.3, 2.0), (0.3, 3.0)) + el('V', (0.3, 3.0), (2.3, 3.0)) + W((2.3, 3.0), (2.3, 2.0)) +
    W((2.9, 2.0), (2.9, 3.0)) + el('S', (2.9, 3.0), (4.9, 3.0), 'S') + W((4.9, 3.0), (4.9, 2.0)) +
    dots((0.3, 2.0), (2.3, 2.0), (2.9, 2.0), (4.9, 2.0)), '6.0 V'))
Q.append(mcn(2, TN,
    r'電阻器 $R_1$（4 $\Omega$）和 $R_2$（8 $\Omega$）串聯後接到一個 6.0 V 的電池組（內電阻可忽略不計）。開關 S 接在 $R_2$ 的兩端，伏特計接在 $R_1$ 的兩端，如圖所示。最初 S 斷開。S 閉合後，伏特計的讀數是多少？',
    r'Resistors $R_1$ (4 $\Omega$) and $R_2$ (8 $\Omega$) are connected in series to a 6.0 V battery (internal resistance negligible). A switch S is connected across $R_2$ and a voltmeter across $R_1$, as shown. S is initially open. What is the voltmeter reading after S is closed?',
    6.0, [0.0, 2.0, 4.0], 'V', fmt=lambda v: sf(v, 2) if v else '0', fig=f_n12,
    why_zh=r'S 閉合後把 $R_2$ 短路，整個 6.0 V 都落在 $R_1$ 兩端，讀數為 6.0 V。2.0 V 是 S 斷開時的讀數（$6.0\times\dfrac{4}{12}$）；4.0 V 是 S 斷開時 $R_2$ 兩端的電壓；0 V 是誤以為 S 閉合會把 $R_1$ 也短路。',
    why_en=r'Closing S short-circuits $R_2$, so the whole 6.0 V appears across $R_1$: the reading is 6.0 V. 2.0 V is the reading with S open ($6.0\times\dfrac{4}{12}$); 4.0 V is the voltage across $R_2$ with S open; 0 V wrongly assumes closing S also shorts $R_1$.'))

f_n13 = C(loop(0, 5.6, 0, 2.4, el('R', (0, 2.4), (2.4, 2.4), ohm(6)) + W((2.4, 2.4), (2.9, 2.4)) +
               par2(2.9, 5.6, 2.4, 0.75, ('R', ohm(6)), ('R', ohm(3))) +
               W((2.9, 3.15), (2.9, 4.4)) + el('V', (2.9, 4.4), (5.6, 4.4)) + W((5.6, 4.4), (5.6, 3.15)), '12 V'))
Q.append(mcn(2, TN,
    r'三個電阻器和一個伏特計如圖所示接到一個 12 V 的電池組（內電阻可忽略不計）。伏特計的讀數是多少？假設伏特計的電阻極大。',
    r'Three resistors and a voltmeter are connected to a 12 V battery (internal resistance negligible) as shown. What is the voltmeter reading? Assume the voltmeter has a very high resistance.',
    12 * 2 / 8, [12 * 6 / 8, 12 / 3, 6.0], 'V', fig=f_n13,
    why_zh=r'並聯部分：$\dfrac{6\times3}{6+3}=2$ $\Omega$，與 6 $\Omega$ 串聯，總電阻 8 $\Omega$。電壓按電阻分配：伏特計讀數 $=12\times\dfrac{2}{8}=3.00$ V。9.00 V 是串聯的 6 $\Omega$ 兩端的電壓；6.00 V 是以為電壓平均分給「兩部分」；4.00 V 是誤用 $\dfrac{12}{3}$。',
    why_en=r'Parallel part: $\dfrac{6\times3}{6+3}=2$ $\Omega$, in series with 6 $\Omega$, total 8 $\Omega$. The voltage divides in proportion to resistance: reading $=12\times\dfrac{2}{8}=3.00$ V. 9.00 V is the voltage across the series 6 $\Omega$; 6.00 V assumes the voltage is shared equally between the “two parts”; 4.00 V wrongly uses $\dfrac{12}{3}$.'))

f_n14 = C(loop(0, 5.4, 0, 2.4,
    par2(0, 5.4, 2.4, 0.8, ('L', 'A'), el('L', (0, 1.6), (2.7, 1.6), 'B', 'l_') + el('L', (2.7, 1.6), (5.4, 1.6), 'C', 'l_'))))
Q.append(mct(2, TN,
    r'三個相同的燈泡 A、B 和 C 如圖所示接到一個電池組（內電阻可忽略不計）。假設燈泡的電阻相同並保持不變。A 的功率與 B 的功率之比是多少？',
    r'Three identical lamps A, B and C are connected to a battery (internal resistance negligible) as shown. Assume the lamps have the same constant resistance. What is the ratio of the power of A to the power of B?',
    ['4 : 1', '2 : 1', '1 : 2', '1 : 1'], None, 'A', fig=f_n14,
    why_zh=r'A 兩端的電壓等於電池組電壓 $V$；B 和 C 串聯，各分得 $\dfrac{V}{2}$。$P=\dfrac{V^2}{R}$，$P_A:P_B=V^2:\left(\dfrac{V}{2}\right)^2=4:1$。2 : 1 是以為功率與電壓（或電流）成正比；1 : 1 是以為所有燈泡一樣亮。',
    why_en=r'The voltage across A equals the battery voltage $V$; B and C are in series and each gets $\dfrac{V}{2}$. $P=\dfrac{V^2}{R}$, so $P_A:P_B=V^2:\left(\dfrac{V}{2}\right)^2=4:1$. 2 : 1 assumes power is proportional to voltage (or current); 1 : 1 assumes all lamps are equally bright.'))

# ---- 難 ----
f_n15 = C(term((-0.5, 0), 'X'), W((-0.5, 0), (0, 0)), el('R', (0, 0), (2.2, 0), ohm(3), 'l_'), el('R', (2.2, 0), (4.4, 0), ohm(6), 'l_'),
          el('R', (4.4, 0), (6.6, 0), ohm(6), 'l_'), W((6.6, 0), (7.1, 0)), term((7.1, 0), 'Y', 'right'),
          W((2.2, 0), (2.2, 1.0), (6.6, 1.0), (6.6, 0)), dots((2.2, 0), (6.6, 0)), lab((2.2, 1.0), 'A', 'above left'))
Q.append(mct(2, TN,
    r'三個電阻器串聯在 X 和 Y 之間。一條電阻可忽略不計的導線把 A 點直接連接到 Y，如圖所示。X 和 Y 之間的等效電阻是多少？',
    r'Three resistors are connected in series between X and Y. A wire of negligible resistance connects point A directly to Y, as shown. What is the equivalent resistance between X and Y?',
    [r'3 $\Omega$', r'6 $\Omega$', r'9 $\Omega$', r'15 $\Omega$'], None, 'A', fig=f_n15,
    why_zh=r'導線把 A 點和 Y 連在一起，兩點之間沒有電壓，所以兩個 6 $\Omega$ 電阻器（由 A 到 Y）都被短路，沒有電流。只剩 3 $\Omega$，$R_{XY}=3$ $\Omega$。15 $\Omega$ 是忽略了導線；9 $\Omega$ 是以為只有一個 6 $\Omega$ 被短路；6 $\Omega$ 是誤以為導線令兩個 6 $\Omega$ 並聯（$3+3$）。',
    why_en=r'The wire joins A to Y, so there is no voltage between them and both 6 $\Omega$ resistors (from A to Y) are short-circuited and carry no current. Only the 3 $\Omega$ remains: $R_{XY}=3$ $\Omega$. 15 $\Omega$ ignores the wire; 9 $\Omega$ assumes only one 6 $\Omega$ is shorted; 6 $\Omega$ wrongly thinks the wire puts the two 6 $\Omega$ resistors in parallel ($3+3$).'))

Q.append(mct(3, TN,
    r'三個相同的發熱元件，每個的電阻為 $R$。方法一：三個全部並聯；方法二：兩個並聯後再與第三個串聯。兩種接法分別接到同一個電壓恆定的電源。方法一的總功率與方法二的總功率之比是多少？',
    r'Three identical heating elements each have resistance $R$. Method 1: all three in parallel. Method 2: two in parallel, then in series with the third. Each arrangement is connected to the same supply of constant voltage. What is the ratio of the total power in method 1 to that in method 2?',
    ['3 : 1', '9 : 2', '9 : 1', '2 : 9'], None, 'B',
    r'方法一：$R_1=\dfrac{R}{3}$；方法二：$R_2=\dfrac{R}{2}+R=\dfrac{3R}{2}$。電壓相同，$P=\dfrac{V^2}{R}$，$P_1:P_2=\dfrac{1}{R_1}:\dfrac{1}{R_2}=\dfrac{3}{R}:\dfrac{2}{3R}=9:2$。9 : 1 是把方法二誤當作三個串聯；2 : 9 是把比倒轉；3 : 1 是誤把方法二的總電阻當作 $R$（漏了並聯部分的 $\dfrac{R}{2}$）。',
    r'Method 1: $R_1=\dfrac{R}{3}$; method 2: $R_2=\dfrac{R}{2}+R=\dfrac{3R}{2}$. Same voltage, $P=\dfrac{V^2}{R}$, so $P_1:P_2=\dfrac{1}{R_1}:\dfrac{1}{R_2}=\dfrac{3}{R}:\dfrac{2}{3R}=9:2$. 9 : 1 treats method 2 as three in series; 2 : 9 inverts the ratio; 3 : 1 wrongly takes the total resistance of method 2 as $R$ (omitting the $\dfrac{R}{2}$ of the parallel part).'))

Q.append(mct(3, TN,
    r'兩個電阻器串聯時的等效電阻為 25 $\Omega$，並聯時的等效電阻為 4 $\Omega$。兩個電阻器的電阻是多少？',
    r'Two resistors have an equivalent resistance of 25 $\Omega$ when connected in series and 4 $\Omega$ when connected in parallel. What are their resistances?',
    [r'10 $\Omega$ 和 15 $\Omega$', r'4 $\Omega$ 和 21 $\Omega$', r'12.5 $\Omega$ 和 12.5 $\Omega$', r'5 $\Omega$ 和 20 $\Omega$'],
    [r'10 $\Omega$ and 15 $\Omega$', r'4 $\Omega$ and 21 $\Omega$', r'12.5 $\Omega$ and 12.5 $\Omega$', r'5 $\Omega$ and 20 $\Omega$'], 'D',
    r'$R_1+R_2=25$，$\dfrac{R_1R_2}{R_1+R_2}=4$，所以 $R_1R_2=100$。兩數之和 25、積 100：5 和 20（驗算：$\dfrac{5\times20}{25}=4$ $\Omega$）。其他選項的和雖為 25，但並聯值分別為 6 $\Omega$、3.36 $\Omega$ 和 6.25 $\Omega$。',
    r'$R_1+R_2=25$ and $\dfrac{R_1R_2}{R_1+R_2}=4$, so $R_1R_2=100$. Two numbers with sum 25 and product 100: 5 and 20 (check: $\dfrac{5\times20}{25}=4$ $\Omega$). The other options also add up to 25, but their parallel values are 6 $\Omega$, 3.36 $\Omega$ and 6.25 $\Omega$.'))

# =====================================================================
# 電功率 SQ（20）：易 5、中 10、難 5
# =====================================================================

def shift(dx, body):
    return r'\begin{scope}[shift={(%g,0)}]' % dx + body + r'\end{scope}'


def tbl(cols, rows):
    """簡單數據表（block）：rows = [(標題, [值…]), …]。"""
    t = r'\begin{tabular}{|l|' + 'c|' * cols + r'}\hline '
    for h, vals in rows:
        t += h + ' & ' + ' & '.join(vals) + r' \\ \hline '
    return t + r'\end{tabular}'


# ---- 易 ----
V, Pw, tm = 220, 360, 8.0
I, R, E = Pw / V, V * V / Pw, Pw * tm * 60
Q.append(sq(1, TP,
    r'一個電煮蛋器標有「220 V，360 W」，接到 220 V 的電源。假設發熱元件的電阻保持不變。',
    r'An electric egg boiler is rated “220 V, 360 W” and is connected to a 220 V supply. Assume the resistance of the heating element stays constant.',
    [P(2, 2, r'求流經電煮蛋器的電流。', r'Find the current through the egg boiler.',
       fm(r'$I=\dfrac{P}{V}=\dfrac{360}{220}$ (1M) $=<<I>>$ A (1A)', I=sf(I)), fm(r'$I=\dfrac{P}{V}=\dfrac{360}{220}$ (1M) $=<<I>>$ A (1A)', I=sf(I)), '1M+1A'),
     P(2, 2, r'求發熱元件的電阻。', r'Find the resistance of the heating element.',
       fm(r'$R=\dfrac{V^2}{P}=\dfrac{220^2}{360}$ (1M) $=<<R>>$ $\Omega$ (1A)', R=sf(R)), fm(r'$R=\dfrac{V^2}{P}=\dfrac{220^2}{360}$ (1M) $=<<R>>$ $\Omega$ (1A)', R=sf(R)), '1M+1A'),
     P(2, 2, r'煮熟一批雞蛋需時 8.0 分鐘。求電煮蛋器在這段時間內消耗的電能。', r'It takes 8.0 minutes to cook a batch of eggs. Find the electrical energy consumed by the egg boiler in this time.',
       fm(r'$E=Pt=360\times(8.0\times60)$ (1M) $=<<E>>$ J (1A)', E=sci(E)), fm(r'$E=Pt=360\times(8.0\times60)$ (1M) $=<<E>>$ J (1A)', E=sci(E)), '1M+1A')]))

f_s2 = C(loop(0, 4.4, 0, 2.2, el('A', (0, 2.2), (2.2, 2.2)) + el('L', (2.2, 2.2), (4.4, 2.2), '', 'l') +
              W((2.5, 2.2), (2.5, 3.2)) + el('V', (2.5, 3.2), (4.1, 3.2)) + W((4.1, 3.2), (4.1, 2.2)) + dots((2.5, 2.2), (4.1, 2.2)), '6.0 V'))
Q.append(sq(1, TP,
    r'圖示為一盞單車燈的電路。燈泡接到電池組後，安培計的讀數為 0.40 A，伏特計的讀數為 6.0 V。',
    r'The figure shows the circuit of a bicycle lamp. When the lamp is connected to the battery, the ammeter reads 0.40 A and the voltmeter reads 6.0 V.',
    [P(2, 2, r'求燈泡的功率。', r'Find the power of the lamp.',
       r'$P=VI=6.0\times0.40$ (1M) $=2.4$ W (1A)', r'$P=VI=6.0\times0.40$ (1M) $=2.4$ W (1A)', '1M+1A'),
     P(2, 2, r'單車燈連續亮着 30 分鐘。求燈泡在這段時間內消耗的電能。', r'The lamp is kept on for 30 minutes. Find the electrical energy consumed by the lamp in this time.',
       r'$E=Pt=2.4\times(30\times60)$ (1M) $=4320$ J（$4.32\times10^{3}$ J）(1A)', r'$E=Pt=2.4\times(30\times60)$ (1M) $=4320$ J ($4.32\times10^{3}$ J) (1A)', '1M+1A'),
     P(2, 2, r'求在這 30 分鐘內流經燈泡的電荷量，並由此說明每庫侖電荷在燈泡中轉移多少能量。', r'Find the charge passing through the lamp in these 30 minutes, and hence state how much energy each coulomb transfers in the lamp.',
       r'$Q=It=0.40\times1800=720$ C (1A)；每庫侖轉移 $\dfrac{4320}{720}=6.0$ J，即燈泡兩端的電壓 (1A)', r'$Q=It=0.40\times1800=720$ C (1A); energy per coulomb $=\dfrac{4320}{720}=6.0$ J, which equals the voltage across the lamp (1A)', '1A+1A')],
    fig=f_s2))


def label_plate(L):
    rows = {'zh': ['魚缸電熱器', '型號：AQ-75', '額定電壓：220 V', '額定功率：75 W'],
            'en': ['Aquarium heater', 'Model: AQ-75', 'Rated voltage: 220 V', 'Rated power: 75 W']}[L]
    t = PIC + r'\draw[rounded corners=3pt,thick] (0,0) rectangle (4.4,2.4);'
    t += r'\node[font=\bfseries] at (2.2,2.0) {%s};' % rows[0]
    for i, r_ in enumerate(rows[1:]):
        t += r'\node[anchor=west] at (0.35,%.2f) {%s};' % (1.45 - 0.45 * i, r_)
    return t + END


V, Pw = 220, 75
R = V * V / Pw
E = Pw * 6.0 * 3600
Q.append(sq(1, TP,
    r'圖示為一個魚缸電熱器的銘牌。電熱器接到 220 V 的電源。假設發熱元件的電阻保持不變。',
    r'The figure shows the rating plate of an aquarium heater. The heater is connected to a 220 V supply. Assume the resistance of the heating element stays constant.',
    [P(2, 2, r'解釋「220 V，75 W」的意思。', r'Explain the meaning of “220 V, 75 W”.',
       r'電熱器接到 220 V 時 (1)，每秒把 75 J 的電能轉為熱能（功率為 75 W）(1)', r'When the heater is connected to 220 V (1), it converts 75 J of electrical energy into heat every second (power 75 W) (1)', '1+1'),
     P(2, 2, r'求發熱元件的電阻。', r'Find the resistance of the heating element.',
       fm(r'$R=\dfrac{V^2}{P}=\dfrac{220^2}{75}$ (1M) $=<<R>>$ $\Omega$ (1A)', R=sf(R)), fm(r'$R=\dfrac{V^2}{P}=\dfrac{220^2}{75}$ (1M) $=<<R>>$ $\Omega$ (1A)', R=sf(R)), '1M+1A'),
     P(2, 2, r'電熱器每天運作共 6.0 小時。求它每天消耗的電能，答案以焦耳表示。', r'The heater operates for a total of 6.0 hours each day. Find the electrical energy it consumes each day, in joules.',
       fm(r'$E=Pt=75\times(6.0\times3600)$ (1M) $=<<E>>$ J (1A)', E=sci(E)), fm(r'$E=Pt=75\times(6.0\times3600)$ (1M) $=<<E>>$ J (1A)', E=sci(E)), '1M+1A')],
    fig_zh=label_plate('zh'), fig_en=label_plate('en')))

f_s4 = C(loop(0, 5.0, 0, 2.4, par2(0, 5.0, 2.4, 0.8, ('L', 'X'), ('L', 'Y')), '12 V'))
Q.append(sq(1, TP,
    r'燈泡 X 標有「12 V，24 W」，燈泡 Y 標有「12 V，6 W」。兩個燈泡並聯後接到一個 12 V 的電池組（內電阻可忽略不計），如圖所示。假設燈泡的電阻保持不變。',
    r'Lamp X is rated “12 V, 24 W” and lamp Y is rated “12 V, 6 W”. The two lamps are connected in parallel to a 12 V battery (internal resistance negligible), as shown. Assume the lamp resistances stay constant.',
    [P(2, 3, r'哪個燈泡較亮？解釋你的答案。', r'Which lamp is brighter? Explain your answer.',
       r'X 較亮 (1)。兩燈並聯，兩端都是 12 V，都在額定值下運作；X 的功率 24 W 較 Y 的 6 W 大 (1)', r'X is brighter (1). In parallel both lamps have 12 V across them and work at their ratings; X’s power of 24 W is greater than Y’s 6 W (1)', '1+1'),
     P(2, 2, r'求流經電池組的電流。', r'Find the current through the battery.',
       r'$I=\dfrac{24}{12}+\dfrac{6}{12}$ (1M) $=2.0+0.5=2.5$ A (1A)', r'$I=\dfrac{24}{12}+\dfrac{6}{12}$ (1M) $=2.0+0.5=2.5$ A (1A)', '1M+1A'),
     P(2, 2, r'求每個燈泡的電阻。', r'Find the resistance of each lamp.',
       r'$R_X=\dfrac{12^2}{24}=6$ $\Omega$ (1A)；$R_Y=\dfrac{12^2}{6}=24$ $\Omega$ (1A)', r'$R_X=\dfrac{12^2}{24}=6$ $\Omega$ (1A); $R_Y=\dfrac{12^2}{6}=24$ $\Omega$ (1A)', '1A+1A')],
    fig=f_s4))


def three_circuits(L):
    cap = {'zh': ['電路 I', '電路 II', '電路 III'], 'en': ['Circuit I', 'Circuit II', 'Circuit III']}[L]
    c1 = loop(0, 2.4, 0, 2.0, el('L', (0, 2.0), (2.4, 2.0)), '6.0 V') + lab((1.2, -1.0), cap[0], 'below')
    c2 = loop(0, 3.6, 0, 2.0, el('L', (0, 2.0), (1.8, 2.0)) + el('L', (1.8, 2.0), (3.6, 2.0)), '6.0 V') + lab((1.8, -1.0), cap[1], 'below')
    c3 = loop(0, 2.6, 0, 2.0, par2(0, 2.6, 2.0, 0.65, ('L', ''), ('L', ''))) + lab((1.3, -1.0), cap[2], 'below')
    c3 = c3.replace('to[battery1]', 'to[battery1,l_={6.0 V}]')
    return PIC + c1 + shift(3.4, c2) + shift(8.0, c3) + END


Rl = 12.0
Q.append(sq(1, TP,
    r'三個電路 I、II 和 III 都用相同的燈泡和相同的 6.0 V 電池組（內電阻可忽略不計），如圖所示。每個燈泡的電阻為 12 $\Omega$，並保持不變。',
    r'Circuits I, II and III all use identical lamps and identical 6.0 V batteries (internal resistance negligible), as shown. Each lamp has a constant resistance of 12 $\Omega$.',
    [P(3, 3, r'求每個電路中一個燈泡的功率。', r'Find the power of one lamp in each circuit.',
       r'I：$\dfrac{6.0^2}{12}=3.0$ W (1A)；II：每燈 3.0 V，$\dfrac{3.0^2}{12}=0.75$ W (1A)；III：每燈 6.0 V，3.0 W (1A)',
       r'I: $\dfrac{6.0^2}{12}=3.0$ W (1A); II: 3.0 V per lamp, $\dfrac{3.0^2}{12}=0.75$ W (1A); III: 6.0 V per lamp, 3.0 W (1A)', '1A+1A+1A'),
     P(2, 2, r'求電路 II 和電路 III 中電池組輸出的總功率。', r'Find the total power delivered by the battery in circuit II and in circuit III.',
       r'II：$2\times0.75=1.5$ W (1A)；III：$2\times3.0=6.0$ W (1A)', r'II: $2\times0.75=1.5$ W (1A); III: $2\times3.0=6.0$ W (1A)', '1A+1A'),
     P(1, 2, r'把三個電路中的燈泡按亮度由最亮至最暗排列。', r'Arrange the lamps in the three circuits in order of brightness, from the brightest to the dimmest.',
       r'I 和 III 的燈泡一樣亮，II 的燈泡最暗 (1)', r'The lamps in I and III are equally bright; the lamps in II are the dimmest (1)', '1')],
    fig_zh=three_circuits('zh'), fig_en=three_circuits('en')))

# ---- 中 ----
Vd = [1.0, 2.0, 3.0, 4.0]
Id = [0.20, 0.28, 0.34, 0.39]
t_s5 = tbl(4, [(r'$V$ / V', [sf(v, 2) for v in Vd]), (r'$I$ / A', [sf(i, 2) for i in Id])])
P2_, P4_ = 2.0 * 0.28, 4.0 * 0.39
Q.append(sq(2, TP,
    r'一名學生量度一個小燈絲燈泡在不同電壓下的電流，結果如下表所示。',
    r'A student measures the current through a small filament lamp at different voltages. The results are shown in the table.',
    [P(2, 3, r'描述應怎樣把安培計和伏特計接入電路，以量度燈泡的電流和電壓。', r'Describe how the ammeter and the voltmeter should be connected in the circuit to measure the current through and the voltage across the lamp.',
       r'安培計與燈泡串聯 (1)；伏特計與燈泡並聯（接在燈泡兩端）(1)', r'The ammeter in series with the lamp (1); the voltmeter in parallel with (across) the lamp (1)', '1+1'),
     P(2, 2, r'求燈泡在 2.0 V 和 4.0 V 時的功率。', r'Find the power of the lamp at 2.0 V and at 4.0 V.',
       fm(r'2.0 V：$P=2.0\times0.28=<<a>>$ W (1A)；4.0 V：$P=4.0\times0.39=<<b>>$ W (1A)', a=sf(P2_, 2), b=sf(P4_)),
       fm(r'2.0 V: $P=2.0\times0.28=<<a>>$ W (1A); 4.0 V: $P=4.0\times0.39=<<b>>$ W (1A)', a=sf(P2_, 2), b=sf(P4_)), '1A+1A'),
     P(2, 4, r'該學生以為「電壓加倍，功率會變為 4 倍」。用 (b) 的結果評論他的說法，並解釋原因。', r'The student thinks that “doubling the voltage makes the power 4 times as large”. Use the results of (b) to comment on his claim, and explain why.',
       fm(r'4.0 V 時的功率只是 2.0 V 時的 <<k>> 倍，少於 4 倍 (1)。電壓增加時燈絲温度上升，電阻增加，由 $P=\dfrac{V^2}{R}$，功率增加少於 4 倍（只有電阻不變時才是 4 倍）(1)', k=sf(P4_ / P2_)),
       fm(r'The power at 4.0 V is only <<k>> times that at 2.0 V, less than 4 times (1). As the voltage rises the filament gets hotter and its resistance increases, so by $P=\dfrac{V^2}{R}$ the power increases by less than 4 times (it would be 4 times only if $R$ were constant) (1)', k=sf(P4_ / P2_)), '1+1')],
    fig=t_s5))

RX, RY = 12 ** 2 / 6, 12 ** 2 / 18
I = 12 / (RX + RY)
f_s6 = C(loop(0, 5.0, 0, 2.2, el('L', (0, 2.2), (2.5, 2.2), 'X') + el('L', (2.5, 2.2), (5.0, 2.2), 'Y'), '12 V'))
Q.append(sq(3, TP,
    r'燈泡 X 標有「12 V，6 W」，燈泡 Y 標有「12 V，18 W」。兩個燈泡串聯後接到一個 12 V 的電池組（內電阻可忽略不計），如圖所示。假設燈泡的電阻保持不變。',
    r'Lamp X is rated “12 V, 6 W” and lamp Y is rated “12 V, 18 W”. The two lamps are connected in series to a 12 V battery (internal resistance negligible), as shown. Assume the lamp resistances stay constant.',
    [P(2, 2, r'求每個燈泡的電阻。', r'Find the resistance of each lamp.',
       r'$R_X=\dfrac{12^2}{6}=24$ $\Omega$ (1A)；$R_Y=\dfrac{12^2}{18}=8$ $\Omega$ (1A)', r'$R_X=\dfrac{12^2}{6}=24$ $\Omega$ (1A); $R_Y=\dfrac{12^2}{18}=8$ $\Omega$ (1A)', '1A+1A'),
     P(1, 2, r'求電路中的電流。', r'Find the current in the circuit.',
       fm(r'$I=\dfrac{12}{24+8}=<<I>>$ A (1A)', I=sf(I)), fm(r'$I=\dfrac{12}{24+8}=<<I>>$ A (1A)', I=sf(I)), '1A'),
     P(3, 3, r'求每個燈泡的功率，並指出哪個燈泡較亮。', r'Find the power of each lamp and state which lamp is brighter.',
       fm(r'$P_X=I^2R_X=<<I>>^2\times24=<<a>>$ W (1M+1A 兩者皆對)；$P_Y=<<I>>^2\times8=<<b>>$ W；X 較亮 (1A)', I=sf(I), a=sf(I * I * RX), b=sf(I * I * RY)),
       fm(r'$P_X=I^2R_X=<<I>>^2\times24=<<a>>$ W (1M+1A for both); $P_Y=<<I>>^2\times8=<<b>>$ W; X is brighter (1A)', I=sf(I), a=sf(I * I * RX), b=sf(I * I * RY)), '1M+1A+1A'),
     P(2, 3, r'一名學生說：「額定功率較大的燈泡一定較亮。」用以上結果解釋為何這說法在本電路中不成立。', r'A student says, “The lamp with the higher power rating must be brighter.” Use the results above to explain why this is not true in this circuit.',
       r'串聯時電流相同，由 $P=I^2R$，電阻較大的燈泡功率較大 (1)。X 的額定功率較小但電阻較大（24 $\Omega$），所以 X 較亮；兩燈都不在額定電壓下運作 (1)', r'In series the current is the same, so by $P=I^2R$ the lamp with the larger resistance has the greater power (1). X has the lower rating but the larger resistance (24 $\Omega$), so X is brighter; neither lamp works at its rated voltage (1)', '1+1')],
    fig=f_s6))

f_s7 = C(loop(0, 5.4, 0, 2.4, par2(0, 5.4, 2.4, 0.8,
    el('R', (0, 3.2), (2.7, 3.2), r'$R_1=16\,\Omega$') + el('S', (2.7, 3.2), (5.4, 3.2), r'S$_1$'),
    el('R', (0, 1.6), (2.7, 1.6), r'$R_2=48\,\Omega$', 'l_') + el('S', (2.7, 1.6), (5.4, 1.6), r'S$_2$', 'l_')), '24 V'))
Q.append(sq(2, TP,
    r'圖示為一個暖腳墊的電路。兩個發熱元件 $R_1$（16 $\Omega$）和 $R_2$（48 $\Omega$）分別由開關 S$_1$ 和 S$_2$ 控制，接到一個 24 V 的直流電源（內電阻可忽略不計）。假設發熱元件的電阻保持不變。',
    r'The figure shows the circuit of a foot warmer. Two heating elements $R_1$ (16 $\Omega$) and $R_2$ (48 $\Omega$) are controlled by switches S$_1$ and S$_2$ respectively and connected to a 24 V d.c. supply (internal resistance negligible). Assume the resistances of the elements stay constant.',
    [P(2, 2, r'只閉合 S$_2$ 時，求暖腳墊的功率。', r'Find the power of the foot warmer when only S$_2$ is closed.',
       r'$P=\dfrac{V^2}{R_2}=\dfrac{24^2}{48}$ (1M) $=12$ W (1A)', r'$P=\dfrac{V^2}{R_2}=\dfrac{24^2}{48}$ (1M) $=12$ W (1A)', '1M+1A'),
     P(3, 3, r'S$_1$ 和 S$_2$ 都閉合時，求暖腳墊的總功率和電源輸出的電流。', r'Find the total power of the foot warmer and the current supplied when both S$_1$ and S$_2$ are closed.',
       r'$P_1=\dfrac{24^2}{16}=36$ W (1M)；$P=36+12=48$ W (1A)；$I=\dfrac{48}{24}=2.0$ A (1A)', r'$P_1=\dfrac{24^2}{16}=36$ W (1M); $P=36+12=48$ W (1A); $I=\dfrac{48}{24}=2.0$ A (1A)', '1M+1A+1A'),
     P(2, 3, r'解釋為何兩個開關都閉合時，暖腳墊的功率最大。', r'Explain why the power of the foot warmer is greatest when both switches are closed.',
       r'兩個元件並聯，每個兩端都是 24 V，各自的功率與只閉合一個開關時相同 (1)；總功率是兩者之和（或：總電阻最小，由 $P=\dfrac{V^2}{R}$ 功率最大）(1)', r'The two elements are in parallel, each with 24 V across it, so each has the same power as when it alone is switched on (1); the total power is the sum of the two (or: the total resistance is smallest, so by $P=\dfrac{V^2}{R}$ the power is greatest) (1)', '1+1')],
    fig=f_s7))

V, Pw, m, T1, T2 = 220, 2200, 1.2, 25, 100
E = m * 4200 * (T2 - T1)
t_min = E / Pw
Q.append(sq(2, TP,
    r'一個電水煲標有「220 V，2200 W」，盛有 1.2 kg 的水，水温為 25 °C。電水煲接到 220 V 的電源，把水加熱至 100 °C。水的比熱容量為 4200 J kg$^{-1}$ °C$^{-1}$。',
    r'An electric kettle rated “220 V, 2200 W” holds 1.2 kg of water at 25 °C. It is connected to a 220 V supply and heats the water to 100 °C. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$.',
    [P(3, 3, r'求流經電水煲的電流和發熱元件的電阻。', r'Find the current through the kettle and the resistance of the heating element.',
       r'$I=\dfrac{2200}{220}=10$ A (1M+1A)；$R=\dfrac{220}{10}=22$ $\Omega$ (1A)', r'$I=\dfrac{2200}{220}=10$ A (1M+1A); $R=\dfrac{220}{10}=22$ $\Omega$ (1A)', '1M+1A+1A'),
     P(2, 3, r'假設發熱元件放出的能量全部轉移到水，求所需的時間。', r'Assuming all the energy given out by the heating element goes to the water, find the time needed.',
       fm(r'$E=mc\Delta T=1.2\times4200\times75=<<E>>$ J (1M)；$t=\dfrac{E}{P}=<<t>>$ s (1A)', E=sci(E), t=sf(t_min)),
       fm(r'$E=mc\Delta T=1.2\times4200\times75=<<E>>$ J (1M); $t=\dfrac{E}{P}=<<t>>$ s (1A)', E=sci(E), t=sf(t_min)), '1M+1A'),
     P(2, 3, r'實際上電水煲用了 200 s 才把水煮沸。求在這段時間內散失到周圍的能量，並提出一個原因。', r'In fact the kettle takes 200 s to boil the water. Find the energy lost to the surroundings in this time, and suggest one reason for the loss.',
       fm(r'$2200\times200-<<E>>=<<L>>$ J (1A)；部分能量用來加熱水煲本身，或經水煲表面散失到空氣中 (1)', E=sci(E), L=sci(2200 * 200 - E)),
       fm(r'$2200\times200-<<E>>=<<L>>$ J (1A); some energy heats the kettle itself or is lost from its surface to the air (1)', E=sci(E), L=sci(2200 * 200 - E)), '1A+1')]))

# P–I² 線圖
pts = [(0.05, 1.0), (0.10, 2.0), (0.15, 3.0), (0.20, 4.0), (0.25, 5.0)]
cell = 0.9


def g_s9():
    t = PIC + grid_axes(5, 5, cell, r'$I^2$ / A$^2$', r'$P$ / W', ['0', '0.05', '0.10', '0.15', '0.20', '0.25'], ['0', '1.0', '2.0', '3.0', '4.0', '5.0'])
    for x, y in pts:
        X, Y = x / 0.05 * cell, y / 1.0 * cell
        t += r'\draw (%g,%g) -- ++(0.09,0.09) (%g,%g) -- ++(0.09,-0.09) (%g,%g) -- ++(-0.09,0.09) (%g,%g) -- ++(-0.09,-0.09);' % (X, Y, X, Y, X, Y, X, Y)
    t += r'\draw[thick] (0,0) -- (%g,%g);' % (5 * cell, 5 * cell)
    return t + END


Q.append(sq(2, TP,
    r'一名學生改變流經一個電阻器的電流 $I$，並量度電阻器消耗的功率 $P$。圖示為 $P$ 對 $I^2$ 的線圖。',
    r'A student varies the current $I$ through a resistor and measures the power $P$ dissipated in it. The figure shows the graph of $P$ against $I^2$.',
    [P(2, 3, r'解釋為何這線圖顯示電阻器的電阻保持不變。', r'Explain why the graph shows that the resistance of the resistor stays constant.',
       r'線圖是一條通過原點的直線，即 $P\propto I^2$ (1)；由 $P=I^2R$，斜率 $=R$ 是常數 (1)', r'The graph is a straight line through the origin, i.e. $P\propto I^2$ (1); since $P=I^2R$, the slope $=R$ is constant (1)', '1+1'),
     P(2, 2, r'由線圖求電阻器的電阻。', r'Find the resistance of the resistor from the graph.',
       r'$R=$ 斜率 $=\dfrac{5.0-0}{0.25-0}$ (1M) $=20$ $\Omega$ (1A)', r'$R=$ slope $=\dfrac{5.0-0}{0.25-0}$ (1M) $=20$ $\Omega$ (1A)', '1M+1A'),
     P(2, 2, r'當電阻器消耗的功率為 3.2 W 時，求流經它的電流。', r'Find the current through the resistor when the power dissipated is 3.2 W.',
       r'$I^2=\dfrac{3.2}{20}=0.16$ A$^2$ (1M)；$I=0.40$ A (1A)', r'$I^2=\dfrac{3.2}{20}=0.16$ A$^2$ (1M); $I=0.40$ A (1A)', '1M+1A')],
    fig=g_s9()))

Vl, Pl, Vs = 12.0, 6.0, 16.0
Il = Pl / Vl
Vr = Vs - Vl
Rr = Vr / Il
Ptot = Vs * Il
frac = Pl / Ptot * 100
f_s10z = C(loop(0, 5.4, 0, 2.2, el('L', (0, 2.2), (2.7, 2.2), '12 V, 6.0 W') + r'\draw (2.7,2.2) to[vR,l={變阻器}] (5.4,2.2);', '16 V'))
f_s10e = C(loop(0, 5.4, 0, 2.2, el('L', (0, 2.2), (2.7, 2.2), '12 V, 6.0 W') + r'\draw (2.7,2.2) to[vR,l={rheostat}] (5.4,2.2);', '16 V'))
Q.append(sq(2, TP,
    r'一個標有「12 V，6.0 W」的汽車燈泡與一個變阻器串聯，接到一個 16 V 的直流電源（內電阻可忽略不計），如圖所示。假設燈泡的電阻保持不變。',
    r'A car lamp rated “12 V, 6.0 W” is connected in series with a rheostat to a 16 V d.c. supply (internal resistance negligible), as shown. Assume the resistance of the lamp stays constant.',
    [P(3, 3, r'燈泡正常發亮時，求電路中的電流和變阻器接入電路的電阻。', r'When the lamp lights normally, find the current in the circuit and the resistance of the rheostat in use.',
       fm(r'$I=\dfrac{6.0}{12}=<<I>>$ A (1A)；變阻器兩端電壓 $=16-12=<<Vr>>$ V (1M)；$R=\dfrac{<<Vr>>}{<<I>>}=<<R>>$ $\Omega$ (1A)', I=sf(Il, 2), Vr=sf(Vr, 2), R=sf(Rr, 2)),
       fm(r'$I=\dfrac{6.0}{12}=<<I>>$ A (1A); voltage across rheostat $=16-12=<<Vr>>$ V (1M); $R=\dfrac{<<Vr>>}{<<I>>}=<<R>>$ $\Omega$ (1A)', I=sf(Il, 2), Vr=sf(Vr, 2), R=sf(Rr, 2)), '1A+1M+1A'),
     P(2, 2, r'求此時電源輸出的總功率，以及其中有多少百分比由燈泡消耗。', r'Find the total power delivered by the supply now, and the percentage of it consumed by the lamp.',
       fm(r'$P=VI=16\times<<I>>=<<Pt>>$ W (1A)；$\dfrac{6.0}{<<Pt>>}\times100\%=<<f>>\%$ (1A)', I=sf(Il, 2), Pt=sf(Ptot, 2), f=sf(frac, 3)),
       fm(r'$P=VI=16\times<<I>>=<<Pt>>$ W (1A); $\dfrac{6.0}{<<Pt>>}\times100\%=<<f>>\%$ (1A)', I=sf(Il, 2), Pt=sf(Ptot, 2), f=sf(frac, 3)), '1A+1A'),
     P(2, 3, r'現調節變阻器，使它接入電路的電阻增加。燈泡的亮度有甚麼改變？解釋你的答案。', r'The rheostat is now adjusted so that its resistance in the circuit increases. How does the brightness of the lamp change? Explain your answer.',
       r'燈泡變暗 (1)。總電阻增加，電流減少；燈泡電阻不變，由 $P=I^2R$，燈泡功率減少 (1)', r'The lamp becomes dimmer (1). The total resistance increases so the current decreases; with the lamp resistance constant, $P=I^2R$ decreases (1)', '1+1')],
    fig_zh=f_s10z, fig_en=f_s10e))
assert sf(Rr, 2) == '8.0' and sf(Ptot, 2) == '8.0' and sf(frac, 3) == '75.0'


def two_circuits(L, ra, rb, v):
    cap = {'zh': ['電路 1', '電路 2'], 'en': ['Circuit 1', 'Circuit 2']}[L]
    c1 = loop(0, 3.4, 0, 2.2, par2(0, 3.4, 2.2, 0.7, ('R', 'A'), ('R', 'B')), v) + lab((1.7, -1.0), cap[0], 'below')
    c2 = loop(0, 4.4, 0, 2.2, el('R', (0, 2.2), (2.2, 2.2), 'A') + el('R', (2.2, 2.2), (4.4, 2.2), 'B'), v) + lab((2.2, -1.0), cap[1], 'below')
    return PIC + c1 + shift(4.6, c2) + END


Ra, Rb, V = 10, 40, 20
I = V / (Ra + Rb)
Q.append(sq(2, TP,
    r'兩條發熱線 A（10 $\Omega$）和 B（40 $\Omega$）以兩種方法接到一個 20 V 的電源（內電阻可忽略不計）：電路 1 中兩者並聯，電路 2 中兩者串聯，如圖所示。假設發熱線的電阻保持不變。',
    r'Two heating wires A (10 $\Omega$) and B (40 $\Omega$) are connected to a 20 V supply (internal resistance negligible) in two ways: in parallel in circuit 1 and in series in circuit 2, as shown. Assume the resistances of the wires stay constant.',
    [P(2, 2, r'求電路 1 中 A 和 B 各自的功率。', r'Find the power of A and of B in circuit 1.',
       r'$P_A=\dfrac{20^2}{10}=40$ W (1A)；$P_B=\dfrac{20^2}{40}=10$ W (1A)', r'$P_A=\dfrac{20^2}{10}=40$ W (1A); $P_B=\dfrac{20^2}{40}=10$ W (1A)', '1A+1A'),
     P(3, 3, r'求電路 2 中 A 和 B 各自的功率。', r'Find the power of A and of B in circuit 2.',
       fm(r'$I=\dfrac{20}{10+40}=<<I>>$ A (1M)；$P_A=<<I>>^2\times10=<<a>>$ W (1A)；$P_B=<<I>>^2\times40=<<b>>$ W (1A)', I=sf(I, 2), a=sf(I * I * Ra, 2), b=sf(I * I * Rb, 2)),
       fm(r'$I=\dfrac{20}{10+40}=<<I>>$ A (1M); $P_A=<<I>>^2\times10=<<a>>$ W (1A); $P_B=<<I>>^2\times40=<<b>>$ W (1A)', I=sf(I, 2), a=sf(I * I * Ra, 2), b=sf(I * I * Rb, 2)), '1M+1A+1A'),
     P(2, 3, r'一名學生說：「電阻較大的發熱線一定產生較多熱。」評論這說法。', r'A student says, “The heating wire with the larger resistance always produces more heat.” Comment on this statement.',
       r'只在串聯時正確：電流相同，由 $P=I^2R$，B 的功率較大 (1)。並聯時電壓相同，由 $P=\dfrac{V^2}{R}$，電阻較小的 A 功率較大，所以說法不一定正確 (1)', r'It is true only in series: the current is the same, so by $P=I^2R$ B has the greater power (1). In parallel the voltage is the same, so by $P=\dfrac{V^2}{R}$ the smaller resistance A has the greater power; so the statement is not always true (1)', '1+1')],
    fig_zh=two_circuits('zh', Ra, Rb, '20 V'), fig_en=two_circuits('en', Ra, Rb, '20 V')))

n, Vl, Pl = 8, 12, 1.5
Q.append(sq(2, TP,
    r'一套模型火車佈景有 8 盞相同的燈泡，每盞標有「12 V，1.5 W」。所有燈泡並聯後接到一個 12 V 的電源（內電阻可忽略不計）。假設燈泡的電阻保持不變。',
    r'A model railway layout has 8 identical lamps, each rated “12 V, 1.5 W”. All the lamps are connected in parallel to a 12 V supply (internal resistance negligible). Assume the lamp resistances stay constant.',
    [P(2, 2, r'求電源輸出的總電流。', r'Find the total current from the supply.',
       r'總功率 $=8\times1.5=12$ W (1M)；$I=\dfrac{12}{12}=1.0$ A (1A)', r'Total power $=8\times1.5=12$ W (1M); $I=\dfrac{12}{12}=1.0$ A (1A)', '1M+1A'),
     P(2, 2, r'求 8 盞燈泡組合的等效電阻。', r'Find the equivalent resistance of the 8 lamps together.',
       r'每盞 $R=\dfrac{12^2}{1.5}=96$ $\Omega$ (1M)；$\dfrac{96}{8}=12$ $\Omega$（或 $\dfrac{12}{1.0}$）(1A)', r'Each lamp $R=\dfrac{12^2}{1.5}=96$ $\Omega$ (1M); $\dfrac{96}{8}=12$ $\Omega$ (or $\dfrac{12}{1.0}$) (1A)', '1M+1A'),
     P(2, 3, r'其中一盞燈泡被拆走。其餘燈泡的亮度和電源輸出的電流有甚麼改變？解釋你的答案。', r'One of the lamps is removed. How do the brightness of the other lamps and the current from the supply change? Explain your answer.',
       r'其餘燈泡的亮度不變，因為每盞兩端仍是 12 V，功率仍為 1.5 W (1)；電源電流減少（至 0.875 A），因為少了一條支路 (1)', r'The other lamps stay equally bright, since each still has 12 V across it and dissipates 1.5 W (1); the supply current decreases (to 0.875 A) because there is one branch fewer (1)', '1+1')]))

V, R, m, c, dT = 24, 2.4, 0.40, 900, 35
Pw = V * V / R
E = m * c * dT
Q.append(sq(2, TP,
    r'一部 3D 打印機的加熱平台由一個 2.4 $\Omega$ 的發熱元件加熱，接到 24 V 的直流電源（內電阻可忽略不計）。平台是一塊質量 0.40 kg 的鋁板，鋁的比熱容量為 900 J kg$^{-1}$ °C$^{-1}$。',
    r'The heated bed of a 3D printer is heated by a 2.4 $\Omega$ heating element connected to a 24 V d.c. supply (internal resistance negligible). The bed is an aluminium plate of mass 0.40 kg; the specific heat capacity of aluminium is 900 J kg$^{-1}$ °C$^{-1}$.',
    [P(2, 2, r'求流經發熱元件的電流和它的功率。', r'Find the current through the heating element and its power.',
       fm(r'$I=\dfrac{24}{2.4}=10$ A (1A)；$P=VI=24\times10=<<P>>$ W (1A)', P=sf(Pw)), fm(r'$I=\dfrac{24}{2.4}=10$ A (1A); $P=VI=24\times10=<<P>>$ W (1A)', P=sf(Pw)), '1A+1A'),
     P(2, 3, r'假設能量全部轉移到鋁板，求把鋁板由 25 °C 加熱至 60 °C 所需的時間。', r'Assuming all the energy goes to the plate, find the time needed to heat the plate from 25 °C to 60 °C.',
       fm(r'$E=mc\Delta T=0.40\times900\times35=<<E>>$ J (1M)；$t=\dfrac{<<E>>}{240}=<<t>>$ s (1A)', E=sf(E), t=sf(E / Pw)),
       fm(r'$E=mc\Delta T=0.40\times900\times35=<<E>>$ J (1M); $t=\dfrac{<<E>>}{240}=<<t>>$ s (1A)', E=sf(E), t=sf(E / Pw)), '1M+1A'),
     P(2, 3, r'發熱元件變熱後，它的電阻略為增加。這對發熱元件的功率有甚麼影響？解釋你的答案。', r'As the heating element gets hot, its resistance increases slightly. What effect does this have on the power of the element? Explain your answer.',
       r'功率減少 (1)。電源電壓 24 V 不變，由 $P=\dfrac{V^2}{R}$，$R$ 增加則 $P$ 減少 (1)', r'The power decreases (1). The supply voltage stays at 24 V, so by $P=\dfrac{V^2}{R}$, as $R$ increases $P$ decreases (1)', '1+1')]))

Rc, I = 0.15, 8.0
Q.append(sq(2, TP,
    r'一個電暖爐經一條拖板線接到電源，流經電暖爐的電流為 8.0 A。拖板線兩條導線的總電阻為 0.15 $\Omega$。',
    r'A heater is connected to the mains through an extension cable, and the current through the heater is 8.0 A. The total resistance of the two wires of the cable is 0.15 $\Omega$.',
    [P(2, 2, r'求拖板線浪費的功率。', r'Find the power wasted in the extension cable.',
       fm(r'$P=I^2R=8.0^2\times0.15$ (1M) $=<<P>>$ W (1A)', P=sf(I * I * Rc, 2)), fm(r'$P=I^2R=8.0^2\times0.15$ (1M) $=<<P>>$ W (1A)', P=sf(I * I * Rc, 2)), '1M+1A'),
     P(1, 2, r'求拖板線兩端的電壓。', r'Find the voltage across the extension cable.',
       fm(r'$V=IR=8.0\times0.15=<<V>>$ V (1A)', V=sf(I * Rc, 2)), fm(r'$V=IR=8.0\times0.15=<<V>>$ V (1A)', V=sf(I * Rc, 2)), '1A'),
     P(2, 3, r'解釋為何用導線較粗的拖板線可以減少浪費的功率。', r'Explain why an extension cable with thicker wires wastes less power.',
       r'導線較粗，截面積較大，由 $R=\dfrac{\rho l}{A}$，電阻較小 (1)；電流相同時，由 $P=I^2R$，浪費的功率較少 (1)', r'Thicker wires have a larger cross-sectional area, so by $R=\dfrac{\rho l}{A}$ their resistance is smaller (1); for the same current, $P=I^2R$ is smaller, so less power is wasted (1)', '1+1')]))

# ---- 難 ----
f_s16 = C(loop(0, 5.4, 0, 2.4, par2(0, 5.4, 2.4, 0.8, ('R', r'$R_1$'),
    el('S', (0, 1.6), (2.7, 1.6), 'S', 'l_') + el('R', (2.7, 1.6), (5.4, 1.6), r'$R_2$', 'l_')), '12 V'))
Q.append(sq(3, TP,
    r'圖示為一個孵蛋器加熱裝置的電路，接到 12 V 的直流電源（內電阻可忽略不計）。$R_1$ 和 $R_2$ 是發熱元件。開關 S 斷開時加熱裝置的功率為 18 W，S 閉合時為 30 W。假設發熱元件的電阻保持不變。',
    r'The figure shows the circuit of the heater in an egg incubator, connected to a 12 V d.c. supply (internal resistance negligible). $R_1$ and $R_2$ are heating elements. The power of the heater is 18 W when switch S is open and 30 W when S is closed. Assume the resistances of the elements stay constant.',
    [P(2, 3, r'解釋為何閉合 S 會令功率增加。', r'Explain why closing S increases the power.',
       r'S 閉合後 $R_2$ 與 $R_1$ 並聯，總電阻減少 (1)；電壓不變，由 $P=\dfrac{V^2}{R}$，總功率增加（或：$R_1$ 的功率不變，再加上 $R_2$ 的功率）(1)', r'When S is closed, $R_2$ is connected in parallel with $R_1$ and the total resistance decreases (1); with the voltage unchanged, $P=\dfrac{V^2}{R}$ increases (or: $R_1$’s power is unchanged and $R_2$’s power is added) (1)', '1+1'),
     P(2, 2, r'求 $R_1$。', r'Find $R_1$.',
       r'$R_1=\dfrac{V^2}{P}=\dfrac{12^2}{18}$ (1M) $=8.0$ $\Omega$ (1A)', r'$R_1=\dfrac{V^2}{P}=\dfrac{12^2}{18}$ (1M) $=8.0$ $\Omega$ (1A)', '1M+1A'),
     P(2, 3, r'求 $R_2$。', r'Find $R_2$.',
       r'$R_2$ 的功率 $=30-18=12$ W (1M)；$R_2=\dfrac{12^2}{12}=12$ $\Omega$ (1A)', r'Power of $R_2=30-18=12$ W (1M); $R_2=\dfrac{12^2}{12}=12$ $\Omega$ (1A)', '1M+1A'),
     P(1, 2, r'求 S 閉合時電源輸出的電流。', r'Find the current from the supply when S is closed.',
       r'$I=\dfrac{30}{12}=2.5$ A (1A)', r'$I=\dfrac{30}{12}=2.5$ A (1A)', '1A')],
    fig=f_s16))

Vl, Il, Vs = 2.5, 0.30, 220
N = round(Vs / Vl)
Rl = Vl / Il
I2 = Vs / ((N - 1) * Rl)
Q.append(sq(3, TP,
    r'一串聖誕燈由若干個相同的小燈泡串聯而成，接到 220 V 的電源。每個小燈泡標有「2.5 V，0.30 A」，所有燈泡都正常發亮。假設燈泡的電阻保持不變。',
    r'A string of Christmas lights consists of a number of identical small lamps connected in series to a 220 V supply. Each lamp is rated “2.5 V, 0.30 A” and all the lamps light normally. Assume the lamp resistances stay constant.',
    [P(1, 2, r'求這串燈有多少個小燈泡。', r'Find the number of lamps in the string.',
       fm(r'$N=\dfrac{220}{2.5}=<<N>>$ (1A)', N=N), fm(r'$N=\dfrac{220}{2.5}=<<N>>$ (1A)', N=N), '1A'),
     P(2, 2, r'求整串燈的總功率。', r'Find the total power of the string.',
       r'$P=VI=220\times0.30$ (1M) $=66$ W (1A)', r'$P=VI=220\times0.30$ (1M) $=66$ W (1A)', '1M+1A'),
     P(2, 3, r'其中一個小燈泡的燈絲燒斷後，燈泡內的特別裝置令它兩端短路（電阻變為零），其餘燈泡繼續亮着。其餘燈泡會變亮還是變暗？解釋你的答案。', r'When the filament of one lamp breaks, a special device inside it short-circuits the lamp (its resistance becomes zero) and the other lamps stay lit. Do the other lamps become brighter or dimmer? Explain your answer.',
       r'變亮 (1)。總電阻減少，電流增加（或：每個燈泡分得的電壓增加），由 $P=I^2R$ 每個燈泡的功率增加 (1)', r'Brighter (1). The total resistance decreases so the current increases (or: each lamp gets a larger share of the voltage); by $P=I^2R$ each lamp’s power increases (1)', '1+1'),
     P(2, 3, r'求此時每個亮着的燈泡的功率。', r'Find the power of each lit lamp now.',
       fm(r'$R=\dfrac{2.5}{0.30}=<<R>>$ $\Omega$；$I=\dfrac{220}{<<n>>\times<<R>>}=<<I>>$ A (1M)；$P=I^2R=<<P>>$ W (1A)', R=sf(Rl), n=N - 1, I=sf(I2), P=sf(I2 * I2 * Rl)),
       fm(r'$R=\dfrac{2.5}{0.30}=<<R>>$ $\Omega$; $I=\dfrac{220}{<<n>>\times<<R>>}=<<I>>$ A (1M); $P=I^2R=<<P>>$ W (1A)', R=sf(Rl), n=N - 1, I=sf(I2), P=sf(I2 * I2 * Rl)), '1M+1A')]))

pts18 = [(0.05, 1.8), (0.10, 3.6), (0.15, 5.4), (0.20, 7.2)]
c18 = 1.2


def g_s18():
    t = PIC + grid_axes(4, 4, c18, r'$\dfrac{1}{R}$ / $\Omega^{-1}$', r'$P$ / W', ['0', '0.05', '0.10', '0.15', '0.20'], ['0', '2.0', '4.0', '6.0', '8.0'])
    for x, y in pts18:
        X, Y = x / 0.05 * c18, y / 2.0 * c18
        t += r'\draw (%g,%g) -- ++(0.09,0.09) (%g,%g) -- ++(0.09,-0.09) (%g,%g) -- ++(-0.09,0.09) (%g,%g) -- ++(-0.09,-0.09);' % (X, Y, X, Y, X, Y, X, Y)
    t += r'\draw[thick] (0,0) -- (%g,%g);' % (4 * c18, 7.2 / 2.0 * c18)
    return t + END


slope = 7.2 / 0.20
Q.append(sq(3, TP,
    r'一名學生把不同電阻 $R$ 的電阻器逐一接到同一個電壓恆定的電源（內電阻可忽略不計），並量度每個電阻器消耗的功率 $P$。圖示為 $P$ 對 $\dfrac{1}{R}$ 的線圖。',
    r'A student connects resistors of different resistances $R$, one at a time, to the same supply of constant voltage (internal resistance negligible), and measures the power $P$ dissipated in each. The figure shows the graph of $P$ against $\dfrac{1}{R}$.',
    [P(2, 3, r'解釋為何線圖是一條通過原點的直線。', r'Explain why the graph is a straight line through the origin.',
       r'每個電阻器兩端的電壓 $V$ 相同 (1)；$P=\dfrac{V^2}{R}=V^2\times\dfrac{1}{R}$，所以 $P\propto\dfrac{1}{R}$ (1)', r'The voltage $V$ across each resistor is the same (1); $P=\dfrac{V^2}{R}=V^2\times\dfrac{1}{R}$, so $P\propto\dfrac{1}{R}$ (1)', '1+1'),
     P(2, 3, r'由線圖求電源電壓。', r'Find the supply voltage from the graph.',
       fm(r'斜率 $=V^2=\dfrac{7.2}{0.20}=<<k>>$ V$^2$ (1M)；$V=6.0$ V (1A)', k=sf(slope, 2)), fm(r'Slope $=V^2=\dfrac{7.2}{0.20}=<<k>>$ V$^2$ (1M); $V=6.0$ V (1A)', k=sf(slope, 2)), '1M+1A'),
     P(1, 2, r'預測一個 18 $\Omega$ 的電阻器接到這電源時消耗的功率。', r'Predict the power dissipated when an 18 $\Omega$ resistor is connected to this supply.',
       r'$P=\dfrac{36}{18}=2.0$ W (1A)', r'$P=\dfrac{36}{18}=2.0$ W (1A)', '1A'),
     P(2, 3, r'另一名學生說：「由 $P=I^2R$ 可知，電阻越大，功率越大。」解釋為何這說法不適用於這個實驗。', r'Another student says, “From $P=I^2R$, the larger the resistance, the greater the power.” Explain why this does not apply to this experiment.',
       r'實驗中電壓固定，電阻增加時電流會減少 (1)；$I$ 不是常數，應用 $P=\dfrac{V^2}{R}$，電阻越大功率越小 (1)', r'In this experiment the voltage is fixed, so the current decreases as the resistance increases (1); $I$ is not constant, so $P=\dfrac{V^2}{R}$ applies and the power decreases as $R$ increases (1)', '1+1')],
    fig=g_s18()))

f_s19 = C(loop(0, 6.4, 0, 2.6,
    el('L', (0, 2.6), (2.2, 2.6), 'A') + W((2.2, 2.6), (2.6, 2.6)) +
    par2(2.6, 6.4, 2.6, 0.8, ('L', 'B'), el('L', (2.6, 1.8), (4.5, 1.8), 'C', 'l_') + el('L', (4.5, 1.8), (6.4, 1.8), 'D', 'l_')), '12 V'))
Rl, V = 6.0, 12
Rt = Rl + par(Rl, 2 * Rl)
I = V / Rt
Vp = I * par(Rl, 2 * Rl)
Q.append(sq(3, TP,
    r'四個相同的燈泡 A、B、C 和 D 如圖所示接到一個 12 V 的電池組（內電阻可忽略不計）。每個燈泡的電阻為 6.0 $\Omega$，並保持不變。',
    r'Four identical lamps A, B, C and D are connected to a 12 V battery (internal resistance negligible) as shown. Each lamp has a constant resistance of 6.0 $\Omega$.',
    [P(3, 4, r'求流經 A 和流經 B 的電流。', r'Find the current through A and the current through B.',
       fm(r'並聯部分 $=\dfrac{6\times12}{6+12}=4.0$ $\Omega$，總電阻 $=10$ $\Omega$ (1M)；$I_A=\dfrac{12}{10}=1.2$ A (1A)；B 兩端 $=1.2\times4.0=4.8$ V，$I_B=\dfrac{4.8}{6.0}=0.80$ A (1A)'),
       fm(r'Parallel part $=\dfrac{6\times12}{6+12}=4.0$ $\Omega$, total $=10$ $\Omega$ (1M); $I_A=\dfrac{12}{10}=1.2$ A (1A); voltage across B $=1.2\times4.0=4.8$ V, $I_B=\dfrac{4.8}{6.0}=0.80$ A (1A)'), '1M+1A+1A'),
     P(2, 2, r'求 A 和 C 的功率。', r'Find the power of A and of C.',
       fm(r'$P_A=1.2^2\times6.0=<<a>>$ W (1A)；$I_C=1.2-0.80=0.40$ A，$P_C=0.40^2\times6.0=<<c>>$ W (1A)', a=sf(I * I * Rl), c=sf(0.4 ** 2 * Rl, 2)),
       fm(r'$P_A=1.2^2\times6.0=<<a>>$ W (1A); $I_C=1.2-0.80=0.40$ A, $P_C=0.40^2\times6.0=<<c>>$ W (1A)', a=sf(I * I * Rl), c=sf(0.4 ** 2 * Rl, 2)), '1A+1A'),
     P(3, 4, r'C 的燈絲突然燒斷。A 和 B 的亮度有甚麼改變？解釋你的答案。', r'The filament of C suddenly breaks. How does the brightness of A and of B change? Explain your answer.',
       r'C–D 支路斷開，總電阻增加至 12 $\Omega$，電流減至 1.0 A，所以 A 變暗 (1+1)；A 兩端的電壓減至 6.0 V，B 兩端的電壓增至 6.0 V（大於 4.8 V），所以 B 變亮 (1)', r'The C–D branch is broken, so the total resistance rises to 12 $\Omega$ and the current falls to 1.0 A: A becomes dimmer (1+1); the voltage across A falls to 6.0 V and that across B rises to 6.0 V (more than 4.8 V), so B becomes brighter (1)', '1+1+1')],
    fig=f_s19))

c20 = 0.75


def g_s20():
    t = PIC + grid_axes(6, 6, c20, r'$t$ / s', r'$T$ / °C', ['0', '50', '100', '150', '200', '250', '300'], ['0', '10', '20', '30', '40', '50', '60'])
    t += r'\draw[thick] (0,%g) -- (%g,%g);' % (20 / 10 * c20, 6 * c20, 50 / 10 * c20)
    return t + END


m, c = 0.20, 4200
rate = (50 - 20) / 300
Pw = m * c * rate
I = Pw / 24
Q.append(sq(3, TP,
    r'一個浸沒式電熱器接到 24 V 的直流電源（內電阻可忽略不計），用來加熱 0.20 kg 的水。圖示為水温 $T$ 隨時間 $t$ 的變化。水的比熱容量為 4200 J kg$^{-1}$ °C$^{-1}$。',
    r'An immersion heater connected to a 24 V d.c. supply (internal resistance negligible) is used to heat 0.20 kg of water. The figure shows how the water temperature $T$ varies with time $t$. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$.',
    [P(1, 2, r'由線圖求水温上升的速率。', r'Find the rate of rise of the water temperature from the graph.',
       r'$\dfrac{50-20}{300}=0.10$ °C s$^{-1}$ (1A)', r'$\dfrac{50-20}{300}=0.10$ °C s$^{-1}$ (1A)', '1A'),
     P(2, 2, r'求水每秒吸收的能量。', r'Find the energy absorbed by the water per second.',
       fm(r'$\dfrac{E}{t}=mc\dfrac{\Delta T}{t}=0.20\times4200\times0.10$ (1M) $=<<P>>$ W (1A)', P=sf(Pw, 2)), fm(r'$\dfrac{E}{t}=mc\dfrac{\Delta T}{t}=0.20\times4200\times0.10$ (1M) $=<<P>>$ W (1A)', P=sf(Pw, 2)), '1M+1A'),
     P(2, 3, r'假設電熱器放出的能量全部被水吸收，求流經電熱器的電流和電熱器的電阻。', r'Assuming all the energy from the heater is absorbed by the water, find the current through the heater and its resistance.',
       fm(r'$I=\dfrac{84}{24}=<<I>>$ A (1A)；$R=\dfrac{24}{<<I>>}=<<R>>$ $\Omega$ (1A)', I=sf(I, 2), R=sf(24 / I)), fm(r'$I=\dfrac{84}{24}=<<I>>$ A (1A); $R=\dfrac{24}{<<I>>}=<<R>>$ $\Omega$ (1A)', I=sf(I, 2), R=sf(24 / I)), '1A+1A'),
     P(2, 3, r'實際上有部分能量散失到周圍。電熱器的實際功率比 (b) 的結果大還是小？這會令 (c) 求得的電阻偏大還是偏小？', r'In fact some energy is lost to the surroundings. Is the actual power of the heater larger or smaller than the result in (b)? Does this make the resistance found in (c) too large or too small?',
       r'實際功率較大，因為電熱器放出的能量有部分沒有被水吸收 (1)；$R=\dfrac{V^2}{P}$，真正的 $P$ 較大，所以 (c) 求得的電阻偏大 (1)', r'Larger, because part of the energy given out by the heater is not absorbed by the water (1); $R=\dfrac{V^2}{P}$ and the true $P$ is larger, so the resistance found in (c) is too large (1)', '1+1')],
    fig=g_s20()))

# =====================================================================
# 串聯與並聯電阻 SQ（10）：易 3、中 5、難 2
# =====================================================================

f_ns1 = C(loop(0, 5.2, 0, 2.4, el('A', (0, 2.4), (1.8, 2.4)) + W((1.8, 2.4), (2.4, 2.4)) +
               par2(2.4, 5.2, 2.4, 0.75, ('R', ohm(4)), ('R', ohm(12))), '6.0 V'))
Q.append(sq(1, TN,
    r'一個 4 $\Omega$ 和一個 12 $\Omega$ 的電阻器並聯後，與一個安培計串聯，接到一個 6.0 V 的電池組（內電阻可忽略不計），如圖所示。',
    r'A 4 $\Omega$ resistor and a 12 $\Omega$ resistor are connected in parallel and then in series with an ammeter to a 6.0 V battery (internal resistance negligible), as shown.',
    [P(2, 2, r'求兩個電阻器的等效電阻。', r'Find the equivalent resistance of the two resistors.',
       r'$\dfrac{1}{R}=\dfrac{1}{4}+\dfrac{1}{12}$ (1M)；$R=3$ $\Omega$ (1A)', r'$\dfrac{1}{R}=\dfrac{1}{4}+\dfrac{1}{12}$ (1M); $R=3$ $\Omega$ (1A)', '1M+1A'),
     P(2, 2, r'求流經每個電阻器的電流。', r'Find the current through each resistor.',
       r'$I_4=\dfrac{6.0}{4}=1.5$ A (1A)；$I_{12}=\dfrac{6.0}{12}=0.50$ A (1A)', r'$I_4=\dfrac{6.0}{4}=1.5$ A (1A); $I_{12}=\dfrac{6.0}{12}=0.50$ A (1A)', '1A+1A'),
     P(2, 2, r'求安培計的讀數，並用兩種方法驗證你的答案。', r'Find the ammeter reading, and verify your answer in two ways.',
       r'$I=\dfrac{6.0}{3}=2.0$ A (1)；$1.5+0.50=2.0$ A，兩者相同 (1)', r'$I=\dfrac{6.0}{3}=2.0$ A (1); $1.5+0.50=2.0$ A, the same (1)', '1+1')],
    fig=f_ns1))

f_ns2 = C(loop(0, 6.0, 0, 2.2, el('R', (0, 2.2), (2.0, 2.2), ohm(2)) + el('R', (2.0, 2.2), (4.0, 2.2), ohm(3)) + el('R', (4.0, 2.2), (6.0, 2.2), ohm(5)), '12 V'))
Q.append(sq(1, TN,
    r'三個電阻器 2 $\Omega$、3 $\Omega$ 和 5 $\Omega$ 串聯後接到一個 12 V 的電池組（內電阻可忽略不計），如圖所示。',
    r'Three resistors of 2 $\Omega$, 3 $\Omega$ and 5 $\Omega$ are connected in series to a 12 V battery (internal resistance negligible), as shown.',
    [P(1, 1, r'求電路的總電阻。', r'Find the total resistance of the circuit.',
       r'$2+3+5=10$ $\Omega$ (1A)', r'$2+3+5=10$ $\Omega$ (1A)', '1A'),
     P(1, 1, r'求電路中的電流。', r'Find the current in the circuit.',
       r'$I=\dfrac{12}{10}=1.2$ A (1A)', r'$I=\dfrac{12}{10}=1.2$ A (1A)', '1A'),
     P(2, 2, r'求每個電阻器兩端的電壓。', r'Find the voltage across each resistor.',
       r'2 $\Omega$：2.4 V；3 $\Omega$：3.6 V；5 $\Omega$：6.0 V（全對 2，對兩個 1）', r'2 $\Omega$: 2.4 V; 3 $\Omega$: 3.6 V; 5 $\Omega$: 6.0 V (all correct 2; two correct 1)', '2'),
     P(2, 2, r'求 5 $\Omega$ 電阻器消耗的功率。', r'Find the power dissipated in the 5 $\Omega$ resistor.',
       r'$P=VI=6.0\times1.2$ (1M) $=7.2$ W (1A)', r'$P=VI=6.0\times1.2$ (1M) $=7.2$ W (1A)', '1M+1A')],
    fig=f_ns2))

Q.append(sq(1, TN,
    r'一輛汽車的兩盞頭燈並聯後接到 12 V 的汽車電池（內電阻可忽略不計），每盞頭燈標有「12 V，55 W」。假設頭燈的電阻保持不變。',
    r'The two headlamps of a car are connected in parallel to the 12 V car battery (internal resistance negligible). Each headlamp is rated “12 V, 55 W”. Assume the resistances of the headlamps stay constant.',
    [P(2, 3, r'寫出兩個頭燈以並聯方式連接的原因。', r'Give two reasons why the headlamps are connected in parallel.',
       r'每盞頭燈兩端都得到 12 V，能正常發亮 (1)；其中一盞燒壞，另一盞仍可亮着 (1)', r'Each headlamp gets the full 12 V and lights normally (1); if one headlamp fails, the other still works (1)', '1+1'),
     P(2, 2, r'求兩盞頭燈都亮着時，電池輸出的總電流。', r'Find the total current from the battery when both headlamps are on.',
       fm(r'$I=\dfrac{2\times55}{12}$ (1M) $=<<I>>$ A (1A)', I=sf(110 / 12)), fm(r'$I=\dfrac{2\times55}{12}$ (1M) $=<<I>>$ A (1A)', I=sf(110 / 12)), '1M+1A'),
     P(2, 2, r'求兩盞頭燈的等效電阻。', r'Find the equivalent resistance of the two headlamps.',
       fm(r'每盞 $R=\dfrac{12^2}{55}=<<r>>$ $\Omega$ (1M)；等效電阻 $=\dfrac{<<r>>}{2}=<<R>>$ $\Omega$ (1A)', r=sf(144 / 55), R=sf(144 / 110)),
       fm(r'Each $R=\dfrac{12^2}{55}=<<r>>$ $\Omega$ (1M); equivalent $=\dfrac{<<r>>}{2}=<<R>>$ $\Omega$ (1A)', r=sf(144 / 55), R=sf(144 / 110)), '1M+1A')]))

f_ns4 = C(loop(0, 5.4, 0, 2.4, el('R', (0, 2.4), (2.2, 2.4), ohm(5)) + W((2.2, 2.4), (2.8, 2.4)) +
               par2(2.8, 5.4, 2.4, 0.75, ('R', ohm(20)), ('R', ohm(30))), '8.5 V'))
Rt = 5 + par(20, 30)
I = 8.5 / Rt
Vp = I * par(20, 30)
Q.append(sq(2, TN,
    r'三個電阻器如圖所示接到一個 8.5 V 的電池組（內電阻可忽略不計）。',
    r'Three resistors are connected to an 8.5 V battery (internal resistance negligible) as shown.',
    [P(2, 2, r'求電路的總電阻。', r'Find the total resistance of the circuit.',
       r'並聯部分 $=\dfrac{20\times30}{20+30}=12$ $\Omega$ (1M)；總電阻 $=5+12=17$ $\Omega$ (1A)', r'Parallel part $=\dfrac{20\times30}{20+30}=12$ $\Omega$ (1M); total $=5+12=17$ $\Omega$ (1A)', '1M+1A'),
     P(1, 1, r'求流經電池組的電流。', r'Find the current through the battery.',
       r'$I=\dfrac{8.5}{17}=0.50$ A (1A)', r'$I=\dfrac{8.5}{17}=0.50$ A (1A)', '1A'),
     P(2, 2, r'求流經 20 $\Omega$ 電阻器的電流。', r'Find the current through the 20 $\Omega$ resistor.',
       r'並聯部分兩端 $=0.50\times12=6.0$ V (1M)；$I=\dfrac{6.0}{20}=0.30$ A (1A)', r'voltage across parallel part $=0.50\times12=6.0$ V (1M); $I=\dfrac{6.0}{20}=0.30$ A (1A)', '1M+1A'),
     P(2, 2, r'求 5 $\Omega$ 電阻器消耗的功率。', r'Find the power dissipated in the 5 $\Omega$ resistor.',
       r'$P=I^2R=0.50^2\times5$ (1M) $=1.25$ W (1A)', r'$P=I^2R=0.50^2\times5$ (1M) $=1.25$ W (1A)', '1M+1A')],
    fig=f_ns4))

f_ns5 = C(loop(0, 6.6, 0, 2.6, el('A', (0, 2.6), (1.4, 2.6)) + W((1.4, 2.6), (1.8, 2.6)) +
               par2(1.8, 6.6, 2.6, 0.8, el('R', (1.8, 3.4), (4.2, 3.4), r'$R_1$') + el('R', (4.2, 3.4), (6.6, 3.4), r'$R_2$'),
                    el('S', (1.8, 1.8), (3.6, 1.8), 'S', 'l_') + el('R', (3.6, 1.8), (6.6, 1.8), r'$R_3$', 'l_')), '6.0 V'))
I12 = 6.0 / (10 + 10); I3 = 6.0 / 10
assert abs(I12 - 0.30) < 1e-9 and abs(I12 + I3 - 0.90) < 1e-9
Q.append(sq(2, TN,
    r'在圖示的電路中，$R_1$、$R_2$ 和 $R_3$ 都是 10 $\Omega$ 的電阻器，電池組的電壓為 6.0 V（內電阻可忽略不計）。$R_1$ 與 $R_2$ 串聯成一條支路，開關 S 與 $R_3$ 串聯成另一條支路，兩條支路並聯。最初開關 S 斷開。',
    r'In the circuit shown, $R_1$, $R_2$ and $R_3$ are all 10 $\Omega$ resistors and the battery voltage is 6.0 V (internal resistance negligible). $R_1$ and $R_2$ in series form one branch, and switch S in series with $R_3$ forms another branch; the two branches are in parallel. Switch S is initially open.',
    [P(1, 2, r'求 S 斷開時安培計的讀數。', r'Find the ammeter reading when S is open.',
       r'$I=\dfrac{6.0}{10+10}=0.30$ A (1A)', r'$I=\dfrac{6.0}{10+10}=0.30$ A (1A)', '1A'),
     P(2, 2, r'求 S 閉合後安培計的讀數。', r'Find the ammeter reading after S is closed.',
       r'流經 $R_3$ 的電流 $=\dfrac{6.0}{10}=0.60$ A (1M)；安培計讀數 $=0.30+0.60=0.90$ A (1A)', r'Current through $R_3$ $=\dfrac{6.0}{10}=0.60$ A (1M); ammeter reading $=0.30+0.60=0.90$ A (1A)', '1M+1A'),
     P(2, 3, r'S 閉合後，$R_1$ 兩端的電壓有甚麼改變？解釋你的答案。', r'How does the voltage across $R_1$ change after S is closed? Explain your answer.',
       r'不變，仍為 3.0 V (1)；$R_1$–$R_2$ 支路直接接在電池組兩端，兩端的電壓仍是 6.0 V，電流仍為 0.30 A，所以 $R_1$ 兩端的電壓 $=0.30\times10=3.0$ V；閉合 S 只是多了一條支路，令總電流增加 (1)', r'It stays the same at 3.0 V (1); the $R_1$–$R_2$ branch is connected directly across the battery, so it still has 6.0 V across it and still carries 0.30 A, giving $0.30\times10=3.0$ V across $R_1$; closing S only adds another branch and increases the total current (1)', '1+1')],
    fig=f_ns5))

Q.append(sq(2, TN,
    r'一名學生有三個 6.0 $\Omega$ 的電阻器，每次都要把三個全部用上。',
    r'A student has three 6.0 $\Omega$ resistors and must use all three each time.',
    [P(2, 3, r'列出他可以得到的四個等效電阻值。', r'List the four values of equivalent resistance he can obtain.',
       r'18 $\Omega$（全串聯）、2.0 $\Omega$（全並聯）、9.0 $\Omega$（兩個並聯再串聯第三個）、4.0 $\Omega$（兩個串聯再並聯第三個）（全對 2，對兩至三個 1）', r'18 $\Omega$ (all series), 2.0 $\Omega$ (all parallel), 9.0 $\Omega$ (two in parallel, then in series with the third), 4.0 $\Omega$ (two in series, then in parallel with the third) (all correct 2; two or three correct 1)', '2'),
     P(1, 2, r'描述怎樣連接三個電阻器，以得到 4.0 $\Omega$ 的等效電阻。', r'Describe how to connect the three resistors to obtain an equivalent resistance of 4.0 $\Omega$.',
       r'把兩個串聯（12 $\Omega$），再與第三個並聯：$\dfrac{12\times6}{12+6}=4.0$ $\Omega$ (1)', r'Connect two in series (12 $\Omega$), then in parallel with the third: $\dfrac{12\times6}{12+6}=4.0$ $\Omega$ (1)', '1'),
     P(2, 3, r'把各種組合分別接到一個 6.0 V 的電源（內電阻可忽略不計）。哪一種組合消耗的總功率最大？求這功率。', r'Each combination is connected in turn to a 6.0 V supply (internal resistance negligible). Which combination dissipates the greatest total power? Find this power.',
       r'三個全並聯（等效電阻最小，$P=\dfrac{V^2}{R}$ 最大）(1)；$P=\dfrac{6.0^2}{2.0}=18$ W (1A)', r'All three in parallel (smallest equivalent resistance, so $P=\dfrac{V^2}{R}$ is greatest) (1); $P=\dfrac{6.0^2}{2.0}=18$ W (1A)', '1+1A')]))

Vd = [1.5, 3.0, 4.5, 6.0]
Id = [0.20, 0.40, 0.60, 0.80]
t_ns7 = tbl(4, [(r'$V$ / V', [sf(v, 2) for v in Vd]), (r'$I$ / A', [sf(i, 2) for i in Id])])
Q.append(sq(2, TN,
    r'一名學生要驗證一個 10 $\Omega$ 和一個 30 $\Omega$ 的電阻器並聯時的等效電阻。他把組合接到一個可調的直流電源，量度組合兩端的電壓 $V$ 和流經組合的總電流 $I$，結果如下表所示。',
    r'A student wants to verify the equivalent resistance of a 10 $\Omega$ resistor and a 30 $\Omega$ resistor in parallel. He connects the combination to an adjustable d.c. supply and measures the voltage $V$ across it and the total current $I$ through it. The results are shown in the table.',
    [P(3, 4, r'描述這個實驗的電路接法及如何取得多組數據。', r'Describe how the circuit is connected and how several sets of readings are obtained.',
       r'安培計與電阻器組合串聯（量度總電流）(1)；伏特計接在組合兩端 (1)；調節電源電壓（或用變阻器），記錄多組 $V$ 和 $I$ (1)', r'The ammeter in series with the combination (measuring the total current) (1); the voltmeter across the combination (1); adjust the supply voltage (or use a rheostat) and record several sets of $V$ and $I$ (1)', '1+1+1'),
     P(2, 2, r'由數據求組合的電阻。', r'Find the resistance of the combination from the data.',
       r'$R=\dfrac{V}{I}=\dfrac{6.0}{0.80}$（或其他一組）(1M) $=7.5$ $\Omega$ (1A)', r'$R=\dfrac{V}{I}=\dfrac{6.0}{0.80}$ (or any other set) (1M) $=7.5$ $\Omega$ (1A)', '1M+1A'),
     P(1, 2, r'計算理論值，並與 (b) 的結果比較。', r'Calculate the theoretical value and compare it with the result of (b).',
       r'$\dfrac{10\times30}{10+30}=7.5$ $\Omega$，與實驗結果相同 (1)', r'$\dfrac{10\times30}{10+30}=7.5$ $\Omega$, the same as the experimental result (1)', '1')],
    fig=t_ns7))

f_ns8 = C(loop(0, 6.0, 0, 2.2, el('L', (0, 2.2), (2.0, 2.2), 'X') + el('L', (2.0, 2.2), (4.0, 2.2), 'Y') + el('L', (4.0, 2.2), (6.0, 2.2), 'Z') +
               W((2.0, 2.2), (2.0, 3.1), (6.0, 3.1), (6.0, 2.2)) + dots((2.0, 2.2), (6.0, 2.2)), '6.0 V'))
Q.append(sq(2, TN,
    r'三個相同的燈泡 X、Y 和 Z 串聯後接到一個 6.0 V 的電池組（內電阻可忽略不計）。一名學生用一條電阻可忽略不計的導線，接在 Y 和 Z 兩者的兩端，如圖所示。假設燈泡的電阻保持不變。',
    r'Three identical lamps X, Y and Z are connected in series to a 6.0 V battery (internal resistance negligible). A student connects a wire of negligible resistance across Y and Z together, as shown. Assume the lamp resistances stay constant.',
    [P(2, 3, r'接上導線後，哪些燈泡亮着？解釋你的答案。', r'After the wire is connected, which lamp(s) light up? Explain your answer.',
       r'只有 X 亮着 (1)。導線把 Y 和 Z 短路，電流全部經導線流過，Y 和 Z 沒有電流 (1)', r'Only X lights up (1). The wire short-circuits Y and Z; all the current flows through the wire and none through Y and Z (1)', '1+1'),
     P(2, 2, r'接上導線後，X 的功率是原來的多少倍？', r'After the wire is connected, how many times the original power is the power of X?',
       r'原來 X 兩端 2.0 V，現在 6.0 V (1M)；$P=\dfrac{V^2}{R}$，功率變為 $3^2=9$ 倍 (1A)', r'Originally X had 2.0 V across it; now it has 6.0 V (1M); $P=\dfrac{V^2}{R}$, so the power becomes $3^2=9$ times (1A)', '1M+1A'),
     P(1, 2, r'若每個燈泡的額定值為「2.0 V，0.50 W」，接上導線後 X 可能會怎樣？', r'If each lamp is rated “2.0 V, 0.50 W”, what may happen to X after the wire is connected?',
       r'X 的功率（4.5 W）遠超額定值，燈絲可能燒斷 (1)', r'The power of X (4.5 W) is far above its rating, so its filament may burn out (1)', '1')],
    fig=f_ns8))

f_ns9 = C(loop(0, 6.2, 0, 2.4, W((0, 2.4), (1.0, 2.4)) + el('R', (1.0, 2.4), (3.4, 2.4), ohm(6), 'l_') + W((3.4, 2.4), (4.0, 2.4)) +
               W((1.0, 2.4), (1.0, 3.3)) + el('V', (1.0, 3.3), (3.4, 3.3)) + W((3.4, 3.3), (3.4, 2.4)) + dots((1.0, 2.4), (3.4, 2.4)) +
               par2(4.0, 6.2, 2.4, 0.75, ('R', '$R$'), ('R', ohm(12))), '12 V'))
I9 = 7.2 / 6
Vp = 12 - 7.2
I12b = Vp / 12
R = Vp / (I9 - I12b)
assert abs(R - 6) < 1e-9
Q.append(sq(2, TN,
    r'在圖示的電路中，一個 6 $\Omega$ 的電阻器與一個未知電阻 $R$ 和一個 12 $\Omega$ 電阻器的並聯組合串聯，接到一個 12 V 的電池組（內電阻可忽略不計）。接在 6 $\Omega$ 電阻器兩端的伏特計讀數為 7.2 V。假設伏特計的電阻極大。',
    r'In the circuit shown, a 6 $\Omega$ resistor is in series with a parallel combination of an unknown resistance $R$ and a 12 $\Omega$ resistor, connected to a 12 V battery (internal resistance negligible). The voltmeter connected across the 6 $\Omega$ resistor reads 7.2 V. Assume the voltmeter has a very high resistance.',
    [P(1, 1, r'求流經電池組的電流。', r'Find the current through the battery.',
       r'$I=\dfrac{7.2}{6}=1.2$ A (1A)', r'$I=\dfrac{7.2}{6}=1.2$ A (1A)', '1A'),
     P(3, 3, r'求 $R$。', r'Find $R$.',
       r'並聯部分兩端的電壓 $=12-7.2=4.8$ V (1M)；流經 12 $\Omega$ 的電流 $=\dfrac{4.8}{12}=0.40$ A，流經 $R$ 的電流 $=1.2-0.40=0.80$ A (1M)；$R=\dfrac{4.8}{0.80}=6$ $\Omega$ (1A)', r'Voltage across the parallel part $=12-7.2=4.8$ V (1M); current through 12 $\Omega$ $=\dfrac{4.8}{12}=0.40$ A, so current through $R$ $=1.2-0.40=0.80$ A (1M); $R=\dfrac{4.8}{0.80}=6$ $\Omega$ (1A)', '1M+1M+1A'),
     P(2, 2, r'求 $R$ 消耗的功率。', r'Find the power dissipated in $R$.',
       fm(r'$P=VI$ (1M) $=4.8\times0.80=<<P>>$ W (1A)', P=sf(Vp * (I9 - I12b))), fm(r'$P=VI$ (1M) $=4.8\times0.80=<<P>>$ W (1A)', P=sf(Vp * (I9 - I12b))), '1M+1A')],
    fig=f_ns9))

f_ns10 = C(term((-0.5, 2.2), 'X'), W((-0.5, 2.2), (0, 2.2)), el('R', (0, 2.2), (2.2, 2.2), r'$R_1=2\,\Omega$', 'l_'),
           el('R', (2.2, 2.2), (4.6, 2.2), r'$R_3=2\,\Omega$', 'l_'), el('R', (2.2, 2.2), (2.2, 0), r'$R_2=4\,\Omega$'),
           el('R', (4.6, 2.2), (4.6, 0), r'$R_4=2\,\Omega$'), W((4.6, 0), (-0.5, 0)), term((-0.5, 0), 'Y'),
           dots((2.2, 2.2), (2.2, 0)), lab((2.2, 2.2), 'A', 'above'))
Q.append(sq(3, TN,
    r'圖示的電阻網絡接在 X 和 Y 之間，X 和 Y 再接到一個 8.0 V 的電源（內電阻可忽略不計）。',
    r'The resistor network shown is connected between X and Y, which are connected to an 8.0 V supply (internal resistance negligible).',
    [P(2, 3, r'求 X 和 Y 之間的等效電阻。', r'Find the equivalent resistance between X and Y.',
       r'$R_3$ 與 $R_4$ 串聯 $=4$ $\Omega$，再與 $R_2$ 並聯 $=2$ $\Omega$ (1M)；$R_{XY}=2+2=4$ $\Omega$ (1A)', r'$R_3$ and $R_4$ in series $=4$ $\Omega$, in parallel with $R_2$ gives $2$ $\Omega$ (1M); $R_{XY}=2+2=4$ $\Omega$ (1A)', '1M+1A'),
     P(2, 3, r'求流經 $R_1$ 和 $R_2$ 的電流。', r'Find the current through $R_1$ and through $R_2$.',
       r'$I_1=\dfrac{8.0}{4}=2.0$ A (1A)；兩條支路電阻同為 4 $\Omega$，$I_2=1.0$ A (1A)', r'$I_1=\dfrac{8.0}{4}=2.0$ A (1A); both branches are 4 $\Omega$, so $I_2=1.0$ A (1A)', '1A+1A'),
     P(2, 3, r'哪個電阻器消耗的功率最大？求這功率。', r'Which resistor dissipates the greatest power? Find this power.',
       r'$R_1$ (1)；$P=2.0^2\times2=8.0$ W（$R_2$：4.0 W，$R_3$、$R_4$：各 2.0 W）(1A)', r'$R_1$ (1); $P=2.0^2\times2=8.0$ W ($R_2$: 4.0 W; $R_3$, $R_4$: 2.0 W each) (1A)', '1+1A'),
     P(1, 2, r'若把 $R_2$ 拆走，求流經 $R_1$ 的電流。', r'If $R_2$ is removed, find the current through $R_1$.',
       fm(r'$I=\dfrac{8.0}{2+2+2}=<<I>>$ A (1A)', I=sf(8 / 6)), fm(r'$I=\dfrac{8.0}{2+2+2}=<<I>>$ A (1A)', I=sf(8 / 6)), '1A')],
    fig=f_ns10))


# =====================================================================
# 短計算 S：電功率 13（易 5、中 6、難 2）、串並聯 7（易 2、中 4、難 1）
# =====================================================================
V, I = 220, 3.8
assert abs(V * I - 836) < 1e-9
Q.append(s(1, TP, 2, 2,
    r'一部三文治機接到 220 V 的電源時，流經它的電流為 3.8 A。求三文治機的功率。',
    r'A sandwich maker draws a current of 3.8 A from a 220 V supply. Find the power of the sandwich maker.',
    r'$P=VI=220\times3.8$ (1M) $=836$ W (1A)', r'$P=VI=220\times3.8$ (1M) $=836$ W (1A)'))

Q.append(s(1, TP, 2, 2,
    r'一盞汽車尾燈標有「12 V，21 W」。求尾燈正常發亮時流經它的電流。',
    r'A car rear lamp is rated “12 V, 21 W”. Find the current through it when it lights normally.',
    r'$I=\dfrac{P}{V}=\dfrac{21}{12}$ (1M) $=1.75$ A (1A)', r'$I=\dfrac{P}{V}=\dfrac{21}{12}$ (1M) $=1.75$ A (1A)'))

Q.append(s(1, TP, 2, 2,
    r'一個 330 $\Omega$ 的電阻器兩端的電壓為 5.0 V。求電阻器消耗的功率。',
    r'The voltage across a 330 $\Omega$ resistor is 5.0 V. Find the power dissipated in the resistor.',
    fm(r'$P=\dfrac{V^2}{R}=\dfrac{5.0^2}{330}$ (1M) $=<<P>>$ W (1A)', P=sf(25 / 330)), fm(r'$P=\dfrac{V^2}{R}=\dfrac{5.0^2}{330}$ (1M) $=<<P>>$ W (1A)', P=sf(25 / 330))))

Q.append(s(1, TP, 2, 2,
    r'一個 USB 暖手器接到 5.0 V 的電源，電流為 2.0 A。求暖手器在 15 分鐘內消耗的電能。',
    r'A USB hand warmer connected to a 5.0 V supply draws a current of 2.0 A. Find the electrical energy it consumes in 15 minutes.',
    r'$E=VIt=5.0\times2.0\times(15\times60)$ (1M) $=9000$ J（$9.0\times10^{3}$ J）(1A)', r'$E=VIt=5.0\times2.0\times(15\times60)$ (1M) $=9000$ J ($9.0\times10^{3}$ J) (1A)'))

Q.append(s(1, TP, 2, 2,
    r'流經一個 24 $\Omega$ 電阻器的電流為 0.25 A。求電阻器消耗的功率。',
    r'The current through a 24 $\Omega$ resistor is 0.25 A. Find the power dissipated in the resistor.',
    r'$P=I^2R=0.25^2\times24$ (1M) $=1.5$ W (1A)', r'$P=I^2R=0.25^2\times24$ (1M) $=1.5$ W (1A)'))

V, Pw = 220, 1800
Q.append(s(2, TP, 3, 3,
    r'一個電熨斗標有「220 V，1800 W」。求電熨斗正常運作時流經它的電流和發熱元件的電阻。',
    r'An electric iron is rated “220 V, 1800 W”. Find the current through it and the resistance of its heating element when it works normally.',
    fm(r'$I=\dfrac{1800}{220}$ (1M) $=<<I>>$ A (1A)；$R=\dfrac{220^2}{1800}=<<R>>$ $\Omega$ (1A)', I=sf(Pw / V), R=sf(V * V / Pw)),
    fm(r'$I=\dfrac{1800}{220}$ (1M) $=<<I>>$ A (1A); $R=\dfrac{220^2}{1800}=<<R>>$ $\Omega$ (1A)', I=sf(Pw / V), R=sf(V * V / Pw))))

R = 220 ** 2 / 1000
Q.append(s(2, TP, 3, 3,
    r'一個標有「220 V，1000 W」的電暖爐在電壓下降至 200 V 時使用。假設發熱元件的電阻保持不變，求電暖爐此時的功率。',
    r'A heater rated “220 V, 1000 W” is used when the supply voltage drops to 200 V. Assuming the resistance of the heating element stays constant, find the power of the heater now.',
    fm(r'$R=\dfrac{220^2}{1000}=<<R>>$ $\Omega$ (1M)；$P=\dfrac{200^2}{<<R>>}$ (1M) $=<<P>>$ W (1A)', R=sf(R), P=sf(200 ** 2 / R)),
    fm(r'$R=\dfrac{220^2}{1000}=<<R>>$ $\Omega$ (1M); $P=\dfrac{200^2}{<<R>>}$ (1M) $=<<P>>$ W (1A)', R=sf(R), P=sf(200 ** 2 / R))))

Q.append(s(2, TP, 2, 2,
    r'一個電器的功率為 18 W，流經它的電流為 1.5 A。每庫侖電荷流經電器時，有多少電能轉為其他形式的能量？',
    r'An appliance has a power of 18 W and the current through it is 1.5 A. How much electrical energy is converted into other forms for each coulomb of charge passing through the appliance?',
    r'每庫侖的能量 $=V=\dfrac{P}{I}=\dfrac{18}{1.5}$ (1M) $=12$ J (1A)', r'Energy per coulomb $=V=\dfrac{P}{I}=\dfrac{18}{1.5}$ (1M) $=12$ J (1A)'))

E = 0.50 * 4200 * 15
Q.append(s(2, TP, 2, 2,
    r'一個 300 W 的電熱器浸在 0.50 kg 的水中。假設能量全部被水吸收，求把水温提高 15 °C 所需的時間。水的比熱容量為 4200 J kg$^{-1}$ °C$^{-1}$。',
    r'A 300 W heater is immersed in 0.50 kg of water. Assuming all the energy is absorbed by the water, find the time needed to raise the water temperature by 15 °C. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$.',
    fm(r'$Pt=mc\Delta T$：$300t=0.50\times4200\times15$ (1M)；$t=<<t>>$ s (1A)', t=sf(E / 300)), fm(r'$Pt=mc\Delta T$: $300t=0.50\times4200\times15$ (1M); $t=<<t>>$ s (1A)', t=sf(E / 300))))

I = 10 / 20
Q.append(s(2, TP, 2, 3,
    r'一個 5.0 $\Omega$ 和一個 15 $\Omega$ 的電阻器串聯後接到一個 10 V 的電源（內電阻可忽略不計）。求 15 $\Omega$ 電阻器消耗的功率。',
    r'A 5.0 $\Omega$ resistor and a 15 $\Omega$ resistor are connected in series to a 10 V supply (internal resistance negligible). Find the power dissipated in the 15 $\Omega$ resistor.',
    fm(r'$I=\dfrac{10}{5.0+15}=0.50$ A (1M)；$P=I^2R=0.50^2\times15=<<P>>$ W (1A)', P=sf(I * I * 15)), fm(r'$I=\dfrac{10}{5.0+15}=0.50$ A (1M); $P=I^2R=0.50^2\times15=<<P>>$ W (1A)', P=sf(I * I * 15))))

I = 0.75 / 3.0
Qc = I * 60
Q.append(s(2, TP, 3, 3,
    r'一個標有「3.0 V，0.75 W」的燈泡正常發亮 1.0 分鐘。求這段時間內流經燈泡的電荷量，以及通過燈泡的電子數目。（電子電荷量 $=1.60\times10^{-19}$ C）',
    r'A lamp rated “3.0 V, 0.75 W” lights normally for 1.0 minute. Find the charge passing through the lamp in this time and the number of electrons passing through it. (Charge of an electron $=1.60\times10^{-19}$ C)',
    fm(r'$I=\dfrac{0.75}{3.0}=0.25$ A (1M)；$Q=It=0.25\times60=15$ C (1A)；$N=\dfrac{15}{1.60\times10^{-19}}=<<N>>$ (1A)', N=sci(Qc / 1.6e-19)),
    fm(r'$I=\dfrac{0.75}{3.0}=0.25$ A (1M); $Q=It=0.25\times60=15$ C (1A); $N=\dfrac{15}{1.60\times10^{-19}}=<<N>>$ (1A)', N=sci(Qc / 1.6e-19))))

Q.append(s(3, TP, 3, 3,
    r'一個標有「6.0 V，1.5 W」的燈泡要接到一個 9.0 V 的電池組（內電阻可忽略不計）。要令燈泡正常發亮，應把一個多大的電阻器與燈泡串聯？求這電阻器消耗的功率。',
    r'A lamp rated “6.0 V, 1.5 W” is to be connected to a 9.0 V battery (internal resistance negligible). What resistance should be connected in series with the lamp so that it lights normally? Find the power dissipated in this resistor.',
    r'$I=\dfrac{1.5}{6.0}=0.25$ A (1M)；$R=\dfrac{9.0-6.0}{0.25}=12$ $\Omega$ (1A)；$P=3.0\times0.25=0.75$ W (1A)', r'$I=\dfrac{1.5}{6.0}=0.25$ A (1M); $R=\dfrac{9.0-6.0}{0.25}=12$ $\Omega$ (1A); $P=3.0\times0.25=0.75$ W (1A)'))

Q.append(s(3, TP, 3, 4,
    r'一條均勻的金屬線接到電壓恆定的電源，功率為 40 W。把這條金屬線均勻地拉長至原來長度的 2 倍（體積不變），再接到同一電源。假設電阻率保持不變，求它的新功率。',
    r'A uniform metal wire connected to a supply of constant voltage has a power of 40 W. The wire is stretched uniformly to twice its original length (its volume unchanged) and connected to the same supply. Assuming the resistivity stays constant, find its new power.',
    r'長度變為 2 倍，截面積變為 $\dfrac{1}{2}$ (1M)；$R=\dfrac{\rho l}{A}$ 變為 4 倍 (1M)；$P=\dfrac{V^2}{R}=\dfrac{40}{4}=10$ W (1A)', r'The length doubles and the area halves (1M); $R=\dfrac{\rho l}{A}$ becomes 4 times (1M); $P=\dfrac{V^2}{R}=\dfrac{40}{4}=10$ W (1A)'))

# ---- 串並聯 S ----
Q.append(s(1, TN, 2, 2,
    r'三個 8.0 $\Omega$ 的電阻器並聯。求組合的等效電阻。',
    r'Three 8.0 $\Omega$ resistors are connected in parallel. Find the equivalent resistance of the combination.',
    fm(r'$\dfrac{1}{R}=\dfrac{3}{8.0}$ (1M)；$R=<<R>>$ $\Omega$ (1A)', R=sf(8 / 3)), fm(r'$\dfrac{1}{R}=\dfrac{3}{8.0}$ (1M); $R=<<R>>$ $\Omega$ (1A)', R=sf(8 / 3))))

Q.append(s(1, TN, 2, 2,
    r'一個 15 $\Omega$ 和一個 25 $\Omega$ 的電阻器串聯後接到一個 12 V 的電源（內電阻可忽略不計）。求電路中的電流。',
    r'A 15 $\Omega$ resistor and a 25 $\Omega$ resistor are connected in series to a 12 V supply (internal resistance negligible). Find the current in the circuit.',
    r'$R=15+25=40$ $\Omega$ (1M)；$I=\dfrac{12}{40}=0.30$ A (1A)', r'$R=15+25=40$ $\Omega$ (1M); $I=\dfrac{12}{40}=0.30$ A (1A)'))

Q.append(s(2, TN, 3, 3,
    r'一個 12 $\Omega$ 和一個 24 $\Omega$ 的電阻器並聯後接到一個 8.0 V 的電源（內電阻可忽略不計）。求電源輸出的總電流和兩個電阻器消耗的總功率。',
    r'A 12 $\Omega$ resistor and a 24 $\Omega$ resistor are connected in parallel to an 8.0 V supply (internal resistance negligible). Find the total current from the supply and the total power dissipated in the two resistors.',
    r'$R=\dfrac{12\times24}{12+24}=8.0$ $\Omega$ (1M)；$I=\dfrac{8.0}{8.0}=1.0$ A (1A)；$P=VI=8.0\times1.0=8.0$ W (1A)', r'$R=\dfrac{12\times24}{12+24}=8.0$ $\Omega$ (1M); $I=\dfrac{8.0}{8.0}=1.0$ A (1A); $P=VI=8.0\times1.0=8.0$ W (1A)'))

Q.append(s(2, TN, 2, 3,
    r'要把一個 45 $\Omega$ 電阻器的電阻降至 18 $\Omega$，應把一個多大的電阻器與它並聯？',
    r'What resistance should be connected in parallel with a 45 $\Omega$ resistor to reduce the resistance to 18 $\Omega$?',
    r'$\dfrac{1}{R}=\dfrac{1}{18}-\dfrac{1}{45}$ (1M)；$R=30$ $\Omega$ (1A)', r'$\dfrac{1}{R}=\dfrac{1}{18}-\dfrac{1}{45}$ (1M); $R=30$ $\Omega$ (1A)'))

f_n5s = C(loop(0, 5.4, 0, 2.4, el('R', (0, 2.4), (2.2, 2.4), ohm(5)) + W((2.2, 2.4), (2.8, 2.4)) +
               par2(2.8, 5.4, 2.4, 0.75, ('R', ohm(6)), ('R', ohm(3))), '14 V'))
Q.append(s(2, TN, 2, 2,
    r'三個電阻器如圖所示接到一個 14 V 的電池組（內電阻可忽略不計）。求流經電池組的電流。',
    r'Three resistors are connected to a 14 V battery (internal resistance negligible) as shown. Find the current through the battery.',
    r'$R=5+\dfrac{6\times3}{6+3}=7$ $\Omega$ (1M)；$I=\dfrac{14}{7}=2.0$ A (1A)', r'$R=5+\dfrac{6\times3}{6+3}=7$ $\Omega$ (1M); $I=\dfrac{14}{7}=2.0$ A (1A)', fig=f_n5s))

Q.append(s(2, TN, 2, 3,
    r'三個相同的電阻器，每個的電阻為 $R$。兩個串聯後再與第三個並聯，等效電阻為 8.0 $\Omega$。求 $R$。',
    r'Three identical resistors each have resistance $R$. Two are connected in series and then in parallel with the third. The equivalent resistance is 8.0 $\Omega$. Find $R$.',
    r'$\dfrac{2R\times R}{2R+R}=\dfrac{2R}{3}=8.0$ (1M)；$R=12$ $\Omega$ (1A)', r'$\dfrac{2R\times R}{2R+R}=\dfrac{2R}{3}=8.0$ (1M); $R=12$ $\Omega$ (1A)'))

f_n7s = C(loop(0, 5.4, 0, 2.4, el('R', (0, 2.4), (2.2, 2.4), '$R$') + W((2.2, 2.4), (2.8, 2.4)) +
               par2(2.8, 5.4, 2.4, 0.75, ('R', ohm(6)), ('R', ohm(12))), '18 V'))
Q.append(s(3, TN, 3, 4,
    r'一個 6 $\Omega$ 和一個 12 $\Omega$ 的電阻器並聯後，與電阻器 $R$ 串聯，接到一個 18 V 的電源（內電阻可忽略不計），如圖所示。12 $\Omega$ 電阻器消耗的功率為 3.0 W。求 $R$。',
    r'A 6 $\Omega$ resistor and a 12 $\Omega$ resistor are connected in parallel, and the combination is in series with a resistor $R$ across an 18 V supply (internal resistance negligible), as shown. The power dissipated in the 12 $\Omega$ resistor is 3.0 W. Find $R$.',
    r'並聯部分兩端 $V=\sqrt{3.0\times12}=6.0$ V (1M)；總電流 $=\dfrac{6.0}{4}=1.5$ A（並聯部分 4 $\Omega$）(1M)；$R=\dfrac{18-6.0}{1.5}=8.0$ $\Omega$ (1A)',
    r'voltage across the parallel part $V=\sqrt{3.0\times12}=6.0$ V (1M); total current $=\dfrac{6.0}{4}=1.5$ A (parallel part is 4 $\Omega$) (1M); $R=\dfrac{18-6.0}{1.5}=8.0$ $\Omega$ (1A)', fig=f_n7s))


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
            assert q['answer'] in 'ABCD'
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    per = Counter((q['topic'], q['kind']) for q in Q)
    assert per == {('power', 'MC'): 33, ('power', 'SQ'): 20, ('power', 'S'): 13,
                   ('network', 'MC'): 17, ('network', 'SQ'): 10, ('network', 'S'): 7}, per
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a
    figsq = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    assert figsq >= 15, figsq
    return d, a, figsq


_SC = _selfcheck()

if __name__ == '__main__':
    print(_SC, sum(1 for q in Q if q.get('fig') or q.get('fig_zh')))
