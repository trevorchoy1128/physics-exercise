# A4 新題（批次 A4-b5）：量度比潛熱的實驗（exp）及比潛熱（latent）
# 重點：實驗步驟、對照組作用、數據分析及誤差。
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {
    'exp': {'zh': '量度比潛熱的實驗', 'en': 'Measuring specific latent heat'},
    'latent': {'zh': '比潛熱', 'en': 'Specific latent heat'},
}
T = 'exp'

LF = 3.34e5   # 冰的熔解比潛熱
LV = 2.26e6   # 水的汽化比潛熱
CW = 4200     # 水的比熱容量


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
    if float(sf(m, n)) >= 10:
        e += 1
        m = x / 10 ** e
    return r'%s\times10^{%d}' % (sf(m, n), e)


def Jk(x, n=3):
    """比潛熱：$a\\times10^b$ J kg$^{-1}$。"""
    return r'$%s$ J kg$^{-1}$' % sci(x, n)


def J(x, n=3):
    return r'$%s$ J' % sci(x, n)


GIVEN_F_ZH = r'（冰的熔解比潛熱 $=3.34\times10^{5}$ J kg$^{-1}$）'
GIVEN_F_EN = r'(Specific latent heat of fusion of ice $=3.34\times10^{5}$ J kg$^{-1}$)'
GIVEN_V_ZH = r'（水的汽化比潛熱 $=2.26\times10^{6}$ J kg$^{-1}$）'
GIVEN_V_EN = r'(Specific latent heat of vaporization of water $=2.26\times10^{6}$ J kg$^{-1}$)'
GIVEN_C_ZH = r'（水的比熱容量 $=4200$ J kg$^{-1}$ °C$^{-1}$）'
GIVEN_C_EN = r'(Specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$)'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=1.6mm]}'

LAB = {
    'zh': {'ice': '碎冰', 'heater': '加熱器', 'funnel': '漏斗', 'beaker': '燒杯', 'water': '水',
           'exp': '實驗組', 'ctrl': '對照組', 'jm': '焦耳計', 'ps': '電源', 'nc': '沒有接駁電源',
           'bal': '電子天平', 'th': '溫度計', 'cup': '發泡膠杯', 'stir': '攪拌器', 'icecube': '已抹乾的冰塊',
           'boil': '沸騰中的水', 'lid': '蓋'},
    'en': {'ice': 'crushed ice', 'heater': 'heater', 'funnel': 'funnel', 'beaker': 'beaker', 'water': 'water',
           'exp': 'experimental set', 'ctrl': 'control set', 'jm': 'joulemeter', 'ps': 'power supply', 'nc': 'not connected',
           'bal': 'electronic balance', 'th': 'thermometer', 'cup': 'polystyrene cup', 'stir': 'stirrer', 'icecube': 'dried ice cube',
           'boil': 'boiling water', 'lid': 'lid'},
}


def _funnel(xc, L, heater=True, wires=None):
    """單一漏斗：碎冰、加熱器、下方燒杯。wires=None 不畫電線；'free' 畫不接駁的電線。"""
    b = ''
    rim, bot, hw0, hw1, stem = 4.0, 2.3, 1.1, 0.12, 1.55
    hw = lambda y: hw1 + (hw0 - hw1) * (y - bot) / (rim - bot)
    # 碎冰
    y = 2.5
    row = 0
    while y < 3.86:
        w = hw(y) - 0.13
        x = xc - w + (0.11 if row % 2 else 0)
        while x <= xc + w + 1e-9:
            if not (heater and abs(x - xc) < 0.17):
                b += r'\draw[gray,fill=gray!12,line width=0.3pt] (%.3f,%.3f) circle (0.095);' % (x, y)
            x += 0.22
        y += 0.19
        row += 1
    b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (
        xc - hw0, rim, xc - hw1, bot, xc - hw1, stem, xc + hw0, rim, xc + hw1, bot, xc + hw1, stem)
    # 水滴
    b += r'\fill (%.3f,%.3f) circle (0.04);' % (xc, stem - 0.12)
    # 燒杯
    b += r'\fill[gray!15] (%.3f,0) rectangle (%.3f,0.38);' % (xc - 0.75, xc + 0.75)
    b += r'\draw[line width=0.8pt] (%.3f,1.35) -- (%.3f,0) -- (%.3f,0) -- (%.3f,1.35);' % (xc - 0.75, xc - 0.75, xc + 0.75, xc + 0.75)
    if heater:
        b += r'\draw[fill=gray!55,line width=0.6pt] (%.3f,2.75) rectangle (%.3f,4.55);' % (xc - 0.08, xc + 0.08)
        if wires == 'free':
            b += r'\draw[line width=0.6pt] (%.3f,4.55) .. controls (%.3f,4.95) .. (%.3f,5.0) (%.3f,4.55) .. controls (%.3f,4.95) .. (%.3f,5.05);' % (
                xc - 0.04, xc - 0.1, xc - 0.35, xc + 0.04, xc + 0.1, xc + 0.35)
            b += r'\fill (%.3f,5.0) circle (0.03) (%.3f,5.05) circle (0.03);' % (xc - 0.35, xc + 0.35)
            b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,5.08) {（%s）};' % (xc, LAB[L]['nc']) if L == 'zh' else \
                r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,5.08) {(%s)};' % (xc, LAB[L]['nc'])
    return b


def fig_funnels(L, ctrl=True, meter=True, labels=True, names=True):
    """量度冰的熔解比潛熱：實驗組（加熱器接焦耳計及電源）及對照組。"""
    t = LAB[L]
    x1, x2 = 1.6, 7.0
    b = PIC + _funnel(x1, L)
    if meter:
        b += r'\draw[line width=0.6pt] (%.3f,4.55) -- (%.3f,5.3) (%.3f,4.55) -- (%.3f,5.3);' % (x1 - 0.04, x1 - 0.3, x1 + 0.04, x1 + 0.3)
        b += r'\draw[line width=0.7pt,fill=white] (%.3f,5.3) rectangle (%.3f,6.0); \node at (%.3f,5.65) {%s};' % (x1 - 1.0, x1 + 1.0, x1, t['jm'])
        b += r'\draw[line width=0.6pt] (%.3f,5.5) -- (%.3f,5.5) (%.3f,5.8) -- (%.3f,5.8);' % (x1 + 1.0, x1 + 1.6, x1 + 1.0, x1 + 1.6)
        b += r'\draw[line width=0.7pt,fill=white] (%.3f,5.3) rectangle (%.3f,6.0); \node at (%.3f,5.65) {%s};' % (x1 + 1.6, x1 + 3.9, x1 + 2.75, t['ps'])
    if ctrl:
        b += _funnel(x2, L, wires='free')
    if labels:
        b += r'\draw[%s] (-0.9,3.45) node[left,inner sep=1pt] {%s} -- (%.3f,3.45);' % (AR, t['ice'], x1 - 0.55)
        b += r'\draw[%s] (-0.9,4.35) node[left,inner sep=1pt] {%s} -- (%.3f,4.35);' % (AR, t['heater'], x1 - 0.1)
        b += r'\draw[%s] (-0.9,2.55) node[left,inner sep=1pt] {%s} -- (%.3f,2.55);' % (AR, t['funnel'], x1 - 0.3)
        b += r'\draw[%s] (-0.9,1.0) node[left,inner sep=1pt] {%s} -- (%.3f,1.0);' % (AR, t['beaker'], x1 - 0.77)
        b += r'\draw[%s] (-0.9,0.2) node[left,inner sep=1pt] {%s} -- (%.3f,0.2);' % (AR, t['water'], x1 - 0.5)
    if names:
        b += r'\node[below,inner sep=3pt] at (%.3f,0) {%s};' % (x1, t['exp'])
        if ctrl:
            b += r'\node[below,inner sep=3pt] at (%.3f,0) {%s};' % (x2, t['ctrl'])
    return b + END


def fig_balance(L, reading=None, thermo=False, lid=False):
    """量度水的汽化比潛熱：燒杯內沸騰的水放在電子天平上，浸沒式加熱器接焦耳計及電源。"""
    t = LAB[L]
    b = PIC
    # 天平
    b += r'\draw[line width=0.8pt,fill=gray!8] (0,0) rectangle (3.8,0.65);'
    b += r'\draw[line width=0.5pt,fill=white] (1.0,0.14) rectangle (2.8,0.51);'
    if reading:
        b += r'\node[font=\footnotesize] at (1.9,0.325) {%s};' % reading
    b += r'\draw[line width=0.8pt] (0.3,0.65) rectangle (3.5,0.75);'
    # 燒杯
    x0, x1, y0, yw, yt = 0.55, 3.25, 0.75, 2.35, 3.05
    b += r'\fill[gray!15] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x0, y0, x1, yw)
    b += r'\draw[line width=0.8pt] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f);' % (x0, yt, x0, y0, x1, y0, x1, yt)
    b += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (x0, yw, x1, yw)
    for (bx, by, r) in ((1.55, 1.2, 0.06), (1.75, 1.6, 0.05), (1.5, 1.95, 0.07), (2.75, 1.4, 0.05), (2.9, 1.9, 0.06), (1.95, 1.05, 0.045)):
        b += r'\draw[line width=0.4pt] (%.2f,%.2f) circle (%.3f);' % (bx, by, r)
    # 蒸汽
    for sx in (1.3, 1.9, 2.7):
        b += r'\draw[gray,line width=0.5pt] (%.2f,2.45) .. controls (%.2f,2.6) and (%.2f,2.7) .. (%.2f,2.9);' % (sx, sx - 0.12, sx + 0.12, sx)
    hx = 2.35
    if lid:
        b += r'\draw[line width=0.6pt,fill=gray!40] (%.2f,%.2f) rectangle (%.2f,%.2f) (%.2f,%.2f) rectangle (%.2f,%.2f);' % (
            x0 - 0.1, yt, hx - 0.16, yt + 0.12, hx + 0.16, yt, x1 + 0.1, yt + 0.12)
        b += r'\draw[%s] (-0.6,3.6) node[left,inner sep=1pt] {%s} -- (%.2f,%.2f);' % (AR, t['lid'], x0 + 0.2, yt + 0.12)
    # 加熱器
    b += r'\draw[fill=gray!55,line width=0.6pt] (%.2f,0.95) rectangle (%.2f,3.55);' % (hx - 0.11, hx + 0.11)
    b += r'\draw[line width=0.6pt] (%.2f,3.55) .. controls (%.2f,3.95) .. (4.3,4.0) (%.2f,3.55) .. controls (%.2f,3.75) .. (4.3,3.75);' % (hx - 0.05, hx - 0.05, hx + 0.05, hx + 0.05)
    b += r'\draw[line width=0.7pt,fill=white] (4.3,3.55) rectangle (6.3,4.2); \node at (5.3,3.875) {%s};' % t['jm']
    b += r'\draw[line width=0.6pt] (6.3,3.75) -- (6.8,3.75) (6.3,4.0) -- (6.8,4.0);'
    b += r'\draw[line width=0.7pt,fill=white] (6.8,3.55) rectangle (9.1,4.2); \node at (7.95,3.875) {%s};' % t['ps']
    b += r'\draw[%s] (5.0,2.2) node[right,inner sep=1pt] {%s} -- (%.2f,2.2);' % (AR, t['heater'], hx + 0.12)
    b += r'\draw[%s] (5.0,1.2) node[right,inner sep=1pt] {%s} -- (3.27,1.2);' % (AR, t['boil'])
    b += r'\draw[%s] (5.0,0.35) node[right,inner sep=1pt] {%s} -- (3.82,0.35);' % (AR, t['bal'])
    if thermo:
        b += thermometer(1.0, 1.05, length=2.75, level=0.85)
        b += r'\draw[%s] (-0.6,3.4) node[left,inner sep=1pt] {%s} -- (0.92,3.4);' % (AR, t['th'])
    return b + END


def fig_cup(L):
    """混合法：發泡膠杯內的溫水、溫度計、攪拌器及冰塊。"""
    t = LAB[L]
    b = PIC
    b += r'\fill[gray!15] (0.28,0.15) -- (0.18,2.0) -- (2.82,2.0) -- (2.72,0.15) -- cycle;'
    b += r'\draw[line width=0.8pt,fill=gray!30,even odd rule] (0,0) -- (-0.15,2.8) -- (3.15,2.8) -- (3.0,0) -- cycle (0.28,0.15) -- (0.14,2.8) -- (2.86,2.8) -- (2.72,0.15) -- cycle;'
    b += r'\draw[gray] (0.18,2.0) -- (2.82,2.0);'
    for (x, y, a) in ((1.75, 1.75, 12), (2.25, 1.68, -8)):
        b += r'\draw[line width=0.5pt,fill=white,rotate around={%d:(%.2f,%.2f)}] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (a, x, y, x - 0.2, y - 0.2, x + 0.2, y + 0.2)
    b += thermometer(0.85, 0.5, length=3.1, level=0.45)
    # 攪拌器
    b += r'\draw[line width=0.7pt] (1.3,0.35) -- (1.3,3.4) (1.05,0.35) -- (1.55,0.35);'
    b += r'\draw[%s] (-0.5,3.4) node[left,inner sep=1pt] {%s} -- (0.77,3.4);' % (AR, t['th'])
    b += r'\draw[%s] (-0.5,1.0) node[left,inner sep=1pt] {%s} -- (0.05,1.0);' % (AR, t['cup'])
    b += r'\draw[%s] (3.6,3.25) node[right,inner sep=1pt] {%s} -- (1.32,3.25);' % (AR, t['stir'])
    b += r'\draw[%s] (3.6,2.3) node[right,inner sep=1pt] {%s} -- (2.42,1.82);' % (AR, t['icecube'])
    b += r'\draw[%s] (3.6,0.9) node[right,inner sep=1pt] {%s} -- (2.5,0.9);' % (AR, t['water'])
    return b + END


def graph(x0, x1, dx, y0, y1, dy, xl, yl, curves, c=0.4, xt=2, yt=2, lines=(), dots=(), xfmt='%g', yfmt='%g'):
    """方格線圖（方格為正方形，邊長 c cm）。curves：[(點列, 選項, 標籤, 標籤位置, anchor)]。"""
    nx, ny = round((x1 - x0) / dx), round((y1 - y0) / dy)
    W, H = nx * c, ny * c
    X = lambda v: (v - x0) / dx * c
    Y = lambda v: (v - y0) / dy * c
    b = PIC
    b += r'\draw[gray!45,line width=0.3pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (c, W, H)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.35, xl)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.35, yl)
    for i in range(0, nx + 1, xt):
        b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below,inner sep=2pt] {\footnotesize %s};' % (i * c, xfmt % (x0 + i * dx))
    for j in range(0, ny + 1, yt):
        b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left,inner sep=2pt] {\footnotesize %s};' % (j * c, yfmt % (y0 + j * dy))
    for pts, opt, lab, lp, anc in curves:
        b += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % (X(p), Y(q)) for p, q in pts))
        if lab:
            b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (anc, X(lp[0]), Y(lp[1]), lab)
    for xa, ya, xb, yb, opt in lines:
        b += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, X(xa), Y(ya), X(xb), Y(yb))
    for xv, yv, lab, anc in dots:
        b += r'\draw[line width=0.6pt] (%.3f,%.3f) +(-0.08,-0.08) -- +(0.08,0.08) +(-0.08,0.08) -- +(0.08,-0.08);' % (X(xv), Y(yv))
        if lab:
            b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (anc, X(xv), Y(yv), lab)
    return b + END


def table(rows, widths, rh=0.62):
    """rows：[[格1, 格2, ...], ...]，第一列為標題列。"""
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


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tfigs(rows_zh, rows_en, widths_zh, widths_en=None, **k):
    return {'fig_zh': table(rows_zh, widths_zh, **k), 'fig_en': table(rows_en, widths_en or widths_zh, **k)}


# ---------------- 題型 helper ----------------
CHECK = []
_SEQ = 'BDACCADBDBCAACBDBADCDCABCBDAADBC' * 5
_k = [0]


def _nl():
    c = _SEQ[_k[0]]
    _k[0] += 1
    return c


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    letter = letter or _nl()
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


def sts(cor, wrong):
    return st(cor), [st(w) for w in wrong]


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
#  exp：量度比潛熱的實驗 —— MC（33 題）
# =====================================================================
T = 'exp'
FUN_ZH = r'一名學生用圖示的裝置量度冰的熔解比潛熱。兩個漏斗各放入同樣多的碎冰，並各插入一個相同的加熱器，但只有實驗組的加熱器接駁焦耳計及電源。'
FUN_EN = r'A student uses the set-up shown to measure the specific latent heat of fusion of ice. Two funnels contain equal amounts of crushed ice, and an identical heater is inserted into each, but only the heater of the experimental set is connected to a joulemeter and a power supply.'

# E1 易：焦耳計量度甚麼
Q.append(mc(1,
    FUN_ZH + r'焦耳計量度的是甚麼？',
    FUN_EN + r' What does the joulemeter measure?',
    ('加熱器所消耗的電能', 'the electrical energy consumed by the heater'),
    [('冰從周圍空氣吸收的能量', 'the energy absorbed by the ice from the surrounding air'),
     ('加熱器的功率', 'the power of the heater'),
     ('冰的熔解比潛熱', 'the specific latent heat of fusion of ice')],
    r'焦耳計直接顯示供給加熱器的電能（單位 J）。它不能量度冰從周圍吸收的能量（這部分要靠對照組扣除）；功率要用能量除以時間才得到；熔解比潛熱要再除以熔化的冰的質量才得到。',
    r'A joulemeter directly shows the electrical energy (in J) supplied to the heater. It cannot measure the energy absorbed from the surroundings (the control set is used to correct for that). The power is found only by dividing the energy by the time, and the specific latent heat only by dividing by the mass of ice melted.',
    **figs(fig_funnels)))

# E2 易：為何加熱器要埋在碎冰中
Q.append(mc(1,
    r'在量度冰的熔解比潛熱的實驗中，為甚麼加熱器的發熱部分要完全被碎冰包圍？',
    r'In an experiment to measure the specific latent heat of fusion of ice, why should the heating part of the heater be completely surrounded by crushed ice?',
    ('使加熱器放出的能量盡量全部用來熔化冰', 'so that as much as possible of the energy from the heater is used to melt the ice'),
    [('使冰的溫度升至 0 °C 以上', 'so that the temperature of the ice rises above 0 °C'),
     ('使焦耳計的讀數較大', 'so that the joulemeter reading is larger'),
     ('使對照組熔化的冰較少', 'so that less ice melts in the control set')],
    r'若加熱器露出冰面，部分能量會散失到空氣中，沒有用來熔化冰，求得的 $l_f$ 便會偏大。冰在熔化時溫度保持 0 °C，不會升至 0 °C 以上；焦耳計讀數只取決於供給的電能；實驗組的安排不影響對照組。',
    r'If part of the heater is exposed, some energy is lost to the air instead of melting ice, and the value of $l_f$ obtained will be too large. Melting ice stays at 0 °C; the joulemeter reading depends only on the electrical energy supplied; the arrangement of the experimental set does not affect the control set.'))

# E3 中：等水穩定滴下才開始
Q.append(mc(2,
    r'在量度冰的熔解比潛熱的實驗中，學生先開動加熱器，待兩個漏斗都有水穩定地滴下，才放好燒杯並記錄焦耳計的讀數。這樣做的主要原因是甚麼？',
    r'In an experiment to measure the specific latent heat of fusion of ice, a student first switches on the heater and waits until water drips steadily from both funnels before putting the beakers in place and recording the joulemeter reading. What is the main reason for doing this?',
    ('確保冰已處於熔點 0 °C，之後供給的能量全部用來熔化冰', 'to make sure the ice is already at its melting point of 0 °C, so that the energy supplied afterwards is all used to melt ice'),
    [('讓加熱器的功率慢慢增加至最大', 'to let the power of the heater build up to its maximum'),
     ('減少對照組從周圍吸收的能量', 'to reduce the energy absorbed by the control set from the surroundings'),
     ('讓碎冰之間的空隙充滿水，增加熔化速率', 'to let the gaps between the pieces of ice fill with water and so increase the rate of melting')],
    r'從冰格取出的冰可能低於 0 °C。若立即開始記錄，部分能量會用來把冰加熱至 0 °C，而沒有熔化冰。待水穩定滴下，表示冰已在 0 °C 熔化。加熱器的功率一開動便穩定；等待不會減少對照組吸收的能量。',
    r'Ice from a freezer may be below 0 °C. If recording starts at once, some energy is used to warm the ice to 0 °C rather than to melt it. A steady drip shows that the ice is already melting at 0 °C. The heater power is steady as soon as it is switched on, and waiting does not reduce the energy absorbed by the control set.'))

# E4 易：以甚麼量度熔水的質量
Q.append(mc(1,
    r'在量度冰的熔解比潛熱的實驗中，以下哪一項儀器用來求出收集到的熔水的質量？',
    r'In an experiment to measure the specific latent heat of fusion of ice, which instrument is used to find the mass of melted water collected?',
    ('電子天平', 'an electronic balance'),
    [('焦耳計', 'a joulemeter'), ('溫度計', 'a thermometer'), ('秒錶', 'a stop-watch')],
    r'把燒杯連熔水放在電子天平上，減去空燒杯的質量便得熔水的質量。焦耳計量度能量；溫度計量度溫度；秒錶量度時間。',
    r'The beaker with the melted water is weighed on an electronic balance and the mass of the empty beaker is subtracted. A joulemeter measures energy, a thermometer measures temperature and a stop-watch measures time.'))

# E5 易：焦耳計讀數計算 l_f
E5a, E5b, m5a, m5b = 3250, 21650, 0.0640, 0.0090
E5 = E5b - E5a
l5 = E5 / (m5a - m5b)
Q.append(mc(1,
    r'在量度冰的熔解比潛熱的實驗中，焦耳計的讀數由 3250 J 增至 21 650 J。期間實驗組收集到 0.0640 kg 的水，對照組收集到 0.0090 kg 的水。求得冰的熔解比潛熱是多少？',
    r'In an experiment to measure the specific latent heat of fusion of ice, the joulemeter reading increases from 3250 J to 21 650 J. During this time, 0.0640 kg of water is collected from the experimental set and 0.0090 kg from the control set. What is the specific latent heat of fusion of ice obtained?',
    Jk(l5), [Jk(E5 / m5a), Jk(E5b / (m5a - m5b)), Jk(E5 / (m5a + m5b))],
    r'$E=21\,650-3250=%d$ J，$m=0.0640-0.0090=0.0550$ kg，$l_f=\dfrac{E}{m}=\dfrac{%d}{0.0550}=%s$ J kg$^{-1}$。$%s$：沒有扣除對照組的熔水；$%s$：誤用焦耳計的最終讀數作能量；$%s$：把兩組的質量相加。' % (
        E5, E5, sci(l5), sci(E5 / m5a), sci(E5b / (m5a - m5b)), sci(E5 / (m5a + m5b))),
    r'$E=21\,650-3250=%d$ J, $m=0.0640-0.0090=0.0550$ kg, $l_f=\dfrac{E}{m}=\dfrac{%d}{0.0550}=%s$ J kg$^{-1}$. $%s$: the control mass not subtracted; $%s$: the final joulemeter reading used as the energy; $%s$: the two masses added.' % (
        E5, E5, sci(l5), sci(E5 / m5a), sci(E5b / (m5a - m5b)), sci(E5 / (m5a + m5b)))))

# E6 中：功率 + 分鐘
P6, t6, m6a, m6b = 48, 6.0, 0.0620, 0.0105
l6 = P6 * t6 * 60 / (m6a - m6b)
Q.append(mc(2,
    r'在量度冰的熔解比潛熱的實驗中，實驗組的加熱器功率為 48 W，開動 6.0 min。期間實驗組收集到 62.0 g 的水，對照組收集到 10.5 g 的水。求得冰的熔解比潛熱是多少？',
    r'In an experiment to measure the specific latent heat of fusion of ice, the heater in the experimental set has a power of 48 W and is switched on for 6.0 min. During this time, 62.0 g of water is collected from the experimental set and 10.5 g from the control set. What is the specific latent heat of fusion of ice obtained?',
    Jk(l6), [Jk(P6 * t6 / (m6a - m6b)), Jk(P6 * t6 * 60 / m6a), Jk(P6 * t6 * 60 / (m6a - m6b) / 1000)],
    r'$E=Pt=48\times6.0\times60=%d$ J，$m=62.0-10.5=51.5$ g $=0.0515$ kg，$l_f=\dfrac{%d}{0.0515}=%s$ J kg$^{-1}$。$%s$：時間沒有換算成秒；$%s$：沒有扣除對照組；$%s$：質量用了 g 而沒有換算成 kg。' % (
        P6 * t6 * 60, P6 * t6 * 60, sci(l6), sci(P6 * t6 / (m6a - m6b)), sci(P6 * t6 * 60 / m6a), sci(l6 / 1000)),
    r'$E=Pt=48\times6.0\times60=%d$ J, $m=62.0-10.5=51.5$ g $=0.0515$ kg, $l_f=\dfrac{%d}{0.0515}=%s$ J kg$^{-1}$. $%s$: time not converted to seconds; $%s$: control mass not subtracted; $%s$: mass used in g instead of kg.' % (
        P6 * t6 * 60, P6 * t6 * 60, sci(l6), sci(P6 * t6 / (m6a - m6b)), sci(P6 * t6 * 60 / m6a), sci(l6 / 1000))))

# E7 中：由 l_f 預測實驗組的熔水質量（逆向）
P7, t7, m7b = 60, 300, 0.0080
m7a = P7 * t7 / LF + m7b
Q.append(mc(2,
    r'在量度冰的熔解比潛熱的實驗中，實驗組的加熱器功率為 60 W，開動 5.0 min，對照組收集到 8.0 g 的水。假設加熱器的能量全部用來熔化冰，實驗組應收集到多少水？' + GIVEN_F_ZH,
    r'In an experiment to measure the specific latent heat of fusion of ice, the heater in the experimental set has a power of 60 W and is switched on for 5.0 min. The control set collects 8.0 g of water. Assuming all the energy from the heater is used to melt ice, how much water should be collected from the experimental set? ' + GIVEN_F_EN,
    '%s g' % sf(m7a * 1000), ['%s g' % sf(P7 * t7 / LF * 1000), '%s g' % sf((P7 * t7 / LF - m7b) * 1000), '%s g' % sf((P7 * 5 / LF) * 1000 + 8, 3)],
    r'加熱器熔化的冰 $=\dfrac{Pt}{l_f}=\dfrac{60\times300}{3.34\times10^{5}}=%s$ kg $=%s$ g；周圍的能量另外熔化 8.0 g（與對照組相同），所以實驗組收集到 $%s+8.0=%s$ g。$%s$ g：忘記加上周圍熔化的冰；$%s$ g：誤把 8.0 g 減去；$%s$ g：時間沒有換算成秒。' % (
        sf(P7 * t7 / LF), sf(P7 * t7 / LF * 1000), sf(P7 * t7 / LF * 1000), sf(m7a * 1000), sf(P7 * t7 / LF * 1000), sf((P7 * t7 / LF - m7b) * 1000), sf((P7 * 5 / LF) * 1000 + 8, 3)),
    r'Ice melted by the heater $=\dfrac{Pt}{l_f}=\dfrac{60\times300}{3.34\times10^{5}}=%s$ kg $=%s$ g. The surroundings melt another 8.0 g (same as the control set), so the experimental set collects $%s+8.0=%s$ g. $%s$ g: ice melted by the surroundings not added; $%s$ g: 8.0 g subtracted wrongly; $%s$ g: time not converted to seconds.' % (
        sf(P7 * t7 / LF), sf(P7 * t7 / LF * 1000), sf(P7 * t7 / LF * 1000), sf(m7a * 1000), sf(P7 * t7 / LF * 1000), sf((P7 * t7 / LF - m7b) * 1000), sf((P7 * 5 / LF) * 1000 + 8, 3))))

# E8 中：對照組熔水代表甚麼
Q.append(mc(2,
    r'在量度冰的熔解比潛熱的實驗中，對照組收集到的熔水質量代表甚麼？',
    r'In an experiment to measure the specific latent heat of fusion of ice, what does the mass of melted water collected from the control set represent?',
    ('實驗組中因吸收周圍的能量而熔化的冰的質量', 'the mass of ice in the experimental set that melts because of energy absorbed from the surroundings'),
    [('實驗組中加熱器熔化的冰的質量', 'the mass of ice in the experimental set melted by the heater'),
     ('實驗組中加熱器散失到周圍的能量', 'the energy lost from the heater of the experimental set to the surroundings'),
     ('實驗組中殘留在碎冰之間的水的質量', 'the mass of water left between the pieces of ice in the experimental set')],
    r'兩組裝置相同並放在相同環境，對照組沒有加熱器供能，其熔水全部來自周圍的能量。因此它代表實驗組中由周圍能量熔化的冰，可從實驗組的熔水中扣除。它不能反映加熱器散失到周圍的能量，也不代表殘留的水。',
    r'The two sets are identical and in the same surroundings, and the control heater supplies no energy, so all its melted water comes from energy absorbed from the surroundings. It therefore represents the ice in the experimental set melted by the surroundings, which can be subtracted. It does not account for energy lost from the heater, nor for water left in the ice.'))

# E9 中：對照組的敍述（判斷題）
c9, w9 = sts('12', ['1', '123', '23'])
Q.append(mc(2,
    r'關於量度冰的熔解比潛熱實驗中的對照組，以下哪些敍述是正確的？\\(1) 對照組的加熱器與實驗組的相同，但沒有接駁電源。\\(2) 對照組可修正冰從周圍吸收能量而熔化所引致的誤差。\\(3) 對照組可修正加熱器散失能量到周圍空氣所引致的誤差。',
    r'Which of the following statements about the control set in an experiment to measure the specific latent heat of fusion of ice is/are correct?\\(1) The heater in the control set is identical to that in the experimental set but is not connected to the power supply.\\(2) The control set corrects for the error due to ice melting by absorbing energy from the surroundings.\\(3) The control set corrects for the error due to energy lost from the heater to the surrounding air.',
    c9, w9,
    r'(1) 正確：放入相同但不接電的加熱器，令兩組的冰量和接觸情況相同。(2) 正確：對照組的熔水可扣除周圍能量熔化的冰。(3) 錯誤：對照組的加熱器沒有開動，不會散失能量，所以不能修正這項誤差。',
    r'(1) Correct: an identical but unconnected heater keeps the amount of ice and contact conditions the same. (2) Correct: the control water allows the ice melted by the surroundings to be subtracted. (3) Incorrect: the control heater is off and loses no energy, so this error cannot be corrected.'))

# E10 中：加熱器散失能量對結果的影響
Q.append(mc(2,
    r'在量度冰的熔解比潛熱的實驗中，加熱器頂部露出冰面，部分能量散失到空氣中。求得的 $l_f$ 與真實值比較會怎樣？為甚麼？',
    r'In an experiment to measure the specific latent heat of fusion of ice, the top of the heater is exposed above the ice and some energy is lost to the air. How does the value of $l_f$ obtained compare with the true value, and why?',
    ('偏大，因為熔化的冰較預期少，但計算時仍用了焦耳計的全部讀數', 'Too large, because less ice melts than expected but the full joulemeter reading is still used in the calculation'),
    [('偏小，因為熔化的冰較預期少', 'Too small, because less ice melts than expected'),
     ('偏大，因為對照組熔化的冰較多', 'Too large, because more ice melts in the control set'),
     ('不受影響，因為對照組可修正這項誤差', 'Unaffected, because the control set corrects for this error')],
    r'$l_f=\dfrac{E}{m_1-m_2}$。散失的能量沒有熔化冰，$m_1$ 偏小但 $E$ 仍是焦耳計的全部讀數，所以 $l_f$ 偏大。對照組的加熱器沒有開動，不受影響，也不能修正這項誤差。',
    r'$l_f=\dfrac{E}{m_1-m_2}$. The energy lost does not melt ice, so $m_1$ is too small while $E$ is still the full joulemeter reading, so $l_f$ is too large. The control heater is off, so the control set is unaffected and cannot correct this error.'))

# E11 中：熔水殘留在漏斗
Q.append(mc(2,
    r'在量度冰的熔解比潛熱的實驗中，記錄結束時實驗組漏斗內的碎冰之間仍殘留一些熔水，沒有滴進燒杯。這會令求得的 $l_f$',
    r'In an experiment to measure the specific latent heat of fusion of ice, at the end of the recording some melted water is still trapped between the pieces of ice in the experimental funnel and has not dripped into the beaker. This makes the value of $l_f$ obtained',
    ('偏大。', 'too large.'),
    [('偏小。', 'too small.'), ('不受影響。', 'unaffected.'), ('先偏大後偏小。', 'first too large and then too small.')],
    r'殘留的水沒有計入 $m_1$，所以 $m_1-m_2$ 偏小，$l_f=\dfrac{E}{m_1-m_2}$ 偏大。',
    r'The trapped water is not included in $m_1$, so $m_1-m_2$ is too small and $l_f=\dfrac{E}{m_1-m_2}$ is too large.'))

# E12 難：對照組冰較少
Q.append(mc(3,
    r'在量度冰的熔解比潛熱的實驗中，學生在對照組漏斗內放的碎冰比實驗組少得多，冰與漏斗和空氣的接觸面積因而較小。其他安排正確。求得的 $l_f$ 會怎樣？',
    r'In an experiment to measure the specific latent heat of fusion of ice, a student puts much less crushed ice into the control funnel than into the experimental funnel, so the ice there has a smaller area in contact with the funnel and the air. Everything else is done correctly. How is the value of $l_f$ obtained affected?',
    ('偏小，因為 $m_2$ 低估了實驗組中由周圍能量熔化的冰', 'Too small, because $m_2$ underestimates the ice in the experimental set melted by the surroundings'),
    [('偏大，因為 $m_2$ 偏小', 'Too large, because $m_2$ is too small'),
     ('偏大，因為加熱器散失較多能量', 'Too large, because the heater loses more energy'),
     ('不受影響，因為兩組的加熱器相同', 'Unaffected, because the two heaters are identical')],
    r'對照組冰較少，從周圍吸收的能量較少，$m_2$ 比實驗組中真正由周圍熔化的冰少。於是 $m_1-m_2$ 偏大，$l_f=\dfrac{E}{m_1-m_2}$ 偏小。誤以為「$m_2$ 小所以結果大」是常見錯誤：$m_2$ 在分母中被減去。',
    r'With less ice, the control set absorbs less energy from the surroundings, so $m_2$ is smaller than the ice actually melted by the surroundings in the experimental set. Then $m_1-m_2$ is too large and $l_f=\dfrac{E}{m_1-m_2}$ is too small. Thinking “$m_2$ is small so the result is large” is a common mistake: $m_2$ is subtracted in the denominator.'))

# E13 中：冰低於 0 °C
Q.append(mc(2,
    r'一名學生把剛從冰格取出、溫度約為 $-10$ °C 的碎冰放入漏斗，立即開動加熱器並開始記錄。求得的冰的熔解比潛熱會怎樣？',
    r'A student puts crushed ice taken straight from a freezer at about $-10$ °C into the funnels, and immediately switches on the heater and starts recording. How is the value of the specific latent heat of fusion of ice obtained affected?',
    ('偏大，因為部分能量用來把冰加熱至 0 °C', 'Too large, because some energy is used to warm the ice to 0 °C'),
    [('偏小，因為冰較冷，熔化得較快', 'Too small, because colder ice melts faster'),
     ('偏小，因為對照組收集到較多水', 'Too small, because more water is collected from the control set'),
     ('不受影響，因為兩組的冰溫度相同', 'Unaffected, because the ice in both sets is at the same temperature')],
    r'記錄期間，部分電能用來把冰由 $-10$ °C 升至 0 °C，沒有熔化冰，所以 $m_1$ 偏小，$l_f=\dfrac{E}{m_1-m_2}$ 偏大。對照組也要先升溫，收集到的水較少而不是較多。',
    r'During the recording, part of the electrical energy warms the ice from $-10$ °C to 0 °C and does not melt it, so $m_1$ is too small and $l_f=\dfrac{E}{m_1-m_2}$ is too large. The control ice also has to warm up first, so it collects less water, not more.'))


# 線圖：熔水質量–時間（E14、E15 共用）
def g_melt(L):
    return graph(0, 400, 40, 0, 80, 10, r'$t$ / s', r'$m$ / g',
                 [([(0, 0), (400, 70)], 'thick', 'X', (400, 70), 'right'),
                  ([(0, 0), (400, 10)], 'thick', 'Y', (400, 10), 'right')], c=0.5, xt=2, yt=2)


P14 = 50
l14 = P14 * 400 / ((70 - 10) / 1000)
Q.append(mc(2,
    r'在量度冰的熔解比潛熱的實驗中，線圖顯示實驗組（X）及對照組（Y）收集到的熔水質量 $m$ 隨時間 $t$ 的變化。實驗組加熱器的功率是 50 W。求得冰的熔解比潛熱是多少？',
    r'In an experiment to measure the specific latent heat of fusion of ice, the graph shows how the mass $m$ of melted water collected from the experimental set (X) and the control set (Y) varies with time $t$. The power of the heater in the experimental set is 50 W. What is the specific latent heat of fusion of ice obtained?',
    Jk(l14), [Jk(P14 * 400 / 0.070), Jk(P14 * 400 / 0.080), Jk(P14 * 400 / 60)],
    r'400 s 內：$E=50\times400=20\,000$ J，$m=70-10=60$ g $=0.060$ kg，$l_f=\dfrac{20\,000}{0.060}=%s$ J kg$^{-1}$。$%s$：沒有扣除 Y；$%s$：把 X 與 Y 相加；$%s$：質量沒有換算成 kg。' % (
        sci(l14), sci(P14 * 400 / 0.070), sci(P14 * 400 / 0.080), sci(P14 * 400 / 60)),
    r'In 400 s: $E=50\times400=20\,000$ J, $m=70-10=60$ g $=0.060$ kg, $l_f=\dfrac{20\,000}{0.060}=%s$ J kg$^{-1}$. $%s$: Y not subtracted; $%s$: X and Y added; $%s$: mass not converted to kg.' % (
        sci(l14), sci(P14 * 400 / 0.070), sci(P14 * 400 / 0.080), sci(P14 * 400 / 60)),
    **figs(g_melt)))

# E15 難：功率加倍後 400 s 內實驗組收集到的水
m15 = 2 * (70 - 10) + 10
Q.append(mc(3,
    r'在量度冰的熔解比潛熱的實驗中，線圖顯示實驗組（X）及對照組（Y）收集到的熔水質量 $m$ 隨時間 $t$ 的變化，實驗組加熱器的功率是 50 W。若把實驗組加熱器的功率改為 100 W，其他條件不變，在 400 s 內實驗組會收集到多少水？',
    r'In an experiment to measure the specific latent heat of fusion of ice, the graph shows how the mass $m$ of melted water collected from the experimental set (X) and the control set (Y) varies with time $t$. The power of the heater in the experimental set is 50 W. If the power of this heater is changed to 100 W with everything else unchanged, how much water will be collected from the experimental set in 400 s?',
    '%d g' % m15, ['140 g', '120 g', '70 g'],
    r'50 W 的加熱器在 400 s 內熔化 $70-10=60$ g；100 W 便熔化 120 g。周圍熔化的冰仍是 10 g，所以共 $120+10=130$ g。140 g：誤把周圍熔化的 10 g 也加倍；120 g：漏了周圍熔化的冰；70 g：以為功率不影響熔化速率。',
    r'The 50 W heater melts $70-10=60$ g in 400 s, so 100 W melts 120 g. The surroundings still melt 10 g, giving $120+10=130$ g. 140 g: the 10 g from the surroundings doubled wrongly; 120 g: ice melted by the surroundings left out; 70 g: power assumed not to affect the rate of melting.',
    **figs(g_melt)))

# E16 易：汽化實驗為何先待水沸騰
Q.append(mc(1,
    r'學生把一杯水放在電子天平上，用浸沒式加熱器加熱，以量度水的汽化比潛熱。為甚麼要待水沸騰一段時間後才開始記錄天平及焦耳計的讀數？',
    r'A student places a beaker of water on an electronic balance and heats it with an immersion heater to measure the specific latent heat of vaporization of water. Why should the student wait until the water has been boiling for a while before recording the balance and joulemeter readings?',
    ('使之後供給的能量全部用來使水汽化，而不是使水升溫', 'so that the energy supplied afterwards is all used to vaporize water rather than to raise its temperature'),
    [('使天平的讀數較大', 'so that the balance reading is larger'),
     ('使加熱器的功率增加', 'so that the power of the heater increases'),
     ('使水的沸點升高', 'so that the boiling point of the water rises')],
    r'水未沸騰前，能量主要用來把水加熱至 100 °C，水的質量幾乎不變。待水穩定地沸騰，溫度保持不變，供給的能量才全部用作汽化的潛熱。',
    r'Before boiling, the energy mainly heats the water to 100 °C and the mass hardly changes. Once the water is boiling steadily, its temperature is constant and the energy supplied all goes into latent heat of vaporization.'))

# E17 中：天平讀數及焦耳計求 l_v
E17, ma17, mb17 = 45200, 0.524, 0.504
l17 = E17 / (ma17 - mb17)
Q.append(mc(2,
    r'在量度水的汽化比潛熱的實驗中（裝置如圖），水沸騰後開始記錄。焦耳計的讀數由 0 增至 45 200 J，期間天平讀數由 0.524 kg 減至 0.504 kg。求得水的汽化比潛熱是多少？',
    r'In an experiment to measure the specific latent heat of vaporization of water (set-up as shown), recording starts after the water boils. The joulemeter reading increases from 0 to 45 200 J, while the balance reading decreases from 0.524 kg to 0.504 kg. What is the specific latent heat of vaporization of water obtained?',
    Jk(l17), [Jk(E17 / mb17), Jk(E17 / 20), Jk(E17 / (ma17 + mb17))],
    r'汽化的水 $=0.524-0.504=0.020$ kg，$l_v=\dfrac{45\,200}{0.020}=%s$ J kg$^{-1}$。$%s$：誤用剩餘水的質量；$%s$：質量用了 20 g 而沒有換算成 kg；$%s$：把兩個讀數相加。' % (
        sci(l17), sci(E17 / mb17), sci(E17 / 20), sci(E17 / (ma17 + mb17))),
    r'Mass vaporized $=0.524-0.504=0.020$ kg, $l_v=\dfrac{45\,200}{0.020}=%s$ J kg$^{-1}$. $%s$: the mass of water left used; $%s$: mass used as 20 g, not converted to kg; $%s$: the two readings added.' % (
        sci(l17), sci(E17 / mb17), sci(E17 / 20), sci(E17 / (ma17 + mb17))),
    **figs(fig_balance, reading='0.524 kg')))

# E18 中：由加熱器功率求 l_v
P18, t18, dm18 = 50.4, 10.0, 13.0
l18 = P18 * t18 * 60 / (dm18 / 1000)
Q.append(mc(2,
    r'一個功率為 50.4 W 的浸沒式加熱器放在沸騰中的水內。加熱 10.0 min 後，有 13.0 g 的水汽化。求得水的汽化比潛熱是多少？',
    r'An immersion heater of power 50.4 W is placed in boiling water. After 10.0 min of heating, 13.0 g of water has vaporized. What is the specific latent heat of vaporization of water obtained?',
    Jk(l18), [Jk(P18 * t18 / 0.013), Jk(P18 * 600 / 13), Jk(P18 * 600 / 0.13)],
    r'$E=Pt=50.4\times600=%s$ J，$l_v=\dfrac{%s}{0.0130}=%s$ J kg$^{-1}$。$%s$：時間沒有換算成秒；$%s$：質量沒有由 g 換算成 kg；$%s$：13.0 g 錯誤換算成 0.13 kg。' % (
        sf(P18 * 600, 5), sf(P18 * 600, 5), sci(l18), sci(P18 * t18 / 0.013), sci(P18 * 600 / 13), sci(P18 * 600 / 0.13)),
    r'$E=Pt=50.4\times600=%s$ J, $l_v=\dfrac{%s}{0.0130}=%s$ J kg$^{-1}$. $%s$: time not converted to seconds; $%s$: mass not converted from g to kg; $%s$: 13.0 g wrongly converted to 0.13 kg.' % (
        sf(P18 * 600, 5), sf(P18 * 600, 5), sci(l18), sci(P18 * t18 / 0.013), sci(P18 * 600 / 13), sci(P18 * 600 / 0.13))))

# E19 中：l_v 結果通常偏大的原因
Q.append(mc(2,
    r'學生用浸沒式加熱器及電子天平量度水的汽化比潛熱，求得的數值比標準值大。以下哪一項最能解釋這結果？',
    r'A student measures the specific latent heat of vaporization of water using an immersion heater and an electronic balance. The value obtained is larger than the standard value. Which of the following best explains this?',
    ('部分能量從燒杯散失到周圍，沒有用來使水汽化。', 'Some energy is lost from the beaker to the surroundings and is not used to vaporize water.'),
    [('部分水汽在燒杯上方凝結成水點並飄走。', 'Some steam condenses into droplets above the beaker and drifts away.'),
     ('沸騰時有水花濺出燒杯。', 'Some water splashes out of the beaker while boiling.'),
     ('水在開始記錄前已沸騰了一段時間。', 'The water had already been boiling for a while before recording started.')],
    r'$l_v=\dfrac{E}{\Delta m}$。能量散失令汽化的水較少，$\Delta m$ 偏小，$l_v$ 偏大。水汽飄走本來就是汽化的質量，不影響結果；水花濺出令 $\Delta m$ 偏大，結果偏小；先沸騰再記錄是正確做法。',
    r'$l_v=\dfrac{E}{\Delta m}$. Energy lost means less water is vaporized, so $\Delta m$ is too small and $l_v$ too large. Steam drifting away is just vaporized water and does not affect the result; splashing makes $\Delta m$ too large and the result too small; waiting for boiling before recording is the correct procedure.'))

# E20 難：令 l_v 偏小的因素
Q.append(mc(3,
    r'在量度水的汽化比潛熱的實驗中，以下哪一項會令求得的數值比標準值小？',
    r'In an experiment to measure the specific latent heat of vaporization of water, which of the following would make the value obtained smaller than the standard value?',
    ('水劇烈沸騰時有小水點濺出燒杯。', 'Small drops of water splash out of the beaker during vigorous boiling.'),
    [('燒杯沒有用絕熱物料包裹。', 'The beaker is not wrapped with insulating material.'),
     ('加熱器的頂部露出水面。', 'The top of the heater is exposed above the water.'),
     ('開始記錄時水尚未沸騰。', 'The water is not yet boiling when recording starts.')],
    r'水花濺出令天平讀數的減少比真正汽化的水多，$\Delta m$ 偏大，$l_v=\dfrac{E}{\Delta m}$ 偏小。其餘三項都令部分能量沒有用來汽化水（散失到周圍或用來升溫），$\Delta m$ 偏小，結果偏大。',
    r'Splashing makes the fall in the balance reading larger than the mass actually vaporized, so $\Delta m$ is too large and $l_v=\dfrac{E}{\Delta m}$ too small. The other three all mean some energy is not used to vaporize water (lost or used for heating), so $\Delta m$ is too small and the result too large.'))

# E21 易：包裹燒杯
Q.append(mc(1,
    r'在量度水的汽化比潛熱的實驗中，學生用棉花包裹燒杯。這樣做的目的是',
    r'In an experiment to measure the specific latent heat of vaporization of water, a student wraps the beaker with cotton wool. The purpose is to',
    ('減少能量散失到周圍。', 'reduce the energy lost to the surroundings.'),
    [('令水更快到達沸點以上。', 'make the water reach a temperature above its boiling point sooner.'),
     ('增加加熱器的功率。', 'increase the power of the heater.'),
     ('防止水汽離開燒杯。', 'prevent steam from leaving the beaker.')],
    r'棉花是不良導體，可減少經燒杯壁散失的能量，使更多能量用來汽化水。水在沸點時溫度不會再升；包裹不影響加熱器功率；水汽必須離開，天平讀數才會減少。',
    r'Cotton wool is a poor conductor, so less energy is lost through the beaker walls and more is used to vaporize water. Boiling water does not rise above its boiling point; wrapping does not change the heater power; steam must leave for the balance reading to fall.'))

# E22 難：雙功率法
P22a, P22b, t22 = 60, 40, 600
h22 = 2.0
m22a = (P22a - h22) * t22 / LV
m22b = (P22b - h22) * t22 / LV
m22a_r, m22b_r = round(m22a * 1000, 1), round(m22b * 1000, 1)
l22 = (P22a - P22b) * t22 / ((m22a_r - m22b_r) / 1000)
w22a = (P22a + P22b) * t22 / ((m22a_r - m22b_r) / 1000)
w22b = (P22a - P22b) * t22 / ((m22a_r + m22b_r) / 1000)
w22c = (P22a - P22b) * 10.0 / ((m22a_r - m22b_r) / 1000)
Q.append(mc(3,
    r'為了消除能量散失的影響，學生用兩個不同功率的加熱器各自加熱一杯沸騰中的水 10.0 min，兩杯水的裝置及環境完全相同。60 W 的加熱器使 %.1f g 的水汽化，40 W 的加熱器使 %.1f g 的水汽化。假設兩杯水散失能量的速率相同，求得水的汽化比潛熱是多少？' % (m22a_r, m22b_r),
    r'To eliminate the effect of energy loss, a student uses two heaters of different powers to heat two beakers of boiling water for 10.0 min each. The two set-ups and surroundings are identical. The 60 W heater vaporizes %.1f g of water and the 40 W heater vaporizes %.1f g. Assuming energy is lost at the same rate from both beakers, what is the specific latent heat of vaporization of water obtained?' % (m22a_r, m22b_r),
    Jk(l22), [Jk(w22a), Jk(w22b), Jk(w22c)],
    r'設散失能量的速率為 $h$。$(60-h)t=m_1l_v$，$(40-h)t=m_2l_v$，相減得 $(60-40)t=(m_1-m_2)l_v$，$l_v=\dfrac{20\times600}{(%.1f-%.1f)\times10^{-3}}=%s$ J kg$^{-1}$。$%s$：把兩個功率相加（$100\times600$）而不是相減；$%s$：把兩個質量相加而不是相減；$%s$：時間用了 10.0 min 而沒有換算成秒。' % (m22a_r, m22b_r, sci(l22), sci(w22a), sci(w22b), sci(w22c)),
    r'Let the rate of energy loss be $h$. $(60-h)t=m_1l_v$ and $(40-h)t=m_2l_v$. Subtracting, $(60-40)t=(m_1-m_2)l_v$, so $l_v=\dfrac{20\times600}{(%.1f-%.1f)\times10^{-3}}=%s$ J kg$^{-1}$. $%s$: the two powers added ($100\times600$) instead of subtracted; $%s$: the two masses added instead of subtracted; $%s$: time used as 10.0 min, not converted to seconds.' % (m22a_r, m22b_r, sci(l22), sci(w22a), sci(w22b), sci(w22c))))

# E23 易：正確的算式
Q.append(mc(1,
    r'在量度水的汽化比潛熱的實驗中，焦耳計記錄到 40 700 J，期間天平讀數減少了 18 g。以下哪一條算式可求得水的汽化比潛熱（單位：J kg$^{-1}$）？',
    r'In an experiment to measure the specific latent heat of vaporization of water, the joulemeter records 40 700 J while the balance reading decreases by 18 g. Which expression gives the specific latent heat of vaporization of water (in J kg$^{-1}$)?',
    r'$\dfrac{40\,700}{0.018}$', [r'$\dfrac{40\,700}{18}$', r'$40\,700\times0.018$', r'$\dfrac{0.018}{40\,700}$'],
    r'$l_v=\dfrac{E}{m}$，$m$ 要用 kg：18 g $=0.018$ kg。$\dfrac{40\,700}{18}$ 沒有換算單位；另外兩個選項把公式倒轉或相乘。',
    r'$l_v=\dfrac{E}{m}$ with $m$ in kg: 18 g $=0.018$ kg. $\dfrac{40\,700}{18}$ does not convert units; the other two options invert or multiply wrongly.'))

# E24 難：混合法求 l_f
mw24, T24i, T24f, mi24 = 0.200, 30.0, 18.0, 0.0246
Qw24 = mw24 * CW * (T24i - T24f)
l24 = (Qw24 - mi24 * CW * (T24f - 0)) / mi24
Q.append(mc(3,
    r'學生把 0.0246 kg、0 °C 的已抹乾冰塊放入發泡膠杯內 0.200 kg、30.0 °C 的水中（如圖）。冰全部熔化後，末溫為 18.0 °C。假設沒有能量與周圍交換，杯吸收的能量可忽略。求得冰的熔解比潛熱是多少？' + GIVEN_C_ZH,
    r'A student puts 0.0246 kg of dried ice at 0 °C into 0.200 kg of water at 30.0 °C in a polystyrene cup (as shown). After all the ice has melted, the final temperature is 18.0 °C. Assume no energy is exchanged with the surroundings and the energy absorbed by the cup is negligible. What is the specific latent heat of fusion of ice obtained? ' + GIVEN_C_EN,
    Jk(l24), [Jk(Qw24 / mi24), Jk((Qw24 + mi24 * CW * T24f) / mi24), Jk((mw24 * CW * T24i - mi24 * CW * T24f) / mi24)],
    r'水放出 $0.200\times4200\times12.0=%s$ J。冰吸收 $ml_f+mc(18.0-0)$：$0.0246\,l_f+0.0246\times4200\times18.0=%s$，$l_f=%s$ J kg$^{-1}$。$%s$：忘記熔化後的冰水還要升溫至 18.0 °C；$%s$：把冰水升溫的能量加而不是減；$%s$：水的溫度變化誤用 30.0 °C。' % (
        sf(Qw24, 4), sf(Qw24, 4), sci(l24), sci(Qw24 / mi24), sci((Qw24 + mi24 * CW * T24f) / mi24), sci((mw24 * CW * T24i - mi24 * CW * T24f) / mi24)),
    r'Energy given out by the water $=0.200\times4200\times12.0=%s$ J. Energy absorbed by the ice $=ml_f+mc(18.0-0)$: $0.0246\,l_f+0.0246\times4200\times18.0=%s$, so $l_f=%s$ J kg$^{-1}$. $%s$: forgot that the melted ice must also warm up to 18.0 °C; $%s$: that energy added instead of subtracted; $%s$: 30.0 °C used as the temperature change of the water.' % (
        sf(Qw24, 4), sf(Qw24, 4), sci(l24), sci(Qw24 / mi24), sci((Qw24 + mi24 * CW * T24f) / mi24), sci((mw24 * CW * T24i - mi24 * CW * T24f) / mi24)),
    **figs(fig_cup)))

# E25 中：為何抹乾冰塊
Q.append(mc(2,
    r'用混合法量度冰的熔解比潛熱時，冰塊放入溫水前要先用紙巾抹乾。若沒有抹乾，求得的 $l_f$ 會怎樣？',
    r'When measuring the specific latent heat of fusion of ice by the method of mixtures, the ice cubes are dried with tissue paper before being put into the warm water. If they are not dried, how is the value of $l_f$ obtained affected?',
    ('偏小，因為冰塊表面的水不需吸收潛熱，但被計入冰的質量', 'Too small, because the water on the ice surface needs no latent heat but is counted in the mass of ice'),
    [('偏大，因為冰塊表面的水會吸收額外的潛熱', 'Too large, because the water on the ice surface absorbs extra latent heat'),
     ('偏大，因為水的末溫會較低', 'Too large, because the final temperature of the water will be lower'),
     ('不受影響，因為表面的水也是 0 °C', 'Unaffected, because the surface water is also at 0 °C')],
    r'表面的水已是液態，只需升溫而不需熔解，卻被當作冰計入質量 $m$。熔解真正吸收的能量 $ml_f$ 被分攤到較大的 $m$ 上，所以求得的 $l_f$ 偏小。',
    r'The surface water is already liquid and only needs to warm up, but it is counted as ice in the mass $m$. The energy actually used for melting is shared over a larger $m$, so the value of $l_f$ obtained is too small.'))

# E26 易：發泡膠杯
Q.append(mc(1,
    r'用混合法量度冰的熔解比潛熱時，為甚麼用發泡膠杯而不用金屬杯盛水？',
    r'When measuring the specific latent heat of fusion of ice by the method of mixtures, why is a polystyrene cup used to hold the water instead of a metal cup?',
    ('發泡膠是不良導體，可減少與周圍交換的能量，而且熱容量很小', 'Polystyrene is a poor conductor, so less energy is exchanged with the surroundings, and its heat capacity is very small'),
    [('發泡膠可令冰較快熔化', 'Polystyrene makes the ice melt faster'),
     ('發泡膠杯可吸收冰放出的潛熱', 'A polystyrene cup can absorb the latent heat released by the ice'),
     ('發泡膠的比熱容量很大，可儲存較多能量', 'Polystyrene has a large specific heat capacity, so it can store more energy')],
    r'發泡膠導熱差，減少水與周圍交換能量；它質量很輕，吸收的能量可忽略。冰熔解時是吸收潛熱而不是放出；選用杯的目的不是令冰熔得快或儲能。',
    r'Polystyrene conducts poorly, reducing energy exchange with the surroundings, and it is so light that the energy it absorbs is negligible. Melting ice absorbs latent heat rather than releasing it, and the cup is not chosen to speed up melting or to store energy.'))

# E27 難：初溫的選擇
Q.append(mc(3,
    r'用混合法量度冰的熔解比潛熱時，室溫是 24 °C。學生估計加入冰後水溫會下降約 12 °C。為了令水從周圍吸收的能量與散失到周圍的能量大致抵消，水的初溫最好約為多少？',
    r'When measuring the specific latent heat of fusion of ice by the method of mixtures, the room temperature is 24 °C. A student estimates that the water temperature will drop by about 12 °C after the ice is added. To make the energy gained from and lost to the surroundings roughly cancel out, what is the best initial temperature of the water?',
    '30 °C', ['24 °C', '36 °C', '12 °C'],
    r'若初溫比室溫高 6 °C（30 °C），末溫便比室溫低 6 °C（18 °C）。前半段水散失能量，後半段水吸收能量，兩者大致抵消。24 °C：整個過程水都低於室溫，一直吸收能量；36 °C：水一直高於室溫，一直散失能量；12 °C：會降至 0 °C，冰未必全熔。',
    r'If the initial temperature is 6 °C above room temperature (30 °C), the final temperature is 6 °C below it (18 °C). The water loses energy in the first half and gains energy in the second half, so the two roughly cancel. 24 °C: the water is below room temperature throughout and keeps gaining energy; 36 °C: it is above room temperature throughout and keeps losing energy; 12 °C: it would reach 0 °C and the ice might not all melt.'))

# E28 中：三次實驗求平均
tr28 = [(18000, 0.0602, 0.0063), (18000, 0.0611, 0.0074), (18000, 0.0598, 0.0061)]
ls28 = [E / (a - b) for E, a, b in tr28]
mean28 = sum(ls28) / 3
rows28_zh = [['次數', '$E$ / J', '$m_1$ / kg', '$m_2$ / kg']] + [[str(i + 1), '18 000', '%.4f' % a, '%.4f' % b] for i, (E, a, b) in enumerate(tr28)]
rows28_en = [['Trial', '$E$ / J', '$m_1$ / kg', '$m_2$ / kg']] + [[str(i + 1), '18 000', '%.4f' % a, '%.4f' % b] for i, (E, a, b) in enumerate(tr28)]
Q.append(mc(2,
    r'學生用漏斗裝置三次量度冰的熔解比潛熱，結果如下表。$E$ 為焦耳計記錄的能量，$m_1$ 和 $m_2$ 分別為實驗組和對照組收集到的熔水質量。三次結果的平均值是多少？',
    r'A student measures the specific latent heat of fusion of ice three times using the funnel set-up. The results are shown in the table. $E$ is the energy recorded by the joulemeter; $m_1$ and $m_2$ are the masses of melted water collected from the experimental and control sets. What is the mean of the three results?',
    Jk(mean28), [Jk(sum(18000 / a for E, a, b in tr28) / 3), Jk(sum(18000 / (a + b) for E, a, b in tr28) / 3), Jk(18000 * 3 / sum(a - b for E, a, b in tr28) / 3)],
    r'三次的 $l_f=\dfrac{E}{m_1-m_2}$ 分別為 $%s$、$%s$、$%s$ J kg$^{-1}$，平均值 $=%s$ J kg$^{-1}$。$%s$：沒有扣除 $m_2$；$%s$：誤把 $m_1$ 與 $m_2$ 相加；$%s$：多除了一次 3。' % (
        sci(ls28[0]), sci(ls28[1]), sci(ls28[2]), sci(mean28), sci(sum(18000 / a for E, a, b in tr28) / 3), sci(sum(18000 / (a + b) for E, a, b in tr28) / 3), sci(18000 * 3 / sum(a - b for E, a, b in tr28) / 3)),
    r'The three values of $l_f=\dfrac{E}{m_1-m_2}$ are $%s$, $%s$ and $%s$ J kg$^{-1}$; the mean is $%s$ J kg$^{-1}$. $%s$: $m_2$ not subtracted; $%s$: $m_1$ and $m_2$ added; $%s$: divided by 3 once too often.' % (
        sci(ls28[0]), sci(ls28[1]), sci(ls28[2]), sci(mean28), sci(sum(18000 / a for E, a, b in tr28) / 3), sci(sum(18000 / (a + b) for E, a, b in tr28) / 3), sci(18000 * 3 / sum(a - b for E, a, b in tr28) / 3)),
    **tfigs(rows28_zh, rows28_en, [1.4, 1.8, 1.8, 1.8])))
assert len(set(sf(x) for x in [mean28, sum(18000 / a for E, a, b in tr28) / 3, sum(18000 / (a + b) for E, a, b in tr28) / 3, 18000 * 3 / sum(a - b for E, a, b in tr28) / 3])) == 4

# E29 難：異常結果的原因
tr29 = [(15000, 0.0512, 0.0062), (15000, 0.0508, 0.0013), (15000, 0.0515, 0.0066)]
ls29 = [E / (a - b) for E, a, b in tr29]
rows29_zh = [['次數', '$E$ / J', '$m_1$ / kg', '$m_2$ / kg', '$l_f$ / J kg$^{-1}$']] + [[str(i + 1), '15 000', '%.4f' % a, '%.4f' % b, '$%s$' % sci(l)] for i, ((E, a, b), l) in enumerate(zip(tr29, ls29))]
rows29_en = [['Trial', '$E$ / J', '$m_1$ / kg', '$m_2$ / kg', '$l_f$ / J kg$^{-1}$']] + [[str(i + 1), '15 000', '%.4f' % a, '%.4f' % b, '$%s$' % sci(l)] for i, ((E, a, b), l) in enumerate(zip(tr29, ls29))]
Q.append(mc(3,
    r'學生用漏斗裝置三次量度冰的熔解比潛熱，結果如下表。第 2 次的結果明顯比其他兩次小。以下哪一項最可能是原因？',
    r'A student measures the specific latent heat of fusion of ice three times using the funnel set-up. The results are shown in the table. The result of trial 2 is clearly smaller than the other two. Which of the following is the most likely reason?',
    ('對照組燒杯內的部分熔水在量度前濺出了。', 'Some melted water in the control beaker was spilt before it was weighed.'),
    [('實驗組燒杯內的部分熔水在量度前濺出了。', 'Some melted water in the experimental beaker was spilt before it was weighed.'),
     ('實驗組的加熱器有一部分露出冰面。', 'Part of the heater in the experimental set was exposed above the ice.'),
     ('兩組的冰都低於 0 °C。', 'The ice in both sets was below 0 °C.')],
    r'第 2 次的 $m_2$ 特別小（0.0013 kg），而 $m_1$ 正常，所以 $m_1-m_2$ 偏大，$l_f$ 偏小。對照組的水濺出正好令 $m_2$ 偏小。實驗組的水濺出、加熱器露出或冰低於 0 °C 都會令 $m_1$（或熔化的冰）偏小，結果偏大而不是偏小。',
    r'In trial 2, $m_2$ is unusually small (0.0013 kg) while $m_1$ is normal, so $m_1-m_2$ is too large and $l_f$ too small. Spilling control water makes $m_2$ too small. Spilling experimental water, an exposed heater or ice below 0 °C would all make $m_1$ (or the ice melted) too small, giving a result that is too large, not too small.',
    **tfigs(rows29_zh, rows29_en, [1.2, 1.6, 1.6, 1.6, 2.6])))

# E30 中：熔水質量–時間的形狀
Q.append(mc(2,
    r'在量度冰的熔解比潛熱的實驗中，冰已在 0 °C 熔化，加熱器的功率保持不變。以 $t=0$ 時開始收集，實驗組燒杯內熔水的質量 $m$ 隨時間 $t$ 變化的線圖是怎樣的？',
    r'In an experiment to measure the specific latent heat of fusion of ice, the ice is already melting at 0 °C and the power of the heater is constant. Collection starts at $t=0$. What does the graph of the mass $m$ of melted water in the experimental beaker against time $t$ look like?',
    ('一條通過原點的直線', 'a straight line through the origin'),
    [('一條斜率逐漸減小的曲線', 'a curve whose slope decreases gradually'),
     ('一條斜率逐漸增加的曲線', 'a curve whose slope increases gradually'),
     ('一條水平線', 'a horizontal line')],
    r'加熱器以恆定功率供能，周圍供能的速率也大致不變，而冰在 0 °C 熔化時每熔化 1 kg 需要的能量固定，所以冰以恆定速率熔化，$m$ 與 $t$ 成正比。',
    r'The heater supplies energy at a constant rate and the surroundings supply energy at a roughly constant rate. Each kilogram of ice at 0 °C needs a fixed amount of energy to melt, so ice melts at a constant rate and $m$ is directly proportional to $t$.'))

# E31 中：天平讀數–時間
Q.append(mc(2,
    r'一杯室溫的水放在電子天平上，在 $t=0$ 時開動功率恆定的浸沒式加熱器。水在 $t=t_1$ 時開始沸騰。以下哪一項最能描述天平讀數隨時間的變化？',
    r'A beaker of water at room temperature is placed on an electronic balance. A constant-power immersion heater is switched on at $t=0$. The water starts to boil at $t=t_1$. Which of the following best describes how the balance reading changes with time?',
    ('在 $t_1$ 前幾乎不變，在 $t_1$ 後以恆定速率下降', 'almost constant before $t_1$, then decreasing at a constant rate after $t_1$'),
    [('由 $t=0$ 起一直以恆定速率下降', 'decreasing at a constant rate from $t=0$'),
     ('在 $t_1$ 前下降，在 $t_1$ 後保持不變', 'decreasing before $t_1$, then constant after $t_1$'),
     ('在 $t_1$ 後下降得愈來愈快', 'decreasing faster and faster after $t_1$')],
    r'沸騰前，能量主要用來使水升溫，只有少量水蒸發，讀數幾乎不變。沸騰後，能量以恆定速率使水汽化，讀數以恆定速率下降。',
    r'Before boiling, the energy mainly raises the temperature and only a little water evaporates, so the reading is almost constant. After boiling, energy vaporizes water at a constant rate, so the reading falls at a constant rate.'))

# E32 易：加熱器要浸沒
Q.append(mc(1,
    r'在量度水的汽化比潛熱的實驗中，為甚麼浸沒式加熱器的發熱部分要完全浸在水中？',
    r'In an experiment to measure the specific latent heat of vaporization of water, why should the heating part of the immersion heater be completely immersed in the water?',
    ('使能量全部傳給水，並避免加熱器過熱', 'so that all the energy goes to the water and the heater does not overheat'),
    [('使水的沸點降低', 'so that the boiling point of the water is lowered'),
     ('使天平讀數保持不變', 'so that the balance reading stays constant'),
     ('使加熱器的功率加倍', 'so that the power of the heater is doubled')],
    r'發熱部分露出水面時，能量會散失到空氣中，令結果偏大，加熱器亦可能因過熱而損壞。浸沒與否不影響沸點、不令天平讀數不變，也不改變加熱器的功率。',
    r'If the heating part is exposed, energy is lost to the air (making the result too large) and the heater may be damaged by overheating. Immersion does not change the boiling point, keep the balance reading constant, or change the heater power.'))

# E33 中：周圍溫度較低對冰實驗的影響（判斷題）
c33, w33 = sts('13', ['1', '3', '123'])
Q.append(mc(2,
    r'學生在冷氣房（室溫 18 °C）而不在室溫 30 °C 的實驗室做冰的熔解比潛熱實驗（設有對照組），其他條件不變。以下哪些敍述是正確的？\\(1) 對照組收集到的熔水較少。\\(2) 實驗組收集到的熔水較多。\\(3) 求得的 $l_f$ 大致相同。',
    r'A student does the experiment to measure the specific latent heat of fusion of ice (with a control set) in an air-conditioned room at 18 °C instead of in a laboratory at 30 °C, with everything else unchanged. Which of the following statements is/are correct?\\(1) Less melted water is collected from the control set.\\(2) More melted water is collected from the experimental set.\\(3) The value of $l_f$ obtained is about the same.',
    c33, w33,
    r'室溫較低，冰從周圍吸收的能量較少：(1) 正確；實驗組由周圍熔化的冰也較少，所以收集到的水較少，(2) 錯誤。對照組正好扣除周圍熔化的冰，$m_1-m_2$ 仍只取決於加熱器的能量，(3) 正確。',
    r'At a lower room temperature, the ice absorbs less energy from the surroundings: (1) is correct. The experimental set also has less ice melted by the surroundings, so it collects less water and (2) is wrong. The control set subtracts exactly the ice melted by the surroundings, so $m_1-m_2$ still depends only on the heater energy: (3) is correct.'))

# =====================================================================
#  exp：SQ（20 題）
# =====================================================================
T = 'exp'

# ES1 易：漏斗裝置基本
E1s, m1s, m2s = 16500, 0.0571, 0.0076
l1s = E1s / (m1s - m2s)
Q.append(sq(1,
    FUN_ZH + r'加熱器開動一段時間後，焦耳計記錄到 16 500 J，實驗組收集到 0.0571 kg 的水，對照組收集到 0.0076 kg 的水。',
    FUN_EN + r' After the heater has been on for some time, the joulemeter records 16 500 J. 0.0571 kg of water is collected from the experimental set and 0.0076 kg from the control set.',
    [P(1, 2, r'對照組的冰為甚麼也會熔化？', r'Why does the ice in the control set also melt?',
       r'冰從周圍（較暖的空氣及漏斗）吸收能量而熔化。(1)', r'The ice absorbs energy from the warmer surroundings (air and funnel) and melts. (1)', '1'),
     P(2, 3, r'求冰的熔解比潛熱。', r'Find the specific latent heat of fusion of ice.',
       r'$l_f=\dfrac{E}{m_1-m_2}=\dfrac{16\,500}{0.0571-0.0076}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(l1s),
       r'$l_f=\dfrac{E}{m_1-m_2}=\dfrac{16\,500}{0.0571-0.0076}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(l1s), '1M+1A'),
     P(1, 2, r'實驗中用碎冰而不用大冰塊，對減少誤差有甚麼幫助？', r'How does using crushed ice instead of large ice cubes help reduce error?',
       r'碎冰與加熱器接觸良好，加熱器的能量較少散失到空氣中。(1)', r'Crushed ice makes good contact with the heater, so less energy from the heater is lost to the air. (1)', '1')],
    **figs(fig_funnels)))

# ES2 中：熔水質量–時間線圖
P2s = 40


def g_melt2(L):
    return graph(0, 10, 1, 0, 80, 5, r'$t$ / min', r'$m$ / g',
                 [([(0, 0), (10, 80)], 'thick', 'P', (10, 80), 'right'),
                  ([(0, 0), (10, 10)], 'thick', 'Q', (10, 10), 'right')], c=0.45, xt=2, yt=2)


rate2 = (80 - 10) / 10   # g/min 由加熱器熔化
l2s = P2s * 60 / (rate2 / 1000)
Q.append(sq(2,
    r'在量度冰的熔解比潛熱的實驗中，學生每隔一段時間量度兩組燒杯內熔水的質量 $m$，並畫出 $m$ 對時間 $t$ 的線圖（如圖）。實驗組加熱器的功率是 40 W。',
    r'In an experiment to measure the specific latent heat of fusion of ice, a student measures the mass $m$ of melted water in the two beakers at intervals and plots the graph of $m$ against time $t$ shown. The power of the heater in the experimental set is 40 W.',
    [P(1, 2, r'哪一條線（P 或 Q）代表對照組？解釋你的答案。', r'Which line, P or Q, represents the control set? Explain your answer.',
       r'Q。對照組的冰只靠周圍的能量熔化，熔化速率（斜率）較小。(1)', r'Q. The ice in the control set melts only by energy from the surroundings, so its rate of melting (slope) is smaller. (1)', '1'),
     P(2, 3, r'求每分鐘由加熱器熔化的冰的質量。', r'Find the mass of ice melted by the heater per minute.',
       r'10 min 內加熱器熔化 $80-10=70$ g (1M)\\每分鐘 $=%s$ g (1A)' % sf(rate2, 2), r'In 10 min the heater melts $80-10=70$ g (1M)\\per minute $=%s$ g (1A)' % sf(rate2, 2), '1M+1A'),
     P(2, 3, r'求冰的熔解比潛熱。', r'Find the specific latent heat of fusion of ice.',
       r'$l_f=\dfrac{Pt}{m}=\dfrac{40\times60}{%s\times10^{-3}}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % (sf(rate2, 2), sci(l2s)),
       r'$l_f=\dfrac{Pt}{m}=\dfrac{40\times60}{%s\times10^{-3}}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % (sf(rate2, 2), sci(l2s)), '1M+1A')],
    **figs(g_melt2)))

# ES3 中：天平讀數表求 l_v
P3s = 500
t3 = [0, 1, 2, 3, 4]
m3 = [0.650, 0.638, 0.625, 0.613, 0.600]
dm3 = m3[0] - m3[-1]
l3s = P3s * 240 / dm3
rows3_zh = [['時間 / min'] + [str(x) for x in t3], ['天平讀數 / kg'] + ['%.3f' % x for x in m3]]
rows3_en = [['time / min'] + [str(x) for x in t3], ['balance reading / kg'] + ['%.3f' % x for x in m3]]
Q.append(sq(2,
    r'學生把一杯水放在電子天平上，用 500 W 的浸沒式加熱器加熱。水沸騰一段時間後，學生開始計時，並每分鐘記錄天平讀數，結果如下表。',
    r'A student places a beaker of water on an electronic balance and heats it with a 500 W immersion heater. After the water has been boiling for some time, the student starts timing and records the balance reading every minute. The results are shown in the table.',
    [P(1, 2, r'在 4 min 內有多少水汽化？', r'What mass of water is vaporized in the 4 min?',
       r'$0.650-0.600=0.050$ kg (1A)', r'$0.650-0.600=0.050$ kg (1A)', '1A'),
     P(2, 3, r'求水的汽化比潛熱。', r'Find the specific latent heat of vaporization of water.',
       r'$l_v=\dfrac{Pt}{m}=\dfrac{500\times240}{0.050}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(l3s),
       r'$l_v=\dfrac{Pt}{m}=\dfrac{500\times240}{0.050}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(l3s), '1M+1A'),
     P(2, 3, r'所得結果比標準值 $2.26\times10^{6}$ J kg$^{-1}$ 大。提出一個原因，並建議一項改善方法。', r'The result is larger than the standard value of $2.26\times10^{6}$ J kg$^{-1}$. Suggest one reason and one improvement.',
       r'部分能量從燒杯散失到周圍，沒有用來汽化水，所以汽化的水偏少。(1)\\用絕熱物料（如棉花）包裹燒杯。(1)',
       r'Some energy is lost from the beaker to the surroundings and is not used to vaporize water, so less water is vaporized. (1)\\Wrap the beaker with insulating material such as cotton wool. (1)', '1+1')],
    **tfigs(rows3_zh, rows3_en, [2.6, 1.2, 1.2, 1.2, 1.2, 1.2], [3.6, 1.2, 1.2, 1.2, 1.2, 1.2])))

# ES4 中：由焦耳計讀數求功率及 l_f
E4, t4, m4a, m4b = 9600, 8.0, 0.0315, 0.0045
P4 = E4 / (t4 * 60)
l4s = E4 / (m4a - m4b)
Q.append(sq(2,
    FUN_ZH + r'待兩組都有水穩定滴下後開始記錄。8.0 min 內，焦耳計的讀數由 0 增至 9600 J，實驗組收集到 31.5 g 的水，對照組收集到 4.5 g 的水。',
    FUN_EN + r' Recording starts when water drips steadily from both funnels. In 8.0 min, the joulemeter reading increases from 0 to 9600 J, 31.5 g of water is collected from the experimental set and 4.5 g from the control set.',
    [P(2, 2, r'求加熱器的平均功率。', r'Find the average power of the heater.',
       r'$P=\dfrac{E}{t}=\dfrac{9600}{8.0\times60}$ (1M)\\$=%s$ W (1A)' % sf(P4, 2), r'$P=\dfrac{E}{t}=\dfrac{9600}{8.0\times60}$ (1M)\\$=%s$ W (1A)' % sf(P4, 2), '1M+1A'),
     P(2, 3, r'求冰的熔解比潛熱。', r'Find the specific latent heat of fusion of ice.',
       r'$l_f=\dfrac{%d}{(31.5-4.5)\times10^{-3}}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % (E4, sci(l4s)),
       r'$l_f=\dfrac{%d}{(31.5-4.5)\times10^{-3}}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % (E4, sci(l4s)), '1M+1A'),
     P(1, 2, r'所得結果比標準值 $3.34\times10^{5}$ J kg$^{-1}$ 大。提出一個可能原因。', r'The result is larger than the standard value of $3.34\times10^{5}$ J kg$^{-1}$. Suggest one possible reason.',
       r'加熱器部分露出冰面，部分能量散失到空氣中，沒有用來熔化冰（或熔水殘留在碎冰之間，沒有滴進燒杯）。(1)', r'Part of the heater is exposed above the ice, so some energy is lost to the air instead of melting ice (or some melted water is trapped between the pieces of ice and does not drip into the beaker). (1)', '1')],
    **figs(fig_funnels)))

# ES5 易：描述冰實驗步驟
Q.append(sq(1,
    r'學生要量度冰的熔解比潛熱。可用的儀器包括：兩個相同的漏斗、兩個相同的加熱器、兩個燒杯、碎冰、焦耳計、電源及電子天平。',
    r'A student wants to measure the specific latent heat of fusion of ice. The apparatus available includes two identical funnels, two identical heaters, two beakers, crushed ice, a joulemeter, a power supply and an electronic balance.',
    [P(3, 5, r'描述實驗步驟。', r'Describe the procedure of the experiment.',
       r'把碎冰放入兩個漏斗，各插入一個加熱器，只有實驗組的加熱器經焦耳計接駁電源。(1)\\開動加熱器，待兩組都有水穩定滴下，才在漏斗下放好（已量度質量的）空燒杯並記錄焦耳計讀數。(1)\\一段時間後同時移走兩個燒杯，記錄焦耳計讀數，並用電子天平量度兩組熔水的質量 $m_1$ 及 $m_2$。(1)',
       r'Put crushed ice into the two funnels and insert a heater into each; connect only the heater of the experimental set to the power supply through the joulemeter. (1)\\Switch on the heater and wait until water drips steadily from both funnels, then place the (pre-weighed) empty beakers under the funnels and record the joulemeter reading. (1)\\After some time, remove both beakers at the same time, record the joulemeter reading, and weigh the melted water collected, $m_1$ and $m_2$, on the electronic balance. (1)', '1+1+1'),
     P(1, 2, r'寫出計算冰的熔解比潛熱的算式，並說明式中各符號的意思。', r'Write down the expression for the specific latent heat of fusion of ice and state the meaning of each symbol.',
       r'$l_f=\dfrac{E}{m_1-m_2}$，$E$ 為焦耳計兩個讀數之差，$m_1$、$m_2$ 為實驗組和對照組收集到的熔水質量。(1)',
       r'$l_f=\dfrac{E}{m_1-m_2}$, where $E$ is the difference between the two joulemeter readings, and $m_1$, $m_2$ are the masses of melted water from the experimental and control sets. (1)', '1')]))

# ES6 易：描述 l_v 實驗步驟
Q.append(sq(1,
    r'學生要用浸沒式加熱器、焦耳計、電源、燒杯、水及電子天平量度水的汽化比潛熱。',
    r'A student wants to measure the specific latent heat of vaporization of water using an immersion heater, a joulemeter, a power supply, a beaker, water and an electronic balance.',
    [P(3, 5, r'描述實驗步驟。', r'Describe the procedure of the experiment.',
       r'把盛水的燒杯放在電子天平上，加熱器完全浸在水中，經焦耳計接駁電源。(1)\\開動加熱器，待水沸騰一段時間後，同時記錄天平讀數及焦耳計讀數。(1)\\繼續加熱一段時間（如 5 min），再同時記錄兩個讀數。(1)',
       r'Place the beaker of water on the electronic balance, with the heater fully immersed and connected to the power supply through the joulemeter. (1)\\Switch on the heater; when the water has been boiling for a while, record the balance reading and the joulemeter reading at the same time. (1)\\Continue heating for some time (e.g. 5 min), then record both readings again. (1)', '1+1+1'),
     P(1, 2, r'說明如何由讀數求出水的汽化比潛熱。', r'State how the specific latent heat of vaporization of water is found from the readings.',
       r'$l_v=\dfrac{\text{焦耳計讀數的增加}}{\text{天平讀數的減少}}$（質量以 kg 計）。(1)',
       r'$l_v=\dfrac{\text{increase in joulemeter reading}}{\text{decrease in balance reading}}$ (mass in kg). (1)', '1')]))

# ES7 難：混合法
mw7, T7i, T7f, mi7 = 0.180, 32.0, 21.0, 0.0195
Qw7 = mw7 * CW * (T7i - T7f)
Qr7 = mi7 * CW * T7f
l7s = (Qw7 - Qr7) / mi7
Q.append(sq(3,
    r'學生用圖示的裝置以混合法量度冰的熔解比潛熱。發泡膠杯內有 0.180 kg、32.0 °C 的水。學生把一些已抹乾、0 °C 的冰塊放入水中並攪拌，冰全部熔化後，最低溫度為 21.0 °C。杯內的水質量增加了 0.0195 kg。假設杯吸收的能量及與周圍交換的能量都可忽略。' + GIVEN_C_ZH,
    r'A student uses the set-up shown to measure the specific latent heat of fusion of ice by the method of mixtures. The polystyrene cup contains 0.180 kg of water at 32.0 °C. Some dried ice cubes at 0 °C are added and the water is stirred. After all the ice has melted, the lowest temperature is 21.0 °C. The mass of water in the cup has increased by 0.0195 kg. Assume the energy absorbed by the cup and the energy exchanged with the surroundings are negligible. ' + GIVEN_C_EN,
    [P(1, 2, r'求原來的水放出的能量。', r'Find the energy given out by the original water.',
       r'$0.180\times4200\times(32.0-21.0)=%s$ J (1A)' % sf(Qw7, 4), r'$0.180\times4200\times(32.0-21.0)=%s$ J (1A)' % sf(Qw7, 4), '1A'),
     P(3, 4, r'求冰的熔解比潛熱。', r'Find the specific latent heat of fusion of ice.',
       r'冰吸收的能量 $=ml_f+mc(21.0-0)$ (1M)\\$0.0195\,l_f+0.0195\times4200\times21.0=%s$ (1M)\\$l_f=%s$ J kg$^{-1}$ (1A)' % (sf(Qw7, 4), sci(l7s)),
       r'Energy absorbed by the ice $=ml_f+mc(21.0-0)$ (1M)\\$0.0195\,l_f+0.0195\times4200\times21.0=%s$ (1M)\\$l_f=%s$ J kg$^{-1}$ (1A)' % (sf(Qw7, 4), sci(l7s)), '1M+1M+1A'),
     P(1, 2, r'為甚麼要記錄冰熔化後的「最低」溫度？', r'Why is the "lowest" temperature after the ice has melted recorded?',
       r'冰全部熔化時水溫最低；之後水會從周圍吸收能量而回升，讀數不再代表混合的結果。(1)',
       r'The temperature is lowest just when all the ice has melted; afterwards the water gains energy from the surroundings and warms up, so later readings do not represent the result of mixing. (1)', '1')],
    **figs(fig_cup)))

# ES8 中：三個情況的影響（新情況）
Q.append(sq(2,
    r'在用漏斗裝置（設有對照組）量度冰的熔解比潛熱的實驗中，判斷以下各情況會令求得的 $l_f$ 偏大、偏小還是不受影響，並解釋。',
    r'In an experiment to measure the specific latent heat of fusion of ice using the funnel set-up (with a control set), state whether each of the following makes the value of $l_f$ obtained too large, too small or unaffected, and explain.',
    [P(2, 3, r'對照組的漏斗放在向陽的窗邊，實驗組放在室內陰涼處。', r'The control funnel is placed by a sunny window, while the experimental funnel is in a cool shaded part of the room.',
       r'偏大。(1)\\對照組吸收周圍的能量較多，$m_2$ 大於實驗組中由周圍熔化的冰的質量，$m_1-m_2$ 偏小，所以 $l_f=\dfrac{E}{m_1-m_2}$ 偏大。(1)',
       r'Too large. (1)\\The control set absorbs more energy from the surroundings, so $m_2$ is larger than the ice melted by the surroundings in the experimental set; $m_1-m_2$ is too small, so $l_f=\dfrac{E}{m_1-m_2}$ is too large. (1)', '1+1'),
     P(2, 3, r'學生忘記把焦耳計歸零，但記錄了開始及結束時的讀數，並以兩者之差計算。', r'The student forgets to reset the joulemeter to zero, but records the readings at the start and the end and uses their difference.',
       r'不受影響。(1)\\兩個讀數之差仍等於期間供給的能量。(1)', r'Unaffected. (1)\\The difference between the readings still equals the energy supplied during the period. (1)', '1+1')]))
Q[-1]['parts'].append(P(2, 3, r'學生在移走實驗組燒杯的同時記錄焦耳計讀數，但對照組的燒杯遲了 2 分鐘才移走。', r'The student records the joulemeter reading when removing the experimental beaker, but removes the control beaker 2 minutes later.',
                        r'偏大。(1)\\對照組多收集了 2 分鐘由周圍熔化的水，$m_2$ 偏大，$m_1-m_2$ 偏小，所以 $l_f$ 偏大。(1)', r'Too large. (1)\\The control set collects water melted by the surroundings for 2 extra minutes, so $m_2$ is too large, $m_1-m_2$ is too small and $l_f$ is too large. (1)', '1+1'))

# ES9 難：雙功率法
P9a, P9b, t9 = 80, 50, 300
h9 = 3.0
m9a = round((P9a - h9) * t9 / LV * 1000, 1)
m9b = round((P9b - h9) * t9 / LV * 1000, 1)
l9 = (P9a - P9b) * t9 / ((m9a - m9b) / 1000)
h9c = P9a - m9a / 1000 * l9 / t9
rows9_zh = [['加熱器功率 / W', '加熱時間 / s', '汽化的水 / g'], ['80', '300', '%.1f' % m9a], ['50', '300', '%.1f' % m9b]]
rows9_en = [['heater power / W', 'heating time / s', 'water vaporized / g'], ['80', '300', '%.1f' % m9a], ['50', '300', '%.1f' % m9b]]
Q.append(sq(3,
    r'為消除能量散失的影響，學生用兩個功率不同的加熱器，在完全相同的燒杯及環境中，各把一杯沸騰中的水再加熱 300 s，結果如下表。假設兩杯水散失能量的速率 $h$ 相同。',
    r'To eliminate the effect of energy loss, a student uses two heaters of different powers to heat two beakers of boiling water for a further 300 s each, with identical beakers and surroundings. The results are shown in the table. Assume energy is lost from both beakers at the same rate $h$.',
    [P(1, 2, r'為甚麼兩杯水的加熱時間要相同？', r'Why must the heating times for the two beakers be the same?',
       r'使兩杯水散失的能量 $ht$ 相同，相減時可以消去。(1)', r'So that the energy lost, $ht$, is the same for both beakers and cancels when the equations are subtracted. (1)', '1'),
     P(3, 4, r'求水的汽化比潛熱。', r'Find the specific latent heat of vaporization of water.',
       r'$(80-h)t=m_1l_v$，$(50-h)t=m_2l_v$ (1M)\\相減：$(80-50)\times300=(%.1f-%.1f)\times10^{-3}\,l_v$ (1M)\\$l_v=%s$ J kg$^{-1}$ (1A)' % (m9a, m9b, sci(l9)),
       r'$(80-h)t=m_1l_v$, $(50-h)t=m_2l_v$ (1M)\\Subtracting: $(80-50)\times300=(%.1f-%.1f)\times10^{-3}\,l_v$ (1M)\\$l_v=%s$ J kg$^{-1}$ (1A)' % (m9a, m9b, sci(l9)), '1M+1M+1A'),
     P(2, 3, r'求散失能量的速率 $h$。', r'Find the rate of energy loss $h$.',
       r'$(80-h)\times300=%.1f\times10^{-3}\times%s$ (1M)\\$h=%s$ W (1A)' % (m9a, sci(l9), sf(h9c, 2)),
       r'$(80-h)\times300=%.1f\times10^{-3}\times%s$ (1M)\\$h=%s$ W (1A)' % (m9a, sci(l9), sf(h9c, 2)), '1M+1A')],
    **tfigs(rows9_zh, rows9_en, [3.0, 2.6, 2.8], [3.2, 3.0, 3.4])))

# ES10 中：天平讀數–時間線圖（先升溫後沸騰）
P10 = 750
t_b10 = 3
r10 = 0.020   # kg/min（線圖讀數取整）
m0_10 = 0.800


def f10(t):
    return m0_10 if t <= t_b10 else m0_10 - r10 * (t - t_b10)


m_end10 = f10(11)


def g_bal10(L):
    return graph(0, 12, 1, 0.60, 0.84, 0.02, r'$t$ / min', r'讀數 / kg' if L == 'zh' else r'reading / kg',
                 [([(0, 0.8), (3, 0.8), (11, f10(11))], 'thick', None, None, None)], c=0.5, xt=1, yt=2, yfmt='%.2f',
                 dots=[(3, 0.8, None, None), (11, f10(11), None, None)])


g10_low = round(f10(11), 3)
Q.append(sq(2,
    r'一杯室溫的水放在電子天平上，在 $t=0$ 時開動一個 750 W 的浸沒式加熱器。線圖顯示天平讀數隨時間 $t$ 的變化。',
    r'A beaker of water at room temperature is placed on an electronic balance, and a 750 W immersion heater is switched on at $t=0$. The graph shows how the balance reading varies with time $t$.',
    [P(1, 2, r'為甚麼在首 3 min 內天平讀數幾乎不變？', r'Why is the balance reading almost constant in the first 3 min?',
       r'此期間水未沸騰，能量用來使水升溫，幾乎沒有水汽化。(1)', r'The water is not yet boiling, so the energy raises its temperature and almost no water is vaporized. (1)', '1'),
     P(2, 3, r'由線圖求 $t=3$ min 至 $t=11$ min 期間每分鐘汽化的水的質量。', r'Using the graph, find the mass of water vaporized per minute from $t=3$ min to $t=11$ min.',
       r'$\dfrac{0.800-%.3f}{11-3}$ (1M)\\$=%s$ kg min$^{-1}$ (1A)' % (g10_low, sf((0.8 - g10_low) / 8, 3)),
       r'$\dfrac{0.800-%.3f}{11-3}$ (1M)\\$=%s$ kg min$^{-1}$ (1A)' % (g10_low, sf((0.8 - g10_low) / 8, 3)), '1M+1A'),
     P(2, 3, r'由此求水的汽化比潛熱。', r'Hence find the specific latent heat of vaporization of water.',
       r'$l_v=\dfrac{750\times60}{%s}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % (sf((0.8 - g10_low) / 8, 3), sci(750 * 60 / float(sf((0.8 - g10_low) / 8, 3)))),
       r'$l_v=\dfrac{750\times60}{%s}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % (sf((0.8 - g10_low) / 8, 3), sci(750 * 60 / float(sf((0.8 - g10_low) / 8, 3)))), '1M+1A'),
     P(2, 3, r'若改用 1500 W 的加熱器重做實驗（水的初始質量及溫度相同），描述線圖會有甚麼改變。', r'If the experiment is repeated with a 1500 W heater (same initial mass and temperature of water), describe how the graph would change.',
       r'水較早開始沸騰，平的部分約縮短至 1.5 min。(1)\\沸騰後讀數下降的斜率約為原來的兩倍。(1)', r'The water starts to boil earlier; the flat part shortens to about 1.5 min. (1)\\After boiling, the downward slope is about twice as steep. (1)', '1+1')],
    **figs(g_bal10)))

# ES11 中：預測改變功率對冰實驗的影響
Q.append(sq(2,
    r'學生用漏斗裝置（設有對照組）量度冰的熔解比潛熱，加熱器開動 5.0 min。他把實驗組的加熱器換成功率較大的加熱器，再做一次 5.0 min 的實驗，其他條件不變。',
    r'A student measures the specific latent heat of fusion of ice using the funnel set-up (with a control set), with the heater switched on for 5.0 min. He replaces the experimental heater with one of higher power and repeats the experiment for 5.0 min, with everything else unchanged.',
    [P(1, 1, r'實驗組收集到的熔水會怎樣改變？', r'How does the mass of melted water from the experimental set change?',
       r'增加。(1)', r'It increases. (1)', '1'),
     P(1, 2, r'對照組收集到的熔水會怎樣改變？解釋你的答案。', r'How does the mass of melted water from the control set change? Explain your answer.',
       r'不變，因為對照組只從周圍吸收能量，周圍情況沒有改變。(1)', r'Unchanged, because the control set gains energy only from the surroundings, which have not changed. (1)', '1'),
     P(2, 3, r'求得的 $l_f$ 理論上會怎樣？解釋你的答案。', r'In theory, how is the value of $l_f$ obtained affected? Explain your answer.',
       r'不變。(1)\\$E$ 和 $m_1-m_2$ 都與功率成正比增加，兩者之比不變。(1)', r'Unchanged. (1)\\Both $E$ and $m_1-m_2$ increase in proportion to the power, so their ratio stays the same. (1)', '1+1')]))

# ES12 難：混合法量度 l_v（通入蒸汽）
mw12, T12i, T12f, ms12 = 0.250, 18.0, 41.0, 0.0098
Qw12 = mw12 * CW * (T12f - T12i)
l12 = (Qw12 - ms12 * CW * (100 - T12f)) / ms12
Q.append(sq(3,
    r'學生把 100 °C 的水汽通入發泡膠杯內 0.250 kg、18.0 °C 的水中，水溫升至 41.0 °C 時停止，杯內水的質量增加了 9.8 g。假設杯吸收的能量及散失到周圍的能量都可忽略。' + GIVEN_C_ZH,
    r'A student passes steam at 100 °C into 0.250 kg of water at 18.0 °C in a polystyrene cup and stops when the water temperature reaches 41.0 °C. The mass of water in the cup has increased by 9.8 g. Assume the energy absorbed by the cup and the energy lost to the surroundings are negligible. ' + GIVEN_C_EN,
    [P(1, 2, r'杯內的水吸收了多少能量？', r'How much energy is absorbed by the water in the cup?',
       r'$0.250\times4200\times(41.0-18.0)=%s$ J (1A)' % sf(Qw12, 4), r'$0.250\times4200\times(41.0-18.0)=%s$ J (1A)' % sf(Qw12, 4), '1A'),
     P(3, 4, r'求水的汽化比潛熱。', r'Find the specific latent heat of vaporization of water.',
       r'水汽放出的能量 $=ml_v+mc(100-41.0)$ (1M)\\$0.0098\,l_v+0.0098\times4200\times59.0=%s$ (1M)\\$l_v=%s$ J kg$^{-1}$ (1A)' % (sf(Qw12, 4), sci(l12)),
       r'Energy given out by the steam $=ml_v+mc(100-41.0)$ (1M)\\$0.0098\,l_v+0.0098\times4200\times59.0=%s$ (1M)\\$l_v=%s$ J kg$^{-1}$ (1A)' % (sf(Qw12, 4), sci(l12)), '1M+1M+1A'),
     P(1, 2, r'若通入的水汽夾雜了一些在導管內已凝結的水點，求得的 $l_v$ 會偏大還是偏小？', r'If the steam carries some water droplets that have already condensed in the tube, will the value of $l_v$ obtained be too large or too small?',
       r'偏小（水點不放出潛熱，但被計入水汽的質量）。(1)', r'Too small (the droplets release no latent heat but are counted in the mass of steam). (1)', '1')]))

# ES13 中：E 對 (m1−m2) 的線圖
# 由斜率求 l：直線經 (0,0) 與 (0.054, 18000)
slope13 = 18000 / 0.054


def g_E13(L):
    pts = [(0.012, 4.1), (0.024, 7.9), (0.036, 12.6), (0.048, 16.1)]
    return graph(0, 0.060, 0.006, 0, 20, 2, r'$(m_1-m_2)$ / kg', r'$E$ / kJ',
                 [([(0, 0), (0.054, 18)], 'thick', None, None, None)], c=0.5, xt=2, yt=1, xfmt='%.3f',
                 dots=[(x, y, None, None) for x, y in pts] + [])


Q.append(sq(2,
    r'學生用漏斗裝置（設有對照組）做了四次實驗，每次加熱的時間不同。他以焦耳計記錄的能量 $E$ 對 $(m_1-m_2)$ 作圖，並畫出最佳擬合直線（如圖）。',
    r'A student does four runs of the funnel experiment (with a control set), each with a different heating time. He plots the energy $E$ recorded by the joulemeter against $(m_1-m_2)$ and draws the best-fit straight line, as shown.',
    [P(1, 2, r'為甚麼最佳擬合直線應通過原點？', r'Why should the best-fit line pass through the origin?',
       r'沒有供給能量時，加熱器不會熔化冰，$(m_1-m_2)=0$。（或 $E$ 與 $m_1-m_2$ 成正比）(1)', r'With no energy supplied, the heater melts no ice, so $(m_1-m_2)=0$. (Or $E$ is directly proportional to $m_1-m_2$.) (1)', '1'),
     P(2, 3, r'由直線的斜率求冰的熔解比潛熱。', r'Find the specific latent heat of fusion of ice from the slope of the line.',
       r'斜率 $=\dfrac{18\times10^{3}}{0.054}$（取直線上相距遠的兩點）(1M)\\$l_f=$ 斜率 $=%s$ J kg$^{-1}$ (1A)' % sci(slope13),
       r'Slope $=\dfrac{18\times10^{3}}{0.054}$ (using two points far apart on the line) (1M)\\$l_f=$ slope $=%s$ J kg$^{-1}$ (1A)' % sci(slope13), '1M+1A'),
     P(1, 2, r'以斜率求 $l_f$ 比只用一次實驗的數據計算有甚麼好處？', r'What is the advantage of finding $l_f$ from the slope rather than from the data of a single run?',
       r'直線綜合了多次數據，可減少個別讀數的隨機誤差。(1)', r'The line averages several sets of data and reduces the effect of random errors in individual readings. (1)', '1')],
    **figs(g_E13)))

# ES14 中：在家用電熱水壺量度 l_v
Pk14, dm14, t14 = 2200, 0.150, 3.0
l14s = Pk14 * t14 * 60 / dm14
Q.append(sq(2,
    r'學生在家中把一個標示「220 V，2200 W」的電熱水壺放在廚房磅上。水沸騰後，他打開壺蓋讓水繼續沸騰（電熱水壺不會自動關掉），3.0 min 內磅的讀數減少了 0.150 kg。',
    r'At home, a student places an electric kettle marked “220 V, 2200 W” on a kitchen scale. After the water boils, he opens the lid and lets the water keep boiling (the kettle does not switch off by itself). In 3.0 min, the reading of the scale decreases by 0.150 kg.',
    [P(2, 3, r'求水的汽化比潛熱。', r'Find the specific latent heat of vaporization of water.',
       r'$l_v=\dfrac{Pt}{m}=\dfrac{2200\times3.0\times60}{0.150}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(l14s),
       r'$l_v=\dfrac{Pt}{m}=\dfrac{2200\times3.0\times60}{0.150}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(l14s), '1M+1A'),
     P(1, 2, r'結果比標準值大。除了能量散失外，再提出一個可能原因。', r'The result is larger than the standard value. Apart from energy loss, suggest one other possible reason.',
       r'電熱水壺的實際功率可能小於標示的 2200 W（例如電源電壓低於 220 V）。(1)', r'The actual power of the kettle may be less than the rated 2200 W (e.g. the mains voltage is below 220 V). (1)', '1'),
     P(1, 2, r'為甚麼要打開壺蓋？', r'Why should the lid be opened?',
       r'讓水汽離開；若蓋上，部分水汽會在蓋內凝結並流回壺中，使量得的質量減少偏小。(1)', r'To let the steam escape; with the lid on, some steam condenses on the lid and runs back, so the measured decrease in mass is too small. (1)', '1')]))

# ES15 中：比較兩名學生的結果
mA15, mB15, E15 = 0.0188, 0.0214, 50000
lA15, lB15 = E15 / mA15, E15 / mB15
rows15_zh = [['學生', '焦耳計記錄的能量 / J', '天平讀數的減少 / kg', '燒杯'], ['甲', '50 000', '%.4f' % mA15, '沒有包裹'], ['乙', '50 000', '%.4f' % mB15, '用棉花包裹']]
rows15_en = [['Student', 'energy recorded / J', 'decrease in reading / kg', 'beaker'], ['X', '50 000', '%.4f' % mA15, 'not wrapped'], ['Y', '50 000', '%.4f' % mB15, 'wrapped in cotton wool']]
Q.append(sq(2,
    r'兩名學生用相同的加熱器量度水的汽化比潛熱，水沸騰後才開始記錄。他們的數據如下表。',
    r'Two students measure the specific latent heat of vaporization of water with identical heaters, starting the recording after the water boils. Their data are shown in the table.',
    [P(2, 3, r'分別計算兩名學生求得的 $l_v$。', r'Calculate the value of $l_v$ obtained by each student.',
       r'甲：$\dfrac{50\,000}{%.4f}=%s$ J kg$^{-1}$ (1A)\\乙：$\dfrac{50\,000}{%.4f}=%s$ J kg$^{-1}$ (1A)' % (mA15, sci(lA15), mB15, sci(lB15)),
       r'X: $\dfrac{50\,000}{%.4f}=%s$ J kg$^{-1}$ (1A)\\Y: $\dfrac{50\,000}{%.4f}=%s$ J kg$^{-1}$ (1A)' % (mA15, sci(lA15), mB15, sci(lB15)), '1A+1A'),
     P(2, 3, r'哪名學生的結果較接近標準值 $2.26\times10^{6}$ J kg$^{-1}$？解釋為何如此。', r'Whose result is closer to the standard value of $2.26\times10^{6}$ J kg$^{-1}$? Explain why.',
       r'乙。(1)\\包裹燒杯減少能量散失到周圍，較多能量用來汽化水，所以汽化的水較多，結果較接近標準值。(1)',
       r'Y. (1)\\Wrapping reduces the energy lost to the surroundings, so more energy is used to vaporize water; more water is vaporized and the result is closer to the standard value. (1)', '1+1')],
    **tfigs(rows15_zh, rows15_en, [1.2, 3.6, 3.4, 2.4], [1.6, 3.4, 4.0, 3.8])))

# ES16 難：逆向求時間
P16, r16 = 40, 8.0 / 5   # 對照組 5 min 收集 8.0 g → 1.6 g/min
target16 = 50.0
rate16 = P16 * 60 / LF * 1000 + r16   # g/min
t16 = target16 / rate16
Q.append(sq(3,
    r'在漏斗實驗中，對照組在 5.0 min 內收集到 8.0 g 的熔水。實驗組加熱器的功率是 40 W。學生想在實驗組收集到 50.0 g 的熔水時才停止。' + GIVEN_F_ZH,
    r'In the funnel experiment, the control set collects 8.0 g of melted water in 5.0 min. The heater in the experimental set has a power of 40 W. The student wants to stop when 50.0 g of melted water has been collected from the experimental set. ' + GIVEN_F_EN,
    [P(1, 2, r'求每分鐘由周圍能量熔化的冰的質量。', r'Find the mass of ice melted per minute by energy from the surroundings.',
       r'$\dfrac{8.0}{5.0}=1.6$ g min$^{-1}$ (1A)', r'$\dfrac{8.0}{5.0}=1.6$ g min$^{-1}$ (1A)', '1A'),
     P(2, 3, r'求每分鐘由加熱器熔化的冰的質量。', r'Find the mass of ice melted per minute by the heater.',
       r'$\dfrac{40\times60}{3.34\times10^{5}}$ (1M)\\$=%s$ kg $=%s$ g (1A)' % (sci(P16 * 60 / LF), sf(P16 * 60 / LF * 1000)),
       r'$\dfrac{40\times60}{3.34\times10^{5}}$ (1M)\\$=%s$ kg $=%s$ g (1A)' % (sci(P16 * 60 / LF), sf(P16 * 60 / LF * 1000)), '1M+1A'),
     P(2, 3, r'實驗組要用多少時間才收集到 50.0 g 的熔水？', r'How long does it take for the experimental set to collect 50.0 g of melted water?',
       r'每分鐘共熔化 $%s+1.6=%s$ g (1M)\\$t=\dfrac{50.0}{%s}=%s$ min (1A)' % (sf(P16 * 60 / LF * 1000), sf(rate16), sf(rate16), sf(t16, 2)),
       r'Total melted per minute $=%s+1.6=%s$ g (1M)\\$t=\dfrac{50.0}{%s}=%s$ min (1A)' % (sf(P16 * 60 / LF * 1000), sf(rate16), sf(rate16), sf(t16, 2)), '1M+1A')]))

# ES17 難：蓋子令結果偏差
Q.append(sq(3,
    r'在量度水的汽化比潛熱的實驗中，學生用一個完全密封的蓋子蓋着燒杯（只留一個小孔讓電線穿過），以減少能量散失。他發現蓋的底面積聚了很多水點，並不斷滴回水中。',
    r'In an experiment to measure the specific latent heat of vaporization of water, a student covers the beaker with a tight lid (with only a small hole for the wires) to reduce energy loss. He notices that many droplets form on the underside of the lid and keep dripping back into the water.',
    [P(1, 2, r'蓋底的水點是怎樣形成的？', r'How do the droplets under the lid form?',
       r'水汽碰到較冷的蓋，凝結成水點。(1)', r'Steam meets the cooler lid and condenses into droplets. (1)', '1'),
     P(2, 3, r'這會令求得的 $l_v$ 偏大還是偏小？解釋你的答案。', r'Will this make the value of $l_v$ obtained too large or too small? Explain your answer.',
       r'偏大。(1)\\滴回的水沒有離開燒杯，天平讀數的減少比真正汽化的水少，$l_v=\dfrac{E}{\Delta m}$ 中 $\Delta m$ 偏小。(1)',
       r'Too large. (1)\\The water dripping back does not leave the beaker, so the decrease in the balance reading is less than the mass actually vaporized; $\Delta m$ in $l_v=\dfrac{E}{\Delta m}$ is too small. (1)', '1+1'),
     P(2, 3, r'建議如何改良，使既能減少能量散失，又不會出現上述問題。', r'Suggest how to improve the set-up so that energy loss is reduced without this problem.',
       r'不用密封的蓋，改用棉花等絕熱物料包裹燒杯的側面及底部，(1)\\讓水汽可自由離開燒杯頂部。(1)', r'Do not use a tight lid; instead wrap the sides and bottom of the beaker with insulating material such as cotton wool, (1)\\so that steam can escape freely from the top. (1)', '1+1')],
    **figs(fig_balance, lid=True)))

# ES18 中：溫度計顯示沸騰
P18, t18s, dm18s = 300, 5.0, 0.0395
l18s = P18 * t18s * 60 / dm18s
Q.append(sq(2,
    r'學生用圖示的裝置量度水的汽化比潛熱，並用溫度計監察水溫。加熱器的功率是 300 W。',
    r'A student uses the set-up shown to measure the specific latent heat of vaporization of water, using a thermometer to monitor the water temperature. The power of the heater is 300 W.',
    [P(1, 2, r'學生怎樣從溫度計得知可以開始記錄？', r'How can the student tell from the thermometer when to start recording?',
       r'溫度計讀數升至沸點（約 100 °C）後保持不變。(1)', r'The thermometer reading rises to the boiling point (about 100 °C) and then stays constant. (1)', '1'),
     P(2, 3, r'水沸騰時加熱器仍不斷供給能量，為甚麼水溫保持不變？', r'Why does the water temperature stay constant while the heater keeps supplying energy during boiling?',
       r'能量用來使水分子克服彼此間的吸引力而分開（增加分子勢能），(1)\\分子的平均動能不變，所以溫度不變。(1)',
       r'The energy is used to separate water molecules against their mutual attraction (increasing their potential energy), (1)\\while the average kinetic energy of the molecules stays the same, so the temperature is constant. (1)', '1+1'),
     P(2, 3, r'開始記錄後 5.0 min 內，天平讀數減少了 39.5 g。求水的汽化比潛熱。', r'In the 5.0 min after recording starts, the balance reading decreases by 39.5 g. Find the specific latent heat of vaporization of water.',
       r'$l_v=\dfrac{300\times5.0\times60}{0.0395}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(l18s), r'$l_v=\dfrac{300\times5.0\times60}{0.0395}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(l18s), '1M+1A')],
    **figs(fig_balance, thermo=True)))

# ES19 中：表列累積熔水質量
P19 = 55
tt19 = [2, 4, 6, 8]
m1_19 = [round(P19 * 120 * k / LF * 1000 + 1.3 * 2 * k, 1) for k in (1, 2, 3, 4)]
m2_19 = [round(1.3 * 2 * k, 1) for k in (1, 2, 3, 4)]
rate19 = ((m1_19[-1] - m2_19[-1])) / 8
l19 = P19 * 60 / (rate19 / 1000)
rows19_zh = [['$t$ / min'] + [str(x) for x in tt19], ['$m_1$ / g'] + ['%.1f' % x for x in m1_19], ['$m_2$ / g'] + ['%.1f' % x for x in m2_19]]
rows19_en = rows19_zh
Q.append(sq(2,
    r'在漏斗實驗中，實驗組加熱器的功率是 55 W。學生在 $t=0$ 開始收集熔水，並記錄實驗組及對照組燒杯內熔水的質量 $m_1$ 和 $m_2$，結果如下表。',
    r'In the funnel experiment, the heater in the experimental set has a power of 55 W. The student starts collecting melted water at $t=0$ and records the masses $m_1$ and $m_2$ of melted water in the experimental and control beakers, as shown in the table.',
    [P(2, 3, r'求每分鐘由加熱器熔化的冰的質量。', r'Find the mass of ice melted per minute by the heater.',
       r'8 min 內加熱器熔化 $%.1f-%.1f=%s$ g (1M)\\每分鐘 $=%s$ g (1A)' % (m1_19[-1], m2_19[-1], sf(m1_19[-1] - m2_19[-1]), sf(rate19)),
       r'In 8 min the heater melts $%.1f-%.1f=%s$ g (1M)\\per minute $=%s$ g (1A)' % (m1_19[-1], m2_19[-1], sf(m1_19[-1] - m2_19[-1]), sf(rate19)), '1M+1A'),
     P(2, 3, r'求冰的熔解比潛熱。', r'Find the specific latent heat of fusion of ice.',
       r'$l_f=\dfrac{55\times60}{%s\times10^{-3}}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % (sf(rate19), sci(l19)),
       r'$l_f=\dfrac{55\times60}{%s\times10^{-3}}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % (sf(rate19), sci(l19)), '1M+1A'),
     P(1, 2, r'為甚麼 $m_2$ 隨時間均勻增加？', r'Why does $m_2$ increase uniformly with time?',
       r'周圍的溫度大致不變，冰從周圍吸收能量的速率恆定。(1)', r'The surroundings stay at roughly the same temperature, so the ice gains energy from them at a constant rate. (1)', '1')],
    **tfigs(rows19_zh, rows19_en, [1.8, 1.4, 1.4, 1.4, 1.4])))

# ES20 中：結果偏大的原因與改善
E20, m20a, m20b = 21000, 0.0645, 0.0081
l20 = E20 / (m20a - m20b)
pc20 = (l20 - LF) / LF * 100
Q.append(sq(2,
    r'學生用漏斗裝置（設有對照組）量度冰的熔解比潛熱。焦耳計記錄到 21 000 J，實驗組及對照組分別收集到 0.0645 kg 及 0.0081 kg 的熔水。',
    r'A student measures the specific latent heat of fusion of ice using the funnel set-up (with a control set). The joulemeter records 21 000 J, and 0.0645 kg and 0.0081 kg of melted water are collected from the experimental and control sets.',
    [P(2, 3, r'求冰的熔解比潛熱，並計算它比標準值 $3.34\times10^{5}$ J kg$^{-1}$ 大了百分之幾。', r'Find the specific latent heat of fusion of ice, and calculate the percentage by which it exceeds the standard value of $3.34\times10^{5}$ J kg$^{-1}$.',
       r'$l_f=\dfrac{21\,000}{0.0645-0.0081}=%s$ J kg$^{-1}$ (1A)\\百分比 $=\dfrac{%s-3.34}{3.34}\times100\%%\approx%s\%%$ (1A)' % (sci(l20), sf(l20 / 1e5), sf(pc20, 2)),
       r'$l_f=\dfrac{21\,000}{0.0645-0.0081}=%s$ J kg$^{-1}$ (1A)\\percentage $=\dfrac{%s-3.34}{3.34}\times100\%%\approx%s\%%$ (1A)' % (sci(l20), sf(l20 / 1e5), sf(pc20, 2)), '1A+1A'),
     P(2, 3, r'提出兩個令結果偏大的可能原因。', r'Suggest two possible reasons why the result is too large.',
       r'任何兩項：(1)+(1)\\加熱器部分露出冰面，能量散失到空氣；熔水殘留在碎冰之間或漏斗內；開始記錄時冰仍低於 0 °C；加熱器的能量部分用來加熱漏斗。',
       r'Any two: (1)+(1)\\part of the heater is exposed and energy is lost to the air; melted water is trapped in the ice or funnel; the ice is still below 0 °C when recording starts; some heater energy warms the funnel.', '1+1')]))

# =====================================================================
#  exp：S 短計算（13 題）
# =====================================================================
T = 'exp'

# S1 易
Es1a, Es1b, ms1a, ms1b = 1200, 19800, 0.0623, 0.0068
ls1 = (Es1b - Es1a) / (ms1a - ms1b)
Q.append(s(1, 2, 3,
    r'在量度冰的熔解比潛熱的實驗中，焦耳計的讀數由 1200 J 增至 19 800 J。實驗組和對照組分別收集到 0.0623 kg 和 0.0068 kg 的熔水。求冰的熔解比潛熱。',
    r'In an experiment to measure the specific latent heat of fusion of ice, the joulemeter reading increases from 1200 J to 19 800 J. 0.0623 kg and 0.0068 kg of melted water are collected from the experimental and control sets. Find the specific latent heat of fusion of ice.',
    r'$l_f=\dfrac{19\,800-1200}{0.0623-0.0068}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(ls1),
    r'$l_f=\dfrac{19\,800-1200}{0.0623-0.0068}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(ls1)))

# S2 易
Ps2, ts2, ms2a, ms2b = 36, 7.5, 54.6, 6.0
ls2 = Ps2 * ts2 * 60 / ((ms2a - ms2b) / 1000)
Q.append(s(1, 2, 3,
    r'在漏斗實驗中，一個 36 W 的加熱器開動了 7.5 min。實驗組收集到 54.6 g 的熔水，對照組收集到 6.0 g。求冰的熔解比潛熱。',
    r'In the funnel experiment, a 36 W heater is switched on for 7.5 min. 54.6 g of melted water is collected from the experimental set and 6.0 g from the control set. Find the specific latent heat of fusion of ice.',
    r'$E=36\times7.5\times60=%d$ J，$m=54.6-6.0=48.6$ g (1M)\\$l_f=\dfrac{%d}{0.0486}=%s$ J kg$^{-1}$ (1A)' % (Ps2 * ts2 * 60, Ps2 * ts2 * 60, sci(ls2)),
    r'$E=36\times7.5\times60=%d$ J, $m=54.6-6.0=48.6$ g (1M)\\$l_f=\dfrac{%d}{0.0486}=%s$ J kg$^{-1}$ (1A)' % (Ps2 * ts2 * 60, Ps2 * ts2 * 60, sci(ls2))))

# S3 易
Ps3, ts3, ms3 = 250, 6.0, 0.0405
ls3 = Ps3 * ts3 * 60 / ms3
Q.append(s(1, 2, 3,
    r'一個 250 W 的浸沒式加熱器放在沸騰中的水內。在 6.0 min 內，電子天平的讀數減少了 0.0405 kg。求水的汽化比潛熱。',
    r'A 250 W immersion heater is placed in boiling water. In 6.0 min, the reading of the electronic balance decreases by 0.0405 kg. Find the specific latent heat of vaporization of water.',
    r'$l_v=\dfrac{Pt}{m}=\dfrac{250\times6.0\times60}{0.0405}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(ls3),
    r'$l_v=\dfrac{Pt}{m}=\dfrac{250\times6.0\times60}{0.0405}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(ls3)))

# S4 中：加熱器功率
Ps4, ts4, ms4 = 41.4, 12.0, 13.2
Es4 = Ps4 * ts4 * 60
ls4 = Es4 / (ms4 / 1000)
Q.append(s(2, 3, 4,
    r'一個功率為 41.4 W 的浸沒式加熱器放在沸騰中的水內。加熱 12.0 min 後，有 13.2 g 的水汽化。求水的汽化比潛熱。',
    r'An immersion heater of power 41.4 W is placed in boiling water. After 12.0 min of heating, 13.2 g of water has vaporized. Find the specific latent heat of vaporization of water.',
    r'$E=Pt=41.4\times(12.0\times60)=%s$ J (1M)\\$l_v=\dfrac{%s}{0.0132}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % (sf(Es4, 4), sf(Es4, 4), sci(ls4)),
    r'$E=Pt=41.4\times(12.0\times60)=%s$ J (1M)\\$l_v=\dfrac{%s}{0.0132}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % (sf(Es4, 4), sf(Es4, 4), sci(ls4))))

# S5 中：由數據求加熱器功率
ts5, ms5a, ms5b = 4.0, 42.5, 5.3
Ps5 = (ms5a - ms5b) / 1000 * LF / (ts5 * 60)
Q.append(s(2, 2, 3,
    r'在漏斗實驗中，加熱器開動了 4.0 min。實驗組收集到 42.5 g 的熔水，對照組收集到 5.3 g。假設冰的熔解比潛熱為 $3.34\times10^{5}$ J kg$^{-1}$，估算加熱器的功率。',
    r'In the funnel experiment, the heater is switched on for 4.0 min. 42.5 g of melted water is collected from the experimental set and 5.3 g from the control set. Taking the specific latent heat of fusion of ice as $3.34\times10^{5}$ J kg$^{-1}$, estimate the power of the heater.',
    r'$Pt=(m_1-m_2)l_f$：$P\times240=0.0372\times3.34\times10^{5}$ (1M)\\$P=%s$ W (1A)' % sf(Ps5),
    r'$Pt=(m_1-m_2)l_f$: $P\times240=0.0372\times3.34\times10^{5}$ (1M)\\$P=%s$ W (1A)' % sf(Ps5)))

# S6 中：求對照組熔水質量
Ps6, ts6, ms6a = 45, 300, 0.0480
ms6b = ms6a - Ps6 * ts6 / LF
Q.append(s(2, 2, 3,
    r'在漏斗實驗中，一個 45 W 的加熱器開動了 300 s，實驗組收集到 0.0480 kg 的熔水。假設加熱器的能量全部用來熔化冰，對照組應收集到多少熔水？' + GIVEN_F_ZH,
    r'In the funnel experiment, a 45 W heater is switched on for 300 s and 0.0480 kg of melted water is collected from the experimental set. Assuming all the energy from the heater is used to melt ice, how much melted water should be collected from the control set? ' + GIVEN_F_EN,
    r'加熱器熔化 $\dfrac{45\times300}{3.34\times10^{5}}=%s$ kg (1M)\\$m_2=0.0480-%s=%s$ kg (1A)' % (sf(Ps6 * ts6 / LF), sf(Ps6 * ts6 / LF), sf(ms6b, 2)),
    r'The heater melts $\dfrac{45\times300}{3.34\times10^{5}}=%s$ kg (1M)\\$m_2=0.0480-%s=%s$ kg (1A)' % (sf(Ps6 * ts6 / LF), sf(Ps6 * ts6 / LF), sf(ms6b, 2))))

# S7 難：混合法
mw7s, Ti7s, Tf7s, mi7s = 0.150, 35.0, 16.0, 0.0278
Qw7s = mw7s * CW * (Ti7s - Tf7s)
l7ss = (Qw7s - mi7s * CW * Tf7s) / mi7s
Q.append(s(3, 3, 4,
    r'把 0.0278 kg、0 °C 的已抹乾冰塊放入發泡膠杯內 0.150 kg、35.0 °C 的水中。冰全部熔化後，末溫為 16.0 °C。假設沒有能量與周圍交換，杯的熱容量可忽略。求冰的熔解比潛熱。' + GIVEN_C_ZH,
    r'0.0278 kg of dried ice at 0 °C is put into 0.150 kg of water at 35.0 °C in a polystyrene cup. After all the ice has melted, the final temperature is 16.0 °C. Assume no energy is exchanged with the surroundings and the heat capacity of the cup is negligible. Find the specific latent heat of fusion of ice. ' + GIVEN_C_EN,
    r'水放出 $0.150\times4200\times19.0=%s$ J (1M)\\$0.0278\,l_f+0.0278\times4200\times16.0=%s$ (1M)\\$l_f=%s$ J kg$^{-1}$ (1A)' % (sf(Qw7s, 4), sf(Qw7s, 4), sci(l7ss)),
    r'Energy given out by the water $=0.150\times4200\times19.0=%s$ J (1M)\\$0.0278\,l_f+0.0278\times4200\times16.0=%s$ (1M)\\$l_f=%s$ J kg$^{-1}$ (1A)' % (sf(Qw7s, 4), sf(Qw7s, 4), sci(l7ss))))

# S8 易：天平讀數（g）
Es8, r8a, r8b = 63000, 612.4, 584.6
ls8 = Es8 / ((r8a - r8b) / 1000)
Q.append(s(1, 2, 3,
    r'在量度水的汽化比潛熱的實驗中，水沸騰後，焦耳計記錄到 63 000 J，期間天平讀數由 612.4 g 減至 584.6 g。求水的汽化比潛熱。',
    r'In an experiment to measure the specific latent heat of vaporization of water, after the water boils, the joulemeter records 63 000 J while the balance reading decreases from 612.4 g to 584.6 g. Find the specific latent heat of vaporization of water.',
    r'$m=612.4-584.6=27.8$ g $=0.0278$ kg (1M)\\$l_v=\dfrac{63\,000}{0.0278}=%s$ J kg$^{-1}$ (1A)' % sci(ls8),
    r'$m=612.4-584.6=27.8$ g $=0.0278$ kg (1M)\\$l_v=\dfrac{63\,000}{0.0278}=%s$ J kg$^{-1}$ (1A)' % sci(ls8)))

# S9 難：雙功率法（漏斗，沒有對照組）
P9a, P9b, t9s = 60, 30, 300
amb9 = 6.5   # g，周圍熔化
m9as = round(P9a * t9s / LF * 1000 + amb9, 1)
m9bs = round(P9b * t9s / LF * 1000 + amb9, 1)
l9s = (P9a - P9b) * t9s / ((m9as - m9bs) / 1000)
Q.append(s(3, 3, 4,
    r'學生沒有設對照組，而是用同一漏斗裝置做兩次實驗，每次 300 s，環境相同。加熱器功率為 60 W 時收集到 %.1f g 的熔水，功率為 30 W 時收集到 %.1f g。假設兩次由周圍熔化的冰相同，求冰的熔解比潛熱。' % (m9as, m9bs),
    r'Instead of using a control set, a student does the funnel experiment twice with the same set-up, for 300 s each time, in the same surroundings. With a 60 W heater, %.1f g of melted water is collected; with a 30 W heater, %.1f g is collected. Assuming the ice melted by the surroundings is the same in both runs, find the specific latent heat of fusion of ice.' % (m9as, m9bs),
    r'$60\times300=(m_1-m_0)l_f$，$30\times300=(m_2-m_0)l_f$（$m_0$ 為周圍熔化的冰）(1M)\\相減：$(60-30)\times300=(%.1f-%.1f)\times10^{-3}\,l_f$ (1M)\\$l_f=%s$ J kg$^{-1}$ (1A)' % (m9as, m9bs, sci(l9s)),
    r'$60\times300=(m_1-m_0)l_f$, $30\times300=(m_2-m_0)l_f$ ($m_0$ = ice melted by the surroundings) (1M)\\Subtracting: $(60-30)\times300=(%.1f-%.1f)\times10^{-3}\,l_f$ (1M)\\$l_f=%s$ J kg$^{-1}$ (1A)' % (m9as, m9bs, sci(l9s))))

# S10 中：百分誤差
Es10, ms10 = 54000, 0.0226
ls10 = Es10 / ms10
pc10 = (ls10 - LV) / LV * 100
Q.append(s(2, 2, 3,
    r'學生量度水的汽化比潛熱，焦耳計記錄到 54 000 J，期間有 0.0226 kg 的水汽化。求他的結果比標準值 $2.26\times10^{6}$ J kg$^{-1}$ 大了百分之幾。',
    r'A student measures the specific latent heat of vaporization of water. The joulemeter records 54 000 J while 0.0226 kg of water is vaporized. By what percentage is his result larger than the standard value of $2.26\times10^{6}$ J kg$^{-1}$?',
    r'$l_v=\dfrac{54\,000}{0.0226}=%s$ J kg$^{-1}$ (1M)\\百分比 $=\dfrac{%s-2.26}{2.26}\times100\%%=%s\%%$ (1A)' % (sci(ls10), sf(ls10 / 1e6), sf(pc10, 2)),
    r'$l_v=\dfrac{54\,000}{0.0226}=%s$ J kg$^{-1}$ (1M)\\percentage $=\dfrac{%s-2.26}{2.26}\times100\%%=%s\%%$ (1A)' % (sci(ls10), sf(ls10 / 1e6), sf(pc10, 2))))

# S11 中：散失的能量
Ps11, ts11, ms11 = 400, 300, 0.0480
lost11 = Ps11 * ts11 - ms11 * LV
Q.append(s(2, 2, 3,
    r'一個 400 W 的加熱器把沸騰中的水再加熱 300 s，有 0.0480 kg 的水汽化。假設水的汽化比潛熱為 $2.26\times10^{6}$ J kg$^{-1}$，求這段時間內散失到周圍的能量。',
    r'A 400 W heater heats boiling water for a further 300 s, and 0.0480 kg of water is vaporized. Taking the specific latent heat of vaporization of water as $2.26\times10^{6}$ J kg$^{-1}$, find the energy lost to the surroundings in this time.',
    r'供給 $400\times300=120\,000$ J；用來汽化 $0.0480\times2.26\times10^{6}=%s$ J (1M)\\散失 $=120\,000-%s=%s$ J (1A)' % (sf(ms11 * LV, 4), sf(ms11 * LV, 4), sf(lost11, 3)),
    r'Supplied $400\times300=120\,000$ J; used for vaporization $=0.0480\times2.26\times10^{6}=%s$ J (1M)\\Lost $=120\,000-%s=%s$ J (1A)' % (sf(ms11 * LV, 4), sf(ms11 * LV, 4), sf(lost11, 3))))

# S12 難：通入蒸汽
mw12s, Ti12s, Tf12s, ms12s = 0.300, 15.0, 38.0, 0.0112
Qw12s = mw12s * CW * (Tf12s - Ti12s)
l12s = (Qw12s - ms12s * CW * (100 - Tf12s)) / ms12s
Q.append(s(3, 3, 4,
    r'把 100 °C 的水汽通入 0.300 kg、15.0 °C 的水中，直至水溫升至 38.0 °C，水的質量增加了 0.0112 kg。假設沒有能量散失，容器吸收的能量可忽略。求水的汽化比潛熱。' + GIVEN_C_ZH,
    r'Steam at 100 °C is passed into 0.300 kg of water at 15.0 °C until the water temperature reaches 38.0 °C. The mass of water increases by 0.0112 kg. Assume no energy is lost and the energy absorbed by the container is negligible. Find the specific latent heat of vaporization of water. ' + GIVEN_C_EN,
    r'水吸收 $0.300\times4200\times23.0=%s$ J (1M)\\$0.0112\,l_v+0.0112\times4200\times(100-38.0)=%s$ (1M)\\$l_v=%s$ J kg$^{-1}$ (1A)' % (sf(Qw12s, 4), sf(Qw12s, 4), sci(l12s)),
    r'Energy absorbed by the water $=0.300\times4200\times23.0=%s$ J (1M)\\$0.0112\,l_v+0.0112\times4200\times(100-38.0)=%s$ (1M)\\$l_v=%s$ J kg$^{-1}$ (1A)' % (sf(Qw12s, 4), sf(Qw12s, 4), sci(l12s))))

# S13 中：預測天平讀數下降速率
Ps13, h13 = 400, 40
r13 = (Ps13 - h13) * 60 / LV
Q.append(s(2, 2, 3,
    r'一個 400 W 的加熱器放在沸騰中的水內，水以 40 W 的速率把能量散失到周圍。求電子天平的讀數每分鐘減少多少克。' + GIVEN_V_ZH,
    r'A 400 W heater is placed in boiling water, which loses energy to the surroundings at a rate of 40 W. Find the decrease in the reading of the electronic balance per minute, in grams. ' + GIVEN_V_EN,
    r'用來汽化的能量每分鐘 $=(400-40)\times60=21\,600$ J (1M)\\$m=\dfrac{21\,600}{2.26\times10^{6}}=%s$ kg $=%s$ g (1A)' % (sci(r13), sf(r13 * 1000)),
    r'Energy used for vaporization per minute $=(400-40)\times60=21\,600$ J (1M)\\$m=\dfrac{21\,600}{2.26\times10^{6}}=%s$ kg $=%s$ g (1A)' % (sci(r13), sf(r13 * 1000))))

# =====================================================================
#  latent：比潛熱 —— MC（17 題）
# =====================================================================
T = 'latent'

# L1 易：定義
Q.append(mc(1,
    r'一物質的熔解比潛熱是指',
    r'The specific latent heat of fusion of a substance is',
    ('使 1 kg 該物質在熔點由固態變為液態而溫度不變所需的能量。', 'the energy needed to change 1 kg of the substance from solid to liquid at its melting point without a change in temperature.'),
    [('使 1 kg 該物質的溫度上升 1 °C 所需的能量。', 'the energy needed to raise the temperature of 1 kg of the substance by 1 °C.'),
     ('使該物質全部熔化所需的能量。', 'the energy needed to melt all of the substance.'),
     ('使 1 kg 該物質由液態變為氣態而溫度不變所需的能量。', 'the energy needed to change 1 kg of the substance from liquid to gas without a change in temperature.')],
    r'比潛熱是「每 kg」在物態改變時（溫度不變）吸收或放出的能量。升溫 1 °C 所需能量是比熱容量；「全部熔化所需能量」沒有指明每 kg，是潛熱而非比潛熱；液態變氣態是汽化比潛熱。',
    r'Specific latent heat is the energy absorbed or released per kg during a change of state at constant temperature. Energy per kg per °C is specific heat capacity; “energy to melt all of it” is not per kg, so it is latent heat, not specific latent heat; liquid to gas refers to vaporization.'))

# L2 易：單位
Q.append(mc(1,
    r'以下哪一個是比潛熱的單位？',
    r'Which of the following is the unit of specific latent heat?',
    r'J kg$^{-1}$', [r'J kg$^{-1}$ °C$^{-1}$', r'J °C$^{-1}$', r'J kg'],
    r'由 $Q=ml$，$l=\dfrac{Q}{m}$，單位是 J kg$^{-1}$。J kg$^{-1}$ °C$^{-1}$ 是比熱容量的單位；J °C$^{-1}$ 是熱容量的單位。',
    r'From $Q=ml$, $l=\dfrac{Q}{m}$, so the unit is J kg$^{-1}$. J kg$^{-1}$ °C$^{-1}$ is the unit of specific heat capacity; J °C$^{-1}$ is the unit of heat capacity.'))

# L3 易：熔化 250 g 冰
Q3 = 0.250 * LF
Q.append(mc(1,
    r'把 250 g、0 °C 的冰全部熔化成 0 °C 的水，需要多少能量？' + GIVEN_F_ZH,
    r'How much energy is needed to melt 250 g of ice at 0 °C completely into water at 0 °C? ' + GIVEN_F_EN,
    J(Q3), [J(250 * LF), J(0.250 * LV), J(LF / 250)],
    r'$Q=ml_f=0.250\times3.34\times10^{5}=%s$ J。$%s$ J：質量沒有由 g 換算成 kg；$%s$ J：誤用水的汽化比潛熱；$%s$ J：把 $l_f$ 除以質量。' % (sci(Q3), sci(250 * LF), sci(0.250 * LV), sci(LF / 250)),
    r'$Q=ml_f=0.250\times3.34\times10^{5}=%s$ J. $%s$ J: mass not converted from g to kg; $%s$ J: the latent heat of vaporization used; $%s$ J: $l_f$ divided by the mass.' % (sci(Q3), sci(250 * LF), sci(0.250 * LV), sci(LF / 250))))

# L4 易：30 g 水汽凝結
Q4 = 0.030 * LV
Q.append(mc(1,
    r'30 g、100 °C 的水汽凝結成 100 °C 的水，放出多少能量？' + GIVEN_V_ZH,
    r'How much energy is released when 30 g of steam at 100 °C condenses into water at 100 °C? ' + GIVEN_V_EN,
    J(Q4), [J(30 * LV), J(Q4 + 0.030 * CW * 100), J(0.030 * LF)],
    r'$Q=ml_v=0.030\times2.26\times10^{6}=%s$ J。$%s$ J：質量沒有換算成 kg；$%s$ J：誤加了 $mc\Delta T$，但凝結時溫度保持 100 °C；$%s$ J：誤用冰的熔解比潛熱。' % (sci(Q4), sci(30 * LV), sci(Q4 + 0.030 * CW * 100), sci(0.030 * LF)),
    r'$Q=ml_v=0.030\times2.26\times10^{6}=%s$ J. $%s$ J: mass not converted to kg; $%s$ J: $mc\Delta T$ added wrongly, but the temperature stays at 100 °C during condensation; $%s$ J: the latent heat of fusion of ice used.' % (sci(Q4), sci(30 * LV), sci(Q4 + 0.030 * CW * 100), sci(0.030 * LF))))

# L5 易：吸收潛熱的過程
Q.append(mc(1,
    r'在以下哪一個過程中，物質吸收潛熱而溫度保持不變？',
    r'In which of the following processes does a substance absorb latent heat while its temperature stays constant?',
    ('冰在 0 °C 熔解', 'ice melting at 0 °C'),
    [('水在 0 °C 凝固', 'water freezing at 0 °C'),
     ('水汽在 100 °C 凝結', 'steam condensing at 100 °C'),
     ('水由 80 °C 冷卻至 20 °C', 'water cooling from 80 °C to 20 °C')],
    r'熔解和汽化時物質吸收潛熱；凝固和凝結時放出潛熱。水冷卻時溫度改變，不涉及潛熱。',
    r'A substance absorbs latent heat when melting or vaporizing and releases it when freezing or condensing. Water cooling changes temperature and involves no latent heat.'))

# L6 易：電熱水壺 2 min 煲走的水
m6l = 1500 * 120 / LV
Q.append(mc(1,
    r'一個 1500 W 的電熱水壺內的水已沸騰，壺沒有自動關掉，水繼續沸騰 2.0 min。假設沒有能量損失，有多少水汽化？' + GIVEN_V_ZH,
    r'The water in a 1500 W electric kettle is already boiling. The kettle does not switch off and the water keeps boiling for 2.0 min. Assuming no energy loss, what mass of water is vaporized? ' + GIVEN_V_EN,
    '%s kg' % sf(m6l), ['%s kg' % sf(1500 * 2 / LV), '%s kg' % sf(1500 * 120 / LF), '%s kg' % sf(LV / (1500 * 120))],
    r'$m=\dfrac{Pt}{l_v}=\dfrac{1500\times120}{2.26\times10^{6}}=%s$ kg。$%s$ kg：時間沒有換算成秒；$%s$ kg：誤用冰的熔解比潛熱；$%s$ kg：把算式倒轉。' % (sf(m6l), sf(1500 * 2 / LV), sf(1500 * 120 / LF), sf(LV / (1500 * 120))),
    r'$m=\dfrac{Pt}{l_v}=\dfrac{1500\times120}{2.26\times10^{6}}=%s$ kg. $%s$ kg: time not converted to seconds; $%s$ kg: the latent heat of fusion of ice used; $%s$ kg: the expression inverted.' % (sf(m6l), sf(1500 * 2 / LV), sf(1500 * 120 / LF), sf(LV / (1500 * 120)))))

# L7 易：鉛
l7 = 1250 / 0.050
Q.append(mc(1,
    r'熔化 50 g 已在熔點的鉛需要 1250 J 的能量。鉛的熔解比潛熱是多少？',
    r'1250 J of energy is needed to melt 50 g of lead already at its melting point. What is the specific latent heat of fusion of lead?',
    Jk(l7, 2), [r'25 J kg$^{-1}$', Jk(1250 * 0.050, 2), Jk(0.050 / 1250, 2)],
    r'$l_f=\dfrac{Q}{m}=\dfrac{1250}{0.050}=%s$ J kg$^{-1}$。25：質量沒有換算成 kg；$%s$：把能量乘以質量；$%s$：把算式倒轉。' % (sci(l7, 2), sci(1250 * 0.050, 2), sci(0.050 / 1250, 2)),
    r'$l_f=\dfrac{Q}{m}=\dfrac{1250}{0.050}=%s$ J kg$^{-1}$. 25: mass not converted to kg; $%s$: energy multiplied by mass; $%s$: the expression inverted.' % (sci(l7, 2), sci(1250 * 0.050, 2), sci(0.050 / 1250, 2))))

# L8 中：汽化與「熔化＋加熱」能量之比
r8 = LV / (LF + CW * 100)
Q.append(mc(2,
    r'把 1 kg、0 °C 的冰熔化，再把所得的水加熱至 100 °C，共需要能量 $E_1$；把 1 kg、100 °C 的水全部變成 100 °C 的水汽需要能量 $E_2$。$\dfrac{E_2}{E_1}$ 約是多少？' + r'（冰的熔解比潛熱 $=3.34\times10^{5}$ J kg$^{-1}$，水的汽化比潛熱 $=2.26\times10^{6}$ J kg$^{-1}$，水的比熱容量 $=4200$ J kg$^{-1}$ °C$^{-1}$）',
    r'Energy $E_1$ is needed to melt 1 kg of ice at 0 °C and then heat the water to 100 °C, and energy $E_2$ is needed to change 1 kg of water at 100 °C completely into steam at 100 °C. What is $\dfrac{E_2}{E_1}$ approximately? ' + r'(Specific latent heat of fusion of ice $=3.34\times10^{5}$ J kg$^{-1}$; specific latent heat of vaporization of water $=2.26\times10^{6}$ J kg$^{-1}$; specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$)',
    sf(r8), [sf(1 / r8), sf(LV / LF), sf(LV / (CW * 100))],
    r'$E_1=3.34\times10^{5}+4200\times100=%s$ J；$\dfrac{E_2}{E_1}=\dfrac{2.26\times10^{6}}{%s}=%s$。%s：把比例倒轉；%s：漏了把水由 0 °C 加熱至 100 °C 的能量；%s：漏了熔化冰的能量。' % (sci(LF + CW * 100), sci(LF + CW * 100), sf(r8), sf(1 / r8), sf(LV / LF), sf(LV / (CW * 100))),
    r'$E_1=3.34\times10^{5}+4200\times100=%s$ J; $\dfrac{E_2}{E_1}=\dfrac{2.26\times10^{6}}{%s}=%s$. %s: ratio inverted; %s: the energy to heat the water from 0 °C to 100 °C left out; %s: the energy to melt the ice left out.' % (sci(LF + CW * 100), sci(LF + CW * 100), sf(r8), sf(1 / r8), sf(LV / LF), sf(LV / (CW * 100)))))

# L9 中：判斷題
c9l, w9l = sts('13', ['1', '12', '23'])
Q.append(mc(2,
    r'以下哪些關於比潛熱的敍述是正確的？\\(1) 冰熔解時吸收的能量用來增加水分子的勢能。\\(2) 水沸騰時繼續吸收能量，所以溫度繼續上升。\\(3) 水的汽化比潛熱大於冰的熔解比潛熱。',
    r'Which of the following statements about specific latent heat is/are correct?\\(1) The energy absorbed when ice melts is used to increase the potential energy of the water molecules.\\(2) Water keeps absorbing energy when it boils, so its temperature keeps rising.\\(3) The specific latent heat of vaporization of water is greater than the specific latent heat of fusion of ice.',
    c9l, w9l,
    r'(1) 正確：熔解時分子的平均動能不變，能量用來增加勢能。(2) 錯誤：沸騰時溫度保持不變。(3) 正確：$2.26\times10^{6}>3.34\times10^{5}$，汽化時分子要分得很開，所需能量多得多。',
    r'(1) Correct: the average kinetic energy is unchanged during melting, so the energy increases potential energy. (2) Wrong: the temperature stays constant during boiling. (3) Correct: $2.26\times10^{6}>3.34\times10^{5}$; molecules must be separated much further during vaporization, needing far more energy.'))

# L10 中：固體 X
l10 = 120 * 300 / 0.40
Q.append(mc(2,
    r'0.40 kg 的固體 X 已在熔點。用一個 120 W 的加熱器加熱，5.0 min 後 X 剛好全部熔化。假設沒有能量損失，X 的熔解比潛熱是多少？',
    r'0.40 kg of solid X is already at its melting point. It is heated by a 120 W heater and has just melted completely after 5.0 min. Assuming no energy loss, what is the specific latent heat of fusion of X?',
    Jk(l10, 2), [Jk(120 * 5 / 0.40, 2), Jk(120 * 300 * 0.40, 2), r'90 J kg$^{-1}$'],
    r'$l_f=\dfrac{Pt}{m}=\dfrac{120\times300}{0.40}=%s$ J kg$^{-1}$。$%s$：時間沒有換算成秒；$%s$：把能量乘以質量；90：質量誤用 400（以為單位是 g）。' % (sci(l10, 2), sci(120 * 5 / 0.40, 2), sci(120 * 300 * 0.40, 2)),
    r'$l_f=\dfrac{Pt}{m}=\dfrac{120\times300}{0.40}=%s$ J kg$^{-1}$. $%s$: time not converted to seconds; $%s$: energy multiplied by mass; 90: mass taken as 400 (as if in g).' % (sci(l10, 2), sci(120 * 5 / 0.40, 2), sci(120 * 300 * 0.40, 2))))

# L11 中：冰格
t11 = 0.50 * LF / 150
Q.append(mc(2,
    r'冰格以 150 W 的速率從 0.50 kg、0 °C 的水中抽走能量。水全部凝固成 0 °C 的冰需時多久？' + GIVEN_F_ZH,
    r'A freezer removes energy from 0.50 kg of water at 0 °C at a rate of 150 W. How long does it take for all the water to freeze into ice at 0 °C? ' + GIVEN_F_EN,
    '%s min' % sf(t11 / 60), ['%s min' % sf(t11), '%s min' % sf(0.50 * LV / 150 / 60), '%s min' % sf(500 * LF / 150 / 60)],
    r'$t=\dfrac{ml_f}{P}=\dfrac{0.50\times3.34\times10^{5}}{150}=%s$ s $=%s$ min。$%s$ min：秒數沒有換算成分鐘；$%s$ min：誤用汽化比潛熱；$%s$ min：質量誤用 500。' % (sf(t11), sf(t11 / 60), sf(t11), sf(0.50 * LV / 150 / 60), sf(500 * LF / 150 / 60)),
    r'$t=\dfrac{ml_f}{P}=\dfrac{0.50\times3.34\times10^{5}}{150}=%s$ s $=%s$ min. $%s$ min: seconds not converted to minutes; $%s$ min: the latent heat of vaporization used; $%s$ min: mass taken as 500.' % (sf(t11), sf(t11 / 60), sf(t11), sf(0.50 * LV / 150 / 60), sf(500 * LF / 150 / 60))))


# L12 中：E–m 線圖
def g_Em(L):
    return graph(0, 60, 5, 0, 12, 1, r'$m$ / g', r'$E$ / kJ',
                 [([(0, 0), (60, 12)], 'thick', None, None, None)], c=0.45, xt=2, yt=2)


l12l = 12000 / 0.060
Q.append(mc(2,
    r'學生把某固體加熱至熔點，然後量度熔化不同質量 $m$ 的固體所需的能量 $E$，得出圖示的線圖。該固體的熔解比潛熱是多少？',
    r'A student heats a solid to its melting point and then measures the energy $E$ needed to melt different masses $m$ of it. The graph shown is obtained. What is the specific latent heat of fusion of the solid?',
    Jk(l12l, 2), [Jk(200, 2), Jk(0.060 / 12000, 2), Jk(12000 * 1000 / 0.060, 2)],
    r'斜率 $=\dfrac{12\times10^{3}\ \text{J}}{0.060\ \text{kg}}=%s$ J kg$^{-1}$，即 $l_f$。$2.0\times10^{2}$：質量沒有由 g 換算成 kg；$%s$：取了斜率的倒數；$%s$：kJ 換算成 J 時多乘了 1000。' % (sci(l12l, 2), sci(0.060 / 12000, 2), sci(12000 * 1000 / 0.060, 2)),
    r'Slope $=\dfrac{12\times10^{3}\ \text{J}}{0.060\ \text{kg}}=%s$ J kg$^{-1}$, which is $l_f$. $2.0\times10^{2}$: mass not converted from g to kg; $%s$: reciprocal of the slope taken; $%s$: multiplied by 1000 once too often.' % (sci(l12l, 2), sci(0.060 / 12000, 2), sci(12000 * 1000 / 0.060, 2)),
    **figs(g_Em)))

# L13 中：酒精蒸發
Q13 = 0.0040 * 8.5e5
Q.append(mc(2,
    r'打針前護士用酒精棉抹皮膚，有 4.0 g 酒精從皮膚蒸發。酒精的汽化比潛熱是 $8.5\times10^{5}$ J kg$^{-1}$。酒精蒸發時從皮膚及周圍吸收了多少能量？',
    r'Before an injection, a nurse wipes the skin with an alcohol swab and 4.0 g of alcohol evaporates from the skin. The specific latent heat of vaporization of alcohol is $8.5\times10^{5}$ J kg$^{-1}$. How much energy does the alcohol absorb from the skin and surroundings as it evaporates?',
    '3400 J', [J(4.0 * 8.5e5, 2), '9040 J', '213 J'],
    r'$Q=ml=0.0040\times8.5\times10^{5}=3400$ J。$3.4\times10^{6}$ J：質量沒有換算成 kg；9040 J：誤用水的汽化比潛熱；213 J：把 $l$ 除以 4000。',
    r'$Q=ml=0.0040\times8.5\times10^{5}=3400$ J. $3.4\times10^{6}$ J: mass not converted to kg; 9040 J: the latent heat of vaporization of water used; 213 J: $l$ divided by 4000.'))

# L14 中：800 W 煲乾 0.20 kg
t14 = 0.20 * LV / 800
Q.append(mc(2,
    r'鍋內有 0.20 kg、100 °C 的水。一個 800 W 的電爐把水加熱，假設能量全部傳給水，要多久才可把水全部煲乾？' + GIVEN_V_ZH,
    r'A pot contains 0.20 kg of water at 100 °C. An 800 W hotplate heats the water. Assuming all the energy goes to the water, how long does it take to boil all the water away? ' + GIVEN_V_EN,
    '%s min' % sf(t14 / 60, 2), ['%s min' % sf(t14, 3), '%s min' % sf(0.20 * LF / 800 / 60, 2), '%s min' % sf(200 * LV / 800 / 60, 2)],
    r'$t=\dfrac{ml_v}{P}=\dfrac{0.20\times2.26\times10^{6}}{800}=%s$ s $=%s$ min。%s min：秒沒有換算成分鐘；%s min：誤用冰的熔解比潛熱；%s min：質量誤用 200。' % (sf(t14), sf(t14 / 60, 2), sf(t14, 3), sf(0.20 * LF / 800 / 60, 2), sf(200 * LV / 800 / 60, 2)),
    r'$t=\dfrac{ml_v}{P}=\dfrac{0.20\times2.26\times10^{6}}{800}=%s$ s $=%s$ min. %s min: seconds not converted to minutes; %s min: the latent heat of fusion of ice used; %s min: mass taken as 200.' % (sf(t14), sf(t14 / 60, 2), sf(t14, 3), sf(0.20 * LF / 800 / 60, 2), sf(200 * LV / 800 / 60, 2))))

# L15 中：熔 0.50 kg 冰的能量可汽化多少水
m15l = 0.50 * LF / LV
Q.append(mc(2,
    r'把 0.50 kg、0 °C 的冰熔化成 0 °C 的水所需的能量，可把多少質量 100 °C 的水變成 100 °C 的水汽？（冰的熔解比潛熱 $=3.34\times10^{5}$ J kg$^{-1}$，水的汽化比潛熱 $=2.26\times10^{6}$ J kg$^{-1}$）',
    r'The energy needed to melt 0.50 kg of ice at 0 °C into water at 0 °C could change what mass of water at 100 °C into steam at 100 °C? (Specific latent heat of fusion of ice $=3.34\times10^{5}$ J kg$^{-1}$; specific latent heat of vaporization of water $=2.26\times10^{6}$ J kg$^{-1}$)',
    '%s kg' % sf(m15l), ['%s kg' % sf(0.50 * LV / LF), '0.50 kg', '%s kg' % sf(m15l * 10)],
    r'$0.50\times3.34\times10^{5}=m\times2.26\times10^{6}$，$m=%s$ kg。%s kg：把兩個比潛熱的位置倒轉；0.50 kg：以為質量相同便需相同能量；%s kg：次方計錯。' % (sf(m15l), sf(0.50 * LV / LF), sf(m15l * 10)),
    r'$0.50\times3.34\times10^{5}=m\times2.26\times10^{6}$, so $m=%s$ kg. %s kg: the two latent heats swapped; 0.50 kg: assumed equal masses need equal energy; %s kg: powers of ten mishandled.' % (sf(m15l), sf(0.50 * LV / LF), sf(m15l * 10))))

# L16 難：由汽化質量求散失功率
P16l, t16l, m16l = 200, 600, 0.0480
useful16 = m16l * LV / t16l
lost16 = P16l - useful16
Q.append(mc(3,
    r'一個 200 W 的加熱器放在沸騰中的水內。10 min 內，電子天平的讀數減少了 48.0 g。水以多大的速率把能量散失到周圍？' + GIVEN_V_ZH,
    r'A 200 W heater is placed in boiling water. In 10 min, the reading of the electronic balance decreases by 48.0 g. At what rate does the water lose energy to the surroundings? ' + GIVEN_V_EN,
    '%s W' % sf(lost16, 2), ['%s W' % sf(useful16), '%s W' % sf(P16l + useful16), '%s W' % sf(P16l - m16l * LF / t16l)],
    r'用來汽化的功率 $=\dfrac{ml_v}{t}=\dfrac{0.0480\times2.26\times10^{6}}{600}=%s$ W；散失 $=200-%s=%s$ W。%s W 是用來汽化的功率；%s W：把兩者相加；%s W：誤用冰的熔解比潛熱。' % (sf(useful16), sf(useful16), sf(lost16, 2), sf(useful16), sf(P16l + useful16), sf(P16l - m16l * LF / t16l)),
    r'Power used for vaporization $=\dfrac{ml_v}{t}=\dfrac{0.0480\times2.26\times10^{6}}{600}=%s$ W; power lost $=200-%s=%s$ W. %s W is the power used for vaporization; %s W: the two added; %s W: the latent heat of fusion of ice used wrongly.' % (sf(useful16), sf(useful16), sf(lost16, 2), sf(useful16), sf(P16l + useful16), sf(P16l - m16l * LF / t16l))))

# L17 難：寒冷環境中的算式
Q.append(mc(3,
    r'一塊質量為 $m$ 的固體已在熔點，它的熔點高於室溫。用功率為 $P$ 的加熱器加熱，經過時間 $t$ 後固體剛好全部熔化。在此期間，固體以恆定速率 $h$ 把能量散失到周圍。固體的熔解比潛熱是',
    r'A solid of mass $m$ is already at its melting point, which is above room temperature. It is heated by a heater of power $P$ and has just melted completely after time $t$. During this time, the solid loses energy to the surroundings at a constant rate $h$. The specific latent heat of fusion of the solid is',
    r'$\dfrac{(P-h)t}{m}$', [r'$\dfrac{(P+h)t}{m}$', r'$\dfrac{Pt}{m}$', r'$\dfrac{P-h}{mt}$'],
    r'用來熔化固體的能量 $=Pt-ht=(P-h)t=ml_f$，所以 $l_f=\dfrac{(P-h)t}{m}$。$(P+h)$ 適用於從周圍吸收能量的情況；$\dfrac{Pt}{m}$ 忽略了散失；$\dfrac{P-h}{mt}$ 把時間放錯位置。',
    r'Energy used to melt the solid $=Pt-ht=(P-h)t=ml_f$, so $l_f=\dfrac{(P-h)t}{m}$. $(P+h)$ applies when energy is gained from the surroundings; $\dfrac{Pt}{m}$ ignores the loss; $\dfrac{P-h}{mt}$ puts time in the wrong place.'))

# =====================================================================
#  latent：SQ（10 題）
# =====================================================================

# LS1 易：冰格
Els1 = 0.30 * LF
tls1 = Els1 / 60
Q.append(sq(1,
    r'冰格內有一盤 0.30 kg、0 °C 的水。冰格以 60 W 的速率從水中抽走能量。' + GIVEN_F_ZH,
    r'A tray of 0.30 kg of water at 0 °C is placed in a freezer. The freezer removes energy from the water at a rate of 60 W. ' + GIVEN_F_EN,
    [P(2, 2, r'要把水全部凝固成 0 °C 的冰，需要從水中抽走多少能量？', r'How much energy must be removed from the water to freeze it all into ice at 0 °C?',
       r'$Q=ml_f=0.30\times3.34\times10^{5}$ (1M)\\$=%s$ J (1A)' % sci(Els1), r'$Q=ml_f=0.30\times3.34\times10^{5}$ (1M)\\$=%s$ J (1A)' % sci(Els1), '1M+1A'),
     P(2, 2, r'需時多少分鐘？', r'How many minutes does this take?',
       r'$t=\dfrac{%s}{60}=%s$ s (1M)\\$=%s$ min (1A)' % (sci(Els1), sf(tls1), sf(tls1 / 60)),
       r'$t=\dfrac{%s}{60}=%s$ s (1M)\\$=%s$ min (1A)' % (sci(Els1), sf(tls1), sf(tls1 / 60)), '1M+1A')]))

# LS2 易：電熱水壺沒有關掉
mls2 = 2000 * 180 / LV
Q.append(sq(1,
    r'一個 2000 W 的電熱水壺內的水沸騰後，自動關掉的裝置失靈，水繼續沸騰了 3.0 min。假設沒有能量損失。' + GIVEN_V_ZH,
    r'After the water in a 2000 W electric kettle boils, the automatic switch fails and the water keeps boiling for another 3.0 min. Assume no energy loss. ' + GIVEN_V_EN,
    [P(2, 3, r'求在這 3.0 min 內汽化的水的質量。', r'Find the mass of water vaporized in these 3.0 min.',
       r'$m=\dfrac{Pt}{l_v}=\dfrac{2000\times180}{2.26\times10^{6}}$ (1M)\\$=%s$ kg (1A)' % sf(mls2), r'$m=\dfrac{Pt}{l_v}=\dfrac{2000\times180}{2.26\times10^{6}}$ (1M)\\$=%s$ kg (1A)' % sf(mls2), '1M+1A'),
     P(1, 2, r'在這段時間內，壺內水的溫度怎樣變化？', r'How does the temperature of the water in the kettle change during this time?',
       r'保持在沸點（約 100 °C）不變。(1)', r'It stays constant at the boiling point (about 100 °C). (1)', '1')]))

# LS3 易：找出計算錯誤
wrong3 = 45 * CW * 100 + 45 * LV
right3 = 0.045 * LV
Q.append(sq(1,
    r'一名學生要計算把 45 g、100 °C 的水全部變成 100 °C 的水汽所需的能量。他的算式如下：\\$Q=mc\Delta T+ml_v=45\times4200\times100+45\times2.26\times10^{6}=%s$ J' % sci(wrong3) + r'\\' + GIVEN_C_ZH + GIVEN_V_ZH,
    r'A student wants to calculate the energy needed to change 45 g of water at 100 °C completely into steam at 100 °C. His working is:\\$Q=mc\Delta T+ml_v=45\times4200\times100+45\times2.26\times10^{6}=%s$ J' % sci(wrong3) + r'\\' + GIVEN_C_EN + ' ' + GIVEN_V_EN,
    [P(2, 3, r'指出他的兩個錯誤。', r'Point out his two mistakes.',
       r'質量沒有由 g 換算成 kg。(1)\\水已在 100 °C，汽化時溫度不變，不應加入 $mc\Delta T$ 一項。(1)',
       r'The mass is not converted from g to kg. (1)\\The water is already at 100 °C and its temperature does not change during vaporization, so the $mc\Delta T$ term should not be included. (1)', '1+1'),
     P(1, 2, r'求所需的正確能量。', r'Find the correct energy needed.',
       r'$Q=0.045\times2.26\times10^{6}=%s$ J (1A)' % sci(right3), r'$Q=0.045\times2.26\times10^{6}=%s$ J (1A)' % sci(right3), '1A')]))

# LS4 中：熔解與汽化比較
E4a, E4b = 0.20 * LF, 0.20 * LV
Q.append(sq(2,
    r'比較以下兩個過程：(I) 0.20 kg、0 °C 的冰熔化成 0 °C 的水；(II) 0.20 kg、100 °C 的水變成 100 °C 的水汽。（冰的熔解比潛熱 $=3.34\times10^{5}$ J kg$^{-1}$，水的汽化比潛熱 $=2.26\times10^{6}$ J kg$^{-1}$）',
    r'Compare the two processes: (I) 0.20 kg of ice at 0 °C melts into water at 0 °C; (II) 0.20 kg of water at 100 °C changes into steam at 100 °C. (Specific latent heat of fusion of ice $=3.34\times10^{5}$ J kg$^{-1}$; specific latent heat of vaporization of water $=2.26\times10^{6}$ J kg$^{-1}$)',
    [P(2, 3, r'分別求兩個過程所需的能量。', r'Find the energy needed in each process.',
       r'(I) $0.20\times3.34\times10^{5}=%s$ J (1A)\\(II) $0.20\times2.26\times10^{6}=%s$ J (1A)' % (sci(E4a), sci(E4b)),
       r'(I) $0.20\times3.34\times10^{5}=%s$ J (1A)\\(II) $0.20\times2.26\times10^{6}=%s$ J (1A)' % (sci(E4a), sci(E4b)), '1A+1A'),
     P(2, 3, r'以分子運動論解釋為何 (II) 所需的能量比 (I) 多得多。', r'Using the kinetic theory, explain why process (II) needs much more energy than process (I).',
       r'熔解時分子只需稍為分開，仍彼此靠近；汽化時分子要完全克服彼此間的吸引力而分得很開，(1)\\所以分子勢能的增加多得多（汽化時還要推開大氣做功）。(1)',
       r'In melting, the molecules separate only slightly and stay close together; in vaporization they must overcome their mutual attraction completely and become far apart, (1)\\so the increase in molecular potential energy is much larger (work is also done pushing back the atmosphere). (1)', '1+1')]))

# LS5 中：辨認液體
P5, t5, dm5 = 50, 240, 0.0104
l5l = P5 * t5 / dm5
rows5_zh = [['液體', '汽化比潛熱 / J kg$^{-1}$'], ['水', r'$2.26\times10^{6}$'], ['甲醇', r'$1.10\times10^{6}$'], ['乙醇', r'$8.5\times10^{5}$'], ['丙酮', r'$5.2\times10^{5}$']]
rows5_en = [['liquid', 'specific latent heat of vaporization / J kg$^{-1}$'], ['water', r'$2.26\times10^{6}$'], ['methanol', r'$1.10\times10^{6}$'], ['ethanol', r'$8.5\times10^{5}$'], ['propanone', r'$5.2\times10^{5}$']]
Q.append(sq(2,
    r'實驗室有一瓶無標籤的液體，它是下表其中一種。學生把液體加熱至沸騰，再用一個 50 W 的加熱器加熱 4.0 min，期間有 10.4 g 液體汽化。',
    r'A laboratory bottle of unlabelled liquid is one of those in the table. A student heats the liquid to boiling and then heats it with a 50 W heater for 4.0 min, during which 10.4 g of the liquid is vaporized.',
    [P(2, 3, r'求液體的汽化比潛熱。', r'Find the specific latent heat of vaporization of the liquid.',
       r'$l_v=\dfrac{50\times240}{0.0104}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(l5l), r'$l_v=\dfrac{50\times240}{0.0104}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(l5l), '1M+1A'),
     P(1, 1, r'這液體最可能是甚麼？', r'What is the liquid most likely to be?', r'甲醇 (1)', r'methanol (1)', '1'),
     P(1, 2, r'所得的數值比表中的數值稍大。提出一個原因。', r'The value obtained is slightly larger than the value in the table. Suggest one reason.',
       r'部分能量散失到周圍，汽化的液體較少。(1)', r'Some energy is lost to the surroundings, so less liquid is vaporized. (1)', '1')],
    **tfigs(rows5_zh, rows5_en, [1.6, 4.2], [2.0, 6.6])))


# LS6 中：鍋內餘下的水–時間
def g_pot(L):
    return graph(0, 10, 1, 1.00, 1.60, 0.05, r'$t$ / min', r'$m$ / kg',
                 [([(0, 1.50), (10, 1.20)], 'thick', None, None, None)], c=0.5, xt=1, yt=2, yfmt='%.1f')


rate6 = 0.030
use6 = rate6 * LV / 60
Q.append(sq(2,
    r'一個電磁爐以 1200 W 的功率把鍋內的水加熱至沸騰後繼續加熱。線圖顯示水沸騰後，鍋內餘下的水的質量 $m$ 隨時間 $t$ 的變化。' + GIVEN_V_ZH,
    r'An induction cooker with a power of 1200 W heats the water in a pot to boiling and keeps heating it. The graph shows how the mass $m$ of water left in the pot varies with time $t$ after the water boils. ' + GIVEN_V_EN,
    [P(1, 2, r'由線圖求每分鐘汽化的水的質量。', r'Using the graph, find the mass of water vaporized per minute.',
       r'$\dfrac{1.50-1.20}{10}=0.030$ kg min$^{-1}$ (1A)', r'$\dfrac{1.50-1.20}{10}=0.030$ kg min$^{-1}$ (1A)', '1A'),
     P(1, 2, r'若以相同速率繼續沸騰，由 $t=10$ min 起再過多久水會全部煲乾？', r'If boiling continues at the same rate, how much longer after $t=10$ min will it take for all the water to boil away?',
       r'$\dfrac{1.20}{0.030}=40$ min (1A)', r'$\dfrac{1.20}{0.030}=40$ min (1A)', '1A'),
     P(2, 3, r'求傳給水而用來汽化的功率，並由此求散失到周圍的功率。', r'Find the power used to vaporize the water, and hence the power lost to the surroundings.',
       r'$\dfrac{0.030\times2.26\times10^{6}}{60}=%s$ W (1A)\\散失 $=1200-%s=%s$ W (1A)' % (sf(use6), sf(use6), sf(1200 - use6, 2)),
       r'$\dfrac{0.030\times2.26\times10^{6}}{60}=%s$ W (1A)\\Lost $=1200-%s=%s$ W (1A)' % (sf(use6), sf(use6), sf(1200 - use6, 2)), '1A+1A')],
    **figs(g_pot)))

# LS7 中：不同質量的熔化時間
P7l = 25
ms7 = [20, 40, 60]
ts7 = [96, 190, 288]
ls7 = [P7l * t / (m / 1000) for m, t in zip(ms7, ts7)]
mean7 = sum(ls7) / 3
t7pred = 0.090 * mean7 / P7l
rows7_zh = [['固體質量 / g', '20', '40', '60'], ['熔化所需時間 / s', '96', '190', '288']]
rows7_en = [['mass of solid / g', '20', '40', '60'], ['time to melt / s', '96', '190', '288']]
Q.append(sq(2,
    r'學生用同一個 25 W 的加熱器，分別熔化不同質量、已在熔點的某固體，記錄完全熔化所需的時間，結果如下表。假設沒有能量損失。',
    r'A student uses the same 25 W heater to melt different masses of a solid already at its melting point, and records the time needed to melt each completely. The results are shown in the table. Assume no energy loss.',
    [P(1, 2, r'根據表中數據，熔化所需時間與質量有甚麼關係？', r'According to the data, how is the time needed related to the mass?',
       r'時間與質量（大致）成正比。(1)', r'The time is (approximately) directly proportional to the mass. (1)', '1'),
     P(2, 3, r'以三組數據的平均值求該固體的熔解比潛熱。', r'Using the mean of the three sets of data, find the specific latent heat of fusion of the solid.',
       r'$l_f=\dfrac{Pt}{m}$：$%s$、$%s$、$%s$ J kg$^{-1}$ (1M)\\平均 $=%s$ J kg$^{-1}$ (1A)' % (sci(ls7[0]), sci(ls7[1]), sci(ls7[2]), sci(mean7)),
       r'$l_f=\dfrac{Pt}{m}$: $%s$, $%s$, $%s$ J kg$^{-1}$ (1M)\\mean $=%s$ J kg$^{-1}$ (1A)' % (sci(ls7[0]), sci(ls7[1]), sci(ls7[2]), sci(mean7)), '1M+1A'),
     P(1, 2, r'估算熔化 90 g 該固體所需的時間。', r'Estimate the time needed to melt 90 g of the solid.',
       r'$t=\dfrac{0.090\times%s}{25}\approx%s$ s (1A)' % (sci(mean7), sf(t7pred, 2)), r'$t=\dfrac{0.090\times%s}{25}\approx%s$ s (1A)' % (sci(mean7), sf(t7pred, 2)), '1A')],
    **tfigs(rows7_zh, rows7_en, [3.2, 1.2, 1.2, 1.2], [3.4, 1.2, 1.2, 1.2])))


# LS8 中：萘的冷卻曲線
def f8(t):
    if t <= 3:
        return 80 + 15 * (math.exp(-t / 1.2) - math.exp(-3 / 1.2)) / (1 - math.exp(-3 / 1.2))
    if t <= 7:
        return 80
    return 80 - 20 * (1 - math.exp(-(t - 7) / 2.5)) / (1 - math.exp(-5 / 2.5))


def g_naph(L):
    pts = [(i * 0.1, f8(i * 0.1)) for i in range(0, 31)] + [(7, 80)] + [(7 + i * 0.1, f8(7 + i * 0.1)) for i in range(1, 51)]
    return graph(0, 12, 1, 50, 100, 5, r'$t$ / min', r'$\theta$ / °C', [(pts, 'thick', None, None, None)], c=0.45, xt=1, yt=2)


l8l = 30 * 240 / 0.050
Q.append(sq(2,
    r'一支試管內有 0.050 kg 液態萘，放在空氣中冷卻，其冷卻曲線如圖。假設萘以恆定的 30 W 速率把能量散失到周圍。',
    r'A test tube containing 0.050 kg of liquid naphthalene is left to cool in air. Its cooling curve is shown. Assume the naphthalene loses energy to the surroundings at a constant rate of 30 W.',
    [P(2, 3, r'溫度保持在 80 °C 期間，萘仍不斷散失能量。為甚麼溫度不下降？', r'While the temperature stays at 80 °C, the naphthalene keeps losing energy. Why does its temperature not fall?',
       r'萘正在凝固，分子靠近並放出潛熱（勢能減少），(1)\\分子的平均動能不變，所以溫度不變。(1)', r'The naphthalene is solidifying; the molecules move closer and release latent heat (potential energy decreases), (1)\\while their average kinetic energy is unchanged, so the temperature is constant. (1)', '1+1'),
     P(2, 3, r'由線圖求萘的熔解比潛熱。', r'Using the graph, find the specific latent heat of fusion of naphthalene.',
       r'凝固歷時 $7-3=4$ min $=240$ s；$l_f=\dfrac{30\times240}{0.050}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(l8l),
       r'Solidifying lasts $7-3=4$ min $=240$ s; $l_f=\dfrac{30\times240}{0.050}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(l8l), '1M+1A')],
    **figs(g_naph)))

# LS9 難：兩個功率求 h 及 l
m9l = 0.060
Q.append(sq(3,
    r'固體 X 的熔點是 80 °C。兩份各 0.060 kg、已在熔點的 X，分別用 50 W 和 100 W 的加熱器熔化，所需時間分別為 450 s 和 200 s。兩次實驗中，X 都以相同的恆定速率 $h$ 把能量散失到周圍。',
    r'The melting point of solid X is 80 °C. Two samples of X, each of mass 0.060 kg and already at the melting point, are melted with a 50 W heater and a 100 W heater, taking 450 s and 200 s respectively. In both runs, X loses energy to the surroundings at the same constant rate $h$.',
    [P(1, 2, r'若沒有能量散失，兩次所需時間之比應為多少？', r'If there were no energy loss, what should the ratio of the two times be?',
       r'$t_{50}:t_{100}=2:1$ (1A)', r'$t_{50}:t_{100}=2:1$ (1A)', '1A'),
     P(3, 4, r'求 $h$。', r'Find $h$.',
       r'$(50-h)\times450=ml_f=(100-h)\times200$ (1M)\\$22\,500-450h=20\,000-200h$ (1M)\\$h=10$ W (1A)', r'$(50-h)\times450=ml_f=(100-h)\times200$ (1M)\\$22\,500-450h=20\,000-200h$ (1M)\\$h=10$ W (1A)', '1M+1M+1A'),
     P(2, 3, r'求 X 的熔解比潛熱。', r'Find the specific latent heat of fusion of X.',
       r'$l_f=\dfrac{(50-10)\times450}{0.060}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(40 * 450 / m9l, 2), r'$l_f=\dfrac{(50-10)\times450}{0.060}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(40 * 450 / m9l, 2), '1M+1A')]))
assert abs((50 - 10) * 450 - (100 - 10) * 200) < 1e-9


# LS10 難：E–m 線圖有截距
def g_Em2(L):
    pts = [(10, 3.4), (20, 5.1), (30, 6.4), (40, 8.1), (50, 9.4)]
    return graph(0, 60, 5, 0, 12, 1, r'$m$ / g', r'$E$ / kJ',
                 [([(0, 2.0), (60, 11.0)], 'thick', None, None, None)], c=0.45, xt=2, yt=2,
                 dots=[(x, y, None, None) for x, y in pts])


sl10 = (8.0 - 2.0) * 1000 / 0.040
Q.append(sq(3,
    r'學生把一個加熱器放入一杯已在熔點的固態蠟中，開動加熱器並用焦耳計記錄能量 $E$，再量度不同時刻已熔化的蠟的質量 $m$。圖示 $E$ 對 $m$ 的線圖及最佳擬合直線。',
    r'A student puts a heater into a cup of solid wax already at its melting point, switches it on and records the energy $E$ with a joulemeter, measuring the mass $m$ of wax melted at different times. The graph shows $E$ against $m$ with the best-fit line.',
    [P(2, 3, r'由直線的斜率求蠟的熔解比潛熱。', r'Find the specific latent heat of fusion of the wax from the slope of the line.',
       r'斜率 $=\dfrac{(8.0-2.0)\times10^{3}}{0.040-0}$ (1M)\\$l_f=%s$ J kg$^{-1}$ (1A)' % sci(sl10, 2),
       r'Slope $=\dfrac{(8.0-2.0)\times10^{3}}{0.040-0}$ (1M)\\$l_f=%s$ J kg$^{-1}$ (1A)' % sci(sl10, 2), '1M+1A'),
     P(2, 3, r'直線沒有通過原點。截距代表甚麼？提出一個可能原因。', r'The line does not pass through the origin. What does the intercept represent? Suggest a possible reason.',
       r'截距（約 2.0 kJ）是蠟開始熔化前已供給但沒有用來熔化蠟的能量。(1)\\例如用來加熱加熱器本身及杯，或加熱器附近的蠟稍高於熔點。(1)',
       r'The intercept (about 2.0 kJ) is energy supplied before any wax melts that is not used for melting. (1)\\For example, it heats the heater itself and the cup, or the wax near the heater is warmed slightly above its melting point. (1)', '1+1'),
     P(1, 2, r'為甚麼用斜率而不用某一點的 $\dfrac{E}{m}$ 求 $l_f$？', r'Why is the slope used instead of $\dfrac{E}{m}$ at one point to find $l_f$?',
       r'斜率不受截距（固定的額外能量）影響；用 $\dfrac{E}{m}$ 會令結果偏大。(1)', r'The slope is not affected by the intercept (the fixed extra energy); using $\dfrac{E}{m}$ would give a value that is too large. (1)', '1')],
    **figs(g_Em2)))

# =====================================================================
#  latent：S 短計算（7 題）
# =====================================================================

Q.append(s(1, 2, 3,
    r'把 120 g、0 °C 的冰全部熔化成 0 °C 的水，需要多少能量？' + GIVEN_F_ZH,
    r'How much energy is needed to melt 120 g of ice at 0 °C completely into water at 0 °C? ' + GIVEN_F_EN,
    r'$Q=ml_f=0.120\times3.34\times10^{5}$ (1M)\\$=%s$ J (1A)' % sci(0.120 * LF),
    r'$Q=ml_f=0.120\times3.34\times10^{5}$ (1M)\\$=%s$ J (1A)' % sci(0.120 * LF)))

tS2 = 0.35 * LV / 2400
Q.append(s(1, 2, 3,
    r'一個 2.4 kW 的電爐把 0.35 kg、100 °C 的水全部變成水汽。假設能量全部傳給水，需時多久？' + GIVEN_V_ZH,
    r'A 2.4 kW hotplate changes 0.35 kg of water at 100 °C completely into steam. Assuming all the energy goes to the water, how long does this take? ' + GIVEN_V_EN,
    r'$t=\dfrac{ml_v}{P}=\dfrac{0.35\times2.26\times10^{6}}{2400}$ (1M)\\$=%s$ s（約 %s min）(1A)' % (sf(tS2), sf(tS2 / 60, 2)),
    r'$t=\dfrac{ml_v}{P}=\dfrac{0.35\times2.26\times10^{6}}{2400}$ (1M)\\$=%s$ s (about %s min) (1A)' % (sf(tS2), sf(tS2 / 60, 2))))

lS3 = 90 * 4.5 * 60 / 0.180
Q.append(s(1, 2, 3,
    r'0.180 kg 的固體 Y 已在熔點，用一個 90 W 的加熱器加熱 4.5 min 後剛好全部熔化。假設沒有能量損失，求 Y 的熔解比潛熱。',
    r'0.180 kg of solid Y is already at its melting point. It has just melted completely after being heated by a 90 W heater for 4.5 min. Assuming no energy loss, find the specific latent heat of fusion of Y.',
    r'$l_f=\dfrac{Pt}{m}=\dfrac{90\times4.5\times60}{0.180}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(lS3),
    r'$l_f=\dfrac{Pt}{m}=\dfrac{90\times4.5\times60}{0.180}$ (1M)\\$=%s$ J kg$^{-1}$ (1A)' % sci(lS3)))

mS4 = 5.0e4 / LF
Q.append(s(1, 2, 3,
    r'$5.0\times10^{4}$ J 的能量最多可把多少克 0 °C 的冰熔化成 0 °C 的水？' + GIVEN_F_ZH,
    r'What is the maximum mass of ice at 0 °C, in grams, that $5.0\times10^{4}$ J of energy can melt into water at 0 °C? ' + GIVEN_F_EN,
    r'$m=\dfrac{Q}{l_f}=\dfrac{5.0\times10^{4}}{3.34\times10^{5}}=%s$ kg (1M)\\$=%s$ g (1A)' % (sf(mS4), sf(mS4 * 1000)),
    r'$m=\dfrac{Q}{l_f}=\dfrac{5.0\times10^{4}}{3.34\times10^{5}}=%s$ kg (1M)\\$=%s$ g (1A)' % (sf(mS4), sf(mS4 * 1000))))

mS5 = 0.85 * 1800 * 240 / LV
Q.append(s(2, 2, 3,
    r'一個 1800 W 的電熱水壺只有 85\% 的電能傳給水。壺內的水沸騰後繼續加熱 4.0 min，有多少水汽化？' + GIVEN_V_ZH,
    r'Only 85\% of the electrical energy of an 1800 W electric kettle is transferred to the water. After the water boils, it is heated for another 4.0 min. What mass of water is vaporized? ' + GIVEN_V_EN,
    r'傳給水的能量 $=0.85\times1800\times240=%s$ J (1M)\\$m=\dfrac{%s}{2.26\times10^{6}}=%s$ kg (1A)' % (sf(0.85 * 1800 * 240, 4), sf(0.85 * 1800 * 240, 4), sf(mS5)),
    r'Energy to the water $=0.85\times1800\times240=%s$ J (1M)\\$m=\dfrac{%s}{2.26\times10^{6}}=%s$ kg (1A)' % (sf(0.85 * 1800 * 240, 4), sf(0.85 * 1800 * 240, 4), sf(mS5))))

tS6 = 0.45 * LF / 90
Q.append(s(2, 2, 3,
    r'冰格以 90 W 的速率從 0.45 kg、0 °C 的水中抽走能量。水全部凝固成 0 °C 的冰需時多少分鐘？' + GIVEN_F_ZH,
    r'A freezer removes energy from 0.45 kg of water at 0 °C at a rate of 90 W. How many minutes does it take for all the water to freeze into ice at 0 °C? ' + GIVEN_F_EN,
    r'$t=\dfrac{ml_f}{P}=\dfrac{0.45\times3.34\times10^{5}}{90}=%s$ s (1M)\\$=%s$ min (1A)' % (sf(tS6), sf(tS6 / 60)),
    r'$t=\dfrac{ml_f}{P}=\dfrac{0.45\times3.34\times10^{5}}{90}=%s$ s (1M)\\$=%s$ min (1A)' % (sf(tS6), sf(tS6 / 60))))

tS7 = 0.075 * LF / (60 + 6)
Q.append(s(3, 3, 4,
    r'一個 60 W 的加熱器放入 0.075 kg、0 °C 的碎冰中。冰同時以 6.0 W 的速率從周圍吸收能量。求冰全部熔化所需的時間。' + GIVEN_F_ZH,
    r'A 60 W heater is placed in 0.075 kg of crushed ice at 0 °C. The ice also absorbs energy from the surroundings at a rate of 6.0 W. Find the time needed for all the ice to melt. ' + GIVEN_F_EN,
    r'所需能量 $=0.075\times3.34\times10^{5}=%s$ J (1M)\\冰吸收能量的速率 $=60+6.0=66$ W (1M)\\$t=\dfrac{%s}{66}=%s$ s (1A)' % (sf(0.075 * LF, 4), sf(0.075 * LF, 4), sf(tS7)),
    r'Energy needed $=0.075\times3.34\times10^{5}=%s$ J (1M)\\Rate at which the ice gains energy $=60+6.0=66$ W (1M)\\$t=\dfrac{%s}{66}=%s$ s (1A)' % (sf(0.075 * LF, 4), sf(0.075 * LF, 4), sf(tS7))))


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
    assert c == Counter({('exp', 'MC'): 33, ('exp', 'SQ'): 20, ('exp', 'S'): 13,
                         ('latent', 'MC'): 17, ('latent', 'SQ'): 10, ('latent', 'S'): 7}), c
    d = Counter(q['diff'] for q in Q)
    assert d[1] == 30 and d[2] == 50 and d[3] == 20, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a
    nf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q['parts'])))
    assert nf >= 15, nf
    return d, a, nf


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
