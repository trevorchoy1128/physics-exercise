# A5 新題（批次 A5-b2）：壓強定律、查理定律、氣體壓強與絕對零度（p–T、V–T 圖像，選定律）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math

TOPICS = {'pt': {'zh': '壓強定律', 'en': 'Pressure law'},
          'vt': {'zh': '查理定律', 'en': "Charles' law"},
          'kelvin': {'zh': '氣體壓強與絕對零度', 'en': 'Gas pressure and absolute zero'}}
T = 'pt'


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


def sn(x, n=3):
    """有效數字，負號用 −（正文用）。"""
    return sf(x, n).replace('-', '−')


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, n - 1) >= 10:
        e += 1; m = x / 10 ** e
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    if s in ('-0', ''):
        s = '0'
    return s.replace('-', '−')


def gm(x):
    """數式內用（負號用 -）。"""
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s == '-0' else s


def K(c):
    return c + 273


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
W = {'zh': {'water': '水', 'air': '空氣', 'gauge': '壓強計', 'heat': '加熱', 'flask': '燒瓶', 'gas': '氣體',
            'piston': '活塞（可自由移動）', 'acid': '濃硫酸', 'aircol': '空氣柱', 'ruler': '米尺', 'cap': '毛細管',
            'can': '噴霧罐', 'cork': '木塞', 'stop': '擋塊', 'plunger': '柱塞', 'seal': '封口', 'bulbgas': '氬氣',
            'thermo': '溫度計', 'stir': '攪拌器', 'atm': '大氣', 'tube': '短管', 'bottle': '玻璃瓶', 'lid': '瓶蓋',
            'open': '開口'},
     'en': {'water': 'water', 'air': 'air', 'gauge': 'pressure gauge', 'heat': 'heat', 'flask': 'flask', 'gas': 'gas',
            'piston': 'piston (free to move)', 'acid': 'conc. sulphuric acid', 'aircol': 'air column', 'ruler': 'metre rule',
            'cap': 'capillary tube', 'can': 'aerosol can', 'cork': 'cork', 'stop': 'stopper', 'plunger': 'plunger',
            'seal': 'sealed', 'bulbgas': 'argon', 'thermo': 'thermometer', 'stir': 'stirrer', 'atm': 'atmosphere',
            'tube': 'short tube', 'bottle': 'glass bottle', 'lid': 'lid', 'open': 'open end'}}


def beaker(x, y, w, h, lev, fill='gray!15'):
    s = r'\fill[%s] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x, y, x + w, y + lev)
    s += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + h, x, y, x + w, y, x + w, y + h)
    s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + lev, x + w, y + lev)
    return s


def heat_arrow(x, y, L):
    return (r'\draw[-{Stealth[length=2mm]},line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y - 0.65, x, y - 0.08) +
            r'\node[right] at (%.3f,%.3f) {%s};' % (x + 0.05, y - 0.45, W[L]['heat']))


def gauge(x, y, r=0.42):
    s = r'\draw[fill=white,line width=0.8pt] (%.3f,%.3f) circle (%.3f);' % (x, y, r)
    for a in range(210, -31, -30):
        c, sn_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x + 0.78 * r * c, y + 0.78 * r * sn_, x + r * c, y + r * sn_)
    s += r'\draw[-{Stealth[length=1.4mm]},line width=0.6pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x + 0.6 * r * math.cos(math.radians(60)), y + 0.6 * r * math.sin(math.radians(60)))
    s += r'\node[font=\scriptsize] at (%.3f,%.3f) {kPa};' % (x, y - 0.45 * r)
    return s


def fig_flask(L, heat=True, label=None):
    """定容：燒瓶內的空氣浸在水浴中，以短管接壓強計；有溫度計。"""
    t = W[L]
    b = PIC + beaker(0, 0, 3.6, 2.9, 2.4)
    cx, cy, R = 1.45, 1.05, 0.7
    xl, xr = cx + R * math.cos(math.radians(100)), cx + R * math.cos(math.radians(80))
    yt = cy + R * math.sin(math.radians(80))
    b += r'\fill[white] (%.3f,%.3f) rectangle (%.3f,3.2);' % (xl, yt - 0.05, xr)
    b += r'\draw[line width=0.8pt,fill=white] (%.3f,%.3f) arc[start angle=100,end angle=440,radius=%.3f];' % (xl, yt, R)
    b += r'\fill[white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (xl + 0.01, yt - 0.1, xr - 0.01, yt + 0.05)
    b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,3.2) (%.3f,%.3f) -- (%.3f,3.2);' % (xl, yt, xl, xr, yt, xr)
    b += gauge(1.45, 3.62)
    b += r'\node at (1.45,1.0) {%s};' % t['air']
    b += thermometer(2.85, 0.45, 3.1, 0.45)
    b += r'\draw[gray] (1.6,3.62) ++(0.42,0) -- (2.45,3.62) node[right,black] {%s};' % t['gauge']
    b += r'\draw[gray] (3.3,1.9) -- (3.95,1.9) node[right,black] {%s};' % t['water']
    b += r'\draw[gray] (2.93,3.0) -- (3.95,3.0) node[right,black] {%s};' % t['thermo']
    if heat:
        b += heat_arrow(2.3, 0, L)
    if label:
        b += r'\node[right] at (-0.1,-0.95) {%s};' % label
    return b + END


def fig_cap(L, show_l=True, heat=True):
    """查理定律：下端封閉的均勻毛細管，濃硫酸指示液困住空氣柱，旁置米尺，浸在水浴中。"""
    t = W[L]
    b = PIC + beaker(0, 0, 3.6, 3.0, 2.6)
    b += thermometer(0.35, 0.45, 3.1, 0.5)
    x0, x1 = 1.12, 1.34
    # 米尺（在毛細管左邊）
    b += r'\draw[line width=0.6pt,fill=white] (0.68,0.3) rectangle (1.0,3.75);'
    for i in range(0, 33):
        y = 0.4 + i * 0.1
        b += r'\draw[line width=0.3pt] (1.0,%.3f) -- ++(%.3f,0);' % (y, -0.16 if i % 5 == 0 else -0.08)
    b += r'\fill[gray!45] (%.3f,0.45) rectangle (%.3f,2.05);' % (x0, x1)
    b += r'\fill[black] (%.3f,2.05) rectangle (%.3f,2.35);' % (x0, x1)
    b += r'\fill[white] (%.3f,2.35) rectangle (%.3f,3.55);' % (x0, x1)
    b += r'\draw[line width=0.7pt] (%.3f,3.55) -- (%.3f,0.45) arc[start angle=180,end angle=360,radius=0.11] -- (%.3f,3.55);' % (x0, x0, x1)
    air = t['aircol'] + ('（長度 $l$）' if L == 'zh' else ' (length $l$)') if show_l else t['aircol']
    b += r'\draw[gray] (0.84,3.75) -- (0.84,4.0) -- (3.95,4.0) node[right,black] {%s};' % t['ruler']
    b += r'\draw[gray] (%.3f,2.2) -- (3.95,2.9) node[right,black] {%s};' % (x1, t['acid'])
    b += r'\draw[gray] (%.3f,1.25) -- (3.95,1.7) node[right,black] {%s};' % (x1 - 0.05, air)
    b += r'\draw[gray] (3.3,0.8) -- (3.95,0.8) node[right,black] {%s};' % t['water']
    if heat:
        b += heat_arrow(2.2, 0, L)
    return b + END


def fig_cyl(L, gl=2.6, total=None, stop=None, lab_len=None, lab_stop=None, wall=4.8):
    """水平氣缸，左端封閉，右端開口；活塞可自由移動（無摩擦）。stop：擋塊 x 位置。"""
    t = W[L]
    h = 1.3
    b = PIC
    b += r'\fill[gray!25] (0,0) rectangle (%.3f,%.3f);' % (gl, h)
    b += r'\draw[line width=1.2pt] (%.3f,%.3f) -- (0,%.3f) -- (0,0) -- (%.3f,0);' % (wall, h, h, wall)
    b += r'\draw[line width=0.7pt,fill=gray!70] (%.3f,0.02) rectangle (%.3f,%.3f);' % (gl, gl + 0.25, h - 0.02)
    b += r'\draw[line width=0.7pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (gl + 0.25, h / 2, gl + 1.1, h / 2)
    b += r'\node at (%.3f,%.3f) {%s};' % (gl / 2, h / 2, t['gas'])
    b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) node[above,black] {%s};' % (gl + 0.12, h - 0.05, gl + 0.4, h + 0.45, t['piston'])
    if stop is not None:
        b += r'\draw[dashed,line width=0.6pt] (%.3f,0.02) rectangle (%.3f,%.3f);' % (stop, stop + 0.25, h - 0.02)
        sx = stop + 0.25
        b += r'\fill[black] (%.3f,%.3f) rectangle (%.3f,%.3f) (%.3f,0) rectangle (%.3f,0.18);' % (sx, h - 0.18, sx + 0.15, h, sx, sx + 0.15)
        b += r'\draw[gray] (%.3f,0.09) -- (%.3f,-0.35) node[below,black] {%s};' % (sx + 0.15, sx + 0.55, t['stop'])
    if lab_len:
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,-0.35) -- (%.3f,-0.35) node[midway,below,inner sep=2pt] {%s};' % (gl, lab_len)
    if lab_stop:
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,-1.05) -- (%.3f,-1.05) node[midway,below,inner sep=2pt] {%s};' % (stop, lab_stop)
        b += r'\draw[gray] (%.3f,0) -- (%.3f,-1.15);' % (stop, stop)
    return b + END


def fig_syringe(L):
    """出口封住的注射器豎直浸在水浴中，柱塞可自由移動（摩擦可略）。"""
    t = W[L]
    b = PIC + beaker(0, 0, 3.4, 2.6, 2.2)
    b += r'\fill[white] (0.9,1.55) rectangle (1.5,2.95);'
    b += r'\fill[gray!45] (0.9,0.55) rectangle (1.5,1.55);'
    b += r'\draw[line width=0.8pt] (0.9,2.95) -- (0.9,0.55) -- (1.12,0.55) -- (1.12,0.35) -- (1.28,0.35) -- (1.28,0.55) -- (1.5,0.55) -- (1.5,2.95);'
    b += r'\fill[black] (1.08,0.25) rectangle (1.32,0.37);'
    b += r'\draw[line width=0.7pt,fill=gray!80] (0.92,1.55) rectangle (1.48,1.75);'
    b += r'\draw[line width=0.8pt] (1.2,1.75) -- (1.2,3.35) (0.85,3.35) -- (1.55,3.35);'
    b += thermometer(2.55, 0.45, 3.0, 0.55)
    b += r'\draw[gray] (1.3,1.0) -- (3.75,1.0) node[right,black] {%s};' % t['air']
    b += r'\draw[gray] (1.45,1.65) -- (3.75,1.75) node[right,black] {%s};' % t['plunger']
    b += r'\draw[gray] (1.2,0.31) -- (0.4,-0.25) node[left,black] {%s};' % t['seal']
    b += r'\draw[gray] (3.1,2.0) -- (3.75,2.4) node[right,black] {%s};' % t['water']
    return b + END


def fig_can(L, text=None):
    """噴霧罐（剛性）。"""
    t = W[L]
    b = PIC
    b += r'\draw[line width=0.9pt] (0,0) rectangle (1.4,2.6);'
    b += r'\draw[line width=0.9pt] (0,2.6) .. controls (0.1,3.0) and (1.3,3.0) .. (1.4,2.6);'
    b += r'\draw[line width=0.8pt,fill=gray!60] (0.55,2.9) rectangle (0.85,3.2);'
    b += r'\draw[line width=0.6pt] (0.85,3.1) -- (1.0,3.1);'
    b += r'\fill[gray!20] (0.05,0.05) rectangle (1.35,2.55);'
    b += r'\node at (0.7,1.3) {%s};' % t['gas']
    b += r'\node[below] at (0.7,-0.05) {%s};' % t['can']
    if text:
        b += r'\node[draw,align=left,font=\footnotesize,right] at (1.9,1.6) {%s};' % text
    return b + END


def fig_bottle(L, lab_area=None):
    """以木塞塞住的玻璃瓶。"""
    t = W[L]
    b = PIC
    b += r'\draw[line width=0.9pt] (0.5,2.4) -- (0.5,1.9) .. controls (0.5,1.6) and (0,1.6) .. (0,1.2) -- (0,0) -- (1.6,0) -- (1.6,1.2) .. controls (1.6,1.6) and (1.1,1.6) .. (1.1,1.9) -- (1.1,2.4);'
    b += r'\draw[line width=0.8pt,fill=gray!60] (0.48,2.1) rectangle (1.12,2.75);'
    b += r'\node at (0.8,0.7) {%s};' % t['air']
    b += r'\draw[gray] (1.12,2.5) -- (1.9,2.5) node[right,black] {%s};' % t['cork']
    if lab_area:
        b += r'\draw[gray] (1.6,0.7) -- (1.9,0.7) node[right,black] {%s};' % t['bottle']
    return b + END


def fig_bulb(L, extra=None):
    t = W[L]
    b = PIC + bulb(0, 0, 2.0)
    b += r'\draw[gray] (0.35,0.35) -- (1.3,0.8) node[right,black] {%s};' % t['bulbgas']
    if extra:
        b += r'\node[right,align=left,font=\footnotesize] at (1.3,-0.6) {%s};' % extra
    return b + END


def table(rows, hw=2.4, cw=1.4, rh=0.62):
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


def graph(xmin, xmax, xmaj, ymax, ymaj, xlab, ylab, curves, u=1.0, minor=5, labels=(), grid=True, pts=(), xt=None):
    """方格線圖（兩軸每主格同為 u cm，小格正方形）。y 由 0 起；xmin 可為負，縱軸畫在 x = 0。
    curves: [(點列, 選項)]；labels: [(x, y, 文字, 位置)]；pts：數據點 (x, y)。"""
    X = lambda v: (v - xmin) / xmaj * u
    Y = lambda v: v / ymaj * u
    nx, ny = round((xmax - xmin) / xmaj), round(ymax / ymaj)
    b = PIC
    if grid:
        s = u / minor
        b += r'\draw[gray!35,line width=0.2pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (s, nx * u, ny * u)
        b += r'\draw[gray!70,line width=0.35pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (u, nx * u, ny * u)
    x0 = X(0) if xmin < 0 else 0
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (nx * u + 0.5, xlab)
    b += r'\draw[-{Stealth[length=2mm]}] (%.3f,0) -- (%.3f,%.3f) node[above] {%s};' % (x0, x0, ny * u + 0.5, ylab)
    for i in range(0, nx + 1):
        v = xmin + i * xmaj
        if abs(v) < 1e-9:
            continue
        b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below] {%s};' % (i * u, (xt or g)(v))
    for j in range(1, ny + 1):
        b += r'\draw (%.3f,%.3f) -- ++(-0.08,0) node[left,fill=white,inner sep=1pt] {%s};' % (x0, j * u, g(j * ymaj))
    b += r'\node[below left] at (%.3f,0) {0};' % x0
    for p, opt in curves:
        b += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in p))
    for x, y in pts:
        b += r'\draw[line width=0.6pt] (%.3f,%.3f) ++(-0.07,-0.07) -- ++(0.14,0.14) ++(-0.14,0) -- ++(0.14,-0.14);' % (X(x), Y(y))
    for x, y, tt, pos in labels:
        b += r'\node[%s] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), tt)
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


def kpa(x, n=3):
    return sf(x, n) + ' kPa'


Q = []
# =====================================================================
# 壓強定律 pt：MC 17
# =====================================================================
T = 'pt'

# pt-MC1 易
p1, c1, c2 = 120, 20, 80
p2 = p1 * K(c2) / K(c1)
Q.append(mc(1,
    r'一個剛性密封容器內的氣體在 20 °C 時的壓強為 120 kPa。容器被加熱至 80 °C，氣體沒有漏出。氣體的最終壓強是多少？',
    r'The gas in a sealed rigid container has a pressure of 120 kPa at 20 °C. The container is heated to 80 °C and no gas escapes. What is the final pressure of the gas?',
    kpa(p2), [kpa(p1 * c2 / c1), kpa(p1 * K(c1) / K(c2)), '120 kPa'], 'B',
    r'容積不變，用壓強定律並以 K 計：$p_2=120\times\dfrac{353}{293}=%s$ kPa。A：用了攝氏溫度 $120\times\dfrac{80}{20}$；C：把溫度比倒轉；D：誤以為容積不變則壓強不變。' % sf(p2),
    r'The volume is constant, so use the pressure law with kelvins: $p_2=120\times\dfrac{353}{293}=%s$ kPa. A: Celsius temperatures used, $120\times\dfrac{80}{20}$; C: temperature ratio inverted; D: constant volume wrongly taken to mean constant pressure.' % sf(p2)))

# pt-MC2 易
Q.append(mc(1,
    r'一定質量的氣體的體積保持不變。氣體的壓強 $p$ 與下列哪一個量成正比？',
    r'The volume of a fixed mass of gas is kept constant. The pressure $p$ of the gas is directly proportional to which of the following?',
    ('開氏溫度 $T$', 'the kelvin temperature $T$'),
    [('攝氏溫度 $\\theta$', 'the Celsius temperature $\\theta$'),
     ('開氏溫度的倒數 $\\dfrac{1}{T}$', 'the reciprocal of the kelvin temperature, $\\dfrac{1}{T}$'),
     ('攝氏溫度的平方 $\\theta^2$', 'the square of the Celsius temperature, $\\theta^2$')], 'D',
    r'壓強定律：定容下 $p\propto T$（$T$ 以 K 計）。$p$ 與 $\theta$ 成線性關係，但 $\theta=0$ °C 時 $p\neq0$，所以不是正比。',
    r'Pressure law: at constant volume $p\propto T$ ($T$ in K). $p$ varies linearly with $\theta$, but $p\neq0$ at $\theta=0$ °C, so it is not direct proportion.'))

# pt-MC3 易：飯盒
c1, c2, p1 = 25, 85, 101
p2 = p1 * K(c2) / K(c1)
Q.append(mc(1,
    r'一個蓋緊的膠飯盒內有 25 °C、101 kPa 的空氣。飯盒被放入微波爐加熱，盒內空氣的溫度升至 85 °C。假設飯盒的容積不變及沒有空氣漏出，盒內空氣的壓強變為多少？',
    r'A tightly closed plastic lunch box contains air at 25 °C and 101 kPa. The box is heated in a microwave oven and the air inside reaches 85 °C. Assuming the volume of the box is unchanged and no air leaks out, what does the pressure of the air become?',
    kpa(p2), [kpa(p1 * c2 / c1), kpa(p1 * K(c1) / K(c2)), kpa(p1 + (c2 - c1))], 'C',
    r'$p_2=101\times\dfrac{358}{298}=%s$ kPa。A：用攝氏溫度；B：溫度比倒轉；D：誤以為每升 1 °C 壓強增加 1 kPa。' % sf(p2),
    r'$p_2=101\times\dfrac{358}{298}=%s$ kPa. A: Celsius temperatures used; B: temperature ratio inverted; D: wrongly assumes the pressure rises by 1 kPa per °C.' % sf(p2)))

# pt-MC4 中：p–T 圖外推
gr = graph(0, 300, 100, 150, 50, r'$T$ / K', r'$p$ / kPa', [([(0, 0), (300, 120)], 'thick')], u=1.2, pts=[(300, 120)])
p450 = 120 * 450 / 300
Q.append(mc(2,
    r'下圖顯示一個剛性容器內一定質量的氣體的壓強 $p$ 隨溫度 $T$ 的變化（只畫至 300 K）。若氣體被加熱至 450 K，其壓強是多少？',
    r'The graph shows how the pressure $p$ of a fixed mass of gas in a rigid container varies with temperature $T$ (drawn up to 300 K only). If the gas is heated to 450 K, what is its pressure?',
    kpa(p450), [kpa(120 * 300 / 450, 2), kpa(120 + 150), kpa(240)], 'D',
    r'由圖，300 K 時 $p=120$ kPa，線穿過原點，$p\propto T$：$p=120\times\dfrac{450}{300}=%s$ kPa。A：比例倒轉；B：把 150 K 的升幅直接當作 150 kPa；C：誤以為溫度升高壓強便加倍。' % sf(p450),
    r'From the graph, $p=120$ kPa at 300 K and the line passes through the origin, so $p\propto T$: $p=120\times\dfrac{450}{300}=%s$ kPa. A: ratio inverted; B: the 150 K rise taken as a 150 kPa rise; C: pressure wrongly assumed to double.' % sf(p450),
    fig=gr))

# pt-MC5 中：求溫度
p1, c1, p2 = 150, 27, 200
T2 = K(c1) * p2 / p1
Q.append(mc(2,
    r'一個密封鋼罐內的氣體在 27 °C 時的壓強為 150 kPa。要令壓強升至 200 kPa，氣體須被加熱至甚麼溫度？',
    r'The gas in a sealed steel tank has a pressure of 150 kPa at 27 °C. To what temperature must the gas be heated so that its pressure rises to 200 kPa?',
    '%s °C' % g(T2 - 273), ['%s °C' % g(c1 * p2 / p1), '%s °C' % g(T2), '%s °C' % g(c1 + p2 - p1)], 'A',
    r'$T_2=300\times\dfrac{200}{150}=%s$ K，即 $%s-273=%s$ °C。B：用攝氏溫度計算；C：求出 K 後沒有換回 °C；D：誤以為每 kPa 對應 1 °C。' % (g(T2), g(T2), g(T2 - 273)),
    r'$T_2=300\times\dfrac{200}{150}=%s$ K, i.e. $%s-273=%s$ °C. B: Celsius used in the ratio; C: answer in K not converted back to °C; D: 1 kPa wrongly taken to correspond to 1 °C.' % (g(T2), g(T2), g(T2 - 273))))

# pt-MC6 中：噴霧罐判斷
Q.append(mc(2,
    r'噴霧罐上印有「切勿放近火源或讓罐溫超過 50 °C」的警告。下列哪些關於罐內氣體的陳述是正確的？\\(1) 罐內氣體溫度上升時，其壓強增加。\\(2) 罐的容積可視為不變，所以可用壓強定律估算壓強的改變。\\(3) 罐溫由 25 °C 升至 50 °C 時，罐內氣體的壓強加倍。',
    r'An aerosol can carries the warning "Keep away from fire. Do not expose to temperatures above 50 °C." Which of the following statements about the gas in the can is/are correct?\\(1) When the temperature of the gas rises, its pressure increases.\\(2) The volume of the can may be taken as constant, so the pressure law can be used to estimate the change in pressure.\\(3) When the temperature of the can rises from 25 °C to 50 °C, the pressure of the gas doubles.',
    st('12'), [st('1'), st('23'), st('123')], 'B',
    r'(1)、(2) 正確：罐是剛性的，定容下 $p\propto T$。(3) 錯：$\dfrac{p_2}{p_1}=\dfrac{323}{298}=%s$，不是 2；溫度要用 K 計。' % sf(323 / 298),
    r'(1) and (2) are correct: the can is rigid, so $p\propto T$ at constant volume. (3) is wrong: $\dfrac{p_2}{p_1}=\dfrac{323}{298}=%s$, not 2; temperatures must be in K.' % sf(323 / 298)))

# pt-MC7 中：輪胎
c1, p1, p2 = 15, 200, 220
T2 = K(c1) * p2 / p1
Q.append(mc(2,
    r'早上 15 °C 時，一個汽車輪胎內空氣的壓強為 200 kPa。汽車行駛一段時間後，胎內空氣的壓強升至 220 kPa。假設輪胎的容積不變及沒有漏氣，胎內空氣的溫度是多少？',
    r'In the morning at 15 °C, the pressure of the air in a car tyre is 200 kPa. After the car has been driven for some time, the pressure rises to 220 kPa. Assuming the volume of the tyre is constant and there is no leakage, what is the temperature of the air in the tyre?',
    '%s °C' % sf(T2 - 273, 2), ['%s °C' % sf(c1 * p2 / p1, 3), '%s °C' % sf(T2, 3), '%s °C' % g(c1 + 20)], 'C',
    r'$T_2=288\times\dfrac{220}{200}=%s$ K，$\theta=%s$ °C。A：用攝氏溫度 $15\times1.1$；B：沒有把 K 換回 °C；D：誤以為壓強升 20 kPa 即溫度升 20 °C。' % (sf(T2, 4), sf(T2 - 273, 2)),
    r'$T_2=288\times\dfrac{220}{200}=%s$ K, $\theta=%s$ °C. A: Celsius used, $15\times1.1$; B: K not converted back to °C; D: a 20 kPa rise wrongly taken as a 20 °C rise.' % (sf(T2, 4), sf(T2 - 273, 2))))

# pt-MC8 中：質量不同 p–T 線斜率
gr8 = {}
for L in ('zh', 'en'):
    gr8['fig_' + L] = graph(0, 400, 100, 300, 100, r'$T$ / K', r'$p$ / kPa',
                            [([(0, 0), (400, 80)], 'thick'), ([(0, 0), (400, 240)], 'thick')], u=1.0,
                            labels=[(400, 80, 'X', 'right'), (400, 240, 'Y', 'right')])
Q.append(mc(2,
    r'兩個相同的剛性容器 X 和 Y 載有同一種氣體。下圖顯示兩者氣體的壓強 $p$ 隨溫度 $T$ 的變化。容器 Y 內氣體的質量是 X 內氣體質量的多少倍？',
    r'Two identical rigid containers X and Y contain the same kind of gas. The graph shows how the pressure $p$ of the gas in each container varies with temperature $T$. How many times is the mass of gas in Y compared with that in X?',
    '3', [r'$\dfrac{1}{3}$', '1', '9'], 'C',
    r'在同一溫度（例如 400 K），Y 的壓強是 X 的 $\dfrac{240}{80}=3$ 倍。兩者體積相同，壓強與氣體分子數目（即質量）成正比，所以 Y 的質量是 X 的 3 倍。A：比例倒轉；B：誤以為兩線都穿過原點便質量相同；D：誤以為與平方有關。',
    r'At the same temperature (e.g. 400 K), the pressure in Y is $\dfrac{240}{80}=3$ times that in X. With equal volumes, the pressure is proportional to the amount (mass) of gas, so the mass in Y is 3 times that in X. A: ratio inverted; B: both lines passing through the origin wrongly taken to mean equal mass; D: a square relation wrongly assumed.',
    **gr8))

# pt-MC9 中：實驗注意事項
Q.append(mc(2,
    r'一名學生用下圖的裝置研究定容下空氣的壓強與溫度的關係。下列哪些做法可以提高實驗的準確度？\\(1) 用短而幼的管把燒瓶接到壓強計。\\(2) 每次讀數前攪拌水，並等待一會兒才讀取壓強計及溫度計。\\(3) 把整個燒瓶浸在水中。',
    r'A student uses the set-up shown to study the relationship between the pressure and the temperature of air at constant volume. Which of the following practices can improve the accuracy of the experiment?\\(1) Using a short, narrow tube to connect the flask to the pressure gauge.\\(2) Stirring the water and waiting for a while before reading the pressure gauge and the thermometer each time.\\(3) Immersing the whole flask in the water.',
    st('123'), [st('12'), st('13'), st('3')], 'A',
    r'(1) 管內的空氣不在水中，溫度與水不同，管愈短愈幼，這部分空氣愈少。(2) 攪拌令水溫均勻，等待令瓶內空氣達到水溫。(3) 整個燒瓶在水中，瓶內所有空氣都與水同溫。三項都正確。',
    r'(1) The air in the tube is outside the water and not at the water temperature; a short, narrow tube keeps this amount small. (2) Stirring gives a uniform water temperature and waiting lets the air reach the water temperature. (3) With the whole flask immersed, all the air in it is at the water temperature. All three are correct.',
    **figs(fig_flask)))

# pt-MC10 中：選定律
Q.append(mc(2,
    r'在下列哪些情況中，可以用壓強定律（$\dfrac{p}{T}$ = 常數）處理容器內的氣體？\\(1) 一個蓋緊的玻璃瓶被放入雪櫃。\\(2) 一個綁緊的氣球被放入雪櫃。\\(3) 一個密封的鋼製氣瓶在陽光下曬熱。',
    r'In which of the following situations can the pressure law ($\dfrac{p}{T}$ = constant) be applied to the gas in the container?\\(1) A tightly closed glass bottle is put into a refrigerator.\\(2) A tied balloon is put into a refrigerator.\\(3) A sealed steel gas cylinder is heated by sunlight.',
    st('13'), [st('1'), st('12'), st('123')], 'B',
    r'壓強定律要求氣體質量及體積不變。玻璃瓶和鋼瓶是剛性的，體積不變，所以 (1)、(3) 適用。氣球冷卻時會收縮，體積改變而壓強約等於大氣壓強，應用查理定律，所以 (2) 不適用。',
    r'The pressure law requires constant mass and constant volume. The glass bottle and the steel cylinder are rigid, so (1) and (3) apply. A balloon shrinks when cooled; its volume changes while its pressure stays about atmospheric, so Charles’ law applies instead and (2) does not.'))

# pt-MC11 中：安全閥
p1, c1, pv = 180, 20, 250
T2 = K(c1) * pv / p1
Tw = K(c1) * p1 / pv
Q.append(mc(2,
    r'一個剛性容器裝有安全閥，當容器內氣體的壓強達到 250 kPa 時，安全閥便會打開。容器內氣體在 20 °C 時的壓強為 180 kPa。氣體被慢慢加熱，安全閥在甚麼溫度時打開？',
    r'A rigid container is fitted with a safety valve which opens when the pressure of the gas inside reaches 250 kPa. The pressure of the gas is 180 kPa at 20 °C. The gas is heated slowly. At what temperature does the valve open?',
    '%s °C' % sf(T2 - 273, 3), ['%s °C' % sf(c1 * pv / p1, 3), '%s °C' % sf(T2, 3), '%s °C' % sn(Tw - 273, 2)], 'B',
    r'$T=293\times\dfrac{250}{180}=%s$ K，$\theta=%s$ °C。A：用攝氏溫度計算；C：沒有換回 °C；D：壓強比倒轉。' % (sf(T2, 4), sf(T2 - 273, 3)),
    r'$T=293\times\dfrac{250}{180}=%s$ K, $\theta=%s$ °C. A: Celsius used; C: not converted back to °C; D: pressure ratio inverted.' % (sf(T2, 4), sf(T2 - 273, 3))))

# pt-MC12 易：攝氏陷阱
r = K(200) / K(100)
Q.append(mc(1,
    r'一個剛性密封容器內的氣體由 100 °C 被加熱至 200 °C。氣體的最終壓強是原來壓強的多少倍？',
    r'The gas in a sealed rigid container is heated from 100 °C to 200 °C. How many times is the final pressure of the gas compared with the original pressure?',
    sf(r), ['2.00', sf(1 / r), '1.00'], 'D',
    r'$\dfrac{p_2}{p_1}=\dfrac{T_2}{T_1}=\dfrac{473}{373}=%s$。A：攝氏溫度加倍不等於開氏溫度加倍；B：比例倒轉；C：誤以為定容時壓強不變。' % sf(r),
    r'$\dfrac{p_2}{p_1}=\dfrac{T_2}{T_1}=\dfrac{473}{373}=%s$. A: doubling the Celsius temperature does not double the kelvin temperature; B: ratio inverted; C: constant volume wrongly taken to mean constant pressure.' % sf(r)))

# pt-MC13 難：由壓強升幅求原壓強
dp, c1, dT = 12, 27, 30
p1 = dp * K(c1) / dT
Q.append(mc(3,
    r'一個剛性容器內的氣體原來的溫度為 27 °C。氣體的溫度升高 30 K 後，壓強增加了 12 kPa。氣體原來的壓強是多少？',
    r'The gas in a rigid container is originally at 27 °C. When its temperature is raised by 30 K, its pressure increases by 12 kPa. What was the original pressure of the gas?',
    kpa(p1), [kpa(dp * c1 / dT), kpa(dp * K(c1 + dT) / dT), kpa(dp * 273 / dT)], 'A',
    r'$p\propto T$，所以 $\dfrac{\Delta p}{p_1}=\dfrac{\Delta T}{T_1}$：$p_1=12\times\dfrac{300}{30}=%s$ kPa。B：用攝氏溫度 27；C：用了最終溫度 330 K（得出的是最終壓強）；D：用了 273 K。' % sf(p1),
    r'Since $p\propto T$, $\dfrac{\Delta p}{p_1}=\dfrac{\Delta T}{T_1}$: $p_1=12\times\dfrac{300}{30}=%s$ kPa. B: Celsius value 27 used; C: final temperature 330 K used (this gives the final pressure); D: 273 K used.' % sf(p1)))

# pt-MC14 難：質量加倍後的 p–θ 線
gr14 = graph(-300, 100, 100, 150, 50, r'$\theta$ / °C', r'$p$ / kPa',
             [([(-273, 0), (0, 60)], 'thick,dashed'), ([(0, 60), (100, 60 * 373 / 273)], 'thick')], u=1.1,
             labels=[(100, 60 * 373 / 273, 'L', 'right')])
Q.append(mc(3,
    r'下圖中的線 L 顯示一個剛性容器內一定質量的氣體的壓強 $p$ 隨攝氏溫度 $\theta$ 的變化，虛線為外推部分。若在同一容器內改放兩倍質量的同一種氣體再重做實驗，所得的線會怎樣？',
    r'In the graph, line L shows how the pressure $p$ of a fixed mass of gas in a rigid container varies with the Celsius temperature $\theta$; the dashed part is the extrapolation. If the experiment is repeated with twice the mass of the same gas in the same container, what will the new line be like?',
    ('斜率加倍，外推後仍與 $\\theta$ 軸交於 −273 °C', 'Its slope is doubled and, when extrapolated, it still meets the $\\theta$-axis at −273 °C'),
    [('斜率不變，整條線向上移 60 kPa', 'Its slope is unchanged and the whole line shifts up by 60 kPa'),
     ('斜率加倍，外推後與 $\\theta$ 軸交於 −546 °C', 'Its slope is doubled and, when extrapolated, it meets the $\\theta$-axis at −546 °C'),
     ('斜率加倍，並穿過原點', 'Its slope is doubled and it passes through the origin')], 'B',
    r'質量加倍，同一溫度下壓強加倍，所以 0 °C 時壓強由 60 kPa 變為 120 kPa，斜率也加倍。但任何質量的氣體在 −273 °C（0 K）時壓強都外推為零，所以線仍與 $\theta$ 軸交於 −273 °C。D：在 $p$–$\theta$ 圖上線不會穿過原點（0 °C 時壓強不為零）。',
    r'Doubling the mass doubles the pressure at every temperature, so the pressure at 0 °C becomes 120 kPa instead of 60 kPa and the slope doubles. For any mass of gas the pressure extrapolates to zero at −273 °C (0 K), so the line still meets the $\theta$-axis at −273 °C. D: on a $p$–$\theta$ graph the line does not pass through the origin (the pressure is not zero at 0 °C).',
    fig=gr14))

# pt-MC15 難：瓶蓋所需力
c1, c2, pa, A = 35, 5, 101, 50e-4
p2 = pa * K(c2) / K(c1)
F = (pa - p2) * 1e3 * A
Q.append(mc(3,
    r'一個玻璃瓶在 35 °C 時被蓋緊，瓶內空氣的壓強等於大氣壓強 101 kPa。瓶被放入 5 °C 的雪櫃，冷卻後瓶內空氣的溫度為 5 °C。瓶蓋的面積為 50 cm$^2$，瓶的容積不變。瓶內外空氣對瓶蓋的合力是多少？',
    r'A glass bottle is tightly closed at 35 °C, with the air inside at atmospheric pressure, 101 kPa. The bottle is put into a refrigerator at 5 °C, and the air inside cools to 5 °C. The area of the lid is 50 cm$^2$ and the volume of the bottle is constant. What is the resultant force on the lid due to the air inside and outside the bottle?',
    '%s N' % sf(F, 3), ['%s N' % sf(p2 * 1e3 * A, 3), '%s N' % sf((pa - pa * c2 / c1) * 1e3 * A, 3), '%s N' % sf((pa - p2) * 1e3 * 50e-2, 3)], 'D',
    r'$p_2=101\times\dfrac{278}{308}=%s$ kPa；壓強差 $=101-%s=%s$ kPa；合力 $F=\Delta p\,A=(%s\times10^{3})(50\times10^{-4})=%s$ N，指向瓶內。A：只計瓶內空氣的力；B：用攝氏溫度；C：面積誤換成 $50\times10^{-2}$ m$^2$。' % (sf(p2), sf(p2), sf(pa - p2), sf(pa - p2), sf(F)),
    r'$p_2=101\times\dfrac{278}{308}=%s$ kPa; pressure difference $=101-%s=%s$ kPa; resultant force $F=\Delta p\,A=(%s\times10^{3})(50\times10^{-4})=%s$ N, directed into the bottle. A: only the force due to the air inside; B: Celsius used; C: area wrongly converted to $50\times10^{-2}$ m$^2$.' % (sf(p2), sf(p2), sf(pa - p2), sf(pa - p2), sf(F))))

# pt-MC16 易：四條線
gr16 = {}
for L in ('zh', 'en'):
    gr16['fig_' + L] = graph(-300, 200, 100, 200, 50, r'$\theta$ / °C', r'$p$ / kPa',
        [([(0, 0), (150, 200)], 'thick'), ([(-273, 0), (200, 100 * 473 / 273)], 'thick'),
         ([(-300, 60), (200, 60)], 'thick'), ([(-200, 0), (50, 200)], 'thick')], u=0.9,
        labels=[(150, 200, 'P', 'right'), (200, 100 * 473 / 273, 'Q', 'right'), (200, 60, 'R', 'right'), (50, 200, 'S', 'left')])
Q.append(mc(1,
    r'下圖中的 P、Q、R、S 四條線，哪一條最能表示一定質量的氣體在定容下的壓強 $p$ 隨攝氏溫度 $\theta$ 的變化？',
    r'Which of the lines P, Q, R and S in the graph best represents how the pressure $p$ of a fixed mass of gas at constant volume varies with the Celsius temperature $\theta$?',
    'Q', ['P', 'R', 'S'], 'B',
    r'定容下 $p\propto T$，$T=\theta+273$，所以 $p$–$\theta$ 線是直線，延長後與 $\theta$ 軸交於 −273 °C，即線 Q。P 穿過 0 °C（誤以為 $p\propto\theta$）；R 表示壓強不變；S 交於 −200 °C。',
    r'At constant volume $p\propto T$ with $T=\theta+273$, so the $p$–$\theta$ graph is a straight line meeting the $\theta$-axis at −273 °C when extended, i.e. line Q. P passes through 0 °C (wrongly assuming $p\propto\theta$); R shows a constant pressure; S meets the axis at −200 °C.',
    **gr16))

# pt-MC17 中：燈泡充氣壓強
pmax, c_op, c_fill = 101, 127, 20
pf = pmax * K(c_fill) / K(c_op)
Q.append(mc(2,
    r'燈泡內充有氬氣。燈泡亮着時氬氣的溫度為 127 °C，此時氬氣的壓強不可超過 101 kPa。燈泡在 20 °C 時封口，封口時氬氣的壓強最大可以是多少？假設燈泡的容積不變。',
    r'A light bulb is filled with argon. When the bulb is lit, the argon is at 127 °C and its pressure must not exceed 101 kPa. The bulb is sealed at 20 °C. What is the maximum pressure of the argon when the bulb is sealed? Assume the volume of the bulb is constant.',
    kpa(pf), [kpa(pmax * c_fill / c_op), kpa(pmax * K(c_op) / K(c_fill)), '101 kPa'], 'C',
    r'$p_{20}=101\times\dfrac{293}{400}=%s$ kPa。A：用攝氏溫度；B：比例倒轉（得出的是 127 °C 時的壓強，若在 20 °C 時充至 101 kPa）；D：忽略溫度改變。' % sf(pf),
    r'$p_{20}=101\times\dfrac{293}{400}=%s$ kPa. A: Celsius used; B: ratio inverted (this would be the pressure at 127 °C if filled to 101 kPa at 20 °C); D: temperature change ignored.' % sf(pf),
    **figs(fig_bulb)))

# =====================================================================
# 壓強定律 pt：SQ 10
# =====================================================================
T = 'pt'

# pt-SQ1 中：燒瓶裝置 + 數據表
p0 = 95.0
th = [20, 40, 60, 80]
pp = [p0 * K(c) / 273 for c in th]
rows = [(r'$\theta$ / °C', [g(c) for c in th]), (r'$p$ / kPa', [sf(x, 3) for x in pp])]
ratio = [x / K(c) for x, c in zip(pp, th)]
p100 = p0 * 373 / 273
Q.append(sq(2,
    r'一名學生用圖 1 的裝置研究定容下燒瓶內空氣的壓強 $p$ 與溫度 $\theta$ 的關係。',
    r'A student uses the set-up in Figure 1 to study how the pressure $p$ of the air in a flask varies with temperature $\theta$ at constant volume.',
    [P(2, 3, r'寫出實驗中兩個為提高準確度而採取的做法。', r'State two practices that improve the accuracy of the experiment.',
       r'任何兩項：整個燒瓶浸在水中 \quad 1\\用短而幼的管接壓強計 \quad 1\\讀數前攪拌水並等待瓶內空氣達到水溫 \quad 1',
       r'Any two: immerse the whole flask in the water \quad 1\\use a short, narrow connecting tube \quad 1\\stir the water and wait for the air to reach the water temperature before taking readings \quad 1', '1+1'),
     P(3, 4, r'下表是實驗所得的數據。把各溫度換算為 K，並計算每組數據的 $\dfrac{p}{T}$，從而說明數據符合壓強定律。', r'The table shows the results. Convert each temperature to K and calculate $\dfrac{p}{T}$ for each set of data. Hence show that the data obey the pressure law.',
       r'$T$ = %s K \quad 1\\$\dfrac{p}{T}$ 全部約為 %s kPa K$^{-1}$ \quad 1M\\$\dfrac{p}{T}$ 是常數，即 $p\propto T$，符合壓強定律 \quad 1A' % ('、'.join(g(K(c)) for c in th), sf(ratio[0], 3)),
       r'$T$ = %s K \quad 1\\$\dfrac{p}{T}$ is about %s kPa K$^{-1}$ in every case \quad 1M\\$\dfrac{p}{T}$ is constant, i.e. $p\propto T$, which is the pressure law \quad 1A' % (', '.join(g(K(c)) for c in th), sf(ratio[0], 3)), '1+1M+1A'),
     P(2, 2, r'預測水沸騰（100 °C）時燒瓶內空氣的壓強。', r'Predict the pressure of the air in the flask when the water boils (100 °C).',
       r'$p=%s\times373=%s$ kPa \quad 1M+1A' % (sf(ratio[0], 3), sf(p100, 3)),
       r'$p=%s\times373=%s$ kPa \quad 1M+1A' % (sf(ratio[0], 3), sf(p100, 3)), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_flask)))
Q[-1]['parts'][1]['fig'] = table(rows)

# pt-SQ2 易：輪胎
c1, p1, p2 = 12, 230, 250
T2 = K(c1) * p2 / p1
Q.append(sq(1,
    r'清晨氣溫為 12 °C 時，一個汽車輪胎內空氣的壓強為 230 kPa。長途行駛後，胎內空氣的壓強升至 250 kPa。假設輪胎的容積保持不變。',
    r'In the early morning when the air temperature is 12 °C, the pressure of the air in a car tyre is 230 kPa. After a long journey, the pressure of the air in the tyre rises to 250 kPa. Assume that the volume of the tyre remains constant.',
    [P(1, 1, r'寫出除容積外，計算時要假設保持不變的另一個量。', r'Apart from the volume, state one other quantity that must be assumed constant in the calculation.',
       r'胎內空氣的質量（沒有漏氣）\quad 1', r'the mass of air in the tyre (no leakage) \quad 1', '1'),
     P(3, 3, r'求行駛後胎內空氣的溫度，以 °C 表示。', r'Find the temperature of the air in the tyre after the journey, in °C.',
       r'$T_1=12+273=285$ K \quad 1\\$T_2=285\times\dfrac{250}{230}=%s$ K \quad 1M\\$\theta_2=%s$ °C \quad 1A' % (sf(T2, 4), sf(T2 - 273, 2)),
       r'$T_1=12+273=285$ K \quad 1\\$T_2=285\times\dfrac{250}{230}=%s$ K \quad 1M\\$\theta_2=%s$ °C \quad 1A' % (sf(T2, 4), sf(T2 - 273, 2)), '1+1M+1A'),
     P(1, 2, r'司機應在行車前還是行車後檢查胎壓？試加以解釋。', r'Should the driver check the tyre pressure before or after driving? Explain.',
       r'行車前（輪胎冷卻時）：行車後胎內空氣溫度較高，壓強讀數會偏高 \quad 1',
       r'Before driving (when the tyre is cold): after driving, the air is hotter and the pressure reading is higher than normal \quad 1', '1')]))

# pt-SQ3 中：噴霧罐
c1, p1, c2, pb = 25, 300, 50, 600
p2 = p1 * K(c2) / K(c1)
Tb = K(c1) * pb / p1
Q.append(sq(2,
    r'圖 1 顯示一個噴霧罐。罐內氣體在 25 °C 時的壓強為 300 kPa。假設罐的容積不變，且罐內氣體的質量不變。',
    r'Figure 1 shows an aerosol can. The pressure of the gas in the can is 300 kPa at 25 °C. Assume that the volume of the can and the mass of gas inside are constant.',
    [P(2, 2, r'求罐溫升至 50 °C 時罐內氣體的壓強。', r'Find the pressure of the gas when the can is heated to 50 °C.',
       r'$p_2=300\times\dfrac{323}{298}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p2), r'$p_2=300\times\dfrac{323}{298}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p2), '1M+1A'),
     P(2, 2, r'罐內壓強達到 600 kPa 時罐會爆裂。求罐會爆裂的溫度，以 °C 表示。', r'The can bursts when the pressure inside reaches 600 kPa. Find the temperature, in °C, at which the can bursts.',
       r'$T=298\times\dfrac{600}{300}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (g(Tb), g(Tb - 273)), r'$T=298\times\dfrac{600}{300}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (g(Tb), g(Tb - 273)), '1M+1A'),
     P(1, 2, r'一名學生說：「罐溫由 25 °C 升至 50 °C，溫度加倍，所以壓強也加倍。」指出這說法的錯誤。', r'A student says, "When the can is heated from 25 °C to 50 °C, the temperature doubles, so the pressure also doubles." Point out the mistake in this statement.',
       r'壓強與開氏溫度成正比，298 K 升至 323 K 並非加倍（壓強只增至約 %s 倍）\quad 1' % sf(323 / 298), r'Pressure is proportional to the kelvin temperature; 298 K to 323 K is not a doubling (the pressure rises only by a factor of about %s) \quad 1' % sf(323 / 298), '1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_can)))

# pt-SQ4 難：兩個燒瓶 p–θ 圖
pA0, pB0 = 80, 120
grA = {}
for L in ('zh', 'en'):
    grA['fig_' + L] = graph(-300, 200, 100, 250, 50, r'$\theta$ / °C', r'$p$ / kPa',
        [([(-273, 0), (0, pA0)], 'dashed'), ([(0, pA0), (200, pA0 * 473 / 273)], 'thick'),
         ([(-273, 0), (0, pB0)], 'dashed'), ([(0, pB0), (200, pB0 * 473 / 273)], 'thick')], u=1.0,
        labels=[(200, pA0 * 473 / 273, 'A', 'right'), (200, pB0 * 473 / 273, 'B', 'right')])
pA150 = pA0 * K(150) / 273
Q.append(sq(3,
    r'兩個相同的剛性燒瓶 A 和 B 載有同一種氣體。圖 1 顯示兩者氣體的壓強 $p$ 隨攝氏溫度 $\theta$ 的變化，虛線是把實驗所得的直線外推的部分。',
    r'Two identical rigid flasks A and B contain the same kind of gas. Figure 1 shows how the pressure $p$ of the gas in each flask varies with the Celsius temperature $\theta$. The dashed parts are extrapolations of the experimental straight lines.',
    [P(2, 2, r'兩條線外推後與 $\theta$ 軸交於同一溫度。寫出這溫度，並說明它的意義。', r'Both lines, when extrapolated, meet the $\theta$-axis at the same temperature. State this temperature and explain its significance.',
       r'−273 °C \quad 1\\即絕對零度（0 K），外推至此氣體的壓強為零，與氣體的量無關 \quad 1',
       r'−273 °C \quad 1\\It is absolute zero (0 K), where the extrapolated pressure of the gas is zero, whatever the amount of gas \quad 1', '1+1'),
     P(2, 2, r'求 B 內氣體質量與 A 內氣體質量之比。', r'Find the ratio of the mass of gas in B to that in A.',
       r'0 °C 時 $p_B=120$ kPa，$p_A=80$ kPa \quad 1M\\體積及溫度相同，質量比 $=\dfrac{120}{80}=1.5$ \quad 1A',
       r'At 0 °C, $p_B=120$ kPa and $p_A=80$ kPa \quad 1M\\Same volume and temperature, so mass ratio $=\dfrac{120}{80}=1.5$ \quad 1A', '1M+1A'),
     P(2, 2, r'求 A 內氣體在 150 °C 時的壓強。', r'Find the pressure of the gas in A at 150 °C.',
       r'$p=80\times\dfrac{423}{273}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(pA150), r'$p=80\times\dfrac{423}{273}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(pA150), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1', **grA))

# pt-SQ5 易：p–T 數據表
TT = [250, 300, 350, 400]
pc = 0.36
pv = [pc * x for x in TT]
rows5 = [(r'$T$ / K', [g(x) for x in TT]), (r'$p$ / kPa', [sf(pv[0], 3), sf(pv[1], 3), '?', sf(pv[3], 3)])]
Q.append(sq(1,
    r'下表是一定質量的氣體在剛性容器內，於不同溫度 $T$ 時的壓強 $p$。表中有一個數值未填上。',
    r'The table shows the pressure $p$ of a fixed mass of gas in a rigid container at different temperatures $T$. One value is missing.',
    [P(2, 2, r'計算表中已知各組數據的 $\dfrac{p}{T}$。', r'Calculate $\dfrac{p}{T}$ for each complete set of data in the table.',
       r'$\dfrac{%s}{250}=\dfrac{%s}{300}=\dfrac{%s}{400}=%s$ kPa K$^{-1}$ \quad 1M+1A' % (sf(pv[0], 3), sf(pv[1], 3), sf(pv[3], 3), sf(pc, 2)),
       r'$\dfrac{%s}{250}=\dfrac{%s}{300}=\dfrac{%s}{400}=%s$ kPa K$^{-1}$ \quad 1M+1A' % (sf(pv[0], 3), sf(pv[1], 3), sf(pv[3], 3), sf(pc, 2)), '1M+1A'),
     P(1, 1, r'求 350 K 時的壓強。', r'Find the pressure at 350 K.',
       r'$p=%s\times350=%s$ kPa \quad 1A' % (sf(pc, 2), sf(pv[2], 3)), r'$p=%s\times350=%s$ kPa \quad 1A' % (sf(pc, 2), sf(pv[2], 3)), '1A'),
     P(1, 1, r'若以 $p$ 對 $T$ 作圖，所得的線有甚麼特點？', r'If $p$ is plotted against $T$, what is the feature of the line obtained?',
       r'穿過原點的直線 \quad 1', r'a straight line through the origin \quad 1', '1')],
    fig=table(rows5)))

# pt-SQ6 中：熱水瓶
c1, c2, pa, A = 90, 30, 101, 20e-4
p2 = pa * K(c2) / K(c1)
F = (pa - p2) * 1e3 * A
Q.append(sq(2,
    r'晚上把熱水注入一個保溫瓶後立即蓋緊，此時水面上方空氣的溫度為 90 °C，壓強等於大氣壓強 101 kPa。翌日早上，空氣的溫度降至 30 °C。瓶蓋的面積為 20 cm$^2$。假設瓶內空氣的量及體積不變，並略去水蒸氣的影響。',
    r'Hot water is poured into a vacuum flask at night and the lid is closed immediately. The air above the water is then at 90 °C and at atmospheric pressure, 101 kPa. The next morning the air has cooled to 30 °C. The area of the lid is 20 cm$^2$. Assume that the amount and the volume of the air are constant, and ignore the effect of water vapour.',
    [P(2, 2, r'求翌日早上瓶內空氣的壓強。', r'Find the pressure of the air in the flask the next morning.',
       r'$p_2=101\times\dfrac{303}{363}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p2), r'$p_2=101\times\dfrac{303}{363}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p2), '1M+1A'),
     P(2, 2, r'求瓶內外空氣對瓶蓋的合力。', r'Find the resultant force on the lid due to the air inside and outside the flask.',
       r'$F=(101-%s)\times10^{3}\times20\times10^{-4}$ \quad 1M\\$=%s$ N（向下／向瓶內）\quad 1A' % (sf(p2), sf(F)),
       r'$F=(101-%s)\times10^{3}\times20\times10^{-4}$ \quad 1M\\$=%s$ N (into the flask) \quad 1A' % (sf(p2), sf(F)), '1M+1A'),
     P(1, 2, r'解釋為何翌日早上較難打開瓶蓋。', r'Explain why the lid is harder to open the next morning.',
       r'瓶內壓強低於大氣壓強，大氣把瓶蓋壓緊（合力向瓶內）\quad 1', r'The pressure inside is lower than atmospheric pressure, so the atmosphere pushes the lid in (resultant force inwards) \quad 1', '1')]))

# pt-SQ7 中：燈泡
c1, p1, c2, pm = 20, 70, 300, 110
p2 = p1 * K(c2) / K(c1)
pf = pm * K(c1) / K(c2)
Q.append(sq(2,
    r'圖 1 顯示一個鎢絲燈泡，燈泡內充有氬氣。燈泡在 20 °C 時封口，此時氬氣的壓強為 70 kPa。燈泡亮着時，氬氣的平均溫度為 300 °C。假設燈泡的容積不變。',
    r'Figure 1 shows a filament lamp filled with argon. The lamp is sealed at 20 °C when the pressure of the argon is 70 kPa. When the lamp is lit, the average temperature of the argon is 300 °C. Assume that the volume of the lamp is constant.',
    [P(2, 2, r'求燈泡亮着時氬氣的壓強。', r'Find the pressure of the argon when the lamp is lit.',
       r'$p=70\times\dfrac{573}{293}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p2), r'$p=70\times\dfrac{573}{293}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p2), '1M+1A'),
     P(2, 2, r'設計者要求燈泡亮着時氬氣的壓強不超過 110 kPa。求封口時（20 °C）氬氣的最大壓強。', r'The designer requires the pressure of the argon not to exceed 110 kPa when the lamp is lit. Find the maximum pressure of the argon when the lamp is sealed (at 20 °C).',
       r'$p=110\times\dfrac{293}{573}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(pf), r'$p=110\times\dfrac{293}{573}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(pf), '1M+1A'),
     P(1, 2, r'解釋為何燈泡要在低於大氣壓強的壓強下封口。', r'Explain why the lamp is sealed at a pressure below atmospheric pressure.',
       r'燈泡亮着時氬氣溫度大增，壓強隨之上升；封口壓強低，可避免工作時壓強過高令玻璃破裂 \quad 1',
       r'When lit, the argon gets much hotter and its pressure rises; a low sealing pressure prevents the pressure from becoming too high and breaking the glass \quad 1', '1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_bulb)))

# pt-SQ8 中：定容氣體溫度計
pi = 80.0
ps = pi * 373 / 273
px = 95.0
Tx = 273 * px / pi
Q.append(sq(2,
    r'圖 1 的裝置可用作定容氣體溫度計：燒瓶浸在液體中，壓強計顯示瓶內空氣的壓強。把燒瓶浸在冰水混合物（0 °C）中時，壓強計讀數為 80.0 kPa。',
    r'The set-up in Figure 1 can be used as a constant-volume gas thermometer: the flask is immersed in a liquid and the pressure gauge shows the pressure of the air in the flask. When the flask is immersed in an ice-water mixture (0 °C), the gauge reads 80.0 kPa.',
    [P(2, 2, r'預測把燒瓶浸在沸水（100 °C）中時的壓強計讀數。', r'Predict the gauge reading when the flask is immersed in boiling water (100 °C).',
       r'$p=80.0\times\dfrac{373}{273}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(ps), r'$p=80.0\times\dfrac{373}{273}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(ps), '1M+1A'),
     P(3, 3, r'把燒瓶浸在一杯溫水中，壓強計讀數為 95.0 kPa。求溫水的溫度，以 K 及 °C 表示。', r'When the flask is immersed in a beaker of warm water, the gauge reads 95.0 kPa. Find the temperature of the warm water in K and in °C.',
       r'$T=273\times\dfrac{95.0}{80.0}$ \quad 1M\\$=%s$ K \quad 1A\\$\theta=%s$ °C \quad 1A' % (sf(Tx, 3), sf(Tx - 273, 2)),
       r'$T=273\times\dfrac{95.0}{80.0}$ \quad 1M\\$=%s$ K \quad 1A\\$\theta=%s$ °C \quad 1A' % (sf(Tx, 3), sf(Tx - 273, 2)), '1M+2A'),
     P(1, 2, r'為何要在燒瓶浸入溫水後等待一會兒才讀數？', r'Why should one wait for a while after immersing the flask in the warm water before taking the reading?',
       r'讓瓶內空氣達到與溫水相同的溫度（熱平衡）\quad 1', r'to allow the air in the flask to reach the same temperature as the warm water (thermal equilibrium) \quad 1', '1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_flask, heat=False)))

# pt-SQ9 易：選定律
Q.append(sq(1,
    r'以下三個情況都涉及一定質量的空氣。',
    r'Each of the following three situations involves a fixed mass of air.',
    [P(1, 1, r'一個蓋緊的金屬餅乾罐被放在陽光下曬熱。寫出應使用的氣體定律。', r'A tightly closed metal biscuit tin is heated by sunlight. State the gas law that should be used.',
       r'壓強定律（容積不變）\quad 1', r'the pressure law (constant volume) \quad 1', '1'),
     P(1, 1, r'一個綁緊的氣球從冷氣房帶到炎熱的室外，氣球脹大。寫出應使用的氣體定律。', r'A tied balloon is taken from an air-conditioned room to the hot outdoors and it expands. State the gas law that should be used.',
       r'查理定律（壓強約不變，等於大氣壓強）\quad 1', r"Charles' law (pressure about constant, equal to atmospheric pressure) \quad 1", '1'),
     P(1, 1, r'一支出口封住的注射器內的空氣在室溫下被慢慢壓縮。寫出應使用的氣體定律。', r'The air in a syringe with its outlet sealed is compressed slowly at room temperature. State the gas law that should be used.',
       r'波義耳定律（溫度不變）\quad 1', r"Boyle's law (constant temperature) \quad 1", '1'),
     P(2, 2, r'在第一個情況中，罐內空氣在 26 °C 時的壓強為 101 kPa。曬熱後空氣的溫度為 56 °C，求罐內空氣的壓強。', r'In the first situation, the pressure of the air in the tin is 101 kPa at 26 °C. After heating by sunlight the air is at 56 °C. Find the pressure of the air in the tin.',
       r'$p=101\times\dfrac{329}{299}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(101 * 329 / 299), r'$p=101\times\dfrac{329}{299}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(101 * 329 / 299), '1M+1A')]))

# pt-SQ10 難：木塞彈出
pa, Ff, A, c1 = 101, 15, 3.0e-4, 20
dpn = Ff / A
p2 = pa + dpn / 1e3
T2 = K(c1) * p2 / pa
Q.append(sq(3,
    r'圖 1 中的玻璃瓶以木塞塞住，木塞的截面積為 3.0 cm$^2$。瓶內空氣原來的溫度為 20 °C，壓強等於大氣壓強 101 kPa。瓶被慢慢加熱。當瓶內外空氣對木塞的合力超過 15 N（木塞與瓶頸之間的最大摩擦力）時，木塞便會彈出。假設瓶的容積不變，木塞的重量可略去不計。',
    r'The glass bottle in Figure 1 is closed by a cork of cross-sectional area 3.0 cm$^2$. The air in the bottle is originally at 20 °C and at atmospheric pressure, 101 kPa. The bottle is heated slowly. The cork pops out when the resultant force on it due to the air inside and outside exceeds 15 N (the maximum friction between the cork and the neck). Assume that the volume of the bottle is constant and the weight of the cork is negligible.',
    [P(2, 2, r'求木塞剛彈出時瓶內空氣的壓強。', r'Find the pressure of the air in the bottle when the cork just pops out.',
       r'$\Delta p=\dfrac{15}{3.0\times10^{-4}}=%s$ Pa \quad 1M\\$p=101+%s=%s$ kPa \quad 1A' % (sci(dpn, 2), g(dpn / 1e3), g(p2)),
       r'$\Delta p=\dfrac{15}{3.0\times10^{-4}}=%s$ Pa \quad 1M\\$p=101+%s=%s$ kPa \quad 1A' % (sci(dpn, 2), g(dpn / 1e3), g(p2)), '1M+1A'),
     P(2, 2, r'求木塞彈出時瓶內空氣的溫度，以 °C 表示。', r'Find the temperature of the air, in °C, when the cork pops out.',
       r'$T=293\times\dfrac{%s}{101}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (g(p2), sf(T2, 3), sf(T2 - 273, 3)),
       r'$T=293\times\dfrac{%s}{101}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (g(p2), sf(T2, 3), sf(T2 - 273, 3)), '1M+1A'),
     P(1, 2, r'若改用截面積較大但最大摩擦力相同的木塞，木塞彈出時的溫度會較高還是較低？解釋你的答案。', r'If a cork of larger cross-sectional area but the same maximum friction is used, will the cork pop out at a higher or lower temperature? Explain.',
       r'較低：所需壓強差 $\Delta p=\dfrac{F}{A}$ 較小，達到所需壓強的溫度較低 \quad 1', r'Lower: the required pressure difference $\Delta p=\dfrac{F}{A}$ is smaller, so the required pressure is reached at a lower temperature \quad 1', '1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_bottle)))

# =====================================================================
# 壓強定律 pt：S 7
# =====================================================================
# pt-S1 易
p2 = 500 * K(45) / K(25)
Q.append(s(1, 2, 2,
    r'一個密封鋼製氣瓶內的氣體在 25 °C 時的壓強為 500 kPa。氣瓶被曬熱至 45 °C。求瓶內氣體的壓強。',
    r'The gas in a sealed steel cylinder has a pressure of 500 kPa at 25 °C. The cylinder is heated by sunlight to 45 °C. Find the pressure of the gas.',
    r'$p_2=500\times\dfrac{318}{298}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p2), r'$p_2=500\times\dfrac{318}{298}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p2)))

# pt-S2 易
T2 = 300 * 100 / 150
Q.append(s(1, 2, 2,
    r'一定質量的氣體在定容下的壓強在 300 K 時為 150 kPa。氣體被冷卻至壓強為 100 kPa。求此時氣體的溫度，以 °C 表示。',
    r'A fixed mass of gas at constant volume has a pressure of 150 kPa at 300 K. The gas is cooled until its pressure is 100 kPa. Find the temperature of the gas now, in °C.',
    r'$T=300\times\dfrac{100}{150}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (g(T2), gm(T2 - 273)), r'$T=300\times\dfrac{100}{150}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (g(T2), gm(T2 - 273))))

# pt-S3 中：斜率
k3 = 0.40
p50 = k3 * K(50)
Q.append(s(2, 2, 2,
    r'一定質量的氣體在定容下的 $p$–$T$ 圖是一條穿過原點的直線，斜率為 0.40 kPa K$^{-1}$。求氣體在 50 °C 時的壓強。',
    r'The $p$–$T$ graph of a fixed mass of gas at constant volume is a straight line through the origin with a slope of 0.40 kPa K$^{-1}$. Find the pressure of the gas at 50 °C.',
    r'$T=323$ K \quad 1M\\$p=0.40\times323=%s$ kPa \quad 1A' % sf(p50), r'$T=323$ K \quad 1M\\$p=0.40\times323=%s$ kPa \quad 1A' % sf(p50)))

# pt-S4 中：百分比
r4 = K(-20) / K(80)
Q.append(s(2, 2, 2,
    r'一個剛性密封容器內的氣體由 80 °C 被冷卻至 −20 °C。求氣體壓強減少的百分比。',
    r'The gas in a sealed rigid container is cooled from 80 °C to −20 °C. Find the percentage decrease in the pressure of the gas.',
    r'$\dfrac{p_2}{p_1}=\dfrac{253}{353}=%s$ \quad 1M\\減少 $%s\%%$ \quad 1A' % (sf(r4), sf((1 - r4) * 100)),
    r'$\dfrac{p_2}{p_1}=\dfrac{253}{353}=%s$ \quad 1M\\decrease $=%s\%%$ \quad 1A' % (sf(r4), sf((1 - r4) * 100))))

# pt-S5 中
T5 = K(27) * 130 / 104
Q.append(s(2, 2, 2,
    r'一個連接壓強計的密封燒瓶浸在水浴中。水溫為 27 °C 時，壓強計讀數為 104 kPa。水浴被加熱至壓強計讀數為 130 kPa。求此時水的溫度，以 °C 表示。',
    r'A sealed flask connected to a pressure gauge is immersed in a water bath. When the water is at 27 °C, the gauge reads 104 kPa. The water bath is heated until the gauge reads 130 kPa. Find the temperature of the water now, in °C.',
    r'$T=300\times\dfrac{130}{104}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (g(T5), g(T5 - 273)), r'$T=300\times\dfrac{130}{104}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (g(T5), g(T5 - 273))))

# pt-S6 難
T6 = K(17) * 125 / 100
Q.append(s(3, 3, 3,
    r'一個剛性容器內的氣體在 17 °C 時的壓強為 100 kPa。氣體被加熱，壓強增加了 25 kPa。求氣體的最終溫度，以 °C 表示。',
    r'The gas in a rigid container has a pressure of 100 kPa at 17 °C. The gas is heated and its pressure increases by 25 kPa. Find the final temperature of the gas, in °C.',
    r'$p_2=125$ kPa，$T_1=290$ K \quad 1\\$T_2=290\times\dfrac{125}{100}=%s$ K \quad 1M\\$\theta_2=%s$ °C \quad 1A' % (sf(T6, 4), sf(T6 - 273, 3)),
    r'$p_2=125$ kPa, $T_1=290$ K \quad 1\\$T_2=290\times\dfrac{125}{100}=%s$ K \quad 1M\\$\theta_2=%s$ °C \quad 1A' % (sf(T6, 4), sf(T6 - 273, 3))))

# pt-S7 中：氣體溫度計
T7 = 273 * 78.5 / 60.0
Q.append(s(2, 2, 2,
    r'一個定容氣體溫度計在冰的熔點（0 °C）時的壓強讀數為 60.0 kPa。把它放入某沸騰的液體中，壓強讀數為 78.5 kPa。求該液體的沸點，以 °C 表示。',
    r'A constant-volume gas thermometer reads 60.0 kPa at the melting point of ice (0 °C). When placed in a boiling liquid, it reads 78.5 kPa. Find the boiling point of the liquid, in °C.',
    r'$T=273\times\dfrac{78.5}{60.0}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (sf(T7, 3), sf(T7 - 273, 2)), r'$T=273\times\dfrac{78.5}{60.0}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (sf(T7, 3), sf(T7 - 273, 2))))

# =====================================================================
# 查理定律 vt：MC 17
# =====================================================================
T = 'vt'

# vt-MC1 易
V1, c1, c2 = 300, 27, 127
V2 = V1 * K(c2) / K(c1)
Q.append(mc(1,
    r'一個氣缸以一個可自由移動的無摩擦活塞封住 300 cm$^3$ 氣體，氣體溫度為 27 °C。氣體被慢慢加熱至 127 °C，壓強保持不變。氣體的最終體積是多少？',
    r'A cylinder is closed by a frictionless piston which is free to move, trapping 300 cm$^3$ of gas at 27 °C. The gas is heated slowly to 127 °C at constant pressure. What is the final volume of the gas?',
    '%s cm$^3$' % g(V2), ['%s cm$^3$' % sf(V1 * c2 / c1, 3), '%s cm$^3$' % g(V1 * K(c1) / K(c2)), '300 cm$^3$'], 'C',
    r'定壓下 $V\propto T$：$V_2=300\times\dfrac{400}{300}=%s$ cm$^3$。A：用攝氏溫度；B：比例倒轉；D：誤以為體積不變。' % g(V2),
    r'At constant pressure $V\propto T$: $V_2=300\times\dfrac{400}{300}=%s$ cm$^3$. A: Celsius used; B: ratio inverted; D: volume wrongly taken as unchanged.' % g(V2)))

# vt-MC2 易：0 °C 陷阱
Q.append(mc(1,
    r'一定質量的氣體在定壓下由 0 °C 被加熱至 273 °C。氣體的最終體積是原來體積的多少倍？',
    r'A fixed mass of gas is heated at constant pressure from 0 °C to 273 °C. How many times is the final volume compared with the original volume?',
    '2', ['1', '0.5', '273'], 'A',
    r'$\dfrac{V_2}{V_1}=\dfrac{T_2}{T_1}=\dfrac{546}{273}=2$。B：誤以為體積不變；C：比例倒轉；D：以攝氏溫度相除（$\dfrac{273}{0}$ 根本無意義），可見必須用 K。',
    r'$\dfrac{V_2}{V_1}=\dfrac{T_2}{T_1}=\dfrac{546}{273}=2$. B: volume wrongly taken as unchanged; C: ratio inverted; D: dividing Celsius values ($\dfrac{273}{0}$ is meaningless) shows that K must be used.'))

# vt-MC3 易：條件
Q.append(mc(1,
    r'使用查理定律 $\dfrac{V}{T}$ = 常數時，下列哪些量必須保持不變？',
    r"When Charles' law, $\dfrac{V}{T}$ = constant, is used, which quantities must be kept constant?",
    ('氣體的壓強及質量', 'the pressure and the mass of the gas'),
    [('氣體的體積及質量', 'the volume and the mass of the gas'),
     ('氣體的溫度及壓強', 'the temperature and the pressure of the gas'),
     ('氣體的溫度及質量', 'the temperature and the mass of the gas')], 'D',
    r'查理定律：一定質量的氣體在壓強不變時，體積與開氏溫度成正比。A 是壓強定律的條件；C 是波義耳定律的條件。',
    r"Charles' law: for a fixed mass of gas at constant pressure, the volume is directly proportional to the kelvin temperature. A gives the conditions of the pressure law; C gives those of Boyle's law."))

# vt-MC4 易：V–T 圖形狀
Q.append(mc(1,
    r'一定質量的氣體在定壓下被加熱。把氣體體積 $V$ 對開氏溫度 $T$ 作圖，所得的線是',
    r'A fixed mass of gas is heated at constant pressure. When the volume $V$ of the gas is plotted against its kelvin temperature $T$, the line obtained is',
    ('一條穿過原點的直線。', 'a straight line through the origin.'),
    [('一條與 $T$ 軸交於 273 K 的直線。', 'a straight line meeting the $T$-axis at 273 K.'),
     ('一條曲線，$V$ 隨 $T$ 增大而減小。', 'a curve with $V$ decreasing as $T$ increases.'),
     ('一條水平直線。', 'a horizontal straight line.')], 'B',
    r'定壓下 $V\propto T$，所以 $V$–$T$ 圖是穿過原點的直線。A 混淆了 $V$–$\theta$ 圖（與 $\theta$ 軸交於 −273 °C）；C 是波義耳定律 $p$–$V$ 的形狀；D 表示體積不變。',
    r'At constant pressure $V\propto T$, so the $V$–$T$ graph is a straight line through the origin. A confuses it with the $V$–$\theta$ graph (meeting the $\theta$-axis at −273 °C); C resembles a Boyle’s law $p$–$V$ curve; D means constant volume.'))

# vt-MC5 中：毛細管
l1, c1, c2 = 8.0, 17, 77
l2 = l1 * K(c2) / K(c1)
Q.append(mc(2,
    r'下圖的均勻毛細管下端封閉，一段濃硫酸困住一條空氣柱，上端向大氣開口。水溫為 17 °C 時，空氣柱長度 $l$ 為 8.0 cm。水被加熱至 77 °C。新的空氣柱長度是多少？',
    r'In the figure, a uniform capillary tube is sealed at the lower end; a thread of concentrated sulphuric acid traps an air column and the upper end is open to the atmosphere. When the water is at 17 °C, the length $l$ of the air column is 8.0 cm. The water is heated to 77 °C. What is the new length of the air column?',
    '%s cm' % sf(l2, 3), ['%s cm' % sf(l1 * c2 / c1, 3), '%s cm' % sf(l1 * K(c1) / K(c2), 3), '%s cm' % sf(l1 + (c2 - c1) / 10, 2)], 'B',
    r'壓強不變（大氣壓強加酸柱的壓強），毛細管均勻，$l\propto V\propto T$：$l_2=8.0\times\dfrac{350}{290}=%s$ cm。A：用攝氏溫度；C：比例倒轉；D：隨意假設每 10 °C 長 1 cm。' % sf(l2, 3),
    r'The pressure is constant (atmospheric pressure plus that due to the acid thread) and the tube is uniform, so $l\propto V\propto T$: $l_2=8.0\times\dfrac{350}{290}=%s$ cm. A: Celsius used; C: ratio inverted; D: an arbitrary 1 cm per 10 °C assumed.' % sf(l2, 3),
    **figs(fig_cap)))

# vt-MC6 中：V–T 圖
gr6 = graph(0, 400, 100, 200, 50, r'$T$ / K', r'$V$ / cm$^3$', [([(0, 0), (400, 200)], 'thick')], u=1.0)
T6 = 180 / 0.5
Q.append(mc(2,
    r'下圖顯示一定質量的氣體在定壓下的體積 $V$ 隨溫度 $T$ 的變化。氣體在甚麼溫度時體積為 180 cm$^3$？',
    r'The graph shows how the volume $V$ of a fixed mass of gas at constant pressure varies with temperature $T$. At what temperature is the volume of the gas 180 cm$^3$?',
    '%s °C' % g(T6 - 273), ['%s °C' % g(T6), '%s °C' % g(T6 + 273), '%s °C' % g(180)], 'D',
    r'由圖，斜率 $=\dfrac{200}{400}=0.5$ cm$^3$ K$^{-1}$，$T=\dfrac{180}{0.5}=360$ K，即 $360-273=87$ °C。A：沒有換算成 °C；B：換算時錯把 273 加上；C：把體積數值當作溫度。',
    r'From the graph, slope $=\dfrac{200}{400}=0.5$ cm$^3$ K$^{-1}$, so $T=\dfrac{180}{0.5}=360$ K, i.e. $360-273=87$ °C. A: not converted to °C; B: 273 wrongly added; C: the volume value taken as the temperature.',
    fig=gr6))

# vt-MC7 中：判斷
Q.append(mc(2,
    r'一個氣缸以一個可自由移動的無摩擦活塞封住一定質量的氣體。氣體被慢慢加熱，活塞向外移。下列哪些陳述是正確的？\\(1) 氣體的體積與其攝氏溫度成正比。\\(2) 氣體的密度減小。\\(3) 氣體的 $\dfrac{V}{T}$ 保持不變。',
    r'A cylinder is closed by a frictionless piston which is free to move, trapping a fixed mass of gas. The gas is heated slowly and the piston moves outwards. Which of the following statements is/are correct?\\(1) The volume of the gas is directly proportional to its Celsius temperature.\\(2) The density of the gas decreases.\\(3) $\dfrac{V}{T}$ of the gas remains constant.',
    st('23'), [st('2'), st('3'), st('123')], 'C',
    r'活塞可自由移動，氣體壓強不變，適用查理定律：$V\propto T$（K），所以 (3) 正確、(1) 錯。質量不變而體積增大，密度 $\rho=\dfrac{m}{V}$ 減小，(2) 正確。',
    r"The piston is free, so the pressure is constant and Charles' law applies: $V\propto T$ (in K), so (3) is correct and (1) is wrong. The mass is fixed while the volume increases, so the density $\rho=\dfrac{m}{V}$ decreases; (2) is correct."))

# vt-MC8 中：密度
rho0 = 1.29
rho = rho0 * 273 / 373
Q.append(mc(2,
    r'在某恆定壓強下，空氣在 0 °C 時的密度為 1.29 kg m$^{-3}$。在同一壓強下，空氣在 100 °C 時的密度是多少？',
    r'At a certain constant pressure, the density of air at 0 °C is 1.29 kg m$^{-3}$. What is the density of air at 100 °C at the same pressure?',
    '%s kg m$^{-3}$' % sf(rho), ['%s kg m$^{-3}$' % sf(rho0 * 373 / 273), '1.29 kg m$^{-3}$', '%s kg m$^{-3}$' % sf(rho0 * (1 - 100 / 273))], 'A',
    r'定壓下 $V\propto T$，一定質量的氣體 $\rho\propto\dfrac{1}{V}\propto\dfrac{1}{T}$：$\rho=1.29\times\dfrac{273}{373}=%s$ kg m$^{-3}$。B：比例倒轉；C：誤以為密度不變；D：錯誤地用 $1-\dfrac{100}{273}$。' % sf(rho),
    r'At constant pressure $V\propto T$, so for a fixed mass $\rho\propto\dfrac{1}{V}\propto\dfrac{1}{T}$: $\rho=1.29\times\dfrac{273}{373}=%s$ kg m$^{-3}$. B: ratio inverted; C: density wrongly taken as constant; D: $1-\dfrac{100}{273}$ wrongly used.' % sf(rho)))

# vt-MC9 中：兩條 V–θ 線（不同質量）
gr9 = graph(-300, 100, 100, 100, 25, r'$\theta$ / °C', r'$V$ / cm$^3$',
            [([(-273, 0), (0, 40)], 'dashed'), ([(0, 40), (100, 40 * 373 / 273)], 'thick'),
             ([(-273, 0), (0, 70)], 'dashed'), ([(0, 70), (100, 70 * 373 / 273)], 'thick')], u=1.1,
            labels=[(100, 40 * 373 / 273, 'X', 'right'), (100, 70 * 373 / 273, 'Y', 'right')])
Q.append(mc(2,
    r'下圖中的線 X 和 Y 顯示兩份同一種氣體在相同的恆定壓強下，體積 $V$ 隨攝氏溫度 $\theta$ 的變化；虛線為外推部分。下列哪項正確？',
    r'In the graph, lines X and Y show how the volumes $V$ of two samples of the same gas, at the same constant pressure, vary with the Celsius temperature $\theta$; the dashed parts are extrapolations. Which of the following is correct?',
    ('Y 的氣體質量較大。', 'The sample in Y has the larger mass.'),
    [('X 的氣體質量較大。', 'The sample in X has the larger mass.'),
     ('兩份氣體的質量相同，但 Y 的溫度較高。', 'The two samples have the same mass, but Y is at a higher temperature.'),
     ('兩線交於同一點，表示兩份氣體在 0 °C 時體積相同。', 'The lines meet at one point, showing that the two samples have the same volume at 0 °C.')], 'B',
    r'在同一溫度及壓強下，氣體的體積與其分子數目（質量）成正比。Y 在每個溫度的體積都較大，所以 Y 的質量較大。兩線交於 −273 °C（$V=0$），不是 0 °C；C 錯，因為比較的是同一溫度下的體積。',
    r'At the same temperature and pressure, the volume of a gas is proportional to the amount (mass) of gas. Y has a larger volume at every temperature, so Y has the larger mass. The lines meet at −273 °C ($V=0$), not at 0 °C; C is wrong because volumes are compared at the same temperature.',
    fig=gr9))

# vt-MC10 中：毛細管實驗判斷
Q.append(mc(2,
    r'一名學生用下圖的裝置研究定壓下空氣柱的長度 $l$ 與溫度的關係。下列哪些陳述是正確的？\\(1) 毛細管的上端必須封閉，以免空氣柱的空氣漏走。\\(2) 毛細管的上端向大氣開口，令空氣柱的壓強保持不變。\\(3) 每次讀數前要攪拌水，並等待一會兒。',
    r'A student uses the set-up shown to study how the length $l$ of an air column varies with temperature at constant pressure. Which of the following statements is/are correct?\\(1) The upper end of the capillary tube must be sealed so that the air in the column cannot escape.\\(2) The upper end of the capillary tube is open to the atmosphere so that the pressure of the air column stays constant.\\(3) The water should be stirred and left for a while before each reading.',
    st('23'), [st('12'), st('13'), st('3')], 'A',
    r'(1) 錯：空氣已被濃硫酸困住，上端開口才可令空氣柱的壓強保持為大氣壓強加酸柱的壓強；(2) 正確。(3) 正確：令水溫均勻，並讓空氣柱達到水溫。',
    r'(1) is wrong: the air is already trapped by the acid thread; the open upper end keeps the pressure of the air column equal to atmospheric pressure plus that due to the acid, so (2) is correct. (3) is correct: it gives a uniform water temperature and lets the air column reach it.',
    **figs(fig_cap, heat=True)))

# vt-MC11 易：為何用長度代替體積
Q.append(mc(2,
    r'在毛細管實驗中研究查理定律時，為何可以用空氣柱的長度代表空氣的體積？',
    r"In the capillary tube experiment to study Charles' law, why can the length of the air column be used to represent the volume of the air?",
    ('毛細管的截面積均勻，體積與長度成正比。', 'The capillary tube has a uniform cross-section, so the volume is proportional to the length.'),
    [('空氣柱的壓強保持不變。', 'The pressure of the air column remains constant.'),
     ('濃硫酸令空氣保持乾燥。', 'The concentrated sulphuric acid keeps the air dry.'),
     ('毛細管很幼，空氣很快達到水溫。', 'The capillary tube is narrow, so the air quickly reaches the water temperature.')], 'C',
    r'$V=Al$，截面積 $A$ 均勻不變，所以 $V\propto l$。A、B、D 都是實驗的其他特點，但不能解釋為何長度可代表體積。',
    r'$V=Al$ with a uniform, constant cross-sectional area $A$, so $V\propto l$. A, B and D describe other features of the experiment, but they do not explain why length can represent volume.'))

# vt-MC12 難：熱氣球
r12 = K(20) / K(100)
Q.append(mc(3,
    r'一個熱氣球的球囊容積固定，底部開口。球囊內的空氣由 20 °C 被加熱至 100 °C，壓強保持等於大氣壓強，部分空氣從開口逸出。留在球囊內的空氣質量佔原有質量的多少？',
    r'A hot-air balloon has an envelope of fixed volume, open at the bottom. The air inside is heated from 20 °C to 100 °C while its pressure remains equal to atmospheric pressure, and some air escapes through the opening. What fraction of the original mass of air remains in the envelope?',
    sf(r12), [sf(20 / 100), sf(1 / r12), sf(1 - r12)], 'D',
    r'原有空氣在定壓下加熱後的體積 $=V\times\dfrac{373}{293}$，只有體積 $V$ 留在球囊內，比例 $=\dfrac{293}{373}=%s$。A：用攝氏溫度計算比例（$\dfrac{20}{100}$）；B：比例倒轉；C：求出的是逸出的比例。' % sf(r12),
    r'At constant pressure the original air would expand to $V\times\dfrac{373}{293}$, but only volume $V$ stays in the envelope, so the fraction $=\dfrac{293}{373}=%s$. A: ratio of Celsius temperatures used ($\dfrac{20}{100}$); B: ratio inverted; C: this is the fraction that escapes.' % sf(r12)))

# vt-MC13 難：由體積增幅求原體積
dV, c1, dT = 40, 27, 60
V1 = dV * K(c1) / dT
Q.append(mc(3,
    r'一定質量的氣體在 27 °C 時被定壓加熱。溫度升高 60 K 後，體積增加了 40 cm$^3$。氣體原來的體積是多少？',
    r'A fixed mass of gas at 27 °C is heated at constant pressure. When its temperature has risen by 60 K, its volume has increased by 40 cm$^3$. What was the original volume of the gas?',
    '%s cm$^3$' % g(V1), ['%s cm$^3$' % sf(dV * c1 / dT, 3), '%s cm$^3$' % g(dV * K(c1 + dT) / dT), '%s cm$^3$' % g(V1 - dV)], 'A',
    r'$V\propto T$，$\dfrac{\Delta V}{V_1}=\dfrac{\Delta T}{T_1}$：$V_1=40\times\dfrac{300}{60}=%s$ cm$^3$。B：用攝氏溫度；C：用了最終溫度 360 K（得出的是最終體積）；D：錯把求得的體積再減去增幅。' % g(V1),
    r'$V\propto T$, so $\dfrac{\Delta V}{V_1}=\dfrac{\Delta T}{T_1}$: $V_1=40\times\dfrac{300}{60}=%s$ cm$^3$. B: Celsius used; C: final temperature 360 K used (giving the final volume); D: the increase wrongly subtracted again.' % g(V1)))

# vt-MC14 中：先加熱後冷卻
Q.append(mc(2,
    r'一定質量的氣體在 300 K 時體積為 $V$。氣體先在定壓下被加熱至 450 K，再在同一壓強下被冷卻至 200 K。氣體的最終體積是多少？',
    r'A fixed mass of gas has volume $V$ at 300 K. It is first heated at constant pressure to 450 K, and then cooled at the same pressure to 200 K. What is the final volume of the gas?',
    r'$\dfrac{2}{3}V$', [r'$\dfrac{3}{2}V$', r'$\dfrac{4}{9}V$', r'$V$'], 'B',
    r'壓強始終不變，$V\propto T$，最終體積只取決於最終溫度：$V_f=V\times\dfrac{200}{300}=\dfrac{2}{3}V$。A：只計第一步；C：第二步用 $V\times\dfrac{200}{450}$，忘了第一步後體積已變為 $1.5V$；D：誤以為先加熱後冷卻，體積回復原值。',
    r'The pressure is the same throughout and $V\propto T$, so the final volume depends only on the final temperature: $V_f=V\times\dfrac{200}{300}=\dfrac{2}{3}V$. A: only the first step; C: $V\times\dfrac{200}{450}$ used in the second step, forgetting that the volume had become $1.5V$; D: heating then cooling wrongly assumed to restore the original volume.'))

# vt-MC15 易：配對定律
Q.append(mc(1,
    r'在以下各情況中，一定質量的空氣分別應以哪一條氣體定律處理？\\(1) 一個密封的剛性金屬罐被加熱。\\(2) 一個氣缸以可自由移動的無摩擦活塞封住空氣，空氣被加熱。\\(3) 一支出口封住的注射器內的空氣在室溫下被慢慢壓縮。',
    r'Which gas law should be applied to the fixed mass of air in each of the following situations?\\(1) A sealed rigid metal can is heated.\\(2) Air trapped in a cylinder by a frictionless piston that is free to move is heated.\\(3) The air in a syringe with its outlet sealed is compressed slowly at room temperature.',
    ('(1) 壓強定律；(2) 查理定律；(3) 波義耳定律', "(1) pressure law; (2) Charles' law; (3) Boyle's law"),
    [('(1) 查理定律；(2) 壓強定律；(3) 波義耳定律', "(1) Charles' law; (2) pressure law; (3) Boyle's law"),
     ('(1) 壓強定律；(2) 波義耳定律；(3) 查理定律', "(1) pressure law; (2) Boyle's law; (3) Charles' law"),
     ('(1) 波義耳定律；(2) 查理定律；(3) 壓強定律', "(1) Boyle's law; (2) Charles' law; (3) pressure law")], 'C',
    r'(1) 容積不變→壓強定律；(2) 活塞可自由移動，壓強不變→查理定律；(3) 慢慢壓縮，溫度不變→波義耳定律。',
    r"(1) constant volume → pressure law; (2) the free piston keeps the pressure constant → Charles' law; (3) slow compression at constant temperature → Boyle's law."))

# vt-MC16 中：為何 V–T 線低溫部分是外推
Q.append(mc(2,
    r'在研究查理定律的實驗中，$V$–$\theta$ 圖低溫的部分（接近 −273 °C）只能用虛線外推，不能直接量度。主要原因是',
    r"In an experiment on Charles' law, the low-temperature part of the $V$–$\theta$ graph (near −273 °C) can only be drawn as a dashed extrapolation and cannot be measured directly. The main reason is that",
    ('真實氣體在到達這些溫度之前已液化。', 'real gases liquefy before reaching such temperatures.'),
    [('氣體在低溫時壓強會增大。', 'the pressure of a gas increases at low temperatures.'),
     ('溫度計不能量度低於 0 °C 的溫度。', 'thermometers cannot measure temperatures below 0 °C.'),
     ('氣體的體積在低溫時會變成負數。', 'the volume of a gas becomes negative at low temperatures.')], 'A',
    r'真實氣體冷卻至足夠低溫會變成液體，不再遵守氣體定律，所以線的低溫部分只能外推。B：定壓實驗中壓強不變；C：有溫度計可量度低於 0 °C；D：體積不可能是負數。',
    r'When cooled enough, real gases become liquids and no longer obey the gas laws, so the low-temperature part can only be extrapolated. B: the pressure is constant in this experiment; C: thermometers can measure below 0 °C; D: a volume can never be negative.'))

# vt-MC17 難：米尺讀數有偏移
b0, top1, c1, c2 = 1.0, 11.0, 20, 80
l1 = top1 - b0
top2 = b0 + l1 * K(c2) / K(c1)
w1 = top1 * K(c2) / K(c1)
w2 = l1 * K(c2) / K(c1)
w3 = b0 + l1 * c2 / c1
Q.append(mc(3,
    r'下圖的毛細管裝置中，空氣柱的底部對準米尺的 1.0 cm 刻度。水溫為 20 °C 時，空氣柱的頂部（酸柱的底部）對準 11.0 cm 刻度。水被加熱至 80 °C 後，空氣柱的頂部對準米尺哪一個刻度？',
    r'In the capillary tube set-up shown, the bottom of the air column is level with the 1.0 cm mark of the metre rule. When the water is at 20 °C, the top of the air column (the bottom of the acid thread) is level with the 11.0 cm mark. After the water is heated to 80 °C, which mark is the top of the air column level with?',
    '%s cm' % sf(top2, 3), ['%s cm' % sf(w1, 3), '%s cm' % sf(w2, 3), '%s cm' % sf(w3, 3)], 'B',
    r'原長 $l_1=11.0-1.0=10.0$ cm；$l_2=10.0\times\dfrac{353}{293}=%s$ cm；頂部讀數 $=1.0+%s=%s$ cm。A：把 11.0 cm 讀數當作長度；C：忘了加回 1.0 cm；D：用攝氏溫度。' % (sf(w2, 4), sf(w2, 4), sf(top2, 3)),
    r'Original length $l_1=11.0-1.0=10.0$ cm; $l_2=10.0\times\dfrac{353}{293}=%s$ cm; reading of the top $=1.0+%s=%s$ cm. A: the 11.0 cm reading taken as the length; C: forgot to add back 1.0 cm; D: Celsius used.' % (sf(w2, 4), sf(w2, 4), sf(top2, 3)),
    **figs(fig_cap, show_l=False)))

# =====================================================================
# 查理定律 vt：SQ 10
# =====================================================================
T = 'vt'

# vt-SQ1 中：毛細管 + 數據表
lk = 0.0350   # cm K^-1
th1 = [15, 35, 55, 75]
ll = [lk * K(c) for c in th1]
rows1 = [(r'$\theta$ / °C', [g(c) for c in th1]), (r'$l$ / cm', [sf(x, 3) for x in ll])]
l100 = lk * 373
Q.append(sq(2,
    r'圖 1 顯示一個研究查理定律的裝置。均勻毛細管的下端封閉，一段濃硫酸把一條空氣柱困住，管的上端向大氣開口。',
    r"Figure 1 shows a set-up for studying Charles' law. A uniform capillary tube is sealed at the lower end. A thread of concentrated sulphuric acid traps an air column, and the upper end of the tube is open to the atmosphere.",
    [P(2, 2, r'寫出濃硫酸在實驗中的兩個作用。', r'State two functions of the concentrated sulphuric acid in the experiment.',
       r'把空氣困住，令空氣質量不變 \quad 1\\吸收水分，令空氣保持乾燥 \quad 1', r'It traps the air so that the mass of air is fixed \quad 1\\It absorbs water vapour so that the air stays dry \quad 1', '1+1'),
     P(3, 4, r'下表是實驗所得的數據。計算各組數據的 $\dfrac{l}{T}$，並說明數據是否符合查理定律。', r"The table shows the results. Calculate $\dfrac{l}{T}$ for each set of data and state whether the data obey Charles' law.",
       r'$T$ = %s K \quad 1\\$\dfrac{l}{T}$ 都約為 %s cm K$^{-1}$ \quad 1M\\$\dfrac{l}{T}$ 是常數，$V\propto l\propto T$，符合查理定律 \quad 1A' % ('、'.join(g(K(c)) for c in th1), sf(lk, 3)),
       r'$T$ = %s K \quad 1\\$\dfrac{l}{T}$ is about %s cm K$^{-1}$ in every case \quad 1M\\$\dfrac{l}{T}$ is constant, so $V\propto l\propto T$ and the data obey Charles’ law \quad 1A' % (', '.join(g(K(c)) for c in th1), sf(lk, 3)), '1+1M+1A',
       fig=table(rows1)),
     P(1, 2, r'預測水溫為 100 °C 時空氣柱的長度。', r'Predict the length of the air column when the water is at 100 °C.',
       r'$l=%s\times373=%s$ cm \quad 1A' % (sf(lk, 3), sf(l100, 3)), r'$l=%s\times373=%s$ cm \quad 1A' % (sf(lk, 3), sf(l100, 3)), '1A')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_cap)))

# vt-SQ2 易：氣缸
V1, c1, c2, A = 250, 20, 90, 10
V2 = V1 * K(c2) / K(c1)
dx = (V2 - V1) / A
Q.append(sq(1,
    r'圖 1 中的水平氣缸以一個可自由移動的無摩擦活塞封住 250 cm$^3$ 氣體，氣體溫度為 20 °C。活塞的截面積為 10 cm$^2$。氣體被慢慢加熱至 90 °C。',
    r'In Figure 1, a horizontal cylinder is closed by a frictionless piston which is free to move, trapping 250 cm$^3$ of gas at 20 °C. The cross-sectional area of the piston is 10 cm$^2$. The gas is heated slowly to 90 °C.',
    [P(1, 1, r'寫出加熱過程中保持不變的一個量（除氣體質量外），並說明原因。', r'State one quantity (other than the mass of gas) that remains constant during heating, and give the reason.',
       r'氣體壓強：活塞可自由移動，氣體壓強一直等於大氣壓強 \quad 1', r'the gas pressure: the piston is free to move, so the gas pressure always equals atmospheric pressure \quad 1', '1'),
     P(2, 2, r'求氣體的最終體積。', r'Find the final volume of the gas.',
       r'$V_2=250\times\dfrac{363}{293}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V2), r'$V_2=250\times\dfrac{363}{293}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V2), '1M+1A'),
     P(2, 2, r'求活塞移動的距離。', r'Find the distance moved by the piston.',
       r'$\Delta V=%s-250=%s$ cm$^3$ \quad 1M\\距離 $=\dfrac{%s}{10}=%s$ cm \quad 1A' % (sf(V2, 4), sf(V2 - V1, 3), sf(V2 - V1, 3), sf(dx, 3)),
       r'$\Delta V=%s-250=%s$ cm$^3$ \quad 1M\\distance $=\dfrac{%s}{10}=%s$ cm \quad 1A' % (sf(V2, 4), sf(V2 - V1, 3), sf(V2 - V1, 3), sf(dx, 3)), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_cyl)))

# vt-SQ3 中：V–T 圖
gr3 = graph(0, 500, 100, 2.5, 0.5, r'$T$ / K', r'$V$ / L', [([(0, 0), (500, 2.0)], 'thick')], u=1.0)
Q.append(sq(2,
    r'圖 1 顯示一定質量的氣體在壓強 $p_0$ 下的體積 $V$ 隨溫度 $T$ 的變化。',
    r'Figure 1 shows how the volume $V$ of a fixed mass of gas at pressure $p_0$ varies with temperature $T$.',
    [P(1, 1, r'由圖讀出氣體在 27 °C 時的體積。', r'Read from the graph the volume of the gas at 27 °C.',
       r'$T=300$ K，$V=1.2$ L \quad 1A', r'$T=300$ K, $V=1.2$ L \quad 1A', '1A'),
     P(2, 2, r'在同一壓強下，氣體要加熱至甚麼溫度（以 °C 表示），體積才是 27 °C 時的兩倍？', r'At the same pressure, to what temperature (in °C) must the gas be heated for its volume to be twice that at 27 °C?',
       r'$T=2\times300=600$ K \quad 1M\\$\theta=327$ °C \quad 1A', r'$T=2\times300=600$ K \quad 1M\\$\theta=327$ °C \quad 1A', '1M+1A'),
     P(2, 2, r'若在較高的恆定壓強下對同一份氣體重做實驗，所得的線與圖 1 的線比較有何異同？', r'If the experiment is repeated with the same gas at a higher constant pressure, how would the line compare with the line in Figure 1?',
       r'仍是穿過原點的直線 \quad 1\\斜率較小（同一溫度下體積較小）\quad 1', r'still a straight line through the origin \quad 1\\with a smaller slope (smaller volume at the same temperature) \quad 1', '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', fig=gr3))

# vt-SQ4 難：熱氣球
Vb, c1, c2, rho1 = 2000, 15, 95, 1.23
Vexp = Vb * K(c2) / K(c1)
m1 = rho1 * Vb
m2 = m1 * K(c1) / K(c2)
Q.append(sq(3,
    r'一個熱氣球球囊的容積為 2000 m$^3$，底部開口。球囊內空氣原來的溫度為 15 °C，密度為 1.23 kg m$^{-3}$。燃燒器把球囊內的空氣加熱至 95 °C，壓強保持等於大氣壓強，部分空氣從開口逸出。',
    r'The envelope of a hot-air balloon has a volume of 2000 m$^3$ and is open at the bottom. The air inside is originally at 15 °C with a density of 1.23 kg m$^{-3}$. A burner heats the air inside to 95 °C while its pressure remains equal to atmospheric pressure, and some air escapes through the opening.',
    [P(2, 2, r'原有的空氣在 95 °C 時會佔多少體積？', r'What volume would the original air occupy at 95 °C?',
       r'$V=2000\times\dfrac{368}{288}$ \quad 1M\\$=%s$ m$^3$ \quad 1A' % sf(Vexp), r'$V=2000\times\dfrac{368}{288}$ \quad 1M\\$=%s$ m$^3$ \quad 1A' % sf(Vexp), '1M+1A'),
     P(3, 3, r'求加熱後留在球囊內的空氣質量。', r'Find the mass of air remaining in the envelope after heating.',
       r'原有質量 $=1.23\times2000=%s$ kg \quad 1M\\留下比例 $=\dfrac{2000}{%s}=\dfrac{288}{368}$ \quad 1M\\質量 $=%s$ kg \quad 1A' % (g(m1), sf(Vexp), sf(m2)),
       r'original mass $=1.23\times2000=%s$ kg \quad 1M\\fraction remaining $=\dfrac{2000}{%s}=\dfrac{288}{368}$ \quad 1M\\mass $=%s$ kg \quad 1A' % (g(m1), sf(Vexp), sf(m2)), '2M+1A'),
     P(1, 1, r'求從開口逸出的空氣質量。', r'Find the mass of air that escapes through the opening.',
       r'$%s-%s=%s$ kg \quad 1A' % (g(m1), sf(m2, 4), sf(m1 - m2)), r'$%s-%s=%s$ kg \quad 1A' % (g(m1), sf(m2, 4), sf(m1 - m2)), '1A')]))

# vt-SQ5 易：麵包袋
V1, c1, c2 = 1.50, 18, 33
V2 = V1 * K(c2) / K(c1)
Q.append(sq(1,
    r'一個綁緊的膠袋內有 1.50 L 空氣。膠袋由 18 °C 的冷氣房被帶到 33 °C 的室外，袋內空氣的溫度變為 33 °C。膠袋柔軟，袋內空氣的壓強一直等於大氣壓強。',
    r'A tied plastic bag contains 1.50 L of air. The bag is taken from an air-conditioned room at 18 °C to the outdoors at 33 °C, and the air inside reaches 33 °C. The bag is flexible, so the pressure of the air inside always equals atmospheric pressure.',
    [P(1, 1, r'寫出適用的氣體定律。', r'State the gas law that applies.',
       r'查理定律 \quad 1', r"Charles' law \quad 1", '1'),
     P(2, 2, r'求袋內空氣的新體積。', r'Find the new volume of the air in the bag.',
       r'$V_2=1.50\times\dfrac{306}{291}$ \quad 1M\\$=%s$ L \quad 1A' % sf(V2), r'$V_2=1.50\times\dfrac{306}{291}$ \quad 1M\\$=%s$ L \quad 1A' % sf(V2), '1M+1A'),
     P(1, 1, r'一名學生計算得 $V_2=1.50\times\dfrac{33}{18}=2.75$ L。指出他的錯誤。', r'A student obtains $V_2=1.50\times\dfrac{33}{18}=2.75$ L. Point out his mistake.',
       r'用了攝氏溫度；查理定律須用開氏溫度 \quad 1', r"He used Celsius temperatures; Charles' law requires kelvin temperatures \quad 1", '1')]))

# vt-SQ6 中：數據表有異常值
th6 = [0, 20, 40, 60, 80]
Vk = 0.180
V6 = [Vk * K(c) for c in th6]
V6s = [sf(x, 3) for x in V6]
V6s[3] = '57.4'   # 異常值（應為 59.9）
V6s[2] = '?'
rows6 = [(r'$\theta$ / °C', [g(c) for c in th6]), (r'$V$ / cm$^3$', V6s)]
Q.append(sq(2,
    r'一名學生在定壓下量度一定質量的空氣在不同溫度 $\theta$ 時的體積 $V$，結果如下表，其中 40 °C 的讀數遺漏了。',
    r'A student measures the volume $V$ of a fixed mass of air at different temperatures $\theta$ at constant pressure. The results are shown in the table; the reading at 40 °C is missing.',
    [P(2, 3, r'計算 0 °C、20 °C、60 °C 及 80 °C 各組數據的 $\dfrac{V}{T}$。', r'Calculate $\dfrac{V}{T}$ for the data at 0 °C, 20 °C, 60 °C and 80 °C.',
       r'$\dfrac{%s}{273}$、$\dfrac{%s}{293}$、$\dfrac{%s}{353}$ 都等於 %s cm$^3$ K$^{-1}$ \quad 1M\\60 °C：$\dfrac{57.4}{333}=%s$ cm$^3$ K$^{-1}$ \quad 1A' % (V6s[0], V6s[1], V6s[4], sf(Vk, 3), sf(57.4 / 333, 3)),
       r'$\dfrac{%s}{273}$, $\dfrac{%s}{293}$ and $\dfrac{%s}{353}$ all equal %s cm$^3$ K$^{-1}$ \quad 1M\\60 °C: $\dfrac{57.4}{333}=%s$ cm$^3$ K$^{-1}$ \quad 1A' % (V6s[0], V6s[1], V6s[4], sf(Vk, 3), sf(57.4 / 333, 3)), '1M+1A'),
     P(1, 1, r'指出哪一個讀數很可能是錯誤的。', r'Identify the reading that is most likely to be wrong.',
       r'60 °C 時的 57.4 cm$^3$（$\dfrac{V}{T}$ 與其他不同）\quad 1', r'57.4 cm$^3$ at 60 °C (its $\dfrac{V}{T}$ differs from the others) \quad 1', '1'),
     P(2, 2, r'求 40 °C 時空氣的體積。', r'Find the volume of the air at 40 °C.',
       r'$V=%s\times313$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % (sf(Vk, 3), sf(Vk * 313, 3)), r'$V=%s\times313$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % (sf(Vk, 3), sf(Vk * 313, 3)), '1M+1A')],
    fig=table(rows6, cw=1.25)))

# vt-SQ7 中：V–θ 圖
V0 = 60.0
gr7 = graph(0, 100, 20, 100, 20, r'$\theta$ / °C', r'$V$ / cm$^3$', [([(0, V0), (100, V0 * 373 / 273)], 'thick')], u=1.0)
V200 = V0 * 473 / 273
r57 = K(100) / K(50)
Q.append(sq(2,
    r'圖 1 顯示一定質量的氣體在定壓下的體積 $V$ 隨攝氏溫度 $\theta$ 的變化。',
    r'Figure 1 shows how the volume $V$ of a fixed mass of gas at constant pressure varies with the Celsius temperature $\theta$.',
    [P(1, 1, r'由圖讀出氣體在 0 °C 時的體積。', r'Read from the graph the volume of the gas at 0 °C.',
       r'60 cm$^3$ \quad 1A', r'60 cm$^3$ \quad 1A', '1A'),
     P(2, 2, r'用查理定律求氣體在 200 °C 時的體積。', r"Use Charles' law to find the volume of the gas at 200 °C.",
       r'$V=60\times\dfrac{473}{273}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V200), r'$V=60\times\dfrac{473}{273}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V200), '1M+1A'),
     P(2, 3, r'一名學生說：「由 50 °C 加熱至 100 °C，溫度加倍，所以體積也加倍。」用計算評論這說法。', r'A student says, "Heating from 50 °C to 100 °C doubles the temperature, so the volume also doubles." Comment on this statement with a calculation.',
       r'$\dfrac{V_{100}}{V_{50}}=\dfrac{373}{323}=%s$ \quad 1M\\體積只增加約 %s\%%，不是加倍；說法錯誤，因要用開氏溫度 \quad 1A' % (sf(r57), sf((r57 - 1) * 100, 2)),
       r'$\dfrac{V_{100}}{V_{50}}=\dfrac{373}{323}=%s$ \quad 1M\\The volume increases by only about %s\%%, not doubled; the statement is wrong because kelvin temperatures must be used \quad 1A' % (sf(r57), sf((r57 - 1) * 100, 2)), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1', fig=gr7))

# vt-SQ8 中：注射器在水浴
V1, c1, c2 = 40.0, 20, 60
V2 = V1 * K(c2) / K(c1)
Q.append(sq(2,
    r'圖 1 中，一支出口封住的注射器內有 40.0 cm$^3$ 空氣，溫度為 20 °C。柱塞可自由移動，摩擦可略去不計。注射器被放入 60 °C 的熱水中。',
    r'In Figure 1, a syringe with its outlet sealed contains 40.0 cm$^3$ of air at 20 °C. The plunger is free to move and friction is negligible. The syringe is put into hot water at 60 °C.',
    [P(1, 2, r'解釋為何注射器內空氣的壓強保持不變。', r'Explain why the pressure of the air in the syringe remains constant.',
       r'柱塞可自由移動，平衡時空氣壓強一直等於大氣壓強（加柱塞重量產生的壓強）\quad 1',
       r'The plunger is free to move, so at equilibrium the air pressure always equals atmospheric pressure (plus that due to the weight of the plunger) \quad 1', '1'),
     P(2, 2, r'求空氣的最終體積。', r'Find the final volume of the air.',
       r'$V_2=40.0\times\dfrac{333}{293}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V2), r'$V_2=40.0\times\dfrac{333}{293}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V2), '1M+1A'),
     P(1, 2, r'若柱塞與筒壁之間有明顯的摩擦，量得的最終體積會比 (b) 的答案大還是小？簡單解釋。', r'If there is significant friction between the plunger and the barrel, will the measured final volume be larger or smaller than the answer to (b)? Explain briefly.',
       r'較小：摩擦阻礙柱塞外移，空氣壓強須升高才可推動柱塞，所以膨脹較少 \quad 1',
       r'Smaller: friction opposes the outward motion, so the air pressure must rise before the plunger moves, and the air expands less \quad 1', '1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_syringe)))

# vt-SQ9 難：先定壓後定容
L1, Lst, c1, pa, c3 = 30, 50, 27, 101, 327
Tst = K(c1) * Lst / L1
p3 = pa * K(c3) / Tst
cyl9 = {}
for L in ('zh', 'en'):
    cyl9['fig_' + L] = fig_cyl(L, gl=2.4, stop=4.0, lab_len='30 cm', lab_stop='50 cm', wall=5.0)
Q.append(sq(3,
    r'圖 1 中的水平氣缸以一個可自由移動的無摩擦活塞封住一些空氣。最初空氣柱長 30 cm，溫度為 27 °C，壓強等於大氣壓強 101 kPa。氣缸內有擋塊，當空氣柱長度達到 50 cm 時（圖中虛線位置），活塞便會被擋塊擋住。空氣被慢慢加熱至 327 °C。',
    r'In Figure 1, a horizontal cylinder is closed by a frictionless piston which is free to move, trapping some air. Initially the air column is 30 cm long, at 27 °C and at atmospheric pressure, 101 kPa. There are stoppers in the cylinder: when the air column reaches 50 cm (the dashed position in the figure), the piston is stopped by them. The air is heated slowly to 327 °C.',
    [P(2, 2, r'求活塞剛碰到擋塊時空氣的溫度。', r'Find the temperature of the air when the piston just reaches the stopper.',
       r'$T=300\times\dfrac{50}{30}$ \quad 1M\\$=%s$ K（%s °C）\quad 1A' % (g(Tst), g(Tst - 273)), r'$T=300\times\dfrac{50}{30}$ \quad 1M\\$=%s$ K (%s °C) \quad 1A' % (g(Tst), g(Tst - 273)), '1M+1A'),
     P(2, 2, r'求空氣在 327 °C 時的壓強。', r'Find the pressure of the air at 327 °C.',
       r'$p=101\times\dfrac{600}{%s}$ \quad 1M\\$=%s$ kPa \quad 1A' % (g(Tst), sf(p3)), r'$p=101\times\dfrac{600}{%s}$ \quad 1M\\$=%s$ kPa \quad 1A' % (g(Tst), sf(p3)), '1M+1A'),
     P(2, 2, r'寫出加熱過程中，活塞碰到擋塊之前及之後各應使用的氣體定律，並說明原因。', r'State the gas law that applies before and after the piston reaches the stopper, giving reasons.',
       r'之前：查理定律，活塞可自由移動，壓強不變 \quad 1\\之後：壓強定律，活塞被擋住，體積不變 \quad 1',
       r"Before: Charles' law, as the free piston keeps the pressure constant \quad 1\\After: the pressure law, as the piston is held by the stopper and the volume is constant \quad 1", '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', **cyl9))

# vt-SQ10 中：定壓氣體溫度計
l0 = 15.0
l100 = l0 * 373 / 273
lx = 17.2
Tx = 273 * lx / l0
Q.append(sq(2,
    r'一支下端封閉的均勻毛細管內，一段濃硫酸困住一條空氣柱，管的上端向大氣開口，可用作簡單的定壓氣體溫度計。0 °C 時空氣柱長 15.0 cm。',
    r'A uniform capillary tube sealed at the lower end contains an air column trapped by a thread of concentrated sulphuric acid; the upper end is open to the atmosphere. It can be used as a simple constant-pressure gas thermometer. At 0 °C the air column is 15.0 cm long.',
    [P(2, 2, r'求 100 °C 時空氣柱的長度。', r'Find the length of the air column at 100 °C.',
       r'$l=15.0\times\dfrac{373}{273}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(l100), r'$l=15.0\times\dfrac{373}{273}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(l100), '1M+1A'),
     P(2, 2, r'空氣柱長 17.2 cm 時，溫度是多少？以 °C 表示。', r'What is the temperature, in °C, when the air column is 17.2 cm long?',
       r'$T=273\times\dfrac{17.2}{15.0}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (sf(Tx, 3), sf(Tx - 273, 2)), r'$T=273\times\dfrac{17.2}{15.0}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (sf(Tx, 3), sf(Tx - 273, 2)), '1M+1A'),
     P(2, 2, r'解釋為何這溫度計的刻度是均勻的（每 1 °C 的長度相同）。', r'Explain why the scale of this thermometer is uniform (equal length per 1 °C).',
       r'$l\propto T=\theta+273$，所以 $l$ 隨 $\theta$ 線性變化 \quad 1\\每升 1 °C，$l$ 增加相同的 $\dfrac{15.0}{273}=%s$ cm \quad 1' % sf(15 / 273, 3),
       r'$l\propto T=\theta+273$, so $l$ varies linearly with $\theta$ \quad 1\\Each 1 °C rise increases $l$ by the same $\dfrac{15.0}{273}=%s$ cm \quad 1' % sf(15 / 273, 3), '1+1')]))

# =====================================================================
# 查理定律 vt：S 7
# =====================================================================
V2 = 2.40 * K(47) / K(7)
Q.append(s(1, 2, 2,
    r'一定質量的氣體在 7 °C 時的體積為 2.40 L。氣體在定壓下被加熱至 47 °C。求氣體的新體積。',
    r'A fixed mass of gas has a volume of 2.40 L at 7 °C. It is heated at constant pressure to 47 °C. Find the new volume of the gas.',
    r'$V_2=2.40\times\dfrac{320}{280}$ \quad 1M\\$=%s$ L \quad 1A' % sf(V2), r'$V_2=2.40\times\dfrac{320}{280}$ \quad 1M\\$=%s$ L \quad 1A' % sf(V2)))

V2 = 500 * K(27) / K(127)
Q.append(s(1, 2, 2,
    r'一個氣缸以可自由移動的無摩擦活塞封住 500 cm$^3$ 氣體，氣體溫度為 127 °C。氣體冷卻至 27 °C。求氣體的最終體積。',
    r'A cylinder closed by a frictionless piston that is free to move contains 500 cm$^3$ of gas at 127 °C. The gas cools to 27 °C. Find the final volume of the gas.',
    r'$V_2=500\times\dfrac{300}{400}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % g(V2), r'$V_2=500\times\dfrac{300}{400}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % g(V2)))

T3 = K(25) * 11.2 / 10.0
Q.append(s(2, 2, 2,
    r'在查理定律的毛細管實驗中，水溫為 25 °C 時空氣柱長 10.0 cm。水被加熱後空氣柱長 11.2 cm。求此時水的溫度，以 °C 表示。',
    r"In the capillary tube experiment on Charles' law, the air column is 10.0 cm long when the water is at 25 °C. After the water is heated, the air column is 11.2 cm long. Find the temperature of the water now, in °C.",
    r'$T=298\times\dfrac{11.2}{10.0}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (sf(T3, 3), sf(T3 - 273, 2)), r'$T=298\times\dfrac{11.2}{10.0}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (sf(T3, 3), sf(T3 - 273, 2))))

V4 = 2.0 * K(77)
Q.append(s(2, 2, 2,
    r'一定質量的氣體在定壓下的 $V$–$T$ 圖是一條穿過原點的直線，斜率為 2.0 cm$^3$ K$^{-1}$。求氣體在 77 °C 時的體積。',
    r'The $V$–$T$ graph of a fixed mass of gas at constant pressure is a straight line through the origin with a slope of 2.0 cm$^3$ K$^{-1}$. Find the volume of the gas at 77 °C.',
    r'$T=350$ K \quad 1M\\$V=2.0\times350=%s$ cm$^3$ \quad 1A' % g(V4), r'$T=350$ K \quad 1M\\$V=2.0\times350=%s$ cm$^3$ \quad 1A' % g(V4)))

V5 = 3.0 * K(-196) / K(22)
Q.append(s(2, 2, 2,
    r'一個綁緊的氣球在 22 °C 時的體積為 3.0 L。把氣球浸入 −196 °C 的液態氮中，球內空氣冷卻至 −196 °C（仍為氣體）。假設球內壓強不變，求氣球的體積。',
    r'A tied balloon has a volume of 3.0 L at 22 °C. It is dipped into liquid nitrogen at −196 °C and the air inside cools to −196 °C (still a gas). Assuming the pressure inside is unchanged, find the volume of the balloon.',
    r'$V_2=3.0\times\dfrac{77}{295}$ \quad 1M\\$=%s$ L \quad 1A' % sf(V5), r'$V_2=3.0\times\dfrac{77}{295}$ \quad 1M\\$=%s$ L \quad 1A' % sf(V5)))

Q.append(s(2, 2, 2,
    r'一定質量的氣體在定壓下，由 0 °C 起每升高 1 °C，體積增加 0 °C 時體積的多少百分比？',
    r'For a fixed mass of gas at constant pressure, starting from 0 °C, by what percentage of its volume at 0 °C does the volume increase for each 1 °C rise in temperature?',
    r'$\dfrac{\Delta V}{V_0}=\dfrac{\Delta T}{T_0}=\dfrac{1}{273}$ \quad 1M\\$=%s\%%$ \quad 1A' % sf(100 / 273), r'$\dfrac{\Delta V}{V_0}=\dfrac{\Delta T}{T_0}=\dfrac{1}{273}$ \quad 1M\\$=%s\%%$ \quad 1A' % sf(100 / 273)))

T7 = 45 / 0.15
Q.append(s(3, 3, 3,
    r'一定質量的氣體在定壓下被加熱，溫度升高 45 K 後，體積增加了 15\%。求氣體原來的溫度，以 °C 表示。',
    r'A fixed mass of gas is heated at constant pressure. When its temperature rises by 45 K, its volume increases by 15\%. Find the original temperature of the gas, in °C.',
    r'$\dfrac{\Delta V}{V_1}=\dfrac{\Delta T}{T_1}$ \quad 1M\\$T_1=\dfrac{45}{0.15}=%s$ K \quad 1A\\$\theta_1=%s$ °C \quad 1A' % (g(T7), g(T7 - 273)),
    r'$\dfrac{\Delta V}{V_1}=\dfrac{\Delta T}{T_1}$ \quad 1M\\$T_1=\dfrac{45}{0.15}=%s$ K \quad 1A\\$\theta_1=%s$ °C \quad 1A' % (g(T7), g(T7 - 273))))

# =====================================================================
# 氣體壓強與絕對零度 kelvin：MC 16
# =====================================================================
T = 'kelvin'

# k-MC1 易
Q.append(mc(1,
    r'液態氮在大氣壓下的沸點是 77 K。這溫度等於多少 °C？',
    r'The boiling point of liquid nitrogen at atmospheric pressure is 77 K. What is this temperature in °C?',
    '−196 °C', ['196 °C', '350 °C', '−77 °C'], 'A',
    r'$\theta=T-273=77-273=-196$ °C。B：漏了負號；C：誤把 273 加上；D：誤以為 K 與 °C 數值相同。',
    r'$\theta=T-273=77-273=-196$ °C. B: minus sign missing; C: 273 wrongly added; D: K and °C values wrongly taken as equal.'))

# k-MC2 易
Q.append(mc(1,
    r'一杯水的溫度由 20 °C 升至 50 °C。以開爾文表示，溫度升高了多少？',
    r'The temperature of a cup of water rises from 20 °C to 50 °C. What is the rise in temperature in kelvins?',
    '30 K', ['303 K', '323 K', '596 K'], 'B',
    r'K 與 °C 的分度大小相同，溫度變化的數值相同：$\Delta T=50-20=30$ K。A、C：把溫度變化或終溫錯誤加上 273；D：把兩個開氏溫度相加。',
    r'A kelvin is the same size as a degree Celsius, so a temperature change has the same value: $\Delta T=50-20=30$ K. A, C: 273 wrongly added to the change or the final value; D: the two kelvin temperatures added.'))

# k-MC3 易：外推交點的意義
gr3 = graph(-300, 100, 100, 150, 50, r'$\theta$ / °C', r'$p$ / kPa',
            [([(-273, 0), (0, 100)], 'thick,dashed'), ([(0, 100), (100, 100 * 373 / 273)], 'thick')], u=1.1,
            labels=[(-273, 0, 'X', 'above left')])
Q.append(mc(1,
    r'下圖顯示一定質量的氣體在定容下的壓強 $p$ 隨攝氏溫度 $\theta$ 的變化，虛線是外推部分，與 $\theta$ 軸交於 X。X 代表甚麼？',
    r'The graph shows how the pressure $p$ of a fixed mass of gas at constant volume varies with the Celsius temperature $\theta$. The dashed part is the extrapolation, meeting the $\theta$-axis at X. What does X represent?',
    ('絕對零度，約 −273 °C', 'absolute zero, about −273 °C'),
    [('冰的熔點，0 °C', 'the melting point of ice, 0 °C'),
     ('氣體液化的溫度', 'the temperature at which the gas liquefies'),
     ('壓強等於大氣壓強時的溫度', 'the temperature at which the pressure equals atmospheric pressure')], 'C',
    r'把直線外推至 $p=0$，得到的溫度是絕對零度（0 K，約 −273 °C）。B：真實氣體在到達絕對零度前已液化，液化溫度並不是外推交點。',
    r'Extrapolating the straight line to $p=0$ gives absolute zero (0 K, about −273 °C). B: real gases liquefy before reaching absolute zero; the liquefaction temperature is not the intercept.',
    fig=gr3))

# k-MC4 中：由兩點外推
xa, pa_, xb, pb_ = 20, 108, 100, 138
slope = (pb_ - pa_) / (xb - xa)
th0 = xa - pa_ / slope
gr4 = graph(0, 100, 20, 150, 30, r'$\theta$ / °C', r'$p$ / kPa', [([(xa, pa_), (xb, pb_)], 'thick')], u=1.0, pts=[(xa, pa_), (xb, pb_)])
Q.append(mc(3,
    r'一名學生在定容下量度一定質量氣體的壓強 $p$ 及溫度 $\theta$，畫出下圖的直線，直線通過 (20 °C, 108 kPa) 及 (100 °C, 138 kPa)。把直線外推至 $p=0$，所得的溫度是多少？',
    r'A student measures the pressure $p$ and temperature $\theta$ of a fixed mass of gas at constant volume and draws the straight line shown, which passes through (20 °C, 108 kPa) and (100 °C, 138 kPa). What temperature is obtained by extrapolating the line to $p=0$?',
    '%s °C' % sn(th0, 3), ['%s °C' % sn(-pa_ / slope, 3), '−273 °C', '%s °C' % sn(xa - pb_ / slope, 3)], 'D',
    r'斜率 $=\dfrac{138-108}{100-20}=%s$ kPa °C$^{-1}$；由 (20, 108) 降至 $p=0$ 需降溫 $\dfrac{108}{%s}=288$ °C，所以 $\theta=20-288=%s$ °C。A：忘了由 20 °C 起計；B：只是課本數值，不是由數據求得；C：用了 138 kPa 但由 20 °C 起計。' % (sf(slope, 3), sf(slope, 3), sn(th0, 3)),
    r'Slope $=\dfrac{138-108}{100-20}=%s$ kPa °C$^{-1}$; from (20, 108) the temperature must fall by $\dfrac{108}{%s}=288$ °C to reach $p=0$, so $\theta=20-288=%s$ °C. A: forgot to start from 20 °C; B: the textbook value, not obtained from the data; C: 138 kPa used with a start at 20 °C.' % (sf(slope, 3), sf(slope, 3), sn(th0, 3)),
    fig=gr4))

# k-MC5 中：每 °C 體積增幅
V0 = 50.0
dv = V0 / 273
Q.append(mc(2,
    r'一定質量的氣體在定壓下於 0 °C 時的體積為 50.0 cm$^3$。溫度每升高 1 °C，氣體的體積增加多少？',
    r'A fixed mass of gas at constant pressure has a volume of 50.0 cm$^3$ at 0 °C. By how much does its volume increase for each 1 °C rise in temperature?',
    '%s cm$^3$' % sf(dv, 3), ['0.500 cm$^3$', '%s cm$^3$' % sf(V0 * 100 / 273, 3), '%s cm$^3$' % sf(V0 / 373, 3)], 'C',
    r'$V\propto T$，由 0 °C（273 K）起每升 1 K，體積增加 $\dfrac{1}{273}\times50.0=%s$ cm$^3$。A：誤以為每 °C 增加 1\%%；B：求出的是升 100 °C 的增幅；D：錯用 373 K。' % sf(dv, 3),
    r'$V\propto T$, so from 0 °C (273 K) each 1 K rise increases the volume by $\dfrac{1}{273}\times50.0=%s$ cm$^3$. A: 1\%% per °C wrongly assumed; B: the increase for a 100 °C rise; D: 373 K wrongly used.' % sf(dv, 3)))

# k-MC6 易：atm
pk = 2.2 * 101
Q.append(mc(1,
    r'一個輪胎內空氣的壓強為 2.2 atm（1 atm = 101 kPa）。以 kPa 表示，這壓強是多少？',
    r'The pressure of the air in a tyre is 2.2 atm (1 atm = 101 kPa). What is this pressure in kPa?',
    kpa(pk), [kpa(101 / 2.2), kpa(2.2 * 1.01, 3), kpa(2.2 * 101 * 1e3, 3)], 'D',
    r'$p=2.2\times101=%s$ kPa。A：錯用除法；B：把 1 atm 當作 1.01 kPa；C：多乘了 $10^3$（得出的是以 Pa 計的數值）。' % sf(pk),
    r'$p=2.2\times101=%s$ kPa. A: divided instead; B: 1 atm taken as 1.01 kPa; C: an extra factor of $10^3$ (this is the value in Pa).' % sf(pk)))

# k-MC7 中：判斷
Q.append(mc(2,
    r'下列哪些陳述是正確的？\\(1) 一定質量的氣體由 27 °C 被加熱至 54 °C，其開氏溫度加倍。\\(2) 溫度改變 15 °C 等於改變 15 K。\\(3) 一定質量的氣體在定容下，於 0 °C 時壓強不為零。',
    r'Which of the following statements is/are correct?\\(1) When a fixed mass of gas is heated from 27 °C to 54 °C, its kelvin temperature doubles.\\(2) A temperature change of 15 °C equals a change of 15 K.\\(3) For a fixed mass of gas at constant volume, the pressure at 0 °C is not zero.',
    st('23'), [st('2'), st('12'), st('123')], 'B',
    r'(1) 錯：300 K 升至 327 K，並非加倍。(2) 正確：兩種溫標的分度大小相同。(3) 正確：0 °C = 273 K，壓強只在 0 K 時外推為零。',
    r'(1) is wrong: 300 K to 327 K is not a doubling. (2) is correct: the two scales have the same interval size. (3) is correct: 0 °C = 273 K; the pressure only extrapolates to zero at 0 K.'))

# k-MC8 中：不可能的溫度
Q.append(mc(2,
    r'下列哪一個溫度不可能存在？',
    r'Which of the following temperatures cannot exist?',
    '−300 °C', ['−250 °C', '10 K', '−200 °C'], 'D',
    r'最低可能的溫度是絕對零度 0 K = −273 °C。−300 °C 低於絕對零度，所以不可能存在。−250 °C = 23 K、−200 °C = 73 K，都高於 0 K。',
    r'The lowest possible temperature is absolute zero, 0 K = −273 °C. −300 °C is below absolute zero, so it cannot exist. −250 °C = 23 K and −200 °C = 73 K are both above 0 K.'))

# k-MC9 中：p–T 與 p–θ 圖比較
Q.append(mc(2,
    r'同一組定容氣體的數據分別畫成 $p$–$T$ 圖（$T$ 以 K 計）和 $p$–$\theta$ 圖（$\theta$ 以 °C 計），兩個圖的橫軸每格代表相同的溫度間隔。下列哪些陳述是正確的？\\(1) 兩條線的斜率相同。\\(2) $p$–$T$ 線穿過原點。\\(3) $p$–$\theta$ 線在 $p$ 軸上的截距等於氣體在 0 °C 時的壓強。',
    r'The same set of constant-volume gas data is plotted as a $p$–$T$ graph ($T$ in K) and as a $p$–$\theta$ graph ($\theta$ in °C), with the same temperature interval per division on the horizontal axes. Which of the following statements is/are correct?\\(1) The two lines have the same slope.\\(2) The $p$–$T$ line passes through the origin.\\(3) The intercept of the $p$–$\theta$ line on the $p$-axis equals the pressure of the gas at 0 °C.',
    st('123'), [st('2'), st('23'), st('12')], 'A',
    r'(1) 正確：$\Delta T=\Delta\theta$，斜率 $\dfrac{\Delta p}{\Delta T}=\dfrac{\Delta p}{\Delta\theta}$。(2) 正確：$p\propto T$。(3) 正確：$p$ 軸位於 $\theta=0$ °C。',
    r'(1) is correct: $\Delta T=\Delta\theta$, so $\dfrac{\Delta p}{\Delta T}=\dfrac{\Delta p}{\Delta\theta}$. (2) is correct: $p\propto T$. (3) is correct: the $p$-axis is at $\theta=0$ °C.'))

# k-MC10 中：三種氣體 V–θ 線交於同一點
gr10 = graph(-300, 100, 100, 100, 25, r'$\theta$ / °C', r'$V$ / cm$^3$',
             [([(-273, 0), (0, v)], 'dashed') for v in (30, 50, 70)] +
             [([(0, v), (100, v * 373 / 273)], 'thick') for v in (30, 50, 70)], u=1.1,
             labels=[(100, v * 373 / 273, t, 'right') for v, t in ((30, 'P'), (50, 'Q'), (70, 'R'))])
Q.append(mc(2,
    r'三種不同的氣體 P、Q、R 各自在恆定壓強下被加熱，下圖顯示它們的體積 $V$ 隨攝氏溫度 $\theta$ 的變化；虛線是外推部分。三條線外推後交於同一點。這結果表示',
    r'Three different gases P, Q and R are each heated at constant pressure. The graph shows how their volumes $V$ vary with the Celsius temperature $\theta$; the dashed parts are extrapolations. The three lines meet at the same point when extrapolated. This shows that',
    ('絕對零度與氣體的種類及數量無關。', 'absolute zero does not depend on the kind or the amount of gas.'),
    [('三種氣體在 0 °C 時的體積相同。', 'the three gases have the same volume at 0 °C.'),
     ('三種氣體在 −273 °C 時都會液化。', 'all three gases liquefy at −273 °C.'),
     ('三種氣體的質量相同。', 'the three gases have the same mass.')], 'D',
    r'不論氣體種類或數量，$V$–$\theta$ 線外推後都在 −273 °C 時 $V=0$，所以絕對零度是一個普適的溫度。A：0 °C 時三者體積不同；B：真實氣體在較高溫度已液化，交點是外推得出的；C：圖不能顯示質量相同。',
    r'Whatever the kind or amount of gas, the $V$–$\theta$ lines extrapolate to $V=0$ at −273 °C, so absolute zero is a universal temperature. A: the volumes differ at 0 °C; B: real gases liquefy at higher temperatures, and the meeting point is obtained by extrapolation; C: the graph does not show equal masses.',
    fig=gr10))

# k-MC11 難：連接管的空氣在室溫
Vf, vt_, Tr = 500.0, 20.0, 293.0
def p_of(Tb):
    return 1.0 / (Vf / Tb + vt_ / Tr)
p0_, p100_ = p_of(273.0), p_of(373.0)
th_int = -100 * p0_ / (p100_ - p0_)
assert th_int < -273
Q.append(mc(3,
    r'一名學生用燒瓶、壓強計及水浴量度定容下空氣的壓強，並由 0 °C 及 100 °C 的讀數外推求絕對零度。連接燒瓶與壓強計的管較長，管內部分空氣一直留在水浴外，溫度保持在室溫。與 −273 °C 比較，他所得的絕對零度會怎樣？',
    r'A student uses a flask, a pressure gauge and a water bath to measure the pressure of air at constant volume, and finds absolute zero by extrapolating from the readings at 0 °C and 100 °C. The tube connecting the flask to the gauge is rather long, and some of the air in it stays outside the water bath at room temperature. Compared with −273 °C, how would his value of absolute zero be?',
    ('較低（較負）', 'lower (more negative)'),
    [('較高（較接近 0 °C）', 'higher (closer to 0 °C)'),
     ('相同', 'the same'),
     ('無法外推，因為圖不再是直線', 'it cannot be extrapolated because the graph is no longer a straight line')], 'A',
    r'管內空氣不隨水浴升溫，水浴升溫時瓶內部分空氣被推入管中，壓強的升幅比應有的小，即壓強隨溫度增加的比例較小（$\dfrac{\Delta p}{p_0}$ 較小）。外推時要降溫更多才到 $p=0$，所以得出的絕對零度較 −273 °C 低。（以瓶 500 cm$^3$、管 20 cm$^3$ 估算約為 %s °C。）' % sn(th_int, 3),
    r'The air in the tube is not heated with the bath, and some air from the flask is pushed into the tube as the bath warms, so the pressure rises less than it should; the fractional rise $\dfrac{\Delta p}{p_0}$ is smaller. Extrapolation therefore needs a larger fall in temperature to reach $p=0$, giving a value lower than −273 °C. (With a 500 cm$^3$ flask and a 20 cm$^3$ tube, about %s °C.)' % sn(th_int, 3)))

# k-MC12 易：開氏溫度加倍
Q.append(mc(2,
    r'一定質量的氣體原來的溫度為 −23 °C。若要使其開氏溫度加倍，氣體的溫度須變為多少？',
    r'A fixed mass of gas is originally at −23 °C. What must its temperature become for its kelvin temperature to be doubled?',
    '%d °C' % (2 * 250 - 273), ['−46 °C', '500 °C', '250 °C'], 'C',
    r'$T=2\times250=500$ K，即 $500-273=%d$ °C。A：只把攝氏溫度加倍；B：沒有換回 °C；D：把 250 K 誤當作 250 °C。' % (2 * 250 - 273),
    r'$T=2\times250=500$ K, i.e. $500-273=%d$ °C. A: only the Celsius value doubled; B: not converted back to °C; D: 250 K mistaken for 250 °C.' % (2 * 250 - 273)))

# k-MC13 中：壓強與力
p13, A13 = 1.2e5, 25e-4
F13 = p13 * A13
Q.append(mc(2,
    r'一個氣缸內氣體的壓強為 $1.2\times10^{5}$ Pa。活塞的面積為 25 cm$^2$。氣體對活塞的作用力是多少？',
    r'The pressure of the gas in a cylinder is $1.2\times10^{5}$ Pa. The area of the piston is 25 cm$^2$. What is the force exerted by the gas on the piston?',
    '%s N' % g(F13), ['%s N' % g(p13 * 25e-2), r'$%s$ N' % sci(p13 * 25, 2), '%s N' % g(p13 / 25)], 'B',
    r'$F=pA=(1.2\times10^{5})(25\times10^{-4})=%s$ N。A：把 cm$^2$ 錯換成 $10^{-2}$ m$^2$；C：沒有換算面積單位；D：錯用 $\dfrac{p}{A}$。' % g(F13),
    r'$F=pA=(1.2\times10^{5})(25\times10^{-4})=%s$ N. A: cm$^2$ wrongly converted with $10^{-2}$; C: area unit not converted; D: $\dfrac{p}{A}$ wrongly used.' % g(F13)))

# k-MC14 難：毛細管數據外推
la, ta, lb, tb = 10.0, 10, 12.5, 80
dl = (lb - la) / (tb - ta)
t0 = ta - la / dl
Q.append(mc(3,
    r'在查理定律的毛細管實驗中，水溫為 10 °C 時空氣柱長 10.0 cm，水溫為 80 °C 時空氣柱長 12.5 cm。假設空氣柱長度隨溫度均勻改變，把數據外推至長度為零，所得的溫度是多少？',
    r"In the capillary tube experiment on Charles' law, the air column is 10.0 cm long when the water is at 10 °C and 12.5 cm long at 80 °C. Assuming the length changes uniformly with temperature, what temperature is obtained by extrapolating the data to zero length?",
    '%s °C' % sn(t0, 3), ['%s °C' % sn(-la / dl, 3), '%s °C' % sn(-la / dl - ta, 3), '−273 °C'], 'C',
    r'每 °C 長度增加 $\dfrac{12.5-10.0}{80-10}=%s$ cm；由 10 °C 降至 $l=0$ 需降 $\dfrac{10.0}{%s}=280$ °C，所以 $\theta=10-280=%s$ °C。A：忘了由 10 °C 起計；B：把 10 °C 減而不是加；D：課本數值，不是由數據求得。' % (sf(dl, 3), sf(dl, 3), sn(t0, 3)),
    r'Increase in length per °C $=\dfrac{12.5-10.0}{80-10}=%s$ cm; from 10 °C the temperature must fall by $\dfrac{10.0}{%s}=280$ °C to reach $l=0$, so $\theta=10-280=%s$ °C. A: forgot to start from 10 °C; B: 10 °C subtracted instead of added; D: the textbook value, not obtained from the data.' % (sf(dl, 3), sf(dl, 3), sn(t0, 3))))

# k-MC15 難：攝氏溫度加倍
th15 = 273 * 0.2 / (2 - 1.2)
Q.append(mc(3,
    r'一定質量的氣體在定容下的溫度為 $\theta$（以 °C 計）。當它的攝氏溫度加倍至 $2\theta$ 時，壓強變為原來的 1.2 倍。$\theta$ 是多少？',
    r'A fixed mass of gas at constant volume is at temperature $\theta$ (in °C). When its Celsius temperature is doubled to $2\theta$, its pressure becomes 1.2 times the original value. What is $\theta$?',
    '%s °C' % sf(th15, 2), ['%s °C' % sf(273 * 0.2, 3), '%s °C' % sf(th15 + 273, 3), '%s °C' % sf(2 * th15, 3)], 'D',
    r'$\dfrac{2\theta+273}{\theta+273}=1.2\Rightarrow 2\theta+273=1.2\theta+327.6\Rightarrow\theta=\dfrac{54.6}{0.8}=%s$ °C。A：只算出 $0.2\times273$；B：求出的是開氏溫度卻寫成 °C；C：求出的是 $2\theta$。' % sf(th15, 3),
    r'$\dfrac{2\theta+273}{\theta+273}=1.2\Rightarrow 2\theta+273=1.2\theta+327.6\Rightarrow\theta=\dfrac{54.6}{0.8}=%s$ °C. A: only $0.2\times273$ found; B: the kelvin value written as °C; C: this is $2\theta$.' % sf(th15, 3)))

# k-MC16 易：單位
Q.append(mc(1,
    r'下列哪一個單位等於帕斯卡（Pa）？',
    r'Which of the following units is equivalent to the pascal (Pa)?',
    r'N m$^{-2}$', [r'N m$^{2}$', r'N m$^{-1}$', r'kg m s$^{-2}$'], 'A',
    r'$p=\dfrac{F}{A}$，所以 1 Pa = 1 N m$^{-2}$。D 是力的單位（N）。',
    r'$p=\dfrac{F}{A}$, so 1 Pa = 1 N m$^{-2}$. D is the unit of force (N).'))

# =====================================================================
# 氣體壓強與絕對零度 kelvin：SQ 10
# =====================================================================
T = 'kelvin'

# k-SQ1 中：燒瓶數據求絕對零度
thk = [10, 30, 50, 70, 90]
pk_ = [103.6, 111.0, 118.4, 125.5, 133.1]
rowsk = [(r'$\theta$ / °C', [g(c) for c in thk]), (r'$p$ / kPa', ['%.1f' % x for x in pk_])]
sl = (pk_[-1] - pk_[0]) / (thk[-1] - thk[0])
t0 = thk[0] - pk_[0] / sl
Q.append(sq(2,
    r'一名學生用圖 1 的裝置量度燒瓶內空氣在不同溫度 $\theta$ 時的壓強 $p$，以估算絕對零度。',
    r'A student uses the set-up in Figure 1 to measure the pressure $p$ of the air in a flask at different temperatures $\theta$, in order to estimate absolute zero.',
    [P(3, 4, r'下表是實驗所得的數據。用 10 °C 及 90 °C 的數據求 $p$–$\theta$ 線的斜率，再把線外推至 $p=0$，估算絕對零度。', r'The table shows the results. Use the data at 10 °C and 90 °C to find the slope of the $p$–$\theta$ line, then extrapolate the line to $p=0$ to estimate absolute zero.',
       r'斜率 $=\dfrac{133.1-103.6}{90-10}=%s$ kPa °C$^{-1}$ \quad 1M\\由 10 °C 降溫 $\dfrac{103.6}{%s}=%s$ °C \quad 1M\\絕對零度 $\approx%s$ °C \quad 1A' % (sf(sl, 3), sf(sl, 3), sf(pk_[0] / sl, 3), sf(t0, 3)),
       r'slope $=\dfrac{133.1-103.6}{90-10}=%s$ kPa °C$^{-1}$ \quad 1M\\fall from 10 °C $=\dfrac{103.6}{%s}=%s$ °C \quad 1M\\absolute zero $\approx%s$ °C \quad 1A' % (sf(sl, 3), sf(sl, 3), sf(pk_[0] / sl, 3), sf(t0, 3)), '2M+1A',
       fig=table(rowsk, cw=1.25)),
     P(1, 1, r'為何燒瓶要完全浸在水中？', r'Why must the flask be completely immersed in the water?',
       r'令瓶內所有空氣都與水同溫 \quad 1', r'so that all the air in the flask is at the water temperature \quad 1', '1'),
     P(1, 2, r'所得數值與 −273 °C 略有不同。提出一個可能的原因。', r'The value obtained differs slightly from −273 °C. Suggest one possible reason.',
       r'連接管內的空氣不在水中（溫度較低）／讀數有誤差／空氣未達水溫 \quad 1', r'the air in the connecting tube is not in the water (cooler) / reading errors / the air had not reached the water temperature \quad 1', '1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_flask)))

# k-SQ2 易：V–θ 圖外推
grk2 = graph(-300, 100, 100, 50, 10, r'$\theta$ / °C', r'$V$ / cm$^3$',
             [([(-273, 0), (0, 30)], 'dashed'), ([(0, 30), (100, 30 * 373 / 273)], 'thick')], u=1.2)
Q.append(sq(1,
    r'圖 1 顯示在查理定律實驗中，一定質量的空氣在定壓下的體積 $V$ 隨攝氏溫度 $\theta$ 的變化。實線是量度所得的部分，虛線是外推部分。',
    r"Figure 1 shows how the volume $V$ of a fixed mass of air at constant pressure varies with the Celsius temperature $\theta$ in an experiment on Charles' law. The solid line is the measured part and the dashed line is the extrapolation.",
    [P(1, 1, r'寫出外推線與 $\theta$ 軸相交的溫度。', r'State the temperature at which the extrapolated line meets the $\theta$-axis.',
       r'−273 °C \quad 1A', r'−273 °C \quad 1A', '1A'),
     P(1, 1, r'以開爾文表示這溫度。', r'Express this temperature in kelvins.',
       r'0 K \quad 1A', r'0 K \quad 1A', '1A'),
     P(2, 2, r'解釋為何低溫的部分只能外推，不能直接量度。', r'Explain why the low-temperature part can only be extrapolated and not measured directly.',
       r'空氣冷卻至足夠低溫時會液化 \quad 1\\液化後不再是氣體，不遵守查理定律 \quad 1', r"The air liquefies when cooled to a low enough temperature \quad 1\\It is then no longer a gas and does not obey Charles' law \quad 1", '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', fig=grk2))

# k-SQ3 易：攝氏錯誤
p2 = 100 * K(20) / K(10)
Td = 2 * K(10)
Q.append(sq(1,
    r'一個剛性容器內的氣體在 10 °C 時的壓強為 100 kPa。氣體被加熱至 20 °C。一名學生寫道：「溫度由 10 °C 升至 20 °C，加倍了，所以壓強變為 200 kPa。」',
    r'The gas in a rigid container has a pressure of 100 kPa at 10 °C. The gas is heated to 20 °C. A student writes, "The temperature rises from 10 °C to 20 °C, which is doubled, so the pressure becomes 200 kPa."',
    [P(1, 1, r'指出學生的錯誤。', r"Point out the student's mistake.",
       r'壓強與開氏溫度成正比，不是與攝氏溫度成正比 \quad 1', r'The pressure is proportional to the kelvin temperature, not the Celsius temperature \quad 1', '1'),
     P(2, 2, r'求氣體在 20 °C 時的正確壓強。', r'Find the correct pressure of the gas at 20 °C.',
       r'$p=100\times\dfrac{293}{283}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p2), r'$p=100\times\dfrac{293}{283}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p2), '1M+1A'),
     P(2, 2, r'氣體要加熱至甚麼溫度（以 °C 表示），壓強才真正變為 200 kPa？', r'To what temperature (in °C) must the gas be heated for its pressure to really become 200 kPa?',
       r'$T=2\times283=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (g(Td), g(Td - 273)), r'$T=2\times283=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (g(Td), g(Td - 273)), '1M+1A')]))

# k-SQ4 中：atm、力、冷卻
pa4 = 3.0 * 1.01e5
F4 = pa4 * 2.0e-4
p4 = pa4 * K(15) / K(35)
Q.append(sq(2,
    r'一個密封的潛水氣瓶放在 35 °C 的陽光下，瓶上壓強計顯示瓶內空氣的壓強為 3.0 atm（1 atm = $1.01\times10^{5}$ Pa）。瓶的出氣閥面積為 2.0 cm$^2$。',
    r'A sealed diving cylinder is left in sunlight at 35 °C. Its gauge shows that the pressure of the air inside is 3.0 atm (1 atm = $1.01\times10^{5}$ Pa). The area of the outlet valve is 2.0 cm$^2$.',
    [P(1, 1, r'以 Pa 表示瓶內空氣的壓強。', r'Express the pressure of the air inside in Pa.',
       r'$3.0\times1.01\times10^{5}=%s$ Pa \quad 1A' % sci(pa4, 3), r'$3.0\times1.01\times10^{5}=%s$ Pa \quad 1A' % sci(pa4, 3), '1A'),
     P(2, 2, r'求瓶內空氣對出氣閥的作用力。', r'Find the force exerted by the air inside on the outlet valve.',
       r'$F=pA=(%s)(2.0\times10^{-4})$ \quad 1M\\$=%s$ N \quad 1A' % (sci(pa4, 3), sf(F4)), r'$F=pA=(%s)(2.0\times10^{-4})$ \quad 1M\\$=%s$ N \quad 1A' % (sci(pa4, 3), sf(F4)), '1M+1A'),
     P(2, 2, r'氣瓶被搬到 15 °C 的室內，瓶內空氣冷卻至 15 °C。求瓶內空氣的壓強，以 Pa 表示。', r'The cylinder is moved indoors at 15 °C and the air inside cools to 15 °C. Find the pressure of the air inside in Pa.',
       r'$p=%s\times\dfrac{288}{308}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sci(pa4, 3), sci(p4, 3)), r'$p=%s\times\dfrac{288}{308}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sci(pa4, 3), sci(p4, 3)), '1M+1A')]))

# k-SQ5 難：氣體溫度計校準
pi, ps, px = 76.0, 103.8, 90.0
t0 = -100 * pi / (ps - pi)
tx = 100 * (px - pi) / (ps - pi)
Q.append(sq(3,
    r'一個定容氣體溫度計在冰點（0 °C）時的壓強讀數為 76.0 kPa，在汽點（100 °C）時為 103.8 kPa。',
    r'A constant-volume gas thermometer reads 76.0 kPa at the ice point (0 °C) and 103.8 kPa at the steam point (100 °C).',
    [P(2, 2, r'假設壓強隨溫度均勻變化，利用這兩個讀數估算絕對零度，以 °C 表示。', r'Assuming the pressure changes uniformly with temperature, use these two readings to estimate absolute zero in °C.',
       r'每 °C 壓強增加 $\dfrac{103.8-76.0}{100}=%s$ kPa \quad 1M\\絕對零度 $=-\dfrac{76.0}{%s}=%s$ °C \quad 1A' % (sf((ps - pi) / 100, 3), sf((ps - pi) / 100, 3), sf(t0, 3)),
       r'increase per °C $=\dfrac{103.8-76.0}{100}=%s$ kPa \quad 1M\\absolute zero $=-\dfrac{76.0}{%s}=%s$ °C \quad 1A' % (sf((ps - pi) / 100, 3), sf((ps - pi) / 100, 3), sf(t0, 3)), '1M+1A'),
     P(2, 2, r'溫度計放入某液體中時讀數為 90.0 kPa。求液體的溫度，以 °C 表示。', r'When the thermometer is placed in a liquid, it reads 90.0 kPa. Find the temperature of the liquid in °C.',
       r'$\theta=\dfrac{90.0-76.0}{103.8-76.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(tx, 3), r'$\theta=\dfrac{90.0-76.0}{103.8-76.0}\times100$ \quad 1M\\$=%s$ °C \quad 1A' % sf(tx, 3), '1M+1A'),
     P(1, 1, r'以開爾文表示 (b) 的溫度。', r'Express the temperature in (b) in kelvins.',
       r'$%s+273=%s$ K \quad 1A' % (sf(tx, 3), sf(tx + 273, 3)), r'$%s+273=%s$ K \quad 1A' % (sf(tx, 3), sf(tx + 273, 3)), '1A')]))

# k-SQ6 易：注射器數據 V/T
th6 = [20, 40, 60, 80]
k6 = 0.200
V6 = [k6 * K(c) for c in th6]
rows6 = [(r'$\theta$ / °C', [g(c) for c in th6]), (r'$V$ / cm$^3$', [sf(x, 3) for x in V6])]
Q.append(sq(1,
    r'一名學生在定壓下量度注射器內一定質量空氣的體積 $V$ 及溫度 $\theta$，結果如下表。',
    r'A student measures the volume $V$ and temperature $\theta$ of a fixed mass of air in a syringe at constant pressure. The results are shown in the table.',
    [P(1, 1, r'把各溫度換算為 K。', r'Convert each temperature to K.',
       r'%s K \quad 1' % '、'.join(g(K(c)) for c in th6), r'%s K \quad 1' % ', '.join(g(K(c)) for c in th6), '1'),
     P(2, 2, r'計算各組數據的 $\dfrac{V}{T}$ 及 $\dfrac{V}{\theta}$。', r'Calculate $\dfrac{V}{T}$ and $\dfrac{V}{\theta}$ for each set of data.',
       r'$\dfrac{V}{T}$ 都等於 %s cm$^3$ K$^{-1}$ \quad 1\\$\dfrac{V}{\theta}$ = %s（不是常數）\quad 1' % (sf(k6, 3), '、'.join(sf(v / c, 3) for v, c in zip(V6, th6))),
       r'$\dfrac{V}{T}$ equals %s cm$^3$ K$^{-1}$ in every case \quad 1\\$\dfrac{V}{\theta}$ = %s (not constant) \quad 1' % (sf(k6, 3), ', '.join(sf(v / c, 3) for v, c in zip(V6, th6))), '1+1'),
     P(1, 2, r'由 (b) 的結果可得甚麼結論？', r'What conclusion can be drawn from the results of (b)?',
       r'$V$ 與開氏溫度成正比（不是與攝氏溫度成正比）\quad 1', r'$V$ is directly proportional to the kelvin temperature (not to the Celsius temperature) \quad 1', '1')],
    fig=table(rows6)))

# k-SQ7 中：液態氮
p7 = 100 * 77 / 300
Q.append(sq(2,
    r'液態氮的溫度為 −196 °C。一個密封的剛性金屬容器內的空氣在 27 °C 時的壓強為 100 kPa。容器被浸入液態氮中。',
    r'Liquid nitrogen is at −196 °C. A sealed rigid metal container holds air at 27 °C with a pressure of 100 kPa. The container is dipped into liquid nitrogen.',
    [P(1, 1, r'以開爾文表示液態氮的溫度。', r'Express the temperature of liquid nitrogen in kelvins.',
       r'$-196+273=77$ K \quad 1A', r'$-196+273=77$ K \quad 1A', '1A'),
     P(2, 2, r'假設空氣仍為氣體，求空氣冷卻至液態氮溫度時的壓強。', r'Assuming the air remains a gas, find its pressure when it has cooled to the temperature of the liquid nitrogen.',
       r'$p=100\times\dfrac{77}{300}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p7), r'$p=100\times\dfrac{77}{300}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p7), '1M+1A'),
     P(1, 2, r'實際量得的壓強比 (b) 的答案低。提出一個可能的原因。', r'The pressure actually measured is lower than the answer to (b). Suggest one possible reason.',
       r'部分空氣（如氧氣）在這低溫下凝結成液體，氣體的量減少 \quad 1', r'some of the air (e.g. oxygen) condenses into liquid at this low temperature, reducing the amount of gas \quad 1', '1'),
     P(1, 1, r'解釋為何溫度變化以 K 及 °C 表示時數值相同。', r'Explain why a temperature change has the same value in K and in °C.',
       r'兩種溫標每一度的大小相同（只是零點不同）\quad 1', r'one kelvin is the same size as one degree Celsius (only the zero points differ) \quad 1', '1')]))

# k-SQ8 難：只畫 0–100 °C 的 p–θ 線
pa8, pb8 = 90.0, 90.0 * 373 / 273
gr8 = graph(0, 100, 20, 150, 30, r'$\theta$ / °C', r'$p$ / kPa', [([(0, pa8), (100, pb8)], 'thick')], u=1.0,
            pts=[(0, pa8), (100, pb8)])
sl8 = (round(pb8, 1) - pa8) / 100
t8 = -pa8 / sl8
pm50 = pa8 + sl8 * (-50)
Q.append(sq(3,
    r'圖 1 顯示一定質量的氣體在定容下的壓強 $p$ 隨攝氏溫度 $\theta$ 的變化。直線通過 (0 °C, 90.0 kPa) 及 (100 °C, %s kPa)。' % sf(pb8, 4),
    r'Figure 1 shows how the pressure $p$ of a fixed mass of gas at constant volume varies with the Celsius temperature $\theta$. The line passes through (0 °C, 90.0 kPa) and (100 °C, %s kPa).' % sf(pb8, 4),
    [P(1, 1, r'求直線的斜率。', r'Find the slope of the line.',
       r'$\dfrac{%s-90.0}{100}=%s$ kPa °C$^{-1}$ \quad 1A' % (sf(pb8, 4), sf(sl8, 3)), r'$\dfrac{%s-90.0}{100}=%s$ kPa °C$^{-1}$ \quad 1A' % (sf(pb8, 4), sf(sl8, 3)), '1A'),
     P(2, 2, r'求直線外推後與 $\theta$ 軸相交的溫度。', r'Find the temperature at which the extrapolated line meets the $\theta$-axis.',
       r'$0=90.0+%s\,\theta$ \quad 1M\\$\theta=%s$ °C \quad 1A' % (sf(sl8, 3), sf(t8, 3)), r'$0=90.0+%s\,\theta$ \quad 1M\\$\theta=%s$ °C \quad 1A' % (sf(sl8, 3), sf(t8, 3)), '1M+1A'),
     P(2, 2, r'預測氣體在 −50 °C 時的壓強。', r'Predict the pressure of the gas at −50 °C.',
       r'$p=90.0\times\dfrac{223}{273}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(90 * 223 / 273), r'$p=90.0\times\dfrac{223}{273}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(90 * 223 / 273), '1M+1A'),
     P(1, 2, r'若容器內氣體的質量加倍，(b) 的答案會否改變？解釋你的答案。', r'If the mass of gas in the container is doubled, would the answer to (b) change? Explain.',
       r'不會：壓強及斜率同時加倍，外推後仍在 −273 °C 時壓強為零 \quad 1', r'No: the pressure and the slope both double, so the line still extrapolates to zero pressure at −273 °C \quad 1', '1')],
    cap_zh='圖 1', cap_en='Figure 1', fig=gr8))

# k-SQ9 易：城市氣溫
r9 = K(25) / K(-5)
Q.append(sq(1,
    r'某城市一天內的氣溫由清晨的 −5 °C 升至中午的 25 °C。一個蓋緊的玻璃瓶放在室外，瓶內空氣的溫度與氣溫相同。',
    r'The air temperature in a city rises from −5 °C in the early morning to 25 °C at noon. A tightly closed glass bottle is left outdoors, and the air inside is at the same temperature as the surroundings.',
    [P(1, 1, r'以開爾文表示氣溫的升幅。', r'Express the rise in air temperature in kelvins.',
       r'30 K \quad 1A', r'30 K \quad 1A', '1A'),
     P(2, 2, r'求中午時瓶內空氣壓強與清晨時壓強之比。', r'Find the ratio of the pressure of the air in the bottle at noon to that in the early morning.',
       r'$\dfrac{p_2}{p_1}=\dfrac{298}{268}$ \quad 1M\\$=%s$ \quad 1A' % sf(r9), r'$\dfrac{p_2}{p_1}=\dfrac{298}{268}$ \quad 1M\\$=%s$ \quad 1A' % sf(r9), '1M+1A'),
     P(1, 2, r'解釋為何不能用 $\dfrac{25}{-5}$ 計算這比例。', r'Explain why $\dfrac{25}{-5}$ cannot be used to find this ratio.',
       r'會得出負數的壓強比，沒有意義；氣體定律必須用開氏溫度（絕對溫度）\quad 1', r'It gives a negative pressure ratio, which is meaningless; gas laws must use kelvin (absolute) temperatures \quad 1', '1')]))

# k-SQ10 中：氣球數據外推
Va, ta, tb = 2.00, 20, 60
Vb = round(Va * K(tb) / K(ta), 2)
dV = (Vb - Va) / (tb - ta)
t10 = ta - Va / dV
Q.append(sq(3,
    r'一名學生量得一個綁緊的氣球在 20 °C 時體積為 2.00 L，在 60 °C 時體積為 %s L。假設球內壓強不變。' % sf(Vb, 3),
    r'A student finds that a tied balloon has a volume of 2.00 L at 20 °C and %s L at 60 °C. Assume the pressure inside is constant.' % sf(Vb, 3),
    [P(1, 1, r'求溫度每升高 1 °C 時氣球體積的增加。', r'Find the increase in the volume of the balloon for each 1 °C rise in temperature.',
       r'$\dfrac{%s-2.00}{40}=%s$ L \quad 1A' % (sf(Vb, 3), sf(dV, 3)), r'$\dfrac{%s-2.00}{40}=%s$ L \quad 1A' % (sf(Vb, 3), sf(dV, 3)), '1A'),
     P(2, 2, r'假設體積隨溫度均勻變化，估算體積外推至零時的溫度。', r'Assuming the volume changes uniformly with temperature, estimate the temperature at which the volume would extrapolate to zero.',
       r'由 20 °C 降溫 $\dfrac{2.00}{%s}=%s$ °C \quad 1M\\$\theta=%s$ °C \quad 1A' % (sf(dV, 3), sf(Va / dV, 3), sf(t10, 3)),
       r'fall from 20 °C $=\dfrac{2.00}{%s}=%s$ °C \quad 1M\\$\theta=%s$ °C \quad 1A' % (sf(dV, 3), sf(Va / dV, 3), sf(t10, 3)), '1M+1A'),
     P(1, 2, r'(b) 的答案與 −273 °C 不同。提出一個原因。', r'The answer to (b) differs from −273 °C. Suggest one reason.',
       r'體積讀數只取至 0.01 L，微小誤差在長距離外推時被放大／氣球的壓強未必保持不變 \quad 1', r'the volume is read only to 0.01 L and small errors are magnified over a long extrapolation / the pressure in the balloon may not be exactly constant \quad 1', '1')]))

# =====================================================================
# kelvin：S 6
# =====================================================================
Q.append(s(1, 2, 2,
    r'冰格內的溫度為 −20 °C，室外氣溫為 35 °C。以開爾文表示這兩個溫度，並求兩者之差。',
    r'The temperature inside a freezer is −20 °C and the outdoor temperature is 35 °C. Express both temperatures in kelvins and find the difference between them.',
    r'$-20+273=253$ K；$35+273=308$ K \quad 1A\\差 $=308-253=55$ K \quad 1A', r'$-20+273=253$ K; $35+273=308$ K \quad 1A\\difference $=308-253=55$ K \quad 1A'))

p2s = 0.50 / 2.0e-6
Q.append(s(1, 2, 2,
    r'一枚圖釘的針尖面積為 2.0 mm$^2$。用 0.50 N 的力把圖釘按在木板上。求針尖對木板的壓強，以 Pa 表示。',
    r'The point of a drawing pin has an area of 2.0 mm$^2$. The pin is pressed into a board with a force of 0.50 N. Find the pressure exerted by the point on the board, in Pa.',
    r'$A=2.0\times10^{-6}$ m$^2$ \quad 1M\\$p=\dfrac{0.50}{2.0\times10^{-6}}=%s$ Pa \quad 1A' % sci(p2s, 2), r'$A=2.0\times10^{-6}$ m$^2$ \quad 1M\\$p=\dfrac{0.50}{2.0\times10^{-6}}=%s$ Pa \quad 1A' % sci(p2s, 2)))

sl3 = (140 - 120) / (80 - 30)
t3 = 30 - 120 / sl3
Q.append(s(2, 2, 3,
    r'一定質量的氣體在定容下，30 °C 時壓強為 120 kPa，80 °C 時壓強為 140 kPa。假設壓強隨溫度均勻變化，求把數據外推至壓強為零時的溫度。',
    r'A fixed mass of gas at constant volume has a pressure of 120 kPa at 30 °C and 140 kPa at 80 °C. Assuming the pressure changes uniformly with temperature, find the temperature obtained by extrapolating the data to zero pressure.',
    r'斜率 $=\dfrac{140-120}{50}=%s$ kPa °C$^{-1}$ \quad 1M\\$\theta=30-\dfrac{120}{%s}=%s$ °C \quad 1A' % (sf(sl3, 2), sf(sl3, 2), gm(t3)),
    r'slope $=\dfrac{140-120}{50}=%s$ kPa °C$^{-1}$ \quad 1M\\$\theta=30-\dfrac{120}{%s}=%s$ °C \quad 1A' % (sf(sl3, 2), sf(sl3, 2), gm(t3))))

r4s = K(30) / K(15)
Q.append(s(2, 2, 2,
    r'一個剛性容器內的氣體溫度由 15 °C 升至 30 °C（攝氏溫度加倍）。求氣體最終壓強與原來壓強之比。',
    r'The temperature of the gas in a rigid container rises from 15 °C to 30 °C (the Celsius temperature doubles). Find the ratio of the final pressure to the original pressure.',
    r'$\dfrac{p_2}{p_1}=\dfrac{303}{288}$ \quad 1M\\$=%s$（不是 2）\quad 1A' % sf(r4s), r'$\dfrac{p_2}{p_1}=\dfrac{303}{288}$ \quad 1M\\$=%s$ (not 2) \quad 1A' % sf(r4s)))

T5 = 273 * 10.0 / 9.00
Q.append(s(2, 2, 2,
    r'一支查理定律毛細管內的空氣柱在 0 °C 時長 9.00 cm。壓強保持不變，在甚麼溫度時空氣柱長 10.0 cm？以 °C 表示。',
    r"In a Charles' law capillary tube, the air column is 9.00 cm long at 0 °C. At constant pressure, at what temperature is the air column 10.0 cm long? Give the answer in °C.",
    r'$T=273\times\dfrac{10.0}{9.00}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (sf(T5, 3), sf(T5 - 273, 2)), r'$T=273\times\dfrac{10.0}{9.00}=%s$ K \quad 1M\\$\theta=%s$ °C \quad 1A' % (sf(T5, 3), sf(T5 - 273, 2))))

p06 = 0.30 * 273
p6 = 0.30 * K(80)
Q.append(s(3, 3, 3,
    r'一定質量的氣體在定容下，溫度每升高 1 °C，壓強增加 0.30 kPa。求氣體在 0 °C 及 80 °C 時的壓強。',
    r'For a fixed mass of gas at constant volume, the pressure increases by 0.30 kPa for each 1 °C rise in temperature. Find the pressure of the gas at 0 °C and at 80 °C.',
    r'$p\propto T$，$\dfrac{\Delta p}{\Delta T}=\dfrac{p_0}{273}$ \quad 1M\\$p_0=0.30\times273=%s$ kPa \quad 1A\\$p_{80}=0.30\times353=%s$ kPa \quad 1A' % (sf(p06), sf(p6)),
    r'$p\propto T$, so $\dfrac{\Delta p}{\Delta T}=\dfrac{p_0}{273}$ \quad 1M\\$p_0=0.30\times273=%s$ kPa \quad 1A\\$p_{80}=0.30\times353=%s$ kPa \quad 1A' % (sf(p06), sf(p6))))


# =====================================================================
# 自我檢查
# =====================================================================
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    n = {'MC': 0, 'SQ': 0, 'S': 0}
    per = {}
    for q in Q:
        n[q['kind']] += 1
        per.setdefault((q['topic'], q['kind']), 0)
        per[(q['topic'], q['kind'])] += 1
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8 and 2 <= len(q['parts']) <= 4, (q['zh'][:30], tot)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    want = {('pt', 'MC'): 17, ('pt', 'SQ'): 10, ('pt', 'S'): 7, ('vt', 'MC'): 17, ('vt', 'SQ'): 10, ('vt', 'S'): 7,
            ('kelvin', 'MC'): 16, ('kelvin', 'SQ'): 10, ('kelvin', 'S'): 6}
    assert per == want, per
    d = [q['diff'] for q in Q]
    ans = [q['answer'] for q in Q if q['kind'] == 'MC']
    return n, {k: d.count(k) for k in (1, 2, 3)}, {k: ans.count(k) for k in 'ABCD'}


_SC = _selfcheck()
if __name__ == '__main__':
    print(_SC)


