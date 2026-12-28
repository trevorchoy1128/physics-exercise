# D3 新題批次 D3-b4：電動勢與內阻（emf）、電路中的功率（power）
# 焦點：電動勢、內阻、端電壓計算
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401（本批次電路圖內的燈用電路符號）

TOPICS = {'emf': {'zh': '電動勢與內阻', 'en': 'E.m.f. and internal resistance'},
          'power': {'zh': '電路中的功率', 'en': 'Power in circuits'}}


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


def O(x, n=2):
    return sf(x, n) + r' $\Omega$'


def pct(x, n=2):
    return sf(x, n) + r'\%'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.2mm]}]'
END = r'\end{tikzpicture}'
EPS = r'$\varepsilon$'


def dot(*pts):
    return ''.join(r'\fill (%.3f,%.3f) circle (1.6pt);' % p for p in pts)


def _el(e, below=False):
    k = e[0]
    lab = e[1] if len(e) > 1 else ''
    lk = 'l_' if below else 'l'
    base = {'R': 'R', 'L': 'lamp', 'vR': 'vR', 'S': 'nos', 'A': 'rmeter,t=A', 'V': 'rmeter,t=V', 'M': 'rmeter,t=M'}[k]
    return base + ((',%s={%s}' % (lk, lab)) if lab else '')


def cellv(x, y0, y1, eps=EPS, r='$r$', side='left'):
    """直立電池＋內阻（虛線框）；框外兩端 (x,y0)、(x,y1)。"""
    a, b = y0 + 0.35, y1 - 0.35
    m = (a + b) / 2
    s = r'\draw (%.3f,%.3f) -- (%.3f,%.3f) to[battery1] (%.3f,%.3f) to[R] (%.3f,%.3f) -- (%.3f,%.3f);' % (
        x, y0, x, a, x, m, x, b, x, y1)
    if side == 'left':
        s += r'\node[anchor=east,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x - 0.5, (a + m) / 2, eps)
        s += r'\node[anchor=east,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x - 0.5, (m + b) / 2, r)
    else:
        s += r'\node[anchor=west,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x + 0.5, (a + m) / 2, eps)
        s += r'\node[anchor=west,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x + 0.5, (m + b) / 2, r)
    s += r'\draw[densely dashed,gray] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.42, a - 0.08, x + 0.42, b + 0.08)
    return s


def loop(top=(), right=None, eps=EPS, r='$r$', am=False, vcell=False, vtop=(), sw=None, H=3.0, seg=1.9, extra=''):
    """單迴路：左邊直立電池（含內阻）；上方導線由左至右：安培計（am）及 top 內各元件；
    右邊直立元件 right（可省）；下方導線可有開關 sw（標籤）。
    vcell：伏特計跨電池兩端（畫在左邊）；vtop：[(i, j)] 伏特計跨 top 第 i 至 j-1 個元件（畫在上方）。"""
    elems = ([('A',)] if am else []) + list(top)
    off = 1 if am else 0
    n = len(elems)
    x0 = 0.6
    W = x0 + seg * n + 0.6
    if right is not None:
        W = max(W, 2.6)
    s = PIC
    s += cellv(0, 0, H, eps, r, side='right' if vcell else 'left')
    s += r'\draw (0,%.2f) -- (%.3f,%.2f);' % (H, x0, H)
    for i, e in enumerate(elems):
        a, b = x0 + seg * i, x0 + seg * (i + 1)
        if e[0] == 'W':
            s += r'\draw (%.3f,%.2f) -- (%.3f,%.2f);' % (a, H, b, H)
        else:
            s += r'\draw (%.3f,%.2f) to[%s] (%.3f,%.2f);' % (a, H, _el(e), b, H)
    s += r'\draw (%.3f,%.2f) -- (%.3f,%.2f);' % (x0 + seg * n, H, W, H)
    if right is not None:
        s += r'\draw (%.3f,%.2f) to[%s] (%.3f,0);' % (W, H, _el(right), W)
    else:
        s += r'\draw (%.3f,%.2f) -- (%.3f,0);' % (W, H, W)
    if sw is not None:
        sx = W / 2
        s += r'\draw (%.3f,0) -- (%.3f,0) to[nos,l_={%s}] (%.3f,0) -- (0,0);' % (W, sx + 0.8, sw, sx - 0.8)
    else:
        s += r'\draw (%.3f,0) -- (0,0);' % W
    if vcell:
        s += r'\draw (0,%.2f) -- (-1.5,%.2f) to[rmeter,t=V] (-1.5,0) -- (0,0);' % (H, H) + dot((0, H), (0, 0))
    for (i, j) in vtop:
        a, b = x0 + seg * (i + off) + 0.2, x0 + seg * (j + off) - 0.2
        s += r'\draw (%.3f,%.2f) -- (%.3f,%.2f) to[rmeter,t=V] (%.3f,%.2f) -- (%.3f,%.2f);' % (a, H, a, H + 1.3, b, H + 1.3, b, H)
        s += dot((a, H), (b, H))
    return s + extra + END


def ploop(branches, eps=EPS, r='$r$', am=True, vcell=False, sws=None, H=3.2, gap=1.7, extra=''):
    """電池（左）＋右邊多條並聯支路（直立）；sws：每條支路的開關標籤（None 表示無開關）。安培計在主線上方。"""
    n = len(branches)
    xa = 0.6
    xb = xa + (1.9 if am else 0.6)
    xs = [xb + 0.4 + gap * i for i in range(n)]
    s = PIC + cellv(0, 0, H, eps, r, side='right' if vcell else 'left')
    if am:
        s += r'\draw (0,%.2f) -- (%.3f,%.2f) to[rmeter,t=A] (%.3f,%.2f) -- (%.3f,%.2f);' % (H, xa, H, xb, H, xs[-1], H)
    else:
        s += r'\draw (0,%.2f) -- (%.3f,%.2f);' % (H, xs[-1], H)
    s += r'\draw (0,0) -- (%.3f,0);' % xs[-1]
    for i, (e, x) in enumerate(zip(branches, xs)):
        sw = sws[i] if sws else None
        if sw:
            s += r'\draw (%.3f,%.2f) to[nos,l={%s}] (%.3f,%.2f) to[%s] (%.3f,0);' % (x, H, sw, x, H / 2, _el(e), x)
        else:
            s += r'\draw (%.3f,%.2f) to[%s] (%.3f,0);' % (x, H, _el(e), x)
        if i < n - 1:
            s += dot((x, H), (x, 0))
    if vcell:
        s += r'\draw (0,%.2f) -- (-1.5,%.2f) to[rmeter,t=V] (-1.5,0) -- (0,0);' % (H, H) + dot((0, H), (0, 0))
    return s + extra + END


def cells_series(n, rev=(), load=('L', ''), am=False, labs=None, seg=1.5, H=2.2):
    """n 個電池在上方串聯（rev 內的反接），下方是負載。"""
    W = seg * n + 1.0
    s = PIC + r'\draw (0,%.2f) -- (0.5,%.2f);' % (H, H)
    for i in range(n):
        a, b = 0.5 + seg * i, 0.5 + seg * (i + 1)
        lab = (',l={%s}' % labs[i]) if labs else ''
        if i in rev:
            s += r'\draw (%.3f,%.2f) to[battery1%s] (%.3f,%.2f);' % (b, H, lab, a, H)
        else:
            s += r'\draw (%.3f,%.2f) to[battery1%s] (%.3f,%.2f);' % (a, H, lab, b, H)
    s += r'\draw (%.3f,%.2f) -- (%.3f,%.2f) -- (%.3f,0);' % (0.5 + seg * n, H, W, H, W)
    if am:
        s += r'\draw (%.3f,0) to[%s] (%.3f,0) to[rmeter,t=A] (%.3f,0) -- (0,0) -- (0,%.2f);' % (
            W, _el(load, True), W / 2 - 0.1, 0.6, H)
    else:
        s += r'\draw (%.3f,0) -- (%.3f,0) to[%s] (%.3f,0) -- (0,0) -- (0,%.2f);' % (
            W, W / 2 + 1.0, _el(load, True), W / 2 - 1.0, H)
    return s + END


def cells_parallel(n, load=('R', ''), am=False, gap=1.1, H=None):
    """n 個相同電池並聯（橫放，上下排列），右邊接負載（直立）。"""
    H = H or gap * (n - 1)
    s = PIC
    for i in range(n):
        y = H - gap * i
        s += r'\draw (0,%.3f) to[battery1] (1.6,%.3f);' % (y, y)
        if 0 < i < n - 1:
            s += dot((0, y), (1.6, y))
    s += r'\draw (0,0) -- (0,%.3f) (1.6,0) -- (1.6,%.3f);' % (H, H)
    top = H + 0.8
    s += r'\draw (0,%.3f) -- (0,%.3f) -- (3.6,%.3f);' % (H, top, top) + dot((0, H), (1.6, 0))
    s += r'\draw (1.6,0) -- (1.6,-0.8) -- (3.6,-0.8);'
    if am:
        s += r'\draw (3.6,%.3f) to[rmeter,t=A] (3.6,%.3f) to[%s] (3.6,-0.8);' % (top, (top - 0.8) / 2 + 0.4, _el(load))
    else:
        s += r'\draw (3.6,%.3f) to[%s] (3.6,-0.8);' % (top, _el(load))
    return s + END


def table(rows, hw=2.2, cw=1.25, rh=0.62):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    Ht = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -Ht)
    for r_ in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r_ * rh, W, -r_ * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -Ht)
    for r_, (h, vals) in enumerate(rows):
        y = -(r_ + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


# ---------------- 題目 helper ----------------
def mc(topic, diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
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


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def two(zh_a, zh_b, en_a, en_b):
    """兩個數值合成選項 (中, 英)。"""
    return ('%s，%s' % (zh_a, zh_b), '%s, %s' % (en_a, en_b))


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []
E, PW = 'emf', 'power'

# =====================================================================
# MC：電動勢與內阻（33 題：易 10、中 16、難 7）
# =====================================================================
# E-MC1 易：求端電壓（圖）
eps, r, R = 4.5, 1.5, 7.5
I = eps / (R + r)
V = eps - I * r
Q.append(mc(E, 1,
    r'圖示一個電動勢為 4.5 V、內阻為 1.5 $\Omega$ 的電池組接到一個 7.5 $\Omega$ 電阻器。伏特計是理想的，接在電池組兩端。伏特計的讀數是多少？',
    r'The figure shows a battery of e.m.f. 4.5 V and internal resistance 1.5 $\Omega$ connected to a 7.5 $\Omega$ resistor. An ideal voltmeter is connected across the battery. What is the reading of the voltmeter?',
    sf(V, 3) + ' V', [sf(eps, 2) + ' V', sf(I * r, 2) + ' V', sf(eps + I * r, 3) + ' V'], 'C',
    r'$I=\dfrac{\varepsilon}{R+r}=\dfrac{4.5}{7.5+1.5}=%s$ A；端電壓 $V=\varepsilon-Ir=4.5-(%s)(1.5)=%s$ V。A：忽略了內阻；B：只是內阻兩端的電壓 $Ir$；D：把 $Ir$ 加到電動勢上。' % (sf(I), sf(I), sf(V, 3)),
    r'$I=\dfrac{\varepsilon}{R+r}=\dfrac{4.5}{7.5+1.5}=%s$ A; terminal voltage $V=\varepsilon-Ir=4.5-(%s)(1.5)=%s$ V. A: internal resistance ignored; B: only the voltage across the internal resistance, $Ir$; D: $Ir$ added to the e.m.f.' % (sf(I), sf(I), sf(V, 3)),
    fig=loop(right=('R', r'7.5 $\Omega$'), eps='4.5 V', r=r'1.5 $\Omega$', vcell=True)))

# E-MC2 易：汽車起動求內阻
eps, I, V = 12.0, 120, 9.6
r = (eps - V) / I
Q.append(mc(E, 1,
    r'一個汽車電池組的電動勢為 12.0 V。起動汽車時，起動電動機從電池組取用 120 A 的電流，電池組的端電壓降至 9.6 V。電池組的內阻是多少？',
    r'A car battery has an e.m.f. of 12.0 V. When the car is started, the starter motor draws a current of 120 A from the battery and the terminal voltage of the battery falls to 9.6 V. What is the internal resistance of the battery?',
    O(r), [O(V / I), O(eps / I), O(I / (eps - V))], 'D',
    r'內阻兩端的電壓 $Ir=12.0-9.6=2.4$ V，$r=\dfrac{2.4}{120}=%s\ \Omega$。A：用端電壓除以電流（那是外電路的電阻）；B：用電動勢除以電流（總電阻）；C：把比例倒轉。' % sf(r),
    r'Voltage across the internal resistance $Ir=12.0-9.6=2.4$ V, so $r=\dfrac{2.4}{120}=%s\ \Omega$. A: terminal voltage divided by current (the external resistance); B: e.m.f. divided by current (the total resistance); C: ratio inverted.' % sf(r)))

# E-MC3 易：電動勢的意義
Q.append(mc(E, 1,
    r'一個乾電池上標有「1.5 V」，即它的電動勢是 1.5 V。這表示甚麼？',
    r'A dry cell is marked "1.5 V", i.e. its e.m.f. is 1.5 V. What does this mean?',
    ('每 1 C 電荷通過電池時，獲得 1.5 J 由化學能轉換而來的電能', 'Each coulomb of charge passing through the cell gains 1.5 J of electrical energy converted from chemical energy'),
    [('電池每秒供應 1.5 J 的電能', 'The cell supplies 1.5 J of electrical energy every second'),
     ('電池接上任何負載時，端電壓都是 1.5 V', 'The terminal voltage of the cell is 1.5 V whatever load is connected'),
     ('電池每秒推動 1.5 C 的電荷通過電路', 'The cell drives 1.5 C of charge round the circuit every second')], 'A',
    r'電動勢是電源給予每單位電荷的電能：1.5 V = 1.5 J C$^{-1}$。B 描述的是功率（J s$^{-1}$）；C 錯，有電流時端電壓 $V=\varepsilon-Ir$ 小於 1.5 V；D 描述的是電流（C s$^{-1}$）。',
    r'E.m.f. is the electrical energy given to each unit charge by the source: 1.5 V = 1.5 J C$^{-1}$. B describes power (J s$^{-1}$); C is wrong since with a current the terminal voltage $V=\varepsilon-Ir$ is less than 1.5 V; D describes current (C s$^{-1}$).'))

# E-MC4 易：短路電流
eps, r = 6.0, 1.5
Q.append(mc(E, 1,
    r'一名學生不小心用一條粗銅線（電阻可略去不計）把一個電動勢為 6.0 V、內阻為 1.5 $\Omega$ 的電池組的兩端直接連接起來。通過銅線的電流是多少？',
    r'A student accidentally connects the two terminals of a battery of e.m.f. 6.0 V and internal resistance 1.5 $\Omega$ directly with a thick copper wire of negligible resistance. What is the current in the copper wire?',
    ('%s A' % sf(eps / r), '%s A' % sf(eps / r)),
    [('%s A' % sf(r / eps), '%s A' % sf(r / eps)), ('%s A' % sf(eps * r), '%s A' % sf(eps * r)), ('無限大', 'infinitely large')], 'B',
    r'外電阻為零，電流只受內阻限制：$I=\dfrac{\varepsilon}{r}=\dfrac{6.0}{1.5}=%s$ A。A：比例倒轉；C：把兩數相乘；D：忽略了內阻，以為電流無限大。' % sf(eps / r),
    r'With zero external resistance, only the internal resistance limits the current: $I=\dfrac{\varepsilon}{r}=\dfrac{6.0}{1.5}=%s$ A. A: ratio inverted; C: the two values multiplied; D: internal resistance ignored, so the current is wrongly taken as infinite.' % sf(eps / r)))

# E-MC5 易：相同電池串聯
n, e1, r1 = 4, 1.5, 0.20
Q.append(mc(E, 1,
    r'四個相同的電池串聯成一個電池組。每個電池的電動勢為 1.5 V，內阻為 0.20 $\Omega$。電池組的總電動勢和總內阻分別是多少？',
    r'Four identical cells are connected in series to form a battery. Each cell has an e.m.f. of 1.5 V and an internal resistance of 0.20 $\Omega$. What are the total e.m.f. and the total internal resistance of the battery?',
    two(sf(n * e1) + ' V', O(n * r1), sf(n * e1) + ' V', O(n * r1)),
    [two('1.5 V', O(r1), '1.5 V', O(r1)), two(sf(n * e1) + ' V', O(r1 / n), sf(n * e1) + ' V', O(r1 / n)),
     two('1.5 V', O(r1 / n), '1.5 V', O(r1 / n))], 'A',
    r'相同電池串聯：電動勢相加 $4\times1.5=6.0$ V，內阻也相加 $4\times0.20=0.80\ \Omega$。C：把內阻當作並聯計算；B、D：是並聯電池才有的電動勢。',
    r'Identical cells in series: the e.m.f.s add, $4\times1.5=6.0$ V, and the internal resistances also add, $4\times0.20=0.80\ \Omega$. C: internal resistances treated as in parallel; B, D: the e.m.f. of cells in parallel, not in series.'))

# E-MC6 易：相同電池並聯
n, e1, r1 = 3, 2.0, 0.90
Q.append(mc(E, 1,
    r'三個相同的電池並聯，每個電池的電動勢為 2.0 V，內阻為 0.90 $\Omega$。這組電池的等效電動勢和等效內阻分別是多少？',
    r'Three identical cells, each of e.m.f. 2.0 V and internal resistance 0.90 $\Omega$, are connected in parallel. What are the equivalent e.m.f. and the equivalent internal resistance of the combination?',
    two('2.0 V', O(r1 / n), '2.0 V', O(r1 / n)),
    [two('6.0 V', O(r1 * n), '6.0 V', O(r1 * n)), two('2.0 V', O(r1 * n), '2.0 V', O(r1 * n)),
     two('6.0 V', O(r1 / n), '6.0 V', O(r1 / n))], 'C',
    r'相同電池並聯，電動勢不變（2.0 V）；三個內阻並聯，$r=\dfrac{0.90}{3}=0.30\ \Omega$。A 是串聯的結果；B：內阻錯當串聯；D：電動勢錯當相加。',
    r'For identical cells in parallel the e.m.f. is unchanged (2.0 V); the three internal resistances are in parallel, $r=\dfrac{0.90}{3}=0.30\ \Omega$. A is the result for series; B: internal resistances wrongly added; D: e.m.f.s wrongly added.'))

# E-MC7 易：端電壓計算
eps, r, I = 3.0, 0.50, 0.80
V = eps - I * r
Q.append(mc(E, 1,
    r'一個電動勢為 3.0 V、內阻為 0.50 $\Omega$ 的電池組輸出 0.80 A 的電流。電池組的端電壓是多少？',
    r'A battery of e.m.f. 3.0 V and internal resistance 0.50 $\Omega$ delivers a current of 0.80 A. What is the terminal voltage of the battery?',
    sf(V) + ' V', [sf(eps + I * r) + ' V', sf(I * r) + ' V', sf(eps) + ' V'], 'B',
    r'$V=\varepsilon-Ir=3.0-(0.80)(0.50)=%s$ V。A：把 $Ir$ 加上去；C：只是內阻上的電壓；D：忽略內阻。' % sf(V),
    r'$V=\varepsilon-Ir=3.0-(0.80)(0.50)=%s$ V. A: $Ir$ added; C: only the voltage across the internal resistance; D: internal resistance ignored.' % sf(V)))

# E-MC8 易：端電壓等於電動勢的情況
Q.append(mc(E, 1,
    r'一個電池有內阻。在以下哪一種情況下，電池的端電壓等於它的電動勢？',
    r'A cell has internal resistance. In which of the following situations is the terminal voltage of the cell equal to its e.m.f.?',
    ('電池沒有輸出電流時', 'when the cell delivers no current'),
    [('外電阻為零時', 'when the external resistance is zero'),
     ('電池輸出最大電流時', 'when the cell delivers its maximum current'),
     ('外電阻等於內阻時', 'when the external resistance equals the internal resistance')], 'D',
    r'$V=\varepsilon-Ir$，只有 $I=0$（開路）時 $V=\varepsilon$。A、B：外電阻為零時電流最大，端電壓為零；C：此時 $V=\dfrac{\varepsilon}{2}$。',
    r'$V=\varepsilon-Ir$, so $V=\varepsilon$ only when $I=0$ (open circuit). A, B: with zero external resistance the current is maximum and the terminal voltage is zero; C: then $V=\dfrac{\varepsilon}{2}$.'))

# E-MC9 易：兩個電池串聯接電阻器（圖）
e1, r1, R = 1.5, 0.50, 2.0
I = 2 * e1 / (R + 2 * r1)
Q.append(mc(E, 1,
    r'兩個相同的電池串聯後接到一個 2.0 $\Omega$ 的電阻器和一個理想的安培計，如圖所示。每個電池的電動勢為 1.5 V，內阻為 0.50 $\Omega$。安培計的讀數是多少？',
    r'Two identical cells are connected in series to a 2.0 $\Omega$ resistor and an ideal ammeter as shown. Each cell has an e.m.f. of 1.5 V and an internal resistance of 0.50 $\Omega$. What is the reading of the ammeter?',
    sf(I) + ' A', [sf(e1 / (R + r1)) + ' A', sf(2 * e1 / R) + ' A', sf(2 * e1 / (R + r1)) + ' A'], 'C',
    r'總電動勢 3.0 V，總內阻 1.0 $\Omega$：$I=\dfrac{3.0}{2.0+1.0}=%s$ A。A：只計一個電池；B：忽略內阻；D：只計一個電池的內阻。' % sf(I),
    r'Total e.m.f. 3.0 V and total internal resistance 1.0 $\Omega$: $I=\dfrac{3.0}{2.0+1.0}=%s$ A. A: only one cell counted; B: internal resistance ignored; D: only one internal resistance counted.' % sf(I),
    fig=cells_series(2, load=('R', r'2.0 $\Omega$'), am=True, seg=1.8)))

# E-MC10 易：化學能轉換
eps, Qc = 1.5, 20
Q.append(mc(E, 1,
    r'一個電動勢為 1.5 V 的電池推動 20 C 的電荷通過一個電路。電池內有多少化學能轉換成電能？',
    r'A cell of e.m.f. 1.5 V drives 20 C of charge round a circuit. How much chemical energy in the cell is converted into electrical energy?',
    '30 J', [sf(Qc / eps) + ' J', sf(eps / Qc) + ' J', sf(eps) + ' J'], 'D',
    r'$E=Q\varepsilon=(20)(1.5)=30$ J。A：誤用 $E=\dfrac{Q}{\varepsilon}$；B：誤用 $E=\dfrac{\varepsilon}{Q}$；C：1.5 J 只是每 1 C 電荷獲得的電能，漏了乘以電荷 20 C。',
    r'$E=Q\varepsilon=(20)(1.5)=30$ J. A: $E=\dfrac{Q}{\varepsilon}$ wrongly used; B: $E=\dfrac{\varepsilon}{Q}$ wrongly used; C: 1.5 J is only the electrical energy gained by each coulomb; it has not been multiplied by the charge of 20 C.'))

# E-MC11 中：開關斷開及閉合讀數求內阻（圖）
Vo, Vc, I = 3.00, 2.64, 0.45
r = (Vo - Vc) / I
Q.append(mc(E, 2,
    r'在圖示的電路中，電表都是理想的。開關 S 斷開時，伏特計的讀數是 3.00 V。閉合 S 後，伏特計的讀數是 2.64 V，安培計的讀數是 0.45 A。電池組的內阻 $r$ 是多少？',
    r'In the circuit shown, the meters are ideal. When switch S is open, the voltmeter reads 3.00 V. After S is closed, the voltmeter reads 2.64 V and the ammeter reads 0.45 A. What is the internal resistance $r$ of the battery?',
    O(r), [O(Vc / I, 3), O(Vo / I, 3), O(I / (Vo - Vc), 3)], 'A',
    r'S 斷開時沒有電流，$\varepsilon=3.00$ V。閉合後 $Ir=3.00-2.64=0.36$ V，$r=\dfrac{0.36}{0.45}=%s\ \Omega$。B：%s $\Omega$ 是外電阻 $R$；C：%s $\Omega$ 是總電阻；D：比例倒轉。' % (sf(r), sf(Vc / I, 3), sf(Vo / I, 3)),
    r'With S open there is no current, so $\varepsilon=3.00$ V. With S closed, $Ir=3.00-2.64=0.36$ V and $r=\dfrac{0.36}{0.45}=%s\ \Omega$. B: %s $\Omega$ is the external resistance $R$; C: %s $\Omega$ is the total resistance; D: ratio inverted.' % (sf(r), sf(Vc / I, 3), sf(Vo / I, 3)),
    fig=loop(right=('R', '$R$'), am=True, vcell=True, sw='S')))

# E-MC12 中：再並聯一個電阻器後電流改變，求電動勢
R, I1, I2 = 6.0, 0.50, 0.80
r = (I2 * R / 2 - I1 * R) / (I1 - I2)
eps = I1 * (R + r)
assert abs(r - 2.0) < 1e-9 and abs(eps - 4.0) < 1e-9
Q.append(mc(E, 2,
    r'一個電池組只接上一個 6.0 $\Omega$ 電阻器時，電流是 0.50 A。再把另一個 6.0 $\Omega$ 電阻器與它並聯後，電池組輸出的電流變為 0.80 A。電池組的電動勢是多少？',
    r'When a battery is connected to a single 6.0 $\Omega$ resistor, the current is 0.50 A. When another 6.0 $\Omega$ resistor is connected in parallel with it, the current from the battery becomes 0.80 A. What is the e.m.f. of the battery?',
    sf(eps) + ' V', [sf(I1 * R) + ' V', sf(I2 * R / 2) + ' V', sf(I2 * R) + ' V'], 'B',
    r'並聯後外電阻 $=3.0\ \Omega$。$\varepsilon=0.50(6.0+r)=0.80(3.0+r)$，$3.0+0.50r=2.4+0.80r$，$r=%s\ \Omega$，$\varepsilon=%s$ V。A、C：忽略內阻（兩個答案不一致，正顯示電池有內阻）；D：誤以為外電阻仍是 6.0 $\Omega$。' % (sf(r), sf(eps)),
    r'In parallel the external resistance $=3.0\ \Omega$. $\varepsilon=0.50(6.0+r)=0.80(3.0+r)$, $3.0+0.50r=2.4+0.80r$, so $r=%s\ \Omega$ and $\varepsilon=%s$ V. A, C: internal resistance ignored (the two values disagree, showing that the battery has internal resistance); D: external resistance wrongly kept as 6.0 $\Omega$.' % (sf(r), sf(eps))))

# E-MC13 中：多接燈泡（並聯）時電流及端電壓
Q.append(mc(E, 2,
    r'在圖示的電路中，三個相同的燈泡經開關 S$_1$、S$_2$ 和 S$_3$ 並聯接到一個有內阻的電池組。電表都是理想的。起初只有 S$_1$ 閉合。其後再閉合 S$_2$ 和 S$_3$。安培計的讀數和伏特計的讀數會怎樣改變？',
    r'In the circuit shown, three identical lamps are connected in parallel through switches S$_1$, S$_2$ and S$_3$ to a battery with internal resistance. The meters are ideal. At first only S$_1$ is closed. Then S$_2$ and S$_3$ are also closed. How do the reading of the ammeter and the reading of the voltmeter change?',
    ('安培計讀數增加，伏特計讀數減少', 'ammeter reading increases, voltmeter reading decreases'),
    [('安培計讀數增加，伏特計讀數不變', 'ammeter reading increases, voltmeter reading unchanged'),
     ('安培計讀數減少，伏特計讀數增加', 'ammeter reading decreases, voltmeter reading increases'),
     ('兩個讀數都不變', 'both readings unchanged')], 'B',
    r'多接燈泡並聯，外電阻減小，總電流 $I=\dfrac{\varepsilon}{R+r}$ 增加；端電壓 $V=\varepsilon-Ir$ 減少。A：忽略了內阻（只有內阻可略時端電壓才不變）。',
    r'Adding lamps in parallel decreases the external resistance, so the total current $I=\dfrac{\varepsilon}{R+r}$ increases and the terminal voltage $V=\varepsilon-Ir$ decreases. A: internal resistance ignored (the terminal voltage is unchanged only if $r$ is negligible).',
    fig=ploop([('L', r'L$_1$'), ('L', r'L$_2$'), ('L', r'L$_3$')], sws=[r'S$_1$', r'S$_2$', r'S$_3$'], vcell=True)))

# E-MC14 中：變阻器調至零
Q.append(mc(E, 2,
    r'一個電動勢為 $\varepsilon$、內阻為 $r$ 的電池組接到一個變阻器和一個理想的安培計，一個理想的伏特計接在電池組兩端。把變阻器的電阻慢慢調至零。此時伏特計和安培計的讀數分別是多少？',
    r'A battery of e.m.f. $\varepsilon$ and internal resistance $r$ is connected to a rheostat and an ideal ammeter. An ideal voltmeter is connected across the battery. The resistance of the rheostat is slowly reduced to zero. What are the readings of the voltmeter and the ammeter then?',
    two('0', r'$\dfrac{\varepsilon}{r}$', '0', r'$\dfrac{\varepsilon}{r}$'),
    [two(r'$\varepsilon$', r'$\dfrac{\varepsilon}{r}$', r'$\varepsilon$', r'$\dfrac{\varepsilon}{r}$'),
     two(r'$\dfrac{\varepsilon}{2}$', r'$\dfrac{\varepsilon}{2r}$', r'$\dfrac{\varepsilon}{2}$', r'$\dfrac{\varepsilon}{2r}$'),
     two(r'$\varepsilon$', '0', r'$\varepsilon$', '0')], 'C',
    r'外電阻為零，$I=\dfrac{\varepsilon}{r}$；端電壓 $V=IR=0$（所有電動勢都落在內阻上）。A：以為端電壓總是等於電動勢；B：外電阻等於 $r$ 時的情況；D：開路時的情況。',
    r'With zero external resistance, $I=\dfrac{\varepsilon}{r}$ and the terminal voltage $V=IR=0$ (the whole e.m.f. is across the internal resistance). A: terminal voltage wrongly taken to equal the e.m.f. always; B: the case when the external resistance equals $r$; D: the open-circuit case.',
    fig=loop(top=[('vR', '')], am=True, vcell=True)))

# E-MC15 中：一個電池反接
n, e1, r1, R = 4, 1.5, 0.25, 5.0
eps = (n - 2) * e1
I = eps / (R + n * r1)
Q.append(mc(E, 2,
    r'一名學生把四個相同的電池放入電池盒，但不小心把其中一個反轉放置，如圖所示。每個電池的電動勢為 1.5 V，內阻為 0.25 $\Omega$。電池盒接到一個 5.0 $\Omega$ 電阻器。通過電阻器的電流是多少？',
    r'A student puts four identical cells into a battery holder but accidentally inserts one of them the wrong way round, as shown. Each cell has an e.m.f. of 1.5 V and an internal resistance of 0.25 $\Omega$. The holder is connected to a 5.0 $\Omega$ resistor. What is the current in the resistor?',
    sf(I) + ' A', [sf(n * e1 / (R + n * r1)) + ' A', sf(eps / R) + ' A', sf(3 * e1 / (R + n * r1)) + ' A'], 'D',
    r'反接的電池抵銷一個正接電池的電動勢：$\varepsilon=1.5+1.5-1.5+1.5=3.0$ V；但四個內阻仍然串聯：$r=1.0\ \Omega$。$I=\dfrac{3.0}{5.0+1.0}=%s$ A。A：當作全部正接；B：忽略內阻；C：反接的電池只當作沒有電動勢（4.5 V）。' % sf(I),
    r'The reversed cell cancels the e.m.f. of one correctly placed cell: $\varepsilon=1.5+1.5-1.5+1.5=3.0$ V, but all four internal resistances are still in series: $r=1.0\ \Omega$. $I=\dfrac{3.0}{5.0+1.0}=%s$ A. A: all cells taken as correctly placed; B: internal resistance ignored; C: the reversed cell taken as having no e.m.f. (4.5 V).' % sf(I),
    fig=cells_series(4, rev=(2,), load=('R', r'5.0 $\Omega$'))))

# E-MC16 中：並聯電池中每個電池的電流
e1, r1, R = 1.5, 0.60, 1.2
I = e1 / (R + r1 / 2)
Q.append(mc(E, 2,
    r'兩個相同的電池並聯後接到一個 1.2 $\Omega$ 電阻器。每個電池的電動勢為 1.5 V，內阻為 0.60 $\Omega$。通過每個電池的電流是多少？',
    r'Two identical cells are connected in parallel to a 1.2 $\Omega$ resistor. Each cell has an e.m.f. of 1.5 V and an internal resistance of 0.60 $\Omega$. What is the current through each cell?',
    sf(I / 2) + ' A', [sf(I) + ' A', sf(e1 / (R + r1)) + ' A', sf(2 * e1 / (R + 2 * r1)) + ' A'], 'A',
    r'等效電動勢 1.5 V，等效內阻 $\dfrac{0.60}{2}=0.30\ \Omega$：總電流 $I=\dfrac{1.5}{1.2+0.30}=%s$ A，兩個相同電池平分，每個 %s A。B：總電流；C：只用一個電池計算；D：當作串聯。' % (sf(I), sf(I / 2)),
    r'Equivalent e.m.f. 1.5 V and equivalent internal resistance $\dfrac{0.60}{2}=0.30\ \Omega$: total current $I=\dfrac{1.5}{1.2+0.30}=%s$ A, shared equally by the two identical cells, i.e. %s A each. B: the total current; C: only one cell used; D: cells treated as in series.' % (sf(I), sf(I / 2)),
    fig=cells_parallel(2, load=('R', r'1.2 $\Omega$'), gap=1.3)))

# E-MC17 中：端電壓為電動勢的 80% 時的外電阻
Q.append(mc(E, 2,
    r'一個電動勢為 $\varepsilon$、內阻為 $r$ 的電池接到一個電阻為 $R$ 的電阻器時，它的端電壓是 $0.80\varepsilon$。$R$ 是多少？',
    r'When a cell of e.m.f. $\varepsilon$ and internal resistance $r$ is connected to a resistor of resistance $R$, its terminal voltage is $0.80\varepsilon$. What is $R$?',
    r'$4r$', [r'$0.25r$', r'$0.80r$', r'$5r$'], 'B',
    r'$V=\dfrac{R}{R+r}\varepsilon=0.80\varepsilon$，$R=0.80R+0.80r$，$R=4r$。A：比例倒轉；C：直接用 0.80；D：$R+r=5r$ 是總電阻。',
    r'$V=\dfrac{R}{R+r}\varepsilon=0.80\varepsilon$, so $R=0.80R+0.80r$ and $R=4r$. A: ratio inverted; C: 0.80 used directly; D: $R+r=5r$ is the total resistance.'))

# E-MC18 中：每庫倫的能量（判斷）
Q.append(mc(E, 2,
    r'一個電動勢為 9.0 V 的電池組接到一個電阻器，電池組的端電壓是 7.5 V。對每 1 C 通過電路的電荷而言，以下哪些陳述是正確的？\\(1) 電池組內有 9.0 J 化學能轉換成電能。\\(2) 電阻器內有 7.5 J 電能轉換成內能。\\(3) 電池組的內阻內有 1.5 J 電能轉換成內能。',
    r'A battery of e.m.f. 9.0 V is connected to a resistor and the terminal voltage of the battery is 7.5 V. For each coulomb of charge passing round the circuit, which of the following statements are correct?\\(1) 9.0 J of chemical energy is converted into electrical energy in the battery.\\(2) 7.5 J of electrical energy is converted into internal energy in the resistor.\\(3) 1.5 J of electrical energy is converted into internal energy in the internal resistance of the battery.',
    st('123'), [st('12'), st('13'), st('2')], 'D',
    r'電動勢 9.0 V：每庫倫獲得 9.0 J；端電壓 7.5 V：每庫倫在外電路放出 7.5 J；其餘 $9.0-7.5=1.5$ J 在內阻變為內能。三句都正確。',
    r'E.m.f. 9.0 V: each coulomb gains 9.0 J; terminal voltage 7.5 V: each coulomb gives 7.5 J to the external circuit; the remaining $9.0-7.5=1.5$ J becomes internal energy in the internal resistance. All three are correct.'))

# E-MC19 中：起動電動機時車頭燈變暗的原因
Q.append(mc(E, 2,
    r'一部電單車的車頭燈和起動電動機並聯接到同一個電池組。按下起動按鈕時，車頭燈明顯變暗。主要原因是甚麼？',
    r'The headlamp and the starter motor of a motorcycle are connected in parallel to the same battery. When the starter button is pressed, the headlamp becomes noticeably dimmer. What is the main reason?',
    ('電池組輸出的電流大增，內阻兩端的電壓增加，令端電壓下降', 'The current from the battery increases greatly, so the voltage across the internal resistance increases and the terminal voltage falls'),
    [('電動機令電池組的電動勢下降', 'The motor makes the e.m.f. of the battery fall'),
     ('通過車頭燈的電流有一部分改為流過電動機', 'Part of the current through the headlamp is diverted to flow through the motor'),
     ('車頭燈和電動機並聯，所以電壓平分', 'The headlamp and the motor are in parallel, so the voltage is shared between them')], 'C',
    r'電動機取用很大的電流，$Ir$ 大增，端電壓 $V=\varepsilon-Ir$ 下降，車頭燈兩端的電壓（等於端電壓）減小，所以變暗。A：電動勢大致不變；B：並聯支路的電流由支路兩端電壓決定，不是「分走」；D：並聯元件兩端電壓相同，不是平分。',
    r'The motor draws a very large current, so $Ir$ increases greatly and the terminal voltage $V=\varepsilon-Ir$ falls. The voltage across the headlamp (equal to the terminal voltage) decreases, so it dims. A: the e.m.f. stays roughly constant; B: the current in a parallel branch is set by the voltage across it, not "diverted"; D: parallel components have the same voltage, not a shared one.'))

# E-MC20 中：舊電池（判斷）
Q.append(mc(E, 2,
    r'電池用久了，內阻會增加，而電動勢大致不變。把一個舊電池和一個新電池（型號相同）分別接到同一款燈泡。與新電池比較，以下哪些有關舊電池的陳述是正確的？\\(1) 燈泡較暗。\\(2) 電池的端電壓較低。\\(3) 把理想的伏特計單獨接在電池兩端（不接燈泡）時，讀數較低。',
    r'As a cell gets old, its internal resistance increases while its e.m.f. stays roughly constant. An old cell and a new cell (of the same type) are each connected to the same type of lamp. Compared with the new cell, which of the following statements about the old cell are correct?\\(1) The lamp is dimmer.\\(2) The terminal voltage of the cell is lower.\\(3) When an ideal voltmeter alone (without the lamp) is connected across the cell, the reading is lower.',
    st('12'), [st('1'), st('123'), st('23')], 'C',
    r'$r$ 較大，$I=\dfrac{\varepsilon}{R+r}$ 較小，燈泡較暗；端電壓 $V=IR$ 也較低。(3) 錯：理想伏特計不取電流，讀數等於電動勢，新舊電池相同。所以只憑伏特計讀數未必能分辨舊電池。',
    r'A larger $r$ gives a smaller $I=\dfrac{\varepsilon}{R+r}$, so the lamp is dimmer, and the terminal voltage $V=IR$ is lower. (3) is wrong: an ideal voltmeter draws no current, so it reads the e.m.f., the same for both cells. So a voltmeter reading alone may not reveal an old cell.'))

# E-MC21 中：由伏特計（接在外電阻）讀數求內阻（圖）
eps, R, V = 2.4, 5.0, 2.0
I = V / R
r = (eps - V) / I
Q.append(mc(E, 2,
    r'在圖示的電路中，電池的電動勢為 2.4 V。理想的伏特計接在 5.0 $\Omega$ 電阻器兩端，讀數是 2.0 V。電池的內阻 $r$ 是多少？',
    r'In the circuit shown, the e.m.f. of the cell is 2.4 V. An ideal voltmeter connected across the 5.0 $\Omega$ resistor reads 2.0 V. What is the internal resistance $r$ of the cell?',
    O(r), [O(eps / I), O((eps - V) / R, 2), O(eps / V)], 'A',
    r'$I=\dfrac{2.0}{5.0}=%s$ A；$r=\dfrac{2.4-2.0}{%s}=%s\ \Omega$。B：%s $\Omega$ 是總電阻；C：用 0.4 V 除以 5.0 $\Omega$；D：把兩個電壓相除，單位不對。' % (sf(I), sf(I), sf(r), sf(eps / I)),
    r'$I=\dfrac{2.0}{5.0}=%s$ A; $r=\dfrac{2.4-2.0}{%s}=%s\ \Omega$. B: %s $\Omega$ is the total resistance; C: 0.4 V divided by 5.0 $\Omega$; D: two voltages divided, which does not give a resistance.' % (sf(I), sf(I), sf(r), sf(eps / I)),
    fig=loop(top=[('R', r'5.0 $\Omega$')], vtop=[(0, 1)], eps='2.4 V')))

# E-MC22 中：兩個不同電池串聯，求其中一個的端電壓（圖）
eX, rX, eY, rY, R = 2.0, 0.40, 1.5, 0.60, 4.0
I = (eX + eY) / (R + rX + rY)
VX = eX - I * rX
Q.append(mc(E, 2,
    r'電池 X（電動勢 2.0 V，內阻 0.40 $\Omega$）和電池 Y（電動勢 1.5 V，內阻 0.60 $\Omega$）串聯後接到一個 4.0 $\Omega$ 電阻器，如圖所示。電池 X 的端電壓是多少？',
    r'Cell X (e.m.f. 2.0 V, internal resistance 0.40 $\Omega$) and cell Y (e.m.f. 1.5 V, internal resistance 0.60 $\Omega$) are connected in series to a 4.0 $\Omega$ resistor as shown. What is the terminal voltage of cell X?',
    sf(VX, 3) + ' V', [sf(eX - (eX + eY) / (R + rX) * rX, 3) + ' V', sf(I * R, 2) + ' V', sf(eX, 2) + ' V'], 'B',
    r'$I=\dfrac{2.0+1.5}{4.0+0.40+0.60}=%s$ A；$V_X=2.0-(%s)(0.40)=%s$ V。A：計電流時漏了 Y 的內阻；C：%s V 是電阻器兩端的電壓；D：忽略 X 的內阻。' % (sf(I), sf(I), sf(VX, 3), sf(I * R, 2)),
    r'$I=\dfrac{2.0+1.5}{4.0+0.40+0.60}=%s$ A; $V_X=2.0-(%s)(0.40)=%s$ V. A: internal resistance of Y omitted when finding the current; C: %s V is the voltage across the resistor; D: internal resistance of X ignored.' % (sf(I), sf(I), sf(VX, 3), sf(I * R, 2)),
    fig=cells_series(2, load=('R', r'4.0 $\Omega$'), labs=['X', 'Y'], seg=1.8)))

# E-MC23 中：多個並聯電池（判斷）
Q.append(mc(E, 2,
    r'把愈來愈多個相同的電池並聯，再接到同一個電阻器。以下哪些陳述是正確的？\\(1) 電池組合的等效電動勢不變。\\(2) 電池組合的等效內阻減小。\\(3) 通過電阻器的電流與電池數目成正比。',
    r'More and more identical cells are connected in parallel and then connected to the same resistor. Which of the following statements are correct?\\(1) The equivalent e.m.f. of the combination is unchanged.\\(2) The equivalent internal resistance of the combination decreases.\\(3) The current through the resistor is directly proportional to the number of cells.',
    st('12'), [st('1'), st('2'), st('123')], 'A',
    r'並聯相同電池：電動勢不變，等效內阻 $\dfrac{r}{n}$ 減小。(3) 錯：$I=\dfrac{\varepsilon}{R+r/n}$，電流只會稍為增加並趨向 $\dfrac{\varepsilon}{R}$，不會與 $n$ 成正比。',
    r'For identical cells in parallel the e.m.f. is unchanged and the equivalent internal resistance $\dfrac{r}{n}$ decreases. (3) is wrong: $I=\dfrac{\varepsilon}{R+r/n}$ increases only slightly towards $\dfrac{\varepsilon}{R}$; it is not proportional to $n$.'))

# E-MC24 中：電池與兩個串聯電阻器，伏特計接在其中一個（圖）
r, R1, R2, V2 = 0.50, 2.0, 3.5, 2.1
I = V2 / R2
eps = I * (R1 + R2 + r)
Q.append(mc(E, 2,
    r'在圖示的電路中，電池組的內阻為 0.50 $\Omega$，伏特計是理想的。伏特計接在 3.5 $\Omega$ 電阻器兩端，讀數是 2.1 V。電池組的電動勢 $\varepsilon$ 是多少？',
    r'In the circuit shown, the internal resistance of the battery is 0.50 $\Omega$ and the voltmeter is ideal. The voltmeter is connected across the 3.5 $\Omega$ resistor and reads 2.1 V. What is the e.m.f. $\varepsilon$ of the battery?',
    sf(eps) + ' V', [sf(I * (R1 + R2)) + ' V', sf(V2 / R2 * (R2 + r)) + ' V', sf(V2 * (R1 + R2 + r) / R1) + ' V'], 'C',
    r'$I=\dfrac{2.1}{3.5}=%s$ A；$\varepsilon=I(R_1+R_2+r)=(%s)(2.0+3.5+0.50)=%s$ V。A：忽略內阻；B：漏了 2.0 $\Omega$ 電阻器；D：用錯電阻器計算電流。' % (sf(I), sf(I), sf(eps)),
    r'$I=\dfrac{2.1}{3.5}=%s$ A; $\varepsilon=I(R_1+R_2+r)=(%s)(2.0+3.5+0.50)=%s$ V. A: internal resistance ignored; B: the 2.0 $\Omega$ resistor omitted; D: current found using the wrong resistor.' % (sf(I), sf(I), sf(eps)),
    fig=loop(top=[('R', r'2.0 $\Omega$'), ('R', r'3.5 $\Omega$')], vtop=[(1, 2)], r=r'0.50 $\Omega$')))

# E-MC25 中：由一個電池改為三個串聯
e1, r1, RL = 1.5, 1.0, 2.0
I1 = e1 / (RL + r1)
I3 = 3 * e1 / (RL + 3 * r1)
Q.append(mc(E, 2,
    r'一個電動勢為 1.5 V、內阻為 1.0 $\Omega$ 的電池接到一個 2.0 $\Omega$ 的燈泡時，電流為 %s A。若改用三個這樣的電池串聯，接到同一個燈泡，電流是多少？（假設燈泡的電阻保持不變。）' % sf(I1),
    r'When a cell of e.m.f. 1.5 V and internal resistance 1.0 $\Omega$ is connected to a 2.0 $\Omega$ lamp, the current is %s A. If three such cells in series are connected to the same lamp instead, what is the current? (Assume that the resistance of the lamp stays constant.)' % sf(I1),
    sf(I3) + ' A', [sf(3 * I1) + ' A', sf(I1) + ' A', sf(3 * e1 / RL) + ' A'], 'D',
    r'$\varepsilon=4.5$ V，$r=3.0\ \Omega$：$I=\dfrac{4.5}{2.0+3.0}=%s$ A。A：以為電流變為三倍，漏了內阻也增至三倍；B：以為不變；C：忽略內阻。' % sf(I3),
    r'$\varepsilon=4.5$ V and $r=3.0\ \Omega$: $I=\dfrac{4.5}{2.0+3.0}=%s$ A. A: current taken as tripled, forgetting that the internal resistance also triples; B: taken as unchanged; C: internal resistance ignored.' % sf(I3)))

# E-MC26 中：電池轉換的化學能
eps, r, I, t = 6.0, 0.50, 2.0, 60
Q.append(mc(E, 2,
    r'一個電動勢為 6.0 V、內阻為 0.50 $\Omega$ 的電池組輸出 2.0 A 的穩定電流，維持 60 s。在這段時間內，電池組內有多少化學能轉換成電能？',
    r'A battery of e.m.f. 6.0 V and internal resistance 0.50 $\Omega$ delivers a steady current of 2.0 A for 60 s. How much chemical energy in the battery is converted into electrical energy during this time?',
    sf(eps * I * t) + ' J', [sf((eps - I * r) * I * t) + ' J', sf(I ** 2 * r * t) + ' J', sf(eps * t) + ' J'], 'A',
    r'通過的電荷 $Q=It=(2.0)(60)=120$ C；轉換的能量 $=Q\varepsilon=(120)(6.0)=%s$ J。B：%s J 只是傳到外電路的能量（用了端電壓）；C：只是內阻產生的熱；D：漏了電流。' % (sf(eps * I * t), sf((eps - I * r) * I * t)),
    r'Charge passing $Q=It=(2.0)(60)=120$ C; energy converted $=Q\varepsilon=(120)(6.0)=%s$ J. B: %s J is only the energy delivered to the external circuit (terminal voltage used); C: only the heat produced in the internal resistance; D: current omitted.' % (sf(eps * I * t), sf((eps - I * r) * I * t))))

# E-MC27 難：最少需要多少個電池
e1, r1, R, Imin = 2.0, 0.50, 10.0, 1.0
nmin = math.ceil(Imin * R / (e1 - Imin * r1) - 1e-12)
assert nmin == 7
Q.append(mc(E, 3,
    r'若干個相同的電池串聯後接到一個 10.0 $\Omega$ 電阻器。每個電池的電動勢為 2.0 V，內阻為 0.50 $\Omega$。要使通過電阻器的電流最少為 1.0 A，最少需要多少個電池？',
    r'A number of identical cells are connected in series to a 10.0 $\Omega$ resistor. Each cell has an e.m.f. of 2.0 V and an internal resistance of 0.50 $\Omega$. What is the minimum number of cells needed so that the current through the resistor is at least 1.0 A?',
    '7', ['5', '6', '8'], 'B',
    r'$n$ 個電池：$I=\dfrac{2.0n}{10.0+0.50n}\ge1.0$，$2.0n\ge10.0+0.50n$，$n\ge6.67$，所以最少 7 個（驗算：6 個時 $I=\dfrac{12}{13}=%s$ A；7 個時 $I=\dfrac{14}{13.5}=%s$ A）。A：忽略內阻（$\dfrac{10}{2.0}=5$）；C：把 6.67 捨去；D：多於最少數目。' % (sf(12 / 13, 2), sf(14 / 13.5, 3)),
    r'With $n$ cells: $I=\dfrac{2.0n}{10.0+0.50n}\ge1.0$, $2.0n\ge10.0+0.50n$, $n\ge6.67$, so at least 7 cells (check: 6 cells give $I=\dfrac{12}{13}=%s$ A; 7 cells give $I=\dfrac{14}{13.5}=%s$ A). A: internal resistance ignored ($\dfrac{10}{2.0}=5$); C: 6.67 rounded down; D: more than the minimum.' % (sf(12 / 13, 2), sf(14 / 13.5, 3))))

# E-MC28 難：令 0.50 Ω 電阻器電流最大的接法
e1, r1, R = 1.5, 1.0, 0.50
I_single = e1 / (R + r1)
I_ser = 2 * e1 / (R + 2 * r1)
I_par = e1 / (R + r1 / 2)
assert I_par > I_ser > I_single
Q.append(mc(E, 3,
    r'有兩個相同的電池，每個的電動勢為 1.5 V，內阻為 1.0 $\Omega$。以下哪一種接法可令一個 0.50 $\Omega$ 電阻器的電流最大？',
    r'There are two identical cells, each of e.m.f. 1.5 V and internal resistance 1.0 $\Omega$. Which of the following arrangements gives the largest current in a 0.50 $\Omega$ resistor?',
    ('兩個電池並聯後接到電阻器', 'the two cells in parallel connected to the resistor'),
    [('只用一個電池接到電阻器', 'only one cell connected to the resistor'),
     ('兩個電池串聯後接到電阻器', 'the two cells in series connected to the resistor'),
     ('兩個電池串聯（其中一個反接）後接到電阻器', 'the two cells in series, one reversed, connected to the resistor')], 'D',
    r'一個：$\dfrac{1.5}{1.5}=%s$ A；串聯：$\dfrac{3.0}{0.50+2.0}=%s$ A；並聯：$\dfrac{1.5}{0.50+0.50}=%s$ A；一個反接：電動勢為零，電流為零。外電阻比內阻小時，並聯可大大減小總內阻，電流最大。' % (sf(I_single), sf(I_ser), sf(I_par)),
    r'One cell: $\dfrac{1.5}{1.5}=%s$ A; series: $\dfrac{3.0}{0.50+2.0}=%s$ A; parallel: $\dfrac{1.5}{0.50+0.50}=%s$ A; one reversed: zero e.m.f., zero current. When the external resistance is smaller than the internal resistance, connecting in parallel greatly reduces the total internal resistance and gives the largest current.' % (sf(I_single), sf(I_ser), sf(I_par))))

# E-MC29 難：外電阻加倍，電流變為 0.6 倍
Q.append(mc(E, 3,
    r'一個電池接到一個電阻為 $R$ 的電阻器。若把 $R$ 換成一個電阻為 $2R$ 的電阻器，電流變為原來的 0.60 倍。電池的內阻 $r$ 與 $R$ 的比 $\dfrac{r}{R}$ 是多少？',
    r'A cell is connected to a resistor of resistance $R$. When it is replaced by a resistor of resistance $2R$, the current becomes 0.60 times the original. What is the ratio $\dfrac{r}{R}$, where $r$ is the internal resistance of the cell?',
    '0.50', ['0.20', '0.60', '2.0'], 'C',
    r'$\dfrac{I_2}{I_1}=\dfrac{R+r}{2R+r}=0.60$，$R+r=1.2R+0.60r$，$0.40r=0.20R$，$\dfrac{r}{R}=0.50$。若沒有內阻，比值應為 0.50（電流減半）；電流只降至 0.60 倍正因為有內阻。A：分母漏了內阻，寫成 $\dfrac{R+r}{2R}=0.60$，得 $\dfrac{r}{R}=0.20$；B：誤把電流的倍數 0.60 直接當作 $\dfrac{r}{R}$；D：把 $\dfrac{R}{r}$ 當作答案。',
    r'$\dfrac{I_2}{I_1}=\dfrac{R+r}{2R+r}=0.60$, $R+r=1.2R+0.60r$, $0.40r=0.20R$, so $\dfrac{r}{R}=0.50$. Without internal resistance the current would halve; it falls only to 0.60 times because of the internal resistance. A: $r$ omitted from the denominator, i.e. $\dfrac{R+r}{2R}=0.60$, giving $\dfrac{r}{R}=0.20$; B: the current factor 0.60 wrongly taken as $\dfrac{r}{R}$; D: $\dfrac{R}{r}$ given instead.'))

# E-MC30 難：端電壓讀數求內阻（加並聯電阻器）
R, V1, V2 = 6.0, 2.4, 2.0
I1, I2 = V1 / R, V2 / (R / 2)
r = (V1 - V2) / (I2 - I1)
eps = V1 + I1 * r
Q.append(mc(E, 3,
    r'一個電池組只接上一個 6.0 $\Omega$ 電阻器時，端電壓是 2.4 V。再把另一個 6.0 $\Omega$ 電阻器與它並聯後，端電壓降至 2.0 V。電池組的內阻是多少？',
    r'When a battery is connected to a single 6.0 $\Omega$ resistor, its terminal voltage is 2.4 V. When another 6.0 $\Omega$ resistor is connected in parallel with it, the terminal voltage falls to 2.0 V. What is the internal resistance of the battery?',
    O(r), [O((V1 - V2) / I1), O((V1 - V2) / I2, 2), O(R / 2)], 'B',
    r'$I_1=\dfrac{2.4}{6.0}=%s$ A，$I_2=\dfrac{2.0}{3.0}=%s$ A。$\varepsilon=2.4+%sr=2.0+%sr$，$r=\dfrac{0.4}{%s}=%s\ \Omega$（$\varepsilon=%s$ V）。A、C：只用其中一個電流去除 0.4 V；D：3.0 $\Omega$ 是並聯後的外電阻。' % (sf(I1), sf(I2, 3), sf(I1), sf(I2, 3), sf(I2 - I1, 3), sf(r), sf(eps)),
    r'$I_1=\dfrac{2.4}{6.0}=%s$ A, $I_2=\dfrac{2.0}{3.0}=%s$ A. $\varepsilon=2.4+%sr=2.0+%sr$, so $r=\dfrac{0.4}{%s}=%s\ \Omega$ ($\varepsilon=%s$ V). A, C: 0.4 V divided by only one of the currents; D: 3.0 $\Omega$ is the external resistance in parallel.' % (sf(I1), sf(I2, 3), sf(I1), sf(I2, 3), sf(I2 - I1, 3), sf(r), sf(eps))))
assert abs(r - 1.5) < 1e-9

# E-MC31 難：串聯電池（判斷）
Q.append(mc(E, 3,
    r'把 $n$ 個相同的電池串聯，每個電池的電動勢為 $\varepsilon$，內阻為 $r$。與單一個電池比較，以下哪些陳述是正確的？\\(1) 電池組的電動勢是 $n\varepsilon$。\\(2) 用電阻可略的導線把電池組兩端連接起來時，電流與單一個電池短路時相同。\\(3) 接上同一個外電阻時，電流一定是單一個電池時的 $n$ 倍。',
    r'$n$ identical cells, each of e.m.f. $\varepsilon$ and internal resistance $r$, are connected in series. Compared with a single cell, which of the following statements are correct?\\(1) The e.m.f. of the battery is $n\varepsilon$.\\(2) When the terminals of the battery are joined by a wire of negligible resistance, the current is the same as when a single cell is short-circuited.\\(3) With the same external resistor, the current is always $n$ times that with a single cell.',
    st('12'), [st('1'), st('13'), st('123')], 'A',
    r'(1) 正確。(2) 正確：短路電流 $=\dfrac{n\varepsilon}{nr}=\dfrac{\varepsilon}{r}$，與單一個電池相同。(3) 錯：$I=\dfrac{n\varepsilon}{R+nr}$，只有當 $r$ 可略時才是 $n$ 倍。',
    r'(1) is correct. (2) is correct: short-circuit current $=\dfrac{n\varepsilon}{nr}=\dfrac{\varepsilon}{r}$, the same as one cell. (3) is wrong: $I=\dfrac{n\varepsilon}{R+nr}$, which is $n$ times only if $r$ is negligible.'))

# E-MC32 難：短路電流與端電壓求電動勢
Isc, V, I = 3.0, 1.25, 0.50
r = V / (Isc - I)
eps = Isc * r
Q.append(mc(E, 3,
    r'一個電池短路時（兩端用電阻可略的導線連接）的電流為 3.0 A。當它輸出 0.50 A 的電流時，端電壓為 1.25 V。電池的電動勢是多少？',
    r'When a cell is short-circuited (its terminals joined by a wire of negligible resistance), the current is 3.0 A. When it delivers a current of 0.50 A, its terminal voltage is 1.25 V. What is the e.m.f. of the cell?',
    sf(eps) + ' V', [sf(V, 3) + ' V', sf(Isc * V / I) + ' V', sf(V / I) + ' V'], 'A',
    r'$\varepsilon=3.0r$ 及 $\varepsilon=1.25+0.50r$，所以 $3.0r=1.25+0.50r$，$r=%s\ \Omega$，$\varepsilon=%s$ V。B：以為端電壓等於電動勢；C：誤把 $\dfrac{1.25}{0.50}=2.5\ \Omega$ 當作內阻，再乘以 3.0 A；D：2.5 是外電阻的數值，不是電動勢。' % (sf(r), sf(eps)),
    r'$\varepsilon=3.0r$ and $\varepsilon=1.25+0.50r$, so $3.0r=1.25+0.50r$, $r=%s\ \Omega$ and $\varepsilon=%s$ V. B: terminal voltage taken as the e.m.f.; C: $\dfrac{1.25}{0.50}=2.5\ \Omega$ wrongly taken as the internal resistance and multiplied by 3.0 A; D: 2.5 is the value of the external resistance, not the e.m.f.' % (sf(r), sf(eps))))

# E-MC33 難：閉合開關（並聯電阻器）後的端電壓（圖）
eps, r, R = 7.5, 2.0, 8.0
I1 = eps / (R + r)
I2 = eps / (R / 2 + r)
V2 = I2 * R / 2
Q.append(mc(E, 3,
    r'在圖示的電路中，兩個 8.0 $\Omega$ 電阻器接到一個電動勢和內阻都未知的電池組，安培計是理想的。開關 S 斷開時，安培計的讀數是 %s A；S 閉合時，安培計的讀數是 %s A。S 閉合時電池組的端電壓是多少？' % (sf(I1), sf(I2, 3)),
    r'In the circuit shown, two 8.0 $\Omega$ resistors are connected to a battery of unknown e.m.f. and internal resistance. The ammeter is ideal. When switch S is open, the ammeter reads %s A; when S is closed, it reads %s A. What is the terminal voltage of the battery when S is closed?' % (sf(I1), sf(I2, 3)),
    sf(V2) + ' V', [sf(I2 * R) + ' V', sf(I1 * R) + ' V', sf(eps) + ' V'], 'A',
    r'S 斷開：$\varepsilon=0.75(8.0+r)$；S 閉合（外電阻 4.0 $\Omega$）：$\varepsilon=1.25(4.0+r)$。解得 $r=%s\ \Omega$，$\varepsilon=%s$ V。S 閉合時端電壓 $=1.25\times4.0=%s$ V。B：誤用 8.0 $\Omega$；C：S 斷開時的端電壓；D：電動勢。' % (sf(r), sf(eps), sf(V2)),
    r'S open: $\varepsilon=0.75(8.0+r)$; S closed (external resistance 4.0 $\Omega$): $\varepsilon=1.25(4.0+r)$. Solving, $r=%s\ \Omega$ and $\varepsilon=%s$ V. Terminal voltage with S closed $=1.25\times4.0=%s$ V. B: 8.0 $\Omega$ wrongly used; C: the terminal voltage with S open; D: the e.m.f.' % (sf(r), sf(eps), sf(V2)),
    fig=ploop([('R', r'8.0 $\Omega$'), ('R', r'8.0 $\Omega$')], sws=[None, 'S'], gap=2.0)))

# =====================================================================
# MC：電路中的功率（17 題：易 5、中 9、難 3）
# =====================================================================
# P-MC1 易：內阻消耗的功率
I, r = 2.0, 0.30
Q.append(mc(PW, 1,
    r'一個電池組的內阻為 0.30 $\Omega$，它輸出 2.0 A 的電流。電池組內阻消耗的功率是多少？',
    r'A battery has an internal resistance of 0.30 $\Omega$ and delivers a current of 2.0 A. What is the power dissipated in the internal resistance of the battery?',
    sf(I ** 2 * r) + ' W', [sf(I * r) + ' W', sf(I ** 2 / r) + ' W', sf(I * r ** 2, 2) + ' W'], 'B',
    r'$P=I^2r=(2.0)^2(0.30)=%s$ W。A：用了 $Ir$（那是電壓）；C：用了 $\dfrac{I^2}{r}$；D：用了 $Ir^2$。' % sf(I ** 2 * r),
    r'$P=I^2r=(2.0)^2(0.30)=%s$ W. A: $Ir$ used (that is a voltage); C: $\dfrac{I^2}{r}$ used; D: $Ir^2$ used.' % sf(I ** 2 * r)))

# P-MC2 易：外電阻的功率（圖）
eps, r, R = 12, 1.0, 5.0
I = eps / (R + r)
Q.append(mc(PW, 1,
    r'圖示一個電動勢為 12 V、內阻為 1.0 $\Omega$ 的電池組接到一個 5.0 $\Omega$ 電阻器。電阻器消耗的功率是多少？',
    r'The figure shows a battery of e.m.f. 12 V and internal resistance 1.0 $\Omega$ connected to a 5.0 $\Omega$ resistor. What is the power dissipated in the resistor?',
    sf(I ** 2 * R) + ' W', [sf(eps * I) + ' W', sf(I ** 2 * r, 2) + ' W', sf(eps ** 2 / R, 3) + ' W'], 'D',
    r'$I=\dfrac{12}{5.0+1.0}=%s$ A；$P=I^2R=(%s)^2(5.0)=%s$ W。A：$\varepsilon I=24$ W 是電池組供應的總功率；B：內阻消耗的功率；C：用了 $\dfrac{\varepsilon^2}{R}$，忽略了內阻。' % (sf(I), sf(I), sf(I ** 2 * R)),
    r'$I=\dfrac{12}{5.0+1.0}=%s$ A; $P=I^2R=(%s)^2(5.0)=%s$ W. A: $\varepsilon I=24$ W is the total power supplied by the battery; B: power in the internal resistance; C: $\dfrac{\varepsilon^2}{R}$ used, ignoring the internal resistance.' % (sf(I), sf(I), sf(I ** 2 * R)),
    fig=loop(right=('R', r'5.0 $\Omega$'), eps='12 V', r=r'1.0 $\Omega$')))

# P-MC3 易：額定值求正常工作電流
Q.append(mc(PW, 1,
    r'一個燈泡標有「6.0 V，3.0 W」。燈泡正常發亮時，通過它的電流是多少？',
    r'A lamp is marked "6.0 V, 3.0 W". What is the current through the lamp when it lights normally?',
    '0.50 A', ['2.0 A', '18 A', '12 A'], 'C',
    r'$I=\dfrac{P}{V}=\dfrac{3.0}{6.0}=0.50$ A。A：比例倒轉；B：把兩數相乘；D：12 是燈泡的電阻（$\Omega$），不是電流。',
    r'$I=\dfrac{P}{V}=\dfrac{3.0}{6.0}=0.50$ A. A: ratio inverted; B: the two values multiplied; D: 12 is the resistance of the lamp (in $\Omega$), not the current.'))

# P-MC4 易：串聯電阻器的功率比
Q.append(mc(PW, 1,
    r'一個 2.0 $\Omega$ 電阻器和一個 6.0 $\Omega$ 電阻器串聯後接到一個電池組。2.0 $\Omega$ 電阻器消耗的功率與 6.0 $\Omega$ 電阻器消耗的功率之比是多少？',
    r'A 2.0 $\Omega$ resistor and a 6.0 $\Omega$ resistor are connected in series to a battery. What is the ratio of the power dissipated in the 2.0 $\Omega$ resistor to that in the 6.0 $\Omega$ resistor?',
    '1 : 3', ['3 : 1', '1 : 9', '1 : 1'], 'A',
    r'串聯時電流相同，$P=I^2R\propto R$，所以 $P_2:P_6=2.0:6.0=1:3$。B：用了 $P=\dfrac{V^2}{R}$ 但以為電壓相同（並聯時才對）；C：誤以為 $P\propto R^2$；D：誤以為功率相同。',
    r'In series the current is the same, so $P=I^2R\propto R$ and $P_2:P_6=2.0:6.0=1:3$. B: $P=\dfrac{V^2}{R}$ used assuming equal voltages (true only in parallel); C: $P\propto R^2$ wrongly assumed; D: powers wrongly taken as equal.'))

# P-MC5 易：並聯電阻器的功率比
Q.append(mc(PW, 1,
    r'一個 3.0 $\Omega$ 電阻器和一個 6.0 $\Omega$ 電阻器並聯後接到一個電池組。哪一個電阻器消耗的功率較大？兩者的功率之比 $P_{3\Omega}:P_{6\Omega}$ 是多少？',
    r'A 3.0 $\Omega$ resistor and a 6.0 $\Omega$ resistor are connected in parallel to a battery. Which resistor dissipates more power, and what is the ratio $P_{3\Omega}:P_{6\Omega}$?',
    ('3.0 $\\Omega$ 電阻器，2 : 1', 'the 3.0 $\\Omega$ resistor, 2 : 1'),
    [('6.0 $\\Omega$ 電阻器，1 : 2', 'the 6.0 $\\Omega$ resistor, 1 : 2'),
     ('3.0 $\\Omega$ 電阻器，4 : 1', 'the 3.0 $\\Omega$ resistor, 4 : 1'),
     ('兩者相同，1 : 1', 'the same, 1 : 1')], 'B',
    r'並聯時電壓相同，$P=\dfrac{V^2}{R}\propto\dfrac{1}{R}$，所以 $P_3:P_6=6.0:3.0=2:1$，3.0 $\Omega$ 電阻器的功率較大。A：用了串聯的 $P\propto R$；C：誤以為與 $R^2$ 有關；D：誤以為功率相同。',
    r'In parallel the voltage is the same, so $P=\dfrac{V^2}{R}\propto\dfrac{1}{R}$ and $P_3:P_6=6.0:3.0=2:1$; the 3.0 $\Omega$ resistor dissipates more. A: $P\propto R$ for series used; C: wrongly related to $R^2$; D: powers wrongly taken as equal.'))

# P-MC6 中：令燈泡正常發亮所需的串聯電阻（圖）
eps, r, VL, PL = 4.5, 1.0, 3.0, 1.5
I = PL / VL
RL = VL / I
Rs = eps / I - RL - r
Q.append(mc(PW, 2,
    r'一個標有「3.0 V，1.5 W」的燈泡 L 與一個電阻器 $R$ 串聯，接到一個電動勢為 4.5 V、內阻為 1.0 $\Omega$ 的電池組，如圖所示。要令燈泡正常發亮，$R$ 應是多少？',
    r'A lamp L marked "3.0 V, 1.5 W" is connected in series with a resistor $R$ to a battery of e.m.f. 4.5 V and internal resistance 1.0 $\Omega$, as shown. What should $R$ be so that the lamp lights normally?',
    O(Rs), [O(Rs + r), O(eps / I), O(r)], 'C',
    r'正常發亮時 $I=\dfrac{1.5}{3.0}=0.50$ A，$R_L=\dfrac{3.0}{0.50}=6.0\ \Omega$。總電阻 $=\dfrac{4.5}{0.50}=9.0\ \Omega$，$R=9.0-6.0-1.0=%s\ \Omega$。A：忽略內阻；B：9.0 $\Omega$ 是總電阻；D：誤以為 $R$ 只須等於內阻。' % sf(Rs),
    r'For normal brightness $I=\dfrac{1.5}{3.0}=0.50$ A and $R_L=\dfrac{3.0}{0.50}=6.0\ \Omega$. Total resistance $=\dfrac{4.5}{0.50}=9.0\ \Omega$, so $R=9.0-6.0-1.0=%s\ \Omega$. A: internal resistance ignored; B: 9.0 $\Omega$ is the total resistance; D: $R$ wrongly taken to equal the internal resistance.' % sf(Rs),
    fig=loop(top=[('L', 'L'), ('R', '$R$')], eps='4.5 V', r=r'1.0 $\Omega$')))

# P-MC7 中：電池組功率中傳到外電阻的百分比
eps, r, R = 6.0, 1.0, 5.0
f = R / (R + r)
Q.append(mc(PW, 2,
    r'一個電動勢為 6.0 V、內阻為 1.0 $\Omega$ 的電池組接到一個 5.0 $\Omega$ 電阻器。在電池組供應的總功率中，有百分之幾傳到電阻器？',
    r'A battery of e.m.f. 6.0 V and internal resistance 1.0 $\Omega$ is connected to a 5.0 $\Omega$ resistor. What percentage of the total power supplied by the battery is delivered to the resistor?',
    pct(f * 100), [pct((1 - f) * 100), pct(r / R * 100, 2), '100\\%'], 'D',
    r'$I=\dfrac{6.0}{6.0}=1.0$ A；總功率 $\varepsilon I=6.0$ W，電阻器 $I^2R=5.0$ W。百分比 $=\dfrac{5.0}{6.0}\times100\%%=%s\%%$（即 $\dfrac{R}{R+r}$）。A：是在內阻消耗的百分比；B：誤求內阻與電阻器的功率之比 $\dfrac{I^2r}{I^2R}=\dfrac{1.0}{5.0}$；C：忽略內阻。' % sf(f * 100),
    r'$I=\dfrac{6.0}{6.0}=1.0$ A; total power $\varepsilon I=6.0$ W and power in the resistor $I^2R=5.0$ W. Percentage $=\dfrac{5.0}{6.0}\times100\%%=%s\%%$ (i.e. $\dfrac{R}{R+r}$). A: the percentage dissipated in the internal resistance; B: the ratio of the power in the internal resistance to that in the resistor, $\dfrac{I^2r}{I^2R}=\dfrac{1.0}{5.0}$, found instead; C: internal resistance ignored.' % sf(f * 100)))

# P-MC8 中：增大外電阻（判斷）
Q.append(mc(PW, 2,
    r'一個電動勢為 $\varepsilon$、內阻為 $r$ 的電池組接到一個變阻器。把變阻器的電阻增大。以下哪些陳述是正確的？\\(1) 電池組供應的總功率 $\varepsilon I$ 減少。\\(2) 內阻消耗的功率減少。\\(3) 電池組的端電壓增加。',
    r'A battery of e.m.f. $\varepsilon$ and internal resistance $r$ is connected to a rheostat. The resistance of the rheostat is increased. Which of the following statements are correct?\\(1) The total power supplied by the battery, $\varepsilon I$, decreases.\\(2) The power dissipated in the internal resistance decreases.\\(3) The terminal voltage of the battery increases.',
    st('123'), [st('12'), st('13'), st('3')], 'C',
    r'外電阻增大，$I=\dfrac{\varepsilon}{R+r}$ 減少：(1) $\varepsilon I$ 減少；(2) $I^2r$ 減少；(3) $V=\varepsilon-Ir$ 增加。三句都正確。',
    r'Increasing the external resistance decreases $I=\dfrac{\varepsilon}{R+r}$: (1) $\varepsilon I$ decreases; (2) $I^2r$ decreases; (3) $V=\varepsilon-Ir$ increases. All three are correct.'))

# P-MC9 中：比較混合電路中各電阻器的功率（圖）
R1, R2, R3 = 4.0, 6.0, 3.0
# 設總電流為 I：P1 = 4 I^2，P2 = 6 (I/3)^2，P3 = 3 (2I/3)^2
p1, p2, p3 = R1, R2 / 9, R3 * 4 / 9
assert p1 > p3 > p2
Q.append(mc(PW, 2,
    r'在圖示的電路中，4.0 $\Omega$ 電阻器 X 與並聯的 6.0 $\Omega$ 電阻器 Y 和 3.0 $\Omega$ 電阻器 Z 串聯，接到一個有內阻的電池組。以下哪一項正確地把三個電阻器消耗的功率由大至小排列？',
    r'In the circuit shown, a 4.0 $\Omega$ resistor X is connected in series with a 6.0 $\Omega$ resistor Y and a 3.0 $\Omega$ resistor Z in parallel, to a battery with internal resistance. Which of the following correctly arranges the power dissipated in the three resistors in descending order?',
    'X, Z, Y', ['Y, X, Z', 'Z, Y, X', 'X, Y, Z'], 'B',
    r'設總電流為 $I$：Y 和 Z 的電流分別為 $\dfrac{I}{3}$ 和 $\dfrac{2I}{3}$。$P_X=4.0I^2$，$P_Y=6.0\left(\dfrac{I}{3}\right)^2=%sI^2$，$P_Z=3.0\left(\dfrac{2I}{3}\right)^2=%sI^2$。所以 X > Z > Y。A：以為電阻愈大功率愈大；D：漏了 Y、Z 的電流較小。' % (sf(p2, 2), sf(p3, 2)),
    r'Let the total current be $I$: Y and Z carry $\dfrac{I}{3}$ and $\dfrac{2I}{3}$. $P_X=4.0I^2$, $P_Y=6.0\left(\dfrac{I}{3}\right)^2=%sI^2$, $P_Z=3.0\left(\dfrac{2I}{3}\right)^2=%sI^2$. So X > Z > Y. A: larger resistance wrongly taken to mean larger power; D: the smaller currents in Y and Z overlooked.' % (sf(p2, 2), sf(p3, 2)),
    fig=PIC + cellv(0, 0, 3.2) + r'\draw (0,3.2) -- (0.6,3.2) to[R,l={X}] (2.6,3.2) -- (3.2,3.2);'
        + r'\draw (3.2,3.2) -- (3.2,4.0) to[R,l={Y}] (5.4,4.0) -- (5.4,3.2);'
        + r'\draw (3.2,3.2) -- (3.2,2.4) to[R,l_={Z}] (5.4,2.4) -- (5.4,3.2);'
        + r'\draw (5.4,3.2) -- (6.0,3.2) -- (6.0,0) -- (0,0);' + dot((3.2, 3.2), (5.4, 3.2)) + END))

# P-MC10 中：電阻器的最大電壓
Rr, Pmax = 100, 0.25
Vmax = math.sqrt(Pmax * Rr)
Q.append(mc(PW, 2,
    r'一個電阻器標有「100 $\Omega$，0.25 W」，表示它消耗的功率不可超過 0.25 W。它兩端最多可加多大的電壓？',
    r'A resistor is marked "100 $\Omega$, 0.25 W", meaning that the power dissipated in it must not exceed 0.25 W. What is the maximum voltage that can be applied across it?',
    sf(Vmax) + ' V', [sf(Pmax * Rr) + ' V', sf(math.sqrt(Pmax / Rr), 2) + ' V', sf(Pmax / Rr, 2) + ' V'], 'D',
    r'$P=\dfrac{V^2}{R}$，$V_\text{max}=\sqrt{PR}=\sqrt{(0.25)(100)}=%s$ V。A：忘了開方；B：%s 是最大電流（A），不是電壓；C：誤以為 $P=VR$，得 $V=\dfrac{P}{R}=%s$ V。' % (sf(Vmax), sf(math.sqrt(Pmax / Rr), 2), sf(Pmax / Rr, 2)),
    r'$P=\dfrac{V^2}{R}$, so $V_\text{max}=\sqrt{PR}=\sqrt{(0.25)(100)}=%s$ V. A: square root forgotten; B: %s is the maximum current (in A), not the voltage; C: $P=VR$ wrongly assumed, giving $V=\dfrac{P}{R}=%s$ V.' % (sf(Vmax), sf(math.sqrt(Pmax / Rr), 2), sf(Pmax / Rr, 2))))

# P-MC11 中：由總功率及輸出功率求內阻
eps, I, Pout = 9.0, 0.80, 6.4
Ptot = eps * I
r = (Ptot - Pout) / I ** 2
Q.append(mc(PW, 2,
    r'一個電動勢為 9.0 V 的電池組輸出 0.80 A 的電流，傳到外電路的功率是 6.4 W。電池組的內阻是多少？',
    r'A battery of e.m.f. 9.0 V delivers a current of 0.80 A, and the power delivered to the external circuit is 6.4 W. What is the internal resistance of the battery?',
    O(r, 3), [O((Ptot - Pout) / I), O(Pout / I ** 2), O(eps / I, 3)], 'C',
    r'總功率 $\varepsilon I=(9.0)(0.80)=7.2$ W；內阻消耗 $7.2-6.4=0.8$ W $=I^2r$，$r=\dfrac{0.8}{0.80^2}=%s\ \Omega$。A：用 0.8 W 除以 $I$（不是 $I^2$）；B：%s $\Omega$ 是外電阻；D：%s $\Omega$ 是總電阻。' % (sf(r, 3), sf(Pout / I ** 2), sf(eps / I, 3)),
    r'Total power $\varepsilon I=(9.0)(0.80)=7.2$ W; power in the internal resistance $=7.2-6.4=0.8$ W $=I^2r$, so $r=\dfrac{0.8}{0.80^2}=%s\ \Omega$. A: 0.8 W divided by $I$ (not $I^2$); B: %s $\Omega$ is the external resistance; D: %s $\Omega$ is the total resistance.' % (sf(r, 3), sf(Pout / I ** 2), sf(eps / I, 3))))

# P-MC12 中：電熱器接到有內阻的電池組
eps, r, R = 12, 0.40, 2.0
I = eps / (R + r)
Q.append(mc(PW, 2,
    r'一個電阻為 2.0 $\Omega$ 的小型電熱器接到一個電動勢為 12 V、內阻為 0.40 $\Omega$ 的電池組。電熱器的功率是多少？',
    r'A small heater of resistance 2.0 $\Omega$ is connected to a battery of e.m.f. 12 V and internal resistance 0.40 $\Omega$. What is the power of the heater?',
    sf(I ** 2 * R) + ' W', [sf(eps ** 2 / R) + ' W', sf(eps * I) + ' W', sf(I ** 2 * r) + ' W'], 'D',
    r'$I=\dfrac{12}{2.0+0.40}=%s$ A；$P=I^2R=(%s)^2(2.0)=%s$ W。A：忽略內阻；B：$\varepsilon I$ 是電池組供應的總功率；C：內阻消耗的功率。' % (sf(I), sf(I), sf(I ** 2 * R)),
    r'$I=\dfrac{12}{2.0+0.40}=%s$ A; $P=I^2R=(%s)^2(2.0)=%s$ W. A: internal resistance ignored; B: $\varepsilon I$ is the total power supplied by the battery; C: power in the internal resistance.' % (sf(I), sf(I), sf(I ** 2 * R))))

# P-MC13 中：內阻在一段時間內產生的熱
eps, r, I, t = 1.5, 0.50, 0.30, 600
H = I ** 2 * r * t
Q.append(mc(PW, 2,
    r'一個電動勢為 1.5 V、內阻為 0.50 $\Omega$ 的電池令一個小燈泡發亮，電流為 0.30 A。在 10 分鐘內，電池內阻產生多少熱？',
    r'A cell of e.m.f. 1.5 V and internal resistance 0.50 $\Omega$ lights a small lamp with a current of 0.30 A. How much heat is produced in the internal resistance of the cell in 10 minutes?',
    sf(H) + ' J', [sf((eps - I * r) * I * t, 3) + ' J', sf(eps * I * t) + ' J', sf(I ** 2 * r * 10, 2) + ' J'], 'B',
    r'$H=I^2rt=(0.30)^2(0.50)(600)=%s$ J。A：%s J 是傳到燈泡的能量；C：%s J 是電池轉換的總能量；D：時間沒有換算為秒。' % (sf(H), sf((eps - I * r) * I * t, 3), sf(eps * I * t)),
    r'$H=I^2rt=(0.30)^2(0.50)(600)=%s$ J. A: %s J is the energy delivered to the lamp; C: %s J is the total energy converted by the cell; D: time not converted to seconds.' % (sf(H), sf((eps - I * r) * I * t, 3), sf(eps * I * t))))

# P-MC14 中：額定值燈泡接到有內阻的電池組
eps, r, Vr, Pr = 12, 1.0, 12, 36
RL = Vr ** 2 / Pr
I = eps / (RL + r)
Pa = I ** 2 * RL
Q.append(mc(PW, 2,
    r'一個標有「12 V，36 W」的燈泡接到一個電動勢為 12 V、內阻為 1.0 $\Omega$ 的電池組。假設燈泡的電阻保持不變，燈泡的實際功率是多少？',
    r'A lamp marked "12 V, 36 W" is connected to a battery of e.m.f. 12 V and internal resistance 1.0 $\Omega$. Assuming that the resistance of the lamp stays constant, what is the actual power of the lamp?',
    sf(Pa) + ' W', ['36 W', sf(eps * I) + ' W', sf(I ** 2 * r, 2) + ' W'], 'A',
    r'$R_L=\dfrac{V^2}{P}=\dfrac{12^2}{36}=4.0\ \Omega$；$I=\dfrac{12}{4.0+1.0}=%s$ A；$P=I^2R_L=(%s)^2(4.0)=%s$ W。B：忽略內阻；C：$\varepsilon I$ 是總功率；D：內阻消耗的功率。' % (sf(I), sf(I), sf(Pa)),
    r'$R_L=\dfrac{V^2}{P}=\dfrac{12^2}{36}=4.0\ \Omega$; $I=\dfrac{12}{4.0+1.0}=%s$ A; $P=I^2R_L=(%s)^2(4.0)=%s$ W. B: internal resistance ignored; C: $\varepsilon I$ is the total power; D: power in the internal resistance.' % (sf(I), sf(I), sf(Pa))))

# P-MC15 難：兩個額定值不同的燈泡串聯
R1 = 6.0 ** 2 / 12
R2 = 6.0 ** 2 / 6
I = 12 / (R1 + R2)
P1, P2 = I ** 2 * R1, I ** 2 * R2
Q.append(mc(PW, 3,
    r'燈泡 X 標有「6.0 V，12 W」，燈泡 Y 標有「6.0 V，6.0 W」。把兩者串聯後接到一個 12 V、內阻可略的電池組。假設燈泡的電阻保持不變。以下哪一項描述最可能是正確的？',
    r'Lamp X is marked "6.0 V, 12 W" and lamp Y is marked "6.0 V, 6.0 W". They are connected in series to a 12 V battery of negligible internal resistance. Assume that the resistances of the lamps stay constant. Which of the following is most likely to be correct?',
    ('Y 的功率超過額定功率，可能燒斷；X 比正常暗', 'Y operates above its rated power and may blow; X is dimmer than normal'),
    [('兩個燈泡兩端的電壓都是 6.0 V，所以都正常發亮', 'Both lamps have 6.0 V across them, so both light normally'),
     ('X 的功率超過額定功率，可能燒斷；Y 比正常暗', 'X operates above its rated power and may blow; Y is dimmer than normal'),
     ('兩個燈泡都比正常暗', 'Both lamps are dimmer than normal')], 'D',
    r'$R_X=\dfrac{6.0^2}{12}=%s\ \Omega$，$R_Y=\dfrac{6.0^2}{6.0}=%s\ \Omega$；$I=\dfrac{12}{%s}=%s$ A。$P_X=%s$ W（小於 12 W，較暗），$P_Y=%s$ W（大於 6.0 W，可能燒斷）。串聯時電阻較大的 Y 分得較大電壓（8.0 V），所以 A 錯。' % (sf(R1), sf(R2), sf(R1 + R2), sf(I, 3), sf(P1, 3), sf(P2, 3)),
    r'$R_X=\dfrac{6.0^2}{12}=%s\ \Omega$, $R_Y=\dfrac{6.0^2}{6.0}=%s\ \Omega$; $I=\dfrac{12}{%s}=%s$ A. $P_X=%s$ W (less than 12 W, dimmer), $P_Y=%s$ W (more than 6.0 W, may blow). In series the larger resistance Y takes the larger voltage (8.0 V), so A is wrong.' % (sf(R1), sf(R2), sf(R1 + R2), sf(I, 3), sf(P1, 3), sf(P2, 3))))

# P-MC16 難：多個燈泡並聯時每個燈泡的功率
eps, r, RL = 6.0, 1.0, 12
I3 = eps / (RL / 3 + r)
V3 = I3 * RL / 3
P3 = V3 ** 2 / RL
I1 = eps / (RL + r)
P1 = I1 ** 2 * RL
Q.append(mc(PW, 3,
    r'相同的燈泡（每個電阻為 12 $\Omega$）並聯後接到一個電動勢為 6.0 V、內阻為 1.0 $\Omega$ 的電池組。只接一個燈泡時，燈泡的功率是 %s W。若接上三個燈泡，每個燈泡的功率是多少？（假設燈泡的電阻保持不變。）' % sf(P1, 3),
    r'Identical lamps, each of resistance 12 $\Omega$, are connected in parallel to a battery of e.m.f. 6.0 V and internal resistance 1.0 $\Omega$. With only one lamp connected, its power is %s W. If three lamps are connected, what is the power of each lamp? (Assume that the resistance of the lamps stays constant.)' % sf(P1, 3),
    sf(P3, 3) + ' W', [sf(P1, 3) + ' W', sf(eps ** 2 / RL, 2) + ' W', sf(3 * P3, 3) + ' W'], 'C',
    r'外電阻 $=\dfrac{12}{3}=4.0\ \Omega$；$I=\dfrac{6.0}{4.0+1.0}=%s$ A；端電壓 $=%s\times4.0=%s$ V；每個燈泡 $P=\dfrac{%s^2}{12}=%s$ W。A：以為不變；B：忽略內阻；D：%s W 是三個燈泡的總功率。' % (sf(I3), sf(I3), sf(V3), sf(V3), sf(P3, 3), sf(3 * P3, 3)),
    r'External resistance $=\dfrac{12}{3}=4.0\ \Omega$; $I=\dfrac{6.0}{4.0+1.0}=%s$ A; terminal voltage $=%s\times4.0=%s$ V; each lamp $P=\dfrac{%s^2}{12}=%s$ W. A: taken as unchanged; B: internal resistance ignored; D: %s W is the total power of the three lamps.' % (sf(I3), sf(I3), sf(V3), sf(V3), sf(P3, 3), sf(3 * P3, 3))))

# P-MC17 難：兩個額定功率相同的電阻器串聯的最大電壓
Ra, Rb, Pm = 20, 10, 5.0
Ia, Ib = math.sqrt(Pm / Ra), math.sqrt(Pm / Rb)
Im = min(Ia, Ib)
Vm = Im * (Ra + Rb)
Q.append(mc(PW, 3,
    r'電阻器 X 標有「20 $\Omega$，5.0 W」，電阻器 Y 標有「10 $\Omega$，5.0 W」。把兩者串聯，要令兩個電阻器的功率都不超過額定值，串聯組合兩端最多可加多大的電壓？',
    r'Resistor X is marked "20 $\Omega$, 5.0 W" and resistor Y is marked "10 $\Omega$, 5.0 W". They are connected in series. What is the maximum voltage that can be applied across the combination without either resistor exceeding its rated power?',
    sf(Vm) + ' V', [sf(Ib * (Ra + Rb), 3) + ' V', sf(math.sqrt(Pm * Ra) + math.sqrt(Pm * Rb), 3) + ' V', '10 V'], 'B',
    r'最大電流：X $\sqrt{\dfrac{5.0}{20}}=%s$ A，Y $\sqrt{\dfrac{5.0}{10}}=%s$ A。串聯電流相同，取較小的 %s A。$V=%s\times30=%s$ V。A：用了 Y 的最大電流（X 會過熱）；C：把兩者各自的最大電壓相加（電流不能同時達到兩者的最大值）；D：只計 X 的最大電壓。' % (sf(Ia), sf(Ib, 3), sf(Im), sf(Im), sf(Vm)),
    r'Maximum currents: X $\sqrt{\dfrac{5.0}{20}}=%s$ A, Y $\sqrt{\dfrac{5.0}{10}}=%s$ A. The series current is common, so take the smaller, %s A. $V=%s\times30=%s$ V. A: maximum current of Y used (X would overheat); C: the two maximum voltages added (the current cannot reach both maxima); D: only the maximum voltage of X.' % (sf(Ia), sf(Ib, 3), sf(Im), sf(Im), sf(Vm))))

# =====================================================================
# SQ：電動勢與內阻（20 題：易 6、中 10、難 4）
# =====================================================================
# SQ-E1 易（圖）
eps, r, R = 1.6, 0.40, 3.6
I = eps / (R + r)
V = eps - I * r
Q.append(sq(E, 1,
    r'在圖示的電路中，一個電動勢為 1.6 V、內阻為 0.40 $\Omega$ 的電池接到一個電阻為 3.6 $\Omega$ 的燈泡。電表都是理想的。假設燈泡的電阻保持不變。',
    r'In the circuit shown, a cell of e.m.f. 1.6 V and internal resistance 0.40 $\Omega$ is connected to a lamp of resistance 3.6 $\Omega$. The meters are ideal. Assume that the resistance of the lamp stays constant.',
    [P(2, 2, r'求安培計的讀數。', r'Find the reading of the ammeter.',
       r'$I=\dfrac{\varepsilon}{R+r}=\dfrac{1.6}{3.6+0.40}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I),
       r'$I=\dfrac{\varepsilon}{R+r}=\dfrac{1.6}{3.6+0.40}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), '1M+1A'),
     P(2, 2, r'求伏特計的讀數。', r'Find the reading of the voltmeter.',
       r'$V=\varepsilon-Ir=1.6-(%s)(0.40)$ \quad 1M\\$=%s$ V \quad 1A' % (sf(I), sf(V, 3)),
       r'$V=\varepsilon-Ir=1.6-(%s)(0.40)$ \quad 1M\\$=%s$ V \quad 1A' % (sf(I), sf(V, 3)), '1M+1A'),
     P(1, 2, r'解釋為何伏特計的讀數小於電池的電動勢。', r'Explain why the voltmeter reading is less than the e.m.f. of the cell.',
       r'有電流通過內阻，內阻兩端有電壓 $Ir$（部分電能在電池內變為內能），所以端電壓 $=\varepsilon-Ir<\varepsilon$ \quad 1',
       r'Current flows through the internal resistance, so there is a voltage $Ir$ across it (some electrical energy becomes internal energy inside the cell); the terminal voltage $=\varepsilon-Ir<\varepsilon$ \quad 1', '1')],
    fig=loop(right=('L', ''), am=True, vcell=True, eps='1.6 V', r=r'0.40 $\Omega$')))

# SQ-E2 易（圖）：開關斷開及閉合
Vo, Vc, I = 4.5, 4.0, 0.25
r = (Vo - Vc) / I
R = Vc / I
Q.append(sq(E, 1,
    r'在圖示的電路中，電池組的電動勢為 $\varepsilon$，內阻為 $r$，電表都是理想的。開關 S 斷開時，伏特計的讀數是 4.5 V。閉合 S 後，伏特計的讀數是 4.0 V，安培計的讀數是 0.25 A。',
    r'In the circuit shown, the battery has e.m.f. $\varepsilon$ and internal resistance $r$, and the meters are ideal. When switch S is open, the voltmeter reads 4.5 V. After S is closed, the voltmeter reads 4.0 V and the ammeter reads 0.25 A.',
    [P(2, 2, r'寫出 $\varepsilon$ 的數值，並解釋你的答案。', r'Write down the value of $\varepsilon$ and explain your answer.',
       r'$\varepsilon=4.5$ V \quad 1A\\S 斷開時沒有電流，內阻兩端沒有電壓，端電壓等於電動勢 \quad 1',
       r'$\varepsilon=4.5$ V \quad 1A\\With S open there is no current, so there is no voltage across $r$ and the terminal voltage equals the e.m.f. \quad 1', '1A+1'),
     P(2, 2, r'求 $r$。', r'Find $r$.',
       r'$Ir=4.5-4.0=0.5$ V \quad 1M\\$r=\dfrac{0.5}{0.25}=%s\ \Omega$ \quad 1A' % sf(r),
       r'$Ir=4.5-4.0=0.5$ V \quad 1M\\$r=\dfrac{0.5}{0.25}=%s\ \Omega$ \quad 1A' % sf(r), '1M+1A'),
     P(2, 2, r'求電阻器 $R$ 的電阻。', r'Find the resistance of resistor $R$.',
       r'$R=\dfrac{V}{I}=\dfrac{4.0}{0.25}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(R),
       r'$R=\dfrac{V}{I}=\dfrac{4.0}{0.25}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(R), '1M+1A')],
    fig=loop(right=('R', '$R$'), am=True, vcell=True, sw='S')))

# SQ-E3 易（圖）：電筒的四個串聯電池
n, e1, r1, RL = 4, 1.5, 0.15, 5.4
I = n * e1 / (RL + n * r1)
V = I * RL
Q.append(sq(E, 1,
    r'一個電筒內有四個相同的電池串聯，接到一個電阻為 5.4 $\Omega$ 的燈泡，如圖所示。每個電池的電動勢為 1.5 V，內阻為 0.15 $\Omega$。安培計是理想的，燈泡的電阻保持不變。',
    r'A torch has four identical cells in series connected to a lamp of resistance 5.4 $\Omega$, as shown. Each cell has an e.m.f. of 1.5 V and an internal resistance of 0.15 $\Omega$. The ammeter is ideal and the resistance of the lamp stays constant.',
    [P(2, 2, r'求電池組的總電動勢和總內阻。', r'Find the total e.m.f. and the total internal resistance of the battery.',
       r'$\varepsilon=4\times1.5=6.0$ V \quad 1A\\$r=4\times0.15=%s\ \Omega$ \quad 1A' % sf(n * r1),
       r'$\varepsilon=4\times1.5=6.0$ V \quad 1A\\$r=4\times0.15=%s\ \Omega$ \quad 1A' % sf(n * r1), '1A+1A'),
     P(2, 2, r'求安培計的讀數。', r'Find the reading of the ammeter.',
       r'$I=\dfrac{6.0}{5.4+0.60}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I),
       r'$I=\dfrac{6.0}{5.4+0.60}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), '1M+1A'),
     P(2, 2, r'求電池組的端電壓。', r'Find the terminal voltage of the battery.',
       r'$V=\varepsilon-Ir=6.0-(%s)(0.60)$ \quad 1M\\$=%s$ V \quad 1A' % (sf(I), sf(V)),
       r'$V=\varepsilon-Ir=6.0-(%s)(0.60)$ \quad 1M\\$=%s$ V \quad 1A' % (sf(I), sf(V)), '1M+1A')],
    fig=cells_series(4, load=('L', ''), am=True)))

# SQ-E4 易（圖）：兩個電池並聯
e1, r1, R = 2.0, 0.80, 3.6
I = e1 / (R + r1 / 2)
Q.append(sq(E, 1,
    r'兩個相同的電池並聯後接到一個 3.6 $\Omega$ 電阻器和一個理想的安培計，如圖所示。每個電池的電動勢為 2.0 V，內阻為 0.80 $\Omega$。',
    r'Two identical cells are connected in parallel to a 3.6 $\Omega$ resistor and an ideal ammeter, as shown. Each cell has an e.m.f. of 2.0 V and an internal resistance of 0.80 $\Omega$.',
    [P(2, 2, r'求這組電池的等效電動勢和等效內阻。', r'Find the equivalent e.m.f. and the equivalent internal resistance of the combination.',
       r'$\varepsilon=2.0$ V \quad 1A\\$r=\dfrac{0.80}{2}=%s\ \Omega$ \quad 1A' % sf(r1 / 2),
       r'$\varepsilon=2.0$ V \quad 1A\\$r=\dfrac{0.80}{2}=%s\ \Omega$ \quad 1A' % sf(r1 / 2), '1A+1A'),
     P(2, 2, r'求安培計的讀數。', r'Find the reading of the ammeter.',
       r'$I=\dfrac{2.0}{3.6+0.40}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I),
       r'$I=\dfrac{2.0}{3.6+0.40}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), '1M+1A'),
     P(1, 1, r'通過每個電池的電流是多少？', r'What is the current through each cell?',
       r'$\dfrac{%s}{2}=%s$ A \quad 1A' % (sf(I), sf(I / 2)), r'$\dfrac{%s}{2}=%s$ A \quad 1A' % (sf(I), sf(I / 2)), '1A'),
     P(1, 2, r'與只用一個電池比較，寫出把兩個電池並聯的一個好處。', r'State one advantage of connecting the two cells in parallel compared with using only one cell.',
       r'等效內阻較小，電流較大／內阻上浪費的能量較少；或每個電池只供應一半電流，可以用得較久（任何一項） \quad 1',
       r'Smaller equivalent internal resistance, so a larger current / less energy wasted in the internal resistance; or each cell supplies only half the current, so the cells last longer (any one) \quad 1', '1')],
    fig=cells_parallel(2, load=('R', r'3.6 $\Omega$'), am=True, gap=1.3)))

# SQ-E5 易：手機電池
eps, r, I = 3.8, 0.12, 1.5
Q.append(sq(E, 1,
    r'一部手機的鋰電池電動勢為 3.8 V，內阻為 0.12 $\Omega$。播放影片時，手機從電池取用 1.5 A 的電流。',
    r'The lithium battery of a mobile phone has an e.m.f. of 3.8 V and an internal resistance of 0.12 $\Omega$. When a video is played, the phone draws a current of 1.5 A from the battery.',
    [P(2, 2, r'求電池內阻兩端的電壓。', r'Find the voltage across the internal resistance of the battery.',
       r'$Ir=(1.5)(0.12)$ \quad 1M\\$=%s$ V \quad 1A' % sf(I * r), r'$Ir=(1.5)(0.12)$ \quad 1M\\$=%s$ V \quad 1A' % sf(I * r), '1M+1A'),
     P(1, 1, r'求電池的端電壓。', r'Find the terminal voltage of the battery.',
       r'$V=3.8-%s=%s$ V \quad 1A' % (sf(I * r), sf(eps - I * r, 3)), r'$V=3.8-%s=%s$ V \quad 1A' % (sf(I * r), sf(eps - I * r, 3)), '1A'),
     P(2, 2, r'每 1 C 電荷通過電路時，電池內有多少化學能轉換成電能？其中有多少電能傳到手機的電路？', r'For each coulomb of charge passing round the circuit, how much chemical energy is converted into electrical energy in the battery? How much of this electrical energy is delivered to the circuits of the phone?',
       r'轉換的化學能 $=3.8$ J \quad 1A\\傳到手機的電能 $=%s$ J \quad 1A' % sf(eps - I * r, 3),
       r'Chemical energy converted $=3.8$ J \quad 1A\\Electrical energy delivered to the phone $=%s$ J \quad 1A' % sf(eps - I * r, 3), '1A+1A')]))

# SQ-E6 易（圖）：無線電鑽
eps, r, IL, IM = 18, 0.12, 0.50, 15
V1 = eps - IL * r
V2 = eps - (IL + IM) * r
Q.append(sq(E, 1,
    r'一部無線電鑽由一個電動勢為 18 V、內阻為 0.12 $\Omega$ 的電池組供電。電鑽上的照明燈 L 和電動機 M 並聯接到電池組，電動機由開關 S 控制，如圖所示。照明燈的電流是 0.50 A；鑽孔時，電動機另外取用 15 A 的電流。假設照明燈的電阻保持不變。',
    r'A cordless drill is powered by a battery of e.m.f. 18 V and internal resistance 0.12 $\Omega$. The work light L and the motor M of the drill are connected in parallel to the battery, and the motor is controlled by switch S, as shown. The current in the light is 0.50 A; when drilling, the motor draws an extra 15 A. Assume that the resistance of the light stays constant.',
    [P(2, 2, r'只有照明燈亮著時，求電池組的端電壓。', r'Find the terminal voltage of the battery when only the light is on.',
       r'$V=18-(0.50)(0.12)$ \quad 1M\\$=%s$ V \quad 1A' % sf(V1, 3), r'$V=18-(0.50)(0.12)$ \quad 1M\\$=%s$ V \quad 1A' % sf(V1, 3), '1M+1A'),
     P(2, 2, r'鑽孔時，求電池組的端電壓。（忽略照明燈電流的微小改變。）', r'Find the terminal voltage of the battery when drilling. (Ignore the small change in the current of the light.)',
       r'$I=15+0.50=15.5$ A \quad 1M\\$V=18-(15.5)(0.12)=%s$ V \quad 1A' % sf(V2, 3),
       r'$I=15+0.50=15.5$ A \quad 1M\\$V=18-(15.5)(0.12)=%s$ V \quad 1A' % sf(V2, 3), '1M+1A'),
     P(2, 3, r'解釋為何鑽孔時照明燈會變暗。', r'Explain why the light becomes dimmer when drilling.',
       r'電動機取用很大的電流，內阻兩端的電壓 $Ir$ 大增，端電壓下降 \quad 1\\照明燈兩端的電壓（等於端電壓）減小，燈的功率減小 \quad 1',
       r'The motor draws a large current, so the voltage $Ir$ across the internal resistance increases greatly and the terminal voltage falls \quad 1\\The voltage across the light (equal to the terminal voltage) decreases, so its power decreases \quad 1', '1+1')],
    fig=ploop([('L', 'L'), ('M', '')], am=False, sws=[None, 'S'], eps='18 V', r=r'0.12 $\Omega$', gap=2.0)))

# SQ-E7 中（圖）：兩個外電阻求 ε、r
R1, V1, R2, V2 = 2.0, 1.20, 6.0, 1.35
I1, I2 = V1 / R1, V2 / R2
r = (V2 - V1) / (I1 - I2)
eps = V1 + I1 * r
assert abs(r - 0.40) < 1e-9 and abs(eps - 1.44) < 1e-9
Q.append(sq(E, 2,
    r'一個電池接到電阻器 $R$，理想的伏特計接在電池兩端，如圖所示。$R=2.0\ \Omega$ 時，伏特計的讀數是 1.20 V；把 $R$ 換成 6.0 $\Omega$ 後，讀數是 1.35 V。',
    r'A cell is connected to a resistor $R$ and an ideal voltmeter is connected across the cell, as shown. With $R=2.0\ \Omega$ the voltmeter reads 1.20 V; when $R$ is replaced by a 6.0 $\Omega$ resistor, the reading is 1.35 V.',
    [P(2, 2, r'求兩種情況下通過電池的電流。', r'Find the current through the cell in each case.',
       r'$I_1=\dfrac{1.20}{2.0}=%s$ A \quad 1A\\$I_2=\dfrac{1.35}{6.0}=%s$ A \quad 1A' % (sf(I1), sf(I2, 3)),
       r'$I_1=\dfrac{1.20}{2.0}=%s$ A \quad 1A\\$I_2=\dfrac{1.35}{6.0}=%s$ A \quad 1A' % (sf(I1), sf(I2, 3)), '1A+1A'),
     P(3, 4, r'求電池的電動勢 $\varepsilon$ 和內阻 $r$。', r'Find the e.m.f. $\varepsilon$ and the internal resistance $r$ of the cell.',
       r'$\varepsilon=1.20+%sr=1.35+%sr$ \quad 1M\\$r=\dfrac{0.15}{%s}=%s\ \Omega$ \quad 1A\\$\varepsilon=1.20+(%s)(%s)=%s$ V \quad 1A' % (sf(I1), sf(I2, 3), sf(I1 - I2, 3), sf(r), sf(I1), sf(r), sf(eps, 3)),
       r'$\varepsilon=1.20+%sr=1.35+%sr$ \quad 1M\\$r=\dfrac{0.15}{%s}=%s\ \Omega$ \quad 1A\\$\varepsilon=1.20+(%s)(%s)=%s$ V \quad 1A' % (sf(I1), sf(I2, 3), sf(I1 - I2, 3), sf(r), sf(I1), sf(r), sf(eps, 3)), '1M+1A+1A'),
     P(2, 2, r'若把 $R$ 換成一條電阻可略去不計的粗導線，預測伏特計的讀數及通過電池的電流。', r'If $R$ is replaced by a thick wire of negligible resistance, predict the voltmeter reading and the current through the cell.',
       r'伏特計讀數 $=0$ \quad 1A\\$I=\dfrac{\varepsilon}{r}=\dfrac{%s}{%s}=%s$ A \quad 1A' % (sf(eps, 3), sf(r), sf(eps / r)),
       r'Voltmeter reading $=0$ \quad 1A\\$I=\dfrac{\varepsilon}{r}=\dfrac{%s}{%s}=%s$ A \quad 1A' % (sf(eps, 3), sf(r), sf(eps / r)), '1A+1A')],
    fig=loop(right=('R', '$R$'), vcell=True)))

# SQ-E8 中（表）：不同外電阻的端電壓
eps, r = 1.5, 0.50
Rs = [1.0, 2.0, 4.0, 8.0]
Vs = [eps * R / (R + r) for R in Rs]
Vt = [sf(v, 3) for v in Vs]
assert Vt == ['1.00', '1.20', '1.33', '1.41']
I1, I2 = 1.00 / 1.0, 1.20 / 2.0
rr = (1.20 - 1.00) / (I1 - I2)
ee = 1.00 + I1 * rr
Q.append(sq(E, 2,
    r'一名學生把一個乾電池先後接到不同的電阻器 $R$，每次用理想的伏特計量度電池的端電壓 $V$，結果如下表所示。',
    r'A student connects a dry cell to different resistors $R$ in turn and each time measures the terminal voltage $V$ of the cell with an ideal voltmeter. The results are shown in the table.',
    [P(2, 2, r'求 $R=1.0\ \Omega$ 和 $R=8.0\ \Omega$ 時通過電池的電流。', r'Find the current through the cell when $R=1.0\ \Omega$ and when $R=8.0\ \Omega$.',
       r'$I=\dfrac{1.00}{1.0}=%s$ A \quad 1A\\$I=\dfrac{1.41}{8.0}=%s$ A \quad 1A' % (sf(1.00, 3), sf(1.41 / 8.0, 3)),
       r'$I=\dfrac{1.00}{1.0}=%s$ A \quad 1A\\$I=\dfrac{1.41}{8.0}=%s$ A \quad 1A' % (sf(1.00, 3), sf(1.41 / 8.0, 3)), '1A+1A'),
     P(3, 4, r'利用 $R=1.0\ \Omega$ 和 $R=2.0\ \Omega$ 的數據，求電池的電動勢和內阻。', r'Using the data for $R=1.0\ \Omega$ and $R=2.0\ \Omega$, find the e.m.f. and the internal resistance of the cell.',
       r'$I_1=1.00$ A，$I_2=0.600$ A；$\varepsilon=1.00+1.00r=1.20+0.600r$ \quad 1M\\$r=%s\ \Omega$ \quad 1A\\$\varepsilon=%s$ V \quad 1A' % (sf(rr), sf(ee)),
       r'$I_1=1.00$ A, $I_2=0.600$ A; $\varepsilon=1.00+1.00r=1.20+0.600r$ \quad 1M\\$r=%s\ \Omega$ \quad 1A\\$\varepsilon=%s$ V \quad 1A' % (sf(rr), sf(ee)), '1M+1A+1A'),
     P(2, 3, r'解釋為何 $R$ 增大時 $V$ 增加。若 $R$ 非常大，$V$ 會趨向甚麼數值？', r'Explain why $V$ increases as $R$ increases. What value does $V$ approach when $R$ is very large?',
       r'$R$ 增大，電流減少，內阻兩端的電壓 $Ir$ 減少，所以 $V=\varepsilon-Ir$ 增加 \quad 1\\趨向電動勢 %s V \quad 1A' % sf(ee),
       r'As $R$ increases the current decreases, so the voltage $Ir$ across the internal resistance decreases and $V=\varepsilon-Ir$ increases \quad 1\\It approaches the e.m.f., %s V \quad 1A' % sf(ee), '1+1A')],
    fig=table([(r'$R$ / $\Omega$', ['1.0', '2.0', '4.0', '8.0']), (r'$V$ / V', Vt)])))

# SQ-E9 中（圖）：反接了一個電池
n, e1, r1, RL = 4, 1.5, 0.20, 4.2
eps = 2 * e1
I = eps / (RL + n * r1)
I0 = n * e1 / (RL + n * r1)
Q.append(sq(E, 2,
    r'一名學生把四個相同的電池放入一部玩具的電池盒，但其中一個放反了，如圖所示。每個電池的電動勢為 1.5 V，內阻為 0.20 $\Omega$。玩具可視為一個 4.2 $\Omega$ 的電阻器。',
    r'A student puts four identical cells into the battery holder of a toy, but one of them is put in the wrong way round, as shown. Each cell has an e.m.f. of 1.5 V and an internal resistance of 0.20 $\Omega$. The toy can be treated as a 4.2 $\Omega$ resistor.',
    [P(2, 3, r'求電池盒的總電動勢和總內阻。', r'Find the total e.m.f. and the total internal resistance in the battery holder.',
       r'$\varepsilon=3\times1.5-1.5=3.0$ V \quad 1A\\$r=4\times0.20=%s\ \Omega$（反接的電池仍有內阻） \quad 1A' % sf(n * r1),
       r'$\varepsilon=3\times1.5-1.5=3.0$ V \quad 1A\\$r=4\times0.20=%s\ \Omega$ (the reversed cell still has internal resistance) \quad 1A' % sf(n * r1), '1A+1A'),
     P(2, 2, r'求通過玩具的電流。', r'Find the current through the toy.',
       r'$I=\dfrac{3.0}{4.2+0.80}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), r'$I=\dfrac{3.0}{4.2+0.80}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), '1M+1A'),
     P(2, 2, r'若把那個電池正確放好，電流變為多少？是現時電流的多少倍？', r'If that cell is put in correctly, what will the current be? How many times the present current is it?',
       r'$I=\dfrac{6.0}{5.0}=%s$ A \quad 1A\\是現時的 %s 倍 \quad 1A' % (sf(I0), sf(I0 / I)),
       r'$I=\dfrac{6.0}{5.0}=%s$ A \quad 1A\\It is %s times the present current \quad 1A' % (sf(I0), sf(I0 / I)), '1A+1A')],
    fig=cells_series(4, rev=(1,), load=('R', r'4.2 $\Omega$'))))

# SQ-E10 中（表）：新舊電池
eps, rn, ro, R = 9.0, 1.0, 6.0, 17
In, Io = eps / (R + rn), eps / (R + ro)
Q.append(sq(E, 2,
    r'一部收音機可視為一個 17 $\Omega$ 的電阻器。下表列出同一型號的新電池和舊電池的數據。',
    r'A radio can be treated as a 17 $\Omega$ resistor. The table gives data for a new battery and an old battery of the same type.',
    [P(2, 2, r'收音機接到新電池時，求電流和端電壓。', r'Find the current and the terminal voltage when the radio is connected to the new battery.',
       r'$I=\dfrac{9.0}{17+1.0}=%s$ A \quad 1A\\$V=IR=%s$ V \quad 1A' % (sf(In), sf(In * R)),
       r'$I=\dfrac{9.0}{17+1.0}=%s$ A \quad 1A\\$V=IR=%s$ V \quad 1A' % (sf(In), sf(In * R)), '1A+1A'),
     P(2, 2, r'收音機接到舊電池時，求電流和端電壓。', r'Find the current and the terminal voltage when the radio is connected to the old battery.',
       r'$I=\dfrac{9.0}{17+6.0}=%s$ A \quad 1A\\$V=IR=%s$ V \quad 1A' % (sf(Io, 3), sf(Io * R, 3)),
       r'$I=\dfrac{9.0}{17+6.0}=%s$ A \quad 1A\\$V=IR=%s$ V \quad 1A' % (sf(Io, 3), sf(Io * R, 3)), '1A+1A'),
     P(2, 3, r'一名學生只把一個理想的伏特計接在舊電池兩端，讀數約為 9.0 V，於是認為舊電池「仍然像新的一樣」。解釋為何這個結論不正確。', r'A student connects only an ideal voltmeter across the old battery. The reading is about 9.0 V, so the student concludes that the old battery is "still as good as new". Explain why this conclusion is incorrect.',
       r'理想伏特計不取電流，$Ir=0$，讀數只顯示電動勢，不能反映內阻 \quad 1\\接上收音機後，舊電池內阻大，端電壓只有約 %s V，比新電池低 \quad 1' % sf(Io * R, 2),
       r'An ideal voltmeter draws no current, so $Ir=0$ and the reading only shows the e.m.f.; it tells nothing about the internal resistance \quad 1\\With the radio connected, the large internal resistance of the old battery makes the terminal voltage only about %s V, lower than with the new battery \quad 1' % sf(Io * R, 2), '1+1')],
    fig_zh=table([('', ['新電池', '舊電池']), ('電動勢', ['9.0 V', '9.0 V']), ('內阻', [r'1.0 $\Omega$', r'6.0 $\Omega$'])], hw=1.6, cw=1.6),
    fig_en=table([('', ['new', 'old']), ('e.m.f.', ['9.0 V', '9.0 V']), (r'internal resistance', [r'1.0 $\Omega$', r'6.0 $\Omega$'])], hw=3.0, cw=1.5)))

# SQ-E11 中（圖）：串並聯網絡
eps, r, R1, R2, R3 = 6.0, 1.0, 3.0, 6.0, 3.0
Rp = R2 * R3 / (R2 + R3)
Rext = R1 + Rp
I = eps / (Rext + r)
V = eps - I * r
I2 = I * Rp / R2
fig_net = (PIC + cellv(0, 0, 3.2, '6.0 V', r'1.0 $\Omega$', side='right')
           + r'\draw (0,3.2) -- (0.6,3.2) to[rmeter,t=A] (2.2,3.2) to[R,l={3.0 $\Omega$}] (4.2,3.2) -- (4.8,3.2);'
           + r'\draw (4.8,3.2) to[R,l_={6.0 $\Omega$}] (4.8,0);'
           + r'\draw (4.8,3.2) -- (6.6,3.2) to[R,l={3.0 $\Omega$}] (6.6,0) -- (0,0);'
           + dot((4.8, 3.2), (4.8, 0))
           + r'\draw (0,3.2) -- (-1.5,3.2) to[rmeter,t=V] (-1.5,0) -- (0,0);' + dot((0, 3.2), (0, 0)) + END)
Q.append(sq(E, 2,
    r'在圖示的電路中，一個電動勢為 6.0 V、內阻為 1.0 $\Omega$ 的電池組接到三個電阻器。電表都是理想的。',
    r'In the circuit shown, a battery of e.m.f. 6.0 V and internal resistance 1.0 $\Omega$ is connected to three resistors. The meters are ideal.',
    [P(1, 2, r'求外電路的總電阻。', r'Find the total resistance of the external circuit.',
       r'$3.0+\dfrac{(6.0)(3.0)}{6.0+3.0}=%s\ \Omega$ \quad 1A' % sf(Rext), r'$3.0+\dfrac{(6.0)(3.0)}{6.0+3.0}=%s\ \Omega$ \quad 1A' % sf(Rext), '1A'),
     P(2, 2, r'求安培計的讀數。', r'Find the reading of the ammeter.',
       r'$I=\dfrac{6.0}{5.0+1.0}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), r'$I=\dfrac{6.0}{5.0+1.0}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), '1M+1A'),
     P(1, 1, r'求伏特計的讀數。', r'Find the reading of the voltmeter.',
       r'$V=6.0-(%s)(1.0)=%s$ V \quad 1A' % (sf(I), sf(V)), r'$V=6.0-(%s)(1.0)=%s$ V \quad 1A' % (sf(I), sf(V)), '1A'),
     P(2, 2, r'求通過 6.0 $\Omega$ 電阻器的電流。', r'Find the current through the 6.0 $\Omega$ resistor.',
       r'並聯部分兩端的電壓 $=(%s)(2.0)=2.0$ V \quad 1M\\$I=\dfrac{2.0}{6.0}=%s$ A \quad 1A' % (sf(I), sf(I2, 3)),
       r'Voltage across the parallel part $=(%s)(2.0)=2.0$ V \quad 1M\\$I=\dfrac{2.0}{6.0}=%s$ A \quad 1A' % (sf(I), sf(I2, 3)), '1M+1A')],
    fig=fig_net))

# SQ-E12 中（圖）：逐一閉合開關
eps, r, RL = 4.5, 1.5, 9.0
I1 = eps / (RL + r)
V1 = I1 * RL
I3 = eps / (RL / 3 + r)
V3 = I3 * RL / 3
Q.append(sq(E, 2,
    r'在圖示的電路中，三個相同的燈泡 L$_1$、L$_2$ 和 L$_3$（每個電阻為 9.0 $\Omega$）經開關 S$_1$、S$_2$ 和 S$_3$ 並聯接到一個電動勢為 4.5 V、內阻為 1.5 $\Omega$ 的電池組。電表都是理想的。假設燈泡的電阻保持不變。',
    r'In the circuit shown, three identical lamps L$_1$, L$_2$ and L$_3$ (each of resistance 9.0 $\Omega$) are connected in parallel through switches S$_1$, S$_2$ and S$_3$ to a battery of e.m.f. 4.5 V and internal resistance 1.5 $\Omega$. The meters are ideal. Assume that the resistances of the lamps stay constant.',
    [P(2, 3, r'只閉合 S$_1$ 時，求安培計和伏特計的讀數。', r'With only S$_1$ closed, find the readings of the ammeter and the voltmeter.',
       r'$I=\dfrac{4.5}{9.0+1.5}=%s$ A \quad 1A\\$V=IR=%s$ V \quad 1A' % (sf(I1, 3), sf(V1, 3)),
       r'$I=\dfrac{4.5}{9.0+1.5}=%s$ A \quad 1A\\$V=IR=%s$ V \quad 1A' % (sf(I1, 3), sf(V1, 3)), '1A+1A'),
     P(2, 3, r'三個開關都閉合時，求安培計和伏特計的讀數。', r'With all three switches closed, find the readings of the ammeter and the voltmeter.',
       r'外電阻 $=\dfrac{9.0}{3}=3.0\ \Omega$；$I=\dfrac{4.5}{3.0+1.5}=%s$ A \quad 1A\\$V=(%s)(3.0)=%s$ V \quad 1A' % (sf(I3), sf(I3), sf(V3)),
       r'External resistance $=\dfrac{9.0}{3}=3.0\ \Omega$; $I=\dfrac{4.5}{3.0+1.5}=%s$ A \quad 1A\\$V=(%s)(3.0)=%s$ V \quad 1A' % (sf(I3), sf(I3), sf(V3)), '1A+1A'),
     P(2, 3, r'解釋為何閉合愈多開關，L$_1$ 便愈暗。', r'Explain why L$_1$ becomes dimmer as more switches are closed.',
       r'外電阻減小，總電流增加，內阻兩端的電壓 $Ir$ 增加，端電壓下降 \quad 1\\L$_1$ 兩端的電壓（等於端電壓）減小，功率 $\dfrac{V^2}{R}$ 減小 \quad 1',
       r'The external resistance decreases, so the total current increases and the voltage $Ir$ across the internal resistance increases; the terminal voltage falls \quad 1\\The voltage across L$_1$ (equal to the terminal voltage) decreases, so its power $\dfrac{V^2}{R}$ decreases \quad 1', '1+1')],
    fig=ploop([('L', r'L$_1$'), ('L', r'L$_2$'), ('L', r'L$_3$')], sws=[r'S$_1$', r'S$_2$', r'S$_3$'], vcell=True,
              eps='4.5 V', r=r'1.5 $\Omega$')))

# SQ-E13 中：學生的說法
eps, r, R = 9.0, 2.0, 10
V = eps * R / (R + r)
Q.append(sq(E, 2,
    r'一名學生說：「一個 9.0 V 的電池組接上任何電器，電器兩端的電壓都一定是 9.0 V。」該電池組的電動勢為 9.0 V，內阻為 2.0 $\Omega$。',
    r'A student says, "A 9.0 V battery always gives 9.0 V across any appliance connected to it." The battery has an e.m.f. of 9.0 V and an internal resistance of 2.0 $\Omega$.',
    [P(2, 3, r'解釋為何這個說法不正確。', r'Explain why this statement is incorrect.',
       r'電池組有內阻，有電流時內阻兩端有電壓 $Ir$ \quad 1\\電器兩端的電壓（端電壓）$=\varepsilon-Ir$，小於 9.0 V，而且會隨電流改變 \quad 1',
       r'The battery has internal resistance; when there is a current there is a voltage $Ir$ across it \quad 1\\The voltage across the appliance (terminal voltage) $=\varepsilon-Ir$, which is less than 9.0 V and changes with the current \quad 1', '1+1'),
     P(2, 2, r'求一個 10 $\Omega$ 電器接到這個電池組時，電器兩端的電壓。', r'Find the voltage across a 10 $\Omega$ appliance connected to this battery.',
       r'$I=\dfrac{9.0}{10+2.0}=%s$ A \quad 1M\\$V=IR=%s$ V \quad 1A' % (sf(eps / (R + r)), sf(V)),
       r'$I=\dfrac{9.0}{10+2.0}=%s$ A \quad 1M\\$V=IR=%s$ V \quad 1A' % (sf(eps / (R + r)), sf(V)), '1M+1A'),
     P(1, 2, r'在甚麼情況下，學生的說法大致正確？', r'Under what condition is the student’s statement approximately true?',
       r'電器的電阻遠大於內阻（電流很小，$Ir$ 可略） \quad 1',
       r'When the resistance of the appliance is much larger than the internal resistance (the current is small and $Ir$ is negligible) \quad 1', '1')]))

# SQ-E14 中（圖）：兩個不同的電池串聯
eX, rX, eY, rY, R = 2.0, 0.50, 1.2, 0.30, 3.2
I = (eX + eY) / (R + rX + rY)
Ir = (eX - eY) / (R + rX + rY)
Q.append(sq(E, 2,
    r'電池 X（電動勢 2.0 V，內阻 0.50 $\Omega$）和電池 Y（電動勢 1.2 V，內阻 0.30 $\Omega$）串聯後接到一個 3.2 $\Omega$ 電阻器，如圖所示。',
    r'Cell X (e.m.f. 2.0 V, internal resistance 0.50 $\Omega$) and cell Y (e.m.f. 1.2 V, internal resistance 0.30 $\Omega$) are connected in series to a 3.2 $\Omega$ resistor, as shown.',
    [P(2, 2, r'求電路中的電流。', r'Find the current in the circuit.',
       r'$I=\dfrac{2.0+1.2}{3.2+0.50+0.30}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), r'$I=\dfrac{2.0+1.2}{3.2+0.50+0.30}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), '1M+1A'),
     P(2, 2, r'求 X 和 Y 各自的端電壓。', r'Find the terminal voltage of each of X and Y.',
       r'$V_X=2.0-(%s)(0.50)=%s$ V \quad 1A\\$V_Y=1.2-(%s)(0.30)=%s$ V \quad 1A' % (sf(I), sf(eX - I * rX), sf(I), sf(eY - I * rY)),
       r'$V_X=2.0-(%s)(0.50)=%s$ V \quad 1A\\$V_Y=1.2-(%s)(0.30)=%s$ V \quad 1A' % (sf(I), sf(eX - I * rX), sf(I), sf(eY - I * rY)), '1A+1A'),
     P(2, 2, r'若把 Y 反接，電路中的電流變為多少？', r'If Y is reversed, what will the current in the circuit become?',
       r'$\varepsilon=2.0-1.2=0.8$ V，總電阻不變 \quad 1M\\$I=\dfrac{0.8}{4.0}=%s$ A \quad 1A' % sf(Ir),
       r'$\varepsilon=2.0-1.2=0.8$ V and the total resistance is unchanged \quad 1M\\$I=\dfrac{0.8}{4.0}=%s$ A \quad 1A' % sf(Ir), '1M+1A')],
    fig=cells_series(2, load=('R', r'3.2 $\Omega$'), labs=['X', 'Y'], seg=1.8)))

# SQ-E15 中：電荷與能量
eps, r, R, t = 12, 0.50, 5.5, 30
I = eps / (R + r)
Qc = I * t
Q.append(sq(E, 2,
    r'一個電動勢為 12 V、內阻為 0.50 $\Omega$ 的電池組接到一個 5.5 $\Omega$ 電阻器，維持 30 s。',
    r'A battery of e.m.f. 12 V and internal resistance 0.50 $\Omega$ is connected to a 5.5 $\Omega$ resistor for 30 s.',
    [P(1, 2, r'求在這段時間內通過電路的電荷。', r'Find the charge passing round the circuit during this time.',
       r'$I=\dfrac{12}{6.0}=2.0$ A，$Q=It=%s$ C \quad 1A' % sf(Qc), r'$I=\dfrac{12}{6.0}=2.0$ A, $Q=It=%s$ C \quad 1A' % sf(Qc), '1A'),
     P(3, 4, r'求 (i) 電池組內轉換成電能的化學能；(ii) 電阻器內轉換成內能的電能；(iii) 內阻產生的熱。', r'Find (i) the chemical energy converted into electrical energy in the battery; (ii) the electrical energy converted into internal energy in the resistor; (iii) the heat produced in the internal resistance.',
       r'(i) $Q\varepsilon=(60)(12)=%s$ J \quad 1A\\(ii) 端電壓 $=11$ V，$QV=(60)(11)=%s$ J \quad 1A\\(iii) $Q(Ir)=(60)(1.0)=%s$ J \quad 1A' % (sf(Qc * eps), sf(Qc * I * R), sf(Qc * I * r)),
       r'(i) $Q\varepsilon=(60)(12)=%s$ J \quad 1A\\(ii) Terminal voltage $=11$ V, $QV=(60)(11)=%s$ J \quad 1A\\(iii) $Q(Ir)=(60)(1.0)=%s$ J \quad 1A' % (sf(Qc * eps), sf(Qc * I * R), sf(Qc * I * r)), '1A+1A+1A'),
     P(1, 1, r'說明 (b) 的結果怎樣符合能量守恆。', r'State how the results in (b) agree with the conservation of energy.',
       r'$%s=%s+%s$：電池組轉換的能量等於外電阻和內阻所得能量之和 \quad 1' % (sf(Qc * eps), sf(Qc * I * R), sf(Qc * I * r)),
       r'$%s=%s+%s$: the energy converted by the battery equals the sum of the energies in the external and internal resistances \quad 1' % (sf(Qc * eps), sf(Qc * I * R), sf(Qc * I * r)), '1')]))
assert abs(I - 2.0) < 1e-9

# SQ-E16 難：需要多少個電池
e1, r1, R, Vneed = 1.5, 0.40, 10, 5.0
V3 = 3 * e1 * R / (R + 3 * r1)
V4 = 4 * e1 * R / (R + 4 * r1)
assert V3 < Vneed < V4
Q.append(sq(E, 3,
    r'一個電子裝置可視為一個 10 $\Omega$ 的電阻器，它兩端的電壓最少要有 5.0 V 才能正常運作。現用若干個相同的電池串聯為它供電，每個電池的電動勢為 1.5 V，內阻為 0.40 $\Omega$。',
    r'An electronic device can be treated as a 10 $\Omega$ resistor. It works properly only if the voltage across it is at least 5.0 V. It is powered by a number of identical cells in series, each of e.m.f. 1.5 V and internal resistance 0.40 $\Omega$.',
    [P(2, 3, r'用三個電池時，求裝置兩端的電壓。', r'Find the voltage across the device when three cells are used.',
       r'$I=\dfrac{4.5}{10+1.2}=%s$ A \quad 1M\\$V=IR=%s$ V \quad 1A' % (sf(4.5 / 11.2, 3), sf(V3, 3)),
       r'$I=\dfrac{4.5}{10+1.2}=%s$ A \quad 1M\\$V=IR=%s$ V \quad 1A' % (sf(4.5 / 11.2, 3), sf(V3, 3)), '1M+1A'),
     P(2, 3, r'用四個電池時，求裝置兩端的電壓。', r'Find the voltage across the device when four cells are used.',
       r'$I=\dfrac{6.0}{10+1.6}=%s$ A \quad 1M\\$V=IR=%s$ V \quad 1A' % (sf(6.0 / 11.6, 3), sf(V4, 3)),
       r'$I=\dfrac{6.0}{10+1.6}=%s$ A \quad 1M\\$V=IR=%s$ V \quad 1A' % (sf(6.0 / 11.6, 3), sf(V4, 3)), '1M+1A'),
     P(2, 3, r'最少需要多少個電池？解釋為何四個電池的總電動勢是 6.0 V，裝置兩端的電壓卻小於 6.0 V。', r'What is the minimum number of cells needed? Explain why the voltage across the device is less than 6.0 V although the total e.m.f. of four cells is 6.0 V.',
       r'最少 4 個（3 個時只有 %s V，小於 5.0 V） \quad 1A\\電流通過各電池的內阻，內阻兩端有電壓（共 %s V），所以端電壓小於電動勢 \quad 1' % (sf(V3, 3), sf(6.0 - V4, 2)),
       r'At least 4 cells (3 cells give only %s V, less than 5.0 V) \quad 1A\\The current passes through the internal resistances of the cells, which have a voltage across them (%s V in total), so the terminal voltage is less than the e.m.f. \quad 1' % (sf(V3, 3), sf(6.0 - V4, 2)), '1A+1')]))

# SQ-E17 中（圖）：三個電池並聯推動電動機
e1, r1, R = 1.5, 0.90, 1.2
I3 = e1 / (R + r1 / 3)
I1 = e1 / (R + r1)
Q.append(sq(E, 2,
    r'一部玩具的小型電動機轉動時可視為一個 1.2 $\Omega$ 的電阻器。三個相同的電池並聯後為它供電，如圖所示。每個電池的電動勢為 1.5 V，內阻為 0.90 $\Omega$。安培計是理想的。',
    r'When the small motor of a toy is turning, it can be treated as a 1.2 $\Omega$ resistor. Three identical cells connected in parallel supply it, as shown. Each cell has an e.m.f. of 1.5 V and an internal resistance of 0.90 $\Omega$. The ammeter is ideal.',
    [P(1, 1, r'求這組電池的等效內阻。', r'Find the equivalent internal resistance of the combination.',
       r'$r=\dfrac{0.90}{3}=%s\ \Omega$ \quad 1A' % sf(r1 / 3), r'$r=\dfrac{0.90}{3}=%s\ \Omega$ \quad 1A' % sf(r1 / 3), '1A'),
     P(2, 2, r'求安培計的讀數。', r'Find the reading of the ammeter.',
       r'$I=\dfrac{1.5}{1.2+0.30}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I3), r'$I=\dfrac{1.5}{1.2+0.30}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I3), '1M+1A'),
     P(1, 1, r'求通過每個電池的電流。', r'Find the current through each cell.',
       r'$\dfrac{%s}{3}=%s$ A \quad 1A' % (sf(I3), sf(I3 / 3, 3)), r'$\dfrac{%s}{3}=%s$ A \quad 1A' % (sf(I3), sf(I3 / 3, 3)), '1A'),
     P(2, 3, r'若只用一個電池，電動機的電流變為多少？由此說明把電池並聯的好處。', r'If only one cell is used, what will the current in the motor be? Hence state an advantage of connecting the cells in parallel.',
       r'$I=\dfrac{1.5}{1.2+0.90}=%s$ A \quad 1A\\並聯可減小等效內阻，令電動機的電流（及轉速）較大 \quad 1' % sf(I1, 3),
       r'$I=\dfrac{1.5}{1.2+0.90}=%s$ A \quad 1A\\Connecting in parallel reduces the equivalent internal resistance, so the motor gets a larger current (and turns faster) \quad 1' % sf(I1, 3), '1A+1')],
    fig=cells_parallel(3, load=('M', ''), am=True)))

# SQ-E18 難（圖）：由兩個開關的讀數求 ε、r
Ra, Rb, Ia, Ib = 4.0, 9.0, 1.2, 0.60
r = (Ib * Rb - Ia * Ra) / (Ia - Ib)
eps = Ia * (Ra + r)
Rp = Ra * Rb / (Ra + Rb)
Ip = eps / (Rp + r)
Vp = Ip * Rp
assert abs(r - 1.0) < 1e-9 and abs(eps - 6.0) < 1e-9
Q.append(sq(E, 3,
    r'在圖示的電路中，一個電動勢 $\varepsilon$ 和內阻 $r$ 都未知的電池組經開關 S$_1$ 和 S$_2$ 接到一個 4.0 $\Omega$ 電阻器和一個 9.0 $\Omega$ 電阻器。安培計是理想的。只閉合 S$_1$ 時，安培計的讀數是 1.2 A；只閉合 S$_2$ 時，讀數是 0.60 A。',
    r'In the circuit shown, a battery of unknown e.m.f. $\varepsilon$ and internal resistance $r$ is connected through switches S$_1$ and S$_2$ to a 4.0 $\Omega$ resistor and a 9.0 $\Omega$ resistor. The ammeter is ideal. With only S$_1$ closed, the ammeter reads 1.2 A; with only S$_2$ closed, it reads 0.60 A.',
    [P(2, 3, r'寫出兩條包含 $\varepsilon$ 和 $r$ 的方程。', r'Write down two equations involving $\varepsilon$ and $r$.',
       r'$\varepsilon=1.2(4.0+r)$ \quad 1\\$\varepsilon=0.60(9.0+r)$ \quad 1',
       r'$\varepsilon=1.2(4.0+r)$ \quad 1\\$\varepsilon=0.60(9.0+r)$ \quad 1', '1+1'),
     P(2, 3, r'求 $\varepsilon$ 和 $r$。', r'Find $\varepsilon$ and $r$.',
       r'$4.8+1.2r=5.4+0.60r$，$r=%s\ \Omega$ \quad 1A\\$\varepsilon=%s$ V \quad 1A' % (sf(r), sf(eps)),
       r'$4.8+1.2r=5.4+0.60r$, $r=%s\ \Omega$ \quad 1A\\$\varepsilon=%s$ V \quad 1A' % (sf(r), sf(eps)), '1A+1A'),
     P(3, 4, r'兩個開關都閉合時，求安培計的讀數和電池組的端電壓。', r'With both switches closed, find the reading of the ammeter and the terminal voltage of the battery.',
       r'外電阻 $=\dfrac{(4.0)(9.0)}{4.0+9.0}=%s\ \Omega$ \quad 1M\\$I=\dfrac{%s}{%s+%s}=%s$ A \quad 1A\\$V=\varepsilon-Ir=%s$ V \quad 1A' % (sf(Rp, 3), sf(eps), sf(Rp, 3), sf(r), sf(Ip, 3), sf(Vp, 3)),
       r'External resistance $=\dfrac{(4.0)(9.0)}{4.0+9.0}=%s\ \Omega$ \quad 1M\\$I=\dfrac{%s}{%s+%s}=%s$ A \quad 1A\\$V=\varepsilon-Ir=%s$ V \quad 1A' % (sf(Rp, 3), sf(eps), sf(Rp, 3), sf(r), sf(Ip, 3), sf(Vp, 3)), '1M+1A+1A')],
    fig=ploop([('R', r'4.0 $\Omega$'), ('R', r'9.0 $\Omega$')], sws=[r'S$_1$', r'S$_2$'], gap=2.2)))

# SQ-E19 難：串聯還是並聯
e1, r1 = 2.0, 0.80
Ra, Rb = 0.40, 8.0
sa, pa = 2 * e1 / (Ra + 2 * r1), e1 / (Ra + r1 / 2)
sb, pb = 2 * e1 / (Rb + 2 * r1), e1 / (Rb + r1 / 2)
assert pa > sa and sb > pb
Q.append(sq(E, 3,
    r'有兩個相同的電池，每個的電動勢為 2.0 V，內阻為 0.80 $\Omega$。一名學生說：「把兩個電池並聯，一定比串聯得到更大的電流。」',
    r'There are two identical cells, each of e.m.f. 2.0 V and internal resistance 0.80 $\Omega$. A student says, "Connecting the two cells in parallel always gives a larger current than connecting them in series."',
    [P(2, 3, r'把兩個電池分別以串聯和並聯接到一個 0.40 $\Omega$ 電阻器，求每種情況下的電流。', r'The two cells are connected (i) in series and (ii) in parallel to a 0.40 $\Omega$ resistor. Find the current in each case.',
       r'串聯：$I=\dfrac{4.0}{0.40+1.6}=%s$ A \quad 1A\\並聯：$I=\dfrac{2.0}{0.40+0.40}=%s$ A \quad 1A' % (sf(sa), sf(pa)),
       r'Series: $I=\dfrac{4.0}{0.40+1.6}=%s$ A \quad 1A\\Parallel: $I=\dfrac{2.0}{0.40+0.40}=%s$ A \quad 1A' % (sf(sa), sf(pa)), '1A+1A'),
     P(2, 3, r'若把電阻器換成 8.0 $\Omega$，重複 (a) 的計算。', r'Repeat the calculation in (a) with an 8.0 $\Omega$ resistor instead.',
       r'串聯：$I=\dfrac{4.0}{8.0+1.6}=%s$ A \quad 1A\\並聯：$I=\dfrac{2.0}{8.0+0.40}=%s$ A \quad 1A' % (sf(sb, 3), sf(pb, 3)),
       r'Series: $I=\dfrac{4.0}{8.0+1.6}=%s$ A \quad 1A\\Parallel: $I=\dfrac{2.0}{8.0+0.40}=%s$ A \quad 1A' % (sf(sb, 3), sf(pb, 3)), '1A+1A'),
     P(2, 3, r'評論該學生的說法。', r'Comment on the student’s statement.',
       r'說法不正確：只有外電阻比內阻小（如 0.40 $\Omega$）時，並聯的電流才較大 \quad 1\\外電阻較大時（如 8.0 $\Omega$），內阻影響較小，串聯的電動勢較大，電流較大 \quad 1',
       r'The statement is incorrect: parallel gives a larger current only when the external resistance is small compared with the internal resistance (e.g. 0.40 $\Omega$) \quad 1\\With a large external resistance (e.g. 8.0 $\Omega$) the internal resistance matters less, and the larger e.m.f. in series gives a larger current \quad 1', '1+1')]))

# SQ-E20 難（表）：由兩組讀數求 ε、r
I1, V1, I2, V2 = 1.2, 8.4, 3.6, 7.2
r = (V1 - V2) / (I2 - I1)
eps = V1 + I1 * r
I6 = (eps - 6.0) / r
Q.append(sq(E, 3,
    r'一個電池組接到一個變阻器。下表顯示變阻器調至兩個不同的電阻時，電池組輸出的電流 $I$ 和端電壓 $V$。',
    r'A battery is connected to a rheostat. The table shows the current $I$ delivered by the battery and its terminal voltage $V$ for two different settings of the rheostat.',
    [P(3, 4, r'求電池組的內阻和電動勢。', r'Find the internal resistance and the e.m.f. of the battery.',
       r'$\varepsilon=8.4+1.2r=7.2+3.6r$ \quad 1M\\$r=\dfrac{1.2}{2.4}=%s\ \Omega$ \quad 1A\\$\varepsilon=8.4+(1.2)(%s)=%s$ V \quad 1A' % (sf(r), sf(r), sf(eps)),
       r'$\varepsilon=8.4+1.2r=7.2+3.6r$ \quad 1M\\$r=\dfrac{1.2}{2.4}=%s\ \Omega$ \quad 1A\\$\varepsilon=8.4+(1.2)(%s)=%s$ V \quad 1A' % (sf(r), sf(r), sf(eps)), '1M+1A+1A'),
     P(1, 1, r'若電池組被短路，電流是多少？', r'If the battery is short-circuited, what is the current?',
       r'$I=\dfrac{\varepsilon}{r}=\dfrac{%s}{%s}=%s$ A \quad 1A' % (sf(eps), sf(r), sf(eps / r)),
       r'$I=\dfrac{\varepsilon}{r}=\dfrac{%s}{%s}=%s$ A \quad 1A' % (sf(eps), sf(r), sf(eps / r)), '1A'),
     P(2, 3, r'要令端電壓為 6.0 V，變阻器的電阻應調至多少？', r'What should the resistance of the rheostat be so that the terminal voltage is 6.0 V?',
       r'$Ir=%s-6.0$，$I=%s$ A \quad 1M\\$R=\dfrac{6.0}{%s}=%s\ \Omega$ \quad 1A' % (sf(eps), sf(I6), sf(I6), sf(6.0 / I6)),
       r'$Ir=%s-6.0$, $I=%s$ A \quad 1M\\$R=\dfrac{6.0}{%s}=%s\ \Omega$ \quad 1A' % (sf(eps), sf(I6), sf(I6), sf(6.0 / I6)), '1M+1A'),
     P(1, 2, r'解釋為何把電池組短路是危險的。', r'Explain why short-circuiting the battery is dangerous.',
       r'電流很大，內阻產生大量的熱（$I^2r$），電池組會過熱，甚至起火或爆炸 \quad 1',
       r'The current is very large, so a large amount of heat ($I^2r$) is produced in the internal resistance; the battery may overheat, catch fire or explode \quad 1', '1')],
    fig=table([(r'$I$ / A', ['1.2', '3.6']), (r'$V$ / V', ['8.4', '7.2'])], hw=1.6, cw=1.4)))

# =====================================================================
# SQ：電路中的功率（10 題：易 3、中 5、難 2）
# =====================================================================
def pplain(branches, cell_lab, gap=2.2, H=2.6):
    """內阻可略的電池組（上方，橫放）＋下方並聯支路（直立）。"""
    n = len(branches)
    xs = [0.0 + gap * i for i in range(n)]
    W = xs[-1]
    cx = W / 2
    s_ = PIC + r'\draw (0,%.2f) -- (%.3f,%.2f) to[battery1,l={%s}] (%.3f,%.2f) -- (%.3f,%.2f);' % (
        H, cx - 0.6, H, cell_lab, cx + 0.6, H, W, H)
    s_ += r'\draw (0,0) -- (%.3f,0);' % W
    for i, (e, x) in enumerate(zip(branches, xs)):
        s_ += r'\draw (%.3f,%.2f) to[%s] (%.3f,0);' % (x, H, _el(e), x)
    return s_ + END


def net3(eps=EPS, r='$r$', labs=('X', 'Y', 'Z'), am=False):
    """電池（含內阻）＋ X 串聯（Y 並聯 Z）。"""
    s_ = PIC + cellv(0, 0, 3.2, eps, r)
    if am:
        s_ += r'\draw (0,3.2) -- (0.4,3.2) to[rmeter,t=A] (2.0,3.2) to[R,l={%s}] (4.0,3.2) -- (4.4,3.2);' % labs[0]
        x1, x2 = 4.4, 6.6
    else:
        s_ += r'\draw (0,3.2) -- (0.6,3.2) to[R,l={%s}] (2.6,3.2) -- (3.2,3.2);' % labs[0]
        x1, x2 = 3.2, 5.4
    s_ += r'\draw (%.2f,3.2) -- (%.2f,4.0) to[R,l={%s}] (%.2f,4.0) -- (%.2f,3.2);' % (x1, x1, labs[1], x2, x2)
    s_ += r'\draw (%.2f,3.2) -- (%.2f,2.4) to[R,l_={%s}] (%.2f,2.4) -- (%.2f,3.2);' % (x1, x1, labs[2], x2, x2)
    s_ += r'\draw (%.2f,3.2) -- (%.2f,3.2) -- (%.2f,0) -- (0,0);' % (x2, x2 + 0.6, x2 + 0.6) + dot((x1, 3.2), (x2, 3.2))
    return s_ + END


# SQ-P1 易（圖）
eps, r, R = 6.0, 0.50, 2.5
I = eps / (R + r)
Q.append(sq(PW, 1,
    r'圖示一個電動勢為 6.0 V、內阻為 0.50 $\Omega$ 的電池組接到一個 2.5 $\Omega$ 電阻器。',
    r'The figure shows a battery of e.m.f. 6.0 V and internal resistance 0.50 $\Omega$ connected to a 2.5 $\Omega$ resistor.',
    [P(2, 2, r'求電路中的電流。', r'Find the current in the circuit.',
       r'$I=\dfrac{6.0}{2.5+0.50}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), r'$I=\dfrac{6.0}{2.5+0.50}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I), '1M+1A'),
     P(2, 2, r'求電阻器消耗的功率。', r'Find the power dissipated in the resistor.',
       r'$P=I^2R=(%s)^2(2.5)$ \quad 1M\\$=%s$ W \quad 1A' % (sf(I), sf(I ** 2 * R)), r'$P=I^2R=(%s)^2(2.5)$ \quad 1M\\$=%s$ W \quad 1A' % (sf(I), sf(I ** 2 * R)), '1M+1A'),
     P(2, 2, r'求內阻消耗的功率及電池組供應的總功率。', r'Find the power dissipated in the internal resistance and the total power supplied by the battery.',
       r'$I^2r=(%s)^2(0.50)=%s$ W \quad 1A\\總功率 $=\varepsilon I=(6.0)(%s)=%s$ W \quad 1A' % (sf(I), sf(I ** 2 * r), sf(I), sf(eps * I)),
       r'$I^2r=(%s)^2(0.50)=%s$ W \quad 1A\\Total power $=\varepsilon I=(6.0)(%s)=%s$ W \quad 1A' % (sf(I), sf(I ** 2 * r), sf(I), sf(eps * I)), '1A+1A')],
    fig=loop(right=('R', r'2.5 $\Omega$'), eps='6.0 V', r=r'0.50 $\Omega$')))

# SQ-P2 易（圖）：並聯電阻器的功率
V, Ra, Rb = 6.0, 4.0, 12
Q.append(sq(PW, 1,
    r'一個 4.0 $\Omega$ 電阻器和一個 12 $\Omega$ 電阻器並聯，接到一個 6.0 V、內阻可略的電池組，如圖所示。',
    r'A 4.0 $\Omega$ resistor and a 12 $\Omega$ resistor are connected in parallel to a 6.0 V battery of negligible internal resistance, as shown.',
    [P(2, 2, r'求通過每個電阻器的電流。', r'Find the current through each resistor.',
       r'$I_4=\dfrac{6.0}{4.0}=%s$ A \quad 1A\\$I_{12}=\dfrac{6.0}{12}=%s$ A \quad 1A' % (sf(V / Ra), sf(V / Rb)),
       r'$I_4=\dfrac{6.0}{4.0}=%s$ A \quad 1A\\$I_{12}=\dfrac{6.0}{12}=%s$ A \quad 1A' % (sf(V / Ra), sf(V / Rb)), '1A+1A'),
     P(2, 2, r'求每個電阻器消耗的功率。', r'Find the power dissipated in each resistor.',
       r'$P_4=VI=(6.0)(%s)=%s$ W \quad 1A\\$P_{12}=(6.0)(%s)=%s$ W \quad 1A' % (sf(V / Ra), sf(V ** 2 / Ra), sf(V / Rb), sf(V ** 2 / Rb)),
       r'$P_4=VI=(6.0)(%s)=%s$ W \quad 1A\\$P_{12}=(6.0)(%s)=%s$ W \quad 1A' % (sf(V / Ra), sf(V ** 2 / Ra), sf(V / Rb), sf(V ** 2 / Rb)), '1A+1A'),
     P(1, 2, r'若兩個電阻器的大小和散熱情況相同，哪一個會較熱？解釋你的答案。', r'If the two resistors have the same size and lose heat in the same way, which one will be hotter? Explain your answer.',
       r'4.0 $\Omega$ 電阻器較熱：並聯時電壓相同，$P=\dfrac{V^2}{R}$，電阻較小的功率較大 \quad 1',
       r'The 4.0 $\Omega$ resistor: in parallel the voltage is the same and $P=\dfrac{V^2}{R}$, so the smaller resistance has the larger power \quad 1', '1')],
    fig=pplain([('R', r'4.0 $\Omega$'), ('R', r'12 $\Omega$')], '6.0 V')))

# SQ-P3 易（表）：電阻器的額定功率
specs = [('A', 10, 0.50), ('B', 47, 0.25), ('C', 100, 1.0)]
Imax = {k: math.sqrt(p_ / R_) for k, R_, p_ in specs}
VB = math.sqrt(0.25 * 47)
Q.append(sq(PW, 1,
    r'下表列出三個電阻器 A、B 和 C 的電阻及額定功率（電阻器消耗的功率不可超過額定功率）。',
    r'The table lists the resistances and power ratings of three resistors A, B and C (the power dissipated in a resistor must not exceed its power rating).',
    [P(3, 4, r'求每個電阻器可通過的最大電流。', r'Find the maximum current that each resistor can carry.',
       r'$I=\sqrt{\dfrac{P}{R}}$：A：$\sqrt{\dfrac{0.50}{10}}=%s$ A \quad 1A\\B：$\sqrt{\dfrac{0.25}{47}}=%s$ A \quad 1A\\C：$\sqrt{\dfrac{1.0}{100}}=%s$ A \quad 1A' % (sf(Imax['A'], 3), sf(Imax['B'], 3), sf(Imax['C'], 2)),
       r'$I=\sqrt{\dfrac{P}{R}}$: A: $\sqrt{\dfrac{0.50}{10}}=%s$ A \quad 1A\\B: $\sqrt{\dfrac{0.25}{47}}=%s$ A \quad 1A\\C: $\sqrt{\dfrac{1.0}{100}}=%s$ A \quad 1A' % (sf(Imax['A'], 3), sf(Imax['B'], 3), sf(Imax['C'], 2)), '1A+1A+1A'),
     P(1, 2, r'B 兩端最多可加多大的電壓？', r'What is the maximum voltage that can be applied across B?',
       r'$V=\sqrt{PR}=\sqrt{(0.25)(47)}=%s$ V \quad 1A' % sf(VB, 3), r'$V=\sqrt{PR}=\sqrt{(0.25)(47)}=%s$ V \quad 1A' % sf(VB, 3), '1A')],
    fig_zh=table([('電阻器', ['A', 'B', 'C']), (r'電阻 / $\Omega$', ['10', '47', '100']), ('額定功率 / W', ['0.50', '0.25', '1.0'])], hw=2.6, cw=1.2),
    fig_en=table([('resistor', ['A', 'B', 'C']), (r'resistance / $\Omega$', ['10', '47', '100']), ('power rating / W', ['0.50', '0.25', '1.0'])], hw=3.2, cw=1.2)))

# SQ-P4 中：燈泡直接接到電池
Vr, Pr, eps, r = 2.5, 0.75, 3.0, 0.50
In = Pr / Vr
RL = Vr / In
I = eps / (RL + r)
Pa = I ** 2 * RL
Q.append(sq(PW, 2,
    r'一個小燈泡標有「2.5 V，0.75 W」。一名學生把它直接接到一個電動勢為 3.0 V、內阻為 0.50 $\Omega$ 的電池組。假設燈泡的電阻保持不變。',
    r'A small lamp is marked "2.5 V, 0.75 W". A student connects it directly to a battery of e.m.f. 3.0 V and internal resistance 0.50 $\Omega$. Assume that the resistance of the lamp stays constant.',
    [P(2, 3, r'求燈泡正常發亮時的電流和電阻。', r'Find the current and the resistance of the lamp when it lights normally.',
       r'$I=\dfrac{0.75}{2.5}=%s$ A \quad 1A\\$R=\dfrac{2.5}{%s}=%s\ \Omega$ \quad 1A' % (sf(In), sf(In), sf(RL, 3)),
       r'$I=\dfrac{0.75}{2.5}=%s$ A \quad 1A\\$R=\dfrac{2.5}{%s}=%s\ \Omega$ \quad 1A' % (sf(In), sf(In), sf(RL, 3)), '1A+1A'),
     P(2, 3, r'求接到電池組後通過燈泡的電流和燈泡的實際功率。', r'Find the current through the lamp and the actual power of the lamp when it is connected to the battery.',
       r'$I=\dfrac{3.0}{%s+0.50}=%s$ A \quad 1A\\$P=I^2R=%s$ W \quad 1A' % (sf(RL, 3), sf(I, 3), sf(Pa, 3)),
       r'$I=\dfrac{3.0}{%s+0.50}=%s$ A \quad 1A\\$P=I^2R=%s$ W \quad 1A' % (sf(RL, 3), sf(I, 3), sf(Pa, 3)), '1A+1A'),
     P(1, 2, r'燈泡可能會怎樣？', r'What might happen to the lamp?',
       r'實際功率大於額定功率（0.75 W），燈泡比正常亮，燈絲可能燒斷 \quad 1',
       r'The actual power exceeds the rated power (0.75 W), so the lamp is brighter than normal and the filament may burn out \quad 1', '1')]))

# SQ-P5 中（圖）：串聯電阻器令燈泡正常發亮
eps, r, Vr, Pr = 9.0, 1.0, 6.0, 3.0
I = Pr / Vr
RL = Vr / I
Rs = eps / I - RL - r
Q.append(sq(PW, 2,
    r'一個標有「6.0 V，3.0 W」的燈泡 L 與一個電阻器 $R$ 串聯，接到一個電動勢為 9.0 V、內阻為 1.0 $\Omega$ 的電池組，如圖所示。燈泡正常發亮。',
    r'A lamp L marked "6.0 V, 3.0 W" is connected in series with a resistor $R$ to a battery of e.m.f. 9.0 V and internal resistance 1.0 $\Omega$, as shown. The lamp lights normally.',
    [P(2, 2, r'求通過燈泡的電流和燈泡的電阻。', r'Find the current through the lamp and the resistance of the lamp.',
       r'$I=\dfrac{3.0}{6.0}=%s$ A \quad 1A\\$R_L=\dfrac{6.0}{%s}=%s\ \Omega$ \quad 1A' % (sf(I), sf(I), sf(RL)),
       r'$I=\dfrac{3.0}{6.0}=%s$ A \quad 1A\\$R_L=\dfrac{6.0}{%s}=%s\ \Omega$ \quad 1A' % (sf(I), sf(I), sf(RL)), '1A+1A'),
     P(2, 3, r'求 $R$。', r'Find $R$.',
       r'總電阻 $=\dfrac{9.0}{%s}=18\ \Omega$ \quad 1M\\$R=18-12-1.0=%s\ \Omega$ \quad 1A' % (sf(I), sf(Rs)),
       r'Total resistance $=\dfrac{9.0}{%s}=18\ \Omega$ \quad 1M\\$R=18-12-1.0=%s\ \Omega$ \quad 1A' % (sf(I), sf(Rs)), '1M+1A'),
     P(2, 3, r'電池組供應的總功率中，有百分之幾由燈泡取用？', r'What percentage of the total power supplied by the battery is used by the lamp?',
       r'總功率 $=\varepsilon I=(9.0)(%s)=%s$ W \quad 1M\\$\dfrac{3.0}{%s}\times100\%%=%s\%%$ \quad 1A' % (sf(I), sf(eps * I), sf(eps * I), sf(Pr / (eps * I) * 100, 3)),
       r'Total power $=\varepsilon I=(9.0)(%s)=%s$ W \quad 1M\\$\dfrac{3.0}{%s}\times100\%%=%s\%%$ \quad 1A' % (sf(I), sf(eps * I), sf(eps * I), sf(Pr / (eps * I) * 100, 3)), '1M+1A')],
    fig=loop(top=[('L', 'L'), ('R', '$R$')], eps='9.0 V', r=r'1.0 $\Omega$')))

# SQ-P6 中（表）：不同外電阻時傳到外電阻的功率比例
eps, r = 12, 0.80
Rs3 = [0.80, 4.0, 12]
fr = [R_ / (R_ + r) * 100 for R_ in Rs3]
R = 4.0
I = eps / (R + r)
Q.append(sq(PW, 2,
    r'一個電動勢為 12 V、內阻為 0.80 $\Omega$ 的電池組先後接到下表所列的三個電阻器 $R$。',
    r'A battery of e.m.f. 12 V and internal resistance 0.80 $\Omega$ is connected in turn to the three resistors $R$ listed in the table.',
    [P(3, 4, r'$R=4.0\ \Omega$ 時，求電流、$R$ 消耗的功率及內阻消耗的功率。', r'For $R=4.0\ \Omega$, find the current, the power dissipated in $R$ and the power dissipated in the internal resistance.',
       r'$I=\dfrac{12}{4.0+0.80}=%s$ A \quad 1A\\$I^2R=%s$ W \quad 1A\\$I^2r=%s$ W \quad 1A' % (sf(I), sf(I ** 2 * R), sf(I ** 2 * r)),
       r'$I=\dfrac{12}{4.0+0.80}=%s$ A \quad 1A\\$I^2R=%s$ W \quad 1A\\$I^2r=%s$ W \quad 1A' % (sf(I), sf(I ** 2 * R), sf(I ** 2 * r)), '1A+1A+1A'),
     P(2, 3, r'電池組供應的總功率中，傳到 $R$ 的百分比為 $\dfrac{R}{R+r}\times100\%$。求表中三個 $R$ 的百分比。', r'The percentage of the total power supplied that is delivered to $R$ is $\dfrac{R}{R+r}\times100\%$. Find this percentage for each of the three values of $R$ in the table.',
       r'0.80 $\Omega$：%s\%%；4.0 $\Omega$：%s\%%；12 $\Omega$：%s\%% \quad 2A（全對 2A，兩個對 1A）' % (sf(fr[0], 2), sf(fr[1], 3), sf(fr[2], 3)),
       r'0.80 $\Omega$: %s\%%; 4.0 $\Omega$: %s\%%; 12 $\Omega$: %s\%% \quad 2A (all correct 2A, two correct 1A)' % (sf(fr[0], 2), sf(fr[1], 3), sf(fr[2], 3)), '2A'),
     P(1, 2, r'根據 (b)，解釋為何電池組接到電阻很小的負載時會發熱。', r'Using (b), explain why the battery becomes hot when it is connected to a load of very small resistance.',
       r'$R$ 愈小，電流愈大，總功率中在內阻變為內能的比例愈大，所以電池組發熱 \quad 1',
       r'The smaller $R$, the larger the current and the larger the fraction of the total power converted into internal energy in the internal resistance, so the battery gets hot \quad 1', '1')],
    fig=table([(r'$R$ / $\Omega$', ['0.80', '4.0', '12'])], hw=1.6, cw=1.3)))

# SQ-P7 中（圖）：混合電路中各電阻器的功率
eps, r, R1, R2, R3 = 9.0, 1.0, 2.0, 6.0, 3.0
Rp = R2 * R3 / (R2 + R3)
I = eps / (R1 + Rp + r)
Vp = I * Rp
P1, P2, P3, Pr_ = I ** 2 * R1, Vp ** 2 / R2, Vp ** 2 / R3, I ** 2 * r
assert abs(P1 + P2 + P3 + Pr_ - eps * I) < 1e-9
Q.append(sq(PW, 2,
    r'在圖示的電路中，一個電動勢為 9.0 V、內阻為 1.0 $\Omega$ 的電池組接到電阻器 X（2.0 $\Omega$）、Y（6.0 $\Omega$）和 Z（3.0 $\Omega$）。',
    r'In the circuit shown, a battery of e.m.f. 9.0 V and internal resistance 1.0 $\Omega$ is connected to resistors X (2.0 $\Omega$), Y (6.0 $\Omega$) and Z (3.0 $\Omega$).',
    [P(2, 3, r'求通過 X 的電流。', r'Find the current through X.',
       r'外電阻 $=2.0+\dfrac{(6.0)(3.0)}{6.0+3.0}=4.0\ \Omega$ \quad 1M\\$I=\dfrac{9.0}{4.0+1.0}=%s$ A \quad 1A' % sf(I),
       r'External resistance $=2.0+\dfrac{(6.0)(3.0)}{6.0+3.0}=4.0\ \Omega$ \quad 1M\\$I=\dfrac{9.0}{4.0+1.0}=%s$ A \quad 1A' % sf(I), '1M+1A'),
     P(3, 4, r'求 X、Y 和 Z 各自消耗的功率。', r'Find the power dissipated in each of X, Y and Z.',
       r'$P_X=(%s)^2(2.0)=%s$ W \quad 1A\\Y、Z 兩端的電壓 $=(%s)(2.0)=%s$ V；$P_Y=\dfrac{%s^2}{6.0}=%s$ W \quad 1A\\$P_Z=\dfrac{%s^2}{3.0}=%s$ W \quad 1A' % (sf(I), sf(P1, 3), sf(I), sf(Vp), sf(Vp), sf(P2, 3), sf(Vp), sf(P3, 3)),
       r'$P_X=(%s)^2(2.0)=%s$ W \quad 1A\\Voltage across Y and Z $=(%s)(2.0)=%s$ V; $P_Y=\dfrac{%s^2}{6.0}=%s$ W \quad 1A\\$P_Z=\dfrac{%s^2}{3.0}=%s$ W \quad 1A' % (sf(I), sf(P1, 3), sf(I), sf(Vp), sf(Vp), sf(P2, 3), sf(Vp), sf(P3, 3)), '1A+1A+1A'),
     P(2, 3, r'求內阻消耗的功率，並驗證各部分功率之和等於電池組供應的總功率。', r'Find the power dissipated in the internal resistance, and verify that the sum of the powers equals the total power supplied by the battery.',
       r'$I^2r=(%s)^2(1.0)=%s$ W \quad 1A\\$%s+%s+%s+%s=%s$ W $=\varepsilon I=(9.0)(%s)$ \quad 1' % (sf(I), sf(Pr_, 3), sf(P1, 3), sf(P2, 3), sf(P3, 3), sf(Pr_, 3), sf(eps * I, 3), sf(I)),
       r'$I^2r=(%s)^2(1.0)=%s$ W \quad 1A\\$%s+%s+%s+%s=%s$ W $=\varepsilon I=(9.0)(%s)$ \quad 1' % (sf(I), sf(Pr_, 3), sf(P1, 3), sf(P2, 3), sf(P3, 3), sf(Pr_, 3), sf(eps * I, 3), sf(I)), '1A+1')],
    fig=net3(eps='9.0 V', r=r'1.0 $\Omega$')))

# SQ-P8 中：汽車座椅電熱器
Vr, Pr, eps, r = 12, 48, 12.6, 0.050
Rh = Vr ** 2 / Pr
I1 = eps / (Rh + r)
P1 = I1 ** 2 * Rh
I2 = eps / (Rh / 2 + r)
P2 = (I2 / 2) ** 2 * Rh
Q.append(sq(PW, 2,
    r'一張汽車座椅的電熱器標有「12 V，48 W」。汽車電池組的電動勢為 12.6 V，內阻為 0.050 $\Omega$。假設電熱器的電阻保持不變。',
    r'The heater of a car seat is marked "12 V, 48 W". The car battery has an e.m.f. of 12.6 V and an internal resistance of 0.050 $\Omega$. Assume that the resistance of the heater stays constant.',
    [P(1, 2, r'求電熱器的電阻。', r'Find the resistance of the heater.',
       r'$R=\dfrac{V^2}{P}=\dfrac{12^2}{48}=%s\ \Omega$ \quad 1A' % sf(Rh), r'$R=\dfrac{V^2}{P}=\dfrac{12^2}{48}=%s\ \Omega$ \quad 1A' % sf(Rh), '1A'),
     P(2, 3, r'只有一個電熱器接到電池組時，求它的實際功率。', r'Find the actual power of the heater when it alone is connected to the battery.',
       r'$I=\dfrac{12.6}{3.0+0.050}=%s$ A \quad 1M\\$P=I^2R=%s$ W \quad 1A' % (sf(I1, 3), sf(P1, 3)),
       r'$I=\dfrac{12.6}{3.0+0.050}=%s$ A \quad 1M\\$P=I^2R=%s$ W \quad 1A' % (sf(I1, 3), sf(P1, 3)), '1M+1A'),
     P(2, 3, r'兩張座椅的電熱器（相同）並聯接到電池組時，求每個電熱器的功率，並解釋為何它比 (b) 的答案小。', r'When the heaters of two seats (identical) are connected in parallel to the battery, find the power of each heater and explain why it is less than the answer to (b).',
       r'$I=\dfrac{12.6}{1.5+0.050}=%s$ A，每個 $P=\left(\dfrac{%s}{2}\right)^2(3.0)=%s$ W \quad 1A\\總電流較大，內阻兩端的電壓較大，端電壓較低，所以每個電熱器的功率較小 \quad 1' % (sf(I2, 3), sf(I2, 3), sf(P2, 3)),
       r'$I=\dfrac{12.6}{1.5+0.050}=%s$ A, each $P=\left(\dfrac{%s}{2}\right)^2(3.0)=%s$ W \quad 1A\\The total current is larger, so the voltage across the internal resistance is larger and the terminal voltage is lower; hence each heater has less power \quad 1' % (sf(I2, 3), sf(I2, 3), sf(P2, 3)), '1A+1')]))

# SQ-P9 難（圖）：三個相同電阻器的額定功率
Rr, Pm = 10, 1.0
Ix = math.sqrt(Pm / Rr)
Vmax = Ix * (Rr + Rr / 2)
Ptot = Ix ** 2 * (Rr + Rr / 2)
Q.append(sq(PW, 3,
    r'三個相同的電阻器 X、Y 和 Z，每個都標有「10 $\Omega$，1.0 W」，連接成圖示的組合（電池組未畫出）。組合兩端接到一個可調的電源。要令每個電阻器的功率都不超過 1.0 W。',
    r'Three identical resistors X, Y and Z, each marked "10 $\Omega$, 1.0 W", are connected as shown (the supply is not drawn). The combination is connected to an adjustable supply. The power in each resistor must not exceed 1.0 W.',
    [P(2, 3, r'哪一個電阻器的功率最先達到 1.0 W？求這時通過它的電流。', r'Which resistor reaches 1.0 W first? Find the current through it at that moment.',
       r'X（全部電流通過 X，Y 和 Z 各只有一半） \quad 1\\$I=\sqrt{\dfrac{1.0}{10}}=%s$ A \quad 1A' % sf(Ix, 3),
       r'X (the whole current passes through X; Y and Z each carry only half) \quad 1\\$I=\sqrt{\dfrac{1.0}{10}}=%s$ A \quad 1A' % sf(Ix, 3), '1+1A'),
     P(2, 3, r'求組合兩端可加的最大電壓。', r'Find the maximum voltage that can be applied across the combination.',
       r'總電阻 $=10+5.0=15\ \Omega$ \quad 1M\\$V=(%s)(15)=%s$ V \quad 1A' % (sf(Ix, 3), sf(Vmax, 3)),
       r'Total resistance $=10+5.0=15\ \Omega$ \quad 1M\\$V=(%s)(15)=%s$ V \quad 1A' % (sf(Ix, 3), sf(Vmax, 3)), '1M+1A'),
     P(2, 3, r'求這時組合消耗的總功率，並解釋為何它小於 3.0 W。', r'Find the total power dissipated in the combination then, and explain why it is less than 3.0 W.',
       r'$P=I^2(15)=%s$ W（或 $1.0+0.25+0.25$） \quad 1A\\Y 和 Z 的電流只是 X 的一半，功率只有 0.25 W，未達額定值 \quad 1' % sf(Ptot, 2),
       r'$P=I^2(15)=%s$ W (or $1.0+0.25+0.25$) \quad 1A\\Y and Z carry only half the current of X, so each has only 0.25 W, below the rating \quad 1' % sf(Ptot, 2), '1A+1')],
    fig=PIC + r'\draw (0,1.0) to[short,o-] (0.6,1.0) to[R,l={X}] (2.6,1.0) -- (3.2,1.0);'
        + r'\draw (3.2,1.0) -- (3.2,1.8) to[R,l={Y}] (5.4,1.8) -- (5.4,1.0);'
        + r'\draw (3.2,1.0) -- (3.2,0.2) to[R,l_={Z}] (5.4,0.2) -- (5.4,1.0);'
        + r'\draw (5.4,1.0) to[short,-o] (6.0,1.0);' + dot((3.2, 1.0), (5.4, 1.0)) + END))
assert abs(Ptot - 1.5) < 1e-9

# SQ-P10 難（圖）：電動機卡住
eps, I1, V1, I2 = 12, 2.0, 11.0, 8.0
r = (eps - V1) / I1
V2 = eps - I2 * r
Q.append(sq(PW, 3,
    r'一個電動勢為 12 V 的電池組推動一部直流電動機 M，如圖所示。電表都是理想的。電動機正常轉動時，安培計的讀數是 2.0 A，伏特計的讀數是 11.0 V。',
    r'A battery of e.m.f. 12 V drives a d.c. motor M as shown. The meters are ideal. When the motor turns normally, the ammeter reads 2.0 A and the voltmeter reads 11.0 V.',
    [P(2, 2, r'求電池組的內阻。', r'Find the internal resistance of the battery.',
       r'$Ir=12-11.0=1.0$ V \quad 1M\\$r=\dfrac{1.0}{2.0}=%s\ \Omega$ \quad 1A' % sf(r),
       r'$Ir=12-11.0=1.0$ V \quad 1M\\$r=\dfrac{1.0}{2.0}=%s\ \Omega$ \quad 1A' % sf(r), '1M+1A'),
     P(2, 2, r'求輸入電動機的功率及在內阻消耗的功率。', r'Find the power input to the motor and the power dissipated in the internal resistance.',
       r'$P_M=VI=(11.0)(2.0)=%s$ W \quad 1A\\$I^2r=(2.0)^2(%s)=%s$ W \quad 1A' % (sf(V1 * I1), sf(r), sf(I1 ** 2 * r)),
       r'$P_M=VI=(11.0)(2.0)=%s$ W \quad 1A\\$I^2r=(2.0)^2(%s)=%s$ W \quad 1A' % (sf(V1 * I1), sf(r), sf(I1 ** 2 * r)), '1A+1A'),
     P(3, 4, r'電動機被卡住而停止轉動，安培計的讀數升至 8.0 A。求這時伏特計的讀數及內阻消耗的功率，並指出這種情況對電池組有甚麼影響。', r'The motor gets jammed and stops turning, and the ammeter reading rises to 8.0 A. Find the voltmeter reading and the power dissipated in the internal resistance, and state the effect of this situation on the battery.',
       r'$V=12-(8.0)(%s)=%s$ V \quad 1A\\$I^2r=(8.0)^2(%s)=%s$ W \quad 1A\\內阻產生的熱大增（為原來的 16 倍），電池組會過熱 \quad 1' % (sf(r), sf(V2), sf(r), sf(I2 ** 2 * r)),
       r'$V=12-(8.0)(%s)=%s$ V \quad 1A\\$I^2r=(8.0)^2(%s)=%s$ W \quad 1A\\The heat produced in the internal resistance increases greatly (16 times), so the battery overheats \quad 1' % (sf(r), sf(V2), sf(r), sf(I2 ** 2 * r)), '1A+1A+1')],
    fig=loop(right=('M', ''), am=True, vcell=True, eps='12 V')))

# =====================================================================
# S 短計算：電動勢與內阻（13 題：易 4、中 6、難 3）
# =====================================================================
eps, r, R = 2.0, 0.25, 3.75
I = eps / (R + r)
Q.append(s(E, 1, 2, 3,
    r'一個電動勢為 2.0 V、內阻為 0.25 $\Omega$ 的電池接到一個 3.75 $\Omega$ 電阻器。求電路中的電流。',
    r'A cell of e.m.f. 2.0 V and internal resistance 0.25 $\Omega$ is connected to a 3.75 $\Omega$ resistor. Find the current in the circuit.',
    r'$I=\dfrac{\varepsilon}{R+r}=\dfrac{2.0}{3.75+0.25}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I),
    r'$I=\dfrac{\varepsilon}{R+r}=\dfrac{2.0}{3.75+0.25}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I)))

eps, V, I = 1.50, 1.38, 0.30
r = (eps - V) / I
Q.append(s(E, 1, 2, 3,
    r'一個電動勢為 1.50 V 的乾電池輸出 0.30 A 的電流時，端電壓為 1.38 V。求乾電池的內阻。',
    r'A dry cell of e.m.f. 1.50 V has a terminal voltage of 1.38 V when it delivers a current of 0.30 A. Find the internal resistance of the cell.',
    r'$Ir=1.50-1.38=0.12$ V \quad 1M\\$r=\dfrac{0.12}{0.30}=%s\ \Omega$ \quad 1A' % sf(r),
    r'$Ir=1.50-1.38=0.12$ V \quad 1M\\$r=\dfrac{0.12}{0.30}=%s\ \Omega$ \quad 1A' % sf(r)))

Q.append(s(E, 1, 2, 2,
    r'六個相同的鉛酸電池串聯成一個汽車電池組。每個電池的電動勢為 2.0 V，內阻為 0.0050 $\Omega$。求電池組的總電動勢和總內阻。',
    r'Six identical lead-acid cells are connected in series to form a car battery. Each cell has an e.m.f. of 2.0 V and an internal resistance of 0.0050 $\Omega$. Find the total e.m.f. and the total internal resistance of the battery.',
    r'$\varepsilon=6\times2.0=12$ V \quad 1A\\$r=6\times0.0050=%s\ \Omega$ \quad 1A' % sf(6 * 0.0050),
    r'$\varepsilon=6\times2.0=12$ V \quad 1A\\$r=6\times0.0050=%s\ \Omega$ \quad 1A' % sf(6 * 0.0050)))

eps, r, I = 4.0, 0.80, 1.5
Q.append(s(E, 1, 2, 3,
    r'一個電動勢為 4.0 V、內阻為 0.80 $\Omega$ 的電池組輸出 1.5 A 的電流。求電池組的端電壓。',
    r'A battery of e.m.f. 4.0 V and internal resistance 0.80 $\Omega$ delivers a current of 1.5 A. Find the terminal voltage of the battery.',
    r'$V=\varepsilon-Ir=4.0-(1.5)(0.80)$ \quad 1M\\$=%s$ V \quad 1A' % sf(eps - I * r),
    r'$V=\varepsilon-Ir=4.0-(1.5)(0.80)$ \quad 1M\\$=%s$ V \quad 1A' % sf(eps - I * r)))

eps, r, V = 6.0, 1.5, 4.8
I = (eps - V) / r
R = V / I
Q.append(s(E, 2, 3, 3,
    r'一個電動勢為 6.0 V、內阻為 1.5 $\Omega$ 的電池組接到一個電阻器 $R$ 後，端電壓為 4.8 V。求 $R$。',
    r'When a battery of e.m.f. 6.0 V and internal resistance 1.5 $\Omega$ is connected to a resistor $R$, its terminal voltage is 4.8 V. Find $R$.',
    r'$Ir=6.0-4.8=1.2$ V，$I=\dfrac{1.2}{1.5}=%s$ A \quad 1M+1A\\$R=\dfrac{4.8}{%s}=%s\ \Omega$ \quad 1A' % (sf(I), sf(I), sf(R)),
    r'$Ir=6.0-4.8=1.2$ V, $I=\dfrac{1.2}{1.5}=%s$ A \quad 1M+1A\\$R=\dfrac{4.8}{%s}=%s\ \Omega$ \quad 1A' % (sf(I), sf(I), sf(R))))

e1, r1, R = 1.5, 0.60, 2.8
I = e1 / (R + r1 / 3)
Q.append(s(E, 2, 2, 3,
    r'三個相同的電池並聯後接到一個 2.8 $\Omega$ 電阻器。每個電池的電動勢為 1.5 V，內阻為 0.60 $\Omega$。求通過電阻器的電流。',
    r'Three identical cells are connected in parallel to a 2.8 $\Omega$ resistor. Each cell has an e.m.f. of 1.5 V and an internal resistance of 0.60 $\Omega$. Find the current through the resistor.',
    r'等效電動勢 1.5 V，等效內阻 $\dfrac{0.60}{3}=0.20\ \Omega$ \quad 1M\\$I=\dfrac{1.5}{2.8+0.20}=%s$ A \quad 1A' % sf(I),
    r'Equivalent e.m.f. 1.5 V, equivalent internal resistance $\dfrac{0.60}{3}=0.20\ \Omega$ \quad 1M\\$I=\dfrac{1.5}{2.8+0.20}=%s$ A \quad 1A' % sf(I)))

eps, Isc, R = 1.5, 2.5, 2.4
r = eps / Isc
I = eps / (R + r)
Q.append(s(E, 2, 3, 3,
    r'一個電動勢為 1.5 V 的電池被短路時，電流為 2.5 A。若把它接到一個 2.4 $\Omega$ 電阻器，電流是多少？',
    r'When a cell of e.m.f. 1.5 V is short-circuited, the current is 2.5 A. If it is connected to a 2.4 $\Omega$ resistor instead, what is the current?',
    r'$r=\dfrac{1.5}{2.5}=%s\ \Omega$ \quad 1M+1A\\$I=\dfrac{1.5}{2.4+%s}=%s$ A \quad 1A' % (sf(r), sf(r), sf(I)),
    r'$r=\dfrac{1.5}{2.5}=%s\ \Omega$ \quad 1M+1A\\$I=\dfrac{1.5}{2.4+%s}=%s$ A \quad 1A' % (sf(r), sf(r), sf(I))))

n, e1, r1, R = 5, 1.2, 0.30, 6.0
eps = (n - 2) * e1
I = eps / (R + n * r1)
Q.append(s(E, 2, 3, 3,
    r'五個相同的充電池串聯，但其中一個反接了。每個電池的電動勢為 1.2 V，內阻為 0.30 $\Omega$。這組電池接到一個 6.0 $\Omega$ 電阻器。求通過電阻器的電流。',
    r'Five identical rechargeable cells are connected in series, but one of them is reversed. Each cell has an e.m.f. of 1.2 V and an internal resistance of 0.30 $\Omega$. The cells are connected to a 6.0 $\Omega$ resistor. Find the current through the resistor.',
    r'$\varepsilon=4\times1.2-1.2=%s$ V \quad 1A\\$r=5\times0.30=1.5\ \Omega$ \quad 1A\\$I=\dfrac{%s}{6.0+1.5}=%s$ A \quad 1A' % (sf(eps), sf(eps), sf(I)),
    r'$\varepsilon=4\times1.2-1.2=%s$ V \quad 1A\\$r=5\times0.30=1.5\ \Omega$ \quad 1A\\$I=\dfrac{%s}{6.0+1.5}=%s$ A \quad 1A' % (sf(eps), sf(eps), sf(I))))

eps, R, V = 3.0, 5.0, 2.5
I = V / R
r = (eps - V) / I
Q.append(s(E, 2, 2, 3,
    r'在圖示的電路中，電池組的電動勢為 3.0 V。理想的伏特計接在 5.0 $\Omega$ 電阻器兩端，讀數是 2.5 V。求電池組的內阻 $r$。',
    r'In the circuit shown, the e.m.f. of the battery is 3.0 V. An ideal voltmeter connected across the 5.0 $\Omega$ resistor reads 2.5 V. Find the internal resistance $r$ of the battery.',
    r'$I=\dfrac{2.5}{5.0}=%s$ A \quad 1M\\$r=\dfrac{3.0-2.5}{%s}=%s\ \Omega$ \quad 1A' % (sf(I), sf(I), sf(r)),
    r'$I=\dfrac{2.5}{5.0}=%s$ A \quad 1M\\$r=\dfrac{3.0-2.5}{%s}=%s\ \Omega$ \quad 1A' % (sf(I), sf(I), sf(r)),
    fig=loop(top=[('R', r'5.0 $\Omega$')], vtop=[(0, 1)], eps='3.0 V')))

eps, V, Qc = 9.0, 8.1, 50
Q.append(s(E, 2, 2, 3,
    r'一個電動勢為 9.0 V 的電池組在輸出電流時，端電壓為 8.1 V。當 50 C 的電荷通過電池組時，電池組內阻產生多少熱？',
    r'A battery of e.m.f. 9.0 V has a terminal voltage of 8.1 V while delivering a current. How much heat is produced in the internal resistance of the battery when 50 C of charge passes through it?',
    r'內阻兩端的電壓 $=9.0-8.1=0.9$ V \quad 1M\\熱 $=QV=(50)(0.9)=%s$ J \quad 1A' % sf(Qc * (eps - V)),
    r'Voltage across the internal resistance $=9.0-8.1=0.9$ V \quad 1M\\Heat $=QV=(50)(0.9)=%s$ J \quad 1A' % sf(Qc * (eps - V))))

R1, I1, R2, I2 = 3.5, 0.50, 7.5, 0.25
r = (I2 * R2 - I1 * R1) / (I1 - I2)
eps = I1 * (R1 + r)
Q.append(s(E, 3, 3, 4,
    r'一個電池接到一個 3.5 $\Omega$ 電阻器時，電流為 0.50 A；接到一個 7.5 $\Omega$ 電阻器時，電流為 0.25 A。求電池的電動勢和內阻。',
    r'When a cell is connected to a 3.5 $\Omega$ resistor, the current is 0.50 A; when connected to a 7.5 $\Omega$ resistor, the current is 0.25 A. Find the e.m.f. and the internal resistance of the cell.',
    r'$\varepsilon=0.50(3.5+r)=0.25(7.5+r)$ \quad 1M\\$1.75+0.50r=1.875+0.25r$，$r=%s\ \Omega$ \quad 1A\\$\varepsilon=%s$ V \quad 1A' % (sf(r), sf(eps)),
    r'$\varepsilon=0.50(3.5+r)=0.25(7.5+r)$ \quad 1M\\$1.75+0.50r=1.875+0.25r$, $r=%s\ \Omega$ \quad 1A\\$\varepsilon=%s$ V \quad 1A' % (sf(r), sf(eps))))

e1, r1, R, Imin = 1.5, 0.50, 6.0, 0.80
nmin = math.ceil(Imin * R / (e1 - Imin * r1) - 1e-12)
assert nmin == 5
Q.append(s(E, 3, 3, 4,
    r'若干個相同的電池串聯後接到一個 6.0 $\Omega$ 電阻器。每個電池的電動勢為 1.5 V，內阻為 0.50 $\Omega$。要令電流最少為 0.80 A，最少需要多少個電池？',
    r'A number of identical cells are connected in series to a 6.0 $\Omega$ resistor. Each cell has an e.m.f. of 1.5 V and an internal resistance of 0.50 $\Omega$. What is the minimum number of cells needed for a current of at least 0.80 A?',
    r'$\dfrac{1.5n}{6.0+0.50n}\ge0.80$ \quad 1M\\$1.5n\ge4.8+0.40n$，$n\ge%s$ \quad 1A\\最少需要 %d 個電池 \quad 1A' % (sf(4.8 / 1.1, 3), nmin),
    r'$\dfrac{1.5n}{6.0+0.50n}\ge0.80$ \quad 1M\\$1.5n\ge4.8+0.40n$, $n\ge%s$ \quad 1A\\At least %d cells are needed \quad 1A' % (sf(4.8 / 1.1, 3), nmin)))

R1, f1, R2 = 6.0, 0.75, 2.0
r = R1 * (1 - f1) / f1
f2 = R2 / (R2 + r)
Q.append(s(E, 3, 3, 4,
    r'一個電池接到一個 6.0 $\Omega$ 電阻器時，端電壓是電動勢的 75\%。若把電阻器換成 2.0 $\Omega$，端電壓是電動勢的百分之幾？',
    r'When a cell is connected to a 6.0 $\Omega$ resistor, its terminal voltage is 75\% of its e.m.f. If the resistor is replaced by a 2.0 $\Omega$ one, what percentage of the e.m.f. is the terminal voltage?',
    r'$\dfrac{6.0}{6.0+r}=0.75$ \quad 1M\\$r=%s\ \Omega$ \quad 1A\\$\dfrac{2.0}{2.0+%s}\times100\%%=%s\%%$ \quad 1A' % (sf(r), sf(r), sf(f2 * 100)),
    r'$\dfrac{6.0}{6.0+r}=0.75$ \quad 1M\\$r=%s\ \Omega$ \quad 1A\\$\dfrac{2.0}{2.0+%s}\times100\%%=%s\%%$ \quad 1A' % (sf(r), sf(r), sf(f2 * 100))))

# =====================================================================
# S 短計算：電路中的功率（7 題：易 2、中 4、難 1）
# =====================================================================
I, r = 0.40, 2.5
Q.append(s(PW, 1, 2, 2,
    r'一個內阻為 2.5 $\Omega$ 的電池組輸出 0.40 A 的電流。求內阻消耗的功率。',
    r'A battery of internal resistance 2.5 $\Omega$ delivers a current of 0.40 A. Find the power dissipated in the internal resistance.',
    r'$P=I^2r=(0.40)^2(2.5)$ \quad 1M\\$=%s$ W \quad 1A' % sf(I ** 2 * r),
    r'$P=I^2r=(0.40)^2(2.5)$ \quad 1M\\$=%s$ W \quad 1A' % sf(I ** 2 * r)))

Vr, Pr = 4.5, 0.90
Q.append(s(PW, 1, 2, 3,
    r'一個燈泡標有「4.5 V，0.90 W」。求燈泡正常發亮時的電阻。',
    r'A lamp is marked "4.5 V, 0.90 W". Find the resistance of the lamp when it lights normally.',
    r'$I=\dfrac{0.90}{4.5}=%s$ A \quad 1M\\$R=\dfrac{4.5}{%s}=%s\ \Omega$ \quad 1A' % (sf(Pr / Vr), sf(Pr / Vr), sf(Vr ** 2 / Pr, 3)),
    r'$I=\dfrac{0.90}{4.5}=%s$ A \quad 1M\\$R=\dfrac{4.5}{%s}=%s\ \Omega$ \quad 1A' % (sf(Pr / Vr), sf(Pr / Vr), sf(Vr ** 2 / Pr, 3))))

eps, r, R = 12, 2.0, 10
I = eps / (R + r)
Q.append(s(PW, 2, 3, 3,
    r'一個電動勢為 12 V、內阻為 2.0 $\Omega$ 的電池組接到一個 10 $\Omega$ 電阻器。求電阻器消耗的功率及內阻消耗的功率。',
    r'A battery of e.m.f. 12 V and internal resistance 2.0 $\Omega$ is connected to a 10 $\Omega$ resistor. Find the power dissipated in the resistor and the power dissipated in the internal resistance.',
    r'$I=\dfrac{12}{10+2.0}=%s$ A \quad 1A\\$P_R=I^2R=%s$ W \quad 1A\\$P_r=I^2r=%s$ W \quad 1A' % (sf(I), sf(I ** 2 * R), sf(I ** 2 * r)),
    r'$I=\dfrac{12}{10+2.0}=%s$ A \quad 1A\\$P_R=I^2R=%s$ W \quad 1A\\$P_r=I^2r=%s$ W \quad 1A' % (sf(I), sf(I ** 2 * R), sf(I ** 2 * r))))

Rr, Pm = 220, 0.50
Q.append(s(PW, 2, 2, 3,
    r'一個電阻器標有「220 $\Omega$，0.50 W」。求它兩端可加的最大電壓。',
    r'A resistor is marked "220 $\Omega$, 0.50 W". Find the maximum voltage that can be applied across it.',
    r'$P=\dfrac{V^2}{R}$，$V=\sqrt{PR}=\sqrt{(0.50)(220)}$ \quad 1M\\$=%s$ V \quad 1A' % sf(math.sqrt(Pm * Rr), 3),
    r'$P=\dfrac{V^2}{R}$, $V=\sqrt{PR}=\sqrt{(0.50)(220)}$ \quad 1M\\$=%s$ V \quad 1A' % sf(math.sqrt(Pm * Rr), 3)))

eps, I, Pout = 4.5, 0.60, 2.34
V = Pout / I
r = (eps - V) / I
Q.append(s(PW, 2, 3, 3,
    r'一個電動勢為 4.5 V 的電池組輸出 0.60 A 的電流，傳到外電路的功率為 2.34 W。求電池組的內阻。',
    r'A battery of e.m.f. 4.5 V delivers a current of 0.60 A, and the power delivered to the external circuit is 2.34 W. Find the internal resistance of the battery.',
    r'端電壓 $V=\dfrac{2.34}{0.60}=%s$ V \quad 1M+1A\\$r=\dfrac{4.5-%s}{0.60}=%s\ \Omega$ \quad 1A' % (sf(V), sf(V), sf(r)),
    r'Terminal voltage $V=\dfrac{2.34}{0.60}=%s$ V \quad 1M+1A\\$r=\dfrac{4.5-%s}{0.60}=%s\ \Omega$ \quad 1A' % (sf(V), sf(V), sf(r))))
assert abs(r - 1.0) < 1e-9

eps, r, Ra, Rb = 9.0, 1.0, 3.0, 6.0
Rp = Ra * Rb / (Ra + Rb)
I = eps / (Rp + r)
V = I * Rp
Q.append(s(PW, 2, 3, 4,
    r'一個 3.0 $\Omega$ 電熱器和一個 6.0 $\Omega$ 電熱器並聯，接到一個電動勢為 9.0 V、內阻為 1.0 $\Omega$ 的電池組。求 3.0 $\Omega$ 電熱器的功率。',
    r'A 3.0 $\Omega$ heater and a 6.0 $\Omega$ heater are connected in parallel to a battery of e.m.f. 9.0 V and internal resistance 1.0 $\Omega$. Find the power of the 3.0 $\Omega$ heater.',
    r'外電阻 $=\dfrac{(3.0)(6.0)}{9.0}=2.0\ \Omega$，$I=\dfrac{9.0}{2.0+1.0}=%s$ A \quad 1M\\端電壓 $=(%s)(2.0)=%s$ V \quad 1A\\$P=\dfrac{%s^2}{3.0}=%s$ W \quad 1A' % (sf(I), sf(I), sf(V), sf(V), sf(V ** 2 / Ra)),
    r'External resistance $=\dfrac{(3.0)(6.0)}{9.0}=2.0\ \Omega$, $I=\dfrac{9.0}{2.0+1.0}=%s$ A \quad 1M\\Terminal voltage $=(%s)(2.0)=%s$ V \quad 1A\\$P=\dfrac{%s^2}{3.0}=%s$ W \quad 1A' % (sf(I), sf(I), sf(V), sf(V), sf(V ** 2 / Ra))))

Ra, Pa_, Rb, Pb_ = 8.0, 2.0, 2.0, 2.0
Va, Vb = math.sqrt(Pa_ * Ra), math.sqrt(Pb_ * Rb)
Vm = min(Va, Vb)
Itot = Vm / Ra + Vm / Rb
Q.append(s(PW, 3, 3, 4,
    r'電阻器 X 標有「8.0 $\Omega$，2.0 W」，電阻器 Y 標有「2.0 $\Omega$，2.0 W」。把兩者並聯，要令兩者的功率都不超過額定值，通過並聯組合的總電流最大是多少？',
    r'Resistor X is marked "8.0 $\Omega$, 2.0 W" and resistor Y is marked "2.0 $\Omega$, 2.0 W". They are connected in parallel. What is the maximum total current through the combination without either resistor exceeding its rated power?',
    r'最大電壓：X $\sqrt{(2.0)(8.0)}=%s$ V，Y $\sqrt{(2.0)(2.0)}=%s$ V；並聯電壓相同，取 %s V \quad 1M+1A\\$I=\dfrac{%s}{8.0}+\dfrac{%s}{2.0}=%s$ A \quad 1A' % (sf(Va), sf(Vb), sf(Vm), sf(Vm), sf(Vm), sf(Itot, 3)),
    r'Maximum voltages: X $\sqrt{(2.0)(8.0)}=%s$ V, Y $\sqrt{(2.0)(2.0)}=%s$ V; the parallel voltage is common, so take %s V \quad 1M+1A\\$I=\dfrac{%s}{8.0}+\dfrac{%s}{2.0}=%s$ A \quad 1A' % (sf(Va), sf(Vb), sf(Vm), sf(Vm), sf(Vm), sf(Itot, 3))))


# =====================================================================
# 自我檢查
# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('emf', 'MC'): 33, ('emf', 'SQ'): 20, ('emf', 'S'): 13,
                           ('power', 'MC'): 17, ('power', 'SQ'): 10, ('power', 'S'): 7}), cnt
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
            assert 2 <= sum(p_['marks'] for p_ in q['parts']) <= 8, i + 1
        else:
            assert 2 <= q['marks'] <= 3, i + 1
        for k_, v in q.items():
            if isinstance(v, str):
                assert '上題' not in v and '<br>' not in v and '電勢' not in v.replace('電勢差', ''), (i + 1, k_)
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(10 <= a[k_] <= 15 for k_ in 'ABCD'), a
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    nsq = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    assert nsq >= 15, nsq
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sqfigs=nsq)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
