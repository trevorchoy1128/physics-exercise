# A1 新題 批次 A1-b6：定標實驗與誤差（exp）＋ 固定點與定標（fix）
# 焦點：實驗步驟、數據表分析及誤差改善，題目有實驗情境。
import math, re
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {
    'fix': {'zh': '固定點與定標', 'en': 'Fixed points and calibration'},
    'exp': {'zh': '定標實驗與誤差', 'en': 'Calibration experiments and errors'},
}
T = 'fix'


# ---------------- 數字格式 ----------------
def sf(x, n=3):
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


def fx(x, d=1):
    """固定小數位（負數用 $-$）。"""
    from decimal import Decimal, ROUND_HALF_UP
    v = Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    s = '%.*f' % (d, v)
    if s.startswith('-'):
        s = '−' + s[1:]
    return s


def C(x, d=1):
    return fx(x, d) + r'\,°C'


def th(L0, L1, L):
    return (L - L0) / (L1 - L0) * 100


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
ARW = r'-{Stealth[length=1.8mm]}'


def therm(x, y, length=2.2, top_at=None, ruler0=None, scale=None, ticks=False):
    """figlib 溫度計；ticks=False 時去掉刻度（未刻度溫度計）。
    top_at：液柱頂所在的 y 坐標（直接給）。"""
    r, w = 0.15, 0.075
    a = math.acos(w / r)
    jy = y + r * math.sin(a)
    top = y + length
    lvl = 0.55
    if top_at is not None:
        lvl = (top_at - (jy + 0.2)) / (top - jy - 0.45)
    s = thermometer(x, y, length=length, level=lvl)
    if not ticks:
        s = re.sub(r'\\draw\[line width=0\.3pt\][^;]*;', '', s)
    return s


def eye(x, y, flip=False):
    """側視眼睛，望向右（flip=True 望向左）。(x,y) 為瞳孔位置。"""
    k = -1 if flip else 1
    s = (r'\draw[line width=0.6pt] (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f) '
         r'.. controls (%.3f,%.3f) and (%.3f,%.3f) .. cycle;') % (
        x - 0.42 * k, y, x - 0.3 * k, y + 0.2, x - 0.05 * k, y + 0.18, x + 0.06 * k, y,
        x - 0.05 * k, y - 0.18, x - 0.3 * k, y - 0.2)
    s += r'\fill (%.3f,%.3f) circle (0.06);' % (x - 0.03 * k, y)
    return s


def table(rows, cw=1.35, hw=2.6, rh=0.6):
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r_ in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r_ * rh, W, -r_ * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r_, (h, vals) in enumerate(rows):
        y = -(r_ + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def graph(xlab, ylab, x0, x1, nx, xt, y0, y1, ny, yt, curves=(), pts=(), cell=0.5, extra='', ylabw='left'):
    """方格紙線圖（正方形格）。xt/yt：(值,文字) 刻度。curves：[[(x,y)...], 樣式]。pts：[(x,y)] 畫 ×。"""
    X = lambda v: (v - x0) / (x1 - x0) * nx * cell
    Y = lambda v: (v - y0) / (y1 - y0) * ny * cell
    W, H = nx * cell, ny * cell
    b = PIC + r'\draw[gray!45,very thin,step=%.3f] (0,0) grid (%.3f,%.3f);' % (cell, W, H)
    b += r'\draw[->] (0,0) -- (%.3f,0); \draw[->] (0,0) -- (0,%.3f);' % (W + 0.4, H + 0.4)
    for v, t in xt:
        b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below,font=\footnotesize] {%s};' % (X(v), t)
    for v, t in yt:
        b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left,font=\footnotesize] {%s};' % (Y(v), t)
    b += r'\node[below] at (%.3f,-0.45) {%s};' % (W / 2, xlab)
    b += r'\node[above right] at (0,%.3f) {%s};' % (H + 0.4, ylab)
    for c in curves:
        p, sty = c
        b += r'\draw[%s] ' % sty + ' -- '.join('(%.3f,%.3f)' % (X(u), Y(v)) for u, v in p) + ';'
    for u, v in pts:
        b += r'\draw[thick] (%.3f,%.3f) -- ++(0.1,0.1) -- ++(-0.2,-0.2) ++(0,0.2) -- ++(0.2,-0.2);' % (X(u) - 0.0, Y(v)) \
            if False else r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
                X(u) - 0.09, Y(v) - 0.09, X(u) + 0.09, Y(v) + 0.09, X(u) - 0.09, Y(v) + 0.09, X(u) + 0.09, Y(v) - 0.09)
    b += extra.replace('@X', '').replace('@Y', '') if extra else ''
    return b + END, X, Y


LAB = {
    'zh': {'ice': '純冰（碎冰）', 'funnel': '漏斗', 'beaker': '燒杯', 'water': '熔化的水', 'therm': '溫度計',
           'steam': '蒸汽', 'boil': '沸水', 'heat': '加熱', 'out': '蒸汽出口', 'stopper': '塞子',
           'ruler': '尺（cm）', 'Lt': '液柱長度 $L$ / cm', 't': '時間 $t$ / s', 'theta': '讀數 $\\theta$ / °C',
           'probe': '溫度探頭', 'glass': '玻璃液體溫度計', 'hot': '電熱板', 'coil': '金屬線圈', 'stir': '攪拌器',
           'acc': '準確的溫度計', 'gauze': '鐵絲網', 'flame': '本生燈', 'mark': '0 °C 記號', 'mark1': '100 °C 記號',
           'ice2': '冰水混合物', 'Lth': '液柱長度 $L$ / cm', 'thx': '溫度 $\\theta$ / °C'},
    'en': {'ice': 'pure (crushed) ice', 'funnel': 'funnel', 'beaker': 'beaker', 'water': 'melted water', 'therm': 'thermometer',
           'steam': 'steam', 'boil': 'boiling water', 'heat': 'heat', 'out': 'steam outlet', 'stopper': 'stopper',
           'ruler': 'rule (cm)', 'Lt': 'length of column $L$ / cm', 't': 'time $t$ / s', 'theta': 'reading $\\theta$ / °C',
           'probe': 'temperature probe', 'glass': 'liquid-in-glass thermometer', 'hot': 'hot plate', 'coil': 'metal coil',
           'stir': 'stirrer', 'acc': 'accurate thermometer', 'gauze': 'wire gauze', 'flame': 'Bunsen burner',
           'mark': '0 °C mark', 'mark1': '100 °C mark', 'ice2': 'ice-water mixture', 'Lth': 'length of column $L$ / cm',
           'thx': 'temperature $\\theta$ / °C'},
}


def fig_funnel(L, salt=False):
    t = LAB[L]
    b = PIC
    # 燒杯
    b += r'\draw[thick] (0,1.5) -- (0,0) -- (2.2,0) -- (2.2,1.5);'
    b += r'\fill[gray!20] (0.03,0.03) rectangle (2.17,0.45); \draw (0.03,0.45) -- (2.17,0.45);'
    # 漏斗
    b += r'\fill[gray!8] (0.05,3.6) -- (0.95,2.2) -- (1.25,2.2) -- (2.15,3.6) -- cycle;'
    b += r'\draw[thick] (0.05,3.6) -- (0.95,2.2) -- (0.95,1.1) (2.15,3.6) -- (1.25,2.2) -- (1.25,1.1);'
    # 冰塊（碎冰填滿漏斗）
    import random
    rnd = random.Random(7)
    b += r'\begin{scope}\clip (0.08,3.57) -- (0.96,2.22) -- (1.24,2.22) -- (2.12,3.57) -- cycle;'
    yy = 2.2
    row = 0
    while yy < 3.6:
        xx = 0.0 + (0.09 if row % 2 else 0.0)
        while xx < 2.25:
            if abs(xx - 1.1) > 0.2 or yy > 3.45:
                b += r'\draw[gray!75,rotate around={%d:(%.2f,%.2f)}] (%.2f,%.2f) rectangle ++(0.12,0.12);' % (rnd.randint(0, 60), xx, yy, xx - 0.06, yy - 0.06)
            xx += 0.18
        yy += 0.16
        row += 1
    b += r'\end{scope}'
    # 水滴
    b += r'\fill[gray!60] (1.1,0.85) circle (0.04) (1.1,0.65) circle (0.04);'
    b += therm(1.1, 2.75, length=2.6, top_at=4.3)
    # 標籤
    b += r'\draw (1.75,3.15) -- (2.8,3.15) node[right] {%s};' % t['ice']
    b += r'\draw (1.48,2.55) -- (2.8,2.55) node[right] {%s};' % t['funnel']
    b += r'\draw (1.18,4.6) -- (2.8,4.6) node[right] {%s};' % t['therm']
    b += r'\draw (2.2,1.1) -- (2.8,1.1) node[right] {%s};' % t['beaker']
    b += r'\draw (1.8,0.25) -- (2.8,0.25) node[right] {%s};' % t['water']
    return b + END


def fig_steam(L, bulb_in='steam'):
    """沸點器：長管容器，溫度計穿過塞子，玻璃泡在蒸汽中（或沸水中）。"""
    t = LAB[L]
    b = PIC
    b += r'\draw[thick] (0,0) -- (0,3.6) (1.6,0) -- (1.6,2.9) (1.6,3.25) -- (1.6,3.6) (0,0) -- (1.6,0);'
    b += r'\draw[thick] (1.6,2.9) -- (2.4,2.9) (1.6,3.25) -- (2.4,3.25);'
    b += r'\draw[thick,fill=gray!50] (0.45,3.6) rectangle (1.15,3.95);'
    b += r'\fill[gray!20] (0.03,0.03) rectangle (1.57,1.0); \draw (0.03,1.0) -- (1.57,1.0);'
    for xx in (0.35, 0.8, 1.25):
        b += r'\draw[gray] (%.2f,0.25) circle (0.05) (%.2f,0.6) circle (0.04);' % (xx, xx + 0.1)
    by = 1.85 if bulb_in == 'steam' else 0.5
    b += r'\fill[white] (0.725,3.6) rectangle (0.875,3.95);'
    b += therm(0.8, by, length=4.4 - by + 1.0, top_at=4.35)
    # 蒸汽箭咀
    b += r'\draw[%s] (2.1,3.07) -- (2.9,3.07);' % ARW
    b += r'\node[right] at (2.9,3.07) {%s};' % t['out']
    b += r'\node[right] at (1.7,1.9) {%s};' % t['steam']
    b += r'\draw (1.2,0.55) -- (1.95,0.55) node[right] {%s};' % t['boil']
    for xx in (0.4, 0.8, 1.2):
        b += r'\draw[%s] (%.2f,-0.75) -- (%.2f,-0.12);' % (ARW, xx, xx)
    b += r'\node[right] at (1.4,-0.45) {%s};' % t['heat']
    b += r'\draw (0.88,%.2f) -- (2.0,%.2f) node[right] {%s};' % (by + 3.0, by + 3.0, t['therm'])
    return b + END


def fig_ruler(L, marks, top=24):
    """直立尺（cm，0 對準泡頂）及未刻度溫度計；marks：[(長度, 標籤)]，用箭咀指出液柱頂位置。
    溫度計液柱停在最後一個 mark。"""
    s = 0.3
    b = PIC
    y0 = 0.0
    # 尺
    b += r'\draw (-1.15,%.2f) rectangle (-0.35,%.2f);' % (y0 - 0.2, y0 + top * s + 0.2)
    for i in range(0, top * 2 + 1):
        c = i / 2
        yy = y0 + c * s
        ln = 0.22 if i % 2 == 0 else 0.12
        b += r'\draw[line width=0.3pt] (-0.35,%.3f) -- ++(-%.2f,0);' % (yy, ln)
        if i % 4 == 0:
            b += r'\node[font=\scriptsize,left,inner sep=1pt] at (-0.58,%.3f) {%d};' % (yy, int(c))
    b += r'\node[below] at (-0.75,%.2f) {%s};' % (y0 - 0.2, LAB[L]['ruler'])
    # 溫度計：泡頂（y=0.15+by）對準 0
    by = y0 - 0.15
    Lend = marks[-1][0]
    b += therm(0.0, by, length=top * s + 0.4, top_at=y0 + Lend * s)
    b += r'\draw[dashed,gray] (-0.35,%.3f) -- (0,%.3f);' % (y0, y0)
    for Lv, lab in marks:
        yy = y0 + Lv * s
        b += r'\draw[%s] (1.3,%.3f) -- (0.12,%.3f); \node[right] at (1.3,%.3f) {%s};' % (ARW, yy, yy, yy, lab)
    return b + END


def fig_parallax(L):
    """溫度計莖部放大圖及三個眼睛位置。"""
    b = PIC
    # 玻璃莖
    b += r'\draw[line width=0.7pt] (0,0) -- (0,4) (0.5,0) -- (0.5,4);'
    b += r'\fill (0.21,-0.1) rectangle (0.29,2.00);'
    for i in range(0, 21):
        yy = 0.0 + i * 0.2
        ln = 0.25 if i % 5 == 0 else 0.13
        b += r'\draw[line width=0.3pt] (0.5,%.2f) -- ++(%.2f,0);' % (yy, ln)
        if i % 5 == 0:
            b += r'\node[right,font=\footnotesize] at (0.78,%.2f) {%d};' % (yy, 30 + i // 5)
    b += r'\node[right,font=\footnotesize] at (1.25,4.0) {°C};'
    for (lab, ey) in (('X', 3.4), ('Y', 2.00), ('Z', 0.7)):
        b += eye(-2.5, ey)
        b += r'\draw[dashed] (-2.4,%.2f) -- (0.25,2.00);' % ey
        b += r'\node[left] at (-3.0,%.2f) {%s};' % (ey, lab)
    return b + END


def fig_bottom(L):
    """燒杯放在鐵絲網上以本生燈加熱，溫度計玻璃泡觸及杯底。"""
    t = LAB[L]
    b = PIC
    b += r'\draw[thick] (0,3.0) -- (0,0) -- (2.2,0) -- (2.2,3.0);'
    b += r'\fill[gray!15] (0.03,0.03) rectangle (2.17,2.3); \draw (0.03,2.3) -- (2.17,2.3);'
    b += therm(1.3, 0.18, length=4.0, top_at=2.9)
    b += r'\draw[line width=1.2pt] (-0.4,-0.04) -- (2.6,-0.04);'
    b += r'\draw[thick] (-0.2,-0.04) -- (-0.5,-1.9) (2.4,-0.04) -- (2.7,-1.9);'
    # 火焰
    b += r'\draw[thick] (0.95,-1.3) .. controls (0.85,-0.9) and (1.05,-0.6) .. (1.1,-0.25) .. controls (1.15,-0.6) and (1.35,-0.9) .. (1.25,-1.3) -- cycle;'
    b += r'\draw[thick] (0.95,-1.3) rectangle (1.25,-1.9);'
    b += r'\draw (2.17,1.4) -- (2.9,1.4) node[right] {%s};' % ('水' if L == 'zh' else 'water')
    b += r'\draw (1.38,3.6) -- (2.9,3.6) node[right] {%s};' % t['therm']
    b += r'\draw (2.6,-0.04) -- (2.9,-0.3) node[right] {%s};' % t['gauze']
    b += r'\draw (1.25,-1.6) -- (2.9,-1.6) node[right] {%s};' % t['flame']
    return b + END


def fig_coil(L):
    """電阻溫度計定標裝置：線圈與準確溫度計放在電熱板上的一燒杯水中，線圈接電阻表。"""
    t = LAB[L]
    b = PIC
    b += r'\draw[thick] (0,3.0) -- (0,0) -- (2.6,0) -- (2.6,3.0);'
    b += r'\fill[gray!15] (0.03,0.03) rectangle (2.57,2.3); \draw (0.03,2.3) -- (2.57,2.3);'
    b += r'\draw[thick] (-0.3,0) rectangle (2.9,-0.35); \node[below] at (1.3,-0.35) {%s};' % t['hot']
    # 線圈（鋸齒）
    zz = ' -- '.join('(%.2f,%.2f)' % (0.55 + (0.18 if i % 2 else -0.18), 0.4 + i * 0.12) for i in range(8))
    b += r'\draw[thick] %s;' % zz
    b += r'\draw (0.73,1.24) -- (0.73,3.5) -- (-1.0,3.5) -- (-1.0,3.85) (0.37,0.4) -- (0.37,0.28) -- (0.95,0.28) -- (0.95,4.2) -- (-0.65,4.2);'
    b += r'\draw[thick,fill=white] (-1.0,4.2) circle (0.35); \node at (-1.0,4.2) {$\Omega$};'
    b += therm(1.45, 0.45, length=3.6, top_at=2.75, ticks=True)
    # 攪拌器
    b += r'\draw[thick] (2.15,0.35) -- (2.15,3.5) (1.95,0.35) -- (2.35,0.35);'
    b += r'\draw (0.37,0.8) -- (-0.4,0.8) node[left] {%s};' % t['coil']
    b += r'\draw (1.53,3.6) -- (3.2,3.6) node[right] {%s};' % t['acc']
    b += r'\draw (2.15,2.9) -- (3.2,2.9) node[right] {%s};' % t['stir']
    return b + END


def fig_depth(L):
    """燒杯放在電熱板上，兩支溫度計 P（近水面）、Q（近杯底）。"""
    t = LAB[L]
    b = PIC
    b += r'\draw[thick] (0,3.2) -- (0,0) -- (2.6,0) -- (2.6,3.2);'
    b += r'\fill[gray!15] (0.03,0.03) rectangle (2.57,2.7); \draw (0.03,2.7) -- (2.57,2.7);'
    b += r'\draw[thick] (-0.3,0) rectangle (2.9,-0.35); \node[below] at (1.3,-0.35) {%s};' % t['hot']
    b += therm(0.8, 2.25, length=2.4, top_at=3.35, ticks=True)
    b += therm(1.8, 0.45, length=4.2, top_at=4.15, ticks=True)
    b += r'\node[above] at (0.8,4.65) {P}; \node[above] at (1.8,4.65) {Q};'
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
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


FZ = r'$\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C'
FE = FZ
Q = []

# =====================================================================
# 固定點與定標（fix）MC 25
# =====================================================================
T = 'fix'

# F1 易：冰中加鹽
Q.append(mc(1,
    r'一名學生為一支未刻度的液柱溫度計定下冰點。她不小心用了混有少量鹽的碎冰，鹽令冰的熔點低於 0 °C。與正確位置比較，她刻上的「0 °C」記號會',
    r'A student marks the ice point on an unmarked liquid-in-glass thermometer. By mistake she uses crushed ice mixed with a little salt, which lowers the melting point of the ice below 0 °C. Compared with the correct position, the "0 °C" mark she makes is',
    ('較低', 'lower'), [('較高', 'higher'), ('在相同位置', 'at the same position'), ('高或低視乎鹽的分量', 'higher or lower depending on the amount of salt')], 'A',
    r'混有鹽的冰在低於 0 °C 時熔化，溫度計與它達至熱平衡時溫度低於 0 °C，液體收縮較多，液柱較短，所以記號刻得較低。鹽只會令熔點下降，不會令記號較高。',
    r'Ice with salt melts below 0 °C. At thermal equilibrium the thermometer is below 0 °C, the liquid contracts more and the column is shorter, so the mark is lower. Salt only lowers the melting point, so the mark cannot be higher.'))

# F2 易：汽點放在蒸汽中
Q.append(mc(1,
    r'定標汽點時，溫度計的玻璃泡放在沸水上方的蒸汽中，而不是浸在沸水中。主要原因是甚麼？',
    r'When marking the steam point, the bulb of the thermometer is placed in the steam above the boiling water instead of in the boiling water. What is the main reason?',
    ('水中的雜質會令沸水溫度改變，但蒸汽的溫度只取決於氣壓', 'Impurities in the water may change the temperature of the boiling water, but the temperature of the steam depends only on the pressure'),
    [('蒸汽的溫度比沸水高，令液柱較長，較易讀數', 'Steam is hotter than boiling water, so the column is longer and easier to read'),
     ('沸水會令玻璃泡破裂', 'Boiling water would crack the bulb'),
     ('蒸汽可令溫度計較快冷卻', 'Steam cools the thermometer faster')], 'B',
    r'沸水若含雜質，沸點會升高，而且杯底附近的水可能過熱；蒸汽的溫度只取決於氣壓，在標準大氣壓下準確為 100 °C。A：蒸汽並不比沸水熱；C、D 不是原因。',
    r'Impurities raise the boiling point and water near the bottom may be superheated; the temperature of the steam depends only on the pressure and is exactly 100 °C at standard atmospheric pressure. A: steam is not hotter than boiling water; C and D are not the reason.'))

# F3 易：比例法
L0, L1, L = 3.2, 19.2, 11.6
v = th(L0, L1, L)
Q.append(mc(1,
    r'一名學生定標一支液柱溫度計：在熔化中的純冰中液柱長 3.2 cm，在標準大氣壓下沸水上方的蒸汽中液柱長 19.2 cm。她把溫度計放進一杯溫水，待液柱停定後量得液柱長 11.6 cm。溫水的溫度是多少？',
    r'A student calibrates a liquid-in-glass thermometer. The length of the liquid column is 3.2 cm in pure melting ice and 19.2 cm in the steam above boiling water at standard atmospheric pressure. She puts the thermometer into a cup of warm water and, after the column stops moving, the length is 11.6 cm. What is the temperature of the warm water?',
    C(v), [C(11.6 / 19.2 * 100), C((11.6 - 3.2) / 19.2 * 100), C((19.2 - 11.6) / 16 * 100)], 'C',
    r'$\theta=\dfrac{11.6-3.2}{19.2-3.2}\times100=%s$。A：$\dfrac{11.6}{19.2}\times100$，沒有減 $L_0$；B：分子減了 $L_0$ 但分母沒有減；D：用 $L_{100}-L$ 作分子。' % C(v),
    r'$\theta=\dfrac{11.6-3.2}{19.2-3.2}\times100=%s$. A: $\dfrac{11.6}{19.2}\times100$, $L_0$ not subtracted; B: $L_0$ subtracted only in the numerator; D: $L_{100}-L$ used as the numerator.' % C(v)))

# F4 易：尺讀數圖
L0, L1, L = 2.5, 22.5, 15.0
v = th(L0, L1, L)
fz = fig_ruler('zh', [(L0, '冰點時液柱頂'), (L1, '汽點時液柱頂'), (L, '在熱湯中時液柱頂')])
fe = fig_ruler('en', [(L0, 'column top at ice point'), (L1, 'column top at steam point'), (L, 'column top in hot soup')])
Q.append(mc(1,
    r'一名學生把一支未刻度的溫度計放在一把直尺旁，尺的 0 cm 對準玻璃泡頂。下圖顯示液柱頂在冰點、汽點及放在一碗熱湯中時的位置（溫度計畫出的是在熱湯中的情況）。熱湯的溫度是多少？',
    r'A student places an unmarked thermometer beside a rule with the 0 cm mark level with the top of the bulb. The figure shows the positions of the top of the column at the ice point, at the steam point and when the thermometer is in a bowl of hot soup (the thermometer is drawn as in the hot soup). What is the temperature of the hot soup?',
    C(v), [C(L / L1 * 100), C((L1 - L) / (L1 - L0) * 100), C((L - L0) / L1 * 100)], 'D',
    r'由圖讀得 $L_0=2.5$ cm，$L_{100}=22.5$ cm，$L=15.0$ cm。$\theta=\dfrac{15.0-2.5}{22.5-2.5}\times100=%s$。A：沒有減 $L_0$；B：用 $L_{100}-L$ 作分子；C：分母沒有減 $L_0$。' % C(v),
    r'From the figure, $L_0=2.5$ cm, $L_{100}=22.5$ cm and $L=15.0$ cm. $\theta=\dfrac{15.0-2.5}{22.5-2.5}\times100=%s$. A: $L_0$ not subtracted; B: $L_{100}-L$ used as the numerator; C: $L_0$ not subtracted in the denominator.' % C(v),
    fig_zh=fz, fig_en=fe))

# F5 中：冰點數據表選 L0
Ls = [8.6, 5.1, 3.9, 3.6, 3.6, 3.6]
L0, L1, L = 3.6, 21.6, 12.6
v = th(L0, L1, L)
w1 = th(8.6, L1, L)
w2 = th(sum(Ls) / 6, L1, L)
w3 = L / L1 * 100
tb = lambda h1, h2: table([(h1, ['0', '30', '60', '90', '120', '150']), (h2, ['%.1f' % x for x in Ls])], cw=0.95, hw=2.4)
Q.append(mc(2,
    r'一名學生把一支液柱溫度計由室溫放進熔化中的純冰，每 30 s 記錄液柱長度 $L$，結果如下表。她其後在汽點量得 $L_{100}=21.6$ cm。把溫度計放進一杯熱水，液柱停定時 $L=12.6$ cm。熱水的溫度是多少？',
    r'A student transfers a liquid-in-glass thermometer from room temperature into pure melting ice and records the length $L$ of the column every 30 s, as shown in the table. She then finds $L_{100}=21.6$ cm at the steam point. When the thermometer is put into a cup of hot water, $L=12.6$ cm after the column stops moving. What is the temperature of the hot water?',
    C(v), [C(w1), C(w2), C(w3)], 'B',
    r'液柱停定後的讀數才代表溫度計與冰達至熱平衡，所以 $L_0=3.6$ cm。$\theta=\dfrac{12.6-3.6}{21.6-3.6}\times100=%s$。A：用了第一個讀數 8.6 cm；C：把六個讀數取平均作 $L_0$；D：沒有減 $L_0$。' % C(v),
    r'Only the steady reading shows that the thermometer is in thermal equilibrium with the ice, so $L_0=3.6$ cm. $\theta=\dfrac{12.6-3.6}{21.6-3.6}\times100=%s$. A: the first reading 8.6 cm used; C: the mean of all six readings used as $L_0$; D: $L_0$ not subtracted.' % C(v),
    fig_zh=tb('時間 / s', '$L$ / cm'), fig_en=tb('time / s', '$L$ / cm')))

# F6 中：高山上汽點
bp = 97.0
tt = 40.0
rd = tt * 100 / bp
Q.append(mc(2,
    r'一名學生在高山營地為一支溫度計定標。冰點刻得正確，但當地氣壓較低，水在 97.0 °C 沸騰，而她把沸水上方蒸汽中的液柱位置刻作「100 °C」，再把兩個記號之間分成 100 等分。用這支溫度計量度一杯實際溫度為 40.0 °C 的水，讀數是多少？',
    r'A student calibrates a thermometer at a mountain camp. The ice point is marked correctly, but the air pressure there is low and water boils at 97.0 °C. She marks the position of the column in the steam above the boiling water as "100 °C" and divides the space between the two marks into 100 equal divisions. What is the reading of this thermometer when it measures a cup of water whose actual temperature is 40.0 °C?',
    C(rd), [C(tt * bp / 100), C(tt), C(tt + 3)], 'A',
    r'她刻的「100 °C」其實是 97.0 °C，所以每一「度」代表 0.970 °C。讀數 $=40.0\times\dfrac{100}{97.0}=%s$，偏高。B：比例倒轉；C：以為沒有影響；D：把 3 °C 的差距直接加上。' % C(rd),
    r'Her "100 °C" mark is actually 97.0 °C, so each "degree" is 0.970 °C. Reading $=40.0\times\dfrac{100}{97.0}=%s$, which is too high. B: ratio inverted; C: no effect assumed; D: the 3 °C difference simply added.' % C(rd)))

# F7 中：判斷定標步驟
Q.append(mc(2,
    r'一名學生要為一支未刻度的液柱溫度計定標。下列哪些做法是正確的？\\(1) 待液柱停止移動後才刻上記號。\\(2) 定汽點時，令玻璃泡接觸燒瓶底部，確保它的溫度與水相同。\\(3) 在標準大氣壓下定汽點。',
    r'A student is going to calibrate an unmarked liquid-in-glass thermometer. Which of the following practices are correct?\\(1) Making a mark only after the column stops moving.\\(2) When marking the steam point, letting the bulb touch the bottom of the flask so that its temperature is the same as the water.\\(3) Marking the steam point at standard atmospheric pressure.',
    st('13'), [st('1'), st('12'), st('123')], 'C',
    r'(1) 正確：液柱停定才表示已達熱平衡。(2) 錯誤：玻璃泡應在水面上方的蒸汽中，接觸瓶底會受熱源直接加熱，讀數偏高。(3) 正確：汽點 100 °C 是在標準大氣壓下定義的。',
    r'(1) Correct: a steady column shows thermal equilibrium. (2) Wrong: the bulb should be in the steam above the water; touching the bottom heated directly by the heat source gives too high a reading. (3) Correct: the steam point (100 °C) is defined at standard atmospheric pressure.'))

# F8 易：電阻溫度計
R0, R1, R = 52.0, 72.8, 68.1
v = th(R0, R1, R)
Q.append(mc(1,
    r'一名學生用電阻表量度一個金屬線圈的電阻，作為溫度計。線圈在熔化中的純冰中電阻為 52.0 $\Omega$，在標準大氣壓下的蒸汽中電阻為 72.8 $\Omega$。把線圈放進一杯熱茶，電阻表穩定後讀數為 68.1 $\Omega$。假設電阻隨溫度線性改變，熱茶的溫度是多少？',
    r'A student uses an ohmmeter to measure the resistance of a metal coil, which is used as a thermometer. The resistance is 52.0 $\Omega$ in pure melting ice and 72.8 $\Omega$ in steam at standard atmospheric pressure. The coil is put into a cup of hot tea and the steady ohmmeter reading is 68.1 $\Omega$. Assuming the resistance varies linearly with temperature, what is the temperature of the tea?',
    C(v), [C(R / R1 * 100), C((R1 - R) / (R1 - R0) * 100), C((R - R0) / R1 * 100)], 'D',
    r'$\theta=\dfrac{68.1-52.0}{72.8-52.0}\times100=%s$。A：沒有減 $R_0$；B：用 $R_{100}-R$；C：分母沒有減 $R_0$。' % C(v),
    r'$\theta=\dfrac{68.1-52.0}{72.8-52.0}\times100=%s$. A: $R_0$ not subtracted; B: $R_{100}-R$ used; C: $R_0$ not subtracted in the denominator.' % C(v)))

# F9 中：數據記錄器反求電壓
V0, V1, tt = 0.215, 0.623, 37.0
V = V0 + tt / 100 * (V1 - V0)
Q.append(mc(2,
    r'一名學生把一個溫度感應器接到數據記錄器。感應器的輸出電壓隨溫度線性改變：在熔化中的純冰中為 0.215 V，在標準大氣壓下的蒸汽中為 0.623 V。她用感應器檢查一盆 37.0 °C 的暖水是否已準備好。若水溫正確，輸出電壓應是多少？',
    r'A student connects a temperature sensor to a data logger. The output voltage of the sensor varies linearly with temperature: 0.215 V in pure melting ice and 0.623 V in steam at standard atmospheric pressure. She uses the sensor to check whether a basin of warm water is at 37.0 °C. If the water temperature is correct, what should the output voltage be?',
    sf(V, 3) + ' V', [sf(0.37 * V1, 3) + ' V', sf(V0 + 0.37 * V1, 3) + ' V', sf(V1 - 0.37 * (V1 - V0), 3) + ' V'], 'A',
    r'$V=0.215+\dfrac{37.0}{100}(0.623-0.215)=%s$ V。B：$0.37\times0.623$，沒有加 $V_0$；C：把 $0.37\times0.623$ 加上 $V_0$；D：由 $V_{100}$ 向下減。' % sf(V, 3),
    r'$V=0.215+\dfrac{37.0}{100}(0.623-0.215)=%s$ V. B: $0.37\times0.623$, $V_0$ not added; C: $0.37\times0.623$ added to $V_0$; D: subtracted downward from $V_{100}$.' % sf(V, 3)))

# F10 中：只有 0 和 100 記號，液柱在 0 記號以下
d0, gap = 1.8, 15.0
v = -d0 / gap * 100
Q.append(mc(2,
    r'一名學生在一支溫度計上只刻了「0 °C」和「100 °C」兩個記號，兩者相距 15.0 cm。她把溫度計放進冷凍庫，液柱頂在「0 °C」記號以下 1.8 cm。冷凍庫的溫度是多少？',
    r'A student has made only two marks, "0 °C" and "100 °C", on a thermometer. The marks are 15.0 cm apart. She puts the thermometer in a freezer and the top of the column is 1.8 cm below the "0 °C" mark. What is the temperature in the freezer?',
    C(v), [C(-d0 / (gap + d0) * 100), C(-d0), C(-(gap - d0) / gap * 100)], 'B',
    r'每 1 °C 對應 $\dfrac{15.0}{100}=0.150$ cm。$\theta=-\dfrac{1.8}{15.0}\times100=%s$。A：分母誤用 $15.0+1.8$；C：把 1.8 cm 當作 1.8 °C；D：$-\dfrac{15.0-1.8}{15.0}\times100$。' % C(v),
    r'Each 1 °C corresponds to $\dfrac{15.0}{100}=0.150$ cm. $\theta=-\dfrac{1.8}{15.0}\times100=%s$. A: denominator taken as $15.0+1.8$; C: 1.8 cm taken as 1.8 °C; D: $-\dfrac{15.0-1.8}{15.0}\times100$.' % C(v)))

# F11 中：刻度間距
gap, step = 15.0, 2
dd = gap / 100 * step * 10
Q.append(mc(2,
    r'一名學生已在溫度計上刻好 0 °C 及 100 °C 記號，兩者相距 15.0 cm。她要在兩個記號之間每隔 2 °C 刻一條線。相鄰兩條線應相距多少？',
    r'A student has made the 0 °C and 100 °C marks on a thermometer, 15.0 cm apart. She wants to draw a line every 2 °C between the two marks. What should the distance between two adjacent lines be?',
    sf(dd, 2) + ' mm', [sf(dd / 2, 2) + ' mm', sf(dd * 2, 2) + ' mm', sf(dd / 10, 2) + ' mm'], 'D',
    r'每 1 °C 對應 $\dfrac{150\ \mathrm{mm}}{100}=1.5$ mm，每 2 °C 對應 $2\times1.5=%s$ mm。A：只計 1 °C；B：把 2 °C 誤作 4 °C；C：cm 換算 mm 時錯了 10 倍。' % sf(dd, 2),
    r'Each 1 °C corresponds to $\dfrac{150\ \mathrm{mm}}{100}=1.5$ mm, so 2 °C corresponds to $2\times1.5=%s$ mm. A: 1 °C only; B: 2 °C wrongly taken as 4 °C; C: a factor of 10 lost in converting cm to mm.' % sf(dd, 2)))

# F12 中：汽點記號在含鹽沸水中定
Q.append(mc(2,
    r'一名學生把溫度計的玻璃泡浸在一鍋加了鹽的沸水中（沸點高於 100 °C），並把液柱位置刻作「100 °C」；冰點則刻得正確。之後用這支溫度計量度 0 °C 至 100 °C 之間的溫度，讀數會怎樣？',
    r'A student dips the bulb of a thermometer into a pan of boiling salt water (boiling point above 100 °C) and marks the position of the column as "100 °C"; the ice point is marked correctly. When this thermometer is then used to measure temperatures between 0 °C and 100 °C, how will the readings be?',
    ('比實際溫度低', 'lower than the actual temperatures'),
    [('比實際溫度高', 'higher than the actual temperatures'), ('與實際溫度相同', 'the same as the actual temperatures'),
     ('50 °C 以下偏高，50 °C 以上偏低', 'too high below 50 °C and too low above 50 °C')], 'C',
    r'「100 °C」記號刻在高於 100 °C 的位置，兩記號距離過長，每一「度」太大，所以 0 °C 以上的讀數全部偏低（越接近 100 °C 偏差越大）。',
    r'The "100 °C" mark is at a position for a temperature above 100 °C, so the space between the marks is too long and each "degree" is too large. All readings above 0 °C are therefore too low (the error grows towards 100 °C).'))

# F13 難：冰點在 4 °C 水中定
off = 4.0
r = 50.0
v = off + r * (100 - off) / 100
Q.append(mc(3,
    r'一名學生定冰點時，冰塊已全部熔化，玻璃泡其實浸在 4.0 °C 的水中，她卻把液柱位置刻作「0 °C」。汽點刻得正確，兩記號之間分成 100 等分。用這支溫度計量度一杯水，讀數為 50.0 °C。水的實際溫度是多少？',
    r'When a student marks the ice point, all the ice has melted and the bulb is actually in water at 4.0 °C, but she marks the column position as "0 °C". The steam point is marked correctly and the space between the marks is divided into 100 equal divisions. The thermometer reads 50.0 °C in a cup of water. What is the actual temperature of the water?',
    C(v), [C(r), C(r + off), C(r - off)], 'A',
    r'她的「0 °C」其實是 4.0 °C，「100 °C」是 100 °C，即 100 格代表 96.0 °C，每格 0.960 °C。實際溫度 $=4.0+50.0\times0.960=%s$。B：以為讀數正確；C：只把 4.0 °C 加上；D：把 4.0 °C 減去。' % C(v),
    r'Her "0 °C" is actually 4.0 °C and "100 °C" is 100 °C, so 100 divisions cover 96.0 °C, i.e. 0.960 °C each. Actual temperature $=4.0+50.0\times0.960=%s$. B: reading assumed correct; C: 4.0 °C simply added; D: 4.0 °C subtracted.' % C(v)))

# F14 易：碎冰
Q.append(mc(1,
    r'定冰點時，用碎冰而不用大冰塊包圍玻璃泡，主要是為了',
    r'When marking the ice point, crushed ice rather than large ice cubes is put around the bulb mainly to',
    ('令玻璃泡與冰有良好接觸', 'give good contact between the bulb and the ice'),
    [('令冰較慢熔化', 'make the ice melt more slowly'), ('令冰的溫度低於 0 °C', 'make the ice colder than 0 °C'),
     ('令液柱升得較高', 'make the column rise higher')], 'A',
    r'碎冰可以緊貼整個玻璃泡，令玻璃泡四周都是熔化中的冰，較快、較準確地達至 0 °C 的熱平衡。碎冰反而熔得較快；它的溫度不會低於 0 °C。',
    r'Crushed ice packs closely around the whole bulb, so the bulb is surrounded by melting ice and reaches thermal equilibrium at 0 °C quickly and accurately. Crushed ice actually melts faster, and it is not colder than 0 °C.'))

# F15 中：沸點器的蒸汽出口
Q.append(mc(2,
    r'下圖是一名學生用來定汽點的裝置。容器上有一個蒸汽出口。這個出口的主要作用是甚麼？',
    r'The figure shows the apparatus used by a student to mark the steam point. There is a steam outlet on the container. What is the main purpose of the outlet?',
    ('令容器內的氣壓保持等於大氣壓', 'to keep the pressure inside the container equal to the atmospheric pressure'),
    [('令蒸汽較快冷卻', 'to let the steam cool down faster'), ('令水較快沸騰', 'to make the water boil sooner'),
     ('令溫度計的液柱較易讀數', 'to make the liquid column easier to read')], 'B',
    r'若蒸汽不能逸出，容器內氣壓會高於大氣壓，水的沸點及蒸汽溫度都會高於 100 °C，汽點便會刻錯。出口令容器內氣壓保持等於大氣壓。',
    r'If steam could not escape, the pressure inside would rise above atmospheric pressure and the boiling point (and the steam temperature) would be above 100 °C, so the steam point would be marked wrongly. The outlet keeps the pressure inside equal to the atmospheric pressure.',
    **figs(fig_steam)))

# F16 中：定容氣體溫度計
p0, p1, p = 98.6, 134.7, 121.0
v = th(p0, p1, p)
Q.append(mc(2,
    r'一名學生用定容氣體溫度計做實驗。氣體壓強在熔化中的純冰中為 98.6 kPa，在標準大氣壓下的蒸汽中為 134.7 kPa。把溫度計的氣泡放進一個水浴，壓強穩定在 121.0 kPa。水浴的溫度是多少？',
    r'A student carries out an experiment with a constant-volume gas thermometer. The gas pressure is 98.6 kPa in pure melting ice and 134.7 kPa in steam at standard atmospheric pressure. When the gas bulb is put into a water bath, the pressure becomes steady at 121.0 kPa. What is the temperature of the water bath?',
    C(v), [C(p / p1 * 100), C((p - p0) / p1 * 100), C((p1 - p) / (p1 - p0) * 100)], 'D',
    r'$\theta=\dfrac{121.0-98.6}{134.7-98.6}\times100=%s$。A：沒有減 $p_0$；B：分母沒有減 $p_0$；C：用 $p_{100}-p$。' % C(v),
    r'$\theta=\dfrac{121.0-98.6}{134.7-98.6}\times100=%s$. A: $p_0$ not subtracted; B: $p_0$ not subtracted in the denominator; C: $p_{100}-p$ used.' % C(v)))

# F17 中：由記號 M 量起
Q.append(mc(2,
    r'一名學生量度液柱長度時，不是由泡頂量起，而是由玻璃管上一個固定記號 M 量起（M 在泡頂以上 1.0 cm），三次量度（冰點、汽點、待測水）都用同一記號。與由泡頂量起比較，她用 $\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C 計得的溫度會',
    r'When a student measures the length of the column, she measures from a fixed mark M on the glass tube (M is 1.0 cm above the top of the bulb) instead of from the top of the bulb. She uses the same mark for all three measurements (ice point, steam point and the water under test). Compared with measuring from the top of the bulb, the temperature she calculates using $\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C is',
    ('相同', 'the same'), [('較高', 'higher'), ('較低', 'lower'), ('較高或較低，視乎水的溫度', 'higher or lower, depending on the water temperature')], 'A',
    r'三個長度都減少了 1.0 cm，$L-L_0$ 及 $L_{100}-L_0$ 都不變，所以計得的溫度相同。公式只用長度的差，起點不影響結果。',
    r'All three lengths are 1.0 cm shorter, so $L-L_0$ and $L_{100}-L_0$ are unchanged and the calculated temperature is the same. The formula uses only differences of length, so the starting point does not matter.'))

# F18 中：高於 100 記號
gap, above = 18.0, 2.7
v = 100 + above / gap * 100
Q.append(mc(2,
    r'一支溫度計的「0 °C」及「100 °C」記號相距 18.0 cm。一名學生把它放進一鍋熱油，液柱頂在「100 °C」記號以上 2.7 cm。熱油的溫度是多少？',
    r'The "0 °C" and "100 °C" marks of a thermometer are 18.0 cm apart. A student puts it into a pan of hot oil and the top of the column is 2.7 cm above the "100 °C" mark. What is the temperature of the hot oil?',
    C(v, 0), [C(above / gap * 100, 0), C(100 + above, 1), C(100 - above / gap * 100, 0)], 'B',
    r'$\theta=100+\dfrac{2.7}{18.0}\times100=%s$。A：漏了加 100 °C；C：把 2.7 cm 當作 2.7 °C；D：誤以為在 100 °C 以下。' % C(v, 0),
    r'$\theta=100+\dfrac{2.7}{18.0}\times100=%s$. A: the 100 °C not added; C: 2.7 cm taken as 2.7 °C; D: wrongly taken as below 100 °C.' % C(v, 0)))

# F19 難：用準確溫度計兩點定標求 L100
t1, l1, t2, l2 = 20.0, 6.8, 80.0, 17.6
k = (l2 - l1) / (t2 - t1)
L100 = l2 + k * 20
Q.append(mc(3,
    r'一名學生沒有沸水，改用一支準確的溫度計在兩個水浴中定標一支液柱溫度計：在 20.0 °C 時液柱長 6.8 cm，在 80.0 °C 時液柱長 17.6 cm。假設液柱長度隨溫度線性改變，在 100 °C 時液柱應有多長？',
    r'A student has no boiling water, so she calibrates a liquid-in-glass thermometer in two water baths using an accurate thermometer: the column is 6.8 cm long at 20.0 °C and 17.6 cm long at 80.0 °C. Assuming the length varies linearly with temperature, how long should the column be at 100 °C?',
    sf(L100, 3) + ' cm', [sf(l2 / 80 * 100, 3) + ' cm', sf(l1 + k * 100, 3) + ' cm', sf(k * 100, 3) + ' cm'], 'C',
    r'每 1 °C 液柱增長 $\dfrac{17.6-6.8}{80.0-20.0}=0.18$ cm。$L_{100}=17.6+0.18\times20=%s$ cm。A：誤以為 $L\propto\theta$；B：由 20 °C 的讀數加 $0.18\times100$；D：$0.18\times100$，漏了 $L_0$。' % sf(L100, 3),
    r'The column grows by $\dfrac{17.6-6.8}{80.0-20.0}=0.18$ cm per °C. $L_{100}=17.6+0.18\times20=%s$ cm. A: $L\propto\theta$ wrongly assumed; B: $0.18\times100$ added to the 20 °C reading; D: $0.18\times100$ only, $L_0$ missed.' % sf(L100, 3)))

# F20 易：選用冰點汽點的原因
Q.append(mc(1,
    r'攝氏溫標以冰點及汽點作為固定點。下列哪些是選用它們的原因？\\(1) 在實驗室中容易準確地重複得到。\\(2) 在標準大氣壓下，它們的溫度是固定的。\\(3) 兩者的溫度剛好相差 100 度是自然定律。',
    r'The Celsius scale uses the ice point and the steam point as its fixed points. Which of the following are reasons for choosing them?\\(1) They can be reproduced accurately and easily in the laboratory.\\(2) At standard atmospheric pressure their temperatures are fixed.\\(3) It is a law of nature that their temperatures differ by exactly 100 degrees.',
    st('12'), [st('1'), st('2'), st('123')], 'D',
    r'(1)、(2) 正確。(3) 錯誤：「相差 100 度」是人為把兩點之間分成 100 等分，不是自然定律。',
    r'(1) and (2) are correct. (3) is wrong: the "100 degrees" comes from choosing to divide the interval into 100 equal parts; it is not a law of nature.'))

# F21 易：mm 刻度
a0, a1, a = 12, 172, 69.6
v = th(a0, a1, a)
Q.append(mc(1,
    r'一名學生把一條毫米刻度紙條貼在一支未刻度的溫度計旁。液柱頂在冰點時對準 12 mm，在汽點時對準 172 mm。放在一杯水中時，液柱頂對準 69.6 mm。水的溫度是多少？',
    r'A student sticks a millimetre scale beside an unmarked thermometer. The top of the column is at 12 mm at the ice point and at 172 mm at the steam point. In a cup of water, the top of the column is at 69.6 mm. What is the temperature of the water?',
    C(v), [C(a / a1 * 100), C((a - a0) / a1 * 100), C(a - a0)], 'C',
    r'$\theta=\dfrac{69.6-12}{172-12}\times100=%s$。A：沒有減 12 mm；B：分母沒有減 12 mm；D：把 mm 數直接當作 °C。' % C(v),
    r'$\theta=\dfrac{69.6-12}{172-12}\times100=%s$. A: 12 mm not subtracted; B: 12 mm not subtracted in the denominator; D: the number of mm taken directly as °C.' % C(v)))

# F22 中：在 mm 刻度上找 25 °C 位置
a0, a1 = 10, 190
pos = a0 + 0.25 * (a1 - a0)
mm = lambda x: sf(x, 3) + ' mm'
Q.append(mc(2,
    r'一名學生把一條毫米刻度紙條貼在一支未刻度的溫度計旁。液柱頂在冰點時對準 10 mm，在汽點時對準 190 mm。她要在溫度計上刻上 25 °C 的記號。記號應對準紙條上哪一個讀數？',
    r'A student sticks a millimetre scale beside an unmarked thermometer. The top of the column is at 10 mm at the ice point and at 190 mm at the steam point. She wants to make a 25 °C mark on the thermometer. Which reading on the scale should the mark be at?',
    mm(pos), [mm(0.25 * (a1 - a0)), mm(0.25 * a1), mm(a0 + 0.25 * a1)], 'B',
    r'位置 $=10+\dfrac{25}{100}(190-10)=10+45=%s$ mm。A：漏了加 10 mm；C：$0.25\times190$；D：$10+0.25\times190$。' % sf(pos, 3),
    r'Position $=10+\dfrac{25}{100}(190-10)=10+45=%s$ mm. A: 10 mm not added; C: $0.25\times190$; D: $10+0.25\times190$.' % sf(pos, 3)))

# F23 難：讀數誤差對計算結果的影響
Q.append(mc(3,
    r'一名學生用 $\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C 求一杯水（約 40 °C）的溫度。考慮以下各種量度錯誤（其他量度正確）：\\(1) $L_0$、$L_{100}$ 及 $L$ 三個讀數都多了 0.2 cm，計得的溫度不受影響。\\(2) 只有 $L_{100}$ 量多了，計得的溫度偏低。\\(3) 只有 $L_0$ 量多了，計得的溫度偏高。\\以上哪些敘述是正確的？',
    r'A student uses $\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C to find the temperature of a cup of water (about 40 °C). Consider the following measurement errors (all other measurements are correct):\\(1) If $L_0$, $L_{100}$ and $L$ are all 0.2 cm too large, the calculated temperature is not affected.\\(2) If only $L_{100}$ is too large, the calculated temperature is too low.\\(3) If only $L_0$ is too large, the calculated temperature is too high.\\Which of the above statements are correct?',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 正確：分子、分母都是長度差，不變。(2) 正確：分母變大，$\theta$ 變小。(3) 錯誤：$L_0$ 變大時，分子與分母減少相同數值，但分子較小，$\dfrac{a-\delta}{b-\delta}<\dfrac{a}{b}$（$a<b$），所以 $\theta$ 偏低。',
    r'(1) Correct: numerator and denominator are length differences and are unchanged. (2) Correct: the denominator is larger, so $\theta$ is smaller. (3) Wrong: a larger $L_0$ reduces the numerator and denominator by the same amount; since the numerator is smaller, $\dfrac{a-\delta}{b-\delta}<\dfrac{a}{b}$ ($a<b$), so $\theta$ is too low.'))

# F24 易：熱平衡的證據
Q.append(mc(1,
    r'一名學生把一支液柱溫度計放進冰水混合物中定冰點。下列哪一項顯示溫度計已與冰水混合物達至熱平衡？',
    r'A student puts a liquid-in-glass thermometer into an ice-water mixture to mark the ice point. Which of the following shows that the thermometer has reached thermal equilibrium with the mixture?',
    ('液柱長度不再改變', 'The length of the column no longer changes'),
    [('冰塊開始熔化', 'The ice starts to melt'), ('玻璃泡外出現水珠', 'Water droplets form on the outside of the bulb'),
     ('液柱開始縮短', 'The column starts to shorten')], 'D',
    r'達至熱平衡時溫度計與混合物之間不再有淨熱傳遞，液柱長度保持不變。液柱開始縮短只表示正在冷卻；冰熔化或有水珠都不能說明已達熱平衡。',
    r'At thermal equilibrium there is no net heat transfer between the thermometer and the mixture, so the length of the column stays constant. A shortening column only shows it is still cooling; melting ice or droplets do not show equilibrium.'))

# F25 難：冰加鹽 −2.0 °C 作 0
low = -2.0
tt = 50.0
rd = (tt - low) / (100 - low) * 100
Q.append(mc(3,
    r'一名學生定冰點時用了加鹽的冰，冰鹽混合物的溫度為 $-2.0$ °C，她卻把液柱位置刻作「0 °C」。汽點刻得正確，兩記號之間分成 100 等分。用這支溫度計量度一杯實際溫度為 50.0 °C 的水，讀數是多少？',
    r'When marking the ice point, a student uses ice mixed with salt, whose temperature is $-2.0$ °C, but she marks the column position as "0 °C". The steam point is marked correctly and the space between the marks is divided into 100 equal divisions. What is the reading of this thermometer for a cup of water whose actual temperature is 50.0 °C?',
    C(rd), [C(tt - 2), C(tt), C(tt + 2)], 'C',
    r'100 格代表 102.0 °C。讀數 $=\dfrac{50.0-(-2.0)}{100-(-2.0)}\times100=%s$。A：把 2 °C 減去；B：以為沒有影響；D：把 2 °C 直接加上。' % C(rd),
    r'100 divisions cover 102.0 °C. Reading $=\dfrac{50.0-(-2.0)}{100-(-2.0)}\times100=%s$. A: 2 °C subtracted; B: no effect assumed; D: 2 °C simply added.' % C(rd)))

# =====================================================================
# 定標實驗與誤差（exp）MC 25
# =====================================================================
T = 'exp'

# E1 易：視差
Q.append(mc(1,
    r'下圖顯示一名學生從三個位置 X、Y、Z 讀取一支溫度計的讀數（虛線為視線）。哪一個位置可避免視差，讀得正確讀數？',
    r'The figure shows three positions X, Y and Z from which a student reads a thermometer (the dashed lines are lines of sight). Which position avoids parallax error and gives the correct reading?',
    ('Y', 'Y'), [('X', 'X'), ('Z', 'Z'), ('三個位置都正確', 'All three positions are correct')], 'A',
    r'視線要與液柱頂成同一水平，並垂直於刻度，才可避免視差，即位置 Y。在 X 或 Z 讀數，視線斜向刻度，會讀得偏高或偏低。',
    r'The eye must be level with the top of the column so that the line of sight is perpendicular to the scale, i.e. position Y. From X or Z the line of sight is slanted and the reading is too high or too low.',
    **figs(fig_parallax)))

# E2 易：攪拌
Q.append(mc(1,
    r'一名學生用電熱板加熱一燒杯水，並用溫度計量度水溫。讀數前她先攪拌水，主要目的是甚麼？',
    r'A student heats a beaker of water on a hot plate and measures the water temperature with a thermometer. She stirs the water before taking a reading. What is the main purpose?',
    ('令整杯水的溫度均勻', 'to make the temperature of the whole beaker of water uniform'),
    [('令水較快沸騰', 'to make the water boil sooner'), ('減少視差', 'to reduce parallax error'),
     ('令溫度計的液柱較易讀數', 'to make the column easier to read')], 'C',
    r'靠近杯底的水較熱，上層的水較冷。攪拌令整杯水溫度均勻，溫度計量得的才代表水的溫度。攪拌與視差及讀數是否容易無關。',
    r'Water near the bottom is hotter than water near the top. Stirring makes the temperature uniform so that the thermometer reading represents the water temperature. Stirring has nothing to do with parallax or ease of reading.'))

# E3 易：表中選穩定讀數
rd = [25.0, 38.0, 44.5, 46.0, 46.0, 46.0]
tb = lambda h1, h2: table([(h1, ['0', '20', '40', '60', '80', '100']), (h2, ['%.1f' % x for x in rd])], cw=0.95, hw=2.4)
Q.append(mc(1,
    r'一名學生把一支在室溫下的溫度計放進一杯暖水中，每 20 s 記錄讀數，結果如下表。她應記錄暖水的溫度為多少？',
    r'A student puts a thermometer at room temperature into a cup of warm water and records the reading every 20 s, as shown in the table. What should she record as the temperature of the warm water?',
    '46.0 °C', ['25.0 °C', '%s °C' % fx(sum(rd) / 6), '44.5 °C'], 'B',
    r'溫度計需要時間與水達至熱平衡；讀數不再改變時（46.0 °C）才代表水溫。C 是所有讀數的平均值，包括未達熱平衡的讀數，不正確。',
    r'The thermometer needs time to reach thermal equilibrium with the water; only the steady reading (46.0 °C) represents the water temperature. C is the mean of all readings, including those before equilibrium, so it is wrong.',
    fig_zh=tb('時間 / s', '讀數 / °C'), fig_en=tb('time / s', 'reading / °C')))

# E4 易：玻璃泡觸杯底
Q.append(mc(1,
    r'下圖中，一名學生用本生燈加熱一燒杯水，溫度計的玻璃泡觸及杯底。與水的實際溫度比較，溫度計的讀數會怎樣？',
    r'In the figure, a student heats a beaker of water with a Bunsen burner and the bulb of the thermometer touches the bottom of the beaker. Compared with the actual temperature of the water, how will the reading of the thermometer be?',
    ('偏高', 'too high'), [('偏低', 'too low'), ('相同', 'the same'), ('先偏高後偏低', 'first too high, then too low')], 'D',
    r'杯底直接受火焰加熱，溫度比水高；玻璃泡接觸杯底會從杯底吸熱，讀數偏高。應把玻璃泡放在水中央，不接觸杯壁或杯底。',
    r'The bottom of the beaker is heated directly by the flame and is hotter than the water. The bulb touching the bottom gains heat from it, so the reading is too high. The bulb should be in the middle of the water, not touching the bottom or sides.',
    **figs(fig_bottom)))

# E5 易：手握玻璃泡
Q.append(mc(1,
    r'一名學生量度室內空氣的溫度時，用手指握着溫度計的玻璃泡讀數。這會令讀數',
    r'When measuring the temperature of the air in a room, a student holds the bulb of the thermometer with her fingers while reading it. This makes the reading',
    ('偏高，因為手指的溫度比室溫高', 'too high, because the fingers are warmer than the room'),
    [('偏低，因為手指吸收了玻璃泡的熱', 'too low, because the fingers absorb heat from the bulb'),
     ('不受影響，因為只有液柱會改變', 'unaffected, because only the column changes'),
     ('偏低，因為手指擋住了空氣', 'too low, because the fingers block the air')], 'A',
    r'體溫約 37 °C，高於室溫，熱會由手指傳到玻璃泡，液體膨脹，讀數偏高。應握着溫度計上端讀數。',
    r'Body temperature (about 37 °C) is higher than room temperature, so heat flows from the fingers to the bulb; the liquid expands and the reading is too high. The thermometer should be held at its upper end.'))

# E6 中：冰點誤差改善
Q.append(mc(2,
    r'一名學生用漏斗盛冰定冰點（如下圖）。下列哪些做法可令冰點定得更準確？\\(1) 用碎冰包圍整個玻璃泡。\\(2) 讓熔化的水從漏斗流走。\\(3) 冰塊從 $-15$ °C 的冷凍庫取出後立即使用，並立即讀數。',
    r'A student marks the ice point using ice in a funnel (see the figure). Which of the following would make the ice point more accurate?\\(1) Surrounding the whole bulb with crushed ice.\\(2) Letting the melted water drain away from the funnel.\\(3) Using ice straight from a freezer at $-15$ °C and reading immediately.',
    st('12'), [st('1'), st('23'), st('123')], 'B',
    r'(1)、(2) 正確：碎冰接觸良好；熔化的水可能高於 0 °C，應讓它流走，令玻璃泡四周是熔化中的冰。(3) 錯誤：剛從冷凍庫取出的冰低於 0 °C，要待冰開始熔化（0 °C）並等液柱停定才讀數。',
    r'(1) and (2) are correct: crushed ice gives good contact; melted water may be above 0 °C, so it should drain away, leaving melting ice around the bulb. (3) is wrong: ice from the freezer is below 0 °C; wait until it is melting (0 °C) and the column is steady.',
    **figs(fig_funnel)))

# E7 中：找異常數據
th7 = [0, 20, 40, 60, 80, 100]
L7 = [2.4, 5.6, 8.8, 13.6, 15.2, 18.4]
tb = lambda h1, h2: table([(h1, [str(x) for x in th7]), (h2, ['%.1f' % x for x in L7])], cw=0.95, hw=3.0)
exp60 = 2.4 + 0.16 * 60
Q.append(mc(2,
    r'一名學生把一支液柱溫度計和一支準確的溫度計放在同一個水浴中，慢慢加熱並攪拌，記錄準確溫度計的讀數 $\theta$ 及液柱長度 $L$，結果如下表。已知 $L$ 隨 $\theta$ 線性改變。哪一組數據最可能是記錄錯誤？',
    r'A student puts a liquid-in-glass thermometer and an accurate thermometer in the same water bath, which is heated slowly and stirred. She records the reading $\theta$ of the accurate thermometer and the length $L$ of the column, as shown in the table. $L$ is known to vary linearly with $\theta$. Which set of data is most likely to be recorded wrongly?',
    '60 °C', ['20 °C', '40 °C', '80 °C'], 'C',
    r'其他數據每升 20 °C，$L$ 增加 3.2 cm（每 °C 0.16 cm）。60 °C 時 $L$ 應為 $2.4+0.16\times60=%s$ cm，但記錄為 13.6 cm，偏離直線，是異常數據。' % sf(exp60, 3),
    r'For the other data, $L$ increases by 3.2 cm for every 20 °C (0.16 cm per °C). At 60 °C, $L$ should be $2.4+0.16\times60=%s$ cm, but 13.6 cm is recorded. It is off the straight line and is the anomalous result.' % sf(exp60, 3),
    fig_zh=tb(r'$\theta$ / °C', r'$L$ / cm'), fig_en=tb(r'$\theta$ / °C', r'$L$ / cm')))

# E8 中：重複量度取平均
r0 = [24.8, 25.1, 25.0]
r1 = [34.6, 34.9, 34.7]
m0, m1 = sum(r0) / 3, sum(r1) / 3
R = 30.2
v = th(m0, m1, R)
tb = lambda h0, h1, h2: table([(h0, ['1', '2', '3']), (h1, ['%.1f' % x for x in r0]), (h2, ['%.1f' % x for x in r1])], cw=1.1, hw=3.6)
Q.append(mc(2,
    r'一名學生把一個電阻溫度計在冰點及汽點各量度三次，結果如下表。她用平均值作定標。之後把它放進一杯水，電阻為 30.2 $\Omega$。假設電阻隨溫度線性改變，水的溫度是多少？',
    r'A student measures the resistance of a resistance thermometer three times at each of the ice point and the steam point, as shown in the table. She uses the mean values for calibration. The thermometer is then put into a cup of water and the resistance is 30.2 $\Omega$. Assuming the resistance varies linearly with temperature, what is the temperature of the water?',
    C(v), [C(th(r0[0], r1[0], R)), C(th(r0[1], r1[1], R)), C(R / m1 * 100)], 'D',
    r'$R_0=\dfrac{24.8+25.1+25.0}{3}=%s\ \Omega$，$R_{100}=\dfrac{34.6+34.9+34.7}{3}=%s\ \Omega$。$\theta=\dfrac{30.2-%s}{%s-%s}\times100=%s$。A、B：只用了第 1 次或第 2 次的讀數；C：沒有減 $R_0$。' % (
        sf(m0, 4), sf(m1, 4), sf(m0, 4), sf(m1, 4), sf(m0, 4), C(v)),
    r'$R_0=\dfrac{24.8+25.1+25.0}{3}=%s\ \Omega$, $R_{100}=\dfrac{34.6+34.9+34.7}{3}=%s\ \Omega$. $\theta=\dfrac{30.2-%s}{%s-%s}\times100=%s$. A, B: only trial 1 or trial 2 used; C: $R_0$ not subtracted.' % (
        sf(m0, 4), sf(m1, 4), sf(m0, 4), sf(m1, 4), sf(m0, 4), C(v)),
    fig_zh=tb('次數', r'冰點時 $R$ / $\Omega$', r'汽點時 $R$ / $\Omega$'),
    fig_en=tb('trial', r'$R$ at ice point / $\Omega$', r'$R$ at steam point / $\Omega$')))

# E9 中：汽點 L–t 圖
tt9 = [i * 5 for i in range(0, 25)]
Lc9 = [(t, 20.0 - 14.0 * math.exp(-t / 16)) for t in tt9]
g9, _, _ = graph(LAB['zh']['t'], LAB['zh']['Lt'], 0, 120, 12, [(i * 20, str(i * 20)) for i in range(7)], 0, 24, 12, [(i * 4, str(i * 4)) for i in range(7)], curves=[(Lc9, 'thick')])
g9e, _, _ = graph(LAB['en']['t'], LAB['en']['Lt'], 0, 120, 12, [(i * 20, str(i * 20)) for i in range(7)], 0, 24, 12, [(i * 4, str(i * 4)) for i in range(7)], curves=[(Lc9, 'thick')])
Q.append(mc(2,
    r'一名學生在 $t=0$ 時把一支未刻度的溫度計放進沸水上方的蒸汽中（標準大氣壓），線圖顯示液柱長度 $L$ 隨時間 $t$ 的變化。她應以哪一個數值作為 $L_{100}$？',
    r'At $t=0$, a student puts an unmarked thermometer into the steam above boiling water (standard atmospheric pressure). The graph shows how the length $L$ of the column varies with time $t$. Which value should she take as $L_{100}$?',
    '20.0 cm', ['6.0 cm', '16.0 cm', '24.0 cm'], 'A',
    r'線圖最後變平，表示溫度計與蒸汽已達熱平衡，$L_{100}$ 是平坦部分的數值，即 20.0 cm。B 是起始長度；C 是仍在上升時的讀數；D 是軸的最大值。',
    r'The graph levels off, showing the thermometer has reached thermal equilibrium with the steam; $L_{100}$ is the value of the flat part, i.e. 20.0 cm. B is the initial length; C is a reading while still rising; D is the maximum of the axis.',
    fig_zh=g9, fig_en=g9e))

# E10 中：不同深度讀數不同
Q.append(mc(2,
    r'下圖中，一燒杯水放在電熱板上加熱，兩支相同的溫度計 P 和 Q 分別放在近水面及近杯底的位置，兩者讀數不同。下列哪一項正確？',
    r'In the figure, a beaker of water is heated on a hot plate. Two identical thermometers P and Q are placed near the water surface and near the bottom respectively, and their readings are different. Which of the following is correct?',
    ('Q 的讀數較高；攪拌水後兩者讀數會較接近', 'Q reads higher; after the water is stirred the two readings become closer'),
    [('P 的讀數較高；攪拌水後兩者讀數會較接近', 'P reads higher; after the water is stirred the two readings become closer'),
     ('Q 的讀數較高；把兩支溫度計放得更深可令讀數相同', 'Q reads higher; placing both thermometers deeper makes the readings the same'),
     ('P 的讀數較高；這是視差引致的', 'P reads higher; this is due to parallax error')], 'B',
    r'電熱板由杯底加熱，近杯底的水較熱，所以 Q 的讀數較高。攪拌令水溫均勻，兩支溫度計的讀數便會接近。讀數不同不是視差引致。',
    r'The hot plate heats the water from the bottom, so the water near the bottom is hotter and Q reads higher. Stirring makes the temperature uniform, so the readings become closer. The difference is not due to parallax.',
    **figs(fig_depth)))

# E11 中：探頭偏差（偏移）
z0, z1, disp = 1.5, 101.5, 37.5
v = (disp - z0) / (z1 - z0) * 100
Q.append(mc(2,
    r'一名學生檢查一個溫度探頭：放在熔化中的純冰中時顯示 1.5 °C，放在標準大氣壓下的蒸汽中時顯示 101.5 °C。假設顯示的數值隨溫度線性改變。當探頭顯示 37.5 °C 時，實際溫度是多少？',
    r'A student checks a temperature probe: it shows 1.5 °C in pure melting ice and 101.5 °C in steam at standard atmospheric pressure. Assume the displayed value varies linearly with temperature. When the probe shows 37.5 °C, what is the actual temperature?',
    C(v), [C(disp), C(disp + z0), C(disp / z1 * 100)], 'C',
    r'$\theta=\dfrac{37.5-1.5}{101.5-1.5}\times100=%s$。探頭每個讀數都多了 1.5 °C（偏移），減去即可。A：以為顯示正確；B：把 1.5 °C 加上；D：$\dfrac{37.5}{101.5}\times100$。' % C(v),
    r'$\theta=\dfrac{37.5-1.5}{101.5-1.5}\times100=%s$. Every reading is 1.5 °C too high (an offset), so subtract it. A: display assumed correct; B: 1.5 °C added; D: $\dfrac{37.5}{101.5}\times100$.' % C(v)))

# E12 難：探頭偏移及刻度偏差
z0, z1, disp = 1.0, 98.0, 50.5
v = (disp - z0) / (z1 - z0) * 100
Q.append(mc(3,
    r'一個數字溫度計放在熔化中的純冰中時顯示 1.0 °C，放在標準大氣壓下的蒸汽中時顯示 98.0 °C。假設顯示的數值隨溫度線性改變。一名學生用它量度一杯水，顯示 50.5 °C。水的實際溫度是多少？',
    r'A digital thermometer shows 1.0 °C in pure melting ice and 98.0 °C in steam at standard atmospheric pressure. Assume the displayed value varies linearly with temperature. A student uses it to measure a cup of water and it shows 50.5 °C. What is the actual temperature of the water?',
    C(v), [C(disp - z0), C(disp / z1 * 100), C(disp)], 'D',
    r'顯示值由 1.0 至 98.0（共 97.0 個單位）對應 0 °C 至 100 °C。$\theta=\dfrac{50.5-1.0}{98.0-1.0}\times100=%s$。A：只減去偏移 1.0 °C；B：$\dfrac{50.5}{98.0}\times100$，沒有減 1.0；C：以為顯示正確。' % C(v),
    r'Displayed values from 1.0 to 98.0 (97.0 units) correspond to 0 °C to 100 °C. $\theta=\dfrac{50.5-1.0}{98.0-1.0}\times100=%s$. A: only the offset 1.0 °C subtracted; B: $\dfrac{50.5}{98.0}\times100$, 1.0 not subtracted; C: display assumed correct.' % C(v)))

# E13 易：重複量度
Q.append(mc(1,
    r'一名學生在定標實驗中，每個固定點的液柱長度都量度三次並取平均值。這樣做的主要好處是甚麼？',
    r'In a calibration experiment, a student measures the length of the column three times at each fixed point and takes the mean. What is the main advantage of doing this?',
    ('減少隨機誤差', 'to reduce random errors'), [('消除視差', 'to eliminate parallax error'),
     ('令溫度計更快達至熱平衡', 'to let the thermometer reach thermal equilibrium faster'),
     ('消除尺的零誤差', 'to eliminate the zero error of the rule')], 'B',
    r'重複量度取平均可減少隨機誤差（每次讀數偶然偏高或偏低）。視差及零誤差若每次都相同，屬系統誤差，取平均不能消除；取平均亦不影響熱平衡所需時間。',
    r'Repeating and averaging reduces random errors (readings that are by chance a little high or low). Parallax or zero error that is the same every time is a systematic error and is not removed by averaging. Averaging does not affect the time needed for thermal equilibrium.'))

# E14 易：玻璃泡沒有完全浸入
Q.append(mc(1,
    r'一名學生量度一杯 70 °C 熱水的溫度時，只把溫度計玻璃泡的下半部浸入水中，上半部露在 25 °C 的空氣中。讀數會',
    r'When measuring the temperature of a cup of hot water at 70 °C, a student dips only the lower half of the bulb of the thermometer into the water; the upper half is in the air at 25 °C. The reading will be',
    ('低於 70 °C', 'below 70 °C'), [('高於 70 °C', 'above 70 °C'), ('等於 70 °C', 'equal to 70 °C'),
     ('等於 25 °C', 'equal to 25 °C')], 'D',
    r'露在空氣中的部分會散失熱量，玻璃泡內的液體溫度低於水溫，讀數低於 70 °C（但高於 25 °C）。整個玻璃泡應浸在水中。',
    r'The part in the air loses heat, so the liquid in the bulb is cooler than the water and the reading is below 70 °C (but above 25 °C). The whole bulb should be immersed in the water.'))

# E15 難：冰點時讀數太早
Q.append(mc(3,
    r'一名學生定冰點時，冰塊剛從冷凍庫取出（低於 0 °C），她在液柱停定前便記錄 $L_0$，所以 $L_0$ 比正確值短。汽點量得正確。之後她用 $\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C 計算 0 °C 至 100 °C 之間的溫度，計得的溫度會',
    r'When marking the ice point, a student uses ice straight from a freezer (below 0 °C) and records $L_0$ before the column becomes steady, so $L_0$ is shorter than the correct value. The steam point is measured correctly. She then calculates temperatures between 0 °C and 100 °C using $\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C. The calculated temperatures will be',
    ('偏高', 'too high'), [('偏低', 'too low'), ('正確', 'correct'),
     ('在 50 °C 以下偏低，50 °C 以上偏高', 'too low below 50 °C and too high above 50 °C')], 'A',
    r'$L_0$ 短了 $\delta$，分子與分母同時增加 $\delta$。因為分子 $a$ 小於分母 $b$，$\dfrac{a+\delta}{b+\delta}>\dfrac{a}{b}$，所以 0 °C 至 100 °C 之間計得的溫度全部偏高。',
    r'$L_0$ is too short by $\delta$, so both numerator and denominator increase by $\delta$. Since the numerator $a$ is smaller than the denominator $b$, $\dfrac{a+\delta}{b+\delta}>\dfrac{a}{b}$, so all calculated temperatures between 0 °C and 100 °C are too high.'))

# E16 中：探頭與玻璃溫度計反應
tt = [i for i in range(0, 61, 2)]
cp = [(t, 70 - 45 * math.exp(-t / 2.5)) for t in tt]
cg = [(t, 70 - 45 * math.exp(-t / 16)) for t in tt]
ex = r'\node[font=\footnotesize,fill=white,inner sep=1pt] at (1.2,4.15) {%s}; \node[font=\footnotesize,fill=white,inner sep=1pt] at (3.6,2.8) {%s};'
g16, _, _ = graph(LAB['zh']['t'], LAB['zh']['theta'], 0, 60, 12, [(i * 10, str(i * 10)) for i in range(7)], 0, 80, 8, [(i * 20, str(i * 20)) for i in range(5)],
                  cell=0.55, curves=[(cp, 'thick'), (cg, 'thick,dashed')])
g16e, _, _ = graph(LAB['en']['t'], LAB['en']['theta'], 0, 60, 12, [(i * 10, str(i * 10)) for i in range(7)], 0, 80, 8, [(i * 20, str(i * 20)) for i in range(5)],
                   cell=0.55, curves=[(cp, 'thick'), (cg, 'thick,dashed')])
g16 = g16.replace(END, ex % ('實線：探頭 X', '虛線：溫度計 Y') + END)
g16e = g16e.replace(END, ex % ('solid: probe X', 'dashed: thermometer Y') + END)
Q.append(mc(2,
    r'在 $t=0$ 時，一名學生把溫度探頭 X 和一支玻璃液體溫度計 Y（兩者原本都是 25 °C）同時放進一大杯保持在 70 °C 的水中。線圖顯示兩者讀數 $\theta$ 隨時間 $t$ 的變化。下列哪一項是 Y 需要較長時間才達至 70 °C 的最可能原因？',
    r'At $t=0$, a student puts a temperature probe X and a liquid-in-glass thermometer Y (both initially at 25 °C) into a large beaker of water kept at 70 °C. The graph shows how their readings $\theta$ vary with time $t$. Which of the following is the most likely reason why Y takes longer to reach 70 °C?',
    ('Y 的玻璃壁較厚、玻璃泡較大，需要吸收較多熱量才達至熱平衡', 'Y has a thicker glass wall and a larger bulb, so it must absorb more heat to reach thermal equilibrium'),
    [('Y 的量程較大', 'Y has a larger range'), ('Y 的讀數有視差', 'Y has parallax error'),
     ('Y 的刻度較密', 'Y has more closely spaced scale marks')], 'C',
    r'玻璃導熱差，玻璃泡大、玻璃壁厚的溫度計需較多熱量和較長時間才與水達至熱平衡。量程、視差及刻度疏密都不影響反應快慢。兩者最終都讀 70 °C。',
    r'Glass is a poor conductor; a thermometer with a large bulb and thick glass needs more heat and more time to reach thermal equilibrium with the water. Range, parallax and scale spacing do not affect how fast it responds. Both finally read 70 °C.',
    fig_zh=g16, fig_en=g16e))

# E17 易：不需要的儀器
Q.append(mc(1,
    r'一名學生要用碎冰為一支溫度計定冰點。下列哪一項儀器**不需要**？',
    r'A student is going to mark the ice point of a thermometer using crushed ice. Which of the following is NOT needed?',
    ('本生燈', 'Bunsen burner'), [('漏斗', 'funnel'), ('燒杯', 'beaker'), ('純冰', 'pure ice')], 'D',
    r'定冰點用純冰放在漏斗中，燒杯承接熔化的水。不需加熱，本生燈只在定汽點時用。',
    r'For the ice point, pure ice is put in a funnel and a beaker collects the melted water. No heating is needed; a Bunsen burner is only used for the steam point.'))
Q[-1]['zh'] = Q[-1]['zh'].replace('**不需要**', '「不需要」')

# E18 易：等水沸騰一段時間
Q.append(mc(1,
    r'一名學生定汽點時，水剛開始沸騰便立即記錄液柱長度。以下哪一項是較好的做法？',
    r'When marking the steam point, a student records the length of the column as soon as the water starts to boil. Which of the following is a better practice?',
    ('讓水沸騰一段時間，待液柱停止移動才記錄', 'Let the water boil for some time and record only after the column stops moving'),
    [('改為把玻璃泡浸入沸水中', 'Dip the bulb into the boiling water instead'),
     ('在水沸騰前便記錄', 'Record before the water boils'),
     ('記錄後立即把溫度計拿出空氣中再讀一次', 'Take the thermometer out into the air immediately after recording and read again')], 'C',
    r'水剛沸騰時，玻璃泡周圍的蒸汽及溫度計未必已達 100 °C，應讓水沸騰一段時間，待液柱停定（熱平衡）才記錄。玻璃泡應留在蒸汽中；拿出空氣中讀數會偏低。',
    r'When the water has just started boiling, the steam around the bulb and the thermometer may not yet be at 100 °C. Let it boil for some time and record when the column is steady (thermal equilibrium). The bulb should stay in the steam; reading in the air gives a lower value.'))

# E19 中：最佳擬合線求 L0
pts19 = [(10, 4.6), (30, 8.2), (50, 11.4), (70, 14.6), (90, 18.0)]
# 擬合：最小二乘
n = len(pts19)
mx = sum(p[0] for p in pts19) / n
my = sum(p[1] for p in pts19) / n
kk = sum((p[0] - mx) * (p[1] - my) for p in pts19) / sum((p[0] - mx) ** 2 for p in pts19)
bb = my - kk * mx
line = [(0, bb), (100, bb + kk * 100)]
g19, _, _ = graph(LAB['zh']['thx'], LAB['zh']['Lth'], 0, 100, 10, [(i * 20, str(i * 20)) for i in range(6)], 0, 24, 12, [(i * 4, str(i * 4)) for i in range(7)], curves=[(line, 'thick')], pts=pts19)
g19e, _, _ = graph(LAB['en']['thx'], LAB['en']['Lth'], 0, 100, 10, [(i * 20, str(i * 20)) for i in range(6)], 0, 24, 12, [(i * 4, str(i * 4)) for i in range(7)], curves=[(line, 'thick')], pts=pts19)
assert abs(bb - 3.0) < 0.06, bb
Q.append(mc(2,
    r'一名學生用準確的溫度計在五個溫度量度一支液柱溫度計的液柱長度 $L$，並在方格紙上畫出數據點及最佳擬合直線（如圖）。由直線求得 0 °C 時的液柱長度 $L_0$ 是多少？',
    r'A student measures the length $L$ of the column of a liquid-in-glass thermometer at five temperatures using an accurate thermometer, and plots the data points and the best-fit straight line on graph paper (see the figure). From the line, what is the length $L_0$ of the column at 0 °C?',
    '3.0 cm', ['0 cm', '4.6 cm', '4.0 cm'], 'D',
    r'把最佳擬合直線延伸至 $\theta=0$，在 $L$ 軸的截距約為 3.0 cm。A：誤以為直線通過原點；B：用了第一個數據點（10 °C）；C：讀錯方格（每小格代表 2 cm）。',
    r'Extending the best-fit line to $\theta=0$, the intercept on the $L$-axis is about 3.0 cm. A: line wrongly assumed to pass through the origin; B: the first data point (10 °C) used; C: grid misread (each small square is 2 cm).',
    fig_zh=g19, fig_en=g19e))

# E20 中：由最佳擬合線求溫度
b0, slope, L = 2.6, 0.168, 11.0
v = (L - b0) / slope
Q.append(mc(2,
    r'一名學生用數據點畫出某液柱溫度計的 $L$–$\theta$ 最佳擬合直線，求得 $L$ 軸截距為 2.6 cm，斜率為 0.168 cm °C$^{-1}$。把溫度計放進一杯水，液柱長 11.0 cm。水的溫度是多少？',
    r'A student draws the best-fit straight line of $L$ against $\theta$ for a liquid-in-glass thermometer from data points. The intercept on the $L$-axis is 2.6 cm and the slope is 0.168 cm °C$^{-1}$. The thermometer is put into a cup of water and the column is 11.0 cm long. What is the temperature of the water?',
    C(v), [C(L / slope), C((L - b0) * slope * 100), C(L * slope + b0)], 'A',
    r'$L=2.6+0.168\theta$，$\theta=\dfrac{11.0-2.6}{0.168}=%s$。B：沒有減截距；C、D：把斜率乘上而不是除。' % C(v),
    r'$L=2.6+0.168\theta$, so $\theta=\dfrac{11.0-2.6}{0.168}=%s$. B: intercept not subtracted; C, D: multiplied by the slope instead of dividing.' % C(v)))

# E21 難：溫度計吸熱
Q.append(mc(3,
    r'一名學生把一支在室溫（25 °C）的大玻璃泡溫度計放進一小杯約 80 °C 的熱水（約 10 cm³）中，讀數穩定時比熱水原本的溫度低。考慮以下敘述：\\(1) 溫度計從水吸收熱量，令水的溫度下降。\\(2) 改用感應部分細小的熱電偶溫度計，可減少這誤差。\\(3) 等待更長時間才讀數，便可消除這誤差。\\以上哪些敘述是正確的？',
    r'A student puts a large-bulb thermometer at room temperature (25 °C) into a small cup of hot water at about 80 °C (about 10 cm³). The steady reading is lower than the original temperature of the hot water. Consider the following statements:\\(1) The thermometer absorbs heat from the water, so the water temperature falls.\\(2) Using a thermocouple thermometer with a very small sensing junction would reduce this error.\\(3) Waiting longer before reading would remove this error.\\Which of the above statements are correct?',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 正確：溫度計吸熱，水少，水溫明顯下降。(2) 正確：感應部分細小，吸熱極少。(3) 錯誤：水溫已因溫度計吸熱而下降，等待更長時間只會令水再散熱冷卻，不能回到原本的溫度。',
    r'(1) Correct: the thermometer absorbs heat and with so little water the temperature falls noticeably. (2) Correct: a tiny junction absorbs very little heat. (3) Wrong: the water has already cooled because of the thermometer; waiting longer only lets it lose more heat and it cannot return to the original temperature.'))

# E22 中：冰全部熔化
Q.append(mc(2,
    r'一名學生在一間溫暖的實驗室中定冰點。她把溫度計放進一燒杯冰水混合物中，但過了很長時間才讀數，那時杯中的冰已全部熔化。她量得的「$L_0$」會',
    r'A student marks the ice point in a warm laboratory. She puts the thermometer into a beaker of ice-water mixture but reads it only after a long time, when all the ice has melted. The "$L_0$" she measures will be',
    ('偏長，因為水溫已升至高於 0 °C', 'too long, because the water has warmed above 0 °C'),
    [('偏短，因為水溫已降至低於 0 °C', 'too short, because the water has cooled below 0 °C'),
     ('正確，因為冰水的溫度一定是 0 °C', 'correct, because ice water is always at 0 °C'),
     ('正確，因為她等了很長時間，已達熱平衡', 'correct, because she waited long enough for thermal equilibrium')], 'B',
    r'只有冰與水同時存在（冰正在熔化）時溫度才保持 0 °C。冰全部熔化後，水從暖空氣吸熱，溫度升至高於 0 °C，液柱偏長。',
    r'The temperature stays at 0 °C only while ice and water coexist (ice is melting). After all the ice has melted, the water gains heat from the warm air and rises above 0 °C, so the column is too long.'))

# E23 中：L–t 圖：冰點平坦後上升
tt = [i * 5 for i in range(0, 37)]
def Lf(t):
    if t <= 60:
        return 3.0 + 5.4 * math.exp(-t / 14)
    if t <= 120:
        return 3.0 + 5.4 * math.exp(-t / 14)
    return 3.0 + 5.4 * math.exp(-t / 14) + 0.022 * (t - 120)
c23 = [(t, Lf(t)) for t in tt]
g23, _, _ = graph(LAB['zh']['t'], LAB['zh']['Lt'], 0, 180, 12, [(i * 30, str(i * 30)) for i in range(7)], 0, 10, 10, [(i * 2, str(i * 2)) for i in range(6)], curves=[(c23, 'thick')])
g23e, _, _ = graph(LAB['en']['t'], LAB['en']['Lt'], 0, 180, 12, [(i * 30, str(i * 30)) for i in range(7)], 0, 10, 10, [(i * 2, str(i * 2)) for i in range(6)], curves=[(c23, 'thick')])
Q.append(mc(2,
    r'一名學生在 $t=0$ 時把一支未刻度的溫度計放進一小燒杯冰水混合物中（實驗室溫暖），線圖顯示液柱長度 $L$ 隨時間 $t$ 的變化。約在 $t=120$ s 後 $L$ 開始上升。下列哪一項正確？',
    r'At $t=0$, a student puts an unmarked thermometer into a small beaker of ice-water mixture (the laboratory is warm). The graph shows how the length $L$ of the column varies with time $t$. After about $t=120$ s, $L$ starts to rise. Which of the following is correct?',
    ('$L_0=3.0$ cm；120 s 後 $L$ 上升是因為冰已全部熔化', '$L_0=3.0$ cm; $L$ rises after 120 s because all the ice has melted'),
    [('$L_0=8.4$ cm；120 s 後 $L$ 上升是因為冰已全部熔化', '$L_0=8.4$ cm; $L$ rises after 120 s because all the ice has melted'),
     ('$L_0=3.0$ cm；120 s 後 $L$ 上升是因為溫度計仍未達熱平衡', '$L_0=3.0$ cm; $L$ rises after 120 s because the thermometer has not yet reached thermal equilibrium'),
     ('$L_0$ 應取 180 s 時的讀數，因為那時等待時間最長', '$L_0$ should be the reading at 180 s, because the waiting time is the longest')], 'D',
    r'約 60 s 至 120 s 間 $L$ 保持 3.0 cm，表示溫度計與熔化中的冰達至熱平衡，$L_0=3.0$ cm。120 s 後冰已全部熔化，水從暖空氣吸熱升溫，$L$ 上升。8.4 cm 是起始讀數；180 s 時已不是 0 °C。',
    r'From about 60 s to 120 s, $L$ stays at 3.0 cm, showing equilibrium with melting ice, so $L_0=3.0$ cm. After 120 s all the ice has melted and the water gains heat from the warm air, so $L$ rises. 8.4 cm is the initial reading; at 180 s the water is no longer at 0 °C.',
    fig_zh=g23, fig_en=g23e))

# E24 中：數字溫度計校驗百分誤差
rdg = 98.8
pe = (100 - rdg) / 100 * 100
Q.append(mc(2,
    r'一名學生把一支溫度計放在標準大氣壓下沸水上方的蒸汽中，讀數穩定在 98.8 °C。這支溫度計在汽點的百分誤差是多少？',
    r'A student places a thermometer in the steam above boiling water at standard atmospheric pressure. The steady reading is 98.8 °C. What is the percentage error of the thermometer at the steam point?',
    sf(pe, 2) + r'\%', [sf(pe / 100, 2) + r'\%', sf((100 - rdg) / rdg * 100, 3) + r'\%', sf(pe * 10, 2) + r'\%'], 'C',
    r'百分誤差 $=\dfrac{|98.8-100|}{100}\times100\%%=%s\%%$。A：沒有乘 100\%%；B：以量得值 98.8 作分母；D：小數點錯位。' % sf(pe, 2),
    r'Percentage error $=\dfrac{|98.8-100|}{100}\times100\%%=%s\%%$. A: not multiplied by 100\%%; B: the measured value 98.8 used as the denominator; D: decimal point misplaced.' % sf(pe, 2)))

# E25 難：低氣壓地點汽點修正
bp = 98.2
L0, Lb = 2.8, 20.5
kk = (Lb - L0) / bp
L100 = L0 + kk * 100
Q.append(mc(3,
    r'一名學生在一個氣壓較低的地方做定標實驗。她從氣壓計讀數查得當地水的沸點為 98.2 °C。她量得冰點時液柱長 2.8 cm，在當地沸水上方的蒸汽中液柱長 20.5 cm。假設液柱長度隨溫度線性改變，在 100 °C 時液柱應有多長？',
    r'A student carries out a calibration experiment at a place where the air pressure is low. From the barometer reading she finds that water boils at 98.2 °C there. She finds the column is 2.8 cm long at the ice point and 20.5 cm long in the steam above the boiling water there. Assuming the length varies linearly with temperature, how long should the column be at 100 °C?',
    sf(L100, 3) + ' cm', [sf(Lb, 3) + ' cm', sf(Lb * 100 / bp, 3) + ' cm', sf(Lb + 1.8, 3) + ' cm'], 'A',
    r'每 1 °C 液柱增長 $\dfrac{20.5-2.8}{98.2}=%s$ cm。$L_{100}=2.8+%s\times100=%s$ cm。B：把當地沸點當作 100 °C；C：$20.5\times\dfrac{100}{98.2}$，沒有先減 $L_0$；D：把 1.8 °C 當作 1.8 cm。' % (sf(kk, 3), sf(kk, 3), sf(L100, 3)),
    r'The column grows by $\dfrac{20.5-2.8}{98.2}=%s$ cm per °C. $L_{100}=2.8+%s\times100=%s$ cm. B: the local boiling point taken as 100 °C; C: $20.5\times\dfrac{100}{98.2}$ without first subtracting $L_0$; D: 1.8 °C taken as 1.8 cm.' % (sf(kk, 3), sf(kk, 3), sf(L100, 3))))

# =====================================================================
# 固定點與定標（fix）SQ 15
# =====================================================================
T = 'fix'

# FS1 易：冰點裝置
L0, L1, L = 2.8, 20.3, 9.8
v = th(L0, L1, L)
Q.append(sq(1,
    r'圖 1 顯示一名學生為一支未刻度的液柱溫度計定冰點的裝置。',
    r'Figure 1 shows the set-up used by a student to mark the ice point of an unmarked liquid-in-glass thermometer.',
    [P(1, 2, r'為甚麼要用純冰，而不用加了鹽的冰？', r'Why should pure ice, not ice with salt, be used?',
       r'雜質（鹽）會令冰的熔點低於 0 °C。', r'Impurities (salt) lower the melting point of ice below 0 °C.', '1'),
     P(1, 2, r'漏斗下面的燒杯有甚麼作用？', r'What is the purpose of the beaker under the funnel?',
       r'承接熔化的水，讓水流走，令玻璃泡四周保持是熔化中的冰（0 °C）。', r'To collect the melted water so that it drains away and the bulb stays surrounded by melting ice (0 °C).', '1'),
     P(2, 3, r'她量得冰點時液柱長 2.8 cm，汽點時液柱長 20.3 cm。把溫度計放進一杯水，液柱長 9.8 cm。求水的溫度。',
       r'She finds that the column is 2.8 cm long at the ice point and 20.3 cm long at the steam point. When the thermometer is put into a cup of water, the column is 9.8 cm long. Find the temperature of the water.',
       r'$\theta=\dfrac{9.8-2.8}{20.3-2.8}\times100$ °C (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{9.8-2.8}{20.3-2.8}\times100$ °C (1M) $=%s$ (1A)' % C(v), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_funnel)))

# FS2 中：沸點器
Q.append(sq(2,
    r'圖 1 顯示一名學生用來定汽點的裝置。實驗在標準大氣壓下進行。',
    r'Figure 1 shows the apparatus used by a student to mark the steam point. The experiment is carried out at standard atmospheric pressure.',
    [P(1, 2, r'為甚麼玻璃泡放在水面上方的蒸汽中，而不浸在沸水中？', r'Why is the bulb placed in the steam above the water instead of in the boiling water?',
       r'水中的雜質可令沸水溫度高於 100 °C／杯底的水可能過熱；蒸汽溫度只取決於氣壓。', r'Impurities may make the boiling water hotter than 100 °C / water near the bottom may be superheated; the steam temperature depends only on the pressure.', '1'),
     P(1, 2, r'說明蒸汽出口的作用。', r'State the purpose of the steam outlet.',
       r'令容器內的氣壓保持等於大氣壓（否則氣壓上升，沸點高於 100 °C）。', r'To keep the pressure inside equal to atmospheric pressure (otherwise the pressure rises and the boiling point is above 100 °C).', '1'),
     P(1, 2, r'她應在甚麼時候才在液柱頂刻上「100 °C」？', r'When should she mark "100 °C" at the top of the column?',
       r'水沸騰一段時間後，液柱停止移動時。', r'After the water has boiled for some time, when the column stops moving.', '1'),
     P(2, 3, r'若實驗改在氣壓低於標準大氣壓的地方進行，她刻的「100 °C」記號會比正確位置高還是低？解釋你的答案。',
       r'If the experiment were carried out where the pressure is below standard atmospheric pressure, would her "100 °C" mark be higher or lower than the correct position? Explain your answer.',
       r'氣壓較低，水的沸點（蒸汽溫度）低於 100 °C (1)；液體膨脹較少，液柱較短，記號偏低 (1)。', r'At lower pressure the boiling point (steam temperature) is below 100 °C (1); the liquid expands less and the column is shorter, so the mark is lower (1).', '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_steam)))

# FS3 中：尺讀數
L0, L1, L = 3.0, 21.0, 12.5
v = th(L0, L1, L)
pos30 = L0 + 0.30 * (L1 - L0)
fz = fig_ruler('zh', [(L0, '冰點時液柱頂'), (L1, '汽點時液柱頂'), (L, '在溫水中時液柱頂')])
fe = fig_ruler('en', [(L0, 'column top at ice point'), (L1, 'column top at steam point'), (L, 'column top in warm water')])
Q.append(sq(2,
    r'一名學生把一支未刻度的溫度計放在一把直尺旁，尺的 0 cm 對準玻璃泡頂。圖 1 顯示液柱頂在冰點、汽點及放在一杯溫水中時的位置（溫度計畫出的是在溫水中的情況）。',
    r'A student places an unmarked thermometer beside a rule with the 0 cm mark level with the top of the bulb. Figure 1 shows the positions of the top of the column at the ice point, at the steam point and in a cup of warm water (the thermometer is drawn as in the warm water).',
    [P(2, 2, r'由圖 1 讀出 $L_0$ 及 $L_{100}$。', r'Read $L_0$ and $L_{100}$ from Figure 1.',
       r'$L_0=3.0$ cm (1)，$L_{100}=21.0$ cm (1)', r'$L_0=3.0$ cm (1), $L_{100}=21.0$ cm (1)', '1+1'),
     P(2, 3, r'求溫水的溫度。', r'Find the temperature of the warm water.',
       r'$\theta=\dfrac{12.5-3.0}{21.0-3.0}\times100$ °C (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{12.5-3.0}{21.0-3.0}\times100$ °C (1M) $=%s$ (1A)' % C(v), '1M+1A'),
     P(2, 3, r'她要在溫度計上刻上 30 °C 的記號。記號應在泡頂以上多少 cm？', r'She wants to make a 30 °C mark on the thermometer. How far above the top of the bulb should the mark be?',
       r'$L=3.0+\dfrac{30}{100}(21.0-3.0)$ (1M) $=%s$ cm (1A)' % sf(pos30, 3), r'$L=3.0+\dfrac{30}{100}(21.0-3.0)$ (1M) $=%s$ cm (1A)' % sf(pos30, 3), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=fz, fig_en=fe))

# FS4 中：冰點數據表
Ls = [9.2, 6.0, 4.4, 4.1, 4.1, 4.1]
L0, L1, L = 4.1, 23.3, 17.5
v = th(L0, L1, L)
tb = lambda h1, h2: table([(h1, ['0', '20', '40', '60', '80', '100']), (h2, ['%.1f' % x for x in Ls])], cw=0.95, hw=2.4)
Q.append(sq(2,
    r'一名學生把一支液柱溫度計由室溫放進熔化中的純冰，每 20 s 記錄液柱長度 $L$，結果如下表。',
    r'A student transfers a liquid-in-glass thermometer from room temperature into pure melting ice and records the length $L$ of the column every 20 s, as shown in the table.',
    [P(2, 2, r'她應以哪一個數值作 $L_0$？解釋你的答案。', r'Which value should she take as $L_0$? Explain your answer.',
       r'4.1 cm (1)；讀數不再改變，表示溫度計已與冰達至熱平衡 (1)。', r'4.1 cm (1); the reading no longer changes, showing the thermometer is in thermal equilibrium with the ice (1).', '1+1'),
     P(2, 3, r'她在汽點量得 $L_{100}=23.3$ cm。把溫度計放進一杯熱飲料，液柱停定時 $L=17.5$ cm。求飲料的溫度。',
       r'She finds $L_{100}=23.3$ cm at the steam point. When the thermometer is put into a hot drink, $L=17.5$ cm after the column stops moving. Find the temperature of the drink.',
       r'$\theta=\dfrac{17.5-4.1}{23.3-4.1}\times100$ °C (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{17.5-4.1}{23.3-4.1}\times100$ °C (1M) $=%s$ (1A)' % C(v), '1M+1A'),
     P(1, 2, r'若她在液柱仍在上升時便讀數，計得的飲料溫度會偏高還是偏低？', r'If she read the column while it was still rising, would the calculated temperature of the drink be too high or too low?',
       r'偏低。', r'Too low.', '1')],
    fig_zh=tb('時間 / s', '$L$ / cm'), fig_en=tb('time / s', '$L$ / cm')))

# FS5 難：高山汽點
bp, rd = 96.5, 60.0
v = rd * bp / 100
Q.append(sq(3,
    r'一名學生在一個高山營地為一支未刻度的溫度計定標。冰點刻得正確。當地水在 96.5 °C 沸騰，但她把沸水上方蒸汽中的液柱位置刻作「100 °C」，再把兩個記號之間分成 100 等分。',
    r'A student calibrates an unmarked thermometer at a mountain camp. The ice point is marked correctly. Water there boils at 96.5 °C, but she marks the position of the column in the steam above the boiling water as "100 °C" and divides the space between the two marks into 100 equal divisions.',
    [P(1, 2, r'為甚麼營地的水在低於 100 °C 時沸騰？', r'Why does water boil below 100 °C at the camp?',
       r'高山上的氣壓低於標準大氣壓。', r'The air pressure on the mountain is lower than standard atmospheric pressure.', '1'),
     P(2, 3, r'她回到學校，用這支溫度計量度一杯水，讀數為 60.0 °C。求水的實際溫度。', r'Back at school, she uses this thermometer to measure a cup of water and it reads 60.0 °C. Find the actual temperature of the water.',
       r'每一「度」代表 $\dfrac{96.5}{100}=0.965$ °C (1M)；實際溫度 $=60.0\times0.965=%s$ (1A)' % C(v), r'Each "degree" is $\dfrac{96.5}{100}=0.965$ °C (1M); actual temperature $=60.0\times0.965=%s$ (1A)' % C(v), '1M+1A'),
     P(1, 2, r'這支溫度計量度 0 °C 以上的溫度時，讀數偏高還是偏低？', r'For temperatures above 0 °C, are the readings of this thermometer too high or too low?',
       r'偏高。', r'Too high.', '1'),
     P(1, 2, r'提出一個方法，令她在營地也可以正確地刻上 100 °C 的記號。', r'Suggest a way in which she could mark 100 °C correctly even at the camp.',
       r'把該位置刻作「96.5 °C」，再按比例向上延伸，找出 100 °C 的位置。', r'Mark that position as "96.5 °C" and extend the scale in proportion to locate 100 °C.', '1')]))

# FS6 易：電阻溫度計
R0, R1 = 46.0, 64.4
R = 52.9
v = th(R0, R1, R)
R75 = R0 + 0.75 * (R1 - R0)
tb = lambda h1, h2, a, b: table([(h1, [a, b]), (h2, ['46.0', '64.4'])], cw=2.6, hw=2.8)
Q.append(sq(1,
    r'一名學生用一個鉑線圈和電阻表製成電阻溫度計。下表是她在兩個固定點量得的電阻 $R$。假設 $R$ 隨溫度線性改變。',
    r'A student makes a resistance thermometer from a platinum coil and an ohmmeter. The table shows the resistance $R$ she measures at the two fixed points. Assume $R$ varies linearly with temperature.',
    [P(2, 3, r'把線圈放進一杯水，$R=52.9\ \Omega$。求水的溫度。', r'When the coil is put into a cup of water, $R=52.9\ \Omega$. Find the temperature of the water.',
       r'$\theta=\dfrac{52.9-46.0}{64.4-46.0}\times100$ °C (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{52.9-46.0}{64.4-46.0}\times100$ °C (1M) $=%s$ (1A)' % C(v), '1M+1A'),
     P(2, 3, r'求 75 °C 時線圈的電阻。', r'Find the resistance of the coil at 75 °C.',
       r'$R=46.0+0.75\times(64.4-46.0)$ (1M) $=%s\ \Omega$ (1A)' % sf(R75, 3), r'$R=46.0+0.75\times(64.4-46.0)$ (1M) $=%s\ \Omega$ (1A)' % sf(R75, 3), '1M+1A')],
    fig_zh=tb('固定點', r'$R$ / $\Omega$', '冰點', '汽點'), fig_en=tb('fixed point', r'$R$ / $\Omega$', 'ice point', 'steam point')))

# FS7 中：數據記錄器電壓
V0, V1, V = 0.300, 1.100, 0.756
v = th(V0, V1, V)
Q.append(sq(2,
    r'一名學生把一個溫度感應器接到數據記錄器。感應器在熔化中的純冰中輸出 0.300 V，在標準大氣壓下的蒸汽中輸出 1.100 V。假設輸出電壓隨溫度線性改變。',
    r'A student connects a temperature sensor to a data logger. The sensor gives 0.300 V in pure melting ice and 1.100 V in steam at standard atmospheric pressure. Assume the output voltage varies linearly with temperature.',
    [P(2, 3, r'感應器放在一杯湯中時輸出 0.756 V。求湯的溫度。', r'When the sensor is in a bowl of soup, the output is 0.756 V. Find the temperature of the soup.',
       r'$\theta=\dfrac{0.756-0.300}{1.100-0.300}\times100$ °C (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{0.756-0.300}{1.100-0.300}\times100$ °C (1M) $=%s$ (1A)' % C(v), '1M+1A'),
     P(1, 2, r'為甚麼在每個固定點都要等數據記錄器的讀數穩定才記錄？', r'Why must she wait for the data logger reading to become steady at each fixed point before recording?',
       r'讓感應器與冰／蒸汽達至熱平衡。', r'To let the sensor reach thermal equilibrium with the ice / steam.', '1'),
     P(2, 2, r'她把感應器浸入一壺正在猛烈沸騰的自來水中，輸出 1.106 V。提出兩個可能令讀數高於 1.100 V 的原因。', r'She dips the sensor into a kettle of tap water that is boiling vigorously and the output is 1.106 V. Suggest two possible reasons why the reading is higher than 1.100 V.',
       r'自來水含雜質，沸點高於 100 °C (1)；感應器接觸壺底／發熱線圈，或壺內氣壓高於大氣壓 (1)。', r'Tap water contains impurities that raise the boiling point above 100 °C (1); the sensor touches the bottom / heating element, or the pressure inside the kettle is above atmospheric (1).', '1+1')]))

# FS8 中：刻度設計
L0, L1 = 1.5, 19.5
per = (L1 - L0) / 100
p37 = L0 + 37 * per
tmax = (22.2 - L0) / per
Q.append(sq(2,
    r'一名學生量得一支未刻度溫度計在冰點時液柱長 1.5 cm，在汽點時液柱長 19.5 cm（由泡頂量起）。她要在溫度計上刻上攝氏刻度。',
    r'A student finds that the column of an unmarked thermometer is 1.5 cm long at the ice point and 19.5 cm long at the steam point (measured from the top of the bulb). She is going to mark a Celsius scale on the thermometer.',
    [P(1, 2, r'每 1 °C 對應液柱長度改變多少？', r'What change in length of the column corresponds to 1 °C?',
       r'$\dfrac{19.5-1.5}{100}=%s$ cm' % sf(per, 2), r'$\dfrac{19.5-1.5}{100}=%s$ cm' % sf(per, 2), '1A'),
     P(2, 3, r'人體溫度 37 °C 的記號應刻在泡頂以上多少 cm？', r'How far above the top of the bulb should the mark for body temperature, 37 °C, be?',
       r'$L=1.5+37\times0.18$ (1M) $=%s$ cm (1A)' % sf(p37, 3), r'$L=1.5+37\times0.18$ (1M) $=%s$ cm (1A)' % sf(p37, 3), '1M+1A'),
     P(2, 3, r'毛細管頂在泡頂以上 22.2 cm。這支溫度計最高可量度多少溫度？', r'The top of the capillary tube is 22.2 cm above the top of the bulb. What is the highest temperature this thermometer can measure?',
       r'$\theta=\dfrac{22.2-1.5}{0.18}$ (1M) $=%s$ (1A)' % C(tmax, 0), r'$\theta=\dfrac{22.2-1.5}{0.18}$ (1M) $=%s$ (1A)' % C(tmax, 0), '1M+1A')]))

# FS9 難：冰鹽混合物
low = -3.0
rd = 40.0
v = low + rd * (100 - low) / 100
Q.append(sq(3,
    r'一名學生不知道冰中混有鹽，冰鹽混合物的溫度其實是 $-3.0$ °C，她卻把液柱位置刻作「0 °C」。汽點刻得正確，兩記號之間分成 100 等分。',
    r'A student does not know that the ice she uses contains salt. The ice-salt mixture is actually at $-3.0$ °C, but she marks the column position as "0 °C". The steam point is marked correctly and the space between the marks is divided into 100 equal divisions.',
    [P(1, 2, r'為甚麼冰中混有鹽會令冰點刻錯？', r'Why does salt in the ice make the ice point marked wrongly?',
       r'鹽（雜質）令冰的熔點低於 0 °C。', r'Salt (impurity) lowers the melting point of ice below 0 °C.', '1'),
     P(3, 4, r'用這支溫度計量度一杯水，讀數為 40.0 °C。求水的實際溫度。', r'The thermometer reads 40.0 °C in a cup of water. Find the actual temperature of the water.',
       r'100 格代表 $100-(-3.0)=103.0$ °C，每格 1.03 °C (1M)；實際溫度 $=-3.0+40.0\times1.03$ (1M) $=%s$ (1A)' % C(v),
       r'100 divisions cover $100-(-3.0)=103.0$ °C, i.e. 1.03 °C each (1M); actual temperature $=-3.0+40.0\times1.03$ (1M) $=%s$ (1A)' % C(v), '1M+1M+1A'),
     P(1, 2, r'在甚麼實際溫度時，這支溫度計的讀數正確？', r'At what actual temperature is the reading of this thermometer correct?',
       r'100 °C。', r'100 °C.', '1')]))

# FS10 中：定容氣體溫度計
p0, p1, p = 92.0, 125.6, 113.5
v = th(p0, p1, p)
pm = p0 + (-20) / 100 * (p1 - p0)
tb = lambda h1, h2, a, b: table([(h1, [a, b]), (h2, ['92.0', '125.6'])], cw=2.6, hw=2.8)
Q.append(sq(2,
    r'一名學生用定容氣體溫度計做實驗，下表是氣體在兩個固定點的壓強 $p$。假設 $p$ 隨溫度線性改變。',
    r'A student does an experiment with a constant-volume gas thermometer. The table shows the gas pressure $p$ at the two fixed points. Assume $p$ varies linearly with temperature.',
    [P(2, 3, r'把氣泡放進一個油浴，$p=113.5$ kPa。求油浴的溫度。', r'When the gas bulb is put into an oil bath, $p=113.5$ kPa. Find the temperature of the oil bath.',
       r'$\theta=\dfrac{113.5-92.0}{125.6-92.0}\times100$ °C (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{113.5-92.0}{125.6-92.0}\times100$ °C (1M) $=%s$ (1A)' % C(v), '1M+1A'),
     P(2, 3, r'求 $-20$ °C 時氣體的壓強。', r'Find the gas pressure at $-20$ °C.',
       r'$p=92.0+\dfrac{-20}{100}(125.6-92.0)$ (1M) $=%s$ kPa (1A)' % sf(pm, 3), r'$p=92.0+\dfrac{-20}{100}(125.6-92.0)$ (1M) $=%s$ kPa (1A)' % sf(pm, 3), '1M+1A')],
    fig_zh=tb('固定點', '$p$ / kPa', '冰點', '汽點'), fig_en=tb('fixed point', '$p$ / kPa', 'ice point', 'steam point')))

# FS11 易：熱電偶
e1, e = 4.25, 2.89
v = e / e1 * 100
Q.append(sq(1,
    r'一名學生用熱電偶量度溫度。冷接點一直放在熔化中的冰中，熱接點放在熔化中的冰時電動勢為 0 mV，放在標準大氣壓下的蒸汽中時電動勢為 4.25 mV。假設電動勢隨熱接點的溫度線性改變。',
    r'A student uses a thermocouple to measure temperature. The cold junction is always kept in melting ice. The e.m.f. is 0 mV when the hot junction is in melting ice and 4.25 mV when it is in steam at standard atmospheric pressure. Assume the e.m.f. varies linearly with the temperature of the hot junction.',
    [P(1, 2, r'為甚麼冷接點要一直放在熔化中的冰中？', r'Why is the cold junction always kept in melting ice?',
       r'令冷接點的溫度保持在固定的 0 °C（電動勢取決於兩接點的溫差）。', r'To keep the cold junction at a fixed temperature of 0 °C (the e.m.f. depends on the temperature difference between the junctions).', '1'),
     P(2, 3, r'熱接點放在一杯水中時電動勢為 2.89 mV。求水的溫度。', r'When the hot junction is in a cup of water, the e.m.f. is 2.89 mV. Find the temperature of the water.',
       r'$\theta=\dfrac{2.89-0}{4.25-0}\times100$ °C (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{2.89-0}{4.25-0}\times100$ °C (1M) $=%s$ (1A)' % C(v), '1M+1A')]))

# FS12 中：以準確溫度計兩點定標
t1, l1, t2, l2 = 25.0, 7.3, 65.0, 14.5
k = (l2 - l1) / (t2 - t1)
L0 = l1 - k * t1
L100 = L0 + 100 * k
tb = lambda h1, h2: table([(h1, ['25.0', '65.0']), (h2, ['7.3', '14.5'])], cw=1.6, hw=4.2)
Q.append(sq(2,
    r'一名學生沒有冰及沸水，改用一支準確的溫度計在兩個水浴中量度一支液柱溫度計的液柱長度 $L$，結果如下表。假設 $L$ 隨溫度線性改變。',
    r'Without ice or boiling water, a student uses an accurate thermometer to measure the length $L$ of the column of a liquid-in-glass thermometer in two water baths, as shown in the table. Assume $L$ varies linearly with temperature.',
    [P(1, 2, r'求每 1 °C 液柱長度的改變。', r'Find the change in length of the column per °C.',
       r'$\dfrac{14.5-7.3}{65.0-25.0}=%s$ cm °C$^{-1}$' % sf(k, 2), r'$\dfrac{14.5-7.3}{65.0-25.0}=%s$ cm °C$^{-1}$' % sf(k, 2), '1A'),
     P(2, 3, r'求 $L_0$。', r'Find $L_0$.',
       r'$L_0=7.3-0.18\times25.0$ (1M) $=%s$ cm (1A)' % sf(L0, 2), r'$L_0=7.3-0.18\times25.0$ (1M) $=%s$ cm (1A)' % sf(L0, 2), '1M+1A'),
     P(1, 2, r'求 $L_{100}$。', r'Find $L_{100}$.',
       r'$L_{100}=2.8+0.18\times100=%s$ cm' % sf(L100, 3), r'$L_{100}=2.8+0.18\times100=%s$ cm' % sf(L100, 3), '1A')],
    fig_zh=tb(r'準確溫度計讀數 / °C', '$L$ / cm'), fig_en=tb(r'accurate reading / °C', '$L$ / cm')))

# FS13 難：在 99.2 °C 沸騰
bp = 99.2
rd = bp
Q.append(sq(3,
    r'一名學生在某天定汽點，當天氣壓略低於標準大氣壓，水在 99.2 °C 沸騰。他說：「只要我用非常準確的尺量度液柱長度，便毋須理會氣壓。」',
    r'A student marks the steam point on a day when the pressure is slightly below standard atmospheric pressure and water boils at 99.2 °C. He says, "As long as I measure the length of the column with a very accurate rule, I do not need to care about the pressure."',
    [P(2, 3, r'解釋為甚麼他的說法不正確。', r'Explain why his statement is incorrect.',
       r'誤差來自固定點的溫度不是 100 °C (1)，而不是長度量度；尺再準確也不能修正 (1)。', r'The error comes from the fixed point not being at 100 °C (1), not from measuring length; a more accurate rule cannot correct it (1).', '1+1'),
     P(2, 3, r'他把該位置刻作「100 °C」，冰點刻得正確。用這支溫度計量度實際溫度為 50.0 °C 的水，讀數是多少？', r'He marks that position as "100 °C"; the ice point is marked correctly. What will this thermometer read for water whose actual temperature is 50.0 °C?',
       r'讀數 $=50.0\times\dfrac{100}{99.2}$ (1M) $=%s$ (1A)' % C(50 * 100 / bp), r'Reading $=50.0\times\dfrac{100}{99.2}$ (1M) $=%s$ (1A)' % C(50 * 100 / bp), '1M+1A'),
     P(1, 2, r'他應怎樣做才可得到正確的 100 °C 記號？', r'What should he do to obtain a correct 100 °C mark?',
       r'用氣壓計量度氣壓，查出當天的沸點，再按比例找出 100 °C 的位置（或在標準大氣壓下重做）。', r'Measure the pressure with a barometer, find the boiling point for that day and locate 100 °C by proportion (or repeat at standard atmospheric pressure).', '1')]))

# FS14 易：mm 紙條
a0, a1, a = 15, 205, 72.0
v = th(a0, a1, a)
Q.append(sq(1,
    r'一名學生把一條毫米刻度紙條貼在一支未刻度的溫度計旁。液柱頂在冰點時對準 15 mm，在汽點時對準 205 mm。',
    r'A student sticks a millimetre scale beside an unmarked thermometer. The top of the column is at 15 mm at the ice point and at 205 mm at the steam point.',
    [P(2, 3, r'把溫度計放進一杯水，液柱頂對準 72.0 mm。求水的溫度。', r'When the thermometer is put into a cup of water, the top of the column is at 72.0 mm. Find the temperature of the water.',
       r'$\theta=\dfrac{72.0-15}{205-15}\times100$ °C (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{72.0-15}{205-15}\times100$ °C (1M) $=%s$ (1A)' % C(v), '1M+1A'),
     P(1, 2, r'說出攝氏溫標選用冰點及汽點作固定點的一個原因。', r'State one reason why the Celsius scale uses the ice point and the steam point as fixed points.',
       r'容易在實驗室中準確地重複得到（在標準大氣壓下溫度固定）。', r'They can be reproduced easily and accurately in the laboratory (their temperatures are fixed at standard atmospheric pressure).', '1')]))

# FS15 中：只有 0 及 100 記號
gap, above, below = 16.5, 6.6, 1.65
v1 = above / gap * 100
v2 = -below / gap * 100
fz = PIC + therm(0, 0, length=6.0, top_at=0.75 + 0.4 * 4.5) + \
    r'\draw[thick] (0.075,0.75) -- (0.35,0.75) node[right] {0 °C}; \draw[thick] (0.075,5.25) -- (0.35,5.25) node[right] {100 °C};' + \
    r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (-0.45,0.75) -- (-0.45,5.25) node[midway,left] {16.5 cm};' + \
    r'\draw[gray] (-0.075,0.75) -- (-0.55,0.75) (-0.075,5.25) -- (-0.55,5.25);' + END
Q.append(sq(2,
    r'圖 1 顯示一支只刻有「0 °C」和「100 °C」兩個記號的溫度計，兩個記號相距 16.5 cm。一名學生用尺由「0 °C」記號量度液柱頂的位置。',
    r'Figure 1 shows a thermometer with only two marks, "0 °C" and "100 °C", 16.5 cm apart. A student measures the position of the top of the column from the "0 °C" mark with a rule.',
    [P(2, 3, r'溫度計放在一杯水中時，液柱頂在「0 °C」記號以上 6.6 cm。求水的溫度。', r'When the thermometer is in a cup of water, the top of the column is 6.6 cm above the "0 °C" mark. Find the temperature of the water.',
       r'$\theta=\dfrac{6.6}{16.5}\times100$ °C (1M) $=%s$ (1A)' % C(v1), r'$\theta=\dfrac{6.6}{16.5}\times100$ °C (1M) $=%s$ (1A)' % C(v1), '1M+1A'),
     P(2, 3, r'溫度計放在冷凍庫中時，液柱頂在「0 °C」記號以下 1.65 cm。求冷凍庫的溫度。', r'When the thermometer is in a freezer, the top of the column is 1.65 cm below the "0 °C" mark. Find the temperature in the freezer.',
       r'$\theta=-\dfrac{1.65}{16.5}\times100$ °C (1M) $=%s$ (1A)' % C(v2), r'$\theta=-\dfrac{1.65}{16.5}\times100$ °C (1M) $=%s$ (1A)' % C(v2), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1', fig=fz))

# =====================================================================
# 定標實驗與誤差（exp）SQ 15
# =====================================================================
T = 'exp'

# ES1 易：視差
Q.append(sq(1,
    r'圖 1 顯示一名學生從三個位置 X、Y、Z 讀取一支溫度計的讀數（虛線為視線）。',
    r'Figure 1 shows three positions X, Y and Z from which a student reads a thermometer (the dashed lines are lines of sight).',
    [P(1, 1, r'應從哪一個位置讀數？', r'From which position should the reading be taken?', r'Y', r'Y', '1'),
     P(1, 2, r'讀出溫度計的讀數。', r'Read the thermometer.', r'32.0 °C', r'32.0 °C', '1'),
     P(2, 3, r'甚麼是視差？說明怎樣避免。', r'What is parallax error? State how to avoid it.',
       r'視線不垂直於刻度時，讀數因觀看角度不同而偏高或偏低 (1)；讀數時眼睛與液柱頂保持同一水平 (1)。', r'When the line of sight is not perpendicular to the scale, the reading appears too high or too low depending on the viewing angle (1); keep the eye level with the top of the column when reading (1).', '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_parallax)))

# ES2 中：加熱數據表的異常
tt = [0, 1, 2, 3, 4, 5, 6]
rr = [22.0, 30.5, 39.0, 52.0, 56.0, 64.5, 73.0]
tb = lambda h1, h2: table([(h1, [str(x) for x in tt]), (h2, ['%.1f' % x for x in rr])], cw=0.85, hw=2.6)
Q.append(sq(2,
    r'一名學生用電熱板以穩定的功率加熱一燒杯水，每分鐘記錄溫度計讀數，結果如下表。水溫應隨時間均勻上升。',
    r'A student heats a beaker of water on a hot plate at a steady power and records the thermometer reading every minute, as shown in the table. The water temperature should rise uniformly with time.',
    [P(1, 2, r'找出異常的讀數。', r'Identify the anomalous reading.',
       r'3 min 時的 52.0 °C（應約為 47.5 °C）。', r'52.0 °C at 3 min (it should be about 47.5 °C).', '1'),
     P(1, 2, r'提出一個可能引致這異常讀數的原因。', r'Suggest one possible cause of this anomalous reading.',
       r'讀數前沒有攪拌，溫度計靠近杯底較熱的水／玻璃泡接觸杯底／讀數時有視差。（任何一項）', r'The water was not stirred and the thermometer was near the hotter water at the bottom / the bulb touched the bottom / parallax error. (any one)', '1'),
     P(2, 3, r'提出兩項改善這個實驗的方法。', r'Suggest two improvements to this experiment.',
       r'讀數前攪拌水 (1)；玻璃泡放在水中央，不接觸杯底或杯壁；眼睛與液柱頂同一水平讀數 (1)。（任何兩項）', r'Stir the water before each reading (1); keep the bulb in the middle of the water, not touching the bottom or sides; read with the eye level with the top of the column (1). (any two)', '1+1')],
    fig_zh=tb('時間 / min', '讀數 / °C'), fig_en=tb('time / min', 'reading / °C')))

# ES3 中：冰點 L–t 圖
tt = [i * 5 for i in range(0, 25)]
c3 = [(t, 2.6 + 9.4 * math.exp(-t / 18)) for t in tt]
g3, _, _ = graph(LAB['zh']['t'], LAB['zh']['Lt'], 0, 120, 12, [(i * 20, str(i * 20)) for i in range(7)], 0, 14, 14, [(i * 2, str(i * 2)) for i in range(8)], cell=0.4, curves=[(c3, 'thick')])
g3e, _, _ = graph(LAB['en']['t'], LAB['en']['Lt'], 0, 120, 12, [(i * 20, str(i * 20)) for i in range(7)], 0, 14, 14, [(i * 2, str(i * 2)) for i in range(8)], cell=0.4, curves=[(c3, 'thick')])
Q.append(sq(2,
    r'一名學生在 $t=0$ 時把一支未刻度的溫度計由一杯暖水移到熔化中的純冰中。圖 1 顯示液柱長度 $L$ 隨時間 $t$ 的變化。',
    r'At $t=0$, a student moves an unmarked thermometer from a cup of warm water into pure melting ice. Figure 1 shows how the length $L$ of the column varies with time $t$.',
    [P(1, 2, r'由圖 1 求 $L_0$。', r'Find $L_0$ from Figure 1.', r'2.6 cm（接受 2.5 cm 至 2.7 cm）', r'2.6 cm (accept 2.5 cm to 2.7 cm)', '1'),
     P(1, 2, r'為甚麼液柱長度不是立即降至 $L_0$？', r'Why does the length of the column not drop to $L_0$ immediately?',
       r'溫度計需要時間把熱傳給冰，才與冰達至熱平衡。', r'The thermometer needs time to lose heat to the ice before it reaches thermal equilibrium with it.', '1'),
     P(2, 3, r'提出兩個方法，令溫度計較快達至熱平衡。', r'Suggest two ways to make the thermometer reach thermal equilibrium faster.',
       r'用碎冰令接觸良好 (1)；用玻璃壁較薄／玻璃泡較小的溫度計；攪拌冰水 (1)。（任何兩項）', r'Use crushed ice for good contact (1); use a thermometer with thinner glass / a smaller bulb; stir the ice-water (1). (any two)', '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=g3, fig_en=g3e))

# ES4 易：描述冰點步驟
Q.append(sq(1,
    r'一名學生要在一支未刻度的液柱溫度計上刻上冰點（0 °C）的記號。',
    r'A student wants to mark the ice point (0 °C) on an unmarked liquid-in-glass thermometer.',
    [P(3, 5, r'描述她應怎樣做。', r'Describe how she should do it.',
       r'把純冰弄碎，放進漏斗，漏斗下放燒杯承接熔化的水 (1)；把溫度計的玻璃泡完全埋在碎冰中 (1)；待液柱停止移動後，在液柱頂刻上記號 (1)。',
       r'Crush pure ice and put it in a funnel with a beaker below to collect the melted water (1); bury the whole bulb in the crushed ice (1); when the column stops moving, mark the top of the column (1).', '1+1+1'),
     P(1, 2, r'說出一項令記號更準確的預防措施。', r'State one precaution that makes the mark more accurate.',
       r'讀數／刻記號時眼睛與液柱頂同一水平；確保冰正在熔化（不是直接從冷凍庫取出）。（任何一項）', r'Keep the eye level with the top of the column when marking; make sure the ice is melting (not straight from the freezer). (any one)', '1')]))

# ES5 中：描述汽點步驟
Q.append(sq(2,
    r'一名學生要在一支溫度計上刻上汽點（100 °C）的記號。',
    r'A student wants to mark the steam point (100 °C) on a thermometer.',
    [P(3, 5, r'描述她應怎樣做。', r'Describe how she should do it.',
       r'把純水放在有蒸汽出口的容器中加熱至沸騰 (1)；溫度計穿過塞子，玻璃泡在水面上方的蒸汽中，不接觸水 (1)；水沸騰一段時間、液柱停止移動後，在液柱頂刻上記號 (1)。',
       r'Heat pure water to boiling in a container with a steam outlet (1); fix the thermometer through a stopper with the bulb in the steam above the water, not touching the water (1); after the water has boiled for some time and the column stops moving, mark the top of the column (1).', '1+1+1'),
     P(1, 2, r'為甚麼她要用氣壓計檢查當時的氣壓？', r'Why should she check the air pressure with a barometer?',
       r'汽點 100 °C 是在標準大氣壓下定義的；氣壓不同，沸點（蒸汽溫度）會不同。', r'The steam point (100 °C) is defined at standard atmospheric pressure; at a different pressure the boiling point (steam temperature) is different.', '1')]))

# ES6 難：溫度計吸熱
Q.append(sq(3,
    r'一名學生用一支感應部分非常細小的熱電偶溫度計量得一小杯（約 10 cm³）熱水的溫度為 82 °C。然後她把一支在室溫（25 °C）的大玻璃泡實驗室溫度計放進水中，讀數上升後穩定在 76 °C。',
    r'A student uses a thermocouple thermometer with a very small sensing junction and finds that the temperature of a small cup (about 10 cm³) of hot water is 82 °C. She then puts a laboratory thermometer with a large bulb, initially at room temperature (25 °C), into the water. Its reading rises and becomes steady at 76 °C.',
    [P(2, 3, r'解釋為甚麼實驗室溫度計的讀數低於 82 °C。', r'Explain why the reading of the laboratory thermometer is lower than 82 °C.',
       r'溫度計（玻璃泡及液體）從水吸收熱量 (1)；水的分量少，水溫明顯下降至 76 °C 才與溫度計達至熱平衡 (1)。', r'The thermometer (bulb and liquid) absorbs heat from the water (1); there is so little water that its temperature falls noticeably, to 76 °C, before thermal equilibrium is reached (1).', '1+1'),
     P(2, 3, r'提出兩個方法，令實驗室溫度計量得的溫度更接近 82 °C。', r'Suggest two ways to make the temperature measured by the laboratory thermometer closer to 82 °C.',
       r'用較多的水 (1)；用玻璃泡較小的溫度計；放進水前先把溫度計預熱至接近水溫 (1)。（任何兩項）', r'Use more water (1); use a thermometer with a smaller bulb; pre-warm the thermometer to near the water temperature before putting it in (1). (any two)', '1+1'),
     P(1, 2, r'為甚麼熱電偶溫度計的讀數受這問題的影響較少？', r'Why is the thermocouple thermometer less affected by this problem?',
       r'它的感應部分非常細小，只從水吸收極少熱量。', r'Its sensing junction is very small, so it absorbs very little heat from the water.', '1')]))

# ES7 中：與準確溫度計比較的數據表
th7 = [0, 25, 50, 75, 100]
L7 = [3.4, 7.4, 11.4, 16.6, 19.4]
k7 = (19.4 - 3.4) / 100
exp75 = 3.4 + k7 * 75
L = 9.8
v = (L - 3.4) / k7
tb = lambda h1, h2: table([(h1, [str(x) for x in th7]), (h2, ['%.1f' % x for x in L7])], cw=1.0, hw=3.6)
Q.append(sq(2,
    r'一名學生把一支液柱溫度計和一支準確的溫度計放在同一個水浴中，慢慢加熱並攪拌，結果如下表。$L$ 是液柱長度，$\theta$ 是準確溫度計的讀數。已知 $L$ 隨 $\theta$ 線性改變。',
    r'A student puts a liquid-in-glass thermometer and an accurate thermometer in the same water bath, which is heated slowly and stirred. The results are shown in the table. $L$ is the length of the column and $\theta$ is the reading of the accurate thermometer. $L$ is known to vary linearly with $\theta$.',
    [P(1, 2, r'求每 1 °C 液柱長度的改變（用 0 °C 及 100 °C 的數據）。', r'Find the change in length of the column per °C (use the data at 0 °C and 100 °C).',
       r'$\dfrac{19.4-3.4}{100}=%s$ cm °C$^{-1}$' % sf(k7, 2), r'$\dfrac{19.4-3.4}{100}=%s$ cm °C$^{-1}$' % sf(k7, 2), '1A'),
     P(2, 3, r'找出異常的數據，並說明理由。', r'Identify the anomalous result and give a reason.',
       r'75 °C 時的 16.6 cm (1)；按直線應為 $3.4+0.16\times75=%s$ cm (1)。' % sf(exp75, 3), r'16.6 cm at 75 °C (1); from the straight line it should be $3.4+0.16\times75=%s$ cm (1).' % sf(exp75, 3), '1+1'),
     P(2, 3, r'液柱長 9.8 cm 時，溫度是多少？', r'What is the temperature when the column is 9.8 cm long?',
       r'$\theta=\dfrac{9.8-3.4}{0.16}$ (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{9.8-3.4}{0.16}$ (1M) $=%s$ (1A)' % C(v), '1M+1A')],
    fig_zh=tb(r'$\theta$ / °C', '$L$ / cm'), fig_en=tb(r'$\theta$ / °C', '$L$ / cm')))

# ES8 易：玻璃泡觸杯底
Q.append(sq(1,
    r'圖 1 顯示一名學生量度一燒杯水溫度的方法。',
    r'Figure 1 shows how a student measures the temperature of a beaker of water.',
    [P(2, 3, r'指出她的錯誤，並說明對讀數的影響。', r'Point out her mistake and state its effect on the reading.',
       r'玻璃泡觸及杯底 (1)；杯底直接受火焰加熱，讀數偏高 (1)。', r'The bulb touches the bottom of the beaker (1); the bottom is heated directly by the flame, so the reading is too high (1).', '1+1'),
     P(1, 2, r'她應怎樣改正？', r'How should she correct it?',
       r'把溫度計提高，令玻璃泡在水中央，不接觸杯底或杯壁（並攪拌水）。', r'Raise the thermometer so that the bulb is in the middle of the water, not touching the bottom or sides (and stir the water).', '1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_bottom)))

# ES9 中：電阻溫度計定標裝置
th9 = [20.0, 40.0, 60.0, 80.0]
R9 = [27.6, 30.2, 32.8, 35.4]
k9 = (R9[-1] - R9[0]) / (th9[-1] - th9[0])
R0 = R9[0] - k9 * th9[0]
tb = lambda h1, h2: table([(h1, ['%.1f' % x for x in th9]), (h2, ['%.1f' % x for x in R9])], cw=1.1, hw=3.6)
Q.append(sq(2,
    r'圖 1 顯示一名學生定標一個電阻溫度計的裝置。金屬線圈及一支準確的溫度計放在電熱板上的一燒杯水中，線圈的電阻 $R$ 由電阻表讀出。結果如下表。',
    r'Figure 1 shows the set-up used by a student to calibrate a resistance thermometer. A metal coil and an accurate thermometer are placed in a beaker of water on a hot plate. The resistance $R$ of the coil is read from an ohmmeter. The results are shown in the table.',
    [P(1, 2, r'讀數前為甚麼要攪拌水？', r'Why should the water be stirred before each reading?',
       r'令水溫均勻，線圈與溫度計處於相同溫度。', r'To make the water temperature uniform so that the coil and the thermometer are at the same temperature.', '1'),
     P(1, 2, r'為甚麼線圈要放在溫度計玻璃泡附近？', r'Why should the coil be placed close to the bulb of the thermometer?',
       r'確保溫度計量得的是線圈所在處的溫度。', r'To make sure the thermometer measures the temperature where the coil is.', '1'),
     P(2, 3, r'假設 $R$ 隨溫度線性改變，求 0 °C 時線圈的電阻 $R_0$。', r'Assuming $R$ varies linearly with temperature, find the resistance $R_0$ of the coil at 0 °C.',
       r'每 1 °C 電阻改變 $\dfrac{35.4-27.6}{80.0-20.0}=%s\ \Omega$ (1M)；$R_0=27.6-%s\times20.0=%s\ \Omega$ (1A)' % (sf(k9, 2), sf(k9, 2), sf(R0, 3)),
       r'Change per °C $=\dfrac{35.4-27.6}{80.0-20.0}=%s\ \Omega$ (1M); $R_0=27.6-%s\times20.0=%s\ \Omega$ (1A)' % (sf(k9, 2), sf(k9, 2), sf(R0, 3)), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_coil),
    zh_after=r'', en_after=r''))
Q[-1]['zh_after'] = None
Q[-1].pop('zh_after'); Q[-1].pop('en_after')
# 數據表放在分題 (c)
Q[-1]['parts'][2]['fig_zh'] = tb(r'$\theta$ / °C', r'$R$ / $\Omega$')
Q[-1]['parts'][2]['fig_en'] = tb(r'$\theta$ / °C', r'$R$ / $\Omega$')
Q[-1]['zh'] = r'圖 1 顯示一名學生定標一個電阻溫度計的裝置。金屬線圈及一支準確的溫度計放在電熱板上的一燒杯水中，線圈的電阻 $R$ 由電阻表讀出。'
Q[-1]['en'] = r'Figure 1 shows the set-up used by a student to calibrate a resistance thermometer. A metal coil and an accurate thermometer are placed in a beaker of water on a hot plate. The resistance $R$ of the coil is read from an ohmmeter.'
Q[-1]['parts'][2]['zh'] = r'她的結果如下表。假設 $R$ 隨溫度線性改變，求 0 °C 時線圈的電阻 $R_0$。'
Q[-1]['parts'][2]['en'] = r'Her results are shown in the table. Assuming $R$ varies linearly with temperature, find the resistance $R_0$ of the coil at 0 °C.'

# ES10 難：數字溫度計偏差
z0, z1, disp = 0.8, 99.4, 45.0
v = (disp - z0) / (z1 - z0) * 100
Q.append(sq(3,
    r'一名學生檢查一支數字溫度計：放在熔化中的純冰中顯示 0.8 °C，放在標準大氣壓下的蒸汽中顯示 99.4 °C。假設顯示的數值隨溫度線性改變。',
    r'A student checks a digital thermometer: it shows 0.8 °C in pure melting ice and 99.4 °C in steam at standard atmospheric pressure. Assume the displayed value varies linearly with temperature.',
    [P(3, 4, r'溫度計放在一杯水中時顯示 45.0 °C。求水的實際溫度。', r'When the thermometer is in a cup of water, it shows 45.0 °C. Find the actual temperature of the water.',
       r'顯示值 0.8 至 99.4 對應 0 °C 至 100 °C (1M)；$\theta=\dfrac{45.0-0.8}{99.4-0.8}\times100$ (1M) $=%s$ (1A)' % C(v),
       r'Displayed values 0.8 to 99.4 correspond to 0 °C to 100 °C (1M); $\theta=\dfrac{45.0-0.8}{99.4-0.8}\times100$ (1M) $=%s$ (1A)' % C(v), '1M+1M+1A'),
     P(1, 2, r'這類誤差能否靠重複量度取平均來減少？解釋你的答案。', r'Can this kind of error be reduced by repeating the measurement and taking the mean? Explain your answer.',
       r'不能；每次讀數都以相同方式偏離（系統誤差），取平均不能消除。', r'No; every reading is off in the same way (systematic error), so averaging cannot remove it.', '1')]))

# ES11 易：重複量度平均
a0 = [2.40, 2.38, 2.42]
a1 = [18.42, 18.46, 18.44]
m0, m1 = sum(a0) / 3, sum(a1) / 3
L = 10.0
v = th(m0, m1, L)
tb = lambda h0, h1, h2: table([(h0, ['1', '2', '3']), (h1, ['%.2f' % x for x in a0]), (h2, ['%.2f' % x for x in a1])], cw=1.1, hw=3.6)
Q.append(sq(1,
    r'一名學生在冰點及汽點各量度液柱長度三次，結果如下表。',
    r'A student measures the length of the column three times at each of the ice point and the steam point, as shown in the table.',
    [P(1, 2, r'求 $L_0$ 及 $L_{100}$ 的平均值。', r'Find the mean values of $L_0$ and $L_{100}$.',
       r'$L_0=%s$ cm，$L_{100}=%s$ cm' % (sf(m0, 3), sf(m1, 4)), r'$L_0=%s$ cm, $L_{100}=%s$ cm' % (sf(m0, 3), sf(m1, 4)), '1A'),
     P(2, 3, r'把溫度計放進一杯水，液柱長 10.00 cm。求水的溫度。', r'When the thermometer is put into a cup of water, the column is 10.00 cm long. Find the temperature of the water.',
       r'$\theta=\dfrac{10.00-%s}{%s-%s}\times100$ °C (1M) $=%s$ (1A)' % (sf(m0, 3), sf(m1, 4), sf(m0, 3), C(v)), r'$\theta=\dfrac{10.00-%s}{%s-%s}\times100$ °C (1M) $=%s$ (1A)' % (sf(m0, 3), sf(m1, 4), sf(m0, 3), C(v)), '1M+1A'),
     P(1, 2, r'為甚麼要重複量度並取平均值？', r'Why should the measurements be repeated and averaged?',
       r'減少隨機誤差。', r'To reduce random errors.', '1')],
    fig_zh=tb('次數', r'冰點時 $L$ / cm', r'汽點時 $L$ / cm'), fig_en=tb('trial', r'$L$ at ice point / cm', r'$L$ at steam point / cm')))

# ES12 中：拿出空氣中讀數
Q.append(sq(2,
    r'一名學生把一支實驗室溫度計放進一碗 75 °C 的熱湯，讀數穩定後，她把溫度計從湯中提起，拿到 24 °C 的空氣中讀數。',
    r'A student puts a laboratory thermometer into a bowl of hot soup at 75 °C. After the reading becomes steady, she lifts the thermometer out of the soup and reads it in the air at 24 °C.',
    [P(2, 3, r'她讀得的數值會高於、等於還是低於 75 °C？解釋你的答案。', r'Will her reading be higher than, equal to or lower than 75 °C? Explain your answer.',
       r'低於 75 °C (1)；溫度計離開湯後向較冷的空氣散熱，液體收縮，液柱下降 (1)。', r'Lower than 75 °C (1); out of the soup the thermometer loses heat to the cooler air, the liquid contracts and the column falls (1).', '1+1'),
     P(1, 2, r'她應怎樣讀數？', r'How should she take the reading?',
       r'把玻璃泡留在湯中讀數（攪拌湯並與液柱頂同一水平讀數）。', r'Read the thermometer with the bulb still in the soup (stir the soup and read level with the top of the column).', '1'),
     P(1, 2, r'哪一種溫度計可拿出來讀數而不受此影響？說出其特點。', r'Which kind of thermometer can be taken out for reading without this problem? State its feature.',
       r'臨牀溫度計／體溫計；毛細管有收縮處，液柱不會自行回落。', r'A clinical thermometer; it has a constriction in the capillary so the column does not fall back by itself.', '1')]))

# ES13 難：查沸點表修正
pp = [96.0, 98.0, 100.0, 101.3]
bpt = [98.5, 99.1, 99.6, 100.0]
tb = lambda h1, h2: table([(h1, ['%.1f' % x for x in pp]), (h2, ['%.1f' % x for x in bpt])], cw=1.1, hw=3.4)
bp = 99.1
L0, Lb = 2.2, 20.0
kk = (Lb - L0) / bp
L100 = L0 + kk * 100
L = 12.5
v = (L - L0) / kk
Q.append(sq(3,
    r'一名學生做定標實驗時，氣壓計顯示氣壓為 98.0 kPa。下表列出不同氣壓下水的沸點。',
    r'During a calibration experiment, the barometer shows a pressure of 98.0 kPa. The table shows the boiling point of water at different pressures.',
    [P(1, 2, r'當時水的沸點是多少？', r'What is the boiling point of water at that time?', r'99.1 °C', r'99.1 °C', '1'),
     P(2, 3, r'她量得冰點時液柱長 2.2 cm，在沸水上方的蒸汽中液柱長 20.0 cm。求 100 °C 時液柱應有的長度。', r'She finds the column is 2.2 cm long at the ice point and 20.0 cm long in the steam above the boiling water. Find the length the column should have at 100 °C.',
       r'每 1 °C 增長 $\dfrac{20.0-2.2}{99.1}=%s$ cm (1M)；$L_{100}=2.2+%s\times100=%s$ cm (1A)' % (sf(kk, 3), sf(kk, 3), sf(L100, 3)),
       r'Increase per °C $=\dfrac{20.0-2.2}{99.1}=%s$ cm (1M); $L_{100}=2.2+%s\times100=%s$ cm (1A)' % (sf(kk, 3), sf(kk, 3), sf(L100, 3)), '1M+1A'),
     P(2, 3, r'溫度計放在一杯水中時液柱長 12.5 cm。求水的溫度。', r'When the thermometer is in a cup of water, the column is 12.5 cm long. Find the temperature of the water.',
       r'$\theta=\dfrac{12.5-2.2}{%s}$ (1M) $=%s$ (1A)' % (sf(kk, 3), C(v)), r'$\theta=\dfrac{12.5-2.2}{%s}$ (1M) $=%s$ (1A)' % (sf(kk, 3), C(v)), '1M+1A')],
    fig_zh=tb('氣壓 / kPa', '沸點 / °C'), fig_en=tb('pressure / kPa', 'boiling point / °C')))

# ES14 中：不同深度
Q.append(sq(2,
    r'圖 1 中，一燒杯水放在電熱板上加熱。兩支相同的溫度計 P 和 Q 分別放在近水面及近杯底的位置。',
    r'In Figure 1, a beaker of water is heated on a hot plate. Two identical thermometers P and Q are placed near the water surface and near the bottom respectively.',
    [P(1, 2, r'哪一支溫度計的讀數較高？', r'Which thermometer has the higher reading?', r'Q', r'Q', '1'),
     P(1, 2, r'解釋你在 (a) 的答案。', r'Explain your answer to (a).',
       r'電熱板由杯底加熱，近杯底的水較熱（熱水仍未與上層的水混和）。', r'The hot plate heats the water from the bottom, so the water near the bottom is hotter (it has not yet mixed with the water above).', '1'),
     P(2, 3, r'要用一支溫度計準確量度這杯水的溫度，提出兩項應採取的做法。', r'Suggest two practices for measuring the temperature of this water accurately with one thermometer.',
       r'讀數前攪拌水 (1)；玻璃泡放在水中央，不接觸杯底／待讀數穩定才記錄 (1)。（任何兩項）', r'Stir the water before reading (1); keep the bulb in the middle of the water, not touching the bottom / wait for a steady reading (1). (any two)', '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_depth)))

# ES15 中：設計實驗用熱敏電阻器量度未知溫度
Q.append(sq(2,
    r'一名學生有一個熱敏電阻器、一個電阻表、一支準確的溫度計、燒杯、電熱板及攪拌器。她要找出熱敏電阻器的電阻 $R$ 與溫度 $\theta$ 的關係，以便日後用它量度溫度。',
    r'A student has a thermistor, an ohmmeter, an accurate thermometer, a beaker, a hot plate and a stirrer. She wants to find how the resistance $R$ of the thermistor varies with temperature $\theta$ so that she can use it to measure temperature later.',
    [P(3, 5, r'描述她應怎樣做這個實驗。', r'Describe how she should carry out the experiment.',
       r'把熱敏電阻器及溫度計玻璃泡並排放在燒杯的水中，熱敏電阻器接電阻表 (1)；慢慢加熱並攪拌，在不同溫度同時記錄 $\theta$ 及 $R$（每次待讀數穩定）(1)；畫出 $R$–$\theta$ 線圖作校準曲線 (1)。',
       r'Place the thermistor next to the thermometer bulb in water in the beaker, with the thermistor connected to the ohmmeter (1); heat slowly and stir, recording $\theta$ and $R$ together at different temperatures (each when steady) (1); plot an $R$–$\theta$ graph as the calibration curve (1).', '1+1+1'),
     P(1, 2, r'熱敏電阻器的電阻並非隨溫度線性改變。為甚麼她不能只在冰點及汽點量度電阻，再用比例法求溫度？', r'The resistance of a thermistor does not vary linearly with temperature. Why can she not just measure the resistance at the ice point and steam point and use proportion to find temperatures?',
       r'比例法假設線性關係；非線性時，兩個固定點之間的溫度會算錯（應用校準曲線）。', r'Proportion assumes a linear relation; for a non-linear one, temperatures between the fixed points would be wrong (a calibration curve should be used).', '1')]))

# =====================================================================
# 固定點與定標（fix）S 10
# =====================================================================
T = 'fix'

L0, L1, L = 4.5, 21.5, 10.6
v = th(L0, L1, L)
Q.append(s(1, 2, 3,
    r'一名學生量得一支液柱溫度計在冰點時液柱長 4.5 cm，在汽點時液柱長 21.5 cm。把它放在實驗室的工作枱上，液柱長 10.6 cm。求實驗室的溫度。',
    r'A student finds that the column of a liquid-in-glass thermometer is 4.5 cm long at the ice point and 21.5 cm long at the steam point. When it is placed on a bench in the laboratory, the column is 10.6 cm long. Find the temperature of the laboratory.',
    r'$\theta=\dfrac{10.6-4.5}{21.5-4.5}\times100$ °C (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{10.6-4.5}{21.5-4.5}\times100$ °C (1M) $=%s$ (1A)' % C(v)))

R0, R1, R = 38.0, 52.6, 47.1
v = th(R0, R1, R)
Q.append(s(1, 2, 3,
    r'一個電阻溫度計在冰點時電阻為 38.0 $\Omega$，在汽點時電阻為 52.6 $\Omega$。一名學生把它放進一個魚缸，電阻表讀數穩定在 47.1 $\Omega$。假設電阻隨溫度線性改變，求魚缸水的溫度。',
    r'A resistance thermometer has a resistance of 38.0 $\Omega$ at the ice point and 52.6 $\Omega$ at the steam point. A student puts it into a fish tank and the ohmmeter reading becomes steady at 47.1 $\Omega$. Assuming the resistance varies linearly with temperature, find the temperature of the water in the tank.',
    r'$\theta=\dfrac{47.1-38.0}{52.6-38.0}\times100$ °C (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{47.1-38.0}{52.6-38.0}\times100$ °C (1M) $=%s$ (1A)' % C(v)))

a0, a1 = 18, 178
pos = a0 + 0.65 * (a1 - a0)
Q.append(s(2, 2, 3,
    r'一名學生把毫米刻度紙條貼在一支未刻度的溫度計旁。液柱頂在冰點時對準 18 mm，在汽點時對準 178 mm。她應在紙條上哪一個讀數刻上 65 °C 的記號？',
    r'A student sticks a millimetre scale beside an unmarked thermometer. The top of the column is at 18 mm at the ice point and at 178 mm at the steam point. At which reading on the scale should she make the 65 °C mark?',
    r'位置 $=18+\dfrac{65}{100}(178-18)$ (1M) $=%d$ mm (1A)' % round(pos), r'Position $=18+\dfrac{65}{100}(178-18)$ (1M) $=%d$ mm (1A)' % round(pos)))

V0, V1 = 0.42, 1.18
V = V0 + 0.80 * (V1 - V0)
Q.append(s(2, 2, 3,
    r'一個溫度感應器的輸出電壓隨溫度線性改變：在冰點時為 0.42 V，在汽點時為 1.18 V。一名學生用它檢查一個水浴是否保持在 80 °C。若水溫正確，輸出電壓應是多少？',
    r'The output voltage of a temperature sensor varies linearly with temperature: 0.42 V at the ice point and 1.18 V at the steam point. A student uses it to check whether a water bath is kept at 80 °C. If the temperature is correct, what should the output voltage be?',
    r'$V=0.42+\dfrac{80}{100}(1.18-0.42)$ (1M) $=%s$ V (1A)' % sf(V, 3), r'$V=0.42+\dfrac{80}{100}(1.18-0.42)$ (1M) $=%s$ V (1A)' % sf(V, 3)))

gap, above = 12.5, 3.0
v = 100 + above / gap * 100
Q.append(s(2, 2, 3,
    r'一支溫度計的「0 °C」及「100 °C」記號相距 12.5 cm。一名學生把它放進一個油浴，液柱頂在「100 °C」記號以上 3.0 cm。求油浴的溫度。',
    r'The "0 °C" and "100 °C" marks of a thermometer are 12.5 cm apart. A student puts it into an oil bath and the top of the column is 3.0 cm above the "100 °C" mark. Find the temperature of the oil bath.',
    r'$\theta=100+\dfrac{3.0}{12.5}\times100$ (1M) $=%s$ (1A)' % C(v, 0), r'$\theta=100+\dfrac{3.0}{12.5}\times100$ (1M) $=%s$ (1A)' % C(v, 0)))

t1, l1, t2, l2 = 20.0, 5.9, 70.0, 13.4
k = (l2 - l1) / (t2 - t1)
L0 = l1 - k * t1
Q.append(s(2, 3, 4,
    r'一名學生用一支準確的溫度計定標一支液柱溫度計：在 20.0 °C 時液柱長 5.9 cm，在 70.0 °C 時液柱長 13.4 cm。假設液柱長度隨溫度線性改變，求 0 °C 時液柱的長度。',
    r'A student calibrates a liquid-in-glass thermometer with an accurate thermometer: the column is 5.9 cm long at 20.0 °C and 13.4 cm long at 70.0 °C. Assuming the length varies linearly with temperature, find the length of the column at 0 °C.',
    r'每 1 °C 增長 $\dfrac{13.4-5.9}{70.0-20.0}=%s$ cm (1M)；$L_0=5.9-%s\times20.0$ (1M) $=%s$ cm (1A)' % (sf(k, 2), sf(k, 2), sf(L0, 2)),
    r'Increase per °C $=\dfrac{13.4-5.9}{70.0-20.0}=%s$ cm (1M); $L_0=5.9-%s\times20.0$ (1M) $=%s$ cm (1A)' % (sf(k, 2), sf(k, 2), sf(L0, 2))))

bp, rd = 97.0, 80.0
v = rd * bp / 100
Q.append(s(3, 2, 3,
    r'一名學生在水於 97.0 °C 沸騰的地方，把蒸汽中的液柱位置刻作「100 °C」；冰點刻得正確，兩記號之間分成 100 等分。用這支溫度計量度一杯水，讀數為 80.0 °C。求水的實際溫度。',
    r'At a place where water boils at 97.0 °C, a student marks the column position in the steam as "100 °C"; the ice point is marked correctly and the space between the marks is divided into 100 equal divisions. The thermometer reads 80.0 °C in a cup of water. Find the actual temperature of the water.',
    r'每一「度」代表 0.970 °C (1M)；實際溫度 $=80.0\times0.970=%s$ (1A)' % C(v), r'Each "degree" is 0.970 °C (1M); actual temperature $=80.0\times0.970=%s$ (1A)' % C(v)))

L0, L1, L = 3.6, 19.6, 1.2
v = th(L0, L1, L)
Q.append(s(1, 2, 3,
    r'一支液柱溫度計的 $L_0=3.6$ cm、$L_{100}=19.6$ cm。一名學生把它放進冷凍庫，液柱長 1.2 cm。求冷凍庫的溫度。',
    r'A liquid-in-glass thermometer has $L_0=3.6$ cm and $L_{100}=19.6$ cm. A student puts it into a freezer and the column is 1.2 cm long. Find the temperature in the freezer.',
    r'$\theta=\dfrac{1.2-3.6}{19.6-3.6}\times100$ °C (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{1.2-3.6}{19.6-3.6}\times100$ °C (1M) $=%s$ (1A)' % C(v)))

p0, p1, p = 95.0, 129.8, 110.6
v = th(p0, p1, p)
Q.append(s(1, 2, 3,
    r'一個定容氣體溫度計內氣體的壓強在冰點時為 95.0 kPa，在汽點時為 129.8 kPa。一名學生把氣泡放進一杯熱水，壓強為 110.6 kPa。求熱水的溫度。',
    r'The gas pressure in a constant-volume gas thermometer is 95.0 kPa at the ice point and 129.8 kPa at the steam point. A student puts the gas bulb into a cup of hot water and the pressure is 110.6 kPa. Find the temperature of the hot water.',
    r'$\theta=\dfrac{110.6-95.0}{129.8-95.0}\times100$ °C (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{110.6-95.0}{129.8-95.0}\times100$ °C (1M) $=%s$ (1A)' % C(v)))

# 刻度紙向上移位：所有讀數偏低同一數值
gap, sh, rd = 16.0, 0.80, 63.0
per = 100 / gap                     # 每 cm 代表的 °C
err = sh * per                      # 讀數偏低的度數
v = rd + err
assert abs(per - 6.25) < 1e-9 and abs(err - 5.0) < 1e-9 and abs(v - 68.0) < 1e-9
Q.append(s(3, 3, 4,
    r'一支液體溫度計的刻度紙原本刻得正確，0 °C 與 100 °C 記號相距 %s cm，刻度均勻。後來刻度紙相對玻璃管向上移位了 %s cm。用這支溫度計量度一杯水，讀數為 %s °C。求水的實際溫度。' % (fx(gap), fx(sh, 2), fx(rd)),
    r'The scale card of a liquid-in-glass thermometer was originally marked correctly, with the 0 °C and 100 °C marks %s cm apart and uniform divisions. Later the scale card shifted %s cm upwards relative to the glass tube. The thermometer reads %s °C in a cup of water. Find the actual temperature of the water.' % (fx(gap), fx(sh, 2), fx(rd)),
    r'每 1 cm 代表 $\dfrac{100}{%s}=%s$ °C (1M)；刻度上移，液柱頂對着較低的刻度，讀數偏低 $%s\times%s=%s$ °C (1M)；實際溫度 $=%s+%s=%s$ (1A)' % (fx(gap), fx(per, 2), fx(sh, 2), fx(per, 2), fx(err), fx(rd), fx(err), C(v)),
    r'Each 1 cm represents $\dfrac{100}{%s}=%s$ °C (1M); the scale has moved up, so the top of the column is against a lower mark and the reading is too low by $%s\times%s=%s$ °C (1M); actual temperature $=%s+%s=%s$ (1A)' % (fx(gap), fx(per, 2), fx(sh, 2), fx(per, 2), fx(err), fx(rd), fx(err), C(v))))

# =====================================================================
# 定標實驗與誤差（exp）S 10
# =====================================================================
T = 'exp'

a0 = [3.12, 3.08, 3.10]
a1 = [21.06, 21.14, 21.10]
m0, m1 = sum(a0) / 3, sum(a1) / 3
L = 14.25
v = th(m0, m1, L)
Q.append(s(2, 3, 4,
    r'一名學生在冰點量得液柱長度三次：3.12 cm、3.08 cm、3.10 cm；在汽點量得三次：21.06 cm、21.14 cm、21.10 cm。用平均值定標，求液柱長 14.25 cm 時的溫度。',
    r'A student measures the column length three times at the ice point: 3.12 cm, 3.08 cm, 3.10 cm; and three times at the steam point: 21.06 cm, 21.14 cm, 21.10 cm. Using the mean values for calibration, find the temperature when the column is 14.25 cm long.',
    r'$L_0=%s$ cm，$L_{100}=%s$ cm (1M)；$\theta=\dfrac{14.25-%s}{%s-%s}\times100$ °C (1M) $=%s$ (1A)' % (sf(m0, 3), sf(m1, 4), sf(m0, 3), sf(m1, 4), sf(m0, 3), C(v)),
    r'$L_0=%s$ cm, $L_{100}=%s$ cm (1M); $\theta=\dfrac{14.25-%s}{%s-%s}\times100$ °C (1M) $=%s$ (1A)' % (sf(m0, 3), sf(m1, 4), sf(m0, 3), sf(m1, 4), sf(m0, 3), C(v))))

z0, z1, disp = 1.2, 101.2, 64.0
v = (disp - z0) / (z1 - z0) * 100
Q.append(s(1, 2, 3,
    r'一個溫度探頭在熔化中的純冰中顯示 1.2 °C，在標準大氣壓下的蒸汽中顯示 101.2 °C。假設顯示值隨溫度線性改變。探頭放在一杯熱水中時顯示 64.0 °C，求熱水的實際溫度。',
    r'A temperature probe shows 1.2 °C in pure melting ice and 101.2 °C in steam at standard atmospheric pressure. Assume the displayed value varies linearly with temperature. When the probe is in a cup of hot water it shows 64.0 °C. Find the actual temperature of the hot water.',
    r'顯示值全部多了 1.2 °C (1M)；實際溫度 $=64.0-1.2=%s$ (1A)' % C(v), r'Every displayed value is 1.2 °C too high (1M); actual temperature $=64.0-1.2=%s$ (1A)' % C(v)))

z0, z1, disp = -0.6, 98.4, 40.0
v = (disp - z0) / (z1 - z0) * 100
Q.append(s(3, 3, 4,
    r'一支數字溫度計在熔化中的純冰中顯示 $-0.6$ °C，在標準大氣壓下的蒸汽中顯示 98.4 °C。假設顯示值隨溫度線性改變。它在一杯水中顯示 40.0 °C，求水的實際溫度。',
    r'A digital thermometer shows $-0.6$ °C in pure melting ice and 98.4 °C in steam at standard atmospheric pressure. Assume the displayed value varies linearly with temperature. It shows 40.0 °C in a cup of water. Find the actual temperature of the water.',
    r'顯示值 $-0.6$ 至 98.4（共 99.0）對應 0 °C 至 100 °C (1M)；$\theta=\dfrac{40.0-(-0.6)}{98.4-(-0.6)}\times100$ (1M) $=%s$ (1A)' % C(v),
    r'Displayed values $-0.6$ to 98.4 (99.0 in total) correspond to 0 °C to 100 °C (1M); $\theta=\dfrac{40.0-(-0.6)}{98.4-(-0.6)}\times100$ (1M) $=%s$ (1A)' % C(v)))

r0, r1, r = 3.4, 20.4, 11.9
v = th(r0, r1, r)
Q.append(s(2, 2, 3,
    r'一名學生量度液柱長度時，尺的 1.0 cm 刻度（而不是 0 cm）對準玻璃泡頂。她記下的尺讀數為：冰點 3.4 cm、汽點 20.4 cm、一杯水 11.9 cm。求水的溫度。',
    r'When a student measures the column length, the 1.0 cm mark of the rule (not the 0 cm mark) is level with the top of the bulb. Her rule readings are: ice point 3.4 cm, steam point 20.4 cm, a cup of water 11.9 cm. Find the temperature of the water.',
    r'三個讀數都多了 1.0 cm，長度差不變 (1M)；$\theta=\dfrac{11.9-3.4}{20.4-3.4}\times100=%s$ (1A)' % C(v),
    r'All three readings are 1.0 cm too large, so the differences are unchanged (1M); $\theta=\dfrac{11.9-3.4}{20.4-3.4}\times100=%s$ (1A)' % C(v)))

rdg = [6.2, 4.0, 3.3, 3.2, 3.2]
L0, L1, L = 3.2, 18.2, 9.5
v = th(L0, L1, L)
Q.append(s(2, 2, 3,
    r'一名學生把溫度計放進熔化中的冰，每 30 s 記錄液柱長度：6.2 cm、4.0 cm、3.3 cm、3.2 cm、3.2 cm。她在汽點量得液柱長 18.2 cm。求液柱長 9.5 cm 時的溫度。',
    r'A student puts a thermometer into melting ice and records the column length every 30 s: 6.2 cm, 4.0 cm, 3.3 cm, 3.2 cm, 3.2 cm. At the steam point the column is 18.2 cm long. Find the temperature when the column is 9.5 cm long.',
    r'取穩定讀數 $L_0=3.2$ cm (1M)；$\theta=\dfrac{9.5-3.2}{18.2-3.2}\times100=%s$ (1A)' % C(v),
    r'Take the steady reading $L_0=3.2$ cm (1M); $\theta=\dfrac{9.5-3.2}{18.2-3.2}\times100=%s$ (1A)' % C(v)))

rdg = 99.4
pe = (100 - rdg) / 100 * 100
Q.append(s(1, 2, 3,
    r'一名學生把一支溫度計放在標準大氣壓下沸水上方的蒸汽中，讀數穩定在 99.4 °C。求這支溫度計在汽點的百分誤差。',
    r'A student places a thermometer in the steam above boiling water at standard atmospheric pressure. The steady reading is 99.4 °C. Find the percentage error of the thermometer at the steam point.',
    r'百分誤差 $=\dfrac{|99.4-100|}{100}\times100\%%$ (1M) $=%s\%%$ (1A)' % sf(pe, 2), r'Percentage error $=\dfrac{|99.4-100|}{100}\times100\%%$ (1M) $=%s\%%$ (1A)' % sf(pe, 2)))

z0, z1, rdx = 0.5, 99.5, 25.5
v = (rdx - z0) / (z1 - z0) * 100
Q.append(s(2, 2, 3,
    r'一支刻度均勻的溫度計在熔化中的純冰中讀 0.5 °C，在標準大氣壓下的蒸汽中讀 99.5 °C。它在一杯水中讀 25.5 °C，求水的實際溫度。',
    r'A thermometer with a uniform scale reads 0.5 °C in pure melting ice and 99.5 °C in steam at standard atmospheric pressure. It reads 25.5 °C in a cup of water. Find the actual temperature of the water.',
    r'$\theta=\dfrac{25.5-0.5}{99.5-0.5}\times100$ °C (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{25.5-0.5}{99.5-0.5}\times100$ °C (1M) $=%s$ (1A)' % C(v)))

e0, e1, e = 0.02, 4.12, 2.07
v = th(e0, e1, e)
Q.append(s(2, 2, 3,
    r'一名學生用熱電偶和毫伏特計量度溫度，冷接點放在熔化中的冰中。熱接點在熔化中的冰中時毫伏特計讀 0.02 mV（零誤差），在標準大氣壓下的蒸汽中讀 4.12 mV。熱接點放在一杯水中時讀 2.07 mV。假設讀數隨溫度線性改變，求水的溫度。',
    r'A student measures temperature with a thermocouple and a millivoltmeter, with the cold junction in melting ice. With the hot junction in melting ice the millivoltmeter reads 0.02 mV (zero error), and in steam at standard atmospheric pressure it reads 4.12 mV. With the hot junction in a cup of water it reads 2.07 mV. Assuming the reading varies linearly with temperature, find the temperature of the water.',
    r'$\theta=\dfrac{2.07-0.02}{4.12-0.02}\times100$ °C (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{2.07-0.02}{4.12-0.02}\times100$ °C (1M) $=%s$ (1A)' % C(v)))

b0, slope, L = 3.4, 0.152, 12.5
v = (L - b0) / slope
Q.append(s(1, 2, 3,
    r'一名學生由實驗數據畫出某液柱溫度計的 $L$–$\theta$ 最佳擬合直線，求得 $L$ 軸截距為 3.4 cm，斜率為 0.152 cm °C$^{-1}$。液柱長 12.5 cm 時，溫度是多少？',
    r'From experimental data, a student draws the best-fit straight line of $L$ against $\theta$ for a liquid-in-glass thermometer. The intercept on the $L$-axis is 3.4 cm and the slope is 0.152 cm °C$^{-1}$. What is the temperature when the column is 12.5 cm long?',
    r'$\theta=\dfrac{12.5-3.4}{0.152}$ (1M) $=%s$ (1A)' % C(v), r'$\theta=\dfrac{12.5-3.4}{0.152}$ (1M) $=%s$ (1A)' % C(v)))

t0, tt = 82.0, 77.5
Q.append(s(3, 2, 3,
    r'一小杯熱水原本是 82.0 °C（以感應部分非常細小的探頭量得）。一名學生把一支在室溫的大玻璃泡溫度計放進水中，讀數穩定在 77.5 °C。求這次量度的百分誤差，並說出誤差的主要原因。',
    r'A small cup of hot water is originally at 82.0 °C (measured with a probe having a very small sensing part). A student puts a large-bulb thermometer at room temperature into the water and the reading becomes steady at 77.5 °C. Find the percentage error of this measurement and state the main cause of the error.',
    r'百分誤差 $=\dfrac{82.0-77.5}{82.0}\times100\%%=%s\%%$ (1A)；溫度計從水吸收熱量，令少量的水溫度下降 (1)。' % sf((t0 - tt) / t0 * 100, 2),
    r'Percentage error $=\dfrac{82.0-77.5}{82.0}\times100\%%=%s\%%$ (1A); the thermometer absorbs heat from the small amount of water, lowering its temperature (1).' % sf((t0 - tt) / t0 * 100, 2)))


# =====================================================================
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    from collections import Counter
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    want = {('fix', 'MC'): 25, ('fix', 'SQ'): 15, ('fix', 'S'): 10, ('exp', 'MC'): 25, ('exp', 'SQ'): 15, ('exp', 'S'): 10}
    assert dict(cnt) == want, cnt
    dd = Counter(q['diff'] for q in Q)
    assert 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(10 <= ans[x] <= 15 for x in 'ABCD'), ans
    return dd, ans


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
