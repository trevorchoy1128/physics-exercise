# A3 新題（批次 A3-b6）：熱容量、混合與熱平衡、比熱容量的應用（生活應用及解釋題為主）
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
    x = float(sf(x, n))
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    return r'%s\times10^{%d}' % (sf(m, n), e)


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



# ---------------------------------------------------------------------
# 批次 A3-b6 專用
# ---------------------------------------------------------------------
TOPICS = {'hc': {'zh': '熱容量', 'en': 'Heat capacity'},
          'mix': {'zh': '混合與熱平衡', 'en': 'Mixing and thermal equilibrium'},
          'app': {'zh': '比熱容量的應用', 'en': 'Applications of specific heat capacity'}}
_rnd.seed(606)


def arrow_mid(x1, y1, x2, y2, opt='thick'):
    """線段，箭咀在中間。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def gfig(zh, en, *a, **k):
    """中英軸標籤不同的線圖。zh/en = (xlab, ylab, labels)。"""
    k1 = dict(k); k2 = dict(k)
    k1['labels'] = zh[2]; k2['labels'] = en[2]
    xmax, xmaj, ymax, ymaj, curves = a
    return {'fig_zh': graph(xmax, xmaj, ymax, ymaj, zh[0], zh[1], curves, **k1),
            'fig_en': graph(xmax, xmaj, ymax, ymaj, en[0], en[1], curves, **k2)}


def beaker(x0, y0, w, h, level, fill='gray!12'):
    """燒杯（開口向上），水位 level（由杯底量）。"""
    s = r'\fill[%s] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x0, y0, x0 + w, y0 + level)
    s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y0 + level, x0 + w, y0 + level)
    s += r'\draw[line width=0.9pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (
        x0, y0 + h, x0, y0, x0 + w, y0, x0 + w, y0 + h)
    return s


def fig_block_beaker(L):
    """熱金屬塊以線吊入燒杯水中，溫度計，發泡膠杯。"""
    t = {'zh': ('線', '金屬塊', '水', '溫度計', '攪拌器', '發泡膠杯'), 'en': ('thread', 'metal block', 'water', 'thermometer', 'stirrer', 'polystyrene cup')}[L]
    b = PIC
    b += beaker(0, 0, 3.0, 2.6, 1.9)
    b += r'\draw[line width=0.4pt] (-0.6,3.6) -- (3.6,3.6);'
    b += r'\draw (1.0,3.6) -- (1.0,1.2);'
    b += r'\draw[line width=0.8pt,fill=gray!55] (0.6,0.4) rectangle (1.4,1.2);'
    b += thermometer(2.2, 0.45, 2.9, 0.35)
    b += r'\draw[line width=0.8pt] (2.65,0.25) -- (2.65,3.1); \draw[line width=0.8pt] (2.45,0.25) -- (2.85,0.25);'
    b += r'\node[left] at (1.0,3.0) {%s};' % t[0]
    b += r'\draw[gray] (0.6,0.8) -- (-0.4,0.8) node[left,text=black] {%s};' % t[1]
    b += r'\draw[gray] (0.3,1.6) -- (-0.4,1.6) node[left,text=black] {%s};' % t[2]
    b += r'\draw[gray] (2.27,2.9) -- (3.5,3.1) node[right,text=black] {%s};' % t[3]
    b += r'\draw[gray] (2.85,1.0) -- (3.5,1.0) node[right,text=black] {%s};' % t[4]
    b += r'\node[below] at (1.5,-0.05) {%s};' % t[5]
    return b + END


def fig_can_beaker(L, th=None):
    """金屬罐（熱水）放在燒杯冷水中，各有溫度計。"""
    t = {'zh': ('熱水', '冷水', '金屬罐', 'A', 'B'),
         'en': ('hot water', 'cold water', 'metal can', 'A', 'B')}[L]
    b = PIC
    b += beaker(0, 0, 4.0, 3.0, 2.2)
    b += r'\fill[gray!35] (1.3,0.3) rectangle (2.7,2.1);'
    b += r'\draw[line width=0.9pt] (1.3,2.7) -- (1.3,0.3) -- (2.7,0.3) -- (2.7,2.7);'
    b += thermometer(2.0, 0.65, 2.9, 0.62, label=t[3])
    b += thermometer(3.35, 0.45, 2.9, 0.25, label=t[4])
    b += r'\draw[gray] (1.6,1.0) -- (-0.4,1.0) node[left,text=black] {%s};' % t[0]
    b += r'\draw[gray] (0.6,1.9) -- (-0.4,1.9) node[left,text=black] {%s};' % t[1]
    b += r'\draw[gray] (1.3,2.5) -- (-0.4,2.7) node[left,text=black] {%s};' % t[2]
    if th:
        b += r'\node[below] at (2.0,-0.1) {%s};' % th
    return b + END


def fig_cooling(L, tin, tout):
    """汽車冷卻系統：引擎 → 散熱器 → 水泵 → 引擎。"""
    t = {'zh': ('引擎', '散熱器', '水泵', '風扇', '冷卻液'), 'en': ('engine', 'radiator', 'pump', 'fan', 'coolant')}[L]
    b = PIC
    b += r'\draw[line width=0.9pt,fill=gray!20] (0,0) rectangle (2.6,2.0); \node at (1.3,1.0) {%s};' % t[0]
    b += r'\draw[line width=0.9pt] (6.0,0) rectangle (7.4,2.0); \node[above] at (6.7,2.0) {%s};' % t[1]
    for i in range(1, 7):
        b += r'\draw[line width=0.3pt] (6.0,%.3f) -- (7.4,%.3f);' % (i * 2.0 / 7, i * 2.0 / 7)
    b += arrow_mid(2.6, 1.6, 6.0, 1.6)
    b += r'\node[above] at (4.3,1.6) {%s %s °C};' % (t[4], tin)
    b += arrow_mid(6.0, 0.4, 4.7, 0.4) + arrow_mid(3.9, 0.4, 2.6, 0.4)
    b += r'\draw[line width=0.8pt,fill=white] (4.3,0.4) circle (0.4); \node at (4.3,0.4) {\footnotesize %s};' % t[2]
    b += r'\node[below] at (4.3,-0.05) {%s °C};' % tout
    b += r'\draw[line width=0.8pt] (8.2,0.6) -- (8.2,1.4); \draw (8.2,1.0) ellipse (0.12 and 0.55);'
    b += r'\node[right] at (8.35,1.0) {%s};' % t[3]
    for yy in (0.6, 1.0, 1.4):
        b += r'\draw[gray,-{Stealth[length=1.6mm]}] (8.05,%.2f) -- (7.55,%.2f);' % (yy, yy)
    return b + END


def fig_wok(L):
    t = {'zh': ('鑊身（鐵）', '鑊柄（木）'), 'en': ('wok body (iron)', 'handle (wood)')}[L]
    b = PIC
    b += r'\draw[line width=1.4pt] (-2.2,1.2) arc[start angle=180,end angle=360,x radius=2.2,y radius=1.2];'
    b += r'\draw[line width=0.8pt,fill=gray!40] (2.15,1.05) -- (4.6,1.45) -- (4.65,1.15) -- (2.2,0.8) -- cycle;'
    b += r'\draw[gray] (-1.3,0.25) -- (-2.6,-0.3) node[left,text=black] {%s};' % t[0]
    b += r'\draw[gray] (3.6,1.3) -- (3.9,2.0) node[above,text=black] {%s};' % t[1]
    for xx in (-0.8, -0.3, 0.2, 0.7):
        b += r'\draw[line width=0.6pt] (%.2f,-0.95) .. controls (%.2f,-0.75) and (%.2f,-0.75) .. (%.2f,-0.55);' % (xx, xx + 0.15, xx - 0.15, xx)
    return b + END


def fig_loop(L, P_, tin, tout):
    """電腦水冷：泵 → CPU 散熱塊 → 散熱排 → 泵。"""
    t = {'zh': ('CPU 散熱塊', '散熱排', '水泵'), 'en': ('CPU water block', 'radiator', 'pump')}[L]
    b = PIC
    b += r'\draw[line width=0.9pt,fill=gray!20] (0,0) rectangle (2.8,1.4); \node[align=center] at (1.4,0.7) {%s\\%s W};' % (t[0], P_)
    b += r'\draw[line width=0.9pt] (5.2,0) rectangle (6.6,1.4); \node[above] at (5.9,1.4) {%s};' % t[1]
    for i in range(1, 5):
        b += r'\draw[line width=0.3pt] (%.3f,0) -- (%.3f,1.4);' % (5.2 + i * 0.28, 5.2 + i * 0.28)
    b += arrow_mid(2.8, 1.1, 5.2, 1.1)
    b += r'\node[above] at (4.0,1.1) {%s};' % tout
    b += arrow_mid(5.2, 0.3, 4.4, 0.3) + arrow_mid(3.6, 0.3, 2.8, 0.3)
    b += r'\draw[line width=0.8pt,fill=white] (4.0,0.3) circle (0.4); \node at (4.0,0.3) {\footnotesize %s};' % t[2]
    b += r'\node[below] at (4.0,-0.15) {%s};' % tin
    return b + END


def figs(fn, *a):
    return {'fig_zh': fn('zh', *a), 'fig_en': fn('en', *a)}


HC = r'J °C$^{-1}$'
CU = r'J kg$^{-1}$ °C$^{-1}$'
WZ = r'（水的比熱容量 = 4200 J kg$^{-1}$ °C$^{-1}$）'
WE = r' (Specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$)'


def dual(z):
    """數學式中英相同時用。"""
    return z


Q = []

# =====================================================================
# 課題 hc：熱容量（MC 17、SQ 10、S 7）
# =====================================================================
T = 'hc'

Q.append(mc(1,
    r'一個泳池的水和一杯水的溫度都是 28 °C。下列哪一項正確？',
    r'The water in a swimming pool and a cup of water are both at 28 °C. Which of the following is correct?',
    ('泳池的水的熱容量較大。', 'The water in the pool has a larger heat capacity.'),
    [('兩者的熱容量相同，因為溫度相同。', 'Both have the same heat capacity because their temperatures are the same.'),
     ('兩者的熱容量相同，因為都是水。', 'Both have the same heat capacity because both are water.'),
     ('一杯水的熱容量較大，因為它較快變暖。', 'The cup of water has a larger heat capacity because it warms up faster.')],
    r'熱容量 $C=mc$。兩者的比熱容量 $c$ 相同，但泳池的水質量大得多，所以熱容量大得多。@1：熱容量與溫度無關；@2：同是水只表示比熱容量相同；@3：較快變暖正是因為熱容量較小。',
    r'Heat capacity $C=mc$. Both have the same specific heat capacity $c$, but the pool water has a much larger mass, so its heat capacity is much larger. @1: heat capacity does not depend on temperature; @2: being the same substance only means the same specific heat capacity; @3: warming up faster shows a smaller heat capacity.'))

C, t1, t2 = 600, 25, 100
E = C * (t2 - t1)
Q.append(mc(1,
    r'一個電飯煲內膽的熱容量為 600 J °C$^{-1}$。內膽由 25 °C 加熱至 100 °C，吸收了多少能量？',
    r'The inner pot of a rice cooker has a heat capacity of 600 J °C$^{-1}$. How much energy does it absorb when heated from 25 °C to 100 °C?',
    J(E), [J(C * t2), '%s J' % g(C / (t2 - t1)), '%s J' % g(E / 1000)],
    r'$Q=C\Delta T=600\times(100-25)=%s$ J。@1：誤用末溫 100 °C 作溫度變化；@2：把 $C$ 除以 $\Delta T$；@3：把以 kJ 計的數值當作 J。' % g(E),
    r'$Q=C\Delta T=600\times(100-25)=%s$ J. @1: the final temperature 100 °C is used as the temperature change; @2: $C$ is divided by $\Delta T$; @3: the value in kJ is taken as J.' % g(E)))
chk(E, 45000)

E, dT = 6300, 35
C = E / dT
Q.append(mc(1,
    r'一個不鏽鋼飯盒吸收了 6.3 kJ 的能量後，溫度上升了 35 °C。飯盒的熱容量是多少？',
    r'A stainless steel lunch box absorbs 6.3 kJ of energy and its temperature rises by 35 °C. What is the heat capacity of the lunch box?',
    '%s %s' % (g(C), HC), ['%s %s' % (g(C / 1000), HC), '$%s$ %s' % (sci(E * dT), HC), '$%s$ %s' % (sci(dT / E), HC)],
    r'$C=\dfrac{Q}{\Delta T}=\dfrac{6300}{35}=%s$ J °C$^{-1}$。@1：沒有把 kJ 換成 J；@2：把 $Q$ 乘 $\Delta T$；@3：把式子倒轉。' % g(C),
    r'$C=\dfrac{Q}{\Delta T}=\dfrac{6300}{35}=%s$ J °C$^{-1}$. @1: kJ not converted to J; @2: $Q$ is multiplied by $\Delta T$; @3: the formula is inverted.' % g(C)))
chk(C, 180)

Cm, m, c = 280, 0.30, 4200
Ct = Cm + m * c
Q.append(mc(2,
    r'一個陶瓷杯的熱容量為 280 J °C$^{-1}$，杯內盛有 0.30 kg 的茶（比熱容量 = 4200 J kg$^{-1}$ °C$^{-1}$）。杯和茶合共的熱容量是多少？',
    r'A ceramic mug has a heat capacity of 280 J °C$^{-1}$. It contains 0.30 kg of tea (specific heat capacity $=4200$ J kg$^{-1}$ °C$^{-1}$). What is the total heat capacity of the mug and the tea?',
    '%s %s' % (g(Ct), HC), ['%s %s' % (g(m * c), HC), '%s %s' % (g(Cm + c), HC), '%s %s' % (g(m * c - Cm), HC)],
    r'茶的熱容量 $=mc=0.30\times4200=1260$ J °C$^{-1}$，合共 $=1260+280=%s$ J °C$^{-1}$。@1：漏了杯；@2：把茶的比熱容量當作熱容量直接相加；@3：把杯的熱容量減去。' % g(Ct),
    r'Heat capacity of tea $=mc=0.30\times4200=1260$ J °C$^{-1}$; total $=1260+280=%s$ J °C$^{-1}$. @1: the mug is left out; @2: the specific heat capacity of tea is added as if it were a heat capacity; @3: the heat capacity of the mug is subtracted.' % g(Ct)))
chk(Ct, 1540)

Q.append(mcs(2,
    r'下列有關熱容量的敍述，哪些正確？\\(1) 熱容量較大的物體，溫度上升相同度數時需要較多能量。\\(2) 把一塊均勻的鐵塊切成相同的兩半，每一半的熱容量是原來的一半。\\(3) 熱容量相同的兩件物體，必定由同一種物料造成。',
    r'Which of the following statements about heat capacity are correct?\\(1) An object with a larger heat capacity needs more energy for the same temperature rise.\\(2) If a uniform iron block is cut into two equal halves, the heat capacity of each half is half the original value.\\(3) Two objects with the same heat capacity must be made of the same material.',
    '12', ['1', '13', '123'],
    r'(1) 正確：$Q=C\Delta T$。(2) 正確：$C=mc$，質量減半，熱容量減半（比熱容量不變）。(3) 錯誤：例如 1 kg 的鐵（$C=450$ J °C$^{-1}$）和約 0.11 kg 的水的熱容量相同，物料可以不同。',
    r'(1) Correct: $Q=C\Delta T$. (2) Correct: $C=mc$; halving the mass halves the heat capacity (the specific heat capacity is unchanged). (3) Wrong: e.g. 1 kg of iron ($C=450$ J °C$^{-1}$) and about 0.11 kg of water have the same heat capacity, though the materials differ.'))

mA, mB = 1.5, 0.5
Q.append(mc(2,
    r'兩個由同一種鋼造成的煎鍋 A 和 B，質量分別為 1.5 kg 和 0.50 kg。把它們分別放在兩個相同的電磁爐上，電磁爐每秒供給鍋的能量相同。兩鍋的初溫相同。忽略熱散失，A 與 B 溫度上升 50 °C 所需的時間之比是多少？',
    r'Two frying pans A and B are made of the same steel and have masses 1.5 kg and 0.50 kg respectively. They are placed on two identical induction cookers, which supply energy to the pans at the same rate. The pans have the same initial temperature. Neglecting heat loss, what is the ratio of the times needed for A and B to rise by 50 °C?',
    '3 : 1', ['1 : 3', '1 : 1', '9 : 1'],
    r'時間 $t=\dfrac{C\Delta T}{P}$，而 $C=mc$ 與質量成正比，所以 $t_A:t_B=1.5:0.50=3:1$。@1：比例倒轉；@2：以為同一種物料所需時間相同；@3：把質量比平方。',
    r'Time $t=\dfrac{C\Delta T}{P}$, and $C=mc$ is proportional to the mass, so $t_A:t_B=1.5:0.50=3:1$. @1: ratio inverted; @2: thinks the same material needs the same time; @3: the mass ratio is squared.'))

E, t1, t2 = 12000, 70, 45
C = E / (t1 - t2)
Q.append(mc(2,
    r'關掉暖氣後，一塊鋼製散熱片由 70 °C 冷卻至 45 °C，放出了 12 kJ 的能量。散熱片的熱容量是多少？',
    r'After the heating is switched off, a steel radiator panel cools from 70 °C to 45 °C and releases 12 kJ of energy. What is the heat capacity of the panel?',
    '%s %s' % (g(C), HC), ['%s %s' % (sf(E / t1), HC), '%s %s' % (sf(E / t2), HC), '%s %s' % (g(C / 1000), HC)],
    r'$C=\dfrac{Q}{\Delta T}=\dfrac{12\,000}{70-45}=%s$ J °C$^{-1}$。@1：用了初溫 70 °C；@2：用了末溫 45 °C；@3：沒有把 kJ 換成 J。' % g(C),
    r'$C=\dfrac{Q}{\Delta T}=\dfrac{12\,000}{70-45}=%s$ J °C$^{-1}$. @1: the initial temperature 70 °C is used; @2: the final temperature 45 °C is used; @3: kJ not converted to J.' % g(C)))
chk(C, 480)

C, E, t1 = 5400, 1.62e6, 25
dT = E / C
Q.append(mc(2,
    r'一間鐵板燒餐廳的鐵板熱容量為 5.4 kJ °C$^{-1}$，初溫為 25 °C。鐵板吸收了 1.62 MJ 的能量。假設沒有熱散失，鐵板的末溫是多少？',
    r'The iron griddle in a teppanyaki restaurant has a heat capacity of 5.4 kJ °C$^{-1}$ and an initial temperature of 25 °C. The griddle absorbs 1.62 MJ of energy. Assuming no heat loss, what is the final temperature of the griddle?',
    '%s °C' % g(t1 + dT), ['%s °C' % g(dT), '%s °C' % g(dT - t1), '%s °C' % sf(t1 + E / 5.4e6 * 1000 / 1000, 3)],
    r'$\Delta T=\dfrac{Q}{C}=\dfrac{1.62\times10^{6}}{5.4\times10^{3}}=300$ °C，末溫 $=25+300=%s$ °C。@1：只計了溫度上升，沒有加初溫；@2：把初溫減去；@3：把 MJ 和 kJ 混淆，得出溫度上升只有 0.3 °C。' % g(t1 + dT),
    r'$\Delta T=\dfrac{Q}{C}=\dfrac{1.62\times10^{6}}{5.4\times10^{3}}=300$ °C, so the final temperature $=25+300=%s$ °C. @1: only the temperature rise is found, the initial temperature is not added; @2: the initial temperature is subtracted; @3: MJ and kJ are mixed up, giving a rise of only 0.3 °C.' % g(t1 + dT)))
chk(t1 + dT, 325)

Q.append(mcfix(2,
    r'下表列出四個煮食鍋的熱容量。把它們分別放在相同的爐頭上（每秒供給的能量相同），鍋內不放食物。哪一個鍋的溫度最快上升至 150 °C？假設四個鍋的初溫相同，且忽略熱散失。',
    r'The table shows the heat capacities of four cooking pots. Each empty pot is placed on an identical burner (supplying energy at the same rate). Which pot reaches 150 °C first? Assume the pots have the same initial temperature and neglect heat loss.',
    [('鍋 P', 'Pot P'), ('鍋 Q', 'Pot Q'), ('鍋 R', 'Pot R'), ('鍋 S', 'Pot S')], 'C',
    r'所需時間 $t=\dfrac{C\Delta T}{P}$；$\Delta T$ 和 $P$ 相同，熱容量最小的鍋最快升溫。R 的熱容量最小（380 J °C$^{-1}$）。注意比較的是熱容量，不是質量或比熱容量。',
    r'Time needed $t=\dfrac{C\Delta T}{P}$. With the same $\Delta T$ and $P$, the pot with the smallest heat capacity heats up fastest. R has the smallest heat capacity (380 J °C$^{-1}$). Note that heat capacity, not mass or specific heat capacity, is compared.',
    **ttable([('鍋', ['P', 'Q', 'R', 'S']), ('熱容量 / J °C$^{-1}$', ['1350', '540', '380', '2100'])],
             [('pot', ['P', 'Q', 'R', 'S']), ('heat capacity / J °C$^{-1}$', ['1350', '540', '380', '2100'])],
             hw=3.6, cw=1.3)))
CHECK.append((['P', 'Q', 'R', 'S'], 'R', 'C'))

Q.append(mc(1,
    r'韓式石頭鍋拌飯上枱後，飯在石鍋內仍可保持熱燙一段長時間。這主要是因為石鍋',
    r'After a Korean stone-pot rice dish is served, the rice stays hot in the stone pot for a long time. This is mainly because the stone pot',
    ('的熱容量很大，溫度每下降 1 °C 放出很多能量。', 'has a large heat capacity, so it releases a lot of energy for every 1 °C drop in temperature.'),
    [('的熱容量很小，所以很快變熱。', 'has a small heat capacity, so it heats up quickly.'),
     ('是熱的良導體，把熱快速傳到四周。', 'is a good conductor and conducts heat quickly to the surroundings.'),
     ('的溫度比飯低，飯不會把熱傳給石鍋。', 'is at a lower temperature than the rice, so the rice does not lose heat to it.')],
    r'石鍋質量大、熱容量大，由高溫冷卻時每下降 1 °C 都放出大量能量，把熱傳給飯，所以飯保持熱燙。@1：熱容量小會很快冷卻；@2：快速把熱傳到四周只會令飯變冷；@3：石鍋是預先燒熱的，溫度比飯高。',
    r'The stone pot is massive and has a large heat capacity. As it cools, it releases a lot of energy for each 1 °C drop and passes it to the rice, keeping the rice hot. @1: a small heat capacity would make it cool quickly; @2: conducting heat quickly to the surroundings would cool the rice; @3: the pot is preheated and is hotter than the rice.'))

Ce, mc_, cc, E = 40e3, 5.0, 3600, 1.16e6
Ct = Ce + mc_ * cc
dT = E / Ct
Q.append(mc(3,
    r'一部引擎的熱容量為 40 kJ °C$^{-1}$，內有 5.0 kg 的冷卻液（比熱容量 = 3600 J kg$^{-1}$ °C$^{-1}$）。冷卻系統失靈時，引擎和冷卻液一同吸收了 1.16 MJ 的能量。假設兩者溫度一同上升且沒有熱散失，溫度上升多少？',
    r'An engine has a heat capacity of 40 kJ °C$^{-1}$ and contains 5.0 kg of coolant (specific heat capacity $=3600$ J kg$^{-1}$ °C$^{-1}$). When the cooling system fails, the engine and coolant together absorb 1.16 MJ of energy. Assuming they rise in temperature together with no heat loss, what is the temperature rise?',
    '%s °C' % g(dT), ['%s °C' % g(E / Ce), '%s °C' % sf(E / (mc_ * cc)), '%s °C' % sf(E / (Ce + cc))],
    r'合共熱容量 $=40\times10^{3}+5.0\times3600=%s$ J °C$^{-1}$；$\Delta T=\dfrac{1.16\times10^{6}}{%s}=%s$ °C。@1：漏了冷卻液；@2：漏了引擎；@3：把冷卻液的比熱容量當作熱容量相加。' % (g(Ct), g(Ct), g(dT)),
    r'Total heat capacity $=40\times10^{3}+5.0\times3600=%s$ J °C$^{-1}$; $\Delta T=\dfrac{1.16\times10^{6}}{%s}=%s$ °C. @1: the coolant is left out; @2: the engine is left out; @3: the specific heat capacity of the coolant is added as a heat capacity.' % (g(Ct), g(Ct), g(dT))))
chk(dT, 20)

Q.append(mc(1,
    r'一件物體的熱容量為 0.75 kJ °C$^{-1}$。這數值相等於',
    r'The heat capacity of an object is 0.75 kJ °C$^{-1}$. This value is equal to',
    '750 J K$^{-1}$', ['0.75 J K$^{-1}$', '1023 J K$^{-1}$', '750 J kg$^{-1}$ K$^{-1}$'],
    r'1 kJ = 1000 J；溫度「變化」1 °C 等於 1 K，所以 0.75 kJ °C$^{-1}$ = 750 J K$^{-1}$。@1：沒有換 kJ；@2：誤把 273 加到數值上（攝氏與開爾文只在溫度讀數上差 273，溫度變化相同）；@3：那是比熱容量的單位。',
    r'1 kJ = 1000 J, and a temperature change of 1 °C equals 1 K, so 0.75 kJ °C$^{-1}$ = 750 J K$^{-1}$. @1: kJ not converted; @2: 273 is wrongly added (Celsius and kelvin readings differ by 273 but temperature changes are equal); @3: that is a unit of specific heat capacity.'))

Cb, th, tl, tf, hrs = 30e3, 300, 20, 40, 8
Er = Cb * (th - tf)
Pav = Er / (hrs * 3600)
Q.append(mc(3,
    r'一部蓄熱式暖爐內的磚塊合共熱容量為 30 kJ °C$^{-1}$。晚上磚塊由 20 °C 加熱至 300 °C。翌日磚塊在 8 小時內冷卻至 40 °C，把能量放到房間。磚塊在這 8 小時內放熱的平均功率是多少？',
    r'The bricks in a storage heater have a total heat capacity of 30 kJ °C$^{-1}$. At night the bricks are heated from 20 °C to 300 °C. The next day the bricks cool to 40 °C in 8 hours, releasing energy to the room. What is the average power at which the bricks release energy during these 8 hours?',
    '%s W' % sf(Pav), ['%s W' % sf(Cb * (th - tl) / (hrs * 3600)), '$%s$ W' % sci(Er / hrs), '$%s$ W' % sci(Er / (hrs * 60))],
    r'放出能量 $=C\Delta T=30\times10^{3}\times(300-40)=%s$ J；$P=\dfrac{%s}{8\times3600}=%s$ W。@1：用了加熱時的溫度變化 280 °C；@2：時間用了小時，沒有換成秒；@3：時間換成了分鐘，不是秒。' % (sci(Er), sci(Er), sf(Pav)),
    r'Energy released $=C\Delta T=30\times10^{3}\times(300-40)=%s$ J; $P=\dfrac{%s}{8\times3600}=%s$ W. @1: the temperature change during heating (280 °C) is used; @2: the time is left in hours; @3: the time is converted to minutes, not seconds.' % (sci(Er), sci(Er), sf(Pav))))

Q.append(mc(2,
    r'物體 X 和 Y 各吸收相同的能量。X 的溫度上升了 6.0 °C，Y 的溫度上升了 15 °C。假設沒有熱散失，X 與 Y 的熱容量之比 $C_X : C_Y$ 是多少？',
    r'Objects X and Y each absorb the same amount of energy. The temperature of X rises by 6.0 °C and that of Y rises by 15 °C. Assuming no heat loss, what is the ratio of their heat capacities $C_X : C_Y$?',
    '5 : 2', ['2 : 5', '25 : 4', '1 : 1'],
    r'$Q$ 相同，$C=\dfrac{Q}{\Delta T}\propto\dfrac{1}{\Delta T}$，所以 $C_X:C_Y=\dfrac{1}{6}:\dfrac{1}{15}=15:6=5:2$。@1：以為 $C$ 與 $\Delta T$ 成正比；@2：把比例平方；@3：以為吸收相同能量即熱容量相同。',
    r'$Q$ is the same, so $C=\dfrac{Q}{\Delta T}\propto\dfrac{1}{\Delta T}$, giving $C_X:C_Y=\dfrac{1}{6}:\dfrac{1}{15}=15:6=5:2$. @1: assumes $C$ is proportional to $\Delta T$; @2: squares the ratio; @3: assumes equal energy means equal heat capacity.'))

Q.append(mc(1,
    r'一大煲湯和一小碗同樣的湯，溫度都是 80 °C。兩者各放出 5 kJ 的能量。下列哪一項正確？',
    r'A large pot of soup and a small bowl of the same soup are both at 80 °C. Each releases 5 kJ of energy. Which of the following is correct?',
    ('大煲湯的溫度下降較少。', 'The temperature of the large pot of soup drops less.'),
    [('小碗湯的溫度下降較少。', 'The temperature of the small bowl of soup drops less.'),
     ('兩者的溫度下降相同，因為是同一種湯。', 'Both temperatures drop by the same amount because it is the same soup.'),
     ('兩者的溫度下降相同，因為初溫相同。', 'Both temperatures drop by the same amount because the initial temperatures are the same.')],
    r'$\Delta T=\dfrac{Q}{C}$，$Q$ 相同時熱容量愈大溫度下降愈少。大煲湯質量大，熱容量大，溫度下降較少。@1 剛好相反；@2：同一種湯只表示比熱容量相同；@3：溫度變化與初溫無關。',
    r'$\Delta T=\dfrac{Q}{C}$. For the same $Q$, a larger heat capacity gives a smaller temperature drop. The large pot has a larger mass and hence a larger heat capacity, so it cools less. @1 is the opposite; @2: the same soup only means the same specific heat capacity; @3: the temperature change does not depend on the initial temperature.'))

Cf, mw, t1, t2 = 150, 0.40, 90, 60
El = (Cf + mw * CW) * (t1 - t2)
Q.append(mc(2,
    r'一個保溫壺的熱容量為 150 J °C$^{-1}$，壺內盛有 0.40 kg 的熱水。壺和水的溫度在數小時內一同由 90 °C 下降至 60 °C。壺和水共放出多少能量？' + WZ,
    r'A vacuum flask has a heat capacity of 150 J °C$^{-1}$ and contains 0.40 kg of hot water. Over a few hours, the flask and water cool together from 90 °C to 60 °C. How much energy do they release altogether?' + WE,
    J(El), [J(mw * CW * 30), J(Cf * 30), J((Cf + mw * CW) * t1)],
    r'$Q=(150+0.40\times4200)\times(90-60)=%s$ J（壺和水的熱容量相加）。@1：漏了保溫壺；@2：漏了水；@3：用了初溫 90 °C 作溫度變化。' % g(El),
    r'$Q=(150+0.40\times4200)\times(90-60)=%s$ J (the heat capacities of flask and water are added). @1: the flask is left out; @2: the water is left out; @3: the initial temperature 90 °C is used as the temperature change.' % g(El)))
chk(El, 54900)

Cg = 10000 / 40
Q.append(mc(2,
    r'一名學生用電熱器加熱一個金屬煲，並記錄所供給的能量 $Q$ 及煲的溫度 $\theta$，結果如下圖。假設沒有熱散失。煲的熱容量是多少？',
    r'A student heats a metal pot with a heater and records the energy supplied $Q$ and the temperature $\theta$ of the pot. The results are shown in the graph. Assume no heat loss. What is the heat capacity of the pot?',
    '%s %s' % (g(Cg), HC), ['%s %s' % (sf(10000 / 60), HC), '%s %s' % (g(Cg / 1000), HC), '$%s$ %s' % (sci(40 / 10000), HC)],
    r'由圖，$Q$ 由 0 增至 10 kJ 時，溫度由 20 °C 升至 60 °C。$C=\dfrac{Q}{\Delta T}=\dfrac{10\,000}{60-20}=%s$ J °C$^{-1}$。@1：用了末溫 60 °C 作溫度變化（沒有減去初溫 20 °C）；@2：沒有把 kJ 換成 J；@3：用了斜率 $\dfrac{\Delta\theta}{Q}$，即熱容量的倒數。' % g(Cg),
    r'From the graph, as $Q$ increases from 0 to 10 kJ the temperature rises from 20 °C to 60 °C. $C=\dfrac{Q}{\Delta T}=\dfrac{10\,000}{60-20}=%s$ J °C$^{-1}$. @1: the final temperature 60 °C is used as the change (the initial 20 °C is not subtracted); @2: kJ not converted to J; @3: the slope $\dfrac{\Delta\theta}{Q}$ is used, which is the reciprocal of the heat capacity.' % g(Cg),
    **gfig((r'$Q$ / kJ', r'$\theta$ / °C', ()), (r'$Q$ / kJ', r'$\theta$ / °C', ()),
           12, 2, 60, 10, [([(0, 20), (10, 60)], 'thick')], u=0.75)))

# ---- hc SQ ----
mcl, ccl, mal, cal = 2.4, 850, 0.80, 900
Ccl, Cal = mcl * ccl, mal * cal
Q.append(sq(1,
    r'一個砂鍋和一個鋁鍋的數據如下表。',
    r'The table shows data for a clay pot and an aluminium pot.',
    [P(2, 2, r'分別求兩個鍋的熱容量。', r'Find the heat capacity of each pot.',
       r'砂鍋：$C=mc=2.4\times850=%s$ J °C$^{-1}$ \quad 1A\\鋁鍋：$C=0.80\times900=%s$ J °C$^{-1}$ \quad 1A' % (g(Ccl), g(Cal)),
       r'Clay pot: $C=mc=2.4\times850=%s$ J °C$^{-1}$ \quad 1A\\Aluminium pot: $C=0.80\times900=%s$ J °C$^{-1}$ \quad 1A' % (g(Ccl), g(Cal)), '1A+1A'),
     P(2, 3, r'兩個鍋都盛著剛煲滾的湯，同時從爐頭移開。解釋為何砂鍋內的湯可以繼續滾一段時間，而鋁鍋內的湯很快便停止沸騰。',
       r'Both pots contain soup that has just boiled, and both are removed from the stoves at the same time. Explain why the soup in the clay pot keeps boiling for a while, while the soup in the aluminium pot stops boiling almost at once.',
       r'砂鍋的熱容量大得多（約為鋁鍋的 2.8 倍），而且鍋身溫度高於 100 °C。\quad 1\\砂鍋冷卻時放出大量能量傳給湯，使湯繼續沸騰。\quad 1',
       r'The clay pot has a much larger heat capacity (about 2.8 times that of the aluminium pot) and is hotter than 100 °C. \quad 1\\As it cools it releases a lot of energy to the soup, which keeps the soup boiling. \quad 1', '1+1')],
    **ttable([('', ['砂鍋', '鋁鍋']), ('質量 / kg', ['2.4', '0.80']), ('比熱容量 / ' + CU, ['850', '900'])],
             [('', ['clay pot', 'aluminium pot']), ('mass / kg', ['2.4', '0.80']), ('s.h.c. / ' + CU, ['850', '900'])],
             hw=4.4, cw=2.2)))
chk(Ccl, 2040); chk(Cal, 720)

Cs, ts, tf = 2200, 250, 180
Es = Cs * (ts - tf)
Q.append(sq(2,
    r'一塊石板燒用的石板熱容量為 2.2 kJ °C$^{-1}$。石板加熱至 250 °C 後放上餐桌，客人把生牛肉片放在石板上燒熟。',
    r'A stone slab used for hot-stone grilling has a heat capacity of 2.2 kJ °C$^{-1}$. It is heated to 250 °C and served at the table, where diners cook raw beef slices on it.',
    [P(2, 2, r'石板冷卻至 180 °C 時，共放出多少能量？', r'How much energy does the slab release when it cools to 180 °C?',
       r'$Q=C\Delta T=2200\times(250-180)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Es),
       r'$Q=C\Delta T=2200\times(250-180)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Es), '1M+1A'),
     P(2, 3, r'餐廳考慮改用一塊較薄、由同一種石造成的石板。解釋這會怎樣影響燒牛肉。', r'The restaurant considers using a thinner slab made of the same stone. Explain how this would affect the cooking of the beef.',
       r'較薄的石板質量較小，熱容量較小。\quad 1\\放出相同能量時溫度下降較多，石板很快冷卻，可以燒熟的牛肉較少（或燒得較慢）。\quad 1',
       r'A thinner slab has a smaller mass and so a smaller heat capacity. \quad 1\\For the same energy released its temperature drops more, so it cools quickly and fewer slices can be cooked (or cooking is slower). \quad 1', '1+1')]))
chk(Es, 154000)

Ctub, mw, t1, t2 = 12000, 150, 18, 40
Cw = mw * CW
Etot = (Ctub + Cw) * (t2 - t1)
Q.append(sq(2,
    r'一個浴缸的數據如下表。浴缸內盛滿水，水和浴缸的溫度一同由 18 °C 加熱至 40 °C。假設沒有熱散失。' + WZ,
    r'The table shows data for a bathtub filled with water. The water and the tub are heated together from 18 °C to 40 °C. Assume no heat loss.' + WE,
    [P(1, 1, r'求浴缸內的水的熱容量。', r'Find the heat capacity of the water in the tub.',
       r'$C=mc=150\times4200=%s$ J °C$^{-1}$ \quad 1A' % sci(Cw),
       r'$C=mc=150\times4200=%s$ J °C$^{-1}$ \quad 1A' % sci(Cw), '1A'),
     P(2, 2, r'求所需的總能量。', r'Find the total energy needed.',
       r'$Q=(%s+12\,000)\times(40-18)$ \quad 1M\\$=%s$ J \quad 1A' % (sci(Cw), sci(Etot)),
       r'$Q=(%s+12\,000)\times(40-18)$ \quad 1M\\$=%s$ J \quad 1A' % (sci(Cw), sci(Etot)), '1M+1A'),
     P(1, 2, r'一名學生說：「計算時可以忽略浴缸。」根據 (a) 的結果評論這說法。', r'A student says, "The bathtub can be ignored in the calculation." Comment on this statement using the result of (a).',
       r'浴缸的熱容量只約為水的 %s\%%，忽略浴缸只會帶來很小的誤差，所以說法大致合理。\quad 1' % sf(Ctub / Cw * 100, 2),
       r'The heat capacity of the tub is only about %s\%% of that of the water, so ignoring it causes only a small error; the statement is roughly reasonable. \quad 1' % sf(Ctub / Cw * 100, 2), '1')],
    **ttable([('浴缸的熱容量', ['12 000 J °C$^{-1}$']), ('水的質量', ['150 kg'])],
             [('heat capacity of tub', ['12 000 J °C$^{-1}$']), ('mass of water', ['150 kg'])], hw=3.8, cw=3.0)))
chk(Etot, 1.4124e7)

CX, CY = 8000 / 40, 12000 / 20
Q.append(sq(2,
    r'兩件質量同為 0.50 kg 的物體 X 和 Y 分別被加熱。下圖顯示它們的溫度 $\theta$ 與所吸收的能量 $Q$ 的關係。假設沒有熱散失。',
    r'Two objects X and Y, each of mass 0.50 kg, are heated separately. The graph shows how their temperatures $\theta$ vary with the energy $Q$ absorbed. Assume no heat loss.',
    [P(2, 2, r'分別求 X 和 Y 的熱容量。', r'Find the heat capacities of X and Y.',
       r'$C_X=\dfrac{8000}{60-20}=%s$ J °C$^{-1}$ \quad 1A\\$C_Y=\dfrac{12\,000}{40-20}=%s$ J °C$^{-1}$ \quad 1A' % (g(CX), g(CY)),
       r'$C_X=\dfrac{8000}{60-20}=%s$ J °C$^{-1}$ \quad 1A\\$C_Y=\dfrac{12\,000}{40-20}=%s$ J °C$^{-1}$ \quad 1A' % (g(CX), g(CY)), '1A+1A'),
     P(1, 1, r'哪一件物體的物料比熱容量較大？', r'Which object is made of a material with a larger specific heat capacity?',
       r'Y（質量相同，熱容量較大）\quad 1', r'Y (same mass, larger heat capacity) \quad 1', '1'),
     P(2, 2, r'若改用一件由與 X 相同物料造成、質量為 1.0 kg 的物體，它的溫度由 20 °C 升至 40 °C 需要吸收多少能量？', r'If an object of mass 1.0 kg made of the same material as X is used instead, how much energy must it absorb to rise from 20 °C to 40 °C?',
       r'$C=2\times%s=%s$ J °C$^{-1}$ \quad 1M\\$Q=%s\times20=%s$ J \quad 1A' % (g(CX), g(2 * CX), g(2 * CX), g(2 * CX * 20)),
       r'$C=2\times%s=%s$ J °C$^{-1}$ \quad 1M\\$Q=%s\times20=%s$ J \quad 1A' % (g(CX), g(2 * CX), g(2 * CX), g(2 * CX * 20)), '1M+1A')],
    **gfig((r'$Q$ / kJ', r'$\theta$ / °C', [(5, 57, 'X', 'left'), (11, 37.5, 'Y', 'below right')]),
           (r'$Q$ / kJ', r'$\theta$ / °C', [(5, 57, 'X', 'left'), (11, 37.5, 'Y', 'below right')]),
           12, 2, 60, 10, [([(0, 20), (8, 60)], 'thick'), ([(0, 20), (12, 40)], 'thick')], u=0.75)))

Cfl = 120 + 0.50 * CW
temps = [92, 80, 70, 62, 56]
E1 = Cfl * (temps[0] - temps[2])
E2 = Cfl * (temps[2] - temps[4])
Q.append(sq(3,
    r'一個保溫壺的熱容量為 120 J °C$^{-1}$，壺內盛有 0.50 kg 的熱水。壺放在室溫 25 °C 的房間內，壺內水溫的紀錄如下表。假設壺和水的溫度始終相同。' + WZ,
    r'A vacuum flask with a heat capacity of 120 J °C$^{-1}$ contains 0.50 kg of hot water. It is left in a room at 25 °C. The water temperature is recorded as shown in the table. Assume the flask and the water are always at the same temperature.' + WE,
    [P(1, 1, r'求壺和水合共的熱容量。', r'Find the total heat capacity of the flask and water.',
       r'$C=120+0.50\times4200=%s$ J °C$^{-1}$ \quad 1A' % g(Cfl), r'$C=120+0.50\times4200=%s$ J °C$^{-1}$ \quad 1A' % g(Cfl), '1A'),
     P(2, 2, r'分別求首 2 小時及其後 2 小時內放出的能量。', r'Find the energy released in the first 2 hours and in the next 2 hours.',
       r'首 2 小時：$%s\times(92-70)=%s$ J \quad 1A\\其後 2 小時：$%s\times(70-56)=%s$ J \quad 1A' % (g(Cfl), sci(E1), g(Cfl), sci(E2)),
       r'First 2 h: $%s\times(92-70)=%s$ J \quad 1A\\Next 2 h: $%s\times(70-56)=%s$ J \quad 1A' % (g(Cfl), sci(E1), g(Cfl), sci(E2)), '1A+1A'),
     P(2, 3, r'解釋為何其後 2 小時放出的能量較少。', r'Explain why less energy is released in the next 2 hours.',
       r'水溫下降後，與室溫的溫差變小。\quad 1\\熱散失的速率隨溫差減少而減慢，所以相同時間內放出的能量較少。\quad 1',
       r'As the water cools, its temperature difference with the room becomes smaller. \quad 1\\The rate of heat loss decreases with a smaller temperature difference, so less energy is released in the same time. \quad 1', '1+1')],
    **ttable([('時間 / h', ['0', '1', '2', '3', '4']), ('水溫 / °C', [str(x) for x in temps])],
             [('time / h', ['0', '1', '2', '3', '4']), ('temperature / °C', [str(x) for x in temps])], hw=3.2, cw=1.1)))
chk(E1, 2220 * 22)

Ck, t1, t2 = 520, 22, 95
Q.append(sq(1,
    r'沖茶前，茶藝師會先把熱水倒入茶壺「溫壺」，然後倒走。茶壺的熱容量為 520 J °C$^{-1}$。',
    r'Before making tea, a tea master first pours hot water into the teapot to warm it, and then pours the water away. The teapot has a heat capacity of 520 J °C$^{-1}$.',
    [P(1, 2, r'寫出熱容量的定義。', r'Define heat capacity.',
       r'使一件物體的溫度上升 1 °C（或 1 K）所需的能量。\quad 1', r'The energy needed to raise the temperature of an object by 1 °C (or 1 K). \quad 1', '1'),
     P(2, 2, r'溫壺後，茶壺由 22 °C 升至 95 °C。求茶壺吸收的能量。', r'After warming, the teapot rises from 22 °C to 95 °C. Find the energy absorbed by the teapot.',
       r'$Q=520\times(95-22)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ck * 73), r'$Q=520\times(95-22)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ck * 73), '1M+1A'),
     P(1, 2, r'解釋為何溫壺可使沖出來的茶較熱。', r'Explain why warming the pot makes the tea hotter.',
       r'茶壺已經是熱的，熱茶不用把能量傳給冷的茶壺，所以茶的溫度下降較少。\quad 1',
       r'The pot is already hot, so the tea does not need to give energy to warm a cold pot, and its temperature drops less. \quad 1', '1')]))
chk(Ck * 73, 37960)

Cir, Pir = 650, 1000
tir = Cir * (180 - 25) / Pir
Q.append(sq(2,
    r'一個 1000 W 電熨斗的底板熱容量為 650 J °C$^{-1}$。底板由 25 °C 加熱至 180 °C。忽略熱散失。',
    r'The soleplate of a 1000 W electric iron has a heat capacity of 650 J °C$^{-1}$. The soleplate is heated from 25 °C to 180 °C. Neglect heat loss.',
    [P(2, 2, r'求所需的時間。', r'Find the time needed.',
       r'$Pt=C\Delta T$：$1000t=650\times(180-25)$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tir),
       r'$Pt=C\Delta T$: $1000t=650\times(180-25)$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tir), '1M+1A'),
     P(2, 3, r'新款熨斗的底板較薄，熱容量較小。指出這設計的一個好處及一個壞處，並加以解釋。', r'A newer model has a thinner soleplate with a smaller heat capacity. State one advantage and one disadvantage of this design, with explanation.',
       r'好處：所需能量較少，加熱較快。\quad 1\\壞處：熨衣服時底板把熱傳給衣服，溫度下降較快／較多，需要經常重新加熱。\quad 1',
       r'Advantage: less energy is needed, so it heats up faster. \quad 1\\Disadvantage: when ironing, the plate gives heat to the clothes and its temperature drops faster/more, so it must be reheated often. \quad 1', '1+1')]))
chk(tir, 100.75)

mh, chs, Pcpu = 0.080, 900, 15
Chs = mh * chs
rate = Pcpu / Chs
tt = (95 - 40) / rate
Q.append(sq(3,
    r'一部手提電腦的處理器（CPU）以 15 W 發熱，熱量傳到一塊鋁散熱片，散熱片的數據如下表。某次風扇失靈，假設處理器產生的熱全部被散熱片吸收，且沒有熱散失到四周。',
    r'The processor (CPU) of a laptop produces heat at 15 W, which passes to an aluminium heat sink. Data of the heat sink are shown in the table. One day the fan fails. Assume all the heat produced by the CPU is absorbed by the heat sink, with no heat loss to the surroundings.',
    [P(1, 1, r'求散熱片的熱容量。', r'Find the heat capacity of the heat sink.',
       r'$C=0.080\times900=%s$ J °C$^{-1}$ \quad 1A' % g(Chs), r'$C=0.080\times900=%s$ J °C$^{-1}$ \quad 1A' % g(Chs), '1A'),
     P(2, 2, r'求散熱片溫度由 40 °C 升至 95 °C 所需的時間。', r'Find the time taken for the heat sink to rise from 40 °C to 95 °C.',
       r'$t=\dfrac{C\Delta T}{P}=\dfrac{%s\times55}{15}$ \quad 1M\\$=%s$ s \quad 1A' % (g(Chs), sf(tt)),
       r'$t=\dfrac{C\Delta T}{P}=\dfrac{%s\times55}{15}$ \quad 1M\\$=%s$ s \quad 1A' % (g(Chs), sf(tt)), '1M+1A'),
     P(2, 3, r'實際上溫度上升需時較 (b) 的答案長。提出一個原因，並建議散熱片的一項改變，使溫度上升得更慢。', r'In fact the temperature takes longer to rise than the answer in (b). Give one reason, and suggest one change to the heat sink that would make its temperature rise more slowly.',
       r'散熱片會把熱散失到四周空氣（或熱傳到電腦外殼）。\quad 1\\用質量較大的散熱片（增加熱容量）。\quad 1',
       r'The heat sink loses heat to the surrounding air (or to the laptop casing). \quad 1\\Use a more massive heat sink (larger heat capacity). \quad 1', '1+1')],
    **ttable([('物料', ['鋁']), ('質量', ['80 g']), ('比熱容量', ['900 ' + CU])],
             [('material', ['aluminium']), ('mass', ['80 g']), ('s.h.c.', ['900 ' + CU])], hw=2.6, cw=4.0)))
chk(tt, 264)

Cg2, Pgas, eff = 8000, 6000, 0.40
Eg = Cg2 * (220 - 25)
tg = Eg / (Pgas * eff)
Q.append(sq(2,
    r'一塊鐵板燒鐵板的熱容量為 8.0 kJ °C$^{-1}$，由煤氣爐加熱。煤氣爐的輸出功率為 6.0 kW，但只有 40\% 的能量被鐵板吸收。',
    r'A teppanyaki griddle has a heat capacity of 8.0 kJ °C$^{-1}$ and is heated by a gas burner. The output power of the burner is 6.0 kW, but only 40\% of the energy is absorbed by the griddle.',
    [P(2, 2, r'求把鐵板由 25 °C 加熱至 220 °C 所需的能量。', r'Find the energy needed to heat the griddle from 25 °C to 220 °C.',
       r'$Q=8000\times(220-25)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Eg), r'$Q=8000\times(220-25)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Eg), '1M+1A'),
     P(2, 2, r'求所需的時間，答案以分鐘表示。', r'Find the time needed, in minutes.',
       r'$0.40\times6000\times t=%s$ \quad 1M\\$t=%s$ s $=%s$ min \quad 1A' % (sci(Eg), g(tg), sf(tg / 60)),
       r'$0.40\times6000\times t=%s$ \quad 1M\\$t=%s$ s $=%s$ min \quad 1A' % (sci(Eg), g(tg), sf(tg / 60)), '1M+1A'),
     P(1, 2, r'廚師把一塊冷的牛扒放在鐵板上，鐵板的溫度只下降少許。解釋原因。', r'The chef puts a cold steak on the griddle, and the temperature of the griddle drops only slightly. Explain why.',
       r'鐵板的熱容量很大，把能量傳給牛扒時，溫度下降很少。\quad 1',
       r'The griddle has a very large heat capacity, so giving energy to the steak lowers its temperature only slightly. \quad 1', '1')]))
chk(tg / 60, 10.8333333)

Qs = [0, 2, 4, 6, 8, 10]
th = ['20.0', '25.0', '30.0', '34.6', '38.8', '42.4']
Q.append(sq(3,
    r'一名學生把一件物體放在沒有蓋的杯內加熱，記錄所供給的能量 $Q$ 及物體的溫度 $\theta$，結果如下表。',
    r'A student heats an object in an open cup and records the energy supplied $Q$ and the temperature $\theta$ of the object. The results are shown in the table.',
    [P(2, 2, r'利用首三組數據，求物體的熱容量。', r'Using the first three sets of data, find the heat capacity of the object.',
       r'$C=\dfrac{4000}{30.0-20.0}$ \quad 1M\\$=400$ J °C$^{-1}$ \quad 1A',
       r'$C=\dfrac{4000}{30.0-20.0}$ \quad 1M\\$=400$ J °C$^{-1}$ \quad 1A', '1M+1A'),
     P(2, 3, r'$Q$ 超過 4 kJ 後，每供給 2 kJ 溫度上升得愈來愈少。解釋原因。', r'After $Q$ exceeds 4 kJ, the temperature rises less and less for each 2 kJ supplied. Explain why.',
       r'溫度愈高，與四周的溫差愈大，熱散失得愈快。\quad 1\\供給的能量有較多散失到四周，用於升溫的能量較少。\quad 1',
       r'The higher the temperature, the larger the temperature difference with the surroundings, so heat is lost faster. \quad 1\\More of the energy supplied is lost, so less goes into raising the temperature. \quad 1', '1+1'),
     P(1, 2, r'建議一個改善方法，使後段數據更接近首三組數據的趨勢。', r'Suggest one improvement so that the later data follow the trend of the first three sets more closely.',
       r'把杯加蓋或用隔熱物料包裹（減少熱散失）。\quad 1', r'Cover the cup with a lid or wrap it with insulating material (to reduce heat loss). \quad 1', '1')],
    **ttable([('$Q$ / kJ', [str(x) for x in Qs]), ('$\\theta$ / °C', th)],
             [('$Q$ / kJ', [str(x) for x in Qs]), ('$\\theta$ / °C', th)], hw=1.8, cw=1.1)))

# ---- hc S ----
Q.append(s(1, 2, 3,
    r'一個電水壺外殼的熱容量為 520 J °C$^{-1}$。求外殼由 20 °C 加熱至 100 °C 所吸收的能量。',
    r'The body of an electric kettle has a heat capacity of 520 J °C$^{-1}$. Find the energy it absorbs when heated from 20 °C to 100 °C.',
    r'$Q=C\Delta T=520\times(100-20)$ \quad 1M\\$=%s$ J \quad 1A' % sci(520 * 80),
    r'$Q=C\Delta T=520\times(100-20)$ \quad 1M\\$=%s$ J \quad 1A' % sci(520 * 80)))

Q.append(s(1, 2, 3,
    r'一個石舂吸收了 3.15 kJ 的能量後，溫度上升了 7.5 °C。求石舂的熱容量。',
    r'A stone mortar absorbs 3.15 kJ of energy and its temperature rises by 7.5 °C. Find the heat capacity of the mortar.',
    r'$C=\dfrac{Q}{\Delta T}=\dfrac{3150}{7.5}$ \quad 1M\\$=%s$ J °C$^{-1}$ \quad 1A' % g(3150 / 7.5),
    r'$C=\dfrac{Q}{\Delta T}=\dfrac{3150}{7.5}$ \quad 1M\\$=%s$ J °C$^{-1}$ \quad 1A' % g(3150 / 7.5)))

Ch, Er = 95, 2660
Q.append(s(2, 2, 3,
    r'一個暖手包的熱容量為 95 J °C$^{-1}$，初溫為 55 °C。它放出了 2.66 kJ 的能量，求它的末溫。',
    r'A hand warmer has a heat capacity of 95 J °C$^{-1}$ and an initial temperature of 55 °C. It releases 2.66 kJ of energy. Find its final temperature.',
    r'$\Delta T=\dfrac{2660}{95}=%s$ °C \quad 1M\\末溫 $=55-%s=%s$ °C \quad 1A' % (g(Er / Ch), g(Er / Ch), g(55 - Er / Ch)),
    r'$\Delta T=\dfrac{2660}{95}=%s$ °C \quad 1M\\Final temperature $=55-%s=%s$ °C \quad 1A' % (g(Er / Ch), g(Er / Ch), g(55 - Er / Ch))))
chk(55 - Er / Ch, 27)

Q.append(s(2, 2, 3,
    r'一盒剛從雪櫃取出的飯盒（連食物）的熱容量為 1.8 kJ °C$^{-1}$，溫度為 5 °C。微波爐使飯盒及食物吸收了 54 kJ 的能量。求它們的末溫。',
    r'A lunch box (with food) just taken out of a refrigerator has a heat capacity of 1.8 kJ °C$^{-1}$ and a temperature of 5 °C. A microwave oven makes the box and food absorb 54 kJ of energy. Find their final temperature.',
    r'$\Delta T=\dfrac{54\times10^{3}}{1.8\times10^{3}}=30$ °C \quad 1M\\末溫 $=5+30=35$ °C \quad 1A',
    r'$\Delta T=\dfrac{54\times10^{3}}{1.8\times10^{3}}=30$ °C \quad 1M\\Final temperature $=5+30=35$ °C \quad 1A'))

Cb = 12 * CW
Eb = Cb * (37 - 15)
Q.append(s(1, 3, 3,
    r'一個嬰兒浴盆盛有 12 kg 的水。求 (a) 水的熱容量；(b) 把水由 15 °C 加熱至 37 °C 所需的能量。' + WZ,
    r'A baby bath contains 12 kg of water. Find (a) the heat capacity of the water; (b) the energy needed to heat the water from 15 °C to 37 °C.' + WE,
    r'(a) $C=12\times4200=%s$ J °C$^{-1}$ \quad 1A\\(b) $Q=%s\times(37-15)$ \quad 1M\\$=%s$ J \quad 1A' % (sci(Cb), sci(Cb), sci(Eb)),
    r'(a) $C=12\times4200=%s$ J °C$^{-1}$ \quad 1A\\(b) $Q=%s\times(37-15)$ \quad 1M\\$=%s$ J \quad 1A' % (sci(Cb), sci(Cb), sci(Eb))))

Ctot = 900 + 0.20 * 2000
Q.append(s(2, 3, 3,
    r'一個熱容量為 900 J °C$^{-1}$ 的炒鑊盛有 0.20 kg 的食油（比熱容量 = 2000 J kg$^{-1}$ °C$^{-1}$）。鑊和油一同吸收了 $1.04\times10^{5}$ J 的能量。假設沒有熱散失，求溫度上升。',
    r'A wok with a heat capacity of 900 J °C$^{-1}$ contains 0.20 kg of cooking oil (specific heat capacity $=2000$ J kg$^{-1}$ °C$^{-1}$). The wok and oil together absorb $1.04\times10^{5}$ J of energy. Assuming no heat loss, find the temperature rise.',
    r'總熱容量 $=900+0.20\times2000=%s$ J °C$^{-1}$ \quad 1M\\$\Delta T=\dfrac{1.04\times10^{5}}{%s}$ \quad 1M\\$=%s$ °C \quad 1A' % (g(Ctot), g(Ctot), g(1.04e5 / Ctot)),
    r'Total heat capacity $=900+0.20\times2000=%s$ J °C$^{-1}$ \quad 1M\\$\Delta T=\dfrac{1.04\times10^{5}}{%s}$ \quad 1M\\$=%s$ °C \quad 1A' % (g(Ctot), g(Ctot), g(1.04e5 / Ctot))))
chk(1.04e5 / Ctot, 80)

nb = 3.6e6 / (1200 * 300)
Q.append(s(3, 3, 3,
    r'每塊蓄熱磚的熱容量為 1.2 kJ °C$^{-1}$。一部蓄熱式暖爐要在磚塊由 30 °C 加熱至 330 °C 時儲存 3.6 MJ 的能量。最少需要多少塊磚？',
    r'Each storage brick has a heat capacity of 1.2 kJ °C$^{-1}$. A storage heater must store 3.6 MJ of energy when its bricks are heated from 30 °C to 330 °C. What is the minimum number of bricks needed?',
    r'每塊磚儲存 $1200\times(330-30)=%s$ J \quad 1M\\數目 $=\dfrac{3.6\times10^{6}}{%s}$ \quad 1M\\$=%s$ 塊 \quad 1A' % (sci(1200 * 300), sci(1200 * 300), g(nb)),
    r'Each brick stores $1200\times(330-30)=%s$ J \quad 1M\\Number $=\dfrac{3.6\times10^{6}}{%s}$ \quad 1M\\$=%s$ bricks \quad 1A' % (sci(1200 * 300), sci(1200 * 300), g(nb))))
chk(nb, 10)

# =====================================================================
# 課題 mix：混合與熱平衡（MC 16、SQ 10、S 6）
# =====================================================================
T = 'mix'


def tmix(*items):
    """items: (C, θ) → 末溫。"""
    return sum(C * t for C, t in items) / sum(C for C, t in items)


Q.append(mc(1,
    r'把一塊熱金屬放入一杯冷水中。假設沒有熱散失到四周，下列哪一項正確？',
    r'A hot metal block is put into a cup of cold water. Assuming no heat is lost to the surroundings, which of the following is correct?',
    ('金屬失去的能量等於水吸收的能量。', 'The energy lost by the metal equals the energy gained by the water.'),
    [('金屬的溫度下降等於水的溫度上升。', 'The temperature drop of the metal equals the temperature rise of the water.'),
     ('水把「冷」傳給金屬，直至兩者溫度相同。', 'The water transfers "coldness" to the metal until both have the same temperature.'),
     ('能量由金屬傳給水，直至兩者的內能相同。', 'Energy flows from the metal to the water until both have the same internal energy.')],
    r'沒有熱散失時，能量守恆：熱的物體失去的能量 = 冷的物體吸收的能量。@1：兩者熱容量一般不同，溫度變化不同；@2：傳遞的是能量（熱），沒有「冷」；@3：熱平衡時是溫度相同，不是內能相同。',
    r'With no heat loss, energy is conserved: energy lost by the hot object = energy gained by the cold object. @1: their heat capacities are usually different, so their temperature changes differ; @2: it is energy (heat) that is transferred, not "coldness"; @3: at thermal equilibrium the temperatures, not the internal energies, are equal.'))

Q.append(mc(1,
    r'在一個膠盆中，把 0.25 kg、64 °C 的暖水和 0.25 kg、16 °C 的冷水混合。假設沒有熱散失，混合後的溫度是多少？',
    r'In a plastic basin, 0.25 kg of warm water at 64 °C is mixed with 0.25 kg of cold water at 16 °C. Assuming no heat loss, what is the final temperature?',
    '40 °C', ['48 °C', '80 °C', '24 °C'],
    r'質量相同的水，熱的失去的能量 = 冷的吸收的能量，$64-\theta=\theta-16$，$\theta=40$ °C。@1：把兩個溫度之差 48 °C 當作末溫；@2：把兩個溫度相加；@3：只取了溫度差的一半。',
    r'For equal masses of water, $64-\theta=\theta-16$, so $\theta=40$ °C. @1: the temperature difference 48 °C is taken as the final temperature; @2: the two temperatures are added; @3: only half the temperature difference is taken.'))

Q.append(mc(1,
    r'一隻熱雞蛋放入一碗冷水中，一段時間後達至熱平衡。熱平衡時，雞蛋和水必定有相同的',
    r'A hot egg is put into a bowl of cold water. After some time thermal equilibrium is reached. At thermal equilibrium, the egg and the water must have the same',
    ('溫度。', 'temperature.'),
    [('內能。', 'internal energy.'), ('熱容量。', 'heat capacity.'), ('溫度變化。', 'change in temperature.')],
    r'熱平衡時兩者之間不再有淨能量傳遞，因為溫度相同。@1：內能與質量及物料有關，不必相同；@2：熱容量是物體的特性，不會因熱平衡而改變；@3：兩者熱容量不同，溫度變化一般不同。',
    r'At thermal equilibrium there is no net energy transfer between them because their temperatures are equal. @1: internal energy depends on mass and material, so it need not be equal; @2: heat capacity is a property of each object and does not change; @3: with different heat capacities the temperature changes are usually different.'))

m1, t1, m2, t2 = 0.30, 90, 0.60, 15
tf = (m1 * t1 + m2 * t2) / (m1 + m2)
Q.append(mc(2,
    r'把 0.30 kg、90 °C 的熱水倒入 0.60 kg、15 °C 的冷水中。假設沒有熱散失，混合後的溫度是多少？',
    r'0.30 kg of hot water at 90 °C is poured into 0.60 kg of cold water at 15 °C. Assuming no heat loss, what is the final temperature?',
    '%s °C' % g(tf), ['%s °C' % g((t1 + t2) / 2), '%s °C' % g((m2 * t1 + m1 * t2) / (m1 + m2)), '%s °C' % g(tf - t2)],
    r'$0.30\times4200\times(90-\theta)=0.60\times4200\times(\theta-15)$，$\theta=%s$ °C。@1：直接取兩個溫度的平均，忽略了質量不同；@2：把質量對調；@3：這是冷水的溫度上升，不是末溫。' % g(tf),
    r'$0.30\times4200\times(90-\theta)=0.60\times4200\times(\theta-15)$, giving $\theta=%s$ °C. @1: a simple average ignores the different masses; @2: the masses are swapped; @3: this is the temperature rise of the cold water, not the final temperature.' % g(tf)))
chk(tf, 40)

M, th_, tc_, tw = 100, 60, 18, 38
mh = M * (tw - tc_) / (th_ - tc_)
Q.append(mc(2,
    r'熱水爐供應 60 °C 的熱水，凍水的溫度為 18 °C。要調出 100 kg、38 °C 的洗澡水，需要多少熱水？假設沒有熱散失。',
    r'A water heater supplies hot water at 60 °C and the cold water is at 18 °C. How much hot water is needed to make 100 kg of bath water at 38 °C? Assume no heat loss.',
    '%s kg' % sf(mh), ['%s kg' % sf(M - mh), '50.0 kg', '%s kg' % sf(M * tw / th_)],
    r'設熱水質量為 $m$：$m(60-38)=(100-m)(38-18)$，$22m=2000-20m$，$m=%s$ kg。@1：這是凍水的質量；@2：38 °C 不是 18 °C 和 60 °C 的中點，不能平分；@3：用了 $100\times\dfrac{38}{60}$，忽略了凍水的初溫。' % sf(mh),
    r'Let the mass of hot water be $m$: $m(60-38)=(100-m)(38-18)$, $22m=2000-20m$, $m=%s$ kg. @1: this is the mass of cold water; @2: 38 °C is not midway between 18 °C and 60 °C, so the water cannot be split equally; @3: $100\times\dfrac{38}{60}$ ignores the initial temperature of the cold water.' % sf(mh)))

ms, cs, ts, mt, tt_ = 0.040, 450, 25, 0.20, 80
tf = tmix((ms * cs, ts), (mt * CW, tt_))
Q.append(mc(2,
    r'把一隻 0.040 kg、25 °C 的鋼匙放入 0.20 kg、80 °C 的熱茶中。鋼的比熱容量為 450 J kg$^{-1}$ °C$^{-1}$，茶的比熱容量為 4200 J kg$^{-1}$ °C$^{-1}$。假設沒有熱散失到四周，熱平衡時的溫度是多少？',
    r'A steel spoon of mass 0.040 kg at 25 °C is put into 0.20 kg of hot tea at 80 °C. The specific heat capacities of steel and tea are 450 J kg$^{-1}$ °C$^{-1}$ and 4200 J kg$^{-1}$ °C$^{-1}$ respectively. Assuming no heat loss to the surroundings, what is the temperature at thermal equilibrium?',
    '%s °C' % sf(tf), ['%s °C' % sf((ms * ts + mt * tt_) / (ms + mt)), '%s °C' % sf((ts + tt_) / 2), '%s °C' % sf(tmix((ms * CW, ts), (mt * cs, tt_)))],
    r'$0.040\times450\times(\theta-25)=0.20\times4200\times(80-\theta)$，$\theta=%s$ °C。鋼匙熱容量很小，茶溫只下降少許。@1：只按質量加權，忽略了比熱容量；@2：直接取平均；@3：把兩者的比熱容量對調。' % sf(tf),
    r'$0.040\times450\times(\theta-25)=0.20\times4200\times(80-\theta)$, giving $\theta=%s$ °C. The spoon has a small heat capacity, so the tea cools only slightly. @1: weighted by mass only, ignoring specific heat capacities; @2: a simple average; @3: the specific heat capacities are swapped.' % sf(tf)))

mm, tm, mw, tw0, tf0 = 0.30, 150, 0.50, 18, 26
cm_ = mw * CW * (tf0 - tw0) / (mm * (tm - tf0))
Q.append(mc(2,
    r'把一個剛從焗爐取出、0.30 kg、150 °C 的金屬焗盤浸入 0.50 kg、18 °C 的水中，末溫為 26 °C。假設沒有熱散失，該金屬的比熱容量是多少？' + WZ,
    r'A 0.30 kg metal baking tray at 150 °C, just taken out of an oven, is put into 0.50 kg of water at 18 °C. The final temperature is 26 °C. Assuming no heat loss, what is the specific heat capacity of the metal?' + WE,
    '%s %s' % (sf(cm_), CU), ['%s %s' % (sf(mw * CW * 8 / (mm * 150)), CU), '%s %s' % (sf(mw * CW * 8 / (mm * 26)), CU), '%s %s' % (sf(mm * CW * 8 / (mw * 124)), CU)],
    r'$0.30\times c\times(150-26)=0.50\times4200\times(26-18)$，$c=%s$ J kg$^{-1}$ °C$^{-1}$。@1：金屬的溫度變化誤用 150 °C；@2：誤用 26 °C；@3：把兩個質量對調。' % sf(cm_),
    r'$0.30\times c\times(150-26)=0.50\times4200\times(26-18)$, so $c=%s$ J kg$^{-1}$ °C$^{-1}$. @1: 150 °C is wrongly used as the temperature change of the metal; @2: 26 °C is wrongly used; @3: the two masses are swapped.' % sf(cm_)))
chk(cm_, 16800 / 37.2)

Q.append(mcs(2,
    r'把兩件溫度不同的物體互相接觸，並與四周隔熱。下列哪些敍述正確？\\(1) 末溫介乎兩件物體的初溫之間。\\(2) 熱的物體的溫度下降，必定等於冷的物體的溫度上升。\\(3) 熱容量較小的物體，溫度變化較大。',
    r'Two objects at different temperatures are placed in contact and insulated from the surroundings. Which of the following statements are correct?\\(1) The final temperature lies between the two initial temperatures.\\(2) The temperature drop of the hot object must equal the temperature rise of the cold object.\\(3) The object with the smaller heat capacity has the larger temperature change.',
    '13', ['1', '12', '123'],
    r'(1) 正確：能量由熱傳向冷，直至溫度相同，末溫介乎兩者之間。(2) 錯誤：只有熱容量相同時才成立。(3) 正確：兩者交換的能量相同，$\Delta T=\dfrac{Q}{C}$，$C$ 較小的 $\Delta T$ 較大。',
    r'(1) Correct: energy flows from hot to cold until the temperatures are equal, so the final temperature lies between them. (2) Wrong: true only if their heat capacities are equal. (3) Correct: both exchange the same energy, and $\Delta T=\dfrac{Q}{C}$, so the smaller $C$ gives the larger $\Delta T$.'))

Cc, mc0, tc0, mh0, th0 = 80, 0.20, 20, 0.10, 90
tf = tmix((Cc + mc0 * CW, tc0), (mh0 * CW, th0))
Q.append(mc(3,
    r'一個熱容量為 80 J °C$^{-1}$ 的杯盛有 0.20 kg、20 °C 的水，杯與水溫度相同。把 0.10 kg、90 °C 的熱水倒入杯中。假設沒有熱散失到四周，末溫是多少？' + WZ,
    r'A cup with a heat capacity of 80 J °C$^{-1}$ contains 0.20 kg of water at 20 °C, the same temperature as the cup. 0.10 kg of hot water at 90 °C is poured in. Assuming no heat loss to the surroundings, what is the final temperature?' + WE,
    '%s °C' % sf(tf), ['%s °C' % sf((mc0 * tc0 + mh0 * th0) / (mc0 + mh0)), '55.0 °C', '%s °C' % sf(tmix((mc0 * CW - Cc, tc0), (mh0 * CW, th0)))],
    r'$0.10\times4200\times(90-\theta)=(0.20\times4200+80)(\theta-20)$，$420(90-\theta)=920(\theta-20)$，$\theta=%s$ °C。@1：漏了杯的熱容量；@2：直接取 20 °C 與 90 °C 的平均；@3：把杯的熱容量減去了。' % sf(tf),
    r'$0.10\times4200\times(90-\theta)=(0.20\times4200+80)(\theta-20)$, $420(90-\theta)=920(\theta-20)$, giving $\theta=%s$ °C. @1: the cup is left out; @2: a simple average of 20 °C and 90 °C; @3: the heat capacity of the cup is subtracted.' % sf(tf)))

mo, co, to, mw2, tw2 = 0.30, 2000, 70, 0.10, 20
tf = tmix((mo * co, to), (mw2 * CW, tw2))
Q.append(mc(2,
    r'一名學生把 0.30 kg、70 °C 的食油（比熱容量 = 2000 J kg$^{-1}$ °C$^{-1}$）倒入一個盛有 0.10 kg、20 °C 的水的密封隔熱容器中，並不斷搖勻。忽略容器的熱容量及熱散失，熱平衡時的溫度是多少？' + WZ,
    r'A student pours 0.30 kg of cooking oil (specific heat capacity $=2000$ J kg$^{-1}$ °C$^{-1}$) at 70 °C into a sealed insulated container holding 0.10 kg of water at 20 °C, and keeps shaking it. Neglecting the heat capacity of the container and heat loss, what is the temperature at thermal equilibrium?' + WE,
    '%s °C' % sf(tf), ['%s °C' % sf((mo * to + mw2 * tw2) / (mo + mw2)), '45.0 °C', '%s °C' % sf(tmix((mo * CW, to), (mw2 * co, tw2)))],
    r'$0.30\times2000\times(70-\theta)=0.10\times4200\times(\theta-20)$，$600(70-\theta)=420(\theta-20)$，$\theta=%s$ °C。@1：只按質量加權，忽略比熱容量；@2：直接取平均；@3：把油和水的比熱容量對調。' % sf(tf),
    r'$0.30\times2000\times(70-\theta)=0.10\times4200\times(\theta-20)$, $600(70-\theta)=420(\theta-20)$, giving $\theta=%s$ °C. @1: weighted by mass only; @2: a simple average; @3: the specific heat capacities of oil and water are swapped.' % sf(tf)))

Q.append(mc(3,
    r'把一塊熱金屬塊放入一杯冷水中。下圖顯示金屬塊和水的溫度 $\theta$ 隨時間 $t$ 的變化。假設沒有熱散失到四周，金屬塊與水的熱容量之比是多少？',
    r'A hot metal block is put into a cup of cold water. The graph shows how the temperatures $\theta$ of the block and the water vary with time $t$. Assuming no heat loss to the surroundings, what is the ratio of the heat capacities $C_\text{metal}:C_\text{water}$?',
    '1 : 6', ['6 : 1', '1 : 3', '3 : 1'],
    r'由圖，金屬塊由 90 °C 降至 30 °C（$\Delta T=60$ °C），水由 20 °C 升至 30 °C（$\Delta T=10$ °C）。金屬塊的熱容量 $\times\,60=$ 水的熱容量 $\times\,10$，所以兩者之比 $=1:6$。@1：比例倒轉；@2：用了 90 °C 和 30 °C 之比（讀數而非溫度變化）；@3：再倒轉 @2 的比例。',
    r'From the graph, the block falls from 90 °C to 30 °C ($\Delta T=60$ °C) and the water rises from 20 °C to 30 °C ($\Delta T=10$ °C). $C_\text{metal}\times60=C_\text{water}\times10$, so $C_\text{metal}:C_\text{water}=1:6$. @1: ratio inverted; @2: uses the ratio of the readings 30 °C and 90 °C instead of the changes; @3: the inverse of @2.',
    **gfig((r'$t$ / min', r'$\theta$ / °C', [(1.2, 80, '金屬塊', 'right'), (1.6, 24, '水', 'below right')]),
           (r'$t$ / min', r'$\theta$ / °C', [(1.2, 80, 'block', 'right'), (1.6, 24, 'water', 'below right')]),
           10, 2, 100, 20,
           [([(x / 10, 30 + 60 * math.exp(-x / 10 / 1.2)) for x in range(0, 101)], 'thick'),
            ([(x / 10, 30 - 10 * math.exp(-x / 10 / 1.2)) for x in range(0, 101)], 'thick')], u=0.8, minor=4)))

Q.append(mc(1,
    r'一名學生把熱金屬塊放入一杯冷水中，量得的末溫比用公式計出的（假設沒有熱散失）低。下列哪一項最能解釋這結果？',
    r'A student puts a hot metal block into a cup of cold water. The measured final temperature is lower than that calculated (assuming no heat loss). Which of the following best explains this?',
    ('部分能量散失到四周及被杯吸收。', 'Some energy is lost to the surroundings and absorbed by the cup.'),
    [('水的比熱容量在混合時變小。', 'The specific heat capacity of water becomes smaller during mixing.'),
     ('溫度計讀數讀得太早，水還未變冷。', 'The thermometer was read too early, before the water had cooled down.'),
     ('金屬塊的質量在混合時增加了。', 'The mass of the block increased during mixing.')],
    r'金屬塊放出的能量有一部分散失到空氣中或被杯吸收，水得到的能量較少，所以末溫較低。@1：比熱容量是物質的特性，不會因混合改變；@2：水溫在混合時是上升的；@3：質量不會增加。',
    r'Part of the energy released by the block is lost to the air or absorbed by the cup, so the water gains less energy and the final temperature is lower. @1: specific heat capacity is a property of the substance and does not change; @2: the water temperature rises during mixing; @3: the mass does not increase.'))

mmk, cmk, tmk, mw3, tw3 = 0.15, 3900, 80, 1.0, 20
tf = tmix((mmk * cmk, tmk), (mw3 * CW, tw3))
Q.append(mc(2,
    r'為了快速冷卻一樽 0.15 kg、80 °C 的奶（比熱容量 = 3900 J kg$^{-1}$ °C$^{-1}$），一名家長把奶樽放入一盆 1.0 kg、20 °C 的水中。忽略奶樽的熱容量及熱散失到四周，奶最終的溫度是多少？' + WZ,
    r'To cool a 0.15 kg bottle of milk (specific heat capacity $=3900$ J kg$^{-1}$ °C$^{-1}$) at 80 °C quickly, a parent puts the bottle into a basin of 1.0 kg of water at 20 °C. Neglecting the heat capacity of the bottle and heat loss to the surroundings, what is the final temperature of the milk?' + WE,
    '%s °C' % sf(tf), ['%s °C' % sf((mmk * tmk + mw3 * tw3) / (mmk + mw3)), '50.0 °C', '%s °C' % sf(80 - (tf - 20))],
    r'$0.15\times3900\times(80-\theta)=1.0\times4200\times(\theta-20)$，$585(80-\theta)=4200(\theta-20)$，$\theta=%s$ °C。@1：只按質量加權；@2：直接取平均；@3：誤以為奶的溫度下降等於水的溫度上升。' % sf(tf),
    r'$0.15\times3900\times(80-\theta)=1.0\times4200\times(\theta-20)$, $585(80-\theta)=4200(\theta-20)$, giving $\theta=%s$ °C. @1: weighted by mass only; @2: a simple average; @3: assumes the drop in the milk temperature equals the rise in the water temperature.' % sf(tf)))

mb, cb, mw4, tw4, tf4 = 0.20, 450, 0.50, 22, 34
dTb = mw4 * CW * (tf4 - tw4) / (mb * cb)
Tov = tf4 + dTb
Q.append(mc(3,
    r'為估計焗爐的溫度，一名學生把一個 0.20 kg 的鋼球（比熱容量 = 450 J kg$^{-1}$ °C$^{-1}$）放入焗爐一段長時間，然後迅速放入 0.50 kg、22 °C 的水中，水溫升至 34 °C。假設沒有熱散失，焗爐的溫度約是多少？' + WZ,
    r'To estimate the temperature of an oven, a student leaves a 0.20 kg steel ball (specific heat capacity $=450$ J kg$^{-1}$ °C$^{-1}$) in the oven for a long time, then quickly drops it into 0.50 kg of water at 22 °C. The water temperature rises to 34 °C. Assuming no heat loss, what is the approximate temperature of the oven?' + WE,
    '%s °C' % g(Tov), ['%s °C' % g(dTb), '%s °C' % g(dTb + tw4), '%s °C' % g(dTb - tf4)],
    r'$0.20\times450\times\Delta T=0.50\times4200\times(34-22)$，$\Delta T=%s$ °C；鋼球初溫 $=34+%s=%s$ °C，即焗爐溫度。@1：只求出鋼球的溫度下降；@2：加上了水的初溫而不是末溫；@3：把末溫減去而不是加上。' % (g(dTb), g(dTb), g(Tov)),
    r'$0.20\times450\times\Delta T=0.50\times4200\times(34-22)$, so $\Delta T=%s$ °C; initial temperature of ball $=34+%s=%s$ °C, which is the oven temperature. @1: only the temperature drop of the ball is found; @2: the initial (not final) water temperature is added; @3: the final temperature is subtracted instead of added.' % (g(dTb), g(dTb), g(Tov))))
chk(Tov, 314)

Q.append(mc(2,
    r'一名學生把一塊熱銅塊放入一杯冷水中，量得末溫。若他改用兩倍質量、初溫相同的冷水重複實驗（銅塊不變），末溫會怎樣？假設沒有熱散失。',
    r'A student puts a hot copper block into a cup of cold water and measures the final temperature. He repeats the experiment with twice the mass of cold water at the same initial temperature (same copper block). How does the final temperature change? Assume no heat loss.',
    ('較低，更接近水的初溫。', 'It is lower, closer to the initial water temperature.'),
    [('較高，更接近銅塊的初溫。', 'It is higher, closer to the initial temperature of the block.'),
     ('不變，因為銅塊放出的能量不變。', 'It is unchanged, because the block releases the same energy.'),
     ('較低，而且水溫上升的度數加倍。', 'It is lower, and the rise in water temperature is doubled.')],
    r'水的熱容量加倍，吸收能量後溫度上升較少，所以末溫較低，更接近水的初溫。@1 剛好相反；@2：銅塊的溫度下降變大，放出的能量其實增加了，末溫亦會改變；@3：水溫上升減少，不是加倍。',
    r'The heat capacity of the water doubles, so it rises less in temperature, and the final temperature is lower, closer to the initial water temperature. @1 is the opposite; @2: the block now cools more and actually releases more energy, so the final temperature changes; @3: the rise in water temperature decreases rather than doubles.'))

tf3 = tmix((0.20, 10), (0.30, 40), (0.50, 70))
Q.append(mc(3,
    r'在一個隔熱容器內，把三份水混合：0.20 kg、10 °C；0.30 kg、40 °C；0.50 kg、70 °C。假設沒有熱散失，且容器的熱容量可忽略，末溫是多少？',
    r'In an insulated container, three portions of water are mixed: 0.20 kg at 10 °C, 0.30 kg at 40 °C and 0.50 kg at 70 °C. Assuming no heat loss and negligible heat capacity of the container, what is the final temperature?',
    '%s °C' % g(tf3), ['%s °C' % g((10 + 40 + 70) / 3), '%s °C' % g(tmix((0.50, 10), (0.30, 40), (0.20, 70))), '%s °C' % g(tmix((0.20, 10), (0.30, 40)))],
    r'總放出 = 總吸收，相當於按質量加權平均：$\theta=\dfrac{0.20\times10+0.30\times40+0.50\times70}{0.20+0.30+0.50}=%s$ °C。@1：直接取三個溫度的平均；@2：把 10 °C 和 70 °C 的質量對調；@3：只混合了首兩份水。' % g(tf3),
    r'Total energy lost = total energy gained, which gives a mass-weighted average: $\theta=\dfrac{0.20\times10+0.30\times40+0.50\times70}{0.20+0.30+0.50}=%s$ °C. @1: a simple average of the three temperatures; @2: the masses at 10 °C and 70 °C are swapped; @3: only the first two portions are mixed.' % g(tf3)))
chk(tf3, 49)

# ---- mix SQ ----
mcu, ccu, tcu, mw5, tw5 = 0.25, 385, 100, 0.20, 20
tf = tmix((mcu * ccu, tcu), (mw5 * CW, tw5))
Q.append(sq(2,
    r'一名學生把一塊 0.25 kg 的銅塊放在沸水中加熱至 100 °C，然後迅速移入一個發泡膠杯內的 0.20 kg、20 °C 的水中，並不斷攪拌（見下圖）。銅的比熱容量為 385 J kg$^{-1}$ °C$^{-1}$。' + WZ,
    r'A student heats a 0.25 kg copper block in boiling water to 100 °C, then quickly transfers it into 0.20 kg of water at 20 °C in a polystyrene cup and keeps stirring (see the figure). The specific heat capacity of copper is 385 J kg$^{-1}$ °C$^{-1}$.' + WE,
    [P(3, 3, r'假設沒有熱散失，求末溫。', r'Assuming no heat loss, find the final temperature.',
       r'銅失去的熱 = 水吸收的熱 \quad 1M\\$0.25\times385\times(100-\theta)=0.20\times4200\times(\theta-20)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % sf(tf),
       r'Heat lost by copper = heat gained by water \quad 1M\\$0.25\times385\times(100-\theta)=0.20\times4200\times(\theta-20)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % sf(tf), '2M+1A'),
     P(2, 3, r'實際量得的末溫比 (a) 的答案低。提出兩個可能原因。', r'The measured final temperature is lower than the answer in (a). Suggest two possible reasons.',
       r'銅塊由沸水移到杯時散失了熱 \quad 1\\混合時有熱散失到四周（或被杯／溫度計吸收）\quad 1',
       r'The block lost heat while being transferred from the boiling water to the cup. \quad 1\\Heat was lost to the surroundings (or absorbed by the cup/thermometer) during mixing. \quad 1', '1+1'),
     P(1, 2, r'為何要不斷攪拌？', r'Why should the water be stirred continuously?',
       r'使水的溫度均勻，溫度計讀數才代表全杯水的溫度。\quad 1', r'To make the water temperature uniform so that the thermometer reading represents the whole cup of water. \quad 1', '1')],
    **figs(fig_block_beaker)))

Vt, th6, tc6, tw6 = 40, 65, 15, 42
mh6 = Vt * (tw6 - tc6) / (th6 - tc6)
Q.append(sq(2,
    r'一名學生要調出 40 kg、42 °C 的洗澡水。熱水爐供應 65 °C 的熱水，凍水的溫度為 15 °C。',
    r'A student wants to make 40 kg of bath water at 42 °C. The water heater supplies hot water at 65 °C and the cold water is at 15 °C.',
    [P(3, 3, r'假設沒有熱散失，求所需熱水和凍水的質量。', r'Assuming no heat loss, find the masses of hot water and cold water needed.',
       r'設熱水質量為 $m$：$m(65-42)=(40-m)(42-15)$ \quad 1M\\$m=%s$ kg \quad 1A\\凍水 $=40-%s=%s$ kg \quad 1A' % (sf(mh6), sf(mh6), sf(Vt - mh6)),
       r'Let the hot water mass be $m$: $m(65-42)=(40-m)(42-15)$ \quad 1M\\$m=%s$ kg \quad 1A\\Cold water $=40-%s=%s$ kg \quad 1A' % (sf(mh6), sf(mh6), sf(Vt - mh6)), '1M+2A'),
     P(2, 3, r'實際上需要的熱水比 (a) 的答案多。解釋原因，並說出一個方法減少所需的熱水。', r'In practice more hot water is needed than the answer in (a). Explain why, and state one way to reduce the amount of hot water needed.',
       r'熱水流經水管及倒入浴缸時有熱散失到浴缸及空氣。\quad 1\\例如：先關窗／浴缸先用熱水沖暖／縮短放水時間。\quad 1',
       r'Heat is lost to the pipes, the bathtub and the air as the hot water flows in. \quad 1\\E.g. close the window / warm the tub first / fill the tub more quickly. \quad 1', '1+1')]))
chk(mh6, 21.6)

mw7, t7h, t7c = 0.20, 85, 25
Eh = mw7 * CW * (t7h - 55)
tf2 = (2 * mw7 * t7h + mw7 * t7c) / (3 * mw7)
Q.append(sq(1,
    r'兩杯水的質量同為 0.20 kg，溫度分別為 85 °C 和 25 °C。把兩杯水倒在一起並攪勻。假設沒有熱散失。' + WZ,
    r'Two cups of water each have a mass of 0.20 kg; their temperatures are 85 °C and 25 °C. The two cups of water are poured together and stirred. Assume no heat loss.' + WE,
    [P(1, 1, r'寫出末溫。', r'Write down the final temperature.', r'55 °C \quad 1', r'55 °C \quad 1', '1'),
     P(2, 2, r'求熱水放出的能量。', r'Find the energy released by the hot water.',
       r'$Q=0.20\times4200\times(85-55)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Eh), r'$Q=0.20\times4200\times(85-55)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Eh), '1M+1A'),
     P(2, 2, r'若熱水的質量改為 0.40 kg（溫度不變），求新的末溫。', r'If the mass of hot water is changed to 0.40 kg (same temperature), find the new final temperature.',
       r'$0.40(85-\theta)=0.20(\theta-25)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % g(tf2), r'$0.40(85-\theta)=0.20(\theta-25)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % g(tf2), '1M+1A')]))
chk(tf2, 65)

mw8, tw8, tc8, tf8 = 0.15, 80, 20, 72
El8 = mw8 * CW * (tw8 - tf8)
Ccup = El8 / (tf8 - tc8)
Q.append(sq(3,
    r'一名學生把 0.15 kg、80 °C 的熱水倒入一個 20 °C 的陶瓷杯，杯和水很快達至熱平衡，溫度為 72 °C。數據如下表。假設熱水放出的能量全部被杯吸收。' + WZ,
    r'A student pours 0.15 kg of hot water at 80 °C into a ceramic cup at 20 °C. The cup and the water quickly reach thermal equilibrium at 72 °C. The data are shown in the table. Assume all the energy released by the water is absorbed by the cup.' + WE,
    [P(2, 2, r'求熱水放出的能量。', r'Find the energy released by the hot water.',
       r'$Q=0.15\times4200\times(80-72)$ \quad 1M\\$=%s$ J \quad 1A' % g(El8), r'$Q=0.15\times4200\times(80-72)$ \quad 1M\\$=%s$ J \quad 1A' % g(El8), '1M+1A'),
     P(2, 2, r'求杯的熱容量。', r'Find the heat capacity of the cup.',
       r'$C=\dfrac{%s}{72-20}$ \quad 1M\\$=%s$ J °C$^{-1}$ \quad 1A' % (g(El8), sf(Ccup)), r'$C=\dfrac{%s}{72-20}$ \quad 1M\\$=%s$ J °C$^{-1}$ \quad 1A' % (g(El8), sf(Ccup)), '1M+1A'),
     P(2, 3, r'若先用熱水把杯「溫熱」至 60 °C，再倒入同樣 0.15 kg、80 °C 的熱水，求新的末溫。並解釋為何溫杯可使飲品保持較熱。', r'If the cup is first warmed to 60 °C with hot water, and then the same 0.15 kg of water at 80 °C is poured in, find the new final temperature. Explain why warming the cup keeps a drink hotter.',
       r'$630(80-\theta)=%s(\theta-60)$，$\theta=%s$ °C \quad 1A\\杯與熱水的溫差較小，熱水傳給杯的能量較少，溫度下降較少。\quad 1' % (sf(Ccup), sf(tmix((mw8 * CW, 80), (Ccup, 60)))),
       r'$630(80-\theta)=%s(\theta-60)$, $\theta=%s$ °C \quad 1A\\The temperature difference between the cup and the water is smaller, so less energy goes to the cup and the drink cools less. \quad 1' % (sf(Ccup), sf(tmix((mw8 * CW, 80), (Ccup, 60)))), '1A+1')],
    **ttable([('熱水質量', ['0.15 kg']), ('熱水初溫', ['80 °C']), ('杯初溫', ['20 °C']), ('末溫', ['72 °C'])],
             [('mass of hot water', ['0.15 kg']), ('initial water temperature', ['80 °C']), ('initial cup temperature', ['20 °C']), ('final temperature', ['72 °C'])],
             hw=4.6, cw=2.0)))

mcold = 0.35
mhot = mcold * 25 / 35
Ecold = mcold * CW * 25
Q.append(sq(2,
    r'一名學生把一個盛有熱水的金屬罐放入一個盛有 0.35 kg 冷水的燒杯中，用溫度計 A 和 B 分別量度熱水和冷水的溫度（圖 (a)）。圖 (b) 顯示兩者的溫度隨時間的變化。忽略金屬罐的熱容量及熱散失到四周。' + WZ,
    r'A student puts a metal can of hot water into a beaker containing 0.35 kg of cold water. Thermometers A and B measure the temperatures of the hot water and the cold water respectively (Figure (a)). Figure (b) shows how the two temperatures vary with time. Neglect the heat capacity of the can and heat loss to the surroundings.' + WE,
    [P(1, 1, r'寫出兩者達至熱平衡時的溫度。', r'Write down the temperature when thermal equilibrium is reached.', r'40 °C \quad 1', r'40 °C \quad 1', '1'),
     P(2, 2, r'求冷水吸收的能量。', r'Find the energy absorbed by the cold water.',
       r'$Q=0.35\times4200\times(40-15)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ecold), r'$Q=0.35\times4200\times(40-15)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ecold), '1M+1A'),
     P(2, 2, r'求金屬罐內熱水的質量。', r'Find the mass of hot water in the can.',
       r'$m\times4200\times(75-40)=%s$ \quad 1M\\$m=%s$ kg \quad 1A' % (sci(Ecold), sf(mhot, 2)), r'$m\times4200\times(75-40)=%s$ \quad 1M\\$m=%s$ kg \quad 1A' % (sci(Ecold), sf(mhot, 2)), '1M+1A'),
     P(1, 2, r'解釋為何兩條曲線最後都變成水平。', r'Explain why both curves finally become horizontal.',
       r'兩者溫度相同（熱平衡），不再有淨能量傳遞，溫度不再改變。\quad 1', r'Both are at the same temperature (thermal equilibrium), so there is no more net energy transfer and the temperatures stop changing. \quad 1', '1')],
    fig_zh=fig_can_beaker('zh', '(a)').replace(END, '') + r'\begin{scope}[shift={(6.3,0)}]' +
        graph(10, 2, 80, 20, r'$t$ / min', r'$\theta$ / °C',
              [([(x / 10, 40 + 35 * math.exp(-x / 10 / 1.6)) for x in range(101)], 'thick'),
               ([(x / 10, 40 - 25 * math.exp(-x / 10 / 1.6)) for x in range(101)], 'thick')], u=0.8, minor=4,
              labels=[(1.0, 66, 'A', 'right'), (1.0, 22, 'B', 'below right')]).replace(PIC, '').replace(END, '') + r'\end{scope}\node at (8.3,-0.9) {(b)};' + END,
    fig_en=fig_can_beaker('en', '(a)').replace(END, '') + r'\begin{scope}[shift={(6.3,0)}]' +
        graph(10, 2, 80, 20, r'$t$ / min', r'$\theta$ / °C',
              [([(x / 10, 40 + 35 * math.exp(-x / 10 / 1.6)) for x in range(101)], 'thick'),
               ([(x / 10, 40 - 25 * math.exp(-x / 10 / 1.6)) for x in range(101)], 'thick')], u=0.8, minor=4,
              labels=[(1.0, 66, 'A', 'right'), (1.0, 22, 'B', 'below right')]).replace(PIC, '').replace(END, '') + r'\end{scope}\node at (8.3,-0.9) {(b)};' + END))
chk(mhot, 0.25)

ml, tl, mw9, tw9, tf9 = 0.30, 20, 0.10, 80, 40
cl = mw9 * CW * (tw9 - tf9) / (ml * (tf9 - tl))
cl2 = (mw9 * CW * (tw9 - tf9) / (tf9 - tl) - 60) / ml
Q.append(sq(3,
    r'為量度某液體的比熱容量，一名學生把 0.10 kg、80 °C 的熱水倒入一個盛有 0.30 kg、20 °C 液體的容器中，攪勻後末溫為 40 °C。假設沒有熱散失到四周，而熱水與液體不會起化學作用。' + WZ,
    r'To measure the specific heat capacity of a liquid, a student pours 0.10 kg of hot water at 80 °C into a container holding 0.30 kg of the liquid at 20 °C. After stirring the final temperature is 40 °C. Assume no heat loss to the surroundings and no chemical reaction between the water and the liquid.' + WE,
    [P(2, 2, r'忽略容器的熱容量，求液體的比熱容量。', r'Neglecting the heat capacity of the container, find the specific heat capacity of the liquid.',
       r'$0.10\times4200\times(80-40)=0.30\times c\times(40-20)$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(cl),
       r'$0.10\times4200\times(80-40)=0.30\times c\times(40-20)$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(cl), '1M+1A'),
     P(2, 3, r'容器的熱容量其實是 60 J °C$^{-1}$（初溫 20 °C）。求液體比熱容量的修正值。', r'The container actually has a heat capacity of 60 J °C$^{-1}$ (initially at 20 °C). Find the corrected specific heat capacity of the liquid.',
       r'$16\,800=(0.30c+60)\times20$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(cl2),
       r'$16\,800=(0.30c+60)\times20$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % g(cl2), '1M+1A'),
     P(1, 2, r'若實驗中有熱散失到四周，(b) 的修正值會偏高還是偏低？解釋你的答案。', r'If there is heat loss to the surroundings, would the value in (b) be too high or too low? Explain.',
       r'偏高：計算時假設熱水放出的能量全部被液體及容器吸收，實際吸收的較少。\quad 1',
       r'Too high: the calculation assumes all the energy released by the hot water is absorbed by the liquid and container, but they actually absorb less. \quad 1', '1')]))
chk(cl, 2800); chk(cl2, 2600)

Cpot, tp, mb10, tb10 = 5000, 90, 8.0, 18
tf = tmix((Cpot, tp), (mb10 * CW, tb10))
Ep = Cpot * (tp - tf)
Q.append(sq(2,
    r'一煲剛煲好的粥連煲合共熱容量為 5.0 kJ °C$^{-1}$，溫度為 90 °C。為了快些冷卻，廚師把整煲粥放入一盆 8.0 kg、18 °C 的冷水中。忽略熱散失到空氣中。' + WZ,
    r'A pot of freshly cooked congee (pot included) has a total heat capacity of 5.0 kJ °C$^{-1}$ and is at 90 °C. To cool it faster, the cook places the whole pot in a basin containing 8.0 kg of cold water at 18 °C. Neglect heat loss to the air.' + WE,
    [P(2, 3, r'求粥和冷水的末溫。', r'Find the final temperature of the congee and the cold water.',
       r'$5000(90-\theta)=8.0\times4200(\theta-18)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % sf(tf),
       r'$5000(90-\theta)=8.0\times4200(\theta-18)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % sf(tf), '1M+1A'),
     P(1, 2, r'求粥（連煲）放出的能量。', r'Find the energy released by the congee (with pot).',
       r'$Q=5000\times(90-%s)=%s$ J \quad 1A' % (sf(tf), sci(Ep)), r'$Q=5000\times(90-%s)=%s$ J \quad 1A' % (sf(tf), sci(Ep)), '1A'),
     P(2, 3, r'廚師說：「把盆內的水換成同溫度但份量少一半的水，粥會冷得更快更低。」評論這說法。', r'The cook says, "If the basin water is replaced with half the amount of water at the same temperature, the congee will cool faster to a lower temperature." Comment on this statement.',
       r'說法不正確。水的熱容量減半，吸收能量後溫度上升較多，\quad 1\\末溫會較高，粥冷卻後的溫度較高，不是較低。\quad 1',
       r'The statement is wrong. With half the water, the heat capacity of the water is halved and its temperature rises more, \quad 1\\so the final temperature is higher, not lower. \quad 1', '1+1')]))

trials = [(0.10, 80, 0.10, 20, 48.5), (0.10, 80, 0.20, 20, 38.6), (0.20, 80, 0.10, 20, 57.8)]
pred = [tmix((a * CW, b), (c * CW, d)) for a, b, c, d, _ in trials]
Q.append(sq(2,
    r'一名學生在發泡膠杯內把熱水和冷水混合，記錄結果如下表。' + WZ,
    r'A student mixes hot water and cold water in a polystyrene cup and records the results in the table.' + WE,
    [P(2, 2, r'假設沒有熱散失，計算第 2 次試驗的末溫的預期值。', r'Assuming no heat loss, calculate the expected final temperature in trial 2.',
       r'$0.10(80-\theta)=0.20(\theta-20)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % g(pred[1]), r'$0.10(80-\theta)=0.20(\theta-20)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % g(pred[1]), '1M+1A'),
     P(1, 2, r'三次試驗量得的末溫都比預期值低。提出一個原因。', r'The measured final temperatures in all three trials are lower than expected. Give one reason.',
       r'熱水倒入時及混合時有熱散失到四周（或被杯吸收）。\quad 1', r'Heat is lost to the surroundings (or absorbed by the cup) during pouring and mixing. \quad 1', '1'),
     P(2, 3, r'該學生想再做一次試驗，使末溫剛好為 35 °C（熱水 0.10 kg、80 °C；冷水 20 °C）。假設沒有熱散失，求所需冷水的質量。', r'The student wants another trial with a final temperature of exactly 35 °C (hot water 0.10 kg at 80 °C; cold water at 20 °C). Assuming no heat loss, find the mass of cold water needed.',
       r'$0.10(80-35)=m(35-20)$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(0.10 * 45 / 15, 2), r'$0.10(80-35)=m(35-20)$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(0.10 * 45 / 15, 2), '1M+1A')],
    **ttable([('試驗', ['1', '2', '3']), ('熱水（80 °C）/ kg', ['0.10', '0.10', '0.20']), ('冷水（20 °C）/ kg', ['0.10', '0.20', '0.10']), ('量得末溫 / °C', ['48.5', '38.6', '57.8'])],
             [('trial', ['1', '2', '3']), ('hot water (80 °C) / kg', ['0.10', '0.10', '0.20']), ('cold water (20 °C) / kg', ['0.10', '0.20', '0.10']), ('measured final / °C', ['48.5', '38.6', '57.8'])],
             hw=4.4, cw=1.4)))
chk(pred[1], 40)

me, ce, te, mw11, tw11 = 0.060, 3200, 5, 0.50, 75
tf = tmix((me * ce, te), (mw11 * CW, tw11))
tf2e = tmix((2 * me * ce, te), (mw11 * CW, tw11))
Q.append(sq(3,
    r'製作溫泉蛋時，廚師把一隻 0.060 kg、5 °C 的雞蛋（比熱容量 = 3200 J kg$^{-1}$ °C$^{-1}$）放入一個隔熱鍋內的 0.50 kg、75 °C 的熱水中。忽略鍋的熱容量及熱散失。' + WZ,
    r'To make an onsen egg, a cook puts a 0.060 kg egg (specific heat capacity $=3200$ J kg$^{-1}$ °C$^{-1}$) at 5 °C into 0.50 kg of hot water at 75 °C in an insulated pot. Neglect the heat capacity of the pot and heat loss.' + WE,
    [P(2, 3, r'求雞蛋和水的末溫。', r'Find the final temperature of the egg and water.',
       r'$0.060\times3200(\theta-5)=0.50\times4200(75-\theta)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % sf(tf),
       r'$0.060\times3200(\theta-5)=0.50\times4200(75-\theta)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % sf(tf), '1M+1A'),
     P(2, 2, r'若同時放入兩隻相同的雞蛋，求新的末溫。', r'If two identical eggs are put in together, find the new final temperature.',
       r'$2\times0.060\times3200(\theta-5)=0.50\times4200(75-\theta)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % sf(tf2e),
       r'$2\times0.060\times3200(\theta-5)=0.50\times4200(75-\theta)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % sf(tf2e), '1M+1A'),
     P(2, 3, r'溫泉蛋需要水溫保持在約 65 °C 至 70 °C。解釋為何廚師要用大量熱水，而不是一小杯熱水。', r'An onsen egg needs the water to stay at about 65 °C to 70 °C. Explain why the cook uses a lot of hot water rather than a small cup of hot water.',
       r'大量熱水的熱容量大，\quad 1\\把能量傳給冷雞蛋時溫度只下降少許，能保持在所需溫度範圍。\quad 1',
       r'A large amount of water has a large heat capacity, \quad 1\\so its temperature drops only slightly when it gives energy to the cold egg, staying in the required range. \quad 1', '1+1')]))

Q.append(sq(1,
    r'一名學生把一罐 70 °C 的熱水放入一盆 20 °C 的冷水中（見下圖）。',
    r'A student places a can of hot water at 70 °C into a basin of cold water at 20 °C (see the figure).',
    [P(1, 1, r'能量以哪個方向傳遞？', r'In which direction is energy transferred?',
       r'由罐內的熱水傳到盆內的冷水。\quad 1', r'From the hot water in the can to the cold water in the basin. \quad 1', '1'),
     P(1, 2, r'能量傳遞在甚麼時候停止？', r'When does the energy transfer stop?',
       r'當兩者溫度相同（達至熱平衡）時。\quad 1', r'When both reach the same temperature (thermal equilibrium). \quad 1', '1'),
     P(2, 2, r'罐內熱水的熱容量為 840 J °C$^{-1}$，冷水的熱容量為 2520 J °C$^{-1}$。忽略罐的熱容量及熱散失，求末溫。', r'The hot water in the can has a heat capacity of 840 J °C$^{-1}$ and the cold water has 2520 J °C$^{-1}$. Neglecting the can and heat loss, find the final temperature.',
       r'$840(70-\theta)=2520(\theta-20)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % sf(tmix((840, 70), (2520, 20))),
       r'$840(70-\theta)=2520(\theta-20)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % sf(tmix((840, 70), (2520, 20))), '1M+1A')],
    **figs(fig_can_beaker, None)))

# ---- mix S ----
Q.append(s(1, 2, 3,
    r'把 0.40 kg、75 °C 的熱水與 0.10 kg、15 °C 的冷水混合。假設沒有熱散失，求末溫。',
    r'0.40 kg of hot water at 75 °C is mixed with 0.10 kg of cold water at 15 °C. Assuming no heat loss, find the final temperature.',
    r'$0.40(75-\theta)=0.10(\theta-15)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % g(tmix((0.4, 75), (0.1, 15))),
    r'$0.40(75-\theta)=0.10(\theta-15)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % g(tmix((0.4, 75), (0.1, 15)))))
chk(tmix((0.4, 75), (0.1, 15)), 63)

tfa = tmix((0.12 * 900, 150), (0.30 * CW, 25))
Q.append(s(2, 3, 3,
    r'把一塊 0.12 kg、150 °C 的鋁塊（比熱容量 = 900 J kg$^{-1}$ °C$^{-1}$）放入 0.30 kg、25 °C 的水中。假設沒有熱散失，求末溫。' + WZ,
    r'A 0.12 kg aluminium block (specific heat capacity $=900$ J kg$^{-1}$ °C$^{-1}$) at 150 °C is put into 0.30 kg of water at 25 °C. Assuming no heat loss, find the final temperature.' + WE,
    r'鋁失去的熱 = 水吸收的熱 \quad 1M\\$0.12\times900(150-\theta)=0.30\times4200(\theta-25)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % sf(tfa),
    r'Heat lost by aluminium = heat gained by water \quad 1M\\$0.12\times900(150-\theta)=0.30\times4200(\theta-25)$ \quad 1M\\$\theta=%s$ °C \quad 1A' % sf(tfa)))

mcw = 0.36 * (85 - 45) / (45 - 15)
Q.append(s(2, 2, 3,
    r'沖調嬰兒奶粉前，要把 0.36 kg、85 °C 的熱開水冷卻至 45 °C。需要加入多少 15 °C 的冷開水？假設沒有熱散失。',
    r'Before making infant formula, 0.36 kg of boiled water at 85 °C must be cooled to 45 °C. What mass of cooled boiled water at 15 °C must be added? Assume no heat loss.',
    r'$0.36(85-45)=m(45-15)$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(mcw), r'$0.36(85-45)=m(45-15)$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(mcw)))
chk(mcw, 0.48)

cst = 0.5 * CW * 10 / (0.4 * 55)
Q.append(s(2, 2, 3,
    r'把一塊 0.40 kg、85 °C 的石頭放入 0.50 kg、20 °C 的水中，末溫為 30 °C。假設沒有熱散失，求石頭的比熱容量。' + WZ,
    r'A 0.40 kg stone at 85 °C is put into 0.50 kg of water at 20 °C. The final temperature is 30 °C. Assuming no heat loss, find the specific heat capacity of the stone.' + WE,
    r'$0.40\times c\times(85-30)=0.50\times4200\times(30-20)$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % sf(cst),
    r'$0.40\times c\times(85-30)=0.50\times4200\times(30-20)$ \quad 1M\\$c=%s$ J kg$^{-1}$ °C$^{-1}$ \quad 1A' % sf(cst)))

tfc = tmix((0.25 * CW + 0.12 * 390, 18), (0.15 * CW, 75))
Q.append(s(3, 3, 3,
    r'一個 0.12 kg 的銅量熱器（比熱容量 = 390 J kg$^{-1}$ °C$^{-1}$）盛有 0.25 kg、18 °C 的水。把 0.15 kg、75 °C 的熱水倒入量熱器中。假設沒有熱散失到四周，求末溫。' + WZ,
    r'A copper calorimeter of mass 0.12 kg (specific heat capacity $=390$ J kg$^{-1}$ °C$^{-1}$) contains 0.25 kg of water at 18 °C. 0.15 kg of hot water at 75 °C is poured into the calorimeter. Assuming no heat loss to the surroundings, find the final temperature.' + WE,
    r'$0.15\times4200(75-\theta)=(0.25\times4200+0.12\times390)(\theta-18)$ \quad 1M+1M\\$\theta=%s$ °C \quad 1A' % sf(tfc),
    r'$0.15\times4200(75-\theta)=(0.25\times4200+0.12\times390)(\theta-18)$ \quad 1M+1M\\$\theta=%s$ °C \quad 1A' % sf(tfc)))
chk(tfc, (0.15 * 4200 * 75 + (1050 + 46.8) * 18) / (630 + 1050 + 46.8))

thot = 50 + 0.2 * 30 / 0.3
Q.append(s(2, 2, 3,
    r'把 0.30 kg 的熱水與 0.20 kg、20 °C 的冷水混合，末溫為 50 °C。假設沒有熱散失，求熱水的初溫。',
    r'0.30 kg of hot water is mixed with 0.20 kg of cold water at 20 °C. The final temperature is 50 °C. Assuming no heat loss, find the initial temperature of the hot water.',
    r'$0.30(T-50)=0.20(50-20)$ \quad 1M\\$T=%s$ °C \quad 1A' % g(thot), r'$0.30(T-50)=0.20(50-20)$ \quad 1M\\$T=%s$ °C \quad 1A' % g(thot)))
chk(thot, 70)

# =====================================================================
# 課題 app：比熱容量的應用（MC 17、SQ 10、S 7）
# =====================================================================
T = 'app'

Q.append(mc(1,
    r'汽車引擎用水（加入防凍劑）作冷卻劑，主要原因是水',
    r'Water (with antifreeze added) is used as the coolant in a car engine mainly because water',
    ('的比熱容量高，吸收大量能量時溫度上升較少。', 'has a high specific heat capacity, so its temperature rises only a little when it absorbs a lot of energy.'),
    [('的比熱容量低，很快便會變熱把熱帶走。', 'has a low specific heat capacity, so it heats up quickly and carries heat away.'),
     ('是熱的不良導體，可阻止熱傳到引擎。', 'is a poor conductor of heat and stops heat reaching the engine.'),
     ('的沸點很低，容易把熱帶走。', 'has a very low boiling point, so it carries heat away easily.')],
    r'$Q=mc\Delta T$：$c$ 高，每 kg 冷卻劑每升高 1 °C 可吸收較多能量，所以能帶走大量熱而本身溫度不會升得太高。@1：比熱容量低反而吸熱少；@2：冷卻劑的作用是吸收引擎的熱，不是阻隔；@3：水的沸點並不低，而且冷卻劑不應沸騰。',
    r'$Q=mc\Delta T$: with a high $c$, each kg of coolant absorbs more energy per °C rise, so it can carry away a lot of heat without becoming too hot. @1: a low $c$ would absorb less energy; @2: the coolant is meant to absorb heat from the engine, not block it; @3: water does not have a low boiling point, and the coolant should not boil.'))

Q.append(mc(1,
    r'在晴朗的夏天，沙灘的沙和海水吸收差不多相同的太陽能量，但中午時沙比海水熱得多。這主要是因為',
    r'On a sunny summer day, the sand on a beach and the sea water absorb about the same solar energy, but at noon the sand is much hotter than the sea water. This is mainly because',
    ('沙的比熱容量比水的低。', 'sand has a lower specific heat capacity than water.'),
    [('沙的比熱容量比水的高。', 'sand has a higher specific heat capacity than water.'),
     ('沙的質量比海水大。', 'the sand has a larger mass than the sea water.'),
     ('沙會反射所有陽光。', 'sand reflects all the sunlight.')],
    r'$\Delta T=\dfrac{Q}{mc}$：吸收相近能量時，比熱容量低的沙溫度上升得多。@1 剛好相反；@2：質量大反而溫度上升較少；@3：若沙反射所有陽光，它便不會變熱。',
    r'$\Delta T=\dfrac{Q}{mc}$: for similar energy absorbed, sand with its lower specific heat capacity rises more in temperature. @1 is the opposite; @2: a larger mass would give a smaller rise; @3: if sand reflected all sunlight it would not get hot.'))

Q.append(mc(1,
    r'與內陸城市相比，沿海城市一天內的最高與最低溫度之差通常較小。這主要是因為',
    r'Compared with an inland city, the difference between the maximum and minimum temperatures in a day is usually smaller in a coastal city. This is mainly because',
    ('海水的比熱容量高，日間吸熱及晚上放熱時溫度變化都較小。', 'sea water has a high specific heat capacity, so its temperature changes little when absorbing heat by day and releasing heat at night.'),
    [('海水的比熱容量低，很快便吸收及放出熱。', 'sea water has a low specific heat capacity, so it absorbs and releases heat quickly.'),
     ('沿海城市日照時間較短。', 'coastal cities have fewer hours of sunshine.'),
     ('海水會阻擋所有陽光照射陸地。', 'the sea blocks all sunlight from reaching the land.')],
    r'海水比熱容量高（而且數量龐大），日間吸收大量能量溫度只升少許，晚上放出能量溫度只降少許，使附近陸地的溫度變化也較小。@1：比熱容量低會令溫度變化更大；@2、@3：與比熱容量無關，亦不符事實。',
    r'Sea water has a high specific heat capacity (and a huge mass). By day it absorbs a lot of energy with only a small rise, and at night it releases energy with only a small drop, so nearby land also has smaller temperature changes. @1: a low $c$ would cause larger changes; @2 and @3 are unrelated to specific heat capacity and untrue.'))

Q.append(mc(1,
    r'炒菜用的鐵鑊通常造得很薄。從熱容量的角度看，這設計的主要好處是',
    r'Iron woks for stir-frying are usually made very thin. In terms of heat capacity, the main advantage of this design is that',
    ('鑊的熱容量小，可以很快被加熱至高溫。', 'the wok has a small heat capacity, so it can be heated to a high temperature quickly.'),
    [('鑊的熱容量大，可以儲存大量能量。', 'the wok has a large heat capacity, so it stores a lot of energy.'),
     ('鑊的比熱容量會變小。', 'the specific heat capacity of the wok becomes smaller.'),
     ('鑊柄不會變熱。', 'the handle will not get hot.')],
    r'薄鑊質量小，$C=mc$ 小，吸收相同能量時溫度上升得多，很快便達至高溫。@1 剛好相反；@2：比熱容量是物料的特性，不會因厚薄改變；@3：鑊柄是否變熱主要與柄的物料（導熱性）有關。',
    r'A thin wok has a small mass, so $C=mc$ is small and its temperature rises a lot for the energy absorbed, reaching a high temperature quickly. @1 is the opposite; @2: specific heat capacity is a property of the material and does not depend on thickness; @3: whether the handle gets hot depends mainly on the handle material (its conductivity).'))

Q.append(mc(2,
    r'兩個相同的暖水袋分別注入 1.0 kg 的熱水和 1.0 kg 的熱油，初溫相同。水和油的比熱容量分別為 4200 J kg$^{-1}$ °C$^{-1}$ 和 2000 J kg$^{-1}$ °C$^{-1}$。兩者同樣冷卻 30 °C 時，水放出的能量是油的多少倍？',
    r'Two identical hot-water bottles are filled with 1.0 kg of hot water and 1.0 kg of hot oil respectively, at the same initial temperature. The specific heat capacities of water and oil are 4200 J kg$^{-1}$ °C$^{-1}$ and 2000 J kg$^{-1}$ °C$^{-1}$. When both cool by 30 °C, how many times as much energy does the water release as the oil?',
    '2.1', ['0.48', '1.0', '4.4'],
    r'$m$ 和 $\Delta T$ 相同，$Q\propto c$：$\dfrac{4200}{2000}=2.1$。@1：比例倒轉；@2：以為質量和溫度變化相同便放出相同能量；@3：把比例平方。',
    r'With the same $m$ and $\Delta T$, $Q\propto c$: $\dfrac{4200}{2000}=2.1$. @1: ratio inverted; @2: assumes equal mass and temperature change give equal energy; @3: the ratio is squared.'))

Q.append(mcs(2,
    r'下列有關海洋與陸地溫度的敍述，哪些正確？\\(1) 在晴天的日間，陸地溫度上升得比海水快。\\(2) 晚上，海水的溫度通常比陸地高。\\(3) 海水能令沿海地區的氣溫變化較小。',
    r'Which of the following statements about the temperatures of the sea and the land are correct?\\(1) On a sunny day, the land warms up faster than the sea.\\(2) At night, the sea is usually warmer than the land.\\(3) The sea makes the temperature changes in coastal areas smaller.',
    '123', ['1', '12', '23'],
    r'海水比熱容量高：日間吸熱升溫慢，(1) 正確；晚上放熱降溫亦慢，所以比陸地暖，(2) 正確；因此沿海地區溫度變化較小，(3) 正確。',
    r'Sea water has a high specific heat capacity: it warms slowly by day, so (1) is correct; it cools slowly at night and stays warmer than the land, so (2) is correct; hence coastal temperature changes are smaller, so (3) is correct.'))

Q.append(mc(2,
    r'沙漠的日夜溫差往往超過 30 °C，而熱帶雨林的日夜溫差通常少於 10 °C。下列哪一項是主要原因之一？',
    r'The day–night temperature difference in a desert often exceeds 30 °C, while in a tropical rainforest it is usually less than 10 °C. Which of the following is one main reason?',
    ('雨林的地面及空氣含大量水分，水的比熱容量高。', 'The ground and air in a rainforest contain a lot of water, which has a high specific heat capacity.'),
    [('沙的比熱容量比水的高。', 'Sand has a higher specific heat capacity than water.'),
     ('沙漠晚上沒有能量散失。', 'There is no energy loss in a desert at night.'),
     ('雨林吸收的太陽能量比沙漠多得多。', 'A rainforest absorbs much more solar energy than a desert.')],
    r'水的比熱容量高，含水量高的雨林吸熱及放熱時溫度變化都較小；乾燥的沙比熱容量低，溫度變化大。@1 剛好相反；@2：沙漠晚上散熱很快，所以才會很冷；@3：吸收更多能量只會令溫度上升更多，不能解釋溫差較小。',
    r'Water has a high specific heat capacity, so the wet rainforest changes temperature little when absorbing or releasing heat, while dry sand with a low $c$ changes a lot. @1 is the opposite; @2: a desert loses heat quickly at night, which is why it gets cold; @3: absorbing more energy would cause larger rises, not smaller differences.'))

Q.append(mcfix(2,
    r'一名學生想用下列其中一種物料製作暖包。四種物料的質量相同，並會由相同的溫度冷卻至相同的溫度。根據下表，哪一種物料放出的能量最多？',
    r'A student wants to make a heat pack using one of the materials below. Equal masses of the four materials will cool from the same temperature to the same temperature. Based on the table, which material releases the most energy?',
    [('物料 W', 'Material W'), ('物料 X', 'Material X'), ('物料 Y', 'Material Y'), ('物料 Z', 'Material Z')], 'B',
    r'$Q=mc\Delta T$，$m$ 和 $\Delta T$ 相同時，$Q\propto c$。X 的比熱容量最高（3500 J kg$^{-1}$ °C$^{-1}$），放出能量最多。注意不要選密度最高或熔點最高的物料。',
    r'$Q=mc\Delta T$. With the same $m$ and $\Delta T$, $Q\propto c$. X has the highest specific heat capacity (3500 J kg$^{-1}$ °C$^{-1}$), so it releases the most energy. Do not choose by density or melting point.',
    **ttable([('物料', ['W', 'X', 'Y', 'Z']), ('比熱容量 / ' + CU, ['880', '3500', '1300', '450']), ('密度 / kg m$^{-3}$', ['2600', '1100', '950', '7800'])],
             [('material', ['W', 'X', 'Y', 'Z']), ('s.h.c. / ' + CU, ['880', '3500', '1300', '450']), ('density / kg m$^{-3}$', ['2600', '1100', '950', '7800'])],
             hw=4.4, cw=1.3)))
CHECK.append((['W', 'X', 'Y', 'Z'], 'X', 'B'))

fr, dT = 0.50, 8
Pw = fr * CW * dT
Q.append(mc(2,
    r'一個數據中心用水冷卻伺服器。每秒有 0.50 kg 的水流過伺服器，水溫上升 8.0 °C。水每秒從伺服器帶走多少能量？' + WZ,
    r'A data centre uses water to cool its servers. 0.50 kg of water flows past the servers every second, and the water temperature rises by 8.0 °C. How much energy does the water carry away from the servers per second?' + WE,
    '$%s$ W' % sci(Pw), ['$%s$ W' % sci(CW * dT), '$%s$ W' % sci(fr * CW), '%s W' % sf(Pw / 1000)],
    r'每秒帶走的能量 $=\dfrac{m}{t}c\Delta T=0.50\times4200\times8.0=%s$ W。@1：漏了每秒的質量 0.50 kg；@2：漏了溫度上升；@3：把 kW 數值當作 W。' % sci(Pw),
    r'Energy per second $=\dfrac{m}{t}c\Delta T=0.50\times4200\times8.0=%s$ W. @1: the mass per second 0.50 kg is left out; @2: the temperature rise is left out; @3: the value in kW is taken as W.' % sci(Pw)))
chk(Pw, 16800)

Q.append(mc(1,
    r'自助餐的保溫碟下面放了一塊厚重的陶瓷板，陶瓷板預先加熱。陶瓷板能令食物保持溫暖一段時間，主要是因為它',
    r'At a buffet, a thick heavy ceramic plate is placed under the serving dish and is preheated. The ceramic plate keeps the food warm for some time mainly because it',
    ('的熱容量大，冷卻時可放出大量能量。', 'has a large heat capacity and releases a lot of energy as it cools.'),
    [('的熱容量小，很快便變熱。', 'has a small heat capacity and heats up quickly.'),
     ('是熱的良導體，可把熱迅速傳走。', 'is a good conductor of heat and conducts heat away quickly.'),
     ('可以自己產生熱。', 'can produce heat by itself.')],
    r'厚重的陶瓷板質量大，熱容量大；預熱後每冷卻 1 °C 都放出大量能量，持續給食物供熱。@1：熱容量小會很快冷卻；@2：把熱迅速傳走不能保溫；@3：陶瓷板本身不會產生能量。',
    r'The thick plate is massive and has a large heat capacity. After preheating it releases a lot of energy for every 1 °C it cools, keeping the food warm. @1: a small heat capacity would cool quickly; @2: conducting heat away quickly does not keep food warm; @3: the plate cannot produce energy by itself.'))

cs_, cw_, dTw = 830, 4200, 2.0
dTs = cw_ * dTw / cs_
Q.append(mc(3,
    r'在一個晴天，同一面積的沙灘表層 1.0 kg 的沙和海面 1.0 kg 的海水吸收了相同的太陽能量，海水的溫度上升了 2.0 °C。沙和海水的比熱容量分別為 830 J kg$^{-1}$ °C$^{-1}$ 和 4200 J kg$^{-1}$ °C$^{-1}$。假設沒有熱散失，沙的溫度上升多少？',
    r'On a sunny day, 1.0 kg of surface sand on a beach and 1.0 kg of surface sea water absorb the same solar energy. The temperature of the sea water rises by 2.0 °C. The specific heat capacities of sand and sea water are 830 J kg$^{-1}$ °C$^{-1}$ and 4200 J kg$^{-1}$ °C$^{-1}$. Assuming no heat loss, by how much does the temperature of the sand rise?',
    '%s °C' % sf(dTs), ['%s °C' % sf(cs_ * dTw / cw_, 2), '2.0 °C', '%s °C' % sf(dTs + dTw)],
    r'$Q$ 和 $m$ 相同，$\Delta T\propto\dfrac{1}{c}$：$\Delta T_{沙}=2.0\times\dfrac{4200}{830}=%s$ °C。@1：比例倒轉；@2：以為吸收相同能量便升溫相同；@3：再加上了海水的溫度上升。'.replace(r'\Delta T_{沙}', r'\Delta T') % sf(dTs),
    r'With the same $Q$ and $m$, $\Delta T\propto\dfrac{1}{c}$: $\Delta T=2.0\times\dfrac{4200}{830}=%s$ °C. @1: ratio inverted; @2: assumes the same energy gives the same rise; @3: the rise of the sea water is added again.' % sf(dTs)))

Q.append(mc(1,
    r'下列哪一項「不是」利用水的比熱容量高的例子？',
    r'Which of the following is NOT an example of making use of the high specific heat capacity of water?',
    ('用銅造煮食鍋的鍋底。', 'Using copper for the base of a cooking pot.'),
    [('用水作汽車引擎的冷卻劑。', 'Using water as the coolant in a car engine.'),
     ('在暖水袋內注入熱水。', 'Filling a hot-water bottle with hot water.'),
     ('發電廠用大量海水冷卻設備。', 'A power station using a large amount of sea water to cool its equipment.')],
    r'用銅造鍋底是因為銅是熱的良導體（而且比熱容量低，升溫快），與水的比熱容量無關。其餘三項都利用水的比熱容量高：吸收或放出大量能量時溫度變化小。',
    r'Copper is used for pot bases because it is a good conductor of heat (and has a low specific heat capacity, heating quickly), which has nothing to do with water. The other three all use the high specific heat capacity of water: it absorbs or releases a lot of energy with a small temperature change.'))

Q.append(mc(2,
    r'把質量相同、初溫相同的水和食油分別放在兩個相同的爐頭上加熱。食油的溫度上升得較快，這是因為',
    r'Equal masses of water and cooking oil at the same initial temperature are heated on two identical burners. The temperature of the oil rises faster because',
    ('食油的比熱容量較低。', 'cooking oil has a lower specific heat capacity.'),
    [('食油的比熱容量較高。', 'cooking oil has a higher specific heat capacity.'),
     ('食油吸收的能量較少。', 'the oil absorbs less energy.'),
     ('食油的沸點較高。', 'the oil has a higher boiling point.')],
    r'爐頭相同，每秒供給的能量相同；$\dfrac{\Delta T}{t}=\dfrac{P}{mc}$，$m$ 相同時 $c$ 較低的食油升溫較快。@1 剛好相反；@2：吸收較少能量會升溫較慢；@3：沸點高只表示可以加熱到較高溫度，不影響升溫快慢。',
    r'The burners are identical, so energy is supplied at the same rate. $\dfrac{\Delta T}{t}=\dfrac{P}{mc}$; with the same $m$, the oil with the lower $c$ heats faster. @1 is the opposite; @2: absorbing less energy would heat it more slowly; @3: a higher boiling point only means it can reach a higher temperature, not how fast it heats.'))

mf, t1, t2, hrs = 60, 45, 30, 3
Pf = mf * CW * (t1 - t2) / (hrs * 3600)
Q.append(mc(3,
    r'地暖系統的地下水管內共有 60 kg 的熱水。關掉鍋爐後，水在 3 小時內由 45 °C 冷卻至 30 °C，把能量放到房間。水放熱的平均功率是多少？' + WZ,
    r'The underfloor heating pipes contain 60 kg of hot water. After the boiler is switched off, the water cools from 45 °C to 30 °C in 3 hours, releasing energy to the room. What is the average power at which the water releases energy?' + WE,
    '%s W' % g(Pf), ['$%s$ W' % sci(mf * CW * 15 / hrs), '%s W' % g(mf * CW * 45 / (hrs * 3600)), '%s W' % g(mf * CW * 15 / (hrs * 60))],
    r'放出能量 $=60\times4200\times(45-30)=%s$ J；$P=\dfrac{%s}{3\times3600}=%s$ W。@1：時間沒有換成秒；@2：誤用 45 °C 作溫度變化；@3：時間只換成了分鐘。' % (sci(mf * CW * 15), sci(mf * CW * 15), g(Pf)),
    r'Energy released $=60\times4200\times(45-30)=%s$ J; $P=\dfrac{%s}{3\times3600}=%s$ W. @1: the time is not converted to seconds; @2: 45 °C is wrongly used as the temperature change; @3: the time is converted only to minutes.' % (sci(mf * CW * 15), sci(mf * CW * 15), g(Pf))))
chk(Pf, 350)

mg, cg, t1, t2 = 0.30, 3500, 2, 22
Eg = mg * cg * (t2 - t1)
Q.append(mc(2,
    r'一個運動用冷敷袋內有 0.30 kg 的凝膠（比熱容量 = 3500 J kg$^{-1}$ °C$^{-1}$）。冷敷袋由 2 °C 回暖至 22 °C 期間，從受傷部位吸收了多少能量？假設能量全部來自受傷部位。',
    r'A sports cold pack contains 0.30 kg of gel (specific heat capacity $=3500$ J kg$^{-1}$ °C$^{-1}$). How much energy does it absorb from an injured part of the body as it warms from 2 °C to 22 °C? Assume all the energy comes from the injured part.',
    '%s J' % g(Eg), ['%s J' % g(mg * cg * t2), '%s J' % g(mg * cg * (t2 + t1)), '%s J' % g(Eg / 1000)],
    r'$Q=mc\Delta T=0.30\times3500\times(22-2)=%s$ J。@1：誤用末溫 22 °C；@2：把兩個溫度相加；@3：把 kJ 數值當作 J。' % g(Eg),
    r'$Q=mc\Delta T=0.30\times3500\times(22-2)=%s$ J. @1: the final temperature 22 °C is used; @2: the two temperatures are added; @3: the value in kJ is taken as J.' % g(Eg)))
chk(Eg, 21000)

Q.append(mcs(3,
    r'一個炒鑊的鑊身用薄鐵造成，鑊柄用木造成。下列哪些敍述正確？\\(1) 薄鐵鑊身熱容量小，能很快被加熱。\\(2) 木的比熱容量較高，所以木柄吸收相同能量時溫度上升較少。\\(3) 鑊身質量愈大，加熱至相同溫度所需的時間愈短。',
    r'A wok has a thin iron body and a wooden handle. Which of the following statements are correct?\\(1) The thin iron body has a small heat capacity and can be heated quickly.\\(2) Wood has a higher specific heat capacity, so the wooden handle rises less in temperature for the same energy absorbed.\\(3) The larger the mass of the wok body, the shorter the time needed to heat it to the same temperature.',
    '12', ['1', '13', '23'],
    r'(1) 正確：熱容量小，所需能量少。(2) 正確：$\Delta T=\dfrac{Q}{mc}$，$c$ 高則升溫少（加上木是熱的不良導體，所以木柄不燙手）。(3) 錯誤：質量愈大，熱容量愈大，所需時間愈長。',
    r'(1) Correct: a small heat capacity needs little energy. (2) Correct: $\Delta T=\dfrac{Q}{mc}$, so a high $c$ gives a small rise (and wood is also a poor conductor, so the handle stays cool). (3) Wrong: a larger mass gives a larger heat capacity and needs a longer time.'))

Q.append(mc(1,
    r'在晴朗無雲的晚上，海邊的陸地降溫比海水快。這是因為',
    r'On a clear night, the land near the sea cools down faster than the sea water. This is because',
    ('陸地的比熱容量較低，放出相同能量時溫度下降較多。', 'the land has a lower specific heat capacity, so its temperature drops more for the same energy released.'),
    [('陸地的比熱容量較高，放出相同能量時溫度下降較多。', 'the land has a higher specific heat capacity, so its temperature drops more for the same energy released.'),
     ('海水晚上會吸收陸地的熱。', 'the sea absorbs heat from the land at night.'),
     ('晚上陸地的質量減少。', 'the mass of the land decreases at night.')],
    r'$\Delta T=\dfrac{Q}{mc}$：放出相近能量時，比熱容量較低的陸地溫度下降較多。@1：比熱容量高會令溫度下降較少；@2：晚上海水比陸地暖，熱不會由較冷的陸地流向較暖的海水；@3：質量不會改變。',
    r'$\Delta T=\dfrac{Q}{mc}$: for similar energy released, the land with its lower specific heat capacity cools more. @1: a higher $c$ would give a smaller drop; @2: at night the sea is warmer than the land, so heat does not flow from the colder land to the warmer sea; @3: the mass does not change.'))

# ---- app SQ ----
def land(h):
    return 27 - 7 * math.cos(2 * math.pi * (h - 2) / 24)


def sea(h):
    return 25.5 - 1.5 * math.cos(2 * math.pi * (h - 4) / 24)


Q.append(sq(2,
    r'下圖顯示香港某個夏日沿海地區的陸地表面溫度和海面溫度在一天內的變化。',
    r'The graph shows how the land surface temperature and the sea surface temperature in a coastal area of Hong Kong vary over a summer day.',
    [P(2, 3, r'哪一條曲線代表陸地？用比熱容量解釋你的答案。', r'Which curve represents the land? Explain your answer using specific heat capacity.',
       r'曲線 P \quad 1\\陸地比熱容量較低，吸收／放出相同能量時溫度變化較大，所以一天內溫度變化較大。\quad 1',
       r'Curve P \quad 1\\The land has a lower specific heat capacity, so it changes temperature more for the same energy absorbed/released, giving a larger daily variation. \quad 1', '1+1'),
     P(1, 2, r'估計陸地一天內的最高與最低溫度之差。', r'Estimate the difference between the maximum and minimum land temperatures in the day.',
       r'約 14 °C（34 °C $-$ 20 °C）\quad 1', r'About 14 °C (34 °C $-$ 20 °C) \quad 1', '1'),
     P(2, 3, r'在大約甚麼時間海面比陸地暖？解釋為何晚上海水比陸地暖。', r'At roughly what times is the sea warmer than the land? Explain why the sea is warmer than the land at night.',
       r'約晚上 8 時半至翌日早上 6 時半（夜間）\quad 1\\海水比熱容量高，晚上放出能量時溫度下降較少，所以比陸地暖。\quad 1',
       r'From about 8:30 p.m. to 6:30 a.m. (at night) \quad 1\\Sea water has a high specific heat capacity, so it cools less when releasing energy at night and stays warmer than the land. \quad 1', '1+1')],
    **gfig((r'時間 / h', r'溫度 / °C', [(14, 34.5, 'P', 'above'), (16, 27.3, 'Q', 'above')]),
           (r'time / h', r'temperature / °C', [(14, 34.5, 'P', 'above'), (16, 27.3, 'Q', 'above')]),
           24, 4, 36, 6,
           [([(x / 4, land(x / 4)) for x in range(97)], 'thick'), ([(x / 4, sea(x / 4)) for x in range(97)], 'thick,dashed')],
           u=0.85, minor=6)))

fr2, cc2, tin, tout = 0.40, 3800, 95, 80
Pr = fr2 * cc2 * (tin - tout)
Pr2 = Pr / (2400 * fr2)
Q.append(sq(2,
    r'下圖顯示一部汽車的冷卻系統。冷卻液以每秒 0.40 kg 流過引擎，離開引擎時為 95 °C，經散熱器冷卻後以 80 °C 流回引擎。冷卻液的比熱容量為 3800 J kg$^{-1}$ °C$^{-1}$。',
    r'The figure shows the cooling system of a car. Coolant flows through the engine at 0.40 kg per second. It leaves the engine at 95 °C and returns to the engine at 80 °C after being cooled in the radiator. The specific heat capacity of the coolant is 3800 J kg$^{-1}$ °C$^{-1}$.',
    [P(2, 2, r'求冷卻液每秒從引擎帶走的能量。', r'Find the energy carried away from the engine by the coolant per second.',
       r'$\dfrac{Q}{t}=0.40\times3800\times(95-80)$ \quad 1M\\$=%s$ W \quad 1A' % sci(Pr), r'$\dfrac{Q}{t}=0.40\times3800\times(95-80)$ \quad 1M\\$=%s$ W \quad 1A' % sci(Pr), '1M+1A'),
     P(1, 2, r'解釋為何冷卻液要用比熱容量高的液體。', r'Explain why a liquid with a high specific heat capacity is used as the coolant.',
       r'每 kg 冷卻液升高 1 °C 可吸收較多能量，能帶走大量熱而溫度不會升得太高。\quad 1',
       r'Each kg absorbs more energy per °C rise, so it can carry away a lot of heat without getting too hot. \quad 1', '1'),
     P(2, 3, r'若改用比熱容量為 2400 J kg$^{-1}$ °C$^{-1}$ 的液體，流速不變，要帶走相同的能量，冷卻液流經引擎的溫度上升是多少？指出這會帶來甚麼問題。', r'If a liquid with specific heat capacity 2400 J kg$^{-1}$ °C$^{-1}$ is used at the same flow rate, what temperature rise across the engine is needed to carry away the same energy? State one problem this causes.',
       r'$\Delta T=\dfrac{%s}{0.40\times2400}=%s$ °C \quad 1A\\冷卻液及引擎溫度會更高，引擎可能過熱（或冷卻液沸騰）。\quad 1' % (sci(Pr), sf(Pr2)),
       r'$\Delta T=\dfrac{%s}{0.40\times2400}=%s$ °C \quad 1A\\The coolant and engine become hotter; the engine may overheat (or the coolant may boil). \quad 1' % (sci(Pr), sf(Pr2)), '1A+1')],
    **figs(fig_cooling, tin, tout)))
chk(Pr, 22800)

ms3, csand = 0.50, 830
Ew = ms3 * CW * 30
Es3 = ms3 * csand * 30
Q.append(sq(1,
    r'一名學生想製作暖手袋，考慮用水或沙作填充物。兩者的資料如下表。兩種填充物的質量同為 0.50 kg，都由 60 °C 冷卻至 30 °C。',
    r'A student wants to make a hand warmer and is considering water or sand as the filling. Their data are shown in the table. Each filling has a mass of 0.50 kg and cools from 60 °C to 30 °C.',
    [P(2, 2, r'分別求水和沙放出的能量。', r'Find the energy released by the water and by the sand.',
       r'水：$0.50\times4200\times30=%s$ J \quad 1A\\沙：$0.50\times830\times30=%s$ J \quad 1A' % (sci(Ew), sci(Es3)),
       r'Water: $0.50\times4200\times30=%s$ J \quad 1A\\Sand: $0.50\times830\times30=%s$ J \quad 1A' % (sci(Ew), sci(Es3)), '1A+1A'),
     P(1, 2, r'根據 (a) 的結果，哪一種填充物較好？', r'Based on (a), which filling is better?',
       r'水，因為放出的能量較多（暖得較久）。\quad 1', r'Water, because it releases more energy (stays warm longer). \quad 1', '1'),
     P(1, 2, r'沙也有被用作暖手袋填充物。提出用沙的一個好處。', r'Sand is also used as a filling. Suggest one advantage of using sand.',
       r'沙可加熱至 100 °C 以上而不會沸騰／不會漏水弄濕。\quad 1', r'Sand can be heated above 100 °C without boiling / it will not leak and make things wet. \quad 1', '1')],
    **ttable([('', ['水', '沙']), ('比熱容量 / ' + CU, ['4200', '830'])],
             [('', ['water', 'sand']), ('s.h.c. / ' + CU, ['4200', '830'])], hw=4.4, cw=1.6)))

mwk = 1.2
Ewk = mwk * 450 * (250 - 25)
Q.append(sq(2,
    r'下圖顯示一個炒鑊，鑊身用薄鐵造成，鑊柄用木造成。鐵和木的比熱容量分別為 450 J kg$^{-1}$ °C$^{-1}$ 和 1700 J kg$^{-1}$ °C$^{-1}$。',
    r'The figure shows a wok with a thin iron body and a wooden handle. The specific heat capacities of iron and wood are 450 J kg$^{-1}$ °C$^{-1}$ and 1700 J kg$^{-1}$ °C$^{-1}$ respectively.',
    [P(2, 2, r'鑊身質量為 1.2 kg。求把鑊身由 25 °C 加熱至 250 °C 所需的能量。', r'The wok body has a mass of 1.2 kg. Find the energy needed to heat it from 25 °C to 250 °C.',
       r'$Q=1.2\times450\times(250-25)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ewk), r'$Q=1.2\times450\times(250-25)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ewk), '1M+1A'),
     P(1, 2, r'解釋為何鑊身要造得薄。', r'Explain why the wok body is made thin.',
       r'薄鑊質量小，熱容量小，能很快加熱至高溫。\quad 1', r'A thin wok has a small mass and heat capacity, so it heats to a high temperature quickly. \quad 1', '1'),
     P(2, 3, r'從比熱容量的角度，解釋為何用木造鑊柄。另寫出木的一項其他有利性質。', r'Using specific heat capacity, explain why wood is used for the handle. State one other useful property of wood.',
       r'木的比熱容量高，吸收相同能量時溫度上升較少，柄不會很快變燙。\quad 1\\木是熱的不良導體，熱不易由鑊身傳到柄。\quad 1',
       r'Wood has a high specific heat capacity, so it rises less in temperature for the same energy and does not get hot quickly. \quad 1\\Wood is a poor conductor of heat, so heat does not easily pass from the body to the handle. \quad 1', '1+1')],
    **figs(fig_wok)))
chk(Ewk, 121500)

Q.append(sq(3,
    r'下表列出兩個城市在同一個夏日的氣溫紀錄。兩個城市的緯度相若，其中一個位於海邊，另一個位於內陸。',
    r'The table shows the air temperatures of two cities on the same summer day. The cities are at similar latitudes; one is by the sea and the other is inland.',
    [P(1, 2, r'哪一個城市位於海邊？寫出你的理據。', r'Which city is by the sea? Give your reason.',
       r'城市 M，因為它的日夜溫差較小（6 °C，而 N 為 18 °C）。\quad 1', r'City M, because its day–night temperature range is smaller (6 °C compared with 18 °C for N). \quad 1', '1'),
     P(2, 3, r'用比熱容量解釋 (a) 的答案。', r'Explain your answer to (a) using specific heat capacity.',
       r'海水比熱容量高，日間吸收大量能量溫度只升少許，晚上放熱溫度只降少許。\quad 1\\所以海邊城市的氣溫變化較小。\quad 1',
       r'Sea water has a high specific heat capacity; it rises little in temperature by day and falls little at night. \quad 1\\So the temperature of the coastal city varies less. \quad 1', '1+1'),
     P(2, 2, r'假設 1.0 kg 的海水和 1.0 kg 的內陸泥土在晚上放出相同的能量，海水溫度下降 1.5 °C。海水和泥土的比熱容量分別為 3900 J kg$^{-1}$ °C$^{-1}$ 和 800 J kg$^{-1}$ °C$^{-1}$，求泥土的溫度下降。', r'Suppose 1.0 kg of sea water and 1.0 kg of inland soil release the same energy at night, and the sea water cools by 1.5 °C. The specific heat capacities of sea water and soil are 3900 J kg$^{-1}$ °C$^{-1}$ and 800 J kg$^{-1}$ °C$^{-1}$. Find the temperature drop of the soil.',
       r'$1.0\times3900\times1.5=1.0\times800\times\Delta T$ \quad 1M\\$\Delta T=%s$ °C \quad 1A' % sf(3900 * 1.5 / 800),
       r'$1.0\times3900\times1.5=1.0\times800\times\Delta T$ \quad 1M\\$\Delta T=%s$ °C \quad 1A' % sf(3900 * 1.5 / 800), '1M+1A')],
    **ttable([('城市', ['M', 'N']), ('最高氣溫 / °C', ['31', '38']), ('最低氣溫 / °C', ['25', '20'])],
             [('city', ['M', 'N']), ('maximum / °C', ['31', '38']), ('minimum / °C', ['25', '20'])], hw=3.6, cw=1.4)))

Ph, hrs, eff, mbk, cbk = 1500, 6, 0.80, 120, 800
Esup = Ph * hrs * 3600
dTb = eff * Esup / (mbk * cbk)
Q.append(sq(2,
    r'一部蓄熱式電暖爐內有 120 kg 的磚塊（比熱容量 = 800 J kg$^{-1}$ °C$^{-1}$）。晚上用電較便宜時，1.5 kW 的電熱器把磚塊加熱 6 小時，其中 80\% 的能量儲存在磚塊內。日間磚塊慢慢放熱，使房間保持溫暖。',
    r'A storage heater contains 120 kg of bricks (specific heat capacity $=800$ J kg$^{-1}$ °C$^{-1}$). At night, when electricity is cheaper, a 1.5 kW heater heats the bricks for 6 hours, and 80\% of the energy is stored in the bricks. During the day the bricks slowly release heat to keep the room warm.',
    [P(2, 2, r'求電熱器在 6 小時內供給的能量。', r'Find the energy supplied by the heater in 6 hours.',
       r'$E=Pt=1500\times6\times3600$ \quad 1M\\$=%s$ J \quad 1A' % sci(Esup), r'$E=Pt=1500\times6\times3600$ \quad 1M\\$=%s$ J \quad 1A' % sci(Esup), '1M+1A'),
     P(2, 2, r'求磚塊的溫度上升。', r'Find the temperature rise of the bricks.',
       r'$0.80\times%s=120\times800\times\Delta T$ \quad 1M\\$\Delta T=%s$ °C \quad 1A' % (sci(Esup), g(dTb)),
       r'$0.80\times%s=120\times800\times\Delta T$ \quad 1M\\$\Delta T=%s$ °C \quad 1A' % (sci(Esup), g(dTb)), '1M+1A'),
     P(1, 2, r'水的比熱容量比磚高得多，為何蓄熱式暖爐不用水來儲熱？', r'Water has a much higher specific heat capacity than brick. Why is water not used to store heat in a storage heater?',
       r'磚塊要加熱至遠高於 100 °C，水在 100 °C 便會沸騰（或水要用密封容器，會產生高壓）。\quad 1',
       r'The bricks are heated far above 100 °C, but water would boil at 100 °C (or would need a sealed container under high pressure). \quad 1', '1')]))
chk(dTb, 270)

Q.append(sq(2,
    r'一個炎夏的下午，泳池的水仍然清涼，但泳池旁的地磚卻熱得燙腳。地磚的比熱容量為 840 J kg$^{-1}$ °C$^{-1}$。' + WZ,
    r'On a hot summer afternoon, the water in a swimming pool is still cool, but the tiles beside the pool are hot enough to burn the feet. The specific heat capacity of the tiles is 840 J kg$^{-1}$ °C$^{-1}$.' + WE,
    [P(2, 2, r'1.0 kg 的水和 1.0 kg 的地磚各吸收 42 kJ 的太陽能量。分別求它們的溫度上升。', r'1.0 kg of water and 1.0 kg of tiles each absorb 42 kJ of solar energy. Find the temperature rise of each.',
       r'水：$\Delta T=\dfrac{42\,000}{1.0\times4200}=10$ °C \quad 1A\\地磚：$\Delta T=\dfrac{42\,000}{1.0\times840}=50$ °C \quad 1A',
       r'Water: $\Delta T=\dfrac{42\,000}{1.0\times4200}=10$ °C \quad 1A\\Tiles: $\Delta T=\dfrac{42\,000}{1.0\times840}=50$ °C \quad 1A', '1A+1A'),
     P(2, 3, r'除了比熱容量外，提出另一個原因解釋為何泳池的水溫上升得少。', r'Apart from specific heat capacity, give another reason why the pool water rises only a little in temperature.',
       r'泳池的水質量很大（熱容量很大），\quad 1\\而且太陽能量可分佈到較深的水中／水的蒸發帶走能量。\quad 1',
       r'The pool contains a very large mass of water (very large heat capacity), \quad 1\\and solar energy spreads through deep water / evaporation carries energy away. \quad 1', '1+1')]))

fr3, Pc = 0.050, 120
dTw = Pc / (fr3 * CW)
dTo = Pc / (fr3 * 2000)
Q.append(sq(2,
    r'一部電腦的處理器用水冷系統散熱（見下圖）。水泵每秒推動 0.050 kg 的水流過 CPU 散熱塊，處理器產生的熱以 120 W 全部傳給水。' + WZ,
    r'The processor of a computer is cooled by a water-cooling system (see the figure). The pump drives 0.050 kg of water through the CPU water block every second, and the 120 W of heat produced by the processor all passes to the water.' + WE,
    [P(2, 2, r'求水流經散熱塊後的溫度上升。', r'Find the temperature rise of the water after passing through the water block.',
       r'$120=0.050\times4200\times\Delta T$ \quad 1M\\$\Delta T=%s$ °C \quad 1A' % sf(dTw), r'$120=0.050\times4200\times\Delta T$ \quad 1M\\$\Delta T=%s$ °C \quad 1A' % sf(dTw), '1M+1A'),
     P(1, 2, r'若改用比熱容量為 2000 J kg$^{-1}$ °C$^{-1}$ 的油，流速不變，求油的溫度上升。', r'If an oil of specific heat capacity 2000 J kg$^{-1}$ °C$^{-1}$ is used at the same flow rate, find the temperature rise of the oil.',
       r'$\Delta T=\dfrac{120}{0.050\times2000}=%s$ °C \quad 1A' % sf(dTo, 2), r'$\Delta T=\dfrac{120}{0.050\times2000}=%s$ °C \quad 1A' % sf(dTo, 2), '1A'),
     P(1, 2, r'根據以上結果，哪一種液體較適合作冷卻液？解釋原因。', r'Based on the results, which liquid is more suitable as the coolant? Explain.',
       r'水，因為帶走相同能量時溫度上升較少，處理器可保持較低溫度。\quad 1', r'Water, because it rises less in temperature when carrying the same energy, keeping the processor cooler. \quad 1', '1')],
    fig_zh=fig_loop('zh', 120, r'入水 $T$', r'出水 $T+\Delta T$'),
    fig_en=fig_loop('en', 120, r'in: $T$', r'out: $T+\Delta T$')))

Cs1 = 150 * 800
Cs2 = Cs1 + 50 * CW
Ef = 1.8e6
Q.append(sq(3,
    r'寒冷的晚上來臨前，一些農夫會在田中灌水以防止農作物結霜。考慮 1 m$^{2}$ 的農田：表層泥土質量為 150 kg（比熱容量 = 800 J kg$^{-1}$ °C$^{-1}$）；灌水後加入了 50 kg 的水。假設一晚內這塊農田放出 1.8 MJ 的能量，而泥土和水溫度相同。' + WZ,
    r'Before a cold night, some farmers flood their fields with water to prevent frost on the crops. Consider 1 m$^{2}$ of field: the top soil has a mass of 150 kg (specific heat capacity $=800$ J kg$^{-1}$ °C$^{-1}$); flooding adds 50 kg of water. Assume this piece of field releases 1.8 MJ of energy in one night, and the soil and water are at the same temperature.' + WE,
    [P(2, 2, r'分別求灌水前及灌水後這塊農田的熱容量。', r'Find the heat capacity of this piece of field before and after flooding.',
       r'灌水前：$150\times800=%s$ J °C$^{-1}$ \quad 1A\\灌水後：$%s+50\times4200=%s$ J °C$^{-1}$ \quad 1A' % (sci(Cs1), sci(Cs1), sci(Cs2)),
       r'Before: $150\times800=%s$ J °C$^{-1}$ \quad 1A\\After: $%s+50\times4200=%s$ J °C$^{-1}$ \quad 1A' % (sci(Cs1), sci(Cs1), sci(Cs2)), '1A+1A'),
     P(2, 2, r'分別求兩種情況下一晚內的溫度下降。', r'Find the temperature drop in one night in each case.',
       r'灌水前：$\dfrac{1.8\times10^{6}}{%s}=%s$ °C \quad 1A\\灌水後：$\dfrac{1.8\times10^{6}}{%s}=%s$ °C \quad 1A' % (sci(Cs1), sf(Ef / Cs1, 2), sci(Cs2), sf(Ef / Cs2)),
       r'Before: $\dfrac{1.8\times10^{6}}{%s}=%s$ °C \quad 1A\\After: $\dfrac{1.8\times10^{6}}{%s}=%s$ °C \quad 1A' % (sci(Cs1), sf(Ef / Cs1, 2), sci(Cs2), sf(Ef / Cs2)), '1A+1A'),
     P(1, 2, r'用以上結果解釋灌水為何可防止結霜。', r'Use the results to explain why flooding helps prevent frost.',
       r'水的比熱容量高，灌水後農田熱容量大增，放出相同能量時溫度下降少得多，不易降至冰點。\quad 1',
       r'Water has a high specific heat capacity, so flooding greatly increases the heat capacity; for the same energy released the temperature drops much less and is less likely to reach freezing point. \quad 1', '1')],
    **ttable([('', ['泥土', '水']), ('質量 / kg', ['150', '50']), ('比熱容量 / ' + CU, ['800', '4200'])],
             [('', ['soil', 'water']), ('mass / kg', ['150', '50']), ('s.h.c. / ' + CU, ['800', '4200'])], hw=4.4, cw=1.6)))
chk(Ef / Cs1, 15)

Esa = 0.010 * 3800 * (80 - 37)
Ecr = 0.010 * 1500 * (80 - 37)
Q.append(sq(1,
    r'剛焗好的薄餅，餅面的茄醬和餅底的溫度都是 80 °C，但吃的時候茄醬特別容易燙口。茄醬含大量水分，比熱容量為 3800 J kg$^{-1}$ °C$^{-1}$；餅底的比熱容量為 1500 J kg$^{-1}$ °C$^{-1}$。',
    r'In a freshly baked pizza, the tomato sauce and the crust are both at 80 °C, but the sauce is much more likely to burn the mouth. The sauce contains a lot of water and has a specific heat capacity of 3800 J kg$^{-1}$ °C$^{-1}$; the crust has a specific heat capacity of 1500 J kg$^{-1}$ °C$^{-1}$.',
    [P(2, 2, r'各 10 g 的茄醬和餅底由 80 °C 冷卻至 37 °C（口腔溫度）。分別求它們放出的能量。', r'10 g each of sauce and crust cool from 80 °C to 37 °C (mouth temperature). Find the energy released by each.',
       r'茄醬：$0.010\times3800\times43=%s$ J \quad 1A\\餅底：$0.010\times1500\times43=%s$ J \quad 1A' % (g(Esa), g(Ecr)),
       r'Sauce: $0.010\times3800\times43=%s$ J \quad 1A\\Crust: $0.010\times1500\times43=%s$ J \quad 1A' % (g(Esa), g(Ecr)), '1A+1A'),
     P(1, 2, r'用 (a) 的結果解釋為何茄醬較易燙口。', r'Use the results of (a) to explain why the sauce is more likely to burn the mouth.',
       r'茄醬比熱容量高，冷卻時放出的能量較多（約 2.5 倍），傳給口腔的熱較多。\quad 1',
       r'The sauce has a higher specific heat capacity, so it releases more energy (about 2.5 times) as it cools, giving more heat to the mouth. \quad 1', '1')]))
chk(Esa, 1634)

# ---- app S ----
Q.append(s(1, 2, 3,
    r'一部電單車引擎內有 1.5 kg 的冷卻液（比熱容量 = 3600 J kg$^{-1}$ °C$^{-1}$）。冷卻液吸收了 $1.08\times10^{5}$ J 的能量，求它的溫度上升。',
    r'A motorcycle engine contains 1.5 kg of coolant (specific heat capacity $=3600$ J kg$^{-1}$ °C$^{-1}$). The coolant absorbs $1.08\times10^{5}$ J of energy. Find its temperature rise.',
    r'$\Delta T=\dfrac{Q}{mc}=\dfrac{1.08\times10^{5}}{1.5\times3600}$ \quad 1M\\$=%s$ °C \quad 1A' % g(1.08e5 / (1.5 * 3600)),
    r'$\Delta T=\dfrac{Q}{mc}=\dfrac{1.08\times10^{5}}{1.5\times3600}$ \quad 1M\\$=%s$ °C \quad 1A' % g(1.08e5 / (1.5 * 3600))))
chk(1.08e5 / 5400, 20)

Q.append(s(1, 2, 3,
    r'一個暖水袋盛有 0.80 kg 的熱水。水由 65 °C 冷卻至 35 °C，求水放出的能量。' + WZ,
    r'A hot-water bottle contains 0.80 kg of hot water. The water cools from 65 °C to 35 °C. Find the energy released by the water.' + WE,
    r'$Q=mc\Delta T=0.80\times4200\times(65-35)$ \quad 1M\\$=%s$ J \quad 1A' % sci(0.8 * CW * 30),
    r'$Q=mc\Delta T=0.80\times4200\times(65-35)$ \quad 1M\\$=%s$ J \quad 1A' % sci(0.8 * CW * 30)))

dsand = 1.5 * 4200 * 2.0 / (3.0 * 880)
Q.append(s(2, 2, 3,
    r'泳池旁一桶 1.5 kg 的水和一塊 3.0 kg 的混凝土地磚吸收相同的太陽能量，水溫上升 2.0 °C。混凝土的比熱容量為 880 J kg$^{-1}$ °C$^{-1}$。假設沒有熱散失，求地磚的溫度上升。' + WZ,
    r'Beside a swimming pool, a bucket of 1.5 kg of water and a 3.0 kg concrete floor tile absorb the same solar energy; the water temperature rises by 2.0 °C. The specific heat capacity of concrete is 880 J kg$^{-1}$ °C$^{-1}$. Assuming no heat loss, find the temperature rise of the tile.' + WE,
    r'$1.5\times4200\times2.0=3.0\times880\times\Delta T$ \quad 1M\\$\Delta T=%s$ °C \quad 1A' % sf(dsand),
    r'$1.5\times4200\times2.0=3.0\times880\times\Delta T$ \quad 1M\\$\Delta T=%s$ °C \quad 1A' % sf(dsand)))
chk(dsand, 12600 / 2640)

Q.append(s(2, 2, 3,
    r'一部發電機每秒有 0.20 kg 的冷卻水流過，水溫上升 12 °C。求冷卻水帶走熱的速率。' + WZ,
    r'Cooling water flows through a generator at 0.20 kg per second, and its temperature rises by 12 °C. Find the rate at which the cooling water carries away heat.' + WE,
    r'$\dfrac{Q}{t}=0.20\times4200\times12$ \quad 1M\\$=%s$ W \quad 1A' % g(0.2 * CW * 12),
    r'$\dfrac{Q}{t}=0.20\times4200\times12$ \quad 1M\\$=%s$ W \quad 1A' % g(0.2 * CW * 12)))
chk(0.2 * CW * 12, 10080)

Egp = 0.25 * 3600 * 20
Q.append(s(2, 3, 3,
    r'一個冷敷袋內有 0.25 kg 的凝膠（比熱容量 = 3600 J kg$^{-1}$ °C$^{-1}$），由 4 °C 回暖至 24 °C。若它以平均 15 W 的速率從皮膚吸收能量，求所需時間。假設能量全部來自皮膚。',
    r'A cold pack contains 0.25 kg of gel (specific heat capacity $=3600$ J kg$^{-1}$ °C$^{-1}$) that warms from 4 °C to 24 °C. If it absorbs energy from the skin at an average rate of 15 W, find the time taken. Assume all the energy comes from the skin.',
    r'$Q=0.25\times3600\times(24-4)=%s$ J \quad 1M\\$t=\dfrac{%s}{15}$ \quad 1M\\$=%s$ s \quad 1A' % (g(Egp), g(Egp), g(Egp / 15)),
    r'$Q=0.25\times3600\times(24-4)=%s$ J \quad 1M\\$t=\dfrac{%s}{15}$ \quad 1M\\$=%s$ s \quad 1A' % (g(Egp), g(Egp), g(Egp / 15))))
chk(Egp / 15, 1200)

dsea = 2.0e7 / (1030 * 3900)
Q.append(s(2, 2, 3,
    r'1.0 m$^{3}$ 的海水質量為 1030 kg，比熱容量為 3900 J kg$^{-1}$ °C$^{-1}$。在一個晴天，這些海水吸收了 $2.0\times10^{7}$ J 的能量。假設沒有熱散失，求海水的溫度上升。',
    r'1.0 m$^{3}$ of sea water has a mass of 1030 kg and a specific heat capacity of 3900 J kg$^{-1}$ °C$^{-1}$. On a sunny day this sea water absorbs $2.0\times10^{7}$ J of energy. Assuming no heat loss, find its temperature rise.',
    r'$\Delta T=\dfrac{2.0\times10^{7}}{1030\times3900}$ \quad 1M\\$=%s$ °C \quad 1A' % sf(dsea),
    r'$\Delta T=\dfrac{2.0\times10^{7}}{1030\times3900}$ \quad 1M\\$=%s$ °C \quad 1A' % sf(dsea)))

mbr = 2.0e7 / (840 * 400)
Q.append(s(3, 3, 3,
    r'一部蓄熱式暖爐要在磚塊由 50 °C 加熱至 450 °C 時儲存 $2.0\times10^{7}$ J 的能量。磚的比熱容量為 840 J kg$^{-1}$ °C$^{-1}$。最少需要多少 kg 的磚？如果改用比熱容量較高、但只可加熱至 90 °C 的水（初溫 50 °C），需要多少 kg 的水？' + WZ,
    r'A storage heater must store $2.0\times10^{7}$ J of energy when its bricks are heated from 50 °C to 450 °C. The specific heat capacity of brick is 840 J kg$^{-1}$ °C$^{-1}$. What minimum mass of brick is needed? If water (higher specific heat capacity, but can only be heated to 90 °C from 50 °C) were used instead, what mass of water would be needed?' + WE,
    r'磚：$m=\dfrac{2.0\times10^{7}}{840\times400}=%s$ kg \quad 1M+1A\\水：$m=\dfrac{2.0\times10^{7}}{4200\times40}=%s$ kg \quad 1A' % (sf(mbr), sf(2.0e7 / (4200 * 40))),
    r'Brick: $m=\dfrac{2.0\times10^{7}}{840\times400}=%s$ kg \quad 1M+1A\\Water: $m=\dfrac{2.0\times10^{7}}{4200\times40}=%s$ kg \quad 1A' % (sf(mbr), sf(2.0e7 / (4200 * 40)))))


# ---------------------------------------------------------------------
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('hc', 'MC'): 17, ('hc', 'SQ'): 10, ('hc', 'S'): 7,
                           ('mix', 'MC'): 16, ('mix', 'SQ'): 10, ('mix', 'S'): 6,
                           ('app', 'MC'): 17, ('app', 'SQ'): 10, ('app', 'S'): 7}), cnt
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
    figs_ = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = Counter(q['topic'] for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs_, sq_with_fig=dict(sqf))


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
