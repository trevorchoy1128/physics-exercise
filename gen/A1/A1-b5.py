# A1 新題（批次 A1-b5）：測溫性質（prop）及溫度計的設計（design）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {
    'prop': {'zh': '測溫性質', 'en': 'Thermometric properties'},
    'design': {'zh': '溫度計的設計', 'en': 'Design of thermometers'},
}
T = 'design'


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


def dp(x, n=1):
    return '%.*f' % (n, x + 1e-12 if x >= 0 else x - 1e-12)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def table(rows, hw=2.4, cw=1.6, rh=0.62, widths=None):
    """rows：[[格1, 格2, ...], ...]，第一列為標題列。widths：各欄闊度。"""
    ncol = len(rows[0])
    if widths is None:
        widths = [hw] + [cw] * (ncol - 1)
    xs = [0]
    for w in widths:
        xs.append(xs[-1] + w)
    W, H = xs[-1], rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-rh, W, -rh)
    for r in range(2, len(rows)):
        b += r'\draw[gray] (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for x in xs[1:-1]:
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, row in enumerate(rows):
        y = -(r + 0.5) * rh
        for c, v in enumerate(row):
            b += r'\node at (%.2f,%.2f) {%s};' % ((xs[c] + xs[c + 1]) / 2, y, v)
    return b + END


def graph(x0, x1, dx, y0, y1, dy, xl, yl, curves, c=0.45, xt=2, yt=2, extra='', xfmt=None, yfmt=None):
    """方格線圖（方格為正方形，邊長 c cm）。curves：[(點列, tikz 選項, 標籤, 標籤位置(數據座標), anchor)]。"""
    nx, ny = round((x1 - x0) / dx), round((y1 - y0) / dy)
    W, H = nx * c, ny * c
    X = lambda v: (v - x0) / dx * c
    Y = lambda v: (v - y0) / dy * c
    xfmt = xfmt or (lambda v: ('%g' % v).replace('-', '$-$'))
    yfmt = yfmt or (lambda v: ('%g' % v).replace('-', '$-$'))
    b = PIC
    b += r'\draw[gray!40,line width=0.3pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (c, W, H)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.35, xl)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.35, yl)
    for i in range(0, nx + 1, xt):
        b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below,inner sep=2pt] {\footnotesize %s};' % (i * c, xfmt(x0 + i * dx))
    for j in range(0, ny + 1, yt):
        b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left,inner sep=2pt] {\footnotesize %s};' % (j * c, yfmt(y0 + j * dy))
    for pts, opt, lab, lp, anc in curves:
        b += r'\draw[%s] plot[smooth] coordinates {%s};' % (opt, ' '.join('(%.3f,%.3f)' % (X(p), Y(q)) for p, q in pts))
        if lab:
            b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (anc, X(lp[0]), Y(lp[1]), lab)
    b += extra % {'c': c} if extra else ''
    return b + END


def samp(f, a, b, n=40):
    return [(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)]


def clinical(L):
    """臨牀溫度計（橫放）：收縮處 X、刻度 35–42 °C。"""
    t = {'zh': ('收縮處 X', '玻璃泡', '水銀'), 'en': ('constriction X', 'bulb', 'mercury')}[L]
    b = PIC
    b += r'\draw[line width=0.7pt] (0.55,0.32) -- (8.6,0.32) arc[start angle=90,end angle=-90,radius=0.32] -- (0.55,-0.32);'
    b += r'\draw[line width=0.7pt] (0.55,0.32) -- (0.55,0.14) (0.55,-0.32) -- (0.55,-0.14);'
    b += r'\draw[line width=0.7pt] (0.55,0.14) .. controls (0.35,0.14) and (0.3,0.16) .. (0.0,0.16) arc[start angle=90,end angle=270,radius=0.16] .. controls (0.3,-0.16) and (0.35,-0.14) .. (0.55,-0.14);'
    b += r'\fill (0.0,0) ellipse (0.13 and 0.1);'
    b += r'\draw[line width=0.4pt] (0.12,0.06) -- (0.98,0.06) -- (1.13,0.016) -- (1.28,0.06) -- (8.55,0.06) (0.12,-0.06) -- (0.98,-0.06) -- (1.13,-0.016) -- (1.28,-0.06) -- (8.55,-0.06);'
    b += r'\fill (0.1,-0.035) -- (0.98,-0.035) -- (1.13,-0.012) -- (1.28,-0.035) -- (1.28,0.035) -- (1.13,0.012) -- (0.98,0.035) -- (0.1,0.035) -- cycle;'
    b += r'\fill (1.27,-0.035) rectangle (5.3,0.035);'
    for i in range(36):
        x = 2.0 + i * 0.18
        h = 0.2 if i % 5 == 0 else 0.11
        b += r'\draw[line width=0.3pt] (%.3f,0.32) -- (%.3f,%.3f);' % (x, x, 0.32 - h)
        if i % 5 == 0:
            b += r'\node[above,inner sep=1pt] at (%.3f,0.34) {\footnotesize %d};' % (x, 35 + i // 5)
    b += r'\node[right] at (8.95,0.5) {\footnotesize $^\circ$C};'
    b += r'\draw[-{Stealth[length=1.6mm]}] (1.6,-0.95) node[below,inner sep=1pt] {%s} -- (1.13,-0.08);' % t[0]
    b += r'\draw[-{Stealth[length=1.6mm]}] (-0.3,-0.9) node[below,inner sep=1pt] {%s} -- (-0.05,-0.15);' % t[1]
    b += r'\draw[-{Stealth[length=1.6mm]}] (4.2,-0.85) node[below,inner sep=1pt] {%s} -- (4.0,-0.05);' % t[2]
    return b + END


def section(x, R, wall, bore, lab, top=2.6, level=1.7):
    """溫度計玻璃泡及毛細管剖面（放大圖）。R：泡內半徑；wall：玻璃壁厚；bore：毛細管闊度。"""
    s0 = 0.26
    Ro = R + wall
    yb = math.sqrt(Ro ** 2 - s0 ** 2)
    yi = math.sqrt(R ** 2 - (bore / 2) ** 2)
    b = r'\fill[gray!25] (%.3f,0) circle (%.3f);' % (x, Ro)
    b += r'\fill[gray!25] (%.3f,0) rectangle (%.3f,%.3f);' % (x - s0, x + s0, top)
    b += r'\fill[white] (%.3f,0) circle (%.3f);' % (x, R)
    b += r'\fill[black!70] (%.3f,0) circle (%.3f);' % (x, R)
    b += r'\fill[white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - bore / 2, yi - 0.01, x + bore / 2, top)
    b += r'\fill[black!70] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - bore / 2, yi - 0.02, x + bore / 2, level)
    a = math.degrees(math.asin(s0 / Ro))
    b += r'\draw[line width=0.6pt] (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (x + s0, yb, 90 - a, -270 + a, Ro)
    b += r'\draw[line width=0.6pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x - s0, yb, x - s0, top, x + s0, yb, x + s0, top)
    b += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x - bore / 2, yi, x - bore / 2, top, x + bore / 2, yi, x + bore / 2, top)
    b += r'\draw[line width=0.4pt] (%.3f,0) circle (%.3f);' % (x, R) if False else ''
    b += r'\node[below] at (%.3f,%.3f) {%s};' % (x, -Ro - 0.05, lab)
    return b


def beaker(x0, x1, y0, y1, wl, fill='gray!15'):
    b = r'\fill[%s] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x0, y0, x1, wl)
    b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x0 - 0.1, y1, x0, y1 - 0.08, x0, y0, x1, y0) + \
        r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y0, x1, y1 - 0.08, x1 + 0.1, y1)
    b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, wl, x1, wl)
    return b


def thermistor(x, y, ang=0):
    """熱敏電阻器電路符號（長方形加斜線及短橫），中心 (x,y)，橫放。"""
    return (r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%d]' % (x, y, ang) +
            r'\draw[fill=white,line width=0.6pt] (-0.35,-0.13) rectangle (0.35,0.13);'
            r'\draw[line width=0.5pt] (-0.45,-0.3) -- (0.3,0.3) -- (0.5,0.3);' + r'\end{scope}')


def meter(x, y, sym):
    return r'\draw[fill=white,line width=0.7pt] (%.3f,%.3f) circle (0.32); \node at (%.3f,%.3f) {%s};' % (x, y, x, y, sym)


def fig_thermistor_bath(L, with_thermo=True, coil=False):
    """一杯水內有熱敏電阻器（或金屬線圈）及溫度計，接到電阻表。"""
    t = {'zh': ('水', '溫度計', '熱敏電阻器', '電阻表', '金屬線圈'), 'en': ('water', 'thermometer', 'thermistor', 'ohmmeter', 'metal coil')}[L]
    b = PIC + beaker(0, 3.0, 0, 3.0, 2.3)
    b += r'\node[left] at (2.95,0.22) {%s};' % t[0]
    if with_thermo:
        b += thermometer(0.8, 0.45, length=3.2, level=0.35)
        b += r'\draw[-{Stealth[length=1.6mm]}] (-0.75,3.4) node[left,inner sep=1pt] {%s} -- (0.7,3.3);' % t[1]
    if coil:
        zz = ' -- '.join('(%.3f,%.3f)' % (1.75 + 0.1 * i, 0.85 + (0.18 if i % 2 else -0.18)) for i in range(9))
        b += r'\draw[line width=0.7pt] (1.75,0.85) -- %s -- (2.55,0.85);' % zz.split(' -- ', 1)[1]
        b += r'\draw[line width=0.6pt] (1.75,0.85) -- (1.75,3.6) -- (3.9,3.6) (2.55,0.85) -- (2.55,3.3) -- (4.6,3.3) -- (4.6,2.6);'
        b += r'\draw[line width=0.6pt] (3.9,3.6) -- (4.6,3.6);'
        lab = t[4]
        b += r'\draw[-{Stealth[length=1.6mm]}] (3.6,0.5) node[right,inner sep=1pt] {%s} -- (2.62,0.8);' % lab
    else:
        b += thermistor(2.15, 0.85)
        b += r'\draw[line width=0.6pt] (1.8,0.85) -- (1.75,0.85) -- (1.75,3.6) -- (4.6,3.6) (2.5,0.85) -- (2.55,0.85) -- (2.55,3.3) -- (4.6,3.3) -- (4.6,2.6);'
        b += r'\draw[-{Stealth[length=1.6mm]}] (3.6,0.5) node[right,inner sep=1pt] {%s} -- (2.55,0.75);' % t[2]
    if coil:
        b += r'\draw[line width=0.6pt] (4.6,3.6) -- (5.3,3.6) -- (5.3,2.6);'
    else:
        b += r'\draw[line width=0.6pt] (4.6,3.6) -- (5.3,3.6) -- (5.3,2.6);'
    b += r'\draw[line width=0.6pt] (4.6,2.6) -- (4.6,2.3) (5.3,2.6) -- (5.3,2.3);'
    b += r'\draw[fill=white,line width=0.7pt] (4.95,2.0) circle (0.38); \node at (4.95,2.0) {$\Omega$};'
    b += r'\draw[line width=0.6pt] (4.6,2.3) -- (4.7,2.25) (5.3,2.3) -- (5.2,2.25);'
    b += r'\node[below] at (4.95,1.6) {%s};' % t[3]
    return b + END


def fig_thermocouple(L):
    t = {'zh': ('金屬 A', '金屬 B', '冰水混合物', '待測液體', '冷接點', '熱接點'),
         'en': ('metal A', 'metal B', 'ice-water mixture', 'liquid under test', 'cold junction', 'hot junction')}[L]
    b = PIC + beaker(0, 2.0, 0, 2.2, 1.6) + beaker(5.0, 7.0, 0, 2.2, 1.6, fill='gray!30')
    b += r'\node[below] at (1.0,-0.05) {%s};' % t[2] + r'\node[below] at (6.0,-0.05) {%s};' % t[3]
    b += r'\fill (1.0,0.6) circle (0.06); \fill (6.0,0.6) circle (0.06);'
    b += r'\draw[line width=1.2pt] (1.0,0.6) -- (1.3,0.6) -- (1.3,2.9) -- (5.7,2.9) -- (5.7,0.6) -- (6.0,0.6);'
    b += r'\draw[line width=0.6pt,dashed] (1.0,0.6) -- (0.7,0.6) -- (0.7,3.5) -- (3.1,3.5);'
    b += r'\draw[line width=0.6pt,dashed] (3.9,3.5) -- (6.3,3.5) -- (6.3,0.6) -- (6.0,0.6);'
    b += r'\draw[fill=white,line width=0.7pt] (3.5,3.5) circle (0.38); \node at (3.5,3.5) {mV};'
    b += r'\node[below] at (3.5,2.85) {%s};' % t[0]
    b += r'\node[above] at (2.0,3.5) {%s};' % t[1]
    b += r'\draw[-{Stealth[length=1.6mm]}] (2.6,0.9) node[right,inner sep=1pt] {%s} -- (1.08,0.62);' % t[4]
    b += r'\draw[-{Stealth[length=1.6mm]}] (4.4,0.35) node[left,inner sep=1pt] {%s} -- (5.92,0.58);' % t[5]
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []


def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, topic=None, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': topic or T, 'zh': zh, 'en': en, 'answer': letter,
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


def sq(diff, zh, en, parts, topic=None, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic or T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, topic=None, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic or T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# 溫度計的設計（design）MC × 25
# =====================================================================
T = 'design'

Q.append(mc(1,
    r'一名學生想令一支玻管液體溫度計更靈敏（即溫度每升 1 °C，液柱移動的距離較長），但不改用另一種液體。他應怎樣做？',
    r'A student wants to make a liquid-in-glass thermometer more sensitive (i.e. the liquid column moves a longer distance for each 1 °C rise) without changing the liquid. What should he do?',
    ('用管徑較窄的毛細管', 'Use a capillary tube with a narrower bore'),
    [('用管徑較闊的毛細管', 'Use a capillary tube with a wider bore'),
     ('用玻璃壁較厚的玻璃泡', 'Use a bulb with a thicker glass wall'),
     ('用較短的玻璃管', 'Use a shorter glass tube')], 'B',
    r'液體膨脹的體積相同時，毛細管越窄，液柱上升得越多，所以靈敏度較高。較闊的管會令靈敏度下降；較厚的玻璃壁只會令反應較慢；玻璃管長短只影響量程，不影響每 1 °C 的移動距離。',
    r'For the same increase in volume of the liquid, a narrower bore makes the column rise further, so the sensitivity is higher. A wider bore lowers the sensitivity; a thicker glass wall only makes the response slower; the length of the tube affects the range, not the distance moved per °C.'))

Q.append(mc(1,
    r'一支水銀臨牀溫度計放在病人口中，讀數升至 37.2 °C。把它取出放在 25 °C 的房間內 5 分鐘後，讀數是多少？',
    r'A mercury clinical thermometer is placed in the mouth of a patient and its reading rises to 37.2 °C. It is taken out and left in a room at 25 °C for 5 minutes. What is its reading then?',
    ('37.2 °C', '37.2 °C'),
    [('25 °C', '25 °C'),
     ('介乎 25 °C 與 37.2 °C 之間', 'Between 25 °C and 37.2 °C'),
     ('高於 37.2 °C', 'Higher than 37.2 °C')], 'C',
    r'取出後玻璃泡內的水銀冷卻收縮，但水銀柱在收縮處斷開，收縮處上方的水銀不能流回玻璃泡，所以讀數保持 37.2 °C。若沒有收縮處，讀數才會下降至接近 25 °C。',
    r'After removal, the mercury in the bulb cools and contracts, but the thread breaks at the constriction and the mercury above it cannot flow back into the bulb, so the reading stays at 37.2 °C. Only without a constriction would the reading fall towards 25 °C.'))

Q.append(mc(1,
    r'說一支溫度計的「反應時間短」，是指甚麼？',
    r'What is meant by saying that a thermometer has a "short response time"?',
    ('它很快便與被量度的物體達至相同溫度，讀數很快穩定', 'It quickly reaches the same temperature as the object, so its reading becomes steady quickly'),
    [('它可以量度很大的溫度範圍', 'It can measure a very wide range of temperatures'),
     ('它的讀數可準確至很小的分度', 'Its reading can be taken to a very small division'),
     ('它離開被量度的物體後讀數很快回落', 'Its reading falls quickly after it leaves the object')], 'A',
    r'反應時間是溫度計與被量度物體達至熱平衡、讀數穩定所需的時間。量程和最小分度與反應時間無關；離開物體後讀數回落與否取決於有沒有收縮處。',
    r'The response time is the time the thermometer takes to reach thermal equilibrium with the object so that its reading is steady. The range and the smallest division are unrelated; whether the reading falls after removal depends on whether there is a constriction.'))

Q.append(mc(1,
    r'酒精溫度計內的酒精通常會染成紅色或藍色。這樣做的主要原因是甚麼？',
    r'The alcohol in an alcohol thermometer is usually dyed red or blue. What is the main reason?',
    ('酒精是無色的，染色後較易看見液柱', 'Alcohol is colourless, so dyeing it makes the column easier to see'),
    [('染色可提高酒精的沸點', 'The dye raises the boiling point of alcohol'),
     ('染色令酒精吸熱較快，縮短反應時間', 'The dye makes alcohol absorb heat faster, shortening the response time'),
     ('染色令酒精每升 1 °C 膨脹得較多', 'The dye makes alcohol expand more for each 1 °C rise')], 'D',
    r'酒精本身無色透明，在幼窄的毛細管內很難看清，所以要染色。染料不會明顯改變酒精的沸點、膨脹程度或反應時間。',
    r'Alcohol is colourless and transparent, so it is hard to see in a narrow capillary tube; it is therefore dyed. The dye does not noticeably change the boiling point, the expansion or the response time.'))

Q.append(mc(1,
    r'臨牀溫度計玻璃管的正面造成弧形（像一塊透鏡）。這樣設計的作用是甚麼？',
    r'The front of the glass stem of a clinical thermometer is curved (like a lens). What is the purpose of this design?',
    ('放大幼細的水銀柱，方便讀數', 'To magnify the thin mercury thread so that it is easier to read'),
    [('令玻璃管更容易傳熱', 'To make heat pass through the stem more easily'),
     ('防止水銀柱流回玻璃泡', 'To stop the mercury thread from flowing back into the bulb'),
     ('令溫度計的量程擴大', 'To widen the range of the thermometer')], 'B',
    r'臨牀溫度計的毛細管很窄，水銀柱很幼。弧形的玻璃像放大鏡，把水銀柱放大以便讀數。防止水銀流回的是收縮處，不是弧形玻璃。',
    r'The bore of a clinical thermometer is very narrow, so the mercury thread is very thin. The curved glass acts as a magnifying lens so that the thread can be read easily. It is the constriction, not the curved glass, that stops the mercury from flowing back.'))

Q.append(mc(1,
    r'使用臨牀溫度計前，要先把它用力甩幾下。為甚麼？',
    r'Before a clinical thermometer is used, it must be shaken firmly a few times. Why?',
    ('把收縮處上方的水銀甩回玻璃泡', 'To send the mercury above the constriction back into the bulb'),
    [('令水銀冷卻至室溫', 'To cool the mercury to room temperature'),
     ('趕走毛細管內的空氣泡', 'To remove air bubbles from the capillary tube'),
     ('重新定出溫度計的固定點', 'To fix the fixed points of the thermometer again')], 'C',
    r'上次量度後，水銀柱停留在收縮處上方，顯示上次的讀數。甩動溫度計可把這段水銀推過收縮處，流回玻璃泡，讀數才會由較低值開始。甩動不能重新定標，也不是為了冷卻或趕走氣泡。',
    r'After the last measurement, the mercury thread stays above the constriction and shows the old reading. Shaking forces this mercury back through the constriction into the bulb, so the reading starts from a low value again. Shaking does not recalibrate the thermometer, and it is not for cooling or removing bubbles.'))

Q.append(mc(1,
    r'一間工廠要量度熔爐內約 1000 °C 的溫度。下列哪一種溫度計最合適？',
    r'A factory needs to measure the temperature of about 1000 °C inside a furnace. Which of the following thermometers is the most suitable?',
    ('熱電偶溫度計', 'A thermocouple thermometer'),
    [('水銀溫度計', 'A mercury thermometer'),
     ('酒精溫度計', 'An alcohol thermometer'),
     ('臨牀溫度計', 'A clinical thermometer')], 'D',
    r'水銀在 357 °C 沸騰、酒精在 78 °C 沸騰，玻璃亦會軟化；臨牀溫度計只量 35 °C 至 42 °C。熱電偶由金屬製成，可量度上千度的高溫，所以最合適。',
    r'Mercury boils at 357 °C and alcohol at 78 °C, and glass would soften; a clinical thermometer only measures 35 °C to 42 °C. A thermocouple is made of metals and can measure temperatures of over a thousand degrees, so it is the most suitable.'))

Q.append(mc(1,
    r'下列哪一項改動可令一支玻管液體溫度計較快與被量度的物體達至熱平衡（即反應時間較短）？',
    r'Which of the following changes would let a liquid-in-glass thermometer reach thermal equilibrium with the object being measured more quickly (i.e. a shorter response time)?',
    ('令玻璃泡的玻璃壁較薄', 'Making the glass wall of the bulb thinner'),
    [('令玻璃泡較大', 'Making the bulb larger'),
     ('令毛細管較窄', 'Making the bore of the capillary tube narrower'),
     ('令玻璃管較長', 'Making the glass tube longer')], 'B',
    r'玻璃壁較薄，熱量較快傳到液體，反應時間較短。較大的玻璃泡盛較多液體，要較長時間才升溫；毛細管窄度及管長只影響靈敏度和量程，不影響反應時間。',
    r'With a thinner glass wall, heat reaches the liquid faster, so the response time is shorter. A larger bulb holds more liquid and takes longer to warm up; the bore and the length of the tube affect the sensitivity and range, not the response time.'))

VP, dP = 2, 2   # P 玻璃泡容積是 Q 的 2 倍，毛細管直徑是 Q 的 2 倍
r9 = VP / dP ** 2
Q.append(mc(2,
    r'圖示兩支玻管液體溫度計 P 和 Q 的剖面放大圖（不按比例）。兩者盛有同一種液體。P 的玻璃泡容積是 Q 的 2 倍，P 的毛細管直徑亦是 Q 的 2 倍。溫度每升 1 °C，P 的液柱移動的距離是 Q 的多少倍？（玻璃的膨脹可略去不計。）',
    r'The figure shows enlarged sections of two liquid-in-glass thermometers P and Q (not to scale). They contain the same liquid. The bulb volume of P is 2 times that of Q, and the bore diameter of P is also 2 times that of Q. For each 1 °C rise in temperature, how many times the distance moved by the column of Q does the column of P move? (Neglect the expansion of glass.)',
    sf(r9, 2), [sf(1, 2), sf(2, 2), sf(1 / 8, 2)], 'C',
    r'膨脹的體積 $\propto$ 玻璃泡容積，P 是 Q 的 2 倍。毛細管截面積 $\propto$ 直徑$^2$，P 是 Q 的 4 倍。移動距離 $=\dfrac{\text{膨脹體積}}{\text{截面積}}$，所以比例 $=\dfrac{2}{4}=%s$。選 1.0 是把截面積當作與直徑成正比；選 2.0 是忽略管徑；選 0.13 是忽略玻璃泡容積並把直徑立方。' % sf(r9, 2),
    r'The volume expansion $\propto$ bulb volume, so that of P is 2 times that of Q. The bore cross-sectional area $\propto$ diameter$^2$, so that of P is 4 times. Distance moved $=\dfrac{\text{volume expansion}}{\text{area}}$, so the ratio $=\dfrac{2}{4}=%s$. 1.0 treats the area as proportional to the diameter; 2.0 ignores the bore; 0.13 ignores the bulb volume and cubes the diameter.' % sf(r9, 2),
    fig=PIC + section(0, 0.62, 0.05, 0.16, 'P', top=2.8, level=1.9) + section(2.2, 0.42, 0.05, 0.08, 'Q', top=2.8, level=2.2) + END))

Q.append(mc(2,
    r'一支玻管液體溫度計的毛細管及液體不變，只把玻璃泡改小。與原來的溫度計比較，新溫度計的靈敏度及反應時間有何改變？',
    r'For a liquid-in-glass thermometer, the capillary tube and the liquid are unchanged, and only the bulb is made smaller. Compared with the original thermometer, how do the sensitivity and the response time of the new thermometer change?',
    ('靈敏度較低，反應時間較短', 'Lower sensitivity, shorter response time'),
    [('靈敏度較高，反應時間較短', 'Higher sensitivity, shorter response time'),
     ('靈敏度較低，反應時間較長', 'Lower sensitivity, longer response time'),
     ('靈敏度不變，反應時間較短', 'Same sensitivity, shorter response time')], 'A',
    r'玻璃泡較小，液體較少，每升 1 °C 膨脹的體積較少，而毛細管不變，所以液柱移動較短，靈敏度較低。液體較少，較快升溫至與物體相同，反應時間較短。',
    r'A smaller bulb holds less liquid, so the volume expansion per °C is smaller. With the same bore, the column moves a shorter distance and the sensitivity is lower. Less liquid warms up to the temperature of the object faster, so the response time is shorter.'))

Q.append(mc(2,
    r'下列哪些改動可提高一支玻管液體溫度計的靈敏度？\\(1) 用較大的玻璃泡\\(2) 用管徑較窄的毛細管\\(3) 改用每升 1 °C 膨脹得較多的液體',
    r'Which of the following changes would increase the sensitivity of a liquid-in-glass thermometer?\\(1) using a larger bulb\\(2) using a capillary tube with a narrower bore\\(3) using a liquid that expands more for each 1 °C rise',
    st('123'), [st('12'), st('13'), st('23')], 'D',
    r'靈敏度取決於每升 1 °C 液柱移動的距離 $=\dfrac{\text{液體膨脹的體積}}{\text{毛細管截面積}}$。(1) 及 (3) 令膨脹體積增加，(2) 令截面積減少，三者都令液柱移動較多。',
    r'The sensitivity depends on the distance moved per °C $=\dfrac{\text{volume expansion of liquid}}{\text{bore cross-sectional area}}$. (1) and (3) increase the volume expansion and (2) reduces the area, so all three make the column move further.'))

Q.append(mc(2,
    r'一支溫度計的 0 °C 至 100 °C 刻度剛好佔滿整條玻璃管。設計者想在玻璃管長度不變、液體不變的情況下，令它可以量度至 150 °C。下列哪一項改動可行？',
    r'The 0 °C to 100 °C scale of a thermometer just fills the whole glass tube. The designer wants it to measure up to 150 °C without changing the tube length or the liquid. Which of the following changes would work?',
    ('改用管徑較闊的毛細管', 'Use a capillary tube with a wider bore'),
    [('改用管徑較窄的毛細管', 'Use a capillary tube with a narrower bore'),
     ('改用較大的玻璃泡', 'Use a larger bulb'),
     ('改用玻璃壁較薄的玻璃泡', 'Use a bulb with a thinner glass wall')], 'B',
    r'要在同一長度內容納較大的溫度範圍，每 1 °C 的移動距離要較短，即要降低靈敏度。較闊的毛細管可做到。較窄的毛細管及較大的玻璃泡會令靈敏度上升，量程反而縮小；玻璃壁厚薄只影響反應時間。',
    r'To fit a larger temperature range into the same length, the distance per °C must be shorter, i.e. the sensitivity must be lower. A wider bore does this. A narrower bore or a larger bulb would raise the sensitivity and reduce the range; the wall thickness only affects the response time.'))

Q.append(mc(2,
    r'一名學生把一支玻璃泡很大的室溫溫度計放進一支小試管內 3 cm$^3$ 的熱水中。溫度計的讀數穩定後，比放入溫度計前熱水的溫度低了不少。最主要的原因是甚麼？',
    r'A student puts a room-temperature thermometer with a very large bulb into 3 cm$^3$ of hot water in a small test tube. The steady reading of the thermometer is much lower than the temperature of the water before the thermometer was put in. What is the main reason?',
    ('溫度計從少量的熱水吸收了熱，令水溫下降', 'The thermometer absorbed heat from the small amount of hot water, lowering its temperature'),
    [('大玻璃泡的溫度計靈敏度太低', 'A thermometer with a large bulb has too low a sensitivity'),
     ('溫度計的反應時間太長，讀數未穩定', 'The response time is too long, so the reading was not yet steady'),
     ('熱水的溫度超出了溫度計的量程', 'The temperature of the hot water was outside the range of the thermometer')], 'A',
    r'溫度計本身是冷的，放入後要從水吸熱才升溫。水的份量很少，被吸去熱後溫度明顯下降，溫度計最後讀到的是下降後的水溫。題目說讀數已穩定，所以不是反應時間問題；大玻璃泡的靈敏度反而較高。',
    r'The thermometer is initially cool and must absorb heat from the water to warm up. With so little water, the water temperature drops noticeably, and the thermometer finally reads this lower temperature. The reading is said to be steady, so it is not a response-time problem; a large bulb actually gives a higher sensitivity.'))

Q.append(mc(2,
    r'兩支溫度計除了液體不同外完全相同：一支用水銀，一支用酒精。下列哪些敘述正確？\\(1) 水銀的導熱性能比酒精好，所以水銀溫度計反應較快。\\(2) 酒精每升 1 °C 膨脹得比水銀多，所以酒精溫度計較靈敏。\\(3) 酒精溫度計可用來量度沸水的溫度。\\（酒精的沸點為 78 °C。）',
    r'Two thermometers are identical except for the liquid: one contains mercury and the other alcohol. Which of the following statements are correct?\\(1) Mercury conducts heat better than alcohol, so the mercury thermometer responds faster.\\(2) Alcohol expands more than mercury for each 1 °C rise, so the alcohol thermometer is more sensitive.\\(3) The alcohol thermometer can measure the temperature of boiling water.\\(The boiling point of alcohol is 78 °C.)',
    st('12'), [st('13'), st('23'), st('123')], 'C',
    r'(1) 正確：水銀是金屬，導熱好。(2) 正確：玻璃泡及毛細管相同時，膨脹較多的液體液柱移動較多。(3) 錯誤：100 °C 高於酒精的沸點 78 °C，酒精會沸騰。',
    r'(1) is correct: mercury is a metal and conducts heat well. (2) is correct: with the same bulb and bore, the liquid that expands more moves further. (3) is wrong: 100 °C is above the boiling point of alcohol (78 °C), so the alcohol would boil.'))

Q.append(mc(2,
    r'醫院用一個細小的熱敏電阻器探頭連接電子儀器，持續監察病人的體溫。下列哪些是它比水銀臨牀溫度計優勝之處？\\(1) 讀數可以由數據收集器連續記錄。\\(2) 探頭細小，反應時間短。\\(3) 熱敏電阻器的電阻隨溫度均勻（線性）改變。',
    r'A hospital uses a small thermistor probe connected to an electronic instrument to monitor the body temperature of a patient continuously. Which of the following are its advantages over a mercury clinical thermometer?\\(1) The readings can be recorded continuously by a data-logger.\\(2) The probe is small, so its response time is short.\\(3) The resistance of a thermistor changes uniformly (linearly) with temperature.',
    st('12'), [st('2'), st('13'), st('123')], 'A',
    r'(1) 正確：電阻是電學量，可輸入數據收集器。(2) 正確：細小的探頭很快與身體達至熱平衡。(3) 錯誤：熱敏電阻器的電阻隨溫度非線性改變，儀器要用校準曲線把電阻轉為溫度。',
    r'(1) is correct: resistance is an electrical quantity that can be fed into a data-logger. (2) is correct: a small probe reaches thermal equilibrium with the body quickly. (3) is wrong: the resistance of a thermistor changes non-linearly with temperature, so the instrument uses a calibration curve to convert resistance to temperature.'))

Q.append(mc(2,
    r'假如一支水銀臨牀溫度計沒有收縮處，量度體溫後把它從口中取出，幾分鐘後才讀數，會有甚麼結果？',
    r'Suppose a mercury clinical thermometer has no constriction. It is taken out of the mouth after measuring the body temperature and read a few minutes later. What would happen?',
    ('讀數會低於體溫，因為水銀在較冷的空氣中收縮並流回玻璃泡', 'The reading would be lower than the body temperature, because the mercury contracts in the cooler air and flows back into the bulb'),
    [('讀數會高於體溫，因為水銀繼續膨脹', 'The reading would be higher than the body temperature, because the mercury keeps expanding'),
     ('讀數不變，因為毛細管很窄', 'The reading would not change, because the bore is very narrow'),
     ('讀數不變，但溫度計的靈敏度會下降', 'The reading would not change, but the sensitivity would drop')], 'D',
    r'室溫低於體溫，水銀冷卻收縮。沒有收縮處，水銀柱會整段縮回玻璃泡，讀數下降至接近室溫，所以讀數低於體溫。',
    r'Room temperature is lower than body temperature, so the mercury cools and contracts. Without a constriction, the whole thread moves back towards the bulb and the reading falls towards room temperature, so it is lower than the body temperature.'))

Q.append(mc(2,
    r'一名廚師要量度約 200 °C 的熱油溫度。水銀的凝固點及沸點分別為 $-39$ °C 及 357 °C；酒精的凝固點及沸點分別為 $-114$ °C 及 78 °C。下列哪些溫度計可用？\\(1) 水銀溫度計\\(2) 酒精溫度計\\(3) 熱電偶溫度計',
    r'A chef needs to measure the temperature of hot oil at about 200 °C. The freezing and boiling points of mercury are $-39$ °C and 357 °C; those of alcohol are $-114$ °C and 78 °C. Which of the following thermometers can be used?\\(1) a mercury thermometer\\(2) an alcohol thermometer\\(3) a thermocouple thermometer',
    st('13'), [st('1'), st('12'), st('123')], 'B',
    r'200 °C 在水銀的液態範圍內，所以 (1) 可用；200 °C 高於酒精的沸點，(2) 不可用；熱電偶可量度高溫，(3) 可用。',
    r'200 °C is within the liquid range of mercury, so (1) can be used; it is above the boiling point of alcohol, so (2) cannot; a thermocouple can measure high temperatures, so (3) can be used.'))

LX, LY = 25.0, 24.0   # X：0–100 °C 佔 25.0 cm；Y：−10–110 °C 佔 24.0 cm
sX, sY = LX / 100, LY / 120
Q.append(mc(2,
    r'溫度計 X 的刻度由 0 °C 至 100 °C，佔 %s cm；溫度計 Y 的刻度由 $-10$ °C 至 110 °C，佔 %s cm。兩者的刻度都均勻。X 的靈敏度（每 1 °C 液柱移動的距離）是 Y 的多少倍？' % (dp(LX), dp(LY)),
    r'The scale of thermometer X runs from 0 °C to 100 °C and is %s cm long; the scale of thermometer Y runs from $-10$ °C to 110 °C and is %s cm long. Both scales are uniform. How many times the sensitivity (distance moved per °C) of Y is that of X?' % (dp(LX), dp(LY)),
    sf(sX / sY, 3), [sf(sY / sX, 3), sf(LX / LY, 3), sf(LY / LX, 3)], 'A',
    r'X：$\dfrac{25.0}{100}=%s$ cm °C$^{-1}$；Y：$\dfrac{24.0}{120}=%s$ cm °C$^{-1}$。比例 $=%s$。選 1.04 是忽略了兩者的溫度範圍不同；0.800 是把比例倒轉。' % (sf(sX, 3), sf(sY, 3), sf(sX / sY, 3)),
    r'X: $\dfrac{25.0}{100}=%s$ cm °C$^{-1}$; Y: $\dfrac{24.0}{120}=%s$ cm °C$^{-1}$. Ratio $=%s$. 1.04 ignores the different temperature ranges; 0.800 inverts the ratio.' % (sf(sX, 3), sf(sY, 3), sf(sX / sY, 3))))


def resp_graph(L, th0, th1, taus, tmax, dt, ylo, yhi, dy, names, labpos):
    yl = r'讀數 / °C' if L == 'zh' else r'reading / °C'
    xl = r'$t$ / s'
    curves = []
    for tau, nm, lp in zip(taus, names, labpos):
        f = (lambda tt, tau=tau: th1 - (th1 - th0) * math.exp(-tt / tau))
        curves.append((samp(f, 0, tmax, 60), 'thick', nm, lp[:2], lp[2] if len(lp) > 2 else 'above left'))
    return graph(0, tmax, dt, ylo, yhi, dy, xl, yl, curves, c=0.42, xt=2, yt=2)


g19 = dict(th0=25, th1=80, taus=(4.0, 13.0), tmax=60, dt=5, ylo=20, yhi=90, dy=5, names=('P', 'Q'), labpos=((9, 74), (26, 72)))
Q.append(mc(2,
    r'兩支溫度計 P 和 Q 原本在 25 °C 的室溫中，在時間 $t=0$ 同時放進一大杯 80 °C 的熱水中。線圖顯示它們的讀數怎樣隨時間改變。兩支溫度計用相同的液體及相同的毛細管。下列哪一項最能解釋兩條線的分別？',
    r'Two thermometers P and Q, initially at room temperature of 25 °C, are put into a large beaker of hot water at 80 °C at time $t=0$. The graph shows how their readings change with time. Both use the same liquid and the same capillary tube. Which of the following best explains the difference between the two curves?',
    ('Q 的玻璃泡的玻璃壁較厚', 'The glass wall of the bulb of Q is thicker'),
    [('Q 的毛細管較窄', 'The bore of Q is narrower'),
     ('Q 的量程較大', 'Q has a larger range'),
     ('Q 的玻璃泡較小', 'The bulb of Q is smaller')], 'C',
    r'Q 要較長時間才達到最後讀數，即反應時間較長。玻璃壁較厚，熱量傳到液體較慢。題目已說毛細管相同；量程不影響反應快慢；玻璃泡較小會令反應較快，與線圖不符。',
    r'Q takes longer to reach its final reading, i.e. its response time is longer. A thicker glass wall lets heat reach the liquid more slowly. The bore is stated to be the same; the range does not affect how fast it responds; a smaller bulb would respond faster, which does not match the graph.',
    **figs(resp_graph, **g19)))

g20 = dict(th0=22, th1=60, taus=(3.0, 10.0), tmax=60, dt=5, ylo=20, yhi=70, dy=5, names=('X', 'Y'), labpos=((7, 56), (21, 49, 'below right')))
Q.append(mc(2,
    r'兩支溫度計 X 和 Y 在時間 $t=0$ 放進同一大杯熱水中，線圖顯示它們的讀數。下列哪些敘述正確？\\(1) X 的反應時間比 Y 短。\\(2) 用 Y 量度時，要等最少約 40 s 才讀數。\\(3) Y 的靈敏度比 X 高。',
    r'Two thermometers X and Y are put into the same large beaker of hot water at time $t=0$. The graph shows their readings. Which of the following statements are correct?\\(1) X has a shorter response time than Y.\\(2) When Y is used, one should wait for at least about 40 s before reading it.\\(3) Y is more sensitive than X.',
    st('12'), [st('1'), st('13'), st('23')], 'D',
    r'(1) 正確：X 較快到達最後讀數。(2) 正確：Y 約在 40 s 後才接近穩定。(3) 不能判斷：靈敏度是每 1 °C 液柱移動的距離，線圖只顯示讀數隨時間的變化，兩者最後讀數相同。',
    r'(1) is correct: X reaches its final reading sooner. (2) is correct: Y only becomes nearly steady after about 40 s. (3) cannot be concluded: sensitivity is the distance moved per °C, while the graph only shows how the reading changes with time; both end at the same reading.',
    **figs(resp_graph, **g20)))

kV, kd = 1.5, 0.8
r21 = kV / kd ** 2
Q.append(mc(3,
    r'設計者把一支玻管液體溫度計的玻璃泡容積增加 50\%，並把毛細管直徑減至原來的 80\%，液體不變。新溫度計的靈敏度是原來的多少倍？（玻璃的膨脹可略去不計。）',
    r'A designer increases the bulb volume of a liquid-in-glass thermometer by 50\% and reduces the bore diameter to 80\% of the original, keeping the same liquid. How many times the original sensitivity is the new sensitivity? (Neglect the expansion of glass.)',
    sf(r21, 3), [sf(kV / kd, 3), sf(kV * kd ** 2, 3), sf(0.5 / kd ** 2, 3)], 'B',
    r'靈敏度 $\propto\dfrac{V}{d^2}$：$\dfrac{1.5}{0.8^2}=%s$。選 1.88 是把截面積當作與直徑成正比；0.960 是把 $d^2$ 乘了上去；0.781 是把「增加 50\%%」當作 0.5 倍。' % sf(r21, 3),
    r'Sensitivity $\propto\dfrac{V}{d^2}$: $\dfrac{1.5}{0.8^2}=%s$. 1.88 treats the area as proportional to the diameter; 0.960 multiplies by $d^2$; 0.781 takes "increase by 50\%%" as 0.5 times.' % sf(r21, 3)))

s22, Ls, kd22 = 0.16, 22.0, 0.5
s22n = s22 / kd22 ** 2
th22 = Ls / s22n
Q.append(mc(3,
    r'一支溫度計的 0 °C 與 100 °C 刻度相距 16.0 cm，0 °C 刻度以上的玻璃管可容納 22.0 cm 長的刻度。設計者把毛細管直徑減半，其他不變，0 °C 刻度位置亦不變。新溫度計可量度的最高溫度約為多少？',
    r'On a thermometer, the 0 °C and 100 °C marks are 16.0 cm apart, and the tube above the 0 °C mark can hold a scale 22.0 cm long. The designer halves the bore diameter, keeping everything else unchanged, and the 0 °C mark stays in the same position. What is the highest temperature the new thermometer can measure?',
    '%s °C' % sf(th22, 3), ['%s °C' % sf(Ls / (s22 / kd22), 3), '%s °C' % sf(Ls / s22, 3), '%s °C' % sf(Ls / (s22 * kd22 ** 2), 3)], 'A',
    r'原來靈敏度 $=0.160$ cm °C$^{-1}$。直徑減半，截面積變為 $\dfrac{1}{4}$，靈敏度變為 4 倍 $=%s$ cm °C$^{-1}$。最高溫度 $=\dfrac{22.0}{%s}=%s$ °C。選 68.8 °C 是把靈敏度只乘 2；138 °C 是忘了改靈敏度；550 °C 是把靈敏度除以 4。' % (sf(s22n, 3), sf(s22n, 3), sf(th22, 3)),
    r'Original sensitivity $=0.160$ cm °C$^{-1}$. Halving the diameter makes the area $\dfrac{1}{4}$, so the sensitivity becomes 4 times $=%s$ cm °C$^{-1}$. Highest temperature $=\dfrac{22.0}{%s}=%s$ °C. 68.8 °C only doubles the sensitivity; 138 °C forgets to change it; 550 °C divides it by 4.' % (sf(s22n, 3), sf(s22n, 3), sf(th22, 3))))

Q.append(mc(3,
    r'為了提高靈敏度，一支玻管液體溫度計改用較大的玻璃泡，其他不變。這項改動同時會帶來下列哪些缺點？\\(1) 反應時間較長。\\(2) 量度少量液體時，溫度計會吸去較多熱量，令液體溫度改變較多。\\(3) 玻璃管長度不變時，量程較小。',
    r'To increase the sensitivity, a liquid-in-glass thermometer is given a larger bulb, with everything else unchanged. Which of the following disadvantages does this change also bring?\\(1) The response time is longer.\\(2) When measuring a small amount of liquid, the thermometer absorbs more heat and changes the temperature of the liquid more.\\(3) For the same tube length, the range is smaller.',
    st('123'), [st('12'), st('13'), st('23')], 'D',
    r'(1) 液體較多，升溫較慢。(2) 較大的玻璃泡要吸收較多熱量才升溫，會明顯改變少量液體的溫度。(3) 每 1 °C 移動較長，同一長度能容納的溫度範圍較小。三項都正確。',
    r'(1) More liquid warms up more slowly. (2) A larger bulb must absorb more heat to warm up, which noticeably changes the temperature of a small amount of liquid. (3) Each °C takes up more length, so the same tube holds a smaller temperature range. All three are correct.'))

Q.append(mc(3,
    r'一支水銀臨牀溫度計上次讀數為 37.8 °C。一名護士沒有甩動它，便依次為三名病人量體溫，三人的實際體溫依次為 37.0 °C、38.6 °C 及 37.5 °C。每次量度之間都沒有甩動溫度計。第三名病人的讀數是多少？',
    r'A mercury clinical thermometer last read 37.8 °C. Without shaking it, a nurse uses it on three patients in turn, whose actual body temperatures are 37.0 °C, 38.6 °C and 37.5 °C in that order. The thermometer is not shaken between measurements. What reading is obtained for the third patient?',
    ('38.6 °C', '38.6 °C'), [('37.5 °C', '37.5 °C'), ('37.8 °C', '37.8 °C'), ('37.0 °C', '37.0 °C')], 'C',
    r'收縮處只阻止水銀流回玻璃泡。第一名病人：37.0 °C 低於 37.8 °C，水銀柱不動，讀數 37.8 °C。第二名病人：38.6 °C 較高，水銀被推至 38.6 °C。第三名病人：37.5 °C 較低，水銀柱留在 38.6 °C。選 37.5 °C 是以為讀數會自行回落；37.8 °C 是忽略了第二名病人把水銀柱推高。',
    r'The constriction only stops mercury flowing back into the bulb. Patient 1: 37.0 °C is below 37.8 °C, so the thread does not move and reads 37.8 °C. Patient 2: 38.6 °C is higher, so the thread is pushed to 38.6 °C. Patient 3: 37.5 °C is lower, so the thread stays at 38.6 °C. 37.5 °C assumes the reading falls by itself; 37.8 °C ignores that patient 2 pushed the thread up.'))

k25 = 6.0
Q.append(mc(3,
    r'一支水銀溫度計的刻度由 0 °C 至 100 °C 剛好佔滿玻璃管。現要用相同大小的玻璃泡及相同長度的玻璃管造一支酒精溫度計，量程同樣是 0 °C 至 100 °C 剛好佔滿玻璃管（假設酒精在此範圍不會沸騰）。每升 1 °C，同體積的酒精膨脹的體積是水銀的 %s 倍。酒精溫度計的毛細管直徑應是水銀溫度計的多少倍？' % sf(k25, 2),
    r'The 0 °C to 100 °C scale of a mercury thermometer just fills its glass tube. An alcohol thermometer is to be made with a bulb of the same size and a tube of the same length, and its 0 °C to 100 °C scale must also just fill the tube (assume the alcohol does not boil in this range). For each 1 °C rise, alcohol expands by %s times as much volume as the same volume of mercury. How many times the bore diameter of the mercury thermometer should that of the alcohol thermometer be?' % sf(k25, 2),
    sf(math.sqrt(k25), 3), [sf(k25, 3), sf(k25 ** 2, 3), sf(1 / math.sqrt(k25), 3)], 'A',
    r'液柱移動的距離要相同，所以 $\dfrac{\Delta V}{A}$ 要相同。酒精的 $\Delta V$ 是 6.0 倍，截面積 $A$ 亦要是 6.0 倍。$A\propto d^2$，所以 $d$ 是 $\sqrt{6.0}=%s$ 倍。選 6.00 是把直徑當作與截面積成正比；36.0 是把 6.0 平方；0.408 是倒轉了。' % sf(math.sqrt(k25), 3),
    r'The column must move the same distance, so $\dfrac{\Delta V}{A}$ must be the same. $\Delta V$ of alcohol is 6.0 times, so the area $A$ must also be 6.0 times. Since $A\propto d^2$, $d$ is $\sqrt{6.0}=%s$ times. 6.00 treats the diameter as proportional to the area; 36.0 squares 6.0; 0.408 is inverted.' % sf(math.sqrt(k25), 3)))

# =====================================================================
# 測溫性質（prop）MC × 25
# =====================================================================
T = 'prop'


def Rth(th, R25=10.0, B=3500.0):
    """熱敏電阻器模型（kΩ）。"""
    return R25 * math.exp(B * (1 / (th + 273.15) - 1 / 298.15))


Q.append(mc(1,
    r'熱電偶溫度計是用哪一個物理量的變化來量度溫度？',
    r'A thermocouple thermometer measures temperature by the change in which physical quantity?',
    ('兩個接點之間的電動勢（電壓）', 'The e.m.f. (voltage) between the two junctions'),
    [('金屬線的電阻', 'The resistance of the metal wires'),
     ('金屬線的長度', 'The length of the metal wires'),
     ('兩個接點周圍的氣壓', 'The air pressure around the two junctions')], 'B',
    r'熱電偶由兩種不同金屬接成兩個接點，兩接點溫度不同時會產生電動勢，電動勢隨溫度差改變，這就是它的測溫性質。',
    r'A thermocouple has two junctions of two different metals. When the junctions are at different temperatures, an e.m.f. is produced which changes with the temperature difference. This is its thermometric property.'))

Q.append(mc(1,
    r'一個定壓氣體溫度計把一定質量的氣體困在壓強不變的容器內。它的測溫性質是甚麼？',
    r'A constant-pressure gas thermometer traps a fixed mass of gas at constant pressure. What is its thermometric property?',
    ('氣體的體積', 'The volume of the gas'),
    [('氣體的質量', 'The mass of the gas'),
     ('氣體的壓強', 'The pressure of the gas'),
     ('氣體的密度不變', 'The constant density of the gas')], 'D',
    r'壓強保持不變，溫度上升時氣體體積增大，所以體積是測溫性質。質量不隨溫度改變；壓強被保持不變，不能用來量度溫度。',
    r'The pressure is kept constant, and the volume of the gas increases as the temperature rises, so the volume is the thermometric property. The mass does not change with temperature; the pressure is held constant, so it cannot indicate temperature.'))

Q.append(mc(1,
    r'一般熱敏電阻器的電阻怎樣隨溫度上升而改變？',
    r'How does the resistance of a typical thermistor change as its temperature rises?',
    ('減少', 'It decreases'),
    [('增加', 'It increases'),
     ('不變', 'It stays the same'),
     ('先增加後減少', 'It first increases and then decreases')], 'B',
    r'常用的熱敏電阻器溫度越高，電阻越小（而且變化很大），與金屬線的電阻隨溫度上升而增加相反。',
    r'For a common thermistor, the higher the temperature, the lower the resistance (and the change is large). This is opposite to a metal wire, whose resistance increases with temperature.'))

Q.append(mc(1,
    r'一個好的測溫性質必須符合下列哪一項要求？',
    r'Which of the following must a good thermometric property satisfy?',
    ('隨溫度連續地改變，而且改變得足以量度', 'It changes continuously with temperature, by an amount large enough to be measured'),
    [('在室溫時的數值要很大', 'Its value at room temperature must be large'),
     ('所有物質的這個性質都要相同', 'It must be the same for all substances'),
     ('必須隨溫度上升而增加', 'It must increase as the temperature rises')], 'C',
    r'測溫性質要隨溫度連續、單調地改變，而且改變要明顯，才可由它的數值找出溫度。它的數值大小、是否所有物質相同都不重要；它亦可以隨溫度上升而減少（例如熱敏電阻器）。',
    r'A thermometric property must change continuously and steadily in one direction with temperature, and noticeably, so that the temperature can be found from its value. Its size and whether it is the same for all substances do not matter; it may also decrease as temperature rises (e.g. a thermistor).'))

Q.append(mc(1,
    r'下列哪一項 \textbf{不} 可以作為測溫性質？',
    r'Which of the following can \textbf{NOT} be used as a thermometric property?',
    ('密封容器內氣體分子的數目', 'The number of gas molecules in a sealed container'),
    [('一條金屬棒的長度', 'The length of a metal rod'),
     ('一條銅線的電阻', 'The resistance of a copper wire'),
     ('定容氣體的壓強', 'The pressure of a gas at constant volume')], 'D',
    r'密封容器內的氣體分子數目固定，不會隨溫度改變，不能用來量度溫度。其餘三項都會隨溫度改變。',
    r'The number of gas molecules in a sealed container is fixed and does not change with temperature, so it cannot indicate temperature. The other three all change with temperature.'))

Q.append(mc(1,
    r'熱電偶溫度計的接點很細小。這有甚麼好處？',
    r'The junction of a thermocouple thermometer is very small. What is the advantage of this?',
    ('能很快與被量度的物體達至熱平衡，並可量度細小物體的溫度', 'It reaches thermal equilibrium with the object quickly and can measure the temperature of small objects'),
    [('能產生很大的電動勢', 'It produces a very large e.m.f.'),
     ('令電動勢隨溫度線性改變', 'It makes the e.m.f. change linearly with temperature'),
     ('令熱電偶不需要冷接點', 'It means the thermocouple does not need a cold junction')], 'A',
    r'細小的接點只需吸收很少熱量便升溫，反應快，也可以接觸細小的物體。接點大小不會令電動勢變大或變得線性，熱電偶仍然需要另一個接點作參考。',
    r'A small junction needs very little heat to warm up, so it responds quickly and can touch small objects. The size does not make the e.m.f. larger or linear, and a thermocouple still needs a second junction as reference.'))

Q.append(mc(1,
    r'鉑電阻溫度計內的鉑金屬線，溫度上升時電阻怎樣改變？',
    r'How does the resistance of the platinum wire in a platinum resistance thermometer change as the temperature rises?',
    ('增加', 'It increases'),
    [('減少', 'It decreases'),
     ('不變', 'It stays the same'),
     ('先減少後增加', 'It first decreases and then increases')], 'C',
    r'金屬線的電阻隨溫度上升而增加，而且在很大範圍內差不多均勻地增加，所以可用作測溫性質。電阻隨溫度上升而減少的是熱敏電阻器。',
    r'The resistance of a metal wire increases as the temperature rises, almost uniformly over a wide range, so it can be used as a thermometric property. It is a thermistor whose resistance decreases as temperature rises.'))


def g_three(L):
    yl = r'$G$'
    xl = r'$\theta$ / °C'
    c1 = [(0, 2), (100, 12)]
    c2 = samp(lambda x: 2 + 9 * math.sin(math.pi * x / 100), 0, 100, 30)
    c3 = samp(lambda x: 13.5 + 0.004 * x, 0, 100, 4)
    return graph(0, 100, 10, 0, 16, 1, xl, yl,
                 [(c1, 'thick', 'X', (100, 12), 'below right'), (c2, 'thick', 'Y', (52, 11), 'above'),
                  (c3, 'thick', 'Z', (100, 13.9), 'above right')], c=0.42, xt=2, yt=4)


Q.append(mc(2,
    r'線圖顯示三種物質 X、Y 和 Z 的某性質 $G$ 由 0 °C 至 100 °C 怎樣隨溫度 $\theta$ 改變。哪一種物質的性質 $G$ 適合用作量度 0 °C 至 100 °C 的測溫性質？',
    r'The graph shows how a property $G$ of three substances X, Y and Z changes with temperature $\theta$ from 0 °C to 100 °C. For which substance is property $G$ suitable as a thermometric property for measuring 0 °C to 100 °C?',
    ('只有 X', 'X only'), [('只有 Z', 'Z only'), ('只有 X 和 Y', 'X and Y only'), ('X、Y 和 Z', 'X, Y and Z')], 'A',
    r'X 的 $G$ 隨溫度均勻增加，每個 $G$ 值只對應一個溫度。Y 的 $G$ 先升後降，同一 $G$ 值對應兩個溫度。Z 的 $G$ 幾乎不變，改變太小，無法分辨溫度。',
    r'For X, $G$ increases steadily with temperature, so each value of $G$ gives one temperature. For Y, $G$ rises and then falls, so one value of $G$ corresponds to two temperatures. For Z, $G$ hardly changes, so temperatures cannot be distinguished.',
    **figs(g_three)))


def g_min(L):
    xl = r'$\theta$ / °C'
    yl = r'$R$ / $\Omega$'
    f = lambda x: 20 + 0.0040 * (x - 40) ** 2
    return graph(0, 80, 10, 0, 30, 2, xl, yl, [(samp(f, 0, 80, 40), 'thick', '', None, '')], c=0.45, xt=1, yt=2)


Q.append(mc(2,
    r'線圖顯示某元件的電阻 $R$ 在 0 °C 至 80 °C 之間怎樣隨溫度 $\theta$ 改變，$R$ 在 40 °C 時最小。下列哪些敘述正確？\\(1) 不可用 $R$ 量度 0 °C 至 80 °C 之間的溫度。\\(2) 可用 $R$ 量度 50 °C 至 80 °C 之間的溫度。\\(3) 不可用 $R$ 量度 0 °C 至 30 °C 之間的溫度，因為 $R$ 隨溫度上升而減少。',
    r'The graph shows how the resistance $R$ of a component changes with temperature $\theta$ between 0 °C and 80 °C. $R$ is smallest at 40 °C. Which of the following statements are correct?\\(1) $R$ cannot be used to measure temperatures between 0 °C and 80 °C.\\(2) $R$ can be used to measure temperatures between 50 °C and 80 °C.\\(3) $R$ cannot be used to measure temperatures between 0 °C and 30 °C, because $R$ decreases as the temperature rises.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 正確：在 0 °C 至 80 °C 之間，同一個 $R$ 值（例如 24 $\Omega$）對應 40 °C 以下和以上兩個溫度。(2) 正確：50 °C 至 80 °C 之間 $R$ 只會增加，一個 $R$ 對應一個溫度。(3) 錯誤：0 °C 至 30 °C 之間 $R$ 一直減少，仍是單調的，可以使用。',
    r'(1) is correct: between 0 °C and 80 °C, one value of $R$ (e.g. 24 $\Omega$) corresponds to two temperatures, one below and one above 40 °C. (2) is correct: from 50 °C to 80 °C, $R$ only increases, so each $R$ gives one temperature. (3) is wrong: from 0 °C to 30 °C, $R$ keeps decreasing, which is still one-directional, so it can be used.',
    **figs(g_min)))

kCu, kTh, res = 0.040, 25.0, 0.1
Q.append(mc(2,
    r'在室溫附近，一條銅線的電阻每升 1 °C 增加 %s $\Omega$，一個熱敏電阻器的電阻每升 1 °C 減少 %s $\Omega$。電阻表可讀至 %s $\Omega$。用這電阻表及銅線，能分辨的最小溫度變化約是多少？' % (sf(kCu, 2), sf(kTh, 2), sf(res, 1)),
    r'Near room temperature, the resistance of a copper wire increases by %s $\Omega$ for each 1 °C rise, while that of a thermistor decreases by %s $\Omega$ for each 1 °C rise. The ohmmeter reads to %s $\Omega$. Using this ohmmeter with the copper wire, what is the smallest temperature change that can be detected?' % (sf(kCu, 2), sf(kTh, 2), sf(res, 1)),
    '%s °C' % sf(res / kCu, 2), ['%s °C' % sf(kCu / res, 2), '%s °C' % sf(res / kTh, 2), '%s °C' % sf(res / kCu * 100, 2)], 'A',
    r'最小溫度變化 $=\dfrac{0.1}{0.040}=%s$ °C。0.40 °C 是把除數倒轉；0.0040 °C 是用了熱敏電阻器的數據；250 °C 是單位處理錯誤。由此可見銅線的電阻改變太小，靈敏度遠低於熱敏電阻器。' % sf(res / kCu, 2),
    r'Smallest change $=\dfrac{0.1}{0.040}=%s$ °C. 0.40 °C inverts the division; 0.0040 °C uses the thermistor data; 250 °C is a units mistake. The copper wire changes too little, so it is far less sensitive than the thermistor.' % sf(res / kCu, 2)))

Q.append(mc(2,
    r'熱電偶溫度計的熱接點放在待測物體上，冷接點放在冰水混合物中。下列哪些敘述正確？\\(1) 電動勢的大小取決於兩個接點的溫度差。\\(2) 冷接點要保持在一個固定的溫度。\\(3) 熱電偶可用來量度高達數百度以上的溫度。',
    r'The hot junction of a thermocouple thermometer is placed on the object being measured, and the cold junction is placed in an ice-water mixture. Which of the following statements are correct?\\(1) The size of the e.m.f. depends on the temperature difference between the two junctions.\\(2) The cold junction must be kept at a fixed temperature.\\(3) A thermocouple can measure temperatures of several hundred degrees or more.',
    st('123'), [st('12'), st('13'), st('23')], 'D',
    r'(1) 正確：電動勢隨兩接點的溫度差改變。(2) 正確：冷接點溫度固定，電動勢才只由熱接點溫度決定。(3) 正確：熱電偶由金屬製成，可量度高溫。',
    r'(1) is correct: the e.m.f. changes with the temperature difference between the junctions. (2) is correct: only with a fixed cold-junction temperature does the e.m.f. depend on the hot-junction temperature alone. (3) is correct: being made of metals, a thermocouple can measure high temperatures.'))

T12 = [('A', 'mm', 0.20, 0.5), ('B', r'$\Omega$', 0.39, 0.1), ('C', 'mV', 0.041, 0.05), ('D', 'kPa', 0.37, 0.5)]
mins12 = {k: r / v for k, u, v, r in T12}
best = min(mins12, key=mins12.get)
assert best == 'B'


def t12(L):
    h = {'zh': ['溫度計', '單位', r'每 1 °C 的改變', r'儀器可讀至'], 'en': ['thermometer', 'unit', r'change per °C', r'meter reads to']}[L]
    rows = [h] + [[k, u, sf(v, 2), sf(r, 1)] for k, u, v, r in T12]
    return table(rows, widths=[2.4, 1.3, 2.7, 2.7])


Q.append(mc(2,
    r'下表列出四支溫度計 A、B、C、D 的測溫性質每升 1 °C 的改變，以及讀數儀器可讀至的最小值。哪一支溫度計能分辨最小的溫度變化？',
    r'The table shows, for four thermometers A, B, C and D, the change in the thermometric property for each 1 °C rise and the smallest value the meter can read. Which thermometer can detect the smallest temperature change?',
    ('B', 'B'), [('A', 'A'), ('D', 'D'), ('C', 'C')], 'C',
    r'最小溫度變化 $=\dfrac{\text{可讀至的值}}{\text{每 1 °C 的改變}}$：A：$%s$ °C；B：$%s$ °C；C：$%s$ °C；D：$%s$ °C。B 最小。各溫度計的單位不同，不能只比較「每 1 °C 的改變」的數值，要同時考慮儀器可讀至的值。' % tuple(sf(mins12[k], 2) for k in 'ABCD'),
    r'Smallest change $=\dfrac{\text{meter reading limit}}{\text{change per °C}}$: A: $%s$ °C; B: $%s$ °C; C: $%s$ °C; D: $%s$ °C. B is the smallest. The units differ, so the numbers for change per °C cannot be compared directly; the meter reading limit must be considered as well.' % tuple(sf(mins12[k], 2) for k in 'ABCD'),
    **figs(t12)))

Q.append(mc(2,
    r'鉑電阻溫度計可量度由 $-200$ °C 至 600 °C 以上的溫度，並常用作準確的標準溫度計。下列哪些是鉑金屬線的電阻適合作測溫性質的原因？\\(1) 鉑的熔點很高。\\(2) 電阻隨溫度的改變可重複得到（同一溫度總是同一電阻）。\\(3) 電阻每升 1 °C 的改變比熱敏電阻器大得多。',
    r'A platinum resistance thermometer can measure from $-200$ °C to over 600 °C and is often used as an accurate standard thermometer. Which of the following are reasons why the resistance of a platinum wire is a suitable thermometric property?\\(1) Platinum has a very high melting point.\\(2) The change of resistance with temperature is reproducible (the same temperature always gives the same resistance).\\(3) The resistance changes much more per °C than that of a thermistor.',
    st('12'), [st('2'), st('13'), st('123')], 'A',
    r'(1) 正確：高熔點令它可量度高溫。(2) 正確：可重複是準確量度的基本要求。(3) 錯誤：金屬線電阻的改變很小，熱敏電阻器在室溫附近的改變大得多。',
    r'(1) is correct: a high melting point lets it measure high temperatures. (2) is correct: reproducibility is basic to accurate measurement. (3) is wrong: a metal wire changes only a little, while a thermistor changes much more near room temperature.'))


def g_th(L, lab=True):
    xl = r'$\theta$ / °C'
    yl = r'$R$ / k$\Omega$'
    return graph(0, 100, 10, 0, 32, 2, xl, yl, [(samp(Rth, 0, 100, 50), 'thick', '', None, '')], c=0.42, xt=2, yt=2)


Q.append(mc(2,
    r'線圖顯示一個熱敏電阻器的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。用它製成量度 0 °C 至 100 °C 的溫度計。下列哪些敘述正確？\\(1) 它在 20 °C 附近比在 80 °C 附近靈敏。\\(2) 溫度計刻度盤上每 10 °C 的間距不相等。\\(3) 在 0 °C 至 100 °C 之間，每個電阻值只對應一個溫度。',
    r'The graph shows how the resistance $R$ of a thermistor changes with temperature $\theta$. It is used to make a thermometer for 0 °C to 100 °C. Which of the following statements are correct?\\(1) It is more sensitive near 20 °C than near 80 °C.\\(2) The 10 °C intervals on the scale of the thermometer are not equally spaced.\\(3) Between 0 °C and 100 °C, each value of resistance corresponds to only one temperature.',
    st('123'), [st('12'), st('13'), st('23')], 'A',
    r'(1) 正確：20 °C 附近曲線較陡。(2) 正確：電阻隨溫度非線性改變，同樣 10 °C 的電阻改變不同，刻度不均勻。(3) 正確：電阻一直減少，單調改變。',
    r'(1) is correct: the curve is steeper near 20 °C. (2) is correct: the resistance changes non-linearly, so each 10 °C gives a different change in resistance and the scale is not uniform. (3) is correct: the resistance keeps decreasing, so it is one-directional.',
    **figs(g_th)))

Q.append(mc(2,
    r'一名學生說：「測溫性質一定要隨溫度上升而增加。」下列哪一項最能評論這句話？',
    r'A student says, "A thermometric property must increase as the temperature rises." Which of the following best comments on this statement?',
    ('錯誤，性質只需隨溫度單向地改變，例如熱敏電阻器的電阻隨溫度上升而減少也可使用', 'Wrong. The property only needs to change in one direction with temperature; e.g. the resistance of a thermistor decreases as temperature rises and can still be used'),
    [('正確，否則溫度計的讀數會倒轉', 'Correct, otherwise the reading of the thermometer would be reversed'),
     ('正確，因為所有物質受熱都會膨脹', 'Correct, because all substances expand when heated'),
     ('錯誤，性質可以先增加後減少', 'Wrong. The property may first increase and then decrease')], 'D',
    r'測溫性質可以隨溫度上升而減少，只要在量程內單向改變，每個數值只對應一個溫度即可。先增加後減少的話，同一數值對應兩個溫度，不能使用。',
    r'A thermometric property may decrease as temperature rises, as long as it changes in one direction within the range so that each value gives one temperature. If it first increases and then decreases, one value gives two temperatures and it cannot be used.'))

Q.append(mc(2,
    r'量度體溫的電子溫度計通常用熱敏電阻器而不用一段銅線作感應元件。主要原因是甚麼？',
    r'Electronic thermometers for body temperature usually use a thermistor rather than a piece of copper wire as the sensor. What is the main reason?',
    ('在體溫附近，熱敏電阻器的電阻每 1 °C 改變得多很多，較靈敏', 'Near body temperature, the resistance of a thermistor changes much more per °C, so it is more sensitive'),
    [('熱敏電阻器的電阻隨溫度線性改變', 'The resistance of a thermistor changes linearly with temperature'),
     ('銅線的電阻不會隨溫度改變', 'The resistance of copper wire does not change with temperature'),
     ('熱敏電阻器可量度上千度的高溫', 'A thermistor can measure temperatures of over a thousand degrees')], 'C',
    r'體溫只在小範圍內變化，需要很靈敏的感應元件。熱敏電阻器在室溫至體溫附近每 1 °C 的電阻改變很大，銅線的改變則很小。熱敏電阻器的電阻是非線性的，量程也不大；銅線的電阻其實會隨溫度改變。',
    r'Body temperature varies over a small range, so a very sensitive sensor is needed. Near room and body temperature, a thermistor changes its resistance greatly per °C, while copper changes very little. A thermistor is non-linear and has a limited range; copper does change its resistance with temperature.'))

Q.append(mc(2,
    r'一個實驗要把溫度讀數連續、自動地輸入電腦（數據收集器）。下列哪一種溫度計最合適？',
    r'In an experiment, temperature readings must be fed continuously and automatically into a computer (data-logger). Which of the following thermometers is the most suitable?',
    ('熱敏電阻器溫度計', 'A thermistor thermometer'),
    [('水銀溫度計', 'A mercury thermometer'),
     ('雙金屬片指針溫度計', 'A bimetallic dial thermometer'),
     ('酒精溫度計', 'An alcohol thermometer')], 'B',
    r'熱敏電阻器的測溫性質是電阻，屬電學量，可直接由電子儀器讀取並輸入電腦。液柱長度和指針位置要用眼讀，不能直接輸入電腦。',
    r'The thermometric property of a thermistor is resistance, an electrical quantity that an electronic instrument can read and pass to a computer. A liquid column or a pointer must be read by eye and cannot be fed directly into a computer.'))

R18A = [10.0, 10.8, 11.6, 12.4, 13.2, 14.0]
R18B = [10.0, 12.5, 13.3, 13.3, 14.1, 16.0]


def t18(L):
    h = {'zh': [r'溫度 / °C', r'A 的電阻 / $\Omega$', r'B 的電阻 / $\Omega$'], 'en': [r'temperature / °C', r'resistance of A / $\Omega$', r'resistance of B / $\Omega$']}[L]
    rows = [[h[0]] + ['%d' % t for t in range(0, 101, 20)], [h[1]] + [dp(v) for v in R18A], [h[2]] + [dp(v) for v in R18B]]
    return table(rows, widths=[3.6] + [0.95] * 6)


Q.append(mc(2,
    r'下表列出兩條電阻線 A 和 B 在不同溫度的電阻。哪一條電阻線的電阻較適合用作 0 °C 至 100 °C 的測溫性質？為甚麼？',
    r'The table shows the resistances of two resistance wires A and B at different temperatures. The resistance of which wire is more suitable as a thermometric property from 0 °C to 100 °C, and why?',
    ('A，因為它的電阻在整個範圍內隨溫度均勻增加', 'A, because its resistance increases uniformly with temperature over the whole range'),
    [('B，因為它的電阻在 0 °C 至 100 °C 之間增加得較多', 'B, because its resistance increases more from 0 °C to 100 °C'),
     ('B，因為它在 0 °C 至 20 °C 之間電阻改變較大', 'B, because its resistance changes more between 0 °C and 20 °C'),
     ('兩者都一樣適合，因為兩者在 0 °C 的電阻相同', 'Both are equally suitable, because they have the same resistance at 0 °C')], 'D',
    r'A 每 20 °C 增加 0.8 $\Omega$，均勻改變。B 在 40 °C 及 60 °C 的電阻相同（13.3 $\Omega$），即 13.3 $\Omega$ 不能分辨 40 °C 至 60 °C，不適合。B 總變化較大並不足以令它適合。',
    r'A increases by 0.8 $\Omega$ every 20 °C, a uniform change. B has the same resistance (13.3 $\Omega$) at 40 °C and 60 °C, so 13.3 $\Omega$ cannot distinguish temperatures between 40 °C and 60 °C; it is unsuitable. A larger total change does not make B suitable.',
    **figs(t18)))

Q.append(mc(2,
    r'紅外線額溫槍無需接觸皮膚便可量度體溫。它的測溫性質是甚麼？',
    r'An infrared forehead thermometer measures body temperature without touching the skin. What is its thermometric property?',
    ('皮膚發出的紅外輻射的多少', 'The amount of infrared radiation emitted by the skin'),
    [('皮膚的電阻', 'The resistance of the skin'),
     ('額溫槍內液體的體積', 'The volume of a liquid inside the gun'),
     ('皮膚反射的可見光的多少', 'The amount of visible light reflected by the skin')], 'A',
    r'物體越熱，發出的紅外輻射越多。額溫槍量度皮膚發出的紅外輻射，由此推算溫度。它不接觸皮膚，所以不是量電阻或液體體積；反射的可見光與溫度無關。',
    r'The hotter an object, the more infrared radiation it emits. The gun measures the infrared radiation emitted by the skin and works out the temperature. It does not touch the skin, so it does not measure resistance or liquid volume; reflected visible light is unrelated to temperature.'))


def g_xy(L):
    xl = r'$\theta$ / °C'
    yl = r'讀數' if L == 'zh' else r'reading'
    cx = [(0, 4), (100, 8)]
    cy = samp(lambda x: 4 + 16 * (x / 100) ** 2, 0, 100, 30)
    return graph(0, 100, 10, 0, 22, 2, xl, yl,
                 [(cx, 'thick', 'X', (100, 8), 'right'), (cy, 'thick', 'Y', (100, 20), 'right')], c=0.42, xt=2, yt=2)


Q.append(mc(3,
    r'線圖顯示兩個測溫性質 X 和 Y（以相同的儀器讀數）由 0 °C 至 100 °C 怎樣隨溫度 $\theta$ 改變。兩者都以 0 °C 及 100 °C 定標，並假設讀數隨溫度線性改變。下列哪些敘述正確？\\(1) 在 80 °C 至 100 °C 之間，Y 比 X 靈敏。\\(2) 用 X 製成的溫度計在 0 °C 至 100 °C 之間的讀數都正確。\\(3) 用 Y 製成的溫度計在 50 °C 時讀數正確。',
    r'The graph shows how two thermometric properties X and Y (read on the same meter) change with temperature $\theta$ from 0 °C to 100 °C. Both are calibrated at 0 °C and 100 °C, assuming the reading changes linearly with temperature. Which of the following statements are correct?\\(1) Between 80 °C and 100 °C, Y is more sensitive than X.\\(2) A thermometer made with X reads correctly between 0 °C and 100 °C.\\(3) A thermometer made with Y reads correctly at 50 °C.',
    st('12'), [st('1'), st('13'), st('23')], 'C',
    r'(1) 正確：80 °C 至 100 °C 間 Y 的斜率較大。(2) 正確：X 是直線，線性定標正確。(3) 錯誤：Y 在 50 °C 的讀數為 8，而線性定標下 8 對應 $\dfrac{8-4}{20-4}\times100=25$ °C，讀數偏低。',
    r'(1) is correct: between 80 °C and 100 °C, Y has a larger slope. (2) is correct: X is a straight line, so linear calibration is right. (3) is wrong: Y reads 8 at 50 °C, but by linear calibration 8 corresponds to $\dfrac{8-4}{20-4}\times100=25$ °C, so it reads low.',
    **figs(g_xy)))

ra, rb, res21 = (5.20 - 4.70) / 2, (1.10 - 1.06) / 2, 0.01
Q.append(mc(3,
    r'一個熱敏電阻器的電阻在 20 °C 至 22 °C 之間由 5.20 k$\Omega$ 降至 4.70 k$\Omega$，在 90 °C 至 92 °C 之間由 1.10 k$\Omega$ 降至 1.06 k$\Omega$。電阻表可讀至 0.01 k$\Omega$。在 90 °C 附近，這溫度計能分辨的最小溫度變化約是多少？',
    r'The resistance of a thermistor falls from 5.20 k$\Omega$ to 4.70 k$\Omega$ between 20 °C and 22 °C, and from 1.10 k$\Omega$ to 1.06 k$\Omega$ between 90 °C and 92 °C. The ohmmeter reads to 0.01 k$\Omega$. Near 90 °C, what is the smallest temperature change this thermometer can detect?',
    '%s °C' % sf(res21 / rb, 1), ['%s °C' % sf(res21 / ra, 1), '%s °C' % sf(rb / res21, 1), '%s °C' % sf(rb, 1)], 'B',
    r'90 °C 附近每 1 °C 改變 $\dfrac{1.10-1.06}{2}=%s$ k$\Omega$，最小溫度變化 $=\dfrac{0.01}{%s}=%s$ °C。0.04 °C 是 20 °C 附近的答案；2 °C 是把除數倒轉；0.02 °C 誤把每 °C 的電阻變化當作答案。' % (sf(rb, 1), sf(rb, 1), sf(res21 / rb, 1)),
    r'Near 90 °C the change per °C is $\dfrac{1.10-1.06}{2}=%s$ k$\Omega$, so the smallest change $=\dfrac{0.01}{%s}=%s$ °C. 0.04 °C is the answer near 20 °C; 2 °C inverts the division; 0.02 °C mistakes the resistance change per °C for the answer.' % (sf(rb, 1), sf(rb, 1), sf(res21 / rb, 1))))

Q.append(mc(3,
    r'定容氣體溫度計以困在固定體積內的氣體的壓強作測溫性質。下列哪些敘述正確？\\(1) 氣體的壓強隨溫度有明顯的改變，所以它很靈敏。\\(2) 它體積大、反應慢，不方便日常使用。\\(3) 它適合量度一隻細小昆蟲的體溫。',
    r'A constant-volume gas thermometer uses the pressure of a gas trapped in a fixed volume as its thermometric property. Which of the following statements are correct?\\(1) The pressure of the gas changes noticeably with temperature, so it is very sensitive.\\(2) It is bulky and slow to respond, so it is inconvenient for everyday use.\\(3) It is suitable for measuring the body temperature of a small insect.',
    st('12'), [st('2'), st('13'), st('23')], 'D',
    r'(1) 正確：氣體壓強隨溫度改變明顯。(2) 正確：裝置大，氣體及容器要一段時間才達熱平衡。(3) 錯誤：大容器會吸去昆蟲的熱，而且無法與細小物體良好接觸。',
    r'(1) is correct: the gas pressure changes noticeably with temperature. (2) is correct: the apparatus is large, and the gas and container take time to reach thermal equilibrium. (3) is wrong: the large container would take heat from the insect and cannot make good contact with a small object.'))

R0, k23, res23, want = 50.0, 0.20, 0.1, 0.1
need_k = res23 / want
R0n = R0 * need_k / k23
Q.append(mc(3,
    r'一條金屬線在 0 °C 的電阻為 50 $\Omega$，溫度每升 1 °C 電阻增加 0.20 $\Omega$。電阻表可讀至 0.1 $\Omega$。若要分辨 0.1 °C 的溫度變化，應改用同一種金屬、同一粗幼但較長的金屬線。新金屬線在 0 °C 的電阻最少要多大？（每 1 °C 的電阻增加與金屬線的電阻成正比。）',
    r'A metal wire has a resistance of 50 $\Omega$ at 0 °C, and its resistance increases by 0.20 $\Omega$ for each 1 °C rise. The ohmmeter reads to 0.1 $\Omega$. To detect a temperature change of 0.1 °C, a longer wire of the same metal and thickness is to be used. What is the minimum resistance of the new wire at 0 °C? (The increase in resistance per °C is proportional to the resistance of the wire.)',
    '%s $\\Omega$' % sf(R0n, 3), ['%s $\\Omega$' % sf(R0n * 2, 3), '%s $\\Omega$' % sf(R0 * 2, 3), '%s $\\Omega$' % sf(R0 / 2, 3)], 'A',
    r'0.1 °C 要令電阻改變最少 0.1 $\Omega$，即每 1 °C 改變 $\dfrac{0.1}{0.1}=1.0$ $\Omega$，是原來的 $\dfrac{1.0}{0.20}=5$ 倍。電阻要是 $50\times5=%s$ $\Omega$。' % sf(R0n, 3),
    r'A 0.1 °C change must change the resistance by at least 0.1 $\Omega$, i.e. 1.0 $\Omega$ per °C, which is $\dfrac{1.0}{0.20}=5$ times the original. The resistance must be $50\times5=%s$ $\Omega$.' % sf(R0n, 3)))

Q.append(mc(3,
    r'玻管液體溫度計的液柱上升，是因為液體膨脹得比玻璃多。假如玻璃泡和毛細管的玻璃每升 1 °C 的膨脹（按體積計）剛好等於液體的膨脹，溫度上升時會怎樣？',
    r'The column of a liquid-in-glass thermometer rises because the liquid expands more than the glass. If the glass of the bulb and tube expanded (by volume) exactly as much as the liquid for each 1 °C rise, what would happen when the temperature rises?',
    ('液柱不會移動，所以不能用來量度溫度', 'The column would not move, so it could not be used to measure temperature'),
    [('液柱上升得更快', 'The column would rise faster'),
     ('液柱會下降', 'The column would fall'),
     ('液柱照常上升，因為只有液體會膨脹', 'The column would rise as usual, because only the liquid expands')], 'C',
    r'液柱位置取決於液體膨脹與玻璃容器膨脹的差。若兩者相同，容器剛好容納膨脹後的液體，液柱不動，量不到溫度變化。這說明液柱溫度計的測溫性質其實是「液體相對玻璃的膨脹」。',
    r'The column position depends on the difference between the expansion of the liquid and that of the glass container. If they were equal, the container would exactly hold the expanded liquid and the column would not move, so no change could be shown. The property really used is the expansion of the liquid relative to the glass.'))

Q.append(mc(2,
    r'一個實驗要量度 0 °C 至 300 °C 的溫度，並由電腦讀數。可選用的溫度計有：酒精溫度計（酒精沸點 78 °C）、水銀溫度計、熱電偶溫度計、一個電阻在 150 °C 以上不再改變的熱敏電阻器。應選哪一個？',
    r'An experiment needs to measure temperatures from 0 °C to 300 °C, read by a computer. The choices are: an alcohol thermometer (boiling point of alcohol 78 °C), a mercury thermometer, a thermocouple thermometer, and a thermistor whose resistance stops changing above 150 °C. Which should be chosen?',
    ('熱電偶溫度計', 'The thermocouple thermometer'),
    [('酒精溫度計', 'The alcohol thermometer'),
     ('水銀溫度計', 'The mercury thermometer'),
     ('該熱敏電阻器', 'The thermistor')], 'D',
    r'要由電腦讀數，須用電學測溫性質，排除兩支液柱溫度計（酒精亦會沸騰）。該熱敏電阻器在 150 °C 以上電阻不變，不能分辨 150 °C 至 300 °C。熱電偶量程大又輸出電壓，最合適。',
    r'For computer reading, an electrical property is needed, which rules out the two liquid-in-glass thermometers (alcohol would also boil). The thermistor cannot distinguish 150 °C to 300 °C since its resistance stops changing. The thermocouple has a wide range and gives a voltage output, so it is the most suitable.'))

# =====================================================================
# 結構題（SQ）：design × 15、prop × 15
# =====================================================================
T = 'design'

Q.append(sq(1,
    r'圖示一支水銀臨牀溫度計。',
    r'The figure shows a mercury clinical thermometer.',
    [P(1, 2, r'臨牀溫度計的毛細管比一般實驗室溫度計的窄得多。說明原因。', r'The bore of a clinical thermometer is much narrower than that of an ordinary laboratory thermometer. State the reason.',
       r'令溫度計很靈敏，體溫的細小改變（0.1 °C）也能令水銀柱移動明顯的距離 \quad 1',
       r'To make the thermometer very sensitive, so that a small change in body temperature (0.1 °C) moves the thread a noticeable distance \quad 1', '1'),
     P(1, 2, r'這溫度計的量程只有 35 °C 至 42 °C。說明這樣設計的好處。', r'The range of this thermometer is only 35 °C to 42 °C. State the advantage of this design.',
       r'人體溫度只在這範圍內；量程短，靈敏度高時玻璃管仍不會太長 \quad 1',
       r'Body temperature lies within this range; with a short range, the tube need not be too long even though the sensitivity is high \quad 1', '1'),
     P(2, 3, r'一名護士用它量得第一名病人的體溫為 38.3 °C，沒有甩動便為第二名體溫 37.1 °C 的病人量度。第二名病人的讀數是多少？解釋你的答案。', r'A nurse measures 38.3 °C for a first patient and, without shaking it, uses it on a second patient whose body temperature is 37.1 °C. What reading is obtained for the second patient? Explain your answer.',
       r'38.3 °C \quad 1\\收縮處上方的水銀不能流回玻璃泡；37.1 °C 低於 38.3 °C，水銀不會被推高，水銀柱停在原位 \quad 1',
       r'38.3 °C \quad 1\\The mercury above X cannot flow back into the bulb; 37.1 °C is below 38.3 °C, so the mercury is not pushed higher and the thread stays where it was \quad 1', '1+1')],
    **figs(clinical)))

LIQ = [('水銀', 'mercury', -39, 357), ('酒精', 'alcohol', -114, 78), ('戊烷', 'pentane', -130, 36), ('甘油', 'glycerol', 18, 290)]


def t_liq(L, rows=LIQ):
    h = {'zh': ['液體', r'凝固點 / °C', r'沸點 / °C'], 'en': ['liquid', r'freezing point / °C', r'boiling point / °C']}[L]
    r = [h] + [[(a if L == 'zh' else b), ('%d' % c).replace('-', '$-$'), '%d' % d] for a, b, c, d in rows]
    return table(r, widths=[2.0, 3.0, 3.0])


Q.append(sq(1,
    r'下表列出四種液體在標準大氣壓下的凝固點及沸點。一名學生想選用其中一種液體製造玻管液體溫度計。',
    r'The table shows the freezing points and boiling points of four liquids at standard atmospheric pressure. A student wants to choose one of them to make a liquid-in-glass thermometer.',
    [P(1, 1, r'哪一種液體可用來量度 $-120$ °C？', r'Which liquid can be used to measure $-120$ °C?',
       r'戊烷 \quad 1', r'Pentane \quad 1', '1'),
     P(1, 1, r'哪些液體可用來量度 30 °C 至 250 °C 的溫度？', r'Which liquids can be used to measure temperatures from 30 °C to 250 °C?',
       r'水銀和甘油 \quad 1', r'Mercury and glycerol \quad 1', '1'),
     P(2, 3, r'解釋為何四種液體之中，只有水銀適合用來量度 0 °C 至 100 °C 的溫度。', r'Explain why, of the four liquids, only mercury is suitable for measuring temperatures from 0 °C to 100 °C.',
       r'液體在整個量程內都要保持液態 \quad 1\\酒精及戊烷的沸點低於 100 °C，會沸騰；甘油的凝固點 18 °C 高於 0 °C，會凝固。只有水銀在 0 °C 至 100 °C 都是液體 \quad 1',
       r'The liquid must stay liquid over the whole range \quad 1\\Alcohol and pentane boil below 100 °C; glycerol freezes at 18 °C, above 0 °C. Only mercury is liquid from 0 °C to 100 °C \quad 1', '1+1')],
    **figs(t_liq)))

Q.append(sq(2,
    r'圖示兩支玻管液體溫度計 P 和 Q 的剖面放大圖（不按比例）。兩者盛有同一種液體，毛細管的管徑相同。P 的玻璃泡較大，Q 的玻璃泡較小而且玻璃壁較薄。（玻璃的膨脹可略去不計。）',
    r'The figure shows enlarged sections of two liquid-in-glass thermometers P and Q (not to scale). They contain the same liquid and have capillary tubes of the same bore. P has a larger bulb, while Q has a smaller bulb with a thinner glass wall. (Neglect the expansion of glass.)',
    [P(2, 3, r'哪一支溫度計較靈敏？解釋你的答案。', r'Which thermometer is more sensitive? Explain your answer.',
       r'P \quad 1\\P 的液體較多，每升 1 °C 膨脹的體積較多，而毛細管相同，所以液柱移動較長 \quad 1',
       r'P \quad 1\\P holds more liquid, so the volume expansion per °C is larger; with the same bore, its column moves further \quad 1', '1+1'),
     P(2, 3, r'哪一支溫度計的反應時間較短？解釋你的答案。', r'Which thermometer has a shorter response time? Explain your answer.',
       r'Q \quad 1\\Q 的玻璃壁較薄，熱量較快傳到液體；而且液體較少，較快升溫至與周圍相同 \quad 1',
       r'Q \quad 1\\Q has a thinner wall, so heat reaches the liquid faster; it also holds less liquid, which warms up to the surrounding temperature faster \quad 1', '1+1')],
    fig=PIC + section(0, 0.62, 0.10, 0.1, 'P', top=2.8, level=1.9) + section(2.3, 0.40, 0.035, 0.1, 'Q', top=2.8, level=1.3) + END))

Q.append(sq(2,
    r'一名學生把一支玻璃泡很大的實驗室溫度計（原本在室溫）放進一支小試管內約 2 cm$^3$ 的熱水中，等讀數穩定後記錄。他發現讀數比用另一方法量得的水溫低了好幾度。',
    r'A student puts a laboratory thermometer with a very large bulb (initially at room temperature) into about 2 cm$^3$ of hot water in a small test tube and records the steady reading. He finds that the reading is several degrees lower than the water temperature found by another method.',
    [P(2, 3, r'解釋為何讀數偏低。', r'Explain why the reading is too low.',
       r'溫度計比水冷，放入後要從水吸收熱量才升溫 \quad 1\\水的份量很少，失去熱量後溫度明顯下降，溫度計讀到的是下降後的溫度 \quad 1',
       r'The thermometer is cooler than the water and absorbs heat from it to warm up \quad 1\\There is very little water, so losing this heat lowers its temperature noticeably; the thermometer reads this lowered temperature \quad 1', '1+1'),
     P(2, 3, r'建議一種較合適的溫度計，並解釋為何它較合適。', r'Suggest a more suitable thermometer and explain why it is more suitable.',
       r'熱電偶（或細小的熱敏電阻器探頭） \quad 1\\感應部分很細小，升溫只需吸收很少熱量，水溫幾乎不受影響（反應亦較快） \quad 1',
       r'A thermocouple (or a small thermistor probe) \quad 1\\Its sensing part is tiny and absorbs very little heat to warm up, so the water temperature is hardly affected (it also responds faster) \quad 1', '1+1')]))


def cool_graph(L):
    yl = r'讀數 / °C' if L == 'zh' else r'reading / °C'
    c = []
    for tau, nm, lp, anc in ((6.0, 'M', (11, 6.5), 'above right'), (2.5, 'N', (3.2, 9), 'left')):
        c.append((samp(lambda t, tau=tau: 30 * math.exp(-t / tau), 0, 40, 80), 'thick', nm, lp, anc))
    return graph(0, 40, 2, 0, 32, 2, r'$t$ / s', yl, c, c=0.38, xt=5, yt=2)


tM = 6.0 * math.log(30)
Q.append(sq(2,
    r'兩支溫度計 M 和 N 原本在 30 °C 的室溫中，在時間 $t=0$ 同時放進一大杯不斷攪拌的冰水混合物中。線圖顯示它們的讀數怎樣隨時間改變。',
    r'Two thermometers M and N, initially at a room temperature of 30 °C, are put into a large, well-stirred ice-water mixture at time $t=0$. The graph shows how their readings change with time.',
    [P(1, 1, r'哪一支溫度計的反應時間較短？', r'Which thermometer has a shorter response time?',
       r'N \quad 1', r'N \quad 1', '1'),
     P(1, 2, r'由線圖估計 M 的讀數要多久才降至 1 °C。', r'From the graph, estimate how long it takes for the reading of M to fall to 1 °C.',
       r'約 %d s（接受 18 s 至 22 s） \quad 1' % round(tM), r'About %d s (accept 18 s to 22 s) \quad 1' % round(tM), '1'),
     P(2, 3, r'兩支溫度計盛有同一種液體。寫出 N 在設計上可能與 M 不同的兩點，以解釋線圖的分別。', r'Both thermometers contain the same liquid. Give two possible differences in the design of N compared with M that explain the graph.',
       r'N 的玻璃泡較小（液體較少） \quad 1\\N 的玻璃泡玻璃壁較薄 \quad 1',
       r'N has a smaller bulb (less liquid) \quad 1\\N has a thinner glass wall at the bulb \quad 1', '1+1')],
    **figs(cool_graph)))

Q.append(sq(2,
    r'水銀的凝固點為 $-39$ °C、沸點為 357 °C；酒精的凝固點為 $-114$ °C、沸點為 78 °C。實驗室有水銀溫度計和酒精溫度計各一支。',
    r'Mercury freezes at $-39$ °C and boils at 357 °C; alcohol freezes at $-114$ °C and boils at 78 °C. A laboratory has one mercury thermometer and one alcohol thermometer.',
    [P(1, 2, r'解釋為何水銀溫度計不能用來量度 $-50$ °C 的溫度。', r'Explain why the mercury thermometer cannot measure a temperature of $-50$ °C.',
       r'$-50$ °C 低於水銀的凝固點，水銀會凝固，液柱不能移動 \quad 1',
       r'$-50$ °C is below the freezing point of mercury, so the mercury solidifies and the column cannot move \quad 1', '1'),
     P(1, 2, r'量度沸水的溫度時，應選用哪一支溫度計？解釋你的答案。', r'Which thermometer should be used to measure the temperature of boiling water? Explain your answer.',
       r'水銀溫度計，因為 100 °C 高於酒精的沸點，酒精會沸騰，但仍低於水銀的沸點 \quad 1',
       r'The mercury thermometer, because 100 °C is above the boiling point of alcohol, which would boil, but below that of mercury \quad 1', '1'),
     P(1, 2, r'水銀是熱的良導體。這對水銀溫度計的反應時間有何影響？', r'Mercury is a good conductor of heat. How does this affect the response time of a mercury thermometer?',
       r'熱量很快傳遍玻璃泡內的水銀，反應時間較短 \quad 1',
       r'Heat spreads quickly through the mercury in the bulb, so the response time is shorter \quad 1', '1'),
     P(1, 2, r'水銀不透光而且有光澤。說明這對讀數有甚麼好處。', r'Mercury is opaque and shiny. State how this helps in taking readings.',
       r'不用染色也容易看見水銀柱 \quad 1', r'The mercury thread is easy to see without adding dye \quad 1', '1')]))

dV7, gap7, rng7 = 0.90, 5.0, 50
A7 = dV7 / gap7
Q.append(sq(2,
    r'一名學生設計一支量度 0 °C 至 %d °C 的玻管液體溫度計。玻璃泡內的液體溫度每升 1 °C，體積增加 %s mm$^3$。他想刻度上每 1 °C 相距 %s mm。（玻璃的膨脹可略去不計。）' % (rng7, sf(dV7, 2), sf(gap7, 2)),
    r'A student designs a liquid-in-glass thermometer for measuring 0 °C to %d °C. The volume of the liquid in the bulb increases by %s mm$^3$ for each 1 °C rise. He wants the 1 °C marks on the scale to be %s mm apart. (Neglect the expansion of glass.)' % (rng7, sf(dV7, 2), sf(gap7, 2)),
    [P(2, 3, r'求所需毛細管的截面積。', r'Find the required cross-sectional area of the bore.',
       r'截面積 $=\dfrac{\text{每 1 °C 膨脹的體積}}{\text{每 1 °C 的移動距離}}=\dfrac{%s}{%s}$ \quad 1M\\$=%s$ mm$^2$ \quad 1A' % (sf(dV7, 2), sf(gap7, 2), sf(A7, 2)),
       r'Area $=\dfrac{\text{volume expansion per °C}}{\text{distance moved per °C}}=\dfrac{%s}{%s}$ \quad 1M\\$=%s$ mm$^2$ \quad 1A' % (sf(dV7, 2), sf(gap7, 2), sf(A7, 2)), '1M+1A'),
     P(1, 2, r'0 °C 至 %d °C 的刻度共有多長？' % rng7, r'How long is the scale from 0 °C to %d °C?' % rng7,
       r'$%d\times%s=%s$ mm \quad 1A' % (rng7, sf(gap7, 2), sf(rng7 * gap7, 3)), r'$%d\times%s=%s$ mm \quad 1A' % (rng7, sf(gap7, 2), sf(rng7 * gap7, 3)), '1A'),
     P(2, 3, r'另一名同學建議把毛細管做得更窄，令每 1 °C 相距 10 mm。寫出這建議的一個好處及一個壞處。', r'A classmate suggests making the bore even narrower so that the 1 °C marks are 10 mm apart. State one advantage and one disadvantage of this suggestion.',
       r'好處：溫度計更靈敏，較易讀出細小的溫度變化 \quad 1\\壞處：刻度長度加倍至 500 mm，玻璃管太長（或同一長度下量程減半；液柱太幼難以看見） \quad 1',
       r'Advantage: the thermometer is more sensitive and small temperature changes are easier to read \quad 1\\Disadvantage: the scale doubles to 500 mm, making the tube too long (or the range is halved for the same length; the thread is too thin to see) \quad 1', '1+1')]))

Q.append(sq(2,
    r'一間水族館用電子溫度計監察魚缸的水溫。溫度計的探頭內有一個熱敏電阻器，探頭用一條長電線連接到魚缸外的顯示器。探頭的外殼是一條細小的薄金屬管。',
    r'An aquarium uses an electronic thermometer to monitor the water temperature of a fish tank. The probe contains a thermistor and is connected by a long cable to a display outside the tank. The casing of the probe is a small, thin metal tube.',
    [P(1, 1, r'寫出這溫度計的測溫性質。', r'State the thermometric property of this thermometer.',
       r'熱敏電阻器的電阻 \quad 1', r'The resistance of the thermistor \quad 1', '1'),
     P(2, 3, r'寫出這溫度計比玻管液體溫度計更適合這用途的兩個原因。', r'Give two reasons why this thermometer is more suitable for this purpose than a liquid-in-glass thermometer.',
       r'任何兩項，每項 1 分：可在魚缸外遙距讀數；讀數可連續記錄或接駁警報器（數據收集器）；探頭細小，反應快；沒有玻璃，不易打破 \quad 1+1',
       r'Any two, 1 mark each: it can be read remotely outside the tank; readings can be logged continuously or linked to an alarm (data-logger); the small probe responds quickly; no glass to break \quad 1+1', '1+1'),
     P(1, 2, r'解釋為何探頭外殼用細小的薄金屬管。', r'Explain why the casing of the probe is a small, thin metal tube.',
       r'金屬導熱好，而且探頭細小、管壁薄，熱量很快傳到熱敏電阻器，反應時間短 \quad 1',
       r'Metal conducts heat well, and a small thin-walled probe lets heat reach the thermistor quickly, giving a short response time \quad 1', '1')]))


def lab_thermo(L):
    t = {'zh': ('玻璃泡（玻璃壁很薄）', '毛細管（管徑很窄）', '玻璃管（玻璃很厚）'),
         'en': ('bulb (very thin glass wall)', 'capillary tube (very narrow bore)', 'glass stem (very thick glass)')}[L]
    b = PIC + thermometer(0, 0, length=4.6, level=0.4)
    b += r'\draw[-{Stealth[length=1.6mm]}] (1.2,-0.1) node[right,inner sep=1pt] {%s} -- (0.17,0);' % t[0]
    b += r'\draw[-{Stealth[length=1.6mm]}] (1.2,1.6) node[right,inner sep=1pt] {%s} -- (0.0,1.6);' % t[1]
    b += r'\draw[-{Stealth[length=1.6mm]}] (1.2,3.6) node[right,inner sep=1pt] {%s} -- (0.08,3.6);' % t[2]
    return b + END


Q.append(sq(1,
    r'圖示一支實驗室用的玻管液體溫度計及它的一些設計特點。',
    r'The figure shows a laboratory liquid-in-glass thermometer and some of its design features.',
    [P(1, 2, r'為何玻璃泡的玻璃壁很薄？', r'Why is the glass wall of the bulb very thin?',
       r'令熱量很快傳到液體，反應時間短 \quad 1', r'So that heat passes to the liquid quickly, giving a short response time \quad 1', '1'),
     P(1, 2, r'為何毛細管的管徑很窄？', r'Why is the bore of the capillary tube very narrow?',
       r'液體膨脹少許，液柱已上升較長距離，溫度計較靈敏 \quad 1', r'A small expansion of the liquid makes the column rise a long distance, so the thermometer is more sensitive \quad 1', '1'),
     P(1, 2, r'為何玻璃管的玻璃很厚？', r'Why is the glass of the stem very thick?',
       r'令溫度計堅固不易破（亦可像放大鏡般放大液柱） \quad 1', r'To make the thermometer strong (it also magnifies the thread like a lens) \quad 1', '1')],
    **figs(lab_thermo)))

g10, st10 = 15.0, 18.0
s10 = g10 / 100 * 2
Q.append(sq(3,
    r'一支玻管液體溫度計的 0 °C 與 100 °C 刻度相距 %s cm，0 °C 刻度以上的玻璃管可容納 %s cm 長的刻度。設計者想把溫度計的靈敏度加倍，但不改用另一種液體。' % (sf(g10, 3), sf(st10, 3)),
    r'On a liquid-in-glass thermometer, the 0 °C and 100 °C marks are %s cm apart, and the tube above the 0 °C mark can hold a scale %s cm long. The designer wants to double the sensitivity without changing the liquid.' % (sf(g10, 3), sf(st10, 3)),
    [P(2, 3, r'建議兩個可行的方法。', r'Suggest two possible ways.',
       r'把玻璃泡的容積加倍 \quad 1\\把毛細管的截面積減半（直徑減至約 0.71 倍） \quad 1',
       r'Double the volume of the bulb \quad 1\\Halve the cross-sectional area of the bore (diameter about 0.71 times) \quad 1', '1+1'),
     P(2, 3, r'靈敏度加倍後，若 0 °C 刻度的位置不變，求溫度計可量度的最高溫度。', r'After the sensitivity is doubled, with the 0 °C mark in the same place, find the highest temperature the thermometer can measure.',
       r'新靈敏度 $=2\times\dfrac{%s}{100}=%s$ cm °C$^{-1}$ \quad 1M\\最高溫度 $=\dfrac{%s}{%s}=%s$ °C \quad 1A' % (sf(g10, 3), sf(s10, 2), sf(st10, 3), sf(s10, 2), sf(st10 / s10, 2)),
       r'New sensitivity $=2\times\dfrac{%s}{100}=%s$ cm °C$^{-1}$ \quad 1M\\Highest temperature $=\dfrac{%s}{%s}=%s$ °C \quad 1A' % (sf(g10, 3), sf(s10, 2), sf(st10, 3), sf(s10, 2), sf(st10 / s10, 2)), '1M+1A'),
     P(1, 2, r'設計者想同時保留 0 °C 至 100 °C 的量程。他還要作甚麼改動？', r'The designer also wants to keep the range 0 °C to 100 °C. What further change is needed?',
       r'用較長的玻璃管，令 0 °C 刻度以上最少可容納 %s cm 的刻度 \quad 1' % sf(100 * s10, 2),
       r'Use a longer tube so that at least %s cm of scale fits above the 0 °C mark \quad 1' % sf(100 * s10, 2), '1')]))

gA, gB = 2.0, 10.0


def t11(L):
    if L == 'zh':
        rows = [['', '溫度計 A', '溫度計 B'], ['量程', r'$-10$ °C 至 110 °C', '35 °C 至 42 °C'], ['最小分度', '1 °C', '0.1 °C'],
                ['刻度上 1 °C 的長度', '%s mm' % sf(gA, 2), '%s mm' % sf(gB, 2)], ['收縮處', '沒有', '有']]
    else:
        rows = [['', 'thermometer A', 'thermometer B'], ['range', r'$-10$ °C to 110 °C', '35 °C to 42 °C'], ['smallest division', '1 °C', '0.1 °C'],
                ['length of 1 °C on scale', '%s mm' % sf(gA, 2), '%s mm' % sf(gB, 2)], ['constriction', 'no', 'yes']]
    return table(rows, widths=[3.8, 3.2, 3.0])


Q.append(sq(2,
    r'下表比較兩支水銀溫度計 A 和 B。',
    r'The table compares two mercury thermometers A and B.',
    [P(2, 2, r'哪一支溫度計較靈敏？它的靈敏度是另一支的多少倍？', r'Which thermometer is more sensitive? How many times as sensitive as the other is it?',
       r'B \quad 1\\$\dfrac{%s}{%s}=%s$ 倍 \quad 1' % (sf(gB, 2), sf(gA, 2), sf(gB / gA, 1)),
       r'B \quad 1\\$\dfrac{%s}{%s}=%s$ times \quad 1' % (sf(gB, 2), sf(gA, 2), sf(gB / gA, 1)), '1+1'),
     P(1, 2, r'解釋為何不可用 B 量度沸水的溫度。', r'Explain why B must not be used to measure the temperature of boiling water.',
       r'100 °C 遠超 B 的量程（最高 42 °C），水銀會膨脹至超出刻度，甚至令玻璃管破裂 \quad 1',
       r'100 °C is far above the range of B (up to 42 °C); the mercury would expand beyond the scale and might even break the tube \quad 1', '1'),
     P(1, 2, r'解釋為何 A 不適合用來量度病人的體溫。', r'Explain why A is not suitable for measuring the body temperature of a patient.',
       r'A 最小分度只有 1 °C，不能分辨體溫的細小變化（如 37.0 °C 與 37.6 °C）；而且沒有收縮處，取出後讀數會下降 \quad 1',
       r'A only reads to 1 °C, so it cannot show small changes in body temperature (e.g. 37.0 °C and 37.6 °C); it also has no constriction, so the reading falls when it is taken out \quad 1', '1')],
    **figs(t11)))

VP12, VQ12, AP12, AQ12, e12 = 400, 200, 0.040, 0.010, 0.18
mP, mQ = VP12 / 1000 * e12 / AP12, VQ12 / 1000 * e12 / AQ12


def t12s(L):
    if L == 'zh':
        rows = [['溫度計', r'玻璃泡容積 / mm$^3$', r'毛細管截面積 / mm$^2$'], ['P', '%d' % VP12, sf(AP12, 2)], ['Q', '%d' % VQ12, sf(AQ12, 2)]]
    else:
        rows = [['thermometer', r'bulb volume / mm$^3$', r'bore area / mm$^2$'], ['P', '%d' % VP12, sf(AP12, 2)], ['Q', '%d' % VQ12, sf(AQ12, 2)]]
    return table(rows, widths=[2.4, 3.6, 3.8])


Q.append(sq(3,
    r'兩支玻管液體溫度計 P 和 Q 盛有同一種液體，資料如下表。每 1000 mm$^3$ 的液體溫度每升 1 °C，體積增加 %s mm$^3$。兩支溫度計的玻璃壁厚度相同。（玻璃的膨脹可略去不計。）' % sf(e12, 2),
    r'Two liquid-in-glass thermometers P and Q contain the same liquid. Their data are shown in the table. For every 1000 mm$^3$ of the liquid, the volume increases by %s mm$^3$ for each 1 °C rise. The glass walls of the two bulbs have the same thickness. (Neglect the expansion of glass.)' % sf(e12, 2),
    [P(2, 4, r'求 P 和 Q 每升 1 °C 液柱移動的距離。', r'Find the distance moved by the column of P and of Q for each 1 °C rise.',
       r'P：$\dfrac{%d}{1000}\times%s\div%s=%s$ mm \quad 1M\\Q：$\dfrac{%d}{1000}\times%s\div%s=%s$ mm \quad 1A' % (VP12, sf(e12, 2), sf(AP12, 2), sf(mP, 2), VQ12, sf(e12, 2), sf(AQ12, 2), sf(mQ, 2)),
       r'P: $\dfrac{%d}{1000}\times%s\div%s=%s$ mm \quad 1M\\Q: $\dfrac{%d}{1000}\times%s\div%s=%s$ mm \quad 1A' % (VP12, sf(e12, 2), sf(AP12, 2), sf(mP, 2), VQ12, sf(e12, 2), sf(AQ12, 2), sf(mQ, 2)), '1M+1A'),
     P(1, 2, r'哪一支溫度計的反應時間較短？解釋你的答案。', r'Which thermometer has a shorter response time? Explain your answer.',
       r'Q，玻璃泡較小，液體較少，較快升溫 \quad 1', r'Q, because its bulb is smaller and holds less liquid, so it warms up faster \quad 1', '1'),
     P(2, 3, r'一名學生說：「玻璃泡越大，溫度計一定越好。」根據以上結果評論這句話。', r'A student says, "The larger the bulb, the better the thermometer must be." Comment on this statement using the results above.',
       r'不正確 \quad 1\\Q 的玻璃泡較小，但因毛細管較窄，反而比 P 靈敏（%s mm 對 %s mm）；而且大玻璃泡反應較慢，也會吸去被量度物體較多熱量 \quad 1' % (sf(mQ, 2), sf(mP, 2)),
       r'Incorrect \quad 1\\Q has the smaller bulb but, with its narrower bore, is more sensitive than P (%s mm vs %s mm); a large bulb also responds more slowly and takes more heat from the object \quad 1' % (sf(mQ, 2), sf(mP, 2)), '1+1')],
    **figs(t12s)))

Q.append(sq(1,
    r'一名廚師用一支電子探針溫度計量度焗爐內一大塊烤肉中心的溫度，焗爐溫度約 200 °C。探針是一條長而幼的金屬管，末端內有一個熱敏電阻器；探針用一條耐熱電線連接到爐外的顯示器。',
    r'A chef uses an electronic probe thermometer to measure the temperature at the centre of a large roast in an oven at about 200 °C. The probe is a long, thin metal tube with a thermistor at its tip, and a heat-resistant cable connects it to a display outside the oven.',
    [P(1, 2, r'酒精的沸點為 78 °C。解釋為何不用酒精溫度計放在焗爐內量度。', r'The boiling point of alcohol is 78 °C. Explain why an alcohol thermometer is not used inside the oven.',
       r'爐內溫度遠高於酒精的沸點，酒精會沸騰（溫度計會損壞） \quad 1', r'The oven temperature is far above the boiling point of alcohol, so the alcohol would boil (the thermometer would be damaged) \quad 1', '1'),
     P(1, 2, r'解釋為何探針是一條長而幼的金屬管。', r'Explain why the probe is a long, thin metal tube.',
       r'夠長才可插到肉的中心；幼而且是金屬，導熱好、吸熱少，反應快 \quad 1', r'It is long enough to reach the centre of the meat; being thin and metal, it conducts heat well and absorbs little heat, so it responds quickly \quad 1', '1'),
     P(1, 2, r'寫出把顯示器放在爐外的一個好處。', r'State one advantage of having the display outside the oven.',
       r'不用打開爐門便可讀數，爐內不會流失熱量（亦較安全） \quad 1', r'The reading can be taken without opening the oven door, so no heat is lost (and it is safer) \quad 1', '1')]))

Q.append(sq(2,
    r'一名學生想用實驗比較兩支溫度計 X 和 Y 的反應時間。她有一大杯熱水、攪拌棒及秒錶。',
    r'A student wants to compare the response times of two thermometers X and Y by experiment. She has a large beaker of hot water, a stirrer and a stopwatch.',
    [P(3, 5, r'描述實驗步驟，並說明如何由結果判斷哪一支溫度計的反應時間較短。', r'Describe the procedure, and state how to decide from the results which thermometer has the shorter response time.',
       r'先讓兩支溫度計在室溫中達至相同讀數 \quad 1\\在 $t=0$ 同時把兩支溫度計的玻璃泡完全浸入熱水，啟動秒錶，每隔數秒記錄兩者的讀數，直至讀數不再改變 \quad 1\\讀數較快達到穩定值的溫度計，反應時間較短 \quad 1',
       r'Let both thermometers reach the same reading at room temperature first \quad 1\\At $t=0$, put both bulbs fully into the hot water at the same time and start the stopwatch; record both readings every few seconds until they stop changing \quad 1\\The thermometer that reaches its steady reading sooner has the shorter response time \quad 1', '1+1+1'),
     P(1, 2, r'寫出一項令比較公平的預防措施。', r'State one precaution to make the comparison fair.',
       r'不斷攪拌熱水／用大量熱水令水溫保持不變／兩支溫度計放在杯中相同深度 \quad 1',
       r'Keep stirring the water / use a large amount of water so its temperature stays constant / place both bulbs at the same depth \quad 1', '1')]))

lo15, hi15, len15, s0_15 = -40, 50, 30.0, 0.200
smax = len15 / (hi15 - lo15)
LIQ15 = [('水銀', 'mercury', -39, 357), ('酒精', 'alcohol', -114, 78), ('水', 'water', 0, 100)]
Q.append(sq(3,
    r'一個氣象站需要一支玻管液體溫度計量度 $-40$ °C 至 50 °C 的氣溫。下表列出三種液體的凝固點及沸點。',
    r'A weather station needs a liquid-in-glass thermometer to measure air temperatures from $-40$ °C to 50 °C. The table shows the freezing and boiling points of three liquids.',
    [P(2, 3, r'應選用哪一種液體？解釋你的答案。', r'Which liquid should be used? Explain your answer.',
       r'酒精 \quad 1\\酒精在 $-40$ °C 至 50 °C 都是液體；水銀在 $-39$ °C 凝固，水在 0 °C 凝固，都不能量度 $-40$ °C \quad 1',
       r'Alcohol \quad 1\\Alcohol is liquid from $-40$ °C to 50 °C; mercury freezes at $-39$ °C and water at 0 °C, so neither can measure $-40$ °C \quad 1', '1+1'),
     P(2, 3, r'玻璃管上最多可容納 %s cm 長的刻度。求溫度計的最大靈敏度（以 cm °C$^{-1}$ 表示）。' % sf(len15, 3), r'The tube can hold a scale at most %s cm long. Find the maximum sensitivity of the thermometer (in cm °C$^{-1}$).' % sf(len15, 3),
       r'溫度範圍 $=50-(-40)=90$ °C \quad 1M\\最大靈敏度 $=\dfrac{%s}{90}=%s$ cm °C$^{-1}$ \quad 1A' % (sf(len15, 3), sf(smax, 3)),
       r'Temperature range $=50-(-40)=90$ °C \quad 1M\\Maximum sensitivity $=\dfrac{%s}{90}=%s$ cm °C$^{-1}$ \quad 1A' % (sf(len15, 3), sf(smax, 3)), '1M+1A'),
     P(1, 2, r'另一支用相同玻璃泡及同一種液體的溫度計，靈敏度為 %s cm °C$^{-1}$。要達到 (b) 的靈敏度，新毛細管的直徑應是它的多少倍？' % sf(s0_15, 3),
       r'Another thermometer with the same bulb and liquid has a sensitivity of %s cm °C$^{-1}$. To achieve the sensitivity in (b), how many times its bore diameter should the new bore diameter be?' % sf(s0_15, 3),
       r'截面積比 $=\dfrac{%s}{%s}$，直徑比 $=\sqrt{\dfrac{%s}{%s}}=%s$ \quad 1A' % (sf(s0_15, 3), sf(smax, 3), sf(s0_15, 3), sf(smax, 3), sf(math.sqrt(s0_15 / smax), 3)),
       r'Area ratio $=\dfrac{%s}{%s}$, diameter ratio $=\sqrt{\dfrac{%s}{%s}}=%s$ \quad 1A' % (sf(s0_15, 3), sf(smax, 3), sf(s0_15, 3), sf(smax, 3), sf(math.sqrt(s0_15 / smax), 3)), '1A')],
    **figs(t_liq, rows=LIQ15)))

# ---------------------------------------------------------------------
T = 'prop'

Q.append(sq(1,
    r'不同的溫度計利用不同的測溫性質。',
    r'Different thermometers use different thermometric properties.',
    [P(1, 1, r'寫出熱電偶溫度計的測溫性質。', r'State the thermometric property of a thermocouple thermometer.',
       r'兩個接點之間的電動勢（電壓） \quad 1', r'The e.m.f. (voltage) between the two junctions \quad 1', '1'),
     P(1, 1, r'寫出鉑電阻溫度計的測溫性質。', r'State the thermometric property of a platinum resistance thermometer.',
       r'鉑金屬線的電阻 \quad 1', r'The resistance of the platinum wire \quad 1', '1'),
     P(2, 3, r'寫出一個好的測溫性質須符合的兩項要求。', r'State two requirements of a good thermometric property.',
       r'任何兩項，每項 1 分：隨溫度連續地改變；在量程內單向改變（每個數值只對應一個溫度）；改變明顯、容易量度；可重複（同一溫度總得到同一數值） \quad 1+1',
       r'Any two, 1 mark each: it changes continuously with temperature; it changes in one direction within the range (each value gives one temperature); the change is large enough to measure easily; it is reproducible (the same temperature always gives the same value) \quad 1+1', '1+1')]))

TT2 = [20, 40, 60, 80]


def t2(L):
    h = {'zh': [r'溫度 / °C', r'電阻 / k$\Omega$'], 'en': [r'temperature / °C', r'resistance / k$\Omega$']}[L]
    return table([[h[0]] + ['%d' % t for t in TT2], [h[1]] + [sf(Rth(t), 2) for t in TT2]], widths=[3.2] + [1.2] * 4)


p2b = P(1, 2, r'下表為實驗結果。描述熱敏電阻器的電阻怎樣隨溫度改變。', r'The table shows the results. Describe how the resistance of the thermistor changes with temperature.',
        r'溫度上升，電阻減少（溫度越高，減少得越慢） \quad 1', r'As the temperature rises, the resistance decreases (more slowly at higher temperatures) \quad 1', '1')
p2b.update(figs(t2))
Q.append(sq(1,
    r'一名學生把一個熱敏電阻器及一支溫度計放在一杯水中，逐步加熱水，並用電阻表量度熱敏電阻器的電阻。',
    r'A student puts a thermistor and a thermometer in a beaker of water, heats the water gradually and measures the resistance of the thermistor with an ohmmeter.',
    [P(1, 1, r'這實驗中熱敏電阻器的測溫性質是甚麼？', r'What is the thermometric property of the thermistor in this experiment?',
       r'它的電阻 \quad 1', r'Its resistance \quad 1', '1'),
     p2b,
     P(1, 2, r'為何每次記錄讀數前都要攪拌水？', r'Why should the water be stirred before each reading?',
       r'令水溫均勻，熱敏電阻器與溫度計處於相同溫度 \quad 1', r'So that the water temperature is uniform and the thermistor and thermometer are at the same temperature \quad 1', '1')],
    **figs(fig_thermistor_bath)))


def g_abc(L):
    xl = r'$\theta$ / °C'
    yl = r'$G$'
    ca = [(0, 2), (100, 12)]
    cb = samp(lambda x: 2 + 12 * math.exp(-x / 45), 0, 100, 30)
    cc = [(0, 6), (40, 6)] + [(x, 6 + 0.0015 * (x - 40) ** 2) for x in range(45, 101, 5)]
    return graph(0, 100, 10, 0, 16, 1, xl, yl,
                 [(ca, 'thick', 'A', (100, 12), 'above right'), (cb, 'thick', 'B', (6, 13), 'right'),
                  (cc, 'thick', 'C', (100, 6 + 0.0015 * 3600), 'below right')], c=0.42, xt=2, yt=4)


Q.append(sq(2,
    r'線圖顯示三種物質 A、B 和 C 的某性質 $G$ 由 0 °C 至 100 °C 怎樣隨溫度 $\theta$ 改變。',
    r'The graph shows how a property $G$ of three substances A, B and C changes with temperature $\theta$ from 0 °C to 100 °C.',
    [P(2, 2, r'哪些物質的性質 $G$ 可用作量度 0 °C 至 100 °C 的測溫性質？', r'For which substances can property $G$ be used as a thermometric property for 0 °C to 100 °C?',
       r'A \quad 1\\B \quad 1', r'A \quad 1\\B \quad 1', '1+1'),
     P(1, 2, r'解釋為何 C 不適合。', r'Explain why C is unsuitable.',
       r'0 °C 至 40 °C 之間 $G$ 不變，同一個 $G$ 值對應很多溫度，不能分辨 \quad 1', r'$G$ is constant from 0 °C to 40 °C, so one value of $G$ corresponds to many temperatures and they cannot be distinguished \quad 1', '1'),
     P(1, 2, r'一名學生說 B 不適合，因為它的 $G$ 隨溫度上升而減少。評論這說法。', r'A student says that B is unsuitable because its $G$ decreases as the temperature rises. Comment on this.',
       r'不正確：$G$ 只要單向改變，每個值對應一個溫度便可，減少也可以 \quad 1', r'Incorrect: $G$ only needs to change in one direction so that each value gives one temperature; decreasing is fine \quad 1', '1')],
    **figs(g_abc)))

RA0, RA1, RB0, RB1, res4 = 20.0, 27.8, 50.0, 69.5, 0.1
kA, kB = (RA1 - RA0) / 100, (RB1 - RB0) / 100


def t4(L):
    h = {'zh': ['金屬線', r'0 °C 的電阻 / $\Omega$', r'100 °C 的電阻 / $\Omega$'], 'en': ['wire', r'resistance at 0 °C / $\Omega$', r'resistance at 100 °C / $\Omega$']}[L]
    return table([h, ['A', sf(RA0, 3), sf(RA1, 3)], ['B', sf(RB0, 3), sf(RB1, 3)]], widths=[1.8, 4.0, 4.2])


Q.append(sq(2,
    r'下表列出兩條金屬線 A 和 B 在冰點及汽點的電阻。假設電阻隨溫度線性改變。',
    r'The table shows the resistances of two metal wires A and B at the ice point and the steam point. Assume the resistance changes linearly with temperature.',
    [P(2, 3, r'求 A 和 B 的電阻每升 1 °C 的改變。', r'Find the change in resistance per °C for A and for B.',
       r'A：$\dfrac{%s-%s}{100}=%s$ $\Omega$ °C$^{-1}$ \quad 1M\\B：$\dfrac{%s-%s}{100}=%s$ $\Omega$ °C$^{-1}$ \quad 1A' % (sf(RA1, 3), sf(RA0, 3), sf(kA, 3), sf(RB1, 3), sf(RB0, 3), sf(kB, 3)),
       r'A: $\dfrac{%s-%s}{100}=%s$ $\Omega$ °C$^{-1}$ \quad 1M\\B: $\dfrac{%s-%s}{100}=%s$ $\Omega$ °C$^{-1}$ \quad 1A' % (sf(RA1, 3), sf(RA0, 3), sf(kA, 3), sf(RB1, 3), sf(RB0, 3), sf(kB, 3)), '1M+1A'),
     P(2, 3, r'電阻表可讀至 0.1 $\Omega$。分別求用 A 和 B 能分辨的最小溫度變化，並指出哪一條較適合製造靈敏的溫度計。', r'The ohmmeter reads to 0.1 $\Omega$. Find the smallest temperature change that can be detected with A and with B, and state which wire is better for a sensitive thermometer.',
       r'A：$\dfrac{0.1}{%s}=%s$ °C；B：$\dfrac{0.1}{%s}=%s$ °C \quad 1A\\B 較適合 \quad 1' % (sf(kA, 3), sf(res4 / kA, 2), sf(kB, 3), sf(res4 / kB, 2)),
       r'A: $\dfrac{0.1}{%s}=%s$ °C; B: $\dfrac{0.1}{%s}=%s$ °C \quad 1A\\B is better \quad 1' % (sf(kA, 3), sf(res4 / kA, 2), sf(kB, 3), sf(res4 / kB, 2)), '1A+1')],
    **figs(t4)))

VW = [(0, '1000.13'), (2, '1000.03'), (4, '1000.00'), (6, '1000.03'), (8, '1000.12'), (10, '1000.27')]


def t5(L):
    h = {'zh': [r'溫度 / °C', r'體積 / cm$^3$'], 'en': [r'temperature / °C', r'volume / cm$^3$']}[L]
    return table([[h[0]] + ['%d' % a for a, b in VW], [h[1]] + [b for a, b in VW]], widths=[3.0] + [1.45] * 6)


Q.append(sq(1,
    r'下表列出一定質量的水在 0 °C 至 10 °C 的體積。',
    r'The table shows the volume of a fixed mass of water from 0 °C to 10 °C.',
    [P(1, 2, r'描述水的體積怎樣隨溫度改變。', r'Describe how the volume of water changes with temperature.',
       r'由 0 °C 至 4 °C 體積減少，4 °C 以上體積增加 \quad 1', r'The volume decreases from 0 °C to 4 °C and increases above 4 °C \quad 1', '1'),
     P(2, 3, r'解釋為何不可用水的體積作測溫性質量度 0 °C 至 10 °C 的溫度。', r'Explain why the volume of water cannot be used as a thermometric property for 0 °C to 10 °C.',
       r'在 4 °C 兩邊有兩個溫度的體積相同（例如 2 °C 及 6 °C 都是 1000.03 cm$^3$） \quad 1\\同一讀數對應兩個溫度，不能確定溫度 \quad 1',
       r'Two temperatures on either side of 4 °C give the same volume (e.g. 2 °C and 6 °C both give 1000.03 cm$^3$) \quad 1\\One reading corresponds to two temperatures, so the temperature cannot be found \quad 1', '1+1'),
     P(1, 2, r'寫出水不適合作一般實驗室溫度計液體的另一原因。', r'State another reason why water is unsuitable as the liquid in a general laboratory thermometer.',
       r'水在 0 °C 凝固／在 100 °C 沸騰，量程太小；或水無色難以看見；或水的膨脹很小（任何一項） \quad 1',
       r'Water freezes at 0 °C / boils at 100 °C, so the range is too small; or water is colourless and hard to see; or its expansion is very small (any one) \quad 1', '1')],
    **figs(t5)))

Q.append(sq(2,
    r'圖示一個熱電偶溫度計。兩種不同的金屬 A 和 B 接成兩個接點，冷接點放在冰水混合物中，熱接點放在待測液體中，電壓由毫伏特計讀出。',
    r'The figure shows a thermocouple thermometer. Two different metals A and B are joined to form two junctions. The cold junction is in an ice-water mixture and the hot junction is in the liquid under test. The voltage is read on a millivoltmeter.',
    [P(1, 1, r'寫出這溫度計的測溫性質。', r'State the thermometric property of this thermometer.',
       r'兩接點之間的電動勢（電壓） \quad 1', r'The e.m.f. (voltage) between the two junctions \quad 1', '1'),
     P(1, 2, r'解釋為何冷接點要放在冰水混合物中。', r'Explain why the cold junction is placed in an ice-water mixture.',
       r'令冷接點保持在固定的溫度（0 °C），電動勢便只由熱接點的溫度決定 \quad 1', r'To keep the cold junction at a fixed temperature (0 °C), so that the e.m.f. depends only on the temperature of the hot junction \quad 1', '1'),
     P(2, 3, r'寫出熱電偶溫度計比水銀溫度計優勝的兩點。', r'State two advantages of a thermocouple thermometer over a mercury thermometer.',
       r'任何兩項，每項 1 分：量程大，可量度很高溫度；接點細小，反應快、可量度細小物體；輸出電壓，可遙距讀數或接駁數據收集器 \quad 1+1',
       r'Any two, 1 mark each: wide range, can measure very high temperatures; small junction, so fast response and can measure small objects; gives a voltage output, so can be read remotely or connected to a data-logger \quad 1+1', '1+1')],
    **figs(fig_thermocouple)))

PG = [(0, 100.0), (25, 109.2), (50, 118.3), (75, 127.5), (100, 136.6)]
kG = (PG[-1][1] - PG[0][1]) / 100


def t7(L):
    h = {'zh': [r'溫度 / °C', r'壓強 / kPa'], 'en': [r'temperature / °C', r'pressure / kPa']}[L]
    return table([[h[0]] + ['%d' % a for a, b in PG], [h[1]] + [dp(b) for a, b in PG]], widths=[3.0] + [1.3] * 5)


Q.append(sq(1,
    r'一個定容氣體溫度計內的氣體在不同溫度的壓強如下表。',
    r'The table shows the pressure of the gas in a constant-volume gas thermometer at different temperatures.',
    [P(1, 2, r'由數據說明氣體的壓強適合作測溫性質。', r'Use the data to show that the gas pressure is suitable as a thermometric property.',
       r'溫度每升 25 °C，壓強增加約 9.1 至 9.2 kPa，隨溫度均勻（單向）增加 \quad 1', r'For every 25 °C rise, the pressure increases by about 9.1 to 9.2 kPa; it increases uniformly (in one direction) with temperature \quad 1', '1'),
     P(2, 2, r'求溫度每升 1 °C 壓強的平均增加。', r'Find the average increase in pressure for each 1 °C rise.',
       r'$\dfrac{%s-%s}{100}$ \quad 1M\\$=%s$ kPa °C$^{-1}$ \quad 1A' % (dp(PG[-1][1]), dp(PG[0][1]), sf(kG, 3)),
       r'$\dfrac{%s-%s}{100}$ \quad 1M\\$=%s$ kPa °C$^{-1}$ \quad 1A' % (dp(PG[-1][1]), dp(PG[0][1]), sf(kG, 3)), '1M+1A'),
     P(1, 2, r'寫出定容氣體溫度計不適合日常使用的一個原因。', r'State one reason why a constant-volume gas thermometer is not convenient for everyday use.',
       r'體積大、笨重；或反應慢（任何一項） \quad 1', r'It is bulky; or it responds slowly (any one) \quad 1', '1')],
    **figs(t7)))

r8 = {t: Rth(t) for t in (20, 30, 80, 90)}
k8a, k8b = (r8[20] - r8[30]) / 10, (r8[80] - r8[90]) / 10
Q.append(sq(2,
    r'線圖顯示一個熱敏電阻器的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。它在 20 °C、30 °C、80 °C 及 90 °C 的電阻分別為 %s k$\Omega$、%s k$\Omega$、%s k$\Omega$ 及 %s k$\Omega$。' % tuple(sf(r8[t], 3) for t in (20, 30, 80, 90)),
    r'The graph shows how the resistance $R$ of a thermistor changes with temperature $\theta$. Its resistances at 20 °C, 30 °C, 80 °C and 90 °C are %s k$\Omega$, %s k$\Omega$, %s k$\Omega$ and %s k$\Omega$ respectively.' % tuple(sf(r8[t], 3) for t in (20, 30, 80, 90)),
    [P(2, 3, r'分別求 20 °C 至 30 °C 之間及 80 °C 至 90 °C 之間，溫度每升 1 °C 電阻的平均改變。', r'Find the average change in resistance per °C between 20 °C and 30 °C, and between 80 °C and 90 °C.',
       r'20 °C 至 30 °C：$\dfrac{%s-%s}{10}=%s$ k$\Omega$ °C$^{-1}$ \quad 1M\\80 °C 至 90 °C：$\dfrac{%s-%s}{10}=%s$ k$\Omega$ °C$^{-1}$ \quad 1A' % (sf(r8[20], 3), sf(r8[30], 3), sf(k8a, 2), sf(r8[80], 3), sf(r8[90], 3), sf(k8b, 2)),
       r'20 °C to 30 °C: $\dfrac{%s-%s}{10}=%s$ k$\Omega$ °C$^{-1}$ \quad 1M\\80 °C to 90 °C: $\dfrac{%s-%s}{10}=%s$ k$\Omega$ °C$^{-1}$ \quad 1A' % (sf(r8[20], 3), sf(r8[30], 3), sf(k8a, 2), sf(r8[80], 3), sf(r8[90], 3), sf(k8b, 2)), '1M+1A'),
     P(1, 2, r'這熱敏電阻器溫度計在哪一個溫度範圍較靈敏？', r'In which temperature range is this thermistor thermometer more sensitive?',
       r'20 °C 至 30 °C（低溫時曲線較陡，每 1 °C 電阻改變較大） \quad 1', r'20 °C to 30 °C (the curve is steeper at low temperatures, so the resistance changes more per °C) \quad 1', '1'),
     P(1, 2, r'電阻表可讀至 0.01 k$\Omega$。求在 80 °C 至 90 °C 之間能分辨的最小溫度變化。', r'The ohmmeter reads to 0.01 k$\Omega$. Find the smallest temperature change that can be detected between 80 °C and 90 °C.',
       r'$\dfrac{0.01}{%s}=%s$ °C \quad 1A' % (sf(k8b, 2), sf(0.01 / k8b, 2)), r'$\dfrac{0.01}{%s}=%s$ °C \quad 1A' % (sf(k8b, 2), sf(0.01 / k8b, 2)), '1A')],
    **figs(g_th)))

V9, k9, r9s = 60.0, 0.22, 1.0
Q.append(sq(2,
    r'一名學生把一定質量的空氣困在一支針筒內，並保持壓強不變，想用空氣的體積作測溫性質。空氣在 0 °C 時的體積為 %s cm$^3$，溫度每升 1 °C 體積增加 %s cm$^3$。針筒的刻度可讀至 %s cm$^3$。' % (sf(V9, 3), sf(k9, 2), sf(r9s, 2)),
    r'A student traps a fixed mass of air in a syringe at constant pressure and wants to use the volume of the air as a thermometric property. The volume of the air at 0 °C is %s cm$^3$, and it increases by %s cm$^3$ for each 1 °C rise. The syringe scale reads to %s cm$^3$.' % (sf(V9, 3), sf(k9, 2), sf(r9s, 2)),
    [P(1, 2, r'求空氣在 100 °C 時的體積。', r'Find the volume of the air at 100 °C.',
       r'$%s+100\times%s=%s$ cm$^3$ \quad 1A' % (sf(V9, 3), sf(k9, 2), sf(V9 + 100 * k9, 3)), r'$%s+100\times%s=%s$ cm$^3$ \quad 1A' % (sf(V9, 3), sf(k9, 2), sf(V9 + 100 * k9, 3)), '1A'),
     P(2, 3, r'求用這針筒能分辨的最小溫度變化。', r'Find the smallest temperature change that can be detected with this syringe.',
       r'$\dfrac{%s}{%s}$ \quad 1M\\$=%s$ °C \quad 1A' % (sf(r9s, 2), sf(k9, 2), sf(r9s / k9, 2)), r'$\dfrac{%s}{%s}$ \quad 1M\\$=%s$ °C \quad 1A' % (sf(r9s, 2), sf(k9, 2), sf(r9s / k9, 2)), '1M+1A'),
     P(2, 3, r'這裝置是否適合量度室溫在一天內的變化（約數度）？解釋你的答案，並建議一個改善方法。', r'Is this device suitable for measuring the change in room temperature during a day (a few degrees)? Explain your answer and suggest one improvement.',
       r'不適合，只能分辨約 %s °C 的變化，比室溫的變化還大 \quad 1\\把空氣接到一條幼長的玻璃管，用一小段液體顯示體積的改變（同樣的體積改變令液柱移動較長距離） \quad 1' % sf(r9s / k9, 2),
       r'Not suitable: it can only detect changes of about %s °C, larger than the change in room temperature \quad 1\\Connect the air to a long narrow glass tube with a short liquid index, so the same volume change moves the index a longer distance \quad 1' % sf(r9s / k9, 2), '1+1')]))

X10 = [10.0, 12.5, 15.0, 17.5, 20.0]
Y10 = [10.0, 11.0, 13.0, 16.0, 20.0]
th10 = (Y10[2] - Y10[0]) / (Y10[-1] - Y10[0]) * 100


def t10(L):
    h = {'zh': [r'溫度 / °C', r'性質 X', r'性質 Y'], 'en': [r'temperature / °C', r'property X', r'property Y']}[L]
    return table([[h[0]] + ['%d' % t for t in range(0, 101, 25)], [h[1]] + [dp(v) for v in X10], [h[2]] + [dp(v) for v in Y10]], widths=[3.0] + [1.2] * 5)


Q.append(sq(3,
    r'下表列出某裝置的兩個性質 X 和 Y（以同一單位量度）在不同溫度的數值。',
    r'The table shows the values of two properties X and Y of a device (measured in the same unit) at different temperatures.',
    [P(1, 2, r'哪一個性質隨溫度線性改變？用數據說明。', r'Which property changes linearly with temperature? Use the data to explain.',
       r'X：每升 25 °C 都增加 2.5 \quad 1', r'X: it increases by 2.5 for every 25 °C rise \quad 1', '1'),
     P(2, 3, r'用 Y 製成的溫度計以 0 °C 及 100 °C 定標，並假設 Y 隨溫度線性改變。當實際溫度為 50 °C 時，這溫度計的讀數是多少？', r'A thermometer using Y is calibrated at 0 °C and 100 °C, assuming Y changes linearly with temperature. What does it read when the actual temperature is 50 °C?',
       r'$\dfrac{%s-%s}{%s-%s}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % (dp(Y10[2]), dp(Y10[0]), dp(Y10[-1]), dp(Y10[0]), sf(th10, 2)),
       r'$\dfrac{%s-%s}{%s-%s}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % (dp(Y10[2]), dp(Y10[0]), dp(Y10[-1]), dp(Y10[0]), sf(th10, 2)), '1M+1A'),
     P(1, 2, r'要製造刻度均勻的溫度計，應選用哪一個性質？解釋你的答案。', r'Which property should be used to make a thermometer with a uniform scale? Explain your answer.',
       r'X，因為它隨溫度線性改變，以兩個固定點定標後，中間各溫度的讀數都正確 \quad 1',
       r'X, because it changes linearly, so after calibration at the two fixed points the readings in between are all correct \quad 1', '1')],
    **figs(t10)))

Q.append(sq(1,
    r'汽車引擎的冷卻水內裝有一個熱敏電阻器，它以電線連接到儀錶板上的水溫錶，讓司機知道引擎的溫度。',
    r'A thermistor is placed in the cooling water of a car engine. It is connected by wires to a temperature gauge on the dashboard, so that the driver knows the engine temperature.',
    [P(1, 1, r'寫出這水溫錶的測溫性質。', r'State the thermometric property used by this gauge.',
       r'熱敏電阻器的電阻 \quad 1', r'The resistance of the thermistor \quad 1', '1'),
     P(1, 1, r'引擎開動後逐漸變熱。熱敏電阻器的電阻怎樣改變？', r'The engine gets hotter after it starts. How does the resistance of the thermistor change?',
       r'減少 \quad 1', r'It decreases \quad 1', '1'),
     P(1, 2, r'寫出用熱敏電阻器而不用玻管液體溫度計的一個原因。', r'State one reason for using a thermistor rather than a liquid-in-glass thermometer here.',
       r'可用電線把讀數傳到儀錶板，遙距讀數；或沒有玻璃，車輛震動時不易破（任何一項） \quad 1',
       r'The reading can be sent by wires to the dashboard for remote reading; or it has no glass to break when the car vibrates (any one) \quad 1', '1')]))

RM = (100.0, 119.5, 139.0)
RT = (6.00, 2.40, 1.00)
pM = (RM[2] - RM[0]) / RM[0] * 100
pT = (RT[0] - RT[2]) / RT[0] * 100


def t12p(L):
    h = {'zh': [r'溫度 / °C', r'金屬線的電阻 / $\Omega$', r'熱敏電阻器的電阻 / k$\Omega$'], 'en': [r'temperature / °C', r'metal wire / $\Omega$', r'thermistor / k$\Omega$']}[L]
    return table([h, ['0', dp(RM[0]), sf(RT[0], 3)], ['50', dp(RM[1]), sf(RT[1], 3)], ['100', dp(RM[2]), sf(RT[2], 3)]], widths=[2.6, 4.0, 4.6])


Q.append(sq(2,
    r'下表列出一條金屬線及一個熱敏電阻器在不同溫度的電阻。',
    r'The table shows the resistances of a metal wire and a thermistor at different temperatures.',
    [P(1, 1, r'哪一個元件的電阻隨溫度上升而減少？', r'Which component has a resistance that decreases as the temperature rises?',
       r'熱敏電阻器 \quad 1', r'The thermistor \quad 1', '1'),
     P(2, 3, r'由 0 °C 至 100 °C，分別求兩者電阻改變的百分率。', r'Find the percentage change in resistance of each from 0 °C to 100 °C.',
       r'金屬線：$\dfrac{%s-%s}{%s}\times100\%%=%s\%%$（增加） \quad 1\\熱敏電阻器：$\dfrac{%s-%s}{%s}\times100\%%=%s\%%$（減少） \quad 1' % (dp(RM[2]), dp(RM[0]), dp(RM[0]), sf(pM, 3), sf(RT[0], 3), sf(RT[2], 3), sf(RT[0], 3), sf(pT, 3)),
       r'Metal wire: $\dfrac{%s-%s}{%s}\times100\%%=%s\%%$ (increase) \quad 1\\Thermistor: $\dfrac{%s-%s}{%s}\times100\%%=%s\%%$ (decrease) \quad 1' % (dp(RM[2]), dp(RM[0]), dp(RM[0]), sf(pM, 3), sf(RT[0], 3), sf(RT[2], 3), sf(RT[0], 3), sf(pT, 3)), '1+1'),
     P(1, 2, r'金屬線的電阻在 0 °C 至 100 °C 之間均勻改變。若要製造刻度均勻的溫度計，應選用哪一個元件？', r'The resistance of the metal wire changes uniformly from 0 °C to 100 °C. Which component should be used to make a thermometer with a uniform scale?',
       r'金屬線（熱敏電阻器的改變雖大，但不均勻：0 °C 至 50 °C 減少 3.60 k$\Omega$，50 °C 至 100 °C 只減少 1.40 k$\Omega$） \quad 1',
       r'The metal wire (the thermistor changes more, but not uniformly: it falls by 3.60 k$\Omega$ from 0 °C to 50 °C but only 1.40 k$\Omega$ from 50 °C to 100 °C) \quad 1', '1')],
    **figs(t12p)))

Emax, thN = 1.5, 270.0
kE = Emax / thN ** 2
E13 = 1.2
dth13 = math.sqrt(thN ** 2 - E13 / kE)
t13a, t13b = thN - dth13, thN + dth13


def g_tc(L):
    xl = r'$\theta$ / °C'
    yl = r'$V$ / mV'
    f = lambda x: kE * (2 * thN * x - x * x)
    return graph(0, 500, 25, 0, 1.6, 0.1, xl, yl, [(samp(f, 0, 500, 50), 'thick', '', None, '')], c=0.38, xt=4, yt=2,
                 yfmt=lambda v: '%.1f' % v)


Q.append(sq(3,
    r'線圖顯示某溫度感應器的輸出電壓 $V$ 怎樣隨感應器的溫度 $\theta$ 改變。',
    r'The graph shows how the output voltage $V$ of a temperature sensor changes with the temperature $\theta$ of the sensor.',
    [P(2, 3, r'解釋為何這感應器不適合用來量度 0 °C 至 500 °C 的溫度。', r'Explain why this sensor is unsuitable for measuring temperatures from 0 °C to 500 °C.',
       r'輸出電壓先增加，約在 %d °C 達最大值後減少 \quad 1\\同一個電壓值對應兩個溫度，不能確定溫度 \quad 1' % round(thN),
       r'The output voltage first increases, reaches a maximum at about %d °C and then decreases \quad 1\\One value of voltage corresponds to two temperatures, so the temperature cannot be determined \quad 1' % round(thN), '1+1'),
     P(1, 2, r'當輸出電壓為 %s mV 時，由線圖讀出感應器兩個可能的溫度。' % sf(E13, 2), r'When the output voltage is %s mV, read from the graph the two possible temperatures of the sensor.' % sf(E13, 2),
       r'約 %d °C 及 %d °C（各接受 $\pm10$ °C） \quad 1' % (round(t13a, -1), round(t13b, -1)), r'About %d °C and %d °C (accept $\pm10$ °C each) \quad 1' % (round(t13a, -1), round(t13b, -1)), '1'),
     P(1, 2, r'寫出這感應器可用來量度溫度的範圍。', r'State the range of temperature this sensor can be used to measure.',
       r'0 °C 至約 %d °C（輸出電壓最大值以下） \quad 1' % round(thN), r'0 °C to about %d °C (below the maximum output voltage) \quad 1' % round(thN), '1')],
    **figs(g_tc)))

Q.append(sq(2,
    r'一名學生想用實驗測試一個金屬線圈的電阻是否適合作 0 °C 至 100 °C 的測溫性質。他使用圖示的裝置，另有冰塊、本生燈及攪拌棒。',
    r'A student wants to test by experiment whether the resistance of a metal coil is suitable as a thermometric property from 0 °C to 100 °C. He uses the set-up shown, together with ice, a Bunsen burner and a stirrer.',
    [P(3, 5, r'描述實驗步驟。', r'Describe the procedure.',
       r'先把線圈和溫度計放在冰水混合物中，記錄 0 °C 時的電阻 \quad 1\\慢慢加熱，不斷攪拌，每升約 10 °C 同時記錄溫度計讀數及電阻，直至水沸騰 \quad 1\\以電阻對溫度作圖 \quad 1',
       r'Put the coil and thermometer in an ice-water mixture and record the resistance at 0 °C \quad 1\\Heat slowly with constant stirring; at about every 10 °C record the thermometer reading and the resistance together, until the water boils \quad 1\\Plot resistance against temperature \quad 1', '1+1+1'),
     P(1, 2, r'怎樣由結果判斷電阻是否適合作測溫性質？', r'How can the results show whether the resistance is a suitable thermometric property?',
       r'若電阻隨溫度單向（最好均勻）而明顯地改變，每個電阻值只對應一個溫度，便適合 \quad 1',
       r'If the resistance changes noticeably and in one direction (preferably uniformly) with temperature, so that each resistance gives one temperature, it is suitable \quad 1', '1')],
    **figs(fig_thermistor_bath, coil=True)))

R015, k15, res15, want15 = 20.0, 0.0860, 0.01, 0.05
need15 = res15 / want15
R15n = R015 * need15 / k15
Q.append(sq(3,
    r'一個銅線圈在 0 °C 的電阻為 %s $\Omega$，溫度每升 1 °C 電阻增加 %s $\Omega$。電阻表可讀至 %s $\Omega$。（同一種銅線的電阻及每 1 °C 的電阻增加都與長度成正比。）' % (sf(R015, 3), sf(k15, 3), sf(res15, 1)),
    r'A copper coil has a resistance of %s $\Omega$ at 0 °C, and its resistance increases by %s $\Omega$ for each 1 °C rise. The ohmmeter reads to %s $\Omega$. (For the same copper wire, both the resistance and the increase per °C are proportional to the length.)' % (sf(R015, 3), sf(k15, 3), sf(res15, 1)),
    [P(2, 2, r'求能分辨的最小溫度變化。', r'Find the smallest temperature change that can be detected.',
       r'$\dfrac{%s}{%s}$ \quad 1M\\$=%s$ °C \quad 1A' % (sf(res15, 1), sf(k15, 3), sf(res15 / k15, 2)),
       r'$\dfrac{%s}{%s}$ \quad 1M\\$=%s$ °C \quad 1A' % (sf(res15, 1), sf(k15, 3), sf(res15 / k15, 2)), '1M+1A'),
     P(2, 3, r'若要分辨 %s °C 的溫度變化，線圈的長度最少要是原來的多少倍？' % sf(want15, 1), r'To detect a temperature change of %s °C, at least how many times the original length must the coil be?' % sf(want15, 1),
       r'每 1 °C 須改變 $\dfrac{%s}{%s}=%s$ $\Omega$ \quad 1M\\長度 $=\dfrac{%s}{%s}=%s$ 倍 \quad 1A' % (sf(res15, 1), sf(want15, 1), sf(need15, 1), sf(need15, 1), sf(k15, 3), sf(need15 / k15, 3)),
       r'Required change per °C $=\dfrac{%s}{%s}=%s$ $\Omega$ \quad 1M\\Length $=\dfrac{%s}{%s}=%s$ times \quad 1A' % (sf(res15, 1), sf(want15, 1), sf(need15, 1), sf(need15, 1), sf(k15, 3), sf(need15 / k15, 3)), '1M+1A'),
     P(1, 2, r'另一名學生建議改用熱敏電阻器。寫出熱敏電阻器與銅線圈比較的一個缺點。', r'Another student suggests using a thermistor instead. State one disadvantage of a thermistor compared with the copper coil.',
       r'熱敏電阻器的電阻隨溫度非線性改變，刻度不均勻（或量程較小） \quad 1', r'The resistance of a thermistor changes non-linearly with temperature, so the scale is not uniform (or its range is smaller) \quad 1', '1')]))

# =====================================================================
# 短計算（S）：design × 13、prop × 7
# =====================================================================
T = 'design'

L1, n1 = 56.0, 70
Q.append(s(1, 2, 3,
    r'一支臨牀溫度計上 35.0 °C 與 42.0 °C 的刻度相距 %s mm，刻度均勻，最小分度為 0.1 °C。相鄰兩條分度線相距多遠？' % sf(L1, 2),
    r'On a clinical thermometer, the 35.0 °C and 42.0 °C marks are %s mm apart. The scale is uniform and the smallest division is 0.1 °C. How far apart are two neighbouring division lines?' % sf(L1, 2),
    r'35.0 °C 至 42.0 °C 共有 $\dfrac{7.0}{0.1}=%d$ 格 \quad 1M\\每格 $=\dfrac{%s}{%d}=%s$ mm \quad 1A' % (n1, sf(L1, 2), n1, sf(L1 / n1, 2)),
    r'From 35.0 °C to 42.0 °C there are $\dfrac{7.0}{0.1}=%d$ divisions \quad 1M\\Each division $=\dfrac{%s}{%d}=%s$ mm \quad 1A' % (n1, sf(L1, 2), n1, sf(L1 / n1, 2))))

dV2, A2 = 0.36, 0.12
Q.append(s(1, 2, 3,
    r'一支溫度計玻璃泡內的液體溫度每升 1 °C，體積增加 %s mm$^3$。毛細管的截面積為 %s mm$^2$。溫度每升 1 °C，液柱上升多少？（玻璃的膨脹可略去不計。）' % (sf(dV2, 2), sf(A2, 2)),
    r'The liquid in the bulb of a thermometer increases in volume by %s mm$^3$ for each 1 °C rise. The cross-sectional area of the bore is %s mm$^2$. How far does the column rise for each 1 °C rise? (Neglect the expansion of glass.)' % (sf(dV2, 2), sf(A2, 2)),
    r'上升距離 $=\dfrac{%s}{%s}$ \quad 1M\\$=%s$ mm \quad 1A' % (sf(dV2, 2), sf(A2, 2), sf(dV2 / A2, 2)),
    r'Rise $=\dfrac{%s}{%s}$ \quad 1M\\$=%s$ mm \quad 1A' % (sf(dV2, 2), sf(A2, 2), sf(dV2 / A2, 2))))

s3, a3, b3 = 4.0, 22, 37
Q.append(s(1, 2, 3,
    r'一支溫度計的靈敏度為每 1 °C %s mm。把它由 %d °C 的室內拿到口中，讀數升至 %d °C。液柱移動了多少？' % (sf(s3, 2), a3, b3),
    r'A thermometer has a sensitivity of %s mm per °C. It is moved from a room at %d °C into a mouth, and the reading rises to %d °C. How far does the column move?' % (sf(s3, 2), a3, b3),
    r'溫度變化 $=%d-%d=%d$ °C \quad 1M\\移動距離 $=%d\times%s=%s$ mm \quad 1A' % (b3, a3, b3 - a3, b3 - a3, sf(s3, 2), sf((b3 - a3) * s3, 2)),
    r'Temperature change $=%d-%d=%d$ °C \quad 1M\\Distance $=%d\times%s=%s$ mm \quad 1A' % (b3, a3, b3 - a3, b3 - a3, sf(s3, 2), sf((b3 - a3) * s3, 2))))

LX4, LY4 = 18.0, 24.0
Q.append(s(1, 2, 3,
    r'溫度計 X 和 Y 的 0 °C 與 100 °C 刻度分別相距 %s cm 及 %s cm。哪一支較靈敏？每 1 °C 液柱移動的距離相差多少？' % (sf(LX4, 3), sf(LY4, 3)),
    r'The 0 °C and 100 °C marks of thermometers X and Y are %s cm and %s cm apart respectively. Which is more sensitive? By how much do the distances moved per °C differ?' % (sf(LX4, 3), sf(LY4, 3)),
    r'X：$%s$ cm °C$^{-1}$；Y：$%s$ cm °C$^{-1}$，Y 較靈敏 \quad 1\\相差 $%s$ cm °C$^{-1}$ \quad 1A' % (sf(LX4 / 100, 2), sf(LY4 / 100, 2), sf((LY4 - LX4) / 100, 1)),
    r'X: $%s$ cm °C$^{-1}$; Y: $%s$ cm °C$^{-1}$; Y is more sensitive \quad 1\\Difference $=%s$ cm °C$^{-1}$ \quad 1A' % (sf(LX4 / 100, 2), sf(LY4 / 100, 2), sf((LY4 - LX4) / 100, 1))))

s5 = 2.0
Q.append(s(2, 2, 3,
    r'一支溫度計的靈敏度為每 1 °C %s mm。若玻璃泡及液體不變，只把毛細管的直徑減半，新的靈敏度是多少？' % sf(s5, 2),
    r'A thermometer has a sensitivity of %s mm per °C. If only the bore diameter is halved, with the same bulb and liquid, what is the new sensitivity?' % sf(s5, 2),
    r'直徑減半，截面積變為 $\dfrac{1}{4}$ \quad 1M\\新靈敏度 $=4\times%s=%s$ mm °C$^{-1}$ \quad 1A' % (sf(s5, 2), sf(4 * s5, 2)),
    r'Halving the diameter makes the area $\dfrac{1}{4}$ \quad 1M\\New sensitivity $=4\times%s=%s$ mm °C$^{-1}$ \quad 1A' % (sf(s5, 2), sf(4 * s5, 2))))

s6 = 1.5
Q.append(s(2, 2, 3,
    r'一支溫度計的靈敏度為每 1 °C %s mm。新設計把玻璃泡容積增至 3 倍，毛細管截面積增至 2 倍，液體不變。新的靈敏度是多少？' % sf(s6, 2),
    r'A thermometer has a sensitivity of %s mm per °C. A new design triples the bulb volume and doubles the bore cross-sectional area, with the same liquid. What is the new sensitivity?' % sf(s6, 2),
    r'靈敏度 $\propto\dfrac{V}{A}$：$%s\times\dfrac{3}{2}$ \quad 1M\\$=%s$ mm °C$^{-1}$ \quad 1A' % (sf(s6, 2), sf(s6 * 1.5, 3)),
    r'Sensitivity $\propto\dfrac{V}{A}$: $%s\times\dfrac{3}{2}$ \quad 1M\\$=%s$ mm °C$^{-1}$ \quad 1A' % (sf(s6, 2), sf(s6 * 1.5, 3))))

L7, s7 = 25.0, 0.20
Q.append(s(2, 2, 3,
    r'一支溫度計的靈敏度為每 1 °C %s cm，0 °C 刻度以上的玻璃管可容納 %s cm 長的刻度。這溫度計可量度的最高溫度是多少？' % (sf(s7, 2), sf(L7, 3)),
    r'A thermometer has a sensitivity of %s cm per °C, and the tube above the 0 °C mark can hold a scale %s cm long. What is the highest temperature the thermometer can measure?' % (sf(s7, 2), sf(L7, 3)),
    r'最高溫度 $=\dfrac{%s}{%s}$ \quad 1M\\$=%s$ °C \quad 1A' % (sf(L7, 3), sf(s7, 2), sf(L7 / s7, 3)),
    r'Highest temperature $=\dfrac{%s}{%s}$ \quad 1M\\$=%s$ °C \quad 1A' % (sf(L7, 3), sf(s7, 2), sf(L7 / s7, 3))))

a8, b8, L8 = -20, 120, 28.0
Q.append(s(2, 2, 3,
    r'一支溫度計要量度 $-20$ °C 至 120 °C，而整個刻度不可長於 %s cm。這溫度計的最大靈敏度是多少？' % sf(L8, 3),
    r'A thermometer must measure from $-20$ °C to 120 °C, and the whole scale cannot be longer than %s cm. What is the maximum sensitivity of the thermometer?' % sf(L8, 3),
    r'溫度範圍 $=120-(-20)=%d$ °C \quad 1M\\最大靈敏度 $=\dfrac{%s}{%d}=%s$ cm °C$^{-1}$ \quad 1A' % (b8 - a8, sf(L8, 3), b8 - a8, sf(L8 / (b8 - a8), 2)),
    r'Temperature range $=120-(-20)=%d$ °C \quad 1M\\Maximum sensitivity $=\dfrac{%s}{%d}=%s$ cm °C$^{-1}$ \quad 1A' % (b8 - a8, sf(L8, 3), b8 - a8, sf(L8 / (b8 - a8), 2))))

dV9, g9 = 0.0090, 1.0
A9 = dV9 / (g9 * 10)
Q.append(s(2, 2, 3,
    r'一支臨牀溫度計玻璃泡內的水銀溫度每升 1 °C，體積增加 %s mm$^3$。設計者想刻度上每 0.1 °C 相距 %s mm。毛細管的截面積應是多少？（玻璃的膨脹可略去不計。）' % (sf(dV9, 2), sf(g9, 2)),
    r'The mercury in the bulb of a clinical thermometer increases in volume by %s mm$^3$ for each 1 °C rise. The designer wants the 0.1 °C marks to be %s mm apart. What should the cross-sectional area of the bore be? (Neglect the expansion of glass.)' % (sf(dV9, 2), sf(g9, 2)),
    r'每 1 °C 移動 $=10\times%s=%s$ mm \quad 1M\\截面積 $=\dfrac{%s}{%s}=%s$ mm$^2$ \quad 1A' % (sf(g9, 2), sf(10 * g9, 2), sf(dV9, 2), sf(10 * g9, 2), '9.0\\times10^{-4}'),
    r'Distance per °C $=10\times%s=%s$ mm \quad 1M\\Area $=\dfrac{%s}{%s}=%s$ mm$^2$ \quad 1A' % (sf(g9, 2), sf(10 * g9, 2), sf(dV9, 2), sf(10 * g9, 2), '9.0\\times10^{-4}')))
assert abs(A9 - 9.0e-4) < 1e-12

k10, s10m, L10 = 6.0, 0.25, 20.0
s10a = k10 * s10m
Q.append(s(3, 3, 4,
    r'一支水銀溫度計的靈敏度為每 1 °C %s cm。把同樣的玻璃泡及毛細管改為盛酒精，每升 1 °C 酒精膨脹的體積是同體積水銀的 %s 倍。若 0 °C 刻度以上的玻璃管可容納 %s cm 長的刻度，酒精溫度計可量度的最高溫度是多少？' % (sf(s10m, 2), sf(k10, 2), sf(L10, 3)),
    r'A mercury thermometer has a sensitivity of %s cm per °C. The same bulb and tube are filled with alcohol instead; for each 1 °C rise, alcohol expands by %s times as much volume as the same volume of mercury. If the tube above the 0 °C mark can hold a scale %s cm long, what is the highest temperature the alcohol thermometer can measure?' % (sf(s10m, 2), sf(k10, 2), sf(L10, 3)),
    r'酒精溫度計的靈敏度 $=%s\times%s=%s$ cm °C$^{-1}$ \quad 1M\\最高溫度 $=\dfrac{%s}{%s}$ \quad 1M\\$=%s$ °C \quad 1A' % (sf(k10, 2), sf(s10m, 2), sf(s10a, 2), sf(L10, 3), sf(s10a, 2), sf(L10 / s10a, 3)),
    r'Sensitivity of the alcohol thermometer $=%s\times%s=%s$ cm °C$^{-1}$ \quad 1M\\Highest temperature $=\dfrac{%s}{%s}$ \quad 1M\\$=%s$ °C \quad 1A' % (sf(k10, 2), sf(s10m, 2), sf(s10a, 2), sf(L10, 3), sf(s10a, 2), sf(L10 / s10a, 3))))

g11, est = 2.0, 0.5
Q.append(s(2, 2, 3,
    r'一支溫度計的刻度上每 1 °C 相距 %s mm。用肉眼讀數時，液柱頂的位置可估計至 %s mm。讀數最多可準確至多少 °C？' % (sf(g11, 2), sf(est, 1)),
    r'On the scale of a thermometer, the 1 °C marks are %s mm apart. By eye, the position of the top of the column can be estimated to %s mm. To how many °C can the reading be taken at best?' % (sf(g11, 2), sf(est, 1)),
    r'每 1 mm 對應 $\dfrac{1}{%s}=%s$ °C \quad 1M\\$%s\times%s=%s$ °C \quad 1A' % (sf(g11, 2), sf(1 / g11, 1), sf(est, 1), sf(1 / g11, 1), sf(est / g11, 2)),
    r'Each 1 mm corresponds to $\dfrac{1}{%s}=%s$ °C \quad 1M\\$%s\times%s=%s$ °C \quad 1A' % (sf(g11, 2), sf(1 / g11, 1), sf(est, 1), sf(1 / g11, 1), sf(est / g11, 2))))

s12, A12, e12b = 5.0, 0.020, 0.18
dV12 = s12 * A12
V12 = dV12 / e12b * 1000
Q.append(s(3, 3, 4,
    r'設計者想令一支溫度計每升 1 °C 液柱上升 %s mm，毛細管截面積為 %s mm$^2$。所用液體每 1000 mm$^3$ 溫度每升 1 °C 體積增加 %s mm$^3$。玻璃泡最少要盛多少液體？（玻璃的膨脹可略去不計。）' % (sf(s12, 2), sf(A12, 2), sf(e12b, 2)),
    r'A designer wants the column of a thermometer to rise %s mm for each 1 °C rise, with a bore cross-sectional area of %s mm$^2$. For every 1000 mm$^3$ of the liquid used, the volume increases by %s mm$^3$ for each 1 °C rise. At least how much liquid must the bulb hold? (Neglect the expansion of glass.)' % (sf(s12, 2), sf(A12, 2), sf(e12b, 2)),
    r'每 1 °C 須膨脹 $%s\times%s=%s$ mm$^3$ \quad 1M\\液體體積 $=\dfrac{%s}{%s}\times1000$ \quad 1M\\$=%s$ mm$^3$ \quad 1A' % (sf(s12, 2), sf(A12, 2), sf(dV12, 2), sf(dV12, 2), sf(e12b, 2), sf(V12, 3)),
    r'Required expansion per °C $=%s\times%s=%s$ mm$^3$ \quad 1M\\Volume of liquid $=\dfrac{%s}{%s}\times1000$ \quad 1M\\$=%s$ mm$^3$ \quad 1A' % (sf(s12, 2), sf(A12, 2), sf(dV12, 2), sf(dV12, 2), sf(e12b, 2), sf(V12, 3))))

s13, f13, d13 = 2.4, 1.5, 10
Q.append(s(2, 2, 3,
    r'一支水銀溫度計每升 1 °C 液柱上升 %s mm。用相同的玻璃泡及毛細管，改用另一種液體，它每升 1 °C 膨脹的體積是同體積水銀的 %s 倍。溫度上升 %d °C 時，新溫度計的液柱上升多少？' % (sf(s13, 2), sf(f13, 2), d13),
    r'The column of a mercury thermometer rises %s mm for each 1 °C rise. With the same bulb and tube, another liquid is used which expands by %s times as much volume as the same volume of mercury for each 1 °C rise. How far does the column of the new thermometer rise when the temperature rises by %d °C?' % (sf(s13, 2), sf(f13, 2), d13),
    r'新靈敏度 $=%s\times%s=%s$ mm °C$^{-1}$ \quad 1M\\上升 $=%d\times%s=%s$ mm \quad 1A' % (sf(f13, 2), sf(s13, 2), sf(f13 * s13, 2), d13, sf(f13 * s13, 2), sf(d13 * f13 * s13, 2)),
    r'New sensitivity $=%s\times%s=%s$ mm °C$^{-1}$ \quad 1M\\Rise $=%d\times%s=%s$ mm \quad 1A' % (sf(f13, 2), sf(s13, 2), sf(f13 * s13, 2), d13, sf(f13 * s13, 2), sf(d13 * f13 * s13, 2))))

# ---------------------------------------------------------------------
T = 'prop'

R1a, R1b = 20.0, 28.6
Q.append(s(1, 2, 3,
    r'一條銅線在 0 °C 的電阻為 %s $\Omega$，在 100 °C 的電阻為 %s $\Omega$。假設電阻隨溫度線性改變，溫度每升 1 °C 電阻增加多少？' % (sf(R1a, 3), sf(R1b, 3)),
    r'A copper wire has a resistance of %s $\Omega$ at 0 °C and %s $\Omega$ at 100 °C. Assuming the resistance changes linearly with temperature, by how much does the resistance increase for each 1 °C rise?' % (sf(R1a, 3), sf(R1b, 3)),
    r'$\dfrac{%s-%s}{100}$ \quad 1M\\$=%s$ $\Omega$ °C$^{-1}$ \quad 1A' % (sf(R1b, 3), sf(R1a, 3), sf((R1b - R1a) / 100, 3)),
    r'$\dfrac{%s-%s}{100}$ \quad 1M\\$=%s$ $\Omega$ °C$^{-1}$ \quad 1A' % (sf(R1b, 3), sf(R1a, 3), sf((R1b - R1a) / 100, 3))))

R2a, R2b = 8.0, 2.0
Q.append(s(1, 2, 3,
    r'一個熱敏電阻器的電阻由 20 °C 時的 %s k$\Omega$ 降至 60 °C 時的 %s k$\Omega$。在這範圍內，溫度每升 1 °C 電阻平均減少多少？' % (sf(R2a, 2), sf(R2b, 2)),
    r'The resistance of a thermistor falls from %s k$\Omega$ at 20 °C to %s k$\Omega$ at 60 °C. In this range, by how much does the resistance decrease on average for each 1 °C rise?' % (sf(R2a, 2), sf(R2b, 2)),
    r'$\dfrac{%s-%s}{60-20}$ \quad 1M\\$=%s$ k$\Omega$ °C$^{-1}$ \quad 1A' % (sf(R2a, 2), sf(R2b, 2), sf((R2a - R2b) / 40, 2)),
    r'$\dfrac{%s-%s}{60-20}$ \quad 1M\\$=%s$ k$\Omega$ °C$^{-1}$ \quad 1A' % (sf(R2a, 2), sf(R2b, 2), sf((R2a - R2b) / 40, 2))))

kP3, kT3, res3 = 0.39, 450, 1
Q.append(s(2, 2, 3,
    r'在室溫附近，一個鉑電阻溫度計的電阻每升 1 °C 增加 %s $\Omega$，一個熱敏電阻器的電阻每升 1 °C 減少 %d $\Omega$。電阻表可讀至 %d $\Omega$。分別求兩者能分辨的最小溫度變化。' % (sf(kP3, 2), kT3, res3),
    r'Near room temperature, the resistance of a platinum resistance thermometer increases by %s $\Omega$ per °C, and that of a thermistor decreases by %d $\Omega$ per °C. The ohmmeter reads to %d $\Omega$. Find the smallest temperature change each can detect.' % (sf(kP3, 2), kT3, res3),
    r'鉑：$\dfrac{1}{%s}=%s$ °C \quad 1A\\熱敏電阻器：$\dfrac{1}{%d}=%s$ °C \quad 1A' % (sf(kP3, 2), sf(res3 / kP3, 2), kT3, sf(res3 / kT3, 2)),
    r'Platinum: $\dfrac{1}{%s}=%s$ °C \quad 1A\\Thermistor: $\dfrac{1}{%d}=%s$ °C \quad 1A' % (sf(kP3, 2), sf(res3 / kP3, 2), kT3, sf(res3 / kT3, 2))))

p4a, p4b, r4 = 101.3, 138.4, 0.2
k4 = (p4b - p4a) / 100
Q.append(s(2, 2, 3,
    r'一個定容氣體溫度計在冰點及汽點的壓強分別為 %s kPa 及 %s kPa。壓強計可讀至 %s kPa。假設壓強隨溫度線性改變，求能分辨的最小溫度變化。' % (dp(p4a), dp(p4b), sf(r4, 1)),
    r'A constant-volume gas thermometer has pressures of %s kPa at the ice point and %s kPa at the steam point. The pressure gauge reads to %s kPa. Assuming the pressure changes linearly with temperature, find the smallest temperature change that can be detected.' % (dp(p4a), dp(p4b), sf(r4, 1)),
    r'每 1 °C 改變 $\dfrac{%s-%s}{100}=%s$ kPa \quad 1M\\最小溫度變化 $=\dfrac{%s}{%s}=%s$ °C \quad 1A' % (dp(p4b), dp(p4a), sf(k4, 3), sf(r4, 1), sf(k4, 3), sf(r4 / k4, 2)),
    r'Change per °C $=\dfrac{%s-%s}{100}=%s$ kPa \quad 1M\\Smallest change $=\dfrac{%s}{%s}=%s$ °C \quad 1A' % (dp(p4b), dp(p4a), sf(k4, 3), sf(r4, 1), sf(k4, 3), sf(r4 / k4, 2))))

k5, r5 = 52, 0.02
Q.append(s(2, 2, 3,
    r'一個熱電偶的電動勢每升 1 °C 增加 %d $\mu$V。所用的毫伏特計可讀至 %s mV。求能分辨的最小溫度變化。' % (k5, sf(r5, 1)),
    r'The e.m.f. of a thermocouple increases by %d $\mu$V for each 1 °C rise. The millivoltmeter used reads to %s mV. Find the smallest temperature change that can be detected.' % (k5, sf(r5, 1)),
    r'%d $\mu$V $=%s$ mV \quad 1M\\$\dfrac{%s}{%s}=%s$ °C \quad 1A' % (k5, sf(k5 / 1000, 2), sf(r5, 1), sf(k5 / 1000, 2), sf(r5 / (k5 / 1000), 2)),
    r'%d $\mu$V $=%s$ mV \quad 1M\\$\dfrac{%s}{%s}=%s$ °C \quad 1A' % (k5, sf(k5 / 1000, 2), sf(r5, 1), sf(k5 / 1000, 2), sf(r5 / (k5 / 1000), 2))))

RM6, pm6, RT6, kt6, dT6 = 100.0, 0.39, 10.0, 0.40, 5
RM6n, RT6n = RM6 + RM6 * pm6 / 100 * dT6, RT6 - kt6 * dT6
Q.append(s(3, 3, 4,
    r'在 25 °C 附近，一條金屬線的電阻每升 1 °C 增加 25 °C 時電阻的 %s\%%，一個熱敏電阻器的電阻每升 1 °C 減少 %s k$\Omega$。兩者在 25 °C 的電阻分別為 %s $\Omega$ 及 %s k$\Omega$。溫度升至 %d °C 時，兩者的電阻各是多少？哪一個的電阻改變百分率較大？' % (sf(pm6, 2), sf(kt6, 2), sf(RM6, 4), sf(RT6, 3), 25 + dT6),
    r'Near 25 °C, the resistance of a metal wire increases by %s\%% of its 25 °C value for each 1 °C rise, while the resistance of a thermistor decreases by %s k$\Omega$ for each 1 °C rise. At 25 °C their resistances are %s $\Omega$ and %s k$\Omega$ respectively. What are their resistances at %d °C? Which has the larger percentage change in resistance?' % (sf(pm6, 2), sf(kt6, 2), sf(RM6, 4), sf(RT6, 3), 25 + dT6),
    r'金屬線：$%s+%s\times%s\%%\times%d=%s$ $\Omega$ \quad 1A\\熱敏電阻器：$%s-%s\times%d=%s$ k$\Omega$ \quad 1A\\金屬線改變 $%s\%%$，熱敏電阻器改變 $%s\%%$，熱敏電阻器較大 \quad 1' % (sf(RM6, 4), sf(RM6, 4), sf(pm6, 2), dT6, sf(RM6n, 5), sf(RT6, 3), sf(kt6, 2), dT6, sf(RT6n, 2), sf(pm6 * dT6, 3), sf((RT6 - RT6n) / RT6 * 100, 2)),
    r'Metal wire: $%s+%s\times%s\%%\times%d=%s$ $\Omega$ \quad 1A\\Thermistor: $%s-%s\times%d=%s$ k$\Omega$ \quad 1A\\The wire changes by $%s\%%$ and the thermistor by $%s\%%$, so the thermistor is larger \quad 1' % (sf(RM6, 4), sf(RM6, 4), sf(pm6, 2), dT6, sf(RM6n, 5), sf(RT6, 3), sf(kt6, 2), dT6, sf(RT6n, 2), sf(pm6 * dT6, 3), sf((RT6 - RT6n) / RT6 * 100, 2))))

d7, a7, b7, r7, w7 = 3.6, 20, 80, 0.05, 0.5
k7 = d7 / (b7 - a7)
Q.append(s(3, 3, 4,
    r'某裝置的性質 $X$ 由 %d °C 至 %d °C 均勻地增加 %s 單位。讀數儀器可讀至 %s 單位。這裝置能否分辨 %s °C 的溫度變化？以計算支持你的答案。' % (a7, b7, sf(d7, 2), sf(r7, 1), sf(w7, 1)),
    r'A property $X$ of a device increases uniformly by %s units from %d °C to %d °C. The meter reads to %s units. Can the device detect a temperature change of %s °C? Support your answer with a calculation.' % (sf(d7, 2), a7, b7, sf(r7, 1), sf(w7, 1)),
    r'每 1 °C 改變 $\dfrac{%s}{%d}=%s$ 單位 \quad 1M\\最小溫度變化 $=\dfrac{%s}{%s}=%s$ °C \quad 1A\\大於 %s °C，所以不能 \quad 1' % (sf(d7, 2), b7 - a7, sf(k7, 2), sf(r7, 1), sf(k7, 2), sf(r7 / k7, 2), sf(w7, 1)),
    r'Change per °C $=\dfrac{%s}{%d}=%s$ units \quad 1M\\Smallest change $=\dfrac{%s}{%s}=%s$ °C \quad 1A\\This is larger than %s °C, so it cannot \quad 1' % (sf(d7, 2), b7 - a7, sf(k7, 2), sf(r7, 1), sf(k7, 2), sf(r7 / k7, 2), sf(w7, 1))))


# ---------------- 自我檢查 ----------------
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
    c = Counter((q['topic'], q['kind']) for q in Q)
    assert c == Counter({('design', 'MC'): 25, ('design', 'SQ'): 15, ('design', 'S'): 13,
                         ('prop', 'MC'): 25, ('prop', 'SQ'): 15, ('prop', 'S'): 7}), c
    d = Counter(q['diff'] for q in Q)
    assert d[1] == 30 and d[2] == 50 and d[3] == 20, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a


_selfcheck()
