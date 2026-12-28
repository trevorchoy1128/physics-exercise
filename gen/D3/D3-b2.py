# D3 新題批次 D3-b2：分壓器（divider）、電路分析（analysis）
# 重點：分壓器及感應器（熱敏電阻器、光敏電阻器）輸出變化
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401（本批次無溫度計／燈泡圖）

TOPICS = {'divider': {'zh': '分壓器', 'en': 'Potential dividers'},
          'analysis': {'zh': '電路分析', 'en': 'Circuit analysis'}}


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


def kO(x, n=2):
    return sf(x, n) + r' k$\Omega$'


def Om(x, n=2):
    return sf(x, n) + r' $\Omega$'


def U(x, unit, n=2):
    return sf(x, n) + ' ' + unit


VO = r'$V_\text{out}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.2mm]}]'
END = r'\end{tikzpicture}'


def dot(x, y):
    return r'\fill (%.3f,%.3f) circle (1.5pt);' % (x, y)


_K = {'R': 'R', 'th': 'thR', 'ldr': 'R', 'L': 'lamp', 'S': 'nos', 'A': 'rmeter,t=A', 'V': 'rmeter,t=V',
      'vR': 'vR', 'W': 'short'}
_OFF = {'R': 0.25, 'th': 0.40, 'ldr': 0.55, 'L': 0.40, 'S': 0.35, 'A': 0.42, 'V': 0.42, 'vR': 0.45, 'W': 0.1}


def el(a, b, k, lab='', lp=None, arr='ul'):
    """元件由 a 畫到 b（水平或垂直）。lp：標籤位置 above/below/left/right。arr：光敏電阻器箭咀方向 ul/ur/dl。"""
    (x1, y1), (x2, y2) = a, b
    s = r'\draw (%.3f,%.3f) to[%s] (%.3f,%.3f);' % (x1, y1, _K[k], x2, y2)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    if k == 'ldr':
        s += r'\draw (%.3f,%.3f) circle (0.44);' % (mx, my)
        ux, uy = {'ul': (-1, 1), 'ur': (1, 1), 'dl': (-1, -1)}[arr]
        ux, uy = ux / math.sqrt(2), uy / math.sqrt(2)
        px, py = -uy, ux
        for o in (-0.13, 0.13):
            sx, sy = mx + ux * 1.05 + px * o, my + uy * 1.05 + py * o
            ex, ey = mx + ux * 0.50 + px * o, my + uy * 0.50 + py * o
            s += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (sx, sy, ex, ey)
    if lab:
        hor = abs(y1 - y2) < 1e-9
        lp = lp or ('above' if hor else 'right')
        o = _OFF[k]
        pos = {'above': (mx, my + o, 'south'), 'below': (mx, my - o, 'north'),
               'left': (mx - o, my, 'east'), 'right': (mx + o, my, 'west')}[lp]
        if k == 'ldr' and hor:
            pos = (mx + 0.3, my + 0.42, 'south west') if lp == 'above' else (mx + 0.3, my - 0.42, 'north west')
        s += r'\node[anchor=%s,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (pos[2], pos[0], pos[1], lab)
    return s


def W(*pts):
    return r'\draw ' + ' -- '.join('(%.3f,%.3f)' % p for p in pts) + ';'


def term(x, y):
    return r'\draw[fill=white] (%.3f,%.3f) circle (2pt);' % (x, y)


def battery_v(x, y0, y1, lab):
    """直立電池，長板（正極）在上。"""
    s = r'\draw (%.3f,%.3f) to[battery1] (%.3f,%.3f);' % (x, y1, x, y0)
    if lab:
        s += r'\node[anchor=east,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x - 0.4, (y0 + y1) / 2, lab)
    return s


def dv(top, bot, cell='', out=None, vm=None, load=None, h=3.4, xy=False, vlab=VO, arr=('ul', 'ul')):
    """分壓器：電池（左）＋直立串聯 top、bot（x=2.4）。
    top/bot：(種類, 標籤)。out：'bot'/'top'/None 輸出端；vm：'bot'/'top' 伏特計；load：(種類, 標籤) 接在 bot 兩端。"""
    m = h / 2
    X = 2.4
    s = PIC + battery_v(0, 0, h, cell)
    s += W((0, h), (X, h)) + W((X, 0), (0, 0))
    s += el((X, h), (X, m), top[0], top[1], 'right', arr[0]) + el((X, m), (X, 0), bot[0], bot[1], 'right', arr[1])
    xo = 4.3
    if out:
        ya, yb = (m, 0) if out == 'bot' else (h, m)
        s += W((X, ya), (xo, ya)) + W((X, yb), (xo, yb)) + dot(X, ya) + dot(X, yb) + term(xo, ya) + term(xo, yb)
        s += r'\draw[->] (%.3f,%.3f) -- (%.3f,%.3f);' % (xo, yb + 0.15, xo, ya - 0.15)
        s += r'\node[anchor=west] at (%.3f,%.3f) {%s};' % (xo + 0.1, (ya + yb) / 2, vlab)
        if xy:
            s += r'\node[anchor=south] at (%.3f,%.3f) {X};' % (xo, ya + 0.08) + r'\node[anchor=north] at (%.3f,%.3f) {Y};' % (xo, yb - 0.08)
    if vm:
        ya, yb = (m, 0) if vm == 'bot' else (h, m)
        s += W((X, ya), (xo, ya)) + W((X, yb), (xo, yb)) + dot(X, ya) + dot(X, yb)
        s += el((xo, ya), (xo, yb), 'V')
    if load:
        s += W((X, m), (xo, m)) + W((X, 0), (xo, 0)) + dot(X, m) + dot(X, 0)
        s += el((xo, m), (xo, 0), load[0], load[1], 'right')
    return s + END


def bridge(lt, lb, rt, rb, cell='', h=3.6, labs=('P', 'Q')):
    """兩組分壓器並聯；伏特計接在兩個中點之間。"""
    m = h / 2
    xa, xb = 2.2, 5.6
    s = PIC + battery_v(0, 0, h, cell)
    s += W((0, h), (xb, h)) + W((0, 0), (xb, 0)) + dot(xa, h) + dot(xa, 0)
    s += el((xa, h), (xa, m), lt[0], lt[1], 'left') + el((xa, m), (xa, 0), lb[0], lb[1], 'left')
    s += el((xb, h), (xb, m), rt[0], rt[1], 'right', 'ur') + el((xb, m), (xb, 0), rb[0], rb[1], 'right', 'ur')
    s += el((xa, m), (xb, m), 'V') + dot(xa, m) + dot(xb, m)
    if labs:
        s += r'\node[anchor=south east,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xa, m, labs[0])
        s += r'\node[anchor=south west,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xb, m, labs[1])
    return s + END


def chain(labs, cell='', taps='PQRS', step=1.5):
    """直立串聯多個電阻器，各接點標字母。"""
    n = len(labs)
    h = step * n
    X = 2.4
    s = PIC + battery_v(0, 0, h, cell) + W((0, h), (X, h)) + W((X, 0), (0, 0))
    for i, lab in enumerate(labs):
        s += el((X, h - i * step), (X, h - (i + 1) * step), 'R', lab, 'left')
    for i in range(n + 1):
        y = h - i * step
        s += W((X, y), (X + 0.8, y)) + dot(X, y) + term(X + 0.8, y)
        s += r'\node[anchor=west] at (%.3f,%.3f) {%s};' % (X + 0.9, y, taps[i])
    return s + END


def potfig(cell='', frac=None, lab_track='', h=3.6, out=True, load=None):
    """可變電阻器（電阻軌）PQ 直立，滑動接頭 S；輸出接在 S 與 Q 之間。frac：S 距 Q 的比例。"""
    X = 2.4
    s = PIC + battery_v(0, 0, h, cell) + W((0, h), (X, h)) + W((X, 0), (0, 0))
    s += W((X, h), (X, h - 0.3)) + W((X, 0), (X, 0.3))
    s += r'\draw (%.3f,0.3) rectangle (%.3f,%.3f);' % (X - 0.16, X + 0.16, h - 0.3)
    s += r'\node[anchor=east] at (%.3f,%.3f) {P};' % (X - 0.2, h - 0.3) + r'\node[anchor=east] at (%.3f,0.3) {Q};' % (X - 0.2)
    if lab_track:
        s += r'\node[anchor=east] at (%.3f,%.3f) {%s};' % (X - 0.25, h / 2, lab_track)
    f = 0.55 if frac is None else frac
    ys = 0.3 + f * (h - 0.6)
    xo = 4.3
    s += r'\draw[->] (%.3f,%.3f) -- (%.3f,%.3f);' % (X + 0.9, ys, X + 0.2, ys)
    s += r'\node[anchor=south] at (%.3f,%.3f) {S};' % (X + 0.6, ys + 0.03)
    s += W((X + 0.9, ys), (xo, ys)) + W((X, 0), (xo, 0)) + dot(X, 0)
    if out:
        s += term(xo, ys) + term(xo, 0)
        s += r'\draw[->] (%.3f,0.15) -- (%.3f,%.3f);' % (xo, xo, ys - 0.15)
        s += r'\node[anchor=west] at (%.3f,%.3f) {%s};' % (xo + 0.1, ys / 2, VO)
    if load:
        s += el((xo, ys), (xo, 0), load[0], load[1], 'right')
    return s + END


def sp(ser, br, cell='', am=True, vm=None, W_=6.6, H=2.1):
    """電池在上；左邊安培計；下方：ser 元件串聯，再接 br 內兩條並聯支路（每條為元件列表）。
    vm：'ser' 伏特計跨串聯元件；'par' 跨並聯部分。"""
    xa, xb = 2.6, 5.6
    ys = (0.75, -0.75)
    s = PIC
    cx = W_ / 2
    s += W((0, H), (cx - 0.6, H)) + r'\draw (%.3f,%.3f) to[battery1] (%.3f,%.3f);' % (cx - 0.6, H, cx + 0.6, H) + W((cx + 0.6, H), (W_, H), (W_, 0), (xb, 0))
    if cell:
        s += r'\node[anchor=south] at (%.3f,%.3f) {%s};' % (cx, H + 0.35, cell)
    s += el((0, 0), (0, H), 'A') if am else W((0, 0), (0, H))
    s += W((0, 0), (0.3, 0)) + el((0.3, 0), (2.2, 0), ser[0], ser[1], 'above') + W((2.2, 0), (xa, 0))
    s += W((xa, ys[0]), (xa, ys[1])) + W((xb, ys[0]), (xb, ys[1])) + dot(xa, 0) + dot(xb, 0)
    for y, items, lp in ((ys[0], br[0], 'above'), (ys[1], br[1], 'below')):
        n = len(items)
        seg = (xb - xa) / n
        for i, it in enumerate(items):
            a, b = xa + i * seg, xa + (i + 1) * seg
            s += el((a, y), (b, y), it[0], it[1] if len(it) > 1 else '', lp, 'ul' if lp == 'above' else 'dl')
    if vm == 'ser':
        s += W((0.3, 0), (0.3, -1.5)) + el((0.3, -1.5), (2.2, -1.5), 'V') + W((2.2, -1.5), (2.2, 0)) + dot(0.3, 0) + dot(2.2, 0)
    if vm == 'par':
        s += W((xa, ys[1]), (xa, -2.1)) + el((xa, -2.1), (xb, -2.1), 'V') + W((xb, -2.1), (xb, ys[1])) + dot(xa, ys[1]) + dot(xb, ys[1])
    return s + END


def loop(items, cell='', am=True, vm=(), W_=None, H=2.1):
    """單迴路：電池在上，左邊安培計，下方串聯 items；vm：[(i, j)] 伏特計跨第 i 至 j-1 個元件。"""
    n = len(items)
    W_ = W_ or max(4.4, 2.0 * n + 1.0)
    seg = 2.0
    x0 = (W_ - seg * n) / 2
    cx = W_ / 2
    s = PIC
    s += W((0, H), (cx - 0.6, H)) + r'\draw (%.3f,%.3f) to[battery1] (%.3f,%.3f);' % (cx - 0.6, H, cx + 0.6, H) + W((cx + 0.6, H), (W_, H), (W_, 0))
    if cell:
        s += r'\node[anchor=south] at (%.3f,%.3f) {%s};' % (cx, H + 0.35, cell)
    s += el((0, 0), (0, H), 'A') if am else W((0, 0), (0, H))
    s += W((0, 0), (x0, 0)) + W((x0 + seg * n, 0), (W_, 0))
    for i, it in enumerate(items):
        s += el((x0 + seg * i, 0), (x0 + seg * (i + 1), 0), it[0], it[1] if len(it) > 1 else '', 'above')
    for (i, j) in vm:
        a, b = x0 + seg * i + 0.2, x0 + seg * j - 0.2
        s += W((a, 0), (a, -1.3)) + el((a, -1.3), (b, -1.3), 'V') + W((b, -1.3), (b, 0)) + dot(a, 0) + dot(b, 0)
    return s + END


def table(rows, hw=2.6, cw=1.25, rh=0.62):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    Ht = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -Ht)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -Ht)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def graph(xmax, ymax, nx, ny, xlab, ylab, curve, W_=6.0, H=4.0, minor=2, extra=''):
    """座標圖（正方形格）。curve：數據點列表。"""
    assert abs(W_ / nx - H / ny) < 1e-9, (W_ / nx, H / ny)
    sx, sy = W_ / xmax, H / ymax
    t = PIC
    for i in range(nx * minor + 1):
        t += r'\draw[gray!25,very thin] (%.3f,0) -- (%.3f,%.3f);' % (W_ * i / (nx * minor), W_ * i / (nx * minor), H)
    for j in range(ny * minor + 1):
        t += r'\draw[gray!25,very thin] (0,%.3f) -- (%.3f,%.3f);' % (H * j / (ny * minor), W_, H * j / (ny * minor))
    for i in range(nx + 1):
        t += r'\draw[gray!60,thin] (%.3f,0) -- (%.3f,%.3f);' % (W_ * i / nx, W_ * i / nx, H)
    for j in range(ny + 1):
        t += r'\draw[gray!60,thin] (0,%.3f) -- (%.3f,%.3f);' % (H * j / ny, W_, H * j / ny)
    t += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right] {%s};' % (W_ + 0.35, xlab)
    t += r'\draw[->,thick] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.35, ylab)
    for i in range(1, nx + 1):
        t += r'\node[below] at (%.3f,0) {\footnotesize %g};' % (W_ * i / nx, xmax * i / nx)
    for j in range(1, ny + 1):
        t += r'\node[left] at (0,%.3f) {\footnotesize %g};' % (H * j / ny, ymax * j / ny)
    t += r'\node[below left] at (0,0) {\footnotesize 0};'
    t += r'\draw[very thick] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % (x * sx, y * sy) for x, y in curve)
    return t + extra + END


def figs2(fz, fe):
    return {'fig_zh': fz, 'fig_en': fe}


# ---------------- MC / SQ / S helper ----------------
_LET = iter('BDACCABDADBCBCDADACBDBACCADBBDCADCABBCADDACBCABDBA')


def mc(diff, topic, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    letter = letter or next(_LET)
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


def ch(zh, en):
    """增加／減少組合選項。"""
    return (zh, en)


INC, DEC, UNC = ('增加', 'increases'), ('減少', 'decreases'), ('不變', 'remains unchanged')


def pair(a, b):
    return ('%s，%s' % (a[0], b[0]), '%s, %s' % (a[1], b[1]))


Q = []
NZ = '電池的內阻可略去不計。'
NE = 'The battery has negligible internal resistance.'
NZV = '電池的內阻可略去不計，電錶均為理想電錶。'
NEV = 'The battery has negligible internal resistance and the meters are ideal.'
TH_ZH = '熱敏電阻器的電阻隨溫度上升而減小。'
TH_EN = 'The resistance of the thermistor decreases as the temperature rises.'
LDR_ZH = '光敏電阻器 (LDR) 的電阻隨照射它的光的強度增加而減小。'
LDR_EN = 'The resistance of the light-dependent resistor (LDR) decreases as the intensity of light falling on it increases.'


# =====================================================================
# MC：分壓器（33 題）
# =====================================================================
T = 'divider'

# d1 基本分壓
E, R1, R2 = 12, 2.0, 4.0
Vo = E * R2 / (R1 + R2)
Q.append(mc(1, T,
    r'圖示一個由 %s 和 %s 電阻器組成的分壓器，接到 %d V 的電池。%s求輸出電壓 %s。' % (kO(R1), kO(R2), E, NZ, VO),
    r'The figure shows a potential divider made of a %s resistor and a %s resistor connected to a %d V battery. %s Find the output voltage %s.' % (kO(R1), kO(R2), E, NE, VO),
    U(Vo, 'V'), [U(E * R1 / (R1 + R2), 'V'), U(E / 2, 'V'), U(E * R1 / R2 / 2, 'V')],
    r'$V_\text{out}=\dfrac{R_2}{R_1+R_2}V=\dfrac{%s}{%s+%s}\times %d=%s$ V。%s V 是 %s 電阻器兩端的電壓；%s V 是以為兩個電阻器平分電壓。'
    % (sf(R2), sf(R1), sf(R2), E, sf(Vo), sf(E * R1 / (R1 + R2)), kO(R1), sf(E / 2)),
    r'$V_\text{out}=\dfrac{R_2}{R_1+R_2}V=\dfrac{%s}{%s+%s}\times %d=%s$ V. %s V is the voltage across the %s resistor; %s V assumes the two resistors share the voltage equally.'
    % (sf(R2), sf(R1), sf(R2), E, sf(Vo), sf(E * R1 / (R1 + R2)), kO(R1), sf(E / 2)),
    fig=dv(('R', kO(R1)), ('R', kO(R2)), '%d V' % E, out='bot')))

# d2 熱敏電阻器在上，溫度上升
Q.append(mc(1, T,
    r'圖示一個熱敏電阻器 T 與固定電阻器 R 串聯，接到一個電池。%s%s若 T 的溫度上升，電路中的電流和輸出電壓 %s 會怎樣改變？' % (NZ, TH_ZH, VO),
    r'The figure shows a thermistor T connected in series with a fixed resistor R and a battery. %s %s If the temperature of T rises, how do the current in the circuit and the output voltage %s change?' % (NE, TH_EN, VO),
    pair(INC, INC), [pair(INC, DEC), pair(DEC, INC), pair(DEC, DEC)],
    r'溫度上升，T 的電阻減小，總電阻減小，所以電流增加。R 不變而電流增加，R 兩端的電壓 $V_\text{out}=IR$ 增加（亦可想成 T 分得的電壓減少）。選「電流增加，%s 減少」是誤以為輸出接在 T 兩端。' % VO,
    r'As the temperature rises, the resistance of T decreases, so the total resistance decreases and the current increases. R is fixed, so $V_\text{out}=IR$ across R increases (T takes a smaller share of the voltage). Choosing “current increases, %s decreases” wrongly takes the output across T.' % VO,
    fig=dv(('th', 'T'), ('R', 'R'), out='bot')))
Q[-1]['zh'] = Q[-1]['zh'].replace('會怎樣改變？', '會怎樣改變？（選項次序：電流，%s）' % VO)
Q[-1]['en'] = Q[-1]['en'].replace('change?', 'change? (Options are given as: current, %s)' % VO)

# d3 LDR 在下，光變強
Q.append(mc(1, T,
    r'圖示一個光敏電阻器 (LDR) 與固定電阻器 R 串聯，輸出電壓 %s 取自 LDR 兩端。%s%s照射 LDR 的光變強時，LDR 的電阻和 %s 會怎樣改變？（選項次序：LDR 的電阻，%s）' % (VO, NZ, LDR_ZH, VO, VO),
    r'The figure shows a light-dependent resistor (LDR) connected in series with a fixed resistor R. The output voltage %s is taken across the LDR. %s %s When the light falling on the LDR becomes brighter, how do the resistance of the LDR and %s change? (Options are given as: resistance of LDR, %s)' % (VO, NE, LDR_EN, VO, VO),
    pair(DEC, DEC), [pair(DEC, INC), pair(INC, DEC), pair(INC, INC)],
    r'光變強，LDR 的電阻減小。在分壓器中，電阻較小的部分分得較少電壓，所以 LDR 兩端的 $V_\text{out}$ 減少，R 兩端的電壓則增加。',
    r'Brighter light lowers the resistance of the LDR. In a potential divider a smaller resistance takes a smaller share of the voltage, so $V_\text{out}$ across the LDR decreases while the voltage across R increases.',
    fig=dv(('R', 'R'), ('ldr', 'LDR'), out='bot')))

# d4 判斷句
Q.append(mc(1, T,
    r'以下哪些陳述是正確的？\par (1) 溫度上升時，熱敏電阻器的電阻減小。\par (2) 照射光敏電阻器的光變強時，它的電阻減小。\par (3) 在由兩個電阻器組成的分壓器中，電阻較大的電阻器兩端的電壓較小。',
    r'Which of the following statements is/are correct? \par (1) The resistance of a thermistor decreases when its temperature rises. \par (2) The resistance of a light-dependent resistor decreases when the light falling on it becomes brighter. \par (3) In a potential divider made of two resistors, the voltage across the larger resistor is smaller.',
    st('12'), [st('1'), st('13'), st('123')],
    r'(1)、(2) 正確（本課程所用的熱敏電阻器電阻隨溫度上升而減小）。(3) 錯：串聯電阻器的電流相同，$V=IR$，電阻較大者分得的電壓較大。',
    r'(1) and (2) are correct (the thermistors in this course have resistance decreasing with temperature). (3) is wrong: the resistors carry the same current, so by $V=IR$ the larger resistor takes the larger voltage.'))

# d5 求 R2
E, R1, Vo = 9.0, 12, 3.0
R2 = R1 * Vo / (E - Vo)
Q.append(mc(1, T,
    r'一個分壓器由電阻器 $R_1=%d$ k$\Omega$ 和 $R_2$ 串聯組成，接到 %s V 的電池。%s$R_2$ 兩端的電壓為 %s V。求 $R_2$。' % (R1, sf(E), NZ, sf(Vo)),
    r'A potential divider consists of resistors $R_1=%d$ k$\Omega$ and $R_2$ in series, connected to a %s V battery. %s The voltage across $R_2$ is %s V. Find $R_2$.' % (R1, sf(E), NE, sf(Vo)),
    kO(R2), [kO(R1 * Vo / E), kO(R1 * (E - Vo) / Vo), kO(R1 + R2)],
    r'$R_1$ 兩端的電壓 $=%s-%s=%s$ V。電流相同，$\dfrac{R_2}{R_1}=\dfrac{%s}{%s}$，$R_2=$ %s k$\Omega$。%s k$\Omega$ 是把比例倒轉；%s k$\Omega$ 是用了 $\dfrac{V_2}{V}R_1$；%s k$\Omega$ 是總電阻 $R_1+R_2$。'
    % (sf(E), sf(Vo), sf(E - Vo), sf(Vo), sf(E - Vo), sf(R2), sf(R1 * (E - Vo) / Vo), sf(R1 * Vo / E), sf(R1 + R2)),
    r'Voltage across $R_1$ $=%s-%s=%s$ V. Same current, so $\dfrac{R_2}{R_1}=\dfrac{%s}{%s}$ and $R_2=$ %s k$\Omega$. %s k$\Omega$ inverts the ratio; %s k$\Omega$ uses $\dfrac{V_2}{V}R_1$; %s k$\Omega$ is the total resistance $R_1+R_2$.'
    % (sf(E), sf(Vo), sf(E - Vo), sf(Vo), sf(E - Vo), sf(R2), sf(R1 * (E - Vo) / Vo), sf(R1 * Vo / E), sf(R1 + R2))))

# d6 三個相同電阻器
E = 9.0
Q.append(mc(1, T,
    r'三個相同的電阻器串聯，接到 %s V 的電池。%s其中兩個電阻器兩端的總電壓是多少？' % (sf(E), NZ),
    r'Three identical resistors are connected in series to a %s V battery. %s What is the total voltage across two of the resistors?' % (sf(E), NE),
    U(E * 2 / 3, 'V'), [U(E / 3, 'V'), U(E / 2, 'V'), U(E, 'V')],
    r'三個電阻器平分電壓，每個 $%s\div3=%s$ V，兩個共 %s V。%s V 只是一個電阻器的電壓；%s V 是誤以為兩部分平分電壓。'
    % (sf(E), sf(E / 3), sf(E * 2 / 3), sf(E / 3), sf(E / 2)),
    r'The three resistors share the voltage equally, $%s\div3=%s$ V each, so two of them have %s V. %s V is for one resistor only; %s V wrongly splits the voltage into two equal parts.'
    % (sf(E), sf(E / 3), sf(E * 2 / 3), sf(E / 3), sf(E / 2))))

# d7 增加 V_out 的方法
Q.append(mc(1, T,
    r'圖示一個由電阻器 $R_1$ 和 $R_2$ 組成的分壓器，輸出電壓 %s 取自 $R_2$ 兩端。%s以下哪些改動會令 %s 增加？\par (1) 增大 $R_2$ \par (2) 增大 $R_1$ \par (3) 換用電壓較高的電池' % (VO, NZ, VO),
    r'The figure shows a potential divider made of resistors $R_1$ and $R_2$. The output voltage %s is taken across $R_2$. %s Which of the following changes would increase %s? \par (1) increasing $R_2$ \par (2) increasing $R_1$ \par (3) using a battery of higher voltage' % (VO, NE, VO),
    st('13'), [st('1'), st('2'), st('23')],
    r'$V_\text{out}=\dfrac{R_2}{R_1+R_2}V$。增大 $R_2$ 令比例 $\dfrac{R_2}{R_1+R_2}$ 增加；增大 $V$ 令 $V_\text{out}$ 按比例增加；增大 $R_1$ 反而令 $R_2$ 分得的電壓減少。',
    r'$V_\text{out}=\dfrac{R_2}{R_1+R_2}V$. Increasing $R_2$ raises the fraction $\dfrac{R_2}{R_1+R_2}$; increasing $V$ raises $V_\text{out}$ in proportion; increasing $R_1$ lowers the share taken by $R_2$.',
    fig=dv(('R', '$R_1$'), ('R', '$R_2$'), out='bot')))

# d8 泥土濕度感應器
Q.append(mc(1, T,
    r'一個泥土濕度感應器有兩支插入泥土的金屬探針，兩支探針之間泥土的電阻在泥土濕潤時較小，乾燥時較大。探針與一個固定電阻器 R 串聯，接到電池，輸出電壓 %s 取自 R 兩端。泥土變乾時，%s 會怎樣？' % (VO, VO),
    r'A soil moisture sensor has two metal probes pushed into the soil. The resistance of the soil between the probes is small when the soil is wet and large when it is dry. The probes are connected in series with a fixed resistor R and a battery, and the output voltage %s is taken across R. What happens to %s when the soil becomes dry?' % (VO, VO),
    ('減少', 'It decreases.'), [('增加', 'It increases.'), ('不變', 'It remains unchanged.'), ('先增加後減少', 'It first increases and then decreases.')],
    r'泥土變乾，探針之間的電阻增加，總電阻增加，電流減少，所以固定電阻器 R 兩端的 $V_\text{out}=IR$ 減少（探針分得較多電壓）。',
    r'As the soil dries, the resistance between the probes increases, the total resistance increases and the current falls, so $V_\text{out}=IR$ across the fixed resistor R decreases (the probes take a larger share).'))

# d9 對調兩個電阻器
E, Ra, Rb = 6.0, 2.0, 1.0
V0 = E * Rb / (Ra + Rb)
V1 = E * Ra / (Ra + Rb)
Q.append(mc(1, T,
    r'一個分壓器由上方的 %s 電阻器和下方的 %s 電阻器組成，接到 %s V 的電池，輸出電壓 %s 取自下方電阻器兩端，讀數為 %s V。%s若把兩個電阻器的位置對調，%s 變為多少？' % (kO(Ra), kO(Rb), sf(E), VO, sf(V0), NZ, VO),
    r'A potential divider consists of a %s resistor at the top and a %s resistor at the bottom, connected to a %s V battery. The output voltage %s is taken across the bottom resistor and is %s V. %s If the two resistors are interchanged, what does %s become?' % (kO(Ra), kO(Rb), sf(E), VO, sf(V0), NE, VO),
    U(V1, 'V'), [U(V0, 'V'), U(E / 2, 'V'), U(E, 'V')],
    r'對調後下方是 %s，$V_\text{out}=\dfrac{%s}{%s+%s}\times%s=%s$ V。總電阻和電流不變，但輸出所跨的電阻改變了。'
    % (kO(Ra), sf(Ra), sf(Ra), sf(Rb), sf(E), sf(V1)),
    r'After the interchange the bottom resistor is %s: $V_\text{out}=\dfrac{%s}{%s+%s}\times%s=%s$ V. The total resistance and the current are unchanged, but the output is now across a different resistor.'
    % (kO(Ra), sf(Ra), sf(Ra), sf(Rb), sf(E), sf(V1)),
    fig=dv(('R', kO(Ra)), ('R', kO(Rb)), '%s V' % sf(E), out='bot')))

# d10 熱敏電阻器兩端電壓
E, Rt, R = 4.5, 3.0, 6.0
Vt = E * Rt / (Rt + R)
Q.append(mc(1, T,
    r'在某溫度下，一個熱敏電阻器的電阻為 %s。它與一個 %s 的電阻器串聯，接到 %s V 的電池。%s求熱敏電阻器兩端的電壓。' % (kO(Rt), kO(R), sf(E), NZ),
    r'At a certain temperature, the resistance of a thermistor is %s. It is connected in series with a %s resistor and a %s V battery. %s Find the voltage across the thermistor.' % (kO(Rt), kO(R), sf(E), NE),
    U(Vt, 'V'), [U(E / R, 'V'), U(E - Vt, 'V'), U(E * R / Rt, 'V')],
    r'$V_T=\dfrac{%s}{%s+%s}\times%s=%s$ V。%s V 是 %s 電阻器兩端的電壓；%s V 是把電阻比當作 $\dfrac{%s}{%s}$ 乘以電池電壓。'
    % (sf(Rt), sf(Rt), sf(R), sf(E), sf(Vt), sf(E - Vt), kO(R), sf(E * R / Rt), sf(R), sf(Rt)),
    r'$V_T=\dfrac{%s}{%s+%s}\times%s=%s$ V. %s V is the voltage across the %s resistor; %s V multiplies the battery voltage by $\dfrac{%s}{%s}$.'
    % (sf(Rt), sf(Rt), sf(R), sf(E), sf(Vt), sf(E - Vt), kO(R), sf(E * R / Rt), sf(R), sf(Rt))))

# d11 可變電阻器範圍
E, Rf, Rv = 9.0, 3.0, 15
vmin = E * Rf / (Rf + Rv)
Q.append(mc(2, T,
    r'在圖示的分壓器中，上方是可變電阻器，其電阻可由 0 調至 %d k$\Omega$；下方是 %s 的固定電阻器，輸出電壓 %s 取自固定電阻器兩端。%s %s 的可調範圍是多少？' % (Rv, kO(Rf), VO, NZ, VO),
    r'In the potential divider shown, the upper component is a variable resistor whose resistance can be adjusted from 0 to %d k$\Omega$; the lower one is a %s fixed resistor. The output voltage %s is taken across the fixed resistor. %s What is the range of %s?' % (Rv, kO(Rf), VO, NE, VO),
    ('%s V 至 %s V' % (sf(vmin), sf(E)), '%s V to %s V' % (sf(vmin), sf(E))),
    [('0 至 %s V' % sf(E), '0 to %s V' % sf(E)), ('0 至 %s V' % sf(E - vmin), '0 to %s V' % sf(E - vmin)),
     ('%s V 至 %s V' % (sf(vmin), sf(E - vmin)), '%s V to %s V' % (sf(vmin), sf(E - vmin)))],
    r'可變電阻器為 0 時，全部電壓都在固定電阻器上，$V_\text{out}=%s$ V；為 %d k$\Omega$ 時，$V_\text{out}=\dfrac{%s}{%s+%d}\times%s=%s$ V。$V_\text{out}$ 不會降至 0，因為固定電阻器總有電流通過。'
    % (sf(E), Rv, sf(Rf), sf(Rf), Rv, sf(E), sf(vmin)),
    r'With the variable resistor at 0, the whole voltage is across the fixed resistor: $V_\text{out}=%s$ V. At %d k$\Omega$, $V_\text{out}=\dfrac{%s}{%s+%d}\times%s=%s$ V. $V_\text{out}$ never reaches 0 because current always flows through the fixed resistor.'
    % (sf(E), Rv, sf(Rf), sf(Rf), Rv, sf(E), sf(vmin)),
    fig=dv(('vR', ''), ('R', kO(Rf)), '%s V' % sf(E), out='bot')))

# d12 熱敏電阻器在下，60 °C
E, R, R20, R60 = 6.0, 5.0, 10, 2.0
V60 = E * R60 / (R + R60)
Q.append(mc(2, T,
    r'在圖示的電路中，熱敏電阻器 T 與 %s 的電阻器串聯，接到 %s V 的電池，輸出電壓 %s 取自 T 兩端。%sT 在 20 °C 時的電阻為 %d k$\Omega$，在 60 °C 時為 %s。求 60 °C 時的 %s。' % (kO(R), sf(E), VO, NZ, R20, kO(R60), VO),
    r'In the circuit shown, a thermistor T is connected in series with a %s resistor and a %s V battery. The output voltage %s is taken across T. %s The resistance of T is %d k$\Omega$ at 20 °C and %s at 60 °C. Find %s at 60 °C.' % (kO(R), sf(E), VO, NE, R20, kO(R60), VO),
    U(V60, 'V'), [U(E * R20 / (R + R20), 'V'), U(E - V60, 'V'), U(E * R60 / R, 'V')],
    r'$V_\text{out}=\dfrac{%s}{%s+%s}\times%s=%s$ V。%s V 是 20 °C 時的值；%s V 是 %s 電阻器兩端的電壓；%s V 漏了在分母加上 T 的電阻。'
    % (sf(R60), sf(R), sf(R60), sf(E), sf(V60), sf(E * R20 / (R + R20)), sf(E - V60), kO(R), sf(E * R60 / R)),
    r'$V_\text{out}=\dfrac{%s}{%s+%s}\times%s=%s$ V. %s V is the value at 20 °C; %s V is the voltage across the %s resistor; %s V leaves out the resistance of T in the denominator.'
    % (sf(R60), sf(R), sf(R60), sf(E), sf(V60), sf(E * R20 / (R + R20)), sf(E - V60), kO(R), sf(E * R60 / R)),
    fig=dv(('R', kO(R)), ('th', 'T'), '%s V' % sf(E), out='bot')))

# d13 LDR 由暗至亮（輸出在固定電阻器）
E, R, Rd, Rl = 9.0, 10, 200, 1.0
Vd, Vl = E * R / (R + Rd), E * R / (R + Rl)
Q.append(mc(2, T,
    r'一個光敏電阻器 (LDR) 與 %d k$\Omega$ 的固定電阻器串聯，接到 %s V 的電池，輸出電壓 %s 取自固定電阻器兩端。%sLDR 在黑暗中的電阻為 %d k$\Omega$，在明亮的光下為 %s。由黑暗變為明亮時，%s 怎樣改變？' % (R, sf(E), VO, NZ, Rd, kO(Rl), VO),
    r'A light-dependent resistor (LDR) is connected in series with a %d k$\Omega$ fixed resistor and a %s V battery. The output voltage %s is taken across the fixed resistor. %s The resistance of the LDR is %d k$\Omega$ in the dark and %s in bright light. How does %s change when it changes from dark to bright?' % (R, sf(E), VO, NE, Rd, kO(Rl), VO),
    ('由 %s V 增至 %s V' % (sf(Vd), sf(Vl)), 'It increases from %s V to %s V.' % (sf(Vd), sf(Vl))),
    [('由 %s V 減至 %s V' % (sf(Vl), sf(Vd)), 'It decreases from %s V to %s V.' % (sf(Vl), sf(Vd))),
     ('由 %s V 減至 %s V' % (sf(E - Vd), sf(E - Vl)), 'It decreases from %s V to %s V.' % (sf(E - Vd), sf(E - Vl))),
     ('由 %s V 增至 %s V' % (sf(E * R / Rd), sf(E)), 'It increases from %s V to %s V.' % (sf(E * R / Rd), sf(E)))],
    r'黑暗：$V_\text{out}=\dfrac{%d}{%d+%d}\times%s=%s$ V；明亮：$V_\text{out}=\dfrac{%d}{%d+%s}\times%s=%s$ V。光變強，LDR 電阻減小，固定電阻器分得較多電壓。「由 %s V 減至 %s V」是 LDR 兩端的電壓。'
    % (R, R, Rd, sf(E), sf(Vd), R, R, sf(Rl), sf(E), sf(Vl), sf(E - Vd), sf(E - Vl)),
    r'Dark: $V_\text{out}=\dfrac{%d}{%d+%d}\times%s=%s$ V; bright: $V_\text{out}=\dfrac{%d}{%d+%s}\times%s=%s$ V. Brighter light lowers the LDR’s resistance, so the fixed resistor takes a larger share. “Decreases from %s V to %s V” describes the voltage across the LDR.'
    % (R, R, Rd, sf(E), sf(Vd), R, R, sf(Rl), sf(E), sf(Vl), sf(E - Vd), sf(E - Vl))))

# d14 霜凍警報：求固定電阻
E, Rt, Vt = 9.0, 15, 6.0
R = Rt * (E - Vt) / Vt
Q.append(mc(2, T,
    r'一個霜凍警報器的感應電路由固定電阻器 R 和熱敏電阻器 T 串聯組成，接到 %s V 的電池。%s%s當 T 兩端的電壓升至 %s V 時，警報器便會響起（通過警報器的電流可略）。T 在 0 °C 時的電阻為 %d k$\Omega$。要令警報器在 0 °C 時剛好響起，R 應是多少？' % (sf(E), NZ, TH_ZH, sf(Vt), Rt),
    r'The sensing circuit of a frost alarm consists of a fixed resistor R and a thermistor T in series, connected to a %s V battery. %s %s The alarm sounds when the voltage across T rises to %s V (the current through the alarm is negligible). The resistance of T at 0 °C is %d k$\Omega$. What should R be so that the alarm just sounds at 0 °C?' % (sf(E), NE, TH_EN, sf(Vt), Rt),
    kO(R), [kO(Rt * (E - Vt) / E), kO(Rt * Vt / E), kO(Rt * Vt / (E - Vt))],
    r'R 兩端的電壓 $=%s-%s=%s$ V。$\dfrac{R}{%d}=\dfrac{%s}{%s}$，$R=%s$ k$\Omega$。%s k$\Omega$ 是把電壓比倒轉；%s k$\Omega$ 是用了 $\dfrac{V_T}{V}$ 乘以 T 的電阻。'
    % (sf(E), sf(Vt), sf(E - Vt), Rt, sf(E - Vt), sf(Vt), sf(R), sf(Rt * Vt / (E - Vt)), sf(Rt * Vt / E)),
    r'Voltage across R $=%s-%s=%s$ V. $\dfrac{R}{%d}=\dfrac{%s}{%s}$, so $R=%s$ k$\Omega$. %s k$\Omega$ inverts the voltage ratio; %s k$\Omega$ multiplies the resistance of T by $\dfrac{V_T}{V}$.'
    % (sf(E), sf(Vt), sf(E - Vt), Rt, sf(E - Vt), sf(Vt), sf(R), sf(Rt * Vt / (E - Vt)), sf(Rt * Vt / E))))

# d15 負載效應
E, R1, R2, RL = 10, 20, 20, 5.0
Rp = R2 * RL / (R2 + RL)
V = E * Rp / (R1 + Rp)
Q.append(mc(2, T,
    r'圖示一個由兩個 %d k$\Omega$ 電阻器組成的分壓器，接到 %d V 的電池。%s把一個電阻為 %s 的裝置接在下方電阻器的兩端。裝置兩端的電壓是多少？' % (R1, E, NZ, kO(RL)),
    r'The figure shows a potential divider made of two %d k$\Omega$ resistors connected to a %d V battery. %s A device of resistance %s is connected across the lower resistor. What is the voltage across the device?' % (R1, E, NE, kO(RL)),
    U(V, 'V'), [U(E / 2, 'V'), U(E * RL / (R1 + RL), 'V'), U(E - V, 'V')],
    r'下方並聯電阻 $=\dfrac{%d\times%s}{%d+%s}=%s$ k$\Omega$，$V=\dfrac{%s}{%d+%s}\times%d=%s$ V。%s V 是沒有接裝置時的輸出；%s V 是漏了下方的 %d k$\Omega$ 電阻器；%s V 是上方電阻器的電壓。'
    % (R2, sf(RL), R2, sf(RL), sf(Rp), sf(Rp), R1, sf(Rp), E, sf(V), sf(E / 2), sf(E * RL / (R1 + RL)), R2, sf(E - V)),
    r'Lower parallel resistance $=\dfrac{%d\times%s}{%d+%s}=%s$ k$\Omega$; $V=\dfrac{%s}{%d+%s}\times%d=%s$ V. %s V is the output with no device; %s V leaves out the lower %d k$\Omega$ resistor; %s V is the voltage across the upper resistor.'
    % (R2, sf(RL), R2, sf(RL), sf(Rp), sf(Rp), R1, sf(Rp), E, sf(V), sf(E / 2), sf(E * RL / (R1 + RL)), R2, sf(E - V)),
    **figs2(dv(('R', '%d k$\\Omega$' % R1), ('R', '%d k$\\Omega$' % R2), '%d V' % E, load=('R', '裝置 ' + kO(RL))),
            dv(('R', '%d k$\\Omega$' % R1), ('R', '%d k$\\Omega$' % R2), '%d V' % E, load=('R', 'device ' + kO(RL))))))

# d16 判斷句：輸出在熱敏電阻器兩端
Q.append(mc(2, T,
    r'在圖示的電路中，輸出電壓 %s 取自熱敏電阻器 T 兩端。%s%s當 T 的溫度上升時，以下哪些陳述是正確的？\par (1) 電路中的電流增加。\par (2) 固定電阻器 R 兩端的電壓增加。\par (3) %s 增加。' % (VO, NZ, TH_ZH, VO),
    r'In the circuit shown, the output voltage %s is taken across the thermistor T. %s %s When the temperature of T rises, which of the following statements is/are correct? \par (1) The current in the circuit increases. \par (2) The voltage across the fixed resistor R increases. \par (3) %s increases.' % (VO, NE, TH_EN, VO),
    st('12'), [st('1'), st('3'), st('123')],
    r'T 的電阻減小，總電阻減小，電流增加，(1) 正確；R 兩端電壓 $IR$ 增加，(2) 正確；電池電壓不變，T 兩端的電壓 $=V-IR$ 減少，(3) 錯。',
    r'The resistance of T decreases, so the total resistance falls and the current rises: (1) correct. The voltage $IR$ across R increases: (2) correct. The battery voltage is fixed, so the voltage across T, $V-IR$, decreases: (3) wrong.',
    fig=dv(('R', 'R'), ('th', 'T'), out='bot')))

# d17 由 V_out 求 LDR 電阻
E, R, Vo = 6.0, 4.0, 4.0
Rl = R * (E - Vo) / Vo
Q.append(mc(2, T,
    r'一個光度計的感應電路由光敏電阻器 (LDR) 和 %s 的固定電阻器串聯組成，接到 %s V 的電池。%s在某光度下，固定電阻器兩端的電壓為 %s V。求此時 LDR 的電阻。' % (kO(R), sf(E), NZ, sf(Vo)),
    r'The sensing circuit of a light meter consists of a light-dependent resistor (LDR) and a %s fixed resistor in series, connected to a %s V battery. %s At a certain light level, the voltage across the fixed resistor is %s V. Find the resistance of the LDR at that moment.' % (kO(R), sf(E), NE, sf(Vo)),
    kO(Rl), [kO(R * Vo / (E - Vo)), kO(R * Vo / E), kO(R * (E - Vo) / E)],
    r'LDR 兩端電壓 $=%s-%s=%s$ V。$\dfrac{R_\text{LDR}}{%s}=\dfrac{%s}{%s}$，$R_\text{LDR}=%s$ k$\Omega$。%s k$\Omega$ 是比例倒轉；其餘兩項是把某部分電壓除以電池電壓而非除以另一部分電壓。'
    % (sf(E), sf(Vo), sf(E - Vo), sf(R), sf(E - Vo), sf(Vo), sf(Rl), sf(R * Vo / (E - Vo))),
    r'Voltage across LDR $=%s-%s=%s$ V. $\dfrac{R_\text{LDR}}{%s}=\dfrac{%s}{%s}$, so $R_\text{LDR}=%s$ k$\Omega$. %s k$\Omega$ inverts the ratio; the other two divide a voltage by the battery voltage instead of by the other voltage.'
    % (sf(E), sf(Vo), sf(E - Vo), sf(R), sf(E - Vo), sf(Vo), sf(Rl), sf(R * Vo / (E - Vo)))))

# d18 電橋：伏特計讀數
E = 10
lt, lb, rt, rb = 2.0, 8.0, 5.0, 5.0
VP, VQ = E * lb / (lt + lb), E * rb / (rt + rb)
Q.append(mc(2, T,
    r'在圖示的電路中，兩組分壓器並聯，接到 %d V 的電池。%s伏特計接在 P 和 Q 之間。伏特計的讀數是多少？' % (E, NZV),
    r'In the circuit shown, two potential dividers are connected in parallel to a %d V battery. %s The voltmeter is connected between P and Q. What is the reading of the voltmeter?' % (E, NEV),
    U(VP - VQ, 'V'), ['0 V', U(E * lt / (lt + lb), 'V'), U(VQ, 'V')],
    r'左邊下方電阻器的電壓 $=\dfrac{%s}{%s+%s}\times%d=%s$ V；右邊下方 $=\dfrac{%s}{%s+%s}\times%d=%s$ V。伏特計讀數為兩者之差 $=%s$ V。'
    % (sf(lb), sf(lt), sf(lb), E, sf(VP), sf(rb), sf(rt), sf(rb), E, sf(VQ), sf(VP - VQ)),
    r'Voltage across the lower left resistor $=\dfrac{%s}{%s+%s}\times%d=%s$ V; lower right $=\dfrac{%s}{%s+%s}\times%d=%s$ V. The voltmeter reads the difference, %s V.'
    % (sf(lb), sf(lt), sf(lb), E, sf(VP), sf(rb), sf(rt), sf(rb), E, sf(VQ), sf(VP - VQ)),
    fig=bridge(('R', kO(lt)), ('R', kO(lb)), ('R', kO(rt)), ('R', kO(rb)), '%d V' % E)))

# d19 電橋平衡求熱敏電阻
E = 6.0
lt, lb, rt = 4.0, 8.0, 3.0
Rt = rt * lb / lt
Q.append(mc(2, T,
    r'在圖示的電路中，左邊是 %s 和 %s 的電阻器，右邊是 %s 的電阻器和熱敏電阻器 T，接到 %s V 的電池。%s在某溫度下，P 和 Q 之間的伏特計讀數為零。求此時 T 的電阻。' % (kO(lt), kO(lb), kO(rt), sf(E), NZV),
    r'In the circuit shown, the left branch has resistors of %s and %s, and the right branch has a %s resistor and a thermistor T, connected to a %s V battery. %s At a certain temperature the voltmeter between P and Q reads zero. Find the resistance of T.' % (kO(lt), kO(lb), kO(rt), sf(E), NEV),
    kO(Rt), [kO(rt * lt / lb), kO(rt), kO(lb + lt - rt)],
    r'讀數為零即兩邊下方的電壓相等，電阻比亦相等：$\dfrac{R_T}{%s}=\dfrac{%s}{%s}$，$R_T=%s$ k$\Omega$。%s k$\Omega$ 是比例倒轉；%s k$\Omega$ 是誤以為兩邊電阻要相同；%s k$\Omega$ 是誤以為兩邊總電阻要相同。'
    % (sf(rt), sf(lb), sf(lt), sf(Rt), sf(rt * lt / lb), sf(rt), sf(lb + lt - rt)),
    r'A zero reading means the voltages across the two lower parts are equal, so the resistance ratios are equal: $\dfrac{R_T}{%s}=\dfrac{%s}{%s}$, $R_T=%s$ k$\Omega$. %s k$\Omega$ inverts the ratio; %s k$\Omega$ assumes the two resistors in the right branch must be equal; %s k$\Omega$ assumes the two branches must have equal total resistance.'
    % (sf(rt), sf(lb), sf(lt), sf(Rt), sf(rt * lt / lb), sf(rt), sf(lb + lt - rt)),
    fig=bridge(('R', kO(lt)), ('R', kO(lb)), ('R', kO(rt)), ('th', 'T'), '%s V' % sf(E))))

# d20 均勻電阻軌
E, L, x = 6.0, 100, 30
Vx = E * x / L
Q.append(mc(2, T,
    r'圖示一條長 %d cm 的均勻電阻軌 PQ 接到 %s V 的電池，用作分壓器。%s滑動接頭 S 與 Q 相距 %d cm。輸出電壓 %s（S 與 Q 之間）是多少？（輸出端沒有接上任何東西。）' % (L, sf(E), NZ, x, VO),
    r'The figure shows a uniform resistance track PQ of length %d cm connected to a %s V battery and used as a potential divider. %s The sliding contact S is %d cm from Q. What is the output voltage %s (between S and Q)? (Nothing is connected to the output.)' % (L, sf(E), NE, x, VO),
    U(Vx, 'V'), [U(E - Vx, 'V'), U(E * x / (L - x), 'V'), U(E / 2, 'V')],
    r'均勻電阻軌的電阻與長度成正比，$V_\text{out}=\dfrac{%d}{%d}\times%s=%s$ V。%s V 是 S 與 P 之間的電壓；%s V 是錯用了 $\dfrac{%d}{%d}$。'
    % (x, L, sf(E), sf(Vx), sf(E - Vx), sf(E * x / (L - x)), x, L - x),
    r'The resistance of a uniform track is proportional to length, so $V_\text{out}=\dfrac{%d}{%d}\times%s=%s$ V. %s V is the voltage between S and P; %s V wrongly uses $\dfrac{%d}{%d}$.'
    % (x, L, sf(E), sf(Vx), sf(E - Vx), sf(E * x / (L - x)), x, L - x),
    fig=potfig('%s V' % sf(E), x / L)))

# d21 自動車頭燈
E, R, Vth = 6.0, 10, 2.0
Rl = R * (E - Vth) / Vth
Q.append(mc(2, T,
    r'一輛汽車的自動車頭燈系統中，光敏電阻器 (LDR) 與 %d k$\Omega$ 的固定電阻器串聯，接到 %s V 的電源，輸出電壓取自固定電阻器兩端。%s當輸出電壓降至 %s V 或以下時，控制電路便會亮起車頭燈。%s當 LDR 的電阻增至多少時，車頭燈會亮起？' % (R, sf(E), LDR_ZH, sf(Vth), '電源的內阻可略去不計。'),
    r'In the automatic headlight system of a car, a light-dependent resistor (LDR) is connected in series with a %d k$\Omega$ fixed resistor and a %s V supply. The output voltage is taken across the fixed resistor. %s The control circuit switches on the headlights when the output voltage falls to %s V or below. %s At what resistance of the LDR are the headlights switched on?' % (R, sf(E), LDR_EN, sf(Vth), 'The supply has negligible internal resistance.'),
    kO(Rl), [kO(R * Vth / (E - Vth)), kO(R * (E - Vth) / E), kO(R * E / Vth)],
    r'LDR 兩端電壓 $=%s-%s=%s$ V，$\dfrac{R_\text{LDR}}{%d}=\dfrac{%s}{%s}$，$R_\text{LDR}=%s$ k$\Omega$。天色越暗，LDR 電阻越大，固定電阻器的電壓越小。%s k$\Omega$ 是比例倒轉；%s k$\Omega$ 是用了 $\dfrac{V}{V_\text{out}}R$（即總電阻）。'
    % (sf(E), sf(Vth), sf(E - Vth), R, sf(E - Vth), sf(Vth), sf(Rl), sf(R * Vth / (E - Vth)), sf(R * E / Vth)),
    r'Voltage across LDR $=%s-%s=%s$ V, $\dfrac{R_\text{LDR}}{%d}=\dfrac{%s}{%s}$, $R_\text{LDR}=%s$ k$\Omega$. The darker it is, the larger the LDR resistance and the smaller the voltage across the fixed resistor. %s k$\Omega$ inverts the ratio; %s k$\Omega$ uses $\dfrac{V}{V_\text{out}}R$ (the total resistance).'
    % (sf(E), sf(Vth), sf(E - Vth), R, sf(E - Vth), sf(Vth), sf(Rl), sf(R * Vth / (E - Vth)), sf(R * E / Vth))))

# d22 哪個電路在變暗時輸出增加
Q.append(mc(2, T,
    r'以下每個感應電路都由一個感應器與一個固定電阻器串聯組成，接到電池。%s%s哪一個電路的輸出電壓會在周圍變暗時增加？' % (TH_ZH, LDR_ZH),
    r'Each sensing circuit below consists of a sensor connected in series with a fixed resistor and a battery. %s %s Which circuit gives an output voltage that increases when the surroundings become darker?' % (TH_EN, LDR_EN),
    ('輸出取自光敏電阻器兩端', 'output taken across the LDR'),
    [('輸出取自與光敏電阻器串聯的固定電阻器兩端', 'output taken across the fixed resistor in series with an LDR'),
     ('輸出取自熱敏電阻器兩端', 'output taken across the thermistor'),
     ('輸出取自與熱敏電阻器串聯的固定電阻器兩端', 'output taken across the fixed resistor in series with a thermistor')],
    r'熱敏電阻器對光度沒有反應，所以只有 LDR 電路會隨光度改變。變暗時 LDR 的電阻增加，它分得的電壓增加，固定電阻器分得的電壓減少，所以輸出應取自 LDR 兩端。',
    r'A thermistor does not respond to light, so only the LDR circuits change with light level. When it gets darker the LDR’s resistance increases and its share of the voltage increases while the fixed resistor’s share decreases, so the output should be taken across the LDR.'))

# d24 比例求 R1
R2, ratio = 3.3, 0.25
R1 = R2 * (1 - ratio) / ratio
Q.append(mc(2, T,
    r'一個分壓器的輸出電壓 %s 取自 $R_2=$ %s k$\Omega$ 兩端，要求 %s 是輸入電壓的 $\dfrac{1}{4}$。上方電阻器 $R_1$ 應是多少？（輸出端沒有接上任何東西。）' % (VO, sf(R2), VO),
    r'The output voltage %s of a potential divider is taken across $R_2=$ %s k$\Omega$, and %s must be $\dfrac{1}{4}$ of the input voltage. What should the upper resistor $R_1$ be? (Nothing is connected to the output.)' % (VO, sf(R2), VO),
    kO(R1), [kO(R2 / ratio), kO(R2 / 3), kO(R2 * ratio)],
    r'$\dfrac{R_2}{R_1+R_2}=\dfrac{1}{4}$，所以 $R_1+R_2=4R_2$，$R_1=3R_2=%s$ k$\Omega$。%s k$\Omega$ 是總電阻 $4R_2$；%s k$\Omega$ 和 %s k$\Omega$ 是把比例倒轉。'
    % (sf(R1), sf(R2 / ratio), sf(R2 / 3), sf(R2 * ratio)),
    r'$\dfrac{R_2}{R_1+R_2}=\dfrac{1}{4}$, so $R_1+R_2=4R_2$ and $R_1=3R_2=%s$ k$\Omega$. %s k$\Omega$ is the total resistance $4R_2$; %s k$\Omega$ and %s k$\Omega$ invert the ratio.'
    % (sf(R1), sf(R2 / ratio), sf(R2 / 3), sf(R2 * ratio))))

# d26 分壓器中的電流
E, Rt, R = 9.0, 2.5, 2.0
I = E / (Rt + R)
Q.append(mc(2, T,
    r'一個熱敏電阻器與 %s 的電阻器串聯，接到 %s V 的電池。%s在某溫度下，熱敏電阻器的電阻為 %s。流經電路的電流是多少？' % (kO(R), sf(E), NZ, kO(Rt)),
    r'A thermistor is connected in series with a %s resistor and a %s V battery. %s At a certain temperature the resistance of the thermistor is %s. What is the current in the circuit?' % (kO(R), sf(E), NE, kO(Rt)),
    U(I, 'mA'), [U(E / Rt, 'mA'), U(E / R, 'mA'), U(E / (Rt * R / (Rt + R)), 'mA')],
    r'$I=\dfrac{%s}{(%s+%s)\times10^{3}}=%s\times10^{-3}$ A $=%s$ mA。%s mA 和 %s mA 只用了其中一個電阻；%s mA 是誤把兩者當作並聯。'
    % (sf(E), sf(Rt), sf(R), sf(I), sf(I), sf(E / Rt), sf(E / R), sf(E / (Rt * R / (Rt + R)))),
    r'$I=\dfrac{%s}{(%s+%s)\times10^{3}}=%s\times10^{-3}$ A $=%s$ mA. %s mA and %s mA use only one of the resistances; %s mA wrongly treats them as in parallel.'
    % (sf(E), sf(Rt), sf(R), sf(I), sf(I), sf(E / Rt), sf(E / R), sf(E / (Rt * R / (Rt + R))))))

# d27 LDR 輸出範圍
E, R, Rb, Rd = 5.0, 4.5, 0.50, 50
vb, vd = E * Rb / (R + Rb), E * Rd / (R + Rd)
Q.append(mc(2, T,
    r'在圖示的電路中，光敏電阻器 (LDR) 與 %s 的電阻器串聯，接到 %s V 的電池，輸出電壓 %s 取自 LDR 兩端。%sLDR 的電阻可由明亮時的 %s 變至黑暗時的 %d k$\Omega$。%s 的變化範圍是多少？' % (kO(R), sf(E), VO, NZ, kO(Rb), Rd, VO),
    r'In the circuit shown, a light-dependent resistor (LDR) is connected in series with a %s resistor and a %s V battery. The output voltage %s is taken across the LDR. %s The resistance of the LDR varies from %s in bright light to %d k$\Omega$ in the dark. What is the range of %s?' % (kO(R), sf(E), VO, NE, kO(Rb), Rd, VO),
    ('%s V 至 %s V' % (sf(vb), sf(vd)), '%s V to %s V' % (sf(vb), sf(vd))),
    [('%s V 至 %s V' % (sf(E - vd), sf(E - vb)), '%s V to %s V' % (sf(E - vd), sf(E - vb))),
     ('0 至 %s V' % sf(E), '0 to %s V' % sf(E)),
     ('%s V 至 %s V' % (sf(vb), sf(E)), '%s V to %s V' % (sf(vb), sf(E)))],
    r'明亮：$V_\text{out}=\dfrac{%s}{%s+%s}\times%s=%s$ V；黑暗：$V_\text{out}=\dfrac{%d}{%s+%d}\times%s=%s$ V。「%s V 至 %s V」是固定電阻器兩端的電壓範圍；LDR 的電阻有限，%s 達不到 %s V。'
    % (sf(Rb), sf(R), sf(Rb), sf(E), sf(vb), Rd, sf(R), Rd, sf(E), sf(vd), sf(E - vd), sf(E - vb), VO, sf(E)),
    r'Bright: $V_\text{out}=\dfrac{%s}{%s+%s}\times%s=%s$ V; dark: $V_\text{out}=\dfrac{%d}{%s+%d}\times%s=%s$ V. “%s V to %s V” is the range across the fixed resistor; the LDR’s resistance is finite, so %s cannot reach %s V.'
    % (sf(Rb), sf(R), sf(Rb), sf(E), sf(vb), Rd, sf(R), Rd, sf(E), sf(vd), sf(E - vd), sf(E - vb), VO, sf(E)),
    fig=dv(('R', kO(R)), ('ldr', 'LDR'), '%s V' % sf(E), out='bot')))

# d28 三個電阻器的分接點
E, ra, rb, rc = 9.0, 1.0, 3.0, 5.0
RT = ra + rb + rc
VQS = E * (rb + rc) / (ra + rb + rc)
Q.append(mc(2, T,
    r'圖示三個電阻器串聯，接到 %s V 的電池。%sQ 和 S 之間的電壓是多少？' % (sf(E), NZ),
    r'The figure shows three resistors in series connected to a %s V battery. %s What is the voltage between Q and S?' % (sf(E), NE),
    U(VQS, 'V'), [U(E * rb / (ra + rb + rc), 'V'), U(E * rc / (ra + rb + rc), 'V'), U(E * ra / (ra + rb + rc), 'V')],
    r'Q 和 S 之間是 %s 和 %s 兩個電阻器：$V=\dfrac{%s+%s}{%s+%s+%s}\times%s=%s$ V。%s V 是只計 %s 的電壓；%s V 是只計 %s；%s V 是 P 和 Q 之間的電壓。'
    % (kO(rb), kO(rc), sf(rb), sf(rc), sf(ra), sf(rb), sf(rc), sf(E), sf(VQS), sf(E * rb / RT), kO(rb), sf(E * rc / RT), kO(rc), sf(E * ra / RT)),
    r'Between Q and S are the %s and %s resistors: $V=\dfrac{%s+%s}{%s+%s+%s}\times%s=%s$ V. %s V counts only the %s resistor; %s V counts only the %s resistor; %s V is the voltage between P and Q.'
    % (kO(rb), kO(rc), sf(rb), sf(rc), sf(ra), sf(rb), sf(rc), sf(E), sf(VQS), sf(E * rb / RT), kO(rb), sf(E * rc / RT), kO(rc), sf(E * ra / RT)),
    fig=chain([kO(ra), kO(rb), kO(rc)], '%s V' % sf(E))))

# d29 乾手機
Q.append(mc(2, T,
    r'一部自動乾手機內，光源照射一個光敏電阻器 (LDR)。LDR 與固定電阻器 R 串聯，接到電池，輸出電壓取自 R 兩端。%s把手放在光源與 LDR 之間時，LDR 的電阻和輸出電壓會怎樣改變？（選項次序：LDR 的電阻，輸出電壓）' % LDR_ZH,
    r'In an automatic hand dryer, a light source shines on a light-dependent resistor (LDR). The LDR is connected in series with a fixed resistor R and a battery, and the output voltage is taken across R. %s When a hand is placed between the light source and the LDR, how do the resistance of the LDR and the output voltage change? (Options are given as: resistance of LDR, output voltage)' % LDR_EN,
    pair(INC, DEC), [pair(INC, INC), pair(DEC, INC), pair(DEC, DEC)],
    r'手擋住光，LDR 的光變弱，電阻增加；總電阻增加，電流減少，R 兩端的電壓 $IR$ 減少。',
    r'The hand blocks the light, so the LDR receives less light and its resistance increases; the total resistance increases, the current decreases and the voltage $IR$ across R decreases.'))

# d23 已併入 d30；以下難題
# d25 溫室加熱器：要在較高溫度啟動
Q.append(mc(3, T,
    r'溫室加熱器的控制電路中，熱敏電阻器 T（上方）與可變電阻器 R（下方）串聯，接到電池，輸出電壓取自 R 兩端。%s當輸出電壓降至某定值以下時，加熱器便會開啟。若要令加熱器在較高的溫度便開啟，應怎樣做？' % TH_ZH,
    r'In the control circuit of a greenhouse heater, a thermistor T (upper) is connected in series with a variable resistor R (lower) and a battery. The output voltage is taken across R. %s The heater switches on when the output voltage falls below a fixed value. What should be done so that the heater switches on at a higher temperature?' % TH_EN,
    ('減小 R', 'Decrease R.'), [('增大 R', 'Increase R.'), ('換用電壓較高的電池', 'Use a battery of higher voltage.'), ('把 T 和 R 的位置對調', 'Interchange T and R.')],
    r'溫度越高，T 的電阻越小，R 分得的電壓越大。要在較高溫度（T 電阻較小）時輸出已降至定值，R 也要按比例減小，使 $\dfrac{R}{R+R_T}$ 在該溫度等於原本的比例。增大 R 或提高電池電壓會令輸出更大，加熱器要在更低溫度才開啟；對調 T 和 R 會令輸出在變冷時增加，加熱器在冷時反而不開啟。',
    r'At a higher temperature T has a smaller resistance and R takes a larger share of the voltage. For the output to fall to the set value when T’s resistance is smaller, R must be reduced in proportion so that $\dfrac{R}{R+R_T}$ at that temperature equals the original fraction. Increasing R or the battery voltage makes the output larger, so the heater would switch on only at a lower temperature; interchanging T and R makes the output rise as it gets colder, so the heater would not switch on when cold.',
    fig=dv(('th', 'T'), ('vR', ''), out='bot')))
Q[-1]['fig'] = Q[-1]['fig'].replace(r'\end{tikzpicture}', r'\node[anchor=west] at (3.0,0.6) {R};\end{tikzpicture}')

# d30 靈敏度比較
E, Ra, Rb = 6.0, 4.0, 2.0
dA = E * 2 / (2 + Rb) - E * 2 / (2 + Ra)
dB = E * 20 / (20 + Rb) - E * 20 / (20 + Ra)
Q.append(mc(3, T,
    r'一個熱敏電阻器與固定電阻器 R 串聯，接到 %s V 的電池，輸出電壓取自 R 兩端。%s溫度上升時，熱敏電阻器的電阻由 %s 減至 %s。若 R $=2.0$ k$\Omega$ 和 R $=20$ k$\Omega$，輸出電壓的增加量分別是多少？' % (sf(E), NZ, kO(Ra), kO(Rb)),
    r'A thermistor is connected in series with a fixed resistor R and a %s V battery, and the output voltage is taken across R. %s When the temperature rises, the resistance of the thermistor decreases from %s to %s. What is the increase in the output voltage when R $=2.0$ k$\Omega$ and when R $=20$ k$\Omega$ respectively?' % (sf(E), NE, kO(Ra), kO(Rb)),
    ('%s V 和 %s V' % (sf(dA), sf(dB)), '%s V and %s V' % (sf(dA), sf(dB))),
    [('%s V 和 %s V' % (sf(dB), sf(dA)), '%s V and %s V' % (sf(dB), sf(dA))),
     ('%s V 和 %s V' % (sf(dA), sf(dA)), '%s V and %s V' % (sf(dA), sf(dA))),
     ('%s V 和 %s V' % (sf(E * 2 / 4), sf(E * 20 / 22)), '%s V and %s V' % (sf(E * 2 / 4), sf(E * 20 / 22)))],
    r'R $=2.0$ k$\Omega$：$\dfrac{2}{2+4}\times6=2.0$ V 增至 $\dfrac{2}{2+2}\times6=3.0$ V，增加 %s V。R $=20$ k$\Omega$：$\dfrac{20}{24}\times6=5.0$ V 增至 $\dfrac{20}{22}\times6=%s$ V，增加 %s V。R 太大時，熱敏電阻器只佔總電阻一小部分，輸出變化較小。最後一項是只算了最終輸出電壓。'
    % (sf(dA), sf(E * 20 / 22, 3), sf(dB)),
    r'R $=2.0$ k$\Omega$: from $\dfrac{2}{2+4}\times6=2.0$ V to $\dfrac{2}{2+2}\times6=3.0$ V, an increase of %s V. R $=20$ k$\Omega$: from $\dfrac{20}{24}\times6=5.0$ V to $\dfrac{20}{22}\times6=%s$ V, an increase of %s V. When R is too large the thermistor is only a small part of the total resistance, so the output changes little. The last option gives the final outputs only.'
    % (sf(dA), sf(E * 20 / 22, 3), sf(dB))))

# d31 裝置令輸出下降
E, R1, R2, RL = 9.0, 6.0, 6.0, 12
Rp = R2 * RL / (R2 + RL)
V = E * Rp / (R1 + Rp)
Q.append(mc(3, T,
    r'一個由兩個 %s 電阻器組成的分壓器接到 %s V 的電池。%s把一個電阻為 %d k$\Omega$ 的裝置接在下方電阻器兩端。裝置兩端的電壓是多少？' % (kO(R1), sf(E), NZ, RL),
    r'A potential divider made of two %s resistors is connected to a %s V battery. %s A device of resistance %d k$\Omega$ is connected across the lower resistor. What is the voltage across the device?' % (kO(R1), sf(E), NE, RL),
    U(V, 'V'), [U(E / 2, 'V'), U(E - V, 'V'), U(E * RL / (R1 + RL), 'V')],
    r'並聯電阻 $=\dfrac{%s\times%d}{%s+%d}=%s$ k$\Omega$，$V=\dfrac{%s}{%s+%s}\times%s=%s$ V。%s V 是未接裝置時的值；%s V 是上方電阻器的電壓；%s V 漏了下方電阻器。'
    % (sf(R2), RL, sf(R2), RL, sf(Rp), sf(Rp), sf(R1), sf(Rp), sf(E), sf(V), sf(E / 2), sf(E - V), sf(E * RL / (R1 + RL))),
    r'Parallel resistance $=\dfrac{%s\times%d}{%s+%d}=%s$ k$\Omega$; $V=\dfrac{%s}{%s+%s}\times%s=%s$ V. %s V is the value without the device; %s V is the voltage across the upper resistor; %s V leaves out the lower resistor.'
    % (sf(R2), RL, sf(R2), RL, sf(Rp), sf(Rp), sf(R1), sf(Rp), sf(E), sf(V), sf(E / 2), sf(E - V), sf(E * RL / (R1 + RL)))))

# d32 由 R–T 圖讀溫度
E, R = 6.0, 4.0
Vo = 4.0
Rt = R * (E - Vo) / Vo
RT = lambda t: 8 * 2 ** (-(t - 10) / 20)
t_ans = 10 + 20 * math.log2(8 / Rt)
assert abs(RT(t_ans) - Rt) < 1e-9
gr = graph(80, 12, 8, 6, r'$\theta$ / $^\circ$C', r'$R$ / k$\Omega$', [(t, RT(t)) for t in range(0, 81, 4)], W_=6.4, H=4.8)
Q.append(mc(3, T,
    r'圖 1 顯示一個熱敏電阻器的電阻 $R$ 隨溫度 $\theta$ 的變化。該熱敏電阻器與 %s 的固定電阻器串聯，接到 %s V 的電池。%s若固定電阻器兩端的電壓為 %s V，熱敏電阻器的溫度是多少？' % (kO(R), sf(E), NZ, sf(Vo)),
    r'Figure 1 shows how the resistance $R$ of a thermistor varies with temperature $\theta$. The thermistor is connected in series with a %s fixed resistor and a %s V battery. %s If the voltage across the fixed resistor is %s V, what is the temperature of the thermistor?' % (kO(R), sf(E), NE, sf(Vo)),
    '%d °C' % round(t_ans), ['10 °C', '30 °C', '70 °C'],
    r'熱敏電阻器兩端電壓 $=6.0-4.0=2.0$ V，$R_T=4.0\times\dfrac{2.0}{4.0}=%s$ k$\Omega$，由圖讀得 %d °C。10 °C 是把比例倒轉（$R_T=8.0$ k$\Omega$）；30 °C 是誤以為 $R_T$ 等於固定電阻（4.0 k$\Omega$）；70 °C 對應 1.0 k$\Omega$。'
    % (sf(Rt), round(t_ans)),
    r'Voltage across thermistor $=6.0-4.0=2.0$ V, $R_T=4.0\times\dfrac{2.0}{4.0}=%s$ k$\Omega$; the graph gives %d °C. 10 °C inverts the ratio ($R_T=8.0$ k$\Omega$); 30 °C assumes $R_T$ equals the fixed resistance (4.0 k$\Omega$); 70 °C corresponds to 1.0 k$\Omega$.'
    % (sf(Rt), round(t_ans)),
    fig=gr, cap_zh='圖 1', cap_en='Figure 1'))

# d33 兩個條件求 R1
E, V1, V2, Rx = 12, 4.0, 3.0, 6.0
# V1 = E R2/(R1+R2) -> R1 = 2 R2；V2: R1 = 3 Rp
R2s = 18 / 2 - Rx  # 2(R2+6)=18
R1s = 2 * R2s
Rp = R2s * Rx / (R2s + Rx)
assert abs(E * R2s / (R1s + R2s) - V1) < 1e-9 and abs(E * Rp / (R1s + Rp) - V2) < 1e-9
Q.append(mc(3, T,
    r'一個由電阻器 $R_1$（上方）和 $R_2$（下方）組成的分壓器接到 %d V 的電池，$R_2$ 兩端的電壓為 %s V。%s把一個 %s 的電阻器與 $R_2$ 並聯後，$R_2$ 兩端的電壓降至 %s V。求 $R_1$。' % (E, sf(V1), NZ, kO(Rx), sf(V2)),
    r'A potential divider made of resistors $R_1$ (upper) and $R_2$ (lower) is connected to a %d V battery; the voltage across $R_2$ is %s V. %s When a %s resistor is connected in parallel with $R_2$, the voltage across $R_2$ falls to %s V. Find $R_1$.' % (E, sf(V1), NE, kO(Rx), sf(V2)),
    kO(R1s), [kO(R2s), kO(Rx * 1.5), kO(2 * Rx)],
    r'起初 $\dfrac{R_1}{R_2}=\dfrac{8.0}{4.0}$，$R_1=2R_2$。並聯後 $\dfrac{R_1}{R_\text{並}}=\dfrac{9.0}{3.0}$，$R_\text{並}=\dfrac{R_1}{3}=\dfrac{2R_2}{3}$。$\dfrac{6R_2}{R_2+6}=\dfrac{2R_2}{3}$，得 $R_2=$ %s k$\Omega$，$R_1=$ %s k$\Omega$。%s k$\Omega$ 是 $R_2$。'
    % (sf(R2s), sf(R1s), sf(R2s)),
    r'Initially $\dfrac{R_1}{R_2}=\dfrac{8.0}{4.0}$, so $R_1=2R_2$. Afterwards $\dfrac{R_1}{R_\text{par}}=\dfrac{9.0}{3.0}$, so $R_\text{par}=\dfrac{R_1}{3}=\dfrac{2R_2}{3}$. $\dfrac{6R_2}{R_2+6}=\dfrac{2R_2}{3}$ gives $R_2=$ %s k$\Omega$ and $R_1=$ %s k$\Omega$. %s k$\Omega$ is $R_2$.'
    % (sf(R2s), sf(R1s), sf(R2s))))

# d34 由兩個輸出求電阻變化
E, R, Va, Vb = 6.0, 3.0, 2.0, 4.0
Rta, Rtb = R * (E - Va) / Va, R * (E - Vb) / Vb
Q.append(mc(3, T,
    r'一個熱敏電阻器與 %s 的固定電阻器串聯，接到 %s V 的電池。%s固定電阻器兩端的電壓在 20 °C 時為 %s V，在 80 °C 時為 %s V。熱敏電阻器的電阻減少了多少？' % (kO(R), sf(E), NZ, sf(Va), sf(Vb)),
    r'A thermistor is connected in series with a %s fixed resistor and a %s V battery. %s The voltage across the fixed resistor is %s V at 20 °C and %s V at 80 °C. By how much does the resistance of the thermistor decrease?' % (kO(R), sf(E), NE, sf(Va), sf(Vb)),
    kO(Rta - Rtb), [kO(Rta), kO(Rtb), kO(Rta + Rtb)],
    r'20 °C：$R_T=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$；80 °C：$R_T=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$。減少 %s k$\Omega$。%s k$\Omega$ 和 %s k$\Omega$ 只是其中一個溫度的電阻；%s k$\Omega$ 是把兩個電阻相加。'
    % (sf(R), sf(E - Va), sf(Va), sf(Rta), sf(R), sf(E - Vb), sf(Vb), sf(Rtb), sf(Rta - Rtb), sf(Rta), sf(Rtb), sf(Rta + Rtb)),
    r'20 °C: $R_T=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$; 80 °C: $R_T=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$. Decrease $=%s$ k$\Omega$. %s k$\Omega$ and %s k$\Omega$ are the resistances at one temperature only; %s k$\Omega$ adds the two resistances.'
    % (sf(R), sf(E - Va), sf(Va), sf(Rta), sf(R), sf(E - Vb), sf(Vb), sf(Rtb), sf(Rta - Rtb), sf(Rta), sf(Rtb), sf(Rta + Rtb))))

# =====================================================================
# MC：電路分析（17 題）
# =====================================================================
T = 'analysis'

# a1 串聯電流
E, R1, R2 = 6.0, 2.0, 10
I = E / (R1 + R2)
Q.append(mc(1, T,
    r'一個 %s 和一個 %s 的電阻器串聯，接到 %s V 的電池。%s流經電路的電流是多少？' % (Om(R1), Om(R2), sf(E), NZ),
    r'A %s resistor and a %s resistor are connected in series to a %s V battery. %s What is the current in the circuit?' % (Om(R1), Om(R2), sf(E), NE),
    U(I, 'A'), [U(E / R2, 'A'), U(E / R1, 'A'), U(E / (R1 * R2 / (R1 + R2)), 'A')],
    r'總電阻 $=%s+%s=%s\ \Omega$，$I=\dfrac{%s}{%s}=%s$ A。%s A 和 %s A 只用了一個電阻；%s A 是誤當作並聯。'
    % (sf(R1), sf(R2), sf(R1 + R2), sf(E), sf(R1 + R2), sf(I), sf(E / R2), sf(E / R1), sf(E / (R1 * R2 / (R1 + R2)))),
    r'Total resistance $=%s+%s=%s\ \Omega$, $I=\dfrac{%s}{%s}=%s$ A. %s A and %s A use only one resistor; %s A wrongly treats them as in parallel.'
    % (sf(R1), sf(R2), sf(R1 + R2), sf(E), sf(R1 + R2), sf(I), sf(E / R2), sf(E / R1), sf(E / (R1 * R2 / (R1 + R2))))))

# a2 串並聯總電流
E, Rs, Ra, Rb = 12, 3.0, 12, 4.0
Rp = Ra * Rb / (Ra + Rb)
I = E / (Rs + Rp)
Q.append(mc(1, T,
    r'一個 %s 的電阻器與一組並聯電阻器（%s 和 %s）串聯，接到 %d V 的電池。%s電池輸出的電流是多少？' % (Om(Rs), Om(Ra), Om(Rb), E, NZ),
    r'A %s resistor is connected in series with a parallel combination of %s and %s resistors, and the circuit is connected to a %d V battery. %s What is the current drawn from the battery?' % (Om(Rs), Om(Ra), Om(Rb), E, NE),
    U(I, 'A'), [U(E / (Rs + Ra + Rb), 'A'), U(E / (Rs + Ra), 'A'), U(E / Rs, 'A')],
    r'並聯部分 $=\dfrac{%s\times%s}{%s+%s}=%s\ \Omega$，總電阻 $=%s\ \Omega$，$I=\dfrac{%d}{%s}=%s$ A。%s A 是把三個電阻全部串聯；%s A 漏了 %s；%s A 只用了 %s。'
    % (sf(Ra), sf(Rb), sf(Ra), sf(Rb), sf(Rp), sf(Rs + Rp), E, sf(Rs + Rp), sf(I), sf(E / (Rs + Ra + Rb)), sf(E / (Rs + Ra)), Om(Rb), sf(E / Rs), Om(Rs)),
    r'Parallel part $=\dfrac{%s\times%s}{%s+%s}=%s\ \Omega$, total $=%s\ \Omega$, $I=\dfrac{%d}{%s}=%s$ A. %s A puts all three in series; %s A leaves out the %s resistor; %s A uses the %s resistor only.'
    % (sf(Ra), sf(Rb), sf(Ra), sf(Rb), sf(Rp), sf(Rs + Rp), E, sf(Rs + Rp), sf(I), sf(E / (Rs + Ra + Rb)), sf(E / (Rs + Ra)), Om(Rb), sf(E / Rs), Om(Rs))))

# a3 並聯主線電流
E, Ra, Rb = 9.0, 12, 6.0
I = E / Ra + E / Rb
Q.append(mc(1, T,
    r'一個 %d $\Omega$ 和一個 %s 的電阻器並聯，接到 %s V 的電池。%s主線上的安培計讀數是多少？' % (Ra, Om(Rb), sf(E), NZV),
    r'A %d $\Omega$ resistor and a %s resistor are connected in parallel to a %s V battery. %s What is the reading of the ammeter in the main circuit?' % (Ra, Om(Rb), sf(E), NEV),
    U(I, 'A'), [U(E / (Ra + Rb), 'A'), U(E / Ra, 'A'), U(E / Rb, 'A')],
    r'各支路電壓都是 %s V：$I=\dfrac{%s}{%d}+\dfrac{%s}{%s}=%s+%s=%s\approx%s$ A。%s A 是誤當作串聯；%s A 和 %s A 只是其中一條支路的電流。'
    % (sf(E), sf(E), Ra, sf(E), sf(Rb), sf(E / Ra), sf(E / Rb), sf(I, 3), sf(I), sf(E / (Ra + Rb)), sf(E / Ra), sf(E / Rb)),
    r'Each branch has %s V across it: $I=\dfrac{%s}{%d}+\dfrac{%s}{%s}=%s+%s=%s\approx%s$ A. %s A wrongly treats them as in series; %s A and %s A are the currents in one branch only.'
    % (sf(E), sf(E), Ra, sf(E), sf(Rb), sf(E / Ra), sf(E / Rb), sf(I, 3), sf(I), sf(E / (Ra + Rb)), sf(E / Ra), sf(E / Rb))))

# a4 熱敏電阻器加熱，安培計讀數
Q.append(mc(1, T,
    r'在圖示的電路中，熱敏電阻器 T 與一個固定電阻器串聯。%s%s用熱水加熱 T 時，安培計的讀數會怎樣？' % (NZV, TH_ZH),
    r'In the circuit shown, a thermistor T is connected in series with a fixed resistor. %s %s When T is heated with hot water, what happens to the ammeter reading?' % (NEV, TH_EN),
    ('增加', 'It increases.'), [('減少', 'It decreases.'), ('不變', 'It remains unchanged.'), ('降至零', 'It drops to zero.')],
    r'T 的電阻減小，總電阻減小，電池電壓不變，所以電流 $I=\dfrac{V}{R_\text{總}}$ 增加。',
    r'The resistance of T decreases, so the total resistance falls; with the battery voltage unchanged, the current $I=\dfrac{V}{R_\text{total}}$ increases.',
    fig=loop([('th', 'T'), ('R', '')])))

# a5 並聯電壓相同
E, V2 = 12, 4.0
Q.append(mc(1, T,
    r'在圖示的電路中，伏特計接在 $R_1$ 兩端。%s電池電壓為 %d V，$R_2$ 兩端的電壓為 %s V。伏特計的讀數是多少？' % (NZV, E, sf(V2)),
    r'In the circuit shown, the voltmeter is connected across $R_1$. %s The battery voltage is %d V and the voltage across $R_2$ is %s V. What is the reading of the voltmeter?' % (NEV, E, sf(V2)),
    U(E - V2, 'V'), [U(V2, 'V'), U(E / 2, 'V'), U(E, 'V')],
    r'$R_2$ 和 $R_3$ 並聯，兩者電壓都是 %s V。並聯部分與 $R_1$ 串聯，所以 $V_1=%d-%s=%s$ V。%s V 是誤以為 $R_1$ 與並聯部分平分電壓；%s V 是誤以為 $R_1$ 分得全部電壓。'
    % (sf(V2), E, sf(V2), sf(E - V2), sf(E / 2), sf(E)),
    r'$R_2$ and $R_3$ are in parallel, so both have %s V across them. The parallel part is in series with $R_1$, so $V_1=%d-%s=%s$ V. %s V assumes $R_1$ and the parallel part share the voltage equally; %s V assumes $R_1$ takes the whole voltage.'
    % (sf(V2), E, sf(V2), sf(E - V2), sf(E / 2), sf(E)),
    fig=sp(('R', '$R_1$'), [[('R', '$R_2$')], [('R', '$R_3$')]], '%d V' % E, am=False, vm='ser')))

# a6 c_sp 支路電流
E, R1, R2, R3 = 12, 4.0, 12, 6.0
Rp = R2 * R3 / (R2 + R3)
I = E / (R1 + Rp)
Vp = I * Rp
I2 = Vp / R2
Q.append(mc(2, T,
    r'在圖示的電路中，$R_1=$ %s，$R_2=$ %s，$R_3=$ %s，電池電壓為 %d V。%s流經 $R_2$ 的電流是多少？' % (Om(R1), Om(R2), Om(R3), E, NZV),
    r'In the circuit shown, $R_1=$ %s, $R_2=$ %s, $R_3=$ %s and the battery voltage is %d V. %s What is the current through $R_2$?' % (Om(R1), Om(R2), Om(R3), E, NEV),
    U(I2, 'A'), [U(I / 2, 'A'), U(E / R2, 'A'), U(I, 'A')],
    r'$R_\text{並}=\dfrac{%d\times%s}{%d+%s}=%s\ \Omega$，$I=\dfrac{%d}{%s+%s}=%s$ A，並聯部分電壓 $=%s\times%s=%s$ V，$I_2=\dfrac{%s}{%d}=%s$ A。%s A 是誤以為電流平分；%s A 是誤用了全部電池電壓。'
    % (R2, sf(R3), R2, sf(R3), sf(Rp), E, sf(R1), sf(Rp), sf(I), sf(I), sf(Rp), sf(Vp), sf(Vp), R2, sf(I2), sf(I / 2), sf(E / R2)),
    r'$R_\text{par}=\dfrac{%d\times%s}{%d+%s}=%s\ \Omega$, $I=\dfrac{%d}{%s+%s}=%s$ A, voltage across the parallel part $=%s\times%s=%s$ V, $I_2=\dfrac{%s}{%d}=%s$ A. %s A assumes the current splits equally; %s A wrongly uses the whole battery voltage.'
    % (R2, sf(R3), R2, sf(R3), sf(Rp), E, sf(R1), sf(Rp), sf(I), sf(I), sf(Rp), sf(Vp), sf(Vp), R2, sf(I2), sf(I / 2), sf(E / R2)),
    fig=sp(('R', '$R_1$'), [[('R', '$R_2$')], [('R', '$R_3$')]], '%d V' % E)))

# a7 熱敏電阻器在並聯支路
Q.append(mc(2, T,
    r'在圖示的電路中，熱敏電阻器 T 與電阻器 $R_2$ 並聯，再與電阻器 $R_1$ 串聯。%s%sT 的溫度上升時，安培計和伏特計（跨 $R_1$）的讀數會怎樣改變？（選項次序：安培計，伏特計）' % (NZV, TH_ZH),
    r'In the circuit shown, a thermistor T is connected in parallel with resistor $R_2$, and the combination is in series with resistor $R_1$. %s %s When the temperature of T rises, how do the readings of the ammeter and the voltmeter (across $R_1$) change? (Options are given as: ammeter, voltmeter)' % (NEV, TH_EN),
    pair(INC, INC), [pair(INC, DEC), pair(DEC, INC), pair(DEC, DEC)],
    r'T 的電阻減小，並聯部分的電阻減小，總電阻減小，總電流（安培計）增加；$R_1$ 不變，其電壓 $IR_1$ 增加。並聯部分的電壓則減少。',
    r'The resistance of T falls, so the parallel part and the total resistance fall and the total current (ammeter) increases; $R_1$ is fixed, so its voltage $IR_1$ increases. The voltage across the parallel part decreases.',
    fig=sp(('R', '$R_1$'), [[('th', 'T')], [('R', '$R_2$')]], '', vm='ser')))

# a8 LDR 與燈並聯
Q.append(mc(2, T,
    r'在圖示的電路中，光敏電阻器 (LDR) 與燈 L 並聯，再與電阻器 R 串聯。%s%s照射 LDR 的光變強時，燈 L 的亮度和電池輸出的電流會怎樣改變？' % (NZV, LDR_ZH),
    r'In the circuit shown, a light-dependent resistor (LDR) is connected in parallel with lamp L, and the combination is in series with resistor R. %s %s When the light falling on the LDR becomes brighter, how do the brightness of L and the current drawn from the battery change?' % (NEV, LDR_EN),
    ('L 變暗，電流增加', 'L becomes dimmer; the current increases.'),
    [('L 變亮，電流增加', 'L becomes brighter; the current increases.'),
     ('L 變暗，電流減少', 'L becomes dimmer; the current decreases.'),
     ('L 亮度不變，電流增加', 'The brightness of L is unchanged; the current increases.')],
    r'LDR 電阻減小，並聯部分電阻減小，總電阻減小，總電流增加。R 兩端的電壓 $IR$ 增加，所以並聯部分（L）的電壓減少，L 變暗。',
    r'The LDR’s resistance falls, so the parallel part and the total resistance fall and the total current increases. The voltage $IR$ across R increases, so the voltage across the parallel part (L) decreases and L becomes dimmer.',
    fig=sp(('R', 'R'), [[('ldr', 'LDR')], [('L', 'L')]], '')))

# a9 電壓比
Q.append(mc(2, T,
    r'三個電阻器的電阻分別為 $R$、$3R$ 和 $6R$。電阻 $3R$ 和 $6R$ 的電阻器並聯，再與電阻 $R$ 的電阻器串聯，接到電池。$R$ 兩端電壓與並聯部分兩端電壓之比是多少？',
    r'Three resistors have resistances $R$, $3R$ and $6R$. The $3R$ and $6R$ resistors are connected in parallel, and the combination is in series with the resistor $R$ and a battery. What is the ratio of the voltage across $R$ to the voltage across the parallel part?',
    '1 : 2', ['2 : 1', '1 : 9', '1 : 3'],
    r'並聯部分 $=\dfrac{3R\times6R}{3R+6R}=2R$。串聯電流相同，電壓比 $=R:2R=1:2$。2 : 1 是倒轉了；1 : 9 是誤把 $3R$ 和 $6R$ 當作串聯；1 : 3 是只用了 $3R$。',
    r'Parallel part $=\dfrac{3R\times6R}{3R+6R}=2R$. In series the current is the same, so the voltage ratio $=R:2R=1:2$. 2 : 1 is inverted; 1 : 9 wrongly treats $3R$ and $6R$ as in series; 1 : 3 uses $3R$ only.'))

# a10 求未知電阻
E, R, I = 12, 5.0, 0.80
Rx = E / I - R
Q.append(mc(2, T,
    r'電阻器 X 與一個 %s 的電阻器串聯，接到 %s V 的電池，電流為 %s A。%s求 X 的電阻。' % (Om(R), sf(E), sf(I), NZ),
    r'Resistor X is connected in series with a %s resistor and a %s V battery. The current is %s A. %s Find the resistance of X.' % (Om(R), sf(E), sf(I), NE),
    Om(Rx), [Om(E - I * R), Om(E / I), Om(E / I + R)],
    r'總電阻 $=\dfrac{%s}{%s}=%s\ \Omega$，$R_X=%s-%s=%s\ \Omega$。%s $\Omega$ 是 X 兩端的電壓（%s V）而沒有除以電流；%s $\Omega$ 是總電阻；%s $\Omega$ 是加了而非減去 %s $\Omega$。'
    % (sf(E), sf(I), sf(E / I), sf(E / I), sf(R), sf(Rx), sf(E - I * R), sf(E - I * R), sf(E / I), sf(E / I + R), sf(R)),
    r'Total resistance $=\dfrac{%s}{%s}=%s\ \Omega$, $R_X=%s-%s=%s\ \Omega$. %s $\Omega$ is the voltage across X (%s V) not divided by the current; %s $\Omega$ is the total resistance; %s $\Omega$ adds instead of subtracting %s $\Omega$.'
    % (sf(E), sf(I), sf(E / I), sf(E / I), sf(R), sf(Rx), sf(E - I * R), sf(E - I * R), sf(E / I), sf(E / I + R), sf(R))))

# a11 由伏特計求電池電壓
R1, R2, R3, V1 = 3.0, 6.0, 12, 6.0
I = V1 / R1
Rp = R2 * R3 / (R2 + R3)
E = I * (R1 + Rp)
Q.append(mc(2, T,
    r'在圖示的電路中，$R_1=$ %s，$R_2=$ %s，$R_3=%d\ \Omega$。%s伏特計（跨 $R_1$）的讀數為 %s V。電池電壓是多少？' % (Om(R1), Om(R2), R3, NZV, sf(V1)),
    r'In the circuit shown, $R_1=$ %s, $R_2=$ %s and $R_3=%d\ \Omega$. %s The voltmeter (across $R_1$) reads %s V. What is the battery voltage?' % (Om(R1), Om(R2), R3, NEV, sf(V1)),
    U(E, 'V'), [U(I * Rp, 'V'), U(I * (R1 + R2 + R3), 'V'), U(I * (R1 + R2), 'V')],
    r'$I=\dfrac{%s}{%s}=%s$ A；$R_\text{並}=\dfrac{%s\times%d}{%s+%d}=%s\ \Omega$，並聯部分電壓 $=%s$ V；電池電壓 $=%s+%s=%s$ V。%s V 只是並聯部分的電壓；%s V 是把三個電阻當作串聯；%s V 是漏了 $R_3$。'
    % (sf(V1), sf(R1), sf(I), sf(R2), R3, sf(R2), R3, sf(Rp), sf(I * Rp), sf(V1), sf(I * Rp), sf(E), sf(I * Rp), sf(I * (R1 + R2 + R3)), sf(I * (R1 + R2))),
    r'$I=\dfrac{%s}{%s}=%s$ A; $R_\text{par}=\dfrac{%s\times%d}{%s+%d}=%s\ \Omega$, so the parallel part has %s V; battery voltage $=%s+%s=%s$ V. %s V is the parallel part only; %s V treats all three resistors as in series; %s V leaves out $R_3$.'
    % (sf(V1), sf(R1), sf(I), sf(R2), R3, sf(R2), R3, sf(Rp), sf(I * Rp), sf(V1), sf(I * Rp), sf(E), sf(I * Rp), sf(I * (R1 + R2 + R3)), sf(I * (R1 + R2))),
    fig=sp(('R', '$R_1$'), [[('R', '$R_2$')], [('R', '$R_3$')]], '', am=False, vm='ser')))

# a12 支路電流比
a, b, c = 2.0, 4.0, 3.0
Q.append(mc(2, T,
    r'兩條支路並聯接到電池：支路甲由 %s 和 %s 的電阻器串聯而成，支路乙只有一個 %s 的電阻器。支路甲與支路乙的電流之比是多少？' % (Om(a), Om(b), Om(c)),
    r'Two branches are connected in parallel to a battery. Branch X consists of %s and %s resistors in series; branch Y has a single %s resistor. What is the ratio of the current in branch X to that in branch Y?' % (Om(a), Om(b), Om(c)),
    '1 : 2', ['2 : 1', '3 : 4', '4 : 3'],
    r'兩條支路電壓相同，電流與電阻成反比。支路甲 $=%s\ \Omega$，支路乙 $=%s\ \Omega$，$I_\text{甲}:I_\text{乙}=%s:%s=1:2$。2 : 1 是誤以為電流與電阻成正比；3 : 4 和 4 : 3 只用了支路甲其中一個電阻。'
    % (sf(a + b), sf(c), sf(c), sf(a + b)),
    r'Both branches have the same voltage, so current is inversely proportional to resistance. Branch X $=%s\ \Omega$, branch Y $=%s\ \Omega$, $I_X:I_Y=%s:%s=1:2$. 2 : 1 assumes current is proportional to resistance; 3 : 4 and 4 : 3 use only one resistor of branch X.'
    % (sf(a + b), sf(c), sf(c), sf(a + b))))

# a13 熱敏電阻器與並聯 6k
E, Rt, R = 9.0, 3.0, 6.0
Rp = R / 2
Vp = E * Rp / (Rt + Rp)
Ie = Vp / R
Q.append(mc(2, T,
    r'在某溫度下，熱敏電阻器的電阻為 %s。它與兩個並聯的 %s 電阻器串聯，接到 %s V 的電池。%s流經每個 %s 電阻器的電流是多少？' % (kO(Rt), kO(R), sf(E), NZ, kO(R)),
    r'At a certain temperature, the resistance of a thermistor is %s. It is connected in series with two %s resistors in parallel, and the circuit is connected to a %s V battery. %s What is the current through each %s resistor?' % (kO(Rt), kO(R), sf(E), NE, kO(R)),
    U(Ie, 'mA'), [U(2 * Ie, 'mA'), U(E / (Rt + R), 'mA'), U(E / Rt, 'mA')],
    r'並聯部分 $=%s$ k$\Omega$，總電阻 $=%s$ k$\Omega$，總電流 $=%s$ mA，並聯部分電壓 $=%s$ V，每個 %s 電阻器的電流 $=%s$ mA。%s mA 是總電流；%s mA 是漏了並聯（以為只有一個 %s）；%s mA 只用了熱敏電阻器的電阻。'
    % (sf(Rp), sf(Rt + Rp), sf(E / (Rt + Rp)), sf(Vp), kO(R), sf(Ie), sf(2 * Ie), sf(E / (Rt + R)), kO(R), sf(E / Rt)),
    r'Parallel part $=%s$ k$\Omega$, total $=%s$ k$\Omega$, total current $=%s$ mA, voltage across the parallel part $=%s$ V, current in each %s resistor $=%s$ mA. %s mA is the total current; %s mA ignores the parallel pair (only one %s); %s mA uses the thermistor’s resistance only.'
    % (sf(Rp), sf(Rt + Rp), sf(E / (Rt + Rp)), sf(Vp), kO(R), sf(Ie), sf(2 * Ie), sf(E / (Rt + R)), kO(R), sf(E / Rt))))

# a14 開關閉合
E, R1, R = 12, 4.0, 12
Va = E * R1 / (R1 + R)
Rp = R / 2
Vb = E * R1 / (R1 + Rp)
Q.append(mc(2, T,
    r'在圖示的電路中，$R_1=$ %s，$R_2=R_3=%d\ \Omega$，電池電壓為 %d V。%s開關 S 斷開時，$R_1$ 兩端的電壓為 %s V。S 閉合後，$R_1$ 兩端的電壓是多少？' % (Om(R1), R, E, NZV, sf(Va)),
    r'In the circuit shown, $R_1=$ %s, $R_2=R_3=%d\ \Omega$ and the battery voltage is %d V. %s With switch S open, the voltage across $R_1$ is %s V. What is the voltage across $R_1$ after S is closed?' % (Om(R1), R, E, NEV, sf(Va)),
    U(Vb, 'V'), [U(Va, 'V'), U(E / 2, 'V'), U(E - Vb, 'V')],
    r'S 閉合後 $R_2$、$R_3$ 並聯 $=%s\ \Omega$，$V_1=\dfrac{%s}{%s+%s}\times%d=%s$ V。%s V 是 S 斷開時的值；%s V 是誤以為 $R_1$ 與並聯部分平分電壓；%s V 是並聯部分兩端的電壓。並聯部分電阻變小，$R_1$ 分得的電壓增加。'
    % (sf(Rp), sf(R1), sf(R1), sf(Rp), E, sf(Vb), sf(Va), sf(E / 2), sf(E - Vb)),
    r'With S closed, $R_2$ and $R_3$ are in parallel: $%s\ \Omega$; $V_1=\dfrac{%s}{%s+%s}\times%d=%s$ V. %s V is the value with S open; %s V assumes $R_1$ and the parallel part share the voltage equally; %s V is the voltage across the parallel part. The parallel part has a smaller resistance, so $R_1$ takes a larger share.'
    % (sf(Rp), sf(R1), sf(R1), sf(Rp), E, sf(Vb), sf(Va), sf(E / 2), sf(E - Vb)),
    fig=sp(('R', '$R_1$'), [[('R', '$R_2$')], [('R', '$R_3$'), ('S', 'S')]], '%d V' % E, am=False)))

# a15 反求 R
E, I = 12, 0.50
R = (E / I) * 3 / 5
Q.append(mc(3, T,
    r'電阻分別為 $R$ 和 $2R$ 的兩個電阻器並聯，再與另一個電阻 $R$ 的電阻器串聯，接到 %d V 的電池。%s電池輸出的電流為 %s A。求 $R$。' % (E, NZ, sf(I)),
    r'Two resistors of resistances $R$ and $2R$ are connected in parallel, and the combination is in series with another resistor $R$ and a %d V battery. %s The current drawn from the battery is %s A. Find $R$.' % (E, NE, sf(I)),
    Om(R), [Om(E / I / 4), Om(E / I * 2 / 3), Om(E / I)],
    r'總電阻 $=R+\dfrac{2R}{3}=\dfrac{5R}{3}=\dfrac{%d}{%s}=%s\ \Omega$，$R=%s\ \Omega$。%s $\Omega$ 是把三個電阻都當作串聯（總電阻 $4R$）；%s $\Omega$ 是誤以為總電阻 $=\dfrac{3R}{2}$；%s $\Omega$ 是總電阻。'
    % (E, sf(I), sf(E / I), sf(R), sf(E / I / 4), sf(E / I * 2 / 3), sf(E / I)),
    r'Total resistance $=R+\dfrac{2R}{3}=\dfrac{5R}{3}=\dfrac{%d}{%s}=%s\ \Omega$, so $R=%s\ \Omega$. %s $\Omega$ treats all three as in series (total $4R$); %s $\Omega$ assumes the total is $\dfrac{3R}{2}$; %s $\Omega$ is the total resistance.'
    % (E, sf(I), sf(E / I), sf(R), sf(E / I / 4), sf(E / I * 2 / 3), sf(E / I))))

# a16 熱敏電阻器作串聯元件：判斷句
Q.append(mc(3, T,
    r'在圖示的電路中，熱敏電阻器 T 與並聯的電阻器 $R_2$、$R_3$ 串聯。%s%sT 的溫度上升時，以下哪些陳述是正確的？\par (1) 安培計的讀數增加。\par (2) 流經 $R_2$ 的電流增加。\par (3) T 兩端的電壓增加。' % (NZV, TH_ZH),
    r'In the circuit shown, a thermistor T is connected in series with resistors $R_2$ and $R_3$ in parallel. %s %s When the temperature of T rises, which of the following statements is/are correct? \par (1) The ammeter reading increases. \par (2) The current through $R_2$ increases. \par (3) The voltage across T increases.' % (NEV, TH_EN),
    st('12'), [st('1'), st('13'), st('123')],
    r'T 的電阻減小，總電阻減小，總電流增加，(1) 正確。並聯部分電阻不變而電流增加，其電壓增加，流經 $R_2$ 的電流增加，(2) 正確。電池電壓不變，T 兩端電壓 $=V-V_\text{並}$ 減少，(3) 錯。',
    r'T’s resistance falls, so the total resistance falls and the total current rises: (1) correct. The parallel part has fixed resistance but more current, so its voltage rises and the current in $R_2$ increases: (2) correct. The battery voltage is fixed, so the voltage across T, $V-V_\text{par}$, decreases: (3) wrong.',
    fig=sp(('th', 'T'), [[('R', '$R_2$')], [('R', '$R_3$')]], '')))

# a17 反求 R3
E, R1, R2, V1 = 12, 2.0, 6.0, 4.0
I = V1 / R1
Vp = E - V1
I3 = I - Vp / R2
R3 = Vp / I3
Q.append(mc(3, T,
    r'在圖示的電路中，$R_1=$ %s，$R_2=$ %s，電池電壓為 %d V。%s伏特計（跨 $R_1$）的讀數為 %s V。求 $R_3$。' % (Om(R1), Om(R2), E, NZV, sf(V1)),
    r'In the circuit shown, $R_1=$ %s, $R_2=$ %s and the battery voltage is %d V. %s The voltmeter (across $R_1$) reads %s V. Find $R_3$.' % (Om(R1), Om(R2), E, NEV, sf(V1)),
    Om(R3), [Om(Vp / I), Om(R2), Om(E / I3)],
    r'$I=\dfrac{%s}{%s}=%s$ A；並聯部分電壓 $=%d-%s=%s$ V；$I_2=\dfrac{%s}{%s}=%s$ A，$I_3=%s-%s=%s$ A，$R_3=\dfrac{%s}{%s}=%s\ \Omega$。%s $\Omega$ 是並聯部分的總電阻；%s $\Omega$ 是誤以為 $R_3=R_2$；%s $\Omega$ 是用了電池電壓而非並聯部分的電壓。'
    % (sf(V1), sf(R1), sf(I), E, sf(V1), sf(Vp), sf(Vp), sf(R2), sf(Vp / R2, 3), sf(I), sf(Vp / R2, 3), sf(I3, 3), sf(Vp), sf(I3, 3), sf(R3), sf(Vp / I), sf(R2), sf(E / I3)),
    r'$I=\dfrac{%s}{%s}=%s$ A; voltage across the parallel part $=%d-%s=%s$ V; $I_2=\dfrac{%s}{%s}=%s$ A, $I_3=%s-%s=%s$ A, $R_3=\dfrac{%s}{%s}=%s\ \Omega$. %s $\Omega$ is the combined parallel resistance; %s $\Omega$ assumes $R_3=R_2$; %s $\Omega$ uses the battery voltage instead of the voltage across the parallel part.'
    % (sf(V1), sf(R1), sf(I), E, sf(V1), sf(Vp), sf(Vp), sf(R2), sf(Vp / R2, 3), sf(I), sf(Vp / R2, 3), sf(I3, 3), sf(Vp), sf(I3, 3), sf(R3), sf(Vp / I), sf(R2), sf(E / I3)),
    fig=sp(('R', '$R_1$'), [[('R', '$R_2$')], [('R', '$R_3$')]], '%d V' % E, am=False, vm='ser')))

# =====================================================================
# SQ：分壓器（20 題）
# =====================================================================
T = 'divider'

# DS1 基本分壓器
E, R1, R2 = 9.0, 3.0, 6.0
I = E / (R1 + R2)
Vo = I * R2
Q.append(sq(1, T,
    r'圖示一個由 $R_1=$ %s 和 $R_2=$ %s 組成的分壓器，接到 %s V 的電池。%s輸出端沒有接上任何東西。' % (kO(R1), kO(R2), sf(E), NZ),
    r'The figure shows a potential divider made of $R_1=$ %s and $R_2=$ %s, connected to a %s V battery. %s Nothing is connected to the output.' % (kO(R1), kO(R2), sf(E), NE),
    [P(2, 2, r'求流經電路的電流。', r'Find the current in the circuit.',
       r'$I=\dfrac{%s}{(%s+%s)\times10^{3}}$ \quad 1M\\$=%s\times10^{-3}$ A（%s mA） \quad 1A' % (sf(E), sf(R1), sf(R2), sf(I), sf(I)),
       r'$I=\dfrac{%s}{(%s+%s)\times10^{3}}$ \quad 1M\\$=%s\times10^{-3}$ A (%s mA) \quad 1A' % (sf(E), sf(R1), sf(R2), sf(I), sf(I)), '1M+1A'),
     P(2, 2, r'求輸出電壓 %s。' % VO, r'Find the output voltage %s.' % VO,
       r'$V_\text{out}=IR_2=(%s\times10^{-3})(%s\times10^{3})$ \quad 1M\\$=%s$ V \quad 1A' % (sf(I), sf(R2), sf(Vo)),
       r'$V_\text{out}=IR_2=(%s\times10^{-3})(%s\times10^{3})$ \quad 1M\\$=%s$ V \quad 1A' % (sf(I), sf(R2), sf(Vo)), '1M+1A')],
    fig=dv(('R', '$R_1$'), ('R', '$R_2$'), '%s V' % sf(E), out='bot')))

# DS2 熱敏電阻器在上
E, Rt, R = 6.0, 4.0, 2.0
Vo = E * R / (Rt + R)
Q.append(sq(1, T,
    r'圖示一個溫度感應電路：熱敏電阻器 T 與固定電阻器 R（%s）串聯，接到 %s V 的電池，輸出電壓 %s 取自 R 兩端。%s' % (kO(R), sf(E), VO, NZ),
    r'The figure shows a temperature-sensing circuit: a thermistor T is connected in series with a fixed resistor R (%s) and a %s V battery. The output voltage %s is taken across R. %s' % (kO(R), sf(E), VO, NE),
    [P(1, 1, r'描述熱敏電阻器的電阻如何隨溫度改變。', r'Describe how the resistance of a thermistor changes with temperature.',
       r'溫度上升時，電阻減小。 \quad 1', r'Its resistance decreases as the temperature rises. \quad 1', '1'),
     P(2, 3, r'解釋溫度上升時 %s 怎樣改變。' % VO, r'Explain how %s changes when the temperature rises.' % VO,
       r'T 的電阻減小，總電阻減小，電流增加。 \quad 1\\R 不變，$V_\text{out}=IR$ 增加。 \quad 1',
       r'The resistance of T falls, so the total resistance falls and the current increases. \quad 1\\R is fixed, so $V_\text{out}=IR$ increases. \quad 1', '1+1'),
     P(2, 2, r'在某溫度下，T 的電阻為 %s。求 %s。' % (kO(Rt), VO), r'At a certain temperature the resistance of T is %s. Find %s.' % (kO(Rt), VO),
       r'$V_\text{out}=\dfrac{%s}{%s+%s}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (sf(R), sf(Rt), sf(R), sf(E), sf(Vo)),
       r'$V_\text{out}=\dfrac{%s}{%s+%s}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (sf(R), sf(Rt), sf(R), sf(E), sf(Vo)), '1M+1A')],
    fig=dv(('th', 'T'), ('R', 'R'), '%s V' % sf(E), out='bot')))

# DS3 夜燈 LDR
E, R, Rl, Rd = 6.0, 10, 2.0, 120
vl, vd = E * Rl / (R + Rl), E * Rd / (R + Rd)
Q.append(sq(1, T,
    r'一盞自動夜燈的感應電路中，光敏電阻器 (LDR) 與 %d k$\Omega$ 的固定電阻器串聯，接到 %s V 的電池，輸出電壓 %s 取自 LDR 兩端。%s LDR 在室內燈光下的電阻為 %s，在黑暗中為 %d k$\Omega$。' % (R, sf(E), VO, NZ, kO(Rl), Rd),
    r'In the sensing circuit of an automatic night light, a light-dependent resistor (LDR) is connected in series with a %d k$\Omega$ fixed resistor and a %s V battery. The output voltage %s is taken across the LDR. %s The resistance of the LDR is %s under room lighting and %d k$\Omega$ in the dark.' % (R, sf(E), VO, NE, kO(Rl), Rd),
    [P(2, 2, r'求在室內燈光下的 %s。' % VO, r'Find %s under room lighting.' % VO,
       r'$V_\text{out}=\dfrac{%s}{%d+%s}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (sf(Rl), R, sf(Rl), sf(E), sf(vl)),
       r'$V_\text{out}=\dfrac{%s}{%d+%s}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (sf(Rl), R, sf(Rl), sf(E), sf(vl)), '1M+1A'),
     P(2, 2, r'求在黑暗中的 %s。' % VO, r'Find %s in the dark.' % VO,
       r'$V_\text{out}=\dfrac{%d}{%d+%d}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (Rd, R, Rd, sf(E), sf(vd)),
       r'$V_\text{out}=\dfrac{%d}{%d+%d}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (Rd, R, Rd, sf(E), sf(vd)), '1M+1A'),
     P(1, 2, r'當 %s 高於某值時，控制電路便會亮起夜燈。解釋為何輸出要取自 LDR 兩端，而不是固定電阻器兩端。' % VO,
       r'The control circuit switches on the night light when %s is above a certain value. Explain why the output is taken across the LDR rather than across the fixed resistor.' % VO,
       r'變暗時 LDR 的電阻增加，LDR 兩端的電壓增加（固定電阻器兩端的電壓反而減少），所以黑暗時輸出才會高。 \quad 1',
       r'When it gets dark the LDR’s resistance increases, so the voltage across the LDR increases (while that across the fixed resistor decreases); only then is the output high in the dark. \quad 1', '1')],
    fig=dv(('R', '%d k$\\Omega$' % R), ('ldr', 'LDR'), '%s V' % sf(E), out='bot')))

# DS4 數據表
E, R1 = 10, 4.0
R2s = [1.0, 2.0, 4.0, 8.0]
Vs = [E * r / (R1 + r) for r in R2s]
Q.append(sq(1, T,
    r'一名學生用一個 %s 的固定電阻器 $R_1$（上方）和不同的電阻器 $R_2$（下方）組成分壓器，接到 %d V 的電池，量度 $R_2$ 兩端的電壓 %s。%s伏特計是理想的。部分結果如下表。' % (kO(R1), E, VO, NZ),
    r'A student makes a potential divider from a %s fixed resistor $R_1$ (upper) and different resistors $R_2$ (lower), connected to a %d V battery, and measures the voltage %s across $R_2$. %s The voltmeter is ideal. Some results are shown in the table.' % (kO(R1), E, VO, NE),
    [P(2, 2, r'計算表中 $X$ 和 $Y$ 的值。', r'Calculate the values of $X$ and $Y$ in the table.',
       r'$X=\dfrac{2.0}{4.0+2.0}\times10=%s$ V \quad 1A\\$Y=\dfrac{8.0}{4.0+8.0}\times10=%s$ V \quad 1A' % (sf(Vs[1], 3), sf(Vs[3], 3)),
       r'$X=\dfrac{2.0}{4.0+2.0}\times10=%s$ V \quad 1A\\$Y=\dfrac{8.0}{4.0+8.0}\times10=%s$ V \quad 1A' % (sf(Vs[1], 3), sf(Vs[3], 3)), '1A+1A'),
     P(2, 2, r'該學生說：「%s 與 $R_2$ 成正比。」用表中數據說明這說法是否正確。' % VO,
       r'The student says, “%s is directly proportional to $R_2$.” Use the data in the table to comment on this statement.' % VO,
       r'不正確。 \quad 1\\例如 $R_2$ 由 2.0 k$\Omega$ 加倍至 4.0 k$\Omega$ 時，%s 由 %s V 增至 %s V，並非加倍。 \quad 1' % (VO, sf(Vs[1], 3), sf(Vs[2], 3)),
       r'Incorrect. \quad 1\\e.g. when $R_2$ doubles from 2.0 k$\Omega$ to 4.0 k$\Omega$, %s rises from %s V to %s V, which is not doubled. \quad 1' % (VO, sf(Vs[1], 3), sf(Vs[2], 3)), '1+1')],
    **figs2(table([(r'$R_2$ / k$\Omega$', ['1.0', '2.0', '4.0', '8.0']), (r'%s / V' % VO, [sf(Vs[0], 3), '$X$', sf(Vs[2], 3), '$Y$'])]),
            table([(r'$R_2$ / k$\Omega$', ['1.0', '2.0', '4.0', '8.0']), (r'%s / V' % VO, [sf(Vs[0], 3), '$X$', sf(Vs[2], 3), '$Y$'])]))))

# DS5 泥土濕度與水泵
E, R, Rw, Rdry = 6.0, 10, 1.5, 30
vw, vdry = E * R / (R + Rw), E * R / (R + Rdry)
Vs_ = 3.0
Rsw = R * (E - Vs_) / Vs_
Q.append(sq(1, T,
    r'一個自動灌溉系統用兩支金屬探針量度泥土的電阻。探針之間的電阻在泥土濕潤時為 %s，在乾燥時為 %d k$\Omega$。探針與一個 %d k$\Omega$ 的固定電阻器串聯，接到 %s V 的電池，輸出電壓 %s 取自固定電阻器兩端。%s' % (kO(Rw), Rdry, R, sf(E), VO, NZ),
    r'An automatic watering system uses two metal probes to measure the resistance of the soil. The resistance between the probes is %s when the soil is wet and %d k$\Omega$ when it is dry. The probes are connected in series with a %d k$\Omega$ fixed resistor and a %s V battery; the output voltage %s is taken across the fixed resistor. %s' % (kO(Rw), Rdry, R, sf(E), VO, NE),
    [P(2, 2, r'求泥土濕潤時的 %s。' % VO, r'Find %s when the soil is wet.' % VO,
       r'$V_\text{out}=\dfrac{%d}{%d+%s}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (R, R, sf(Rw), sf(E), sf(vw)),
       r'$V_\text{out}=\dfrac{%d}{%d+%s}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (R, R, sf(Rw), sf(E), sf(vw)), '1M+1A'),
     P(1, 1, r'求泥土乾燥時的 %s。' % VO, r'Find %s when the soil is dry.' % VO,
       r'$V_\text{out}=\dfrac{%d}{%d+%d}\times%s=%s$ V \quad 1A' % (R, R, Rdry, sf(E), sf(vdry)),
       r'$V_\text{out}=\dfrac{%d}{%d+%d}\times%s=%s$ V \quad 1A' % (R, R, Rdry, sf(E), sf(vdry)), '1A'),
     P(2, 2, r'當 %s 降至 %s V 時水泵便會開啟。求此時探針之間的電阻。' % (VO, sf(Vs_)), r'The water pump switches on when %s falls to %s V. Find the resistance between the probes at that moment.' % (VO, sf(Vs_)),
       r'探針兩端電壓 $=%s-%s=%s$ V，與固定電阻器相同 \quad 1M\\電阻 $=%s$ k$\Omega$ \quad 1A' % (sf(E), sf(Vs_), sf(E - Vs_), sf(Rsw)),
       r'Voltage across probes $=%s-%s=%s$ V, the same as across the fixed resistor \quad 1M\\Resistance $=%s$ k$\Omega$ \quad 1A' % (sf(E), sf(Vs_), sf(E - Vs_), sf(Rsw)), '1M+1A')]))

# DS6 可變電阻器作分壓器
E, Rtr = 6.0, 50
Q.append(sq(1, T,
    r'圖示一個總電阻為 %d $\Omega$ 的可變電阻器 PQ 接到 %s V 的電池，用作分壓器，輸出電壓 %s 取自滑動接頭 S 與 Q 之間。%s輸出端沒有接上任何東西。' % (Rtr, sf(E), VO, NZ),
    r'The figure shows a variable resistor PQ of total resistance %d $\Omega$ connected to a %s V battery and used as a potential divider. The output voltage %s is taken between the sliding contact S and Q. %s Nothing is connected to the output.' % (Rtr, sf(E), VO, NE),
    [P(1, 1, r'求流經 PQ 的電流。', r'Find the current through PQ.',
       r'$I=\dfrac{%s}{%d}=%s$ A \quad 1A' % (sf(E), Rtr, sf(E / Rtr)), r'$I=\dfrac{%s}{%d}=%s$ A \quad 1A' % (sf(E), Rtr, sf(E / Rtr)), '1A'),
     P(2, 2, r'S 與 Q 之間的電阻為 %d $\Omega$ 時，求 %s。' % (10, VO), r'Find %s when the resistance between S and Q is %d $\Omega$.' % (VO, 10),
       r'$V_\text{out}=\dfrac{10}{%d}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (Rtr, sf(E), sf(E * 10 / Rtr)),
       r'$V_\text{out}=\dfrac{10}{%d}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (Rtr, sf(E), sf(E * 10 / Rtr)), '1M+1A'),
     P(1, 1, r'寫出把 S 由 Q 移至 P 時 %s 的變化範圍。' % VO, r'State the range of %s as S is moved from Q to P.' % VO,
       r'由 0 增至 %s V \quad 1' % sf(E), r'From 0 up to %s V \quad 1' % sf(E), '1')],
    fig=potfig('%s V' % sf(E), 0.2)))

# DS7 熱敏電阻 R–T 圖，火警警報
E, R = 9.0, 4.0
RT7 = lambda t: 16 * 2 ** (-t / 25)
V50 = E * R / (R + RT7(50))
Vtr = 6.0
Rt_tr = R * (E - Vtr) / Vtr
t_tr = 25 * math.log2(16 / Rt_tr)
assert abs(t_tr - 75) < 1e-9
gz = graph(100, 16, 10, 8, r'$\theta$ / $^\circ$C', r'$R$ / k$\Omega$', [(t, RT7(t)) for t in range(0, 101, 5)], W_=6.0, H=4.8)
Q.append(sq(2, T,
    r'圖 1 顯示一個熱敏電阻器 T 的電阻 $R$ 隨溫度 $\theta$ 的變化。T 與 %s 的固定電阻器串聯，接到 %s V 的電池，輸出電壓 %s 取自固定電阻器兩端，用作火警警報器的感應電路。%s' % (kO(R), sf(E), VO, NZ),
    r'Figure 1 shows how the resistance $R$ of a thermistor T varies with temperature $\theta$. T is connected in series with a %s fixed resistor and a %s V battery, and the output voltage %s is taken across the fixed resistor. The circuit is the sensing part of a fire alarm. %s' % (kO(R), sf(E), VO, NE),
    [P(2, 2, r'求 50 °C 時的 %s。' % VO, r'Find %s at 50 °C.' % VO,
       r'由圖，50 °C 時 $R_T=%s$ k$\Omega$ \quad 1A\\$V_\text{out}=\dfrac{%s}{%s+%s}\times%s=%s$ V \quad 1A' % (sf(RT7(50)), sf(R), sf(R), sf(RT7(50)), sf(E), sf(V50)),
       r'From the graph, $R_T=%s$ k$\Omega$ at 50 °C \quad 1A\\$V_\text{out}=\dfrac{%s}{%s+%s}\times%s=%s$ V \quad 1A' % (sf(RT7(50)), sf(R), sf(R), sf(RT7(50)), sf(E), sf(V50)), '1A+1A'),
     P(3, 3, r'當 %s 達到 %s V 時警報器便會響起。求警報器響起時的溫度。' % (VO, sf(Vtr)), r'The alarm sounds when %s reaches %s V. Find the temperature at which the alarm sounds.' % (VO, sf(Vtr)),
       r'T 兩端電壓 $=%s-%s=%s$ V \quad 1M\\$R_T=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A\\由圖，溫度 $=%d$ °C \quad 1A' % (sf(E), sf(Vtr), sf(E - Vtr), sf(R), sf(E - Vtr), sf(Vtr), sf(Rt_tr), round(t_tr)),
       r'Voltage across T $=%s-%s=%s$ V \quad 1M\\$R_T=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A\\From the graph, temperature $=%d$ °C \quad 1A' % (sf(E), sf(Vtr), sf(E - Vtr), sf(R), sf(E - Vtr), sf(Vtr), sf(Rt_tr), round(t_tr)), '1M+1A+1A'),
     P(2, 2, r'若要警報器在較低溫度便響起，固定電阻器應較大還是較小？解釋你的答案。', r'If the alarm is to sound at a lower temperature, should the fixed resistor be larger or smaller? Explain your answer.',
       r'較大。 \quad 1\\在較低溫度 $R_T$ 較大；固定電阻較大時，它分得的電壓仍可達到 %s V。 \quad 1' % sf(Vtr),
       r'Larger. \quad 1\\At a lower temperature $R_T$ is larger; a larger fixed resistor can still take %s V. \quad 1' % sf(Vtr), '1+1')],
    fig=gz, cap_zh='圖 1', cap_en='Figure 1'))

# DS8 LDR 電阻–光強度圖，路燈
E, Rf = 6.0, 10
LR = lambda x: 400 / x
V50 = E * LR(50) / (Rf + LR(50))
Von = 4.0
Rl_on = Rf * Von / (E - Von)
I_on = 400 / Rl_on
Rf2 = LR(40) * (E - Von) / Von
gl = graph(100, 50, 10, 10, r'光強度 / lux', r'$R$ / k$\Omega$', [(x, LR(x)) for x in [8, 9, 10, 12, 14, 16, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100]], W_=5.0, H=5.0)
gle = gl.replace('光強度 / lux', 'light intensity / lux')
Q.append(sq(2, T,
    r'圖 1 顯示一個光敏電阻器 (LDR) 的電阻 $R$ 隨光強度的變化。一盞路燈的控制電路中，LDR 與 %d k$\Omega$ 的固定電阻器串聯，接到 %s V 的電源，輸出電壓 %s 取自 LDR 兩端。當 %s 升至 %s V 或以上時，路燈便會亮起。電源的內阻可略去不計。' % (Rf, sf(E), VO, VO, sf(Von)),
    r'Figure 1 shows how the resistance $R$ of a light-dependent resistor (LDR) varies with light intensity. In the control circuit of a street lamp, the LDR is connected in series with a %d k$\Omega$ fixed resistor and a %s V supply; the output voltage %s is taken across the LDR. The lamp switches on when %s rises to %s V or above. The supply has negligible internal resistance.' % (Rf, sf(E), VO, VO, sf(Von)),
    [P(2, 2, r'求光強度為 50 lux 時的 %s。' % VO, r'Find %s when the light intensity is 50 lux.' % VO,
       r'由圖 $R=%s$ k$\Omega$ \quad 1A\\$V_\text{out}=\dfrac{%s}{%d+%s}\times%s=%s$ V \quad 1A' % (sf(LR(50)), sf(LR(50)), Rf, sf(LR(50)), sf(E), sf(V50)),
       r'From the graph $R=%s$ k$\Omega$ \quad 1A\\$V_\text{out}=\dfrac{%s}{%d+%s}\times%s=%s$ V \quad 1A' % (sf(LR(50)), sf(LR(50)), Rf, sf(LR(50)), sf(E), sf(V50)), '1A+1A'),
     P(3, 3, r'求路燈亮起時的光強度。', r'Find the light intensity at which the lamp switches on.',
       r'固定電阻器兩端電壓 $=%s-%s=%s$ V \quad 1M\\$R_\text{LDR}=%d\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A\\由圖，光強度 $=%d$ lux \quad 1A' % (sf(E), sf(Von), sf(E - Von), Rf, sf(Von), sf(E - Von), sf(Rl_on), round(I_on)),
       r'Voltage across fixed resistor $=%s-%s=%s$ V \quad 1M\\$R_\text{LDR}=%d\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A\\From the graph, light intensity $=%d$ lux \quad 1A' % (sf(E), sf(Von), sf(E - Von), Rf, sf(Von), sf(E - Von), sf(Rl_on), round(I_on)), '1M+1A+1A'),
     P(2, 2, r'若要路燈在光強度為 40 lux 時便亮起，固定電阻器應換成多少？', r'If the lamp is to switch on when the light intensity is 40 lux, what should the fixed resistor be changed to?',
       r'40 lux 時 $R_\text{LDR}=%s$ k$\Omega$ \quad 1M\\$R=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A' % (sf(LR(40)), sf(LR(40)), sf(E - Von), sf(Von), sf(Rf2)),
       r'At 40 lux $R_\text{LDR}=%s$ k$\Omega$ \quad 1M\\$R=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A' % (sf(LR(40)), sf(LR(40)), sf(E - Von), sf(Von), sf(Rf2)), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1', **figs2(gl, gle)))

# DS9 負載效應
E, R0, RL = 12, 10, 10
Rp = R0 * RL / (R0 + RL)
VL = E * Rp / (R0 + Rp)
Q.append(sq(2, T,
    r'一個由兩個 %d k$\Omega$ 電阻器組成的分壓器接到 %d V 的電池。%s一名學生把一個電阻為 %d k$\Omega$ 的裝置接在下方電阻器的兩端，如圖所示。' % (R0, E, NZ, RL),
    r'A potential divider made of two %d k$\Omega$ resistors is connected to a %d V battery. %s A student connects a device of resistance %d k$\Omega$ across the lower resistor, as shown.' % (R0, E, NE, RL),
    [P(1, 1, r'接上裝置前，下方電阻器兩端的電壓是多少？', r'What is the voltage across the lower resistor before the device is connected?',
       r'%s V \quad 1A' % sf(E / 2), r'%s V \quad 1A' % sf(E / 2), '1A'),
     P(2, 2, r'求接上裝置後裝置兩端的電壓。', r'Find the voltage across the device after it is connected.',
       r'並聯電阻 $=\dfrac{%d\times%d}{%d+%d}=%s$ k$\Omega$ \quad 1M\\$V=\dfrac{%s}{%d+%s}\times%d=%s$ V \quad 1A' % (R0, RL, R0, RL, sf(Rp), sf(Rp), R0, sf(Rp), E, sf(VL)),
       r'Parallel resistance $=\dfrac{%d\times%d}{%d+%d}=%s$ k$\Omega$ \quad 1M\\$V=\dfrac{%s}{%d+%s}\times%d=%s$ V \quad 1A' % (R0, RL, R0, RL, sf(Rp), sf(Rp), R0, sf(Rp), E, sf(VL)), '1M+1A'),
     P(2, 3, r'解釋為何接上裝置後該電壓會下降。', r'Explain why this voltage falls after the device is connected.',
       r'裝置與下方電阻器並聯，令下半部的電阻減小。 \quad 1\\下半部佔總電阻的比例減小，所以分得的電壓減少。 \quad 1',
       r'The device is in parallel with the lower resistor, so the resistance of the lower part decreases. \quad 1\\The lower part is now a smaller fraction of the total resistance, so it takes a smaller share of the voltage. \quad 1', '1+1'),
     P(1, 2, r'若改用兩個 1.0 k$\Omega$ 的電阻器組成分壓器，接上同一裝置後輸出電壓會較接近 %s V。簡單解釋。' % sf(E / 2),
       r'If two 1.0 k$\Omega$ resistors are used for the divider instead, the output with the same device connected is closer to %s V. Explain briefly.' % sf(E / 2),
       r'裝置電阻遠大於 1.0 k$\Omega$，並聯後下半部電阻幾乎不變。 \quad 1', r'The device resistance is much larger than 1.0 k$\Omega$, so the lower part’s resistance hardly changes. \quad 1', '1')],
    **figs2(dv(('R', '%d k$\\Omega$' % R0), ('R', '%d k$\\Omega$' % R0), '%d V' % E, load=('R', '裝置')),
            dv(('R', '%d k$\\Omega$' % R0), ('R', '%d k$\\Omega$' % R0), '%d V' % E, load=('R', 'device')))))

# DS10 電橋與熱敏電阻器
E, L1, L2, Rr = 6.0, 5.0, 5.0, 4.0
VP = E * L2 / (L1 + L2)
Rt60 = 1.0
VQ = E * Rt60 / (Rr + Rt60)
Q.append(sq(2, T,
    r'圖示兩組分壓器並聯，接到 %s V 的電池。左邊由兩個 %s 電阻器組成；右邊由 %s 的電阻器和熱敏電阻器 T 組成。伏特計接在 P 和 Q 之間。%s%s' % (sf(E), kO(L1), kO(Rr), NZV, TH_ZH),
    r'The figure shows two potential dividers connected in parallel to a %s V battery. The left one consists of two %s resistors; the right one consists of a %s resistor and a thermistor T. The voltmeter is connected between P and Q. %s %s' % (sf(E), kO(L1), kO(Rr), NEV, TH_EN),
    [P(2, 2, r'在 30 °C 時 T 的電阻為 %s。解釋為何此時伏特計的讀數為零。' % kO(Rr), r'At 30 °C the resistance of T is %s. Explain why the voltmeter reads zero at this temperature.' % kO(Rr),
       r'兩邊上下兩個電阻相等，各分得 %s V。 \quad 1\\P 和 Q 下方部分的電壓相同，所以兩點之間沒有電壓差。 \quad 1' % sf(E / 2),
       r'In each branch the two resistances are equal, so each takes %s V. \quad 1\\The lower parts at P and Q have the same voltage, so there is no voltage between the two points. \quad 1' % sf(E / 2), '1+1'),
     P(3, 3, r'在 60 °C 時 T 的電阻為 %s。求伏特計的讀數。' % kO(Rt60), r'At 60 °C the resistance of T is %s. Find the voltmeter reading.' % kO(Rt60),
       r'T 兩端電壓 $=\dfrac{%s}{%s+%s}\times%s=%s$ V \quad 1M\\左邊下方電壓 $=%s$ V \quad 1M\\讀數 $=%s-%s=%s$ V \quad 1A' % (sf(Rt60), sf(Rr), sf(Rt60), sf(E), sf(VQ), sf(VP), sf(VP), sf(VQ), sf(VP - VQ)),
       r'Voltage across T $=\dfrac{%s}{%s+%s}\times%s=%s$ V \quad 1M\\Voltage across lower left resistor $=%s$ V \quad 1M\\Reading $=%s-%s=%s$ V \quad 1A' % (sf(Rt60), sf(Rr), sf(Rt60), sf(E), sf(VQ), sf(VP), sf(VP), sf(VQ), sf(VP - VQ)), '1M+1M+1A'),
     P(1, 1, r'溫度由 60 °C 再上升時，伏特計的讀數會怎樣改變？', r'How does the voltmeter reading change as the temperature rises further above 60 °C?',
       r'增加（T 的電壓繼續減少）。 \quad 1', r'It increases (the voltage across T keeps decreasing). \quad 1', '1')],
    fig=bridge(('R', kO(L1)), ('R', kO(L2)), ('R', kO(Rr)), ('th', 'T'), '%s V' % sf(E))))

# DS11 防盜光束警報
E, R, Rlit, Rdark, Vtr = 5.0, 3.2, 0.80, 80, 3.0
vlit, vdark = E * Rlit / (R + Rlit), E * Rdark / (R + Rdark)
Q.append(sq(2, T,
    r'一個防盜警報器中，一束光照射一個光敏電阻器 (LDR)。LDR 與 %s 的固定電阻器串聯，接到 %s V 的電池。%sLDR 被照亮時的電阻為 %s，光束被擋住時為 %d k$\Omega$。當警報器輸入端的電壓超過 %s V 時，警報器便會響起（通過警報器的電流可略）。' % (kO(R), sf(E), NZ, '800 $\\Omega$', Rdark, sf(Vtr)),
    r'In a burglar alarm, a light beam shines on a light-dependent resistor (LDR). The LDR is connected in series with a %s fixed resistor and a %s V battery. %s The resistance of the LDR is %s when lit and %d k$\Omega$ when the beam is blocked. The alarm sounds when the voltage at its input exceeds %s V (the current through the alarm is negligible).' % (kO(R), sf(E), NE, '800 $\\Omega$', Rdark, sf(Vtr)),
    [P(2, 3, r'警報器的輸入端應接在 LDR 兩端還是固定電阻器兩端？解釋你的答案。', r'Should the input of the alarm be connected across the LDR or across the fixed resistor? Explain your answer.',
       r'接在 LDR 兩端。 \quad 1\\光束被擋住時 LDR 的電阻大增，它兩端的電壓增加，才會超過 %s V。 \quad 1' % sf(Vtr),
       r'Across the LDR. \quad 1\\When the beam is blocked the LDR’s resistance rises greatly, so the voltage across it increases and can exceed %s V. \quad 1' % sf(Vtr), '1+1'),
     P(3, 3, r'計算 LDR 被照亮時和光束被擋住時 LDR 兩端的電壓。', r'Calculate the voltage across the LDR when it is lit and when the beam is blocked.',
       r'照亮：$\dfrac{0.80}{%s+0.80}\times%s$ \quad 1M\\$=%s$ V \quad 1A\\擋住：$\dfrac{%d}{%s+%d}\times%s=%s$ V \quad 1A' % (sf(R), sf(E), sf(vlit), Rdark, sf(R), Rdark, sf(E), sf(vdark)),
       r'Lit: $\dfrac{0.80}{%s+0.80}\times%s$ \quad 1M\\$=%s$ V \quad 1A\\Blocked: $\dfrac{%d}{%s+%d}\times%s=%s$ V \quad 1A' % (sf(R), sf(E), sf(vlit), Rdark, sf(R), Rdark, sf(E), sf(vdark)), '1M+1A+1A'),
     P(1, 1, r'根據 (b) 的結果，說明警報器是否能正常運作。', r'Based on the results of (b), state whether the alarm works properly.',
       r'能。照亮時 %s V $<$ %s V，不響；擋住時 %s V $>$ %s V，響起。 \quad 1' % (sf(vlit), sf(Vtr), sf(vdark), sf(Vtr)),
       r'Yes. Lit: %s V $<$ %s V, no sound; blocked: %s V $>$ %s V, it sounds. \quad 1' % (sf(vlit), sf(Vtr), sf(vdark), sf(Vtr)), '1')]))

# DS12 溫度表：非均勻刻度
E, R = 3.0, 1.0
tab = [(0, 27), (20, 12), (40, 5.3), (60, 2.5), (80, 1.3)]
v20 = E * R / (R + 12)
v40 = E * R / (R + 5.3)
v60 = E * R / (R + 2.5)
Q.append(sq(2, T,
    r'下表列出一個熱敏電阻器在不同溫度下的電阻。一名學生把它與 %s 的固定電阻器串聯，接到 %s V 的電池，並以固定電阻器兩端的電壓 %s 顯示溫度，製成一個簡單的電子溫度計。%s' % (kO(R), sf(E), VO, NZ),
    r'The table shows the resistance of a thermistor at different temperatures. A student connects it in series with a %s fixed resistor and a %s V battery, and uses the voltage %s across the fixed resistor to indicate temperature, making a simple electronic thermometer. %s' % (kO(R), sf(E), VO, NE),
    [P(3, 3, r'計算 20 °C、40 °C 和 60 °C 時的 %s。' % VO, r'Calculate %s at 20 °C, 40 °C and 60 °C.' % VO,
       r'$V_\text{out}=\dfrac{%s}{%s+R_T}\times%s$ \quad 1M\\20 °C：%s V；40 °C：%s V \quad 1A\\60 °C：%s V \quad 1A' % (sf(R), sf(R), sf(E), sf(v20), sf(v40), sf(v60)),
       r'$V_\text{out}=\dfrac{%s}{%s+R_T}\times%s$ \quad 1M\\20 °C: %s V; 40 °C: %s V \quad 1A\\60 °C: %s V \quad 1A' % (sf(R), sf(R), sf(E), sf(v20), sf(v40), sf(v60)), '1M+1A+1A'),
     P(2, 2, r'用 (a) 的結果說明這個溫度計的刻度是否均勻。', r'Use the results of (a) to state whether the scale of this thermometer is uniform.',
       r'不均勻。 \quad 1\\20 °C 至 40 °C 增加 %s V，40 °C 至 60 °C 卻增加 %s V（每 20 °C 的變化不相同）。 \quad 1' % (sf(v40 - v20), sf(v60 - v40)),
       r'Not uniform. \quad 1\\From 20 °C to 40 °C it rises by %s V, but from 40 °C to 60 °C by %s V (equal temperature steps give unequal changes). \quad 1' % (sf(v40 - v20), sf(v60 - v40)), '1+1')],
    **figs2(table([('溫度 / °C', [str(t) for t, _ in tab]), (r'電阻 / k$\Omega$', [sf(r) for _, r in tab])], hw=2.6),
            table([('temperature / °C', [str(t) for t, _ in tab]), (r'resistance / k$\Omega$', [sf(r) for _, r in tab])], hw=3.2))))

# DS13 設計分壓器
E, Ra, Rb = 9.0, 3.3, 1.0
Vo = E * Rb / (Ra + Rb)
I1 = E / (Ra + Rb)
Q.append(sq(2, T,
    r'一名學生要從一個 %s V 的電池得到約 2 V 的電壓，供給一個電阻極高的裝置。%s他用一個 %s 和一個 %s 的電阻器組成分壓器。' % (sf(E), NZ, kO(Ra), kO(Rb)),
    r'A student wants to obtain about 2 V from a %s V battery for a device of very high resistance. %s He makes a potential divider from a %s resistor and a %s resistor.' % (sf(E), NE, kO(Ra), kO(Rb)),
    [P(1, 1, r'裝置應接在哪一個電阻器的兩端？', r'Across which resistor should the device be connected?',
       r'%s 的電阻器 \quad 1' % kO(Rb), r'the %s resistor \quad 1' % kO(Rb), '1'),
     P(2, 2, r'計算裝置兩端的電壓。', r'Calculate the voltage across the device.',
       r'$V=\dfrac{%s}{%s+%s}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (sf(Rb), sf(Ra), sf(Rb), sf(E), sf(Vo)),
       r'$V=\dfrac{%s}{%s+%s}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (sf(Rb), sf(Ra), sf(Rb), sf(E), sf(Vo)), '1M+1A'),
     P(2, 3, r'另一名學生改用 33 k$\Omega$ 和 10 k$\Omega$ 的電阻器，輸出電壓相同。計算兩個分壓器中流經電池的電流，並指出改用較大電阻器的一個好處。',
       r'Another student uses 33 k$\Omega$ and 10 k$\Omega$ resistors instead and gets the same output. Calculate the current from the battery in each divider, and state one advantage of using the larger resistors.',
       r'$\dfrac{%s}{4.3\times10^{3}}=%s$ mA；$\dfrac{%s}{43\times10^{3}}=%s$ mA \quad 1A\\電流較小，電池可用較長時間。 \quad 1' % (sf(E), sf(I1), sf(E), sf(I1 / 10)),
       r'$\dfrac{%s}{4.3\times10^{3}}=%s$ mA; $\dfrac{%s}{43\times10^{3}}=%s$ mA \quad 1A\\The current is smaller, so the battery lasts longer. \quad 1' % (sf(E), sf(I1), sf(E), sf(I1 / 10)), '1A+1')]))

# DS14 魚缸加熱器
E, R, Von = 12, 6.0, 4.0
Rt24 = R * (E - Von) / Von
Q.append(sq(2, T,
    r'圖示一個魚缸加熱器的控制電路。熱敏電阻器 T 浸在水中，與 %s 的固定電阻器 R 串聯，接到 %d V 的電池，輸出電壓 %s 取自 R 兩端。%s%s當 %s 降至 %s V 以下時，加熱器便會開啟。' % (kO(R), E, VO, NZ, TH_ZH, VO, sf(Von)),
    r'The figure shows the control circuit of an aquarium heater. A thermistor T is immersed in the water and connected in series with a %s fixed resistor R and a %d V battery. The output voltage %s is taken across R. %s %s The heater switches on when %s falls below %s V.' % (kO(R), E, VO, NE, TH_EN, VO, sf(Von)),
    [P(2, 3, r'解釋水溫下降時 %s 怎樣改變。' % VO, r'Explain how %s changes as the water cools.' % VO,
       r'T 的電阻增加，總電阻增加，電流減少。 \quad 1\\$V_\text{out}=IR$ 減少。 \quad 1', r'The resistance of T increases, so the total resistance increases and the current decreases. \quad 1\\$V_\text{out}=IR$ decreases. \quad 1', '1+1'),
     P(2, 2, r'加熱器在水溫降至 24 °C 時開啟。求 T 在 24 °C 時的電阻。', r'The heater switches on when the water cools to 24 °C. Find the resistance of T at 24 °C.',
       r'T 兩端電壓 $=%d-%s=%s$ V \quad 1M\\$R_T=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A' % (E, sf(Von), sf(E - Von), sf(R), sf(E - Von), sf(Von), sf(Rt24)),
       r'Voltage across T $=%d-%s=%s$ V \quad 1M\\$R_T=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A' % (E, sf(Von), sf(E - Von), sf(R), sf(E - Von), sf(Von), sf(Rt24)), '1M+1A'),
     P(2, 2, r'若要水溫保持在較高的溫度（即加熱器在較高溫度便開啟），R 應增大還是減小？解釋你的答案。', r'To keep the water at a higher temperature (the heater switches on at a higher temperature), should R be increased or decreased? Explain your answer.',
       r'減小。 \quad 1\\較高溫度時 $R_T$ 較小，R 也要較小，%s 才會在該溫度降至 %s V。 \quad 1' % (VO, sf(Von)),
       r'Decreased. \quad 1\\At a higher temperature $R_T$ is smaller, so R must also be smaller for %s to fall to %s V at that temperature. \quad 1' % (VO, sf(Von)), '1+1')],
    fig=dv(('th', 'T'), ('R', 'R'), '%d V' % E, out='bot')))

# DS15 手機自動亮度
E, R = 3.0, 2.0
cases = [('昏暗房間', 'dim room', 18), ('辦公室', 'office', 4.0), ('陽光下', 'sunlight', 0.50)]
vs = [E * r / (R + r) for _, _, r in cases]
Q.append(sq(2, T,
    r'一部手機用光敏電阻器 (LDR) 感應環境光度，以調校屏幕亮度。LDR 與 %s 的固定電阻器串聯，接到 %s V 的電源，輸出電壓 %s 取自 LDR 兩端。電源的內阻可略去不計。下表列出 LDR 在三種環境下的電阻。' % (kO(R), sf(E), VO),
    r'A mobile phone uses a light-dependent resistor (LDR) to sense the surrounding light level and adjust the screen brightness. The LDR is connected in series with a %s fixed resistor and a %s V supply, and the output voltage %s is taken across the LDR. The supply has negligible internal resistance. The table shows the resistance of the LDR in three surroundings.' % (kO(R), sf(E), VO),
    [P(3, 3, r'計算每種環境下的 %s。' % VO, r'Calculate %s in each surrounding.' % VO,
       r'$V_\text{out}=\dfrac{R_\text{LDR}}{R_\text{LDR}+%s}\times%s$ \quad 1M\\昏暗房間 %s V，辦公室 %s V \quad 1A\\陽光下 %s V \quad 1A' % (sf(R), sf(E), sf(vs[0]), sf(vs[1]), sf(vs[2])),
       r'$V_\text{out}=\dfrac{R_\text{LDR}}{R_\text{LDR}+%s}\times%s$ \quad 1M\\dim room %s V, office %s V \quad 1A\\sunlight %s V \quad 1A' % (sf(R), sf(E), sf(vs[0]), sf(vs[1]), sf(vs[2])), '1M+1A+1A'),
     P(2, 3, r'解釋為何環境越光，%s 越小。' % VO, r'Explain why %s is smaller in brighter surroundings.' % VO,
       r'越光，LDR 的電阻越小。 \quad 1\\LDR 佔總電阻的比例越小，分得的電壓越小。 \quad 1', r'The brighter it is, the smaller the LDR’s resistance. \quad 1\\The LDR is a smaller fraction of the total resistance, so it takes a smaller share of the voltage. \quad 1', '1+1')],
    **figs2(table([('環境', [c[0] for c in cases]), (r'LDR 電阻 / k$\Omega$', [sf(c[2]) for c in cases])], hw=2.8, cw=1.7),
            table([('surroundings', [c[1] for c in cases]), (r'LDR resistance / k$\Omega$', [sf(c[2]) for c in cases])], hw=3.6, cw=1.7))))

# DS16 三個電阻器的分接點
E, rs = 9.0, (1.0, 2.0, 3.0)
I = E / sum(rs)
Q.append(sq(2, T,
    r'圖示三個電阻器串聯，接到 %s V 的電池，各接點為 P、Q、R、S。%s輸出端沒有接上任何東西。' % (sf(E), NZ),
    r'The figure shows three resistors in series connected to a %s V battery, with junctions P, Q, R and S. %s Nothing is connected to the outputs.' % (sf(E), NE),
    [P(2, 2, r'求流經電阻器的電流。', r'Find the current through the resistors.',
       r'$I=\dfrac{%s}{(1.0+2.0+3.0)\times10^{3}}$ \quad 1M\\$=%s$ mA \quad 1A' % (sf(E), sf(I)),
       r'$I=\dfrac{%s}{(1.0+2.0+3.0)\times10^{3}}$ \quad 1M\\$=%s$ mA \quad 1A' % (sf(E), sf(I)), '1M+1A'),
     P(2, 2, r'求 Q 與 S 之間及 R 與 S 之間的電壓。', r'Find the voltage between Q and S and that between R and S.',
       r'Q–S：$%s\times(2.0+3.0)=%s$ V \quad 1A\\R–S：$%s\times3.0=%s$ V \quad 1A' % (sf(I), sf(I * 5), sf(I), sf(I * 3)),
       r'Q–S: $%s\times(2.0+3.0)=%s$ V \quad 1A\\R–S: $%s\times3.0=%s$ V \quad 1A' % (sf(I), sf(I * 5), sf(I), sf(I * 3)), '1A+1A'),
     P(1, 1, r'要得到 %s V 的輸出，應使用哪兩個接點？' % sf(I * 2), r'Which two junctions should be used to obtain an output of %s V?' % sf(I * 2),
       r'Q 和 R \quad 1', r'Q and R \quad 1', '1')],
    fig=chain([kO(rs[0]), kO(rs[1]), kO(rs[2])], '%s V' % sf(E))))

# DS17 兩個條件求 R1、R2（難）
E, Va, RL, Vb = 10, 6.0, 12, 4.0
R2 = 15.0
R1 = 2 / 3 * R2
Rp = R2 * RL / (R2 + RL)
assert abs(E * R2 / (R1 + R2) - Va) < 1e-9 and abs(E * Rp / (R1 + Rp) - Vb) < 1e-9
It = E / (R1 + Rp)
Q.append(sq(3, T,
    r'一個由電阻器 $R_1$（上方）和 $R_2$（下方）組成的分壓器接到 %d V 的電池，$R_2$ 兩端的電壓為 %s V。%s把一個 %d k$\Omega$ 的裝置接在 $R_2$ 兩端後，裝置兩端的電壓變為 %s V。' % (E, sf(Va), NZ, RL, sf(Vb)),
    r'A potential divider made of resistors $R_1$ (upper) and $R_2$ (lower) is connected to a %d V battery, and the voltage across $R_2$ is %s V. %s After a %d k$\Omega$ device is connected across $R_2$, the voltage across the device becomes %s V.' % (E, sf(Va), NE, RL, sf(Vb)),
    [P(2, 2, r'證明 $R_1=\dfrac{2}{3}R_2$。', r'Show that $R_1=\dfrac{2}{3}R_2$.',
       r'$R_1$ 兩端電壓 $=10-6.0=4.0$ V \quad 1M\\$\dfrac{R_1}{R_2}=\dfrac{4.0}{6.0}=\dfrac{2}{3}$ \quad 1',
       r'Voltage across $R_1$ $=10-6.0=4.0$ V \quad 1M\\$\dfrac{R_1}{R_2}=\dfrac{4.0}{6.0}=\dfrac{2}{3}$ \quad 1', '1M+1'),
     P(3, 4, r'求 $R_1$ 和 $R_2$。', r'Find $R_1$ and $R_2$.',
       r'接上裝置後 $\dfrac{R_1}{R_\text{並}}=\dfrac{6.0}{4.0}$，$R_\text{並}=\dfrac{2}{3}R_1=\dfrac{4}{9}R_2$ \quad 1M\\$\dfrac{12R_2}{R_2+12}=\dfrac{4}{9}R_2$ \quad 1M\\$R_2=$ %s k$\Omega$，$R_1=$ %s k$\Omega$ \quad 1A' % (sf(R2), sf(R1)),
       r'With the device, $\dfrac{R_1}{R_\text{par}}=\dfrac{6.0}{4.0}$, so $R_\text{par}=\dfrac{2}{3}R_1=\dfrac{4}{9}R_2$ \quad 1M\\$\dfrac{12R_2}{R_2+12}=\dfrac{4}{9}R_2$ \quad 1M\\$R_2=$ %s k$\Omega$, $R_1=$ %s k$\Omega$ \quad 1A' % (sf(R2), sf(R1)), '1M+1M+1A'),
     P(2, 2, r'求接上裝置後電池輸出的電流。', r'Find the current from the battery after the device is connected.',
       r'$R_\text{總}=%s+%s=%s$ k$\Omega$ \quad 1M\\$I=%s$ mA \quad 1A' % (sf(R1), sf(Rp, 3), sf(R1 + Rp, 3), sf(It)),
       r'$R_\text{total}=%s+%s=%s$ k$\Omega$ \quad 1M\\$I=%s$ mA \quad 1A' % (sf(R1), sf(Rp, 3), sf(R1 + Rp, 3), sf(It)), '1M+1A')]))

# DS18 靈敏度：選擇固定電阻（難）
E, Rc, Rh = 6.0, 10, 2.0
def chg(R):
    return E * R / (R + Rh) - E * R / (R + Rc)
Q.append(sq(3, T,
    r'一個熱敏電阻器的電阻在 20 °C 時為 %d k$\Omega$，在 60 °C 時為 %s。它與固定電阻器 R 串聯，接到 %s V 的電池，輸出電壓 %s 取自 R 兩端。%s下表列出 R 取兩個不同值時，溫度由 20 °C 升至 60 °C 時 %s 的增加量。' % (Rc, kO(Rh), sf(E), VO, NZ, VO),
    r'The resistance of a thermistor is %d k$\Omega$ at 20 °C and %s at 60 °C. It is connected in series with a fixed resistor R and a %s V battery, and the output voltage %s is taken across R. %s The table shows the increase in %s when the temperature rises from 20 °C to 60 °C for two values of R.' % (Rc, kO(Rh), sf(E), VO, NE, VO),
    [P(3, 3, r'若 R $=4.5$ k$\Omega$，求 20 °C 和 60 °C 時的 %s，從而求 %s 的增加量。' % (VO, VO), r'If R $=4.5$ k$\Omega$, find %s at 20 °C and at 60 °C, and hence the increase in %s.' % (VO, VO),
       r'20 °C：$\dfrac{4.5}{4.5+%d}\times%s=%s$ V \quad 1A\\60 °C：$\dfrac{4.5}{4.5+%s}\times%s=%s$ V \quad 1A\\增加 %s V \quad 1A' % (Rc, sf(E), sf(E * 4.5 / 14.5, 3), sf(Rh), sf(E), sf(E * 4.5 / 6.5, 3), sf(chg(4.5))),
       r'20 °C: $\dfrac{4.5}{4.5+%d}\times%s=%s$ V \quad 1A\\60 °C: $\dfrac{4.5}{4.5+%s}\times%s=%s$ V \quad 1A\\Increase $=%s$ V \quad 1A' % (Rc, sf(E), sf(E * 4.5 / 14.5, 3), sf(Rh), sf(E), sf(E * 4.5 / 6.5, 3), sf(chg(4.5))), '1A+1A+1A'),
     P(1, 1, r'在三個 R 值中，哪一個令電路對溫度最靈敏？', r'Which of the three values of R makes the circuit most sensitive to temperature?',
       r'4.5 k$\Omega$（%s 的變化最大） \quad 1' % VO, r'4.5 k$\Omega$ (largest change in %s) \quad 1' % VO, '1'),
     P(2, 3, r'解釋為何 R $=20$ k$\Omega$ 時 %s 的變化較小。' % VO, r'Explain why the change in %s is smaller when R $=20$ k$\Omega$.' % VO,
       r'R 遠大於熱敏電阻器的電阻，總電阻主要由 R 決定。 \quad 1\\熱敏電阻器改變時電流及 %s 變化不大（R 一直分得電池電壓的大部分，%s 只由 %s V 升至 %s V）。 \quad 1' % (VO, VO, sf(E * 20 / 30), sf(E * 20 / 22)),
       r'R is much larger than the thermistor’s resistance, so the total resistance is mainly set by R. \quad 1\\When the thermistor changes, the current and %s change little (R always takes most of the battery voltage; %s only rises from %s V to %s V). \quad 1' % (VO, VO, sf(E * 20 / 30), sf(E * 20 / 22)), '1+1')],
    **figs2(table([(r'R / k$\Omega$', ['1.0', '20']), (r'%s 的增加 / V' % VO, [sf(chg(1.0)), sf(chg(20))])], hw=2.8, cw=1.4),
            table([(r'R / k$\Omega$', ['1.0', '20']), (r'increase in %s / V' % VO, [sf(chg(1.0)), sf(chg(20))])], hw=3.4, cw=1.4))))

# DS19 電橋量度溫度（難）
E, L1, L2, Rv = 6.0, 2.0, 3.0, 6.0
Rt = Rv * L2 / L1
tab19 = [(10, 15), (20, 9.0), (30, 5.6), (40, 3.6)]
Q.append(sq(3, T,
    r'圖示一個量度溫度的電路。左邊由 %s 和 %s 的電阻器組成；右邊由可變電阻器 X 和熱敏電阻器 T 組成。伏特計接在 P 和 Q 之間。%s調節 X 直至伏特計讀數為零，此時 X 為 %s。下表列出 T 在不同溫度下的電阻。' % (kO(L1), kO(L2), NZV, kO(Rv)),
    r'The figure shows a circuit for measuring temperature. The left branch consists of %s and %s resistors; the right branch consists of a variable resistor X and a thermistor T. The voltmeter is connected between P and Q. %s X is adjusted until the voltmeter reads zero; X is then %s. The table shows the resistance of T at different temperatures.' % (kO(L1), kO(L2), NEV, kO(Rv)),
    [P(2, 2, r'解釋為何伏特計讀數為零時 $\dfrac{R_T}{R_X}=\dfrac{%s}{%s}$。' % (sf(L2), sf(L1)), r'Explain why $\dfrac{R_T}{R_X}=\dfrac{%s}{%s}$ when the voltmeter reads zero.' % (sf(L2), sf(L1)),
       r'讀數為零即 T 兩端的電壓等於 %s 電阻器兩端的電壓。 \quad 1\\兩邊電壓相同，各自按電阻比分壓，所以電阻比相等。 \quad 1' % kO(L2),
       r'A zero reading means the voltage across T equals that across the %s resistor. \quad 1\\Both branches have the same voltage and divide it in proportion to resistance, so the ratios are equal. \quad 1' % kO(L2), '1+1'),
     P(2, 2, r'求 T 的電阻及其溫度。', r'Find the resistance of T and its temperature.',
       r'$R_T=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A\\由表，溫度 $=20$ °C \quad 1A' % (sf(Rv), sf(L2), sf(L1), sf(Rt)),
       r'$R_T=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A\\From the table, temperature $=20$ °C \quad 1A' % (sf(Rv), sf(L2), sf(L1), sf(Rt)), '1A+1A'),
     P(1, 2, r'指出這個方法的結果為何不受電池電壓影響。', r'State why the result of this method does not depend on the battery voltage.',
       r'平衡條件只取決於電阻比；改變電池電壓時兩邊的電壓按相同比例改變，讀數仍為零。 \quad 1',
       r'The balance condition depends only on resistance ratios; changing the battery voltage changes both sides in the same proportion, so the reading stays zero. \quad 1', '1')],
    **figs2(bridge(('R', kO(L1)), ('R', kO(L2)), ('vR', 'X'), ('th', 'T'), '%s V' % sf(E)).replace(r'\end{tikzpicture}', '') +
            r'\begin{scope}[shift={(8.2,2.9)}]' + table([('溫度 / °C', [str(t) for t, _ in tab19]), (r'$R_T$ / k$\Omega$', [sf(r) for _, r in tab19])], hw=1.9, cw=0.95).replace(PIC, '') .replace(END, '') + r'\end{scope}\end{tikzpicture}',
            bridge(('R', kO(L1)), ('R', kO(L2)), ('vR', 'X'), ('th', 'T'), '%s V' % sf(E)).replace(r'\end{tikzpicture}', '') +
            r'\begin{scope}[shift={(8.2,2.9)}]' + table([('temp. / °C', [str(t) for t, _ in tab19]), (r'$R_T$ / k$\Omega$', [sf(r) for _, r in tab19])], hw=1.9, cw=0.95).replace(PIC, '').replace(END, '') + r'\end{scope}\end{tikzpicture}')))

# DS20 霜凍警報設計（難）
E, Vtr, R0, R10 = 9.0, 5.0, 20, 12
Rf = R0 * (E - Vtr) / Vtr
v10 = E * R10 / (R10 + Rf)
Q.append(sq(3, T,
    r'一名學生用一個熱敏電阻器 T 和一個固定電阻器 R 設計霜凍警報器的感應電路，接到 %s V 的電池。%s%s警報器輸入端的電壓達到 %s V 或以上時便會響起（通過警報器的電流可略）。T 在 0 °C 時的電阻為 %d k$\Omega$，在 10 °C 時為 %d k$\Omega$。' % (sf(E), NZ, TH_ZH, sf(Vtr), R0, R10),
    r'A student designs the sensing circuit of a frost alarm using a thermistor T and a fixed resistor R connected to a %s V battery. %s %s The alarm sounds when the voltage at its input reaches %s V or above (the current through the alarm is negligible). The resistance of T is %d k$\Omega$ at 0 °C and %d k$\Omega$ at 10 °C.' % (sf(E), NE, TH_EN, sf(Vtr), R0, R10),
    [P(2, 3, r'警報器應接在 T 兩端還是 R 兩端？解釋你的答案。', r'Should the alarm be connected across T or across R? Explain your answer.',
       r'接在 T 兩端。 \quad 1\\溫度下降時 T 的電阻增加，T 兩端的電壓增加。 \quad 1', r'Across T. \quad 1\\As the temperature falls, the resistance of T increases, so the voltage across T increases. \quad 1', '1+1'),
     P(2, 2, r'要令警報器在 0 °C 時剛好響起，求 R。', r'Find R so that the alarm just sounds at 0 °C.',
       r'R 兩端電壓 $=%s-%s=%s$ V \quad 1M\\$R=%d\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A' % (sf(E), sf(Vtr), sf(E - Vtr), R0, sf(E - Vtr), sf(Vtr), sf(Rf)),
       r'Voltage across R $=%s-%s=%s$ V \quad 1M\\$R=%d\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A' % (sf(E), sf(Vtr), sf(E - Vtr), R0, sf(E - Vtr), sf(Vtr), sf(Rf)), '1M+1A'),
     P(2, 2, r'用 (b) 的 R，證明警報器在 10 °C 時不會響起。', r'Using R from (b), show that the alarm does not sound at 10 °C.',
       r'$V_T=\dfrac{%d}{%d+%s}\times%s$ \quad 1M\\$=%s$ V $<$ %s V，不會響起 \quad 1A' % (R10, R10, sf(Rf), sf(E), sf(v10), sf(Vtr)),
       r'$V_T=\dfrac{%d}{%d+%s}\times%s$ \quad 1M\\$=%s$ V $<$ %s V, so it does not sound \quad 1A' % (R10, R10, sf(Rf), sf(E), sf(v10), sf(Vtr)), '1M+1A')]))

# =====================================================================
# SQ：電路分析（10 題）
# =====================================================================
T = 'analysis'

# AS1
E, R1, R2, R3 = 10, 5.0, 10, 10
Rp = R2 * R3 / (R2 + R3)
Rt_ = R1 + Rp
I = E / Rt_
Q.append(sq(1, T,
    r'在圖示的電路中，$R_1=$ %s，$R_2=R_3=$ %s，電池電壓為 %s V。%s' % (Om(R1), Om(R2), sf(E), NZV),
    r'In the circuit shown, $R_1=$ %s, $R_2=R_3=$ %s and the battery voltage is %s V. %s' % (Om(R1), Om(R2), sf(E), NEV),
    [P(2, 2, r'求電路的總電阻。', r'Find the total resistance of the circuit.',
       r'$R_\text{並}=\dfrac{%s}{2}=%s\ \Omega$ \quad 1M\\$R=%s+%s=%s\ \Omega$ \quad 1A' % (sf(R2), sf(Rp), sf(R1), sf(Rp), sf(Rt_)),
       r'$R_\text{par}=\dfrac{%s}{2}=%s\ \Omega$ \quad 1M\\$R=%s+%s=%s\ \Omega$ \quad 1A' % (sf(R2), sf(Rp), sf(R1), sf(Rp), sf(Rt_)), '1M+1A'),
     P(1, 1, r'求安培計的讀數。', r'Find the ammeter reading.',
       r'$I=\dfrac{%s}{%s}=%s$ A \quad 1A' % (sf(E), sf(Rt_), sf(I)), r'$I=\dfrac{%s}{%s}=%s$ A \quad 1A' % (sf(E), sf(Rt_), sf(I)), '1A'),
     P(2, 2, r'求流經 $R_2$ 的電流。', r'Find the current through $R_2$.',
       r'並聯部分電壓 $=%s\times%s=%s$ V \quad 1M\\$I_2=\dfrac{%s}{%s}=%s$ A \quad 1A' % (sf(I), sf(Rp), sf(I * Rp), sf(I * Rp), sf(R2), sf(I * Rp / R2)),
       r'Voltage across parallel part $=%s\times%s=%s$ V \quad 1M\\$I_2=\dfrac{%s}{%s}=%s$ A \quad 1A' % (sf(I), sf(Rp), sf(I * Rp), sf(I * Rp), sf(R2), sf(I * Rp / R2)), '1M+1A')],
    fig=sp(('R', '$R_1$'), [[('R', '$R_2$')], [('R', '$R_3$')]], '%s V' % sf(E))))

# AS2 熱敏電阻器串聯電路
E, R, Rt = 4.5, 1.0, 2.0
I = E / (R + Rt)
Q.append(sq(1, T,
    r'在圖示的電路中，熱敏電阻器 T 與 %s 的電阻器串聯，接到 %s V 的電池；伏特計接在固定電阻器兩端。%s%s在室溫下 T 的電阻為 %s。' % (kO(R), sf(E), NZV, TH_ZH, kO(Rt)),
    r'In the circuit shown, a thermistor T is connected in series with a %s resistor and a %s V battery; the voltmeter is connected across the fixed resistor. %s %s At room temperature the resistance of T is %s.' % (kO(R), sf(E), NEV, TH_EN, kO(Rt)),
    [P(2, 2, r'求室溫下安培計的讀數。', r'Find the ammeter reading at room temperature.',
       r'$I=\dfrac{%s}{(%s+%s)\times10^{3}}$ \quad 1M\\$=%s$ mA \quad 1A' % (sf(E), sf(R), sf(Rt), sf(I)),
       r'$I=\dfrac{%s}{(%s+%s)\times10^{3}}$ \quad 1M\\$=%s$ mA \quad 1A' % (sf(E), sf(R), sf(Rt), sf(I)), '1M+1A'),
     P(1, 1, r'求室溫下伏特計的讀數。', r'Find the voltmeter reading at room temperature.',
       r'$V=(%s\times10^{-3})(%s\times10^{3})=%s$ V \quad 1A' % (sf(I), sf(R), sf(I * R)),
       r'$V=(%s\times10^{-3})(%s\times10^{3})=%s$ V \quad 1A' % (sf(I), sf(R), sf(I * R)), '1A'),
     P(2, 2, r'把 T 放入熱水中。描述並解釋兩個電錶讀數的變化。', r'T is put into hot water. Describe and explain the changes in the readings of the two meters.',
       r'T 的電阻減小，總電阻減小，安培計讀數增加。 \quad 1\\伏特計讀數 $=IR$ 亦增加。 \quad 1',
       r'The resistance of T falls, so the total resistance falls and the ammeter reading increases. \quad 1\\The voltmeter reading $IR$ also increases. \quad 1', '1+1')],
    fig=loop([('th', 'T'), ('R', kO(R))], '%s V' % sf(E), vm=[(1, 2)])))

# AS3 三個並聯電阻器
E, rs = 6.0, (10, 20, 20)
Is = [E / r for r in rs]
Q.append(sq(1, T,
    r'三個電阻分別為 10 $\Omega$、20 $\Omega$ 和 20 $\Omega$ 的電阻器並聯，接到 %s V 的電池。%s' % (sf(E), NZ),
    r'Three resistors of 10 $\Omega$, 20 $\Omega$ and 20 $\Omega$ are connected in parallel to a %s V battery. %s' % (sf(E), NE),
    [P(2, 2, r'求流經每個電阻器的電流。', r'Find the current through each resistor.',
       r'每個電阻器的電壓都是 %s V \quad 1M\\10 $\Omega$：%s A；20 $\Omega$：各 %s A \quad 1A' % (sf(E), sf(Is[0]), sf(Is[1])),
       r'Each resistor has %s V across it \quad 1M\\10 $\Omega$: %s A; 20 $\Omega$: %s A each \quad 1A' % (sf(E), sf(Is[0]), sf(Is[1])), '1M+1A'),
     P(1, 1, r'求電池輸出的總電流。', r'Find the total current from the battery.',
       r'$I=%s$ A \quad 1A' % sf(sum(Is)), r'$I=%s$ A \quad 1A' % sf(sum(Is)), '1A'),
     P(1, 1, r'由此求並聯組合的等效電阻。', r'Hence find the equivalent resistance of the combination.',
       r'$R=\dfrac{%s}{%s}=%s\ \Omega$ \quad 1A' % (sf(E), sf(sum(Is)), sf(E / sum(Is))), r'$R=\dfrac{%s}{%s}=%s\ \Omega$ \quad 1A' % (sf(E), sf(sum(Is)), sf(E / sum(Is))), '1A')]))

# AS4 支路含兩個電阻器
E, R1, R2, R3, R4 = 14, 4.0, 6.0, 2.0, 4.0
Rb = R3 + R4
Rp = R2 * Rb / (R2 + Rb)
I = E / (R1 + Rp)
Vp = I * Rp
I34 = Vp / Rb
Q.append(sq(2, T,
    r'在圖示的電路中，$R_1=$ %s，$R_2=$ %s，$R_3=$ %s，$R_4=$ %s，電池電壓為 %d V。%s' % (Om(R1), Om(R2), Om(R3), Om(R4), E, NZV),
    r'In the circuit shown, $R_1=$ %s, $R_2=$ %s, $R_3=$ %s, $R_4=$ %s and the battery voltage is %d V. %s' % (Om(R1), Om(R2), Om(R3), Om(R4), E, NEV),
    [P(2, 2, r'求電路的總電阻。', r'Find the total resistance of the circuit.',
       r'$R_3+R_4=%s\ \Omega$，與 $R_2$ 並聯 $=%s\ \Omega$ \quad 1M\\總電阻 $=%s\ \Omega$ \quad 1A' % (sf(Rb), sf(Rp), sf(R1 + Rp)),
       r'$R_3+R_4=%s\ \Omega$, in parallel with $R_2$ gives $%s\ \Omega$ \quad 1M\\Total resistance $=%s\ \Omega$ \quad 1A' % (sf(Rb), sf(Rp), sf(R1 + Rp)), '1M+1A'),
     P(1, 1, r'求安培計的讀數。', r'Find the ammeter reading.',
       r'$I=\dfrac{%d}{%s}=%s$ A \quad 1A' % (E, sf(R1 + Rp), sf(I)), r'$I=\dfrac{%d}{%s}=%s$ A \quad 1A' % (E, sf(R1 + Rp), sf(I)), '1A'),
     P(3, 3, r'求 $R_4$ 兩端的電壓。', r'Find the voltage across $R_4$.',
       r'並聯部分電壓 $=%s\times%s=%s$ V \quad 1M\\$R_3$、$R_4$ 支路電流 $=\dfrac{%s}{%s}=%s$ A \quad 1M\\$V_4=%s\times%s=%s$ V \quad 1A' % (sf(I), sf(Rp), sf(Vp), sf(Vp), sf(Rb), sf(I34), sf(I34), sf(R4), sf(I34 * R4)),
       r'Voltage across parallel part $=%s\times%s=%s$ V \quad 1M\\Current in the $R_3$, $R_4$ branch $=\dfrac{%s}{%s}=%s$ A \quad 1M\\$V_4=%s\times%s=%s$ V \quad 1A' % (sf(I), sf(Rp), sf(Vp), sf(Vp), sf(Rb), sf(I34), sf(I34), sf(R4), sf(I34 * R4)), '1M+1M+1A')],
    fig=sp(('R', '$R_1$'), [[('R', '$R_2$')], [('R', '$R_3$'), ('R', '$R_4$')]], '%d V' % E)))

# AS5 開關閉合
E, R1, R2, R3 = 12, 4.0, 12, 12
Ia = E / (R1 + R2)
Rp = R2 * R3 / (R2 + R3)
Ib = E / (R1 + Rp)
Q.append(sq(2, T,
    r'在圖示的電路中，$R_1=$ %s，$R_2=R_3=%d\ \Omega$，電池電壓為 %s V。開關 S 與 $R_3$ 串聯。%s' % (Om(R1), R2, sf(E), NZV),
    r'In the circuit shown, $R_1=$ %s, $R_2=R_3=%d\ \Omega$ and the battery voltage is %s V. Switch S is in series with $R_3$. %s' % (Om(R1), R2, sf(E), NEV),
    [P(2, 2, r'S 斷開時，求安培計的讀數及 $R_2$ 兩端的電壓。', r'With S open, find the ammeter reading and the voltage across $R_2$.',
       r'$I=\dfrac{%s}{%s+%d}=%s$ A \quad 1A\\$V_2=%s\times%d=%s$ V \quad 1A' % (sf(E), sf(R1), R2, sf(Ia), sf(Ia), R2, sf(Ia * R2)),
       r'$I=\dfrac{%s}{%s+%d}=%s$ A \quad 1A\\$V_2=%s\times%d=%s$ V \quad 1A' % (sf(E), sf(R1), R2, sf(Ia), sf(Ia), R2, sf(Ia * R2)), '1A+1A'),
     P(3, 3, r'S 閉合後，求安培計的讀數及 $R_2$ 兩端的電壓。', r'After S is closed, find the ammeter reading and the voltage across $R_2$.',
       r'$R_2$、$R_3$ 並聯 $=%s\ \Omega$ \quad 1M\\$I=\dfrac{%s}{%s+%s}=%s$ A \quad 1A\\$V_2=%s\times%s=%s$ V \quad 1A' % (sf(Rp), sf(E), sf(R1), sf(Rp), sf(Ib), sf(Ib), sf(Rp), sf(Ib * Rp)),
       r'$R_2$ and $R_3$ in parallel $=%s\ \Omega$ \quad 1M\\$I=\dfrac{%s}{%s+%s}=%s$ A \quad 1A\\$V_2=%s\times%s=%s$ V \quad 1A' % (sf(Rp), sf(E), sf(R1), sf(Rp), sf(Ib), sf(Ib), sf(Rp), sf(Ib * Rp)), '1M+1A+1A'),
     P(2, 2, r'解釋為何 S 閉合後 $R_1$ 兩端的電壓增加。', r'Explain why the voltage across $R_1$ increases after S is closed.',
       r'並聯後電路總電阻減小，電流增加。 \quad 1\\$R_1$ 不變，$V_1=IR_1$ 增加。 \quad 1', r'The total resistance decreases, so the current increases. \quad 1\\$R_1$ is unchanged, so $V_1=IR_1$ increases. \quad 1', '1+1')],
    fig=sp(('R', '$R_1$'), [[('R', '$R_2$')], [('R', '$R_3$'), ('S', 'S')]], '%s V' % sf(E))))

# AS6 LDR 與燈並聯
E, Rs, RL, Rb = 9.0, 6.0, 12, 4.0
Vd = E * RL / (Rs + RL)
Rp = RL * Rb / (RL + Rb)
Vb = E * Rp / (Rs + Rp)
Q.append(sq(2, T,
    r'在圖示的電路中，一盞電阻為 %d $\Omega$ 的燈 L（假設電阻不變）與光敏電阻器 (LDR) 並聯，再與 %s 的電阻器 R 串聯，接到 %s V 的電池。%s在黑暗中 LDR 的電阻極大，可視為斷路；在明亮的光下 LDR 的電阻為 %s。' % (RL, Om(Rs), sf(E), NZV, Om(Rb)),
    r'In the circuit shown, a lamp L of resistance %d $\Omega$ (assumed constant) is connected in parallel with a light-dependent resistor (LDR), and the combination is in series with a %s resistor R and a %s V battery. %s In the dark the LDR’s resistance is very large and it can be treated as an open circuit; in bright light its resistance is %s.' % (RL, Om(Rs), sf(E), NEV, Om(Rb)),
    [P(2, 2, r'求在黑暗中 L 兩端的電壓。', r'Find the voltage across L in the dark.',
       r'$V_L=\dfrac{%d}{%s+%d}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (RL, sf(Rs), RL, sf(E), sf(Vd)),
       r'$V_L=\dfrac{%d}{%s+%d}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (RL, sf(Rs), RL, sf(E), sf(Vd)), '1M+1A'),
     P(3, 3, r'求在明亮的光下 L 兩端的電壓及流經 L 的電流。', r'Find the voltage across L and the current through L in bright light.',
       r'並聯部分 $=\dfrac{%d\times%s}{%d+%s}=%s\ \Omega$ \quad 1M\\$V_L=\dfrac{%s}{%s+%s}\times%s=%s$ V \quad 1A\\$I_L=\dfrac{%s}{%d}=%s$ A \quad 1A' % (RL, sf(Rb), RL, sf(Rb), sf(Rp), sf(Rp), sf(Rs), sf(Rp), sf(E), sf(Vb), sf(Vb), RL, sf(Vb / RL)),
       r'Parallel part $=\dfrac{%d\times%s}{%d+%s}=%s\ \Omega$ \quad 1M\\$V_L=\dfrac{%s}{%s+%s}\times%s=%s$ V \quad 1A\\$I_L=\dfrac{%s}{%d}=%s$ A \quad 1A' % (RL, sf(Rb), RL, sf(Rb), sf(Rp), sf(Rp), sf(Rs), sf(Rp), sf(E), sf(Vb), sf(Vb), RL, sf(Vb / RL)), '1M+1A+1A'),
     P(1, 1, r'由黑暗變為明亮時，L 的亮度怎樣改變？', r'How does the brightness of L change from dark to bright?',
       r'變暗（電壓由 %s V 降至 %s V） \quad 1' % (sf(Vd), sf(Vb)), r'It becomes dimmer (voltage falls from %s V to %s V). \quad 1' % (sf(Vd), sf(Vb)), '1')],
    fig=sp(('R', 'R'), [[('ldr', 'LDR')], [('L', 'L')]], '%s V' % sf(E), am=False)))

# AS7 由電錶讀數求電阻
E, Vp, I, R2 = 6.0, 4.0, 0.50, 12
R1 = (E - Vp) / I
I2 = Vp / R2
I3 = I - I2
R3 = Vp / I3
Q.append(sq(2, T,
    r'在圖示的電路中，電池電壓為 %s V，$R_2=%d\ \Omega$。%s伏特計（跨並聯部分）的讀數為 %s V，安培計的讀數為 %s A。' % (sf(E), R2, NZV, sf(Vp), sf(I)),
    r'In the circuit shown, the battery voltage is %s V and $R_2=%d\ \Omega$. %s The voltmeter (across the parallel part) reads %s V and the ammeter reads %s A.' % (sf(E), R2, NEV, sf(Vp), sf(I)),
    [P(2, 2, r'求 $R_1$。', r'Find $R_1$.',
       r'$V_1=%s-%s=%s$ V \quad 1M\\$R_1=\dfrac{%s}{%s}=%s\ \Omega$ \quad 1A' % (sf(E), sf(Vp), sf(E - Vp), sf(E - Vp), sf(I), sf(R1)),
       r'$V_1=%s-%s=%s$ V \quad 1M\\$R_1=\dfrac{%s}{%s}=%s\ \Omega$ \quad 1A' % (sf(E), sf(Vp), sf(E - Vp), sf(E - Vp), sf(I), sf(R1)), '1M+1A'),
     P(3, 3, r'求 $R_3$。', r'Find $R_3$.',
       r'$I_2=\dfrac{%s}{%d}=%s$ A \quad 1M\\$I_3=%s-%s=%s$ A \quad 1M\\$R_3=\dfrac{%s}{%s}=%s\ \Omega$ \quad 1A' % (sf(Vp), R2, sf(I2, 3), sf(I), sf(I2, 3), sf(I3, 3), sf(Vp), sf(I3, 3), sf(R3)),
       r'$I_2=\dfrac{%s}{%d}=%s$ A \quad 1M\\$I_3=%s-%s=%s$ A \quad 1M\\$R_3=\dfrac{%s}{%s}=%s\ \Omega$ \quad 1A' % (sf(Vp), R2, sf(I2, 3), sf(I), sf(I2, 3), sf(I3, 3), sf(Vp), sf(I3, 3), sf(R3)), '1M+1M+1A')],
    fig=sp(('R', '$R_1$'), [[('R', '$R_2$')], [('R', '$R_3$')]], '%s V' % sf(E), vm='par')))

# AS8 熱敏電阻器在並聯支路
E, Rs, R = 9.0, 3.0, 6.0
Rt20, Rt50 = 6.0, 2.0
Rp20 = R * Rt20 / (R + Rt20)
V20 = E * Rp20 / (Rs + Rp20)
Rp50 = R * Rt50 / (R + Rt50)
V50 = E * Rp50 / (Rs + Rp50)
Q.append(sq(2, T,
    r'在圖示的電路中，熱敏電阻器 T 與 %s 的電阻器並聯，再與 %s 的電阻器串聯，接到 %s V 的電池。%s%sT 在 20 °C 時的電阻為 %s，在 50 °C 時為 %s。' % (kO(R), kO(Rs), sf(E), NZV, TH_ZH, kO(Rt20), kO(Rt50)),
    r'In the circuit shown, a thermistor T is connected in parallel with a %s resistor, and the combination is in series with a %s resistor and a %s V battery. %s %s The resistance of T is %s at 20 °C and %s at 50 °C.' % (kO(R), kO(Rs), sf(E), NEV, TH_EN, kO(Rt20), kO(Rt50)),
    [P(3, 3, r'求 20 °C 時伏特計（跨並聯部分）的讀數及流經 T 的電流。', r'Find the voltmeter reading (across the parallel part) and the current through T at 20 °C.',
       r'並聯部分 $=%s$ k$\Omega$ \quad 1M\\$V=\dfrac{%s}{%s+%s}\times%s=%s$ V \quad 1A\\$I_T=\dfrac{%s}{%s\times10^{3}}=%s$ mA \quad 1A' % (sf(Rp20), sf(Rp20), sf(Rs), sf(Rp20), sf(E), sf(V20), sf(V20), sf(Rt20), sf(V20 / Rt20)),
       r'Parallel part $=%s$ k$\Omega$ \quad 1M\\$V=\dfrac{%s}{%s+%s}\times%s=%s$ V \quad 1A\\$I_T=\dfrac{%s}{%s\times10^{3}}=%s$ mA \quad 1A' % (sf(Rp20), sf(Rp20), sf(Rs), sf(Rp20), sf(E), sf(V20), sf(V20), sf(Rt20), sf(V20 / Rt20)), '1M+1A+1A'),
     P(2, 2, r'求 50 °C 時伏特計的讀數。', r'Find the voltmeter reading at 50 °C.',
       r'並聯部分 $=\dfrac{%s\times%s}{%s+%s}=%s$ k$\Omega$ \quad 1M\\$V=%s$ V \quad 1A' % (sf(R), sf(Rt50), sf(R), sf(Rt50), sf(Rp50), sf(V50)),
       r'Parallel part $=\dfrac{%s\times%s}{%s+%s}=%s$ k$\Omega$ \quad 1M\\$V=%s$ V \quad 1A' % (sf(R), sf(Rt50), sf(R), sf(Rt50), sf(Rp50), sf(V50)), '1M+1A'),
     P(2, 2, r'解釋為何溫度上升時，%s 電阻器兩端的電壓增加。' % kO(Rs), r'Explain why the voltage across the %s resistor increases when the temperature rises.' % kO(Rs),
       r'T 的電阻減小，並聯部分電阻減小，總電流增加。 \quad 1\\%s 電阻器的電壓 $=IR$ 增加（或：並聯部分分得的電壓減少）。 \quad 1' % kO(Rs),
       r'The resistance of T falls, so the parallel part has less resistance and the total current increases. \quad 1\\The voltage $IR$ across the %s resistor increases (or: the parallel part takes a smaller share). \quad 1' % kO(Rs), '1+1')],
    fig=sp(('R', kO(Rs)), [[('th', 'T')], [('R', kO(R))]], '%s V' % sf(E), am=False, vm='par')))

# AS9 兩次電流讀數求電池電壓及 Rx（難）
I1, I2, R = 0.50, 0.80, 12
Rx = (I2 * R / 2 - I1 * R) / (I1 - I2)
E = I1 * (Rx + R)
assert abs(E - I2 * (Rx + R / 2)) < 1e-9
Q.append(sq(3, T,
    r'在圖示的電路中，電阻器 X 與一個 %s 的電阻器 $R_2$ 串聯，接到電池；開關 S 與另一個 %s 的電阻器 $R_3$ 串聯，接在 $R_2$ 兩端。%s電池電壓 $V$ 和 X 的電阻 $R_X$ 都未知。S 斷開時安培計讀數為 %s A；S 閉合時讀數為 %s A。' % (Om(R), Om(R), NZV, sf(I1), sf(I2)),
    r'In the circuit shown, resistor X is connected in series with a %s resistor $R_2$ and a battery; switch S in series with another %s resistor $R_3$ is connected across $R_2$. %s The battery voltage $V$ and the resistance $R_X$ of X are unknown. With S open the ammeter reads %s A; with S closed it reads %s A.' % (Om(R), Om(R), NEV, sf(I1), sf(I2)),
    [P(2, 2, r'寫出兩條聯繫 $V$ 和 $R_X$ 的方程。', r'Write down two equations relating $V$ and $R_X$.',
       r'S 斷開：$V=%s(R_X+%s)$ \quad 1\\S 閉合：$V=%s(R_X+%s)$ \quad 1' % (sf(I1), sf(R), sf(I2), sf(R / 2)),
       r'S open: $V=%s(R_X+%s)$ \quad 1\\S closed: $V=%s(R_X+%s)$ \quad 1' % (sf(I1), sf(R), sf(I2), sf(R / 2)), '1+1'),
     P(2, 3, r'求 $R_X$ 和 $V$。', r'Find $R_X$ and $V$.',
       r'$%s R_X+%s=%s R_X+%s$，$R_X=%s\ \Omega$ \quad 1A\\$V=%s$ V \quad 1A' % (sf(I1), sf(I1 * R), sf(I2), sf(I2 * R / 2), sf(Rx), sf(E)),
       r'$%s R_X+%s=%s R_X+%s$, $R_X=%s\ \Omega$ \quad 1A\\$V=%s$ V \quad 1A' % (sf(I1), sf(I1 * R), sf(I2), sf(I2 * R / 2), sf(Rx), sf(E)), '1A+1A'),
     P(1, 1, r'求 S 閉合時 X 兩端的電壓。', r'Find the voltage across X when S is closed.',
       r'$%s\times%s=%s$ V \quad 1A' % (sf(I2), sf(Rx), sf(I2 * Rx)), r'$%s\times%s=%s$ V \quad 1A' % (sf(I2), sf(Rx), sf(I2 * Rx)), '1A')],
    fig=sp(('R', 'X'), [[('R', '$R_2$')], [('R', '$R_3$'), ('S', 'S')]], '$V$')))

# AS10 由伏特計推斷溫度（難）
E, R1, R2, V1 = 12, 2.0, 6.0, 6.0
I = V1 / R1
Vp = E - V1
IT = I - Vp / R2
RT = Vp / IT
tab10 = [(20, 6.0), (30, 4.2), (40, 3.0), (50, 2.2), (60, 1.6)]
assert abs(RT - 3.0) < 1e-9
Q.append(sq(3, T,
    r'在圖示的電路中，%s 的電阻器 $R_1$ 與並聯的 %s 電阻器 $R_2$ 和熱敏電阻器 T 串聯，接到 %d V 的電池。%s伏特計（跨 $R_1$）的讀數為 %s V。下表列出 T 在不同溫度下的電阻。' % (kO(R1), kO(R2), E, NZV, sf(V1)),
    r'In the circuit shown, a %s resistor $R_1$ is connected in series with a %s resistor $R_2$ and a thermistor T in parallel, and the circuit is connected to a %d V battery. %s The voltmeter (across $R_1$) reads %s V. The table shows the resistance of T at different temperatures.' % (kO(R1), kO(R2), E, NEV, sf(V1)),
    [P(1, 1, r'求流經 $R_1$ 的電流。', r'Find the current through $R_1$.',
       r'$I=\dfrac{%s}{%s\times10^{3}}=%s$ mA \quad 1A' % (sf(V1), sf(R1), sf(I)), r'$I=\dfrac{%s}{%s\times10^{3}}=%s$ mA \quad 1A' % (sf(V1), sf(R1), sf(I)), '1A'),
     P(3, 3, r'求 T 的電阻。', r'Find the resistance of T.',
       r'並聯部分電壓 $=%d-%s=%s$ V；$I_2=\dfrac{%s}{%s}=%s$ mA \quad 1M\\$I_T=%s-%s=%s$ mA \quad 1M\\$R_T=\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A' % (E, sf(V1), sf(Vp), sf(Vp), sf(R2), sf(Vp / R2), sf(I), sf(Vp / R2), sf(IT), sf(Vp), sf(IT), sf(RT)),
       r'Voltage across parallel part $=%d-%s=%s$ V; $I_2=\dfrac{%s}{%s}=%s$ mA \quad 1M\\$I_T=%s-%s=%s$ mA \quad 1M\\$R_T=\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A' % (E, sf(V1), sf(Vp), sf(Vp), sf(R2), sf(Vp / R2), sf(I), sf(Vp / R2), sf(IT), sf(Vp), sf(IT), sf(RT)), '1M+1M+1A'),
     P(1, 1, r'由表推斷 T 的溫度。', r'Deduce the temperature of T from the table.',
       r'40 °C \quad 1A', r'40 °C \quad 1A', '1A')],
    **figs2(sp(('R', '$R_1$'), [[('R', '$R_2$')], [('th', 'T')]], '%d V' % E, am=False, vm='ser').replace(END, '') +
            r'\begin{scope}[shift={(7.4,1.2)}]' + table([('溫度 / °C', [str(t) for t, _ in tab10]), (r'$R_T$ / k$\Omega$', [sf(r) for _, r in tab10])], hw=1.9, cw=0.9).replace(PIC, '').replace(END, '') + r'\end{scope}' + END,
            sp(('R', '$R_1$'), [[('R', '$R_2$')], [('th', 'T')]], '%d V' % E, am=False, vm='ser').replace(END, '') +
            r'\begin{scope}[shift={(7.4,1.2)}]' + table([('temp. / °C', [str(t) for t, _ in tab10]), (r'$R_T$ / k$\Omega$', [sf(r) for _, r in tab10])], hw=1.9, cw=0.9).replace(PIC, '').replace(END, '') + r'\end{scope}' + END)))

# =====================================================================
# S：分壓器（13 題）
# =====================================================================
T = 'divider'

E, a, b = 15, 2.0, 3.0
Q.append(S(1, T, 2, 2,
    r'一個 %s 和一個 %s 的電阻器串聯，接到 %d V 的電池，組成分壓器。%s求 %s 電阻器兩端的電壓。' % (kO(a), kO(b), E, NZ, kO(b)),
    r'A %s resistor and a %s resistor are connected in series to a %d V battery to form a potential divider. %s Find the voltage across the %s resistor.' % (kO(a), kO(b), E, NE, kO(b)),
    r'$V=\dfrac{%s}{%s+%s}\times%d$ \quad 1M\\$=%s$ V \quad 1A' % (sf(b), sf(a), sf(b), E, sf(E * b / (a + b))),
    r'$V=\dfrac{%s}{%s+%s}\times%d$ \quad 1M\\$=%s$ V \quad 1A' % (sf(b), sf(a), sf(b), E, sf(E * b / (a + b)))))

E, R1, Vo = 6.0, 4.7, 2.0
R2 = R1 * Vo / (E - Vo)
Q.append(S(1, T, 2, 2,
    r'一個分壓器由上方的 %s 電阻器和下方的電阻器 $R_2$ 組成，接到 %s V 的電池。%s要令 $R_2$ 兩端的電壓為 %s V，求 $R_2$。' % (kO(R1), sf(E), NZ, sf(Vo)),
    r'A potential divider consists of a %s resistor at the top and a resistor $R_2$ at the bottom, connected to a %s V battery. %s Find $R_2$ so that the voltage across $R_2$ is %s V.' % (kO(R1), sf(E), NE, sf(Vo)),
    r'$\dfrac{R_2}{%s}=\dfrac{%s}{%s-%s}$ \quad 1M\\$R_2=$ %s k$\Omega$ \quad 1A' % (sf(R1), sf(Vo), sf(E), sf(Vo), sf(R2)),
    r'$\dfrac{R_2}{%s}=\dfrac{%s}{%s-%s}$ \quad 1M\\$R_2=$ %s k$\Omega$ \quad 1A' % (sf(R1), sf(Vo), sf(E), sf(Vo), sf(R2))))

E, Rt, R = 5.0, 8.0, 2.0
Q.append(S(1, T, 2, 2,
    r'在某溫度下，一個熱敏電阻器的電阻為 %s。它與 %s 的電阻器串聯，接到 %s V 的電池。%s求熱敏電阻器兩端的電壓。' % (kO(Rt), kO(R), sf(E), NZ),
    r'At a certain temperature the resistance of a thermistor is %s. It is connected in series with a %s resistor and a %s V battery. %s Find the voltage across the thermistor.' % (kO(Rt), kO(R), sf(E), NE),
    r'$V_T=\dfrac{%s}{%s+%s}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (sf(Rt), sf(Rt), sf(R), sf(E), sf(E * Rt / (Rt + R))),
    r'$V_T=\dfrac{%s}{%s+%s}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (sf(Rt), sf(Rt), sf(R), sf(E), sf(E * Rt / (Rt + R)))))

E, Rl, R = 9.0, 1.2, 4.8
I = E / (Rl + R)
Q.append(S(1, T, 3, 3,
    r'一個光敏電阻器 (LDR) 在光照下的電阻為 %s。它與 %s 的電阻器串聯，接到 %s V 的電池。%s求電路中的電流及 LDR 兩端的電壓。' % (kO(Rl), kO(R), sf(E), NZ),
    r'The resistance of a light-dependent resistor (LDR) under illumination is %s. It is connected in series with a %s resistor and a %s V battery. %s Find the current in the circuit and the voltage across the LDR.' % (kO(Rl), kO(R), sf(E), NE),
    r'$I=\dfrac{%s}{(%s+%s)\times10^{3}}$ \quad 1M\\$=%s$ mA \quad 1A\\$V_\text{LDR}=(%s\times10^{-3})(%s\times10^{3})=%s$ V \quad 1A' % (sf(E), sf(Rl), sf(R), sf(I), sf(I), sf(Rl), sf(I * Rl)),
    r'$I=\dfrac{%s}{(%s+%s)\times10^{3}}$ \quad 1M\\$=%s$ mA \quad 1A\\$V_\text{LDR}=(%s\times10^{-3})(%s\times10^{3})=%s$ V \quad 1A' % (sf(E), sf(Rl), sf(R), sf(I), sf(I), sf(Rl), sf(I * Rl))))

E, R2, Vo = 12, 1.5, 3.0
R1 = R2 * (E - Vo) / Vo
Q.append(S(2, T, 2, 2,
    r'一個電阻極高的裝置需要 %s V 的電壓。一名學生用 %d V 的電池和兩個電阻器組成分壓器，裝置接在 %s 的電阻器兩端。%s求另一個電阻器的電阻。' % (sf(Vo), E, kO(R2), NZ),
    r'A device of very high resistance needs a voltage of %s V. A student uses a %d V battery and two resistors to form a potential divider, with the device connected across a %s resistor. %s Find the resistance of the other resistor.' % (sf(Vo), E, kO(R2), NE),
    r'另一電阻器兩端電壓 $=%d-%s=%s$ V \quad 1M\\$R=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A' % (E, sf(Vo), sf(E - Vo), sf(R2), sf(E - Vo), sf(Vo), sf(R1)),
    r'Voltage across the other resistor $=%d-%s=%s$ V \quad 1M\\$R=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A' % (E, sf(Vo), sf(E - Vo), sf(R2), sf(E - Vo), sf(Vo), sf(R1))))

E, R, Vo = 9.0, 2.2, 6.0
Rt = R * (E - Vo) / Vo
Q.append(S(2, T, 2, 2,
    r'一個過熱警報器的感應電路由熱敏電阻器和 %s 的固定電阻器串聯組成，接到 %s V 的電池。%s當固定電阻器兩端的電壓達到 %s V 時，警報器便會響起。求此時熱敏電阻器的電阻。' % (kO(R), sf(E), NZ, sf(Vo)),
    r'The sensing circuit of an overheat alarm consists of a thermistor and a %s fixed resistor in series, connected to a %s V battery. %s The alarm sounds when the voltage across the fixed resistor reaches %s V. Find the resistance of the thermistor at that moment.' % (kO(R), sf(E), NE, sf(Vo)),
    r'熱敏電阻器兩端電壓 $=%s-%s=%s$ V \quad 1M\\$R_T=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A' % (sf(E), sf(Vo), sf(E - Vo), sf(R), sf(E - Vo), sf(Vo), sf(Rt)),
    r'Voltage across thermistor $=%s-%s=%s$ V \quad 1M\\$R_T=%s\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A' % (sf(E), sf(Vo), sf(E - Vo), sf(R), sf(E - Vo), sf(Vo), sf(Rt))))

E, R1, R2, RL = 9.0, 3.0, 6.0, 6.0
Rp = R2 * RL / (R2 + RL)
VL = E * Rp / (R1 + Rp)
Q.append(S(2, T, 3, 3,
    r'一個由 %s（上方）和 %s（下方）電阻器組成的分壓器接到 %s V 的電池。%s把一個 %s 的裝置接在下方電阻器兩端。求裝置兩端的電壓。' % (kO(R1), kO(R2), sf(E), NZ, kO(RL)),
    r'A potential divider made of %s (upper) and %s (lower) resistors is connected to a %s V battery. %s A %s device is connected across the lower resistor. Find the voltage across the device.' % (kO(R1), kO(R2), sf(E), NE, kO(RL)),
    r'並聯電阻 $=\dfrac{%s\times%s}{%s+%s}=%s$ k$\Omega$ \quad 1M\\$V=\dfrac{%s}{%s+%s}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (sf(R2), sf(RL), sf(R2), sf(RL), sf(Rp), sf(Rp), sf(R1), sf(Rp), sf(E), sf(VL)),
    r'Parallel resistance $=\dfrac{%s\times%s}{%s+%s}=%s$ k$\Omega$ \quad 1M\\$V=\dfrac{%s}{%s+%s}\times%s$ \quad 1M\\$=%s$ V \quad 1A' % (sf(R2), sf(RL), sf(R2), sf(RL), sf(Rp), sf(Rp), sf(R1), sf(Rp), sf(E), sf(VL))))

E, R, Rmin, Rmax = 6.0, 5.0, 1.0, 45
vmax, vmin = E * R / (R + Rmin), E * R / (R + Rmax)
Q.append(S(2, T, 3, 3,
    r'一個光敏電阻器 (LDR) 與 %s 的固定電阻器串聯，接到 %s V 的電池，輸出取自固定電阻器兩端。%sLDR 的電阻可由 %s 變至 %d k$\Omega$。求輸出電壓的最大值和最小值。' % (kO(R), sf(E), NZ, kO(Rmin), Rmax),
    r'A light-dependent resistor (LDR) is connected in series with a %s fixed resistor and a %s V battery; the output is taken across the fixed resistor. %s The resistance of the LDR varies from %s to %d k$\Omega$. Find the maximum and minimum output voltages.' % (kO(R), sf(E), NE, kO(Rmin), Rmax),
    r'LDR 電阻最小時輸出最大 \quad 1M\\最大 $=\dfrac{%s}{%s+%s}\times%s=%s$ V \quad 1A\\最小 $=\dfrac{%s}{%s+%d}\times%s=%s$ V \quad 1A' % (sf(R), sf(R), sf(Rmin), sf(E), sf(vmax), sf(R), sf(R), Rmax, sf(E), sf(vmin)),
    r'The output is largest when the LDR resistance is smallest \quad 1M\\Max $=\dfrac{%s}{%s+%s}\times%s=%s$ V \quad 1A\\Min $=\dfrac{%s}{%s+%d}\times%s=%s$ V \quad 1A' % (sf(R), sf(R), sf(Rmin), sf(E), sf(vmax), sf(R), sf(R), Rmax, sf(E), sf(vmin))))

E, Rtr, Vo = 4.5, 20, 1.8
Rx = Rtr * Vo / E
Q.append(S(2, T, 2, 2,
    r'一個總電阻為 %d $\Omega$ 的可變電阻器接到 %s V 的電池，用作分壓器，輸出取自滑動接頭與一端之間。%s輸出端沒有接上任何東西。要得到 %s V 的輸出，滑動接頭與該端之間的電阻應是多少？' % (Rtr, sf(E), NZ, sf(Vo)),
    r'A variable resistor of total resistance %d $\Omega$ is connected to a %s V battery and used as a potential divider; the output is taken between the sliding contact and one end. %s Nothing is connected to the output. What should the resistance between the sliding contact and that end be to give an output of %s V?' % (Rtr, sf(E), NE, sf(Vo)),
    r'$\dfrac{R}{%d}=\dfrac{%s}{%s}$ \quad 1M\\$R=%s\ \Omega$ \quad 1A' % (Rtr, sf(Vo), sf(E), sf(Rx)),
    r'$\dfrac{R}{%d}=\dfrac{%s}{%s}$ \quad 1M\\$R=%s\ \Omega$ \quad 1A' % (Rtr, sf(Vo), sf(E), sf(Rx))))

lt, lb, rt = 3.0, 6.0, 6.0
Rt = rt * lb / lt
Q.append(S(2, T, 2, 2,
    r'圖示兩組分壓器並聯，接到電池。左邊由 %s 和 %s 的電阻器組成；右邊由 %s 的電阻器和熱敏電阻器 T 組成。%s伏特計讀數為零。求 T 的電阻。' % (kO(lt), kO(lb), kO(rt), NZV),
    r'The figure shows two potential dividers connected in parallel to a battery. The left one has resistors of %s and %s; the right one has a %s resistor and a thermistor T. %s The voltmeter reads zero. Find the resistance of T.' % (kO(lt), kO(lb), kO(rt), NEV),
    r'讀數為零，兩邊電阻比相等：$\dfrac{R_T}{%s}=\dfrac{%s}{%s}$ \quad 1M\\$R_T=%s$ k$\Omega$ \quad 1A' % (sf(rt), sf(lb), sf(lt), sf(Rt)),
    r'Zero reading, so the ratios are equal: $\dfrac{R_T}{%s}=\dfrac{%s}{%s}$ \quad 1M\\$R_T=%s$ k$\Omega$ \quad 1A' % (sf(rt), sf(lb), sf(lt), sf(Rt)),
    fig=bridge(('R', kO(lt)), ('R', kO(lb)), ('R', kO(rt)), ('th', 'T'), '')))

E, R, V1, V2 = 9.0, 10, 3.0, 4.5
Ra, Rb = R * (E - V1) / V1, R * (E - V2) / V2
Q.append(S(2, T, 3, 3,
    r'一個熱敏電阻器與 %d k$\Omega$ 的固定電阻器串聯，接到 %s V 的電池。%s加熱熱敏電阻器後，固定電阻器兩端的電壓由 %s V 增至 %s V。求加熱前後熱敏電阻器的電阻。' % (R, sf(E), NZ, sf(V1), sf(V2)),
    r'A thermistor is connected in series with a %d k$\Omega$ fixed resistor and a %s V battery. %s After the thermistor is heated, the voltage across the fixed resistor rises from %s V to %s V. Find the resistance of the thermistor before and after heating.' % (R, sf(E), NE, sf(V1), sf(V2)),
    r'$R_T=%d\times\dfrac{%s-V_R}{V_R}$ \quad 1M\\加熱前 $=%d\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A\\加熱後 $=%d\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A' % (R, sf(E), R, sf(E - V1), sf(V1), sf(Ra), R, sf(E - V2), sf(V2), sf(Rb)),
    r'$R_T=%d\times\dfrac{%s-V_R}{V_R}$ \quad 1M\\Before $=%d\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A\\After $=%d\times\dfrac{%s}{%s}=%s$ k$\Omega$ \quad 1A' % (R, sf(E), R, sf(E - V1), sf(V1), sf(Ra), R, sf(E - V2), sf(V2), sf(Rb))))

E, V0, Rx, V1 = 6.0, 4.0, 6.0, 4.8
R1 = 6.0
R2 = 12.0
Rp = R1 * Rx / (R1 + Rx)
assert abs(E * R2 / (R1 + R2) - V0) < 1e-9 and abs(E * R2 / (Rp + R2) - V1) < 1e-9
Q.append(S(3, T, 3, 4,
    r'一個由電阻器 $R_1$（上方）和 $R_2$（下方）組成的分壓器接到 %s V 的電池，$R_2$ 兩端的電壓為 %s V。%s把一個 %s 的電阻器與 $R_1$ 並聯後，$R_2$ 兩端的電壓增至 %s V。求 $R_1$。' % (sf(E), sf(V0), NZ, kO(Rx), sf(V1)),
    r'A potential divider made of resistors $R_1$ (upper) and $R_2$ (lower) is connected to a %s V battery, and the voltage across $R_2$ is %s V. %s When a %s resistor is connected in parallel with $R_1$, the voltage across $R_2$ rises to %s V. Find $R_1$.' % (sf(E), sf(V0), NE, kO(Rx), sf(V1)),
    r'起初 $\dfrac{R_1}{R_2}=\dfrac{2.0}{4.0}$，$R_1=\dfrac{R_2}{2}$ \quad 1M\\並聯後 $\dfrac{R_\text{並}}{R_2}=\dfrac{1.2}{4.8}$，$R_\text{並}=\dfrac{R_2}{4}=\dfrac{R_1}{2}$ \quad 1M\\$\dfrac{6R_1}{R_1+6}=\dfrac{R_1}{2}$，$R_1=$ %s k$\Omega$ \quad 1A' % sf(R1),
    r'Initially $\dfrac{R_1}{R_2}=\dfrac{2.0}{4.0}$, so $R_1=\dfrac{R_2}{2}$ \quad 1M\\Afterwards $\dfrac{R_\text{par}}{R_2}=\dfrac{1.2}{4.8}$, so $R_\text{par}=\dfrac{R_2}{4}=\dfrac{R_1}{2}$ \quad 1M\\$\dfrac{6R_1}{R_1+6}=\dfrac{R_1}{2}$, $R_1=$ %s k$\Omega$ \quad 1A' % sf(R1)))

E, R, Ra, Rb = 9.0, 3.0, 6.0, 3.0
va, vb = E * R / (R + Ra), E * R / (R + Rb)
Q.append(S(3, T, 3, 3,
    r'一個熱敏電阻器與 %s 的固定電阻器串聯，接到 %s V 的電池，輸出取自固定電阻器兩端。%s溫度上升時，熱敏電阻器的電阻由 %s 減至 %s。求輸出電壓的增加量。' % (kO(R), sf(E), NZ, kO(Ra), kO(Rb)),
    r'A thermistor is connected in series with a %s fixed resistor and a %s V battery; the output is taken across the fixed resistor. %s When the temperature rises, the resistance of the thermistor decreases from %s to %s. Find the increase in the output voltage.' % (kO(R), sf(E), NE, kO(Ra), kO(Rb)),
    r'起初 $V=\dfrac{%s}{%s+%s}\times%s=%s$ V \quad 1M\\之後 $V=\dfrac{%s}{%s+%s}\times%s=%s$ V \quad 1M\\增加 %s V \quad 1A' % (sf(R), sf(R), sf(Ra), sf(E), sf(va), sf(R), sf(R), sf(Rb), sf(E), sf(vb), sf(vb - va)),
    r'Initially $V=\dfrac{%s}{%s+%s}\times%s=%s$ V \quad 1M\\Afterwards $V=\dfrac{%s}{%s+%s}\times%s=%s$ V \quad 1M\\Increase $=%s$ V \quad 1A' % (sf(R), sf(R), sf(Ra), sf(E), sf(va), sf(R), sf(R), sf(Rb), sf(E), sf(vb), sf(vb - va))))

# =====================================================================
# S：電路分析（7 題）
# =====================================================================
T = 'analysis'

a, b, c = 4.0, 12, 3.0
Rp = a * b / (a + b)
Q.append(S(1, T, 2, 2,
    r'一個 %s 和一個 %d $\Omega$ 的電阻器並聯，再與一個 %s 的電阻器串聯。求這組合的總電阻。' % (Om(a), b, Om(c)),
    r'A %s resistor and a %d $\Omega$ resistor are connected in parallel, and the combination is in series with a %s resistor. Find the total resistance of the combination.' % (Om(a), b, Om(c)),
    r'並聯 $=\dfrac{%s\times%d}{%s+%d}=%s\ \Omega$ \quad 1M\\總電阻 $=%s\ \Omega$ \quad 1A' % (sf(a), b, sf(a), b, sf(Rp), sf(Rp + c)),
    r'Parallel $=\dfrac{%s\times%d}{%s+%d}=%s\ \Omega$ \quad 1M\\Total resistance $=%s\ \Omega$ \quad 1A' % (sf(a), b, sf(a), b, sf(Rp), sf(Rp + c))))

E, a, b = 6.0, 10, 20
I = E / (a + b)
Q.append(S(1, T, 2, 2,
    r'一個 %d $\Omega$ 和一個 %d $\Omega$ 的電阻器串聯，接到 %s V 的電池。%s求電流及 %d $\Omega$ 電阻器兩端的電壓。' % (a, b, sf(E), NZ, b),
    r'A %d $\Omega$ resistor and a %d $\Omega$ resistor are connected in series to a %s V battery. %s Find the current and the voltage across the %d $\Omega$ resistor.' % (a, b, sf(E), NE, b),
    r'$I=\dfrac{%s}{%d}=%s$ A \quad 1A\\$V=%s\times%d=%s$ V \quad 1A' % (sf(E), a + b, sf(I), sf(I), b, sf(I * b)),
    r'$I=\dfrac{%s}{%d}=%s$ A \quad 1A\\$V=%s\times%d=%s$ V \quad 1A' % (sf(E), a + b, sf(I), sf(I), b, sf(I * b))))

E, Rs, Ra, Rb = 12, 2.0, 12, 4.0
Rp = Ra * Rb / (Ra + Rb)
I = E / (Rs + Rp)
Ib = I * Rp / Rb
Q.append(S(2, T, 3, 3,
    r'在圖示的電路中，%s 的電阻器與並聯的 %s 和 %s 電阻器串聯，接到 %d V 的電池。%s求流經 %s 電阻器的電流。' % (Om(Rs), Om(Ra), Om(Rb), E, NZV, Om(Rb)),
    r'In the circuit shown, a %s resistor is connected in series with %s and %s resistors in parallel, and the circuit is connected to a %d V battery. %s Find the current through the %s resistor.' % (Om(Rs), Om(Ra), Om(Rb), E, NEV, Om(Rb)),
    r'並聯 $=%s\ \Omega$，總電阻 $=%s\ \Omega$，$I=%s$ A \quad 1M\\並聯部分電壓 $=%s\times%s=%s$ V \quad 1M\\流經該電阻器的電流 $=\dfrac{%s}{%s}=%s$ A \quad 1A' % (sf(Rp), sf(Rs + Rp), sf(I), sf(I), sf(Rp), sf(I * Rp), sf(I * Rp), sf(Rb), sf(Ib)),
    r'Parallel $=%s\ \Omega$, total $=%s\ \Omega$, $I=%s$ A \quad 1M\\Voltage across parallel part $=%s\times%s=%s$ V \quad 1M\\Current through it $=\dfrac{%s}{%s}=%s$ A \quad 1A' % (sf(Rp), sf(Rs + Rp), sf(I), sf(I), sf(Rp), sf(I * Rp), sf(I * Rp), sf(Rb), sf(Ib)),
    fig=sp(('R', Om(Rs)), [[('R', Om(Ra))], [('R', Om(Rb))]], '%d V' % E, am=False)))

E, Rs, R, Rt = 9.0, 2.0, 12, 6.0
Rp = R * Rt / (R + Rt)
I = E / (Rs + Rp)
It = I * Rp / Rt
Q.append(S(2, T, 3, 3,
    r'一個熱敏電阻器在某溫度下的電阻為 %s，它與一個 %s 的電阻器並聯，再與一個 %s 的電阻器串聯，接到 %s V 的電池。%s求流經熱敏電阻器的電流。' % (kO(Rt), kO(R), kO(Rs), sf(E), NZ),
    r'At a certain temperature the resistance of a thermistor is %s. It is connected in parallel with a %s resistor, and the combination is in series with a %s resistor and a %s V battery. %s Find the current through the thermistor.' % (kO(Rt), kO(R), kO(Rs), sf(E), NE),
    r'並聯 $=%s$ k$\Omega$，總電阻 $=%s$ k$\Omega$ \quad 1M\\總電流 $=%s$ mA，並聯部分電壓 $=%s$ V \quad 1M\\$I_T=\dfrac{%s}{%s}=%s$ mA \quad 1A' % (sf(Rp), sf(Rs + Rp), sf(I), sf(I * Rp), sf(I * Rp), sf(Rt), sf(It)),
    r'Parallel $=%s$ k$\Omega$, total $=%s$ k$\Omega$ \quad 1M\\Total current $=%s$ mA, voltage across parallel part $=%s$ V \quad 1M\\$I_T=\dfrac{%s}{%s}=%s$ mA \quad 1A' % (sf(Rp), sf(Rs + Rp), sf(I), sf(I * Rp), sf(I * Rp), sf(Rt), sf(It))))

E, I, a = 12, 0.50, 10
Rp = E / I - a
Rx = Rp * 30 / (30 - Rp)
Q.append(S(3, T, 3, 4,
    r'電阻器 X 與一個 30 $\Omega$ 的電阻器並聯，再與一個 %d $\Omega$ 的電阻器串聯，接到 %d V 的電池。%s電池輸出的電流為 %s A。求 X 的電阻。' % (a, E, NZ, sf(I)),
    r'Resistor X is connected in parallel with a 30 $\Omega$ resistor, and the combination is in series with a %d $\Omega$ resistor and a %d V battery. %s The current from the battery is %s A. Find the resistance of X.' % (a, E, NE, sf(I)),
    r'總電阻 $=\dfrac{%d}{%s}=%s\ \Omega$，並聯部分 $=%s-%d=%s\ \Omega$ \quad 1M\\$\dfrac{30R_X}{30+R_X}=%s$ \quad 1M\\$R_X=%s\ \Omega$ \quad 1A' % (E, sf(I), sf(E / I), sf(E / I), a, sf(Rp), sf(Rp), sf(Rx)),
    r'Total resistance $=\dfrac{%d}{%s}=%s\ \Omega$, parallel part $=%s-%d=%s\ \Omega$ \quad 1M\\$\dfrac{30R_X}{30+R_X}=%s$ \quad 1M\\$R_X=%s\ \Omega$ \quad 1A' % (E, sf(I), sf(E / I), sf(E / I), a, sf(Rp), sf(Rp), sf(Rx))))

E, R, V = 6.0, 2.0, 1.5
Rl = R * (E - V) / V
Q.append(S(2, T, 2, 2,
    r'一個光敏電阻器 (LDR) 與 %s 的電阻器串聯，接到 %s V 的電池。%s伏特計接在 %s 電阻器兩端，讀數為 %s V。求 LDR 的電阻。' % (kO(R), sf(E), NZV, kO(R), sf(V)),
    r'A light-dependent resistor (LDR) is connected in series with a %s resistor and a %s V battery. %s A voltmeter connected across the %s resistor reads %s V. Find the resistance of the LDR.' % (kO(R), sf(E), NEV, kO(R), sf(V)),
    r'電流 $=\dfrac{%s}{%s\times10^{3}}=%s$ mA，LDR 電壓 $=%s$ V \quad 1M\\$R_\text{LDR}=%s$ k$\Omega$ \quad 1A' % (sf(V), sf(R), sf(V / R), sf(E - V), sf(Rl)),
    r'Current $=\dfrac{%s}{%s\times10^{3}}=%s$ mA, voltage across LDR $=%s$ V \quad 1M\\$R_\text{LDR}=%s$ k$\Omega$ \quad 1A' % (sf(V), sf(R), sf(V / R), sf(E - V), sf(Rl))))

E, I = 9.0, 0.60
R = E / I / 1.5
Q.append(S(2, T, 2, 2,
    r'三個電阻同為 $R$ 的電阻器中，兩個並聯，再與第三個串聯，接到 %s V 的電池。%s電池輸出的電流為 %s A。求 $R$。' % (sf(E), NZ, sf(I)),
    r'Of three resistors each of resistance $R$, two are connected in parallel and the combination is in series with the third, connected to a %s V battery. %s The current from the battery is %s A. Find $R$.' % (sf(E), NE, sf(I)),
    r'總電阻 $=R+\dfrac{R}{2}=1.5R=\dfrac{%s}{%s}=%s\ \Omega$ \quad 1M\\$R=%s\ \Omega$ \quad 1A' % (sf(E), sf(I), sf(E / I), sf(R)),
    r'Total resistance $=R+\dfrac{R}{2}=1.5R=\dfrac{%s}{%s}=%s\ \Omega$ \quad 1M\\$R=%s\ \Omega$ \quad 1A' % (sf(E), sf(I), sf(E / I), sf(R))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('divider', 'MC'): 33, ('divider', 'SQ'): 20, ('divider', 'S'): 13,
                           ('analysis', 'MC'): 17, ('analysis', 'SQ'): 10, ('analysis', 'S'): 7}), cnt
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
    # 重算數值
    assert abs(12 * 4 / 6 - 8.0) < 1e-12            # d1
    assert abs(9 * 3 / 18 - 1.5) < 1e-12            # d11
    assert abs(6 * 2 / 7 - 1.714285714) < 1e-6      # d12
    assert abs(15 * 3 / 6 - 7.5) < 1e-12            # d14
    assert abs(10 * 8 / 10 - 10 * 5 / 10 - 3.0) < 1e-12  # d18
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nsq = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    assert nsq >= 15, nsq
    return d, a


_SC = _selfcheck()
