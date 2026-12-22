# A3 新題（批次 A3-b5）：量度比熱容量的實驗（exp）、電熱器加熱（heater）——實驗步驟、數據分析、熱損失
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random

TOPICS = {'exp': {'zh': '量度比熱容量的實驗', 'en': 'Measuring specific heat capacity'},
          'heater': {'zh': '電熱器加熱', 'en': 'Heating by an electric heater'}}
T = 'exp'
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


# ---------------- MC helper ----------------
CHECK = []
CNT = {c: 0 for c in 'ABCD'}
_rnd = random.Random(55)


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


# ---------------- 本批次裝置圖 ----------------
W = {
    'zh': {'cup': '發泡膠杯', 'glass': '玻璃燒杯', 'metal': '金屬杯', 'lid': '蓋', 'heater': '浸沒式電熱器',
           'therm': '溫度計', 'stir': '攪拌器', 'joule': '焦耳計', 'supply': '至電源', 'lag': '隔熱物料',
           'mat': '隔熱墊', 'oil': '油', 'water': '水', 'liq': '液體', 'block': '金屬塊', 'Al': '鋁塊',
           'Cu': '銅塊', 'Fe': '鐵塊', 'brass': '黃銅塊'},
    'en': {'cup': 'polystyrene cup', 'glass': 'glass beaker', 'metal': 'metal cup', 'lid': 'lid',
           'heater': 'immersion heater', 'therm': 'thermometer', 'stir': 'stirrer', 'joule': 'joulemeter',
           'supply': 'to power supply', 'lag': 'insulating material', 'mat': 'insulating mat', 'oil': 'oil',
           'water': 'water', 'liq': 'liquid', 'block': 'metal block', 'Al': 'aluminium block',
           'Cu': 'copper block', 'Fe': 'iron block', 'brass': 'brass block'},
}


def _joulemeter(x, y, txt, L, w=2.2):
    """焦耳計方盒（左上角 x, y+1.0），兩條導線由頂接入，右邊出線至電源。"""
    t = W[L]
    s = r'\draw[line width=0.7pt,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x, y, x + w, y + 1.0)
    s += r'\draw[fill=gray!12] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x + 0.15, y + 0.35, x + w - 0.15, y + 0.82)
    s += r'\node[font=\small\ttfamily] at (%.3f,%.3f) {%s};' % (x + w / 2, y + 0.585, txt)
    s += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x + w / 2, y, t['joule'])
    s += r'\draw (%.3f,%.3f) -- ++(0.55,0) (%.3f,%.3f) -- ++(0.55,0);' % (x + w, y + 0.65, x + w, y + 0.35)
    s += r'\node[right,inner sep=2pt,align=left] at (%.3f,%.3f) {%s};' % (x + w + 0.55, y + 0.5, t['supply'])
    return s


def fig_cup(L, lid=True, lag=False, joule='', liq='liq', cup='cup', stir=True, level=1.9, joule_on=True):
    """杯內液體 + 浸沒式電熱器 + 溫度計 (+ 攪拌器、蓋、隔熱物料、焦耳計)。"""
    t = W[L]
    b = PIC
    xl = lambda yy: 0.2 - 0.2 * yy / 2.6
    xr = lambda yy: 2.6 + 0.2 * yy / 2.6
    if lag:
        b += r'\fill[pattern=north east lines,pattern color=gray] (-0.45,-0.15) rectangle (3.25,0);'
        b += r'\fill[pattern=north east lines,pattern color=gray] (-0.45,0) -- (0.2,0) -- (0,2.6) -- (-0.45,2.6) -- cycle;'
        b += r'\fill[pattern=north east lines,pattern color=gray] (2.6,0) -- (3.25,0) -- (3.25,2.6) -- (2.8,2.6) -- cycle;'
        b += r'\draw (-0.45,-0.15) rectangle (3.25,2.6);'
    b += r'\fill[gray!15] (%.3f,%.3f) -- (0.2,0) -- (2.6,0) -- (%.3f,%.3f) -- cycle;' % (xl(level), level, xr(level), level)
    b += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (xl(level), level, xr(level), level)
    wl = 1.4 if cup == 'cup' else 0.8
    b += r'\draw[line width=%.1fpt] (0,2.6) -- (0.2,0) -- (2.6,0) -- (2.8,2.6);' % wl
    if lid:
        b += r'\draw[fill=gray!35] (-0.15,2.6) rectangle (0.62,2.76) (0.88,2.6) rectangle (1.3,2.76) (1.5,2.6) rectangle (1.9,2.76) (2.1,2.6) rectangle (2.95,2.76);'
    # 電熱器
    b += r'\draw[fill=white] (0.66,1.0) rectangle (0.84,3.3);'
    b += r'\draw[fill=gray!60] (0.6,0.3) rectangle (0.9,1.1);'
    for i in range(6):
        yy = 0.38 + i * 0.13
        b += r'\draw[white,line width=0.5pt] (0.6,%.3f) -- (0.9,%.3f);' % (yy, yy + 0.06)
    # 溫度計
    b += thermometer(2.0, 0.45, 3.0, 0.35)
    if stir:
        b += r'\draw[line width=0.9pt] (1.4,0.25) -- (1.4,3.25); \draw[line width=0.9pt] (1.4,0.25) ellipse (0.32 and 0.08);'
        b += r'\draw[line width=0.9pt] (1.25,3.25) -- (1.55,3.25);'
    # 標籤（左邊）
    cl = {'cup': t['cup'], 'glass': t['glass'], 'metal': t['metal']}[cup]
    b += r'\draw[gray] (0.12,0.9) -- (-0.7,0.9); \node[left,inner sep=2pt] at (-0.7,0.9) {%s};' % cl
    b += r'\draw[gray] (0.35,1.6) -- (-0.7,1.6); \node[left,inner sep=2pt] at (-0.7,1.6) {%s};' % t[liq]
    b += r'\draw[gray] (0.66,3.05) -- (-0.7,3.05); \node[left,inner sep=2pt] at (-0.7,3.05) {%s};' % t['heater']
    if lid:
        b += r'\draw[gray] (-0.1,2.7) -- (-0.7,2.4); \node[left,inner sep=2pt] at (-0.7,2.4) {%s};' % t['lid']
    if lag:
        b += r'\draw[gray] (-0.3,0.3) -- (-0.7,0.25); \node[left,inner sep=2pt] at (-0.7,0.25) {%s};' % t['lag']
    if stir:
        b += r'\draw[gray] (1.4,3.25) -- (1.4,3.55); \node[above,inner sep=1pt] at (1.4,3.55) {%s};' % t['stir']
    b += r'\draw[gray] (2.08,2.95) -- (2.5,3.35); \node[right,inner sep=2pt] at (2.5,3.35) {%s};' % t['therm']
    # 導線 + 焦耳計
    if joule_on:
        b += r'\draw (0.71,3.3) -- (0.71,4.35) -- (4.75,4.35) -- (4.75,3.0);'
        b += r'\draw (0.79,3.3) -- (0.79,4.2) -- (4.6,4.2) -- (4.6,3.0);'
        b += _joulemeter(4.0, 2.0, joule if joule else r'\phantom{00.00} kJ', L)
    return b + END


def fig_block(L, joule='', metal='Al', lag=True, mat=True, oil=True, level=0.35):
    """包隔熱物料的金屬塊 + 電熱器 + 溫度計 + 焦耳計。"""
    t = W[L]
    b = PIC
    y0 = 0.3 if mat else 0.0
    if mat:
        b += r'\draw[pattern=crosshatch,pattern color=gray!70] (-0.8,0) rectangle (3.8,0.3);'
    b += r'\draw[line width=0.8pt,fill=gray!20] (0,%.2f) rectangle (3.0,%.2f);' % (y0, y0 + 2.2)
    if lag:
        b += r'\draw[pattern=north east lines,pattern color=gray] (-0.4,%.2f) rectangle (0,%.2f) (3.0,%.2f) rectangle (3.4,%.2f);' % (y0, y0 + 2.2, y0, y0 + 2.2)
    top = y0 + 2.2
    b += r'\draw[fill=white] (0.72,%.2f) rectangle (1.08,%.2f);' % (y0 + 0.62, top)
    b += r'\draw[fill=gray!60] (0.78,%.2f) rectangle (1.02,%.2f);' % (y0 + 0.67, y0 + 1.45)
    b += r'\draw[fill=white] (0.82,%.2f) rectangle (0.98,%.2f);' % (y0 + 1.45, top + 0.9)
    b += r'\draw[fill=white] (2.04,%.2f) rectangle (2.36,%.2f);' % (y0 + 0.9, top)
    if oil:
        b += r'\fill[gray!55] (2.05,%.2f) rectangle (2.35,%.2f);' % (y0 + 0.91, y0 + 1.25)
    b += thermometer(2.2, y0 + 1.1, 3.0, level)
    b += r'\node at (1.5,%.2f) {%s};' % (y0 + 0.2, t[metal]) if not mat else r'\node[fill=gray!20,inner sep=1pt] at (1.55,%.2f) {%s};' % (y0 + 0.2, t[metal])
    b += r'\draw[gray] (0.82,%.2f) -- (-0.7,%.2f); \node[left,inner sep=2pt] at (-0.7,%.2f) {%s};' % (top + 0.6, top + 0.6, top + 0.6, t['heater'])
    if lag:
        b += r'\draw[gray] (-0.2,%.2f) -- (-0.7,%.2f); \node[left,inner sep=2pt] at (-0.7,%.2f) {%s};' % (y0 + 1.2, y0 + 1.2, y0 + 1.2, t['lag'])
    if mat:
        b += r'\draw[gray] (-0.5,0.15) -- (-0.9,0.15); \node[left,inner sep=2pt] at (-0.9,0.15) {%s};' % t['mat']
    if oil:
        b += r'\draw[gray] (2.36,%.2f) -- (3.7,%.2f); \node[right,inner sep=2pt] at (3.7,%.2f) {%s};' % (y0 + 1.05, y0 + 1.05, y0 + 1.05, t['oil'])
    b += r'\draw[gray] (2.28,%.2f) -- (2.7,%.2f); \node[right,inner sep=2pt] at (2.7,%.2f) {%s};' % (top + 1.3, top + 1.55, top + 1.55, t['therm'])
    b += r'\draw (0.86,%.2f) -- (0.86,%.2f) -- (5.2,%.2f) -- (5.2,%.2f);' % (top + 0.9, top + 2.25, top + 2.25, top + 1.0)
    b += r'\draw (0.94,%.2f) -- (0.94,%.2f) -- (5.05,%.2f) -- (5.05,%.2f);' % (top + 0.9, top + 2.1, top + 2.1, top + 1.0)
    b += _joulemeter(4.0, top, joule if joule else r'\phantom{00.00} kJ', L)
    return b + END


def curve(f, x0, x1, n=40):
    return [(x0 + (x1 - x0) * i / n, f(x0 + (x1 - x0) * i / n)) for i in range(n + 1)]


def P2(marks, lines, zh, en, ms_zh, ms_en, mark):
    return P(marks, lines, zh, en, ms_zh, ms_en, mark)


def same(ms):
    """評分中英相同時用。"""
    return ms, ms


# =====================================================================
# 課題 exp：量度比熱容量的實驗  (MC 33, SQ 20, S 13)
# =====================================================================
T = 'exp'

# ---- MC ----
Q.append(mc(1,
    r'用電熱器加熱液體以量度其比熱容量時，應用下列哪一件儀器直接量度電熱器供給的能量？',
    r'In measuring the specific heat capacity of a liquid by heating it with an electric heater, which instrument should be used to measure directly the energy supplied by the heater?',
    ('焦耳計', 'joulemeter'), [('電子天平', 'electronic balance'), ('溫度計', 'thermometer'), ('停表', 'stop-watch')],
    r'焦耳計接在電源與電熱器之間，讀數的增加就是供給的電能。@1 量度質量；@2 量度溫度；@3 只量度時間，要配合功率才可計算能量。',
    r'A joulemeter connected between the supply and the heater shows the energy supplied by the increase in its reading. @1 measures mass; @2 measures temperature; @3 measures only time, which must be combined with the power to find energy.'))

Q.append(mc(1,
    r'在量度水的比熱容量的實驗中，用發泡膠杯而不用玻璃燒杯盛水，主要原因是',
    r'In an experiment to measure the specific heat capacity of water, a polystyrene cup is used instead of a glass beaker mainly because',
    ('發泡膠是熱的不良導體，可減少熱散失。', 'polystyrene is a poor conductor of heat, so heat loss is reduced.'),
    [('發泡膠杯較輕，容易量度水的質量。', 'a polystyrene cup is lighter, so the mass of water is easier to measure.'),
     ('發泡膠的比熱容量很大，可儲存較多能量。', 'polystyrene has a large specific heat capacity and can store more energy.'),
     ('發泡膠杯可令水的溫度較快達至室溫。', 'a polystyrene cup lets the water reach room temperature faster.')],
    r'發泡膠是熱的不良導體（內有大量空氣），經杯壁傳導散失的熱很少，量得的溫度上升較接近沒有熱散失的情況。@1 不是主要原因；@2 錯誤，杯吸收的能量愈少愈好；@3 與減少熱散失的目的相反。',
    r'Polystyrene (which traps a lot of air) is a poor conductor of heat, so little heat is lost by conduction through the wall. @1 is not the main reason; @2 is wrong: the less energy the cup absorbs the better; @3 is the opposite of what we want.'))

Q.append(mc(1,
    r'用電熱器加熱杯中的液體時，在杯上加蓋主要可以減少哪些熱散失？',
    r'When a liquid in a cup is heated by an electric heater, covering the cup with a lid mainly reduces heat loss by',
    ('對流和蒸發', 'convection and evaporation'),
    [('傳導和輻射', 'conduction and radiation'), ('只有輻射', 'radiation only'), ('只有傳導', 'conduction only')],
    r'蓋阻止液面上的熱空氣升走（對流），亦阻止液體的蒸氣散走（蒸發）。杯壁的傳導要靠杯的物料或隔熱物料減少；輻射要靠光亮表面減少。',
    r'The lid stops hot air above the liquid from rising away (convection) and stops vapour from escaping (evaporation). Conduction through the wall is reduced by the cup material or lagging; radiation is reduced by shiny surfaces.'))

Q.append(mcs(1,
    r'一名學生用浸沒式電熱器及焦耳計量度某液體的比熱容量。他須要記錄下列哪些數據？\\(1) 液體的質量\\(2) 實驗室的室溫\\(3) 加熱前後焦耳計的讀數',
    r'A student measures the specific heat capacity of a liquid using an immersion heater and a joulemeter. Which of the following data must he record?\\(1) the mass of the liquid\\(2) the room temperature\\(3) the joulemeter readings before and after heating',
    '13', ['1', '3', '123'],
    r'$c=\dfrac{E}{m\Delta T}$：要知道 $m$（(1)）、$E$（由 (3) 兩個讀數相減）及 $\Delta T$（加熱前後液體的溫度）。室溫 (2) 不用於計算。',
    r'$c=\dfrac{E}{m\Delta T}$: we need $m$ ((1)), $E$ (difference of the two readings in (3)) and $\Delta T$ (temperatures of the liquid before and after). The room temperature (2) is not used in the calculation.'))

E5, m5, a5, b5 = 13.2e3, 0.300, 19.5, 37.5
c5 = E5 / (m5 * (b5 - a5))
chk(c5, 2444.44, 1e-3)
Q.append(mc(1,
    r'一名學生加熱 0.300 kg 的某液體。焦耳計讀數由 25.40 kJ 增至 38.60 kJ，液體溫度由 19.5 °C 升至 37.5 °C。假設沒有熱散失，液體的比熱容量是多少？',
    r'A student heats 0.300 kg of a liquid. The joulemeter reading increases from 25.40 kJ to 38.60 kJ and the temperature of the liquid rises from 19.5 °C to 37.5 °C. Assuming no heat loss, what is the specific heat capacity of the liquid?',
    '%s %s' % (sf(c5), CU), ['%s %s' % (sf(E5 / (m5 * b5)), CU), '%s %s' % (sf(c5 / 1000), CU), '%s %s' % (sf(38.6e3 / (m5 * 18)), CU)],
    r'$E=38.60-25.40=13.20$ kJ，$c=\dfrac{13\,200}{0.300\times(37.5-19.5)}=%s$ %s。@1：用末溫 37.5 °C 作溫度變化；@2：沒有把 kJ 換成 J；@3：直接用末讀數 38.60 kJ 作供給的能量。' % (sf(c5), CU),
    r'$E=38.60-25.40=13.20$ kJ, $c=\dfrac{13\,200}{0.300\times(37.5-19.5)}=%s$ %s. @1: the final temperature 37.5 °C is used as the change; @2: kJ not converted to J; @3: the final reading 38.60 kJ is used as the energy supplied.' % (sf(c5), CU)))

Q.append(mcs(1,
    r'一名學生用電熱器加熱沒有包隔熱物料的金屬塊，以量度金屬的比熱容量。實驗中有熱散失到周圍。與沒有熱散失時比較，下列哪些正確？\\(1) 焦耳計讀數增加相同時，金屬塊的溫度上升較小。\\(2) 計得的比熱容量較真實值大。\\(3) 金屬塊吸收的能量多於焦耳計顯示的能量。',
    r'A student heats an unlagged metal block with an electric heater to measure the specific heat capacity of the metal. Heat is lost to the surroundings. Compared with the case of no heat loss, which of the following is/are correct?\\(1) For the same increase in the joulemeter reading, the temperature rise of the block is smaller.\\(2) The specific heat capacity calculated is larger than the true value.\\(3) The block absorbs more energy than the joulemeter shows.',
    '12', ['1', '2', '123'],
    r'部分能量散失，金屬塊吸收的能量少於焦耳計顯示的 $E$（(3) 錯誤），故 $\Delta T$ 較小（(1) 正確）。計算時用 $c=\dfrac{E}{m\Delta T}$，$E$ 偏大而 $\Delta T$ 偏小，$c$ 偏大（(2) 正確）。',
    r'Part of the energy is lost, so the block absorbs less than the $E$ shown by the joulemeter ((3) wrong) and $\Delta T$ is smaller ((1) correct). In $c=\dfrac{E}{m\Delta T}$, $E$ is too large relative to $\Delta T$, so $c$ comes out too large ((2) correct).'))

Q.append(mc(2,
    r'一名學生加熱杯中的水後，一關掉電熱器便立即讀取溫度計讀數作為末溫。其實關掉電熱器後水溫仍會再上升一點。他計得的水的比熱容量會',
    r'After heating some water in a cup, a student reads the thermometer as the final temperature immediately after switching off the heater. In fact the water temperature still rises slightly after the heater is switched off. The specific heat capacity of water he calculates will be',
    ('偏大，因為量得的溫度上升偏小。', 'too large, because the measured temperature rise is too small.'),
    [('偏小，因為量得的溫度上升偏小。', 'too small, because the measured temperature rise is too small.'),
     ('偏大，因為焦耳計讀數偏大。', 'too large, because the joulemeter reading is too large.'),
     ('不受影響，因為供給的能量不變。', 'unaffected, because the energy supplied is unchanged.')],
    r'關掉電熱器後，電熱器本身仍很熱，會繼續把能量傳給水，水溫還會上升；太早讀數令 $\Delta T$ 偏小。$c=\dfrac{E}{m\Delta T}$，$\Delta T$ 偏小，$c$ 偏大。@1 方向錯；@2 焦耳計讀數沒有出錯；@3 忽略了 $\Delta T$ 量錯。',
    r'After switch-off the hot heater keeps giving energy to the water, so the temperature still rises; reading too early makes $\Delta T$ too small. With $c=\dfrac{E}{m\Delta T}$, a smaller $\Delta T$ gives a larger $c$. @1 has the wrong direction; @2: the joulemeter reading is not wrong; @3 ignores the error in $\Delta T$.'))

Q.append(mc(2,
    r'一名學生用浸沒式電熱器加熱杯中的油。由於油太淺，電熱器的發熱部分有一部分露出油面。他計得的油的比熱容量會',
    r'A student heats some oil in a cup with an immersion heater. As the oil is too shallow, part of the heating element is above the oil surface. The specific heat capacity of oil he calculates will be',
    ('偏大，因為部分能量直接散失到空氣中。', 'too large, because part of the energy is lost directly to the air.'),
    [('偏小，因為部分能量直接散失到空氣中。', 'too small, because part of the energy is lost directly to the air.'),
     ('偏大，因為油的質量變小了。', 'too large, because the mass of oil becomes smaller.'),
     ('不受影響，因為焦耳計量度的是總能量。', 'unaffected, because the joulemeter measures the total energy.')],
    r'露出部分把能量傳給空氣，油吸收的能量少於焦耳計讀數 $E$，$\Delta T$ 偏小；用 $c=\dfrac{E}{m\Delta T}$ 計算，$c$ 偏大。@1 方向錯；@2 油的質量已量度，沒有改變；@3 正正因為焦耳計量度總能量（包括散失的部分），結果才偏大。',
    r'The exposed part gives energy to the air, so the oil absorbs less than the joulemeter reading $E$ and $\Delta T$ is too small; $c=\dfrac{E}{m\Delta T}$ is therefore too large. @1 has the wrong direction; @2: the mass of oil is measured and does not change; @3: precisely because the joulemeter records the total energy (including the lost part), the result is too large.'))

Q.append(mc(2,
    r'一名學生先接通電熱器並把焦耳計歸零，過了約半分鐘才把電熱器放入水中。其餘步驟正確。他計得的水的比熱容量會',
    r'A student switches on a heater and resets the joulemeter to zero, but puts the heater into the water only about half a minute later. Other steps are correct. The specific heat capacity of water he calculates will be',
    ('偏大', 'too large'), [('偏小', 'too small'), ('不變', 'unchanged'), ('偏大或偏小，視乎室溫', 'too large or too small, depending on the room temperature')],
    r'在空氣中那半分鐘供給的能量大多散失到空氣中，但仍計入焦耳計讀數 $E$。$E$ 偏大而水的 $\Delta T$ 沒有相應增加，$c=\dfrac{E}{m\Delta T}$ 偏大。（電熱器在空氣中通電亦可能燒壞。）',
    r'The energy supplied during that half minute in air is mostly lost to the air but is still included in the joulemeter reading $E$. $E$ is too large while $\Delta T$ of the water does not increase correspondingly, so $c=\dfrac{E}{m\Delta T}$ is too large. (Switching on a heater in air may also damage it.)'))

Q.append(mc(2,
    r'一名學生量度液體的質量時，把杯和液體一起放在天平上，並把讀數當作液體的質量。其餘步驟正確。他計得的比熱容量會',
    r'When measuring the mass of a liquid, a student puts the cup with the liquid on the balance and takes the reading as the mass of the liquid. Other steps are correct. The specific heat capacity he calculates will be',
    ('偏小，因為所用的質量偏大。', 'too small, because the mass used is too large.'),
    [('偏大，因為所用的質量偏大。', 'too large, because the mass used is too large.'),
     ('偏小，因為杯會吸收能量。', 'too small, because the cup absorbs energy.'),
     ('不變，因為杯的質量很小。', 'unchanged, because the mass of the cup is small.')],
    r'$c=\dfrac{E}{m\Delta T}$，所用的 $m$ 包括了杯的質量，偏大，故 $c$ 偏小。@1 方向錯；@2 杯吸收能量會令 $c$ 偏大，而且不是此錯誤的原因；@3 杯的質量雖小，仍會令結果偏小。',
    r'$c=\dfrac{E}{m\Delta T}$; the $m$ used includes the mass of the cup and is too large, so $c$ is too small. @1 has the wrong direction; @2: energy absorbed by the cup would make $c$ too large, and it is not the cause here; @3: though small, the cup mass still makes the result too small.'))

Q.append(mc(2,
    r'加熱水時，溫度計的玻璃泡一直貼着電熱器的發熱部分。計得的水的比熱容量最可能',
    r'While water is being heated, the bulb of the thermometer touches the heating element of the heater all the time. The specific heat capacity of water calculated is most likely',
    ('偏小，因為溫度計讀數高於水的平均溫度。', 'too small, because the thermometer reads higher than the average temperature of the water.'),
    [('偏大，因為溫度計讀數高於水的平均溫度。', 'too large, because the thermometer reads higher than the average temperature of the water.'),
     ('偏小，因為電熱器供給的能量減少了。', 'too small, because the heater supplies less energy.'),
     ('不受影響，因為水和電熱器最終溫度相同。', 'unaffected, because the water and the heater end up at the same temperature.')],
    r'發熱部分比四周的水熱，溫度計讀到的末溫偏高，$\Delta T$ 偏大；$c=\dfrac{E}{m\Delta T}$ 偏小。@1 方向錯；@2 溫度計的位置不影響供給的能量；@3 加熱期間電熱器一直比水熱。',
    r'The element is hotter than the water around it, so the final reading is too high and $\Delta T$ is too large; $c=\dfrac{E}{m\Delta T}$ is too small. @1 has the wrong direction; @2: the thermometer position does not change the energy supplied; @3: during heating the heater is always hotter than the water.'))

Q.append(mc(2,
    r'室溫為 24 °C。一名學生先把水冷卻至 16 °C，然後用電熱器加熱，希望水從周圍吸收的熱與散失到周圍的熱大致抵消。他應在水溫到達多少時關掉電熱器？',
    r'The room temperature is 24 °C. A student first cools some water to 16 °C and then heats it with a heater, hoping that the heat gained from the surroundings roughly cancels the heat lost to the surroundings. At what water temperature should he switch off the heater?',
    '32 °C', ['24 °C', '40 °C', '28 °C'],
    r'水溫低於室溫時從周圍吸熱，高於室溫時向周圍散熱。末溫與室溫之差應等於初溫與室溫之差：$24+(24-16)=32$ °C。@1：只加熱至室溫，只有吸熱沒有散熱；@2：多加了一倍溫度差；@3：只高出室溫 4 °C，吸熱多於散熱。',
    r'Below room temperature the water gains heat; above it the water loses heat. The final temperature should be as far above room temperature as the initial one is below: $24+(24-16)=32$ °C. @1: heating only to room temperature gives gain without loss; @2 doubles the difference; @3: only 4 °C above room temperature, gain exceeds loss.'))

E13, m13, a13, b13 = 7.26e3, 0.800, 21.0, 44.5
c13 = E13 / (m13 * (b13 - a13))
Q.append(mc(2,
    r'圖示一名學生量度一塊 0.800 kg 黃銅塊的比熱容量所用的裝置。加熱前焦耳計歸零，黃銅塊溫度為 21.0 °C；關掉電熱器後，黃銅塊的最高溫度為 44.5 °C，焦耳計的讀數如圖所示。假設沒有熱散失，黃銅的比熱容量是多少？',
    r'The figure shows the set-up used by a student to measure the specific heat capacity of a 0.800 kg brass block. Before heating, the joulemeter is reset to zero and the block is at 21.0 °C. After the heater is switched off, the highest temperature of the block is 44.5 °C and the joulemeter reading is as shown. Assuming no heat loss, what is the specific heat capacity of brass?',
    '%s %s' % (sf(c13), CU), ['%s %s' % (sf(E13 / (m13 * b13)), CU), '%s %s' % (sf(E13 / (b13 - a13)), CU), '%s %s' % (sf(E13 * m13 / (b13 - a13)), CU)],
    r'$c=\dfrac{E}{m\Delta T}=\dfrac{7260}{0.800\times(44.5-21.0)}=%s$ %s。@1：用末溫 44.5 °C 作溫度變化；@2：沒有除以質量（求得的是熱容量）；@3：把 $E$ 乘以 $m$。' % (sf(c13), CU),
    r'$c=\dfrac{E}{m\Delta T}=\dfrac{7260}{0.800\times(44.5-21.0)}=%s$ %s. @1: the final temperature 44.5 °C is used as the change; @2: not divided by the mass (this is the heat capacity); @3: $E$ is multiplied by $m$.' % (sf(c13), CU),
    fig_zh=fig_block('zh', '07.26 kJ', metal='brass'), fig_en=fig_block('en', '07.26 kJ', metal='brass')))

cm, ct = 4650, 4200
pe = (cm - ct) / ct * 100
Q.append(mc(2,
    r'一名學生量得水的比熱容量為 4650 %s，而公認值為 4200 %s。他的結果的百分誤差是多少？' % (CU, CU),
    r'A student obtains 4650 %s for the specific heat capacity of water. The accepted value is 4200 %s. What is the percentage error of his result?' % (CU, CU),
    r'%s\%%' % sf(pe), [r'%s\%%' % sf((cm - ct) / cm * 100), r'%s\%%' % sf(ct / cm * 100), r'%s\%%' % sf(cm / ct * 100)],
    r'百分誤差 $=\dfrac{4650-4200}{4200}\times100\%%=%s\%%$。@1：除以量得值而不是公認值；@2、@3：只是兩值之比，沒有減去 100%%。' % sf(pe),
    r'Percentage error $=\dfrac{4650-4200}{4200}\times100\%%=%s\%%$. @1 divides by the measured value instead of the accepted value; @2 and @3 are just ratios of the two values, without subtracting 100%%.' % sf(pe)))

m15, c15, d15, E15 = 0.250, 2000, 15.0, 8.40e3
ab15 = m15 * c15 * d15
Q.append(mc(2,
    r'一名學生用電熱器把 0.250 kg 的食油加熱，焦耳計顯示供給了 8.40 kJ 的能量，油溫上升 15.0 °C。食油的比熱容量為 2000 %s。有多少能量散失到周圍？' % CU,
    r'A student heats 0.250 kg of cooking oil with a heater. The joulemeter shows that 8.40 kJ of energy is supplied and the oil temperature rises by 15.0 °C. The specific heat capacity of cooking oil is 2000 %s. How much energy is lost to the surroundings?' % CU,
    '%s J' % g(E15 - ab15), ['%s J' % g(ab15), '%s J' % g(E15), '%s J' % g(E15 + ab15)],
    r'油吸收的能量 $=mc\Delta T=0.250\times2000\times15.0=%s$ J，散失 $=8400-%s=%s$ J。@1 是油吸收的能量；@2 是供給的總能量；@3 把兩者相加。' % (g(ab15), g(ab15), g(E15 - ab15)),
    r'Energy absorbed by the oil $=mc\Delta T=0.250\times2000\times15.0=%s$ J, so the energy lost $=8400-%s=%s$ J. @1 is the energy absorbed by the oil; @2 is the total energy supplied; @3 adds the two.' % (g(ab15), g(ab15), g(E15 - ab15))))

# 難：兩個功率、同一溫度範圍消去熱損失
m16, d16, P1, t1_, P2, t2_ = 0.500, 10.0, 50, 480, 80, 285
h16 = (P1 * t1_ - P2 * t2_) / (t1_ - t2_)
c16 = (P1 * t1_ - h16 * t1_) / (m16 * d16)
chk(c16, 4209.2, 1e-3)
Q.append(mc(3,
    r'一名學生兩次把同一杯 0.500 kg 的水由 25.0 °C 加熱至 35.0 °C（室溫為 20.0 °C）。第一次用 50 W 的電熱器，需時 480 s；第二次用 80 W 的電熱器，需時 285 s。假設兩次實驗中水散失熱量的平均速率相同。由這些數據求得的水的比熱容量是多少？',
    r'A student twice heats the same 0.500 kg of water in a cup from 25.0 °C to 35.0 °C (room temperature is 20.0 °C). The first time a 50 W heater is used and it takes 480 s; the second time an 80 W heater is used and it takes 285 s. Assume the average rate of heat loss of the water is the same in both experiments. What is the specific heat capacity of water found from these data?',
    '%s %s' % (sf(c16), CU), ['%s %s' % (sf(P1 * t1_ / (m16 * d16)), CU), '%s %s' % (sf(P2 * t2_ / (m16 * d16)), CU), '%s %s' % (sf((P1 * t1_ + P2 * t2_) / 2 / (m16 * d16)), CU)],
    r'設散熱速率為 $h$：$50(480)-480h=80(285)-285h=mc\Delta T$，得 $h=\dfrac{24\,000-22\,800}{480-285}=%s$ W。$mc\Delta T=24\,000-%s\times480=%s$ J，$c=\dfrac{%s}{0.500\times10.0}=%s$ %s。@1、@2 只用一次數據而忽略熱散失；@3 只取兩次能量的平均值，仍未扣除熱散失。' % (sf(h16), sf(h16), sf(c16 * 5, 4), sf(c16 * 5, 4), sf(c16), CU),
    r'Let the rate of heat loss be $h$: $50(480)-480h=80(285)-285h=mc\Delta T$, giving $h=\dfrac{24\,000-22\,800}{480-285}=%s$ W. Then $mc\Delta T=24\,000-%s\times480=%s$ J and $c=\dfrac{%s}{0.500\times10.0}=%s$ %s. @1 and @2 use one set of data and ignore heat loss; @3 averages the two energies, which still includes the heat loss.' % (sf(h16), sf(h16), sf(c16 * 5, 4), sf(c16 * 5, 4), sf(c16), CU)))

# θ–t 曲線（有熱散失）
k17 = 0.035
f17 = lambda t: 20 + 40 * (1 - math.exp(-k17 * t))
def fig17(L):
    return graph(40, 10, 60, 10, r'$t$ / min', r'$\theta$ / °C', [(curve(f17, 0, 40), 'thick')], u=0.9, minor=5)
Q.append(mc(2,
    r'一名學生用電熱器加熱一杯沒有蓋的水，所得水溫 $\theta$ 與時間 $t$ 的關係如圖。他想由線圖求水吸收能量的速率以估算電熱器的功率，並盡量減少熱散失的影響。他應該用',
    r'A student heats a cup of water without a lid. The graph shows the water temperature $\theta$ against time $t$. He wants to find the rate at which the water absorbs energy from the graph to estimate the heater power, reducing the effect of heat loss as much as possible. He should use',
    ('$t=0$ 時曲線的切線的斜率。', 'the slope of the tangent to the curve at $t=0$.'),
    [('$t=40$ min 時曲線的切線的斜率。', 'the slope of the tangent to the curve at $t=40$ min.'),
     ('連接首點與末點的直線的斜率。', 'the slope of the straight line joining the first and last points.'),
     ('曲線最高點的溫度除以總時間。', 'the highest temperature on the curve divided by the total time.')],
    r'開始時水溫等於室溫，幾乎沒有熱散失，所以 $t=0$ 時切線的斜率最接近 $\dfrac{P}{mc}$。水溫愈高散熱愈快，曲線變平，@1 的斜率太小；@2 是平均升溫率，已受熱散失影響；@3 沒有用溫度變化，亦不對。',
    r'At the start the water is at room temperature and there is almost no heat loss, so the slope of the tangent at $t=0$ is closest to $\dfrac{P}{mc}$. As the water gets hotter it loses heat faster and the curve flattens, so @1 is too small; @2 is the average rate, already affected by heat loss; @3 does not even use a temperature change.',
    fig=fig17('zh')))

Q.append(mc(2,
    r'用電熱器加熱水以量度其比熱容量時，溫度計的讀數只準確至 $\pm0.5$ °C。為何水的溫度上升不宜太小（例如只有 2 °C）？',
    r'In measuring the specific heat capacity of water with a heater, the thermometer can only be read to $\pm0.5$ °C. Why should the temperature rise of the water not be too small (e.g. only 2 °C)?',
    ('溫度讀數的誤差佔溫度上升的百分比會很大。', 'The reading error would be a large percentage of the temperature rise.'),
    [('溫度上升太小時，熱散失會更多。', 'More heat would be lost if the temperature rise is small.'),
     ('溫度上升太小時，焦耳計不能量度能量。', 'The joulemeter cannot measure energy if the temperature rise is small.'),
     ('水的比熱容量在低溫時會改變。', 'The specific heat capacity of water changes at low temperatures.')],
    r'若 $\Delta T=2$ °C，讀數誤差 $\pm0.5$ °C 已佔 25%%，結果很不可靠；$\Delta T$ 較大（例如 15 °C）時百分誤差小得多。@1 相反：溫度上升愈大，散熱才愈多；@2、@3 都不正確。',
    r'If $\Delta T=2$ °C, a reading error of $\pm0.5$ °C is already 25%%, making the result unreliable; with a larger $\Delta T$ (e.g. 15 °C) the percentage error is much smaller. @1 is the opposite: a larger rise gives more heat loss; @2 and @3 are not true.'))

Q.append(mcs(3,
    r'甲、乙兩名學生量度同一種食油的比熱容量（真實值約 2000 %s）。甲用有蓋的發泡膠杯，得 2050 %s；乙用沒有蓋的玻璃燒杯，得 2480 %s。下列哪些敍述正確？\\(1) 乙的結果較大，主要因為他的實驗熱散失較多。\\(2) 甲的結果略大於真實值，可能因為杯和電熱器本身也吸收了少量能量。\\(3) 乙只要把加熱時間延長一倍，結果便會較接近真實值。' % (CU, CU, CU),
    r'Students X and Y measure the specific heat capacity of the same cooking oil (true value about 2000 %s). X uses a polystyrene cup with a lid and obtains 2050 %s; Y uses a glass beaker without a lid and obtains 2480 %s. Which of the following statements is/are correct?\\(1) Y\'s result is larger mainly because more heat is lost in his experiment.\\(2) X\'s result is slightly larger than the true value, possibly because the cup and the heater themselves also absorb a little energy.\\(3) If Y simply doubles the heating time, his result will be closer to the true value.' % (CU, CU, CU),
    '12', ['1', '2', '123'],
    r'(1) 正確：玻璃傳熱較好，又沒有蓋，熱散失多，$\Delta T$ 偏小，$c$ 偏大。(2) 正確：$E$ 有部分用來加熱杯和電熱器，令 $c$ 略為偏大。(3) 錯誤：加熱時間愈長，油溫愈高，散熱愈多，結果更差。',
    r'(1) Correct: glass conducts heat better and there is no lid, so more heat is lost, $\Delta T$ is too small and $c$ too large. (2) Correct: part of $E$ heats the cup and heater, making $c$ slightly large. (3) Wrong: heating longer makes the oil hotter and the heat loss larger, so the result becomes worse.'))

Q.append(mc(1,
    r'一名學生把 120 g 的水由 10.0 °C 加熱至 20.0 °C，焦耳計顯示供給了 5.04 kJ 的能量。假設沒有熱散失，求得的水的比熱容量是多少？',
    r'A student heats 120 g of water from 10.0 °C to 20.0 °C. The joulemeter shows that 5.04 kJ of energy is supplied. Assuming no heat loss, what is the specific heat capacity of water obtained?',
    '4200 %s' % CU, ['4.2 %s' % CU, '2100 %s' % CU, '0.0042 %s' % CU],
    r'$c=\dfrac{5040}{0.120\times(20.0-10.0)}=4200$ %s。@1：質量用 120（g）沒有換成 kg；@2：用末溫 20.0 °C 作溫度變化；@3：能量用 kJ、質量用 g。' % CU,
    r'$c=\dfrac{5040}{0.120\times(20.0-10.0)}=4200$ %s. @1: mass 120 (g) not converted to kg; @2: the final temperature 20.0 °C is used as the change; @3: energy in kJ and mass in g are used.' % CU))

# E–ΔT 線圖（方格正方形）
m22 = 0.500
s22 = 7.6e3 / 20
c22 = s22 / m22
def fig22(L):
    return graph(25, 5, 10, 2, r'$\Delta T$ / °C', r'$E$ / kJ', [([(0, 0), (25, 9.5)], 'thick')], u=0.9, minor=5)
Q.append(mc(2,
    r'一名學生用電熱器加熱一塊 0.500 kg 的陶瓷塊（已包隔熱物料），記錄焦耳計讀數 $E$ 及陶瓷塊的溫度上升 $\Delta T$，所得線圖如下。陶瓷的比熱容量是多少？',
    r'A student heats a lagged 0.500 kg ceramic block with a heater and records the joulemeter reading $E$ and the temperature rise $\Delta T$ of the block. The graph is shown below. What is the specific heat capacity of the ceramic?',
    '%s %s' % (g(c22), CU), ['%s %s' % (g(s22), CU), '%s %s' % (sf(c22 / 1000, 2), CU), '%s %s' % (g(s22 * m22), CU)],
    r'斜率 $=\dfrac{7.6\times10^{3}}{20}=%s$ J °C$^{-1}$ $=mc$，$c=\dfrac{%s}{0.500}=%s$ %s。@1：斜率是熱容量，未除以質量；@2：沒有把 kJ 換成 J；@3：把斜率乘以質量。' % (g(s22), g(s22), g(c22), CU),
    r'Slope $=\dfrac{7.6\times10^{3}}{20}=%s$ J °C$^{-1}$ $=mc$, so $c=\dfrac{%s}{0.500}=%s$ %s. @1: the slope is the heat capacity, not yet divided by the mass; @2: kJ not converted to J; @3: the slope is multiplied by the mass.' % (g(s22), g(s22), g(c22), CU),
    fig=fig22('zh')))

# 難：不同質量、同 ΔT，消去杯的熱容量
d24 = 9.0
pts24 = [(0.10, 4.62e3), (0.30, 12.18e3)]
sl24 = (pts24[1][1] - pts24[0][1]) / (pts24[1][0] - pts24[0][0])
c24 = sl24 / d24
chk(c24, 4200)
Q.append(mc(3,
    r'一名學生用同一個發泡膠杯及電熱器，把不同質量 $m$ 的某液體都加熱 9.0 °C，並記錄所需的能量 $E$。杯的溫度與液體相同，熱散失可忽略。部分結果如下：$m=0.10$ kg 時 $E=4.62$ kJ；$m=0.30$ kg 時 $E=12.18$ kJ。考慮杯吸收的能量，液體的比熱容量是多少？',
    r'Using the same polystyrene cup and heater, a student heats different masses $m$ of a liquid, each by 9.0 °C, and records the energy $E$ needed. The cup is at the same temperature as the liquid and heat loss is negligible. Some results: $E=4.62$ kJ when $m=0.10$ kg; $E=12.18$ kJ when $m=0.30$ kg. Taking the energy absorbed by the cup into account, what is the specific heat capacity of the liquid?',
    '%s %s' % (g(c24), CU), ['%s %s' % (sf(4620 / (0.10 * 9)), CU), '%s %s' % (sf(12180 / (0.30 * 9)), CU), '%s %s' % (sf((4620 + 12180) / (0.40 * 9)), CU)],
    r'$E=(mc+C_\text{杯})\Delta T$，兩組相減消去杯：$12\,180-4620=(0.30-0.10)\,c\,(9.0)$，$c=\dfrac{7560}{0.20\times9.0}=4200$ %s。@1、@2 只用一組數據，把杯吸收的能量也算作液體的；@3 把兩組相加，同樣沒有扣除杯。' % CU,
    r'$E=(mc+C_\text{cup})\Delta T$. Subtracting the two sets removes the cup: $12\,180-4620=(0.30-0.10)\,c\,(9.0)$, so $c=\dfrac{7560}{0.20\times9.0}=4200$ %s. @1 and @2 use one set only, counting the cup\'s energy as the liquid\'s; @3 adds the two sets, which still includes the cup.' % CU))

Q.append(mc(1,
    r'要量度一種液體的比熱容量，下列哪一種容器最能減少熱散失？',
    r'To measure the specific heat capacity of a liquid, which of the following containers reduces heat loss the most?',
    ('有蓋的發泡膠杯', 'a polystyrene cup with a lid'),
    [('沒有蓋的發泡膠杯', 'a polystyrene cup without a lid'), ('有蓋的鋁罐', 'an aluminium can with a lid'), ('沒有蓋的玻璃燒杯', 'a glass beaker without a lid')],
    r'發泡膠是熱的不良導體，減少傳導；蓋減少對流及蒸發。@1 沒有蓋；@2 鋁是良導體，而且會吸收較多能量；@3 兩方面都較差。',
    r'Polystyrene is a poor conductor (less conduction) and the lid reduces convection and evaporation. @1 has no lid; @2: aluminium is a good conductor and absorbs more energy; @3 is worse in both ways.'))

Q.append(mc(2,
    r'一名學生用標示為「50 W」的電熱器加熱金屬塊，並以 $E=Pt$（$P=50$ W）計算供給的能量。實際上電熱器的輸出功率只有 46 W。熱散失可忽略。他計得的比熱容量會',
    r'A student heats a metal block with a heater labelled "50 W" and calculates the energy supplied by $E=Pt$ with $P=50$ W. In fact the output power of the heater is only 46 W. Heat loss is negligible. The specific heat capacity he calculates will be',
    ('偏大，因為計算所用的能量大於實際供給的能量。', 'too large, because the energy used in the calculation is larger than that actually supplied.'),
    [('偏小，因為計算所用的能量大於實際供給的能量。', 'too small, because the energy used in the calculation is larger than that actually supplied.'),
     ('偏大，因為金屬塊的溫度上升偏大。', 'too large, because the temperature rise of the block is too large.'),
     ('不變，因為溫度上升是實際量度的。', 'unchanged, because the temperature rise is actually measured.')],
    r'計算用的 $E=50t$ 大於實際的 $46t$，但 $\Delta T$ 是由實際的 $46t$ 產生的，$c=\dfrac{E}{m\Delta T}$ 偏大（約大 9%%）。用焦耳計直接量度能量可避免這問題。',
    r'The $E=50t$ used is larger than the actual $46t$, but $\Delta T$ comes from the actual $46t$, so $c=\dfrac{E}{m\Delta T}$ is too large (by about 9%%). Measuring the energy directly with a joulemeter avoids this problem.'))

m27, E27, a27, s27, x27 = 0.200, 8.40e3, 20.0, 29.0, 30.0
c27w = E27 / (m27 * (s27 - a27))
Q.append(mc(3,
    r'一名學生用 8.40 kJ 的能量加熱 0.200 kg、20.0 °C 的水。關掉電熱器時水溫為 29.0 °C；繼續攪拌後，水溫最高升至 30.0 °C。若他錯誤地用關掉電熱器時的溫度計算，所得的水的比熱容量是多少？假設沒有熱散失。',
    r'A student supplies 8.40 kJ of energy to 0.200 kg of water at 20.0 °C. When the heater is switched off the water is at 29.0 °C; with further stirring, the water reaches a highest temperature of 30.0 °C. If he wrongly uses the temperature at switch-off, what value of the specific heat capacity of water does he obtain? Assume no heat loss.',
    '%s %s' % (sf(c27w), CU), ['4200 %s' % CU, '%s %s' % (sf(E27 / (m27 * s27)), CU), '%s %s' % (sf(c27w / 1000), CU)],
    r'錯誤做法：$c=\dfrac{8400}{0.200\times(29.0-20.0)}=%s$ %s（偏大）。@1 是用最高溫 30.0 °C 得出的正確值；@2：用 29.0 °C 作溫度變化；@3：沒有把 kJ 換成 J。' % (sf(c27w), CU),
    r'Wrong method: $c=\dfrac{8400}{0.200\times(29.0-20.0)}=%s$ %s (too large). @1 is the correct value using the highest temperature 30.0 °C; @2 uses 29.0 °C as the change; @3: kJ not converted to J.' % (sf(c27w), CU)))

Q.append(mc(1,
    r'量度水的比熱容量時，下列哪一項做法會令結果較不準確？',
    r'In measuring the specific heat capacity of water, which of the following would make the result less accurate?',
    ('用玻璃燒杯代替發泡膠杯', 'using a glass beaker instead of a polystyrene cup'),
    [('在杯上加蓋', 'covering the cup with a lid'), ('加熱期間不停攪拌水', 'stirring the water all the time during heating'),
     ('確保電熱器完全浸在水中', 'making sure the heater is fully immersed in the water')],
    r'玻璃的導熱比發泡膠好，熱散失增加，$c$ 偏大。其餘三項都能令結果更準確：@1 減少對流及蒸發；@2 令水溫均勻；@3 避免能量直接散失到空氣。',
    r'Glass conducts heat better than polystyrene, so more heat is lost and $c$ is too large. The other three improve the result: @1 reduces convection and evaporation; @2 makes the temperature uniform; @3 prevents energy from going directly to the air.'))

Q.append(mc(2,
    r'量度比熱容量時，用焦耳計量度能量比用「功率 × 時間」（功率取電熱器上的標示值）好，主要因為',
    r'In measuring specific heat capacity, measuring the energy with a joulemeter is better than using "power × time" (with the power taken from the heater\'s label), mainly because',
    ('焦耳計直接量度實際供給的能量，即使電熱器的功率與標示值不同或有變化。', 'the joulemeter measures the energy actually supplied, even if the power differs from the label or varies.'),
    [('焦耳計可以減少熱散失。', 'the joulemeter reduces heat loss.'),
     ('焦耳計可以量度液體吸收的能量。', 'the joulemeter measures the energy absorbed by the liquid.'),
     ('用焦耳計時不需要量度溫度。', 'temperature need not be measured when a joulemeter is used.')],
    r'電熱器的實際功率可能與標示值不同（例如電源電壓有變），焦耳計記錄的是實際供給電熱器的能量。@1 焦耳計與熱散失無關；@2 焦耳計量度的是供給電熱器的能量，不是液體吸收的能量（兩者之差就是熱散失）；@3 錯誤。',
    r'The actual power may differ from the label (e.g. if the supply voltage changes); the joulemeter records the energy actually supplied to the heater. @1: the joulemeter has nothing to do with heat loss; @2: it measures the energy supplied to the heater, not that absorbed by the liquid (the difference is the heat loss); @3 is wrong.'))

# 難：無蓋時的 θ–t 曲線
fX = lambda t: 20 + 40 * (1 - math.exp(-0.03 * t))
fQ = lambda t: 20 + (1.2 / 0.12) * (1 - math.exp(-0.12 * t))
fP = lambda t: 20 + 60 * (1 - math.exp(-0.03 * t))
fR = lambda t: 20 + 0.55 * t
def fig33(L):
    curves = [(curve(f, 0, 30), 'thick') for f in (fX, fQ, fP, fR)]
    return graph(30, 5, 60, 10, r'$t$ / min', r'$\theta$ / °C', curves, u=0.8, minor=5,
                 labels=[(30, fX(30), 'X', 'right'), (30, fQ(30), 'Q', 'right'), (30, fP(30), 'P', 'right'), (30, fR(30), 'R', 'right')])
Q.append(mcfix(3,
    r'一名學生用電熱器加熱一杯有蓋的水，水的初溫等於室溫，所得水溫 $\theta$ 與時間 $t$ 的關係為圖中的曲線 X。若他除去杯蓋，其他條件不變，重做實驗，所得的曲線最可能是哪一條？',
    r'A student heats a cup of water with a lid using a heater. The water starts at room temperature and the graph of water temperature $\theta$ against time $t$ is curve X. If he removes the lid and repeats the experiment with everything else unchanged, which curve is he most likely to obtain?',
    ['P', 'Q', 'R', ('與 X 重疊', 'the same as X')], 'B',
    r'開始時水溫等於室溫，有沒有蓋都幾乎沒有熱散失，初始斜率 $\dfrac{P}{mc}$ 相同；之後沒有蓋時散熱較多，曲線較早變平，處於 X 之下，即 Q。P 的初始斜率較大，R 的初始斜率較小，都不對；沒有蓋時散熱較多，不會與 X 重疊。',
    r'At the start the water is at room temperature, so there is almost no heat loss with or without a lid and the initial slope $\dfrac{P}{mc}$ is the same. Later, without the lid more heat is lost and the curve flattens earlier, lying below X: curve Q. P has a larger initial slope and R a smaller one, so both are wrong; with more heat loss the curve cannot be the same as X.',
    fig=fig33('zh')))

P39, t39, m39, d39 = 36, 8.0 * 60, 1.50, 25.6
c39 = P39 * t39 / (m39 * d39)
chk(c39, 450)
Q.append(mc(1,
    r'一個 36 W 的電熱器插入一塊包有隔熱物料的 1.50 kg 鐵塊中，開啟 8.0 分鐘後，鐵塊的溫度上升了 25.6 °C。假設沒有熱散失，求得的鐵的比熱容量是多少？',
    r'A 36 W heater is inserted into a lagged 1.50 kg iron block. After it is switched on for 8.0 minutes, the temperature of the block rises by 25.6 °C. Assuming no heat loss, what is the specific heat capacity of iron obtained?',
    '%s %s' % (g(c39), CU), ['%s %s' % (g(c39 / 60), CU), '%s %s' % (g(round(P39 * t39 / d39)), CU), '%s %s' % (sf(P39 * t39 * m39 / d39), CU)],
    r'$c=\dfrac{Pt}{m\Delta T}=\dfrac{36\times(8.0\times60)}{1.50\times25.6}=%s$ %s。@1：時間用 8.0（分鐘）沒有換成秒；@2：沒有除以質量；@3：把質量乘上去。' % (g(c39), CU),
    r'$c=\dfrac{Pt}{m\Delta T}=\dfrac{36\times(8.0\times60)}{1.50\times25.6}=%s$ %s. @1: time 8.0 (minutes) not converted to seconds; @2: not divided by the mass; @3: multiplied by the mass instead.' % (g(c39), CU)))

cm40, ct40 = 1050, 900
fr40 = (1 - ct40 / cm40) * 100
Q.append(mc(3,
    r'一名學生用電熱法量得鋁的比熱容量為 1050 %s，而公認值為 900 %s。假設誤差全因熱散失引起，供給的能量中約有多少百分比散失到周圍？' % (CU, CU),
    r'A student obtains 1050 %s for the specific heat capacity of aluminium by an electrical method. The accepted value is 900 %s. Assuming the error is due only to heat loss, about what percentage of the energy supplied is lost to the surroundings?' % (CU, CU),
    r'%s\%%' % sf(fr40), [r'%s\%%' % sf((cm40 - ct40) / ct40 * 100), r'%s\%%' % sf(ct40 / cm40 * 100), r'%s\%%' % sf((cm40 - ct40) / (cm40 + ct40) * 100)],
    r'同一組數據 $E$、$m$、$\Delta T$：量得值 $\dfrac{E}{m\Delta T}=1050$，而鋁實際吸收的能量 $=900\,m\Delta T$。散失的比例 $=\dfrac{1050-900}{1050}=%s\%%$。@1 除以 900（是百分誤差，不是散失比例）；@2 是被鋁吸收的比例；@3 錯誤地除以兩值之和。' % sf(fr40),
    r'With the same $E$, $m$ and $\Delta T$: measured $\dfrac{E}{m\Delta T}=1050$, while the energy really absorbed is $900\,m\Delta T$. Fraction lost $=\dfrac{1050-900}{1050}=%s\%%$. @1 divides by 900 (that is the percentage error, not the fraction lost); @2 is the fraction absorbed by the aluminium; @3 wrongly divides by the sum of the two values.' % sf(fr40)))

E41, m41, d41, C41 = 9.00e3, 0.250, 8.0, 125
c41 = (E41 - C41 * d41) / (m41 * d41)
chk(c41, 4000)
Q.append(mc(2,
    r'一名學生把 0.250 kg 的某液體盛於一個熱容量為 125 J °C$^{-1}$ 的金屬杯內加熱。焦耳計顯示供給了 9.00 kJ 的能量，液體和杯的溫度都上升了 8.0 °C。假設沒有熱散失到周圍，液體的比熱容量是多少？',
    r'A student heats 0.250 kg of a liquid in a metal cup of heat capacity 125 J °C$^{-1}$. The joulemeter shows that 9.00 kJ of energy is supplied, and the temperatures of the liquid and the cup both rise by 8.0 °C. Assuming no heat is lost to the surroundings, what is the specific heat capacity of the liquid?',
    '%s %s' % (g(c41), CU), ['%s %s' % (g(E41 / (m41 * d41)), CU), '%s %s' % (g((E41 + C41 * d41) / (m41 * d41)), CU), '%s %s' % (g(E41 / (m41 * d41) - C41), CU)],
    r'$E=mc\Delta T+C\Delta T$：$9000=0.250\,c\,(8.0)+125(8.0)$，$c=\dfrac{9000-1000}{2.0}=%s$ %s。@1 忽略了杯吸收的能量；@2 把杯的能量加上而不是減去；@3 先忽略杯求得 4500，再直接減去杯的熱容量 125，單位不符。' % (g(c41), CU),
    r'$E=mc\Delta T+C\Delta T$: $9000=0.250\,c\,(8.0)+125(8.0)$, so $c=\dfrac{9000-1000}{2.0}=%s$ %s. @1 ignores the energy absorbed by the cup; @2 adds the cup\'s energy instead of subtracting it; @3 first ignores the cup to get 4500 and then subtracts the heat capacity of the cup, 125, directly, though the units differ.' % (g(c41), CU)))

Q.append(mc(1,
    r'用電熱器加熱杯中的液體時，須要不停攪拌液體，主要是為了',
    r'When a liquid in a cup is heated by a heater, the liquid must be stirred all the time mainly to',
    ('使液體各處的溫度均勻，溫度計讀數能代表整杯液體的溫度。', 'make the temperature uniform so that the thermometer reading represents the whole liquid.'),
    [('使電熱器供給更多能量。', 'make the heater supply more energy.'),
     ('減少液體經杯壁散失的熱。', 'reduce the heat lost through the wall of the cup.'),
     ('使液體較快冷卻至室溫。', 'make the liquid cool to room temperature faster.')],
    r'電熱器附近的液體較熱，不攪拌時溫度計只量到局部溫度。@1 攪拌不會改變電熱器的功率；@2 攪拌不能減少經杯壁的傳導；@3 與實驗目的無關。',
    r'Liquid near the heater is hotter; without stirring the thermometer only measures a local temperature. @1: stirring does not change the heater power; @2: stirring does not reduce conduction through the wall; @3 is irrelevant.'))

P43, t43, m43, d43 = 60, 6 * 60 + 30, 0.40, 14.0
c43 = P43 * t43 / (m43 * d43)
Q.append(mc(1,
    r'一名學生用 60 W 的電熱器加熱 0.40 kg 的水 6 分 30 秒，水溫上升 14.0 °C。假設沒有熱散失，求得的水的比熱容量是多少？',
    r'A student heats 0.40 kg of water with a 60 W heater for 6 min 30 s. The water temperature rises by 14.0 °C. Assuming no heat loss, what is the specific heat capacity of water obtained?',
    '%s %s' % (sf(c43), CU), ['%s %s' % (sf(P43 * 378 / (m43 * d43)), CU), '%s %s' % (sf(P43 * 6.5 / (m43 * d43)), CU), '%s %s' % (sf(P43 * t43 / d43), CU)],
    r'$t=6\times60+30=390$ s，$c=\dfrac{60\times390}{0.40\times14.0}=%s$ %s。@1：把 6 分 30 秒當作 6.30 分鐘（378 s）；@2：時間用 6.5（分鐘）沒有換成秒；@3：沒有除以質量。' % (sf(c43), CU),
    r'$t=6\times60+30=390$ s, $c=\dfrac{60\times390}{0.40\times14.0}=%s$ %s. @1 takes 6 min 30 s as 6.30 min (378 s); @2 uses 6.5 (minutes) without converting to seconds; @3 does not divide by the mass.' % (sf(c43), CU)))

# ---- SQ ----
E1, m1, d1 = 6.84e3, 0.150, 19.0
c1 = E1 / (m1 * d1)
chk(c1, 2400)
Q.append(sq(1,
    r'一名學生用下圖的裝置量度甘油的比熱容量。杯內有 0.150 kg 的甘油。加熱前焦耳計歸零；加熱後焦耳計讀數為 6.84 kJ，甘油的溫度上升了 19.0 °C。',
    r'A student uses the set-up below to measure the specific heat capacity of glycerine. The cup contains 0.150 kg of glycerine. The joulemeter is reset to zero before heating; after heating it reads 6.84 kJ and the temperature of the glycerine has risen by 19.0 °C.',
    [P(1, 1, r'加熱期間為何要用攪拌器攪拌甘油？', r'Why should the glycerine be stirred with the stirrer during heating?',
       r'使甘油各處溫度均勻（溫度計讀數代表整杯甘油的溫度）。 \quad 1', r'To make the temperature of the glycerine uniform (so the thermometer reading represents the whole liquid). \quad 1', '1'),
     P(1, 1, r'杯蓋有甚麼作用？', r'What is the purpose of the lid?',
       r'減少因對流及蒸發而散失的熱。 \quad 1', r'To reduce heat loss by convection and evaporation. \quad 1', '1'),
     P(2, 2, r'假設沒有熱散失，求甘油的比熱容量。', r'Assuming no heat loss, find the specific heat capacity of glycerine.',
       r'$c=\dfrac{E}{m\Delta T}=\dfrac{6840}{0.150\times19.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(c1), CU),
       r'$c=\dfrac{E}{m\Delta T}=\dfrac{6840}{0.150\times19.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(c1), CU), '1M+1A')],
    fig_zh=fig_cup('zh', joule='06.84 kJ'), fig_en=fig_cup('en', joule='06.84 kJ')))

j0, j1, a2, b2 = 1.35, 17.55, 22.0, 39.5
E2 = (j1 - j0) * 1e3
c2 = E2 / (1.00 * (b2 - a2))
Q.append(sq(2,
    r'一名學生用下圖的裝置量度鋁的比熱容量。鋁塊的質量為 1.00 kg。結果如下：\\焦耳計讀數：開始時 1.35 kJ，完結時 17.55 kJ\\鋁塊溫度：開始時 22.0 °C，最高溫度 39.5 °C',
    r'A student uses the set-up below to measure the specific heat capacity of aluminium. The mass of the block is 1.00 kg. Results:\\Joulemeter reading: 1.35 kJ at the start, 17.55 kJ at the end\\Temperature of block: 22.0 °C at the start, highest temperature 39.5 °C',
    [P(1, 1, r'求供給的能量。', r'Find the energy supplied.',
       r'$E=17.55-1.35=16.20$ kJ $=%s$ J \quad 1A' % g(E2), r'$E=17.55-1.35=16.20$ kJ $=%s$ J \quad 1A' % g(E2), '1A'),
     P(2, 2, r'求鋁的比熱容量。', r'Find the specific heat capacity of aluminium.',
       r'$c=\dfrac{%s}{1.00\times(39.5-22.0)}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(E2), sf(c2), CU),
       r'$c=\dfrac{%s}{1.00\times(39.5-22.0)}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(E2), sf(c2), CU), '1M+1A'),
     P(2, 3, r'鋁的比熱容量的公認值為 900 %s。解釋為何 (b) 的答案較大。' % CU, r'The accepted value for aluminium is 900 %s. Explain why the answer to (b) is larger.' % CU,
       r'有熱散失到周圍（例如經頂部及隔熱物料）。 \quad 1\\鋁塊吸收的能量少於 $E$，$\Delta T$ 偏小，故 $c=\dfrac{E}{m\Delta T}$ 偏大。 \quad 1',
       r'Heat is lost to the surroundings (e.g. through the top and the lagging). \quad 1\\The block absorbs less than $E$, so $\Delta T$ is too small and $c=\dfrac{E}{m\Delta T}$ is too large. \quad 1', '1+1'),
     P(1, 2, r'除了包隔熱物料外，再建議一個改善方法。', r'Apart from lagging, suggest one more improvement.',
       r'例如：開始前把鋁塊冷卻至室溫以下，令末溫高出室溫的度數與初溫低於室溫的度數相同；或在鋁塊頂部亦加上隔熱物料。 \quad 1',
       r'e.g. cool the block below room temperature first so that it ends as far above room temperature as it started below; or also cover the top of the block with insulating material. \quad 1', '1')],
    fig_zh=fig_block('zh'), fig_en=fig_block('en')))

th3 = ['20.0', '22.3', '24.6', '26.9', '29.2', '31.4', '33.5']
r3 = (29.2 - 20.0) / 4
c3 = 48 * 60 / (0.300 * r3)
Q.append(sq(2,
    r'一名學生用 48 W 的電熱器加熱發泡膠杯內 0.300 kg 的水（初溫等於室溫），每分鐘記錄一次水溫 $\theta$，結果如下表。',
    r'A student heats 0.300 kg of water (initially at room temperature) in a polystyrene cup with a 48 W heater and records the water temperature $\theta$ every minute. The results are shown in the table.',
    [P(2, 2, r'用首 4 分鐘的數據求水的比熱容量。', r'Use the data for the first 4 minutes to find the specific heat capacity of water.',
       r'$c=\dfrac{Pt}{m\Delta T}=\dfrac{48\times240}{0.300\times(29.2-20.0)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(c3), CU),
       r'$c=\dfrac{Pt}{m\Delta T}=\dfrac{48\times240}{0.300\times(29.2-20.0)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(c3), CU), '1M+1A'),
     P(2, 3, r'由表可見，第 5、6 分鐘每分鐘的溫度上升較小。解釋原因。', r'The table shows that the temperature rise per minute is smaller in the 5th and 6th minutes. Explain why.',
       r'水溫愈高，與室溫的溫度差愈大， \quad 1\\散熱的速率愈大，水吸收能量的淨速率減少，所以每分鐘的溫度上升較小。 \quad 1',
       r'The hotter the water, the larger its temperature difference from the room, \quad 1\\so heat is lost faster and the net rate of energy gain falls, giving a smaller rise per minute. \quad 1', '1+1'),
     P(1, 2, r'若改用全部 6 分鐘的數據計算，所得的比熱容量會較 (a) 的答案大還是小？', r'If the data for all 6 minutes are used instead, will the specific heat capacity obtained be larger or smaller than the answer to (a)?',
       r'較大（後段熱散失較多，平均升溫率較小）。 \quad 1', r'Larger (more heat is lost later, so the average rate of temperature rise is smaller). \quad 1', '1')],
    **ttable([('$t$ / min', ['0', '1', '2', '3', '4', '5', '6']), (r'$\theta$ / °C', th3)],
             [('$t$ / min', ['0', '1', '2', '3', '4', '5', '6']), (r'$\theta$ / °C', th3)], hw=1.6, cw=1.0)))

Q.append(sq(2,
    r'室溫為 25 °C。一名學生要用電熱器把一杯水的溫度提高約 14 °C，以量度水的比熱容量。她想令熱散失的影響盡量減少。',
    r'The room temperature is 25 °C. A student wants to raise the temperature of a cup of water by about 14 °C with a heater to measure the specific heat capacity of water. She wants to reduce the effect of heat loss as much as possible.',
    [P(1, 1, r'加熱前，她應先把水冷卻至多少度？', r'To what temperature should she first cool the water before heating?',
       r'18 °C \quad 1', r'18 °C \quad 1', '1'),
     P(2, 3, r'解釋這樣做如何減少熱散失對結果的影響。', r'Explain how this reduces the effect of heat loss on the result.',
       r'水溫低於室溫時（18 °C 至 25 °C）從周圍吸收熱，高於室溫時（25 °C 至 32 °C）向周圍散熱。 \quad 1\\兩段的溫度差相若，吸收與散失的熱大致抵消。 \quad 1',
       r'Below room temperature (18 °C to 25 °C) the water gains heat from the surroundings; above it (25 °C to 32 °C) it loses heat. \quad 1\\The temperature differences are similar, so the heat gained and lost roughly cancel. \quad 1', '1+1'),
     P(1, 2, r'若她把水冷卻至 5 °C 再加熱至 19 °C，結果會偏大還是偏小？', r'If she cools the water to 5 °C and then heats it to 19 °C, will the result be too large or too small?',
       r'偏小（整段時間水都從周圍吸熱，$\Delta T$ 偏大）。 \quad 1', r'Too small (the water gains heat from the surroundings all the time, so $\Delta T$ is too large). \quad 1', '1')]))

d5 = 6.0
ms5 = [0.100, 0.200, 0.300]
C5 = 90
c5t = 2100
E5s = [(m * c5t + C5) * d5 for m in ms5]
sl5 = (E5s[2] - E5s[0]) / (ms5[2] - ms5[0])
Q.append(sq(3,
    r'一名學生用同一個杯和電熱器，把不同質量 $m$ 的某種油都加熱 6.0 °C，記錄所需的能量 $E$。杯的溫度與油相同，熱散失可忽略。結果如下表。',
    r'Using the same cup and heater, a student heats different masses $m$ of an oil, each by 6.0 °C, and records the energy $E$ needed. The cup is at the same temperature as the oil and heat loss is negligible. The results are shown in the table.',
    [P(2, 2, r'證明 $E$ 隨 $m$ 每增加 0.100 kg 便增加相同的數量，並寫出這數量。', r'Show that $E$ increases by the same amount for every 0.100 kg increase in $m$, and state this amount.',
       r'$%s-%s=%s-%s=%s$ J \quad 1M+1A' % (g(E5s[1]), g(E5s[0]), g(E5s[2]), g(E5s[1]), g(E5s[1] - E5s[0])),
       r'$%s-%s=%s-%s=%s$ J \quad 1M+1A' % (g(E5s[1]), g(E5s[0]), g(E5s[2]), g(E5s[1]), g(E5s[1] - E5s[0])), '1M+1A'),
     P(2, 2, r'求油的比熱容量。', r'Find the specific heat capacity of the oil.',
       r'$%s=0.100\times c\times6.0$ \quad 1M\\$c=%s$ %s \quad 1A' % (g(E5s[1] - E5s[0]), g(c5t), CU),
       r'$%s=0.100\times c\times6.0$ \quad 1M\\$c=%s$ %s \quad 1A' % (g(E5s[1] - E5s[0]), g(c5t), CU), '1M+1A'),
     P(2, 3, r'求杯的熱容量，並解釋為何 $E$ 與 $m$ 不成正比。', r'Find the heat capacity of the cup, and explain why $E$ is not directly proportional to $m$.',
       r'$%s=0.100(%s)(6.0)+C(6.0)$，$C=%s$ J °C$^{-1}$ \quad 1A\\每次都有一部分能量用來加熱杯，這部分與 $m$ 無關。 \quad 1' % (g(E5s[0]), g(c5t), g(C5)),
       r'$%s=0.100(%s)(6.0)+C(6.0)$, $C=%s$ J °C$^{-1}$ \quad 1A\\Each time part of the energy heats the cup, and this part does not depend on $m$. \quad 1' % (g(E5s[0]), g(c5t), g(C5)), '1A+1')],
    **ttable([('$m$ / kg', ['0.100', '0.200', '0.300']), ('$E$ / J', [g(x) for x in E5s])],
             [('$m$ / kg', ['0.100', '0.200', '0.300']), ('$E$ / J', [g(x) for x in E5s])], hw=1.8, cw=1.6)))

Q.append(sq(2,
    r'一名學生要用電熱法量度一塊金屬塊（已知質量，有兩個孔）的比熱容量。實驗室提供浸沒式電熱器、焦耳計、溫度計、隔熱物料及低壓電源。',
    r'A student wants to measure the specific heat capacity of a metal block (of known mass, with two holes) by an electrical method. A low-voltage supply, an immersion heater, a joulemeter, a thermometer and insulating material are provided.',
    [P(4, 5, r'描述實驗步驟，並寫出須記錄的數據。', r'Describe the procedure and state the data to be recorded.',
       r'把電熱器及溫度計插入兩個孔，用隔熱物料包着金屬塊；電熱器經焦耳計接到電源。 \quad 1\\記錄金屬塊的初溫及焦耳計的初讀數。 \quad 1\\接通電源加熱一段時間（例如溫度上升約 15 °C）後關掉。 \quad 1\\記錄金屬塊達到的最高溫度及焦耳計的末讀數。 \quad 1',
       r'Insert the heater and the thermometer into the two holes and wrap the block with insulating material; connect the heater to the supply through the joulemeter. \quad 1\\Record the initial temperature of the block and the initial joulemeter reading. \quad 1\\Switch on and heat for some time (e.g. a rise of about 15 °C), then switch off. \quad 1\\Record the highest temperature reached and the final joulemeter reading. \quad 1', '1+1+1+1'),
     P(1, 2, r'寫出計算比熱容量 $c$ 的式子，並說明式中各符號的意思。', r'Write down the equation for calculating the specific heat capacity $c$ and state the meaning of each symbol.',
       r'$c=\dfrac{E}{m\Delta T}$；$E$：焦耳計讀數之差，$m$：金屬塊質量，$\Delta T$：最高溫度減初溫。 \quad 1',
       r'$c=\dfrac{E}{m\Delta T}$; $E$: difference of joulemeter readings, $m$: mass of block, $\Delta T$: highest temperature minus initial temperature. \quad 1', '1'),
     P(1, 2, r'在插溫度計的孔內應加甚麼？為甚麼？', r'What should be added to the thermometer hole, and why?',
       r'加數滴油，改善溫度計與金屬塊之間的熱接觸。 \quad 1', r'A few drops of oil, to improve the thermal contact between the thermometer and the block. \quad 1', '1')]))

E7, m7, a7, b7 = 21.0e3, 0.400, 18, 30
c7 = E7 / (m7 * (b7 - a7))
pe7 = (float(sf(c7)) - 4200) / 4200 * 100
Q.append(sq(2,
    r'一名學生用電熱器加熱 0.400 kg 的水，焦耳計顯示供給了 21.0 kJ 的能量。下圖顯示加熱前及加熱後（攪拌後的最高溫度）溫度計的讀數。',
    r'A student heats 0.400 kg of water with a heater; the joulemeter shows that 21.0 kJ of energy is supplied. The figure shows the thermometer readings before heating and after heating (the highest temperature after stirring).',
    [P(1, 1, r'水的溫度上升了多少？', r'What is the temperature rise of the water?',
       r'$30-18=12$ °C \quad 1A', r'$30-18=12$ °C \quad 1A', '1A'),
     P(2, 2, r'求水的比熱容量。', r'Find the specific heat capacity of water.',
       r'$c=\dfrac{21\,000}{0.400\times12}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(c7), CU),
       r'$c=\dfrac{21\,000}{0.400\times12}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(c7), CU), '1M+1A'),
     P(2, 2, r'水的比熱容量的公認值為 4200 %s。求 (b) 的答案的百分誤差，並指出一個可能的原因。' % CU, r'The accepted value for water is 4200 %s. Find the percentage error of the answer to (b) and give one possible cause.' % CU,
       r'$\dfrac{%s-4200}{4200}\times100\%%=%s\%%$ \quad 1A\\熱散失到周圍（或杯吸收了能量）。 \quad 1' % (sf(c7), sf(pe7, 2)),
       r'$\dfrac{%s-4200}{4200}\times100\%%=%s\%%$ \quad 1A\\Heat lost to the surroundings (or energy absorbed by the cup). \quad 1' % (sf(c7), sf(pe7, 2)), '1A+1')],
    fig_zh=fig_two_therm('zh', a7, b7, 0, 50), fig_en=fig_two_therm('en', a7, b7, 0, 50)))

E8, m8, d8, P1_, t1s, P2_, t2s = None, 0.400, 8.0, 40, 400, 60, 260
h8 = (P1_ * t1s - P2_ * t2s) / (t1s - t2s)
c8 = (P1_ * t1s - h8 * t1s) / (m8 * d8)
Q.append(sq(3,
    r'一名學生用兩個不同的電熱器，先後把同一杯 0.400 kg 的水由 24.0 °C 加熱至 32.0 °C（室溫為 20.0 °C）。用 40 W 的電熱器需時 400 s；用 60 W 的電熱器需時 260 s。',
    r'A student uses two different heaters, one after the other, to heat the same cup of 0.400 kg of water from 24.0 °C to 32.0 °C (room temperature is 20.0 °C). The 40 W heater takes 400 s and the 60 W heater takes 260 s.',
    [P(1, 2, r'為何可以假設兩次實驗中水散失熱量的平均速率相同？', r'Why can the average rate of heat loss of the water be assumed to be the same in both experiments?',
       r'兩次水溫的範圍相同（與室溫的溫度差相同）。 \quad 1', r'The water goes through the same temperature range in both (same temperature differences from the room). \quad 1', '1'),
     P(2, 3, r'設水散失熱量的平均速率為 $h$，求 $h$。', r'Let the average rate of heat loss be $h$. Find $h$.',
       r'$40(400)-400h=60(260)-260h$ \quad 1M\\$h=\dfrac{16\,000-15\,600}{140}=%s$ W \quad 1A' % sf(h8),
       r'$40(400)-400h=60(260)-260h$ \quad 1M\\$h=\dfrac{16\,000-15\,600}{140}=%s$ W \quad 1A' % sf(h8), '1M+1A'),
     P(2, 2, r'求水的比熱容量。', r'Find the specific heat capacity of water.',
       r'$mc\Delta T=16\,000-%s\times400=%s$ J \quad 1M\\$c=\dfrac{%s}{0.400\times8.0}=%s$ %s \quad 1A' % (sf(h8), sf(c8 * m8 * d8, 4), sf(c8 * m8 * d8, 4), sf(c8), CU),
       r'$mc\Delta T=16\,000-%s\times400=%s$ J \quad 1M\\$c=\dfrac{%s}{0.400\times8.0}=%s$ %s \quad 1A' % (sf(h8), sf(c8 * m8 * d8, 4), sf(c8 * m8 * d8, 4), sf(c8), CU), '1M+1A')]))

Q.append(sq(1,
    r'一名學生用下圖的裝置量度水的比熱容量，所得結果比公認值大很多。',
    r'A student uses the set-up below to measure the specific heat capacity of water. The result is much larger than the accepted value.',
    [P(2, 2, r'就容器提出兩項改善建議。', r'Suggest two improvements concerning the container.',
       r'用發泡膠杯代替玻璃燒杯。 \quad 1\\在杯上加蓋。 \quad 1', r'Use a polystyrene cup instead of the glass beaker. \quad 1\\Cover the cup with a lid. \quad 1', '1+1'),
     P(1, 2, r'解釋第一項建議為何能令結果更準確。', r'Explain why your first suggestion makes the result more accurate.',
       r'發泡膠是熱的不良導體，減少經杯壁傳導散失的熱，水吸收的能量更接近焦耳計讀數。 \quad 1',
       r'Polystyrene is a poor conductor of heat, so less heat is lost through the wall and the energy absorbed by the water is closer to the joulemeter reading. \quad 1', '1')],
    fig_zh=fig_cup('zh', lid=False, cup='glass', liq='water'), fig_en=fig_cup('en', lid=False, cup='glass', liq='water')))

# E–ΔT 兩線
def fig10(L):
    return graph(20, 5, 16, 4, r'$\Delta T$ / °C', r'$E$ / kJ', [([(0, 0), (20, 15.2)], 'thick'), ([(0, 0), (20, 7.6)], 'thick')], u=0.8, minor=5,
                 labels=[(20, 15.2, 'A', 'right'), (20, 7.6, 'B', 'right')])
sA = 15.2e3 / 20
Q.append(sq(2,
    r'兩塊由同一種金屬造成的金屬塊 A 和 B（已包隔熱物料），質量分別為 2.00 kg 和 1.00 kg。一名學生分別加熱兩塊金屬塊，記錄供給的能量 $E$ 及溫度上升 $\Delta T$，所得線圖如下。',
    r'Two lagged metal blocks A and B are made of the same metal, of masses 2.00 kg and 1.00 kg respectively. A student heats each block and records the energy $E$ supplied and the temperature rise $\Delta T$. The graphs are shown below.',
    [P(2, 2, r'由線 A 求該金屬的比熱容量。', r'Use line A to find the specific heat capacity of the metal.',
       r'斜率 $=\dfrac{15.2\times10^{3}}{20}=%s$ J °C$^{-1}$ \quad 1M\\$c=\dfrac{%s}{2.00}=%s$ %s \quad 1A' % (g(sA), g(sA), g(sA / 2), CU),
       r'Slope $=\dfrac{15.2\times10^{3}}{20}=%s$ J °C$^{-1}$ \quad 1M\\$c=\dfrac{%s}{2.00}=%s$ %s \quad 1A' % (g(sA), g(sA), g(sA / 2), CU), '1M+1A'),
     P(1, 2, r'為何線 B 的斜率是線 A 的一半？', r'Why is the slope of line B half that of line A?',
       r'斜率 $=mc$；$c$ 相同，B 的質量是 A 的一半。 \quad 1', r'Slope $=mc$; $c$ is the same and the mass of B is half that of A. \quad 1', '1'),
     P(1, 2, r'若加熱 A 時有明顯的熱散失，所得的線會比線 A 較陡還是較平？', r'If there is significant heat loss when A is heated, will the line obtained be steeper or less steep than line A?',
       r'較陡（同一 $E$ 下 $\Delta T$ 較小）。 \quad 1', r'Steeper (for the same $E$, $\Delta T$ is smaller). \quad 1', '1')],
    fig=fig10('zh')))

P11, t11, m11, d11, P11r = 30, 7 * 60, 0.200, 15.5, 32
E11 = P11 * t11
c11 = E11 / (m11 * d11)
c11r = P11r * t11 / (m11 * d11)
Q.append(sq(2,
    r'一名學生用標示為「30 W」的電熱器加熱 0.200 kg 的某液體 7.0 分鐘，液體溫度上升 15.5 °C。假設沒有熱散失。',
    r'A student heats 0.200 kg of a liquid for 7.0 minutes with a heater labelled "30 W". The temperature of the liquid rises by 15.5 °C. Assume no heat loss.',
    [P(1, 1, r'按標示值，電熱器供給了多少能量？', r'According to the label, how much energy is supplied by the heater?',
       r'$E=30\times420=%s$ J \quad 1A' % g(E11), r'$E=30\times420=%s$ J \quad 1A' % g(E11), '1A'),
     P(2, 2, r'求液體的比熱容量。', r'Find the specific heat capacity of the liquid.',
       r'$c=\dfrac{%s}{0.200\times15.5}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(E11), sf(c11), CU),
       r'$c=\dfrac{%s}{0.200\times15.5}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(E11), sf(c11), CU), '1M+1A'),
     P(2, 2, r'後來發現電熱器的實際功率是 32 W。求比熱容量的修正值，並指出 (b) 的答案偏大還是偏小。', r'It is later found that the actual power of the heater is 32 W. Find the corrected specific heat capacity and state whether the answer to (b) is too large or too small.',
       r'$c=\dfrac{32\times420}{0.200\times15.5}=%s$ %s \quad 1A\\(b) 的答案偏小。 \quad 1' % (sf(c11r), CU),
       r'$c=\dfrac{32\times420}{0.200\times15.5}=%s$ %s \quad 1A\\The answer to (b) is too small. \quad 1' % (sf(c11r), CU), '1A+1')]))

mcan, ccan, mw12, d12 = 0.120, 385, 0.250, 10.0
E12 = round((mw12 * 4200 + mcan * ccan) * d12, -1)
Ecan = mcan * ccan * d12
Q.append(sq(2,
    r'一名學生把 0.250 kg 的水盛於一個 0.120 kg 的銅杯內，用電熱器加熱（如圖）。焦耳計顯示供給了 %s kJ 的能量，水和銅杯的溫度都上升了 10.0 °C。銅的比熱容量為 385 %s。假設沒有熱散失到周圍。' % (sf(E12 / 1e3, 4), CU),
    r'A student puts 0.250 kg of water in a 0.120 kg copper cup and heats it with a heater (see figure). The joulemeter shows that %s kJ of energy is supplied, and the temperatures of the water and the cup both rise by 10.0 °C. The specific heat capacity of copper is 385 %s. Assume no heat is lost to the surroundings.' % (sf(E12 / 1e3, 4), CU),
    [P(2, 2, r'求銅杯吸收的能量。', r'Find the energy absorbed by the copper cup.',
       r'$Q=0.120\times385\times10.0$ \quad 1M\\$=%s$ J \quad 1A' % g(Ecan), r'$Q=0.120\times385\times10.0$ \quad 1M\\$=%s$ J \quad 1A' % g(Ecan), '1M+1A'),
     P(2, 2, r'求水的比熱容量。', r'Find the specific heat capacity of water.',
       r'$%s-%s=0.250\times c\times10.0$ \quad 1M\\$c=%s$ %s \quad 1A' % (g(E12), g(Ecan), sf((E12 - Ecan) / 2.5), CU),
       r'$%s-%s=0.250\times c\times10.0$ \quad 1M\\$c=%s$ %s \quad 1A' % (g(E12), g(Ecan), sf((E12 - Ecan) / 2.5), CU), '1M+1A'),
     P(1, 2, r'若計算時忽略銅杯，所得的比熱容量會是多少？', r'If the copper cup is ignored in the calculation, what value of the specific heat capacity is obtained?',
       r'$c=\dfrac{%s}{0.250\times10.0}=%s$ %s \quad 1A' % (g(E12), sf(E12 / 2.5), CU),
       r'$c=\dfrac{%s}{0.250\times10.0}=%s$ %s \quad 1A' % (g(E12), sf(E12 / 2.5), CU), '1A')],
    fig_zh=fig_cup('zh', cup='metal', liq='water', joule='%05.2f kJ' % (E12 / 1e3)), fig_en=fig_cup('en', cup='metal', liq='water', joule='%05.2f kJ' % (E12 / 1e3))))

P13, t13, d13 = 50, 300, 15.0
E13b = P13 * t13
ab13 = 1.00 * 900 * d13
Q.append(sq(3,
    r'一名學生把一個 50 W 的電熱器插入一塊 1.00 kg 的鋁塊中，開啟 300 s，鋁塊的溫度上升了 15.0 °C。鋁的比熱容量的公認值為 900 %s。' % CU,
    r'A student inserts a 50 W heater into a 1.00 kg aluminium block and switches it on for 300 s. The temperature of the block rises by 15.0 °C. The accepted value of the specific heat capacity of aluminium is 900 %s.' % CU,
    [P(2, 2, r'假設沒有熱散失，由實驗數據求鋁的比熱容量。', r'Assuming no heat loss, find the specific heat capacity of aluminium from the data.',
       r'$c=\dfrac{50\times300}{1.00\times15.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(E13b / 15), CU),
       r'$c=\dfrac{50\times300}{1.00\times15.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(E13b / 15), CU), '1M+1A'),
     P(2, 2, r'用公認值求散失到周圍的能量。', r'Use the accepted value to find the energy lost to the surroundings.',
       r'鋁吸收 $=1.00\times900\times15.0=%s$ J \quad 1M\\散失 $=%s-%s=%s$ J \quad 1A' % (g(ab13), g(E13b), g(ab13), g(E13b - ab13)),
       r'Absorbed $=1.00\times900\times15.0=%s$ J \quad 1M\\Lost $=%s-%s=%s$ J \quad 1A' % (g(ab13), g(E13b), g(ab13), g(E13b - ab13)), '1M+1A'),
     P(1, 1, r'求加熱期間散失熱量的平均速率。', r'Find the average rate of heat loss during heating.',
       r'$\dfrac{%s}{300}=%s$ W \quad 1A' % (g(E13b - ab13), g((E13b - ab13) / 300)), r'$\dfrac{%s}{300}=%s$ W \quad 1A' % (g(E13b - ab13), g((E13b - ab13) / 300)), '1A'),
     P(1, 2, r'解釋為何散熱的速率在加熱後期較大。', r'Explain why the rate of heat loss is larger near the end of the heating.',
       r'後期鋁塊溫度較高，與周圍的溫度差較大，散熱較快。 \quad 1', r'Near the end the block is hotter, so its temperature difference from the surroundings is larger and it loses heat faster. \quad 1', '1')]))

def fig14(L):
    lab = {'zh': ('加熱前', '加熱後'), 'en': ('before heating', 'after heating')}[L]
    return PIC + display(0, 0, '004.6 kJ', lab[0], 2.4) + display(3.4, 0, '016.2 kJ', lab[1], 2.4) + END
E14 = (16.2 - 4.6) * 1e3
c14 = E14 / (0.400 * 14.5)
Q.append(sq(1,
    r'一名學生加熱 0.400 kg 的食油，油溫上升了 14.5 °C。下圖顯示加熱前後焦耳計的讀數。假設沒有熱散失。',
    r'A student heats 0.400 kg of cooking oil and its temperature rises by 14.5 °C. The figure shows the joulemeter readings before and after heating. Assume no heat loss.',
    [P(1, 1, r'求供給食油的能量，答案以 J 表示。', r'Find the energy supplied to the oil, in J.',
       r'$E=16.2-4.6=11.6$ kJ $=%s$ J \quad 1A' % g(E14), r'$E=16.2-4.6=11.6$ kJ $=%s$ J \quad 1A' % g(E14), '1A'),
     P(2, 2, r'求食油的比熱容量。', r'Find the specific heat capacity of the cooking oil.',
       r'$c=\dfrac{%s}{0.400\times14.5}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(E14), sf(c14), CU),
       r'$c=\dfrac{%s}{0.400\times14.5}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(E14), sf(c14), CU), '1M+1A')],
    fig_zh=fig14('zh'), fig_en=fig14('en')))

dX, dY = 8.0, 12.0
Q.append(sq(2,
    r'一名學生想比較液體 X 和液體 Y 的比熱容量。她用兩個相同的電熱器，同時加熱兩杯液體 5.0 分鐘。結果：X 的溫度上升 8.0 °C，Y 的溫度上升 12.0 °C。',
    r'A student wants to compare the specific heat capacities of liquids X and Y. She uses two identical heaters to heat the two cups of liquid at the same time for 5.0 minutes. Results: the temperature of X rises by 8.0 °C and that of Y rises by 12.0 °C.',
    [P(2, 2, r'為使比較公平，寫出兩個須保持相同的因素（加熱時間及電熱器除外）。', r'For a fair comparison, state two factors (other than the heating time and the heaters) that must be kept the same.',
       r'液體的質量；容器的種類（及有沒有蓋）；初溫等。（任何兩項） \quad 1+1', r'Mass of liquid; type of container (and whether it has a lid); initial temperature, etc. (any two) \quad 1+1', '1+1'),
     P(1, 2, r'哪種液體的比熱容量較大？解釋你的答案。', r'Which liquid has the larger specific heat capacity? Explain.',
       r'X。吸收相同能量、質量相同時，溫度上升較小的比熱容量較大。 \quad 1', r'X. With the same energy and mass, the one with the smaller temperature rise has the larger specific heat capacity. \quad 1', '1'),
     P(2, 2, r'求 $c_X : c_Y$。假設沒有熱散失。', r'Find $c_X : c_Y$. Assume no heat loss.',
       r'$c\propto\dfrac{1}{\Delta T}$ \quad 1M\\$c_X:c_Y=12.0:8.0=3:2$ \quad 1A', r'$c\propto\dfrac{1}{\Delta T}$ \quad 1M\\$c_X:c_Y=12.0:8.0=3:2$ \quad 1A', '1M+1A')]))

k16 = 0.05
f16 = lambda t: 20 + (2.0 / k16) * (1 - math.exp(-k16 * t))
P16, m16b = 56, 0.400
c16t = P16 * 60 / (m16b * 2.0)
d16b = f16(20) - 20
c16a = P16 * 1200 / (m16b * d16b)
def fig16(L):
    lab = {'zh': '切線', 'en': 'tangent'}[L]
    return graph(20, 5, 50, 10, r'$t$ / min', r'$\theta$ / °C', [(curve(f16, 0, 20), 'thick'), ([(0, 20), (15, 50)], 'dashed')], u=0.8, minor=5,
                 labels=[(15, 50, lab, 'below right')])
Q.append(sq(3,
    r'一名學生用 56 W 的電熱器加熱沒有蓋的杯內 0.400 kg 的水，水的初溫等於室溫 20 °C。下圖顯示水溫 $\theta$ 隨時間 $t$ 的變化，虛線是曲線在 $t=0$ 時的切線。',
    r'A student heats 0.400 kg of water in a cup without a lid using a 56 W heater. The water starts at the room temperature of 20 °C. The graph shows the water temperature $\theta$ against time $t$; the dashed line is the tangent to the curve at $t=0$.',
    [P(2, 2, r'由切線的斜率求水的比熱容量。', r'Use the slope of the tangent to find the specific heat capacity of water.',
       r'斜率 $=\dfrac{50-20}{15}=2.0$ °C min$^{-1}$ \quad 1M\\$c=\dfrac{56\times60}{0.400\times2.0}=%s$ %s \quad 1A' % (g(c16t), CU),
       r'Slope $=\dfrac{50-20}{15}=2.0$ °C min$^{-1}$ \quad 1M\\$c=\dfrac{56\times60}{0.400\times2.0}=%s$ %s \quad 1A' % (g(c16t), CU), '1M+1A'),
     P(2, 2, r'由線圖讀出 $t=20$ min 時的水溫，並用首 20 分鐘的數據求水的比熱容量。', r'Read the water temperature at $t=20$ min from the graph, and use the data for the first 20 minutes to find the specific heat capacity of water.',
       r'$\theta\approx%s$ °C \quad 1A\\$c=\dfrac{56\times1200}{0.400\times%s}\approx%s$ %s \quad 1A' % (g(round(f16(20))), g(round(d16b)), sf(56 * 1200 / (0.4 * round(d16b)), 2), CU),
       r'$\theta\approx%s$ °C \quad 1A\\$c=\dfrac{56\times1200}{0.400\times%s}\approx%s$ %s \quad 1A' % (g(round(f16(20))), g(round(d16b)), sf(56 * 1200 / (0.4 * round(d16b)), 2), CU), '1A+1A'),
     P(1, 2, r'哪一個答案較可靠？解釋原因。', r'Which answer is more reliable? Explain.',
       r'(a) 的答案。$t=0$ 時水溫等於室溫，幾乎沒有熱散失。 \quad 1', r'The answer to (a). At $t=0$ the water is at room temperature, so there is almost no heat loss. \quad 1', '1')],
    fig=fig16('zh')))

c17 = 4.62e3 / (0.500 * 24.0)
Q.append(sq(2,
    r'一名學生用下圖的裝置量度銅的比熱容量。銅塊質量為 0.500 kg。加熱前焦耳計歸零，銅塊溫度為 20.5 °C；關掉電熱器後，他繼續觀察溫度計，記錄銅塊的最高溫度為 44.5 °C。焦耳計的末讀數如圖所示。',
    r'A student uses the set-up below to measure the specific heat capacity of copper. The mass of the copper block is 0.500 kg. The joulemeter is reset to zero before heating and the block is at 20.5 °C. After switching off the heater he keeps watching the thermometer and records the highest temperature of the block, 44.5 °C. The final joulemeter reading is shown in the figure.',
    [P(1, 2, r'為何要等溫度計讀數達到最高才記錄末溫？', r'Why should he wait for the thermometer reading to reach its maximum before recording the final temperature?',
       r'關掉電熱器後，電熱器仍把熱傳給銅塊，熱需時間傳到溫度計附近。 \quad 1', r'After switch-off the hot heater still gives heat to the block, and it takes time for the heat to reach the thermometer. \quad 1', '1'),
     P(1, 2, r'為何銅塊放在隔熱墊上，而不直接放在實驗桌上？', r'Why is the block placed on an insulating mat instead of directly on the bench?',
       r'減少經桌面傳導散失的熱。 \quad 1', r'To reduce heat loss by conduction to the bench. \quad 1', '1'),
     P(2, 2, r'求銅的比熱容量。', r'Find the specific heat capacity of copper.',
       r'$c=\dfrac{4620}{0.500\times(44.5-20.5)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(c17), CU),
       r'$c=\dfrac{4620}{0.500\times(44.5-20.5)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(c17), CU), '1M+1A')],
    fig_zh=fig_block('zh', '04.62 kJ', metal='Cu', level=0.5), fig_en=fig_block('en', '04.62 kJ', metal='Cu', level=0.5)))

m18 = (258.5 - 8.5) / 1000
Ep18 = m18 * 4200 * 12.0
Q.append(sq(1,
    r'一名學生用天平量度發泡膠杯的質量，再加水後量度杯和水的總質量，結果如下表。她用電熱器把水加熱，水溫上升了 12.0 °C，焦耳計顯示供給了 13.9 kJ 的能量。' + WATER,
    r'A student measures the mass of a polystyrene cup with a balance, then adds water and measures the total mass of the cup and water. The results are shown in the table. She heats the water with a heater; the temperature rises by 12.0 °C and the joulemeter shows that 13.9 kJ is supplied. ' + WATER_E,
    [P(1, 1, r'求水的質量，答案以 kg 表示。', r'Find the mass of the water in kg.',
       r'$258.5-8.5=250.0$ g $=0.2500$ kg \quad 1A', r'$258.5-8.5=250.0$ g $=0.2500$ kg \quad 1A', '1A'),
     P(2, 2, r'求水吸收的能量。', r'Find the energy absorbed by the water.',
       r'$Q=0.2500\times4200\times12.0$ \quad 1M\\$=%s$ J \quad 1A' % g(Ep18), r'$Q=0.2500\times4200\times12.0$ \quad 1M\\$=%s$ J \quad 1A' % g(Ep18), '1M+1A'),
     P(1, 1, r'有多少能量沒有被水吸收？', r'How much energy is not absorbed by the water?',
       r'$13\,900-%s=%s$ J \quad 1A' % (g(Ep18), g(13900 - Ep18)), r'$13\,900-%s=%s$ J \quad 1A' % (g(Ep18), g(13900 - Ep18)), '1A')],
    **ttable([('', ['空杯', '杯 + 水']), ('質量 / g', ['8.5', '258.5'])],
             [('', ['empty cup', 'cup + water']), ('mass / g', ['8.5', '258.5'])], hw=1.8, cw=2.4)))

m19, d19, h19 = 0.300, 20.0, 2.0
Ab19 = m19 * 4200 * d19
t19a = round(Ab19 / (40 - h19))
t19b = round(Ab19 / (100 - h19))
c19a = 40 * t19a / (m19 * d19)
c19b = 100 * t19b / (m19 * d19)
Q.append(sq(3,
    r'一名學生兩次把 0.300 kg 的水由 20.0 °C 加熱至 40.0 °C，所用的杯相同。第一次用 40 W 的電熱器，需時 %d s；第二次用 100 W 的電熱器，需時 %d s。' % (t19a, t19b),
    r'A student twice heats 0.300 kg of water from 20.0 °C to 40.0 °C in the same cup. The first time a 40 W heater is used and it takes %d s; the second time a 100 W heater is used and it takes %d s.' % (t19a, t19b),
    [P(2, 2, r'分別用兩組數據求水的比熱容量（假設沒有熱散失）。', r'Find the specific heat capacity of water from each set of data (assuming no heat loss).',
       r'40 W：$c=\dfrac{40\times%d}{0.300\times20.0}=%s$ %s \quad 1A\\100 W：$c=\dfrac{100\times%d}{0.300\times20.0}=%s$ %s \quad 1A' % (t19a, sf(c19a), CU, t19b, sf(c19b), CU),
       r'40 W: $c=\dfrac{40\times%d}{0.300\times20.0}=%s$ %s \quad 1A\\100 W: $c=\dfrac{100\times%d}{0.300\times20.0}=%s$ %s \quad 1A' % (t19a, sf(c19a), CU, t19b, sf(c19b), CU), '1A+1A'),
     P(2, 3, r'哪一次的結果較接近 4200 %s？解釋原因。' % CU, r'Which result is closer to 4200 %s? Explain.' % CU,
       r'用 100 W 的一次。 \quad 1\\加熱時間較短，散失的熱較少，佔供給能量的比例亦較小。 \quad 1',
       r'The one with the 100 W heater. \quad 1\\The heating time is shorter, so less heat is lost and it is a smaller fraction of the energy supplied. \quad 1', '1+1'),
     P(2, 2, r'用水的比熱容量 4200 %s，求第一次實驗中散熱的平均速率。' % CU, r'Using 4200 %s for water, find the average rate of heat loss in the first experiment.' % CU,
       r'散失 $=40\times%d-%s=%s$ J \quad 1M\\速率 $=\dfrac{%s}{%d}\approx%s$ W \quad 1A' % (t19a, g(Ab19), g(40 * t19a - Ab19), g(40 * t19a - Ab19), t19a, sf((40 * t19a - Ab19) / t19a, 2)),
       r'Lost $=40\times%d-%s=%s$ J \quad 1M\\Rate $=\dfrac{%s}{%d}\approx%s$ W \quad 1A' % (t19a, g(Ab19), g(40 * t19a - Ab19), g(40 * t19a - Ab19), t19a, sf((40 * t19a - Ab19) / t19a, 2)), '1M+1A')]))

c20 = 40 * 600 / (1.00 * 50.5)
pe20 = (c20 - 450) / 450 * 100
Q.append(sq(2,
    r'一名學生把一個 40 W 的電熱器插入一塊 1.00 kg 的鐵塊中，開啟 10.0 分鐘，鐵塊的溫度由 19.5 °C 升至 70.0 °C。鐵的比熱容量的公認值為 450 %s。' % CU,
    r'A student inserts a 40 W heater into a 1.00 kg iron block and switches it on for 10.0 minutes. The temperature of the block rises from 19.5 °C to 70.0 °C. The accepted value for iron is 450 %s.' % CU,
    [P(2, 2, r'假設沒有熱散失，求鐵的比熱容量。', r'Assuming no heat loss, find the specific heat capacity of iron.',
       r'$c=\dfrac{40\times600}{1.00\times(70.0-19.5)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(c20), CU),
       r'$c=\dfrac{40\times600}{1.00\times(70.0-19.5)}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(c20), CU), '1M+1A'),
     P(1, 1, r'求百分誤差。', r'Find the percentage error.',
       r'$\dfrac{%s-450}{450}\times100\%%\approx%s\%%$ \quad 1A' % (sf(c20), sf(pe20, 2)), r'$\dfrac{%s-450}{450}\times100\%%\approx%s\%%$ \quad 1A' % (sf(c20), sf(pe20, 2)), '1A'),
     P(2, 3, r'這次實驗的溫度上升很大。解釋為何這樣會令誤差較大，並建議如何改善。', r'The temperature rise in this experiment is large. Explain why this makes the error larger and suggest an improvement.',
       r'鐵塊溫度遠高於室溫，散熱很快，熱散失多。 \quad 1\\縮短加熱時間，令溫度只上升約 10–15 °C（或先把鐵塊冷卻至室溫以下）。 \quad 1',
       r'The block becomes much hotter than the room and loses heat quickly, so heat loss is large. \quad 1\\Heat for a shorter time so the rise is only about 10–15 °C (or first cool the block below room temperature). \quad 1', '1+1')]))

# ---- exp：S ----
Q.append(s(1, 2, 2,
    r'一名學生用電熱器加熱一塊金屬塊。焦耳計的讀數由 2.75 kJ 增至 15.35 kJ。求供給金屬塊的能量，答案以 J 表示。',
    r'A student heats a metal block with a heater. The joulemeter reading increases from 2.75 kJ to 15.35 kJ. Find the energy supplied to the block, in J.',
    r'$E=15.35-2.75=12.60$ kJ \quad 1M\\$=%s$ J \quad 1A' % g(12600), r'$E=15.35-2.75=12.60$ kJ \quad 1M\\$=%s$ J \quad 1A' % g(12600)))

cS2 = 10.8e3 / (2.00 * 12.0)
Q.append(s(1, 2, 3,
    r'一塊 2.00 kg 的金屬塊（已包隔熱物料）吸收了焦耳計所示的 10.8 kJ 能量後，溫度上升 12.0 °C。假設沒有熱散失，求該金屬的比熱容量。',
    r'A lagged 2.00 kg metal block absorbs 10.8 kJ of energy as shown by a joulemeter, and its temperature rises by 12.0 °C. Assuming no heat loss, find the specific heat capacity of the metal.',
    r'$c=\dfrac{10\,800}{2.00\times12.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(cS2), CU), r'$c=\dfrac{10\,800}{2.00\times12.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (g(cS2), CU)))

dS3 = 5.88e3 / (0.350 * 4200)
Q.append(s(1, 2, 3,
    r'一名學生用電熱器把 5.88 kJ 的能量供給杯中 0.350 kg、21.0 °C 的水。假設沒有熱散失，水的末溫應是多少？' + WATER,
    r'A student supplies 5.88 kJ of energy to 0.350 kg of water at 21.0 °C in a cup with a heater. Assuming no heat loss, what should the final temperature of the water be? ' + WATER_E,
    r'$\Delta T=\dfrac{5880}{0.350\times4200}=%s$ °C \quad 1M\\末溫 $=21.0+%s=%s$ °C \quad 1A' % (sf(dS3), sf(dS3), sf(21 + dS3)),
    r'$\Delta T=\dfrac{5880}{0.350\times4200}=%s$ °C \quad 1M\\Final temperature $=21.0+%s=%s$ °C \quad 1A' % (sf(dS3), sf(dS3), sf(21 + dS3))))

peS4 = (2290 - 2100) / 2100 * 100
Q.append(s(2, 2, 3,
    r'一名學生量得煤油的比熱容量為 2290 %s，公認值為 2100 %s。求百分誤差，並指出結果偏大最可能的原因。' % (CU, CU),
    r'A student obtains 2290 %s for the specific heat capacity of kerosene; the accepted value is 2100 %s. Find the percentage error and state the most likely reason why the result is too large.' % (CU, CU),
    r'$\dfrac{2290-2100}{2100}\times100\%%=%s\%%$ \quad 1A\\有熱散失到周圍（量得的溫度上升偏小）。 \quad 1' % sf(peS4, 2),
    r'$\dfrac{2290-2100}{2100}\times100\%%=%s\%%$ \quad 1A\\Heat is lost to the surroundings (the measured temperature rise is too small). \quad 1' % sf(peS4, 2)))

abS5 = 0.600 * 4200 * 9.5
Q.append(s(2, 2, 3,
    r'一個 120 W 的電熱器加熱 0.600 kg 的水 3.5 分鐘，水溫上升 9.5 °C。求散失到周圍的能量。' + WATER,
    r'A 120 W heater heats 0.600 kg of water for 3.5 minutes and the water temperature rises by 9.5 °C. Find the energy lost to the surroundings. ' + WATER_E,
    r'供給 $=120\times210=%s$ J；水吸收 $=0.600\times4200\times9.5=%s$ J \quad 1M\\散失 $=%s$ J \quad 1A' % (g(25200), g(abS5), g(25200 - abS5)),
    r'Supplied $=120\times210=%s$ J; absorbed $=0.600\times4200\times9.5=%s$ J \quad 1M\\Lost $=%s$ J \quad 1A' % (g(25200), g(abS5), g(25200 - abS5))))

cS6 = 75 * (4 * 60 + 15) / (0.450 * 23.0)
Q.append(s(2, 2, 3,
    r'一個 75 W 的電熱器加熱 0.450 kg 的某液體 4 分 15 秒，液體溫度上升 23.0 °C。假設沒有熱散失，求液體的比熱容量。',
    r'A 75 W heater heats 0.450 kg of a liquid for 4 min 15 s and its temperature rises by 23.0 °C. Assuming no heat loss, find the specific heat capacity of the liquid.',
    r'$t=255$ s，$c=\dfrac{75\times255}{0.450\times23.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(cS6), CU),
    r'$t=255$ s, $c=\dfrac{75\times255}{0.450\times23.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(cS6), CU)))

Q.append(s(2, 2, 3,
    r'室溫為 23 °C。一名學生打算先把水冷卻至 15 °C 再加熱，以減少熱散失對結果的影響。她應加熱至甚麼溫度？解釋你的答案。',
    r'The room temperature is 23 °C. A student plans to cool some water to 15 °C before heating it, to reduce the effect of heat loss. To what temperature should she heat it? Explain.',
    r'31 °C \quad 1\\初溫比室溫低 8 °C，末溫比室溫高 8 °C，從周圍吸收的熱與散失的熱大致抵消。 \quad 1',
    r'31 °C \quad 1\\It starts 8 °C below and ends 8 °C above room temperature, so heat gained from and lost to the surroundings roughly cancel. \quad 1'))

cS8 = (12.6e3 - 150 * 10.0) / (0.300 * 10.0)
Q.append(s(2, 2, 3,
    r'一名學生把 0.300 kg 的某液體盛於熱容量為 150 J °C$^{-1}$ 的杯中加熱，焦耳計顯示供給了 12.6 kJ，液體和杯的溫度都上升 10.0 °C。假設沒有熱散失到周圍，求液體的比熱容量。',
    r'A student heats 0.300 kg of a liquid in a cup of heat capacity 150 J °C$^{-1}$. The joulemeter shows that 12.6 kJ is supplied, and the liquid and cup both rise by 10.0 °C. Assuming no heat is lost to the surroundings, find the specific heat capacity of the liquid.',
    r'$12\,600=0.300\,c\,(10.0)+150(10.0)$ \quad 1M\\$c=%s$ %s \quad 1A' % (g(cS8), CU),
    r'$12\,600=0.300\,c\,(10.0)+150(10.0)$ \quad 1M\\$c=%s$ %s \quad 1A' % (g(cS8), CU)))

hS9 = (30 * 500 - 50 * 290) / (500 - 290)
Q.append(s(3, 3, 4,
    r'一名學生兩次把同一杯液體由 28 °C 加熱至 38 °C（室溫 23 °C）：用 30 W 的電熱器需時 500 s；用 50 W 的電熱器需時 290 s。假設兩次散熱的平均速率相同，求這速率及液體吸收的能量。',
    r'A student twice heats the same cup of liquid from 28 °C to 38 °C (room temperature 23 °C): with a 30 W heater it takes 500 s; with a 50 W heater it takes 290 s. Assuming the same average rate of heat loss in both, find this rate and the energy absorbed by the liquid.',
    r'$30(500)-500h=50(290)-290h$ \quad 1M\\$h=\dfrac{15\,000-14\,500}{210}=%s$ W \quad 1A\\吸收的能量 $=15\,000-%s\times500=%s$ J \quad 1A' % (sf(hS9), sf(hS9), sf(15000 - hS9 * 500)),
    r'$30(500)-500h=50(290)-290h$ \quad 1M\\$h=\dfrac{15\,000-14\,500}{210}=%s$ W \quad 1A\\Energy absorbed $=15\,000-%s\times500=%s$ J \quad 1A' % (sf(hS9), sf(hS9), sf(15000 - hS9 * 500))))

cS10 = 8.82e3 / (0.180 * 11.5)
Q.append(s(1, 2, 3,
    r'空發泡膠杯的質量為 6.0 g，盛有某液體後總質量為 186.0 g。液體吸收了 8.82 kJ 的能量後溫度上升 11.5 °C。求液體的比熱容量。',
    r'An empty polystyrene cup has a mass of 6.0 g; with a liquid in it the total mass is 186.0 g. The liquid absorbs 8.82 kJ of energy and its temperature rises by 11.5 °C. Find the specific heat capacity of the liquid.',
    r'$m=186.0-6.0=180.0$ g $=0.180$ kg \quad 1M\\$c=\dfrac{8820}{0.180\times11.5}=%s$ %s \quad 1A' % (sf(cS10), CU),
    r'$m=186.0-6.0=180.0$ g $=0.180$ kg \quad 1M\\$c=\dfrac{8820}{0.180\times11.5}=%s$ %s \quad 1A' % (sf(cS10), CU)))

CS11 = 6.30e3 / 14.0
Q.append(s(1, 3, 3,
    r'一塊 0.750 kg 的石塊（已包隔熱物料）吸收了 6.30 kJ 的能量，溫度上升 14.0 °C。求 (a) 石塊的熱容量；(b) 石的比熱容量。假設沒有熱散失。',
    r'A lagged 0.750 kg stone block absorbs 6.30 kJ of energy and its temperature rises by 14.0 °C. Find (a) the heat capacity of the block; (b) the specific heat capacity of the stone. Assume no heat loss.',
    r'(a) $C=\dfrac{6300}{14.0}$ \quad 1M\\$=%s$ J °C$^{-1}$ \quad 1A\\(b) $c=\dfrac{%s}{0.750}=%s$ %s \quad 1A' % (g(CS11), g(CS11), g(CS11 / 0.75), CU),
    r'(a) $C=\dfrac{6300}{14.0}$ \quad 1M\\$=%s$ J °C$^{-1}$ \quad 1A\\(b) $c=\dfrac{%s}{0.750}=%s$ %s \quad 1A' % (g(CS11), g(CS11), g(CS11 / 0.75), CU)))

frS12 = (1 - 4200 / 4500) * 100
Q.append(s(3, 2, 3,
    r'一名學生量得水的比熱容量為 4500 %s（公認值 4200 %s）。假設誤差全因熱散失引起，求供給的能量中有多少百分比散失到周圍。' % (CU, CU),
    r'A student obtains 4500 %s for the specific heat capacity of water (accepted value 4200 %s). Assuming the error is due only to heat loss, find the percentage of the energy supplied that is lost to the surroundings.' % (CU, CU),
    r'水吸收的能量 $=4200\,m\Delta T$，供給 $=4500\,m\Delta T$ \quad 1M\\散失 $=\dfrac{4500-4200}{4500}\times100\%%=%s\%%$ \quad 1A' % sf(frS12),
    r'Energy absorbed $=4200\,m\Delta T$, supplied $=4500\,m\Delta T$ \quad 1M\\Lost $=\dfrac{4500-4200}{4500}\times100\%%=%s\%%$ \quad 1A' % sf(frS12)))

PS13 = 0.250 * 4200 * 3.0 / 60
Q.append(s(2, 2, 3,
    r'一名學生加熱杯中 0.250 kg 的水，水的初溫等於室溫。$\theta$–$t$ 曲線在 $t=0$ 時切線的斜率為 3.0 °C min$^{-1}$。估算電熱器的功率。' + WATER,
    r'A student heats 0.250 kg of water in a cup, starting at room temperature. The slope of the tangent to the $\theta$–$t$ curve at $t=0$ is 3.0 °C min$^{-1}$. Estimate the power of the heater. ' + WATER_E,
    r'$P=mc\dfrac{\Delta T}{t}=0.250\times4200\times\dfrac{3.0}{60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(PS13, 2),
    r'$P=mc\dfrac{\Delta T}{t}=0.250\times4200\times\dfrac{3.0}{60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(PS13, 2)))


# =====================================================================
# 課題 heater：電熱器加熱  (MC 17, SQ 10, S 7)
# =====================================================================
T = 'heater'

E_1 = 800 * 45 * 60
Q.append(mc(1,
    r'一部 800 W 的慢煮機（舒肥機）開啟了 45 分鐘。它消耗了多少電能？',
    r'An 800 W sous-vide cooker is switched on for 45 minutes. How much electrical energy does it use?',
    '$%s$ J' % sci(E_1), ['$%s$ J' % sci(800 * 45), '$%s$ J' % sci(E_1 * 60), '$%s$ J' % sci(0.8 * 2700)],
    r'$E=Pt=800\times(45\times60)=%s$ J。@1：時間沒有換成秒；@2：多乘了一次 60；@3：功率用 0.8（kW）而時間用秒。' % sci(E_1),
    r'$E=Pt=800\times(45\times60)=%s$ J. @1: time not converted to seconds; @2: multiplied by 60 once too often; @3: power in kW (0.8) with time in seconds.' % sci(E_1)))

t_2 = 0.200 * 3900 * 32 / 300
Q.append(mc(1,
    r'一個 300 W 的暖奶器把 200 g 的奶由 5 °C 加熱至 37 °C。奶的比熱容量為 3900 %s。假設沒有熱散失，所需時間是多少？' % CU,
    r'A 300 W bottle warmer heats 200 g of milk from 5 °C to 37 °C. The specific heat capacity of milk is 3900 %s. Assuming no heat loss, how long does it take?' % CU,
    '%s s' % sf(t_2), ['%s s' % sf(0.2 * 3900 * 37 / 300), '%s s' % sf(0.2 * 4200 * 32 / 300), '$%s$ s' % sci(200 * 3900 * 32 / 300)],
    r'$t=\dfrac{mc\Delta T}{P}=\dfrac{0.200\times3900\times(37-5)}{300}=%s$ s。@1：用末溫 37 °C 作溫度變化；@2：誤用水的比熱容量；@3：質量用 200（g）沒有換成 kg。' % sf(t_2),
    r'$t=\dfrac{mc\Delta T}{P}=\dfrac{0.200\times3900\times(37-5)}{300}=%s$ s. @1: the final temperature 37 °C is used as the change; @2: the specific heat capacity of water is used by mistake; @3: mass 200 (g) not converted to kg.' % sf(t_2)))

ab_3, in_3 = 5.04e5, 700 * 15 * 60
ef_3 = ab_3 / in_3 * 100
Q.append(mc(1,
    r'一個 700 W 的電飯煲煮飯 15 分鐘，米和水共吸收了 $5.04\times10^{5}$ J 的能量。電飯煲的效率是多少？',
    r'A 700 W rice cooker cooks rice for 15 minutes. The rice and water absorb $5.04\times10^{5}$ J of energy in total. What is the efficiency of the rice cooker?',
    r'%s\%%' % g(ef_3), [r'%s\%%' % g(in_3 / ab_3 * 100), r'%s\%%' % g(100 - ef_3), r'%s\%%' % sf(ab_3 / (700 * 15) / 100, 2)],
    r'輸入能量 $=700\times900=%s$ J，效率 $=\dfrac{5.04\times10^{5}}{%s}\times100\%%=%s\%%$。@1：分子分母倒轉；@2 是散失能量的百分比；@3：時間沒有換成秒（得出不合理的數值）。' % (sci(in_3), sci(in_3), g(ef_3)),
    r'Input energy $=700\times900=%s$ J, efficiency $=\dfrac{5.04\times10^{5}}{%s}\times100\%%=%s\%%$. @1: fraction inverted; @2 is the percentage wasted; @3: time not converted to seconds (an impossible value).' % (sci(in_3), sci(in_3), g(ef_3))))

Q.append(mcs(1,
    r'一個功率為 $P$ 的電熱器把質量為 $m$ 的水加熱，溫度上升 $\Delta T$，需時 $t$。假設沒有熱散失。下列哪些敍述正確？\\(1) 若 $P$ 加倍，其他不變，$t$ 減半。\\(2) 若 $m$ 加倍，其他不變，$t$ 加倍。\\(3) 若 $\Delta T$ 加倍，其他不變，$t$ 減半。',
    r'A heater of power $P$ heats water of mass $m$, raising its temperature by $\Delta T$ in time $t$. Assume no heat loss. Which of the following statements is/are correct?\\(1) If $P$ is doubled with others unchanged, $t$ is halved.\\(2) If $m$ is doubled with others unchanged, $t$ is doubled.\\(3) If $\Delta T$ is doubled with others unchanged, $t$ is halved.',
    '12', ['1', '2', '123'],
    r'$t=\dfrac{mc\Delta T}{P}$：$t\propto\dfrac{1}{P}$（(1) 正確），$t\propto m$（(2) 正確），$t\propto\Delta T$，$\Delta T$ 加倍時 $t$ 加倍（(3) 錯誤）。',
    r'$t=\dfrac{mc\Delta T}{P}$: $t\propto\dfrac{1}{P}$ ((1) correct), $t\propto m$ ((2) correct), $t\propto\Delta T$, so doubling $\Delta T$ doubles $t$ ((3) wrong).'))

Q.append(mc(1,
    r'一個熱水缸用一個 1.5 kW 的電熱器把水加熱至某溫度，需時 24 分鐘。若在缸內再加裝一個相同的電熱器，兩個同時開啟，把同樣的水由相同初溫加熱至相同溫度，需時多久？假設沒有熱散失。',
    r'A hot-water tank uses a 1.5 kW heater to heat its water to a certain temperature in 24 minutes. If an identical heater is added and both are switched on, how long does it take to heat the same water from the same initial temperature to the same temperature? Assume no heat loss.',
    '12 min', ['48 min', '24 min', '6 min'],
    r'總功率加倍，所需能量 $mc\Delta T$ 不變，$t\propto\dfrac{1}{P}$，時間減半為 12 min。@1：誤以為時間加倍；@2：忽略了功率改變；@3：誤以為 $t\propto\dfrac{1}{P^2}$。',
    r'The total power is doubled while the energy needed $mc\Delta T$ is unchanged; $t\propto\dfrac{1}{P}$, so the time is halved to 12 min. @1 doubles the time; @2 ignores the change in power; @3 wrongly takes $t\propto\dfrac{1}{P^2}$.'))

Q.append(mc(2,
    r'一個魚缸內的電熱器功率為 100 W，由恆溫器控制，使水溫保持在 26 °C 左右。在一段長時間內，電熱器平均只有 25%% 的時間開啟。水散失熱量到周圍的平均速率是多少？',
    r'The heater in a fish tank has a power of 100 W and is controlled by a thermostat to keep the water at about 26 °C. Over a long period, the heater is on for only 25%% of the time on average. What is the average rate at which the water loses heat to the surroundings?',
    '25 W', ['100 W', '75 W', '400 W'],
    r'長時間內水溫大致不變，水吸收的能量 = 散失的能量。平均供給功率 $=0.25\times100=25$ W，故平均散熱速率為 25 W。@1：以為電熱器一直開啟；@2：用了關掉的時間比例；@3：把 100 除以 0.25。',
    r'Over a long time the water temperature stays about constant, so energy supplied = energy lost. Average power supplied $=0.25\times100=25$ W, so the average rate of heat loss is 25 W. @1 assumes the heater is always on; @2 uses the fraction of time it is off; @3 divides 100 by 0.25.'))

ab_7 = 50 * 4200 * 30
in_7 = ab_7 / 0.90
chk(in_7, 7.0e6)
Q.append(mc(2,
    r'一部效率為 90%% 的儲水式熱水爐把 50 kg 的水由 18 °C 加熱至 48 °C。熱水爐這次加熱消耗了多少電能？' + WATER,
    r'A storage water heater of efficiency 90%% heats 50 kg of water from 18 °C to 48 °C. How much electrical energy does the heater use for this heating? ' + WATER_E,
    '$%s$ J' % sci(in_7), ['$%s$ J' % sci(ab_7), '$%s$ J' % sci(ab_7 * 0.9), '$%s$ J' % sci(50 * 4200 * 48 / 0.90)],
    r'水吸收 $=50\times4200\times(48-18)=%s$ J，效率 $=\dfrac{\text{水吸收的能量}}{\text{消耗的電能}}$，消耗的電能 $=\dfrac{%s}{0.90}=%s$ J。@1 沒有計效率；@2 把效率乘上去而不是除；@3 用末溫 48 °C 作溫度變化。' % (sci(ab_7), sci(ab_7), sci(in_7)),
    r'Energy absorbed by the water $=50\times4200\times(48-18)=%s$ J. Efficiency $=\dfrac{\text{energy absorbed}}{\text{electrical energy used}}$, so the electrical energy used $=\dfrac{%s}{0.90}=%s$ J. @1 ignores the efficiency; @2 multiplies by the efficiency instead of dividing; @3 uses the final temperature 48 °C as the change.' % (sci(ab_7), sci(ab_7), sci(in_7))))

t_8 = (0.80 * 4200 + 450) * 75 / 1500
Q.append(mc(2,
    r'一個 1.5 kW 的電熱水煲盛有 0.80 kg、25 °C 的水。水煲本身的熱容量為 450 J °C$^{-1}$，初溫亦是 25 °C。假設沒有熱散失到周圍，把水加熱至 100 °C 需時多久？' + WATER,
    r'A 1.5 kW electric water boiler contains 0.80 kg of water at 25 °C. The boiler itself has a heat capacity of 450 J °C$^{-1}$ and is also at 25 °C. Assuming no heat is lost to the surroundings, how long does it take to heat the water to 100 °C? ' + WATER_E,
    '%s s' % sf(t_8), ['%s s' % sf(0.80 * 4200 * 75 / 1500), '%s s' % sf((0.80 * 4200 + 450) * 100 / 1500), '%s s' % sf((0.80 * 4200 - 450) * 75 / 1500)],
    r'$t=\dfrac{(mc+C)\Delta T}{P}=\dfrac{(0.80\times4200+450)\times75}{1500}=%s$ s。@1：漏了水煲本身；@2：用 100 °C 作溫度變化；@3：把水煲的熱容量減去。' % sf(t_8),
    r'$t=\dfrac{(mc+C)\Delta T}{P}=\dfrac{(0.80\times4200+450)\times75}{1500}=%s$ s. @1 leaves out the boiler itself; @2 uses 100 °C as the change; @3 subtracts the heat capacity of the boiler.' % sf(t_8)))
chk(t_8, 190.5)

d_9 = 0.85 * 1500 * 240 / (2.5 * 4000)
Q.append(mc(2,
    r'一個 1500 W、效率為 85%% 的電火鍋加熱 2.5 kg、25 °C 的湯 4.0 分鐘。湯的比熱容量為 4000 %s。湯的末溫是多少？' % CU,
    r'A 1500 W electric hotpot of efficiency 85%% heats 2.5 kg of soup at 25 °C for 4.0 minutes. The specific heat capacity of the soup is 4000 %s. What is the final temperature of the soup?' % CU,
    '%s °C' % sf(25 + d_9), ['%s °C' % sf(25 + 1500 * 240 / 1e4), '%s °C' % sf(d_9), '%s °C' % sf(25 + d_9 * 0.85)],
    r'$\Delta T=\dfrac{0.85\times1500\times240}{2.5\times4000}=%s$ °C，末溫 $=25+%s=%s$ °C。@1：沒有計效率；@2：只是溫度上升，忘了加初溫；@3：把效率用了兩次。' % (sf(d_9), sf(d_9), sf(25 + d_9)),
    r'$\Delta T=\dfrac{0.85\times1500\times240}{2.5\times4000}=%s$ °C, final temperature $=25+%s=%s$ °C. @1 ignores the efficiency; @2 is only the rise, without adding the initial temperature; @3 applies the efficiency twice.' % (sf(d_9), sf(d_9), sf(25 + d_9))))

P_10 = 0.030 * 1000 * 35
Q.append(mc(2,
    r'風筒每秒吸入 0.030 kg、25 °C 的空氣，把它加熱至 60 °C 後吹出。空氣的比熱容量為 1000 %s。風筒內的電熱線每秒至少要供給多少能量給空氣？' % CU,
    r'A hair dryer takes in 0.030 kg of air at 25 °C every second and blows it out at 60 °C. The specific heat capacity of air is 1000 %s. At least how much energy per second must the heating wire supply to the air?' % CU,
    '%s W' % g(P_10), ['%s W' % g(0.030 * 1000 * 60), '$%s$ W' % sci(P_10 * 60), '%s W' % g(P_10 / 1000)],
    r'每秒吸收能量 $=mc\Delta T=0.030\times1000\times(60-25)=%s$ J，即功率 %s W。@1：用 60 °C 作溫度變化；@2：誤乘 60（把每秒當作每分鐘）；@3：誤除以 1000。' % (g(P_10), g(P_10)),
    r'Energy absorbed per second $=mc\Delta T=0.030\times1000\times(60-25)=%s$ J, i.e. a power of %s W. @1 uses 60 °C as the change; @2 multiplies by 60 (per second taken as per minute); @3 divides by 1000 by mistake.' % (g(P_10), g(P_10))))

dT_11 = 0.90 * 8000 / (4200 * 4.0 / 60)
Q.append(mc(3,
    r'一部 8.0 kW 的即熱式電熱水爐效率為 90%%，入水溫度為 12 °C。若水流速率為每分鐘 4.0 kg，出水溫度約是多少？' + WATER,
    r'An 8.0 kW instantaneous water heater has an efficiency of 90%%. The inlet water is at 12 °C. If water flows through it at 4.0 kg per minute, what is the approximate outlet temperature? ' + WATER_E,
    '%s °C' % sf(12 + dT_11), ['%s °C' % sf(12 + 8000 / (4200 * 4.0 / 60)), '%s °C' % sf(dT_11), '%s °C' % sf(12 + 0.90 * 8000 / (4200 * 4.0))],
    r'每秒給水的能量 $=0.90\times8000=7200$ W，每秒流量 $=\dfrac{4.0}{60}$ kg s$^{-1}$，$\Delta T=\dfrac{7200}{4200\times\frac{4.0}{60}}=%s$ °C，出水溫度 $=12+%s=%s$ °C。@1 沒有計效率；@2 只是溫度上升，忘了加入水溫度；@3 把每分鐘 4.0 kg 當作每秒 4.0 kg。' % (sf(dT_11), sf(dT_11), sf(12 + dT_11)),
    r'Energy given to the water per second $=0.90\times8000=7200$ W, flow rate $=\dfrac{4.0}{60}$ kg s$^{-1}$, $\Delta T=\dfrac{7200}{4200\times\frac{4.0}{60}}=%s$ °C, outlet temperature $=12+%s=%s$ °C. @1 ignores the efficiency; @2 is only the rise, without adding the inlet temperature; @3 takes 4.0 kg per minute as 4.0 kg per second.' % (sf(dT_11), sf(dT_11), sf(12 + dT_11))))
chk(dT_11, 7200 * 60 / 16800)

Ab_12 = 2.0 * 4200 * 40
t_12 = Ab_12 / (1200 - 150)
Q.append(mc(3,
    r'一個 1200 W 的電熱器把 2.0 kg 的水由 20 °C 加熱至 60 °C。加熱期間水以平均 150 W 的速率散失熱量。所需時間是多少？' + WATER,
    r'A 1200 W heater heats 2.0 kg of water from 20 °C to 60 °C. During heating the water loses heat at an average rate of 150 W. How long does it take? ' + WATER_E,
    '%s s' % g(t_12), ['%s s' % g(Ab_12 / 1200), '%s s' % sf(Ab_12 / 1350), '%s s' % g(Ab_12 / 150)],
    r'水吸收能量的淨速率 $=1200-150=1050$ W，$t=\dfrac{2.0\times4200\times40}{1050}=%s$ s。@1 忽略了熱散失；@2 把散熱速率加到功率上；@3 只用散熱速率計算。' % g(t_12),
    r'Net rate of energy gain $=1200-150=1050$ W, $t=\dfrac{2.0\times4200\times40}{1050}=%s$ s. @1 ignores heat loss; @2 adds the loss rate to the power; @3 uses only the loss rate.' % g(t_12)))

Q.append(mc(1,
    r'一個 1.5 kW 的電暖爐開啟了 2.0 小時，消耗了多少電能？',
    r'A 1.5 kW electric radiator is switched on for 2.0 hours. How much electrical energy does it use?',
    '$%s$ J' % sci(1500 * 7200), ['$%s$ J' % sci(1500 * 2.0), '$%s$ J' % sci(1500 * 120), '$%s$ J' % sci(1.5 * 7200)],
    r'$E=Pt=1500\times(2.0\times3600)=%s$ J。@1：時間用 2.0（小時）沒有換成秒；@2：時間只換成分鐘；@3：功率用 1.5（kW）。' % sci(1500 * 7200),
    r'$E=Pt=1500\times(2.0\times3600)=%s$ J. @1: time 2.0 (hours) not converted to seconds; @2 converts the time to minutes only; @3 uses 1.5 (kW) for the power.' % sci(1500 * 7200)))

t_14 = 6.0 * 2000 / 4200
Q.append(mc(2,
    r'一個電熱器把一杯水加熱 20 °C 需時 6.0 分鐘。用同一個電熱器把同質量的食油（比熱容量 = 2000 %s）加熱 20 °C，需時多少？假設沒有熱散失。（水的比熱容量 = 4200 %s）' % (CU, CU),
    r'A heater takes 6.0 minutes to raise the temperature of a cup of water by 20 °C. How long does the same heater take to raise the temperature of the same mass of cooking oil (specific heat capacity $=2000$ %s) by 20 °C? Assume no heat loss. (Specific heat capacity of water $=4200$ %s)' % (CU, CU),
    '%s min' % sf(t_14), ['%s min' % sf(6.0 * 4200 / 2000), '6.0 min', '3.0 min'],
    r'$t\propto c$（$P$、$m$、$\Delta T$ 相同）：$t=6.0\times\dfrac{2000}{4200}=%s$ min。@1：比例倒轉；@2：忽略了比熱容量不同；@3：誤以為油的比熱容量剛好是水的一半。' % sf(t_14),
    r'$t\propto c$ (same $P$, $m$ and $\Delta T$): $t=6.0\times\dfrac{2000}{4200}=%s$ min. @1 inverts the ratio; @2 ignores the different specific heat capacities; @3 assumes the oil\'s value is exactly half that of water.' % sf(t_14)))

Q.append(mcs(2,
    r'用電水壺燒水時有熱散失到周圍。下列哪些敍述正確？\\(1) 電水壺的效率少於 100%%。\\(2) 水溫愈高，水散失熱量的速率愈大。\\(3) 用功率較大的電水壺把同樣的水燒開，散失到周圍的能量較多。',
    r'When water is boiled in an electric kettle, heat is lost to the surroundings. Which of the following statements is/are correct?\\(1) The efficiency of the kettle is less than 100%%.\\(2) The hotter the water, the greater the rate of heat loss.\\(3) Using a kettle of higher power to boil the same water loses more energy to the surroundings.',
    '12', ['1', '2', '123'],
    r'(1) 正確：部分能量散失。(2) 正確：與周圍的溫度差愈大，散熱愈快。(3) 錯誤：功率較大，所需時間較短，散失的能量較少。',
    r'(1) Correct: part of the energy is lost. (2) Correct: the larger the temperature difference from the surroundings, the faster the heat loss. (3) Wrong: a higher power needs a shorter time, so less energy is lost.'))

Q.append(mc(1,
    r'一個慢煮鍋有「高」（250 W）和「低」（150 W）兩檔。用「高」檔把一鍋湯加熱至某溫度需時 3.0 小時。改用「低」檔把同一鍋湯由相同初溫加熱至相同溫度，需時多久？假設沒有熱散失。',
    r'A slow cooker has a "high" (250 W) setting and a "low" (150 W) setting. On "high" it takes 3.0 hours to heat a pot of soup to a certain temperature. How long does it take on "low" to heat the same soup from the same initial temperature to the same temperature? Assume no heat loss.',
    '5.0 h', ['1.8 h', '3.0 h', '4.0 h'],
    r'所需能量相同，$t\propto\dfrac{1}{P}$：$t=3.0\times\dfrac{250}{150}=5.0$ h。@1：比例倒轉；@2：忽略了功率改變；@3：誤以為時間增加 1 h（相差 100 W）。',
    r'The energy needed is the same and $t\propto\dfrac{1}{P}$: $t=3.0\times\dfrac{250}{150}=5.0$ h. @1 inverts the ratio; @2 ignores the change in power; @3 wrongly adds 1 h for the 100 W difference.'))

P_17 = 120 * 4200 * 25 / (1800 * 0.8)
Q.append(mc(2,
    r'要在 30 分鐘內把浴缸內 120 kg 的水由 15 °C 加熱至 40 °C，熱水爐的效率為 80%%。熱水爐的功率最少要多大？' + WATER,
    r'A water heater of efficiency 80%% is to heat 120 kg of bath water from 15 °C to 40 °C in 30 minutes. What is the minimum power of the heater? ' + WATER_E,
    '%s kW' % sf(P_17 / 1000), ['%s kW' % sf(P_17 * 0.8 / 1000), '%s kW' % sf(P_17 * 0.64 / 1000), '%s kW' % sf(P_17 * 60 / 1000)],
    r'$0.80\,P\,(1800)=120\times4200\times25$，$P=%s$ W $=%s$ kW。@1 沒有計效率；@2 把效率乘上去而不是除；@3 時間用 30（分鐘）沒有換成秒。' % (g(P_17), sf(P_17 / 1000)),
    r'$0.80\,P\,(1800)=120\times4200\times25$, so $P=%s$ W $=%s$ kW. @1 ignores the efficiency; @2 multiplies by the efficiency instead of dividing; @3 uses 30 (minutes) without converting to seconds.' % (g(P_17), sf(P_17 / 1000))))

# ---- heater：SQ ----
Ab1 = 1.7 * 4200 * 78
tmin1 = Ab1 / 1800
ef1 = Ab1 / (1800 * 360) * 100
Q.append(sq(1,
    r'下表是一個電水壺的資料。一名學生把電水壺注滿 22 °C 的水，然後把水燒至 100 °C。（1 L 水的質量 = 1 kg）' + WATER,
    r'The table shows some data of an electric kettle. A student fills the kettle with water at 22 °C and then heats it to 100 °C. (Mass of 1 L of water $=1$ kg) ' + WATER_E,
    [P(2, 2, r'求水吸收的能量。', r'Find the energy absorbed by the water.',
       r'$Q=1.7\times4200\times(100-22)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ab1), r'$Q=1.7\times4200\times(100-22)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ab1), '1M+1A'),
     P(2, 2, r'假設沒有熱散失，求所需的時間。', r'Assuming no heat loss, find the time needed.',
       r'$t=\dfrac{%s}{1800}$ \quad 1M\\$=%s$ s \quad 1A' % (sci(Ab1), sf(tmin1)), r'$t=\dfrac{%s}{1800}$ \quad 1M\\$=%s$ s \quad 1A' % (sci(Ab1), sf(tmin1)), '1M+1A'),
     P(2, 2, r'實際上需時 6.0 分鐘。求電水壺的效率。', r'In fact it takes 6.0 minutes. Find the efficiency of the kettle.',
       r'輸入 $=1800\times360=%s$ J \quad 1M\\效率 $=\dfrac{%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (sci(1800 * 360), sci(Ab1), sci(1800 * 360), sf(ef1, 2)),
       r'Input $=1800\times360=%s$ J \quad 1M\\Efficiency $=\dfrac{%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (sci(1800 * 360), sci(Ab1), sci(1800 * 360), sf(ef1, 2)), '1M+1A')],
    **ttable([('額定功率', ['1800 W']), ('最大容量', ['1.7 L'])], [('rated power', ['1800 W']), ('maximum capacity', ['1.7 L'])], hw=3.0, cw=2.0)))

Ab2 = 40 * 4200 * 40
t2h = Ab2 / 3000
Lr2 = 40 * 4200 * 8 / (8 * 3600)
Q.append(sq(2,
    r'一部儲水式電熱水爐的水缸盛有 40 kg 的水，發熱元件的功率為 3.0 kW。' + WATER,
    r'The tank of a storage water heater holds 40 kg of water. The heating element has a power of 3.0 kW. ' + WATER_E,
    [P(2, 2, r'假設沒有熱散失，求把水由 15 °C 加熱至 55 °C 所需的時間，答案以分鐘表示。', r'Assuming no heat loss, find the time needed to heat the water from 15 °C to 55 °C, in minutes.',
       r'$t=\dfrac{40\times4200\times40}{3000}=%s$ s \quad 1M\\$=%s$ min \quad 1A' % (g(t2h), sf(t2h / 60)), r'$t=\dfrac{40\times4200\times40}{3000}=%s$ s \quad 1M\\$=%s$ min \quad 1A' % (g(t2h), sf(t2h / 60)), '1M+1A'),
     P(2, 2, r'晚上關掉電源後，水溫在 8.0 小時內由 55 °C 降至 47 °C。求水散失熱量的平均速率。', r'After the power is switched off at night, the water cools from 55 °C to 47 °C in 8.0 hours. Find the average rate of heat loss.',
       r'散失 $=40\times4200\times8=%s$ J \quad 1M\\速率 $=\dfrac{%s}{8.0\times3600}=%s$ W \quad 1A' % (sci(40 * 4200 * 8), sci(40 * 4200 * 8), sf(Lr2)),
       r'Loss $=40\times4200\times8=%s$ J \quad 1M\\Rate $=\dfrac{%s}{8.0\times3600}=%s$ W \quad 1A' % (sci(40 * 4200 * 8), sci(40 * 4200 * 8), sf(Lr2)), '1M+1A'),
     P(1, 2, r'建議一個減少熱水爐散熱的方法。', r'Suggest one way to reduce the heat loss of the water heater.',
       r'在水缸外加厚隔熱物料（例如發泡膠層）。 \quad 1', r'Add a thicker layer of insulating material (e.g. foam) around the tank. \quad 1', '1')]))

ms3 = [0.40, 0.80, 1.20]
P3h, C3h, dT3 = 1200, 400, 60
ts3 = [round((m * 4200 + C3h) * dT3 / P3h) for m in ms3]
chk(ts3[0], 104); chk(ts3[1], 188); chk(ts3[2], 272)
chk(0.40 * 4200 * 60 / (ts3[1] - ts3[0]), P3h)
chk((P3h * ts3[0] - 0.40 * 4200 * 60) / 60, C3h)
Q.append(sq(3,
    r'一名學生在電磁爐上用同一個鋼鍋，把不同質量 $m$ 的水由 25 °C 加熱至 85 °C，記錄所需時間 $t$，結果如下表。每次開始時鋼鍋的溫度都是 25 °C，而且鍋的溫度時刻與水相同。電磁爐以固定功率把能量傳給鍋，熱散失可忽略。' + WATER,
    r'On an induction cooker, a student uses the same steel pot to heat different masses $m$ of water from 25 °C to 85 °C and records the time $t$ needed. The results are shown in the table. The pot is at 25 °C at the start each time and is always at the same temperature as the water. The cooker delivers energy to the pot at a constant rate, and heat loss is negligible. ' + WATER_E,
    [P(1, 2, r'說明 $t$ 不與 $m$ 成正比。', r'Show that $t$ is not directly proportional to $m$.',
       r'$m$ 加倍（0.40 → 0.80 kg）時，$t$ 由 %d s 變為 %d s，並非加倍。 \quad 1' % (ts3[0], ts3[1]), r'When $m$ doubles (0.40 → 0.80 kg), $t$ goes from %d s to %d s, not doubled. \quad 1' % (ts3[0], ts3[1]), '1'),
     P(2, 3, r'每多加 0.40 kg 水，所需時間便多 %d s。由此求電磁爐傳給鍋的功率。' % (ts3[1] - ts3[0]), r'Every extra 0.40 kg of water needs %d s more. Use this to find the power delivered to the pot by the cooker.' % (ts3[1] - ts3[0]),
       r'$P(%d)=0.40\times4200\times60$ \quad 1M\\$P=%s$ W \quad 1A' % (ts3[1] - ts3[0], g(P3h)), r'$P(%d)=0.40\times4200\times60$ \quad 1M\\$P=%s$ W \quad 1A' % (ts3[1] - ts3[0], g(P3h)), '1M+1A'),
     P(2, 3, r'解釋為何 $t$ 不與 $m$ 成正比，並求鋼鍋的熱容量。', r'Explain why $t$ is not directly proportional to $m$, and find the heat capacity of the steel pot.',
       r'每次都有部分能量用來加熱鋼鍋本身。 \quad 1\\$%s\times%d=0.40\times4200\times60+C(60)$，$C=%s$ J °C$^{-1}$ \quad 1A' % (g(P3h), ts3[0], g(C3h)),
       r'Each time part of the energy heats the steel pot itself. \quad 1\\$%s\times%d=0.40\times4200\times60+C(60)$, $C=%s$ J °C$^{-1}$ \quad 1A' % (g(P3h), ts3[0], g(C3h)), '1+1A')],
    **ttable([('$m$ / kg', ['0.40', '0.80', '1.20']), ('$t$ / s', [str(x) for x in ts3])], [('$m$ / kg', ['0.40', '0.80', '1.20']), ('$t$ / s', [str(x) for x in ts3])], hw=1.8, cw=1.5)))

Ab4 = 2.0 * 4100 * 80
Q.append(sq(1,
    r'一個 1.2 kW 的電火鍋盛有 2.0 kg、20 °C 的湯。湯的比熱容量為 4100 %s。' % CU,
    r'A 1.2 kW electric hotpot contains 2.0 kg of soup at 20 °C. The specific heat capacity of the soup is 4100 %s.' % CU,
    [P(2, 2, r'求把湯加熱至 100 °C 所需的能量。', r'Find the energy needed to heat the soup to 100 °C.',
       r'$Q=2.0\times4100\times(100-20)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ab4), r'$Q=2.0\times4100\times(100-20)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ab4), '1M+1A'),
     P(2, 2, r'假設沒有熱散失，求所需時間，答案以分鐘表示。', r'Assuming no heat loss, find the time needed, in minutes.',
       r'$t=\dfrac{%s}{1200}=%s$ s \quad 1M\\$=%s$ min \quad 1A' % (sci(Ab4), sf(Ab4 / 1200), sf(Ab4 / 1200 / 60)), r'$t=\dfrac{%s}{1200}=%s$ s \quad 1M\\$=%s$ min \quad 1A' % (sci(Ab4), sf(Ab4 / 1200), sf(Ab4 / 1200 / 60)), '1M+1A'),
     P(1, 2, r'實際所需時間比 (b) 的答案長還是短？為甚麼？', r'Is the actual time longer or shorter than the answer to (b)? Why?',
       r'較長，因為有熱散失到周圍（鍋本身亦要吸收能量）。 \quad 1', r'Longer, because heat is lost to the surroundings (and the pot itself also absorbs energy). \quad 1', '1')]))

efA = 1.0 * 4200 * 80 / (2000 * 200) * 100
efB = 1.0 * 4200 * 80 / (1500 * 250) * 100
Q.append(sq(2,
    r'一名學生用兩個電水壺 A 和 B 分別把 1.0 kg 的水由 20 °C 燒至 100 °C，結果如下表。' + WATER,
    r'A student uses two electric kettles A and B to heat 1.0 kg of water each from 20 °C to 100 °C. The results are shown in the table. ' + WATER_E,
    [P(4, 4, r'求 A 和 B 的效率。', r'Find the efficiencies of A and B.',
       r'水吸收 $=1.0\times4200\times80=%s$ J \quad 1M\\A：輸入 $=2000\times200=%s$ J \quad 1M\\效率 $=%s\%%$ \quad 1A\\B：$\dfrac{%s}{1500\times250}\times100\%%=%s\%%$ \quad 1A' % (sci(336000), sci(400000), sf(efA, 2), sci(336000), sf(efB, 2)),
       r'Absorbed $=1.0\times4200\times80=%s$ J \quad 1M\\A: input $=2000\times200=%s$ J \quad 1M\\Efficiency $=%s\%%$ \quad 1A\\B: $\dfrac{%s}{1500\times250}\times100\%%=%s\%%$ \quad 1A' % (sci(336000), sci(400000), sf(efA, 2), sci(336000), sf(efB, 2)), '1M+1M+1A+1A'),
     P(1, 2, r'B 的效率較高。提出一個可能的原因。', r'B has the higher efficiency. Suggest one possible reason.',
       r'例如：B 的外殼隔熱較好／B 的發熱元件直接浸在水中／B 的外殼熱容量較小。 \quad 1', r'e.g. B has better insulation / B\'s element is immersed directly in the water / B\'s body has a smaller heat capacity. \quad 1', '1')],
    **ttable([('', ['A', 'B']), ('功率 / W', ['2000', '1500']), ('所需時間 / s', ['200', '250'])],
             [('', ['A', 'B']), ('power / W', ['2000', '1500']), ('time taken / s', ['200', '250'])], hw=3.0, cw=1.6)))

L6 = 60 * 4200 * 1.0 / 2400
t6 = 60 * 4200 * 1.0 / (200 - L6)
Q.append(sq(3,
    r'一個魚缸盛有 60 kg 的水，缸內有一個 200 W 的電熱器，由恆溫器控制：水溫降至 25.5 °C 時電熱器開啟，升至 26.5 °C 時關掉。下表顯示一次觀察的結果。假設水散失熱量的速率不變。' + WATER,
    r'A fish tank contains 60 kg of water and a 200 W heater controlled by a thermostat: the heater switches on when the water cools to 25.5 °C and off when it warms to 26.5 °C. The table shows one observation. Assume the rate of heat loss of the water is constant. ' + WATER_E,
    [P(2, 2, r'由電熱器關掉期間的數據，求水散失熱量的速率。', r'Use the data for the period when the heater is off to find the rate of heat loss of the water.',
       r'$\dfrac{60\times4200\times1.0}{40\times60}$ \quad 1M\\$=%s$ W \quad 1A' % g(L6), r'$\dfrac{60\times4200\times1.0}{40\times60}$ \quad 1M\\$=%s$ W \quad 1A' % g(L6), '1M+1A'),
     P(2, 3, r'求電熱器開啟後，水溫由 25.5 °C 升至 26.5 °C 所需的時間，答案以分鐘表示。', r'Find the time for the water to warm from 25.5 °C to 26.5 °C when the heater is on, in minutes.',
       r'淨功率 $=200-%s=%s$ W \quad 1M\\$t=\dfrac{60\times4200\times1.0}{%s}=%s$ s $\approx%s$ min \quad 1A' % (g(L6), g(200 - L6), g(200 - L6), sf(t6), sf(t6 / 60)),
       r'Net power $=200-%s=%s$ W \quad 1M\\$t=\dfrac{60\times4200\times1.0}{%s}=%s$ s $\approx%s$ min \quad 1A' % (g(L6), g(200 - L6), g(200 - L6), sf(t6), sf(t6 / 60)), '1M+1A'),
     P(1, 2, r'在一段長時間內，電熱器平均有多少百分比的時間開啟？', r'Over a long period, for what percentage of the time is the heater on, on average?',
       r'$\dfrac{%s}{200}\times100\%%=%s\%%$（或 $\dfrac{%s}{40+%s}$） \quad 1A' % (g(L6), sf(L6 / 2, 3), sf(t6 / 60), sf(t6 / 60)),
       r'$\dfrac{%s}{200}\times100\%%=%s\%%$ (or $\dfrac{%s}{40+%s}$) \quad 1A' % (g(L6), sf(L6 / 2, 3), sf(t6 / 60), sf(t6 / 60)), '1A')],
    **ttable([('電熱器', ['關掉']), ('水溫變化', ['26.5 °C → 25.5 °C']), ('所需時間', ['40 min'])],
             [('heater', ['off']), ('water temperature', ['26.5 °C → 25.5 °C']), ('time taken', ['40 min'])], hw=3.4, cw=3.6)))

P7 = 0.025 * 1000 * 40
Q.append(sq(2,
    r'一個風筒的電熱線每秒加熱 0.025 kg 的空氣，使空氣溫度由 25 °C 升至 65 °C。空氣的比熱容量為 1000 %s。風筒消耗的總功率為 1200 W（包括電熱線及風扇）。' % CU,
    r'The heating wire of a hair dryer heats 0.025 kg of air per second from 25 °C to 65 °C. The specific heat capacity of air is 1000 %s. The total power used by the hair dryer (heating wire and fan) is 1200 W.' % CU,
    [P(2, 2, r'求空氣每秒吸收的能量。', r'Find the energy absorbed by the air per second.',
       r'$Q=0.025\times1000\times(65-25)$ \quad 1M\\$=%s$ J \quad 1A' % g(P7), r'$Q=0.025\times1000\times(65-25)$ \quad 1M\\$=%s$ J \quad 1A' % g(P7), '1M+1A'),
     P(1, 1, r'求風筒把電能轉為空氣熱能的效率。', r'Find the efficiency with which the hair dryer gives energy to the air.',
       r'$\dfrac{%s}{1200}\times100\%%=%s\%%$ \quad 1A' % (g(P7), sf(P7 / 12, 2)), r'$\dfrac{%s}{1200}\times100\%%=%s\%%$ \quad 1A' % (g(P7), sf(P7 / 12, 2)), '1A'),
     P(2, 3, r'若把風扇調快，使每秒通過的空氣質量加倍，而電熱線的功率不變，出風溫度會怎樣？解釋你的答案。', r'If the fan speed is increased so that the mass of air passing per second is doubled while the power of the heating wire is unchanged, what happens to the temperature of the air blown out? Explain.',
       r'出風溫度較低（溫度上升約減半，約 45 °C）。 \quad 1\\每秒供給的能量不變，$\Delta T=\dfrac{Q}{mc}$，$m$ 加倍，$\Delta T$ 減半。 \quad 1',
       r'The outlet temperature is lower (the rise is about halved, to about 45 °C). \quad 1\\The energy supplied per second is unchanged; $\Delta T=\dfrac{Q}{mc}$, so doubling $m$ halves $\Delta T$. \quad 1', '1+1')]))

def fig_inst(L):
    t = {'zh': ('即熱式熱水器', '冷水進', '熱水出', '發熱元件'), 'en': ('instantaneous water heater', 'cold water in', 'hot water out', 'heating element')}[L]
    b = PIC
    b += r'\draw[line width=0.8pt] (0,0) rectangle (4.0,1.6);'
    b += r'\node[above,inner sep=3pt] at (2.0,1.6) {%s};' % t[0]
    b += r'\draw (-2.2,0.55) -- (0,0.55) (-2.2,0.95) -- (0,0.95) (4.0,0.55) -- (6.2,0.55) (4.0,0.95) -- (6.2,0.95);'
    b += r'\draw[-{Stealth[length=2mm]}] (-2.1,0.75) -- (-1.5,0.75); \draw[-{Stealth[length=2mm]}] (5.4,0.75) -- (6.0,0.75);'
    b += r'\node[below,inner sep=3pt] at (-1.4,0.55) {%s};' % t[1] + r'\node[below,inner sep=3pt] at (5.4,0.55) {%s};' % t[2]
    zz = ' -- '.join('(%.2f,%.2f)' % (0.5 + i * 0.25, 0.55 if i % 2 else 1.05) for i in range(13))
    b += r'\draw[line width=0.9pt] %s;' % zz
    b += r'\node[below,inner sep=3pt] at (2.0,0.5) {%s};' % t[3]
    b += thermometer(-0.8, 0.75, 2.1, 0.2)
    b += thermometer(4.8, 0.75, 2.1, 0.6)
    return b + END
Tout8 = 16 + 6000 * 60 / (3.0 * 4200)
fl8 = 6000 / (4200 * 30) * 60
Q.append(sq(2,
    r'圖示一部 6.0 kW 的即熱式熱水器。水流過熱水器時被發熱元件加熱，兩支溫度計分別量度進水及出水的溫度。假設沒有熱散失。' + WATER,
    r'The figure shows a 6.0 kW instantaneous water heater. Water is heated by the heating element as it flows through, and two thermometers measure the temperatures of the water going in and coming out. Assume no heat loss. ' + WATER_E,
    [P(1, 1, r'每分鐘發熱元件供給多少能量？', r'How much energy does the element supply per minute?',
       r'$6000\times60=%s$ J \quad 1A' % sci(360000), r'$6000\times60=%s$ J \quad 1A' % sci(360000), '1A'),
     P(2, 2, r'夏天時進水溫度為 16 °C，水流速率為每分鐘 3.0 kg。求出水溫度。', r'In summer the inlet water is at 16 °C and the flow rate is 3.0 kg per minute. Find the outlet temperature.',
       r'$\Delta T=\dfrac{%s}{3.0\times4200}=%s$ °C \quad 1M\\出水溫度 $=16+%s=%s$ °C \quad 1A' % (sci(360000), sf(Tout8 - 16), sf(Tout8 - 16), sf(Tout8)),
       r'$\Delta T=\dfrac{%s}{3.0\times4200}=%s$ °C \quad 1M\\Outlet temperature $=16+%s=%s$ °C \quad 1A' % (sci(360000), sf(Tout8 - 16), sf(Tout8 - 16), sf(Tout8)), '1M+1A'),
     P(2, 2, r'冬天時進水溫度為 10 °C。若要出水溫度為 40 °C，每分鐘的水流量應是多少？', r'In winter the inlet water is at 10 °C. If the outlet temperature is to be 40 °C, what should the flow per minute be?',
       r'$m=\dfrac{%s}{4200\times(40-10)}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(360000), sf(fl8)), r'$m=\dfrac{%s}{4200\times(40-10)}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(360000), sf(fl8)), '1M+1A')],
    fig_zh=fig_inst('zh'), fig_en=fig_inst('en')))

E9 = 400 * 540
Ab9 = 1.0 * 4200 * 45
Q.append(sq(1,
    r'一個 400 W 的電暖水袋盛有 1.0 kg、20 °C 的水。充電 9.0 分鐘後，水溫升至 65 °C。' + WATER,
    r'A 400 W electric hot-water bag contains 1.0 kg of water at 20 °C. After charging for 9.0 minutes, the water reaches 65 °C. ' + WATER_E,
    [P(1, 1, r'求供給的電能。', r'Find the electrical energy supplied.',
       r'$E=400\times540=%s$ J \quad 1A' % sci(E9), r'$E=400\times540=%s$ J \quad 1A' % sci(E9), '1A'),
     P(1, 1, r'求水吸收的能量。', r'Find the energy absorbed by the water.',
       r'$Q=1.0\times4200\times45=%s$ J \quad 1A' % sci(Ab9), r'$Q=1.0\times4200\times45=%s$ J \quad 1A' % sci(Ab9), '1A'),
     P(1, 1, r'求暖水袋的效率。', r'Find the efficiency of the hot-water bag.',
       r'$\dfrac{%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (sci(Ab9), sci(E9), sf(Ab9 / E9 * 100, 2)), r'$\dfrac{%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (sci(Ab9), sci(E9), sf(Ab9 / E9 * 100, 2)), '1A'),
     P(1, 2, r'若繼續充電至更高溫度，效率會較高還是較低？解釋。', r'If charging continues to a higher temperature, will the efficiency be higher or lower? Explain.',
       r'較低；水溫愈高，散熱愈快，被浪費的能量所佔比例愈大。 \quad 1', r'Lower; the hotter the water, the faster it loses heat, so a larger fraction of the energy is wasted. \quad 1', '1')]))

dW10 = 500 * 240 / (0.50 * 4200)
dO10 = 300 * 240 / (0.80 * 2000)
Q.append(sq(2,
    r'電熱器 X（500 W）加熱 0.50 kg、20 °C 的水；電熱器 Y（300 W）同時加熱 0.80 kg、20 °C 的食油（比熱容量 = 2000 %s）。兩者都加熱 4.0 分鐘。假設沒有熱散失。（水的比熱容量 = 4200 %s）' % (CU, CU),
    r'Heater X (500 W) heats 0.50 kg of water at 20 °C; at the same time heater Y (300 W) heats 0.80 kg of cooking oil (specific heat capacity $=2000$ %s) at 20 °C. Both heat for 4.0 minutes. Assume no heat loss. (Specific heat capacity of water $=4200$ %s)' % (CU, CU),
    [P(2, 2, r'求水的末溫。', r'Find the final temperature of the water.',
       r'$\Delta T=\dfrac{500\times240}{0.50\times4200}=%s$ °C \quad 1M\\末溫 $=%s$ °C \quad 1A' % (sf(dW10), sf(20 + dW10)),
       r'$\Delta T=\dfrac{500\times240}{0.50\times4200}=%s$ °C \quad 1M\\Final temperature $=%s$ °C \quad 1A' % (sf(dW10), sf(20 + dW10)), '1M+1A'),
     P(2, 2, r'求食油的末溫。', r'Find the final temperature of the oil.',
       r'$\Delta T=\dfrac{300\times240}{0.80\times2000}=%s$ °C \quad 1M\\末溫 $=%s$ °C \quad 1A' % (sf(dO10), sf(20 + dO10)),
       r'$\Delta T=\dfrac{300\times240}{0.80\times2000}=%s$ °C \quad 1M\\Final temperature $=%s$ °C \quad 1A' % (sf(dO10), sf(20 + dO10)), '1M+1A'),
     P(1, 2, r'一名同學說：「功率較大的電熱器一定令液體升溫較多。」根據以上結果評論這說法。', r'A classmate says, "The heater with the larger power always gives the larger temperature rise." Comment on this using the results above.',
       r'不正確：X 功率較大，但水升溫（%s °C）較油（%s °C）少；升溫還取決於 $m$ 和 $c$（$\Delta T=\dfrac{Pt}{mc}$）。 \quad 1' % (sf(dW10), sf(dO10)),
       r'Incorrect: X has the larger power, but the water rises less (%s °C) than the oil (%s °C); the rise also depends on $m$ and $c$ ($\Delta T=\dfrac{Pt}{mc}$). \quad 1' % (sf(dW10), sf(dO10)), '1')]))

# ---- heater：S ----
Q.append(s(1, 2, 2,
    r'一張 60 W 的電熱毯開啟了 8.0 小時。求它消耗的電能，答案以 MJ 表示。',
    r'A 60 W electric blanket is switched on for 8.0 hours. Find the electrical energy it uses, in MJ.',
    r'$E=60\times(8.0\times3600)$ \quad 1M\\$=%s$ J $=%s$ MJ \quad 1A' % (sci(60 * 28800), sf(60 * 28800 / 1e6)),
    r'$E=60\times(8.0\times3600)$ \quad 1M\\$=%s$ J $=%s$ MJ \quad 1A' % (sci(60 * 28800), sf(60 * 28800 / 1e6))))

tS2 = 0.50 * 4200 * 75 / 2200
Q.append(s(1, 2, 3,
    r'一個 2.2 kW 的電水壺把 0.50 kg、25 °C 的水燒至 100 °C。假設沒有熱散失，求所需時間。' + WATER,
    r'A 2.2 kW electric kettle heats 0.50 kg of water from 25 °C to 100 °C. Assuming no heat loss, find the time needed. ' + WATER_E,
    r'$t=\dfrac{0.50\times4200\times75}{2200}$ \quad 1M\\$=%s$ s \quad 1A' % sf(tS2), r'$t=\dfrac{0.50\times4200\times75}{2200}$ \quad 1M\\$=%s$ s \quad 1A' % sf(tS2)))

efS3 = 0.40 * 4200 * 30 / (650 * 100) * 100
Q.append(s(2, 2, 3,
    r'一個 650 W 的蒸氣熨斗的水箱盛有 0.40 kg 的水。開啟 100 s 後，水溫上升了 30 °C。求熨斗加熱水的效率。' + WATER,
    r'The water tank of a 650 W steam iron contains 0.40 kg of water. After 100 s the water temperature has risen by 30 °C. Find the efficiency with which the iron heats the water. ' + WATER_E,
    r'水吸收 $=0.40\times4200\times30=%s$ J；輸入 $=650\times100=%s$ J \quad 1M\\效率 $=%s\%%$ \quad 1A' % (g(50400), g(65000), sf(efS3, 2)),
    r'Absorbed $=0.40\times4200\times30=%s$ J; input $=650\times100=%s$ J \quad 1M\\Efficiency $=%s\%%$ \quad 1A' % (g(50400), g(65000), sf(efS3, 2))))

dS4 = 0.75 * 900 * 120 / (1.2 * 4200)
Q.append(s(2, 3, 3,
    r'一個 900 W、效率 75%% 的電熱器加熱 1.2 kg、18 °C 的水 2.0 分鐘。求水的末溫。' + WATER,
    r'A 900 W heater of efficiency 75%% heats 1.2 kg of water at 18 °C for 2.0 minutes. Find the final temperature of the water. ' + WATER_E,
    r'有用能量 $=0.75\times900\times120=%s$ J \quad 1M\\$\Delta T=\dfrac{%s}{1.2\times4200}=%s$ °C \quad 1M\\末溫 $=%s$ °C \quad 1A' % (g(0.75 * 900 * 120), g(0.75 * 900 * 120), sf(dS4), sf(18 + dS4)),
    r'Useful energy $=0.75\times900\times120=%s$ J \quad 1M\\$\Delta T=\dfrac{%s}{1.2\times4200}=%s$ °C \quad 1M\\Final temperature $=%s$ °C \quad 1A' % (g(0.75 * 900 * 120), g(0.75 * 900 * 120), sf(dS4), sf(18 + dS4))))

PS5 = 3.0 * 2000 * 160 / (600 * 0.80)
Q.append(s(2, 2, 3,
    r'一個效率為 80%% 的電炸爐要在 10 分鐘內把 3.0 kg 的食油由 20 °C 加熱至 180 °C。食油的比熱容量為 2000 %s。求炸爐的功率。' % CU,
    r'An electric deep fryer of efficiency 80%% is to heat 3.0 kg of cooking oil from 20 °C to 180 °C in 10 minutes. The specific heat capacity of the oil is 2000 %s. Find the power of the fryer.' % CU,
    r'$0.80\,P\,(600)=3.0\times2000\times160$ \quad 1M\\$P=%s$ W \quad 1A' % g(PS5), r'$0.80\,P\,(600)=3.0\times2000\times160$ \quad 1M\\$P=%s$ W \quad 1A' % g(PS5)))

LS6 = 1000 - 2.0 * 4200 * 6.0 / 60
Q.append(s(2, 2, 3,
    r'一個 1000 W 的電熱器加熱 2.0 kg 的水，某時刻水溫以每分鐘 6.0 °C 的速率上升。求此時水散失熱量的速率。' + WATER,
    r'A 1000 W heater heats 2.0 kg of water. At a certain moment the water temperature is rising at 6.0 °C per minute. Find the rate of heat loss of the water at that moment. ' + WATER_E,
    r'水吸收能量的速率 $=2.0\times4200\times\dfrac{6.0}{60}=%s$ W \quad 1M\\散熱速率 $=1000-%s=%s$ W \quad 1A' % (g(840), g(840), g(LS6)),
    r'Rate of energy absorbed $=2.0\times4200\times\dfrac{6.0}{60}=%s$ W \quad 1M\\Rate of heat loss $=1000-%s=%s$ W \quad 1A' % (g(840), g(840), g(LS6))))

tS7 = 5.0 * (1.5 / 1.0) * (2.0 / 3.0) * (1200 / 1500)
Q.append(s(3, 3, 4,
    r'電熱器 A（1200 W）用 5.0 分鐘把 1.0 kg 的水的溫度提高 30 °C。電熱器 B（1500 W）要把 1.5 kg 的水的溫度提高 20 °C，需時多久？假設沒有熱散失。',
    r'Heater A (1200 W) takes 5.0 minutes to raise the temperature of 1.0 kg of water by 30 °C. How long does heater B (1500 W) take to raise the temperature of 1.5 kg of water by 20 °C? Assume no heat loss.',
    r'$t\propto\dfrac{m\Delta T}{P}$ \quad 1M\\$t_B=5.0\times\dfrac{1.5\times20}{1.0\times30}\times\dfrac{1200}{1500}$ \quad 1M\\$=%s$ min \quad 1A' % sf(tS7),
    r'$t\propto\dfrac{m\Delta T}{P}$ \quad 1M\\$t_B=5.0\times\dfrac{1.5\times20}{1.0\times30}\times\dfrac{1200}{1500}$ \quad 1M\\$=%s$ min \quad 1A' % sf(tS7)))


# ---------------- 百分號：LaTeX 需要 \% ----------------
import re as _re


def _pct(o):
    if isinstance(o, str):
        return _re.sub(r'\\?%+', r'\\%', o)
    if isinstance(o, list):
        return [_pct(x) for x in o]
    if isinstance(o, dict):
        return {k: (v if k.startswith('fig') else _pct(v)) for k, v in o.items()}
    return o


Q = [_pct(q) for q in Q]
CHECK = [(_pct(o), _pct(c), l) for o, c, l in CHECK]


def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('exp', 'MC'): 33, ('exp', 'SQ'): 20, ('exp', 'S'): 13,
                           ('heater', 'MC'): 17, ('heater', 'SQ'): 10, ('heater', 'S'): 7}), cnt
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
